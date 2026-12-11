#!/usr/bin/env python3
"""Genera el informe del caso (tema 6) en formato Word (.docx, Normas ICONTEC).

Uso: generar_informe_caso.py recalculo.json carpeta_figuras salida.docx [paginas.json]
Escribe además salida.docx.claves.json con los títulos, tablas y figuras (para calcular las páginas)."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import docbase
from docbase import Doc, estilos_xml
import ooxml as X
import contenido_1 as c1
import contenido_2 as c2
import contenido_3 as c3

docbase.TABLAS[:] = ["t1", "t2", "t3", "t4", "t5", "t6", "t7", "t8", "t9", "t10", "t11", "t12", "t13", "t14"]
docbase.FIGURAS[:] = ["f1", "f2", "f3"]

TITULO = "Análisis crítico de un diseño factorial fraccionado 2^(6−2) aplicado a la exactitud y repetibilidad de un robot industrial"
AUTORES = "Juan Esteban Rodríguez Ochoa; Sebastián Zapata Henao"


def main(ruta_json, carpeta_fig, salida, ruta_pag=None):
    J = json.load(open(ruta_json, encoding="utf-8"))
    pag = json.load(open(ruta_pag, encoding="utf-8")) if ruta_pag and os.path.exists(ruta_pag) else {}
    figs = {"f1": f"{carpeta_fig}/fig1_pareto_exactitud.png", "f2": f"{carpeta_fig}/fig2_pareto_repetibilidad.png", "f3": f"{carpeta_fig}/fig3_r2.png"}
    d = Doc(pag)
    c1.portada(d)
    c1.preliminares(d)
    c1.resumen(d, J)
    c1.introduccion(d, J)
    c1.cap1(d, J)
    c1.cap2(d, J)
    c1.cap3(d, J)
    c2.cap4(d, J, figs)
    c3.cap5(d, J)
    c3.cap6(d, J)
    c3.cap7(d, J)
    c3.cap8(d, J)
    c3.referencias(d, J)
    c3.anexos(d, J)
    assert len(d.tab_reg) == len(docbase.TABLAS) and len(d.fig_reg) == len(docbase.FIGURAS)
    d.ensamblar(salida, estilos_xml(), TITULO, AUTORES)
    claves = {
        "heads": [{"nivel": n, "texto": X.plain(t), "marcador": m} for n, t, m in d.heads],
        "tablas": [{"key": k, "texto": f"Tabla {i}. {X.plain(t)}"} for i, (k, t, m) in enumerate(d.tab_reg, 1)],
        "figuras": [{"key": k, "texto": f"Figura {i}. {X.plain(t)}"} for i, (k, t, m) in enumerate(d.fig_reg, 1)],
    }
    json.dump(claves, open(salida + ".claves.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("escrito", salida, "| tablas", len(d.tab_reg), "| figuras", len(d.fig_reg), "| títulos", len(d.heads))


if __name__ == "__main__":
    main(*sys.argv[1:5])
