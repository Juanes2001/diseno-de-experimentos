"""Contenido del informe, parte 3: capítulos 5 a 8, referencias y anexos."""
from ooxml import para
from docbase import T, F
from contenido_1 import c, F22, PIE_ART


def cap5(d, J):
    d.h(1, "5. FORTALEZAS Y DEFICIENCIAS")
    d.p(f"La {T('t9')} condensa, por aspecto, lo que el artículo hace bien y lo que no, según el análisis del capítulo 4.")
    filas = [
        ["Planeación", "Procedimiento formal de Coleman y Montgomery, con hojas guía; tablas de factores de control, constantes y perturbadores.",
         "La distinción entre factores no se convierte en diseño: los perturbadores solo se vigilan y no se separa control de ruido (secciones 4.1 y 4.3)."],
        ["Diseño", "Economía: 16 corridas para seis factores; resolución IV adecuada como tamizado; reconoce el alias SP = WD.",
         "Justifica la resolución IV con un propósito que no cumple (estimar dobles); sin generadores ni matriz; errata «SC=PW=MD»; el alias principal queda sin resolver (4.1 y 4.5)."],
        ["Variable respuesta", "No confunde las repeticiones con réplicas; transforma la respuesta cuando lo cree necesario.",
         "Índice compuesto que mezcla localización y dispersión; ecuación 4 mal escrita; un solo eje; sin unidades; sistema de medición sin estudiar (4.2)."],
        ["Factores y niveles", "Factores tomados de la literatura, con efecto previsto; límites reconocidos al final.",
         "Niveles moderados (carga hasta el 28 % de la capacidad); previsión fallida para la carga; sin puntos centrales (4.3 y 4.4)."],
        ["Plan y ejecución", "Limitaciones declaradas (35 repeticiones en lugar de 500, un solo eje, tiempo).",
         "Sin confirmación ni segunda etapa; aleatorización dudosa con factores difíciles de cambiar; calentamiento sin control (4.5 y 4.6)."],
        ["Análisis de datos", "Reconoce que sin réplicas no hay error; usa la gráfica de Daniel y agrupa efectos; reporta SS, DF, MS, F y P.",
         "No reproducible (sin datos ni gráfica); agrupación sin criterio; efectos marginales; sin R² ni R² ajustado; coeficientes en proporción 1 a 4; ecuación 7 sin jerarquía (4.7)."],
        ["Validación de supuestos", "Advierte que la exactitud no es normal y transforma la respuesta.",
         "Solo se afirma; sin gráficas ni pruebas; varianza e independencia no se muestran (4.8)."],
        ["Conclusiones", "Reconoce que algunos factores no afectaron las respuestas y propone mejoras concretas.",
         "«La mayoría» significativa y repetibilidad «confirmada» sin una cifra que lo respalde (4.9)."],
        ["Valor pedagógico", "Experiencia completa de planeación, montaje, ejecución y análisis, valorada por los estudiantes.",
         "Como ejemplo de aplicación debe leerse con las salvedades de este informe."],
    ]
    d.tabla("t9", "Fortalezas y deficiencias del artículo por aspecto", ["Aspecto", "Fortaleza", "Deficiencia"], filas, [1500, 3400, 3938],
            fuente="elaboración propia a partir del capítulo 4.")


def cap6(d, J):
    B, A = J["disenos"]["opcion_B"], J["disenos"]["opcion_A"]
    d.h(1, "6. PROPUESTA: CÓMO DEBIÓ PLANTEARSE")
    d.h(2, "6.1 CLASIFICACIÓN DE LOS FACTORES")
    d.p(f"El punto de partida es distinguir lo que escoge quien programa el robot de lo que le impone la aplicación (Montgomery, §11-7.1). La {T('t10')} propone la clasificación.")
    d.tabla("t10", "Clasificación propuesta de los factores",
            ["Factor", "Niveles del artículo", "Clasificación", "Razón"],
            [["Velocidad (S)", "500; 2000 mm/s", "Control", "La escoge quien programa el robot."],
             ["Tipo de movimiento (M)", "Articular; lineal", "Control", "Se escoge al programar."],
             ["Desaceleración (D)", "Lenta; sin desaceleración", "Control", "Se escoge al programar."],
             ["Puntos intermedios (I)", "0; 20", "Control", "Se escogen al programar la trayectoria."],
             ["Carga útil (P)", "0; 4,54 kg", "Ruido", "La impone la aplicación; se puede fijar durante el experimento."],
             ["Ubicación en el volumen de trabajo (W)", "2 puntos", "Ruido", "La impone la aplicación; se puede fijar durante el experimento."],
             ["Estado térmico (frío o caliente)", "No considerado", "Ruido (opcional)", "El calentamiento afecta al robot; se puede fijar en el experimento."],
             ["Operador, fricción, estabilidad del comparador", "No considerados", "Perturbadores no fijables", "No se pueden fijar; se vigilan y quedan en el error."]],
            [2400, 1700, 1700, 3038], fuente="elaboración propia a partir de las Tablas 1 a 3 de Şirinterlikçi et al. (2009), pp. 4 y 5.", sz=18)
    d.h(2, "6.2 OPCIÓN A: ARREGLO CRUZADO")
    d.p(f"Un arreglo interno {'2^{4−1}_{IV}'} con Id = SMDI en los cuatro factores de control (8 corridas) cruzado con un arreglo externo 2^{{2}} en //P// y //W// (4 corridas): 8 × 4 = {A['corridas']} corridas. "
        "Por cada combinación de control se calculan la media y ln //s//^{2} de la respuesta a través de las cuatro condiciones de ruido. Es el arreglo cruzado descrito por Gutiérrez Pulido y De la Vara "
        "(cap. 9, pp. 307–309). Con él las 8 interacciones control × ruido quedan libres, pero las seis interacciones dobles entre controles quedan en tres cadenas de a dos (SM = DI, SD = MI, SI = MD). "
        "Montgomery prefiere el arreglo combinado porque necesita menos corridas y permite estimar también las interacciones entre controles (§11-7.2).")
    d.h(2, "6.3 OPCIÓN B (RECOMENDADA): ARREGLO COMBINADO")
    d.p(f"Un {'2^{6−1}'} de resolución VI con Id = SPWMDI y {B['corridas']} corridas, con controles y ruidos en un solo diseño (Montgomery, §11-7.2; Tabla XII(g) del apéndice). Los efectos principales y "
        f"**todas** las interacciones dobles (15) quedan libres entre sí, incluidas las {B['n_control_x_ruido']} control × ruido, que son las que permiten robustecer: //S//×//P//, //S//×//W//, //M//×//P//, //M//×//W//, "
        "//D//×//P//, //D//×//W//, //I//×//P// e //I//×//W//. Con ese diseño se ajusta un modelo de respuesta con controles, ruidos y sus interacciones, y de él se derivan el modelo de la media y el de la "
        "varianza (Montgomery, §11-7.2). Con 16 corridas no es posible dejar libres las 8 interacciones control × ruido: un 2^{6−2} de resolución IV solo tiene 7 cadenas de dobles. "
        f"Los {B['gl_triples']} grados de libertad restantes corresponden a cadenas de interacciones de tres factores, que se pueden agrupar como error con un criterio declarado de antemano y verificado con la gráfica seminormal. "
        "Se recomiendan además puntos centrales en //S// y //P//, que son continuos, repetidos en algunas combinaciones de los factores discretos (Montgomery, cap. 6, §6-6, recomendación 5).")
    d.h(2, "6.4 RESPUESTAS, ANÁLISIS Y COSTO")
    d.bullets([
        "//Respuestas.// El sesgo x̄ − //x//_{c} y ln //s// de cada corrida, en lugar del índice compuesto //R//_{P}.",
        "//Análisis.// Efectos y alias; gráfica seminormal; análisis de varianza con //R//^{2} y //R//^{2} ajustado; residuos con gráfica y prueba para normalidad, varianza constante e independencia "
        "(incluido el orden de corrida); y corridas de confirmación.",
        f"//Costo.// {B['corridas']} corridas duplican las 560 lecturas del artículo si se mantienen 35 repeticiones: {B['lecturas_con_35']} lecturas. Es el precio de poder responder la pregunta de robustez.",
    ])
    d.p(f"La {T('t11')} compara el diseño del artículo con las dos opciones.")
    d.tabla("t11", "Diseño del artículo frente a la propuesta",
            ["Aspecto", "Diseño del artículo", "Opción A: cruzado", "Opción B: combinado (recomendada)"],
            [["Diseño", f"{F22}, Id = SPWD = SMDI = PWMI", "2^{4−1}_{IV} × 2^{2}", "2^{6−1}_{VI}, Id = SPWMDI"],
             ["Corridas", "16", "32", "32"],
             ["Lecturas con 35 repeticiones", "560", "1120", "1120"],
             ["Clasificación de factores", "Seis «de control»; el ruido solo se vigila", "Control: S, M, D, I; ruido: P, W", "Control: S, M, D, I; ruido: P, W"],
             ["Interacciones control × ruido", "Confundidas: 15 dobles en 7 cadenas", "Las 8 libres", "Las 8 libres"],
             ["Interacciones control × control", "En cadenas con otras dobles", "3 cadenas de a dos; ninguna libre", "Las 6 libres"],
             ["Respuestas", "Índice compuesto //R//_{P}", "Sesgo y ln //s//; media y ln //s//^{2} a través del ruido", "Sesgo y ln //s//; modelo de respuesta, de media y de varianza"],
             ["Error", "Efectos agrupados después de mirar la gráfica", "Efectos de orden alto agrupados con criterio declarado", "Cadenas de tres factores con criterio declarado; puntos centrales"],
             ["Supuestos", "Afirmados, no mostrados", "Mostrados", "Mostrados"],
             ["Confirmación", "No", "Corridas de confirmación", "Corridas de confirmación"]],
            [1800, 2300, 2300, 2438], sz=18,
            fuente="elaboración propia; propiedades de alias verificadas con el script del anexo B.")


def cap7(d, J):
    d.h(1, "7. CONCLUSIONES")
    d.numbered([
        f"//Diseño.// El {F22} es una elección razonable y económica como tamizado de seis factores, pero el artículo lo justifica con una propiedad que no tiene: en resolución IV las interacciones dobles "
        "se confunden entre sí (15 dobles en 7 cadenas). No se publican generadores, relación definidora ni matriz; los deducidos son Id = SPWD = SMDI = PWMI, y la fila «SC = PW = MD» de la Tabla 5 es una errata de SD = PW = MI.",
        "//Respuesta y factores.// La repetibilidad es una medida de variabilidad y, con tantos factores de ruido reconocidos por los propios autores, el estudio debió plantearse como un problema de diseño "
        "robusto, con factores de control (//S//, //M//, //D//, //I//) y de ruido (//P//, //W//). El índice //R//_{P} = l̄ + 3//S//_{l} mezcla localización y dispersión y desperdicia las 35 lecturas por corrida, "
        "que permitían analizar por separado el sesgo y la dispersión.",
        "//Niveles, plan y ejecución.// Los niveles son moderados (la carga llegó al 28 % de la capacidad); no hay puntos centrales, corridas de confirmación ni segunda etapa para deshacer el alias SP = WD; y la "
        "aleatorización es dudosa con factores difíciles de cambiar.",
        "//Análisis.// El análisis no es reproducible (sin datos ni gráfica de Daniel), agrupa efectos sin criterio declarado y presenta como significativos efectos marginales entre 15 examinados: con ajuste de Bonferroni "
        "solo sobrevive //M// en la exactitud. No reporta //R//^{2} ni //R//^{2} ajustado; recalculados, son 69,59 % y 64,92 % para la ecuación 6, y 44,56 % y 36,03 % para la ecuación 7. El modelo de la Tabla 5 ni siquiera "
        "es significativo en conjunto (//F//_{0} = 2,691; //P// = 0,094).",
        "//Consistencia.// Los coeficientes de las ecuaciones 6 y 7 son la cuarta parte de los que implican las sumas de cuadrados de las Tablas 4 y 5 (razones 4,00; 3,99; 4,00; 4,01); la ecuación 4 está mal escrita; "
        "la ecuación 7 viola la jerarquía; y no se dan unidades.",
        "//Supuestos.// La normalidad solo se afirma; la varianza constante no se menciona; la gráfica de residuos contra el orden de corrida, anunciada para detectar el calentamiento, nunca se muestra. El lector no puede "
        "verificar nada.",
        "//Conclusiones de los autores.// «La mayoría de los factores esperados resultaron significativos» no se sostiene (dos de seis en exactitud, uno de seis en repetibilidad), y «se confirmó la repetibilidad del "
        "fabricante» no tiene una cifra de respaldo, pues no se reporta ningún //R//_{P}.",
        "//Tesis.// El estudio es valioso como experiencia de laboratorio y tiene aciertos reales (planeación formal, economía, tratamiento correcto de la falta de réplicas), pero está mal planteado y mal sustentado desde la "
        "teoría del diseño de experimentos: el enfoque debió ser de diseño robusto y no un fraccionado de tamizado tomado como análisis final, y la verificación de supuestos, los coeficientes de determinación y la "
        "estructura de alias presentan las fallas descritas. Un arreglo combinado 2^{6−1} de resolución VI con 32 corridas habría respondido la pregunta útil.",
    ])


def cap8(d, J):
    d.h(1, "8. RECOMENDACIONES")
    d.h(2, "8.1 PARA QUIEN REPITA EL ESTUDIO")
    d.numbered([
        "Plantear el problema como diseño robusto: separar factores de control (//S//, //M//, //D//, //I//) y de ruido (//P//, //W// y, si es posible, el estado térmico) y estimar las interacciones control × ruido, "
        "con un arreglo combinado 2^{6−1} de resolución VI (opción B del capítulo 6).",
        "Analizar por separado el sesgo (x̄ − //x//_{c}) y la dispersión (ln //s//) de cada corrida, en lugar del índice compuesto //R//_{P}; con unidades y con la base del logaritmo declarada.",
        "Subir el nivel alto de la carga y de la velocidad hacia los límites de especificación y agregar puntos centrales en //S// y //P//, para probar curvatura y estimar el error puro.",
        "Hacer un estudio del sistema de medición del comparador, o usar un sistema de mayor resolución, antes de interpretar efectos del orden de 0,02.",
        "Declarar cómo se aleatorizó el orden de corrida; si //P// y //W// son difíciles de cambiar, usar un diseño de parcelas divididas y su análisis correspondiente.",
        "Correr, como segunda etapa, la fracción complementaria o un doblez para deshacer el alias SP = WD, y corridas de confirmación.",
    ])
    d.h(2, "8.2 PARA QUIEN USE EL ARTÍCULO COMO EJEMPLO")
    d.numbered([
        "Publicar los 16 datos, la matriz de diseño y el orden de corrida, y declarar los generadores y la relación definidora.",
        "Mostrar la gráfica de Daniel, la tabla de efectos con signo y el criterio de agrupación de efectos en el error.",
        "Mostrar los supuestos: gráfica de probabilidad normal de los residuos con una prueba, residuos contra predichos y contra cada factor, y residuos contra el orden de corrida.",
        "Reportar //R//^{2}, //R//^{2} ajustado y, si hay datos, //R//^{2} de predicción para los modelos que se presentan como ecuaciones empíricas.",
        "Presentar con cuidado los efectos marginales entre muchos examinados, y explicitar la advertencia de multiplicidad.",
        "Corregir la ecuación 4, la fila «SC=PW=MD» de la Tabla 5 y la proporción entre los coeficientes y las sumas de cuadrados, o aclarar la codificación de las variables.",
    ])


REFS = [
    "ANSI/RIA R15.05-1-1990 (R1999). //American National Standard for Industrial Robots and Robot Systems - Point-to-Point and Static Performance Characteristics - Evaluation//. American National Standards Institute, 1990. Citado por Şirinterlikçi et al. (2009), referencia 14.",
    "BRETHE, J.-F.; VASSELIN, E.; LEFEBVRE, D. y DAKYO, B. Determination of the repeatability of a Kuka robot using the stochastic ellipsoid approach. En: //Proceedings of the 2005 IEEE International Conference on Robotics and Automation//. 2005; p. 4339-4344. Citado por Şirinterlikçi et al. (2009), referencia 6.",
    "COLEMAN, D. E. y MONTGOMERY, D. C. A systematic approach to planning for a designed industrial experiment. En: //Technometrics//. Vol. 35, no. 1 (1993); p. 1-12. Citado por Şirinterlikçi et al. (2009), referencia 1.",
    "DANIEL, C. //Application of Statistics to Industrial Experimentation//. John Wiley and Sons, 1976. Citado por Şirinterlikçi et al. (2009), referencia 15.",
    "GOSWAMI, A.; QUAID, A. y PESHKIN, M. Complete parameter identification of a robot from partial pose information. En: //Proceedings of the 1993 IEEE International Conference on Robotics and Automation//. Vol. 1 (1993); p. 168-173. Citado por Şirinterlikçi et al. (2009), referencia 5.",
    "GUTIÉRREZ PULIDO, Humberto y DE LA VARA SALAZAR, Román. //Análisis y diseño de experimentos//. 2 ed. México: McGraw-Hill, 2008. Capítulos 8 y 9.",
    "ISO 9283. //Manipulating industrial robots. Performance criteria and related test methods//. Geneva: ISO, 1998. Citado por Şirinterlikçi et al. (2009), referencia 13.",
    "MEHREZ, A.; HU, M. y OFFODILE, O. F. Multivariate economic analysis of robot performance repeatability and accuracy. En: //Journal of Manufacturing Systems//. Vol. 15, no. 4 (1996); p. 215-226. Citado por Şirinterlikçi et al. (2009), referencia 8.",
    "MONTGOMERY, Douglas C. //Diseño y análisis de experimentos//. 2 ed. México: Limusa Wiley, 2004. Capítulos 6, 8, 10, 11 y 13.",
    "MONTGOMERY, Douglas C. //Design and Analysis of Experiments//. 6 ed. Wiley, 2005. Citado por Şirinterlikçi et al. (2009), referencia 16.",
    "RIEMER, R. y EDAN, Y. Evaluation of influence of target location on robot repeatability. En: //Robotica//. Vol. 18, no. 4 (2000); p. 443-449. Citado por Şirinterlikçi et al. (2009), referencia 7.",
    "ŞİRİNTERLİKÇİ, Arif; TİRYAKİOĞLU, Murat; BIRD, Adam; HARRIS, Amie y KWEDER, Kevin. Repeatability and accuracy of an industrial robot: Laboratory experience for a design of experiments course. En: //The Technology Interface Journal//. Robert Morris University. Vol. 9, no. 2 (Spring 2009). ISSN 1523-9926. Sin DOI. Dirección impresa en el artículo: http://technologyinterface.nmsu.edu/Spring09/",
]


def referencias(d, J):
    d.h(1, "REFERENCIAS")
    for r in REFS:
        d.p(r, style="Referencia")


def anexos(d, J):
    R = J["recalculo"]
    ex, rp = R["exactitud"], R["repetibilidad"]
    e6, e7 = ex["modelo_ec6"], rp["modelo_ec7"]
    d.h(1, "ANEXOS")
    d.h(2, "ANEXO A. RECÁLCULOS A PARTIR DE LAS TABLAS 4 Y 5")
    d.p("Todas las cifras de este anexo son elaboración propia a partir de las sumas de cuadrados publicadas por Şirinterlikçi et al. (2009), pp. 7 y 8; el artículo no publica los datos. "
        "Con 16 corridas, |efecto| = √SS / 2 y el coeficiente implicado es √SS / 4; el porcentaje es SS / SST; //F//_{0} = SS / MSE, con el MSE de la tabla (error agrupado). //R//^{2} = 1 − SSE / SST y "
        "//R//^{2} ajustado = 1 − (SSE / gl_{E}) / (SST / 15). La " + T('t12') + " corresponde a la Tabla 4 del artículo (exactitud) y la " + T('t13') + " a su Tabla 5 (repetibilidad).")

    def filas(tb, nombre_art=None):
        rows = []
        for r in tb["terminos"]:
            t = r["termino"]
            if t == "SC=PW=MD":
                t = "SD=PW=MI (el artículo escribe SC=PW=MD)"
            rows.append([t, c(r["SS"], 5 if tb["SST"] < 1 else 3), c(r["F0"], 3), c(r["P"], 4), c(r["efecto_abs"], 4), c(r["coef_implicado"], 4), c(r["pct_sst"])])
        return rows
    rows = filas(ex)
    rows.append(["Error agrupado", f"{c(ex['error_SS'], 3)} ({ex['error_gl']} gl)", "", "", "", "", c(R['pct_error_agrupado']['exactitud'])])
    rows.append(["Total", c(ex["SST"], 3) + " (15 gl)", "", "", "", "", "100,00"])
    d.tabla("t12", "Recálculo a partir de la Tabla 4 del artículo (exactitud, respuesta transformada)",
            ["Término", "SS", "F_{0}", "P", "|Efecto|", "Coeficiente implicado", "% de la SST"], rows, [1500, 1500, 900, 900, 1000, 1500, 1100],
            ["left", "right", "right", "right", "right", "right", "right"], sz=18,
            fuente="elaboración propia a partir de la Tabla 4 de Şirinterlikçi et al. (2009), p. 7. Error agrupado: MSE = 0,3388 con 9 gl.")
    rows = filas(rp)
    rows.append(["Error agrupado", f"{c(rp['error_SS'], 5)} ({rp['error_gl']} gl)", "", "", "", "", c(R['pct_error_agrupado']['repetibilidad'])])
    rows.append(["Total", c(rp["SST"], 5) + " (15 gl)", "", "", "", "", "100,00"])
    d.tabla("t13", "Recálculo a partir de la Tabla 5 del artículo (repetibilidad)",
            ["Término", "SS", "F_{0}", "P", "|Efecto|", "Coeficiente implicado", "% de la SST"], rows, [1900, 1500, 800, 800, 900, 1700, 1100],
            ["left", "right", "right", "right", "right", "right", "right"], sz=18,
            fuente="elaboración propia a partir de la Tabla 5 de Şirinterlikçi et al. (2009), p. 8. Error agrupado: MSE = 0,01813 con 8 gl.")
    d.p(f"Las sumas cuadran en ambas tablas: términos más error igual a la suma total (9,156 + 3,049 = 12,205; 0,34152 + 0,14502 = 0,48654), lo que confirma la transcripción. La {T('t14')} detalla los modelos reducidos "
        "de las ecuaciones 6 y 7, en los que el resto de la SST pasa al error con 13 grados de libertad.")
    d.tabla("t14", "Modelos reducidos de las ecuaciones 6 y 7",
            ["Estadístico", "Ecuación 6 (exactitud: S, M)", "Ecuación 7 (repetibilidad: M, SP=WD)"],
            [["SS del modelo", c(e6["SS_modelo"], 3), c(e7["SS_modelo"], 5)],
             ["SSE (13 gl)", c(e6["SSE"], 3), c(e7["SSE"], 5)],
             ["MSE", c(e6["MSE"], 5), c(e7["MSE"], 5)],
             ["S (raíz del MSE)", c(e6["S"], 4), c(e7["S"], 4)],
             ["R² (%)", c(e6["R2"]), c(e7["R2"])],
             ["R² ajustado (%)", c(e6["R2_ajust"]), c(e7["R2_ajust"])],
             ["F_{0} de cada término (P)", f"S: {c(e6['F0_S'], 3)} ({c(e6['P_S'], 4)}); M: {c(e6['F0_M'], 3)} ({c(e6['P_M'], 4)})",
              f"M: {c(e7['F0_M'], 3)} ({c(e7['P_M'], 4)}); SP=WD: {c(e7['F0_SP=WD'], 3)} ({c(e7['P_SP=WD'], 4)})"],
             ["F_{0} del modelo (P)", f"{c(e6['F0_modelo'], 3)} ({c(e6['P_modelo'], 5)})", f"{c(e7['F0_modelo'], 3)} ({c(e7['P_modelo'], 4)})"]],
            [2600, 3100, 3138], ["left", "right", "right"], sz=18,
            fuente="elaboración propia a partir de las Tablas 4 y 5 de Şirinterlikçi et al. (2009), pp. 7 y 8.")
    d.h(2, "ANEXO B. REPRODUCIBILIDAD")
    d.p("Todo el informe se genera desde el repositorio del equipo con scripts en Python; ninguno usa datos del artículo, porque no los publica. Los archivos están en //scripts/tema-06/informe-caso/// "
        "y los resultados en //exposicion-tema-06/informe-caso/// (documento Word, PDF de revisión, figuras y el archivo //datos/recalculo_caso_robot.json//).")
    d.bullets([
        "//recalculo_caso_robot.py//: transcribe las Tablas 4 y 5 del artículo, recalcula |efecto|, coeficientes implicados, porcentajes de la SST, //R//^{2}, //R//^{2} ajustado, //F//_{0} y //P// con scipy, y verifica por álgebra "
        "de columnas la estructura de alias deducida (relación definidora, resolución y siete cadenas de dobles) y las propiedades de las opciones A y B.",
        "//figuras_caso_robot.py//: genera las figuras 1 a 3 a partir del JSON.",
        "//generar_informe_caso.py//: escribe el documento Word (OOXML con la biblioteca estándar) leyendo el JSON; los números del texto y de las tablas salen de allí.",
        "//verifica_informe.py//: compara las cifras del documento con el JSON y las Tablas 4 y 5 transcritas con el texto del PDF del artículo.",
        "//build.sh//: encadena los pasos, convierte el documento a PDF con LibreOffice y recalcula la numeración de páginas del contenido y de las listas.",
    ])
    d.p("Para regenerarlo: //bash scripts/tema-06/informe-caso/build.sh// desde la raíz del repositorio.")
