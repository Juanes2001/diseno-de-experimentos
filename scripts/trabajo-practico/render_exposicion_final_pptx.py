"""Exposición final del trabajo práctico (12 dic 2026): verificación del ancho de pulso de un láser de
femtosegundos con un autocorrelador de intensidad frente a la hoja de pruebas de fábrica.

Uso: .venv/bin/python scripts/trabajo-practico/render_exposicion_final_pptx.py
Escribe trabajo-practico/exposicion-final/Trabajo_Practico_Autocorrelador_Exposicion_Final.pptx y las
figuras en trabajo-practico/exposicion-final/figuras/.

Todas las cifras salen de trabajo-practico/informe-final/analisis_medicion.json y del JSON del piloto
(trabajo-practico/piloto/analisis_piloto.json); los análisis complementarios (Wilcoxon, hipótesis
del factor 2, GDD equivalente, Welch) se recalculan aquí con scipy igual que en render_informe_final.py.
El contenido sigue el informe final (render_informe_final.py); poco texto en pantalla, el detalle va en las
notas del orador. Estilo y helpers: render_pptx.py y render_protocolo_pptx.py.
"""
import json
import os
import shutil
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from scipy import stats

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import render_pptx as rp  # noqa: E402
from render_pptx import (BODY, GRAY_T, HEAD, INK, LIGHT, MUTED, MX, RED, RED_T, TOP, VIOLET,  # noqa: E402
                         VIOLET_L, VIO_T, WHITE, Deck, arrow, bullets, equation, image, rect, stat, table, text)
from analiza_piloto import CONV, g_gauss, g_sech2, potencia  # noqa: E402

RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
JSON_MED = os.path.join(RAIZ, "trabajo-practico/informe-final/analisis_medicion.json")
JSON_PIL = os.path.join(RAIZ, "trabajo-practico/piloto/analisis_piloto.json")
JSON_DISP = os.path.join(RAIZ, "trabajo-practico/dispersion/estimacion_dispersion.json")
FIG17 = os.path.join(RAIZ, "trabajo-practico/exposicion-17-oct/figuras")
FIGPROT = os.path.join(RAIZ, "trabajo-practico/protocolo/figuras")
SALIDA = os.path.join(RAIZ, "trabajo-practico/exposicion-final")
FIGDIR = os.path.join(SALIDA, "figuras")
PPTX = os.path.join(SALIDA, "Trabajo_Practico_Autocorrelador_Exposicion_Final.pptx")

rp.FOOT = "Trabajo práctico · Diseño de Experimentos Avanzados · UNAL 2026-II"
PALE = RGBColor(0xC9, 0xD1, 0xDE)
GREEN = RGBColor(0x1B, 0x8A, 0x5A)
GREEN_T = RGBColor(0xE6, 0xF4, 0xEC)
AMBER = RGBColor(0xB8, 0x6E, 0x00)
AMBER_T = RGBColor(0xFF, 0xF1, 0xD6)

# colores de las figuras (misma paleta que las diapositivas)
C_INK, C_MUTED, C_RED, C_VIO, C_GRID = "#0E1726", "#5F6B7A", "#D7263D", "#5B3FD9", "#E3E7EE"
COLC = {"I1": "#5B3FD9", "I2": "#E08A00", "I3": "#1B8A5A"}
CUR = {"I1": "5 A", "I2": "6 A", "I3": "7 A"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13, "axes.edgecolor": "#B8C0CC",
                     "axes.labelcolor": C_MUTED, "xtick.color": C_MUTED, "ytick.color": C_MUTED,
                     "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
                     "mathtext.fontset": "dejavusans"})


# ------------------------------------------------------------------ formato (coma decimal)
def f1(v, nd=1):
    if v is None:
        return "—"
    return f"{v:.{nd}f}".replace("-", "−").replace(".", ",")


def pv(p):
    return "< 0,0001" if p < 1e-4 else f1(p, 4)


def sci(p):
    """1,5 × 10^{−15} con el marcado de superíndice de render_pptx."""
    if p < 1e-4:
        m, e = f"{p:.1e}".split("e")
        return f"{m.replace('.', ',')} × 10^{{−{abs(int(e))}}}"
    return f1(p, 4)


def fecha_corta(fecha):
    """'martes 27 de octubre de 2026' -> 'mar 27 oct'."""
    w = fecha.split()
    return f"{w[0][:3]} {w[1]} {w[3][:3]}"


def chip(slide, x, y, w, h, title, body, fill=GRAY_T, color=VIOLET, size=13.5, tsize=14.5):
    rect(slide, x, y, w, h, fill)
    text(slide, x + 0.2, y + 0.12, w - 0.4, 0.4, title, tsize, color, HEAD)
    text(slide, x + 0.2, y + 0.55, w - 0.4, h - 0.65, body, size, INK)


def banner(slide, y, msg, fill=RED_T, color=INK, size=17, h=0.8, x=MX, w=12.13):
    rect(slide, x, y, w, h, fill)
    text(slide, x + 0.3, y, w - 0.6, h, msg, size, color, anchor=MSO_ANCHOR.MIDDLE)


def guarda(fig, nombre, dpi=200, facecolor="white"):
    ruta = os.path.join(FIGDIR, nombre + ".png")
    fig.savefig(ruta, dpi=dpi, bbox_inches="tight", facecolor=facecolor)
    plt.close(fig)
    return ruta


def grid(ax, eje="y"):
    ax.grid(axis=eje if eje != "both" else "both", color=C_GRID, linewidth=0.8)
    ax.set_axisbelow(True)


# ------------------------------------------------------------------ figuras propias
def fig_portada(A):
    t = A["dias"]["I1"]["trazas"][0]
    x, y = np.array(t["x"]), np.array(t["y"])
    tau = x * CONV
    f = t["fit_sech"]
    tt = np.linspace(tau.min(), tau.max(), 400)
    fig, ax = plt.subplots(figsize=(5.9, 3.7))
    fig.patch.set_facecolor("#0B1020")
    ax.set_facecolor("#0B1020")
    ax.plot(tau, y / y.max(), "o", ms=7, color="#C9D1DE", mfc="none", mew=1.6)
    ax.plot(tt, (f["B"] + f["A"] * g_sech2(tt - f["centro"], f["tau_p"])) / y.max(), color="#A99BFF", lw=3)
    ax.axis("off")
    return guarda(fig, "portada_traza", facecolor="#0B1020")


def fig_esquema():
    fig, ax = plt.subplots(figsize=(8.2, 4.7))
    ax.set_xlim(0, 16.4); ax.set_ylim(0, 9.4); ax.axis("off")

    def caja(x, y, w, h, t, fc="#EEF1F7", ec=C_INK, fs=12, color=C_INK):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.2", fc=fc, ec=ec, lw=1.4))
        ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs, color=color)

    def flecha(x1, y1, x2, y2, c=C_RED, lw=2.2, st="-|>"):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=st, color=c, lw=lw, mutation_scale=16))

    caja(0.1, 3.9, 2.9, 1.7, "Láser\nCFL-05RFF", "#FDECEE", C_RED, 13, C_RED)
    flecha(3.0, 4.75, 5.4, 4.75)
    ax.plot([5.2, 5.9], [4.35, 5.15], color=C_INK, lw=3.2)
    ax.text(6.15, 5.55, "Divisor de haz", fontsize=12, color=C_MUTED)
    # brazo fijo
    flecha(5.55, 5.2, 5.55, 7.7)
    ax.plot([5.0, 6.1], [8.0, 8.0], color=C_INK, lw=4)
    ax.text(6.35, 8.0, "Espejo fijo (brazo 1)", fontsize=12, va="center", color=C_MUTED)
    # brazo móvil
    flecha(5.95, 4.75, 11.4, 4.75)
    ax.add_patch(Polygon([[11.5, 4.15], [12.3, 4.75], [11.5, 5.35]], closed=True, fc="#D8DCE3", ec=C_INK, lw=1.6))
    ax.text(12.0, 5.7, "Retrorreflector\n(brazo 2, móvil)", fontsize=12, ha="center", va="bottom", color=C_MUTED)
    caja(10.75, 3.05, 2.5, 0.75, "micrómetro", "#F2F4F7", C_MUTED, 12, C_MUTED)
    flecha(10.75, 2.6, 13.25, 2.6, C_VIO, 1.8, "<|-|>")
    ax.text(12.0, 2.0, "Δx, paso de 10 µm", fontsize=12, ha="center", color=C_VIO)
    # salida
    flecha(5.55, 4.3, 5.55, 2.7)
    ax.add_patch(Polygon([[5.2, 2.55], [5.9, 2.55], [5.55, 2.2]], closed=True, fc="#DCE9FF", ec=C_INK, lw=1.2))
    ax.add_patch(Polygon([[5.2, 2.55], [5.9, 2.55], [5.55, 2.9]], closed=True, fc="#DCE9FF", ec=C_INK, lw=1.2))
    ax.text(6.15, 2.55, "lente", fontsize=12, va="center", color=C_MUTED)
    flecha(5.55, 2.1, 5.55, 1.45, lw=1.8)
    caja(3.9, 0.05, 3.3, 1.3, "Cristal no lineal\n(2.º armónico)", "#EFECFF", C_VIO, 11, C_VIO)
    flecha(7.2, 0.7, 8.2, 0.7, C_VIO, 2)
    caja(8.2, 0.2, 1.9, 1.0, "Filtro", "#F2F4F7", C_MUTED, 12, C_INK)
    flecha(10.1, 0.7, 11.1, 0.7, C_VIO, 2)
    caja(11.1, -0.05, 3.2, 1.5, "Detector y\nmedidor (W)", "#E6F4EC", "#1B8A5A", 12, "#1B8A5A")
    return guarda(fig, "esquema_autocorrelador")


def fig_fabrica():
    I = [3, 4, 5, 6, 7, 7.23]
    tp = [248, 170, 107, 76, 54, 51]
    fig, ax = plt.subplots(figsize=(6.2, 4.4))
    ax.plot(I, tp, "-", color=C_MUTED, lw=1.8, zorder=2)
    ax.plot(I, tp, "o", color="#B8C0CC", ms=8, zorder=3)
    for i, c in zip([5, 6, 7], ["I1", "I2", "I3"]):
        v = tp[I.index(i)]
        ax.plot(i, v, "o", ms=14, color=COLC[c], mec="white", mew=2, zorder=4)
        ax.annotate(f"{v} fs", (i, v), textcoords="offset points", xytext=(12, 10), fontsize=14, color=COLC[c], fontweight="bold")
    ax.set_xlabel("Corriente de bombeo del amplificador (A)")
    ax.set_ylabel("Ancho de pulso de fábrica τ₀ (fs)")
    ax.set_ylim(0, 270); grid(ax)
    ax.text(7.2, 262, "círculos grandes:\nlos tres niveles", fontsize=11, color=C_MUTED, ha="right", va="top")
    fig.tight_layout()
    return guarda(fig, "fabrica")


def fig_plan(A):
    d = A["dias"]
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.7), gridspec_kw=dict(width_ratios=[1, 1]))
    for ax, ejec in zip(axs, (False, True)):
        ax.set_xlim(0, 4.3); ax.set_ylim(0, 4.2); ax.axis("off")
        ax.set_title("Ejecutado: una corriente por día" if ejec else "Previsto: las tres cada día",
                     fontsize=12.5, loc="left", color=C_RED if ejec else C_VIO, fontweight="bold")
        for j, c in enumerate(["I1", "I2", "I3"]):
            fe = fecha_corta(d[c]["fecha"]).split()
            ax.text(1.55 + j, 3.65, f"{fe[1]} {fe[2]}" if ejec else f"día {j + 1}", ha="center", fontsize=12, color=C_MUTED)
            for i, cc in enumerate(["I1", "I2", "I3"]):
                if (not ejec) or cc == c:
                    ax.add_patch(Rectangle((1.1 + j, 2.45 - i), 0.9, 0.9, fc=COLC[cc], alpha=0.30, ec=COLC[cc], lw=1.5))
                    ax.text(1.55 + j, 2.9 - i, "9 rép." if ejec else "3 rép.", ha="center", va="center", fontsize=12, color=C_INK)
                else:
                    ax.add_patch(Rectangle((1.1 + j, 2.45 - i), 0.9, 0.9, fc="white", ec=C_GRID, ls="--"))
                    ax.text(1.55 + j, 2.9 - i, "—", ha="center", va="center", fontsize=12, color="#B8C0CC")
        for i, c in enumerate(["I1", "I2", "I3"]):
            ax.text(1.0, 2.9 - i, CUR[c], ha="right", va="center", fontsize=13, color=COLC[c], fontweight="bold")
    fig.tight_layout()
    return guarda(fig, "plan")


def fig_trazas(A):
    d = A["dias"]
    selec = [("I1", 0), ("I2", 0), ("I3", 0)]
    fig, axs = plt.subplots(1, 3, figsize=(12.0, 3.2))
    for ax, (c, k) in zip(axs.flat, selec):
        t = d[c]["trazas"][k]
        x, y = np.array(t["x"]), np.array(t["y"])
        tau = x * CONV
        esc = 10 ** np.floor(np.log10(y.max()))
        col = COLC[c]
        ax.plot(tau, y / esc, "o", ms=6, color=C_MUTED, mfc="white", mew=1.4, zorder=3)
        tt = np.linspace(tau.min(), tau.max(), 400)
        f = t["fit_sech"]
        ax.plot(tt, (f["B"] + f["A"] * g_sech2(tt - f["centro"], f["tau_p"])) / esc, color=col, lw=2.4)
        ax.set_title(f"{t['hoja']} · {CUR[c]} · τp = {f1(f['tau_p'])} fs · R² = {f1(f['r2'], 3)}", fontsize=11.5, loc="left", color=C_INK)
        ax.set_xlabel("Retardo τ (fs)", fontsize=11.5)
        ax.set_ylabel(f"Potencia (×{esc:.0e} W)".replace("e-0", "e−"), fontsize=11)
        ax.tick_params(labelsize=10.5); grid(ax)
    fig.tight_layout()
    return guarda(fig, "trazas")


def fig_puntos(R):
    fig, ax = plt.subplots(figsize=(5.8, 4.6))
    xs = {"I1": 5, "I2": 6, "I3": 7}
    for c in ("I1", "I2", "I3"):
        p = R[c]
        v = np.array(p["valores"])
        ax.plot(xs[c] + np.linspace(-0.14, 0.14, v.size), v, "o", ms=7, color=COLC[c], mec="white", mew=1, zorder=3)
        ax.plot(xs[c] + 0.32, p["media"], "s", ms=8, color=C_INK, zorder=4)
        ax.plot([xs[c] - 0.28, xs[c] + 0.28], [p["tau0"]] * 2, color=C_RED, lw=4, zorder=4, solid_capstyle="butt")
        ax.text(xs[c], p["tau0"] - 14, f"τ₀ = {p['tau0']:.0f}", fontsize=11.5, color=C_RED, ha="center", va="top", fontweight="bold")
    ax.plot([], [], "o", color=C_MUTED, label="τp de cada réplica")
    ax.plot([], [], "s", color=C_INK, label="media")
    ax.plot([], [], "-", color=C_RED, lw=4, label="τ₀ de fábrica")
    ax.set_xticks([5, 6, 7]); ax.set_xticklabels(["5 A", "6 A", "7 A"]); ax.set_xlim(4.5, 7.6)
    ax.set_ylim(0, 310); ax.set_ylabel("Ancho de pulso τp (fs)"); grid(ax)
    ax.legend(fontsize=11, loc="upper left")
    fig.tight_layout()
    return guarda(fig, "puntos")


def fig_residuos(glob):
    o = glob["orden"]
    fig, ax = plt.subplots(figsize=(8.0, 4.2))
    k = np.arange(1, len(o) + 1)
    for c in ("I1", "I2", "I3"):
        idx = [i for i, r in enumerate(o) if r["corriente"] == c]
        ax.plot(k[idx], [o[i]["res"] for i in idx], "o-", color=COLC[c], ms=7, lw=1.2, mec="white", label=CUR[c])
    ax.axhline(0, color=C_MUTED, lw=1)
    ax.set_xlabel("Orden cronológico de medición (27 → 28 → 29 de octubre)")
    ax.set_ylabel("τp − media de su corriente (fs)")
    ax.set_ylim(-4.6, 4.6); ax.legend(fontsize=11.5, loc="lower right", ncol=3); grid(ax)
    fig.tight_layout()
    return guarda(fig, "residuos")


def fig_normal(R):
    fig, axs = plt.subplots(1, 3, figsize=(12.0, 3.3))
    for ax, c in zip(axs, ("I1", "I2", "I3")):
        p = R[c]
        v = np.sort(np.array(p["valores"]))
        z = np.array(p["z_normal"])
        ax.plot(v, z, "o", color=COLC[c], ms=8, mec="white", mew=1, zorder=3)
        sl, ic, *_ = stats.linregress(v, z)
        xx = np.linspace(v.min(), v.max(), 10)
        ax.plot(xx, ic + sl * xx, color=C_MUTED, lw=1.3)
        ax.set_title(f"{CUR[c]}", fontsize=13.5, loc="left", color=COLC[c], fontweight="bold")
        ax.set_xlabel("τp (fs)", fontsize=12); grid(ax, "both")
        ax.tick_params(labelsize=11)
    axs[0].set_ylabel("Puntuación normal z")
    fig.tight_layout()
    return guarda(fig, "normal")


def fig_ic(R):
    fig, ax = plt.subplots(figsize=(12.0, 2.5))
    ax.axvspan(-10, 10, color="#E6F4EC", zorder=1)
    ax.axvline(0, color=C_MUTED, lw=1)
    for i, c in enumerate(("I1", "I2", "I3")):
        p = R[c]
        lo, hi = p["IC"][0] - p["tau0"], p["IC"][1] - p["tau0"]
        y = 2 - i
        ax.plot([lo, hi], [y, y], color=COLC[c], lw=7, solid_capstyle="round", zorder=3)
        ax.plot(p["dif"], y, "s", color=C_INK, ms=8, zorder=4)
        ax.text(hi + 3, y, f"+{f1(lo)} a +{f1(hi)} fs", fontsize=12.5, va="center", color=COLC[c], fontweight="bold")
        ax.text(-112, y, CUR[c], fontsize=13.5, va="center", ha="right", color=COLC[c], fontweight="bold")
    ax.text(0, 2.75, "banda de ±10 fs", ha="center", fontsize=12, color="#1B8A5A")
    ax.set_xlim(-112, 160); ax.set_ylim(-0.6, 3.0)
    ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.set_xlabel("IC 95 % de la diferencia μ − τ₀ (fs)")
    fig.tight_layout()
    return guarda(fig, "ic_diferencia")


def fig_oc(R, sigma):
    fig, ax = plt.subplots(figsize=(6.4, 4.4))
    dl = np.linspace(0.5, 30, 120)
    for c in ("I1", "I2", "I3"):
        s = R[c]["S"]
        ax.plot(dl, [potencia(9, d / s) for d in dl], color=COLC[c], lw=2.4, label=f"{CUR[c]}: S = {f1(s, 2)} fs")
    ax.plot(dl, [potencia(9, d / sigma) for d in dl], color=C_MUTED, lw=1.8, ls="--", label=f"protocolo: σ = {f1(sigma, 2)} fs")
    ax.axvline(10, color=C_RED, lw=1.4, ls=":")
    ax.text(10.5, 0.06, "δ = 10 fs", color=C_RED, fontsize=12)
    ax.axhline(0.9, color=C_MUTED, lw=1, ls=":")
    ax.set_xlabel("Diferencia verdadera δ = |μ − τ₀| (fs)")
    ax.set_ylabel("Potencia 1 − β (n = 9, α = 0,05)")
    ax.set_ylim(0, 1.05); ax.legend(fontsize=11, loc="lower right"); grid(ax)
    fig.tight_layout()
    return guarda(fig, "potencia")


def fig_piloto(R, pilc):
    fig, ax = plt.subplots(figsize=(5.8, 3.5))
    xs = {"I1": 5, "I2": 6, "I3": 7}
    for c in ("I1", "I2", "I3"):
        p, q = R[c], pilc[c]
        ax.plot([xs[c] - 0.15] * len(q["valores"]), q["valores"], "o", color="#B8C0CC", ms=8, mec="white", zorder=3)
        ax.plot(xs[c] + 0.15 + np.linspace(-0.08, 0.08, len(p["valores"])), p["valores"], "o", color=COLC[c], ms=7, mec="white", zorder=3)
        ax.plot([xs[c] - 0.32, xs[c] + 0.32], [p["tau0"]] * 2, color=C_RED, lw=4, solid_capstyle="butt")
    ax.plot([], [], "o", color="#B8C0CC", label="piloto (24 oct)")
    ax.plot([], [], "o", color=C_INK, label="definitiva")
    ax.plot([], [], "-", color=C_RED, lw=4, label="τ₀ de fábrica")
    ax.set_xticks([5, 6, 7]); ax.set_xticklabels(["5 A", "6 A", "7 A"]); ax.set_xlim(4.5, 7.7); ax.set_ylim(0, 300)
    ax.set_ylabel("τp (fs), ajuste sech²"); ax.legend(fontsize=11, loc="upper left"); grid(ax)
    fig.tight_layout()
    return guarda(fig, "piloto")


def fig_r03(A):
    """Traza R03 de 6 A: lectura de 130 µm como se digitó (2,66×10⁻⁶ W) y corregida (2,66×10⁻⁵ W).
    La versión «antes» se reajusta aquí con la lectura mal digitada (mismo ajuste sech² del análisis)."""
    from analiza_piloto import ajuste
    t = A["dias"]["I2"]["trazas"][2]
    x, y = np.array(t["x"]), np.array(t["y"])
    tau = x * CONV
    i130 = list(t["x"]).index(130.0)
    y_mal = y.copy(); y_mal[i130] = y[i130] / 10
    f_mal = ajuste(tau, y_mal, g_sech2, 100.0, t["fit_sech"]["centro"])
    casos = [("ANTES: 2,66 × 10⁻⁶ W en 130 µm", y_mal, f_mal, C_RED),
             ("DESPUÉS: 2,66 × 10⁻⁵ W en 130 µm", y, t["fit_sech"], COLC["I2"])]
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.4), sharey=True)
    tt = np.linspace(tau.min(), tau.max(), 400)
    for ax, (tit, yy, f, col) in zip(axs, casos):
        ax.plot(tau, yy / 1e-5, "o", ms=6, color=C_MUTED, mfc="white", mew=1.4, zorder=3)
        ax.plot(tau[i130], yy[i130] / 1e-5, "o", ms=11, color=col, mfc="none", mew=2, zorder=4)
        ax.plot(tt, (f["B"] + f["A"] * g_sech2(tt - f["centro"], f["tau_p"])) / 1e-5, color=col, lw=2.4)
        ax.set_title(f"{tit}\nτp ≈ {f1(f['tau_p'], 0)} fs · R² = {f1(f['r2'], 3)}", fontsize=10.5, loc="left", color=col, fontweight="bold")
        ax.set_xlabel("Retardo τ (fs)", fontsize=11); ax.tick_params(labelsize=10); grid(ax)
    axs[0].set_ylabel("Potencia (×10⁻⁵ W)", fontsize=11)
    fig.tight_layout()
    return guarda(fig, "r03_antes_despues"), f_mal


def fig_potencia_n(pil):
    ns = np.arange(2, 21)
    fig, ax = plt.subplots(figsize=(7.3, 3.9))
    ax.plot(ns, [potencia(int(n), pil["d"]) for n in ns], "o-", color=C_VIO, lw=2.2, ms=7)
    ax.axhline(0.9, color=C_RED, lw=1.6, ls="--")
    ax.text(20, 0.86, "potencia 0,90", color=C_RED, ha="right", va="top", fontsize=12)
    for n, dx, dy in ((pil["n"], 1.4, -0.38), (9, 2.4, -0.24)):
        ax.plot(n, potencia(n, pil["d"]), "o", ms=12, color=C_RED if n == 9 else C_INK, mec="white", mew=1.6, zorder=4)
        ax.annotate(f"n = {n}: {f1(potencia(n, pil['d']), 2)}", (n, potencia(n, pil["d"])), xytext=(n + dx, potencia(n, pil["d"]) + dy),
                    fontsize=12.5, color=C_RED if n == 9 else C_INK, arrowprops=dict(arrowstyle="-", color=C_MUTED, lw=1))
    ax.set_xticks(range(2, 21, 2)); ax.set_ylim(0, 1.05)
    ax.set_xlabel("Réplicas n por corriente"); ax.set_ylabel("Potencia 1 − β")
    ax.set_title(f"d = δ/σ = 10 / {f1(pil['sigma'], 2)} = {f1(pil['d'], 2)} · α = 0,05 · dos colas", fontsize=12.5, loc="left", color=C_INK)
    grid(ax)
    fig.tight_layout()
    return guarda(fig, "potencia_n")


def fig_razon(R):
    fig, ax = plt.subplots(figsize=(5.8, 4.6))
    t = np.linspace(40, 120, 10)
    ax.plot(t, t, color=C_MUTED, lw=1.5, ls=":", label="ȳ = τ₀")
    ax.plot(t, 2 * t, color=C_RED, lw=1.8, ls="--", label="ȳ = 2 τ₀ (razón constante)")
    for c in ("I1", "I2", "I3"):
        p = R[c]
        ax.plot(p["tau0"], p["media"], "o", ms=13, color=COLC[c], mec="white", mew=1.5, zorder=4)
        ax.annotate(f"{CUR[c]}: ×{f1(p['razon'], 2)}", (p["tau0"], p["media"]), textcoords="offset points",
                    xytext={"I1": (-100, -4), "I2": (10, -24), "I3": (-30, 14)}[c], fontsize=12.5, color=COLC[c], fontweight="bold", ha="left")
    ax.set_xlabel("τ₀ de fábrica (fs)"); ax.set_ylabel("Media medida ȳ (fs)")
    ax.set_xlim(40, 120); ax.set_ylim(0, 245); ax.legend(fontsize=11.5, loc="lower right"); grid(ax)
    fig.tight_layout()
    return guarda(fig, "razon")


def fig_dispersion(DR):
    """Dos paneles (sech² y gaussiana): por nivel, valor de la hoja de fábrica, lo que reportaría el autocorrelador según la
    estimación de dispersión (ajuste con GVM) y lo medido. Cifras del JSON de la estimación."""
    niveles = ["5 A", "6 A", "7 A"]
    series = [("hoja de fábrica (τ₀ o τ₀,G)", "tau_entrada_fs", C_RED), ("autocorrelador, según la estimación", "tau_ajustado_con_GVM_fs", C_VIO),
              ("medido", "tau_medido_fs", C_INK)]
    fig, axs = plt.subplots(1, 2, figsize=(12.0, 3.7), sharey=True)
    for ax, (forma, tit) in zip(axs, (("sech2", "Pulso sech² (forma de la hoja)"), ("gauss", "Pulso gaussiano (τ₀,G = τ₀ · 0,7071/0,65)"))):
        w = 0.26
        for j, (lab, clave, col) in enumerate(series):
            x = np.arange(3) + (j - 1) * (w + 0.02)
            v = [DR["resultados"][forma][n][clave] for n in niveles]
            ax.bar(x, v, width=w, color=col, label=lab, zorder=3)
            for xi, vi in zip(x, v):
                ax.text(xi, vi + 4, f"{vi:.0f}", ha="center", va="bottom", fontsize=10.5, color=C_INK)
        ax.set_xticks(range(3)); ax.set_xticklabels(niveles)
        ax.set_title(tit, fontsize=12.5, loc="left", color=C_INK)
        ax.set_ylim(0, 270); grid(ax)
    axs[0].set_ylabel("Ancho de pulso (fs)")
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, fontsize=11.5, bbox_to_anchor=(0.5, -0.03))
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    return guarda(fig, "dispersion")


# ------------------------------------------------------------------ diapositivas
def build():
    os.makedirs(FIGDIR, exist_ok=True)
    A = json.load(open(JSON_MED))
    P = json.load(open(JSON_PIL))
    DJ = json.load(open(JSON_DISP))
    dias, res_all, glob, K = A["dias"], A["resumen"], A["globales"], A["constantes"]
    R = res_all["fit_sech"]["por_corriente"]
    RG = res_all["fit_gauss"]["por_corriente"]
    F_G, F_S = A["constantes"]["F_GAUSS"], A["constantes"]["F_SECH"]
    # --- gaussiano con τ0 reinterpretado: τ0,G = τ0 · F_GAUSS / F_SECH (misma forma que el ajuste) ---
    tauG = {c: RG[c]["tau0"] * F_G / F_S for c in RG}
    ref2 = {}
    for c in RG:
        v = np.array(RG[c]["valores"]); n = v.size; m = v.mean(); s_ = v.std(ddof=1); se = s_ / np.sqrt(n)
        t0 = (m - tauG[c]) / se
        tc = stats.t.ppf(0.975, n - 1)
        ref2[c] = {"media": m, "S": s_, "dif": m - tauG[c], "t0": t0, "P": 2 * stats.t.sf(abs(t0), n - 1),
                   "IC": [m - tc * se - tauG[c], m + tc * se - tauG[c]], "razon": m / tauG[c]}
    DR = DJ["un_paso_sech2_vs_gauss"]["lente LA1131-B (5,3 mm), espejos sin dispersión"]
    DR3 = DJ["un_paso_sech2_vs_gauss"]["lente LA1131-B (5,3 mm), BB1-E03 con +300 fs² por reflexión"]
    pct = lambda D, forma: [100 * D["resultados"][forma][n]["fraccion_del_ensanche_explicada"] for n in ("5 A", "6 A", "7 A")]
    ens = lambda forma: [DR["resultados"][forma][n]["ensanche_real_fs"] for n in ("5 A", "6 A", "7 A")]
    inv = [DJ["inverso"][n]["GDD_necesario_fs2"] for n in ("5 A", "6 A", "7 A")]
    pp = DR["partes_brazo_2_fs2"]
    gdd_tot = DR["GDD_brazo_2_fs2"]
    parte = lambda pref: next(v for k, v in pp.items() if k.startswith(pref))
    gdd_cubo, gdd_lente = parte("cubo"), parte("lente")
    RF = res_all["fwhm_sech"]["por_corriente"]
    an = res_all["fit_sech"]["anova"]
    lev, bart = res_all["fit_sech"]["levene"], res_all["fit_sech"]["bartlett"]
    pil = P["resumen"]["fit_sech|sin_R01"]
    pilc = pil["por_corriente"]
    tcrit = R["I1"]["t_crit"]
    r1, r2, r3 = R["I1"], R["I2"], R["I3"]

    # --- análisis complementarios (mismo cálculo que render_informe_final.py) ---
    wil = {c: stats.wilcoxon(np.array(R[c]["valores"]) - R[c]["tau0"]) for c in R}
    fac1 = {}
    for c in R:
        v = np.array(R[c]["valores"]) / 2
        n = v.size; m = v.mean(); s = v.std(ddof=1); se = s / np.sqrt(n)
        t0 = (m - R[c]["tau0"]) / se
        fac1[c] = {"media": m, "S": s, "t0": t0, "P": 2 * stats.t.sf(abs(t0), n - 1), "IC": [m - tcrit * se, m + tcrit * se]}
    pv1 = np.array(pilc["I1"]["valores"]); dv1 = np.array(R["I1"]["valores"])
    welch = stats.ttest_ind(dv1, pv1, equal_var=False)
    dfw = (dv1.var(ddof=1) / 9 + pv1.var(ddof=1) / 5) ** 2 / ((dv1.var(ddof=1) / 9) ** 2 / 8 + (pv1.var(ddof=1) / 5) ** 2 / 4)
    pot = {c: potencia(9, 10 / R[c]["S"]) for c in R}
    pot9 = potencia(9, pil["d"])
    dif_piloto = r1["media"] - pilc["I1"]["media"]
    r2_todas = [t["fit_sech"]["r2"] for c in dias for t in dias[c]["trazas"]]
    n_r2 = sum(x >= 0.997 for x in r2_todas)
    assert len(r2_todas) == 27 and n_r2 == 27, (len(r2_todas), n_r2)
    t03 = dias["I2"]["trazas"][2]
    assert t03["hoja"] == "R03"
    r2_min = min(r2_todas)
    S_min, S_max = min(R[c]["S"] for c in R), max(R[c]["S"] for c in R)
    dd_min, dd_max = min(R[c]["delta_det"] for c in R), max(R[c]["delta_det"] for c in R)
    veces_banda = min(R[c]["IC"][0] - R[c]["tau0"] for c in R) / 10

    def decide(c):
        lo, hi = fac1[c]["IC"][0] - R[c]["tau0"], fac1[c]["IC"][1] - R[c]["tau0"]
        rech = fac1[c]["P"] < 0.05
        if -10 <= lo and hi <= 10:
            return "Rechaza H_{0}; dentro de ±10 fs" if rech else "No rechaza H_{0}; dentro de ±10 fs"
        if hi < -10 or lo > 10:
            return "Rechaza H_{0}; fuera de ±10 fs"
        return "No concluyente"
    dif_min = min(R[c]["dif"] for c in R)
    dif_max = max(R[c]["dif"] for c in R)
    gauss_pct = [100 * (RG[c]["media"] / R[c]["media"] - 1) for c in R]
    fwhm_pct = [100 * (RF[c]["media"] / R[c]["media"] - 1) for c in R]
    cv_rep = (min(R[c]["CV"] for c in R), max(R[c]["CV"] for c in R))

    # --- figuras ---
    rp.icono(os.path.join(FIGDIR, "icono.png"))
    for src in ("pulso", "escala", "deconv", "ishikawa"):
        shutil.copy(os.path.join(FIG17, src + ".png"), os.path.join(FIGDIR, src + ".png"))
    fig_portada(A); fig_esquema(); fig_fabrica(); fig_plan(A); fig_trazas(A); fig_puntos(R)
    fig_residuos(glob); fig_normal(R); fig_ic(R); fig_oc(R, pil["sigma"]); fig_piloto(R, pilc); fig_razon(R); fig_potencia_n(pil); fig_dispersion(DR)
    _, f_mal = fig_r03(A)

    N = {
        1: ("Buenos días. Somos Juan Esteban Rodríguez y Sebastián Zapata. Les vamos a contar cómo verificamos, con un "
            "diseño de comparación simple, si un láser de femtosegundos sigue entregando los anchos de pulso que su "
            "fabricante midió al entregarlo. El ancho se midió con un autocorrelador de intensidad a tres corrientes de "
            "bombeo: 5, 6 y 7 amperios. Hicimos 27 mediciones en tres días y las analizamos con una prueba t por "
            "corriente. Al final quedamos atentos a sus preguntas."),
        2: ("La pregunta que guía todo el trabajo cabe en una línea: ¿el láser sigue entregando, a cada corriente de "
            "bombeo, los anchos de pulso de su hoja de fábrica? Para responderla recorremos nueve pasos: el problema; la "
            "física mínima, que será breve porque ya hubo una exposición completa el 17 de octubre; la justificación del "
            "diseño; la ejecución; los resultados con sus cifras; la discusión; unas estimaciones adicionales, por cálculo y "
             "no por medición, de cuánto ensancha el pulso el propio autocorrelador; las dificultades propias de la "
            "experimentación, un punto que el curso exige; y por último conclusiones y recomendaciones."),
        3: ("El láser es un Calmar Carmel CFL-05RFF, de fibra, que emite a 780 nanómetros con 50 megahercios de tasa de "
            "repetición. Al entregarlo, el fabricante le hizo una hoja de pruebas con el ancho de pulso a cada corriente. "
            "Elegimos tres: 107 femtosegundos a 5 amperios, 76 a 6 y 54 a 7. Son las corrientes altas, con más señal; la "
            "de 7,23 amperios queda fuera del rango del controlador, que llega a 7,12. El fabricante usó "
            "autocorrelación de segundo armónico, pulso sech² y factor 0,65, así que usamos exactamente ese método. Y la "
            "hoja no declara tolerancia: cada valor es un número puntual. A 7 amperios otra tabla de la misma hoja da 70 "
            "fs; usamos la tabla 5 porque mide las tres corrientes igual, y lo declaramos."),
        4: ("La idea es lógica. Queremos usar el autocorrelador para estudiar qué factores cambian el ancho del pulso: "
            "bombeo, vidrio, espesor del cristal, alineación. Un estudio de factores mide cambios del ancho, pero si la "
            "medición tiene un sesgo desconocido, esos cambios no se pueden interpretar. Y la única referencia es la hoja "
            "del fabricante. Por eso el primer paso es verificar. Esa comparación responde si el láser sigue en "
            "especificación y, a la vez, calibra la técnica, que la literatura presenta como monitor de rutina del ancho "
            "de pulso (Monmayrant et al., 2010; Sala et al., 1980). Si el ancho coincide, el instrumento queda "
            "validado; si no, la diferencia orienta hacia el láser o hacia el montaje."),
        5: ("El objetivo general es verificar, con un diseño de comparación simple, si el ancho de pulso medido con el "
            "autocorrelador coincide con el de la hoja de fábrica a 5, 6 y 7 amperios. Lo desglosamos en cinco "
            "objetivos: describir la física y el paso de la traza al ancho; fijar el número de réplicas con la curva de "
            "operación característica y un piloto; medir con un procedimiento fijo y ajuste sech²; verificar los "
            "supuestos y decidir con la prueba t y el intervalo frente a ±10 femtosegundos; y discutir potencia, "
            "limitaciones y explicaciones. Como alcance: no se midió el espectro ni se calibró el eje de retardo."),
        6: ("Un pulso láser es una portadora óptica, que oscila muy rápido, modulada por una envolvente lenta. Lo que se "
            "mide es la intensidad, proporcional al cuadrado de la envolvente, y el ancho de pulso tau p es el ancho a "
            "media altura de esa intensidad. Se mide en femtosegundos: 10 a la menos 15 segundos. Hay dos formas de "
            "referencia, gaussiana y sech². La teoría del amarre de modos con absorbedor saturable predice sech², y es la "
            "que suponen los fabricantes de láseres de fibra, Calmar incluido. Para sech², tau p es 1,7627 veces el "
            "parámetro t cero. La figura es una simulación con las ecuaciones de Diels y Rudolph."),
        7: ("Un fotodiodo rápido responde en decenas de picosegundos y un osciloscopio, en el mejor caso, en "
            "picosegundos; un pulso de 100 femtosegundos es cien veces más corto. Ningún detector electrónico ve la forma "
            "del pulso, solo su energía integrada. La solución es usar el pulso como compuerta de sí mismo: se divide en "
            "dos copias, una se retrasa un tiempo tau y se superponen en un medio no lineal que solo responde cuando "
            "coinciden. El detector lento integra esa respuesta, y al barrer tau se recorre el pulso con el pulso mismo. "
            "Esa es la autocorrelación de intensidad, la técnica que usa el fabricante."),
        8: ("El montaje es un interferómetro tipo Michelson. Un divisor de haz reparte el pulso en dos brazos: uno con "
            "espejo fijo y otro con un retrorreflector sobre una platina con micrómetro de 10 micrómetros de resolución. "
            "Los haces se recombinan, una lente los enfoca en un cristal no lineal que genera el segundo armónico, un "
            "filtro deja pasar solo esa luz y el detector la lee en vatios. Como la luz va y vuelve en el brazo móvil, "
            "un desplazamiento Δx cambia el camino en 2Δx, y el retardo es 2Δx sobre c: 6,6713 femtosegundos por "
            "micrómetro. Medimos 22 posiciones, de 0 a 210 micrómetros. Ese factor 2 lo fija la geometría del brazo, "
            "porque el micrómetro mueve directamente el retrorreflector; en la discusión veremos que los datos no "
            "tienen el patrón de un error de escala."),
        9: ("La traza tiene un ancho a media altura, Δτ AC, mayor que el del pulso por un factor que depende de la forma. "
            "Para sech², τp es 0,648 veces Δτ AC; Calmar redondea a 0,65 y nosotros también. Para gaussiano el factor es "
            "0,7071. En la figura, una misma traza de 100 femtosegundos daría 70,7 con forma gaussiana y 64,8 con sech², "
            "una diferencia cercana a 9 %; por eso hay que usar la forma que usó el fabricante. Como el barrido es "
            "grueso, 66,7 femtosegundos por paso, el estimador principal es el ajuste de mínimos cuadrados de toda la "
            "traza; el FWHM interpolado por 0,65 es la comprobación."),
        10: ("El ancho medido cambia porque el pulso cambia o porque la medición lo deforma. Hay factores de la fuente, "
             "como bombeo y alineación; de la propagación, como el vidrio atravesado; del proceso no lineal, como el "
             "espesor del cristal; de la geometría y el retardo, como la calibración; de la detección y de la "
             "interpretación, como la forma supuesta. Son muchos, varios interactúan y algunos no se separan: el chirp "
             "de la fuente y la dispersión del montaje producen el mismo efecto. Por eso aquí todos se fijan: forma y "
             "factor del fabricante, calentamiento, programa de análisis, paso de 10 micrómetros, mismo sentido y "
             "potencia bajo la saturación. Lo que no se puede fijar queda como error experimental, que estiman las "
             "réplicas. La temperatura y la humedad no se registraron."),
        11: ("Un factorial responde cuánto cambia el ancho con cada factor, y para interpretarlo hace falta un "
             "instrumento verificado, justo lo que no sabemos. Nuestra pregunta es otra: si el ancho medido coincide con "
             "la referencia. El patrón es un valor puntual, sin varianza declarada, así que no hay una segunda muestra: "
             "es el diseño de comparación simple de una media frente a un valor especificado con varianza desconocida, "
             "el caso 2 de Montgomery, sección 2-4.6. Como cada corriente tiene su patrón, hay tres comparaciones "
             "independientes. No nos interesa si las medias difieren entre corrientes, eso ya se sabe, sino si cada una "
             "coincide con su patrón. El factorial queda como trabajo futuro."),
        12: ("El modelo es de tres muestras independientes: cada observación es la media de su corriente más un error "
             "normal. Las hipótesis son H cero: mu igual al valor de fábrica, frente a H A: mu distinta, de dos colas, "
             "porque el patrón es un valor medido de este láser, no un máximo: un pulso más corto también diría que algo "
             f"cambió. Con α de 0,05 y 8 grados de libertad, se rechaza si |t cero| supera {f1(tcrit, 3)}. Además de la "
             "prueba, decidimos con el intervalo de confianza del 95 % de la diferencia frente a una banda de ±10 "
             "femtosegundos: dentro, conforme; por fuera, desviación; si cruza el límite, no concluyente. Los 10 "
             "femtosegundos vienen del protocolo: a 7 A la hoja da un límite de 80 y un resultado de 70, y 10 es también "
             "el error que introduce cambiar la forma supuesta."),
        13: ("El número de réplicas sale de la curva de operación característica. Hace falta una diferencia δ que "
             "importe, una σ conservadora y una potencia. El 24 de octubre corrimos un piloto de 15 trazas, ocho "
             f"válidas; la mayor desviación fue {f1(pil['S_max'], 2)} fs a 5 A. La σ conservadora es el límite superior "
             f"del 80 % de esa S: {f1(pil['factor'], 3)} por {f1(pil['S_max'], 2)}, es decir {f1(pil['sigma'], 2)} fs. "
             f"Con δ de 10 fs, d es {f1(pil['d'], 2)} y con α de 0,05, dos colas y t no central, n igual a {pil['n']} da "
             f"potencia {f1(pil['potencia_n'], 2)}. El plan tomó 9 réplicas: potencia {f1(pot9, 2)} para 10 fs y "
             f"diferencia detectable de {f1(pil['delta_det']['9'], 1)} fs."),
        14: ("El láser es el Carmel, con corriente ajustable de 0 a 7,12 amperios; el patrón, la tabla 5 de la hoja de "
             "fábrica; el autocorrelador, el interferómetro que vimos. La variable respuesta es el ancho de pulso tau p "
             "en femtosegundos. La unidad experimental es una traza completa a corriente fija: las 22 lecturas de "
             "potencia. Una réplica es una traza nueva e independiente: se fija de nuevo la corriente, se lleva el "
             "micrómetro más allá del extremo y se recorre otra vez en el mismo sentido. Dos lecturas del mismo barrido "
             "no son réplicas. El láser no se apaga entre réplicas. El cálculo fijo se hizo en Excel y el análisis "
             "independiente en Python con scipy."),
        15: ("Seis pasos. Uno: encender el láser, fijar la corriente y esperar 5 minutos si cambió. Dos: llevar el "
             "micrómetro más allá del extremo y avanzar siempre en el mismo sentido, con paso de 10 micrómetros, para que "
             "el juego mecánico no cambie la posición. Tres: anotar en las 22 posiciones la potencia del segundo armónico. "
             "Cuatro: anotar hora de inicio y fin; una traza solo se descarta por una causa anotada al tomarla, nunca por "
             "el valor que dio. Cinco: repetir hasta tener 9 réplicas. Seis: analizar con el programa fijo. La regla del "
             "paso cuatro importa porque evita descartar una traza por el valor que dio."),
        16: ("El protocolo preveía tres sesiones con las tres corrientes mezcladas en orden sorteado: tres réplicas por "
             "corriente y por día, con el día balanceado. Por disponibilidad del laboratorio, se midió cada corriente "
             f"completa en un día: {fecha_corta(dias['I1']['fecha'])} a 5 A, {fecha_corta(dias['I2']['fecha'])} a 6 A y "
             f"{fecha_corta(dias['I3']['fecha'])} a 7 A. Cada traza duró unos 6,6 a 6,7 minutos y las 27 resultaron "
             "válidas. Con ese plan el día queda confundido con la corriente: la desviación de cada corriente mide "
             "solo la repetibilidad dentro de la sesión, y cualquier diferencia entre sesiones se suma a la diferencia "
             "frente al patrón. El asterisco en 6 A es porque la hora de fin de R09 se anotó igual a la de inicio."),
        17: ("Se obtuvieron las 27 trazas, todas con 22 lecturas y todas válidas. Aquí hay una representativa de cada "
             "corriente con su ajuste sech². El ajuste describe las 27 trazas con R² mayor o igual a "
             f"{f1(r2_min, 4)}; el R² de cada traza fue el control con que revisamos los libros, y lo retomamos entre las "
             "dificultades. El pico de la señal queda muy por encima del nivel de las alas, y las trazas de 6 y 7 "
             "amperios cubren más de dos anchos de autocorrelación a cada lado. A 5 amperios el barrido cubrió 1,8 "
             "anchos a la derecha del pico, por debajo del mínimo de 2 del protocolo; lo declaramos como limitación."),
        18: (f"A 5 amperios la media es {f1(r1['media'], 2)} fs con S de {f1(r1['S'], 2)}; a 6, {f1(r2['media'], 2)} con "
             f"S de {f1(r2['S'], 2)}; a 7, {f1(r3['media'], 2)} con S de {f1(r3['S'], 2)}. Dos cosas se ven. La "
             f"dispersión es muy pequeña en las tres corrientes, con coeficiente de variación de {f1(cv_rep[0], 2)} a "
             f"{f1(cv_rep[1], 2)} %, menor incluso que la del piloto. Y las medias quedan muy lejos de fábrica: en el "
             "diagrama, el cuadrado negro es la media y la raya roja el valor del fabricante. La razón entre lo medido "
             f"y lo esperado es {f1(r1['razon'], 2)}, {f1(r2['razon'], 2)} y {f1(r3['razon'], 2)}. Con el ajuste gaussiano, que "
             f"mostramos al lado, las medias son {f1(RG['I1']['media'], 2)}, {f1(RG['I2']['media'], 2)} y "
             f"{f1(RG['I3']['media'], 2)} fs, con S de {f1(RG['I1']['S'], 2)}, {f1(RG['I2']['S'], 2)} y "
             f"{f1(RG['I3']['S'], 2)} fs: la forma supuesta cambia el nivel, no la dispersión."),
        19: ("Primer supuesto de la prueba t: independencia. La prueba gráfica son los residuos, τp menos la media de su "
             "corriente, en orden cronológico; no muestran tendencia ni rachas dentro de ninguna sesión. La prueba "
             f"analítica es Durbin-Watson: {f1(r1['DW'], 2)} a 5 A, {f1(r2['DW'], 2)} a 6 A y {f1(r3['DW'], 2)} a 7 A, y "
             f"{f1(glob['DW_global'], 2)} en conjunto; cercanos a 2, sin autocorrelación de primer orden. Una salvedad: "
             "como las corrientes se midieron una por día y no se sortearon, la independencia entre niveles descansa en "
             "que no hubo deriva entre sesiones."),
        20: ("Segundo supuesto: normalidad. Prueba gráfica: las gráficas de probabilidad normal. Analítica: "
             f"Shapiro-Wilk y Anderson-Darling. A 6 A no hay evidencia contra la normalidad, Shapiro-Wilk P de "
             f"{f1(r2['shapiro_P'], 3)}, y a 7 A tampoco, P de {f1(r3['shapiro_P'], 3)}. A 5 A, Shapiro-Wilk da P de "
             f"{f1(r1['shapiro_P'], 3)}: los nueve valores caben en 5 fs, con dos réplicas en 216 y el resto entre 211 y "
             "214; en la gráfica siguen la recta y, con 2 fs de dispersión frente a una diferencia de 106, la decisión no "
             "depende de este supuesto. Como la normalidad a 5 A es dudosa, añadimos Wilcoxon como respaldo en el "
             f"análisis de sensibilidad. Con el ajuste gaussiano, Shapiro-Wilk da P de {f1(RG['I1']['shapiro_P'], 3)} a 5 A, "
             f"{f1(RG['I2']['shapiro_P'], 3)} a 6 A y {f1(RG['I3']['shapiro_P'], 3)} a 7 A; comparados con 0,05, el patrón "
             "es el mismo: 5 A queda justo por debajo y 6 y 7 A no dan evidencia contra la normalidad."),
        21: (f"La prueba central, con el estimador principal. H cero: mu igual al valor de fábrica; H A: distinta. Con "
             f"8 grados de libertad, el valor crítico es {f1(tcrit, 3)}. t cero vale {f1(r1['t0'], 2)} a 5 A, "
             f"{f1(r2['t0'], 2)} a 6 A y {f1(r3['t0'], 2)} a 7 A; los tres superan por mucho el crítico y P es menor que "
             "10 a la menos 6: se rechaza H cero. Los intervalos del 95 % de la diferencia, "
             f"+{f1(r1['IC'][0] - 107)} a +{f1(r1['IC'][1] - 107)}, +{f1(r2['IC'][0] - 76)} a +{f1(r2['IC'][1] - 76)} y "
             f"+{f1(r3['IC'][0] - 54)} a +{f1(r3['IC'][1] - 54)} fs, quedan por fuera de ±10: desviación en los tres. "
             "Se calculó en Python con scipy. En Minitab la ruta equivalente es Estadísticas, Estadísticas básicas, "
             "t de 1 muestra; no mostramos salidas de Minitab porque no se usó."),
        22: ("Quisimos estimar el ancho con las dos formas y aplicar a cada una la misma prueba. El sech² sigue siendo "
             "la forma de referencia para decidir, porque es la del fabricante, con factor 0,65; el gaussiano, con factor "
             "0,7071, se muestra completo al lado. Para el gaussiano hay dos referencias. La primera es el τ₀ de la hoja tal "
             "cual, 107, 76 y 54 fs. La segunda reinterpreta ese τ₀ con la misma forma: τ₀,G es τ₀ por 0,7071 sobre 0,65, es "
             f"decir {f1(tauG['I1'])}, {f1(tauG['I2'])} y {f1(tauG['I3'])} fs. Con la hoja tal cual, t cero va de "
             f"{f1(min(RG[c]['t0'] for c in RG), 1)} a {f1(max(RG[c]['t0'] for c in RG), 1)}; con la referencia "
             f"reinterpretada, de {f1(min(ref2[c]['t0'] for c in ref2), 1)} a {f1(max(ref2[c]['t0'] for c in ref2), 1)}, siempre con 8 grados de "
             f"libertad y P menor que 10 a la menos 6. Los intervalos del 95 % de la diferencia quedan fuera de ±10 fs en los "
             f"seis casos, y la razón medido sobre referencia va de {f1(min(ref2[c]['razon'] for c in ref2), 2)} a "
             f"{f1(max(RG[c]['razon'] for c in RG), 2)}. La decisión es la misma con las dos formas y las dos referencias. "
             "Los cálculos de la referencia reinterpretada se hicieron en Python con scipy a partir de las nueve réplicas "
             "de cada corriente."),
        23: ("Para ver si la conclusión depende del cálculo, repetimos la prueba de dos maneras: con el FWHM por 0,65 "
             "y con Wilcoxon, que no exige normalidad y respalda la normalidad dudosa a 5 A; el ajuste gaussiano tiene su propia "
             "diapositiva, la anterior. Con "
             f"Wilcoxon, las nueve diferencias tienen el mismo signo y P es {f1(wil['I1'].pvalue, 4)}, el menor valor "
             f"posible con n igual a 9. Con el FWHM las medias cambian entre +{f1(min(fwhm_pct), 0)} % y +{f1(max(fwhm_pct), 0)} % "
             "respecto al ajuste sech², pero siempre se rechaza H cero con P muy pequeño y el intervalo queda fuera de "
             "±10 fs. La conclusión es robusta frente al estimador, la forma supuesta y la prueba."),
        24: (f"Con n igual a 9 y la S observada, la potencia para una diferencia de 10 fs es {f1(pot['I1'], 3)} a 5 A, "
             f"{f1(pot['I2'], 3)} a 6 A y {f1(pot['I3'], 3)} a 7 A; las diferencias detectables con potencia 0,90 son "
             f"{f1(r1['delta_det'])}, {f1(r2['delta_det'], 2)} y {f1(r3['delta_det'])} fs. En las tres corrientes la "
             f"precisión supera con mucho la planeada, que partía de {f1(pil['sigma'], 2)} fs: la S observada va de "
             f"{f1(S_min, 2)} a {f1(S_max, 2)} fs. Dicho de otro modo, la prueba habría detectado diferencias de "
             f"{f1(dd_min, 0)} a {f1(dd_max, 0)} fs; la diferencia real es de decenas de femtosegundos. El diseño "
             "cumplió con holgura."),
        25: (f"Dos diagnósticos descriptivos. A la izquierda, el ANOVA de un factor: las medias difieren entre corrientes, "
             f"F cero de {f1(an['F'], 2)} con 2 y 24 grados de libertad y P menor que 0,0001. Las pruebas de "
             f"homogeneidad de varianzas no rechazan la igualdad: Levene P de {f1(lev[1], 3)} y Bartlett P de "
             f"{f1(bart[1], 3)}. A la derecha, el piloto con el mismo montaje: a 7 A coincide con la definitiva dentro "
             f"de 2 fs y a 6 A dentro de {f1(abs(r2['media'] - pilc['I2']['media']), 0)}. A 5 A la definitiva dio "
             f"{f1(r1['media'])} fs, {f1(dif_piloto)} más que el piloto; Welch: t de {f1(welch.statistic, 2)}, "
             f"{f1(dfw, 1)} grados de libertad, P de {f1(welch.pvalue, 4)}. Entre un día y otro el ancho cambió más que "
             "entre réplicas del mismo día."),
        26: (f"En su propio terreno el resultado es inequívoco: en los tres niveles la media difiere de fábrica, con t "
             f"cero de {f1(min(R[c]['t0'] for c in R), 0)} a {f1(max(R[c]['t0'] for c in R), 0)} frente a {f1(tcrit, 2)}, "
             f"y los intervalos empiezan en +{f1(min(R[c]['IC'][0] - R[c]['tau0'] for c in R))} fs, {f1(veces_banda, 0)} "
             "veces la banda de ±10. Ningún supuesto en duda cambia esa lectura. Lo que la prueba no dice es por qué: "
             "H cero compara lo que mide el autocorrelador con lo que midió el fabricante, así que rechazarla significa "
             "que láser más montaje más procedimiento no reproduce el valor de fábrica, no que el láser haya cambiado. "
             "Separarlos exige información que no recogimos, sobre todo el espectro del láser."),
        27: (f"Las razones medido sobre fábrica son {f1(r1['razon'], 2)}, {f1(r2['razon'], 2)} y {f1(r3['razon'], 2)}, "
             "y lo importante es que no son constantes. Entre 5 y 7 A la hoja de fábrica se acorta a la mitad, de 107 a "
             f"54 fs, mientras que lo medido solo baja de {f1(r1['media'])} a {f1(r3['media'])} fs. Un error de escala del eje "
             "de retardo multiplicaría los tres anchos por la misma constante y daría la misma razón en las tres corrientes. "
             f"Si dividiéramos todo entre 2, que es lo que mejor encaja a 5 y 6 A, a 7 A quedarían {f1(fac1['I3']['media'])} fs "
             f"frente a 54: seguirían sobrando {f1(fac1['I3']['media'] - 54)} fs. Además, el factor 2 de 2Δx sobre c lo fija la "
             "geometría del brazo. Por eso descartamos el error de escala como causa principal. Una razón que crece cuando el "
             "pulso es más corto es la firma de un ensanchamiento que depende del pulso: la dispersión del montaje, que "
             f"estimamos en la sección siguiente y explica el {f1(pct(DR, 'sech2')[0], 0)}, {f1(pct(DR, 'sech2')[1], 0)} y "
             f"{f1(pct(DR, 'sech2')[2], 0)} % del ensanche, o el chirp del láser, que solo se separa midiendo el espectro. Una salvedad: "
             f"con los 70 fs de la tabla 4 de la hoja, en lugar de 54, la razón a 7 A sería {f1(r3['media'] / 70, 2)} y el patrón "
             "sería menos claro; por eso también conviene aclarar esa discrepancia con Calmar."),
        28: ("Sea cual sea la causa, el experimento caracteriza la técnica tal como está montada. La repetibilidad dentro "
             f"de una sesión es de {f1(S_min, 2)} a {f1(S_max, 2)} femtosegundos, CV de {f1(cv_rep[0], 1)} a "
             f"{f1(cv_rep[1], 1)} %, con solo 22 lecturas, gracias al ajuste de toda la traza. La forma supuesta pesa más "
             f"que el ruido: el ajuste gaussiano da +{f1(min(gauss_pct), 0)} a +{f1(max(gauss_pct), 0)} % que el sech², y "
             f"el FWHM interpolado da +{f1(min(fwhm_pct), 0)} a +{f1(max(fwhm_pct), 0)} %. Y el cambio de "
             f"{f1(dif_piloto)} fs entre sesiones a 5 A indica que la reproducibilidad entre días, del orden de 15 fs, "
             "domina la incertidumbre del método, no el ruido de lectura. Esa cifra viene de una sola comparación, "
             "piloto frente a definitiva a 5 A."),
        29: ("Aquí presentamos una estimación por cálculo, no una medición: cuánto se ensancha el pulso al pasar por los elementos "
             "del propio autocorrelador antes de llegar al cristal. Hay tres tipos de información y los separamos. Dato de "
             "catálogo: el espesor de 25,4 mm del cubo divisor BS014, el espesor central de 5,3 mm de la lente LA1131-B y las "
             "referencias de los espejos. Cálculo: el GDD de cada vidrio sale de su ecuación de Sellmeier, derivando la fase; "
             f"el cubo da {f1(gdd_cubo, 0)} fs², la lente {f1(gdd_lente, 0)}, el cristal hasta la mitad "
             f"{f1(parte('BBO'), 0)} y 1 m de aire {f1(parte('aire'), 0)}, para un total de {f1(gdd_tot, 0)} fs² por brazo. "
             "Supuesto: los espejos, porque Thorlabs no publica GDD ni del PF10-03-P01 ni del BB1-E03, y del BB1-E03 dice "
             "textualmente que no sirve para aplicaciones ultrarrápidas; entran con cero y, como sensibilidad, con ±300 fs² "
             "por reflexión. La lente también es un supuesto: no sabemos cuál hay en el montaje, elegimos la LA1131-B por ser "
             "la más gruesa de su serie, es decir, una cota superior. Y confirmamos que cada haz atraviesa el cubo una sola vez. "
             "Lo importante: el cubo es casi el 80 % del total, así que lo que no sabemos de los espejos pesa menos que lo que "
             "sabemos del vidrio."),
        30: ("Con ese GDD propagamos numéricamente un pulso sech² y uno gaussiano, calculamos la autocorrelación y el ancho "
             "que reportaría el autocorrelador, incluido el desajuste de velocidades de grupo en el cristal. La dispersión "
             "ensancha más los pulsos cortos: con el mismo GDD, el ensanche real es de "
             f"+{f1(ens('sech2')[0])}, +{f1(ens('sech2')[1])} y +{f1(ens('sech2')[2])} fs con sech², y de "
             f"+{f1(ens('gauss')[0])}, +{f1(ens('gauss')[1])} y +{f1(ens('gauss')[2])} fs con gaussiana, a 5, 6 y 7 A. "
             f"Frente al ensanche medido, explica el {f1(pct(DR, 'sech2')[0], 0)}, {f1(pct(DR, 'sech2')[1], 0)} y "
             f"{f1(pct(DR, 'sech2')[2], 0)} % con sech² y el {f1(pct(DR, 'gauss')[0], 0)}, {f1(pct(DR, 'gauss')[1], 0)} y "
             f"{f1(pct(DR, 'gauss')[2], 0)} % con gaussiana. Aun con +300 fs² por reflexión en los espejos BB1-E03, a 7 A "
             f"llega solo al {f1(pct(DR3, 'sech2')[2], 0)} % y {f1(pct(DR3, 'gauss')[2], 0)} %. Para explicar todo lo medido harían "
             f"falta {f1(inv[0], 0)}, {f1(inv[1], 0)} y {f1(inv[2], 0)} fs² a 5, 6 y 7 A, entre 2 y 6 veces el total estimado, "
             "y un montaje fijo tiene un solo valor. Es una contribución real pero parcial: el resto queda para el chirp "
             "o un cambio real del láser. Todo es cálculo con supuestos, no "
             "medición, y así debe leerse."),
        31: ("La primera dificultad es la confusión del día con la corriente. En el modelo, la observación es mu k más un "
             "efecto de día más el error; como cada corriente va con un solo día, mu k y el día entran sumados. "
             f"Consecuencias: la S de cada corriente, {f1(r1['S'], 2)}, {f1(r2['S'], 2)} y {f1(r3['S'], 2)} fs, es "
             "repetibilidad dentro de una sesión y el error estándar de la prueba es optimista; y el único dato entre "
             f"sesiones, piloto frente a definitiva a 5 A, muestra {f1(dif_piloto)} fs, más que δ. Aun así no amenaza la "
             f"conclusión: el día tendría que aportar {f1(dif_min, 0)} a {f1(dif_max, 0)} fs, varias veces el cambio "
             "observado, y en la misma dirección los tres días. Con el plan balanceado el día habría entrado en S o "
             "como bloque."),
        32: ("Dos dificultades más. Primera, un error de digitación. Al revisar el libro de 6 amperios vimos que la traza "
             f"R03 tenía un R² bajo, {f1(f_mal['r2'], 3)}, y al mirar la lectura de 130 micrómetros encontramos que se había digitado "
             "2,66 por 10 a la menos 6 vatios cuando era 2,66 por 10 a la menos 5: un orden de magnitud de menos. La "
             "corregimos en el libro el 4 de diciembre de 2026 y rehicimos el análisis; con la corrección, R03 da "
             f"{f1(t03['fit_sech']['tau_p'])} fs con R² de {f1(t03['fit_sech']['r2'], 3)}. La figura muestra la traza "
             "antes y después; el antes es un reajuste con la lectura mal digitada. La señal de alarma fue el R², por eso "
             "recomendamos un control de calidad por traza. Segunda, las limitaciones del registro: el barrido a 5 A cubrió "
             "1,8 anchos a la derecha, bajo el mínimo de 2; la hora de fin de R09 se anotó mal; temperatura, humedad, "
             "encendido y potencia media no se registraron; y el patrón a 7 A tiene una discrepancia de 16 fs entre las "
             "tablas 4 y 5."),
        33: (f"Uno: el ancho medido difiere del de fábrica en las tres corrientes, {f1(r1['media'])}, {f1(r2['media'])} y "
             f"{f1(r3['media'])} fs frente a 107, 76 y 54, con t cero de {f1(r1['t0'], 1)}, {f1(r2['t0'], 1)} y "
             f"{f1(r3['t0'], 1)}, P menor que 10 a la menos 6 e intervalos fuera de ±10 fs. Con el ajuste gaussiano las medias son "
             f"{f1(RG['I1']['media'])}, {f1(RG['I2']['media'])} y {f1(RG['I3']['media'])} fs, con t cero de "
             f"{f1(RG['I1']['t0'], 1)}, {f1(RG['I2']['t0'], 1)} y {f1(RG['I3']['t0'], 1)} frente a la hoja, y de "
             f"{f1(ref2['I1']['t0'], 1)}, {f1(ref2['I2']['t0'], 1)} y {f1(ref2['I3']['t0'], 1)} frente a la hoja reinterpretada. "
             "Dos: es robusta frente a "
             f"estimador, forma y Wilcoxon. Tres: el diseño cumplió; detectaría {f1(dd_min, 0)} a {f1(dd_max, 0)} fs. "
             f"Cuatro: repetibilidad de {f1(S_min, 2)} a {f1(S_max, 2)} fs, reproducibilidad entre sesiones del orden de "
             f"15 fs. Cinco: la razón {f1(r1['razon'], 2)}, {f1(r2['razon'], 2)} y {f1(r3['razon'], 2)} no es constante, "
             "crece con el pulso más corto; apunta a dispersión o chirp y no a un error de escala del eje, y "
             f"la estimación por cálculo de la dispersión explica el {f1(pct(DR, 'sech2')[0], 0)}, {f1(pct(DR, 'sech2')[1], 0)} y "
             f"{f1(pct(DR, 'sech2')[2], 0)} % del ensanche con sech²; los datos no separan eso de un cambio real del láser. Seis: el día "
             "confundido con la corriente no altera la decisión, pero las S subestiman la variabilidad."),
        34: ("Siete recomendaciones, en orden de prioridad. Uno: medir el espectro a las tres corrientes y calcular el "
             "producto Δν por τp, que separa el chirp de una pérdida de desempeño del láser. Dos: verificar el eje de retardo "
             "como buena práctica del instrumento, desplazando el brazo una distancia conocida o insertando una lámina de espesor conocido. "
             f"Tres: la estimación del GDD del vidrio ya se hizo por cálculo, unos {f1(gdd_tot, 0)} fs² por brazo; falta confirmar la "
             "lente y los espejos y pedir a Thorlabs la curva de GDD del recubrimiento E03. Cuatro: ejecutar el plan balanceado y registrar encendido, "
             "temperatura y potencia. Cinco: control de calidad por traza, como lo mostró el R² de R03, con R² de al menos 0,99, lectura repetida en "
             "el máximo y barrido de dos anchos a cada lado. Seis: pedir a Calmar que aclare 70 frente a 54 fs a 7 A. "
             "Siete: con el instrumento calibrado, un factorial 2 a la k sobre los factores aquí fijados."),
        35: ("Con esto cerramos. Con un diseño de comparación simple por corriente, 27 trazas y una prueba t por nivel, "
             f"el ancho medido es {f1(r1['razon'], 2)}, {f1(r2['razon'], 2)} y {f1(r3['razon'], 2)} veces el de la hoja de "
             "fábrica, con P menor que 10 a la menos 6, y la conclusión resiste cambios de estimador, de forma y de "
             "prueba. Lo que aún no podemos decir es por qué: medir el "
             "espectro y confirmar lente y espejos lo resolverían. La lista completa de referencias está en el informe. "
             "Gracias, y quedamos atentos a las preguntas."),
    }

    d = Deck(FIGDIR)
    F = d.fig

    # 1 · Portada -----------------------------------------------------------------------------------
    s = d.dark(N[1])
    image(s, F("portada_traza"), 7.0, 1.4, w=5.9)
    text(s, MX, 0.9, 7.0, 0.4, "DISEÑO DE EXPERIMENTOS AVANZADOS · TRABAJO PRÁCTICO", 13, VIOLET_L, HEAD)
    text(s, MX, 1.4, 6.5, 2.0, "¿El láser entrega los pulsos de su hoja de fábrica?", 38, WHITE, HEAD, line_spacing=0.95)
    text(s, MX, 3.75, 6.3, 1.4, "Verificación del ancho de pulso de un láser de femtosegundos con un autocorrelador de "
         "intensidad: comparación simple a 5, 6 y 7 A.", 17, PALE, LIGHT)
    text(s, MX, 5.45, 7.0, 0.9, ["Juan Esteban Rodríguez Ochoa · Sebastián Zapata Henao",
                                 "Profesora: Faviana Gutiérrez Rôa"], 15, WHITE, BODY, space=4)
    text(s, MX, 6.45, 8.0, 0.4, "Universidad Nacional de Colombia · Sede Medellín · 12 de diciembre de 2026", 13,
         RGBColor(0x9A, 0xA4, 0xB5), BODY)

    # 2 · Agenda ------------------------------------------------------------------------------------
    s = d.content("Agenda", "¿Qué vamos a responder y en qué orden?",
                  N[2])
    rect(s, MX, TOP, 12.13, 1.0, RED_T)
    text(s, MX + 0.4, TOP, 11.4, 1.0, "¿El láser sigue entregando, **a cada corriente**, los anchos de pulso de su hoja de "
         "pruebas de fábrica?", 22, INK, anchor=MSO_ANCHOR.MIDDLE)
    pasos = [("1", "Problema", "diapositivas 3–5"), ("2", "Física mínima", "6–9"), ("3", "Justificación del diseño", "10–13"),
             ("4", "Ejecución", "14–16"), ("5", "Resultados", "17–25"), ("6", "Discusión", "26–28"),
             ("7", "Estimaciones adicionales", "29–30"), ("8", "Dificultades", "31–32"),
             ("9", "Conclusiones y recomendaciones", "33–34")]
    for i, (n_, t_, r_) in enumerate(pasos):
        x = MX + (i % 5) * 2.45
        y = TOP + 1.4 + (i // 5) * 1.95
        rect(s, x, y, 2.3, 1.7, VIO_T if i != 4 else RED_T)
        text(s, x + 0.2, y + 0.1, 0.8, 0.7, n_, 30, VIOLET if i != 4 else RED, HEAD)
        text(s, x + 0.2, y + 0.75, 1.95, 0.55, t_, 14, INK, HEAD)
        text(s, x + 0.2, y + 1.35, 1.95, 0.3, r_, 11.5, MUTED)

    # 3 · Láser y hoja de fábrica -------------------------------------------------------------------
    s = d.content("1 · Planteamiento del problema", "¿Qué láser es y qué dice su hoja de pruebas de fábrica?",
                  N[3],
                  "Calmar Laser, hoja de pruebas de fábrica, serie 881139, tabla 5")
    image(s, F("fabrica"), MX, TOP - 0.05, w=6.6)
    table(s, 7.5, TOP, 5.23, [["Nivel", "Corriente", "τ₀ de fábrica", "Potencia"]] +
          [[n_, CUR[c], f"{dias[c]['tau0']:.0f} fs", f"{dias[c]['pot_fabrica_mW']} mW"] for n_, c in
           (("I₁", "I1"), ("I₂", "I2"), ("I₃", "I3"))], [0.9, 1.3, 1.75, 1.28], 15, row_h=0.55)
    chip(s, 7.5, TOP + 2.5, 5.23, 1.1, "Mismo método", "Autocorrelación de segundo armónico, sech², factor 0,65.",
         VIO_T, VIOLET, 14, 14.5)
    chip(s, 7.5, TOP + 3.75, 5.23, 1.1, "Sin tolerancia", "Un valor puntual: no declara incertidumbre ni estabilidad.",
         RED_T, RED, 14, 14.5)

    # 4 · Por qué verificar -------------------------------------------------------------------------
    s = d.content("1 · Planteamiento del problema", "¿Por qué verificar el ancho de pulso antes de estudiar factores?",
                  N[4],
                  "Monmayrant et al. (2010); Sala et al. (1980)")
    cajas = [("Un estudio de factores", "mide **cambios** del ancho de pulso.", VIO_T, VIOLET),
             ("Un sesgo desconocido", "hace que esos cambios **no se puedan interpretar**.", RED_T, RED),
             ("Una sola referencia", "la hoja de pruebas de fábrica del equipo.", GRAY_T, INK)]
    for i, (t_, b_, f_, c_) in enumerate(cajas):
        x = MX + i * 4.12
        chip(s, x, TOP, 3.9, 1.7, t_, b_, f_, c_, 16, 17)
        if i < 2:
            arrow(s, x + 3.93, TOP + 0.85, x + 4.1, TOP + 0.85, MUTED, 2)
    banner(s, TOP + 2.1, "**Primero se verifica.** Si el ancho medido coincide con el de fábrica, el autocorrelador queda "
           "validado; si no, la diferencia orienta hacia el láser o hacia el montaje.", VIO_T, INK, 18, 1.15)
    chip(s, MX, TOP + 3.55, 5.95, 1.35, "Pregunta de ingeniería", "¿El láser sigue en especificación?", GRAY_T, VIOLET, 16, 15)
    chip(s, MX + 6.18, TOP + 3.55, 5.95, 1.35, "Calibración de la técnica", "¿El autocorrelador reproduce la referencia?",
         GRAY_T, VIOLET, 16, 15)

    # 5 · Objetivo ----------------------------------------------------------------------------------
    s = d.content("1 · Planteamiento del problema", "¿Cuál es el objetivo del trabajo?",
                  N[5],
                  "Informe final, objetivos y alcance")
    rect(s, MX, TOP, 12.13, 1.3, RED_T)
    text(s, MX + 0.4, TOP, 11.4, 1.3, "**Objetivo general.** Verificar si el ancho de pulso medido con el autocorrelador "
         "coincide con el de la hoja de fábrica a 5, 6 y 7 A, con un diseño de comparación simple.", 20, INK,
         anchor=MSO_ANCHOR.MIDDLE)
    obj = [("1", "Física de la autocorrelación y paso de la traza al ancho"), ("2", "Número de réplicas con la curva OC y un piloto"),
           ("3", "Medición con procedimiento fijo y ajuste sech²"), ("4", "Supuestos, prueba t e IC frente a ±10 fs"),
           ("5", "Discusión: potencia, limitaciones y explicaciones")]
    for i, (n_, t_) in enumerate(obj):
        x = MX + i * 2.45
        rect(s, x, TOP + 1.65, 2.3, 2.5, VIO_T)
        text(s, x + 0.2, TOP + 1.75, 1.0, 0.7, n_, 32, VIOLET, HEAD)
        text(s, x + 0.2, TOP + 2.55, 1.95, 1.5, t_, 14.5, INK)
    text(s, MX, TOP + 4.4, 12.1, 0.6, "Alcance: no se midió el espectro ni se calibró el eje de retardo de forma independiente.",
         14, MUTED)

    # 6 · Pulso -------------------------------------------------------------------------------------
    s = d.content("2 · Física mínima", "¿Qué es un pulso ultracorto y cómo se define su ancho?",
                  N[6],
                  "Diels y Rudolph (2006), cap. 1; Haus (1975)")
    image(s, F("pulso"), MX, TOP - 0.05, w=6.9)
    equation(s, 7.9, TOP, 4.83, 1.5, ["I(t) ∝ |A(t)|²", "τ_{p} = FWHM [ I(t) ]"], 22)
    bullets(s, 7.9, TOP + 1.8, 4.83, 3.2, [
        "**Ancho de pulso τ_{p}:** ancho a media altura de la **intensidad**.",
        "1 fs = 10^{−15} s.",
        "Láser de fibra con amarre pasivo: forma **sech²**, τ_{p} = 1,7627 t_{0}.",
    ], 16, space=10)

    # 7 · Medirse a sí mismo ------------------------------------------------------------------------
    s = d.content("2 · Física mínima", "¿Por qué el pulso tiene que medirse a sí mismo?",
                  N[7],
                  "Diels y Rudolph (2006), cap. 9; Armstrong (1967)")
    image(s, F("escala"), MX, TOP - 0.05, w=12.1)
    tres = [("Dos copias", "el pulso se divide y una copia se retrasa un tiempo τ."),
            ("Medio no lineal", "responde solo cuando las dos copias coinciden en el tiempo."),
            ("Detector lento", "integra esa respuesta; al barrer τ se obtiene la traza.")]
    for i, (t_, b_) in enumerate(tres):
        chip(s, MX + i * 4.12, TOP + 3.85, 3.9, 1.3, t_, b_, VIO_T, VIOLET, 14, 15.5)

    # 8 · Autocorrelador ----------------------------------------------------------------------------
    s = d.content("2 · Física mínima", "¿Cómo es el autocorrelador y qué es el eje de retardo?",
                  N[8],
                  "Diels y Rudolph (2006), cap. 9; montaje del laboratorio")
    image(s, F("esquema_autocorrelador"), MX, TOP - 0.05, w=7.9)
    equation(s, 8.8, TOP, 3.93, 1.5, ["τ = 2Δx / c", "= 6,6713 fs por µm"], 22)
    bullets(s, 8.8, TOP + 1.8, 3.93, 2.0, [
        "**22 posiciones**, de 0 a 210 µm (0 a 1401 fs).",
        "Paso de **10 µm**, siempre en el mismo sentido.",
    ], 15, space=8)
    chip(s, 8.8, TOP + 3.65, 3.93, 1.35, "Un solo parámetro de calibración", "El factor 2 lo fija la geometría del brazo.",
         GRAY_T, VIOLET, 13.5, 14)

    # 9 · De la traza al ancho ----------------------------------------------------------------------
    s = d.content("2 · Física mínima", "¿Cómo se pasa de la traza al ancho del pulso?",
                  N[9],
                  "Sala, Kenney-Wallace y Hall (1980), tabla II; Diels y Rudolph (2006), tabla 9.1")
    image(s, F("deconv"), MX, TOP - 0.05, w=6.2)
    equation(s, 7.2, TOP, 5.53, 1.6, ["Δτ_{AC} = 1,543 τ_{p}  ⇒  τ_{p} = 0,648 Δτ_{AC}", "fabricante y este trabajo: factor 0,65"],
             19, caption="pulso sech² (gaussiano: τ_{p} = 0,7071 Δτ_{AC})")
    bullets(s, 7.2, TOP + 1.9, 5.53, 3.0, [
        "**Estimador principal:** ajuste de toda la traza (A, B, centro y τ_{p} libres).",
        "**Comprobación:** FWHM × 0,65 interpolado.",
        "La forma supuesta cambia el ancho cerca de **9 %**.",
    ], 15.5, space=9)

    # 10 · Factores ---------------------------------------------------------------------------------
    s = d.content("3 · Justificación del diseño", "¿Qué factores cambian el ancho medido y por qué se fijan?",
                  N[10],
                  "Informe final, sec. 1.6 y 2.1")
    image(s, F("ishikawa"), MX, TOP - 0.05, w=8.3)
    chip(s, 9.2, TOP, 3.53, 2.35, "Se fijan", "Forma y factor del fabricante, calentamiento, programa de análisis, paso de "
         "10 µm y mismo sentido.", GREEN_T, GREEN, 13, 15)
    chip(s, 9.2, TOP + 2.5, 3.53, 1.6, "Error experimental", "Fluctuaciones del láser y ruido de lectura: lo que estiman las "
         "réplicas.", AMBER_T, AMBER, 13, 15)
    banner(s, TOP + 3.65, "Tantos factores, y varios inseparables: estudiarlos ahora no tendría sentido sin un instrumento verificado.",
           VIO_T, INK, 16, 0.85, w=8.3)

    # 11 · Por qué comparación simple ---------------------------------------------------------------
    s = d.content("3 · Justificación del diseño", "¿Por qué una comparación simple por nivel y no un factorial?",
                  N[11],
                  "Montgomery (2004), sec. 2-4.6; Gutiérrez y De la Vara (2008), cap. 2")
    chip(s, MX, TOP, 5.95, 2.3, "Diseño factorial 2^{k}", "Pregunta: ¿cuánto cambia τ_{p} con cada factor? Exige un instrumento "
         "**ya verificado**. Queda como trabajo futuro.", GRAY_T, MUTED, 17, 18)
    chip(s, MX + 6.18, TOP, 5.95, 2.3, "Comparación simple, por nivel", "Pregunta: ¿el ancho medido coincide con el de fábrica? "
         "Una media frente a un valor especificado, σ desconocida: **caso 2** de Montgomery.", VIO_T, VIOLET, 17, 18)
    for i, (t_, b_) in enumerate((("Patrón puntual", "sin varianza: no hay segunda muestra."),
                                  ("Tres niveles", "tres comparaciones independientes."),
                                  ("No es de un factor", "importa cada μ_{k} frente a su τ_{0,k}."))):
        chip(s, MX + i * 4.12, TOP + 2.65, 3.9, 1.6, t_, b_, RED_T, RED, 16, 16.5)

    # 12 · Modelo e hipótesis -----------------------------------------------------------------------
    s = d.content("3 · Justificación del diseño", "¿Cuáles son el modelo, las hipótesis y la regla de decisión?",
                  N[12],
                  "Montgomery (2004), ec. 2-37 y 2-38; Gutiérrez y De la Vara (2008), ec. 2.8")
    equation(s, MX, TOP, 6.3, 1.2, ["y_{kj} = μ_{k} + ε_{kj}", "ε_{kj} ~ NID(0, σ_{k}²) · k = 1, 2, 3 · j = 1, …, n"], 19)
    table(s, MX, TOP + 1.45, 6.3, [["Corriente", "H_{0}", "H_{A}", "Regla (n = 9)"]] +
          [[CUR[c], f"μ = {dias[c]['tau0']:.0f} fs", f"μ ≠ {dias[c]['tau0']:.0f} fs", f"|t_{{0}}| > {f1(tcrit, 3)}"] for c in R],
          [1.2, 1.6, 1.6, 1.9], 15, row_h=0.55)
    text(s, MX, TOP + 3.85, 6.3, 0.8, "α = 0,05 · dos colas: τ₀ es un valor **medido** de este láser, no un máximo.", 14, MUTED)
    equation(s, 7.2, TOP, 5.53, 1.2, ["t_{0} = (ȳ − τ_{0}) / (S/√n)  ~  t_{n−1}"], 21, RED_T)
    text(s, 7.2, TOP + 1.45, 5.53, 0.4, "DECISIÓN PRÁCTICA: IC 95 % DE μ − τ₀ FRENTE A ±10 fs", 11.5, MUTED, HEAD)
    for i, (t_, b_, f_, c_) in enumerate((("Dentro de la banda", "conforme", GREEN_T, GREEN), ("Cruza el límite", "no concluyente", AMBER_T, AMBER),
                                          ("Fuera de la banda", "desviación", RED_T, RED))):
        chip(s, 7.2, TOP + 1.9 + i * 1.0, 5.53, 0.9, t_ + " → " + b_, "", f_, c_, 14, 16)

    # 13 · Réplicas ---------------------------------------------------------------------------------
    s = d.content("3 · Justificación del diseño", "¿Cuántas réplicas hacen falta? ¿De dónde sale n = 9?",
                  N[13],
                  "Montgomery (2004), sec. 2-4.2; informe del piloto, 24 oct 2026")
    image(s, F("potencia_n"), MX, TOP - 0.05, w=7.3)
    for i, (big, lab, col) in enumerate(((f"σ = {f1(pil['sigma'], 2)} fs", f"{f1(pil['factor'], 3)} × S mayor del piloto ({f1(pil['S_max'], 2)} fs)", VIOLET),
                                         ("δ = 10 fs", "diferencia que importa detectar", RED),
                                         (f"n = {pil['n']} → 9", f"potencia {f1(pil['potencia_n'], 2)} con {pil['n']}; {f1(pot9, 2)} con 9", INK))):
        stat(s, 8.7, TOP + i * 1.5, 4.0, big, lab, col, 26)
    text(s, MX, TOP + 4.4, 8.5, 0.9, ["α = 0,05 · dos colas · potencia 0,90 · t no central.",
                                      f"Con n = 9, la menor diferencia detectable es {f1(pil['delta_det']['9'], 1)} fs."],
         15, MUTED, space=6)

    # 14 · Equipo y variable ------------------------------------------------------------------------
    s = d.content("4 · Ejecución", "¿Con qué equipo se midió y qué es una réplica?",
                  N[14],
                  "Informe final, sec. 2.1 y 2.2")
    table(s, MX, TOP, 7.3, [["Elemento", "Descripción"],
                            ["Láser", "Calmar Carmel CFL-05RFF · 780 nm · 50 MHz · 0 a 7,12 A"],
                            ["Patrón τ₀", "Hoja de fábrica, tabla 5: 107, 76 y 54 fs"],
                            ["Autocorrelador", "Michelson con retrorreflector en micrómetro (10 µm)"],
                            ["Eje de retardo", "τ = 2Δx/c · 22 posiciones, 0 a 210 µm"],
                            ["Respuesta", "τ_{p} (fs): ajuste sech² de toda la traza"],
                            ["Análisis", "Excel (cálculo fijo) y Python (scipy)"]],
          [1.9, 5.4], 13.5, row_h=0.62)
    chip(s, 8.2, TOP, 4.53, 1.2, "Unidad experimental", "Una traza completa: 22 lecturas a corriente fija.", VIO_T, VIOLET, 13.5, 15)
    chip(s, 8.2, TOP + 1.4, 4.53, 1.55, "Réplica", "Traza **nueva e independiente**: corriente fijada de nuevo y barrido desde el "
         "extremo. Dos lecturas del mismo barrido no lo son.", RED_T, RED, 13.5, 15)
    chip(s, 8.2, TOP + 3.15, 4.53, 1.2, "Respuesta", "τ_{p} en fs, con el método del fabricante.", GRAY_T, INK, 13.5, 15)

    # 15 · Procedimiento ----------------------------------------------------------------------------
    s = d.content("4 · Ejecución", "¿Cómo se midió cada traza?",
                  N[15],
                  "Informe final, sec. 2.5")
    pasos = [("1", "Estabilizar", "Encender el láser; fijar la corriente y esperar 5 min si cambió."),
             ("2", "Posición inicial", "Micrómetro más allá del extremo; avanzar siempre en el mismo sentido."),
             ("3", "Leer", "22 posiciones (0 a 210 µm): potencia del segundo armónico, en W."),
             ("4", "Registrar", "Hora de inicio y de fin. Se descarta solo por causa anotada al tomarla."),
             ("5", "Repetir", "Hasta completar las 9 réplicas de la corriente."),
             ("6", "Analizar", "Programa fijo: fondo, normalización, FWHM y ajuste sech² y gaussiano.")]
    for i, (n_, t_, b_) in enumerate(pasos):
        x = MX + (i % 3) * 4.12
        y = TOP + (i // 3) * 2.45
        rect(s, x, y, 3.9, 2.25, VIO_T if i != 3 else RED_T)
        text(s, x + 0.25, y + 0.12, 0.8, 0.7, n_, 30, VIOLET if i != 3 else RED, HEAD)
        text(s, x + 1.0, y + 0.22, 2.7, 0.5, t_, 17, INK, HEAD)
        text(s, x + 0.25, y + 0.95, 3.4, 1.25, b_, 14, INK)

    # 16 · Plan previsto y ejecutado ----------------------------------------------------------------
    filas = []
    for c in ("I1", "I2", "I3"):
        dd = dias[c]
        fin = dd["ultima_fin"] + ("*" if c == "I2" else "")
        filas.append([CUR[c], fecha_corta(dd["fecha"]), f"{dd['primera']}–{fin}", f1(dd["duracion_media"], 1), f"{dd['n_validas']} de 9"])
    s = d.content("4 · Ejecución", "¿Qué se planeó y qué se ejecutó?",
                  N[16],
                  "Informe final, sec. 2.6")
    image(s, F("plan"), MX, TOP - 0.05, w=7.0)
    table(s, 7.9, TOP, 4.83, [["Nivel", "Fecha", "Horario", "min/traza", "Válidas"]] + filas,
          [0.75, 1.15, 1.4, 0.8, 0.73], 12.5, row_h=0.55)
    text(s, 7.9, TOP + 2.3, 4.83, 0.5, "* hora de fin de R09 mal anotada (igual a la de inicio).", 11.5, MUTED)
    banner(s, TOP + 3.65, "**Día confundido con corriente.** Lo que cambie entre días no se separa del efecto de la corriente.",
           RED_T, INK, 16.5, 1.1)

    # 17 · Trazas -----------------------------------------------------------------------------------
    s = d.content("5 · Resultados", "¿Cómo se ven las trazas medidas?",
                  N[17],
                  "Informe final, sec. 3.1")
    image(s, F("trazas"), MX, TOP - 0.05, w=12.1)
    stat(s, MX, TOP + 3.55, 3.8, "27 trazas", "9 por corriente, 22 lecturas cada una; todas válidas", INK, 28)
    stat(s, MX + 4.2, TOP + 3.55, 3.8, f"R² ≥ {f1(r2_min, 3)}", f"en las {n_r2} trazas (ajuste sech²)", GREEN, 28)
    stat(s, MX + 8.4, TOP + 3.55, 3.7, "5 A: 1,8 anchos", "a la derecha del pico; mínimo del protocolo: 2", AMBER, 28)

    # 18 · Resumen por corriente --------------------------------------------------------------------
    s = d.content("5 · Resultados", "¿Cuánto vale la media y qué tan dispersas son las réplicas?",
                  N[18],
                  "Informe final, sec. 3.2")
    table(s, MX, TOP, 7.2, [["Nivel", "n", "ȳ sech²", "S", "CV (%)", "EE", "τ₀", "ȳ gauss."]] +
          [[CUR[c], "9", f"{f1(R[c]['media'], 2)} fs", f"{f1(R[c]['S'], 2)} fs", f1(R[c]["CV"], 2), f"{f1(R[c]['EE'], 2)} fs",
            f"{R[c]['tau0']:.0f} fs", f"{f1(RG[c]['media'], 2)} fs"] for c in R], [0.8, 0.4, 1.2, 0.95, 0.85, 0.9, 0.8, 1.3], 13, row_h=0.6)
    stat(s, MX, TOP + 2.8, 3.4, f"CV de {f1(cv_rep[0], 2)} a {f1(cv_rep[1], 2)} %", "en las tres corrientes: repetibilidad alta", GREEN, 24)
    stat(s, MX + 3.7, TOP + 2.8, 3.4, f"S de {f1(S_min, 2)} a {f1(S_max, 2)} fs", "dispersión entre las 9 réplicas", INK, 24)
    text(s, MX, TOP + 4.3, 7.2, 0.5, "Razón ȳ/τ₀ (sech²): " + " · ".join(f"{CUR[c]} = {f1(R[c]['razon'], 2)}" for c in R), 15.5, INK, HEAD)
    image(s, F("puntos"), 8.1, TOP - 0.05, w=4.65)

    # 19 · Independencia ----------------------------------------------------------------------------
    s = d.content("5 · Resultados · supuestos", "¿Son independientes las réplicas?",
                  N[19],
                  "Informe final, sec. 3.3.1")
    image(s, F("residuos"), MX, TOP - 0.05, w=7.8)
    text(s, 8.7, TOP - 0.05, 4.03, 0.4, "PRUEBA ANALÍTICA: DURBIN-WATSON", 11.5, MUTED, HEAD)
    table(s, 8.7, TOP + 0.4, 4.03, [["Corriente", "d"]] + [[CUR[c], f1(R[c]["DW"], 2)] for c in R] +
          [["Conjunto (27)", f1(glob["DW_global"], 2)]], [2.4, 1.63], 15, row_h=0.55)
    chip(s, 8.7, TOP + 3.3, 4.03, 1.55, "Lectura", "Valores cercanos a 2: sin autocorrelación de primer orden. Orden entre "
         "corrientes no sorteado.", GRAY_T, VIOLET, 13, 15)

    # 20 · Normalidad -------------------------------------------------------------------------------
    s = d.content("5 · Resultados · supuestos", "¿Son normales los anchos de pulso de cada corriente?",
                  N[20],
                  "Informe final, sec. 3.3.2")
    image(s, F("normal"), MX, TOP - 0.1, w=12.1)
    concl = {"I1": "dudosa: agrupamiento; respaldo con Wilcoxon", "I2": "se cumple",
             "I3": "se cumple"}
    table(s, MX, TOP + 3.35, 12.13, [["Corriente", "Shapiro-Wilk W", "Valor P", "Anderson-Darling A²", "Valor P aprox.", "SW P (gauss.)", "Conclusión"]] +
          [[CUR[c], f1(R[c]["shapiro_W"], 3), pv(R[c]["shapiro_P"]), f1(R[c]["AD_A2"], 3), pv(R[c]["AD_P"]),
            f"{pv(RG[c]['shapiro_P'])} {'< 0,05' if RG[c]['shapiro_P'] < 0.05 else '> 0,05'}", concl[c]] for c in R],
          [1.0, 1.5, 0.9, 1.7, 1.35, 1.7, 3.98], 12, row_h=0.42)

    # 21 · Prueba t ---------------------------------------------------------------------------------
    s = d.content("5 · Resultados · prueba t", "¿Qué dice la prueba t de una muestra en cada corriente?",
                  N[21],
                  "Informe final, sec. 3.4; Montgomery (2004), ec. 2-37")
    table(s, MX, TOP, 12.13, [["Nivel", "H_{0}", "ȳ (fs)", "S (fs)", "t_{0}", "gl", "t crítico", "P", "IC 95 % de μ − τ_{0} (fs)", "Decisión"]] +
          [[CUR[c], f"μ = {R[c]['tau0']:.0f}", f1(R[c]["media"], 2), f1(R[c]["S"], 2), f1(R[c]["t0"], 2), str(R[c]["gl"]),
            f1(R[c]["t_crit"], 3), pv(R[c]["P"]), f"+{f1(R[c]['IC'][0] - R[c]['tau0'])} a +{f1(R[c]['IC'][1] - R[c]['tau0'])}",
            "Rechaza H_{0}: desviación"] for c in R],
          [0.8, 1.1, 1.0, 0.9, 0.9, 0.5, 1.1, 1.2, 2.35, 2.28], 12, row_h=0.55)
    image(s, F("ic_diferencia"), MX, TOP + 2.35, w=12.1)

    # 22 · ¿Y si fuera gaussiano? -------------------------------------------------------------------
    def decide_g(rr):
        lo, hi = rr["IC"]
        return "Rechaza H_{0}: desviación" if rr["P"] < 0.05 and (hi < -10 or lo > 10) else "Revisar"
    filas_g = []
    for c in R:
        filas_g.append([CUR[c], f"hoja: τ₀ = {RG[c]['tau0']:.0f}", f1(RG[c]["media"], 2), f1(RG[c]["S"], 2), f1(RG[c]["t0"], 1), sci(RG[c]["P"]),
                        f"+{f1(RG[c]['IC'][0] - RG[c]['tau0'])} a +{f1(RG[c]['IC'][1] - RG[c]['tau0'])}",
                        "Rechaza H_{0}: desviación" if RG[c]["rechaza"] and RG[c]["IC"][0] - RG[c]["tau0"] > 10 else "Revisar"])
        rr = ref2[c]
        filas_g.append(["", f"reinterpretada: τ₀,G = {f1(tauG[c])}", f1(rr["media"], 2), f1(rr["S"], 2), f1(rr["t0"], 1), sci(rr["P"]),
                        f"+{f1(rr['IC'][0])} a +{f1(rr['IC'][1])}", decide_g(rr)])
    t0_all = [x["t0"] for x in list(RG.values()) + list(ref2.values())]
    raz_all = [RG[c]["razon"] for c in RG] + [ref2[c]["razon"] for c in ref2]
    assert all(r["rechaza"] for r in RG.values()) and all(x["P"] < 0.05 for x in ref2.values())
    s = d.content("5 · Resultados · prueba t", "¿Y si el pulso fuera gaussiano? ¿Cambia la prueba?",
                  N[22],
                  "Informe final, sec. 3.5; factores 0,65 (sech²) y 0,7071 (gaussiano)")
    table(s, MX, TOP, 12.13, [["Nivel", "Referencia", "ȳ (fs)", "S (fs)", "t_{0}", "Valor P", "IC 95 % de μ − τ_{ref} (fs)", "Decisión"]] + filas_g,
          [0.8, 3.0, 0.95, 0.85, 0.85, 1.35, 2.0, 2.33], 12, row_h=0.5)
    banner(s, TOP + 3.65, f"**La decisión es la misma con las dos formas y las dos referencias:** t₀ de {f1(min(t0_all), 1)} a {f1(max(t0_all), 1)} "
           f"(8 gl), razón ȳ/referencia de {f1(min(raz_all), 2)} a {f1(max(raz_all), 2)}, IC fuera de ±10 fs.", GREEN_T, INK, 17, 0.95)
    text(s, MX, TOP + 4.75, 12.13, 0.4, "El sech² (factor 0,65, el del fabricante) sigue siendo la forma de referencia para decidir.", 13, MUTED)

    # 23 · Sensibilidad -----------------------------------------------------------------------------
    def celda(rr, c):
        return f"{f1(rr[c]['media'], 1)} fs · P = {sci(rr[c]['P'])}"
    filas = [["Ajuste sech² (principal)"] + [celda(R, c) for c in R],
             ["FWHM × 0,65 (Excel)"] + [celda(RF, c) for c in R],
             ["Wilcoxon (sech²)"] + [f"W = {wil[c].statistic:.0f} · P = {f1(wil[c].pvalue, 4)}" for c in R]]
    s = d.content("5 · Resultados · sensibilidad", "¿Cambia la decisión si cambia el método de cálculo?",
                  N[23],
                  "Informe final, sec. 3.5")
    table(s, MX, TOP, 12.13, [["Análisis", "5 A", "6 A", "7 A"]] + filas, [2.9, 3.07, 3.08, 3.08], 13, row_h=0.62)
    chip(s, MX, TOP + 3.0, 5.95, 1.3, "Wilcoxon, respaldo a 5 A", "No exige normalidad: respalda la normalidad dudosa "
         "a 5 A (P = 0,025).", GRAY_T, VIOLET, 14, 15)
    chip(s, MX + 6.18, TOP + 3.0, 5.95, 1.3, "Misma decisión en todos", "Rechaza H₀ y el IC queda fuera de ±10 fs con cada método y con la forma gaussiana (diapositiva anterior).",
         GREEN_T, GREEN, 14, 15)

    # 24 · Potencia ---------------------------------------------------------------------------------
    s = d.content("5 · Resultados · potencia", "¿Qué potencia tuvo la prueba y qué diferencia habría detectado?",
                  N[24],
                  "Informe final, sec. 3.6; Montgomery (2004), sec. 2-4.2")
    image(s, F("potencia"), MX, TOP - 0.05, w=6.8)
    table(s, 7.7, TOP, 5.03, [["Corriente", "S (fs)", "Potencia (δ = 10 fs)", "δ detectable (fs)"]] +
          [[CUR[c], f1(R[c]["S"], 2), f1(pot[c], 3), f1(R[c]["delta_det"], 1)] for c in R],
          [1.1, 1.0, 1.65, 1.28], 13.5, row_h=0.65)
    chip(s, 7.7, TOP + 2.85, 5.03, 1.65, "Precisión lograda", f"S de {f1(S_min, 2)} a {f1(S_max, 2)} fs: la prueba habría "
         f"detectado {f1(dd_min, 1)} a {f1(dd_max, 1)} fs; la diferencia observada es de {f1(dif_min, 0)} a {f1(dif_max, 0)} fs.",
         GREEN_T, GREEN, 13.5, 15)

    # 25 · ANOVA y piloto ---------------------------------------------------------------------------
    s = d.content("5 · Resultados · diagnóstico", "¿Qué muestran las comparaciones entre corrientes y con el piloto?",
                  N[25],
                  "Informe final, sec. 3.7 y 3.8")
    text(s, MX, TOP - 0.1, 6.2, 0.4, "ANOVA DE UN FACTOR (DIAGNÓSTICO DESCRIPTIVO)", 11.5, MUTED, HEAD)
    table(s, MX, TOP + 0.3, 6.2, [["SV", "SS", "DF", "MS", "F₀", "P-Value"],
                                  ["Corriente", f1(an["SSB"], 1), "2", f1(an["SSB"] / 2, 1), f1(an["F"], 2), "< 0,0001"],
                                  ["Error", f1(an["SSW"], 1), "24", f1(an["SSW"] / 24, 2), "", ""],
                                  ["Total", f1(an["SSB"] + an["SSW"], 1), "26", "", "", ""]],
          [1.3, 1.1, 0.6, 1.1, 0.95, 1.15], 13, row_h=0.5)
    text(s, MX, TOP + 2.5, 6.2, 1.2, [f"Levene (mediana): P = {f1(lev[1], 3)}", f"Bartlett: P = {f1(bart[1], 3)}",
                                      "No rechazan la igualdad de varianzas."], 14, INK, space=4)
    chip(s, MX, TOP + 3.7, 6.2, 1.3, "Piloto frente a definitiva, 5 A", f"Welch: t = {f1(welch.statistic, 2)}, {f1(dfw, 1)} gl, "
         f"P = {f1(welch.pvalue, 4)}; diferencia {f1(dif_piloto)} fs.", RED_T, RED, 13.5, 15)
    image(s, F("piloto"), 7.2, TOP - 0.05, w=5.5)
    text(s, 7.2, TOP + 3.3, 5.5, 1.5, [f"Piloto: {f1(pilc['I1']['media'])} fs a 5 A (n = 5), {f1(pilc['I2']['media'])} fs a 6 A (n = 1), "
                                       f"{f1(pilc['I3']['media'])} fs a 7 A (n = 2).",
                                       "Entre días cambia más que entre réplicas del mismo día."], 13.5, INK, space=6)

    # 26 · Qué responde ----------------------------------------------------------------------------
    s = d.content("6 · Discusión", "¿Qué responde la prueba y qué no?",
                  N[26],
                  "Informe final, sec. 4.1")
    chip(s, MX, TOP, 5.95, 3.2, "Sí responde", "", GREEN_T, GREEN, 15, 19)
    bullets(s, MX + 0.25, TOP + 0.75, 5.45, 2.9, [
        f"Los tres niveles difieren de fábrica: |t₀| de {f1(min(R[c]['t0'] for c in R), 0)} a {f1(max(R[c]['t0'] for c in R), 0)} frente a {f1(tcrit, 3)}.",
        f"IC de la diferencia desde +{f1(min(R[c]['IC'][0] - R[c]['tau0'] for c in R))} fs: fuera de ±10 fs.",
        "Misma decisión con Wilcoxon, otro estimador y otra forma de pulso.",
    ], 16, marker=GREEN, space=10)
    chip(s, MX + 6.18, TOP, 5.95, 3.2, "No responde", "", RED_T, RED, 15, 19)
    bullets(s, MX + 6.43, TOP + 0.75, 5.45, 2.9, [
        "**Por qué** difiere.",
        "H₀ compara **láser + montaje + procedimiento** con la hoja de fábrica.",
        "Rechazarla **no prueba** que el láser haya cambiado.",
    ], 16, marker=RED, space=10)
    banner(s, TOP + 3.55, "Separar láser y montaje exige información que el experimento no recogió: sobre todo el espectro del láser.",
           VIO_T, INK, 16, 0.85)

    # 27 · Razón ≈ 2 --------------------------------------------------------------------------------
    s = d.content("6 · Discusión", "¿Qué dice la razón medido/fábrica?",
                  N[27],
                  "Informe final, sec. 4.3")
    image(s, F("razon"), MX, TOP - 0.05, w=5.6)
    text(s, 6.6, TOP - 0.1, 6.1, 0.4, "LA RAZÓN NO ES CONSTANTE", 11, MUTED, HEAD)
    table(s, 6.6, TOP + 0.3, 6.13, [["Nivel", "τ₀ fábrica (fs)", "ȳ medido (fs)", "ȳ/τ₀"]] +
          [[CUR[c], f1(R[c]["tau0"], 0), f1(R[c]["media"]), f1(R[c]["razon"], 2)] for c in R],
          [0.9, 1.75, 1.75, 1.73], 13, row_h=0.55)
    chip(s, 6.6, TOP + 2.6, 6.13, 1.2, "Un error de escala daría la misma razón",
         f"Con todo ÷ 2, a 7 A seguirían sobrando {f1(fac1['I3']['media'] - 54)} fs; el factor 2 lo fija la geometría.",
         GRAY_T, VIOLET, 13, 14.5)
    chip(s, 6.6, TOP + 3.9, 6.13, 1.2, "Crece con el pulso más corto",
         f"Firma de dispersión (estimada: {f1(pct(DR, 'sech2')[0], 0)} / {f1(pct(DR, 'sech2')[1], 0)} / {f1(pct(DR, 'sech2')[2], 0)} %) o de chirp; se separa con el espectro.",
         AMBER_T, AMBER, 13, 14.5)

    # 28 · Lo que sí establece ----------------------------------------------------------------------
    s = d.content("6 · Discusión", "¿Qué sí establece el experimento sobre la técnica?",
                  N[28],
                  "Informe final, sec. 4.4")
    est = [(f"{f1(S_min, 2)} a {f1(S_max, 2)} fs", f"repetibilidad dentro de una sesión (CV de {f1(cv_rep[0], 1)} a {f1(cv_rep[1], 1)} %)", GREEN),
           (f"≈ {f1(dif_piloto, 0)} fs", "cambio entre sesiones a 5 A (piloto frente a definitiva): domina la incertidumbre", RED),
           (f"+{f1(min(gauss_pct), 0)} a +{f1(max(gauss_pct), 0)} %", "ancho con la forma gaussiana frente a sech²: la forma pesa más que el ruido", VIOLET),
           (f"+{f1(min(fwhm_pct), 0)} a +{f1(max(fwhm_pct), 0)} %", "ancho con el FWHM interpolado frente al ajuste sech²: sesgo sistemático", AMBER)]
    for i, (big, lab, col) in enumerate(est):
        x = MX + (i % 2) * 6.18
        y = TOP + (i // 2) * 2.3
        rect(s, x, y, 5.95, 2.05, GRAY_T)
        text(s, x + 0.3, y + 0.15, 5.4, 0.9, big, 34, col, HEAD)
        text(s, x + 0.3, y + 1.1, 5.4, 0.9, lab, 14.5, INK)

    # 29 · Presupuesto de dispersión ---------------------------------------------------------------
    s = d.content("7 · Estimaciones adicionales", "¿Cuánta dispersión acumula el pulso antes de llegar al cristal?",
                  N[29],
                  "Estimación por cálculo, 9 dic 2026; catálogos de Thorlabs y EKSMA")
    tot = gdd_tot
    filas_d = [["Elemento (brazo de 2 espejos)", "Origen", "GDD (fs²)"],
               ["Cubo BS014, 25,4 mm de N-BK7", "catálogo + cálculo", f1(gdd_cubo, 0)],
               ["Lente LA1131-B, 5,3 mm (supuesta)", "supuesto + cálculo", f1(gdd_lente, 0)],
               ["Cristal BBO, hasta la mitad", "cálculo", f1(parte("BBO"), 0)],
               ["Aire, 1 m", "cálculo (longitud supuesta)", f1(parte("aire"), 0)],
               ["Espejos PF10-03-P01 y BB1-E03", "supuesto: 0 (sin dato)", f1(parte("2 espejos de plata") + parte("2 espejos BB1"), 0)],
               ["Total por brazo", "", f1(tot, 0)]]
    table(s, MX, TOP, 7.4, filas_d, [3.5, 2.7, 1.2], 13, row_h=0.5)
    stat(s, MX, TOP + 3.8, 3.4, f"{f1(100 * gdd_cubo / tot, 0)} % del total", "lo pone el cubo divisor", INK, 24)
    stat(s, MX + 3.8, TOP + 3.8, 3.6, "Cálculo, no medición", "GDD = GVD · espesor (Sellmeier)", VIOLET, 24)
    chip(s, 8.3, TOP, 4.43, 4.5, "Supuestos", "", AMBER_T, AMBER, 13, 16)
    bullets(s, 8.55, TOP + 0.6, 3.95, 4.1, [
        "Espejos **PF10-03-P01** y **BB1-E03**: sin GDD publicado.",
        "La lente es **supuesta** (LA1131-B, la más gruesa de su serie).",
        "Cada haz atraviesa el cubo **una sola vez**.",
        "Aire: 1 m, sin confirmar; el láser sale sin chirp.",
    ], 15, space=12, marker=AMBER)

    # 30 · Cuánto explica -----------------------------------------------------------------------------
    s = d.content("7 · Estimaciones adicionales", "¿Cuánto del ensanche medido explica el autocorrelador?",
                  N[30],
                  "Estimación por cálculo, 9 dic 2026; análisis de las 27 trazas")
    image(s, F("dispersion"), MX, TOP - 0.1, w=12.1)
    banner(s, TOP + 3.75, f"**La dispersión explica el {' / '.join(f1(x, 0) for x in pct(DR, 'sech2'))} % (sech²) y el "
           f"{' / '.join(f1(x, 0) for x in pct(DR, 'gauss'))} % (gaussiana) del ensanche medido.** Aun con +300 fs² por espejo, a 7 A no pasa de "
           f"{f1(pct(DR3, 'sech2')[2], 0)}–{f1(pct(DR3, 'gauss')[2], 0)} %: es una contribución real pero parcial.", AMBER_T, INK, 16, 1.0)

    # 31 · Dificultad 1: confusión ------------------------------------------------------------------
    s = d.content("8 · Dificultades de la experimentación", "¿Qué pasó al medir una corriente por día?",
                  N[31],
                  "Montgomery (2004), secs. 2-5 y 4-1; informe final, sec. 4.2")
    equation(s, MX, TOP, 6.3, 1.2, ["y_{kj} = μ_{k} + β_{día(k)} + ε_{kj}"], 22, RED_T,
             caption="cada k va con un solo día: μ_{k} y β_{día(k)} entran sumados")
    bullets(s, MX, TOP + 1.5, 6.3, 3.5, [
        "**S por corriente** = repetibilidad dentro de la sesión, no entre sesiones: el EE de la prueba es optimista.",
        f"Entre piloto y definitiva a 5 A: **{f1(dif_piloto)} fs**, mayor que δ = 10 fs.",
        "El día **no se puede tratar como bloque**.",
    ], 15, space=10)
    chip(s, 7.2, TOP, 5.53, 2.4, "No cambia la decisión", f"El día tendría que aportar {f1(dif_min, 0)} a {f1(dif_max, 0)} fs, "
         f"frente a los {f1(dif_piloto)} fs observados entre sesiones, y en la misma dirección los tres días.", GREEN_T, GREEN, 14.5, 16)
    chip(s, 7.2, TOP + 2.6, 5.53, 2.3, "Sí limita la precisión", "Las S de cada corriente son cotas inferiores de la "
         "variabilidad del método. El plan balanceado lo evita.", AMBER_T, AMBER, 14.5, 16)

    # 32 · Dificultad 2: R03 y otras ----------------------------------------------------------------
    s = d.content("8 · Dificultades de la experimentación", "¿Qué otras dificultades tuvo la experimentación?",
                  N[32],
                  "Informe final, sec. 3.1 y 4.5")
    text(s, MX, TOP - 0.1, 7.3, 0.4, "TRAZA R03 (6 A): LECTURA DE 130 µm MAL DIGITADA", 11.5, MUTED, HEAD)
    image(s, F("r03_antes_despues"), MX, TOP + 0.3, w=7.3)
    chip(s, MX, TOP + 3.7, 7.3, 1.3, "La señal de alarma fue el R²",
         f"Digitada con un orden de magnitud de menos; se corrigió en el libro el 4 de dic. de 2026 y se rehízo el análisis. "
         f"R² de R03: {f1(f_mal['r2'], 3)} antes, {f1(t03['fit_sech']['r2'], 3)} después.", RED_T, RED, 12.5, 14.5)
    text(s, 8.2, TOP - 0.1, 4.5, 0.4, "OTRAS LIMITACIONES DECLARADAS", 11.5, MUTED, HEAD)
    bullets(s, 8.2, TOP + 0.3, 4.53, 4.7, [
        "Barrido a 5 A: **1,8 anchos** a la derecha del pico (mínimo del protocolo: 2).",
        "Hora de fin de R09 (6 A) anotada igual a la de inicio.",
        "Temperatura, humedad, hora de encendido y potencia media **sin registrar**.",
        "Patrón a 7 A: **70 fs** en la tabla 4 y **54 fs** en la tabla 5 de la misma hoja (16 fs).",
    ], 13.5, space=10, marker=AMBER)

    # 33 · Conclusiones -----------------------------------------------------------------------------
    s = d.content("9 · Conclusiones", "¿Qué concluimos?",
                  N[33],
                  "Informe final, conclusiones")
    cc = [("1", "Difiere en los tres niveles", f"{f1(r1['media'])} / {f1(r2['media'])} / {f1(r3['media'])} fs frente a 107 / 76 / 54 fs; "
           f"t₀ = {f1(r1['t0'], 1)} / {f1(r2['t0'], 1)} / {f1(r3['t0'], 1)} (8 gl). Gaussiana: {f1(RG['I1']['media'])} / {f1(RG['I2']['media'])} / "
           f"{f1(RG['I3']['media'])} fs, t₀ = {f1(RG['I1']['t0'], 1)} / {f1(RG['I2']['t0'], 1)} / {f1(RG['I3']['t0'], 1)}. P < 10^{{−6}}; IC fuera de ±10 fs."),
          ("2", "Robusta", "Igual con FWHM × 0,65, forma gaussiana (con sus dos referencias) y Wilcoxon."),
          ("3", "El diseño cumplió", f"n = 9 detectaría {f1(dd_min, 1)} a {f1(dd_max, 1)} fs; la diferencia observada es de {f1(dif_min, 0)} a {f1(dif_max, 0)} fs."),
          ("4", "Repetibilidad y reproducibilidad", f"{f1(S_min, 2)} a {f1(S_max, 2)} fs dentro de una sesión; ≈ 15 fs entre sesiones (piloto)."),
          ("5", "Razón medida / fábrica", f"{f1(r1['razon'], 2)} / {f1(r2['razon'], 2)} / {f1(r3['razon'], 2)}: crece con el pulso más corto, no es un error "
           f"de escala; la dispersión estimada explica el {f1(pct(DR, 'sech2')[0], 0)} / {f1(pct(DR, 'sech2')[1], 0)} / {f1(pct(DR, 'sech2')[2], 0)} % del ensanche."),
          ("6", "Día confundido con corriente", "No altera la decisión; las S subestiman la variabilidad del método.")]
    for i, (n_, t_, b_) in enumerate(cc):
        x = MX + (i % 3) * 4.12
        y = TOP + (i // 3) * 2.5
        rect(s, x, y, 3.9, 2.3, VIO_T if i != 0 else RED_T)
        text(s, x + 0.2, y + 0.1, 0.6, 0.6, n_, 26, VIOLET if i != 0 else RED, HEAD)
        text(s, x + 0.8, y + 0.2, 2.95, 0.6, t_, 14, INK, HEAD)
        text(s, x + 0.2, y + 0.9, 3.5, 1.4, b_, 14, INK)

    # 34 · Recomendaciones --------------------------------------------------------------------------
    s = d.content("9 · Recomendaciones", "¿Qué recomendamos hacer a continuación?",
                  N[34],
                  "Informe final, recomendaciones; Diels y Rudolph (2006), fig. 9.6")
    rr = [("Medir el espectro a 5, 6 y 7 A", "Calcular Δν·τ_{p}: separa chirp de pérdida de desempeño."),
          ("Verificar el eje de retardo", "Buena práctica: desplazar el brazo una distancia conocida o insertar una lámina."),
          ("Confirmar lente y espejos", f"GDD ya estimado (≈ {f1(gdd_tot, 0)} fs²); pedir a Thorlabs la curva de GDD del recubrimiento E03."),
          ("Ejecutar el plan balanceado", "Las tres corrientes cada día, orden sorteado; registrar encendido, temperatura y potencia."),
          ("Control de calidad por traza", "R² ≥ 0,99 (como alertó R03), lectura repetida en el máximo, ±2 anchos de barrido."),
          ("Consultar a Calmar", "Aclarar 70 fs (tabla 4) frente a 54 fs (tabla 5) a 7 A."),
          ("Factorial 2^{k}", "Con el instrumento calibrado: vidrio, potencia y espesor del cristal.")]
    for i, (t_, b_) in enumerate(rr):
        col = i % 2
        row = i // 2
        x = MX + col * 6.18
        y = TOP + row * 1.27
        w = 5.95 if i != 6 else 12.13
        rect(s, x, y, w, 1.17, RED_T if i == 0 else VIO_T)
        text(s, x + 0.2, y + 0.07, 0.6, 0.5, str(i + 1), 20, RED if i == 0 else VIOLET, HEAD)
        text(s, x + 0.7, y + 0.1, w - 0.9, 0.4, t_, 14.5, INK, HEAD)
        text(s, x + 0.7, y + 0.5, w - 0.9, 0.65, b_, 13, INK)

    # 35 · Referencias y cierre ---------------------------------------------------------------------
    s = d.dark(N[35])
    text(s, MX, 0.8, 7.0, 0.4, "REFERENCIAS PRINCIPALES", 13, VIOLET_L, HEAD)
    refs = ["Montgomery, D. C. (2004). Diseño y análisis de experimentos, 2.ª ed. Limusa Wiley.",
            "Gutiérrez Pulido, H. y De la Vara Salazar, R. (2008). Análisis y diseño de experimentos, 2.ª ed. McGraw-Hill.",
            "Diels, J.-C. y Rudolph, W. (2006). Ultrashort Laser Pulse Phenomena, 2.ª ed. Academic Press.",
            "Sala, K.; Kenney-Wallace, G. y Hall, G. (1980). IEEE J. Quantum Electron. 16(9), 990-996.",
            "Monmayrant, A.; Weber, S. y Chatel, B. (2010). J. Phys. B 43(10), 103001.",
            "Haus, H. A. (1975). J. Appl. Phys. 46(7), 3049-3058.",
            "Calmar Laser. Hoja de pruebas de fábrica del Carmel CFL-05RFF, serie 881139, sección 4."]
    text(s, MX, 1.35, 7.4, 4.8, refs, 14, PALE, LIGHT, space=9)
    text(s, 8.6, 1.5, 4.2, 1.6, "¿Preguntas?", 44, WHITE, HEAD)
    text(s, 8.6, 3.0, 4.2, 2.4, ["Juan Esteban Rodríguez Ochoa", "Sebastián Zapata Henao", "",
                                  "Informe final con anexos y datos crudos de las 27 trazas."], 15, WHITE, BODY, space=4)
    text(s, MX, 6.65, 12.0, 0.4, "Universidad Nacional de Colombia · Sede Medellín · Diseño de Experimentos Avanzados · 2026-II", 12,
         RGBColor(0x9A, 0xA4, 0xB5), BODY)

    d.prs.save(PPTX)
    print("diapositivas:", d.n, "->", PPTX)


if __name__ == "__main__":
    build()
