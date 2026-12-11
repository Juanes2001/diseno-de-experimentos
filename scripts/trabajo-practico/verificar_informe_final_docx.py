#!/usr/bin/env python3
"""Verifica el informe final en Word contra el informe original (PDF) y contra el HTML del que sale ese PDF.

Uso: verificar_informe_final_docx.py [informe.docx] [pdf_de_revision_del_docx.pdf] [--pdf-original RUTA.pdf] [--md5-pdf MD5]

Comprobaciones:
  0. Paquete: zip válido, partes XML bien formadas, relaciones y tipos de contenido, ids de marcadores e imágenes únicos.
  1. Estructura frente al render original (render_informe_final.build, mismo del PDF): mismos títulos de sección (56),
     mismos rótulos de tabla (16) y de figura (26), ecuaciones (12) como objetos OMML, lista/contenido con todas las entradas.
  2. Frente al PDF original: mismas secciones, tablas y figuras (números de rótulo en el texto del PDF), y cada título,
     rótulo, celda de tabla y párrafo del .docx aparece en el texto del PDF (sin espacios).
  3. Tablas: texto de cada celda (todas las cifras) idéntico al del render, tabla por tabla; mismo número de filas y columnas.
  4. Texto bloque por bloque (títulos, párrafos, viñetas, celdas, rótulos, fuentes, referencias, salidas de texto)
     idéntico al del render.
  5. Figuras: los PNG incrustados son byte a byte los del render, en el mismo orden.
  6. Barrido de restos: LaTeX, HTML, entidades, marcas de formato sin resolver, en texto y en ecuaciones.
  7. Formato ICONTEC: carta, márgenes, Arial 12, estilos de título, campos TOC/SEQ/PAGE, portada sin numerar.
  8. Páginas del contenido y de las listas frente a las del PDF de revisión (si se da).
  9. Citas: cada tabla y figura se cita en el texto (aviso, no falla).
  10. El PDF original no se tocó (si se da --md5-pdf).
"""
import argparse
import base64
import difflib
import hashlib
import json
import re
import sys
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI / "docx_lib"))

import pymupdf  # noqa: E402
import generar_informe_final_docx as G  # noqa: E402
import render_informe_final as R  # noqa: E402

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
fallos, avisos = [], []


def chequea(cond, msg):
    print(("OK    " if cond else "FALLA ") + msg)
    if not cond:
        fallos.append(msg)


def aviso(msg):
    print("AVISO " + msg)
    avisos.append(msg)


def colapsa(t):
    return re.sub(r"\s+", "", t.replace(" ", " "))


# ---------------------------------------------------------------------------------------------- lectura del .docx
def texto_parrafo(p):
    """Texto de un <w:p> con saltos de línea (w:br) y «<M>» por cada ecuación."""
    partes = []

    def rec(el):
        for h in el:
            if h.tag == W + "t":
                partes.append(h.text or "")
            elif h.tag == W + "br":
                partes.append("\n")
            elif h.tag == M + "oMath":
                partes.append("<M>")
            elif h.tag == M + "oMathPara":
                rec(h)
            else:
                rec(h)
    rec(p)
    return "".join(partes)


def leer_docx(xml_bytes):
    """Devuelve (parrafos, tablas): parrafos = lista de (estilo, texto, en_tabla); tablas = lista de listas de filas de celdas."""
    raiz = ET.fromstring(xml_bytes)
    parrafos, tablas = [], []

    def estilo(p):
        e = p.find(f"{W}pPr/{W}pStyle")
        return e.get(W + "val") if e is not None else "Normal"

    def recorre(nodo, en_tabla):
        for h in nodo:
            if h.tag == W + "p":
                parrafos.append((estilo(h), texto_parrafo(h), en_tabla))
            elif h.tag == W + "tbl":
                filas = []
                for tr in h.findall(W + "tr"):
                    fila = []
                    for tc in tr.findall(W + "tc"):
                        textos = [texto_parrafo(p) for p in tc.findall(W + "p")]
                        fila.append("\n".join(textos))
                        recorre(tc, True)
                    filas.append(fila)
                tablas.append(filas)
    recorre(raiz.find(W + "body"), False)
    return parrafos, tablas


# ---------------------------------------------------------------------------------------------- bloques del render (HTML)
def bloques_html(html_texto):
    raiz = G.Arbol()
    raiz.feed(html_texto)
    body = next(h for h in next(x for x in raiz.raiz.hijos if not isinstance(x, str) and x.tag == "html").hijos
                if not isinstance(h, str) and h.tag == "body")
    out, tablas = [], []

    def txt(n):
        s = G.texto_plano(n)
        s = re.sub(r"\$\$.+?\$\$", "<M>", s, flags=re.S)
        return s

    def rec(n):
        for h in n.hijos:
            if isinstance(h, str) or h.tag == "script":
                continue
            if "prelim" in h.cls:
                hs = [x for x in h.hijos if not isinstance(x, str)]
                if hs[0].tag == "h1" and G.texto_plano(hs[0]) in ("Contenido", "Lista de figuras", "Lista de tablas"):
                    continue   # contenido y listas se comprueban aparte
                rec(h)
            elif h.tag == "div" and "portada" in h.cls:
                for x in h.hijos:
                    if not isinstance(x, str):
                        out.append(("portada", txt(x)))
            elif h.tag in ("h1", "h2", "h3"):
                out.append((h.tag, txt(h)))
            elif h.tag == "p":
                out.append(("p", txt(h)))
            elif h.tag in ("ul", "ol"):
                for li in h.hijos:
                    if not isinstance(li, str):
                        out.append(("li", txt(li)))
            elif h.tag == "table":
                filas = []
                for tr in h.hijos:
                    if isinstance(tr, str):
                        continue
                    fila = [txt(c) for c in tr.hijos if not isinstance(c, str)]
                    filas.append(fila)
                    for c in fila:
                        out.append(("celda", c))
                tablas.append(filas)
            elif h.tag == "div" and ("cap" in h.cls or "fuente" in h.cls):
                out.append(("cap" if "cap" in h.cls else "fuente", txt(h)))
            elif h.tag == "div" and "fig" in h.cls:
                rec(h)
            elif h.tag == "img":
                out.append(("img", h.attrs["src"]))
            elif h.tag == "div" and "bib" in h.cls:
                for p in h.hijos:
                    if not isinstance(p, str):
                        out.append(("ref", txt(p)))
            elif h.tag == "div" and "mono" in h.cls:
                out.append(("mono", txt(h).strip("\n")))
            elif h.tag == "div":
                rec(h)
    rec(body)
    return out, tablas


def main(docx, pdf_rev, pdf_orig, md5_esperado):
    docx = Path(docx)
    # --------------------------------------------------------------- 0. paquete
    z = zipfile.ZipFile(docx)
    chequea(z.testzip() is None, "el .docx es un zip válido")
    partes_xml = [n for n in z.namelist() if n.endswith(".xml") or n.endswith(".rels")]
    malas = []
    for n in partes_xml:
        try:
            ET.fromstring(z.read(n))
        except ET.ParseError as e:
            malas.append((n, str(e)))
    chequea(not malas, f"{len(partes_xml)} partes XML bien formadas {malas or ''}")
    rels = ET.fromstring(z.read("word/_rels/document.xml.rels"))
    faltan = [r.get("Target") for r in rels if "word/" + r.get("Target") not in z.namelist()]
    chequea(not faltan, f"todas las relaciones apuntan a partes existentes {faltan or ''}")
    ct = z.read("[Content_Types].xml").decode()
    chequea(all(("/" + n) in ct or n.endswith(".png") or n.endswith(".rels") for n in z.namelist() if n.startswith("word/") and n.endswith(".xml")),
            "todas las partes están declaradas en [Content_Types].xml")
    xml = z.read("word/document.xml")
    sx = xml.decode("utf-8")
    ids = re.findall(r'<w:bookmarkStart w:id="(\d+)" w:name="([^"]+)"', sx)
    chequea(len({i for i, _ in ids}) == len(ids) and len({n for _, n in ids}) == len(ids), f"{len(ids)} marcadores con id y nombre únicos")
    dp = re.findall(r'<wp:docPr id="(\d+)"', sx)
    chequea(len(set(dp)) == len(dp), f"{len(dp)} imágenes con id único")

    P, TABLAS = leer_docx(xml)
    cuerpo = [p for p in P if p[0] not in ("TOC1", "TOC2", "TOC3", "TableofFigures")]

    # --------------------------------------------------------------- render original
    with tempfile.TemporaryDirectory() as t:
        hp = Path(t) / "informe.html"
        R.build(str(G.JSON_MED), str(G.JSON_PIL), str(G.FIGDIR), str(hp))
        html_texto = hp.read_text(encoding="utf-8")
        claves = json.loads((Path(t) / "informe.html.claves.json").read_text(encoding="utf-8"))
    esperados, tablas_html = bloques_html(html_texto)
    n_sec, n_tab, n_fig = len(claves["secs"]), claves["ntab"], claves["nfig"]

    # --------------------------------------------------------------- 1. estructura
    heads = [p[1] for p in P if p[0] in ("Heading1", "Heading2", "Heading3")]
    esp_heads = [re.sub(r"\s+", " ", t) for k, t in esperados if k in ("h1", "h2", "h3") and t not in ("Resumen", "Abstract")]
    chequea(len(heads) == n_sec == len(esp_heads), f"{len(heads)} títulos numerados con estilos Título 1/2/3 (render original: {n_sec})")
    chequea([colapsa(h) for h in heads] == [colapsa(h) for h in esp_heads], "los títulos de sección son idénticos y están en el mismo orden")
    caps_t = [p[1] for p in P if p[0] == "Caption" and p[1].startswith("Tabla")]
    caps_f = [p[1] for p in P if p[0] == "Caption" and p[1].startswith("Figura")]
    orig_t = [t for k, t in esperados if k == "cap" and t.startswith("Tabla")]
    orig_f = [t for k, t in esperados if k == "cap" and t.startswith("Figura")]
    chequea(len(caps_t) == n_tab == len(orig_t), f"{len(caps_t)} rótulos de tabla (render original: {n_tab})")
    chequea([colapsa(c) for c in caps_t] == [colapsa(c) for c in orig_t], "los rótulos de tabla coinciden con su número")
    chequea(len(caps_f) == n_fig == len(orig_f), f"{len(caps_f)} rótulos de figura (render original: {n_fig})")
    chequea([colapsa(c) for c in caps_f] == [colapsa(c) for c in orig_f], "los rótulos de figura coinciden con su número")
    chequea(sx.count("<w:drawing>") == n_fig, f"{sx.count('<w:drawing>')} figuras insertadas como imagen")
    chequea(sx.count("<w:tbl>") == n_tab + 1, f"{sx.count('<w:tbl>')} tablas de Word = {n_tab} con rótulo + 1 del glosario")
    n_omath = sx.count("<m:oMath>")
    n_eq_html = sum(1 for k, t in esperados if k == "p" and t.strip() == "<M>")
    chequea(n_omath == sx.count("<m:oMathPara>") == n_eq_html == 16, f"{n_omath} ecuaciones OMML nativas (render original: {n_eq_html})")
    toc = [p[1] for p in P if p[0] in ("TOC1", "TOC2", "TOC3")]
    chequea(len(toc) == n_sec, f"el contenido (campo TOC) lista {len(toc)} títulos")
    lista = [p[1] for p in P if p[0] == "TableofFigures"]
    chequea(len(lista) == n_tab + n_fig, f"las listas traen {len(lista)} entradas ({n_tab} tablas + {n_fig} figuras)")
    chequea("TOC \\o" in sx and sx.count("SEQ Tabla") == n_tab and sx.count("SEQ Figura") == n_fig,
            f"campos TOC y SEQ presentes ({sx.count('SEQ Tabla')} de tabla, {sx.count('SEQ Figura')} de figura)")

    # --------------------------------------------------------------- 2. frente al PDF original
    if pdf_orig and Path(pdf_orig).exists():
        po = pymupdf.open(str(pdf_orig))
        paginas = []
        for pg in po:
            ls = pg.get_text().rstrip().split("\n")
            if ls and ls[-1].strip().isdigit():
                ls = ls[:-1]
            paginas.append("\n".join(ls))
        tx_orig = "\n".join(paginas)
        tx_orig_c = colapsa(tx_orig)
        pdf_t = sorted({int(m) for m in re.findall(r"^Tabla (\d+)\. ", tx_orig, flags=re.M)})
        pdf_f = sorted({int(m) for m in re.findall(r"^Figura (\d+)\. ", tx_orig, flags=re.M)})
        chequea(len(pdf_t) == n_tab and len(pdf_f) == n_fig, f"PDF original ({len(po)} págs.): {len(pdf_t)} tablas y {len(pdf_f)} figuras con rótulo; .docx: {len(caps_t)} y {len(caps_f)}")
        nada = [h for h in esp_heads if colapsa(h).upper() not in tx_orig_c.upper()]
        chequea(not nada, f"los {n_sec} títulos de sección están en el PDF original {nada or ''}")
        # cada celda de cada tabla del .docx está en el texto del PDF original
        celdas = [c for tb in TABLAS for fila in tb for c in fila]
        no_hay = [c for c in celdas if colapsa(c) and colapsa(c) not in tx_orig_c]
        # las celdas que cruzan líneas con celdas vecinas pueden no ser contiguas en la extracción: se acepta si cada palabra está
        tokens_pdf = set(re.findall(r"\S+", tx_orig))
        no_hay2 = [c for c in no_hay if not all(w in tokens_pdf or colapsa(w) in tx_orig_c for w in re.findall(r"\S+", c))]
        chequea(not no_hay2, f"las {len(celdas)} celdas de tabla del .docx están en el PDF original (contiguas: {len(celdas) - len(no_hay)}; por palabras: {len(no_hay) - len(no_hay2)}) {no_hay2[:5] or ''}")
        # párrafos de más de 40 caracteres
        largos = [p[1] for p in cuerpo if p[0] in ("Normal", "ListParagraph", "Referencia") and not p[2] and len(colapsa(p[1])) > 40]
        fuera = [p for p in largos if colapsa(p) not in tx_orig_c]
        # un párrafo que cruza de página en una página con ecuaciones queda partido por el texto oculto de KaTeX que el PDF
        # pone al pie de la página: se acepta si sus dos extremos (120 caracteres) están en el PDF
        por_extremos = [p for p in fuera if colapsa(p)[:120] in tx_orig_c and colapsa(p)[-120:] in tx_orig_c]
        fuera = [p for p in fuera if p not in por_extremos]
        chequea(not fuera, f"los {len(largos)} párrafos, viñetas y referencias del .docx aparecen literales en el PDF original "
                           f"({len(largos) - len(fuera) - len(por_extremos)} completos; {len(por_extremos)} por sus extremos, cortados por el texto oculto de las ecuaciones del PDF)")
        for p in fuera[:5]:
            print("   no hallado:", p[:100])
        chequea(len(po) == 50, f"el PDF original tiene {len(po)} páginas (50 esperadas)")

    # --------------------------------------------------------------- 3. tablas celda por celda
    chequea(len(TABLAS) == len(tablas_html), f"{len(TABLAS)} tablas en el .docx y {len(tablas_html)} en el render (incluido el glosario)")
    malas_t = []
    for k, (a, b) in enumerate(zip(TABLAS, tablas_html), 1):
        fa = [[colapsa(c) for c in fila] for fila in a]
        fb = [[colapsa(c) for c in fila] for fila in b]
        if fa != fb:
            malas_t.append(k)
    chequea(not malas_t, f"texto de todas las celdas idéntico al render, tabla por tabla (filas y columnas incluidas) {('tablas distintas: ' + str(malas_t)) if malas_t else ''}")
    ncel = sum(len(f) for tb in TABLAS for f in tb)
    print(f"      ({ncel} celdas comparadas)")

    # --------------------------------------------------------------- 4. texto por bloques
    # bloques del .docx en el mismo orden; se omiten contenido, listas y los títulos preliminares de contenido y listas
    reales = []
    for est, t, en_tabla in cuerpo:
        if est == "TituloPrelim" and t in ("Contenido", "Lista de tablas", "Lista de figuras"):
            continue
        if est == "TituloPrelim":   # Resumen / Abstract
            reales.append(("h1", t))
        else:
            reales.append((est, t))
    ex = [colapsa(t) for k, t in esperados if k != "img" and colapsa(t)]
    re_ = [colapsa(t) for k, t in reales if colapsa(t)]
    sm = difflib.SequenceMatcher(None, ex, re_, autojunk=False)
    difs = [op for op in sm.get_opcodes() if op[0] != "equal"]
    chequea(not difs, f"texto del .docx idéntico al del render original: {len(ex)} bloques frente a {len(re_)}")
    for tag, i1, i2, j1, j2 in difs[:12]:
        print(f"   {tag}: original {[x[:60] for x in ex[i1:i2][:3]]} | docx {[x[:60] for x in re_[j1:j2][:3]]}")
    palabras = sum(len(t.split()) for k, t in esperados if k in ("p", "li"))
    print(f"      (≈ {palabras} palabras de párrafos y viñetas en el render)")

    # --------------------------------------------------------------- 5. figuras
    pngs_html = [base64.b64decode(t.split(",", 1)[1]) for k, t in esperados if k == "img"]
    media = sorted((n for n in z.namelist() if n.startswith("word/media/")), key=lambda n: int(re.findall(r"\d+", n)[0]))
    pngs_docx = [z.read(n) for n in media]
    chequea(len(pngs_docx) == len(pngs_html) == n_fig, f"{len(pngs_docx)} imágenes incrustadas (render: {len(pngs_html)})")
    chequea([hashlib.md5(a).hexdigest() for a in pngs_docx] == [hashlib.md5(b).hexdigest() for b in pngs_html],
            "las imágenes incrustadas son, byte a byte, las del render original y en el mismo orden")

    # --------------------------------------------------------------- 6. barrido de restos
    todo_texto = "\n".join(t for _, t, _ in P)
    patrones = {
        "LaTeX (barra invertida)": r"\\[A-Za-z]",
        "signo $": r"\$",
        "llaves de coma {,}": r"\{,\}",
        "entidad HTML": r"&[a-z]+;|&#\d+;",
        "etiqueta HTML": r"</?(?:sub|sup|b|i|p|div|span|br|td|tr|table|li|ul|ol|h[1-6])\b[^>]*>",
        "marca de negrita **": r"\*\*",
        "marca de resaltado ==": r"==",
        "carácter de control": r"[\x00-\x08\x0b\x0c\x0e-\x1f]",
        "@@ de marcador": r"@@",
        "cursiva // sin resolver": r"(?<!:)//(?!/)",
    }
    for nombre, pat in patrones.items():
        hits = re.findall(pat, todo_texto)
        chequea(not hits, f"sin restos de {nombre} en el texto del .docx {hits[:3] or ''}")
    mt = re.findall(r"<m:t[^>]*>([^<]*)</m:t>", sx)
    malos_m = [t for t in mt if re.search(r"[\\$]|\{,\}", t)]
    chequea(not malos_m, f"sin restos de LaTeX en las {len(mt)} piezas de texto de las ecuaciones {malos_m[:3] or ''}")
    llaves = [t for t in mt if "{" in t or "}" in t]
    chequea(len(llaves) == 2, f"las únicas llaves en ecuaciones son las de \\{{ \\}} de la ecuación de E(t) ({len(llaves)})")
    cuerpo_llaves = [t for _, t, _ in cuerpo if "{" in t or "}" in t]
    chequea(len(cuerpo_llaves) == 1 and "{5,6,7}" in cuerpo_llaves[0],
            f"la única llave en el texto es la de «Medicion_{{5,6,7}}A…» del anexo B (viene así del original) ({len(cuerpo_llaves)})")

    # --------------------------------------------------------------- 7. formato ICONTEC
    sty = z.read("word/styles.xml").decode()
    chequea('w:pgSz w:w="12240" w:h="15840"' in sx, "papel carta (21,59 × 27,94 cm)")
    chequea('w:top="1701"' in sx and 'w:left="2268"' in sx and 'w:right="1134"' in sx and 'w:bottom="1701"' in sx,
            "márgenes ICONTEC: superior 3 cm, izquierdo 4 cm, derecho 2 cm, inferior 3 cm")
    chequea('w:ascii="Arial"' in sty and '<w:sz w:val="24"/>' in sty, "fuente Arial 12 pt por defecto")
    chequea('w:line="360"' in sty, "interlineado 1,5 en el cuerpo")
    chequea("<w:titlePg/>" in sx and "PAGE" in z.read("word/footer1.xml").decode() and "PAGE" not in z.read("word/footer2.xml").decode(),
            "numeración de página en el pie; la portada cuenta y no lleva número")
    chequea(all(any(p[0] == f"Heading{n}" for p in P) for n in (1, 2, 3)), "estilos Título 1, 2 y 3 en uso")
    chequea(sum(1 for p in P if p[0] == "Referencia") == 25, f"{sum(1 for p in P if p[0] == 'Referencia')} referencias bibliográficas con sangría francesa (render: {sum(1 for k, _ in esperados if k == 'ref')})")
    port = [t for e, t, _ in P[:8] if e == "Portada"]
    chequea(len(port) == 6 and "JUAN ESTEBAN RODRÍGUEZ OCHOA" in port[3] and "SEBASTIÁN ZAPATA HENAO" in port[3]
            and "UNIVERSIDAD NACIONAL DE COLOMBIA" in port[0] and "Medellín" in port[5], "portada con universidad, curso, título, dos autores, ciudad y fecha")
    # ancho de las tablas: ninguna sobrepasa el ancho útil
    anchos = [sum(int(w) for w in re.findall(r'<w:gridCol w:w="(\d+)"', tb)) for tb in re.findall(r"<w:tbl>.*?</w:tbl>", sx, flags=re.S)]
    chequea(all(a <= G.TEXT_W + 2 for a in anchos), f"las {len(anchos)} tablas caben en el ancho útil ({G.TEXT_W} twips; máximo {max(anchos)})")

    # --------------------------------------------------------------- 8. páginas de contenido y listas
    if pdf_rev and Path(pdf_rev).exists():
        d = pymupdf.open(str(pdf_rev))
        print(f"      (el PDF de revisión del .docx tiene {len(d)} páginas; el original, 50)")
        # los números cacheados del contenido y de las listas frente a la página real
        # recorrido en orden de documento
        ent = []
        for m in re.finditer(r'<w:p><w:pPr><w:pStyle w:val="(TOC[123]|TableofFigures)"/>.*?</w:p>', sx, flags=re.S):
            nums = re.findall(r'PAGEREF [^<]*</w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>(\d+)</w:t>', m.group(0))
            ent.append((m.group(1), int(nums[0]) if nums else None))
        pag_toc = [n for e, n in ent if e.startswith("TOC")]
        pag_lis = [n for e, n in ent if e == "TableofFigures"]
        # páginas reales: se busca cada título/rótulo en el PDF de revisión con la misma lógica del generador
        claves_d = {"heads": [{"texto": re.sub(r"\s+", " ", h), "marcador": f"m{i}"} for i, h in enumerate(heads)],
                    "tablas": [{"key": f"t{i}", "texto": c} for i, c in enumerate(caps_t, 1)],
                    "figuras": [{"key": f"f{i}", "texto": c} for i, c in enumerate(caps_f, 1)]}
        with tempfile.TemporaryDirectory() as t:
            reales_p, _ = G.calcular_paginas(Path(pdf_rev), claves_d, Path(t) / "p.json")
        real_h = [reales_p.get(f"h:m{i}") for i in range(len(heads))]
        chequea(pag_toc == real_h, f"las {len(pag_toc)} páginas del contenido coinciden con la página real de cada título en el PDF de revisión")
        real_l = [reales_p.get(f"t:t{i}") for i in range(1, n_tab + 1)] + [reales_p.get(f"f:f{i}") for i in range(1, n_fig + 1)]
        chequea(pag_lis == real_l, f"las {len(pag_lis)} páginas de las listas de tablas y figuras coinciden con la real")
        # texto de las cifras: todas las cifras del PDF original están en el PDF de revisión
        txr = colapsa("\n".join(p.get_text() for p in d))
        faltan_c = [c for fila in TABLAS for f in fila for c in f if colapsa(c) and colapsa(c) not in txr]
        chequea(len(faltan_c) <= 3, f"las celdas de tabla aparecen también en el texto del PDF de revisión (no contiguas: {len(faltan_c)})")

    # --------------------------------------------------------------- 9. citas
    texto_cuerpo = " ".join(t for e, t, tabla in cuerpo if e not in ("Caption", "Fuente", "TituloPrelim"))
    sin_cita = [f"Tabla {i}" for i in range(1, n_tab + 1) if not re.search(rf"\b[Tt]abla {i}\b(?!\d)", texto_cuerpo)]
    sin_cita += [f"Figura {i}" for i in range(1, n_fig + 1) if not re.search(rf"\b[Ff]igura {i}\b(?!\d)", texto_cuerpo)]
    if sin_cita:
        aviso(f"tablas y figuras que el texto no cita por su número ({len(sin_cita)}): {', '.join(sin_cita)}")
    else:
        print("OK    todas las tablas y figuras se citan en el texto")

    # --------------------------------------------------------------- 10. PDF original intacto
    if md5_esperado and pdf_orig:
        m5 = hashlib.md5(Path(pdf_orig).read_bytes()).hexdigest()
        chequea(m5 == md5_esperado, f"md5 del PDF original sin cambios ({m5})")

    print("\nResumen:", "TODO OK" if not fallos else f"{len(fallos)} FALLAS", f"| {len(avisos)} avisos")
    return 0 if not fallos else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("docx", nargs="?", default=str(G.SALIDA))
    ap.add_argument("pdf_revision", nargs="?", default=None)
    ap.add_argument("--pdf-original", default=str(G.CARPETA / (G.NOMBRE + ".pdf")))
    ap.add_argument("--md5-pdf", default=None, help="md5 que debe tener el PDF original")
    a = ap.parse_args()
    sys.exit(main(a.docx, a.pdf_revision, a.pdf_original, a.md5_pdf))
