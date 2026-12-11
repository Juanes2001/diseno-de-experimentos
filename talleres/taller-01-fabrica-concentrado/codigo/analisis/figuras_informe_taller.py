#!/usr/bin/env python3
"""Figuras del informe del taller «Fábrica de Concentrado para Animales».

Todas las cifras salen de resultados_analisis.json (y de los datos de ese mismo archivo); aquí solo se dibuja.
Cada función recibe el diccionario del JSON y devuelve los bytes de un PNG (b64() lo convierte para incrustarlo en el HTML).
Coma decimal y rótulos en español.

Uso: figuras_informe_taller.py <resultados_analisis.json> <carpeta_salida>   (guarda los PNG para revisarlos)
"""
import base64
import io
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.ticker import FuncFormatter
from scipy import stats

for _f in ("/mnt/c/Windows/Fonts/arial.ttf", "/mnt/c/Windows/Fonts/arialbd.ttf"):
    if os.path.exists(_f):
        font_manager.fontManager.addfont(_f)
AZUL, NARANJA, VERDE, ROJO, GRIS = "#1F3864", "#eb6834", "#1baf7a", "#c0392b", "#8a8984"
C_BAJO, C_ALTO = "#2a78d6", "#eb6834"
TINTA2, REJILLA = "#52514e", "#e1e0d9"
plt.rcParams.update({"font.family": ["Arial", "DejaVu Sans"], "font.size": 8.5, "axes.edgecolor": "#c3c2b7",
                     "axes.labelcolor": TINTA2, "xtick.color": TINTA2, "ytick.color": TINTA2,
                     "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
                     "axes.unicode_minus": True})

# Niveles reales de los factores (plan experimental, Tabla de factores y niveles)
NIVELES = {"A": ("1,0", "3,0"), "B": ("40", "60"), "C": ("70", "90"), "D": ("80", "90"), "E": ("200", "300"),
           "T": ("Bajo", "Alto")}
ROTULO = {"A": "A: grasa (%)", "B": "B: caudal (rpm)", "C": "C: apertura (%)", "D": "D: temperatura (°C)",
          "E": "E: agua (l/min)", "T": "T: almidón"}
RECETAS_CORTO = ["Actuales", "R1", "R2", "R3"]


def png(fig, dpi=170):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return buf.getvalue()


def b64(b):
    return "data:image/png;base64," + base64.b64encode(b).decode()


def coma(ax, x=True, y=True):
    f = FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",").replace("-", "−"))
    if x:
        ax.xaxis.set_major_formatter(f)
    if y:
        ax.yaxis.set_major_formatter(f)


def rej(ax):
    ax.grid(axis="y", color=REJILLA, linewidth=0.6)
    ax.set_axisbelow(True)


def _datos(J):
    d = J["datos"]
    arr = {k: np.array([r[k] for r in d], dtype=float) for k in ("orden_corrida", "A", "B", "C", "D", "E", "T", "y")}
    return arr


def _res(J, m="M1"):
    pc = J[m]["supuestos"]["por_corrida"]
    return {k: np.array([r[k] for r in pc], dtype=float) for k in ("orden_corrida", "y", "ajustado", "residuo")}


# ---------------------------------------------------------------------------------------------- efectos
def fig_seminormal(J):
    ef = J["efectos"]
    q = np.array([e["cuantil_seminormal"] for e in ef])
    v = np.array([abs(e["efecto"]) for e in ef])
    nom = [e["termino"] for e in ef]
    fig, ax = plt.subplots(figsize=(5.0, 3.3))
    # Recta del método de Daniel: por el origen, ajustada por mínimos cuadrados a los efectos que no se rotulan (ruido)
    dx = {"T": (-8, -3, "right"), "A": (6, 2, "left"), "E": (-6, -2, "right"), "AD": (-6, 3, "right")}
    for t, (ox, oy, ha) in dx.items():
        i = nom.index(t)
        ax.annotate(t, (q[i], v[i]), xytext=(ox, oy), textcoords="offset points", ha=ha, fontsize=8.5, color=AZUL)
    pequenos = np.array([t not in dx for t in nom])
    pend = float((q[pequenos] * v[pequenos]).sum() / (q[pequenos] ** 2).sum())
    xmax = q.max() * 1.05
    ax.plot([0, xmax], [0, pend * xmax], color=GRIS, lw=0.9, ls="--", zorder=2)
    ax.scatter(q, v, s=18, color=AZUL, zorder=3)
    ax.set_xlabel("Cuantil seminormal")
    ax.set_ylabel("Efecto absoluto (g/dm³)")
    ax.set_xlim(0, xmax)
    ax.set_ylim(0, v.max() * 1.05)
    coma(ax)
    rej(ax)
    return png(fig)


def fig_pareto(J):
    ef = sorted(J["efectos"], key=lambda e: -abs(e["efecto"]))
    ME, SME = J["lenth"]["ME"], J["lenth"]["SME"]
    fig, ax = plt.subplots(figsize=(6.3, 3.6))
    vals = [abs(e["efecto"]) for e in ef]
    cols = [AZUL if x > ME else "#9db3d9" for x in vals]
    ax.bar(range(len(ef)), vals, color=cols, width=0.7)
    ax.set_xticks(range(len(ef)))
    ax.set_xticklabels([e["termino"] for e in ef], fontsize=7, rotation=90)
    ax.axhline(ME, color=ROJO, ls=":", lw=1.2, label=f"ME = {ME:.2f}".replace(".", ","))
    ax.axhline(SME, color=VERDE, ls="--", lw=1.2, label=f"SME = {SME:.2f}".replace(".", ","))
    ax.set_ylabel("Efecto absoluto (g/dm\u00b3)")
    ax.set_xlim(-0.8, len(ef) - 0.2)
    rej(ax)
    coma(ax, x=False)
    ax.legend(loc="upper right", fontsize=8.5)
    fig.tight_layout()
    return png(fig)


def fig_efectos_principales(J):
    d = _datos(J)
    fig, axs = plt.subplots(2, 3, figsize=(6.3, 3.9), sharey=True)
    for ax, f in zip(axs.ravel(), "ABCDET"):
        m = [d["y"][d[f] == s].mean() for s in (-1, 1)]
        ax.plot([0, 1], m, "o-", color=AZUL, lw=1.6)
        ax.set_xticks([0, 1])
        ax.set_xticklabels(NIVELES[f])
        ax.set_xlim(-0.3, 1.3)
        ax.set_title(ROTULO[f], fontsize=8.5, color="#0b0b0b")
        rej(ax)
        coma(ax, x=False)
    for ax in axs[:, 0]:
        ax.set_ylabel("Densidad media (g/dm³)")
    fig.tight_layout()
    return png(fig)


def fig_interaccion_AD(J):
    d = _datos(J)
    fig, ax = plt.subplots(figsize=(4.6, 3.3))
    for s, col, lab in ((-1, C_BAJO, "D = 80 °C"), (1, C_ALTO, "D = 90 °C")):
        m = [d["y"][(d["A"] == a) & (d["D"] == s)].mean() for a in (-1, 1)]
        ax.plot([0, 1], m, "o-", color=col, lw=1.8, label=lab)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["1,0", "3,0"])
    ax.set_xlim(-0.2, 1.2)
    ax.set_xlabel("A: grasa añadida (%)")
    ax.set_ylabel("Densidad media (g/dm³)")
    rej(ax)
    coma(ax, x=False)
    ax.legend(loc="upper left", fontsize=8.5)
    return png(fig)


def fig_cxn(J):
    d = _datos(J)
    deltas = {x["termino"][0]: x for x in J["control_x_ruido"]["deltas"]}
    fig, axs = plt.subplots(2, 3, figsize=(6.3, 4.1), sharey=True)
    for ax, f in zip(axs.ravel(), "ABCDE"):
        for s, col in ((-1, C_BAJO), (1, C_ALTO)):
            m = [d["y"][(d[f] == a) & (d["T"] == s)].mean() for a in (-1, 1)]
            ax.plot([0, 1], m, "o-", color=col, lw=1.6)
        ax.set_xticks([0, 1])
        ax.set_xticklabels(NIVELES[f])
        ax.set_xlim(-0.3, 1.3)
        ax.set_title(ROTULO[f], fontsize=8.5, color="#0b0b0b")
        x = deltas[f]
        txt = f"δ = {x['coef']:.2f}\nP = {x['P']:.3f}".replace(".", ",").replace("-", "−")
        ax.text(0.5, 414, txt, ha="center", va="center", fontsize=7.5, color=TINTA2)
        rej(ax)
        coma(ax, x=False)
    for ax in axs[:, 0]:
        ax.set_ylabel("Densidad media (g/dm³)")
    axl = axs[1, 2]
    axl.axis("off")
    axl.plot([], [], "o-", color=C_BAJO, label="T bajo (55–65 %)")
    axl.plot([], [], "o-", color=C_ALTO, label="T alto (65–75 %)")
    axl.legend(loc="center", fontsize=8.5, title="Almidón")
    fig.tight_layout()
    return png(fig)


# ---------------------------------------------------------------------------------------------- recetas
def fig_recetas(J):
    fig, axs = plt.subplots(1, 2, figsize=(6.4, 3.9), sharey=True)
    for ax, m, tit in zip(axs, ("M1", "M2"), ("M1", "M2 (exploratorio)")):
        ax.axhspan(440, 480, color=VERDE, alpha=0.15, lw=0)
        ax.axhline(460, color=VERDE, lw=0.9, ls="--")
        for i, r in enumerate(J[m]["recetas"]):
            for off, k, col in ((-0.13, "T_bajo", C_BAJO), (0.13, "T_alto", C_ALTO)):
                p = r[k]
                lo, hi = p["IP95"]
                ax.errorbar(i + off, p["pred"], yerr=[[p["pred"] - lo], [hi - p["pred"]]], fmt="o", color=col, ms=4.5,
                            capsize=3, lw=1.3)
        ax.set_xticks(range(4))
        ax.set_xticklabels(RECETAS_CORTO)
        ax.set_xlim(-0.6, 3.6)
        ax.set_title(tit, fontsize=9, color="#0b0b0b")
        ax.set_xlabel("Receta")
        rej(ax)
        coma(ax, x=False)
    axs[0].set_ylabel("Densidad predicha (g/dm³)")
    axs[0].set_ylim(335, 520)
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    hs = [Line2D([], [], marker="o", ls="", color=C_BAJO, label="T bajo (con intervalo de predicción del 95 %)"),
          Line2D([], [], marker="o", ls="", color=C_ALTO, label="T alto (con intervalo de predicción del 95 %)"),
          Patch(color=VERDE, alpha=0.25, label="Tolerancia 440\u2013480")]
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.legend(handles=hs, loc="lower center", ncol=3, fontsize=7.5, columnspacing=1.2, handletextpad=0.4)
    return png(fig)


# ---------------------------------------------------------------------------------------------- supuestos
def fig_normalidad(J):
    r = _res(J)["residuo"]
    fig, axs = plt.subplots(1, 2, figsize=(6.3, 2.5))
    (osm, osr), (sl, ic, _) = stats.probplot(r, dist="norm")
    axs[0].scatter(osm, osr, s=16, color=AZUL, zorder=3)
    axs[0].plot(osm, sl * osm + ic, color=ROJO, lw=1)
    axs[0].set_xlabel("Cuantil normal teórico")
    axs[0].set_ylabel("Residuo (g/dm³)")
    axs[0].set_title("Probabilidad normal", fontsize=9, color="#0b0b0b")
    axs[1].hist(r, bins=8, color="#9db3d9", edgecolor="white")
    axs[1].set_xlabel("Residuo (g/dm³)")
    axs[1].set_ylabel("Frecuencia")
    axs[1].set_title("Histograma", fontsize=9, color="#0b0b0b")
    for ax in axs:
        rej(ax)
        coma(ax)
    fig.tight_layout()
    return png(fig)


def fig_res_ajustados_orden(J):
    d = _res(J)
    fig, axs = plt.subplots(1, 2, figsize=(6.3, 2.3))
    axs[0].scatter(d["ajustado"], d["residuo"], s=16, color=AZUL)
    axs[0].set_xlabel("Valor ajustado (g/dm³)")
    axs[0].set_title("Residuos frente a ajustados", fontsize=9, color="#0b0b0b")
    o = np.argsort(d["orden_corrida"])
    axs[1].plot(d["orden_corrida"][o], d["residuo"][o], "o-", color=AZUL, ms=3.5, lw=0.8)
    axs[1].set_xlabel("Orden de corrida")
    axs[1].set_title("Residuos frente al orden", fontsize=9, color="#0b0b0b")
    for ax in axs:
        ax.axhline(0, color=ROJO, lw=1)
        ax.set_ylabel("Residuo (g/dm³)")
        rej(ax)
        coma(ax)
    fig.tight_layout()
    return png(fig)


def fig_res_factores(J):
    r = _res(J)
    d = _datos(J)
    ordr = {int(o): i for i, o in enumerate(d["orden_corrida"])}
    idx = [ordr[int(o)] for o in r["orden_corrida"]]
    rng = np.random.default_rng(1)
    fig, axs = plt.subplots(2, 3, figsize=(6.3, 3.9), sharey=True)
    for ax, f in zip(axs.ravel(), "ABCDET"):
        x = d[f][idx]
        ax.scatter((x + 1) / 2 + rng.uniform(-0.06, 0.06, len(x)), r["residuo"], s=14, color=AZUL)
        ax.axhline(0, color=ROJO, lw=1)
        ax.set_xticks([0, 1])
        ax.set_xticklabels(NIVELES[f])
        ax.set_xlim(-0.3, 1.3)
        ax.set_title(ROTULO[f], fontsize=8.5, color="#0b0b0b")
        rej(ax)
        coma(ax, x=False)
    for ax in axs[:, 0]:
        ax.set_ylabel("Residuo (g/dm³)")
    fig.tight_layout()
    return png(fig)


FIGURAS = {"seminormal": fig_seminormal, "pareto": fig_pareto, "principales": fig_efectos_principales,
           "ad": fig_interaccion_AD, "cxn": fig_cxn, "recetas": fig_recetas, "normalidad": fig_normalidad,
           "res_aj_orden": fig_res_ajustados_orden, "res_factores": fig_res_factores}

if __name__ == "__main__":
    J = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    for k, f in FIGURAS.items():
        open(os.path.join(out, f"{k}.png"), "wb").write(f(J))
    print("figuras:", ", ".join(FIGURAS), "->", out)
