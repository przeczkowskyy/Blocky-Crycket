# -*- coding: utf-8 -*-
"""Kadr okładki odcinka 6: Crycket stoi wśród setek rysunków i jeszcze nie wie, że w drzwiach za nim ktoś się nachyla.

    python -B swiat/serial_film/blender.py okladka6_kadr.py <plik.png> [--rozm 1080x1920] [--probki 128] [--gest 1.0]
Tytuł dokłada zwykły Python: okladka1.py z --odc 6.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import odcinek6 as o  # noqa: E402
from odcinek6 import A, C, CHLOD, CIEPLO, G, R, TURKUS, Vector, blik_oczu, bpy, crycket, drzewo6, opcja, tata, w_cieniu  # noqa: E402

x = lambda n, d: float(opcja(n, str(d)))                                                 # noqa: E731
R.nowa_scena()
N = 3
drzewo6(N, 0, (-90, 2.4), gwozdzie=False, moc=130, omin=((0.45, 0.2, 0.8),))
cr = crycket(1.6)
G.graj(cr, lambda t: dict(poz=(x("--kx", 0.50), 0.10, 0), kier=184, tulow=(2, 0, 0), ogon=C.OGON, siegL=(0.34, -0.50, 0.16), siegP=(-0.34, -0.50, 0.16), biegunL=(0.9, 0.3, -0.5), biegunP=(-0.9, 0.3, -0.5),
                          glowa=(3, 0, 2), oczy=dict(zamk=0.0, dol=0.05, x=-0.035, z=0.0, zrenica=0.075), brwi=(0.15, 0.15, -20), usta=0.10, uchoL=(6, 6), uchoP=(44, 12)), N, ziarno=2, zycie=0.0)
ta = tata(1.0)
G.graj(ta, lambda t: dict(poz=(x("--tx", -0.12), -4.75, -1.45), kier=178, tulow=(12, 0, -9), glowa=(-3, 0, -8), oczy=dict(zamk=0.04, zrenica=0.12), ogon=C.OGON), N, ziarno=5, zycie=0.0)
s = R.swiatlo("AREA", (-1.2, -6.6, 2.6), (0.1, -4.4, 1.2), 420, TURKUS, 1.2, nazwa="za_tata")
s.visible_camera = False
R.swiatlo("AREA", (1.7, 2.3, 3.0), (0.4, 0.5, 1.8), 62, CIEPLO, 1.2).visible_camera = False
R.swiatlo("AREA", (-2.2, 1.6, 3.4), (0.4, 0.5, 1.8), 130, CHLOD, 1.0).visible_camera = False
w_cieniu(ta, s)
blik_oczu(cr, (0.7, 2.7, 2.9), (0.4, 0.6, 2.0), 5, 0.20)
blik_oczu(ta, (0.5, -1.2, 2.3), (0.1, -4.2, 1.6), 60, 0.25)
G.kamera(N, lambda t: dict(poz=(x("--px", -0.78), 2.62, x("--pz", 1.62)), cel=(x("--cx", 0.10), 0, x("--cz", 2.14)), ogn=x("--ogn", 20), przysl=x("--przysl", 5.6), ostrosc=(0.45, 0.62, 1.9), reka=0.0))
sz, wy = [int(q) for q in opcja("--rozm", "1080x1920").split("x")]
R.ustaw(sz, wy, int(opcja("--probki", "128")), ruch=False)
bpy.context.scene.frame_set(1)
bpy.context.scene.render.filepath = os.path.abspath(A[0])
bpy.ops.render.render(write_still=True)
print("okładka:", A[0])
