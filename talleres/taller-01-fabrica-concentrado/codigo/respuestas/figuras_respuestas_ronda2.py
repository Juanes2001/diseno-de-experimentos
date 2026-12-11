#!/usr/bin/env python3
"""Figuras del PDF de la segunda ronda (coma decimal). Uso: figuras_respuestas_ronda2.py <carpeta_salida>"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter
from scipy import stats

from calculos_ronda2 import J, V, S1

AZUL, GRIS, NARANJA, VERDE, AZUL2 = "#1F3864", "#9aa5bd", "#eb6834", "#2e7d5b", "#5b7bb5"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
COMA = FuncFormatter(lambda v, _: f"{v:g}".replace(".", ","))
L = V["lenth"]


def guarda(fig, out, nombre):
    fig.tight_layout()
    fig.savefig(Path(out) / nombre, dpi=190)
    plt.close(fig)


def fmt(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")


def color_barra(a):
    return NARANJA if a > L["SME"] else (AZUL2 if a > L["ME"] else GRIS)


def pareto(out):
    o = V["orden"]
    nombres = [e["termino"] for e in o]; vals = [abs(e["efecto"]) for e in o]
    fig, ax = plt.subplots(figsize=(8.8, 3.9))
    ax.bar(range(31), vals, color=[color_barra(a) for a in vals], width=0.75)
    ax.axhline(L["SME"], color=NARANJA, lw=1.4)
    ax.axhline(L["ME"], color=AZUL, lw=1.4, ls="--")
    ax.text(30.6, L["SME"] + 1.0, f"SME = {fmt(L['SME'])}", ha="right", color=NARANJA, fontsize=8.5, fontweight="bold")
    ax.text(30.6, L["ME"] + 1.0, f"ME = {fmt(L['ME'])}", ha="right", color=AZUL, fontsize=8.5, fontweight="bold")
    ax.set_xticks(range(31)); ax.set_xticklabels(nombres, rotation=90, fontsize=7.5)
    ax.set_xlim(-0.8, 30.8)
    for i in range(4):
        ax.text(i, vals[i] + 1.2, fmt(vals[i]), ha="center", fontsize=7.5, color=AZUL)
    ax.set_ylabel("|efecto| (g/dm³)"); ax.yaxis.set_major_formatter(COMA)
    ax.set_title("Diagrama de Pareto de los 31 efectos del taller, con los límites de Lenth", fontsize=9, color=AZUL, loc="left", fontweight="bold")
    guarda(fig, out, "r2_pareto.png")


def daniel(out):
    o = sorted(J["efectos"], key=lambda e: abs(e["efecto"]))
    q = [e["cuantil_seminormal"] for e in o]; a = [abs(e["efecto"]) for e in o]
    fig, ax = plt.subplots(figsize=(6.0, 3.8))
    ax.scatter(q, a, s=22, color=GRIS, zorder=3)
    for e, qq, aa in zip(o, q, a):
        if aa > L["ME"]:
            ax.scatter([qq], [aa], s=34, color=color_barra(aa), zorder=4)
            dx, dy = (-16, 3) if e["termino"] != "AD" else (6, -11)
            ax.annotate(e["termino"], (qq, aa), xytext=(dx, dy), textcoords="offset points", fontsize=9, color=AZUL, fontweight="bold")
    ax.axhline(L["SME"], color=NARANJA, lw=1.2); ax.axhline(L["ME"], color=AZUL, lw=1.2, ls="--")
    ax.text(0.02, L["SME"] + 1.2, "SME", color=NARANJA, fontsize=8, fontweight="bold"); ax.text(0.02, L["ME"] + 1.2, "ME", color=AZUL, fontsize=8, fontweight="bold")
    ax.set_xlabel("cuantil teórico de la seminormal"); ax.set_ylabel("|efecto| (g/dm³)")
    ax.set_title("Gráfico de Daniel (seminormal) con los mismos límites", fontsize=9, color=AZUL, loc="left", fontweight="bold")
    ax.xaxis.set_major_formatter(COMA); ax.yaxis.set_major_formatter(COMA)
    guarda(fig, out, "r2_daniel.png")


def campanas(out):
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    x = np.linspace(325, 535, 600)
    fig, axs = plt.subplots(1, 2, figsize=(8.8, 3.7), sharey=True)
    casos = [("a) Condiciones actuales\n(A = 2 %, D = 85 °C, E = 250 l/min)", V["centro"]),
             ("b) Receta de media más cercana a 460\n(A = 3 %, D = 90 °C, E = 200 l/min)", V["combos"][0])]
    for ax, (tit, c) in zip(axs, casos):
        ax.axvspan(440, 480, color=VERDE, alpha=0.16, lw=0)
        ax.axvline(460, color=VERDE, lw=1, ls=":")
        ax.plot(x, stats.norm.pdf(x, c["bajo"], S1), color=AZUL, lw=2)
        ax.plot(x, stats.norm.pdf(x, c["alto"], S1), color=NARANJA, lw=2)
        ax.axvline(c["mu"], color="#444", lw=1.2, ls="--")
        ax.text(c["mu"] + 3, 0.066, f"media con mezcla: {fmt(c['mu'])}", fontsize=7.5, color="#444", va="top", bbox=dict(fc="white", ec="none", pad=1.2, alpha=0.9), zorder=5)
        ax.set_title(tit, fontsize=8, color=AZUL, loc="left")
        ax.set_xlabel("densidad (g/dm³)")
        ax.text(0.02, 0.97, f"dentro de 440–480:\nalmidón bajo {fmt(c['pct_bajo'], 1)} %\nalmidón alto {fmt(c['pct_alto'], 1)} %\nmezcla 50/50 {fmt(c['pct'], 1)} %", transform=ax.transAxes, ha="left", va="top", fontsize=7.8,
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=GRIS))
        ax.xaxis.set_major_formatter(COMA); ax.set_ylim(0, 0.07)
    axs[0].set_ylabel("densidad de probabilidad"); axs[0].set_yticks([])
    hs = [Line2D([0], [0], color=AZUL, lw=2), Line2D([0], [0], color=NARANJA, lw=2), Patch(color=VERDE, alpha=0.25), Line2D([0], [0], color=VERDE, ls=":"), Line2D([0], [0], color="#444", ls="--")]
    fig.legend(hs, ["lotes de almidón bajo", "lotes de almidón alto", "tolerancia 440–480", "objetivo 460", "media con mezcla"], loc="lower center", ncol=5, fontsize=7.8, frameon=False)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(Path(out) / "r2_campanas.png", dpi=190); plt.close(fig)


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for f in (pareto, daniel, campanas):
        f(out)
    print("figuras en", out)
