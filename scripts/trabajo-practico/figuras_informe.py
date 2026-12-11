"""Figuras del informe final del trabajo práctico (esquemas y resultados de la medición definitiva).

Las figuras de fundamentos (pulso, Fourier, modos, GDD, sinc, trazas, deconvolución, artefacto,
Ishikawa) se reutilizan de la exposición del 17 oct (figuras.py). Aquí van las nuevas: esquema del
autocorrelador, principio de la autocorrelación, flujo del proceso, diseño ejecutado, las 27 trazas con
sus ajustes, diagramas de puntos, orden de medición, supuestos, sensibilidad y comparación con el piloto.
Cada función devuelve un PNG en base64 listo para incrustar en el HTML.
"""
import base64
import io
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle
import numpy as np
from scipy import stats

from analiza_piloto import CONV, g_gauss, g_sech2, potencia

for _f in ("/mnt/c/Windows/Fonts/arial.ttf", "/mnt/c/Windows/Fonts/arialbd.ttf"):
    if os.path.exists(_f):
        font_manager.fontManager.addfont(_f)
FAM = ["Arial", "DejaVu Sans"]
AZUL, NARANJA, VERDE, ROJO, VIOLETA = "#1F3864", "#eb6834", "#1baf7a", "#c0392b", "#5B3FD9"
TINTA, TINTA2, GRIS, REJILLA = "#0b0b0b", "#52514e", "#8a8984", "#e1e0d9"
COLC = {"I1": "#2a78d6", "I2": "#eb6834", "I3": "#1baf7a"}
CUR = {"I1": "5 A", "I2": "6 A", "I3": "7 A"}
plt.rcParams.update({"font.family": FAM, "font.size": 9, "mathtext.fontset": "stix", "axes.edgecolor": "#c3c2b7",
                     "axes.labelcolor": TINTA2, "xtick.color": TINTA2, "ytick.color": TINTA2,
                     "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False})


def png(fig, dpi=170):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def estilo(ax, y=True):
    ax.grid(axis="y" if y else "both", color=REJILLA, linewidth=0.6)
    ax.set_axisbelow(True)


# ------------------------------------------------------------------ esquemas
def _caja(ax, x, y, w, h, texto, fc="#eef3fb", ec=AZUL, fs=8.5, lw=1.0):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=lw))
    ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center", fontsize=fs, color=TINTA)


def _flecha(ax, x1, y1, x2, y2, color=ROJO, lw=1.6, estilo_="-|>", ms=12):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=estilo_, color=color, lw=lw, mutation_scale=ms))


def esquema_autocorrelador():
    """Autocorrelador de intensidad tipo Michelson con brazo de retardo sobre micrómetro."""
    fig, ax = plt.subplots(figsize=(8.6, 4.6))
    ax.set_xlim(0, 12); ax.set_ylim(0, 6.2); ax.axis("off")
    # láser
    _caja(ax, 0.2, 2.5, 1.7, 1.0, "Láser de fibra\nCarmel CFL-05RFF\n780 nm · 50 MHz", fs=7.5)
    _flecha(ax, 1.9, 3.0, 3.55, 3.0)
    ax.text(2.7, 3.25, "pulso", fontsize=7.5, color=ROJO, ha="center")
    # divisor de haz
    ax.plot([3.4, 4.0], [2.7, 3.3], color=TINTA, lw=2.2)
    ax.text(4.25, 3.45, "Divisor\nde haz", fontsize=7.5, ha="left", color=TINTA2)
    # brazo fijo (arriba)
    _flecha(ax, 3.7, 3.1, 3.7, 4.9, lw=1.3)
    ax.plot([3.3, 4.1], [5.0, 5.0], color=TINTA, lw=2.6)
    ax.text(3.7, 5.25, "Espejo fijo (brazo 1)", fontsize=7.5, ha="center", color=TINTA2)
    _flecha(ax, 3.62, 4.85, 3.62, 3.2, lw=1.0, color="#e58a73")
    # brazo móvil (derecha) con retrorreflector
    _flecha(ax, 3.85, 3.0, 6.55, 3.0, lw=1.3)
    ax.add_patch(Polygon([[6.6, 2.45], [7.25, 3.0], [6.6, 3.55]], closed=True, fc="#dcdcdc", ec=TINTA, lw=1.4))
    _flecha(ax, 6.55, 2.85, 3.85, 2.85, lw=1.0, color="#e58a73")
    ax.add_patch(Rectangle((6.3, 1.75), 1.4, 0.45, fc="#f3f3f0", ec=TINTA2, lw=0.9))
    ax.text(7.0, 1.97, "micrómetro", fontsize=7, ha="center", va="center", color=TINTA2)
    _flecha(ax, 6.4, 1.45, 7.6, 1.45, color=AZUL, lw=1.2, estilo_="<|-|>", ms=9)
    ax.text(7.0, 1.1, "Δx (paso 10 µm)", fontsize=7.5, ha="center", color=AZUL)
    ax.text(6.95, 3.85, "Retrorreflector\n(brazo 2, móvil)", fontsize=7.5, ha="center", color=TINTA2)
    ax.text(5.2, 2.45, r"$\tau = 2\,\Delta x / c$ = 6,67 fs por µm", fontsize=8.5, ha="center", color=AZUL)
    # salida hacia abajo: lente, cristal, filtro, detector
    _flecha(ax, 3.7, 2.8, 3.7, 1.55, lw=1.3)
    ax.text(2.55, 1.95, "dos copias\ndel pulso", fontsize=7, ha="center", color=ROJO)
    ax.add_patch(Polygon([[3.45, 1.4], [3.95, 1.4], [3.7, 1.15]], closed=True, fc="#dbe9ff", ec=AZUL, lw=0.8))
    ax.add_patch(Polygon([[3.45, 1.4], [3.95, 1.4], [3.7, 1.65]], closed=True, fc="#dbe9ff", ec=AZUL, lw=0.8))
    ax.text(4.35, 1.4, "lente", fontsize=7.5, va="center", color=TINTA2)
    _flecha(ax, 3.7, 1.15, 3.7, 0.55, lw=1.2)
    # cristal y detector dibujados en línea horizontal inferior
    _caja(ax, 3.1, 0.05, 1.2, 0.45, "Cristal no lineal\n(SHG, 2ω)", fc="#f0e9ff", ec=VIOLETA, fs=6.8)
    _flecha(ax, 4.3, 0.28, 5.3, 0.28, color=VIOLETA, lw=1.4)
    ax.text(4.8, 0.62, "2ω (390 nm)", fontsize=7, ha="center", color=VIOLETA)
    _caja(ax, 5.3, 0.05, 1.1, 0.45, "Filtro\n(bloquea ω)", fc="#f3f3f0", ec=TINTA2, fs=6.8)
    _flecha(ax, 6.4, 0.28, 7.2, 0.28, color=VIOLETA, lw=1.4)
    _caja(ax, 7.2, 0.05, 1.5, 0.45, "Detector + medidor\nde potencia (W)", fc="#e8f6ef", ec=VERDE, fs=6.8)
    # lectura
    _flecha(ax, 8.7, 0.28, 9.3, 0.28, color=TINTA2, lw=1.0)
    ax2 = fig.add_axes([0.78, 0.1, 0.2, 0.38])
    t = np.linspace(-3.2, 3.2, 300)
    ax2.plot(t, g_sech2(t, 1.0), color=VIOLETA, lw=1.6)
    ax2.fill_between(t, g_sech2(t, 1.0), color=VIOLETA, alpha=0.12)
    ax2.set_xticks([]); ax2.set_yticks([])
    ax2.set_xlabel("retardo τ", fontsize=7, color=TINTA2); ax2.set_ylabel("señal SHG", fontsize=7, color=TINTA2)
    ax2.set_title("Traza de autocorrelación", fontsize=7.5, color=TINTA)
    ax.text(9.0, 5.6, "Cada lectura: posición del micrómetro x (µm)\ny potencia óptica del segundo armónico (W).\n"
            "22 posiciones de 0 a 210 µm = 1400 fs de retardo", fontsize=7.5, color=TINTA2, va="center")
    return png(fig)


def esquema_principio():
    """Dos copias del pulso desplazadas τ; el producto es lo que mide el cristal; su integral da A(τ)."""
    fig, axs = plt.subplots(1, 3, figsize=(9.2, 2.7))
    t = np.linspace(-220, 220, 1200)
    tp = 60.0
    I = 1 / np.cosh(1.7627 * t / tp) ** 2
    for ax, tau in zip(axs[:2], (0.0, 70.0)):
        I2 = 1 / np.cosh(1.7627 * (t - tau) / tp) ** 2
        ax.plot(t, I, color=ROJO, lw=1.6, label="I(t)")
        ax.plot(t, I2, color=AZUL, lw=1.6, ls="--", label="I(t − τ)")
        ax.fill_between(t, I * I2, color=VIOLETA, alpha=0.35, lw=0, label="I(t)·I(t − τ)")
        ax.set_title(f"retardo τ = {tau:.0f} fs", fontsize=9, loc="left")
        ax.set_xlabel("tiempo t (fs)"); ax.set_yticks([0, 0.5, 1]); estilo(ax)
    axs[0].legend(fontsize=7.5, loc="upper left")
    axs[0].set_ylabel("intensidad (normalizada)")
    taus = np.linspace(-220, 220, 400)
    A = np.array([(I * (1 / np.cosh(1.7627 * (t - s) / tp) ** 2)).sum() for s in taus])
    A /= A.max()
    axs[2].plot(taus, A, color=VIOLETA, lw=1.8)
    axs[2].fill_between(taus, A, color=VIOLETA, alpha=0.12, lw=0)
    fw = taus[A >= 0.5]
    axs[2].annotate("", xy=(fw.min(), 0.5), xytext=(fw.max(), 0.5), arrowprops=dict(arrowstyle="<->", color=TINTA, lw=1))
    axs[2].text(0, 0.56, r"$\Delta\tau_{AC}$ = 1,543 $\tau_p$", ha="center", fontsize=8.5)
    axs[2].plot([70, 70], [0, np.interp(70, taus, A)], color=AZUL, lw=0.9, ls=":")
    axs[2].set_title("A(τ) = ∫ I(t)·I(t − τ) dt", fontsize=9, loc="left")
    axs[2].set_xlabel("retardo τ (fs)"); axs[2].set_ylabel("señal integrada"); axs[2].set_yticks([0, 0.5, 1]); estilo(axs[2])
    fig.tight_layout()
    return png(fig)


def esquema_flujo():
    """Flujo completo: del pulso a la decisión estadística."""
    fig, ax = plt.subplots(figsize=(9.2, 2.0))
    ax.set_xlim(0, 12); ax.set_ylim(0, 2.4); ax.axis("off")
    pasos = [("Fijar la\ncorriente I", "#eef3fb", AZUL), ("Barrido del\nmicrómetro\n(22 posiciones)", "#eef3fb", AZUL),
             ("Lectura de la\npotencia SHG\n(traza)", "#f0e9ff", VIOLETA), ("Fondo y\nnormalización", "#f0e9ff", VIOLETA),
             ("Ajuste sech²\n→ Δτ_AC, τp", "#f0e9ff", VIOLETA), ("9 réplicas\n→ ȳ, S", "#fff4e5", NARANJA),
             ("Prueba t frente\na τ0 e IC 95 %", "#fff4e5", NARANJA), ("Decisión por\ncorriente", "#e8f6ef", VERDE)]
    w, g = 1.32, 0.19
    for i, (txt, fc, ec) in enumerate(pasos):
        x = 0.1 + i * (w + g)
        _caja(ax, x, 0.7, w, 1.1, txt, fc=fc, ec=ec, fs=7.3)
        if i < len(pasos) - 1:
            _flecha(ax, x + w, 1.25, x + w + g, 1.25, color=TINTA2, lw=1.0, ms=8)
    ax.text(0.1, 2.15, "Medición (laboratorio)", fontsize=8, color=AZUL, fontweight="bold")
    ax.text(0.1 + 2 * (w + g), 2.15, "Procesamiento de la traza (programa fijo)", fontsize=8, color=VIOLETA, fontweight="bold")
    ax.text(0.1 + 5 * (w + g), 2.15, "Diseño de comparación simple", fontsize=8, color=NARANJA, fontweight="bold")
    ax.text(0.1, 0.3, "Variable respuesta: τp (fs) · Patrón: τ0 de la hoja de pruebas de fábrica · Caso 2 de Montgomery (una media, σ desconocida)",
            fontsize=7.5, color=TINTA2)
    return png(fig)


def esquema_diseno(dias):
    """Plan balanceado del protocolo frente al plan ejecutado (una corriente por día)."""
    fig, axs = plt.subplots(1, 2, figsize=(9.2, 2.9), gridspec_kw=dict(width_ratios=[1, 1.35]))
    ax = axs[0]
    ax.set_xlim(0, 4); ax.set_ylim(0, 4); ax.axis("off")
    ax.set_title("Plan del protocolo (balanceado)", fontsize=9, loc="left", color=AZUL)
    for j, d in enumerate(["día 1", "día 2", "día 3"]):
        ax.text(1.5 + j, 3.55, d, ha="center", fontsize=8, color=TINTA2)
        for i, c in enumerate(["I1", "I2", "I3"]):
            ax.add_patch(Rectangle((1.05 + j, 2.55 - i), 0.9, 0.9, fc=COLC[c], alpha=0.25, ec=COLC[c]))
            ax.text(1.5 + j, 3.0 - i, "3 rép.\nsorteadas", ha="center", va="center", fontsize=7, color=TINTA)
    for i, c in enumerate(["I1", "I2", "I3"]):
        ax.text(0.9, 3.0 - i, f"{CUR[c]}", ha="right", va="center", fontsize=8.5, color=COLC[c], fontweight="bold")
    ax.text(0.1, 0.25, "El día queda balanceado: entra al error\ny se puede tratar como bloque", fontsize=7.5, color=TINTA2)
    ax = axs[1]
    ax.set_xlim(0, 5.5); ax.set_ylim(0, 4); ax.axis("off")
    ax.set_title("Plan ejecutado (una corriente por día)", fontsize=9, loc="left", color=ROJO)
    fechas = {"I1": "mar 27 oct", "I2": "mié 28 oct", "I3": "jue 29 oct"}
    for j, c in enumerate(["I1", "I2", "I3"]):
        d = dias[c]
        ax.text(1.5 + j * 1.3, 3.55, fechas[c], ha="center", fontsize=8, color=TINTA2)
        for i, cc in enumerate(["I1", "I2", "I3"]):
            if cc == c:
                ax.add_patch(Rectangle((1.05 + j * 1.3, 2.55 - i), 0.9, 0.9, fc=COLC[c], alpha=0.35, ec=COLC[c]))
                ax.text(1.5 + j * 1.3, 3.0 - i, f"9 rép.\n{d['primera']}–{d['ultima_fin'] or '…'}", ha="center", va="center", fontsize=6.8)
            else:
                ax.add_patch(Rectangle((1.05 + j * 1.3, 2.55 - i), 0.9, 0.9, fc="white", ec=REJILLA, ls="--"))
                ax.text(1.5 + j * 1.3, 3.0 - i, "—", ha="center", va="center", fontsize=8, color=GRIS)
    for i, c in enumerate(["I1", "I2", "I3"]):
        ax.text(0.9, 3.0 - i, f"{CUR[c]}", ha="right", va="center", fontsize=8.5, color=COLC[c], fontweight="bold")
    ax.text(0.1, 0.25, "El día queda confundido con la corriente: lo que cambie\nentre días no se puede separar del efecto de la corriente",
            fontsize=7.5, color=ROJO)
    fig.tight_layout()
    return png(fig)


# ------------------------------------------------------------------ resultados
def fig_trazas(dias, cur):
    d = dias[cur]
    fig, axs = plt.subplots(3, 3, figsize=(9.0, 7.6))
    for ax, t in zip(axs.flat, d["trazas"]):
        x, y = np.array(t["x"]), np.array(t["y"])
        tau = x * CONV
        esc = 10 ** np.floor(np.log10(max(y.max(), 1e-12)))
        ax.plot(tau, y / esc, "o", ms=3.6, color=TINTA2, mfc="white", mew=1.0, label="Lecturas", zorder=3)
        tt = np.linspace(tau.min(), tau.max(), 400)
        for clave, g, col, nombre in (("fit_sech", g_sech2, COLC[cur], "Ajuste sech²"), ("fit_gauss", g_gauss, GRIS, "Ajuste gaussiano")):
            f = t[clave]
            ax.plot(tt, (f["B"] + f["A"] * g(tt - f["centro"], f["tau_p"])) / esc, color=col, lw=1.5 if clave == "fit_sech" else 1.0,
                    ls="-" if clave == "fit_sech" else "--", label=nombre)
        ax.set_title(f"{t['hoja']} · {t['inicio']} · τp = {t['fit_sech']['tau_p']:.1f} fs · R² = {t['fit_sech']['r2']:.3f}".replace(".", ","),
                     fontsize=7.5, loc="left", color=TINTA)
        ax.set_xlabel("Retardo τ (fs)", fontsize=7.5); ax.set_ylabel(f"Potencia (×{esc:.0e} W)", fontsize=7)
        ax.tick_params(labelsize=7); estilo(ax)
    h, l = axs.flat[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, fontsize=8, bbox_to_anchor=(0.5, -0.005))
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    return png(fig, dpi=150)


def fig_puntos(res):
    fig, ax = plt.subplots(figsize=(7.4, 3.9))
    xs = {"I1": 5, "I2": 6, "I3": 7}
    for c in ("I1", "I2", "I3"):
        p = res[c]
        v = np.array(p["valores"])
        jit = np.linspace(-0.12, 0.12, v.size)
        ax.plot(xs[c] + jit, v, "o", ms=5.5, color=COLC[c], mec="white", mew=0.8, zorder=3)
        ax.errorbar(xs[c] + 0.3, p["media"], yerr=[[p["media"] - p["IC"][0]], [p["IC"][1] - p["media"]]], fmt="s", ms=5,
                    color=TINTA, capsize=4, lw=1.2, zorder=4)
        ax.plot([xs[c] - 0.25, xs[c] + 0.25], [p["tau0"]] * 2, color=ROJO, lw=3, zorder=4)
        ax.text(xs[c] + 0.3, p["tau0"], f"τ0 = {p['tau0']:.0f} fs", fontsize=7.5, color=ROJO, ha="left", va="center")
        ax.text(xs[c] + 0.38, p["media"], f"ȳ = {p['media']:.1f}".replace(".", ","), fontsize=7.5, color=TINTA, va="center")
    ax.plot([], [], "o", color=GRIS, label="τp de cada réplica (ajuste sech²)")
    ax.plot([], [], "s", color=TINTA, label="media e IC del 95 %")
    ax.plot([], [], "-", color=ROJO, lw=3, label="τ0 hoja de pruebas de fábrica")
    ax.set_xticks([5, 6, 7]); ax.set_xticklabels(["I1 · 5 A", "I2 · 6 A", "I3 · 7 A"]); ax.set_xlim(4.5, 7.9)
    ax.set_ylim(0, 240); ax.set_ylabel("Ancho de pulso τp (fs)"); estilo(ax)
    ax.legend(fontsize=7.5, loc="upper right")
    fig.tight_layout()
    return png(fig)


def fig_orden(dias, res):
    fig, axs = plt.subplots(1, 3, figsize=(9.2, 3.0))
    for ax, c in zip(axs, ("I1", "I2", "I3")):
        d = dias[c]
        v = [t["fit_sech"]["tau_p"] for t in d["trazas"]]
        lab = [t["inicio"] for t in d["trazas"]]
        ax.plot(range(1, len(v) + 1), v, "o-", color=COLC[c], ms=5, lw=1.0, mec="white")
        ax.axhline(res[c]["media"], color=TINTA, lw=0.9, ls="--")
        ax.set_xticks(range(1, len(v) + 1)); ax.set_xticklabels(lab, rotation=60, fontsize=6.5)
        ax.set_title(f"{CUR[c]} · {d['fecha'].split(' de ')[0]} {d['fecha'].split(' de ')[1]}", fontsize=8.5, loc="left", color=COLC[c])
        ax.set_xlabel("réplica (hora de inicio)", fontsize=7.5); estilo(ax)
    axs[0].set_ylabel("τp (fs), ajuste sech²")
    fig.tight_layout()
    return png(fig)


def fig_normal(res):
    fig, axs = plt.subplots(1, 3, figsize=(9.2, 3.0))
    for ax, c in zip(axs, ("I1", "I2", "I3")):
        p = res[c]
        v = np.sort(np.array(p["valores"]))
        z = np.array(p["z_normal"])
        ax.plot(v, z, "o", color=COLC[c], ms=5.5, mec="white", zorder=3)
        sl, ic, *_ = stats.linregress(v, z)
        xx = np.linspace(v.min(), v.max(), 10)
        ax.plot(xx, ic + sl * xx, color=TINTA2, lw=0.9)
        ax.set_title(f"{CUR[c]} · Shapiro-Wilk P = {p['shapiro_P']:.3f} · A² = {p['AD_A2']:.2f} (P ≈ {p['AD_P']:.3f})".replace(".", ","),
                     fontsize=7.6, loc="left")
        ax.set_xlabel("τp (fs)", fontsize=7.5); estilo(ax, y=False)
    axs[0].set_ylabel("puntuación normal z")
    fig.tight_layout()
    return png(fig)


def fig_residuos(globales):
    o = globales["orden"]
    fig, ax = plt.subplots(figsize=(9.0, 2.8))
    k = np.arange(1, len(o) + 1)
    for c in ("I1", "I2", "I3"):
        idx = [i for i, r in enumerate(o) if r["corriente"] == c]
        ax.plot(k[idx], [o[i]["res"] for i in idx], "o-", color=COLC[c], ms=4.5, lw=0.8, mec="white", label=CUR[c])
    ax.axhline(0, color=TINTA2, lw=0.8)
    ax.set_xticks(k); ax.set_xticklabels([f"{r['hoja']}" for r in o], rotation=90, fontsize=6.5)
    ax.set_ylabel("τp − media de su corriente (fs)"); ax.set_xlabel("orden cronológico de medición (27 oct → 28 oct → 29 oct)", fontsize=8)
    ax.legend(fontsize=7.5, loc="lower left", ncol=3); estilo(ax)
    ax.text(0.99, 0.95, f"Durbin-Watson = {globales['DW_global']:.2f}".replace(".", ","), transform=ax.transAxes, ha="right", fontsize=8, color=TINTA2)
    fig.tight_layout()
    return png(fig)


def fig_piloto(res, pil):
    fig, ax = plt.subplots(figsize=(7.0, 3.4))
    xs = {"I1": 5, "I2": 6, "I3": 7}
    for c in ("I1", "I2", "I3"):
        p, q = res[c], pil[c]
        ax.plot([xs[c] - 0.15] * len(q["valores"]), q["valores"], "o", color=GRIS, ms=5, mec="white", zorder=3)
        ax.plot([xs[c] + 0.15] * len(p["valores"]), p["valores"], "o", color=COLC[c], ms=5, mec="white", zorder=3)
        ax.plot([xs[c] - 0.3, xs[c] + 0.3], [p["tau0"]] * 2, color=ROJO, lw=3)
    ax.plot([], [], "o", color=GRIS, label="piloto, 24 oct (sin R01)")
    ax.plot([], [], "o", color=AZUL, label="medición definitiva (27, 28 y 29 oct)")
    ax.plot([], [], "-", color=ROJO, lw=3, label="τ0 de fábrica")
    ax.set_xticks([5, 6, 7]); ax.set_xticklabels(["5 A", "6 A", "7 A"]); ax.set_xlim(4.5, 7.6); ax.set_ylim(0, 240)
    ax.set_ylabel("τp (fs), ajuste sech²"); ax.legend(fontsize=7.5, loc="upper right"); estilo(ax)
    fig.tight_layout()
    return png(fig)


def fig_gdd(res):
    """Ensanchamiento por dispersión (fórmula gaussiana) y los puntos medidos."""
    fig, ax = plt.subplots(figsize=(7.0, 3.6))
    tin = np.linspace(40, 130, 200)
    for G, col in ((1000, "#9fb3c8"), (2500, "#6c8eb4"), (4000, "#3b6aa0"), (7000, AZUL)):
        ax.plot(tin, tin * np.sqrt(1 + (4 * np.log(2) * G / tin ** 2) ** 2), color=col, lw=1.2, label=f"GDD = {G} fs²")
    ax.plot(tin, tin, color=GRIS, lw=0.9, ls=":", label="sin dispersión")
    ax.plot(tin, 2 * tin, color=ROJO, lw=0.9, ls="--", label="τ_sal = 2 τ_ent")
    for c in ("I1", "I2", "I3"):
        p = res[c]
        ax.plot(p["tau0"], p["media"], "o", color=COLC[c], ms=7, mec="white", zorder=4)
        ax.text(p["tau0"] + 2, p["media"] + 5, CUR[c], fontsize=8, color=COLC[c])
    ax.set_xlabel("ancho de entrada τ_ent = τ0 de fábrica (fs)"); ax.set_ylabel("ancho de salida τ_sal (fs)")
    ax.set_ylim(0, 260); ax.legend(fontsize=7, loc="upper left", ncol=2); estilo(ax)
    fig.tight_layout()
    return png(fig)


def fig_oc(res):
    """Potencia de la prueba t de una muestra contra δ, con n = 9 y la S observada de cada corriente."""
    fig, ax = plt.subplots(figsize=(7.0, 3.4))
    dl = np.linspace(0.5, 30, 120)
    for c in ("I1", "I2", "I3"):
        s = res[c]["S"]
        ax.plot(dl, [potencia(9, d / s) for d in dl], color=COLC[c], lw=1.5, label=f"{CUR[c]}: S = {s:.2f} fs".replace(".", ","))
    ax.plot(dl, [potencia(9, d / 7.13) for d in dl], color=GRIS, lw=1.2, ls="--", label="protocolo: σ = 7,13 fs")
    ax.axvline(10, color=ROJO, lw=0.9, ls=":"); ax.text(10.3, 0.1, "δ = 10 fs", color=ROJO, fontsize=8)
    ax.axhline(0.9, color=TINTA2, lw=0.7, ls=":"); ax.text(27, 0.92, "0,90", fontsize=7.5, color=TINTA2)
    ax.set_xlabel("diferencia verdadera δ = |μ − τ0| (fs)"); ax.set_ylabel("potencia 1 − β (n = 9, α = 0,05)")
    ax.set_ylim(0, 1.05); ax.legend(fontsize=7.5, loc="lower right"); estilo(ax)
    fig.tight_layout()
    return png(fig)


def fig_fabrica():
    """Tabla 5 de la hoja de pruebas: ancho y potencia contra corriente de bombeo."""
    I = [3, 4, 5, 6, 7, 7.23]; tp = [248, 170, 107, 76, 54, 51]; P = [44, 114, 218, 378, 579, 607]
    fig, ax = plt.subplots(figsize=(6.4, 3.0))
    ax.plot(I, tp, "o-", color=ROJO, ms=5, lw=1.2, label="ancho de pulso τ0 (fs)")
    for i, c in zip([5, 6, 7], ["I1", "I2", "I3"]):
        ax.plot(i, tp[I.index(i)], "o", ms=9, mfc="none", mec=COLC[c], mew=1.6)
    ax.set_xlabel("corriente de bombeo del amplificador (A)"); ax.set_ylabel("ancho de pulso τ0 (fs)", color=ROJO); estilo(ax)
    ax2 = ax.twinx(); ax2.plot(I, P, "s--", color=AZUL, ms=4, lw=1.0, label="potencia media (mW)")
    ax2.set_ylabel("potencia (mW)", color=AZUL); ax2.spines["right"].set_visible(True); ax2.spines["top"].set_visible(False)
    ax.set_title("Círculos: los tres niveles del experimento", fontsize=8, loc="left", color=TINTA2)
    fig.tight_layout()
    return png(fig)


def fig_dispersion(E, caso="lente LA1131-B (5,3 mm), espejos sin dispersión"):
    """Dos paneles (sech² y gaussiana): por nivel, barras de ancho de entrada (fábrica), ancho que reportaría el
    autocorrelador según la estimación de dispersión (ajuste con GVM) y ancho medido. Cifras del JSON de la estimación."""
    res = E["un_paso_sech2_vs_gauss"][caso]["resultados"]
    niveles = ["5 A", "6 A", "7 A"]
    series = (("tau_entrada_fs", "Entrada (hoja de fábrica; en la gaussiana, reinterpretada)", "#b9b8b0"),
              ("tau_ajustado_con_GVM_fs", "Estimado que reportaría el autocorrelador", COLC["I1"]),
              ("tau_medido_fs", "Medido", NARANJA))
    fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.7), sharey=True)
    w = 0.26
    for ax, (clave, titulo) in zip(axs, (("sech2", "Pulso sech² (ajuste sech²)"), ("gauss", "Pulso gaussiano (ajuste gaussiano)"))):
        x = np.arange(len(niveles))
        for k, (campo, etq, col) in enumerate(series):
            v = [res[clave][n][campo] for n in niveles]
            b = ax.bar(x + (k - 1) * (w + 0.02), v, w, color=col, label=etq, zorder=3)
            for xi, vi in zip(x + (k - 1) * (w + 0.02), v):
                ax.text(xi, vi + 3, f"{vi:.1f}".replace(".", ","), ha="center", va="bottom", fontsize=6.6, color=TINTA2)
        ax.set_xticks(x); ax.set_xticklabels(niveles); ax.set_title(titulo, fontsize=9, color=TINTA)
        ax.set_ylim(0, 275); estilo(ax)
    axs[0].set_ylabel("Ancho de pulso (fs)")
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, fontsize=7, bbox_to_anchor=(0.5, -0.04))
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    return png(fig)
