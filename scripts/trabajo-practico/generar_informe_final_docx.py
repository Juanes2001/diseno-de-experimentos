#!/usr/bin/env python3
"""Informe final del trabajo práctico en Word (.docx, Normas ICONTEC).

*** AVISO: este script se negará a sobrescribir el .docx si ya existe. ***
El .docx es el documento de trabajo: una vez editado a mano en Word, volver a generarlo borraría esos cambios.
Solo se regenera con la opción explícita --forzar (hágase antes una copia del archivo editado).

Uso:
  generar_informe_final_docx.py [--forzar] [--salida RUTA.docx] [--sin-pdf]

Cómo funciona (conversión fiel, sin tocar el contenido):
  1. Llama a render_informe_final.build(), la misma función que produce el HTML del que sale el PDF (texto, tablas,
     ecuaciones LaTeX y figuras; las cifras salen de analisis_medicion.json y analisis_piloto.json, nunca se teclean
     aquí). El HTML se genera en una carpeta temporal; no pasa por Chrome ni por el PDF.
  2. Lo convierte a OOXML con docx_lib/ (copia adaptada del generador del taller): estilos Título 1/2/3, contenido con
     campo TOC, listas de tablas y figuras con campos SEQ, ecuaciones OMML (latex_omml.py), tablas de Word, figuras PNG,
     numeración de página (la portada cuenta y no se numera), carta, márgenes 3/4/2/3 cm, Arial 12.
  3. Segunda pasada: convierte con soffice, lee en qué página cae cada título, tabla y figura y las escribe en el
     contenido y en las listas (en Word se pueden actualizar con F9).
  4. Convierte el resultado a PDF de revisión en una carpeta temporal (NUNCA en la carpeta del .docx: soffice lo
     llamaría igual que el PDF original y lo pisaría). Con --pdf-revision RUTA se copia a otra ruta con otro nombre.
"""
import argparse
import base64
import json
import re
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI / "docx_lib"))
sys.path.insert(0, str(AQUI))

import docbase  # noqa: E402
import ooxml as X  # noqa: E402
from docbase import Doc, estilos_xml  # noqa: E402
from ooxml import inline, para, run, TEXT_W  # noqa: E402
from latex_omml import latex_a_omml_filas  # noqa: E402
import render_informe_final as R  # noqa: E402

REPO = AQUI.parent.parent
CARPETA = REPO / "trabajo-practico" / "informe-final"
NOMBRE = "Informe_Final_Trabajo_Practico_Autocorrelador"
SALIDA = CARPETA / (NOMBRE + ".docx")
JSON_MED = CARPETA / "analisis_medicion.json"
JSON_PIL = REPO / "trabajo-practico" / "piloto" / "analisis_piloto.json"
FIGDIR = REPO / "trabajo-practico" / "exposicion-17-oct" / "figuras"
TITULO = ("Verificación del ancho de pulso de un láser de femtosegundos con un autocorrelador de intensidad: diseño de "
          "comparación simple frente a la hoja de pruebas de fábrica")
AUTORES = "Juan Esteban Rodríguez Ochoa; Sebastián Zapata Henao"

TAMANOS = {}    # tamaño de letra (medios puntos) usado en cada tabla
SIN_OMML = []   # ecuaciones que no se pudieron pasar a OMML
N_ECUACIONES = [0]


# ------------------------------------------------------------------------------------------------ HTML → árbol
class Nodo:
    def __init__(self, tag, attrs=None, padre=None):
        self.tag, self.attrs, self.hijos, self.padre = tag, dict(attrs or {}), [], padre

    @property
    def cls(self):
        return self.attrs.get("class", "").split()


class Arbol(HTMLParser):
    VACIOS = {"br", "img", "meta", "link", "hr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.raiz = Nodo("root")
        self.act = self.raiz

    def handle_starttag(self, tag, attrs):
        n = Nodo(tag, attrs, self.act)
        self.act.hijos.append(n)
        if tag not in self.VACIOS:
            self.act = n

    def handle_endtag(self, tag):
        if tag in self.VACIOS:
            return
        n = self.act
        while n is not None and n.tag != tag:
            n = n.padre
        if n is not None:
            self.act = n.padre

    def handle_data(self, data):
        self.act.hijos.append(data)


def texto_plano(n):
    if isinstance(n, str):
        return n
    return "".join("\n" if (not isinstance(h, str) and h.tag == "br") else texto_plano(h) for h in n.hijos)


def limpia(s):
    """Colapsa espacios y saltos del HTML (sin tocar los espacios duros) y recorta alrededor de los <br>."""
    s = re.sub(r"[ \t\r\n]+", " ", s)
    s = re.sub(r" ?\x00 ?", "\n", s)
    return s.strip()


def marcado(n):
    """Hijos de n → cadena con el marcado de ooxml.inline (**b**, //i//, _{sub}, ^{sup}, saltos de línea)."""
    def rec(nodo):
        out = []
        for h in nodo.hijos:
            if isinstance(h, str):
                t = h
                for malo in ("**", "//", "==", "`", "{{"):
                    if malo in t:
                        raise ValueError(f"el texto contiene el símbolo de marcado {malo!r}: {t[:60]!r}")
                # «_{» y «^{» literales (p. ej. Medicion_{5,6,7}A) no deben abrir un subíndice
                t = t.replace("_{", "_\x03{").replace("^{", "^\x03{")
                out.append(t)
            elif h.tag == "b":
                out.append("**" + rec(h) + "**")
            elif h.tag == "i":
                out.append("//" + rec(h) + "//")
            elif h.tag == "sub":
                out.append("_{" + rec(h) + "}")
            elif h.tag == "sup":
                out.append("^{" + rec(h) + "}")
            elif h.tag == "br":
                out.append("\x00")
            else:
                raise ValueError(f"etiqueta sin tratar dentro de texto: <{h.tag}>")
        return "".join(out)
    return limpia(rec(n))


# ------------------------------------------------------------------------------------------------ tablas
def es_columna_texto(celdas):
    """Columna de texto corrido (se alinea a la izquierda): la mayoría de sus celdas tiene más de 18 caracteres y espacios."""
    largas = [c for c in celdas if len(X.plain(c)) > 18 and " " in X.plain(c).strip()]
    return len(largas) * 2 > len(celdas)


def ancho_texto(t, sz, negrita=False):
    """Ancho aproximado en twips de una cadena en Arial de sz medios puntos (métricas medias por clase de carácter)."""
    em = 0.0
    for c in t:
        if c.isdigit():
            em += 0.556
        elif c in " ,.;:'":
            em += 0.278
        elif c in "()[]/\\-":
            em += 0.333
        elif c in "−×±<>=+≈":
            em += 0.584
        elif c.isupper():
            em += 0.68
        elif c in "ilIjtfr|":
            em += 0.3
        elif c in "mwMW":
            em += 0.8
        else:
            em += 0.54
    return em * sz * 10 * (1.07 if negrita else 1.0)


def anchos_tabla(head, rows, sz, nowrap):
    """Anchos de columna (twips) proporcionales al texto más largo; mínimo = palabra más larga (o la celda entera en nowrap).
    Devuelve None si la suma de los mínimos no cabe en el ancho útil (hay que reducir el tamaño de letra)."""
    n = len(head)
    pad = 180   # márgenes de celda (2 × 80) más holgura
    want, minimo = [], []
    for j in range(n):
        celdas = [head[j]] + [r[j] for r in rows]
        anchos, pal = [], []
        for k_, c in enumerate(celdas):
            neg = k_ == 0
            for linea in X.plain(c).split("\n"):
                anchos.append(ancho_texto(linea, sz, neg))
                if k_ > 0 and (nowrap or len(linea) <= 12):   # celdas cortas (p. ej. «I₁ · 5 A»): no se parten
                    pal.append(ancho_texto(linea, sz, neg))
                else:
                    pal.extend(ancho_texto(w, sz, neg) for w in linea.split())
        want.append(min(max(anchos), ancho_texto("x" * 46, sz)))
        minimo.append(max(pal) + pad)
    if sum(minimo) > TEXT_W:
        return None
    tot = sum(want)
    base = [max(minimo[j], TEXT_W * want[j] / tot) for j in range(n)]
    for _ in range(60):
        s = sum(base)
        libres = [j for j in range(n) if base[j] > minimo[j] + 1]
        if abs(s - TEXT_W) < 2 or not libres:
            break
        exceso = s - TEXT_W
        ls = sum(base[j] for j in libres)
        for j in libres:
            base[j] = max(minimo[j], base[j] - exceso * base[j] / ls)
    w = [int(x) for x in base]
    w[-1] += TEXT_W - sum(w)
    return w


def filas_tabla(tbl):
    trs = [t for t in tbl.hijos if not isinstance(t, str) and t.tag == "tr"]
    celdas = [[c for c in tr.hijos if not isinstance(c, str)] for tr in trs]
    return trs, celdas


def convertir_tabla(d, key, titulo, tbl, fuente):
    trs, celdas = filas_tabla(tbl)
    ths = celdas[0]
    assert all(c.tag == "th" for c in ths), f"la primera fila de {key} no es de encabezado"
    head = [marcado(c) for c in ths]
    rows, rows_cls = [], []
    for tr, tds in zip(trs[1:], celdas[1:]):
        assert all(c.tag == "td" for c in tds) and len(tds) == len(head), f"fila irregular en {key}"
        rows.append([marcado(c) for c in tds])
        rows_cls.append(tr.cls)
    # alineación: la de la clase HTML por columna (se comprueba que sea uniforme); las columnas de texto corrido, a la izquierda
    aligns = []
    for j in range(len(head)):
        als = {("left" if "l" in tds[j].cls else "right") for tds in celdas[1:]}
        assert len(als) == 1, f"alineación no uniforme en {key}, columna {j}"
        al = als.pop()
        if es_columna_texto([r[j] for r in rows]):
            al = "left"
        aligns.append(al)
    anexo = "anexo" in tbl.cls
    nowrap = "nw" in tbl.cls
    sz = 14 if anexo else 16 if len(head) >= 8 else 18
    widths = anchos_tabla(head, rows, sz, nowrap)
    while widths is None and sz > 12:   # las columnas no caben: se baja un punto la letra
        sz -= 1
        widths = anchos_tabla(head, rows, sz, nowrap)
    assert widths is not None, f"la tabla {key} no cabe en el ancho útil ni con letra de {sz / 2} pt"
    TAMANOS[key] = sz
    bold_rows = {i for i, c in enumerate(rows_cls) if "tot" in c}
    row_fill = {i: "F3F3F0" for i in bold_rows}
    d.tabla(key, titulo, head, rows, widths, aligns, fuente=fuente, sz=sz, keep=(len(rows) <= 24),
            row_fill=row_fill, bold_rows=bold_rows)


def tabla_glosario(d, tbl):
    trs, celdas = filas_tabla(tbl)
    rows = [[marcado(c) for c in tds] for tds in celdas]
    assert all(len(r) == 2 for r in rows)
    widths = [2500, TEXT_W - 2500]
    d.add(X.tabla(None, rows, widths, ["left", "left"], sz=20, bold_cells={(i, 0) for i in range(len(rows))}, keep=False))
    d.add(para("", style="Fuente"))


# ------------------------------------------------------------------------------------------------ cuerpo
def portada(d, div):
    estilo = {"a": dict(sz=24, b=False), "t": dict(sz=28, b=True), "u": dict(sz=24, b=False)}
    antes = [0, 1134, 567, 1134, 567, 1700]
    for k, hijo in enumerate([x for x in div.hijos if not isinstance(x, str)]):
        e = estilo[hijo.cls[0]]
        ppr = f'<w:spacing w:before="{antes[k]}" w:after="0" w:line="276" w:lineRule="auto"/>'
        d.add(para(inline(marcado(hijo), b=e["b"], sz=e["sz"]), style="Portada", ppr_extra=ppr))


def codigo(d, n):
    """Salida de texto (formato Minitab / anexo C): un párrafo con saltos de línea, Consolas."""
    txt = texto_plano(n).strip("\n")
    d.add(para(run(txt, code=True, sz=15), style="Codigo"))


def lista(d, n):
    items = [marcado(li) for li in n.hijos if not isinstance(li, str)]
    if n.tag == "ul":
        nid = 1
    else:
        nid = 10 + len(d.nums)
        d.nums.append((nid, 1))
    for it in items:
        d.add(para(inline(it), style="ListParagraph",
                   ppr_extra=f'<w:numPr><w:ilvl w:val="0"/><w:numId w:val="{nid}"/></w:numPr>'))


def recorrer(d, nodos, estado):
    i = 0
    nodos = [n for n in nodos if not (isinstance(n, str) and not n.strip())]
    while i < len(nodos):
        n = nodos[i]
        i += 1
        if isinstance(n, str):
            raise ValueError("texto suelto en el cuerpo: " + n[:60])
        t, cl = n.tag, n.cls
        if n.tag == "eq":
            texto = n.hijos[0]
            try:
                om = latex_a_omml_filas(texto)
                d.add(X.ecuacion_centrada(om))
            except (ValueError, IndexError) as e:
                SIN_OMML.append((texto, str(e)))
                d.add(para(X.mr(texto), jc="center"))
            N_ECUACIONES[0] += 1
        elif t == "div" and "portada" in cl:
            portada(d, n)
        elif t == "div" and "prelim" in cl:
            hs = [x for x in n.hijos if not isinstance(x, str)]
            if hs[0].tag == "h1" and texto_plano(hs[0]) in ("Contenido", "Lista de figuras", "Lista de tablas"):
                estado["resumen"] = False
                titulo = texto_plano(hs[0])
                if titulo == "Contenido":
                    d.prelim_title("Contenido")
                    d.add("@@TOC@@")
                elif not estado.get("listas"):
                    # ICONTEC: lista de tablas y después lista de figuras (el PDF original las trae al revés);
                    # el HTML trae dos bloques de lista, aquí se emiten una sola vez
                    d.prelim_title("Lista de tablas")
                    d.add("@@LT@@")
                    d.prelim_title("Lista de figuras")
                    d.add("@@LF@@")
                    estado["listas"] = True
            else:   # resumen y abstract
                nodos[i:i] = hs
        elif t == "h1":
            txt = texto_plano(n)
            if txt in ("Resumen", "Abstract"):
                d.prelim_title(txt)
                estado["resumen"] = True   # resumen y abstract a interlineado sencillo (caben en una página cada uno)
            else:
                d.h(1, marcado(n), pb=True)
        elif t == "h2":
            d.h(2, marcado(n))
        elif t == "h3":
            d.h(3, marcado(n))
        elif t == "p":
            m = marcado(n)
            if "$" in m:
                raise ValueError("símbolo $ en un párrafo (ecuación en línea sin tratar): " + m[:60])
            ppr = '<w:spacing w:after="120" w:line="360" w:lineRule="auto"/>' if estado.get("resumen") else ""
            largo = any(len(w_) > 45 for w_ in X.plain(m).split())   # rutas largas: justificar deja huecos enormes
            d.add(para(inline(m), ppr_extra=ppr, jc="left" if largo else None))
        elif t in ("ul", "ol"):
            lista(d, n)
        elif t == "div" and "mono" in cl:
            codigo(d, n)
        elif t == "table":
            assert not n.cls, "tabla sin título con clase inesperada"
            tabla_glosario(d, n)
        elif t == "div" and "cap" in cl:
            m = re.match(r"(Tabla|Figura) (\d+)\. ", texto_plano(n))
            assert m and m[1] == "Tabla", texto_plano(n)
            titulo = marcado(n).split("**", 2)[2].strip()
            tbl, fu = nodos[i], nodos[i + 1]
            i += 2
            assert tbl.tag == "table" and "fuente" in fu.cls
            convertir_tabla(d, f"t{int(m[2])}", titulo, tbl, re.sub(r"^Fuente: ", "", marcado(fu)))
        elif t == "div" and "fig" in cl:
            cap, im, fu = [x for x in n.hijos if not isinstance(x, str)]
            m = re.match(r"Figura (\d+)\. ", texto_plano(cap))
            titulo = marcado(cap).split("**", 2)[2].strip()
            n_fig = int(m[1])
            ruta = estado["tmp"] / f"fig{n_fig}.png"
            ruta.write_bytes(base64.b64decode(im.attrs["src"].split(",", 1)[1]))
            w_px, h_px = X.png_size(str(ruta))
            ancho = min(15.5, 17.0 * w_px / h_px)   # ancho útil 15,6 cm; alto máximo 17 cm para que quepa con rótulo y fuente
            d.figura(f"f{n_fig}", titulo, str(ruta), ancho, fuente=re.sub(r"^Fuente: ", "", marcado(fu)))
        elif t == "div" and "bib" in cl:
            for p in [x for x in n.hijos if not isinstance(x, str)]:
                d.add(para(inline(marcado(p)), style="Referencia"))
        elif t == "script":
            pass
        else:
            raise ValueError(f"elemento sin tratar: <{t} class={cl}>")


def procesar_display(body):
    """Los <p>$$...$$</p> pasan a nodos 'eq'."""
    for n in body.hijos:
        if isinstance(n, str):
            continue
        if n.tag == "p" and len(n.hijos) == 1 and isinstance(n.hijos[0], str) and n.hijos[0].strip().startswith("$$"):
            tex = n.hijos[0].strip()
            n.tag = "eq"
            n.hijos = [tex[2:-2]]
            assert "$$" not in n.hijos[0]


# ------------------------------------------------------------------------------------------------ paginación (segunda pasada)
def norm(t):
    return re.sub(r"\s+", " ", t).strip().upper()


def calcular_paginas(pdf, claves, salida):
    import pymupdf
    doc = pymupdf.open(str(pdf))
    textos = [norm(p.get_text()) for p in doc]
    lineas = [[norm(l) for l in p.get_text().split("\n") if l.strip()] for p in doc]
    inicio = next(i for i in range(1, len(textos)) if "......" not in textos[i] and textos[i].startswith("GLOSARIO"))
    pag, ptr = {}, inicio

    def linea_exacta(i, t):
        ls = lineas[i]
        return any(" ".join(ls[k:k + m]) == t for k in range(len(ls)) for m in (1, 2, 3))

    for h in claves["heads"]:
        t = norm(h["texto"])
        hallado = next((i for i in range(ptr, len(textos)) if linea_exacta(i, t)), None)
        if hallado is None:
            hallado = next((i for i in range(ptr, len(textos)) if t in textos[i]), None)
        if hallado is None:
            print("NO ENCONTRADO:", h["texto"])
            continue
        pag[f"h:{h['marcador']}"] = hallado + 1
        ptr = hallado
    for clave, prefijo in (("tablas", "t"), ("figuras", "f")):
        ptr = inicio
        for x in claves[clave]:
            t = norm(x["texto"])[:26]
            hallado = next((i for i in range(ptr, len(textos)) if t in textos[i]), None)
            if hallado is None:
                print("NO ENCONTRADO:", x["texto"][:60])
                continue
            pag[f"{prefijo}:{x['key']}"] = hallado + 1
            ptr = hallado
    Path(salida).write_text(json.dumps(pag, indent=1), encoding="utf-8")
    return pag, len(doc)


# ------------------------------------------------------------------------------------------------ ensamblado
def construir(salida, html_texto, paginas, tmp, n_tablas, n_figuras):
    SIN_OMML.clear()
    N_ECUACIONES[0] = 0
    raiz = Arbol()
    raiz.feed(html_texto)
    body = next(h for h in next(x for x in raiz.raiz.hijos if not isinstance(x, str) and x.tag == "html").hijos
                if not isinstance(h, str) and h.tag == "body")
    procesar_display(body)
    docbase.TABLAS[:] = [f"t{i}" for i in range(1, n_tablas + 1)]
    docbase.FIGURAS[:] = [f"f{i}" for i in range(1, n_figuras + 1)]
    d = Doc(paginas)
    recorrer(d, list(body.hijos), {"tmp": tmp})
    assert len(d.tab_reg) == n_tablas and len(d.fig_reg) == n_figuras, (len(d.tab_reg), len(d.fig_reg))
    d.ensamblar(str(salida), estilos_xml(), TITULO, AUTORES)
    claves = {
        "heads": [{"nivel": n, "texto": X.plain(t), "marcador": m} for n, t, m in d.heads],
        "tablas": [{"key": k, "texto": f"Tabla {i}. {X.plain(t)}"} for i, (k, t, m) in enumerate(d.tab_reg, 1)],
        "figuras": [{"key": k, "texto": f"Figura {i}. {X.plain(t)}"} for i, (k, t, m) in enumerate(d.fig_reg, 1)],
    }
    return claves, d


def soffice_pdf(docx, outdir):
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(outdir), str(docx)],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=300)
    return Path(outdir) / (Path(docx).stem + ".pdf")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--forzar", action="store_true", help="sobrescribir el .docx aunque exista (borra las ediciones hechas a mano)")
    ap.add_argument("--salida", default=str(SALIDA))
    ap.add_argument("--sin-pdf", action="store_true", help="no generar el PDF de revisión")
    ap.add_argument("--pdf-revision", default=None, help="ruta (con otro nombre que el PDF original) donde copiar el PDF de revisión")
    a = ap.parse_args()
    salida = Path(a.salida)
    if salida.exists() and not a.forzar:
        sys.exit(f"NO se sobrescribe {salida}: ya existe (puede tener ediciones a mano). Use --forzar si de verdad se quiere regenerar.")
    with tempfile.TemporaryDirectory() as tmps:
        tmp = Path(tmps)
        html_p = tmp / "informe.html"
        R.build(str(JSON_MED), str(JSON_PIL), str(FIGDIR), str(html_p))
        html_texto = html_p.read_text(encoding="utf-8")
        resumen = json.loads((tmp / "informe.html.claves.json").read_text(encoding="utf-8"))
        nt, nf = resumen["ntab"], resumen["nfig"]
        p1 = tmp / "pasada1.docx"
        claves, _ = construir(p1, html_texto, {}, tmp, nt, nf)
        pdf1 = soffice_pdf(p1, tmp)
        pag, npag = calcular_paginas(pdf1, claves, tmp / "paginas.json")
        p2 = tmp / "pasada2.docx"
        claves2, d = construir(p2, html_texto, pag, tmp, nt, nf)
        pdf2 = soffice_pdf(p2, tmp)
        pag2, npag2 = calcular_paginas(pdf2, claves2, tmp / "paginas2.json")
        print("paginación estable" if pag == pag2 else "AVISO: la paginación cambió entre pasadas; se reconstruye con la segunda")
        if pag != pag2:
            claves3, d = construir(p2, html_texto, pag2, tmp, nt, nf)
        omml_n, sin = N_ECUACIONES[0], list(SIN_OMML)
        salida.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(p2, salida)
        pdf_rev = None
        if not a.sin_pdf:
            pdf_rev = soffice_pdf(salida, tmp)
            if a.pdf_revision:
                destino = Path(a.pdf_revision)
                assert destino.name != NOMBRE + ".pdf", "el PDF de revisión no puede llamarse como el PDF original"
                shutil.copy(pdf_rev, destino)
                print("pdf de revisión:", destino)
    print("escrito", salida, "| páginas (LibreOffice):", npag2, "| tablas", len(d.tab_reg), "| figuras", len(d.fig_reg), "| títulos", len(d.heads))
    print("ecuaciones OMML:", omml_n, "| sin OMML:", sin)


if __name__ == "__main__":
    main()
