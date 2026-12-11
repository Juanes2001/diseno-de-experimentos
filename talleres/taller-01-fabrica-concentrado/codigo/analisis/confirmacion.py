"""Corridas de confirmación (EXP 33-38) del taller «Fábrica de Concentrado».
Ajusta M1 (A, D, E, T, AD) con las corridas 1-32 de Resultados.xlsx y evalúa con las corridas 33-38:
intervalos de predicción de una observación nueva (Montgomery, 2004, §10-6, ec. 10-42), prueba de curvatura con puntos
centrales (§6-6, ec. 6-28; error puro con las repeticiones dentro de cada nivel de T, §10-8, ecs. 10-58 y 10-59) y prueba t de dos muestras con varianza combinada
(§2-4.1, ecs. 2-24 y 2-25; IC de la diferencia, §2-4.3, ec. 2-30) para la brecha por almidón en las condiciones actuales.
Uso: python confirmacion.py [Resultados.xlsx] [salida.json]
"""
import sys, json, math
import numpy as np, openpyxl
from scipy import stats

XLSX = sys.argv[1] if len(sys.argv) > 1 else '../../Resultados.xlsx'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'resultados_confirmacion.json'
ws = openpyxl.load_workbook(XLSX, data_only=True).active
filas = [r for r in ws.iter_rows(min_row=2, values_only=True) if r[0] is not None]
dis = [r for r in filas if r[0] <= 32]
conf = [r for r in filas if 33 <= r[0] <= 38]
assert len(dis) == 32 and len(conf) == 6
PREVIA = [459.22, 472.35]            # prueba previa: condiciones actuales con T bajo

def x0(A, D, E, T):                  # 1, a, d, e, t, a*d (codificados)
    a, d, e = A - 2, (D - 85) / 5, (E - 250) / 50
    t = 1.0 if T == 'Alto' else -1.0
    return np.array([1.0, a, d, e, t, a * d])

X = np.array([x0(r[1], r[4], r[5], r[6]) for r in dis]); y = np.array([r[7] for r in dis], float)
XtXi = np.linalg.inv(X.T @ X); b = XtXi @ X.T @ y
res = y - X @ b; gl = 32 - 6; MSE = float(res @ res / gl); tcr = float(stats.t.ppf(.975, gl))
R = {'coef': dict(zip(['b0', 'A', 'D', 'E', 'T', 'AD'], map(float, b))), 'MSE': MSE, 'S': math.sqrt(MSE), 'gl': gl, 't_crit': tcr}

def pred(A, D, E, T):
    v = x0(A, D, E, T); yh = float(v @ b); h = float(v @ XtXi @ v)
    return yh, h, [yh - tcr * math.sqrt(MSE * (1 + h)), yh + tcr * math.sqrt(MSE * (1 + h))]

R['corridas'] = []
for r in conf:                       # por corrida, en orden de ejecución
    yh, h, ip = pred(r[1], r[4], r[5], r[6])
    R['corridas'].append({'EXP': r[0], 'A': r[1], 'D': r[4], 'E': r[5], 'T': r[6], 'Y': r[7], 'pred': yh, 'h0': h, 'IP95': ip, 'dentro_IP': ip[0] <= r[7] <= ip[1]})

R['puntos'] = {}
for nombre, A in (('actuales', 2), ('A4', 4), ('A5', 5)):
    c = [k for k in R['corridas'] if k['A'] == A]; assert len(c) == 2
    ys = [k['Y'] for k in c]; ybar = float(np.mean(ys)); yh, h, ip = c[0]['pred'], c[0]['h0'], c[0]['IP95']
    R['puntos'][nombre] = {'Y': ys, 'media': ybar, 'pred': yh, 'h0': h, 'IP95': ip, 'diferencia': ybar - yh}
R['todas_dentro_IP'] = all(k['dentro_IP'] for k in R['corridas'])

# prueba previa (2 lecturas, condiciones actuales con T bajo): intervalo de predicción de M1 en ese punto (§10-6)
yh0, h0_, ip0 = pred(2, 85, 250, 'Bajo')
R['prueba_previa'] = {'Y': PREVIA, 'pred': yh0, 'h0': h0_, 'IP95': ip0, 'dentro_IP': all(ip0[0] <= v <= ip0[1] for v in PREVIA)}

# curvatura con puntos centrales (Montgomery, 2004, §6-6): centros = condiciones actuales con T bajo (prueba previa) y con T alto (corridas 34 y 38)
alto_y = R['puntos']['actuales']['Y']
nF, nC = 32, 4
yF = float(np.mean(y)); yC = float(np.mean(PREVIA + alto_y))                  # yF = b0 (diseño ortogonal)
SSc = nF * nC * (yF - yC) ** 2 / (nF + nC)                                      # ec. 6-28, 1 gl
SSe = sum((p[0] - p[1]) ** 2 / 2 for p in (PREVIA, alto_y)); gle = nC - 2       # error puro con las repeticiones dentro de cada nivel de T (§10-8, ecs. 10-58 y 10-59; el centro tiene solo dos niveles de T), 2 gl
MSe = SSe / gle; F0 = SSc / MSe
R['curvatura'] = {'yF': yF, 'b0': float(b[0]), 'yC': yC, 'diferencia': yC - yF, 'nF': nF, 'nC': nC, 'SS_curvatura': SSc, 'gl_curvatura': 1,
                  'SS_error_puro_T_bajo': (PREVIA[0] - PREVIA[1]) ** 2 / 2, 'SS_error_puro_T_alto': (alto_y[0] - alto_y[1]) ** 2 / 2,
                  'SS_error_puro': SSe, 'gl_error_puro': gle, 'MS_error_puro': MSe, 'F0': F0, 'gl_F': [1, gle],
                  'P': float(stats.f.sf(F0, 1, gle)), 'F_crit_05': float(stats.f.ppf(.95, 1, gle))}

# brecha almidón bajo - alto en las condiciones actuales: prueba t de dos muestras con varianza combinada (§2-4.1) e IC de la diferencia (§2-4.3)
n1 = n2 = 2; m1, m2 = float(np.mean(PREVIA)), float(np.mean(alto_y))
s1, s2 = float(np.var(PREVIA, ddof=1)), float(np.var(alto_y, ddof=1))
Sp2 = ((n1 - 1) * s1 + (n2 - 1) * s2) / (n1 + n2 - 2); Sp = math.sqrt(Sp2)
dif = m1 - m2; ee = Sp * math.sqrt(1 / n1 + 1 / n2); t0 = dif / ee; glt = n1 + n2 - 2
tc = float(stats.t.ppf(.975, glt)); P = float(2 * stats.t.sf(abs(t0), glt))
tt = stats.ttest_ind(PREVIA, alto_y, equal_var=True)                            # contraste con scipy
assert abs(tt.statistic - t0) < 1e-9 and abs(tt.pvalue - P) < 1e-9
R['brecha'] = {'media_T_bajo': m1, 'media_T_alto': m2, 'observada': dif, 'predicha_M1': -2 * float(b[4]), 'Sp': Sp, 'EE': ee, 't0': t0, 'gl': glt,
               'P': P, 't_crit': tc, 'IC95': [dif - tc * ee, dif + tc * ee], 'scipy_t': float(tt.statistic), 'scipy_P': float(tt.pvalue)}

# camino sobre A con D = 90, E = 200, T alto
a3 = [r[7] for r in dis if r[1] == 3 and r[4] == 90 and r[5] == 200 and r[6] == 'Alto']
R['camino_A'] = {'A3': {'EXP': [r[0] for r in dis if r[1] == 3 and r[4] == 90 and r[5] == 200 and r[6] == 'Alto'], 'Y': a3, 'media': float(np.mean(a3)), 'pred': pred(3, 90, 200, 'Alto')[0]},
                 'A4': R['puntos']['A4']['media'], 'A5': R['puntos']['A5']['media'],
                 'subida_4_a_5': R['puntos']['A5']['media'] - R['puntos']['A4']['media'], 'subida_4_a_5_M1': R['puntos']['A5']['pred'] - R['puntos']['A4']['pred'],
                 'maximo_A4_A5': max(k['Y'] for k in R['corridas'] if k['A'] in (4, 5))}
json.dump(R, open(OUT, 'w'), indent=1, ensure_ascii=False)
print(json.dumps(R, indent=1, ensure_ascii=False))
