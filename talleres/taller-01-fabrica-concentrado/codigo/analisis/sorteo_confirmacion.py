"""Sorteo del orden de las seis corridas de confirmación (EXP 33-38) del taller «Fábrica de Concentrado».
Tratamientos, dos corridas cada uno: centro (condiciones actuales, A = 2 %), A = 4 % y A = 5 % (todos con almidón alto).
El orden se obtiene con numpy.random.default_rng(20261206).permutation(6) y se comprueba contra Resultados.xlsx.
Uso: python sorteo_confirmacion.py [Resultados.xlsx]
"""
import sys
import numpy as np
import openpyxl

SEMILLA = 20261206
XLSX = sys.argv[1] if len(sys.argv) > 1 else '../../Resultados.xlsx'
LISTA = ['centro', 'centro', 'A=4', 'A=4', 'A=5', 'A=5']
A_DE = {'centro': 2, 'A=4': 4, 'A=5': 5}

perm = np.random.default_rng(SEMILLA).permutation(6)
orden = [LISTA[i] for i in perm]
print('permutación:', perm.tolist())
for exp, trat in zip(range(33, 39), orden):
    print(f'EXP {exp}: {trat}')

ws = openpyxl.load_workbook(XLSX, data_only=True).active
ejecutado = [r[1] for r in ws.iter_rows(min_row=2, values_only=True) if r[0] is not None and 33 <= r[0] <= 38]
sorteado = [A_DE[t] for t in orden]
assert ejecutado == [5, 2, 5, 4, 4, 2], ejecutado
assert sorteado == ejecutado, (sorteado, ejecutado)
print('A sorteada =', sorteado, '= A de EXP 33-38 en Resultados.xlsx: coincide')
