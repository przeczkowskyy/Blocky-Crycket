# -*- coding: utf-8 -*-
"""Odcinek 2 „My Dad Knocks Three Times”: osiemnaście ujęć pod gotową ścieżkę dźwiękową (czasy2.py).

    python -B swiat/serial_film/blender.py odcinek2.py <ujecie> <katalog> [--klatki 1,40,80] [--rozm 810x1440] [--probki 48] [--gest 1.0]

Ujęcie 19 = druga część ujęcia 12 (źrenice Crycketa), klatki trafiają do katalogu ujęcia 12.
Kierunki jak w odcinku 1: plac po stronie −Y, za bramą +Y; kier=0 patrzy w −Y, kier=180 patrzy na bramę.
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
import rekwizyty2 as K2  # noqa: E402
import rezyser as R  # noqa: E402
from czasy2 import T, UJECIA  # noqa: E402
from film import gl, imp, klucze, odc, rad, szum, wej, wyj  # noqa: E402

KL = R.KL
SC, SB = 0.8, 0.95                               # skala Crycketa i babci
MEDIA = os.path.join(os.environ["LOCALAPPDATA"], "BlockyCrycket", "marketing", "film", "serial")
NOC, CHLOD, CIEPLO, UPIOR, TURKUS = "16233F", "9FBEFF", "FFB870", "78D8D4", "46E6D6"
CIECIE12 = 2.45                                  # w ujęciu 12: szpara, potem źrenice
LAT = (-1.80, -0.42)                             # latarnia na bruku (ujęcia 9–13)
Q = K2.Q
X, Y, O = (1, 0, 0), (0, 1, 0), (0, 0, 1)


# ------------------------------------------------------------------ wspólne plany
def brama2(N, M, y0=-9.0, x=7.0, gora=9.6, mgla=0.016, kolor="A9BBDD", swiat=0.30, niebo=NOC, lezy=False, dol_lan=3.6, y1=1.0, domy=()):
    """Ta sama brama co w odcinku 1, bez deszczu; dziurę zakrywa pęknięta deska (albo leży na bruku)."""
    P.mur(M, x0=-8.2, x1=8.2, gora=gora)
    W = P.wrota(M, dziura=True, lancuchy=True, dol_lan=dol_lan)
    K2.deska_peknieta(M, W)
    if lezy:
        K2.deska_lezy(W)
    P.plac(M, y0=y0, y1=y1, x0=-x, x1=x)
    for d in domy:
        P.dom(M, *d)
    if mgla:
        R.mgla((0, (y0 + y1) / 2 + 3, 5), (2 * x + 8, y1 - y0 + 26, 13), mgla, kolor, 0.4)
    R.swiat(niebo, swiat)
    return W


def swit(moc=2.6, chlod=260, mgla=True):
    """Świt po burzy: niskie, brzoskwiniowe słońce z lewej i chłodne niebo z prawej."""
    R.swiatlo("SUN", (-7, -8.5, 4.4), (0, 0, 1.2), moc * 2.1, "FFB57E", 0.05)
    R.swiatlo("AREA", (5.5, -6.0, 6.5), (0, -1.0, 1.6), chlod * 1.8, "A9C4FF", 3.5)


def ksiezyc(moc=620, tyl=260):
    """Noc bez deszczu: zimny księżyc z prawej z przodu, kontra z lewej z góry."""
    R.swiatlo("AREA", (4.8, -5.4, 6.4), (0, -0.8, 1.5), moc, CHLOD, 1.8)
    R.swiatlo("AREA", (-4.4, -3.4, 5.6), (0, -0.8, 1.6), tyl, "8FB2FF", 1.6)


def lampa(poz, sk=0.92, moc=60, N=1, ziarno=0, sila=1.0, zgas=None):
    k, pl, sw = Z.latarnia(None, poz, sk, moc)
    Z.migotaj([pl], sw, 0, N, moc, sila, zgas, ziarno)
    return k


def lampa_na_bruku(N, moc, sila=1.0):
    return lampa((LAT[0], LAT[1], 0.80 * 0.92 + 0.02), 0.92, moc, N, 6, sila)


def klecz(p, u=1.0, y=0.0):
    p["biodra"] = (0, y, -0.40 * u)
    p["stopaL"], p["stopaP"] = (0.30, 0.22 * u, 0.0), (-0.30, 0.22 * u, 0.0)
    return p


def spodnica_klecz(K, u=1.0):
    K["B"]["spodnica"].scale = (1 + 0.10 * u, 1 + 0.10 * u, 1 - 0.44 * u)


def dlon(K, s, q=(0, -0.03, -0.20)):
    """Punkt w środku łapy w świecie (po zapisaniu pozy)."""
    return K["B"]["dlon" + s].matrix_world @ Vector(q)


def trzymaj(ob, K, s, kl, kier, obrot=0.0, q=(0, -0.03, -0.20)):
    """Przedmiot z chwytem w zerze idzie za łapą; `kier` = dokąd patrzy jego oś Z w świecie, `obrot` = obrót wokół tej osi."""
    ob.location = dlon(K, s, q)
    ob.rotation_quaternion = Vector(O).rotation_difference(Vector(kier).normalized()) @ Q(O, obrot)
    F.nagraj(ob, kl)


def lok(K, v):
    """Kierunek z układu postaci (jej przód = −Y) do świata."""
    return K["B"]["root"].matrix_world.to_3x3().normalized() @ Vector(v)


BRON_G, BRON_GD = (-1.12, -0.46, 1.10), (-0.36, 0.06, 0.93)      # łapa i kij, gdy broń jest w górze: obok głowy, nie w niej
BRON_P, BRON_PD = (-0.70, -0.94, 0.86), (-0.16, -0.40, 0.90)     # garda: broń wystawiona przed siebie, widać ją z boku
BRON_D, BRON_DD = (-0.80, -0.34, -0.08), (-0.22, -0.80, -0.30)   # opuszczona, kamień w dół i w przód


def nies_latarnie(la, K, s, kl, t, kolysz=1.0):
    la.location = dlon(K, s, (0, -0.05, -0.26))
    la.rotation_quaternion = Q(Y, kolysz * 6 * math.sin(t * 4.4 + 1)) @ Q(X, kolysz * 5 * math.sin(t * 3.7))
    F.nagraj(la, kl)


def luk(u, a, b, c):
    """Punkt na łuku a → c przez okolice b (parabola)."""
    return tuple((1 - u) ** 2 * x + 2 * u * (1 - u) * y + u * u * z for x, y, z in zip(a, b, c))


def mowa(t, start, sylaby):
    """Otwarcie ust 0..1 w rytmie sylab [(początek, długość, siła), …] liczonych od `start`."""
    return max([a * imp(t, start + o, d) for o, d, a in sylaby] + [0.0])


CRYCKET = dict(stroj="crycket")


def crycket(gest=1.2):
    c = C.zbuduj("crycket", "crycket", SC, "crycket", gest)
    K2.usmiech(c)
    return c


def babcia(gest=1.2):
    b = C.zbuduj("babcia", "babcia", SB, "babcia", gest)
    K2.krem_na_rekawie(b)
    return b


# ------------------------------------------------------------------ 1–2. młotek
BAB = (0.54, -1.08)
GX, GZ = K2.GW[2]


def bicie(t, uderz):
    """0 = młotek na gwoździu, 1 = wzniesiony; po ostatnim uderzeniu zostaje w połowie i opada."""
    a, b = uderz[0], uderz[-1]
    if t <= a:
        return gl(a - t, 0.0, 0.16) * 0.9
    for h0, h1 in zip(uderz, uderz[1:]):
        if t <= h1:
            return math.sin(math.pi * ((t - h0) / (h1 - h0)) ** 1.35) ** 0.85
    return 0.42 * gl(t, b + 0.03, b + 0.30)


def babcia_bije(t, r, glowa, patrzy=0.0, opusc=0.0):
    """Babcia na kolanach pod bramą, młotek w lewej łapie (tej od kamery). Zwraca pozę i kierunek trzonka."""
    p = klecz(dict(poz=(BAB[0], BAB[1] - 0.10, 0), kier=203))
    p["tulow"] = (11 - 4 * r, -32 + 12 * r, 0)
    p["glowa"] = (glowa[0], glowa[1] - p["tulow"][1], glowa[2])
    d0 = Vector((-0.80, 0.30, 0.52)).normalized()
    sty = Vector((GX, K2.LICO - 0.140, GZ)) - d0 * 0.50                         # łapa w chwili uderzenia: obuch dokładnie na łebku
    gor = Vector((GX + 0.40, -0.70, 1.30))
    niz = Vector((-0.34, -0.98, 0.82))
    c = sty.lerp(gor, r).lerp(niz, opusc)
    G.dlon_do(p, SB, "L", c)
    d = d0.lerp(Vector((-0.55, -0.45, 0.72)), r).lerp(Vector((-0.62, 0.10, 0.78)), opusc).normalized()
    babcia_bije.c = c
    p["dlonL"] = (18 - 30 * r, 0, 0)
    G.dlon_do(p, SB, "P", (BAB[0] + 0.80, BAB[1] - 0.25, 0.52))
    p["ogon"] = C.OGON_DOL
    p["oczy"] = dict(zamk=0.24, x=0.03 + patrzy, z=-0.03, zrenica=0.12)
    p["brwi"] = (-0.045, -0.045, 12)
    p["uchoL"] = p["uchoP"] = (14, 8)
    return p, d


def mlotek_w_lapie(ml, K, kl, d):
    """Trzonek wzdłuż d, obuch bije w stronę +Y."""
    d = Vector(d).normalized()
    przod = Vector(Y) - d * d.dot(Vector(Y))
    przod.normalize()
    bok = przod.cross(d)
    lp = dlon(K, "L", (0, -0.02, -0.20))
    cel = babcia_bije.c
    mlotek_w_lapie.blad = max(getattr(mlotek_w_lapie, "blad", 0), (lp - cel).length)
    ml.location = lp.lerp(cel, 1.0 if (lp - cel).length < 0.12 else 0.0)          # drobny brak zasięgu łapy nie przesuwa obucha z łebka
    ml.rotation_quaternion = Matrix((bok, przod, d)).transposed().to_quaternion()
    F.nagraj(ml, kl)


def u1(N, D):
    ud = [q - D for q in T["mlot"]]
    M = P.mat()
    brama2(N, M, y0=-9.5, x=7, gora=9.6, mgla=0.020, kolor="E6D6CC", swiat=0.60, niebo="8FA3C8")
    swit(3.0, 260)
    K2.okruchy(M)
    R.swiatlo("AREA", (-2.6, -2.6, 1.5), (-0.2, 0.1, 0.9), 110, "FFD2A8", 0.7)
    for i in (0, 1):
        K2.gwozdz_wbity(i)
    gw = K2.gwozdz_wbity(2)
    for kl in range(0, N + 2):                                                  # każde uderzenie wbija gwóźdź głębiej
        t = (kl - 1) / KL
        gl_ = klucze(t, (ud[0], 0.155), (ud[0] + 0.03, 0.100), (ud[1], 0.100), (ud[1] + 0.03, 0.048), (ud[2], 0.048), (ud[2] + 0.03, 0.0))
        gw.location.y = K2.LICO - 0.004 - gl_
        F.nagraj(gw, kl)
    bb = babcia(1.2)
    ml = K2.mlotek()

    def gra(t):
        r = bicie(t, ud)
        op = gl(t, 1.35, 2.2)
        # po trzecim uderzeniu nasłuchuje, a potem zerka przez ramię na plac
        g = klucze(t, (0, (-6, 34, 0)), (1.1, (-6, 34, 0)), (1.7, (2, 26, -10)), (2.7, (2, 26, -10)), (3.4, (4, 74, 2)), (4.95, (3, 70, 2)))
        p, d = babcia_bije(t, r, g, 0.0, op)
        p["oczy"] = dict(zamk=klucze(t, (0, 0.30), (1.2, 0.30), (1.7, 0.12), (2.8, 0.14), (3.3, 0.30)), x=klucze(t, (0, 0.03), (1.5, 0.0), (3.0, 0.02), (3.4, 0.07)), z=-0.02, zrenica=klucze(t, (1.2, 0.11), (1.8, 0.15), (3.0, 0.15), (3.4, 0.10)))
        p["uchoL"], p["uchoP"] = klucze(t, (1.1, (14, 8)), (1.35, (-10, -6)), (2.8, (-8, -4)), (3.3, (20, 12))), klucze(t, (1.15, (14, 8)), (1.45, (-10, -6)), (2.8, (-8, -4)), (3.35, (20, 12)))
        gra.d = d
        return p

    def po(kl, t, K):
        bpy.context.view_layer.update()
        mlotek_w_lapie(ml, K, kl, gra.d)
        spodnica_klecz(K)
    G.graj(bb, gra, N, ziarno=4, mrug=(2.3, 4.2), po=po, zycie=0.5)
    G.pyl(N, ud, (GX - 0.05, GX + 0.05), (0.02, 0.13), (GZ - 0.05, GZ + 0.05), 26, 0.011, "D8B98C")
    G.pyl(N, ud, (-0.9, 0.3), (0.06, 0.16), (0.96, 1.9), 20, 0.013)
    R.kamera().data.clip_start = 0.25
    # od gwoździa do całej babci: odjazd zaczyna się po trzecim uderzeniu
    def kam(t):
        u = gl(t, 0.80, 3.3)
        p0, p1 = Vector((-1.42, -1.50, 1.26)), Vector((-4.30, -5.55, 1.55))
        c0, c1 = Vector((GX + 0.06, 0.0, GZ + 0.03)), Vector((-0.05, -0.55, 1.62))
        return dict(poz=p0.lerp(p1, u) + Vector((0.05 * t, 0.03 * t, 0)), cel=c0.lerp(c1, gl(t, 0.75, 2.9)), ogn=52 - 14 * u, przysl=2.0 - 0.4 * u,
                    ostrosc=klucze(t, (0.9, (GX, 0.05, GZ)), (2.2, (0.35, -1.0, 2.0))), reka=0.16 + 0.12 * u)
    G.kamera(N, kam, [(q, 0.022, 0.05) for q in ud])


def u2(N, D):
    e = T["mlot_koniec"] - D
    M = P.mat()
    brama2(N, M, y0=-12, x=7.5, gora=11.5, mgla=0.020, kolor="E6D6CC", swiat=0.60, niebo="8FA3C8")
    swit(3.0, 330)
    K2.okruchy(M)
    P.beczka(M, 2.55, -1.05, 1.05), P.skrzynia(M, 3.35, -1.9, 18, 0.9)
    for i in (0, 1, 2):
        K2.gwozdz_wbity(i)
    bb = babcia(0.9)
    ml = K2.mlotek()

    def gra(t):
        r = bicie(t, (e - 0.9, e)) if t > e - 0.9 else 0.30 * (1 - gl(t, e - 1.1, e - 0.9))
        p, d = babcia_bije(t, r, (-4, 34, 0))
        gra.d = d
        return p

    def po(kl, t, K):
        bpy.context.view_layer.update()
        mlotek_w_lapie(ml, K, kl, gra.d)
        spodnica_klecz(K)
    G.graj(bb, gra, N, ziarno=4, po=po, zycie=0.5)
    cr = crycket(0.9)
    ta = K2.talerz(False)
    G.graj(cr, lambda t: za_plecami(dict(poz=(CR4[0], CR4[1], 0), kier=208, glowa=(6 + 3 * math.sin(t * 1.7), 8, 0), ogon=C.OGON_DOL, uchoL=(8, 4), uchoP=(8, 4), brwi=(0.05, 0.05, -10), oczy=dict(zamk=0.05, zrenica=0.13))),
           N, ziarno=2, mrug=(1.3,), po=lambda kl, t, K: talerz_na_plecach(ta, K, kl))
    G.kamera(N, lambda t: dict(poz=(-5.75 + 0.16 * t, -9.7 + 0.30 * t, 1.15 + 0.05 * t), cel=(0.30, -2.05, 2.45 - 0.06 * t), ogn=34 + 0.9 * t, przysl=2.2, ostrosc=(0.3, -1.6, 1.6), reka=0.20), ((e, 0.02, 0.06),))


# ------------------------------------------------------------------ 3. „You had a bad dream, sweetie.”
def u3(N, D):
    m = 8.10 - D
    M = P.mat()
    brama2(N, M, y0=-4.5, x=6, gora=8.6, mgla=0.016, kolor="E6D6CC", swiat=0.62, niebo="8FA3C8")
    swit(2.6, 180)
    R.swiatlo("AREA", (-2.4, -3.9, 2.9), (0.45, -1.1, 2.0), 95, "FFD2A8", 1.0)
    R.swiatlo("AREA", (2.9, -3.6, 2.6), (0.5, -1.0, 1.9), 70, "A9C4FF", 1.0)
    for i in (0, 1, 2):
        K2.gwozdz_wbity(i)
    bb = babcia(1.4)
    K2.usmiech(bb, gwozdzie=True)                                          # gwoździe w kąciku, mówi drugą stroną ust
    ml = K2.mlotek()
    SYL = ((0.02, 0.20, 0.5), (0.24, 0.16, 0.6), (0.42, 0.14, 0.4), (0.58, 0.24, 0.7), (0.90, 0.26, 0.6), (1.28, 0.22, 0.7), (1.50, 0.22, 0.5))

    def gra(t):
        u = gl(t, 0.02, 0.52)                                                   # głowa prowadzi, tułów dogania
        w = gl(t, 0.10, 0.78)
        p = klecz(dict(poz=(BAB[0], BAB[1] - 0.12, 0), kier=128 * (1 - w) - 4))
        p["tulow"] = (10 + 5 * gl(t, 0.7, 1.4), 0, -3 * w)
        p["glowa"] = (-3 + 4 * gl(t, 0.5, 1.1), -34 * (1 - u) * u * 2 - 2, 10 * gl(t, 0.62, 1.25) + 2 * math.sin(t * 2.1))
        p["usta"] = 0.07 + 0.88 * mowa(t, m, SYL)
        p["usmiech"] = 0.30 + 0.70 * gl(t, 0.56, 1.10)
        slodko = gl(t, 0.62, 1.05)
        p["oczy"] = dict(zamk=0.16 + 0.10 * slodko, dol=0.10 + 0.62 * slodko, x=-0.02 * (1 - w), z=0.0, zrenica=0.13)
        p["brwi"] = klucze(t, (0, (-0.03, -0.03, 8)), (0.55, (-0.03, -0.03, 8)), (1.0, (0.055, 0.055, -9)))
        p["uchoL"], p["uchoP"] = (4, 2), (4, 2)
        p["siegL"] = (0.88 + 0.03 * math.sin(t * 2.2), -0.72, 0.34 + 0.03 * math.sin(t * 2.6))
        p["ramieP"], p["lokiecP"] = (30, 6, 0), 62
        p["ogon"] = C.OGON_DOL
        return p

    def po(kl, t, K):
        bpy.context.view_layer.update()
        ko = K["B"]["root"].matrix_world.to_3x3()
        d = ko @ Vector((0.40, -0.30 + 0.05 * math.sin(t * 2.4), 0.86))
        trzymaj(ml, K, "L", kl, d, 20)
        spodnica_klecz(K)
    G.graj(bb, gra, N, ziarno=4, mrug=(0.20, 2.25), po=po, zycie=0.5)
    G.kamera(N, lambda t: dict(poz=(0.02 + 0.05 * t, -5.25 + 0.30 * t, 1.60), cel=(0.50, -1.0, 1.86), ogn=31.5 + 1.6 * t, przysl=1.3, ostrosc=(0.48, -1.95, 2.05), reka=0.18))


# ------------------------------------------------------------------ 4. talerz za plecami
CR4 = (0.62, -3.55)


def za_plecami(p):
    """Obie łapy za plecami trzymają talerz za brzegi."""
    p["siegL"], p["siegP"] = (0.40, 0.66, 0.16), (-0.40, 0.66, 0.16)
    p["biegunL"], p["biegunP"] = (1.0, 0.25, 0.1), (-1.0, 0.25, 0.1)
    return p


def talerz_na_plecach(ta, K, kl):
    bpy.context.view_layer.update()
    a, b = dlon(K, "L", (0, 0, -0.20)), dlon(K, "P", (0, 0, -0.20))
    tu = K["B"]["tulow"].matrix_world.to_3x3().normalized()
    os_x = (a - b).normalized()
    tyl = tu @ Vector((0, 1, 0))
    tyl = (tyl - os_x * tyl.dot(os_x)).normalized()                             # spód talerza patrzy na zewnątrz
    z = -tyl
    y = z.cross(os_x)
    ta.location = (a + b) / 2 + tyl * 0.035 + tu @ Vector((0, 0, 0.05))
    ta.rotation_quaternion = Matrix((os_x, y, z)).transposed().to_quaternion()
    F.nagraj(ta, kl)


def u4(N, D):
    M = P.mat()
    brama2(N, M, y0=-9.0, x=6.5, gora=9.0, mgla=0.016, kolor="E6D6CC", swiat=0.60, niebo="8FA3C8", domy=((6.2, -6.0, -70, 5.0, 5.2, 4, 2),))
    swit(2.6, 240)
    R.swiatlo("AREA", (-3.6, -2.6, 2.6), (0.6, -3.5, 1.9), 120, "FFD2A8", 1.2)
    for i in (0, 1, 2):
        K2.gwozdz_wbity(i)
    bb = babcia(0.8)
    ml = K2.mlotek()

    def grab(t):
        p = klecz(dict(poz=(BAB[0], BAB[1], 0), kier=-6, tulow=(9, 0, 0), glowa=(-4, 0, 8), ramieP=(30, 6, 0), lokiecP=62, ogon=C.OGON_DOL, brwi=(0.05, 0.05, -8), oczy=dict(zamk=0.40, dol=0.40, zrenica=0.12)))
        p["siegL"] = (0.88, -0.70, 0.34)
        return p

    def pob(kl, t, K):
        bpy.context.view_layer.update()
        trzymaj(ml, K, "L", kl, lok(K, (0.40, -0.30, 0.86)), 20)
        spodnica_klecz(K)
    G.graj(bb, grab, N, ziarno=4, mrug=(2.1,), po=pob, zycie=0.5)
    cr = crycket(1.3)
    ta = K2.talerz(False)

    def gra(t):
        kiw = 7 * (imp(t, 0.12, 0.34) + imp(t, 0.44, 0.34) + 0.6 * imp(t, 0.76, 0.32))      # grzecznie kiwa głową
        p = dict(poz=(CR4[0], CR4[1], 0), kier=186, tulow=(2, 0, 0), glowa=(5 - 1.6 * kiw, 4, 0), ogon=[(a, b + 10 * math.sin(t * 5 - i)) for i, (a, b) in enumerate(C.OGON_DOL)])
        p["oczy"] = dict(zamk=0.06, x=klucze(t, (1.0, 0.0), (1.3, 0.05), (1.9, 0.05)), z=0.0, zrenica=0.12)
        p["brwi"] = (0.06, 0.06, -12)
        p["uchoL"] = p["uchoP"] = klucze(t, (0.8, (4, 2)), (1.2, (16, 10)))
        p["biodra"] = (0.02 * math.sin(t * 2.1), 0, -0.01)
        return za_plecami(p)
    G.graj(cr, gra, N, ziarno=2, mrug=(0.95,), po=lambda kl, t, K: talerz_na_plecach(ta, K, kl))

    def kam(t):                                                                  # łuk od twarzy do pleców: widz widzi to, czego nie widzi babcia
        a = klucze(t, (0.0, 56), (0.85, 60), (2.35, 141), (3.0, 145))
        r = klucze(t, (0.0, 3.9), (1.6, 4.0), (3.0, 4.15))
        c = Vector((CR4[0] + 0.02, CR4[1], 0))
        poz = c + Vector((-r * math.sin(rad(a)), r * math.cos(rad(a)), klucze(t, (0, 1.95), (3.0, 1.55))))
        return dict(poz=poz, cel=c + Vector((0, klucze(t, (0, 0), (2.4, -0.15)), klucze(t, (0, 1.95), (0.9, 1.90), (2.4, 1.55)))) + Vector((-0.42 * gl(t, 1.2, 2.5), 0.25 * gl(t, 1.2, 2.5), 0)), ogn=37, przysl=1.5,
                    ostrosc=klucze(t, (0, (CR4[0] - 0.25, CR4[1] + 0.55, 1.9)), (0.9, (CR4[0] - 0.3, CR4[1] + 0.4, 1.8)), (2.2, (CR4[0], CR4[1] - 0.62, 1.1))), reka=0.16)
    G.kamera(N, kam)


# ------------------------------------------------------------------ 5. DON'T LOOK FOR ME
def u5(N, D):
    e = T["drapanie"] - D
    M = P.mat()
    P.plac(M, y0=-3.2, y1=2.6, x0=-3.5, x1=3.5)
    R.swiat("8FA3C8", 0.42)
    cr = crycket(1.9)
    for o in list(cr["B"]["root"].children_recursive):                           # widok jego oczami: w kadrze zostają łapy, koszulka znika pod obiektywem
        o.hide_render = True
    for s in "LP":
        for q in (cr["B"]["przed" + s], cr["B"]["ramie" + s]):
            for o in q.children_recursive:
                o.hide_render = False
    ta = K2.talerz(True)
    c = Vector((0.0, -0.86, 1.18))                                               # środek talerza
    oko = c + Vector((0.0, 1.02, 1.74))
    R.swiatlo("SUN", (-6, -1.2, 2.3), (0, 0, 0), 2.6, "FFB57E", 0.03)              # niskie słońce z lewej kładzie cień w każdej rysie
    R.swiatlo("AREA", (2.4, -2.6, 3.4), c, 34, "A9C4FF", 1.6)
    R.swiatlo("AREA", (-3.0, -0.4, 3.4), c, 60, "DCE6FF", 1.4)
    n = (oko - c).normalized()

    def pochyl(t):                                                               # od krawędzi do pełnego widoku: łapa przechyla talerz do światła
        return klucze(t, (0.0, 64), (0.55, 60), (1.95, 2), (2.35, -3), (3.0, 1), (4.1, 0)) + 0.8 * szum(t, 3, 1.3)

    def ulozenie(t):
        os_x = Vector((1, 0, 0))
        z = (Q(X, pochyl(t)) @ n).normalized()
        os_x = Q(O, 2.5 * szum(t, 8, 0.6)) @ os_x
        y = z.cross(os_x).normalized()
        return c + Vector((0.006 * szum(t, 1, 2.1), 0, 0.012 * math.sin(t * 2.3))), Matrix((-y.cross(z), -y, z)).transposed()   # dół liter ku niemu

    def gra(t):
        p = dict(poz=(0, 0, 0), kier=0, tulow=(6, 0, 0), ogon=C.OGON)
        s, m = ulozenie(t)
        for zn, q in ((1, "L"), (-1, "P")):
            G.dlon_do(p, SC, q, s + m @ Vector((-zn * 0.395, 0.03, -0.035)))
            p["biegun" + q] = (zn * 1.0, 0.2, -0.8)
            p["dlon" + q] = (26 - 0.30 * pochyl(t), 14, 0)
        return p

    def po(kl, t, K):
        s, m = ulozenie(t)
        ta.location, ta.rotation_quaternion = s, m.to_quaternion()
        F.nagraj(ta, kl)
    G.graj(cr, gra, N, ziarno=2, po=po, zycie=0.4)
    R.kamera().data.clip_start = 0.4
    G.kamera(N, lambda t: dict(poz=tuple(oko + Vector((0.05 * szum(t, 2, 0.5), 0, 0)) - n * 0.09 * t), cel=tuple(c + Vector((0, 0.0, -0.02))), ogn=46 + 1.2 * t, przysl=2.8, ostrosc=tuple(c), reka=0.22))


# ------------------------------------------------------------------ 6. namiot z kołdry, kamień na kiju
def u6(N, D):
    e = T["bron_gotowa"] - D
    M = Z.mat()
    Z.izba(M, y0=-3.5, h=5.4)
    _, dz = K2.namiot((0, 0.35, 0))
    R.swiat("0E1730", 0.30)
    P.skrzynia(P.mat(), -0.98, -1.05, 14, 0.46)
    sx, sy, sz = -0.98, -1.05, 0.46
    _, h = Z.swieca((sx, sy, sz), 0.36, 0.085)
    pl = Z.plomien(None, (sx + 0.012, sy, sz + h - 0.02), 0.25, 2.0, 1)
    sw = R.swiatlo("POINT", (sx, sy, sz + h + 0.18), moc=95, kolor="FFB060", rozm=0.06)
    Z.migotaj([pl], sw, 0, N, 95, 0.8, None, 1)
    R.swiatlo("AREA", (-0.4, -3.9, 1.0), (0, -0.4, 1.5), 34, "FFC88A", 1.2)       # odbite światło świecy na twarzy
    R.swiatlo("AREA", (2.6, -3.6, 4.4), (0.2, -0.5, 1.4), 70, CHLOD, 1.5)
    ks = R.swiatlo("SPOT", (dz[0] * 2.6, 3.2, 4.9), dz, 900, CHLOD, 0.05, 40, miekko=0.5)   # księżyc zagląda przez brakującą łatkę
    R.mgla((0, 0, 2.7), (9, 8, 5.3), 0.012, "FFD8B0", 0.3)
    Z.klebek((1.02, -1.20, 0.26), 0.25)
    cr = crycket(1.3)
    br = K2.bron()
    ni, ni2 = K2.nitka(), K2.nitka()
    tn = 1.95                                                                    # koniec wiązania

    def kat(t):
        return 2 * math.pi * 1.55 * min(t, tn)

    def gra(t):
        g = gl(t, e - 0.42, e)                                                   # broń w górę równo z dźwiękiem zdobyczy
        w = 1 - gl(t, tn, tn + 0.25)
        p = dict(poz=(0.05, 0.10, 0), kier=4, biodra=(0, 0.10, -0.46), stopaL=(0.40, -0.46, 0), stopaP=(-0.40, -0.46, 0), tulow=(13 - 13 * g, 0, 0),
                 glowa=klucze(t, (0, (-17, -10, -3)), (tn, (-17, -10, -3)), (e - 0.1, (2, -14, 4)), (e + 0.25, (9, -10, 5)), (N / KL, (8, -8, 6))), ogon=[(0, 50), (0, 30), (10, 20), (20, 10), (20, 0)])
        k = kat(t)
        p["siegP"] = tuple(a + (b - a) * g for a, b in zip((-0.35, -0.72, 0.08 + 0.01 * math.sin(k)), BRON_G))
        p["biegunP"] = (-0.9, 0.2, -0.7)
        # lewa łapa owija włóczkę wokół kamienia, na końcu mocno szarpie supeł
        szarp = 0.18 * imp(t, tn - 0.12, 0.30)
        p["siegL"] = tuple(a * w + b * (1 - w) for a, b in zip((0.46 + 0.20 * math.cos(k) + szarp, -0.90 + 0.10 * math.sin(k + 0.8), 0.50 + 0.17 * math.sin(k)), (0.50, -0.55, 0.05)))
        p["dlonL"] = (20 * w, 0, 0)
        p["oczy"] = dict(zamk=klucze(t, (0, 0.30), (tn, 0.30), (e, 0.0)), x=klucze(t, (0, -0.01), (tn, 0.0), (e, -0.045)), z=klucze(t, (0, -0.07), (tn, -0.07), (e, 0.045)), zrenica=klucze(t, (0, 0.13), (e - 0.1, 0.13), (e + 0.2, 0.185)), dol=0.08 + 0.10 * gl(t, e, e + 0.4))
        p["brwi"] = klucze(t, (0, (-0.03, -0.03, 6)), (tn, (-0.03, -0.03, 6)), (e, (0.07, 0.07, -4)))
        p["usta"] = 0.45 * gl(t, e - 0.05, e + 0.15)
        p["usmiech"] = gl(t, e - 0.02, e + 0.22)
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (8, 4)), (e - 0.1, (8, 4)), (e + 0.1, (-10, -4)))
        return p

    def po(kl, t, K):
        bpy.context.view_layer.update()
        g = gl(t, e - 0.42, e)
        d = lok(K, Vector((0.80, -0.14, 0.52)).lerp(Vector((-0.34 + 0.03 * math.sin(t * 6) * g, -0.10, 0.93)), g))
        trzymaj(br, K, "P", kl, d, 10 + 14 * g)
        bpy.context.view_layer.update()
        ln = dlon(K, "L", (0, -0.02, -0.22))
        wi = br.matrix_world @ Vector((0.02 + 0.20 * math.cos(kat(t)), -0.10 + 0.14 * math.sin(kat(t)), 0.72))
        w = t < tn + 0.05
        K2.nitka_klatka(ni, kl, wi if w else Vector((0, 0, -9)), ln if w else Vector((0, 0, -8.99)))
        kb = Vector((1.02, -1.20, 0.50))
        K2.nitka_klatka(ni2, kl, ln if w else Vector((0, 0, -9)), kb if w else Vector((0, 0, -8.99)))
    G.graj(cr, gra, N, ziarno=2, mrug=(1.0, 3.3), po=po, zycie=0.6)
    F.schodkowo(ni), F.schodkowo(ni2)
    G.kamera(N, lambda t: dict(poz=(0.10 + 0.05 * t, -5.05 + 0.10 * t + 0.25 * gl(t, e - 0.4, e + 0.5), 1.30), cel=(-0.18, -0.2, 1.66 + 0.06 * gl(t, e - 0.4, e + 0.2)), ogn=37 + 0.7 * t, przysl=1.3,
                               ostrosc=klucze(t, (0, (0.1, -0.95, 1.3)), (tn, (0.1, -0.95, 1.3)), (e, (0, -0.75, 1.9))), reka=0.15))


# ------------------------------------------------------------------ 7. obok śpiącej babci
def u7(N, D):
    kr, sk, st, zn_ = [q - D for q in T["krok"]], T["skrzyp"] - D, T["druty_stop"] - D, T["druty_znow"] - D
    M = Z.mat()
    Z.izba(M, x=4.8, y0=-8.8, h=5.4)
    pl, sw = Z.kominek(M, 2.75)
    Z.migotaj(pl, sw, 0, N, 330, 1.0)
    Z.fotel(M, (0.80, 0.85, 0), -14)
    Z.klebek((-0.15, -0.75, 0.28))
    Z.portret(M, (-0.75, 3.30, 4.02), (0, 0, 0), 1.0, os.path.join(MEDIA, "portret_taty.png"))
    K2.chusta_suszy((2.45, 2.40, 2.98), 4, 1.5, 1.3)                               # mokry szal przy ogniu: ona też była w nocy na dworze
    R.swiat("101728", 0.32)
    R.swiatlo("AREA", (-4.2, -4.4, 4.0), (-0.9, -2.9, 1.8), 190, CHLOD, 1.6)
    R.swiatlo("AREA", (3.4, -3.4, 2.4), (0.7, 0.6, 2.2), 190, "FFB878", 1.2)
    R.swiatlo("AREA", (-0.6, -6.2, 1.3), (-1.75, -2.9, 1.8), 70, "FFC088", 0.9)
    R.swiatlo("AREA", (1.6, 3.0, 3.6), (0.5, 0.8, 2.7), 60, "FF9A50", 0.8)
    R.mgla((0, -2.5, 2.7), (9.4, 12, 5.3), 0.009, "FFD8B0", 0.3)
    bb = babcia(1.0)
    B = bb["B"]
    for o in [B["spodnica"]] + list(B["spodnica"].children_recursive):
        o.hide_render = True
    for o in bpy.data.objects:                                                     # szal schnie, więc nie ma go na ramionach
        if o.name.startswith(("babcia_chusta", "babcia_fredzel")):
            o.hide_render = True
    suk = F._mat["suknia"]
    F.obiekt("kolana", F.siatka("kolana", *F.superel((0.80, 0.62, 0.27), 3.0, 18), suk), B["biodra"], (0, -0.42, 0.06))
    F.obiekt("poly", F.siatka("poly", *F.superel((0.78, 0.15, 0.56), 3.2, 18, lambda v: np.stack([v[:, 0], v[:, 1] + 0.03 * np.sin(v[:, 0] * 17), v[:, 2]], 1)), suk), B["biodra"], (0, -0.98, -0.34), (4, 0, 0))
    for zn in (1, -1):
        F.obiekt("kapec", F.siatka("kapec", *F.superel((0.21, 0.30, 0.13), 2.6, 12), F.m_tekstura("kapcie", "boucle", 1.4, (0.62, 0.16, 0.20), 1.8, (0.8, 1), 1.0, 0.04, roznica=0.0, nasyc=0.1)), B["biodra"], (zn * 0.30, -1.14, -0.98))
    dr = Z.robotka(B["tulow"], (0, -0.98, 0.34))

    def tempo(t):
        return 1 - gl(t, st - 0.05, st + 0.03) + gl(t, zn_ - 0.02, zn_ + 0.10)

    fz = [0.0]                                                                     # faza drutów stoi, gdy druty milkną
    for kl in range(1, N + 40):
        fz.append(fz[-1] + tempo((kl - 1) / KL) / KL)

    def faza(t):
        return fz[max(0, min(len(fz) - 1, int(round(t * KL)) + 1))] if t > 0 else t

    def grab(t):
        w, q = tempo(t), faza(t) * 2 * math.pi * 3.1
        a, b = math.sin(q), math.sin(q + 2.0)
        chr_ = math.sin(t * 1.9)                                                    # śpi: broda na piersi, głowa podnosi się z oddechem
        czuj = gl(t, sk + 0.15, sk + 0.40) * (1 - gl(t, zn_ - 0.25, zn_ + 0.15))      # ucho samo obraca się w stronę skrzypnięcia
        return dict(poz=(0.80, 0.90, 0.345), kier=-14, stopaL=(0.3, -0.5, 0.4), stopaP=(-0.3, -0.5, 0.4), ogon=[(0, 60), (0, 30), (0, 20), (10, 10), (10, 10)], tulow=(8 + 1.0 * chr_, 0, 0.6 * a),
                    glowa=(-17 + 1.6 * chr_, -6, 9), siegL=(0.27 + 0.015 * a, -0.84, 0.44 + 0.035 * a), siegP=(-0.27 + 0.015 * b, -0.84, 0.44 + 0.035 * b), dlonL=(18, 0, -20), dlonP=(18, 0, -20),
                    oczy=dict(zamk=1.0, z=-0.06, zrenica=0.12), brwi=(0.03, 0.03, -8), usta=0.10 + 0.08 * chr_, uchoL=(6, 6), uchoP=(6 - 26 * czuj, 6 - 10 * czuj))

    def pob(kl, t, K):
        q = faza(t) * 2 * math.pi * 3.1
        for i, d in enumerate(dr):
            zn = 1 if i == 0 else -1
            d.rotation_quaternion = Q(Y, zn * 9 * math.sin(q + i * 2.0)) @ Q(X, 11 * math.sin(q + 1 + i * 2.2))
            F.nagraj(d, kl, loc=False)
    G.graj(bb, grab, N, ziarno=4, po=pob, zycie=0.25)
    cr = crycket(1.2)
    la = lampa((0, 0, 0), 0.80, 95, N, 6)
    br = K2.bron()
    t1 = sk - 0.02

    def gra(t):
        # trzy ostrożne kroki w rytm dźwięku, przy skrzypnięciu zastyga z uniesioną stopą
        kor, tem = 0.30, 1 / 1.2
        p = G.marsz((-1.78, -1.15), 4, kor, tem, SC, t, -2.0, t1, faza=0.52, sila=0.55)
        zast = gl(t, sk, sk + 0.10)
        ulga = gl(t, zn_ + 0.05, zn_ + 0.40)
        p = C.dodaj(p, dict(tulow=(9 - 5 * zast, 0, 0), biodra=(0, 0, -0.10 + 0.04 * zast)))
        p["stopaP"] = tuple(a + (b - a) * zast for a, b in zip(p["stopaP"], (-0.27, -0.16, 0.20 - 0.20 * ulga)))
        p["stopaL"] = tuple(a + (b - a) * zast for a, b in zip(p["stopaL"], (0.27, 0.04, 0.0)))
        p["palceP"] = p["palceP"] * (1 - zast) + 12 * zast * (1 - ulga)
        dr_ = 0.012 * math.sin(t * 58) * zast * (1 - ulga)
        p["siegL"] = (0.66, -0.80 + 0.02 * math.sin(t * 5), 0.52 + dr_)                # latarnia przed sobą
        p["siegP"] = (-0.80, -0.55, 0.20 - dr_)
        g = klucze(t, (0, (-2, 3, 0)), (sk, (-2, 3, 0)), (sk + 0.12, (3, 2, 0)), (sk + 0.55, (3, 16, 2)), (zn_ + 0.05, (3, 16, 2)), (zn_ + 0.40, (-7, 4, 3)), (N / KL, (-8, 3, 3)))
        p["glowa"] = g
        p["oczy"] = dict(zamk=klucze(t, (0, 0.18), (sk, 0.18), (sk + 0.08, 0.0), (zn_ + 0.05, 0.0), (zn_ + 0.40, 0.72), (N / KL, 0.60)),
                         x=klucze(t, (0, 0.0), (0.7, 0.03), (1.2, -0.01), (sk + 0.10, 0.0), (sk + 0.42, 0.085), (zn_ + 0.1, 0.085), (zn_ + 0.35, 0.0)), z=klucze(t, (0, -0.02), (sk, 0.0)),
                         zrenica=klucze(t, (0, 0.15), (sk, 0.15), (sk + 0.10, 0.075), (zn_ + 0.1, 0.085), (zn_ + 0.5, 0.15)))
        p["brwi"] = klucze(t, (0, (0.0, 0.0, 3)), (sk, (0.0, 0.0, 3)), (sk + 0.10, (0.10, 0.10, -12)), (zn_ + 0.1, (0.10, 0.10, -12)), (zn_ + 0.45, (0.03, 0.03, -14)))
        p["usta"] = 0.20 * imp(t, zn_ + 0.12, 0.7)
        u = klucze(t, (0, (4, 2)), (sk, (4, 2)), (sk + 0.10, (-14, -6)), (sk + 0.5, (26, 16)), (zn_ + 0.4, (12, 8)))
        p["uchoL"] = p["uchoP"] = u
        p["ogon"] = [(a + b[0], b[1] * 0.5) for (a, _), b in zip([(10, 0), (16, 0), (18, 0), (16, 0), (10, 0)], p["ogon"])]
        return p

    def po(kl, t, K):
        bpy.context.view_layer.update()
        nies_latarnie(la, K, "L", kl, t, 0.7)
        trzymaj(br, K, "P", kl, lok(K, (-0.42, -0.62, 0.52)), 14)
    G.graj(cr, gra, N, ziarno=2, mrug=(0.5,), po=po, zycie=0.35)
    G.kamera(N, lambda t: dict(poz=(-1.62 + 0.03 * t, -8.15 + 0.10 * t, 1.75), cel=(-0.96, -1.6, 1.76), ogn=30.5 + 0.8 * t, przysl=1.1,
                               ostrosc=klucze(t, (0, (-1.7, -2.4, 1.9)), (sk + 0.45, (-1.7, -3.2, 1.9)), (sk + 0.75, (0.70, -0.05, 1.9)), (zn_ + 0.12, (0.70, -0.05, 1.9)), (zn_ + 0.42, (-1.7, -3.2, 1.9))), reka=0.17), ((sk, 0.010, 0.10),))


# ------------------------------------------------------------------ 8. plac we mgle
def u8(N, D):
    M = P.mat()
    W = brama2(N, M, y0=-15, x=8.2, gora=9.6, mgla=0.017, swiat=0.17, domy=((-7.8, -5.6, 74, 5.0, 5.2, 4.0, 2), (8.0, -7.0, -78, 5.0, 5.6, 4.0, 2)))
    for i in (0, 1, 2):
        K2.gwozdz_wbity(i)
    # księżyc nad murem i jego blask
    m = F.m_swiatlo("ksiezyc", "DCE9FF", 5.5)
    F.obiekt("ksiezyc", F.siatka("ksiezyc", *F.superel((1.25, 0.2, 1.25), 2, 26), m), None, (2.6, 24, 26.5), None, 1.25)
    R.swiatlo("AREA", (2.6, 9.0, 14.5), (0, -4, 1.0), 5200, "AECBFF", 3.0)
    R.swiatlo("AREA", (6.4, -6.5, 8.5), (-0.5, -0.5, 3.0), 900, CHLOD, 1.6)
    przed = set(bpy.data.objects)
    P.drzewo(-3.4, 8.5, 12, ziarno=2), P.drzewo(4.6, 9.5, 13, ziarno=5)
    czern = F.m_gladki("sylwetka", "010204", 1.0)
    for o in set(bpy.data.objects) - przed:                                                         # gałęzie jako czarne sylwetki na tle księżyca
        if o.type == "MESH":
            o.data.materials.clear()
            o.data.materials.append(czern)
    F.obiekt("za_brama", F.siatka("za_brama", *F.superel((2.7, 0.05, 2.9), 8, 6), czern), None, (0, 0.62, 2.4))   # za bramą jest ciemność, nie niebo

    cr = crycket(0.8)
    la = lampa((0, 0, 0), 0.80, 130, N, 6)
    br = K2.bron()

    def gra(t):
        p = G.marsz((0.10, -5.0), 180, 0.34, 1 / 1.05, SC, t, -1.0, 2.05, faza=0.1, sila=0.8)
        st = gl(t, 1.95, 2.5)
        p = C.dodaj(p, dict(tulow=(4 * (1 - st), 0, 0), glowa=(3 + 17 * st, 0, 0)))                    # staje i zadziera głowę
        p["siegL"], p["siegP"] = (0.86, -0.62, 0.42 + 0.02 * math.sin(t * 6)), (-0.88, -0.30, 0.10)
        p["uchoL"] = p["uchoP"] = klucze(t, (1.9, (0, 0)), (2.4, (20, 10)))
        return p

    def po(kl, t, K):
        bpy.context.view_layer.update()
        nies_latarnie(la, K, "L", kl, t)
        trzymaj(br, K, "P", kl, lok(K, (-0.52, -0.10, 0.85)), 14)
    G.graj(cr, gra, N, ziarno=2, po=po, wiatr=0.5)
    ob = R.swiatlo("AREA", (1.6, -1.2, 4.6), (0.1, -4.6, 1.6), 420, "AECBFF", 0.8)                    # chłodna obwódka tylko na nim, bez smugi we mgle
    kol = bpy.data.collections.new("tylko_on")
    for q in cr["B"]["root"].children_recursive:
        if q.type != "EMPTY":
            kol.objects.link(q)
    ob.light_linking.receiver_collection = kol
    G.kamera(N, lambda t: dict(poz=(-0.55 + 0.06 * t, -16.4 + 0.55 * t, 0.95 + 0.06 * t), cel=(0.10, 0, 4.75 - 0.05 * t), ogn=31 + 0.7 * t, przysl=2.0, ostrosc=(0, -4.0, 1.5), reka=0.22))


# ------------------------------------------------------------------ 9. trzy puknięcia
CR9 = (0.12, -0.98)


def bron_oparta():
    """Broń stoi oparta o wrota po prawej: do pukania potrzebne są wolne łapy."""
    br = K2.bron()
    br.location = (1.22, -0.17, 0.31)
    br.rotation_quaternion = Q(X, -17) @ Q(O, 180)
    return br


def u9(N, D):
    pk = [q - D for q in T["puk"]]
    M = P.mat()
    brama2(N, M, y0=-8, x=6, gora=8.6, mgla=0.016, swiat=0.30)
    for i in (0, 1, 2):
        K2.gwozdz_wbity(i)
    ksiezyc(520, 300)
    lampa_na_bruku(N, 170)
    bron_oparta()
    cr = crycket(1.35)
    puk, cof = Vector((-0.34, 0.00, 0.79)), Vector((-0.31, -0.40, 0.97))

    def gra(t):
        z = max(1 - gl(abs(t - q), 0.0, 0.15 if t < q else 0.24) for q in pk)
        kon = cof.lerp(puk, z)
        ko = gl(t, pk[2] + 0.18, pk[2] + 0.5)
        kon = kon.lerp(Vector((-0.30, -0.46, 1.06)), ko)
        p = dict(poz=(CR9[0], CR9[1], 0), kier=202, biodra=(0, 0, -0.20), tulow=(9 + 2.0 * z, -30, 0), ogon=C.OGON)
        p["glowa"] = klucze(t, (0, (-12, 38, 0)), (pk[2] + 0.12, (-12, 38, 0)), (pk[2] + 0.45, (-4, 52, 8)))
        p["glowa"] = (p["glowa"][0] - 1.5 * z, p["glowa"][1], p["glowa"][2])
        G.dlon_do(p, SC, "L", kon)
        p["dlonL"] = (10, 0, 0)
        p["ramieP"], p["lokiecP"] = (16, 10, 0), 34
        p["oczy"] = dict(zamk=0.12, x=klucze(t, (0, 0.03), (pk[2] + 0.2, 0.03), (pk[2] + 0.5, 0.05)), z=klucze(t, (0, -0.06), (pk[2] + 0.2, -0.05), (pk[2] + 0.5, 0.0)), zrenica=klucze(t, (0, 0.15), (pk[2] + 0.3, 0.19)))
        p["brwi"] = (0.05, 0.05, -11)
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (10, 6)), (pk[2] + 0.12, (10, 6)), (pk[2] + 0.35, (-12, -5)))
        return p
    G.graj(cr, gra, N, ziarno=2, mrug=(0.18,), zycie=0.5, wiatr=0.2)
    G.pyl(N, pk, (-0.5, -0.1), (0.05, 0.14), (0.70, 0.95), 14, 0.010)
    G.kamera(N, lambda t: dict(poz=(-3.75 + 0.07 * t, -1.62 + 0.03 * t, 1.18), cel=(-0.05, -0.62, 1.24 + 0.03 * t), ogn=40 + 1.6 * t, przysl=1.4, ostrosc=klucze(t, (0, (-0.3, -0.15, 0.85)), (pk[2] + 0.05, (-0.3, -0.15, 0.85)), (pk[2] + 0.4, (-0.35, -0.9, 1.6))), reka=0.26),
             [(q, 0.012, 0.05) for q in pk])


# ------------------------------------------------------------------ 10–11. ucho przy desce, cztery odpowiedzi
CR10 = (-0.02, -0.98)


def plan_ucha(N, sila=1.0):
    M = P.mat()
    W = brama2(N, M, y0=-7.5, x=6.5, gora=8.6, mgla=0.018, swiat=0.30, domy=((6.4, -5.2, -62, 5.0, 5.2, 4.0, 2),))
    for i in (0, 1, 2):
        K2.gwozdz_wbity(i)
    R.swiatlo("AREA", (2.2, -5.4, 5.6), (0, -0.9, 1.6), 520, CHLOD, 1.6)                 # księżyc od tyłu rysuje futro
    R.swiatlo("AREA", (-4.6, -3.2, 3.6), (0, -0.9, 1.6), 95, CHLOD, 1.4)
    k, pl, sw = Z.latarnia(None, (-1.62, -0.78, 0.78), 0.92, 120)                          # latarnia tuż pod kadrem: ciepło od dołu
    Z.migotaj([pl], sw, 0, N, 120 * sila, 1.0, None, 6)
    return M, W


def drgaj_brama(W, N, chw, sila=1.0):
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        e = sila * sum(math.exp(-(t - q) / 0.10) * math.cos((t - q) * 70) for q in chw if t >= q)
        W["L"].rotation_quaternion = Q(O, -0.55 * e)
        F.nagraj(W["L"], kl, loc=False)
        W["deska2"].location = (K2.DESKA[0], K2.DESKA[1] - 0.012 * abs(e), K2.DESKA[2] + 0.004 * e)
        F.nagraj(W["deska2"], kl, rot=False)


def przy_drzwiach(p, u=1.0):
    """Prawe ucho przy wrotach, prawa łapa płasko na deskach, lewa na kolanie."""
    p.update(poz=(CR10[0], CR10[1] - 0.42 * (1 - u), 0), kier=-81, ogon=C.OGON)
    klecz(p, 1.0)
    p["tulow"] = (5, 0, -13 * u)
    return p


def u10(N, D):
    od = [q - D for q in T["odpuk"]]
    tata = T["odpuk"][2] - D + 0.55                                                          # wraca pozytywka: to naprawdę on
    M, W = plan_ucha(N)
    drgaj_brama(W, N, od)
    G.pyl(N, od, (-1.5, 0.6), (0.02, 0.20), (1.0, 3.2), 34, 0.013)
    cr = crycket(1.6)

    def gra(t):
        drg = sum(math.exp(-(t - q) / 0.12) * math.sin((t - q) * 46) for q in od if t >= q)
        nadz = gl(t, od[0], od[0] + 0.5) * 0.35 + gl(t, od[1], od[1] + 0.4) * 0.30 + gl(t, od[2], od[2] + 0.4) * 0.35
        ra = gl(t, tata, tata + 0.55)
        p = przy_drzwiach(dict(), 1 - 0.05 * drg)
        p["glowa"] = klucze(t, (0, (-2, 6, -5)), (od[0] - 0.05, (-3, 7, -6)), (od[0] + 0.10, (4, 5, -3)), (od[1], (1, 6, -5)), (od[1] + 0.1, (5, 5, -4)), (od[2], (2, 6, -5)), (od[2] + 0.1, (6, 5, -4)), (tata, (3, 5, -5)), (tata + 0.6, (8, 10, 3)), (N / KL, (7, 11, 4)))
        G.dlon_do(p, SC, "P", (-0.62, 0.03, 1.18 + 0.01 * drg))
        p["dlonP"] = (-30, 0, 0)
        G.dlon_do(p, SC, "L", (-0.42, -1.42, 0.62 + 0.10 * ra))
        p["oczy"] = dict(zamk=klucze(t, (0, 0.34), (od[0] - 0.05, 0.40), (od[0] + 0.08, 0.0), (tata, 0.0), (tata + 0.5, 0.10), (N / KL, 0.12)), x=klucze(t, (0, -0.03), (od[0] - 0.1, -0.03), (od[0] + 0.2, -0.075), (tata, -0.075), (tata + 0.45, 0.0)), z=klucze(t, (0, -0.02), (od[2] + 0.2, 0.0), (tata + 0.5, 0.03)),
                         zrenica=0.13 + 0.055 * nadz + 0.010 * ra, dol=0.08 + 0.30 * ra)
        p["brwi"] = (0.02 + 0.075 * nadz, 0.02 + 0.075 * nadz, -8 - 10 * nadz + 6 * ra)
        p["usmiech"] = gl(t, tata + 0.02, tata + 0.50)
        dad = mowa(t, 34.40 - D, ((0.0, 0.34, 1.0),))
        p["usta"] = (0.06 + 0.12 * nadz) * (1 - gl(t, 34.28 - D, 34.40 - D) * (1 - gl(t, 34.72 - D, 35.0 - D))) + 0.92 * dad + 0.22 * gl(t, 34.80 - D, 35.25 - D)   # przed „D” usta się domykają
        up = klucze(t, (0, (6, 4)), (od[0], (6, 4)), (od[0] + 0.08, (-12, -6)), (od[1], (-4, 0)), (od[1] + 0.08, (-14, -6)), (od[2], (-6, 0)), (od[2] + 0.08, (-14, -6)), (tata + 0.5, (-8, -4)))
        p["uchoL"], p["uchoP"] = up, (up[0] * 0.5, 14)
        p["ogon"] = [(a, b + (6 + 16 * ra) * math.sin(t * (3 + 5 * ra) - i * 0.8)) for i, (a, b) in enumerate(C.OGON)]
        return p
    G.graj(cr, gra, N, ziarno=2, mrug=(0.62, 4.75), zycie=0.6)
    G.kamera(N, lambda t: dict(poz=(-4.05 + 0.22 * t, -1.62 + 0.03 * t, 1.62), cel=(-0.2, -0.80, 1.60), ogn=43 + 1.0 * t, przysl=1.1, ostrosc=(-0.72, -0.95, 1.65), reka=0.15), [(q, 0.020, 0.09) for q in od])


def u11(N, D):
    e = T["odpuk4"] - D
    M, W = plan_ucha(N, 0.8)
    drgaj_brama(W, N, [e], 1.8)
    G.pyl(N, [e], (-1.5, 0.6), (0.02, 0.20), (1.0, 3.4), 70, 0.016)
    cr = crycket(1.7)

    def gra(t):
        cof = gl(t, e + 0.55, e + 1.7)
        szok = gl(t, e, e + 0.06)
        p = przy_drzwiach(dict(), 1 - cof)
        p["kier"] = -81 - 26 * cof                                                                # odsuwa się i obraca twarz ku desce
        p["tulow"] = (5 - 3 * szok + 2 * cof, 0, -13 * (1 - cof))
        p["glowa"] = klucze(t, (0, (7, 11, 4)), (e, (7, 11, 4)), (e + 0.07, (11, 8, 2)), (e + 0.5, (4, 4, 0)), (e + 1.6, (-6, -8, -3)), (N / KL, (-7, -10, -4)))
        G.dlon_do(p, SC, "P", (-0.62 + 0.03 * cof, 0.03 - 0.42 * cof, 1.18 - 0.10 * cof))
        p["dlonP"] = (-30 + 25 * cof, 0, 0)
        G.dlon_do(p, SC, "L", (-0.42, -1.42 - 0.30 * cof, 0.72 - 0.05 * cof))
        dr_ = 0.4 * math.sin(t * 57) * gl(t, e + 0.1, e + 0.4)
        p["tulow"] = (p["tulow"][0], dr_, p["tulow"][2])
        p["oczy"] = dict(zamk=klucze(t, (0, 0.12), (e, 0.12), (e + 0.05, 0.0)), x=klucze(t, (e + 0.05, 0.0), (e + 0.45, 0.0), (e + 0.62, -0.085), (N / KL, -0.085)), z=klucze(t, (0, 0.03), (e + 0.1, 0.0), (e + 1.2, -0.03)),
                         zrenica=klucze(t, (0, 0.195), (e, 0.195), (e + 0.08, 0.075), (e + 1.6, 0.090)), dol=0.38 * (1 - gl(t, e + 0.02, e + 0.4)) + 0.05)
        p["brwi"] = klucze(t, (0, (0.095, 0.095, -12)), (e, (0.095, 0.095, -12)), (e + 0.08, (0.12, 0.12, -14)), (e + 1.2, (0.07, 0.07, -20)))
        p["usmiech"] = 1 - gl(t, e + 0.22, e + 0.85)
        p["usta"] = klucze(t, (0, 0.40), (e, 0.40), (e + 0.7, 0.22), (e + 1.5, 0.10)) + 0.06 * mowa(t, e + 1.05, ((0, 0.3, 1), (0.8, 0.3, 1)))
        up = klucze(t, (0, (-8, -4)), (e, (-8, -4)), (e + 0.05, (-16, -8)), (e + 0.9, (30, 18)))
        p["uchoL"], p["uchoP"] = up, up
        p["ogon"] = [(a + (b - a) * cof, 0) for (a, _), (b, _) in zip(C.OGON, C.OGON_DOL)]
        return p
    # uśmiech nie znika od razu: gaśnie, gdy dociera do niego, że to było czwarte
    G.graj(cr, gra, N, ziarno=2, mrug=(e + 1.95,), zycie=0.5)
    G.kamera(N, lambda t: dict(poz=(-3.35 - 0.10 * t, -1.70 - 0.05 * t, 1.72 - 0.02 * t), cel=(-0.25, -0.86 - 0.24 * gl(t, e + 0.5, e + 1.7), 1.63), ogn=47 + 2.6 * t, przysl=1.0, ostrosc=(-0.75, -1.05, 1.68), reka=0.14), ((e, 0.075, 0.11),))


# ------------------------------------------------------------------ 12. szpara i własny głos; 19 = źrenice
def u12(N, D):
    g = T["glos_zza"] - D
    M = P.mat()
    brama2(N, M, y0=-5.0, x=4.5, gora=6.4, mgla=0.016, swiat=0.24)
    for i in (0, 1, 2):
        K2.gwozdz_wbity(i)
    R.swiatlo("AREA", (3.4, -4.4, 4.6), (-0.6, 0.1, 0.6), 230, CHLOD, 1.4)
    lampa_na_bruku(N, 130, 1.3)
    # w szparze przez chwilę coś odbija światło
    bl = F.m_swiatlo("blyski_cz", "DFFFF0", 1.6)
    oc = [F.obiekt("blysk_cz", F.siatka("blysk_cz", *F.superel((r, 0.004, r), 2, 8), bl), None, (x, K2.DESKA[1] + 0.030, z)) for x, z, r in ((-0.815, 0.572, 0.0100), (-0.783, 0.556, 0.0045))]
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        a = gl(t, g + 0.62, g + 0.72) * (1 - 0.95 * imp(t, g + 1.05, 0.16))
        for o in oc:
            o.scale = (1, 1, max(0.001, a))
            F.nagraj(o, kl, loc=False, rot=False, sk=True)
    for o in bpy.data.objects:                                                                     # głos rusza kurz w szparze
        if o.name == "deska2":
            for kl in range(0, N + 2):
                t = (kl - 1) / KL
                o.location.y = K2.DESKA[1] - 0.004 * math.sin(t * 90) * imp(t, g, 0.9)
                F.nagraj(o, kl, rot=False)
    G.pyl(N, (g, g + 0.35), (-1.0, -0.3), (0.10, 0.15), (0.58, 0.63), 26, 0.007, "C8B090")
    R.kamera().data.clip_start = 0.3
    G.kamera(N, lambda t: dict(poz=(-0.36 - 0.10 * t, -2.45 + 0.52 * t, 0.90 - 0.09 * t), cel=(-0.62, 0.15, 0.62 - 0.01 * t), ogn=44 + 2.0 * t, przysl=1.6, ostrosc=(-0.7, 0.14, 0.6), reka=0.20))


def u19(N, D):
    m = 42.10 - D
    M = P.mat()
    P.plac(M, y0=-16, y1=-2.2, x0=-7, x1=7)
    for d in ((-3.4, -13, 14, 5.0, 5.4, 4, 2), (4.8, -14.5, -12, 5.4, 6.0, 4, 2)):
        P.dom(M, *d)
    R.mgla((0, -8, 5), (22, 22, 12), 0.013, "A9BBDD", 0.4)
    R.swiat(NOC, 0.34)
    R.swiatlo("AREA", (-2.3, 0.6, 1.0), (0, -1.6, 1.75), 100, "FFB262", 0.7)                         # latarnia na bruku po prawej stronie kadru
    R.swiatlo("AREA", (3.2, -4.6, 4.4), (0, -1.6, 1.8), 420, CHLOD, 1.4)
    R.swiatlo("AREA", (1.6, 1.4, 2.6), (0, -1.6, 1.8), 40, CHLOD, 0.8)
    cr = crycket(2.0)

    def gra(t):
        u = gl(t, m - D * 0 + 0.30, m + 0.42)
        p = klecz(dict(poz=(0, -1.75, 0), kier=180), 1.0)
        p["tulow"] = (6 - 4 * u, 0.35 * math.sin(t * 55), 0)
        p["glowa"] = klucze(t, (0, (-3, 0, -4)), (m + 0.28, (-3, 0, -4)), (m + 0.45, (3, 0, -1)), (N / KL, (4, 0, 0)))
        p["oczy"] = dict(zamk=klucze(t, (0, 0.10), (m + 0.28, 0.08), (m + 0.40, 0.0)), x=0.0, z=-0.015, zrenica=klucze(t, (0, 0.185), (m + 0.25, 0.190), (m + 0.42, 0.055), (N / KL, 0.062)))
        p["brwi"] = klucze(t, (0, (0.05, 0.05, -15)), (m + 0.28, (0.05, 0.05, -15)), (m + 0.42, (0.10, 0.10, -20)))
        p["usta"] = 0.10 + 0.20 * u
        p["uchoL"] = p["uchoP"] = (28 - 8 * u, 16)
        p["ogon"] = C.OGON_DOL
        p["ramieL"], p["ramieP"], p["lokiecL"], p["lokiecP"] = (20, 8, 0), (20, 8, 0), 40, 40
        return p
    G.graj(cr, gra, N, ziarno=2, mrug=(), zycie=0.5)
    G.kamera(N, lambda t: dict(poz=(0.16 - 0.03 * t, 1.75 - 0.16 * t, 1.72), cel=(0.0, -1.7, 1.80), ogn=58 + 4 * t, przysl=1.4, ostrosc=(0.2, -1.14, 1.84), reka=0.12))


# ------------------------------------------------------------------ 13. gwoździe, deska, oczy
def upadek(t0, p, v, ziemia=0.05, odb=0.35, obr=(900, 300, 0)):
    """Tor małego przedmiotu: wyrzut, spadek, dwa odbicia; zwraca funkcję t → (położenie, obrót)."""
    p, v = Vector(p), Vector(v)
    seg, t, q, w = [], 0.0, p.copy(), v.copy()
    for _ in range(4):
        # czas do ziemi: q.z + w.z s − 4.5 s² = ziemia
        s = (w.z + math.sqrt(max(0.0, w.z ** 2 + 18 * (q.z - ziemia)))) / 9.0
        seg.append((t, q.copy(), w.copy()))
        q = Vector((q.x + w.x * s, q.y + w.y * s, ziemia))
        w = Vector((w.x * 0.45, w.y * 0.45, (9 * s - w.z) * odb))
        t += s
    kon = (t, q.copy())

    def fn(tt):
        s = tt - t0
        if s <= 0:
            return p, (0, 0, 0)
        a = min(s, kon[0])
        r = tuple(o * a * (1 - 0.35 * a / kon[0]) for o in obr)
        for (a0, q0, w0), nast in zip(seg, seg[1:] + [None]):
            if nast is None or s < nast[0]:
                u = min(s, kon[0]) - a0
                if s >= kon[0]:
                    return kon[1], r
                return Vector((q0.x + w0.x * u, q0.y + w0.y * u, max(ziemia, q0.z + w0.z * u - 4.5 * u * u))), r
    return fn


def deska_spada(W, N, e, dl=0.46):
    """Deska pada w stronę kamery: obraca się wokół dolnej krawędzi, uderza o bruk i raz podskakuje."""
    d = W["deska2"]
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        u = odc(t, e - dl, e)
        k = 90 * u ** 2.4
        if t > e:
            k = 90 - 9 * math.sin(math.pi * odc(t, e, e + 0.17)) - 2.5 * math.sin(math.pi * odc(t, e + 0.17, e + 0.27))
        y = K2.DESKA[1] - 0.10 * gl(t, e - dl, e)
        d.location = (K2.DESKA[0], y, K2.DESKA[2] + 0.055 * gl(t, e - dl, e))
        d.rotation_quaternion = Q(O, 3 * gl(t, e - dl, e)) @ Q(X, k)
        yield kl, t, d


def u13(N, D):
    gw, e, oc = [q - D for q in T["gwozdzie"]], T["deska_pada"] - D, T["oczy"] - D
    M = P.mat()
    W = brama2(N, M, y0=-6.0, x=5, gora=6.8, mgla=0.018, swiat=0.24)
    R.swiatlo("AREA", (3.6, -4.8, 5), (-0.5, -0.2, 0.6), 430, CHLOD, 1.6)
    lampa_na_bruku(N, 175, 1.2)
    for i, q in enumerate(gw):
        g = K2.gwozdz_wbity(i)
        x, z = K2.GW[i]
        tor = upadek(q + 0.05, (x, K2.LICO - 0.24, z), ((-0.35, 0.40, 0.18)[i], -(1.5, 1.7, 1.9)[i], (1.5, 1.4, 1.2)[i]), 0.05, 0.36, ((760, 240, 90), (-820, 160, 60), (640, -300, 120))[i])
        q0 = g.rotation_quaternion.copy()
        for kl in range(0, N + 2):
            t = (kl - 1) / KL
            if t <= q + 0.05:                                                                      # najpierw drży, potem wyskakuje jak korek
                w = gl(t, q - 0.30, q - 0.04) * 0.035 + 0.235 * odc(t, q - 0.02, q + 0.05)
                g.location = (x + 0.004 * math.sin(t * 120) * gl(t, q - 0.30, q - 0.05), K2.LICO - 0.004 - w, z)
                g.rotation_quaternion = Q(Y, 260 * w) @ q0
            else:
                p, r = tor(t)
                g.location = p
                g.rotation_quaternion = Q(X, r[0]) @ Q(O, r[1]) @ Q(Y, r[2]) @ Q(Y, 60) @ q0
            F.nagraj(g, kl)
    for kl, t, d in deska_spada(W, N, e):
        dr = sum(math.exp(-(t - q) / 0.09) * math.sin((t - q) * 60) for q in gw if t >= q) if t < e - 0.45 else 0
        lu = 0.8 * sum(gl(t, q, q + 0.1) for q in gw) * (t < e - 0.46)                                  # z każdym gwoździem deska wisi luźniej
        d.location.x += 0.010 * dr
        d.rotation_quaternion = Q(Y, 0.9 * dr) @ d.rotation_quaternion @ Q(X, lu)
        F.nagraj(d, kl)
    for o in bpy.data.objects:                                                                     # czarne tło szpary znika, gdy deska odpada
        if o.name.startswith("deska_t"):
            for kl, u in ((0, False), (int((e - 0.40) * KL), True)):
                o.hide_render = u
                o.keyframe_insert("hide_render", frame=kl)
    G.pyl(N, gw, (-0.9, 0.1), (0.0, 0.12), (0.2, 0.95), 12, 0.010, "C8B090")
    G.pyl(N, (e,), (-1.1, 0.2), (-0.95, -0.1), (0.05, 0.12), 60, 0.015)
    G.pyl(N, (e + 0.01,), (-1.2, 0.3), (-1.05, -0.2), (0.05, 0.30), 110, 0.006, "C8B090", 1.6)
    # w czerni otwierają się oczy: widać tylko lśnienie, nie wiadomo, jak duże jest to coś
    S = K2.slime()
    bl = R.swiatlo("AREA", (-1.10, -2.2, 0.75), (-0.47, 1.0, 0.45), 0, "CFE8FF", 0.35)
    G.swiatlo_klatki(bl, N, lambda t: 15 * gl(t, oc - 0.05, oc + 0.35))
    kol = bpy.data.collections.new("tylko_oczy")
    for q in S["root"].children_recursive:
        if q.name.startswith(("slime_oko_g", "slime_oko_z", "slime_b")):
            kol.objects.link(q)
    bl.light_linking.receiver_collection = kol
    for q in S["root"].children_recursive:
        if q.type == "MESH" and q.name.split(".")[0] in ("slime_cialo", "slime_usta_g", "slime_jezyk", "slime_pol", "slime_lisc", "slime_lodyga", "slime_babel"):
            q.hide_render = True
        elif q.type == "MESH":                                                                     # zanim się otworzą, nie ma ich wcale
            for kl, u in ((0, True), (int(oc * KL) + 1, False)):
                q.hide_render = u
                q.keyframe_insert("hide_render", frame=kl)
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        mr = max(1 - gl(t, oc, oc + 0.16), imp(t, oc + 0.46, 0.17))
        K2.slime_poza(S, kl, (-0.47, 1.05 - 0.22 * gl(t, oc + 0.3, N / KL), 0.02), 0, mrug=mr, patrz=(0.0, 0.0), oko=1.12)
    G.kamera(N, lambda t: dict(poz=(-0.10 - 0.04 * t, -3.75 + 0.10 * t + 0.85 * gl(t, e + 0.1, N / KL), 0.80 - 0.10 * gl(t, e, N / KL)), cel=(-0.46, 0.1, 0.62 - 0.10 * gl(t, e - 0.2, e + 0.9)), ogn=43 + 1.4 * t, przysl=1.5,
                               ostrosc=klucze(t, (0, (-0.47, 0.13, 0.5)), (e, (-0.47, 0.13, 0.5)), (oc, (-0.47, 0.55, 0.5))), reka=0.20), [(q, 0.012, 0.06) for q in gw] + [(e, 0.060, 0.11)])


# ------------------------------------------------------------------ 14. „Knock.”
LAD = (-0.46, -1.42)                                                                                # tu ląduje slime


def u14(N, D):
    pr, pl, kn = T["przeciska"] - D, T["plop"] - D, 50.35 - D
    M = P.mat()
    brama2(N, M, y0=-9.0, x=6.5, gora=8.6, mgla=0.016, swiat=0.30, lezy=True, domy=((6.6, -5.0, -60, 5.0, 5.2, 4.0, 2),))
    ksiezyc(620, 330)
    R.swiatlo("AREA", (-3.2, -2.6, 1.6), (-0.4, -0.4, 0.5), 60, "DCE8FF", 0.8)
    R.swiatlo("AREA", (-1.6, -5.2, 2.6), (1.2, -1.7, 1.7), 170, "B9CCFF", 1.0)
    S = K2.slime()
    ld = pl + 0.17                                                                                   # chwila lądowania

    def sl(t):
        d = dict(usta=(0.55, 0.20), mrug=0.0)
        if t < pl:                                                                                   # napiera, sapie, wypycha się po kawałku
            u = klucze(t, (pr - 0.1, 0.0), (pr + 0.40, 0.34), (pr + 0.62, 0.30), (pr + 1.00, 0.62), (pr + 1.18, 0.58), (pl - 0.02, 1.0))
            y = 0.78 - 0.86 * u
            napor = imp(t, pr - 0.05, 0.5) + imp(t, pr + 0.55, 0.5) + gl(t, pr + 1.10, pl)
            prz = gl(u, 0.18, 0.62)
            d.update(poz=(-0.467, y, 0.02), kier=2 * math.sin(t * 9) * prz, wys=0.86 + 0.05 * math.sin(t * 17) * (1 - 0.4 * u), sz=0.86, dl=1.10 - 0.16 * u, przod=prz * (1.0 + 0.18 * napor), przechyl=4 * math.sin(t * 8.5) * prz, fala=0.6 * math.sin(t * 19) * prz,
                     mrug=0.80 * gl(napor, 0.35, 0.9), usta=(0.40, 0.10 + 0.25 * napor), listek=(-55 + 45 * u, 10 * math.sin(t * 11)))
        else:
            s = t - pl
            u = odc(t, pl, ld)
            y = klucze(u, (0, -0.08), (1, LAD[1])) if u < 1 else LAD[1]
            y = -0.08 + (LAD[1] + 0.08) * u
            z = 0.02 + 4 * 0.26 * u * (1 - u) if u < 1 else 0.02
            q = t - ld
            sq = 1 + 0.22 * math.sin(math.pi * u) if q < 0 else 1 - 0.40 * math.exp(-q / 0.16) * math.cos(q * 21)     # plask i drżenie galarety
            hop = imp(t, kn - 0.10, 0.34)
            d.update(poz=(LAD[0], y, z), kier=klucze(t, (ld, 0), (ld + 0.25, 0), (kn - 0.05, 46)), wys=sq * (1 + 0.10 * hop), przod=0.5 * (1 - gl(s, 0, 0.1)), fala=0.9 * math.exp(-max(0, q) / 0.22) * math.sin(q * 33) if q > 0 else 0.0,
                     listek=(24 * math.exp(-max(0, q) / 0.25) * math.cos(q * 18) if q > 0 else 30, 6 * math.sin(t * 5)), mrug=imp(t, ld + 0.24, 0.16),
                     usta=(0.75, 0.24 + 0.95 * imp(t, kn, 0.42)), patrz=(-0.012 * gl(t, ld + 0.1, ld + 0.3), 0.012))
        return d
    for kl in range(-2, N + 3):
        K2.slime_poza(S, kl, **sl((kl - 1) / KL))
    cr = crycket(1.25)
    la = lampa((0, 0, 0), 0.80, 190, N, 6)
    br = K2.bron()
    kier = 290

    def gra(t):
        unies = gl(t, -0.2, 0.42)
        sk = imp(t, pl, 0.5) + 0.8 * imp(t, kn, 0.45)                                                  # podskakuje na plop i na „Knock.”
        dr_ = math.sin(t * 61) * (0.55 + 0.45 * unies)
        p = dict(poz=(1.36 + 0.16 * gl(t, pl, pl + 0.3), -1.62, 0), kier=kier, biodra=(0, 0, -0.10 + 0.07 * sk), tulow=(3 - 8 * unies - 5 * sk, 0.8 * dr_, 0), ogon=[(a + 16, b) for a, b in C.OGON])
        p["glowa"] = (-5 + 6 * sk, -7, 3)
        p["siegP"] = (BRON_P[0] + 0.012 * dr_, BRON_P[1], BRON_P[2] + 0.016 * dr_)
        p["biegunP"] = (-1.0, -0.1, -0.5)
        p["siegL"] = (0.80, -0.56, 0.36 + 0.012 * dr_)
        p["oczy"] = dict(zamk=0.0, x=-0.045, z=-0.03, zrenica=klucze(t, (0, 0.070), (pl, 0.070), (kn + 0.2, 0.10), (N / KL, 0.13)))
        p["brwi"] = klucze(t, (0, (0.10, 0.10, -16)), (kn, (0.10, 0.10, -16)), (kn + 0.35, (0.10, 0.02, -4)))
        p["usta"] = 0.35 + 0.25 * sk
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (30, 18)), (kn, (30, 18)), (kn + 0.3, (4, 4)))
        p["stopaL"], p["stopaP"] = (0.38, -0.12, 0), (-0.38, 0.14, 0)
        return p

    def po(kl, t, K):
        bpy.context.view_layer.update()
        nies_latarnie(la, K, "L", kl, t, 0.8)
        dr_ = math.sin(t * 61)
        trzymaj(br, K, "P", kl, lok(K, (BRON_PD[0] + 0.03 * dr_, BRON_PD[1], BRON_PD[2])), 200)
    G.graj(cr, gra, N, ziarno=2, po=po, zycie=0.5)
    G.kamera(N, lambda t: dict(poz=(-0.30 + 0.10 * t, -7.9 + 0.55 * gl(t, pl - 0.3, N / KL), 1.22), cel=(0.52, -1.3, 1.40 - 0.14 * gl(t, pl - 0.3, pl + 0.5)), ogn=33.0 + 1.2 * t, przysl=1.8,
                               ostrosc=klucze(t, (0, (1.0, -2.0, 1.7)), (0.35, (1.0, -2.0, 1.7)), (0.75, (-0.46, -0.4, 0.6)), (pl, (-0.46, -0.6, 0.6)), (ld, (LAD[0], LAD[1] - 0.4, 0.6))), reka=0.32), ((ld, 0.012, 0.08),))


# ------------------------------------------------------------------ 15. „They copy everything they hear.”
SL15, CR15 = (-0.54, -1.46), (1.58, -1.50)
SYL_PIP = ((0.00, 0.14, 0.9), (0.15, 0.13, 0.7), (0.30, 0.18, 0.8), (0.56, 0.18, 0.7), (0.78, 0.40, 1.0))              # „…everything they hear.”


def swiatla_pary():
    R.swiatlo("AREA", (-1.6, -5.2, 2.6), (1.2, -1.7, 1.7), 170, "B9CCFF", 1.0)                        # twarz Crycketa
    R.swiatlo("AREA", (5.2, -3.2, 5.4), (0, -2.2, 1.2), 520, CHLOD, 1.6)
    R.swiatlo("AREA", (-4.4, -5.6, 3.8), (0, -2.2, 1.2), 210, CHLOD, 1.5)


def u15(N, D):
    ec = 54.72 - D
    M = P.mat()
    brama2(N, M, y0=-9.0, x=6.5, gora=8.6, mgla=0.016, swiat=0.30, lezy=True, domy=((6.6, -4.4, -72, 5.0, 5.2, 4.0, 2), (6.9, -8.8, -100, 5.0, 5.8, 4.0, 2)))
    swiatla_pary()
    S = K2.slime()

    def sl(t):
        prz = klucze(t, (0.25, 0), (0.62, 20), (1.55, 20), (1.95, -19), (ec - 0.55, -19), (ec - 0.20, 0))                 # przekrzywia się jak pies: raz w jedną, raz w drugą
        mo = mowa(t, ec, SYL_PIP)
        hop = 0.10 * imp(t, 0.22, 0.30) + 0.10 * imp(t, 1.52, 0.32)
        q = t - 1.84
        return dict(poz=(SL15[0], SL15[1], 0.0 + 0.5 * hop), kier=46 - 20 * gl(t, ec - 0.5, ec), wys=1 + hop + 0.02 * math.sin(t * 4.5) + 0.07 * mo, przechyl=prz, usta=(0.60 + 0.40 * mo, 0.20 + 1.00 * mo), mrug=max(imp(t, 0.95, 0.16), imp(t, 2.62, 0.15), imp(t, 2.86, 0.15)),
                    patrz=(0.010, 0.010), listek=(5 * math.sin(t * 6), -prz * 0.8 + 6 * math.sin(t * 5)), fala=0.25 * math.sin(t * 16) * (0.2 + mo))
    for kl in range(-2, N + 3):
        K2.slime_poza(S, kl, **sl((kl - 1) / KL))
    cr = crycket(1.25)
    la = lampa((0, 0, 0), 0.80, 190, N, 6)
    br = K2.bron()

    def gra(t):
        ob = gl(t, 0.4, 1.3)                                                                                          # kuca niżej, żeby spojrzeć mu w oczy
        kap = gl(t, ec + 0.25, ec + 0.7)
        p = dict(poz=(CR15[0], CR15[1], 0), kier=292, biodra=(0, 0.04 * ob, -0.10 - 0.16 * ob), tulow=(4 + 7 * ob, -4 * ob, 0), ogon=[(a, b + 8 * math.sin(t * 2.6 - i)) for i, (a, b) in enumerate(C.OGON)])
        p["glowa"] = klucze(t, (0, (-6, -5, 0)), (0.75, (-9, -5, 0)), (1.25, (-9, -5, 13)), (2.3, (-9, -5, 13)), (2.8, (-8, -5, -6)), (ec, (-8, -5, -4)), (ec + 0.4, (0, -4, 2)))
        p["siegP"] = tuple(a + (b - a) * ob for a, b in zip(BRON_P, (-0.82, -0.92, 0.72)))                                        # kuca, ale gardy nie opuszcza
        p["biegunP"] = (-1.0, -0.1, -0.5)
        p["siegL"] = (0.80, -0.56, 0.38 + 0.10 * ob)
        p["oczy"] = dict(zamk=0.05 + 0.10 * ob * (1 - kap), x=-0.045, z=-0.045, zrenica=klucze(t, (0, 0.12), (1.0, 0.15), (ec + 0.2, 0.15), (ec + 0.5, 0.115)))
        p["brwi"] = klucze(t, (0, (0.08, 0.08, -8)), (1.0, (0.09, -0.01, 0)), (ec + 0.15, (0.09, -0.01, 0)), (ec + 0.4, (0.10, 0.10, -8)))   # jedna brew w górę: „serio?”
        p["usta"] = 0.10 + 0.20 * kap
        p["uchoL"], p["uchoP"] = klucze(t, (0, (10, 6)), (0.9, (-6, -2))), klucze(t, (0, (10, 6)), (1.1, (14, 10)))
        p["stopaL"], p["stopaP"] = (0.36, -0.16, 0), (-0.36, 0.14, 0)
        return p

    def po(kl, t, K):
        bpy.context.view_layer.update()
        nies_latarnie(la, K, "L", kl, t, 0.6)
        trzymaj(br, K, "P", kl, lok(K, Vector(BRON_PD).lerp(Vector((-0.36, -0.56, 0.75)), gl(t, 0.4, 1.3))), 200)
    G.graj(cr, gra, N, ziarno=2, mrug=(1.8, 3.2), po=po, zycie=0.6)

    def kam(t):
        u = gl(t, ec - 1.0, ec + 0.1)
        return dict(poz=(0.12 + 0.06 * t - 0.25 * u, -7.2 + 0.10 * t + 1.15 * u, 1.20 - 0.18 * u), cel=(0.56 - 0.26 * u, -1.35, 1.22 - 0.26 * u), ogn=33.5 + 0.5 * t + 0.6 * u, przysl=1.7,
                    ostrosc=klucze(t, (0, (0.6, -2.0, 1.4)), (0.2, (0.6, -2.0, 1.4)), (0.7, (-0.4, -1.9, 0.6)), (1.2, (0.6, -2.1, 1.4)), (ec - 0.8, (0.6, -2.1, 1.4)), (ec, (-0.4, -1.9, 0.6))), reka=0.18)
    G.kamera(N, kam)


# ------------------------------------------------------------------ 16–17. kołysanka i głos taty
SL16, CR16 = (-0.12, -1.42), (0.18, -3.05)


def plan_odwrotny(N, cieplo=1.0):
    """Widok od strony bramy (sama brama jest za kamerą): slime z bliska, Crycket nad nim, plac we mgle."""
    M = P.mat()
    P.plac(M, y0=-19, y1=0.6, x0=-7.5, x1=7.5)
    for d in ((-3.6, -15.5, 14, 5.0, 5.4, 4, 2), (4.6, -17.0, -12, 5.4, 6.0, 4, 2)):
        P.dom(M, *d)
    R.mgla((0, -9, 5), (24, 28, 12), 0.013, "A9BBDD", 0.4)
    R.swiat(NOC, 0.32)
    R.swiatlo("AREA", (-3.8, -6.2, 5.0), (0, -2.4, 1.4), 520, CHLOD, 1.4)
    R.swiatlo("AREA", (4.4, -1.4, 4.0), (0, -2.0, 1.3), 170, CHLOD, 1.4)
    return M


def zapal(t, sw):
    return gl(t, sw, sw + 0.9) * (1 + 0.10 * math.sin(t * 3.1) + 0.05 * szum(t, 4, 2.5))


def u16(N, D):
    sw, gw = T["swiatlo"] - D, T["gwizd"] - D
    plan_odwrotny(N)
    S = K2.slime()

    def sl(t):
        gwi = gl(t, gw - 0.05, gw + 0.12) * (1 - gl(t, gw + 2.55, gw + 2.75))
        nu = math.sin((t - gw) * 2 * math.pi * 1.55)
        zn = 1 - gl(t, 0.0, sw)                                                                                              # nieruchomieje w pół ruchu
        return dict(poz=(SL16[0], SL16[1], 0.0), kier=klucze(t, (0, 112), (sw + 0.14, 166), (gw + 0.2, 176)), wys=1 + 0.05 * math.sin(t * 9) * zn + 0.022 * nu * gwi, przechyl=6 * zn + 3.0 * math.sin((t - gw) * math.pi * 1.55) * gwi, blask=zapal(t, sw),
                    usta=(0.55 - 0.18 * gwi, 0.20 + (0.38 + 0.10 * nu) * gwi), mrug=klucze(t, (0, 0.0), (gw - 0.1, 0.0), (gw + 0.35, 0.45), (gw + 2.6, 0.45), (gw + 2.9, 0.10)), patrz=(0.0, 0.006), listek=(3 * math.sin(t * 3), 5 * math.sin((t - gw) * 4.9) * gwi))
    for kl in range(-2, N + 3):
        K2.slime_poza(S, kl, **sl((kl - 1) / KL))
    cr = crycket(1.35)
    la = lampa((0, 0, 0), 0.80, 130, N, 6)
    br = K2.bron()

    def gra(t):
        op = gl(t, gw + 0.15, gw + 1.5)                                                                                       # broń opada: zna tę melodię
        p = dict(poz=(CR16[0], CR16[1], 0), kier=181, biodra=(0, 0, -0.16 - 0.05 * op), tulow=(9, 0, 0), ogon=C.OGON)
        p["glowa"] = klucze(t, (0, (-9, 0, 4)), (sw, (-9, 0, 2)), (gw + 0.3, (-10, 0, 0)), (gw + 1.6, (-8, 0, -7)), (N / KL, (-7, 0, -8)))
        p["siegP"] = tuple(a + (b - a) * op for a, b in zip(BRON_G, BRON_D))
        p["biegunP"] = (-1.0, -0.1, -0.4)
        p["siegL"] = (0.70, -0.72, 0.50 - 0.08 * op)
        p["oczy"] = dict(zamk=klucze(t, (0, 0.08), (sw + 0.2, 0.0), (gw + 1.6, 0.05)), x=0.0, z=-0.055, zrenica=klucze(t, (0, 0.13), (sw + 0.4, 0.165), (gw + 1.4, 0.200)))
        p["brwi"] = klucze(t, (0, (0.06, 0.0, -2)), (sw + 0.3, (0.08, 0.08, -10)), (gw + 1.2, (0.075, 0.075, -20)))
        p["usta"] = klucze(t, (0, 0.10), (gw + 0.4, 0.12), (gw + 1.2, 0.30), (N / KL, 0.24))
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (6, 4)), (sw + 0.15, (-12, -6)), (gw + 1.4, (16, 12)))
        return p

    def po(kl, t, K):
        bpy.context.view_layer.update()
        nies_latarnie(la, K, "L", kl, t, 0.5)
        op = gl(t, gw + 0.15, gw + 1.5)
        trzymaj(br, K, "P", kl, lok(K, Vector(BRON_GD).lerp(Vector(BRON_DD), op)), 20)
    G.graj(cr, gra, N, ziarno=2, mrug=(0.10, gw + 2.0), po=po, zycie=0.6)
    G.kamera(N, lambda t: dict(poz=(-0.62 + 0.05 * t, 2.70 - 0.20 * t, 1.12), cel=(0.14, -2.0, 1.40 - 0.03 * t), ogn=38.5 + 1.2 * t, przysl=1.5, ostrosc=klucze(t, (0, (-0.1, -0.95, 0.6)), (gw + 0.7, (-0.1, -0.95, 0.6)), (gw + 1.25, (0.1, -2.45, 1.7))), reka=0.13))


SYL_TATA = ((0.00, 0.20, 0.7), (0.22, 0.26, 0.9), (0.52, 0.16, 0.6), (0.70, 0.18, 0.6), (0.92, 0.24, 0.9), (1.26, 0.18, 0.7), (1.46, 0.20, 0.8), (1.72, 0.14, 0.5), (1.90, 0.36, 1.0))


def u17(N, D):
    m = 60.20 - D
    plan_odwrotny(N)
    R.swiatlo("AREA", (-1.6, 1.4, 1.5), (-0.1, -1.4, 0.5), 9, CHLOD, 0.6)
    S = K2.slime()

    def sl(t):
        mo = mowa(t, m, SYL_TATA)
        return dict(poz=(SL16[0], SL16[1], 0.0), kier=178, wys=1 + 0.012 * math.sin(t * 2.2) - 0.03 * mo, przechyl=1.5 * math.sin(t * 1.3), blask=1.08 + 0.10 * math.sin(t * 3.1) + 0.22 * mo, usta=(0.80 + 0.35 * mo, 0.24 + 1.45 * mo),
                    mrug=klucze(t, (0, 0.30), (m - 0.30, 0.10), (m - 0.10, 0.0)), patrz=(0.0, 0.004), oko=1.0 + 0.06 * gl(t, m - 0.2, m), listek=(2 * math.sin(t * 2), 0), fala=0.18 * math.sin(t * 21) * mo, moc=60)
    for kl in range(-2, N + 3):
        K2.slime_poza(S, kl, **sl((kl - 1) / KL))
    cr = crycket(0.8)
    la = lampa((0, 0, 0), 0.80, 95, N, 6)
    br = K2.bron()

    def gra(t):
        return dict(poz=(CR16[0], CR16[1], 0), kier=181, biodra=(0, 0, -0.21), tulow=(9, 0, 0), glowa=(-8 + 4 * gl(t, m + 0.2, m + 1.0), 0, -7), siegP=BRON_D, biegunP=(-1.0, -0.1, -0.4), siegL=(0.70, -0.72, 0.42), ogon=C.OGON,
                    oczy=dict(zamk=0.0, z=-0.055, zrenica=0.20), brwi=(0.09, 0.09, -20), usta=0.28 + 0.15 * gl(t, m + 1.2, m + 2.0), uchoL=(16, 12), uchoP=(16, 12))

    def po(kl, t, K):
        bpy.context.view_layer.update()
        nies_latarnie(la, K, "L", kl, t, 0.4)
        trzymaj(br, K, "P", kl, lok(K, BRON_DD), 20)
    G.graj(cr, gra, N, ziarno=2, mrug=(m + 1.0,), po=po, zycie=0.6)
    R.kamera().data.clip_start = 0.4
    G.kamera(N, lambda t: dict(poz=(-0.42 + 0.05 * t, 1.95 - 0.16 * t, 0.86), cel=(-0.07, -1.4, 0.92 - 0.012 * t), ogn=45 + 1.4 * t, przysl=1.4, ostrosc=(-0.12, -0.92, 0.5), reka=0.12))


# ------------------------------------------------------------------ 18. „…A son?”
def u18(N, D):
    sp, gl_, pd, ci = T["bron_spada"] - D, 64.95 - D, T["podmuch"] - D, T["ciemnosc"] - D
    M = P.mat()
    W = brama2(N, M, y0=-9.0, x=6.5, gora=9.0, mgla=0.018, swiat=0.24, lezy=True)
    ga = lambda t: 1 - gl(t, pd - 0.15, ci)                                                                                     # księżyc też gaśnie: zostaje tylko czerń dziury
    for poz, moc, r in (((4.8, -5.4, 6.4), 420, 1.8), ((-4.6, -4.2, 5.4), 300, 1.5)):
        s = R.swiatlo("AREA", poz, (0, -1.6, 1.3), moc, CHLOD, r)
        G.swiatlo_klatki(s, N, lambda t, moc=moc: moc * (0.10 + 0.90 * ga(t)))
    S = K2.slime()
    SL, CR = (-1.42, -2.30), (0.94, -2.60)

    def sl(t):
        od = gl(t, gl_ + 0.30, gl_ + 1.0)                                                                                         # oboje powoli odwracają się do dziury
        return dict(poz=(SL[0], SL[1], 0), kier=56 + 100 * od, wys=1 - 0.10 * gl(t, gl_ + 0.05, gl_ + 0.25) + 0.012 * math.sin(t * 3), przechyl=2 * math.sin(t * 1.7), blask=(1.0 + 0.08 * math.sin(t * 3)) * (1 - 0.55 * gl(t, gl_, gl_ + 0.5)) * (1 - gl(t, pd, pd + 0.55)),
                    usta=(0.7, 0.22 + 0.5 * gl(t, gl_ + 0.05, gl_ + 0.2)), mrug=imp(t, 1.1, 0.16), patrz=(0.0, 0.01), fala=0.35 * math.sin(t * 46) * gl(t, gl_ + 0.1, gl_ + 0.4), listek=(-8 + 60 * gl(t, pd - 0.1, pd + 0.25) * (1 - 0.3 * math.sin(t * 30)), 4 * math.sin(t * 4)))
    for kl in range(-2, N + 3):
        K2.slime_poza(S, kl, **sl((kl - 1) / KL))
    cr = crycket(1.25)
    zg = ci - 0.30
    la, pl, sw = Z.latarnia(None, (0, 0, 0), 0.80, 200)
    Z.migotaj([pl], sw, 0, N, 200, 1.0, zg, 6)
    for kl in range(0, N + 2):                                                                                                    # podmuch przydusza płomień, zanim go zgasi
        t = (kl - 1) / KL
        w = 1 - 0.65 * gl(t, pd - 0.05, pd + 0.20) * (0.75 + 0.25 * math.sin(t * 43))
        sw.data.energy = 200 * w * (1 - odc(t, zg, zg + 0.14)) * (1 + 0.12 * szum(t, 37, 3.3))
        sw.data.keyframe_insert("energy", frame=kl)
    br = K2.bron()

    def gra(t):
        pu = gl(t, sp - 0.36, sp - 0.24)
        od = gl(t, gl_ + 0.35, gl_ + 1.25)
        sz = imp(t, gl_ + 0.02, 0.5)
        p = dict(poz=(CR[0], CR[1], 0), kier=292 - 44 * od, biodra=(0, 0, -0.16 + 0.05 * sz), tulow=(7 - 4 * od, -16 * od, 0), ogon=[(a + (b - a) * od, 0) for (a, _), (b, _) in zip(C.OGON, C.OGON_DOL)])
        p["glowa"] = (klucze(t, (0, (-8, 0, -5)), (gl_, (-8, 0, -5)), (gl_ + 0.12, (2, 0, 0)), (gl_ + 0.5, (0, 0, 0)))[0], -5 - 20 * od, 0)
        p["siegP"] = tuple(a + (b - a) * pu for a, b in zip(BRON_D, (-0.80, -0.26, -0.14)))
        p["biegunP"] = (-1.0, -0.1, -0.4)
        p["siegL"] = (0.94, -0.22, 0.10)
        p["dlonP"] = (-14 * pu, 14 * pu, 0)
        p["oczy"] = dict(zamk=0.0, x=-0.04 * (1 - od), z=-0.05 * (1 - od), zrenica=klucze(t, (0, 0.20), (gl_, 0.20), (gl_ + 0.10, 0.06)))
        p["brwi"] = klucze(t, (0, (0.09, 0.09, -20)), (gl_, (0.09, 0.09, -20)), (gl_ + 0.1, (0.12, 0.12, -14)))
        p["usta"] = klucze(t, (0, 0.42), (1.2, 0.30), (gl_, 0.30), (gl_ + 0.12, 0.45))
        u = klucze(t, (0, (16, 12)), (gl_ - 0.02, (14, 10)), (gl_ + 0.08, (-14, -8)), (gl_ + 0.7, (34, 20)))
        p["uchoL"] = p["uchoP"] = u
        return p

    st = {}

    def po(kl, t, K):
        bpy.context.view_layer.update()
        nies_latarnie(la, K, "L", kl, t, 0.5 + 2.6 * gl(t, pd - 0.1, pd + 0.2))
        if t < sp - 0.30:
            trzymaj(br, K, "P", kl, lok(K, BRON_DD), 20)
            st["p"], st["q"] = br.location.copy(), br.rotation_quaternion.copy()
            return
        # wypada z łapy, uderza kamieniem o bruk i przewraca się
        p0, q0 = st["p"], st["q"]
        lez = Vector(O).rotation_difference(Vector((-0.90, -0.42, 0.03)).normalized()) @ Q(O, 60)
        u = odc(t, sp - 0.30, sp)
        q = t - sp
        if u < 1:
            pz = Vector((p0.x - 0.05 * u, p0.y - 0.06 * u, p0.z + (0.10 - p0.z) * u * u))
            r = q0.slerp(lez, 0.55 * u)
        else:
            pz = Vector((p0.x - 0.05 - 0.05 * odc(q, 0, 0.3), p0.y - 0.06, 0.10 + 0.10 * math.sin(math.pi * odc(q, 0, 0.20)) + 0.02 * math.sin(math.pi * odc(q, 0.20, 0.32))))
            r = q0.slerp(lez, 0.55 + 0.45 * wyj(q, 0, 0.26))
        br.location, br.rotation_quaternion = pz, r
        F.nagraj(br, kl)
    G.graj(cr, gra, N, ziarno=2, mrug=(1.15,), po=po, zycie=0.5, wiatr=lambda t: 3.2 * gl(t, pd - 0.12, pd + 0.15))
    # podmuch z dziury niesie kurz i liście w stronę kamery
    m = F.m_gladki("lisc_suchy", "6A5030", 0.8)
    r0 = np.random.default_rng(8)
    for i in range(46):
        k = i % 3
        o = F.obiekt("pyl_podm", F.siatka("pyl_podm", *F.superel(((0.030, 0.045, 0.006), (0.010, 0.010, 0.010), (0.016, 0.013, 0.008))[k], 2.4, 4), m))
        p = np.array([-0.47 + r0.uniform(-0.40, 0.40), 0.35 + r0.uniform(0, 0.8), r0.uniform(0.10, 0.80)])
        v = np.array([r0.normal(0.05, 0.55), -r0.uniform(3.0, 6.5), r0.uniform(0.0, 1.0)])
        ob, op = r0.normal(0, 400, 3), r0.uniform(0, 0.55)
        for kl in range(0, N + 2):
            s = max(0.0, (kl - 1) / KL - (pd - 0.18) - op)
            o.location = p + v * s + np.array([0.12 * math.sin(s * 9 + i), 0, -0.35 * s * s])
            o.scale = (1,) * 3 if s > 0 else (0.001,) * 3
            o.rotation_quaternion = Q(X, ob[0] * s) @ Q(O, ob[1] * s)
            F.nagraj(o, kl, sk=True)
    G.kamera(N, lambda t: dict(poz=(-0.26, -8.75 + 0.10 * t + 1.35 * gl(t, gl_ + 0.2, N / KL), 1.35 - 0.10 * gl(t, gl_, N / KL)), cel=(klucze(t, (0, -0.10), (gl_ + 0.2, -0.10), (N / KL, -0.36)), -1.0, klucze(t, (0, 1.36), (gl_ + 0.2, 1.36), (N / KL, 0.98))), ogn=30.5 + 1.2 * t, przysl=1.5,
                               ostrosc=klucze(t, (0, (0.6, -3.1, 1.4)), (gl_ - 0.05, (0.6, -3.1, 1.4)), (gl_ + 0.55, (-0.47, 0.1, 0.5))), reka=0.18), ((sp, 0.014, 0.08), (gl_ + 0.02, 0.016, 0.25)))


# ------------------------------------------------------------------ uruchomienie
def zakres(nr):
    """(nazwa, początek w filmie, liczba klatek, przesunięcie numerów, katalog ujęcia)."""
    _, od, do, nazwa = UJECIA[(12 if nr == 19 else nr) - 1]
    N, c = int(round(do * KL)) - int(round(od * KL)), int(round(CIECIE12 * KL))
    if nr == 12:
        return nazwa, od, c, 0, 12
    if nr == 19:
        return nazwa + " (źrenice)", od + c / KL, N - c, c, 12
    return nazwa, od, N, 0, nr


def main():
    nr, kat = int(A[0]), A[1]
    nazwa, od, N, przes, kn = zakres(nr)
    sz, wy = [int(q) for q in opcja("--rozm", "810x1440").split("x")]
    kl = [int(q) for q in opcja("--klatki", "").split(",") if q]
    t0 = time.time()
    R.nowa_scena()
    globals()["u%d" % nr](N, od)
    R.ustaw(sz, wy, int(opcja("--probki", "48")), ruch="--bez-rozmycia" not in A)
    print("ujęcie %d „%s”: %d klatek, scena %.1f s, obiektów %d" % (nr, nazwa, N, time.time() - t0, len(bpy.data.objects)))
    kd = os.path.join(kat, "u%02d" % kn)
    os.makedirs(kd, exist_ok=True)
    sc = bpy.context.scene
    t0, ile, co = time.time(), 0, int(opcja("--co", "1"))                                            # --co 3: szybki podgląd ruchu (podglad1.py)
    for k in kl or sorted({*range(1, N + 1, co), N}):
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
