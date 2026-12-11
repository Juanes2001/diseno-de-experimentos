"""Cifras del PDF «Respuestas a los comentarios del informe del taller — ronda 3».

Todo se recalcula desde ../analisis/resultados_analisis.json y ../analisis/resultados_confirmacion.json (solo lectura)
y se contrasta (assert, con tolerancia de redondeo) con los valores dados en el encargo y con los del informe.
Uso: from calculos_ronda3 import V
"""
import json
import math
from pathlib import Path

import numpy as np
from scipy import stats

AN = Path(__file__).resolve().parent.parent / "analisis"
J = json.loads((AN / "resultados_analisis.json").read_text(encoding="utf-8"))
C = json.loads((AN / "resultados_confirmacion.json").read_text(encoding="utf-8"))
M1, MC = J["M1"], J["modelo_completo"]
V = {}
N = 32


def cerca(a, b, tol, nombre=""):
    assert abs(a - b) <= tol, f"{nombre}: calculado {a} vs esperado {b}"


b0 = M1["b0"]
mse1 = M1["error"]["MS"]
gl1 = M1["error"]["DF"]
gT = [f for f in M1["anova"] if f["SV"] == "T"][0]["coef"]
t26 = C["t_crit"]
cerca(b0, 418.73, 5e-3, "b0"); cerca(mse1, 82.06, 5e-3, "MSE M1"); cerca(t26, 2.0555, 5e-5, "t26"); assert gl1 == 26

# ============================================================ Comentario 2: δ, SS, F, P, prueba conjunta
datos = J["datos"]
cols = {k: np.array([d[k] for d in datos], dtype=float) for k in "ABCDET"}
y = np.array([d["y"] for d in datos])
assert len(y) == 32
MSEc = MC["error"]["MS"]; glc = MC["error"]["DF"]
cerca(MSEc, 87.17, 5e-3, "MSE completo"); assert glc == 10
V["MSEc"], V["glc"] = MSEc, glc
filas = []
for k in "ABCDE":
    prod = cols[k] * cols["T"]
    mas, menos = y[prod == 1], y[prod == -1]
    assert len(mas) == 16 and len(menos) == 16
    efecto = mas.mean() - menos.mean()
    delta = efecto / 2
    ss = N * delta ** 2
    f0 = ss / MSEc
    p = 1 - stats.f.cdf(f0, 1, glc)
    js = [d for d in MC["anova"] if d["SV"] == k + "T"][0]
    cerca(efecto, js["efecto"], 1e-9, "efecto " + k); cerca(delta, js["coef"], 1e-9, "delta " + k)
    cerca(ss, js["SS"], 1e-6, "SS " + k); cerca(f0, js["F0"], 1e-6, "F0 " + k); cerca(p, js["P"], 1e-9, "P " + k)
    filas.append(dict(k=k, mas=mas.mean(), menos=menos.mean(), efecto=efecto, delta=delta, ss=ss, f0=f0, p=p))
V["deltas"] = filas
for f, p in zip(filas, (0.835, 0.630, 0.628, 0.719, 0.094)):
    cerca(f["p"], p, 5e-4, "P tabla 12 " + f["k"])
ET = filas[4]
cerca(ET["efecto"], -6.10, 5e-3, "efecto ET"); cerca(ET["delta"], -3.05, 5e-3, "delta E"); cerca(ET["f0"], 3.42, 5e-3, "F0 ET")
V["EE_coef"] = math.sqrt(MSEc / N)
cerca(V["EE_coef"], 1.65, 5e-3, "EE coef")
V["t_ET"] = ET["delta"] / V["EE_coef"]
cerca(V["t_ET"] ** 2, ET["f0"], 1e-9, "t^2 = F")
SSconj = sum(f["ss"] for f in filas)
MSconj = SSconj / 5
F5 = MSconj / MSEc
P5 = 1 - stats.f.cdf(F5, 5, glc)
cerca(SSconj, 356.97, 5e-3, "SS conjunta"); cerca(MSconj, 71.39, 5e-3, "MS conjunta"); cerca(F5, 0.82, 5e-3, "F conjunta"); cerca(P5, 0.563, 5e-4, "P conjunta")
cerca(P5, J["control_x_ruido"]["F_conjunta_5_CxN"]["P"], 1e-9, "P conj json")
V["conj"] = dict(SS=SSconj, MS=MSconj, F0=F5, P=P5)
V["Fcrit_1_10"] = stats.f.ppf(0.95, 1, glc)
V["Fcrit_5_10"] = stats.f.ppf(0.95, 5, glc)
V["brecha"] = 2 * abs(gT)
cerca(V["brecha"], 87.69, 5e-3, "brecha")
V["cambio_brecha_ET"] = 2 * abs(ET["delta"])      # 6,10

# ============================================================ Comentario 3: histórico del caso
V["hist"] = dict(media=470.129, sd=68.819, N=300, ic_sd=(63.718, 74.815))

# ============================================================ Comentario 4: E(T), V(T)
def ET_(p): return (-1) * (1 - p) + (+1) * p
def VT_(p): return (-1 - ET_(p)) ** 2 * (1 - p) + (1 - ET_(p)) ** 2 * p
for p in (0, 0.25, 0.5, 0.75, 1):
    cerca(ET_(p), 2 * p - 1, 1e-12, "E(T)"); cerca(VT_(p), 4 * p * (1 - p), 1e-12, "V(T)")

# ============================================================ Comentario 5: Tabla 14
def mezcla(p):
    return b0 + gT * (2 * p - 1), math.sqrt(4 * gT ** 2 * p * (1 - p) + mse1)
V["mezcla"] = [(p,) + mezcla(p) for p in (0, 0.25, 0.5, 0.75, 1)]
cerca(mezcla(0)[0], 462.57, 5e-3, "media p=0"); cerca(mezcla(0)[1], 9.06, 5e-3, "sd p=0")
cerca(mezcla(0.5)[1], 44.77, 5e-3, "sd p=0,5")
V["hist_caso"] = (470.13, 68.82)

# ============================================================ Comentario 6: IC y IP
cor = C["corridas"]
c34 = [c for c in cor if c["EXP"] == 34][0]
yh, h0 = c34["pred"], c34["h0"]
cerca(h0, 2 / 32, 1e-12, "h0")
sIC = math.sqrt(mse1 * h0); sIP = math.sqrt(mse1 * (1 + h0))
V["ic"] = dict(yh=yh, h0=h0, t=t26, sIC=sIC, sIP=sIP, IC=(yh - t26 * sIC, yh + t26 * sIC), IP=(yh - t26 * sIP, yh + t26 * sIP),
               mitad_IC=t26 * sIC, mitad_IP=t26 * sIP)
cerca(V["ic"]["IP"][0], 355.69, 5e-3, "IP inf"); cerca(V["ic"]["IP"][1], 394.08, 5e-3, "IP sup")
cerca(V["ic"]["IP"][0], c34["IP95"][0], 1e-9, "IP json")
V["y34"], V["y38"] = c34["Y"], [c for c in cor if c["EXP"] == 38][0]["Y"]
cerca(V["y34"], 383.20, 5e-3, "y34"); cerca(V["y38"], 388.19, 5e-3, "y38")
assert V["y34"] > V["ic"]["IC"][1] and V["y38"] > V["ic"]["IC"][1]
assert V["ic"]["IP"][0] < V["y34"] < V["ic"]["IP"][1]
# prueba previa (sección 4.9): IC del informe [457,91; 467,22]
pred_prev = b0 - gT
V["ic_prev"] = (pred_prev - t26 * sIC, pred_prev + t26 * sIC)
cerca(V["ic_prev"][0], 457.91, 5e-3, "IC prev inf"); cerca(V["ic_prev"][1], 467.22, 5e-3, "IC prev sup")

# ============================================================ Comentarios 7 y 8: curvatura y error puro
prev = (459.22, 472.35)
cu = C["curvatura"]
yF, yC = b0, cu["media_4_lecturas"]
nF, nC = 32, 4
dif = yC - yF
V["curv"] = dict(yF=yF, yC=yC, dif=dif)
cerca(yC, 425.74, 5e-3, "media centro"); cerca(dif, 7.01, 5e-3, "dif")
# las 4 lecturas
lect = [C["puntos"]["actuales"]["Y"][0], C["puntos"]["actuales"]["Y"][1]]
assert abs(np.mean(list(prev) + lect) - yC) < 0.01, (np.mean(list(prev) + lect), yC)   # las de la prueba previa están con 2 decimales
EE = math.sqrt(mse1 * (1 / nC + 1 / nF))
t = dif / EE
P_t = 2 * (1 - stats.t.cdf(abs(t), 26))
SSc = nF * nC * dif ** 2 / (nF + nC)
F_c = SSc / mse1
cerca(EE, 4.80, 5e-3, "EE"); cerca(t, 1.46, 5e-3, "t"); cerca(P_t, 0.156, 5e-4, "P t")
cerca(F_c, t ** 2, 1e-9, "F = t^2")
cerca(P_t, 1 - stats.f.cdf(F_c, 1, 26), 1e-9, "P F = P t")
V["curv"].update(EE=EE, t=t, P=P_t, SS=SSc, F=F_c, Fcrit_1_26=stats.f.ppf(0.95, 1, 26), tcrit=t26)
V["curv"]["mult"] = nF * nC / (nF + nC)

# error puro
pares = [("Prueba previa, T bajo", prev),
         ("Condiciones actuales, T alto (corridas 34 y 38)", (C["puntos"]["actuales"]["Y"][0], C["puntos"]["actuales"]["Y"][1])),
         ("A = 4 % (corridas 36 y 37)", tuple(C["puntos"]["A4"]["Y"])),
         ("A = 5 % (corridas 33 y 35)", tuple(C["puntos"]["A5"]["Y"]))]
V["pares"] = []
for nombre, (a, b) in pares:
    V["pares"].append(dict(nombre=nombre, a=a, b=b, d=a - b, ss=(a - b) ** 2 / 2))
SSpe = sum(p["ss"] for p in V["pares"])
MSpe = SSpe / 4
ep = C["error_puro"]
cerca(SSpe, 440.14, 6e-3, "SS pe"); cerca(MSpe, 110.04, 6e-3, "MS pe"); cerca(math.sqrt(MSpe), 10.49, 5e-3, "raiz")
cerca(SSpe, ep["SS"], 0.02, "SS pe json (previa a 2 decimales)")
F0pe = MSpe / mse1
Ppe = 1 - stats.f.cdf(F0pe, 4, 26)
cerca(F0pe, 1.34, 5e-3, "F pe"); cerca(Ppe, 0.281, 5e-4, "P pe")
V["pe"] = dict(SS=SSpe, MS=MSpe, raiz=math.sqrt(MSpe), F=F0pe, P=Ppe)
# contraste alternativo: SS de curvatura contra el error puro
F_alt = SSc / MSpe
P_alt = 1 - stats.f.cdf(F_alt, 1, 4)
V["curv_pe"] = dict(F=F_alt, P=P_alt, Fcrit=stats.f.ppf(0.95, 1, 4))
# potencia: cuántos gl: cociente bilateral de F
V["Fcrit_4_26"] = stats.f.ppf(0.95, 4, 26)
V["IC_cociente"] = (F0pe / stats.f.ppf(0.975, 4, 26), F0pe * stats.f.ppf(0.975, 26, 4))

# por nivel de T (para la figura): promedio factorial = b0 -/+ gamma; promedio central = media de las 2 lecturas
V["porT"] = {
    "bajo": dict(fact=b0 - gT, cen=float(np.mean(prev)), n=2),
    "alto": dict(fact=b0 + gT, cen=float(np.mean([V["pares"][1]["a"], V["pares"][1]["b"]])), n=2),
}
for k, d in V["porT"].items():
    d["dif"] = d["cen"] - d["fact"]
    d["se"] = math.sqrt(mse1 * (1 / 2 + 1 / 16))
    d["t"] = d["dif"] / d["se"]
    d["P"] = 2 * (1 - stats.t.cdf(abs(d["t"]), 26))
cerca(V["porT"]["bajo"]["P"], 0.640, 5e-4, "P previa")
cerca(V["porT"]["alto"]["P"], 0.124, 5e-4, "P actuales T alto")
cerca((V["porT"]["bajo"]["dif"] + V["porT"]["alto"]["dif"]) / 2, dif, 0.01, "promedio de difs")

# ============================================================ Comentario 7: contraste de la media de m = 2 corridas
for key, (pred, h0_, tt, pp) in {"actuales": (374.88, 0.0625, 1.59, 0.124), "A4": (419.90, 0.375, -0.01, 0.989), "A5": (438.36, 0.6875, -1.37, 0.181)}.items():
    d = C["puntos"][key]
    tcalc = (d["media"] - d["pred"]) / math.sqrt(mse1 * (1 / 2 + d["h0"]))
    pcalc = 2 * (1 - stats.t.cdf(abs(tcalc), 26))
    cerca(tcalc, tt, 5e-3, "t " + key); cerca(pcalc, pp, 1e-3, "P " + key)
    cerca(d["pred"], pred, 5e-3, "pred " + key); cerca(d["h0"], h0_, 1e-9, "h0 " + key)

if __name__ == "__main__":
    for k, v in V.items():
        print(k, v)
