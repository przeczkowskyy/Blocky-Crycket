# -*- coding: utf-8 -*-
"""Próba Thorn Wolfa: pozy wzorcowe jedna po drugiej w ciemnym studiu. python -B blender.py proba_wilk.py <katalog> <szer> <wys> <próbki> <gęstość> <1,2,…>"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402

A = sys.argv[sys.argv.index("--") + 1:]
KAT, SZ, WY, PR = A[0], int(A[1]), int(A[2]), int(A[3])
import film as F  # noqa: E402

F.SZKIC = float(A[4])
import rekwizyty4 as K4  # noqa: E402
import rezyser as R  # noqa: E402

t0 = time.time()
R.nowa_scena()
W = K4.wilk()
print("wilk %.1f s, obiektów %d" % (time.time() - t0, len(bpy.data.objects)))
POZY = [dict(), K4.WARCZY, dict(K4.SKOK, poz=(0, 0, 0.35)), K4.SIEDZI, dict(K4.SKOK, poz=(0, 0, 0.35)), dict(K4.SIEDZI, kier=180)]
KAM = [((-3.4, -3.6, 1.9), (0, -0.25, 1.15), 50), ((1.7, -4.3, 1.25), (0, -0.35, 1.05), 50), ((-4.6, -2.0, 1.5), (0, -0.1, 1.6), 45), ((2.2, -4.0, 1.7), (0, 0, 1.0), 50),
       ((0.25, -4.1, 1.55), (0, 0, 1.85), 42), ((0.5, -4.4, 1.7), (0, 0, 0.9), 50)]
for i, p in enumerate(POZY):
    K4.wilk_poza(W, i * 10 + 1, **p)
    K4.wilk_poza(W, i * 10 + 4, **p)
pod = F.siatka("pod", *F.klocek(30, 30, 0.2, 0.02), F.m_tekstura("podl", "podloga", 0.25, moc=0.5))
F.obiekt("pod", pod, poz=(0, 0, -0.1))
R.swiatlo("AREA", (-4, -5, 5), (0, 0, 1.2), 750, "FFD2A0", 2.0)
R.swiatlo("AREA", (4, 5, 6), (0, 0, 1.4), 1900, "7FB0FF", 2.5)
R.swiatlo("AREA", (4, -6, 1.5), (0, 0, 1.2), 110, "A0B8FF", 4)
R.swiat("0A0F1C", 0.6)
R.ustaw(SZ, WY, PR)
s = bpy.context.scene
for i in [int(q) - 1 for q in A[5].split(",")]:
    kam = R.kamera_stala(KAM[i][0], KAM[i][1], KAM[i][2])
    s.frame_set(i * 10 + 2)
    s.render.filepath = os.path.join(KAT, "wilk_%d.png" % (i + 1))
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print("poza %d: %.1f s" % (i + 1, time.time() - t0))
