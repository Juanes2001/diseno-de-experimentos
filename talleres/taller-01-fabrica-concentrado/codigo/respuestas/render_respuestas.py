#!/usr/bin/env python3
"""PDF de estudio «Respuestas a los comentarios del informe del taller» → HTML (KaTeX) para imprimir con Chrome.

Uso: render_respuestas.py html <carpeta_figuras> <salida.html>
     render_respuestas.py paginas <pdf_in> <pdf_out>      (estampa el número de página; la portada no se numera)
Las cifras salen de ../analisis/resultados_analisis.json y de calculos.py (que las contrasta con el JSON).
Coma decimal en texto, tablas y fórmulas. No es un entregable ICONTEC: es un documento de lectura.
"""
import base64
import re
import sys
from pathlib import Path

from calculos import J, M1, M2, MC, V, N, predice, mezcla
from textos import COMENTARIOS, TABLA_RESUMEN, esc, m, n, pv, pvm

CSS = """
@page { size: A4; margin: 22mm 20mm 20mm 22mm; }
body { font-family: Arial, Helvetica, sans-serif; font-size: 10pt; color: #0b0b0b; line-height: 1.45; }
h2 { font-size: 13pt; color: #1F3864; margin: 18px 0 6px; border-bottom: 2px solid #1F3864; padding-bottom: 2px; page-break-after: avoid; }
h3 { font-size: 11pt; color: #1F3864; margin: 14px 0 4px; page-break-after: avoid; border-bottom: 1px solid #c9d1e3; padding-bottom: 1px; }
h4 { font-size: 10pt; color: #1F3864; margin: 10px 0 3px; page-break-after: avoid; }
p { margin: 0 0 6px; text-align: justify; }
.portada { text-align: center; page-break-after: always; padding-top: 52mm; }
.portada .t { font-size: 25pt; font-weight: bold; color: #1F3864; line-height: 1.25; margin: 0 0 8mm; }
.portada .s { font-size: 13pt; color: #52514e; margin: 0 0 22mm; }
.portada .a { font-size: 11.5pt; margin: 3mm 0; }
table { border-collapse: collapse; width: 100%; margin: 6px 0 8px; font-size: 8.8pt; }
thead { display: table-header-group; }
tr { page-break-inside: avoid; }
th { background: #e6ebf5; padding: 3px 5px; text-align: center; font-weight: bold; border: 1px solid #9a9a9a; }
td { border: 1px solid #b5b5b0; padding: 2px 5px; text-align: center; vertical-align: middle; }
td.l, th.l { text-align: left; }
tr.sel td { background: #fdf3ec; font-weight: bold; }
table.peq { font-size: 8.2pt; } table.peq td, table.peq th { padding: 1px 4px; }
.cita { border-left: 4px solid #1F3864; background: #f1f4fa; padding: 6px 10px; margin: 6px 0 8px; page-break-inside: avoid; }
.cita p { margin: 0 0 3px; text-align: left; } .cita p:last-child { margin: 0; }
.caja { border-left: 4px solid #eb6834; background: #fdf3ec; padding: 6px 10px; margin: 8px 0; page-break-inside: avoid; }
.caja p { margin: 0 0 4px; } .caja p:last-child { margin: 0; }
.pend { background: #fff3a8; padding: 0 3px; font-weight: bold; }
ol, ul { margin: 2px 0 6px 20px; padding: 0; } li { margin: 2px 0; text-align: justify; }
code { font-family: Consolas, "Courier New", monospace; font-size: 0.92em; background: #f3f3f0; padding: 0 2px; }
.katex-display { margin: 4px 0 7px; } .katex { font-size: 1.02em; }
figure { margin: 6px 0 8px; text-align: center; page-break-inside: avoid; }
figure img { width: 100%; max-width: 150mm; } figcaption { font-size: 8.8pt; color: #52514e; margin-top: 2px; }
.nota { font-size: 8.6pt; color: #3a3a38; }
.salto { page-break-before: always; }
.tag { font-size: 7.5pt; padding: 0 4px; border-radius: 3px; border: 1px solid #9a9a9a; white-space: nowrap; }
"""

FIGS = "."
PEND = lambda t: f'<span class="pend">[PENDIENTE: {esc(t)}]</span>'


def inline(t):
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"(?<![\*\w])\*([^\*\s][^\*]*?)\*(?![\*\w])", r"<i>\1</i>", t)


def P(t): return f"<p>{inline(t)}</p>"
def UL(items): return "<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>"
def OL(items): return "<ol>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ol>"
def H3(t): return f"<h3>{t}</h3>"
def H4(t): return f"<h4>{t}</h4>"
def EQ(t): return f"<p>$${t}$$</p>"
def CAJA(items, titulo=None):
    return '<div class="caja">' + (f"<p><b>{titulo}</b></p>" if titulo else "") + "".join(f"<p>{inline(i)}</p>" for i in items) + "</div>"


def TABLA(head, rows, cls="", left=(0,), sel=()):
    ths = "".join(f'<th class="l">{h}</th>' if i in left else f"<th>{h}</th>" for i, h in enumerate(head))
    trs = ""
    for ri, r in enumerate(rows):
        tds = "".join(f'<td class="l">{inline(str(c))}</td>' if i in left else f"<td>{inline(str(c))}</td>" for i, c in enumerate(r))
        trs += f'<tr class="{"sel" if ri in sel else ""}">{tds}</tr>'
    return f'<table class="{cls}"><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table>'


def img(nombre, pie):
    b = base64.b64encode((Path(FIGS) / nombre).read_bytes()).decode()
    return f'<figure><img src="data:image/png;base64,{b}"><figcaption>{pie}</figcaption></figure>'


def encabezado(num, titulo):
    """Título de la respuesta + cita literal del comentario y de la frase del informe."""
    nums = num if isinstance(num, (list, tuple)) else [num]
    out = H3(f"{' y '.join('C%d' % k for k in nums)} — {titulo}")
    cuerpo = ""
    for k in nums:
        sec, com, frase = COMENTARIOS[k]
        cuerpo += f"<p><b>Comentario C{k}</b> (sección {esc(sec)}): «{esc(com)}»</p>"
        if frase and not frase.startswith("(la misma"):
            cuerpo += f'<p class="nota"><b>Frase del informe:</b> «{esc(frase)}»</p>'
        elif frase:
            cuerpo += f'<p class="nota"><b>Frase del informe:</b> la misma de C9.</p>'
    return out + f'<div class="cita">{cuerpo}</div>'


MODELO = (r"y=\beta_0+\sum_{i}\beta_i x_i+\sum_{i\lt j}\beta_{ij}x_ix_j+\gamma z+\sum_{i}\delta_i x_i z+\varepsilon")
# coeficientes de uso frecuente
G1 = M1["anova"][3]["coef"]          # γ (T) en M1
S1 = M1["S"]; MSE1 = M1["error"]["MS"]; MSE_C = MC["error"]["MS"]
dl = {f["SV"]: f for f in MC["anova"]}


# =====================================================================================================  PORTADA y LECTURA
def portada():
    return ('<div class="portada"><div class="t">Respuestas a los comentarios<br>del informe del taller</div>'
            '<div class="s">Documento de estudio: explicaciones, cambios aplicados y decisiones abiertas<br>Taller «Fábrica de Concentrado para Animales»</div>'
            '<div class="a">Diseño de Experimentos Avanzados (3008475) · Universidad Nacional de Colombia · 2026-II</div>'
            '<div class="a">Equipo: Juan Esteban Rodríguez Ochoa y Sebastián Zapata Henao</div>'
            '<div class="a">2 de diciembre de 2026</div>'
            '<div class="a nota" style="margin-top:14mm">Material para leer con calma. No es un entregable ICONTEC.</div></div>')


def lectura():
    s = ["<h2>Cómo leer este documento</h2>"]
    s.append(P("Este documento contesta los 27 comentarios que quedaron en el informe del taller. Algunos pedían un cambio en el informe y ya se aplicaron "
               "(secciones 1 y 2). Otros decían «no escrito»: pedían una explicación para entender, no un cambio en el texto; esas explicaciones están en la sección 3, "
               "en el orden en que aparecen en el informe. La sección 4 reúne las decisiones que quedan abiertas."))
    s.append(P("**Modelo de todo el taller.** Casi todas las respuestas usan el mismo modelo, que conviene tener a la vista. Aquí $y$ es la densidad, "
               "$x_i$ son los cinco factores de control (A a E, en unidades codificadas −1 / +1), $z$ es el factor de ruido (el almidón, T) y $\\varepsilon$ es el error aleatorio:"))
    s.append(EQ(MODELO))
    s.append(P("Los $\\beta$ son los efectos de los controles solos y de sus interacciones; $\\gamma$ es el efecto del ruido; los $\\delta_i$ son las interacciones "
               "control × ruido, es decir, cuánto cambia el efecto del almidón según el nivel de cada control. Una **interacción** significa que el efecto de un factor depende del nivel de otro."))
    s.append(P("**Numeración.** El informe quedó renumerado después de los cambios. Aquí se usa la numeración **nueva**. La vieja se aclara entre paréntesis la primera vez: "
               "secciones 2.4 → 2.3 y 4.10 → 4.9; tablas 4–17 → 3–16, 23 → 17, 24 → 18, 26 → 19 y 27 → 20 (la Tabla 21 es nueva, en el Anexo C); "
               "figuras 7 → 6, 8 → 7 y 9 → 8 (la Figura 9 es nueva). Las **citas literales** del comentario y de la frase del informe conservan la numeración vieja, "
               "porque así estaban cuando se comentó."))
    s.append(P("**Convenciones.** Decimales con coma. Las cifras salen del análisis del taller (`resultados_analisis.json`); los cálculos propios de este documento "
               "se hicieron con ese mismo archivo y están en `codigo/respuestas/calculos.py`, que los contrasta con el análisis. "
               "Una marca amarilla como [PENDIENTE: …] señala algo que este documento no decide."))
    return "\n".join(s)


# =====================================================================================================  1. RESUMEN
def resumen():
    s = ['<h2 class="salto">1. Resumen de lo hecho</h2>']
    s.append(P("La tabla sigue el orden del informe. «Cambio» quiere decir que el informe ya se modificó; «Explicación» que la respuesta está en la sección 3; «Ambos», las dos cosas. "
               "Los comentarios aplicados o respondidos quedaron marcados como resueltos en el Word; los que estaban sobre texto eliminado desaparecieron con él. "
               "Hay una copia del Word comentado original en `versiones/informe-taller-v1-con-comentarios.docx`."))
    rows = [[f"C{a}", b, c, d, e] for a, b, c, d, e in TABLA_RESUMEN]
    s.append(TABLA(["N.º", "Sección", "Qué pedía", "Tipo", "Qué se hizo"], rows, cls="peq", left=(1, 2, 4)))
    cont = {t: sum(1 for r in TABLA_RESUMEN if r[3] == t) for t in ("Cambio", "Explicación", "Ambos")}
    s.append(f'<p class="nota">Total: {len(TABLA_RESUMEN)} comentarios; {cont["Cambio"]} solo cambio, {cont["Explicación"]} solo explicación y {cont["Ambos"]} ambos.</p>')
    return "\n".join(s)


# =====================================================================================================  2. CAMBIOS
def cambios():
    s = ["<h2>2. Cambios aplicados al informe</h2>"]
    s.append(P("Esta es la lista de lo que cambió en el informe, por comentario."))
    s.append(UL([
        "**C1.** Se explican las siglas SV, SS, DF, MS y F0 en la Introducción.",
        "**C14.** Se eliminó el párrafo del análisis de sensibilidad de los pesos (sección 2.2).",
        "**C16.** Se eliminó la sección 2.3 «Comparación entre D1 y D2», con su Tabla 3.",
        "**C29.** La aleatorización se describe como hecha con un programa de Python (numpy), sin hablar de la semilla en el texto.",
        "**C40.** Se dice que la Figura 1 es el gráfico de Daniel (versión seminormal).",
        "**C67.** Se eliminó la sección 4.9 «Optimización y factibilidad» (Tablas 18–22 y Figura 6). Se ajustaron el Resumen, la conclusión 6 y la sección 7.2 para que no dependan de ella.",
        "**C95.** Se eliminó la recomendación 1 de 7.1, que iba ligada a 4.9. La sección 7.2 queda así: quedan 6 corridas (32 del diseño y 2 de la prueba previa, ya gastadas), se recomienda usarlas para confirmación y el plan está pendiente de definir. La sección 3.6 se ajustó a 6 corridas disponibles.",
        "**C78.** Se dice en los capítulos 4 y 5 y en el Anexo C que todo se calculó en Python (numpy, scipy, matplotlib, openpyxl), con la función usada en cada prueba y una tabla «cálculo — herramienta» en el Anexo C (Tabla 21). Se quitó el pendiente de verificación en Minitab.",
        "**C86.** Se añadió una figura de independencia en 5.3 (Figura 9: residuos en el orden de corrida y cada residuo contra el anterior); la figura de residuos contra ajustados quedó sola.",
        "**C92.** Se quitaron las remisiones a documentos externos (plan experimental y documento de selección) y se hizo un barrido de todo el informe.",
        "**C63 y C89.** Sin cambio en el informe: la sección 5.5 se queda y la 4.8 también. La explicación está en la sección 3.",
    ]))
    s.append(P("**Efecto de la renumeración.** Al desaparecer 2.3 y 4.9, la antigua 2.4 pasó a ser 2.3 y la antigua 4.10 pasó a ser 4.9. En las tablas, la 3 (D1 frente a D2) y las 18–22 y la 25 desaparecieron; "
               "en las figuras, la 6 desapareció. Por eso las tablas 4–17 pasaron a 3–16, la 23 a 17, la 24 a 18, la 26 a 19 y la 27 a 20; las figuras 7, 8 y 9 pasaron a 6, 7 y 8, y la nueva figura de independencia es la 9."))
    return "\n".join(s)


# =====================================================================================================  3. RESPUESTAS
def r_c9():
    s = [encabezado(9, "Por qué se descarta la superficie de respuesta y qué significa «(puntos axiales y B de dos niveles)»")]
    s.append(H4("Qué es un diseño de superficie de respuesta"))
    s.append(P("Un diseño de dos niveles por factor solo permite ajustar rectas (y términos de interacción). Para describir una **curva** hace falta un modelo de segundo orden, que añade "
               "un término cuadrático por factor (Montgomery, cap. 11, §11-1, ecuación 11-2):"))
    s.append(EQ(r"y=\beta_0+\sum_i\beta_i x_i+\sum_i\beta_{ii}x_i^2+\sum_{i\lt j}\beta_{ij}x_ix_j+\varepsilon"))
    s.append(P("Con solo los niveles −1 y +1, $x_i^2$ vale siempre 1: es idéntico a la constante y no se puede estimar. Para separar $\\beta_{ii}$ hacen falta **al menos tres niveles distintos** por factor. "
               "El diseño que se usa casi siempre es el **central compuesto** (Montgomery, §11-4), que reúne tres clases de puntos:"))
    s.append(TABLA(["Clase de punto", "Dónde está (unidades codificadas)", "Para qué sirve"], [
        ["Factoriales", "Todas las combinaciones de −1 y +1 (el 2<sup>k</sup> o una fracción de resolución V)", "Efectos lineales e interacciones"],
        ["Centrales", "Todos los factores en 0, el punto medio", "Error puro y estabilidad de la varianza de predicción"],
        ["Axiales (o «estrella»)", "Un factor en ±α y todos los demás en 0; son 2k puntos", "Términos cuadráticos puros (la curvatura de cada factor)"],
    ], left=(0, 1, 2)))
    s.append(img("fig_axiales.png", "Figura A. Central compuesto con dos factores. Los puntos axiales (triángulos) caen sobre los ejes, a distancia α del centro; α es mayor que 1 en el diseño «de estrella» y vale 1 cuando los axiales caen sobre las caras del cuadrado."))
    s.append(H4("Qué significa lo que hay entre paréntesis"))
    s.append(UL([
        "**Puntos axiales.** Son esos puntos de estrella. Para ellos hay que poder mover un factor «más allá» de ±1 (o, en la versión sobre las caras, ponerlo en ±1 con los demás en el centro) y, además, poder fijar cada factor en el nivel 0.",
        "**B de dos niveles.** El caudal de alimentación B solo admite 40 o 60 rpm, y el almidón T solo «bajo» o «alto». No existe un valor intermedio ni uno más allá: ni tienen punto central ni punto axial. "
        "Un central compuesto, que necesita tres niveles de cada factor, no se puede armar para B y T.",
    ]))
    s.append(H4("Por qué no se usó: cuatro razones"))
    s.append(OL([
        "**B y T no tienen tres niveles** (lo anterior). Solo se podría hacer superficie de respuesta en los cuatro factores continuos (A, C, D y E), y repetirla en cada combinación de B y T.",
        "**El tamaño.** Para los cuatro continuos, un central compuesto tiene 2<sup>4</sup> = 16 factoriales, 2 × 4 = 8 axiales y al menos un punto central: unas 25 corridas o más. Repetirlo en cada una de las 4 combinaciones de B y T da unas 100 corridas, frente a un máximo de 40.",
        "**La zona de linealidad.** Los niveles del taller ya están separados la «diferencia máxima» que el caso permite para suponer linealidad (ver la respuesta a C23). "
        "Un punto axial con α > 1 caería fuera de ±1, es decir, fuera de esa zona, y en E se saldría del rango del caso (200 l/min es su límite inferior).",
        "**El objetivo de la primera tanda.** No es modelar curvatura, sino saber qué factores actúan y si alguno interactúa con el almidón. La superficie de respuesta es una etapa posterior, "
        "cuando ya se sabe qué factores importan: es la estrategia **secuencial** de Montgomery (cap. 11, §11-1: primero un modelo de primer orden lejos del óptimo, después el ascenso más pronunciado y, solo cerca del óptimo, un modelo de segundo orden).",
    ]))
    s.append(P("En resumen: la superficie de respuesta responde a una pregunta (¿dónde está el óptimo y cómo es la curva?) que viene después de la que hace este taller (¿qué factores importan y hay interacción con el ruido?)."))
    return "\n".join(s)


def r_c10():
    s = [encabezado(10, "Por qué se descartan las parcelas divididas")]
    s.append(P("Un diseño de **parcelas divididas** (*split-plot*) es un diseño de **aleatorización restringida**. Se usa cuando un factor es difícil o caro de cambiar: ese factor se fija por tandas "
               "(la **parcela completa**), y los demás factores se cambian libremente dentro de cada tanda (las **subparcelas**). Es lo que dice la diapositiva 37 del curso («Diseño por parcelas»: "
               "aleatorización restringida cuando algunos factores son difíciles o costosos de modificar y otros no) y lo que describe Montgomery en el cap. 13, §13-4."))
    s.append(P("Esa comodidad tiene un precio. Hay **dos aleatorizaciones** y, por tanto, **dos términos de error** distintos: uno para la parcela completa y otro para la subparcela. Los factores de parcela completa "
               "se estiman con menos precisión y con pocos grados de libertad de error; analizar un diseño así como si fuera completamente aleatorizado subestima el error de esos factores "
               "(Montgomery, cap. 13, §13-4, reglas prácticas)."))
    s.append(TABLA(["", "En el simulador del taller", "En la planta real"], [
        ["¿Hay un factor difícil de cambiar?", "No: cambiar cualquier factor cuesta lo mismo (mover una barra o un botón).", "Sí, el lote de harina (T): no se cambia de lote en cada corrida."],
        ["¿Se puede aleatorizar por completo?", "Sí.", "No sin un costo alto; sería natural usar el lote como parcela completa."],
        ["¿Conviene el diseño?", "No: no hay motivo para pagar el precio de dos errores.", "Sí, tendría sentido."],
    ], left=(0, 1, 2)))
    s.append(P("**Qué quiere decir «no cumple el requisito».** Que no se da la condición que justifica el diseño (un factor difícil de cambiar). Dicho con honestidad: no es que el diseño sea malo para este problema en general; "
               "en la **planta real** sí tendría sentido, con el lote de harina como parcela completa. En el **simulador**, donde todo se cambia con la misma facilidad, aleatorizar por completo es mejor."))
    s.append(H4("Por qué tampoco los otros dos descartados"))
    s.append(UL([
        "**Diseños de mezclas.** Sus factores son proporciones de una mezcla que suman 100 % (Montgomery, §11-5). Aquí A a E no son proporciones que sumen 100 %: se pueden cambiar de forma independiente.",
        "**Factoriales 3<sup>k</sup>.** Con cinco factores a tres niveles harían 3<sup>5</sup> = 243 corridas, frente al máximo de 40; y B y T solo tienen dos niveles.",
    ]))
    return "\n".join(s)


def r_c12():
    s = [encabezado(12, "Cómo se llega a los nueve criterios y a sus pesos")]
    s.append(P("La respuesta va paso a paso, como se razonó. Primero, qué quiere saber el experimento; después, qué criterios salen de ahí; por último, por qué cada uno pesa lo que pesa. "
               "Desde ya, una aclaración: **los pesos son juicio del equipo**, no una medición. Lo que sí se puede mostrar es que cada peso tiene una razón."))
    s.append(H4("Paso 1. Se parte de lo que pide el caso y del modelo de respuesta"))
    s.append(P("El caso pide dos cosas a la vez: **reducir la variabilidad** que el almidón (T) transmite a la densidad y **centrar** la densidad en 460 g/dm³ (tolerancia ± 20). "
               "Con el modelo de respuesta de la diapositiva 16 y de Montgomery §11-7.2, esas dos mitades se traducen en dos ecuaciones:"))
    s.append(EQ(r"E_z(y)=\beta_0+\sum_i\beta_ix_i+\sum_{i\lt j}\beta_{ij}x_ix_j,\qquad V_z(y)=\sigma_z^2\Big(\gamma+\sum_i\delta_ix_i\Big)^2+\sigma^2"))
    s.append(UL([
        "La **varianza transmitida** depende de las $\\delta_i$, las interacciones control × ruido. Sin estimarlas no hay ninguna palanca para reducir la variabilidad. De aquí sale el **criterio C1**.",
        "La **media** depende de los efectos principales (**C2**) y de las interacciones entre controles (**C3**).",
    ]))
    s.append(H4("Paso 2. Qué tan bien se estima lo que importa"))
    s.append(P("Dos diseños pueden estimar lo mismo con calidad distinta. Un efecto «aliado» con otro no se puede separar de él; si el alias es una interacción de orden alto (poco probable), se puede ignorar: **C4** (pureza de alias de orden superior). "
               "Y la **precisión** decide si un efecto pequeño se distingue del ruido: **C5** (grados de libertad de error y error estándar)."))
    s.append(H4("Paso 3. Las restricciones"))
    s.append(P("El caso impone un máximo de 40 corridas por costo y para no interferir con la producción, y conviene guardar corridas de reserva para confirmar: **C6** (economía de corridas y reserva)."))
    s.append(H4("Paso 4. Lo que necesita el análisis posterior"))
    s.append(P("Para optimizar hacen falta los dos modelos, el de la media y el de la varianza: **C7**. Y cada diseño supone algo (como mínimo que las interacciones de orden alto son despreciables), "
               "así que se compara qué supuestos exige: **C8**."))
    s.append(H4("Paso 5. Que se pueda defender con la bibliografía del curso"))
    s.append(P("En un curso, la elección debe poder respaldarse con los libros: **C9** (respaldo bibliográfico)."))
    s.append(H4("Los nueve criterios, con su peso y la razón del peso"))
    rows = [
        ["C1 Interacciones control × ruido estimables y libres", "25", "medido", "La tarea es que la densidad sea insensible al almidón. Los $\\delta_i$ son la única palanca para reducir la varianza. Es el objetivo central."],
        ["C2 Efectos principales libres", "15", "medido", "Es la otra mitad de la tarea: la media hoy está en 470,13 y debe llegar a 460 ± 20; para moverla se usan los efectos principales. Pesa menos que C1 porque ajustar la media suele requerir un solo factor de ajuste, mientras que reducir la varianza depende de que existan interacciones concretas."],
        ["C3 Interacciones control × control libres", "10", "medido", "Entran en la media; si se omiten, sesgan el modelo y el punto óptimo. En un extrusor son plausibles (temperatura, humedad y caudal están ligados). Pesa menos que C2 por el principio de jerarquía: los efectos principales son más probables que los dobles."],
        ["C4 Pureza de alias de orden superior", "5", "medido", "Refina C1–C3: esos ya premian estar libre de alias de orden 2 o menor; C4 solo distingue alias de orden 3 de los de orden 4 o más. Por el principio de esparcidad de efectos, las interacciones triples rara vez importan."],
        ["C5 Precisión: gl de error y error estándar", "10", "mixto", "Decide si un $\\delta_i$ pequeño se distingue del ruido, y de eso depende el modelo de varianza. No pesa más porque se solapa en parte con C6 (más corridas dan más precisión)."],
        ["C6 Economía de corridas y reserva", "15", "medido", "Es una restricción explícita del caso. Pesa igual que C2 por eso. No pesa más porque todos los candidatos ya cumplen el límite (la factibilidad es un filtro, no un criterio): C6 solo premia la holgura y la posibilidad de ir por etapas."],
        ["C7 Modelos de media y varianza para optimizar", "10", "juicio", "Se necesitan ambos modelos. Pesa moderado porque se solapa con C1 y C2: si esos dan 5, C7 suele seguir."],
        ["C8 Supuestos que exige", "5", "juicio", "Todos los diseños suponen algo. Las diferencias importan, pero son de segundo orden y el puntaje es de juicio."],
        ["C9 Respaldo bibliográfico del curso", "5", "juicio", "El respaldo bibliográfico no hace técnicamente mejor a un diseño; por eso es de los pesos menores."],
    ]
    s.append(TABLA(["Criterio", "Peso", "Tipo", "Por qué ese peso"], rows, left=(0, 3)))
    s.append(P("**Tipo.** «Medido» quiere decir que el puntaje sale de una fórmula con las propiedades del diseño (por ejemplo, cuántas interacciones control × ruido quedan libres de alias); "
               "«juicio», que el puntaje se razona con una rúbrica; «mixto», que combina las dos cosas."))
    s.append(H4("Cómo se asignaron los pesos: cuatro niveles y una comprobación por bloques"))
    s.append(P("Los pesos no se pusieron uno por uno al azar. Primero se ordenaron los criterios en **cuatro niveles de importancia**:"))
    s.append(TABLA(["Nivel", "Criterios", "Peso de cada uno", "Idea"], [
        ["(i) Objetivo central", "C1", "25", "La robustez frente a T es la razón de ser del experimento."],
        ["(ii) Lo que el caso pide o impone de forma explícita", "C2, C6", "15", "Centrar la media y respetar el máximo de 40 corridas."],
        ["(iii) Calidad del modelo con que se va a optimizar", "C3, C5, C7", "10", "Un buen modelo de media y de varianza."],
        ["(iv) Refinamientos", "C4, C8, C9", "5", "Importan, pero son de segundo orden."],
    ], left=(0, 1, 3)))
    s.append(P("Después se comprobó que el **balance por bloques** tuviera sentido:"))
    s.append(TABLA(["Bloque", "Criterios", "Peso del bloque"], [
        ["Varianza", "C1", "25"], ["Media", "C2 + C3", "25"], ["Calidad de la estimación", "C4 + C5", "15"], ["Recursos", "C6", "15"],
        ["Optimización", "C7", "10"], ["Supuestos y respaldo", "C8 + C9", "10"], ["<b>Total</b>", "", "<b>100</b>"],
    ], left=(0, 1)))
    s.append(P("La varianza (25) y la media (25) pesan lo mismo. Eso refleja las dos mitades de la tarea del caso: minimizar la variabilidad y mantener la densidad centrada en 460. "
               "C1 es el mayor peso individual, pero no la mayoría: la elección no descansa en un solo criterio."))
    s.append(H4("Cómo se puntúa: las rúbricas"))
    s.append(TABLA(["Criterio", "Cómo se puntúa (de 1 a 5)"], [
        ["C1", "1 + 4·(interacciones control × ruido libres de alias de orden ≤ 2)/5 con estimación directa; 2 si solo hay evidencia indirecta o si están aliadas con interacciones control × control; 1 si no se estiman."],
        ["C2", "1 + 4·(efectos principales libres)/6."],
        ["C3", "1 + 4·(interacciones control × control libres)/10."],
        ["C4", "Orden mínimo de alias de las interacciones dobles: 4 o más → 5; 3 → 3; 2 → 1."],
        ["C5", "5 = N ≥ 32 con al menos 10 gl de error no contaminado por T; 2 = N = 16 o error parcialmente contaminado; 1 = error contaminado por el ruido."],
        ["C6", "Primera tanda de 16 → 5; 16 + 16 por etapas con 8 de reserva → 4; 32 en una tanda + 8 → 3; 36 + 4 → 2; 40 sin reserva → 1."],
        ["C7", "5 = modelo de respuesta con interacciones control × ruido libres que da media y varianza; 3 = modelos posibles pero con alias o baja precisión; 1 = solo media."],
        ["C8", "5 = solo exige triples despreciables; 3 = además deja pares de dobles ambiguos; 2 = exige interacciones control × control despreciables o T balanceado al azar; 1 = exige aditividad, lo que contradice el objetivo."],
        ["C9", "5 = recomendado por Montgomery (arreglo combinado); 4 = propuesto en Gutiérrez–De la Vara/Taguchi o estándar del curso; 3 = clásico pero no orientado a robustez; 2 = contrario al objetivo."],
    ], left=(0, 1)))
    s.append(H4("Ejemplo: cómo sale el total de D1 y de D2"))
    s.append(P("El total es el promedio ponderado $S_i=\\sum_j w_js_{ij}\\big/\\sum_j w_j$. Con los pesos (25, 15, 10, 5, 10, 15, 10, 5, 5) y los puntajes de D1 (5, 5, 5, 5, 5, 3, 5, 5, 5):"))
    s.append(EQ(r"S_{D1}=\frac{25\cdot5+15\cdot5+10\cdot5+5\cdot5+10\cdot5+15\cdot3+10\cdot5+5\cdot5+5\cdot5}{100}=\frac{470}{100}=" + m(V["tot_D1"], 2)))
    s.append(P("Con los puntajes de D2 (5, 5, 5, 3, 5, 3, 5, 5, 4) el numerador es 455, y el total, " + n(V["tot_D2"], 2) + ". La diferencia de 15 puntos de numerador sale de C4 (5 frente a 3, con peso 5: 10 puntos) y de C9 (5 frente a 4, con peso 5: 5 puntos)."))
    s.append(CAJA([
        "El análisis de sensibilidad se quitó del informe (comentario C14), pero **existe** y puede contestarse de palabra:",
        "• D1 queda **primero en los siete escenarios de pesos** probados (los pesos base, pesos iguales, economía doble y triple, C1 a la mitad, sin C4 y sin C1).",
        "• Con **20 000 vectores de pesos al azar**, D1 gana el 98,8 % de las veces.",
        "• Sin el criterio C1 (el de mayor peso), D1 sigue ganando, con 4,60.",
        "• Hay un punto menos firme y conviene decirlo: la ventaja de D1 sobre D2 es de solo 0,15 puntos; lo firme es que gana la familia de diseños de 32 corridas con alta resolución.",
    ], titulo="Si un lector pregunta si los pesos se escogieron a la medida"))
    s.append(P("Fuente de todas las cifras de la caja: `codigo/seleccion/resultado_seleccion.txt` y `render_seleccion.py`. Los pesos y los puntajes de juicio (C5, C7, C8, C9) siguen siendo criterio del equipo; "
               "el análisis de sensibilidad mide cuánto depende la elección de ellos, no los valida."))
    return "\n".join(s)


def r_c19():
    s = [encabezado(19, "¿Qué son parámetros ortogonales?")]
    ej = V["ej22"]
    s.append(P("**Sí: es exactamente el producto punto del álgebra lineal.** Cada término del modelo tiene una columna de −1 y +1 con una entrada por corrida. La columna de un efecto principal repite el nivel de ese factor en cada corrida; "
               "la de una interacción es el **producto, corrida por corrida,** de las columnas de sus factores. Dos columnas $\\mathbf x_i$ y $\\mathbf x_j$ son **ortogonales** si"))
    s.append(EQ(r"\mathbf x_i\cdot\mathbf x_j=\sum_{u=1}^{N}x_{iu}\,x_{ju}=0"))
    s.append(P("es decir, si al multiplicarlas fila por fila y sumar da cero: tantas corridas en que coinciden como en que difieren."))
    s.append(H4("Un ejemplo pequeño: el 2² con las columnas A, B y AB"))
    s.append(TABLA(["Corrida", "A", "B", "AB = A·B"], [[i + 1, ej["A"][i], ej["B"][i], ej["AB"][i]] for i in range(4)], cls="peq"))
    s.append(EQ(r"A\cdot B=(-1)(-1)+(1)(-1)+(-1)(1)+(1)(1)=0,\quad A\cdot AB=-1-1+1+1=0,\quad B\cdot AB=-1+1-1+1=0"))
    s.append(P("Las tres columnas son ortogonales entre sí, y cada una con ella misma da $4=N$. En el caso del taller ocurre lo mismo con 32 corridas."))
    s.append(H4("Qué se comprobó en el diseño 2<sup>6−1</sup> del taller"))
    s.append(P(f"Con la matriz de las 32 corridas se construyó la matriz $X$ con las {V['ort_columnas']} columnas del modelo completo (la media, 6 efectos principales y 15 interacciones dobles; son los «22 parámetros» del informe) "
               f"y se calculó $X'X$. El resultado es exactamente $X'X=32\\,I$: los elementos fuera de la diagonal valen {n(V['ort_max_fuera_diagonal'], 0)} (máximo en valor absoluto) y los de la diagonal valen 32. "
               "Es decir, **las 21 columnas de los términos son ortogonales entre sí y a la columna de la media.**"))
    s.append(H4("Qué consecuencias tiene"))
    s.append(UL([
        "**Cada efecto se estima con independencia de los demás.** Como $\\hat\\beta=(X'X)^{-1}X'y=\\tfrac1{32}X'y$, cada coeficiente es el producto punto de su columna con $y$, dividido por 32, y no depende de qué otros términos estén en el modelo.",
        f"**Todos tienen la misma varianza**, $\\sigma^2/32$. Con el cuadrado medio del error del modelo completo, $MS_E={n(MSE_C, 2)}$, el error estándar de cada coeficiente es $\\sqrt{{{m(MSE_C, 2)}/32}}={m(V['EE_coef_completo'], 4)}$ (el 1,65 de las tablas).",
        "**Quitar un término no cambia la estimación de los otros.** Por eso el modelo reducido M1 conserva exactamente los mismos coeficientes que tenían esos términos en el modelo completo (por ejemplo, 13,89 para A).",
        "**Las sumas de cuadrados se suman sin solaparse**, y cada una es $SS=N\\hat\\beta^2$: el efecto $A$, con coeficiente $13{,}89$, aporta $32\\cdot13{,}89^2\\approx6\\,174$. "
        f"Sumando las 31 sumas de cuadrados de la Tabla 6 (antes Tabla 7, efectos y alias) se obtiene {n(V['suma_SS_31_efectos'], 2)}, que es la suma de cuadrados total.",
    ]))
    s.append(P("**Ortogonales no es lo mismo que sin alias.** En una fracción como la 2<sup>6−1</sup>, la columna de T es *idéntica* a la del producto ABCDE: son alias. "
               "Los 31 contrastes del diseño se reparten en 31 parejas de efectos aliados, y el modelo de 22 parámetros toma un representante de cada pareja que importa (el de menor orden), con el supuesto de que sus alias de orden alto son despreciables. "
               "Lo que se verificó arriba es la ortogonalidad de esos 22 representantes."))
    return "\n".join(s)


def r_c23():
    s = [encabezado(23, "«La zona en que el caso admite linealidad»")]
    s.append(P("La Tabla 1 del caso da, para cada factor continuo, dos cifras: una **diferencia mínima** (la separación mínima entre niveles para que el efecto se note) y una **diferencia máxima** "
               "(la mayor separación con la que todavía se puede suponer que la respuesta cambia en línea recta). Los niveles del taller aparecen en la Tabla 3 del informe (antes Tabla 4)."))
    s.append(H4("Por qué importa"))
    s.append(P("Un diseño de dos niveles solo ve **dos puntos** de cada factor y traza una recta entre ellos. Si los niveles están demasiado lejos y la relación real es curva, esa recta no representa lo que pasa en medio ni cerca de los extremos: "
               "el efecto estimado es una pendiente promedio que engaña."))
    s.append(img("fig_linealidad.png", "Figura B. Izquierda: niveles muy separados sobre una relación curva; la recta (naranja) se aparta de la curva en el centro. Derecha: niveles dentro de la zona casi lineal; la recta describe bien la curva."))
    s.append(P("Por eso hay dos fuerzas opuestas al elegir la separación. Más separación da **más señal** (el efecto es más grande frente al ruido); demasiada rompe la **linealidad**. "
               "El caso fija el límite: la diferencia máxima. Los niveles del taller se separaron justo esa diferencia máxima, **la mayor señal posible sin salir de donde el propio caso dice que la recta vale**:"))
    rows = [[f, v, r, d, f"{n(a, 0)} y {n(b, 0)}", n(sep, 0)] for f, v, r, d, a, b, sep in V["niveles"]]
    s.append(TABLA(["Factor", "Variable", "Rango del caso", "Dif. mín. / máx.", "Niveles −1 y +1", "Separación"], rows, left=(1,)))
    s.append(P("Por ejemplo, en la grasa (A) el caso dice que no conviene separar los niveles más de 2 puntos porcentuales; los niveles son 1 y 3 %, que están a 2 puntos. "
               "Los niveles quedan centrados en las condiciones actuales (A = 2, C = 80, D = 85, E = 250), la región de operación conocida. "
               "Una consecuencia: lo que el experimento dice solo vale dentro de esa región; fuera de ella no hay datos ni garantía de linealidad (se retoma en C99)."))
    return "\n".join(s)


def r_c25():
    s = [encabezado([25, 75], "¿El supuesto σ<sub>z</sub>² = 1 (lotes 50/50) es del taller o propio?")]
    s.append(P("**Es propio.** El caso no dice qué proporción de los lotes de harina es de almidón bajo o alto. Pero se puede argumentar: "
               "el almidón T se codifica como −1 (bajo) y +1 (alto). Si los dos niveles son igual de frecuentes, el valor esperado de $z$ es 0 y su varianza es 1:"))
    s.append(EQ(r"E(z)=\tfrac12(-1)+\tfrac12(+1)=0,\qquad V(z)=\sigma_z^2=\tfrac12(-1)^2+\tfrac12(+1)^2=1"))
    s.append(P("Es el supuesto **neutro** cuando no hay información: no favorece ningún nivel. Montgomery (§11-7.2) pide que $\\sigma_z^2$ se conozca o se suponga y señala que, si los niveles ±1 del ruido se fijaron a ±1 desviación estándar, vale 1."))
    s.append(H4("Importa menos de lo que parece"))
    s.append(P(f"La **brecha** entre almidón bajo y alto, $2|\\gamma|={m(V['brecha'], 2)}$, y la conclusión de que **ningún control la reduce** no dependen de $\\sigma_z^2$. "
               f"Solo dependen de él dos cifras: la «desviación total» ({n(V['mezcla_sd_max'], 2)}) y la media con mezcla ({n(mezcla(0.5)[0], 2)})."))
    s.append(H4("El hallazgo que explica la inconsistencia con el histórico"))
    s.append(P("Si una fracción $p$ de los lotes tiene almidón alto, entonces $E(T)=2p-1$ y $V(T)=4p(1-p)$. Con M1, en las condiciones actuales, usando $\\gamma$ y $MS_E$ de M1:"))
    s.append(EQ(r"\text{media}=" + m(M1["b0"], 2) + r"\;" + m(G1, 2) + r"\,(2p-1)\;=\;" + m(M1["b0"], 2) + r"-" + m(abs(G1), 2) + r"\,(2p-1)"))
    s.append(EQ(r"\text{desviación}=\sqrt{4\,(" + m(abs(G1), 2) + r")^2\,p(1-p)+(" + m(S1, 2) + r")^2}"))
    rows = [[n(p, 2), n(mu, 2), n(sd, 2)] for p, mu, sd in V["mezcla_tabla"]] + [["histórico del caso", n(V["historico"][0], 2), n(V["historico"][1], 2)]]
    s.append(TABLA(["p (fracción con T alto)", "Media predicha (g/dm³)", "Desviación (g/dm³)"], rows, cls="peq", left=(0,), sel=(5,)))
    s.append(img("fig_mezcla.png", "Figura C. Media y desviación predichas por M1 en las condiciones actuales según la fracción p de lotes con almidón alto, frente al histórico del caso (línea naranja)."))
    s.append(UL([
        f"**La desviación máxima posible es {n(V['mezcla_sd_max'], 2)}** (con p = 0,5), menor que la histórica de {n(V['historico'][1], 2)}.",
        f"**La media máxima posible es {n(V['mezcla_mu_max'], 2)}** (con p = 0, todo almidón bajo), menor que la histórica de {n(V['historico'][0], 2)}. Para que la media predicha fuera 470,13 haría falta p = {n(V['p_para_media_hist'], 3)}, que es negativo: imposible.",
    ]))
    s.append(P("Es decir, **ninguna proporción de lotes reproduce el histórico**. La planta tiene más variación que la de los dos niveles de almidón del simulador. "
               "Algunas posibles razones (no comprobadas con estos datos): los controles no están siempre en sus valores nominales, el almidón es continuo y no de dos niveles, y hay otras causas del diagrama causa-efecto del caso. "
               "Por eso la diferencia se declara como **limitación** y no se «ajusta» $p$: ajustar $p$ para forzar el histórico daría un número sin sentido."))
    s.append(P("*(C75 es la misma pregunta, hecha en la sección 4.9, antes 4.10; esta respuesta sirve para las dos.)*"))
    return "\n".join(s)


def r_c27():
    s = [encabezado(27, "Cómo se construyen las hipótesis, con ejemplo")]
    s.append(P("La idea es simple: **cada término del modelo tiene un parámetro**, y para cada uno se pregunta si ese término hace algo. La hipótesis nula dice que no (el parámetro vale cero) y la alterna, que sí. "
               "Se sigue el mismo camino de tres pasos para todos los términos."))
    s.append(H4("Los tres pasos"))
    s.append(OL([
        "**Qué pregunta física responde el término.** Un efecto principal pregunta si el factor, por sí solo, mueve la densidad. Una interacción control × control pregunta si el efecto de un control depende del nivel de otro. Una interacción control × ruido pregunta si el efecto del almidón depende del nivel del control.",
        "**El estadístico.** Con dos niveles codificados −1/+1, cada término tiene 1 grado de libertad y su suma de cuadrados es $SS_{\\text{término}}=N\\hat\\beta^2$ (ver C19). El estadístico es $F_0=MS_{\\text{término}}/MS_{\\text{error}}$, con $MS_{\\text{término}}=SS_{\\text{término}}$ y el $MS_{\\text{error}}$ del modelo completo, que tiene 10 gl (salen de las interacciones de tres o más factores, que se suponen despreciables).",
        f"**La decisión.** Se rechaza $H_0$ si $P<0{{,}}05$, lo que equivale a $F_0>F_{{0{{,}}05;\\,1,\\,10}}={m(V['F_crit_1_10'], 2)}$.",
    ]))
    s.append(P("En forma de tabla, los tres grupos de términos son:"))
    s.append(TABLA(["Grupo", "H0", "HA", "Qué responde"], [
        ["Efectos principales (6: A, B, C, D, E, T)", "$\\beta_i=0$", "$\\beta_i\\neq0$", "¿El factor mueve la densidad?"],
        ["Interacciones control × control (10)", "$\\beta_{ij}=0$", "$\\beta_{ij}\\neq0$", "¿El efecto de un control depende de otro control?"],
        ["Interacciones control × ruido (5: AT, BT, CT, DT, ET)", "$\\delta_i=0$", "$\\delta_i\\neq0$", "¿El efecto del almidón depende de ese control?"],
    ], left=(0, 3)))
    s.append(H4("Ejemplo 1: la interacción grasa × almidón (AT)"))
    at = dl["AT"]
    s.append(UL([
        "**Pregunta:** ¿el efecto del almidón cambia según la grasa?",
        "**Hipótesis:** $H_0:\\delta_A=0$ frente a $H_A:\\delta_A\\neq0$.",
        f"**Estimación:** $\\hat\\delta_A={m(at['coef'], 3)}$.",
    ]))
    s.append(EQ(r"SS_{AT}=32\cdot(" + m(at["coef"], 3) + r")^2\approx" + m(at["SS"], 2) + r",\qquad F_0=\frac{" + m(at["SS"], 2) + "}{" + m(MSE_C, 2) + r"}\approx" + m(at["F0"], 2) + r",\qquad P=" + m(at["P"], 3)))
    s.append(P("**Decisión:** $P=0{,}835>0{,}05$ y $F_0<4{,}96$: **no se rechaza $H_0$**. No hay evidencia de que la grasa cambie el efecto del almidón."))
    s.append(H4("Ejemplo 2: el almidón (T)"))
    t = dl["T"]
    s.append(UL([
        "**Pregunta:** ¿el almidón mueve la densidad?",
        "**Hipótesis:** $H_0:\\gamma=0$ frente a $H_A:\\gamma\\neq0$.",
        f"**Estimación:** $\\hat\\gamma={m(t['coef'], 2)}$.",
    ]))
    s.append(EQ(r"SS_T=32\cdot(" + m(t["coef"], 2) + r")^2\approx" + m(t["SS"], 0) + r",\qquad F_0=\frac{" + m(t["SS"], 2) + "}{" + m(MSE_C, 2) + r"}=" + m(t["F0"], 2) + r",\qquad P<0{,}001"))
    s.append(P("**Decisión:** $P<0{,}001$: **se rechaza $H_0$**. El almidón sí mueve la densidad (y muchísimo)."))
    s.append(H4("Por qué las cinco δ son «las hipótesis clave»"))
    s.append(P("De todas las hipótesis, solo las de las cinco interacciones control × ruido, $\\delta_A,\\dots,\\delta_E$, son las que, **de rechazarse, darían una palanca para reducir la variabilidad**: "
               "la varianza transmitida $V_z(y)=\\sigma_z^2(\\gamma+\\sum\\delta_ix_i)^2+\\sigma^2$ solo cambia con los controles si algún $\\delta_i\\neq0$. Las demás hipótesis sirven para modelar la media, pero no para robustecer."))
    rows = [[d["termino"], n(d["coef"], 3), n(d["F0"], 2), pv(d["P"])] for d in J["control_x_ruido"]["deltas"]]
    s.append(TABLA(["Término", "$\\hat\\delta$", "F0", "P-Value"], rows, cls="peq", left=(0,)))
    cj = J["control_x_ruido"]["F_conjunta_5_CxN"]
    s.append(P(f"Además de probarlas una por una, se hizo una **prueba conjunta** de las cinco ($H_0:\\delta_A=\\dots=\\delta_E=0$): $SS={n(cj['SS'], 2)}$ con 5 gl, $F_0={n(cj['F0'], 2)}$ y $P={n(cj['P'], 3)}$. Tampoco se rechaza. "
               "Los resultados individuales y el conjunto coinciden: el almidón actúa de forma casi aditiva."))
    return "\n".join(s)


def r_c33():
    s = [encabezado(33, "Puntos centrales y curvatura")]
    s.append(P("**El problema.** Con dos niveles no se distingue una recta de una curva: dos puntos siempre se pueden unir con una recta. "
               "**La solución:** añadir $n_C$ corridas en el **centro** (todos los factores continuos en su punto medio, es decir, 0 en unidades codificadas)."))
    s.append(img("fig_curvatura.png", "Figura D. Izquierda: la relación es lineal y el promedio de los puntos centrales coincide con el de los factoriales. Derecha: hay curvatura y el centro se aparta."))
    s.append(H4("La teoría (Montgomery, cap. 6, §6-6)"))
    s.append(P("Si la relación es lineal, el promedio de los $n_F$ puntos factoriales, $\\bar y_F$, y el de los $n_C$ puntos centrales, $\\bar y_C$, deben coincidir. La diferencia mide la **curvatura**. "
               "Su suma de cuadrados, con 1 grado de libertad, es (ecuación 6-28 de Montgomery):"))
    s.append(EQ(r"SS_{\text{curvatura}}=\frac{n_F\,n_C\,(\bar y_F-\bar y_C)^2}{n_F+n_C}"))
    s.append(P("y contrasta $H_0:\\sum_j\\beta_{jj}=0$ frente a $H_A:\\sum_j\\beta_{jj}\\neq0$, donde $\\beta_{jj}$ son los coeficientes cuadráticos del modelo de segundo orden. "
               "Se prueba la **suma** de los $\\beta_{jj}$ y no cada uno: no se sabe qué factor causa la curvatura, y curvaturas de signo opuesto podrían cancelarse."))
    s.append(P("Una ventaja más: las repeticiones del centro dan un **error puro** con $n_C-1$ grados de libertad, sin gastar réplicas del diseño (ecuación 6-29):"))
    s.append(EQ(r"MS_E=\frac{\sum_{\text{centro}}(y_i-\bar y_C)^2}{n_C-1},\qquad F_0=\frac{SS_{\text{curvatura}}}{MS_E}\sim F_{1,\,n_C-1}"))
    s.append(P("**Un ejemplo de Montgomery (ejemplo 6-6, un 2² con 5 puntos centrales):** $\\bar y_F=40{,}425$, $\\bar y_C=40{,}46$; diferencia $-0{,}035$."))
    s.append(EQ(r"SS_{\text{curvatura}}=\frac{4\cdot5\cdot(-0{,}035)^2}{4+5}=0{,}0027,\qquad MS_E=\frac{0{,}1720}{4}=0{,}0430,\qquad F_0=0{,}06"))
    s.append(P("No hay curvatura, y el modelo de primer orden basta."))
    s.append(H4("La particularidad del taller"))
    s.append(P("B y T son de dos niveles y **no tienen punto medio**. Por eso el «centro» solo existe en A, C, D y E, y habría **uno por cada combinación de B y T** (cuatro combinaciones). "
               "Esa es la idea del candidato D6 de la selección (D1 más 4 puntos centrales) y de los «puntos centrales para revisar curvatura» que el informe menciona como posible uso de la reserva."))
    s.append(H4("Conexión con la prueba previa"))
    pp = M1["prueba_previa"]
    s.append(P(f"Las condiciones actuales (A = 2, C = 80, D = 85, E = 250, con B = 60) son justo el centro de los cuatro factores continuos. Por eso las dos lecturas de la prueba previa (459,22 y 472,35, con T bajo) "
               f"sirven como una **comprobación débil** de curvatura en la sección 4.9 (antes 4.10): su media, {n(pp['media_observada'], 2)}, frente a la predicción de M1 en ese punto, {n(pp['prediccion']['pred'], 2)} "
               f"(diferencia {n(pp['diferencia'], 2)}; $P={n(pp['P'], 3)}$). No hay indicio de curvatura. Es débil porque solo hay dos datos; "
               f"con ellas, el error puro sería $s^2=(459{{,}}22-472{{,}}35)^2/2={n(V['prev_s2'], 1)}$ con 1 gl ($s={n(V['prev_s'], 2)}$), parecido al $MS_E$ de M1 ({n(MSE1, 2)}), pero con 1 gl dice muy poco."))
    return "\n".join(s)


def r_c40():
    s = [encabezado(40, "«Efectos absolutos contra los cuantiles de una distribución seminormal» (gráfico de Daniel)")]
    s.append(P("**La idea.** Si ningún factor hiciera nada, los 31 efectos estimados serían puro ruido, con distribución **normal de media cero**. Sus **valores absolutos** seguirían entonces una distribución "
               "**seminormal** (*half-normal*): la normal «doblada» sobre el cero, de modo que solo tiene valores positivos."))
    s.append(P("**Cómo se construye.** (1) Se toman los 31 efectos y se pasan a valor absoluto. (2) Se ordenan de menor a mayor. (3) El $i$-ésimo (con $i=1,\\dots,31$) se dibuja contra el **cuantil teórico** de la seminormal:"))
    s.append(EQ(r"q_i=\Phi^{-1}\!\Big(0{,}5+0{,}5\,\frac{i-0{,}5}{31}\Big)"))
    s.append(P(f"donde $\\Phi^{{-1}}$ es la inversa de la función de distribución normal estándar. Para $i=1$ (el efecto más pequeño) $q_1={n(V['q_min'], 4)}$; para $i=31$ (el más grande, T) $q_{{31}}={n(V['q_max'], 4)}$. "
               "Esta es la misma fórmula del código del análisis."))
    s.append(img("fig_daniel.png", "Figura E. Gráfico de Daniel (versión seminormal) de los 31 efectos del taller. Los puntos naranja superan el margen de error ME de Lenth (7,78). La recta punteada sale del origen y está ajustada a los 24 efectos más pequeños, solo como guía visual."))
    s.append(P("**Cómo se lee.** Los efectos que son solo ruido caen sobre una **recta que sale del origen**. Los efectos **activos** se despegan hacia arriba y a la derecha: son más grandes de lo que el ruido produciría. "
               "En el taller se despegan T, A, E y AD."))
    s.append(P("**De dónde viene y por qué «semi».** Es el método de Daniel (1959) para diseños sin réplicas, donde no hay una estimación directa del error: el propio conjunto de efectos pequeños hace de «error». "
               "La gráfica normal de Daniel usa los efectos con su signo (Montgomery, cap. 6, §6-5); la versión seminormal usa los valores absolutos, así que **el signo arbitrario de los efectos** (que depende de cuál nivel se llame −1 o +1) no distorsiona la gráfica, y la recta pasa siempre por el origen."))
    return "\n".join(s)


def r_c48():
    s = [encabezado(48, "R² de predicción, PRESS y la prueba conjunta de los términos eliminados")]
    p1, pc, p2 = V["press_M1"], V["press_MC"], V["press_M2"]
    sst = J["SST"]
    s.append(P("Hay cuatro medidas que responden preguntas distintas. Se definen con $SS_T$ (suma de cuadrados total), $SS_E$ (suma de cuadrados del error), $N=32$ corridas y $p$ parámetros del modelo (incluida la media)."))
    s.append(TABLA(["Medida", "Fórmula", "Qué dice"], [
        ["$R^2$", "$1-SS_E/SS_T$", "Qué parte de la variación explica el modelo **con los mismos datos con que se ajustó**. Siempre sube al añadir términos, aunque no sirvan."],
        ["$R^2$ ajustado", "$1-\\dfrac{SS_E/(N-p)}{SS_T/(N-1)}$", "Como $R^2$, pero penaliza los términos que no aportan: cada término gasta un grado de libertad del error."],
        ["PRESS", "$\\sum_{i=1}^N e_{(i)}^2$", "Suma de cuadrados de los errores de predicción, cada uno con la corrida $i$ **fuera** del ajuste."],
        ["$R^2$ de predicción", "$1-PRESS/SS_T$", "Qué parte de la variación **explicaría el modelo en datos nuevos**."],
    ], left=(0, 1, 2)))
    s.append(H4("Qué es el PRESS y cómo se calcula"))
    s.append(P("Para cada corrida $i$ se hace lo siguiente: se quita esa corrida, se ajusta el modelo con las otras 31, se predice la que se quitó y se anota el error $e_{(i)}=y_i-\\hat y_{(i)}$. "
               "Se repite con las 32 corridas y se suman los cuadrados. Es una validación cruzada «dejando uno fuera»."))
    s.append(P("**No hay que reajustar 32 veces.** Con un solo ajuste se obtiene (Montgomery, cap. 10, §10-7.1, ecuaciones 10-49 y 10-50)"))
    s.append(EQ(r"e_{(i)}=\frac{e_i}{1-h_{ii}},\qquad PRESS=\sum_{i=1}^{N}\left(\frac{e_i}{1-h_{ii}}\right)^2"))
    s.append(P("donde $e_i$ es el residuo ordinario y $h_{ii}$ es el elemento diagonal $i$ de la **matriz sombrero** $H=X(X'X)^{-1}X'$ (la «palanca» de la corrida $i$: cuánto pesa $y_i$ en su propio ajuste). "
               "Una palanca grande agranda el error de predicción."))
    s.append(P(f"En este diseño ortogonal todas las corridas tienen la misma palanca, $h_{{ii}}=p/N$ (se comprobó con la matriz sombrero de M1: mínimo {n(V['h_M1'][0], 4)} y máximo {n(V['h_M1'][1], 4)}). "
               "Entonces el PRESS se reduce a $SS_E/(1-p/N)^2$. **Comprobación con los números del taller:**"))
    s.append(EQ(r"PRESS_{M1}=\frac{" + m(p1["SSE"], 2) + r"}{(1-6/32)^2}=\frac{" + m(p1["SSE"], 2) + "}{" + m((1 - p1["h"]) ** 2, 5) + r"}=" + m(p1["PRESS_calc"], 2)))
    s.append(P("que coincide con el PRESS del informe, 3231,94."))
    s.append(H4("Aritmética con el modelo reducido M1"))
    s.append(EQ(r"R^2=1-\frac{" + m(p1["SSE"], 2) + "}{" + m(sst, 2) + r"}=" + m(p1["R2"] * 100, 2) + r"\,\%"))
    s.append(EQ(r"R^2_{aj}=1-\frac{" + m(p1["SSE"], 2) + r"/26}{" + m(sst, 2) + r"/31}=1-\frac{" + m(MSE1, 2) + "}{" + m(sst / 31, 2) + r"}=" + m(p1["R2aj"] * 100, 2) + r"\,\%"))
    s.append(EQ(r"R^2_{pred}=1-\frac{" + m(p1["PRESS_json"], 2) + "}{" + m(sst, 2) + r"}=" + m(p1["R2pred"] * 100, 2) + r"\,\%"))
    s.append(P("Aquí $SS_T=75\\,301{,}14$ y $SS_E=2\\,133{,}59$ con 26 gl (32 corridas menos 6 parámetros)."))
    s.append(H4("Por qué el modelo completo tiene mejor R² pero peor R² de predicción"))
    s.append(TABLA(["Modelo", "Parámetros $p$", "$SS_E$", "Palanca $p/N$", "$R^2$ (%)", "$R^2$ ajustado (%)", "PRESS", "$R^2$ de predicción (%)"], [
        ["Completo (21 términos)", pc["p"], n(pc["SSE"], 2), n(pc["h"], 4), n(pc["R2"] * 100, 2), n(pc["R2aj"] * 100, 2), n(pc["PRESS_json"], 2), n(pc["R2pred"] * 100, 2)],
        ["M1 (A, D, E, T, AD)", p1["p"], n(p1["SSE"], 2), n(p1["h"], 4), n(p1["R2"] * 100, 2), n(p1["R2aj"] * 100, 2), n(p1["PRESS_json"], 2), n(p1["R2pred"] * 100, 2)],
        ["M2 (M1 + ET)", p2["p"], n(p2["SSE"], 2), n(p2["h"], 4), n(p2["R2"] * 100, 2), n(p2["R2aj"] * 100, 2), n(p2["PRESS_json"], 2), n(p2["R2pred"] * 100, 2)],
    ], left=(0,), cls="peq"))
    s.append(P(f"El modelo completo ajusta mejor los datos que tiene ($SS_E$ de {n(pc['SSE'], 2)} contra {n(p1['SSE'], 2)}), de modo que su $R^2$ es mayor (98,84 % frente a 97,17 %). "
               f"Pero con 22 parámetros para 32 corridas, la palanca de cada corrida es {n(pc['h'], 4)}: cada corrida pesa casi el 69 % en su propio ajuste, y al quitarla el error de predicción se multiplica por $1/(1-{m(pc['h'], 4)})\\approx{m(1/(1-pc['h']), 1)}$. "
               f"En M1 la palanca es {n(p1['h'], 4)} y el factor es solo $\\approx{m(1/(1-p1['h']), 2)}$. Resultado: el PRESS del completo es {n(pc['PRESS_json'], 2)} y el de M1, {n(p1['PRESS_json'], 2)}, y el $R^2$ de predicción baja a 88,15 % frente a 95,71 %. "
               "Eso es **sobreajuste**: los términos que no aportan se «aprenden» el ruido de las 32 corridas y restan capacidad de predecir corridas nuevas. Por eso, al elegir un modelo, se mira el $R^2$ de predicción y no solo el $R^2$."))
    s.append(H4("La prueba conjunta de los términos eliminados"))
    fp = V["F_parcial"]
    s.append(P("Es la prueba $F$ **parcial** o de «**suma de cuadrados extra**» de la regresión (Montgomery, cap. 10, §10-4, ecuaciones 10-35 y 10-36). Compara el modelo reducido con el completo. La hipótesis es "
               "$H_0$: los 16 coeficientes eliminados valen cero, frente a $H_A$: al menos uno es distinto de cero. El estadístico es"))
    s.append(EQ(r"F_0=\frac{(SS_{E,\text{reducido}}-SS_{E,\text{completo}})/(\text{gl eliminados})}{MS_{E,\text{completo}}}=\frac{(" + m(p1["SSE"], 2) + "-" + m(pc["SSE"], 2) + r")/16}{" + m(MSE_C, 2) + r"}=\frac{" + m(fp["SS"], 2) + r"/16}{" + m(MSE_C, 2) + r"}=" + m(fp["F0"], 2)))
    s.append(P(f"con 16 y 10 grados de libertad; $P={n(fp['P'], 3)}$. No se rechaza $H_0$: los 16 términos que se quitaron no aportan, y eliminarlos **no bota información**. Si el denominador fuera el $MS_E$ del modelo reducido (82,06), se mezclaría con los términos eliminados; "
               "por eso se usa el del completo (Montgomery, regla práctica del capítulo 10)."))
    s.append(P("**¿Esta prueba se hace normalmente?** En **regresión**, sí: es estándar para comparar un modelo con una versión reducida. En **informes de diseño de experimentos** lo habitual es llegar al modelo reducido con la gráfica de efectos y el ANOVA, y no reportarla. "
               "Aquí se añadió como comprobación de que la reducción no pierde información. **No es obligatoria**; si se quisiera acortar el informe, se puede quitar sin que cambie ninguna conclusión."))
    return "\n".join(s)


def r_c50():
    s = [encabezado(50, "De dónde sale el término independiente")]
    cr = V["real"]
    s.append(H4("En unidades codificadas: 418,73"))
    s.append(P(f"En unidades codificadas el término independiente es simplemente el **promedio de las 32 densidades**: {n(V['media_y'], 4)}. La razón es que todas las demás columnas (las de ±1) suman cero, así que "
               "$\\hat\\beta_0=\\tfrac1{32}\\sum y_i=\\bar y$. Representa la densidad predicha **en el centro de la región** (todos los factores en 0) **promediando** almidón bajo y alto."))
    s.append(H4("En unidades reales: 666,14"))
    s.append(P("La ecuación en unidades reales se obtiene sustituyendo en la codificada $x_A=(A-2)/1$, $x_D=(D-85)/5$ y $x_E=(E-250)/50$, y agrupando. El almidón sigue codificado (−1 / +1)."))
    s.append(EQ(r"\hat y=418{,}73+13{,}89\,x_A-3{,}61\,x_D-11{,}72\,x_E-43{,}84\,T+4{,}56\,x_Ax_D"))
    s.append(P("Con los coeficientes exactos del análisis:"))
    c1 = {f["SV"]: f["coef"] for f in M1["anova"]}
    s.append(TABLA(["Término real", "Cómo se obtiene", "Resultado"], [
        ["$A\\cdot D$", "$4{,}5639/(1\\cdot5)$", n(cr["AD"], 4)],
        ["$D$", "$-3{,}6123/5-4{,}5639\\cdot2/5$", n(cr["D"], 4)],
        ["$A$", "$13{,}8906-4{,}5639\\cdot85/5$", n(cr["A"], 4)],
        ["$E$", "$-11{,}7228/50$", n(cr["E"], 4)],
        ["Constante", f"$418{{,}}7253-13{{,}}8906\\cdot2-(-3{{,}}6123)\\cdot85/5-(-11{{,}}7228)\\cdot250/50+4{{,}}5639\\cdot2\\cdot85/5$", n(cr["const"], 4)],
        ["$T$", "no cambia (sigue codificado)", n(cr["T"], 4)],
    ], left=(0, 1)))
    s.append(P("La constante resulta de reunir todos los términos que no multiplican ninguna variable al sustituir: "
               "$418{,}7253-27{,}7813+61{,}4088+58{,}6142+155{,}1731=666{,}1400$."))
    s.append(P("**Qué significa.** 666,14 es el valor de la ecuación en $A=0$, $D=0$ y $E=0$ (con $T=0$): un punto muy fuera de la región ensayada (grasa 1 a 3 %, temperatura 80 a 90 °C, agua 200 a 300 l/min), **sin significado físico**. "
               "Solo sirve para que la ecuación dé bien **dentro** de la región, donde se cumple. Comprobación: con las condiciones actuales y almidón bajo ($A=2$, $D=85$, $E=250$, $T=-1$) la ecuación real da"))
    s.append(EQ(r"666{,}1400-63{,}6959\cdot2-2{,}5480\cdot85-0{,}2345\cdot250+43{,}8433+0{,}9128\cdot2\cdot85\approx" + m(V["real_en_actuales_Tbajo"], 2)))
    s.append(P("que es la predicción de M1 en esas condiciones (462,57). Con los cuatro decimales de la ecuación del informe el resultado coincide con la ecuación codificada."))
    return "\n".join(s)


def r_c57():
    s = [encabezado(57, "Cómo entra la potencia en este diseño")]
    pt = V["pot"]
    s.append(P("**Qué es la potencia.** Es la probabilidad de **detectar un efecto que de verdad existe**. Se mira junto con el nivel de significación $\\alpha$ (la probabilidad de declarar un efecto que no existe). "
               "Los dos errores posibles de una prueba son: declarar un efecto que no existe ($\\alpha$) y no ver uno que sí existe ($\\beta$); la potencia es $1-\\beta$."))
    s.append(P("**Cómo se usa normalmente.** Antes del experimento, para decidir cuántas réplicas hacen falta para detectar un efecto de cierto tamaño. "
               "**Aquí al revés:** el tamaño del experimento estaba fijado (32 corridas, de un máximo de 40), así que la potencia se calcula **después**, para responder: *¿qué tamaño de efecto era capaz de detectar este experimento?*"))
    s.append(H4("El cálculo"))
    s.append(P(f"Un coeficiente se detecta como distinto de cero cuando su estimación supera, en valor absoluto, $t_{{0{{,}}025;10}}\\cdot EE$. Para que eso ocurra con probabilidad del 80 % cuando el valor verdadero es $\\beta$, hace falta (aproximación con la distribución $t$ central)"))
    s.append(EQ(r"\beta_{\text{detectable}}=\big(t_{0{,}025;10}+t_{0{,}20;10}\big)\cdot EE=(" + m(pt["t975"], 3) + "+" + m(pt["t80"], 3) + r")\cdot" + m(pt["ee"], 2) + "=" + m(pt["det"], 2)))
    s.append(P(f"donde $EE={n(pt['ee'], 2)}$ es el error estándar de un coeficiente en el modelo completo ($\\sqrt{{MS_E/32}}$) y 10 gl son los del error. El 5,13 es una **aproximación** habitual; la potencia exacta usa la $t$ no central. "
               f"En términos de efecto (el doble del coeficiente), son {n(pt['efecto_det'], 2)} g/dm³."))
    s.append(H4("Por qué importa"))
    s.append(P("«**No significativo**» **no prueba** «no existe»: podría ser falta de precisión. Este cálculo contesta esa duda: una interacción control × ruido de **5,13 o más** se habría visto con 80 % de probabilidad. "
               f"Y 5,13 es solo el {n(pt['frac_gamma'] * 100, 1)} % del efecto del almidón ($|\\gamma|={n(abs(G1), 2)}$)."))
    s.append(P(f"Lo que pudo escaparse es **demasiado pequeño para servir.** Una $\\delta$ de 5 cambiaría la brecha entre los dos extremos del control en $4\\delta\\approx{pt['delta5_cambio_brecha']}$ g/dm³ (la brecha en el nivel $x$ del control es $2|\\gamma+\\delta x|$; entre $x=-1$ y $x=+1$ cambia en $4\\delta$), "
               f"frente a una brecha de {n(V['brecha'], 1)}. Una reducción de 20 sobre 87,7 deja la brecha lejos de los 40 de ancho de la tolerancia."))
    s.append(CAJA(["Lectura: con 32 corridas el experimento era sensible a interacciones control × ruido del 12 % del efecto del almidón. Si hubiera una palanca útil, se habría visto. Por eso el resultado «ninguna $\\delta$ significativa» es informativo y no un simple «no se pudo ver»."]))
    return "\n".join(s)


def r_c62():
    s = [encabezado([62, 63], "Importancia de la sección 4.8 (modelos de media y de varianza) y qué se conserva")]
    d2 = {f["SV"]: f for f in M2["anova"]}
    g2, de2 = d2["T"]["coef"], d2["ET"]["coef"]
    s.append(P("**Por qué importa.** Es el paso que convierte el modelo ajustado en las **dos ecuaciones del diseño robusto**: la media $E_z(y)$, que se usa para **centrar**, y la varianza $V_z(y)$, que se quiere **minimizar**. "
               "Es el «modelo de respuesta» del **arreglo único** de las diapositivas del curso (diapositivas 23, 24 y 28: modelo de respuesta, varianza transmitida y ejemplo de propagación del error, POE) y de Montgomery §11-7.2 (págs. 488–500)."))
    s.append(EQ(r"E_z(y)=" + m(M1["b0"], 2) + r"+13{,}89A-3{,}61D-11{,}72E+4{,}56AD,\qquad V_z(y)=\sigma_z^2\gamma^2+\sigma^2=1\cdot(" + m(abs(G1), 2) + r")^2+" + m(MSE1, 2) + r"=" + m(G1 ** 2 + MSE1, 2)))
    s.append(P(f"En el taller, la ecuación de la varianza de M1 sale **constante**: no contiene ningún control. Esa es la **demostración formal** de que ninguna receta reduce la variabilidad que el almidón transmite (desviación total $\\sqrt{{{m(G1 ** 2 + MSE1, 2)}}}={n(V['mezcla_sd_max'], 2)}$ en cualquier receta). "
               f"En M2 (el modelo exploratorio con ET) sí hay un control en la varianza: $V_z(y)=\\sigma_z^2(\\gamma+\\delta_Ex_E)^2+\\sigma^2$ con $\\gamma={m(g2, 2)}$ y $\\delta_E={m(de2, 2)}$; la pendiente del almidón es menor en valor absoluto con $E=200$ l/min."))
    s.append(P("Las tablas de media, brecha y desviación por combinación de A, D y E (Tablas 15 y 16, antes 16 y 17) son el equivalente, **calculado con el modelo**, de la tabla que daría un arreglo cruzado de Taguchi (diapositivas 13–15)."))
    s.append(CAJA(["**Recomendación (para decidir después de estudiar el tema):** conservar la sección 4.8. Es de lo más propio del tema «diseño robusto» de todo el informe. "
                   "Si se quiere acortar, lo prescindible es la **tabla de M2** (y con ella la sección 4.7 del modelo exploratorio M2), no las ecuaciones de M1."], titulo="Qué conservar (C63)"))
    s.append(H4("Mini-repaso de diseño robusto (una página, con las diapositivas del curso)"))
    s.append(UL([
        "**Control, ruido y señal** (diapositivas 6 y 8). Factores de **control**: se pueden fijar en la operación (A–E). Factores de **ruido**: difíciles de controlar en el uso normal (aquí el almidón T, una variación de materia prima, diapositiva 10). Factor de **señal** o de ajuste: el que usa el usuario para mover la media.",
        "**Clases de factor** (diapositiva 6; Gutiérrez–De la Vara, pp. 300–301): I afecta media y variabilidad; II solo la variabilidad (interactúa con el ruido); III solo la media (factor de ajuste); IV ninguna. El diseño robusto aprovecha sobre todo los de clase II.",
        "**Por qué la clave son las interacciones control × ruido** (diapositiva 16, $y=\\mu+\\alpha x_1+(\\beta+\\gamma x_2)z+\\varepsilon$). La pendiente de la respuesta frente al ruido es $\\beta+\\gamma x_2$: si $\\gamma=0$ es la misma para todo nivel del control (rectas paralelas, panel a de la figura) y nada se puede hacer; si $\\gamma\\neq0$, hay un nivel del control con pendiente casi plana (panel b) y ahí el ruido casi no se transmite (Montgomery §11-7.1: sin interacción control × ruido «no existe problema de diseño robusto»).",
        "**Arreglo cruzado frente a arreglo único o combinado** (diapositivas 14, 25–36). Cruzado: un arreglo interno de controles por un arreglo externo de ruidos (corridas = N₁·N₂); estima todas las interacciones control × ruido. Único o combinado: controles y ruido en un solo fraccionado (el 2<sup>6−1</sup> del taller); menos corridas y estima también interacciones control × control.",
        "**Del modelo a media y varianza** (diapositivas 23–24). Con $E(z)=0$ y $V(z)=\\sigma_z^2$: la media es el modelo sin $z$; la varianza transmitida es $\\sigma_z^2$ por el cuadrado de la pendiente en la dirección del ruido, más $\\sigma^2$. Con las dos ecuaciones se fija $x$ para centrar y minimizar.",
        "**Si no hay interacción** (diapositiva 11, «estrategias para reducir la variación»). Los controles no pueden neutralizar el ruido; queda actuar sobre la fuente del ruido (especificar o segregar la materia prima), además de inspección, control de procesos, bloqueo o ajuste por covariables.",
    ]))
    s.append(img("fig_robusto.png", "Figura F. a) Sin interacción: rectas paralelas, el control no reduce la variación causada por z. b) Con interacción: en un nivel del control la recta es casi plana. c) Datos del taller: agua × almidón (ET), la interacción más grande, con rectas casi paralelas."))
    s.append(P("**Sobre «volver a la sección 4.8 después de aprender el tema» (C63).** Con el repaso, nada de 4.8 desaparece: sus dos ecuaciones son exactamente el modelo de respuesta de la diapositiva 24 con los números del taller."))
    return "\n".join(s)


def r_c67():
    s = [encabezado(67, "Por qué se había incluido la optimización, si el resultado es «malo», y qué sigue")]
    s.append(H4("Por qué estaba"))
    s.append(P(f"La tarea literal del caso es «encontrar las condiciones que **minimizan la variabilidad** y **mantienen centrada** la densidad». La sección traducía el modelo a **recetas concretas**, medía si alguna cumplía la tolerancia "
               f"(brecha de {n(V['brecha'], 2)} frente a 40 de ancho; aun en el escenario más optimista de los intervalos de confianza, {n(V['brecha_optimista'], 2)}) y mostraba que con almidón bajo el proceso queda centrado. "
               "Su finalidad era responder «¿y entonces qué receta uso?». Se quita por alcance. **Lo que se pierde:** la cuantificación de factibilidad y la receta centrada con almidón bajo."))
    s.append(H4("¿El diseño dio malos resultados?"))
    s.append(P("**No.** Un diseño es bueno si responde la pregunta **sin ambigüedad**, no si la respuesta es la deseada. Aquí respondió con claridad: resolución VI, todas las interacciones libres de alias de orden bajo, potencia suficiente "
               "(se habría visto una interacción del 12 % del efecto del almidón), $R^2$ de predicción de 95,71 % y supuestos cumplidos. La respuesta es: **en la región ensayada no hay interacción control × ruido aprovechable.** "
               "Es un **hallazgo negativo válido**, y el propio marco teórico lo prevé: sin interacción control × ruido no hay problema de diseño robusto (Montgomery §11-7.1)."))
    s.append(H4("Siguientes pasos desde el diseño de experimentos"))
    s.append(OL([
        "**Corridas de confirmación** (ver C95).",
        "**Actuar sobre la fuente del ruido:** especificar o segregar la harina por contenido de almidón. Es la estrategia que queda cuando los controles no pueden neutralizar el ruido (diapositiva 11, «reducción de la variabilidad de los factores de ruido»).",
        f"**Compensación por lote.** Como el efecto del almidón es aditivo, se puede **medir** el almidón del lote y correr la media con A y E. Pero dentro de la región la media solo se puede mover unos {n(V['rango_media'], 0)} g/dm³ "
        f"(de {n(V['media_min'], 2)} a {n(V['media_max'], 2)} con mezcla, según M1) y hacen falta {n(V['brecha'], 1)}. Además, con almidón alto la mejor receta de la región predice {n(V['mejor_Talto'], 2)}, por debajo del límite inferior de tolerancia (440). Así que no alcanza.",
        "**Explorar fuera de la región con nuevos experimentos:** ascenso más pronunciado o un nuevo factorial centrado en otra zona, con puntos centrales (Montgomery cap. 11, §11-2; cap. 6, §6-6).",
        "**Buscar otros factores de control** del diagrama causa-efecto del caso que sí interactúen con el almidón.",
    ]))
    s.append(P("*Cálculo propio:* el rango de la media y la predicción con almidón alto salen de M1 (`region` del análisis) y de $\\gamma$; ver el anexo."))
    return "\n".join(s)


def r_c81():
    s = [encabezado(81, "Cómo se hace cada prueba analítica de los supuestos")]
    S = M1["supuestos"]; nm, vc, ind, at = S["normalidad"], S["varianza_constante"], S["independencia"], S["atipicos"]
    s.append(P("Todas las pruebas se hicieron sobre los **residuos de M1**, $e_i=y_i-\\hat y_i$, con Python (numpy y scipy). Para cada una se da: qué supuesto revisa, $H_0$, el cálculo, la distribución con que se compara, la regla de decisión y el resultado. "
               "La regla de decisión es siempre la misma: **se rechaza $H_0$ si $P<0{,}05$**. Las variantes son las programadas en `analisis_robusto.py`."))
    s.append(H4("1. Normalidad"))
    s.append(P("**Supuesto:** los errores siguen una distribución normal. $H_0$: los residuos son normales; $H_A$: no lo son."))
    s.append(UL([
        f"**Shapiro-Wilk** (`scipy.stats.shapiro`). Compara los residuos ordenados $e_{{(1)}}\\le\\dots\\le e_{{(N)}}$ con los cuantiles esperados de una normal: $W=\\dfrac{{(\\sum a_ie_{{(i)}})^2}}{{\\sum(e_i-\\bar e)^2}}$, donde los $a_i$ salen de los valores esperados de los estadísticos de orden de una normal. $W$ cerca de 1 indica normalidad; el $P$ se obtiene con la aproximación de Royston. **Resultado:** $W={n(nm['shapiro_W'], 3)}$, $P={n(nm['shapiro_P'], 3)}$.",
        f"**Anderson-Darling.** Se estandarizan los residuos con su media y desviación muestrales, $z_{{(i)}}$, y se calcula $A^2=-N-\\dfrac1N\\sum_{{i=1}}^N(2i-1)\\big[\\ln\\Phi(z_{{(i)}})+\\ln(1-\\Phi(z_{{(N+1-i)}}))\\big]$. Como la media y la varianza se estimaron, se corrige: $A^{{2*}}=A^2\\,(1+0{{,}}75/N+2{{,}}25/N^2)$ ($={n(V['AD_mod'], 3)}$) y el $P$ sale de la aproximación de D'Agostino y Stephens para la normal. **Resultado:** $A^2={n(nm['anderson_A2'], 3)}$, $P={n(nm['anderson_P'], 3)}$.",
        "**Decisión:** ambos $P>0{,}05$: no se rechaza $H_0$.",
    ]))
    s.append(H4("2. Varianza constante"))
    s.append(P("**Supuesto:** la varianza del error no depende del factor ni del valor ajustado. $H_0$: la varianza de los residuos es constante; $H_A$: depende del factor o del ajustado."))
    bf = vc["brown_forsythe"]; pb = [(k, v["P"]) for k, v in bf.items()]
    s.append(UL([
        f"**Brown-Forsythe** (Levene con medianas; `scipy.stats.levene(center='median')`; Montgomery cap. 3, §3-4). Para cada factor se separan los 16 residuos con nivel −1 y los 16 con nivel +1. Dentro de cada grupo $j$ se calcula $d_{{ij}}=|e_{{ij}}-\\tilde e_j|$, la distancia a la **mediana** del grupo, y se aplica el ANOVA de un factor a los $d_{{ij}}$: "
        "$W=\\dfrac{(N-2)\\,\\sum_jn_j(\\bar d_j-\\bar d)^2}{\\sum_j\\sum_i(d_{ij}-\\bar d_j)^2}$, que se compara con $F_{1,\\,30}$. Se hace también por valor ajustado (mitad baja frente a mitad alta). Como las medianas son robustas, la prueba aguanta si los residuos no son normales. "
        f"Para el factor A, calculado a mano y por scipy, $W={n(bf['A']['W'], 3)}$. **Resultado:** los $P$ van de {n(min(p for _, p in pb), 3)} a {n(max(p for _, p in pb), 3)}; todos mayores que 0,05.",
        f"**Breusch-Pagan** (variante de Koenker). Se hace la regresión de los residuos al cuadrado, $e_i^2$, sobre las columnas del modelo y se toma el $R^2_u$ de esa regresión auxiliar: $LM=N\\cdot R^2_u$, que se compara con $\\chi^2$ con 5 gl (las columnas del modelo sin la constante). Aquí $R^2_u={n(V['BP_R2'], 4)}$ y $LM=32\\cdot{n(V['BP_R2'], 4)}={n(vc['breusch_pagan']['LM'], 2)}$. **Resultado:** $P={n(vc['breusch_pagan']['P'], 3)}$.",
        "**Decisión:** todos los $P>0{,}05$: no se rechaza $H_0$. (El «ajustado» da igual que T porque el ajuste de M1 queda dominado por el almidón: las dos mitades coinciden.)",
    ]))
    s.append(H4("3. Independencia"))
    s.append(P("**Supuesto:** los errores son independientes. Se ordenan los residuos en el orden de corrida. $H_0$: son independientes del orden; $H_A$: hay dependencia."))
    rc = V["rachas"]
    s.append(UL([
        f"**Durbin-Watson.** $d=\\dfrac{{\\sum_{{u=2}}^N(e_u-e_{{u-1}})^2}}{{\\sum_{{u=1}}^Ne_u^2}}$. Se lee así: cerca de 2, sin autocorrelación; menor que 2, autocorrelación positiva (residuos vecinos parecidos); mayor que 2, negativa (alternan de signo). **Resultado:** $d={n(ind['durbin_watson'], 2)}$, ligeramente mayor que 2 (leve alternancia). El informe lo usa como indicio y apoya la decisión en las otras pruebas, que sí dan $P$.",
        f"**Autocorrelación de orden 1.** $r_1=\\dfrac{{\\sum_{{u=2}}^Ne_ue_{{u-1}}}}{{\\sum e_u^2}}$; bajo $H_0$ es aproximadamente normal con media 0 y desviación $1/\\sqrt N$, así que $z=r_1\\sqrt N$ y $P=2[1-\\Phi(|z|)]$. **Resultado:** $r_1={n(ind['autocorr_lag1'], 3)}$, $z={n(ind['autocorr_lag1_z'], 2)}$, $P={n(ind['autocorr_lag1_P'], 3)}$.",
        f"**Prueba de rachas.** Se marca cada residuo como positivo o no positivo; una racha es una secuencia seguida del mismo signo. Con $n_1={rc['n1']}$ positivos y $n_2={rc['n2']}$ no positivos, el número esperado de rachas es $\\mu=2n_1n_2/(n_1+n_2)+1={n(rc['mu'], 2)}$ y la varianza $\\sigma^2=\\dfrac{{2n_1n_2(2n_1n_2-n_1-n_2)}}{{(n_1+n_2)^2(n_1+n_2-1)}}={n(rc['var'], 3)}$; $z=(R-\\mu)/\\sigma$ y $P=2[1-\\Phi(|z|)]$. **Resultado:** {ind['rachas']} rachas frente a {n(ind['rachas_esperadas'], 2)} esperadas, $z={n(ind['rachas_z'], 2)}$, $P={n(ind['rachas_P'], 3)}$.",
        f"**Correlación de Spearman** (`scipy.stats.spearmanr`) entre el orden de corrida y el residuo: es la correlación de Pearson entre los rangos; detecta tendencias con el tiempo. **Resultado:** $\\rho={n(ind['spearman_orden_rho'], 3)}$, $P={n(ind['spearman_orden_P'], 3)}$.",
        "**Decisión:** ningún $P<0{,}05$; no se rechaza $H_0$, aunque la prueba de rachas queda cerca del límite (ver C86).",
    ]))
    s.append(H4("4. Atípicos e influencia"))
    s.append(UL([
        f"**Residuo estudentizado externo** (Montgomery cap. 10, §10-7.1, ec. 10-53). $t_i=\\dfrac{{e_i}}{{\\sqrt{{S_{{(i)}}^2(1-h_{{ii}})}}}}$, con $S_{{(i)}}^2$ la varianza del error calculada **sin** la corrida $i$ y $h_{{ii}}$ su palanca. Bajo los supuestos $t_i\\sim t_{{N-p-1}}$, aquí $t_{{{V['at_gl']}}}$. **Resultado:** el mayor en valor absoluto es {n(at['max_abs_res_estudentizado_externo'], 2)}, en la corrida {at['orden_corrida']}.",
        f"**Corrección de Bonferroni.** Como se miran las 32 corridas a la vez, $P_{{\\text{{Bonf}}}}=\\min\\{{1,\\,N\\cdot2\\,P(t_{{{V['at_gl']}}}>|t_{{\\max}}|)\\}}$. **Resultado:** $P={n(at['P_bonferroni'], 3)}$.",
        f"**Distancia de Cook.** $D_i=\\dfrac{{r_i^2}}{{p}}\\dfrac{{h_{{ii}}}}{{1-h_{{ii}}}}$, con $r_i$ el residuo estudentizado interno; mide cuánto cambia el ajuste al quitar la corrida $i$. Una regla práctica es $D_i>1$ (Montgomery §10-7.2). **Resultado:** máxima {n(at['cook_max'], 3)}.",
        "**Decisión:** no hay atípicos ($P_{\\text{Bonf}}>0{,}05$ y $D_{\\max}\\ll1$).",
    ]))
    s.append(H4("Resumen"))
    s.append(TABLA(["Supuesto", "Prueba gráfica", "Prueba analítica", "Estadístico", "P-Value", "Decisión"], [
        ["Normalidad", "Probabilidad normal e histograma", "Shapiro-Wilk", f"W = {n(nm['shapiro_W'], 3)}", n(nm["shapiro_P"], 3), "No se rechaza"],
        ["", "", "Anderson-Darling", f"A² = {n(nm['anderson_A2'], 3)}", n(nm["anderson_P"], 3), "No se rechaza"],
        ["Varianza constante", "Residuos contra ajustados y contra cada factor", "Brown-Forsythe", "W por factor (tabla del informe)", f"{n(min(p for _, p in pb), 3)} a {n(max(p for _, p in pb), 3)}", "No se rechaza"],
        ["", "", "Breusch-Pagan", f"LM = {n(vc['breusch_pagan']['LM'], 2)} (5 gl)", n(vc["breusch_pagan"]["P"], 3), "No se rechaza"],
        ["Independencia", "Residuos contra el orden y contra el anterior", "Durbin-Watson", f"d = {n(ind['durbin_watson'], 2)}", "—", "Cerca de 2"],
        ["", "", "Autocorrelación de orden 1", f"r₁ = {n(ind['autocorr_lag1'], 3)}; z = {n(ind['autocorr_lag1_z'], 2)}", n(ind["autocorr_lag1_P"], 3), "No se rechaza"],
        ["", "", "Rachas", f"{ind['rachas']} frente a {n(ind['rachas_esperadas'], 2)}", n(ind["rachas_P"], 3), "No se rechaza (límite)"],
        ["", "", "Spearman con el orden", f"ρ = {n(ind['spearman_orden_rho'], 3)}", n(ind["spearman_orden_P"], 3), "No se rechaza"],
        ["Atípicos", "Residuos por corrida (Anexo B)", "Estudentizado externo + Bonferroni", f"máx. {n(at['max_abs_res_estudentizado_externo'], 2)} (corrida {at['orden_corrida']})", n(at["P_bonferroni"], 3), "Sin atípicos"],
        ["", "", "Distancia de Cook", f"máx. {n(at['cook_max'], 3)}", "—", "Sin influyentes"],
    ], left=(0, 1, 2, 3), cls="peq"))
    return "\n".join(s)


def r_c86():
    s = [encabezado(86, "La gráfica de independencia")]
    ind = M1["supuestos"]["independencia"]
    s.append(P("**Qué se añadió** (Figura 9 del informe, en 5.3): dos paneles con los residuos de M1."))
    s.append(img("fig_independencia.png", "Figura G. Gráfica de independencia con los residuos de M1: a) en el orden de corrida; b) cada residuo contra el anterior."))
    s.append(UL([
        "**a) Residuos en el orden de corrida.** No debe verse tendencia, cambio de nivel ni rachas largas del mismo signo (Montgomery cap. 3, §3-4.2). Una tendencia indicaría deriva del simulador o del operador; un cambio de nivel, un cambio de condiciones a mitad de la sesión.",
        "**b) Cada residuo contra el anterior.** Es la gráfica de $e_i$ contra $e_{i-1}$. Una nube sin forma indica que no hay autocorrelación; una nube alargada hacia arriba a la derecha indicaría correlación positiva, y hacia abajo, negativa.",
    ]))
    s.append(P(f"**Qué prueba y qué no.** La aleatorización **no garantiza** la independencia: la **protege**, porque reparte al azar entre las corridas cualquier cosa que cambie con el tiempo. La gráfica y las pruebas **comprueban** que no quedó un patrón con el tiempo. "
               f"Aquí la autocorrelación de orden 1 es {n(ind['autocorr_lag1'], 3)} ($P={n(ind['autocorr_lag1_P'], 3)}$) y la correlación de Spearman con el orden tiene $P={n(ind['spearman_orden_P'], 3)}$: no hay tendencia ni dependencia detectable."))
    s.append(P(f"**Con honestidad.** La prueba de rachas quedó cerca del límite: {ind['rachas']} rachas frente a {n(ind['rachas_esperadas'], 2)} esperadas, $P={n(ind['rachas_P'], 3)}$. Es más cambios de signo de lo esperado (alternancia), lo que concuerda con el Durbin-Watson de {n(ind['durbin_watson'], 2)}, mayor que 2. "
               "No se rechaza al 5 %, pero conviene decirlo. La gráfica no muestra nada que sugiera un problema de ejecución."))
    return "\n".join(s)


def r_c89():
    s = [encabezado(89, "¿Los efectos de dispersión son parte del diseño robusto?")]
    d = V["disp"]; bt = d[0]
    s.append(P("**Sí.** Un efecto de **localización** cambia la media; un efecto de **dispersión** cambia la variabilidad. El diseño robusto busca precisamente controles con efecto de dispersión: son los factores de la **clase II** de la diapositiva 6 (afectan solo la variabilidad; Gutiérrez–De la Vara, pp. 300–301). "
               "En las diapositivas del curso es el modelado de **localización y dispersión** (diapositivas 18–22): modelos separados para la ubicación (media) y la dispersión ($\\ln s^2$), y la regla «elegir los factores de dispersión que minimizan la dispersión y el factor de ajuste que lleva la media al objetivo»."))
    s.append(H4("Cómo se calcula según haya o no réplicas"))
    s.append(UL([
        "**Arreglo cruzado** (con réplicas de ruido por combinación de control): se calcula $s$ (o $\\ln s^2$) por combinación y se modela como una respuesta (diapositivas 18–22).",
        "**Arreglo único sin réplicas** (como el del taller): no hay $s$ por combinación. Se usa el método de **Box y Meyer** con los residuos (Montgomery, cap. 6, §6-5, ejemplo 6-4, ecuaciones 6-24 y 6-25).",
    ]))
    s.append(H4("El método de Box y Meyer, paso a paso"))
    s.append(OL([
        "Se ajusta el **modelo de la media** (aquí M1) y se toman los residuos.",
        "Para **cada columna** (cada término) se separan los 16 residuos con signo + y los 16 con signo −, y se calcula la varianza de cada grupo.",
        "$FSTAR=\\ln\\dfrac{s^2_+}{s^2_-}$. Si el término no afecta la dispersión, las dos varianzas se parecen y $FSTAR\\approx0$.",
        "Los 21 valores de $FSTAR$ se **estandarizan** ($z=(FSTAR-\\bar FSTAR)/s_{FSTAR}$) y se comparan con una normal.",
    ]))
    s.append(P(f"Advertencia de Montgomery: para que los residuos informen bien sobre la dispersión, el modelo de localización debe estar bien especificado."))
    s.append(H4("Resultado del taller"))
    rows = [[t["termino"], n(t["s_mas"], 2), n(t["s_menos"], 2), n(t["F_estrella"], 3), n(t["z"], 2)] for t in d[:5]]
    s.append(TABLA(["Término", "s₊", "s₋", "F*", "z"], rows, cls="peq", left=(0,), sel=(0,)))
    s.append(P(f"El mayor es **BT**: $s_+={n(bt['s_mas'], 2)}$, $s_-={n(bt['s_menos'], 2)}$, $FSTAR=\\ln({n(bt['s_mas'], 2)}^2/{n(bt['s_menos'], 2)}^2)={n(bt['F_estrella'], 3)}$ y $z={n(bt['z'], 2)}$ (media de los $FSTAR$ {n(V['disp_media'], 3)}, desviación {n(V['disp_desv'], 3)}). "
               f"Un $z$ de 2,30 tiene $P=2[1-\\Phi(2{{,}}30)]={n(V['BT_p'], 4)}$ para una comparación. Pero se hicieron **21 comparaciones**: la probabilidad de que al menos una dé un valor así por puro azar es "
               f"$1-(1-{m(V['BT_p'], 4)})^{{21}}\\approx{n(V['BT_familia'] * 100, 0)}\\,\\%$. Con esa probabilidad **no es evidencia** de un efecto de dispersión."))
    s.append(P("**Por qué se conserva la sección 5.5.** Es la **segunda vía**, independiente de las interacciones con T, para buscar un control que reduzca la variabilidad. La primera vía (interacciones control × ruido) dio negativo; esta también. "
               "Un diseño robusto honesto prueba las dos antes de concluir que no hay palanca."))
    return "\n".join(s)


def fila_op(k, a, b, c, d, e, t, pr):
    tt = "alto (+1)" if t > 0 else "bajo (−1)"
    return [k, a, b, c, d, e, tt, n(pr[0], 2), f"[{n(pr[1], 2)}; {n(pr[2], 2)}]", ""]


def r_c95():
    s = [encabezado(95, "Relevancia de la recomendación 1 y cómo usar las 6 corridas que quedan")]
    s.append(H4("La recomendación «operar con A = 1,8 %»"))
    s.append(P("Era una **predicción del modelo**, no un resultado observado: viene de evaluar M1 en una receta que nunca se corrió. Por eso iba acompañada de corridas de confirmación. "
               "Se quitó junto con la sección 4.9, como se ordenó."))
    s.append(CAJA(["**Opinión para decidir.** La parte «actuar sobre la materia prima (especificar o segregar la harina por almidón)» **no depende de la optimización**: sale directo de la conclusión 6 (la brecha entre almidón bajo y alto no se reduce con ningún control). "
                   "Sin ella, las recomendaciones quedan sin su punto principal. Se sugiere **reponerla, sin receta**. (Decisión abierta 1.)"]))
    s.append(H4("Lo que 6 corridas pueden y no pueden hacer"))
    s.append(UL([
        "**Pueden:** confirmar que el modelo predice bien en puntos que no están en el diseño; confirmar la brecha entre almidón bajo y alto en un punto interior; dar un **error puro** (corridas repetidas en la misma condición) para compararlo con $S=9{,}06$.",
        f"**No pueden:** aclarar la interacción ET. Para ver una diferencia de brecha de unos {n(V['M2_dif_brechas'], 0)} g/dm³ entre E = 200 y 300 (la que predice M2: {n(V['M2_brecha_E200'], 2)} frente a {n(V['M2_brecha_E300'], 2)}) con dos repeticiones por nivel, el error estándar sería $\\approx9{{,}}06\\sqrt2\\approx{n(V['EE_dif_dos_reps'], 1)}$, del mismo tamaño que la diferencia. El diseño de 32 corridas ya la estima mucho mejor.",
    ]))
    s.append(P("**Cuántas quedan:** 40 − 32 − 2 (prueba previa) = 6."))
    s.append(H4("Reglas comunes a las dos opciones"))
    s.append(UL([
        "Fijar las **predicciones y sus intervalos de predicción del 95 % antes de correr** (el intervalo es $\\hat y\\pm t_{0{,}025;26}\\sqrt{MS_E(1+h_0)}$ con $h_0=\\mathbf x_0'(X'X)^{-1}\\mathbf x_0$ de M1).",
        "**Aleatorizar** el orden de las 6 corridas.",
        "**Criterio de éxito:** que cada $Y$ observada caiga dentro de su intervalo de predicción del 95 %.",
    ]))
    head = ["Corrida", "A (%)", "B (rpm)", "C (%)", "D (°C)", "E (l/min)", "T", "Predicción", "IP 95 %", "Y observada"]
    s.append(H4("Opción 1 (recomendada)"))
    s.append(P("Dos corridas en las **condiciones actuales con T alto**; junto con las 2 de la prueba previa con T bajo (459,22 y 472,35; predicción " + n(V["op1_prev"][0], 2) + ") dan la brecha en el centro de la región. "
               "Y cuatro corridas en una **receta nueva dentro de la región**, dos con T bajo y dos con T alto."))
    t1 = V["op1_Talto_actual"]
    rows = [fila_op(1, 2.0, 60, 80, 85, 250, +1, t1), fila_op(2, 2.0, 60, 80, 85, 250, +1, t1)]
    for k in (3, 4, 5, 6):
        rows.append([k] + [PEND("receta")] * 0 + ["·"] * 5 + ["bajo (−1)" if k in (3, 4) else "alto (+1)", "[PENDIENTE]", "[PENDIENTE]", ""])
    s.append(TABLA(head, rows, cls="peq", left=()))
    s.append(P(f'<span class="pend">[PENDIENTE: la receta nueva (corridas 3 a 6) la define el equipo.]</span> Como ejemplo de cómo se llenaría, si se eligiera A = 1,8 % con lo demás en condiciones actuales, '
               f'M1 predice {n(V["ej_R1"][0][0], 2)} (IP [{n(V["ej_R1"][0][1], 2)}; {n(V["ej_R1"][0][2], 2)}]) con T bajo y {n(V["ej_R1"][1][0], 2)} (IP [{n(V["ej_R1"][1][1], 2)}; {n(V["ej_R1"][1][2], 2)}]) con T alto. '
               "Esa receta no se propone aquí; el ejemplo solo muestra el formato."))
    s.append(P("*Consecuencia de esta opción (cálculo propio):* como repite condiciones (2 con T alto, y la pareja de la prueba previa), permite calcular un error puro."))
    s.append(H4("Opción 2"))
    s.append(P("Tres pares (T bajo, T alto) en tres puntos del eje de la grasa, con lo demás en condiciones actuales (A = 1,5; 2,0; 2,5), para comprobar la **linealidad en el factor de control más fuerte**."))
    rows = []
    k = 1
    for a, lo, hi in V["op2"]:
        rows.append(fila_op(k, a, 60, 80, 85, 250, -1, lo)); rows.append(fila_op(k + 1, a, 60, 80, 85, 250, +1, hi)); k += 2
    for r in rows:
        r[1] = n(r[1], 1)
    s.append(TABLA(head, rows, cls="peq", left=()))
    s.append(P("*Consecuencia de esta opción (cálculo propio):* no repite ninguna condición, así que no da error puro; compensa con la comprobación de linealidad en A."))
    s.append(P("*En las filas se muestran A, B, C, D y E en unidades reales; la predicción y el IP salen de M1 con los coeficientes del análisis.*"))
    return "\n".join(s)


def r_c99():
    s = [encabezado(99, "Argumentación de cada recomendación de estudio futuro")]
    s.append(H4("1. Medir el almidón de cada lote como variable continua"))
    s.append(P("En el experimento, T tuvo solo dos niveles que en realidad son **rangos** (55–65 % y 65–75 %). No se sabe cómo cambia la densidad dentro de cada rango ni se puede interpolar. "
               "Con el almidón **medido** se estima una **pendiente por punto de almidón** (regresión o análisis de covarianza, Montgomery cap. 14, §14-3) y se separa del error una variación que hoy lo infla. "
               "Es la estrategia «ajuste por covariables» de la diapositiva 11."))
    s.append(H4("2. Compensación por lote"))
    s.append(P("Se apoya en que el almidón actúa de forma **aditiva** (sin interacción): su efecto es un desplazamiento fijo de la media, que en principio se puede contrarrestar moviendo A o E. "
               f"El diseño robusto clásico no aplica (no hay interacción que aprovechar), pero el control por compensación sí. Límite: dentro de la región la media solo se mueve unos {n(V['rango_media'], 0)} frente a los {n(V['brecha'], 1)} que hacen falta (ver C67)."))
    s.append(H4("3. Explorar fuera de la región solo con nuevos experimentos"))
    s.append(P("El modelo es de primer orden con una interacción y **solo vale donde hubo datos**; el propio caso limita la separación de niveles para suponer linealidad (ver C23); y dentro de la región no alcanza la compensación. "
               "El método: **ascenso más pronunciado** y, cerca del óptimo, **superficie de respuesta** en los factores continuos (Montgomery cap. 11, §11-1 y §11-2; ver C9)."))
    s.append(H4("4. B y C al nivel más económico"))
    s.append(P("B y C son factores de **clase IV** de Gutiérrez y De la Vara (2008, p. 301): no afectan ni la media ni la variabilidad, y de ellos «se elige su nivel más económico como el mejor». "
               f"**Cautela:** significa «sin efecto detectado en el rango ensayado». Un efecto menor que $\\approx10$ g/dm³ ($2\\times5{{,}}13={n(V['pot']['efecto_det'], 1)}$, ver C57) pudo no detectarse."))
    s.append(P("*Observación adicional (clasificación propia, consistente con los resultados):* en los términos de esa misma clasificación, A, D y E afectan la media y no interactúan con el ruido, así que se comportan como factores de **clase III** (de ajuste). "
               "Ningún control resultó de clase II."))
    return "\n".join(s)


def respuestas():
    s = ['<h2 class="salto">3. Respuestas</h2>']
    s.append(P("Una respuesta por comentario o por par de comentarios, en el orden del informe. Cada una trae la cita literal del comentario, la frase del informe a la que se refiere y la explicación."))
    for f in (r_c9, r_c10, r_c12, r_c19, r_c23, r_c25, r_c27, r_c33, r_c40, r_c48, r_c50, r_c57, r_c62, r_c67, r_c81, r_c86, r_c89, r_c95, r_c99):
        s.append(f())
    return "\n".join(s)


def abiertas():
    s = ["<h2>4. Decisiones que quedan abiertas</h2>"]
    s.append(OL([
        "¿Se repone la recomendación de actuar sobre la materia prima, sin receta? (ver C95)",
        "¿Qué plan se usa para las 6 corridas: la opción 1 o la opción 2? Y, si es la 1, ¿cuál es la receta nueva? (ver C95)",
        "¿Se conservan el modelo exploratorio M2 (4.7) y su tabla en 4.8, o se quitan para acortar? (ver C62/C63)",
        "Se contó que quedan 6 corridas (las 2 de la prueba previa cuentan como experimentos). Confirmar esa lectura del límite de 40.",
        "Se quitó el pendiente de Minitab porque todo se hizo en Python. Confirmar.",
        "Tras quitar 2.3 (D1 frente a D2) y la sensibilidad, la justificación del diseño descansa en la matriz de selección y en la explicación de los pesos; conviene estar listo para defenderla de palabra (ver C12).",
    ]))
    return "\n".join(s)


def anexo():
    s = ["<h2>Anexo. Fuentes y cifras calculadas para este documento</h2>"]
    s.append(H4("Fuentes"))
    s.append(UL([
        "**Cifras del taller:** `codigo/analisis/resultados_analisis.json` (método en `analisis_robusto.py`) y `codigo/seleccion/resultado_seleccion.txt` (criterios y pesos en `render_seleccion.py`).",
        "**Montgomery** (fichas de `notas/montgomery/`): cap. 3 §3-4 (Levene modificada, residuos en el tiempo); cap. 6 §6-5 (gráfica normal de Daniel, seminormal, Lenth, ejemplo 6-4 de Box y Meyer) y §6-6 (puntos centrales, ejemplo 6-6); cap. 10 §10-4 (suma de cuadrados extra, ecs. 10-35 y 10-36) y §10-7 (PRESS, R-student, Cook); cap. 11 §11-1, §11-2, §11-4, §11-5; §11-7.1 y §11-7.2 (págs. 488–500); cap. 13 §13-4; cap. 14 §14-3. Las fichas dan página solo para §11-7 (488–500); en los demás casos se cita capítulo y sección.",
        "**Gutiérrez Pulido y De la Vara (2008):** cap. 9, pp. 300–301 (clases de factores I a IV) y p. 307 (arreglo interno y externo, alternativa de Grize), comprobadas en el PDF local.",
        "**Diapositivas «Diseños Robustos»** (`Diseños Robustos.pdf`, 53 diapositivas): 6, 8, 10, 11, 13–16, 18–24, 25–28, 29–36, 37. Las leí en texto y miré las diapositivas 6, 16 y 37 como imagen.",
    ]))
    s.append(H4("Cifras calculadas aquí (no están literales en el análisis)"))
    s.append(UL([
        "Tabla de media y desviación según la fracción $p$ de lotes con T alto (C25): media $=b_0+\\gamma(2p-1)$; desviación $=\\sqrt{4\\gamma^2p(1-p)+MS_E}$, con $\\gamma$ y $MS_E$ de M1; $p$ que daría la media histórica.",
        "Comprobación de $X'X=32I$ y suma de las 31 sumas de cuadrados (C19); producto punto del 2² (C19).",
        "PRESS $=SS_E/(1-p/N)^2$ (palanca $p/N$ en este diseño) y aritmética de $R^2$, $R^2$ ajustado y $R^2$ de predicción (C48).",
        "Conversión a unidades reales y su comprobación en las condiciones actuales (C50).",
        "Potencia: $(t_{0{,}025;10}+t_{0{,}20;10})\\cdot EE$, fracción de $|\\gamma|$ y cambio de brecha $4\\delta$ (C57).",
        "Error puro de las dos lecturas de la prueba previa, $s^2=(459{,}22-472{,}35)^2/2$ (C33).",
        "Rango de la media de M1 en la región, predicción con T alto en la mejor receta de la región (401,45) y diferencia de brechas de M2 entre E = 200 y 300 (C67, C95).",
        "Predicciones e intervalos de predicción de las opciones 1 y 2 (C95), con la palanca $h_0=\\mathbf x_0'\\mathbf x_0/32$ de M1; contrastadas con el JSON en las condiciones actuales y en A = 1,8.",
        "Probabilidad de al menos un $|z|\\ge2{,}30$ entre 21 comparaciones, $1-(1-0{,}0214)^{21}$ (C89); recálculo manual de Brown-Forsythe, Anderson-Darling, Breusch-Pagan, Durbin-Watson y rachas (C81).",
    ]))
    s.append(P("Todos esos cálculos están en `codigo/respuestas/calculos.py`, con comprobaciones (`assert`) contra el análisis cuando el análisis trae el mismo número."))
    return "\n".join(s)


def build(figs, salida):
    global FIGS
    FIGS = figs
    cuerpo = "\n".join([portada(), lectura(), resumen(), cambios(), respuestas(), abiertas(), anexo()]).replace("FSTAR", r"F^{\ast}")
    h = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Respuestas a los comentarios del informe del taller</title>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/katex.min.css">
<script src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/katex.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/contrib/auto-render.min.js"></script>
<style>{CSS}</style></head><body>{cuerpo}
<script>document.addEventListener("DOMContentLoaded",function(){{renderMathInElement(document.body,{{delimiters:[{{left:"$$",right:"$$",display:true}},{{left:"$",right:"$",display:false}}],throwOnError:false}});}});</script>
</body></html>"""
    Path(salida).write_text(h, encoding="utf-8")
    print("html:", salida)


def paginas(pdf, final):
    import pymupdf
    doc = pymupdf.open(pdf)
    for i, page in enumerate(doc):
        if i:
            rr = page.rect
            page.insert_text((rr.width / 2 - 6, rr.height - 26), str(i + 1), fontsize=9, fontname="helv", color=(0, 0, 0))
    doc.save(final, garbage=3, deflate=True)
    print("pdf final:", final, "páginas:", len(doc))


if __name__ == "__main__":
    if sys.argv[1] == "paginas":
        paginas(sys.argv[2], sys.argv[3])
    else:
        build(sys.argv[2], sys.argv[3])
