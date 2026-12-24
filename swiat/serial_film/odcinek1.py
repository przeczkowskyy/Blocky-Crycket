# -*- coding: utf-8 -*-
"""Odcinek 1 „The Gate Took My Dad”: szesnaście ujęć. Jedno wywołanie Blendera = jedno ujęcie.

    python -B swiat/serial_film/blender.py odcinek1.py <ujecie> <katalog> [--klatki 1,40,80] [--rozm 810x1440] [--probki 48] [--gest 1.0]

Bez --klatki renderuje wszystkie brakujące klatki ujęcia do <katalog>/uNN/0001.png… (przerwany render wznawia się sam).
Kierunki: plac po stronie −Y, za bramą +Y; kot z kier=0 patrzy w −Y (od bramy), z kier=180 patrzy na bramę.
"""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Quaternion, Vector  # noqa: E402

import film as F  # noqa: E402

A = sys.argv[sys.argv.index("--") + 1:]


def opcja(n, d):
    return A[A.index(n) + 1] if n in A else d


F.SZKIC = float(opcja("--gest", "1.0"))

import gra as G  # noqa: E402
import kot as C  # noqa: E402
import plan_brama as P  # noqa: E402
import plan_pokoj as Z  # noqa: E402
import rezyser as R  # noqa: E402
from czasy1 import T, UJECIA  # noqa: E402
from odcinek1_lata import LATA  # noqa: E402
from film import back, gl, imp, klucze, odc, rad, szum, wej, wyj  # noqa: E402

KL = R.KL
SK = dict(crycket=0.8, babcia=0.95, tata=1.22)
MEDIA = os.path.join(os.environ["LOCALAPPDATA"], "BlockyCrycket", "marketing", "film", "serial")
NOC = "16233F"
CHLOD, CIEPLO, UPIOR = "9FBEFF", "FFB870", "78D8D4"


# ------------------------------------------------------------------ wspólne plany
def plac_noc(N, M, y0=-15.0, y1=1.2, x=9.5, deszcz=True, ile=5200, srodek=(0, -5, 4.5), rozm=(12, 12, 10), mgla=0.014, domy=(), krople=130, rx=(-4, 4), ry=(-9, 0), swiat=0.35, gr=0.0055):
    P.plac(M, y0=y0, y1=y1, x0=-x, x1=x)
    for d in domy:
        P.dom(M, *d)
    if deszcz:
        P.deszcz(0, N + 1, srodek, rozm, ile, gr=gr)
        P.rozbryzgi(0, N + 1, rx, ry, krople)
    if mgla:
        R.mgla((0, (y0 + y1) / 2 + 3, 5), (2 * x + 8, y1 - y0 + 26, 13), mgla, "A9BBDD", 0.4)
    R.swiat(NOC, swiat)


def lampa(poz, sk=1.0, moc=60, N=1, ziarno=0, sila=1.0, zgas=None, rodzic=None):
    k, pl, sw = Z.latarnia(rodzic, poz, sk, moc)
    Z.migotaj([pl], sw, 0, N, moc, sila, zgas, ziarno)
    return k


def widok(ob, tak):
    for o in [ob] + list(ob.children_recursive):
        o.hide_render = not tak


# ------------------------------------------------------------------ 1. tata idzie do bramy
def u1(N, D):
    M = P.mat()
    P.mur(M, gora=11.5)
    W = P.wrota(M, dziura=False, lancuchy=False)
    W["L"].rotation_quaternion = Quaternion((0, 0, 1), rad(-101))
    W["P"].rotation_quaternion = Quaternion((0, 0, 1), rad(101))
    plac_noc(N, M, y0=-15.5, y1=9.0, x=8.0, ile=6000, srodek=(0, -7, 4.5), rozm=(9, 13, 10), mgla=0.020, domy=((-7.6, -7.5, 78, 5.0, 5.2, 4.0, 2),), ry=(-12, -2), krople=150, swiat=0.30)
    P.drzewo(-2.6, 9.5, 9, ziarno=2), P.drzewo(3.1, 12.5, 11, ziarno=5), P.drzewo(0.4, 17, 10, ziarno=9)
    # upiorna poświata zza bramy rysuje sylwetkę; ciepłe okno z boku zostaje za plecami
    R.swiatlo("AREA", (0.3, 10.5, 5.5), (0, -6, 1.5), 5200, UPIOR, 5.5)
    R.swiatlo("SPOT", (0, 8, 1.2), (0, -9, 2.2), 2600, "A8F0E8", 0.5, 60)
    R.swiatlo("AREA", (-5.0, -7.6, 2.6), (0, -7, 1.8), 170, CIEPLO, 1.6)
    R.swiatlo("AREA", (6, -13, 9), (0, -5, 2), 260, CHLOD, 4.0)
    P.blyskawica(0, N, -0.02, 5.0, (5, -8, 16), (0, 0, 3), rytm=((0, 1.0), (0.10, 0.75), (0.16, 0.2), (0.24, 0.65), (0.42, 0.12), (0.9, 0.0)))
    tata = C.zbuduj("tata", "tata", SK["tata"], "tata")
    banka = banka_mleka(tata)

    def gra(t):
        p = G.marsz((0.05, -7.0), 180, 0.46, 1 / 1.04, SK["tata"], t, -1.0, 99, faza=0.10)
        p = C.dodaj(p, dict(tulow=(4, 0, 0), glowa=(-5, 0, 0), ramieP=(-10, 8, 0), lokiecP=-14))
        p["ogon"] = [(a + b[0], b[1]) for (a, _), b in zip(C.OGON_DOL, p["ogon"])]
        return p
    G.graj(tata, gra, N, ziarno=1, po=lambda kl, t, K: banka(kl, t))
    G.kamera(N, lambda t: dict(poz=(1.55 - 0.16 * t, -15.0 + 0.62 * t, 0.85 + 0.10 * t), cel=(0.10, -2.5, 3.25 - 0.04 * t), ogn=31 + 1.2 * t, przysl=1.8, ostrosc=(0, -6 + 1.06 * t, 2.5), reka=0.30))


def banka_mleka(K):
    """Pusta bańka na mleko w prawej łapie: pałąk trzyma się dłoni, korpus wisi pionowo i kołysze się."""
    bl = F.m_tekstura("blacha", "metal", 0.55, (0.62, 0.68, 0.78), 1.35, (0.12, 0.62), 0.25, 0.01, metal=1.0, roznica=0.0, nasyc=0.35)
    k = F.pusty("banka_m")
    v, f = F.obrotowa([(0.0, -1.02), (0.26, -1.02), (0.28, -0.98), (0.28, -0.52), (0.25, -0.44), (0.15, -0.36), (0.14, -0.28), (0.18, -0.25), (0.18, -0.21), (0.0, -0.19)], 32)
    F.obiekt("banka_k", F.siatka("banka_k", v, f, bl), k)
    fi = np.linspace(0, math.pi, 14)
    v, f = F.rura(np.stack([0.20 * np.cos(fi), 0 * fi, -0.26 + 0.27 * np.sin(fi)], 1), 0.016, 6)
    F.obiekt("banka_p", F.siatka("banka_p", v, f, bl), k)

    def po(kl, t):
        bpy.context.view_layer.update()
        m = K["B"]["dlonP"].matrix_world
        k.location = m @ Vector((0, 0, -0.24))
        k.rotation_quaternion = Quaternion((0, 0, 1), rad(90)) @ Quaternion((0, 1, 0), rad(9 * math.sin(t * 6.0 + 0.6))) @ Quaternion((1, 0, 0), rad(3 * math.sin(t * 5 + 2)))
        F.nagraj(k, kl)
    return po


# ------------------------------------------------------------------ 2. ostatnie spojrzenie i trzask
KAM2 = dict(poz=(0.75, -8.0, 1.75), cel=(0.0, 0.0, 3.05), ogn=39)


def u2(N, D):
    e = T["trzask"] - D
    M = P.mat()
    P.mur(M, gora=11.5)
    W = P.wrota(M, dziura=False, lancuchy=False)
    plac_noc(N, M, y0=-9.5, y1=9.0, x=7.0, ile=4200, srodek=(0, -3, 4), rozm=(7, 9, 9), mgla=0.020, ry=(-7, -0.5), rx=(-3, 3), krople=90, swiat=0.30)
    P.drzewo(-2.6, 9.5, 9, ziarno=2), P.drzewo(3.1, 12.5, 11, ziarno=5)
    tyl = R.swiatlo("AREA", (0.3, 10.5, 5.5), (0, -6, 1.5), 5200, UPIOR, 5.5)
    przod = R.swiatlo("AREA", (5.2, -5.0, 4.6), (0, 0, 3.4), 520, CHLOD, 1.8)
    R.swiatlo("AREA", (-4.5, -6.5, 2.2), (0, 0, 2.5), 90, CIEPLO, 1.5)
    G.swiatlo_klatki(tyl, N, lambda t: 5200 * (1 - 0.85 * gl(t, e - 0.35, e)))
    G.swiatlo_klatki(przod, N, lambda t: 520 + 250 * odc(t, e, e + 0.03) * math.exp(-max(0, t - e) / 0.12))
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        u = wej(t, e - 1.05, e)
        kat = 101 * (1 - u) + (1.6 * math.exp(-(t - e) / 0.10) * abs(math.sin((t - e) * 34)) if t > e else 0) + 0.8 * szum(t, 3, 1.4) * (1 - u)
        for n, s in (("L", -1), ("P", 1)):
            W[n].rotation_quaternion = Quaternion((0, 0, 1), rad(s * max(0.0, kat)))
            F.nagraj(W[n], kl, loc=False)
    tata = C.zbuduj("tata", "tata", SK["tata"], "tata")
    banka = banka_mleka(tata)

    def gra(t):
        ob = gl(t, 0.10, 0.62) * (1 - gl(t, 1.55, 2.0))
        p = G.marsz((0.0, 0.0), 180, 0.50, 1.12, SK["tata"], t, 1.80, 99, faza=0.12)
        p = C.dodaj(p, dict(tulow=(2, -36 * ob, 0), biodra_rot=(0, -16 * ob, 0), glowa=(-4 - 5 * ob, -56 * ob, 6 * ob), ramieP=(-8, 8, 0), lokiecP=-12))
        p["ogon"] = [(a + b[0], b[1]) for (a, _), b in zip(C.OGON_DOL, p["ogon"])]
        p["oczy"] = dict(zamk=0.26 + 0.16 * gl(t, 0.9, 1.5), x=-0.055 * ob, z=-0.02, zrenica=0.155)
        p["brwi"] = (0.03, 0.03, -13)
        p["uchoL"] = p["uchoP"] = (22, 14)
        return p
    G.graj(tata, gra, N, ziarno=1, mrug=(1.18,), po=lambda kl, t, K: banka(kl, t))
    P.widoczny(tata["B"]["root"], 1, N, ((-9, e - 0.02),))                   # za zamkniętymi wrotami ogon przenikałby deski
    G.pyl(N, (e,), (-2.6, 2.6), (-0.35, 0.1), (5.0, 8.2), 110, 0.03)
    G.pyl(N, (e,), (-2.8, 2.8), (-0.5, 0.0), (0.05, 0.3), 50, 0.02)
    G.kamera(N, lambda t: dict(poz=(KAM2["poz"][0] + 2.3 * (1 - gl(t, 0.5, 3.3)), KAM2["poz"][1] + 2.0 * (1 - gl(t, 0.5, 3.3)) - 0.10 * t, KAM2["poz"][2] + 0.5 * (1 - gl(t, 0.5, 3.3))), cel=(0.0, 0.0, KAM2["cel"][2] + 0.45 * (1 - gl(t, 0.5, 3.3))),
                               ogn=KAM2["ogn"] + 3 * (1 - gl(t, 0.2, 3.0)), przysl=2.0, ostrosc=(0, 0.2, 3), reka=0.22), ((e, 0.16, 0.13),))


# ------------------------------------------------------------------ 3. siedem świeczek (siedem lat w jednym kadrze)
SW_X = (1.62, 1.40, 1.18, 0.96, 0.74, 0.52, 0.30)
SW_Y = -2.35


def u3(N, D):
    R.swiat("8FA6C8", 0.55)
    M = P.mat()
    P.mur(M, gora=11.5)
    P.wrota(M, dziura=True, lancuchy=True)
    P.plac(M, y0=-9.5, y1=1.0, x0=-7, x1=7)
    R.mgla((0, -3, 5), (18, 18, 12), 0.012, "C4CEDC", 0.3)
    # rok = inny kolor dnia: wiosna, lato, jesień, zima… coraz chłodniej i ciemniej
    BARWY = (("FFE2B0", 2.6, (-4, -9, 7)), ("FFF0D0", 3.4, (-1, -8, 10)), ("FFB070", 2.4, (5, -9, 5)), ("CFE0FF", 2.6, (3, -9, 8)), ("FFC890", 1.9, (-6, -8, 4)), ("B8CCF4", 1.7, (4, -8, 7)), ("A6BCEC", 1.7, (-5, -9, 7)))
    gr = list(LATA) + [99]
    for i, (kol, moc, poz) in enumerate(BARWY):
        s = R.swiatlo("SUN", poz, (0, 0, 1), 0, kol, 0.06)
        G.swiatlo_klatki(s, N, lambda t, i=i, moc=moc: moc if gr[i] <= t + 1e-4 < gr[i + 1] else 0.0)
        F.schodkowo(s.data)
    wys = (0.20, 0.17, 0.24, 0.22, 0.30, 0.36, 0.55)
    for i, x in enumerate(SW_X):
        y = SW_Y + 0.07 * math.sin(i * 2.1)
        nowa, h = Z.swieca((x, y, 0.0), 0.55, 0.085)
        P.widoczny(nowa, 1, N, [(gr[i], gr[i + 1])])
        if i < 6:
            stara, _ = Z.swieca((x, y, 0.0), wys[i], 0.10, True)
            P.widoczny(stara, 1, N, [(gr[i + 1], 99)])
        pl = Z.plomien(None, (x + 0.012, y, h - 0.02), 0.24, 2.0, i)
        sw = R.swiatlo("POINT", (x, y - 0.05, h + 0.16), moc=14, kolor="FF9A45", rozm=0.05)
        Z.migotaj([pl], sw, 0, N, 14, 0.8, None, i)
        P.widoczny(pl, 1, N, [(gr[i], gr[i + 1])])
        G.swiatlo_klatki(sw, N, lambda t, i=i: 14 * (1 + 0.15 * szum(t, i, 4)) if gr[i] <= t + 1e-4 < gr[i + 1] else 0.0)
        F.schodkowo(sw.data)
    cr = C.zbuduj("crycket", "crycket", SK["crycket"], "crycket")
    SKALE = (0.40, 0.46, 0.53, 0.60, 0.67, 0.74, 0.80)
    B = cr["B"]

    def gra(t):
        i = max(j for j in range(7) if t + 1e-4 >= LATA[j] or j == 0)
        s = t - LATA[i]
        p = dict(poz=(SW_X[i] - 0.52 - 0.05 * i, -2.95, 0), kier=170, ogon=C.OGON)
        if i == 0:                                                       # maluch wspina się na palce i macha do bramy
            p.update(glowa=(16, 0, 0), ramieP=(150 + 14 * math.sin(s * 16), 22, 0), lokiecP=20, biodra=(0, 0, 0.03), uchoL=(-6, 0), uchoP=(-6, 0))
        elif i == 1:
            p.update(glowa=(14, 0, 8), ramieL=(18, 14, 0), ramieP=(18, 14, 0), lokiecL=30, lokiecP=30)
        elif i == 2:
            p.update(glowa=(18, 10, 0), ramieL=(130, 26, 0), ramieP=(130, 26, 0), lokiecL=30, lokiecP=30, tulow=(-4, 0, 0))
        elif i == 3:
            p.update(glowa=(8, -14, 0), uchoL=(10, 6), uchoP=(10, 6))
        elif i == 4:
            p.update(glowa=(4, 0, -8), uchoL=(18, 10), uchoP=(18, 10), ogon=[(6, 0), (12, 0), (16, 0), (14, 0), (10, 0)])
        elif i == 5:
            p.update(glowa=(-8, 0, 0), uchoL=(26, 14), uchoP=(26, 14), ogon=C.OGON_DOL, tulow=(6, 0, 0))
        else:                                                            # siódmy rok: siada ciężko i spuszcza głowę
            u = gl(s, 0.0, 0.8)
            p.update(biodra=(0, 0.10 * u, -0.46 * u), stopaL=(0.34, -0.34 * u, 0), stopaP=(-0.34, -0.34 * u, 0), tulow=(6 + 12 * u, 0, 0), glowa=(-6 - 16 * gl(s, 0.35, 1.5), 0, 5 * gl(s, 0.6, 1.8)),
                     ramieL=(26 * u, 10, 0), ramieP=(26 * u, 10, 0), lokiecL=30, lokiecP=30, uchoL=(34, 16), uchoP=(34, 16), ogon=[(-20 * u - 30 * (1 - u), 0), (8, 0), (14, 0), (18, 0), (14, 0)])
        return p

    def po(kl, t, K):
        i = max(j for j in range(7) if t + 1e-4 >= LATA[j] or j == 0)
        B["root"].scale = (SKALE[i],) * 3
        F.nagraj(B["root"], kl, loc=False, rot=False, sk=True)
        for j, o in enumerate(B["szalik"]):                              # szalik od babci dostał dopiero w tym roku
            for q in o.children_recursive:
                if q.type != "EMPTY":
                    q.hide_render = i < 5
                    q.keyframe_insert("hide_render", frame=kl)
    G.graj(cr, gra, N, ziarno=2, po=po, wiatr=0.7)
    for o in bpy.data.objects:
        if o.name.startswith("crycket_szalik"):
            for kl in range(0, N + 2):
                t = (kl - 1) / KL
                o.hide_render = t + 1e-4 < LATA[5]
                o.keyframe_insert("hide_render", frame=kl)
    G.kamera(N, lambda t: dict(poz=(KAM2["poz"][0] * (1 - 0.6 * gl(t, 2.4, 4.3)), KAM2["poz"][1] - 0.35 + 0.75 * gl(t, 2.0, 4.6), KAM2["poz"][2] - 0.35 * gl(t, 2.4, 4.4)), cel=(0.26 + 0.06 * gl(t, 0.2, 3.4), 0, KAM2["cel"][2] - 0.25 - 1.20 * gl(t, 2.0, 4.2)),
                               ogn=KAM2["ogn"], przysl=2.2, ostrosc=(0, -2.6, 1.2), reka=0.12))
    bpy.context.scene.render.use_motion_blur = False


# ------------------------------------------------------------------ 4. zdmuchnięcie
def u4(N, D):
    e = T["zdmuch"] - D
    M = P.mat()
    P.plac(M, y0=-17, y1=-0.6, x0=-7, x1=7)
    for d in ((-4.6, -15.5, 12, 5.0, 5.2, 4, 2), (4.4, -17.0, -10, 5.5, 6.0, 4, 2), (0.3, -21, 0, 5.0, 4.6, 4, 2)):
        P.dom(M, *d)
    R.mgla((0, -10, 5), (24, 26, 12), 0.012, "8FA3D0", 0.3)
    R.swiat("22335C", 0.55)
    R.swiatlo("AREA", (-4.0, -7.5, 5.5), (0, -2.6, 1.8), 760, CHLOD, 2.0)
    R.swiatlo("AREA", (3.8, -6.5, 3.5), (0, -2.6, 1.6), 190, CHLOD, 1.6)
    R.swiatlo("AREA", (2.6, 1.8, 4.2), (0, -2.6, 1.4), 210, CHLOD, 2.0)
    for i, x in enumerate(SW_X[:6]):
        Z.swieca((x - 0.1, -2.35 + 0.07 * math.sin(i * 2.1), 0), (0.20, 0.17, 0.24, 0.22, 0.30, 0.36)[i], 0.10, True)
    sx, sy, sz = 0.0, -1.62, 0.52                                         # świeca stoi na skrzynce tuż przed nosem
    P.skrzynia(M, sx, sy, 8, 0.52)
    _, h = Z.swieca((sx, sy, sz), 0.42, 0.085)
    pl = Z.plomien(None, (sx + 0.012, sy, sz + h - 0.02), 0.26, 2.0, 1)
    sw = R.swiatlo("POINT", (sx, sy + 0.07, sz + h + 0.16), moc=36, kolor="FFB468", rozm=0.05)
    Z.migotaj([pl], sw, 0, N, 36, 0.7, e, 1)
    G.dym(N, (sx + 0.015, sy, sz + h + 0.03), e + 0.03, ile=26, r=0.016, wys=1.2, moc=0.55)
    cr = C.zbuduj("crycket", "crycket", SK["crycket"], "crycket", 1.3)

    def gra(t):
        wd = gl(t, 3.05, 3.85) * (1 - gl(t, e - 0.16, e + 0.02))
        dm = gl(t, e - 0.16, e - 0.02) * (1 - gl(t, e + 0.16, e + 0.42))
        g = klucze(t, (0, (-9, 0, 3)), (0.7, (-9, 0, 3)), (1.35, (7, -5, -2)), (2.35, (7, -5, -2)), (2.9, (-6, 0, 2)))
        return dict(poz=(0.0, -2.72, 0), kier=180, biodra=(0, 0.10, -0.46), stopaL=(0.34, -0.34, 0), stopaP=(-0.34, -0.34, 0),
                    tulow=(12 - 8 * wd + 9 * dm, 0, 0), glowa=(g[0] + 7 * wd - 6 * dm, g[1], g[2]), oddech=1.6 * wd - 1.0 * dm,
                    ramieL=(24, 8, 0), ramieP=(24, 8, 0), lokiecL=30, lokiecP=30, ogon=C.OGON_DOL,
                    oczy=dict(zamk=klucze(t, (0, 0.20), (0.6, 0.24), (1.3, 0.06), (2.3, 0.08), (2.9, 0.34), (3.3, 0.40), (3.75, 0.98), (e + 0.30, 0.98), (e + 0.46, 0.42)),
                              x=klucze(t, (0.7, 0.0), (1.3, 0.012), (2.4, 0.012), (2.8, 0.0)), z=klucze(t, (0, -0.06), (0.7, -0.06), (1.3, 0.03), (2.4, 0.03), (2.9, -0.06)), zrenica=0.150 + 0.006 * szum(t, 5, 1)),
                    brwi=(0.045, 0.045, -17 - 4 * wd), usta=0.32 * dm + 0.10 * wd, uchoL=(26 + 8 * wd, 12), uchoP=(26 + 8 * wd, 12))
    G.graj(cr, gra, N, ziarno=2, mrug=(1.05, 2.42), wiatr=0.25, zycie=0.7)
    G.kamera(N, lambda t: dict(poz=(0.34 - 0.05 * t, 2.55 - 0.17 * t, 1.46), cel=(0.0, -2.4, 1.42 + 0.02 * t), ogn=50 + 1.6 * t, przysl=0.9,
                               ostrosc=(0.0, -2.72 + 0.62, 1.6), reka=0.16))


# ------------------------------------------------------------------ 5. babcia przestaje dziergać
def portret_obraz():
    p = os.path.join(MEDIA, "portret_taty.png")
    return p if os.path.exists(p) else None


def u5(N, D):
    e = T["druty_stop"] - D
    M = Z.mat()
    Z.izba(M)
    pl, sw = Z.kominek(M, 2.2)
    G.swiatlo_klatki(sw, N, lambda t: 0)
    Z.migotaj(pl, sw, 0, N, 250, 1.0)
    for kl in range(0, N + 2):                                            # ogień przygasa, gdy druty milkną
        t = (kl - 1) / KL
        sw.data.energy *= 1
    Z.fotel(M, (0.15, 0.85, 0), -10)
    Z.portret(M, (-0.98, 3.30, 4.02), (0, 0, 0), 1.0, portret_obraz())
    Z.klebek((-0.95, -0.55, 0.28))
    R.swiat("101728", 0.35)
    R.swiatlo("AREA", (-4.0, -2.2, 3.6), (0, 0.6, 2.2), 150, CHLOD, 1.6)
    R.swiatlo("AREA", (1.2, 3.0, 3.4), (0.1, 0.8, 2.6), 60, "FF9A50", 0.8)
    R.swiatlo("AREA", (2.9, -2.6, 2.3), (0.1, 0.4, 2.2), 230, "FFC08A", 1.2)
    R.swiatlo("AREA", (0.0, -4.6, 1.0), (0.1, 0.2, 1.6), 24, "FFC890", 1.2)
    R.mgla((0, -1, 2.7), (9, 9, 5.3), 0.010, "FFD8B0", 0.3)
    bb = C.zbuduj("babcia", "babcia", SK["babcia"], "babcia", 1.2)
    B = bb["B"]
    widok(B["spodnica"], False)
    suk = F._mat["suknia"]
    F.obiekt("kolana", F.siatka("kolana", *F.superel((0.80, 0.62, 0.27), 3.0, 18), suk), B["biodra"], (0, -0.42, 0.06))
    F.obiekt("poly", F.siatka("poly", *F.superel((0.78, 0.15, 0.56), 3.2, 18, lambda v: np.stack([v[:, 0], v[:, 1] + 0.03 * np.sin(v[:, 0] * 17), v[:, 2]], 1)), suk), B["biodra"], (0, -0.98, -0.34), (4, 0, 0))
    for zn in (1, -1):
        F.obiekt("kapec", F.siatka("kapec", *F.superel((0.21, 0.30, 0.13), 2.6, 12), F.m_tekstura("kapcie", "boucle", 1.4, (0.62, 0.16, 0.20), 1.8, (0.8, 1), 1.0, 0.04, roznica=0.0, nasyc=0.1)), B["biodra"], (zn * 0.30, -1.14, -0.98))
    dr = Z.robotka(B["tulow"], (0, -0.98, 0.34))

    def tempo(t):                                                          # dzierganie zwalnia i urywa się w T["druty_stop"]
        return 1 - odc(t, e - 0.05, e + 0.02)

    def gra(t):
        w = tempo(t)
        a = math.sin(t * 2 * math.pi * 3.1) * w
        b = math.sin(t * 2 * math.pi * 3.1 + 2.0) * w
        p = dict(poz=(0.15, 0.90, 0.345), kier=-10, biodra=(0, 0, 0), stopaL=(0.3, -0.5, 0.4), stopaP=(-0.3, -0.5, 0.4), ogon=[(0, 60), (0, 30), (0, 20), (10, 10), (10, 10)],
                 tulow=(9 - 3 * gl(t, e, e + 0.5), 0, 0.8 * a),
                 glowa=klucze(t, (0, (-17, -4, 0)), (e, (-17, -4, 0)), (e + 0.12, (-15, -4, 0)), (e + 0.75, (-3, -3, 4))),
                 siegL=(0.27 + 0.015 * a, -0.84, 0.44 + 0.035 * a), siegP=(-0.27 + 0.015 * b, -0.84, 0.44 + 0.035 * b), dlonL=(18, 0, -20), dlonP=(18, 0, -20),
                 oczy=dict(zamk=klucze(t, (0, 0.52), (e + 0.05, 0.52), (e + 0.12, 0.40), (e + 0.45, 0.06)), x=klucze(t, (0, 0.0), (e + 0.35, 0.0), (e + 0.7, 0.008)),
                           z=klucze(t, (0, -0.075), (e + 0.10, -0.075), (e + 0.48, 0.022)), zrenica=klucze(t, (0, 0.11), (e, 0.11), (e + 0.25, 0.165))),
                 brwi=(0.02 * gl(t, e, e + 0.4), 0.02 * gl(t, e, e + 0.4), -6), uchoL=(-8 * gl(t, e, e + 0.1), 0), uchoP=(-8 * gl(t, e, e + 0.1), 0))
        return p

    def po(kl, t, K):
        w = tempo(t)
        for i, d in enumerate(dr):
            zn = 1 if i == 0 else -1
            d.rotation_quaternion = Quaternion((0, 1, 0), rad(zn * 9 * math.sin(t * 2 * math.pi * 3.1 + i * 2.0) * w)) @ Quaternion((1, 0, 0), rad(11 * math.sin(t * 2 * math.pi * 3.1 + 1 + i * 2.2) * w))
            F.nagraj(d, kl, loc=False)
    G.graj(bb, gra, N, ziarno=4, mrug=(1.3,), po=po, zycie=0.45)
    G.kamera(N, lambda t: dict(poz=(-0.80 + 0.05 * t, -5.15 + 0.10 * t + 0.60 * gl(t, e, e + 1.3), 2.25), cel=(0.10, 0.6, 1.98 + 0.45 * gl(t, 0.2, e + 0.7)), ogn=36 + 4 * gl(t, e, e + 1.3), przysl=1.1,
                               ostrosc=(0.12, 0.05, 2.3), reka=0.15))


# ------------------------------------------------------------------ 6. północ, skrzyp drzwi
def u6(N, D):
    e = T["drzwi"] - D
    M = Z.mat()
    Z.izba(M, h=5.4)
    Z.lozko(M, (0, 1.6, 0))
    R.swiat("0E1730", 0.30)
    ok = R.swiatlo("AREA", (-3.6, 0.2, 5.0), (0.1, 2.3, 1.7), 330, CHLOD, 0.9)
    R.swiatlo("AREA", (2.6, 3.2, 4.6), (0, 2.4, 1.6), 90, "8FA4FF", 1.5)
    G.swiatlo_klatki(ok, N, lambda t: 330 * (1 + 0.10 * szum(t, 9, 3.0)) + 900 * imp(t, 1.05, 0.22) * (0.5 + 0.5 * math.sin(t * 90)))
    # smuga światła latarni spod drzwi przesuwa się po kołdrze i twarzy
    sm = R.swiatlo("SPOT", (4.3, 0.6, 1.9), (0, 2.4, 2.0), 0, "FFB264", 0.03, 15, miekko=0.25)
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        u = gl(t, e - 0.05, e + 1.0)
        sm.rotation_quaternion = R.patrz(sm.location, (0.25, 1.35 + 1.60 * u, 1.75 + 0.50 * u))
        F.nagraj(sm, kl, loc=False)
        sm.data.energy = 1500 * gl(t, e - 0.08, e + 0.25) * (1 + 0.12 * szum(t, 4, 5))
        sm.data.keyframe_insert("energy", frame=kl)
    R.mgla((0, 0, 2.7), (9, 9, 5.3), 0.012, "B8C8F0", 0.3)
    cr = C.zbuduj("crycket", "crycket", SK["crycket"], "crycket", 1.3)
    B = cr["B"]
    for o in list(B["root"].children_recursive):
        o.hide_render = True
    for q in (B["glowa"], B["dlonL"], B["dlonP"]):
        for o in q.children_recursive:
            o.hide_render = False

    def gra(t):
        g = klucze(t, (0, (-16, 2, 0)), (e + 0.02, (-16, 2, 0)), (e + 0.22, (-13, 17, 3)), (N / KL, (-11, 19, 4)))
        return dict(poz=(0, -1.18 + 1.6, 1.62), lezy=-90, glowa=g, siegL=(0.36, -0.40, 0.66), siegP=(-0.36, -0.40, 0.66), dlonL=(66, 0, -16), dlonP=(66, 0, -16),
                    oczy=dict(zamk=klucze(t, (0, 0.55), (0.16, 0.10), (e, 0.12), (e + 0.10, 0.0)), x=klucze(t, (0.2, 0.0), (0.9, -0.02), (1.4, 0.0), (e, 0.0), (e + 0.10, 0.075)), z=klucze(t, (0, 0.0), (e, 0.01), (e + 0.1, -0.015)),
                              zrenica=klucze(t, (0, 0.135), (e, 0.14), (e + 0.35, 0.195))),
                    brwi=klucze(t, (0, (0.0, 0.0, -10)), (e, (0, 0, -10)), (e + 0.14, (0.07, 0.07, -8))), uchoL=klucze(t, (0, (4, 8)), (e - 0.02, (4, 8)), (e + 0.08, (-14, -4))), uchoP=klucze(t, (0, (4, 8)), (e + 0.04, (4, 8)), (e + 0.16, (-14, -4))))

    def lapki(kl, t, K):                                                     # obie łapki trzymają brzeg kołdry; na skrzyp drzwi podciągają ją pod brodę
        bpy.context.view_layer.update()
        u = gl(t, e + 0.04, e + 0.30)
        for zn, q in ((1, "L"), (-1, "P")):
            o = K["B"]["dlon" + q]
            m = Matrix.Translation((zn * 0.50 + 0.004 * math.sin(t * 55 + zn) * u, 1.80 + 0.05 * u, 1.60 + 0.05 * u)) @ (Quaternion((0, 0, 1), rad(zn * 14)) @ Quaternion((1, 0, 0), rad(-90 + 34 - 6 * u))).to_matrix().to_4x4() @ Matrix.Scale(SK["crycket"], 4)
            o.matrix_world = m
            F.nagraj(o, kl)
    G.graj(cr, gra, N, ziarno=2, mrug=(1.35,), zycie=0.6, po=lapki)
    G.kamera(N, lambda t: dict(poz=(0.80 - 0.10 * t, 1.02 + 0.15 * t, 4.86 - 0.12 * t), cel=(0.08 + 0.16 * gl(t, 0.8, 3.0), 2.12, 1.80), ogn=28.5 + 1.3 * t, przysl=1.2, ostrosc=(0.0, 2.45, 2.25), przechyl=-5 + 1.2 * t, reka=0.12))


# ------------------------------------------------------------------ 7. babcia w burzy z tortem
def u7(N, D):
    M = P.mat()
    plac_noc(N, M, y0=-14, y1=9.0, x=8, ile=6500, srodek=(0, 0.6, 4), rozm=(9, 9.5, 9), mgla=0.017, domy=((-0.9, 5.4, 6, 5.2, 5.6, 4, 2), (6.6, 4.4, -22, 4.6, 5.0, 4, 2), (-7.2, 2.6, 50, 4.6, 5.0, 4, 2)), rx=(-3, 3), ry=(-8, 2), krople=130, swiat=0.34)
    R.swiatlo("AREA", (3.5, 3.0, 7), (0, -3, 2), 720, CHLOD, 2.0)
    R.swiatlo("AREA", (-4, 1.0, 5), (0, -3, 2), 260, UPIOR, 2.0)
    R.swiatlo("AREA", (-3.4, -5.6, 3.4), (0, -1.4, 2), 150, CHLOD, 1.4)
    P.blyskawica(0, N, 0.02, 4.0, (6, 8, 16), (0, -3, 2), rytm=((0, 0.8), (0.07, 0.1), (0.13, 1.0), (0.24, 0.25), (0.5, 0.05), (0.8, 0.0)))
    # Crycket w oknie na piętrze: ciemna główka z uszami na tle światła
    cz = F.m_gladki("cien_okna", "0A0706", 0.9)
    cg = F.pusty("glowka", None, (-1.98, 3.08, 4.06))
    F.obiekt("gl", F.siatka("gl", *F.superel((0.21, 0.05, 0.17), 4, 10), cz), cg)
    for s in (1, -1):
        F.obiekt("us", F.siatka("us", *F.rura([(s * 0.12, 0, 0.1), (s * 0.15, 0, 0.33)], [0.075, 0.005], 6), cz), cg)
    F.obiekt("ram", F.siatka("ram", *F.superel((0.15, 0.05, 0.16), 3, 8), cz), cg, (0, 0, -0.28))
    bb = C.zbuduj("babcia", "babcia", SK["babcia"], "babcia", 1.1)
    to = Z.tort(M, (0, 0, 0), 0.74)
    la = lampa((0, 0, 0), 0.92, 78, N, 6)

    def gra(t):
        p = G.marsz((0.15, -0.55), 0, 0.29, 1 / 1.30, SK["babcia"], t, -1.0, 99, faza=0.12, sila=0.9)
        p = C.dodaj(p, dict(tulow=(9, 0, 0), glowa=(-8, 0, 0)))
        p["glowa"] = C.dodaj(dict(g=p["glowa"]), dict(g=klucze(t, (0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.35, (2, 26, 0)), (1.9, (2, 26, 0)), (2.3, (0, -4, 0)))))["g"]
        p["siegL"], p["siegP"] = (0.70, -0.72, 0.52 + 0.02 * math.sin(t * 9.6)), (-0.36, -0.92, 0.30 + 0.015 * math.sin(t * 9.6 + 1))
        p["dlonL"], p["dlonP"] = (-10, 0, 0), (70, 0, 0)
        p["oczy"] = dict(zamk=0.22, x=klucze(t, (1.0, 0.0), (1.2, 0.055), (1.9, 0.05), (2.2, 0.0)), z=-0.01, zrenica=0.12)
        p["brwi"] = (-0.03, -0.03, 6)
        p["uchoL"] = p["uchoP"] = (30, 16)
        return p

    def po(kl, t, K):
        bpy.context.view_layer.update()
        b = K["B"]
        q = b["dlonL"].matrix_world @ Vector((0, -0.05, -0.26))
        la.location = q
        la.rotation_quaternion = Quaternion((0, 1, 0), rad(7 * math.sin(t * 4.8 + 1))) @ Quaternion((1, 0, 0), rad(6 * math.sin(t * 4.1)))
        F.nagraj(la, kl)
        q = b["dlonP"].matrix_world @ Vector((0, 0, -0.10))
        to.location = q + Vector((0.12, -0.20, 0.17))
        to.rotation_quaternion = Quaternion((0, 0, 1), rad(-60)) @ Quaternion((1, 0, 0), rad(2 * math.sin(t * 5)))
        F.nagraj(to, kl)
        s = 1 + 0.02 * math.sin(t * 9.6)
        b["spodnica"].rotation_quaternion = Quaternion((1, 0, 0), rad(3 * math.sin(t * 9.67))) @ Quaternion((0, 1, 0), rad(3.5 * math.sin(t * 4.83)))
        b["spodnica"].scale = (s, 2 - s, 1)
        F.nagraj(b["spodnica"], kl, loc=False, sk=True)
    G.graj(bb, gra, N, ziarno=4, mrug=(0.75, 2.6), po=po)
    v = 2 * 0.29 / 1.30 * SK["babcia"]
    G.kamera(N, lambda t: dict(poz=(-0.55 + 0.05 * t, -6.9 - v * t * 0.92, 1.65), cel=(-0.28, -0.9 - v * t, 2.28), ogn=36 + 0.8 * t, przysl=1.3,
                               ostrosc=klucze(t, (0, (0.1, -1.3, 2.2)), (3.0, (0.1, -1.3 - v * 3, 2.2)), (3.7, (-2.2, 3.1, 4.0))), reka=0.45))


# ------------------------------------------------------------------ 8. za beczką
def brama_noc(N, M, W0=True, deszcz=True, x=8.0, y0=-13.5, ile=5200, srodek=(0, -4.2, 4), rozm=(9, 8.5, 9), krople=120, rx=(-3.5, 3.5), ry=(-9, -0.6), mgla=0.016, swiat=0.30, gora=9.6, gr=0.0055):
    P.mur(M, x0=-8.2, x1=8.2, gora=gora)
    W = P.wrota(M, dziura=True, lancuchy=True, dol_lan=3.6)
    plac_noc(N, M, y0=y0, y1=1.0, x=x, ile=ile, srodek=srodek, rozm=rozm, krople=krople, rx=rx, ry=ry, mgla=mgla, swiat=swiat, deszcz=deszcz, gr=gr)
    return W


BECZKA = (1.05, -6.15)


def klecz(p, u=1.0, y=0.0):
    p["biodra"] = (0, y, -0.40 * u)
    p["stopaL"], p["stopaP"] = (0.30, 0.22 * u, 0.0), (-0.30, 0.22 * u, 0.0)
    return p


def spodnica_klecz(K, u=1.0):
    b = K["B"]["spodnica"]
    b.scale = (1 + 0.10 * u, 1 + 0.10 * u, 1 - 0.44 * u)


def u8(N, D):
    M = P.mat()
    brama_noc(N, M, ile=2800, mgla=0.006, swiat=0.24)
    P.beczka(M, *BECZKA, 1.10), P.beczka(M, 2.35, -5.85, 1.1), P.skrzynia(M, 3.25, -6.7, 20, 1.0)
    R.swiatlo("AREA", (-5, -1.2, 7), (-0.3, -2.6, 1.6), 620, CHLOD, 1.6)
    R.swiatlo("AREA", (5, -3.0, 6), (1, -7, 1.4), 330, UPIOR, 1.6)
    R.swiatlo("AREA", (-2.2, -11.0, 4.5), (1.4, -7.4, 1.4), 330, CHLOD, 1.4)
    cr = C.zbuduj("crycket", "crycket", SK["crycket"], "crycket", 1.1)
    t1 = 1.48

    def gra(t):
        p = G.marsz((2.15, -9.72), 200, 0.50, 1.515, SK["crycket"], t, -0.6, t1, faza=0.2, sila=1.2)
        u = gl(t, t1 - 0.05, t1 + 0.40)
        p = C.dodaj(p, dict(tulow=(14 + 4 * u, 0, 0), biodra=(0, 0, -0.30 * u), glowa=(4 * u, 0, 0)))
        p["kier"] = 200 - 18 * u
        zer = gl(t, t1 + 0.45, t1 + 0.85)
        p["glowa"] = (p["glowa"][0] + 6 * zer, p["glowa"][1] + 8 * zer, p["glowa"][2] + 8 * zer)
        p["poz"] = (p["poz"][0] - 0.40 * zer, p["poz"][1], 0)
        if u > 0.02:
            zn = tuple(p["ramieL"])
            G.dlon_do(p, SK["crycket"], "L", (0.72, -6.52, 1.47), u, (0.72, -0.25, -0.05))
            G.dlon_do(p, SK["crycket"], "P", (1.38, -6.52, 1.47), u, (-0.72, -0.25, -0.05))
        p["ogon"] = [(a, b[1] * 0.6) for (a, _), b in zip(C.OGON, p["ogon"])]
        p["uchoL"] = p["uchoP"] = (-6 * u + 14 * (1 - u), 4)
        return p
    G.graj(cr, gra, N, ziarno=2, wiatr=0.6)
    bb = C.zbuduj("babcia", "babcia", SK["babcia"], "babcia", 0.8)
    la = lampa((0, 0, 0), 0.92, 210, N, 6)

    def grab(t):
        p = G.marsz((-0.30, -3.30), 180, 0.30, 0.80, SK["babcia"], t, -1.0, 1.9, faza=0.2, sila=0.9)
        u = gl(t, 2.0, 2.7)
        p = klecz(p, 0.6 * u) if u > 0 else p
        p["ramieL"], p["lokiecL"] = (48, 26, 0), 30
        p["tulow"] = (8 + 8 * u, 0, 0)
        return p

    def pob(kl, t, K):
        bpy.context.view_layer.update()
        la.location = K["B"]["dlonL"].matrix_world @ Vector((0, -0.05, -0.26))
        la.rotation_quaternion = Quaternion((0, 1, 0), rad(6 * math.sin(t * 4.8)))
        F.nagraj(la, kl)
        spodnica_klecz(K, 0.6 * gl(t, 2.0, 2.7))
        F.nagraj(K["B"]["spodnica"], kl, loc=False, sk=True)
    G.graj(bb, grab, N, ziarno=4, po=pob)
    G.kamera(N, lambda t: dict(poz=(-0.55 - 0.05 * t, -13.6 + 0.35 * t, 1.55 + 0.25 * gl(t, 0.8, 2.6)), cel=(klucze(t, (0, 0.85), (1.4, 0.35)), -5.0, klucze(t, (0, 1.75), (1.6, 2.05))), ogn=40 + 2.0 * t, przysl=1.0,
                               ostrosc=klucze(t, (0, (1.8, -8.2, 1.6)), (1.45, (1.4, -7.4, 1.7)), (1.95, (1.4, -7.4, 1.7)), (2.5, (-0.3, -1.5, 1.8))), reka=0.55))


# ------------------------------------------------------------------ 9. deska, talerz, trzy puknięcia
LAT = (-1.80, -0.42)                                                     # latarnia na bruku (x, y)
TALERZ = (-0.52, -0.80)
BAB = (0.50, -0.98)


def deska_odsunieta(W, kat=78):
    W["deska"].rotation_quaternion = Quaternion((0, 1, 0), rad(kat))


def u9(N, D):
    d, ta, pk = T["deska"] - D, T["talerz"] - D, [q - D for q in T["puk"]]
    M = P.mat()
    W = brama_noc(N, M, ile=2600, srodek=(0.6, -1.4, 3), rozm=(6, 3.4, 8), rx=(-3, 2.5), ry=(-4.5, -0.3), krople=90, y0=-8, gora=8)
    lampa((LAT[0], LAT[1], 0.80 * 0.92 + 0.02), 0.92, 150, N, 6)
    R.swiatlo("AREA", (4.5, -5.5, 6), (0, -0.8, 1.6), 420, CHLOD, 2.0)
    R.swiatlo("AREA", (-4.2, -3.6, 4.2), (0.2, -0.8, 1.8), 260, CHLOD, 2.0)
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        W["deska"].rotation_quaternion = Quaternion((0, 1, 0), rad(78 * gl(t, d - 0.32, d + 0.34) + 2.5 * math.exp(-max(0, t - d - 0.34) / 0.2) * math.sin((t - d) * 22) * (t > d + 0.34)))
        F.nagraj(W["deska"], kl, loc=False)
    bb = C.zbuduj("babcia", "babcia", SK["babcia"], "babcia", 1.2)
    to = Z.tort(M, (0, 0, 0), 0.74)
    to.rotation_quaternion = Quaternion((0, 0, 1), rad(-90))
    s = SK["babcia"]

    # talerz od początku stoi na bruku po lewej stronie babci; lewa łapa (ta od kamery) odsuwa deskę, wsuwa talerz w dziurę i puka
    START = (-0.60, -1.60)
    tk, tp, tz, tw = ta - 0.47, ta - 0.39, ta + 0.16, ta + 0.32          # łapa na talerzu, początek pchania, koniec, łapa puszcza

    def pchanie(t):                                                      # rusza ciężko, hamuje miękko
        u = min(1.0, max(0.0, (t - tp) / (tz - tp)))
        return u * u * (3 - 2 * u) * 0.65 + 0.35 * u ** 1.6

    def talerz_poz(t):
        u = pchanie(t)
        drga = 0.006 * abs(math.sin(u * 31)) * (0 < u < 1)                   # podskakuje na fugach bruku
        return (START[0] + (TALERZ[0] - START[0]) * u, START[1] + (TALERZ[1] - START[1]) * u, 0.035 + drga)

    def gra(t):
        w = pchanie(t)
        p = klecz(dict(poz=(BAB[0] + 0.02, BAB[1] + klucze(t, (0, -0.35), (d + 0.36, -0.35), (tk, -0.62), (tp, -0.62), (tz, -0.52), (tw, -0.52), (pk[0] - 0.3, -0.26)), 0), kier=206))   # odstęp od desek; do pukania podsuwa się bliżej
        p["tulow"] = (klucze(t, (0, 10), (d - 0.3, 17), (d + 0.4, 15), (tk, 30), (tp, 31), (tz, 25), (tw, 24), (pk[0] - 0.3, 12), (pk[2] + 0.2, 12), (pk[2] + 0.6, 7)), 0, 0)
        p["glowa"] = klucze(t, (0, (-6, 14, 0)), (d, (-8, 18, 0)), (d + 0.36, (-6, 16, 0)), (tk, (2, 34, -4)), (tp, (0, 34, -4)), (tz, (4, 14, 2)), (tw, (6, 12, 3)), (pk[0] - 0.2, (2, 10, 0)), (pk[2] + 0.15, (2, 10, 0)), (pk[2] + 0.6, (0, 22, 13)))
        # lewy bark prowadzi łapę: cofa się za talerz i idzie do przodu z pchnięciem; głowa zostaje przy bramie
        sk9 = klucze(t, (0, -36), (d + 0.4, -36), (tk, 14), (tp, 14), (tz, -30), (tw, -30), (pk[2] + 0.2, -30), (pk[2] + 0.6, -14))
        p["tulow"], p["glowa"] = (p["tulow"][0], sk9, 0), (p["glowa"][0], p["glowa"][1] - sk9, p["glowa"][2])
        th = rad(78 * gl(t, d - 0.32, d + 0.34))
        nx, nz = P.DZ[0] - P.DZ[1] / 2 + 0.10, P.DZ[2] + 0.06
        rog = (nx + 0.62 * math.cos(th) - 0.30 * math.sin(th), 0.0, nz - 0.62 * math.sin(th) - 0.30 * math.cos(th))
        puk = (-0.30, -0.05, 1.30)
        cof = (-0.26, -0.50, 1.37)
        q = talerz_poz(t)
        za = (q[0] + 0.02, q[1] - 0.38, 0.27)                              # dłoń za tylnym brzegiem talerza
        if t < d + 0.36:
            kon = klucze(t, (0, (rog[0] + 0.05, -0.38, rog[2] + 0.05)), (d - 0.34, (rog[0], -0.02, rog[2])), (d + 0.36, (rog[0], -0.02, rog[2])))
        elif t < tk:                                                       # łukiem nad tortem za talerz
            u = gl(t, d + 0.36, tk)
            a0, a1, a2 = (rog[0], -0.02, rog[2]), (-0.72, -1.15, 1.25), za
            kon = tuple((1 - u) ** 2 * x + 2 * u * (1 - u) * y + u * u * z for x, y, z in zip(a0, a1, a2))
        elif t < tw:
            kon = za
        elif t < pk[0] - 0.28:
            u = gl(t, tw, pk[0] - 0.28)
            kon = tuple((1 - u) ** 2 * x + 2 * u * (1 - u) * y + u * u * z for x, y, z in zip(za, (-0.45, -1.15, 0.85), cof))
        else:
            z = max(0.0, max(1 - gl(abs(t - q), 0.0, 0.15 if t < q else 0.24) for q in pk))
            kon = tuple(a + (b - a) * z for a, b in zip(cof, puk))
            if t > pk[2]:
                kon = tuple(a + (b - a) * gl(t, pk[2] + 0.25, pk[2] + 0.6) for a, b in zip(kon, (0.05, -0.20, 1.30)))
        G.dlon_do(p, s, "L", kon)
        G.dlon_do(p, s, "P", (p["poz"][0] + 0.86, p["poz"][1] - 0.05, 0.50))   # druga łapa podparta z boku, poza kadrem: wystająca spod szala wygląda jak oderwana
        p["dlonL"] = (klucze(t, (0, 40), (d + 0.4, 40), (tk, -28), (tz, -20), (tw, -10), (pk[0] - 0.3, 5)), 0, 0)
        p["oczy"] = dict(zamk=klucze(t, (0, 0.30), (pk[2] + 0.2, 0.30), (pk[2] + 0.5, 0.12)), x=klucze(t, (0, 0.03), (pk[0], 0.0), (pk[2] + 0.3, 0.02), (pk[2] + 0.6, 0.06)), z=klucze(t, (0, -0.05), (ta + 0.4, -0.06), (pk[0], 0.0)), zrenica=0.14)
        p["brwi"] = (0.01, 0.01, -9)
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (22, 12)), (pk[2] + 0.1, (22, 12)), (pk[2] + 0.3, (-8, -4)))
        p["ogon"] = C.OGON_DOL
        return p

    def po(kl, t, K):
        to.location = talerz_poz(t)
        F.nagraj(to, kl)
        spodnica_klecz(K)
        F.nagraj(K["B"]["spodnica"], kl, loc=False, sk=True)
    G.graj(bb, gra, N, ziarno=4, mrug=(1.7, 3.35), po=po, zycie=0.6)
    G.kamera(N, lambda t: dict(poz=(-4.95 + 0.10 * t, -2.15 + 0.05 * t, 1.45 + klucze(t, (0, 0), (2.4, 0.0), (3.2, 0.22))), cel=(klucze(t, (0, -0.10), (3, 0.0)), klucze(t, (0, -0.90), (ta + 0.3, -0.90), (pk[0] - 0.05, -0.64), (pk[2] + 0.2, -0.64), (N / KL, -0.76)), klucze(t, (0, 1.25), (d, 1.18), (ta + 0.2, 1.05), (pk[0], 1.45), (N / KL, 1.62))),
                               ogn=33 + 1.8 * t, przysl=1.6, ostrosc=klucze(t, (0, (0.0, -0.9, 1.6)), (d, (-0.4, -0.1, 0.9)), (ta, (-0.3, -0.6, 0.4)), (pk[0] - 0.1, (0.05, -0.7, 1.7))), reka=0.35), ((pk[0], 0.012, 0.05), (pk[1], 0.012, 0.05), (pk[2], 0.014, 0.05)))


# ------------------------------------------------------------------ 10–11, 13, 15. zbliżenia dziury
def dziura(N, latarnia=110, chlod=300, deszcz=520, babcia=False, sila=1.0, swiat=0.22):
    M = P.mat()
    W = brama_noc(N, M, ile=deszcz, srodek=(-0.6, -0.50, 2), rozm=(4, 0.9, 5), rx=(-2.2, 1.4), ry=(-3.2, -0.15), krople=70, y0=-5.5, x=5, gora=6.4, mgla=0.018, swiat=swiat, gr=0.0024)
    deska_odsunieta(W)
    lampa((LAT[0], LAT[1], 0.80 * 0.92 + 0.02), 0.92, latarnia, N, 6, sila)
    R.swiatlo("AREA", (3.6, -4.6, 5), (-0.5, -0.2, 0.6), chlod, CHLOD, 1.6)
    if babcia:                                                            # skraj spódnicy i chusty babci w kadrze
        bb = C.zbuduj("babcia", "babcia", SK["babcia"], "babcia", 0.7)
        G.graj(bb, lambda t: klecz(dict(poz=(BAB[0] + 0.12, BAB[1] - 0.05, 0), kier=188, tulow=(6, 0, 0), glowa=(-6, 14, 8), ramieL=(30, 4, 0), ramieP=(30, 4, 0), lokiecL=60, lokiecP=60, ogon=C.OGON_DOL)), N, ziarno=4,
               po=lambda kl, t, K: spodnica_klecz(K))
    return M, W


def u10(N, D):
    od = [q - D for q in T["odpuk"]]
    M, W = dziura(N)
    to = Z.tort(M, (TALERZ[0], TALERZ[1], 0.035), 0.74)
    to.rotation_quaternion = Quaternion((0, 0, 1), rad(-90))
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        e = sum(math.exp(-(t - q) / 0.10) * math.cos((t - q) * 70) for q in od if t >= q)
        W["L"].rotation_quaternion = Quaternion((0, 0, 1), rad(-0.75 * e))
        F.nagraj(W["L"], kl, loc=False)
        W["deska"].rotation_quaternion = Quaternion((0, 1, 0), rad(78 + 5 * sum(math.exp(-(t - q) / 0.22) * math.sin((t - q) * 26) for q in od if t >= q)))
        F.nagraj(W["deska"], kl, loc=False)
        h = sum(math.exp(-(t - q) / 0.07) * abs(math.sin((t - q) * 40)) for q in od if t >= q)
        to.location = (TALERZ[0] + 0.004 * h, TALERZ[1], 0.035 + 0.022 * h)
        F.nagraj(to, kl)
    G.pyl(N, od, (-1.6, 0.4), (0.02, 0.20), (0.9, 2.6), 42, 0.016)
    R.kamera().data.clip_start = 0.6                                        # talerz podchodzi pod sam obiektyw
    # po ostatnim puknięciu z ciemności wysuwają się same pazury (ciąg dalszy w ujęciu 11)
    L = G.lapa_zza_bramy(1.0)
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        u = gl(t, od[2] + 0.75, N / KL)
        G.lapa_klatka(L, kl, (-0.60, 2.3 - 1.05 * u, 0.36), 2, 7, 3 * szum(t, 2, 1), [0.10 + 0.22 * math.sin(t * 7.5 - i * 0.9) * u for i in range(3)] + [0.1], 10, 9)
    paz = R.swiatlo("SPOT", (-0.95, -1.9, 0.55), (-0.60, 0.9, 0.36), 0, "BFD6F0", 0.05, 26, miekko=0.8)
    G.swiatlo_klatki(paz, N, lambda t: 55 * gl(t, od[2] + 0.9, od[2] + 1.6))
    G.kamera(N, lambda t: dict(poz=(-0.30 - 0.03 * t, -3.05 + 0.20 * t + 0.45 * gl(t, 2.2, 4.2), 0.78), cel=(P.DZ[0] + 0.03, 0.1, 0.66 - 0.06 * gl(t, 1, 4)), ogn=45 + 2.2 * t, przysl=1.3,
                               ostrosc=klucze(t, (0, (TALERZ[0], TALERZ[1], 0.2)), (0.5, (P.DZ[0], 0.15, 0.6)), (od[2] + 0.8, (P.DZ[0], 0.15, 0.6)), (od[2] + 1.6, (P.DZ[0], 0.75, 0.4))), reka=0.22), [(q, 0.045, 0.09) for q in od])


def lapa_ruch(t, e, c):
    """Nadgarstek łapy: wysuwa się, maca bruk, trafia na talerz, przyciąga go do siebie."""
    x = klucze(t, (e, -0.62), (e + 0.45, -0.66), (e + 0.80, -0.36), (e + 1.10, -0.40), (e + 1.45, -0.74), (e + 1.80, -0.50))
    y = klucze(t, (e - 0.05, 1.35), (e + 0.42, 0.22), (e + 0.62, 0.18), (e + 0.95, -0.16), (e + 1.45, -0.20), (e + 1.80, -0.40), (c, -0.40), (c + 0.30, -0.36), (c + 0.95, 0.02), (c + 1.10, 0.02), (c + 1.62, 0.40))
    z = klucze(t, (e, 0.36), (e + 0.45, 0.33), (e + 0.62, 0.22), (e + 0.80, 0.30), (e + 1.02, 0.22), (e + 1.25, 0.30), (e + 1.50, 0.24), (e + 1.68, 0.40), (e + 1.86, 0.33))
    pal = klucze(t, (e, 0.1), (e + 0.45, -0.25), (e + 0.62, 0.45), (e + 0.80, 0.0), (e + 1.02, 0.5), (e + 1.25, 0.0), (e + 1.50, 0.4), (e + 1.68, -0.2), (e + 1.86, 0.62), (c, 0.75))
    return x, y, z, pal


def talerz_ciagniety(t, c, lapa_y):
    return TALERZ[1] + max(0.0, lapa_y + 0.40)


def u11(N, D):
    e, c = T["lapa"] - D, T["ciagnie"] - D
    M, W = dziura(N, latarnia=80, chlod=260, sila=1.5, swiat=0.20)
    to = Z.tort(M, (TALERZ[0], TALERZ[1], 0.035), 0.74)
    L = G.lapa_zza_bramy(1.6)
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        x, y, z, pal = lapa_ruch(t, e, c)
        dr = 1.0 * szum(t, 3, 5)
        G.lapa_klatka(L, kl, (x, y, z), 4 * szum(t, 8, 1.2) + (x + 0.55) * 30, 7, 3 * szum(t, 2, 1), [pal + 0.10 * math.sin(t * 13 + i * 1.7) * (t < c - 0.6) for i in range(3)] + [pal * 0.6], 10 + dr, 9)
        to.location = (TALERZ[0], talerz_ciagniety(t, c, y) if t > c else TALERZ[1], 0.035)
        to.rotation_quaternion = Quaternion((0, 0, 1), rad(-90 + 9 * gl(t, c, c + 0.9)))
        F.nagraj(to, kl)
    # światło, które przygasa, gdy łapa wychodzi
    G.kamera(N, lambda t: dict(poz=(0.62 - 0.05 * t, -3.55 + 0.16 * t, 1.00 + 0.04 * t), cel=(-0.52, -0.20, 0.42), ogn=42 + 1.8 * t, przysl=1.2, ostrosc=klucze(t, (0, (-0.55, 0.15, 0.5)), (e + 1.6, (-0.55, -0.65, 0.4)), (c + 1.0, (-0.55, -0.25, 0.4))), reka=0.28))


def plan_beczki(N, ile):
    """Plan za beczką widziany od strony bramy: Crycket, beczki, domy we mgle."""
    M = P.mat()
    plac_noc(N, M, y0=-20, y1=-3.0, x=8, ile=ile, srodek=(1, -8.4, 3), rozm=(7, 7.5, 7), mgla=0.013, domy=((-3.4, -17, 14, 5.0, 5.4, 4, 2), (4.8, -18.5, -12, 5.4, 6.0, 4, 2)), rx=(-1, 3), ry=(-8, -4.5), krople=60, swiat=0.34)
    P.beczka(M, *BECZKA, 1.10), P.beczka(M, 2.35, -5.85, 1.0)
    R.swiatlo("AREA", (-2.4, -9.8, 4.6), (1.0, -7.2, 1.9), 760, CHLOD, 1.2)
    R.swiatlo("AREA", (4.2, -9.6, 4.2), (1.0, -7.2, 1.8), 520, UPIOR, 1.2)


def u12(N, D, daddy=False):
    e = T["blysk"] - D if not daddy else -9
    plan_beczki(N, 2300 if not daddy else 1700)
    R.swiatlo("AREA", (-1.1, -4.0, 1.7), (1.0, -7.0, 1.7), 95 if not daddy else 105, "FFC890", 0.8)
    if not daddy:
        P.blyskawica(0, N, e, 9.0, (-5, 4, 11), (1.1, -7, 1.5))
    cr = C.zbuduj("crycket", "crycket", SK["crycket"], "crycket", 1.35)
    s = SK["crycket"]
    m0 = T["l"] if False else 51.10 - D

    def gra(t):
        szok = gl(t, e, e + 0.07)
        p = dict(poz=(0.98, -7.22, 0), kier=182, biodra=(0, 0, -0.12 if not daddy else -0.01), ogon=C.OGON)
        p["tulow"] = (15 - 9 * szok, 0, 0)
        if not daddy:
            p["glowa"] = klucze(t, (0, (0, 6, 4)), (e, (2, 3, 3)), (e + 0.10, (7, 0, 0)), (e + 0.6, (4, 0, 0)))
            p["oczy"] = dict(zamk=klucze(t, (0, 0.20), (e - 0.05, 0.16), (e + 0.07, 0.0)), x=-0.03 * (1 - gl(t, 0.3, 0.9)), z=0.0, zrenica=klucze(t, (0, 0.165), (e, 0.165), (e + 0.07, 0.085), (e + 0.45, 0.085), (e + 1.3, 0.190)))
            p["brwi"] = klucze(t, (0, (-0.02, -0.02, 5)), (e, (-0.02, -0.02, 5)), (e + 0.09, (0.09, 0.09, -10)))
            p["usta"] = 0.42 * gl(t, e + 0.05, e + 0.18) * (1 - 0.6 * gl(t, e + 0.7, e + 1.4))
            u = klucze(t, (0, (4, 4)), (e, (2, 2)), (e + 0.09, (-12, -6)), (e + 1.0, (18, 14)))
        else:
            mow = max(imp(t, m0 - 0.02, 0.26), 0.8 * imp(t, m0 + 0.24, 0.30))
            p["glowa"] = klucze(t, (0, (0, 0, 2)), (m0 - 0.05, (1, 0, 3)), (m0 + 0.3, (4, 0, 7)), (N / KL, (3, 0, 8)))
            p["oczy"] = dict(zamk=0.05 + 0.10 * gl(t, m0 + 0.5, m0 + 1.2), x=0.0, z=0.0, zrenica=0.195)
            p["brwi"] = (0.075, 0.075, -19)
            p["usta"] = 0.12 + 1.05 * mow
            u = (24, 16)
        p["uchoL"] = p["uchoP"] = u
        dr = 0.010 * math.sin(t * 60) * szok
        sz = 0.07 if daddy else 0.0                                          # przy „Daddy?” łapki szerzej, żeby było widać pyszczek
        G.dlon_do(p, s, "L", (0.72 - sz, -6.50, 1.47 + dr)), G.dlon_do(p, s, "P", (1.36 + sz, -6.50, 1.47 - dr))
        p["dlonL"] = p["dlonP"] = (30, 0, 0)
        return p
    G.graj(cr, gra, N, ziarno=2, mrug=(0.55,) if not daddy else (), wiatr=0.4, zycie=0.8)
    if daddy:
        G.kamera(N, lambda t: dict(poz=(0.72, -2.3 - 0.20 * t, 2.05), cel=(0.90, -7.0, 2.02), ogn=44 + 3 * t, przysl=0.9, ostrosc=(0.98, -7.85 + 0.62, 1.9), reka=0.14))
    else:
        G.kamera(N, lambda t: dict(poz=(0.35 + 0.05 * t, -1.9 - 0.10 * t - 0.65 * gl(t, e, e + 0.35), 1.78), cel=(1.0, -7.0, 1.92), ogn=44 + 1.5 * t, przysl=1.0, ostrosc=(0.98, -7.2, 1.9), reka=0.30), ((e, 0.03, 0.12),))


# ------------------------------------------------------------------ 13. te same pręgi (dwa ujęcia w jednym: jego łapa, potem moja)
CIECIE13 = 1.62


def u13(N, D):
    n1 = int(round(CIECIE13 * KL))
    M, W = dziura(N, latarnia=80, chlod=520, sila=1.3, swiat=0.28)
    to = Z.tort(M, (TALERZ[0], TALERZ[1] + 0.12, 0.035), 0.74)
    to.rotation_quaternion = Quaternion((0, 0, 1), rad(-83))
    P.blyskawica(0, N, 0.0, 7.0, (-6, -9, 9), (-0.5, 0, 0.5), rytm=((0, 1.0), (0.14, 0.4), (0.22, 0.95), (0.42, 0.55), (0.9, 0.35), (1.7, 0.12), (2.2, 0.0)))
    L = G.lapa_zza_bramy(2.2)
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        G.lapa_klatka(L, kl, (-0.50 + 0.006 * szum(t, 3, 3), -0.30 + 0.02 * t, 0.33), 3, 7, 2, [0.72 + 0.03 * szum(t, i, 2) for i in range(3)] + [0.4], 10, 9)
    G.kamera(N, lambda t: dict(poz=(0.10 + 0.03 * t, -2.75 + 0.12 * t, 1.62), cel=(-0.50, -0.12, 0.44), ogn=47 + 2 * t, przysl=1.6, ostrosc=(-0.5, -0.25, 0.5), reka=0.24))


def u17(N, D):
    """Druga część ujęcia 13: Crycket unosi własną łapę i widzi te same pręgi."""
    plan_beczki(N, 2200)
    R.swiatlo("AREA", (-0.9, -3.8, 2.0), (1.1, -7.0, 1.7), 125, "FFC890", 0.8)
    P.blyskawica(0, N, -0.1, 3.0, (-5, 4, 11), (1.1, -7, 1.5), rytm=((0, 0.8), (0.25, 0.5), (0.8, 0.25), (1.5, 0.0)))
    cr = C.zbuduj("crycket", "crycket", SK["crycket"], "crycket", 1.5)

    def gra(t):
        u = gl(t, -0.20, 0.55)
        p = dict(poz=(0.98, -7.22, 0), kier=182, biodra=(0, 0, -0.10), ogon=C.OGON, tulow=(5, 0, 0), glowa=(-6 + 3 * u, -18, 4))
        G.dlon_do(p, SK["crycket"], "L", (0.72, -6.50, 1.47))
        p["dlonL"] = (30, 0, 0)
        p["siegP"] = tuple(a + (b - a) * u for a, b in zip((-0.62, -0.75, 0.60), (-0.96, -0.80, 1.52)))
        p["biegunP"] = (-0.5, -0.5, -1.0)
        p["dlonP"] = (4 * szum(t, 4, 1.5), 0, 16 * math.sin(t * 2.4 - 0.4) * u)
        p["oczy"] = dict(zamk=0.04, x=-0.065, z=-0.035 + 0.02 * u, zrenica=klucze(t, (0, 0.14), (1.2, 0.19)))
        p["brwi"] = (0.07, 0.07, -14)
        p["usta"] = 0.16
        p["uchoL"] = p["uchoP"] = (18, 12)
        return p
    G.graj(cr, gra, N, ziarno=2, mrug=(1.42,), zycie=0.7, wiatr=0.4)
    G.kamera(N, lambda t: dict(poz=(0.95 + 0.03 * t, -2.75 - 0.16 * t, 1.95), cel=(1.42, -7.0, 1.88), ogn=46 + 2 * t, przysl=1.0, ostrosc=(1.45, klucze(t, (0, -6.42), (0.95, -6.42), (1.4, -6.62)), 1.8), reka=0.20))


def u14(N, D):
    u12(N, D, True)


# ------------------------------------------------------------------ 15. łapa zastyga, w ciemności otwierają się oczy
def u15(N, D):
    g = T["gwizd"] - D
    M, W = dziura(N, latarnia=80, chlod=230, sila=0.8, deszcz=420, swiat=0.20)
    to = Z.tort(M, (TALERZ[0], TALERZ[1] + 0.22, 0.035), 0.74)
    to.rotation_quaternion = Quaternion((0, 0, 1), rad(-81))
    L = G.lapa_zza_bramy(1.8)
    ro, oc = G.oczy_w_ciemnosci((-0.47, 2.45, 0.88), 0.86)
    bl = R.swiatlo("SPOT", (-0.55, 0.55, 0.80), (-0.47, 2.45, 0.88), 0, "FFC890", 0.04, 60, miekko=0.9)
    G.swiatlo_klatki(bl, N, lambda t: 60 * gl(t, 0.75, 1.7))
    kol = bpy.data.collections.new("tylko_oczy")
    for o in ro.children_recursive:
        kol.objects.link(o)
    bl.light_linking.receiver_collection = kol
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        dr = 0.007 * math.sin(t * 52) * gl(t, 0.05, 0.4) * (1 - gl(t, 1.3, 2.0))
        y = klucze(t, (0, -0.20), (0.05, -0.20), (1.65, -0.20), (2.85, 0.75))
        G.lapa_klatka(L, kl, (-0.50 + dr, y, 0.31 - 0.03 * gl(t, 1.8, 2.4)), 3, 7, 2 + dr * 60, [klucze(t, (0, 0.72), (0.10, 0.10 + 0.08 * i), (1.4, 0.15), (2.2, 0.5)) for i in range(3)] + [0.2], 10, 9 + 9 * gl(t, 0, 0.15))
        G.oczy_klatka(oc, kl, klucze(t, (0, 1.0), (0.95, 1.0), (1.35, 0.34), (2.15, 0.30), (2.26, 1.0), (2.40, 0.36)), klucze(t, (1.3, -0.03), (1.75, 0.0)), klucze(t, (1.3, -0.04), (1.75, 0.02)), 0.17)
    G.kamera(N, lambda t: dict(poz=(-0.30 - 0.04 * t, -3.35 + 0.30 * t, 0.50), cel=(-0.50, 0.3, 0.60), ogn=46 + 3 * t, przysl=1.3, ostrosc=klucze(t, (0, (-0.5, -0.5, 0.4)), (0.9, (-0.5, -0.5, 0.4)), (1.5, (-0.7, 2.2, 0.8))), reka=0.14))


# ------------------------------------------------------------------ 16. „Go back to bed, Crycket.”
def u16(N, D):
    m = 55.95 - D
    zg = N / KL - 0.32
    M = P.mat()
    plac_noc(N, M, y0=-20, y1=0.2, x=8, ile=3600, srodek=(0, -2.5, 3), rozm=(6, 6, 6), mgla=0.015, domy=((-3.4, -17, 14, 5.0, 5.4, 4, 2), (4.8, -18.5, -12, 5.4, 6.0, 4, 2)), rx=(-2, 3), ry=(-7, -0.5), krople=60, swiat=0.26)
    P.beczka(M, *BECZKA, 1.10), P.beczka(M, 2.35, -5.85, 1.1)
    R.swiatlo("AREA", (-3.2, -4.2, 4.6), (0.4, -1.2, 1.9), 330, CHLOD, 1.4)
    R.swiatlo("AREA", (4.2, -4.4, 3.6), (0.4, -1.2, 1.9), 170, UPIOR, 1.4)
    R.swiatlo("AREA", (3.2, -10.5, 5.0), (1.1, -7.2, 1.7), 420, CHLOD, 1.6)
    bb = C.zbuduj("babcia", "babcia", SK["babcia"], "babcia", 1.4)
    # latarnia uniesiona pod twarz
    la, pl, sw = Z.latarnia(None, (0, 0, 0), 0.92, 80)
    Z.migotaj([pl], sw, 0, N, 80, 1.0, zg, 6)
    dol = R.swiatlo("AREA", (0.0, 1.0, 0.55), (0.45, -0.7, 2.0), 70, "FFB262", 0.7)
    G.swiatlo_klatki(dol, N, lambda t: 70 * (1 + 0.12 * szum(t, 37, 3.3)) * (1 - odc(t, zg, zg + 0.12)))
    s = SK["babcia"]
    LP = (-0.12, -0.32, 1.30)
    SYL = ((0.00, 0.20, 0.7), (0.20, 0.22, 0.9), (0.44, 0.14, 0.4), (0.58, 0.26, 0.7), (0.98, 0.24, 0.8), (1.26, 0.26, 0.6))

    def gra(t):
        mow = max(a * imp(t, m + o, d) for o, d, a in SYL)
        dmuch = gl(t, zg - 0.16, zg - 0.02) * (1 - gl(t, zg + 0.12, zg + 0.3))
        p = klecz(dict(poz=(BAB[0], BAB[1], 0), kier=180))
        p["tulow"] = (10 + 5 * dmuch, 0, 0)
        p["glowa"] = klucze(t, (0, (-9, 0, 0)), (0.25, (-9, 0, 0)), (0.62, (-3, 0, 2)), (m + 1.6, (-4, 0, 1)), (zg - 0.2, (-3, 0, 0)), (zg, (-12, 10, 0)))
        p["oczy"] = dict(zamk=klucze(t, (0, 0.55), (0.25, 0.55), (0.55, 0.20), (m + 1.7, 0.22), (zg - 0.05, 0.6)), x=klucze(t, (0, 0.0), (0.35, 0.0), (0.62, -0.085), (m + 1.75, -0.085), (m + 1.95, 0.0)), z=klucze(t, (0, -0.06), (0.5, 0.0)), zrenica=0.13)
        p["brwi"] = (-0.035, -0.035, 9)
        p["usta"] = 1.20 * mow + 0.25 * dmuch
        p["uchoL"], p["uchoP"] = klucze(t, (0, (10, 6)), (0.3, (34, 16))), klucze(t, (0, (10, 6)), (0.22, (44, 20)))
        G.dlon_do(p, s, "L", LP)
        p["ramieP"], p["lokiecP"] = (30, 6, 0), 50
        p["dlonL"] = (10, 0, 0)
        p["ogon"] = C.OGON_DOL
        return p

    def po(kl, t, K):
        bpy.context.view_layer.update()
        la.location = K["B"]["dlonL"].matrix_world @ Vector((0, -0.05, -0.26))
        la.rotation_quaternion = Quaternion((0, 1, 0), rad(4 * math.sin(t * 4.2))) @ Quaternion((1, 0, 0), rad(3 * math.sin(t * 3.3)))
        F.nagraj(la, kl)
        spodnica_klecz(K)
    G.graj(bb, gra, N, ziarno=4, po=po, zycie=0.5)
    cr = C.zbuduj("crycket", "crycket", SK["crycket"], "crycket", 0.7)     # nieostry, stoi obok beczki i cofa się o krok
    G.graj(cr, lambda t: dict(poz=(-1.05, -6.9 - 0.25 * gl(t, m + 0.2, m + 0.9), 0), kier=176, glowa=(4, 0, 0), brwi=(0.08, 0.08, -14), oczy=dict(zamk=0.0, zrenica=0.17), uchoL=klucze(t, (m, (-6, 0)), (m + 0.3, (30, 16))),
                              uchoP=klucze(t, (m, (-6, 0)), (m + 0.3, (30, 16))), ogon=C.OGON), N, ziarno=2)
    P.blyskawica(0, N, zg + 0.02 - 0.0, 0.0)
    G.kamera(N, lambda t: dict(poz=(-0.30 + 0.03 * t, 4.3 - 0.20 * t, 1.75), cel=(0.36, -1.3, 1.85), ogn=39 + 1.6 * t, przysl=1.1, ostrosc=(0.42, -0.42, 2.0), reka=0.16))


# ------------------------------------------------------------------ portret taty do ramy (jedna klatka)
def portret(plik):
    K = C.zbuduj("tata", "tata", SK["tata"], "tata", 1.2)
    p = dict(poz=(0, 0, 0), kier=-14, glowa=(2, 6, 4), ogon=C.OGON, ramieL=(10, 10, 0), ramieP=(10, 10, 0), oczy=dict(zamk=0.16, x=0.01, zrenica=0.14), brwi=(0.02, 0.02, -7), usta=0.12)
    C.poza(K, 1, p)
    C.poza(K, 2, p)
    m = F.m_gladki("tlo_p", "5A4A34", 0.9, szum_sk=1.4)
    F.obiekt("tlo", F.siatka("tlo", *F.klocek(14, 0.2, 14, 0.01, 1), m), None, (0, 3, 3))
    R.swiat("2A2420", 0.6)
    R.swiatlo("AREA", (-3.5, -5, 6), (0, 0, 3), 620, "FFDDB0", 2.0)
    R.swiatlo("AREA", (4, 2, 6), (0, 0, 3), 420, "FFC27A", 2.0)
    R.kamera_stala((0, -9.0, 3.4), (0, 0, 3.15), 52, 5.6, 8.0)
    R.ustaw(720, 944, 64, ruch=False)
    bpy.context.scene.frame_set(1)
    bpy.context.scene.render.filepath = plik
    bpy.ops.render.render(write_still=True)


def main():
    if A[0] == "portret":
        R.nowa_scena()
        os.makedirs(MEDIA, exist_ok=True)
        portret(os.path.join(MEDIA, "portret_taty.png"))
        return
    nr, kat = int(A[0]), A[1]                                              # 17 = druga część ujęcia 13 (ten sam katalog, dalsze klatki)
    _, od, do, nazwa = UJECIA[(13 if nr == 17 else nr) - 1]
    N = int(round(do * KL)) - int(round(od * KL))
    przes = int(round(CIECIE13 * KL)) if nr == 17 else 0
    N = N - przes if nr == 17 else (int(round(CIECIE13 * KL)) if nr == 13 else N)
    sz, wy = [int(q) for q in opcja("--rozm", "810x1440").split("x")]
    kl = [int(q) for q in opcja("--klatki", "").split(",") if q]
    t0 = time.time()
    R.nowa_scena()
    globals()["u%d" % nr](N, od)
    ruch = bpy.context.scene.render.use_motion_blur if nr == 3 else True
    R.ustaw(sz, wy, int(opcja("--probki", "48")), ruch=ruch)
    print("ujęcie %d „%s”: %d klatek, scena %.1f s, obiektów %d" % (nr, nazwa, N, time.time() - t0, len(bpy.data.objects)))
    kd = os.path.join(kat, "u%02d" % (13 if nr == 17 else nr))
    os.makedirs(kd, exist_ok=True)
    sc = bpy.context.scene
    lista = kl or list(range(1, N + 1))
    t0, ile = time.time(), 0
    for k in lista:
        plik = os.path.join(kd, "%04d.png" % (k + przes))
        if not kl and os.path.exists(plik) and os.path.getsize(plik) > 5000:
            continue
        sc.frame_set(k)
        sc.render.filepath = plik
        bpy.ops.render.render(write_still=True)
        ile += 1
    if ile:
        print("ujęcie %d: %d klatek w %.0f s (%.1f s na klatkę)" % (nr, ile, time.time() - t0, (time.time() - t0) / ile))


if __name__ == "__main__":
    main()
