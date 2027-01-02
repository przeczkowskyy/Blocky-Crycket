# -*- coding: utf-8 -*-
"""Tła z prawdziwych aren i kuźni gry (czesci.json) w świetle Candy Sky.

    blender -b --factory-startup --python swiat/miniatury_strony/tla_blender.py -- <repo> <wyjście.png> <czesci.json> <Ox,Oy,Oz> <kamera x,y,z> <cel x,y,z> <ogniskowa> [ekspozycja] [grupa]
Kamera i cel w układzie areny: x w prawo ekranu, y w górę, z ku kamerze (jak w znaczniki.json).
"""
import importlib.util
import math
import sys

import bpy

A = sys.argv[sys.argv.index("--") + 1:]
REPO, WY, CZ = A[:3]
O, K, T = (tuple(float(v) for v in a.split(",")) for a in A[3:6])
sys.argv = [sys.argv[0]]
s = importlib.util.spec_from_file_location("klocki", REPO + "/tools/blender/klocki.py")
kl = importlib.util.module_from_spec(s)
s.loader.exec_module(kl)
kl.z_json(REPO + "/" + CZ)
kl.swiatlo_i_swiat()
sc = bpy.context.scene
bpy.data.objects["Slonce"].rotation_euler = (math.radians(48), 0, math.radians(150))
sw = lambda p: (O[0] - p[0], O[1] + p[1], O[2] - p[2])
sc.camera = kl.kamera("k", sw(K), sw(T), float(A[6]))
r = sc.render
sc.view_settings.exposure = float(A[7]) if len(A) > 7 else 0.0
GR = A[8] if len(A) > 8 else None                                             # sama jedna grupa na przezroczystym tle (kowadło)
if GR:
    for o in sc.objects:
        o.hide_render = o.type == "MESH" and not str(o.get("rbx_grupa", "")).endswith("/" + GR)
r.resolution_x, r.resolution_y, r.film_transparent = 1920, 1080, bool(GR)
r.image_settings.file_format, r.filepath = "PNG", WY
bpy.ops.render.render(write_still=True)
print("TLO |", WY, flush=True)
