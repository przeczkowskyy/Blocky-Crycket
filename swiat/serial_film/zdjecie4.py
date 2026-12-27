# -*- coding: utf-8 -*-
"""Stara fotografia z odcinka 4: tata w smoczej zbroi śmieje się z zamkniętymi oczami, wtulona w niego biała kotka z małą koroną.
Z oderwanego brzegu sięga na jego ramię czarna łapa trzeciej osoby (trop na później).

    python -B swiat/serial_film/blender.py zdjecie4.py <plik.png> [szer] [próbki] [gęstość]
"""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Quaternion, Vector  # noqa: E402

import film as F  # noqa: E402

A = sys.argv[sys.argv.index("--") + 1:]
PLIK, SZ, PR = A[0], int(A[1]) if len(A) > 1 else 1080, int(A[2]) if len(A) > 2 else 96
F.SZKIC = float(A[3]) if len(A) > 3 else 1.0

import gra as G  # noqa: E402
import kot as C  # noqa: E402
import rekwizyty2 as K2  # noqa: E402
import rekwizyty4 as K4  # noqa: E402
import rezyser as R  # noqa: E402
import zbroja as Zb  # noqa: E402
from film import rad  # noqa: E402

F.SZKIC = float(A[3]) if len(A) > 3 else 1.0
t0 = time.time()
R.nowa_scena()
ta = C.zbuduj("tata", "tata", 1.22, "crycket", 1.7)
K2.usmiech(ta)
Zb.ubierz(ta, "smok", neon=2.2, szalik="bez", uszy=True, bez=("helm",))                       # hełm zdjęty: widać, jak się śmieje
ma = K4.mama(1.9, 0.86)
K2.usmiech(ma)
for b in ma["B"]["brwi"]:
    b.hide_render = True
kr = bpy.data.objects["mama_korona"]
kr.location = kr.location + Vector((-0.05, -0.16, 0.07))
kr.scale = (1.12,) * 3
PT = dict(poz=(0.62, 0.0, 0.0), kier=-8, tulow=(-3, 0, -3), glowa=(9, -4, -6), oczy=dict(zamk=0.12, dol=1.0, zrenica=0.12), brwi=(0.17, 0.17, -12), usta=0.75, usmiech=1.0,
          siegP=(-0.70, 0.30, 0.10), biegunP=(-0.9, 0.7, -0.2), ramieL=(8, 14, 0), lokiecL=26)
PM = dict(poz=(-1.10, -1.62, 0.0), kier=14, tulow=(0, 0, 4), glowa=(4, 2, 8), oczy=dict(zamk=0.10, dol=0.24, x=0.0, z=0.0, zrenica=0.17), brwi=(0.06, 0.06, -9), usta=0.10, usmiech=0.95,
          uchoL=(4, 4), uchoP=(4, 4), siegL=(0.34, -0.62, 0.16), siegP=(-0.20, -0.66, 0.12), biegunL=(0.9, 0.2, -0.6), biegunP=(-0.9, 0.2, -0.6))
for K, p in ((ta, PT), (ma, PM)):
    for kl in (1, 4):
        C.poza(K, kl, p)
        K["pysk"](kl, p["usmiech"])
# trzecia osoba: tylko łapa na ramieniu taty, reszta została na oderwanym kawałku
C.PALETY["tata"], stary = C.PALETY["czarny"], C.PALETY["tata"]
la = G.lapa_zza_bramy(1.5, 1.12)
C.PALETY["tata"] = stary
for o in list(bpy.data.objects):
    if o.name.startswith("mankiet"):
        o.data.materials.clear()
        o.data.materials.append(F.m_gladki("rekaw_cz", "7436D6", 0.6, puch=0.6, szum_sk=20))
        o.location.z = 0.44
        v, f = F.torus(0.235, 0.030, 40, 10, (1.0, 1.0))
        F.obiekt("mankiet_z", F.siatka("mankiet_z", v, f, F.m_gladki("zloto4", "F2B632", 0.16, 1.0)), o, (0, 0, -0.22), (90, 0, 0))
for kl in (1, 4):
    G.lapa_klatka(la, kl, (1.42, -0.72, 2.66), kier=-78, pochyl=10, przechyl=0, palce=0.45, dlon=26, rozstaw=9)
# tło: ciepły wieczór z lampionami, mocno rozmyty
F.obiekt("tlo", F.siatka("tlo", [(-12, 9, -4), (12, 9, -4), (12, 9, 12), (-12, 9, 12)], [(0, 1, 2, 3)], F.m_gladki("tlo_z", "8A4A38", 1.0)))
rng = np.random.default_rng(12)
for i in range(80):
    x, z, y = rng.uniform(-5, 5), rng.uniform(0.6, 7.2), rng.uniform(5.0, 8.5)
    kol = ("FFC060", "FF9A48", "FFD890", "FF7F60")[i % 4]
    F.obiekt("lampion", F.siatka("lampion", *F.superel((0.07, 0.07, 0.07), 2, 8), F.m_swiatlo("lam%d" % (i % 4), kol, 14)), None, (x, y, z))
R.swiatlo("AREA", (-3.0, -7.2, 5.0), (-0.3, -0.8, 2.6), 1250, "FFE9CC", 2.2)
R.swiatlo("AREA", (4.6, -3.6, 3.0), (0.2, -0.2, 2.8), 170, "FFC2A0", 2.5)
R.swiatlo("AREA", (2.6, 4.6, 6.0), (0.2, 0, 3.4), 900, "FFB060", 1.6)
R.swiatlo("AREA", (3.4, 0.9, 3.8), (1.3, -0.7, 2.7), 130, "FFD8A0", 0.8)                                 # obrys czarnej łapy
R.swiatlo("AREA", (-4.0, 3.6, 4.6), (-0.6, 0, 3.0), 420, "FF9C70", 1.6)
R.swiat("5A4650", 0.55)
R.ustaw(SZ, int(round(SZ * 0.92 / 0.76)), PR)
R.kamera_stala((-0.10, -10.6, 3.02), (-0.10, 0, 2.86), 66, 0.75, ostrosc=10.6 - 1.75)
s = bpy.context.scene
s.frame_set(2)
s.render.filepath = PLIK
print("zdjęcie: budowa %.1f s, obiektów %d" % (time.time() - t0, len(bpy.data.objects)))
t0 = time.time()
bpy.ops.render.render(write_still=True)
print("render %.1f s" % (time.time() - t0))
im = bpy.data.images.load(PLIK)                                                  # wywołane jak stara odbitka: spłowiałe czernie, ciepło, winieta, ziarno
w_, h_ = im.size
a = np.empty(w_ * h_ * 4, np.float32)
im.pixels.foreach_get(a)
a = a.reshape(h_, w_, 4)
c = a[..., :3]
l = c @ np.array([0.30, 0.59, 0.11], np.float32)
c = c * 0.74 + (l[..., None] * np.array([1.10, 0.96, 0.76], np.float32)) * 0.26
c = 0.055 + np.clip(c * 1.12, 0, 1) ** 0.88 * 0.90 * np.array([1.03, 0.985, 0.90], np.float32)
yy, xx = np.mgrid[-1:1:h_ * 1j, -1:1:w_ * 1j]
c *= (1 - 0.34 * np.clip((xx ** 2 + yy ** 2) / 1.7, 0, 1) ** 1.6)[..., None]
c += (np.exp(-((xx + 1.05) ** 2 / 0.10 + (yy - 0.5) ** 2 / 0.7)) * 0.20)[..., None] * np.array([1.0, 0.55, 0.25])          # prześwietlony róg
c += rng.normal(0, 0.016, (h_, w_, 1))
a[..., :3] = np.clip(c, 0, 1)
a[..., 3] = 1
im.pixels.foreach_set(a.ravel())
im.filepath_raw, im.file_format = PLIK, "PNG"
im.save()
