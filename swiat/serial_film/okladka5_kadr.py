# -*- coding: utf-8 -*-
"""Kadr okładki odcinka 5: Crycket zza ognia z rozżarzonym mieczem z deski, dookoła iskry; u góry ciemny okap na tytuł.

    python -B swiat/serial_film/blender.py okladka5_kadr.py <plik.png> [--kl 80] [--rozm 1080x1920] [--probki 128] [--gest 1.0]
To scena i gra z ujęcia 21 (odcinek5.py), tylko z własną kamerą: --kl 80 = duma z mieczem przy boku, --kl 47 = oczy po obu stronach ostrza.
Tytuł dokłada zwykły Python: okladka1.py z --odc 5.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import odcinek5 as o  # noqa: E402
from odcinek5 import A, G, K5, R, bpy, opcja  # noqa: E402

KLATKA = int(opcja("--kl", "80"))
ZAR = float(opcja("--zar", "0.85"))
_, D, N, _, _ = o.zakres(21)
X0 = -2.28
kamera, zar = G.kamera, K5.zar_klatka
chwila = (KLATKA - 1) / R.KL


def moja_kamera(n, fn, wstrzasy=()):
    kamera(n, lambda t: dict(poz=(X0 + 0.26, 3.14, float(opcja("--wys", "1.60"))), cel=(X0 + float(opcja("--cx", "0.32")), 0.5, float(opcja("--cz", "1.80"))), ogn=float(opcja("--ogn", "21.5")),
                             przysl=2.8, ostrosc=(X0 + 0.16, 0.75, 1.9), reka=0.0))


G.kamera = moja_kamera
K5.zar_klatka = lambda m, kl, u: zar(m, kl, ZAR)                                         # na okładce miecz świeci mocno także po wyjęciu z ognia
R.nowa_scena()
o.u21(N, D)
for i, (dx, y, ile, dt) in enumerate(((-1.20, -0.30, 80, 0.50), (-1.05, -0.45, 50, 0.26), (1.50, -0.10, 80, 0.48), (1.35, -0.25, 50, 0.24), (0.96, 1.70, 30, 0.34))):   # iskry za kotem po obu stronach głowy i kilka przed mieczem, żadna przed pyszczkiem
    K5.iskry(N, (chwila - dt,), (X0 + dx, y, 0.95), ile, 4.2, (0.06 if dx > 0 else -0.06, 0.0, 1.0), 0.20, 0.0095, 55, g=2.4, ziarno=20 + i, zycie=(0.6, 1.3))
bpy.context.scene.camera.data.shift_y = float(opcja("--dol", "0.145"))
sz, wy = [int(q) for q in opcja("--rozm", "1080x1920").split("x")]
R.ustaw(sz, wy, int(opcja("--probki", "128")), ruch=True)                                 # rozmycie ruchu wydłuża iskry; kot stoi prawie nieruchomo
bpy.context.scene.frame_set(KLATKA)
bpy.context.scene.render.filepath = os.path.abspath(A[0])
bpy.ops.render.render(write_still=True)
print("okładka:", A[0])
