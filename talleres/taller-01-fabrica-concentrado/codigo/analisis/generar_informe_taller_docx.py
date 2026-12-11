#!/usr/bin/env python3
"""Informe del taller «Fábrica de Concentrado para Animales» en Word (.docx, Normas ICONTEC).

*** AVISO: este script se negará a sobrescribir `informe-taller.docx` si ya existe. ***
El .docx es el documento de trabajo: una vez que se edite a mano en Word, volver a generarlo borraría esos cambios.
Solo se regenera con la opción explícita --forzar (hágase antes una copia del archivo editado).

Uso:
  generar_informe_taller_docx.py [--forzar] [--salida RUTA.docx] [--sin-pdf]

Cómo funciona (conversión fiel, sin tocar el contenido):
  1. Toma el HTML que produce render_informe_taller.py (la fuente de verdad: texto, tablas, ecuaciones LaTeX y figuras;
     las cifras salen de resultados_analisis.json). No pasa por Chrome ni por el PDF.
  2. Lo convierte a OOXML con los módulos de docx_lib/ (copia adaptada de scripts/tema-06/informe-caso/): estilos Heading,
     contenido con campo TOC, listas de tablas y figuras con campos SEQ, ecuaciones OMML (latex_omml.py), tablas de Word,
     figuras PNG, numeración de página (la portada cuenta y no se numera), carta, márgenes 3/4/2/3 cm, Arial 12.
  3. Segunda pasada: convierte con soffice, lee en qué página cae cada título, tabla y figura y las escribe en el contenido
     y en las listas (en Word se pueden actualizar con F9).
  4. Convierte el resultado a PDF (informe-taller-docx.pdf, solo para revisar).
"""
import argparse
import html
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
sys.path.insert(0, str(AQUI.parent / "seleccion"))

import docbase  # noqa: E402
import ooxml as X  # noqa: E402
from docbase import Doc, estilos_xml  # noqa: E402
from ooxml import inline, para, run, TEXT_W  # noqa: E402
from latex_omml import latex_a_omml, latex_a_omml_filas  # noqa: E402
import render_informe_taller as R  # noqa: E402

TALLER = AQUI.parent.parent
JSON_RES = AQUI / "resultados_analisis.json"
SALIDA = TALLER / "informe-taller.docx"
TITULO = "Informe del taller «Fábrica de Concentrado para Animales»: diseño robusto de la densidad con un arreglo combinado 2^(6−1) de resolución VI"
AUTORES = "Juan Esteban Rodríguez Ochoa; Sebastián Zapata Henao"

SIN_OMML = []   # ecuaciones que no se pudieron pasar a OMML (quedan como texto)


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
    return "".join(texto_plano(h) for h in n.hijos)


# ------------------------------------------------------------------------------------------------ nodo → marcado en línea
def marcado(n):
    """Convierte los hijos de n a la cadena con marcado de ooxml.inline (**b**, _{sub}, ^{sup}, \\n, `código`, ==resaltado==)."""
    out = []
    for h in n.hijos:
        if isinstance(h, str):
            t = h.replace("\n", " ")
            for malo in ("**", "//", "_{", "^{", "{{", "==", "`"):
                if malo in t and "$" not in t:
                    raise ValueError(f"el texto contiene el símbolo de marcado {malo!r}: {t[:60]!r}")
            out.append(t)
            continue
        if h.tag == "b":
            out.append("**" + marcado(h) + "**")
        elif h.tag == "sub":
            out.append("_{" + marcado(h) + "}")
        elif h.tag == "sup":
            out.append("^{" + marcado(h) + "}")
        elif h.tag == "br":
            out.append("\n")
        elif h.tag == "code":
            out.append("`" + texto_plano(h) + "`")
        elif h.tag == "span" and "pend" in h.cls:
            out.append("==**" + texto_plano(h) + "**==")
        elif h.tag == "span" and "fr" in h.cls:
            out.append(fraccionado(h))
        else:
            out.append(marcado(h))
    return "".join(out)


def fraccionado(h):
    """2^(p−k)_res: el HTML lo apila; en Word se escribe como 2 con superíndice (p−k) y subíndice (resolución)."""
    ss = next((x for x in h.hijos if not isinstance(x, str) and "ss" in x.cls), None)
    if ss is None:
        return "2" + "".join(("^{" + texto_plano(x) + "}") if not isinstance(x, str) and x.tag == "sup" else texto_plano(x)
                             for x in h.hijos[1:])
    a, b = [texto_plano(x) for x in ss.hijos if not isinstance(x, str)]
    return "2^{" + a + "}_{" + b + "}"


MATES = []   # (latex, display)


def extraer_mates(s):
    """Sustituye $$...$$ y $...$ por marcadores {{mN}} y guarda el LaTeX."""
    def rep(m):
        MATES.append((m.group(1) if m.group(1) is not None else m.group(2), m.group(1) is not None))
        return "{{m%d}}" % (len(MATES) - 1)
    return re.sub(r"\$\$(.+?)\$\$|\$(.+?)\$", rep, s, flags=re.S)


def omml_o_texto(latex, display=False):
    try:
        return (latex_a_omml_filas(latex) if display else latex_a_omml(latex)), True
    except (ValueError, IndexError) as e:
        SIN_OMML.append((latex, str(e)))
        return X.mr(latex), False


def contenido_parrafo(s, sz=None):
    """Marcado → runs, con las ecuaciones en línea como objetos OMML."""
    s = extraer_mates(s)
    out = []
    for trozo in re.split(r"(\{\{m\d+\}\})", s):
        m = re.fullmatch(r"\{\{m(\d+)\}\}", trozo)
        if m:
            latex, _ = MATES[int(m[1])]
            om, _ok = omml_o_texto(latex)
            out.append(f"<m:oMath>{om}</m:oMath>")
        elif trozo:
            out.append(inline(trozo, sz=sz))
    return "".join(out)


# ------------------------------------------------------------------------------------------------ construcción del documento
def anchos_tabla(head, rows, sz):
    """Anchos de columna (twips) según el contenido: proporcionales al texto más largo, con mínimo = palabra más larga."""
    n = len(head)
    char = sz * 10 * 0.54  # ancho medio de un carácter en twips (Arial, sz en medios puntos)
    pad = 200
    want, minimo = [], []
    for j in range(n):
        celdas = [head[j]] + [r[j] for r in rows]
        lens, pal = [], []
        for k_, c in enumerate(celdas):
            for linea in X.plain(c).split("\n"):
                lens.append(len(linea))
                pal.extend(len(w) * (1.2 if k_ == 0 else 1.0) for w in linea.split())  # el encabezado va en negrita
        want.append(min(max(lens), 46))
        minimo.append(max(pal) * char + pad)
    tot = sum(want)
    base = [max(minimo[j], TEXT_W * want[j] / tot) for j in range(n)]
    # normaliza a TEXT_W respetando los mínimos
    for _ in range(20):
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


def convertir_tabla(d, key, titulo, tbl, fuente, envuelta_keep):
    head, rows, aligns_head = [], [], None
    thead = next(h for h in tbl.hijos if not isinstance(h, str) and h.tag == "thead")
    tbody = next(h for h in tbl.hijos if not isinstance(h, str) and h.tag == "tbody")
    ths = [c for c in thead.hijos[0].hijos if not isinstance(c, str)]
    head = [marcado(c) for c in ths]
    aligns = ["left" if "l" in c.cls else "center" if "c" in c.cls else "right" for c in
              [x for x in tbody.hijos[0].hijos if not isinstance(x, str)]]
    # alineación por columna: la de la primera fila (el HTML la fija por celda; se verifica en todas)
    rows_cls = []
    for tr in [t for t in tbody.hijos if not isinstance(t, str)]:
        tds = [c for c in tr.hijos if not isinstance(c, str)]
        rows.append([marcado(c) for c in tds])
        rows_cls.append(tr.cls)
        for j, c in enumerate(tds):
            al = "left" if "l" in c.cls else "center" if "c" in c.cls else "right"
            assert al == aligns[j], f"alineación no uniforme en {key}, columna {j}"
    cls = tbl.cls
    sz = 15 if "xs" in cls else 16 if "peq" in cls else 18
    widths = anchos_tabla(head, rows, sz)
    bold_rows = {i for i, c in enumerate(rows_cls) if "tot" in c or "sel" in c}
    row_fill = {i: ("F3F3F0" if "tot" in c else "FDF3EC") for i, c in enumerate(rows_cls) if "tot" in c or "sel" in c}
    d.tabla(key, titulo, head, rows, widths, aligns, fuente=fuente, sz=sz, keep=(len(rows) <= 24),
            row_fill=row_fill, bold_rows=bold_rows)


def portada(d, div):
    estilo = {"a": dict(sz=24, b=False), "t": dict(sz=32, b=True), "u": dict(sz=24, b=False)}
    antes = [1134, 1020, 800, 567, 1700]
    desp = {1: 570}
    for k, hijo in enumerate([x for x in div.hijos if not isinstance(x, str)]):
        cl = hijo.cls[0]
        txt = marcado(hijo)
        e = estilo[cl]
        ppr = f'<w:spacing w:before="{antes[k]}" w:after="{desp.get(k, 0)}" w:line="276" w:lineRule="auto"/>'
        d.add(para(inline(txt, b=e["b"], sz=e["sz"]), style="Portada", ppr_extra=ppr))


def recorrer(d, nodos, estado):
    i = 0
    nodos = [n for n in nodos if not (isinstance(n, str) and not n.strip())]
    while i < len(nodos):
        n = nodos[i]
        i += 1
        if isinstance(n, str):
            raise ValueError("texto suelto en el cuerpo: " + n[:60])
        t, cl = n.tag, n.cls
        if t == "div" and "portada" in cl:
            portada(d, n)
        elif t == "div" and "prelim" in cl:
            d.prelim_title("Contenido")
            d.add("@@TOC@@")
        elif t == "div" and "tw" in cl:
            nodos[i:i] = [x for x in n.hijos if not (isinstance(x, str) and not x.strip())]
        elif t == "div" and not cl and any(not isinstance(x, str) and x.tag == "h1" for x in n.hijos):
            hs = [x for x in n.hijos if not isinstance(x, str)]
            assert [texto_plano(x) for x in hs if x.tag == "h1"] == ["Lista de tablas", "Lista de figuras"]
            d.prelim_title("Lista de tablas")
            d.add("@@LT@@")
            d.prelim_title("Lista de figuras")
            d.add("@@LF@@")
        elif t == "h1":
            txt = texto_plano(n)
            if txt == "Resumen":
                d.prelim_title("Resumen")
            elif txt == "Anexos":
                d.h(1, txt, pb=True)
            else:
                d.h(1, txt)
        elif t == "h2":
            d.h(2, marcado(n))
        elif t == "p":
            kw = "kw" in cl
            centrado = "center" in n.attrs.get("style", "")
            d.add(para(contenido_parrafo(marcado(n)), jc="center" if centrado else None, ppr_extra=""))
            if re.search(r"\$\$", marcado(n)):
                raise ValueError("ecuación display dentro de un párrafo con texto")
        elif t in ("ul", "ol"):
            items = []
            for li in [x for x in n.hijos if not isinstance(x, str)]:
                items.append(marcado(li))
            if t == "ul":
                for it in items:
                    d.add(para(contenido_parrafo(it), style="ListParagraph",
                               ppr_extra='<w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr>'))
            else:
                nid = 10 + len(d.nums)
                d.nums.append((nid, 1))
                for it in items:
                    d.add(para(contenido_parrafo(it), style="ListParagraph",
                               ppr_extra=f'<w:numPr><w:ilvl w:val="0"/><w:numId w:val="{nid}"/></w:numPr>'))
        elif t == "div" and "cap" in cl:
            m = re.match(r"(Tabla|Figura) (\d+)\. ", texto_plano(n))
            assert m and m[1] == "Tabla", texto_plano(n)
            titulo = marcado(n)
            titulo = titulo.split("**", 2)[2].strip()
            tbl = nodos[i]
            fu = nodos[i + 1]
            i += 2
            assert tbl.tag == "table" and "fuente" in fu.cls
            key = f"t{int(m[2])}"
            convertir_tabla(d, key, titulo, tbl, re.sub(r"^Fuente: ", "", marcado(fu)), None)
        elif t == "div" and "fig" in cl:
            hs = [x for x in n.hijos if not isinstance(x, str)]
            cap, im, fu = hs
            m = re.match(r"Figura (\d+)\. ", texto_plano(cap))
            titulo = marcado(cap).split("**", 2)[2].strip()
            n_fig = int(m[1])
            ancho = 15.0
            est = im.attrs.get("style", "")
            mm = re.search(r"width:(\d+)mm", est)
            if mm:
                ancho = min(15.6, int(mm[1]) / 10 * 0.98)
            src = im.attrs["src"]
            ruta = estado["tmp"] / f"fig{n_fig}.png"
            import base64
            ruta.write_bytes(base64.b64decode(src.split(",", 1)[1]))
            if not mm:
                ancho = min(15.6, X.png_size(str(ruta))[0] / 170 * 2.54)
            d.figura(f"f{n_fig}", titulo, str(ruta), ancho, fuente=re.sub(r"^Fuente: ", "", marcado(fu)))
        elif t == "div" and "bib" in cl:
            for p in [x for x in n.hijos if not isinstance(x, str)]:
                d.add(para(inline(marcado(p)), style="Referencia"))
        elif t == "script":
            pass
        else:
            raise ValueError(f"elemento sin tratar: <{t} class={cl}>")
        # ecuaciones display: aparecen como <p>$$...$$</p>


def procesar_display(arbol_body):
    """Reemplaza los <p>$$...$$</p> por nodos 'eq' para que recorrer() los trate como ecuaciones."""
    for n in list(arbol_body.hijos):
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
    inicio = next(i for i in range(1, len(textos)) if "......" not in textos[i] and textos[i].startswith("RESUMEN"))
    pag, ptr = {}, inicio
    for h in claves["heads"]:
        t = norm(h["texto"])
        for i in range(ptr, len(textos)):
            if t in textos[i]:
                pag[f"h:{h['marcador']}"] = i + 1
                ptr = i
                break
        else:
            print("NO ENCONTRADO:", h["texto"])
    for clave, prefijo in (("tablas", "t"), ("figuras", "f")):
        ptr = inicio
        for x in claves[clave]:
            t = norm(x["texto"])[:26]
            for i in range(ptr, len(textos)):
                if t in textos[i]:
                    pag[f"{prefijo}:{x['key']}"] = i + 1
                    ptr = i
                    break
            else:
                print("NO ENCONTRADO:", x["texto"][:60])
    Path(salida).write_text(json.dumps(pag, indent=1), encoding="utf-8")
    return pag, len(doc)


# ------------------------------------------------------------------------------------------------ ensamblado
def construir(salida, html_texto, paginas, tmp):
    MATES.clear()
    SIN_OMML.clear()
    raiz = Arbol()
    raiz.feed(html_texto)
    body = next(h for h in next(x for x in raiz.raiz.hijos if not isinstance(x, str) and x.tag == "html").hijos
                if not isinstance(h, str) and h.tag == "body")
    procesar_display(body)
    docbase.TABLAS[:] = [f"t{i}" for i in range(1, 28)]
    docbase.FIGURAS[:] = [f"f{i}" for i in range(1, 10)]
    d = Doc(paginas)
    estado = {"tmp": tmp}
    # recorrido en bloques, respetando el orden y las ecuaciones display
    pendientes = [n for n in body.hijos if not (isinstance(n, str) and not n.strip())]
    k = 0
    while k < len(pendientes):
        n = pendientes[k]
        if not isinstance(n, str) and n.tag == "eq":
            om, ok = omml_o_texto(n.hijos[0], display=True)
            d.add(X.ecuacion_centrada(om) if ok else para(om, jc="center"))
            k += 1
            continue
        # agrupa los nodos hasta la siguiente ecuación para que cap/tabla/fuente queden juntos
        j = k
        while j < len(pendientes) and not (not isinstance(pendientes[j], str) and pendientes[j].tag == "eq"):
            j += 1
        recorrer(d, pendientes[k:j], estado)
        k = j
    assert len(d.tab_reg) == 27 and len(d.fig_reg) == 9, (len(d.tab_reg), len(d.fig_reg))
    estilos = estilos_xml()
    d.ensamblar(str(salida), estilos, TITULO, AUTORES)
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
    a = ap.parse_args()
    salida = Path(a.salida)
    if salida.exists() and not a.forzar:
        sys.exit(f"NO se sobrescribe {salida}: ya existe (puede tener ediciones a mano). Use --forzar si de verdad se quiere regenerar.")
    with tempfile.TemporaryDirectory() as tmps:
        tmp = Path(tmps)
        html_p = tmp / "informe.html"
        R.build(str(JSON_RES), str(html_p))
        html_texto = html_p.read_text(encoding="utf-8")
        # pasada 1: sin números de página
        p1 = tmp / "pasada1.docx"
        claves, _ = construir(p1, html_texto, {}, tmp)
        pdf1 = soffice_pdf(p1, tmp)
        pag, npag = calcular_paginas(pdf1, claves, tmp / "paginas.json")
        # pasada 2: con las páginas en el contenido y las listas
        claves2, d = construir(tmp / "pasada2.docx", html_texto, pag, tmp)
        pdf2 = soffice_pdf(tmp / "pasada2.docx", tmp)
        pag2, npag2 = calcular_paginas(pdf2, claves2, tmp / "paginas2.json")
        print("paginación estable" if pag == pag2 else "AVISO: la paginación cambió entre pasadas")
        if pag != pag2:
            claves3, d = construir(tmp / "pasada2.docx", html_texto, pag2, tmp)
        shutil.copy(tmp / "pasada2.docx", salida)
    print("escrito", salida, "| páginas (LibreOffice):", npag2, "| tablas", len(d.tab_reg), "| figuras", len(d.fig_reg), "| títulos", len(d.heads))
    print("ecuaciones OMML:", len(MATES), "| sin OMML:", SIN_OMML)
    if not a.sin_pdf:
        # el PDF de revisión se escribe con otro nombre (<nombre>-docx.pdf); nunca se convierte en la carpeta del .docx,
        # porque soffice lo llamaría <nombre>.pdf y pisaría el PDF original (informe-taller.pdf)
        with tempfile.TemporaryDirectory() as tmps:
            out = soffice_pdf(salida, tmps)
            destino = salida.parent / (salida.stem + "-docx.pdf")
            shutil.copy(out, destino)
        print("pdf de revisión:", destino)


if __name__ == "__main__":
    main()
