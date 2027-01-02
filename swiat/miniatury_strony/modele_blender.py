# -*- coding: utf-8 -*-
"""Potwory, jajka, pety i przedmioty z gotowych GLB na przezroczystym tle.

    blender -b --factory-startup --python swiat/miniatury_strony/modele_blender.py -- <repo> <folder wyjścia> nazwa=plik.glb@kx,ky,kz …
"""
import os
import sys

import bpy
from mathutils import Vector

A = sys.argv[sys.argv.index("--") + 1:]
REPO, WY = A[0], A[1]
sys.path.insert(0, os.path.join(REPO, "swiat", "postacie", "biblioteka"))
import blender_postac as BP  # noqa: E402

for z in A[2:]:
    nazwa, reszta = z.split("=")
    plik, kier = reszta.split("@")
    sc = BP.nowa_scena(30)
    bpy.ops.import_scene.gltf(filepath=os.path.join(REPO, plik))
    obs = [o for o in sc.objects if o.type == "MESH" and not o.name.startswith(("Icosphere", "ShellBottom", "ShellTop", "Powieki")) and "_Att" not in o.name]
    for o in [o for o in sc.objects if o.type == "MESH" and o not in obs]:
        o.hide_render = True
    BP.przygotuj_render(sc, 24)
    sc.view_settings.exposure = 0.55
    bpy.context.view_layer.update()
    pts = BP.punkty(obs)
    wys = max(p.z for p in pts) - min(p.z for p in pts)
    BP.kamera(sc, tuple(float(x) for x in kier.split(",")), pts, False, margines=1.06, ogniskowa=BP.OGNISKOWA)
    BP.renderuj(sc, os.path.join(WY, nazwa + ".png"), 1300, przezroczyste=True, fmt="PNG")
    print("MODEL |", nazwa, [o.name for o in obs][:12], round(wys, 2), flush=True)
