# -*- coding: utf-8 -*-
"""Próby rekwizytów odcinka 4. python -B blender.py proba_rek4.py <katalog> <szer> <wys> <próbki> <gęstość> <sweter|skrzynia|okulary|zdjecie|mama|wloczka,…>"""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

A = sys.argv[sys.argv.index("--") + 1:]
KAT, SZ, WY, PR = A[0], int(A[1]), int(A[2]), int(A[3])
import film as F  # noqa: E402

F.SZKIC = float(A[4])
import kot as C  # noqa: E402
import odcinek2 as O2  # noqa: E402
import plan_pokoj as Z  # noqa: E402
import rekwizyty4 as K4  # noqa: E402
import rezyser as R  # noqa: E402

M = None


def studio(cieplo="FFD2A0", moc=1.0, tlo=None):
    pod = F.siatka("pod", *F.klocek(30, 30, 0.2, 0.02), F.m_tekstura("podl", "podloga", 0.25, moc=0.5))
    F.obiekt("pod", pod, poz=(0, 0, -0.1))
    R.swiatlo("AREA", (-2.4, -6, 4), (0, 0, 1.2), 1300 * moc, cieplo, 2.0)
    R.swiatlo("AREA", (4, 5, 6), (0, 0, 1.4), 1500 * moc, "7FB0FF", 2.5)
    R.swiatlo("AREA", (4, -6, 1.5), (0, 0, 1.2), 130 * moc, "A0B8FF", 4)
    R.swiat(tlo or "0A0F1C", 0.6)


def zrob(co):
    R.nowa_scena()
    kl = 2
    if co in ("sweter", "sweter_s"):
        wz = K4.W_SWETRZE if co == "sweter" else K4.S_SWETRZE
        S = K4.sweter()
        for i in (-1, 0, 1):
            W = K4.wilk("w%d" % i, w_swetrze=True, ziarno=i + 5)
            for k in (1, 4):
                K4.wilk_poza(W, k, poz=K4.miejsce((0, 0, 0), 0, i), **dict(wz, glowa=(wz["glowa"][0] + 3 * i, -8 * i, 5 * i)))
        for k in (1, 4):
            K4.sweter_poza(S, k, kor=wz["kor"], kor_rot=wz["kor_rot"])
        studio()
        return [((0.6, -6.6, 1.6), (0, 0, 1.15), 46), ((-4.8, 3.6, 3.2), (0, 0, 1.0), 50)]
    if co == "skrzynia":
        M = Z.mat()
        S = K4.skrzynia4(M)
        for k in (1, 4):
            K4.wieko_klatka(S, k, 104)
        studio()
        return [((0.25, -2.3, 2.6), (0, -0.05, 0.45), 40), ((2.4, -3.2, 1.6), (0, 0.1, 0.55), 45)]
    if co == "okulary":
        K = C.zbuduj("crycket", "crycket", 0.8, "crycket", 1.0)
        O = K4.okulary()
        for k in (1, 4):
            C.poza(K, k, dict(poz=(0, 0, 0), kier=0))
        bpy.context.scene.frame_set(2)
        bpy.context.view_layer.update()
        p, q = K4.na_nosie(K, 0.18, -0.06)
        for k in (1, 4):
            K4.okulary_klatka(O, k, p, q, -7)
        studio()
        return [((0.5, -3.4, 2.1), (0, 0, 1.75), 50)]
    if co == "zdjecie":
        plik = os.path.join(O2.MEDIA, "zdjecie_mamy.png")
        z = K4.zdjecie(plik if os.path.exists(plik) else os.path.join(O2.MEDIA, "portret_taty.png"))
        z.location, z.rotation_quaternion = (0, 0, 1.2), K4.Q(K4.X, -8)
        studio()
        return [((0.0, -2.2, 1.3), (0, 0, 1.2), 55)]
    if co == "mama":
        K = K4.mama()
        for k in (1, 4):
            C.poza(K, k, dict(poz=(0, 0, 0), kier=8, usmiech=0.8))
        studio()
        return [((0.5, -4.6, 2.1), (0, 0, 1.45), 45)]
    if co == "wloczka":
        o = K4.wloczka(40, 0.034, 70)
        for k in (1, 4):
            K4.wloczka_klatka(o, k, K4.zwoj((0, 0, 1.1), (0, 0, 1), lambda u: 0.55 + 0.5 * u, 2.6, 40, skok=0.5))
        studio()
        return [((0.3, -2.6, 2.0), (0, 0, 1.1), 50)]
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
        s.render.filepath = os.path.join(KAT, "rek_%s_%d.png" % (co, i + 1))
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print("%s %d: %.1f s" % (co, i + 1, time.time() - t0))
