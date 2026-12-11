#!/usr/bin/env python3
"""Estimación de la dispersión acumulada en el autocorrelador (trabajo práctico).

No es una medición: es un cálculo a partir de las referencias de catálogo de cada elemento
(espejos PF10-03-P01 y BB1-E03, cubo BS014, cristal BBO de 1 mm) para un pulso de 780 nm.

Qué calcula
  1. GVD y TOD de cada material con su ecuación de Sellmeier (N-BK7, sílice fundida, BBO, aire).
  2. Presupuesto de GDD por brazo hasta el cristal, en varios escenarios de geometría.
  3. Propagación numérica (FFT) de un pulso sech² limitado por transformada con el ancho de
     fábrica (107 / 76 / 54 fs) y la autocorrelación que vería el montaje, con y sin el filtro
     por desajuste de velocidades de grupo (GVM) del BBO de 1 mm.
  4. Problema inverso: qué GDD haría falta para explicar los anchos medidos (213 / 157 / 151 fs).

Salida: trabajo-practico/dispersion/estimacion_dispersion.json y un resumen por consola.
"""
import json
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

C = 299.792458  # nm/fs
LAM0 = 780.0  # nm
RAIZ = Path(__file__).resolve().parents[2]
SALIDA = RAIZ / "trabajo-practico" / "dispersion" / "estimacion_dispersion.json"

# ---------------------------------------------------------------- índices de refracción (λ en µm)


def n_bk7(l):  # SCHOTT AG, hoja de datos N-BK7 517642.251
    B = (1.03961212, 0.231792344, 1.01046945)
    Cc = (0.00600069867, 0.0200179144, 103.560653)
    return np.sqrt(1 + sum(b * l**2 / (l**2 - c) for b, c in zip(B, Cc)))


def n_silice(l):  # Malitson 1965
    B = (0.6961663, 0.4079426, 0.8974794)
    L = (0.0684043, 0.1162414, 9.896161)
    return np.sqrt(1 + sum(b * l**2 / (l**2 - x**2) for b, x in zip(B, L)))


def n_bbo_o(l):  # Eimerl et al. 1987
    return np.sqrt(2.7359 + 0.01878 / (l**2 - 0.01822) - 0.01354 * l**2)


def n_bbo_e(l):
    return np.sqrt(2.3753 + 0.01224 / (l**2 - 0.01667) - 0.01516 * l**2)


def n_bbo_e_theta(l, theta):
    no, ne = n_bbo_o(l), n_bbo_e(l)
    return 1 / np.sqrt(np.cos(theta) ** 2 / no**2 + np.sin(theta) ** 2 / ne**2)


def n_aire(l):  # Edlén actualizada (Birch y Downs, 1993), aire seco estándar 15 °C, 101 325 Pa
    s2 = 1 / l**2
    return 1 + 1e-8 * (8342.54 + 2406147 / (130 - s2) + 15998 / (38.9 - s2))


def derivadas_k(n_fun, lam_nm=LAM0):
    """Devuelve (n, n_g, GVD [fs²/mm], TOD [fs³/mm]) por diferencias finitas en ω."""
    w0 = 2 * np.pi * C / lam_nm  # rad/fs
    h = w0 * 2e-3

    def k(w):  # rad/mm
        lam_um = 2 * np.pi * C / w / 1000
        return n_fun(lam_um) * w / (C * 1e-6)

    ks = [k(w0 + i * h) for i in (-2, -1, 0, 1, 2)]
    k1 = (ks[3] - ks[1]) / (2 * h)
    k2 = (ks[3] - 2 * ks[2] + ks[1]) / h**2
    k3 = (ks[4] - 2 * ks[3] + 2 * ks[1] - ks[0]) / (2 * h**3)
    return float(n_fun(lam_nm / 1000)), float(k1 * C * 1e-6), float(k2), float(k3)


# ---------------------------------------------------------------- pulso y autocorrelación

N, DT = 8192, 1.0  # fs
T = (np.arange(N) - N // 2) * DT
W = 2 * np.pi * np.fft.fftfreq(N, DT)  # rad/fs, relativa a la portadora


def fwhm(x, y):
    y = y - y.min()
    m = y.max() / 2
    i = np.where(y >= m)[0]
    a, b = i[0], i[-1]
    xa = x[a - 1] + (m - y[a - 1]) * (x[a] - x[a - 1]) / (y[a] - y[a - 1])
    xb = x[b] + (m - y[b]) * (x[b + 1] - x[b]) / (y[b + 1] - y[b])
    return float(xb - xa)


def pulso_sech(tau_fwhm):
    return 1 / np.cosh(1.762747 * T / tau_fwhm)  # campo; intensidad sech²


def propaga(campo, gdd, tod=0.0):
    return np.fft.ifft(np.fft.fft(campo) * np.exp(1j * (gdd * W**2 / 2 + tod * W**3 / 6)))


def autocorrelacion(campo_a, campo_b=None, gvm_l=0.0, paso=2, rango=900):
    """Autocorrelación de intensidad no colineal (sin fondo). gvm_l = GVM·L del cristal en fs:
    el campo de segundo armónico se filtra con sinc(gvm_l·Ω/2) antes de integrar la energía."""
    if campo_b is None:
        campo_b = campo_a
    fb = np.fft.fft(campo_b)
    filtro = np.sinc(gvm_l * W / 2 / np.pi)
    taus = np.arange(-rango, rango + paso, paso, dtype=float)
    s = np.empty_like(taus)
    for i, tau in enumerate(taus):
        b = np.fft.ifft(fb * np.exp(-1j * W * tau))
        s[i] = np.sum(np.abs(np.fft.fft(campo_a * b) * filtro) ** 2)
    return taus, s / s.max()


K_SECH = 0.6482  # τp = 0,648·τ_AC para sech² (el fabricante usa 0,65)


def ancho_aparente(tau0, gdd_a, gdd_b=None, tod=0.0, gvm_l=0.0):
    """Ancho que reportaría el autocorrelador (FWHM de la traza × 0,648) y ancho real del pulso."""
    e0 = pulso_sech(tau0)
    ea = propaga(e0, gdd_a, tod)
    eb = ea if gdd_b is None else propaga(e0, gdd_b, tod)
    taus, s = autocorrelacion(ea, eb, gvm_l)
    return K_SECH * fwhm(taus, s), fwhm(T, np.abs(ea) ** 2)


# ---------------------------------------------------------------- comparación sech² frente a gaussiana

F_SECH_FAB, F_GAUSS = 0.65, 0.7071  # factores de deconvolución del fabricante y gaussiano


def ac_sech(tau, taup, a, b):
    x = 1.7627 * tau / taup
    x = np.where(np.abs(x) < 1e-6, 1e-6, x)
    return a * 3 * (x / np.tanh(x) - 1) / np.sinh(x) ** 2 + b


def ac_gauss(tau, taup, a, b):
    return a * np.exp(-4 * np.log(2) * tau**2 / (2 * taup**2)) + b


def compara_formas(gdd, tod, gvm_l):
    """Un paso por el cubo. Para cada forma supuesta: el pulso de fábrica se reinterpreta con esa forma
    (misma traza de fábrica, τ_fab/0,65), se propaga y la traza simulada se ajusta con el modelo de la
    misma forma, como hace analiza_medicion.py."""
    from scipy.optimize import curve_fit
    out = {}
    for forma, modelo, medido in (("sech2", ac_sech, MEDIDO), ("gauss", ac_gauss, MEDIDO_GAUSS)):
        out[forma] = {}
        for nivel, tfab in FABRICA.items():
            if forma == "sech2":
                tau0 = tfab
                e0 = pulso_sech(tau0)
            else:
                tau0 = tfab / F_SECH_FAB * F_GAUSS
                e0 = np.exp(-2 * np.log(2) * T**2 / tau0**2)
            e1 = propaga(e0, gdd, tod)
            real = fwhm(T, np.abs(e1) ** 2)
            fila = {"tau_entrada_fs": tau0, "tau_real_en_cristal_fs": real, "ensanche_real_fs": real - tau0,
                    "factor_real": real / tau0}
            for etiqueta, g in (("sin_GVM", 0.0), ("con_GVM", gvm_l)):
                taus, s = autocorrelacion(e1, gvm_l=g)
                (tp, _, _), _ = curve_fit(modelo, taus, s, p0=(real, 1, 0))
                fila[f"tau_ajustado_{etiqueta}_fs"] = float(abs(tp))
            ap = fila["tau_ajustado_con_GVM_fs"]
            fila.update({"tau_medido_fs": medido[nivel], "medido_menos_estimado_fs": medido[nivel] - ap,
                         "razon_medido_sobre_estimado": medido[nivel] / ap,
                         "ensanche_medido_fs": medido[nivel] - tau0,
                         "fraccion_del_ensanche_explicada": (ap - tau0) / (medido[nivel] - tau0)})
            out[forma][nivel] = fila
    return out

# ---------------------------------------------------------------- datos del problema

FABRICA = {"5 A": 107.0, "6 A": 76.0, "7 A": 54.0}  # fs, hoja de pruebas (sech², 0,65)
MEDIDO = {"5 A": 213.05, "6 A": 157.38, "7 A": 151.01}  # fs, analisis_medicion.json (ajuste sech²)
MEDIDO_GAUSS = {"5 A": 237.15, "6 A": 175.69, "7 A": 169.34}  # fs, mismo JSON (ajuste gaussiano)

L_CUBO = 25.4  # mm, BS014 (N-BK7)
L_BBO = 1.0  # mm
L_LENTE = 5.3  # mm, espesor central de la LA1131-B (N-BK7, f = 50 mm): lente supuesta, cota superior
THETA_CORTE = 29.0  # grados


def main():
    mat = {}
    for nombre, f in (("N-BK7", n_bk7), ("Sílice fundida", n_silice), ("BBO ordinario", n_bbo_o),
                      ("Aire", n_aire)):
        n, ng, gvd, tod = derivadas_k(f)
        mat[nombre] = {"n": n, "n_g": ng, "GVD_fs2_mm": gvd, "TOD_fs3_mm": tod}
    # comprobación contra valores de tabla a 800 nm (N-BK7 ≈ 44,6; sílice ≈ 36,2 fs²/mm)
    chequeo = {"N-BK7_800nm": derivadas_k(n_bk7, 800)[2], "Silice_800nm": derivadas_k(n_silice, 800)[2],
               "BBO_o_800nm": derivadas_k(n_bbo_o, 800)[2], "Aire_800nm_fs2_m": derivadas_k(n_aire, 800)[2] * 1000}

    # --- BBO: ángulo de ajuste de fase y GVM entre 780 nm (o) y 390 nm (e)
    lf, ls = LAM0 / 1000, LAM0 / 2000
    theta_pm = brentq(lambda th: n_bbo_e_theta(ls, th) - n_bbo_o(lf), 0.1, 1.5)
    ng_o = derivadas_k(n_bbo_o)[1]
    ng_e = derivadas_k(lambda l: n_bbo_e_theta(l, theta_pm), LAM0 / 2)[1]
    gvm = (ng_e - ng_o) / (C * 1e-6)  # fs/mm
    theta_pm_800 = brentq(lambda th: n_bbo_e_theta(0.4, th) - n_bbo_o(0.8), 0.1, 1.5)
    bbo = {"theta_ajuste_780_grados": float(np.degrees(theta_pm)),
           "theta_ajuste_800_grados": float(np.degrees(theta_pm_800)),
           "theta_corte_grados": THETA_CORTE,
           "giro_externo_necesario_grados": float(np.degrees(np.arcsin(
               n_bbo_o(lf) * np.sin(theta_pm - np.radians(THETA_CORTE))))),
           "n_g_780_o": ng_o, "n_g_390_e": ng_e, "GVM_fs_mm": float(gvm), "GVM_L_fs": float(gvm * L_BBO),
           "GVD_780_o_fs2_mm": mat["BBO ordinario"]["GVD_fs2_mm"]}

    gvd_bk7, tod_bk7 = mat["N-BK7"]["GVD_fs2_mm"], mat["N-BK7"]["TOD_fs3_mm"]
    gvd_aire = mat["Aire"]["GVD_fs2_mm"]
    gdd_cubo = gvd_bk7 * L_CUBO
    gdd_bbo_medio = mat["BBO ordinario"]["GVD_fs2_mm"] * L_BBO / 2  # hasta la mitad del cristal
    gdd_aire_1m = gvd_aire * 1000

    # --- presupuesto por brazo. g_ag y g_e03 = GDD por reflexión (no publicados: escenarios)
    def brazo(n_e03, pasos_cubo, g_ag, g_e03, l_lente=0.0, l_aire_m=1.0):
        partes = {"2 espejos de plata PF10-03-P01": 2 * g_ag,
                  f"cubo BS014, {pasos_cubo} paso(s) de 25,4 mm de N-BK7": pasos_cubo * gdd_cubo,
                  f"{n_e03} espejos BB1-E03": n_e03 * g_e03,
                  f"lente, {l_lente:g} mm de N-BK7": l_lente * gvd_bk7,
                  f"aire, {l_aire_m:g} m": l_aire_m * gdd_aire_1m,
                  "BBO, hasta la mitad (0,5 mm)": gdd_bbo_medio}
        return partes, float(sum(partes.values()))

    escenarios = {}
    defs = {
        "A. Base: un paso por el cubo, espejos sin dispersión": dict(pasos=1, g_ag=0, g_e03=0, lente=0),
        "B. Un paso por el cubo, lente de 3 mm, espejos +5 y +30 fs²": dict(pasos=1, g_ag=5, g_e03=30, lente=3),
        "C. Dos pasos por el cubo (recombinación en el mismo cubo), espejos sin dispersión": dict(pasos=2, g_ag=0, g_e03=0, lente=0),
        "D. Dos pasos por el cubo, lente de 3 mm, espejos +5 y +30 fs²": dict(pasos=2, g_ag=5, g_e03=30, lente=3),
        "E. Un paso, espejos BB1-E03 con +300 fs² cada uno (borde de banda)": dict(pasos=1, g_ag=5, g_e03=300, lente=3),
        "F. Un paso, espejos BB1-E03 con −300 fs² cada uno (borde de banda)": dict(pasos=1, g_ag=5, g_e03=-300, lente=3),
    }
    for nombre, d in defs.items():
        p2, t2 = brazo(2, d["pasos"], d["g_ag"], d["g_e03"], d["lente"])
        p3, t3 = brazo(3, d["pasos"], d["g_ag"], d["g_e03"], d["lente"])
        tod = tod_bk7 * (d["pasos"] * L_CUBO + d["lente"])
        pred = {}
        for nivel, tau0 in FABRICA.items():
            ap, real = ancho_aparente(tau0, t2, t3, tod, 0.0)
            ap_gvm, _ = ancho_aparente(tau0, t2, t3, tod, bbo["GVM_L_fs"])
            pred[nivel] = {"tau_fabrica_fs": tau0, "tau_real_en_cristal_fs": real,
                           "tau_aparente_fs": ap, "tau_aparente_con_GVM_fs": ap_gvm,
                           "tau_medido_fs": MEDIDO[nivel], "razon_medido_sobre_estimado": MEDIDO[nivel] / ap_gvm}
        escenarios[nombre] = {"brazo_2_espejos": {"partes_fs2": p2, "GDD_total_fs2": t2},
                              "brazo_3_espejos": {"partes_fs2": p3, "GDD_total_fs2": t3},
                              "diferencia_entre_brazos_fs2": t3 - t2, "TOD_fs3": tod, "prediccion": pred}

    # --- curva ancho aparente vs GDD y problema inverso
    gdds = np.arange(0, 12001, 500)
    curva = {nivel: [ancho_aparente(tau0, float(g))[0] for g in gdds] for nivel, tau0 in FABRICA.items()}
    inverso = {}
    for nivel, tau0 in FABRICA.items():
        g = brentq(lambda x: ancho_aparente(tau0, x)[0] - MEDIDO[nivel], 0, 40000)
        inverso[nivel] = {"GDD_necesario_fs2": float(g), "equivale_a_mm_de_N-BK7": float(g / gvd_bk7)}

    # --- efecto aislado del filtro GVM del BBO sobre un pulso sin chirp
    gvm_solo = {nivel: {"sin_GVM_fs": ancho_aparente(t0, 0.0)[0],
                        "con_GVM_fs": ancho_aparente(t0, 0.0, gvm_l=bbo["GVM_L_fs"])[0]}
                for nivel, t0 in FABRICA.items()}

    # --- geometría confirmada el 9 dic: un solo paso por el cubo, recombinación en el cristal
    formas = {}
    for nombre, g_e03, lente in (
            ("espejos sin dispersión", 0.0, 0.0),
            ("BB1-E03 con +300 fs² por reflexión", 300.0, 0.0),
            ("BB1-E03 con −300 fs² por reflexión", -300.0, 0.0),
            ("lente LA1509-B (3,6 mm), espejos sin dispersión", 0.0, 3.6),
            ("lente LA1608-B (4,1 mm), espejos sin dispersión", 0.0, 4.1),
            ("lente LA1131-B (5,3 mm), espejos sin dispersión", 0.0, L_LENTE),
            ("lente LA1131-B (5,3 mm), BB1-E03 con +300 fs² por reflexión", 300.0, L_LENTE),
            ("lente LA1131-B (5,3 mm), BB1-E03 con −300 fs² por reflexión", -300.0, L_LENTE)):
        p2, t2 = brazo(2, 1, 0, g_e03, lente)
        p3, t3 = brazo(3, 1, 0, g_e03, lente)
        gdd_medio = t2 / 2 + t3 / 2
        formas[nombre] = {"GDD_lente_fs2": lente * gvd_bk7, "partes_brazo_2_fs2": p2,
                          "GDD_brazo_2_fs2": t2, "GDD_brazo_3_fs2": t3, "GDD_usado_fs2": gdd_medio,
                          "resultados": compara_formas(gdd_medio, tod_bk7 * (L_CUBO + lente), bbo["GVM_L_fs"])}

    res = {"lambda_nm": LAM0, "un_paso_sech2_vs_gauss": formas, "medido_gauss_fs": MEDIDO_GAUSS, "materiales_780nm": mat, "chequeo_800nm": chequeo, "bbo": bbo,
           "GDD_cubo_un_paso_fs2": gdd_cubo, "GDD_aire_1m_fs2": gdd_aire_1m, "GDD_BBO_medio_fs2": gdd_bbo_medio,
           "escenarios": escenarios, "curva_GDD_fs2": gdds.tolist(), "curva_tau_aparente_fs": curva,
           "inverso": inverso, "filtro_GVM_pulso_sin_chirp": gvm_solo,
           "fabrica_fs": FABRICA, "medido_fs": MEDIDO, "factor_sech2": K_SECH}
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(json.dumps(res, ensure_ascii=False, indent=2))

    print("Materiales a 780 nm:")
    for k_, v in mat.items():
        print(f"  {k_:16s} n={v['n']:.5f} ng={v['n_g']:.5f} GVD={v['GVD_fs2_mm']:.3f} fs²/mm TOD={v['TOD_fs3_mm']:.2f} fs³/mm")
    print("Chequeo 800 nm:", {k_: round(v, 2) for k_, v in chequeo.items()})
    print("BBO:", {k_: round(v, 3) for k_, v in bbo.items()})
    print(f"Cubo un paso: {gdd_cubo:.1f} fs² | aire 1 m: {gdd_aire_1m:.1f} | BBO 0,5 mm: {gdd_bbo_medio:.1f}")
    for nombre, e in escenarios.items():
        print(f"\n{nombre}\n  brazo 2 esp.: {e['brazo_2_espejos']['GDD_total_fs2']:.0f} fs² | brazo 3 esp.: "
              f"{e['brazo_3_espejos']['GDD_total_fs2']:.0f} fs² | TOD {e['TOD_fs3']:.0f} fs³")
        for nivel, p in e["prediccion"].items():
            print(f"   {nivel}: fábrica {p['tau_fabrica_fs']:.0f} → real {p['tau_real_en_cristal_fs']:.1f} → aparente "
                  f"{p['tau_aparente_fs']:.1f} (con GVM {p['tau_aparente_con_GVM_fs']:.1f}) | medido {p['tau_medido_fs']:.1f} "
                  f"| razón {p['razon_medido_sobre_estimado']:.2f}")
    for nombre, f in formas.items():
        print(f"\nUn paso, {nombre}: lente {f['GDD_lente_fs2']:.1f} fs², GDD {f['GDD_usado_fs2']:.1f} fs²")
        for forma, niveles in f["resultados"].items():
            for nivel, r in niveles.items():
                print(f"   {forma:5s} {nivel}: entra {r['tau_entrada_fs']:.1f} → real {r['tau_real_en_cristal_fs']:.1f} "
                      f"(+{r['ensanche_real_fs']:.1f}, ×{r['factor_real']:.3f}) → ajustado {r['tau_ajustado_sin_GVM_fs']:.1f} "
                      f"/ con GVM {r['tau_ajustado_con_GVM_fs']:.1f} | medido {r['tau_medido_fs']:.2f} | falta "
                      f"{r['medido_menos_estimado_fs']:.1f} | razón {r['razon_medido_sobre_estimado']:.2f} | explica "
                      f"{100 * r['fraccion_del_ensanche_explicada']:.0f} %")
    print("\nInverso:", {k_: {a: round(b) for a, b in v.items()} for k_, v in inverso.items()})
    print("Filtro GVM solo:", {k_: {a: round(b, 1) for a, b in v.items()} for k_, v in gvm_solo.items()})
    print("Escrito:", SALIDA)


if __name__ == "__main__":
    main()
