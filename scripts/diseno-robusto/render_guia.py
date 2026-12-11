#!/usr/bin/env python3
"""Guía de estudio «Diseños robustos: teoría para estudiar» (HTML con KaTeX → PDF con Chrome).

Uso:
  render_guia.py html <salida.html> [paginas.json]     genera el HTML (y <salida>.claves.json)
  render_guia.py paginas <pdf> <claves.json> <paginas.json> [pdf_final]
                                                     lee en qué página cae cada título y, si se da pdf_final,
                                                     estampa el número de página al pie

Las cifras del ejemplo del adhesivo y del 11-6 están copiadas literalmente de calculos.txt (misma carpeta).
Citas: GV = Gutiérrez Pulido y De la Vara Salazar (2008), cap. 9, página impresa; M = Montgomery (ed. española).
"""
import json
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0] if "/" in __file__ else ".")
import figuras_guia as F  # noqa: E402

CSS = """
@page { size: A4; margin: 22mm 20mm 20mm 22mm; }
body { font-family: Arial, Helvetica, sans-serif; font-size: 10pt; color: #0b0b0b; line-height: 1.42; }
h1, h2, h3 { page-break-inside: avoid; }
h1 { font-size: 15pt; color: #1F3864; margin: 20px 0 6px; border-bottom: 2px solid #1F3864; padding-bottom: 3px; page-break-after: avoid; }
h1.nuevapag { page-break-before: always; margin-top: 0; }
h2 { font-size: 11.5pt; color: #1F3864; margin: 14px 0 4px; page-break-after: avoid; }
h3 { font-size: 10.3pt; color: #0b0b0b; margin: 10px 0 3px; font-style: italic; page-break-after: avoid; }
p { margin: 0 0 6px; text-align: justify; }
.portada { text-align: center; page-break-after: always; padding-top: 38mm; }
.portada .t { font-size: 26pt; font-weight: bold; color: #1F3864; line-height: 1.25; margin: 0 0 8mm; }
.portada .s { font-size: 13pt; color: #52514e; margin: 0 0 22mm; }
.portada .a { font-size: 11.5pt; margin: 3mm 0; }
.portada .n { font-size: 9.5pt; color: #52514e; margin-top: 30mm; line-height: 1.5; text-align: left; border: 1px solid #c3c2b7; padding: 8px 12px; }
table { border-collapse: collapse; width: 100%; margin: 3px 0 4px; font-size: 8.8pt; page-break-inside: avoid; }
th { background: #e6ebf5; padding: 3px 5px; text-align: center; font-weight: bold; border: 1px solid #9a9a9a; }
td { border: 1px solid #b5b5b0; padding: 2px 5px; text-align: right; }
td.l, th.l { text-align: left; } td.c { text-align: center; }
tr.tot td { font-weight: bold; background: #f3f3f0; }
tr.res td { background: #fdf3ec; }
.cap { font-size: 8.8pt; margin: 8px 0 2px; page-break-after: avoid; }
.fuente { font-size: 8pt; color: #444; margin: 1px 0 9px; }
.fig { text-align: center; margin: 8px 0 2px; page-break-inside: avoid; }
.fig img { max-width: 100%; }
.toc td { border: none; padding: 0 4px; font-size: 8.7pt; line-height: 1.18; }
.toc td.n { text-align: right; width: 8%; } .toc td.t { text-align: left; }
.toc tr.l1 td { font-weight: bold; padding-top: 3px; } .toc tr.l2 td.t { padding-left: 18px; }
.clave { border-left: 4px solid #1F3864; background: #eef2fa; padding: 6px 10px; margin: 8px 0; page-break-inside: avoid; }
.rec { border-left: 4px solid #eb6834; background: #fdf3ec; padding: 6px 10px; margin: 8px 0; page-break-inside: avoid; }
.ded { border-left: 4px solid #5B3FD9; background: #f1eefc; padding: 6px 10px; margin: 8px 0; page-break-inside: avoid; }
.aviso { border: 1px dashed #c0392b; background: #fff6f4; padding: 5px 10px; margin: 8px 0; font-size: 9.2pt; page-break-inside: avoid; }
.clave p:last-child, .rec p:last-child, .ded p:last-child, .aviso p:last-child { margin-bottom: 0; }
.rotulo { font-weight: bold; }
ol, ul { margin: 2px 0 6px 20px; padding: 0; } li { margin: 2px 0; text-align: justify; }
.bib p { text-align: left; padding-left: 22px; text-indent: -22px; margin: 0 0 5px; }
.katex-display { margin: 3px 0 6px; } .katex { font-size: 1.02em; }
.lado { display: flex; gap: 18px; align-items: flex-start; page-break-inside: avoid; } .lado > div { flex: 1; }
table.ch td, table.ch th { text-align: center; }
.salto { page-break-before: always; }
.peq { font-size: 8.6pt; color: #333; }
"""


class Doc:
    def __init__(self, paginas):
        self.h, self.secs, self.figs, self.tabs = [], [], [], []
        self.nf = self.nt = 0
        self.pag = paginas or {}

    def add(self, s):
        self.h.append(s)

    def sec(self, nivel, num, titulo, nueva=False):
        self.secs.append((nivel, num, titulo))
        if nivel == 1:
            self.add(f'<h1 class="{"nuevapag" if nueva else ""}">{num + ". " if num != "" else ""}{titulo}</h1>')
        else:
            self.add(f'<h2>{num} {titulo}</h2>')

    def h3(self, t):
        self.add(f"<h3>{t}</h3>")

    def fig(self, clave, titulo, fuente, ancho=None):
        self.nf += 1
        self.figs.append(titulo)
        w = f' style="width:{ancho}%"' if ancho else ""
        self.add(f'<div class="fig"><div class="cap"><b>Figura {self.nf}.</b> {titulo}</div>'
                 f'<img src="{FIG[clave]}"{w}><div class="fuente">Fuente: {fuente}</div></div>')

    def tab(self, titulo, head, rows, fuente, cls="", first_left=True, tot=(), res=(), left_all=False, ret=False):
        self.nt += 1
        self.tabs.append(titulo)
        th = "".join(f'<th class="l">{h}</th>' if (i == 0 and first_left) or left_all else f"<th>{h}</th>" for i, h in enumerate(head))
        trs = []
        for k, r in enumerate(rows):
            tds = "".join(f'<td class="l">{c}</td>' if (i == 0 and first_left) or left_all else f"<td>{c}</td>" for i, c in enumerate(r))
            c = "tot" if k in tot else ("res" if k in res else "")
            trs.append(f'<tr class="{c}">{tds}</tr>')
        h = (f'<div class="cap"><b>Tabla {self.nt}.</b> {titulo}</div><table class="{cls}"><tr>{th}</tr>{"".join(trs)}</table>'
             f'<div class="fuente">Fuente: {fuente}</div>')
        if ret:
            return h
        self.add(h)

    def p(self, *ps):
        for t in ps:
            self.add(f"<p>{t}</p>")

    def ul(self, items, ordered=False):
        tag = "ol" if ordered else "ul"
        self.add(f"<{tag}>" + "".join(f"<li>{i}</li>" for i in items) + f"</{tag}>")

    def eq(self, latex):
        latex = latex.replace("&", "&amp;").replace("<", "\\lt ").replace(">", "\\gt ")
        self.add(f"<p>$${latex}$$</p>")

    def box(self, clase, titulo, *ps):
        self.add(f'<div class="{clase}"><p><span class="rotulo">{titulo}</span></p>' + "".join(f"<p>{t}</p>" for t in ps) + "</div>")

    def html(self):
        return "\n".join(self.h)


def toc_html(doc):
    rows = []
    for nivel, num, titulo in doc.secs:
        key = f"{num}. {titulo}" if nivel == 1 and num != "" else (f"{num} {titulo}" if num else titulo)
        rows.append(f'<tr class="l{nivel}"><td class="t">{key}</td><td class="n">{doc.pag.get("sec:" + key, "")}</td></tr>')
    return '<table class="toc">' + "".join(rows) + "</table>"


def clave_sec(nivel, num, titulo):
    return f"{num}. {titulo}" if nivel == 1 and num != "" else (f"{num} {titulo}" if num else titulo)


def build(salida, paginas_json=None):
    global FIG
    FIG = F.todas()
    paginas = json.load(open(paginas_json)) if paginas_json else {}
    D = Doc(paginas)
    contenido(D)
    toc = toc_html(D)
    portada = ('<div class="portada"><div class="t">Diseños robustos:<br>teoría para estudiar</div>'
               '<div class="s">Guía de estudio previa al taller · Tema 7 del curso</div>'
               '<div class="a">Diseño de Experimentos Avanzados (3008475) · Universidad Nacional de Colombia · 2026-II</div>'
               '<div class="a">Elaborada para Juan Esteban Rodríguez Ochoa</div>'
               '<div class="a">Noviembre de 2026</div>'
               '<div class="n"><b>Qué es y qué no es.</b> Es una guía para aprender la teoría del diseño robusto desde cero, con '
               'Gutiérrez Pulido–De la Vara Salazar (cap. 9) y Montgomery (§11-7). <b>No resuelve el taller</b>: la sección 15 solo '
               'formula las preguntas que el equipo debe responder. No hay diapositivas de la profesora sobre este tema en el repositorio.</div></div>')
    cuerpo = D.html().replace("@@TOC@@", f'<h1 class="nuevapag">Contenido</h1>{toc}')
    html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Diseños robustos: teoría para estudiar</title>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/katex.min.css">
<script src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/katex.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/contrib/auto-render.min.js"></script>
<style>{CSS}</style></head><body>{portada}{cuerpo}
<script>document.addEventListener("DOMContentLoaded",function(){{renderMathInElement(document.body,{{delimiters:[{{left:"$$",right:"$$",display:true}},{{left:"$",right:"$",display:false}}],throwOnError:false}});}});</script>
</body></html>"""
    open(salida, "w", encoding="utf-8").write(html)
    json.dump({"secs": [clave_sec(*s) for s in D.secs], "nfig": D.nf, "ntab": D.nt}, open(salida + ".claves.json", "w"),
              ensure_ascii=False, indent=1)
    print("html:", salida, "figuras:", D.nf, "tablas:", D.nt, "secciones:", len(D.secs))


def paginas(pdf, claves, salida, final=None):
    import pymupdf
    k = json.load(open(claves))
    doc = pymupdf.open(pdf)
    norm = lambda t: " ".join(t.replace("\n", " ").split()).upper()
    textos = [norm(p.get_text()) for p in doc]
    # las páginas del contenido mencionan casi todos los títulos: se salta desde la portada hasta la primera página que no sea índice
    inicio = 1
    while inicio < len(textos) and sum(1 for s in k["secs"] if norm(s) in textos[inicio]) >= 8:
        inicio += 1
    pag = {}
    for s in k["secs"]:
        p = next((i + 1 for i in range(inicio, len(textos)) if norm(s)[:38] in textos[i]), "")
        pag["sec:" + s] = p
    json.dump(pag, open(salida, "w"), ensure_ascii=False, indent=1)
    print("páginas:", len(doc), "sin página:", [s for s in k["secs"] if not pag["sec:" + s]])
    if final:
        for i, page in enumerate(doc):
            if i == 0:
                continue
            r = page.rect
            page.insert_text((r.width / 2 - 6, r.height - 26), str(i + 1), fontsize=9, fontname="helv", color=(0, 0, 0))
        doc.save(final, garbage=3, deflate=True)
        print("pdf final:", final)




# =====================================================================================================
#                                           CONTENIDO
# =====================================================================================================
def s0(D):
    D.add("@@TOC@@")
    D.sec(1, "0", "¿Cómo leer esta guía y qué hay que llevarse?", nueva=True)
    D.p(r"Ya sabes planear y analizar un factorial $2^k$ y un fraccionado $2^{k-p}$. Esta guía parte de ahí y añade una sola idea "
        r"nueva, que ocupa todo el tema: <b>qué se le pregunta a las corridas</b>. Las secciones 1 a 4 construyen la idea; la 5 y la 6 "
        r"explican la herramienta de Taguchi (arreglos ortogonales, interno y externo); la 7 trata la razón señal/ruido; la 8 el enfoque "
        r"alternativo de superficie de respuesta; la 9 y la 10 son ejemplos numéricos; de la 11 a la 14 están los complementos y los límites; "
        r"la 15 conecta con el taller sin resolverlo; la 16 es de autoevaluación y la 17 un glosario.")
    D.h3("Fuentes y cómo se citan")
    D.ul([r"<b>GV</b>: Gutiérrez Pulido y De la Vara Salazar (2008), <i>Análisis y diseño de experimentos</i>, 2.ª ed., cap. 9 completo "
          r"(págs. impresas 294–317). Se cita con la página impresa: «GV p. 297».",
          r"<b>M</b>: Montgomery, <i>Diseño y análisis de experimentos</i> (ed. española), §11-7 «Diseño robusto» (págs. 488–500) y, para "
          r"complementos, los capítulos 1, 3, 4, 6, 8, 11 (§11-3.4) y 13. Se cita por sección; el número de página solo cuando la ficha del "
          r"repositorio lo trae.",
          r"<b>Clasificación de ruido de la profesora</b>: nota <code>notas/clases/tema-03-bloques-latinos-grecolatinos.md</code> (diapositiva «Factor de ruido»). "
          r"<b>No hay diapositivas de la profesora sobre el tema 7 (diseños robustos)</b> en el repositorio al escribir esta guía; cuando lleguen "
          r"conviene contrastar notación y énfasis."])
    D.box("aviso", "Lo que es deducción nuestra y lo que son datos construidos",
          r"Los recuadros violeta «Deducción propia» marcan afirmaciones que no están escritas en los libros, sino que se obtienen de ellos por álgebra "
          r"o por inspección. El ejemplo del adhesivo (sección 10) usa <b>datos construidos para esta guía</b>; se eligió una realización clara. "
          r"Las cifras del ejemplo 11-6 de Montgomery se recalcularon con los coeficientes impresos.")
    D.h3("Notación")
    D.tab("Equivalencias de notación entre las fuentes y esta guía",
          ["Concepto", "GV", "M", "Esta guía"],
          [["Factores de control (controlables en operación)", "X (A, B, C…)", "x₁, x₂…", "x (o A, B, C…)"],
           ["Factores de ruido (no controlables en operación)", "Z (K, L, M, N…)", "z₁, z₂…", "z (o Z)"],
           ["Factor señal", "M", "—", "—"],
           ["Característica de calidad / respuesta", "Y", "y", "y"],
           ["Valor objetivo", "t (pág. 297)", "—", "m (en $L=k(y-m)^2$)"],
           ["Interacción control × ruido", "—", "δ (ec. 11-28)", "δ"],
           ["Efecto principal del ruido", "—", "γ", "γ"]],
          "GV pp. 297–302; M §11-7.2.", cls="", left_all=True)
    D.box("clave salto", "El mensaje central, en una página",
          r"Los diseños que ya conoces preguntan: <b>¿qué niveles de los factores llevan la respuesta al objetivo?</b> El diseño robusto pregunta: "
          r"<b>¿con qué niveles la respuesta deja de depender del ruido y, a la vez, sigue en el objetivo?</b>",
          r"Eso solo tiene sentido si hay <b>factores de ruido</b> (que en operación no controlas, pero que en el experimento sí puedes fijar) y si "
          r"existe una <b>interacción control × ruido</b>: si los factores de control actuaran independientemente de los de ruido, sería imposible hacer "
          r"diseño robusto (GV p. 301); sin al menos una interacción control × ruido no existe problema de diseño robusto (M §11-7.1).")
    D.ul([r"<b>Por qué importa la variabilidad.</b> Taguchi mide la calidad con una pérdida cuadrática, $L(y)=k(y-m)^2$: estar lejos del objetivo cuesta aunque se esté dentro de especificaciones (GV p. 297).",
          r"<b>Cuatro clases de factores de control</b> según afecten la media, la variabilidad, ambas o ninguna (GV p. 299). El que solo mueve la media es el <i>factor de ajuste</i>.",
          r"<b>Estrategia en dos pasos:</b> primero se elige el nivel que hace al proceso insensible al ruido; después se lleva la media al objetivo con el factor de ajuste (GV p. 309 y p. 311).",
          r"<b>Dos formas de experimentar.</b> (a) Taguchi: arreglo interno de control × arreglo externo de ruido, resumido con media, desviación estándar y razón señal/ruido (GV pp. 307–309). "
          r"(b) Superficie de respuesta: un solo arreglo «combinado» con control y ruido, un modelo de respuesta y de él se derivan los modelos de media y de varianza (M §11-7.2).",
          r"<b>Críticas a Taguchi (M, GV):</b> experimentos grandes, arreglo interno de resolución III sin información de interacciones entre controles, y razones señal/ruido que confunden "
          r"localización con dispersión. <b>Se conserva</b> la filosofía: robustez como objetivo, pérdida cuadrática, atacar la variación en la etapa de diseño y el uso explícito de factores de ruido.",
          r"<b>Relación con lo que ya sabes:</b> el fraccionado decide <i>qué corridas hacer</i>; el robusto decide <i>qué preguntarles</i>. No compiten: un arreglo ortogonal ES un fraccionado (sección 5)."])


def s1(D):
    D.sec(1, "1", "¿Por qué hablar de robustez y no solo de promedios?", nueva=True)
    D.sec(2, "1.1", "¿Qué entiende Taguchi por calidad?")
    D.p(r"Taguchi define la calidad como la <b>pérdida que un producto causa a la sociedad</b> desde que se fabrica hasta que termina su ciclo de vida; "
        r"esas pérdidas sociales terminan siendo pérdidas de la empresa a mediano y largo plazo (GV p. 296). El enfoque pasa del fabricante al cliente. "
        r"Además retoma el <i>control de calidad fuera de línea</i>: la inspección y el control del proceso no bastan; los niveles altos de calidad solo se alcanzan, "
        r"en términos económicos, en las fases de diseño del producto y del proceso (GV p. 296).")
    D.p(r"Un producto o proceso es <b>robusto</b> cuando su funcionamiento es consistente aunque cambien las condiciones del medio (GV p. 296). "
        r"La metodología se plantea tres metas (GV p. 296): (1) diseños insensibles al ambiente; (2) productos insensibles a la variación de sus componentes; "
        r"(3) minimizar la variación respecto de un valor objetivo.")
    D.sec(2, "1.2", "¿Qué es la función de pérdida y por qué es cuadrática?")
    D.p(r"La característica de calidad $y$ debe estar lo más cerca posible de su valor ideal; todo lo que se desvíe es una pérdida. Taguchi la modela así (GV p. 297; GV escribe $t$ para el objetivo):")
    D.eq(r"L(y)=k\,(y-m)^2")
    D.p(r"En palabras: la pérdida crece con el <b>cuadrado de la distancia al objetivo $m$</b>; $k$ es una constante que depende de las tolerancias y de los costos de reparación del producto (GV p. 297). "
        r"Las fuentes leídas no dan una fórmula para calcular $k$; solo dicen de qué depende. Esto contrasta con el pensamiento tradicional, que solo penaliza si $y$ está fuera de especificaciones "
        r"(GV p. 297; figura 9.1 de GV).")
    D.fig("perdida", "Pérdida tradicional (escalón) frente a la pérdida cuadrática de Taguchi.",
          "esquema elaborado para esta guía a partir de la figura 9.1 y de la ecuación de GV p. 297 (sin datos; $k=1$ solo para dibujar).")
    D.p(r"Si $y$ es aleatoria con media $\mu$ y varianza $\sigma^2$, la pérdida esperada se descompone en dos partes:")
    D.eq(r"E[L]=k\,E[(y-m)^2]=k\left[\sigma^2+(\mu-m)^2\right]")
    D.box("ded", "Deducción propia",
          r"La descomposición $E[(y-m)^2]=\mathrm{Var}(y)+(E[y]-m)^2$ es álgebra directa; no está transcrita en GV p. 297 (que solo da $L(y)$). "
          r"En palabras: la pérdida esperada tiene un término por <b>dispersión</b> ($\sigma^2$) y otro por <b>descentrado</b> ($(\mu-m)^2$). "
          r"Mejorar el proceso exige mirar los dos, y no siempre pesan igual: en la sección 15 se ve con las cifras públicas del caso del taller.")
    D.sec(2, "1.3", "¿Cómo se ve la robustez en productos cotidianos?")
    D.p(r"GV (pp. 298–299) da tres ejemplos que conviene recordar: una <b>copiadora</b> que debe funcionar bien sin importar el tipo de papel ni la humedad (ruidos que el fabricante no controla); "
        r"una <b>tostadora</b> que debe dar el color deseado con cualquier marca de pan o temperatura ambiente; y un <b>caramelo</b> cuya plasticidad dependía de la temperatura ambiental, "
        r"de modo que se escurría en climas cálidos: con un experimento robusto se halló una formulación menos sensible (figura 9.2 de GV). Observa que en los tres casos el cliente no pide "
        r"«más» de algo, sino «lo mismo» en condiciones distintas.")


def s2(D):
    D.sec(1, "2", "¿Qué es un factor de control, de ruido y de señal?")
    D.sec(2, "2.1", "¿Cómo se clasifican los factores en diseño robusto?")
    D.tab("Los tres papeles que puede tener una variable en un estudio de robustez",
          ["Tipo", "Qué es", "Ejemplo", "Fuente"],
          [["Control", "Se fija en operación normal; son los «parámetros» del proceso. Es lo que se elige.", "Temperatura de curado, presión, tiempo de amasado", "GV p. 296, 299; M §11-7.1"],
           ["Ruido", "Varía de forma natural e incontrolable en operación, pero <b>puede controlarse para los fines del experimento</b>.", "Humedad ambiental, lote de materia prima, desgaste de herramienta", "M §11-7.1; GV p. 298, 312"],
           ["Señal", "Lo fija el usuario para cambiar el nivel de operación del producto; el producto debe ser robusto en cada nivel.", "Grado de tostado, oscuridad de la copia, velocidad del limpiaparabrisas", "GV p. 301"]],
          "elaboración propia con GV pp. 298–302 y M §11-7.1.", left_all=True)
    D.p(r"Si un producto no tiene dispositivo con el cual el usuario elija su nivel de desempeño, no hay factor señal; si tiene más de uno, hay varios (GV pp. 301–302). "
        r"Un estudio es <b>estático</b> si no hay factor señal y <b>dinámico</b> si lo hay; además la respuesta puede ser «más pequeña es mejor», «más grande es mejor» o «valor nominal es lo mejor» (GV p. 302, nota 1). "
        r"Esta guía trabaja casi siempre con estudios estáticos y respuesta nominal.")
    D.sec(2, "2.2", "¿Qué clases de ruido hay?")
    D.ul([r"<b>Ruido externo:</b> el ambiente en el que opera el proceso o producto y la carga de trabajo (humedad, polvo, errores de operación).",
          r"<b>Ruido interno:</b> variación de una unidad a otra generada por el propio proceso, por su tecnología y por la diversidad de componentes.",
          r"<b>Deterioro:</b> efectos que aparecen poco a poco por desgaste (piezas o herramientas que se gastan con el uso)."])
    D.p(r"Fuente: GV p. 302 (la figura 9.5 de GV muestra el diagrama de factores de control X, ruido Z y señal M que entran al proceso y producen Y).")
    D.sec(2, "2.3", "¿Qué le pasa a la media y a la varianza cuando muevo un factor de control?")
    D.p(r"Aquí hay una diferencia de enfoque con el diseño clásico. Cuando en el clásico se dice «el factor tiene efecto», casi siempre se quiere decir efecto sobre la <b>media</b>. "
        r"En diseño robusto un factor puede afectar la media, la variabilidad, ambas o ninguna, y GV (p. 299) lo organiza en cuatro clases:")
    D.tab("Cuatro clases de factores de control según su efecto sobre la media y la variabilidad",
          ["Clase", "Afecta…", "Qué hacer con él", "Fuente"],
          [["I", "media y variabilidad", "Hay que buscar un compromiso; en la figura 9.3a del libro la relación con la respuesta es curva, y una misma oscilación del factor produce menos variación donde la curva es más plana.", "GV pp. 299–300"],
           ["II", "solo la variabilidad", "Es la clase clave: interactúa con un factor de ruido. Se elige el nivel donde el efecto del ruido es menor.", "GV pp. 300–301"],
           ["III", "solo la media", "<b>Factor de ajuste</b>: se usa para llevar la media al valor nominal tras fijar los factores de clase I y II.", "GV p. 301"],
           ["IV", "ninguna", "Se elige el nivel más económico.", "GV p. 301"]],
          "GV pp. 299–301.", left_all=True)
    D.p(r"El procedimiento resultante (GV p. 301): sacar ventaja de los factores de clase II que interactúan con el ruido para hacer al proceso insensible; "
        r"<b>después</b> ajustar la media al valor nominal con un factor de ajuste (clase III).")
    D.sec(2, "2.4", "¿En qué se distingue el ruido de robustez del «factor de ruido» de las clases de bloques?")
    D.p(r"En la clase de bloques la profesora define el factor de ruido como un factor de diseño que probablemente afecta la respuesta pero <b>no interesa</b>, y da tres tratamientos según se conozca y se pueda controlar "
        r"(nota del tema 3). Montgomery (cap. 1, §1-4 paso 2) ubica el «ruido» como una subclase de los factores perturbadores: el que varía de manera natural e incontrolable en el proceso pero puede controlarse "
        r"en el experimento, y para el cual se buscan los ajustes de los controlables que minimicen la variabilidad transmitida, es decir, un estudio de robustez.")
    D.tab("Qué hacer con una fuente de variación, según lo que se sepa de ella",
          ["La fuente de variación…", "Tratamiento", "Qué se busca", "Fuente"],
          [["es desconocida e incontrolable", "Aleatorizar", "Que se reparta al azar entre tratamientos", "Profesora, tema 3"],
           ["es conocida, incontrolable pero se mide en cada prueba", "ANCOVA", "Ajustar la respuesta por la covariable", "Profesora, tema 3; M cap. 1"],
           ["es conocida y controlable en el experimento, y no interesa", "Bloquear", "Quitar su efecto de la comparación", "Profesora, tema 3; M cap. 1"],
           ["varía en operación, es controlable en el experimento y <b>su interacción con los controles interesa</b>", "Diseño robusto: incluirla como factor de ruido", "Elegir controles que hagan la respuesta insensible a ella", "M cap. 1 y §11-7.1; GV p. 298"]],
          "nota del tema 3 (diapositiva «Factor de ruido»); M cap. 1, §1-4, paso 2 (la ficha no da la página exacta); GV p. 298.", left_all=True)
    D.box("rec", "Las fuentes difieren",
          r"La palabra «ruido» no significa lo mismo en la nota de bloques que en robustez. En bloques es un estorbo que se neutraliza («forme bloques con lo que pueda y aleatorice lo que no pueda»). "
          r"En robustez es una variable que se <b>incluye a propósito</b> para ver si algún control la neutraliza. Un detalle revelador de M (cap. 4, pág. 138): el modelo de bloques supone <b>aditividad</b> "
          r"(el efecto del tratamiento es el mismo en todos los bloques) y una interacción tratamiento × bloque infla el $MS_E$; en robustez la interacción control × ruido es justamente <b>lo que se busca</b>.")


def s3(D):
    D.sec(1, "3", "¿Dónde encaja el diseño robusto: sistema, parámetros y tolerancias?")
    D.p(r"Las tres metas de la sección 1 se concretan en tres etapas del desarrollo de un producto (GV p. 297):")
    D.ul([r"<b>Diseño del sistema:</b> el ingeniero usa principios científicos y de ingeniería para fijar la configuración básica. No es una etapa estadística.",
          r"<b>Diseño de parámetros:</b> se determinan los valores específicos de los parámetros del sistema, minimizando la variabilidad aportada por las variables de ruido. "
          r"<b>Esto es el diseño robusto.</b> Taguchi lo llama «diseño de parámetros» (GV p. 296).",
          r"<b>Diseño de tolerancias:</b> se determinan las mejores tolerancias para los parámetros (GV p. 297). Las fuentes leídas no desarrollan más esta etapa."], ordered=True)
    D.p(r"<b>¿Por qué en la etapa de diseño?</b> GV (pp. 311–312) argumenta que ahí se pueden atacar las tres fuentes principales de variación del desempeño futuro —las variables ambientales, "
        r"el deterioro y las variaciones de manufactura—, mientras que una vez diseñados producto y proceso el margen de maniobra se reduce y solo queda atacar la variación de manufactura. "
        r"GV (p. 298) añade que en esa etapa es posible reducir costos incluyendo materiales más económicos que cumplan la función.")
    D.p(r"M (§11-7.1) enumera cuatro objetivos típicos del problema de diseño paramétrico robusto: (1) sistemas insensibles a factores ambientales que afectan el desempeño en campo "
        r"(pintura de exteriores y el clima); (2) productos insensibles a la variabilidad que transmiten sus componentes (un amplificador y las tolerancias de resistores y transistores); "
        r"(3) procesos cuyo producto quede cerca del nominal aunque algunas variables del proceso o de materias primas no puedan controlarse con precisión; "
        r"(4) condiciones de operación que centren las características críticas en el objetivo <b>y</b> minimicen la variabilidad alrededor de él (espesor de óxido en obleas).")
    D.box("clave", "Idea para retener",
          r"Una empresa puede hacer robusto un proceso <i>sin</i> eliminar la fuente de ruido (que a veces es imposible o carísima de eliminar): "
          r"se cambia el diseño para que el ruido «pese menos». Por eso el ruido se llama «no controlable» aunque en el experimento se fije.")


def s4(D):
    D.sec(1, "4", "¿Qué es la interacción control × ruido y por qué es la llave?")
    D.sec(2, "4.1", "¿Qué se ve en una gráfica de rectas?")
    D.p(r"Dibuja la respuesta contra el ruido, una recta por cada nivel de un factor de control $A$. Hay dos casos (M §11-7.1, figura 11-41; GV p. 300–301):")
    D.ul([r"<b>Rectas paralelas (sin interacción $A\times Z$):</b> la pendiente respecto del ruido es la misma con cualquier $A$. El ruido transmite la misma variabilidad elijas lo que elijas: "
          r"no hay nada que robustecer con $A$.",
          r"<b>Rectas no paralelas (con interacción):</b> en un nivel de $A$ la pendiente es grande y en el otro es casi nula. Como el ruido seguirá variando entre sus valores extremos, "
          r"el nivel de pendiente pequeña transmite poca variación a $y$: el proceso es más robusto."])
    D.fig("interaccion", "Rectas de respuesta contra el ruido para dos niveles de un control: con y sin interacción.",
          "modelo reducido del ejemplo del adhesivo (sección 10), con $B=0$. El panel derecho es un contrafactual construido anulando el coeficiente $\\delta_{AZ}$ (calculos.txt, bloque 4).")
    D.p(r"Esa pendiente tiene nombre y expresión. Si el modelo es $y=\beta_0+\beta_1x+\gamma z+\delta\,xz+\varepsilon$, entonces $\partial y/\partial z=\gamma+\delta x$: "
        r"<b>la pendiente del ruido depende de $x$ solo cuando $\delta\neq0$</b>. Ahí aparece la posibilidad de elegir $x$ para hacerla pequeña (sección 8 lo formaliza).")
    D.sec(2, "4.2", "¿Efecto de localización o de dispersión?")
    D.p(r"M (§3-8) llama <b>efecto de localización</b> a que un factor cambie la media, y <b>efecto de dispersión</b> a que cambie la variabilidad; para estudiar los segundos se toma una medida de variabilidad "
        r"(desviación estándar o varianza) como respuesta. Con un ruido explícito en el diseño hay una vía más directa: la interacción control × ruido <i>es</i> un efecto de dispersión del control, "
        r"porque cambia cuánta variación del ruido llega a la respuesta. Un control puede mover la media sin tocar la dispersión (factor de ajuste, clase III) o tocar la dispersión sin mover la media (clase II).")
    D.sec(2, "4.3", "¿Qué pasa si no hay interacción?")
    D.p(r"Si ningún control interactúa con el ruido, el diseño robusto no tiene dónde actuar: los controles solo mueven la media y la variabilidad transmitida por el ruido es la misma en todas partes. "
        r"GV (p. 301): «si en un experimento dado los factores de control actuaran independientemente de los factores de ruido sería imposible hacer diseño robusto». "
        r"M (§11-7.1): sin al menos una interacción control × ruido no existe problema de diseño robusto. <b>Es un resultado posible del experimento</b>, no una garantía de antemano; "
        r"y es un resultado útil, porque dice que la variabilidad habrá que atacarla por otra vía (reducir el ruido mismo, otros factores).")
    D.sec(2, "4.4", "¿Cuál es el orden de decisión?")
    D.ul([r"Detectar los controles que <b>interactúan con el ruido</b> (clase II, y la parte de dispersión de la clase I) y elegir su nivel para minimizar la variabilidad transmitida.",
          r"Con el factor de <b>ajuste</b> (clase III, que no toca la dispersión) llevar la media al objetivo.",
          r"Si todos los factores que afectan la media también afectan la dispersión, buscar una solución de compromiso: usar como ajuste el de más efecto en la media y menos en la dispersión (GV p. 309).",
          r"Los de clase IV, al nivel más barato."], ordered=True)
    D.p(r"GV (p. 311) lo resume como un cambio de orden respecto del diseño clásico: en robusto «primero se minimiza la varianza y después se lleva la media a su valor objetivo».")


L4 = ["111", "122", "212", "221"]
L8 = ["1111111", "1112222", "1221122", "1222211", "2121212", "2122121", "2211221", "2212112"]
L9 = ["1111", "1222", "1333", "2123", "2231", "2312", "3132", "3213", "3321"]


def s5(D):
    D.sec(1, "5", "¿Qué son los arreglos ortogonales y cómo se relacionan con los fraccionados?")
    D.sec(2, "5.1", "¿Qué es un arreglo ortogonal?")
    D.p(r"Los arreglos ortogonales son matrices de diseños factoriales completos, fraccionados o mixtos que tienen la propiedad de <b>ortogonalidad</b>: sus columnas son linealmente independientes, "
        r"lo que se cumple cuando el producto de dos columnas cualesquiera es cero (GV p. 303 y nota 2; propiedad que también tienen los factoriales clásicos, GV p. 304). "
        r"Dicho con lo que ya sabes: <b>un arreglo ortogonal es un factorial fraccionado</b> (o completo) presentado con otra notación: niveles 1 y 2 en vez de −1 y +1, y columnas numeradas en vez de letras. "
        r"La «L» lleva como subíndice el número de corridas (GV p. 306).")
    D.sec(2, "5.2", "¿Cuáles son los arreglos de uso frecuente?")
    D.tab("Arreglos ortogonales más frecuentes y su fraccionado equivalente",
          ["Arreglo", "Corridas", "Niveles", "Equivale a (como lo imprime GV)", "Cuántos factores admite"],
          [["L4", "4", "2", "fracción $2^{3-1}$", "2 o 3"],
           ["L8", "8", "2", "fracción $2^{7-4}$", "de 2 a 7"],
           ["L12", "12", "2", "Plackett–Burman para $k=11$", "$4\\lt k\\lt 11$ (primeras $k$ columnas)"],
           ["L16", "16", "2", "fracción $2^{15-11}$", "de 4 a 15 (menos de 4: usar L8)"],
           ["L9", "9", "3", "$3^{4-2}$", "2, 3 o 4"],
           ["L18", "18", "1 factor de 2 niveles y hasta 7 de 3", "$2\\times3^{7-5}$", "1 + 7 (el de 2 niveles va en la columna 1)"]],
          "GV pp. 304–306 (figura 9.6).", cls="", left_all=True)
    h4 = D.tab("Arreglo L4", ["Corrida", "1", "2", "3"], [[str(i + 1)] + list(r) for i, r in enumerate(L4)],
               "GV p. 305, figura 9.6.", cls="ch", ret=True)
    h9 = D.tab("Arreglo L9", ["Corrida", "1", "2", "3", "4"], [[str(i + 1)] + list(r) for i, r in enumerate(L9)],
               "GV p. 305, figura 9.6.", cls="ch", ret=True)
    D.add(f'<div class="lado"><div>{h4}</div><div>{h9}</div></div>')
    D.tab("Arreglo L8 (columnas 1 a 7)", ["Corrida"] + [str(j) for j in range(1, 8)],
          [[str(i + 1)] + list(r) for i, r in enumerate(L8)], "GV p. 305, figura 9.6.", cls="ch")
    D.sec(2, "5.3", "¿A qué columnas se asigna cada factor?")
    D.p(r"No da lo mismo. En el L8, GV (p. 305, pie de la figura 9.6) indica a qué columnas asignar según cuántos factores se estudien; esa asignación es la misma decisión que tomas al elegir generadores en un fraccionado.")
    D.tab("Asignación recomendada de factores a las columnas del L8",
          ["Factores", "Columnas", "Equivale a (GV p. 304)"],
          [["2", "1, 2", "$2^2$ completo con dos réplicas"],
           ["3", "1, 2, 4", "$2^3$ completo"],
           ["4", "1, 2, 4, 7", "$2^{4-1}_{IV}$ con $I=ABCD$"],
           ["5", "1, 2, 4, 7, 6", "(GV no la nombra; ver recuadro)"],
           ["6", "1, 2, 4, 7, 6, 5", "(GV no la nombra; ver recuadro)"],
           ["7", "las siete", "$2^{7-4}_{III}$"]],
          "GV p. 305 (pie de la figura 9.6) y p. 304.", cls="", left_all=True)
    D.box("ded", "Deducción propia (verificada con las columnas impresas de la figura 9.6)",
          r"Multiplicando columnas (con 1→−1 y 2→+1) del L8 impreso se obtiene: col 3 = col 1·col 2; col 5 = col 1·col 4; col 6 = col 2·col 4; col 7 = col 1·col 2·col 4. "
          r"Por eso tres factores van en 1, 2, 4 (independientes) y no en 1, 2, 3 (el tercero quedaría idéntico a la interacción de los otros dos). "
          r"Con cuatro factores en las columnas 1, 2, 4, 7 y letras $A,B,C,D$: $D=ABC$, es decir $I=ABCD$ (coincide con lo que dice GV). "
          r"Con cinco, $E$ = col 6 = $BC$, y quedan $I=ABCD=BCE=ADE$: resolución III. Con seis, $F$ = col 5 = $AC$, también resolución III.")
    D.sec(2, "5.4", "¿Qué advertencias hay sobre alias y resolución?")
    D.ul([r"<b>Taguchi satura los arreglos.</b> A medida que se estudian más factores quedan menos grados de libertad para interacciones; Taguchi no hace énfasis en ellas, prefiere saturar y analizar solo efectos principales (GV p. 304).",
          r"<b>Asignar columnas consecutivas puede costar resolución.</b> En el ejemplo del pigmento las columnas se asignaron «en forma consecutiva y no en la forma que se recomienda, por lo que la fracción resultante quizá no tenga la máxima resolución» (GV p. 304).",
          r"<b>Crítica de M (§11-7.1):</b> en el ejemplo de 72 corridas el $3^{4-2}$ interior es de resolución III: no da ninguna información sobre interacciones entre factores de control y sus efectos principales quedan fuertemente aliados con interacciones de dos factores.",
          r"<b>Orden de las columnas.</b> Taguchi no usa el orden de Yates: la primera columna es la de niveles más agrupados, de modo que su factor cambia el menor número de veces; recomienda asignarla al factor más difícil de cambiar. "
          r"Por eso Taguchi no enfatiza el orden aleatorio como el diseño clásico (GV p. 306). En el curso se aleatoriza; si un factor es verdaderamente difícil de cambiar, el modelo correcto es el de parcelas divididas (sección 12)."])
    D.box("ded", "Deducción propia",
          r"En un arreglo cruzado (sección 6) los alias del arreglo interno se heredan por las interacciones con el externo: si en el interno $A=BC$, entonces en el cruzado $A\times Z=BC\times Z$. "
          r"Es decir, la resolución III del interno contamina justo las interacciones control × ruido que son la llave del diseño robusto. Esto refuerza la crítica de M.")


def s6(D):
    D.sec(1, "6", "¿Cómo funciona el diseño con arreglo interno y externo?")
    D.p(r"La condición fundamental para que un experimento sea robusto es que exista <b>al menos un factor de ruido</b> cuyo efecto se busque hacer menor, sin pretender controlarlo después (GV p. 307). "
        r"Taguchi propone para ello el diseño con arreglo interno y externo: se construyen dos arreglos ortogonales, uno para los factores de control (<b>interno</b>) y otro para los de ruido (<b>externo</b>), "
        r"y se sobreponen de modo que <b>en cada combinación de control se prueban todas las combinaciones de ruido</b> (GV p. 307). Con un enfoque de cruce, las corridas son (corridas del interno) × (corridas del externo). "
        r"En cada combinación de control se «simulan» distintos ruidos que pueden ocurrir.")
    D.sec(2, "6.1", "Ejemplo del libro: color de un pigmento")
    D.p(r"Un grupo de mejora quería reducir la variación del color de un pigmento (GV p. 302–303, ejemplo 9.4). Se identificaron seis factores de control y tres de ruido, cada uno con dos niveles (tabla 9.1 de GV): ")
    D.tab("Factores del ejemplo del pigmento",
          ["Control", "Ruido"],
          [["A: tiempo de carga de materiales", "K: calidad de la sal"],
           ["B: tiempo de amasado", "L: aspecto de la resina"],
           ["C: exceso de sal", "M: temperatura del agua para enfriar"],
           ["D: temperatura de amasado", ""], ["E: orden de introducción de materiales", ""], ["F: velocidad de amasado", ""]],
          "GV p. 303, tabla 9.1.", left_all=True)
    D.p(r"Arreglo interno: L8 para los seis controles (fracción $2^{6-3}_{III}$, GV p. 307). Arreglo externo: L4 para los tres ruidos, cambiando el nivel «1» por «2» y «2» por «1» (GV p. 304). "
        r"Resultado: 8 × 4 = 32 corridas. Para cada fila del interno se calculan media, desviación estándar y la razón señal/ruido nominal tipo II, $-10\log_{10}(S^2)$ (GV p. 303). "
        r"La respuesta es de tipo «nominal es lo mejor», con objetivo 23 (GV p. 310).")
    D.fig("arreglos", "Diseño con arreglos interno (L8) y externo (L4) del ejemplo del pigmento, con sus resúmenes por fila.",
          "GV p. 303, figura 9.4 (cifras copiadas literalmente; el color de la celda solo ayuda a leer).")
    D.sec(2, "6.2", "¿Cómo se analizó?")
    D.p(r"El análisis es la <b>optimización en dos pasos</b> (GV p. 309): (1) se buscan los controles con efecto sobre la razón $S/R$ y con sus niveles se maximiza $S/R$; "
        r"(2) se analiza la media $\bar y$; los factores que solo afectan la media son factores de ajuste. En el pigmento (GV p. 310):")
    D.ul([r"<b>Paso 1.</b> Sobre $S/R=-10\log(S^2)$ destacan $A$ y $D$ (gráfica de efectos, figura 9.8). Para maximizar la robustez: $A$ en nivel alto y $D$ en nivel bajo ($A=2$, $D=1$), que corresponden a las filas 5 y 7 del interno, donde se observa la menor variación: $S=4{,}43$ y $S=4{,}42$.",
          r"<b>Paso 2.</b> Sobre la media destacan $B$ y $D$ (figura 9.9). $B$ afecta la media pero no la $S/R$, así que sirve de factor de ajuste; como el objetivo es 23, conviene el nivel alto de $B$.",
          r"<b>Solución propuesta:</b> $(A=2,\;B=2,\;C=\$,\;D=1,\;E=\$,\;F=\$)$, donde <span>$</span> significa que el nivel es indiferente y se elige el más económico."])
    D.p(r"Hipótesis de cada término en estos ANOVA: $H_0$: el efecto del factor es cero; $H_A$: el efecto del factor es distinto de cero. La tabla 9.3 del libro muestra «los mejores ANOVA» (modelos reducidos a los factores activos):")
    D.tab("ANOVA reducido de la razón S/R y de la media, ejemplo del pigmento",
          ["Respuesta", "SV", "SS", "DF", "MS", "F0", "P-Value"],
          [["S/R = −10 log S²", "A", "49,4", "1", "49,4", "16,6", "0,0103"],
           ["", "D", "37,6", "1", "37,6", "12,23", "0,0173"],
           ["", "Error", "15,4", "5", "3,08", "", ""],
           ["", "Total (corr.)", "102,4", "7", "", "", ""],
           ["Media", "B", "103,3", "1", "103,3", "14,46", "0,0126"],
           ["", "D", "118,2", "1", "118,2", "16,54", "0,0097"],
           ["", "Error", "35,7", "5", "7,15", "", ""],
           ["", "Total (corr.)", "257,2", "7", "", "", ""]],
          "GV p. 311, tabla 9.3 (SS = «suma de C.», DF = «GI»). El F0 = 16,6 de A es una errata probable del libro: recalculado con los 32 datos de la figura 9.4 da F0 = 16,06 (49,40/3,076), que es el que corresponde al P = 0,0103 impreso (recálculo de esta guía). S/R: $R^2=84{,}98\\,\\%$, $R^2$ ajustado $=78{,}97\\,\\%$. Media: $R^2=86{,}11\\,\\%$, $R^2$ ajustado $=80{,}56\\,\\%$.",
          tot=(3, 7), cls="", first_left=True)
    D.p(r"Fíjate en que $D$ aparece en las dos tablas: afecta a la vez la media y la variabilidad (clase I de la sección 2.3), y por eso hace falta un factor puramente de ajuste ($B$) para centrar sin tocar la dispersión.")
    D.sec(2, "6.3", "¿Qué tan grandes se vuelven estos diseños y qué alternativas hay?")
    D.ul([r"GV (p. 307, figura 9.7) muestra un L8 interno (7 controles) con un L9 externo (4 ruidos): <b>72 corridas</b>. «Una desventaja… es que requiere una cantidad grande de corridas, aun utilizando los arreglos ortogonales más pequeños.»",
          r"M (§11-7.1, tabla 11-22; el mismo ejemplo de Byrne y Taguchi que GV propone en su ejercicio 18, pp. 313–314): conector elastomérico en tubo de nylon; controles $A$–$D$ a tres niveles en un $3^{4-2}$ (9 corridas) y ruidos $E,F,G$ a dos niveles en un $2^3$ (8 corridas); $9\times8=72$ observaciones.",
          r"Alternativa citada por GV (p. 307, Grize 1995): factoriales completos o fraccionados clásicos que traten los ruidos como factores más, cuidando que el diseño permita estudiar la interacción entre unos y otros. Es el enfoque combinado de la sección 8.",
          r"Ventajas que GV reconoce al diseño robusto frente al clásico (pp. 310–312): introduce la idea de robustez; busca minimizar la varianza y llevar la media al objetivo (el clásico suele ignorar la varianza); "
          r"reconoce que el diseño del producto y del proceso es donde el diseño de experimentos rinde más; y el arreglo interno y externo mete el ruido en cada combinación de control, suponiendo que para fines experimentales los ruidos serán controlables."])
    D.box("rec", "Las fuentes difieren",
          r"GV presenta el arreglo interno y externo como <i>el</i> diseño propuesto por Taguchi, con sus ventajas, y menciona de pasada la desventaja del tamaño. M es más severo: tres críticas (tamaño, resolución III del interior, razones señal/ruido) y concluye que "
          r"la filosofía de ingeniería y el objetivo del diseño paramétrico robusto «son sólidos», pero la estrategia experimental y el análisis tienen «fallas de fondo» (M §11-7.1). "
          r"<b>Lo que sí aporta el arreglo cruzado</b>, reconoce M, es información sobre las interacciones control × ruido.")


def s7(D):
    D.sec(1, "7", "¿Qué es la razón señal/ruido y cuándo conviene o no usarla?")
    D.p(r"Para analizar el diseño interno y externo, Taguchi propone un estadístico de desempeño llamado <b>razón señal/ruido</b> (<i>signal to noise ratio</i>, $S/R$), que se calcula en cada combinación de los controles "
        r"(cada fila del arreglo interno) y se analiza como cualquier respuesta. La combinación más robusta es la que <b>maximiza</b> $S/R$ (GV p. 307).")
    D.sec(2, "7.1", "¿Cuáles son las fórmulas?")
    D.tab("Razones señal/ruido según el tipo de característica de calidad",
          ["Tipo de característica", "Razón señal/ruido", "En palabras"],
          [["Más pequeña es mejor", r"$-10\log\!\left[\dfrac1n\sum_{i=1}^n Y_i^2\right]$", "Penaliza cuadrados grandes: crece cuando todos los $Y_i$ son pequeños."],
           ["Más grande es mejor", r"$-10\log\!\left[\dfrac1n\sum_{i=1}^n \dfrac1{Y_i^2}\right]$", "Penaliza valores cercanos a cero: crece cuando todos los $Y_i$ son grandes."],
           ["Nominal es lo mejor (tipo I)", r"$10\log\!\left(\dfrac{\bar Y^2}{S^2}\right)$", "Cociente entre la media al cuadrado y la varianza: pide media grande respecto de la dispersión."],
           ["Nominal es lo mejor (tipo II)", r"$-10\log\left(S^2\right)$", "Solo mira la varianza: crece cuando la dispersión baja."],
           ["Proporción de defectuosos", r"$-10\log\!\left(\dfrac{p}{1-p}\right)$", "Crece cuando la proporción $p$ de defectuosos baja."]],
          "GV p. 308, tabla 9.2 ($\\log$ en base 10; $n$ = número de observaciones del arreglo externo en esa fila; $\\bar Y$ y $S$ = media y desviación estándar de esas observaciones).",
          left_all=True)
    D.p(r"¿Por qué el logaritmo, el 10 y el signo? Según GV (p. 308): el logaritmo busca que los efectos de los controles sean <b>aditivos</b>, es decir, minimizar la posibilidad de interacción entre ellos; "
        r"el 10 sirve para trabajar en una escala más grande; y el signo se elige para que el problema <b>siempre</b> sea maximizar.")
    D.sec(2, "7.2", "¿Cuál usar para una respuesta nominal?")
    D.ul([r"<b>Tipo I:</b> respuestas no negativas, de cero a infinito, con valor objetivo distinto de cero y varianza cero cuando la respuesta es cero; también cuando la media y la desviación estándar tienen relación lineal (GV pp. 308–309, citando a Fowlkes y Creveling, 1995).",
          r"<b>Tipo II:</b> respuestas que pueden ser positivas o negativas y donde el cero puede ser el nominal; también cuando la media y la desviación son independientes (GV p. 309).",
          r"<b>Cómo saber qué relación hay:</b> un diagrama de dispersión de los puntos $(\bar Y_i, S_i)$ de las filas del interno. Si caen en una banda horizontal, media y desviación son independientes; si muestran relación lineal u otra, son dependientes (GV p. 309)."])
    D.sec(2, "7.3", "¿Por qué la razón señal/ruido tiene mala fama?")
    D.p(r"Los estadísticos señal/ruido son de lo que más polémica generó (GV p. 309, citando a Box, 1988): se llegó a demostrar que ofrecen resultados subóptimos porque <b>confunden el efecto sobre la media con el efecto sobre la variabilidad</b>. "
        r"M (§11-7.1) lo recoge como tercera crítica: maximizar la $S/R$ no garantiza minimizar la variabilidad. Alternativas citadas por GV (p. 309): transformar los datos para que media y variabilidad sean independientes y analizarlas por separado (Nair y Pregibon, 1986); "
        r"o usar con cualquier respuesta continua el estadístico nominal tipo II, $-10\log(S^2)$ (con una segunda lectura de los resultados, para protegerse de una solución subóptima; Logothetis y Wynn, 1994).")
    D.box("ded", "Deducción propia",
          r"Álgebra: $10\log(\bar Y^2/S^2)=20\log(\bar Y/S)$, es decir, la $S/R$ nominal tipo I depende solo del cociente $\bar Y/S$ (el inverso del coeficiente de variación). "
          r"Un proceso con la misma dispersión relativa tiene la misma $S/R$ aunque su dispersión absoluta sea mayor.")
    D.tab("Por qué la S/R tipo I puede engañar: dos «procesos» con las cifras de calculos.txt (bloque 2)",
          ["Proceso", "Media", "Desviación estándar", "$10\\log(\\bar Y^2/S^2)$"],
          [["P", "100", "5", "26,02"], ["Q", "200", "8", "27,96"]],
          "cifras copiadas de calculos.txt, bloque 2 (ejemplo numérico de esta guía, sin datos reales).", cls="")
    D.p(r"Q tiene la <b>mayor</b> desviación estándar (8 frente a 5) y, sin embargo, la <b>mayor</b> $S/R$: la razón premia que la media sea más grande respecto de la dispersión, no que la dispersión baje. "
        r"Si el objetivo fuera, por ejemplo, 100, Q estaría lejos del objetivo y con más dispersión absoluta; el índice igual lo elegiría. Eso es «confundir localización con dispersión». "
        r"En la sección 10 aparece un caso afín con el ejemplo del adhesivo.")
    D.box("clave", "Qué conviene llevarse",
          r"Usa la razón señal/ruido como <b>un resumen más</b>, no como el árbitro: GV (p. 309) recomienda repetir el análisis con $-10\log(S^2)$ y mirar con detenimiento las dos soluciones si difieren. "
          r"Mirar siempre la media y la desviación estándar por separado es la defensa más barata.")


def s8(D):
    D.sec(1, "8", "¿Cómo se hace con superficie de respuesta: arreglo combinado, media y varianza?")
    D.p(r"Es el segundo enfoque de M (§11-7.2). En lugar de dos arreglos cruzados, se ajusta <b>un único modelo de respuesta</b> que incluye factores de control, factores de ruido y sus interacciones, "
        r"y de él se derivan un modelo para la media y otro para la varianza. Controles y ruidos van en <b>un solo diseño</b> (factorial, fraccionado, central compuesto…): el <b>arreglo combinado</b>.")
    D.sec(2, "8.1", "¿Cómo es el modelo de respuesta?")
    D.p(r"Con dos controles y un ruido, en variables codificadas (M ec. 11-28):")
    D.eq(r"y=\beta_0+\beta_1x_1+\beta_2x_2+\beta_{12}x_1x_2+\gamma_1z_1+\delta_{11}x_1z_1+\delta_{21}x_2z_1+\varepsilon")
    D.p(r"Aquí $\beta$ son los coeficientes de los controles (y su interacción), $\gamma_1$ es el efecto principal del ruido y $\delta_{11},\delta_{21}$ son las <b>interacciones control × ruido</b>. "
        r"Si $\delta_{11}=\delta_{21}=0$ no hay problema de diseño robusto (M §11-7.2).")
    D.sec(2, "8.2", "¿De dónde salen los modelos de media y de varianza?")
    D.p(r"Supuesto de M: los ruidos $z$ son variables aleatorias (aunque se fijen en el experimento), codificadas con $E(z)=0$, $V(z)=\sigma_z^2$, sin covarianza entre ellos ni con $\varepsilon$. Tomando esperanza respecto de $z_1$ y $\varepsilon$:")
    D.eq(r"E_z(y)=\beta_0+\beta_1x_1+\beta_2x_2+\beta_{12}x_1x_2")
    D.p(r"(el término del ruido tiene esperanza cero). Para la varianza, M usa transmisión del error: expande $y$ en serie de Taylor de primer orden alrededor de $z_1=0$, "
        r"$y\cong\beta_0+\beta_1x_1+\beta_2x_2+\beta_{12}x_1x_2+(\gamma_1+\delta_{11}x_1+\delta_{21}x_2)z_1+R+\varepsilon$, desprecia el residuo $R$ y aplica varianza:")
    D.eq(r"V_z(y)=\sigma_z^2\,\left(\gamma_1+\delta_{11}x_1+\delta_{21}x_2\right)^2+\sigma^2")
    D.p(r"En palabras: <b>la varianza transmitida es el cuadrado de la pendiente del modelo en la dirección del ruido, multiplicado por la varianza del ruido, más la varianza del error</b>. M (§11-7.2) destaca cuatro cosas: "
        r"(1) ambos modelos contienen <i>solo variables controlables</i>, de modo que se puede fijar $x$ para centrar la media y minimizar la variabilidad; "
        r"(2) el modelo de varianza lleva los coeficientes de interacción control × ruido: por ahí actúa el ruido; (3) es cuadrático en los controles; "
        r"(4) salvo $\sigma^2$, es el cuadrado de la pendiente del ruido.")
    D.p(r"Generalización para $k$ controles y $r$ ruidos (M ecs. 11-29 a 11-31): $y(\mathbf x,\mathbf z)=f(\mathbf x)+h(\mathbf x,\mathbf z)+\varepsilon$ con $h(\mathbf x,\mathbf z)=\sum_{i=1}^{r}\gamma_iz_i+\sum_{i=1}^{k}\sum_{j=1}^{r}\delta_{ij}x_iz_j$; entonces")
    D.eq(r"E_z[y(\mathbf x,\mathbf z)]=f(\mathbf x),\qquad V_z[y(\mathbf x,\mathbf z)]=\sigma_z^2\sum_{i=1}^{r}\left[\frac{\partial y(\mathbf x,\mathbf z)}{\partial z_i}\right]^2+\sigma^2")
    D.p(r"La <b>POE</b> (<i>propagation of error</i>) es la raíz cuadrada del modelo de varianza: la desviación estándar transmitida a la respuesta como función de los controles; Design-Expert la grafica (M §11-7.2).")
    D.sec(2, "8.3", "¿Qué supone la varianza del ruido y cuándo vale 1?")
    D.p(r"M (§11-7.2, procedimiento operativo): $\sigma_z^2$ debe conocerse o suponerse; si los niveles $\pm1$ del ruido se fijaron a $\pm1$ desviación estándar, $\sigma_z^2=1$. "
        r"En la práctica se sustituyen los coeficientes por sus estimaciones de mínimos cuadrados y $\sigma^2$ por el cuadrado medio de los residuales.")
    D.box("ded", "Deducción propia",
          r"Cuando el ruido solo toma los valores $+1$ y $-1$ (dos niveles), con probabilidad $p$ de estar en $+1$: $E(z)=2p-1$ y $V(z)=4p(1-p)$. "
          r"Entonces $E(z)=0$ y $\sigma_z^2=1$ <b>solo si ambos niveles son igual de frecuentes</b> ($p=\tfrac12$); si no, la media y la varianza cambian y los modelos de media y de varianza de arriba dejan de ser exactos. "
          r"Además, $\sigma_z^2$ solo escala el término de pendiente: no cambia en qué $x$ la pendiente se anula, pero sí cuánto pesa ese término frente a $\sigma^2$. "
          r"<b>Pregunta práctica:</b> ¿qué tan frecuente es cada nivel del ruido en operación real? Es un supuesto que hay que declarar.")
    D.sec(2, "8.4", "¿Y cómo se optimiza?")
    D.p(r"M (§11-7.2): optimizar <b>simultáneamente</b> media y varianza con los métodos de respuestas múltiples de §11-3.4: superposición de contornos, optimización restringida y funciones de deseabilidad.")
    D.ul([r"<b>Superposición de contornos:</b> se dibujan los contornos límite de cada respuesta y se mira la región factible. Funciona con pocas variables.",
          r"<b>Optimización restringida:</b> por ejemplo, minimizar $V_z$ sujeto a $E_z(y)$ igual al objetivo (programación no lineal).",
          r"<b>Deseabilidad (Derringer y Suich):</b> cada respuesta se vuelve una deseabilidad individual $0\le d_i\le1$ ($1$ en el objetivo, $0$ fuera de lo aceptable) y se maximiza $D=(d_1d_2\cdots d_m)^{1/m}$. Con objetivo $T$, límites $L$ y $U$ y ponderaciones $r$ (M §11-3.4, pág. 452 y ecs. 11-11 a 11-13):"])
    D.eq(r"d=\begin{cases}0&y<L\\[2pt]\left(\dfrac{y-L}{T-L}\right)^{r}&L\le y\le T\\[6pt]1&y>T\end{cases}\quad(\text{máximo})\qquad d=\begin{cases}1&y<T\\[2pt]\left(\dfrac{U-y}{U-T}\right)^{r}&T\le y\le U\\[6pt]0&y>U\end{cases}\quad(\text{mínimo})")
    D.p(r"Para valor nominal se usan las dos ramas con exponentes $r_1$ y $r_2$ (ec. 11-13). $r=1$ es lineal, $r\gt 1$ da más importancia a estar cerca del objetivo y $0\lt r\lt 1$, menos. "
        r"En un problema robusto las respuestas que se combinan son típicamente <i>la media estimada</i> (objetivo nominal) y <i>la POE</i> (objetivo mínimo).")
    D.sec(2, "8.5", "¿Combinado o cruzado: realmente el combinado ahorra corridas?")
    D.p(r"M (reglas prácticas del §11-7): preferir arreglos combinados a los cruzados porque requieren menos corridas y permiten estimar interacciones control × control. "
        r"Pero el ahorro depende del caso. En un cruzado las corridas se <b>multiplican</b> (interno × externo: 72 en el ejemplo de la sección 6.3); en un combinado el ruido es un factor más de una sola fracción.")
    D.p(r"<b>Con un solo ruido a dos niveles y cinco controles el ahorro desaparece:</b> el cruzado $2^{5-1}_V\times T$ (16 corridas de control, cada una en los 2 niveles del ruido) y el combinado $2^{6-1}_{VI}$ (con $T$ como sexto factor) cuestan <b>ambos 32 corridas</b>. "
        r"La crítica del tamaño no aplica ahí. Lo que cambia es la estructura de alias:")
    D.tab("Alias de cuatro efectos en las dos opciones de 32 corridas (cinco controles $A$–$E$ y un ruido $T$)",
          ["Efecto", "Cruzado $2^{5-1}_V\\times T$, $I=ABCDE$", "Combinado $2^{6-1}_{VI}$, $I=ABCDET$"],
          [["$A$ (un control)", "$BCDE$", "$BCDET$"],
           ["$AB$ (control × control)", "$CDE$", "$CDET$"],
           ["$T$ (el ruido)", "$ABCDET$", "$ABCDE$"],
           ["$AT$ (control × ruido)", "$BCDET$", "$BCDE$"],
           ["Resolución", "V (palabra más corta: $ABCDE$)", "VI (palabra única: $ABCDET$)"]],
          "deducción propia a partir de $I=ABCDE$ (Tabla XII(d) del apéndice de M, págs. 663–679) y $I=ABCDEF$ (Tabla XII(g)) con $F\\equiv T$.", left_all=True)
    D.box("ded", "Deducción propia",
          r"En ambos diseños todo efecto de interés queda aliado con interacciones de 3 o más factores. El combinado mejora a los controles ($AB$ se aliaría con una interacción de 4 factores en vez de una de 3) "
          r"y empeora un poco al ruido ($T$ y $AT$ se aliarían con ABCDE y BCDE en vez de con interacciones de 6 y 5 factores). Ninguno es «el correcto»: depende de qué interacciones pesen más. "
          r"Con menos corridas el costo es el alias: p. ej., en el $2^{6-2}_{IV}$ ($I=ABCE=BCDF=ADEF$, Tabla XII(f)), si se asignan $E$ y $F$ al ruido (elección nuestra para ilustrar), "
          r"la cadena $AE=BC=DF$ mezcla una interacción control × ruido ($AE$) con una control × control ($BC$) y con otra control × ruido ($DF$).")


def s9(D):
    D.sec(1, "9", "¿Cómo se ve todo esto en el ejemplo 11-6 de Montgomery?")
    D.p(r"M (§11-7.2, ejemplo 11-6) reinterpreta el ejemplo 6-2: un $2^4$ no replicado de rapidez de filtración en planta piloto. Se supone que la temperatura ($A$) es difícil de controlar a escala completa, "
        r"así que se toma como <b>ruido</b> $z_1$; presión ($B$), concentración ($C$, $x_2$) y velocidad de agitación ($D$, $x_3$) son controles. Es un <b>arreglo combinado</b>. "
        r"Con los efectos $A=21{,}625$, $C=9{,}875$, $D=14{,}625$, $AC=-18{,}125$, $AD=16{,}625$ (coeficiente = efecto/2), el modelo ajustado es:")
    D.eq(r"\hat y(\mathbf x,z_1)=70{,}06+10{,}81\,z_1+4{,}94\,x_2+7{,}31\,x_3-9{,}06\,x_2z_1+8{,}31\,x_3z_1")
    D.p(r"Modelo de la media: $E_z[y]=70{,}06+4{,}94x_2+7{,}31x_3$. Modelo de la varianza (con $\sigma_z^2=1$, es decir, niveles del ruido a $\pm1$ desviación estándar, y $\hat\sigma^2=19{,}51$, el cuadrado medio residual):")
    D.eq(r"V_z[y]=(10{,}81-9{,}06\,x_2+8{,}31\,x_3)^2+19{,}51")
    D.p(r"Observa los dos coeficientes de interacción, $-9{,}06$ y $8{,}31$: son los que permiten que la pendiente del ruido cambie con $x_2$ y $x_3$. Evaluando los modelos impresos en algunos puntos (recálculo de esta guía):")
    D.tab("Media, pendiente del ruido y desviación transmitida (POE) del ejemplo 11-6",
          ["$x_2$", "$x_3$", "Media", "Pendiente $z_1$", "$V_z$", "POE"],
          [["0", "0", "70,06", "+10,81", "136,37", "11,68"],
           ["+1", "0", "75,00", "+1,75", "22,57", "4,75"],
           ["+1", "−0,211", "73,46", "+0,00", "19,51", "4,42"],
           ["+1", "+1", "82,31", "+10,06", "120,71", "10,99"],
           ["−1", "+1", "72,43", "+28,18", "813,62", "28,52"],
           ["−1", "−1", "57,81", "+11,56", "153,14", "12,38"],
           ["+1", "−1", "67,69", "−6,56", "62,54", "7,91"],
           ["0", "−1", "62,75", "+2,50", "25,76", "5,08"]],
          "calculos.txt, bloque 1 (recálculo con los coeficientes impresos). La constante del modelo de varianza se recalcula como 136,37; el libro imprime 136,42: diferencia de redondeo de coeficientes.",
          res=(1,), cls="")
    D.fig("c116", "Contornos de la media estimada y de la POE del ejemplo 11-6; el área rosada cumple media ≥ 75 y POE ≤ 5,5; el punto rojo es $x_2=+1$, $x_3=0$ (media 75,00; POE 4,75).",
          "modelos impresos de M §11-7.2 evaluados en una malla (cálculo de esta guía). Región factible: la región de M (media ≥ 75 y POE ≤ 5,5), aquí en las variables codificadas $x_2$ y $x_3$.")
    D.p(r"Lectura: la media crece con concentración y agitación; la POE va de unos 4,4 a unos 28,5 y es menor con concentración alta y agitación baja. El objetivo es media ≈ 75 con la mínima variabilidad: "
        r"<b>concentración en el nivel alto y velocidad de agitación cerca del nivel intermedio</b> (región con $\hat y\ge75$ y POE ≤ 5,5; M §11-7.2). "
        r"Fíjate en el compromiso que muestra la tabla: la pendiente se anula en $x_3=-0{,}211$ (POE 4,42), pero ahí la media es 73,46, por debajo de 75. Reducir la variabilidad y centrar la media tiran en direcciones algo distintas, "
        r"y ese es el tipo de decisión que resuelven las funciones de deseabilidad o el método de contornos.")
    D.box("rec", "Mención del ejemplo 11-7 y una duda de exactitud",
          r"M (§11-7.2, ejemplo 11-7) trata semiconductores con dos controles, tres ruidos y un modelo de segundo orden en un arreglo combinado de 23 corridas (variante de un DCC de 5 factores con porción cúbica $2^{5-1}$, axiales solo en los controles y 3 puntos centrales). "
          r"La ficha de este repositorio señala una <b>duda de exactitud</b> (pág. 497): al aplicar la ec. 11-31 a los coeficientes impresos, los términos cuadráticos puros coinciden (7,52 y 8,52), pero los términos lineales y el cruzado salen al doble de lo impreso "
          r"($6{,}40x_1$, $24{,}91x_2$ y $4{,}42x_1x_2$); el modelo de varianza impreso parece omitir el factor 2 de los dobles productos. Esta guía no lo ha contrastado con el libro (el PDF es un escaneo que no está en el repositorio): "
          r"si lo usas, valida con software y espera los valores duplicados.")


def p_(txt):
    """P-valor con exponente en la notación de calculos.txt (p. ej. 2.669e-05 → 2,669 × 10⁻⁵)."""
    if "e" in txt:
        m, e = txt.split("e")
        return f"{m.replace('.', ',')} × 10<sup>{int(e)}</sup>".replace("-", "−")
    return txt.replace(".", ",")


def s10(D):
    D.sec(1, "10", "¿Cómo se ve un diseño robusto completo, de principio a fin? El ejemplo del adhesivo")
    D.box("aviso", "Aviso",
          r"<b>Datos construidos para esta guía; se eligió una realización clara.</b> No son mediciones. Sirven para ver cada paso con números que se pueden reproducir (calculos.txt, bloque 4). "
          r"Que el análisis «encuentre» la interacción no prueba nada sobre un caso real: en datos reales no está garantizado que exista.")
    D.sec(2, "10.1", "¿Cuál es el problema y cómo se diseñó?")
    D.p(r"Se quiere una unión adhesiva con resistencia de <b>50 N</b> (objetivo nominal). Factores de dos niveles: $A$ = temperatura de curado y $B$ = presión (<b>controles</b>) y $Z$ = humedad ambiental (<b>ruido</b>: varía en la planta, pero en el laboratorio se puede fijar). "
        r"Diseño: $2^3$ con 2 réplicas (16 corridas), un arreglo <b>combinado</b>. Niveles codificados $-1/+1$; $Z=-1$ humedad baja y $Z=+1$ humedad alta, igual de frecuentes (supuesto para $\sigma_z^2=1$).")
    D.tab("Datos del ejemplo del adhesivo (resistencia, N)",
          ["$A$", "$B$", "$Z$", "Réplica 1", "Réplica 2"],
          [["−1", "−1", "−1", "35,3", "35,4"], ["+1", "−1", "−1", "47,3", "47,2"], ["−1", "+1", "−1", "39,6", "41,3"], ["+1", "+1", "−1", "50,0", "52,5"],
           ["−1", "−1", "+1", "52,1", "49,5"], ["+1", "−1", "+1", "50,5", "48,1"], ["−1", "+1", "+1", "54,5", "55,4"], ["+1", "+1", "+1", "55,0", "54,0"]],
          "calculos.txt, bloque 4 (datos construidos). Media global 47,9812.", cls="ch")
    D.sec(2, "10.2", "¿Qué dice el ANOVA?")
    D.p(r"Para cada término: $H_0$: el efecto es cero; $H_A$: el efecto es distinto de cero. Para el término que importa, $AZ$: $H_0$: $\delta_{AZ}=0$ (la pendiente de la humedad es la misma con cualquier temperatura); "
        r"$H_A$: $\delta_{AZ}\neq0$ (la temperatura cambia cuánto afecta la humedad).")
    filas = [["A", "5,1875", "107,6406", "1", "107,6406", "73,32", "2.669e-05"], ["B", "4,6125", "85,1006", "1", "85,1006", "57,97", "6.226e-05"],
             ["Z", "8,8125", "310,6406", "1", "310,6406", "211,59", "4.889e-07"], ["AB", "−0,0125", "0,0006", "1", "0,0006", "0,00", "0.984"],
             ["AZ", "−6,1625", "151,9056", "1", "151,9056", "103,47", "7.472e-06"], ["BZ", "0,0625", "0,0156", "1", "0,0156", "0,01", "0.9204"],
             ["ABZ", "0,5375", "1,1556", "1", "1,1556", "0,79", "0.4009"]]
    rows = [r[:6] + [p_(r[6])] for r in filas]
    rows += [["Error", "", "11,7450", "8", "1,4681", "", ""], ["Total", "", "668,2044", "15", "", "", ""]]
    D.tab("ANOVA del modelo completo del ejemplo del adhesivo",
          ["SV", "Efecto", "SS", "DF", "MS", "F0", "P-Value"], rows, "calculos.txt, bloque 4.", tot=(8,), res=(4,))
    D.p(r"Son activos $A$, $B$, $Z$ y, sobre todo para esta guía, <b>$AZ$</b> ($F_0=103{,}47$; $P=7{,}472\times10^{-6}$): hay interacción control × ruido, así que <b>hay un problema de diseño robusto con solución</b>. "
        r"No lo son $AB$ ($P=0{,}984$), $BZ$ ($P=0{,}9204$) ni $ABZ$ ($P=0{,}4009$). Fíjate en que $B$ no interactúa con el ruido: $B$ se comportará como factor de ajuste, y $A$ como factor de clase I (mueve la media y también la dispersión, vía $AZ$).")
    D.sec(2, "10.3", "¿Cuál es el modelo reducido y se cumplen los supuestos?")
    D.p(r"Se conservan los términos activos: $A$, $B$, $Z$, $AZ$ (más la constante). Coeficientes (calculos.txt, bloque 4; coeficiente = efecto/2):")
    D.eq(r"\hat y=47{,}9813+2{,}5937\,A+2{,}3063\,B+4{,}4062\,Z-3{,}0812\,AZ")
    D.p(r"Cuadrado medio del error del reducido: $MSE=1{,}1743$ con 11 grados de libertad; $R^2=0{,}9807$.")
    D.tab("Verificación de supuestos del ejemplo del adhesivo",
          ["Supuesto", "Prueba", "Estadístico", "P-Value", "Lectura"],
          [["Normalidad (modelo completo)", "Shapiro–Wilk de residuos", "W = 0,9354", "0,2966", "No hay evidencia contra la normalidad"],
           ["Normalidad (modelo reducido)", "Shapiro–Wilk de residuos", "W = 0,9653", "0,7576", "No hay evidencia contra la normalidad"],
           ["Varianza constante por $A$", "Levene (mediana) sobre residuos", "0,0699", "0,7953", "No hay evidencia contra la homogeneidad"],
           ["Varianza constante por $B$", "Levene (mediana) sobre residuos", "0,0", "1,0", "No hay evidencia contra la homogeneidad"],
           ["Varianza constante por $Z$", "Levene (mediana) sobre residuos", "0,6469", "0,4347", "No hay evidencia contra la homogeneidad"],
           ["Adecuación del reducido", "Falta de ajuste (SS 1,1719; DF 3)", "F0 = 0,266", "0,8481", "El reducido no pierde información relevante"]],
          "calculos.txt, bloque 4. Prueba gráfica en la figura siguiente.", left_all=True)
    D.fig("adh_res", "Residuos del modelo reducido del adhesivo: contra valores ajustados y gráfica de probabilidad normal.",
          "residuos recalculados con los datos de calculos.txt, bloque 4 (modelo reducido de 5 coeficientes).")
    D.p(r"Lectura: sin patrones evidentes en los residuos y con pruebas que no rechazan, no hay motivo para dudar del modelo. Recuerda que con 16 observaciones las pruebas tienen poca potencia; la gráfica complementa, no reemplaza. "
        r"El supuesto de varianza constante pesa aquí doblemente: $\hat\sigma^2=MSE$ entra en el modelo de varianza de la sección 8.")
    D.sec(2, "10.4", "¿Qué muestra la gráfica de interacción A×Z?")
    D.fig("adh_int", "Interacción $A\\times Z$ del adhesivo: medias observadas (puntos, promediando $B$ y réplicas) y rectas del modelo reducido ($B=0$).",
          "datos y coeficientes de calculos.txt, bloque 4 (medias de celda recalculadas para dibujar).", ancho=70)
    D.p(r"Con $A=-1$ (temperatura baja) la resistencia sube con la humedad con pendiente $+7{,}49$; con $A=+1$ sube solo $+1{,}33$. Las rectas casi se juntan en $Z=+1$ y se abren en $Z=-1$: no son paralelas. "
        r"<b>Con $A=+1$ la resistencia casi no depende de la humedad.</b>")
    D.sec(2, "10.5", "¿Cuáles son los modelos de media y de varianza?")
    D.eq(r"E_z(y)=47{,}9813+2{,}5937\,A+2{,}3063\,B,\qquad V_z(y)=\sigma_z^2\,(4{,}4062-3{,}0812\,A)^2+\sigma^2,\ \ \sigma_z^2=1,\ \hat\sigma^2=1{,}1743")
    D.p(r"La <b>pendiente de $Z$</b> es $4{,}4062-3{,}0812A$: vale $+7{,}49$ en $A=-1$ y $+1{,}33$ en $A=+1$. $B$ no aparece en la varianza, es decir, <b>no afecta la dispersión</b> y es el factor de ajuste (clase III). "
        r"Para evaluar opciones (calculos.txt, bloque 4; $E[L]/k=V+(\text{media}-50)^2$):")
    D.tab("Candidatos en el espacio de control: media, pendiente, desviación transmitida y pérdida esperada",
          ["$A$", "$B$", "Media", "Pendiente $Z$", "$V$", "sd", "$E[L]/k$"],
          [["−1,00", "−1,000", "43,08", "+7,49", "57,24", "7,57", "105,11"],
           ["−1,00", "+1,000", "47,69", "+7,49", "57,24", "7,57", "62,56"],
           ["0,00", "0,000", "47,98", "+4,41", "20,59", "4,54", "24,66"],
           ["+1,00", "−1,000", "48,27", "+1,33", "2,93", "1,71", "5,93"],
           ["+1,00", "+1,000", "52,88", "+1,33", "2,93", "1,71", "11,23"],
           ["+1,00", "−0,249", "50,00", "+1,33", "2,93", "1,71", "2,93"]],
          "calculos.txt, bloque 4.", res=(5,), cls="")
    D.fig("adh_cont", "Contornos de la media estimada y de la desviación transmitida por $Z$ en el plano de los controles $A$ y $B$ (la zona gris es la región no explorada, $A\\gt 1$; el punto rojo es $A=1$, $B=-0{,}249$, media 50,00).",
          "modelo reducido de calculos.txt, bloque 4 evaluado en una malla; $\\hat\\sigma^2=1{,}1743$, $\\sigma_z^2=1$.")
    D.sec(2, "10.6", "¿Cuál es el óptimo, en dos pasos?")
    D.ul([r"<b>Paso 1: robustez.</b> $A=+1$ reduce la pendiente de $Z$ de $+7{,}49$ a $+1{,}33$. La desviación transmitida baja de $7{,}57$ a $1{,}71$ N. Las curvas de desviación de la figura son verticales: solo dependen de $A$.",
          r"<b>Paso 2: ajuste de la media.</b> $B$ no afecta la varianza y sí la media, así que se usa para centrar: $B=-0{,}249$ da una media estimada de $50{,}00$ N, con $E[L]/k=2{,}93$ (el menor de la tabla).",
          r"<b>Advertencia: no extrapolar.</b> $A=1{,}43$ anularía la pendiente de $Z$, pero está <b>fuera de la región experimental</b> ($A\le1$): el modelo no tiene datos ahí y no se puede confiar en él. Con la información disponible, la mejor opción dentro de la región es $A=+1$."], ordered=True)
    D.p(r"Un último paso que no hay que omitir: <b>corridas de confirmación</b> en el óptimo propuesto (M, cap. 1, §1-4: realizar corridas de seguimiento y pruebas de confirmación).")
    D.sec(2, "10.7", "¿Qué se ve si lo miro como arreglo cruzado, con media, desviación estándar y razón señal/ruido?")
    D.p(r"Los mismos 16 datos pueden leerse como un arreglo cruzado: cada «receta» ($A$, $B$) se corre con 2 réplicas en cada nivel de $Z$ (4 observaciones por receta). Se resume cada receta con su media, su desviación estándar $s$ y $SN_T=10\log(\bar y^2/s^2)$ (calculos.txt, bloque 4):")
    D.tab("El adhesivo como arreglo cruzado: resumen por receta",
          ["$A$", "$B$", "Observaciones", "$\\bar y$", "$s$", "$SN_T$", "Media con $Z$ bajo", "Media con $Z$ alto"],
          [["−1", "−1", "35,3; 52,1; 35,4; 49,5", "43,08", "8,983", "13,62", "35,35", "50,80"],
           ["−1", "+1", "39,6; 54,5; 41,3; 55,4", "47,70", "8,408", "15,08", "40,45", "54,95"],
           ["+1", "−1", "47,3; 50,5; 47,2; 48,1", "48,27", "1,537", "29,94", "47,25", "49,30"],
           ["+1", "+1", "50,0; 55,0; 52,5; 54,0", "52,88", "2,175", "27,72", "51,25", "54,50"]],
          "calculos.txt, bloque 4 (la media de la receta $A=-1$, $B=+1$ aparece como 47,69 en la tabla de candidatos —modelo— y 47,70 aquí —datos—).", cls="", first_left=False)
    D.fig("cruzado", "Las cuatro recetas del adhesivo: observaciones con humedad baja (círculos) y alta (cuadrados).",
          "datos de calculos.txt, bloque 4 (construidos).", ancho=75)
    D.p(r"<b>Paso 1 (cruzado):</b> $SN_T$ es mayor con $A=+1$ (29,94 y 27,72) que con $A=-1$ (13,62 y 15,08): coincide con elegir $A=+1$. "
        r"<b>Paso 2:</b> con $A=+1$ hay que ajustar la media: $\bar y$ vale 48,27 con $B=-1$ y 52,88 con $B=+1$; el objetivo 50 queda entre ambos y solo un modelo (el de arriba) lo ubica en $B=-0{,}249$. "
        r"Con solo cuatro recetas el cruzado no permite interpolar; el modelo de superficie de respuesta sí.")
    D.p(r"<b>Una lección sobre la razón señal/ruido:</b> entre las dos recetas con $A=+1$, $SN_T$ prefiere $B=-1$ (29,94 frente a 27,72) porque la $s$ observada es menor (1,537 frente a 2,175); "
        r"pero el modelo reducido no tiene ningún término en $B$ en la varianza ($V=2{,}93$ en ambas). Con 4 observaciones por receta, una desviación estándar se estima con poca precisión y esa diferencia podría ser azar. "
        r"Además $SN_T$ no ve el objetivo (solo usa el cociente $\bar y/s$): decidir solo por ella dejaría la media en 48,27, por debajo de 50, mientras que el modelo de la media permite llegar a 50,00 con $B=-0{,}249$ sin cambiar la dispersión. "
        r"La decisión debe apoyarse en la media y la desviación por separado, como en el paso 2.")


def s11(D):
    D.sec(1, "11", "¿Qué aportan los efectos de dispersión y las réplicas (ȳ y ln s²)?")
    D.p(r"Cuando hay réplicas (o varias observaciones por combinación), la variabilidad se puede modelar <b>como una respuesta más</b>, junto con la media. M (§3-8) recomienda usar $\log s$ o $\log s^2$ como respuesta, "
        r"porque el logaritmo estabiliza la variabilidad de la distribución de la desviación estándar muestral. En el cierre de §11-7 propone la misma salida para diseño robusto: con réplicas o mediciones repetidas, "
        r"modelar directamente $\bar y$ y $s^2$ (o $\ln s^2$, o $s$) como dos respuestas y optimizar ambas.")
    D.sec(2, "11.1", "Ejemplo del libro: fundición de aluminio")
    D.p(r"M (§3-8): cuatro algoritmos para controlar la proporción de alúmina, $n=6$ corridas cada uno; respuestas: voltaje promedio de la celda y su desviación estándar («ruido del crisol»). "
        r"El ANOVA del voltaje promedio no muestra efecto de localización. Para la dispersión se usa $y=-\ln(s)$ ($H_0$: los cuatro algoritmos tienen la misma dispersión; $H_A$: al menos uno difiere):")
    D.tab("ANOVA de $-\\ln s$ para la fundición de aluminio",
          ["SV", "SS", "DF", "MS", "F0", "P-Value"],
          [["Algoritmo", "6,166", "3", "2,055", "21,96", "&lt; 0,001"], ["Error", "1,872", "20", "0,094", "", ""], ["Total", "8,038", "23", "", "", ""]],
          "M cap. 3, §3-8, tabla 3-13 (según la ficha del repositorio).", tot=(2,), cls="")
    D.p(r"Hay efecto de dispersión: el algoritmo 3 produce más ruido (menor $-\ln s$) que los algoritmos 1, 2 y 4, que no difieren mucho entre sí.")
    D.sec(2, "11.2", "En un factorial o un fraccionado: rangos, residuales y el estadístico de Box y Meyer")
    D.ul([r"<b>Con réplicas:</b> graficar el rango de las réplicas en cada vértice del cubo; si son parecidos, no hay evidencia de efectos de dispersión (M cap. 6, ejemplo 6-1).",
          r"<b>Sin réplicas</b> (M cap. 6, ejemplo 6-4; cap. 8, ejemplo 8-4, págs. 319–325): una vez ajustado el modelo de localización, los residuales informan sobre la variabilidad. Para cada columna $i$ se compara la dispersión en los niveles alto y bajo: "
          r"$F_i^*=\ln\dfrac{S^2(i^+)}{S^2(i^-)}$, donde $S(i^+)$ y $S(i^-)$ son las desviaciones estándar de los residuales en cada nivel. Si las varianzas son iguales, $F_i^*$ es aproximadamente normal con media cero y se grafica en papel de probabilidad normal.",
          r"En el moldeo por inyección ($2^{6-2}_{IV}$, ejemplo 8-4) solo $C$ sobresale: $S(C^+)=5{,}70$, $S(C^-)=1{,}63$, $F_C^*=2{,}50$; fijar $C$ en el nivel bajo reduce la variabilidad pieza a pieza."])
    D.p(r"<b>Advertencia de M (cap. 6):</b> los residuales informan sobre la dispersión solo si el modelo de localización es correcto.")
    D.box("ded", "Deducción propia: dos varianzas distintas",
          r"En un diseño con ruido hay <b>dos</b> cosas que se llaman «variabilidad». La <b>varianza de error puro</b> $\sigma^2$ (réplicas con los mismos controles y el mismo ruido) aparece como constante en $V_z(y)$. "
          r"La <b>variabilidad transmitida por el ruido</b> es el otro término, $\sigma_z^2(\gamma+\delta x)^2$. En un arreglo cruzado, la $s$ de una fila (calculada sobre las observaciones de los distintos niveles de ruido) mezcla ambas y es precisamente lo que se quiere reducir. "
          r"Las réplicas sirven sobre todo para estimar $\sigma^2$ y para tener grados de libertad de error en el ANOVA.")


def s12(D):
    D.sec(1, "12", "¿Qué supuestos, límites y errores frecuentes hay que vigilar?")
    D.sec(2, "12.1", "Supuestos y límites")
    D.ul([r"<b>El ruido debe poder fijarse en el experimento</b> (aunque no en operación). Si no se puede manipular, no es un diseño robusto en sentido estricto (M §11-7.1; GV p. 312, ventaja 4).",
          r"<b>Los niveles de ruido deben representar el ruido real.</b> El experimento solo ve los niveles que se probaron: si los extremos elegidos no cubren lo que ocurre en operación, la robustez encontrada es robustez a esos extremos. (Observación nuestra.)",
          r"<b>Sin interacción control × ruido no hay problema de diseño robusto</b> (M §11-7.1); hay que dejar que los datos lo digan.",
          r"<b>El modelo de varianza es una aproximación:</b> viene de una expansión de Taylor de primer orden alrededor de $z=0$ que desprecia el residuo $R$, y supone $E(z)=0$, $V(z)=\sigma_z^2$ y covarianzas nulas (M §11-7.2). Ver la deducción de la sección 8.3.",
          r"<b>Todo descansa en un buen modelo de respuesta:</b> hay que verificar su adecuación antes de derivar media y varianza (M, reglas prácticas del §11-7). En el ejemplo del adhesivo: normalidad, varianza constante y falta de ajuste (sección 10.3).",
          r"<b>No extrapolar:</b> las condiciones óptimas deben quedar dentro de la región explorada (sección 10.6).",
          r"<b>Razones señal/ruido:</b> pueden confundir localización con dispersión; repetir el análisis con $-10\log(S^2)$ y revisar media y desviación por separado (GV p. 309).",
          r"<b>Resolución del arreglo interno:</b> en la versión de Taguchi suele ser III y no da información sobre interacciones entre controles; sus alias se heredan a las interacciones control × ruido (sección 5.4).",
          r"<b>Corridas de confirmación:</b> probar el óptimo propuesto; la experimentación es iterativa y M sugiere no gastar más del 25 % de los recursos en el primer experimento (cap. 1, §1-4, regla general)."])
    D.sec(2, "12.2", "¿Qué pasa si el ruido es difícil de cambiar? Parcelas divididas")
    D.p(r"Cuando un factor es difícil o costoso de cambiar (o se aplica a unidades grandes) y otro es fácil, el experimento corresponde a parcelas divididas, no a un factorial completamente aleatorizado (M cap. 13, §13-4). "
        r"El factor difícil va en la <b>parcela completa</b> y el fácil en la <b>subparcela</b>; hay dos aleatorizaciones y dos términos de error. Se prueba el factor de parcela completa contra el error de parcela completa, el de subparcela contra el de subparcela, "
        r"y la interacción entre ambos contra el error de subparcela. M advierte que analizar este diseño como factorial completamente aleatorizado subestima el error del factor de parcela completa, y recomienda poner el factor de mayor interés en la subparcela.")
    D.p(r"En robustez esto importa por dos razones. (1) Si el ruido es lo difícil de cambiar (una condición ambiental, un lote que se renueva una vez al día), el diseño real es de parcelas divididas. "
        r"(2) Taguchi mismo asigna a la primera columna del arreglo ortogonal el factor más difícil de cambiar y no enfatiza la aleatorización total (GV p. 306): refleja las dificultades prácticas de cambiar niveles, que es justo la situación que modelan las parcelas divididas. "
        r"El ejercicio 22 de GV (p. 317) remite a un diseño robusto («harina robusta», ejemplo 14.4) que se analizó con parcelas divididas; <b>ese ejemplo no se leyó</b> para esta guía.")
    D.sec(2, "12.3", "Errores frecuentes")
    D.tab("Errores frecuentes en un estudio de robustez",
          ["Error", "Por qué es un error", "Cómo evitarlo"],
          [["Elegir el nivel de $A$ solo por su efecto en la media", "Ignora cuánto ruido transmite; se pierde la razón de ser del diseño robusto", "Mirar la interacción $A\\times Z$ y la pendiente del ruido antes de decidir"],
           ["No incluir ningún ruido en el diseño", "Sin ruido explícito no hay interacción control × ruido que explotar", "Listar ruidos externos, internos y de deterioro (sección 2.2) y elegir los controlables en el experimento"],
           ["Maximizar la $S/R$ y dar por terminado", "Puede confundir media y dispersión y dar una solución subóptima", "Analizar por separado media y desviación; repetir con $-10\\log S^2$"],
           ["Asignar factores a columnas «porque sí»", "Se pierde resolución y se aliasan efectos de interés", "Seguir la asignación recomendada o verificar los alias (sección 5.3)"],
           ["Extrapolar el óptimo fuera de la región", "El modelo no tiene datos ahí", "Quedarse dentro de los niveles ensayados y confirmar"],
           ["Suponer $\\sigma_z^2=1$ sin pensarlo", "Solo vale si los niveles de ruido son igual de frecuentes", "Declarar el supuesto o usar la frecuencia real (sección 8.3)"],
           ["Aleatorizar o ignorar la estructura si el ruido es difícil de cambiar", "Subestima el error del factor de parcela completa", "Reconocer las parcelas divididas (sección 12.2)"]],
          "elaboración propia a partir de GV pp. 304–312, M §11-7 y M cap. 13.", left_all=True)


def s13(D):
    D.sec(1, "13", "¿Cuál es el procedimiento paso a paso y cómo se hace en el software?")
    D.sec(2, "13.1", "Procedimiento")
    D.ul([r"<b>Definir la respuesta y su tipo</b>: más pequeña es mejor, más grande es mejor o nominal es lo mejor (GV p. 302, nota 1). Fijar el objetivo y, si es nominal, el valor $m$.",
          r"<b>Clasificar las variables</b> en control, ruido y (si hay) señal (GV pp. 299–302). Decidir qué ruidos se pueden fijar en el experimento.",
          r"<b>Elegir los niveles</b> de controles y ruidos. Para ruidos continuos, niveles que representen su variación real.",
          r"<b>Elegir el diseño:</b> arreglo cruzado interno × externo (GV p. 307) o arreglo combinado (M §11-7.2). Comparar corridas y alias (sección 8.5). Si hay factores difíciles de cambiar, usar la estructura de parcelas divididas.",
          r"<b>Correr el experimento</b> (aleatorizando lo que se pueda o respetando la estructura de parcelas).",
          r"<b>Analizar.</b> Cruzado: calcular por fila media, desviación estándar y $S/R$; dos pasos (GV p. 309). Combinado: ajustar el modelo de respuesta con controles, ruidos e interacciones; derivar $E_z(y)$ y $V_z(y)$; optimizar con respuestas múltiples (M §11-7.2).",
          r"<b>Verificar supuestos</b> del modelo (normalidad, varianza constante, falta de ajuste).",
          r"<b>Confirmar</b> el óptimo con corridas adicionales (M cap. 1)."], ordered=True)
    D.sec(2, "13.2", "¿Qué dicen las fuentes del software?")
    D.p(r"GV (pp. 312–313, «Uso de software»): varios sistemas incluyen diseños Taguchi. En <b>Statgraphics</b>: Special → Experimental Design → Create Design (o DOE), elegir <i>Inner/Outer Arrays</i>, indicar el número de variables de respuesta y de factores controlables y de ruido; "
        r"aparece una lista de arreglos internos y externos posibles, una opción para asignar cada factor a las columnas (con la recomendación de la figura 9.6) y se genera la tabla de tratamientos. "
        r"En <b>Minitab</b>: Stat → DOE → Taguchi → Create Taguchi Design, donde se indica el número de factores para un arreglo ortogonal; en <i>Designs</i> están los arreglos Taguchi disponibles. "
        r"Para el análisis se elige el tipo de razón $S/R$ (GV p. 312). M usa Design-Expert para graficar contornos de media y POE (ejemplo 11-6).")
    D.box("rec", "[PENDIENTE] Lo que las fuentes no dicen",
          r"Ni GV ni las fichas de M describen paso a paso el <b>análisis</b> en Minitab de un diseño Taguchi ni de un arreglo combinado (por ejemplo, cómo se analizan las razones $S/R$ o cómo se construye el modelo de varianza). "
          r"No se inventa aquí: queda marcado como <b>[PENDIENTE: consultar la ayuda de Minitab o las diapositivas de la profesora cuando estén disponibles]</b>. "
          r"Mientras tanto, el análisis combinado se puede hacer con cualquier software de regresión: ajustar el modelo, tomar $\hat\sigma^2=MSE$ y evaluar $E_z(y)$ y $V_z(y)$ con las fórmulas de la sección 8.")


def s14(D):
    D.sec(1, "14", "¿Cuándo sí y cuándo no usar un diseño robusto?")
    D.tab("Comparación con otros diseños del curso",
          ["Diseño", "Pregunta que contesta", "Qué papel tiene la variación", "Qué entrega"],
          [["Comparación simple (cap. 2)", "¿Difieren dos tratamientos?", "Es el error contra el que se compara", "Prueba e intervalo para la diferencia"],
           ["Un factor (ANOVA)", "¿Qué niveles de un factor difieren en la media?", "Error experimental", "Medias y comparaciones múltiples"],
           ["Bloques, latinos", "¿Difieren los tratamientos una vez quitada una fuente de variación conocida?", "Se neutraliza (bloque o covariable) o se aleatoriza", "Efecto de tratamientos con menos error"],
           ["Factorial $2^k$", "¿Qué factores e interacciones afectan la media y cuáles niveles la mejoran?", "Error; a veces se mira su dependencia de factores (dispersión)", "Efectos y modelo de la media"],
           ["Fraccionado $2^{k-p}$", "Lo mismo con menos corridas, a costa de alias", "Igual que el $2^k$", "Efectos principales (y algunas interacciones) con alias conocidos"],
           ["Superficie de respuesta", "¿Dónde está el óptimo de la media (o varias respuestas)?", "Error; respuestas múltiples", "Modelo cuadrático, contornos, óptimo"],
           ["Parcelas divididas", "Factorial con factores difíciles de cambiar", "Dos términos de error", "Pruebas con el error correcto de cada factor"],
           ["<b>Robusto</b>", "<b>¿Con qué niveles de control la respuesta deja de depender del ruido y sigue en el objetivo?</b>", "<b>Es el objeto de estudio: el ruido se incluye y se mira su interacción con los controles</b>", "Niveles de control robustos; modelos de media y de varianza (o media y $S/R$)"]],
          "elaboración propia con M, GV y las notas de clase del repositorio.", left_all=True, res=(7,))
    D.sec(2, "14.1", "Sí conviene cuando…")
    D.ul([r"el problema es que la <b>variabilidad</b> de la respuesta es excesiva o que el desempeño cambia con condiciones que no se controlan en operación;",
          r"hay uno o más factores de ruido que se <b>pueden fijar en el experimento</b>;",
          r"el objetivo es nominal (o hay un valor al que se quiere llegar) y hay controles disponibles para ajustar la media;",
          r"se sospecha de interacciones control × ruido y eliminar el ruido es inviable o muy caro."])
    D.sec(2, "14.2", "No conviene (o no sirve todavía) cuando…")
    D.ul([r"<b>no hay ruido manipulable</b> en el experimento (no se puede construir la interacción control × ruido);",
          r"solo hay que <b>cribar</b> cuáles factores importan: ahí el fraccionado, sin ruido explícito, es la herramienta; el robusto viene después (el fraccionado dice qué corridas hacer; el robusto, qué preguntarles);",
          r"solo interesa la media y no hay motivo para pensar que la variabilidad transmitida sea importante;",
          r"el experimento resulta <b>sin</b> interacción control × ruido: entonces no hay problema de diseño robusto (se aprende que la variabilidad debe atacarse de otro modo)."])


def s15(D):
    D.sec(1, "15", "¿Cómo conecta todo esto con el taller de la fábrica de concentrado?", nueva=True)
    D.p(r"Esta sección <b>no resuelve el taller</b>: no propone niveles, matriz de diseño ni resultados. Usa solo los datos públicos del caso (<code>talleres/taller-01-fabrica-concentrado/resumen-caso.md</code>) para formular qué es qué y qué preguntas hay que contestar. El diseño y las conclusiones del taller deben salir solo de las corridas simuladas; esta guía no usa ni describe cómo las calcula el simulador.")
    D.h3("Qué dice el caso y cómo se clasifica")
    D.tab("Variables del caso del taller y su papel en un estudio de robustez",
          ["Variable", "Descripción pública", "Papel"],
          [["A", "% de grasa añadida a las harinas, continuo, 0 % a 5 %", "Control"],
           ["B", "Caudal de alimentación, solo 40 o 60 rpm", "Control (dos valores posibles)"],
           ["C", "Apertura del plato de restricción, continuo, 50 % a 100 %", "Control"],
           ["D", "Temperatura de la mezcla a la entrada del extruder, 70 °C a 90 °C", "Control"],
           ["E", "Caudal de agua en el acondicionamiento, 200 a 400 l/min", "Control"],
           ["T", "% de almidón en las harinas: bajo (55–65 %) o alto (65–75 %); no se controla en producción, pero el simulador permite fijarlo", "<b>Ruido</b>"]],
          "resumen del caso del taller (págs. 8–9 del enunciado); la tarea se describe como minimizar la variabilidad de la densidad y mantenerla centrada.", left_all=True)
    D.p(r"Datos públicos adicionales: máximo 40 experimentos; densidad óptima 460 g/dm³ con tolerancia de ±20 (de 440 a 480); condiciones actuales con media 470,129 y desviación estándar 68,819 (estudio previo de 300 muestras; Anderson–Darling $A^2=0{,}335$, $p=0{,}506$).")
    D.h3("Qué muestran las cifras públicas (calculos.txt, bloques 3 y 5)")
    D.p(r"Con $m=460$, $\mu=470{,}129$ y $\sigma=68{,}819$: $\sigma^2=4736{,}05$ y $(\mu-m)^2=102{,}6$; $E[L]/k=4838{,}65$, de lo cual el <b>97,9 %</b> viene de la varianza. "
        r"Centrar sin bajar la desviación reduce la pérdida esperada un 2,1 %; llevar la desviación a la mitad sin centrar la reduce un 73,4 %. "
        r"Suponiendo normalidad, la producción dentro de 440–480 sería: hoy 22,6 %; solo centrando 22,9 %; con $\sigma=20$ sin centrar 62,3 %; centrando y con $\sigma=10{,}2$ 95,0 %. "
        r"Lectura: en este caso el problema es <b>de variabilidad más que de centrado</b>, que es el terreno del diseño robusto.")
    D.h3("Preguntas que el equipo debe responder (sin que esta guía las responda)")
    D.ul([r"¿Alguno de los controles $A$–$E$ <b>interactúa con $T$</b>? <b>No está garantizado</b> que lo haga; si ninguno lo hace, no hay problema de diseño robusto con estos factores (sección 4.3).",
          r"Entre los controles, ¿cuáles mueven solo la media (posibles factores de ajuste) y cuáles también la dispersión (clases I, II, III y IV de la sección 2.3)?",
          r"¿Qué enfoque se adopta —arreglo cruzado, arreglo combinado, o una secuencia de ambos— y cuántas corridas cuesta cada opción frente al tope de 40? (sección 8.5 da la aritmética general; elegir es del equipo).",
          r"¿Cómo se fijan los dos niveles de cada control, respetando las diferencias mínima y máxima que da el enunciado (sección 12.1: dentro de la región ensayada, sin extrapolar)?",
          r"¿Qué supuesto se hace sobre la frecuencia de los niveles de $T$ en producción (sección 8.3)?",
          r"¿Cómo se verificarán supuestos y qué corridas se reservan para confirmar (sección 12.1 y la regla del 25 % de M, que es solo una guía general)?",
          r"¿Cómo se leerá el resultado: media estimada, desviación transmitida y pérdida esperada $E[L]/k$ frente a la tolerancia de ±20?"])


QA = [
    ("¿Qué pregunta contesta el diseño robusto que no contestan el factorial ni el fraccionado?",
     r"Con qué niveles de los factores de control la respuesta deja de depender del ruido y sigue en el objetivo (secciones 0 y 4). Los otros diseños preguntan qué niveles llevan la media al objetivo."),
    ("¿Cómo se descompone la pérdida esperada $E[L]$ y qué implica?",
     r"$E[L]=k[\sigma^2+(\mu-m)^2]$: un término de dispersión y otro de descentrado (sección 1.2; la descomposición es deducción propia, $L(y)$ es de GV p. 297). Hay que reducir la variabilidad y centrar; no basta con estar dentro de especificaciones."),
    ("Diferencia entre factor de control, de ruido y de señal; da un ejemplo de cada uno.",
     r"Control: se elige en operación (temperatura de curado). Ruido: no se controla en operación pero sí en el experimento (humedad). Señal: lo fija el usuario para cambiar el nivel de operación (grado de tostado) (GV pp. 298–302)."),
    ("¿Cuáles son las cuatro clases de factores de control y cuál es el factor de ajuste?",
     r"I: media y variabilidad; II: solo variabilidad; III: solo la media; IV: ninguna. El de clase III es el factor de ajuste: lleva la media al objetivo sin tocar la variabilidad (GV pp. 299–301)."),
    ("¿Qué pasa si ningún control interactúa con el ruido?",
     r"No hay problema de diseño robusto: las rectas de $y$ contra $z$ son paralelas y la variabilidad transmitida es la misma con cualquier nivel de control (GV p. 301; M §11-7.1)."),
    ("¿Qué es el arreglo L8 y en qué columnas se asignan cuatro factores? ¿A qué fracción equivale?",
     r"Un arreglo ortogonal de 8 corridas equivalente a un $2^{7-4}$; con cuatro factores se usan las columnas 1, 2, 4 y 7, lo que da un $2^{4-1}_{IV}$ con $I=ABCD$ (GV pp. 304–305)."),
    ("¿Cuántas corridas tiene un diseño con L8 interno y L4 externo, y qué desventaja general tiene el cruzado?",
     r"$8\times4=32$ (ejemplo del pigmento, GV p. 307). Las corridas se multiplican, por lo que el cruzado puede ser muy grande (72 corridas con L8 × L9); además el interno suele ser de resolución III (GV p. 307; M §11-7.1)."),
    ("Escribe la razón señal/ruido nominal tipo II y di por qué se critica la señal/ruido en general.",
     r"$-10\log(S^2)$. Se critica porque los estadísticos señal/ruido confunden el efecto sobre la media con el efecto sobre la variabilidad y pueden dar soluciones subóptimas (GV p. 309; M §11-7.1)."),
    ("Escribe el modelo de varianza $V_z(y)$ y el supuesto sobre $\\sigma_z^2$.",
     r"$V_z(y)=\sigma_z^2(\gamma+\delta_{11}x_1+\delta_{21}x_2)^2+\sigma^2$ (M §11-7.2). Supone $E(z)=0$, $V(z)=\sigma_z^2$; con ruido de dos niveles $\pm1$ solo vale 1 si ambos son igual de frecuentes; en general $4p(1-p)$ (deducción propia, sección 8.3)."),
    ("En el adhesivo, ¿por qué se elige $A=+1$ y por qué $B=-0{,}249$ en lugar de $A=1{,}43$?",
     r"$A=+1$ reduce la pendiente de $Z$ de $+7{,}49$ a $+1{,}33$ (paso de robustez). $B$ no entra en la varianza y mueve la media: $B=-0{,}249$ da 50,00. $A=1{,}43$ anularía la pendiente pero está fuera de la región explorada ($A\le1$): no se extrapola."),
    ("El cruzado $2^{5-1}_V\\times T$ y el combinado $2^{6-1}_{VI}$ cuestan 32 corridas. ¿En qué difieren?",
     r"Solo en alias: cruzado $I=ABCDE$ (resolución V), combinado $I=ABCDET$ (resolución VI). El combinado mejora el alias de los controles ($AB$ con un efecto de 4 factores en vez de 3) y empeora un poco el del ruido (sección 8.5, deducción propia)."),
    ("En el pigmento, ¿qué papel juega $B$ y por qué $D$ complica la decisión?",
     r"$B$ afecta la media pero no la $S/R$: es el factor de ajuste, nivel alto para llegar a 23. $D$ está en ambos análisis (media y $S/R$): clase I; se fija en nivel bajo por robustez y $B$ compensa la media (GV p. 310)."),
]


def s16(D):
    D.sec(1, "16", "¿Cómo compruebo que entendí? Preguntas de autoevaluación", nueva=True)
    D.p(r"Intenta responder cada pregunta sin mirar; después compara con la respuesta y la sección indicada.")
    for i, (q, a) in enumerate(QA, 1):
        D.add(f'<div style="page-break-inside:avoid"><p style="margin-bottom:2px"><b>{i}. {q}</b></p><p style="margin-left:16px"><i>Respuesta.</i> {a}</p></div>')


def s17(D):
    D.sec(1, "17", "Glosario y fórmulas")
    D.sec(2, "17.1", "Glosario")
    D.tab("Términos clave",
          ["Término", "Significado", "Fuente"],
          [["Calidad (Taguchi)", "Pérdida que un producto causa a la sociedad mientras se usa", "GV p. 296"],
           ["Diseño de parámetros / diseño robusto", "Elegir los niveles de los parámetros para que cada característica varíe poco alrededor del objetivo", "GV p. 296"],
           ["Robustez", "Hacer un producto o proceso insensible a factores de ruido no controlables", "GV p. 298"],
           ["Función de pérdida", "$L(y)=k(y-m)^2$; mide la pérdida cuando $y$ se aleja del objetivo", "GV p. 297"],
           ["Factor de ruido", "Factor no controlable en operación, fijable en el experimento", "GV p. 298; M §11-7.1"],
           ["Ruido externo / interno / deterioro", "Ambiente y carga; variación unidad a unidad; desgaste en el tiempo", "GV p. 302"],
           ["Factor señal", "Factor de ajuste cuyo nivel elige el usuario", "GV p. 301"],
           ["Factor de ajuste", "Control de clase III: solo afecta la media", "GV p. 301"],
           ["Interacción control × ruido", "El efecto del ruido depende del nivel de un control; condición para que exista diseño robusto", "GV p. 301; M §11-7.1"],
           ["Arreglo ortogonal", "Matriz de factorial completo, fraccionado o mixto con columnas ortogonales", "GV p. 303"],
           ["Arreglo interno / externo", "Arreglos de control / de ruido que se cruzan", "GV p. 307"],
           ["Arreglo combinado", "Un solo diseño con controles y ruidos", "M §11-7.2"],
           ["Razón señal/ruido", "Estadístico por fila del interno; se busca maximizar", "GV p. 307"],
           ["POE", "Raíz cuadrada del modelo de varianza: desviación transmitida", "M §11-7.2"],
           ["Efecto de localización / de dispersión", "El factor cambia la media / la variabilidad", "M §3-8"],
           ["Deseabilidad", "Función $0\\le d\\le1$ para optimizar varias respuestas a la vez", "M §11-3.4"]],
          "elaboración propia con las fuentes indicadas.", left_all=True)
    D.sec(2, "17.2", "Fórmulas")
    D.tab("Fórmulas de la guía",
          ["Qué", "Fórmula", "Fuente"],
          [["Pérdida", r"$L(y)=k(y-m)^2$", "GV p. 297"],
           ["Pérdida esperada", r"$E[L]=k[\sigma^2+(\mu-m)^2]$", "Deducción propia"],
           ["Razón S/R nominal I", r"$10\log(\bar Y^2/S^2)$", "GV p. 308"],
           ["Razón S/R nominal II", r"$-10\log(S^2)$", "GV p. 308"],
           ["Más pequeña es mejor", r"$-10\log[\frac1n\sum Y_i^2]$", "GV p. 308"],
           ["Más grande es mejor", r"$-10\log[\frac1n\sum 1/Y_i^2]$", "GV p. 308"],
           ["Proporción de defectuosos", r"$-10\log[p/(1-p)]$", "GV p. 308"],
           ["Modelo de respuesta", r"$y=\beta_0+\sum\beta_ix_i+\gamma z+\sum\delta_ix_iz+\varepsilon$", "M ec. 11-28"],
           ["Modelo de la media", r"$E_z(y)=f(\mathbf x)$", "M ec. 11-30"],
           ["Modelo de la varianza", r"$V_z(y)=\sigma_z^2\sum[\partial y/\partial z_i]^2+\sigma^2$", "M ec. 11-31"],
           ["Varianza del ruido de dos niveles", r"$V(z)=4p(1-p)$", "Deducción propia"],
           ["Deseabilidad global", r"$D=(d_1d_2\cdots d_m)^{1/m}$", "M §11-3.4"],
           ["Estadístico de dispersión", r"$F_i^*=\ln[S^2(i^+)/S^2(i^-)]$", "M ecs. 6-24, 6-25"]],
          "como se indica.", left_all=True)
    D.sec(1, "", "Bibliografía")
    D.add('<div class="bib">'
          "<p>GUTIÉRREZ PULIDO, Humberto y DE LA VARA SALAZAR, Román. <i>Análisis y diseño de experimentos</i>. 2.ª ed. México: McGraw-Hill, 2008. Cap. 9, «Introducción al diseño robusto (Taguchi)», págs. 294–317.</p>"
          "<p>MONTGOMERY, Douglas C. <i>Diseño y análisis de experimentos</i>. 2.ª ed. en español. México: Limusa-Wiley. §11-7, «Diseño robusto», págs. 488–500; §11-3.4; caps. 1, 3, 4, 6, 8 y 13 (consultados mediante las fichas técnicas del repositorio, <code>notas/montgomery/</code>; el año de la edición no consta en la ficha).</p>"
          "<p>UNIVERSIDAD NACIONAL DE COLOMBIA. Diseño de Experimentos Avanzados (3008475), 2026-II. Diapositivas del tema 3 transcritas en <code>notas/clases/tema-03-bloques-latinos-grecolatinos.md</code>.</p>"
          "<p class=\"peq\">Referencias citadas por las fuentes y <b>no consultadas directamente</b>: Taguchi (1987); Box (1988); Nair y Pregibon (1986); Logothetis y Wynn (1994); Fowlkes y Creveling (1995); Grize (1995); Derringer y Suich; Byrne y Taguchi; Myers y Montgomery.</p></div>")


def contenido(D):
    for f in (s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14, s15, s16, s17):
        f(D)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "html":
        build(a[2], a[3] if len(a) > 3 else None)
    else:
        paginas(*a[2:])
