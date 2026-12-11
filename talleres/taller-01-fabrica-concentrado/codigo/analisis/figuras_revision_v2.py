#!/usr/bin/env python3
"""Figuras nuevas de la revisión v2 del informe del taller (se usan en informe-taller.docx).

Reutiliza el estilo y las funciones auxiliares de figuras_informe_taller.py y lee solo resultados_analisis.json:
  - res_ajustados.png: residuos de M1 contra los valores ajustados (antes era el panel izquierdo de la Figura 8).
  - independencia.png: residuos de M1 en el orden de corrida (Figura 9).
  - dispersion.png: gráfica de probabilidad normal de los estadísticos de dispersión F* de los 21 términos (Figura 10).
Uso: figuras_revision_v2.py <resultados_analisis.json> <carpeta_salida>
"""
import json
import os
import sys

import numpy as np
from scipy import stats

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figuras_informe_taller as base  # noqa: E402
from figuras_informe_taller import AZUL, ROJO, REJILLA, coma, png, rej, _res  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402


def fig_res_ajustados(J):
    d = _res(J)
    fig, ax = plt.subplots(1, 1, figsize=(3.6, 2.6))
    ax.scatter(d["ajustado"], d["residuo"], s=16, color=AZUL, zorder=3)
    ax.axhline(0, color=ROJO, lw=1)
    ax.set_xlabel("Valor ajustado (g/dm³)")
    ax.set_ylabel("Residuo (g/dm³)")
    rej(ax)
    coma(ax)
    fig.tight_layout()
    return png(fig)


def fig_independencia(J):
    d = _res(J)
    o = np.argsort(d["orden_corrida"])
    e = d["residuo"][o]
    orden = d["orden_corrida"][o]
    fig, ax = plt.subplots(1, 1, figsize=(4.6, 2.5))
    ax.plot(orden, e, "o-", color=AZUL, ms=3.5, lw=0.8)
    ax.axhline(0, color=ROJO, lw=1)
    ax.set_xlabel("Orden de corrida")
    ax.set_ylabel("Residuo (g/dm³)")
    rej(ax)
    coma(ax)
    fig.tight_layout()
    return png(fig)


def fig_dispersion(J):
    """Gráfica de probabilidad normal de F* = ln(S²(i+)/S²(i−)) (Montgomery, 2004, §6-5, ecs. 6-24 y 6-25); la recta pasa por los cuartiles. Se rotulan los cuatro términos que se apartan (BT, DT, C y BD)."""
    t = sorted(J["M1"]["supuestos"]["dispersion"]["tabla"], key=lambda r: r["F_estrella"])
    f = np.array([r["F_estrella"] for r in t])
    n = len(f)
    z = stats.norm.ppf((np.arange(1, n + 1) - 0.5) / n)
    q1, q3 = np.percentile(f, [25, 75])
    sl = (q3 - q1) / (stats.norm.ppf(0.75) - stats.norm.ppf(0.25))
    ic = q1 - sl * stats.norm.ppf(0.25)
    fig, ax = plt.subplots(1, 1, figsize=(4.6, 3.1))
    ax.scatter(f, z, s=16, color=AZUL, zorder=3)
    zz = np.array([z[0] - 0.2, z[-1] + 0.2])
    ax.plot(sl * zz + ic, zz, color=ROJO, lw=1)
    dx = {"BT": (6, -3), "DT": (-6, -3), "C": (-6, -3), "BD": (6, -3)}   # términos que se apartan de la recta
    for r, zi in zip(t, z):
        if r["termino"] in dx:
            ha = "left" if dx[r["termino"]][0] > 0 else "right"
            ax.annotate(r["termino"], (r["F_estrella"], zi), xytext=dx[r["termino"]], textcoords="offset points", fontsize=8, ha=ha, color="#0b0b0b")
    ax.set_xlabel("Estadístico de dispersión $F^*$")
    ax.set_ylabel("Cuantil normal teórico")
    ax.grid(color=REJILLA, linewidth=0.6)
    ax.set_axisbelow(True)
    coma(ax)
    fig.tight_layout()
    return png(fig)


FIGURAS = {"res_ajustados": fig_res_ajustados, "independencia": fig_independencia, "dispersion": fig_dispersion}

if __name__ == "__main__":
    J = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    for k, f in FIGURAS.items():
        open(os.path.join(out, f"{k}.png"), "wb").write(f(J))
    print("figuras:", ", ".join(FIGURAS), "->", out)
