"""Lee resultado_seleccion.txt (salida de matriz_seleccion.py) y devuelve sus cifras tal cual, sin recalcular."""
import re
from pathlib import Path

TXT = Path(__file__).with_name("resultado_seleccion.txt")


def _bloque(t, titulo):
    i = t.index(titulo)
    j = t.find("\n## ", i + 3)
    return t[i:j if j > 0 else None].split("\n")[1:]


def leer():
    t = TXT.read_text(encoding="utf-8")
    r = {}
    # matriz
    filas = []
    for l in _bloque(t, "## Matriz"):
        if l.startswith("D") and l[1].isdigit() and "|" in l:
            p = [x.strip() for x in l.split(" | ")]
            if len(p) == 11:
                filas.append({"id": p[0][:2], "nombre": p[0], "puntajes": p[1:10], "total": p[10]})
    r["matriz"] = filas
    # escenarios
    esc = []
    for l in _bloque(t, "## Sensibilidad"):
        if ": " in l:
            n, resto = l.split(": ", 1)
            esc.append((n, [tuple(x.strip().split(" ")) for x in resto.split(", ")]))
    r["escenarios"] = esc
    # Monte Carlo
    mc = {}
    for l in _bloque(t, "## Monte Carlo"):
        m = re.match(r"(D\d) gana ([\d.]+) % \| entre los 2 primeros ([\d.]+) %", l)
        if m:
            mc[m[1]] = (m[2], m[3])
        if l.startswith("Restringido"):
            r["mc_restringido"] = re.findall(r"(D\d) ([\d.]+) %", l)
    r["mc"] = mc
    m = re.search(r"Peso de C6 .*?: (\d+) \(gana (D\d)", t)
    r["umbral"] = (m[1], m[2])
    r["margen"] = re.search(r"Margen D1-D2 con pesos base: ([\d.]+)", t)[1]
    r["dominados"] = re.findall(r"D1 domina debilmente a (D\d)", t)
    pert = [l for l in t.split("\n") if l.startswith("D1 82") or l.startswith("Pesos al azar")]
    r["pert_puntajes"] = re.findall(r"(D\d) ([\d.]+) %", pert[0])
    r["pert_ambos"] = re.findall(r"(D\d) ([\d.]+) %", pert[1])
    return r


def coma(s):
    return s.replace(".", ",")


if __name__ == "__main__":
    import json
    print(json.dumps(leer(), ensure_ascii=False, indent=1)[:3000])
