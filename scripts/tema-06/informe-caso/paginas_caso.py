#!/usr/bin/env python3
"""Busca en el PDF la página de cada título, tabla y figura y escribe paginas.json (para el contenido y las listas).
Uso: paginas_caso.py informe.pdf informe.docx.claves.json paginas.json"""
import json
import re
import sys

import pymupdf


def norm(t):
    return re.sub(r"\s+", " ", t).strip()


def main(pdf, claves, salida):
    doc = pymupdf.open(pdf)
    textos = [norm(p.get_text()) for p in doc]
    K = json.load(open(claves, encoding="utf-8"))
    # La primera página del cuerpo es la primera, después de la portada, sin puntos guía (contenido y listas los llevan)
    inicio = next(i for i in range(1, len(textos)) if "......" not in textos[i] and "RESUMEN" in textos[i][:40])
    pag, ptr = {}, inicio
    for h in K["heads"]:
        t = norm(h["texto"])
        for i in range(ptr, len(textos)):
            if t in textos[i]:
                pag[f"h:{h['marcador']}"] = i + 1
                ptr = i
                break
        else:
            print("NO ENCONTRADO:", t)
    for clave, prefijo in (("tablas", "t"), ("figuras", "f")):
        ptr = inicio
        for x in K[clave]:
            t = norm(x["texto"])[:60]
            for i in range(ptr, len(textos)):
                if t in textos[i]:
                    pag[f"{prefijo}:{x['key']}"] = i + 1
                    ptr = i
                    break
            else:
                print("NO ENCONTRADO:", t)
    json.dump(pag, open(salida, "w", encoding="utf-8"), indent=1)
    print("páginas:", len(doc), "| entradas:", len(pag), "| inicio del cuerpo: p.", inicio + 1)


if __name__ == "__main__":
    main(*sys.argv[1:4])
