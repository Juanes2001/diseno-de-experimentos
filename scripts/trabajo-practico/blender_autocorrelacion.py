"""Animación en Blender del proceso de autocorrelación de intensidad (esquema, no a escala).

Uso (Blender en segundo plano):
  blender -b -P blender_autocorrelacion.py -- <carpeta_salida> [fotograma ...]

Sin fotogramas: renderiza toda la animación como PNG (f_0001.png ...) y guarda autocorrelacion.blend.
Con fotogramas: renderiza solo esos (prueba_NNNN.png).

Qué muestra: un pulso sale del láser, el cubo divisor lo parte en dos copias, una recorre el brazo fijo (tres
espejos) y la otra el brazo móvil (retrorreflector sobre la platina del micrómetro). La lente cruza las dos copias
en el cristal: solo si llegan a la vez se genera segundo armónico (destello azul), que es lo que lee el detector.
La platina avanza un paso (10 µm = 66,7 fs de retardo) y se repite: los 21 puntos dibujan la traza A(τ).
La forma de la traza es la autocorrelación de un pulso sech² de 213 fs (media medida a 5 A).
"""
import math
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "."
PRUEBA = [int(a) for a in argv[1:]]

# ------------------------------------------------------------------ parámetros
FPS = 24
N = 21                      # posiciones del micrómetro
PASO_FS = 66.713            # retardo por paso de 10 µm
TAU_P = 213.0               # fs, ancho del pulso (sech²)
FS_A_U = 0.45 / TAU_P       # unidades de escena por fs de retardo (camino)
F_PASO = 44                 # fotogramas por posición
V = 0.5                     # unidades por fotograma
F_FINAL = 72                # fotogramas de cierre
Z = 0.5                     # altura de los haces
TOTAL = N * F_PASO + F_FINAL

LASER, CUBO, CRISTAL = Vector((-3, 3.5, Z)), Vector((-3, 0, Z)), Vector((-7.5, -1.5, Z))
X_RETRO0 = 1.0
TAUS = [(i - (N - 1) / 2) * PASO_FS for i in range(N)]
DELTAS = [t * FS_A_U / 2 for t in TAUS]          # desplazamiento de la platina (el camino cambia 2Δ)


def ac_sech2(tau):
    u = 1.7627 * tau / TAU_P
    if abs(u) < 1e-6:
        return 1.0
    return 3 * (u / math.tanh(u) - 1) / math.sinh(u) ** 2


SENAL = [ac_sech2(t) for t in TAUS]

# ------------------------------------------------------------------ escena
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        sc.render.engine = eng
        break
    except TypeError:
        pass
sc.render.resolution_x, sc.render.resolution_y, sc.render.fps = 1280, 720, FPS
sc.frame_start, sc.frame_end = 1, TOTAL
try:
    sc.eevee.taa_render_samples = 16
except Exception:
    pass
sc.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("mundo")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.022, 0.03, 1)
sc.world = w


def mat(nombre, color, emision=0.0, alpha=1.0):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    if emision > 0:
        sh = nt.nodes.new("ShaderNodeEmission")
        sh.inputs["Color"].default_value = (*color, 1)
        sh.inputs["Strength"].default_value = emision
    else:
        sh = nt.nodes.new("ShaderNodeBsdfPrincipled")
        sh.inputs["Base Color"].default_value = (*color, 1)
        sh.inputs["Roughness"].default_value = 0.45
        if alpha < 1:
            sh.inputs["Alpha"].default_value = alpha
            try:
                m.blend_method = "BLEND"
            except Exception:
                pass
            try:
                m.surface_render_method = "BLENDED"
            except Exception:
                pass
    nt.links.new(sh.outputs[0], out.inputs["Surface"])
    return m


M_MESA = mat("mesa", (0.045, 0.05, 0.065))
M_METAL = mat("metal", (0.55, 0.57, 0.62))
M_OSC = mat("oscuro", (0.12, 0.13, 0.16))
M_VIDRIO = mat("vidrio", (0.55, 0.8, 0.95), alpha=0.45)
M_HAZ = mat("haz", (1.0, 0.12, 0.08), emision=0.9)
M_PULSO = mat("pulso", (1.0, 0.35, 0.2), emision=9.0)
M_AZUL = mat("azul", (0.2, 0.5, 1.0), emision=10.0)
M_HAZ_AZUL = mat("haz_azul", (0.2, 0.5, 1.0), emision=3.0)
M_TEXTO = mat("texto", (0.92, 0.93, 0.96), emision=1.0)
M_TEXTO2 = mat("texto2", (0.55, 0.6, 0.7), emision=1.0)
M_PUNTO = mat("punto", (1.0, 0.8, 0.15), emision=4.0)
M_CURVA = mat("curva", (0.35, 0.6, 1.0), emision=2.5)
M_FILTRO = mat("filtro", (0.25, 0.45, 0.95), alpha=0.6)
M_BBO = mat("bbo", (0.75, 0.95, 0.85), alpha=0.7)
M_LASER = mat("laser", (0.5, 0.1, 0.12))


def caja(nombre, centro, tam, material, rot_z=0.0, padre=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=centro)
    o = bpy.context.object
    o.name = nombre
    o.scale = tam
    o.rotation_euler[2] = rot_z
    o.data.materials.append(material)
    if padre:
        o.parent = padre
        o.matrix_parent_inverse = padre.matrix_world.inverted()
    return o


def esfera(nombre, centro, r, material):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=centro, segments=24, ring_count=12)
    o = bpy.context.object
    o.name = nombre
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    return o


def tramo(nombre, a, b, material, r=0.035):
    """Cilindro de a a b con el origen en a y longitud = escala X (para poder animarla)."""
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=1, vertices=12, location=(0, 0, 0))
    o = bpy.context.object
    o.name = nombre
    for v in o.data.vertices:                      # eje del cilindro: de Z a X, con un extremo en el origen
        x, y, z = v.co
        v.co = (z + 0.5, y, x)
    o.location = a
    o.rotation_euler[2] = math.atan2(d.y, d.x)
    o.scale = (d.length, 1, 1)
    o.data.materials.append(material)
    return o


def texto(nombre, s, pos, tam=0.36, material=None, centro=False):
    cu = bpy.data.curves.new(nombre, "FONT")
    cu.body = s
    cu.size = tam
    if centro:
        cu.align_x = "CENTER"
    o = bpy.data.objects.new(nombre, cu)
    o.location = pos
    cu.materials.append(material or M_TEXTO)
    sc.collection.objects.link(o)
    return o


def clave(o, prop, f):
    o.keyframe_insert(prop, frame=f)


def lineal(o):
    ad = o.animation_data
    if not ad or not ad.action:
        return
    curvas = []
    try:
        curvas = list(ad.action.fcurves)
    except Exception:
        for capa in ad.action.layers:
            for tira in capa.strips:
                for cb in tira.channelbags:
                    curvas += list(cb.fcurves)
    for fc in curvas:
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"


def visible_entre(o, f0, f1):
    """Oculto salvo en [f0, f1)."""
    o.hide_render = True
    clave(o, "hide_render", 1)
    o.hide_render = False
    clave(o, "hide_render", f0)
    o.hide_render = True
    clave(o, "hide_render", f1)


# ------------------------------------------------------------------ mesa y óptica
caja("mesa", (-2.75, -1.6, -0.05), (24, 15, 0.1), M_MESA)
caja("laser", (-3, 4.6, Z), (1.3, 2.0, 0.9), M_LASER)
caja("cubo", CUBO, (0.9, 0.9, 0.9), M_VIDRIO)
caja("cubo_diag", CUBO, (1.2, 0.03, 0.88), M_METAL, rot_z=math.radians(-45))


def espejo(nombre, p, ang, padre=None):
    return caja(nombre, (p[0], p[1], Z), (0.9, 0.08, 0.8), M_METAL, rot_z=math.radians(ang), padre=padre)


espejo("f1", (-3, -5.5), -45)
espejo("f2", (-4.5, -5.5), 45)
espejo("f3", (-4.5, -2), -45)
# brazo móvil: platina con dos espejos (retrorreflector) y micrómetro
platina = caja("platina", (X_RETRO0 + 0.35, -0.5, 0.12), (1.9, 2.3, 0.24), M_OSC)
espejo("m1", (X_RETRO0, 0), -45, padre=platina)
espejo("m2", (X_RETRO0, -1), 45, padre=platina)
caja("riel", (X_RETRO0 + 0.35, -0.5, 0.03), (4.2, 1.5, 0.06), M_METAL)
bpy.ops.mesh.primitive_cylinder_add(radius=0.16, depth=1.3, location=(X_RETRO0 + 2.2, -0.5, 0.3), rotation=(0, math.pi / 2, 0))
mic = bpy.context.object
mic.name = "micrometro"
mic.data.materials.append(M_METAL)
mic.parent = platina
mic.matrix_parent_inverse = platina.matrix_world.inverted()
# lente, cristal, filtro, detector
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(-5.5, -1.5, Z), segments=32, ring_count=16)
lente = bpy.context.object
lente.name = "lente"
lente.scale = (0.14, 0.95, 0.55)
lente.data.materials.append(M_VIDRIO)
bpy.ops.object.shade_smooth()
caja("cristal", CRISTAL, (0.22, 0.6, 0.6), M_BBO)
caja("filtro", (-8.4, -1.5, Z), (0.08, 1.3, 0.8), M_FILTRO)
caja("detector", (-9.6, -1.5, Z), (0.8, 0.9, 0.8), M_OSC)

# ------------------------------------------------------------------ haces (estáticos y del brazo móvil)
tramo("h_laser", LASER, CUBO, M_HAZ)
tramo("h_f1", CUBO, (-3, -5.5, Z), M_HAZ)
tramo("h_f2", (-3, -5.5, Z), (-4.5, -5.5, Z), M_HAZ)
tramo("h_f3", (-4.5, -5.5, Z), (-4.5, -2, Z), M_HAZ)
tramo("h_f4", (-4.5, -2, Z), (-5.5, -2, Z), M_HAZ)
tramo("h_f5", (-5.5, -2, Z), CRISTAL, M_HAZ)
tramo("h_f6", CRISTAL, (-8.36, -1.31, Z), M_HAZ)
tramo("h_m4", (-5.5, -1, Z), CRISTAL, M_HAZ)
tramo("h_m5", CRISTAL, (-8.36, -1.69, Z), M_HAZ)
h_m1 = tramo("h_m1", CUBO, (X_RETRO0, 0, Z), M_HAZ)                 # del cubo al retrorreflector (longitud animada)
h_m3 = tramo("h_m3", (-5.5, -1, Z), (X_RETRO0, -1, Z), M_HAZ)        # de la lente al retrorreflector (longitud animada)
h_m2 = tramo("h_m2", (X_RETRO0, 0, Z), (X_RETRO0, -1, Z), M_HAZ)
h_m2.parent = platina
h_m2.matrix_parent_inverse = platina.matrix_world.inverted()
shg = tramo("h_shg", CRISTAL, (-9.2, -1.5, Z), M_HAZ_AZUL, r=0.06)

# ------------------------------------------------------------------ rótulos
ROT = [("Láser de femtosegundos", (-2.2, 4.45, 0.02)), ("Cubo divisor", (-2.35, 0.55, 0.02)),
       ("Brazo móvil: retrorreflector\nsobre el micrómetro", (-1.2, 1.25, 0.02)), ("Brazo fijo", (-2.7, -4.0, 0.02)),
       ("Lente", (-5.95, -0.15, 0.02)), ("Cristal BBO", (-8.35, -2.75, 0.02)), ("Filtro", (-8.8, -0.45, 0.02)),
       ("Detector", (-10.4, -2.55, 0.02))]
for i, (s, p) in enumerate(ROT):
    texto(f"rot{i}", s, p, 0.33, M_TEXTO2)
texto("titulo", "Autocorrelación de intensidad: el pulso se mide a sí mismo", (-2.75, 5.75, 0.02), 0.5, M_TEXTO, centro=True)

# ------------------------------------------------------------------ gráfica A(τ)
GX0, GY0, GW, GH = -1.3, -6.6, 5.2, 3.3
caja("eje_x", (GX0 + GW / 2, GY0, 0.02), (GW, 0.03, 0.02), M_TEXTO2)
caja("eje_y", (GX0, GY0 + GH / 2, 0.02), (0.03, GH, 0.02), M_TEXTO2)
texto("g_tit", "Señal de segundo armónico (detector)", (GX0 + GW / 2, GY0 + GH + 0.35, 0.02), 0.34, M_TEXTO, centro=True)
texto("g_x", "retardo entre las dos copias (fs)", (GX0 + GW / 2, GY0 - 0.85, 0.02), 0.3, M_TEXTO2, centro=True)
T_MAX = 760.0
gx = lambda t: GX0 + GW * (t + T_MAX) / (2 * T_MAX)
gy = lambda a: GY0 + 0.12 + (GH - 0.35) * a
for t in (-600, -300, 0, 300, 600):
    caja(f"tick{t}", (gx(t), GY0 - 0.08, 0.02), (0.02, 0.16, 0.02), M_TEXTO2)
    texto(f"tk{t}", f"{t:+d}".replace("+0", "0").replace("-", "−"), (gx(t), GY0 - 0.45, 0.02), 0.24, M_TEXTO2, centro=True)

# ------------------------------------------------------------------ animación
p0 = esfera("pulso", LASER, 0.2, M_PULSO)
pm = esfera("pulso_movil", CUBO, 0.16, M_PULSO)
pf = esfera("pulso_fijo", CUBO, 0.16, M_PULSO)
dest = esfera("destello", CRISTAL, 0.5, M_AZUL)
for o in (p0, pm, pf, dest):
    o.scale = (0, 0, 0)
    clave(o, "scale", 1)
shg.scale = (shg.scale[0], 0, 0)
clave(shg, "scale", 1)


def recorre(o, puntos, f_ini, tam=1.0):
    """Mueve o por la polilínea a velocidad V desde f_ini; devuelve los fotogramas de paso por cada vértice."""
    f = f_ini
    fs = [f]
    o.location = puntos[0]
    o.scale = (0, 0, 0)
    clave(o, "scale", f - 0.01)
    o.scale = (tam, tam, tam)
    clave(o, "scale", f)
    clave(o, "location", f)
    for a, b in zip(puntos[:-1], puntos[1:]):
        f += (Vector(b) - Vector(a)).length / V
        o.location = b
        clave(o, "location", f)
        fs.append(f)
    clave(o, "scale", f)
    o.scale = (0, 0, 0)
    clave(o, "scale", f + 0.01)
    return fs


L_SHG = shg.scale[0]
for i in range(N):
    f0 = 1 + i * F_PASO
    d = DELTAS[i]
    xr = X_RETRO0 + d
    # platina y haces del brazo móvil en su posición durante todo el paso
    for f in (f0, f0 + F_PASO - 4):
        platina.location.x = xr + 0.35
        clave(platina, "location", f)
        h_m1.scale.x = xr - CUBO.x
        clave(h_m1, "scale", f)
        h_m3.scale.x = xr + 5.5
        clave(h_m3, "scale", f)
    # pulso del láser al cubo
    fs = recorre(p0, [LASER, CUBO], f0 + 2)
    fc = fs[-1]
    # copias
    fm = recorre(pm, [CUBO, (xr, 0, Z), (xr, -1, Z), (-5.5, -1, Z), CRISTAL, (-8.36, -1.69, Z)], fc)
    ff = recorre(pf, [CUBO, (-3, -5.5, Z), (-4.5, -5.5, Z), (-4.5, -2, Z), (-5.5, -2, Z), CRISTAL, (-8.36, -1.31, Z)], fc)
    f_m, f_f = fm[4], ff[5]
    assert abs((f_m - f_f) * V - 2 * d) < 1e-6          # la diferencia de llegada es el retardo
    fx = (f_m + f_f) / 2
    a = SENAL[i]
    # destello y haz azul proporcionales al solapamiento
    for o, pico, cero in ((dest, (0.25 + 0.9 * a,) * 3 if a > 0.02 else (0, 0, 0), (0, 0, 0)),
                          (shg, (L_SHG, 0.3 + 1.6 * a, 0.3 + 1.6 * a) if a > 0.02 else (L_SHG, 0, 0), (L_SHG, 0, 0))):
        o.scale = cero
        clave(o, "scale", fx - 2.5)
        o.scale = pico
        clave(o, "scale", fx)
        clave(o, "scale", fx + 1.5)
        o.scale = cero
        clave(o, "scale", fx + 4.5)
    # punto de la traza y texto del retardo
    pt = esfera(f"pt{i:02d}", (gx(TAUS[i]), gy(a), 0.06), 0.085, M_PUNTO)
    pt.scale = (0, 0, 0)
    clave(pt, "scale", fx + 1)
    pt.scale = (1.8, 1.8, 1.8)
    clave(pt, "scale", fx + 3)
    pt.scale = (1, 1, 1)
    clave(pt, "scale", fx + 6)
    lineal(pt)
    tt = texto(f"ret{i:02d}", f"posición {i + 1} de {N}   ·   retardo = {TAUS[i]:+.0f} fs".replace("-", "−"),
               (GX0 + GW / 2, GY0 - 1.45, 0.02), 0.34, M_PUNTO, centro=True)
    visible_entre(tt, f0, f0 + F_PASO)

for o in (p0, pm, pf, dest, shg, platina, h_m1, h_m3):
    lineal(o)

# cierre: curva teórica y mensaje
f_fin = 1 + N * F_PASO
cu = bpy.data.curves.new("traza", "CURVE")
cu.dimensions = "3D"
sp = cu.splines.new("POLY")
NP = 160
sp.points.add(NP - 1)
for k in range(NP):
    t = -T_MAX * 0.95 + 2 * T_MAX * 0.95 * k / (NP - 1)
    sp.points[k].co = (gx(t), gy(ac_sech2(t)), 0.04, 1)
cu.bevel_depth = 0.025
cu.materials.append(M_CURVA)
oc = bpy.data.objects.new("traza", cu)
sc.collection.objects.link(oc)
visible_entre(oc, f_fin + 6, TOTAL + 1)
fin = texto("fin", "21 posiciones → traza A(τ).   Ancho de la traza × 0,65 = ancho del pulso",
            (GX0 + GW / 2, GY0 - 1.45, 0.02), 0.34, M_TEXTO, centro=True)
visible_entre(fin, f_fin, TOTAL + 1)

# ------------------------------------------------------------------ cámara y luz
cam_d = bpy.data.cameras.new("cam")
cam_d.type = "ORTHO"
cam_d.ortho_scale = 22.5
cam = bpy.data.objects.new("cam", cam_d)
sc.collection.objects.link(cam)
obj = Vector((-2.75, -1.35, 0))
cam.location = obj + Vector((0, -7.5, 22))
cam.rotation_euler = (obj - cam.location).to_track_quat("-Z", "Y").to_euler()
sc.camera = cam
sol = bpy.data.lights.new("sol", "SUN")
sol.energy = 2.5
so = bpy.data.objects.new("sol", sol)
so.rotation_euler = (math.radians(35), math.radians(15), math.radians(30))
sc.collection.objects.link(so)

# ------------------------------------------------------------------ render
sc.render.image_settings.file_format = "PNG"
if PRUEBA:
    for f in PRUEBA:
        sc.frame_set(f)
        sc.render.filepath = f"{OUT}/prueba_{f:04d}.png"
        bpy.ops.render.render(write_still=True)
else:
    bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/autocorrelacion.blend")
    sc.render.filepath = f"{OUT}/f_"
    bpy.ops.render.render(animation=True)
print("LISTO", TOTAL, "fotogramas")
