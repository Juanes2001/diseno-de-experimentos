"""Figuras de la guía «Diseños robustos: teoría para estudiar».

Cada función devuelve un PNG en base64 listo para incrustar en el HTML. Las cifras del ejemplo del adhesivo se
leen de calculos.txt (misma carpeta); los modelos de Montgomery 11-6 usan los coeficientes impresos en el libro
(cap. 11, §11-7.2, ficha notas/montgomery/cap-11b-...). Los esquemas dicen en su pie que son esquemas.
"""
import base64
import io
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle
from matplotlib.ticker import FuncFormatter, ScalarFormatter
import numpy as np
from scipy import stats

AQUI = os.path.dirname(os.path.abspath(__file__))
for _f in ("/mnt/c/Windows/Fonts/arial.ttf", "/mnt/c/Windows/Fonts/arialbd.ttf"):
    if os.path.exists(_f):
        font_manager.fontManager.addfont(_f)
AZUL, NARANJA, VERDE, ROJO, VIOLETA = "#1F3864", "#eb6834", "#1baf7a", "#c0392b", "#5B3FD9"
TINTA, TINTA2, GRIS, REJILLA = "#0b0b0b", "#52514e", "#8a8984", "#e1e0d9"
plt.rcParams.update({"font.family": ["Arial", "DejaVu Sans"], "font.size": 9, "mathtext.fontset": "stix",
                     "axes.edgecolor": "#c3c2b7", "axes.labelcolor": TINTA2, "xtick.color": TINTA2,
                     "ytick.color": TINTA2, "axes.spines.top": False, "axes.spines.right": False,
                     "legend.frameon": False, "axes.grid": False})


def CF(v):
    """Etiqueta numérica con coma decimal."""
    return f"{v:g}".replace(".", ",").replace("-", "−")


def png(fig, dpi=170):
    for ax in fig.axes:  # coma decimal en todos los ejes numéricos
        for eje in (ax.xaxis, ax.yaxis):
            if isinstance(eje.get_major_formatter(), ScalarFormatter):
                eje.set_major_formatter(FuncFormatter(lambda v, _p: CF(v)))
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


# ---------------------------------------------------------------- datos del adhesivo (calculos.txt, bloque 4)
def datos_adhesivo():
    filas = []
    for ln in open(os.path.join(AQUI, "calculos.txt"), encoding="utf-8"):
        m = re.match(r"A=([+-]\d) B=([+-]\d) Z=([+-]\d)\s+rep1=([\d.]+)\s+rep2=([\d.]+)", ln)
        if m:
            a, b, z, r1, r2 = m.groups()
            filas.append((int(a), int(b), int(z), float(r1), float(r2)))
    assert len(filas) == 8
    A = np.array([f[0] for f in filas] * 2)
    B = np.array([f[1] for f in filas] * 2)
    Z = np.array([f[2] for f in filas] * 2)
    y = np.array([f[3] for f in filas] + [f[4] for f in filas])
    return A, B, Z, y


def ajuste_reducido():
    A, B, Z, y = datos_adhesivo()
    M = np.column_stack([np.ones(16), A, B, Z, A * Z])
    bt = np.linalg.lstsq(M, y, rcond=None)[0]
    res = y - M @ bt
    return A, B, Z, y, bt, res, M @ bt


# ---------------------------------------------------------------- figura: pérdida cuadrática
def fig_perdida():
    fig, ax = plt.subplots(figsize=(6.2, 3.0))
    EI, ES, m = -1.0, 1.0, 0.0
    y = np.linspace(-1.7, 1.7, 400)
    ax.plot(y, np.where((y < EI) | (y > ES), 1.0, 0.0), color=GRIS, lw=2, label="Enfoque tradicional: 0 dentro de especificaciones, 1 fuera")
    ax.plot(y, (y - m) ** 2, color=NARANJA, lw=2.2, label=r"Taguchi: $L(y)=k\,(y-m)^2$ (aquí $k=1$)")
    ax.axvline(m, color=AZUL, lw=1, ls=":")
    for x, t in ((EI, "EI"), (ES, "ES"), (m, "m (objetivo)")):
        ax.text(x, -0.17, t, ha="center", va="top", color=TINTA2, fontsize=8.5)
    ax.annotate("un valor dentro de EI–ES\npero lejos de m\nya cuesta algo", xy=(0.8, 0.64), xytext=(-0.5, 1.35),
                arrowprops=dict(arrowstyle="->", color=TINTA2), fontsize=8.5, color=TINTA2, bbox=dict(fc="white", ec="none", pad=1.5))
    ax.set_ylim(-0.02, 2.3)
    ax.set_xticks([])
    ax.set_ylabel("Pérdida (unidades relativas)")
    ax.set_xlabel("Característica de calidad  y", labelpad=26)
    ax.legend(loc="upper center", fontsize=8.2, bbox_to_anchor=(0.5, 1.2))
    return png(fig)


# ---------------------------------------------------------------- figura: interacción control × ruido (esquema)
def fig_interaccion():
    A, B, Z, y, bt, res, fit = ajuste_reducido()
    z = np.array([-1, 1])
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 2.9), sharey=True)
    for ax, delta, tit in ((axs[0], bt[4], "Con interacción A×Z (modelo del adhesivo)"),
                           (axs[1], 0.0, "Sin interacción (se fuerza $\\delta_{AZ}=0$)")):
        for a, col in ((-1, ROJO), (1, AZUL)):
            ax.plot(z, bt[0] + bt[1] * a + bt[3] * z + delta * a * z, color=col, lw=2.2, marker="o",
                    label=f"A = {'+' if a > 0 else '−'}1")
        ax.set_xticks([-1, 1]); ax.set_xticklabels(["Z = −1", "Z = +1"])
        ax.set_title(tit, fontsize=8.8, color=TINTA)
        ax.legend(fontsize=8, loc="upper left")
        ax.set_xlim(-1.3, 1.3)
    axs[0].set_ylabel("Resistencia predicha (N), B = 0")
    return png(fig)


# ---------------------------------------------------------------- figura: arreglos interno y externo (Gutiérrez Fig. 9.4)
PIG = [  # A..F, K L M (4 columnas del arreglo externo), y1..y4, media, s, S/R  (Gutiérrez, Fig. 9.4, pág. 303)
    ([1, 1, 1, 1, 1, 1], [36, 26, 24, 15], "25,25", "8,61", "−18,71"),
    ([1, 1, 1, 2, 2, 2], [32, 62, 24, 32], "37,50", "16,76", "−24,49"),
    ([1, 2, 2, 1, 1, 2], [34, 16, 25, 12], "21,75", "9,81", "−19,83"),
    ([1, 2, 2, 2, 2, 1], [10, 30, 26, 32], "24,50", "9,98", "−19,98"),
    ([2, 1, 2, 1, 2, 1], [33, 31, 27, 23], "28,50", "4,43", "−12,93"),
    ([2, 1, 2, 2, 1, 2], [34, 48, 26, 39], "36,75", "9,21", "−19,29"),
    ([2, 2, 1, 1, 2, 2], [26, 27, 18, 20], "22,75", "4,42", "−12,92"),
    ([2, 2, 1, 2, 1, 1], [28, 40, 21, 32], "30,25", "7,93", "−17,99"),
]
RUIDO = [(2, 1, 1), (1, 1, 2), (1, 2, 1), (2, 2, 2)]  # (K, L, M) por columna


def fig_arreglos():
    fig, ax = plt.subplots(figsize=(6.9, 3.9))
    ax.set_xlim(0, 15.6); ax.set_ylim(-0.2, 13.2); ax.axis("off")
    cw = 0.75
    # cabeceras
    ax.add_patch(Rectangle((0, 8.6), 6 * cw, 1.0, fc="#dfe6f5", ec=GRIS, lw=0.6))
    ax.text(3 * cw, 9.1, "Interno (control): L8", ha="center", va="center", fontsize=8.6, color=AZUL, weight="bold")
    for j, f in enumerate("ABCDEF"):
        ax.text(j * cw + cw / 2, 8.15, f, ha="center", va="center", fontsize=8.5, color=TINTA2)
    x0 = 6 * cw + 0.5
    ax.add_patch(Rectangle((x0, 11.6), 4 * 1.1, 1.0, fc="#fbe3d8", ec=GRIS, lw=0.6))
    ax.text(x0 + 2.2, 12.1, "Externo (ruido): L4", ha="center", va="center", fontsize=8.6, color=NARANJA, weight="bold")
    for j, (k, l, m) in enumerate(RUIDO):
        for i, (lab, v) in enumerate((("K", k), ("L", l), ("M", m))):
            ax.text(x0 + j * 1.1 + 0.55, 11.15 - 0.55 * i, f"{lab}={v}", ha="center", va="center", fontsize=7.8, color=TINTA2)
    ax.text(x0 + 2.2, 9.2, "respuesta y (color del pigmento)", ha="center", va="center", fontsize=8.2, color=TINTA2)
    xs = x0 + 4 * 1.1 + 0.25
    for j, t in enumerate(["ȳ", "s", "−10 log s²"]):
        ax.text(xs + j * 1.35 + 0.6, 9.2, t, ha="center", va="center", fontsize=8.4, color=VERDE, weight="bold")
    ys_all = np.array([r[1] for r in PIG], float)
    norm = (ys_all - ys_all.min()) / (ys_all.max() - ys_all.min())
    for i, (ctl, ys, mu, s, sn) in enumerate(PIG):
        yy = 7.4 - i * 0.92
        for j, v in enumerate(ctl):
            ax.add_patch(Rectangle((j * cw, yy - 0.42), cw, 0.84, fc="white", ec=REJILLA, lw=0.6))
            ax.text(j * cw + cw / 2, yy, str(v), ha="center", va="center", fontsize=8, color=TINTA)
        for j, v in enumerate(ys):
            c = plt.cm.Oranges(0.08 + 0.55 * norm[i, j])
            ax.add_patch(Rectangle((x0 + j * 1.1, yy - 0.42), 1.1, 0.84, fc=c, ec="white", lw=0.8))
            ax.text(x0 + j * 1.1 + 0.55, yy, str(v), ha="center", va="center", fontsize=8, color=TINTA)
        for j, t in enumerate((mu, s, sn)):
            ax.add_patch(Rectangle((xs + j * 1.35, yy - 0.42), 1.2, 0.84, fc="#e6f5ee", ec="white", lw=0.8))
            ax.text(xs + j * 1.35 + 0.6, yy, t, ha="center", va="center", fontsize=8, color=TINTA)
    ax.text(0, -0.15, "Cada fila del arreglo interno se corre en las 4 columnas del externo: 8 × 4 = 32 corridas.",
            fontsize=8, color=TINTA2, va="top")
    return png(fig)


# ---------------------------------------------------------------- figura: contornos de Montgomery 11-6
def fig_contornos_116():
    x2, x3 = np.meshgrid(np.linspace(-1, 1, 201), np.linspace(-1, 1, 201))
    media = 70.06 + 4.94 * x2 + 7.31 * x3
    poe = np.sqrt((10.81 - 9.06 * x2 + 8.31 * x3) ** 2 + 19.51)
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 3.6), sharey=True)
    cs = axs[0].contour(x2, x3, media, levels=np.arange(55, 90, 5), colors=AZUL, linewidths=1)
    axs[0].clabel(cs, fmt=CF, fontsize=7.5)
    axs[0].contour(x2, x3, media, levels=[75], colors=NARANJA, linewidths=2.2)
    axs[0].set_title("Media estimada $E_z(y)$", fontsize=9, color=TINTA)
    cs = axs[1].contour(x2, x3, poe, levels=[5, 5.5, 8, 12, 16, 20, 25], colors=VERDE, linewidths=1)
    axs[1].clabel(cs, fmt=CF, fontsize=7.5)
    axs[1].contour(x2, x3, poe, levels=[5.5], colors=NARANJA, linewidths=2.2)
    axs[1].set_title("Desviación transmitida (POE)", fontsize=9, color=TINTA)
    factible = (media >= 75) & (poe <= 5.5)
    for ax in axs:
        ax.contourf(x2, x3, factible, levels=[0.5, 1.5], colors=["#f6c6b0"], alpha=0.9)
        ax.set_xlabel("$x_2$ = concentración (codificada)")
        ax.plot([1], [0], "o", color=ROJO, ms=6, zorder=5)
        ax.set_xlim(-1, 1.04); ax.set_ylim(-1, 1)
    axs[0].set_ylabel("$x_3$ = velocidad de agitación (codificada)")
    return png(fig)


# ---------------------------------------------------------------- figuras del adhesivo
def fig_adhesivo_interaccion():
    A, B, Z, y, bt, res, fit = ajuste_reducido()
    fig, ax = plt.subplots(figsize=(4.6, 3.1))
    for a, col in ((-1, ROJO), (1, AZUL)):
        m = [y[(A == a) & (Z == z)].mean() for z in (-1, 1)]
        ax.plot([-1, 1], m, "o", color=col, ms=7, zorder=3)
        zz = np.array([-1, 1])
        ax.plot(zz, bt[0] + bt[1] * a + bt[3] * zz + bt[4] * a * zz, color=col, lw=2,
                label=f"A = {'+' if a > 0 else '−'}1")
    ax.axhline(50, color=GRIS, ls="--", lw=1)
    ax.text(1.28, 50.3, "meta 50 N", fontsize=8, color=TINTA2, ha="right")
    ax.set_xticks([-1, 1]); ax.set_xticklabels(["Z = −1\n(humedad baja)", "Z = +1\n(humedad alta)"])
    ax.set_xlim(-1.3, 1.3)
    ax.set_ylabel("Resistencia (N)")
    ax.legend(fontsize=8, loc="upper left")
    return png(fig)


def fig_adhesivo_contornos():
    A, B, Z, y, bt, res, fit = ajuste_reducido()
    mse = 1.1743  # CM del error del modelo reducido (calculos.txt)
    a, b = np.meshgrid(np.linspace(-1, 1.6, 261), np.linspace(-1, 1, 201))
    media = bt[0] + bt[1] * a + bt[2] * b
    sd = np.sqrt((bt[3] + bt[4] * a) ** 2 + mse)
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 3.4), sharey=True)
    cs = axs[0].contour(a, b, media, levels=[40, 42, 44, 46, 48, 52, 54, 56], colors=AZUL, linewidths=1)
    axs[0].clabel(cs, levels=[44, 46, 48], fmt=CF, fontsize=7.5)
    axs[0].contour(a, b, media, levels=[50], colors=NARANJA, linewidths=2.2)
    axs[0].set_title("Media estimada (N)", fontsize=9, color=TINTA)
    for nivel in (7, 5.5, 4, 2.5, 1.71):
        x = (bt[3] / -bt[4]) - np.sqrt(nivel ** 2 - mse) / abs(bt[4]) if nivel > 0 else 0
        x = (4.4062 - np.sqrt(nivel ** 2 - mse)) / 3.0812
        axs[1].axvline(x, color=VERDE, lw=1.1)
        axs[1].text(x - 0.03, 0.0, CF(nivel), rotation=90, ha="right", va="center", fontsize=7.5, color=VERDE,
                    bbox=dict(fc="white", ec="none", pad=0.8))
    axs[1].set_title("Desviación transmitida por Z (N)", fontsize=9, color=TINTA)
    for k, ax in enumerate(axs):
        ax.axvspan(1, 1.6, color="#d9d9d4", alpha=0.7, lw=0)
        ax.axvline(1.4299, color=GRIS, ls=":", lw=1)
        ax.plot([1], [-0.249], "o", color=ROJO, ms=6, zorder=5)
        ax.set_xlabel("A (codificado)")
    axs[0].text(1.215, 0.55, "fuera de la región explorada", rotation=90, ha="center", va="center", fontsize=6.8, color=TINTA2)
    axs[0].set_ylabel("B (codificado)")
    axs[1].text(1.4299 + 0.03, 0.9, "A = 1,43", rotation=90, fontsize=7.5, color=TINTA2, va="top", ha="left")
    return png(fig)


def fig_adhesivo_residuos():
    A, B, Z, y, bt, res, fit = ajuste_reducido()
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.8), gridspec_kw={"wspace": 0.38})
    axs[0].axhline(0, color=GRIS, lw=1)
    axs[0].plot(fit, res, "o", color=AZUL, ms=5)
    axs[0].set_xlabel("Valor ajustado (N)"); axs[0].set_ylabel("Residuo (N)")
    axs[0].set_title("Residuos contra ajustados", fontsize=9, color=TINTA)
    (osm, osr), (sl, ic, r) = stats.probplot(res, dist="norm")
    axs[1].plot(osm, osr, "o", color=AZUL, ms=5)
    axs[1].plot(osm, sl * np.array(osm) + ic, color=NARANJA, lw=1.6)
    axs[1].set_xlabel("Cuantil normal teórico"); axs[1].set_ylabel("Residuo ordenado (N)")
    axs[1].set_title("Gráfica de probabilidad normal", fontsize=9, color=TINTA)
    return png(fig)


def fig_cruzado():
    A, B, Z, y, bt, res, fit = ajuste_reducido()
    fig, ax = plt.subplots(figsize=(5.6, 2.9))
    pos = 0
    ticks, labs = [], []
    for a in (-1, 1):
        for b in (-1, 1):
            msk = (A == a) & (B == b)
            for z, col, mk in ((-1, ROJO, "o"), (1, AZUL, "s")):
                v = y[msk & (Z == z)]
                ax.plot([pos + (0.06 if z > 0 else -0.06)] * 2, v, mk, color=col, ms=6,
                        label=(f"Z = {'+' if z > 0 else '−'}1") if pos == 0 else None)
            ticks.append(pos); labs.append(f"A={'+' if a > 0 else '−'}1\nB={'+' if b > 0 else '−'}1")
            pos += 1
    ax.axhline(50, color=GRIS, ls="--", lw=1)
    ax.text(3.4, 50.4, "meta 50 N", fontsize=8, color=TINTA2, ha="right")
    ax.set_xticks(ticks); ax.set_xticklabels(labs)
    ax.set_ylabel("Resistencia (N)")
    ax.legend(fontsize=8, loc="lower right", ncol=2)
    return png(fig)


def todas():
    return {"perdida": fig_perdida(), "interaccion": fig_interaccion(), "arreglos": fig_arreglos(),
            "c116": fig_contornos_116(), "adh_int": fig_adhesivo_interaccion(), "adh_cont": fig_adhesivo_contornos(),
            "adh_res": fig_adhesivo_residuos(), "cruzado": fig_cruzado()}
