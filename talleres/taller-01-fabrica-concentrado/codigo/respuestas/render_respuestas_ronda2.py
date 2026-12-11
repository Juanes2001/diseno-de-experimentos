#!/usr/bin/env python3
"""PDF de estudio «Respuestas a los comentarios del informe del taller — segunda ronda» → HTML (KaTeX) para Chrome.

Uso: render_respuestas_ronda2.py html <carpeta_figuras> <salida.html>
     render_respuestas_ronda2.py paginas <pdf_in> <pdf_out>      (estampa el número de página; la portada no se numera)
Las cifras salen de calculos_ronda2.py, que las recalcula desde ../analisis/resultados_analisis.json y las contrasta
con los valores del encargo. Coma decimal en texto, tablas y fórmulas. No es un entregable ICONTEC.
"""
import base64
import re
import sys
from pathlib import Path

from calculos_ronda2 import J, M1, MC, V, N, S1, b0, gT, mse1
from textos import esc, m, n

CSS = """
@page { size: A4; margin: 22mm 20mm 20mm 22mm; }
body { font-family: Arial, Helvetica, sans-serif; font-size: 10pt; color: #0b0b0b; line-height: 1.45; }
h2 { font-size: 13pt; color: #1F3864; margin: 18px 0 6px; border-bottom: 2px solid #1F3864; padding-bottom: 2px; page-break-after: avoid; }
h3 { font-size: 11pt; color: #1F3864; margin: 14px 0 4px; page-break-after: avoid; border-bottom: 1px solid #c9d1e3; padding-bottom: 1px; }
h4 { font-size: 10pt; color: #1F3864; margin: 10px 0 3px; page-break-after: avoid; }
p { margin: 0 0 6px; text-align: left; }
.portada { text-align: center; page-break-after: always; padding-top: 52mm; }
.portada .t { font-size: 25pt; font-weight: bold; color: #1F3864; line-height: 1.25; margin: 0 0 8mm; }
.portada .s { font-size: 13pt; color: #52514e; margin: 0 0 22mm; }
.portada .a { font-size: 11.5pt; margin: 3mm 0; }
table { border-collapse: collapse; width: 100%; margin: 6px 0 8px; font-size: 8.8pt; page-break-inside: avoid; }
thead { display: table-header-group; }
tr { page-break-inside: avoid; }
th { background: #e6ebf5; padding: 3px 5px; text-align: center; font-weight: bold; border: 1px solid #9a9a9a; }
td { border: 1px solid #b5b5b0; padding: 2px 5px; text-align: center; vertical-align: middle; }
td.l, th.l { text-align: left; }
tr.sel td { background: #fdf3ec; font-weight: bold; }
tr.gris td { background: #f1f1ee; font-style: italic; }
table.peq { font-size: 8.2pt; } table.peq td, table.peq th { padding: 1px 4px; }
.cita { border-left: 4px solid #1F3864; background: #f1f4fa; padding: 6px 10px; margin: 6px 0 8px; page-break-inside: avoid; }
.cita p { margin: 0 0 3px; text-align: left; } .cita p:last-child { margin: 0; }
.caja { border-left: 4px solid #eb6834; background: #fdf3ec; padding: 6px 10px; margin: 8px 0; page-break-inside: avoid; }
.caja p { margin: 0 0 4px; } .caja p:last-child { margin: 0; }
.estado { border-left: 4px solid #2e7d5b; background: #eef6f1; padding: 6px 10px; margin: 6px 0 8px; page-break-inside: avoid; }
.estado p { margin: 0 0 3px; text-align: left; } .estado p:last-child { margin: 0; }
.pend { background: #fff3a8; padding: 0 3px; font-weight: bold; }
ol, ul { margin: 2px 0 6px 20px; padding: 0; } li { margin: 2px 0; text-align: left; }
code { font-family: Consolas, "Courier New", monospace; font-size: 0.92em; background: #f3f3f0; padding: 0 2px; }
.katex-display { margin: 4px 0 7px; } .katex { font-size: 1.02em; }
figure { margin: 6px 0 8px; text-align: center; page-break-inside: avoid; }
figure img { width: 100%; max-width: 165mm; } figcaption { font-size: 8.8pt; color: #52514e; margin-top: 2px; }
.nota { font-size: 8.6pt; color: #3a3a38; }
.salto { page-break-before: always; }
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


def CITA(items, titulo):
    return '<div class="cita">' + f"<p><b>{titulo}</b></p>" + "".join(f"<p>{inline(i)}</p>" for i in items) + "</div>"


def ESTADO(items, titulo):
    return '<div class="estado">' + f"<p><b>{titulo}</b></p>" + "".join(f"<p>{inline(i)}</p>" for i in items) + "</div>"


def TABLA(head, rows, cls="", left=(0,), sel=(), gris=()):
    ths = "".join(f'<th class="l">{h}</th>' if i in left else f"<th>{h}</th>" for i, h in enumerate(head))
    trs = ""
    for ri, r in enumerate(rows):
        tds = "".join(f'<td class="l">{inline(str(c))}</td>' if i in left else f"<td>{inline(str(c))}</td>" for i, c in enumerate(r))
        c = "sel" if ri in sel else ("gris" if ri in gris else "")
        trs += f'<tr class="{c}">{tds}</tr>'
    return f'<table class="{cls}"><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table>'


def img(nombre, pie):
    b = base64.b64encode((Path(FIGS) / nombre).read_bytes()).decode()
    return f'<figure><img src="data:image/png;base64,{b}"><figcaption>{pie}</figcaption></figure>'


def pct(x, d=1): return n(x, d) + " %"
def ip(d): return f"[{n(d['lo'])}; {n(d['hi'])}]"


L = V["lenth"]
COEF = {f["SV"]: f["coef"] for f in M1["anova"]}
MCF = {f["SV"]: f for f in MC["anova"]}


# =====================================================================================================  PORTADA y LECTURA
def portada():
    return ('<div class="portada"><div class="t">Respuestas a los comentarios<br>del informe del taller<br>Segunda ronda</div>'
            '<div class="s">Documento de estudio: lo que se hizo, lo que se explica y lo que queda por decidir<br>Taller «Fábrica de Concentrado para Animales»</div>'
            '<div class="a">Diseño de Experimentos Avanzados (3008475) · Universidad Nacional de Colombia · 2026-II</div>'
            '<div class="a">Equipo: Juan Esteban Rodríguez Ochoa y Sebastián Zapata Henao</div>'
            '<div class="a">5 de diciembre de 2026</div>'
            '<div class="a nota" style="margin-top:14mm">Material para leer con calma. No es un entregable ICONTEC.</div></div>')


def lectura():
    s = ["<h2>Cómo leer este documento</h2>"]
    s.append(P("Este documento responde a la segunda tanda de comentarios sobre el informe del taller. Hay siete puntos. Cada uno abre con dos recuadros: "
               "«Qué pidió el usuario», que resume el comentario con otras palabras (no es una cita literal), y «Qué se hizo en el informe» o «Qué queda por decidir». "
               "Los puntos 1, 2, 4, 5 y 7 ya se aplicaron al informe o tienen su plan; el punto 3 es una explicación que va solo aquí; "
               "el punto 6 es el más importante porque **queda en estudio y no se añadió nada al informe**. Al final están las decisiones abiertas."))
    s.append(P("**Modelo de todo el taller.** Casi todo se apoya en el mismo modelo, donde $y$ es la densidad, $x_i$ son los cinco controles (A a E, codificados −1 / +1), "
               "$z$ es el ruido (el almidón, T) y $\\varepsilon$ el error:"))
    s.append(EQ(r"y=\beta_0+\sum_{i}\beta_i x_i+\sum_{i\lt j}\beta_{ij}x_ix_j+\gamma z+\sum_{i}\delta_i x_i z+\varepsilon"))
    s.append(P("Los $\\delta_i$ son las interacciones control × ruido: cuánto cambia el efecto del almidón según el nivel de cada control. "
               "**El modelo reducido M1** es la media más A, D, E, T y la interacción AD. "
               f"Sus coeficientes son $b_0={m(b0, 2)}$; A, ${m(COEF['A'], 2)}$; D, ${m(COEF['D'], 2)}$; E, ${m(COEF['E'], 2)}$; T, ${m(COEF['T'], 2)}$; AD, ${m(COEF['AD'], 2)}$; "
               f"con $MS_E={m(mse1, 2)}$ y $S={m(S1, 2)}$."))
    s.append(P("**Convenciones.** Decimales con coma. Las secciones del informe se nombran por su título, no por número, porque la numeración está cambiando. "
               "Todas las cifras de este documento se recalcularon desde `resultados_analisis.json` en `codigo/respuestas/calculos_ronda2.py`, "
               "que las compara con los valores del encargo; coincidieron todas (ver el anexo). Una marca amarilla [PENDIENTE: …] señala algo que este documento no decide."))
    return "\n".join(s)


def resumen():
    s = ['<h2>Resumen de los siete puntos</h2>']
    rows = [
        ["1", "Criterios de selección y calificaciones", "Aplicado al informe", "Con resolución 0,5 sigue ganando D1 (4,70 frente a 4,55)."],
        ["2", "Reconstrucción del histórico con la proporción de lotes", "Aplicado al informe", "Ninguna proporción reproduce el histórico."],
        ["3", "Diagrama de Pareto y sus límites", "Solo explicación (este PDF)", "T, A y E superan el SME; AD queda entre ME y SME."],
        ["4", "R² ajustado y la inclusión de D; quitar M2", "Aplicado al informe + explicación", "El R² ajustado basta para comparar estos modelos, pero no solo: D entra por jerarquía."],
        ["5", "Potencia", "Aplicado al informe", "Se eliminó la sección."],
        ["6", "¿Ninguna combinación centra la media?", "**En estudio: nada añadido al informe**", "Centrar la media con mezcla saca de tolerancia a los dos tipos de lote (48,3 % → 7,8 %)."],
        ["7", "Corridas de confirmación", "Plan propuesto, ligado a la opción del punto 6", "Quedan 6 corridas; se muestran los intervalos de predicción."],
    ]
    s.append(TABLA(["N.º", "Tema", "Estado", "En una frase"], rows, cls="peq", left=(1, 2, 3)))
    return "\n".join(s)


# =====================================================================================================  PUNTO 1
def g(v):
    return str(int(v)) if abs(v - round(v)) < 1e-12 else n(v, 1)


def punto1():
    s = ['<h2 class="salto">Punto 1. Criterios de selección y calificaciones</h2>']
    s.append(CITA(["Añadir al informe el apartado con las razones de los criterios y la tabla de pesos; sin tabla de rúbricas; declarar que las calificaciones las pusieron los dos integrantes; "
                   "usar una resolución mínima de 0,5; recalcular y comprobar si sigue ganando el diseño."], "Qué pidió el usuario"))
    s.append(ESTADO(["Se añadió a la sección de selección del diseño del informe. La matriz se recalculó con las calificaciones redondeadas a múltiplos de 0,5 y los pesos "
                     "(25, 15, 10, 5, 10, 15, 10, 5, 5). **D1 sigue ganando; el orden de los nueve diseños no cambia.**"], "Qué se hizo en el informe"))
    s.append(P("Solo tres calificaciones cambiaron al redondear (las demás ya eran múltiplos de 0,5):"))
    rows = [[f"{k} · criterio C{c}", n(a, 2), n(b, 1)] for k, c, a, b in V["cambios_cal"]]
    tot = {d["k"]: d for d in V["matriz"]}
    rows = [["D3 · criterio C3", "2,6", "2,5", "4,26 → 4,25"], ["D5 · criterio C2", "1,67", "1,5", "3,20 → 3,18"], ["D7 · criterio C2", "4,33", "4,5", "2,50 → 2,53"]]
    s.append(TABLA(["Calificación", "Antes", "Ahora", "Total del diseño"], rows, cls="peq", left=(0,)))
    s.append(P("Matriz recalculada (cada celda es la calificación de 1 a 5; entre paréntesis, el peso del criterio; en negrita lo que cambió):"))
    head = ["Diseño"] + [f"C{i + 1}<br>({w})" for i, w in enumerate((25, 15, 10, 5, 10, 15, 10, 5, 5))] + ["Total"]
    rows = []
    for d in V["matriz"]:
        celdas = [f"**{g(b)}**" if abs(a - b) > 1e-12 else g(b) for a, b in zip(d["s_old"], d["s"])]
        rows.append([f"{d['k']} {d['nom']}"] + celdas + [n(d["tot_r"], 2)])
    s.append(TABLA(head, rows, cls="peq", left=(0,), sel=(0,)))
    s.append(P(f"D1 gana con {n(V['matriz'][0]['tot_r'], 2)}; D2 y D6 empatan en {n(V['matriz'][1]['tot_r'], 2)}. La ventaja es de {n(0.15, 2)} puntos: es pequeña, "
               "y conviene decirlo así si preguntan. Lo que sí es firme es que ganan los diseños de 32 corridas de resolución alta, no un diseño en particular."))
    return "\n".join(s)


# =====================================================================================================  PUNTO 2
def punto2():
    s = ['<h2>Punto 2. Reconstrucción del histórico con la proporción de lotes</h2>']
    s.append(CITA(["Una explicación breve en el informe de cómo se intentó reproducir el histórico del caso suponiendo distintas proporciones de lotes con almidón alto."], "Qué pidió el usuario"))
    s.append(ESTADO(["Se añadió la explicación al informe. Esto es un resumen de lo añadido."], "Qué se hizo en el informe"))
    s.append(P("Sea $p$ la fracción de lotes con almidón alto ($T=+1$). Entonces $E(T)=2p-1$ y $V(T)=4p(1-p)$. Con M1 en las condiciones actuales:"))
    s.append(EQ(r"\text{media}=" + m(b0, 2) + r"-" + m(abs(gT), 2) + r"\,(2p-1),\qquad \text{desviación}=\sqrt{4\cdot" + m(abs(gT), 2) + r"^2\,p(1-p)+" + m(mse1, 2) + r"}"))
    rows = [[n(p, 2), n(mu, 2), n(sd, 2)] for p, mu, sd in V["mezcla"]] + [["histórico del caso", n(V["historico"][0], 2), n(V["historico"][1], 2)]]
    s.append(TABLA(["p", "Media predicha (g/dm³)", "Desviación (g/dm³)"], rows, cls="peq", left=(0,), sel=(5,)))
    s.append(P(f"Ninguna $p$ reproduce el histórico: la media máxima posible es {n(V['mezcla'][0][1], 2)} (con $p=0$) frente a {n(V['historico'][0], 2)}, "
               f"y la desviación máxima posible es {n(V['mezcla'][2][2], 2)} (con $p=0{{,}}5$) frente a {n(V['historico'][1], 2)}. "
               "Por eso se declara como limitación y no se ajusta $p$."))
    return "\n".join(s)


# =====================================================================================================  PUNTO 3
def punto3():
    s = ['<h2>Punto 3. De dónde sale el diagrama de Pareto y cómo se fijan sus límites</h2>']
    s.append(CITA(["Entender de dónde sale el diagrama de Pareto del informe y cómo se calculan sus límites."], "Qué pidió el usuario"))
    s.append(ESTADO(["Nada se añadió al informe: es una explicación para entender y vive solo en este PDF. No hay nada que decidir aquí."], "Qué se hizo en el informe"))
    s.append(H4("1. Qué es"))
    s.append(P("Un diagrama de Pareto de efectos es una gráfica de barras: una barra por cada contraste del diseño (aquí 31), con la altura igual al valor absoluto del efecto, ordenadas de mayor a menor, "
               "y con una o dos líneas horizontales de referencia. **Es la misma información del gráfico de Daniel**, solo que presentada como barras con un umbral en lugar de puntos sobre una recta."))
    s.append(H4("2. El problema que resuelve"))
    s.append(P("El diseño tiene 32 corridas y una sola réplica de cada combinación, así que **no hay error puro**: no se puede comparar un efecto con una estimación independiente del ruido para decidir si una barra es «grande». "
               "Hace falta otra manera de estimar el error. El método de Lenth (1989) hace esto: usa **los propios efectos pequeños** como estimación del error, bajo el principio de que casi todos los efectos son cero "
               "y solo unos pocos son activos (Montgomery, cap. 6, §6-5, subsección «Método de Lenth»)."))
    s.append(H4("3. El cálculo, paso a paso con los números del taller"))
    s.append(P(f"Sean $c_1,\\dots,c_m$ los $m=31$ efectos (contrastes) del taller. Los valores absolutos van de {n(V['med_abs_lista'][0], 2)} hasta {n(abs(V['orden'][0]['efecto']), 2)}."))
    s.append(OL([
        f"**Escala de partida, $s_0$.** Se toma la mediana de los $|c_j|$ (el valor del medio, el decimosexto: {n(L['med_abs'], 2)}) y se multiplica por 1,5. El 1,5 hace que, si todos los efectos fueran ruido normal, $s_0$ estimara su desviación estándar: "
        f"$s_0=1{{,}}5\\times{m(L['med_abs'], 2)}={m(L['s0'], 2)}$.",
        f"**Recortar los efectos activos.** Se descartan los efectos con $|c_j|\\ge2{{,}}5\\,s_0={m(L['corte'], 2)}$. En el taller se descartan {L['n_recortados']}: {', '.join(V['recortados'])}. Quedan {L['n_usados']}.",
        f"**Pseudo error estándar, PSE.** Con los {L['n_usados']} efectos que quedan se vuelve a tomar la mediana ({n(V['med_28'], 2)}) y se multiplica por 1,5: "
        f"$PSE=1{{,}}5\\times{m(V['med_28'], 2)}={m(L['PSE'], 2)}$. Es el «pseudo error estándar» **de un efecto**: una estimación de cuánto varía un efecto solo por ruido.",
        f"**Grados de libertad.** Lenth propone $d=m/3=31/3={m(L['d'], 2)}$ (no es un entero; la distribución $t$ admite grados de libertad fraccionarios).",
        f"**Margen de error, ME** (para un efecto mirado por separado): $ME=t_{{0{{,}}975;\\,d}}\\times PSE={m(L['t_me'], 3)}\\times{m(L['PSE'], 2)}={m(L['ME'], 2)}$.",
        f"**Margen de error simultáneo, SME** (para los 31 efectos a la vez): primero $\\gamma=(1+0{{,}}95^{{1/m}})/2={m(L['gam'], 5)}$; después "
        f"$SME=t_{{\\gamma;\\,d}}\\times PSE={m(L['t_sme'], 3)}\\times{m(L['PSE'], 2)}={m(L['SME'], 2)}$.",
    ]))
    s.append(TABLA(["Cantidad", "Fórmula", "Valor"], [
        ["Mediana de los 31 $|c_j|$", "decimosexto valor ordenado", n(L["med_abs"], 2)],
        ["$s_0$", "1,5 × mediana", n(L["s0"], 2)],
        ["Corte", "2,5 × $s_0$", n(L["corte"], 2)],
        ["PSE", "1,5 × mediana de los $|c_j|$ menores que el corte", n(L["PSE"], 2)],
        ["$d$", "$m/3$", n(L["d"], 2)],
        ["$t_{0,975;\\,d}$", "cuantil de la $t$ con $d$ gl", n(L["t_me"], 3)],
        ["$\\gamma$", "$(1+0{,}95^{1/31})/2$", n(L["gam"], 5)],
        ["$t_{\\gamma;\\,d}$", "cuantil de la $t$ con $d$ gl", n(L["t_sme"], 3)],
        ["ME", "$t_{0,975;\\,d}\\times PSE$", n(L["ME"], 2)],
        ["SME", "$t_{\\gamma;\\,d}\\times PSE$", n(L["SME"], 2)],
    ], cls="peq", left=(0, 1), sel=(8, 9)))
    s.append(P(f"Los dos multiplicadores, {n(L['t_me'], 3)} y {n(L['t_sme'], 3)}, coinciden con los que da Montgomery para $m=31$ contrastes (2,218 y 4,218; tabla de la ficha del cap. 6). "
               "Las cifras de la tabla salen del código con `scipy.stats.t.ppf`."))
    s.append(H4("Por qué se usan medianas y por qué 2,5 · s₀"))
    s.append(UL([
        "**Medianas, no promedios.** Unos pocos efectos muy grandes (aquí T, de 87,69) arrastrarían un promedio hacia arriba y harían creer que el ruido es enorme. "
        "La mediana apenas se mueve: es «resistente» a esos pocos valores extremos.",
        "**El recorte en $2{,}5\\,s_0$.** Aun con mediana, los efectos activos aportan algo. Antes de estimar el error final se sacan los que sobresalen claramente (más de 2,5 veces la escala de partida), "
        "para que el PSE mida solo el ruido y no los efectos reales. Con un factor 1,5 sobre la mediana, 2,5 veces $s_0$ equivale a unas 3,75 veces la mediana: lo que pasa de ahí es difícil de explicar como ruido.",
        f"**Una observación honesta.** AD ({n(abs(MCF['AD']['efecto']), 2)}) queda justo por debajo del corte ({n(L['corte'], 2)}), así que no se descarta y entra en el cálculo del PSE; eso lo infla un poco. "
        f"Con el error del modelo completo, un efecto tiene error estándar $2\\times{m(MCF['A']['EE_coef'], 2)}={m(V['EE_efecto_completo'], 2)}$, parecido al PSE de {n(L['PSE'], 2)}: el PSE no está desviado.",
    ]))
    s.append(H4("4. Cómo se decide qué efecto es activo"))
    s.append(TABLA(["Si el |efecto| es…", "Lectura", "En el taller"], [
        [f"mayor que el SME ({n(L['SME'], 2)})", "activo con seguridad", "T (87,69), A (27,78) y E (23,45)"],
        [f"entre el ME ({n(L['ME'], 2)}) y el SME ({n(L['SME'], 2)})", "probablemente activo", "AD (9,13)"],
        [f"menor que el ME ({n(L['ME'], 2)})", "no se distingue del ruido", "D (7,22), ET (6,10), BE (6,00), ACT (5,95) y los demás"],
    ], left=(0, 1, 2)))
    s.append(P("**Por qué hay dos límites.** El ME controla el error de **cada efecto por separado**: si todos los efectos fueran ruido, cada uno superaría el ME con probabilidad 5 %. "
               f"Pero se miran 31 efectos a la vez, y entonces se esperarían alrededor de {n(V['falsos_esperados'], 2)} falsos positivos solo con el ME "
               f"(la probabilidad de al menos uno sería $1-0{{,}}95^{{31}}={m(V['p_al_menos_uno'], 3)}$, cerca de 80 % si los 31 fueran ruido independiente). "
               f"El SME corrige eso: está fijado para que cada efecto individual tenga una probabilidad de superarlo de solo {n(100 * V['alfa_por_efecto_SME'], 3)} %, "
               "de modo que la probabilidad de que **alguno** de los 31 lo supere por puro ruido sea 5 %. Es el mismo principio de corregir comparaciones múltiples."))
    s.append(P(f"Nota: Montgomery advierte que Lenth no controla del todo el error tipo I y da multiplicadores ajustados por simulación (Larntz y Whitcomb): para 31 contrastes, 2,082 y 4,030. "
               f"Con ellos, ME = {n(V['lenth_adj']['ME'], 2)} y SME = {n(V['lenth_adj']['SME'], 2)}. **La clasificación no cambia**: T, A y E siguen sobre el SME, AD entre los dos límites y D ({n(abs(MCF['D']['efecto']), 2)}) sigue bajo el ME."))
    s.append(H4("5. La figura"))
    s.append(img("r2_pareto.png", "Figura 1. Diagrama de Pareto de los 31 efectos. Naranja: sobre el SME. Azul medio: entre ME y SME. Gris: bajo el ME. Línea continua: SME. Línea de trazos: ME."))
    s.append(img("r2_daniel.png", "Figura 2. El mismo análisis en el gráfico de Daniel (seminormal): los efectos pequeños forman una fila baja; T, A y E se separan; AD queda apenas sobre el ME."))
    s.append(P("**Cómo se relaciona con Minitab.** Según lo indicado para este trabajo, Minitab dibuja el Pareto con efectos **estandarizados** y una sola línea de referencia; cuando el diseño no tiene grados de libertad de error, "
               "usa precisamente el PSE de Lenth para estandarizar, así que el criterio es el mismo. Esa afirmación no se pudo comprobar aquí (no hay Minitab en este equipo)."))
    return "\n".join(s)


# =====================================================================================================  PUNTO 4
def punto4():
    ms, m1, mc = V["m_solo"], V["m1"], V["m_comp"]
    s = ['<h2 class="salto">Punto 4. ¿Basta el R² ajustado para comparar modelos? Inclusión de D</h2>']
    s.append(CITA(["Saber si el R² ajustado es suficiente para comparar modelos; quitar del informe la prueba F conjunta de la reducción; explicar la inclusión de D con el R² ajustado; quitar el modelo M2."], "Qué pidió el usuario"))
    s.append(ESTADO(["Se quitaron del informe la prueba F conjunta de los 16 términos eliminados, el R² de predicción, el PRESS y todo el modelo M2. "
                     "ET queda como una de las cinco interacciones control × ruido no significativas (" + f"P = {n(V['P_ET'], 3)}" + ")."], "Qué se hizo en el informe"))
    s.append(H4("¿Es suficiente el R² ajustado? Sí, para elegir entre estos modelos"))
    s.append(P("El $R^2$ simple siempre sube al añadir términos, sean útiles o no. El $R^2$ ajustado corrige eso dividiendo cada suma de cuadrados por sus grados de libertad "
               "(Montgomery, cap. 10, §10-4, ec. 10-27). Con $SS_T=75\\,301{,}14$, 31 grados de libertad totales y $MS_E=SS_E/(N-p)$:"))
    s.append(EQ(r"R^2_{\text{aj}}=1-\frac{SS_E/(N-p)}{SS_T/(N-1)}=1-\frac{MS_E}{SS_T/31}"))
    s.append(P("El denominador es el mismo para todos los modelos. Por eso **comparar el $R^2$ ajustado de dos modelos es exactamente comparar su cuadrado medio del error**: gana el de menor $MS_E$. "
               "Eso es lo que interesa al elegir entre modelos del mismo experimento. El $R^2$ de predicción responde otra pregunta (cómo predeciría corridas nuevas) y no hace falta para decidir entre estos modelos; "
               "por eso se quitó del informe junto con el PRESS."))
    s.append(CAJA(["Quitar el R² de predicción y el PRESS es una **decisión tomada**, no una necesidad. Se puede revertir si se prefiere mostrarlos. "
                   f"Para tenerlos a mano: R² de predicción de M1 = {n(100 * V['R2pred']['M1'], 2)} % y del modelo completo = {n(100 * V['R2pred']['completo'], 2)} % (del archivo de resultados)."], "Decisión reversible"))
    s.append(P("Una precisión sobre lo que sí está comprobado: la ficha del cap. 10 define el $R^2$ ajustado y dice que, con términos innecesarios, suele bajar. "
               "No dice textualmente que Montgomery lo proponga como criterio único de selección; eso no se verificó."))
    s.append(H4("Los tres modelos, lado a lado"))
    rows = [
        ["Solo efectos sobre el margen (T, A, E, AD)", n(ms["SSE"], 2), ms["gl"], n(ms["MSE"], 2), n(ms["S"], 2), pct(100 * ms["R2"], 2), pct(100 * ms["R2aj"], 2)],
        ["M1 (+ D)", n(m1["SSE"], 2), m1["gl"], n(m1["MSE"], 2), n(m1["S"], 2), pct(100 * m1["R2"], 2), pct(100 * m1["R2aj"], 2)],
        ["Completo (21 términos)", n(mc["SSE"], 2), mc["gl"], n(mc["MSE"], 2), n(mc["S"], 2), pct(100 * mc["R2"], 2), pct(100 * mc["R2aj"], 2)],
    ]
    s.append(TABLA(["Modelo", "SSE", "gl error", "MSE", "S", "R²", "R² aj."], rows, left=(0,), sel=(1,)))
    s.append(P("M1 tiene el menor $MS_E$ y el mayor $R^2$ ajustado de los tres. El modelo completo tiene el $R^2$ más alto (98,84 %) pero uno de los ajustados más bajos (96,41 %): casi todos sus términos extra no aportan."))
    s.append(H4("Por qué entra D"))
    s.append(OL([
        "**Jerarquía.** AD es activa. Un modelo con una interacción incluye los efectos principales de sus factores, aunque estos no sean significativos (Montgomery, cap. 6, «Reglas y advertencias del autor»; "
        "el ejemplo 8-6 del cap. 8 hace lo mismo: D entra por AD, tabla 8-18). Hay además una razón técnica: un modelo con AD pero sin D **no es invariante al cambiar la codificación**. "
        "Si se re-codifica A con otro origen, $x_A'=x_A+c$, entonces $x_Ax_D=x_A'x_D-c\\,x_D$, y aparece un término $x_D$ que el modelo sin D no tiene. El resultado dependería de cómo se codifiquen los niveles.",
        f"**El R² ajustado lo confirma.** Pasa de {n(100 * ms['R2aj'], 2)} % (sin D) a {n(100 * m1['R2aj'], 2)} % (con D). En M1, D tiene $F_0={n(V['D_M1']['F0'], 2)}$ y $P={n(V['D_M1']['P'], 3)}$.",
    ]))
    s.append(P(f"Una nota de honestidad: en el modelo **completo**, D tiene $F_0={n(V['D_MC']['F0'], 2)}$ y $P={n(V['D_MC']['P'], 3)}$, es decir, queda justo del lado «no significativo». "
               f"La diferencia viene del denominador: el $MS_E$ del completo es {n(mc['MSE'], 2)} con 10 gl y el de M1 es {n(m1['MSE'], 2)} con 26 gl. Por eso la justificación principal es la jerarquía, no el P de D."))
    s.append(H4("Advertencia: el R² ajustado es permisivo"))
    mu = V["mas_uno"]
    s.append(CAJA([
        "El $R^2$ ajustado sube **siempre que el término añadido tenga $F_0>1$**. Es fácil de ver: añadir un término baja el $SS_E$ en el $SS$ de ese término y quita un grado de libertad, "
        "y el $MS_E$ baja si y solo si ese $SS$ es mayor que el $MS_E$, es decir, si $F_0>1$. Un $F_0$ de 1 está muy lejos de ser significativo (se necesita alrededor de 4,2 con 26 gl de error).",
        "Por eso **no puede ser el único criterio de entrada**. Si fuera el único, también entrarían términos que no superan el margen. En M1 añadiendo un solo término:",
    ], titulo="No usar el R² ajustado como único criterio"))
    rows = []
    for t in ("ET", "BE", "AC", "DE"):
        d = mu[t]
        rows.append([t, n(100 * d["R2aj"], 2) + " %", n(d["F0_completo"], 2), n(d["P_completo"], 3), "sube" if d["R2aj"] > m1["R2aj"] else "no sube"])
    s.append(TABLA(["Término añadido a M1", "R² aj. resultante", "$F_0$ en el completo", "P en el completo", "frente a 96,62 %"], rows, cls="peq", left=(0,)))
    s.append(P("(El $F_0$ del completo es el que sale de la tabla ANOVA del modelo con 21 términos. En cada fila se añade solo ese término, aunque BE y AC romperían la jerarquía porque faltan B y C.) "
               "Esos cuatro son los únicos términos del modelo completo, fuera de los que ya están en M1, con $F_0>1$."))
    s.append(CAJA([
        "**La regla que se defiende:** (1) entran los efectos que **superan el margen** de Pareto / Daniel (T, A, E y AD); (2) D entra por **jerarquía**; (3) el R² ajustado solo **confirma** que esa adición no empeora el modelo.",
        "ET (|efecto| = " + n(6.10, 2) + ") no supera el margen y la jerarquía no la exige, así que queda fuera.",
        "**Si la profesora pregunta «¿por qué D sí y ET no?»**, esa es la respuesta: D acompaña a una interacción activa (AD); ET no es activa (P = " + n(V["P_ET"], 3) + ") y ninguna interacción activa la exige por jerarquía.",
    ], titulo="Qué contestar si preguntan"))
    return "\n".join(s)


# =====================================================================================================  PUNTO 5
def punto5():
    s = ['<h2>Punto 5. Potencia</h2>']
    s.append(CITA(["Eliminar del informe la sección de potencia."], "Qué pidió el usuario"))
    s.append(ESTADO(["Se eliminó del informe la sección de potencia y sus menciones."], "Qué se hizo en el informe"))
    return "\n".join(s)


# =====================================================================================================  PUNTO 6
def punto6():
    cs = V["combos"]; ce = V["centro"]; top = cs[0]
    lab = lambda c: f"A{'+' if c['A'] > 0 else '−'} D{'+' if c['D'] > 0 else '−'} E{'+' if c['E'] > 0 else '−'}"
    s = ['<h2 class="salto">Punto 6. ¿Ninguna combinación centra la media? Cómo es el procedimiento</h2>']
    s.append(CITA([
        "(i) ¿En serio ninguna combinación da al menos una media centrada en el valor deseado, aunque la varianza no baje?",
        "(ii) ¿El procedimiento es: escoger con $E(y)$ la combinación de niveles más cercana al objetivo y, como la varianza no se puede cambiar, no se toca?",
        "(iii) ¿Las corridas de confirmación dicen qué tan acertada es esa combinación?"], "Qué pidió el usuario (tres preguntas, resumidas)"))
    s.append(ESTADO(["**En estudio. No se añadió nada al informe.** Este punto explica el procedimiento, muestra los números y propone tres opciones para decidir (al final del punto)."], "Qué queda por decidir"))

    s.append(H4("(ii) Sí, ese es el procedimiento. Son dos pasos"))
    s.append(P("En diseño robusto, el objetivo «el nominal es lo mejor» (llegar a un valor objetivo con la menor variación) se resuelve en dos pasos "
               "(diapositiva 19 de «Diseños Robustos»: «(i) selecciona los niveles de los factores de dispersión para minimizar la dispersión; (ii) selecciona el nivel del factor de ajuste para llevar la ubicación al objetivo»; "
               "la diapositiva 22 muestra un factor de ajuste en un ejemplo; Montgomery, cap. 11, §11-7.2, págs. 488–500):"))
    s.append(UL([
        "**Paso 1: minimizar la varianza transmitida.** Se usan las interacciones control × ruido para escoger los niveles de control donde el efecto del almidón sea menor. La varianza transmitida es (Montgomery, ec. 11-31 en su forma general; diapositivas 23, 24 y 28):",
    ]))
    s.append(EQ(r"V(y)=\sigma_z^2\Big(\gamma+\sum_i\delta_i x_i\Big)^2+\sigma^2"))
    s.append(UL([
        "**Paso 2: llevar la media al objetivo.** Con los factores que **no** afectan la varianza (factores de ajuste), se mueve $E(y)$ hasta el valor objetivo.",
    ]))
    d = V["deltas"]
    s.append(P("**Qué pasa en el taller.** Ningún $\\delta_i$ es significativo:"))
    rows = [[k, n(v[0], 2), n(v[1], 3)] for k, v in d.items()]
    s.append(TABLA(["Interacción control × ruido", "Coeficiente $\\hat\\delta$", "P (modelo completo)"], rows, cls="peq", left=(0,)))
    fc = V["F_conj_5CxN"]
    s.append(P(f"La prueba conjunta de las cinco da $F_0={n(fc['F0'], 2)}$ con 5 y 10 gl, $P={n(fc['P'], 3)}$. Entonces $\\delta_i\\approx0$ y la varianza transmitida no depende de la receta:"))
    s.append(EQ(r"V(y)=\sigma_z^2\gamma^2+\sigma^2=" + m(abs(gT), 2) + r"^2+" + m(mse1, 2) + r"\;\Rightarrow\;\text{desviación}=" + m(V["sd_transmitida"], 2) + r"\ \text{(con lotes 50/50, en cualquier receta)}"))
    s.append(P("**El paso 1 no tiene nada que escoger** y solo queda el paso 2: mover la media. "
               f"(Una salvedad: ET es la más cercana a ser significativa, con $P={n(V['P_ET'], 3)}$. Si se tomara en serio, la brecha entre lotes pasaría de {n(V['brecha'], 2)} a {n(V['ET_brechas'][-1], 2)} con E = 200 l/min, "
               f"que sigue siendo unas {n(V['ET_brechas'][-1] / 40, 1)} veces el ancho de la tolerancia.)"))

    s.append(H4("(i) Depende de qué media: la de la mezcla o la de cada tipo de lote"))
    s.append(P("La media con mezcla $E(y)$ es el promedio de dos poblaciones: lotes de almidón bajo y lotes de almidón alto. A, D y E son los únicos controles que mueven la media en M1 (B y C no están en el modelo, así que dan igual). "
               "Las ocho combinaciones de A, D y E, de la media con mezcla más alta a la más baja (A+ = 3 %, A− = 1 %; D+ = 90 °C, D− = 80 °C; E− = 200 l/min, E+ = 300 l/min):"))
    rows = []
    for c in cs:
        rows.append([lab(c), n(c["mu"], 2), n(c["bajo"], 2), n(c["alto"], 2), n(c["obs"], 2), pct(c["pct"], 1)])
    rows.append(["Condiciones actuales (centro)", n(ce["mu"], 2), n(ce["bajo"], 2), n(ce["alto"], 2), "—", pct(ce["pct"], 1)])
    s.append(TABLA(["Receta", "$E(y)$ con mezcla 50/50", "Predicción con almidón bajo", "Predicción con almidón alto", "Media observada (4 corridas)", "% dentro de 440–480"], rows, cls="peq", left=(0,), sel=(0,), gris=(8,)))
    s.append(P("El porcentaje dentro de 440–480 supone distribución normal con $S=" + n(S1, 2) + "$ alrededor de cada predicción y lotes 50/50. La media observada es el promedio de las 4 corridas del diseño que caen en esa combinación de A, D y E."))
    s.append(P("**Lectura:**"))
    s.append(OL([
        f"**La media con mezcla más cercana a 460 dentro de la región es {n(top['mu'], 2)}** (A = 3 %, D = 90 °C, E = 200 l/min): queda {n(V['dist_460'], 1)} por debajo de 460, aunque dentro de la banda 440–480. "
        "El modelo no llega a 460 dentro de la región; salir de ella sería extrapolar.",
        f"**Pero esa media es el promedio de dos poblaciones separadas {n(V['brecha'], 2)} g/dm³:** los lotes de almidón bajo quedan en {n(top['bajo'], 0)} (por encima de 480) y los de almidón alto en {n(top['alto'], 0)} (por debajo de 440). "
        f"Centrar el promedio saca de tolerancia a los dos tipos de lote: el porcentaje dentro de tolerancia baja de {n(ce['pct'], 1)} % (condiciones actuales) a {n(top['pct'], 1)} %.",
        f"**En las condiciones actuales los lotes de almidón bajo ya están centrados** ({n(ce['bajo'], 2)}) y los de almidón alto no ({n(ce['alto'], 2)}).",
        f"**Con almidón bajo sí hay recetas que dan 460 casi exacto** (por ejemplo A = 1,8 % con lo demás actual: {n(V['R1'], 2)}); con almidón alto la mejor receta de la región da {n(top['alto'], 2)}: no alcanza.",
    ]))
    s.append(img("r2_campanas.png", "Figura 3. Dos poblaciones por receta (almidón bajo y alto, desviación S = 9,06) frente a la tolerancia 440–480. Izquierda: condiciones actuales. Derecha: la receta de media con mezcla más cercana a 460."))
    s.append(CAJA([
        f"La situación **no es tal cual la planteó la pregunta (i)**. El procedimiento es correcto, pero «la receta de media más cercana a 460» **empeora** el cumplimiento de la tolerancia, "
        f"porque la brecha entre lotes ({n(V['brecha'], 2)}) es más del doble del ancho de la tolerancia ({n(V['ancho_tol'], 0)}; {n(V['brecha_sobre_ancho'], 2)} veces) y ningún control la reduce. "
        "Una sola media no puede estar centrada para los dos tipos de lote a la vez. Por eso **no** se añadió al informe la sección de selección de receta: queda a su decisión.",
    ], titulo="Conclusión"))

    s.append(H4("(iii) Sí: para eso sirven las corridas de confirmación"))
    s.append(P(f"Se fija la receta y se calcula **antes** la predicción con su intervalo de predicción del 95 %, que es el rango donde caería una observación nueva con 95 % de probabilidad: "
               f"$\\hat y\\pm t_{{0{{,}}025;\\,26}}\\sqrt{{MS_E\\,(1+h_0)}}$, con $t_{{0{{,}}025;\\,26}}={m(V['t26'], 3)}$ y $h_0=\\mathbf x_0'\\mathbf x_0/32$ (el diseño es ortogonal, $X'X=32I$). "
               "Después se corre la receta con almidón bajo y con almidón alto y se mira si lo observado cae dentro de su intervalo."))
    s.append(P("Esas corridas **confirman que el modelo predice bien en esa receta**; no cambian la brecha entre lotes. Quedan 6 corridas (40 − 32 − 2, descontadas las dos de la prueba previa)."))

    s.append(H4("Opciones para decidir"))
    s.append(CAJA([
        "**A.** Añadir una sección corta «receta de media más cercana a 460» con A = 3 %, D = 90 °C, E = 200 l/min y media 445,29, declarando que **no mejora** la tolerancia.",
        "**B (recomendada).** Añadir una sección corta que muestre el procedimiento de dos pasos y la tabla de las 8 combinaciones, y concluya: la varianza transmitida no se puede reducir con los controles; mover la media con mezcla hacia 460 no ayuda; "
        "se recomienda mantener las condiciones actuales (que centran los lotes de almidón bajo) y actuar sobre la materia prima.",
        "**C.** No añadir nada y dejar solo la conclusión de que no hay interacciones control × ruido.",
        "Recomendación: **B**. Es la única que le dice al lector qué hacer con el resultado y deja constancia de por qué la receta «más cercana» no es la mejor.",
    ], titulo="A, B o C"))
    return "\n".join(s)


# =====================================================================================================  PUNTO 7
def punto7():
    s = ['<h2>Punto 7. Corridas de confirmación en el informe</h2>']
    s.append(CITA(["Qué hacer con las corridas de confirmación que quedaban pendientes en el informe."], "Qué pidió el usuario"))
    s.append(ESTADO(["Se borró del informe lo que quedaba: la sección sobre el uso de las 6 corridas, que estaba pendiente. La propuesta de abajo depende de la opción elegida en el punto 6."], "Qué se hizo en el informe"))
    s.append(P(f"Los intervalos de predicción de 95 % se calcularon con M1: $\\hat y\\pm{m(V['t26'], 3)}\\sqrt{{{m(mse1, 2)}(1+h_0)}}$. Para las condiciones actuales $h_0=2/32$; para las recetas en los vértices de A, D y E, $h_0=6/32$."))
    rows = [
        ["A", "3 con almidón bajo", "A = 3 %, D = 90 °C, E = 200 l/min", n(V["ip_ADEm_bajo"]["y"]), ip(V["ip_ADEm_bajo"])],
        ["A", "3 con almidón alto", "A = 3 %, D = 90 °C, E = 200 l/min", n(V["ip_ADEm_alto"]["y"]), ip(V["ip_ADEm_alto"])],
        ["B", "2 con almidón alto", "condiciones actuales", n(V["ip_centro_alto"]["y"]), ip(V["ip_centro_alto"])],
        ["B (ya corridas)", "2 con almidón bajo (prueba previa: " + n(V["prev"][0]) + " y " + n(V["prev"][1]) + ")", "condiciones actuales", n(V["ip_centro_bajo"]["y"]), ip(V["ip_centro_bajo"])],
        ["B", "4 en otra receta", "[PENDIENTE: receta]", "—", "—"],
        ["B (ejemplo)", "con almidón bajo / alto", "A = 1,8 %, lo demás actual", n(V["ip_R1_bajo"]["y"]) + " / " + n(V["ip_R1_alto"]["y"]), ip(V["ip_R1_bajo"]) + " / " + ip(V["ip_R1_alto"])],
    ]
    s.append(TABLA(["Opción", "Corridas", "Receta", "Predicción", "IP 95 %"], rows, cls="peq", left=(1, 2)))
    s.append(UL([
        f"**Si A:** 3 corridas con almidón bajo y 3 con almidón alto en A+ D+ E−. Las predicciones ({n(V['ip_ADEm_bajo']['y'])} y {n(V['ip_ADEm_alto']['y'])}) confirmarían que esa receta deja **fuera** de la banda 440–480 a los dos tipos de lote; "
        "el valor de la corrida estaría en comprobarlo, no en celebrar la media.",
        f"**Si B:** 2 corridas con almidón alto en las condiciones actuales (predicción {n(V['ip_centro_alto']['y'])}, IP {ip(V['ip_centro_alto'])}). Junto con las 2 de la prueba previa con almidón bajo ({n(V['prev'][0])} y {n(V['prev'][1])}, "
        f"ambas dentro del IP {ip(V['ip_centro_bajo'])} alrededor de {n(V['ip_centro_bajo']['y'])}) **confirman la brecha en el centro**. Las otras 4 irían en otra receta a elegir: [PENDIENTE: receta y reparto entre almidón bajo y alto].",
        "**Si C:** ninguna sección. Las 6 corridas quedarían sin usar como una reserva declarada.",
    ]))
    s.append(P("Todos los IP salen de `calculos_ronda2.py`; los de las condiciones actuales y el de la receta con A = 1,8 % se contrastaron con los que ya trae el archivo de resultados. "
               "La fila «B (ejemplo)» solo muestra cómo se vería un intervalo para una receta ya calculada en el análisis; no es una propuesta."))
    return "\n".join(s)


# =====================================================================================================  CIERRE y ANEXO
def abiertas():
    s = ["<h2>Decisiones que quedan abiertas</h2>"]
    s.append(OL([
        "**Opción A, B o C del punto 6** (se recomienda B).",
        "**Plan de las 6 corridas** (punto 7), que depende de la opción anterior. Si es B, falta elegir " + PEND("receta para las 4 corridas restantes").replace('<span class="pend">', '<span class="pend">') + ".",
        "**Confirmar que se quitan el R² de predicción y el PRESS del informe** (punto 4). Es reversible.",
        "**¿Se repone la recomendación de actuar sobre la materia prima** (especificar o segregar la harina por almidón)? Está ligada a la opción B del punto 6.",
    ]))
    return "\n".join(s)


def anexo():
    s = ["<h2>Anexo. Fuentes, citas y cifras recalculadas</h2>"]
    s.append(H4("Cifras"))
    s.append(P("Todas las cifras de los puntos 1, 2, 3, 4, 6 y 7 se recalcularon desde `codigo/analisis/resultados_analisis.json` (solo lectura) en `codigo/respuestas/calculos_ronda2.py`, "
               "con `assert` contra los valores dados en el encargo y tolerancia de redondeo. **Todas coincidieron.** "
               "Dos detalles de formato: los totales de la matriz del punto 1 se redondearon a la mitad hacia arriba (3,175 → 3,18; 2,525 → 2,53), y el porcentaje dentro de 440–480 se calcula con $S=9{,}06$."))
    s.append(H4("Citas que se verificaron en las fichas del repositorio"))
    s.append(UL([
        "Montgomery cap. 6, §6-5, subsección «Método de Lenth»: fórmulas de $s_0$, PSE, ME y SME; tabla de multiplicadores originales y ajustados para 7, 15 y 31 contrastes. La ficha no da número de página para esta subsección; se cita sección.",
        "Montgomery cap. 6, «Reglas y advertencias del autor»: principio de jerarquía. Cap. 8, ejemplo 8-6, tabla 8-18: D entra por AD.",
        "Montgomery cap. 10, §10-4, ec. 10-26 y 10-27: $R^2$ y $R^2$ ajustado.",
        "Montgomery cap. 11, §11-7.2 (págs. 488–500): modelo de respuesta, varianza transmitida (ec. 11-31 en su forma general) y procedimiento. La ficha da esas páginas solo para §11-7 completo.",
        "Diapositivas «Diseños Robustos.pdf»: 19 (dos pasos del «nominal es lo mejor»), 22 (factor de ajuste), 23, 24 y 28 (modelo de respuesta y varianza transmitida). Las leí en texto.",
    ]))
    s.append(H4("Lo que no se pudo verificar"))
    s.append(UL([
        "**Lenth (1989) como referencia original.** La ficha de Montgomery no trae el año; el 1989 viene del encargo.",
        "**Que Minitab estandarice el Pareto con el PSE de Lenth cuando no hay grados de libertad de error.** No hay Minitab aquí; se dice como tal.",
        "**Que Montgomery proponga el $R^2$ ajustado como criterio de selección de modelos y que Minitab lo reporte.** La ficha solo define el estadístico y su uso para detectar términos innecesarios; no se afirma más que eso.",
        "**El texto literal de los comentarios.** El encargo trae su sentido, no la cita; por eso los recuadros «Qué pidió el usuario» son resúmenes.",
    ]))
    s.append(P("Archivos de este documento: `codigo/respuestas/calculos_ronda2.py`, `figuras_respuestas_ronda2.py`, `render_respuestas_ronda2.py`, `build_respuestas_ronda2.sh`. "
               "Los de la primera ronda no se tocaron."))
    return "\n".join(s)


def build(figs, salida):
    global FIGS
    FIGS = figs
    cuerpo = "\n".join([portada(), lectura(), resumen(), punto1(), punto2(), punto3(), punto4(), punto5(), punto6(), punto7(), abiertas(), anexo()])
    h = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Respuestas a los comentarios del informe del taller — segunda ronda</title>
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
