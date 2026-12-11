#!/usr/bin/env python3
"""PDF «Respuestas a los comentarios del informe del taller, ronda 3» → HTML (KaTeX) para Chrome.

Uso: render_respuestas_ronda3.py html <carpeta_figuras> <salida.html>
     render_respuestas_ronda3.py paginas <pdf_in> <pdf_out>      (estampa el número de página; la portada no se numera)
Las cifras salen de calculos_ronda3.py (recalculadas desde los JSON del análisis y contrastadas con el encargo y el informe).
Mismo estilo visual que la ronda 2. No es un entregable ICONTEC.
"""
import base64
import sys
from pathlib import Path

import render_respuestas_ronda2 as R2
from render_respuestas_ronda2 import CSS, P, UL, OL, H4, EQ, CAJA, CITA, ESTADO, TABLA, inline
from calculos_ronda3 import V, b0, gT, mse1, t26, C
import cambios_ronda3 as CB
from textos import n, m

FIGS = "."


def img(nombre, pie):
    b = base64.b64encode((Path(FIGS) / nombre).read_bytes()).decode()
    return f'<figure><img src="data:image/png;base64,{b}"><figcaption>{pie}</figcaption></figure>'


def ANTES_DESPUES(antes, despues, contexto=None):
    s = []
    if contexto:
        s.append(f"<p class='nota'>{inline(contexto)}</p>")
    s.append('<div class="cita"><p><b>Antes</b></p><p>' + inline(antes) + '</p></div>')
    s.append('<div class="estado"><p><b>Después</b></p><p>' + inline(despues) + '</p></div>')
    return "\n".join(s)


def COM(num, texto, donde):
    return (CITA([texto], "Comentario") +
            f'<div class="cita" style="border-left-color:#9a9a9a;background:#f6f6f4"><p><b>Dónde</b></p><p>{inline(donde)}</p></div>')


def pv(p): return n(p, 3)


SEC = {
    1: ("3.7 Plan de las corridas de confirmación", "«El primer tratamiento son las condiciones actuales con almidón alto (2 corridas)…»"),
    2: ("4.6 Interacciones control × ruido", "«Ninguna δ es significativa al 5 %, y las líneas de la figura son casi paralelas…»"),
    3: ("4.9 Contraste con información externa, párrafo «Histórico»", "«…el caso reporta 470,13 y 68,82.»"),
    4: ("4.9 Contraste con información externa", "«Reconstrucción según la proporción de lotes. T se codifica −1 para almidón bajo y +1 para alto…» (y las ecuaciones que siguen)"),
    5: ("4.9 Contraste con información externa", "«Ninguna proporción de lotes reproduce el histórico: la planta tiene más fuentes de variación que los dos niveles de almidón del simulador. Se declara como limitación del análisis.»"),
    6: ("4.10 Corridas de confirmación, Tabla 15", "la tabla completa (columna «IP 95 %»)"),
    7: ("4.10 Corridas de confirmación, párrafo «Verificación del modelo»", "«Además se contrastó la media de cada par de corridas con la predicción de M1…»"),
    8: ("4.10 Corridas de confirmación, párrafo «Curvatura y error puro»", "«Curvatura y error puro.»"),
    9: ("6. Conclusiones", "«Tampoco se detectaron efectos de dispersión.»"),
    10: ("6. Conclusiones, párrafo de las corridas de confirmación", "«no hay indicio de curvatura»"),
    11: ("6. Conclusiones, párrafo de las corridas de confirmación", "«la única vía es controlar el almidón de la harina.»"),
}
TXT = {
    1: "No escrito, ayúdame a entender como es el procedimiento completo de saber si existe o no curvatura usando corridas de confirmación. Y este tema de la curvatura de donde viene?.",
    2: "No escrito, dame una explicacion detallada del procedimiento de este apartado, para yo entender como se sacaron los valores de cada parámetro, la prueba conjunta con las 5 interacciones dobles con ruido etc.",
    3: "No escrito, no era 470 y 60 ?",
    4: "Para este apartado quiero que dejes las referencias en donde se saco la información de calculo de media del ruido mediante la proporción de cada nivel.",
    5: "No escrito, no entiendo esta parte, acaso la tabla no muestra que para p = 0,00% se tiene una media muy cercana a la deseada?.",
    6: "No escrito, Intervalo de predicción o intervalo de confianza, son lo mismo?,",
    7: "No escrito, El procedimiento que se hace usando las corridas de confirmación esta explicada en literatura?, o esto es un invento?",
    8: "No escrito, necesito que me expliques en detalle este proceso de curvatura y error puro, en que capitulo del Montgomery se enseña eso?,",
    9: "Esto ya no lo dice la conclusión 4?.",
    10: "Agregar que no hay indicio para lo que entrega la prueba de confirmación.",
    11: "No escrito, Esta conclusión si es valida sabiendo que no se puede controlar el almidon como tal?",
}


def cabecera(k, titulo):
    return f"<h2 class='salto'>Comentario {k}. {titulo}</h2>" + COM(k, TXT[k], f"Sección {SEC[k][0]}; frase ancla: {SEC[k][1]}")


def portada():
    return ('<div class="portada"><div class="t">Respuestas a los comentarios<br>del informe, ronda 3</div>'
            '<div class="s">Documento de estudio: cada comentario, su respuesta paso a paso y el cambio que se hizo en el informe<br>Taller «Fábrica de Concentrado para Animales»</div>'
            '<div class="a">Diseño de Experimentos Avanzados (3008475) · Universidad Nacional de Colombia · 2026-II</div>'
            '<div class="a">6 de diciembre de 2026</div>'
            '<div class="a nota" style="margin-top:14mm">Material para entender y poder sustentar el procedimiento. No es un entregable ICONTEC.</div></div>')


def resumen():
    rows = [
        ["1", "3.7, primer tratamiento", "Pregunta", "Ninguno. De dónde viene la curvatura; el procedimiento completo está en el 8."],
        ["2", "4.6, «Ninguna δ es significativa…»", "Pregunta", "Ninguno. Cómo salen δ, SS, F0, P y la prueba conjunta."],
        ["3", "4.9, «Histórico»", "Pregunta", "Ninguno. El caso dice 470,13 y 68,82 (págs. 5 y 10), no 60."],
        ["4", "4.9, «Reconstrucción según la proporción de lotes»", "**Cambio**", "Frase nueva: origen de E(T) y V(T) con citas verificadas (Montgomery §2-2 y §11-7.2); la derivación es del equipo."],
        ["5", "4.9, «Ninguna proporción de lotes reproduce el histórico…»", "**Cambio** (pequeño)", "Frase al final: con p = 0 la media (462,57) queda cerca de 460 y la desviación baja a 9,06."],
        ["6", "4.10, Tabla 15", "Pregunta", "Ninguno. Intervalo de confianza (media) frente a intervalo de predicción (una observación)."],
        ["7", "4.10, «Verificación del modelo»", "Pregunta", "Ninguno. Qué es estándar, qué armó el equipo y qué puntos débiles hay."],
        ["8", "4.10, «Curvatura y error puro»", "Pregunta", "Ninguno. Procedimiento completo con cifras y capítulos del Montgomery."],
        ["9", "6. Conclusiones, «Tampoco se detectaron efectos de dispersión.»", "**Cambio**", "El párrafo suelto se funde con el anterior y se remite a la sección 5.5."],
        ["10", "6. Conclusiones, «no hay indicio de curvatura»", "**Cambio**", "Se precisa «con lo que entregan las corridas de confirmación»."],
        ["11", "6. Conclusiones, «la única vía es controlar el almidón de la harina.»", "**Cambio** (tres sitios)", "Se quita «única vía»; la mejora pasa a recomendación de compras (7.1). Ver el barrido al final de ese comentario."],
    ]
    s = ["<h2>Resumen de los once comentarios</h2>"]
    s.append(P("Además se quitaron los 11 comentarios del Word, se eliminó del índice la entrada «7.2 Estudios futuros y factores sin efecto» (la sección ya no existe) y se actualizaron los números de página del índice y de las listas."))
    s.append(TABLA(["N.º", "Dónde está el comentario", "Tipo", "Qué se hizo en el informe"], rows, cls="peq", left=(1, 2, 3)))
    s.append(P("**Cómo leer las cifras.** Casi todo se apoya en el modelo reducido M1 (media = $b_0$ + A, D, E, T y AD), con "
               f"$b_0={m(b0, 2)}$, $MS_E={m(mse1, 2)}$ con 26 gl y $S={m(mse1 ** 0.5, 2)}$, y en el modelo completo de 21 términos, con $MS_E={m(V['MSEc'], 2)}$ y 10 gl. "
               "Todas las cifras de este documento se recalcularon en `codigo/respuestas/calculos_ronda3.py` desde los archivos de resultados y coinciden con las del informe."))
    return "\n".join(s)


# ======================================================================================================= 8 (el procedimiento completo)
def c8():
    cu, pe, pares = V["curv"], V["pe"], V["pares"]
    s = [cabecera(8, "Curvatura y error puro, en detalle")]
    s.append(ESTADO(["Ninguno: es una explicación. El texto del informe ya está y no cambia."], "Cambio en el informe"))
    s.append(P("**En qué capítulo del Montgomery se enseña.** Es un tema que reparte el libro en tres lugares (citas verificadas en las fichas del repositorio):"))
    s.append(TABLA(["Tema", "Dónde", "Qué trae"], [
        ["Puntos centrales y prueba de curvatura", "Cap. 6, §6-6 «Adición de puntos centrales en el diseño 2^k» (ecs. 6-26 a 6-29 y ejemplo 6-6)", "Por qué el 2^k no ve la curvatura; $SS_{\\text{cuadrática pura}}$ (ec. 6-28); $MS_E$ de los puntos centrales (ec. 6-29); $F_0$ con 1 y $n_C-1$ gl"],
        ["Error puro y falta de ajuste", "Cap. 10, §10-8 «Prueba de falta de ajuste» (ecs. 10-56 a 10-62)", "$SS_{PE}=\\sum\\sum(y_{ij}-\\bar y_i)^2$ con $n-m$ gl (ecs. 10-58 y 10-59): variación entre réplicas, independiente del modelo"],
        ["Cociente de dos varianzas", "Cap. 2, §2-6 «Igualdad de dos varianzas» (ecs. 2-47 y 2-48); Gutiérrez–De la Vara, cap. 2, «Prueba para la igualdad de varianzas» (págs. 43–44)", "$F_0=S_1^2/S_2^2$ con $n_1-1$ y $n_2-1$ gl"],
    ], cls="peq", left=(0, 1, 2)))
    s.append(P("Las fichas no dan la página de cada subsección (solo las del capítulo completo: cap. 6, págs. 218–286; cap. 10, págs. 392–426; cap. 2, págs. 21–59), así que se cita sección y ecuación, no página."))

    s.append("<h3>A. Curvatura</h3>")
    s.append(P("**Idea.** El modelo del informe (efectos principales e interacciones) es lineal entre −1 y +1. Si la respuesta tuviera «panza» en un factor, el diseño de dos niveles no la vería. "
               "Se comprueba comparando el promedio de los puntos del centro con el promedio de los puntos factoriales: si el modelo es lineal, los dos estiman lo mismo."))
    s.append(H4("Paso 1. Promedio de los puntos factoriales"))
    s.append(P(f"Son las 32 corridas del diseño. En un diseño ortogonal con variables codificadas, el promedio de las 32 es el coeficiente $b_0$: $\\bar y_F=b_0={m(cu['yF'], 2)}$."))
    s.append(H4("Paso 2. Promedio de los puntos centrales"))
    s.append(P("Son las 4 lecturas en las condiciones actuales (A = 2 %, D = 85 °C, E = 250 l/min; B y C no tienen efecto). Dos con almidón bajo, de la prueba previa, y dos con almidón alto, de las corridas 34 y 38:"))
    s.append(EQ(r"\bar y_C=\frac{459{,}22+472{,}35+383{,}20+388{,}19}{4}=" + m(cu["yC"], 2)))
    s.append(P(f"**Por qué dos de cada nivel de T.** El almidón no tiene nivel central: o es bajo (55–65 %) o es alto (65–75 %). Entonces el «centro» se promedia mitad y mitad, igual que los puntos factoriales (16 con T bajo y 16 con T alto). "
               "El Montgomery lo dice así para factores cualitativos mezclados con cuantitativos: el punto central se coloca en el centro de los cuantitativos «para cada nivel» de los cualitativos (§6-6, recomendación 5). "
               "B no tiene centro (solo 40 o 60 rpm) y se dejó en 60; C = 80 % es su centro. Ninguno de los dos tiene efecto."))
    s.append(H4("Paso 3. Diferencia"))
    s.append(EQ(r"\bar y_C-\bar y_F=" + m(cu["yC"], 2) + "-" + m(cu["yF"], 2) + "=" + m(cu["dif"], 2)))
    s.append(P("Si no hay curvatura, esta diferencia es solo error aleatorio. Falta saber cuánto error aleatorio se espera."))
    s.append(H4("Paso 4. Error estándar de la diferencia"))
    s.append(P("Cada promedio tiene varianza $\\sigma^2$ dividida entre su número de corridas, y los dos son independientes, así que la varianza de la diferencia es $\\sigma^2(1/n_C+1/n_F)$. Se estima $\\sigma^2$ con el $MS_E$ de M1:"))
    s.append(EQ(r"EE=\sqrt{MS_E\left(\frac1{n_C}+\frac1{n_F}\right)}=\sqrt{" + m(mse1, 2) + r"\left(\frac14+\frac1{32}\right)}=" + m(cu["EE"], 2)))
    s.append(H4("Paso 5. Estadístico t y conclusión"))
    s.append(P("$H_0$: no hay curvatura (el promedio del centro es igual al factorial) frente a $H_A$: sí la hay."))
    s.append(EQ(r"t=\frac{" + m(cu["dif"], 2) + "}{" + m(cu["EE"], 2) + "}=" + m(cu["t"], 2) + r",\qquad \text{26 gl},\qquad P=" + m(cu["P"], 3)))
    s.append(P(f"El valor crítico es $t_{{0{{,}}025;\\,26}}={m(t26, 3)}$. Como ${m(cu['t'], 2)}<{m(t26, 3)}$ (o $P={m(cu['P'], 3)}>0{{,}}05$), no se rechaza $H_0$: no hay indicio de curvatura."))
    s.append(H4("Paso 6. La forma del libro (equivalente)"))
    s.append(P("Montgomery calcula una suma de cuadrados «cuadrática pura» (ec. 6-28) y la divide entre un cuadrado medio de error:"))
    s.append(EQ(r"SS_{\text{cuad. pura}}=\frac{n_Fn_C(\bar y_F-\bar y_C)^2}{n_F+n_C}=\frac{32\cdot4\cdot" + m(cu["dif"], 2) + r"^2}{36}=" + m(cu["SS"], 2) + r"\ \ (1\text{ gl})"))
    s.append(EQ(r"F_0=\frac{SS_{\text{cuad. pura}}}{MS_E}=\frac{" + m(cu["SS"], 2) + "}{" + m(mse1, 2) + "}=" + m(cu["F"], 2) + "=t^2"))
    s.append(P(f"Es el mismo contraste: $F_0=t^2$ ($1{{,}}46^2={m(cu['t'] ** 2, 2)}$) y el mismo $P={m(cu['P'], 3)}$. El valor crítico $F_{{0{{,}}05;\\,1;\\,26}}={m(cu['Fcrit_1_26'], 2)}$ no se supera."))
    s.append(H4("Qué es distinto del libro"))
    s.append(UL([
        "El libro corre los puntos centrales **dentro del mismo experimento aleatorizado** (y recomienda repartirlos en el tiempo) y usa como error el **error puro de esos puntos**, con $n_C-1$ gl (ec. 6-29). Aquí los puntos centrales se añadieron **después** y se usó el $MS_E$ de M1 (26 gl).",
        f"Como contraste, con el error puro de los cuatro pares (ver B) el cociente es $F_0={m(cu['SS'], 2)}/{m(pe['MS'], 2)}={m(V['curv_pe']['F'], 2)}$ con 1 y 4 gl, $P={m(V['curv_pe']['P'], 3)}$ (valor crítico $F_{{0{{,}}05;\\,1;\\,4}}={m(V['curv_pe']['Fcrit'], 2)}$). Lleva a la misma lectura: no hay indicio de curvatura.",
        "El libro prueba la **suma** de los coeficientes cuadráticos, no cada factor (no se sabe cuál causa la curvatura, y curvaturas de signo opuesto pueden cancelarse). Aquí pasa igual.",
    ]))
    s.append(img("curvatura.png", f"Figura. Promedio de las corridas factoriales y promedio de las corridas en el centro, por nivel de T. Las barras son ±1 error estándar de cada promedio (con el $MS_E$ de M1: "
                 f"{n((mse1 / 16) ** 0.5, 2)} para 16 corridas y {n((mse1 / 2) ** 0.5, 2)} para 2). El promedio factorial de cada nivel de T es $b_0\\mp\\gamma$. "
                 f"La diferencia de {n(cu['dif'], 2)} del paso 3 es el promedio de las dos diferencias de la figura (3,22 y 10,81); son las mismas diferencias que contrasta la sección 4.9 (T bajo) y la 4.10 (T alto)."))
    s.append(P(f"Cada diferencia de la figura se contrasta con $t=(\\bar y-\\hat y)/\\sqrt{{MS_E(1/2+h_0)}}$ y $h_0=1/16$: $t={n(V['porT']['bajo']['t'], 2)}$ ($P={pv(V['porT']['bajo']['P'])}$) con T bajo y $t={n(V['porT']['alto']['t'], 2)}$ ($P={pv(V['porT']['alto']['P'])}$) con T alto. "
               "Ninguna es significativa."))

    s.append("<h3>B. Error puro</h3>")
    s.append(H4("Paso 1. Qué es"))
    s.append(P("Es la variación entre corridas repetidas en **exactamente la misma combinación** de niveles. No depende de ningún modelo: si dos corridas tienen las mismas condiciones, lo único que las separa es el azar (Montgomery §10-8: $SS_{PE}$ «independiente del modelo»)."))
    s.append(H4("Paso 2. Por qué hace falta"))
    s.append(P(f"Las 32 corridas del diseño no tienen repeticiones. Su error ($MS_E={n(mse1, 2)}$ con 26 gl en M1) sale de los términos que se dejaron fuera del modelo, y eso descansa en suponer que esos términos son nulos. "
               "Si no lo fueran, el $MS_E$ estaría inflado por efectos reales. El error puro es una estimación independiente de $\\sigma^2$ con la cual contrastarlo."))
    s.append(H4("Paso 3. Los cuatro pares de repeticiones"))
    s.append(P("Para un par de observaciones $y_1,y_2$ en la misma combinación, el promedio es $\\bar y=(y_1+y_2)/2$ y la suma de cuadrados de las desviaciones respecto de él es $(y_1-\\bar y)^2+(y_2-\\bar y)^2=(y_1-y_2)^2/2$, con $2-1=1$ gl."))
    rows = [[p["nombre"], n(p["a"], 2), n(p["b"], 2), n(p["d"], 2), n(p["ss"], 2)] for p in pares] + [["**Suma**", "", "", "", f"**{n(pe['SS'], 2)}** (4 gl)"]]
    s.append(TABLA(["Par", "$y_1$", "$y_2$", "$y_1-y_2$", "$SS=(y_1-y_2)^2/2$"], rows, cls="peq", left=(0,), sel=(4,)))
    s.append(EQ(r"MS_{PE}=\frac{" + m(pe["SS"], 2) + r"}{4}=" + m(pe["MS"], 2) + r",\qquad \sqrt{MS_{PE}}=" + m(pe["raiz"], 2)))
    s.append(P("Las dos lecturas de la prueba previa se guardaron con 2 decimales; por eso la suma con ellas redondeadas difiere en menos de 0,01 de la del archivo de resultados."))
    s.append(H4("Paso 4. Comparación con el MSE de M1"))
    s.append(P("$H_0$: las dos estimaciones de la varianza del error son iguales ($\\sigma^2_{PE}=\\sigma^2_{M1}$) frente a $H_A$: son distintas. Es el cociente de dos varianzas independientes (Montgomery §2-6, ec. 2-48):"))
    s.append(EQ(r"F_0=\frac{MS_{PE}}{MS_E}=\frac{" + m(pe["MS"], 2) + "}{" + m(mse1, 2) + "}=" + m(pe["F"], 2) + r",\qquad 4\text{ y }26\text{ gl},\qquad P=" + m(pe["P"], 3)))
    s.append(P(f"El valor crítico $F_{{0{{,}}05;\\,4;\\,26}}={m(V['Fcrit_4_26'], 2)}$ no se supera. $P={pv(pe['P'])}$ es de cola superior; con una prueba de dos colas sería el doble (≈ {n(2 * pe['P'], 3)}), y la conclusión no cambia. "
               f"Las dos estimaciones son compatibles, de modo que $S={n(mse1 ** 0.5, 2)}$ es creíble (el error puro da {n(pe['raiz'], 2)}, algo mayor)."))
    s.append(H4("Paso 5. Límite"))
    s.append(P("Cuatro grados de libertad es poco: la prueba tiene poca potencia, es decir, solo detectaría una diferencia grande entre las dos varianzas. «No se rechaza» significa «no hay indicio de que difieran», no «son iguales»."))
    return "\n".join(s)


# ======================================================================================================= 1
def c1():
    s = [cabecera(1, "De dónde viene la curvatura y cómo se prueba")]
    s.append(ESTADO(["Ninguno. El comentario pide una explicación; el procedimiento numérico completo está en el comentario 8."], "Cambio en el informe"))
    s.append(H4("De dónde viene el tema"))
    s.append(P("Un diseño de dos niveles solo observa dos puntos por factor, y por dos puntos siempre pasa una recta. El modelo del informe (efectos principales más interacciones) supone, por eso, que entre −1 y +1 la respuesta cambia en línea recta. "
               "Si en realidad la respuesta hace «panza» (efecto cuadrático), el diseño no puede verlo: no hay un tercer punto con el cual comparar."))
    s.append(P("Montgomery lo dice así en el cap. 6, §6-6 «Adición de puntos centrales en el diseño 2^k»: el modelo con interacciones (ec. 6-26) admite cierta torsión del plano, pero no la curvatura cuadrática pura del modelo de segundo orden (ec. 6-27). "
               "El caso mismo toca el punto: la «diferencia máxima» entre niveles de la Tabla 1 (págs. 8 y 9 del caso) es la separación con la que todavía «la hipótesis de linealidad sea asumible»."))
    s.append(H4("Cómo se comprueba"))
    s.append(P("La forma estándar es añadir puntos en el centro de la región. Si la respuesta es lineal, el promedio de los puntos centrales debe coincidir con el promedio de los factoriales; si difieren más de lo que explica el error, hay curvatura (Montgomery §6-6, ec. 6-28). "
               "En este informe los puntos centrales son las cuatro lecturas en las condiciones actuales, que son el centro de la región para los factores con efecto (A, D, E), como recomienda el libro para un proceso en marcha (§6-6, recomendación 1). "
               "El cálculo con sus cifras está en el comentario 8."))
    return "\n".join(s)


# ======================================================================================================= 2
def c2():
    d = V["deltas"]
    ET = d[4]
    cj = V["conj"]
    s = [cabecera(2, "Cómo salen las δ y la prueba conjunta")]
    s.append(ESTADO(["Ninguno. Es una explicación del procedimiento de la sección 4.6; los valores del informe (Tabla 12 y el párrafo) no cambian."], "Cambio en el informe"))
    s.append(H4("Paso 1. Qué es δ y por qué importa"))
    s.append(P("El modelo de respuesta con ruido es"))
    s.append(EQ(r"y=\beta_0+\sum_i\beta_ix_i+\sum_{i\lt j}\beta_{ij}x_ix_j+\gamma T+\sum_i\delta_i\,x_iT+\varepsilon"))
    s.append(P("$\\delta_i$ es el coeficiente de la interacción del control $i$ con el almidón T: dice cuánto cambia el efecto del almidón cuando cambia ese control. "
               "La brecha entre almidón alto ($T=+1$) y bajo ($T=-1$) es la diferencia de las dos respuestas:"))
    s.append(EQ(r"y(T=+1)-y(T=-1)=2\left(\gamma+\sum_i\delta_ix_i\right)"))
    s.append(P(f"Si algún $\\delta_i\\neq0$, moviendo $x_i$ se achica (o agranda) la brecha; esa sería una palanca para volver el proceso insensible al almidón. Si todos son 0, la brecha es $2\\gamma={n(V['brecha'], 2)}$ g/dm³ en cualquier receta. "
               "Por eso son las hipótesis clave del diseño robusto:"))
    s.append(EQ(r"H_0:\ \delta_i=0\quad\text{frente a}\quad H_A:\ \delta_i\neq0\qquad(i=A,B,C,D,E)"))
    s.append(H4("Paso 2. Cómo se estima cada δ"))
    s.append(P("Se arma la columna de la interacción multiplicando, fila por fila, la columna del control por la de T (con signos ±1). Hay 16 corridas con producto +1 y 16 con −1. El **efecto** es la diferencia de los promedios de Y, y el coeficiente es la mitad del efecto, porque los niveles codificados −1 y +1 están a 2 unidades (Montgomery, cap. 10, reglas prácticas: $\\hat\\beta_j=\\text{efecto}_j/2$ con variables codificadas)."))
    s.append(P(f"**Ejemplo completo con E y T.** Con las 32 corridas: el promedio de Y donde $E\\cdot T=+1$ es ${m(ET['mas'], 2)}$ y donde $E\\cdot T=-1$ es ${m(ET['menos'], 2)}$."))
    s.append(EQ(r"\text{efecto}_{ET}=" + m(ET["mas"], 2) + "-" + m(ET["menos"], 2) + "=" + m(ET["efecto"], 2) + r",\qquad \delta_E=\frac{" + m(ET["efecto"], 2) + "}{2}=" + m(ET["delta"], 2)))
    s.append(H4("Paso 3. Suma de cuadrados de cada una"))
    s.append(P("Como el diseño es ortogonal ($X'X=32I$), la suma de cuadrados de un término es $N\\hat\\delta^2$ con $N=32$ (equivale a $N\\cdot\\text{efecto}^2/4$) y tiene 1 gl:"))
    s.append(EQ(r"SS_{ET}=32\cdot(" + m(ET["delta"], 2) + r")^2=" + m(ET["ss"], 2) + r"\qquad\left(=\frac{32\cdot(" + m(ET["efecto"], 2) + r")^2}{4}\right)"))
    s.append(H4("Paso 4. El error"))
    s.append(P(f"Se usa el $MS_E$ del modelo completo de 21 términos: $MS_E={n(V['MSEc'], 2)}$ con 10 gl. Los 10 gl son los contrastes del diseño que quedan sin término ($31-21=10$): corresponden a interacciones de tres o más factores, que se suponen despreciables (así lo dice la sección 4.3 del informe)."))
    s.append(H4("Paso 5. F0 y P de cada una"))
    s.append(P("$F_0=SS/MS_E$ y $P$ sale de la distribución $F$ con 1 y 10 gl (valor crítico al 5 %: "
               f"${m(V['Fcrit_1_10'], 2)}$). Con ET: $F_0={m(ET['ss'], 2)}/{m(V['MSEc'], 2)}={m(ET['f0'], 2)}$ y $P={m(ET['p'], 3)}$. Es lo mismo que el cuadrado de $t=\\delta/EE$, con $EE=\\sqrt{{MS_E/N}}={m(V['EE_coef'], 2)}$: $t={m(V['t_ET'], 2)}$, $t^2={m(V['t_ET'] ** 2, 2)}$."))
    rows = [[f"δ{f['k']} ({f['k']}T)", n(f["mas"], 2), n(f["menos"], 2), n(f["efecto"], 2), n(f["delta"], 2), n(f["ss"], 2), n(f["f0"], 2), pv(f["p"])] for f in d]
    rows.append(["**Suma de las cinco**", "", "", "", "", f"**{n(cj['SS'], 2)}** (5 gl)", "", ""])
    s.append(TABLA(["Término", "Prom. Y con producto +1", "Prom. Y con producto −1", "Efecto", "δ = efecto/2", "SS = 32δ²", "F0", "P-Value"], rows, cls="peq", left=(0,), sel=(4,)))
    s.append(P("Coinciden con la Tabla 12 del informe (AT 0,835; BT 0,630; CT 0,628; DT 0,719; ET 0,094). Ninguna llega a 0,05."))
    s.append(H4("Paso 6. La prueba conjunta de las cinco"))
    s.append(EQ(r"H_0:\ \delta_A=\delta_B=\delta_C=\delta_D=\delta_E=0\quad\text{frente a}\quad H_A:\ \text{alguna }\delta_i\neq0"))
    s.append(P("Se suman las cinco sumas de cuadrados y se divide entre sus 5 gl:"))
    s.append(EQ(r"SS=" + m(cj["SS"], 2) + r"\ (5\text{ gl}),\qquad MS=\frac{" + m(cj["SS"], 2) + "}{5}=" + m(cj["MS"], 2) + r",\qquad F_0=\frac{" + m(cj["MS"], 2) + "}{" + m(V["MSEc"], 2) + "}=" + m(cj["F0"], 2) + r"\ \ (5\text{ y }10\text{ gl}),\qquad P=" + m(cj["P"], 3)))
    s.append(P(f"El valor crítico es $F_{{0{{,}}05;\\,5;\\,10}}={m(V['Fcrit_5_10'], 2)}$; ${m(cj['F0'], 2)}$ no lo supera."))
    s.append(P("**Por qué se hace además de las cinco individuales.** Responde de una vez la pregunta «¿hay alguna palanca?» y evita leer cinco pruebas por separado, donde con 5 pruebas al 5 % hay más posibilidad de un falso positivo por azar. "
               "Es la prueba $F$ parcial por suma de cuadrados extra para un grupo de términos (Montgomery, cap. 10, §10-4.2, «Método de la suma de cuadrados extra», ecs. 10-35 y 10-36, con $r=5$ y el $MS_E$ del modelo completo). "
               "En un diseño ortogonal la suma de cuadrados extra del grupo es la suma de las individuales; eso lo garantiza $X'X=32I$ (la ficha no lo dice con esas palabras: es consecuencia del diseño, y aquí se comprobó numéricamente: $3{,}97+21{,}47+21{,}80+11{,}96+297{,}76=356{,}97$)."))
    s.append(H4("Paso 7. Lectura de la Figura 5"))
    s.append(P("La Figura 5 dibuja, para cada control, la densidad media con T bajo y con T alto en cada nivel del control. Las dos líneas casi paralelas significan que el almidón baja la densidad lo mismo en cualquier nivel del control: efecto aditivo, sin interacción. "
               "Si hubiera interacción, las líneas se cruzarían o se abrirían."))
    s.append(H4("Paso 8. Qué se concluye y qué no"))
    s.append(UL([
        "No se rechaza $H_0$ en ninguna prueba: con este experimento no se distingue ningún $\\delta_i$ de cero.",
        "«No significativo» no prueba que $\\delta$ sea exactamente 0; solo que, con este tamaño de experimento, no se separa del error.",
        f"Aun si el mayor (ET) fuera real, cambiaría la brecha en $2|\\delta_E|={n(V['cambio_brecha_ET'], 2)}$ g/dm³, sobre {n(V['brecha'], 2)}; la brecha quedaría muy por encima del ancho de la tolerancia (40) y tampoco serviría de palanca.",
    ]))
    return "\n".join(s)


# ======================================================================================================= 3
def c3():
    h = V["hist"]
    s = [cabecera(3, "¿El histórico es 470 y 60?")]
    s.append(ESTADO(["Ninguno: el informe está bien."], "Cambio en el informe"))
    s.append(P(f"No. El caso reporta una media de **{n(h['media'], 3)}** (que da 470,13) y una desviación estándar de **{n(h['sd'], 3)}** (que da 68,82), con N = {h['N']}."))
    s.append(UL([
        "**Pág. 5 del caso, Figura 2** (estadística descriptiva de Minitab del estudio previo de 300 muestras): Mean 470.129, StDev 68.819, N 300. El intervalo de confianza del 95 % para σ es 63.718 a 74.815. Lo comprobé mirando la imagen de la página.",
        "**Pág. 10, «Información complementaria»:** «una respuesta media (véase figura 2) de 470.13 gr/dm3 y una desviación tipo de 68.82».",
    ]))
    s.append(P("Busqué el número 60 en todo el texto del caso. Aparece solo como **B: caudal de alimentación, 60 rpm**: en la pág. 10, justo encima de esa frase, en la lista de condiciones actuales, y en la pág. 9 («40 ó 60 rpm»). "
               "Es una posible fuente de la confusión (está en la misma página que «470.13 … 68.82»); también el límite inferior del IC de σ, 63,7, se parece. Pero **no hay ninguna desviación de 60 en el caso**."))
    return "\n".join(s)


# ======================================================================================================= 4
def c4():
    s = [cabecera(4, "Referencias para la media y la varianza según la proporción de lotes")]
    s.append(CAJA([
        "**Respuesta honesta:** no sale de una fórmula ya hecha de un libro para este caso. Es una **derivación del equipo** con dos piezas estándar, que se citan. Por eso se añadió una frase que lo dice."], titulo="Qué es y qué no es"))
    s.append(H4("Pieza 1. Media y varianza de T"))
    s.append(P("T codificado es una variable que toma dos valores: $-1$ (almidón bajo) con probabilidad $1-p$ y $+1$ (almidón alto) con probabilidad $p$. Por la definición de valor esperado de una variable discreta, $E(y)=\\sum y\\,p(y)$ (Montgomery, cap. 2, §2-2, ec. 2-2):"))
    s.append(EQ(r"E(T)=(-1)(1-p)+(+1)\,p=2p-1"))
    s.append(P("Y por la definición de varianza de una variable discreta, $\\sigma^2=\\sum(y-\\mu)^2p(y)$ (§2-2, ec. 2-3):"))
    s.append(EQ(r"V(T)=(-1-(2p-1))^2(1-p)+(1-(2p-1))^2\,p=4p^2(1-p)+4(1-p)^2p=4p(1-p)"))
    s.append(P("Con $p=0{,}5$: $E(T)=0$ y $V(T)=1$, el supuesto del equipo."))
    s.append(H4("Pieza 2. Llevarlo al modelo de respuesta"))
    s.append(P("En el enfoque de la superficie de respuesta, el ruido es una variable aleatoria $z$ y el modelo es $y=f(x)+\\gamma z+\\varepsilon$ (Montgomery, cap. 11, §11-7.2, págs. 488–500). Con las reglas de $E$ y $V$ de §2-2 "
               "(constante que sale multiplicando: reglas 3 y 6; suma: reglas 7 y 10, con $z$ y $\\varepsilon$ independientes):"))
    s.append(EQ(r"E(y)=f(x)+\gamma\,E(z),\qquad V(y)=\gamma^2\sigma_z^2+\sigma^2"))
    s.append(P(f"Con $z=T$, $E(T)=2p-1$, $\\sigma_z^2=4p(1-p)$, $\\gamma={m(gT, 2)}$ y $\\sigma^2=MS_E={m(mse1, 2)}$, en las condiciones actuales:"))
    s.append(EQ(r"\text{media}=" + m(b0, 2) + r"-" + m(abs(gT), 2) + r"\,(2p-1),\qquad \text{desviación}=\sqrt{4\cdot" + m(abs(gT), 2) + r"^2\,p(1-p)+" + m(mse1, 2) + "}"))
    s.append(P("Esas son las ecuaciones del informe. Nota: el libro supone $E(z)=0$; aquí $E(T)\\neq0$ cuando $p\\neq0{,}5$, y por eso el término $\\gamma E(z)$ se conserva en la media (la regla 3 lo permite)."))
    s.append(H4("Citas buscadas"))
    s.append(UL([
        "**Montgomery, cap. 2, §2-2 «Media, varianza y valores esperados»** (ecs. 2-1 a 2-5 y la tabla de 12 reglas de $E$ y $V$): verificada en la ficha del repositorio. La ficha no da la página de la subsección (cap. 2, págs. 21–59).",
        "**Montgomery, cap. 11, §11-7.2** (págs. 488–500 para §11-7): ya citada en el informe; verificada.",
        "**Gutiérrez–De la Vara, cap. 2:** la ficha trae que el estadístico es una variable aleatoria y las distribuciones, pero **no** define valor esperado ni varianza con fórmulas ni sus reglas. No se encontró; no se cita.",
    ]))
    s.append(P("**Cambio en el informe.** Se añadió una frase justo después de las ecuaciones de $E(T)$ y $V(T)$, al comienzo del párrafo «Con p = 0,5 se tiene…»:"))
    s.append(ANTES_DESPUES("«Con p = 0,5 se tiene E(T) = 0 y σz² = 1; es el supuesto del equipo, pues el caso no da la proporción. …»",
                           "«" + CB.C4_NUEVA + "Con p = 0,5 se tiene E(T) = 0 y σz² = 1; es el supuesto del equipo, pues el caso no da la proporción. …»"))
    return "\n".join(s)


# ======================================================================================================= 5
def c5():
    mz = V["mezcla"]
    s = [cabecera(5, "¿Qué dice la Tabla 14 sobre p = 0?")]
    s.append(P("Son dos preguntas distintas, y su observación es cierta; el párrafo hablaba de otra cosa."))
    s.append(H4("Qué busca la Tabla 14"))
    s.append(P("No busca el objetivo (460), sino **reproducir el histórico del caso**: media 470,13 y desviación 68,82. La pregunta es si existe una proporción $p$ de lotes de almidón alto con la que M1 dé **a la vez** esa media y esa desviación."))
    rows = [[n(p, 2), n(mu, 2), n(sd, 2)] for p, mu, sd in mz] + [["histórico del caso", n(V["hist_caso"][0], 2), n(V["hist_caso"][1], 2)]]
    s.append(TABLA(["p", "Media predicha (g/dm³)", "Desviación (g/dm³)"], rows, cls="peq", left=(0,), sel=(0, 5)))
    s.append(P(f"No existe: la desviación máxima del modelo es {n(mz[2][2], 2)} (con $p=0{{,}}5$), menor que 68,82; la media máxima es {n(mz[0][1], 2)} (con $p=0$), menor que 470,13. "
               f"Además van en sentido contrario: cuando la media se acerca a 470 ($p\\to0$) la desviación baja a {n(mz[0][2], 2)}, lo opuesto a 68,82. "
               "Conclusión del párrafo: la planta real tiene más fuentes de variación que el almidón de dos niveles del simulador."))
    s.append(H4("Lo que usted observa"))
    s.append(P(f"Con $p=0$ (solo almidón bajo) la media predicha, {n(mz[0][1], 2)}, queda cerca de 460 y la desviación sería {n(mz[0][2], 2)} (fila marcada en la tabla; el valor está en la fila $p=0{{,}}00$ de la Tabla 14). "
               "Eso es cierto y es otra cosa: no sirve para reproducir el histórico, pero sí sustenta la recomendación sobre la materia prima (sección 7.1)."))
    s.append(P("**Cambio en el informe.** Se añadió al final del párrafo:"))
    s.append(ANTES_DESPUES("«… Ninguna proporción de lotes reproduce el histórico: la planta tiene más fuentes de variación que los dos niveles de almidón del simulador. Se declara como limitación del análisis.»",
                           "«… Se declara como limitación del análisis.»" + "<br><b>" + CB.C5_NUEVA.strip() + "</b>"))
    return "\n".join(s)


# ======================================================================================================= 6
def c6():
    ic = V["ic"]
    s = [cabecera(6, "Intervalo de confianza o intervalo de predicción")]
    s.append(ESTADO(["Ninguno. La Tabla 15 usa el intervalo de predicción, que es el correcto para corridas individuales."], "Cambio en el informe"))
    s.append(P("**No son lo mismo.** Los dos se centran en la predicción $\\hat y$ del modelo en un punto $x_0$, pero responden preguntas distintas. Sea $h_0=x_0'(X'X)^{-1}x_0$ (aquí $=x_0'x_0/32$):"))
    s.append(TABLA(["", "Intervalo de confianza (IC)", "Intervalo de predicción (IP)"], [
        ["Para qué", "la **media verdadera** de la respuesta en $x_0$", "**una observación nueva** en $x_0$"],
        ["Fórmula", "$\\hat y\\pm t\\sqrt{MS_E\\,h_0}$ (ec. 10-41)", "$\\hat y\\pm t\\sqrt{MS_E\\,(1+h_0)}$ (ec. 10-42)"],
        ["Incertidumbre que lleva", "solo la de los coeficientes estimados", "la de los coeficientes **y** el error aleatorio de esa corrida (el «1»)"],
        ["Ancho", "más angosto", "más ancho siempre"],
    ], cls="peq", left=(0, 1, 2)))
    s.append(P("Una corrida de confirmación es una observación nueva, así que le corresponde el IP. Citas: Montgomery, cap. 10, §10-5.2 «Respuesta media en un punto» (ecs. 10-40 y 10-41) y §10-6 «Predicción de nuevas observaciones de la respuesta» (ec. 10-42). "
               "La ficha trae la advertencia del libro: el IP es más ancho por el «1+» y no conviene extrapolar fuera de la región de los datos (vale también para el IC); eso es lo que pasa con A = 4 % y A = 5 %."))
    s.append(H4("Ejemplo: condiciones actuales con T alto"))
    s.append(P(f"$\\hat y={m(ic['yh'], 2)}$, $h_0=2/32={m(ic['h0'], 4)}$, $t_{{0{{,}}025;\\,26}}={m(ic['t'], 4)}$ y $MS_E={m(mse1, 2)}$."))
    s.append(EQ(r"\text{IC}:\ " + m(ic["yh"], 2) + r"\pm" + m(ic["t"], 4) + r"\sqrt{" + m(mse1, 2) + r"\cdot" + m(ic["h0"], 4) + r"}=" + m(ic["yh"], 2) + r"\pm" + m(ic["mitad_IC"], 2) + r"=[" + m(ic["IC"][0], 2) + r";\ " + m(ic["IC"][1], 2) + "]"))
    s.append(EQ(r"\text{IP}:\ " + m(ic["yh"], 2) + r"\pm" + m(ic["t"], 4) + r"\sqrt{" + m(mse1, 2) + r"\cdot" + m(1 + ic["h0"], 4) + r"}=" + m(ic["yh"], 2) + r"\pm" + m(ic["mitad_IP"], 2) + r"=[" + m(ic["IP"][0], 2) + r";\ " + m(ic["IP"][1], 2) + "]"))
    s.append(P(f"Las corridas 34 y 38 ({n(V['y34'], 2)} y {n(V['y38'], 2)}) caen **dentro del IP** [{n(ic['IP'][0], 2)}; {n(ic['IP'][1], 2)}] pero **fuera del IC** (cuyo extremo superior es {n(ic['IC'][1], 2)}). "
               "Eso es normal: el IC no está hecho para corridas individuales, solo dice dónde está la media verdadera. Si se usara el IC para juzgar las corridas, muchas parecerían «fuera» sin estarlo."))
    s.append(P(f"**Por qué la sección 4.9 sí usa un IC.** Allí se habla de la **media predicha** por el modelo en las condiciones de la prueba previa (IC 95 %: [{n(V['ic_prev'][0], 2)}; {n(V['ic_prev'][1], 2)}], con $h_0=2/32$ también): se pregunta dónde está la media verdadera, no dónde caerá una observación."))
    return "\n".join(s)


# ======================================================================================================= 7
def c7():
    s = [cabecera(7, "¿El procedimiento de confirmación está en la literatura o es un invento?")]
    s.append(ESTADO(["Ninguno. Revisé el informe: no atribuye a Montgomery ninguno de los contrastes armados por el equipo (las citas de Montgomery del informe son: cap. 6 para Lenth, Daniel y Box–Meyer, y §11-7.2 para el procedimiento de dos pasos y el modelo de la varianza)."], "Cambio en el informe"))
    s.append(P("**Conclusión.** No es un invento: es una combinación de herramientas del libro, con **dos contrastes armados por el equipo** a partir de fórmulas estándar. Si la profesora pregunta, conviene decir exactamente eso. Tres niveles:"))
    s.append("<h3>1. Estándar y citable</h3>")
    s.append(TABLA(["Qué se hizo", "Dónde está", "Estado"], [
        ["Corridas de confirmación para validar el modelo o la mejor combinación", "Montgomery, cap. 1, §1-4, paso 7: «realizar corridas de seguimiento y pruebas de confirmación para validar las conclusiones». Cap. 8, §8-2, ejemplo 8-3 (págs. 315–317 según la ficha), párrafo «Experimento de confirmación»: usar el modelo para predecir la respuesta en un punto de interés, correr el ensayo (quizá varias veces) y comparar lo predicho con lo observado", "Verificado en las fichas"],
        ["Comparar cada corrida con su intervalo de predicción", "Montgomery, cap. 10, §10-6, ec. 10-42", "Verificado"],
        ["Puntos centrales para probar curvatura", "Montgomery, cap. 6, §6-6, ecs. 6-28 y 6-29", "Verificado"],
        ["Error puro con repeticiones", "Montgomery, cap. 10, §10-8 (ecs. 10-58 y 10-59); cap. 6, §6-6 (ec. 6-29)", "Verificado"],
        ["Gutiérrez–De la Vara, cap. 8", "La ficha solo nombra «confirmación» en el orden de los temas; no trae el detalle", "No verificado"],
        ["Diapositivas de la profesora", "«Diseños Robustos.pdf» (53 diapositivas, leídas en texto): no habla de corridas de confirmación; las notas de clase del repositorio son de los temas 2 y 3", "No encontrado"],
    ], cls="peq", left=(0, 1, 2)))
    s.append("<h3>2. Derivado por el equipo de fórmulas estándar</h3>")
    s.append(P("**(i) El contraste t de la media de 2 corridas contra la predicción.** Es la misma lógica del IP, cambiando el «1» por «1/m» porque se promedian $m=2$ observaciones nuevas. La varianza de la diferencia entre el promedio observado $\\bar y$ y la predicción $\\hat y$ es la suma de dos partes independientes ($V(y_1-y_2)=V(y_1)+V(y_2)$, Montgomery §2-2, regla 10): $\\sigma^2/m$ del promedio y $\\sigma^2h_0$ de la predicción (§10-5.2, ec. 10-40):"))
    s.append(EQ(r"V(\bar y-\hat y)=\frac{\sigma^2}{m}+\sigma^2h_0\ \Rightarrow\ t=\frac{\bar y-\hat y}{\sqrt{MS_E\,(1/2+h_0)}}\ \ (26\text{ gl})"))
    s.append(P("Con las condiciones actuales: $t=10{,}81/\\sqrt{82{,}06\\,(1/2+1/16)}=10{,}81/6{,}79=1{,}59$, $P=0{,}124$. Los tres contrastes del informe (1,59; −0,01; −1,37) se recalcularon y coinciden."))
    s.append(P(f"**(ii) Error puro de los 4 pares frente al MSE de M1.** Cociente de dos varianzas independientes (Montgomery §2-6, ec. 2-48; Gutiérrez–De la Vara, cap. 2, págs. 43–44): $F_0={n(V['pe']['MS'], 2)}/{n(mse1, 2)}={n(V['pe']['F'], 2)}$ con 4 y 26 gl. "
               "Se usa como comprobación de que el error que M1 obtiene de los términos eliminados es creíble. Ese uso concreto no es un procedimiento con nombre en el libro."))
    s.append("<h3>3. Puntos débiles que hay que saber sustentar</h3>")
    s.append(UL([
        "Las corridas de confirmación se hicieron **después** y no aleatorizadas junto con el diseño; el libro corre los puntos centrales dentro del experimento y repartidos en el tiempo (§6-6, recomendación 3).",
        "Son **2 por punto**: poca información para cada contraste.",
        "Dos puntos (A = 4 % y A = 5 %) son **extrapolación** fuera de la región del diseño ($h_0=0{,}375$ y $0{,}6875$ frente a $0{,}0625$ en el centro).",
        "La prueba de curvatura usa el $MS_E$ de M1 y no solo el error puro (el libro usa el error puro de los puntos centrales).",
        "La prueba previa se guardó con 2 decimales.",
        "Por eso el informe dice «no hay indicio», no «se demuestra».",
    ]))
    return "\n".join(s)


# ======================================================================================================= 9, 10, 11
def c9():
    s = [cabecera(9, "¿La conclusión 4 ya dice lo mismo que «efectos de dispersión»?")]
    s.append(P("No es exactamente lo mismo, aunque las dos dan negativo."))
    s.append(UL([
        "La conclusión anterior (la 4) dice que ningún control cambia la variabilidad **transmitida** por el almidón: no hay interacciones control × ruido (sección 4.6, modelo de varianza constante).",
        "Los «efectos de dispersión» (sección 5.5) son otra comprobación: si algún factor cambia la variabilidad **residual**, la que queda después de descontar el almidón y los demás efectos. Se mide con $F^*=\\ln(s_+^2/s_-^2)$ sobre los residuos de M1; el mayor fue BT ($z=2{,}30$), y entre 21 comparaciones no es evidencia.",
    ]))
    s.append(P("Juntas dicen que **ninguna palanca reduce la variabilidad**, ni la transmitida ni la residual. Como frase suelta no se entendía, así que se fundió con la anterior."))
    s.append(P("**Cambio en el informe** (Conclusiones): se eliminó el párrafo suelto y se añadió al final del párrafo anterior."))
    s.append(ANTES_DESPUES("«… En el sentido de la sección 2.1, no hay problema de diseño robusto con estos factores.»<br>(párrafo siguiente, aparte) «Tampoco se detectaron efectos de dispersión.»",
                           "«… En el sentido de la sección 2.1, no hay problema de diseño robusto con estos factores." + CB.C9_NUEVA + "»"))
    return "\n".join(s)


def c10():
    s = [cabecera(10, "Precisar «no hay indicio de curvatura»")]
    s.append(P("Aplicado tal cual. La precisión es honesta: «no hay indicio» vale para lo que entregan las cuatro lecturas del centro y las confirmaciones (comentarios 7 y 8), no es una demostración de linealidad."))
    s.append(ANTES_DESPUES("«… " + CB.C10_ANTES + " …»", "«… " + CB.C10_DESPUES + " …»"))
    return "\n".join(s)


def c11():
    s = [cabecera(11, "¿Es válido concluir que la única vía es controlar el almidón?")]
    s.append(P("**La objeción es correcta.** El caso define el almidón como factor de ruido: «un factor que varía mucho en función de la partida de material, y depende de su origen y de cual es el suministrador. Por tanto, este factor debía tratarse como un factor de ruido» (caso, pág. 8); "
               "en la pág. 10 figura «T: Porcentaje de almidón en las harinas: No controlado» y la nota de la pág. 9 dice que fijarlo «es una tarea bastante compleja». (También en `resumen-caso.md`, §4.)"))
    s.append(P("Lo que los datos sí sostienen: con los factores A–E, dentro de los rangos del caso, no se puede cumplir la tolerancia con lotes de almidón alto, y ningún control reduce la brecha. «La única vía es controlar el almidón» va más allá por dos razones:"))
    s.append(OL([
        "contradice la premisa si se entiende como un ajuste del proceso (el almidón no se controla en producción);",
        "«única» no está demostrado: no se estudiaron otros factores del diagrama causa-efecto (caso, Figura 3, pág. 7).",
    ]))
    s.append(P("Lo defendible es presentarlo como **recomendación de gestión de la materia prima** (especificación de compra, selección de proveedor, inspección de recepción), fuera del alcance del experimento."))
    s.append("<h3>Cambios (tres sitios)</h3>")
    s.append(H4("a) 6. Conclusiones, final del párrafo de las corridas de confirmación"))
    s.append(ANTES_DESPUES("«… tampoco los lleva a la tolerancia" + CB.C11A_ANTES + "»", "«… tampoco los lleva a la tolerancia" + CB.C11A_DESPUES + "»"))
    s.append(H4("b) 4.10, párrafo «Lotes de almidón alto.»"))
    s.append(ANTES_DESPUES("«… tampoco los lleva a la tolerancia" + CB.C11B_ANTES + " Cautela: …»", "«… tampoco los lleva a la tolerancia" + CB.C11B_DESPUES + " Cautela: …»"))
    s.append(H4("c) 7.1, párrafo «Materia prima.»"))
    s.append(ANTES_DESPUES("«Materia prima. " + CB.C11C1_ANTES + " especificar al proveedor … " + CB.C11C2_ANTES + "»",
                           "«Materia prima. " + CB.C11C1_DESPUES + " especificar al proveedor … " + CB.C11C2_DESPUES + "»"))
    s.append(H4("Barrido de otras frases (no se cambiaron)"))
    s.append(UL([
        "**«única vía»:** ya no queda ninguna (se comprobó en el documento resultante).",
        "**Resumen:** «El problema de variabilidad es, según estos datos, de la materia prima.» No dice que el almidón se pueda controlar; **no se tocó**, pero conviene que lo lea con la nueva lógica.",
        "**6. Conclusiones, párrafo «Con almidón bajo (55–65 %) el proceso ya queda centrado…»:** «un problema de la materia prima». Igual que el anterior; no se tocó.",
        "**7.1, párrafo «Si no se puede controlar el almidón.»:** «Ninguna receta de la región cumple la tolerancia. Como ningún control reduce la variabilidad que transmite el almidón, ajustar A–E no resuelve el problema.» Es coherente con el cambio y no afirma que se pueda controlar; no se tocó.",
        "**Tabla de criterios de selección:** «Es la única palanca para reducir la varianza que transmite el almidón; sin estas interacciones no hay problema de diseño robusto» se refiere a las interacciones control × ruido (sección 2.1), no al control del almidón.",
    ]))
    return "\n".join(s)


def cierre():
    s = ["<h2>Lo que no se pudo verificar</h2>"]
    s.append(UL([
        "**Páginas del Montgomery por subsección.** Las fichas dan las páginas del capítulo (cap. 2: 21–59; cap. 6: 218–286; cap. 10: 392–426) y las de §11-7 (488–500) y del ejemplo 8-3 (315–317), pero no la de §2-2, §2-6, §6-6, §10-4.2, §10-5.2, §10-6 ni §10-8. Se cita sección y ecuación; **la página exacta no está verificada**. El PDF del libro es un escaneo sin texto y no está en el repositorio.",
        "**Gutiérrez–De la Vara, cap. 2, valor esperado y varianza.** La ficha no los define; no se cita para eso. Sí está verificada su prueba de igualdad de varianzas (págs. 43–44).",
        "**Gutiérrez–De la Vara, cap. 8, corridas de confirmación.** La ficha solo las nombra en el índice de temas; el detalle no se verificó.",
        "**Corridas de confirmación en las diapositivas de la profesora.** No se encontraron en «Diseños Robustos.pdf» ni en las notas de clase (temas 2 y 3).",
        "**Que «única vía» no esté en otros archivos.** Solo se barrió el Word del informe.",
        "**Que «el problema no tiene solución dentro del proceso» (comentario 11, cambio a) no sea una afirmación demasiado fuerte.** Está calificada con «con los factores estudiados», pero habla de un resultado sobre factores no estudiados; la decisión de la redacción fue del encargo.",
    ]))
    s.append("<h2>Ediciones suyas que se conservaron</h2>")
    s.append(UL([
        "Se quitó la semilla en 3.7 («El orden se sorteó con numpy.»): se mantiene quitada.",
        "Se quitó «Por tanto,» en una conclusión: se mantiene.",
        "Se borró la sección 7.2 completa (título y dos párrafos): se mantiene borrada; se eliminó del índice la entrada que quedaba y se comprobó que ningún párrafo la mencionaba.",
        "El resto del documento se parchó sobre el archivo tal como estaba, sin regenerarlo.",
    ]))
    s.append("<h2>Anexo. Cifras recalculadas</h2>")
    s.append(P("Todas se calcularon en `codigo/respuestas/calculos_ronda3.py` con `assert` contra los valores del encargo y del informe: efectos, δ, SS, F0 y P de las cinco interacciones control × ruido y de la prueba conjunta; IC e IP; "
               "diferencia, error estándar, t, SS y F de la curvatura; F con error puro; SS por par y suma; contrastes t de las medias de los pares; media y desviación para cada $p$. **Todas coinciden.**"))
    s.append(P("Archivos: `codigo/respuestas/calculos_ronda3.py`, `figuras_respuestas_ronda3.py`, `cambios_ronda3.py`, `render_respuestas_ronda3.py`, `build_respuestas_ronda3.sh`."))
    return "\n".join(s)


def build(figs, salida):
    global FIGS
    FIGS = figs
    cuerpo = "\n".join([portada(), resumen(), c1(), c2(), c3(), c4(), c5(), c6(), c7(), c8(), c9(), c10(), c11(), cierre()])
    h = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Respuestas a los comentarios del informe, ronda 3</title>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/katex.min.css">
<script src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/katex.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/contrib/auto-render.min.js"></script>
<style>{CSS}</style></head><body>{cuerpo}
<script>document.addEventListener("DOMContentLoaded",function(){{renderMathInElement(document.body,{{delimiters:[{{left:"$$",right:"$$",display:true}},{{left:"$",right:"$",display:false}}],throwOnError:false}});}});</script>
</body></html>"""
    Path(salida).write_text(h, encoding="utf-8")
    print("html:", salida)


if __name__ == "__main__":
    if sys.argv[1] == "paginas":
        R2.paginas(sys.argv[2], sys.argv[3])
    else:
        build(sys.argv[2], sys.argv[3])
