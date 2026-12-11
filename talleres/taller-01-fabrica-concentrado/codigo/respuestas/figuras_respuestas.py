#!/usr/bin/env python3
"""Figuras del PDF de respuestas (coma decimal). Uso: figuras_respuestas.py <carpeta_salida>
Las figuras con datos del taller salen del JSON del análisis (vía calculos.py); las demás son esquemas."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter

from calculos import J, M1, V, N, X6, y, mezcla

AZUL, GRIS, NARANJA, VERDE = "#1F3864", "#9aa5bd", "#eb6834", "#2e7d5b"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
COMA = FuncFormatter(lambda v, _: f"{v:g}".replace(".", ","))


def guarda(fig, out, nombre):
    fig.tight_layout()
    fig.savefig(Path(out) / nombre, dpi=190)
    plt.close(fig)


def com(ax, x=True, yy=True):
    if x: ax.xaxis.set_major_formatter(COMA)
    if yy: ax.yaxis.set_major_formatter(COMA)


def axiales(out):
    fig, ax = plt.subplots(figsize=(4.6, 4.0))
    a = 1.414
    fac = [(-1, -1), (1, -1), (-1, 1), (1, 1)]
    axl = [(-a, 0), (a, 0), (0, -a), (0, a)]
    ax.scatter(*zip(*fac), s=70, color=AZUL, label="factoriales (±1)", zorder=3)
    ax.scatter([0], [0], s=70, color=VERDE, marker="s", label="central (0)", zorder=3)
    ax.scatter(*zip(*axl), s=80, color=NARANJA, marker="^", label="axiales (±α)", zorder=3)
    ax.plot([-1, 1, 1, -1, -1], [-1, -1, 1, 1, -1], color=GRIS, lw=1)
    ax.axhline(0, color=GRIS, lw=.6); ax.axvline(0, color=GRIS, lw=.6)
    ax.set_xlim(-2, 2); ax.set_ylim(-2, 2); ax.set_aspect("equal")
    ax.set_xlabel("factor 1 (codificado)"); ax.set_ylabel("factor 2 (codificado)")
    ax.set_title("Central compuesto con dos factores: 9 puntos\ny tres niveles por factor (−α, −1, 0, 1, α)", fontsize=9, color=AZUL, loc="left")
    ax.legend(loc="lower right", fontsize=7.5, frameon=False); com(ax)
    guarda(fig, out, "fig_axiales.png")


def robusto(out):
    fig, axs = plt.subplots(1, 3, figsize=(8.8, 3.0), sharey=False)
    z = np.array([-1, 1])
    ax = axs[0]
    ax.plot(z, [10, 14], color=AZUL, lw=2, label="control en nivel −1"); ax.plot(z, [14, 18], color=NARANJA, lw=2, label="control en nivel +1")
    ax.set_title("a) Sin interacción: rectas paralelas", fontsize=8.5, color=AZUL, loc="left"); ax.text(0, 9.2, "el control mueve la media,\npero no la variación causada por z", ha="center", fontsize=7)
    ax.set_ylim(8, 19)
    ax = axs[1]
    ax.plot(z, [8, 18], color=AZUL, lw=2); ax.plot(z, [12.5, 13.5], color=NARANJA, lw=2)
    ax.set_title("b) Con interacción: pendientes distintas", fontsize=8.5, color=AZUL, loc="left"); ax.text(0, 6.2, "en el nivel +1 la recta es casi plana:\nz casi no mueve la respuesta", ha="center", fontsize=7)
    ax.set_ylim(5, 19)
    for ax in axs[:2]:
        ax.set_xticks([-1, 1]); ax.set_xticklabels(["z bajo", "z alto"]); ax.set_ylabel("respuesta y"); ax.set_yticks([])
    axs[0].legend(fontsize=6.8, frameon=False, loc="upper left")
    # c) datos del taller: E × T
    ax = axs[2]
    E = X6[:, 4]; T = X6[:, 5]
    for e, c, lab in ((-1, AZUL, "E = 200 l/min"), (1, NARANJA, "E = 300 l/min")):
        m = [y[(E == e) & (T == t)].mean() for t in (-1, 1)]
        ax.plot([-1, 1], m, color=c, lw=2, marker="o", label=lab)
    ax.set_xticks([-1, 1]); ax.set_xticklabels(["T bajo", "T alto"]); ax.set_ylabel("densidad media (g/dm³)")
    ax.set_title("c) Taller: agua × almidón (ET)", fontsize=8.5, color=AZUL, loc="left"); ax.legend(fontsize=7, frameon=False); com(ax, False, True)
    guarda(fig, out, "fig_robusto.png")


def linealidad(out):
    x = np.linspace(0, 10, 200); f = lambda x: 20 + 12 * np.sqrt(x) - 0.9 * x
    fig, axs = plt.subplots(1, 2, figsize=(8.4, 3.0), sharey=True)
    ax = axs[0]; ax.plot(x, f(x), color=GRIS, lw=2)
    a, b = 1, 9; ax.plot([a, b], [f(a), f(b)], color=NARANJA, lw=2, marker="o")
    ax.plot([5, 5], [f(5), (f(a) + f(b)) / 2], color=AZUL, lw=1.5, ls="--")
    ax.set_title("a) Niveles muy separados: la recta engaña", fontsize=8.5, color=AZUL, loc="left"); ax.text(5.2, (f(5) + (f(a) + f(b)) / 2) / 2, "error de la recta\nen el centro", fontsize=7, va="center")
    ax = axs[1]; ax.plot(x, f(x), color=GRIS, lw=2)
    a, b = 4, 6; ax.plot([a, b], [f(a), f(b)], color=NARANJA, lw=2, marker="o")
    ax.set_title("b) Niveles dentro de la zona casi lineal", fontsize=8.5, color=AZUL, loc="left")
    for ax in axs:
        ax.set_xlabel("factor"); ax.set_xticks([]); ax.set_yticks([])
    axs[0].set_ylabel("respuesta")
    guarda(fig, out, "fig_linealidad.png")


def curvatura(out):
    fig, axs = plt.subplots(1, 2, figsize=(8.4, 3.0), sharey=True)
    for ax, curva in zip(axs, (False, True)):
        f = (lambda x: 50 + 8 * x) if not curva else (lambda x: 50 + 8 * x - 6 * x * x)
        xs = np.linspace(-1.3, 1.3, 100); ax.plot(xs, f(xs), color=GRIS, lw=1.5, label="relación real")
        ax.plot([-1, 1], [f(-1), f(1)], color=NARANJA, lw=1.5, ls="--", marker="o", label="recta de los puntos factoriales")
        ax.scatter([0], [f(0)], s=60, color=VERDE, marker="s", zorder=3, label="puntos centrales")
        yF = (f(-1) + f(1)) / 2
        ax.axhline(yF, color=AZUL, lw=.8, ls=":"); ax.text(-1.28, yF + .4, r"$\bar y_F$", color=AZUL, fontsize=9)
        if curva:
            ax.annotate("", xy=(0, f(0)), xytext=(0, yF), arrowprops=dict(arrowstyle="<->", color=AZUL)); ax.text(0.07, (f(0) + yF) / 2, r"$\bar y_C-\bar y_F\neq 0$", fontsize=8, color=AZUL)
        ax.set_title("a) Relación lineal: $\\bar y_C\\approx\\bar y_F$" if not curva else "b) Hay curvatura: $\\bar y_C$ se aparta de $\\bar y_F$", fontsize=8.5, color=AZUL, loc="left")
        ax.set_xticks([-1, 0, 1]); ax.set_xticklabels(["−1", "0", "+1"]); ax.set_xlabel("factor (codificado)"); ax.set_yticks([])
    axs[0].set_ylabel("respuesta"); axs[0].legend(fontsize=6.8, frameon=False, loc="upper left")
    guarda(fig, out, "fig_curvatura.png")


def daniel(out):
    ef = J["efectos"]; asc = sorted(ef, key=lambda e: abs(e["efecto"]))
    q = [e["cuantil_seminormal"] for e in asc]; a = [abs(e["efecto"]) for e in asc]
    fig, ax = plt.subplots(figsize=(6.0, 3.9))
    ax.scatter(q, a, s=22, color=GRIS, zorder=3)
    for e, qq, aa in zip(asc, q, a):
        if aa > J["lenth"]["ME"]:
            ax.scatter([qq], [aa], s=34, color=NARANJA, zorder=4); ax.annotate(e["termino"], (qq, aa), xytext=(-14 if e["termino"] != "AD" else 5, 4 if e["termino"] != "AD" else -12), textcoords="offset points", fontsize=9, color=AZUL, fontweight="bold")
    # recta que sale del origen, ajustada con los 24 efectos pequeños (esquema de referencia; la pendiente es s0 = 1,5 mediana)
    k = 24; qq = np.array(q[:k]); aa = np.array(a[:k]); b = (qq @ aa) / (qq @ qq)
    xs = np.linspace(0, 2.5, 10); ax.plot(xs, b * xs, color=AZUL, lw=1, ls="--", label="recta desde el origen (ajustada a los 24 efectos más pequeños)")
    ax.set_xlabel("cuantil teórico de la seminormal, Φ⁻¹(0,5 + 0,5·(i − 0,5)/31)"); ax.set_ylabel("|efecto| (g/dm³)")
    ax.set_title("Gráfico de Daniel (versión seminormal) de los 31 efectos del taller", fontsize=9, color=AZUL, loc="left", fontweight="bold")
    ax.legend(fontsize=7.5, frameon=False, loc="upper left"); com(ax)
    guarda(fig, out, "fig_daniel.png")


def independencia(out):
    r = V["res"]; n = np.arange(1, len(r) + 1)
    fig, axs = plt.subplots(1, 2, figsize=(8.4, 3.2))
    ax = axs[0]; ax.axhline(0, color=GRIS, lw=1); ax.plot(n, r, color=AZUL, lw=1, marker="o", ms=4)
    ax.set_xlabel("orden de corrida"); ax.set_ylabel("residuo de M1 (g/dm³)"); ax.set_title("a) Residuos en el orden de corrida", fontsize=8.5, color=AZUL, loc="left"); com(ax)
    ax = axs[1]; ax.axhline(0, color=GRIS, lw=.8); ax.axvline(0, color=GRIS, lw=.8)
    ax.scatter(r[:-1], r[1:], s=22, color=AZUL); ax.set_xlabel("residuo de la corrida i − 1"); ax.set_ylabel("residuo de la corrida i")
    ax.set_title(f"b) Cada residuo contra el anterior (r₁ = {M1['supuestos']['independencia']['autocorr_lag1']:.3f})".replace(".", ","), fontsize=8.5, color=AZUL, loc="left"); com(ax)
    guarda(fig, out, "fig_independencia.png")


def mezcla_fig(out):
    p = np.linspace(0, 1, 101); m = [mezcla(i) for i in p]
    fig, axs = plt.subplots(1, 2, figsize=(8.4, 3.1))
    ax = axs[0]; ax.plot(p, [a for a, _ in m], color=AZUL, lw=2, label="M1 en condiciones actuales"); ax.axhline(V["historico"][0], color=NARANJA, ls="--", lw=1.5, label="histórico del caso (470,13)")
    ax.set_xlabel("p = fracción de lotes con almidón alto"); ax.set_ylabel("media (g/dm³)"); ax.legend(fontsize=7.5, frameon=False, loc="lower left"); ax.set_title("a) Media", fontsize=9, color=AZUL, loc="left"); com(ax)
    ax = axs[1]; ax.plot(p, [b for _, b in m], color=AZUL, lw=2, label="M1 en condiciones actuales"); ax.axhline(V["historico"][1], color=NARANJA, ls="--", lw=1.5, label="histórico del caso (68,82)")
    ax.set_xlabel("p = fracción de lotes con almidón alto"); ax.set_ylabel("desviación estándar (g/dm³)"); ax.set_ylim(0, 75); ax.legend(fontsize=7.5, frameon=False, loc="lower center"); ax.set_title("b) Desviación estándar", fontsize=9, color=AZUL, loc="left"); com(ax)
    guarda(fig, out, "fig_mezcla.png")


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for f in (axiales, robusto, linealidad, curvatura, daniel, independencia, mezcla_fig):
        f(out)
    print("figuras en", out)
