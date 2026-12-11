#!/usr/bin/env python3
"""Verificaciones del informe del caso:
 1. Las Tablas 4 y 5 del documento coinciden celda por celda con el texto del PDF del artículo (páginas 7 y 8).
 2. Las cifras del texto, las tablas y el anexo coinciden con el JSON del recálculo y con las cifras del encargo.
 3. Cada tabla y cada figura se cita en el texto.
Uso: verifica_informe.py informe.docx recalculo.json articulo.pdf"""
import json
import re
import sys
import zipfile

import pymupdf

ok = True


def chequea(cond, msg):
    global ok
    print(("OK   " if cond else "FALLA"), msg)
    ok = ok and cond


def c(x, nd):
    return f"{x:.{nd}f}".replace(".", ",")


def parrafos(xml):
    out = []
    for m in re.finditer(r"<w:p>(.*?)</w:p>|<w:p [^>]*>(.*?)</w:p>", xml, re.S):
        p = m.group(1) or m.group(2) or ""
        est = re.search(r'<w:pStyle w:val="([^"]+)"', p)
        txt = "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p))
        out.append((est.group(1) if est else "Normal", txt))
    return out


def tablas(xml):
    res = []
    for t in re.findall(r"<w:tbl>.*?</w:tbl>", xml, re.S):
        filas = []
        for r in re.findall(r"<w:tr>.*?</w:tr>", t, re.S):
            filas.append(["".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", c_)) for c_ in re.findall(r"<w:tc>.*?</w:tc>", r, re.S)])
        res.append(filas)
    return res


def main(docx, rjson, pdf):
    xml = zipfile.ZipFile(docx).read("word/document.xml").decode("utf-8")
    J = json.load(open(rjson, encoding="utf-8"))
    P = parrafos(xml)
    T = tablas(xml)
    cuerpo = " ".join(t for e, t in P)
    # ---------------------------------------------------------------- 1. tablas 4 y 5 contra el PDF
    art = pymupdf.open(pdf)
    for n, pg, clave, idx in ((4, 6, "tabla4", 3), (5, 7, "tabla5", 4)):
        lineas = [l.strip() for l in art[pg].get_text().splitlines() if l.strip()]
        i0 = next(i for i, l in enumerate(lineas) if l == "Source of Variation") + 6  # salta los rótulos de columna
        esperado = []
        Tb = J["articulo"][clave]
        for (t, ss, df, ms, F, p, neg) in Tb["filas"]:
            esperado += [t, ss, str(df), ms, F, p]
        e, tt = Tb["error"], Tb["total"]
        esperado += [e[0], e[1], str(e[2]), e[3], tt[0], tt[1], str(tt[2])]
        leido = lineas[i0:i0 + len(esperado)]
        chequea(leido == esperado, f"Tabla {n} del artículo: JSON = texto del PDF (p. {pg + 1}), {len(esperado)} celdas")
        # y el documento (tabla de Word) contra el JSON, con coma decimal
        filas_doc = T[idx][1:]
        esp = []
        for (t, ss, df, ms, F, p, neg) in Tb["filas"]:
            esp.append([t, ss.replace(".", ","), str(df), ms.replace(".", ","), F.replace(".", ","), p.replace(".", ",")])
        esp.append([e[0], e[1].replace(".", ","), str(e[2]), e[3].replace(".", ","), "", ""])
        esp.append([tt[0], tt[1].replace(".", ","), str(tt[2]), "", "", ""])
        chequea(filas_doc == esp, f"Tabla {n} del documento = JSON (celda por celda, coma decimal)")
    # ---------------------------------------------------------------- 2. cifras del encargo (literales) y del JSON
    R = J["recalculo"]
    literales = [
        ("SST exactitud", "12,205"), ("SST repetibilidad", "0,48654"), ("R2 Tabla 4", "75,02"), ("R2aj Tabla 4", "58,36"), ("F0 Tabla 4", "4,504"),
        ("R2 ec6", "69,59"), ("R2aj ec6", "64,92"), ("F0 ec6", "14,878"), ("SSE ec6", "3,711"), ("SS modelo ec6", "8,494"),
        ("R2 Tabla 5", "70,19"), ("R2aj Tabla 5", "44,11"), ("F0 Tabla 5", "2,691"), ("P Tabla 5", "0,0944"),
        ("R2 ec7", "44,56"), ("R2aj ec7", "36,03"), ("F0 ec7", "5,224"), ("SSE ec7", "0,26975"), ("SS modelo ec7", "0,21679"),
        ("% error T4", "24,98"), ("% error T5", "29,81"), ("% M exactitud", "50,24"), ("% S exactitud", "19,35"),
        ("% SP=WD", "22,87"), ("% M rep", "21,69"), ("ef M", "1,2381"), ("ef S", "0,7684"), ("coef S", "0,3842"), ("coef M", "0,6191"),
        ("coef M rep", "0,0812"), ("coef SP", "0,0834"), ("razones", "4,002"), ("razón M", "3,994"), ("razón M rep", "4,001"), ("razón SP", "4,009"),
        ("F S", "6,972"), ("F M", "18,100"), ("MSE ec6", "0,28546"), ("S ec6", "0,5343"), ("MSE ec7", "0,02075"), ("S ec7", "0,1440"),
        ("F0 S ec6", "8,274"), ("F0 M ec6", "21,481"), ("P modelo ec6", "0,00044"), ("F0 M ec7", "5,086"), ("F0 SP ec7", "5,362"),
        ("Bonferroni", "0,0033"), ("lecturas", "1120"),
    ]
    for etq, lit in literales:
        chequea(lit in cuerpo, f"cifra del encargo «{etq}» = {lit} aparece en el documento")
    # contra el JSON: se recalcula el formato de cada valor y se exige que esté
    json_vals = [
        c(R["exactitud"]["modelo_tabla"]["R2"], 2), c(R["exactitud"]["modelo_ec6"]["R2_ajust"], 2), c(R["repetibilidad"]["modelo_tabla"]["R2_ajust"], 2),
        c(R["repetibilidad"]["modelo_ec7"]["R2"], 2), c(R["repetibilidad"]["modelo_tabla"]["F0"], 3), c(R["repetibilidad"]["modelo_tabla"]["P"], 4),
        c(R["pct_error_agrupado"]["exactitud"], 2), c(R["pct_error_agrupado"]["repetibilidad"], 2),
    ]
    chequea(all(v in cuerpo for v in json_vals), "cifras tomadas del JSON presentes en el documento: " + ", ".join(json_vals))
    # términos del anexo (A): cada fila del recálculo está en las tablas 12 y 13
    for tb, idx, nd in (("exactitud", 11, 3), ("repetibilidad", 12, 5)):
        filas = T[idx][1:]
        for r in R[tb]["terminos"]:
            esperada = [c(r["SS"], nd), c(r["F0"], 3), c(r["P"], 4), c(r["efecto_abs"], 4), c(r["coef_implicado"], 4), c(r["pct_sst"], 2)]
            fila = next((f for f in filas if f[0].startswith(r["termino"].replace("SC=PW=MD", "SD=PW=MI"))), None)
            chequea(fila is not None and fila[1:] == esperada, f"anexo A, {tb}, {r['termino']}: {esperada}")
    # sumas
    chequea(abs(R["exactitud"]["modelo_tabla"]["suma_terminos_mas_error"] - 12.205) < 1e-9 and abs(R["repetibilidad"]["modelo_tabla"]["suma_terminos_mas_error"] - 0.48654) < 1e-9,
            "términos + error = SST en las dos tablas")
    # ---------------------------------------------------------------- 3. tablas y figuras citadas
    cita = [t for e, t in P if e not in ("Caption", "TableofFigures", "Fuente")]
    texto_citas = " ".join(cita)
    for n in range(1, 15):
        chequea(re.search(rf"\bTabla {n}\b", texto_citas) is not None, f"Tabla {n} citada en el texto")
    for n in range(1, 4):
        chequea(re.search(rf"\bFigura {n}\b", texto_citas) is not None, f"Figura {n} citada en el texto")
    print("\nRESULTADO:", "TODO OK" if ok else "HAY FALLAS")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main(*sys.argv[1:4])
