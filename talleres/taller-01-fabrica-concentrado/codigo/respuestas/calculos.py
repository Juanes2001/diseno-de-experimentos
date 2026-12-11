"""Cifras del PDF «Respuestas a los comentarios del informe».

Todo sale de ../analisis/resultados_analisis.json (cifras del análisis del taller) o de cálculos que se hacen aquí
con esas mismas cifras y con las 32 corridas guardadas en el JSON. Cada cálculo propio lleva su fórmula y se
contrasta con el JSON cuando éste trae el mismo número (assert). Uso: from calculos import V
"""
import itertools
import json
import math
from pathlib import Path

import numpy as np
from scipy import stats

JSON = Path(__file__).resolve().parent.parent / "analisis" / "resultados_analisis.json"
J = json.loads(JSON.read_text(encoding="utf-8"))
M1, M2, MC = J["M1"], J["M2"], J["modelo_completo"]
N = 32
NOM = "ABCDET"
REAL = {"A": (2.0, 1.0), "B": (50, 10), "C": (80, 10), "D": (85, 5), "E": (250, 50)}

V = {}

# ---------------------------------------------------------------- datos y matriz de diseño
datos = J["datos"]
orden = np.array([d["orden_corrida"] for d in datos])
X6 = np.array([[d[f] for f in NOM] for d in datos], float)
y = np.array([d["y"] for d in datos])


def col(lab):
    return np.prod(X6[:, [NOM.index(c) for c in lab]], axis=1)


def matriz(terms):
    return np.column_stack([np.ones(N)] + [col(t) for t in terms])


# ---------------------------------------------------------------- C19: ortogonalidad
Xc = matriz(MC["terminos"])
G = Xc.T @ Xc
V["ort_columnas"] = Xc.shape[1]
V["ort_max_fuera_diagonal"] = float(np.abs(G - np.diag(np.diag(G))).max())
V["ort_diagonal"] = sorted(set(np.diag(G).tolist()))
V["ort_es_32I"] = bool(np.allclose(G, N * np.eye(Xc.shape[1])))
# las 31 columnas de contrastes (una por pareja de alias) más la media dan una base ortogonal de R^32
sumaSS = sum(e["SS"] for e in J["efectos"])
V["suma_SS_31_efectos"] = sumaSS
assert abs(sumaSS - J["SST"]) < 1e-6
# ejemplo 2^2
A2 = np.array([-1, 1, -1, 1]); B2 = np.array([-1, -1, 1, 1]); AB2 = A2 * B2
V["ej22"] = {"A": A2.tolist(), "B": B2.tolist(), "AB": AB2.tolist(), "A.B": int(A2 @ B2), "A.AB": int(A2 @ AB2), "B.AB": int(B2 @ AB2), "A.A": int(A2 @ A2)}
V["EE_coef_completo"] = math.sqrt(MC["error"]["MS"] / N)
assert abs(V["EE_coef_completo"] - MC["anova"][0]["EE_coef"]) < 1e-9

# ---------------------------------------------------------------- C25/C75: proporción de lotes con almidón alto
gam = abs(J["control_x_ruido"]["gamma_T"]["coef"])
b0 = M1["b0"]
mse1 = M1["error"]["MS"]
s1 = math.sqrt(mse1)


def mezcla(p):
    """Media y desviación en condiciones actuales si la fracción p de lotes tiene T alto (+1), con M1.
    E(T) = 2p−1, Var(T) = 4p(1−p); media = ŷ(T=−1) + 2γ... aquí escrito con el centro b0 del modelo."""
    gc = J["M1"]["anova"][3]["coef"]          # coef. de T (negativo)
    assert M1["anova"][3]["SV"] == "T"
    mu = b0 + gc * (2 * p - 1)
    sd = math.sqrt(gc ** 2 * 4 * p * (1 - p) + mse1)
    return mu, sd


V["mezcla_tabla"] = [(p,) + mezcla(p) for p in (0, 0.25, 0.5, 0.75, 1)]
V["mezcla_sd_max"] = mezcla(0.5)[1]
V["mezcla_mu_max"] = mezcla(0)[0]
V["mezcla_sd_min"] = mezcla(0)[1]
V["historico"] = (J["M1"]["historico"]["media_caso"], J["M1"]["historico"]["desv_caso"])
assert abs(V["mezcla_sd_max"] - M1["historico"]["desv_modelo(sigz2=1)"]) < 1e-9
assert abs(mezcla(0.5)[0] - M1["historico"]["media_modelo(sigz2=1)"]) < 1e-9
assert abs(V["mezcla_mu_max"] - M1["historico"]["media_modelo_T_bajo"]) < 1e-9
# p que daría la media histórica si fuera posible
V["p_para_media_hist"] = (1 + (V["historico"][0] - b0) / M1["anova"][3]["coef"]) / 2   # < 0 → imposible
V["brecha"] = 2 * gam

# ---------------------------------------------------------------- C27: hipótesis
dl = {f["SV"]: f for f in MC["anova"]}
V["AT"] = dl["AT"]; V["T"] = dl["T"]
V["F_crit_1_10"] = stats.f.ppf(0.95, 1, 10)
V["SS_AT_calc"] = N * dl["AT"]["coef"] ** 2
V["SS_T_calc"] = N * dl["T"]["coef"] ** 2
assert abs(V["SS_AT_calc"] - dl["AT"]["SS"]) < 1e-6 and abs(V["SS_T_calc"] - dl["T"]["SS"]) < 1e-6

# ---------------------------------------------------------------- C48: ajuste y PRESS
SST = J["SST"]
for nombre, m in (("M1", M1), ("MC", MC), ("M2", M2)):
    p = len(m["terminos"]) + 1
    sse = m["error"]["SS"]
    h = p / N
    V["press_" + nombre] = {"p": p, "h": h, "SSE": sse, "PRESS_json": m["PRESS"], "PRESS_calc": sse / (1 - h) ** 2,
                            "R2": 1 - sse / SST, "R2aj": 1 - (sse / (N - p)) / (SST / (N - 1)), "R2pred": 1 - m["PRESS"] / SST}
    assert abs(V["press_" + nombre]["PRESS_calc"] - m["PRESS"]) < 1e-6      # h_ii = p/N en este diseño ortogonal
    assert abs(V["press_" + nombre]["R2"] - m["R2"]) < 1e-12
V["F_parcial"] = M1["terminos_eliminados"]
chk = ((M1["error"]["SS"] - MC["error"]["SS"]) / 16) / MC["error"]["MS"]
assert abs(chk - M1["terminos_eliminados"]["F0"]) < 1e-9

# ---------------------------------------------------------------- C50: unidades reales
c1 = {f["SV"]: f["coef"] for f in M1["anova"]}
cr = {}
cr["AD"] = c1["AD"] / (1 * 5)
cr["D"] = c1["D"] / 5 - c1["AD"] * 2 / 5
cr["A"] = c1["A"] - c1["AD"] * 85 / 5
cr["E"] = c1["E"] / 50
cr["const"] = b0 - c1["A"] * 2 - c1["D"] * 85 / 5 - c1["E"] * 250 / 50 + c1["AD"] * 2 * 85 / 5
cr["T"] = c1["T"]
V["real"] = cr
E = M1["ecuacion_unidades_reales"]
for k, kk in (("const", "const"), ("A", "A"), ("D", "D"), ("E", "E"), ("AD", "A*D"), ("T", "T")):
    assert abs(cr[k] - E[kk]) < 1e-9, (k, cr[k], E[kk])
V["real_en_actuales_Tbajo"] = cr["const"] + cr["A"] * 2 + cr["D"] * 85 + cr["E"] * 250 + cr["T"] * (-1) + cr["AD"] * 2 * 85
assert abs(V["real_en_actuales_Tbajo"] - 462.5685400790773) < 1e-6
V["media_y"] = float(y.mean())

# ---------------------------------------------------------------- C57: potencia
ee = J["potencia"]["EE_coef_modelo_completo"]
t1 = stats.t.ppf(0.975, 10); t2 = stats.t.ppf(0.80, 10)
V["pot"] = {"ee": ee, "t975": t1, "t80": t2, "det": (t1 + t2) * ee, "frac_gamma": (t1 + t2) * ee / gam}
assert abs(V["pot"]["det"] - J["potencia"]["coef_detectable_alfa05_pot80"]) < 1e-9
V["pot"]["efecto_det"] = 2 * V["pot"]["det"]
V["pot"]["delta5_cambio_brecha"] = 4 * 5
V["pot"]["delta_det_cambio_brecha"] = 4 * V["pot"]["det"]

# ---------------------------------------------------------------- C67: rango de la media dentro de la región (M1)
reg = M1["region"]
V["media_min"] = reg["media_minima"]["media_Ez"]; V["media_max"] = reg["media_maxima"]["media_Ez"]
V["rango_media"] = V["media_max"] - V["media_min"]
V["mejor_Talto"] = V["media_max"] + M1["anova"][3]["coef"]          # media máxima menos |γ|: T alto en la mejor receta
V["Talto_actual"] = M2 and M1["historico"]["media_modelo_T_alto"]
V["brecha_optimista"] = J["control_x_ruido"]["caso_mas_optimista"]["brecha_minima_entre_niveles_de_T"]
# diferencia de brechas M2 entre E = 200 y E = 300
v2 = M2["vertices_ADE"]
bm = {e: v["brecha"] for v in v2 for e in (v["E"],) if v["A"] == -1 and v["D"] == -1}
V["M2_brecha_E200"], V["M2_brecha_E300"] = bm[-1], bm[1]
V["M2_dif_brechas"] = bm[1] - bm[-1]

# ---------------------------------------------------------------- C95: predicciones e intervalos de predicción (M1)
tcr26 = stats.t.ppf(0.975, 26)


def predice(A, B, C, D, E, T, m=M1):
    """ŷ e IP 95 % con M1. En este diseño X'X = 32·I, así que la palanca de un punto x0 es (x0·x0)/32."""
    x = {"A": (A - 2.0) / 1.0, "D": (D - 85) / 5, "E": (E - 250) / 50, "T": T}
    v = [1.0] + [np.prod([x[c] for c in t]) for t in m["terminos"]]
    b = np.array([m["b0"]] + [f["coef"] for f in m["anova"]])
    yh = float(np.array(v) @ b)
    lev = float(np.dot(v, v)) / N
    hw = tcr26 * math.sqrt(m["error"]["MS"] * (1 + lev))
    return yh, yh - hw, yh + hw


# comprobación contra el JSON (condiciones actuales)
pp = predice(2, 60, 80, 85, 250, -1)
assert abs(pp[0] - M1["recetas"][0]["T_bajo"]["pred"]) < 1e-9 and abs(pp[1] - M1["recetas"][0]["T_bajo"]["IP95"][0]) < 1e-9
pp = predice(1.8, 60, 80, 85, 250, +1)
assert abs(pp[2] - M1["recetas"][1]["T_alto"]["IP95"][1]) < 1e-9
V["op1_Talto_actual"] = predice(2, 60, 80, 85, 250, +1)
V["op1_prev"] = predice(2, 60, 80, 85, 250, -1)
V["op2"] = [(a, predice(a, 60, 80, 85, 250, -1), predice(a, 60, 80, 85, 250, +1)) for a in (1.5, 2.0, 2.5)]
V["ej_R1"] = (predice(1.8, 60, 80, 85, 250, -1), predice(1.8, 60, 80, 85, 250, +1))
V["EE_dif_dos_reps"] = s1 * math.sqrt(2)
# error puro de las dos lecturas de la prueba previa
prev = M1["prueba_previa"]["observados"]
V["prev_s2"] = (prev[0] - prev[1]) ** 2 / 2
V["prev_s"] = math.sqrt(V["prev_s2"])

# ---------------------------------------------------------------- C89: Box y Meyer
disp = M1["supuestos"]["dispersion"]["tabla"]
V["disp"] = disp
V["disp_media"] = M1["supuestos"]["dispersion"]["media"]; V["disp_desv"] = M1["supuestos"]["dispersion"]["desv"]
bt = disp[0]
assert bt["termino"] == "BT"
assert abs(math.log(bt["s_mas"] ** 2 / bt["s_menos"] ** 2) - bt["F_estrella"]) < 1e-9
V["BT_p"] = 2 * stats.norm.sf(abs(bt["z"]))
V["BT_familia"] = 1 - (1 - V["BT_p"]) ** 21

# ---------------------------------------------------------------- C81: pruebas de supuestos, recalculadas a mano contra el JSON
S = M1["supuestos"]
res = np.array([r["residuo"] for r in S["por_corrida"]])           # en orden de corrida
fit = np.array([r["ajustado"] for r in S["por_corrida"]])
V["res"] = res; V["fit"] = fit
dw = (np.diff(res) ** 2).sum() / (res ** 2).sum()
r1 = (res[1:] @ res[:-1]) / (res @ res)
assert abs(dw - S["independencia"]["durbin_watson"]) < 1e-9 and abs(r1 - S["independencia"]["autocorr_lag1"]) < 1e-9
sg = res > 0; n1, n2 = int(sg.sum()), int((~sg).sum())
V["rachas"] = {"n1": n1, "n2": n2}
mu = 2 * n1 * n2 / (n1 + n2) + 1; var = 2 * n1 * n2 * (2 * n1 * n2 - n1 - n2) / ((n1 + n2) ** 2 * (n1 + n2 - 1))
V["rachas"].update(mu=mu, var=var, sd=math.sqrt(var))
assert abs(mu - S["independencia"]["rachas_esperadas"]) < 1e-9
# Brown-Forsythe a mano para el factor T
rT = {}
def bf_manual(a, b):
    za = np.abs(a - np.median(a)); zb = np.abs(b - np.median(b)); z = np.concatenate([za, zb])
    num = (len(a) * (za.mean() - z.mean()) ** 2 + len(b) * (zb.mean() - z.mean()) ** 2) / 1
    den = (((za - za.mean()) ** 2).sum() + ((zb - zb.mean()) ** 2).sum()) / (len(a) + len(b) - 2)
    return num / den
resd = {r["orden_corrida"]: r["residuo"] for r in S["por_corrida"]}
rr = np.array([resd[o] for o in orden])                                  # residuos alineados con X6
Wm = bf_manual(rr[X6[:, 0] < 0], rr[X6[:, 0] > 0])
assert abs(Wm - S["varianza_constante"]["brown_forsythe"]["A"]["W"]) < 1e-9
V["BF_A_manual"] = Wm
# Anderson-Darling a mano
z = np.sort((rr - rr.mean()) / rr.std(ddof=1)); n = N; i = np.arange(1, n + 1)
A2s = -n - ((2 * i - 1) * (stats.norm.logcdf(z) + stats.norm.logsf(z[::-1]))).sum() / n
assert abs(A2s - S["normalidad"]["anderson_A2"]) < 1e-9
V["AD_mod"] = A2s * (1 + 0.75 / n + 2.25 / n ** 2)
# Breusch-Pagan a mano
Xm = matriz(M1["terminos"]); bu = np.linalg.lstsq(Xm, rr ** 2, rcond=None)[0]
u = rr ** 2; r2u = 1 - ((u - Xm @ bu) ** 2).sum() / ((u - u.mean()) ** 2).sum()
assert abs(N * r2u - S["varianza_constante"]["breusch_pagan"]["LM"]) < 1e-9
V["BP_R2"] = r2u
# atípicos: grados de libertad
V["at_gl"] = N - (len(M1["terminos"]) + 1) - 1
# h_ii de M1 (todas iguales)
Hm = Xm @ np.linalg.inv(Xm.T @ Xm) @ Xm.T
V["h_M1"] = (float(np.diag(Hm).min()), float(np.diag(Hm).max()))

# ---------------------------------------------------------------- C40: cuantiles seminormales
V["q_min"] = stats.norm.ppf(0.5 + 0.5 * (0 + 0.5) / 31)
V["q_max"] = stats.norm.ppf(0.5 + 0.5 * (30 + 0.5) / 31)
assert abs(V["q_max"] - J["efectos"][0]["cuantil_seminormal"]) < 1e-12

# ---------------------------------------------------------------- C23: tabla de niveles (Tabla 1 del caso, resumen-caso.md)
V["niveles"] = [("A", "grasa (%)", "0 a 5", "0,2 / 2", 1, 3, 2), ("C", "apertura del plato (%)", "50 a 100", "5 / 20", 70, 90, 20),
                ("D", "temperatura (°C)", "70 a 90", "5 / 10", 80, 90, 10), ("E", "agua (l/min)", "200 a 400", "20 / 100", 200, 300, 100)]

# ---------------------------------------------------------------- C12: ejemplo de cálculo del total
W = (25, 15, 10, 5, 10, 15, 10, 5, 5)
D1 = (5, 5, 5, 5, 5, 3, 5, 5, 5); D2 = (5, 5, 5, 3, 5, 3, 5, 5, 4)
V["tot_D1"] = sum(w * s for w, s in zip(W, D1)) / 100
V["tot_D2"] = sum(w * s for w, s in zip(W, D2)) / 100
assert abs(V["tot_D1"] - 4.70) < 1e-12 and abs(V["tot_D2"] - 4.55) < 1e-12

if __name__ == "__main__":
    for k, v in V.items():
        if k not in ("res", "fit", "disp"):
            print(k, v)
