#!/usr/bin/env python3
"""Documento «Selección del diseño experimental» → HTML (KaTeX) para imprimir a PDF con Chrome.

Uso: render_seleccion.py html <carpeta_figuras> <salida.html>
     render_seleccion.py paginas <pdf_in> <pdf_out>   (estampa el número de página; la portada no se numera)
Las cifras de la matriz, los escenarios y la sensibilidad se leen de resultado_seleccion.txt (lectura_resultados.py);
no se recalculan aquí. Coma decimal en texto, tablas y figuras.
"""
import base64
import html
import re
import sys
from pathlib import Path

from lectura_resultados import leer, coma

CSS = """
@page { size: A4; margin: 22mm 20mm 20mm 22mm; }
body { font-family: Arial, Helvetica, sans-serif; font-size: 10pt; color: #0b0b0b; line-height: 1.42; }
h2 { font-size: 12.5pt; color: #1F3864; margin: 16px 0 5px; border-bottom: 2px solid #1F3864; padding-bottom: 2px; page-break-after: avoid; }
h3 { font-size: 10.5pt; color: #1F3864; margin: 11px 0 3px; page-break-after: avoid; }
p { margin: 0 0 6px; text-align: justify; }
.portada { text-align: center; page-break-after: always; padding-top: 55mm; }
.portada .t { font-size: 26pt; font-weight: bold; color: #1F3864; line-height: 1.25; margin: 0 0 8mm; }
.portada .s { font-size: 13pt; color: #52514e; margin: 0 0 24mm; }
.portada .a { font-size: 11.5pt; margin: 3mm 0; }
table { border-collapse: collapse; width: 100%; margin: 6px 0 8px; font-size: 8.8pt; }
thead { display: table-header-group; }
tr { page-break-inside: avoid; }
th { background: #e6ebf5; padding: 3px 5px; text-align: center; font-weight: bold; border: 1px solid #9a9a9a; }
td { border: 1px solid #b5b5b0; padding: 2px 5px; text-align: center; vertical-align: middle; }
td.l, th.l { text-align: left; }
tr.sel td { background: #fdf3ec; font-weight: bold; }
table.razon { font-size: 8.4pt; } table.razon td, table.razon th { padding: 1px 5px; } table.razon td:first-child, table.razon th:first-child { width: 14mm; } table.razon td:nth-child(2), table.razon th:nth-child(2) { width: 16mm; }
table.mat { font-size: 8pt; } table.mat td, table.mat th { padding: 2px 3px; }
.cita { border-left: 4px solid #eb6834; background: #fdf3ec; padding: 6px 10px; margin: 8px 0; page-break-inside: avoid; }
.cita p { margin: 0 0 4px; } .cita p:last-child { margin: 0; }
ol, ul { margin: 2px 0 6px 20px; padding: 0; } li { margin: 2px 0; text-align: justify; }
code { font-family: Consolas, "Courier New", monospace; font-size: 0.92em; background: #f3f3f0; padding: 0 2px; }
.katex-display { margin: 3px 0 6px; } .katex { font-size: 1.02em; }
.fr { white-space: nowrap; } .ss { display: inline-block; vertical-align: -0.45em; line-height: 1; font-size: 0.72em; text-align: left; margin-left: 1px; }
.ss span { display: block; }
.tag { font-size: 7.5pt; padding: 0 4px; border-radius: 3px; border: 1px solid #9a9a9a; white-space: nowrap; }
.tag.medido { background: #e6ebf5; } .tag.mixto { background: #fdf3ec; border-color: #eb6834; } .tag.juicio { background: #f3f3f0; }
figure { margin: 6px 0 8px; text-align: center; page-break-inside: avoid; }
figure img { width: 100%; max-width: 135mm; } figcaption { font-size: 8.8pt; color: #52514e; margin-top: 2px; }
.nota { font-size: 8.6pt; color: #3a3a38; }
.salto { page-break-before: always; }
"""


def fr(p, k, res=None):
    """2^(p−k)_res apilado."""
    return f'<span class="fr">2<span class="ss"><span>{p}\u2212{k}</span><span>{res or ""}</span></span></span>' if res else f'<span class="fr">2<sup>{p}</sup></span>'


def bonito(n):
    """Nombre de diseño de resultado_seleccion.txt → HTML tipográfico (mismo contenido)."""
    n = html.escape(n, quote=False)
    n = re.sub(r"2\^\((\d)-(\d)\)_(\w+)", lambda m: fr(m[1], m[2], m[3]), n)
    n = re.sub(r"2\^(\d)", lambda m: f'<span class="fr">2<sup>{m[1]}</sup></span>', n)
    for a, b in ((" x ", " \u00d7 "), ("replicas", "r\u00e9plicas"), ("estandar", "est\u00e1ndar"), ("ybar", "\u0233"), ("ln s2", "ln s\u00b2")):
        n = n.replace(a, b)
    return n


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)


def P(t):
    return f"<p>{t}</p>"


def UL(items):
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def TABLA(head, rows, cls="", left=(0,), sel=()):
    ths = "".join(f'<th class="l">{h}</th>' if i in left else f"<th>{h}</th>" for i, h in enumerate(head))
    trs = ""
    for ri, r in enumerate(rows):
        tds = "".join(f'<td class="l">{c}</td>' if i in left else f"<td>{c}</td>" for i, c in enumerate(r))
        trs += f'<tr class="{"sel" if ri in sel else ""}">{tds}</tr>'
    return f'<table class="{cls}"><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table>'


def img(carpeta, nombre, pie):
    b = base64.b64encode((Path(carpeta) / nombre).read_bytes()).decode()
    return f'<figure><img src="data:image/png;base64,{b}"><figcaption>{pie}</figcaption></figure>'


TAG = lambda t: f'<span class="tag {t}">{t}</span>'
D = lambda i: f"<b>D{i}</b>"


def contenido(r, figs):
    mat = r["matriz"]
    base = {d["id"]: d for d in mat}
    mc = r["mc"]
    sec = []

    # ---------------------------------------------------------------- 1 Resumen
    sec.append("<h2>1. Resumen</h2>")
    sec.append(P(
        f"Se elige el <b>D1: arreglo combinado {fr(6,1,'VI')} con T = ABCDE</b> (relación de definición I = ABCDET), "
        "<b>32 corridas</b> y <b>8 corridas de reserva</b> hasta el límite de 40 del caso. Tres razones:"))
    sec.append("<ol>"
               "<li>Estima, libres de alias de orden 2 o menor, las <b>cinco interacciones control × ruido</b> (AT, BT, CT, DT, ET). Sin ellas no hay problema de diseño robusto, que es lo que pide el caso.</li>"
               "<li>Deja libres los <b>seis efectos principales</b> (necesarios para llevar la media a 460) y las <b>diez interacciones control × control</b>, con alias de orden 4 o mayor: los principales con interacciones de 5 factores y las dobles con interacciones de 4.</li>"
               "<li>Los cinco controles forman un 2<sup>5</sup> completo: <b>32 recetas de control distintas</b> (el diseño cruzado D2, también de 32 corridas, solo tiene 16).</li></ol>")
    sec.append(P(
        f"<b>Matriz de selección.</b> De los 9 diseños candidatos, con 9 criterios ponderados, D1 obtiene {coma(base['D1']['total'])} (escala de 1 a 5); "
        f"le siguen D2 ({coma(base['D2']['total'])}), D6 ({coma(base['D6']['total'])}) y D3 ({coma(base['D3']['total'])})."))
    sec.append(P(
        f"<b>Sensibilidad.</b> Con 20 000 vectores de pesos al azar, D1 gana el {coma(mc['D1'][0])} % de las veces "
        f"({coma(dict(r['mc_restringido'])['D1'])} % si se exige que C1 sea el criterio de mayor peso). D1 iguala o supera a D2, D6, D7, D8 y D9 en todos los criterios, "
        f"así que frente a ellos la elección depende de los puntajes y no de los pesos. Si además se perturban en ±1 los puntajes de juicio, D1 gana "
        f"el {coma(dict(r['pert_puntajes'])['D1'])} % (y el {coma(dict(r['pert_ambos'])['D1'])} % si se perturban a la vez pesos y puntajes). "
        f"Para que gane D3 (16 + 16 corridas por etapas), el peso de la economía (C6) tendría que ser {r['umbral'][0]} en lugar de 15. "
        "El análisis directo de D1 frente a D2 (sección 8) confirma la elección."))
    sec.append('<div class="cita"><p><b>Límites.</b></p>' + UL([
        "Los pesos y los puntajes de juicio (C5, C7, C8, C9) son criterio del equipo; la sensibilidad mide cuánto depende la elección de ellos, no los valida.",
        f"Lo firme es que gana la familia de 32 corridas con alta resolución (D1, D2, D6). La ventaja de D1 sobre D2 es pequeña ({coma(r['margen'])} puntos) y es la parte menos firme: D2 gana el {coma(dict(r['pert_puntajes'])['D2'])} % bajo perturbación de puntajes.",
        "La matriz compara diseños; no dice si en el simulador existirán interacciones control × ruido. Si ninguna resulta significativa, no hay problema de diseño robusto con estos factores (plan experimental, sección 7)."]) + "</div>")

    # ---------------------------------------------------------------- 2 Problema
    sec.append('<h2 class="salto">2. ¿Qué exige el problema?</h2>')
    sec.append(P(
        "El caso (resumen del caso, págs. 8–10 del PDF del taller) pide <b>minimizar la variabilidad de la densidad transmitida por el % de almidón (T)</b>, "
        "factor de ruido que no se controla en producción, y <b>mantener la media en su valor nominal: 460 ± 20 g/dm³</b> (de 440 a 480). "
        "Las condiciones actuales dan media 470,13 y desviación estándar 68,82. Es un problema de diseño robusto (de parámetro). "
        "Cinco factores son controlables (A–E) y T se puede fijar a propósito en el simulador."))
    sec.append(P("<b>Clave teórica.</b> Con el modelo de respuesta con ruido (Montgomery §11-7.2, págs. 488–500):"))
    sec.append("<p>$$y=\\beta_0+\\sum \\beta_i x_i+\\sum \\beta_{ij}x_ix_j+\\gamma z+\\sum \\delta_i x_i z+\\varepsilon$$</p>")
    sec.append(P(
        "la media es la parte del modelo sin <i>z</i> y la varianza es $V_z(y)=\\sigma_z^2\\left(\\gamma+\\sum \\delta_i x_i\\right)^2+\\sigma^2$. "
        "Los controles solo pueden reducir la variabilidad transmitida por <i>z</i> si algún $\\delta_i\\neq 0$, es decir, si existe una <b>interacción control × ruido</b>. "
        "Sin ella «no existe problema de diseño robusto» (Montgomery §11-7.1; Gutiérrez–De la Vara p. 301; guía <code>notas/diseno-robusto/Teoria_Disenos_Robustos.pdf</code> §4.3). "
        "Por eso el criterio de mayor peso será poder estimar esas interacciones."))
    sec.append(P("<b>Requisitos obligatorios.</b> Un diseño que no cumpla uno de ellos no entra a la matriz:"))
    sec.append(TABLA(["Requisito", "Enunciado", "Fuente", "Cómo lo cumple D1"], [
        ["R1", "Máximo 40 corridas en total", "Caso, pág. 10", "32 + 8 de reserva = 40"],
        ["R2", "B y T solo admiten dos niveles (B: 40 o 60 rpm; T: bajo o alto)", "Caso, Tabla 1", "B 40/60; T bajo/alto; sin puntos axiales"],
        ["R3", "Niveles dentro del rango del caso y con separación no mayor que la diferencia máxima (linealidad)", "Caso, Tabla 1", "Separaciones A = 2, C = 20, D = 10, E = 100: iguales al máximo permitido"],
        ["R4", "T debe poder fijarse en el experimento", "Caso, §4; simulador", "El simulador fija T; D1 lo usa como sexto factor"],
    ], left=(0, 1, 2, 3)))
    sec.append(P("Los nueve candidatos de la sección 4 cumplen R1–R4; la elección entre ellos se hace con la matriz de la sección 6."))

    # ---------------------------------------------------------------- 3 Descartes
    sec.append("<h2>3. ¿Qué diseños se descartan de entrada y por qué?</h2>")
    sec.append(TABLA(["Diseño", "Motivo del descarte", "Requisito"], [
        ["Factorial completo 2<sup>6</sup>", "64 corridas: excede el límite de 40.", "R1"],
        ["Superficie de respuesta (p. ej. compuesto central)", "Exige puntos axiales y B solo admite dos niveles; además, con los seis factores excede las 40 corridas.", "R1, R2"],
        ["Factoriales 3<sup>k</sup>", "B y T solo tienen dos niveles; las corridas crecen con 3<sup>k</sup> y exceden 40.", "R1, R2"],
        ["Diseños de mezclas", "Los factores no son proporciones de una mezcla que sumen 1.", "No aplica"],
        ["Parcelas divididas", "En el simulador T se cambia libremente, así que no hay un factor difícil de cambiar. En la planta sí aplicarían: el lote de harina cambia con poca frecuencia (Montgomery cap. 13, §13-4; guía §12.2).", "No aplica en el simulador"],
        ["Comparación simple, ANOVA de un factor, cuadrados latinos", "No estiman interacciones o suponen que no existen, y la interacción control × ruido es justo lo que se busca.", "Objetivo"],
    ], left=(0, 1, 2)))

    # ---------------------------------------------------------------- 4 Candidatos
    sec.append('<h2 class="salto">4. ¿Cuáles son los candidatos?</h2>')
    sec.append(P(
        "Notación: CxN = interacción control × ruido (AT, BT, CT, DT, ET); CxC = interacción control × control (10 pares entre A–E). "
        "«Libre» significa sin alias de orden 2 o menor. Las propiedades de alias de D1–D4 salen de <code>propiedades.txt</code> "
        "(se revisaron 175 fracciones regulares 2<sup>6−2</sup> distintas de resolución III o mayor). Las de D5–D9 se deducen de los puntajes medidos con las rúbricas de la sección 5."))

    def disenio(i, titulo, items):
        sec.append(f"<h3>{titulo}</h3>")
        sec.append(UL(items))

    disenio(1, f"D1 — Combinado {fr(6,1,'VI')}, T = ABCDE (32)", [
        "<b>Qué es.</b> Una sola fracción de un medio del 2<sup>6</sup> en la que el ruido T es un factor más. Generador T = ABCDE, I = ABCDET. 32 corridas; los controles forman un 2<sup>5</sup> completo y T queda 16 veces en cada nivel. Quedan 8 corridas de reserva.",
        "<b>Alias.</b> Principales libres 6/6, CxN libres 5/5, CxC libres 10/10. Principales aliados con interacciones de 5 factores, dobles con interacciones de 4; los 10 triples de control no se alían con dobles.",
        "<b>A favor.</b> Todo lo que importa se estima limpio; la media y la varianza se modelan en un solo ajuste; deja 10 gl de error con las interacciones triples.",
        "<b>En contra.</b> Usa 32 de las 40 corridas. Cada receta de control se corre con un solo nivel de T, así que no hay ȳ ni <i>s</i> por receta: salen del modelo.",
        "<b>Fuente.</b> Montgomery cap. 8, Tabla XII(g); §11-7.2; guía §8.5."])
    disenio(2, f"D2 — Cruzado {fr(5,1,'V')} × T (32)", [
        f"<b>Qué es.</b> Fracción {fr(5,1,'V')} de los cinco controles (I = ABCDE, 16 recetas), y cada receta se corre con T bajo y con T alto: 16 × 2 = 32 corridas.",
        "<b>Alias.</b> Principales libres 6/6, CxN libres 5/5, CxC libres 10/10. Orden mínimo de alias: CxN 5, CxC 3; los 10 triples de control quedan aliados con dobles; 16 recetas de control distintas.",
        "<b>A favor.</b> Cada receta se ve con ambos niveles de T: se pueden calcular ȳ, <i>s</i> y razón señal/ruido por receta, con solo dos datos (esa información sale también del modelo ajustado a D1; ver sección 8). CxN con alias de orden 5.",
        "<b>En contra.</b> Solo 16 recetas de control distintas; las CxC quedan con alias de orden 3.",
        "<b>Fuente.</b> Guía §8.5 (tabla 14); Gutiérrez–De la Vara cap. 9 (arreglo cruzado, p. 307); Montgomery §11-7.1."])
    disenio(3, "D3 — Por etapas: L8 × T (16) + doblez (16)", [
        f"<b>Qué es.</b> Etapa 1: cruzado {fr(5,2,'III')} × T con D = AB y E = AC (8 recetas × 2 niveles de T = 16 corridas). Etapa 2, tras analizar: doblez del arreglo interno (16 corridas más), que da {fr(5,1,'IV')} × T con I = BCDE (comprobado en <code>propiedades.txt</code>).",
        "<b>Alias.</b> Etapa 1: principales libres 1/6 (solo T), CxN libres 5/5, CxC libres 0/10. Al final: principales 6/6, CxN 5/5, CxC 4/10; los pares de dobles de control (p. ej. BC = DE) quedan aliados entre sí.",
        "<b>A favor.</b> Permite analizar a mitad de camino con solo 16 corridas y decidir la segunda etapa con datos; deja 8 de reserva.",
        "<b>En contra.</b> Termina en resolución IV, no V; en la etapa 1 los principales están aliados con interacciones dobles.",
        "<b>Fuente.</b> Montgomery cap. 8 (combinación de fracciones, secuencias de diseños y doblez); plan experimental, sección 8."])
    disenio(4, f"D4 — Combinado {fr(6,2,'IV')} estándar (16)", [
        "<b>Qué es.</b> Fracción de un cuarto del 2<sup>6</sup> con E = ABC y T = BCD (I = ABCE = BCDT = ADET), 16 corridas.",
        "<b>Alias.</b> Principales libres 6/6, pero CxN libres 0/5 y CxC libres 0/10: AT = DE, BT = CD, etc. Las interacciones dobles quedan aliadas entre sí (orden mínimo 2).",
        "<b>A favor.</b> Muy barato: 16 corridas y 24 de reserva.",
        "<b>En contra.</b> Las CxN, que son el objetivo, no se separan de las CxC. Ninguna de las 175 fracciones regulares 2<sup>6−2</sup> revisadas deja libres a la vez los principales y las 5 CxN; la mejor en CxN (I = ABC = ADE = BCDE) deja las 5 CxN libres pero solo T libre entre los principales.",
        "<b>Fuente.</b> Montgomery cap. 8, Tabla XII; plan experimental, sección 3."])
    disenio(5, "D5 — Cruzado L8 × T, Taguchi (16)", [
        "<b>Qué es.</b> Arreglo interno L8 con los controles, cruzado con T en dos niveles: 16 corridas. Es la estrategia de Taguchi y se queda en esa tanda.",
        "<b>Alias.</b> Iguales a la etapa 1 de D3: principales libres 1/6, CxN libres 5/5, CxC libres 0/10.",
        "<b>A favor.</b> 16 corridas; respaldo del curso (arreglos interno y externo).",
        "<b>En contra.</b> Los principales están aliados con dobles y no hay información de CxC; error estándar de los efectos 1,41 veces el de N = 32 y pocos gl de error.",
        "<b>Fuente.</b> Guía §5–§6; Gutiérrez–De la Vara cap. 9 (pp. 303–307); Montgomery §11-7.1."])
    disenio(6, "D6 — D1 + 4 puntos centrales (36)", [
        "<b>Qué es.</b> D1 más 4 puntos centrales: A = 2,0, C = 80, D = 85, E = 250, en las cuatro combinaciones de B y T. 36 corridas, 4 de reserva.",
        "<b>Alias.</b> Los de D1 para los efectos factoriales; los centros añaden información de curvatura.",
        "<b>A favor.</b> Todo lo de D1 y una revisión de curvatura desde la primera tanda.",
        "<b>En contra.</b> Deja solo 4 corridas de reserva. El plan ya prevé esos centros como contingencia dentro de las 8 de reserva de D1.",
        "<b>Fuente.</b> Montgomery cap. 6 (puntos centrales en 2<sup>k</sup>); plan experimental, sección 8."])
    disenio(7, "D7 — Factorial 2<sup>5</sup> sin controlar T (32)", [
        "<b>Qué es.</b> Factorial completo en A–E con T sin controlar, como en la planta; T queda en el error. 32 corridas.",
        "<b>Alias.</b> Principales de control libres, CxC libres 10/10, sin alias entre efectos de control. Las CxN no se pueden estimar.",
        "<b>A favor.</b> Efectos de control sin alias; refleja las condiciones de producción.",
        "<b>En contra.</b> La variación causada por T contamina el error, y sin CxN no hay diseño robusto: solo modelo de la media.",
        "<b>Fuente.</b> Montgomery cap. 6."])
    disenio(8, f"D8 — {fr(5,2,'III')} × 5 réplicas, T al azar, ȳ y ln s² (40)", [
        f"<b>Qué es.</b> {fr(5,2,'III')} (8 recetas) con 5 réplicas por receta y T tomado al azar, sin fijarlo. Por receta se calculan ȳ y ln s² y se modelan como dos respuestas. 8 × 5 = 40 corridas, sin reserva.",
        "<b>Alias.</b> Principales aliados con dobles (0/6 libres), CxC 0/10 libres; las CxN solo se ven de forma indirecta, en la varianza entre réplicas. Cada s² tiene 4 gl.",
        "<b>A favor.</b> Alternativa citada por Montgomery para réplicas con modelos de ȳ y de s².",
        "<b>En contra.</b> Gasta las 40 corridas, exige que T quede balanceado al azar y no estima la interacción control × ruido de forma directa.",
        "<b>Fuente.</b> Montgomery §11-7, reglas prácticas del 11-7."])
    disenio(9, f"D9 — {fr(5,1,'V')} con T como bloque (32)", [
        f"<b>Qué es.</b> Las mismas 32 corridas de D2, pero T se trata como bloque en vez de factor.",
        "<b>Alias.</b> Principales libres 6/6 y CxC libres 10/10, con el mismo orden de alias que D2. Las CxN no se estiman: pasan al error.",
        "<b>A favor.</b> Eficaz para efectos de control si T solo fuera una fuente de variación molesta.",
        "<b>En contra.</b> Supone aditividad entre bloque y tratamientos, es decir, que no hay CxN; eso contradice el objetivo. La guía distingue el ruido de robustez del «factor de ruido» de los bloques.",
        "<b>Fuente.</b> Montgomery cap. 4; guía §2.4."])

    sec.append("<h3>Tabla resumen de propiedades</h3>")
    sec.append(TABLA(["Diseño", "Corridas", "Principales libres", "CxN libres", "CxC libres", "Orden mín. de alias de las dobles"], [
        ["D1", "32 (+8)", "6/6", "5/5", "10/10", "≥ 4"],
        ["D2", "32 (+8)", "6/6", "5/5", "10/10", "3"],
        ["D3", "16 + 16 (+8)", "1/6 → 6/6", "5/5", "0/10 → 4/10", "2"],
        ["D4", "16", "6/6", "0/5", "0/10", "2"],
        ["D5", "16", "1/6", "5/5", "0/10", "2"],
        ["D6", "36 (+4)", "6/6", "5/5", "10/10", "≥ 4"],
        ["D7", "32 (+8)", "5/6 (T sin fijar)", "no estimables", "10/10", "sin alias"],
        ["D8", "40", "0/6", "solo indirecta", "0/10", "2"],
        ["D9", "32 (+8)", "6/6", "no estimables", "10/10", "3"],
    ], left=(0,), sel=(0,)))
    sec.append('<p class="nota">Orden mínimo de alias de las dobles: 2 significa dobles aliadas entre sí o con CxN. Las columnas de D5–D9 y la última columna de D3, D4 y D7 se deducen de los puntajes medidos con las rúbricas de C2–C4. En <code>propiedades.txt</code> la línea «D4 … mejor» es la fracción 2<sup>6−2</sup> con mejor resultado en CxN (I = ABC = ADE = BCDE); no es el D4 estándar de la matriz.</p>')

    # ---------------------------------------------------------------- 5 Criterios
    sec.append('<h2>5. ¿Con qué criterios y pesos?</h2>')
    sec.append(P(
        "Se usan nueve criterios, con pesos que suman 100. <b>Los pesos son juicio del equipo</b>, no una medición; por eso la sección 7 comprueba cuánto depende la elección de ellos. "
        "Cada diseño recibe de 1 a 5 en cada criterio con las rúbricas de abajo, y el total es el promedio ponderado:"))
    sec.append("<p>$$S_i=\\frac{\\sum_{j=1}^{9} w_j\\,s_{ij}}{\\sum_{j=1}^{9} w_j}$$</p>")
    sec.append(TABLA(["Criterio", "Peso", "Tipo", "Por qué ese peso"], [
        ["C1 Interacciones control × ruido estimables y libres", "25", TAG("medido"), "Objetivo central del caso; mayor peso (ver «¿Por qué esos pesos?»)."],
        ["C2 Efectos principales libres", "15", TAG("medido"), "Mueven la media hacia 460; la otra mitad de la tarea."],
        ["C3 Interacciones control × control libres", "10", TAG("medido"), "Protegen el modelo de la media; menos probables que los principales."],
        ["C4 Pureza de alias de orden superior", "5", TAG("medido"), "Refinamiento sobre C1–C3."],
        ["C5 Precisión: gl de error limpios y error estándar", "10", TAG("mixto"), "Decide si un efecto pequeño se distingue del ruido."],
        ["C6 Economía de corridas y reserva", "15", TAG("medido"), "Restricción explícita del caso (pág. 10)."],
        ["C7 Modelos de media y varianza para optimizar", "10", TAG("juicio"), "Se solapa con C1 y C2."],
        ["C8 Supuestos que exige", "5", TAG("juicio"), "Diferencias de segundo orden."],
        ["C9 Respaldo bibliográfico del curso", "5", TAG("juicio"), "El respaldo no mejora técnicamente el diseño."],
    ], left=(0, 3)))
    sec.append("<h3>¿Por qué esos pesos?</h3>")
    sec.append(P(
        "Los pesos se ordenan en cuatro niveles. (i) El objetivo central, la robustez frente a T: C1 = 25. "
        "(ii) Lo que el caso pide o impone de forma explícita: centrar la media (C2 = 15) y respetar el límite de corridas (C6 = 15). "
        "(iii) La calidad del modelo con que se va a optimizar: C3, C5 y C7, 10 cada uno. "
        "(iv) Los criterios de refinamiento: C4, C8 y C9, 5 cada uno."))
    sec.append(P(
        "Por bloques, la varianza (C1 = 25) y la media (C2 + C3 = 25) pesan lo mismo. Eso refleja las dos mitades de la tarea del caso (pág. 9): "
        "minimizar la variabilidad y mantener la densidad centrada en 460. El resto se reparte así: calidad de la estimación (C4 + C5) 15, recursos (C6) 15, "
        "optimización (C7) 10, supuestos y respaldo (C8 + C9) 10. Total 100."))
    sec.append(P(
        "C1 es el mayor peso, pero no la mayoría: sin C1 (escenario «Sin C1» de la sección 7) D1 sigue ganando con 4,60. La elección no descansa en un solo criterio. "
        "Estas razones son juicio del equipo, igual que los pesos."))
    sec.append(UL([
        "<b>C1 (25).</b> La tarea es que la densidad sea insensible al almidón T (caso, pág. 9). En el modelo de respuesta, "
        "V<sub><i>z</i></sub>(<i>y</i>) = σ<sub><i>z</i></sub>²(γ + Σδ<sub><i>i</i></sub><i>x<sub>i</sub></i>)² + σ². Los δ<sub><i>i</i></sub> son justamente las interacciones control × ruido: "
        "sin estimarlas no hay ninguna palanca para reducir la varianza. Por eso es el criterio de mayor peso.",
        "<b>C2 (15).</b> Es la otra mitad de la tarea: hoy la media está en 470,13 y debe llevarse a 460 ± 20, y para moverla se usan los efectos principales. "
        "El efecto principal de T (γ) también entra en la fórmula de la varianza. Pesa menos que C1 porque ajustar la media suele requerir un solo factor de ajuste, "
        "mientras que reducir la varianza depende de que existan y se estimen interacciones control × ruido concretas.",
        "<b>C3 (10).</b> Las interacciones entre controles entran en la media E<sub><i>z</i></sub>(<i>y</i>) = <i>f</i>(<i>x</i>); si se omiten, sesgan el modelo de la media y el punto óptimo. "
        "En un extrusor son plausibles: el diagrama causa-efecto del caso liga temperatura, humedad y caudal. Pesa menos que C2 por el principio de jerarquía de efectos: "
        "los principales son más probables que las dobles (Montgomery, caps. 6 y 8).",
        "<b>C4 (5).</b> Refina C1–C3: esos criterios ya premian estar libre de alias de orden 2 o menor. C4 solo distingue si los alias restantes son de orden 3 o de orden 4 o más. "
        "Por el principio de esparcidad de efectos, las triples rara vez importan; por eso pesa poco.",
        "<b>C5 (10).</b> La desviación histórica es 68,82 e incluye el efecto de T. Los grados de libertad de error y el error estándar deciden si un δ<sub><i>i</i></sub> pequeño se distingue del ruido, "
        "y de eso depende el modelo de varianza. No pesa más porque se solapa en parte con C6: más corridas dan más precisión.",
        "<b>C6 (15).</b> El caso impone un máximo de 40 corridas por costo y para no interferir con la producción (pág. 10), y la reserva permite confirmar el óptimo. "
        "Pesa igual que C2 por ser una restricción explícita del caso. No pesa más porque todos los candidatos ya cumplen el límite (la factibilidad es filtro, no criterio): "
        "C6 solo premia la holgura y la posibilidad de ir por etapas.",
        "<b>C7 (10).</b> Para optimizar hacen falta los dos modelos: E(<i>y</i>) = 460 y V(<i>y</i>) mínima. Pesa moderado porque se solapa con C1 y C2: si esos dan 5, C7 suele seguir.",
        "<b>C8 (5).</b> Todos los diseños suponen algo (como mínimo, esparcidad de efectos). Las diferencias importan, pero son de segundo orden, y el puntaje es de juicio.",
        "<b>C9 (5).</b> En un curso, la elección debe poder respaldarse con la bibliografía. Pero el respaldo bibliográfico no hace técnicamente mejor a un diseño; por eso es de los pesos menores."]))
    sec.append("<h3>Rúbricas</h3>")
    sec.append(TABLA(["Criterio", "Tipo", "Rúbrica"], [
        ["C1", TAG("medido"), "1 + 4·(CxN libres de alias de orden ≤ 2)/5 con estimación directa; 2 si solo hay evidencia indirecta (varianza entre réplicas con T al azar, D8) o si las CxN están aliadas con CxC (D4); 1 si no se estiman (T sin controlar o como bloque)."],
        ["C2", TAG("medido"), "1 + 4·(principales libres)/6."],
        ["C3", TAG("medido"), "1 + 4·(CxC libres)/10 (D3 al final: 4/10 → 2,6; tras la etapa 1, 0/10)."],
        ["C4", TAG("medido"), "Orden mínimo de alias de las interacciones dobles: ≥ 4 → 5; 3 → 3; 2 (dobles aliadas entre sí) → 1."],
        ["C5", TAG("mixto"), "5 = N ≥ 32 con ≥ 10 gl de error no contaminado por T; 2 = N = 16 (error estándar × 1,41 y pocos gl) o error parcialmente contaminado (D9 mete las CxN en el error; D8 s² con 4 gl); 1 = error contaminado por el ruido (D7)."],
        ["C6", TAG("medido"), "Primera tanda de 16 → 5; 16 + 16 por etapas con 8 de reserva → 4; 32 en una tanda + 8 → 3; 36 + 4 → 2; 40 sin reserva → 1."],
        ["C7", TAG("juicio"), "5 = modelo de respuesta con CxN libres que da media y varianza (POE); 3 = modelos posibles pero con alias o baja precisión; 1 = solo media."],
        ["C8", TAG("juicio"), "5 = solo exige triples despreciables; 3 = además deja pares de dobles ambiguos; 2 = exige CxC despreciables o T balanceado al azar; 1 = exige aditividad (sin CxN), contradice el objetivo."],
        ["C9", TAG("juicio"), "5 = recomendado por Montgomery (arreglo combinado); 4 = propuesto en Gutiérrez–De la Vara/Taguchi o estándar del curso; 3 = clásico pero no orientado a robustez; 2 = contrario al objetivo."],
    ], left=(0, 2)))

    # ---------------------------------------------------------------- 6 Matriz
    sec.append('<h2>6. Matriz de selección</h2>')
    sec.append(P("Ordenada por total. Los puntajes y totales son la salida literal de <code>matriz_seleccion.py</code> (<code>resultado_seleccion.txt</code>)."))
    head = ["Diseño"] + [f"C{j+1}<br>({w})" for j, w in enumerate((25, 15, 10, 5, 10, 15, 10, 5, 5))] + ["Total"]
    rows = []
    for d in mat:
        rows.append([bonito(d["nombre"])] + [coma(x) for x in d["puntajes"]] + [f"<b>{coma(d['total'])}</b>"])
    sec.append(TABLA(head, rows, cls="mat", left=(0,), sel=(0,)))
    sec.append(img(figs, "fig_totales.png", "Figura 1. Totales ponderados con los pesos base. D1 en azul oscuro."))

    sec.append("<h3>¿Por qué cada puntaje?</h3>")
    sec.append(P(
        "Cada puntaje sale de la rúbrica de la sección 5. Los medidos se calculan con la fórmula de la rúbrica (p. ej. C3 de D3 = 1 + 4·4/10 = 2,6) y los de juicio (C5, C7, C8, C9) se razonan. "
        "Las tablas siguen el orden de la matriz."))
    D={'D1': ('D1 — Combinado 2^(6-1)_VI, T = ABCDE', ['5/5 CxN libres, aliadas con interacciones de orden 4 → 1 + 4·5/5.', '6/6 principales libres.', '10/10 CxC libres.', 'I = ABCDET, palabra de 6 letras; orden mínimo de alias de las dobles 4.', 'N = 32, 10 gl de error con las triples; T está fijado, así que no contamina el error.', '32 corridas en una tanda + 8 de reserva.', 'Modelo de respuesta con CxN libres que da media y varianza (POE).', 'Solo exige que las triples y superiores sean despreciables.', 'Es el arreglo combinado que recomienda Montgomery (§11-7.2).']), 'D2': ('D2 — Cruzado 2^(5-1)_V × T', ['5/5 CxN libres (alias de orden 5).', '6/6 principales libres.', '10/10 libres de alias de orden ≤ 2.', 'Con I = ABCDE las CxC quedan aliadas con triples de control (p. ej. AB = CDE); orden mínimo 3.', 'N = 32, 10 gl de error.', '32 + 8 de reserva.', 'Ambos modelos, y además ȳ y <i>s</i> por receta (con solo dos datos cada una); ese análisis por receta no aporta información adicional al modelo (sección 8, «¿Por qué D1 y no D2?»).', 'Solo exige triples despreciables.', 'Arreglo cruzado de Taguchi, propuesto en Gutiérrez–De la Vara cap. 9 (p. 307). Montgomery prefiere el combinado.']), 'D6': ('D6 — D1 + 4 puntos centrales (36)', None), 'D3': ('D3 — Por etapas: L8 × T (16) + doblez (16)', ['5/5 CxN libres en ambas etapas.', 'Al final, 6/6 principales libres (en la etapa 1 solo T); se puntúa el diseño final.', '4/10 CxC libres al final → 1 + 4·4/10.', 'Pares de dobles de control aliados entre sí (p. ej. BC = DE).', 'N = 32 al final, 16 gl de error según <code>propiedades.txt</code>.', '16 + 16 por etapas con 8 de reserva.', 'Al final hay CxN libres, así que se obtienen media y varianza.', 'Además de las triples, deja pares de dobles ambiguos.', 'La estrategia secuencial con doblez es estándar del curso (Montgomery cap. 8).']), 'D5': ('D5 — Cruzado L8 × T, Taguchi (16)', ['5/5 CxN libres.', 'Solo T libre (1/6) → 1 + 4/6.', '0/10 CxC libres.', 'Dobles aliadas entre sí.', 'N = 16; error estándar 1,41 veces el de N = 32.', '16 corridas.', 'Los modelos son posibles, pero con alias y baja precisión.', 'Para leer los principales exige CxC despreciables.', 'Estrategia de Taguchi, Gutiérrez–De la Vara cap. 9.']), 'D4': ('D4 — Combinado 2^(6-2)_IV estándar (16)', ['Las CxN están aliadas con CxC (AT = DE, BT = CD).', '6/6 principales libres.', '0/10 CxC libres.', 'Dobles aliadas entre sí.', 'N = 16.', '16 corridas.', 'Modelos posibles, pero con alias.', 'Para atribuir un efecto a la CxN exige CxC despreciables.', 'Fracción clásica (Montgomery cap. 8), pero no orientada a robustez.']), 'D9': ('D9 — 2^(5-1)_V con T como bloque (32)', ['T como bloque; las CxN no se estiman.', '6/6 principales libres (el efecto de bloque de T se estima).', '10/10 CxC libres.', 'Mismo orden de alias que D2.', 'Las CxN pasan al error.', '32 + 8 de reserva.', 'Solo modelo de la media.', 'Exige aditividad entre bloque y tratamientos, lo que contradice el objetivo.', 'Contrario al objetivo; la guía (§2.4) distingue el ruido de robustez del factor de bloque.']), 'D7': ('D7 — Factorial 2^5 sin controlar T (32)', ['T sin controlar; las CxN no son estimables.', '5/6 principales libres (T no se fija) → 1 + 4·5/6.', '10/10 CxC libres.', 'Factorial completo, sin alias.', 'El error queda contaminado por la variación de T.', '32 + 8 de reserva.', 'Solo modelo de la media.', 'Supone que no hay CxN (aditividad).', 'Clásico (Montgomery cap. 6), no orientado a robustez.']), 'D8': ('D8 — 2^(5-2)_III × 5 réplicas, T al azar, ȳ y ln s² (40)', ['Solo hay evidencia indirecta de las CxN (varianza entre réplicas con T al azar).', '0/6 principales libres.', '0/10 CxC libres.', 'Dobles aliadas entre sí.', 'Cada <i>s</i>² tiene 4 gl.', '40 corridas, sin reserva.', 'Modelos de ȳ y ln s² posibles, pero con alias y baja precisión.', 'Exige que T quede balanceado al azar.', 'Alternativa descrita por Montgomery (§11-7), aunque no la recomendada.'])}
    ORD=["D1","D2","D6","D3","D5","D4","D9","D7","D8"]
    por={d["id"]:d for d in mat}
    for k in ORD:
        tit,raz=D[k]
        if raz is None:
            raz=list(D["D1"][1]); raz[5]="36 + 4 de reserva."
            tit_=bonito(por[k]["nombre"])
            extra=True
        else:
            tit_=tit; extra=False
        sec.append(f"<h3>{bonito(tit)}</h3>")
        filas=[[f"C{j+1}", coma(por[k]["puntajes"][j]), raz[j]] for j in range(9)]
        if k=="D6":
            filas=[[f"C{j+1}", coma(por[k]["puntajes"][j]), "Igual que D1." if j!=5 else raz[j]] for j in range(9)]
        sec.append(TABLA(["Criterio","Puntaje","Por qué"], filas, cls="razon", left=(0,2)))
        if k=="D6":
            sec.append('<p class="nota">La información de curvatura que añaden los centros no tiene criterio propio en la matriz; el plan la cubre con la reserva de D1 (contingencia).</p>')

    # ---------------------------------------------------------------- 7 Sensibilidad
    sec.append('<h2>7. ¿Qué tan firme es la elección?</h2>')
    sec.append("<h3>(a) Escenarios de pesos</h3>")
    desc = {"Base": "25, 15, 10, 5, 10, 15, 10, 5, 5", "Pesos iguales": "los nueve pesos iguales",
            "Economia x2 (C6=30)": "C6 = 30", "C1 a la mitad": "C1 a la mitad",
            "Sin C4 (alias de orden superior)": "C4 = 0", "Sin C1": "C1 = 0", "Economia x3 (C6=45)": "C6 = 45"}
    nom = {"Economia x2 (C6=30)": "Economía × 2 (C6 = 30)", "Economia x3 (C6=45)": "Economía × 3 (C6 = 45)",
           "Sin C4 (alias de orden superior)": "Sin C4 (alias de orden superior)"}
    rows = []
    for n, top in r["escenarios"]:
        rows.append([nom.get(n, n), desc[n]] + [f"{a} {coma(b)}" for a, b in top])
    sec.append(TABLA(["Escenario", "Pesos modificados", "1.º", "2.º", "3.º", "4.º"], rows, left=(0, 1)))
    sec.append(P("D1 queda primero en los siete escenarios. Con la economía triplicada (C6 = 45), D3 sube al segundo lugar."))
    sec.append("<h3>(b) Monte Carlo sobre los pesos</h3>")
    sec.append(P(
        f"Se generaron 20 000 vectores de pesos al azar con distribución Dirichlet(1,…,1), semilla 20261126. D1 gana el {coma(mc['D1'][0])} % y queda entre los dos primeros el {coma(mc['D1'][1])} %. "
        f"Restringido a los vectores en que C1 es el criterio de mayor peso, D1 gana el {coma(dict(r['mc_restringido'])['D1'])} %."))
    sec.append(img(figs, "fig_montecarlo.png", "Figura 2. Resultado del Monte Carlo sobre los pesos."))
    sec.append("<h3>(c) Dominancia</h3>")
    sec.append(P(
        "D1 iguala o supera a D2, D6, D7, D8 y D9 en todos los criterios. Frente a ellos, entonces, <b>la elección no depende de los pesos sino de los puntajes</b>. "
        "D1 no domina a D3, D4 ni D5, que sacan más en economía (C6); para esos tres sí cuentan los pesos."))
    sec.append("<h3>(d) Perturbación de los puntajes de juicio</h3>")
    sec.append(P(
        "A cada puntaje de los criterios de juicio (C5, C7, C8, C9) se le suma −1, 0 o +1 al azar, acotado a 1–5 (20 000 repeticiones, semilla 7). Los puntajes medidos no se perturban."))
    pp, pa = r["pert_puntajes"], r["pert_ambos"]
    sec.append(TABLA(["Qué se perturba", "Quién gana"], [
        ["Solo los puntajes de juicio (pesos base)", "; ".join(f"{a} {coma(b)} %" for a, b in pp)],
        ["Pesos al azar y puntajes de juicio a la vez", "; ".join(f"{a} {coma(b)} %" for a, b in pa)],
    ], left=(0, 1)))
    sec.append("<h3>(e) Umbral de la economía</h3>")
    sec.append(P(
        f"Con los demás pesos fijos, el peso de C6 tendría que subir de 15 a <b>{r['umbral'][0]}</b> para que gane {r['umbral'][1]} (el total se normaliza por la suma de los pesos)."))
    sec.append(P(
        "<b>Qué no cubre este análisis.</b> No perturba los puntajes medidos ni las rúbricas, no agrega criterios que falten y no mide el riesgo de que el experimento no muestre interacciones control × ruido."))

    # ---------------------------------------------------------------- 8 Discusión
    sec.append("<h2>8. Discusión</h2>")
    sec.append(P(
        "<b>Lo firme.</b> Gana la familia de diseños de 32 corridas con alta resolución (D1, D2, D6): estiman todo lo que el problema pide y dejan reserva."))
    sec.append("<h3>¿Por qué D1 y no D2?</h3>")
    sec.append(P(
        f"D1 supera a D2 por {coma(r['margen'])} en la matriz. Con los pesos base esa diferencia viene de C4 (5 frente a 3) y de C9 (5 frente a 4); C9 es un puntaje de juicio. "
        "El análisis técnico siguiente muestra que la ventaja no es un artificio de los pesos."))
    sec.append(P(
        "<b>(a) Qué fracción corre cada uno.</b> En D1, como T = ABCDE, las 16 corridas con T = +1 son exactamente la fracción principal I = +ABCDE y las 16 con T = −1 son la fracción alterna I = −ABCDE. "
        "Juntas forman el factorial 2<sup>5</sup> completo en los controles: 32 recetas distintas. D2 corre la misma fracción principal (16 recetas) dos veces, una con cada nivel de T; la fracción alterna nunca se corre. "
        "Se comprobó con <code>matriz_aleatorizada.csv</code>: en las 16 filas con T = +1 el producto A·B·C·D·E vale +1, en las 16 con T = −1 vale −1, y las 32 combinaciones de control son distintas."))
    sec.append(P("<b>(b) Comparación técnica.</b>"))
    sec.append(TABLA(["Aspecto", "D1", "D2"], [
        ["Recetas de control distintas", "32 (2<sup>5</sup> completo)", "16 (media fracción)"],
        ["Alias de las interacciones control × control", "Interacciones de orden 4, p. ej. AB = CDET", "Triples de control, p. ej. AB = CDE"],
        ["Alias de las interacciones control × ruido", "Orden 4, p. ej. AT = BCDE", "Orden 5, p. ej. AT = BCDET"],
        ["Varianza de cada efecto", "σ²/8", "σ²/8 (igual: N = 32, diseño ortogonal ±1)"],
        ["gl de error con el modelo de 22 términos (6 principales + 5 CxN + 10 CxC + intercepto)", "10", "10"],
        ["Análisis posibles", "Modelo de respuesta", "Modelo de respuesta y análisis de Taguchi por receta"]], left=(0, 1, 2)))
    sec.append(P(
        "En información técnica, D1 iguala o supera a D2 en todos los renglones; la única diferencia a favor de D2 es el formato de análisis."))
    sec.append(P(
        "<b>(c) Por qué el análisis de Taguchi de D2 no añade información.</b> En D2 cada receta <i>i</i> tiene solo dos datos, uno con T bajo y otro con T alto. "
        "Su desviación estándar es <i>s<sub>i</sub></i> = |<i>y</i><sub>i,alto</sub> − <i>y</i><sub>i,bajo</sub>| / √2, es decir, el efecto del almidón en esa receta salvo una constante. "
        "Eso mismo lo estima el modelo de respuesta: el efecto de T en el punto <b>x</b> es proporcional a γ + Σδ<sub>i</sub><i>x<sub>i</sub></i>, y de ahí sale "
        "V<sub>z</sub>(<i>y</i>) = σ<sub>z</sub>²(γ + Σδ<sub>i</sub><i>x<sub>i</sub></i>)² + σ² (Montgomery §11-7.2). "
        "Con dos niveles de ruido, ȳ<sub>i</sub>, <i>s<sub>i</sub></i> y la razón señal/ruido de cada receta son transformaciones de los mismos dos datos y no aportan nada que el modelo no dé. "
        "Además, <i>s<sub>i</sub></i> con 1 gl es una estimación muy pobre de la dispersión."))
    sec.append(P(
        "La literatura coincide en las críticas al enfoque cruzado de Taguchi: la razón señal/ruido mezcla en un solo número el efecto sobre la media y sobre la varianza, "
        "y los arreglos internos suelen ser de resolución III, sin información sobre interacciones entre controles (Montgomery §11-7.1, críticas 2 y 3). "
        "Gutiérrez–De la Vara describen el arreglo interno × externo con ȳ, <i>s</i> y razón señal/ruido (cap. 9, pp. 307–309) y citan como alternativa (p. 307, Grize, 1995) los factoriales "
        "completos o fraccionados clásicos que tratan los ruidos como factores más y permiten estudiar la interacción control × ruido, que es el enfoque combinado de D1."))
    sec.append(P(
        "<b>(d) Cómo se cubre en el informe lo que daría D2.</b> Con el modelo ajustado a D1 se puede construir, para cada receta, la media predicha y la desviación predicha "
        "(método POE: E<sub>z</sub>(<i>y</i>) y V<sub>z</sub>(<i>y</i>)<sup>½</sup>), en el mismo formato de tabla que usaría Taguchi. "
        "También se pueden hacer gráficas de interacción control × ruido (<i>y</i> predicha con T bajo y con T alto). "
        "Así el lector ve la misma información que en un arreglo cruzado, con el respaldo de un diseño de mejor resolución."))
    sec.append(P(
        f"<b>(e) Cierre.</b> La ventaja de D1 en la matriz es solo de {coma(r['margen'])}, pero el análisis técnico la confirma: con las mismas 32 corridas, D1 explora el doble de recetas, con mejores alias e igual precisión. "
        "D2 solo sería preferible si el evaluador exigiera de forma expresa la razón señal/ruido calculada directamente de los datos y no del modelo."))
    sec.append(P(
        "<b>D6</b> es D1 más centros: la reserva de 8 corridas de D1 conserva esa opción después de analizar las 32."))
    sec.append(P(
        "<b>D3</b> es la alternativa seria si se prioriza analizar a mitad de camino, a costa de terminar en resolución IV."))
    sec.append(P("<b>Qué cambiaría la decisión:</b>"))
    sec.append(UL([
        f"Que el peso de la economía llegara a {r['umbral'][0]} (con el resto fijo): gana D3.",
        "Que el límite de corridas bajara de 32: D1, D2 y D6 incumplirían R1 y habría que repetir la selección entre los diseños de 16 corridas (D3 en su primera etapa, D4, D5).",
        "Que el evaluador exija de forma expresa la razón señal/ruido calculada directamente de los datos y no del modelo: pasaría a D2.",
        "Que se quiera revisar curvatura desde la primera tanda: D6.",
        "Que T no pudiera fijarse en el experimento (R4): los diseños con T como factor quedarían fuera."]))

    # ---------------------------------------------------------------- 9 Conclusión
    sec.append("<h2>9. Conclusión</h2>")
    sec.append(P(
        f"Se usa <b>D1, el combinado {fr(6,1,'VI')} con T = ABCDE y 32 corridas</b>, con el plan de <code>plan-experimental.md</code>: "
        "A 1,0/3,0 %, B 40/60 rpm, C 70/90 %, D 80/90 °C, E 200/300 l/min y T bajo (55–65 %) / alto (65–75 %); orden aleatorio fijo con semilla 20261125. "
        "Las <b>8 corridas de reserva</b> se deciden después de analizar las 32 (confirmación en las condiciones recomendadas y contingencia, como puntos centrales)."))

    # ---------------------------------------------------------------- Anexo
    sec.append('<h2>Anexo. Reproducibilidad</h2>')
    sec.append(P("Todo está en <code>talleres/taller-01-fabrica-concentrado/codigo/seleccion/</code>. Desde esa carpeta:"))
    sec.append("<ul>"
               "<li><code>../../../../.venv/bin/python propiedades.py &gt; propiedades.txt</code>: alias de cada diseño (sin semillas).</li>"
               "<li><code>../../../../.venv/bin/python matriz_seleccion.py &gt; resultado_seleccion.txt</code>: matriz, escenarios, Monte Carlo, dominancia y perturbación. Semillas: 20261126 (pesos al azar; el Monte Carlo restringido continúa con el mismo generador) y 7 (perturbación de puntajes).</li>"
               "<li><code>./build_seleccion.sh</code>: genera las figuras, el HTML y el PDF <code>../../seleccion-diseno.pdf</code> con Chrome.</li>"
               "<li><code>verificar_seleccion.py</code>: comprueba que la matriz y los porcentajes del PDF coinciden con <code>resultado_seleccion.txt</code>.</li>"
               "<li>La semilla 20261125 es la del orden aleatorio de corridas del plan (<code>codigo/matriz_diseno.py</code>).</li></ul>")

    sec.append("<h2>Referencias</h2>")
    sec.append("<ul>"
               "<li>Montgomery, D. C. <i>Diseño y análisis de experimentos</i> (ed. española). Cap. 8, factoriales fraccionados 2<sup>k−p</sup> (págs. 303–362) y Tabla XII (págs. 663–679); cap. 6; cap. 4; cap. 13 (§13-4); §11-7, «Diseño robusto» (págs. 488–500). Consultados mediante las fichas de <code>notas/montgomery/</code>.</li>"
               "<li>Gutiérrez Pulido, H. y De la Vara Salazar, R. <i>Análisis y diseño de experimentos</i>, 2.ª ed. México: McGraw-Hill, 2008. Cap. 9, «Introducción al diseño robusto (Taguchi)», págs. 294–317; se cita por la guía del repositorio.</li>"
               "<li>Guía de diseños robustos del repositorio: <code>notas/diseno-robusto/Teoria_Disenos_Robustos.pdf</code> (§2.4, §4, §5–6, §8.5, §12.2).</li>"
               "<li>Tort-Martorell, X., Grima, P. y Marco, L.; actualizado por Correa Espinal, A. y Gutiérrez Rôa, F. <i>Fábrica de Concentrado para Animales</i>. Caso del taller, UNAL, 2026 (resumen en <code>talleres/taller-01-fabrica-concentrado/resumen-caso.md</code>).</li>"
               "<li>Plan experimental del taller: <code>talleres/taller-01-fabrica-concentrado/plan-experimental.md</code>.</li></ul>")
    return "\n".join(sec)


def build(figs, salida):
    r = leer()
    portada = ('<div class="portada"><div class="t">Selección del diseño experimental —<br>Taller Fábrica de Concentrado para Animales</div>'
               '<div class="s">Matriz de selección ponderada y análisis de sensibilidad</div>'
               '<div class="a">Diseño de Experimentos Avanzados (3008475) · Universidad Nacional de Colombia · 2026-II</div>'
               '<div class="a">Equipo: Juan Esteban Rodríguez Ochoa y Sebastián Zapata Henao</div>'
               '<div class="a">26 de noviembre de 2026</div></div>')
    h = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Selección del diseño experimental — Taller Fábrica de Concentrado para Animales</title>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/katex.min.css">
<script src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/katex.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/contrib/auto-render.min.js"></script>
<style>{CSS}</style></head><body>{portada}{contenido(r, figs)}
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
