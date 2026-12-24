# -*- coding: utf-8 -*-
"""Kadr okładki odcinka 2: Crycket pod bramą, a w szparze przybitej deski dwoje oczu.

    python -B swiat/serial_film/blender.py okladka2_kadr.py <plik.png> [--rozm 1080x1920] [--probki 128] [--gest 1.0]
Tytuł dokłada zwykły Python: okladka1.py z --odc 2. Slime'a na okładce nie zdradzamy.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import odcinek2 as o  # noqa: E402
from odcinek2 import A, C, F, G, K2, P, R, SC, bpy, klecz, opcja  # noqa: E402

N = 2
R.nowa_scena()
M = P.mat()
o.brama2(N, M, y0=-8, x=6, gora=8.6, mgla=0.016, swiat=0.30)
for i in (0, 1, 2):
    K2.gwozdz_wbity(i)
o.lampa_na_bruku(N, 210, 1.2)
for q in bpy.data.objects:                                                               # coś odpycha górną połowę: szpara jest szersza niż w filmie
    if q.name.startswith("deska_g"):
        q.location.z += 0.060
bl = F.m_swiatlo("oczy_szpara", "9CFFE4", 2.4)
for x in (-0.930, -0.745):                                                              # oczy wycina sama szpara, bo są w grubości deski
    F.obiekt("oko_szp", F.siatka("oko_szp", *F.superel((0.050, 0.006, 0.062), 2.0, 14), bl), None, (x, K2.DESKA[1] + 0.030, 0.618 + 0.03 * (x + 0.82)))
cr = o.crycket(1.5)
POZ = (0.56, -1.12, 0)


def gra(t):
    p = klecz(dict(poz=POZ, kier=-14), 1.0)
    p["tulow"], p["glowa"], p["ogon"] = (4, 0, 0), (2, -4, -6), C.OGON
    p["oczy"] = dict(zamk=0.0, x=-0.075, z=-0.03, zrenica=0.085)
    p["brwi"] = (0.10, 0.10, -18)
    p["usta"] = 0.32
    p["uchoL"], p["uchoP"] = (26, 16), (8, 4)
    G.dlon_do(p, SC, "L", (POZ[0] + 0.22, POZ[1] - 0.62, 0.86)), G.dlon_do(p, SC, "P", (POZ[0] - 0.24, POZ[1] - 0.62, 0.84))
    return p


G.graj(cr, gra, N, ziarno=2, mrug=(), zycie=0.0)
R.swiatlo("AREA", (-1.8, -5.4, 2.3), (POZ[0], POZ[1], 1.4), 75, "FFC890", 0.9)          # ciepła twarz
R.swiatlo("AREA", (3.0, -0.6, 3.4), (POZ[0], POZ[1], 1.5), 260, o.CHLOD, 1.0)             # księżyc rysuje futro z tyłu
R.swiatlo("AREA", (-2.4, -0.7, 3.4), (POZ[0], POZ[1], 1.6), 120, "7FF0DC", 0.9)
R.swiatlo("AREA", (3.4, -5.0, 5.0), (-0.3, 0.1, 1.8), 170, o.CHLOD, 1.8)                  # wrota pod tytułem
R.swiatlo("POINT", (0.0, -6.2, 2.0), moc=5, kolor="FFFFFF", rozm=0.10)                    # iskra w oku
G.kamera(N, lambda t: dict(poz=(-0.80, -5.7, 0.92), cel=(0.10, -0.6, 1.52), ogn=float(opcja("--ogn", "40")), przysl=4.0, ostrosc=(0.3, -1.6, 1.4), reka=0.0))
bpy.context.scene.camera.data.shift_y = float(opcja("--dol", "0.085"))                 # obraz niżej: tytuł ma zostać w środkowych 3:4 (siatka Instagrama)
sz, wy = [int(q) for q in opcja("--rozm", "1080x1920").split("x")]
R.ustaw(sz, wy, int(opcja("--probki", "128")), ruch=False)
bpy.context.scene.frame_set(1)
bpy.context.scene.render.filepath = os.path.abspath(A[0])
bpy.ops.render.render(write_still=True)
print("okładka:", A[0])
