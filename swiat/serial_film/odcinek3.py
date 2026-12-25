# -*- coding: utf-8 -*-
"""Odcinek 3 „My First Boss Fight”: dwadzieścia ujęć (27 ustawień kamery) pod gotową ścieżkę dźwiękową (czasy3.py).

    python -B swiat/serial_film/blender.py odcinek3.py <ujecie> <katalog> [--klatki 1,40,80] [--rozm 810x1440] [--probki 48] [--gest 1.0]

Ustawienia od 23 w górę to dalsze części dłuższych ujęć (tablica CZESCI); klatki trafiają do katalogu swojego ujęcia.
Kierunki jak wcześniej: plac po stronie −Y, las po stronie +Y; kier=0 patrzy w −Y, kier=180 patrzy w głąb lasu.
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
import odcinek2 as O2  # noqa: E402
import plan_brama as P  # noqa: E402
import plan_pokoj as Z  # noqa: E402
import rekwizyty2 as K2  # noqa: E402
import rekwizyty3 as K3  # noqa: E402
import rezyser as R  # noqa: E402
from czasy3 import LEKTOR, TEMPO, T, UJECIA  # noqa: E402
from film import gl, imp, klucze, odc, rad, szum, wej, wyj  # noqa: E402
from odcinek2 import BRON_D, BRON_DD, BRON_G, BRON_GD, BRON_P, BRON_PD, crycket, dlon, klecz, lok, mowa, spodnica_klecz, trzymaj, upadek  # noqa: E402

F.SZKIC = float(opcja("--gest", "1.0"))
KL = R.KL
SC, SB = 0.8, 0.95
NOC, CHLOD, CIEPLO, TURKUS, ZIELEN = "16233F", "9FBEFF", "FFB870", "46E6D6", "4CFF7A"
Q = K2.Q
X, Y, O = (1, 0, 0), (0, 1, 0), (0, 0, 1)
# dalsze części ujęć: numer ustawienia → (ujęcie, od, do)
CZESCI = {13: (13, 45.30, 46.60), 23: (13, 46.60, 47.60), 15: (15, 50.40, 51.42), 24: (15, 51.42, 52.70), 17: (17, 55.20, 59.75), 25: (17, 59.75, 61.25), 26: (17, 61.25, 63.40),
          18: (18, 63.40, 66.20), 27: (18, 66.20, 69.60), 28: (18, 69.60, 71.00), 19: (19, 71.00, 75.60), 29: (19, 75.60, 76.30)}
STR = (-0.20, 8.90)                                # tu stoi Strażnik
WALKA = (0.62, 6.30)                               # stąd Crycket wali w korzeń i stąd wylatuje
DZ = Vector((-0.933, 0.35, 0.62))                  # środek wygryzionej dziury
SW7 = K3.SWIECE[6]
KROK = (0, -0.29, 0)                               # wysunięty korzeń Strażnika: w niego trafia kamień na kiju
STERTA = (1.32, -3.50, 0.0)                         # pranie babci: na prawo od dziury, żeby oko było widać obok sterty


def slowa(kto, *s):
    """Sylaby kwestii: (początek słowa z transkrypcji, długość, siła) → przeliczone na tempo użyte w miksie."""
    te = TEMPO.get(kto, 1.0)
    return LEKTOR[kto], [(a / te, max(0.12, d / te), m) for a, d, m in s]


def mow(t, D, kto_sylaby):
    st, sy = kto_sylaby
    return mowa(t, st - D, sy)


# ------------------------------------------------------------------ wspólne plany
def brama3(N, M, duza=True, y0=-9.0, x=7.0, gora=9.6, mgla=0.016, swiat=0.30, domy=(), y1=0.7, deska=True):
    """Brama od strony placu po dwóch kłapnięciach; pęknięta deska z odcinka 2 leży na bruku."""
    P.mur(M, x0=-8.2, x1=8.2, gora=gora)
    W = K3.wrota3(M, duza, False)
    K2.deska_peknieta(M, W)
    if deska:
        K2.deska_lezy(W)
        W["deska2"].location = (-0.25, -0.05, 0.045)
        W["deska2"].rotation_quaternion = Q(O, 14) @ Q(X, 90)
    else:
        for o in [W["deska2"]] + list(W["deska2"].children_recursive):
            o.hide_render = True
            o.location.z -= 50
    P.plac(M, y0=y0, y1=y1, x0=-x, x1=x)
    for d in domy:
        P.dom(M, *d)
    if mgla:
        R.mgla((0, (y0 + y1) / 2 + 3, 5), (2 * x + 8, y1 - y0 + 26, 13), mgla, "A9BBDD", 0.4)
    R.swiat(NOC, swiat)
    return W


def tyl_bramy(N, M, duza=True, mgla=0.020, swiat=0.22, trawa=((-3.4, 3.8, 0.95, 5.6),), gest=300, gora=8.2, plac=True, swiece=True):
    """Brama widziana z lasu: belki, siedem świeczek, mech; przez dziurę widać nocny plac."""
    P.mur(M, x0=-7.5, x1=7.5, gora=gora)
    W = K3.wrota3(M, duza, True)
    for o in [W["deska"]] + list(W["deska"].children_recursive):
        o.hide_render = True
        o.location.z -= 50
    K3.podloze(-9, 9, 0.35, 12, trawa, gest, 0.10)
    if plac:
        P.plac(M, y0=-12, y1=0.5, x0=-5, x1=5)
        P.dom(M, -3.2, -14.5, 10, 5.0, 5.2, 4.0, 2)
        P.dom(M, 3.6, -16.0, -10, 5.0, 5.6, 4.0, 2)
    if swiece:
        W["swiece"] = K3.swieczki()
        K3.latka_na_galezi()
    for i, (a, b, h, r, ko) in enumerate(((-3.5, 1.9, 0.62, 0.36, "B3242E"), (-3.9, 2.7, 0.95, 0.52, "7A2A6E"), (4.3, 1.9, 0.74, 0.42, "C23A2A"), (-3.05, 1.5, 0.30, 0.19, "C23A2A"), (3.95, 1.45, 0.36, 0.22, "B3242E"))):
        K3.grzyb((a, b, float(K3._teren(np.array(a), np.array(b)))), h, r, ko, TURKUS, (4 * (-1) ** i, 5), 70 + i, 7, 1.0, 26 if h > 0.6 else 0)
    for i, (a, b) in enumerate(((-3.0, 1.3), (-4.3, 2.0), (3.8, 1.3), (4.7, 2.6), (-4.8, 3.6))):
        K3.paproc((a, b, float(K3._teren(np.array(a), np.array(b)))), 0.55 + 0.1 * (i % 3), 70 * i)
    if mgla:
        R.mgla((0, 1, 4.5), (20, 26, 12), mgla, "9BD8DC", 0.35)
    R.swiat("0E2836", swiat)
    return W


def straz(S, N, fn, a=-2):
    """fn(t) → argumenty straznik_poza."""
    for kl in range(a, N + 3):
        K3.straznik_poza(S, kl, **fn((kl - 1) / KL))


def palec_do(cel, kier, grzbiet, strona="L", palec=0):
    """Nadgarstek Strażnika, przy którym czubek palca trafia w punkt `cel`; reszta jak w straznik_poza."""
    zn = 1 if strona == "L" else -1
    k, g = Vector(kier).normalized(), Vector(grzbiet)
    g = (g - k * g.dot(k)).normalized()
    m = Matrix((g.cross(-k), g, -k)).transposed()
    xx = (-0.76, -0.26, 0.26, 0.76)[palec]
    return (Vector(cel) - m @ (Vector((xx, -0.10, -3.18)) * K3.GS), k, g, (zn, 0.5, -0.2))


def slime_w(S, N, fn, a=-2):
    for kl in range(a, N + 3):
        K2.slime_poza(S, kl, **fn((kl - 1) / KL))


def lza(K, strona="L"):
    """Kropla pod okiem: łza spływająca po policzku (układ głowy)."""
    m = F.m_gladki("lza", "DDF4FF", 0.02, przezr=0.85, polysk=1.0)
    zn = 1 if strona == "L" else -1
    o = F.obiekt("lza", F.siatka("lza", *F.superel((0.030, 0.020, 0.044), 2.0, 10), m), K["B"]["glowa"], (zn * 0.44, -C.GD - 0.09, 0.60))
    o["zn"] = zn
    return o


def lza_klatka(o, kl, u):
    """u: 0 = nie ma, 0..0,25 zbiera się pod okiem, dalej spływa."""
    zn = o["zn"]
    r, s = gl(u, 0.0, 0.25), odc(u, 0.25, 1.0)
    o.scale = (max(0.001, r),) * 2 + (max(0.001, r * (1 + 0.5 * math.sin(math.pi * s))),)
    o.location = (zn * (0.45 + 0.10 * s), -C.GD - 0.085 + 0.015 * s, 0.60 - 0.34 * s)
    F.nagraj(o, kl, rot=False, sk=True)


def lot(s):
    """Środek głowy Crycketa w chwili s od wystrzału: niski łuk z miejsca walki dokładnie przez środek dziury i dalej na plac."""
    a, b = Vector((WALKA[0], WALKA[1], 1.95)), DZ
    u = s / 1.08
    if u <= 1:
        p = a.lerp(b, u)
        p.z = 1.95 + (0.62 - 1.95) * u + 1.9 * u * (1 - u)
        return p
    v = min(1.0, (s - 1.08) / 0.55)                                      # za bramą: jeszcze jeden skok nad brukiem, w stertę prania
    q = Vector((STERTA[0] - 0.50, STERTA[1] + 0.20, 1.10))
    p = b.lerp(q, v)
    p.z = 0.62 + (1.10 - 0.62) * v + 0.9 * v * (1 - v)
    return p


LK = math.degrees(math.atan2(DZ.x - WALKA[0], WALKA[1] - DZ.y))          # kierunek lotu (kier)


def poza_lotu(s, tt, lez=80.0, kier=None, h=None, nur=0.0, ogon=None, nasada=-70):
    """Lot głową naprzód: łapy przed siebie, pyszczek do kamery. s = chwila lotu, tt = czas ekranowy (drobne machanie).
    `nur` = 1: nurek przez dziurę, głowa w osi ciała i uszy po sobie (z zadartą nie zmieściłby się pod deskami); `h` = własny tor środka głowy;
    `ogon` = to samo co `nur`, ale dla ogona: przechodzi przez dziurę ostatni, więc podnosi się najpóźniej; `nasada` = kąt pierwszego członu (−90 = ogon leży wzdłuż nóg)."""
    ob = gl(s, 0.0, 0.17)
    h = lot(s) if h is None else h
    k, L = (LK if kier is None else kier) + 180 * (1 - ob), lez * ob
    os_ = Q(O, k) @ Q(X, L) @ Vector((0, 0, 1))
    mach = math.sin(tt * 5.2)
    rozl = 28 * (1 - ob) + 40 * math.sin(math.pi * ob)                      # łapy idą w górę bokiem, nie przez pyszczek ani przez Blocky'ego
    p = dict(kier=k, lezy=L, poz=tuple(h - os_ * 2.63 * SC), tulow=(-8 * ob * (1 - nur), 0, 0), glowa=(66 * ob * (1 - nur), 0, 0),
             ramieL=(78 + (50 + 14 * mach) * ob, 30 + rozl, 0), ramieP=(56 + (76 - 14 * mach) * ob, 28 + rozl, 0), lokiecL=24 + 10 * mach, lokiecP=16 - 8 * mach, dlonL=(-24, 0, 0), dlonP=(-30, 0, 0),
             stopaL=(0.42, -0.20 + 0.10 * mach, 0.16), stopaP=(-0.44, 0.24 - 0.12 * mach, 0.30), palceL=-20, palceP=-34, ogon=[(20, 10 * mach), (14, 12), (12, 8), (8, -6), (6, -10)])
    p["oczy"] = dict(zamk=0.0, x=0.0, z=0.02, zrenica=0.062)
    p["brwi"] = (0.12, 0.12, -15)
    p["usta"] = 0.85
    p["uchoL"], p["uchoP"] = (6 + 40 * nur, 12 - 26 * nur), (12 + 40 * nur, 18 - 32 * nur)
    if nur > 0:                                                             # łapy wzdłuż ciała, ogon ciągnie się prosto z tyłu
        for n, w in (("ramieL", (-14, 12, 0)), ("ramieP", (-8, 14, 0))):
            p[n] = tuple(a + (c - a) * nur for a, c in zip(p[n], w))
        p["lokiecL"], p["lokiecP"] = p["lokiecL"] * (1 - 0.6 * nur), p["lokiecP"] * (1 - 0.4 * nur)
    og = nur if ogon is None else ogon
    p["ogon"] = [(a + (c - a) * og, d) for (a, d), c in zip(p["ogon"], (nasada, 2, 4, 4, 4))]
    return p


def wstega_lotu(L, S, kl, K, s, tt, latawiec=False):
    """Szalik ciągnie się za kotem, na końcu wisi Blocky trzymający go w pyszczku. `latawiec`: Blocky fruwa nad uchem kota, bo z przodu kot zasłoniłby go całego."""
    B = K["B"]
    kark = B["tulow"].matrix_world @ Vector((0.50, -0.10, 0.92))
    k = rad(LK)
    d = Vector((math.sin(k), -math.cos(k), 0))                             # kierunek lotu
    bok = Vector((math.cos(k), math.sin(k), 0))

    def kr(u):
        if latawiec:
            return kark - d * (1.25 * u) + bok * (1.28 * gl(u, 0, 0.55) + 0.12 * math.sin(u * 6.0 - tt * 3.1) * u) + Vector((0, 0, 0.16 * math.sin(u * 2.2) + 2.65 * u ** 1.8 + 0.12 * math.sin(u * 7.5 - tt * 3.6) * u))
        return kark - d * (2.55 * u) + bok * (0.52 * gl(u, 0, 0.5) + 0.14 * math.sin(u * 6.0 - tt * 3.1) * u) + Vector((0, 0, 0.42 * math.sin(u * 2.2) + 0.13 * math.sin(u * 7.5 - tt * 3.6) * u))
    pocz = Vector((WALKA[0] + 1.36, WALKA[1] - 0.34, 0.42)).lerp(kr(1.0), gl(s, 0.05, 0.34))          # szarpnięcie: Blocky siedzi obok i dopiero rusza za szalikiem
    fala = gl(s, 0.16, 0.42)                                               # napięty szalik przechodzi w falujący płynnie, nie w jednej klatce

    def krz(u):
        q = kark.lerp(pocz, u)
        q.z -= 0.55 * math.sin(math.pi * u) * (1 - gl(s, 0.0, 0.22))
        return q.lerp(kr(u), fala)
    K3.wstega_klatka(L, kl, krz, tuple(bok + Vector((0, 0, 0.4))) if latawiec else (0, 0, 1))
    kon = krz(1.0)
    fal = math.sin(tt * 4.0)
    rk, pc = LK + 10 * fal, 6 * fal + (24 if latawiec else 0)               # latawiec: pyszczek w dół, do kamery
    r = Q(O, rk) @ Q(X, pc)
    K2.slime_poza(S, kl, tuple(kon - r @ Vector((0, -0.60, 0.35))), rk, 0.90 + 0.05 * fal, 9 * fal, pc, usta=(1.25, 0.34), mrug=0.0, patrz=(0.0, 0.010), dl=1.22, oko=1.18, blask=0.35, listek=(-66, 10 * fal), fala=0.5 * math.sin(tt * 6.0), moc=20)


# ------------------------------------------------------------------ 1. lot w zwolnionym tempie
def u1(N, D):
    las3(N, trawa=((-3.4, 3.4, 1.6, 7.6),), gest=150)
    S = K3.straznik(1.0)
    stoi = dict(poz=(*STR, 0), tulow=(21, 4, 0), glowa=(-24, 6, 0), stopaL=KROK)
    reka = palec_do((WALKA[0] + 0.02, WALKA[1] + 0.35, 2.55), (-0.30, -0.62, -0.72), (0.2, 0.55, 0.8))
    straz(S, N, lambda t: dict(stoi, oczy=dict(zamk=0.30, zrenica=0.045, moc=1.0, z=-0.02), brwi=(0.15, 0.1), krysztal=0.85, rekaL=reka, palceL=(0.0, 0.85, 0.95, 1.0, 0.9), oddech=math.sin(t * 0.9)))
    cr = crycket(1.5)
    K3.szalik_schowaj(cr)
    L, sl = K3.wstega(), K2.slime()
    s_ = lambda t: 0.235 + 0.082 * t                                             # zwolnienie dwanaście razy

    def po(kl, t, K):
        bpy.context.view_layer.update()
        wstega_lotu(L, sl, kl, K, s_(t), t, True)
    G.graj(cr, lambda t: poza_lotu(s_(t), t), N, ziarno=1, mrug=(1.62,), po=po, zycie=0.0)
    R.swiatlo("AREA", (-3.2, 1.2, 3.2), (0, 4.2, 2.0), 260, "BFE4FF", 1.6)
    R.swiatlo("AREA", (2.6, 0.8, 0.8), (0, 4.2, 1.8), 95, TURKUS, 1.4)
    R.swiatlo("AREA", (3.2, 2.6, 3.4), (1.7, 6.2, 3.6), 130, "FFE6D2", 0.9)                 # szalik i Blocky nad uchem: czerwień ma być czerwona
    k = rad(LK)
    d = Vector((math.sin(k), -math.cos(k), 0))

    def kam(t):
        h = lot(s_(t))
        c = lot(s_(0.0)).lerp(h, 0.55) + d * (3.75 - 0.10 * t) + Vector((-0.42, 0, -0.62 + 0.05 * t))
        return dict(poz=tuple(c), cel=tuple(h + Vector((0.10, 0.4, 0.90))), ogn=29.5, przysl=1.5, ostrosc=tuple(h + d * 0.55), przechyl=-5 + 2.0 * t, reka=0.10)
    G.kamera(N, kam)


def las3(N, trawa=((-3.5, 3.5, 1.0, 7.5),), gest=240, moc=900, tyl=520, pyl=130, y0=0.35, pyl_od=1.0, pyl_bez=(), **k):
    """Las z pyłkami (od `pyl_od` w głąb: przed twarzą aktora pyłek wygląda jak trzecie oko) i zimnym światłem z góry; zwraca muchomory od najdalszego."""
    GR = K3.las(N, trawa, gest, y0=y0, **k)
    K3.pylki(N, (-4.2, 4.2), (max(pyl_od, y0), 15), (0.2, 6.5), pyl, 0.016, bez=pyl_bez)
    K3.ksiezyc_las(moc, tyl=tyl)
    return GR


# ------------------------------------------------------------------ 2. „Me.” … „A son?”
def u2(N, D):
    zap, me, son = 3.12 - D, LEKTOR["n02a"] + 2.70 - D, T["slime_son"] - D
    M = P.mat()
    brama3(N, M, False, y0=-9.0, x=6.0, gora=8.0, mgla=0.018, swiat=0.09)
    R.swiatlo("AREA", (4.8, -5.4, 6.4), (0, -2.0, 1.4), 135, CHLOD, 1.8)
    R.swiatlo("AREA", (-4.4, -3.4, 5.6), (0, -2.0, 1.6), 92, "8FB2FF", 1.6)
    S = K2.slime()
    SL, CR, CR2 = (-0.56, -2.62), (0.72, -2.42), (0.52, -2.70)                                  # na koniec kot doskakuje, żeby dosięgnąć pyszczka

    def sl(t):
        mo = mowa(t, son, ((0.0, 0.16, 0.7), (0.18, 0.30, 1.0)))
        zg = gl(t, son + 0.32, son + 0.44)
        return dict(poz=(SL[0], SL[1], 0), kier=klucze(t, (0, 24), (me + 0.1, 24), (son - 0.12, 40)), wys=1 + 0.012 * math.sin(t * 3) + 0.05 * mo - 0.10 * zg, blask=(0.75 * gl(t, zap, zap + 0.10) * (1 - 0.6 * imp(t, zap + 0.10, 0.12)) + 0.35 * gl(t, zap + 0.2, zap + 0.6)) * (1 + 0.05 * math.sin(t * 5)),
                    usta=(0.55 + 0.25 * mo, 0.20 + 0.85 * mo), mrug=max(imp(t, 1.5, 0.16), 0.55 * zg), patrz=(0.012 * gl(t, son - 0.3, son), 0.012), listek=(4 * math.sin(t * 2.6), 6 * math.sin(t * 2.1)), moc=74)
    slime_w(S, N, sl)
    cr = crycket(1.35)

    def gra(t):
        w = gl(t, me - 0.18, me + 0.05)                                                        # łapa na pierś: „Me.”
        zz = gl(t, son + 0.15, son + 0.40)                                                     # i zaraz łapa na pyszczek Blocky'ego
        bl = gl(t, son + 0.14, son + 0.38)
        p = klecz(dict(poz=(CR[0] + (CR2[0] - CR[0]) * bl, CR[1] + (CR2[1] - CR[1]) * bl, 0), kier=-34), 0.9)
        p["tulow"] = (12 + 12 * zz, 22 * zz, 0)                                                 # prawy bark do przodu: inaczej łapa nie sięga pyszczka
        p["glowa"] = klucze(t, (0, (-3, -14, 0)), (0.9, (-2, -12, 3)), (me - 0.2, (-3, -10, 2)), (me + 0.15, (-6, 8, 5)), (son - 0.05, (-6, 8, 5)), (son + 0.28, (-6, -38, -3)))
        a, b = Vector((-0.20, -0.72, 0.02)), Vector((-0.10, -0.60, 0.40))
        p["siegP"] = tuple(a.lerp(b, w))
        p["biegunP"] = tuple(Vector((-1.0, 0.2, -0.7)).lerp(Vector((-0.4, -0.8, 0.5)), zz))        # łokieć przed Blockym, nie w nim
        if zz > 0:
            c = Vector(p["siegP"])
            G.dlon_do(p, SC, "P", (SL[0] + 0.34, SL[1] - 0.53, 0.34))                          # tuż przed ustami: twarz slime'a jest obrócona do kota o 40 stopni
            p["siegP"] = tuple(c.lerp(Vector(p["siegP"]), zz) + Vector((0, -0.30, 0.22)) * 4 * zz * (1 - zz))        # łukiem od przodu
            p["dlonP"] = (-30 * zz, 0, 0)
        p["siegL"] = (0.62, -0.60, -0.02)
        p["oczy"] = dict(zamk=klucze(t, (0, 0.10), (me, 0.04), (son + 0.1, 0.0)), x=klucze(t, (0, -0.045), (me - 0.2, -0.045), (me + 0.1, 0.0), (son, 0.0), (son + 0.2, -0.05)), z=-0.03, zrenica=klucze(t, (0, 0.18), (0.6, 0.13), (son, 0.13), (son + 0.12, 0.08)))
        p["brwi"] = klucze(t, (0, (0.05, 0.05, -10)), (me, (0.08, 0.08, -14)), (son + 0.06, (0.08, 0.08, -14)), (son + 0.18, (0.13, 0.13, -12)))
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (16, 10)), (me, (6, 4)), (son + 0.02, (6, 4)), (son + 0.14, (-14, -8)))
        p["usta"] = 0.10 + 0.20 * gl(t, son + 0.1, son + 0.25)
        p["ogon"] = C.OGON_DOL
        return p

    def po(kl, t, K):
        spodnica_dol(K)
    G.graj(cr, gra, N, ziarno=2, mrug=(1.05, 2.2), po=po, zycie=0.6)
    G.kamera(N, lambda t: dict(poz=(-0.20 + 0.05 * t, -7.25 + 0.20 * t, 1.12), cel=(0.07 * gl(t, me - 0.25, me + 0.15), -2.3, 0.80), ogn=39.0, przysl=1.5, ostrosc=klucze(t, (0, (0, -2.95, 1.2)), (son - 0.15, (0.3, -2.95, 1.5)), (son + 0.05, (-0.6, -3.05, 0.6))), reka=0.16))


def spodnica_dol(K):
    pass


# ------------------------------------------------------------------ 3. węzeł szalika
def u3(N, D):
    O2.plan_odwrotny(N)
    CR = (0.10, -2.6)
    S = K2.slime()
    slime_w(S, N, lambda t: dict(poz=(-1.12, -2.05, 0), kier=168, wys=1 + 0.02 * math.sin(t * 5), blask=0.75, usta=(0.6, 0.22), mrug=imp(t, 0.7, 0.16), patrz=(0.010, 0.012), listek=(4 * math.sin(t * 4), 0), moc=60))
    R.swiatlo("AREA", (-2.4, 0.4, 2.6), (0.1, -2.6, 1.8), 95, "CFE2FF", 0.9)
    cr = crycket(1.5)

    def gra(t):
        c = gl(t, 0.30, 0.62)                                                                  # szarpnięcie: węzeł zaciśnięty
        w = gl(t, 0.95, 1.40)
        p = dict(poz=(*CR, 0), kier=176, tulow=(3 - 4 * c, 0, 0), ogon=C.OGON)
        p["glowa"] = klucze(t, (0, (-18, 0, 0)), (0.45, (-16, 0, 0)), (0.95, (2, 0, 0)), (N / KL, (3, 0, 0)))
        for s, zn in (("L", 1), ("P", -1)):
            a = Vector((zn * 0.25, -0.70, 0.52)).lerp(Vector((zn * 0.42, -0.70, 0.56)), c).lerp(Vector((zn * 0.74, -0.24, -0.04)), w)
            p["sieg" + s], p["biegun" + s] = tuple(a), (zn * 1.0, 0.1, -0.7)
            p["dlon" + s] = (-20 * (1 - w), 0, 0)
        p["oczy"] = dict(zamk=klucze(t, (0, 0.36), (0.5, 0.36), (0.9, 0.18), (1.25, 0.24)), dol=klucze(t, (0, 0.16), (0.9, 0.16), (1.25, 0.30)), x=0.0, z=klucze(t, (0, -0.05), (0.6, -0.04), (0.95, 0.0)), zrenica=klucze(t, (0, 0.13), (1.2, 0.095)))
        p["brwi"] = klucze(t, (0, (0.0, 0.0, 6)), (0.7, (0.0, 0.0, 8)), (1.15, (-0.02, -0.02, 32)))                          # postanowienie: skos brwi i dolna powieka
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (8, 6)), (0.9, (-4, -2)))
        p["usta"] = 0.0
        return p
    G.graj(cr, gra, N, ziarno=3, mrug=(0.82,), zycie=0.6, wiatr=0.5)
    G.kamera(N, lambda t: dict(poz=(-0.55, 1.55 - 0.30 * t, klucze(t, (0, 1.15), (0.55, 1.18), (1.15, 1.42))), cel=(0.08, -2.6, klucze(t, (0, 1.52), (0.50, 1.54), (1.10, 1.98))), ogn=52 + 2 * t, przysl=1.3,
                               ostrosc=klucze(t, (0, (0.1, -3.05 + 0.95, 1.55)), (0.6, (0.1, -2.1, 1.55)), (1.05, (0.1, -1.98, 2.1))), reka=0.16))


# ------------------------------------------------------------------ 4. za mała dziura, dwa skubnięcia i dwa kłapnięcia (jedno ustawienie, od strony lasu)
def wrota_gryzione(M):
    """Małe wrota z odcinka 2 i podmiana desek w chwili kłapnięcia: najpierw prawa strona kadru, potem lewa."""
    W = K3.wrota3(M, False, True)
    for o in [W["deska"]] + list(W["deska"].children_recursive):
        o.hide_render = True
        o.location.z -= 50
    st = {}
    for o in list(W["L"].children):
        if o.name.split(".")[0] != "deska":
            continue
        zs = [v.co.z for v in o.data.vertices]
        xl = o.location.x - P.PR
        if xl < -1.9:
            continue
        st.setdefault(0 if xl < -0.93 else 1, []).append((o, K3._deska_zgryz(M, W["L"], xl, o.location.z + max(zs))))
    W["gryz"] = st
    return W


def widac(o, kl, tak):
    o.hide_render = not tak
    o.keyframe_insert("hide_render", frame=kl)


def u4(N, D):
    sk, ch = [q - D for q in T["skub"]], [q - D for q in T["chrup"]]
    M = P.mat()
    P.mur(M, x0=-5.5, x1=5.5, gora=6.2)
    W = wrota_gryzione(M)
    for nr, pary in W["gryz"].items():
        k0 = int(round(ch[nr] * KL)) + 1
        for a, b in pary:
            widac(a, 0, True), widac(a, k0, False)
            for o in [b]:
                widac(o, 0, False), widac(o, k0, True)
    for o in W["L"].children:                                                                     # drzazgi pojawiają się razem ze swoją deską
        if o.name.split(".")[0] == "drzazga":
            k0 = int(round(ch[0 if o.location.x - P.PR < -0.93 else 1] * KL)) + 1
            widac(o, 0, False), widac(o, k0, True)
    K3.podloze(-5, 5, 0.35, 5, ((-2.6, 2.2, 0.80, 2.6),), 300, 0.09)
    P.plac(M, y0=-13, y1=0.5, x0=-6, x1=6)
    P.dom(M, -4.4, -13.5, 14, 5.0, 5.4, 4, 2), P.dom(M, 2.6, -15.0, -8, 5.4, 6.0, 4, 2)
    R.mgla((0, -5, 4.5), (18, 26, 12), 0.016, "A9BBDD", 0.35)
    R.swiat(NOC, 0.42)
    R.swiatlo("AREA", (2.4, 3.0, 2.3), (-0.6, 0.2, 0.7), 125, "A8E8F2", 0.9)
    R.swiatlo("AREA", (-2.6, 2.6, 1.2), (-0.8, 0.0, 0.6), 54, TURKUS, 0.8)
    R.swiatlo("AREA", (-3.4, -5.4, 5.0), (-0.6, -1.0, 0.8), 520, CHLOD, 1.4)
    cr = crycket(1.5)
    S = K2.slime()
    # drgania wrót przy napieraniu i kłapnięciach
    pch = (1.10, 1.58)
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        e = sum(0.5 * imp(t, q, 0.28) * math.sin(t * 90) for q in pch) + sum(1.6 * math.exp(-(t - q) / 0.10) * math.cos((t - q) * 80) for q in ch if t >= q)
        W["L"].rotation_quaternion = Q(O, 0.45 * e)
        F.nagraj(W["L"], kl, loc=False)

    def gra(t):
        wsun = gl(t, 0.0, 0.34)
        nap = sum(imp(t, q, 0.40) for q in pch)
        cof = gl(t, 2.18, 2.42)                                                                    # od pchania do skubania
        nib = sum(imp(t, q - 0.11, 0.22) for q in sk)
        odsun = gl(t, 3.00, 3.45)                                                                  # odsuwa się w bok i patrzy na Blocky'ego
        dal = gl(t, 4.55, 5.00)
        wow = gl(t, ch[0] + 0.05, ch[0] + 0.25)
        x = klucze(t, (0, -0.52), (2.2, -0.50), (2.42, -0.40), (3.0, -0.40), (3.5, 0.25), (4.5, 0.25), (5.0, 0.10))
        y = -1.02 - 0.55 * (1 - wsun) + 0.045 * nap - 0.10 * cof - 0.38 * odsun - 1.14 * dal
        p = dict(poz=(x, y, 0), kier=180 - 10 * odsun, biodra=(0, 0, -0.45 + 0.10 * dal), stopaL=(0.42, 0.30, 0), stopaP=(-0.42, 0.30, 0))
        p["tulow"] = (112 - 14 * cof - 6 * dal, 0, 0)
        g0 = p["tulow"][0]
        ro = klucze(t, (0, 26), (0.9, 28), (2.1, 30), (2.42, 8), (3.0, 6), (3.5, -4))
        p["glowa"] = (g0 - 4 + 7 * nap + 12 * cof * (1 - odsun) - 16 * nib + klucze(t, (3.0, 0), (3.5, 4), (5.0, 8)), klucze(t, (0, 0), (0.5, 5), (0.95, -4), (3.0, 0), (3.5, 24), (4.3, 24), (4.7, 14)), ro)
        p["siegL"], p["siegP"] = tuple(Vector((1.04, -0.42, 0.52)).lerp(Vector((0.40, -0.66, 0.10)), odsun)), (-1.04, -0.42, 0.52)          # odsuwa się: lewa łapa na bruk, żeby Blocky miał miejsce
        p["biegunL"], p["biegunP"] = (1.0, 0.4, 0.2), (-1.0, 0.4, 0.2)
        p["oczy"] = dict(zamk=max(klucze(t, (0, 0.0), (0.9, 0.0), (1.9, 0.10), (2.4, 0.30), (3.1, 0.12)), 0.75 * nap), x=klucze(t, (0, 0), (0.45, 0.05), (0.85, -0.05), (1.1, 0), (3.1, 0), (3.5, 0.055), (4.4, 0.055), (4.8, 0.03)), z=klucze(t, (0, 0), (2.3, 0.02), (3.3, -0.04), (4.6, -0.02)),
                         zrenica=klucze(t, (0, 0.20), (0.7, 0.15), (ch[0], 0.15), (ch[0] + 0.10, 0.060)))
        p["brwi"] = klucze(t, (0, (0.05, 0.05, -4)), (1.0, (0.02, 0.02, 8)), (2.1, (0.0, 0.0, 6)), (3.4, (0.07, 0.0, 0)), (ch[0], (0.07, 0.0, 0)), (ch[0] + 0.12, (0.13, 0.13, -12)))
        p["usta"] = max(0.10 * nap, 0.55 * (gl(t, sk[0] - 0.22, sk[0] - 0.08) * (1 - gl(t, sk[1] + 0.02, sk[1] + 0.12)) - 0.55 * nib), 0.95 * wow)
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (36, 24)), (2.9, (30, 20)), (3.5, (4, 2)), (ch[0], (4, 2)), (ch[0] + 0.10, (-14, -8)))
        p["ogon"] = [(a, b + 14 * math.sin(t * 5 - i * 0.8)) for i, (a, b) in enumerate(C.OGON)]
        return p

    G.graj(cr, gra, N, ziarno=2, mrug=(0.62, 3.75), zycie=0.35)

    def sl(t):
        wj = gl(t, 3.10, 3.60)                                                                       # wjeżdża do kadru od prawej strony dziury
        a = [gl(t, q - 0.42, q - 0.12) * (1 - gl(t, q - 0.10, q + 0.01)) for q in ch]                  # zamach w tył
        g = [gl(t, q - 0.12, q - 0.02) * (1 - gl(t, q + 0.02, q + 0.12)) for q in ch]                   # paszcza szeroko otwarta
        gg, aa = max(g), max(a)
        x = klucze(t, (2.9, -2.10), (3.6, -0.82), (ch[0] - 0.45, -0.82), (ch[0] - 0.08, -1.30), (ch[0] + 0.16, -1.30), (ch[1] - 0.10, -0.55), (ch[1] + 0.16, -0.55), (ch[1] + 0.40, -0.92))
        y = klucze(t, (3.0, -1.05), (3.6, -0.55), (ch[0] - 0.45, -0.55)) - 0.54 * aa + 0.44 * gg - 0.10 * gl(t, ch[1] + 0.15, ch[1] + 0.40)
        zu = gl(t, ch[1] + 0.14, ch[1] + 0.24) * (0.5 + 0.5 * math.sin((t - ch[1]) * 30))                # żuje
        return dict(poz=(x, y, 0.0 + 0.16 * gg), kier=180 - klucze(t, (3.0, 0), (3.6, 26), (4.35, 26), (4.6, 0)), wys=1 - 0.10 * aa + 0.26 * gg + 0.05 * zu, pochyl=10 * gg - 7 * aa, usta=(0.6 + 3.9 * gg + 0.5 * zu, 0.20 + 4.3 * gg + 0.25 * zu),
                    mrug=max(imp(t, 4.02, 0.16), 0.75 * gg), patrz=(klucze(t, (3.5, -0.012), (4.3, -0.012), (4.6, 0.0)), klucze(t, (4.2, 0.0), (4.5, 0.018))), blask=0.42, moc=34, listek=(-20 * gg + 26 * aa + 4 * math.sin(t * 5), 5 * math.sin(t * 3)), fala=0.5 * zu + 0.9 * sum(math.exp(-(t - q) / 0.2) * math.sin((t - q) * 34) for q in ch if t > q))
    slime_w(S, N, sl)
    # okruchy po skubnięciach, wióry po kłapnięciach
    G.pyl(N, sk, (-0.55, -0.25), (0.28, 0.42), (0.74, 0.86), 9, 0.012, "C08A50")
    q0 = np.random.default_rng(4)
    me = [F.siatka("wior", *F.klocek(*r, 0.008, 1), F.m_tekstura("deska_swieza", "deski", 0.7, (1.0, 0.72, 0.46), 1.35, (0.6, 1.0), 0.9, 0.03, roznica=0.0, nasyc=0.8)) for r in ((0.16, 0.05, 0.07), (0.09, 0.04, 0.22), (0.07, 0.06, 0.05), (0.22, 0.05, 0.10))]
    for q, xs in zip(ch, ((-1.75, -1.0), (-0.85, -0.10))):
        for i in range(34):
            o = F.obiekt("wior", me[i % 4], None, (0, 0, -9), None, float(q0.uniform(0.35, 1.0)))
            tor = upadek(q, (q0.uniform(*xs), 0.42, q0.uniform(0.35, 1.15)), (q0.normal(0, 0.9), q0.uniform(0.6, 3.4), q0.uniform(0.4, 3.0)), 0.07, 0.30, tuple(q0.uniform(-900, 900, 3)))
            for kl in range(0, N + 2):
                t = (kl - 1) / KL
                p, r = tor(t)
                o.location = p if t >= q - 0.02 else (p[0], p[1], -9)
                o.rotation_quaternion = Q(X, r[0]) @ Q(O, r[1]) @ Q(Y, r[2])
                F.nagraj(o, kl)
            F.schodkowo(o, "hide_render")
    G.pyl(N, ch, (-1.8, 0.0), (0.35, 0.55), (0.3, 1.2), 90, 0.007, "D8B080", 3.0)

    def kam(t):
        u = gl(t, 3.2, 4.4)
        w = gl(t, ch[1] + 0.05, N / KL)
        return dict(poz=(-0.30 - 0.38 * u, 3.55 + 0.75 * u - 0.55 * w, 0.78 + 0.05 * u), cel=(-0.45 - 0.42 * u, 0.0, 0.66 + 0.08 * u), ogn=50 - 9 * u + 3 * w, przysl=1.6, ostrosc=klucze(t, (0, (-0.5, 0.28, 0.6)), (3.0, (-0.5, 0.2, 0.7)), (3.7, (-0.8, -0.05, 0.6)), (ch[1] + 0.2, (-0.9, -0.05, 0.6)), (N / KL, (-0.6, -0.9, 0.9))), reka=0.10)
    G.kamera(N, kam, [(q, 0.010, 0.06) for q in sk] + [(q, 0.075, 0.12) for q in ch])


# ------------------------------------------------------------------ 5. „I named him Blocky.”
def u5(N, D):
    gw, bek = [q - D for q in T["gwozdzie"]], T["bek"] - D
    M = P.mat()
    brama3(N, M, True, y0=-8.0, x=5.5, gora=7.0, mgla=0.016, swiat=0.28)
    O2.ksiezyc(560, 280)
    R.swiatlo("AREA", (-2.4, -4.6, 1.7), (-0.4, -1.7, 0.5), 62, "FFE3C2", 0.8)
    S = K2.slime()
    SL = (-0.40, -1.80)
    dr = F.obiekt("drzazga_s", F.siatka("drzazga_s", *F.klocek(0.030, 0.026, 0.26, 0.006, 1), F.m_tekstura("deska_swieza", "deski", 0.7, (1.0, 0.72, 0.46), 1.35, (0.6, 1.0), 0.9, 0.03, roznica=0.0, nasyc=0.8)), S["twarz"], (0.13, -0.045, -0.13), (0, 58, 10))
    dr.name = "drzazga_s"

    def sl(t):
        pl = max(imp(t, q - 0.09, 0.20) for q in gw)
        zu = (0.5 + 0.5 * math.sin(t * 34)) * (1 - gl(t, gw[0] - 0.16, gw[0] - 0.06))
        bb = gl(t, bek - 0.10, bek) * (1 - gl(t, bek + 0.14, bek + 0.30))
        dum = gl(t, 1.9, 2.4)
        return dict(poz=(*SL, 0), kier=4 + 5 * math.sin(t * 0.8), wys=1 + 0.07 * pl + 0.05 * zu + 0.10 * bb - 0.06 * gl(t, bek - 0.28, bek - 0.12) * (1 - gl(t, bek - 0.10, bek)) + 0.012 * math.sin(t * 3), przechyl=4 * math.sin(t * 1.1) * dum, pochyl=6 * pl,
                    usta=(0.70 + 0.45 * dum - 0.25 * pl + 0.2 * bb + 0.3 * zu, 0.22 + 0.10 * dum + 0.85 * pl + 0.95 * bb + 0.2 * zu), mrug=max(imp(t, 1.62, 0.16), imp(t, 2.95, 0.15), imp(t, 3.13, 0.15), 0.85 * bb), patrz=(0.0, 0.004),
                    listek=(6 * math.sin(t * 4) - 14 * pl - 20 * bb, 5 * math.sin(t * 3)), fala=0.5 * zu + 0.9 * (math.exp(-(t - bek) / 0.25) * math.sin((t - bek) * 30) if t > bek else 0), blask=0.30, moc=26)
    slime_w(S, N, sl)
    for i, q in enumerate(gw):                                                                          # gwoździe: brzęk, brzęk, brzęk… i czwarty
        g = K2.gwozdz(0.21, 0.9)
        tor = upadek(q - 0.05, (SL[0] + 0.02, SL[1] - 0.52, 0.38), ((-0.9, -0.55, -1.15, 0.75)[i], (-0.75, -1.15, -0.5, -0.95)[i], 1.5), 0.05, 0.40, ((820, 260, 90), (-700, 200, 60), (640, -320, 120), (900, 120, -60))[i])
        for kl in range(0, N + 2):
            t = (kl - 1) / KL
            p, r = tor(t)
            g.location = p if t > q - 0.05 else (p[0], p[1] + 0.55, p[2])
            g.rotation_quaternion = Q(X, r[0]) @ Q(O, r[1]) @ Q(Y, r[2])
            F.nagraj(g, kl)
    cr = crycket(1.2)

    def gra(t):
        k = gl(t, 1.7, 2.4)
        p = klecz(dict(poz=(1.02, -1.35, 0), kier=-62), 1.0)
        p["tulow"], p["glowa"] = (15, 0, 0), klucze(t, (0, (-2, -10, 0)), (1.2, (-2, -10, 0)), (2.0, (-4, -8, 9)), (N / KL, (-4, -8, 11)))
        p["siegL"], p["siegP"] = (0.60, -0.62, -0.02), (-0.60, -0.62, -0.02)
        p["oczy"] = dict(zamk=0.10 + 0.16 * k, x=-0.05, z=-0.05, dol=0.08 + 0.30 * k, zrenica=klucze(t, (0, 0.08), (1.6, 0.13), (2.6, 0.16)))
        p["brwi"] = klucze(t, (0, (0.12, 0.12, -10)), (1.6, (0.09, 0.0, 0)), (2.6, (0.05, 0.05, -6)))
        p["usmiech"] = k
        p["usta"] = 0.5 * (1 - gl(t, 0.5, 1.1))
        p["uchoL"] = p["uchoP"] = (0, 0)
        p["ogon"] = [(a, b + 12 * math.sin(t * 3 - i * 0.8)) for i, (a, b) in enumerate(C.OGON)]
        return p
    G.graj(cr, gra, N, ziarno=2, mrug=(1.4, 3.6), zycie=0.6)
    G.kamera(N, lambda t: dict(poz=(-0.62 + 0.03 * t, -6.4 + 0.62 * gl(t, 1.2, N / KL) * 1.6, 0.92 - 0.06 * gl(t, 1.2, N / KL)), cel=(-0.10 - 0.11 * gl(t, 1.2, N / KL), -1.75, 0.80 - 0.14 * gl(t, 1.2, N / KL)), ogn=44 - 0.9 * gl(t, 1.2, N / KL), przysl=1.3, ostrosc=(-0.40, -2.28, 0.5), reka=0.14))


# ------------------------------------------------------------------ 6. korek z butelki
def u6(N, D):
    ko = T["korek"] - D
    M = P.mat()
    W = tyl_bramy(N, M, True, gest=320, swiat=0.30)
    R.swiatlo("AREA", (-4.2, 5.6, 6.0), (-0.6, 1.6, 0.7), 740, "A6E9F2", 1.7)
    R.swiatlo("AREA", (3.6, 3.4, 1.6), (-0.6, 1.4, 0.7), 135, TURKUS, 1.2)
    R.swiatlo("AREA", (-1.6, -3.6, 3.2), (-0.9, 0.2, 0.6), 260, CHLOD, 1.2)
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        nap = gl(t, 0.30, ko - 0.1) * (1 - odc(t, ko, ko + 0.03))
        W["L"].rotation_quaternion = Q(O, 0.35 * nap * math.sin(t * 47) + 1.4 * (math.exp(-(t - ko) / 0.09) * math.cos((t - ko) * 70) if t > ko else 0))
        F.nagraj(W["L"], kl, loc=False)
    cr = crycket(1.5)
    st = {}

    def gra(t):
        nap = gl(t, 0.35, ko - 0.05) * (1 - odc(t, ko - 0.02, ko + 0.02))
        s = max(0.0, t - ko)
        y = klucze(t, (0, -3.05), (0.32, -2.42), (0.55, -2.26), (0.80, -2.22), (ko - 0.12, -2.08), (ko - 0.02, -2.04))
        y = y + 2.62 * wyj(s, 0, 0.34) + 0.25 * gl(s, 0.25, 0.55)
        z = 0.60 + 0.24 * math.sin(math.pi * odc(s, 0.09, 0.30)) - 0.23 * gl(s, 0.15, 0.30) + 0.05 * math.sin(math.pi * odc(s, 0.27, 0.40))
        gup = gl(s, 0.14, 0.36)
        p = dict(poz=(-0.93 + 0.02 * math.sin(t * 31) * nap, y, z), kier=180 + 5 * math.sin(t * 13) * nap, lezy=88, tulow=(-8 * gup, 0, 6 * math.sin(t * 11) * nap), glowa=(-6 + 78 * gup, 0, 7 * math.sin(t * 15 + 1) * nap))
        p["ramieL"], p["ramieP"] = (20 + 60 * gup, 14 + 30 * gup, 0), (20 + 60 * gup, 14 + 30 * gup, 0)
        p["lokiecL"] = p["lokiecP"] = 20 + 50 * gup
        kop = math.sin(t * 38) * nap
        p["stopaL"], p["stopaP"] = (0.34, 0.20 * kop, 0.10), (-0.34, -0.20 * kop, 0.10)
        p["oczy"] = dict(zamk=klucze(t, (0, 0.8), (ko, 0.8), (ko + 0.16, 0.0)), z=0.0, zrenica=klucze(t, (ko + 0.1, 0.07), (ko + 0.5, 0.17)))
        p["brwi"] = (0.10, 0.10, -8)
        p["usta"] = 0.45 * gl(s, 0.05, 0.2) * (1 - 0.5 * gl(s, 0.35, 0.5))
        u = klucze(t, (0, (0, 0)), (ko, (6 + 6 * math.sin(t * 20), 4)), (ko + 0.05, (52, 20)), (ko + 0.36, (-10, -4)))
        p["uchoL"], p["uchoP"] = u, (u[0] * 0.8, u[1])
        w = gl(s, 0.50, 0.70)                                                                                      # ogon podnosi się dopiero za deskami
        p["ogon"] = [(a + (c - a) * w, d * w) for a, (c, d) in zip((-104, 0, 2, 2, 2), C.OGON)]
        return p
    G.graj(cr, gra, N, ziarno=2, mrug=(), zycie=0.3)
    S = K2.slime()

    def sl(t):
        s = t - ko - 0.20
        u = odc(s, 0, 0.30)
        return dict(poz=(-0.98, klucze(t, (ko, -4.8), (ko + 0.20, -2.1)) + 2.14 * u, 0.02 + 0.20 * 4 * u * (1 - u)), kier=180, wys=1 + 0.2 * math.sin(math.pi * u) - 0.25 * (math.exp(-(s - 0.3) / 0.1) if s > 0.3 else 0), blask=0.8, moc=60, usta=(0.8, 0.4))
    slime_w(S, N, sl)
    G.pyl(N, (ko,), (-1.9, 0.0), (0.4, 0.7), (0.2, 1.2), 70, 0.012, "C8B090")
    G.pyl(N, (ko + 0.27,), (-1.5, -0.4), (1.2, 2.6), (0.05, 0.10), 60, 0.012, "4E7A2A", 3.0)
    G.kamera(N, lambda t: dict(poz=(-0.35 + 0.05 * t, 6.5 + 0.35 * gl(t, ko - 0.05, ko + 0.35), 0.98), cel=(-0.88, 0.8, 0.86 - 0.05 * gl(t, ko, ko + 0.3)), ogn=43, przysl=1.7, ostrosc=klucze(t, (0, (-0.9, 0.9, 0.6)), (ko, (-0.9, 1.0, 0.6)), (ko + 0.30, (-0.9, 2.95, 0.8))), reka=0.20), ((ko, 0.050, 0.10), (ko + 0.27, 0.030, 0.10)))


# ------------------------------------------------------------------ 7. las: „Nobody said it was beautiful.”
def u7(N, D):
    las3(N, trawa=((-4.4, 4.4, -10.5, 8.0),), gest=190, y0=-13.0, moc=1150, tyl=700, pyl=240)
    K3.liany(None, (-3.6, 3.6), -4.0, 7.0, 9.0, 12, 3)
    for i, (x, y) in enumerate(((-2.7, -5.4), (2.6, -6.6), (-2.2, -9.0), (2.9, -3.0), (-3.2, -2.0))):
        K3.paproc((x, y, 0.0), 0.9 + 0.15 * (i % 2), 50 * i)
    K3.grzyb((-1.75, -5.0, 0.0), 0.85, 0.46, "C23A2A", TURKUS, (4, 8), 61, 7, 1.0, 26)
    K3.grzyb((2.05, -7.6, 0.0), 1.15, 0.62, "B3242E", TURKUS, (-4, -8), 62, 8, 1.0, 34)
    R.swiatlo("SPOT", (-1.2, 7.5, 17.0), (0.2, 7.0, 0.0), 26000, "BFF6F4", 0.5, 24, miekko=0.7)      # snop przez korony
    S = K3.straznik(0.25)                                                                            # stoi w głębi jak jeszcze jedno drzewo
    straz(S, 1, lambda t: dict(poz=(-3.0, 18.6, 0), kier=8, oczy=dict(zamk=1.0, moc=0.0), krysztal=0.0))
    cr = crycket(1.0)

    def gra(t):
        k = gl(t, 0.4, 2.0)
        p = dict(poz=(0.10, 2.40, 0), kier=184, ogon=[(a, b + 8 * math.sin(t * 2 - i * 0.7)) for i, (a, b) in enumerate(C.OGON)], tulow=(-3 * k, 6 * math.sin(t * 0.9), 0))
        p["glowa"] = klucze(t, (0, (2, 12, 0)), (1.2, (14, 22, 0)), (2.7, (20, -20, 0)), (4.6, (24, -8, 0)))
        p["ramieL"], p["ramieP"], p["lokiecL"], p["lokiecP"] = (6, 12, 0), (6, 7, 0), 16, 16
        p["uchoL"], p["uchoP"] = klucze(t, (0, (10, 4)), (1.0, (-8, -4))), klucze(t, (0.3, (10, 4)), (1.3, (-8, -4)))
        p["oczy"] = dict(zrenica=0.18)
        return p
    G.graj(cr, gra, N, ziarno=4, zycie=0.8, wiatr=0.6)
    B = K2.slime()
    slime_w(B, N, lambda t: dict(poz=(-1.17, 2.02, 0.10 * abs(math.sin(t * 3.2)) * (1 - gl(t, 1.2, 2.0))), kier=176 + 14 * math.sin(t * 1.1), wys=1 + 0.03 * math.sin(t * 6.4), blask=0.55, moc=40, listek=(5 * math.sin(t * 4), 5 * math.sin(t * 3))))

    def kam(t):
        u = gl(t, 0.15, 4.35)
        return dict(poz=(0.62 - 0.35 * u, -1.35 - 9.6 * u, 1.62 + 1.75 * u), cel=(0.05, 7.0 + 3.0 * u, 2.35 + 1.85 * u), ogn=33 - 4.5 * u, przysl=1.8 + 1.2 * u, ostrosc=klucze(t, (0, (0.1, 1.9, 2.0)), (2.2, (0.1, 2.4, 1.6)), (4.6, (0.1, 5.0, 1.6))), reka=0.10)
    G.kamera(N, kam)


# ------------------------------------------------------------------ 8. siedem świeczek
def u8(N, D):
    M = P.mat()
    tyl_bramy(N, M, True, gest=360, trawa=((-0.6, 3.9, 0.95, 4.9),), plac=False, mgla=0.016)
    R.swiatlo("AREA", (-3.4, 4.6, 5.6), (1.5, 1.2, 0.3), 95, "B5DDF2", 1.4)
    R.swiatlo("SPOT", (-1.0, 4.3, 5.8), (1.45, 1.10, 0.10), 2100, "CDEBF7", 0.35, 34, miekko=0.9)                    # snop na świeczki, trawa przed nimi zostaje ciemna
    z = R.swiatlo("AREA", (0.2, 2.4, 0.9), (0.4, 1.2, 0.3), 16, TURKUS, 0.5)                             # Blocky świeci tuż za kamerą i idzie razem z nią
    c = R.swiatlo("AREA", (4.6, 2.2, 1.4), (1.6, 1.2, 0.3), 26, "FFC58A", 0.7)                            # odrobina ciepła, jak wspomnienie płomieni
    K3.pylki(N, (-0.5, 4.0), (1.0, 1.75), (0.1, 2.4), 46, 0.007, moc=4.0)
    s7 = LEKTOR["n07a"] + 2.12 / TEMPO["n07a"] - D

    def x_(t):
        return klucze(t, (0, 0.10), (s7 + 0.05, 2.30), (s7 + 1.8, 1.62), (N / KL, 1.60))

    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        z.location = (x_(t) - 0.5, 2.5, 0.95)
        F.nagraj(z, kl, rot=False)
    G.kamera(N, lambda t: dict(poz=(x_(t) - 0.46 * (1 - gl(t, s7, s7 + 1.6)), klucze(t, (0, 2.42), (s7, 2.55), (s7 + 1.7, 5.40), (N / KL, 5.65)), klucze(t, (0, 0.40), (s7, 0.52), (s7 + 1.7, 0.98))), cel=(x_(t) + 0.10 - 0.245 * gl(t, s7, s7 + 1.6), 1.2, klucze(t, (0, 0.17), (s7, 0.21), (s7 + 1.7, 0.58))),
                               ogn=klucze(t, (0, 58), (s7, 54), (s7 + 1.7, 32.5)), przysl=klucze(t, (0, 1.2), (s7, 1.3), (s7 + 1.7, 2.2)), ostrosc=(x_(t) + 0.02, 1.24, 0.40), reka=0.10))
    bpy.context.scene.camera.data.clip_start = 0.30                                                              # kamera nisko nad trawą: metr ucinał dół kadru


# ------------------------------------------------------------------ 9–10. twarz przy ostatniej świeczce; korzeń się rusza
CR9 = (SW7[0] - 0.12, SW7[1] + 1.05)


def plan_swiec(N, gest=200, moc=520, **k):
    """Widok od strony bramy (bramy nie widać): świeczki na pierwszym planie, za nimi Crycket i las."""
    GR = las3(N, trawa=((-1.2, 4.6, 0.6, 5.0),), gest=gest, moc=moc, tyl=560, pyl=90, y0=-2.5, pyl_od=3.3, **k)
    S = K3.swieczki()
    K3.latka_na_galezi()
    return GR, S


def u9(N, D):
    GR, sw = plan_swiec(N, 260, 640)
    R.swiatlo("AREA", (0.2, -0.9, 2.4), (*CR9, 1.4), 80, "BFE0FF", 0.9)
    R.swiatlo("AREA", (4.6, 0.6, 1.0), (*CR9, 1.2), 38, "FFC58A", 0.8)
    st = K3.straznik(0.25, korona=False)
    straz(st, 1, lambda t: dict(poz=(0.4, 11.2, 0), kier=0, oczy=dict(zamk=1.0, moc=0.0), krysztal=0.0))
    dot = 1.15
    zm = LEKTOR["n08b"] + 1.94 - D                                                                       # „He'd been lighting them… for me.”
    fm = LEKTOR["n08b"] + 3.20 - D
    cr = crycket(1.6)
    lz = lza(cr, "L")

    def gra(t):
        p = klecz(dict(poz=(*CR9, 0), kier=4), 1.0)
        re = gl(t, 0.25, dot)
        p["tulow"] = (14 + 5 * re, 0, 0)
        p["glowa"] = klucze(t, (0, (-20, 2, 0)), (dot, (-24, 4, 2)), (zm, (-22, 4, 2)), (zm + 0.8, (-8, 2, -5)), (N / KL, (-4, 0, -8)))
        G.dlon_do(p, SC, "L", (SW7[0] + 0.06, SW7[1] + 0.13, 0.42 + 0.25 * (1 - re) + 0.01 * math.sin(t * 9) * gl(t, zm, zm + 1)))
        p["dlonL"] = (24, 0, 0)
        p["siegP"] = (-0.62, -0.62, 0.0)
        ws = gl(t, zm, zm + 1.1)
        p["oczy"] = dict(zamk=klucze(t, (0, 0.30), (zm, 0.28), (zm + 0.7, 0.10), (fm + 0.5, 0.18)), dol=0.08 + 0.26 * gl(t, fm, fm + 0.8), x=0.015, z=klucze(t, (0, -0.06), (zm, -0.06), (zm + 0.8, -0.01)), zrenica=0.14 + 0.06 * ws)
        p["brwi"] = klucze(t, (0, (0.02, 0.02, -8)), (zm, (0.02, 0.02, -8)), (zm + 0.9, (0.085, 0.085, -20)), (N / KL, (0.08, 0.08, -18)))
        p["usmiech"] = 0.55 * gl(t, fm, fm + 0.7)
        p["usta"] = 0.05 + 0.10 * gl(t, zm + 0.2, zm + 0.8) * (1 - gl(t, fm, fm + 0.5))
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (14, 10)), (zm, (14, 10)), (zm + 0.6, (0, 0)), (N / KL, (10, 8)))
        p["ogon"] = C.OGON_DOL
        return p

    def po(kl, t, K):
        lza_klatka(lz, kl, klucze(t, (zm + 0.5, 0.0), (fm + 0.1, 0.25), (N / KL, 0.95)))
    G.graj(cr, gra, N, ziarno=2, mrug=(0.55, zm + 0.55), po=po, zycie=0.6)
    G.kamera(N, lambda t: dict(poz=(CR9[0] - 1.05 + 0.10 * t, -2.45 + 0.16 * t, 0.86 + 0.03 * t), cel=(CR9[0] + klucze(t, (0, 0.20), (1.7, 0.21), (3.1, 0.15), (N / KL, 0.09)), 2.0, 1.30 + 0.02 * t), ogn=46 + 1.0 * t, przysl=1.2, ostrosc=klucze(t, (0, (SW7[0], SW7[1], 0.5)), (0.9, (SW7[0], SW7[1], 0.5)), (1.9, (CR9[0], CR9[1] - 0.62, 1.5))), reka=0.13))


def u10(N, D):
    ur, ko = T["urwana"] - D, T["korzen"] - D
    GR, sw = plan_swiec(N, 240, 620, wolne=((-0.2, 7.2, 2.3, 7.2, 1.2),))
    kl_ = R.swiatlo("AREA", (0.2, -0.9, 2.4), (*CR9, 1.4), 82, "BFE0FF", 0.9)
    k2 = R.swiatlo("AREA", (-2.2, 5.0, 8.0), (1.5, 1.4, 0.2), 480, "A6E9F2", 1.2)
    cien = lambda t: 1 - 0.86 * gl(t, ko + 0.25, ko + 1.15)                                               # nad świeczki wchodzi cień
    G.swiatlo_klatki(kl_, N, lambda t: 82 * cien(t))
    G.swiatlo_klatki(k2, N, lambda t: 480 * cien(t))
    S = K3.straznik(0.7, korona=False)

    def st(t):
        un = gl(t, ko - 0.62, ko - 0.16) * (1 - wej(t, ko - 0.16, ko))
        kr = gl(t, ko - 0.60, ko)
        return dict(poz=(1.05, 7.4, 0), kier=0, tulow=(6 + 5 * kr, 0, 0), oczy=dict(zamk=1.0, moc=0.0), krysztal=0.0, stopaP=(0, 1.9 * (1 - kr), 1.1 * un), biodra=(0.12 * un, 0, 0))
    straz(S, N, st)
    for i, k in enumerate(sw):                                                                              # świeczki podskakują od uderzenia
        p0 = k.location.copy()
        for kl in range(0, N + 2):
            t = (kl - 1) / KL
            s = t - ko - 0.01 * abs(i - 3)
            k.location = p0 + Vector((0, 0, 0.05 * imp(s, 0, 0.16) + 0.018 * imp(s, 0.17, 0.10)))
            k.rotation_quaternion = Q(X, 7 * math.exp(-s / 0.14) * math.sin(s * 42) if s > 0 else 0) @ Q(Y, (5 * math.exp(-s / 0.12) * math.sin(s * 36 + i)) if s > 0 else 0)
            F.nagraj(k, kl)
    cr = crycket(1.4)

    def gra(t):
        p = klecz(dict(poz=(*CR9, 0), kier=4), 1.0)
        z = gl(t, ko + 0.02, ko + 0.21)                                                             # wzdrygnięcie w pięć klatek, nie w dwie
        ob = gl(t, ko + 0.55, ko + 1.25)
        p["tulow"] = (19 - 9 * z, 0, 0)
        p["glowa"] = (klucze(t, (0, -5), (ko, -5), (ko + 0.22, 5), (N / KL, 2)), -38 * ob, -6)
        G.dlon_do(p, SC, "L", Vector((SW7[0] + 0.06, SW7[1] + 0.13, 0.42)).lerp(Vector((SW7[0] + 0.30, SW7[1] + 0.40, 0.95)), z))
        p["siegP"] = (-0.62, -0.62, 0.0)
        p["oczy"] = dict(zamk=0.14 * (1 - z), x=-0.055 * ob, z=0, zrenica=klucze(t, (0, 0.20), (ko, 0.20), (ko + 0.10, 0.055)))
        p["brwi"] = klucze(t, (0, (0.08, 0.08, -18)), (ko, (0.08, 0.08, -18)), (ko + 0.12, (0.13, 0.13, -12)))
        p["usmiech"] = 0.55 * (1 - gl(t, ko - 0.02, ko + 0.08))
        p["usta"] = 0.05 + 0.25 * z
        p["uchoL"], p["uchoP"] = klucze(t, (0, (8, 6)), (ko, (8, 6)), (ko + 0.10, (-16, -8)), (N / KL, (22, 12))), klucze(t, (0, (8, 6)), (ko + 0.04, (8, 6)), (ko + 0.14, (-16, -8)), (N / KL, (26, 14)))
        p["ogon"] = C.OGON_DOL
        return p
    G.graj(cr, gra, N, ziarno=2, mrug=(ko + 0.36,), zycie=0.4)
    G.pyl(N, (ko,), (-0.6, 2.2), (5.0, 7.2), (0.05, 0.25), 90, 0.020, "3A3024", 4.0)
    G.kamera(N, lambda t: dict(poz=(0.72, -1.9 + 0.12 * t, 0.62), cel=(klucze(t, (0, 2.56), (N / KL, 2.04)), 2.4, klucze(t, (0, 0.92), (ko + 0.2, 0.92), (N / KL, 1.32))), ogn=38, przysl=1.4,
                               ostrosc=klucze(t, (0, (1.80, 1.25, 0.4)), (ko + 0.12, (1.80, 1.25, 0.4)), (ko + 0.55, (0.6, 6.4, 0.6)), (N / KL, (0.6, 6.4, 0.6))), reka=0.14), ((ko, 0.060, 0.16),))


# ------------------------------------------------------------------ 11. Strażnik otwiera oczy
def u11(N, D):
    oc = T["oczy"] - D
    las3(N, trawa=((-3.6, 3.6, 1.4, 8.4),), gest=230, moc=560, tyl=900, pyl=130, pyl_bez=(42,))
    K3.liany(None, (-4.5, 4.0), 5.0, 12.0, 11.0, 8, 5)
    R.swiatlo("AREA", (-4.8, 13.0, 8.5), (*STR, 5.0), 820, "7FE9E6", 2.2)                                      # kontra rysuje obrys
    tw = R.swiatlo("AREA", (2.8, 3.6, 5.2), (STR[0], STR[1] - 1, 5.8), 150, "BFE6FF", 1.4)
    G.swiatlo_klatki(tw, N, lambda t: 150 * (0.35 + 0.65 * gl(t, oc - 1.2, oc + 0.3)))
    S = K3.straznik(1.0)

    def st(t):
        k = gl(t, 1.15, 1.75) * (0.85 + 0.15 * math.sin(t * 5)) + 0.25 * imp(t, oc - 0.02, 0.5)
        o = gl(t, oc, oc + 0.13)
        po = gl(t, oc - 0.15, oc + 0.9)
        return dict(poz=(*STR, 0), kier=2, tulow=(7 + 13 * po, 3 * po, 0), glowa=(-4 - 17 * po, 4 * po, 0), oczy=dict(zamk=1 - 0.90 * o + 0.95 * imp(t, oc + 0.62, 0.20), zrenica=klucze(t, (oc, 0.13), (oc + 0.35, 0.030)), moc=1.35 * o, z=-0.015),
                    brwi=(-0.1 * o, 0.15 + 0.75 * gl(t, oc + 0.15, oc + 0.6)), krysztal=1.05 * k, oddech=math.sin(t * 1.5), palceL=0.35 + 0.4 * gl(t, oc, oc + 0.6), palceP=0.35 + 0.4 * gl(t, oc + 0.1, oc + 0.7), broda=(0, 0))
    straz(S, N, st)
    G.pyl(N, (oc, oc + 0.03), (STR[0] - 0.9, STR[0] + 0.9), (STR[1] - 2.0, STR[1] - 1.2), (5.6, 7.0), 60, 0.022, "8A8A84", 6.0)
    li = [F.siatka("s_li", *K3.lisc(0.22, 0.14), m) for m in (S["M"]["lisc"], S["M"]["liscC"])]                      # liście z korony opadają po przebudzeniu
    q = np.random.default_rng(6)
    for i in range(38):
        o = F.obiekt("lisc_s", li[i % 2])
        p, op, a = np.array([STR[0] + q.normal(0, 1.5), STR[1] - q.uniform(0.6, 2.4), q.uniform(6.8, 8.4)]), q.uniform(0, 1.1), q.uniform(0, 6)
        for kl in range(0, N + 2):
            s = max(0.0, (kl - 1) / KL - (oc - 0.9) - op)
            o.location = p + np.array([0.45 * math.sin(s * 2.4 + a), 0.2 * math.cos(s * 1.9 + a), -1.35 * s])
            o.rotation_quaternion = Q(O, 90 * s + a * 57) @ Q(X, 60 + 50 * math.sin(s * 2.4 + a))
            o.scale = (1,) * 3 if s > 0 else (0.001,) * 3
            F.nagraj(o, kl, sk=True)

    def kam(t):
        u = gl(t, 0.10, oc - 0.10)
        v = gl(t, oc - 0.05, N / KL)
        return dict(poz=(0.85 - 0.35 * u, 2.65 + 0.10 * t - 0.35 * v, 0.42 + 0.85 * u), cel=(STR[0] + 0.15 * (1 - u), STR[1] - 0.6, 1.75 + 3.35 * u + 0.25 * v), ogn=29 + 2.6 * v, przysl=1.8, ostrosc=(STR[0], STR[1] - 1.5, 0.6 + 4.6 * u), przechyl=2.5 * (1 - u), reka=0.20)
    G.kamera(N, kam, ((oc, 0.022, 0.35),))


# ------------------------------------------------------------------ 12. „I had a rock. On a stick.”
def u12(N, D):
    M = P.mat()
    tyl_bramy(N, M, True, gest=260, trawa=((-3.0, 3.8, 0.95, 5.0),), mgla=0.020)
    R.swiatlo("AREA", (-1.4, 6.6, 5.4), (0.4, 2.6, 1.6), 210, "66FF93", 2.0)                                       # zielony blask kryształu z góry
    R.swiatlo("AREA", (3.8, 5.4, 3.4), (0.4, 2.6, 1.6), 210, "BFE0FF", 1.4)
    R.swiatlo("AREA", (-3.8, 0.9, 4.6), (0.4, 2.6, 1.8), 300, TURKUS, 1.3)
    CR = (0.42, 2.55)
    cr = crycket(1.5)
    br = K2.bron()
    wy = 0.62                                                                                                       # kiedy broń jest już przed nim

    def drzy(t):                                                                                                    # osiem drgań na sekundę: równo co trzy klatki
        return math.sin(t * 16 * math.pi) * (0.45 + 0.55 * gl(t, wy, wy + 0.5))

    def reka(t):
        """Prawa łapa: zza pleców szerokim łukiem przed siebie."""
        u = gl(t, 0.18, wy)
        a, b, c = Vector((-0.70, 0.38, 0.10)), Vector((-1.34, -0.70, 0.74)), Vector((-0.93, -0.86, 0.46))           # kamień obok twarzy: widać oboje oczu
        return a * (1 - u) ** 2 + b * 2 * u * (1 - u) + c * u * u, u

    def gra(t):
        c, u = reka(t)
        dr_ = drzy(t)
        p = dict(poz=(*CR, 0), kier=176, biodra=(0, 0, -0.07 * u), tulow=(-2 * u, -12 * (1 - u) + 0.8 * dr_, 0), ogon=[(a + 26, b) for a, b in C.OGON])
        p["glowa"] = klucze(t, (0, (15, 0, 0)), (wy, (10, 0, 0)), (1.35, (7, -8, 3)), (1.60, (7, -8, 3)), (N / KL, (10, 0, -3)))
        p["siegP"] = (c.x + 0.008 * dr_, c.y, c.z + 0.012 * dr_)
        p["biegunP"] = (-1.0, 0.1, -0.6)
        p["siegL"] = (0.30 + 0.35 * (1 - u), -0.60 - 0.28 * u, 0.20 + 0.18 * u + 0.012 * dr_)
        p["oczy"] = dict(zamk=0.0, z=klucze(t, (0, 0.065), (1.1, 0.065), (1.3, 0.0), (1.62, 0.0), (1.8, 0.065)), x=klucze(t, (1.1, 0.0), (1.3, -0.055), (1.62, -0.055), (1.8, 0.0)), zrenica=0.062)                       # zerka na kamień i z powrotem w górę
        p["brwi"] = (0.11, 0.11, -17)
        p["usta"] = 0.22 + 0.06 * dr_
        p["uchoL"] = p["uchoP"] = (12, 18)
        p["stopaL"], p["stopaP"] = (0.36, -0.10, 0), (-0.36, 0.12, 0)
        return p

    def po(kl, t, K):
        bpy.context.view_layer.update()
        c, u = reka(t)
        dr_ = drzy(t)
        k = Vector((0.12, 0.80, -0.55)).lerp(Vector((-0.75, 0.0, 0.75)), gl(u, 0.0, 0.55)).lerp(Vector((-0.10 + 0.024 * dr_, -0.20, 0.97)), gl(u, 0.62, 1.0))
        trzymaj(br, K, "P", kl, lok(K, k), 200)
    G.graj(cr, gra, N, ziarno=2, mrug=(1.05,), po=po, zycie=0.4, wiatr=0.4)
    S = K2.slime()
    slime_w(S, N, lambda t: dict(poz=(-0.63, 1.82, 0), kier=klucze(t, (0, 168), (0.7, 168), (1.1, 152), (1.7, 152), (2.0, 174)), wys=1 + 0.02 * math.sin(t * 6), blask=0.45, moc=34, usta=(0.55, 0.20), mrug=imp(t, 1.45, 0.16), patrz=(-0.010, 0.016), listek=(5 * math.sin(t * 5), 0)))
    G.kamera(N, lambda t: dict(poz=(0.89 - 0.05 * t, 7.25 - 0.22 * t, 1.02), cel=(0.49, 2.4, 1.44), ogn=31.2 + 0.7 * t, przysl=1.5, ostrosc=(0.4, 3.2, 1.7), reka=0.22))


# ------------------------------------------------------------------ 13. szarża i bonk
def bieg(t, y0, t0, t1, V=2.55):
    """Bieg krokiem co 0,16 s (jak w ścieżce dźwiękowej)."""
    te = 3.125
    return G.marsz((WALKA[0], y0, 0), 180, V / (2 * te * SC), te, SC, t, t0, t1, 0.0, 1.35)


def bron_w_gorze(t, mach=0.0):
    """Broń nad głową (0) → uderzenie w korzeń (1): punkt łapy i kierunek kija w układzie postaci."""
    a, b = Vector((-1.12, -0.34, 1.22)), Vector((-0.34, -1.02, 0.22))
    m = Vector((-0.80, -1.05, 1.05))
    c = a * (1 - mach) ** 2 + m * 2 * mach * (1 - mach) + b * mach * mach
    k = Vector((-0.27, 0.12, 0.95)).lerp(Vector((-0.10, -0.70, 0.71)), gl(mach, 0, 0.6)).lerp(Vector((0.10, -0.95, -0.07)), gl(mach, 0.45, 1.0))
    return c, k


def u13(N, D):
    kr = T["krzyk"] - D
    las_y = 4.0
    M = P.mat()
    tyl_bramy(N, M, True, gest=190, trawa=((-3.0, 3.8, 0.95, 8.6),), mgla=0.022, gora=13.0)
    R.swiatlo("AREA", (-1.6, 9.0, 5.2), (0.5, 4.0, 1.4), 300, "66FF93", 2.2)
    R.swiatlo("AREA", (3.8, 7.4, 3.2), (0.5, 4.0, 1.6), 330, "CFE6FF", 1.4)
    R.swiatlo("AREA", (-3.6, 1.6, 4.2), (0.5, 3.8, 1.8), 360, TURKUS, 1.3)
    cr = crycket(1.5)
    br = K2.bron()

    def gra(t):
        p = bieg(t, 2.55, 0.10, 9.0)
        dr_ = math.sin(t * 40)
        c, k = bron_w_gorze(t, 0.0)
        p["tulow"] = (16, p["tulow"][1], p["tulow"][2])
        p["glowa"] = (9 + p["glowa"][0], 0, 4 * math.sin(t * 19.6))
        p["siegP"], p["biegunP"] = (c.x, c.y + 0.05 * dr_, c.z + 0.05 * dr_), (-1.0, 0.2, 0.1)
        p["ramieL"], p["lokiecL"] = (62 + 24 * math.sin(t * 19.6), 26, 0), 62
        o = gl(t, kr - 0.06, kr + 0.10)
        p["usta"] = 1.45 * o
        p["oczy"] = dict(zamk=0.24 * o, dol=0.08 + 0.22 * o, zrenica=0.075, z=0.0)                                   # zacięte: obie powieki po trochu; same górne wyglądają na senne
        p["brwi"] = (-0.03 + 0.01 * o, -0.03 + 0.01 * o, 16 + 18 * o)
        p["uchoL"] = p["uchoP"] = (8 * o + 4, 16)
        return p

    def po(kl, t, K):
        bpy.context.view_layer.update()
        c, k = bron_w_gorze(t, 0.0)
        trzymaj(br, K, "P", kl, lok(K, k), 200)
    G.graj(cr, gra, N, ziarno=2, po=po, zycie=0.2, wiatr=-2.6)
    yk = lambda t: 2.55 + 2.55 * max(0.0, t - 0.10)
    S = K2.slime()
    slime_w(S, N, lambda t: dict(poz=(-0.52, yk(t) - 1.25, 0.34 * abs(math.sin(math.pi * t / 0.32))), kier=180, wys=1 + 0.16 * math.sin(2 * math.pi * t / 0.32), blask=0.5, moc=34, usta=(1.2, 1.1), oko=1.1, listek=(-30, 0)))
    G.pyl(N, [0.13 + 0.16 * i for i in range(8)], (0.3, 0.95), (2.6, 5.2), (0.03, 0.06), 10, 0.014, "4E6A2A", 6.0)
    G.kamera(N, lambda t: dict(poz=(0.44 + 0.05 * math.sin(t * 19.6), yk(t) + 3.75 - 0.35 * t, 1.05 + 0.03 * math.sin(t * 39.2)), cel=(0.77, yk(t), 1.66), ogn=24.5, przysl=1.7, ostrosc=(0.6, yk(t) + 0.62, 1.9), przechyl=4, reka=0.45))


def u23(N, D):
    b = T["bonk"] - D
    GR = las3(N, trawa=((-2.6, 3.4, 3.6, 8.4),), gest=260, moc=760, tyl=560, pyl=70, bez=(0,), wolne=((-3.4, 6.7, 0.4, 7.1, 1.6),))
    R.swiatlo("AREA", (-3.6, 3.4, 4.2), (*WALKA, 1.2), 330, "CFE6FF", 1.4)
    R.swiatlo("AREA", (3.6, 7.8, 3.4), (*WALKA, 1.2), 260, TURKUS, 1.4)
    S = K3.straznik(0.6, korona=False)
    straz(S, N, lambda t: dict(poz=(*STR, 0), tulow=(20, 3, 0), glowa=(-21, 4, 0), krysztal=0.95, oczy=dict(moc=1.0), stopaL=KROK))
    cr = crycket(1.5)
    br = K2.bron()

    def gra(t):
        s = t - b
        m = gl(t, b - 0.17, b - 0.005)
        if t < b - 0.24:
            p = bieg(t + 1.30, 2.55, 0.10, 9.0)
            p["poz"] = (WALKA[0], WALKA[1] - 0.70 * (b - 0.24 - t) / 0.16, 0.10 * odc(t, b - 0.40, b - 0.24))
        else:
            hop = 0.34 * math.sin(math.pi * odc(t, b - 0.24, b + 0.02))
            p = dict(poz=(WALKA[0], WALKA[1], hop), kier=180, stopaL=(0.34, -0.16, 0.10 * (s < 0)), stopaP=(-0.34, 0.22, 0.16 * (s < 0)), ogon=C.OGON)
        dr_ = math.exp(-max(0, s) / 0.16) * math.sin(s * 95) if s > 0 else 0
        c, k = bron_w_gorze(t, m)
        p["tulow"] = (14 + 20 * m + 1.5 * dr_, 6 * m, 0)
        p["glowa"] = (14 + 12 * m + 3 * dr_, 2.0 * dr_, 0)
        p["siegP"], p["biegunP"] = (c.x + 0.02 * dr_, c.y, c.z + 0.03 * dr_), (-1.0, 0.2, 0.0)
        p["siegL"] = tuple(Vector((0.62, -0.50, 0.70)).lerp(Vector((0.05, -1.02, 0.10)), m))
        p["usta"] = klucze(t, (0, 1.45), (b, 1.45), (b + 0.14, 0.10))
        p["oczy"] = dict(zamk=klucze(t, (0, 0.24), (b - 0.14, 0.24), (b - 0.03, 1.0), (b + 0.12, 1.0), (b + 0.28, 0.0)), dol=klucze(t, (0, 0.30), (b + 0.12, 0.30), (b + 0.28, 0.08)), zrenica=0.09, z=0.0)
        p["brwi"] = klucze(t, (0, (-0.02, -0.02, 34)), (b + 0.1, (-0.02, -0.02, 34)), (b + 0.3, (0.10, 0.10, -8)))
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (28, 20)), (b + 0.05, (28, 18)), (b + 0.3, (0, 0)))
        return p

    def po(kl, t, K):
        bpy.context.view_layer.update()
        c, k = bron_w_gorze(t, gl(t, b - 0.17, b - 0.005))
        s = t - b
        dr_ = math.exp(-max(0, s) / 0.16) * math.sin(s * 95) if s > 0 else 0
        trzymaj(br, K, "P", kl, lok(K, k + Vector((0.05 * dr_, 0, 0.06 * dr_))), 200)
    G.graj(cr, gra, N, ziarno=2, po=po, zycie=0.2, wiatr=lambda t: -2.6 * (1 - gl(t, b, b + 0.2)))
    G.pyl(N, (b,), (WALKA[0] - 0.25, WALKA[0] + 0.25), (7.0, 7.3), (0.45, 0.6), 34, 0.013, "8A6A44", 6.0)
    G.kamera(N, lambda t: dict(poz=(-3.35, 6.72 + 0.08 * t, 0.84), cel=(0.45, 6.92, 1.14), ogn=31 + 1.5 * t, przysl=1.7, ostrosc=(WALKA[0] - 0.3, 6.8, 1.0), reka=0.22), ((b, 0.055, 0.09),))


# ------------------------------------------------------------------ 14. świerszcz
def zastygly(p, t=0.0):
    """Crycket tuż po uderzeniu: kamień wciąż leży na korzeniu."""
    c, k = bron_w_gorze(0, 1.0)
    p.update(poz=(WALKA[0], WALKA[1], 0), kier=180, stopaL=(0.34, -0.16, 0), stopaP=(-0.34, 0.22, 0), tulow=(34, 6, 0), siegP=tuple(c), biegunP=(-1.0, 0.2, 0.0), siegL=(0.05, -1.02, 0.10), ogon=C.OGON)
    return p, k


def u14(N, D):
    sw, bo = [q - D for q in T["swierszcz"]], T["slime_bonk"] - D
    GR = las3(N, trawa=((-3.0, 4.2, 2.6, 8.6),), gest=230, moc=760, tyl=760, pyl=110, y0=-3.0, pyl_bez=(20, 22, 98), wolne=((4.55, -0.55, 0.4, 6.6, 1.15), (4.55, -0.55, 2.2, 6.2, 0.9)))
    R.swiatlo("AREA", (4.4, 1.6, 4.6), (*WALKA, 1.4), 420, "CFE6FF", 1.6)
    R.swiatlo("AREA", (-4.2, 12.6, 8.0), (*STR, 5.0), 700, "7FE9E6", 2.2)
    R.swiatlo("AREA", (3.4, 3.4, 5.6), (STR[0], STR[1] - 1.0, 5.6), 170, "BFE6FF", 1.4)
    S = K3.straznik(1.0)

    def st(t):
        d = gl(t, sw[0] - 0.05, sw[0] + 0.95)
        return dict(poz=(*STR, 0), kier=0, tulow=(20 + 5 * d, 3 + 5 * d, 0), glowa=(-16 - 28 * d, 4 + 9 * d, 0), oczy=dict(zamk=0.10 + 0.16 * d + 0.88 * imp(t, 1.62, 0.24), zrenica=0.05, moc=1.1, z=-0.02 - 0.02 * d), brwi=(0.18 * d, 0.4 * (1 - d)), krysztal=0.95, oddech=math.sin(t * 1.4), palceL=0.6, palceP=0.6, stopaL=KROK)
    straz(S, N, st)
    cr = crycket(1.4)
    br = K2.bron()

    def gra(t):
        p, k = zastygly({})
        g = gl(t, sw[1] - 0.10, sw[1] + 0.85)
        p["glowa"] = (26 + 20 * g, 6 * g, 0)
        p["oczy"] = dict(zamk=0.0, x=0.0, z=0.05 * g, zrenica=klucze(t, (0, 0.10), (sw[1] + 0.3, 0.10), (sw[1] + 0.9, 0.055)))
        p["brwi"] = (0.10, 0.10, -10 - 6 * g)
        p["usta"] = 0.06
        p["uchoL"], p["uchoP"] = klucze(t, (0, (0, 0)), (sw[0], (-8, 0)), (sw[1] + 0.8, (34, 18))), klucze(t, (0, (0, 0)), (sw[1], (-8, 0)), (sw[1] + 0.9, (30, 18)))
        return p

    def po(kl, t, K):
        bpy.context.view_layer.update()
        trzymaj(br, K, "P", kl, lok(K, bron_w_gorze(0, 1.0)[1]), 200)
    G.graj(cr, gra, N, ziarno=2, mrug=(0.62, 0.86), po=po, zycie=0.25)
    B = K2.slime()

    def sl(t):
        mo = mowa(t, bo, ((0.0, 0.30, 1.0),))
        h = imp(t, bo - 0.06, 0.34)
        return dict(poz=(1.92, 5.95, 0.12 * h), kier=klucze(t, (0, 150), (bo - 0.5, 150), (bo - 0.15, 118)), wys=1 + 0.10 * h + 0.012 * math.sin(t * 3), blask=0.45, moc=34, usta=(0.55 + 0.35 * mo, 0.20 + 1.1 * mo), mrug=max(imp(t, 0.95, 0.16), imp(t, 1.85, 0.16)), patrz=(0.008, 0.012), listek=(4 * math.sin(t * 2.2), 0))
    slime_w(B, N, sl)
    G.kamera(N, lambda t: dict(poz=(4.55, -0.55 + 0.05 * t, 0.92), cel=(0.38, 7.4, 3.30), ogn=30.5 + 0.35 * t, przysl=2.4, ostrosc=(WALKA[0], WALKA[1], 1.4), reka=0.06))


# ------------------------------------------------------------------ 15. jeden palec
CZOLO = Vector((WALKA[0] + 0.02, WALKA[1] + 0.86, 2.36))            # czubek palca, gdy jego bok dotyka futra na czole (skóra czoła: y = WALKA + 0,78)


def u15(N, D):
    pk = T["pik"] - D
    las3(N, trawa=((-2.6, 3.2, 3.8, 8.6),), gest=200, moc=760, tyl=620, pyl=60, bez=(1,), wolne=((4.3, 9.1, 0.6, 6.4, 1.3),))
    R.swiatlo("AREA", (4.2, 4.2, 4.4), (*WALKA, 2.0), 300, "CFE6FF", 1.4)
    R.swiatlo("AREA", (2.2, 9.0, 3.4), (*WALKA, 2.0), 70, "66FF93", 1.2)
    S = K3.straznik(0.7)
    k0, g0 = (-0.30, -0.42, -0.86), (0.25, 0.80, 0.0)

    def st(t):
        u = gl(t, 0.0, pk)
        c = (CZOLO + Vector((0.55, 0.55, 1.25))).lerp(CZOLO, u) + Vector((0, 0, 0.10 * math.sin(math.pi * u)))
        c = c + Vector((0, -0.05, -0.02)) * imp(t, pk - 0.03, 0.20)
        return dict(poz=(*STR, 0), tulow=(25, 8, 0), glowa=(-44, 13, 0), oczy=dict(zamk=0.26, zrenica=0.05, z=-0.04), brwi=(0.18, 0), krysztal=0.95, rekaL=palec_do(c, k0, g0), palceL=(0.02, 0.85, 0.95, 1.0, 0.9), stopaL=KROK)
    straz(S, N, st)
    cr = crycket(1.6)
    br = K2.bron()

    def gra(t):
        p, k = zastygly({})
        z = gl(t, pk - 0.01, pk + 0.03) * (1 - 0.6 * gl(t, pk + 0.05, pk + 0.2))
        p["tulow"] = (20, 4, 0)
        p["glowa"] = (24 + 5 * z, 0, 0)
        p["oczy"] = dict(zamk=max(0.92 * imp(t, pk - 0.05, 0.20), 0.0), x=0.0, z=0.065, zrenica=0.055)
        p["brwi"] = (0.12, 0.12, -14)
        p["usta"] = 0.10 + 0.10 * z
        p["uchoL"] = p["uchoP"] = (36 - 20 * z, 18)
        return p

    def po(kl, t, K):
        bpy.context.view_layer.update()
        trzymaj(br, K, "P", kl, lok(K, bron_w_gorze(0, 1.0)[1]), 200)
    G.graj(cr, gra, N, ziarno=2, po=po, zycie=0.2)
    G.kamera(N, lambda t: dict(poz=(4.25, 9.05 + 0.04 * t, 1.78), cel=(0.62, 6.62, 2.38), ogn=36 + 1.8 * t, przysl=1.5, ostrosc=(WALKA[0] + 0.45, 6.80, 2.2), reka=0.10), ((pk, 0.006, 0.04),))


def u24(N, D):
    """Wystrzał: Crycket maleje w oddali i wpada prosto w dziurę."""
    M = P.mat()
    W = tyl_bramy(N, M, True, gest=230, trawa=((-3.2, 3.8, 0.95, 8.0),), mgla=0.020, swiat=0.24)
    for x, y, r, h, i in ((-6.0, 6.2, 1.5, 17, 0), (6.4, 7.0, 1.6, 17, 1)):
        K3.pien(x, y, r, h, i)
    R.swiatlo("AREA", (-3.8, 7.6, 7.4), (0, 3.4, 1.0), 820, "A6E9F2", 1.8)
    R.swiatlo("AREA", (4.4, 9.6, 3.0), (*WALKA, 1.6), 260, "CFE6FF", 1.4)
    R.swiatlo("AREA", (2.8, 2.0, 2.6), (-0.6, 0.6, 0.7), 120, TURKUS, 1.0)
    S = K3.straznik(0.5)
    k0, g0 = (-0.30, -0.42, -0.86), (0.25, 0.80, 0.0)
    straz(S, N, lambda t: dict(poz=(*STR, 0), tulow=(25, 8, 0), glowa=(-34 + 12 * gl(t, 0.2, 0.9), 8, 0), krysztal=0.95, oczy=dict(zamk=0.1, moc=1.0), stopaL=KROK,
                               rekaL=palec_do(CZOLO + Vector((0, 0.03, 0.02)) + Vector((0.10, 0.18, 0.12)) * gl(t, 0.1, 0.6), k0, g0), palceL=(0.02, 0.85, 0.95, 1.0, 0.9)))
    cr = crycket(1.3)
    K3.szalik_schowaj(cr)
    L, sl = K3.wstega(), K2.slime()

    V = (DZ - Vector((*WALKA, DZ.z))) / 1.08
    wys = lambda s: lot(min(s, 1.08)).z + (0.64 - lot(min(s, 1.08)).z) * gl(s, 0.40, 0.88)                             # łuk kończy się przed wrotami, dalej równo nad ziemią

    def po(kl, t, K):
        w, r = gl(t, 0.62, 0.92), K["B"]["root"]                                                                   # kot jest płynny: spłaszcza się, żeby zmieścić się pod deskami
        r.scale = (SC * (1 + 0.03 * w), SC * (1 - 0.24 * w), SC * (1 + 0.12 * w))
        F.nagraj(r, kl, loc=False, rot=False, sk=True)
        bpy.context.view_layer.update()
        wstega_lotu(L, sl, kl, K, t, t * 4)

    def gra(t):                                                                                                    # przez dziurę na wprost: skręt do prania dopiero po drugiej stronie (ujęcie 16)
        s = max(0.0, t)
        h = lot(s) if s <= 1.08 else DZ + V * (s - 1.08)
        h.z = wys(s)
        nur, spad = gl(s, 0.55, 0.85), math.degrees(math.atan2(wys(s - 0.02) - wys(s + 0.02), 0.04 * V.length))
        return poza_lotu(s, t * 4, 80 + 10 * nur + 0.7 * spad * gl(s, 0.30, 0.50), h=h, nur=nur)
    G.graj(cr, gra, N, ziarno=1, po=po, zycie=0.0)
    G.pyl(N, (0.0,), (WALKA[0] - 0.6, WALKA[0] + 0.6), (WALKA[1] - 0.6, WALKA[1] + 0.5), (0.05, 0.5), 130, 0.020, "6A7A44", 3.5)
    q = np.random.default_rng(12)
    me = [F.siatka("s_li", *K3.lisc(0.20, 0.13), m) for m in (S["M"]["lisc"], S["M"]["liscC"])]
    for i in range(70):                                                                                            # podmuch rozrzuca liście i trawę na boki
        o = F.obiekt("lisc_w", me[i % 2])
        a = q.uniform(0, 6.283)
        v = np.array([math.cos(a) * q.uniform(1.5, 5), math.sin(a) * q.uniform(1.5, 4) - 2.0, q.uniform(1.0, 4.5)])
        p, ob = np.array([WALKA[0], WALKA[1], 0.4]) + v * 0.05, q.normal(0, 500, 3)
        for kl in range(0, N + 2):
            s = max(0.0, (kl - 1) / KL)
            o.location = p + v * s * (1 - 0.25 * min(1, s)) + np.array([0, 0, -2.4 * s * s])
            o.rotation_quaternion = Q(X, ob[0] * s) @ Q(O, ob[1] * s)
            F.nagraj(o, kl)
    prz = 1.02
    G.pyl(N, (prz,), (-1.8, 0.0), (0.4, 0.8), (0.1, 1.2), 60, 0.012, "C8B090")
    G.kamera(N, lambda t: dict(poz=(2.05 - 0.25 * t, 9.9 - 0.5 * t, 2.55 - 0.35 * t), cel=(0.10 - 0.75 * gl(t, 0, 1.0), 4.0 - 3.0 * gl(t, 0, 1.0), 1.65 - 0.85 * gl(t, 0, 1.0)), ogn=33 + 7 * gl(t, 0.1, 1.1), przysl=2.0, ostrosc=tuple(lot(min(t, 1.05))), reka=0.25), ((0.0, 0.11, 0.16), (prz, 0.03, 0.08)))


# ------------------------------------------------------------------ 16. pranie babci


def u16(N, D):
    la, pl, kl0 = T["pranie"] - D, T["plask"] - D, T["klamerka"] - D
    M = P.mat()
    W = brama3(N, M, True, y0=-10.5, x=6.5, gora=8.6, mgla=0.015, swiat=0.34, domy=((6.6, -5.0, -60, 5.0, 5.2, 4.0, 2),))
    O2.ksiezyc(700, 340)
    R.swiatlo("AREA", (-2.8, -7.4, 3.0), (-0.6, -3.4, 0.8), 130, "D6E4FF", 1.0)
    Pr = K3.pranie(STERTA)
    lin = K3.sznur_z_praniem(-3.6, 3.0, -2.35, 3.05, ((2.0, 1.3, 1),))
    for kl in range(0, N + 2):
        K3.pranie_klatka(Pr, kl, (kl - 1) / KL, la, 1.0)
    cr = crycket(1.4)
    K3.szalik_schowaj(cr)
    s0 = 52.70 - T["wystrzal"]
    kl2 = math.degrees(math.atan2(STERTA[0] - 0.50 - DZ.x, DZ.y - STERTA[1] - 0.20))                                   # z dziury prosto w pranie

    def gra(t):
        if t < la:                                                                                                  # ostatnie klatki lotu: tył kota jest jeszcze w dziurze, głowa podnosi się dopiero za deskami
            n = 1 - gl(t, 0.02, 0.17)
            return poza_lotu(s0 + t, t * 4, 80 - 4 * n, kl2, nur=n, ogon=1 - gl(t, 0.20, 0.36), nasada=-104)
        s = t - la
        p = dict(poz=(STERTA[0] - 0.42, STERTA[1] + 0.02, -1.72 - 0.22 * math.exp(-s / 0.10) * math.cos(s * 22)), kier=196, glowa=(6, 0, 13), tulow=(0, 0, 0))
        p["oczy"] = dict(zamk=1.0)
        dr_ = 34 * math.exp(-s / 0.22) * math.sin(s * 26)
        st = klucze(t, (la, 60), (la + 0.45, 60), (la + 0.62, -6), (kl0 - 0.35, -6), (kl0 + 0.05, 14), (kl0 + 0.2, 4))
        p["uchoP"], p["uchoL"] = (st + dr_, 2), (96, 40)
        return p
    G.graj(cr, gra, N, ziarno=2, zycie=0.0)
    B = K2.slime()
    Z0, hop = Vector((-0.62, -3.45, 0.0)), 0.52                                                                     # hop = odbicie od bruku tuż za dziurą

    def sl(t):
        q = t - pl
        if q < 0:
            u = odc(t, hop, pl)
            y = 1.75 - 4.16 * t                                                                                      # przez środek dziury, zanim zacznie się obracać
            z = 0.08 + 0.06 * (1 - t / hop) if t < hop else 0.08 * (1 - u) + 0.78 * 4 * u * (1 - u)                       # odbija się od leżącej deski, nie przez nią
            return dict(poz=(-0.93 + 0.31 * u, y, z), kier=360 * gl(u, 0.0, 1.0) - 6, wys=0.92 + 0.16 * gl(t, hop, hop + 0.10) - 0.24 * imp(t, hop - 0.05, 0.12), pochyl=20 * math.sin(u * 6.283), usta=(0.8, 0.9), oko=1.12, blask=0.4, moc=30, listek=(-100 + 140 * gl(t, hop, hop + 0.16), 0))   # listek położony po sobie, bo stojący zahaczyłby o górną krawędź dziury
        return dict(poz=tuple(Z0), kier=-6, wys=1 - 0.62 * math.exp(-q / 0.17) * math.cos(q * 20), fala=1.2 * math.exp(-q / 0.25) * math.sin(q * 34), usta=(0.7, 0.22), mrug=max(0.9 * (1 - gl(q, 0.18, 0.30)), imp(t, kl0 + 0.12, 0.16)), patrz=(-0.012, 0.010), blask=0.4, moc=30, listek=(26 * math.exp(-q / 0.3) * math.cos(q * 17), 0))
    slime_w(B, N, sl)
    k = K3.klamerka()
    # klamerka: ze sznura na czubek sterty, potem hop na bruk przed nią (stuk dokładnie w dźwięku)
    pkt = [(kl0 - 0.66, lin(0.66), 0.0), (kl0 - 0.26, Vector((0.78, -3.35, 1.28)), 0.20), (kl0, Vector((0.36, -4.72, 0.05)), 0.0), (kl0 + 0.17, Vector((0.30, -4.95, 0.05)), 0.09), (kl0 + 0.27, Vector((0.28, -5.02, 0.05)), 0.02)]

    def tor(t):
        if t <= pkt[0][0]:
            return pkt[0][1], (0, 0, 0)
        for (a, p, _), (b, q, luk) in zip(pkt, pkt[1:]):
            if t < b:
                u = (t - a) / (b - a)
                w = p.lerp(q, u)
                w.z = p.z + (q.z - p.z) * (u * u if luk == 0.0 or a == pkt[0][0] else u) + 4 * luk * u * (1 - u) * (a != pkt[0][0])
                return w, tuple(v * (t - pkt[0][0]) for v in (760, 300, 130))
        return pkt[-1][1], tuple(v * (pkt[-1][0] - pkt[0][0]) for v in (760, 300, 130))
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        p, r = tor(t)
        k.location, k.rotation_quaternion = p, Q(X, r[0]) @ Q(O, r[1]) @ Q(Y, r[2])
        F.nagraj(k, kl)
    G.pyl(N, (la,), (STERTA[0] - 1.2, STERTA[0] + 1.2), (-4.4, -2.8), (0.05, 0.9), 70, 0.008, "E6E2D8", 1.8)
    G.kamera(N, lambda t: dict(poz=(0.16 + 0.03 * t, -10.6 + 0.9 * gl(t, la + 0.1, N / KL), 1.36), cel=(0.46 - 0.30 * gl(t, la + 0.2, pl + 0.1), -3.0, 1.10 - 0.18 * gl(t, la, la + 0.7)), ogn=40 + 2.0 * gl(t, la, N / KL), przysl=1.7, ostrosc=(STERTA[0], STERTA[1] - 0.6, 0.8), reka=0.18), ((la, 0.050, 0.12), (pl, 0.020, 0.08)))


# ------------------------------------------------------------------ 17–18. rozmowa z okiem
CR17 = (STERTA[0] - 0.58, STERTA[1] + 0.22)


def plan_oka(N, y0=-9.0, moc=430, sterta=True, okna=True):
    M = P.mat()
    W = brama3(N, M, True, y0=y0, x=6.0, gora=8.0, mgla=0.016, swiat=0.26)
    for o in W["wneka"]:
        o.location.y += 1.4
    R.swiatlo("AREA", (4.8, -5.4, 6.4), (0, -0.8, 1.5), moc, CHLOD, 1.8)
    R.swiatlo("AREA", (-4.4, -3.4, 5.6), (0, -1.6, 1.4), 200, "8FB2FF", 1.6)
    R.swiatlo("AREA", (-2.9, -2.1, 1.5), (-0.93, 0.6, 0.6), 34, "D6E8FF", 0.7)                                          # żeby kamień wokół oka nie był czernią
    E = K3.oko_w_dziurze()
    if sterta:
        K3.pranie(STERTA)
    return M, W, E


def skarpeta_na_glowie(cr):
    """Skarpeta babci na czubku głowy, z piętą zwisającą nad czołem."""
    sk = F.pusty("skarpeta_g", cr["B"]["glowa"], (0.10, -0.02, 1.50))
    sk.rotation_quaternion = Q(Y, 24) @ Q(O, 30)
    pas = ("C8404E", "F2E8DA")
    for j in range(8):
        a = rad(80) * gl(j / 7, 0.4, 0.8)
        v, f = F.superel((0.15, 0.07, 0.075), 2.4, 8)
        F.obiekt("skarpeta", F.siatka("skarpeta", v, f, F.m_gladki("sk" + pas[j % 2], pas[j % 2], 0.9, puch=0.4)), sk, (0.0, -0.34 + 0.095 * j, 0.03 * math.sin(j) + 0.05 - 0.10 * abs(j / 7 - 0.4)), (12 * (j - 3), 0, 0))


def _brew_mowy(t, D, kto):
    st, sy = kto
    return mowa(t, st - D, sy)


S1 = slowa("s1", (0.0, 0.5, 0.7), (0.42, 0.55, 1.0), (1.2, 0.9, 1.0), (2.35, 0.4, 0.7), (2.9, 0.3, 0.5), (3.30, 0.34, 0.9), (3.66, 0.32, 0.8), (4.0, 0.45, 1.0))
S2 = slowa("s2", (0.0, 0.30, 0.7), (0.36, 0.36, 1.0), (0.74, 0.55, 0.8))
S3 = slowa("s3", (0.0, 0.2, 0.6), (0.2, 0.2, 0.6), (0.42, 0.30, 1.0), (0.74, 0.5, 0.8), (1.3, 0.4, 0.6), (1.74, 0.4, 0.8), (2.82, 0.26, 0.6), (3.08, 0.2, 0.6), (3.30, 0.46, 0.9), (3.80, 0.8, 1.0))
S7 = slowa("s7", (0.0, 0.24, 0.8), (0.26, 0.60, 1.0), (1.48, 0.5, 1.0), (2.32, 0.22, 0.7), (2.52, 0.3, 0.8))
N10 = slowa("n10b", (0.0, 0.20, 0.6), (0.24, 0.32, 0.8), (0.66, 0.40, 0.4), (1.44, 0.14, 0.6), (1.58, 0.18, 0.8), (1.77, 0.16, 0.5), (1.95, 0.26, 0.6), (2.24, 0.24, 1.0))
BAB = slowa("babciab", (0.0, 0.20, 0.7), (0.24, 0.30, 0.7), (0.62, 0.70, 0.9), (1.58, 0.42, 1.0))
TATA = (LEKTOR["ojcieca"], [(0.0, 0.16, 0.8), (0.16, 0.26, 1.0), (0.42, 0.24, 0.7)])


def u17(N, D):
    ot = 0.10
    M, W, E = plan_oka(N)
    cr = crycket(1.2)
    K3.szalik_schowaj(cr)

    def oko(t):
        o = gl(t, ot, ot + 0.26)
        m = _brew_mowy(t, D, S1)
        mr = 0.95 * (imp(t, 1.72, 0.22) + imp(t, 3.55, 0.20))
        return dict(zamk=max(1 - 0.90 * o, mr) + 0.06 * m, dol=0.05 + 0.05 * m, x=klucze(t, (0, 0.05), (0.6, 0.055), (1.9, 0.055), (2.3, 0.03), (3.2, 0.06)), z=-0.03, zrenica=klucze(t, (ot, 0.11), (ot + 0.5, 0.045), (2.2, 0.06), (3.3, 0.034)) + 0.012 * m, moc=1.0 * o, brew=0.55 * m, gniew=0.55 * gl(t, 2.9, 3.4), przes=(0, 0.05 * (1 - o), 0.012 * math.sin(t * 1.6)))
    for kl in range(-2, N + 3):
        K3.oko_d_klatka(E, kl, **oko((kl - 1) / KL))

    def gra(t):
        w = gl(t, 0.32, 0.72)                                                                                          # głowa wyskakuje z prania i odwraca się ku dziurze
        p = dict(poz=(CR17[0], CR17[1], -1.30 + 0.62 * w - 0.03 * math.exp(-max(0, t - 0.72) / 0.2) * math.sin(t * 30)), kier=198, tulow=(4, 0, 0))
        p["glowa"] = klucze(t, (0, (0, 40, 18)), (0.72, (6, 34, 8)), (1.05, (4, 2, 0)), (2.4, (3, 0, -4)), (3.4, (7, 0, 0)))
        p["ramieL"], p["ramieP"], p["lokiecL"], p["lokiecP"] = (-6, 24, 0), (-6, 24, 0), 40, 40
        p["uchoL"], p["uchoP"] = klucze(t, (0, (60, 20)), (0.9, (-12, -6)), (3.3, (24, 14))), klucze(t, (0, (60, 20)), (1.0, (-12, -6)), (3.4, (30, 16)))
        p["oczy"] = dict(zrenica=0.07)
        p["brwi"] = (0.1, 0.1, -10)
        return p
    G.graj(cr, gra, N, ziarno=2, zycie=0.6)
    skarpeta_na_glowie(cr)
    B = K2.slime()
    slime_w(B, N, lambda t: dict(poz=(-2.05, -2.30, 0), kier=klucze(t, (0, 60), (0.5, 60), (0.9, 150)), wys=1 + 0.015 * math.sin(t * 3), usta=(0.6, 0.20), blask=0.38, moc=26, mrug=imp(t, 2.0, 0.16), listek=(4 * math.sin(t * 3), 0)))
    G.kamera(N, lambda t: dict(poz=(0.20 - 0.05 * t, -7.9 + 0.20 * t, 1.64 - 0.03 * t), cel=(0.16, -0.2, 0.94), ogn=36.5 + 1.9 * t, przysl=1.4, ostrosc=klucze(t, (0, (-0.9, 0.3, 0.7)), (0.3, (-0.9, 0.3, 0.7)), (0.6, (0.7, -3.7, 1.4)), (1.0, (0.7, -3.7, 1.4)), (1.5, (-0.9, 0.4, 0.7))), reka=0.14))


def u25(N, D):
    m = TATA[0] - D
    M, W, E = plan_oka(N)
    for kl in range(-2, N + 3):
        t = (kl - 1) / KL
        K3.oko_d_klatka(E, kl, zamk=0.10, x=-0.04, z=-0.03, zrenica=klucze(t, (m, 0.045), (m + 0.3, 0.075)), brew=0.5 * gl(t, m, m + 0.3))
    SL = (-0.80, -4.10)
    B = K2.slime()

    def sl(t):
        mo = mow(t, D, TATA)
        z = O2.zapal(t, m - 0.22) if t < m + 0.75 else O2.zapal(t, m - 0.22) * (1 - 0.6 * gl(t, m + 0.75, N / KL))
        return dict(poz=(*SL, 0), kier=8 + 4 * gl(t, m - 0.2, m), wys=1 - 0.03 * mo + 0.012 * math.sin(t * 2.2), blask=0.30 + 0.85 * z + 0.25 * mo, moc=60, usta=(0.75 + 0.35 * mo, 0.22 + 1.45 * mo), mrug=klucze(t, (0, 0.35), (m - 0.15, 0.10), (m, 0.0), (m + 0.95, 0.0)) + 0.9 * imp(t, m + 0.85, 0.18), oko=1.0 + 0.05 * gl(t, m - 0.2, m), listek=(3 * math.sin(t * 2), 0), fala=0.18 * math.sin(t * 21) * mo)
    slime_w(B, N, sl)
    cr = crycket(1.2)
    K3.szalik_schowaj(cr)

    def gra(t):
        p = dict(poz=(CR17[0], CR17[1], -0.68), kier=-62, tulow=(6, 0, 0), ramieL=(-6, 24, 0), ramieP=(-6, 24, 0), lokiecL=40, lokiecP=40)
        p["glowa"] = klucze(t, (0, (4, 34, 0)), (m - 0.1, (4, 34, 0)), (m + 0.25, (-9, 8, 5)))
        p["oczy"] = dict(zamk=0.0, x=klucze(t, (m, 0.0), (m + 0.2, -0.04)), z=-0.04, zrenica=klucze(t, (m, 0.08), (m + 0.3, 0.17)))
        p["brwi"] = klucze(t, (m, (0.06, 0.06, -8)), (m + 0.3, (0.11, 0.11, -18)))
        p["usta"] = 0.10 + 0.14 * gl(t, m, m + 0.3)
        p["uchoL"] = p["uchoP"] = klucze(t, (m - 0.05, (20, 10)), (m + 0.1, (-12, -6)))
        return p
    G.graj(cr, gra, N, ziarno=2, mrug=(1.0,), zycie=0.5)
    skarpeta_na_glowie(cr)
    G.kamera(N, lambda t: dict(poz=(-0.34 + 0.03 * t, -7.80 + 0.32 * t, 2.02 - 0.05 * t), cel=(-0.30, -3.0, 0.64), ogn=33 + 1.4 * t, przysl=1.4, ostrosc=(SL[0], SL[1] - 0.5, 0.5), reka=0.12))


def plan_oka_blisko(N, moc=300):
    """Samo oko w dziurze z bliska."""
    M = P.mat()
    W = brama3(N, M, True, y0=-5.0, x=4.5, gora=6.0, mgla=0.012, swiat=0.24)
    for o in W["wneka"]:
        o.location.y += 1.4
    R.swiatlo("AREA", (3.6, -4.2, 4.0), (-0.9, 0.4, 0.7), moc, CHLOD, 1.4)
    R.swiatlo("AREA", (-3.0, -2.4, 1.5), (-0.93, 0.6, 0.6), 44, "D6E8FF", 0.8)
    return K3.oko_w_dziurze()


def u26(N, D):
    E = plan_oka_blisko(N)

    def oko(t):
        m = _brew_mowy(t, D, S2)
        mr = imp(t, 1.62, 0.34)
        return dict(zamk=max(klucze(t, (0, 0.10), (0.10, 0.44), (0.62, 0.40), (1.55, 0.42)), 0.98 * mr), dol=0.16, x=klucze(t, (0, -0.045), (0.35, -0.045), (0.60, 0.030), (1.35, 0.030), (1.75, -0.02)), z=klucze(t, (0, -0.03), (0.6, 0.0)), zrenica=0.055 + 0.010 * m, moc=1.0,
                    brew=klucze(t, (0, 0.0), (0.45, -0.1), (0.62, 0.75), (1.3, 0.75), (1.7, 0.1)) + 0.15 * m, przes=(0, 0, 0.010 * m))
    for kl in range(-2, N + 3):
        K3.oko_d_klatka(E, kl, **oko((kl - 1) / KL))
    G.kamera(N, lambda t: dict(poz=(-0.42, -3.45 + 0.10 * t, 0.86), cel=(-0.92, 0.4, 0.70), ogn=49 + 1.0 * t, przysl=1.8, ostrosc=(-0.93, 0.45, 0.62), reka=0.08))


def twarz_do_oka(N, D, gra, mrug=(), po=None, kam=None, zie=46):
    """Crycket z bliska, widziany od strony dziury: za nim plac we mgle, na twarzy zielony blask oka."""
    O2.plan_odwrotny(N)
    R.swiatlo("AREA", (-0.95, -0.35, 0.75), (0.0, -2.6, 1.7), zie, ZIELEN, 1.1)
    R.swiatlo("AREA", (2.2, -0.6, 2.9), (0.0, -2.6, 1.8), 48, "D6E6FF", 0.8)
    cr = crycket(1.6)
    G.graj(cr, gra, N, ziarno=2, mrug=mrug, po=po(cr) if po else None, zycie=0.6)
    G.kamera(N, kam)
    return cr


def u18(N, D):
    st = N10[0] - D
    kon = st + 2.44

    def gra(t):
        mo = mow(t, D, N10)
        p = dict(poz=(0.05, -2.75 + 0.18 * gl(t, 0.2, 2.2), 0), kier=184, tulow=(5, 0, 0), ogon=C.OGON_DOL)
        p["glowa"] = klucze(t, (0, (-8, 0, 0)), (0.5, (-3, 3, 2)), (st + 1.5, (-4, 0, 5)), (kon, (-8, -2, 7)), (N / KL, (-10, -2, 7)))
        p["glowa"] = (p["glowa"][0] + 1.6 * mo, p["glowa"][1], p["glowa"][2])
        p["siegL"], p["siegP"] = (0.22, -0.56, 0.30), (-0.20, -0.58, 0.36)                                                       # łapy przy szaliku
        p["oczy"] = dict(zamk=klucze(t, (0, 0.10), (kon - 0.2, 0.10), (kon + 0.3, 0.22)), dol=0.08 + 0.18 * gl(t, st + 1.4, kon), x=0.02, z=klucze(t, (0, -0.02), (kon, -0.02), (kon + 0.3, -0.05)), zrenica=0.17 + 0.02 * gl(t, st + 1.4, kon))
        p["brwi"] = klucze(t, (0, (0.05, 0.05, -10)), (st + 0.5, (0.07, 0.07, -16)), (kon, (0.085, 0.085, -22)))
        p["usta"] = 0.04 + 0.72 * mo
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (6, 4)), (st + 1.4, (18, 12)), (kon, (26, 16)))
        return p
    twarz_do_oka(N, D, gra, (0.12, kon + 0.10), None, lambda t: dict(poz=(-0.62 + 0.04 * t, 1.35 - 0.16 * t, 1.42), cel=(0.05 + 0.08 * gl(t, 0.6, 2.7), -2.7, 1.80), ogn=50 + 1.4 * t, przysl=1.2, ostrosc=(0.05, -2.08, 1.95), reka=0.13))


def u27(N, D):
    E = plan_oka_blisko(N, 240)

    def oko(t):
        m = _brew_mowy(t, D, S3)
        d = gl(t, 0.0, 1.0)
        return dict(zamk=max(klucze(t, (0, 0.22), (1.2, 0.14), (2.55, 0.30), (3.0, 0.16)) + 0.05 * m, 0.96 * imp(t, 2.22, 0.30)), dol=0.10 + 0.06 * d, x=klucze(t, (0, 0.045), (1.2, 0.050), (2.3, 0.050), (2.8, 0.055)), z=-0.035, zrenica=0.055 + 0.055 * d + 0.008 * m, moc=0.92, brew=0.35 + 0.4 * m, gniew=0.0, przes=(0, 0, 0.008 * m))
    for kl in range(-2, N + 3):
        K3.oko_d_klatka(E, kl, **oko((kl - 1) / KL))
    G.kamera(N, lambda t: dict(poz=(-0.55 + 0.05 * t, -3.10 + 0.20 * t, 0.82), cel=(-0.92, 0.4, 0.68), ogn=50 + 2.2 * t, przysl=1.6, ostrosc=(-0.93, 0.45, 0.62), reka=0.08))


def u28(N, D):
    yo = S3[0] + 3.80 / TEMPO["s3"] - D

    def gra(t):
        w = gl(t, yo - 0.05, yo + 0.55)
        p = dict(poz=(0.05, -2.57, 0), kier=184, tulow=(5 - 3 * w, 0, 0), ogon=C.OGON_DOL)
        p["glowa"] = (-10 + 8 * w, -2, 7 - 6 * w)
        p["siegL"], p["siegP"] = (0.22, -0.56, 0.30), (-0.20, -0.58, 0.36)
        p["oczy"] = dict(zamk=0.18 * (1 - w), dol=0.24, x=0.02, z=-0.05 + 0.04 * w, zrenica=klucze(t, (0, 0.18), (yo, 0.18), (yo + 0.35, 0.215)))
        p["brwi"] = klucze(t, (0, (0.085, 0.085, -22)), (yo, (0.085, 0.085, -22)), (yo + 0.4, (0.115, 0.115, -20)))
        p["usta"] = 0.05 + 0.18 * w
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (26, 16)), (yo, (26, 16)), (yo + 0.35, (0, 0)))
        return p

    def po(K):
        lz = lza(K, "P")
        return lambda kl, t, K_: lza_klatka(lz, kl, klucze(t, (0.05, 0.0), (0.45, 0.25), (N / KL, 0.95)))
    twarz_do_oka(N, D, gra, (), po, lambda t: dict(poz=(-0.52, 0.72 - 0.24 * t, 1.62), cel=(0.10 + 0.045 * gl(t, yo - 0.05, yo + 0.55), -2.55, 1.86), ogn=45.5 + 0.8 * t, przysl=1.1, ostrosc=(0.05, -1.98, 1.95), reka=0.12), 40)


# ------------------------------------------------------------------ 19. światła gasną
def u19(N, D):
    ga = [q - D for q in T["gasnie"]]
    GR = las3(N, trawa=((-3.4, 3.4, 1.0, 6.5),), gest=170, moc=300, tyl=360, pyl=120, y0=-3.0, pyl_bez=(32, 85))
    # od najdalszych: trzy uderzenia ciemności, czwarte tuż za plecami
    gr = sorted(GR, key=lambda g: -g["poz"].y)
    for g in gr:
        y = g["poz"].y
        t0 = ga[0] if y > 22 else ga[1] if y > 14 else ga[2] if y > 9.3 else ga[3]
        t0 += 0.10 * ((g["poz"].x * 7.3) % 1.0)
        for kl in range(0, N + 2):
            t = (kl - 1) / KL
            u = 1 - gl(t, t0, t0 + 0.10) * (1 - 0.55 * imp(t, t0 + 0.10, 0.12))
            K3.grzyb_klatka(g, kl, max(0.0, u))
    tyl = R.swiatlo("AREA", (0.5, 17.0, 7.0), (-0.6, 4.0, 3.0), 900, TURKUS, 3.0)                                                  # poświata lasu gaśnie razem z nimi
    G.swiatlo_klatki(tyl, N, lambda t: 900 * (1 - 0.35 * gl(t, ga[0], ga[0] + 0.12) - 0.30 * gl(t, ga[1], ga[1] + 0.12) - 0.22 * gl(t, ga[2], ga[2] + 0.12) - 0.13 * gl(t, ga[3], ga[3] + 0.12)))
    R.swiatlo("AREA", (2.6, 0.6, 2.2), (-0.7, 4.0, 3.2), 92, "BFE0FF", 1.2)
    S = K3.straznik(1.0, nogi=False)

    def st(t):
        ob = gl(t, ga[0] + 0.12, ga[0] + 0.62) * (1 - gl(t, ga[2] + 0.12, ga[2] + 0.50))                                              # ogląda się przez ramię
        wr = gl(t, ga[2] + 0.12, ga[2] + 0.55)
        m = _brew_mowy(t, D, S7)
        dr_ = math.sin(t * 39) * 0.28 * gl(t, ga[2], ga[2] + 0.4)
        zd = 1.0 * imp(t, ga[3] + 0.02, 0.5)
        return dict(poz=(-0.75, 4.75 - 0.35 * wr, -2.55), kier=0, tulow=(30 + 5 * wr, 10 * ob + dr_, 0), glowa=(-10 + 4 * ob - 6 * wr, 58 * ob + dr_, -4 * wr), oczy=dict(zamk=klucze(t, (0, 0.14), (ga[0], 0.14), (ga[0] + 0.12, 0.0)) + 0.92 * imp(t, ga[2] + 0.34, 0.18), x=0.05 * ob, z=-0.02 * wr, zrenica=klucze(t, (0, 0.08), (ga[0], 0.08), (ga[0] + 0.2, 0.030), (ga[3], 0.030), (ga[3] + 0.1, 0.016)), moc=1.25),
                    brwi=(0.55 * gl(t, ga[0], ga[0] + 0.2) + 0.30 * m + 0.2 * zd, 0.0), krysztal=0.95 - 0.25 * gl(t, ga[3], ga[3] + 0.3) * (0.6 + 0.4 * math.sin(t * 31)), sila=20, oddech=math.sin(t * 4.2) * (0.5 + wr), broda=(-6 * m, 2 * dr_), palceL=0.5, palceP=0.5)
    straz(S, N, st)

    def kam(t):
        w = gl(t, ga[2] + 0.02, ga[2] + 0.62)                                                                                         # „He knows. Run.”: kamera wraca na twarz, oboje oczu w kadrze
        return dict(poz=(0.35 - 0.04 * t - 0.27 * w, -1.05 + 0.10 * t, 1.55 + 0.02 * t), cel=(-0.80 - 0.86 * w, 5.0, 3.10 - 0.06 * w), ogn=31.5 + 0.9 * t - 1.2 * w, przysl=1.9,
                    ostrosc=klucze(t, (0, (-0.75, 2.3, 2.85)), (ga[0] + 0.1, (-0.75, 2.3, 2.85)), (ga[0] + 0.4, (-0.75, 8.0, 3.0)), (ga[2] + 0.1, (-0.75, 8.0, 3.0)), (ga[2] + 0.45, (-0.80, 1.85, 2.5))), reka=0.30)
    G.kamera(N, kam, [(q, 0.012, 0.10) for q in ga[:4]])


def u29(N, D):
    """Z placu: plecy Strażnika zasuwają dziurę i gaśnie ostatnie światło."""
    ci = T["gasnie"][4] - D
    M = P.mat()
    W = brama3(N, M, True, y0=-8.0, x=5.5, gora=7.0, mgla=0.018, swiat=0.13)
    for o in W["wneka"]:
        o.location.y += 2.6
    R.swiatlo("AREA", (4.8, -5.4, 6.4), (0, -0.8, 1.5), 170, CHLOD, 1.8)
    s = R.swiatlo("AREA", (-0.95, 3.4, 1.3), (-0.9, -1.5, 0.3), 0, "58FFC0", 1.4)                                                    # resztka blasku lasu
    zas = lambda t: gl(t, 0.02, ci - 0.03)
    R.swiatlo("AREA", (3.4, -1.2, 3.8), (0.62, -3.4, 1.6), 190, CHLOD, 1.2)                                                             # obrys kota
    G.swiatlo_klatki(s, N, lambda t: 420 * (1 - 0.9 * zas(t)) * (1 - gl(t, ci - 0.05, ci + 0.02)))
    SM = K3.materialy()
    pl = F.pusty("plecy", None, (0, 0, 0))
    q = np.random.default_rng(3)
    for i in range(26):                                                                                                               # ściana z głazów i mchu
        v, f = K3.glaz((0.42 + q.uniform(-0.06, 0.12), 0.36, 0.34 + q.uniform(-0.05, 0.08)), 3.2, 44, 900 + i, 0.12)
        K3._gladz(F.obiekt("plecy_k", F.siatka("plecy_k", v, f, SM["kamien" if i % 4 else "ciemny"]), pl, (-1.0 + (i % 5) * 0.62 + q.uniform(-0.05, 0.05), 0.10 * (i % 2), 0.10 + (i // 5) * 0.52 + q.uniform(-0.04, 0.04)), tuple(q.uniform(-9, 9, 3))), 0.05)
    K3.mech("plecy_m", pl, (0.1, -0.25, 1.05), (0.7, 0.18, 0.13), None, 0.12, 1800)
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        pl.location = (-1.15 + 2.9 * (1 - zas(t)), 1.02, -0.05 + 0.05 * math.sin(t * 40) * (1 - zas(t)))
        F.nagraj(pl, kl, rot=False)
    G.pyl(N, (0.12, 0.30), (-1.8, 0.0), (0.2, 0.6), (0.9, 1.2), 40, 0.012, "8A8A80")
    cr = crycket(0.9)
    G.graj(cr, lambda t: dict(poz=(0.62, -3.35 - 0.30 * t, 0), kier=188, tulow=(-4, 0, 0), glowa=(-2, 0, 0), ogon=C.OGON_DOL, uchoL=(24, 14), uchoP=(24, 14), siegL=(0.62, -0.42, 0.30), siegP=(-0.62, -0.42, 0.30), oczy=dict(zrenica=0.06)), N, ziarno=2, zycie=0.4)
    G.kamera(N, lambda t: dict(poz=(0.10, -7.6 + 0.12 * t, 1.42), cel=(-0.45, -0.2, 0.98), ogn=42, przysl=1.5, ostrosc=(-0.9, 0.3, 0.6), reka=0.35), ((0.0, 0.020, 0.3),))


# ------------------------------------------------------------------ 20. babcia i druty
def u20(N, D):
    ka, sz, tb = T["kapcie"] - D, T["szing"] - D, T["tabl_babcia"] - D
    M = P.mat()
    P.plac(M, y0=-19, y1=0.6, x0=-7.5, x1=7.5)
    for d in ((-3.9, -15.0, 14, 5.0, 5.4, 4, 2), (4.4, -16.5, -12, 5.4, 6.0, 4, 2)):
        P.dom(M, *d)
    R.mgla((0, -9, 5), (24, 28, 12), 0.018, "A9BBDD", 0.4)
    R.swiat(NOC, 0.22)
    R.swiatlo("AREA", (-3.8, -8.6, 7.0), (0, -3.4, 2.6), 900, CHLOD, 1.6)                                                                 # księżyc za babcią
    R.swiatlo("AREA", (3.6, -8.0, 5.0), (0, -3.4, 2.4), 420, "8FB2FF", 1.4)
    tw = R.swiatlo("AREA", (-2.2, 0.8, 3.4), (0, -3.4, 2.5), 120, "CFE0FF", 1.0)
    G.swiatlo_klatki(tw, N, lambda t: 70 + 60 * gl(t, ka, ka + 0.7) + 160 * imp(t, sz - 0.02, 0.34))
    BA = (0.10, -3.90)
    TYL, SIAD = -2.12, -1.86                                                                                                                # ogon dotyka kapci; po odbiciu siada kawałek dalej, poza zasięgiem jej łap
    OG_ST = [(-50, 40), (10, 22), (18, 18), (24, 14), (18, 10)]                                                                             # ogon podwinięty na bok, nigdy w suknię
    OG_SI = [(-8, 62), (4, 22), (4, 18), (6, 14), (8, 10)]
    bb = O2.babcia(1.3)
    K3.kapcie(bb)
    dr = [K3.drut(0, True), K3.drut(1, True)]
    for o in [o for d in dr for o in d.children if o.name.startswith("drutM_o")]:
        o.location.z -= 0.24                                                                                                                # oczka tuż nad łapą: skrzyżowanie to goła stal
    nit = K3.nitka_zwis()

    def gb(t):
        w = gl(t, sz - 0.30, sz - 0.02)                                                                                                     # druty z boków do skrzyżowania
        dg = 0.03 * math.exp(-max(0, t - sz) / 0.10) * math.sin(t * 90) if t > sz else 0
        mo = mow(t, D, BAB)
        p = dict(poz=(*BA, 0), kier=180, tulow=(3 + 3 * w, 0, 0), ogon=C.OGON)
        luk = Vector((0, -0.34 * math.sin(math.pi * w), 0))                                                                                    # łukiem przed sobą, żeby nie przejść przez chustę
        p["siegL"] = tuple(Vector((0.92, -0.30, 0.34)).lerp(Vector((0.36 + dg, -0.98, 0.80)), w) + luk)
        p["siegP"] = tuple(Vector((-0.92, -0.30, 0.34)).lerp(Vector((-0.36 + dg, -0.90, 0.80)), w) + luk)
        p["biegunL"], p["biegunP"] = (1.0, 0.0, -0.5), (-1.0, 0.0, -0.5)
        p["glowa"] = (klucze(t, (0, 2), (sz, 0), (sz + 0.5, -4), (N / KL, -5)) + 1.4 * mo, 0, klucze(t, (0, 0), (sz + 0.6, 0), (N / KL, 2)))
        p["oczy"] = dict(zamk=klucze(t, (0, 0.30), (sz - 0.1, 0.34), (sz + 0.15, 0.20), (N / KL, 0.26)), x=0.0, z=0.0, zrenica=0.085)
        p["brwi"] = (-0.07, -0.07, 17)
        p["usta"] = 0.03 + 0.62 * mo
        p["uchoL"] = p["uchoP"] = (12, 6)
        return p

    def pb(kl, t, K):
        bpy.context.view_layer.update()
        w = gl(t, sz - 0.30, sz - 0.02)
        dg = math.exp(-max(0, t - sz) / 0.12) * math.sin(t * 95) if t > sz else 0
        kon = []
        for d, s, zn in zip(dr, "LP", (1, -1)):
            k = Vector((zn * 0.30, -0.30, 0.90)).lerp(Vector((-zn * 0.80 + 0.03 * dg, -0.16, 0.55)), w)                                       # ostrza krzyżują się pod pyszczkiem i biegną pod okularami; czubki za policzkami, nigdy na oczach
            trzymaj(d, K, s, kl, lok(K, k), 0)
            kon.append(d.matrix_basis @ Vector((0, 0, 0.20)))
        K3.nitka_zwis_klatka(nit, kl, kon[0], kon[1], 0.42, t * 2)
    G.graj(bb, gb, N, ziarno=5, mrug=(0.6,), po=pb, zycie=0.7, wiatr=0.8)
    cr = crycket(1.5)

    def gra(t):
        s = t - ka
        cof = min(1.0, t / ka)
        w = gl(s, 0.02, 0.26)                                                                                                                # bęc na kuper, plecami o suknię
        y = -1.66 + (TYL + 1.66) * cof + (SIAD - TYL) * w
        p = dict(poz=(0.10, y, 0), kier=180, ogon=[(a + (c - a) * w, b + (d - b) * w) for (a, b), (c, d) in zip(OG_ST, OG_SI)])
        kL, kP = gl(cof, 0.0, 0.62), gl(cof, 0.38, 1.0)                                                                                          # dwa kroki do tyłu: jedna stopa stoi, druga idzie
        p["stopaL"] = (0.32, (TYL + 1.66) * (cof - kL) / 0.8 * (1 - w) - 0.55 * w, 0.10 * math.sin(math.pi * kL) * (1 - w) + 0.02 * w)
        p["stopaP"] = (-0.32, (TYL + 1.66) * (cof - kP) / 0.8 * (1 - w) - 0.55 * w, 0.10 * math.sin(math.pi * kP) * (1 - w) + 0.02 * w)
        p["palceL"], p["palceP"] = 40 * w, 40 * w
        nur = gl(t, sz + 0.05, sz + 0.75)                                                                                                       # chowa się coraz niżej, w kadrze rządzi babcia
        p["biodra"] = (0, 0.05 * w, -0.52 * w + 0.05 * imp(s, 0.24, 0.16) - 0.63 * nur)
        p["tulow"] = (-6 + 18 * w, 0, 0)                                                                                                       # skulony do przodu: głowa nie sięga chusty ani łap babci
        up = gl(s, 0.38, 0.80)
        p["glowa"] = (klucze(t, (0, -4), (ka, -4), (ka + 0.10, 6), (ka + 0.3, 12)) + 10 * up, klucze(t, (0, -10), (0.3, 8), (ka, 0)), 0)
        p["siegL"] = tuple(Vector((0.60, -0.55, 0.36)).lerp(Vector((0.72, -0.20, -0.08)), w))
        p["siegP"] = tuple(Vector((-0.60, -0.55, 0.36)).lerp(Vector((-0.72, -0.20, -0.08)), w))
        p["oczy"] = dict(zamk=0.9 * imp(t, ka - 0.02, 0.18), z=0.075 * up, zrenica=klucze(t, (0, 0.06), (ka + 0.4, 0.06), (ka + 0.9, 0.17), (N / KL, 0.19)))
        p["brwi"] = (0.11, 0.11, -14)
        p["usta"] = klucze(t, (0, 0.20), (ka, 0.45), (ka + 0.3, 0.20), (sz + 0.1, 0.55), (N / KL, 0.40))
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (30, 18)), (ka, (30, 18)), (ka + 0.15, (-12, -8)), (sz, (8, 6)), (sz + 0.6, (46, 26)))
        return p
    G.graj(cr, gra, N, ziarno=2, mrug=(1.62, 2.9), zycie=0.5)

    def kam(t):
        u = gl(t, ka + 0.02, sz + 0.16)                                                                                                         # odsłonięcie babci: rusza razem ze zderzeniem, bez pośpiechu
        v = gl(t, sz + 0.2, N / KL)
        return dict(poz=(-0.42 + 0.26 * u + 0.10 * v, 2.85 - 1.30 * u - 0.05 * t - 0.40 * v, 0.72 + 1.90 * u), cel=(0.08, -2.7 - 0.9 * u, 1.30 + 1.08 * u + 0.04 * v), ogn=41 + 5.0 * u + 3.0 * v, przysl=1.6, ostrosc=klucze(t, (0, (0.1, -1.25, 1.9)), (ka + 0.2, (0.1, -1.55, 1.5)), (sz - 0.05, (0.1, -2.95, 2.5)), (N / KL, (0.1, -2.95, 2.5))), reka=0.18)
    G.kamera(N, kam, ((ka, 0.030, 0.08), (sz, 0.028, 0.10)))


# ------------------------------------------------------------------ uruchomienie
def zakres(nr):
    """(nazwa, początek w filmie, liczba klatek, przesunięcie numerów, katalog ujęcia)."""
    if nr in CZESCI:
        kn, od, do = CZESCI[nr]
        uj = UJECIA[kn - 1]
        a, b = int(round(od * KL)), int(round(do * KL))
        return "%s (%d)" % (uj[3], nr), od, b - a, a - int(round(uj[1] * KL)), kn
    _, od, do, nazwa = UJECIA[nr - 1]
    return nazwa, od, int(round(do * KL)) - int(round(od * KL)), 0, nr


KOLEJNOSC = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 23, 14, 15, 24, 16, 17, 25, 26, 18, 27, 28, 19, 29, 20]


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
