"""Tablas 11 (fila «Solo efectos sobre el margen»), 13 y 14 del informe del taller «Fábrica de Concentrado».
Lee las corridas 1-32 de Resultados.xlsx, ajusta M1 (A, D, E, T, AD) con variables codificadas (−1/+1; A = 2 ± 1, D = 85 ± 5,
E = 250 ± 50, T bajo = −1 y alto = +1) y calcula:
  - Tabla 13: ŷ con T bajo y con T alto, media Ez(y) con σz² = 1, brecha, desviación total y porcentaje dentro de 440-480
    (distribución normal con desviación S de M1 alrededor de cada predicción; lotes de almidón bajo y alto igual de frecuentes)
    para las 8 combinaciones de A, D y E y para las condiciones actuales.
  - Tabla 14: media y desviación según la proporción p de lotes con almidón alto, en las condiciones actuales.
  - Tabla 11, fila «Solo efectos sobre el margen» (modelo con T, A, E y AD): SSE, gl, MSE, S, R² y R² ajustado.
Escribe resultados_media_varianza.json y contrasta cada cifra con la impresa en el informe (assert).
Uso: python tablas_media_varianza.py [Resultados.xlsx] [salida.json]
"""
import itertools
import json
import math
import sys

import numpy as np
import openpyxl
from scipy import stats

XLSX = sys.argv[1] if len(sys.argv) > 1 else '../../Resultados.xlsx'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'resultados_media_varianza.json'
LO, HI = 440.0, 480.0

ws = openpyxl.load_workbook(XLSX, data_only=True).active
filas = [r for r in ws.iter_rows(min_row=2, values_only=True) if r[0] is not None and r[0] <= 32]
assert len(filas) == 32
A = np.array([(r[1] - 2.0) / 1.0 for r in filas]); D = np.array([(r[4] - 85.0) / 5.0 for r in filas])
E = np.array([(r[5] - 250.0) / 50.0 for r in filas]); T = np.array([1.0 if r[6] == 'Alto' else -1.0 for r in filas])
y = np.array([r[7] for r in filas], float)
N = 32
SST = float(((y - y.mean()) ** 2).sum())


def ajusta(cols):
    X = np.column_stack([np.ones(N)] + cols)
    b = np.linalg.inv(X.T @ X) @ X.T @ y
    sse = float(((y - X @ b) ** 2).sum()); gl = N - X.shape[1]; mse = sse / gl
    return {'b': b, 'SSE': sse, 'gl': gl, 'MSE': mse, 'S': math.sqrt(mse), 'R2': 100 * (1 - sse / SST), 'R2_aj': 100 * (1 - mse / (SST / (N - 1)))}


M1 = ajusta([A, D, E, T, A * D])
b0, bA, bD, bE, bT, bAD = M1['b']
S = M1['S']
solo = ajusta([T, A, E, A * D])


def pred(a, d, e, t):
    return float(b0 + bA * a + bD * d + bE * e + bT * t + bAD * a * d)


def dentro(mu):
    return float(stats.norm.cdf((HI - mu) / S) - stats.norm.cdf((LO - mu) / S))


def fila13(a, d, e):
    lo, hi = pred(a, d, e, -1), pred(a, d, e, 1)
    return {'ŷ T bajo': lo, 'ŷ T alto': hi, 'media': (lo + hi) / 2, 'brecha': lo - hi,
            'desv_total': math.sqrt(((lo - hi) / 2) ** 2 + M1['MSE']), 'pct_dentro': 100 * (dentro(lo) + dentro(hi)) / 2}


t13 = []
for a, d, e in itertools.product((1, 3), (80, 90), (200, 300)):
    r = fila13((a - 2.0) / 1.0, (d - 85.0) / 5.0, (e - 250.0) / 50.0)
    t13.append({'A': a, 'D': d, 'E': e, **r})
actuales = {'A': 2, 'D': 85, 'E': 250, **fila13(0.0, 0.0, 0.0)}


def fila14(p):                                     # E(T) = 2p − 1; V(T) = 4p(1 − p)
    return {'p': p, 'media': b0 + bT * (2 * p - 1), 'desv': math.sqrt(bT ** 2 * 4 * p * (1 - p) + M1['MSE'])}


t14 = [fila14(p) for p in (0.0, 0.25, 0.5, 0.75, 1.0)]

# ---- cifras impresas en el informe (se copiaron de las Tablas 11, 13 y 14 de informe-taller.docx)
T13_INF = [  # A, D, E, ŷ T bajo, ŷ T alto, media, brecha, desv. total, % dentro de 440-480
    (1, 80, 200, 468.58, 380.89, 424.73, 87.69, 44.77, 44.8), (1, 80, 300, 445.13, 357.44, 401.29, 87.69, 44.77, 35.7),
    (1, 90, 200, 452.22, 364.54, 408.38, 87.69, 44.77, 45.5), (1, 90, 300, 428.78, 341.09, 384.94, 87.69, 44.77, 5.4),
    (3, 80, 200, 487.23, 399.54, 443.39, 87.69, 44.77, 10.6), (3, 80, 300, 463.78, 376.10, 419.94, 87.69, 44.77, 47.9),
    (3, 90, 200, 489.13, 401.45, 445.29, 87.69, 44.77, 7.8), (3, 90, 300, 465.69, 378.00, 421.84, 87.69, 44.77, 47.0)]
ACT_INF = (462.57, 374.88, 418.73, 87.69, 44.77, 48.3)
T14_INF = [(0.00, 462.57, 9.06), (0.25, 440.65, 39.04), (0.50, 418.73, 44.77), (0.75, 396.80, 39.04), (1.00, 374.88, 9.06)]
SOLO_INF = {'SSE': 2551.14, 'gl': 27, 'MSE': 94.49, 'S': 9.72, 'R2': 96.61, 'R2_aj': 96.11}
M1_INF = {'SSE': 2133.59, 'gl': 26, 'MSE': 82.06, 'S': 9.06, 'R2': 97.17, 'R2_aj': 96.62}


def cerca(x, v, tol, nombre):
    assert abs(x - v) <= tol, f'{nombre}: calculado {x} vs informe {v}'


for r, inf in zip(t13, T13_INF):
    assert (r['A'], r['D'], r['E']) == inf[:3]
    for k, v, tol in zip(('ŷ T bajo', 'ŷ T alto', 'media', 'brecha', 'desv_total', 'pct_dentro'), inf[3:], (5.1e-3,) * 5 + (0.051,)):
        cerca(r[k], v, tol, f'Tabla 13 {inf[:3]} {k}')
for k, v, tol in zip(('ŷ T bajo', 'ŷ T alto', 'media', 'brecha', 'desv_total', 'pct_dentro'), ACT_INF, (5.1e-3,) * 5 + (0.051,)):
    cerca(actuales[k], v, tol, f'Tabla 13 actuales {k}')
for r, (p, m, s) in zip(t14, T14_INF):
    cerca(r['p'], p, 0, 'p'); cerca(r['media'], m, 5.1e-3, f'Tabla 14 media p={p}'); cerca(r['desv'], s, 5.1e-3, f'Tabla 14 desv p={p}')
for nombre, mod, inf in (('solo efectos sobre el margen', solo, SOLO_INF), ('M1', M1, M1_INF)):
    assert mod['gl'] == inf['gl']
    for k in ('SSE', 'MSE', 'S', 'R2', 'R2_aj'):
        cerca(mod[k], inf[k], 5.1e-3, f'Tabla 11 {nombre} {k}')

R = {'coeficientes_M1': {'b0': b0, 'A': bA, 'D': bD, 'E': bE, 'T': bT, 'AD': bAD}, 'S_M1': S, 'MSE_M1': M1['MSE'],
     'tabla_13': t13, 'tabla_13_condiciones_actuales': actuales, 'tabla_14': t14,
     'tabla_11_solo_efectos_sobre_el_margen': {'terminos': ['T', 'A', 'E', 'AD'], **{k: solo[k] for k in ('SSE', 'gl', 'MSE', 'S', 'R2', 'R2_aj')}}}
json.dump(R, open(OUT, 'w'), indent=1, ensure_ascii=False)
print('Tabla 13 (A, D, E | T bajo | T alto | media | brecha | desv. total | % dentro)')
for r in t13 + [actuales]:
    print(f"{r['A']:g} {r['D']:g} {r['E']:g} | {r['ŷ T bajo']:.2f} | {r['ŷ T alto']:.2f} | {r['media']:.2f} | {r['brecha']:.2f} | {r['desv_total']:.2f} | {r['pct_dentro']:.1f}")
print('Tabla 14 (p | media | desviación)')
for r in t14:
    print(f"{r['p']:.2f} | {r['media']:.2f} | {r['desv']:.2f}")
s = R['tabla_11_solo_efectos_sobre_el_margen']
print(f"Tabla 11, solo efectos sobre el margen: SSE {s['SSE']:.2f}, gl {s['gl']}, MSE {s['MSE']:.2f}, S {s['S']:.2f}, R2 {s['R2']:.2f}, R2 aj {s['R2_aj']:.2f}")
print('Todas las cifras coinciden con las impresas en el informe.')
