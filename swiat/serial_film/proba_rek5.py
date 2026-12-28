# -*- coding: utf-8 -*-
"""Próby rekwizytów odcinka 5. python -B blender.py proba_rek5.py <katalog> <szer> <wys> <próbki> <gęstość> <miecz|beben|kowal|kuznia|drzewo,…>"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402

A = sys.argv[sys.argv.index("--") + 1:]
KAT, SZ, WY, PR = A[0], int(A[1]), int(A[2]), int(A[3])
import film as F  # noqa: E402

F.SZKIC = float(A[4])
import kot as C  # noqa: E402
import plan_pokoj as Z  # noqa: E402
import rekwizyty5 as K5  # noqa: E402
import rezyser as R  # noqa: E402


def studio(cieplo="FFD2A0", moc=1.0, tlo=None):
    pod = F.siatka("pod", *F.klocek(30, 30, 0.2, 0.02), F.m_tekstura("podl", "podloga", 0.25, moc=0.5))
    F.obiekt("pod", pod, poz=(0, 0, -0.1))
    R.swiatlo("AREA", (-2.4, -6, 4), (0, 0, 1.2), 1300 * moc, cieplo, 2.0)
    R.swiatlo("AREA", (4, 5, 6), (0, 0, 1.4), 1500 * moc, "7FB0FF", 2.5)
    R.swiatlo("AREA", (4, -6, 1.5), (0, 0, 1.2), 130 * moc, "A0B8FF", 4)
    R.swiat(tlo or "0A0F1C", 0.6)


def zrob(co):
    R.nowa_scena()
    M = K5.mat5()
    if co == "miecz":
        for x, kat, zar in ((-0.55, 0, False), (0.50, 180, True)):
            m = K5.miecz(M, zar)
            m.location, m.rotation_quaternion = (x, 0, 0.42), K5.Q(K5.Zo, kat)
        studio()
        return [((0.0, -3.6, 1.35), (0, 0, 1.10), 50)]
    if co == "beben":
        B = K5.beben(M)
        B["k"].location = (0, 0, 1.6)
        for k in (1, 4):
            K5.beben_klatka(B, k, 45 * 7)
        studio(moc=0.55)
        return [((0.0, -4.6, 1.75), (0, 0, 1.55), 40), ((2.9, -3.6, 2.3), (0, 0, 1.6), 40)]
    if co == "kowal":
        K = K5.kowal(1.0)
        for k in (1, 4):
            C.poza(K, k, dict(poz=(0, 0, 0), kier=10, ramieP=(28, 14, 0), lokiecP=60, ramieL=(10, 10, 0), lokiecL=30))
        studio()
        return [((0.8, -9.6, 3.0), (0, 0, 1.95), 45), ((3.4, -5.2, 3.6), (0, 0, 2.75), 55)]
    if co == "kuznia":
        pl, sw = K5.kuznia(M)
        Z.migotaj(pl, sw, 1, 4, 420)
        m = K5.miecz(M)
        m.location, m.rotation_quaternion = (0.62, 0.30, 1.06), K5.Q(K5.Zo, 78) @ K5.Q(K5.X, 90)
        return [((0.2, -5.6, 2.2), (0.0, 1.2, 1.75), 26), ((1.9, -2.6, 2.1), (0.1, 0.8, 1.15), 32), ((0.9, -1.7, 1.75), (0.45, 0.35, 1.0), 38)]
    if co == "drzewo":
        D = K5.drzewo_drzwi((0, 0, 0), 0, M=M)
        for k in (1, 4):
            K5.drzwi_klatka(D, k, 14)
        studio("BFD4FF", 0.35)
        return [((0.7, -6.6, 1.5), (0, -1.5, 1.05), 42), ((0.2, -9.5, 2.6), (0, 0, 2.4), 32)]
    raise SystemExit("nie znam: " + co)


for co in A[5].split(","):
    t0 = time.time()
    ks = zrob(co)
    R.ustaw(SZ, WY, PR)
    s = bpy.context.scene
    print("%s: budowa %.1f s, obiektów %d" % (co, time.time() - t0, len(bpy.data.objects)))
    for i, (p, c, og) in enumerate(ks):
        R.kamera_stala(p, c, og)
        s.frame_set(2)
        s.render.filepath = os.path.join(KAT, "rek5_%s_%d.png" % (co, i + 1))
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print("%s %d: %.1f s" % (co, i + 1, time.time() - t0))
