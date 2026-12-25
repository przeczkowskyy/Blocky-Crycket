# -*- coding: utf-8 -*-
"""Kadr okładki odcinka 3: malutki Crycket z kamieniem na kiju, nad nim zielone oczy Strażnika Gaju.

    python -B swiat/serial_film/blender.py okladka3_kadr.py <plik.png> [--rozm 1080x1920] [--probki 128] [--gest 1.0]
Tytuł dokłada zwykły Python: okladka1.py z --odc 3.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import odcinek3 as o  # noqa: E402
from odcinek3 import A, F, G, K2, K3, R, Vector, bpy, crycket, lok, opcja, trzymaj  # noqa: E402

N = 2
R.nowa_scena()
o.las3(N, trawa=((-3.4, 3.4, -4.4, 8.0),), gest=300, moc=float(opcja("--moc", "400")), tyl=float(opcja("--tyl", "470")), pyl=170, y0=-4.0, wolne=((0.0, -2.0, 0.0, 9.0, 1.7),))
R.swiatlo("AREA", (-4.8, 12.0, 8.5), (0, 8.2, 5.0), 760, "7FE9E6", 2.2)
R.swiatlo("AREA", (3.2, 1.6, 6.4), (0, 7.4, 5.8), 210, "BFE6FF", 1.4)
S = K3.straznik(1.0)
o.straz(S, N, lambda t: dict(poz=(0.0, 8.4, 0), tulow=(24, 0, 0), glowa=(-26, 0, 0), oczy=dict(zamk=0.10, zrenica=0.030, moc=1.4, z=-0.02), brwi=(0.0, 0.75), krysztal=1.0, palceL=0.7, palceP=0.7))
cr, br = crycket(1.6), K2.bron()
C0, KIJ = (Vector([float(q) for q in w.split(",")]) for w in opcja("--bron", "-0.98,-0.52,0.62;-0.42,-0.20,0.88").split(";"))    # kamień obok głowy, nie przed okiem


def gra(t):
    p = dict(poz=(0.0, 1.9, 0), kier=8, tulow=(-3, 8, 0), glowa=(3, -6, 4), stopaL=(0.40, -0.12, 0), stopaP=(-0.40, 0.14, 0), siegP=tuple(C0), biegunP=(-1.0, 0.1, -0.6), siegL=(0.62, -0.62, 0.30))
    p["ogon"] = [(a + 26, b) for a, b in o.C.OGON]
    p["oczy"] = dict(zamk=0.0, x=0.0, z=0.02, zrenica=0.075)
    p["brwi"], p["usta"], p["uchoL"], p["uchoP"] = (0.11, 0.11, -18), 0.30, (22, 12), (30, 16)
    return p


def po(kl, t, K):
    bpy.context.view_layer.update()
    trzymaj(br, K, "P", kl, lok(K, KIJ), 200)


G.graj(cr, gra, N, ziarno=2, mrug=(), po=po, zycie=0.0)
R.swiatlo("AREA", (-1.6, -2.6, 2.6), (0, 1.8, 1.5), float(opcja("--twarz", "210")), "FFE0BE", 0.9)
R.swiatlo("AREA", (2.8, 4.4, 4.2), (0, 1.9, 1.6), 230, "66FF93", 1.2)
R.swiatlo("POINT", (0.0, -4.6, 2.2), moc=6, kolor="FFFFFF", rozm=0.10)
G.kamera(N, lambda t: dict(poz=(0.35, -4.9, 0.95), cel=(0.0, 4.6, 3.35), ogn=float(opcja("--ogn", "27")), przysl=4.5, ostrosc=(0.0, 1.4, 1.6), reka=0.0))
bpy.context.scene.camera.data.shift_y = float(opcja("--dol", "0.0"))                 # obraz niżej: tytuł ma zostać w środkowych 3:4 (siatka Instagrama)
sz, wy = [int(q) for q in opcja("--rozm", "1080x1920").split("x")]
R.ustaw(sz, wy, int(opcja("--probki", "128")), ruch=False)
bpy.context.scene.frame_set(1)
bpy.context.scene.render.filepath = os.path.abspath(A[0])
bpy.ops.render.render(write_still=True)
print("okładka:", A[0])
