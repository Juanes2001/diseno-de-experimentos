"""Presentación corta (11 diapositivas) para la asesoría de avance del 5 de diciembre de 2026.

Enfoque (reenfocada el 4 dic 2026): es un avance y NO muestra ningún resultado numérico del experimento
(medias, desviaciones, estadísticos, valores P, razones, GDD requerido); los resultados se reservan para la
exposición final del 12 de diciembre. Solo se muestran parámetros del plan (corrientes, n, α, δ, fechas) y los
valores de fábrica como referencia τ0 de las hipótesis. El núcleo nuevo es la próxima medida: estimar el
ensanchamiento esperado por la dispersión acumulada del camino óptico.

Uso: .venv/bin/python render_asesoria_pptx.py [salida.pptx] [carpeta_figuras] [analisis_medicion.json]
El JSON de analiza_medicion.py solo se usa para dibujar UNA traza cruda de ejemplo (posición y potencia
normalizada) y para leer parámetros del plan. El esquema del autocorrelador se reutiliza de figuras_informe.py.
"""
import base64
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from pptx.dml.color import RGBColor  # noqa: E402
from pptx.enum.shapes import MSO_SHAPE  # noqa: E402
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
sys.path.insert(0, AQUI)
import render_pptx as rp  # noqa: E402
from render_pptx import (BODY, GRAY_T, HEAD, INK, LIGHT, MUTED, MX, RED, RED_T, TOP, VIOLET,  # noqa: E402
                         VIOLET_L, VIO_T, WHITE, Deck, arrow, equation, image, rect, table, text)

rp.FOOT = "Asesoría de avance · Diseño de Experimentos Avanzados · UNAL 2026-II"
PALE = RGBColor(0xC9, 0xD1, 0xDE)
GREEN = RGBColor(0x1B, 0x8A, 0x5A)
GREEN_T = RGBColor(0xE6, 0xF4, 0xEC)
SALIDA = os.path.join(RAIZ, "trabajo-practico", "asesoria-05-dic", "Asesoria_Avance_Trabajo_Practico.pptx")
FIGDIR = os.path.join(RAIZ, "trabajo-practico", "asesoria-05-dic", "figuras")
JSON_MED = os.path.join(RAIZ, "trabajo-practico", "informe-final", "analisis_medicion.json")
CUR = {"I1": "5 A", "I2": "6 A", "I3": "7 A"}
TAU0 = {"I1": 107, "I2": 76, "I3": 54}  # hoja de pruebas de fábrica, tabla 5: solo referencia de las hipótesis


def chip(slide, x, y, w, h, title, body, fill=GRAY_T, color=VIOLET, size=14, tsize=15):
    rect(slide, x, y, w, h, fill)
    text(slide, x + 0.2, y + 0.12, w - 0.4, 0.4, title, tsize, color, HEAD)
    text(slide, x + 0.2, y + 0.55, w - 0.4, h - 0.65, body, size, INK)


def paso(slide, x, y, n_, titulo, cuerpo, color=VIOLET, w=11.0, tsize=17, size=14.5, h=0.8):
    rect(slide, x, y + 0.05, 0.5, 0.5, color, shape=MSO_SHAPE.OVAL)
    text(slide, x, y + 0.05, 0.5, 0.5, str(n_), 15, WHITE, HEAD, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    text(slide, x + 0.7, y, w - 0.7, 0.35, titulo, tsize, color, HEAD)
    if cuerpo:
        text(slide, x + 0.7, y + 0.36, w - 0.7, h - 0.36, cuerpo, size, INK)


# ------------------------------------------------------------------ figuras
def figura_esquema(path):
    """Esquema del autocorrelador de figuras_informe.py (devuelve base64: se guarda como PNG)."""
    import figuras_informe as FI
    uri = FI.esquema_autocorrelador()
    open(path, "wb").write(base64.b64decode(uri.split(",", 1)[1]))


def figura_pulso(path):
    """Pulso sech² genérico, sin ejes ni cifras, solo decorativo para la portada."""
    t = np.linspace(-4, 4, 400)
    y = 1 / np.cosh(t) ** 2
    fig, ax = plt.subplots(figsize=(5.9, 3.6))
    ax.fill_between(t, y, color="#5B3FD9", alpha=0.25)
    ax.plot(t, y, color="#A99BFF", lw=4)
    ax.axis("off")
    fig.patch.set_alpha(0)
    fig.savefig(path, dpi=200, transparent=True, bbox_inches="tight")
    plt.close(fig)


def figura_traza_cruda(path, tr):
    """UNA traza cruda: posición de la platina (µm) y potencia normalizada. Sin ajuste, sin ancho, sin eje en fs."""
    plt.rcParams.update({"font.family": ["DejaVu Sans"], "axes.spines.top": False, "axes.spines.right": False})
    x = np.array(tr["x"], dtype=float)
    y = np.array(tr["y"], dtype=float)
    y = y / y.max()
    fig, ax = plt.subplots(figsize=(6.3, 4.3))
    ax.plot(x, y, "o", ms=8, color="#5B3FD9", mec="white", mew=0.9)
    ax.set_xlabel("Posición de la platina (µm)", fontsize=13)
    ax.set_ylabel("Potencia del segundo armónico (normalizada)", fontsize=12)
    ax.tick_params(labelsize=12)
    ax.set_ylim(-0.05, 1.1)
    ax.grid(color="#E1E0D9", lw=0.6)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(path, dpi=200, facecolor="white")
    plt.close(fig)


# ------------------------------------------------------------------ presentación
def build(out, figdir, json_path):
    A = json.load(open(json_path))
    K = A["constantes"]
    alfa, delta = K["alfa"], K["delta"]
    dias = A["dias"]
    ntot = sum(d["n_trazas"] for d in dias.values())
    n = dias["I1"]["n_trazas"]
    tr = dias["I2"]["trazas"][1]          # una traza cualquiera como ejemplo de estructura del dato
    nlect = len(tr["x"])
    xs = tr["x"]
    paso_um = int(round(xs[1] - xs[0]))
    assert (ntot, n, nlect, paso_um, int(xs[-1])) == (27, 9, 22, 10, 210), "parámetros del plan distintos de los esperados"
    assert (alfa, delta) == (0.05, 10)

    os.makedirs(figdir, exist_ok=True)
    rp.icono(os.path.join(figdir, "icono.png"))
    figura_esquema(os.path.join(figdir, "esquema_autocorrelador.png"))
    figura_pulso(os.path.join(figdir, "pulso_portada.png"))
    figura_traza_cruda(os.path.join(figdir, "traza_cruda.png"), tr)
    d = Deck(figdir)
    F = d.fig

    # 1 · Portada ---------------------------------------------------------------------------------
    s = d.dark("Buenos días, profesora. Hoy queremos mostrarle en qué va nuestro trabajo práctico: qué diseño usamos, qué "
               "hicimos, cómo tomamos los datos, qué análisis tenemos planeado y, sobre todo, la medida que vamos a "
               "hacer esta semana. Es una asesoría de avance, así que no vamos a mostrar resultados: los dejamos para "
               "la exposición final del 12 de diciembre. Al final tenemos tres preguntas para usted.")
    image(s, F("pulso_portada"), 7.3, 1.6, w=5.5)
    text(s, MX, 0.9, 7.0, 0.4, "DISEÑO DE EXPERIMENTOS AVANZADOS · TRABAJO PRÁCTICO", 13, VIOLET_L, HEAD)
    text(s, MX, 1.4, 6.3, 1.7, "Asesoría de avance", 44, WHITE, HEAD, line_spacing=0.95)
    text(s, MX, 3.1, 6.3, 2.0, "Verificación del ancho de pulso de un láser de femtosegundos con un autocorrelador "
         "de intensidad: comparación simple frente a la hoja de pruebas de fábrica.", 18, PALE, LIGHT)
    text(s, MX, 5.45, 7.0, 0.9, ["Juan Esteban Rodríguez Ochoa · Sebastián Zapata Henao",
                                 "Profesora: Faviana Gutiérrez Rôa"], 15, WHITE, BODY, space=4)
    text(s, MX, 6.45, 8.0, 0.4, "Universidad Nacional de Colombia · Sede Medellín · 5 de diciembre de 2026", 13,
         RGBColor(0x9A, 0xA4, 0xB5), BODY)

    # 2 · De qué se trata -------------------------------------------------------------------------
    s = d.content("1 · El proyecto", "¿De qué se trata el proyecto?",
                  "Un resumen muy corto. El láser es un Calmar Carmel, de pulsos de femtosegundos. Cuando el fabricante lo "
                  "entregó, midió el ancho de sus pulsos a cada corriente de bombeo y lo dejó en una hoja de pruebas. "
                  "En el laboratorio montamos un autocorrelador de intensidad, que es el instrumento que permite medir un "
                  "pulso tan corto, y nos preguntamos algo sencillo: lo que medimos nosotros, ¿concuerda con lo que dice "
                  "la hoja de fábrica? Es una verificación, no un estudio de factores. Eso decide el diseño, que "
                  "explicamos en la siguiente diapositiva.",
                  "Hoja de pruebas de fábrica del equipo")
    rect(s, MX, TOP, 12.13, 1.4, RED_T)
    text(s, MX + 0.4, TOP, 11.3, 1.4, "¿Lo que mide nuestro autocorrelador **concuerda** con la hoja de fábrica del láser?",
         24, INK, anchor=MSO_ANCHOR.MIDDLE)
    cs = [("El láser", "Calmar Carmel CFL-05RFF, de pulsos de femtosegundos."),
          ("La referencia", "El fabricante reporta el ancho de pulso a cada corriente de bombeo."),
          ("El instrumento", "Un autocorrelador de intensidad, montado en el laboratorio.")]
    for i, (t_, b_) in enumerate(cs):
        chip(s, MX + i * 4.1, TOP + 1.8, 3.93, 2.2, t_, b_, VIO_T if i != 1 else GRAY_T, VIOLET, size=17, tsize=19)

    # 3 · Diseño ----------------------------------------------------------------------------------
    s = d.content("2 · Diseño", "¿Qué diseño se usó?",
                  "Usamos el diseño de comparación simple, en el caso de una muestra contra un valor de referencia, del "
                  "capítulo 2 de Montgomery. Como cada corriente tiene su propio valor de fábrica, hacemos una prueba por "
                  "corriente. La hipótesis nula dice que la media del ancho de pulso es igual al valor de fábrica y la "
                  "alternativa dice que es distinta, a dos colas. Fijamos α en 0,05 y la diferencia que nos importa "
                  "detectar, δ, en 10 femtosegundos; con un piloto y la curva de operación característica salieron nueve "
                  "trazas por corriente. Los factores del montaje, como el paso de la platina o el sentido del barrido, "
                  "se mantuvieron como condiciones fijas. Los valores de fábrica los usamos solo como τ cero de las "
                  "hipótesis.",
                  "Montgomery (2004), cap. 2")
    table(s, MX, TOP, 6.6, [["Corriente", "H₀", "H_{A}"]] +
          [[CUR[c], f"μ = {TAU0[c]} fs", f"μ ≠ {TAU0[c]} fs"] for c in TAU0], [1.8, 2.4, 2.4], 17, row_h=0.6)
    text(s, MX, TOP + 2.6, 6.6, 0.8, "Una prueba por corriente · dos colas · τ₀ = valor de la hoja de fábrica.", 15, MUTED)
    chip(s, MX, TOP + 3.3, 6.6, 1.5, "Condiciones fijas",
         "Los factores del montaje (paso de la platina, sentido del barrido, programa de análisis) se mantuvieron fijos.",
         VIO_T, VIOLET, size=14)
    rp.stat(s, 7.8, TOP - 0.1, 2.3, "α = 0,05", "nivel de significancia", VIOLET, 30)
    rp.stat(s, 10.4, TOP - 0.1, 2.3, f"δ = {int(delta)} fs", "diferencia que importa detectar", RED, 30)
    rp.stat(s, 7.8, TOP + 1.65, 2.3, f"n = {n}", "trazas por corriente", INK, 30)
    rp.stat(s, 10.4, TOP + 1.65, 2.3, "3 pruebas", "una por corriente: 5, 6 y 7 A", GREEN, 30)
    chip(s, 7.8, TOP + 3.3, 4.93, 1.5, "Comparación simple", "Caso de una muestra contra un valor de referencia (Montgomery, cap. 2).",
         GRAY_T, INK, size=14)

    # 4 · Qué se hizo -----------------------------------------------------------------------------
    s = d.content("3 · Línea de tiempo", "¿Qué se hizo?",
                  "Este es el recorrido hasta hoy. Primero definimos el problema, el 17 de octubre. Después montamos y "
                  "alineamos el autocorrelador en el laboratorio. El 24 de octubre hicimos una prueba piloto con la que "
                  "calculamos el número de réplicas. La medición definitiva se hizo en tres días, una corriente por día: "
                  "el 27, el 28 y el 31 de octubre. Por último, digitamos los datos en los libros de Excel y los "
                  "revisamos; en esa revisión corregimos una lectura mal digitada, que comentamos en las dificultades.",
                  "Bitácora del trabajo práctico")
    hitos = [("17 oct", "Definición del problema", "Verificar el instrumento contra la hoja de fábrica."),
             ("Montaje", "Montaje y alineación", "Autocorrelador de intensidad en el laboratorio."),
             ("24 oct", "Prueba piloto", "Sirvió para fijar el número de réplicas."),
             ("27, 28 y 31 oct", "Medición definitiva", "Una corriente por día: 5, 6 y 7 A."),
             ("Después", "Digitación y revisión", "Datos en tres libros de Excel, revisados y corregidos.")]
    rect(s, MX + 0.4, TOP + 1.0, 11.3, 0.07, VIOLET, shape=MSO_SHAPE.RECTANGLE)
    for i, (f_, t_, b_) in enumerate(hitos):
        x = MX + i * 2.45
        rect(s, x + 0.9, TOP + 0.82, 0.43, 0.43, RED if i == 3 else VIOLET, shape=MSO_SHAPE.OVAL)
        text(s, x, TOP + 0.2, 2.25, 0.4, f_, 16, RED if i == 3 else VIOLET, HEAD, PP_ALIGN.CENTER)
        text(s, x, TOP + 1.5, 2.25, 0.7, t_, 17, INK, HEAD, PP_ALIGN.CENTER)
        text(s, x, TOP + 2.2, 2.25, 1.4, b_, 14, MUTED, align=PP_ALIGN.CENTER)

    # 5 · Cómo se hizo ----------------------------------------------------------------------------
    s = d.content("4 · Procedimiento", "¿Cómo se hizo?",
                  "Así se tomó cada traza. El autocorrelador es un interferómetro tipo Michelson: un divisor de haz parte el "
                  "pulso en dos copias y una de ellas se retrasa moviendo un retrorreflector montado en una platina con "
                  "micrómetro. Para cada corriente: primero encendemos el láser, lo dejamos estabilizar y fijamos la "
                  "corriente. Luego llevamos la platina más allá del extremo del barrido y la avanzamos siempre en el "
                  "mismo sentido, en pasos de 10 micrómetros, para que el juego mecánico no cambie la posición. En cada "
                  "posición anotamos la potencia del segundo armónico que da el medidor, junto con la hora de inicio y de "
                  "fin de la traza. Repetimos hasta completar las nueve trazas de esa corriente, una tras otra.",
                  "Informe final, sec. 2.5")
    image(s, F("esquema_autocorrelador"), MX - 0.2, TOP - 0.1, w=7.4)
    ps = [("Fijar la corriente", "Encender el láser, dejarlo estabilizar y fijar la corriente del día."),
          ("Barrer el retardo", f"Mover la platina siempre en el mismo sentido, en pasos de {paso_um} µm."),
          ("Leer la potencia", f"Anotar la potencia del segundo armónico en cada una de las {nlect} posiciones."),
          ("Repetir", f"Anotar hora de inicio y fin y repetir hasta completar {n} trazas.")]
    for i, (t_, b_) in enumerate(ps):
        paso(s, 7.9, TOP + 0.05 + i * 1.22, i + 1, t_, b_, VIOLET if i < 3 else RED, w=4.85, tsize=16, size=13.5, h=1.15)

    # 6 · Qué se recolectó ------------------------------------------------------------------------
    s = d.content("5 · Datos", "¿Qué se recolectó?",
                  f"Se recolectaron {ntot} trazas, nueve por corriente, en tres libros de Excel, uno por corriente. Cada "
                  f"traza es una hoja con {nlect} posiciones de la platina, de 0 a 210 micrómetros cada 10, y en cada "
                  "una la potencia óptica del segundo armónico en vatios, tal como la da el medidor. A la derecha hay "
                  "una traza de ejemplo, con la potencia normalizada contra la posición de la platina. Es solo una "
                  "muestra de la forma del dato: todavía no la hemos convertido en un ancho de pulso en esta "
                  "presentación.",
                  "Libros de medición del 27, 28 y 31 de octubre de 2026")
    rp.stat(s, MX, TOP - 0.05, 2.7, f"{ntot} trazas", "9 por corriente", VIOLET, 30)
    rp.stat(s, MX + 3.0, TOP - 0.05, 2.7, "3 libros", "uno por corriente: 5, 6 y 7 A", RED, 30)
    table(s, MX, TOP + 1.7, 5.7, [["Columna", "Contenido"],
                                  ["A", "Posición de la platina (µm)"],
                                  ["B", "Potencia del segundo armónico (W)"],
                                  ["Registro", "Hora de inicio y fin de cada traza"]], [1.5, 4.2], 14.5, row_h=0.55)
    text(s, MX, TOP + 4.1, 5.7, 0.9, f"Cada traza: {nlect} posiciones, de 0 a {int(xs[-1])} µm, cada {paso_um} µm.", 15, MUTED)
    image(s, F("traza_cruda"), 6.7, TOP - 0.1, w=6.0)
    text(s, 6.7, TOP + 4.15, 6.0, 0.4, "Una traza de ejemplo, sin procesar.", 12.5, MUTED)

    # 7 · Qué se va a hacer con los datos ---------------------------------------------------------
    s = d.content("6 · Plan de análisis", "¿Qué se va a hacer con los datos?",
                  "Este es el flujo del análisis que tenemos planeado, todo en futuro. Primero ajustamos una curva sech al "
                  "cuadrado a cada traza, con lo que sale un ancho de pulso por traza; así tendremos nueve observaciones por "
                  "corriente. Con ellas haremos una prueba t de una muestra y un intervalo de confianza por corriente. "
                  "Luego verificaremos los supuestos: la normalidad con una gráfica de probabilidad y una prueba "
                  "analítica, la independencia mirando el orden de corrida, y la homogeneidad de varianzas entre las "
                  "corrientes. Al final calcularemos la potencia de la prueba. Los resultados los presentamos el 12 de "
                  "diciembre.",
                  "Informe final, sec. 2.7")
    fl = [("Ajuste sech²", "a cada traza"), ("Un ancho de pulso", "por traza: 9 observaciones por corriente"),
          ("Prueba t e IC", "de una muestra, por corriente"), ("Supuestos", "verificación gráfica y analítica"),
          ("Potencia", "de la prueba")]
    for i, (t_, b_) in enumerate(fl):
        x = MX + i * 2.48
        rect(s, x, TOP, 2.2, 1.7, VIO_T if i != 3 else RED_T)
        text(s, x + 0.15, TOP + 0.15, 1.95, 0.7, t_, 16.5, VIOLET if i != 3 else RED, HEAD)
        text(s, x + 0.15, TOP + 0.9, 1.95, 0.8, b_, 13, INK)
        if i < 4:
            arrow(s, x + 2.22, TOP + 0.85, x + 2.46, TOP + 0.85, INK, 2.0)
    sp = [("Normalidad", "Gráfica de probabilidad normal y prueba analítica."),
          ("Independencia", "Residuos en el orden de corrida."),
          ("Homogeneidad de varianzas", "Comparación de la dispersión entre las tres corrientes.")]
    text(s, MX, TOP + 2.0, 8, 0.4, "VERIFICACIÓN DE SUPUESTOS", 12.5, RED, HEAD)
    for i, (t_, b_) in enumerate(sp):
        chip(s, MX + i * 4.1, TOP + 2.45, 3.93, 1.9, t_, b_, GRAY_T, INK, size=15, tsize=17)

    # 8 · Dificultades ----------------------------------------------------------------------------
    s = d.content("7 · Dificultades", "¿Qué dificultades hubo?",
                  "Hubo tres dificultades. La primera: por disponibilidad del laboratorio medimos una corriente por día, y "
                  "entonces el día quedó confundido con la corriente; el plan original mezclaba las tres corrientes cada "
                  "día, en orden sorteado. La segunda: al revisar uno de los libros encontramos una lectura mal digitada; "
                  "la corregimos contra el registro original y dejamos constancia. La tercera: no registramos la "
                  "temperatura, la humedad ni la potencia media del láser en los libros, así que no podemos descartar "
                  "cambios de una sesión a otra. Las tres las declaramos en el informe como limitaciones.",
                  "Informe final, secciones 2.6 y 4")
    cs = [("a · Día = corriente", "Una corriente por día: el día quedó **confundido** con la corriente. El plan era mezclar las tres cada día.", RED_T, RED),
          ("b · Un valor mal digitado", "Al revisar uno de los libros se detectó una lectura mal digitada. Se corrigió contra el registro original.", VIO_T, VIOLET),
          ("c · Condiciones no registradas", "Temperatura, humedad y potencia media del láser no quedaron en los libros: no se puede descartar deriva entre sesiones.", GRAY_T, INK)]
    for i, (t_, b_, f_, c_) in enumerate(cs):
        chip(s, MX + i * 4.1, TOP + 0.1, 3.93, 3.9, t_, b_, f_, c_, size=18, tsize=19)

    # 9 · Próxima medida --------------------------------------------------------------------------
    s = d.content("8 · Próxima medida", "¿Cuál es la próxima medida?",
                  "Esta es la parte nueva. Entre la salida del láser y el detector el pulso pasa por varios elementos "
                  "ópticos: espejos, divisor de haz, lente, cristal. Cada uno añade dispersión, que se mide como GDD, y la "
                  "dispersión ensancha el pulso. Queremos estimar cuánto debió ensancharse el pulso por ese camino. El plan "
                  "tiene cinco pasos: tomar la referencia de cada espejo del montaje; leer en su hoja de datos la "
                  "dispersión por reflexión a la longitud de onda del láser; sumar la dispersión acumulada según el "
                  "número de reflexiones; con eso y el ancho de fábrica estimar, para cada corriente, el ensanchamiento "
                  "esperado; y compararlo con lo medido. La fórmula es la de un pulso gaussiano limitado por transformada; "
                  "tenemos que confirmar cómo se adapta a un pulso sech al cuadrado. La tabla es la plantilla: la "
                  "referencia y las reflexiones de cada elemento las estamos consultando y la dispersión queda por "
                  "calcular. Todavía no evaluamos ningún número.",
                  "Diels y Rudolph (2006), ec. 1.125; informe final, sec. 1.3")
    pl = [("Referencia de cada espejo", "Modelo u hoja de datos de los espejos del montaje."),
          ("Dispersión por reflexión", "Leída de la hoja de datos, a la longitud de onda del láser."),
          ("Dispersión acumulada", "Suma según el número de reflexiones del camino."),
          ("Ensanchamiento esperado", "Con ese GDD y el ancho de fábrica, por corriente."),
          ("Comparar con lo medido", "Ancho esperado frente a ancho medido.")]
    for i, (t_, b_) in enumerate(pl):
        paso(s, MX, TOP - 0.1 + i * 0.78, "abcde"[i], t_, b_, VIOLET if i < 4 else RED, w=5.4, tsize=14.5, size=12, h=0.78)
    equation(s, MX, TOP + 3.9, 5.4, 1.05, ["τ_{sal} = τ_{ent} · √(1 + (4·ln 2·GDD / τ_{ent}²)²)"], 15,
             caption="Forma gaussiana, a confirmar para sech²")
    rows = [["Elemento", "Referencia", "Reflexiones / pasos", "GDD de hoja de datos"],
            ["Espejo fijo (brazo 1)", "por consultar", "por contar", "por calcular"],
            ["Espejos de encaminamiento del haz", "por consultar", "por contar", "por calcular"],
            ["Retrorreflector (brazo 2, móvil)", "por consultar", "por contar", "por calcular"],
            ["Divisor de haz", "por consultar", "por contar", "por calcular"],
            ["Lente", "por consultar", "por contar", "por calcular"],
            ["Cristal no lineal (SHG)", "por consultar", "por contar", "por calcular"],
            ["Filtro", "por consultar", "por contar", "por calcular"]]
    table(s, 6.2, TOP - 0.05, 6.55, rows, [2.45, 1.3, 1.4, 1.4], 11.5, row_h=0.56, pending_col=3)
    text(s, 6.2, TOP + 4.5, 6.55, 0.5, "Elementos del montaje según el informe final, sec. 1.3 y 1.4.", 11.5, MUTED)

    # 10 · Qué sigue ------------------------------------------------------------------------------
    s = d.content("9 · Cronograma", "¿Qué sigue hasta el 12 de diciembre?",
                  "Esta es la última semana. Hoy, sábado 5, tenemos esta asesoría. Del 7 al 11 de diciembre calculamos la "
                  "dispersión acumulada y el ensanchamiento esperado por corriente, y cerramos el análisis estadístico y "
                  "el informe con Normas ICONTEC. El sábado 12 es la exposición final, donde mostraremos los resultados "
                  "y además demostraremos paso a paso cómo se hicieron esos cálculos.",
                  "")
    cr = [("Sáb. 5 dic", "Asesoría de avance", "Plan de análisis y próxima medida.", VIO_T, VIOLET),
          ("7 al 11 dic", "Cálculo y cierre", "Dispersión acumulada y ensanchamiento esperado por corriente. Cierre del análisis estadístico y del informe ICONTEC.", GRAY_T, INK),
          ("Sáb. 12 dic", "Exposición final", "Se muestran los resultados y se demuestra paso a paso cómo se hicieron los cálculos.", RED_T, RED)]
    for i, (f_, t_, b_, fi, co) in enumerate(cr):
        x = MX + i * 4.1
        rect(s, x, TOP + 0.1, 3.93, 3.9, fi)
        text(s, x + 0.25, TOP + 0.25, 3.4, 0.5, f_, 26, co, HEAD)
        text(s, x + 0.25, TOP + 1.0, 3.4, 0.5, t_, 19, INK, HEAD)
        text(s, x + 0.25, TOP + 1.65, 3.45, 2.2, b_, 15, INK)

    # 11 · Consultas ------------------------------------------------------------------------------
    s = d.content("10 · Consultas", "¿Qué queremos consultarle?",
                  "Tenemos tres preguntas. Primera: como cada corriente se midió en un día distinto, ¿es válido tratar cada "
                  "corriente como una comparación independiente? Segunda: la estimación de la dispersión, ¿debe entrar "
                  "como un ajuste del valor de referencia τ cero, o como una discusión posterior a la prueba? Tercera: "
                  "¿qué nivel de detalle de los supuestos espera que mostremos en la exposición? Cualquier otra "
                  "observación sobre el plan nos sirve antes del 12 de diciembre. Muchas gracias.",
                  "")
    qs = [("1", "Una prueba por corriente", "Cada corriente se midió en un día distinto. ¿Es válido tratarlas como comparaciones independientes?"),
          ("2", "Dispersión y valor de referencia", "¿La estimación de la dispersión entra como ajuste de τ₀ o como discusión posterior a la prueba?"),
          ("3", "Supuestos en la exposición", "¿Qué nivel de detalle de la verificación de supuestos espera ver el 12 de diciembre?")]
    for i, (n_, t_, b_) in enumerate(qs):
        y = TOP + i * 1.6
        rect(s, MX, y, 12.13, 1.45, VIO_T if i % 2 == 0 else RED_T)
        c_ = VIOLET if i % 2 == 0 else RED
        text(s, MX + 0.3, y + 0.25, 0.8, 0.8, n_, 36, c_, HEAD)
        text(s, MX + 1.2, y + 0.12, 10.6, 0.5, t_, 20, c_, HEAD)
        text(s, MX + 1.2, y + 0.65, 10.6, 0.8, b_, 17, INK)

    d.prs.save(out)
    print("pptx:", out, "·", d.n, "diapositivas")


if __name__ == "__main__":
    a = sys.argv[1:]
    os.makedirs(os.path.dirname(a[0] if a else SALIDA), exist_ok=True)
    build(a[0] if a else SALIDA, a[1] if len(a) > 1 else FIGDIR, a[2] if len(a) > 2 else JSON_MED)
