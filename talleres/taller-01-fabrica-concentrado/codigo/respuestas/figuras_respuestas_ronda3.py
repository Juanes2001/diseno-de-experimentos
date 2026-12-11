#!/usr/bin/env python3
"""Figura del PDF de la ronda 3: promedio factorial y promedio central por nivel de T. Uso: figuras_respuestas_ronda3.py <carpeta_salida>"""
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

from calculos_ronda3 import V, mse1

AZUL, NARANJA = "#1F3864", "#eb6834"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
COMA = FuncFormatter(lambda v, _: f"{v:g}".replace(".", ","))
fmt = lambda x, d=2: f"{x:.{d}f}".replace(".", ",")


def curvatura(out):
    fig, ax = plt.subplots(figsize=(7.4, 3.8))
    ee_f, ee_c = math.sqrt(mse1 / 16), math.sqrt(mse1 / 2)       # error estándar de cada promedio (16 y 2 corridas)
    for i, (k, nombre) in enumerate((("bajo", "T bajo"), ("alto", "T alto"))):
        d = V["porT"][k]
        ax.errorbar(i - 0.12, d["fact"], yerr=ee_f, fmt="o", color=AZUL, capsize=4, ms=8, lw=1.6, label="Promedio de las 16 corridas factoriales" if i == 0 else None)
        ax.errorbar(i + 0.12, d["cen"], yerr=ee_c, fmt="s", color=NARANJA, capsize=4, ms=8, lw=1.6, label="Promedio de las 2 corridas en el centro" if i == 0 else None)
        ax.text(i - 0.17, d["fact"], fmt(d["fact"]), ha="right", va="center", color="#0b0b0b")
        ax.text(i + 0.17, d["cen"], fmt(d["cen"]), ha="left", va="center", color="#0b0b0b")
        ax.text(i, min(d["fact"], d["cen"]) - 18, f"diferencia {fmt(d['dif'])}; t = {fmt(d['t'])}; P = {fmt(d['P'], 3)}", ha="center", color="#52514e")
    ax.set_xticks([0, 1]); ax.set_xticklabels(["T bajo (almidón 55–65 %)", "T alto (almidón 65–75 %)"])
    ax.set_xlim(-0.6, 1.6); ax.set_ylim(335, 490)
    ax.yaxis.set_major_formatter(COMA); ax.set_ylabel("Densidad (g/dm³)")
    ax.grid(axis="y", color="#e3e3df", lw=0.6); ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="upper right", fontsize=8.5)
    fig.tight_layout(); fig.savefig(Path(out) / "curvatura.png", dpi=190); plt.close(fig)


if __name__ == "__main__":
    Path(sys.argv[1]).mkdir(parents=True, exist_ok=True)
    curvatura(sys.argv[1])
