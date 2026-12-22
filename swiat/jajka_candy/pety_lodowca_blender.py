# -*- coding: utf-8 -*-
"""Blender: pięć petów Frozen Egg (Lodowiec) — ujęcia do planszy oceny (przód, 3/4, tył) i rząd w skali obok Little Yeti.
PROPOZYCJA (Paweł 22.12.2026). Bryły z swiat/postacie/przebudowa_dane/<id>.json (pety_lodowca_candy.py --zapisz), budowa
siatek jak w filmie wyklucia (pety3d.py).

    blender -b --factory-startup --python swiat/jajka_candy/pety_lodowca_blender.py -- <folder wyjściowy> [poza.json]
"""
import json
import math
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
ARG = sys.argv[sys.argv.index("--") + 1:]
WYJ = ARG[0]
sys.path.insert(0, TU)

import bpy  # noqa: E402
from mathutils import Euler, Vector  # noqa: E402

import pety3d  # noqa: E402

PETY = [("mszysta_myszka", 2.2), ("pingwin_slizgacz", 2.45), ("maly_mors", 2.5), ("maly_narwal", 2.8), ("mamucik", 3.1)]
OBOK = ("yeti_maluch", 3.1)


def hexc(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def zbuduj(pid, wys):
    korzen, kosci, gniazda, glowa = pety3d.zbuduj(pid.capitalize(), pid, "FFFFFF", wysokosc=wys, szerokosc=99.0)
    korzen.location.z = wys / 2
    for g in gniazda:                 # odsłona = 1: normalny wygląd (0 = świecąca sylwetka z filmu wyklucia)
        g.default_value = 1.0
    return korzen


def main():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 32
    sc.view_settings.view_transform = "Standard"
    sw = bpy.data.worlds.new("Niebo")
    sc.world = sw
    if sw.node_tree is None:
        sw.use_nodes = True
    tlo = sw.node_tree.nodes["Background"]
    tlo.inputs["Color"].default_value = pety3d.lin("EEF1FA") + (1,)
    tlo.inputs["Strength"].default_value = 0.8
    sl = bpy.data.objects.new("Slonce", bpy.data.lights.new("Slonce", "SUN"))
    sc.collection.objects.link(sl)
    sl.data.energy, sl.data.angle = 2.8, math.radians(10)
    sl.rotation_euler = Euler((math.radians(40), math.radians(16), math.radians(26)))
    w = bpy.data.objects.new("Wyp", bpy.data.lights.new("Wyp", "SUN"))
    sc.collection.objects.link(w)
    w.data.energy, w.data.angle, w.data.color = 1.4, math.radians(40), (0.95, 0.97, 1.0)
    w.rotation_euler = Euler((math.radians(64), 0, math.radians(-34)))
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=200.0, depth=0.1, location=(0, 0, -0.05))
    zi = bpy.context.active_object
    m = bpy.data.materials.new("Ziemia")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = pety3d.lin("C9D6EC") + (1,)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    zi.data.materials.append(m)
    P = {pid: zbuduj(pid, wys) for pid, wys in PETY + [OBOK]}
    for ob in P.values():
        ob.location.x = 500
    kam = bpy.data.objects.new("Kam", bpy.data.cameras.new("Kam"))
    sc.collection.objects.link(kam)
    sc.camera = kam
    sc.render.image_settings.file_format = "PNG"

    def zdjecie(plik, cel, poz, ogn, W, H):
        kam.location, kam.data.lens = poz, ogn
        kam.rotation_euler = (Vector(cel) - Vector(poz)).to_track_quat("-Z", "Y").to_euler()
        sc.render.resolution_x, sc.render.resolution_y = W, H
        sc.render.filepath = os.path.join(WYJ, plik)
        bpy.ops.render.render(write_still=True)
    for pid, wys in PETY:
        ob = P[pid]
        ob.location.x = 0
        for k, kat in (("przod", 18), ("34", -38), ("tyl", 160)):
            ob.rotation_euler.z = math.radians(kat)
            d = 1.2 + wys * 1.75
            zdjecie("p_%s_%s.png" % (pid, k), (0, 0, wys * 0.5), (0, -d, wys * 0.62 + 1.1), 50, 624, 660)
        ob.location.x, ob.rotation_euler.z = 500, 0
    for i, (pid, wys) in enumerate([OBOK] + PETY):
        P[pid].location.x = (i - 2.5) * 3.6
        P[pid].rotation_euler.z = math.radians(22)
    zdjecie("p_skala.png", (0, 0, 1.5), (0, -46, 6.0), 70, 1560, 300)
    print("R | pety gotowe")


main()
