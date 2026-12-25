# -*- coding: utf-8 -*-
"""Krótki film „NOT Mittens”: Crycket odpowiada na komentarz, Blocky go nie słucha, a z dziury odzywa się głos (czasyk1.py).

    python -B swiat/serial_film/blender.py odcinekk1.py <ujecie> <katalog> [--klatki 1,20] [--rozm 810x1440] [--probki 48] [--gest 1.0]

Dwa ustawienia: Crycket przed bramą z dziurą nad ramieniem (1, 3, 5, 7, 8) i Blocky widziany oczami Crycketa (2, 4, 6).
Noc po odcinku 2: deska leży na bruku, dziura jest jeszcze mała."""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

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
import rezyser as R  # noqa: E402
from czasyk1 import LEKTOR, T, UJECIA  # noqa: E402
from film import gl, imp, klucze, odc, szum  # noqa: E402
from odcinek2 import crycket, mowa, nies_latarnie  # noqa: E402

F.SZKIC = float(opcja("--gest", "1.0"))
KL = R.KL
NOC, CHLOD, CIEPLO = "16233F", "9FBEFF", "FFB870"
CR = (0.905, -2.60)                                # Crycket po prawej stronie kadru: nad jego ramieniem widać dziurę
DZIURA = (P.DZ[0], 0.15, 0.45)
# sylaby (początek, długość, siła), zmierzone na obwiedni gotowych kwestii
SYL = {"n1a": ((0.02, 0.20, 0.7), (0.22, 0.36, 0.8), (0.86, 0.16, 0.5), (1.00, 0.36, 1.0), (1.52, 0.20, 0.7), (1.76, 0.26, 0.7)),
       "n2a": ((0.0, 0.26, 0.8), (0.32, 0.18, 0.6)), "n3a": ((0.0, 0.36, 0.7), (0.40, 0.18, 0.4), (0.84, 0.26, 0.8)),
       "n4b": ((0.02, 0.12, 0.6), (0.15, 0.13, 0.5), (0.30, 0.12, 0.4), (0.46, 0.28, 0.7), (1.04, 0.16, 0.8), (1.24, 0.16, 0.6), (1.44, 0.14, 0.5), (1.64, 0.32, 0.9)),
       "m1": ((0.14, 0.18, 1.0), (0.32, 0.36, 0.9)), "m2": ((0.13, 0.18, 1.0), (0.31, 0.34, 0.9)), "m3": ((0.14, 0.20, 0.8), (0.38, 0.34, 0.8))}


def mow(t, D, q):
    return mowa(t, LEKTOR[q] - D, SYL[q])


# ------------------------------------------------------------------ Crycket przed bramą
def kadr(wys, zs, dx, D=5.5, zc=3.3, **k):
    """Kamera od strony placu: `wys` = wysokość kadru na głębokości Crycketa, `zs` = jego środek, `dx` = o ile Crycket stoi na prawo od osi."""
    x = CR[0] - dx
    return dict(poz=(x, CR[1] - D, zc), cel=(x, CR[1], zs), ogn=36 * math.hypot(D, zc - zs) / wys, **k)


def brama(N, gra, kam, drzy=lambda t: 1.0, mrug=(), gest=1.3, ziarno=2):
    M = P.mat()
    O2.brama2(N, M, y0=-9.0, x=6.5, gora=9.0, mgla=0.016, swiat=0.28, lezy=True)
    R.swiatlo("AREA", (4.8, -5.4, 6.4), (CR[0], CR[1], 1.8), 380, CHLOD, 1.8)                    # księżyc z prawej
    R.swiatlo("AREA", (-3.4, -0.9, 5.2), (CR[0], CR[1], 2.2), 330, CHLOD, 1.3)                   # kontra z tyłu: rysuje uszy na tle bramy
    R.swiatlo("AREA", (-1.4, -7.4, 3.4), (CR[0], CR[1], 1.9), 60, "D6E6FF", 1.4)                 # miękkie wypełnienie twarzy
    cr = crycket(gest)
    la, pl, sw = Z.latarnia(None, (0, 0, 0), 0.80, 150)
    Z.migotaj([pl], sw, 0, N, 150, 1.0, None, 6)
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        sw.data.energy = 150 * drzy(t) * (1 + 0.14 * szum(t, 37, 3.3))
        sw.data.keyframe_insert("energy", frame=kl)

    def po(kl, t, K):
        bpy.context.view_layer.update()
        nies_latarnie(la, K, "L", kl, t, 0.5)

    def g(t):
        p = dict(poz=(*CR, 0), kier=0, tulow=(3, 0, 0), ogon=C.OGON, siegL=(0.70, -0.60, 0.26))
        p.update(gra(t))
        return p
    G.graj(cr, g, N, ziarno=ziarno, mrug=mrug, po=po, zycie=0.6, wiatr=0.4)
    G.kamera(N, kam)
    return cr


def u1(N, D):
    sw = T["swierszcz"] - D

    def gra(t):
        mo = mow(t, D, "n1a")
        nie = gl(t, 1.06, 1.22) * (1 - gl(t, 1.55, 1.95))                                          # „NOT”: głowa do przodu i dwa krótkie „nie”
        b = gl(t, sw + 0.02, sw + 0.20)                                                             # świerszcz: oczy w bok, jedna brew w górę
        return dict(tulow=(3 + 5 * nie, 0, 0), glowa=(8 - 3 * nie + 1.2 * mo, 7 * nie * math.sin((t - 1.10) * 17), 0),
                    oczy=dict(zamk=klucze(t, (0, 0.30), (1.02, 0.30), (1.18, 0.12), (1.7, 0.30)) - 0.10 * b, dol=0.14, x=-0.050 * b, z=0.035 - 0.01 * b, zrenica=0.115),
                    brwi=klucze(t, (0, (-0.03, -0.03, 14)), (1.0, (-0.03, -0.03, 14)), (1.16, (-0.06, -0.06, 20)), (sw + 0.02, (-0.03, -0.03, 14)), (sw + 0.20, (0.06, -0.03, 4))),
                    usta=0.04 + 0.70 * mo, uchoL=klucze(t, (0, (12, 30)), (sw, (12, 30)), (sw + 0.10, (-6, 4))), uchoP=(12, 30))
    brama(N, gra, lambda t: kadr(4.35 - 0.06 * t, 2.25 - 0.03 * t, 0.20, przysl=1.0, ostrosc=(CR[0], CR[1] - 0.6, 2.1), reka=0.14), mrug=(0.62,))


def u3(N, D):
    def gra(t):
        mo = mow(t, D, "n2a")
        u = gl(t, 0.62, 0.84)                                                                       # powiedział, więc wraca oczami do nas: „widzicie?”
        g = klucze(t, (0, (-12, 22, 0)), (0.10, (-9, 22, 0)), (0.20, (-15, 22, 0)), (0.62, (-13, 21, 0)), (0.86, (5, 5, 5)))
        return dict(glowa=(g[0] + 1.0 * mo, g[1], g[2]), oczy=dict(zamk=0.24 + 0.10 * u, dol=0.14, x=0.050 * (1 - gl(t, 0.56, 0.70)), z=-0.045 + 0.070 * gl(t, 0.56, 0.70), zrenica=0.115),
                    brwi=klucze(t, (0, (-0.02, -0.02, 6)), (0.62, (-0.02, -0.02, 6)), (0.84, (0.055, 0.055, -6))), usta=0.04 + 0.55 * mo, uchoL=(8, 22), uchoP=(8, 22))
    brama(N, gra, lambda t: kadr(3.35, 2.04, -0.04, 4.6, 2.75, przysl=1.0, ostrosc=(CR[0], CR[1] - 0.6, 2.1), reka=0.12), mrug=(0.34,))


def u5(N, D):
    s = LEKTOR["n3a"] - D

    def gra(t):
        mo = mow(t, D, "n3a")
        dr = (0.5 + 0.5 * mo) * gl(t, 0.05, 0.25)
        return dict(tulow=(5, 0, 0), glowa=(-7 + 0.7 * dr * math.sin(t * 71), 14, -5 + 0.6 * dr * math.sin(t * 63 + 1)),
                    oczy=dict(zamk=0.30 + 0.34 * (imp(t, 0.04, 0.12) + imp(t, 0.17, 0.12) + imp(t, s + 0.62, 0.12)), dol=0.24, x=0.045, z=-0.040, zrenica=0.085),
                    brwi=(-0.065, -0.065, 20), usta=0.10 + 0.26 * mo, usmiech=0.55, uchoL=(18, 40), uchoP=(18, 40))
    brama(N, gra, lambda t: kadr(2.45 - 0.12 * t, 2.04, -0.07, 4.6, 2.55, przysl=1.1, ostrosc=(CR[0], CR[1] - 0.62, 2.1), reka=0.10), gest=1.7)


def u7(N, D):
    g0 = T["glab"] - D
    tw, dz = (CR[0], CR[1] - 0.6, 2.1), DZIURA

    def gra(t):
        st = gl(t, g0 + 0.02, g0 + 0.12)                                                             # uszy w górę, źrenice jak szpilki; głowy nie odwraca do dziury ani na chwilę
        ob = gl(t, g0 + 0.55, g0 + 1.35)
        kl_ = gl(t, g0 + 0.95, g0 + 1.60)
        return dict(tulow=(3 - 2 * st, 0, 0), biodra=(0, 0, 0.02 * st - 0.05 * kl_), glowa=(-10 + 18 * ob, 16 * (1 - ob), -3 * (1 - ob)),
                    oczy=dict(zamk=0.24 * (1 - st), dol=0.12 * (1 - st), x=0.045 * (1 - gl(t, g0 + 0.45, g0 + 0.75)), z=-0.045 + 0.075 * gl(t, g0 + 0.45, g0 + 0.75), zrenica=0.115 - 0.060 * st),
                    brwi=klucze(t, (0, (-0.02, -0.02, 8)), (g0 + 0.02, (-0.02, -0.02, 8)), (g0 + 0.12, (0.11, 0.11, -10))),
                    usta=0.16 - 0.08 * ob, uchoL=klucze(t, (0, (10, 24)), (g0 + 0.01, (10, 24)), (g0 + 0.10, (-14, -6)), (g0 + 0.95, (-14, -6)), (g0 + 1.60, (46, 26))),
                    uchoP=klucze(t, (0, (10, 24)), (g0 + 0.03, (10, 24)), (g0 + 0.12, (-14, -6)), (g0 + 1.02, (-14, -6)), (g0 + 1.66, (46, 26))))
    brama(N, gra, lambda t: kadr(4.30 - 0.06 * t, 2.12, 0.20, przysl=0.6, ostrosc=klucze(t, (0, tw), (g0 - 0.10, tw), (g0 + 0.25, dz), (g0 + 1.05, dz), (g0 + 1.45, tw)), reka=0.12),
          drzy=lambda t: 1 - gl(t, g0 - 0.02, g0 + 0.10) * (1 - gl(t, g0 + 1.3, g0 + 1.8)) * (0.50 + 0.22 * math.sin(t * 43)))
    gl_ = R.swiatlo("AREA", (DZIURA[0], 1.15, 1.25), (DZIURA[0], -0.9, 0.0), 0, O2.TURKUS, 0.7)       # gdy głos mówi, dziura świeci słabo na turkusowo: widać, skąd to słowo
    G.swiatlo_klatki(gl_, N, lambda t: 60 * gl(t, g0 - 0.04, g0 + 0.16) * (1 - gl(t, g0 + 0.95, g0 + 1.55)) * (1 + 0.12 * math.sin(t * 31)))


def u8(N, D):
    s = LEKTOR["n4b"] - D

    def gra(t):
        mo = mow(t, D, "n4b")
        kiw = imp(t, s + 0.44, 0.30) + imp(t, s + 1.62, 0.32)                                        # drobne kiwnięcie przy każdym „fine”
        bok = gl(t, s + 0.74, s + 0.84) * (1 - gl(t, s + 0.98, s + 1.08))                             # zerknięcie w stronę dziury
        return dict(tulow=(2, 0, 0), biodra=(0, 0, -0.05), glowa=(7 - 3.5 * kiw + 0.35 * math.sin(t * 55), 0.35 * math.sin(t * 61 + 2), 2),
                    oczy=dict(zamk=0.0, dol=0.04, x=-0.060 * bok, z=0.030, zrenica=0.055), brwi=(0.115, 0.115, -18),
                    usta=0.05 + 0.40 * mo, usmiech=0.85, uchoL=(48, 28), uchoP=(48, 28))
    brama(N, gra, lambda t: kadr(3.45 - 0.08 * t, 2.02, 0.02, 5.0, 3.0, przysl=0.9, ostrosc=(CR[0], CR[1] - 0.6, 2.1), reka=0.10), mrug=(N / KL - 0.42,), gest=1.6)


# ------------------------------------------------------------------ Blocky oczami Crycketa
BL = (0.0, -2.30)


def blocky(N, sl, kam):
    O2.plan_odwrotny(N)
    R.swiatlo("AREA", (1.5, -0.9, 1.7), (0, -2.3, 0.5), 34, CIEPLO, 0.35)                          # światło latarni z łapy Crycketa
    R.swiatlo("AREA", (-1.6, -4.2, 2.4), (0, -2.3, 0.6), 90, CHLOD, 0.8)                           # kontra: krawędź galarety
    S = K2.slime()
    S["swiatlo"].visible_glossy = False                                                            # bez tego w mokrej fudze odbija się zielony krążek światła
    for kl in range(-2, N + 3):
        p = dict(poz=(*BL, 0), kier=180, pochyl=-12, blask=0.22, moc=16, patrz=(0.0, 0.012))
        p.update(sl((kl - 1) / KL))
        K2.slime_poza(S, kl, **p)
    G.kamera(N, kam)


def skok(t, a, b, h, blizej):
    """Przysiad, skok w stronę kamery i lądowanie: a = odbicie, b = zderzenie z brukiem."""
    u = odc(t, a, b)
    lot = 4 * u * (1 - u) if a < t < b else 0.0
    q = t - b
    odbicie = 0.05 * math.sin(math.pi * odc(q, 0.14, 0.32))
    wys = klucze(t, (a - 0.05, 0.74), (a + 0.05, 1.20), ((a + b) / 2, 1.02), (b - 0.02, 1.10), (b + 0.07, 0.72), (b + 0.20, 1.08), (b + 0.34, 1.0))
    return (BL[0], BL[1] + blizej * u, h * lot + odbicie), wys, lot


def u2(N, D):
    def sl(t):
        poz, wys, lot = skok(t, 0.07, 0.53, 0.45, 0.14)
        mo = mow(t, D, "m1")
        return dict(poz=poz, wys=wys, pochyl=-12 - 6 * lot, usta=(0.70 + 0.70 * mo, 0.20 + 1.75 * mo), oko=1.0 + 0.10 * lot, mrug=imp(t, 0.86, 0.16), listek=(-26 * lot + 16 * imp(t, 0.55, 0.3), 4 * math.sin(t * 9)))
    blocky(N, sl, lambda t: dict(poz=(0.10, -0.72, 1.98), cel=(0.0, -2.22, 0.56), ogn=25, przysl=1.4, ostrosc=(0, BL[1] + 0.5, 0.6), reka=0.16))


def u4(N, D):
    def sl(t):
        poz, wys, lot = skok(t, 0.05, 0.50, 0.56, 0.10)
        mo = mow(t, D, "m2")
        return dict(poz=poz, wys=wys, pochyl=-12 - 6 * lot, przechyl=5 * lot, usta=(0.72 + 0.75 * mo, 0.24 + 1.85 * mo), oko=1.04 + 0.12 * lot, listek=(-30 * lot + 18 * imp(t, 0.52, 0.3), 5 * math.sin(t * 9)))
    blocky(N, sl, lambda t: dict(poz=(0.06, -0.84, 1.90), cel=(0.0, -2.20, 0.68), ogn=23.5, przysl=1.4, ostrosc=(0, BL[1] + 0.52, 0.7), reka=0.16))


def u6(N, D):
    s = LEKTOR["m3"] - D

    def sl(t):
        mo = mow(t, D, "m3")
        prz = klucze(t, (0.0, 0), (0.32, 17), (s + 0.34, 17), (s + 0.72, -13))                         # jak pies, który nie rozumie: raz w jedną, raz w drugą stronę
        za = gl(t, 1.16, 1.32)                                                                        # patrzy obok nas: tam jest dziura
        return dict(wys=1 + 0.012 * math.sin(t * 4) + 0.05 * mo, przechyl=prz, usta=(0.55 + 0.45 * mo, 0.20 + 1.10 * mo), oko=1.06 + 0.08 * za, mrug=imp(t, s + 0.80, 0.15),
                    patrz=(0.0 + 0.022 * za, 0.014 + 0.010 * za), listek=(4 * math.sin(t * 5), -0.8 * prz))
    blocky(N, sl, lambda t: dict(poz=(0.05, -1.00 - 0.05 * t, 1.58 - 0.03 * t), cel=(0.0, -2.28, 0.50), ogn=20.5 + 1.0 * t, przysl=1.4, ostrosc=(0, BL[1] + 0.48, 0.6), reka=0.10))


# ------------------------------------------------------------------ uruchomienie
def zakres(nr):
    """(nazwa, początek w filmie, liczba klatek, przesunięcie numerów, katalog ujęcia)."""
    _, od, do, nazwa = UJECIA[nr - 1]
    return nazwa, od, int(round(do * KL)) - int(round(od * KL)), 0, nr


KOLEJNOSC = [u[0] for u in UJECIA]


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
