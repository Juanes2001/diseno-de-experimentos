#!/usr/bin/env python3
"""Recálculo del caso Şirinterlikçi et al. (2009) a partir de las sumas de cuadrados de sus Tablas 4 y 5.

Salida: JSON con (a) las tablas del artículo transcritas literalmente, (b) las cifras recalculadas
(|efecto|, coeficiente implicado, % de SST, R², R² ajustado, F y P de los modelos), (c) la verificación de la
estructura de alias deducida y (d) las propiedades de las dos opciones de diseño propuestas.

Uso: recalculo_caso_robot.py salida.json
"""
import itertools
import json
import sys

import numpy as np
from scipy import stats

# --------------------------------------------------------------------------- Tablas del artículo (literales)
# Cada fila: (término, SS, DF, MS, F, p, negrita en el artículo). Cadenas tal como están impresas.
T4 = {
    "filas": [
        ("S", "2.362", 1, "2.362", "6.970", "0.027", True),
        ("W", "0.150", 1, "0.150", "0.444", "0.522", False),
        ("M", "6.132", 1, "6.132", "18.096", "0.002", True),
        ("SW=PD", "0.052", 1, "0.052", "0.153", "0.705", False),
        ("SM=DI", "0.383", 1, "0.383", "1.129", "0.316", False),
        ("PI=WM", "0.077", 1, "0.077", "0.227", "0.645", False),
    ],
    "error": ("Error", "3.049", 9, "0.339"),
    "total": ("Total", "12.205", 15),
}
T5 = {
    "filas": [
        ("P", "0.01545", 1, "0.01545", "0.852", "0.383", False),
        ("M", "0.10553", 1, "0.10553", "5.821", "0.042", True),
        ("I", "0.01733", 1, "0.01733", "0.956", "0.357", False),
        ("SP=WD", "0.11126", 1, "0.11126", "6.137", "0.038", True),
        ("SM=DI", "0.04402", 1, "0.04402", "2.428", "0.158", False),
        ("SC=PW=MD", "0.01580", 1, "0.01580", "0.871", "0.378", False),
        ("PM=WI", "0.03213", 1, "0.03213", "1.772", "0.220", False),
    ],
    "error": ("Error", "0.14502", 8, "0.01813"),
    "total": ("Total", "0.48654", 15),
}
ECS = {
    "ec6": {"const": -1.561, "S": -0.096, "M": -0.155},
    "ec7": {"const": 0.1758, "M": -0.0203, "SP": -0.0208},
}


def f(x):
    return float(x)


def analiza(T, nombre_corregido=None):
    sst = f(T["total"][1])
    sse = f(T["error"][1])
    gle = T["error"][2]
    mse = sse / gle
    filas = []
    for (t, ss, df, ms, F, p, neg) in T["filas"]:
        ss = f(ss)
        filas.append({
            "termino": t, "SS": ss, "F0": ss / mse, "P": float(stats.f.sf(ss / mse, 1, gle)),
            "efecto_abs": float(np.sqrt(ss) / 2), "coef_implicado": float(np.sqrt(ss) / 4),
            "pct_sst": 100 * ss / sst,
        })
    ssm = sum(r["SS"] for r in filas)
    k = len(filas)
    r2 = 1 - sse / sst
    r2a = 1 - (sse / gle) / (sst / 15)
    F0 = (ssm / k) / mse
    modelo_tabla = {
        "terminos": k, "SS_modelo": ssm, "SSE": sse, "gl_error": gle, "R2": 100 * r2, "R2_ajust": 100 * r2a,
        "F0": F0, "gl_modelo": k, "P": float(stats.f.sf(F0, k, gle)),
        "suma_terminos_mas_error": ssm + sse, "SST": sst,
    }
    return sst, sse, gle, mse, filas, modelo_tabla


def modelo_dos(filas, nombres, sst):
    """Modelo reducido con dos términos (ecs. 6 y 7): el resto de la SST pasa al error con 13 gl."""
    sel = [r for r in filas if r["termino"] in nombres]
    ssm = sum(r["SS"] for r in sel)
    sse = sst - ssm
    gle = 15 - len(sel)
    mse = sse / gle
    out = {"terminos": nombres, "SS_modelo": ssm, "SSE": sse, "gl_error": gle, "MSE": mse, "S": float(np.sqrt(mse)),
           "R2": 100 * (1 - sse / sst), "R2_ajust": 100 * (1 - mse / (sst / 15))}
    for r in sel:
        F0 = r["SS"] / mse
        out[f"F0_{r['termino']}"] = F0
        out[f"P_{r['termino']}"] = float(stats.f.sf(F0, 1, gle))
    F0m = (ssm / len(sel)) / mse
    out["F0_modelo"] = F0m
    out["P_modelo"] = float(stats.f.sf(F0m, len(sel), gle))
    return out


# --------------------------------------------------------------------------- Diseños (alias)
def col(nombre, factores, M):
    """Columna ±1 de un efecto (producto de columnas de factores) en la matriz M (dict factor→vector)."""
    v = np.ones(next(iter(M.values())).shape[0])
    for ch in nombre:
        v = v * M[ch]
    return v


def base(k):
    return np.array(list(itertools.product([-1, 1], repeat=k)))[:, ::-1]


def cadenas_dobles(M, factores):
    """Agrupa las interacciones dobles cuyas columnas coinciden (salvo signo)."""
    pares = ["".join(p) for p in itertools.combinations(factores, 2)]
    grupos = []
    for p in pares:
        c = col(p, factores, M)
        for g in grupos:
            if abs(np.dot(c, col(g[0], factores, M))) == len(c):
                g.append(p)
                break
        else:
            grupos.append([p])
    return grupos


def palabras_relacion(M, factores):
    """Palabras de la relación definidora: todo producto de factores cuya columna es constante."""
    out = []
    for r in range(2, len(factores) + 1):
        for w in itertools.combinations(factores, r):
            c = col("".join(w), factores, M)
            if abs(c.sum()) == len(c):
                out.append(("".join(w), int(np.sign(c.sum()))))
    return out


def disenos():
    res = {}
    # Diseño del artículo, con S=A, P=B, W=C, M=D, D=E, I=F: E = ABC, F = BCD  →  D = SPW, I = PWM
    b = base(4)
    M = {"S": b[:, 0], "P": b[:, 1], "W": b[:, 2], "M": b[:, 3]}
    M["D"] = M["S"] * M["P"] * M["W"]
    M["I"] = M["P"] * M["W"] * M["M"]
    fac = ["S", "P", "W", "M", "D", "I"]
    pal = palabras_relacion(M, fac)
    ch = cadenas_dobles(M, fac)
    res["articulo"] = {
        "corridas": 16,
        "generadores": "D = SPW, I = PWM (rótulos de factores del artículo)",
        "palabras": [{"palabra": w, "signo": s, "longitud": len(w)} for w, s in pal],
        "resolucion": min(len(w) for w, _ in pal),
        "cadenas_dobles": [g for g in ch], "n_cadenas_dobles": len(ch),
        "n_dobles": 15,
    }
    # Palabras esperadas (deducidas de las cadenas de alias del artículo): SPWD, SMDI, PWMI
    esperadas = sorted("".join(sorted(x)) for x in ("SPWD", "SMDI", "PWMI"))
    res["articulo"]["coincide_con_deducido"] = sorted("".join(sorted(w)) for w, _ in pal) == esperadas
    # Los rótulos del artículo (cadenas) como conjuntos, para compararlos con el texto
    res["articulo"]["cadenas_ordenadas"] = sorted(["=".join("".join(sorted(p)) for p in g) for g in ch])

    # Opción B: 2^(6-1) de resolución VI, I = SPWMDI (I = identidad)
    b5 = base(5)
    MB = {"S": b5[:, 0], "P": b5[:, 1], "W": b5[:, 2], "M": b5[:, 3], "D": b5[:, 4]}
    MB["I"] = MB["S"] * MB["P"] * MB["W"] * MB["M"] * MB["D"]
    facB = ["S", "P", "W", "M", "D", "I"]
    palB = palabras_relacion(MB, facB)
    chB = cadenas_dobles(MB, facB)
    cols = [col(x, facB, MB) for x in facB] + [col("".join(p), facB, MB) for p in itertools.combinations(facB, 2)]
    G = np.array(cols)
    ortog = bool(np.allclose(G @ G.T, 32 * np.eye(len(cols))))
    control, ruido = ["S", "M", "D", "I"], ["P", "W"]
    cxn = ["".join(sorted(c + r, key=facB.index)) for c in control for r in ruido]
    res["opcion_B"] = {
        "corridas": 32, "palabras": [{"palabra": w, "signo": s, "longitud": len(w)} for w, s in palB],
        "resolucion": min(len(w) for w, _ in palB), "n_cadenas_dobles": len(chB), "n_dobles": 15,
        "principales_y_dobles_mutuamente_ortogonales": ortog, "columnas_comparadas": len(cols),
        "interacciones_control_x_ruido": cxn, "n_control_x_ruido": len(cxn),
        "lecturas_con_35": 32 * 35,
        "gl_triples": 31 - 6 - 15,
    }
    # Opción A: interno 2^(4-1) con Id = SMDI (8) × externo 2^2 en P y W (4) = 32
    b3 = base(3)
    IA = {"S": b3[:, 0], "M": b3[:, 1], "D": b3[:, 2]}
    IA["I"] = IA["S"] * IA["M"] * IA["D"]
    ext = base(2)
    filas = [(i, e) for i in range(8) for e in range(4)]
    MA = {k: np.array([IA[k][i] for i, e in filas]) for k in ["S", "M", "D", "I"]}
    MA["P"] = np.array([ext[e, 0] for i, e in filas])
    MA["W"] = np.array([ext[e, 1] for i, e in filas])
    facA = ["S", "P", "W", "M", "D", "I"]
    chA = cadenas_dobles(MA, facA)
    # ¿Cada control × ruido tiene una columna distinta de las demás dobles y de los principales?
    todas = {x: col(x, facA, MA) for x in facA}
    todas.update({"".join(p): col("".join(p), facA, MA) for p in itertools.combinations(facA, 2)})
    libres = []
    for c in cxn:
        cc = todas[c]
        otros = [v for k, v in todas.items() if k != c]
        libres.append(all(abs(np.dot(cc, o)) < 32 for o in otros))
    palA = palabras_relacion(IA, ["S", "M", "D", "I"])
    res["opcion_A"] = {
        "corridas": 32, "interno": 8, "externo": 4,
        "palabras_interno": [{"palabra": w, "signo": s} for w, s in palA],
        "cadenas_dobles_control": [g for g in cadenas_dobles(IA, ["S", "M", "D", "I"])],
        "cadenas_dobles_total": [g for g in chA],
        "control_x_ruido_libres": bool(all(libres)), "lecturas_con_35": 32 * 35,
    }
    return res


def main(out):
    sst4, sse4, gle4, mse4, f4, m4 = analiza(T4)
    sst5, sse5, gle5, mse5, f5, m5 = analiza(T5)
    e6 = modelo_dos(f4, ["S", "M"], sst4)
    e7 = modelo_dos(f5, ["M", "SP=WD"], sst5)
    coefs = []
    for nombre, tabla, ec, trm, art in (("Exactitud, ecuación 6", f4, "ec6", "S", -0.096),
                                       ("Exactitud, ecuación 6", f4, "ec6", "M", -0.155),
                                       ("Repetibilidad, ecuación 7", f5, "ec7", "M", -0.0203),
                                       ("Repetibilidad, ecuación 7", f5, "ec7", "SP=WD", -0.0208)):
        r = next(x for x in tabla if x["termino"] == trm)
        coefs.append({"respuesta": nombre, "termino": trm, "coef_articulo": abs(art), "coef_implicado": r["coef_implicado"],
                      "razon": r["coef_implicado"] / abs(art)})
    resultado = {
        "articulo": {
            "tabla4": T4, "tabla5": T5, "ecuaciones": ECS,
            "pagina": {"tabla1": 4, "tabla2": 5, "tabla3": 5, "tabla4": 7, "tabla5": 8, "ec1": 5, "ec2_5": 6, "ec6_7": 8},
        },
        "recalculo": {
            "exactitud": {"SST": sst4, "error_SS": sse4, "error_gl": gle4, "error_MS": mse4, "terminos": f4,
                          "modelo_tabla": m4, "modelo_ec6": e6},
            "repetibilidad": {"SST": sst5, "error_SS": sse5, "error_gl": gle5, "error_MS": mse5, "terminos": f5,
                              "modelo_tabla": m5, "modelo_ec7": e7},
            "coeficientes": coefs,
            "pct_error_agrupado": {"exactitud": 100 * sse4 / sst4, "repetibilidad": 100 * sse5 / sst5},
            "bonferroni": {"m": 15, "alfa": 0.05, "umbral": 0.05 / 15},
            "porcentajes_niveles": {"carga_pct_capacidad": 100 * 4.54 / 16, "velocidad_alto_pct_max": 100 * 2000 / 3000,
                                    "velocidad_bajo_pct_max": 100 * 500 / 3000},
            "lecturas": {"articulo": 16 * 35},
        },
        "disenos": disenos(),
    }
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(resultado, fh, ensure_ascii=False, indent=1)
    # Resumen en pantalla
    print("SST4 %.3f  SST5 %.5f" % (sst4, sst5))
    print("Tabla 4: suma %.3f + error %.3f = %.3f" % (m4["SS_modelo"], sse4, m4["suma_terminos_mas_error"]))
    print("Tabla 5: suma %.5f + error %.5f = %.5f" % (m5["SS_modelo"], sse5, m5["suma_terminos_mas_error"]))
    for nom, m in (("T4", m4), ("ec6", e6), ("T5", m5), ("ec7", e7)):
        print(nom, "R2 %.2f  R2aj %.2f  F0 %.3f  P %.5f" % (m["R2"], m["R2_ajust"], m["F0" if "F0" in m else "F0_modelo"],
                                                              m["P" if "P" in m else "P_modelo"]))
    for c in coefs:
        print(c["termino"], "%.4f %.4f %.3f" % (c["coef_articulo"], c["coef_implicado"], c["razon"]))
    print(json.dumps(resultado["disenos"], ensure_ascii=False)[:1500])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "recalculo_caso_robot.json")
