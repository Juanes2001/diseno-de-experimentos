#!/usr/bin/env python3
"""Verifica el informe en Word contra el informe original (PDF / render) y el JSON del análisis.

Uso: verificar_informe_taller_docx.py [informe-taller.docx] [informe-taller-docx.pdf]

Comprobaciones:
  0. El .docx es un zip válido, todas sus partes son XML bien formado, las relaciones apuntan a partes existentes, los
     identificadores de marcadores e imágenes no se repiten.
  1. Todas las cifras que verificar_informe_taller.py comprueba en el PDF original aparecen también en el texto del .docx
     (y en el PDF de revisión que sale de convertirlo, si se da).
  2. 27 tablas y 9 figuras; los mismos títulos de sección que el PDF original; los mismos títulos de tablas y figuras.
  3. Cada tabla y cada figura se cita en el texto (fuera de su título y de las listas).
  4. Texto bloque por bloque (párrafos, viñetas, celdas, títulos, pies) idéntico al del render del que sale el PDF original.
  5. Los [PENDIENTE] están resaltados en amarillo; las ecuaciones son objetos OMML.
"""
import difflib
import re
import sys
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parent / "seleccion"))
sys.path.insert(0, str(AQUI / "docx_lib"))

import pymupdf  # noqa: E402
import render_informe_taller as R  # noqa: E402
import verificar_informe_taller as V  # noqa: E402
import generar_informe_taller_docx as G  # noqa: E402

TALLER = AQUI.parent.parent
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
fallos = []


def chequea(cond, msg):
    print(("OK    " if cond else "FALLA ") + msg)
    if not cond:
        fallos.append(msg)


def colapsa(t):
    return re.sub(r"\s+", "", t.replace(" ", " "))


# ---------------------------------------------------------------------------------------------- lectura del .docx
def parrafos_docx(xml_bytes):
    """Lista de (estilo, texto, en_tabla, tiene_omml, resaltado) en orden de documento. El texto de las ecuaciones se omite
    y se marca con <M>."""
    raiz = ET.fromstring(xml_bytes)
    out = []

    def texto(p):
        partes, resalt = [], []
        for el in p.iter():
            if el.tag == W + "t":
                partes.append(el.text or "")
            elif el.tag == M + "oMath":
                partes.append("<M>")
        return "".join(t for t in partes)

    def recorre(nodo, en_tabla):
        for h in nodo:
            if h.tag == W + "p":
                est = h.find(f"{W}pPr/{W}pStyle")
                est = est.get(W + "val") if est is not None else "Normal"
                # el texto de math dentro de <m:oMath> son <m:t>, no <w:t>: ya se omite
                t = ""
                for el in h.iter():
                    if el.tag == W + "t":
                        t += el.text or ""
                    elif el.tag == M + "oMath":
                        t += "<M>"
                omml = h.find(f".//{M}oMath") is not None
                hl = [("".join(x.text or "" for x in r.findall(W + "t"))) for r in h.iter(W + "r")
                      if r.find(f"{W}rPr/{W}highlight") is not None]
                out.append((est, t, en_tabla, omml, hl))
            elif h.tag == W + "tbl":
                for tr in h.findall(W + "tr"):
                    for tc in tr.findall(W + "tc"):
                        recorre(tc, True)
            elif h.tag in (W + "body",):
                recorre(h, en_tabla)
    recorre(raiz.find(W + "body"), False)
    return out


# ---------------------------------------------------------------------------------------------- bloques del render (HTML)
def bloques_html(html_texto):
    raiz = G.Arbol()
    raiz.feed(html_texto)
    body = next(h for h in next(x for x in raiz.raiz.hijos if not isinstance(x, str) and x.tag == "html").hijos
                if not isinstance(h, str) and h.tag == "body")
    out = []

    def txt(n):
        s = G.texto_plano(n)
        s = re.sub(r"\$\$.+?\$\$", "<M>", s, flags=re.S)
        s = re.sub(r"\$.+?\$", "<M>", s, flags=re.S)
        return s

    def rec(n):
        for h in n.hijos:
            if isinstance(h, str):
                continue
            if h.tag == "script":
                continue
            if "prelim" in h.cls or (h.tag == "div" and not h.cls and any(
                    not isinstance(x, str) and x.tag == "h1" for x in h.hijos)):
                # contenido y listas: se comprueban aparte
                for x in h.hijos:
                    if not isinstance(x, str) and x.tag == "h1":
                        out.append(("h1", txt(x)))
                continue
            if h.tag == "div" and "portada" in h.cls:
                for x in h.hijos:
                    if not isinstance(x, str):
                        out.append(("portada", txt(x)))
            elif h.tag in ("h1", "h2"):
                out.append((h.tag, txt(h)))
            elif h.tag == "p":
                out.append(("p", txt(h)))
            elif h.tag in ("ul", "ol"):
                for li in h.hijos:
                    if not isinstance(li, str):
                        out.append(("li", txt(li)))
            elif h.tag == "table":
                for tr in iter_tr(h):
                    for c in tr.hijos:
                        if not isinstance(c, str):
                            out.append(("celda", txt(c)))
            elif h.tag == "div" and ("cap" in h.cls or "fuente" in h.cls):
                out.append(("cap" if "cap" in h.cls else "fuente", txt(h)))
            elif h.tag == "div" and "bib" in h.cls:
                for p in h.hijos:
                    if not isinstance(p, str):
                        out.append(("ref", txt(p)))
            elif h.tag == "div":
                rec(h)
    def iter_tr(t):
        for sec in t.hijos:
            if isinstance(sec, str):
                continue
            for tr in sec.hijos:
                if not isinstance(tr, str):
                    yield tr
    rec(body)
    return out


def main(docx, pdf_rev=None):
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
    # --------------------------------------------------------------- texto
    P = parrafos_docx(xml)
    cuerpo = [p for p in P if p[0] not in ("TOC1", "TOC2", "TOC3", "TableofFigures")]
    ini = next(i for i, p in enumerate(P) if p[0] == "TituloPrelim" and p[1] == "Resumen")
    texto_pre = " ".join(p[1] for p in P[:ini])
    texto_post = " ".join(p[1] for p in P[ini:])

    class Pag:
        def __init__(self, t):
            self.t = t

        def get_text(self):
            return self.t

    class FakeDoc(list):
        pass

    falso = FakeDoc([Pag(texto_pre), Pag(texto_post)])
    # --------------------------------------------------------------- 1. cifras (verificador original)
    import io
    import contextlib
    original_open = pymupdf.open
    pymupdf.open = lambda *_a, **_k: falso
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            try:
                V.main(str(G.JSON_RES), "ignorado.pdf")
                ok_cifras = True
            except SystemExit as e:
                ok_cifras = e.code in (0, None)
    finally:
        pymupdf.open = original_open
    salida = buf.getvalue().strip().splitlines()
    chequea(ok_cifras, "cifras del verificador original presentes en el .docx: " + (salida[-1] if salida else ""))
    if not ok_cifras:
        print("\n".join(salida[-40:]))
    if pdf_rev and Path(pdf_rev).exists():
        buf = io.StringIO()
        # se quita el número de página del pie, que se cuela en medio de las frases que cruzan una página
        paginas_rev = []
        for pg in pymupdf.open(str(pdf_rev)):
            lineas = pg.get_text().rstrip().split("\n")
            if lineas and lineas[-1].strip().isdigit():
                lineas = lineas[:-1]
            paginas_rev.append(Pag("\n".join(lineas).strip()))
        pymupdf.open = lambda *_a, **_k: FakeDoc(paginas_rev)
        with contextlib.redirect_stdout(buf):
            try:
                V.main(str(G.JSON_RES), "ignorado.pdf")
                ok2 = True
            except SystemExit as e:
                ok2 = e.code in (0, None)
        pymupdf.open = original_open
        sal = buf.getvalue().strip().splitlines()
        chequea(ok2, "cifras del verificador original presentes en el PDF de revisión del .docx: " + (sal[-1] if sal else ""))
        if not ok2:
            print("\n".join(sal[-40:]))
    # --------------------------------------------------------------- 2. estructura
    with tempfile.TemporaryDirectory() as t:
        hp = Path(t) / "informe.html"
        R.build(str(G.JSON_RES), str(hp))
        html_texto = hp.read_text(encoding="utf-8")
        claves = __import__("json").loads((Path(t) / "informe.html.claves.json").read_text(encoding="utf-8"))
    ntab, nfig = sx.count("<w:tbl>"), sx.count("<w:drawing>")
    # las listas y el contenido no son <w:tbl> (son párrafos TOC), así que 27 tablas es el total de tablas de datos
    chequea(ntab == 27 == len(claves["tabs"]), f"{ntab} tablas de Word (original: {len(claves['tabs'])})")
    chequea(nfig == 9 == len(claves["figs"]), f"{nfig} figuras (original: {len(claves['figs'])})")
    heads = [(p[0], p[1]) for p in P if p[0] in ("Heading1", "Heading2")]
    titulos_docx = [t for _, t in heads]
    chequea(titulos_docx == claves["secs"], f"{len(titulos_docx)} títulos de sección idénticos a los del render original ({len(claves['secs'])})")
    if titulos_docx != claves["secs"]:
        for a, b in zip(titulos_docx, claves["secs"]):
            if a != b:
                print("   docx:", a, "| original:", b)
    toc = [p[1] for p in P if p[0] in ("TOC1", "TOC2", "TOC3")]
    chequea(len(toc) == len(claves["secs"]), f"el contenido lista {len(toc)} títulos")
    caps_t = [p[1] for p in P if p[0] == "Caption" and p[1].startswith("Tabla")]
    caps_f = [p[1] for p in P if p[0] == "Caption" and p[1].startswith("Figura")]
    orig_t = [f"Tabla {i}. {t}" for i, t in enumerate(claves["tabs"], 1)]
    orig_f = [f"Figura {i}. {t}" for i, t in enumerate(claves["figs"], 1)]
    chequea([colapsa(c) for c in caps_t] == [colapsa(c) for c in orig_t], "los 27 títulos de tabla coinciden (con su número)")
    chequea([colapsa(c) for c in caps_f] == [colapsa(c) for c in orig_f], "los 9 títulos de figura coinciden (con su número)")
    lt = [p[1] for p in P if p[0] == "TableofFigures"]
    chequea(len(lt) == 36, f"las listas traen {len(lt)} entradas (27 + 9)")
    # contra el PDF original: los títulos de sección aparecen en él
    pdf_orig = TALLER / "informe-taller.pdf"
    if pdf_orig.exists():
        tx = " ".join(re.sub(r"\s+", " ", p.get_text()) for p in pymupdf.open(str(pdf_orig))).upper()
        nada = [s for s in claves["secs"] if re.sub(r"\s+", " ", s).upper() not in tx]
        chequea(not nada, f"los {len(claves['secs'])} títulos de sección están en el PDF original {nada or ''}")
    # --------------------------------------------------------------- 3. citas
    texto_cuerpo = [p[1] for p in cuerpo if p[0] not in ("Caption", "Fuente", "TituloPrelim") and not p[2]]
    texto_cuerpo += [p[1] for p in cuerpo if p[2]]  # celdas (por si una tabla cita a otra)
    todo = " ".join(texto_cuerpo + [p[1] for p in cuerpo if p[0] == "Fuente"])
    sin_cita = [f"Tabla {i}" for i in range(1, 28) if not re.search(rf"\bTabla {i}\b(?!\d)", todo)]
    sin_cita += [f"Figura {i}" for i in range(1, 10) if not re.search(rf"\bFigura {i}\b(?!\d)", todo)]
    chequea(not sin_cita, f"todas las tablas y figuras están citadas en el texto {sin_cita or ''}")
    # --------------------------------------------------------------- 4. texto por bloques
    esperados = bloques_html(html_texto)
    # docx: mismos bloques; se omiten contenido/listas, títulos preliminares de contenido y la numeración de los captions
    reales = []
    for est, t, en_tabla, omml, hl in P:
        if est in ("TOC1", "TOC2", "TOC3", "TableofFigures"):
            continue
        reales.append((est, t, en_tabla))
    ex = [colapsa(t) for _, t in esperados if colapsa(t)]
    re_ = [colapsa(t) for _, t, _ in reales if colapsa(t)]
    # los títulos preliminares "Contenido" y "Lista de ..." están en ambos
    sm = difflib.SequenceMatcher(None, ex, re_, autojunk=False)
    difs = [op for op in sm.get_opcodes() if op[0] != "equal"]
    chequea(not difs, f"texto del .docx idéntico al del render original: {len(ex)} bloques frente a {len(re_)}")
    for tag, i1, i2, j1, j2 in difs[:15]:
        print(f"   {tag}: original {ex[i1:i2][:3]} | docx {re_[j1:j2][:3]}")
    # --------------------------------------------------------------- 5. pendientes y ecuaciones
    pend_total = len(re.findall(r"\[PENDIENTE", " ".join(p[1] for p in P)))
    pend_hl = sum(1 for p in P for h in p[4] if "[PENDIENTE" in h)
    chequea(pend_total == pend_hl >= 2, f"{pend_total} marcadores [PENDIENTE] en el texto, {pend_hl} resaltados en amarillo")
    nom = sx.count("<m:oMath>")
    chequea(nom >= 5, f"{nom} objetos de ecuación OMML ({sx.count('<m:oMathPara>')} en párrafo propio)")
    print("\nResumen:", "TODO OK" if not fallos else f"{len(fallos)} FALLAS")
    return 0 if not fallos else 1


if __name__ == "__main__":
    a = sys.argv[1:]
    d = a[0] if a else str(TALLER / "informe-taller.docx")
    p = a[1] if len(a) > 1 else str(TALLER / "informe-taller-docx.pdf")
    sys.exit(main(d, p))
