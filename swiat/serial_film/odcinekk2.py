# -*- coding: utf-8 -*-
"""Krótki film „Two Earths”: druga Ziemia spada na naszą, a na niej tata wrócił do domu z mlekiem (czasyk2.py, planety.py).

Kamera startuje w kosmosie i jednym zoomem leci na planetę aż do małego kota na progu (`lot`), potem tak samo na drugą planetę, a na końcu wraca w kosmos,
do pierwszej klatki filmu (pętla).

    ODC=k2 python -B swiat/serial_film/blender.py odcinekk2.py <ujecie> <katalog> [--klatki 1,20] [--rozm 540x960] [--probki 20] [--gest 1.0]

Podwórko naszej planety leży na z = 0, reszta planety daleko pod nim. Druga wisi do góry nogami, trawą na z = H(t); wszystko, co na niej stoi, liczy się
w jej własnym układzie (`do_tamtej` zamienia punkt świata na ten układ). Bohaterowie: kremowy kociak z ciemną maską i jego tata, po obu stronach ci sami."""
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
import planety as L  # noqa: E402
import rekwizyty2 as K2  # noqa: E402
import rezyser as R  # noqa: E402
from czasyk2 import T, UJECIA  # noqa: E402
from film import gl, imp, klucze, odc, rad, szum, wyj  # noqa: E402

F.SZKIC = float(opcja("--gest", "1.0"))
KL = R.KL
SC, ST, SG = 0.8, 1.22, 1.10                      # skala kociaka i taty; głowa kociaka trochę większa niż u Crycketa
SLONCE = "FFC48A"
OGON_BOK = [(-20, 66), (-8, 34), (8, 28), (14, 20), (16, 12)]      # ogon zawinięty w bok: za plecami są drzwi
SIAD = (L.PROG[0], -0.10)                          # tu siedzi kociak (układ podwórka)
H0, D0 = 230.0, 740.0                             # początek filmu: odległość podwórek i kamery
DX = 9.0                                          # tamta planeta stoi trochę z boku: domki (wysokie na 8) mijają się, a podwórka zachodzą na siebie tylko brzegami


def do_tamtej(p, H):
    """Punkt świata → układ podwórka drugiej planety (obrót o 180° wokół osi Y, przesunięcie DX)."""
    return (DX - p[0], p[1], H - p[2])


def kadr(wys, srodek, D, bok=0.0, gora=0.0, **k):
    """Kamera od frontu (−Y): `wys` = wysokość kadru na głębokości punktu `srodek`, `bok` i `gora` przesuwają samą kamerę."""
    s = Vector(srodek)
    poz = s + Vector((bok, -D, gora))
    return dict(poz=tuple(poz), cel=tuple(s), ogn=36 * (poz - s).length / wys, **k)


# ------------------------------------------------------------------ dwa światy
def swiat(nazwa, jasno, trawa=1.0, kwiaty=0, dom=True):
    """Planeta z domkiem; jasno = zapalone okna (tamta, gdzie tata jest w domu)."""
    a = L.planeta(nazwa, 4, trawa)
    if dom:
        L.domek(a["pow"], jasno)
    if kwiaty:
        L.kwiatki(a["pow"], kwiaty, 6 if jasno else 3, [(SIAD[0], -0.5, 0.9), (-0.9, -1.25, 1.2), (0.9, -1.25, 1.2)])
    return a


def para(N, H, trawa=1.0, kwiaty=30, trawaB=None, atm=None, domA=True, faza=0.0):
    """Obie planety naprzeciw siebie, H(t) = odległość między podwórkami. Zwraca (nasza, tamta)."""
    a, b = swiat("nasza", False, trawa, kwiaty, domA), swiat("tamta", True, trawa if trawaB is None else trawaB, kwiaty)
    if atm:
        si = [L.atmosfera(k) for k in (a, b)]
        for kl in range(0, N + 2):
            for q in si:
                L.atmosfera_klatka(q, kl, atm((kl - 1) / KL))
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        L.ustaw_planete(a, kl, 0.0, chm=9 + 1.2 * (t + faza))
        L.ustaw_planete(b, kl, H(t), True, chm=35 - 1.2 * (t + faza), x=DX)
    return a, b


def lot(s, cel0, cel1, d0, d1, el, az):
    """Zoom z kosmosu: s = 0 daleko, 1 przy celu. Odległość maleje wykładniczo (stałe wrażenie prędkości), cel przesuwa się razem z nią.
    el(s) = wysokość kamery nad celem w stopniach (ujemna = kamera poniżej), az(s) = obejście w bok."""
    d = d0 * (d1 / d0) ** s
    c = Vector(cel1).lerp(Vector(cel0), (d - d1) / (d0 - d1))
    e, a = rad(el(s)), rad(az(s))
    return c + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * d, c, d


def tlo(kam, cel, x=0.0, el=0.0, r=52.0, halo=380.0):
    """Mgławica, gwiazdy i słońce na horyzoncie: dokładnie na linii od kamery przez punkt `cel`, w obrazie za szczeliną między planetami."""
    L.niebo(), L.gwiazdy()
    k, c = Vector(kam), Vector(cel)
    k2 = (c - k).normalized()
    p = k + (Quaternion((0, 0, 1), rad(-x)) @ (Quaternion((1, 0, 0), rad(el)) @ k2)) * 2300
    return L.slonce(tuple(p), r, halo)


def slonca(klucz=3.0, kontra=5.0, od_dolu=None, kolor="DCE8FF"):
    """Światło całych planet: chłodny klucz od przodu z góry, drugi od dołu dla planety, która wisi, i ciepła kontra od słońca z tyłu."""
    return [R.swiatlo("SUN", (-60, -100, 62), (0, 0, 0), klucz, kolor, 0.02),
            R.swiatlo("SUN", (-50, -100, -62), (0, 0, 0), klucz * 1.15 if od_dolu is None else od_dolu, "FFE0BC", 0.02),
            R.swiatlo("SUN", (-12, -100, 1.5), (0, 0, 0), 0.30 * klucz, "C9D8FF", 0.05),                            # poziome: dochodzi do wzgórz, gdy planety są tuż przy sobie
            R.swiatlo("SUN", (22, 100, 7), (0, 0, 0), kontra, SLONCE, 0.02)]


def lampy(H, moc=1.0, tyl=1.0, x=0.0, rodzic=None):
    """Światło przy aktorach: z boku, żeby tak samo rysowało stojących na górze i na dole, i ciepła kontra od słońca."""
    R.swiatlo("AREA", (x + 0.2, 9.5, H * 0.5), (x, -1.5, H * 0.5), 1500 * tyl, SLONCE, 4.0, rodzic=rodzic)
    R.swiatlo("AREA", (x - 6.0, -7.5, H * 0.5 + 0.6), (x, -1.0, H * 0.45), 520 * moc, "DCE6FF", 3.2, rodzic=rodzic)
    R.swiatlo("AREA", (x + 6.5, -6.0, H * 0.5 + 0.4), (x, -1.0, H * 0.55), 330 * moc, "FFE4C4", 3.2, rodzic=rodzic)


def daleka_kamera(blisko=0.5):
    d = R.kamera().data
    d.clip_start, d.clip_end = blisko, 9000


def kociak(imie="kociak", gest=1.2):
    c = C.zbuduj(imie, "syjam", SC, "crycket", gest)
    K2.usmiech(c)
    c["B"]["glowa"].scale = (SG,) * 3
    return c


def tata(gest=1.2):
    k = C.zbuduj("tata", "syjam_tata", ST, "crycket", gest)
    K2.usmiech(k)
    return k


def bez_konca_szalika(*koty):
    """Z profilu luźny koniec szalika wygląda jak patyk: w ujęciach z boku zostaje sam zwój na szyi."""
    for K in koty:
        for o in K["B"]["szalik"][0].children_recursive:
            o.hide_render = True


def na_tamtej(K, Pl):
    K["B"]["root"].parent = Pl["pow"]
    return K


def siedzi(poz, sk=SC, prog=L.PROG_H, kier=0.0, przod=0.48, rozst=0.30):
    """Kot siedzi na progu: biodra nisko, stopy oparte przed sobą."""
    return dict(poz=(poz[0], poz[1], 0), kier=kier, biodra=(0, 0, prog / sk - 0.50), stopaL=(rozst, -przod, 0.0), stopaP=(-rozst, -przod, 0.0),
                palceL=6.0, palceP=6.0, skretL=14, skretP=-14, ogon=OGON_BOK)


def oburacz(p, sk, g, r=0.31, dz=0.0, kier=0.0):
    """Obie łapy po bokach szklanki stojącej w punkcie g (w układzie, w którym liczona jest poza)."""
    c, s = math.cos(rad(kier)), math.sin(rad(kier))
    for st, zn in (("L", 1), ("P", -1)):
        G.dlon_do(p, sk, st, (g[0] + zn * r * c, g[1] + zn * r * s, g[2] + dz))
        p["biegun" + st] = (zn * 0.9, 0.35, -0.7)
    return p


# ------------------------------------------------------------------ 1. z kosmosu na próg domu
LOT1 = dict(cel0=(0, 0, H0 / 2), cel1=(-1.96, -0.25, 1.95), d0=D0, d1=9.6, el=lambda s: 2 * (1 - s) + 31 * math.sin(math.pi * s) - 1.5 * s, az=lambda s: -9 * (1 - s) + 11 * s)
OGN1 = 52.0


def u1(N, D):
    H = lambda t: H0 - 21 * t
    para(N, H, kwiaty=34, trawaB=0.25, atm=lambda t: 1 - gl(t, 1.2, 2.3))
    cr, s = kociak(gest=1.0), L.szklanka()
    s["k"].scale = (1.3,) * 3
    g = (SIAD[0], SIAD[1] - 0.76, 1.00)

    def gra(t):
        p = siedzi(SIAD)
        p.update(tulow=(10, 0, 0), glowa=(-15 + 1.5 * math.sin(t * 1.1), 4 * math.sin(t * 0.8), 3), oczy=dict(zamk=0.30, dol=0.1, z=-0.045, zrenica=0.13), brwi=(0.03, 0.03, -14), uchoL=(14, 24), uchoP=(14, 24))
        return oburacz(p, SC, g)
    G.graj(cr, gra, N, ziarno=1, mrug=(3.55,))
    s["k"].location = g
    L.okruchy_lotu(N, (-4.5, 3.5), (-3.5, 0.0), (0.3, 5.0), 14, 4, 0.40, bez=lambda p: abs(p[0] - SIAD[0]) < 1.7)
    for sl, e, zo in zip(slonca(), (3.0, 3.45, 0.9), (0.16, 0.3, 0.3)):                 # z kosmosu planeta jest jasna, a przy domku zastajemy noc
        G.swiatlo_klatki(sl, N, lambda t, e=e, zo=zo: e * (1 - (1 - zo) * gl(t, T["ladowanie"] - D - 1.7, T["ladowanie"] - D - 0.4)))
    lampy(4.4, 0.50, 0.5, -1.8)

    def kam(t):
        s_ = 0.012 * odc(t, 0, N / KL) + 0.988 * gl(t, T["zoom"] - D, T["ladowanie"] - D)
        poz, cel, d = lot(s_, **LOT1)
        return dict(poz=tuple(poz), cel=tuple(cel), ogn=OGN1, przysl=1.8, ostrosc=d - 0.4 * min(1, 20 / d), reka=0.05)
    k0 = lot(0, **LOT1)
    tlo(k0[0], k0[1], 0.0)
    G.kamera(N, kam)
    daleka_kamera()


# ------------------------------------------------------------------ 2. pusta szklanka, światło z góry
def u2(N, D):
    kr, bl, pa = T["kropla"] - D, T["blask"] - D, T["patrzy"] - D
    a = swiat("nasza", False, 1.0, 34)
    cr, s = kociak(gest=1.3), L.szklanka()
    s["k"].scale = (1.3,) * 3
    g0 = Vector((SIAD[0], SIAD[1] - 0.84, 1.04))

    def gpoz(t):
        do = gl(t, pa + 0.05, pa + 0.75)
        return g0 + Vector((0, 0.08 * do, 0.12 * gl(t, 0.05, 0.40) * (1 - gl(t, bl, bl + 0.4)) - 0.30 * do))

    def przech(t):                                                                  # odwraca szklankę do góry dnem: nic, jedna kropla
        return 158 * gl(t, 0.05, 0.48) * (1 - gl(t, bl + 0.05, bl + 0.60))

    def gra(t):
        w = gl(t, pa, pa + 0.70)                                                     # głowa idzie w górę, za nią oczy
        st = gl(t, bl - 0.02, bl + 0.14)
        p = siedzi(SIAD)
        p.update(tulow=(10 - 16 * w, 0, 0), glowa=(-15 + 34 * w, 6 * (1 - w) * math.sin(t * 1.4), 4 - 4 * w),
                 oczy=dict(zamk=klucze(t, (0, 0.28), (bl, 0.28), (bl + 0.12, 0.05), (pa, 0.05), (pa + 0.4, -0.02)), dol=0.10 * (1 - w), x=0.0,
                           z=klucze(t, (0, -0.045), (bl, -0.045), (pa + 0.05, 0.055), (pa + 0.9, 0.050)), zrenica=0.13 - 0.045 * st + 0.080 * gl(t, pa + 0.45, pa + 0.95)),
                 brwi=klucze(t, (0, (0.02, 0.02, -14)), (bl, (0.02, 0.02, -14)), (bl + 0.14, (0.09, 0.09, -12)), (pa + 0.7, (0.11, 0.11, -16))),
                 usta=0.05 + 0.45 * gl(t, pa + 0.30, pa + 0.80), uchoL=klucze(t, (0, (16, 26)), (bl, (16, 26)), (bl + 0.12, (-12, -4))), uchoP=klucze(t, (0, (16, 26)), (bl + 0.05, (16, 26)), (bl + 0.17, (-12, -4))))
        return oburacz(p, SC, gpoz(t))

    def po(kl, t, K):
        s["k"].location = gpoz(t)
        s["k"].rotation_quaternion = L.Q(L.X, przech(t))
        F.nagraj(s["k"], kl)
    G.graj(cr, gra, N, ziarno=1, po=po, wiatr=lambda t: 0.9 * gl(t, bl, bl + 0.8))
    v, f = F.superel((0.026, 0.026, 0.034), 2, 8)                                    # jedyna kropla, która została
    dr = F.obiekt("ostatnia", F.siatka("ostatnia", v, f, L.m_mleko()))
    q0 = Vector((SIAD[0] + 0.02, SIAD[1] - 0.90, 0.82))
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        L.ustaw_planete(a, kl, 0.0, chm=5 + 1.2 * t)
        dr.location = q0 - Vector((0, 0, 4.4 * max(0, t - kr) ** 2 + 0.03 * odc(t, kr - 0.2, kr)))
        dr.scale = (1, 1, 1 + 0.6 * odc(t, kr - 0.2, kr))
        F.nagraj(dr, kl, rot=False, sk=True)
        dr.hide_render = not (kr - 0.22 <= t < kr + 0.40)
        dr.keyframe_insert("hide_render", frame=kl)
    L.okruchy_lotu(N, (-4.2, 0.6), (-3.5, -0.9), (0.1, 3.2), 16, 8, 0.42, bez=lambda p: abs(p[0] - SIAD[0]) < 0.95)
    slonca(0.55, 4.0, 0.0)                                                           # noc: ciemniej niż w innych ujęciach, potem ciepłe światło z góry
    lampy(5.0, 0.42, 0.55, -1.8)
    zg = R.swiatlo("AREA", (-1.4, -2.2, 6.4), (SIAD[0], -0.3, 1.2), 0, "FFC98A", 2.6)                            # ciepłe światło tamtego świata
    G.swiatlo_klatki(zg, N, lambda t: 230 * gl(t, bl, bl + 0.9))

    def kam(t):
        o = odc(t, 0, N / KL)
        return kadr(5.70 - 0.55 * o, (SIAD[0] + 0.06, -0.4, 1.96), 8.4, 0.9 - 0.7 * o, 0.55 + 0.15 * o, przysl=1.7, ostrosc=(SIAD[0], -0.75, 1.75), reka=0.10)     # mały kot pod wielkimi drzwiami, nad nim miejsce na napis
    k = kam(1.3)
    tlo(k["poz"], (SIAD[0], 0, 1.4), 6.5)
    G.kamera(N, kam)
    daleka_kamera(0.6)


# ------------------------------------------------------------------ 3. druga Ziemia na niebie i zoom na nią: tam tata wrócił
TA, C2 = (-3.10, -0.02), (-0.96, -0.12)            # tata i drugi kociak w układzie swojego podwórka
LOT3 = dict(cel0=(4, 60, -34), cel1=(2.27, 0.0, -2.45), d0=250.0, d1=13.1, el=lambda s: -64 * (1 - gl(s, 0.25, 0.98)) - 3.0, az=lambda s: 6 * (1 - s) - 7 * s)


def u3(N, D):
    lo, pr, za, ma = T["lot"] - D, T["przylot"] - D, T["zauwaza"] - D, T["macha"] - D
    # świat ujęcia = podwórko tamtej planety zawieszone nad kamerą (trawa na z = 0, do góry nogami); nasza planeta jest ustawiona pod kamerę
    b, a = swiat("tamta", True, 1.0, 34), swiat("nasza", False, 0.8, 20)
    trzyma = lambda t: 0.060 * t                                                                                # zanim ruszy zoom, tamta Ziemia i tak rośnie
    s_ = lambda t: trzyma(t) + (1 - trzyma(t)) * gl(t, lo - 0.10, pr) + 0.010 * odc(t, pr, N / KL)

    def zegar(t):                                                                                               # nasze podwórko leci razem z kamerą, a od `lo` płynnie wyhamowuje i zostaje w tyle
        q = min(0.5, max(0.0, t - lo + 0.10))
        return min(t, lo - 0.10) + q - q * q
    ogn = lambda t: 27 + 25 * gl(t, lo + 0.1, pr - 0.2)

    def macierz(poz, cel, przech=0.0):
        return Matrix.Translation(Vector(poz)) @ R.patrz(poz, cel, przech).to_matrix().to_4x4()

    def kam_a(t):                                                                                               # kamera w układzie naszego podwórka: za kociakiem, nisko
        p = Vector((1.75 - 0.10 * t, -13.2 + 0.32 * t, 1.15))
        return macierz(p, p + Vector((-0.08, math.cos(rad(25.6)), math.sin(rad(25.6)))))
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        L.ustaw_planete(b, kl, 0.0, True, chm=35 - 1.2 * t)
        poz, cel, _ = lot(trzyma(zegar(t)), **LOT3)
        M = macierz(poz, cel) @ kam_a(zegar(t)).inverted()
        a["pow"].location, a["pow"].rotation_quaternion = M.to_translation(), M.to_quaternion()
        F.nagraj(a["pow"], kl)
        L.chmury_klatka(a, kl, 8 + 1.2 * t)
    ta, c2, cr = na_tamtej(tata(), b), na_tamtej(kociak("kociak2"), b), na_tamtej(kociak(gest=1.0), a)
    bu, s2 = L.butelka(), L.szklanka(0.8)
    L.etykieta(bu)
    s2["k"].scale = (1.3,) * 3
    for o in (bu["k"], s2["k"]):
        o.parent = b["pow"]
    bu["mleko"].scale = (1, 1, 0.94)

    def gra_t(t):                                                                     # patrzy na syna, potem na nas, na drugiego syna
        z = gl(t, za, za + 0.40)
        m = gl(t, ma, ma + 0.30)
        p = siedzi(TA, ST, L.PROG_H, 8)
        p.update(tulow=(4 - 6 * z, 10 * (1 - z), 0), glowa=(klucze(t, (0, -6), (za, -6), (za + 0.38, 12), (ma + 0.4, 10)), 34 * (1 - z) - 6 * z, -7 * (1 - z) + 3 * m * math.sin(t * 9)),
                 oczy=dict(zamk=0.22 * (1 - z) + 0.04, dol=0.12, x=0.03 * (1 - z), z=0.03 * z - 0.01, zrenica=0.15 - 0.045 * imp(t, za, 0.5)),
                 brwi=klucze(t, (0, (0.02, 0.02, -8)), (za, (0.02, 0.02, -8)), (za + 0.15, (0.10, 0.10, -14)), (ma + 0.3, (0.05, 0.05, -10))),
                 usta=0.05 + 0.26 * gl(t, za + 0.1, za + 0.35), usmiech=0.45 * (1 - z) + 0.85 * m, uchoL=(6, 12), uchoP=(6, 12))
        p["siegL"] = (0.55, -0.52, 0.10)
        G.dlon_do(p, ST, "P", (TA[0] - 0.66 - 0.04 * m, TA[1] - 0.90, 1.46 + 0.26 * m))
        p["biegunP"] = (0.15, 0.35, -1.0)                                              # łokieć w dół, żeby przedramię nie szło przez butelkę
        return p

    def po_t(kl, t, K):
        bpy.context.view_layer.update()
        q = b["pow"].matrix_world.inverted() @ K["B"]["dlonP"].matrix_world @ Vector((0, -0.10, -0.20))
        bu["k"].location = q + Vector((-0.36, -0.29, 0.06))                                # łapa obejmuje butelkę z boku i od tyłu
        bu["k"].rotation_quaternion = L.Q(L.Y, 8 * math.sin(t * 9) * gl(t, ma, ma + 0.35)) @ L.Q(L.X, 5)
        F.nagraj(bu["k"], kl)
    G.graj(ta, gra_t, N, ziarno=3, po=po_t)

    def gra_c(t):
        z = gl(t, za + 0.15, za + 0.55)
        p = siedzi(C2, SC, kier=-10)
        pije = 1 - gl(t, za - 0.35, za + 0.02)
        g = (C2[0] - 0.05, C2[1] - 0.82, 1.12 + 0.36 * pije)
        p.update(tulow=(4 - 10 * z, 0, 0), glowa=(klucze(t, (0, 10), (za - 0.35, 10), (za + 0.02, 2), (za + 0.15, 4), (za + 0.55, 18)), -26 * (1 - z) * (1 - pije) + 4 * z, 5 * (1 - z)),
                 oczy=dict(zamk=0.75 * pije + 0.05, dol=0.12, z=0.04 * z, x=-0.03 * (1 - z), zrenica=0.14), brwi=(0.05 + 0.05 * z, 0.05 + 0.05 * z, -10),
                 usta=0.05 + 0.35 * z, usmiech=0.7 * (1 - z) + 0.45 * z, uchoL=(4, 6), uchoP=(4, 6))
        s2["pos"], s2["ob"] = g, 34 * pije
        return oburacz(p, SC, g, r=0.37, kier=-12)

    def po_c(kl, t, K):
        s2["k"].location = s2["pos"]
        s2["k"].rotation_quaternion = L.Q(L.X, s2["ob"])
        F.nagraj(s2["k"], kl)
        L.mleko_klatka(s2, kl, 0.45)
    G.graj(c2, gra_c, N, ziarno=6, mrug=(ma + 0.95,), po=po_c)

    def gra_n(t):                                                                     # nasz kociak tyłem, zadarta głowa, szklanka w opuszczonej łapie
        return dict(poz=(2.35, -1.10, 0), kier=170, tulow=(-5, 0, 0), glowa=(24 + 1.5 * math.sin(t * 1.3), 4, 2), ramieL=(6, 10, 0), ramieP=(6, 10, 0), uchoL=(-4, 4), uchoP=(-4, 4), ogon=C.OGON_DOL)
    G.graj(cr, gra_n, N, ziarno=1, wiatr=1.0)
    sz = L.szklanka()
    sz["k"].scale = (1.2,) * 3
    sz["k"].parent = cr["B"]["dlonP"]
    sz["k"].location = (0.0, -0.16, -0.26)
    slonca(0.9, 2.5, 4.0)
    at = L.atmosfera(b, mgla=0.10)
    for kl in range(0, N + 2):
        L.atmosfera_klatka(at, kl, 1 - gl((kl - 1) / KL, lo + 0.05, lo + 0.75))
    lampy(-5.6, 0.9, 0.9, 1.4)
    R.swiatlo("AREA", (2.4, -5.8, -4.6), (1.8, 0, -1.6), 300, "FFD9A6", 2.2)                                      # twarze tamtych od dołu kadru (dla nich z góry)
    for poz, cel, moc, kol, r in (((-0.5, 9.5, 13.0), (2.2, -1.2, 1.2), 2600, "BFD8FF", 4.0), ((-6.0, -11.5, 5.0), (0.5, -1.5, 1.6), 520, "9FB8FF", 3.5)):
        R.swiatlo("AREA", poz, cel, moc, kol, r, rodzic=a["pow"])                                                # blask tamtej Ziemi na naszym podwórku

    def kam(t):
        poz, cel, d = lot(s_(t), **LOT3)
        return dict(poz=tuple(poz), cel=tuple(cel), ogn=ogn(t), przysl=2.2, ostrosc=d - 0.5 if d < 40 else 60.0, reka=0.08)
    k = kam(N / KL)
    tlo(k["poz"], k["cel"], 9.0, -4.0)
    G.kamera(N, kam)
    daleka_kamera(0.5)


# ------------------------------------------------------------------ 4. mleko z jednego świata do drugiego
XM, GY = 4.05, -1.30                               # oś strugi mleka i głębokość sceny; kociak stoi na brzegu swojego podwórka, tata na brzegu swojego


def u4(N, D):
    le, pe = T["leje"] - D, T["pelna"] - D
    H = lambda t: klucze(t, (0, 7.35), (N / KL + 0.1, 6.75))
    a, b = para(N, H, domA=False)                                                      # w kadr wchodził sam okap naszego domku
    ta, cr = na_tamtej(tata(), b), kociak()
    bez_konca_szalika(ta, cr)
    bu, s = L.butelka(), L.szklanka()
    L.etykieta(bu)
    s["k"].scale = (1.35,) * 3
    G0 = Vector((XM - 0.02, GY - 0.22, 1.52))

    def gpoz(t):
        return G0 + Vector((0, 0, -0.40 * (1 - gl(t, 0.0, 0.45)) - 0.05 * gl(t, le + 0.3, pe) + 0.012 * math.sin(t * 13) * gl(t, le + 0.2, le + 0.5) * (1 - gl(t, pe - 0.2, pe))))
    szyj = lambda t: Vector((XM, G0.y, H(t) - 2.98 + 0.12 * (1 - gl(t, 0.0, 0.5))))                               # tu jest wylot butelki, prosto nad szklanką
    prz = lambda t: 173 + 4 * math.sin(t * 2.0)

    def gra(t):
        w = gl(t, 0.0, 0.45)
        p = dict(poz=(XM - 0.90, GY, 0), kier=90, biodra=(0, 0, 0.0), tulow=(-4 * w, 0, 0), ogon=C.OGON)
        pt = gl(t, le + 1.0, le + 1.3) * (1 - gl(t, pe - 0.65, pe - 0.35))                                         # przez chwilę patrzy na szklankę, potem znów na tatę
        p.update(glowa=(33 - 13 * pt, -20, 0), oczy=dict(zamk=0.02 + 0.10 * pt, dol=0.08 + 0.10 * gl(t, pe - 0.4, pe), x=0.02, z=0.045 - 0.090 * pt, zrenica=0.165),
                 brwi=klucze(t, (0, (0.10, 0.10, -16)), (le + 0.4, (0.10, 0.10, -16)), (pe, (0.07, 0.07, -18))), usta=0.30 - 0.10 * gl(t, le + 0.5, le + 1.2) + 0.10 * gl(t, pe, pe + 0.3),
                 usmiech=0.20 + 0.75 * gl(t, le + 0.9, le + 2.0), uchoL=(-4, 2), uchoP=(-4, 2))
        g = gpoz(t)
        G.dlon_do(p, SC, "L", (g.x - 0.05, g.y + 0.38, g.z - 0.05))
        G.dlon_do(p, SC, "P", (g.x - 0.16, g.y - 0.10, g.z - 0.50))
        p["biegunL"], p["biegunP"] = (0.9, 0.2, -0.7), (-0.9, 0.2, -0.7)
        return p

    def po(kl, t, K):
        s["k"].location = gpoz(t)
        s["k"].rotation_quaternion = L.Q(L.Y, 3 * math.sin(t * 2.2))
        F.nagraj(s["k"], kl)
        L.mleko_klatka(s, kl, 0.92 * odc(t, le + 0.30, pe - 0.10))
    G.graj(cr, gra, N, ziarno=1, mrug=(le + 2.35,), po=po, wiatr=0.35)

    def bpoz(t):                                                                       # środek butelki w świecie
        return szyj(t) + (L.Q(L.Y, prz(t)) @ Vector((0, 0, -0.655)))

    def gra_t(t):
        w = gl(t, -0.1, 0.45)
        h = H(t)
        na = gl(t, le + 1.0, le + 1.5)                                                  # najpierw pilnuje strugi, potem patrzy na syna
        p = dict(poz=(DX - XM - 1.56, GY, 0), kier=90, tulow=(9 * w, 0, 0), biodra=(0, 0, -0.02), ogon=C.OGON)
        p.update(glowa=(14 + 12 * na + 2 * math.sin(t * 1.3), -22, 2 * math.sin(t * 0.9)), oczy=dict(zamk=0.14 + 0.14 * gl(t, pe - 0.5, pe), dol=0.16, x=0.02, z=0.040, zrenica=0.15),
                 brwi=klucze(t, (0, (0.06, 0.06, -12)), (le, (0.06, 0.06, -12)), (le + 0.2, (0.12, 0.12, -12)), (le + 1.2, (0.05, 0.05, -14))), usta=0.06 + 0.22 * imp(t, le + 0.02, 0.9),
                 usmiech=0.45 + 0.4 * gl(t, le + 0.9, le + 1.8), uchoL=(12, 12), uchoP=(12, 12))
        c = bpoz(t)
        G.dlon_do(p, ST, "P", do_tamtej((c.x + 0.60, c.y - 0.06, c.z + 0.02), h))
        G.dlon_do(p, ST, "L", do_tamtej((XM + 0.95, GY + 0.75, h - 1.55), h))
        p["biegunP"], p["biegunL"] = (-0.8, 0.5, -0.6), (0.9, 0.4, -0.5)
        return p
    G.graj(ta, gra_t, N, ziarno=3, mrug=(0.35, le + 1.7), wiatr=0.7)
    st = L.strumien()
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        bu["k"].location = bpoz(t)
        bu["k"].rotation_quaternion = L.Q(L.Y, prz(t))
        F.nagraj(bu["k"], kl)
        bu["mleko"].scale = (1, 1, 0.96 - 0.55 * odc(t, le, pe - 0.2))
        bu["mleko"].keyframe_insert("scale", frame=kl)
        g, q = szyj(t), gpoz(t)
        spad = 0.36                                                                                                # tyle leci mleko z jednego świata do drugiego
        poz_m = q.z - 0.31 + 0.56 * 0.92 * odc(t, le + 0.30, pe - 0.10)                                            # powierzchnia mleka w szklance
        czolo = g.z - (g.z - poz_m) * min(1.0, max(0.0, (t - le) / spad)) ** 1.6
        kon = pe - 0.36
        gora = g.z - (g.z - poz_m) * min(1.0, max(0.0, (t - kon) / spad)) ** 1.6
        L.strumien_klatka(st, kl, (g.x, g.y, gora), (q.x, q.y, min(gora, czolo)), 1.25 + 0.10 * math.sin(t * 23) - 0.45 * gl(t, kon - 0.5, kon))
    L.krople(N, (le + 0.38, pe - 0.2), (G0.x, G0.y, G0.z + 0.30), 22, 2, 0.0)
    L.okruchy_lotu(N, (1.4, 6.8), (-2.6, 1.5), (0.4, 6.4), 16, 7, 0.22, bez=lambda p: abs(p[0] - XM) < 2.3 and p[1] < 0.2)
    slonca(1.8, 5.0)
    lampy(7.0, 1.25, 0.65, XM)

    def kam(t):
        o = gl(t, 0.0, N / KL)
        return kadr(8.4 - 0.9 * o, (XM + 0.14, GY, 3.55 - 0.15 * o), 12.0, 0.3 - 0.5 * o, 0.05, przysl=1.3, ostrosc=(XM, GY - 0.3, 2.3), reka=0.09)
    k = kam(2.2)
    tlo(k["poz"], (XM - 0.15, GY, 3.05))
    G.kamera(N, kam)
    daleka_kamera()


# ------------------------------------------------------------------ 5. nos w nos i z powrotem w kosmos
STYK, XB = 4.91, 4.50                             # odległość podwórek, przy której stykają się nosy, i miejsce spotkania
LOT5 = dict(LOT1, cel1=(XB + 0.04, GY, 2.10), d1=10.6, el=lambda s: 2 * (1 - s) + 9 * math.sin(math.pi * s) * (1 - s), az=lambda s: -9 * (1 - s))


def u5(N, D):
    bo, od, ko = T["boop"] - D, T["odlot"] - D, T["koniec"] - D
    dot = lambda t: gl(t, bo - 0.95, bo) * 0.86 + 0.14 * wyj(t, bo - 0.30, bo)                                      # 1 = nosy się stykają
    odb = lambda t: 0.05 * math.exp(-max(0, t - bo) / 0.35) * math.sin(max(0, t - bo) * 11)
    s_ = lambda t: 1 - gl(t, od, ko)                                                                                # 1 przy nosach, 0 w kosmosie (pierwsza klatka filmu)
    H = lambda t: STYK + 1.80 * (1 - gl(t, -0.15, bo - 0.25)) + 0.25 * (1 - dot(t)) + odb(t) + (H0 - STYK) * ((D0 * (10.6 / D0) ** s_(t) - 10.6) / (D0 - 10.6)) ** 1.35    # po „boop” światy odskakują od siebie
    a, b = para(N, H, atm=lambda t: gl(t, od + 0.9, od + 1.9), faza=-N / KL)                                        # chmury kończą tam, gdzie film się zaczyna (pętla)
    ta, cr = na_tamtej(tata(1.35), b), kociak(gest=1.4)
    bez_konca_szalika(ta, cr)
    L.wasy_z_mleka(cr)
    s = L.szklanka()
    s["k"].scale = (1.35,) * 3

    def gra(t):
        d = dot(t)
        q = 0.320 * d - 0.4 * odb(t)                                                                                 # tyle ciało wychyla się do taty; stopy zostają w miejscu, pięty w górę
        p = dict(poz=(XB - 1.20 + q, GY, 0), kier=80, tulow=(3 + 4 * d, 0, 0), biodra=(0, 0, -0.05 * d), ogon=C.OGON)
        for st, zn in (("L", 1), ("P", -1)):
            p["stopa" + st] = (zn * 0.31 - 0.174 * q / SC, 0.985 * q / SC, 0.05 * d)
            p["palce" + st] = -13.0 * d
        op = gl(t, 0.10, 0.55)                                                                                       # szklanka w dół: widać mleczny wąs
        p.update(glowa=(klucze(t, (0, 9), (0.42, 3), (bo - 0.25, 12), (bo + 0.10, 7)), -5, 0),
                 oczy=dict(zamk=klucze(t, (0, 0.80), (0.16, 0.80), (0.45, 0.04), (bo - 0.35, 0.10), (bo + 0.02, 0.92), (N / KL + 0.1, 0.92)), dol=0.10 + 0.22 * gl(t, bo - 0.4, bo), x=0.0, z=0.03, zrenica=0.17),
                 brwi=klucze(t, (0, (0.05, 0.05, -10)), (0.5, (0.10, 0.10, -16)), (bo, (0.05, 0.05, -18))), usta=0.05 + 0.10 * op * (1 - d), usmiech=0.55 * op + 0.40 * d, uchoL=(8 + 14 * d, 8), uchoP=(8 + 14 * d, 8))
        g = (p["poz"][0] + 0.92 - 0.20 * op, GY - 0.05, 1.62 - 0.92 * op)
        s["pos"], s["ob"] = g, 62 * (1 - op)
        G.dlon_do(p, SC, "L", (g[0] - 0.06, g[1] + 0.34, g[2]))
        G.dlon_do(p, SC, "P", (g[0] - 0.06, g[1] - 0.34, g[2]))
        p["biegunL"], p["biegunP"] = (0.9, 0.2, -0.7), (-0.9, 0.2, -0.7)
        return p

    def po(kl, t, K):
        s["k"].location = s["pos"]
        s["k"].rotation_quaternion = L.Q(L.Y, -s["ob"])
        F.nagraj(s["k"], kl)
        L.mleko_klatka(s, kl, 0.06)
    G.graj(cr, gra, N, ziarno=1, po=po, wiatr=0.25)

    def gra_t(t):
        d = dot(t)
        p = dict(poz=(DX - XB - (1.66 - 0.450 * d + 0.4 * odb(t)), GY + 0.09, 0), kier=80, tulow=(3 + 3 * d, 0, 0), ogon=C.OGON)
        p.update(glowa=(8 + 1.5 * math.sin(t * 1.2) * (1 - d), -5, 0), oczy=dict(zamk=klucze(t, (0, 0.14), (bo - 0.40, 0.20), (bo + 0.05, 0.92), (N / KL + 0.1, 0.92)), dol=0.16 + 0.16 * d, x=0.0, z=0.02, zrenica=0.16),
                 brwi=(0.06, 0.06, -14), usta=0.05, usmiech=0.65 + 0.2 * d, uchoL=(48, 26), uchoP=(48, 26))
        p["siegL"], p["siegP"] = (0.72, -0.30, -0.12), (-0.72, -0.30, -0.12)
        return p
    G.graj(ta, gra_t, N, ziarno=3, mrug=(0.55,))
    # iskierki przy zetknięciu nosów: jasne drobinki lecą wolno we wszystkie strony
    q = np.random.default_rng(3)
    v, f = F.superel((1, 1, 1), 2, 6)
    me = F.siatka("iskierka", v, f, F.m_swiatlo("iskierka", "FFE9B8", 14.0))
    for i in range(22):
        o = F.obiekt("iskierka", me)
        k = Vector(q.normal(0, 1, 3)).normalized() * q.uniform(0.7, 1.7)
        k.y *= 0.4
        r0 = q.uniform(0.008, 0.024)
        for kl in range(0, N + 2):
            t = (kl - 1) / KL - bo
            u = 1 - math.exp(-max(0, t) / 0.35)
            o.location = Vector((XB, GY - 0.10, 1.95)) + k * (0.18 + 0.82 * u)
            r = r0 * gl(t, 0.0, 0.12) * (1 - odc(t, 0.30, 1.0)) if t >= 0 else 0.0001
            o.scale = (max(1e-4, r),) * 3
            F.nagraj(o, kl, rot=False, sk=True)
        o.visible_shadow = False
    slonca()
    lampy(5.0, 1.0, 1.15, XB)

    def kam(t):
        o = gl(t, 0.0, bo + 0.2) * (1 - gl(t, od, od + 0.6))                                                         # najpierw powolny najazd na nosy, potem odlot
        poz, cel, d = lot(s_(t), **LOT5)
        return dict(poz=tuple(poz), cel=tuple(cel), ogn=OGN1 + (69 + 25 * o - OGN1) * gl(s_(t), 0.80, 1.0), przysl=1.4, ostrosc=d - 0.35 * min(1, 20 / d), reka=0.06)
    k0 = lot(0, **LOT1)
    tlo(k0[0], k0[1], 0.0)
    G.kamera(N, kam)
    daleka_kamera()


# ------------------------------------------------------------------ uruchomienie
def zakres(nr):
    """(nazwa, początek w filmie, liczba klatek, przesunięcie numerów, katalog ujęcia)."""
    _, od, do, nazwa = UJECIA[nr - 1]
    return nazwa, od, int(round(do * KL)) - int(round(od * KL)), 0, nr


CZESCI = {}
KOLEJNOSC = [1, 2, 3, 4, 5]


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
