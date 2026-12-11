"""Utilidades de formato y los textos literales de los 27 comentarios (extraídos de versiones/informe-taller-v1-con-comentarios.docx)."""
import html
import re


def n(x, d=2):
    """Número con coma decimal, signo menos tipográfico y espacio fino para miles (solo desde 5 cifras enteras)."""
    x = float(x)
    s = f"{abs(x):.{d}f}"
    ent, _, dec = s.partition(".")
    if len(ent) >= 5:
        ent = ent[::-1]
        ent = " ".join(ent[i:i + 3] for i in range(0, len(ent), 3))[::-1]
    out = ent + ("," + dec if dec else "")
    return ("−" if x < 0 and float(s) != 0 else "") + out


def m(x, d=2):
    """Número para dentro de fórmulas KaTeX (coma decimal sin espacio)."""
    x = float(x)
    s = f"{abs(x):.{d}f}".replace(".", "{,}")
    ent = s.split("{,}")[0]
    if len(ent) >= 5:
        e2 = ent[::-1]
        e2 = "\\,".join(e2[i:i + 3][::-1] for i in range(0, len(e2), 3))
        e2 = "\\,".join(reversed(e2.split("\\,")))
        s = s.replace(ent, e2, 1)
    return ("-" if x < 0 and float(f"{abs(x):.{d}f}") != 0 else "") + s


def pv(p):
    return "&lt; 0,001" if p < 0.001 else n(p, 3)


def pvm(p):
    return "<0{,}001" if p < 0.001 else m(p, 3)


def esc(t):
    return html.escape(t, quote=False)


COMENTARIOS = {
    1: ("Introducción", "Decir que significa el acrónimo de cada uno, excepto para el P-value.",
        "Las hipótesis se escriben como H0 y HA, las tablas ANOVA usan las columnas SV, SS, DF, MS, F0 y P-Value, y todos los resultados se reportan tal como salen del análisis."),
    9: ("2.2", "Pedir explicación mas detallada, no escrita, sino solo para entender, la opción descartada de superficie respuesta porque no se tiene en cuenta, pedir explicar lo que hay entre paréntesis, (puntos axuales y B de dos niveles).",
        "Se descartaron de entrada el factorial completo 2⁶ (64 corridas), la superficie de respuesta (puntos axiales y B de dos niveles), los factoriales 3^k y los diseños de mezclas y de parcelas divididas, porque no cumplen los requisitos o no responden al objetivo."),
    10: ("2.2", "Para el caso de parcelas divididas , pedir la explicación, solo para entender, de porque se descarta, o porque no se cumple con el requisito.",
         "(la misma frase del comentario anterior)"),
    12: ("2.2 (Tabla 1)", "Se requiere pedir, a modo de entendimiento, no escrito, una explicación detallada de como se llegarían a tales criterios de selección. Un pdf escrito pidiendo tal explicación detallada para entender el porque cada criterio esta ahí y tiene el peso que tiene.",
         "Cada candidato se calificó de 1 a 5 en nueve criterios ponderados (Tabla 1), y el total es el promedio ponderado; los puntajes salen de las rúbricas del documento de selección y los pesos son juicio del equipo."),
    14: ("2.2", "Toda esta parte sobra, no es necesario explicar lo que se hizo por detrás para hacer entender porque gano D1 y no D2, es mejor que el lector entienda porque los criterios tienen el peso que tienen. Y eso se entenderá con el anterior comentario. Sin necesidad de escribir nada, que este abierto a preguntas de los mismos lectores.",
        "Para saber cuánto depende la elección de los pesos se probaron siete escenarios de pesos (D1 queda primero en todos) y se generaron 20 000 vectores de pesos al azar (Dirichlet, semilla 20261126) […]"),
    16: ("2.3 (vieja)", "Toda esta sección desaparece. La 2.3 , ya que es explicación muy compleja que no es necesario dar, solo con entender que la opción D1 gano, y entender el porque cada criterio tiene el peso que tiene, es suficiente, no hay que discutir más.",
        "2.3 Comparación entre D1 y D2 (con su Tabla 3)."),
    19: ("2.3 (antes 2.4)", "No escribir, pero que son parámetros ortogonales?.  Acaso tiene que ver con la columna de cada factor, multiplicada y sumada igual a 0, como el producto punto en Algebra lineal?.",
         "El diseño estima 22 parámetros ortogonales (la media, los 6 efectos principales y las 15 interacciones dobles) y deja 10 grados de libertad para el error con las interacciones de tres o más factores, que se suponen despreciables."),
    23: ("3.1", "No escrito, me gustaría entender un poco mejor esto de “la zona en que el caso admite linealidad”.",
         "(b) la separación entre niveles es igual a la diferencia máxima permitida, la mayor señal posible sin salir de la zona en que el caso admite linealidad;"),
    25: ("3.2", "No escrito, Esto es una declaración propia o se puede argumentar?",
         "Se declara el supuesto σz² = 1, que equivale a lotes de almidón bajo y alto igual de frecuentes (el caso no lo dice)."),
    27: ("3.2 (Tabla 4, antes Tabla 5)", "No escrito, Explicar con detalle la construcción de las hipótesis, con ejemplo.",
         "Para cada término se contrasta H0: efecto = 0 frente a HA: efecto ≠ 0 (Tabla 5). Las hipótesis clave son las de las interacciones control × ruido δA, …, δE (AT, BT, CT, DT y ET)."),
    29: ("3.3", "Mejor decir que fue realizada la aleatorización con un programa de Python, eso de la semilla no se entiende bien.",
         "Las 32 corridas se ejecutaron en orden aleatorio fijo, con semilla 20261125, en una sola sesión."),
    33: ("3.6", "No escrito, Explicar lo de los puntos centrales para revisar curvatura, la teoría detrás, para entender de que se trata.",
         "[…] y 4 de contingencia (por ejemplo, puntos centrales para revisar curvatura o ampliar el diseño si hubiera alias que resolver)."),
    40: ("4.2", "No escrito, De nuevo explicar con detalle la expresión: “Efectos absolutos contra los cuantiles de una distribución seminormal”.SI ESCRITO, agregar que se trata del grafico de Daniels.",
         "La Figura 1 muestra los efectos absolutos contra los cuantiles de una distribución seminormal: los efectos que se salen de la nube de puntos pequeños son los activos."),
    48: ("4.4", "No escrito, Adjuntar la explicación sobre el R2 de predicción, que es y como se consigue con respecto al R2 y el R2 ajustado, además que es el PRESS y que es eso de la prueba conjunta de los términos eliminados llevados al error, esa prueba se hace normalmente?",
         "M1 tiene S = 9,06 g/dm³, R² = 97,17 %, R² ajustado = 96,62 %, R² de predicción = 95,71 % y PRESS = 3231,94. La prueba conjunta de los 16 términos eliminados da F0 = 0,90 (P = 0,586; SS = 1261,88): no se rechaza que todos valgan cero, es decir, eliminarlos no empeora el ajuste."),
    50: ("4.4", "No escrito, de donde se saco el coeficiente de regresión medio independiente?.",
         "y = 418,73 + 13,89 A − 3,61 D − 11,72 E − 43,84 T + 4,56 AD (codificado) y ŷ = 666,1400 − 63,6959 A − 2,5480 D − 0,2345 E − 43,8433 T + 0,9128 A·D (unidades reales)."),
    57: ("4.6", "No escrito, Explicame como entra el tema de la potencia en este diseño?",
         "Potencia. Con un error estándar de los coeficientes de 1,65 g/dm³, el experimento detectaba con potencia del 80 % (α = 0,05) un coeficiente de 5,13 g/dm³ o mayor, cerca del 12 % de |γ| = 43,84 (11,7 %)."),
    62: ("4.8", "No escrito, Pedir explicación sobre que importancia tiene este apartado.",
         "4.8 Modelos de media y de varianza."),
    63: ("4.8", "Primero aprender sobre el diseño robusto y luego volver a este apartado para ver si todo va o si hay cosas que desaparecen.",
         "La Tabla 16 y la Tabla 17 están al estilo de las tablas de Taguchi, pero predichas por el modelo: para las ocho combinaciones de A, D y E […] traen la densidad predicha con T bajo y con T alto, la media, la brecha entre ambas y la desviación total."),
    67: ("4.9 (eliminada; antes 4.9 «Optimización y factibilidad»)", "Esta parte de la optimización no es algo que sea necesario, pero me gustaría saber ya que no se tienen interaciones con el ruido significativas para poder modificar la varianza y modificar la media, entonces eso significa que el diseño no represento buenos resultados?, o cuales serian los siguientes pasos. Esta parte de optimización ya es demasiado para lo que se busca con este taller, asi que elimínalo, pero indica en el PDF el porque se incluyo y cual era su importancia y su finalidad",
         "(iii) R2 minimiza la pérdida cuadrática bajo mezcla (1953,86 frente a 3699,27 de las condiciones actuales, M2), pero baja la fracción dentro de tolerancia a 11,9 %, porque centra el promedio entre dos poblaciones separadas. Los dos criterios no coinciden."),
    75: ("4.9 (antes 4.10)", "No escrito, este supuesto es algo escrito en el taller o es un supuesto propio?",
         "Histórico. Con el supuesto 50/50, M1 predice en las condiciones actuales una media de 418,73 y una desviación de 44,77; el caso reporta 470,13 y 68,82. No coinciden."),
    78: ("5.1", "No solo aquí sino en todas las partes que implican pruebas matemáticas y cálculos, indicar con que se hizo los cálculos, en este caso la idea es que se haya todo hecho en Python, indicar que se hizo ahí y con que librerías.",
         "H0: los residuos son normales frente a HA: no lo son. […] La prueba de Shapiro-Wilk da W = 0,983 (P = 0,880) y la de Anderson-Darling A² = 0,251 (P = 0,720)."),
    81: ("5.2", "No escrito, mostrar en el PDF la explicación detallada de como efectuar TODAS las pruebas analíticas para las verificaciones de supuestos.",
         "La prueba de Breusch-Pagan da LM = 4,14 con 5 gl (P = 0,529). No se rechaza H0: todos los P son mayores que 0,05."),
    86: ("5.3", "Agregar grafica de independencia para ver que en efecto la aleatorización fue un éxito.",
         "La Figura 8 (derecha) grafica los residuos contra el orden. […] No se rechaza H0 al 5 %, aunque la prueba de rachas queda cerca del límite."),
    89: ("5.5", "No escrito, este tema hace parte de diseños robustos?, si si, entonces dejalo y agrega la explicacion detallada de que se trata estos efectos de dispersión, y si no hace parte del tema de diseños robustos, entonces mejor eliminemos la sección 5.5.",
         "Como complemento se buscaron efectos de dispersión con el estadístico de Box y Meyer (Montgomery, 2004, cap. 6, ej. 6-4): para cada término se calcula F* = ln(s²₊/s²₋) […]"),
    92: ("6 (conclusión 4)", "Si esta sección 7 no esta escrito en este informe, entonces no mencionar elementos de informes externos. Haz un escaneo de frases que intenten llamar secciones de informes externos a este. Excepto si son citas de los libros o información externa de la web.",
         "Corresponde al escenario (b) previsto en la sección 7 del plan experimental: no hay problema de diseño robusto con estos factores."),
    95: ("7.1 (recomendación 1)", "Tal recomendación sale del estudio de diferentes recetas, pero son recetas que no se han hecho comprobación en el simulador, por lo que necesito saber que tan relevante es esta recomendación dado que pretendo eliminar la sección de optimización ya que es demasiado para los propósitos del taller. Pero si me gustaría que pensáramos como podemos usar las 6 pruebas extra que nos quedan a modo de comprobaciones de algunos niveles, que nos sirvan dentro del protocolo de experimentación.  Así que por ahora esta recomendación esta ligada a la sección 4.9, si se queda 4.9 se queda recomendación 1, si se va 4.9, se va recomendación 1.",
         "Actuar sobre la fuente. Especificar o segregar la harina por contenido de almidón (usar lotes de 55–65 %) y operar con R1: A = 1,8 %, B = 60 rpm, C = 80 %, D = 85 °C, E = 250 l/min."),
    99: ("7.3", "No escrito, dame una explicacion detallada de porque cada recomendación de estudio futuro, es decir, su argumentación basada en DOE.",
         "Estudios futuros. Medir el almidón de cada lote como variable continua y ensayar un ajuste por lote (compensación anticipada). Explorar fuera de la región (A hasta 5 %) solo con nuevos experimentos […]  B y C. Pueden fijarse por criterio económico u operativo […] «clase IV» de Gutiérrez Pulido y De la Vara (2008, p. 301)."),
}

# Resumen: (n.º, sección, qué pedía, tipo, qué se hizo)
TABLA_RESUMEN = [
    (1, "Introducción", "Explicar las siglas SV, SS, DF, MS y F0 (no P-Value).", "Cambio", "Se explican las siglas en la Introducción."),
    (9, "2.2", "Entender por qué se descarta la superficie de respuesta y qué significa «(puntos axiales y B de dos niveles)».", "Explicación", "Respuesta en la sección 3."),
    (10, "2.2", "Entender por qué se descartan las parcelas divididas.", "Explicación", "Respuesta en la sección 3."),
    (12, "2.2", "Entender cómo se llega a los criterios de selección y a sus pesos.", "Explicación", "Respuesta detallada en la sección 3."),
    (14, "2.2", "Quitar el análisis de sensibilidad de los pesos.", "Cambio", "Se eliminó el párrafo. El análisis existe y se resume en la respuesta a C12."),
    (16, "2.3 (vieja)", "Eliminar la sección «Comparación entre D1 y D2».", "Cambio", "Se eliminó la sección con su Tabla 3."),
    (19, "2.3 (antes 2.4)", "Entender qué son parámetros ortogonales (¿producto punto?).", "Explicación", "Respuesta en la sección 3."),
    (23, "3.1", "Entender «la zona en que el caso admite linealidad».", "Explicación", "Respuesta en la sección 3."),
    (25, "3.2", "¿El supuesto σz² = 1 es del taller o propio?", "Explicación", "Respuesta en la sección 3 (con C75)."),
    (27, "3.2", "Entender cómo se construyen las hipótesis, con ejemplo.", "Explicación", "Respuesta en la sección 3."),
    (29, "3.3", "Decir que la aleatorización se hizo con Python; la semilla no se entiende.", "Cambio", "Se describe la aleatorización con un programa de Python (numpy), sin la semilla en el texto."),
    (33, "3.6", "Entender los puntos centrales y la curvatura.", "Explicación", "Respuesta en la sección 3."),
    (40, "4.2", "Explicar «efectos absolutos contra cuantiles seminormales»; decir que es el gráfico de Daniel.", "Ambos", "Se dice en el informe que la Figura 1 es el gráfico de Daniel (seminormal); la explicación está en la sección 3."),
    (48, "4.4", "Entender R² de predicción, PRESS y la prueba conjunta de los términos eliminados.", "Explicación", "Respuesta en la sección 3."),
    (50, "4.4", "Entender de dónde sale el término independiente.", "Explicación", "Respuesta en la sección 3."),
    (57, "4.6", "Entender cómo entra la potencia.", "Explicación", "Respuesta en la sección 3."),
    (62, "4.8", "Entender qué importancia tiene el apartado de modelos de media y de varianza.", "Explicación", "Respuesta en la sección 3 (con C63)."),
    (63, "4.8", "Aprender diseño robusto y luego decidir qué conservar de 4.8.", "Explicación", "Sin cambio en el informe (se queda 4.8). Repaso de diseño robusto y recomendación en la sección 3."),
    (67, "4.9 (vieja)", "Eliminar la optimización; explicar por qué se incluyó, si el diseño dio malos resultados y qué sigue.", "Ambos", "Se eliminó la sección 4.9 (Tablas 18–22, Figura 6) y se ajustaron Resumen, conclusión 6 y 7.2. Explicación en la sección 3."),
    (75, "4.9 (antes 4.10)", "¿El supuesto 50/50 es del taller o propio?", "Explicación", "Respondido junto con C25."),
    (78, "5.1", "Indicar con qué se hicieron los cálculos (Python y librerías).", "Cambio", "Se indica en los capítulos 4 y 5 y en el Anexo C, con la función de cada prueba y una tabla «cálculo — herramienta» (Tabla 21). Se quitó el pendiente de Minitab."),
    (81, "5.2", "Ver cómo se hace cada prueba analítica de los supuestos.", "Explicación", "Respuesta en la sección 3."),
    (86, "5.3", "Agregar una gráfica de independencia.", "Ambos", "Se añadió la Figura 9 en 5.3 (residuos en el orden de corrida y cada residuo contra el anterior). Cómo se lee, en la sección 3."),
    (89, "5.5", "¿Los efectos de dispersión son parte del diseño robusto? Si no, eliminar 5.5.", "Explicación", "Sí lo son: se conserva 5.5 sin cambio. Explicación en la sección 3."),
    (92, "6 (conclusión 4)", "Quitar menciones a documentos externos (barrido de todo el informe).", "Cambio", "Se quitaron las remisiones al plan experimental y al documento de selección y se hizo el barrido."),
    (95, "7.1", "¿Qué tan relevante es la recomendación 1? ¿Cómo usar las 6 corridas que quedan?", "Ambos", "Se eliminó la recomendación 1 (ligada a 4.9) y 7.2 queda pendiente de definir. Opiniones y dos planes en la sección 3."),
    (99, "7.3", "Argumentar cada recomendación de estudio futuro desde el DOE.", "Explicación", "Respuesta en la sección 3."),
]
