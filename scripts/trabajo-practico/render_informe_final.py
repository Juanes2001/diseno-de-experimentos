#!/usr/bin/env python3
"""Informe final del trabajo práctico (Normas ICONTEC): HTML con fórmulas (KaTeX) y figuras incrustadas.

Uso: render_informe_final.py <analisis_medicion.json> <analisis_piloto.json> <carpeta figuras 17 oct> <salida.html> [paginas.json]

El archivo paginas.json (opcional) trae los números de página de títulos, figuras y tablas obtenidos de
una primera impresión; con él se llenan el contenido y las listas de figuras y tablas (segunda pasada).
"""
import base64
import json
import math
import sys

import numpy as np
from scipy import stats

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import figuras_informe as F  # noqa: E402
from analiza_piloto import CONV, potencia  # noqa: E402

CUR = {"I1": "5 A", "I2": "6 A", "I3": "7 A"}
NOM = {"I1": "I₁\u00a0·\u00a05\u00a0A", "I2": "I₂\u00a0·\u00a06\u00a0A", "I3": "I₃\u00a0·\u00a07\u00a0A"}
FECHA = "6 de noviembre de 2026"


def f1(v, nd=1):
    if v is None:
        return "—"
    s = f"{v:.{nd}f}"
    return s.replace("-", "−").replace(".", ",")


def pv(p):
    if p < 1e-4:
        return "< 0,0001"
    return f1(p, 4)


def sci(p):
    if p < 1e-4:
        m, e = f"{p:.1e}".split("e")
        return f"{m.replace('.', ',')} × 10<sup>{int(e)}</sup>"
    return f1(p, 4)


def img(path):
    return "data:image/png;base64," + base64.b64encode(open(path, "rb").read()).decode()


CSS = """
@page { size: A4; margin: 25mm 20mm 22mm 30mm; }
body { font-family: Arial, Helvetica, sans-serif; font-size: 10.5pt; color: #0b0b0b; line-height: 1.45; }
h1 { font-size: 14pt; color: #0b0b0b; text-transform: uppercase; margin: 0 0 10px; text-align: center; page-break-before: always; }
h1.first { page-break-before: auto; }
h2 { font-size: 12pt; color: #0b0b0b; text-transform: uppercase; margin: 18px 0 6px; page-break-after: avoid; }
h3 { font-size: 11pt; color: #0b0b0b; margin: 14px 0 4px; page-break-after: avoid; }
h4 { font-size: 10.5pt; color: #0b0b0b; margin: 10px 0 3px; font-style: italic; page-break-after: avoid; }
p { margin: 0 0 7px; text-align: justify; }
.portada { text-align: center; page-break-after: always; padding-top: 30mm; }
.portada .t { font-size: 17pt; font-weight: bold; margin: 18mm 0 10mm; line-height: 1.35; }
.portada .a { font-size: 12pt; margin: 4mm 0; }
.portada .u { font-size: 12pt; margin-top: 30mm; line-height: 1.6; }
.prelim { page-break-after: always; }
.resumen { text-align: justify; }
.kw { margin-top: 8px; }
table { border-collapse: collapse; width: 100%; margin: 4px 0 6px; font-size: 9pt; page-break-inside: avoid; }
th { background: #e8e8e8; color: #0b0b0b; padding: 3px 5px; text-align: center; font-weight: bold; border: 1px solid #9a9a9a; }
td { border: 1px solid #9a9a9a; padding: 2px 5px; text-align: right; }
table.nw td { white-space: nowrap; }
td.l, th.l { text-align: left; } td.c { text-align: center; }
tr.tot td { font-weight: bold; background: #f3f3f0; }
.cap { font-size: 9pt; margin: 8px 0 2px; page-break-after: avoid; }
.cap b { font-weight: bold; }
.fuente { font-size: 8.5pt; color: #333; margin: 2px 0 12px; }
.fig { text-align: center; margin: 8px 0 2px; page-break-inside: avoid; }
.fig img { max-width: 100%; }
.toc td { border: none; padding: 1px 4px; font-size: 10pt; }
.toc td.n { text-align: right; width: 10%; } .toc td.t { text-align: left; }
.toc tr.l1 td { font-weight: bold; padding-top: 5px; } .toc tr.l2 td.t { padding-left: 18px; } .toc tr.l3 td.t { padding-left: 36px; }
.nota { font-size: 9pt; color: #333; }
.cuadro { border: 1px solid #9a9a9a; padding: 6px 10px; margin: 8px 0; background: #f7f7f5; }
ol, ul { margin: 3px 0 7px 22px; padding: 0; } li { margin: 2px 0; text-align: justify; }
.bib p { text-align: left; padding-left: 24px; text-indent: -24px; margin: 0 0 6px; }
.katex-display { margin: 4px 0 8px; } .katex { font-size: 1.02em; }
.mono { font-family: Consolas, 'Courier New', monospace; font-size: 8.6pt; white-space: pre; background: #f3f3f0; padding: 6px 8px; border: 1px solid #ddd; margin: 4px 0 8px; }
.anexo td { font-size: 7.8pt; padding: 1px 3px; }
"""


class Doc:
    def __init__(self, paginas):
        self.h, self.secs, self.figs, self.tabs = [], [], [], []
        self.nf = self.nt = 0
        self.pag = paginas or {}

    def add(self, s):
        self.h.append(s)

    def sec(self, nivel, num, titulo, cap=False):
        key = f"{num} {titulo}".strip()
        self.secs.append((nivel, num, titulo))
        tag = "h1" if cap else ("h2" if nivel == 2 else "h3")
        self.add(f'<{tag} id="s{len(self.secs)}">{(num + " ") if num else ""}{titulo}</{tag}>')

    def fig(self, src, titulo, fuente="Los autores."):
        self.nf += 1
        self.figs.append(titulo)
        self.add(f'<div class="fig"><div class="cap"><b>Figura {self.nf}.</b> {titulo}</div><img src="{src}">'
                 f'<div class="fuente">Fuente: {fuente}</div></div>')
        return self.nf

    def tab(self, titulo, head, rows, fuente="Los autores.", cls="", first_left=True, tot=(), izq=()):
        self.nt += 1
        self.tabs.append(titulo)
        th = "".join(f'<th class="l">{h}</th>' if ((i == 0 and first_left) or i in izq) else f"<th>{h}</th>" for i, h in enumerate(head))
        trs = []
        for k, r in enumerate(rows):
            tds = "".join(f'<td class="l">{c}</td>' if ((i == 0 and first_left) or i in izq) else f"<td>{c}</td>" for i, c in enumerate(r))
            trs.append(f'<tr class="{"tot" if k in tot else ""}">{tds}</tr>')
        self.add(f'<div class="cap"><b>Tabla {self.nt}.</b> {titulo}</div><table class="{cls}"><tr>{th}</tr>{"".join(trs)}</table>'
                 f'<div class="fuente">Fuente: {fuente}</div>')
        return self.nt

    def p(self, *ps):
        for t in ps:
            self.add(f"<p>{t}</p>")

    def eq(self, latex):
        self.add(f"<p>$${latex}$$</p>")

    def html(self):
        return "\n".join(self.h)


def toc_html(doc):
    pag = doc.pag
    rows = []
    for i, (nivel, num, titulo) in enumerate(doc.secs, 1):
        key = f"{num} {titulo}".strip()
        rows.append(f'<tr class="l{nivel}"><td class="t">{key}</td><td class="n">{pag.get("sec:" + key, "")}</td></tr>')
    toc = '<table class="toc">' + "".join(rows) + "</table>"
    lf = "".join(f'<tr><td class="t">Figura {i}. {t}</td><td class="n">{pag.get(f"fig:{i}", "")}</td></tr>' for i, t in enumerate(doc.figs, 1))
    lt = "".join(f'<tr><td class="t">Tabla {i}. {t}</td><td class="n">{pag.get(f"tab:{i}", "")}</td></tr>' for i, t in enumerate(doc.tabs, 1))
    return toc, f'<table class="toc">{lf}</table>', f'<table class="toc">{lt}</table>'


JSON_DISP = __file__.rsplit("/", 3)[0] + "/trabajo-practico/dispersion/estimacion_dispersion.json"


def decide(lo, hi, banda=10.0):
    """Decisión frente a la banda ±banda del IC de la diferencia (lo, hi)."""
    if -banda <= lo and hi <= banda:
        return "Conforme"
    if lo > banda or hi < -banda:
        return "Desviación"
    return "No concluyente"


def signo(v, nd=1):
    return ("+" if v > 0 else "") + f1(v, nd)


def build(json_med, json_pil, figdir, salida, paginas_json=None, json_disp=JSON_DISP):
    A = json.load(open(json_med))
    E = json.load(open(json_disp))
    P = json.load(open(json_pil))
    paginas = json.load(open(paginas_json)) if paginas_json else {}
    dias, res_all, glob = A["dias"], A["resumen"], A["globales"]
    R = res_all["fit_sech"]["por_corriente"]
    RG = res_all["fit_gauss"]["por_corriente"]
    RF = res_all["fwhm_sech"]["por_corriente"]
    pil = P["resumen"]["fit_sech|sin_R01"]
    pilc = pil["por_corriente"]
    tcrit = R["I1"]["t_crit"]

    # --- análisis complementarios ---------------------------------------------------------------
    # Wilcoxon por corriente
    wil = {c: stats.wilcoxon(np.array(R[c]["valores"]) - R[c]["tau0"]) for c in R}
    # hipótesis del factor del eje de retardo: τ = Δx/c en lugar de 2Δx/c (todos los anchos a la mitad)
    fac1 = {}
    for c in R:
        v = np.array(R[c]["valores"]) / 2
        n = v.size; m = v.mean(); s = v.std(ddof=1); se = s / np.sqrt(n)
        t0 = (m - R[c]["tau0"]) / se
        fac1[c] = {"media": m, "S": s, "t0": t0, "P": 2 * stats.t.sf(abs(t0), n - 1), "IC": [m - tcrit * se, m + tcrit * se]}
    # gaussiano con la referencia (b): la misma traza de fábrica leída como gaussiana, τ0,G = τ0 · F_GAUSS / F_SECH
    F_G, F_S = A["constantes"]["F_GAUSS"], A["constantes"]["F_SECH"]
    RGb = {}
    for c in R:
        v = np.array(RG[c]["valores"]); n = v.size; m = v.mean(); s_ = v.std(ddof=1); se = s_ / np.sqrt(n)
        tg = R[c]["tau0"] * F_G / F_S
        t0 = (m - tg) / se
        tc = RG[c]["t_crit"]
        RGb[c] = {"tau0": tg, "media": m, "S": s_, "EE": se, "dif": m - tg, "razon": m / tg, "t0": t0, "gl": n - 1, "t_crit": tc,
                  "P": 2 * stats.t.sf(abs(t0), n - 1), "IC": [m - tc * se, m + tc * se]}
    # Wilcoxon del gaussiano frente a (a) y (b)
    wilGa = {c: stats.wilcoxon(np.array(RG[c]["valores"]) - RG[c]["tau0"]) for c in R}
    wilGb = {c: stats.wilcoxon(np.array(RG[c]["valores"]) - RGb[c]["tau0"]) for c in R}
    # piloto frente a definitiva (Welch) en 5 A
    pv1 = np.array(pilc["I1"]["valores"]); dv1 = np.array(R["I1"]["valores"])
    welch = stats.ttest_ind(dv1, pv1, equal_var=False)
    dfw = (dv1.var(ddof=1) / 9 + pv1.var(ddof=1) / 5) ** 2 / ((dv1.var(ddof=1) / 9) ** 2 / 8 + (pv1.var(ddof=1) / 5) ** 2 / 4)
    # tiempos
    dur_all = sum((d["duraciones_min"] for d in dias.values()), [])
    entre_all = sum((d["entre_inicios_min"] for d in dias.values()), [])
    # potencia alcanzada con S real
    pot = {c: potencia(9, 10 / R[c]["S"]) for c in R}
    # cifras que el texto cita en forma de rango: salen de los datos, no se teclean
    cv_lo, cv_hi = min(R[c]["CV"] for c in R), max(R[c]["CV"] for c in R)
    dif_lo, dif_hi = min(R[c]["dif"] for c in R), max(R[c]["dif"] for c in R)
    ic_lo = min(R[c]["IC"][0] - R[c]["tau0"] for c in R)
    dd_lo, dd_hi = min(R[c]["delta_det"] for c in R), max(R[c]["delta_det"] for c in R)
    d_pil = R["I1"]["media"] - pilc["I1"]["media"]
    sesgo_f = [100 * (RF[c]["media"] / R[c]["media"] - 1) for c in R]
    sesgo_g = [100 * (RG[c]["media"] / R[c]["media"] - 1) for c in R]
    t0_min = min(RF[c]["t0"] for c in R)
    t0_todos = [R[c]["t0"] for c in R] + [RG[c]["t0"] for c in R] + [RGb[c]["t0"] for c in R]
    razon_todas = [R[c]["razon"] for c in R] + [RG[c]["razon"] for c in R] + [RGb[c]["razon"] for c in R]
    # Wilcoxon: las nueve diferencias deben tener el mismo signo para afirmarlo en el texto
    for c in R:
        assert all(x > 0 for x in np.array(RG[c]["valores"]) - RG[c]["tau0"]) and all(x > 0 for x in np.array(RG[c]["valores"]) - RGb[c]["tau0"])
        assert all(x > 0 for x in np.array(R[c]["valores"]) - R[c]["tau0"])
    p_wil_max = max(max(w[c].pvalue for c in R) for w in (wil, wilGa, wilGb))
    dd_g_lo, dd_g_hi = min(RG[c]["delta_det"] for c in R), max(RG[c]["delta_det"] for c in R)
    # estimación de la dispersión (JSON de la estimación; nada tecleado)
    CASO = "lente LA1131-B (5,3 mm), espejos sin dispersión"
    U = E["un_paso_sech2_vs_gauss"]
    ref = U[CASO]
    k_mas = [k for k in U if "LA1131-B" in k and "+300" in k][0]
    k_menos = [k for k in U if "LA1131-B" in k and "\u2212300" in k][0]
    k_1608 = [k for k in U if "LA1608-B" in k][0]
    k_1509 = [k for k in U if "LA1509-B" in k][0]
    NIV = ["5 A", "6 A", "7 A"]
    rs, rg = ref["resultados"]["sech2"], ref["resultados"]["gauss"]
    pct = lambda d: " / ".join(f1(100 * d[n]["fraccion_del_ensanche_explicada"], 0) for n in NIV)
    ens = lambda d: " / ".join("+" + f1(d[n]["ensanche_real_fs"], 1) for n in NIV)
    gdd_ref = ref["GDD_usado_fs2"]
    cubo_ref = [v for k, v in ref["partes_brazo_2_fs2"].items() if k.startswith("cubo")][0]
    pct_cubo = 100 * cubo_ref / ref["GDD_brazo_2_fs2"]
    inv = E["inverso"]
    fr = lambda caso, forma, n: f1(100 * U[caso]["resultados"][forma][n]["fraccion_del_ensanche_explicada"], 0)
    mas_s7, mas_g7, mas_s5, mas_g5 = fr(k_mas, "sech2", "7 A"), fr(k_mas, "gauss", "7 A"), fr(k_mas, "sech2", "5 A"), fr(k_mas, "gauss", "5 A")
    dw_lo, dw_hi = min(R[c]["DW"] for c in R), max(R[c]["DW"] for c in R)
    r2_min = min(t["fit_sech"]["r2"] for d in dias.values() for t in d["trazas"])
    r2_r03 = dias["I2"]["trazas"][2]["fit_sech"]["r2"]
    PAL = {5: "cinco", 6: "seis", 7: "siete", 8: "ocho", 9: "nueve", 10: "diez"}
    veces_banda = PAL[int(round(ic_lo / 10))]
    dpi = {c: abs(R[c]["media"] - pilc[c]["media"]) for c in R}
    rS = [RF[c]["S"] for c in R]

    D = Doc(paginas)
    toc_ph = "@@TOC@@"
    # ============================================================== portada
    D.add(f"""<div class="portada">
<div class="a">UNIVERSIDAD NACIONAL DE COLOMBIA<br>Facultad de Minas · Sede Medellín<br>Diseño de Experimentos Avanzados (3008475)</div>
<div class="t">VERIFICACIÓN DEL ANCHO DE PULSO DE UN LÁSER DE FEMTOSEGUNDOS CON UN AUTOCORRELADOR DE INTENSIDAD:<br>
DISEÑO DE COMPARACIÓN SIMPLE FRENTE A LA HOJA DE PRUEBAS DE FÁBRICA</div>
<div class="a">Informe final del trabajo práctico</div>
<div class="a" style="margin-top:14mm">JUAN ESTEBAN RODRÍGUEZ OCHOA<br>SEBASTIÁN ZAPATA HENAO</div>
<div class="a" style="margin-top:10mm">Profesora: Faviana Gutiérrez Rôa</div>
<div class="u">Medellín<br>{FECHA}</div>
</div>""")

    # ============================================================== resumen y abstract
    r1, r2, r3 = R["I1"], R["I2"], R["I3"]
    D.add('<div class="prelim">')
    D.add('<h1 class="first">Resumen</h1>')
    D.p(f"""Se verificó si un láser de fibra de femtosegundos (Calmar Carmel CFL-05RFF, 780 nm, 50 MHz, serie 881139) sigue entregando,
a tres corrientes de bombeo, los anchos de pulso que el fabricante midió en el mismo equipo al entregarlo (hoja de pruebas de fábrica,
tabla 5: 107 fs a 5 A, 76 fs a 6 A y 54 fs a 7 A). El ancho se midió con un autocorrelador de intensidad por generación de segundo
armónico, con la misma forma de pulso y el mismo factor de deconvolución que usó el fabricante (sech², 0,65), y se analizó como un diseño
de comparación simple de una media frente a un valor especificado (caso 2 de Montgomery: σ desconocida), una prueba por corriente.
El número de réplicas (n = 9 por corriente) se fijó con la curva de operación característica de la prueba t a partir de un piloto previo
(σ conservadora 7,13 fs, δ = 10 fs, α = 0,05, potencia 0,90). Se midieron 27 trazas en tres sesiones (27, 28 y 29 de octubre de 2026).
Los anchos medidos fueron {f1(r1['media'])} ± {f1(r1['S'])} fs a 5 A, {f1(r2['media'])} ± {f1(r2['S'])} fs a 6 A y
{f1(r3['media'])} ± {f1(r3['S'])} fs a 7 A (media ± S). En las tres corrientes se rechaza H<sub>0</sub>: μ = τ<sub>0</sub> con valores P
menores que 10<sup>−6</sup>, y los intervalos de confianza del 95 % de la diferencia (+{f1(r1['IC'][0] - 107)} a +{f1(r1['IC'][1] - 107)},
+{f1(r2['IC'][0] - 76)} a +{f1(r2['IC'][1] - 76)} y +{f1(r3['IC'][0] - 54)} a +{f1(r3['IC'][1] - 54)} fs) quedan muy por fuera de la banda de
±10 fs: el ancho medido es {f1(r1['razon'], 2)}, {f1(r2['razon'], 2)} y {f1(r3['razon'], 2)} veces el valor de fábrica. El ajuste gaussiano de las mismas trazas da {f1(RG['I1']['media'])}, {f1(RG['I2']['media'])} y {f1(RG['I3']['media'])} fs y lleva a la misma
decisión, tanto frente a la hoja tal cual como frente a la hoja reinterpretada con la forma gaussiana (t<sub>0</sub> de {f1(min(t0_todos), 1)} a {f1(max(t0_todos), 1)} entre las tres comparaciones).
La repetibilidad de la técnica es alta (coeficiente de variación de {f1(cv_lo, 1)} a {f1(cv_hi, 1)} % en las tres corrientes). La razón medido/fábrica no es constante: crece a medida que el pulso de
fábrica es más corto, lo que apunta a un ensanchamiento que depende del pulso (dispersión del montaje o chirp del láser) y no a un error de
escala del eje de retardo. Como el plan ejecutado midió una corriente por día, el día quedó confundido con la
corriente, limitación que se discute. Se concluye que, con la técnica tal como está montada, el láser no reproduce los anchos de la hoja
de fábrica, y se recomienda medir el espectro del láser y confirmar los elementos que fijan la dispersión del montaje antes de atribuir la diferencia al láser. Una estimación por cálculo (no una medición) de esa
dispersión, con una lente supuesta y los espejos sin dispersión, da {f1(gdd_ref, 0)} fs² por brazo y explica el {pct(rs)} % del ensanche medido con sech² ({pct(rg)} % con gaussiana) a 5 / 6 / 7 A:
es una contribución real pero parcial.""")
    D.add('<p class="kw"><b>Palabras clave:</b> autocorrelación de intensidad, ancho de pulso, láser de femtosegundos, diseño de '
          'comparación simple, prueba t de una muestra, curva de operación característica, verificación de especificaciones.</p>')
    D.add('<h1>Abstract</h1>')
    D.p(f"""We verified whether a femtosecond fiber laser (Calmar Carmel CFL-05RFF, 780 nm, 50 MHz, serial 881139) still delivers, at three
pump currents, the pulse widths that the manufacturer measured on this same unit at delivery (factory test sheet, table 5: 107 fs at 5 A,
76 fs at 6 A and 54 fs at 7 A). Pulse widths were measured with a second-harmonic intensity autocorrelator using the same pulse shape and
deconvolution factor as the manufacturer (sech², 0.65), and analyzed as a simple comparative design of one mean against a specified value
(Montgomery's case 2, unknown σ), one test per current. The number of replicates (n = 9 per current) was set from the operating
characteristic curve of the t test using a previous pilot run (conservative σ = 7.13 fs, δ = 10 fs, α = 0.05, power 0.90). Twenty-seven
traces were measured in three sessions (October 27, 28 and 29, 2026). The measured widths were {r1['media']:.1f} ± {r1['S']:.1f} fs at 5 A,
{r2['media']:.1f} ± {r2['S']:.1f} fs at 6 A and {r3['media']:.1f} ± {r3['S']:.1f} fs at 7 A (mean ± S). At all three currents
H<sub>0</sub>: μ = τ<sub>0</sub> is rejected with P-values below 10<sup>−6</sup>, and the 95 % confidence intervals of the difference
(+{r1['IC'][0] - 107:.1f} to +{r1['IC'][1] - 107:.1f}, +{r2['IC'][0] - 76:.1f} to +{r2['IC'][1] - 76:.1f} and +{r3['IC'][0] - 54:.1f} to
+{r3['IC'][1] - 54:.1f} fs) lie far outside the ±10 fs band: the measured width is {r1['razon']:.2f}, {r2['razon']:.2f} and
{r3['razon']:.2f} times the factory value. The Gaussian fit of the same traces gives {RG['I1']['media']:.1f}, {RG['I2']['media']:.1f} and {RG['I3']['media']:.1f} fs and leads to the same
decision, both against the factory sheet as it stands and against the sheet reinterpreted with the Gaussian shape (t<sub>0</sub> from {min(t0_todos):.1f} to {max(t0_todos):.1f} across the three comparisons). The repeatability of the technique is high (coefficient of variation {cv_lo:.1f}–{cv_hi:.1f} % at the three currents). The measured-to-factory
ratio is not constant: it grows as the factory pulse gets shorter, which points to a pulse-dependent broadening (dispersion in the
setup or laser chirp) rather than to a scale error of the delay axis. Because the
executed plan measured one current per day, day is confounded with current, a limitation that is discussed. We conclude that, with the
technique as set up, the laser does not reproduce the factory pulse widths, and we recommend measuring the laser spectrum and confirming the elements that set the
dispersion of the setup before attributing the difference to the laser. A calculated estimate (not a measurement) of that dispersion, with an assumed lens and mirrors without
dispersion, gives {gdd_ref:.0f} fs² per arm and explains {pct(rs)} % of the measured broadening with sech² ({pct(rg)} % with Gaussian) at 5 / 6 / 7 A: a real but partial contribution.""")
    D.add('<p class="kw"><b>Keywords:</b> intensity autocorrelation, pulse width, femtosecond laser, simple comparative experiment, '
          'one-sample t test, operating characteristic curve, specification verification.</p>')
    D.add("</div>")
    D.add(toc_ph)

    # ============================================================== glosario
    D.sec(1, "", "Glosario", cap=True)
    glos = [("Alias / confusión", "Dos efectos están confundidos cuando los datos no permiten separarlos; aquí, el día y la corriente."),
            ("Ancho a media altura (FWHM)", "Intervalo entre los dos puntos en que una curva vale la mitad de su máximo."),
            ("Ancho de pulso τ<sub>p</sub>", "FWHM de la intensidad I(t) del pulso, en femtosegundos (1 fs = 10<sup>−15</sup> s)."),
            ("Autocorrelación de intensidad", "Función A(τ) = ∫ I(t) I(t − τ) dt, medida con un proceso no lineal de segundo orden."),
            ("Curva OC", "Curva de operación característica: probabilidad β de no rechazar H<sub>0</sub> en función de la diferencia δ, para un n dado."),
            ("Deconvolución", "Paso del ancho de la traza Δτ<sub>AC</sub> al ancho del pulso τ<sub>p</sub> con un factor que depende de la forma supuesta."),
            ("GDD", "Dispersión de retardo de grupo (group delay dispersion), en fs²; ensancha un pulso al atravesar un material."),
            ("Mode-locking", "Amarre de modos: régimen del láser en que muchos modos oscilan con fase fija y producen un tren de pulsos cortos."),
            ("Patrón τ<sub>0</sub>", "Valor de referencia de la comparación: ancho de pulso de la hoja de pruebas de fábrica a cada corriente."),
            ("Réplica", "Traza completa, nueva e independiente, a corriente fijada de nuevo y barrido reiniciado desde el extremo."),
            ("SHG", "Generación de segundo armónico (second-harmonic generation): luz a 2ω producida en un cristal no lineal."),
            ("sech²", "Forma de pulso I(t) ∝ sech²(t/t<sub>0</sub>) propia de los láseres de modos amarrados por absorbedor saturable."),
            ("Traza", "Curva de potencia de segundo armónico contra retardo (o posición del micrómetro) registrada en un barrido.")]
    D.add("<table>" + "".join(f'<tr><td class="l" style="width:28%"><b>{a}</b></td><td class="l">{b}</td></tr>' for a, b in glos) + "</table>")

    # ============================================================== introducción
    D.sec(1, "", "Introducción", cap=True)
    D.p("""Un láser de femtosegundos entrega pulsos de luz cuya duración es cien a mil veces menor que el tiempo de respuesta del detector
electrónico más rápido. Por eso su ancho no se puede medir con un fotodiodo y un osciloscopio: el pulso tiene que medirse a sí mismo, con
una técnica en la que dos copias del pulso se superponen con un retardo controlado dentro de un medio no lineal. Esa técnica, la
autocorrelación de intensidad, es la que usa el fabricante del láser para especificar el ancho de pulso, y es la que se montó en el
laboratorio para este trabajo.""",
        """El láser estudiado es un Calmar Carmel CFL-05RFF (780 nm, 50 MHz, salida en espacio libre, número de serie 881139). Su hoja de pruebas
de fábrica reporta, para este equipo en particular, el ancho de pulso a cada corriente de bombeo del amplificador: 107 fs a 5 A, 76 fs a
6 A y 54 fs a 7 A, obtenidos con autocorrelación de segundo armónico y deconvolución sech² con factor 0,65. Nueve años después, y con el
equipo a punto de ser retirado del laboratorio, la pregunta práctica es si el láser sigue entregando esos anchos.""")
    D.sec(2, "", "Planteamiento del problema")
    D.p("""Antes de usar el autocorrelador para estudiar cualquier factor que cambie el ancho del pulso (potencia de bombeo, vidrio atravesado,
espesor del cristal, alineación), hay que saber si el instrumento y el láser reproducen la única referencia disponible: la hoja de
pruebas de fábrica. Un estudio de factores mide cambios del ancho; si la medición tiene un sesgo que no se conoce, esos cambios no se
pueden interpretar. El problema es, entonces, una verificación: ¿el ancho de pulso medido hoy con la técnica de intensidad, a cada una de
las tres corrientes nominales, coincide con el valor que el fabricante midió en el mismo equipo?""",
        """El patrón es un valor puntual sin tolerancia ni incertidumbre declaradas, por lo que no hay una segunda muestra con qué compararlo:
el problema corresponde al diseño de comparación simple de una media frente a un valor especificado, con varianza desconocida
(Montgomery, sección 2-4.6; caso 2 del esquema de nueve casos de la teoría del curso). Como cada corriente tiene su propio patrón, hay
tres comparaciones independientes, una por nivel.""")
    D.sec(2, "", "Justificación")
    D.p("""La comparación responde una pregunta de ingeniería (¿el láser sigue en especificación?) y a la vez calibra la técnica: si el ancho
medido coincide con el de fábrica, el autocorrelador queda validado como instrumento de verificación; si no coincide, la magnitud y el
patrón de la diferencia orientan hacia el láser o hacia el montaje. La literatura presenta la autocorrelación justamente como un monitor
de rutina del ancho de pulso, sencillo, rápido e independiente (Monmayrant, Weber y Chatel, 2010; Sala, Kenney-Wallace y Hall, 1980).""",
        """Desde el diseño de experimentos, el trabajo aplica de forma completa el diseño de comparación simple: definición de la unidad
experimental y de la réplica, elección del número de réplicas con la curva de operación característica a partir de un piloto, control de
las condiciones que no se estudian, verificación de supuestos y decisión con prueba de hipótesis e intervalo de confianza. Los factores
que pueden cambiar el ancho medido se fijan; estudiarlos con un diseño factorial queda como trabajo futuro sobre un instrumento ya
verificado.""")
    D.sec(2, "", "Objetivos")
    D.add("<p><b>Objetivo general.</b> Verificar, mediante un diseño de comparación simple, si el ancho de pulso del láser Carmel CFL-05RFF "
          "medido con un autocorrelador de intensidad coincide con el ancho de la hoja de pruebas de fábrica a las corrientes de bombeo de "
          "5, 6 y 7 A.</p><p><b>Objetivos específicos.</b></p>")
    D.add("<ol><li>Describir la física de la autocorrelación de intensidad y el paso de la traza al ancho de pulso con la forma y el factor "
          "que usa el fabricante.</li><li>Fijar el número de réplicas por corriente con la curva de operación característica de la prueba t, "
          "usando la dispersión de un piloto.</li><li>Medir las trazas con un procedimiento fijo y estimar τ<sub>p</sub> por ajuste de mínimos "
          "cuadrados de la autocorrelación de un pulso sech² y de uno gaussiano.</li><li>Verificar los supuestos de la prueba t (normalidad e independencia) y "
          "decidir, por corriente, con la prueba y con el intervalo de confianza de la diferencia frente a una banda de ±10 fs.</li>"
          "<li>Discutir el resultado desde el diseño usado: potencia alcanzada, limitaciones del plan ejecutado y explicaciones físicas "
          "compatibles con los datos.</li></ol>")
    D.sec(2, "", "Alcance y limitaciones")
    D.p("""El informe cubre la medición definitiva de 27 trazas (9 por corriente) y su análisis. No se midió el espectro del láser ni se
calibró de forma independiente el eje de retardo del autocorrelador; la temperatura y la humedad del laboratorio no se registraron. El
plan ejecutado midió una corriente por día, de modo que el efecto del día quedó confundido con el de la corriente. Estas limitaciones se
declaran en la metodología y se discuten en el capítulo 4. El capítulo 5 añade una estimación por cálculo (no una medición) de la dispersión
del montaje, para explicar parte de la desviación.""")

    # ============================================================== marco teórico
    D.sec(1, "1.", "Marco teórico", cap=True)
    D.sec(2, "1.1", "Pulsos ultracortos: envolvente, intensidad y ancho")
    D.p("""El campo eléctrico de un pulso láser se escribe como una portadora óptica modulada por una envolvente lenta, y la cantidad que se
mide es la intensidad, proporcional al cuadrado de la envolvente. El ancho de pulso τ<sub>p</sub> se define como el ancho a media altura
(FWHM) de la intensidad (Diels y Rudolph, 2006, cap. 1):""")
    D.eq(r"E(t) = \operatorname{Re}\{A(t)\,e^{i\omega_0 t}\}, \qquad I(t) \propto |A(t)|^2, \qquad \tau_p = \mathrm{FWHM}\,[I(t)]")
    D.p("""Dos formas de referencia cubren casi todos los láseres de pulsos cortos: la gaussiana y la secante hiperbólica al cuadrado (sech²).
La teoría del amarre de modos con absorbedor saturable rápido (Haus, 1975) predice pulsos sech², y es la forma que los fabricantes de
láseres de fibra, Calmar incluido, suponen al especificar el ancho:""")
    D.eq(r"I_{\mathrm{sech}}(t) = \operatorname{sech}^2\!\left(\frac{t}{t_0}\right),\ \ \tau_p = 1{,}7627\,t_0 \qquad\qquad "
         r"I_{\mathrm{gauss}}(t) = \exp\!\left(-4\ln 2\,\frac{t^2}{\tau_p^2}\right)")
    D.fig(img(f"{figdir}/pulso.png"), "Portadora, envolvente e intensidad de un pulso ultracorto; τ<sub>p</sub> es el ancho a media altura de la intensidad.",
          "Los autores, simulación con las ecuaciones de Diels y Rudolph (2006).")
    D.p("""Tiempo y frecuencia son pares de Fourier: un pulso corto exige un espectro ancho. El producto tiempo-ancho de banda tiene un mínimo
que depende de la forma, Δν·τ<sub>p</sub> ≥ 0,315 para sech² y 0,441 para gaussiana (Diels y Rudolph, 2006, tabla 1.1; Sala, Kenney-Wallace
y Hall, 1980, tabla II). Un pulso que cumple la igualdad se llama limitado por transformada; uno con modulación de frecuencia (chirp) es
más largo que lo que permite su espectro. A 780 nm, un pulso sech² de 54 fs necesita al menos 8,6 nm de ancho espectral; la hoja de
pruebas del láser reporta 8,5 nm, de modo que el pulso de fábrica está cerca del límite.""")
    D.fig(img(f"{figdir}/fourier.png"), "Relación entre la duración del pulso y el ancho de su espectro (pares de Fourier).",
          "Los autores, simulación.")

    D.sec(2, "1.2", "Generación de los pulsos: láser de fibra con amarre de modos")
    D.p("""En un láser de cavidad de longitud L oscilan muchos modos longitudinales separados en frecuencia por c/(2nL). Si sus fases quedan
fijas (amarre de modos o <i>mode-locking</i>), la suma de los modos es un tren de pulsos con periodo igual al tiempo de ida y vuelta en la
cavidad, T = 2nL/c, y cuantos más modos participan, más corto es el pulso (Diels y Rudolph, 2006, cap. 5; Haus, 2000). El Carmel es un láser
de fibra dopada con erbio con amarre pasivo por absorbedor saturable y segundo armónico a 780 nm; a 50 MHz de tasa de repetición el
periodo del tren es de 20 ns, de modo que el detector promedia millones de pulsos en cada lectura.""")
    D.fig(img(f"{figdir}/modos.png"), "Suma de 15 modos con la misma fase (tren de pulsos) frente a la misma suma con fases al azar (ruido).",
          "Los autores, simulación con la ecuación 5.1 de Diels y Rudolph (2006).")
    D.p("""El ancho de pulso de este láser depende de la corriente de bombeo del amplificador. La hoja de pruebas de fábrica del equipo
(tabla 5, <i>Laser Output Characterization</i>) lo midió a seis corrientes con la misma técnica de este trabajo; los tres niveles
del experimento se tomaron de ella.""")
    D.tab("Hoja de pruebas de fábrica del láser (serie 881139), tabla 5: salida contra corriente de bombeo del amplificador",
          ["Corriente de bombeo (A)", "Potencia media (mW)", "Ancho de pulso (fs)", "Energía por pulso (nJ)", "En el experimento"],
          [["3", "44", "248", "0,9", "—"], ["4", "114", "170", "2,3", "—"], ["5", "218", "107", "4,4", "I₁"], ["6", "378", "76", "7,6", "I₂"],
           ["7", "579", "54", "11,6", "I₃"], ["7,23", "607", "51", "12,1", "fuera del rango del controlador (máx. 7,12 A)"]],
          "Calmar Laser, hoja de pruebas de fábrica del equipo, sección 4 (fotografiada el 24 oct 2026).", first_left=False)
    D.fig(F.fig_fabrica(), "Ancho de pulso y potencia media de fábrica contra la corriente de bombeo (tabla 5 de la hoja de pruebas).",
          "Los autores, con los datos de la hoja de pruebas de fábrica.")
    D.p("""Dos detalles de la hoja importan para la comparación. Primero, la nota al pie de todas las hojas de datos de Calmar dice que el
ancho se obtiene de la traza de autocorrelación de segundo armónico suponiendo forma sech² y factor de deconvolución 0,65: para que la
comparación sea justa hay que usar exactamente ese procedimiento. Segundo, a 7 A la tabla 4 de la misma hoja (resultado de aceptación)
reporta 70 fs, mientras que la tabla 5 reporta 54 fs; se usa la tabla 5 porque mide las tres corrientes con el mismo método, y la
discrepancia se tiene en cuenta en la discusión. La hoja no declara tolerancia, incertidumbre ni estabilidad del ancho: el patrón es un
valor puntual sin varianza conocida.""")

    D.sec(2, "1.3", "Propagación: dispersión y ensanchamiento del pulso")
    D.p("""Entre la salida del láser y el cristal del autocorrelador el pulso atraviesa aire, un divisor de haz, una lente y, en el brazo móvil,
un retrorreflector. Todo material con índice de refracción que depende de la longitud de onda introduce una fase espectral cuyo término
cuadrático, la dispersión de retardo de grupo (GDD, en fs²), ensancha el pulso y le imprime chirp aunque el espectro no cambie. Para un
pulso gaussiano limitado por transformada el ancho de salida es (Diels y Rudolph, 2006, ec. 1.125, reescrita con el FWHM):""")
    D.eq(r"\tau_{\mathrm{sal}} = \tau_{\mathrm{ent}}\sqrt{1 + \left(\frac{4\ln 2\,\mathrm{GDD}}{\tau_{\mathrm{ent}}^2}\right)^2}")
    D.p("""La fórmula muestra que el ensanchamiento es tanto mayor cuanto más corto es el pulso de entrada: con GDD = 450 fs² (1 cm de vidrio
BK7 a 800 nm) un pulso de 100 fs pasa a 100,8 fs, pero uno de 30 fs pasa a 51 fs. Este comportamiento, más ensanchamiento para pulsos más
cortos, se usa en la discusión para interpretar la dependencia de la diferencia con la corriente.""")
    D.fig(img(f"{figdir}/gdd.png"), "Ancho de salida contra dispersión acumulada para varios anchos de entrada (pulso gaussiano sin chirp).",
          "Los autores, con la ecuación 1.125 de Diels y Rudolph (2006).")

    D.sec(2, "1.4", "La autocorrelación de intensidad")
    D.sec(3, "1.4.1", "Por qué el pulso tiene que medirse a sí mismo")
    D.p("""Un fotodiodo rápido responde en decenas de picosegundos y un osciloscopio, en el mejor caso, en picosegundos; un pulso de 100 fs es
cien veces más corto. Ningún detector electrónico ve la forma del pulso, solo su energía integrada. La solución es usar el pulso como
compuerta de sí mismo: se divide en dos copias, una se retrasa un tiempo τ y las dos se superponen en un medio no lineal cuya respuesta
solo es apreciable cuando las copias coinciden; el detector lento integra esa respuesta. Barriendo τ se recorre el pulso con el pulso mismo
(Diels y Rudolph, 2006, cap. 9; Armstrong, 1967).""")
    D.fig(img(f"{figdir}/escala.png"), "Escala de tiempos: duración de un pulso de femtosegundos frente a la respuesta de los detectores electrónicos.",
          "Los autores.")
    D.sec(3, "1.4.2", "Esquema del autocorrelador y eje de retardo")
    D.p("""El montaje es un interferómetro tipo Michelson: un divisor de haz reparte el pulso en dos brazos; uno tiene un espejo fijo y el
otro un retrorreflector montado sobre una platina con micrómetro. Los dos haces se recombinan, una lente los enfoca en un cristal no
lineal y un filtro deja pasar solo el segundo armónico hacia el detector, cuya salida se lee en un medidor de potencia. El retardo entre las
copias sale de la diferencia de camino óptico: como la luz va y vuelve en el brazo móvil, un desplazamiento Δx del retrorreflector cambia
el camino en 2Δx y el retardo es""")
    D.eq(r"\tau = \frac{2\,\Delta x}{c} = 6{,}6713\ \text{fs por µm}")
    D.p("""El factor 2 es el de un brazo con retrorreflector (ida y vuelta), y el micrómetro mueve directamente el retrorreflector. Esta
conversión es el único parámetro de calibración del eje de tiempo: un error de escala multiplicaría todos los anchos por una misma constante.
La literatura recomienda verificarla (desplazando el brazo una distancia conocida, insertando una lámina de vidrio de espesor conocido o
contando franjas de la traza interferométrica; Diels y Rudolph, 2006, fig. 9.6; Donnelly y Grossman, 1998). En este trabajo no se hizo esa
verificación independiente; la sección 4.3.1 muestra que el patrón de los datos no es el de un error de escala.""")
    D.fig(F.esquema_autocorrelador(), "Esquema del autocorrelador de intensidad usado: interferómetro con brazo de retardo sobre micrómetro, cristal de segundo armónico, filtro y detector.",
          "Los autores, a partir de Diels y Rudolph (2006, cap. 9) y del montaje del laboratorio.")
    D.sec(3, "1.4.3", "Generación de segundo armónico y señal registrada")
    D.p("""La polarización de un medio no lineal tiene un término proporcional al cuadrado del campo, P = ε<sub>0</sub>(χ<sup>(1)</sup>E +
χ<sup>(2)</sup>E² + …), que oscila al doble de la frecuencia óptica: es la generación de segundo armónico (Franken et al., 1961; Boyd, 2020).
La intensidad generada en un cristal de longitud L es""")
    D.eq(r"I_{2\omega} \propto d_{\mathrm{ef}}^{2}\,L^{2}\,I_{\omega}^{2}\,\operatorname{sinc}^{2}\!\left(\frac{\Delta k\,L}{2}\right), \qquad \Delta k = k(2\omega) - 2k(\omega)")
    D.p("""La señal es máxima cuando se cumple el ajuste de fase Δk = 0, que se logra orientando un cristal birrefringente (BBO, KDP) al ángulo
adecuado. Como la señal es proporcional al cuadrado de la intensidad, cuando las dos copias del pulso se superponen en el cristal la
potencia de segundo armónico contiene un término cruzado proporcional al producto de sus intensidades. Con detección lenta, que integra
en el tiempo, y en geometría no colineal (los haces se cruzan con un ángulo y solo el término cruzado sale en la dirección del detector),
la señal registrada en función del retardo es la autocorrelación de intensidad (Diels y Rudolph, 2006, sec. 9.1):""")
    D.eq(r"A(\tau) = \int_{-\infty}^{\infty} I(t)\,I(t-\tau)\,dt")
    D.fig(F.esquema_principio(), "Principio de la medición: dos copias del pulso desplazadas un retardo τ, el producto que ve el cristal (sombreado) y la traza A(τ) que resulta al integrar y barrer τ.",
          "Los autores, simulación para un pulso sech² de 60 fs.")
    D.p("""A(τ) es siempre simétrica y no contiene información de fase: no distingue un pulso con chirp de uno más largo sin chirp
(Monmayrant, Weber y Chatel, 2010; Chung y Weiner, 2001). En geometría colineal con detección promediada aparece un fondo constante y la
relación pico a fondo es 3:1; con resolución de franjas (autocorrelación interferométrica) la relación es 8:1. Esas relaciones sirven como
control de la alineación. Las trazas de este trabajo tienen fondo nulo (la señal en las alas es cero dentro del desplazamiento del
detector), como corresponde a una medición sin fondo.""")
    D.fig(img(f"{figdir}/trazas.png"), "Los tres tipos de traza de autocorrelación para un mismo pulso sech²: no colineal (sin fondo), colineal promediada (3:1) e interferométrica (8:1).",
          "Los autores, simulación según Diels y Rudolph (2006, fig. 9.1).")
    D.p("""El espesor del cristal es un compromiso: un cristal largo da más señal (∝ L²) pero acepta menos ancho de banda y, por desajuste de
velocidad de grupo entre la fundamental y el armónico, alarga la traza medida (Weiner, 1983; Diels y Rudolph, 2006, pág. 468). Ese es un
sesgo sistemático hacia anchos mayores que se declara como posible contribución en la discusión.""")
    D.fig(img(f"{figdir}/sinc.png"), "Curva de ajuste de fase sinc²(ΔkL/2) para dos espesores de cristal: el cristal delgado acepta más ancho de banda; el grueso da más señal.",
          "Los autores, simulación.")

    D.sec(2, "1.5", "De la traza al ancho del pulso: deconvolución")
    D.p("""El ancho a media altura de la traza, Δτ<sub>AC</sub>, es mayor que el del pulso por un factor que depende de la forma supuesta. Los
valores de Sala, Kenney-Wallace y Hall (1980, tabla II) y de Diels y Rudolph (2006, tabla 9.1) son los de la tabla siguiente. Para un pulso
sech² la autocorrelación de intensidad tiene forma cerrada:""")
    D.eq(r"A_{\mathrm{sech}}(\tau) = \frac{3\,[u\coth u - 1]}{\sinh^{2} u}, \qquad u = \frac{\tau}{t_0}, \qquad "
         r"\Delta\tau_{AC} = 1{,}543\,\tau_p \ \Rightarrow\ \tau_p = 0{,}648\,\Delta\tau_{AC}")
    D.p("""y para uno gaussiano la autocorrelación es otra gaussiana con Δτ<sub>AC</sub> = √2 τ<sub>p</sub>. Calmar usa el factor redondeado 0,65;
este trabajo usa el mismo. La misma traza da anchos que difieren un 9 % entre las dos formas, de modo que comparar con el fabricante exige
usar la forma que él usó. La ambigüedad es inherente a la técnica: pulsos distintos pueden tener la misma autocorrelación y el mismo
espectro (Chung y Weiner, 2001), y la conclusión es siempre sobre el ancho bajo la forma supuesta.""")
    D.tab("Factores de deconvolución y producto tiempo-ancho de banda según la forma del pulso",
          ["Forma del pulso", "τ<sub>p</sub>/Δτ<sub>AC</sub>", "Δτ<sub>AC</sub>/τ<sub>p</sub>", "Δν·τ<sub>p</sub> mínimo"],
          [["Cuadrada", "1", "1", "0,886"], ["Gaussiana", "0,7071", "1,414", "0,441"], ["sech²", "0,6482", "1,543", "0,315"],
           ["Lorentziana", "0,5000", "2,000", "0,221"]],
          "Sala, Kenney-Wallace y Hall (1980), tabla II; Diels y Rudolph (2006), tabla 9.1.")
    D.fig(img(f"{figdir}/deconv.png"), "Una misma traza de 100 fs de ancho da 70,7 fs si se supone pulso gaussiano y 64,8 fs si se supone sech².",
          "Los autores, simulación.")
    D.p("""Con un barrido de paso grueso (aquí 10 µm = 66,7 fs, 4 o 5 lecturas dentro del ancho a media altura), leer Δτ<sub>AC</sub>
interpolando entre dos lecturas separadas 67 fs es poco preciso. Por eso los estimadores de τ<sub>p</sub> son los ajustes por mínimos
cuadrados de toda la traza al modelo""")
    D.eq(r"y(\tau) = B + A\,g(\tau - \tau_c;\,\tau_p), \qquad g = A_{\mathrm{sech}}\ \text{o}\ A_{\mathrm{gauss}}")
    D.p("""con amplitud A, fondo B, centro τ<sub>c</sub> y ancho τ<sub>p</sub> libres. El ajuste sech² es la forma de referencia para la decisión, porque es la que usa
el fabricante; el ajuste gaussiano se reporta completo al lado y se somete a la misma prueba. El FWHM interpolado con el factor 0,65 (el cálculo de la hoja
de Excel de registro) se reporta como comprobación. El centro libre hace que el resultado no dependa del cero del eje de retardo.""")
    D.p("""Una última advertencia de la literatura: si el tren de pulsos no es estable, la autocorrelación promediada muestra un pico angosto
sobre un pedestal ancho (artefacto coherente), y el pico no es el pulso (Ratner et al., 2012). Por eso se barre un rango amplio de retardo y
se reporta la traza completa.""")
    D.fig(img(f"{figdir}/artefacto.png"), "Artefacto coherente: con un tren de pulsos inestable el pico angosto refleja la subestructura y el pedestal ancho la duración real.",
          "Los autores, simulación según Ratner et al. (2012).")

    D.sec(2, "1.6", "Factores que cambian el ancho medido")
    D.p("""El ancho medido cambia porque el pulso cambia o porque la medición lo deforma. Del lado de la fuente: bombeo, alineación de la
cavidad, temperatura y tiempo de calentamiento. En la propagación: el vidrio atravesado (GDD) y la automodulación de fase a potencias altas.
En el proceso no lineal: espesor del cristal, ángulo de ajuste de fase y potencia. En la geometría y el retardo: calibración del eje,
ángulo de cruce y superposición de los haces. En la detección: saturación, ruido y número de pulsos promediados. En la interpretación: la
forma supuesta, el método de ajuste y el nivel del fondo. Son muchos, varios interactúan y algunos no se pueden separar (el chirp de la
fuente y el GDD del montaje producen el mismo efecto). En este trabajo todos se fijan, y los que no se pueden fijar (fluctuaciones del
láser, ruido de lectura) quedan como error experimental, que es lo que estiman las réplicas.""")
    D.fig(img(f"{figdir}/ishikawa.png"), "Diagrama de causa y efecto de las fuentes de variación del ancho de pulso medido.", "Los autores.")

    D.sec(2, "1.7", "El diseño de comparación simple")
    D.sec(3, "1.7.1", "Una media frente a un valor especificado")
    D.p("""Cuando se compara la media de una población con un valor de referencia μ<sub>0</sub> (que puede venir de especificaciones, de un
modelo o de experimentación previa) y la varianza es desconocida, el estadístico de prueba es (Montgomery, 2004, ec. 2-37; Gutiérrez y
De la Vara, 2008, ec. 2.8):""")
    D.eq(r"H_0:\ \mu = \mu_0 \quad\text{frente a}\quad H_A:\ \mu \ne \mu_0, \qquad t_0 = \frac{\bar y - \mu_0}{S/\sqrt{n}} \sim t_{n-1}\ \text{bajo } H_0")
    D.p("""Se rechaza H<sub>0</sub> si |t<sub>0</sub>| > t<sub>α/2, n−1</sub>, o de forma equivalente si el valor P es menor que α. El intervalo
de confianza del 100(1 − α) % para μ es (Montgomery, 2004, ec. 2-38)""")
    D.eq(r"\bar y - t_{\alpha/2,\,n-1}\frac{S}{\sqrt n} \le \mu \le \bar y + t_{\alpha/2,\,n-1}\frac{S}{\sqrt n}")
    D.p("""y la prueba y el intervalo son equivalentes: H<sub>0</sub> se rechaza si y solo si μ<sub>0</sub> queda fuera del intervalo. La prueba
dice si hay diferencia; el intervalo dice cuánto vale, y es lo que permite juzgar si la diferencia importa en la práctica. La hipótesis es
de dos colas porque τ<sub>0</sub> es un valor medido de este láser, no un máximo garantizado: un pulso más corto también diría que algo
cambió. Los supuestos son muestra aleatoria (independencia, protegida por el orden de corrida) y población normal; las desviaciones
moderadas de la normalidad afectan poco a la prueba t para medias (Montgomery, 2004, sec. 2-4).""")
    D.sec(3, "1.7.2", "Modelo y verificación por nivel")
    D.p("""Con tres corrientes y un patrón distinto para cada una, el modelo es el de tres muestras independientes:""")
    D.eq(r"y_{kj} = \mu_k + \varepsilon_{kj}, \qquad \varepsilon_{kj} \sim \mathrm{NID}(0, \sigma_k^2), \qquad k = 1, 2, 3;\ j = 1, \dots, n")
    D.p("""y el parámetro de interés en cada nivel es μ<sub>k</sub> − τ<sub>0,k</sub>. No es un diseño de un solo factor: no interesa si las
medias difieren entre corrientes (se sabe que difieren) sino si cada una coincide con su patrón. Cada H<sub>0</sub> se decide con su muestra,
su S<sub>k</sub> y su t<sub>0</sub>; la igualdad de varianzas no es un supuesto de la prueba por nivel. La comparación entre niveles (por
ejemplo, la razón ȳ<sub>k</sub>/τ<sub>0,k</sub>) queda como diagnóstico descriptivo.""")
    D.sec(3, "1.7.3", "Número de réplicas: curva de operación característica")
    D.p("""La probabilidad β de no rechazar H<sub>0</sub> cuando la media verdadera difiere de μ<sub>0</sub> en δ depende de n, de α y de
d = δ/σ (Montgomery, 2004, sec. 2-4.2). Las curvas OC grafican β contra d para cada n; el procedimiento es fijar la diferencia δ que importa
detectar, una estimación previa y conservadora de σ, y la potencia deseada, y leer n. Para la prueba t de una muestra la potencia exacta
se calcula con la distribución t no central:""")
    D.eq(r"1 - \beta = P\!\left(|T'| > t_{\alpha/2,\,n-1}\right), \qquad T' \sim t_{n-1}\!\left(\lambda = d\sqrt{n}\right),\qquad d = \frac{\delta}{\sigma}")
    D.p("""La estimación previa de σ se toma de un piloto y se vuelve conservadora con el límite superior de confianza de la desviación
estándar, σ = S·√[(n − 1)/χ²<sub>1−γ, n−1</sub>]. Leída al revés, la misma curva da, para un n fijo, la menor diferencia detectable con la
potencia deseada.""")
    D.sec(3, "1.7.4", "Aleatorización, bloques y confusión")
    D.p("""La independencia de los errores se protege sorteando el orden de las corridas. Cuando hay una fuente de variación conocida que no
interesa estudiar (el día, el turno, el lote), lo recomendable es balancearla: que cada tratamiento aparezca por igual en cada día, de modo
que el día quede en el error o pueda tratarse como bloque (Montgomery, 2004, secs. 2-5 y 4-1). Si en cambio todas las réplicas de un
tratamiento se toman el mismo día, el efecto del día y el del tratamiento se suman en la misma columna y no hay forma de separarlos: están
confundidos. La prueba t de cada nivel sigue siendo válida como prueba de esa muestra, pero su S<sub>k</sub> solo contiene la variación dentro
del día, y la diferencia ȳ<sub>k</sub> − τ<sub>0,k</sub> incluye el sesgo del día. Esta es la limitación principal del plan ejecutado.""")

    # ============================================================== metodología
    D.sec(1, "2.", "Metodología", cap=True)
    D.sec(2, "2.1", "Equipo y montaje")
    D.tab("Equipo y condiciones del experimento",
          ["Elemento", "Descripción"],
          [["Láser", "Calmar Carmel CFL-05RFF (serie 881139): fibra, amarre pasivo, 780 nm, 50 MHz, salida colimada en espacio libre; corriente de bombeo ajustable de 0 a 7,12 A."],
           ["Patrón τ<sub>0</sub>", "Hoja de pruebas de fábrica del equipo, tabla 5: 107 fs (5 A), 76 fs (6 A), 54 fs (7 A); sech², factor 0,65."],
           ["Autocorrelador", "Interferómetro tipo Michelson con brazo móvil de retrorreflector sobre platina con micrómetro (resolución 10 µm), lente, cristal de segundo armónico, filtro y detector con medidor de potencia (lectura en W)."],
           ["Eje de retardo", "τ = 2Δx/c = 6,6713 fs por µm; 22 posiciones fijas de 0 a 210 µm (0 a 1401 fs)."],
           ["Respuesta", "τ<sub>p</sub> (fs): ajuste sech² y ajuste gaussiano de toda la traza; FWHM × 0,65 como comprobación."],
           ["Condiciones fijas", "Forma y factor del fabricante; calentamiento del láser antes de medir; mismo programa de análisis; paso de 10 µm; barrido siempre en el mismo sentido; potencia del láser por debajo de la saturación del detector."],
           ["No controlado", "Temperatura y humedad del laboratorio (sin medidores: se anota la hora y se declara); potencia media del láser (no se registró en los libros)."],
           ["Registro", "Un libro de Excel por corriente (hojas Instrucciones, Configuración, Registro, Resumen, R01–R12) con el cálculo fijo de Δτ<sub>AC</sub> y τ<sub>p</sub>; análisis independiente en Python (scipy)."]])
    D.sec(2, "2.2", "Variable respuesta, unidad experimental y réplica")
    D.p("""La variable respuesta es el ancho de pulso τ<sub>p</sub> en femtosegundos, obtenido de cada traza con el método del fabricante. La
unidad experimental es una traza completa a corriente fija: las 22 lecturas de potencia de segundo armónico en las 22 posiciones del
micrómetro. Una réplica es una traza nueva e independiente: se fija de nuevo la corriente, se lleva el micrómetro más allá del extremo
del barrido y se recorre otra vez en el mismo sentido anotando lecturas nuevas. Dos lecturas del mismo barrido no son réplicas. El láser
no se apaga entre réplicas.""")
    D.fig(F.esquema_flujo(), "Flujo del experimento: de la corriente fijada a la decisión estadística por corriente.", "Los autores.")
    D.sec(2, "2.3", "Diseño e hipótesis")
    D.p("""Diseño de comparación simple, caso 2 (una media frente a un patrón, σ desconocida), aplicado por nivel. Tres niveles de corriente
de bombeo, elegidos entre los de la hoja de fábrica por ser los de mayor señal de segundo armónico (7,23 A supera el máximo del
controlador). Nivel de significancia α = 0,05, dos colas.""")
    D.tab("Hipótesis por nivel", ["Nivel", "Corriente", "τ<sub>0</sub> (fs)", "H<sub>0</sub>", "H<sub>A</sub>", "Regla de rechazo (n = 9)"],
          [["I₁", "5 A", "107", "μ₁ = 107", "μ₁ ≠ 107", f"|t₀| > {f1(tcrit, 3)}"], ["I₂", "6 A", "76", "μ₂ = 76", "μ₂ ≠ 76", f"|t₀| > {f1(tcrit, 3)}"],
           ["I₃", "7 A", "54", "μ₃ = 54", "μ₃ ≠ 54", f"|t₀| > {f1(tcrit, 3)}"]], first_left=False)
    D.p("""Además de la prueba, la decisión práctica se toma con el intervalo de confianza del 95 % de μ<sub>k</sub> − τ<sub>0,k</sub> frente a
una banda de ±10 fs: si el intervalo queda dentro de la banda, el nivel se declara conforme; si queda por fuera, hay una desviación; si
cruza el límite, el resultado es no concluyente. El valor δ = 10 fs se justificó en el protocolo con la regla de precedencia: la hoja de
fábrica no trae tolerancia, pero a 7 A la tabla 4 da un límite de aceptación (< 80 fs) y un resultado (70 fs) cuya diferencia es 10 fs; ese
valor coincide con el error que introduce cambiar la forma supuesta (≈ 9 %) y es alcanzable con el tiempo disponible.""")
    D.sec(2, "2.4", "Número de réplicas")
    S1, n1 = pilc["I1"]["S"], pilc["I1"]["n"]
    D.p(f"""El 24 de octubre de 2026 se corrió un piloto de 15 trazas (5 por corriente, orden sorteado); 8 fueron válidas. Con el ajuste sech²
la mayor desviación estándar fue S = {f1(S1, 2)} fs (5 A, n = {n1}). La σ previa conservadora es el límite superior de confianza del 80 % de esa S,
σ = {f1(pil['factor'], 3)} × {f1(S1, 2)} = {f1(pil['sigma'], 2)} fs. Con δ = 10 fs, d = δ/σ = {f1(pil['d'], 2)}, α = 0,05 y dos colas, la distribución t no
central da potencia ≥ 0,90 con n = {pil['n']} réplicas por corriente (potencia {f1(pil['potencia_n'], 3)}). El plan del protocolo fue de 9 réplicas por
corriente (3 réplicas por corriente y por día durante tres días, en orden sorteado), con lo que la potencia prevista para 10 fs es
{f1(potencia(9, pil['d']), 3)} y la menor diferencia detectable con potencia 0,90 es {f1(pil['delta_det']['9'], 1)} fs.""")
    D.tab("Número de réplicas por corriente según el estimador (piloto del 24 oct 2026)",
          ["Estimador", "S mayor del piloto (fs)", "σ conservadora (fs)", "d = 10/σ", "n (potencia ≥ 0,90)"],
          [[k.replace("fwhm_sech", "FWHM × 0,65 (sech²)").replace("fwhm_gauss", "FWHM × 0,7071 (gauss)").replace("fit_sech", "Ajuste sech²").replace("fit_gauss", "Ajuste gaussiano"),
            f1(P["resumen"][f"{k}|sin_R01"]["S_max"], 2), f1(P["resumen"][f"{k}|sin_R01"]["sigma"], 2), f1(P["resumen"][f"{k}|sin_R01"]["d"], 2),
            str(P["resumen"][f"{k}|sin_R01"]["n"])] for k in ("fwhm_sech", "fwhm_gauss", "fit_sech", "fit_gauss")],
          "Los autores, informe del piloto (24 oct 2026).")
    D.fig(img(f"{figdir}/../../protocolo/figuras/oc.png"), "Curva de operación característica de la prueba t de una muestra usada para fijar n (σ = 7,13 fs, α = 0,05, dos colas).",
          "Los autores, presentación del protocolo (25 oct 2026).")
    D.sec(2, "2.5", "Procedimiento de medición")
    D.add("<ol><li>Encender el láser y dejarlo estabilizar; fijar la corriente de bombeo del día y esperar 5 min si cambió.</li>"
          "<li>Llevar el micrómetro más allá del extremo inferior del barrido (posición 0 µm) y avanzar siempre en el mismo sentido, con paso de 10 µm, "
          "para que el juego mecánico del micrómetro no cambie la posición.</li>"
          "<li>En cada una de las 22 posiciones (0 a 210 µm) anotar la potencia óptica de segundo armónico leída en el medidor (W) en la columna B de la hoja Rk del libro.</li>"
          "<li>Anotar la hora de inicio y de fin de cada traza en el Registro. No descartar ninguna traza en el momento; una traza solo se descarta por una causa anotada al tomarla, nunca por el valor que dio, y se repone (hojas R10–R12).</li>"
          "<li>Repetir desde el paso 2 hasta completar las 9 réplicas de la corriente.</li>"
          "<li>Analizar con el programa fijo: fondo (promedio de las 2 lecturas de cada ala), normalización, cruces a media altura interpolados, Δτ<sub>AC</sub>, τ<sub>p</sub> = 0,65·Δτ<sub>AC</sub> y estado de la traza (Excel); ajuste sech² y gaussiano de toda la traza (Python).</li></ol>")
    D.sec(2, "2.6", "Plan previsto y plan ejecutado")
    D.p("""El protocolo preveía tres sesiones con las tres corrientes mezcladas en orden sorteado dentro de cada día (3 réplicas por corriente
y por día), de modo que el día quedara balanceado. Por disponibilidad del laboratorio el plan ejecutado fue distinto: cada corriente se
midió completa en un día, el 27, el 28 y el 29 de octubre de 2026, con las 9 réplicas seguidas. Con ese plan el día queda confundido con la
corriente: la S de cada corriente mide solo la repetibilidad dentro de la sesión, y cualquier diferencia entre sesiones (calentamiento,
temperatura, alineación) se suma a la diferencia frente al patrón. La figura siguiente contrasta los dos planes y la tabla resume las
sesiones. La hora de encendido del láser y la temperatura no quedaron anotadas en los libros.""")
    D.fig(F.esquema_diseno(dias), "Plan balanceado del protocolo frente al plan ejecutado (una corriente por día).", "Los autores.")
    D.tab("Sesiones de medición ejecutadas",
          ["Nivel", "Fecha", "Trazas", "Primera traza (inicio)", "Última traza (fin)", "Duración media por traza (min)", "Entre inicios (min)", "Válidas"],
          [[NOM[c], d["fecha"], str(d["n_trazas"]), d["primera"], d["ultima_fin"] if c != "I2" else "07:57 (hora de fin de R09 igual a la de inicio: error de anotación)",
            f1(d["duracion_media"], 1), f1(d["entre_inicios_media"], 1), f"{d['n_validas']} de 9"] for c, d in dias.items()],
          first_left=False)
    D.sec(2, "2.7", "Análisis estadístico")
    D.p("""Por corriente: gráficas (diagrama de puntos con τ<sub>0</sub> marcado y τ<sub>p</sub> contra el orden de medición); supuestos de la
prueba t (normalidad con gráfica de probabilidad normal, prueba de Shapiro-Wilk y estadístico de Anderson-Darling; independencia con la
gráfica contra el orden y el estadístico de Durbin-Watson); prueba t de una muestra con n, ȳ, S, error estándar, t<sub>0</sub>, grados de
libertad, valor P e IC del 95 %; decisión frente a la banda de ±10 fs; potencia alcanzada con la S real y δ detectable. El mismo
cálculo se aplica al ajuste gaussiano, frente a la hoja de fábrica tal cual (107, 76 y 54 fs) y frente a la hoja reinterpretada con la misma forma
(sección 3.4.2). Como análisis de sensibilidad: el mismo cálculo con el estimador FWHM × 0,65 y la prueba no paramétrica de Wilcoxon de rangos con
signo frente a τ<sub>0</sub>, para las dos formas. Como diagnóstico entre niveles: pruebas de Levene y Bartlett, ANOVA de un
factor de τ<sub>p</sub> por corriente y razón ȳ<sub>k</sub>/τ<sub>0,k</sub>. Los cálculos se hicieron en Python (numpy, scipy) y se
verificaron contra el libro de Excel (t<sub>0</sub>, P e IC del estimador FWHM coinciden en las tres corrientes).""")

    # ============================================================== resultados
    D.sec(1, "3.", "Resultados", cap=True)
    D.sec(2, "3.1", "Trazas medidas")
    D.p(f"""Se obtuvieron las 27 trazas previstas, 9 por corriente, todas con 22 lecturas y todas marcadas como válidas en el Registro; no hubo
reposiciones. Las figuras siguientes muestran cada traza con su ajuste sech² (línea continua) y gaussiano (discontinua). El ajuste sech²
describe las 27 trazas con R² ≥ {f1(r2_min, 3)}. Al revisar el libro de 6 A se encontró que la lectura en 130 µm de la traza R03 se había digitado
con un orden de magnitud de menos (2,66 × 10<sup>−6</sup> W en lugar de 2,66 × 10<sup>−5</sup> W); se corrigió en el libro el 4 de diciembre de 2026 y todo
el análisis se rehízo con el dato corregido. La señal de alarma fue el R² de esa traza (0,892 antes de corregir, {f1(r2_r03, 3)} después), y por eso la
recomendación de un control de calidad por traza se mantiene. En 5 A el pico de la traza quedó en ≈ 118 µm y el barrido
cubrió 2,3 anchos de autocorrelación a la izquierda y 1,8 a la derecha (el libro marcó el aviso correspondiente); en 6 y 7 A cubrió más de
2,4 anchos a cada lado. El pico de señal fue de 100 a 360 veces el nivel de las alas.""")
    for c in ("I1", "I2", "I3"):
        D.fig(F.fig_trazas(dias, c), f"Las nueve trazas a {CUR[c]} ({dias[c]['fecha']}) con los ajustes sech² (línea continua) y gaussiano (discontinua). Potencia en W, como la da el medidor.",
              "Los autores.")
    filas = []
    for c in ("I1", "I2", "I3"):
        for t in dias[c]["trazas"]:
            filas.append([f"{t['hoja']} ({CUR[c]})", t["inicio"], t["fin"], str(t["lect_fwhm"]), f1(t["fwhm_fs"]), f1(t["taup_fwhm_sech"]),
                          f1(t["fit_sech"]["tau_p"]), f1(t["fit_sech"]["se_tau_p"]), f1(t["fit_sech"]["r2"], 4),
                          f1(t["fit_gauss"]["tau_p"]), f1(t["fit_gauss"]["r2"], 4)])
    D.tab("Resultado por traza: ancho a media altura de la traza y ancho de pulso con los tres estimadores",
          ["Traza", "Inicio", "Fin", "Lect. en FWHM", "Δτ<sub>AC</sub> (fs)", "τ<sub>p</sub> FWHM × 0,65 (fs)", "τ<sub>p</sub> ajuste sech² (fs)", "± EE", "R²", "τ<sub>p</sub> ajuste gauss (fs)", "R²"],
          filas, cls="nw")
    D.sec(2, "3.2", "Resumen por corriente")
    t_desc = D.tab("Estadísticos descriptivos de τ<sub>p</sub> por corriente (ajuste sech²) y comparación con la hoja de fábrica",
          ["Nivel", "n", "Media ȳ (fs)", "S (fs)", "CV (%)", "EE = S/√n (fs)", "Mín. (fs)", "Máx. (fs)", "τ<sub>0</sub> (fs)", "ȳ − τ<sub>0</sub> (fs)", "ȳ/τ<sub>0</sub>"],
          [[NOM[c], str(R[c]["n"]), f1(R[c]["media"], 2), f1(R[c]["S"], 2), f1(R[c]["CV"], 2), f1(R[c]["EE"], 2), f1(min(R[c]["valores"])), f1(max(R[c]["valores"])),
            f1(R[c]["tau0"], 0), f1(R[c]["dif"]), f1(R[c]["razon"], 2)] for c in R], first_left=False, cls="nw")
    D.fig(F.fig_puntos(R), "Diagrama de puntos de τ<sub>p</sub> por corriente (ajuste sech²), con la media, su IC del 95 % y el valor de fábrica τ<sub>0</sub>.",
          "Los autores.")
    D.p(f"""Dos cosas se ven de inmediato. La dispersión entre réplicas es muy pequeña en las tres corrientes (S de {f1(R['I1']['S'], 2)}, {f1(R['I2']['S'], 2)} y {f1(R['I3']['S'], 2)} fs,
CV ≈ 1 %), menor incluso que la del piloto. Y las medias quedan muy lejos de los valores de fábrica:
{f1(R['I1']['razon'], 2)} veces a 5 A, {f1(R['I2']['razon'], 2)} veces a 6 A y {f1(R['I3']['razon'], 2)} veces a 7 A, con la razón creciendo hacia la corriente alta
(el pulso más corto), igual que en el piloto.""")
    t_desc_g = D.tab("Estadísticos descriptivos de τ<sub>p</sub> por corriente (ajuste gaussiano) y comparación con la hoja de fábrica tal cual (τ<sub>0</sub>) y reinterpretada con la forma gaussiana (τ<sub>0,G</sub>)",
          ["Nivel", "n", "Media ȳ (fs)", "S (fs)", "CV (%)", "EE = S/√n (fs)", "Mín. (fs)", "Máx. (fs)", "τ<sub>0</sub> (fs)", "ȳ − τ<sub>0</sub> (fs)", "ȳ/τ<sub>0</sub>",
           "τ<sub>0,G</sub> (fs)", "ȳ/τ<sub>0,G</sub>"],
          [[NOM[c], str(RG[c]["n"]), f1(RG[c]["media"], 2), f1(RG[c]["S"], 2), f1(RG[c]["CV"], 2), f1(RG[c]["EE"], 2), f1(min(RG[c]["valores"])), f1(max(RG[c]["valores"])),
            f1(RG[c]["tau0"], 0), f1(RG[c]["dif"]), f1(RG[c]["razon"], 2), f1(RGb[c]["tau0"], 1), f1(RGb[c]["razon"], 2)] for c in RG], first_left=False, cls="nw")
    D.p(f"""Con las mismas trazas, el ajuste gaussiano da entre +{f1(min(sesgo_g), 0)} % y +{f1(max(sesgo_g), 0)} % más que el sech²,
mientras que la dispersión entre réplicas es del mismo orden (S de {f1(RG['I1']['S'], 2)}, {f1(RG['I2']['S'], 2)} y {f1(RG['I3']['S'], 2)} fs; CV ≈ 1 %). La razón con la hoja tal cual
(ȳ/τ<sub>0</sub>) es {f1(RG['I1']['razon'], 2)}, {f1(RG['I2']['razon'], 2)} y {f1(RG['I3']['razon'], 2)}; con la hoja reinterpretada (ȳ/τ<sub>0,G</sub>), {f1(RGb['I1']['razon'], 2)}, {f1(RGb['I2']['razon'], 2)} y {f1(RGb['I3']['razon'], 2)}. La
tabla {t_desc_g} es gemela de la tabla {t_desc}.""")
    D.sec(2, "3.3", "Verificación de los supuestos")
    D.sec(3, "3.3.1", "Independencia")
    D.p(f"""Las réplicas se tomaron una tras otra, en el orden de los libros. La gráfica de τ<sub>p</sub> contra el orden no muestra tendencia
ni rachas dentro de ninguna sesión; el estadístico de Durbin-Watson de los residuos (τ<sub>p</sub> menos la media de su corriente) es
{f1(R['I1']['DW'], 2)}, {f1(R['I2']['DW'], 2)} y {f1(R['I3']['DW'], 2)} por corriente y {f1(glob['DW_global'], 2)} en conjunto, valores entre {f1(dw_lo, 2)} y {f1(dw_hi, 2)}, cercanos a 2, que no indican
autocorrelación de primer orden. Como el orden de las corrientes no se sorteó (una por día), la independencia entre niveles descansa en el
supuesto de que no hubo deriva entre sesiones; dentro de cada sesión la hora no muestra efecto.""")
    D.fig(F.fig_orden(dias, R), "τ<sub>p</sub> contra el orden de medición dentro de cada sesión (línea discontinua: media de la corriente).", "Los autores.")
    D.fig(F.fig_residuos(glob), "Residuos (τ<sub>p</sub> − media de su corriente) en el orden cronológico de las 27 trazas.", "Los autores.")
    D.sec(3, "3.3.2", "Normalidad")
    D.p(f"""La tabla y la gráfica de probabilidad normal resumen las pruebas por corriente. A 6 A y a 7 A no hay evidencia contra la normalidad
(Shapiro-Wilk P = {f1(R['I2']['shapiro_P'], 3)} y {f1(R['I3']['shapiro_P'], 3)}). A 5 A la prueba da P = {f1(R['I1']['shapiro_P'], 3)}: los nueve valores están en un rango de 5 fs, con dos réplicas
en 216 fs y el resto entre 211 y 214, lo que con n = 9 basta para apartar la prueba; en la gráfica los puntos siguen la recta sin colas
largas y, con una dispersión de 2 fs frente a una diferencia de 106 fs, la decisión no depende de ese supuesto. Como a 5 A la normalidad es
dudosa, en las tres corrientes se reporta la t y se añade, como respaldo, la prueba de Wilcoxon.""")
    D.tab("Pruebas de normalidad e independencia de τ<sub>p</sub> por corriente (ajuste sech²)",
          ["Nivel", "n", "Shapiro-Wilk W", "Valor P", "Anderson-Darling A²", "Valor P aprox.", "Durbin-Watson", "Conclusión"],
          [[NOM["I1"], "9", f1(R["I1"]["shapiro_W"], 3), f1(R["I1"]["shapiro_P"], 3), f1(R["I1"]["AD_A2"], 3), f1(R["I1"]["AD_P"], 3), f1(R["I1"]["DW"], 2), "Normalidad dudosa por el agrupamiento en 216 fs; sin efecto en la decisión"],
           [NOM["I2"], "9", f1(R["I2"]["shapiro_W"], 3), f1(R["I2"]["shapiro_P"], 3), f1(R["I2"]["AD_A2"], 3), f1(R["I2"]["AD_P"], 3), f1(R["I2"]["DW"], 2), "Se cumplen"],
           [NOM["I3"], "9", f1(R["I3"]["shapiro_W"], 3), f1(R["I3"]["shapiro_P"], 3), f1(R["I3"]["AD_A2"], 3), f1(R["I3"]["AD_P"], 3), f1(R["I3"]["DW"], 2), "Se cumplen"]],
          first_left=False)
    assert [c for c in R if RG[c]["shapiro_P"] < 0.05] == ["I1"]
    D.tab("Pruebas de normalidad e independencia de τ<sub>p</sub> por corriente (ajuste gaussiano)",
          ["Nivel", "n", "Shapiro-Wilk W", "Valor P", "Anderson-Darling A²", "Valor P aprox.", "Durbin-Watson", "Conclusión"],
          [[NOM[c], "9", f1(RG[c]["shapiro_W"], 3), f1(RG[c]["shapiro_P"], 3), f1(RG[c]["AD_A2"], 3), f1(RG[c]["AD_P"], 3), f1(RG[c]["DW"], 2),
            "Normalidad dudosa (P < 0,05), igual que con sech²; sin efecto en la decisión" if RG[c]["shapiro_P"] < 0.05 else "Se cumplen"] for c in R],
          first_left=False)
    D.p(f"""Con el ajuste gaussiano la prueba de Shapiro-Wilk da P = {f1(RG['I1']['shapiro_P'], 3)}, {f1(RG['I2']['shapiro_P'], 3)} y {f1(RG['I3']['shapiro_P'], 3)} a 5, 6 y 7 A. Comparando cada P con 0,05, a 6 A y a 7 A no hay
evidencia contra la normalidad; a 5 A P < 0,05 y la normalidad es dudosa, igual que con sech², y se aplica el mismo respaldo con la prueba de Wilcoxon. Los estadísticos de Durbin-Watson ({f1(RG['I1']['DW'], 2)}, {f1(RG['I2']['DW'], 2)} y {f1(RG['I3']['DW'], 2)}) tampoco indican autocorrelación de primer orden.""")
    D.fig(F.fig_normal(R), "Gráficas de probabilidad normal de τ<sub>p</sub> por corriente (ajuste sech²).", "Los autores.")
    D.sec(2, "3.4", "Prueba t de una muestra por corriente")
    D.p("""La prueba de la sección 2.3 se aplica a cada una de las dos formas de ajuste. El sech² es la forma de referencia para la decisión, porque es la
que usa el fabricante (factor 0,65); el gaussiano se reporta completo al lado, con la misma prueba y con dos valores de referencia (sección 3.4.2).""")
    D.sec(3, "3.4.1", "Ajuste sech²")
    D.p("""Salida literal de la prueba, en el formato de Minitab (<i>One-Sample T</i>), para el ajuste sech². En las tres corrientes
|t<sub>0</sub>| supera por mucho el valor crítico y el valor P es menor que 10<sup>−6</sup>: se rechaza H<sub>0</sub>. El IC del 95 % de la
diferencia μ − τ<sub>0</sub> queda completamente por fuera de la banda de ±10 fs en las tres: la decisión es “desviación” en los tres niveles.""")
    for c in ("I1", "I2", "I3"):
        p = R[c]
        D.add(f"""<div class="mono">One-Sample T: τp (sech²) · {CUR[c]} · {dias[c]['fecha']}
Test of μ = {p['tau0']:.0f} vs ≠ {p['tau0']:.0f}
Variable   N     Mean    StDev  SE Mean        95% CI             T        P
τp (fs)    {p['n']}  {p['media']:7.2f}  {p['S']:7.2f}  {p['EE']:7.3f}  ({p['IC'][0]:7.2f}, {p['IC'][1]:7.2f})  {p['t0']:7.2f}  {p['P']:.1e}
Diferencia ȳ − τ0 = {p['dif']:.2f} fs;  IC 95 % de μ − τ0: ({p['IC'][0] - p['tau0']:.2f}, {p['IC'][1] - p['tau0']:.2f}) fs;  t crítico t(0,025; {p['gl']}) = {p['t_crit']:.3f}</div>""")
    D.tab("Prueba t de una muestra por corriente (ajuste sech², α = 0,05, dos colas) y decisión frente a la banda de ±10 fs",
          ["Nivel", "H<sub>0</sub>", "ȳ (fs)", "S (fs)", "t<sub>0</sub>", "g.l.", "t crítico", "Valor P", "IC 95 % de μ − τ<sub>0</sub> (fs)", "¿Rechaza H<sub>0</sub>?", "Decisión"],
          [[NOM[c], f"μ = {R[c]['tau0']:.0f}", f1(R[c]["media"], 2), f1(R[c]["S"], 2), f1(R[c]["t0"], 2), "8", f1(tcrit, 3), "< 0,0001",
            f"+{f1(R[c]['IC'][0] - R[c]['tau0'])} a +{f1(R[c]['IC'][1] - R[c]['tau0'])}", "Sí", "Desviación"] for c in R], first_left=False, cls="nw")
    D.sec(3, "3.4.2", "Ajuste gaussiano")
    D.p("""Con el ajuste gaussiano se aplica la misma prueba (α = 0,05, dos colas, 8 g.l.) frente a dos valores de referencia, y se reportan los dos.""")
    D.p("""(a) <b>Hoja tal cual</b>: τ<sub>0</sub> = 107, 76 y 54 fs. Es la H<sub>0</sub> del diseño y la comparación literal: lo que mide el autocorrelador con la
forma gaussiana frente al número de la hoja de fábrica.""")
    D.p("""(b) <b>Hoja reinterpretada con la misma forma</b>. La hoja de fábrica obtuvo su valor aplicando el factor 0,65 (sech²) a la traza de autocorrelación; la
misma traza de fábrica, leída como gaussiana, da un ancho de pulso mayor en la razón entre los factores de deconvolución:""")
    D.eq(r"\tau_{0,G} = \tau_0\,\frac{0{,}7071}{0{,}65}")
    D.p(f"""es decir, {f1(RGb['I1']['tau0'], 1)}, {f1(RGb['I2']['tau0'], 1)} y {f1(RGb['I3']['tau0'], 1)} fs a 5, 6 y 7 A (calculado con los valores completos de los factores). La referencia (b) es la comparación
coherente en forma, porque compara una gaussiana con una gaussiana a partir de la misma traza; la (a) es la literal del diseño, porque su H<sub>0</sub> es el valor
de la hoja. Se reportan las dos y se muestra que la decisión no depende de la elección.""")
    for c in ("I1", "I2", "I3"):
        for etq, tau0, p in (("(a) hoja tal cual", R[c]["tau0"], RG[c]), ("(b) hoja reinterpretada, τ0,G", RGb[c]["tau0"], RGb[c])):
            icg = RG[c]["IC"]
            D.add(f"""<div class="mono">One-Sample T: τp (gaussiano) · {CUR[c]} · {dias[c]['fecha']} · referencia {etq}
Test of μ = {tau0:.1f} vs ≠ {tau0:.1f}
Variable   N     Mean    StDev  SE Mean        95% CI             T        P
τp (fs)    {RG[c]['n']}  {RG[c]['media']:7.2f}  {RG[c]['S']:7.2f}  {RG[c]['EE']:7.3f}  ({icg[0]:7.2f}, {icg[1]:7.2f})  {p['t0']:7.2f}  {p['P']:.1e}
Diferencia ȳ − referencia = {p['dif']:.2f} fs;  IC 95 % de μ − referencia: ({icg[0] - tau0:.2f}, {icg[1] - tau0:.2f}) fs;  t crítico t(0,025; {p['gl']}) = {p['t_crit']:.3f}</div>""")
    filas = []
    for c in R:
        for etq, tau0, p in (("(a) hoja", R[c]["tau0"], RG[c]), ("(b) τ<sub>0,G</sub>", RGb[c]["tau0"], RGb[c])):
            lo, hi = RG[c]["IC"][0] - tau0, RG[c]["IC"][1] - tau0
            filas.append([NOM[c], etq, f"μ = {f1(tau0, 1)}", f1(RG[c]["media"], 2), f1(RG[c]["S"], 2), f1(p["t0"], 2), "8", f1(tcrit, 3), pv(p["P"]),
                          f"{signo(lo)} a {signo(hi)}", "Sí" if p["P"] < 0.05 else "No", decide(lo, hi)])
    D.tab("Prueba t de una muestra por corriente (ajuste gaussiano, α = 0,05, dos colas) frente a la hoja tal cual (a) y a la hoja reinterpretada (b), y decisión frente a la banda de ±10 fs",
          ["Nivel", "Referencia", "H<sub>0</sub>", "ȳ (fs)", "S (fs)", "t<sub>0</sub>", "g.l.", "t crítico", "Valor P", "IC 95 % de la diferencia (fs)", "¿Rechaza H<sub>0</sub>?", "Decisión"],
          filas, first_left=False)
    D.sec(3, "3.4.3", "Comparación de las dos formas")
    dec = lambda c: sorted({decide(R[c]["IC"][0] - R[c]["tau0"], R[c]["IC"][1] - R[c]["tau0"]),
                            decide(RG[c]["IC"][0] - R[c]["tau0"], RG[c]["IC"][1] - R[c]["tau0"]),
                            decide(RG[c]["IC"][0] - RGb[c]["tau0"], RG[c]["IC"][1] - RGb[c]["tau0"])})
    D.tab("Comparación del ajuste sech² y del ajuste gaussiano: media, diferencia frente a su referencia, razón y decisión",
          ["Nivel", "ȳ sech² (fs)", "ȳ gauss. (fs)", "ȳ − τ<sub>0</sub> sech² (fs)", "ȳ − τ<sub>0</sub> gauss. (a) (fs)", "ȳ − τ<sub>0,G</sub> gauss. (b) (fs)",
           "ȳ/τ<sub>0</sub> sech²", "ȳ/τ<sub>0</sub> gauss. (a)", "ȳ/τ<sub>0,G</sub> gauss. (b)", "Decisión"],
          [[NOM[c], f1(R[c]["media"], 2), f1(RG[c]["media"], 2), f1(R[c]["dif"]), f1(RG[c]["dif"]), f1(RGb[c]["dif"]),
            f1(R[c]["razon"], 2), f1(RG[c]["razon"], 2), f1(RGb[c]["razon"], 2), " / ".join(dec(c))] for c in R], first_left=False)
    assert all(dec(c) == ["Desviación"] for c in R)
    D.p(f"""La decisión es la misma con las dos formas y con las dos referencias: desviación en los tres niveles. El estadístico t<sub>0</sub> va de {f1(min(t0_todos), 1)} a {f1(max(t0_todos), 1)}
entre las nueve comparaciones (sech²: {f1(min(R[c]['t0'] for c in R), 1)} a {f1(max(R[c]['t0'] for c in R), 1)}; gaussiano frente a la hoja tal cual: {f1(min(RG[c]['t0'] for c in R), 1)} a {f1(max(RG[c]['t0'] for c in R), 1)};
gaussiano frente a la hoja reinterpretada: {f1(min(RGb[c]['t0'] for c in R), 1)} a {f1(max(RGb[c]['t0'] for c in R), 1)}), siempre muy por encima del valor crítico de {f1(tcrit, 3)}, y la razón entre lo medido y la referencia va de
{f1(min(razon_todas), 2)} a {f1(max(razon_todas), 2)}. La forma cambia la media, pero no la conclusión.""")
    D.sec(2, "3.5", "Análisis de sensibilidad")
    D.p(f"""La conclusión tampoco depende del estimador: con el FWHM interpolado × 0,65 (el cálculo del libro de Excel) las medias
cambian entre +{f1(min(sesgo_f), 0)} % y +{f1(max(sesgo_f), 0)} % frente al ajuste sech², t<sub>0</sub> sigue siendo mayor que
{f1(int(t0_min // 10) * 10, 0)} y el IC sigue por fuera de ±10 fs en las tres corrientes (el ajuste gaussiano se analizó completo en la sección 3.4.2). La prueba de Wilcoxon de rangos con signo, que no exige
normalidad, rechaza H<sub>0</sub> en las tres corrientes con el ajuste sech², con el gaussiano frente a la hoja tal cual y con el gaussiano frente a la hoja reinterpretada
(las nueve diferencias tienen el mismo signo en todos los casos; P = {f1(p_wil_max, 4)}, el menor valor posible con n = 9).""")
    D.tab("Sensibilidad de la prueba al estimador y a la normalidad",
          ["Análisis", "Nivel", "n", "ȳ (fs)", "S (fs)", "t<sub>0</sub>", "Valor P", "IC 95 % de μ − τ<sub>0</sub> (fs)"],
          [["FWHM × 0,65 (Excel)", NOM[c], "9", f1(RF[c]["media"], 2), f1(RF[c]["S"], 2), f1(RF[c]["t0"], 2), sci(RF[c]["P"]), f"+{f1(RF[c]['IC'][0] - RF[c]['tau0'])} a +{f1(RF[c]['IC'][1] - RF[c]['tau0'])}"] for c in R] +
          [["Wilcoxon (sech²)", NOM[c], "9", f1(R[c]["media"], 2), "—", f"W = {wil[c].statistic:.0f}", f1(wil[c].pvalue, 4), "—"] for c in R] +
          [["Wilcoxon (gauss., (a) hoja)", NOM[c], "9", f1(RG[c]["media"], 2), "—", f"W = {wilGa[c].statistic:.0f}", f1(wilGa[c].pvalue, 4), "—"] for c in R] +
          [["Wilcoxon (gauss., (b) τ<sub>0,G</sub>)", NOM[c], "9", f1(RG[c]["media"], 2), "—", f"W = {wilGb[c].statistic:.0f}", f1(wilGb[c].pvalue, 4), "—"] for c in R], cls="nw")
    D.sec(2, "3.6", "Potencia alcanzada y diferencia detectable")
    D.p(f"""Con n = 9 y la S observada, la potencia de la prueba para una diferencia de 10 fs es {f1(pot['I1'], 3)} a 5 A, {f1(pot['I2'], 3)} a 6 A
y {f1(pot['I3'], 3)} a 7 A; las diferencias detectables con potencia 0,90 son {f1(R['I1']['delta_det'])}, {f1(R['I2']['delta_det'])} y {f1(R['I3']['delta_det'])} fs. En las
tres corrientes la precisión lograda supera con mucho la planeada (σ previa de 7,13 fs) y las diferencias observadas ({f1(R['I1']['dif'])}, {f1(R['I2']['dif'])} y
{f1(R['I3']['dif'])} fs) están muy por encima de 10 fs. Con el ajuste gaussiano las diferencias detectables son {f1(RG['I1']['delta_det'])}, {f1(RG['I2']['delta_det'])} y {f1(RG['I3']['delta_det'])} fs.""")
    D.fig(F.fig_oc(R), "Potencia de la prueba t de una muestra contra la diferencia verdadera, con n = 9 y la S observada en cada corriente.", "Los autores.")
    D.sec(2, "3.7", "Diagnóstico entre corrientes")
    an = res_all["fit_sech"]["anova"]
    D.p(f"""Como diagnóstico descriptivo, la ANOVA de un factor confirma lo evidente, que las medias de τ<sub>p</sub> difieren entre
corrientes (F<sub>0</sub> = {f1(an['F'], 1)} con 2 y 24 g.l., P < 0,0001), y las pruebas de homogeneidad de varianzas no rechazan la igualdad:
Levene (robusta, con la mediana) P = {f1(res_all['fit_sech']['levene'][1], 3)} y Bartlett P = {f1(res_all['fit_sech']['bartlett'][1], 3)}. Lo relevante para la verificación es la razón entre lo medido y lo esperado: {f1(R['I1']['razon'], 2)}, {f1(R['I2']['razon'], 2)} y
{f1(R['I3']['razon'], 2)}, cercana a 2 en las dos corrientes bajas y claramente mayor en la alta.""")
    D.tab("ANOVA de un factor de τ<sub>p</sub> por corriente (ajuste sech²; diagnóstico descriptivo)",
          ["SV", "SS", "DF", "MS", "F<sub>0</sub>", "P-Value"],
          [["Corriente", f1(an["SSB"], 1), "2", f1(an["SSB"] / 2, 1), f1(an["F"], 2), "< 0,0001"], ["Error", f1(an["SSW"], 1), "24", f1(an["SSW"] / 24, 2), "", ""],
           ["Total", f1(an["SSB"] + an["SSW"], 1), "26", "", "", ""]], tot=(2,))
    D.sec(2, "3.8", "Comparación con el piloto")
    D.p(f"""El piloto del 24 de octubre, con el mismo montaje, dio {f1(pilc['I1']['media'])} fs a 5 A (n = 5, S = {f1(pilc['I1']['S'], 2)}), {f1(pilc['I2']['media'])} fs a 6 A
(n = 1) y {f1(pilc['I3']['media'])} fs a 7 A (n = 2). A 7 A el valor definitivo ({f1(R['I3']['media'])} fs) coincide con el piloto dentro de {math.ceil(dpi['I3'])} fs, y a 6 A dentro de
{math.ceil(dpi['I2'])} fs. A 5 A, en cambio, la medición definitiva dio {f1(R['I1']['media'])} fs, {f1(R['I1']['media'] - pilc['I1']['media'])} fs más que el piloto; la diferencia entre las dos
sesiones es significativa (prueba t de Welch: t = {f1(welch.statistic, 2)}, {f1(dfw, 1)} g.l., P = {f1(welch.pvalue, 4)}) y es varias veces mayor que la S dentro de cada
sesión. Es decir, entre un día y otro el ancho medido a 5 A cambió más de lo que cambia entre réplicas del mismo día, justo el tipo de
variación que el plan ejecutado no puede separar del efecto de la corriente.""")
    D.fig(F.fig_piloto(R, pilc), "τ<sub>p</sub> por traza en el piloto (24 oct) y en la medición definitiva, con el valor de fábrica.", "Los autores.")

    # ============================================================== discusión
    D.sec(1, "4.", "Discusión", cap=True)
    D.sec(2, "4.1", "Qué responde la prueba y qué no")
    D.p(f"""Desde el diseño de comparación simple, el resultado es inequívoco en su propio terreno: en los tres niveles la media del ancho
medido es distinta del valor de fábrica, con t<sub>0</sub> entre {f1(min(R[c]['t0'] for c in R), 0)} y {f1(max(R[c]['t0'] for c in R), 0)} frente a un valor crítico de
{f1(tcrit, 2)}, y los intervalos de confianza de la diferencia empiezan en +{f1(ic_lo)} fs, {veces_banda} veces por encima de la banda de
±10 fs que se fijó como diferencia que importa. La precisión lograda es tal que la prueba habría detectado diferencias de {f1(dd_lo, 1)} a {f1(dd_hi, 1)} fs; la
diferencia real es de {f1(dif_lo, 0)} a {f1(dif_hi, 0)} fs. Ningún supuesto en duda cambia esa lectura: la prueba no paramétrica, el otro estimador y el ajuste gaussiano (frente a las dos referencias de la
sección 3.4.2) llevan a la misma decisión.""",
        """Lo que la prueba no dice es por qué. La hipótesis H<sub>0</sub>: μ<sub>k</sub> = τ<sub>0,k</sub> compara lo que mide el autocorrelador con lo
que midió el fabricante; rechazarla significa que el sistema láser más montaje más procedimiento no reproduce el valor de fábrica, no
que el láser haya cambiado. Separar las dos cosas exige información que el experimento no recogió, y la discusión siguiente ordena las
explicaciones compatibles con los datos.""")
    D.sec(2, "4.2", "La confusión del día con la corriente")
    D.p(f"""El plan ejecutado midió cada corriente en un día distinto. En términos del modelo, la observación es y<sub>kj</sub> = μ<sub>k</sub> +
β<sub>día(k)</sub> + ε<sub>kj</sub>, y como cada k va con un solo día, μ<sub>k</sub> y β<sub>día(k)</sub> entran sumados: están confundidos. Dos
consecuencias concretas. Primera, la S<sub>k</sub> de cada corriente ({f1(R['I1']['S'], 2)}, {f1(R['I2']['S'], 2)} y {f1(R['I3']['S'], 2)} fs) es la repetibilidad
dentro de una sesión, no la reproducibilidad entre sesiones; el error estándar que usa la prueba es por eso optimista. Segunda, el único
dato que hay sobre la variación entre sesiones, la comparación con el piloto a 5 A, muestra un cambio de {f1(R['I1']['media'] - pilc['I1']['media'])} fs entre
dos días con el mismo montaje, mayor que δ = 10 fs. Si en el plan balanceado del protocolo cada corriente hubiera tenido réplicas en los
tres días, esa variación habría entrado en S<sub>k</sub> y el día se habría podido analizar como bloque.""",
        f"""Aun así, la confusión no amenaza la conclusión principal: para que el día explicara la diferencia frente a fábrica haría falta un
efecto de sesión de {f1(dif_lo, 0)} a {f1(dif_hi, 0)} fs, entre {f1(dif_lo / d_pil, 1)} y {f1(dif_hi / d_pil, 1)} veces el cambio observado entre el piloto y la sesión definitiva, y en la misma
dirección los tres días. Sí limita la precisión con que se puede afirmar cuánto vale la diferencia, y obliga a leer las S de la tabla {t_desc}
como cotas inferiores de la variabilidad del método.""")
    D.sec(2, "4.3", "Explicaciones compatibles con los datos")
    D.p(f"""Tres mecanismos, no excluyentes, pueden producir un ancho medido mayor que el de fábrica; los datos permiten decir algo sobre cada uno.
El dato que más los distingue es que la razón medido/fábrica no es constante: {f1(R['I1']['razon'], 2)}, {f1(R['I2']['razon'], 2)} y {f1(R['I3']['razon'], 2)} a 5, 6 y 7 A. Entre 5 y 7 A
la hoja de fábrica se acorta a la mitad (de 107 a 54 fs), mientras que el ancho medido solo baja de {f1(R['I1']['media'])} a {f1(R['I3']['media'])} fs (un factor
{f1(R['I1']['media'] / R['I3']['media'], 2)}).""")
    D.sec(3, "4.3.1", "¿Un error de escala del eje de retardo?")
    D.p(f"""Un error de escala en el eje de retardo, por ejemplo que el desplazamiento leído en el micrómetro no fuera el desplazamiento real del
retrorreflector, multiplicaría todos los anchos por la misma constante, y la razón medido/fábrica sería la misma en las tres corrientes. No
lo es. La tabla muestra qué pasaría con el factor que mejor encaja a 5 y 6 A, un factor 2 (todos los anchos a la mitad): a 5 A,
{f1(fac1['I1']['media'])} fs frente a 107 (no se rechaza H<sub>0</sub>, P = {f1(fac1['I1']['P'], 3)}); a 6 A, {f1(fac1['I2']['media'])} fs frente a 76 (se rechaza, P {pv(fac1['I2']['P'])}, pero la
diferencia de {f1(fac1['I2']['media'] - 76)} fs, con IC de +{f1(fac1['I2']['IC'][0] - 76)} a +{f1(fac1['I2']['IC'][1] - 76)} fs, queda dentro de la banda de ±10 fs); a 7 A,
{f1(fac1['I3']['media'])} fs frente a 54 (se rechaza, P {pv(fac1['I3']['P'])}, con una diferencia de {f1(fac1['I3']['media'] - 54)} fs). Un mismo factor no deja los tres niveles en la
banda: a 7 A sobran {f1(fac1['I3']['media'] - 54)} fs, justo en el pulso más corto, que es el que más ensancha la dispersión. Como además el retardo τ = 2Δx/c sale
directamente de la geometría del brazo (sección 1.4.2), descartamos el error de escala como causa principal de la diferencia; verificar el eje
con un desplazamiento conocido sigue siendo una buena práctica, pero no es la explicación. Una salvedad: el argumento usa el patrón de la
tabla 5 de la hoja de fábrica (54 fs a 7 A); con los 70 fs de la tabla 4 de la misma hoja la razón a 7 A sería {f1(R['I3']['media'] / 70, 2)} y el patrón sería
menos claro, otra razón para aclarar esa discrepancia con Calmar.""")
    D.tab("Prueba del error de escala: resultado si todos los anchos se dividieran entre 2",
          ["Nivel", "τ<sub>0</sub> (fs)", "ȳ/2 (fs)", "S/2 (fs)", "t<sub>0</sub>", "Valor P", "IC 95 % de μ − τ<sub>0</sub> (fs)", "Decisión"],
          [[NOM[c], f1(R[c]["tau0"], 0), f1(fac1[c]["media"]), f1(fac1[c]["S"], 2), f1(fac1[c]["t0"], 2), pv(fac1[c]["P"]),
            f"{'+' if fac1[c]['IC'][0] - R[c]['tau0'] > 0 else ''}{f1(fac1[c]['IC'][0] - R[c]['tau0'])} a {'+' if fac1[c]['IC'][1] - R[c]['tau0'] > 0 else ''}{f1(fac1[c]['IC'][1] - R[c]['tau0'])}", "No se rechaza H₀" if fac1[c]["P"] > 0.05 else "Se rechaza H₀"] for c in R],
          "Los autores (cálculo hipotético, no una medición).", first_left=False, cls="nw")
    D.sec(3, "4.3.2", "Dispersión en el camino óptico")
    D.p(f"""El segundo mecanismo es el ensanchamiento por GDD del vidrio que atraviesa el pulso antes del cristal, más el del propio cristal.
Su firma es que ensancha más los pulsos más cortos, y la razón medido/fábrica efectivamente crece de {f1(R['I1']['razon'], 2)} y {f1(R['I2']['razon'], 2)} a {f1(R['I3']['razon'], 2)} hacia 7 A. El capítulo 5
estima por cálculo cuánto ensancha el montaje: con {f1(gdd_ref, 0)} fs² por brazo (el cubo divisor aporta el {f1(pct_cubo, 0)} %, con una lente supuesta y los espejos sin dispersión), el pulso
llega al cristal más ancho en {ens(rs)} fs (sech²) y {ens(rg)} fs (gaussiana) a 5 / 6 / 7 A, y esa dispersión explica el {pct(rs)} % (sech²) y el {pct(rg)} % (gaussiana)
del ensanche medido. Es una contribución real pero parcial: ni siquiera con +300 fs² por espejo pasa del {mas_s7} % (sech²) o del {mas_g7} % (gaussiana) a 7 A. Para explicar todo lo medido con vidrio harían falta
{f1(inv['5 A']['GDD_necesario_fs2'], 0)}, {f1(inv['6 A']['GDD_necesario_fs2'], 0)} y {f1(inv['7 A']['GDD_necesario_fs2'], 0)} fs² a 5, 6 y 7 A (≈ {f1(inv['5 A']['equivale_a_mm_de_N-BK7'], 0)}, {f1(inv['6 A']['equivale_a_mm_de_N-BK7'], 0)} y
{f1(inv['7 A']['equivale_a_mm_de_N-BK7'], 0)} mm de N-BK7), y un montaje fijo tiene un solo GDD, no tres. La dispersión puede explicar parte del exceso, sobre todo a 7 A, pero no todo. La figura siguiente
es una ilustración con la fórmula gaussiana de la sección 1.3 (no es el cálculo del capítulo 5, que es numérico): muestra cómo crece el ancho de salida con el GDD y dónde caen los puntos medidos.""")
    D.fig(F.fig_gdd(R), "Ancho de salida contra ancho de entrada para varios valores de GDD (fórmula gaussiana) y los puntos medidos (τ<sub>0</sub>, ȳ); la recta τ<sub>sal</sub> = 2τ<sub>ent</sub> es la que daría un error de escala uniforme del eje.",
          "Los autores.")
    D.sec(3, "4.3.3", "Cambio real del láser y otras causas")
    D.p("""El tercer mecanismo es que el láser, nueve años después, entregue pulsos más largos: pérdida de ancho de banda (menos modos en fase),
chirp por dispersión interna no compensada o deterioro del absorbedor saturable. Sin medir el espectro no se puede separar de los
anteriores: un espectro igual al de fábrica (8,5 nm) con un pulso dos veces más largo señalaría chirp (en el láser o en el montaje); un
espectro más angosto señalaría pérdida de desempeño del láser. Otras causas de sesgo hacia anchos mayores son el desajuste de velocidad
de grupo en un cristal grueso y el ángulo de cruce de los haces (ensanchamiento geométrico); ambas son fijas y contribuirían a un exceso
sistemático. También conviene recordar que la discrepancia interna de la hoja de fábrica a 7 A (70 fs en la tabla 4,
54 fs en la tabla 5) introduce una incertidumbre del patrón de 16 fs en ese nivel, mayor que δ.""")
    D.sec(2, "4.4", "Lo que sí establece el experimento sobre la técnica")
    D.p(f"""Independientemente de la causa de la diferencia, el experimento caracteriza la técnica tal como está montada. La repetibilidad
dentro de una sesión es de 1 a 2 fs (CV ≈ 1 %) con un barrido de solo 22 lecturas y paso de 67 fs, gracias al ajuste de toda la traza; el
FWHM interpolado tiene una dispersión algo mayor (S de {f1(min(rS), 2)} a {f1(max(rS), 2)} fs) y un sesgo de +{f1(min(sesgo_f), 0)} % a +{f1(max(sesgo_f), 0)} % frente al ajuste. La forma
supuesta pesa más que el ruido: el ajuste gaussiano da entre un {f1(min(sesgo_g), 0)} % y un {f1(max(sesgo_g), 0)} % más que el sech², aunque la decisión es la misma con las dos formas (sección 3.4.3). Un control de calidad por traza (R²
del ajuste, lectura repetida en el pico) antes de darla por válida permite detectar a tiempo un error de lectura o de digitación, como el de
la traza R03 (sección 3.1). Y la diferencia de {f1(d_pil, 0)} fs entre sesiones a 5 A indica que la reproducibilidad entre
días es el componente dominante de la incertidumbre del método, no el ruido de lectura.""")
    D.sec(2, "4.5", "Limitaciones")
    D.add("<ul><li>El día quedó confundido con la corriente; las S por corriente subestiman la variabilidad del método.</li>"
          "<li>No se midió el espectro del láser, que es lo que separaría el chirp de un cambio real del láser; el eje de retardo tampoco se verificó con un desplazamiento conocido.</li>"
          "<li>Temperatura, humedad, hora de encendido del láser y potencia media no quedaron registradas.</li>"
          "<li>El barrido a 5 A cubrió 1,8 anchos de autocorrelación a la derecha del pico, por debajo del mínimo de 2 fijado en el protocolo; el ajuste con fondo libre reduce el efecto, pero el aviso quedó registrado.</li>"
          "<li>La hora de fin de la traza R09 de 6 A se anotó igual a la de inicio.</li>"
          "<li>Una lectura de la traza R03 de 6 A (130 µm) se digitó con un orden de magnitud de menos; se detectó por el R² de la traza y se corrigió el 4 de diciembre de 2026 (sección 3.1).</li>"
          "<li>El patrón a 7 A tiene una discrepancia interna de 16 fs en la hoja de fábrica.</li>"
          "<li>La estimación de dispersión del capítulo 5 es un cálculo, no una medición: supone el pulso de fábrica sin chirp y con la forma indicada, el GDD de los espejos no está publicado "
          "(entra como supuesto de 0 fs² con sensibilidad de ±300 fs² por reflexión), la lente es un supuesto por confirmar y las distancias en aire no se conocen.</li></ul>")

    # ============================================================== capítulo 5: dispersión (estimación por cálculo)
    import re as _re
    coma = lambda t: _re.sub(r"(\d)\.(\d)", r"\1,\2", t)
    mat = E["materiales_780nm"]
    bbo = E["bbo"]
    gdd_cubo, gdd_aire, gdd_bbo = E["GDD_cubo_un_paso_fs2"], E["GDD_aire_1m_fs2"], E["GDD_BBO_medio_fs2"]
    gdd_lente = ref["GDD_lente_fs2"]
    F5 = "Los autores, cálculo con la estimación de dispersión del 9 de diciembre de 2026 (anexo B)."
    D.sec(1, "5.", "Estimaciones adicionales: dispersión en el autocorrelador", cap=True)
    D.sec(2, "5.1", "Propósito y alcance")
    D.p("""Este capítulo es una <b>estimación por cálculo, no una medición</b>. Su propósito es explicar parte de la desviación del capítulo 3: el autocorrelador mide el
pulso en el cristal no lineal, no el que sale del láser, y entre la salida y el cristal el pulso atraviesa vidrio y aire que lo ensanchan (sección 1.3). Queremos saber cuánta dispersión de
retardo de grupo (GDD, en fs²) acumula el pulso en cada brazo del autocorrelador hasta que los dos haces se recombinan en el cristal, y qué ancho estaría midiendo realmente el montaje con esa dispersión.""",
        """Distinguimos tres tipos de información y los rotulamos así en todo el capítulo: <b>dato de catálogo</b> (lo que publica el fabricante, consultado el 9 de diciembre de 2026),
<b>cálculo</b> (lo que sale de las ecuaciones de Sellmeier y de la propagación numérica del pulso) y <b>supuesto</b> (lo que fijamos nosotros porque no hay dato, como el GDD de los espejos). Las cifras salen
del archivo de resultados de la estimación (anexo B) y se redondean solo al presentar.""")

    D.sec(2, "5.2", "Elementos del camino óptico")
    D.p("""El haz sale del láser, pasa por dos espejos de plata protegida (PF10-03-P01) antes del divisor, entra al cubo divisor 50:50 (BS014, de 25,4 mm de N-BK7) y se separa en dos brazos: uno con dos espejos
dieléctricos de banda ancha (BB1-E03) y otro con tres. Cada haz atraviesa el cubo una sola vez y los haces se recombinan fuera del cubo, en el cristal de BBO de EKSMA de 1 mm, tipo I, θ = 29°.
Una lente enfoca los haces en el cristal. La identificación de qué espejo es cuál (a partir de la descripción de catálogo) y la lente (LA1131-B) son <b>supuestos por confirmar</b>.""")
    D.tab("Elementos del camino óptico del autocorrelador y dato de dispersión disponible para cada uno",
          ["Elemento", "Referencia", "Qué es", "Dato de dispersión disponible"],
          [["Espejos de entrada (2)", "PF10-03-P01", "Plata protegida, sustrato de sílice fundida",
            "<b>Catálogo:</b> Thorlabs no publica GDD. <b>Supuesto:</b> 0 fs² por reflexión."],
           ["Espejos de los brazos (2 en un brazo, 3 en el otro)", "BB1-E03", "Dieléctrico de banda ancha, 750 a 1100 nm, sílice fundida",
            "<b>Catálogo:</b> Thorlabs no publica GDD y advierte “not suitable for ultrafast applications”. <b>Supuesto:</b> 0 fs² por reflexión, con sensibilidad de ±300 fs² por reflexión (780 nm está a 30 nm del borde de la banda)."],
           ["Divisor de haz", "BS014", "Cubo divisor 50:50 no polarizante, 700 a 1100 nm, de 25,4 mm (N-BK7)",
            f"<b>Catálogo:</b> no publica GDD (el material N-BK7 se leyó en la página de la familia hermana de 1100 a 1600 nm). <b>Cálculo:</b> {f1(gdd_cubo, 0)} fs² por paso; un solo paso por haz."],
           ["Lente de enfoque (supuesta)", "LA1131-B", "Plano-convexa de N-BK7, Ø 1 pulgada, f = 50 mm, antirreflejo 650 a 1050 nm",
            f"<b>Catálogo:</b> espesor central 5,3 mm (borde 2,0 mm); no publica GDD. <b>Cálculo:</b> {f1(gdd_lente, 0)} fs² (GVD del N-BK7 × espesor). <b>Supuesto:</b> la referencia de la lente."],
           ["Cristal no lineal", "BBO, EKSMA Optics, 6 × 6 × 1 mm", "SHG tipo I, θ = 29°, φ = 90°",
            f"<b>Cálculo:</b> GVD de {f1(mat['BBO ordinario']['GVD_fs2_mm'], 1)} fs²/mm; hasta la mitad del cristal (0,5 mm), {f1(gdd_bbo, 0)} fs²; desajuste de velocidades de grupo {f1(bbo['GVM_fs_mm'], 1)} fs/mm."],
           ["Aire y otros vidrios", "Sin identificar", "Aire entre elementos; filtros y ventanas",
            f"<b>Supuesto:</b> 1 m de aire por brazo ({f1(gdd_aire, 0)} fs²). Otros vidrios: desconocidos, no incluidos."]],
          "Thorlabs y EKSMA Optics (fichas consultadas el 9 de diciembre de 2026); cálculo de los autores.", first_left=True, izq=(1, 2, 3))
    D.p("""Como los espejos no tienen GDD publicado, entran al cálculo como escenarios, no como datos: 0 fs² por reflexión (caso de referencia) y ±300 fs² por reflexión para el BB1-E03 (sensibilidad).
La lente LA1131-B es la más gruesa de la serie de Ø 1" que se usa para enfocar en el cristal, de modo que su espesor central es una cota superior: en un autocorrelador no colineal los haces pasan fuera del centro,
donde hay menos vidrio. Se comparan además la LA1608-B (4,1 mm) y la LA1509-B (3,6 mm) en la sección 5.6.""")

    D.sec(2, "5.3", "Método")
    D.p("""Para cada material de longitud L, el GDD se obtiene de la dispersión de velocidad de grupo (GVD) a 780 nm, que sale de la ecuación de Sellmeier del material derivando numéricamente la fase
k(ω) = n(ω)ω/c respecto de ω. Usamos la ecuación del fabricante (SCHOTT AG, s. f.) para el N-BK7, la de Malitson (1965) para la sílice fundida, la de Eimerl et al. (1987) para el BBO y la de Edlén actualizada por Birch y Downs (1993) para el aire seco estándar (15 °C, 101 325 Pa):""")
    D.eq(r"k(\omega) = \frac{n(\omega)\,\omega}{c}, \qquad \mathrm{GVD} = \frac{d^{2}k}{d\omega^{2}}, \qquad \mathrm{GDD} = \mathrm{GVD}\cdot L, \qquad \mathrm{TOD} = \mathrm{TOD}_{\mathrm{esp}}\cdot L")
    ch = E["chequeo_800nm"]
    D.tab("Propiedades de los materiales a 780 nm (cálculo con las ecuaciones de Sellmeier)",
          ["Material", "n", "n<sub>g</sub>", "GVD (fs²/mm)", "TOD (fs³/mm)"],
          [[m, f1(v["n"], 5), f1(v["n_g"], 5), f1(v["GVD_fs2_mm"], 3), f1(v["TOD_fs3_mm"], 3)] for m, v in mat.items()], F5)
    D.p(f"""Las ecuaciones se comprobaron a 800 nm contra valores de tabla: N-BK7 {f1(ch['N-BK7_800nm'], 2)} fs²/mm, sílice fundida {f1(ch['Silice_800nm'], 2)} fs²/mm, BBO ordinario {f1(ch['BBO_o_800nm'], 2)} fs²/mm
y aire {f1(ch['Aire_800nm_fs2_m'], 1)} fs²/m.""",
        """El cálculo del ancho que mediría el autocorrelador es numérico y no usa la fórmula gaussiana de la sección 1.3. Parte de un pulso limitado por transformada con el ancho de la hoja de fábrica
(107, 76 y 54 fs a 5, 6 y 7 A para sech²; para la gaussiana se reinterpreta la misma traza de fábrica, como en la sección 3.4.2, lo que da 116,4, 82,7 y 58,7 fs), lo propaga por transformada de Fourier aplicando el GDD y el TOD acumulados (δω es la frecuencia angular medida desde la portadora),
calcula la autocorrelación de intensidad no colineal y ajusta la traza simulada con el modelo de la misma forma, como en el análisis de las trazas medidas. Se usa el GDD medio de los dos brazos y el TOD del cubo, y el cristal se cuenta hasta su mitad (0,5 mm):""")
    D.eq(r"E_{\mathrm{sal}}(\delta\omega) = E_{\mathrm{ent}}(\delta\omega)\,\exp\!\left[i\left(\frac{1}{2}\,\mathrm{GDD}\,\delta\omega^{2} + \frac{1}{6}\,\mathrm{TOD}\,\delta\omega^{3}\right)\right]")
    D.p(f"""Además se aplica el filtro del segundo armónico por el desajuste de velocidades de grupo (GVM) entre la fundamental ordinaria a 780 nm y el armónico extraordinario a 390 nm en el cristal de longitud L = 1 mm
(n<sub>g</sub> = {f1(bbo['n_g_780_o'], 5)} y {f1(bbo['n_g_390_e'], 5)}, GVM = {f1(bbo['GVM_fs_mm'], 1)} fs/mm). Para el ajuste de fase a 780 nm el ángulo es {f1(bbo['theta_ajuste_780_grados'], 2)}° frente al corte del cristal de {f1(bbo['theta_corte_grados'], 1)}°,
lo que pide un giro externo de unos {f1(bbo['giro_externo_necesario_grados'], 1)}° (cálculo):""")
    D.eq(r"\mathrm{GVM} = \frac{n_{g}(2\omega,\ e) - n_{g}(\omega,\ o)}{c}, \qquad H(\delta\omega) = \operatorname{sinc}\!\left(\frac{\mathrm{GVM}\,L\,\delta\omega}{2}\right)")

    D.sec(2, "5.4", "Presupuesto de GDD por brazo")
    D.p(f"""La tabla siguiente da las partes de cada brazo hasta el cristal, para el caso de referencia (lente LA1131-B supuesta y espejos sin dispersión) y para los dos casos de sensibilidad de los espejos
(+300 y −300 fs² por reflexión). Los GDD de los espejos son supuestos del escenario, no datos. En el caso de referencia el GDD es de {f1(gdd_ref, 0)} fs² por brazo y el cubo divisor aporta el {f1(pct_cubo, 0)} %:
es el elemento dominante; los espejos, el aire y el cristal suman del orden de decenas de fs² si los espejos se portan bien.""")
    casos3 = [ref, U[k_mas], U[k_menos]]
    claves_p = list(ref["partes_brazo_2_fs2"])
    assert all(list(c["partes_brazo_2_fs2"]) == claves_p for c in casos3)
    filas = [[coma(k)] + [f1(c["partes_brazo_2_fs2"][k], 0) for c in casos3] for k in claves_p]
    filas += [["GDD total, brazo de 2"] + [f1(c["GDD_brazo_2_fs2"], 0) for c in casos3],
              ["GDD total, brazo de 3"] + [f1(c["GDD_brazo_3_fs2"], 0) for c in casos3],
              ["GDD usado (media de los dos brazos)"] + [f1(c["GDD_usado_fs2"], 0) for c in casos3]]
    D.tab("Presupuesto de GDD del brazo de 2 espejos (fs²) con la lente LA1131-B supuesta, y totales por brazo",
          ["Parte", "Espejos sin dispersión (referencia)", "BB1-E03 +300 fs² por reflexión", "BB1-E03 −300 fs² por reflexión"],
          filas, F5, tot=(len(claves_p), len(claves_p) + 1, len(claves_p) + 2))
    D.p("""Los dos brazos acumulan prácticamente lo mismo: la única diferencia es un espejo BB1-E03 (2 frente a 3), es decir, el GDD de un espejo, desconocido. Si fuera grande (±300 fs²) la traza sería una correlación
cruzada de dos pulsos algo distintos, pero el efecto sobre el ancho es pequeño frente al del vidrio del cubo.""")

    D.sec(2, "5.5", "Cuánto se ensancha el pulso y qué reportaría el autocorrelador")
    D.p("""La tabla siguiente reúne, para el caso de referencia y por forma de pulso, el ancho de entrada (el de la hoja de fábrica; en la gaussiana, el reinterpretado), el ancho real del pulso en el cristal, el ensanche
(real menos entrada), el ancho que reportaría el autocorrelador (ajuste de la traza simulada con el modelo de la misma forma y con el filtro de GVM), el ancho medido, la razón medido/estimado y la fracción del ensanche medido
(medido menos entrada) que explica la dispersión. Anchos en fs.""")
    filas = []
    for forma, etq in (("sech2", "sech²"), ("gauss", "Gaussiana")):
        for n in NIV:
            r = ref["resultados"][forma][n]
            filas.append([etq, n, f1(r["tau_entrada_fs"], 1), f1(r["tau_real_en_cristal_fs"], 1), "+" + f1(r["ensanche_real_fs"], 1), f1(r["tau_ajustado_con_GVM_fs"], 1),
                          f1(r["tau_medido_fs"], 2), f1(r["razon_medido_sobre_estimado"], 2), f1(100 * r["fraccion_del_ensanche_explicada"], 1) + " %"])
    D.tab("Ancho del pulso en el cristal y ancho que reportaría el autocorrelador frente al medido (lente LA1131-B supuesta, espejos sin dispersión)",
          ["Forma", "Nivel", "τ de entrada", "τ real en el cristal", "Ensanche real", "τ que reportaría el ajuste (con GVM)", "τ medido", "Razón medido/estimado", "Fracción del ensanche medido explicada"],
          filas, F5, first_left=True, izq=(1,))
    assert all(abs(rg[n]["tau_ajustado_sin_GVM_fs"] - rg[n]["tau_ajustado_con_GVM_fs"]) < 0.2 for n in NIV)
    D.fig(F.fig_dispersion(E, CASO), "Ancho de entrada, ancho que reportaría el autocorrelador según la estimación de dispersión y ancho medido, por nivel y forma del pulso (lente LA1131-B supuesta, espejos sin dispersión).",
          "Los autores, cálculo con la estimación de dispersión del 9 de diciembre de 2026 y análisis de las trazas medidas.")
    D.p("""Con la gaussiana el filtro de GVM no cambia el ancho ajustado: el espectro del segundo armónico de dos gaussianas con el mismo chirp no depende del retardo, y las columnas con y sin GVM coinciden. Con sech² el filtro sube el ancho
ajustado unos pocos femtosegundos.""")

    D.sec(2, "5.6", "Sensibilidad y problema inverso")
    D.p(f"""La sensibilidad a los supuestos se resume en la tabla siguiente: los espejos con ±300 fs² por reflexión y las otras dos lentes de la serie (LA1608-B, GDD de la lente {f1(U[k_1608]['GDD_lente_fs2'], 0)} fs²; LA1509-B, {f1(U[k_1509]['GDD_lente_fs2'], 0)} fs²).
Cambiar la lente mueve poco el resultado, de modo que su elección no es crítica; los espejos sí lo mueven, pero la dispersión sigue sin explicar todo lo medido.""")
    etqs = [(CASO, "Referencia: LA1131-B (5,3 mm), espejos 0 fs²"), (k_mas, "LA1131-B, espejos +300 fs² por reflexión"), (k_menos, "LA1131-B, espejos −300 fs² por reflexión"),
            (k_1608, "LA1608-B (4,1 mm), espejos 0 fs²"), (k_1509, "LA1509-B (3,6 mm), espejos 0 fs²")]
    filas = []
    for k, etq in etqs:
        for forma, fe in (("sech2", "sech²"), ("gauss", "Gaussiana")):
            rr = U[k]["resultados"][forma]
            filas.append([etq, f1(U[k]["GDD_usado_fs2"], 0), fe] + [f1(rr[n]["tau_ajustado_con_GVM_fs"], 1) for n in NIV] + [f1(100 * rr[n]["fraccion_del_ensanche_explicada"], 1) for n in NIV])
    D.tab("Sensibilidad de la estimación: ancho que reportaría el autocorrelador (fs) y fracción del ensanche medido explicada (%) a 5 / 6 / 7 A",
          ["Caso", "GDD usado (fs²)", "Forma", "τ 5 A", "τ 6 A", "τ 7 A", "% 5 A", "% 6 A", "% 7 A"], filas, F5)
    D.p(f"""Aun con el supuesto pesimista de +300 fs² por espejo, la dispersión explicaría como máximo el {mas_s7} % (sech²) y el {mas_g7} % (gaussiana) del ensanche a 7 A, y el {mas_s5} % y el {mas_g5} % a 5 A. <b>Problema inverso</b>
(cálculo): el GDD que haría falta para que el ancho aparente coincida con el medido, con el pulso sech² limitado por transformada de fábrica, es el de la tabla siguiente, entre {f1(min(inv[n]['GDD_necesario_fs2'] / gdd_ref for n in NIV), 1)} y {f1(max(inv[n]['GDD_necesario_fs2'] / gdd_ref for n in NIV), 1)}
veces el total estimado de {f1(gdd_ref, 0)} fs².""")
    D.tab("Problema inverso: GDD necesario para reproducir el ancho medido con un pulso sech² limitado por transformada",
          ["Nivel", "GDD necesario (fs²)", "Equivale a (mm de N-BK7)"],
          [[n, f1(inv[n]["GDD_necesario_fs2"], 0), f1(inv[n]["equivale_a_mm_de_N-BK7"], 0)] for n in NIV], F5)

    D.sec(2, "5.7", "Lectura y limitaciones")
    D.p(f"""<b>Lectura.</b> La dispersión del montaje ensancha de verdad los pulsos (sech²: {ens(rs)} fs; gaussiana: {ens(rg)} fs a 5 / 6 / 7 A) y más cuanto más corto es el pulso. Explica el {pct(rs)} % del ensanche medido con sech² y el
{pct(rg)} % con gaussiana. Aun con el supuesto pesimista de +300 fs² por espejo no pasa del {mas_s7} % al {mas_g7} % a 7 A ni del {mas_g5} % al {mas_s5} % a 5 A. Ningún GDD único explica los tres niveles. Por tanto, la dispersión del autocorrelador es una
contribución real pero parcial, y el resto del ensanche queda para la otra explicación compatible con el patrón de la sección 4.3: el chirp o un cambio real del láser.""")
    D.p("""<b>Limitaciones.</b>""")
    D.add("<ul><li>El pulso de fábrica se supone sin chirp y limitado por transformada con el ancho de la hoja; si el láser lo entrega con chirp, el vidrio puede ensancharlo más o comprimirlo.</li>"
          "<li>El GDD de los espejos no está publicado: entra como supuesto de 0 fs² con sensibilidad de ±300 fs² por reflexión, y la identificación de cuál espejo es cuál queda por confirmar.</li>"
          "<li>La lente es un supuesto (LA1131-B) y las distancias en aire no se conocen; se usó 1 m por brazo. No se incluyen filtros ni ventanas.</li>"
          "<li>La forma del pulso es un supuesto (sech² o gaussiana), y la gaussiana se obtiene reinterpretando la misma traza de fábrica.</li>"
          "<li>Es un cálculo: no sustituye una medición de la dispersión del montaje ni del chirp del láser.</li></ul>")

    # ============================================================== conclusiones
    D.sec(1, "", "Conclusiones", cap=True)
    D.add(f"""<ol>
<li>En las tres corrientes de bombeo el ancho de pulso medido con el autocorrelador de intensidad difiere del valor de la hoja de pruebas de
fábrica: {f1(R['I1']['media'])} fs frente a 107 fs a 5 A, {f1(R['I2']['media'])} fs frente a 76 fs a 6 A y {f1(R['I3']['media'])} fs frente a 54 fs a 7 A. Se rechaza
H<sub>0</sub>: μ<sub>k</sub> = τ<sub>0,k</sub> con t<sub>0</sub> = {f1(R['I1']['t0'], 1)}, {f1(R['I2']['t0'], 1)} y {f1(R['I3']['t0'], 1)} (8 g.l.) y valores P menores que 10<sup>−6</sup>, y los
intervalos de confianza del 95 % de la diferencia (+{f1(R['I1']['IC'][0] - 107)} a +{f1(R['I1']['IC'][1] - 107)}, +{f1(R['I2']['IC'][0] - 76)} a +{f1(R['I2']['IC'][1] - 76)} y
+{f1(R['I3']['IC'][0] - 54)} a +{f1(R['I3']['IC'][1] - 54)} fs) quedan por fuera de la banda de ±10 fs: desviación en los tres niveles. Con el ajuste gaussiano de las mismas trazas los anchos son {f1(RG['I1']['media'])}, {f1(RG['I2']['media'])} y {f1(RG['I3']['media'])} fs y la decisión es la misma, tanto frente
a la hoja tal cual (t<sub>0</sub> = {f1(RG['I1']['t0'], 1)}, {f1(RG['I2']['t0'], 1)} y {f1(RG['I3']['t0'], 1)}) como frente a la hoja reinterpretada con la forma gaussiana, τ<sub>0,G</sub> = {f1(RGb['I1']['tau0'], 1)}, {f1(RGb['I2']['tau0'], 1)} y {f1(RGb['I3']['tau0'], 1)} fs
(t<sub>0</sub> = {f1(RGb['I1']['t0'], 1)}, {f1(RGb['I2']['t0'], 1)} y {f1(RGb['I3']['t0'], 1)}); todos con 8 g.l. y valores P menores que 10<sup>−6</sup>.</li>
<li>La conclusión es robusta: se mantiene con el estimador FWHM × 0,65 y con la prueba de Wilcoxon (para las dos formas y las dos referencias).</li>
<li>El diseño de comparación simple por nivel cumplió su propósito con holgura: el número de réplicas fijado con la curva OC (n = 9 para
δ = 10 fs con potencia 0,90) resultó en una precisión que detectaría diferencias de {f1(dd_lo, 1)} a {f1(dd_hi, 1)} fs en las tres corrientes; la diferencia observada es de {f1(dif_lo, 0)} a
{f1(dif_hi, 0)} fs.</li>
<li>La repetibilidad de la técnica dentro de una sesión es de 1 a 2 fs (CV ≈ 1 %); la reproducibilidad entre sesiones, estimada con el
piloto, es del orden de 15 fs y domina la incertidumbre del método.</li>
<li>La razón medido/fábrica es {f1(R['I1']['razon'], 2)}, {f1(R['I2']['razon'], 2)} y {f1(R['I3']['razon'], 2)}. No es constante: crece a medida que el pulso de fábrica es más
corto. Ese patrón apunta a un ensanchamiento que depende del pulso (dispersión del montaje o chirp del láser) y no a un error de escala del eje
de retardo, que multiplicaría los tres anchos por la misma constante. Los datos no permiten separar la dispersión y el chirp de un cambio real del láser.</li>
<li>La estimación por cálculo de la dispersión del montaje (capítulo 5; no es una medición) da {f1(gdd_ref, 0)} fs² por brazo, de los que el cubo divisor aporta el {f1(pct_cubo, 0)} %, y ensancha el pulso en {ens(rs)} fs
(sech²) y {ens(rg)} fs (gaussiana) a 5 / 6 / 7 A: más cuanto más corto es el pulso. Explica el {pct(rs)} % (sech²) y el {pct(rg)} % (gaussiana) del ensanche medido; aun con +300 fs² por espejo
no pasa del {mas_s7} % al {mas_g7} % a 7 A ni del {mas_g5} % al {mas_s5} % a 5 A, y ningún GDD único explica los tres niveles. La dispersión del autocorrelador es una contribución real pero parcial; el resto queda para el chirp o un
cambio real del láser.</li>
<li>El plan ejecutado (una corriente por día) confundió el día con la corriente. No altera la decisión, porque haría falta un efecto de
sesión de {f1(dif_lo, 0)} a {f1(dif_hi, 0)} fs, pero sí hace que las S por corriente subestimen la variabilidad del método y que no se pueda tratar el día como bloque.</li>
</ol>""")
    D.sec(1, "", "Recomendaciones", cap=True)
    D.add(f"""<ol>
<li>Medir el espectro del láser a las tres corrientes y calcular Δν·τ<sub>p</sub>: un espectro igual al de fábrica con pulso largo indica chirp;
uno más angosto, pérdida de desempeño del láser.</li>
<li>Verificar el eje de retardo como buena práctica del instrumento: desplazar el brazo móvil una distancia conocida y medir el corrimiento
del pico, o insertar una lámina de vidrio de espesor conocido en un brazo (Diels y Rudolph, 2006, fig. 9.6).</li>
<li>El inventario del vidrio del camino óptico ya se hizo como estimación (capítulo 5). Falta confirmar la referencia real de la lente y de cada espejo (grabado en el borde o el reverso), las
distancias en aire y el ángulo de incidencia, y pedir a Thorlabs la curva de GDD del recubrimiento E03; con eso se puede descontar el GDD del ancho medido o compensarlo con un par de prismas.</li>
<li>En una nueva medición, ejecutar el plan balanceado del protocolo (las tres corrientes cada día, orden sorteado) para que el día quede en el
error o como bloque, y registrar hora de encendido, temperatura y potencia media.</li>
<li>Añadir un control de calidad por traza antes de darla por válida: R² del ajuste ≥ 0,99, lectura repetida en el máximo y barrido de al menos
2 anchos de autocorrelación a cada lado del pico (a 5 A conviene empezar el barrido 20 µm antes).</li>
<li>Pedir a Calmar la aclaración de la discrepancia entre las tablas 4 y 5 de la hoja de pruebas a 7 A (70 frente a 54 fs).</li>
<li>Con el instrumento calibrado, el siguiente paso natural es un diseño factorial 2<sup>k</sup> sobre los factores fijados en este trabajo
(vidrio atravesado, potencia, espesor del cristal) para cuantificar cuánto cambia el ancho medido con cada uno.</li>
</ol>""")

    # ============================================================== bibliografía
    D.sec(1, "", "Bibliografía", cap=True)
    bib = [
        "ARMSTRONG, J. A. Measurement of picosecond laser pulse widths. En: Applied Physics Letters. Vol. 10, no. 1 (1967); p. 16-18.",
        "BIRCH, K. P. y DOWNS, M. J. An updated Edlén equation for the refractive index of air. En: Metrologia. Vol. 30, no. 3 (1993); p. 155-162.",
        "BOYD, Robert W. Nonlinear Optics. 4 ed. London: Academic Press, 2020.",
        "CALMAR LASER. Carmel X-780: 780 nm High Power Femtosecond Fiber Laser. Hoja de datos, Rev. E. Palo Alto: Calmar Laser, 2025. 4 p.",
        "CALMAR LASER. Hoja de pruebas de fábrica del láser Carmel CFL-05RFF, serie 881139, sección 4: Output Characterization. Palo Alto: Calmar Laser, s. f.",
        "CHUNG, Jung-Ho y WEINER, Andrew M. Ambiguity of ultrashort pulse shapes retrieved from the intensity autocorrelation and the power spectrum. En: IEEE Journal of Selected Topics in Quantum Electronics. Vol. 7, no. 4 (2001); p. 656-666.",
        "DIELS, Jean-Claude y RUDOLPH, Wolfgang. Ultrashort Laser Pulse Phenomena: Fundamentals, Techniques, and Applications on a Femtosecond Time Scale. 2 ed. Burlington: Academic Press, 2006. 652 p.",
        "DONNELLY, T. D. y GROSSMAN, Carl. Ultrafast phenomena: A laboratory experiment for undergraduates. En: American Journal of Physics. Vol. 66, no. 8 (1998); p. 677-685.",
        "EIMERL, D. et al. Optical, mechanical, and thermal properties of barium borate. En: Journal of Applied Physics. Vol. 62, no. 5 (1987); p. 1968-1983.",
        "EKSMA OPTICS. Ultrathin Nonlinear Crystals. [en línea]. Disponible en: eksmaoptics.com/out/media/EKSMA_Optics_Ultrathin_Nonlinear_Crystals.pdf [citado el 9 de diciembre de 2026].",
        "FRANKEN, P. A.; HILL, A. E.; PETERS, C. W. y WEINREICH, G. Generation of optical harmonics. En: Physical Review Letters. Vol. 7, no. 4 (1961); p. 118-119.",
        "GUTIÉRREZ PULIDO, Humberto y DE LA VARA SALAZAR, Román. Análisis y diseño de experimentos. 2 ed. México: McGraw-Hill, 2008. 545 p.",
        "HAUS, Hermann A. Theory of mode locking with a fast saturable absorber. En: Journal of Applied Physics. Vol. 46, no. 7 (1975); p. 3049-3058.",
        "HAUS, Hermann A. Mode-locking of lasers. En: IEEE Journal of Selected Topics in Quantum Electronics. Vol. 6, no. 6 (2000); p. 1173-1185.",
        "MALITSON, I. H. Interspecimen comparison of the refractive index of fused silica. En: Journal of the Optical Society of America. Vol. 55, no. 10 (1965); p. 1205-1209.",
        "MONMAYRANT, Antoine; WEBER, Sébastien y CHATEL, Béatrice. A newcomer's guide to ultrashort pulse shaping and characterization. En: Journal of Physics B: Atomic, Molecular and Optical Physics. Vol. 43, no. 10 (2010); art. 103001.",
        "MONTGOMERY, Douglas C. Diseño y análisis de experimentos. 2 ed. México: Limusa Wiley, 2004. 686 p.",
        "RATNER, Justin; STEINMEYER, Günter; WONG, Tsz Chun; BARTELS, Randy y TREBINO, Rick. Coherent artifact in modern pulse measurements. En: Optics Letters. Vol. 37, no. 14 (2012); p. 2874-2876.",
        "SALA, K.; KENNEY-WALLACE, G. y HALL, G. CW autocorrelation measurements of picosecond laser pulses. En: IEEE Journal of Quantum Electronics. Vol. 16, no. 9 (1980); p. 990-996.",
        "SCHOTT AG. Optical glass data sheet: N-BK7 517642.251. Mainz: SCHOTT AG, s. f.",
        "THORLABS. BB1-E03: espejo dieléctrico de banda ancha, 750-1100 nm. [en línea]. Disponible en: www.thorlabs.com/fused-silica-broadband-dielectric-mirrors?pn=BB1-E03 [citado el 9 de diciembre de 2026].",
        "THORLABS. BS014: cubo divisor de haz 50:50 no polarizante, 700-1100 nm. [en línea]. Disponible en: www.thorlabs.com/item/BS014 [citado el 9 de diciembre de 2026].",
        "THORLABS. LA1131-B (y familia LA1608-B, LA1509-B): lentes plano-convexas de N-BK7 con antirreflejo 650-1050 nm. [en línea]. Disponible en: www.thorlabs.com/n-bk7-plano-convex-lenses-ar-coating-650---1050-nm?pn=LA1131-B [citado el 9 de diciembre de 2026].",
        "THORLABS. PF10-03-P01: espejo de plata protegida. [en línea]. Disponible en: www.thorlabs.com/protected-silver-mirrors?pn=PF10-03-P01 [citado el 9 de diciembre de 2026].",
        "WEINER, A. Effect of group velocity mismatch on the measurement of ultrashort optical pulses via second harmonic generation. En: IEEE Journal of Quantum Electronics. Vol. 19, no. 8 (1983); p. 1276-1283.",
    ]
    D.add('<div class="bib">' + "".join(f"<p>{b}</p>" for b in bib) + "</div>")

    # ============================================================== anexos
    D.sec(1, "", "Anexos", cap=True)
    D.sec(2, "Anexo A.", "Datos crudos de las 27 trazas")
    D.p("""Posición del micrómetro (µm, fija) y potencia óptica de segundo armónico leída en el medidor (W) de cada traza, tal como se anotaron
en los libros de registro. El retardo es τ = 6,6713 fs × posición.""")
    for c in ("I1", "I2", "I3"):
        d = dias[c]
        head = ["Posición (µm)", "τ (fs)"] + [t["hoja"] for t in d["trazas"]]
        xs = d["trazas"][0]["x"]
        rows = []
        for i, x in enumerate(xs):
            rows.append([f1(x, 0), f1(x * CONV, 1)] + [f"{t['y'][i]:.3e}".replace(".", ",").replace("e-0", "e−").replace("e-", "e−") for t in d["trazas"]])
        D.tab(f"Datos crudos de las trazas a {CUR[c]} ({d['fecha']}); potencia en W", head, rows, "Libros de registro de la medición.", cls="anexo nw", first_left=False)
    D.sec(2, "Anexo B.", "Fórmulas y programa de análisis")
    D.p("""Retardo: τ = 2Δx/c = 6,6713 fs por µm. Fondo de la traza: promedio de las dos primeras y las dos últimas lecturas. Ancho a media altura:
cruces a 0,5 de la traza normalizada, interpolados linealmente. Autocorrelación de un pulso sech²: g(τ) = 3[u·coth u − 1]/sinh² u con
u = τ/t<sub>0</sub>, τ<sub>p</sub> = 1,7627 t<sub>0</sub>; gaussiana: g(τ) = exp(−4 ln 2 · τ²/Δτ<sub>AC</sub>²), τ<sub>p</sub> = 0,7071 Δτ<sub>AC</sub>. Modelo
ajustado: y = B + A·g(τ − τ<sub>c</sub>; τ<sub>p</sub>) con A, B, τ<sub>c</sub> y τ<sub>p</sub> libres (scipy.optimize.curve_fit; el error estándar de
τ<sub>p</sub> sale de la matriz de covarianza). Prueba t: t<sub>0</sub> = (ȳ − τ<sub>0</sub>)/(S/√n), valor P de dos colas con t<sub>n−1</sub>;
IC: ȳ ± t<sub>0,025; n−1</sub> S/√n. Potencia: P(|T′| > t<sub>0,025; n−1</sub>) con T′ ~ t no central, λ = d√n. σ conservadora del piloto:
S·√[(n − 1)/χ²<sub>0,20; n−1</sub>]. Normalidad: Shapiro-Wilk (scipy.stats.shapiro) y Anderson-Darling con el valor P aproximado de
D'Agostino y Stephens; independencia: Durbin-Watson d = Σ(e<sub>t</sub> − e<sub>t−1</sub>)²/Σe<sub>t</sub>².""")
    D.p("""Archivos: trabajo-practico/medicion/Medicion_{5,6,7}A_Autocorrelador.xlsx (libros usados en el laboratorio, generados por
scripts/trabajo-practico/build_medicion_xlsx.py); scripts/trabajo-practico/analiza_medicion.py (análisis, escribe
trabajo-practico/informe-final/analisis_medicion.json); figuras_informe.py y render_informe_final.py (este documento);
build_informe_final.sh (PDF). Piloto: trabajo-practico/piloto/. Estimación de dispersión (capítulo 5): scripts/trabajo-practico/estima_dispersion.py y
trabajo-practico/dispersion/estimacion_dispersion.json.""")
    D.sec(2, "Anexo C.", "Salida completa del análisis por corriente")
    for c in ("I1", "I2", "I3"):
        p = R[c]
        D.add(f"""<div class="mono">{NOM[c]} · {dias[c]['fecha']} · ajuste sech²
valores τp (fs): {", ".join(f"{v:.2f}" for v in p['valores'])}
n = {p['n']}   media = {p['media']:.3f}   S = {p['S']:.3f}   CV = {p['CV']:.2f} %   EE = {p['EE']:.3f}
τ0 = {p['tau0']:.0f}   ȳ − τ0 = {p['dif']:.3f}   ȳ/τ0 = {p['razon']:.4f}   d observado = {p['d_observado']:.1f}
t0 = {p['t0']:.3f}   g.l. = {p['gl']}   t crítico = {p['t_crit']:.4f}   P (dos colas) = {p['P']:.3e}
IC 95 % de μ = ({p['IC'][0]:.3f}, {p['IC'][1]:.3f})
Shapiro-Wilk W = {p['shapiro_W']:.4f}  P = {p['shapiro_P']:.4f}   Anderson-Darling A² = {p['AD_A2']:.4f} (ajustado {p['AD_A2_ajustado']:.4f})  P ≈ {p['AD_P']:.4f}
Durbin-Watson = {p['DW']:.3f}
potencia para δ = 10 fs (n = 9) = {p['potencia_delta10']:.4f}   δ detectable (potencia 0,90) = {p['delta_det']:.2f} fs
Wilcoxon frente a τ0: W = {wil[c].statistic:.0f}  P = {wil[c].pvalue:.4f}</div>""")

    # ---------------------------------------------------------------- ensamblar
    toc, lf, lt = toc_html(D)
    prelim = (f'<div class="prelim"><h1 class="first">Contenido</h1>{toc}</div>'
              f'<div class="prelim"><h1 class="first">Lista de figuras</h1>{lf}</div>'
              f'<div class="prelim"><h1 class="first">Lista de tablas</h1>{lt}</div>')
    cuerpo = D.html().replace(toc_ph, prelim)
    html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Informe final · Verificación del ancho de pulso</title>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/katex.min.css">
<script src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/katex.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/contrib/auto-render.min.js"></script>
<style>{CSS}</style></head><body>{cuerpo}
<script>document.addEventListener("DOMContentLoaded",function(){{renderMathInElement(document.body,{{delimiters:[{{left:"$$",right:"$$",display:true}},{{left:"$",right:"$",display:false}}],throwOnError:false}});}});</script>
</body></html>"""
    open(salida, "w", encoding="utf-8").write(html)
    # claves para la segunda pasada
    claves = {"secs": [f"{num} {tit}".strip() for _, num, tit in D.secs], "nfig": D.nf, "ntab": D.nt}
    json.dump(claves, open(salida + ".claves.json", "w"), ensure_ascii=False, indent=1)
    print("html:", salida, "figuras:", D.nf, "tablas:", D.nt, "secciones:", len(D.secs))


if __name__ == "__main__":
    a = sys.argv
    build(a[1], a[2], a[3], a[4], a[5] if len(a) > 5 else None)
