#!/usr/bin/env python3
"""Comprueba que las cifras del PDF del informe coinciden con resultados_analisis.json.

Uso: verificar_informe_taller.py <resultados_analisis.json> <informe-taller.pdf> [json_de_referencia]

Usa su propio formato numérico (independiente del que usa render_informe_taller.py): coma decimal, 2 decimales en
densidades y efectos, 3 en P, F0 con 2 y porcentajes con 1 o 2 decimales. Las filas de las tablas principales se buscan
como secuencias de celdas consecutivas en el texto del PDF; el resto, como cifras sueltas. Termina con código 1 si algo falla.
"""
import csv
import json
import re
import sys
from pathlib import Path

import pymupdf

AQUI = Path(__file__).resolve().parent


def c(v, nd=2):
    s = f"{v:.{nd}f}"
    if float(s) == 0:
        s = s.lstrip("-")
    return s.replace(".", ",")


def p3(p):
    return "< 0,001" if p < 0.001 else c(p, 3)


def norm(t):
    t = t.replace("−", "-").replace(" ", " ")
    return re.sub(r"\s+", " ", t)


def main(json_path, pdf_path, ref=None):
    J = json.load(open(json_path))
    fallos, ok = [], 0
    if ref:
        if json.load(open(ref)) != J:
            fallos.append(f"el JSON difiere de la referencia {ref}")
        else:
            ok += 1
            print("JSON idéntico a la referencia:", ref)
    doc = pymupdf.open(pdf_path)
    # texto sin las listas del contenido ni la portada: se busca desde el resumen
    paginas = [norm(p.get_text()) for p in doc]
    ini = next(i for i, t in enumerate(paginas) if t.upper().startswith("RESUMEN"))
    T = " ".join(paginas[ini:])
    Tall = " ".join(paginas)

    def must(etq, s):
        nonlocal ok
        if s in T:
            ok += 1
        else:
            fallos.append(f"{etq}: no aparece «{s}»")

    def fila(etq, *celdas):
        must(etq, " ".join(str(x) for x in celdas if str(x) != ""))

    def anova(m, nombre):
        a = m["modelo"]
        fila(f"{nombre} Modelo", "Modelo", c(a["SS"]), a["DF"], c(a["MS"]), c(a["F0"]), p3(a["P"]))
        for r in m["anova"]:
            fila(f"{nombre} {r['SV']}", r["SV"], c(r["SS"]), r["DF"], c(r["MS"]), c(r["F0"]), p3(r["P"]))
        e = m["error"]
        fila(f"{nombre} Error", "Error", c(e["SS"]), e["DF"], c(e["MS"]))
        t = m["total"]
        fila(f"{nombre} Total", "Total", c(t["SS"]), t["DF"])

    def coefs(m, nombre):
        fila(f"{nombre} const", "Constante", c(m["b0"]), c(m["EE_b0"]))
        for r in m["anova"]:
            fila(f"{nombre} coef {r['SV']}", r["SV"], c(r["coef"]), c(r["efecto"]), c(r["EE_coef"]), c(r["t"]), p3(r["P"]), c(r["IC95_inf"]), c(r["IC95_sup"]))

    MC, M1, M2 = J["modelo_completo"], J["M1"], J["M2"]
    # --- descriptivos
    for etq, d in (("Todas las corridas", J["descriptivos"]), ("T bajo (55–65 %)", J["descriptivos"]["T_bajo"]), ("T alto (65–75 %)", J["descriptivos"]["T_alto"])):
        fila(f"descr {etq}", etq, d["n"], c(d["media"]), c(d["desv"]), c(d["min"]), c(d["max"]))
    must("SST", c(J["SST"]))
    # --- efectos y Lenth
    for e in J["efectos"]:
        fila(f"efecto {e['termino']}", e["termino"], e["alias"], c(e["efecto"]), c(e["coef"]), c(e["SS"]), c(e["contrib_pct"]))
    L = J["lenth"]
    fila("Lenth", c(L["s0"]), c(L["PSE"]), c(L["gl"]), c(L["ME"]), c(L["SME"]))
    must("ME en texto", f"({c(L['ME'])})")
    # --- ANOVA y coeficientes
    anova(MC, "completo")
    anova(M1, "M1")
    anova(M2, "M2")
    coefs(M1, "M1")
    coefs(M2, "M2")
    for nombre, m in (("completo", MC), ("M1", M1), ("M2", M2)):
        fila(f"ajuste {nombre}", len(m["terminos"]), c(m["S"]), c(100 * m["R2"]), c(100 * m["R2_aj"]), c(100 * m["R2_pred"]), c(m["PRESS"]))
    for nombre, m in (("M1", M1), ("M2", M2)):
        must(f"{nombre} R2", c(100 * m["R2"]) + " %")
        must(f"{nombre} R2 pred", c(100 * m["R2_pred"]) + " %")
        must(f"{nombre} S", "S = " + c(m["S"]))
    te = M1["terminos_eliminados"]
    must("eliminados F0", f"F0 = {c(te['F0'])} (P = {c(te['P'], 3)}")
    # ecuaciones
    u = M1["ecuacion_unidades_reales"]
    must("ecuación real const", c(u["const"], 4))
    for k in ("A", "D", "E", "T", "A*D"):
        must(f"ecuación real {k}", c(abs(u[k]), 4))
    # --- control x ruido
    cx = J["control_x_ruido"]
    g = cx["gamma_T"]
    gam = next(a for a in MC["anova"] if a["SV"] == "T")
    fila("gamma", "γ (T)", c(g["coef"]), c(g["EE_coef"]), c(g["IC95_inf"]), c(g["IC95_sup"]), c(gam["F0"]), p3(g["P"]))
    for d in cx["deltas"]:
        fila(f"delta {d['termino']}", f"δ{d['termino'][0]} ({d['termino']})", c(d["coef"]), c(d["EE_coef"]), c(d["IC95_inf"]), c(d["IC95_sup"]), c(d["F0"]), p3(d["P"]))
    cj = cx["F_conjunta_5_CxN"]
    must("F conjunta", f"F0 = {c(cj['F0'])}")
    must("P conjunta", f"P = {c(cj['P'], 3)}")
    must("potencia coef", c(J["potencia"]["coef_detectable_alfa05_pot80"]))
    o = cx["caso_mas_optimista"]
    must("brecha más optimista", c(o["brecha_minima_entre_niveles_de_T"]))
    must("suma |δ|", c(o["suma_de_|delta|_en_el_limite_del_IC95"]))
    # --- vértices y recetas
    for nombre, m in (("M1", M1), ("M2", M2)):
        for v in m["vertices_ADE"]:
            fila(f"vértice {nombre}", c(2 + v["A"], 1), 85 + 5 * v["D"], 250 + 50 * v["E"], c(v["y_T_bajo"]), c(v["y_T_alto"]), c(v["media"]), c(v["brecha"]), c(v["desv_total"]))
        for r in m["recetas"]:
            n = r["nombre"].split(":")[0]
            b, a = r["T_bajo"], r["T_alto"]
            fila(f"pred {nombre} {n}", n, c(b["pred"]), f"[{c(b['IC95'][0])}; {c(b['IC95'][1])}]", f"[{c(b['IP95'][0])}; {c(b['IP95'][1])}]",
                 c(a["pred"]), f"[{c(a['IC95'][0])}; {c(a['IC95'][1])}]", f"[{c(a['IP95'][0])}; {c(a['IP95'][1])}]")
            f, pd = r["fraccion_440_480"], r["perdida_cuadratica_E[(y-460)^2]"]
            pc = lambda x: "< 0,1 %" if 100 * x < 0.05 else c(100 * x, 1) + " %"
            fila(f"métricas {nombre} {n}", n, c(r["brecha_T_bajo_menos_T_alto"]), pc(f["solo_T_bajo"]), pc(f["solo_T_alto"]), pc(f["mezcla_50_50"]),
                 c(pd["solo_T_bajo"]), c(pd["solo_T_alto"]), c(pd["mezcla_50_50"]))
    for k, m in (("M1", M1), ("M2", M2)):
        must(f"región {k}", c(m["region"]["brecha_minima"]["brecha"]))
    must("media máxima región", c(M1["region"]["media_maxima"]["media_Ez"]))
    # --- prueba previa e histórico
    pq = M1["prueba_previa"]
    for y in pq["observados"]:
        must("prueba previa Y", "Y = " + c(y))
    must("prueba previa media", c(pq["media_observada"]))
    must("prueba previa pred", c(pq["prediccion"]["pred"]))
    must("prueba previa P", f"(P = {c(pq['P'], 3)})")
    h = M1["historico"]
    for k in ("media_modelo(sigz2=1)", "desv_modelo(sigz2=1)"):
        must(f"histórico {k}", c(h[k]))
    must("histórico caso", c(h["media_caso"]))
    # --- supuestos de M1
    S = M1["supuestos"]
    n_ = S["normalidad"]
    must("Shapiro", f"W = {c(n_['shapiro_W'], 3)} (P = {c(n_['shapiro_P'], 3)})")
    must("Anderson", f"A² = {c(n_['anderson_A2'], 3)} (P = {c(n_['anderson_P'], 3)})")
    for k, v in S["varianza_constante"]["brown_forsythe"].items():
        etq = k if k in "ABCDET" else "Valores ajustados"
        fila(f"BF {k}", etq, c(v["W"]), c(v["P"], 3), c(v["s_menos"]), c(v["s_mas"]))
    bp = S["varianza_constante"]["breusch_pagan"]
    must("Breusch-Pagan", f"LM = {c(bp['LM'])} con {bp['DF']} gl (P = {c(bp['P'], 3)})")
    i = S["independencia"]
    must("Durbin-Watson", f"Durbin-Watson es {c(i['durbin_watson'])}")
    must("autocorr", f"{c(i['autocorr_lag1'], 3)} (z = {c(i['autocorr_lag1_z'])}; P = {c(i['autocorr_lag1_P'], 3)})")
    must("rachas", f"{i['rachas']} rachas frente a {c(i['rachas_esperadas'])} esperadas (P = {c(i['rachas_P'], 3)})")
    must("Spearman", f"P = {c(i['spearman_orden_P'], 3)}")
    i2 = M2["supuestos"]["independencia"]
    must("autocorr M2", f"{c(i2['autocorr_lag1'], 3)} (P = {c(i2['autocorr_lag1_P'], 3)})")
    a = S["atipicos"]
    must("atípicos", f"{c(a['max_abs_res_estudentizado_externo'])}, en la corrida {a['orden_corrida']}")
    must("Bonferroni", f"Bonferroni es {c(a['P_bonferroni'], 3)}")
    must("Cook", f"Cook máxima es {c(a['cook_max'], 3)}")
    for t in S["dispersion"]["tabla"]:
        fila(f"dispersión {t['termino']}", t["termino"], c(t["s_mas"]), c(t["s_menos"]), c(t["F_estrella"]), c(t["z"]))
    # --- anexos
    for d in J["datos"]:
        sg = lambda v: "+1" if v > 0 else "-1"
        fila(f"anexo A {d['orden_corrida']}", d["orden_corrida"], d["orden_estandar"], *[sg(d[f]) for f in "ABCDET"], c(d["y"]))
    for r in S["por_corrida"]:
        fila(f"anexo B {r['orden_corrida']}", r["orden_corrida"], r["orden_estandar"], c(r["y"]), c(r["ajustado"]), c(r["residuo"]), c(r["res_estandarizado"]), c(r["res_estudentizado"]))
    # --- ejecución frente al plan
    plan = list(csv.DictReader(open(AQUI.parent / "matriz_aleatorizada.csv", encoding="utf-8")))
    dis = sum(1 for p, d in zip(plan, J["datos"]) if any(int(p[f]) != d[f] for f in "ABCDET") or int(p["orden_corrida"]) != d["orden_corrida"])
    if dis != 0 or len(plan) != 32:
        fallos.append(f"el plan y los datos difieren en {dis} corridas")
    else:
        ok += 1
    must("verificación ejecución", f"hubo {dis} discrepancias")
    # --- matriz de selección (resultado_seleccion.txt)
    txt = (AQUI.parent / "seleccion" / "resultado_seleccion.txt").read_text(encoding="utf-8")
    for l in txt.split("\n"):
        m = re.match(r"(D\d) .*\| ([\d.]+)$", l)
        if m and "|" in l and l.count("|") == 10:
            must(f"matriz {m[1]}", m[2].replace(".", ","))
    must("Monte Carlo D1", "98,8 %")
    # --- estructura
    for malo in ("[[", "@@TOC@@", "nan", "None"):
        if malo in Tall:
            fallos.append(f"aparece «{malo}» en el PDF")
    ntab = len(re.findall(r"Tabla \d+\. ", T))
    nfig = len(re.findall(r"Figura \d+\. ", T))
    print(f"tablas con título: {ntab}; figuras con título: {nfig}; páginas: {len(doc)}; comprobaciones correctas: {ok}")
    if fallos:
        print(f"FALLAN {len(fallos)} comprobaciones:")
        for f in fallos[:60]:
            print("  -", f)
        sys.exit(1)
    print("Verificación completa: todas las cifras del PDF coinciden con el JSON.")


if __name__ == "__main__":
    main(*sys.argv[1:])
