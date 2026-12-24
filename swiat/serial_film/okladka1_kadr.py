# -*- coding: utf-8 -*-
"""Kadr okładki odcinka 1: Crycket patrzy na widza, a za nim z dziury w bramie wysuwa się łapa.

    python -B swiat/serial_film/blender.py okladka1_kadr.py <plik.png> [--rozm 1080x1920] [--probki 128] [--gest 1.0]
Tytuł dokłada zwykły Python: okladka1.py.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import odcinek1 as o  # noqa: E402
from odcinek1 import A, C, G, P, Quaternion, R, Z, bpy, opcja, rad  # noqa: E402

N = 2
R.nowa_scena()
M, W = o.dziura(N, latarnia=95, chlod=250, deszcz=420, sila=1.0, swiat=0.20)
# ktoś za bramą: łapa w te same pręgi sięga po Cricketa (samych oczu nie zdradzamy)
L = G.lapa_zza_bramy(1.8)
to = Z.tort(M, (-0.98, -1.75, 0.035), 0.74)
to.rotation_quaternion = Quaternion((0, 0, 1), rad(-80))
for kl in range(0, N + 2):
    G.lapa_klatka(L, kl, (-0.56, -0.72, 0.36), -5, 5, 4, [0.10, 0.02, 0.12, 0.1], 6, 13)
# Crycket: przodem do widza, uszy położone, źrenice wielkie, spojrzenie ucieka w bok, ku bramie
s = o.SK["crycket"]
cr = C.zbuduj("crycket", "crycket", s, "crycket", 1.5)
POZ = (0.62, -2.10, 0)


def gra(t):
    p = dict(poz=POZ, kier=-6, biodra=(0, 0, -0.06), ogon=C.OGON, tulow=(4, 0, 0), glowa=(3, 0, -4))
    p["oczy"] = dict(zamk=0.0, x=-0.05, z=0.0, zrenica=0.135)
    p["brwi"] = (0.085, 0.085, -16)
    p["usta"] = 0.30
    p["uchoL"], p["uchoP"] = (30, 18), (22, 12)
    G.dlon_do(p, s, "L", (POZ[0] + 0.20, POZ[1] - 0.62, 1.02)), G.dlon_do(p, s, "P", (POZ[0] - 0.20, POZ[1] - 0.62, 1.02))
    return p


G.graj(cr, gra, N, ziarno=2, zycie=0.0)
R.swiatlo("AREA", (-1.4, -5.6, 2.7), (POZ[0], POZ[1], 1.6), 95, "FFC890", 0.9)          # ciepła twarz
R.swiatlo("AREA", (2.9, -0.7, 3.4), (POZ[0], POZ[1], 1.6), 190, o.UPIOR, 1.0)           # turkusowa kontra zza pleców
R.swiatlo("AREA", (-2.6, -0.8, 3.6), (POZ[0], POZ[1], 1.7), 130, o.CHLOD, 1.0)
R.swiatlo("POINT", (0.2, -6.4, 2.3), moc=5, kolor="FFFFFF", rozm=0.10)                  # iskra w oku
G.kamera(N, lambda t: dict(poz=(-0.20, -7.2, 1.25), cel=(0.08, -1.5, 1.98), ogn=float(opcja("--ogn", "36")), przysl=4.0, ostrosc=(0.62, -2.6, 1.6), reka=0.0))
sz, wy = [int(q) for q in opcja("--rozm", "1080x1920").split("x")]
R.ustaw(sz, wy, int(opcja("--probki", "128")), ruch=False)
bpy.context.scene.frame_set(1)
bpy.context.scene.render.filepath = os.path.abspath(A[0])
bpy.ops.render.render(write_still=True)
print("okładka:", A[0])
