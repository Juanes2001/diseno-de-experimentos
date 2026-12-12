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
FECHA = "12 de diciembre de 2026"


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
    # Wilcoxon del gaussiano frente a la hoja de fábrica
    wilG = {c: stats.wilcoxon(np.array(RG[c]["valores"]) - RG[c]["tau0"]) for c in R}
    # tiempos
    dur_all = sum((d["duraciones_min"] for d in dias.values()), [])
    entre_all = sum((d["entre_inicios_min"] for d in dias.values()), [])
    # potencia alcanzada con S real
    pot = {c: potencia(9, 10 / R[c]["S"]) for c in R}
    # cifras que el texto cita en forma de rango: salen de los datos, no se teclean
    ee_lo, ee_hi = min(R[c]["EE"] for c in R), max(R[c]["EE"] for c in R)
    S_lo, S_hi = min(R[c]["S"] for c in R), max(R[c]["S"] for c in R)
    S_pil = pilc["I1"]["S"]
    pot_pil, pot_cons = potencia(9, 10 / S_pil), potencia(9, pil["d"])
    from scipy import optimize as _opt
    d90 = _opt.brentq(lambda d: potencia(9, d) - 0.90, 0.3, 4)
    tod_bk7 = E["materiales_780nm"]["N-BK7"]["TOD_fs3_mm"]
    tod_tot = tod_bk7 * (25.4 + 5.3) + E["materiales_780nm"]["BBO ordinario"]["TOD_fs3_mm"] * 0.5
    C_LUZ = 299792458.0
    dl_54 = 0.315 / 54e-15 * (780e-9) ** 2 / C_LUZ * 1e9          # nm que exige un sech² de 54 fs
    tau_85 = 0.315 / (C_LUZ * 8.5e-9 / (780e-9) ** 2) * 1e15      # fs: sech² más corto con 8,5 nm
    dif_lo, dif_hi = min(R[c]["dif"] for c in R), max(R[c]["dif"] for c in R)
    ic_lo = min(R[c]["IC"][0] - R[c]["tau0"] for c in R)
    dd_lo, dd_hi = min(R[c]["delta_det"] for c in R), max(R[c]["delta_det"] for c in R)
    sesgo_f = [100 * (RF[c]["media"] / R[c]["media"] - 1) for c in R]
    sesgo_g = [100 * (RG[c]["media"] / R[c]["media"] - 1) for c in R]
    t0_min = min(RF[c]["t0"] for c in R)
    t0_todos = [R[c]["t0"] for c in R] + [RG[c]["t0"] for c in R]
    razon_todas = [R[c]["razon"] for c in R] + [RG[c]["razon"] for c in R]
    # Wilcoxon: las nueve diferencias deben tener el mismo signo para afirmarlo en el texto
    for c in R:
        assert all(x > 0 for x in np.array(RG[c]["valores"]) - RG[c]["tau0"])
        assert all(x > 0 for x in np.array(R[c]["valores"]) - R[c]["tau0"])
    p_wil_max = max(max(w[c].pvalue for c in R) for w in (wil, wilG))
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
    veces_S = min(R[c]["dif"] / R[c]["S"] for c in R)
    r2m = {f: {c: float(np.mean([t[f]["r2"] for t in dias[c]["trazas"]])) for c in R} for f in ("fit_sech", "fit_gauss")}
    gvd_bk7, gdd_aire_m = E["materiales_780nm"]["N-BK7"]["GVD_fs2_mm"], E["GDD_aire_1m_fs2"]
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
(σ conservadora 7,13 fs, δ = 10 fs, α = 0,05; la potencia de 0,90 se alcanza con n = 8 y el plan tomó 9). Se midieron 27 trazas en tres sesiones (27, 28 y 29 de octubre de 2026).
Los anchos medidos fueron {f1(r1['media'])} ± {f1(r1['S'])} fs a 5 A, {f1(r2['media'])} ± {f1(r2['S'])} fs a 6 A y
{f1(r3['media'])} ± {f1(r3['S'])} fs a 7 A (media ± S). En las tres corrientes se rechaza H<sub>0</sub>: μ = τ<sub>0</sub> con valores P
menores que 10<sup>−6</sup>, y los intervalos de confianza del 95 % de la diferencia (+{f1(r1['IC'][0] - 107)} a +{f1(r1['IC'][1] - 107)},
+{f1(r2['IC'][0] - 76)} a +{f1(r2['IC'][1] - 76)} y +{f1(r3['IC'][0] - 54)} a +{f1(r3['IC'][1] - 54)} fs) quedan muy por fuera de la banda de
±10 fs: el ancho medido es {f1(r1['razon'], 2)}, {f1(r2['razon'], 2)} y {f1(r3['razon'], 2)} veces el valor de fábrica. El ajuste gaussiano de las mismas trazas da {f1(RG['I1']['media'])}, {f1(RG['I2']['media'])} y {f1(RG['I3']['media'])} fs y lleva a la misma
decisión (t<sub>0</sub> de {f1(min(t0_todos), 1)} a {f1(max(t0_todos), 1)} entre las dos formas).
La repetibilidad de la técnica es alta (error estándar de la media de {f1(ee_lo, 2)} a {f1(ee_hi, 2)} fs en las tres corrientes). La razón medido/fábrica no es constante: crece a medida que el pulso de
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
characteristic curve of the t test using a previous pilot run (conservative σ = 7.13 fs, δ = 10 fs, α = 0.05; a power of 0.90 is reached with n = 8 and the plan took 9). Twenty-seven
traces were measured in three sessions (October 27, 28 and 29, 2026). The measured widths were {r1['media']:.1f} ± {r1['S']:.1f} fs at 5 A,
{r2['media']:.1f} ± {r2['S']:.1f} fs at 6 A and {r3['media']:.1f} ± {r3['S']:.1f} fs at 7 A (mean ± S). At all three currents
H<sub>0</sub>: μ = τ<sub>0</sub> is rejected with P-values below 10<sup>−6</sup>, and the 95 % confidence intervals of the difference
(+{r1['IC'][0] - 107:.1f} to +{r1['IC'][1] - 107:.1f}, +{r2['IC'][0] - 76:.1f} to +{r2['IC'][1] - 76:.1f} and +{r3['IC'][0] - 54:.1f} to
+{r3['IC'][1] - 54:.1f} fs) lie far outside the ±10 fs band: the measured width is {r1['razon']:.2f}, {r2['razon']:.2f} and
{r3['razon']:.2f} times the factory value. The Gaussian fit of the same traces gives {RG['I1']['media']:.1f}, {RG['I2']['media']:.1f} and {RG['I3']['media']:.1f} fs and leads to the same
decision (t<sub>0</sub> from {min(t0_todos):.1f} to {max(t0_todos):.1f} across the two shapes). The repeatability of the technique is high (standard error of the mean of {ee_lo:.2f}–{ee_hi:.2f} fs at the three currents). The measured-to-factory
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
            ("Error estándar de la media", "S/√n: desviación estándar de la media de n réplicas; mide la precisión con que la media muestral estima la media verdadera."),
            ("GDD", "Dispersión de retardo de grupo (group delay dispersion), en fs²; ensancha un pulso al atravesar un material."),
            ("GVD", "Dispersión de velocidad de grupo (group velocity dispersion), en fs²/mm: el GDD que añade cada milímetro de un material."),
            ("Mode-locking", "Amarre de modos: régimen del láser en que muchos modos oscilan con fase fija y producen un tren de pulsos cortos."),
            ("Patrón τ<sub>0</sub>", "Valor de referencia de la comparación: ancho de pulso de la hoja de pruebas de fábrica a cada corriente."),
            ("Repetibilidad", "Dispersión de los resultados cuando se mide varias veces lo mismo en las mismas condiciones y en un intervalo corto; aquí, dentro de una sesión."),
            ("Réplica", "Traza completa, nueva e independiente, a corriente fijada de nuevo y barrido reiniciado desde el extremo."),
            ("Residuo", "Diferencia entre una observación y el valor que le asigna el modelo; aquí, cada ancho menos la media de su corriente."),
            ("SHG", "Generación de segundo armónico (second-harmonic generation): luz a 2ω producida en un cristal no lineal."),
            ("sech²", "Forma de pulso I(t) ∝ sech²(t/t<sub>0</sub>) propia de los láseres de modos amarrados por absorbedor saturable."),
            ("TOD", "Dispersión de tercer orden (third-order dispersion), en fs³: término cúbico de la fase espectral, el siguiente después del GDD; deforma el pulso de manera asimétrica."),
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
patrón de la diferencia orientan hacia el láser o hacia el montaje. La literatura presenta la autocorrelación como uno de los
métodos más usados para estimar la duración de un pulso, por su sencillez (Monmayrant, Weber y Chatel, 2010), y como un monitor del ancho de pulso sencillo, rápido y
preciso (Sala, Kenney-Wallace y Hall, 1980).""",
        """Desde el diseño de experimentos, el trabajo aplica de forma completa el diseño de comparación simple: definición de la unidad
experimental y de la réplica, elección del número de réplicas con la curva de operación característica a partir de un piloto, control de
las condiciones que no se estudian, verificación de supuestos y decisión con prueba de hipótesis e intervalo de confianza. Los factores
que pueden cambiar el ancho medido se fijan; estudiarlos con un diseño robusto queda como trabajo futuro sobre un instrumento ya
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
    D.p("""El informe cubre la medición definitiva de 27 trazas (9 por corriente) y su análisis. La temperatura y la humedad del laboratorio no se
registraron por no contar con la instrumentación necesaria. El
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
    D.p(f"""Tiempo y frecuencia son pares de Fourier: un pulso corto exige un espectro ancho. El producto tiempo-ancho de banda tiene un mínimo
que depende de la forma, Δν·τ<sub>p</sub> ≥ 0,315 para sech² y 0,441 para gaussiana (Diels y Rudolph, 2006, tabla 1.1; Sala, Kenney-Wallace
y Hall, 1980, tabla II). Un pulso que cumple la igualdad se llama limitado por transformada; uno con modulación de frecuencia (chirp) es
más largo que lo que permite su espectro. A 780 nm, un pulso sech² de 54 fs necesita al menos {f1(dl_54, 1)} nm de ancho espectral. La hoja de
pruebas del láser reporta 8,5 nm a 7 A (tabla 4), con los que un pulso sech² no puede ser más corto que unos {f1(tau_85, 0)} fs: los 70 fs de esa
misma tabla están cerca de ese límite, mientras que los 54 fs de la tabla 5 quedan por debajo de él.""")
    D.fig(img(f"{figdir}/fourier.png"), "Relación entre la duración del pulso y el ancho de su espectro (pares de Fourier).",
          "Los autores, simulación.")

    D.sec(2, "1.2", "Generación de los pulsos: láser de fibra con amarre de modos")
    D.p("""En un láser de cavidad de longitud L oscilan muchos modos longitudinales separados en frecuencia por c/(2nL). Si sus fases quedan
fijas (amarre de modos o <i>mode-locking</i>), la suma de los modos es un tren de pulsos con periodo igual al tiempo de ida y vuelta en la
cavidad, T = 2nL/c, y cuantos más modos participan, más corto es el pulso (Diels y Rudolph, 2006, cap. 5; Haus, 2000). El Carmel es un láser
de fibra dopada con erbio con amarre pasivo por absorbedor saturable y segundo armónico a 780 nm; a 50 MHz de tasa de repetición el
periodo del tren es de 20 ns, de modo que el detector promedia millones de pulsos en cada lectura.""")
    D.fig(img(f"{figdir}/modos.png"), "Suma de 15 modos con la misma fase (tren de pulsos) frente a la misma suma con fases al azar (ruido).",
          "Los autores, simulación con las ecuaciones 5.1 a 5.5 de Diels y Rudolph (2006).")
    D.p("""El ancho de pulso de este láser depende de la corriente de bombeo del amplificador. La hoja de pruebas de fábrica del equipo
(tabla 5, <i>Laser Output Characterization</i>) lo midió a seis corrientes con la misma técnica de este trabajo; los tres niveles
del experimento se tomaron de ella.""")
    D.tab("Hoja de pruebas de fábrica del láser (serie 881139), tabla 5: salida contra corriente de bombeo del amplificador",
          ["Corriente de bombeo (A)", "Potencia media (mW)", "Ancho de pulso (fs)", "En el experimento"],
          [["3", "44", "248", "—"], ["4", "114", "170", "—"], ["5", "218", "107", "I₁"], ["6", "378", "76", "I₂"],
           ["7", "579", "54", "I₃"], ["7,23", "607", "51", "fuera del rango del controlador (máx. 7,12 A)"]],
          "Calmar Laser, hoja de pruebas de fábrica del equipo, sección 4 (fotografiada el 24 oct 2026).", first_left=False)
    D.fig(F.fig_fabrica(), "Ancho de pulso y potencia media de fábrica contra la corriente de bombeo (tabla 5 de la hoja de pruebas).",
          "Los autores, con los datos de la hoja de pruebas de fábrica.")
    D.p("""Dos detalles de la hoja importan para la comparación. Primero, la nota al pie de las hojas de datos de Calmar (Calmar Laser, 2025) dice que el
ancho se obtiene de la traza de autocorrelación de segundo armónico suponiendo forma sech² y factor de deconvolución 0,65: para que la
comparación sea justa hay que usar exactamente ese procedimiento. Segundo, a 7 A la tabla 4 de la misma hoja (resultado de aceptación)
reporta 70 fs, mientras que la tabla 5 reporta 54 fs; se usa la tabla 5 porque mide las tres corrientes con el mismo método, y la
discrepancia se tiene en cuenta en la discusión. La hoja no declara tolerancia, incertidumbre ni estabilidad del ancho: el patrón es un
valor puntual sin varianza conocida.""")

    D.sec(2, "1.3", "Propagación: dispersión y ensanchamiento del pulso")
    D.sec(3, "1.3.1", "Ensanchamiento por dispersión")
    D.p("""Entre la salida del láser y el cristal del autocorrelador el pulso atraviesa un divisor de haz y una lente, además del aire, cuya
dispersión es despreciable frente a la del vidrio. Todo material con índice de refracción que depende de la longitud de onda introduce una fase espectral cuyo término
cuadrático, la dispersión de retardo de grupo (GDD, en fs²), ensancha el pulso y le imprime chirp aunque el espectro no cambie. Para un
pulso gaussiano limitado por transformada el ancho de salida es (Diels y Rudolph, 2006, ecs. 1.125 y 1.127, reescritas con el FWHM):""")
    D.eq(r"\tau_{\mathrm{sal}} = \tau_{\mathrm{ent}}\sqrt{1 + \left(\frac{4\ln 2\,\mathrm{GDD}}{\tau_{\mathrm{ent}}^2}\right)^2}")
    D.p("""La fórmula muestra que el ensanchamiento es tanto mayor cuanto más corto es el pulso de entrada: con GDD = 450 fs² (1 cm de vidrio
BK7 a 800 nm) un pulso de 100 fs pasa a 100,8 fs, pero uno de 30 fs pasa a 51 fs. Este comportamiento, más ensanchamiento para pulsos más
cortos, se usa en la discusión para interpretar la dependencia de la diferencia con la corriente.""")
    D.fig(img(f"{figdir}/gdd.png"), "Ancho de salida contra dispersión acumulada para varios anchos de entrada (pulso gaussiano sin chirp).",
          "Los autores, con las ecuaciones 1.125 y 1.127 de Diels y Rudolph (2006).")
    D.sec(3, "1.3.2", "Cómo se calcula el GDD de un montaje")
    D.p("""El GDD de un montaje es la suma de lo que aporta cada elemento que el pulso atraviesa o en el que se refleja. A grandes rasgos, el
cálculo tiene cuatro pasos:""")
    D.add("<ol><li>Hacer el inventario del camino óptico: qué vidrios atraviesa el pulso, con qué espesor L, y en cuántos espejos se refleja.</li>"
          "<li>Obtener el índice de refracción n(λ) de cada material con su ecuación de Sellmeier, una fórmula empírica que publica el fabricante del vidrio.</li>"
          "<li>Calcular la dispersión de velocidad de grupo (GVD, en fs²/mm) de cada material a la longitud de onda del láser. Es la segunda derivada del número de "
          "onda k(ω) = n(ω)ω/c respecto de la frecuencia angular ω, y dice cuánto GDD añade cada milímetro de material.</li>"
          "<li>Multiplicar cada GVD por el espesor atravesado y sumar. Los espejos no se atraviesan: cada reflexión aporta el GDD de su recubrimiento, que es un dato del fabricante.</li></ol>")
    D.eq(r"\mathrm{GVD} = \frac{d^{2}k}{d\omega^{2}} = \frac{\lambda^{3}}{2\pi c^{2}}\,\frac{d^{2}n}{d\lambda^{2}}, \qquad "
         r"\mathrm{GDD}_{\mathrm{total}} = \sum_i \mathrm{GVD}_i\,L_i + \sum_j \mathrm{GDD}_{\mathrm{espejo},\,j}")
    D.p(f"""Como referencia, a 780 nm el vidrio N-BK7 tiene una GVD de {f1(gvd_bk7, 1)} fs²/mm y el aire de unos {f1(gdd_aire_m, 0)} fs² por metro, unas dos mil veces menos: por
eso el vidrio domina el GDD y la dispersión del aire se desprecia. Con el GDD total, la ecuación de la sección 1.3.1 da el ancho de salida de un pulso
gaussiano; para otras formas el pulso se propaga numéricamente (Diels y Rudolph, 2006, cap. 1). El capítulo 5 aplica este procedimiento al autocorrelador del laboratorio.""")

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
La literatura describe cómo verificarla: insertando en un brazo una lámina de vidrio de espesor conocido (Diels y Rudolph, 2006, fig. 9.6) o
contando las franjas de la traza interferométrica, separadas un periodo óptico (Donnelly y Grossman, 1998). La sección 4.3.1 muestra que el
patrón de los datos no es el de un error de escala.""")
    D.fig(F.esquema_autocorrelador(), "Esquema del autocorrelador de intensidad usado: interferómetro con brazo de retardo sobre micrómetro, cristal de segundo armónico, filtro y detector.",
          "Los autores, a partir de Diels y Rudolph (2006, cap. 9) y del montaje del laboratorio.")
    D.sec(3, "1.4.3", "Generación de segundo armónico y señal registrada")
    D.p("""La polarización de un medio no lineal tiene un término proporcional al cuadrado del campo, P = ε<sub>0</sub>(χ<sup>(1)</sup>E +
χ<sup>(2)</sup>E² + …), que oscila al doble de la frecuencia óptica: es la generación de segundo armónico, observada por primera vez por Franken et al. (1961).
La intensidad generada en un cristal de longitud L es (Boyd, 2020, cap. 2)""")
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
relación pico a fondo es 3:1; con resolución de franjas (autocorrelación interferométrica) la relación es 8:1 (Diels y Rudolph, 2006, sec. 9.2). Esas relaciones sirven como
control de la alineación. Las trazas de este trabajo tienen fondo nulo (la señal en las alas es cero dentro del desplazamiento del
detector), como corresponde a una medición sin fondo.""")
    D.fig(img(f"{figdir}/trazas.png"), "Los tres tipos de traza de autocorrelación para un mismo pulso sech²: no colineal (sin fondo), colineal promediada (3:1) e interferométrica (8:1).",
          "Los autores, simulación según Diels y Rudolph (2006, secs. 9.2 y 9.3).")
    D.p("""El espesor del cristal es un compromiso: un cristal largo da más señal (∝ L²) pero acepta menos ancho de banda: el segundo armónico sale
filtrado y la traza medida resulta más ancha que la real (Diels y Rudolph, 2006, pág. 468). El desajuste de velocidad de grupo entre la fundamental y el
armónico también deforma la traza, y el ancho aparente puede quedar mayor o menor que el real según la forma del pulso (Weiner, 1983). Es una posible
fuente de sesgo sistemático que se declara en la discusión.""")
    D.fig(img(f"{figdir}/sinc.png"), "Curva de ajuste de fase sinc²(ΔkL/2) para dos espesores de cristal: el cristal delgado acepta más ancho de banda; el grueso da más señal.",
          "Los autores, simulación.")

    D.sec(2, "1.5", "De la traza al ancho del pulso: deconvolución")
    D.p("""El ancho a media altura de la traza, Δτ<sub>AC</sub>, es mayor que el del pulso por un factor que depende de la forma supuesta. Los
valores de Sala, Kenney-Wallace y Hall (1980, tabla II) son los de la tabla siguiente; Diels y Rudolph (2006, tabla 9.1) dan los mismos para las formas
gaussiana y sech². Para un pulso
sech² la autocorrelación de intensidad tiene forma cerrada:""")
    D.eq(r"A_{\mathrm{sech}}(\tau) = \frac{3\,[u\coth u - 1]}{\sinh^{2} u}, \qquad u = \frac{\tau}{t_0}, \qquad "
         r"\Delta\tau_{AC} = 1{,}543\,\tau_p \ \Rightarrow\ \tau_p = 0{,}648\,\Delta\tau_{AC}")
    D.p("""y para uno gaussiano la autocorrelación es otra gaussiana con Δτ<sub>AC</sub> = √2 τ<sub>p</sub>. Calmar usa el factor redondeado 0,65;
este trabajo usa el mismo. La misma traza da anchos que difieren un 9 % entre las dos formas, de modo que comparar con el fabricante exige
usar la forma que él usó. La ambigüedad es inherente a la técnica: pulsos distintos pueden tener la misma autocorrelación y el mismo
espectro (Chung y Weiner, 2001), y la conclusión es siempre sobre el ancho bajo la forma supuesta.""")
    D.tab("Factores de deconvolución y producto tiempo-ancho de banda según la forma del pulso",
          ["Forma del pulso", "τ<sub>p</sub>/Δτ<sub>AC</sub>", "Δν·τ<sub>p</sub> mínimo"],
          [["Cuadrada", "1", "0,886"], ["Gaussiana", "0,7071", "0,441"], ["sech²", "0,6482", "0,315"],
           ["Lorentziana", "0,5000", "0,221"]],
          "Sala, Kenney-Wallace y Hall (1980), tabla II.")
    D.fig(img(f"{figdir}/deconv.png"), "Una misma traza de 100 fs de ancho da 70,7 fs si se supone pulso gaussiano y 64,8 fs si se supone sech².",
          "Los autores, simulación.")
    D.p("""Con un barrido de paso grueso (aquí 10 µm = 66,7 fs, 4 o 5 lecturas dentro del ancho a media altura), leer Δτ<sub>AC</sub>
interpolando entre dos lecturas separadas 67 fs es poco preciso. Por eso los estimadores de τ<sub>p</sub> son los ajustes por mínimos
cuadrados de toda la traza al modelo""")
    D.eq(r"y(\tau) = B + A\,g(\tau - \tau_c;\,\tau_p), \qquad g = A_{\mathrm{sech}}\ \text{o}\ A_{\mathrm{gauss}}")
    D.p("""con amplitud A, fondo B, centro τ<sub>c</sub> y ancho τ<sub>p</sub> libres. El ajuste sech² es la forma de referencia para la decisión, porque es la que usa
el fabricante; el ajuste gaussiano se reporta completo al lado y se somete a la misma prueba. El centro libre hace que el resultado no dependa del cero del eje de retardo.""")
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
fuente y el GDD del montaje producen el mismo efecto). En este trabajo se fijan los que se pueden fijar. Los que no (fluctuaciones del
láser, ruido de lectura, y la temperatura y la humedad del laboratorio, que no se controlaron ni se registraron) quedan como error experimental,
que es lo que estiman las réplicas, o, si cambian de un día a otro, dentro del efecto del día (sección 2.6).""")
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
ejemplo, la razón ȳ<sub>k</sub>/τ<sub>0,k</sub>) queda como diagnóstico descriptivo. Los supuestos sobre el error ε<sub>kj</sub> se verifican con los
residuos del modelo, e<sub>kj</sub> = y<sub>kj</sub> − ȳ<sub>k</sub>: cada ancho menos la media de su corriente.""")
    D.sec(3, "1.7.3", "Número de réplicas: curva de operación característica")
    D.p("""La probabilidad β de no rechazar H<sub>0</sub> cuando la media verdadera difiere de μ<sub>0</sub> en δ depende de n, de α y de
d = δ/σ (Montgomery, 2004, sec. 2-4.2, donde las curvas se presentan para la comparación de dos medias). Las curvas OC grafican β contra d para cada n; el procedimiento es fijar la diferencia δ que importa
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
           ["Respuesta", "τ<sub>p</sub> (fs): ajuste sech² y ajuste gaussiano de toda la traza."],
           ["Condiciones fijas", "Forma y factor del fabricante; calentamiento del láser antes de medir; mismo programa de análisis; paso de 10 µm; barrido siempre en el mismo sentido; potencia del láser por debajo de la saturación del detector."],
           ["No controlado", "Temperatura y humedad del laboratorio (no se contó con la instrumentación para registrarlas)."],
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
    D.tab("Hipótesis por nivel", ["Nivel", "H<sub>0</sub>", "H<sub>A</sub>", "Regla de rechazo (n = 9)"],
          [[NOM["I1"], "μ₁ = 107 fs", "μ₁ ≠ 107 fs", f"|t₀| > {f1(tcrit, 3)}"], [NOM["I2"], "μ₂ = 76 fs", "μ₂ ≠ 76 fs", f"|t₀| > {f1(tcrit, 3)}"],
           [NOM["I3"], "μ₃ = 54 fs", "μ₃ ≠ 54 fs", f"|t₀| > {f1(tcrit, 3)}"]], first_left=False)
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
    D.tab("Número de réplicas por corriente según la forma del ajuste (piloto del 24 oct 2026)",
          ["Ajuste", "S mayor del piloto (fs)", "σ conservadora (fs)", "n (potencia ≥ 0,90)"],
          [[k.replace("fwhm_sech", "FWHM × 0,65 (sech²)").replace("fwhm_gauss", "FWHM × 0,7071 (gauss)").replace("fit_sech", "Ajuste sech²").replace("fit_gauss", "Ajuste gaussiano"),
            f1(P["resumen"][f"{k}|sin_R01"]["S_max"], 2), f1(P["resumen"][f"{k}|sin_R01"]["sigma"], 2),
            str(P["resumen"][f"{k}|sin_R01"]["n"])] for k in ("fit_sech", "fit_gauss")],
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
          "<li>Analizar con el programa fijo: fondo (promedio de las 2 lecturas de cada ala), normalización, cruces a media altura interpolados, Δτ<sub>AC</sub>, τ<sub>p</sub> = 0,65·Δτ<sub>AC</sub> y estado de la traza (Excel, como control durante la medición); ajuste sech² y gaussiano de toda la traza (Python).</li></ol>")
    D.sec(2, "2.6", "Plan previsto y plan ejecutado")
    D.p("""El protocolo preveía tres sesiones con las tres corrientes mezcladas en orden sorteado dentro de cada día (3 réplicas por corriente
y por día), de modo que el día quedara balanceado. Por disponibilidad del laboratorio el plan ejecutado fue distinto: cada corriente se
midió completa en un día, el 27, el 28 y el 29 de octubre de 2026, con las 9 réplicas seguidas. Con ese plan el día queda confundido con la
corriente: la S de cada corriente mide solo la repetibilidad dentro de la sesión, y cualquier diferencia entre sesiones (calentamiento,
temperatura, alineación) se suma a la diferencia frente al patrón. La figura siguiente contrasta los dos planes y la tabla resume las
sesiones.""")
    D.fig(F.esquema_diseno(dias), "Plan balanceado del protocolo frente al plan ejecutado (una corriente por día).", "Los autores.")
    D.tab("Sesiones de medición ejecutadas",
          ["Nivel", "Fecha", "Trazas válidas", "Inicio de la primera traza"],
          [[NOM[c], d["fecha"], f"{d['n_validas']} de 9", d["primera"]] for c, d in dias.items()],
          first_left=False)
    D.sec(2, "2.7", "Análisis estadístico")
    D.p("""Por corriente: diagrama de puntos con τ<sub>0</sub> marcado; supuestos de la prueba t, verificados sobre los residuos (cada ancho menos la
media de su corriente): normalidad con la gráfica de probabilidad normal, la prueba de Shapiro-Wilk y el estadístico de Anderson-Darling, e independencia con
la gráfica de los residuos contra el orden de medición y el estadístico de Durbin-Watson; si la normalidad queda en duda, la prueba no paramétrica de Wilcoxon
de rangos con signo como respaldo; prueba t de una muestra con n, ȳ, S, error estándar, t<sub>0</sub>, grados de libertad, valor P e IC del 95 %; decisión
frente a la banda de ±10 fs; potencia alcanzada con la S observada y diferencia mínima detectable. El mismo cálculo se aplica al ajuste gaussiano, frente a
los mismos valores de la hoja de fábrica (sección 3.4.2). Los cálculos se hicieron en Python (numpy, scipy).""")

    # ============================================================== resultados
    D.sec(1, "3.", "Resultados", cap=True)
    D.sec(2, "3.1", "Trazas medidas")
    D.p(f"""Se obtuvieron las 27 trazas previstas, 9 por corriente, todas con 22 lecturas y todas marcadas como válidas en el Registro; no hubo
reposiciones. Las figuras siguientes muestran cada traza con su ajuste sech² (línea continua) y gaussiano (discontinua). El ajuste sech²
describe las 27 trazas con R² ≥ {f1(r2_min, 3)}. Al revisar el libro de 6 A se encontró que la lectura en 130 µm de la traza R03 se había digitado
con un orden de magnitud de menos (2,66 × 10<sup>−6</sup> W en lugar de 2,66 × 10<sup>−5</sup> W); se corrigió en el libro el 4 de diciembre de 2026 y todo
el análisis se rehízo con el dato corregido. La señal de alarma fue el R² de esa traza (0,892 antes de corregir, {f1(r2_r03, 3)} después).""")
    for c in ("I1", "I2", "I3"):
        D.fig(F.fig_trazas(dias, c), f"Las nueve trazas a {CUR[c]} ({dias[c]['fecha']}) con los ajustes sech² (línea continua) y gaussiano (discontinua). Potencia en W, como la da el medidor.",
              "Los autores.")
    filas = []
    for c in ("I1", "I2", "I3"):
        for t in dias[c]["trazas"]:
            filas.append([f"{t['hoja']} ({CUR[c]})", f1(t["fit_sech"]["tau_p"]), f1(t["fit_sech"]["r2"], 4),
                          f1(t["fit_gauss"]["tau_p"]), f1(t["fit_gauss"]["r2"], 4)])
    D.tab("Resultado por traza: ancho de pulso con el ajuste sech² y con el ajuste gaussiano",
          ["Traza", "τ<sub>p</sub> ajuste sech² (fs)", "R² (sech²)", "τ<sub>p</sub> ajuste gauss (fs)", "R² (gauss)"],
          filas, cls="nw")
    D.sec(2, "3.2", "Resumen por corriente")
    t_desc = D.tab("Estadísticos descriptivos de τ<sub>p</sub> por corriente (ajuste sech²) y comparación con la hoja de fábrica",
          ["Nivel", "n", "Media ȳ (fs)", "S (fs)", "Error estándar (fs)", "τ<sub>0</sub> (fs)", "ȳ − τ<sub>0</sub> (fs)", "ȳ/τ<sub>0</sub>"],
          [[NOM[c], str(R[c]["n"]), f1(R[c]["media"], 2), f1(R[c]["S"], 2), f1(R[c]["EE"], 2),
            f1(R[c]["tau0"], 0), f1(R[c]["dif"]), f1(R[c]["razon"], 2)] for c in R], first_left=False, cls="nw")
    D.fig(F.fig_puntos(R), "Diagrama de puntos de τ<sub>p</sub> por corriente (ajuste sech²), con la media, su IC del 95 % y el valor de fábrica τ<sub>0</sub>.",
          "Los autores.")
    D.p(f"""Dos cosas se ven de inmediato. La dispersión entre réplicas es muy pequeña en las tres corrientes (S de {f1(R['I1']['S'], 2)}, {f1(R['I2']['S'], 2)} y {f1(R['I3']['S'], 2)} fs,
con un error estándar de la media, S/√n, de {f1(R['I1']['EE'], 2)}, {f1(R['I2']['EE'], 2)} y {f1(R['I3']['EE'], 2)} fs). Y las medias quedan muy lejos de los valores de fábrica:
{f1(R['I1']['razon'], 2)} veces a 5 A, {f1(R['I2']['razon'], 2)} veces a 6 A y {f1(R['I3']['razon'], 2)} veces a 7 A, con la razón creciendo hacia la corriente alta
(el pulso más corto).""")
    t_desc_g = D.tab("Estadísticos descriptivos de τ<sub>p</sub> por corriente (ajuste gaussiano) y comparación con la hoja de fábrica",
          ["Nivel", "n", "Media ȳ (fs)", "S (fs)", "Error estándar (fs)", "τ<sub>0</sub> (fs)", "ȳ − τ<sub>0</sub> (fs)", "ȳ/τ<sub>0</sub>"],
          [[NOM[c], str(RG[c]["n"]), f1(RG[c]["media"], 2), f1(RG[c]["S"], 2), f1(RG[c]["EE"], 2),
            f1(RG[c]["tau0"], 0), f1(RG[c]["dif"]), f1(RG[c]["razon"], 2)] for c in RG], first_left=False, cls="nw")
    D.p(f"""Con las mismas trazas, el ajuste gaussiano da entre +{f1(min(sesgo_g), 0)} % y +{f1(max(sesgo_g), 0)} % más que el sech²
(algo más que el 9 % que da el cociente de los factores de deconvolución, 0,7071/0,6482, porque cada forma se ajusta a toda la traza, alas incluidas,
y no solo a su ancho a media altura), mientras que la dispersión entre réplicas es del mismo orden (S de {f1(RG['I1']['S'], 2)}, {f1(RG['I2']['S'], 2)} y {f1(RG['I3']['S'], 2)} fs; error estándar de {f1(RG['I1']['EE'], 2)}, {f1(RG['I2']['EE'], 2)} y {f1(RG['I3']['EE'], 2)} fs). La razón frente a la hoja de fábrica
(ȳ/τ<sub>0</sub>) es {f1(RG['I1']['razon'], 2)}, {f1(RG['I2']['razon'], 2)} y {f1(RG['I3']['razon'], 2)}.""")
    D.sec(2, "3.3", "Verificación de los supuestos")
    D.p("""Los supuestos de la prueba t se refieren al error del modelo de la sección 1.7.2, y por eso se verifican sobre los residuos:
e<sub>kj</sub> = y<sub>kj</sub> − ȳ<sub>k</sub>, cada ancho menos la media de su corriente. Para cada supuesto se presenta una prueba gráfica y una analítica.
Como cada corriente tiene su propia prueba t y su propia S<sub>k</sub>, los residuos se examinan por corriente.""")
    D.sec(3, "3.3.1", "Independencia")
    D.p(f"""Las réplicas se tomaron una tras otra, en el orden de los libros. La gráfica de los residuos contra el orden de medición no muestra tendencia
ni rachas dentro de ninguna sesión: los residuos se reparten a los dos lados de cero sin un patrón. El estadístico de Durbin-Watson de los residuos es
{f1(R['I1']['DW'], 2)}, {f1(R['I2']['DW'], 2)} y {f1(R['I3']['DW'], 2)} a 5, 6 y 7 A, valores cercanos a 2, que no indican
autocorrelación de primer orden. Como el orden de las corrientes no se sorteó (una por día), la independencia entre niveles descansa en el
supuesto de que no hubo deriva entre sesiones; dentro de cada sesión la hora no muestra efecto.""")
    D.fig(F.fig_orden(dias, R), "Residuos contra el orden de medición dentro de cada sesión (ajuste sech²; la línea discontinua marca el cero).", "Los autores.")
    D.sec(3, "3.3.2", "Normalidad")
    D.p(f"""La gráfica de probabilidad normal de los residuos y la tabla resumen las pruebas por corriente. A 6 A y a 7 A los residuos siguen la recta y no hay
evidencia contra la normalidad (Shapiro-Wilk P = {f1(R['I2']['shapiro_P'], 3)} y {f1(R['I3']['shapiro_P'], 3)}). A 5 A la prueba da P = {f1(R['I1']['shapiro_P'], 3)}, menor que 0,05:
dos de los nueve residuos valen cerca de +3 fs (las réplicas de 216 fs) y los otros siete quedan entre −1,8 y +0,4 fs, lo que con n = 9 basta para apartar la prueba.
La normalidad de los residuos es entonces dudosa a 5 A y se cumple a 6 y 7 A.""")
    D.fig(F.fig_normal(R), "Gráficas de probabilidad normal de los residuos por corriente (ajuste sech²).", "Los autores.")
    D.tab("Pruebas de normalidad e independencia de los residuos por corriente (ajuste sech²)",
          ["Nivel", "Shapiro-Wilk W", "Valor P", "Anderson-Darling A²", "Valor P aprox.", "Durbin-Watson", "Conclusión"],
          [[NOM["I1"], f1(R["I1"]["shapiro_W"], 3), f1(R["I1"]["shapiro_P"], 3), f1(R["I1"]["AD_A2"], 3), f1(R["I1"]["AD_P"], 3), f1(R["I1"]["DW"], 2), "Normalidad dudosa (P < 0,05); respaldo con Wilcoxon"],
           [NOM["I2"], f1(R["I2"]["shapiro_W"], 3), f1(R["I2"]["shapiro_P"], 3), f1(R["I2"]["AD_A2"], 3), f1(R["I2"]["AD_P"], 3), f1(R["I2"]["DW"], 2), "Se cumplen"],
           [NOM["I3"], f1(R["I3"]["shapiro_W"], 3), f1(R["I3"]["shapiro_P"], 3), f1(R["I3"]["AD_A2"], 3), f1(R["I3"]["AD_P"], 3), f1(R["I3"]["DW"], 2), "Se cumplen"]],
          first_left=False)
    assert [c for c in R if RG[c]["shapiro_P"] < 0.05] == ["I1"] and [c for c in R if R[c]["shapiro_P"] < 0.05] == ["I1"]
    D.tab("Pruebas de normalidad e independencia de los residuos por corriente (ajuste gaussiano)",
          ["Nivel", "Shapiro-Wilk W", "Valor P", "Anderson-Darling A²", "Valor P aprox.", "Durbin-Watson", "Conclusión"],
          [[NOM[c], f1(RG[c]["shapiro_W"], 3), f1(RG[c]["shapiro_P"], 3), f1(RG[c]["AD_A2"], 3), f1(RG[c]["AD_P"], 3), f1(RG[c]["DW"], 2),
            "Normalidad dudosa (P < 0,05); respaldo con Wilcoxon" if RG[c]["shapiro_P"] < 0.05 else "Se cumplen"] for c in R],
          first_left=False)
    D.p(f"""Con el ajuste gaussiano el resultado es el mismo: Shapiro-Wilk da P = {f1(RG['I1']['shapiro_P'], 3)}, {f1(RG['I2']['shapiro_P'], 3)} y {f1(RG['I3']['shapiro_P'], 3)} a 5, 6 y 7 A
(normalidad dudosa a 5 A, sin objeción a 6 y 7 A), y los estadísticos de Durbin-Watson ({f1(RG['I1']['DW'], 2)}, {f1(RG['I2']['DW'], 2)} y {f1(RG['I3']['DW'], 2)}) tampoco indican autocorrelación de primer orden.""",
        f"""Como a 5 A la normalidad es dudosa, la prueba t se respalda con la prueba de Wilcoxon de rangos con signo, que no supone normalidad. En las tres corrientes y con las
dos formas, las nueve diferencias frente a τ<sub>0</sub> son positivas: el estadístico es W = 0 y el valor P es {f1(p_wil_max, 4)}, el menor posible con n = 9. La prueba de Wilcoxon
rechaza H<sub>0</sub> en los tres niveles, igual que la prueba t de la sección siguiente; la duda sobre la normalidad a 5 A no cambia la decisión.""")
    D.sec(2, "3.4", "Prueba t de una muestra por corriente")
    D.p("""La prueba de la sección 2.3 se aplica a cada una de las dos formas de ajuste. El sech² es la forma de referencia para la decisión, porque es la
que usa el fabricante (factor 0,65); el gaussiano se reporta completo al lado, con la misma prueba y los mismos valores de referencia (sección 3.4.2).""")
    D.sec(3, "3.4.1", "Ajuste sech²")
    D.p("""Salida de la prueba, calculada en Python con la función <i>ttest_1samp</i> de scipy.stats, para el ajuste sech². En las tres corrientes
|t<sub>0</sub>| supera por mucho el valor crítico y el valor P es menor que 10<sup>−6</sup>: se rechaza H<sub>0</sub>. El IC del 95 % de la
diferencia μ − τ<sub>0</sub> queda completamente por fuera de la banda de ±10 fs en las tres: la decisión es “desviación” en los tres niveles.""")
    for c in ("I1", "I2", "I3"):
        p = R[c]
        D.add(f"""<div class="mono">Prueba t de una muestra (scipy.stats.ttest_1samp) · τp (sech²) · {CUR[c]} · {dias[c]['fecha']}
H0: μ = {p['tau0']:.0f} fs    HA: μ ≠ {p['tau0']:.0f} fs    α = 0,05
n = {p['n']}    media = {p['media']:.2f}    S = {p['S']:.2f}    error estándar = {p['EE']:.3f}
t0 = {p['t0']:.2f}    g.l. = {p['gl']}    t crítico = {p['t_crit']:.3f}    valor P = {p['P']:.1e}
IC 95 % de μ: ({p['IC'][0]:.2f}, {p['IC'][1]:.2f}) fs    IC 95 % de μ − τ0: ({p['IC'][0] - p['tau0']:.2f}, {p['IC'][1] - p['tau0']:.2f}) fs</div>""")
    D.tab(f"Prueba t de una muestra por corriente (ajuste sech², α = 0,05, dos colas, 8 g.l., t crítico {f1(tcrit, 3)}) y decisión frente a la banda de ±10 fs",
          ["Nivel", "H<sub>0</sub>", "ȳ (fs)", "S (fs)", "t<sub>0</sub>", "Valor P", "IC 95 % de μ − τ<sub>0</sub> (fs)", "Decisión"],
          [[NOM[c], f"μ = {R[c]['tau0']:.0f}", f1(R[c]["media"], 2), f1(R[c]["S"], 2), f1(R[c]["t0"], 2), "< 0,0001",
            f"+{f1(R[c]['IC'][0] - R[c]['tau0'])} a +{f1(R[c]['IC'][1] - R[c]['tau0'])}", "Desviación"] for c in R], first_left=False, cls="nw")
    D.sec(3, "3.4.2", "Ajuste gaussiano")
    D.p("""Con el ajuste gaussiano se aplica la misma prueba (α = 0,05, dos colas, 8 g.l.) frente a los mismos valores de la hoja de fábrica,
τ<sub>0</sub> = 107, 76 y 54 fs. Los datos del fabricante son el patrón fijo de la comparación; lo que cambia es la forma con la que se leen las trazas medidas.""")
    for c in ("I1", "I2", "I3"):
        p = RG[c]
        D.add(f"""<div class="mono">Prueba t de una muestra (scipy.stats.ttest_1samp) · τp (gaussiano) · {CUR[c]} · {dias[c]['fecha']}
H0: μ = {p['tau0']:.0f} fs    HA: μ ≠ {p['tau0']:.0f} fs    α = 0,05
n = {p['n']}    media = {p['media']:.2f}    S = {p['S']:.2f}    error estándar = {p['EE']:.3f}
t0 = {p['t0']:.2f}    g.l. = {p['gl']}    t crítico = {p['t_crit']:.3f}    valor P = {p['P']:.1e}
IC 95 % de μ: ({p['IC'][0]:.2f}, {p['IC'][1]:.2f}) fs    IC 95 % de μ − τ0: ({p['IC'][0] - p['tau0']:.2f}, {p['IC'][1] - p['tau0']:.2f}) fs</div>""")
    filas = []
    for c in R:
        lo, hi = RG[c]["IC"][0] - RG[c]["tau0"], RG[c]["IC"][1] - RG[c]["tau0"]
        assert RG[c]["P"] < 1e-4 and decide(lo, hi) == "Desviación"
        filas.append([NOM[c], f"μ = {RG[c]['tau0']:.0f}", f1(RG[c]["media"], 2), f1(RG[c]["S"], 2), f1(RG[c]["t0"], 2), pv(RG[c]["P"]),
                      f"{signo(lo)} a {signo(hi)}", decide(lo, hi)])
    D.tab(f"Prueba t de una muestra por corriente (ajuste gaussiano, α = 0,05, dos colas, 8 g.l., t crítico {f1(tcrit, 3)}) y decisión frente a la banda de ±10 fs",
          ["Nivel", "H<sub>0</sub>", "ȳ (fs)", "S (fs)", "t<sub>0</sub>", "Valor P", "IC 95 % de μ − τ<sub>0</sub> (fs)", "Decisión"],
          filas, first_left=False, cls="nw")
    D.sec(3, "3.4.3", "Comparación de las dos formas")
    D.tab("Comparación del ajuste sech² y del ajuste gaussiano frente a la hoja de fábrica",
          ["Nivel", "ȳ sech² (fs)", "ȳ gauss. (fs)", "ȳ − τ<sub>0</sub> sech² (fs)", "ȳ − τ<sub>0</sub> gauss. (fs)", "R² medio sech²", "R² medio gauss."],
          [[NOM[c], f1(R[c]["media"], 2), f1(RG[c]["media"], 2), f1(R[c]["dif"]), f1(RG[c]["dif"]),
            f1(r2m["fit_sech"][c], 4), f1(r2m["fit_gauss"][c], 4)] for c in R], first_left=False)
    assert all(R[c]["dif"] < RG[c]["dif"] for c in R)
    assert r2m["fit_sech"]["I1"] > r2m["fit_gauss"]["I1"] and r2m["fit_sech"]["I2"] > r2m["fit_gauss"]["I2"] and r2m["fit_sech"]["I3"] < r2m["fit_gauss"]["I3"]
    D.p(f"""La decisión es la misma con las dos formas: desviación en los tres niveles. El estadístico t<sub>0</sub> va de {f1(min(t0_todos), 1)} a {f1(max(t0_todos), 1)}
entre las seis comparaciones (sech²: {f1(min(R[c]['t0'] for c in R), 1)} a {f1(max(R[c]['t0'] for c in R), 1)}; gaussiano: {f1(min(RG[c]['t0'] for c in R), 1)} a {f1(max(RG[c]['t0'] for c in R), 1)}),
siempre muy por encima del valor crítico de {f1(tcrit, 3)}, y la razón entre lo medido y la hoja de fábrica va de
{f1(min(razon_todas), 2)} a {f1(max(razon_todas), 2)}. La forma cambia la media, pero no la conclusión.""",
        f"""De las dos formas, la sech² es la que queda más cerca de la hoja de fábrica: sus diferencias ({f1(R['I1']['dif'])}, {f1(R['I2']['dif'])} y {f1(R['I3']['dif'])} fs) son menores que las del
ajuste gaussiano ({f1(RG['I1']['dif'])}, {f1(RG['I2']['dif'])} y {f1(RG['I3']['dif'])} fs) en las tres corrientes. Por calidad de ajuste las dos describen las trazas casi igual de bien:
el R² medio es algo mayor con sech² a 5 y 6 A y con la gaussiana a 7 A, de modo que las trazas por sí solas no permiten preferir una forma.""")
    D.sec(2, "3.5", "Potencia alcanzada y diferencia mínima detectable")
    D.p(f"""La potencia es la probabilidad de que la prueba rechace H<sub>0</sub> cuando la media verdadera difiere del patrón en δ; depende de n, de α y de
d = δ/σ (sección 1.7.3). Con δ = 10 fs y la desviación estándar medida en el piloto (S = {f1(S_pil, 2)} fs), d = {f1(10 / S_pil, 2)} y con n = 9 la potencia es {f1(pot_pil, 4)}:
prácticamente 100 %. Con la σ conservadora que se usó para fijar n ({f1(pil['sigma'], 2)} fs, sección 2.4) es {f1(pot_cons, 3)}, y con la S observada en la medición definitiva
({f1(R['I1']['S'], 2)}, {f1(R['I2']['S'], 2)} y {f1(R['I3']['S'], 2)} fs) es {f1(pot['I1'], 3)} en las tres corrientes. La razón es que la diferencia que importa detectar es varias veces la
desviación estándar (d entre {f1(10 / pil['sigma'], 1)} y {f1(10 / S_lo, 1)}) y hay nueve réplicas. Una potencia de prácticamente 100 % significa que, si el ancho verdadero difiriera del de
fábrica en 10 fs, la prueba lo detectaría casi con certeza: el riesgo β de dar por conforme un nivel con esa diferencia es despreciable.""",
        f"""Para que la potencia fuera de solo 0,90 las condiciones tendrían que ser más exigentes. Con n = 9 y α = 0,05, la potencia vale 0,90 cuando
d = δ/S = {f1(d90, 2)}. Con δ = 10 fs eso ocurriría si la desviación estándar fuera de {f1(10 / d90, 1)} fs, unas cuatro veces la observada. Con la S observada ocurre cuando la
diferencia verdadera es de solo δ = {f1(d90, 2)} × S: esa es la diferencia mínima detectable, la menor diferencia verdadera que la prueba detectaría con probabilidad 0,90.
No es una diferencia observada; sale de la curva de potencia y depende solo de n, de α y de S. La tabla siguiente la da para las dos formas.""")
    assert all(abs(R[c]["delta_det"] - d90 * R[c]["S"]) < 0.02 and abs(RG[c]["delta_det"] - d90 * RG[c]["S"]) < 0.02 for c in R)
    assert all(pot[c] > 0.9995 for c in R)
    D.tab("Diferencia mínima detectable con potencia 0,90 (n = 9, α = 0,05, dos colas)",
          ["Nivel", "S sech² (fs)", "δ detectable sech² (fs)", "S gauss. (fs)", "δ detectable gauss. (fs)", "Diferencia observada sech² (fs)"],
          [[NOM[c], f1(R[c]["S"], 2), f1(R[c]["delta_det"], 1), f1(RG[c]["S"], 2), f1(RG[c]["delta_det"], 1), f1(R[c]["dif"], 1)] for c in R], first_left=False)
    D.p(f"""El experimento habría detectado diferencias de {f1(dd_lo, 1)} a {f1(dd_hi, 1)} fs con el ajuste sech² y de {f1(dd_g_lo, 1)} a {f1(dd_g_hi, 1)} fs con el gaussiano; las diferencias
observadas ({f1(R['I1']['dif'])}, {f1(R['I2']['dif'])} y {f1(R['I3']['dif'])} fs con sech²) están muy por encima de ese umbral y de la banda de ±10 fs. La figura muestra la curva de
potencia con la S de cada corriente y con la σ del protocolo.""")
    D.fig(F.fig_oc(R), "Potencia de la prueba t de una muestra contra la diferencia verdadera, con n = 9 y la S observada en cada corriente.", "Los autores.")

    # ============================================================== discusión
    D.sec(1, "4.", "Discusión", cap=True)
    D.sec(2, "4.1", "Qué responde la prueba y qué no")
    D.p(f"""Desde el diseño de comparación simple, el resultado es inequívoco en su propio terreno: en los tres niveles la media del ancho
medido es distinta del valor de fábrica, con t<sub>0</sub> entre {f1(min(R[c]['t0'] for c in R), 0)} y {f1(max(R[c]['t0'] for c in R), 0)} frente a un valor crítico de
{f1(tcrit, 2)}, y los intervalos de confianza de la diferencia empiezan en +{f1(ic_lo)} fs, {veces_banda} veces por encima de la banda de
±10 fs que se fijó como diferencia que importa. La precisión lograda es tal que la prueba habría detectado diferencias de {f1(dd_lo, 1)} a {f1(dd_hi, 1)} fs; la
diferencia real es de {f1(dif_lo, 0)} a {f1(dif_hi, 0)} fs. Ningún supuesto en duda cambia esa lectura: la prueba de Wilcoxon (sección 3.3.2) y el ajuste gaussiano (sección 3.4.2) llevan a la misma decisión.""",
        """Lo que la prueba no dice es por qué. La hipótesis H<sub>0</sub>: μ<sub>k</sub> = τ<sub>0,k</sub> compara lo que mide el autocorrelador con lo
que midió el fabricante; rechazarla significa que el sistema láser más montaje más procedimiento no reproduce el valor de fábrica, no
que el láser haya cambiado. La discusión siguiente ordena las explicaciones compatibles con los datos.""")
    D.sec(2, "4.2", "La confusión del día con la corriente")
    D.p(f"""El plan ejecutado midió cada corriente en un día distinto. En términos del modelo, la observación es y<sub>kj</sub> = μ<sub>k</sub> +
β<sub>día(k)</sub> + ε<sub>kj</sub>, y como cada k va con un solo día, μ<sub>k</sub> y β<sub>día(k)</sub> entran sumados: están confundidos. Dos
consecuencias concretas. Primera, la S<sub>k</sub> de cada corriente ({f1(R['I1']['S'], 2)}, {f1(R['I2']['S'], 2)} y {f1(R['I3']['S'], 2)} fs) es la repetibilidad
dentro de una sesión: no contiene lo que cambie de un día a otro, y el error estándar que usa la prueba puede ser por eso optimista. Segunda, la
diferencia ȳ<sub>k</sub> − τ<sub>0,k</sub> incluye el efecto del día. El día podría ser un factor significativo, por ejemplo por cambios en la alimentación eléctrica
del láser o en el clima del laboratorio (temperatura y humedad), y con este plan su efecto no se puede estimar ni separar del de la corriente. Si en el plan
balanceado del protocolo cada corriente hubiera tenido réplicas en los tres días, esa variación habría entrado en S<sub>k</sub> y el día se habría podido analizar como bloque.""",
        f"""Lo que la confusión impide es decir qué parte de cada diferencia corresponde al día. La decisión de la sección 3.4 se mantiene como resultado de la
comparación tal como se ejecutó: en los tres niveles, medidos en tres días distintos, la diferencia frente a la hoja de fábrica tiene el mismo signo y un tamaño
parecido ({f1(dif_lo, 0)} a {f1(dif_hi, 0)} fs). Separar el efecto del día exige repetir la medición con el plan balanceado.""")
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
directamente de la geometría del brazo (sección 1.4.2), descartamos el error de escala como causa principal de la diferencia. Una salvedad: el argumento usa el patrón de la
tabla 5 de la hoja de fábrica (54 fs a 7 A); con los 70 fs de la tabla 4 de la misma hoja la razón a 7 A sería {f1(R['I3']['media'] / 70, 2)} y el patrón sería
menos claro, una razón para aclarar esa discrepancia con Calmar.""")
    D.tab("Prueba del error de escala: resultado si todos los anchos se dividieran entre 2",
          ["Nivel", "τ<sub>0</sub> (fs)", "ȳ/2 (fs)", "Valor P", "IC 95 % de μ − τ<sub>0</sub> (fs)", "Decisión"],
          [[NOM[c], f1(R[c]["tau0"], 0), f1(fac1[c]["media"]), pv(fac1[c]["P"]),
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
    D.p(f"""El tercer mecanismo es que el láser, nueve años después, entregue pulsos más largos: pérdida de ancho de banda (menos modos en fase),
chirp por dispersión interna no compensada o deterioro del absorbedor saturable. El espectro del láser es lo que permite separarlo de los
anteriores: un espectro igual al de fábrica (8,5 nm) con un pulso dos veces más largo señalaría chirp (en el láser o en el montaje); un
espectro más angosto señalaría pérdida de desempeño del láser. Otras causas de sesgo hacia anchos mayores son el ancho de banda limitado
de un cristal grueso y el ángulo de cruce de los haces (ensanchamiento geométrico); ambas son fijas y contribuirían a un exceso
sistemático. También conviene recordar que la discrepancia interna de la hoja de fábrica a 7 A (70 fs en la tabla 4,
54 fs en la tabla 5) introduce una incertidumbre del patrón de 16 fs en ese nivel, mayor que δ. Si los 8,5 nm de la tabla 4 son el ancho a media altura del
espectro, un pulso sech² no baja de unos {f1(tau_85, 0)} fs (sección 1.1): ese espectro es compatible con los 70 fs de la tabla 4 y no con los 54 fs de la tabla 5.""")
    D.sec(2, "4.4", "Lo que sí establece el experimento sobre la técnica")
    D.p(f"""Independientemente de la causa de la diferencia, el experimento caracteriza la técnica tal como está montada. La repetibilidad
dentro de una sesión es de unos 2 fs (S de {f1(S_lo, 2)} a {f1(S_hi, 2)} fs; error estándar de la media de {f1(ee_lo, 2)} a {f1(ee_hi, 2)} fs) con un barrido de solo
22 lecturas y paso de 67 fs, gracias al ajuste de toda la traza. La forma
supuesta pesa más que el ruido: el ajuste gaussiano da entre un {f1(min(sesgo_g), 0)} % y un {f1(max(sesgo_g), 0)} % más que el sech², aunque la decisión es la misma con las dos formas (sección 3.4.3). Un control de calidad por traza (R²
del ajuste, lectura repetida en el pico) antes de darla por válida permite detectar a tiempo un error de lectura o de digitación, como el de
la traza R03 (sección 3.1).""")
    D.sec(2, "4.5", "Limitaciones")
    D.add("<ul><li>El día quedó confundido con la corriente: su efecto no se puede estimar, y las S por corriente miden solo la repetibilidad dentro de una sesión.</li>"
          "<li>La temperatura y la humedad del laboratorio no quedaron registradas por no contar con la instrumentación necesaria.</li>"
          "<li>El patrón a 7 A tiene una discrepancia interna de 16 fs en la hoja de fábrica.</li>"
          "<li>La estimación de dispersión del capítulo 5 es un cálculo, no una medición: supone el pulso de fábrica sin chirp y con la forma indicada, el GDD de los espejos no está publicado "
          "(entra como supuesto de 0 fs² con sensibilidad de ±300 fs² por reflexión), la referencia de la lente no se conoce, por lo que se supuso una (LA1131-B), y la dispersión en aire se puede considerar despreciable.</li></ul>")

    # ============================================================== capítulo 5: dispersión (estimación por cálculo)
    import re as _re
    coma = lambda t: _re.sub(r"(\d)\.(\d)", r"\1,\2", t)
    mat = E["materiales_780nm"]
    gdd_cubo, gdd_aire, gdd_bbo = E["GDD_cubo_un_paso_fs2"], E["GDD_aire_1m_fs2"], E["GDD_BBO_medio_fs2"]
    assert f1(gdd_aire, 0) == f1(gdd_aire_m, 0)
    gdd_lente = ref["GDD_lente_fs2"]
    F5 = "Los autores, cálculo de la estimación de dispersión (anexo B)."
    D.sec(1, "5.", "Estimaciones adicionales: dispersión en el autocorrelador", cap=True)
    D.sec(2, "5.1", "Propósito y alcance")
    D.p("""Este capítulo es una <b>estimación por cálculo, no una medición</b>. Su propósito es explicar parte de la desviación del capítulo 3: el autocorrelador mide el
pulso en el cristal no lineal, no el que sale del láser, y entre la salida y el cristal el pulso atraviesa vidrio que lo ensancha (sección 1.3). Queremos saber cuánto GDD
acumula el pulso hasta el cristal y qué ancho mediría el autocorrelador con esa dispersión.""",
        """Distinguimos tres tipos de información: <b>dato de catálogo</b> (lo que publica el fabricante, consultado el 9 de diciembre de 2026),
<b>cálculo</b> (lo que sale de aplicar el procedimiento de la sección 1.3.2) y <b>supuesto</b> (lo que fijamos nosotros porque no hay dato, como el GDD de los espejos).""")

    D.sec(2, "5.2", "Elementos del camino óptico")
    D.p("""El haz sale del láser, se refleja en dos espejos de plata protegida, entra al cubo divisor 50:50 (25,4 mm de vidrio N-BK7) y se separa en dos brazos: uno con dos espejos
dieléctricos y otro con tres. Cada haz atraviesa el cubo una sola vez, y una lente enfoca los dos haces en el cristal de BBO de 1 mm, donde se recombinan.
La referencia de la lente (LA1131-B) y la identificación de cada espejo son <b>supuestos por confirmar</b>.""")
    D.tab("Elementos del camino óptico del autocorrelador y dato de dispersión disponible para cada uno",
          ["Elemento", "Referencia", "Dato de dispersión"],
          [["Espejos de entrada (2), plata protegida", "PF10-03-P01", "El catálogo no publica GDD. <b>Supuesto:</b> 0 fs² por reflexión."],
           ["Espejos de los brazos (2 en un brazo, 3 en el otro), dieléctricos de 750 a 1100 nm", "BB1-E03",
            "El catálogo no publica GDD y advierte que no son adecuados para aplicaciones ultrarrápidas. <b>Supuesto:</b> 0 fs² por reflexión, con sensibilidad de ±300 fs²."],
           ["Cubo divisor 50:50, 25,4 mm de N-BK7", "BS014", f"<b>Cálculo:</b> {f1(gdd_cubo, 0)} fs² (un paso por haz)."],
           ["Lente de enfoque (supuesta), N-BK7, f = 50 mm", "LA1131-B", f"<b>Catálogo:</b> espesor central de 5,3 mm. <b>Cálculo:</b> {f1(gdd_lente, 0)} fs²."],
           ["Cristal no lineal BBO de 1 mm", "EKSMA Optics", f"<b>Cálculo:</b> {f1(gdd_bbo, 0)} fs² hasta la mitad del cristal."],
           ["Aire entre los elementos", "—", f"No se cuenta: unos {f1(gdd_aire, 0)} fs² por metro, despreciable frente al vidrio."]],
          "Thorlabs y EKSMA Optics (fichas consultadas el 9 de diciembre de 2026); cálculo de los autores.", first_left=True, izq=(1, 2))
    D.p("""Como los espejos no tienen GDD publicado, entran al cálculo como escenarios: 0 fs² por reflexión (caso de referencia) y ±300 fs² por reflexión para el BB1-E03 (sensibilidad).
El espesor central de la lente es una cota superior, porque los haces pasan fuera del centro, donde hay menos vidrio.""")

    D.sec(2, "5.3", "Método")
    D.p("""El GDD de cada vidrio se calcula como en la sección 1.3.2: la GVD del material a 780 nm por el espesor atravesado. Usamos la ecuación de Sellmeier del fabricante (SCHOTT AG, s. f.) para el N-BK7 y la de
Eimerl et al. (1987) para el BBO. Para el aire, la ecuación de Edlén actualizada por Birch y Downs (1993) da la GVD de la tabla, tan pequeña que no se cuenta.""")
    D.tab("GVD de los materiales a 780 nm (cálculo con las ecuaciones de Sellmeier)",
          ["Material", "Índice de refracción n", "GVD (fs²/mm)", "TOD (fs³/mm)"],
          [[m, f1(mat[m]["n"], 5), f1(mat[m]["GVD_fs2_mm"], 3), f1(mat[m]["TOD_fs3_mm"], 3)] for m in ("N-BK7", "BBO ordinario", "Aire")], F5)
    D.p(f"""La tabla incluye la dispersión de tercer orden (TOD, en fs³ por milímetro), el término que sigue al GDD en la fase espectral. Mientras el GDD ensancha el
pulso de forma simétrica, el TOD lo deforma de manera asimétrica y le añade pequeños pulsos satélite a un lado. Su importancia crece muy rápido al acortarse el pulso
(su efecto va como TOD/τ<sub>p</sub>³, frente a GDD/τ<sub>p</sub>² para el GDD), y es decisivo en pulsos de pocas decenas de femtosegundos o menos. El cálculo lo incluye,
pero para los pulsos de este trabajo (54 fs o más) y el vidrio del montaje (unos {f1(round(tod_tot, -1), 0)} fs³ acumulados) su efecto es pequeño frente al del GDD.""")
    D.p("""Con el GDD total, el ancho que reportaría el autocorrelador se obtiene por cálculo numérico: se parte de un pulso sin chirp con el ancho de la hoja de fábrica
(107, 76 y 54 fs, el mismo valor para las dos formas), se le aplica el GDD, se simula la traza de autocorrelación y se ajusta con el mismo modelo que las trazas medidas.""")

    D.sec(2, "5.4", "Presupuesto de GDD por brazo")
    D.p(f"""La tabla siguiente suma las partes de un brazo hasta el cristal, para el caso de referencia (espejos sin dispersión) y para los dos casos de sensibilidad de los espejos.
En el caso de referencia el GDD es de {f1(gdd_ref, 0)} fs² y el cubo divisor aporta el {f1(pct_cubo, 0)} %: es el elemento dominante. Los dos brazos acumulan prácticamente lo mismo,
porque solo se diferencian en un espejo.""")
    casos3 = [ref, U[k_mas], U[k_menos]]
    claves_p = list(ref["partes_brazo_2_fs2"])
    assert all(list(c["partes_brazo_2_fs2"]) == claves_p for c in casos3) and not any("aire" in k for k in claves_p)
    filas = [[coma(k)] + [f1(c["partes_brazo_2_fs2"][k], 0) for c in casos3] for k in claves_p]
    filas += [["GDD usado (media de los dos brazos)"] + [f1(c["GDD_usado_fs2"], 0) for c in casos3]]
    D.tab("Presupuesto de GDD del brazo de 2 espejos (fs²) con la lente LA1131-B supuesta",
          ["Parte", "Espejos sin dispersión (referencia)", "Espejos con +300 fs² por reflexión", "Espejos con −300 fs² por reflexión"],
          filas, F5, tot=(len(claves_p),))

    D.sec(2, "5.5", "Cuánto se ensancha el pulso y qué reportaría el autocorrelador")
    D.p("""La tabla siguiente compara, para el caso de referencia, el ancho de la hoja de fábrica, el ancho que reportaría el autocorrelador con la dispersión estimada y el ancho medido.
La última columna dice qué parte de la diferencia entre lo medido y la hoja de fábrica explica la dispersión.""")
    filas = []
    for forma, etq in (("sech2", "sech²"), ("gauss", "Gaussiana")):
        for n in NIV:
            r = ref["resultados"][forma][n]
            assert abs(r["tau_entrada_fs"] - {"5 A": 107, "6 A": 76, "7 A": 54}[n]) < 1e-9
            filas.append([etq, n, f1(r["tau_entrada_fs"], 0), f1(r["tau_ajustado_con_GVM_fs"], 1), f1(r["tau_medido_fs"], 1), f1(100 * r["fraccion_del_ensanche_explicada"], 0) + " %"])
    D.tab("Ancho que reportaría el autocorrelador con la dispersión estimada frente al ancho medido (caso de referencia)",
          ["Forma", "Nivel", "Hoja de fábrica (fs)", "Estimado con dispersión (fs)", "Medido (fs)", "Parte de la diferencia explicada"],
          filas, F5, first_left=True, izq=(1,))
    D.fig(F.fig_dispersion(E, CASO), "Ancho de la hoja de fábrica, ancho que reportaría el autocorrelador según la estimación de dispersión y ancho medido, por nivel y forma del pulso (caso de referencia).",
          "Los autores, cálculo con la estimación de dispersión y análisis de las trazas medidas.")
    D.p(f"""La dispersión sí ensancha el pulso, y más cuanto más corto es: explica el {pct(rs)} % de la diferencia con sech² y el {pct(rg)} % con gaussiana a 5 / 6 / 7 A. Pero en ningún nivel
alcanza a explicar lo medido.""")

    D.sec(2, "5.6", "Sensibilidad a los supuestos")
    D.p("""La tabla siguiente repite el cálculo cambiando los dos supuestos: el GDD de los espejos (±300 fs² por reflexión) y la lente (otras dos de la misma serie, más delgadas).
Cambiar la lente mueve poco el resultado; los espejos sí lo mueven, pero la dispersión sigue sin explicar todo lo medido.""")
    etqs = [(CASO, "Referencia: lente LA1131-B, espejos 0 fs²"), (k_mas, "Espejos +300 fs² por reflexión"), (k_menos, "Espejos −300 fs² por reflexión"),
            (k_1608, "Lente LA1608-B (4,1 mm)"), (k_1509, "Lente LA1509-B (3,6 mm)")]
    filas = []
    for k, etq in etqs:
        filas.append([etq, f1(U[k]["GDD_usado_fs2"], 0)] + [" / ".join(f1(100 * U[k]["resultados"][forma][n]["fraccion_del_ensanche_explicada"], 0) for n in NIV) for forma in ("sech2", "gauss")])
    D.tab("Sensibilidad de la estimación: parte de la diferencia explicada (%) a 5 / 6 / 7 A",
          ["Caso", "GDD (fs²)", "sech² (%)", "Gaussiana (%)"], filas, F5)
    D.p(f"""Aun con el supuesto pesimista de +300 fs² por espejo, la dispersión explicaría como máximo el {mas_s7} % (sech²) y el {mas_g7} % (gaussiana) de la diferencia a 7 A. Visto al revés: para
que la dispersión sola explicara el ancho medido haría falta el GDD de la tabla siguiente, entre {f1(min(inv[n]['GDD_necesario_fs2'] / gdd_ref for n in NIV), 1)} y {f1(max(inv[n]['GDD_necesario_fs2'] / gdd_ref for n in NIV), 1)}
veces el estimado de {f1(gdd_ref, 0)} fs², y además un valor distinto en cada corriente, cuando un montaje fijo tiene uno solo.""")
    D.tab("GDD que haría falta para que la dispersión sola explicara el ancho medido (pulso sech²)",
          ["Nivel", "GDD necesario (fs²)", "Equivale a (mm de N-BK7)"],
          [[n, f1(inv[n]["GDD_necesario_fs2"], 0), f1(inv[n]["equivale_a_mm_de_N-BK7"], 0)] for n in NIV], F5)

    D.sec(2, "5.7", "Lectura y limitaciones")
    D.p(f"""<b>Lectura.</b> La dispersión del montaje es una contribución real pero parcial: explica el {pct(rs)} % de la diferencia con sech² y el {pct(rg)} % con gaussiana, y ningún GDD único explica los tres niveles.
El resto queda para la otra explicación compatible con el patrón de la sección 4.3: el chirp o un cambio real del láser.""")
    D.p("""<b>Limitaciones.</b>""")
    D.add("<ul><li>El pulso de fábrica se supone sin chirp; si el láser lo entrega con chirp, el vidrio puede ensancharlo más o comprimirlo.</li>"
          "<li>El GDD de los espejos no está publicado: entra como supuesto de 0 fs² con sensibilidad de ±300 fs² por reflexión.</li>"
          "<li>La lente es un supuesto (LA1131-B). No se incluyen filtros ni ventanas, y la dispersión del aire se desprecia.</li>"
          "<li>La forma del pulso es un supuesto (sech² o gaussiana).</li>"
          "<li>Es un cálculo: no sustituye una medición de la dispersión del montaje ni del chirp del láser.</li></ul>")

    # ============================================================== conclusiones
    D.sec(1, "", "Conclusiones", cap=True)
    D.add(f"""<ol>
<li>En las tres corrientes de bombeo el ancho de pulso medido con el autocorrelador de intensidad difiere del valor de la hoja de pruebas de
fábrica: {f1(R['I1']['media'])} fs frente a 107 fs a 5 A, {f1(R['I2']['media'])} fs frente a 76 fs a 6 A y {f1(R['I3']['media'])} fs frente a 54 fs a 7 A. Se rechaza
H<sub>0</sub>: μ<sub>k</sub> = τ<sub>0,k</sub> con t<sub>0</sub> = {f1(R['I1']['t0'], 1)}, {f1(R['I2']['t0'], 1)} y {f1(R['I3']['t0'], 1)} (8 g.l.) y valores P menores que 10<sup>−6</sup>, y los
intervalos de confianza del 95 % de la diferencia (+{f1(R['I1']['IC'][0] - 107)} a +{f1(R['I1']['IC'][1] - 107)}, +{f1(R['I2']['IC'][0] - 76)} a +{f1(R['I2']['IC'][1] - 76)} y
+{f1(R['I3']['IC'][0] - 54)} a +{f1(R['I3']['IC'][1] - 54)} fs) quedan por fuera de la banda de ±10 fs: desviación en los tres niveles. Con el ajuste gaussiano de las mismas trazas los anchos son {f1(RG['I1']['media'])}, {f1(RG['I2']['media'])} y {f1(RG['I3']['media'])} fs y la decisión es la misma
(t<sub>0</sub> = {f1(RG['I1']['t0'], 1)}, {f1(RG['I2']['t0'], 1)} y {f1(RG['I3']['t0'], 1)}, con 8 g.l. y valores P menores que 10<sup>−6</sup>).</li>
<li>La decisión no depende del supuesto de normalidad, que quedó en duda a 5 A: la prueba de Wilcoxon, que no lo exige, rechaza H<sub>0</sub> en las tres corrientes y con las dos formas (P = {f1(p_wil_max, 4)}).</li>
<li>El diseño de comparación simple por nivel cumplió su propósito con holgura: el número de réplicas fijado con la curva OC (n = 9, una más que las 8 que exigía una potencia de 0,90
para δ = 10 fs) resultó en una precisión que detectaría diferencias de {f1(dd_lo, 1)} a {f1(dd_hi, 1)} fs en las tres corrientes; la diferencia observada es de {f1(dif_lo, 0)} a
{f1(dif_hi, 0)} fs.</li>
<li>La repetibilidad de la técnica dentro de una sesión es de unos 2 fs (S de {f1(S_lo, 2)} a {f1(S_hi, 2)} fs; error estándar de la media de {f1(ee_lo, 2)} a {f1(ee_hi, 2)} fs).</li>
<li>La razón medido/fábrica es {f1(R['I1']['razon'], 2)}, {f1(R['I2']['razon'], 2)} y {f1(R['I3']['razon'], 2)}. No es constante: crece a medida que el pulso de fábrica es más
corto. Ese patrón apunta a un ensanchamiento que depende del pulso (dispersión del montaje o chirp del láser) y no a un error de escala del eje
de retardo, que multiplicaría los tres anchos por la misma constante. Los datos no permiten separar la dispersión y el chirp de un cambio real del láser.</li>
<li>La estimación por cálculo de la dispersión del montaje (capítulo 5; no es una medición) da {f1(gdd_ref, 0)} fs² por brazo, de los que el cubo divisor aporta el {f1(pct_cubo, 0)} %, y ensancha más el pulso cuanto más corto es. Explica el {pct(rs)} % (sech²) y el {pct(rg)} % (gaussiana) de la diferencia entre lo medido y la hoja de fábrica a 5 / 6 / 7 A; aun con +300 fs² por espejo
no pasa del {mas_s7} % (sech²) ni del {mas_g7} % (gaussiana) a 7 A, y ningún GDD único explica los tres niveles. La dispersión del autocorrelador es una contribución real pero parcial; el resto queda para el chirp o un
cambio real del láser.</li>
<li>El plan ejecutado (una corriente por día) confundió el día con la corriente. El día podría ser un factor significativo (alimentación eléctrica del láser, clima del
laboratorio) y con este plan su efecto no se puede estimar ni separar del de la corriente: las S por corriente miden solo la repetibilidad dentro de una sesión y la
diferencia frente al patrón incluye el posible efecto del día. La decisión se mantiene como resultado de la comparación tal como se ejecutó
(la diferencia tiene el mismo signo y un tamaño parecido en los tres días), pero no se puede decir qué parte corresponde al día.</li>
</ol>""")
    D.sec(1, "", "Recomendaciones y futuros pasos", cap=True)
    D.add(f"""<ol>
<li>Medir el espectro del láser a las tres corrientes y calcular Δν·τ<sub>p</sub>: un espectro igual al de fábrica con pulso largo indica chirp;
uno más angosto, pérdida de desempeño del láser.</li>
<li>Medir en el laboratorio la dispersión de cada elemento del camino óptico (cubo divisor, lente y espejos), para tener tabulado con seguridad cuánto dispersa cada uno:
el capítulo 5 mostró que los fabricantes no siempre publican ese dato. Como alternativa, pedirlo al soporte técnico del fabricante y contrastarlo con lo medido en el laboratorio.</li>
<li>En una nueva medición, ejecutar el plan balanceado del protocolo (las tres corrientes cada día, orden sorteado) para que el día quede en el
error o como bloque, y registrar la temperatura y la humedad del laboratorio. Con réplicas de cada corriente en varios días, un estudio futuro podría
además medir la reproducibilidad de la técnica entre días, que este trabajo no evaluó.</li>
<li>Pedir a Calmar la aclaración de la discrepancia entre las tablas 4 y 5 de la hoja de pruebas a 7 A (70 frente a 54 fs).</li>
<li>Con el instrumento verificado, el siguiente paso natural es un diseño robusto, más que un factorial, porque varios de los factores que cambian el ancho medido son
difíciles de controlar (temperatura, humedad, alineación, deriva del láser). Esos entrarían como factores de ruido, y los que sí se pueden fijar (vidrio atravesado, potencia,
espesor del cristal), como factores de control, para encontrar las condiciones en que el ancho medido sea menos sensible al ruido.</li>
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
        "D'AGOSTINO, Ralph B. y STEPHENS, Michael A. (eds.). Goodness-of-Fit Techniques. New York: Marcel Dekker, 1986.",
        "DIELS, Jean-Claude y RUDOLPH, Wolfgang. Ultrashort Laser Pulse Phenomena: Fundamentals, Techniques, and Applications on a Femtosecond Time Scale. 2 ed. Burlington: Academic Press, 2006. 652 p.",
        "DONNELLY, T. D. y GROSSMAN, Carl. Ultrafast phenomena: A laboratory experiment for undergraduates. En: American Journal of Physics. Vol. 66, no. 8 (1998); p. 677-685.",
        "EIMERL, D. et al. Optical, mechanical, and thermal properties of barium borate. En: Journal of Applied Physics. Vol. 62, no. 5 (1987); p. 1968-1983.",
        "EKSMA OPTICS. Ultrathin Nonlinear Crystals. [en línea]. Disponible en: eksmaoptics.com/out/media/EKSMA_Optics_Ultrathin_Nonlinear_Crystals.pdf [citado el 9 de diciembre de 2026].",
        "FRANKEN, P. A.; HILL, A. E.; PETERS, C. W. y WEINREICH, G. Generation of optical harmonics. En: Physical Review Letters. Vol. 7, no. 4 (1961); p. 118-119.",
        "GUTIÉRREZ PULIDO, Humberto y DE LA VARA SALAZAR, Román. Análisis y diseño de experimentos. 2 ed. México: McGraw-Hill, 2008. 545 p.",
        "HAUS, Hermann A. Theory of mode locking with a fast saturable absorber. En: Journal of Applied Physics. Vol. 46, no. 7 (1975); p. 3049-3058.",
        "HAUS, Hermann A. Mode-locking of lasers. En: IEEE Journal of Selected Topics in Quantum Electronics. Vol. 6, no. 6 (2000); p. 1173-1185.",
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
        head = ["Posición (µm)"] + [t["hoja"] for t in d["trazas"]]
        xs = d["trazas"][0]["x"]
        rows = []
        for i, x in enumerate(xs):
            rows.append([f1(x, 0)] + [f"{t['y'][i]:.3e}".replace(".", ",").replace("e-0", "e−").replace("e-", "e−") for t in d["trazas"]])
        D.tab(f"Datos crudos de las trazas a {CUR[c]} ({d['fecha']}); potencia en W", head, rows, "Libros de registro de la medición.", cls="anexo nw", first_left=False)
    D.sec(2, "Anexo B.", "Fórmulas y programa de análisis")
    D.p("""Retardo: τ = 2Δx/c = 6,6713 fs por µm. Fondo de la traza: promedio de las dos primeras y las dos últimas lecturas. Ancho a media altura:
cruces a 0,5 de la traza normalizada, interpolados linealmente. Autocorrelación de un pulso sech²: g(τ) = 3[u·coth u − 1]/sinh² u con
u = τ/t<sub>0</sub>, τ<sub>p</sub> = 1,7627 t<sub>0</sub>; gaussiana: g(τ) = exp(−4 ln 2 · τ²/Δτ<sub>AC</sub>²), τ<sub>p</sub> = 0,7071 Δτ<sub>AC</sub>. Modelo
ajustado: y = B + A·g(τ − τ<sub>c</sub>; τ<sub>p</sub>) con A, B, τ<sub>c</sub> y τ<sub>p</sub> libres (scipy.optimize.curve_fit; el error estándar de
τ<sub>p</sub> sale de la matriz de covarianza). Prueba t: t<sub>0</sub> = (ȳ − τ<sub>0</sub>)/(S/√n), valor P de dos colas con t<sub>n−1</sub>;
IC: ȳ ± t<sub>0,025; n−1</sub> S/√n. Potencia: P(|T′| > t<sub>0,025; n−1</sub>) con T′ ~ t no central, λ = d√n. σ conservadora del piloto:
S·√[(n − 1)/χ²<sub>0,20; n−1</sub>]. Residuos: e = τ<sub>p</sub> − ȳ de su corriente. Normalidad de los residuos: Shapiro-Wilk (scipy.stats.shapiro) y Anderson-Darling (scipy.stats.anderson) con el valor P aproximado de
D'Agostino y Stephens (1986); independencia: Durbin-Watson d = Σ(e<sub>t</sub> − e<sub>t−1</sub>)²/Σe<sub>t</sub>². La estimación de dispersión del capítulo 5 incluye además
la dispersión de tercer orden (TOD) del vidrio y el desajuste de velocidades de grupo en el cristal, que cambian el resultado en pocos femtosegundos.""")
    D.p("""Todo el análisis se hizo en Python (numpy y scipy). Las llamadas principales, para las nueve réplicas de una corriente (vector tau_p) y su patrón tau_0, son:""")
    D.add("""<div class="mono">import numpy as np
from scipy import stats
from scipy.optimize import curve_fit

(B, A, tau_c, tau_p_k), cov = curve_fit(modelo, tau, y, p0)   # ajuste sech² o gaussiano de cada traza
r = stats.ttest_1samp(tau_p, popmean=tau_0)                   # prueba t: r.statistic, r.pvalue
ic = r.confidence_interval(0.95)                              # IC del 95 % de la media
e = tau_p - tau_p.mean()                                      # residuos de la corriente
stats.shapiro(e)                                              # normalidad: Shapiro-Wilk
stats.anderson(e, "norm")                                     # normalidad: Anderson-Darling
dw = np.sum(np.diff(e)**2) / np.sum(e**2)                     # independencia: Durbin-Watson
stats.wilcoxon(tau_p - tau_0)                                 # respaldo no paramétrico
t_c = stats.t.ppf(0.975, n - 1)
potencia = stats.nct.sf(t_c, n - 1, d*np.sqrt(n)) + stats.nct.cdf(-t_c, n - 1, d*np.sqrt(n))</div>""")
    D.sec(2, "Anexo C.", "Salida completa del análisis por corriente")
    for c in ("I1", "I2", "I3"):
        p = R[c]
        D.add(f"""<div class="mono">{NOM[c]} · {dias[c]['fecha']} · ajuste sech²
valores τp (fs): {", ".join(f"{v:.2f}" for v in p['valores'])}
residuos (fs): {", ".join(f"{v - p['media']:+.2f}" for v in p['valores'])}
n = {p['n']}   media = {p['media']:.3f}   S = {p['S']:.3f}   error estándar = {p['EE']:.3f}
τ0 = {p['tau0']:.0f}   ȳ − τ0 = {p['dif']:.3f}   ȳ/τ0 = {p['razon']:.4f}
t0 = {p['t0']:.3f}   g.l. = {p['gl']}   t crítico = {p['t_crit']:.4f}   P (dos colas) = {p['P']:.3e}
IC 95 % de μ = ({p['IC'][0]:.3f}, {p['IC'][1]:.3f})
Residuos: Shapiro-Wilk W = {p['shapiro_W']:.4f}  P = {p['shapiro_P']:.4f}   Anderson-Darling A² = {p['AD_A2']:.4f} (ajustado {p['AD_A2_ajustado']:.4f})  P ≈ {p['AD_P']:.4f}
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
