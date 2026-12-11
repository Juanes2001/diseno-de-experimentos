"""Análisis del diseño combinado 2^(6-1)_VI (T = ABCDE) del taller «Fábrica de Concentrado».
Lee las 32 corridas de hoja-captura-corridas.xlsx y escribe resultados_analisis.json (cifras sin redondear).
Uso: python analisis_robusto.py <hoja-captura-corridas.xlsx> <salida.json>

Qué respalda el informe (informe-taller.docx) y qué es histórico:
  - Respaldan el informe: descriptivos (sección 1), los 31 efectos y el método de Lenth (sección 2), el ajuste del modelo
    completo, de M1 y su ANOVA (sección 3), la regla de reducción «efectos que superan el ME de Lenth + jerarquía»,
    los residuos por corrida, los efectos de dispersión F* (sección 4), las interacciones control × ruido (sección 5),
    los modelos de media y de varianza con las recetas y los vértices de la Tabla 13 (sección 6) y la prueba previa (sección 7).
  - Históricas (el informe ya no las usa; se conservan sin cambios): el modelo exploratorio M2, la prueba de Anderson-Darling,
    Breusch-Pagan y la de Brown-Forsythe, la autocorrelación de lag 1, las rachas y Spearman, los atípicos con Bonferroni,
    la columna z de los F*, el barrido de la región y la pérdida cuadrática. Los supuestos del informe (Shapiro-Wilk, Levene,
    Bartlett, Durbin-Watson) están en supuestos_taller.py y la confirmación en confirmacion.py.
"""
import sys, json, itertools, math
import numpy as np, openpyxl
from scipy import stats

XLSX, OUT = sys.argv[1], sys.argv[2]
ws = openpyxl.load_workbook(XLSX)['Corridas']
D = np.array([[ws.cell(i, j).value for j in range(1, 10)] for i in range(2, 34)], float)
orden, estandar, X6, y = D[:, 0], D[:, 1], D[:, 2:8], D[:, 8]
N = 32; NOM = 'ABCDET'
assert (np.prod(X6, axis=1) == 1).all(), 'I = ABCDET no se cumple'
REAL = {'A': (2.0, 1.0), 'B': (50, 10), 'C': (80, 10), 'D': (85, 5), 'E': (250, 50)}  # centro, semirrango
OBJ, TOL = 460.0, 20.0
R = {}

def col(lab): return np.prod(X6[:, [NOM.index(c) for c in lab]], axis=1)
def comp(lab): return ''.join(c for c in NOM if c not in lab)   # alias por I = ABCDET

# ---------- 1. Descriptivos
R['descriptivos'] = {'n': N, 'media': y.mean(), 'desv': y.std(ddof=1), 'min': y.min(), 'max': y.max(),
    'T_bajo': {'n': int((X6[:, 5] < 0).sum()), 'media': y[X6[:, 5] < 0].mean(), 'desv': y[X6[:, 5] < 0].std(ddof=1), 'min': y[X6[:, 5] < 0].min(), 'max': y[X6[:, 5] < 0].max()},
    'T_alto': {'n': int((X6[:, 5] > 0).sum()), 'media': y[X6[:, 5] > 0].mean(), 'desv': y[X6[:, 5] > 0].std(ddof=1), 'min': y[X6[:, 5] > 0].min(), 'max': y[X6[:, 5] > 0].max()}}
SST = ((y - y.mean())**2).sum(); R['SST'] = SST

# ---------- 2. Los 31 efectos (cada uno con su alias)
labs = [''.join(s) for r in (1, 2, 3) for s in itertools.combinations(NOM, r)]
vistos, efectos = set(), []
for l in labs:
    if l in vistos or comp(l) in vistos: continue
    vistos.add(l); c = col(l)
    efectos.append({'termino': l, 'alias': comp(l), 'efecto': (c @ y) / 16, 'coef': (c @ y) / 32, 'SS': (c @ y)**2 / 32})
assert len(efectos) == 31
for e in efectos: e['contrib_pct'] = 100 * e['SS'] / SST
efectos.sort(key=lambda e: -abs(e['efecto']))
a = np.array([abs(e['efecto']) for e in efectos])
s0 = 1.5 * np.median(a); pse = 1.5 * np.median(a[a < 2.5 * s0]); gl = 31 / 3
R['lenth'] = {'s0': s0, 'PSE': pse, 'gl': gl, 'ME': stats.t.ppf(.975, gl) * pse, 'SME': stats.t.ppf(1 - (1 - .95**(1 / 31)) / 2, gl) * pse}
asc = sorted(efectos, key=lambda e: abs(e['efecto']))
for i, e in enumerate(asc): e['cuantil_seminormal'] = stats.norm.ppf(0.5 + 0.5 * (i + 0.5) / 31)
R['efectos'] = efectos

# ---------- 3. Ajuste de modelos
def ajusta(terms):
    X = np.column_stack([np.ones(N)] + [col(t) for t in terms]); p = X.shape[1]
    XtXi = np.linalg.inv(X.T @ X); b = XtXi @ X.T @ y; fit = X @ b; res = y - fit
    sse = res @ res; gle = N - p; mse = sse / gle; h = np.einsum('ij,jk,ik->i', X, XtXi, X)
    press = ((res / (1 - h))**2).sum(); ssr = SST - sse
    filas = []
    for t, bi in zip(terms, b[1:]):
        ss = N * bi * bi; F = ss / mse; se = math.sqrt(mse / N); tc = stats.t.ppf(.975, gle)
        filas.append({'SV': t, 'SS': ss, 'DF': 1, 'MS': ss, 'F0': F, 'P': stats.f.sf(F, 1, gle), 'coef': bi, 'efecto': 2 * bi,
                      'EE_coef': se, 't': bi / se, 'IC95_inf': bi - tc * se, 'IC95_sup': bi + tc * se})
    Fm = (ssr / (p - 1)) / mse
    return {'terminos': terms, 'b0': b[0], 'EE_b0': math.sqrt(mse / N), 'anova': filas,
            'modelo': {'SS': ssr, 'DF': p - 1, 'MS': ssr / (p - 1), 'F0': Fm, 'P': stats.f.sf(Fm, p - 1, gle)},
            'error': {'SS': sse, 'DF': gle, 'MS': mse}, 'total': {'SS': SST, 'DF': N - 1},
            'S': math.sqrt(mse), 'R2': 1 - sse / SST, 'R2_aj': 1 - mse / (SST / (N - 1)), 'PRESS': press, 'R2_pred': 1 - press / SST,
            '_res': res, '_fit': fit, '_h': h, '_X': X, '_XtXi': XtXi}

PRIN = list(NOM); CXN = ['AT', 'BT', 'CT', 'DT', 'ET']; CXC = [a + b for a, b in itertools.combinations('ABCDE', 2)]
completo = ajusta(PRIN + CXC + CXN)
# Regla de reducción (la del informe): se conservan los efectos que superan el margen de error (ME) de Lenth y los
# principales que exija la jerarquía. El efecto de cada término del modelo completo es el de la sección 2 (diseño ortogonal).
sig = [f['SV'] for f in completo['anova'] if abs(f['efecto']) > R['lenth']['ME']]
jer = sorted({c for t in sig if len(t) == 2 for c in t} | {t for t in sig if len(t) == 1}, key=NOM.index)
M1_terms = jer + [t for t in sig if len(t) == 2]
M1 = ajusta(M1_terms)
M2 = ajusta(M1_terms + ['ET'])          # exploratorio: añade la interacción control x ruido de menor P
def falta(red):                          # prueba conjunta de los términos eliminados frente al error del modelo completo
    ss = red['error']['SS'] - completo['error']['SS']; df = red['error']['DF'] - completo['error']['DF']
    F = (ss / df) / completo['error']['MS']; return {'SS': ss, 'DF': df, 'MS': ss / df, 'F0': F, 'P': stats.f.sf(F, df, completo['error']['DF'])}
M1['terminos_eliminados'] = falta(M1); M2['terminos_eliminados'] = falta(M2)
R['regla_reduccion'] = 'Se conservan los efectos que superan el ME de Lenth y los principales que exige la jerarquía.'

def natural(m):                          # coeficientes en unidades reales (T sigue codificado -1/+1)
    c = {'const': m['b0']}
    for f in m['anova']:
        t, b = f['SV'], f['coef']; fs = [x for x in t if x != 'T']; tt = 'T' in t
        # producto de (X - c)/h para cada factor de control
        poli = {(): b}
        for x in fs:
            c0, h = REAL[x]; nuevo = {}
            for k, v in poli.items():
                nuevo[k + (x,)] = nuevo.get(k + (x,), 0) + v / h
                nuevo[k] = nuevo.get(k, 0) - v * c0 / h
            poli = nuevo
        for k, v in poli.items():
            nombre = '*'.join(k + (('T',) if tt else ())) or 'const'
            c[nombre] = c.get(nombre, 0) + v
    return c
for m in (M1, M2): m['ecuacion_unidades_reales'] = natural(m)

# ---------- 4. Supuestos (para un modelo)
def ad_normal(x):
    x = np.sort((x - x.mean()) / x.std(ddof=1)); n = len(x); i = np.arange(1, n + 1)
    A2 = -n - ((2 * i - 1) * (stats.norm.logcdf(x) + stats.norm.logsf(x[::-1]))).sum() / n
    z = A2 * (1 + 0.75 / n + 2.25 / n**2)
    if z >= 0.6: p = math.exp(1.2937 - 5.709 * z + 0.0186 * z * z)
    elif z >= 0.34: p = math.exp(0.9177 - 4.279 * z - 1.38 * z * z)
    elif z >= 0.2: p = 1 - math.exp(-8.318 + 42.796 * z - 59.938 * z * z)
    else: p = 1 - math.exp(-13.436 + 101.14 * z - 223.73 * z * z)
    return A2, p
def supuestos(m):
    res, fit, h, X = m['_res'], m['_fit'], m['_h'], m['_X']; mse = m['error']['MS']; p = X.shape[1]
    S = {}
    sw = stats.shapiro(res); A2, pA = ad_normal(res)
    S['normalidad'] = {'shapiro_W': sw.statistic, 'shapiro_P': sw.pvalue, 'anderson_A2': A2, 'anderson_P': pA}
    # varianza constante
    bf = {}
    for k, f in enumerate(NOM):
        t = stats.levene(res[X6[:, k] < 0], res[X6[:, k] > 0], center='median')
        bf[f] = {'W': t.statistic, 'P': t.pvalue, 's_menos': res[X6[:, k] < 0].std(ddof=1), 's_mas': res[X6[:, k] > 0].std(ddof=1)}
    med = np.median(fit); t = stats.levene(res[fit <= med], res[fit > med], center='median')
    bf['ajustados (mitad baja vs. alta)'] = {'W': t.statistic, 'P': t.pvalue, 's_menos': res[fit <= med].std(ddof=1), 's_mas': res[fit > med].std(ddof=1)}
    u = res**2; bu = np.linalg.lstsq(X, u, rcond=None)[0]; r2u = 1 - ((u - X @ bu)**2).sum() / ((u - u.mean())**2).sum()
    S['varianza_constante'] = {'brown_forsythe': bf, 'breusch_pagan': {'LM': N * r2u, 'DF': p - 1, 'P': stats.chi2.sf(N * r2u, p - 1)}}
    # independencia (residuos en orden de corrida)
    o = np.argsort(orden); e = res[o]; dw = (np.diff(e)**2).sum() / (e**2).sum(); r1 = (e[1:] @ e[:-1]) / (e @ e)
    sg = e > 0; n1, n2 = sg.sum(), (~sg).sum(); rachas = 1 + (sg[1:] != sg[:-1]).sum()
    mu = 2 * n1 * n2 / (n1 + n2) + 1; var = 2 * n1 * n2 * (2 * n1 * n2 - n1 - n2) / ((n1 + n2)**2 * (n1 + n2 - 1)); z = (rachas - mu) / math.sqrt(var)
    rho = stats.spearmanr(orden, res)
    S['independencia'] = {'durbin_watson': dw, 'autocorr_lag1': r1, 'autocorr_lag1_z': r1 * math.sqrt(N), 'autocorr_lag1_P': 2 * stats.norm.sf(abs(r1) * math.sqrt(N)), 'rachas': int(rachas), 'rachas_esperadas': mu, 'rachas_z': z, 'rachas_P': 2 * stats.norm.sf(abs(z)),
                          'spearman_orden_rho': rho.statistic, 'spearman_orden_P': rho.pvalue}
    # atípicos e influencia
    ri = res / np.sqrt(mse * (1 - h)); ti = ri * np.sqrt((N - p - 1) / (N - p - ri**2)); cook = ri**2 * h / ((1 - h) * p)
    k = int(np.argmax(abs(ti)))
    S['atipicos'] = {'max_abs_res_estudentizado_externo': abs(ti[k]), 'orden_corrida': int(orden[k]), 'P_bonferroni': min(1, N * 2 * stats.t.sf(abs(ti[k]), N - p - 1)),
                     'apalancamiento': float(h[0]), 'cook_max': cook.max()}
    # efectos de dispersión (Montgomery cap. 6): F* = ln(s2+/s2-) sobre los residuos, para principales e interacciones dobles
    Fs = []
    for l in PRIN + CXC + CXN:
        c = col(l); Fs.append({'termino': l, 'F_estrella': math.log(res[c > 0].var(ddof=1) / res[c < 0].var(ddof=1)), 's_mas': res[c > 0].std(ddof=1), 's_menos': res[c < 0].std(ddof=1)})
    v = np.array([f['F_estrella'] for f in Fs]); 
    for f in Fs: f['z'] = (f['F_estrella'] - v.mean()) / v.std(ddof=1)
    Fs.sort(key=lambda f: -abs(f['F_estrella']))
    S['dispersion'] = {'tabla': Fs, 'media': v.mean(), 'desv': v.std(ddof=1), 'shapiro_P_de_F_estrella': stats.shapiro(v).pvalue}
    S['por_corrida'] = [{'orden_corrida': int(orden[i]), 'orden_estandar': int(estandar[i]), 'y': y[i], 'ajustado': fit[i], 'residuo': res[i], 'res_estandarizado': ri[i], 'res_estudentizado': ti[i]} for i in np.argsort(orden)]
    return S
M1['supuestos'] = supuestos(M1); M2['supuestos'] = supuestos(M2); completo['supuestos_normalidad'] = supuestos(completo)['normalidad']

# ---------- 5. Interacciones control x ruido (del modelo completo) y pendiente del ruido
tc = stats.t.ppf(.975, completo['error']['DF'])
dl = {f['SV']: f for f in completo['anova']}
gam = dl['T']
R['control_x_ruido'] = {'gamma_T': {k: gam[k] for k in ('coef', 'EE_coef', 'IC95_inf', 'IC95_sup', 'P')},
    'deltas': [{'termino': t, **{k: dl[t][k] for k in ('coef', 'EE_coef', 'IC95_inf', 'IC95_sup', 'F0', 'P')}} for t in CXN],
    'F_conjunta_5_CxN': (lambda ss: {'SS': ss, 'DF': 5, 'F0': ss / 5 / completo['error']['MS'], 'P': stats.f.sf(ss / 5 / completo['error']['MS'], 5, completo['error']['DF'])})(sum(dl[t]['SS'] for t in CXN))}
sum_opt = sum(max(abs(dl[t]['IC95_inf']), abs(dl[t]['IC95_sup'])) for t in CXN)
R['control_x_ruido']['caso_mas_optimista'] = {'suma_de_|delta|_en_el_limite_del_IC95': sum_opt, 'pendiente_minima_|gamma|-suma': abs(gam['coef']) - sum_opt,
    'brecha_minima_entre_niveles_de_T': 2 * (abs(gam['coef']) - sum_opt), 'ancho_tolerancia': 2 * TOL}
ee = math.sqrt(completo['error']['MS'] / N)
R['potencia'] = {'EE_coef_modelo_completo': ee, 'coef_detectable_alfa05_pot80': (stats.t.ppf(.975, 10) + stats.t.ppf(.80, 10)) * ee}

# ---------- 6. Modelos de media y de varianza, y recetas
def cod(real): return {f: (real[f] - REAL[f][0]) / REAL[f][1] for f in REAL}
def pred(m, x, t):                      # x: dict codificado de controles; t: -1/+1
    v = dict(x); v['T'] = t; x0 = np.array([1.0] + [np.prod([v[c] for c in term]) for term in m['terminos']])
    b = np.array([m['b0']] + [f['coef'] for f in m['anova']]); yh = x0 @ b
    lev = x0 @ m['_XtXi'] @ x0; mse = m['error']['MS']; tcr = stats.t.ppf(.975, m['error']['DF'])
    return {'pred': yh, 'EE_media': math.sqrt(mse * lev), 'IC95': [yh - tcr * math.sqrt(mse * lev), yh + tcr * math.sqrt(mse * lev)],
            'IP95': [yh - tcr * math.sqrt(mse * (1 + lev)), yh + tcr * math.sqrt(mse * (1 + lev))]}
def dentro(mu, sd): return stats.norm.cdf((OBJ + TOL - mu) / sd) - stats.norm.cdf((OBJ - TOL - mu) / sd)
def receta(m, nombre, real):
    x = cod(real); s = math.sqrt(m['error']['MS']); pb, pa = pred(m, x, -1), pred(m, x, +1)
    med = (pb['pred'] + pa['pred']) / 2; pend = (pa['pred'] - pb['pred']) / 2
    out = {'nombre': nombre, 'real': real, 'codificado': x, 'T_bajo': pb, 'T_alto': pa, 'media_Ez(sigz2=1)': med, 'pendiente_de_T': pend,
           'brecha_T_bajo_menos_T_alto': pb['pred'] - pa['pred'], 'var_transmitida(sigz2=1)': pend**2, 'var_total(sigz2=1)': pend**2 + s * s, 'desv_total(sigz2=1)': math.sqrt(pend**2 + s * s),
           'fraccion_440_480': {'solo_T_bajo': dentro(pb['pred'], s), 'solo_T_alto': dentro(pa['pred'], s), 'mezcla_50_50': 0.5 * dentro(pb['pred'], s) + 0.5 * dentro(pa['pred'], s)},
           'perdida_cuadratica_E[(y-460)^2]': {'solo_T_bajo': s * s + (pb['pred'] - OBJ)**2, 'solo_T_alto': s * s + (pa['pred'] - OBJ)**2, 'mezcla_50_50': pend**2 + s * s + (med - OBJ)**2}}
    return out
RECETAS = [('Condiciones actuales', {'A': 2.0, 'B': 60, 'C': 80, 'D': 85, 'E': 250}),
           ('R1: centrada con almidón bajo', {'A': 1.8, 'B': 60, 'C': 80, 'D': 85, 'E': 250}),
           ('R2: mínima pendiente y máxima media en la región', {'A': 3.0, 'B': 60, 'C': 80, 'D': 90, 'E': 200}),
           ('R3: mínima pendiente, centrada con almidón bajo', {'A': 1.4, 'B': 60, 'C': 80, 'D': 90, 'E': 200})]
for m in (M1, M2): m['recetas'] = [receta(m, n, r) for n, r in RECETAS]

def extremos(m):                         # barrido de la región [-1,1]^5 en una malla (A, D, E; B y C no entran si no están en el modelo)
    g = np.linspace(-1, 1, 21); mejor = None; lista = []
    for A, Dd, E in itertools.product(g, g, g):
        x = {'A': A, 'B': 1.0, 'C': 0.0, 'D': Dd, 'E': E}
        pb = pred(m, x, -1)['pred']; pa = pred(m, x, +1)['pred']; lista.append(((pb + pa) / 2, abs(pa - pb), A, Dd, E))
    L = np.array(lista)
    i, j, k = L[:, 0].argmax(), L[:, 1].argmin(), L[:, 1].argmax()
    f = lambda r: {'media_Ez': r[0], 'brecha': r[1], 'A': r[2], 'D': r[3], 'E': r[4]}
    return {'media_maxima': f(L[i]), 'media_minima': f(L[L[:, 0].argmin()]), 'brecha_minima': f(L[j]), 'brecha_maxima': f(L[k])}
M1['region'] = extremos(M1); M2['region'] = extremos(M2)
def vertices(m):                         # tabla al estilo Taguchi, pero predicha con el modelo: 8 combinaciones de A, D, E
    out = []
    for A, Dd, E in itertools.product((-1, 1), repeat=3):
        r = receta(m, '', {'A': 2.0 + A, 'B': 60, 'C': 80, 'D': 85 + 5 * Dd, 'E': 250 + 50 * E})
        out.append({'A': A, 'D': Dd, 'E': E, 'y_T_bajo': r['T_bajo']['pred'], 'y_T_alto': r['T_alto']['pred'], 'media': r['media_Ez(sigz2=1)'],
                    'brecha': r['brecha_T_bajo_menos_T_alto'], 'desv_total': r['desv_total(sigz2=1)'], 'perdida_mezcla': r['perdida_cuadratica_E[(y-460)^2]']['mezcla_50_50']})
    return out
M1['vertices_ADE'] = vertices(M1); M2['vertices_ADE'] = vertices(M2)

# ---------- 7. Contraste con la prueba previa y con el histórico
prev = [459.22, 472.35]
for m in (M1, M2):
    p0 = pred(m, cod({'A': 2.0, 'B': 60, 'C': 80, 'D': 85, 'E': 250}), -1)
    dif = np.mean(prev) - p0['pred']; se = math.sqrt(m['error']['MS'] * (0.5 + p0['EE_media']**2 / m['error']['MS']))
    m['prueba_previa'] = {'observados': prev, 'media_observada': float(np.mean(prev)), 'prediccion': p0, 'diferencia': dif, 'EE_diferencia': se,
                          't': dif / se, 'P': 2 * stats.t.sf(abs(dif / se), m['error']['DF'])}
    act = m['recetas'][0]
    m['historico'] = {'media_caso': 470.13, 'desv_caso': 68.82, 'media_modelo(sigz2=1)': act['media_Ez(sigz2=1)'], 'desv_modelo(sigz2=1)': act['desv_total(sigz2=1)'],
                      'media_modelo_T_bajo': act['T_bajo']['pred'], 'media_modelo_T_alto': act['T_alto']['pred']}

# ---------- salida
def limpia(o):
    if isinstance(o, dict): return {k: limpia(v) for k, v in o.items() if not k.startswith('_')}
    if isinstance(o, (list, tuple)): return [limpia(v) for v in o]
    if isinstance(o, (np.floating, np.integer)): return o.item()
    if isinstance(o, np.ndarray): return o.tolist()
    return o
R['datos'] = [{'orden_corrida': int(orden[i]), 'orden_estandar': int(estandar[i]), **{f: int(X6[i, k]) for k, f in enumerate(NOM)}, 'y': y[i]} for i in np.argsort(orden)]
R['modelo_completo'] = completo; R['M1'] = M1; R['M2'] = M2
json.dump(limpia(R), open(OUT, 'w'), ensure_ascii=False, indent=1)
print('M1 terminos', M1['terminos'], '| M2', M2['terminos'])
