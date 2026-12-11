"""Contenido del informe, parte 2: capítulo 4 (evaluación crítica)."""
from ooxml import mr, msub, msup, mfrac, mpar, mrad, msum, mabs, mbar
from docbase import T, F
from contenido_1 import c, F22, PIE_ART


def cap4(d, J, figs):
    R = J["recalculo"]
    ex, rp = R["exactitud"], R["repetibilidad"]
    m4, e6, m5, e7 = ex["modelo_tabla"], ex["modelo_ec6"], rp["modelo_tabla"], rp["modelo_ec7"]
    pn = R["porcentajes_niveles"]
    d.h(1, "4. EVALUACIÓN CRÍTICA")
    d.p("Este capítulo evalúa el artículo según los criterios del curso: diseño utilizado, variable respuesta, factores, niveles, plan experimental, ejecución del plan, análisis de "
        "datos, validación de supuestos y conclusiones. Cada apartado indica lo que hizo el artículo, la valoración y el sustento teórico. Donde se usan cifras recalculadas, "
        "su procedencia es la descrita en el anexo A.")

    # ------------------------------------------------------------------ 4.1
    d.h(2, "4.1 DISEÑO UTILIZADO")
    d.p(f"**Lo que hizo el artículo.** Un {F22} con 16 corridas, sin réplica, que los autores justifican como un compromiso entre el número de corridas y la resolución necesaria para "
        "estimar los efectos principales y las interacciones de dos factores (p. 6). No dan generadores, relación definidora, matriz de diseño ni orden de corrida.")
    d.p(f"**Valoración.** Como tamizado de seis factores en 16 corridas, el {F22} es una elección razonable y económica: es la fracción de resolución IV más pequeña para seis factores "
        "(Montgomery, cap. 8, §8-6, regla de al menos 2//k// corridas; Gutiérrez Pulido y De la Vara, cap. 8, pp. 273–276). Pero la justificación que se da es incorrecta. En resolución IV los "
        "efectos principales quedan libres de las interacciones dobles, pero las dobles se confunden entre sí (Montgomery, §8-2, «Resolución del diseño»; Gutiérrez Pulido y De la Vara, "
        "p. 265). Un diseño de resolución IV no sirve para «estimar las interacciones de dos factores»: las 15 interacciones dobles de seis factores se reparten en solo 7 cadenas de alias.")
    d.p("**Estructura de alias deducida.** Como el artículo no escribe los generadores, se dedujeron de las cadenas de alias que sí publica en las Tablas 4 y 5. Solo son compatibles con la "
        "relación definidora **Id = SPWD = SMDI = PWMI**, es decir, con los generadores //D// = //SPW// e //I// = //SMD// (salvo el signo). Con los rótulos //S// = //A//, //P// = //B//, "
        "//W// = //C//, //M// = //D//, //D// = //E//, //I// = //F// es el diseño //E// = //ABC//, //F// = //BCD// citado en el capítulo 3. La verificación con el script del anexo B confirma que "
        f"esas tres palabras tienen cuatro letras (resolución IV) y producen exactamente siete cadenas de interacciones dobles, que se presentan en la {T('t6')}.")
    d.tabla("t6", "Estructura de alias deducida de las interacciones dobles",
            ["Cadena de alias", "Interacciones dobles que la forman", "Dónde aparece en el artículo"],
            [["1", "SP = WD", "Tabla 5"], ["2", "SW = PD", "Tabla 4"], ["3", "SM = DI", "Tablas 4 y 5"], ["4", "SI = MD", "En ninguna tabla (MD aparece, mal ubicada, en la fila «SC=PW=MD» de la Tabla 5)"],
             ["5", "PM = WI", "Tabla 5"], ["6", "PI = WM", "Tabla 4"], ["7", "SD = PW = MI", "Tabla 5, escrita «SC=PW=MD» (errata)"]],
            [1400, 3000, 4438], ["center", "left", "left"],
            fuente="elaboración propia, deducida de las cadenas de las Tablas 4 y 5 de Şirinterlikçi et al. (2009) y verificada con el script del anexo B. Relación definidora: Id = SPWD = SMDI = PWMI.")
    d.p("**Errata.** La fila «SC = PW = MD» de la Tabla 5 no puede existir: no hay un factor C, y MD pertenece a la cadena SI = MD. La cadena correcta es SD = PW = MI. Las otras seis cadenas son "
        "correctas.")
    d.p("**Un enfoque equivocado.** La observación más importante sobre el diseño no es de álgebra de alias sino de planteamiento. La repetibilidad es una medida de variabilidad, y los propios "
        "autores listan factores perturbadores (fricción, sesgo del operador, estabilidad del comparador y período de calentamiento, Tabla 3) y la temperatura (Tabla 2), a los que solo «vigilan». "
        "Además, dos de los seis factores «de control», la carga //P// y la ubicación //W//, en la práctica los impone la aplicación: quien usa el robot no escoge qué peso carga ni en qué "
        "parte del volumen de trabajo debe operar. Lo que sí escoge al programar es la velocidad //S//, el tipo de movimiento //M//, la desaceleración //D// y los puntos intermedios //I//. La "
        "pregunta útil no es «qué factores afectan la repetibilidad», sino «con qué programación (//S//, //M//, //D//, //I//) el robot es insensible a la carga, a la ubicación y al estado térmico». "
        "Esa es la pregunta del diseño robusto (Montgomery, §11-7.1), y responderla exige estimar las interacciones control × ruido, que este diseño confunde: por ejemplo, SP = WD mezcla una "
        "interacción control × ruido (//S//×//P//) con otra control × ruido (//W//×//D//), con la clasificación del capítulo 6, y no hay forma de separarlas con estas 16 corridas.")
    d.p("Hay una salvedad, y es justa. El diseño robusto requiere poder fijar el ruido durante el experimento. La carga y la ubicación se pudieron fijar, y de hecho se fijaron; el estado térmico "
        "(robot frío o caliente) y el operador también podrían fijarse; la fricción no. Y un fraccionado de tamizado es legítimo como primera etapa: la falla no es haberlo corrido, sino quedarse ahí "
        "y concluir con él, sin segunda etapa ni confirmación (sección 4.5).")

    # ------------------------------------------------------------------ 4.2
    d.h(2, "4.2 VARIABLE RESPUESTA")
    d.p("**Lo que hizo el artículo.** Dos respuestas, la exactitud //A//_{P} (ecuación 1) y la repetibilidad //R//_{P} = l̄ + 3//S//_{l} (ecuaciones 2 a 5), calculadas con las 35 lecturas de cada "
        "corrida, en un solo eje (pp. 5, 6 y 8).")
    d.p("**Valoración.** Se señalan cinco problemas.")
    d.numbered([
        "//Un índice que mezcla localización y dispersión.// //R//_{P} = l̄ + 3//S//_{l} combina en un solo número el desplazamiento y la dispersión: //l//_{i} = |//x//_{ai} − //x//_{c}| depende a la "
        "vez del sesgo (qué tan lejos queda la media del punto ordenado) y de la dispersión (cuánto varían las lecturas). Con un //R//_{P} grande no se puede saber si un factor desplaza al robot o lo vuelve "
        "más disperso. Con las 35 lecturas de cada corrida se podían analizar por separado la media (el sesgo, x̄ − //x//_{c}) y la dispersión (ln //s// o ln //s//^{2}), que es justo el análisis de "
        "localización y dispersión del diseño robusto (Montgomery, cap. 6, ejemplos 6-4 y 6-5; §11-7.2). Las 35 repeticiones no son réplicas, y eso el artículo lo trata bien: no las usa como réplicas "
        "del diseño (p. 7); pero así se desperdicia la información que traen.",
        "//La exactitud se reduce a un valor absoluto.// La ecuación 1 equivale a |x̄ − //x//_{c}|: pierde el signo del sesgo, que es lo que indicaría en qué dirección se desvía el robot.",
        "//La ecuación 4 está mal escrita.// En el artículo la sumatoria aparece fuera de la raíz y sin elevar al cuadrado las desviaciones. La forma correcta de la desviación estándar de //l//_{i} es:",
    ])
    d.eq(msub(mr("S"), mr("l")) + mr("=") + mrad(mfrac(msum(mr("i=1"), mr("n"), msup(mpar(msub(mr("l"), mr("i")) + mr("−") + mbar(mr("l"))), mr("2"))), mr("n−1"))), 11)
    d.numbered(start=4, items=[
        "//Un solo eje, sin unidades y sin base del logaritmo.// Solo se midió una dirección (p. 8), las tablas y las ecuaciones no dan unidades y no se dice si el logaritmo es natural o decimal (p. 8).",
        "//Sistema de medición sin estudiar.// Las lecturas son visuales sobre un comparador con graduaciones de 0,0127 mm que «puede medir con exactitud 0,0254 mm» (Tabla 2, p. 5), sin un estudio del "
        "sistema de medición, cuando los coeficientes del modelo de repetibilidad son del orden de 0,02 (ecuación 7). Si las unidades fueran milímetros, que el artículo no aclara, los efectos que se "
        "quieren detectar serían comparables con la exactitud declarada del instrumento. El propio artículo reconoce el sesgo del operador y la estabilidad del comparador como perturbaciones (Tabla 3).",
    ])

    # ------------------------------------------------------------------ 4.3
    d.h(2, "4.3 FACTORES")
    d.p("**Lo que hizo el artículo.** Seis factores de control a dos niveles (Tabla 1), tres variables constantes (Tabla 2) y cuatro perturbadores (Tabla 3), con el efecto previsto de cada uno (pp. 4 y 5).")
    d.p("**Valoración.** Lo bueno: los factores salen de la literatura y de una planeación formal, con el procedimiento de Coleman y Montgomery, y cada uno trae un efecto previsto, lo que permite "
        "contrastar después la expectativa con el resultado. Lo malo: no se distingue entre factores de control y de ruido, que es la distinción clave (sección 4.1), y la previsión falló en lo principal: "
        "la carga, prevista como «muy significativa», no resultó significativa en ninguna de las dos respuestas (p. 8). Los autores lo registran sin discutir por qué, y una posible explicación está en "
        "el nivel escogido (sección 4.4).")

    # ------------------------------------------------------------------ 4.4
    d.h(2, "4.4 NIVELES")
    d.p("**Lo que hizo el artículo.** Velocidad de 500 y 2000 mm/s; carga de 0 y 4,54 kg; dos ubicaciones; movimiento articular y lineal; desaceleración lenta y sin desaceleración; 0 y 20 puntos intermedios (Tabla 1, p. 4).")
    d.p(f"**Valoración.** La carga se movió entre 0 y 4,54 kg, es decir, hasta el {c(pn['carga_pct_capacidad'], 0)} % de la capacidad de 16 kg; la velocidad, entre 500 y 2000 mm/s de un máximo de 3000 mm/s "
        f"({c(pn['velocidad_bajo_pct_max'], 0)} % y {c(pn['velocidad_alto_pct_max'], 0)} % del máximo). Los autores lo reconocen al final: el nivel alto de la carga podría estar por encima de los 16 kg y el de la velocidad "
        "cerca del máximo (p. 9). Con niveles tan moderados, que una carga «no resulte significativa» dice poco sobre la carga en operación normal. Montgomery recomienda separar agresivamente los "
        "niveles en diseños no replicados para que el efecto destaque sobre el ruido (cap. 6, §6-5). Además, //S// y //P// son continuos y no se usaron puntos centrales: no hay prueba de curvatura ni estimación "
        "de error puro (cap. 6, §6-6).")

    # ------------------------------------------------------------------ 4.5
    d.h(2, "4.5 PLAN EXPERIMENTAL")
    d.p(f"**Lo que hizo el artículo.** Una sola réplica del {F22}, 35 repeticiones por corrida, corridas aleatorizadas y calentamiento previo (pp. 5 y 6).")
    d.p("**Valoración.** El plan se queda en la primera etapa. No hay puntos centrales, ni corridas de confirmación, ni una segunda etapa para deshacer alias (fracción alterna o doblez), pese a que el "
        "resultado principal de repetibilidad es una cadena ambigua (SP = WD) que los propios autores reconocen que no pueden resolver (p. 8). Montgomery recomienda, justamente, correr una fracción, "
        "analizarla y decidir la siguiente serie de corridas, con confirmación, porque las conclusiones de un fraccionado son tentativas (cap. 8, §8-2; Gutiérrez Pulido y De la Vara, "
        "cap. 8, pp. 279–285). Tampoco se publica la matriz de diseño ni el orden de corrida, de modo que el plan no se puede reproducir.")

    # ------------------------------------------------------------------ 4.6
    d.h(2, "4.6 EJECUCIÓN DEL PLAN")
    d.p("**Lo que hizo el artículo.** Un programa único y continuo, con pausas para cambiar a mano la carga y la ubicación, comparadores calibrados después de cada corrida y 35 repeticiones por corrida (p. 6).")
    d.p("**Valoración.** Se plantean tres dudas.")
    d.numbered([
        "//Aleatorización.// El artículo dice «corridas aleatorizadas», pero //P// y //W// se cambiaban a mano y todo corrió como un solo programa continuo. Son factores difíciles de cambiar, y el artículo no "
        "aclara si la aleatorización fue completa. Si se restringió (por ejemplo, agrupando las corridas por carga o por ubicación), la estructura sería de parcelas divididas y el análisis de varianza usado "
        "no aplicaría (Montgomery, cap. 13, parcelas subdivididas). Se plantea como duda, no como hecho: la información publicada no permite decidirlo.",
        "//Calentamiento.// El calentamiento del robot crece con el tiempo de corrida y solo se propone detectarlo en la gráfica de residuos contra orden de corrida (Tabla 3), que nunca se muestra "
        "(sección 4.8). Un efecto de tiempo así se puede confundir con el de un factor si el orden de corrida no es realmente aleatorio.",
        "//Número de repeticiones.// Se usaron 35 repeticiones en lugar de las que el artículo dice que pide la norma (500, según los autores, p. 6). Los autores lo atribuyen al tiempo disponible y lo reconocen "
        "como una limitación (p. 8).",
    ])

    # ------------------------------------------------------------------ 4.7
    d.h(2, "4.7 ANÁLISIS DE DATOS")
    d.p("**Lo que hizo el artículo.** Gráfica de Daniel (no mostrada), agrupación de los efectos no significativos como error, transformación logarítmica de la exactitud, análisis de varianza "
        "(Tablas 4 y 5) y dos ecuaciones empíricas (pp. 7 y 8).")
    d.p("**Valoración: lo que está bien.** Reconocer que sin réplicas no hay error; usar la gráfica de Daniel y agrupar efectos, que es el procedimiento descrito por Montgomery para factoriales no "
        "replicados (cap. 6, §6-5); reportar SS, DF, MS, //F// y //P//; y reconocer el alias SP = WD sin forzar una interpretación.")
    d.p("**Valoración: lo que no.**")
    d.numbered([
        "//No es reproducible.// No se muestran los 16 datos, la tabla de efectos ni la gráfica de Daniel; el lector no puede comprobar qué efectos se agruparon ni por qué.",
        f"//Criterio de agrupación no declarado.// Las tablas conservan términos con //P// de hasta 0,705 (SW=PD, {T('t4')}) y agrupan otros en el error: en la {T('t4')} se agruparon 9 de los 15 efectos (el "
        f"{c(R['pct_error_agrupado']['exactitud'])} % de la SST) y en la {T('t5')}, 8 (el {c(R['pct_error_agrupado']['repetibilidad'])} %). Un error agrupado después de mirar los efectos subestima σ^{{2}} y vuelve "
        "optimistas los valores //P//; Montgomery advierte justamente contra agrupar a ciegas y recomienda decidir primero con la gráfica normal o seminormal (cap. 6, §6-5 y problema 6-20).",
        f"//Efectos marginales entre muchos examinados.// Los efectos «significativos» de repetibilidad son marginales (//M//: //P// = 0,042; SP=WD: //P// = 0,038) entre 15 efectos examinados. Con un ajuste de "
        f"Bonferroni (0,05/15 = {c(R['bonferroni']['umbral'], 4)}) solo sobrevive //M// en la exactitud (//P// = 0,002). Se presenta como advertencia, no como veredicto: el ajuste es conservador, pero muestra que "
        "los resultados de repetibilidad son frágiles.",
        "//No se reportan R² ni R² ajustado.// Se calcularon a partir de las sumas de cuadrados publicadas con las ecuaciones 8 y 9 del capítulo 3. Los resultados están en la "
        f"{T('t8')} y en la {F('f3')}: son bajos, sobre todo en repetibilidad. El modelo de la Tabla 5 ni siquiera es significativo en conjunto (//F//_{{0}} = {c(m5['F0'], 3)}; //P// = {c(m5['P'], 3)}) "
        "y el de la ecuación 7 explica el " + c(e7['R2']) + " % de la variabilidad (" + c(e7['R2_ajust']) + " % ajustado). Son los modelos que se presentan como ecuaciones empíricas. El //R//^{2} de "
        "predicción no se puede calcular sin los datos.",
        "//Jerarquía.// La ecuación 7 incluye SP sin //S// ni //P// y atribuye a SP un efecto que el propio texto admite que puede ser WD. Montgomery conserva los efectos principales de las interacciones que "
        "entran al modelo (cap. 6, ejemplo 6-5), aunque aclara que no es un principio absoluto (problema 6-34).",
        "//Inconsistencia numérica.// Los coeficientes de las ecuaciones 6 y 7 son la cuarta parte de los que implican las sumas de cuadrados de las Tablas 4 y 5. En un diseño de 16 corridas con "
        "variables codificadas en ±1, el coeficiente de un término es:",
    ])
    d.eq(mabs(mr("β̂")) + mr("=") + mrad(mfrac(mr("SS"), mr("16"))), 12)
    d.p(f"La {T('t7')} compara los coeficientes publicados con los implicados: las razones son 4,00; 3,99; 4,00 y 4,01. Como las //F// y los valores //P// no cambian con un factor de escala común, las "
        "conclusiones de significancia se sostienen, pero las ecuaciones tal como se publican no reproducen las tablas. Sin los datos no es posible saber cuál de las dos está mal, ni si se trata de "
        "otra codificación de las variables o de un error de cálculo.")
    co = R["coeficientes"]
    rows = []
    nombres = {"S": "S", "M": "M", "SP=WD": "SP"}
    for x in co:
        resp = "Exactitud (ecuación 6)" if "Exactitud" in x["respuesta"] else "Repetibilidad (ecuación 7)"
        lit = {("S", 0.096): "0,096", ("M", 0.155): "0,155", ("M", 0.0203): "0,0203", ("SP=WD", 0.0208): "0,0208"}[(x["termino"], x["coef_articulo"])]
        rows.append([resp, nombres[x["termino"]], lit, c(x["coef_implicado"], 4), c(x["razon"], 3)])
    d.tabla("t7", "Coeficientes de las ecuaciones 6 y 7 frente a los implicados por las sumas de cuadrados",
            ["Respuesta", "Término", "|Coeficiente| publicado", "|Coeficiente| implicado, √(SS/16)", "Razón"], rows, [2700, 1000, 1700, 2238, 1200],
            ["left", "center", "right", "right", "right"],
            fuente="elaboración propia a partir de las ecuaciones 6 y 7 y de las SS de las Tablas 4 y 5 de Şirinterlikçi et al. (2009), pp. 7 y 8.")
    d.p(f"La {F('f1')} y la {F('f2')} muestran cuánto aporta cada término a la suma de cuadrados total y cuánto queda en el error agrupado. En la exactitud, //M// aporta el {c(next(r for r in ex['terminos'] if r['termino']=='M')['pct_sst'])} % y //S// el "
        f"{c(next(r for r in ex['terminos'] if r['termino']=='S')['pct_sst'])} %. En la repetibilidad, ningún término pasa del {c(max(r['pct_sst'] for r in rp['terminos']))} % y el error agrupado es el {c(R['pct_error_agrupado']['repetibilidad'])} %.")
    d.figura("f1", "Contribución de cada término a la suma de cuadrados total de la exactitud (Tabla 4 del artículo)", figs["f1"], 14.0,
             fuente="elaboración propia a partir de la Tabla 4 de Şirinterlikçi et al. (2009), p. 7.", descr="Pareto de la contribución porcentual a la SST de los términos de la Tabla 4")
    d.figura("f2", "Contribución de cada término a la suma de cuadrados total de la repetibilidad (Tabla 5 del artículo; la etiqueta SC=PW=MD es la que escribe el artículo)", figs["f2"], 14.0,
             fuente="elaboración propia a partir de la Tabla 5 de Şirinterlikçi et al. (2009), p. 8.", descr="Pareto de la contribución porcentual a la SST de los términos de la Tabla 5")
    rows = [
        ["Exactitud, Tabla 4 (6 términos)", c(m4["SS_modelo"], 3), f"{c(m4['SSE'], 3)} ({m4['gl_error']})", c(m4["R2"]), c(m4["R2_ajust"]), f"{c(m4['F0'], 3)} ({m4['gl_modelo']} y {m4['gl_error']})", c(m4["P"], 4)],
        ["Exactitud, ecuación 6 (S, M)", c(e6["SS_modelo"], 3), f"{c(e6['SSE'], 3)} ({e6['gl_error']})", c(e6["R2"]), c(e6["R2_ajust"]), f"{c(e6['F0_modelo'], 3)} (2 y {e6['gl_error']})", c(e6["P_modelo"], 5)],
        ["Repetibilidad, Tabla 5 (7 términos)", c(m5["SS_modelo"], 5), f"{c(m5['SSE'], 5)} ({m5['gl_error']})", c(m5["R2"]), c(m5["R2_ajust"]), f"{c(m5['F0'], 3)} ({m5['gl_modelo']} y {m5['gl_error']})", c(m5["P"], 4)],
        ["Repetibilidad, ecuación 7 (M, SP=WD)", c(e7["SS_modelo"], 5), f"{c(e7['SSE'], 5)} ({e7['gl_error']})", c(e7["R2"]), c(e7["R2_ajust"]), f"{c(e7['F0_modelo'], 3)} (2 y {e7['gl_error']})", c(e7["P_modelo"], 4)],
    ]
    d.tabla("t8", "Coeficiente de determinación y prueba global de los cuatro modelos del artículo",
            ["Modelo", "SS modelo", "SSE (gl)", "R² (%)", "R² ajustado (%)", "F_{0} (gl)", "P"], rows, [2100, 950, 1300, 800, 1000, 1500, 1188],
            ["left", "right", "right", "right", "right", "right", "right"], sz=18,
            fuente="elaboración propia a partir de las SS de las Tablas 4 y 5 de Şirinterlikçi et al. (2009). Los modelos de las ecuaciones 6 y 7 llevan el resto de la SST al error, con 13 gl. SST = 12,205 (exactitud) y 0,48654 (repetibilidad), con 15 gl.")
    d.figura("f3", "Coeficiente de determinación y coeficiente de determinación ajustado de los cuatro modelos", figs["f3"], 14.0,
             fuente="elaboración propia a partir de la Tabla 8 de este informe.", descr="Barras agrupadas de R² y R² ajustado de los cuatro modelos")
    d.p(f"Un detalle de coherencia: en ambas tablas la suma de las sumas de cuadrados de los términos y del error es igual a la total (9,156 + 3,049 = 12,205 en la {T('t4')}; "
        f"0,34152 + 0,14502 = 0,48654 en la {T('t5')}). Es la comprobación de que la transcripción de las tablas es correcta, y de que el problema no está en los números impresos sino en lo que no se informa.")

    # ------------------------------------------------------------------ 4.8
    d.h(2, "4.8 VALIDACIÓN DE SUPUESTOS")
    d.p("**Lo que hizo el artículo.** Afirma que la exactitud no sigue una distribución normal, hecho «confirmado por el análisis de residuos», y que por eso se transformó con logaritmo; para la "
        "repetibilidad dice que no fue necesaria ninguna transformación (p. 7). La Tabla 3 anuncia, además, una gráfica de residuos contra el orden de corrida para detectar el calentamiento (p. 5).")
    d.p("**Valoración.** La validación se afirma pero no se muestra.")
    d.bullets([
        "//Normalidad.// Solo se afirma, sin gráfica de probabilidad normal de los residuos ni prueba analítica.",
        "//Varianza constante.// No se menciona: no hay gráfica de residuos contra valores predichos ni contra cada factor, que Montgomery recomienda revisar siempre (cap. 6, §6-2 y ejemplo 6-4).",
        "//Independencia.// La gráfica de residuos contra el orden de corrida, anunciada para detectar el calentamiento, nunca se muestra ni se comenta.",
        "//Atípicos.// No se dice nada.",
        "//Formulación del supuesto.// El artículo dice que la gráfica de Daniel y el análisis de varianza suponen que «los datos» son normales; el supuesto es sobre los errores, no sobre los datos "
        "(Montgomery, cap. 6, §6-2 «Residuales y adecuación del modelo»).",
    ])
    d.p("Como no se publican los datos, el lector no puede verificar nada de esto. Por eso, aunque la conclusión sobre la transformación logarítmica pueda ser razonable, no tiene respaldo en el documento.")

    # ------------------------------------------------------------------ 4.9
    d.h(2, "4.9 CONCLUSIONES DE LOS AUTORES")
    d.p("**Lo que hizo el artículo.** Concluye que «la mayoría de los factores esperados resultaron significativos» (p. 9) y que se «confirmó la repetibilidad publicada por el fabricante» (p. 8).")
    d.p("**Valoración.** Ninguna de las dos afirmaciones se sostiene con lo que el artículo muestra.")
    d.numbered([
        "De seis factores, dos resultaron significativos en la exactitud (//S// y //M//) y uno en la repetibilidad (//M//), más una cadena ambigua (SP = WD). No es «la mayoría». Y el párrafo siguiente del "
        "mismo artículo dice que algunos factores no afectaron ninguna de las dos respuestas (p. 9), lo que contradice la afirmación anterior.",
        "«Se confirmó la repetibilidad del fabricante (0,1 mm)» no tiene una cifra que lo respalde: no se reporta ningún //R//_{P}. El único número disponible es el intercepto 0,1758 de la ecuación 7, que "
        "sería el //R//_{P} medio, sin unidades; si estuviera en milímetros, superaría 0,1.",
    ])
