# -*- coding: utf-8 -*-
"""Próba postaci: trzy koty w ciemnym studiu (jedna klatka)."""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402

A = sys.argv[sys.argv.index("--") + 1:]
WYJ = A[0]
KTO = A[1].split(",")
SZ, WY, PR = int(A[2]), int(A[3]), int(A[4])
import film as F  # noqa: E402

F.SZKIC = float(A[5]) if len(A) > 5 else 0.5
import kot as C  # noqa: E402
import rezyser as R  # noqa: E402

t0 = time.time()
R.nowa_scena()
xs = {1: [0], 2: [-1.3, 1.3], 3: [-2.5, 0, 2.6]}[len(KTO)]
for x, n in zip(xs, KTO):
    K = C.zbuduj(n, n, {"crycket": 0.8, "babcia": 0.95, "tata": 1.22}[n], n)
    p = dict(poz=(x, 0, 0), kier=-x * 8, glowa=(0, 6, 4), ogon=C.OGON, ramieL=(18, 10, 0), ramieP=(10, 12, 0),
             oczy=dict(zamk=0.05 if n != "babcia" else 0.3, x=0.01, zrenica=0.14), brwi=(0, 0, -8 if n == "crycket" else 6))
    C.poza(K, 1, p)
pod = F.siatka("pod", *F.klocek(30, 30, 0.2, 0.02), F.m_tekstura("podl", "podloga", 0.25, moc=0.6))
F.obiekt("pod", pod, poz=(0, 0, -0.1))
R.swiatlo("AREA", (-5, -4, 6), (0, 0, 1.4), 900, "FFD2A0", 2.0)
R.swiatlo("AREA", (5, 5, 6), (0, 0, 1.6), 1800, "7FB0FF", 2.5)
R.swiatlo("AREA", (4, -7, 2), (0, 0, 1.4), 120, "A0B8FF", 4)
R.swiat("0A0F1C", 0.6)
R.kamera_stala((0, -9.5, 2.2) if len(KTO) > 1 else (0.9, -5.2, 2.3), (0, 0, 1.6) if len(KTO) > 1 else (0, 0, 1.75), 40, 0.35, 9.3 if len(KTO) > 1 else 4.6)
R.ustaw(SZ, WY, PR)
print("scena gotowa %.1f s" % (time.time() - t0))
bpy.context.scene.frame_set(1)
bpy.context.scene.render.filepath = WYJ
t0 = time.time()
bpy.ops.render.render(write_still=True)
print("render %.1f s" % (time.time() - t0))
