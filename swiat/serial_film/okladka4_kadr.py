# -*- coding: utf-8 -*-
"""Kadr okładki odcinka 4: babcia ze skrzyżowanymi drutami w spirali czerwonej włóczki, po bokach w ciemności dwa cierniowe wilki.

    python -B swiat/serial_film/blender.py okladka4_kadr.py <plik.png> [--rozm 1080x1920] [--probki 128] [--gest 1.0]
Tytuł dokłada zwykły Python: okladka1.py z --odc 4.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import odcinek4 as o  # noqa: E402
from odcinek4 import A, C, F, FIOLET, CHLOD, G, K4, P, R, Vector, babcia, bpy, druty, lok, opcja, trzymaj  # noqa: E402

N = 2
R.nowa_scena()
M = P.mat()
P.plac(M, y0=-6, y1=9, x0=-7, x1=7)
R.mgla((0, 3, 4), (22, 16, 10), 0.017, "8FA4D0", 0.4)
R.swiat("0C1428", 0.16)
for poz, cel, moc, kol, r in (((-4.4, 5.4, 6.4), (0, 0, 2.2), 900, CHLOD, 1.6), ((4.2, 4.2, 4.6), (0, 0, 2.2), 620, FIOLET, 1.4), ((-2.6, -4.6, 4.2), (0, 0, 2.1), 300, "FFE6C8", 1.4), ((2.6, -4.2, 1.4), (0, 0, 1.9), 90, "FFB4A0", 1.2)):
    R.swiatlo("AREA", poz, cel, moc, kol, r).visible_camera = False
for i, (x, y, z, kier, wys) in enumerate(((-1.72, 1.35, 0.0, 16, 0), (1.76, 1.45, 0.0, -16, 0))):
    w = K4.wilk("wilk%d" % i, 1.2, ziarno=i)
    for kl in (0, 1, 2, 3):
        K4.wilk_poza(w, kl, **dict(K4.WARCZY, poz=(x, y, z), kier=kier, szyja=(4, 0, 0), glowa=(-2, 0, 0), szczeka=0.16, uszy=(30, 6), oczy=dict(zamk=0.12, dol=0.10, zrenica=0.030, moc=2.6)))
bb = o.bez_okularow(babcia(1.9))
dr = druty(2, False)
kL, kP = Vector((-0.74, -0.14, 0.62)).normalized(), Vector((0.74, -0.20, 0.62)).normalized()


def gb(t):
    p = dict(poz=(0, 0, 0), kier=0, tulow=(4, 0, 0), ogon=C.OGON, glowa=(-2, 0, 0))
    p["siegL"], p["siegP"] = (0.44, -0.95, 0.44), tuple(Vector((-0.44, -0.88, 0.44)) + kP * 0.04)
    p["biegunL"], p["biegunP"] = (1.0, 0.0, -0.5), (-1.0, 0.0, -0.5)
    p["oczy"] = dict(zamk=0.30, dol=0.12, x=0.0, z=0.0, zrenica=0.070)
    p["brwi"], p["usta"] = (-0.07, 0.03, 13), 0.02
    p["uchoL"] = p["uchoP"] = (8, 5)
    return p


def po(kl, t, K):
    bpy.context.view_layer.update()
    trzymaj(dr[0], K, "L", kl, lok(K, kL), 0)
    trzymaj(dr[1], K, "P", kl, lok(K, kP), 0)


G.graj(bb, gb, N, ziarno=5, po=po, zycie=0.0)
wl = K4.wloczka(140, 0.036, 380)
for kl in range(-1, N + 3):                                                    # włóczka wchodzi z prawej pod brodą, okrąża głowę i ucieka w lewo u góry; omija oczy
    def pk(u):
        fi = -2 * math.pi * 1.6 * u
        r = 1.50 + 0.25 * math.sin(3.1 * u) + 2.4 * max(0.0, 1 - u / 0.16) ** 2 + 3.0 * max(0.0, (u - 0.88) / 0.12) ** 2
        return (r * math.cos(fi), 0.92 * r * math.sin(fi), 1.76 + 2.15 * max(0.0, u - 0.15))
    o.wloczka_klatka(wl, kl, pk)
G.kamera(N, lambda t: dict(poz=(0.0, -7.6, 1.15), cel=(0.0, 0.0, 2.02), ogn=float(opcja("--ogn", "39")), przysl=2.2, ostrosc=(0.0, -0.85, 2.3), reka=0.0))
bpy.context.scene.camera.data.shift_y = float(opcja("--dol", "0.05"))
sz, wy = [int(q) for q in opcja("--rozm", "1080x1920").split("x")]
R.ustaw(sz, wy, int(opcja("--probki", "128")), ruch=False)
bpy.context.scene.frame_set(1)
bpy.context.scene.render.filepath = os.path.abspath(A[0])
bpy.ops.render.render(write_still=True)
print("okładka:", A[0])
