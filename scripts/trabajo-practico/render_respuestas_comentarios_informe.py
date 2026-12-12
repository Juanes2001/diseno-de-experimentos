#!/usr/bin/env python3
"""Respuestas a los comentarios de pregunta («No escrito») del informe final del trabajo práctico (11 dic 2026).

Uso: render_respuestas_comentarios_informe.py <analisis_medicion.json> <salida.html>
Las cifras salen del JSON del análisis; el HTML se imprime a PDF con Chrome (build_respuestas_comentarios_informe.sh).
"""
import json
import sys

import numpy as np

A = json.load(open(sys.argv[1]))
R = A["resumen"]["fit_sech"]["por_corriente"]
RG = A["resumen"]["fit_gauss"]["por_corriente"]
G = A["globales"]
AN = A["resumen"]["fit_sech"]["anova"]
LEV, BAR = A["resumen"]["fit_sech"]["levene"][1], A["resumen"]["fit_sech"]["bartlett"][1]
CUR = {"I1": "5 A", "I2": "6 A", "I3": "7 A"}


def f(v, nd=1):
    return f"{v:.{nd}f}".replace("-", "−").replace(".", ",")


def tres(clave, nd=2, d=R):
    return f"{f(d['I1'][clave], nd)}, {f(d['I2'][clave], nd)} y {f(d['I3'][clave], nd)}"


e1 = np.array(R["I1"]["residuos"])
num1, den1 = float(np.sum(np.diff(e1) ** 2)), float(np.sum(e1 ** 2))
r1 = {c: float(np.sum(np.array(R[c]["residuos"])[1:] * np.array(R[c]["residuos"])[:-1]) / np.sum(np.array(R[c]["residuos"]) ** 2)) for c in R}
t1 = A["dias"]["I1"]["trazas"][0]["fit_sech"]
d_estrella = R["I1"]["delta_det"] / R["I1"]["S"]
ac5_um = R["I1"]["media"] / 0.6482 / 6.6713

CSS = """
@page { size: letter; margin: 25mm 22mm 22mm 25mm; }
body { font-family: Arial, Helvetica, sans-serif; font-size: 10.5pt; color: #0b0b0b; line-height: 1.45; }
h1 { font-size: 15pt; margin: 0 0 4px; }
h2 { font-size: 11.5pt; margin: 20px 0 4px; page-break-after: avoid; border-top: 1px solid #9a9a9a; padding-top: 10px; }
p { margin: 0 0 7px; text-align: justify; }
.sub { color: #444; font-size: 9.5pt; margin-bottom: 14px; }
.cita { border-left: 3px solid #9a9a9a; padding: 3px 10px; margin: 4px 0 8px; color: #333; font-size: 9.5pt; background: #f6f6f4; }
.cambio { border: 1px solid #b8b8b8; padding: 5px 10px; margin: 6px 0 4px; font-size: 9.8pt; background: #fbfbf9; }
ol, ul { margin: 3px 0 7px 22px; padding: 0; } li { margin: 2px 0; text-align: justify; }
table { border-collapse: collapse; margin: 4px 0 8px; font-size: 9.5pt; }
th { background: #e8e8e8; border: 1px solid #9a9a9a; padding: 3px 7px; } td { border: 1px solid #9a9a9a; padding: 2px 7px; text-align: right; }
td.l { text-align: left; }
.katex-display { margin: 4px 0 8px; }
"""

H = []


def preg(n, com, donde, cita, *parrafos, cambio=None):
    H.append(f"<h2>{n}. {com}</h2>")
    H.append(f'<div class="cita"><b>{donde}.</b> {cita}</div>')
    for p in parrafos:
        H.append(p if p.lstrip().startswith("<") else f"<p>{p}</p>")
    if cambio:
        H.append(f'<div class="cambio"><b>Qué cambió en el informe:</b> {cambio}</div>')


H.append("<h1>Respuestas a los comentarios de pregunta del informe final</h1>")
H.append('<div class="sub">Trabajo práctico: verificación del ancho de pulso con el autocorrelador · comentarios «No escrito» del 11 de diciembre de 2026 · '
         "18 preguntas, en el orden en que aparecen en el documento. Los números de sección y de tabla son los del informe ya actualizado.</div>")

preg(1, "¿Qué es EE?", "Tabla del resultado por traza (sección 3.1), columna «± EE»", "τ<sub>p</sub> ajuste sech² (fs) · ± EE",
     f"""EE es el <b>error estándar</b>. En esa tabla era el error estándar del ancho τ<sub>p</sub> que da el ajuste de <i>una</i> traza: al ajustar el modelo a las 22 lecturas,
el programa (curve_fit de scipy) devuelve el valor de τ<sub>p</sub> y una matriz de covarianza; la raíz del elemento de τ<sub>p</sub> en esa matriz es su error estándar. Dice con qué
precisión quedó determinado el ancho de esa traza en particular. Por ejemplo, la traza R01 de 5 A dio {f(t1['tau_p'])} ± {f(t1['se_tau_p'])} fs.""",
     f"""No hay que confundirlo con el otro error estándar del informe, el de la media, EE = S/√n, que mide la precisión del promedio de las nueve réplicas
({tres('EE', 2)} fs a 5, 6 y 7 A) y es el que entra en la prueba t.""",
     cambio="la columna «± EE» salió de la tabla al reducir columnas (comentario sobre las tablas); el error estándar de la media sigue en las salidas de la prueba t de la sección 3.4.")

preg(2, "¿Qué es CV?", "Sección 3.2", "…la dispersión entre réplicas es del mismo orden (S de 2,03, 1,83 y 2,07 fs; CV ≈ 1 %).",
     f"""CV es el <b>coeficiente de variación</b>: la desviación estándar expresada como porcentaje de la media, CV = 100·S/ȳ. Sirve para comparar la dispersión de grupos con medias
distintas. Con el ajuste sech²: 100 × {f(R['I1']['S'], 2)}/{f(R['I1']['media'], 2)} = {f(R['I1']['CV'], 2)} % a 5 A, {f(R['I2']['CV'], 2)} % a 6 A y {f(R['I3']['CV'], 2)} % a 7 A. Por eso el texto dice «CV ≈ 1 %»:
las réplicas de una misma sesión difieren entre sí cerca del 1 % del ancho medido.""")

preg(3, "¿Cómo así que «la hoja tal cual» y «la hoja reinterpretada»?", "Sección 3.2, ajuste gaussiano",
     "La razón con la hoja tal cual (ȳ/τ<sub>0</sub>) es 2,22, 2,31 y 3,14; con la hoja reinterpretada (ȳ/τ<sub>0,G</sub>)…",
     """Eran dos valores de referencia para comparar el ajuste gaussiano. <b>La hoja tal cual</b> son los números de fábrica sin tocar: 107, 76 y 54 fs. <b>La hoja reinterpretada</b> partía de que
el fabricante obtuvo esos números multiplicando el ancho de su traza por 0,65 (forma sech²); si esa misma traza de fábrica se leyera como gaussiana (factor 0,7071), el ancho sería
τ<sub>0</sub> × 0,7071/0,65 = 116,4, 82,7 y 58,7 fs. La idea era comparar «gaussiana contra gaussiana».""",
     cambio="siguiendo tu comentario, la reinterpretación se eliminó de todo el informe (texto, tablas, salidas, conclusiones y capítulo 5). Los valores de fábrica quedan fijos en 107, 76 y 54 fs "
            "para las dos formas, y la sección 3.4.3 ahora dice cuál forma queda más cerca de la hoja: la sech².")

preg(4, "Explicación detallada de Durbin-Watson, de la autocorrelación de primer orden y del estadístico conjunto", "Sección 3.3.1",
     f"…el estadístico de Durbin-Watson de los residuos es {tres('DW')} por corriente y {f(G['DW_global'], 2)} en conjunto…",
     """<b>Qué se quiere comprobar.</b> La prueba t supone que las nueve réplicas son independientes: que el valor de una traza no depende del de la anterior. La amenaza típica es una deriva
(el láser se calienta, el montaje se desalinea poco a poco): si la hay, las trazas vecinas en el tiempo se parecen entre sí más de lo que se parecerían por azar.""",
     """<b>Residuos.</b> A cada ancho se le resta la media de su corriente: e<sub>t</sub> = τ<sub>p,t</sub> − ȳ, con t = 1, …, 9 en el orden en que se midieron. El residuo es lo que
queda de cada réplica al quitar el nivel de la corriente.""",
     """<b>Autocorrelación de primer orden.</b> Es la correlación entre cada residuo y el inmediatamente anterior (desfase de una posición; la de segundo orden usaría un desfase de dos):""",
     r"<p>$$r_1 = \frac{\sum_{t=2}^{n} e_t\,e_{t-1}}{\sum_{t=1}^{n} e_t^{2}}$$</p>",
     """Si r<sub>1</sub> es positiva, los residuos vecinos tienen el mismo signo (rachas, deriva). Si es negativa, se alternan. Si es cercana a cero, no hay relación entre una traza y la siguiente,
que es lo que pide la independencia.""",
     """<b>El estadístico.</b> Durbin-Watson mide lo mismo con las diferencias entre residuos consecutivos:""",
     r"<p>$$d = \frac{\sum_{t=2}^{n} (e_t - e_{t-1})^{2}}{\sum_{t=1}^{n} e_t^{2}} \approx 2\,(1 - r_1)$$</p>",
     """<ul><li>d va de 0 a 4.</li><li>d cercano a 2: no hay autocorrelación de primer orden.</li><li>d bastante menor que 2 (hacia 0): autocorrelación positiva, que es la peligrosa (deriva).</li>
<li>d bastante mayor que 2 (hacia 4): autocorrelación negativa (alternancia).</li></ul>""",
     f"""<b>Ejemplo con 5 A.</b> Los residuos en orden son {", ".join(f(x, 2) for x in e1)} fs. La suma de los cuadrados de las ocho diferencias consecutivas es {f(num1, 1)} y la suma de los
cuadrados de los nueve residuos es {f(den1, 1)}; d = {f(num1, 1)}/{f(den1, 1)} = {f(num1 / den1, 2)}. A 6 y 7 A el mismo cálculo da {f(R['I2']['DW'], 2)} y {f(R['I3']['DW'], 2)}. Las
autocorrelaciones r<sub>1</sub> son {f(r1['I1'], 2)}, {f(r1['I2'], 2)} y {f(r1['I3'], 2)}: pequeñas y negativas, es decir, sin rastro de deriva. (Con solo nueve datos la aproximación
d ≈ 2(1 − r<sub>1</sub>) es burda; el informe reporta d calculado con su fórmula exacta.)""",
     f"""<b>El estadístico conjunto ({f(G['DW_global'], 2)}).</b> Se arma una sola serie con los 27 residuos, cada uno respecto de la media de su propia corriente, en orden cronológico: las nueve trazas
de 5 A (27 de octubre), luego las nueve de 6 A (28) y las nueve de 7 A (29). A esa serie de 27 se le aplica la misma fórmula. Como a cada corriente se le quitó su media, el salto de nivel
entre corrientes no entra. La salvedad es que la serie une tres sesiones, de modo que dos de las 26 diferencias son entre la última traza de un día y la primera del siguiente; por eso es un
resumen, y los tres valores por corriente son los que cuentan.""",
     """<b>Cómo usarlo y con qué cautela.</b> La prueba formal compara d con dos cotas tabuladas (d<sub>L</sub> y d<sub>U</sub>) pensadas para regresión, y las tablas usuales empiezan en muestras
mayores que la nuestra. Con n = 9 el estadístico tiene poca potencia, así que lo usamos como indicador descriptivo junto con la gráfica de τ<sub>p</sub> contra el orden de medición (figura 21),
que no muestra tendencia ni rachas. Lo que no puede comprobar ninguna de las dos cosas es la independencia entre días, porque cada corriente se midió en un solo día.""",
     cambio="ninguno en el texto de la sección; solo salió la figura de residuos que marcaste como sobrante.")

preg(5, "¿La normalidad en un diseño de comparación simple también se estudia con los residuos, o eso es solo desde los diseños de un factor?", "Título de la sección 3.3.2", "3.3.2 Normalidad",
     """El supuesto es siempre el mismo en todos los diseños: que los <b>errores</b> ε del modelo sean normales. Lo que cambia es cómo se estiman esos errores.""",
     """<ul><li><b>Una muestra frente a un patrón (nuestro caso).</b> El modelo es y<sub>j</sub> = μ + ε<sub>j</sub> y el residuo es e<sub>j</sub> = y<sub>j</sub> − ȳ. Los residuos son los mismos datos
desplazados una constante, y las pruebas de normalidad no cambian al sumar una constante. Probar la normalidad de los datos o la de los residuos da exactamente el mismo resultado; por eso el
informe prueba directamente los nueve τ<sub>p</sub> de cada corriente.</li>
<li><b>Dos muestras o un factor con varios niveles.</b> El modelo es y<sub>ij</sub> = μ<sub>i</sub> + ε<sub>ij</sub>. Ahí no se pueden juntar los datos crudos, porque cada grupo tiene otra media; se
resta a cada dato la media de su grupo y se prueba la normalidad de todos los residuos juntos, lo que además supone varianzas iguales. Es la misma idea, extendida.</li></ul>""",
     f"""En el informe la normalidad se prueba por corriente porque cada corriente tiene su propia prueba t con su propia S. Como dato adicional, si se juntan los 27 residuos la prueba de
Shapiro-Wilk da P = {f(G['shapiro_P'], 3)}: en conjunto se nota la cola derecha que producen las dos réplicas altas de 5 A y la de 6 A. Es coherente con lo que se discute en la pregunta 7.""")

preg(6, "Explicación detallada de la prueba de Shapiro-Wilk", "Sección 3.3.2", f"Shapiro-Wilk P = {f(R['I2']['shapiro_P'], 3)} y {f(R['I3']['shapiro_P'], 3)}",
     """<b>Qué prueba.</b> H<sub>0</sub>: la muestra viene de una distribución normal. H<sub>A</sub>: no viene de una normal.""",
     """<b>La idea.</b> Si los datos son normales, al ordenarlos de menor a mayor deben caer sobre una recta cuando se grafican contra los valores que se esperan de una normal (eso es la gráfica de
probabilidad normal). Shapiro-Wilk convierte «qué tan recta es esa gráfica» en un número. Compara dos estimaciones de la varianza: una que solo es buena si los datos son normales (sale de la
pendiente de esa recta) y la varianza muestral de siempre.""",
     r"<p>$$W = \frac{\left(\sum_{i=1}^{n} a_i\,x_{(i)}\right)^{2}}{\sum_{i=1}^{n} (x_i - \bar x)^{2}}$$</p>",
     """<ul><li>x<sub>(1)</sub> ≤ x<sub>(2)</sub> ≤ … ≤ x<sub>(n)</sub> son los datos ordenados.</li>
<li>a<sub>i</sub> son coeficientes fijos que dependen solo de n; salen de los valores esperados de una muestra normal ordenada y están tabulados (el programa los calcula).</li>
<li>W queda entre 0 y 1. Cerca de 1: los datos se comportan como una normal. Cuanto más baja, más se apartan. W es, aproximadamente, el cuadrado de la correlación de la gráfica de probabilidad normal.</li></ul>""",
     """<b>Cómo se usa.</b> (1) Se ordenan los datos. (2) Se calcula W. (3) Se obtiene el valor P, la probabilidad de un W tan bajo o más si los datos fueran normales. (4) Si P < α = 0,05 se rechaza
la normalidad; si P ≥ 0,05 no hay evidencia en contra (lo cual no demuestra que sean normales).""",
     f"""<b>Nuestros resultados (ajuste sech²).</b> W = {f(R['I1']['shapiro_W'], 3)} con P = {f(R['I1']['shapiro_P'], 3)} a 5 A; W = {f(R['I2']['shapiro_W'], 3)} con P = {f(R['I2']['shapiro_P'], 3)} a 6 A;
W = {f(R['I3']['shapiro_W'], 3)} con P = {f(R['I3']['shapiro_P'], 3)} a 7 A. Solo 5 A queda por debajo de 0,05.""",
     """<b>Cautelas.</b> Es la prueba de normalidad más potente para muestras pequeñas, pero con n = 9 uno o dos valores apartados bastan para bajar W, y al revés, una muestra tan pequeña puede
pasar la prueba sin ser normal. Por eso se acompaña de la gráfica y de una segunda prueba (Anderson-Darling, pregunta 9).""")

preg(7, "¿Qué implica que a 6 y 7 A haya normalidad y a 5 A no? ¿Cómo se demuestra que igual se pueden sacar conclusiones?", "Sección 3.3.2",
     f"A 5 A la prueba da P = {f(R['I1']['shapiro_P'], 3)}: los nueve valores están en un rango de 5 fs, con dos réplicas en 216 fs y el resto entre 211 y 214…",
     f"""<b>Qué implica.</b> A 5 A dos de las nueve réplicas dieron 216 fs y las otras siete quedaron entre 211 y 214 fs. Esa muestra es asimétrica (cola a la derecha) y la prueba lo detecta
(P = {f(R['I1']['shapiro_P'], 3)} con sech², {f(RG['I1']['shapiro_P'], 3)} con gaussiana). La consecuencia es que, a 5 A, el valor P de la prueba t es una aproximación y no un valor exacto.
A 6 y 7 A no hay ese problema.""",
     """<b>Por qué la conclusión se sostiene.</b> Hay tres argumentos independientes:""",
     f"""<ol><li><b>La prueba t tolera desviaciones moderadas de la normalidad</b> cuando se comparan medias (Montgomery, sec. 2-4). Lo que se afecta es el valor P cuando el resultado está cerca
del límite, y aquí no lo está.</li>
<li><b>El tamaño del efecto.</b> A 5 A, t<sub>0</sub> = {f(R['I1']['t0'], 1)} frente a un valor crítico de 2,306. La diferencia con la hoja es de {f(R['I1']['dif'], 0)} fs y la dispersión entre réplicas es de
{f(R['I1']['S'], 1)} fs: el valor más bajo de las nueve réplicas ({f(min(R['I1']['valores']), 1)} fs) está a más de 100 fs del patrón. Ninguna forma razonable de la distribución cambia eso.</li>
<li><b>Una prueba que no supone normalidad da lo mismo.</b> La prueba de Wilcoxon (pregunta 8) rechaza H<sub>0</sub> en las tres corrientes con P = 0,0039. Incluso la prueba de signos, que
no supone ni simetría, da ese mismo valor, porque las nueve diferencias son positivas.</li></ol>""",
     """Por eso el informe dice que la normalidad a 5 A es «dudosa, sin efecto en la decisión»: se reporta la t en las tres corrientes y Wilcoxon como respaldo.""")

preg(8, "Explicación detallada de la prueba de Wilcoxon", "Sección 3.3.2 y tabla de sensibilidad (sección 3.5)", "…se añade, como respaldo, la prueba de Wilcoxon.",
     """<b>Qué es.</b> La prueba de rangos con signo de Wilcoxon es la alternativa no paramétrica a la prueba t de una muestra. No supone que los datos sean normales; solo que su distribución es
simétrica alrededor de su centro. H<sub>0</sub>: la mediana de las diferencias d<sub>i</sub> = y<sub>i</sub> − τ<sub>0</sub> es cero. H<sub>A</sub>: no es cero.""",
     """<b>Procedimiento.</b>""",
     """<ol><li>Calcular las diferencias d<sub>i</sub> = y<sub>i</sub> − τ<sub>0</sub> (se descartan las que valgan cero).</li>
<li>Ordenar los valores absolutos |d<sub>i</sub>| de menor a mayor y darles rangos 1, 2, …, n.</li>
<li>Devolver a cada rango el signo de su diferencia.</li>
<li>Sumar los rangos positivos (W⁺) y los negativos (W⁻). Siempre W⁺ + W⁻ = n(n + 1)/2, que con n = 9 es 45.</li>
<li>El estadístico es el menor de los dos, W = mín(W⁺, W⁻).</li></ol>""",
     """<b>Cómo se obtiene el valor P.</b> Si H<sub>0</sub> es cierta, cada diferencia tiene la misma probabilidad de ser positiva que negativa, de modo que las 2<sup>n</sup> combinaciones de
signos son igual de probables. El valor P es la fracción de esas combinaciones que da un W tan extremo como el observado o más.""",
     f"""<b>Nuestro caso.</b> En las tres corrientes y con las dos formas, las nueve diferencias son positivas (a 5 A van de {f(min(R['I1']['valores']) - 107, 0)} a {f(max(R['I1']['valores']) - 107, 0)} fs).
Entonces W⁻ = 0, W⁺ = 45 y W = 0, el valor más extremo posible. Solo dos de las 2⁹ = 512 combinaciones son así de extremas (todas positivas o todas negativas): P = 2/512 = 0,0039.
Por eso la tabla muestra «W = 0» y «0,0039» en todas las filas: es el menor valor P que la prueba puede dar con n = 9, y es menor que 0,05.""",
     """<b>Ventaja y costo.</b> No depende de la normalidad y es poco sensible a valores apartados. A cambio, cuando los datos sí son normales es un poco menos potente que la t, y con muestras
pequeñas su valor P no puede bajar de cierto mínimo, como se ve aquí.""")

preg(9, "Explicación detallada de la prueba de Anderson-Darling", "Tabla de pruebas de normalidad (sección 3.3.2)", "Anderson-Darling A²",
     """<b>Qué prueba.</b> Lo mismo que Shapiro-Wilk, H<sub>0</sub>: los datos vienen de una normal, pero por otro camino. Compara la distribución acumulada de la muestra (qué fracción de los datos
queda por debajo de cada valor) con la acumulada de la normal que mejor se ajusta, y da más peso a las diferencias en las colas, que es donde suele fallar la normalidad.""",
     """<b>Procedimiento.</b> (1) Ordenar los datos y estandarizarlos, z<sub>(i)</sub> = (x<sub>(i)</sub> − x̄)/S. (2) Calcular la probabilidad normal acumulada F(z<sub>(i)</sub>) de cada uno.
(3) Calcular""",
     r"<p>$$A^{2} = -n - \frac{1}{n}\sum_{i=1}^{n} (2i-1)\left[\ln F\!\left(z_{(i)}\right) + \ln\!\left(1 - F\!\left(z_{(n+1-i)}\right)\right)\right]$$</p>",
     """(4) Como la media y la desviación se estimaron de la misma muestra, se corrige por tamaño: A*² = A²(1 + 0,75/n + 2,25/n²). (5) El valor P se obtiene de A*² con las fórmulas de
D'Agostino y Stephens (1986); al 5 % el valor crítico de A*² es cercano a 0,75.""",
     """<b>Lectura.</b> A² pequeño: la muestra sigue de cerca a la normal. A² grande: se aparta. Se rechaza la normalidad si P < 0,05.""",
     f"""<b>Nuestros resultados (ajuste sech²).</b> A 5 A, A² = {f(R['I1']['AD_A2'], 3)} (corregido {f(R['I1']['AD_A2_ajustado'], 3)}), P ≈ {f(R['I1']['AD_P'], 3)}. A 6 A, A² = {f(R['I2']['AD_A2'], 3)}
(corregido {f(R['I2']['AD_A2_ajustado'], 3)}), P ≈ {f(R['I2']['AD_P'], 3)}. A 7 A, A² = {f(R['I3']['AD_A2'], 3)} (corregido {f(R['I3']['AD_A2_ajustado'], 3)}), P ≈ {f(R['I3']['AD_P'], 3)}. Coincide con
Shapiro-Wilk: normalidad dudosa a 5 A y sin objeción a 6 y 7 A. Que dos pruebas construidas de forma distinta digan lo mismo le da más peso a la lectura.""",
     cambio="la atribución «D'Agostino y Stephens» del anexo B no tenía entrada en la bibliografía; se agregó la referencia (Goodness-of-Fit Techniques, 1986).")

preg(10, "¿Qué quiere mostrar la sección 3.5 (análisis de sensibilidad)?", "Sección 3.5", "La conclusión tampoco depende del estimador…",
     """Un análisis de sensibilidad responde a esta pregunta: <b>¿la conclusión cambiaría si hubiéramos tomado otras decisiones razonables al analizar?</b> Si la respuesta es no, la conclusión
es robusta y no es producto de una elección particular del método. La sección cambia dos cosas, una a la vez:""",
     f"""<ol><li><b>El estimador del ancho.</b> En lugar del ajuste de toda la traza, se usa el cálculo sencillo del libro de Excel: el ancho a media altura interpolado por 0,65. Las medias suben entre
3 % y 5 %, t<sub>0</sub> sigue siendo mayor que 100 y el intervalo sigue fuera de ±10 fs.</li>
<li><b>El supuesto de normalidad.</b> En lugar de la prueba t se usa Wilcoxon, que no lo necesita (pregunta 8). También rechaza H<sub>0</sub> en las tres corrientes, con las dos formas.</li></ol>""",
     """La tabla de esa sección lista los resultados de cada variante. El mensaje es uno solo: con cualquiera de las opciones, la decisión es «desviación» en los tres niveles.""",
     cambio="de la tabla salieron las filas de la hoja reinterpretada y dos columnas (n y S).")

preg(11, "¿Qué es ese «1» para cada una de las corrientes?", "Sección 3.6", "…la potencia de la prueba para una diferencia de 10 fs es 1,000 a 5 A, 1,000 a 6 A y 1,000 a 7 A",
     f"""Es la <b>potencia</b> de la prueba, una probabilidad entre 0 y 1: la probabilidad de que la prueba t rechace H<sub>0</sub> si la diferencia verdadera con la hoja fuera de 10 fs. «1,000»
quiere decir que, con tres decimales, es prácticamente segura. Hay un valor por corriente porque cada una tiene su propia S.""",
     f"""De dónde sale: la potencia depende de d = δ/S. Al planear se usó la σ conservadora del piloto, d = 10/7,13 = 1,40, y con n = 9 daba potencia 0,90. En la medición definitiva la dispersión
resultó unas cuatro veces menor (S de {tres('S')} fs), de modo que d = 10/S queda entre 5 y 6 y la potencia llega a su tope. Dicho de otra forma: el experimento quedó con mucha más
sensibilidad de la que se había pedido.""")

preg(12, "¿De dónde sale que con el ajuste gaussiano las diferencias detectables son de unos 2 fs?", "Sección 3.6",
     f"Con el ajuste gaussiano las diferencias detectables son {tres('delta_det', 1, RG)} fs.",
     """La frase no habla de las diferencias <i>observadas</i>, sino de la <b>diferencia mínima detectable</b>: la diferencia verdadera más pequeña que la prueba alcanzaría a detectar con potencia
0,90. No sale de una prueba sobre las mediciones; sale de la curva de potencia (figura de esa sección) y depende solo de n, de α y de la dispersión S.""",
     f"""Con n = 9 y α = 0,05, la potencia llega a 0,90 cuando δ/S ≈ {f(d_estrella, 2)}. Entonces δ detectable ≈ {f(d_estrella, 2)} × S:""",
     f"""<table><tr><th>Ajuste</th><th>S a 5 / 6 / 7 A (fs)</th><th>δ detectable a 5 / 6 / 7 A (fs)</th></tr>
<tr><td class="l">sech²</td><td>{f(R['I1']['S'], 2)} / {f(R['I2']['S'], 2)} / {f(R['I3']['S'], 2)}</td><td>{f(R['I1']['delta_det'], 1)} / {f(R['I2']['delta_det'], 1)} / {f(R['I3']['delta_det'], 1)}</td></tr>
<tr><td class="l">Gaussiano</td><td>{f(RG['I1']['S'], 2)} / {f(RG['I2']['S'], 2)} / {f(RG['I3']['S'], 2)}</td><td>{f(RG['I1']['delta_det'], 1)} / {f(RG['I2']['delta_det'], 1)} / {f(RG['I3']['delta_det'], 1)}</td></tr></table>""",
     f"""La lectura correcta es: el experimento habría detectado diferencias de apenas 2 a 3 fs, y las diferencias observadas son de {f(R['I2']['dif'], 0)} a {f(R['I1']['dif'], 0)} fs con sech² y de
{f(RG['I2']['dif'], 0)} a {f(RG['I1']['dif'], 0)} fs con gaussiana. Están muy por encima del umbral de detección, no «del orden de 2 fs».""")

preg(13, "¿Por qué una ANOVA por corriente si el diseño no es de un factor? ¿Es válido sin haber aleatorizado?", "Sección 3.7",
     f"Como diagnóstico descriptivo, la ANOVA de un factor confirma lo evidente… (F<sub>0</sub> = {f(AN['F'], 1)} con 2 y 24 g.l.)",
     """Tu objeción es correcta, y por eso el informe la presenta como <b>diagnóstico descriptivo</b> y no como parte de la decisión. Conviene separar lo que sí vale de lo que no.""",
     f"""<ul><li><b>Lo que no vale como inferencia.</b> Las corrientes no se asignaron al azar a las corridas: cada una se midió completa en un día distinto. El «efecto de la corriente» de esa
tabla está confundido con el efecto del día, y la F no puede separarlos. Además, la pregunta que contesta (¿difieren las medias entre corrientes?) no es la del trabajo, y la respuesta es
obvia: los valores de fábrica ya son distintos (107, 76 y 54 fs).</li>
<li><b>Lo que sí aporta.</b> La descomposición de la variabilidad es aritmética y no depende de la aleatorización. El cuadrado medio del error ({f(AN['SSW'] / 24, 2)} fs²) es la varianza combinada
dentro de las sesiones, es decir, una S común de {f(G['S_residual'], 2)} fs. Y las pruebas de Levene (P = {f(LEV, 3)}) y de Bartlett (P = {f(BAR, 3)}) muestran que la dispersión es la misma en las
tres corrientes: la técnica es igual de repetible en los tres niveles.</li></ul>""",
     """En resumen: es válida como descripción de los datos, no como prueba del efecto de la corriente. Ninguna conclusión del informe se apoya en ella. La dejé porque tu comentario era una
pregunta; si prefieres quitar la tabla y dejar solo la homogeneidad de varianzas, es un cambio pequeño.""")

preg(14, "¿De dónde sale «entre 5,6 y 7,2 veces»? ¿Sirve como parámetro para saber si el día es un factor significativo?", "Sección 4.2",
     "…haría falta un efecto de sesión de 81 a 106 fs, entre 5,6 y 7,2 veces el cambio observado entre el piloto y la sesión definitiva…",
     f"""<b>De dónde salía.</b> El piloto del 24 de octubre dio 198,4 fs a 5 A y la medición definitiva del 27 dio {f(R['I1']['media'], 1)} fs: un cambio de 14,7 fs entre dos días, el único dato que
había sobre cuánto cambia el ancho de un día a otro. Las diferencias frente a la hoja de fábrica van de {f(R['I2']['dif'], 1)} a {f(R['I1']['dif'], 1)} fs. Las divisiones {f(R['I2']['dif'], 1)}/14,7 y
{f(R['I1']['dif'], 1)}/14,7 dan 5,6 y 7,2. La frase decía: para que el día explicara la discrepancia con la fábrica, su efecto tendría que ser unas 6 o 7 veces mayor que el mayor cambio entre
días que se ha visto.""",
     """<b>¿Sirve para decidir si el día es significativo?</b> No. Es una razón de plausibilidad, no una prueba. Para probar si el día es un factor significativo cada corriente tendría que
medirse en varios días (el día como bloque, que era el plan del protocolo); con eso la ANOVA da una F para los días. Con una sola sesión por corriente el efecto del día no se puede estimar.""",
     cambio=f"como pediste quitar la comparación con el piloto (sección 3.8), esta frase ya no tenía de dónde sostenerse. Ahora el argumento se apoya en datos del propio experimento: el efecto de "
            f"sesión tendría que ser más de 40 veces la desviación estándar observada dentro de una sesión ({f(R['I2']['dif'], 0)} a {f(R['I1']['dif'], 0)} fs frente a unos 2 fs).")

preg(15, "No entiendo la parte de la reproducibilidad entre días como componente dominante", "Sección 4.4",
     "Y la diferencia de 15 fs entre sesiones a 5 A indica que la reproducibilidad entre días es el componente dominante de la incertidumbre del método, no el ruido de lectura.",
     """La frase distinguía dos fuentes de variación de la medida:""",
     """<ul><li><b>Repetibilidad:</b> cuánto cambian las réplicas tomadas el mismo día, una tras otra, sin tocar el montaje. Aquí, unos 2 fs.</li>
<li><b>Reproducibilidad:</b> cuánto cambia el resultado cuando se repite otro día, con el láser encendido de nuevo, otra temperatura y la alineación quizá retocada. El único dato era la
diferencia entre el piloto y la sesión definitiva a 5 A: 15 fs.</li></ul>""",
     """Como 15 fs es mucho mayor que 2 fs, la conclusión era que la incertidumbre real del método la domina lo que cambia de un día a otro y no el ruido de cada lectura. La consecuencia
práctica: tomar más réplicas el mismo día casi no mejora nada; lo que mejora la medida es repetirla en varios días.""",
     cambio="la frase dependía de la comparación con el piloto, que pediste quitar, así que salió. La idea que sí queda (sección 4.2, limitaciones y conclusión 4) es que la reproducibilidad entre "
            "sesiones no se pudo estimar, porque cada corriente se midió en un solo día.")

preg(16, "No entendí bien la limitación del barrido a 5 A", "Sección 4.5",
     "El barrido a 5 A cubrió 1,8 anchos de autocorrelación a la derecha del pico, por debajo del mínimo de 2 fijado en el protocolo…",
     f"""Para medir el ancho de una traza hay que conocer su línea de base (el fondo): el nivel al que cae la señal lejos del pico. Por eso el protocolo pedía que el barrido cubriera al menos
<b>2 anchos de la traza a cada lado del pico</b>, para que las alas llegaran al fondo.""",
     f"""A 5 A el pulso es el más largo, así que su traza es la más ancha: unos {f(R['I1']['media'] / 0.6482, 0)} fs a media altura, que son cerca de {f(ac5_um, 0)} µm de recorrido del micrómetro. El barrido iba de
0 a 210 µm y el pico cayó cerca de 118 µm. A la izquierda quedaron 118 µm (más de 2 anchos), pero a la derecha solo 92 µm, unos 1,8 anchos: un poco menos de lo exigido.""",
     """La consecuencia posible es que el ala derecha no haya llegado del todo al fondo, con lo que el fondo se estimaría algo alto y el ancho algo bajo. El efecto es pequeño por dos razones: el
ajuste deja el fondo como parámetro libre y usa toda la traza, y las nueve trazas de 5 A ajustan con R² ≥ 0,998. Frente a una diferencia de 106 fs no cambia la decisión; se declara por
transparencia, porque el protocolo no se cumplió al pie de la letra en ese punto.""",
     cambio="quité de la sección 3.1 el párrafo que describía esto (tu comentario «no es necesario ponerla»); la limitación de la sección 4.5 quedó como estaba, porque se entiende sola.")

preg(17, "¿El TOD se definió la primera vez que apareció?", "Sección 5.3", "Se usa el GDD medio de los dos brazos y el TOD del cubo…",
     """No. Aparecía por primera vez en la ecuación y en la tabla de materiales de la sección 5.3 sin definición, y tampoco estaba en el glosario. TOD es la <b>dispersión de tercer orden</b>
(<i>third-order dispersion</i>, en fs³): el término cúbico de la fase espectral, el siguiente después del GDD. El GDD ensancha el pulso de forma simétrica; el TOD lo deforma de manera
asimétrica y le añade pequeños pulsos satélite. Pesa en pulsos mucho más cortos que los nuestros; aquí su efecto es de pocos femtosegundos.""",
     cambio="al simplificar el capítulo 5 (tus comentarios sobre esas secciones), el TOD salió del cuerpo del informe: ya no está en la ecuación ni en la tabla. Solo queda una frase en el anexo B que "
            "dice, con su nombre completo, que el cálculo lo incluye.")

preg(18, "¿Qué es la repetibilidad, cómo se midió y qué indica?", "Conclusión 4",
     "La repetibilidad de la técnica dentro de una sesión es de 1 a 2 fs (CV ≈ 1 %)…",
     """<b>Qué es.</b> La repetibilidad es qué tan parecidos salen los resultados cuando se mide varias veces lo mismo en las mismas condiciones: mismo instrumento, mismo procedimiento, misma
persona, mismo lugar y en un intervalo corto de tiempo. Es la parte aleatoria del error de medición.""",
     f"""<b>Cómo se midió.</b> Con las nueve réplicas de cada corriente. Cada réplica es una traza completa y nueva: se fija otra vez la corriente, se devuelve el micrómetro al inicio y se recorren
de nuevo las 22 posiciones. La desviación estándar S de los nueve anchos es la medida de la repetibilidad: {tres('S')} fs a 5, 6 y 7 A, o como coeficiente de variación, {tres('CV')} %.""",
     f"""<b>Qué indica.</b> <ul><li>Que la técnica es precisa: dos trazas seguidas difieren en unos 2 fs sobre anchos de 150 a 213 fs.</li>
<li>Fija la precisión de la media: EE = S/√9 ≈ 0,6 fs, y de ahí el intervalo de confianza de ± 1,4 fs.</li>
<li>Explica por qué el experimento detectaría diferencias de apenas 2 fs (pregunta 12).</li></ul>""",
     """<b>Qué no indica.</b> No dice nada de la exactitud. Una medida puede repetirse muy bien y estar desplazada: aquí la técnica repite al 1 %, pero el resultado está entre 81 y 106 fs por
encima de la hoja de fábrica. Tampoco incluye lo que cambia de un día a otro (la reproducibilidad), porque las nueve réplicas de cada corriente son del mismo día.""",
     cambio="la conclusión 4 ya no menciona los 15 fs del piloto; dice que la reproducibilidad entre sesiones no se pudo estimar.")

html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Respuestas a los comentarios del informe final</title>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/katex.min.css">
<script src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/katex.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/contrib/auto-render.min.js"></script>
<style>{CSS}</style></head><body>{''.join(H)}
<script>document.addEventListener("DOMContentLoaded",function(){{renderMathInElement(document.body,{{delimiters:[{{left:"$$",right:"$$",display:true}}],throwOnError:false}});}});</script>
</body></html>"""
open(sys.argv[2], "w", encoding="utf-8").write(html)
print("html:", sys.argv[2], "preguntas:", sum(1 for h in H if h.startswith("<h2>")))
