#!/usr/bin/env python3
"""Informe del taller «Fábrica de Concentrado para Animales» (Normas ICONTEC) → HTML con KaTeX y figuras incrustadas.

Uso:
  render_informe_taller.py html <resultados_analisis.json> <salida.html> [paginas.json]
  render_informe_taller.py paginas <pdf> <claves.json> <paginas.json> [pdf_final]

Todas las cifras salen de resultados_analisis.json (y la matriz de selección, de ../seleccion/resultado_seleccion.txt).
Formato y flujo tomados de scripts/trabajo-practico/render_informe_final.py: HTML + KaTeX → Chrome en dos pasadas →
números de página con PyMuPDF. La primera pasada lee en qué página cae cada título, tabla y figura; la segunda llena
el contenido y las listas.
"""
import base64
import csv
import json
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parent / "seleccion"))
import figuras_informe_taller as F  # noqa: E402
from lectura_resultados import leer as leer_seleccion  # noqa: E402

CSV_PLAN = AQUI.parent / "matriz_aleatorizada.csv"


# ------------------------------------------------------------------------------------------ formato numérico
def fmt(v, nd=2):
    s = f"{v:.{nd}f}"
    if float(s) == 0:
        s = s.lstrip("-")
    return s.replace(".", ",").replace("-", "−")


def pv(p):
    return "&lt; 0,001" if p < 0.001 else fmt(p, 3)


def pct(v, nd=2):
    return fmt(100 * v, nd) + " %"


def pct1(v):
    return "&lt; 0,1 %" if 100 * v < 0.05 else fmt(100 * v, 1) + " %"


def iv(lo, hi, nd=2):
    return f"[{fmt(lo, nd)}; {fmt(hi, nd)}]"


def fr(p, k, res=None):
    """2^(p−k) con la resolución apilada."""
    if res:
        return f'<span class="fr">2<span class="ss"><span>{p}−{k}</span><span>{res}</span></span></span>'
    return f'<span class="fr">2<sup>{p}</sup></span>'


def bonito(n):
    n = re.sub(r"2\^\((\d)-(\d)\)_(\w+)", lambda m: fr(m[1], m[2], m[3]), n)
    n = re.sub(r"2\^(\d)", lambda m: f'<span class="fr">2<sup>{m[1]}</sup></span>', n)
    for a, b in ((" x ", " × "), ("replicas", "réplicas"), ("estandar", "estándar"), ("ybar", "ȳ"),
                 ("ln s2", "ln s²"), ("Diseno", "Diseño"), ("T=ABCDE", "T = ABCDE")):
        n = n.replace(a, b)
    return n


def img(png_bytes):
    return "data:image/png;base64," + base64.b64encode(png_bytes).decode()


CSS = """
@page { size: A4; margin: 25mm 20mm 22mm 30mm; }
body { font-family: Arial, Helvetica, sans-serif; font-size: 10.5pt; color: #0b0b0b; line-height: 1.45; }
h1 { font-size: 14pt; text-transform: uppercase; margin: 0 0 10px; text-align: center; page-break-before: always; }
h1.first { page-break-before: auto; }
h1.cont { page-break-before: auto; margin-top: 20px; page-break-after: avoid; }
h2 { font-size: 12pt; text-transform: uppercase; margin: 18px 0 6px; page-break-after: avoid; }
h3 { font-size: 11pt; margin: 14px 0 4px; page-break-after: avoid; }
h4 { font-size: 10.5pt; margin: 10px 0 3px; font-style: italic; page-break-after: avoid; }
p { margin: 0 0 7px; text-align: justify; }
.portada { text-align: center; page-break-after: always; padding-top: 30mm; }
.portada .t { font-size: 17pt; font-weight: bold; margin: 18mm 0 10mm; line-height: 1.35; }
.portada .a { font-size: 12pt; margin: 4mm 0; }
.portada .u { font-size: 12pt; margin-top: 30mm; line-height: 1.6; }
.prelim { page-break-after: always; }
.kw { margin-top: 8px; }
table { border-collapse: collapse; width: 100%; margin: 4px 0 6px; font-size: 9pt; page-break-inside: avoid; }
table.larga { page-break-inside: auto; }
thead { display: table-header-group; }
tr { page-break-inside: avoid; }
th { background: #e8e8e8; padding: 3px 5px; text-align: center; font-weight: bold; border: 1px solid #9a9a9a; }
td { border: 1px solid #9a9a9a; padding: 2px 5px; text-align: right; }
td.l, th.l { text-align: left; } td.c { text-align: center; }
table.peq { font-size: 8pt; } table.peq td, table.peq th { padding: 2px 3px; }
table.xs { font-size: 7.4pt; } table.xs td, table.xs th { padding: 2px 2px; }
tr.tot td { font-weight: bold; background: #f3f3f0; }
tr.sel td { background: #fdf3ec; font-weight: bold; }
.cap { font-size: 9pt; margin: 8px 0 2px; page-break-after: avoid; }
.tw { page-break-inside: avoid; }
.fuente { font-size: 8.5pt; color: #333; margin: 2px 0 12px; }
.fig { text-align: center; margin: 8px 0 2px; page-break-inside: avoid; }
.fig img { max-width: 100%; max-height: 100mm; }
.toc { page-break-inside: auto; } .toc tr { page-break-inside: avoid; }
.toc td { border: none; padding: 1px 4px; font-size: 10pt; text-align: left; }
.toc td.n { text-align: right; width: 10%; } .toc td.t { text-align: left; }
.toc tr.l1 td { font-weight: bold; padding-top: 5px; } .toc tr.l2 td.t { padding-left: 18px; } .toc tr.l3 td.t { padding-left: 36px; }
.nota { font-size: 9pt; color: #333; }
.cuadro { border: 1px solid #9a9a9a; padding: 6px 10px; margin: 8px 0; background: #f7f7f5; page-break-inside: avoid; }
.pend { background: #fff3b0; padding: 0 3px; font-weight: bold; }
ol, ul { margin: 3px 0 7px 22px; padding: 0; } li { margin: 2px 0; text-align: justify; }
.bib p { text-align: left; padding-left: 24px; text-indent: -24px; margin: 0 0 6px; }
.katex-display { margin: 4px 0 8px; } .katex { font-size: 1.02em; }
.fr { white-space: nowrap; } .ss { display: inline-block; vertical-align: -0.45em; line-height: 1; font-size: 0.72em; text-align: left; margin-left: 1px; }
.ss span { display: block; }
code { font-family: Consolas, 'Courier New', monospace; font-size: 0.92em; background: #f3f3f0; padding: 0 2px; }
"""

PEND = lambda t: f'<span class="pend">[PENDIENTE: {t}]</span>'


class Doc:
    def __init__(self, paginas):
        self.h, self.secs, self.figs, self.tabs = [], [], [], []
        self.pag = paginas or {}
        self.num = {}
        self.cited = set()

    def _scan(self, s):
        for m in re.finditer(r"\[\[([TF]):(\w+)\]\]", s):
            self.cited.add(m[1] + ":" + m[2])

    def add(self, s):
        self._scan(s)
        self.h.append(s)

    def sec(self, nivel, num, titulo, cap=False, cls=""):
        self.secs.append((nivel, num, titulo))
        tag = "h1" if cap else ("h2" if nivel == 2 else "h3")
        cls = cls or ("cont" if cap else "")
        c = f' class="{cls}"' if cls and cls != "salto" else ""
        self.h.append(f'<{tag}{c}>{(num + " ") if num else ""}{titulo}</{tag}>')

    def fig(self, key, src, titulo, fuente="elaboración propia.", ancho=None):
        assert "F:" + key in self.cited, f"figura {key} no citada antes de aparecer"
        self.figs.append(titulo)
        n = len(self.figs)
        self.num["F:" + key] = n
        est = f' style="width:{ancho}mm"' if ancho else ""
        self.h.append(f'<div class="fig"><div class="cap"><b>Figura {n}.</b> {titulo}</div><img src="{src}"{est}>'
                      f'<div class="fuente">Fuente: {fuente}</div></div>')

    def tab(self, key, titulo, head, rows, fuente="elaboración propia.", cls="", left=(0,), tot=(), sel=()):
        assert "T:" + key in self.cited, f"tabla {key} no citada antes de aparecer"
        self.tabs.append(titulo)
        n = len(self.tabs)
        self.num["T:" + key] = n
        th = "".join(f'<th class="l">{h}</th>' if i in left else f"<th>{h}</th>" for i, h in enumerate(head))
        trs = []
        for k, r in enumerate(rows):
            tds = "".join(f'<td class="l">{c}</td>' if i in left else f"<td>{c}</td>" for i, c in enumerate(r))
            c = "tot" if k in tot else ("sel" if k in sel else "")
            trs.append(f'<tr class="{c}">{tds}</tr>')
        bloque = (f'<div class="cap"><b>Tabla {n}.</b> {titulo}</div><table class="{cls}"><thead><tr>{th}</tr></thead>'
                  f'<tbody>{"".join(trs)}</tbody></table><div class="fuente">Fuente: {fuente}</div>')
        self.h.append(bloque if "larga" in cls else f'<div class="tw">{bloque}</div>')

    def p(self, *ps):
        for t in ps:
            self.add(f"<p>{t}</p>")

    def ul(self, items, ordered=False):
        tag = "ol" if ordered else "ul"
        self.add(f"<{tag}>" + "".join(f"<li>{i}</li>" for i in items) + f"</{tag}>")

    def eq(self, latex):
        self.add(f"<p>$${latex}$$</p>")

    def resolver(self, html):
        def rep(m):
            k = m[1] + ":" + m[2]
            n = self.num[k]
            return f"{'Tabla' if m[1] == 'T' else 'Figura'} {n}"
        return re.sub(r"\[\[([TF]):(\w+)\]\]", rep, html)


def plano(t):
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"\s+", " ", t.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")).strip()


def toc_html(D):
    pag = D.pag
    rows = []
    for nivel, num, titulo in D.secs:
        key = f"{num} {titulo}".strip()
        rows.append(f'<tr class="l{nivel}"><td class="t">{key}</td><td class="n">{pag.get("sec:" + key, "")}</td></tr>')
    toc = '<table class="toc">' + "".join(rows) + "</table>"
    lt = "".join(f'<tr><td class="t">Tabla {i}. {t}</td><td class="n">{pag.get(f"tab:{i}", "")}</td></tr>' for i, t in enumerate(D.tabs, 1))
    lf = "".join(f'<tr><td class="t">Figura {i}. {t}</td><td class="n">{pag.get(f"fig:{i}", "")}</td></tr>' for i, t in enumerate(D.figs, 1))
    return toc, f'<table class="toc">{lt}</table>', f'<table class="toc">{lf}</table>'


# ------------------------------------------------------------------------------------------ contenido
def verificar_ejecucion(J):
    """Compara las 32 corridas del análisis con el plan (matriz_aleatorizada.csv)."""
    plan = list(csv.DictReader(open(CSV_PLAN, encoding="utf-8")))
    dis = 0
    for p, d in zip(plan, J["datos"]):
        if int(p["orden_corrida"]) != d["orden_corrida"] or int(p["orden_estandar"]) != d["orden_estandar"]:
            dis += 1
            continue
        if any(int(p[f]) != d[f] for f in "ABCDET"):
            dis += 1
    assert len(plan) == len(J["datos"]) == 32
    nb = sum(1 for d in J["datos"] if d["T"] == -1)
    na = sum(1 for d in J["datos"] if d["T"] == 1)
    rec = len({tuple(d[f] for f in "ABCDE") for d in J["datos"]})
    return dis, nb, na, rec


def anova_rows(m):
    rows = [["Modelo", fmt(m["modelo"]["SS"]), m["modelo"]["DF"], fmt(m["modelo"]["MS"]), fmt(m["modelo"]["F0"]), pv(m["modelo"]["P"])]]
    for a in m["anova"]:
        rows.append([a["SV"], fmt(a["SS"]), a["DF"], fmt(a["MS"]), fmt(a["F0"]), pv(a["P"])])
    rows.append(["Error", fmt(m["error"]["SS"]), m["error"]["DF"], fmt(m["error"]["MS"]), "", ""])
    rows.append(["Total", fmt(m["total"]["SS"]), m["total"]["DF"], "", "", ""])
    return rows


ANOVA_HEAD = ["SV", "SS", "DF", "MS", "F0", "P-Value"]


def coef_rows(m):
    rows = [["Constante", fmt(m["b0"]), "", fmt(m["EE_b0"]), "", "", "", ""]]
    for a in m["anova"]:
        rows.append([a["SV"], fmt(a["coef"]), fmt(a["efecto"]), fmt(a["EE_coef"]), fmt(a["t"]), pv(a["P"]), fmt(a["IC95_inf"]), fmt(a["IC95_sup"])])
    return rows


COEF_HEAD = ["Término", "Coeficiente", "Efecto", "EE del coef.", "t", "P-Value", "IC 95 % inf.", "IC 95 % sup."]


def ecuacion(m, nd=2):
    s = fmt(m["b0"], nd)
    for a in m["anova"]:
        c = a["coef"]
        s += (" − " if c < 0 else " + ") + fmt(abs(c), nd) + " " + a["SV"]
    return s


def ecuacion_tex(m, nd=2):
    s = fmt(m["b0"], nd).replace(",", "{,}").replace(chr(0x2212), "-")
    for a in m["anova"]:
        c = a["coef"]
        s += (" - " if c < 0 else " + ") + fmt(abs(c), nd).replace(",", "{,}") + r"\," + a["SV"]
    return s


def contenido(J, D, figs):
    MC, M1, M2 = J["modelo_completo"], J["M1"], J["M2"]
    ef = {e["termino"]: e for e in J["efectos"]}
    L = J["lenth"]
    cxn = J["control_x_ruido"]
    dl = {x["termino"]: x for x in cxn["deltas"]}
    gam = next(a for a in MC["anova"] if a["SV"] == "T")
    dsc = J["descriptivos"]
    S1 = M1["supuestos"]
    rec1, rec2 = M1["recetas"], M2["recetas"]
    a1 = {a["SV"]: a for a in M1["anova"]}
    a2 = {a["SV"]: a for a in M2["anova"]}
    ac = {a["SV"]: a for a in MC["anova"]}
    sel = leer_seleccion()
    REGLA = J['regla_reduccion'].replace('<', '&lt;'); REGLA = REGLA[0].lower() + REGLA[1:]
    mat = {d["id"]: d for d in sel["matriz"]}
    dis, nb, na, nrec = verificar_ejecucion(J)
    pq = M1["prueba_previa"]
    hist = M1["historico"]
    opt = cxn["caso_mas_optimista"]
    V1, V2 = M1["vertices_ADE"], M2["vertices_ADE"]
    R2c = fr(6, 1, "VI")

    # ================================================================ portada
    D.add(f"""<div class="portada">
<div class="a">UNIVERSIDAD NACIONAL DE COLOMBIA<br>Facultad de Minas · Sede Medellín<br>Diseño de Experimentos Avanzados (3008475)</div>
<div class="t">INFORME DEL TALLER «FÁBRICA DE CONCENTRADO PARA ANIMALES»:<br>DISEÑO ROBUSTO DE LA DENSIDAD CON UN ARREGLO COMBINADO {R2c}</div>
<div class="a" style="margin-top:14mm">JUAN ESTEBAN RODRÍGUEZ OCHOA<br>SEBASTIÁN ZAPATA HENAO</div>
<div class="a" style="margin-top:10mm">Profesora: Faviana Gutiérrez Rôa</div>
<div class="u">Medellín<br>2026</div>
</div>""")
    TOC = "@@TOC@@"
    D.add(TOC)

    # ================================================================ resumen
    D.add('<h1 class="first" style="page-break-before:always">Resumen</h1>')
    D.p(f"""El caso «Fábrica de Concentrado para Animales» plantea reducir la variabilidad de la densidad del concentrado y centrarla en
460 g/dm³ (tolerancia ± 20) con cinco factores controlables (A–E) y un factor de ruido, el porcentaje de almidón en las harinas (T), con un
máximo de 40 corridas. Se eligió un diseño robusto de arreglo combinado {R2c} con T = ABCDE, de 32 corridas, tras comparar nueve candidatos con una
matriz ponderada. Las 32 corridas se ejecutaron según el plan. El modelo reducido M1 (A, D, E, T y AD) ajusta con R² = {pct(M1['R2'])}, R² de
predicción = {pct(M1['R2_pred'])} y S = {fmt(M1['S'])} g/dm³, y sus supuestos se cumplen. El almidón explica el {fmt(ef['T']['contrib_pct'], 1)} % de la variación
(efecto de T: {fmt(ef['T']['efecto'])} g/dm³); siguen la grasa (A), el agua (E) y la interacción grasa × temperatura (AD). Ninguna interacción control × ruido
es significativa al 5 % (prueba conjunta: F0 = {fmt(cxn['F_conjunta_5_CxN']['F0'])}; P = {fmt(cxn['F_conjunta_5_CxN']['P'], 3)}), de modo que ninguna receta de A–E hace la densidad
insensible al almidón: la brecha entre almidón bajo y alto es de {fmt(rec1[0]['brecha_T_bajo_menos_T_alto'])} g/dm³ (de {fmt(M2['region']['brecha_minima']['brecha'])} en el caso más favorable de M2), frente a una
tolerancia de 40 de ancho. Con almidón bajo el proceso ya queda centrado. Se recomienda actuar sobre la materia prima y ejecutar las 8 corridas de reserva
como confirmación.""")
    D.add('<p class="kw"><b>Palabras clave:</b> diseño robusto, arreglo combinado, factorial fraccionado, interacción control × ruido, densidad, extrusión.</p>')

    # ================================================================ introducción
    D.sec(1, "", "Introducción", cap=True)
    D.p("""La densidad es una característica de calidad del concentrado para animales que el cliente percibe de forma directa: un saco de
alta densidad se ve semivacío y uno de baja densidad se ve muy lleno. En el caso «Fábrica de Concentrado para Animales» (Tort-Martorell, Grima y Marco,
actualizado por Correa Espinal y Gutiérrez Rôa, 2026) se pide encontrar las condiciones de operación que minimizan la variabilidad de la densidad y la
mantienen centrada en su valor nominal, con un máximo de 40 experimentos en un simulador del proceso.""")
    D.p("""Este informe documenta la solución del taller: el planteamiento del problema (capítulo 1), la justificación del diseño experimental
(capítulo 2), el plan experimental y su ejecución (capítulo 3), el análisis e interpretación de los datos (capítulo 4), la validación de supuestos
(capítulo 5), las conclusiones (capítulo 6) y las recomendaciones (capítulo 7). Los anexos traen los datos de las 32 corridas, los residuos y los
detalles de reproducibilidad. Las hipótesis se escriben como H<sub>0</sub> y H<sub>A</sub>, las tablas ANOVA usan las columnas SV, SS, DF, MS, F0 y P-Value, y todos los resultados se
reportan tal como salen del análisis.""")

    # ================================================================ 1 planteamiento
    D.sec(1, "1.", "Planteamiento del problema", cap=True)
    D.sec(2, "1.1", "Contexto del caso")
    D.p("""La empresa FATDOG S.A. produce concentrado para animales desde 1991. Su producto principal es la comida para perros «Nyam-Guau», cuyas ventas se
estancaron. El área de mercadeo identificó dos quejas: los sacos tienen el peso correcto pero se ven demasiado llenos o demasiado vacíos, lo que genera
desconfianza, y un porcentaje pequeño pero significativo de perros rechaza el producto (Tort-Martorell et al., 2026).""")
    D.p("""El equipo de trabajo de la empresa sospechó que la causa es la densidad del concentrado y, sobre todo, su variabilidad. Un estudio de un mes, con
300 muestras (10 por día), dio una densidad media de 470,13 g/dm³ y una desviación estándar de 68,82 g/dm³. La densidad óptima es de 460 g/dm³, con una
tolerancia de ± 20 g/dm³, es decir, de 440 a 480 g/dm³ (Tort-Martorell et al., 2026).""")
    D.sec(2, "1.2", "Variables y restricciones")
    D.p("""La respuesta es la densidad Y del concentrado (g/dm³). El equipo seleccionó seis variables. Cinco son controlables en la línea de producción:
el porcentaje de grasa añadida a las harinas (A), el caudal de alimentación (B, solo 40 o 60 rpm), la apertura del plato de restricción (C), la temperatura de
la mezcla a la entrada del extrusor (D) y el caudal de agua añadida en el acondicionamiento (E). La sexta es el porcentaje de almidón en las harinas (T), que
depende de la partida, el origen y el proveedor de la harina y no se controla en producción; en el simulador sí se puede fijar (bajo, 55–65 %, o alto, 65–75 %),
y por eso se estudia como factor de ruido.""")
    D.p("""Las condiciones actuales son A = 2 %, B = 60 rpm, C = 80 %, D = 85 °C y E = 250 l/min, con T sin controlar. El caso impone un máximo de 40 experimentos
en total, por costo y para no interferir con la producción (Tort-Martorell et al., 2026).""")
    D.sec(2, "1.3", "Objetivo")
    D.p("""Encontrar los niveles de los factores A–E que minimicen la variabilidad de la densidad transmitida por el almidón (T) y mantengan la media centrada en
460 g/dm³. Es un problema de diseño robusto (de parámetro): se busca que la densidad sea insensible al factor de ruido.""")

    # ================================================================ 2 justificación
    D.sec(1, "2.", "Justificación del diseño experimental", cap=True)
    D.sec(2, "2.1", "Por qué un diseño robusto")
    D.p("""Con un factor de ruido z (aquí T) y factores de control x<sub>i</sub>, el enfoque de la superficie de respuesta ajusta un solo modelo con los controles, el ruido y sus
interacciones (Montgomery, 2004, §11-7.2):""")
    D.eq(r"y=\beta_0+\sum \beta_i x_i+\sum \beta_{ij}x_ix_j+\gamma z+\sum \delta_i x_i z+\varepsilon")
    D.p("""La media es la parte del modelo sin z y la varianza transmitida por el ruido es
$V_z(y)=\\sigma_z^2\\left(\\gamma+\\sum \\delta_i x_i\\right)^2+\\sigma^2$. Los controles solo pueden reducir la variabilidad si algún $\\delta_i\\neq 0$, es decir, si existe una
interacción control × ruido; sin ella «no existe problema de diseño robusto» (Montgomery, 2004, §11-7.1; Gutiérrez Pulido y De la Vara, 2008, p. 301). Por eso el criterio de
mayor peso en la selección fue poder estimar esas interacciones, lo que exige fijar T como un factor más del experimento.""")
    D.sec(2, "2.2", "Candidatos, criterios y matriz de selección")
    D.p("""Los diseños compactos que cumplen las restricciones del caso (máximo de 40 corridas, B y T de solo dos niveles, T fijable en el experimento) son nueve. Entre ellos están el arreglo
combinado {c} con T = ABCDE (D1), el cruzado {d} × T (D2), D1 más cuatro puntos centrales (D6), el diseño por etapas con arreglo ortogonal L8 × T y doblez (D3), el cruzado L8 × T de Taguchi (D5) y la fracción combinada {e}
estándar (D4); los diseños D7 a D9 tratan T sin controlar, como bloque o como réplica aleatoria. Se descartaron de entrada el factorial completo 2<sup>6</sup> (64 corridas), la superficie de respuesta
(puntos axiales y B de dos niveles), los factoriales 3<sup>k</sup> y los diseños de mezclas y de parcelas divididas, porque no cumplen los requisitos o no responden al objetivo.
Cada candidato se calificó de 1 a 5 en nueve criterios ponderados ([[T:criterios]]), y el total es el promedio ponderado; los puntajes salen de las rúbricas del documento de selección y los pesos son juicio del equipo.""".format(
        c=fr(6, 1, "VI"), d=fr(5, 1, "V"), e=fr(6, 2, "IV")))
    D.tab("criterios", "Criterios de selección y sus pesos", ["Criterio", "Peso", "Tipo de puntaje"], [
        ["C1 Interacciones control × ruido estimables y libres de alias", "25", "Medido"],
        ["C2 Efectos principales libres", "15", "Medido"],
        ["C3 Interacciones control × control libres", "10", "Medido"],
        ["C4 Pureza de alias de orden superior", "5", "Medido"],
        ["C5 Precisión: gl de error limpios y error estándar", "10", "Mixto"],
        ["C6 Economía de corridas y reserva", "15", "Medido"],
        ["C7 Modelos de media y varianza para optimizar", "10", "Juicio"],
        ["C8 Supuestos que exige", "5", "Juicio"],
        ["C9 Respaldo bibliográfico del curso", "5", "Juicio"]],
        fuente="elaboración propia (selección del diseño experimental del taller).", left=(0, 2), cls="peq")
    D.p(f"""La matriz resultante ([[T:matriz]]) da a D1 un total de {coma(mat['D1']['total'])} sobre 5; le siguen D2 y D6 con {coma(mat['D2']['total'])} y D3 con {coma(mat['D3']['total'])}.""")
    head = ["Diseño"] + [f"C{j + 1}<br>({w})" for j, w in enumerate((25, 15, 10, 5, 10, 15, 10, 5, 5))] + ["Total"]
    rows = [[bonito(d["nombre"])] + [coma(x) for x in d["puntajes"]] + [f"<b>{coma(d['total'])}</b>"] for d in sel["matriz"]]
    D.tab("matriz", "Matriz de selección del diseño (pesos base; escala de 1 a 5)", head, rows,
          fuente="elaboración propia (resultado_seleccion.txt).", cls="peq", sel=(0,))
    mc = sel["mc"]
    pp = dict(sel["pert_puntajes"])
    D.p(f"""Para saber cuánto depende la elección de los pesos se probaron siete escenarios de pesos (D1 queda primero en todos) y se generaron 20 000 vectores de pesos al azar
(Dirichlet, semilla 20261126): D1 gana el {coma(mc['D1'][0])} % de las veces y el {coma(dict(sel['mc_restringido'])['D1'])} % si se exige que C1 sea el criterio de mayor peso. Para que gane D3 (16 + 16 corridas por etapas), el
peso de la economía (C6) tendría que subir de 15 a {sel['umbral'][0]}. La parte menos firme es la ventaja de D1 sobre D2, de solo {coma(sel['margen'])} puntos: bajo perturbación de los puntajes de
juicio D2 gana el {coma(dict(sel['pert_puntajes'])['D2'])} % de las veces. Lo firme es que gana la familia de 32 corridas con alta resolución (D1, D2 y D6).""")
    D.sec(2, "2.3", "Comparación entre D1 y D2")
    D.p("""D2 corre la misma media fracción de los controles (16 recetas) dos veces, una con cada nivel de T; D1 corre las 32 recetas, porque con T = ABCDE las 16 corridas con T alto son la
fracción principal y las 16 con T bajo son la fracción alterna. Los aspectos técnicos se comparan en la [[T:d1d2]].""")
    D.tab("d1d2", "Comparación técnica entre los diseños D1 y D2", ["Aspecto", "D1", "D2"], [
        ["Recetas de control distintas", "32 (2<sup>5</sup> completo)", "16 (media fracción)"],
        ["Alias de las interacciones control × control", "Interacciones de orden 4, p. ej. AB = CDET", "Triples de control, p. ej. AB = CDE"],
        ["Alias de las interacciones control × ruido", "Orden 4, p. ej. AT = BCDE", "Orden 5, p. ej. AT = BCDET"],
        ["Varianza de cada efecto", "σ²/8", "σ²/8"],
        ["gl de error con el modelo de 22 términos", "10", "10"],
        ["Análisis posibles", "Modelo de respuesta", "Modelo de respuesta y análisis de Taguchi por receta"]],
        fuente="elaboración propia (selección del diseño experimental del taller).", left=(0, 1, 2))
    D.p("""En información técnica D1 iguala o supera a D2 en todos los renglones; la única diferencia a favor de D2 es el formato de análisis. Con solo dos datos por receta (T bajo y T alto), la media, la desviación
estándar y la razón señal/ruido de cada receta son transformaciones de los mismos dos datos y no aportan nada que el modelo de respuesta no dé: el efecto del almidón en un punto de control x es proporcional a
γ + Σδ<sub>i</sub>x<sub>i</sub>, y de ahí sale V<sub>z</sub>(y) (Montgomery, 2004, §11-7.2). Además, la literatura coincide en las críticas al enfoque cruzado de Taguchi: la razón señal/ruido mezcla en un solo número el
efecto sobre la media y sobre la varianza, y los arreglos internos suelen ser de resolución III (Montgomery, 2004, §11-7.1, críticas 2 y 3). Gutiérrez Pulido y De la Vara (2008, cap. 9, pp. 307–309) describen el arreglo
interno × externo con la media, la desviación estándar y la razón señal/ruido, y citan como alternativa (p. 307) los factoriales clásicos que tratan los ruidos como factores más y permiten estudiar la interacción control × ruido, que es
el enfoque combinado de D1. Lo que daría D2 se reconstruye con el modelo ajustado a D1 (tabla de media, brecha y desviación predichas por receta, sección 4.8).""")
    D.sec(2, "2.4", "Diseño elegido")
    D.p(f"""Se usó el <b>arreglo combinado {R2c}</b> (diseño D1) con generador T = ABCDE y relación de definición I = ABCDET, <b>32 corridas</b> (Montgomery, 2004, cap. 8, Tabla XII(g), con T en el lugar de la sexta letra) y
<b>8 corridas de reserva</b> hasta el límite de 40. Los cinco controles forman un 2<sup>5</sup> completo (32 recetas de control distintas) y T queda 16 veces en cada nivel. El diseño estima 22 parámetros ortogonales
(la media, los 6 efectos principales y las 15 interacciones dobles) y deja 10 grados de libertad para el error con las interacciones de tres o más factores, que se suponen despreciables.""")
    D.p("""Estructura de alias: los efectos principales quedan aliados con interacciones de cinco factores y las interacciones dobles con interacciones de cuatro (por ejemplo, T = ABCDE, A = BCDET, AT = BCDE y AB = CDET).
Por tanto, los seis efectos principales, las cinco interacciones control × ruido y las diez interacciones control × control se estiman libres de alias de orden 2 o menor. No se escogieron diseños de 16 corridas
porque ninguna fracción regular 2<sup>6−2</sup> deja libres a la vez los principales y las cinco interacciones con T, ni uno de 64 corridas, que excede el límite del caso.""")

    # ================================================================ 3 plan experimental
    D.sec(1, "3.", "Plan experimental", cap=True)
    D.sec(2, "3.1", "Factores y niveles")
    D.p("""Los niveles de los factores se fijaron con la [[T:factores]], que parte de la Tabla 1 del caso (diferencias mínima y máxima entre niveles para que el efecto sea apreciable y se pueda suponer linealidad).""")
    D.tab("factores", "Factores, niveles y restricciones del caso", ["Factor", "Tipo", "Rango del caso", "Dif. mín. / máx.", "Nivel −1", "Nivel +1", "Separación"], [
        ["A — % de grasa añadida", "Controlable", "0 % a 5 % (continuo)", "0,2 / 2", "1,0", "3,0", "2"],
        ["B — Caudal de alimentación (rpm)", "Controlable", "Solo 40 o 60 rpm", "—", "40", "60", "20"],
        ["C — Apertura del plato de restricción (%)", "Controlable", "50 % a 100 % (continuo)", "5 / 20", "70", "90", "20"],
        ["D — Temperatura de entrada al extrusor (°C)", "Controlable", "70 °C a 90 °C (continuo)", "5 / 10", "80", "90", "10"],
        ["E — Caudal de agua (l/min)", "Controlable", "200 a 400 l/min (continuo)", "20 / 100", "200", "300", "100"],
        ["T — % de almidón en las harinas", "Ruido", "Bajo (55–65 %) o alto (65–75 %)", "—", "Bajo", "Alto", "—"]],
        fuente="Tort-Martorell et al. (2026), Tabla 1; niveles: elaboración propia.", left=(0, 1, 2), cls="peq")
    D.p("""Justificación de los niveles: (a) están centrados en las condiciones actuales (A = 2, C = 80, D = 85, E = 250), la región de operación conocida; (b) la separación entre niveles es igual a la diferencia máxima permitida,
la mayor señal posible sin salir de la zona en que el caso admite linealidad; (c) todos los niveles caen dentro del rango del caso (E = 200 es su límite inferior); y (d) todos se pueden fijar exactamente en el simulador (las barras avanzan de a
0,1 en A, 1 en C, 1 en D y 2 en E; B y T son selecciones discretas).""")
    D.sec(2, "3.2", "Modelo e hipótesis")
    D.p("""El modelo es el de la sección 2.1, con x<sub>i</sub> en unidades codificadas (−1/+1) y z = T:""")
    D.eq(r"y=\beta_0+\sum \beta_i x_i+\sum \beta_{ij}x_ix_j+\gamma z+\sum \delta_i x_i z+\varepsilon,\qquad E_z(y)=\text{parte del modelo sin }z,\qquad V_z(y)=\sigma_z^2\left(\gamma+\sum \delta_i x_i\right)^2+\sigma^2")
    D.p("""Para cada término se contrasta H<sub>0</sub>: efecto = 0 frente a H<sub>A</sub>: efecto ≠ 0 ([[T:hipotesis]]). Las hipótesis clave son las de las interacciones control × ruido δ<sub>A</sub>, …, δ<sub>E</sub> (AT, BT, CT, DT y ET).
Se declara el supuesto σ<sub>z</sub>² = 1, que equivale a lotes de almidón bajo y alto igual de frecuentes (el caso no lo dice).""")
    D.tab("hipotesis", "Hipótesis por grupo de términos", ["Términos", "H<sub>0</sub>", "H<sub>A</sub>", "Qué responde"], [
        ["Efectos principales de control (i = A, …, E)", "β<sub>i</sub> = 0", "β<sub>i</sub> ≠ 0", "Si el factor mueve la media"],
        ["Efecto del ruido", "γ = 0", "γ ≠ 0", "Si el almidón mueve la densidad"],
        ["Interacciones control × control", "β<sub>ij</sub> = 0", "β<sub>ij</sub> ≠ 0", "Si el efecto de un control depende de otro"],
        ["<b>Interacciones control × ruido (i = A, …, E)</b>", "<b>δ<sub>i</sub> = 0</b>", "<b>δ<sub>i</sub> ≠ 0</b>", "<b>Si algún control hace la densidad insensible al almidón</b>"]],
        left=(0, 1, 2, 3), cls="peq")
    D.sec(2, "3.3", "Aleatorización y protocolo de ejecución")
    D.p("""Las 32 corridas se ejecutaron en orden aleatorio fijo, con semilla 20261125, en una sola sesión. La matriz completa, con el orden de corrida y el orden estándar, está en el Anexo A ([[T:anexoA]]).
El protocolo fue: (1) correr las 32 corridas en ese orden; (2) antes de almacenar cada resultado, verificar que la fila mostrada por el simulador coincide con la planeada; (3) almacenar el resultado, anotar Y en la hoja de captura y pulsar «Nuevo»; (4) si se almacenara un valor equivocado, no se oculta ni se repite a escondidas, sino que se anota tal cual y se documenta la desviación; y (5) fuera de la prueba previa, no usar el simulador para tantear
combinaciones.""")
    D.sec(2, "3.4", "Prueba previa del simulador")
    o = pq["observados"]
    D.p(f"""Antes del diseño se corrió dos veces la misma combinación, en las condiciones actuales (A = 2,0; B = 60; C = 80; D = 85; E = 250) con T bajo y sin almacenar, para comprobar que el simulador tiene error aleatorio. Las dos repeticiones dieron
Y = {fmt(o[0])} y Y = {fmt(o[1])} g/dm³. Difieren, luego hay error aleatorio y el simulador sirve para el experimento. Estas dos lecturas no forman parte del diseño; se usan solo en la sección 4.10.""")
    D.sec(2, "3.5", "Verificación de la ejecución")
    D.p(f"""Se comparó cada una de las 32 corridas almacenadas con el plan aleatorizado, fila por fila (orden de corrida, orden estándar y niveles codificados de A–E y T): hubo {dis} discrepancias. Se ejecutaron {nb} corridas con T bajo y {na} con T alto,
y las {nrec} recetas de control son distintas, como se diseñó.""")
    D.sec(2, "3.6", "Corridas de reserva")
    D.p("""El plan reservó 8 corridas hasta el límite de 40, para decidir después de analizar las 32: 4 de confirmación en las condiciones recomendadas (2 con T bajo y 2 con T alto) y 4 de contingencia (por ejemplo, puntos centrales para revisar
curvatura o ampliar el diseño si hubiera alias que resolver). Su uso según los resultados se propone en la sección 7.2; no se han ejecutado.""")

    # ================================================================ 4 análisis
    D.sec(1, "4.", "Análisis e interpretación de los datos", cap=True)
    D.sec(2, "4.1", "Datos y descriptivos")
    D.p(f"""Los datos de las 32 corridas están en el Anexo A ([[T:anexoA]]). La [[T:descr]] resume la densidad observada, en total y por nivel de almidón. La suma de cuadrados total es {fmt(J['SST'])}.""")
    drow = lambda n, d: [n, d["n"], fmt(d["media"]), fmt(d["desv"]), fmt(d["min"]), fmt(d["max"])]
    D.tab("descr", "Estadísticos descriptivos de la densidad (g/dm³)", ["Conjunto", "n", "Media", "Desv. est.", "Mínimo", "Máximo"],
          [drow("Todas las corridas", dsc), drow("T bajo (55–65 %)", dsc["T_bajo"]), drow("T alto (65–75 %)", dsc["T_alto"])],
          fuente="elaboración propia con los datos de las 32 corridas.")
    D.p(f"""Con T bajo la densidad media es {fmt(dsc['T_bajo']['media'])} g/dm³ y con T alto es {fmt(dsc['T_alto']['media'])} g/dm³: el almidón separa las corridas en dos grupos cuyos rangos no se traslapan (el máximo con T alto, {fmt(dsc['T_alto']['max'])}, es menor
que el mínimo con T bajo, {fmt(dsc['T_bajo']['min'])}).""")
    D.sec(2, "4.2", "Efectos estimados")
    D.p(f"""Con 32 corridas se estiman 31 efectos; cada uno está aliado con otro término de orden complementario (I = ABCDET), de modo que la [[T:efectos]] muestra el término y su alias, el efecto estimado
(diferencia de medias entre el nivel +1 y el nivel −1), el coeficiente (efecto/2), la suma de cuadrados y el porcentaje de contribución a la suma total.""")
    rows = [[e["termino"], e["alias"], fmt(e["efecto"]), fmt(e["coef"]), fmt(e["SS"]), fmt(e["contrib_pct"])] for e in J["efectos"]]
    D.tab("efectos", "Efectos estimados y alias (I = ABCDET), ordenados por magnitud", ["Término", "Alias", "Efecto", "Coeficiente", "SS", "Contribución (%)"], rows,
          fuente="elaboración propia con los datos de las 32 corridas.", cls="larga peq", left=(0, 1))
    D.p(f"""Como no hay réplicas, el error se evalúa con el método de Lenth (Lenth, 1989; Montgomery, 2004, cap. 6), que estima el pseudo error estándar (PSE) con los efectos pequeños y de él obtiene un margen de error para un efecto individual (ME)
y otro simultáneo (SME). La [[T:lenth]] trae los valores.""")
    D.tab("lenth", "Método de Lenth para los 31 efectos", ["s<sub>0</sub>", "PSE", "gl", "ME", "SME"],
          [[fmt(L["s0"]), fmt(L["PSE"]), fmt(L["gl"]), fmt(L["ME"]), fmt(L["SME"])]], fuente="elaboración propia.", left=())
    D.p("""La [[F:seminormal]] muestra los efectos absolutos contra los cuantiles de una distribución seminormal: los efectos que se salen de la nube de puntos pequeños son los activos. La [[F:pareto]] ordena los efectos y marca ME y SME.""")
    D.fig("seminormal", img(figs["seminormal"]), "Gráfica seminormal de los efectos (los términos rotulados superan el ME)", ancho=120)
    D.fig("pareto", img(figs["pareto"]), "Diagrama de Pareto de los efectos absolutos con las líneas ME y SME de Lenth")
    D.p(f"""Superan el ME los términos T ({fmt(ef['T']['efecto'])}), A ({fmt(ef['A']['efecto'])}), E ({fmt(ef['E']['efecto'])}) y AD ({fmt(ef['AD']['efecto'])}); T, A y E superan también el SME, y AD queda entre ME y SME. El efecto de D
({fmt(ef['D']['efecto'])}) queda justo por debajo del ME ({fmt(L['ME'])}). Ninguna interacción control × ruido supera el ME: la mayor, ET, vale {fmt(ef['ET']['efecto'])}.""")
    D.sec(2, "4.3", "ANOVA del modelo completo")
    D.p(f"""El modelo completo tiene 21 términos: 6 efectos principales, 10 interacciones control × control y 5 interacciones control × ruido. El error (10 gl) sale de las interacciones de tres o más factores, supuestas despreciables.
La [[T:anova_c]] es la tabla ANOVA del modelo completo.""")
    D.tab("anova_c", "ANOVA del modelo completo (21 términos)", ANOVA_HEAD, anova_rows(MC), fuente="elaboración propia con los datos de las 32 corridas.", cls="larga", tot=(0,))
    D.p(f"""El modelo completo da S = {fmt(MC['S'])} g/dm³, R² = {pct(MC['R2'])}, R² ajustado = {pct(MC['R2_aj'])} y R² de predicción = {pct(MC['R2_pred'])}.""")
    D.sec(2, "4.4", "Reducción del modelo")
    D.p(f"""La regla de reducción se fijó antes de mirar el modelo reducido: {REGLA} Con ella, los términos con P &lt; 0,05 en el modelo completo son A (P {pv(ac['A']['P'])}), E (P {pv(ac['E']['P'])}), T (P {pv(ac['T']['P'])}) y AD (P {pv(ac['AD']['P'])}).
D entra por jerarquía de AD; en el modelo completo su P es {fmt(ac['D']['P'], 3)}. El modelo reducido M1 contiene entonces A, D, E, T y AD. La [[T:anova_m1]] es su ANOVA y la [[T:coef_m1]] da los coeficientes.""")
    D.tab("anova_m1", "ANOVA del modelo reducido M1 (A, D, E, T, AD)", ANOVA_HEAD, anova_rows(M1), fuente="elaboración propia con los datos de las 32 corridas.", tot=(0,))
    D.tab("coef_m1", "Coeficientes de M1 en unidades codificadas (−1/+1)", COEF_HEAD, coef_rows(M1), fuente="elaboración propia con los datos de las 32 corridas.", cls="peq")
    te = M1["terminos_eliminados"]
    D.p(f"""M1 tiene S = {fmt(M1['S'])} g/dm³, R² = {pct(M1['R2'])}, R² ajustado = {pct(M1['R2_aj'])}, R² de predicción = {pct(M1['R2_pred'])} y PRESS = {fmt(M1['PRESS'])}. La prueba conjunta de los {te['DF']} términos eliminados da
F0 = {fmt(te['F0'])} (P = {fmt(te['P'], 3)}; SS = {fmt(te['SS'])}): no se rechaza que todos valgan cero, es decir, eliminarlos no empeora el ajuste. La [[T:ajuste]] compara los tres modelos.""")
    D.tab("ajuste", "Medidas de ajuste del modelo completo, M1 y M2", ["Modelo", "Términos", "S (g/dm³)", "R² (%)", "R² ajustado (%)", "R² de predicción (%)", "PRESS"],
          [["Completo", len(MC["terminos"]), fmt(MC["S"]), fmt(100 * MC["R2"]), fmt(100 * MC["R2_aj"]), fmt(100 * MC["R2_pred"]), fmt(MC["PRESS"])],
           ["M1", len(M1["terminos"]), fmt(M1["S"]), fmt(100 * M1["R2"]), fmt(100 * M1["R2_aj"]), fmt(100 * M1["R2_pred"]), fmt(M1["PRESS"])],
           ["M2 (exploratorio)", len(M2["terminos"]), fmt(M2["S"]), fmt(100 * M2["R2"]), fmt(100 * M2["R2_aj"]), fmt(100 * M2["R2_pred"]), fmt(M2["PRESS"])]],
          fuente="elaboración propia.", sel=(1,))
    D.p(f"""El R² de predicción de M1 ({pct(M1['R2_pred'])}) es mayor que el del modelo completo ({pct(MC['R2_pred'])}) porque este último está sobreajustado: con 21 términos y 32 corridas, los términos que no aportan restan capacidad de predicción.""")
    D.p("En unidades codificadas, la ecuación de M1 es")
    D.eq(r"\hat y = " + ecuacion_tex(M1))
    u = M1["ecuacion_unidades_reales"]
    D.p(f"""y en unidades reales (A en %, D en °C, E en l/min; T sigue codificado como −1 para almidón bajo y +1 para alto), con cuatro decimales para poder usarla:""")
    D.add("<p style='text-align:center'>ŷ = " + fmt(u["const"], 4) + " " + "".join(
        (" − " if u[k] < 0 else " + ") + fmt(abs(u[k]), 4) + " " + k.replace("*", "·") for k in ("A", "D", "E", "T", "A*D")) + "</p>")
    D.sec(2, "4.5", "Interpretación de los efectos")
    D.p(f"""La [[F:principales]] muestra la densidad media en cada nivel de los seis factores y la [[F:ad]] la interacción AD.""")
    D.fig("principales", img(figs["principales"]), "Efectos principales sobre la densidad media (media de las 32 corridas en cada nivel)")
    D.ul([
        f"<b>Almidón (T).</b> Su efecto es {fmt(ef['T']['efecto'])} g/dm³: con almidón alto la densidad cae. Explica el {fmt(ef['T']['contrib_pct'], 1)} % de la variación total.",
        f"<b>Grasa (A).</b> Efecto de +{fmt(ef['A']['efecto'])} g/dm³: más grasa añadida aumenta la densidad.",
        f"<b>Agua (E).</b> Efecto de {fmt(ef['E']['efecto'])} g/dm³: más caudal de agua reduce la densidad.",
        f"<b>Grasa × temperatura (AD).</b> Efecto de {fmt(ef['AD']['efecto'])} g/dm³: el efecto de la grasa es mayor con la temperatura alta. Con D = 80 °C, subir A de 1,0 a 3,0 % cambia la densidad predicha por M1 en "
        f"{fmt(V1[4]['y_T_bajo'] - V1[0]['y_T_bajo'])} g/dm³ (con E = 200 y T bajo); con D = 90 °C, en {fmt(V1[6]['y_T_bajo'] - V1[2]['y_T_bajo'])} g/dm³.",
        "<b>Caudal de alimentación (B) y apertura del plato (C).</b> No se detectó efecto de B ni de C."])
    D.fig("ad", img(figs["ad"]), "Interacción grasa × temperatura (AD): densidad media según A para cada nivel de D", ancho=100)
    D.sec(2, "4.6", "Interacciones control × ruido")
    D.p(f"""Las hipótesis clave son H<sub>0</sub>: δ<sub>i</sub> = 0 frente a H<sub>A</sub>: δ<sub>i</sub> ≠ 0 (i = A, …, E). La [[T:cxn]] trae el efecto del ruido γ y las cinco δ del modelo completo, y la [[F:cxn]] las
cinco gráficas de interacción control × T.""")
    rows = [["γ (T)", fmt(gam["coef"]), fmt(gam["EE_coef"]), fmt(gam["IC95_inf"]), fmt(gam["IC95_sup"]), fmt(gam["F0"]), pv(gam["P"])]]
    for t in ("AT", "BT", "CT", "DT", "ET"):
        x = dl[t]
        rows.append([f"δ<sub>{t[0]}</sub> ({t})", fmt(x["coef"]), fmt(x["EE_coef"]), fmt(x["IC95_inf"]), fmt(x["IC95_sup"]), fmt(x["F0"]), pv(x["P"])])
    D.tab("cxn", "Efecto del ruido y las cinco interacciones control × ruido (modelo completo)", ["Parámetro", "Coeficiente", "EE", "IC 95 % inf.", "IC 95 % sup.", "F0", "P-Value"], rows,
          fuente="elaboración propia con los datos de las 32 corridas.")
    D.fig("cxn", img(figs["cxn"]), "Interacciones control × almidón: densidad media por nivel de cada control, con T bajo y con T alto (δ: coeficiente de la interacción)")
    cj = cxn["F_conjunta_5_CxN"]
    pot = J["potencia"]
    D.p(f"""<b>Ninguna δ es significativa al 5 %</b>, y las líneas de la figura son casi paralelas: el almidón actúa de forma prácticamente aditiva. La prueba conjunta de las cinco da F0 = {fmt(cj['F0'])} con {cj['DF']} y {MC['error']['DF']} gl
(P = {fmt(cj['P'], 3)}; SS = {fmt(cj['SS'])}). La mayor es ET, con δ<sub>E</sub> = {fmt(dl['ET']['coef'])}: su P es {fmt(dl['ET']['P'], 3)} en el modelo completo y {fmt(a2['ET']['P'], 3)} en M2.""")
    D.p(f"""<b>Potencia.</b> Con un error estándar de los coeficientes de {fmt(pot['EE_coef_modelo_completo'])} g/dm³, el experimento detectaba con potencia del 80 % (α = 0,05) un coeficiente de {fmt(pot['coef_detectable_alfa05_pot80'])} g/dm³ o mayor, cerca del
{fmt(100 * pot['coef_detectable_alfa05_pot80'] / abs(gam['coef']), 0)} % de |γ| = {fmt(abs(gam['coef']))} ({fmt(100 * pot['coef_detectable_alfa05_pot80'] / abs(gam['coef']), 1)} %). No se escapó una interacción de tamaño útil por falta de precisión.""")
    D.sec(2, "4.7", "Modelo exploratorio M2")
    D.p(f"""M2 es M1 más el término ET, el de menor P entre las interacciones control × ruido. <b>Es un modelo exploratorio</b>: ET no cumple la regla de reducción (P = {fmt(ac['ET']['P'], 3)} en el modelo completo) y se conserva solo para medir cuánto se ganaría
si esa interacción fuera real. La [[T:anova_m2]] y la [[T:coef_m2]] traen su ANOVA y sus coeficientes.""")
    D.tab("anova_m2", "ANOVA del modelo exploratorio M2 (A, D, E, T, AD, ET)", ANOVA_HEAD, anova_rows(M2), fuente="elaboración propia con los datos de las 32 corridas.", tot=(0,))
    D.tab("coef_m2", "Coeficientes de M2 en unidades codificadas (−1/+1)", COEF_HEAD, coef_rows(M2), fuente="elaboración propia con los datos de las 32 corridas.", cls="peq")
    D.p(f"""M2 tiene S = {fmt(M2['S'])} g/dm³, R² = {pct(M2['R2'])}, R² ajustado = {pct(M2['R2_aj'])} y R² de predicción = {pct(M2['R2_pred'])} ([[T:ajuste]]).""")
    D.sec(2, "4.8", "Modelos de media y de varianza")
    c1 = lambda k: fmt(a1[k]["coef"])
    D.p(f"""<b>Modelo M1.</b> La media es E<sub>z</sub>(y) = {fmt(M1['b0'])} {'+' if a1['A']['coef'] >= 0 else '−'} {fmt(abs(a1['A']['coef']))}A {'+' if a1['D']['coef'] >= 0 else '−'} {fmt(abs(a1['D']['coef']))}D {'+' if a1['E']['coef'] >= 0 else '−'} {fmt(abs(a1['E']['coef']))}E {'+' if a1['AD']['coef'] >= 0 else '−'} {fmt(abs(a1['AD']['coef']))}AD
(variables codificadas), y la varianza transmitida por el almidón es V<sub>z</sub>(y) = σ<sub>z</sub>²γ² + σ², constante: ningún control cambia la varianza transmitida.""")
    D.p(f"""<b>Modelo M2.</b> La varianza es V<sub>z</sub>(y) = σ<sub>z</sub>²(γ + δ<sub>E</sub>·x<sub>E</sub>)² + σ². Como δ<sub>E</sub> es negativo, la pendiente del almidón es menor en valor absoluto con E = −1 (200 l/min).""")
    D.p(f"""La [[T:vert_m1]] y la [[T:vert_m2]] están al estilo de las tablas de Taguchi, pero <b>predichas por el modelo</b>: para las ocho combinaciones de A, D y E (con B y C en sus condiciones actuales, que no tienen efecto), traen la densidad
predicha con T bajo y con T alto, la media, la brecha entre ambas y la desviación total. Se supone σ<sub>z</sub>² = 1 (lotes de almidón bajo y alto igual de frecuentes; el caso no lo dice); la brecha y su reducción relativa no dependen de σ<sub>z</sub>².""")

    def vrows(V):
        return [[fmt(2 + v["A"], 1), 85 + 5 * v["D"], 250 + 50 * v["E"], fmt(v["y_T_bajo"]), fmt(v["y_T_alto"]), fmt(v["media"]), fmt(v["brecha"]), fmt(v["desv_total"])] for v in V]
    VH = ["A (%)", "D (°C)", "E (l/min)", "ŷ con T bajo", "ŷ con T alto", "Media E<sub>z</sub>(y)", "Brecha", "Desv. total"]
    D.tab("vert_m1", "Media, brecha y desviación total predichas por M1 para las 8 combinaciones de A, D y E (σ<sub>z</sub>² = 1)", VH, vrows(V1), fuente="elaboración propia con el modelo M1.", left=(), cls="peq")
    D.tab("vert_m2", "Media, brecha y desviación total predichas por M2 para las 8 combinaciones de A, D y E (σ<sub>z</sub>² = 1)", VH, vrows(V2), fuente="elaboración propia con el modelo M2.", left=(), cls="peq")
    D.p(f"""En M1 la brecha es la misma ({fmt(V1[0]['brecha'])}) y la desviación total también ({fmt(V1[0]['desv_total'])}) en las ocho combinaciones. En M2 la brecha es {fmt(V2[0]['brecha'])} con E = 200 l/min y {fmt(V2[1]['brecha'])} con E = 300 l/min.""")
    D.sec(2, "4.9", "Optimización y factibilidad")
    reg1, reg2 = M1["region"], M2["region"]
    D.p(f"""La brecha entre almidón bajo y alto es de {fmt(reg1['brecha_minima']['brecha'])} g/dm³ con M1 en cualquier punto de la región ensayada. En el mejor caso de M2 (E = 200 l/min) baja a {fmt(reg2['brecha_minima']['brecha'])}. La tolerancia mide 40 de ancho
(de 440 a 480). <b>Ninguna receta de la región ensayada mantiene la densidad dentro de tolerancia con los dos niveles de almidón.</b>""")
    D.p(f"""Aun en el caso más optimista, con las cinco δ en el extremo favorable de su intervalo de confianza del 95 % a la vez (suma de |δ| = {fmt(opt['suma_de_|delta|_en_el_limite_del_IC95'])}, pendiente mínima de {fmt(opt['pendiente_minima_|gamma|-suma'])}), la brecha mínima sería
{fmt(opt['brecha_minima_entre_niveles_de_T'])}: todo el ancho de la tolerancia ({fmt(opt['ancho_tolerancia'], 0)}), sin margen para el error (S ≈ {fmt(M1['S'], 0)}). Con T mitad y mitad, la media máxima alcanzable en la región es {fmt(reg1['media_maxima']['media_Ez'])}
(A = 3 %, D = 90 °C, E = 200 l/min), menor que 460.""")
    D.p("""Se evaluaron cuatro recetas ([[T:recetas]]): las condiciones actuales, R1 (centra la densidad con almidón bajo moviendo solo A), R2 (mínima pendiente y máxima media en la región) y R3 (mínima pendiente, centrada con almidón bajo). Las predicciones con sus
intervalos de confianza (IC) y de predicción (IP) del 95 % están en la [[T:pred_m1]] (M1) y la [[T:pred_m2]] (M2), y la brecha, la fracción dentro de 440–480 y la pérdida cuadrática E[(y − 460)²] en la [[T:met_m1]] y la [[T:met_m2]].
La fracción dentro de tolerancia se calcula con una distribución normal centrada en la predicción y desviación S; para la mezcla 50/50 se promedian las dos fracciones. La [[F:recetas]] muestra las predicciones con T bajo y con T alto de cada receta,
con su IP del 95 %, sobre la banda de tolerancia.""")
    D.tab("recetas", "Recetas evaluadas (unidades reales)", ["Receta", "A (%)", "B (rpm)", "C (%)", "D (°C)", "E (l/min)"],
          [[r["nombre"], fmt(r["real"]["A"], 1), r["real"]["B"], r["real"]["C"], r["real"]["D"], r["real"]["E"]] for r in rec1],
          fuente="elaboración propia.", left=(0,), cls="peq")

    def prow(r):
        n = r["nombre"].split(":")[0]
        b, a = r["T_bajo"], r["T_alto"]
        return [n, fmt(b["pred"]), iv(*b["IC95"]), iv(*b["IP95"]), fmt(a["pred"]), iv(*a["IC95"]), iv(*a["IP95"])]
    PH = ["Receta", "ŷ T bajo", "IC 95 %", "IP 95 %", "ŷ T alto", "IC 95 %", "IP 95 %"]
    D.tab("pred_m1", "Predicción de M1 con T bajo y con T alto, con IC e IP del 95 % (g/dm³)", PH, [prow(r) for r in rec1], fuente="elaboración propia con el modelo M1.", cls="xs", left=(0,))
    D.tab("pred_m2", "Predicción de M2 con T bajo y con T alto, con IC e IP del 95 % (g/dm³)", PH, [prow(r) for r in rec2], fuente="elaboración propia con el modelo M2.", cls="xs", left=(0,))

    def mrow(r):
        n = r["nombre"].split(":")[0]
        f, p = r["fraccion_440_480"], r["perdida_cuadratica_E[(y-460)^2]"]
        return [n, fmt(r["brecha_T_bajo_menos_T_alto"]), pct1(f["solo_T_bajo"]), pct1(f["solo_T_alto"]), pct1(f["mezcla_50_50"]), fmt(p["solo_T_bajo"]), fmt(p["solo_T_alto"]), fmt(p["mezcla_50_50"])]
    MH = ["Receta", "Brecha", "Dentro de 440–480: solo T bajo", "Solo T alto", "Mezcla 50/50", "Pérdida: solo T bajo", "Solo T alto", "Mezcla 50/50"]
    D.tab("met_m1", "Brecha, fracción dentro de 440–480 y pérdida cuadrática E[(y − 460)²] por receta, M1", MH, [mrow(r) for r in rec1], fuente="elaboración propia con el modelo M1.", cls="xs", left=(0,))
    D.tab("met_m2", "Brecha, fracción dentro de 440–480 y pérdida cuadrática E[(y − 460)²] por receta, M2", MH, [mrow(r) for r in rec2], fuente="elaboración propia con el modelo M2.", cls="xs", left=(0,))
    D.fig("recetas", img(figs["recetas"]), "Predicción con T bajo y con T alto de cada receta, con intervalo de predicción del 95 %, frente a la tolerancia de 440 a 480 g/dm³")
    r2m2 = rec2[2]
    D.p("Lecturas:")
    D.ul([
        f"<b>(i)</b> Con almidón bajo, las condiciones actuales ya predicen {fmt(rec1[0]['T_bajo']['pred'])} y R1 (A = 1,8 %, el resto igual) predice {fmt(rec1[1]['T_bajo']['pred'])}, con {pct1(rec1[1]['fraccion_440_480']['solo_T_bajo'])} dentro de tolerancia (M1).",
        f"<b>(ii)</b> Con mezcla 50/50, ninguna receta supera ≈ 49 % dentro de tolerancia (el máximo es {pct1(max(r['fraccion_440_480']['mezcla_50_50'] for r in rec1 + rec2))}), porque solo se puede centrar uno de los dos niveles de almidón.",
        f"<b>(iii)</b> R2 minimiza la pérdida cuadrática bajo mezcla ({fmt(r2m2['perdida_cuadratica_E[(y-460)^2]']['mezcla_50_50'])} frente a {fmt(rec2[0]['perdida_cuadratica_E[(y-460)^2]']['mezcla_50_50'])} de las condiciones actuales, M2), pero baja la fracción dentro de tolerancia a {pct1(r2m2['fraccion_440_480']['mezcla_50_50'])}, "
        "porque centra el promedio entre dos poblaciones separadas. Los dos criterios no coinciden."])
    D.sec(2, "4.10", "Contraste con información externa")
    pr = pq["prediccion"]
    D.p(f"""<b>Prueba previa.</b> La media de las dos repeticiones de la prueba previa es {fmt(pq['media_observada'])} g/dm³ frente a la predicción de M1 en esas condiciones con T bajo, {fmt(pr['pred'])} (IC 95 %: {iv(*pr['IC95'])}); la diferencia es {fmt(pq['diferencia'])}
(P = {fmt(pq['P'], 3)}). El modelo predice bien un punto interior de la región, y eso no da indicio de curvatura. Es una comprobación débil: solo hay 2 datos.""")
    D.p(f"""<b>Histórico.</b> Con el supuesto 50/50, M1 predice en las condiciones actuales una media de {fmt(hist['media_modelo(sigz2=1)'])} y una desviación de {fmt(hist['desv_modelo(sigz2=1)'])}; el caso reporta {fmt(hist['media_caso'])} y {fmt(hist['desv_caso'])}.
No coinciden. La media histórica se parece a la predicción con almidón bajo ({fmt(hist['media_modelo_T_bajo'])}). El supuesto de mezcla 50/50 no describe la planta, y la distribución real del almidón (σ<sub>z</sub>²) no se conoce. Se presenta como una limitación del análisis.""")

    # ================================================================ 5 supuestos
    D.sec(1, "5.", "Validación de supuestos", cap=True)
    D.p("""Los supuestos del modelo son que los residuos son normales, tienen varianza constante, son independientes y no hay atípicos. Se validan sobre el modelo reducido M1, con una prueba gráfica y una analítica para cada uno, y se menciona M2 donde difiere.""")
    D.sec(2, "5.1", "Normalidad")
    N1 = S1["normalidad"]
    D.p(f"""H<sub>0</sub>: los residuos son normales frente a H<sub>A</sub>: no lo son. La [[F:normalidad]] muestra la gráfica de probabilidad normal y el histograma de los residuos. La prueba de Shapiro-Wilk da W = {fmt(N1['shapiro_W'], 3)} (P = {fmt(N1['shapiro_P'], 3)}) y la de Anderson-Darling
A² = {fmt(N1['anderson_A2'], 3)} (P = {fmt(N1['anderson_P'], 3)}). No se rechaza H<sub>0</sub>.""")
    D.fig("normalidad", img(figs["normalidad"]), "Residuos de M1: gráfica de probabilidad normal e histograma")
    D.sec(2, "5.2", "Varianza constante")
    BP = S1["varianza_constante"]["breusch_pagan"]
    D.p(f"""H<sub>0</sub>: la varianza de los residuos es constante frente a H<sub>A</sub>: depende del factor o del valor ajustado. La [[F:res_aj_orden]] (izquierda) grafica los residuos contra los valores ajustados y la [[F:res_factores]] los grafica contra cada factor. La
[[T:bf]] trae la prueba de Brown-Forsythe por factor y por valor ajustado (mitad baja frente a mitad alta). La prueba de Breusch-Pagan da LM = {fmt(BP['LM'])} con {BP['DF']} gl (P = {fmt(BP['P'], 3)}). No se rechaza H<sub>0</sub>: todos los P son mayores que 0,05.""")
    bfr = [[k if k in "ABCDET" else "Valores ajustados", fmt(v["W"]), fmt(v["P"], 3), fmt(v["s_menos"]), fmt(v["s_mas"])] for k, v in S1["varianza_constante"]["brown_forsythe"].items()]
    D.tab("bf", "Prueba de Brown-Forsythe de igualdad de varianzas de los residuos de M1", ["Factor", "W", "P-Value", "S nivel −1", "S nivel +1"], bfr, fuente="elaboración propia con los residuos de M1.", left=(0,))
    D.fig("res_aj_orden", img(figs["res_aj_orden"]), "Residuos de M1 contra los valores ajustados (izquierda) y contra el orden de corrida (derecha)")
    D.fig("res_factores", img(figs["res_factores"]), "Residuos de M1 contra cada factor")
    D.sec(2, "5.3", "Independencia")
    I1, I2 = S1["independencia"], M2["supuestos"]["independencia"]
    D.p(f"""H<sub>0</sub>: los residuos son independientes del orden de corrida frente a H<sub>A</sub>: hay dependencia. La [[F:res_aj_orden]] (derecha) grafica los residuos contra el orden. El estadístico de Durbin-Watson es {fmt(I1['durbin_watson'])}; la autocorrelación de orden 1 es
{fmt(I1['autocorr_lag1'], 3)} (z = {fmt(I1['autocorr_lag1_z'])}; P = {fmt(I1['autocorr_lag1_P'], 3)}); la prueba de rachas da {I1['rachas']} rachas frente a {fmt(I1['rachas_esperadas'])} esperadas (P = {fmt(I1['rachas_P'], 3)}) y la correlación de
Spearman con el orden tiene P = {fmt(I1['spearman_orden_P'], 3)}. No se rechaza H<sub>0</sub> al 5 %, aunque la prueba de rachas queda cerca del límite. En M2 la autocorrelación de orden 1 es {fmt(I2['autocorr_lag1'], 3)} (P = {fmt(I2['autocorr_lag1_P'], 3)}): esa prueba sí la rechazaría al 5 %. Se
declara abiertamente, aunque M2 es solo un modelo exploratorio.""")
    D.sec(2, "5.4", "Atípicos")
    A1 = S1["atipicos"]
    D.p(f"""El mayor residuo estudentizado externo en valor absoluto es {fmt(A1['max_abs_res_estudentizado_externo'])}, en la corrida {A1['orden_corrida']}; su P con la corrección de Bonferroni es {fmt(A1['P_bonferroni'], 3)}. La distancia de Cook máxima es {fmt(A1['cook_max'], 3)}.
No hay atípicos. Los residuos de cada corrida están en el Anexo B ([[T:anexoB]]).""")
    D.sec(2, "5.5", "Efectos de dispersión")
    D.p("""Como complemento se buscaron efectos de dispersión con el estadístico de Box y Meyer (Montgomery, 2004, cap. 6, ej. 6-4): para cada término se calcula F* = ln(s²<sub>+</sub>/s²<sub>−</sub>), donde s<sub>+</sub> y s<sub>−</sub> son las desviaciones de los residuos de M1
con signo + y − del término, y se compara con una normal. La [[T:disp]] lista los 21 términos del modelo completo.""")
    dr = [[t["termino"], fmt(t["s_mas"]), fmt(t["s_menos"]), fmt(t["F_estrella"]), fmt(t["z"])] for t in S1["dispersion"]["tabla"]]
    D.tab("disp", "Efectos de dispersión: F* = ln(s<sup>2</sup><sub>+</sub>/s<sup>2</sup><sub>−</sub>) de los residuos de M1, ordenados por |z|", ["Término", "s<sub>+</sub>", "s<sub>−</sub>", "F*", "z"], dr, fuente="elaboración propia con los residuos de M1.", cls="larga peq")
    top = S1["dispersion"]["tabla"][0]
    D.p(f"""El mayor es {top['termino']} (z = {fmt(top['z'])}). Entre 21 comparaciones no es evidencia de un efecto de dispersión. No se detectan efectos de dispersión: tampoco por esa vía hay un control que reduzca la variabilidad.""")

    # ================================================================ 6 conclusiones
    D.sec(1, "6.", "Conclusiones", cap=True)
    D.ul([
        f"El experimento se ejecutó según el plan (32 de 32 corridas) y el modelo ajusta bien: M1 tiene R² = {pct(M1['R2'])}, R² ajustado = {pct(M1['R2_aj'])}, R² de predicción = {pct(M1['R2_pred'])} y S = {fmt(M1['S'])} g/dm³. Los supuestos se cumplen.",
        f"La densidad depende sobre todo del almidón (T: {fmt(ef['T']['efecto'])}; {fmt(ef['T']['contrib_pct'], 1)} % de la variación), después de la grasa (A: +{fmt(ef['A']['efecto'])}), el agua (E: {fmt(ef['E']['efecto'])}) y la interacción grasa × temperatura "
        f"(AD: {fmt(ef['AD']['efecto'])}, con D). El caudal de alimentación (B) y la apertura del plato (C) no mostraron efecto en los rangos ensayados.",
        f"Hipótesis clave: no se rechaza H<sub>0</sub> para ninguna interacción control × ruido al 5 %. El almidón actúa de forma prácticamente aditiva. La única con algún indicio es ET (P = {fmt(a2['ET']['P'], 3)}–{fmt(dl['ET']['P'], 3)}).",
        f"Por tanto, en la región ensayada <b>no existe una receta de A–E que haga la densidad insensible al almidón</b>. La brecha entre niveles de almidón ({fmt(reg2['brecha_minima']['brecha'], 1)} a {fmt(reg1['brecha_minima']['brecha'], 1)} g/dm³) duplica el ancho de la tolerancia (40). "
        "Corresponde al escenario (b) previsto en la sección 7 del plan experimental: no hay problema de diseño robusto con estos factores.",
        "Tampoco se detectaron efectos de dispersión.",
        f"Con almidón bajo (55–65 %) el proceso ya queda centrado: las condiciones actuales predicen {fmt(rec1[0]['T_bajo']['pred'])}, y con A = 1,8 % se predice {fmt(rec1[1]['T_bajo']['pred'])} con cerca del {fmt(100 * rec1[1]['fraccion_440_480']['solo_T_bajo'], 0)} % dentro de 440–480. "
        "El problema de variabilidad de la planta es, según estos datos, un problema de la materia prima.",
        "Limitaciones: (a) una sola réplica, por lo que el error sale de los términos eliminados; (b) dos niveles por factor, de modo que no se estima curvatura (solo la comprobación débil de la prueba previa); (c) σ<sub>z</sub>² es desconocido y el histórico no se reproduce con el supuesto 50/50; "
        "(d) las conclusiones valen solo dentro de los rangos ensayados; y (e) los datos son de un simulador."], ordered=True)

    # ================================================================ 7 recomendaciones
    D.sec(1, "7.", "Recomendaciones", cap=True)
    D.sec(2, "7.1", "Sobre la fuente de la variabilidad")
    D.ul([
        "<b>Actuar sobre la fuente.</b> Especificar o segregar la harina por contenido de almidón (usar lotes de 55–65 %) y operar con R1: A = 1,8 %, B = 60 rpm, C = 80 %, D = 85 °C, E = 250 l/min.",
        f"<b>Si no se puede controlar el almidón.</b> Ninguna receta de la región cumple la tolerancia. La única palanca, con evidencia marginal, es bajar el agua a 200 l/min, que reduciría la brecha de {fmt(reg1['brecha_minima']['brecha'], 1)} a {fmt(reg2['brecha_minima']['brecha'], 1)} "
        f"({fmt(100 * (reg1['brecha_minima']['brecha'] - reg2['brecha_minima']['brecha']) / reg1['brecha_minima']['brecha'], 0)} %). No resuelve el problema."], ordered=True)
    D.sec(2, "7.2", "Corridas de confirmación")
    r1b, r1a = rec1[1]["T_bajo"], rec1[1]["T_alto"]
    r2b, r2a = r2m2["T_bajo"], r2m2["T_alto"]
    D.p(f"""Las 8 corridas de reserva están <b>pendientes de ejecutar</b>. Se proponen 4 de confirmación de R1, 2 con T bajo y 2 con T alto, con las predicciones de M1: {fmt(r1b['pred'])} (IP 95 %: {iv(*r1b['IP95'])}) con T bajo y {fmt(r1a['pred'])} (IP 95 %: {iv(*r1a['IP95'])}) con T alto.
Las otras 4, opcionales, serían en R2 (2 con T bajo y 2 con T alto), para comprobar las predicciones del vértice con M2: {fmt(r2b['pred'])} y {fmt(r2a['pred'])}. Con dos repeticiones por nivel no se puede distinguir una diferencia de brecha de 6 g/dm³ (la de M1 frente a M2).
La [[T:confirm]] deja registrado el plan y el espacio para los resultados.""")
    rowsc = []
    for i, (nom, T, p, mod) in enumerate([("R1", "Bajo", r1b, "M1"), ("R1", "Bajo", r1b, "M1"), ("R1", "Alto", r1a, "M1"), ("R1", "Alto", r1a, "M1"),
                                           ("R2 (opcional)", "Bajo", r2b, "M2"), ("R2 (opcional)", "Bajo", r2b, "M2"), ("R2 (opcional)", "Alto", r2a, "M2"), ("R2 (opcional)", "Alto", r2a, "M2")], 1):
        rowsc.append([i, nom, T, mod, fmt(p["pred"]), iv(*p["IP95"]), '<span class="pend">[PENDIENTE]</span>'])
    D.tab("confirm", "Corridas de confirmación previstas (predicción e intervalo de predicción del 95 %, g/dm³)", ["Corrida", "Receta", "Almidón", "Modelo", "Predicción", "IP 95 %", "Y observada"], rowsc,
          fuente="elaboración propia; resultados " + PEND("resultados de confirmación") + ".", left=(1,), cls="peq")
    D.sec(2, "7.3", "Estudios futuros y factores sin efecto")
    D.ul([
        "<b>Estudios futuros.</b> Medir el almidón de cada lote como variable continua y ensayar un ajuste por lote (compensación anticipada). Explorar fuera de la región (A hasta 5 %) solo con nuevos experimentos, porque extrapolar el modelo lineal no está respaldado.",
        "<b>B y C.</b> Pueden fijarse por criterio económico u operativo, ya que no mostraron efecto. Corresponden a la «clase IV» de Gutiérrez Pulido y De la Vara (2008, p. 301): factores que no afectan ni la media ni la variabilidad, para los que se elige el nivel más económico."], ordered=True)

    # ================================================================ referencias
    D.sec(1, "", "Referencias", cap=True)
    bib = [
        "GUTIÉRREZ PULIDO, Humberto y DE LA VARA SALAZAR, Román. Análisis y diseño de experimentos. 2 ed. México: McGraw-Hill, 2008.",
        "LENTH, Russell V. Quick and easy analysis of unreplicated factorials. En: Technometrics. Vol. 31, no. 4 (1989); p. 469-473.",
        "MONTGOMERY, Douglas C. Diseño y análisis de experimentos. 2 ed. México: Limusa Wiley, 2004.",
        "TORT-MARTORELL, X.; GRIMA, P. y MARCO, L. Fábrica de Concentrado para Animales. Caso de estudio. Actualizado por CORREA ESPINAL, A. y GUTIÉRREZ RÔA, F. Universidad Nacional de Colombia, 2026."]
    D.add('<div class="bib">' + "".join(f"<p>{b}</p>" for b in bib) + "</div>")

    # ================================================================ anexos
    D.sec(1, "", "Anexos", cap=True, cls="salto")
    D.sec(2, "Anexo A.", "Matriz y datos de las 32 corridas")
    D.p("""La [[T:anexoA]] trae las 32 corridas en el orden en que se ejecutaron, con los niveles codificados (−1/+1; los niveles reales de cada factor están en la [[T:factores]]) y la densidad Y.""")
    rows = [[d["orden_corrida"], d["orden_estandar"]] + [("+1" if d[f] > 0 else chr(0x2212) + "1") for f in "ABCDET"] + [fmt(d["y"])] for d in J["datos"]]
    D.tab("anexoA", "Matriz de diseño en orden de corrida y densidad observada Y (g/dm³)", ["Orden de corrida", "Orden estándar", "A", "B", "C", "D", "E", "T", "Y"], rows,
          fuente="hoja de captura de las 32 corridas del simulador.", cls="larga peq", left=())
    D.sec(2, "Anexo B.", "Residuos por corrida")
    D.p("""La [[T:anexoB]] trae, para cada corrida, el valor observado, el ajustado por M1, el residuo y los residuos estandarizado y estudentizado externo.""")
    rows = [[r["orden_corrida"], r["orden_estandar"], fmt(r["y"]), fmt(r["ajustado"]), fmt(r["residuo"]), fmt(r["res_estandarizado"]), fmt(r["res_estudentizado"])] for r in S1["por_corrida"]]
    D.tab("anexoB", "Residuos de M1 por corrida", ["Orden de corrida", "Orden estándar", "Y", "Ajustado", "Residuo", "Res. estandarizado", "Res. estudentizado"], rows,
          fuente="elaboración propia con el modelo M1.", cls="larga peq", left=())
    D.sec(2, "Anexo C.", "Reproducibilidad y software")
    import numpy
    import scipy
    D.p(f"""El análisis se hizo en Python {sys.version.split()[0]} con numpy {numpy.__version__} y scipy {scipy.__version__}. Los archivos están en <code>talleres/taller-01-fabrica-concentrado/codigo/analisis/</code>:
<code>analisis_robusto.py</code> lee la hoja de captura de las 32 corridas y escribe <code>resultados_analisis.json</code>; <code>figuras_informe_taller.py</code>, <code>render_informe_taller.py</code> y <code>build_informe_taller.sh</code> generan este documento y
<code>verificar_informe_taller.py</code> comprueba que las cifras del documento coinciden con el JSON. El orden aleatorio de las corridas se generó con la semilla 20261125 (<code>codigo/matriz_diseno.py</code>), y la selección del diseño está en <code>codigo/seleccion/</code>
(Monte Carlo con semilla 20261126). Los datos de las 32 corridas están en <code>hoja-captura-corridas.xlsx</code>.""")
    D.p(f"""<b>Nota sobre el software.</b> El plan experimental preveía el análisis en Minitab; el análisis se hizo en Python y queda {PEND('verificación en Minitab')}.""")
    return


def coma(s):
    return s.replace(".", ",")


def build(json_path, salida, paginas_json=None):
    J = json.load(open(json_path))
    paginas = json.load(open(paginas_json)) if paginas_json else {}
    D = Doc(paginas)
    figs = {k: f(J) for k, f in F.FIGURAS.items()}
    contenido(J, D, figs)
    toc, lt, lf = toc_html(D)
    prelim = (f'<div class="prelim"><h1 class="first">Contenido</h1>{toc}</div>'
              f'<div><h1 class="first">Lista de tablas</h1>{lt}<h1 class="cont">Lista de figuras</h1>{lf}</div>')
    cuerpo = D.resolver("\n".join(D.h)).replace("@@TOC@@", prelim)
    html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Informe del taller · Fábrica de Concentrado para Animales</title>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/katex.min.css">
<script src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/katex.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/contrib/auto-render.min.js"></script>
<style>{CSS}</style></head><body>{cuerpo}
<script>document.addEventListener("DOMContentLoaded",function(){{renderMathInElement(document.body,{{delimiters:[{{left:"$$",right:"$$",display:true}},{{left:"$",right:"$",display:false}}],throwOnError:false}});}});</script>
</body></html>"""
    Path(salida).write_text(html, encoding="utf-8")
    claves = {"secs": [f"{num} {tit}".strip() for _, num, tit in D.secs],
              "tabs": [plano(t) for t in D.tabs], "figs": [plano(t) for t in D.figs]}
    json.dump(claves, open(str(salida) + ".claves.json", "w"), ensure_ascii=False, indent=1)
    print("html:", salida, "tablas:", len(D.tabs), "figuras:", len(D.figs), "secciones:", len(D.secs))


def paginas(pdf, claves, salida, final=None):
    import pymupdf
    k = json.load(open(claves))
    doc = pymupdf.open(pdf)
    norm = lambda s: re.sub(r"\s+", " ", s).upper()
    textos = [norm(p.get_text()) for p in doc]
    ini = next((i for i, t in enumerate(textos) if t.startswith("RESUMEN")), 0)
    pag = {}

    def buscar(frase, desde):
        frase = norm(frase)
        for i in range(desde, len(textos)):
            if frase in textos[i]:
                return i + 1
        return ""

    desde = ini
    for s in k["secs"]:   # los títulos van en orden: cada búsqueda parte de la página del anterior
        n = buscar(s, desde)
        pag["sec:" + s] = n
        if n:
            desde = n - 1
    for i, t in enumerate(k["tabs"], 1):
        pag[f"tab:{i}"] = buscar(f"Tabla {i}. {t[:22]}", ini)
    for i, t in enumerate(k["figs"], 1):
        pag[f"fig:{i}"] = buscar(f"Figura {i}. {t[:22]}", ini)
    json.dump(pag, open(salida, "w"), ensure_ascii=False, indent=1)
    vac = [x for x, v in pag.items() if v == ""]
    print("páginas:", len(doc), "sin página:", vac)
    if final:
        for i, page in enumerate(doc):
            if i:
                r = page.rect
                page.insert_text((r.width / 2 - 6, r.height - 28), str(i + 1), fontsize=9, fontname="helv", color=(0, 0, 0))
        doc.save(final, garbage=3, deflate=True)
        print("pdf final:", final)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "html":
        build(a[2], a[3], a[4] if len(a) > 4 else None)
    else:
        paginas(a[2], a[3], a[4], a[5] if len(a) > 5 else None)
