"""Contenido del informe, parte 1: portada, resumen, introducción y capítulos 1 a 3."""
import ooxml as X
from ooxml import run, para, inline, mr, msub, msup, mbar, mrad, mfrac, mpar, msum
from docbase import T, F


def c(x, nd=2):
    return f"{x:.{nd}f}".replace(".", ",")


F22 = "2^{6−2}_{IV}"
PIE_ART = "Şirinterlikçi et al. (2009)"


def portada(d):
    def lin(txt, b=False, antes=0, sz=24):
        d.add(para(run(txt, b=b, sz=sz), style="Portada", ppr_extra=f'<w:spacing w:before="{antes}" w:after="0" w:line="276" w:lineRule="auto"/>'))
    lin("UNIVERSIDAD NACIONAL DE COLOMBIA", b=True)
    lin("FACULTAD DE MINAS · SEDE MEDELLÍN")
    d.add(para(inline("**ANÁLISIS CRÍTICO DE UN DISEÑO FACTORIAL FRACCIONADO 2^{6−2} APLICADO A LA EXACTITUD Y REPETIBILIDAD DE UN ROBOT INDUSTRIAL**", sz=28),
               style="Portada", ppr_extra='<w:spacing w:before="1800" w:after="0" w:line="320" w:lineRule="auto"/>'))
    lin("Informe del caso del tema 6: Diseños Factoriales Fraccionados", antes=900)
    lin("JUAN ESTEBAN RODRÍGUEZ OCHOA", b=True, antes=1300)
    lin("SEBASTIÁN ZAPATA HENAO", b=True)
    lin("Profesora: Faviana Gutiérrez Rôa, ScD", antes=1300)
    lin("Diseño de Experimentos Avanzados (3008475)")
    lin("Universidad Nacional de Colombia, Facultad de Minas, Sede Medellín", antes=200)
    lin("2026", antes=1000)


def preliminares(d):
    d.prelim_title("Contenido")
    d.add("@@TOC@@")
    d.prelim_title("Lista de tablas")
    d.add("@@LT@@")
    d.prelim_title("Lista de figuras")
    d.add("@@LF@@")


def resumen(d, J):
    R = J["recalculo"]
    e6, e7 = R["exactitud"]["modelo_ec6"], R["repetibilidad"]["modelo_ec7"]
    m5 = R["repetibilidad"]["modelo_tabla"]
    d.h(1, "RESUMEN")
    d.p(f"Este informe analiza de forma crítica el artículo de {PIE_ART}, una práctica de laboratorio de un curso de diseño de experimentos "
        f"en la que se evalúan la exactitud y la repetibilidad de un robot industrial Fanuc M16iL con un diseño factorial fraccionado {F22}: "
        "seis factores a dos niveles, 16 corridas, sin réplica y 35 repeticiones de posicionamiento por corrida. Se describen el diseño, las respuestas, "
        "los factores, el análisis y las conclusiones de los autores, y se evalúan contra la teoría de Montgomery y de Gutiérrez Pulido y De la Vara. "
        "Como el artículo no publica los datos, las cifras propias (estructura de alias, contribuciones, coeficientes implicados, //R//^{2} y //R//^{2} ajustado) "
        "se recalcularon a partir de las sumas de cuadrados de sus Tablas 4 y 5. Se encuentra que el estudio está mal planteado desde la teoría: "
        "(i) con una respuesta que es en sí misma una medida de variabilidad y con numerosos factores de ruido reconocidos por los autores, el enfoque debió ser "
        "de diseño robusto y no un fraccionado de tamizado tomado como análisis final; (ii) la verificación de supuestos se afirma pero no se muestra; "
        f"(iii) no se reportan //R//^{{2}} ni //R//^{{2}} ajustado, y al calcularlos resultan bajos ({c(e6['R2'])} % para la ecuación 6 y {c(e7['R2'])} % para la ecuación 7), "
        f"con un modelo de repetibilidad que ni siquiera es significativo en conjunto (//F//_{{0}} = {c(m5['F0'], 3)}; //P// = {c(m5['P'], 3)}); "
        "(iv) hay errores e inconsistencias en la estructura de alias, las ecuaciones y las conclusiones. Se propone un arreglo combinado "
        "2^{6−1} de resolución VI con 32 corridas que separa los factores de control de los de ruido y permite estimar las interacciones control × ruido.")
    d.add(para(inline("**Palabras clave:** diseño factorial fraccionado, resolución IV, estructura de alias, diseño robusto, repetibilidad, exactitud, robot industrial, "
                      "análisis sin réplicas, coeficiente de determinación."), style=None))


def introduccion(d, J):
    d.h(1, "INTRODUCCIÓN")
    d.p("La materia Diseño de Experimentos Avanzados pide que cada equipo, además de exponer su tema, entregue un informe con el análisis de por lo menos una "
        "investigación, en cualquier campo científico y debidamente avalada, que use como herramienta de análisis el diseño experimental expuesto. "
        "Ese análisis debe evaluar la pertinencia, la coherencia y la justificación del diseño utilizado, la variable respuesta, los factores, los niveles, "
        "el plan experimental, la ejecución del plan, el análisis de datos y la validación de supuestos, y debe señalar fortalezas y deficiencias, "
        "conclusiones y recomendaciones. Este informe responde a ese pedido para el tema 6, Diseños Factoriales Fraccionados.")
    d.p(f"El artículo elegido es «Repeatability and Accuracy of an Industrial Robot: Laboratory Experience for a Design of Experiments Course», de {PIE_ART}, "
        "publicado en //The Technology Interface Journal// (vol. 9, n.º 2, primavera de 2009). Se escogió por tres razones. Primera, usa exactamente el diseño del tema "
        f"expuesto: un {F22}, es decir, una cuarta parte de un factorial de seis factores, de resolución IV y con 16 corridas. Segunda, fue escrito para un curso de "
        "diseño de experimentos, de modo que muestra el procedimiento completo (planeación, diseño, ejecución y análisis) en lugar de solo los resultados. "
        "Tercera, publica las tablas de análisis de varianza de dos respuestas con sus sumas de cuadrados, lo que permite comprobar y recalcular buena parte de lo que afirma.")
    d.p("El artículo es una práctica de laboratorio hecha por estudiantes con la asesoría de dos profesores, y así debe leerse: la crítica de este informe no es a esa "
        "experiencia formativa, que los propios autores valoran, sino a que, como aplicación de la teoría del diseño de experimentos, presenta fallas serias que conviene "
        "conocer antes de usarlo como ejemplo. La tesis que se sustenta es que el estudio está mal planteado y mal sustentado desde esa teoría: el problema pedía un enfoque "
        "de diseño robusto, la verificación de supuestos no se muestra, los modelos empíricos que se presentan explican poco de la variabilidad y hay errores en los alias, las "
        "ecuaciones y las conclusiones.")
    d.p("El informe se organiza así. El capítulo 1 plantea el problema del artículo y el objetivo de este análisis. El capítulo 2 describe la investigación tal como la "
        "cuentan los autores. El capítulo 3 resume la teoría que sirve de criterio. El capítulo 4 es el núcleo: evalúa el artículo criterio por criterio. El capítulo 5 "
        "condensa fortalezas y deficiencias; el capítulo 6 propone cómo debió plantearse el estudio; y los capítulos 7 y 8 presentan las conclusiones y las recomendaciones.")
    d.p("//Convenciones.// Las páginas del artículo se citan con la numeración de 1 a 10 de su PDF. Las ecuaciones 1 a 7 son las del artículo; las demás son de este informe. Las citas textuales del artículo son traducción propia. "
        "Las cifras que se presentan como «recalculadas» son elaboración propia a partir de las sumas de cuadrados de las Tablas 4 y 5 del artículo. Para la relación definidora "
        "se escribe Id (identidad), con el fin de no confundirla con el factor I (puntos intermedios).")


# --------------------------------------------------------------------------------------------- capítulo 1
def cap1(d, J):
    d.h(1, "1. PLANTEAMIENTO DEL PROBLEMA")
    d.h(2, "1.1 EL PROBLEMA DEL ARTÍCULO")
    d.p("Los robots industriales se usan en aplicaciones que exigen alta exactitud y repetibilidad. Según el artículo, la repetibilidad mide la capacidad del robot de llegar "
        "de forma consistente a un punto especificado, y la exactitud mide la distancia entre el punto deseado y el punto alcanzado (p. 2). Aunque los fabricantes publican "
        "ambos valores, las condiciones ambientales, la calibración y el desgaste pueden modificarlos, y por eso conviene determinarlos antes de elegir un robot para una "
        "aplicación concreta (p. 2).")
    d.p("El robot estudiado es un Fanuc M16iL de seis grados de libertad, del Departamento de Ingeniería de la Universidad Robert Morris. Pesa 270 kg y, según el fabricante, "
        "tiene una capacidad de carga de 16 kg, un alcance horizontal de 1813 mm y una repetibilidad de ±0,1 mm (p. 3). Los autores escogieron el más grande de los cuatro robots "
        "del departamento porque los robots mayores tienden a tener errores mayores, que se miden mejor con la instrumentación disponible (p. 3). La pregunta del estudio es "
        "doble: qué factores afectan la exactitud y la repetibilidad de ese robot, y si se confirma la repetibilidad que declara el fabricante (pp. 1 y 8).")
    d.p("El artículo remite a dos normas para determinar exactitud y repetibilidad: ISO 9283 y ANSI/RIA R15.05 (p. 2). La primera especifica las pruebas para desarrollar y "
        "verificar las especificaciones de cada robot e incluye el análisis del desempeño de pose y de trayectoria; la segunda, de la Robotics Industries Association, tiene dos "
        "volúmenes, uno sobre desempeño punto a punto y estático (R15.05-1) y otro sobre desempeño de trayectoria y dinámico (R15.05-2) (p. 2). Las respuestas del estudio se definen "
        "con la ISO 9283 (exactitud y repetibilidad de posición) y con la R15.05 (repetibilidad media) (pp. 5 y 6).")
    d.p("Como antecedentes citan cuatro trabajos (pp. 2 y 3): Goswami et al. (1993) distinguieron exactitud y repetibilidad y señalaron que el juego de los engranajes y la precisión "
        "de sensores y servos influyen en la repetibilidad; Brethe et al. (2005) estudiaron la repetibilidad de un robot KUKA y mostraron que las distribuciones de las posiciones "
        "angulares pueden tomarse como gaussianas; Riemer y Edan (2000) encontraron diferencias estadísticamente significativas de repetibilidad entre ubicaciones del volumen de "
        "trabajo; y Mehrez et al. (1996), en una extensión de trabajos previos, hallaron con un ajuste empírico que la velocidad influye en la repetibilidad y que "
        "la exactitud depende de la velocidad y de la carga. Todos se citan según el artículo; este informe no los consultó directamente.")
    d.h(2, "1.2 OBJETIVO DE ESTE INFORME")
    d.p("**Objetivo general.** Evaluar, desde la teoría de los diseños factoriales fraccionados y del diseño de experimentos, la investigación de Şirinterlikçi et al. (2009) "
        "y proponer cómo debió plantearse.")
    d.p("**Objetivos específicos.**")
    d.numbered([
        "Describir el diseño, las respuestas, los factores, los niveles, el plan, la ejecución y el análisis del artículo, con la página de cada afirmación.",
        "Evaluar la pertinencia, la coherencia y la justificación del diseño utilizado, la variable respuesta, los factores, los niveles, el plan experimental, la ejecución, "
        "el análisis de datos y la validación de supuestos.",
        "Comprobar y completar el análisis publicado: reconstruir la estructura de alias, recalcular //R//^{2} y //R//^{2} ajustado y verificar la coherencia entre tablas y ecuaciones.",
        "Valorar las conclusiones de los autores frente a la evidencia que presentan.",
        "Proponer un diseño alternativo y recomendaciones para quien repita el estudio o use el artículo como ejemplo.",
    ])
    d.h(2, "1.3 ALCANCE Y LIMITACIONES")
    d.p("La evaluación se hizo solo sobre lo publicado. El artículo no entrega los 16 datos, la matriz de diseño, el orden de corrida, la tabla de efectos ni la gráfica de Daniel; "
        "por eso no se pudieron recalcular efectos con signo, residuales, pruebas de supuestos ni el //R//^{2} de predicción. Sí se pudo recalcular "
        "todo lo que depende de las sumas de cuadrados de las Tablas 4 y 5.")


# --------------------------------------------------------------------------------------------- capítulo 2
def cap2(d, J):
    A = J["articulo"]
    d.h(1, "2. DESCRIPCIÓN DE LA INVESTIGACIÓN")
    d.p("Este capítulo reproduce lo que el artículo dice, en español y con la página correspondiente. La valoración está en el capítulo 4.")
    d.h(2, "2.1 PLANEACIÓN DEL EXPERIMENTO")
    d.p("Los autores siguieron el procedimiento paso a paso de Coleman y Montgomery (1993) para planear el experimento. De él salieron las variables de control, las variables "
        "que se mantienen constantes y los factores perturbadores (//nuisance factors//); las respuestas escogidas fueron la exactitud y la repetibilidad, ambas calculables a partir "
        "de los datos de posición (p. 4). Las variables de control se eligieron con la revisión de la literatura y el conocimiento previo de los profesores sobre robots, y se "
        "decidió trabajar con dos niveles por factor. Son seis: velocidad, carga útil, ubicación en el volumen de trabajo, tipo de movimiento, desaceleración y puntos intermedios. "
        "La velocidad y la carga son continuas; las otras cuatro son discretas (p. 4).")
    d.h(2, "2.2 VARIABLES RESPUESTA")
    d.p("Con base en la norma ISO 9283 se midieron dos respuestas: la exactitud de posición, //A//_{P}, y la repetibilidad de posicionamiento, //R//_{P} (p. 5). La exactitud se "
        "calcula como")
    # ec 1
    d.eq(msub(mr("A"), mr("P")) + mr("=") + mrad(msup(mpar(mbar(mr("x")) + mr("−") + msub(mr("x"), mr("c"))), mr("2"))), 1)
    d.p("donde //i// es el índice de cada intento de alcanzar una posición ordenada (programada), x̄ es la media de las posiciones alcanzadas en la dirección //x// (//x//_{a}) y "
        "//x//_{c} es la posición ordenada (pp. 5 y 6). Para la repetibilidad se calculan (p. 6)")
    d.eq(msub(mr("l"), mr("i")) + mr("=") + mrad(msup(mpar(msub(mr("x"), mr("ai")) + mr("−") + msub(mr("x"), mr("c"))), mr("2"))), 2)
    d.eq(mbar(mr("l")) + mr("=") + mfrac(mr("1"), mr("n")) + msum(mr("i=1"), mr("n"), msub(mr("l"), mr("i"))), 3)
    d.p("donde l̄ es la repetibilidad media según la norma ANSI/RIA R15.05. La desviación estándar de //l//_{i}, //S//_{l}, se escribe en el artículo como")
    d.eq(msub(mr("S"), mr("l")) + mr("=") + msum(mr("i=1"), mr("n"), mrad(mfrac(mpar(msub(mr("l"), mr("i")) + mr("−") + mbar(mr("l"))), mr("n−1")))), 4)
    d.p("con //n// el número de veces que el robot fue llevado a la misma posición en las mismas condiciones. Finalmente, la repetibilidad de posicionamiento es")
    d.eq(msub(mr("R"), mr("P")) + mr("=") + mbar(mr("l")) + mr("+") + mr("3") + msub(mr("S"), mr("l")), 5)
    d.p("La ecuación 4 está transcrita tal como se imprime en el artículo (p. 6); su forma es incorrecta y se discute en la sección 4.2.")
    d.h(2, "2.3 FACTORES Y NIVELES")
    d.p(f"La {T('t1')} reproduce la Tabla 1 del artículo, con los seis factores de control, su rango normal, la exactitud de la medición del ajuste, los dos niveles escogidos y el "
        "efecto que los autores preveían para cada uno (p. 4).")
    d.tabla("t1", "Variables de control determinadas en la planeación (Tabla 1 del artículo, traducida)",
            ["Variable de control", "Rango normal", "Exactitud del ajuste", "Niveles", "Efecto previsto"],
            [["Velocidad (S)", "0 – 3000 mm/s", "Según el controlador del robot", "500 mm/s; 2000 mm/s", "Significativo"],
             ["Carga útil (P)", "0 – 16 kg", "Exactitud de la báscula", "0 kg; 4,54 kg (10 lb)", "Muy significativo"],
             ["Ubicación en el volumen de trabajo (W)", "0 – 1813 mm", "Variable discreta", "2 puntos dentro del volumen de trabajo", "Significancia dudosa"],
             ["Tipo de movimiento (M)", "Discreto", "Variable discreta", "Articular; lineal", "Significancia dudosa"],
             ["Desaceleración (D)", "Variable", "Según el controlador del robot y los dispositivos", "Lenta; sin desaceleración", "La interacción podría ser significativa"],
             ["Puntos intermedios (I)", "Dos puntos o varios puntos para crear la trayectoria deseada", "Se guardan puntos aleatorios que cubran todo el espacio de trabajo",
              "0 puntos entre los puntos objetivo; 20 puntos entre los puntos objetivo", "Probablemente significativo"]],
            [1700, 1500, 1600, 2000, 1500 + 538], fuente=f"{PIE_ART}, Tabla 1, p. 4 (traducción propia).", sz=18)
    d.h(2, "2.4 VARIABLES CONSTANTES Y FACTORES PERTURBADORES")
    d.p(f"Para que no inflen el error, los autores seleccionaron tres variables que se mantienen constantes (p. 5), que recoge la {T('t2')}. Además identificaron cuatro factores "
        f"perturbadores, es decir, los que no se pueden mantener constantes pero deben vigilarse por si producen resultados inesperados o error excesivo (p. 5), que recoge la {T('t3')}.")
    d.tabla("t2", "Variables que se mantuvieron constantes (Tabla 2 del artículo, traducida)",
            ["Factor", "Nivel experimental deseado", "Exactitud de la medición", "Cómo se controla", "Efecto esperado"],
            [["Temperatura", "20 – 25 °C", "Ambiente (según la temperatura del recinto)", "Mantener las puertas cerradas y vigilar la temperatura del recinto", "Podría afectar el desempeño del robot"],
             ["Efectores finales", "Pinza", "No aplica", "Asegurarla al robot y mantener la misma herramienta", "Cambio en la distribución del peso"],
             ["Comparador de carátula", "Graduaciones de 0,0127 mm", "Puede medir con exactitud 0,0254 mm", "Fijarlo a la mesa o a la base del robot", "Discrepancia al leer la respuesta"]],
            [1500, 1500, 1800, 2200, 1838], fuente=f"{PIE_ART}, Tabla 2, p. 5 (traducción propia).", sz=18)
    d.tabla("t3", "Factores perturbadores determinados en la planeación (Tabla 3 del artículo, traducida)",
            ["Factor perturbador", "Medición", "Estrategia", "Efectos previstos"],
            [["Fricción", "Comparador de carátula", "Desplazamiento del punto de aproximación (perpendicular al desplazamiento del comparador)", "Diferencia"],
             ["Sesgo del operador", "Visual", "La misma persona toma las lecturas", "Discrepancia al leer la respuesta"],
             ["Estabilidad del comparador", "Visual", "Montarlo en una estructura rígida (p. ej., la base del robot) y evitar interferir con el punto de montaje", "Diferencia leve"],
             ["Período de calentamiento", "Medir el tiempo total de la corrida del experimento; comenzar con un período de calentamiento",
              "Correr el experimento de forma continua y detectar efectos en la gráfica de orden de corrida contra residuos", "Los residuos podrían verse afectados"]],
            [1700, 2000, 3300, 1838], fuente=f"{PIE_ART}, Tabla 3, p. 5 (traducción propia).", sz=18)
    d.h(2, "2.5 DISEÑO Y MONTAJE EXPERIMENTAL")
    d.p(f"Los autores explican que los parámetros, las restricciones y los supuestos del experimento los llevaron a una cuarta parte de un factorial completo de seis factores, "
        f"esto es, un diseño {F22} de resolución IV con 2^{{4}} = 16 corridas, «un compromiso aceptable entre el número de corridas (2^{{4}} = 16) y la resolución necesaria para estimar los "
        "efectos principales y las interacciones de dos factores» (p. 6). No escriben los generadores, la relación definidora ni la matriz de diseño, y remiten al lector a un texto de "
        "diseño de experimentos para la notación y la resolución (p. 6). El diseño no tiene réplicas ni puntos centrales.")
    d.p("La posición del robot se midió con un comparador de carátula de graduaciones de 0,0127 mm (0,0005 pulg), con base magnética sobre mesas rígidas de acero (p. 6, figura 2 del "
        "artículo). Para cada corrida, el controlador del robot ajustaba los parámetros de movimiento. Se escribió un solo programa que corría el experimento de forma continua, con "
        "pausas para ajustar a mano los factores que lo requerían: la carga y la ubicación en el volumen de trabajo, que cambiaban entre corridas aleatorizadas. Se colocaron comparadores "
        "en dos zonas del volumen de trabajo, lo que constituye el factor W. Los puntos intermedios, de aproximación y de programación se guardaron en el controlador para mantener "
        "la misma trayectoria, los puntos se enseñaron con el comparador ligeramente comprimido y los comparadores se calibraron después de cada corrida (p. 6).")
    d.p("El robot se llevó 35 veces (//n// = 35) a cada combinación de niveles, de modo que se recogieron 560 datos de posición (16 × 35). Los autores señalan que la norma "
        "ISO 9283 exige //n// = 500, pero que 35 bastaban para estimar la exactitud y la repetibilidad en el tiempo del proyecto (p. 6). Solo se midió un eje (p. 8).")
    d.h(2, "2.6 ANÁLISIS REPORTADO")
    d.p("Los autores afirman que la gráfica de Daniel y el análisis de varianza suponen que «los datos» siguen una distribución normal. La exactitud, tal como se define en la "
        "ecuación 1, no se esperaba normal, y esto «se confirmó después con el análisis de residuos»; por eso se aplicó una transformación logarítmica a la exactitud para que los "
        "residuos fueran normales. A la repetibilidad no se le aplicó ninguna transformación (p. 7).")
    d.p("Como no hubo réplicas, el análisis de varianza no se pudo aplicar directamente porque no se puede estimar el error. Por eso siguieron dos pasos: primero la gráfica de Daniel (1976, citado por los autores), "
        "para identificar los factores claramente no significativos; luego se agruparon las sumas de cuadrados y los grados de libertad de esos factores para estimar el cuadrado medio del "
        "error y aplicar el análisis de varianza. Se tomaron como significativos los factores con valores //P// menores que 0,05, que el artículo marca en negrita. Los cálculos se hicieron "
        "en Microsoft Excel (p. 7). La gráfica de Daniel no se muestra.")
    d.p(f"La {T('t4')} y la {T('t5')} transcriben literalmente las Tablas 4 y 5 del artículo, con las columnas rotuladas como en el curso: SV (fuente de variación), SS (suma de cuadrados), "
        "DF (grados de libertad), MS (cuadrado medio), //F//_{0} y //P//-Value. Las letras corresponden a los factores de control de la "
        f"{T('t1')}. Las cifras se copian sin cambios; solo se cambia el separador decimal.")
    t4, t5 = A["tabla4"], A["tabla5"]

    def filas(Tb, fn_row=None):
        rows, bold, fn = [], set(), {}
        for i, (t, ss, df, ms, F0, p, neg) in enumerate(Tb["filas"]):
            rows.append([t, ss.replace(".", ","), str(df), ms.replace(".", ","), F0.replace(".", ","), p.replace(".", ",")])
            if neg:
                bold.update({(i, k) for k in (0, 5)})
            if fn_row is not None and i == fn_row:
                fn[(i, 0)] = fn_row
        e, tt = Tb["error"], Tb["total"]
        rows.append([e[0], e[1].replace(".", ","), str(e[2]), e[3].replace(".", ","), "", ""])
        rows.append([tt[0], tt[1].replace(".", ","), str(tt[2]), "", "", ""])
        return rows, bold, fn
    r4, b4, _ = filas(t4)
    d.tabla("t4", "Resultados del análisis de varianza de la exactitud, con la respuesta transformada logarítmicamente (Tabla 4 del artículo)",
            ["SV", "SS", "DF", "MS", "F_{0}", "P-Value"], r4, [1900, 1300, 900, 1300, 1300, 1300],
            ["left", "right", "center", "right", "right", "right"], bold_cells=b4,
            fuente=f"{PIE_ART}, Tabla 4, p. 7. En negrita, los términos con //P// < 0,05, como en el artículo.")
    idx = [x[0] for x in t5["filas"]].index("SC=PW=MD")
    fid = d.footnote("Transcripción literal: el artículo escribe «SC = PW = MD». No existe un factor C, y MD pertenece a la cadena SI = MD. La cadena correcta es "
                     "SD = PW = MI (véase el capítulo 4, sección 4.1).")
    r5, b5, f5 = filas(t5, idx)
    d.tabla("t5", "Resultados del análisis de varianza de la repetibilidad (Tabla 5 del artículo)",
            ["SV", "SS", "DF", "MS", "F_{0}", "P-Value"], r5, [1900, 1300, 900, 1300, 1300, 1300],
            ["left", "right", "center", "right", "right", "right"], bold_cells=b5, fn_cells={(idx, 0): fid},
            fuente=f"{PIE_ART}, Tabla 5, p. 8. En negrita, los términos con //P// < 0,05, como en el artículo.")
    d.p("Con estos resultados, los autores concluyen que solo la velocidad y el tipo de movimiento afectan la exactitud, mientras que el tipo de movimiento y una interacción de dos "
        "factores, entre velocidad y carga o entre ubicación y desaceleración, son significativos para la repetibilidad. Reconocen que, por la estructura de alias, no se puede saber cuál de "
        "las dos interacciones es la significativa, como explica Montgomery (2005, citado por los autores). Señalan además que la carga, que se esperaba significativa (Tabla 1), no afectó ni la exactitud ni la repetibilidad dentro del rango "
        "experimental (0 – 4,54 kg) (p. 8). Las ecuaciones empíricas son (p. 8):")
    d.eq(mr("log", up=True) + mpar(msub(mr("A"), mr("P"))) + mr("=−1,561−0,096") + mr("S") + mr("−0,155") + mr("M"), 6)
    d.eq(msub(mr("R"), mr("P")) + mr("=0,1758−0,0203") + mr("M") + mr("−0,0208") + mr("SP"), 7)
    d.p("El artículo no dice si el logaritmo es natural o decimal, no da unidades para las respuestas ni para los coeficientes, y no aclara si //S//, //M// y //SP// están en variables "
        "codificadas.")
    d.h(2, "2.7 CONCLUSIONES DE LOS AUTORES")
    d.p("Los autores concluyen que se desarrolló una experiencia de laboratorio para un curso de diseño de experimentos y que ella dio a los estudiantes una apreciación de la "
        "importancia de una planeación cuidadosa, de elegir un sistema de medición adecuado y de ejecutar con cuidado. Afirman que «la mayoría de los factores que se esperaba que "
        "afectaran la exactitud y la repetibilidad del robot resultaron significativos» y que los resultados fueron «respetables» por ser consistentes con la literatura (p. 9). En otro "
        "párrafo reconocen que algunos factores no afectaron ni la exactitud ni la repetibilidad (p. 9). Sobre el fabricante, sostienen que la selección del sistema de medición y la "
        "ejecución exitosa del experimento «confirmaron la repetibilidad publicada por el fabricante del robot» (p. 8). Como mejoras proponen subir el nivel alto de la carga por encima de "
        "los 16 kg de capacidad, llevar la velocidad cerca del máximo de 3000 mm/s, medir las tres direcciones con varios comparadores, obtener los 500 datos por corrida que pide la "
        "norma y mejorar el sistema de medición, por ejemplo con láseres y espejos (p. 9).")


# --------------------------------------------------------------------------------------------- capítulo 3
def cap3(d, J):
    d.h(1, "3. MARCO TEÓRICO")
    d.p("Este capítulo resume la teoría que se usa como criterio en el capítulo 4. Las citas de Montgomery (2004) remiten a las secciones del libro (edición en español, Limusa-Wiley); "
        "cuando no se indica la página, se cita el capítulo y la sección. Las de Gutiérrez Pulido y De la Vara (2008) llevan la página del libro.")
    d.h(2, "3.1 FACTORIALES FRACCIONADOS 2^{K−P}")
    d.p("Un factorial 2^{k} crece rápido: con seis factores son 64 corridas, de las cuales solo 6 grados de libertad corresponden a efectos principales y 15 a interacciones de dos factores; "
        "los 42 restantes son interacciones de tres o más factores (Montgomery, cap. 8, §8-1). Si se acepta que las de orden superior son despreciables, basta correr una fracción. "
        "Montgomery justifica los fraccionados con tres ideas: el principio de efectos esparcidos, la propiedad de proyección y la experimentación secuencial; su uso principal es el tamizado, "
        "es decir, muchos factores en una etapa temprana para identificar los pocos con efectos grandes y estudiarlos después con más detalle (§8-1). Gutiérrez Pulido y De la Vara llegan a lo "
        "mismo con la tabla de efectos «no ignorables» e «ignorables» y con dos hechos insoslayables: al fraccionar se pierde información y todo efecto estimable tiene al menos un alias "
        "(cap. 8, pp. 260–261).")
    d.p("Una fracción 1/2^{p} se define con //p// generadores. El producto de los generadores y de sus productos forma la relación definidora, con 2^{p} − 1 palabras. Los alias de un efecto "
        "se obtienen multiplicándolo por cada palabra, con la regla de que el cuadrado de cualquier letra es la identidad (Montgomery, cap. 8, §8-2). La resolución es la "
        "longitud de la palabra más corta de la relación definidora: en la resolución III los principales no son alias entre sí pero sí de interacciones dobles; en la IV los principales están "
        "libres de principales y de dobles, pero las dobles son alias entre sí; y en la V los principales y las dobles están libres entre sí y las dobles son alias de interacciones de tres "
        "factores (Montgomery, §8-2, «Resolución del diseño»; Gutiérrez Pulido y De la Vara, cap. 8, p. 265). Todo diseño de resolución IV requiere al menos 2//k// corridas (Montgomery, §8-6). "
        f"El {F22} del artículo es el de la tabla 8.8 de Gutiérrez Pulido y De la Vara (pp. 273–276; //E// = //ABC//, //F// = //BCD//) y el de la Tabla XII(f) del apéndice de Montgomery "
        "(págs. 663–679), con otros rótulos de factores.")
    d.p("Como las fracciones dejan ambigüedades, Montgomery recomienda correr primero una fracción, analizarla y decidir después: si queda un alias sin resolver, se corre la fracción alterna "
        "o un doblez (completo o de un solo factor), y además se hacen corridas de confirmación; sus conclusiones son «tentativas» (Montgomery, cap. 8, §8-2 «Secuencias de diseños factoriales "
        "fraccionados», §8-5 y comentarios finales del capítulo). Gutiérrez Pulido y De la Vara tratan lo mismo como «aclaración de ambigüedades con otra fracción» (cap. 8, pp. 279–285).")
    d.h(2, "3.2 ANÁLISIS SIN RÉPLICAS, DISPERSIÓN Y PUNTOS CENTRALES")
    d.p("Con una sola observación por punto no hay estimación interna del error. Montgomery presenta dos salidas: el principio de efectos esparcidos, que combina los cuadrados medios de las "
        "interacciones de orden alto para estimar el error, y la gráfica de probabilidad normal de los efectos (Daniel), en la que los efectos despreciables caen sobre una recta y los activos se "
        "apartan; la variante seminormal grafica los valores absolutos, y el método de Lenth formaliza la decisión (cap. 6, §6-5). Advierte del riesgo de ajustar el modelo al ruido, de que el "
        "principio de efectos esparcidos falla si una interacción de orden alto es real y de agrupar a ciegas las interacciones de orden alto como error, sino usar primero la gráfica "
        "normal o seminormal (cap. 6, §6-5 y problema 6-20). En un fraccionado, al excluir un efecto se excluyen también todos sus alias (Gutiérrez Pulido y De la Vara, cap. 8, pp. 273–276).")
    d.p("Montgomery distingue además las réplicas reales (corridas independientes, con su propio ajuste de los factores) de las mediciones duplicadas o repetidas dentro de una corrida; con "
        "las segundas se analiza el promedio por corrida y, aparte, ln //s//^{2} (cap. 6, ejemplo 6-5). Los efectos de dispersión se analizan con el estadístico "
        "//F//_{i}^{*} = ln[//S//^{2}(//i//^{+}) / //S//^{2}(//i//^{−})] y con las gráficas de residuos contra cada factor (cap. 6, ejemplo 6-4 y ecuaciones 6-24 y 6-25). Para los factores "
        "cuantitativos, los puntos centrales permiten probar la curvatura y dan una estimación independiente del error (error puro) sin alterar los efectos (cap. 6, §6-6, ecuaciones 6-28 y 6-29).")
    d.h(2, "3.3 COEFICIENTE DE DETERMINACIÓN Y ADECUACIÓN DEL MODELO")
    d.p("Un modelo empírico ajustado a un diseño debe acompañarse de su capacidad explicativa. El coeficiente de determinación y su versión ajustada son (Montgomery, cap. 10, §10-4, ecuaciones 10-26 y 10-27)")
    d.eq(msup(mr("R"), mr("2")) + mr("=1−") + mfrac(mr("SSE"), mr("SST")), 8)
    d.eq(msub(msup(mr("R"), mr("2")), mr("aj", up=True)) + mr("=1−") + mfrac(mpar(mfrac(mr("SSE"), msub(mr("gl"), mr("E")))), mpar(mfrac(mr("SST"), mr("n−1")))), 9)
    d.p("El //R//^{2} siempre aumenta al agregar un término, sea o no significativo, y un valor alto no implica que el modelo sea adecuado ni que prediga bien; el //R//^{2} ajustado penaliza el "
        "tamaño del modelo, y una diferencia considerable entre los dos indica que probablemente se incluyeron términos no significativos (Montgomery, cap. 10, §10-4). El //R//^{2} de predicción, "
        "1 − PRESS/SST, evalúa la capacidad de predecir observaciones nuevas (cap. 10, §10-7.1, ecuaciones 10-48 a 10-51). Montgomery revisa siempre los residuos contra los valores predichos, en "
        "papel de probabilidad normal y contra cada factor, y prueba una transformación cuando hay forma de embudo o falta de normalidad (cap. 6, §6-2 y ejemplos 6-3 y 6-4).")
    d.h(2, "3.4 DISEÑO ROBUSTO")
    d.p("El diseño robusto busca sistemas o procesos insensibles a factores que no se controlan en operación: variables ambientales, tolerancias de los componentes o variables del proceso difíciles "
        "de fijar (Montgomery, §11-7.1, págs. 488–500). Se distinguen factores de control, que se escogen, y factores de ruido, que no se controlan en operación pero sí pueden fijarse durante el "
        "experimento. La clave son las interacciones control × ruido: si no hay ninguna, las rectas de la respuesta contra el ruido son paralelas para todos los niveles del control y «no existe "
        "problema de diseño robusto» (§11-7.1). En el enfoque de Taguchi, los factores de control van en un arreglo interior y los de ruido en uno exterior (arreglo cruzado); Montgomery critica que el "
        "arreglo interior suele ser de resolución III, sin información sobre interacciones entre controles, y que las razones señal/ruido mezclan localización y dispersión (§11-7.1). Gutiérrez "
        "Pulido y De la Vara describen el arreglo cruzado con la media, la desviación estándar y la razón señal/ruido, y citan como alternativa los factoriales que tratan los ruidos como factores "
        "más (cap. 9, pp. 307–309).")
    d.p("Con el enfoque de la superficie de respuesta (§11-7.2) se ajusta un único modelo de respuesta con factores de control //x//, factores de ruido //z// y sus interacciones, en un arreglo "
        "combinado: un solo diseño, factorial o fraccionado, con menos corridas y con la posibilidad de estimar también las interacciones control × control. Si el ruido tiene media 0, varianza "
        "σ_{z}^{2} y covarianzas nulas, la media sale de la parte del modelo que solo contiene controles y la varianza se obtiene por propagación del error. Para un control y un ruido (Montgomery, §11-7.2):")
    d.eq(msub(mr("V"), mr("z")) + mpar(mr("y")) + mr("=") + msup(msub(mr("σ"), mr("z")), mr("2")) + msup(mpar(mr("γ+δ") + mr("x")), mr("2")) + mr("+") + msup(mr("σ"), mr("2")), 10)
    d.p("Esta expresión depende solo de los controles; incluye el coeficiente δ de la interacción control × ruido y es cuadrática en el control. Por eso, identificar y modelar esas interacciones es "
        "la clave del diseño robusto, y la práctica recomendada es preferir los arreglos combinados a los cruzados (§11-7.2 y reglas prácticas con que cierra el §11-7). Cuando hay mediciones repetidas por corrida, "
        "una alternativa es modelar directamente la media y ln //s//^{2} (o //s//) como dos respuestas.")
