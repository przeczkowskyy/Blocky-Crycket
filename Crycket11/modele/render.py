# -*- coding: utf-8 -*-
"""Rendery do planszy porównawczej (Workbench, obwódka jak na ikonach, przezroczyste tło)."""
import math
import os
import re
import bpy
from mathutils import Vector as V

C11 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _b(p):
    return (p[0], -p[2], p[1])  # Roblox → Blender


def _lin(h):
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return out + [1.0]


def _scena():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.exposure = 0.55
    sh = sc.display.shading
    sh.light = "STUDIO"
    sh.color_type = "MATERIAL"
    sh.show_object_outline = True
    sh.object_outline_color = (0.015, 0.01, 0.05)
    sh.show_specular_highlight = True
    sc.display.render_aa = "8"
    return sc


def _obiekt(nazwa, v, t, neon, przesun=(0, 0, 0), skala=1.0):
    me = bpy.data.meshes.new(nazwa)
    pkt = [_b((V(p) / 1000 * skala + V(przesun))) for p in v]
    me.from_pydata(pkt, [], [x[:3] for x in t])
    barwy = []
    for x in t:
        if x[3] not in barwy:
            barwy.append(x[3])
    for h in barwy:
        mat = bpy.data.materials.new(h)
        mat.diffuse_color = _lin(h)
        mat.roughness = 0.35
        me.materials.append(mat)
    for f, x in zip(me.polygons, t):
        f.material_index = barwy.index(x[3])
        f.use_smooth = True
    ob = bpy.data.objects.new(nazwa, me)
    bpy.context.collection.objects.link(ob)
    return ob


def _zdjecie(sc, plik, az, el, roz, margines=1.06):
    """az 0 = od przodu modelu (kamera po −Z), 90 = od prawej (+X), 180 = od tyłu."""
    pkt = [ob.matrix_world @ v.co for ob in sc.collection.all_objects if ob.type == "MESH" for v in ob.data.vertices]
    a, e = math.radians(az), math.radians(el)
    k = V((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))  # do kamery (Blender: przód modelu = +Y)
    q = k.to_track_quat("Z", "Y")
    M = q.to_matrix()
    loc = [M.transposed() @ p for p in pkt]
    lo = V((min(p.x for p in loc), min(p.y for p in loc), 0))
    hi = V((max(p.x for p in loc), max(p.y for p in loc), max(p.z for p in loc)))
    cam = bpy.data.cameras.new("k")
    cam.type = "ORTHO"
    w, h = hi.x - lo.x, hi.y - lo.y
    W, H = roz
    cam.ortho_scale = max(w, h * W / H) * margines if W >= H else max(h, w * H / W) * margines
    ob = bpy.data.objects.new("k", cam)
    sc.collection.objects.link(ob)
    ob.rotation_euler = q.to_euler()
    ob.location = M @ V(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, hi.z + 10))
    sc.camera = ob
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.filepath = plik
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(ob)


def model(folder, ident, siatki, kat):
    os.makedirs(kat, exist_ok=True)
    sc = _scena()
    for i, (kosc, neon, v, t) in enumerate(siatki):
        _obiekt("%s%d" % (ident, i), v, t, neon)
    if folder == "Buty":
        for n, az, el in (("bok", 90, 8), ("34", 38, 22), ("tyl", 180, 24)):
            _zdjecie(sc, os.path.join(kat, "%s_%s.png" % (ident, n)), az, el, (360, 300))
    elif folder == "Bramki":
        for n, az, el in (("34", 155 - 180 + 0, 14),):
            _zdjecie(sc, os.path.join(kat, "%s_%s.png" % (ident, n)), 180 - 24, 13, (460, 340))
    else:
        _zdjecie(sc, os.path.join(kat, "%s_34.png" % ident), 14, 6, (300, 340))
        for ob in sc.collection.objects:  # otwarty: lewa okładka −150°, kartka −60°
            me = ob.data
            kosc = siatki[int(ob.name[len(ident):])][0]
            kat_o = {"Lewa": -168, "Kartka": -55}.get(kosc, 0)
            ob.rotation_euler = (0, 0, math.radians(kat_o))
        bpy.context.view_layer.update()
        _zdjecie(sc, os.path.join(kat, "%s_otw.png" % ident), 0, 25, (440, 340))


def dane_kota():
    t = open(os.path.join(C11, "zrodla", "pojedynek", "Ataki", "klebek", "DaneKota.luau"), encoding="utf-8").read()
    kosci = {m[0]: V((float(m[1]), float(m[2]), float(m[3]))) for m in re.findall(r'\{ "(\w+)", "\w*", (-?[\d.]+), (-?[\d.]+), (-?[\d.]+) \}', t)}
    barwy = re.findall(r'"(\w{6})"', re.search(r"barwy = \{([^}]*)\}", t)[1])
    out = []
    for m in re.finditer(r'kosc = "(\w+)", neon = (\w+), v = \{ ([^}]*) \}, t = \{ ([^}]*) \}', t):
        v = [int(x) for x in m[3].split(",") if x.strip()]
        f = [int(x) for x in m[4].split(",") if x.strip()]
        out.append((m[1], [v[i:i + 3] for i in range(0, len(v), 3)], [(f[i] - 1, f[i + 1] - 1, f[i + 2] - 1, barwy[f[i + 3] - 1]) for i in range(0, len(f), 4)]))
    return kosci, out


def kot(para, siatki, kostka, kat):
    sc = _scena()
    kosci, czesci = dane_kota()
    for i, (k, v, t) in enumerate(czesci):
        _obiekt("kot%d" % i, v, t, False, przesun=kosci[k] * 1.6, skala=1.6)
    for s, bone in ((1, "RightFoot"), (-1, "LeftFoot")):
        for i, (_, neon, v, t) in enumerate(siatki):
            if s < 0:
                v = [(-x, y, z) for x, y, z in v]
                t = [(a, c, b, col) for a, b, c, col in t]
            _obiekt("but%s%d" % (bone, i), v, t, neon, przesun=kosci[bone] * 1.6 + V((0, kostka, 0)))
    _zdjecie(sc, os.path.join(kat, "kot_%s.png" % para), 162, 16, (360, 460))
