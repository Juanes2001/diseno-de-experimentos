#!/usr/bin/env python3
"""Figuras del documento de selección (coma decimal). Uso: figuras_seleccion.py <carpeta_salida>"""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from lectura_resultados import leer, coma

AZUL, GRIS, NARANJA = "#1F3864", "#9aa5bd", "#eb6834"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
CORTO = {
    "D1": r"D1 Combinado $2^{6-1}_{VI}$, T=ABCDE (32)",
    "D2": r"D2 Cruzado $2^{5-1}_{V}\times$T (32)",
    "D3": r"D3 Por etapas: L8$\times$T + doblez (16+16)",
    "D4": r"D4 Combinado $2^{6-2}_{IV}$ estándar (16)",
    "D5": r"D5 Cruzado L8$\times$T, Taguchi (16)",
    "D6": r"D6 D1 + 4 puntos centrales (36)",
    "D7": r"D7 Factorial $2^{5}$, T sin controlar (32)",
    "D8": r"D8 $2^{5-2}_{III}$ con 5 réplicas, T al azar (40)",
    "D9": r"D9 $2^{5-1}_{V}$ con T como bloque (32)",
}


def barras(out, r):
    f = r["matriz"][::-1]
    fig, ax = plt.subplots(figsize=(7.4, 3.9))
    y = range(len(f))
    cols = [AZUL if d["id"] == "D1" else GRIS for d in f]
    ax.barh(y, [float(d["total"]) for d in f], color=cols, height=0.68)
    for i, d in enumerate(f):
        ax.text(float(d["total"]) + 0.05, i, coma(d["total"]), va="center", fontsize=8.5, fontweight="bold" if d["id"] == "D1" else None)
    ax.set_yticks(list(y)); ax.set_yticklabels([CORTO[d["id"]] for d in f], fontsize=8.5)
    ax.set_xlim(0, 5.3); ax.set_xticks(range(0, 6)); ax.set_xticklabels([str(i) for i in range(0, 6)])
    ax.set_xlabel("Total ponderado (escala de 1 a 5)")
    ax.set_title("Totales de la matriz de selección con los pesos base", loc="left", fontsize=10, color=AZUL, fontweight="bold")
    fig.tight_layout(); fig.savefig(out / "fig_totales.png", dpi=200); plt.close(fig)


def montecarlo(out, r):
    ids = sorted(r["mc"], key=lambda k: -float(r["mc"][k][0]) - 1e-3 * float(r["mc"][k][1]))[::-1]
    fig, ax = plt.subplots(figsize=(7.4, 4.3))
    h = 0.38
    for i, k in enumerate(ids):
        g, t2 = float(r["mc"][k][0]), float(r["mc"][k][1])
        ax.barh(i + h / 2, g, height=h, color=AZUL)
        ax.barh(i - h / 2, t2, height=h, color=NARANJA)
        ax.text(g + 1, i + h / 2, coma(r["mc"][k][0]) + " %", va="center", fontsize=8)
        ax.text(t2 + 1, i - h / 2, coma(r["mc"][k][1]) + " %", va="center", fontsize=8)
    ax.set_yticks(range(len(ids))); ax.set_yticklabels([CORTO[k] for k in ids], fontsize=8.5)
    ax.set_xlim(0, 112); ax.set_xticks(range(0, 101, 20)); ax.set_xticklabels([f"{v} %" for v in range(0, 101, 20)])
    ax.set_xlabel("Porcentaje de los 20 000 vectores de pesos al azar")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=AZUL, label="Gana (primer lugar)"), Patch(color=NARANJA, label="Entre los dos primeros")],
              loc="lower right", frameon=False, fontsize=8.5)
    ax.set_title("Monte Carlo sobre los pesos (semilla 20261126)", loc="left", fontsize=10, color=AZUL, fontweight="bold")
    fig.tight_layout(); fig.savefig(out / "fig_montecarlo.png", dpi=200); plt.close(fig)


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    r = leer(); barras(out, r); montecarlo(out, r); print("figuras en", out)
