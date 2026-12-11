"""Cifras del PDF «Respuestas a los comentarios del informe del taller — segunda ronda».

Todo se recalcula desde ../analisis/resultados_analisis.json (solo lectura) y se contrasta con los valores
dados en el encargo (assert, con tolerancia de redondeo). No depende de calculos.py de la primera ronda.
Uso: from calculos_ronda2 import V
"""
import itertools
import math
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path

import numpy as np
from scipy import stats

JSON = Path(__file__).resolve().parent.parent / "analisis" / "resultados_analisis.json"
J = json.loads(JSON.read_text(encoding="utf-8"))
M1, MC = J["M1"], J["modelo_completo"]
N = 32
NOM = "ABCDET"
SST = J["SST"]
V = {}


def cerca(a, b, tol, nombre=""):
    assert abs(a - b) <= tol, f"{nombre}: calculado {a} vs encargo {b}"


def r2(x, d=2):
    """Redondeo 'mitad hacia arriba' sobre el valor decimal exacto del flotante (para la matriz de la sección 1)."""
    return float(Decimal(repr(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP))


# ================================================================= Punto 1: matriz con resolución 0,5
W = (25, 15, 10, 5, 10, 15, 10, 5, 5)
DIS = [  # (clave, nombre, calificaciones originales de resultado_seleccion.txt)
    ("D1", "Combinado 2^(6−1) de resolución VI (T = ABCDE)", [5, 5, 5, 5, 5, 3, 5, 5, 5]),
    ("D2", "Cruzado 2^(5−1) de resolución V × T", [5, 5, 5, 3, 5, 3, 5, 5, 4]),
    ("D3", "Por etapas: L8 × T (16) + doblez (16)", [5, 5, 2.6, 1, 5, 4, 5, 3, 4]),
    ("D4", "Combinado 2^(6−2) de resolución IV estándar (16)", [2, 5, 1, 1, 2, 5, 3, 2, 3]),
    ("D5", "Cruzado L8 × T, Taguchi (16)", [5, 1 + 4 / 6, 1, 1, 2, 5, 3, 2, 4]),
    ("D6", "D1 + 4 puntos centrales (36)", [5, 5, 5, 5, 5, 2, 5, 5, 5]),
    ("D7", "Factorial 2^5 sin controlar T (32)", [1, 1 + 4 * 5 / 6, 5, 5, 1, 3, 1, 1, 3]),
    ("D8", "2^(5−2) de resolución III × 5 réplicas, T al azar (40)", [2, 1, 1, 1, 2, 1, 3, 2, 4]),
    ("D9", "2^(5−1) de resolución V con T como bloque (32)", [1, 5, 5, 3, 2, 3, 1, 1, 2]),
]
half = lambda v: round(v * 2) / 2
V["matriz"] = []
for k, nom, s in DIS:
    s05 = [half(v) for v in s]
    tot_old = sum(w * a for w, a in zip(W, s)) / 100
    tot = sum(w * a for w, a in zip(W, s05)) / 100
    V["matriz"].append(dict(k=k, nom=nom, s_old=s, s=s05, tot_old=tot_old, tot=tot, tot_r=r2(tot, 2), cambia=s != s05))
V["matriz"].sort(key=lambda d: -d["tot"])
esperado = {"D1": 4.70, "D2": 4.55, "D6": 4.55, "D3": 4.25, "D5": 3.18, "D4": 2.90, "D9": 2.55, "D7": 2.53, "D8": 1.75}
for d in V["matriz"]:
    cerca(d["tot_r"], esperado[d["k"]], 1e-9, "matriz " + d["k"])
V["cambios_cal"] = [(d["k"], c + 1, a, b) for d in V["matriz"] for c, (a, b) in enumerate(zip(d["s_old"], d["s"])) if abs(a - b) > 1e-12]
assert [(k, c) for k, c, _, _ in V["cambios_cal"]] == [("D3", 3), ("D5", 2), ("D7", 2)]
cerca(V["matriz"][0]["tot"] - V["matriz"][1]["tot"], 0.15, 1e-9, "ventaja D1")

# ================================================================= Punto 2: proporción de lotes
b0 = M1["b0"]; mse1 = M1["error"]["MS"]; S1 = math.sqrt(mse1)
gT = [f for f in M1["anova"] if f["SV"] == "T"][0]["coef"]


def mezcla(p):
    return b0 + gT * (2 * p - 1), math.sqrt(4 * gT ** 2 * p * (1 - p) + mse1)


V["mezcla"] = [(p,) + mezcla(p) for p in (0, 0.25, 0.5, 0.75, 1)]
V["historico"] = (M1["historico"]["media_caso"], M1["historico"]["desv_caso"])
cerca(V["historico"][0], 470.13, 5e-3, "hist media"); cerca(V["historico"][1], 68.82, 5e-3, "hist desv")
cerca(mezcla(0)[0], 462.57, 5e-3, "media máx"); cerca(mezcla(0.5)[1], 44.77, 5e-3, "desv máx")
cerca(b0, 418.73, 5e-3, "b0"); cerca(gT, -43.84, 5e-3, "gamma"); cerca(mse1, 82.06, 5e-3, "MSE1"); cerca(S1, 9.06, 5e-3, "S1")

# ================================================================= Punto 3: Lenth
ef = J["efectos"]
absef = np.array([abs(e["efecto"]) for e in ef])
m = len(absef); assert m == 31
s0 = 1.5 * np.median(absef)
corte = 2.5 * s0
PSE = 1.5 * np.median(absef[absef < corte])
d = m / 3
gam = (1 + 0.95 ** (1 / m)) / 2
t_me = stats.t.ppf(0.975, d)
t_sme = stats.t.ppf(gam, d)
ME, SME = t_me * PSE, t_sme * PSE
V["lenth"] = dict(s0=s0, corte=corte, PSE=PSE, d=d, gam=gam, t_me=t_me, t_sme=t_sme, ME=ME, SME=SME,
                  n_recortados=int((absef >= corte).sum()), n_usados=int((absef < corte).sum()),
                  med_abs=float(np.median(absef)))
cerca(s0, J["lenth"]["s0"], 1e-9, "s0 json"); cerca(PSE, J["lenth"]["PSE"], 1e-9, "PSE json")
cerca(d, J["lenth"]["gl"], 1e-9, "gl json"); cerca(ME, J["lenth"]["ME"], 1e-6, "ME json"); cerca(SME, J["lenth"]["SME"], 1e-6, "SME json")
cerca(s0, 3.84, 5e-3, "s0"); cerca(PSE, 3.51, 5e-3, "PSE"); cerca(d, 10.33, 5e-3, "d"); cerca(ME, 7.78, 5e-3, "ME"); cerca(SME, 14.80, 5e-3, "SME")
orden = sorted(ef, key=lambda e: -abs(e["efecto"]))
V["orden"] = orden
V["sobre_SME"] = [e["termino"] for e in orden if abs(e["efecto"]) > SME]
V["entre"] = [e["termino"] for e in orden if ME < abs(e["efecto"]) <= SME]
V["bajo_ME"] = [e["termino"] for e in orden if abs(e["efecto"]) <= ME]
assert V["sobre_SME"] == ["T", "A", "E"] and V["entre"] == ["AD"], (V["sobre_SME"], V["entre"])
efd = {e["termino"]: e["efecto"] for e in ef}
for k, v in (("T", -87.69), ("A", 27.78), ("E", -23.45), ("AD", 9.13), ("D", -7.22), ("ET", -6.10), ("BE", -6.00), ("ACT", 5.95)):
    cerca(efd[k], v, 5e-3, "efecto " + k)
cerca(SST, 75301.14, 5e-3, "SST")
V["falsos_esperados"] = 0.05 * m                 # 1,55
V["p_al_menos_uno"] = 1 - 0.95 ** m
V["p_cada_SME"] = 2 * (1 - stats.t.cdf(SME / PSE, d))
# mediana de los efectos menores que el corte: cuáles se descartan
V["recortados"] = [e["termino"] for e in orden if abs(e["efecto"]) >= corte]
V["med_abs_lista"] = sorted(absef)[:3]

# ================================================================= Punto 4: modelos
Ss = {e["termino"]: e["SS"] for e in ef}
sst31 = SST / 31


def modelo(sse, gl):
    mse = sse / gl
    return dict(SSE=sse, gl=gl, MSE=mse, S=math.sqrt(mse), R2=1 - sse / SST, R2aj=1 - mse / sst31)


sse_solo = SST - sum(Ss[t] for t in ("T", "A", "E", "AD"))
V["m_solo"] = modelo(sse_solo, 27)
V["m1"] = modelo(M1["error"]["SS"], 26)
V["m_comp"] = modelo(MC["error"]["SS"], 10)
for k, (sse, gl, mse, s, r, ra) in {"m_solo": (2551.14, 27, 94.49, 9.72, 96.61, 96.11), "m1": (2133.59, 26, 82.06, 9.06, 97.17, 96.62),
                                    "m_comp": (871.71, 10, 87.17, 9.34, 98.84, 96.41)}.items():
    x = V[k]
    cerca(x["SSE"], sse, 6e-3, k + " SSE"); cerca(x["MSE"], mse, 6e-3, k + " MSE"); cerca(x["S"], s, 6e-3, k + " S")
    cerca(100 * x["R2"], r, 6e-3, k + " R2"); cerca(100 * x["R2aj"], ra, 6e-3, k + " R2aj")
# el JSON ya trae R2 y R2_aj de M1 y del completo
cerca(M1["R2_aj"], V["m1"]["R2aj"], 1e-9); cerca(MC["R2_aj"], V["m_comp"]["R2aj"], 1e-9)
# F0 de D en M1
dM1 = [f for f in M1["anova"] if f["SV"] == "D"][0]
cerca(dM1["F0"], 5.09, 5e-3, "F0 D"); cerca(dM1["P"], 0.033, 5e-4, "P D")
V["D_M1"] = dM1
dMC = [f for f in MC["anova"] if f["SV"] == "D"][0]
V["D_MC"] = dMC
# añadir un término al M1 (SS de ese término de los 31 contrastes; el diseño es ortogonal)
mcF = {f["SV"]: f for f in MC["anova"]}
V["mas_uno"] = {}
for t in ("ET", "BE", "AC", "DE"):
    mm = modelo(M1["error"]["SS"] - Ss[t], 25)
    mm["F0_en_M1mas"] = Ss[t] / mm["MSE"]
    mm["F0_completo"] = mcF[t]["F0"]; mm["P_completo"] = mcF[t]["P"]
    V["mas_uno"][t] = mm
cerca(100 * V["mas_uno"]["ET"]["R2aj"], 96.98, 6e-3, "R2aj M1+ET")
for t, v in (("AC", 2.15), ("BE", 3.30), ("DE", 1.86), ("ET", 3.42)):
    cerca(mcF[t]["F0"], v, 6e-3, "F0 completo " + t)
V["F0_mayor_1_completo"] = [(f["SV"], f["F0"]) for f in MC["anova"] if f["F0"] > 1 and f["SV"] not in ("A", "D", "E", "T", "AD")]
assert sorted(t for t, _ in V["F0_mayor_1_completo"]) == ["AC", "BE", "DE", "ET"], V["F0_mayor_1_completo"]
# regla: R2aj sube al añadir un término si y solo si F0 (cuadrado medio del término / MSE del modelo ampliado) > 1
for t, mm in V["mas_uno"].items():
    assert (mm["R2aj"] > V["m1"]["R2aj"]) == (mm["F0_en_M1mas"] > 1)
cerca(mcF["ET"]["P"], 0.094, 5e-4, "P ET")

# ================================================================= Punto 6: 8 combinaciones de A, D, E
coef = {f["SV"]: f["coef"] for f in M1["anova"]}
datos = J["datos"]
S = S1
band = (440.0, 480.0)


def pred(a, dd, e, t):
    """Predicción de M1 con A, D, E, T codificados (t = 0 es la media con lotes 50/50)."""
    return b0 + coef["A"] * a + coef["D"] * dd + coef["E"] * e + coef["T"] * t + coef["AD"] * a * dd


def frac(mu):
    return stats.norm.cdf((band[1] - mu) / S) - stats.norm.cdf((band[0] - mu) / S)


V["combos"] = []
for a, dd, e in itertools.product((1, -1), (1, -1), (-1, 1)):
    mu = pred(a, dd, e, 0); lo = pred(a, dd, e, -1); hi = pred(a, dd, e, 1)
    obs = np.mean([r["y"] for r in datos if r["A"] == a and r["D"] == dd and r["E"] == e])
    nobs = sum(1 for r in datos if r["A"] == a and r["D"] == dd and r["E"] == e)
    f_b, f_a = frac(lo), frac(hi)
    V["combos"].append(dict(A=a, D=dd, E=e, mu=mu, bajo=lo, alto=hi, obs=float(obs), nobs=nobs, pct=100 * (f_b + f_a) / 2, pct_bajo=100 * f_b, pct_alto=100 * f_a))
V["combos"].sort(key=lambda c: -c["mu"])
V["centro"] = dict(mu=pred(0, 0, 0, 0), bajo=pred(0, 0, 0, -1), alto=pred(0, 0, 0, 1))
V["centro"]["pct"] = 100 * (frac(V["centro"]["bajo"]) + frac(V["centro"]["alto"])) / 2
V["centro"]["pct_bajo"] = 100 * frac(V["centro"]["bajo"]); V["centro"]["pct_alto"] = 100 * frac(V["centro"]["alto"])
esp = [(1, 1, -1, 445.29, 489.13, 401.45, 447.44, 7.8), (1, -1, -1, 443.39, 487.23, 399.54, 439.07, 10.6),
       (-1, -1, -1, 424.73, 468.58, 380.89, 424.55, 44.8), (1, 1, 1, 421.84, 465.69, 378.00, 419.70, 47.0),
       (1, -1, 1, 419.94, 463.78, 376.10, 424.26, 47.9), (-1, 1, -1, 408.38, 452.22, 364.54, 410.74, 45.5),
       (-1, -1, 1, 401.29, 445.13, 357.44, 401.47, 35.7), (-1, 1, 1, 384.94, 428.78, 341.09, 382.58, 5.4)]
for c, (a, dd, e, mu, lo, hi, ob, pc) in zip(V["combos"], esp):
    assert (c["A"], c["D"], c["E"]) == (a, dd, e), (c, (a, dd, e))
    cerca(c["mu"], mu, 6e-3, "mu"); cerca(c["bajo"], lo, 6e-3, "bajo"); cerca(c["alto"], hi, 6e-3, "alto"); cerca(c["obs"], ob, 6e-3, "obs")
    cerca(c["pct"], pc, 0.06, f"pct {a}{dd}{e}"); assert c["nobs"] == 4
ce = V["centro"]
cerca(ce["mu"], 418.73, 5e-3); cerca(ce["bajo"], 462.57, 5e-3); cerca(ce["alto"], 374.88, 5e-3); cerca(ce["pct"], 48.3, 0.06)
cerca(J["M1"]["recetas"][0]["fraccion_440_480"]["mezcla_50_50"] * 100, ce["pct"], 1e-6, "pct centro vs JSON")
# la media máxima de la región coincide con A+ D+ E−
reg = M1["region"]["media_maxima"]
assert (reg["A"], reg["D"], reg["E"]) == (1.0, 1.0, -1.0)
cerca(reg["media_Ez"], 445.29, 5e-3)
V["brecha"] = 2 * abs(coef["T"])
cerca(V["brecha"], 87.69, 5e-3, "brecha")
V["ancho_tol"] = band[1] - band[0]
V["brecha_sobre_ancho"] = V["brecha"] / V["ancho_tol"]
V["dist_460"] = 460 - V["combos"][0]["mu"]
cerca(V["dist_460"], 14.7, 0.06)
# receta con T bajo en 460: A en unidades reales (resto actual)
a_real = 1.8
V["R1"] = pred(a_real - 2, 0, 0, -1)
cerca(V["R1"], 459.79, 5e-3, "R1")
# desviación transmitida: ningún delta significativo
V["sd_transmitida"] = math.sqrt(coef["T"] ** 2 + mse1)
cerca(V["sd_transmitida"], 44.77, 5e-3, "sd")
cerca(math.sqrt(coef["T"] ** 2 + mse1), J["M1"]["recetas"][0]["desv_total(sigz2=1)"], 1e-9)
V["P_ET"] = mcF["ET"]["P"]
V["deltas"] = {k: (mcF[k]["coef"], mcF[k]["P"]) for k in ("AT", "BT", "CT", "DT", "ET")}
assert all(p > 0.05 for _, p in V["deltas"].values())
V["F_conj_5CxN"] = J["control_x_ruido"]["F_conjunta_5_CxN"]

# ================================================================= Puntos 6-iii y 7: predicciones e intervalos
tcr = stats.t.ppf(0.975, 26)
V["t26"] = tcr


def predice(A, D, E, T, B=None, C=None):
    """ŷ e IP 95 % con M1; A, D, E en unidades reales, T = ±1. Palanca h0 = x0'x0/32 (X'X = 32 I)."""
    x = {"A": (A - 2.0) / 1.0, "D": (D - 85) / 5, "E": (E - 250) / 50, "T": T}
    v = [1.0] + [np.prod([x[c] for c in t]) for t in M1["terminos"]]
    bb = np.array([b0] + [f["coef"] for f in M1["anova"]])
    yh = float(np.array(v) @ bb)
    h0 = float(np.dot(v, v)) / N
    hw = tcr * math.sqrt(mse1 * (1 + h0))
    return dict(y=yh, lo=yh - hw, hi=yh + hw, h0=h0, hw=hw)


V["ip_centro_bajo"] = predice(2, 85, 250, -1)
V["ip_centro_alto"] = predice(2, 85, 250, +1)
V["ip_ADEm_bajo"] = predice(3, 90, 200, -1)
V["ip_ADEm_alto"] = predice(3, 90, 200, +1)
V["ip_R1_bajo"] = predice(1.8, 85, 250, -1)
V["ip_R1_alto"] = predice(1.8, 85, 250, +1)
rec = J["M1"]["recetas"]
cerca(V["ip_centro_alto"]["lo"], 355.69, 5e-3, "IP centro alto lo"); cerca(V["ip_centro_alto"]["hi"], 394.08, 5e-3, "IP centro alto hi")
cerca(V["ip_centro_bajo"]["lo"], rec[0]["T_bajo"]["IP95"][0], 1e-9); cerca(V["ip_centro_bajo"]["hi"], rec[0]["T_bajo"]["IP95"][1], 1e-9)
cerca(V["ip_R1_bajo"]["lo"], rec[1]["T_bajo"]["IP95"][0], 1e-9); cerca(V["ip_R1_alto"]["hi"], rec[1]["T_alto"]["IP95"][1], 1e-9)
cerca(V["ip_ADEm_bajo"]["y"], 489.13, 5e-3); cerca(V["ip_ADEm_alto"]["y"], 401.45, 5e-3)
V["prev"] = M1["prueba_previa"]["observados"]
cerca(V["prev"][0], 459.22, 1e-9); cerca(V["prev"][1], 472.35, 1e-9)
V["prev_dentro"] = [V["ip_centro_bajo"]["lo"] <= v <= V["ip_centro_bajo"]["hi"] for v in V["prev"]]
assert all(V["prev_dentro"])
V["corridas_restantes"] = 40 - 32 - 2

# ================================================================= extras de apoyo (puntos 3 y 6)
# Multiplicadores ajustados por simulación para m = 31 (Larntz y Whitcomb, tabla de la ficha de Montgomery, cap. 6)
V["lenth_adj"] = dict(ME_mult=2.082, SME_mult=4.030, ME=2.082 * PSE, SME=4.030 * PSE)
cerca(t_me, 2.218, 5e-4, "t_me vs tabla Montgomery"); cerca(t_sme, 4.218, 5e-4, "t_sme vs tabla Montgomery")
assert [e["termino"] for e in orden if abs(e["efecto"]) > V["lenth_adj"]["SME"]] == ["T", "A", "E"]
assert [e["termino"] for e in orden if V["lenth_adj"]["ME"] < abs(e["efecto"]) <= V["lenth_adj"]["SME"]] == ["AD"]
# comprobación de plausibilidad: error estándar de un efecto con el MSE del modelo completo (10 gl)
V["EE_efecto_completo"] = 2 * MC["anova"][0]["EE_coef"]
# mediana de los 28 efectos que quedan tras recortar y de los 31
V["med_28"] = PSE / 1.5
# R2 de predicción (para el caso de que se decida reponerlo)
V["R2pred"] = {"M1": M1["R2_pred"], "completo": MC.get("R2_pred")}
# si ET se tomara en serio (no es significativo): pendiente de T según E
gT_E = {e: abs(gT + mcF["ET"]["coef"] * e) for e in (-1, 1)}
V["ET_brechas"] = {e: 2 * v for e, v in gT_E.items()}
V["alfa_por_efecto_SME"] = 1 - 0.95 ** (1 / m)
V["alfa_familia_SME"] = 1 - (1 - V["alfa_por_efecto_SME"]) ** m
cerca(V["alfa_familia_SME"], 0.05, 1e-12, "familia SME")

if __name__ == "__main__":
    for k, v in V.items():
        if k not in ("orden",):
            print(k, v)
    print("todas las comprobaciones pasaron")
