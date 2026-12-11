#!/usr/bin/env python3
"""Figuras del informe del caso (elaboración propia): Pareto de contribución y R² de los cuatro modelos.
Uso: figuras_caso_robot.py recalculo.json carpeta_salida"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
GRIS, CLARO = "#3a3a3a", "#bdbdbd"


def coma(x, nd=2):
    return f"{x:.{nd}f}".replace(".", ",")


def pareto(filas, pct_error, titulo_y, ruta, etiqueta_error="Error\nagrupado"):
    datos = sorted(((r["termino"], r["pct_sst"]) for r in filas), key=lambda t: -t[1])
    datos.append((etiqueta_error, pct_error))
    nombres = [d[0] for d in datos]
    vals = [d[1] for d in datos]
    fig, ax = plt.subplots(figsize=(6.4, 3.3), dpi=200)
    bars = ax.bar(range(len(vals)), vals, color=[GRIS] * (len(vals) - 1) + [CLARO], edgecolor="black", linewidth=0.8)
    bars[-1].set_hatch("///")
    for i, v in enumerate(vals):
        ax.text(i, v + max(vals) * 0.015, coma(v) + " %", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(range(len(vals)))
    ax.set_xticklabels(nombres, fontsize=8)
    ax.set_ylabel(titulo_y)
    ax.set_ylim(0, max(vals) * 1.15)
    ax.yaxis.grid(True, color="#dddddd", linewidth=0.6)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(ruta)
    plt.close(fig)


def r2(R, ruta):
    mods = [("Tabla 4\n(6 términos)", R["exactitud"]["modelo_tabla"]), ("Ecuación 6\n(S, M)", R["exactitud"]["modelo_ec6"]),
            ("Tabla 5\n(7 términos)", R["repetibilidad"]["modelo_tabla"]), ("Ecuación 7\n(M, SP=WD)", R["repetibilidad"]["modelo_ec7"])]
    fig, ax = plt.subplots(figsize=(6.4, 3.3), dpi=200)
    w = 0.36
    for j, (lab, key, col, hatch) in enumerate((("R²", "R2", GRIS, ""), ("R² ajustado", "R2_ajust", "white", "///"))):
        xs = [i + (j - 0.5) * w for i in range(4)]
        vs = [m[key] for _, m in mods]
        ax.bar(xs, vs, w, label=lab, color=col, edgecolor="black", linewidth=0.8, hatch=hatch)
        for x, v in zip(xs, vs):
            ax.text(x, v + 1.2, coma(v, 1), ha="center", va="bottom", fontsize=8)
    ax.set_xticks(range(4))
    ax.set_xticklabels([m[0] for m in mods], fontsize=8)
    ax.set_ylabel("Porcentaje (%)")
    ax.set_ylim(0, 100)
    ax.axvline(1.5, color="#888888", linewidth=0.8, linestyle="--")
    ax.text(0.5, 96, "Exactitud", ha="center", fontsize=8.5, fontweight="bold")
    ax.text(2.5, 96, "Repetibilidad", ha="center", fontsize=8.5, fontweight="bold")
    ax.legend(loc="upper right", bbox_to_anchor=(1.0, 0.9), frameon=False, fontsize=8)
    ax.yaxis.grid(True, color="#dddddd", linewidth=0.6)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(ruta)
    plt.close(fig)


if __name__ == "__main__":
    J = json.load(open(sys.argv[1], encoding="utf-8"))
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    R = J["recalculo"]
    pareto(R["exactitud"]["terminos"], R["pct_error_agrupado"]["exactitud"], "Contribución a la SST (%)", f"{out}/fig1_pareto_exactitud.png")
    pareto(R["repetibilidad"]["terminos"], R["pct_error_agrupado"]["repetibilidad"], "Contribución a la SST (%)", f"{out}/fig2_pareto_repetibilidad.png")
    r2(R, f"{out}/fig3_r2.png")
    print("figuras listas en", out)
