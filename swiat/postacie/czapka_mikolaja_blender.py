# -*- coding: utf-8 -*-
"""Czapka Mikołaja dla mieszkańców (D-335, Karol 24.12.2026: „czapki wyglądają słabo, popraw ich modele”).

Uruchamia czapka_mikolaja.py:  blender -b --factory-startup --python czapka_mikolaja_blender.py -- <folder wyników>

Jedna gładka siatka z jedną mapą koloru (512 × 512): miękki materiał z zagięciem opadającym na bok, futrzany rant
dopasowany do kwadratowej głowy (superelipsa) i pompon. Układ jak w Roblox: x w prawo postaci, y w górę, −z przód;
zero = środek wierzchu głowy 1,6 × 1,45 studa. Blender dostaje (x, −z, y), eksport glTF wraca do układu y w górę.
"""
import math
import os
import random
import sys

import bpy
import numpy as np

WYJ = sys.argv[sys.argv.index("--") + 1]
os.makedirs(WYJ, exist_ok=True)
GW, GD = 1.60, 1.45  # głowa, do której czapka jest dopasowana
random.seed(24)


def szum(fale, amp):
    """Gładki szum okresowy w u i v (suma fal o losowych fazach) — kępki futra bez ostrych krawędzi."""
    lista = [(ku, kv, random.uniform(0, math.tau), random.uniform(0.6, 1.0)) for ku, kv in fale]
    norma = sum(w for *_, w in lista)
    return lambda u, v: amp * sum(w * math.sin(math.tau * (ku * u + kv * v) + f) for ku, kv, f, w in lista) / norma


def superelipsa(kat, a, b, n):
    c, s = math.cos(kat), math.sin(kat)
    r = (abs(c / a) ** n + abs(s / b) ** n) ** (-1.0 / n)
    return r * c, r * s


W, S, UV = [], [], []  # wierzchołki, ściany, UV narożników


def siatka(punkt, nu, nv, ramka, zawin_v=False, odwrotnie=False):
    """Siatka nu × nv z funkcji punkt(u, v); u zawsze się zamyka. UV w ramce (u0, v0, u1, v1) mapy koloru."""
    i0 = len(W)
    rz = nv if zawin_v else nv + 1
    for j in range(rz):
        for i in range(nu):
            W.append(punkt(i / nu, j / nv))
    u0, v0, u1, v1 = ramka
    for j in range(nv):
        for i in range(nu):
            a, b = i0 + j * nu + i, i0 + j * nu + (i + 1) % nu
            c, d = i0 + ((j + 1) % rz) * nu + (i + 1) % nu, i0 + ((j + 1) % rz) * nu + i
            q = [a, b, c, d]
            t = [(i / nu, j / nv), ((i + 1) / nu, j / nv), ((i + 1) / nu, (j + 1) / nv), (i / nu, (j + 1) / nv)]
            if odwrotnie:
                q.reverse()
                t.reverse()
            S.append(q)
            UV.append([(u0 + (u1 - u0) * x, v0 + (v1 - v0) * y) for x, y in t])


# ---------------------------------------------------------------- materiał: tuleja wzdłuż krzywej z zagięciem na bok
OS = np.array([  # x, y, z środka przekroju; czapka idzie w górę, łamie się i opada na prawą stronę postaci
    (0.00, -0.02, 0.00), (0.00, 0.26, 0.01), (0.03, 0.56, 0.04), (0.14, 0.86, 0.07), (0.39, 1.09, 0.09),
    (0.73, 1.14, 0.08), (1.02, 1.00, 0.05), (1.20, 0.72, 0.02), (1.30, 0.46, 0.00)])
PROM = np.array([  # pół szerokości w płaszczyźnie zagięcia, pół głębokości, wykładnik superelipsy (6 = kwadratowa głowa)
    (0.90, 0.83, 6.0), (0.88, 0.81, 4.6), (0.78, 0.73, 3.2), (0.64, 0.61, 2.5), (0.48, 0.48, 2.2),
    (0.37, 0.38, 2.0), (0.285, 0.295, 2.0), (0.21, 0.215, 2.0), (0.14, 0.14, 2.0)])


def krzywa(tab, t):
    """Catmull-Rom przez punkty tabeli, t w 0…1; druga wartość to pochodna."""
    n = len(tab) - 1
    x = min(max(t, 0.0), 1.0) * n
    k = min(int(x), n - 1)
    f = x - k
    p1, p2 = tab[k], tab[k + 1]
    p0 = tab[k - 1] if k > 0 else 2 * p1 - p2
    p3 = tab[k + 2] if k + 2 <= n else 2 * p2 - p1
    a, b, c = 2 * p0 - 5 * p1 + 4 * p2 - p3, 3 * p1 - p0 - 3 * p2 + p3, p2 - p0
    return 0.5 * (2 * p1 + c * f + a * f * f + b * f ** 3), 0.5 * (c + 2 * a * f + 3 * b * f * f)


def fala(t, srodek, szer):
    return math.exp(-((t - srodek) / szer) ** 2)


def fald(u, t):
    """Fałdy materiału: ujemne = wgłębienie. Poprzeczne zmarszczki po wewnętrznej stronie zagięcia i miękkie zwisy."""
    kat = math.tau * u
    wewn = max(0.0, math.cos(kat)) ** 1.5  # strona zagięcia (ku +x)
    zewn = max(0.0, -math.cos(kat))
    f = -0.052 * wewn * (fala(t, 0.27, 0.035) + 0.9 * fala(t, 0.385, 0.03) + 0.7 * fala(t, 0.485, 0.028))
    f += 0.034 * wewn * (fala(t, 0.325, 0.03) + 0.8 * fala(t, 0.435, 0.025))
    skos = t + 0.05 * math.sin(kat)
    f += -0.030 * (0.35 + 0.65 * zewn) * fala(skos, 0.24, 0.03) + 0.022 * zewn * fala(skos, 0.17, 0.04)
    f += -0.030 * abs(math.sin(kat)) ** 2 * fala(t + 0.04 * math.cos(kat), 0.33, 0.028)
    f += 0.018 * math.sin(3 * kat + 0.7) * fala(t, 0.14, 0.1)
    return f


def material(u, t):
    p, d = krzywa(OS, t)
    (rx, rz, n), _ = krzywa(PROM, t)
    d = d / np.linalg.norm(d)
    bok = np.cross(d, np.array([0.0, 0.0, 1.0]))  # na dole = +x
    bok /= np.linalg.norm(bok)
    glab = np.cross(bok, d)
    a, b = superelipsa(math.tau * u, rx, rz, max(n, 2.0))
    r = math.hypot(a, b)
    k = 1 + fald(u, t) / max(r, 0.2) * min(1.0, r / 0.35)
    return tuple(p + bok * a * k - glab * b * k)


siatka(material, 40, 34, (0.01, 0.01, 0.99, 0.60), odwrotnie=False)

# ---------------------------------------------------------------- futrzany rant wokół kwadratowej głowy
kepki = szum([(17, 1), (23, -1), (29, 2), (13, -2), (37, 1)], 0.052)
garby = szum([(9, 1), (11, -1), (7, 0)], 0.030)


def rant(u, v):
    kat = math.tau * u
    a, b = superelipsa(kat, GW / 2 + 0.115, GD / 2 + 0.115, 5.0)
    nx, nz = np.sign(a) * abs(a / (GW / 2)) ** 4, np.sign(b) * abs(b / (GD / 2)) ** 4
    q = math.hypot(nx, nz)
    nx, nz = nx / q, nz / q
    f = math.tau * v
    g = 1 + (kepki(u, v) + garby(u, v)) / 0.22
    h, w = 0.255 * g * math.sin(f), 0.205 * g * math.cos(f)
    return a + nx * w, 0.05 + h + 0.018 * math.sin(2 * kat + 0.5), b + nz * w


siatka(rant, 84, 12, (0.01, 0.62, 0.99, 0.80), zawin_v=True, odwrotnie=True)

# ---------------------------------------------------------------- pompon
puch = szum([(5, 2), (7, -2), (4, 3), (9, 1), (6, -3)], 0.040)
SRODEK = np.array([1.37, 0.20, 0.0])


def pompon(u, v):
    f = math.pi * (v - 0.5)
    z = math.sin(math.pi * v)
    r = 0.325 + puch(u, v) * z
    kat = math.tau * u
    return (SRODEK[0] + r * math.cos(f) * math.cos(kat), SRODEK[1] + r * math.sin(f),
            SRODEK[2] + r * math.cos(f) * math.sin(kat))


siatka(pompon, 26, 16, (0.01, 0.82, 0.99, 0.99), odwrotnie=True)

# ---------------------------------------------------------------- mapa koloru
R = 512
mapa = np.zeros((R, R, 3), np.float32)


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


CZERWONY, CIEMNY, JASNY = rgb("#D92B34"), rgb("#8E1426"), rgb("#F2524E")
BIEL, CIEN_F, BLASK_F = rgb("#F7F5F2"), rgb("#C9D3E6"), rgb("#FFFFFF")


def wiersze(v0, v1):
    return range(int(v0 * R), int(v1 * R))


for y in wiersze(0.0, 0.61):
    t = min(max((y / R - 0.01) / 0.59, 0), 1)
    for x in range(R):
        u = (x / R - 0.01) / 0.98
        f = fald(u, t)
        k = CZERWONY + (JASNY - CZERWONY) * min(1, max(0, f * 14)) * 0.75
        cien = min(1, max(0, -f * 15)) * 0.72 + 0.62 * fala(t, 0.045, 0.05) + 0.30 * fala(t, 1.0, 0.05)
        k = k + (CIEMNY - k) * min(cien, 0.85)
        mapa[y, x] = k + (JASNY - k) * 0.22 * fala(t, 0.58, 0.16) * max(0, -math.cos(math.tau * u))
for v0, v1, funkcja, amp in ((0.61, 0.81, lambda u, v: kepki(u, v) + garby(u, v), 0.045), (0.81, 1.0, puch, 0.026)):
    r0, r1 = (0.62, 0.80) if v0 < 0.8 else (0.82, 0.99)
    for y in wiersze(v0, v1):
        v = min(max((y / R - r0) / (r1 - r0), 0), 1)
        for x in range(R):
            u = (x / R - 0.01) / 0.98
            f = funkcja(u, v) / amp
            k = BIEL + (BLASK_F - BIEL) * min(1, max(0, f))
            dol = 0.30 * max(0, -math.sin(math.tau * v)) if v0 < 0.8 else 0.32 * max(0, 0.45 - v) / 0.45
            mapa[y, x] = k + (CIEN_F - k) * min(0.85, 0.62 * max(0, -f) + dol)

obraz = bpy.data.images.new("czapka_kolor", R, R, alpha=False)
obraz.colorspace_settings.name = "sRGB"
piksele = np.ones((R, R, 4), np.float32)
piksele[..., :3] = np.clip(mapa, 0, 1)
obraz.pixels.foreach_set(piksele.ravel())
obraz.filepath_raw = os.path.join(WYJ, "czapka_mikolaja_kolor.png")
obraz.file_format = "PNG"
obraz.save()
obraz.pack()

# ---------------------------------------------------------------- obiekt i eksport
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
me = bpy.data.meshes.new("CzapkaMikolaja")
me.from_pydata([(x, -z, y) for x, y, z in W], [], S)
uv = me.uv_layers.new(name="UVMap")
for wielokat, naroza in zip(me.polygons, UV):
    for li, w in zip(wielokat.loop_indices, naroza):
        uv.data[li].uv = w
me.validate()
ob = bpy.data.objects.new("CzapkaMikolaja", me)
bpy.context.collection.objects.link(ob)
bpy.context.view_layer.objects.active = ob
ob.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.object.mode_set(mode="OBJECT")
for w in me.polygons:
    w.use_smooth = True
mat = bpy.data.materials.new("Czapka")
mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Roughness"].default_value = 0.85
tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
tex.image = obraz
mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
me.materials.append(mat)
me.calc_loop_triangles()
xs = np.array(W)
print("CZAPKA trojkaty", len(me.loop_triangles), "min", xs.min(0).round(3).tolist(), "max", xs.max(0).round(3).tolist())
bpy.ops.export_scene.gltf(filepath=os.path.join(WYJ, "czapka_mikolaja.glb"), export_format="GLB", use_selection=True,
                          export_animations=False)

# ---------------------------------------------------------------- plansza: czapka na głowie z klocków, cztery widoki


def klocek(nazwa, rozmiar, srodek, barwa, zaokr=0.06):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(srodek[0], -srodek[2], srodek[1]))
    o = bpy.context.object
    o.name = nazwa
    o.scale = (rozmiar[0], rozmiar[2], rozmiar[1])
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.segments = min(zaokr, min(rozmiar) * 0.3), 3
    m = bpy.data.materials.new(nazwa)
    m.use_nodes = True
    k = rgb(barwa)
    lin = [float(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in k]
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*lin, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
    o.data.materials.append(m)


klocek("glowa", (GW, 1.5, GD), (0, -0.75, 0), "#E9B58C")
for z in (-1, 1):
    klocek("oko", (0.20, 0.30, 0.08), (0.27 * z, -0.65, -0.75), "#2B2320", 0.02)
    klocek("brew", (0.38, 0.13, 0.10), (0.28 * z, -0.42, -0.75), "#6B3F22", 0.02)
klocek("nos", (0.20, 0.20, 0.12), (0, -0.79, -0.77), "#D99A70", 0.03)
klocek("usta", (0.60, 0.10, 0.06), (0, -1.13, -0.75), "#8A3B32", 0.02)
klocek("tulow", (1.9, 1.0, 1.1), (0, -2.05, 0), "#7A4A2B")

sc = bpy.context.scene
for nazwa in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "CYCLES"):
    try:
        sc.render.engine = nazwa
        break
    except TypeError:
        pass
sc.view_settings.view_transform = "Standard"
swiat = bpy.data.worlds.new("w")
sc.world = swiat
swiat.use_nodes = True
swiat.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.70, 0.85, 1)
swiat.node_tree.nodes["Background"].inputs[1].default_value = 0.75
sl = bpy.data.objects.new("slonce", bpy.data.lights.new("slonce", "SUN"))
sl.data.energy, sl.data.angle = 2.6, 0.2
sl.rotation_euler = (math.radians(-50), 0, math.radians(28))
bpy.context.collection.objects.link(sl)
kam = bpy.data.objects.new("kam", bpy.data.cameras.new("kam"))
kam.data.lens = 60
bpy.context.collection.objects.link(kam)
sc.camera = kam
cel = bpy.data.objects.new("cel", None)
cel.location = (0.12, 0, -0.1)
bpy.context.collection.objects.link(cel)
tr = kam.constraints.new("TRACK_TO")
tr.target, tr.track_axis, tr.up_axis = cel, "TRACK_NEGATIVE_Z", "UP_Y"
sc.render.resolution_x = sc.render.resolution_y = 560
for i, (az, el) in enumerate(((0, 8), (38, 14), (-45, 12), (180, 14))):
    a, e = math.radians(az), math.radians(el)
    kam.location = (0.12 + 6.6 * math.sin(a) * math.cos(e), 6.6 * math.cos(a) * math.cos(e), -0.1 + 6.6 * math.sin(e))
    sc.render.filepath = os.path.join(WYJ, "_widok%d.png" % i)
    bpy.ops.render.render(write_still=True)
print("CZAPKA gotowe")
