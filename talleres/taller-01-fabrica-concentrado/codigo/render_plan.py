#!/usr/bin/env python3
"""Convierte plan-experimental.md en HTML (con KaTeX) para imprimir a PDF con Chrome.

Uso: render_plan.py <plan-experimental.md> <salida.html>
     render_plan.py paginas <pdf_in> <pdf_out>   (estampa el número de página; la portada no se numera)
Parsea solo lo que usa el plan: títulos, párrafos, listas, tablas, negritas, cursivas, código en línea,
citas «>» y casillas «- [ ]». Cambios de forma sobre el .md: coma decimal y signo menos tipográfico en la
tabla de corridas; fórmulas de la sección 4 con KaTeX.
"""
import html
import re
import sys

CSS = """
@page { size: A4; margin: 22mm 20mm 20mm 22mm; }
body { font-family: Arial, Helvetica, sans-serif; font-size: 10pt; color: #0b0b0b; line-height: 1.42; }
h2 { font-size: 12pt; color: #1F3864; margin: 16px 0 5px; border-bottom: 2px solid #1F3864; padding-bottom: 2px; page-break-after: avoid; }
p { margin: 0 0 6px; text-align: justify; }
.portada { text-align: center; page-break-after: always; padding-top: 55mm; }
.portada .t { font-size: 26pt; font-weight: bold; color: #1F3864; line-height: 1.25; margin: 0 0 8mm; }
.portada .s { font-size: 13pt; color: #52514e; margin: 0 0 24mm; }
.portada .a { font-size: 11.5pt; margin: 3mm 0; }
table { border-collapse: collapse; width: 100%; margin: 6px 0 8px; font-size: 8.8pt; }
thead { display: table-header-group; }
tr { page-break-inside: avoid; }
th { background: #e6ebf5; padding: 3px 5px; text-align: center; font-weight: bold; border: 1px solid #9a9a9a; }
td { border: 1px solid #b5b5b0; padding: 2px 5px; text-align: center; }
td.l, th.l { text-align: left; }
table.corridas { font-size: 7.6pt; } table.corridas td, table.corridas th { padding: 2px 3px; }
.cita { border-left: 4px solid #eb6834; background: #fdf3ec; padding: 6px 10px; margin: 8px 0; page-break-inside: avoid; }
.cita p { margin: 0; }
ol, ul { margin: 2px 0 6px 20px; padding: 0; } li { margin: 2px 0; text-align: justify; }
ul.tareas { list-style: none; margin-left: 4px; }
.caja { display: inline-block; width: 9px; height: 9px; border: 1.2px solid #0b0b0b; margin-right: 7px; vertical-align: -1px; position: relative; }
.caja.ok::after { content: "\\2713"; position: absolute; left: 0; top: -4px; font-size: 12px; line-height: 1; font-weight: bold; }
code { font-family: Consolas, "Courier New", monospace; font-size: 0.92em; background: #f3f3f0; padding: 0 2px; }
.katex-display { margin: 3px 0 6px; } .katex { font-size: 1.02em; }
"""

# fórmulas de la sección 4 (línea completa del .md → HTML)
FORMULAS = {
    "y = β0 + Σ βᵢ xᵢ + Σ βᵢⱼ xᵢ xⱼ + γ z + Σ δᵢ xᵢ z + ε":
        "<p>$$y=\\beta_0+\\sum \\beta_i x_i+\\sum \\beta_{ij}x_ix_j+\\gamma z+\\sum \\delta_i x_i z+\\varepsilon$$</p>",
    "Media: E_z(y) = parte del modelo sin z.": "Media: $E_z(y)$ = parte del modelo sin $z$.",
    "Varianza: V_z(y) = σ_z² (γ + Σ δᵢ xᵢ)² + σ² (Montgomery §11-7.2).":
        "Varianza: $V_z(y)=\\sigma_z^2\\left(\\gamma+\\sum \\delta_i x_i\\right)^2+\\sigma^2$ (Montgomery §11-7.2).",
}
RAW = set(FORMULAS)


def inline(t):
    if t in FORMULAS:
        return FORMULAS[t]
    t = html.escape(t, quote=False)
    codes = []
    t = re.sub(r"`([^`]+)`", lambda m: codes.append(m.group(1)) or f"\x00{len(codes) - 1}\x00", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<![\w*])\*([^*\s][^*]*?)\*(?![\w*])", r"<i>\1</i>", t)
    return re.sub(r"\x00(\d+)\x00", lambda m: f"<code>{codes[int(m.group(1))]}</code>", t)


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def tabla(rows):
    head, body = cells(rows[0]), [cells(r) for r in rows[2:]]
    corr = head[0] == "Orden de corrida"
    if corr:
        for r in body:
            for j in range(2, 8):
                r[j] = r[j].replace("-", "\u2212")
            r[8] = r[8].replace(".", ",")
    cl = "" if corr else ' class="l"'
    ths = "".join(f"<th{'' if corr else ' class=\"l\"'}>{inline(h)}</th>" for h in head)
    trs = "".join("<tr>" + "".join(f"<td{'' if corr else ' class=\"l\"'}>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
    return f'<table class="{"corridas" if corr else ""}"><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table>'


def cuerpo(md):
    L = md.split("\n")
    out, i = [], 0
    while i < len(L):
        s = L[i]
        if not s.strip() or s.startswith("# "):
            i += 1
        elif s.startswith("## "):
            out.append(f"<h2>{inline(s[3:])}</h2>")
            i += 1
        elif s.startswith(">"):
            q = []
            while i < len(L) and L[i].startswith(">"):
                q.append(L[i].lstrip("> ").strip())
                i += 1
            out.append(f'<div class="cita"><p>{inline(" ".join(q))}</p></div>')
        elif s.startswith("|"):
            r = []
            while i < len(L) and L[i].startswith("|"):
                r.append(L[i])
                i += 1
            out.append(tabla(r))
        elif re.match(r"- \[[ x]\] ", s):
            it = []
            while i < len(L) and re.match(r"- \[[ x]\] ", L[i]):
                marca = " ok" if L[i][3] == "x" else ""
                it.append(f'<li><span class="caja{marca}"></span>{inline(L[i][6:])}</li>')
                i += 1
            out.append('<ul class="tareas">' + "".join(it) + "</ul>")
        elif re.match(r"(- |\d+\. )", s):
            orden = s[0].isdigit()
            it = []
            while i < len(L) and re.match(r"(- |\d+\. )", L[i]):
                t = re.sub(r"^(- |\d+\. )", "", L[i])
                i += 1
                while i < len(L) and L[i].startswith("  "):
                    t += " " + L[i].strip()
                    i += 1
                it.append(f"<li>{inline(t)}</li>")
            tag = "ol" if orden else "ul"
            out.append(f"<{tag}>" + "".join(it) + f"</{tag}>")
        else:
            t = s.strip()
            i += 1
            while i < len(L) and L[i].strip() and not re.match(r"(#|\||>|- |\d+\. )", L[i]):
                t += " " + L[i].strip()
                i += 1
            out.append(inline(t) if t in RAW and t.startswith("<p>") else (FORMULAS[t] if t in FORMULAS else f"<p>{inline(t)}</p>"))
    return "\n".join(out)


def build(md_path, salida):
    md = open(md_path, encoding="utf-8").read()
    portada = ('<div class="portada"><div class="t">Plan experimental —<br>Taller Fábrica de Concentrado para Animales</div>'
               '<div class="s">Borrador para aprobación del equipo</div>'
               '<div class="a">Diseño de Experimentos Avanzados (3008475) · Universidad Nacional de Colombia · 2026-II</div>'
               '<div class="a">Equipo: Juan Esteban Rodríguez Ochoa y Sebastián Zapata Henao</div>'
               '<div class="a">25 de noviembre de 2026</div></div>')
    h = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Plan experimental — Taller Fábrica de Concentrado para Animales</title>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/katex.min.css">
<script src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/katex.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/contrib/auto-render.min.js"></script>
<style>{CSS}</style></head><body>{portada}{cuerpo(md)}
<script>document.addEventListener("DOMContentLoaded",function(){{renderMathInElement(document.body,{{delimiters:[{{left:"$$",right:"$$",display:true}},{{left:"$",right:"$",display:false}}],throwOnError:false}});}});</script>
</body></html>"""
    open(salida, "w", encoding="utf-8").write(h)
    print("html:", salida)


def paginas(pdf, final):
    import pymupdf
    doc = pymupdf.open(pdf)
    for i, page in enumerate(doc):
        if i:
            r = page.rect
            page.insert_text((r.width / 2 - 6, r.height - 26), str(i + 1), fontsize=9, fontname="helv", color=(0, 0, 0))
    doc.save(final, garbage=3, deflate=True)
    print("pdf final:", final, "páginas:", len(doc))


if __name__ == "__main__":
    if sys.argv[1] == "paginas":
        paginas(sys.argv[2], sys.argv[3])
    else:
        build(sys.argv[1], sys.argv[2])
