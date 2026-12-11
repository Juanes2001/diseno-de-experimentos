"""Lee en qué página del PDF cae cada título, figura y tabla del informe, y estampa los números de página.

Uso: paginas_informe.py <pdf> <claves.json> <paginas.json> [pdf_final]
Si se da pdf_final, además escribe una copia del PDF con el número de página al pie (desde la página 2).
"""
import json
import sys

import pymupdf


def main(pdf, claves, salida, final=None):
    k = json.load(open(claves))
    doc = pymupdf.open(pdf)
    textos = [p.get_text().replace("\n", " ").upper() for p in doc]
    pag = {}

    def buscar(frase, desde=0):
        frase = frase.upper()
        for i in range(desde, len(textos)):
            if frase in textos[i]:
                return i + 1
        return None

    # los títulos aparecen también en el contenido (primeras páginas): se busca después de la página del contenido
    inicio = next((i for i, t in enumerate(textos) if "LISTA DE TABLAS" in t), 3) + 1
    for s in k["secs"]:
        p = buscar(s, inicio)
        pag["sec:" + s] = p if p else ""
    for i in range(1, k["nfig"] + 1):
        p = buscar(f"Figura {i}. ", inicio)
        pag[f"fig:{i}"] = p if p else ""
    for i in range(1, k["ntab"] + 1):
        p = buscar(f"Tabla {i}. ", inicio)
        pag[f"tab:{i}"] = p if p else ""
    json.dump(pag, open(salida, "w"), ensure_ascii=False, indent=1)
    print("páginas:", len(doc), "títulos sin página:", [s for s in k["secs"] if not pag["sec:" + s]])
    if final:
        for i, page in enumerate(doc):
            if i == 0:
                continue
            r = page.rect
            page.insert_text((r.width / 2 - 6, r.height - 28), str(i + 1), fontsize=9, fontname="helv", color=(0, 0, 0))
        doc.save(final, garbage=3, deflate=True)
        print("pdf final:", final)


if __name__ == "__main__":
    main(*sys.argv[1:])
