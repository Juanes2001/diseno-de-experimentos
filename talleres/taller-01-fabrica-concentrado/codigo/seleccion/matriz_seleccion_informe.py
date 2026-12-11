"""Matriz de selección del diseño de la Tabla 2 del informe del taller «Fábrica de Concentrado».
Calcula el total de cada diseño como promedio ponderado de sus calificaciones (escala de 1 a 5) con los ocho criterios
de la Tabla 1 (pesos base, suman 100). Es la versión del informe; matriz_seleccion.py (nueve criterios y nueve diseños)
respalda otro documento y no se usa aquí.
Uso: python matriz_seleccion_informe.py   (escribe resultado_matriz_informe.txt en esta carpeta)
"""
import os

CRITERIOS = [
    ("C1", "Interacciones control × ruido estimables y libres de alias", 26),
    ("C2", "Efectos principales libres", 16),
    ("C3", "Interacciones control × control libres", 10),
    ("C4", "Precisión: gl de error limpios y error estándar", 10),
    ("C5", "Economía de corridas y reserva", 16),
    ("C6", "Modelos de media y varianza para encontrar la mejor combinación", 10),
    ("C7", "Supuestos que exige", 6),
    ("C8", "Respaldo bibliográfico del curso", 6),
]
DISENOS = [
    ("D1", "Combinado 2^(6-1)_VI (T = ABCDE)", [5, 5, 5, 5, 3, 5, 5, 5]),
    ("D2", "Cruzado 2^(5-1)_V × T", [5, 5, 5, 5, 3, 5, 5, 4]),
    ("D3", "D1 + 4 puntos centrales (36)", [5, 5, 5, 5, 2, 5, 5, 5]),
    ("D4", "Por etapas: L8 × T (16) + doblez (16)", [5, 5, 2.5, 5, 4, 5, 3, 4]),
    ("D5", "Cruzado L8 × T, Taguchi (16)", [5, 1.5, 1, 2, 5, 3, 2, 4]),
]
TOTALES_INFORME = {"D1": 4.68, "D2": 4.62, "D3": 4.52, "D4": 4.41, "D5": 3.30}

pesos = [c[2] for c in CRITERIOS]
assert sum(pesos) == 100, "los pesos deben sumar 100"

lineas = ["## Matriz de selección del diseño (Tabla 2 del informe; pesos base, escala de 1 a 5)",
          "Diseño | " + " | ".join(f"{c[0]}({c[2]})" for c in CRITERIOS) + " | Total"]
totales = {}
for clave, nombre, notas in DISENOS:
    assert len(notas) == len(pesos)
    total = sum(n * p for n, p in zip(notas, pesos)) / sum(pesos)
    totales[clave] = total
    assert round(total, 2) == TOTALES_INFORME[clave], (clave, total)
    celdas = " | ".join(f"{n:g}".replace(".", ",") for n in notas)
    tot_txt = f"{total:.2f}".replace(".", ",")
    lineas.append(f"{clave} {nombre} | {celdas} | {tot_txt}")
orden = sorted(totales, key=lambda k: -totales[k])
lineas.append("")
lineas.append("Orden por total: " + ", ".join(f"{k} " + f"{totales[k]:.2f}".replace(".", ",") for k in orden))
salida = "\n".join(lineas)
print(salida)
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultado_matriz_informe.txt"), "w", encoding="utf8").write(salida + "\n")
