"""Análisis de la medición definitiva (27 oct, 28 oct y 29 oct 2026): tres libros, 9 réplicas por corriente.

Para cada traza reproduce el ancho a media altura del libro (fondo de 2 lecturas por ala, cruces a 0,5
interpolados), ajusta por mínimos cuadrados la autocorrelación de un pulso sech² y la de un pulso
gaussiano, y resume por corriente: n, media, S, CV, prueba t de una muestra frente a τ0 (dos colas),
IC 95 %, supuestos (Shapiro-Wilk, Anderson-Darling, Durbin-Watson sobre el orden de medición),
potencia alcanzada y δ detectable. Diagnósticos descriptivos entre corrientes: Bartlett, Levene,
ANOVA de un factor y razón media/τ0. Escribe un JSON.

Uso: .venv/bin/python scripts/trabajo-practico/analiza_medicion.py <carpeta medicion> <salida.json>
"""
import json
import sys
from datetime import time

import numpy as np
import openpyxl
from scipy import optimize, stats

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from analiza_piloto import (CONV, F_GAUSS, F_SECH, K_SECH, ajuste, fwhm_excel, g_gauss,  # noqa: E402
                            g_sech2, potencia, delta_det)

LIBROS = [("I1", 5, "Medicion_5A_Autocorrelador.xlsx", "martes 27 de octubre de 2026", 107.0, 218),
          ("I2", 6, "Medicion_6A_Autocorrelador.xlsx", "miércoles 28 de octubre de 2026", 76.0, 378),
          ("I3", 7, "Medicion_7A_Autocorrelador.xlsx", "jueves 29 de octubre de 2026", 54.0, 579)]
ALFA, DELTA = 0.05, 10.0


def mins(a, b):
    if not (isinstance(a, time) and isinstance(b, time)):
        return None
    return (b.hour * 60 + b.minute) - (a.hour * 60 + a.minute)


def hhmm(t):
    return t.strftime("%H:%M") if isinstance(t, time) else None


def durbin_watson(e):
    e = np.asarray(e)
    return float(((e[1:] - e[:-1]) ** 2).sum() / (e ** 2).sum())


def leer_libro(ruta):
    wb = openpyxl.load_workbook(ruta, data_only=True)
    reg = wb["Registro"]
    fecha, encendido, temp = reg.cell(4, 2).value, reg.cell(4, 5).value, reg.cell(4, 9).value
    trazas = []
    for r in range(7, 19):
        hoja = reg.cell(r, 2).value
        ws = wb[hoja]
        x, y = [], []
        for rr in range(2, 24):
            a, b = ws.cell(rr, 1).value, ws.cell(rr, 2).value
            if isinstance(a, (int, float)) and isinstance(b, (int, float)):
                x.append(float(a)); y.append(float(b))
        if len(y) < 5:
            continue
        trazas.append({"hoja": hoja, "n": reg.cell(r, 1).value, "inicio": reg.cell(r, 3).value,
                       "fin": reg.cell(r, 4).value, "potencia_mW": reg.cell(r, 7).value,
                       "valida": reg.cell(r, 9).value, "obs": reg.cell(r, 10).value,
                       "x": np.array(x), "y": np.array(y)})
    return {"fecha": fecha, "encendido": hhmm(encendido), "temperatura": temp}, trazas


def analizar_traza(t):
    x, y = t["x"], t["y"]
    tau = x * CONV
    d_ac, centro, k_in = fwhm_excel(tau, y)
    fs = ajuste(tau, y, g_sech2, F_SECH * d_ac, centro)
    fg = ajuste(tau, y, g_gauss, F_GAUSS * d_ac, centro)
    f_ala = (y[:2].mean() + y[-2:].mean()) / 2
    pico = y.max()
    # recorrido a cada lado del centro, en múltiplos de Δτ_AC
    izq, der = (centro - tau.min()) / d_ac, (tau.max() - centro) / d_ac
    out = {k: t[k] for k in ("hoja", "n", "potencia_mW", "valida", "obs")}
    out.update({"inicio": hhmm(t["inicio"]), "fin": hhmm(t["fin"]), "duracion_min": mins(t["inicio"], t["fin"]),
                "x": x.tolist(), "y": y.tolist(), "puntos": int(len(x)), "paso_fs": float(np.median(np.diff(tau))),
                "fwhm_fs": float(d_ac), "centro_fs": float(centro), "centro_um": float(centro / CONV),
                "lect_fwhm": k_in, "pico_W": float(pico), "fondo_W": float(f_ala),
                "pico_sobre_fondo": float(pico / f_ala) if f_ala > 0 else None,
                "recorrido_izq": float(izq), "recorrido_der": float(der),
                "taup_fwhm_sech": float(F_SECH * d_ac), "taup_fwhm_gauss": float(F_GAUSS * d_ac),
                "fit_sech": {k: float(v) for k, v in fs.items()}, "fit_gauss": {k: float(v) for k, v in fg.items()},
                "pico_fit_um": float(fs["centro"] / CONV)})
    return out


def resumen_grupo(v, tau0):
    v = np.asarray(v, float)
    n = v.size
    m, s = v.mean(), v.std(ddof=1)
    se = s / np.sqrt(n)
    t0 = (m - tau0) / se
    p2 = 2 * stats.t.sf(abs(t0), n - 1)
    tc = stats.t.ppf(1 - ALFA / 2, n - 1)
    sw = stats.shapiro(v)
    ad = stats.anderson(v, "norm")
    # valor P aproximado de Anderson-Darling (D'Agostino y Stephens 1986, caso media y varianza estimadas)
    a2 = ad.statistic * (1 + 0.75 / n + 2.25 / n ** 2)
    if a2 >= 0.6:
        p_ad = np.exp(1.2937 - 5.709 * a2 + 0.0186 * a2 ** 2)
    elif a2 >= 0.34:
        p_ad = np.exp(0.9177 - 4.279 * a2 - 1.38 * a2 ** 2)
    elif a2 >= 0.2:
        p_ad = 1 - np.exp(-8.318 + 42.796 * a2 - 59.938 * a2 ** 2)
    else:
        p_ad = 1 - np.exp(-13.436 + 101.14 * a2 - 223.73 * a2 ** 2)
    res = v - m
    z = stats.norm.ppf((np.arange(1, n + 1) - 0.375) / (n + 0.25))
    d = DELTA / s
    return {"n": int(n), "media": float(m), "S": float(s), "CV": float(100 * s / m), "EE": float(se),
            "tau0": tau0, "dif": float(m - tau0), "razon": float(m / tau0), "t0": float(t0), "gl": int(n - 1),
            "t_crit": float(tc), "P": float(p2), "IC": [float(m - tc * se), float(m + tc * se)],
            "rechaza": bool(abs(t0) > tc), "valores": v.tolist(),
            "shapiro_W": float(sw.statistic), "shapiro_P": float(sw.pvalue),
            "AD_A2": float(ad.statistic), "AD_A2_ajustado": float(a2), "AD_P": float(min(1.0, p_ad)),
            "DW": durbin_watson(res), "residuos": res.tolist(), "z_normal": z.tolist(),
            "potencia_delta10": float(potencia(n, d)), "delta_det": float(delta_det(n, s)) if delta_det(n, s) else None,
            "d_observado": float(abs(m - tau0) / s)}


def main(carpeta, salida):
    dias, todas = {}, []
    for cur, amp, archivo, fecha_txt, tau0, pfab in LIBROS:
        meta, trazas = leer_libro(f"{carpeta}/{archivo}")
        res = [analizar_traza(t) for t in trazas]
        for r in res:
            r.update({"corriente": cur, "I_A": amp, "tau0": tau0})
        inicios = [t["inicio"] for t in trazas if isinstance(t["inicio"], time)]
        entre = [mins(a, b) for a, b in zip(inicios[:-1], inicios[1:])]
        dur = [r["duracion_min"] for r in res if r["duracion_min"] and r["duracion_min"] > 0]
        dias[cur] = {"I_A": amp, "archivo": archivo, "fecha": fecha_txt, "tau0": tau0, "pot_fabrica_mW": pfab,
                     "encendido": meta["encendido"], "temperatura": meta["temperatura"],
                     "primera": hhmm(trazas[0]["inicio"]), "ultima_fin": hhmm(trazas[-1]["fin"]),
                     "duraciones_min": dur, "duracion_media": float(np.mean(dur)) if dur else None,
                     "entre_inicios_min": entre, "entre_inicios_media": float(np.mean(entre)) if entre else None,
                     "n_trazas": len(res), "n_validas": sum(1 for r in res if r["valida"] != "No"),
                     "trazas": res}
        todas += res
    estim = {"fit_sech": lambda r: r["fit_sech"]["tau_p"], "fit_gauss": lambda r: r["fit_gauss"]["tau_p"],
             "fwhm_sech": lambda r: r["taup_fwhm_sech"], "fwhm_gauss": lambda r: r["taup_fwhm_gauss"]}
    resumen = {}
    for nombre, f in estim.items():
        por = {}
        for cur, amp, _, _, tau0, _ in LIBROS:
            v = [f(r) for r in dias[cur]["trazas"] if r["valida"] != "No"]
            por[cur] = resumen_grupo(v, tau0)
        grupos = [np.array(por[c]["valores"]) for c in ("I1", "I2", "I3")]
        bart = stats.bartlett(*grupos)
        lev = stats.levene(*grupos, center="median")
        an = stats.f_oneway(*grupos)
        gm = np.concatenate(grupos).mean()
        ssb = sum(len(g) * (g.mean() - gm) ** 2 for g in grupos)
        ssw = sum(((g - g.mean()) ** 2).sum() for g in grupos)
        # Bonferroni para la afirmación global (tres pruebas)
        resumen[nombre] = {"por_corriente": por, "bartlett": [float(bart.statistic), float(bart.pvalue)],
                           "levene": [float(lev.statistic), float(lev.pvalue)],
                           "anova": {"F": float(an.statistic), "P": float(an.pvalue), "SSB": float(ssb), "SSW": float(ssw),
                                     "dfb": 2, "dfw": int(sum(len(g) for g in grupos) - 3)},
                           "alfa_bonferroni": ALFA / 3,
                           "S_combinada": float(np.sqrt(ssw / (sum(len(g) for g in grupos) - 3)))}
    # residuos globales (τp − media de su corriente) en el orden cronológico de medición, ajuste sech²
    orden = []
    for cur in ("I1", "I2", "I3"):
        m = resumen["fit_sech"]["por_corriente"][cur]["media"]
        for r in dias[cur]["trazas"]:
            if r["valida"] != "No":
                orden.append({"corriente": cur, "hoja": r["hoja"], "inicio": r["inicio"], "taup": r["fit_sech"]["tau_p"],
                              "res": r["fit_sech"]["tau_p"] - m})
    e = np.array([o["res"] for o in orden])
    globales = {"DW_global": durbin_watson(e), "n": len(e), "S_residual": float(e.std(ddof=3)),
                "shapiro_P": float(stats.shapiro(e).pvalue), "orden": orden}
    json.dump({"dias": dias, "resumen": resumen, "globales": globales,
               "constantes": {"CONV_fs_por_um": CONV, "F_SECH": F_SECH, "F_GAUSS": F_GAUSS, "K_SECH": K_SECH,
                              "alfa": ALFA, "delta": DELTA}}, open(salida, "w"), indent=1, default=str)
    for nombre, s in resumen.items():
        print(nombre)
        for c, p in s["por_corriente"].items():
            print(f"  {c}: n={p['n']} media={p['media']:.2f} S={p['S']:.2f} CV={p['CV']:.2f}% t0={p['t0']:.2f} P={p['P']:.2e} "
                  f"IC=[{p['IC'][0]:.2f},{p['IC'][1]:.2f}] razon={p['razon']:.3f} SW_P={p['shapiro_P']:.3f} AD_P={p['AD_P']:.3f} DW={p['DW']:.2f} "
                  f"pot={p['potencia_delta10']:.3f} ddet={p['delta_det']}")
        print("  bartlett", s["bartlett"], "levene", s["levene"], "anova", s["anova"], "Sp", s["S_combinada"])
    print("globales", {k: v for k, v in globales.items() if k != "orden"})
    for cur, d in dias.items():
        print(cur, d["fecha"], "enc", d["encendido"], "T", d["temperatura"], "dur", d["duraciones_min"], d["duracion_media"],
              "entre", d["entre_inicios_media"])
        for r in d["trazas"]:
            print(f"   {r['hoja']} {r['inicio']}-{r['fin']} pts={r['puntos']} fwhm={r['fwhm_fs']:.1f} lect={r['lect_fwhm']} "
                  f"sech={r['fit_sech']['tau_p']:.1f}±{r['fit_sech']['se_tau_p']:.1f} R2={r['fit_sech']['r2']:.4f} "
                  f"gauss={r['fit_gauss']['tau_p']:.1f} R2={r['fit_gauss']['r2']:.4f} pico@{r['pico_fit_um']:.0f}um "
                  f"p/f={r['pico_sobre_fondo']} rec={r['recorrido_izq']:.1f}/{r['recorrido_der']:.1f} val={r['valida']} pot={r['potencia_mW']}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
