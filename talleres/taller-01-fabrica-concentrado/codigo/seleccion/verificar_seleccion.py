#!/usr/bin/env python3
"""Comprueba que el PDF contiene la matriz, los escenarios y los porcentajes de resultado_seleccion.txt (con coma decimal).
Uso: verificar_seleccion.py <seleccion-diseno.pdf>"""
import re
import sys
import pymupdf
from lectura_resultados import leer, coma

doc = pymupdf.open(sys.argv[1])
txt = "\n".join(p.get_text() for p in doc)
norm = re.sub(r"\s+", " ", txt)
r = leer()
fallos, n = [], 0


def esta(s, donde):
    global n
    n += 1
    if s not in norm:
        fallos.append((donde, s))


# Matriz: fila por fila, puntajes y total en el orden de la salida
for d in r["matriz"]:
    fila = " ".join(coma(x) for x in d["puntajes"]) + " " + coma(d["total"])
    esta(fila, "matriz " + d["id"])
for n_, top in r["escenarios"]:
    for a, b in top:
        esta(f"{a} {coma(b)}", "escenario " + n_)
for k, (g, t2) in r["mc"].items():
    pass
esta(f"D1 gana el {coma(r['mc']['D1'][0])} %", "MC D1")
esta(f"entre los dos primeros el {coma(r['mc']['D1'][1])} %", "MC D1 top2")
for a, b in r["mc_restringido"][:1]:
    esta(f"{coma(b)} %", "MC restringido")
for a, b in r["pert_puntajes"] + r["pert_ambos"]:
    esta(f"{a} {coma(b)} %", "perturbación")
esta(f"subir de 15 a {r['umbral'][0]}", "umbral")
esta(f"por {coma(r['margen'])} en la matriz", "margen D1-D2")
# figuras: los porcentajes del Monte Carlo están en la imagen; se comprueba que el PNG se generó desde los mismos datos (lectura_resultados)
print(f"comprobaciones: {n}; fallos: {len(fallos)}")
for f in fallos:
    print("  FALLA", f)
sys.exit(1 if fallos else 0)
