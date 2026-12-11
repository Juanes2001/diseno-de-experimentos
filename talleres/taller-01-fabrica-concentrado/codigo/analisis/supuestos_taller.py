"""Validación de supuestos de M1 (A, D, E, T, AD) del taller «Fábrica de Concentrado»: calcula lo que reporta la sección 5.
Residuos de M1 con las corridas 1-32 de Resultados.xlsx. Pruebas: Shapiro-Wilk, Levene (mediana) y Bartlett por factor,
Durbin-Watson con los límites de la Tabla A8 de Gutiérrez Pulido y De la Vara (2008) y estadísticos de dispersión F* (Montgomery, 2004, §6-5, ecs. 6-24 y 6-25).
Uso: python supuestos_taller.py [Resultados.xlsx] [salida.json]
"""
import sys, json, math, itertools
import numpy as np, openpyxl
from scipy import stats

XLSX = sys.argv[1] if len(sys.argv) > 1 else '../../Resultados.xlsx'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'resultados_supuestos.json'
ws = openpyxl.load_workbook(XLSX, data_only=True).active
dis = sorted([r for r in ws.iter_rows(min_row=2, values_only=True) if r[0] is not None and r[0] <= 32], key=lambda r: r[0])
assert len(dis) == 32
orden = np.array([r[0] for r in dis])
C = {'A': np.array([r[1] - 2 for r in dis], float), 'B': np.array([(r[2] - 50) / 10 for r in dis], float),
     'C': np.array([(r[3] - 80) / 10 for r in dis], float), 'D': np.array([(r[4] - 85) / 5 for r in dis], float),
     'E': np.array([(r[5] - 250) / 50 for r in dis], float), 'T': np.array([1.0 if r[6] == 'Alto' else -1.0 for r in dis])}
assert all(set(np.unique(v)) == {-1.0, 1.0} for v in C.values())
y = np.array([r[7] for r in dis], float)
X = np.column_stack([np.ones(32), C['A'], C['D'], C['E'], C['T'], C['A'] * C['D']])
b = np.linalg.solve(X.T @ X, X.T @ y); e = y - X @ b; N = 32; p = 6
R = {'n': N, 'p': p, 'MSE': float(e @ e / (N - p))}

sw = stats.shapiro(e)
R['normalidad'] = {'shapiro_W': float(sw.statistic), 'shapiro_P': float(sw.pvalue)}

R['varianza'] = {}
for f in 'ABCDET':
    m, a = e[C[f] < 0], e[C[f] > 0]
    lv = stats.levene(m, a, center='median'); bt = stats.bartlett(m, a)
    R['varianza'][f] = {'n_menos': len(m), 'n_mas': len(a), 's_menos': float(m.std(ddof=1)), 's_mas': float(a.std(ddof=1)),
                        'levene_W': float(lv.statistic), 'levene_P': float(lv.pvalue), 'bartlett_chi2': float(bt.statistic), 'bartlett_P': float(bt.pvalue)}

d = float(np.sum(np.diff(e) ** 2) / np.sum(e ** 2))      # residuos en el orden de corrida (orden = EXP ascendente)
dL, dU = 1.11, 1.82                                       # Gutiérrez Pulido y De la Vara (2008), Tabla A8, p. 520: n = 32, p - 1 = 5, alfa = 0,05
R['durbin_watson'] = {'d': d, 'd_prima_4_menos_d': 4 - d, 'dL': dL, 'dU': dU, 'n': N, 'p_menos_1': p - 1}

filas = []
for t in list(itertools.chain(('A', 'B', 'C', 'D', 'E', 'T'), itertools.combinations('ABCDET', 2))):
    col = C[t] if isinstance(t, str) else C[t[0]] * C[t[1]]
    nombre = t if isinstance(t, str) else ''.join(t)
    sp, sm = float(e[col > 0].std(ddof=1)), float(e[col < 0].std(ddof=1))
    filas.append({'termino': nombre, 's_mas': sp, 's_menos': sm, 'F_estrella': math.log(sp ** 2 / sm ** 2)})
filas.sort(key=lambda r: -abs(r['F_estrella']))
R['dispersion'] = filas
R['residuos'] = [{'orden_corrida': int(o), 'residuo': float(v)} for o, v in zip(orden, e)]
json.dump(R, open(OUT, 'w'), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in R.items() if k != 'residuos'}, indent=1, ensure_ascii=False))
