# -*- coding: utf-8 -*-
"""Odcinek 6 „Ten Steps Away”: ujęcia pod gotową ścieżkę dźwiękową (czasy6.py).

    python -B swiat/serial_film/blender.py odcinek6.py <ujecie> <katalog> [--klatki 1,40,80] [--rozm 810x1440] [--probki 48] [--gest 1.0]

Ustawienia od 21 w górę to dalsze części dłuższych ujęć (tablica CZESCI); klatki trafiają do katalogu swojego ujęcia.
Drzewo (rekwizyty6.py): oś w zerze, drzwiczki od −Y, siedem gwoździ na ścianie +Y, krzesło i luneta w kącie −X −Y.
Drzewo: 1, 2, 22, 23, 4, 24, 25, 5, 6, 26, 7, 8, 9, 29, 10, 11; widok przez lunetę: 3; następna brama: 31, 12, 32; plac: 13, 33, 34.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import film as F  # noqa: E402

A = sys.argv[sys.argv.index("--") + 1:]


def opcja(n, d):
    return A[A.index(n) + 1] if n in A else d


F.SZKIC = float(opcja("--gest", "1.0"))

import gra as G  # noqa: E402
import kot as C  # noqa: E402
import odcinek3 as O3  # noqa: E402
import odcinek4 as O4  # noqa: E402
import odcinek5 as O5  # noqa: E402
import plan_brama as P  # noqa: E402
import plan_pokoj as Z  # noqa: E402
import rekwizyty2 as K2  # noqa: E402
import rekwizyty3 as K3  # noqa: E402
import rekwizyty4 as K4  # noqa: E402
import rekwizyty6 as K6  # noqa: E402
import rezyser as R  # noqa: E402
from czasy6 import DNI, LEKTOR, T, UJECIA, krople  # noqa: E402,F401
from film import gl, imp, klucze, odc, rad, szum, wej, wyj  # noqa: E402,F401
from odcinek2 import crycket, dlon, lok, mowa  # noqa: E402,F401
from odcinek4 import nitka_miedzy  # noqa: E402
from odcinek5 import baza, bez_oczu, blik_oczu, kier_do, petla_pas, ustaw  # noqa: E402,F401
from rekwizyty4 import wloczka_klatka  # noqa: E402

F.SZKIC = float(opcja("--gest", "1.0"))
KL = R.KL
SC, SB, ST = 0.8, 0.95, 1.22                                                              # skale: Crycket, babcia, tata
CHLOD, CIEPLO, TURKUS = "9FBEFF", "FFB870", "46E6D6"
Q, X, Y, O = K6.Q, (1, 0, 0), (0, 1, 0), (0, 0, 1)
CZESCI = {2: (2, 4.2, 5.58), 22: (2, 5.58, 6.50), 23: (2, 6.50, 8.7), 4: (4, 12.0, 16.05), 24: (4, 16.05, 17.3), 25: (4, 17.3, 18.6), 6: (6, 23.9, 26.05), 26: (6, 26.05, 28.9),
          9: (9, 38.6, 42.0), 29: (9, 42.0, 44.4), 11: (11, 48.4, 49.75), 31: (11, 49.75, 52.0), 12: (12, 52.0, 54.6), 32: (12, 54.6, 57.4), 13: (13, 57.4, 59.7), 33: (13, 59.7, 61.5), 34: (13, 61.5, 65.1)}
KOLEJNOSC = [1, 2, 22, 23, 3, 4, 24, 25, 5, 6, 26, 7, 8, 9, 29, 10, 11, 31, 12, 32, 13, 33, 34]


def odswiez():
    bpy.context.view_layer.update()


def drzewo6(N, zywe=40, srodek=(90, 1.6), las=True, omin=(), moc=120, gwozdzie=True, gestosc=1.0, bez=(), wiatr=1.0, podloga=14, **sw):
    """Cały plan pustego drzewa; zwraca (krzesło, luneta, okular, kierunek lunety, światło latarni)."""
    K6.wnetrze()
    K6.sciany_rysunkow(N, zywe, srodek, gestosc=gestosc, bez=bez, wiatr=wiatr)
    if gwozdzie:
        K6.gwozdzie7()
    kt = K6.kat_taty(N, moc)
    K6.swiatla(N, **sw)
    K6.na_podlodze(1, podloga, omin)
    if las:
        K6.swiat_za_progiem()
    return kt


def blocky(N, fn):
    S = K2.slime()
    O3.slime_w(S, N, fn)
    return S


def blocky_stoi(poz, kier=0.0, blask=0.12, moc=22):
    """Spokojny Blocky: oddech, mruganie i listek."""
    return lambda t: dict(poz=poz, kier=kier, wys=1 + 0.014 * math.sin(t * 3), blask=blask, moc=moc, usta=(0.5, 0.18), mrug=imp(t % 2.7, 1.9, 0.16), patrz=(0, 0.012), listek=(5 * math.sin(t * 2.2), 3 * math.sin(t * 1.7)))


def w_cieniu(aktor, *swieca):
    """Aktor jest samą sylwetką: oświetlają go tylko wskazane światła; oczy tlą się własnym blaskiem."""
    kol = bpy.data.collections.new("w_cieniu")
    for q in aktor["B"]["root"].children_recursive:
        if q.type != "EMPTY":
            kol.objects.link(q)
    for q in kol.collection_objects:
        q.light_linking.link_state = "EXCLUDE"
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o not in swieca and not o.light_linking.receiver_collection:
            o.light_linking.receiver_collection = kol


def tata(gest=0.7):
    """Tata z kanką po mleku na głowie: tylko w tle i w cieniu."""
    return C.zbuduj("tata", "tata", ST, "tata", gest)


# ------------------------------------------------------------------ 1. ściany z rysunków
def u1(N, D):
    """Czerwona włóczka napina się z brzękiem; mały kot stoi w wieży z setek rysunków, kamera podnosi się za jego wzrokiem."""
    br = T["brzek"] - D
    drzewo6(N, 60, (90, 2.0), omin=((-0.42, 0.62, 0.95), (0.92, 1.35, 0.95), (0.1, -1.5, 0.5)), wiatr=lambda t: 1.0 + 1.6 * imp(t, 0.2, 1.4))
    cr = crycket(1.3)
    pe, kon = petla_pas(cr, 0.10)
    wl = K4.wloczka(60, 0.032, 170)

    def gra(t):
        j = imp(t, br, 0.36)
        g = gl(t, 0.55, 2.0)
        p = dict(poz=(-0.42, 0.62 + 0.10 * (1 - gl(t, br, br + 0.16)), 0.03 * j), kier=184 - 5 * g, tulow=(-7 * j - 5 * g, 0, 0), ogon=C.OGON_DOL)
        p["glowa"] = (klucze(t, (0, 2), (br, 2), (br + 0.12, -6), (0.55, 4), (2.0, 30), (N / KL, 33)), klucze(t, (0.5, 0), (1.6, -5), (3.4, 6)), 0)
        p["siegL"], p["siegP"] = (0.52 + 0.10 * j, -0.34, 0.16 + 0.22 * j), (-0.52 - 0.10 * j, -0.34, 0.16 + 0.22 * j)
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (4, 4)), (br, (4, 4)), (br + 0.1, (30, 24)), (0.8, (0, 0)))
        return p

    def pk(kl, t, K):
        odswiez()
        k0 = K["B"]["biodra"].matrix_world @ kon
        na = gl(t, br - 0.12, br)
        dr = 0.030 * math.exp(-max(0, t - br) / 0.22) * math.sin((t - br) * 75) * (t > br)
        pk_ = nitka_miedzy(k0, (0.40, -3.6, 0.22), 0.34 * (1 - na) + 0.03 + dr, 60, 0.04 * (1 - na), t)
        wloczka_klatka(wl, kl, [Vector((q.x, q.y, max(0.05, q.z))) for q in pk_])
    G.graj(cr, gra, N, ziarno=2, po=pk, zycie=0.5, wiatr=0.5)
    blocky(N, lambda t: dict(blocky_stoi((0.92, 1.35, 0.02), 190, 0.30, 34)(t), wys=1 + 0.10 * math.sin(math.pi * odc(t, 0.5, 0.8)) + 0.014 * math.sin(t * 3)))
    R.swiatlo("AREA", (1.7, -1.6, 2.6), (-0.4, 0.6, 1.4), 120, CIEPLO, 0.9).visible_camera = False
    G.kamera(N, lambda t: dict(poz=(0.34 - 0.03 * t, -2.86 + 0.05 * t, 0.60 + 0.03 * t), cel=(0.02, 1.7, klucze(t, (0, 1.75), (0.45, 1.80), (2.4, 4.15), (N / KL, 4.40))), ogn=klucze(t, (0, 22), (2.4, 19.5), (N / KL, 19.0)), przysl=3.4, ostrosc=(-0.4, 1.2, 1.6), reka=0.14, przechyl=klucze(t, (0, -1.5), (N / KL, 1.5))),
             ((br, 0.030, 0.12),))


# ------------------------------------------------------------------ 2. krzesło, koc, luneta
def u2(N, D):
    """Puste krzesło w świetle latarni: ktoś tu siedział tysiące wieczorów."""
    drzewo6(N, 24, (240, 1.6), omin=((0.0, -0.6, 0.6),), moc=150)
    R.swiatlo("AREA", (0.9, 0.9, 3.2), (-0.8, -1.9, 0.9), 150, CIEPLO, 0.4).visible_camera = False
    G.kamera(N, lambda t: dict(poz=(0.22 - 0.10 * t, 0.62 - 0.22 * t, 1.62), cel=(-0.80, -2.0, 1.02), ogn=27 + 1.6 * t, przysl=1.6, ostrosc=(-0.86, -1.8, 1.0), reka=0.14))


def u22(N, D):
    """Koc z tych samych łatek co jego kołdra; łapka sprawdza, czy jest jeszcze ciepły."""
    ko = T["koc"] - D
    drzewo6(N, 10, (250, 1.8), las=False, omin=((0.18, -2.02, 0.95),))
    cr = crycket(1.6)
    PK = Vector((-0.58, -2.22, 1.14))

    def gra(t):
        w = gl(t, ko - 0.22, ko + 0.12)
        p = dict(poz=(0.18, -2.02, 0), kier=-88, tulow=(8 + 4 * w, 0, 0), ogon=C.OGON_DOL)
        G.dlon_do(p, SC, "P", tuple(PK + Vector((0.16, 0.10, 0.10)) * (1 - w) + Vector((0, 0, -0.10)) * gl(t, ko + 0.15, N / KL)))
        p["siegL"], p["biegunP"], p["biegunL"] = (0.50, -0.40, 0.10), (-0.9, 0.3, -0.5), (0.9, 0.3, -0.5)
        p["glowa"] = (-10, 8, 4)
        p["oczy"] = dict(zamk=0.30, dol=0.10, z=-0.04, x=0.02, zrenica=0.13)
        p["brwi"], p["usta"] = (0.10, 0.10, -16), 0.05
        p["uchoL"] = p["uchoP"] = (10, 22)
        return p
    G.graj(cr, gra, N, ziarno=2, zycie=0.4)
    R.swiatlo("AREA", (-0.7, -0.1, 2.7), (-0.7, -2.1, 1.1), 170, CIEPLO, 0.8).visible_camera = False
    G.kamera(N, lambda t: dict(poz=(-0.62 + 0.05 * t, 0.42 - 0.12 * t, 1.06), cel=(-0.62, -2.1, 1.10), ogn=44 + 2.4 * t, przysl=1.6, ostrosc=(-0.62, -2.10, 1.16), reka=0.12))


def u23(N, D):
    """Przykłada oko do lunety: księżyc wpada przez nią na jego twarz."""
    za = T["zaglada"] - D
    _, _, ok, d, _ = drzewo6(N, 16, (150, 1.9), las=False, moc=90, ksiezyc=0.7)
    cr = crycket(1.6)
    dx = Vector((d.x, d.y, 0)).normalized()
    bok = Vector((-dx.y, dx.x, 0))                                                        # w lewo od patrzącego
    kier = kier_do(dx.x, dx.y)
    baza_ = Vector((ok.x, ok.y, 0)) - dx * 0.86 + bok * 0.36                              # prawe oko wypada przy okularze

    def gra(t):
        w = gl(t, za - 0.62, za - 0.05)
        p = dict(poz=tuple(baza_ - dx * 0.34 * (1 - w)), kier=kier + 10 * (1 - w), biodra=(0, 0, -0.17 * w), tulow=(-2 + 6 * w, 0, 0), ogon=C.OGON)
        p["glowa"] = (klucze(t, (0, 3), (za - 0.6, 5), (za, -4)), klucze(t, (0, -10), (za, 0)), klucze(t, (0, 4), (za, -4)))
        G.dlon_do(p, SC, "P", tuple(ok + Vector(d) * 0.42 + Vector((0, 0, -0.15)) - bok * 0.10), gl(t, za - 0.80, za - 0.20), (-0.5, -0.5, 0.3))
        p["siegL"] = (0.44, -0.50, 0.30)
        p["biegunP"], p["biegunL"] = (-0.9, 0.2, -0.7), (0.9, 0.3, -0.6)
        p["oczy"] = dict(zamk=klucze(t, (0, 0.08), (za - 0.1, 0.16), (N / KL, 0.0)), dol=0.06, z=0.0, zrenica=klucze(t, (0, 0.13), (za, 0.13), (za + 0.4, 0.07)))
        p["brwi"] = klucze(t, (0, (0.08, 0.08, -6)), (za, (0.02, 0.10, 6)), (N / KL, (0.10, 0.14, -8)))
        p["usta"] = klucze(t, (0, 0.05), (za + 0.2, 0.05), (N / KL, 0.16))
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (6, 8)), (za, (14, 10)), (N / KL, (0, 0)))
        return p
    G.graj(cr, gra, N, ziarno=2, mrug=(0.35,), zycie=0.4)
    s = R.swiatlo("SPOT", tuple(ok + Vector(d) * 0.02), tuple(ok - Vector(d) * 0.6), 0, "BFD8FF", 0.02, nazwa="z_lunety")
    s.data.spot_size, s.data.spot_blend = rad(70), 0.4
    G.swiatlo_klatki(s, N, lambda t: 16 * gl(t, za - 0.35, za))
    R.swiatlo("AREA", (-2.2, 0.6, 3.1), (-1.0, -0.8, 1.9), 80, CHLOD, 0.8).visible_camera = False
    G.kamera(N, lambda t: dict(poz=(-2.74 + 0.02 * t, -0.72 - 0.04 * t, 2.00), cel=(-1.05, -0.98, 1.88), ogn=24.5 + 1.0 * t, przysl=1.8, ostrosc=tuple(ok - Vector(d) * 0.2 - bok * 0.2), reka=0.12))


# ------------------------------------------------------------------ 3. moje okno
def u3(N, D):
    """Widok przez lunetę: rozmyta plama światła wyostrza się w okno jego pokoju z tą samą kołdrą na łóżku."""
    os_ = T["ostrosc"] - D
    M = Z.mat()
    ty = F.m_tekstura("tynk6", "tynk", 0.6, (0.42, 0.50, 0.66), 1.0, (0.6, 0.95), 0.5, 0.02)
    be = M["belka"]
    w, h = 1.86, 2.24
    for nx, nz, sx, sz_ in ((-3.45, 0, 5.0, 9.0), (3.45, 0, 5.0, 9.0), (0, 3.15, 1.92, 4.0), (0, -3.15, 1.92, 4.0)):       # ściana domu z otworem okna
        F.obiekt("sciana6", F.siatka("sciana6", *F.klocek(sx, 0.34, sz_, 0.02, 2), ty), None, (nx, 0, nz))
    for x in (-1.62, 1.62):
        F.obiekt("belka6", F.siatka("belka6", *F.klocek(0.34, 0.20, 9.0, 0.04, 3), be), None, (x, -0.20, 0))
    for z in (-1.95, 1.86):
        F.obiekt("belka6p", F.siatka("belka6p", *F.klocek(9.0, 0.20, 0.34, 0.04, 3), be), None, (0, -0.22, z))
    Z.okno(M, (0, -0.06, 0), 0, w, h, krople=False)
    # pokój: ściana, podłoga, łóżko z łatkową kołdrą i lampka
    cie = F.m_tekstura("sciana_p6", "tynk", 0.7, (1.0, 0.74, 0.50), 1.0, (0.6, 0.95), 0.4, 0.01)
    for poz, r in (((0, 3.6, 0.4), (6.4, 0.1, 5.0)), ((-3.1, 1.9, 0.4), (0.1, 3.6, 5.0)), ((3.1, 1.9, 0.4), (0.1, 3.6, 5.0)), ((0, 1.9, 2.9), (6.4, 3.6, 0.1))):
        F.obiekt("pokoj6", F.siatka("pokoj6", *F.klocek(*r, 0.01, 1), cie), None, poz)
    F.obiekt("pokoj6d", F.siatka("pokoj6d", *F.klocek(6.4, 3.6, 0.1, 0.01, 1), M["podloga"]), None, (0, 1.9, -2.05))
    lo = Z.lozko(M, (0.45, 2.05, -1.72), 70)
    lo.scale = (0.92,) * 3
    for o in bpy.data.objects:
        if o.name.startswith("koldra"):
            o.scale = (1.0, 1.0, 1.0)
    la, pl, sw = Z.latarnia(None, (-0.52, 1.5, 1.35), 0.9, 330)
    Z.migotaj([pl], sw, -1, N, 330, 0.5, None, 3)
    sk, pls, _ = Z.swieca((0.62, 0.10, -1.22), 0.34, 0.07), None, None                      # świeczka na parapecie: ktoś wciąż czeka
    p2 = Z.plomien(sk[0], (0, 0, 0.36), 0.20, 2.0, 5)
    s2 = R.swiatlo("POINT", (0.62, 0.02, -0.72), moc=14, kolor="FFB262", rozm=0.05)
    Z.migotaj([p2], s2, -1, N, 14, 0.8, None, 6)
    R.swiatlo("AREA", (0.6, 0.9, 2.4), (0.2, 2.2, -0.8), 130, "FFC890", 0.9).visible_camera = False
    R.swiatlo("AREA", (2.6, -4.6, 5.0), (0, 0, 0), 2600, CHLOD, 2.0).visible_camera = False
    R.swiat("16233F", 0.8)
    R.mgla((0, -5, 0), (9, 9, 9), 0.012, "A9BBDD", 0.4)
    # brzegi deski w bramie: dziura po sęku, przez którą idzie wzrok, i czarny tubus lunety
    ds = F.m_tekstura("deska6", "deski", 0.7, (0.55, 0.40, 0.32), 0.7, (0.5, 0.9), 0.6, 0.03)
    KY, LUN = -13.0, 92.0
    for x in (-1.50, 1.50):
        F.obiekt("brama6", F.siatka("brama6", *F.klocek(1.6, 0.12, 9.0, 0.04, 2), ds), None, (x, -6.0, 0), (0, 2 * x, 0))
    n = 96
    r0, r1 = 0.97 * 10.125 / LUN * 1.10, 1.3
    v = [(r * math.cos(a), 0, r * math.sin(a)) for r in (r0, r1) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    ob = F.obiekt("tubus6", F.siatka("tubus6", v, f, F.m_gladki("czern", "010203", 1.0)))
    kr = F.obiekt("tubus6r", F.siatka("tubus6r", *F.torus(r0 + 0.002, 0.0035, n, 8), F.m_gladki("mosiadz6", "A8742C", 0.30, 1.0, szum_sk=14)))

    def kam(t):
        dr = 1 - 0.7 * gl(t, os_, os_ + 0.6)
        return dict(poz=(0, KY, 0.0), cel=(0.10 * math.sin(t * 1.9 + 0.5) * dr + 0.34 * (1 - gl(t, 0.0, os_ + 0.1)), 0, 0.02 + 0.08 * math.sin(t * 2.6) * dr), ogn=LUN + 3.0 * t, przysl=0.35, ostrosc=klucze(t, (0, 2.2), (os_ - 0.25, 2.8), (os_, 9.0), (os_ + 0.18, 16.0), (os_ + 0.40, 14.3)), reka=0.0)
    for kl in range(-1, N + 3):                                                              # tubus jest przyklejony do kamery
        k = kam((kl - 1) / KL)
        d = (Vector(k["cel"]) - Vector(k["poz"])).normalized()
        for q in (ob, kr):
            q.location, q.rotation_quaternion = Vector(k["poz"]) + d * 1.10, Vector((0, 1, 0)).rotation_difference(d)
            q.scale = (LUN / k["ogn"],) * 3
            F.nagraj(q, kl, sk=True)
    G.kamera(N, kam)


# ------------------------------------------------------------------ 4. rysunek na każdy dzień
def dzien_na(d):
    """Chwila, w której licznik pokazuje dzień d."""
    a, b = T["licznik"]
    return a + (b - a) * (d / DNI) ** (1 / 2.6)


SERIA = (("lozko", 1), ("okno", 63), ("pierwsze_kroki", 298), ("czeka", 812), ("skok", 1533), ("babcia", 2188))


def u4(N, D):
    """Wzdłuż sznura z rysunkami, dzień po dniu; za nimi, w otwartych drzwiach, ktoś się pochyla i zagląda."""
    drzewo6(N, 30, (-90, 2.4), gwozdzie=False)
    x0, kr = 2.00, 0.62
    ka = [((2.9 - (x0 - kr * i)) / 5.8, "rys_%s.png" % n) for i, (n, _) in enumerate(SERIA)]
    ka += [((2.9 - (x0 - kr * (len(SERIA) + i))) / 5.8, "rys_%s.png" % n) for i, n in enumerate(("e4_u14_0028",))]
    K6.sznur((2.9, -0.35, 2.36), (-2.9, -0.35, 2.36), ka, 0.05, 0.46, N, 4, 180)
    a, b = (q - D for q in T["tata1"])
    ta = tata(0.7)
    pkt = [(0.0, x0 + 0.30)] + [(dzien_na(d) - D, x0 - kr * i) for i, (_, d) in enumerate(SERIA)]
    pkt += [(N / KL, x0 - kr * 5.45)]

    def xk(t):                                                                            # gładko: średnia z sąsiednich chwil
        return sum(float(np.interp(t + o, [q[0] for q in pkt], [q[1] for q in pkt])) for o in np.linspace(-0.22, 0.22, 9)) / 9

    def gt(t):
        w = gl(t, a, a + 0.45) * (1 - gl(t, b - 0.40, b + 0.05))
        p = dict(poz=(1.75 - 1.60 * w, -5.05 + 0.10 * w, -1.50), kier=180 - 4 * w, tulow=(10 * w, 0, 5 - 14 * w), ogon=C.OGON)
        p["glowa"] = (4 - 6 * w, 6 * (1 - w), -9 * w)
        p["oczy"] = dict(zamk=0.05, zrenica=0.12)
        return p
    G.graj(ta, gt, N, ziarno=5, mrug=(a + 0.62,), zycie=0.5)
    s = R.swiatlo("AREA", (-1.2, -6.6, 2.6), (0.3, -4.4, 1.2), 160, TURKUS, 1.2, nazwa="za_tata")
    s.visible_camera = False
    R.swiatlo("AREA", (0.4, 1.9, 3.0), (0, -0.35, 1.9), 70, "FFD8A8", 1.6).visible_camera = False
    w_cieniu(ta, s)
    blik_oczu(ta, (0.5, -1.2, 2.3), (0.3, -4.2, 1.6), 30, 0.25)
    G.kamera(N, lambda t: dict(poz=(xk(t), 1.05, 1.52), cel=(xk(t) - 0.04, -0.35, 1.72), ogn=33, przysl=2.0, ostrosc=1.42, reka=0.12, przechyl=1.2 * math.sin(t * 1.3)))


def u24(N, D):
    """Garnek na głowie, a obok dzień później: garnek dalej na głowie. Mała łapa próbuje zasłonić."""
    ga = T["garnek"] - D
    drzewo6(N, 14, (-90, 2.2), gwozdzie=False)
    K6.sznur((2.9, -0.35, 2.36), (-2.9, -0.35, 2.36), [((2.9 - x) / 5.8, "rys_%s.png" % n) for x, n in ((0.90, "czeka"), (0.35, "garnek"), (-0.19, "garnek_spi"), (-0.88, "patyk"))], 0.05, 0.48, N, 5, 180)
    cr = crycket(1.4)

    def gra(t):
        w = K6.F.back(t, ga + 0.20, ga + 0.46, 1.2)                                        # wyskakuje spod kadru i zasłania się cały
        p = dict(poz=(-0.16, 0.16, -1.16 - 1.2 * (1 - w)), kier=-4, tulow=(3, 0, 0), ogon=C.OGON_DOL)
        p["glowa"] = (4, 0, 4 * math.sin(t * 16) * gl(t, ga + 0.4, ga + 0.5))
        mach = 0.10 * math.sin(t * 19)
        p["siegL"], p["siegP"] = (0.34, -0.34, 0.74 + mach), (-0.34, -0.34, 0.74 - mach)
        p["biegunL"], p["biegunP"] = (0.9, 0.2, -0.2), (-0.9, 0.2, -0.2)
        p["uchoL"] = p["uchoP"] = (20 - 16 * w, 10)
        return p
    G.graj(cr, gra, N, ziarno=2, zycie=0.4)
    R.swiatlo("AREA", (0.6, 1.9, 3.0), (0, -0.35, 1.9), 120, "FFD8A8", 1.4).visible_camera = False
    G.kamera(N, lambda t: dict(poz=(0.06 - 0.02 * t, 2.62 - 0.06 * t, 1.92), cel=(0.0, -0.35, 1.94), ogn=49 + 2 * t, przysl=2.0, ostrosc=(0, -0.38, 2.0), reka=0.14, przechyl=-2))


def u25(N, D):
    """Zawstydzony Crycket tuli zdarty rysunek; Blocky obok trzęsie się ze śmiechu."""
    ws = T["wstyd"] - D
    drzewo6(N, 14, (90, 1.7), las=False, omin=((-0.24, 0.62, 0.9), (0.74, 0.50, 0.95)))
    cr = crycket(1.6)
    ka = K6.kartka("rys_garnek.png", 0.46, zgi=0.12, ziarno=3, nazwa="wstyd")

    def gra(t):
        w = gl(t, ws - 0.10, ws + 0.22)
        p = dict(poz=(-0.24, 0.62, 0.0), kier=-6, tulow=(5 + 3 * w, 0, 0), ogon=C.OGON_DOL)
        p["siegL"], p["siegP"] = (0.17, -0.70, 0.30 + 0.12 * w), (-0.17, -0.70, 0.20 + 0.12 * w)
        p["biegunL"], p["biegunP"] = (0.9, 0.3, -0.7), (-0.9, 0.3, -0.7)
        p["glowa"] = (2 - 9 * w, klucze(t, (0, 0), (ws, 0), (ws + 0.3, 12)), 5 * w)
        p["oczy"] = dict(zamk=klucze(t, (0, 0.0), (ws, 0.05), (ws + 0.3, 0.30)), dol=0.10 + 0.18 * w, x=klucze(t, (0, 0.0), (ws, 0.0), (ws + 0.2, -0.05), (ws + 0.75, -0.05), (ws + 0.95, 0.04)), z=-0.01, zrenica=0.09)
        p["brwi"] = klucze(t, (0, (0.10, 0.10, -10)), (ws + 0.2, (0.12, 0.12, -22)))
        p["usta"] = 0.03
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (8, 10)), (ws, (10, 20)), (ws + 0.3, (16, 74)))
        return p

    def pk(kl, t, K):
        odswiez()
        c = (dlon(K, "L") + dlon(K, "P")) / 2
        ka.location = c + lok(K, (0, -0.07, 0.30))
        ka.rotation_quaternion = K["B"]["root"].matrix_world.to_quaternion() @ Q(X, 10) @ Q(Y, 5)
        F.nagraj(ka, kl)
    G.graj(cr, gra, N, ziarno=2, mrug=(ws + 0.10,), po=pk, zycie=0.5)
    blocky(N, lambda t: dict(poz=(0.83, 0.50, 0.02 + 0.05 * abs(math.sin(t * 15))), kier=12, wys=1 + 0.07 * math.sin(t * 30), blask=0.30, moc=30, usta=(0.95, 0.75 + 0.25 * math.sin(t * 30)), mrug=0.75, patrz=(0, 0), fala=0.5 * math.sin(t * 30), listek=(12 * math.sin(t * 30), 0)))
    R.swiatlo("AREA", (1.3, -2.0, 2.7), (-0.2, 0.5, 1.7), 130, CIEPLO, 1.0).visible_camera = False
    R.swiatlo("AREA", (-2.0, 0.0, 2.9), (-0.2, 0.6, 1.7), 90, CHLOD, 0.9).visible_camera = False
    blik_oczu(cr, (0.6, -1.8, 2.7), (-0.2, 0.3, 2.0), 5, 0.22)
    G.kamera(N, lambda t: dict(poz=(0.22, -2.62 + 0.10 * t, 1.62), cel=(0.10, 0.6, 1.42), ogn=25.0 + 0.9 * t, przysl=1.8, ostrosc=(-0.2, 0.15, 1.9), reka=0.12))


# ------------------------------------------------------------------ 5. głos taty
def u5(N, D):
    """Pierwszy rysunek spada Blocky’emu na głowę; Blocky zapala się turkusem i mówi głosem taty: „Good night, bud. Same time tomorrow.”"""
    sp, za, ga = T["spada"] - D, T["zapala"] - D, T["gasnie"] - D
    la = sp + 0.98                                                                        # ląduje
    drzewo6(N, 18, (90, 1.4), las=False, moc=70, omin=((0.46, 0.34, 0.95), (-0.6, 0.6, 1.0)))
    st_ = LEKTOR["ojciec"] - D
    BE = ((0.03, 0.16, 0.8), (0.22, 0.22, 0.8), (0.56, 0.30, 0.9), (1.46, 0.30, 1.0), (1.78, 0.22, 0.9), (2.04, 0.08, 0.5), (2.12, 0.16, 0.8), (2.28, 0.24, 0.6))
    BL = Vector((0.53, 0.34, 0.02))
    S = K2.slime()
    gora = 2 * K2.SH

    def zar(t):
        return gl(t, za, za + 0.40) * (1 - gl(t, ga, ga + 0.5))

    def wys(t):
        return 1 + 0.012 * math.sin(t * 3) - 0.16 * imp(t, la, 0.26) + 0.05 * imp(t, la + 0.2, 0.25) + 0.05 * mowa(t, st_, BE)

    def sl(t):
        mo = mowa(t, st_, BE)
        z = zar(t)
        return dict(poz=tuple(BL), kier=-10, wys=wys(t), blask=0.12 + 1.15 * z, moc=78, usta=(0.55 + 0.25 * mo, 0.18 + 0.85 * mo), mrug=max(imp(t, la, 0.30), 0.35 * z), patrz=(-0.012 * (1 - z), 0.03 * gl(t, sp, sp + 0.3)), listek=(-10 * gl(t, la, la + 0.1), 0))
    O3.slime_w(S, N, sl)
    ka = K6.kartka("rys_lozko.png", 0.56, zgi=0.04, ziarno=2, przesw=0.5, nazwa="dzien1")
    H = 0.56 * 1.25
    KON = BL + Vector((-0.02, -0.10, 0))
    for kl in range(-1, N + 3):
        t = (kl - 1) / KL
        u = odc(t, sp, la)
        kol = (1 - u)
        c = KON + Vector((0.42 * math.sin(u * 9.5) * kol, 0.10 * math.cos(u * 7) * kol, 0))
        z = 3.9 - (3.9 - gora * wys(t) - H * 0.985) * (1 - (1 - u) ** 1.25)
        dr = 5 * math.exp(-max(0, t - la) / 0.3) * math.sin((t - la) * 26) * (t > la)
        q = Q(O, -10 + 18 * kol * math.sin(u * 8)) @ Q(Y, 26 * kol * math.cos(u * 9.5) + 2.0 * math.sin(t * 1.2)) @ Q(X, 9 + 30 * kol * math.sin(u * 7 + 1) + dr)
        dol = c + Vector((0, 0, z - H * 0.985))
        ka.location, ka.rotation_quaternion = dol + q @ Vector((0, 0, H * 0.985)), q
        F.nagraj(ka, kl)
    cr = crycket(1.5)

    def gra(t):
        z = zar(t)
        p = dict(poz=(-0.74, 0.78, 0), kier=36, biodra=(0, 0.10, -0.46), stopaL=(0.40, -0.46, 0), stopaP=(-0.40, -0.46, 0), tulow=(3 + 3 * z, 0, 0), ogon=C.OGON_DOL)
        p["siegL"], p["siegP"] = (0.34, -0.66, -0.06 + 0.26 * gl(t, st_ + 1.0, st_ + 1.9)), (-0.34, -0.60, -0.12)
        p["biegunL"], p["biegunP"] = (0.9, 0.3, -0.5), (-0.9, 0.3, -0.5)
        p["glowa"] = (klucze(t, (0, 4), (sp, 6), (sp + 0.35, 22), (la, -2), (za + 0.3, -1), (ga, 2)), klucze(t, (0, 0), (la, 5), (N / KL, 8)), klucze(t, (0, 0), (za, 0), (st_ + 1.2, 7)))
        p["oczy"] = dict(zamk=klucze(t, (0, 0.10), (la, 0.12), (za, 0.12), (za + 0.25, 0.0), (st_ + 1.6, 0.16), (ga + 0.3, 0.42)), dol=klucze(t, (0, 0.06), (st_, 0.06), (st_ + 1.4, 0.26)), x=0.02, z=klucze(t, (0, 0.03), (la, -0.01)), zrenica=klucze(t, (0, 0.11), (za, 0.11), (za + 0.4, 0.165)))
        p["brwi"] = klucze(t, (0, (0.06, 0.06, -6)), (za, (0.08, 0.08, -8)), (st_ + 0.5, (0.14, 0.14, -20)))
        p["usta"] = klucze(t, (0, 0.05), (za, 0.05), (za + 0.4, 0.18), (st_ + 2.0, 0.06))
        p["usmiech"] = 0.35 * gl(t, st_ + 1.0, st_ + 2.0)
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (6, 8)), (za, (6, 8)), (za + 0.2, (0, 0)), (st_ + 1.6, (8, 22)))
        return p
    G.graj(cr, gra, N, ziarno=2, mrug=(0.10, la + 0.25, st_ + 1.35, ga + 0.15), zycie=0.5)
    tu = R.swiatlo("AREA", (0.42, -0.05, 1.0), (-0.5, 0.45, 1.55), 0, TURKUS, 0.5, nazwa="glos_taty")
    tu.visible_camera = False
    G.swiatlo_klatki(tu, N, lambda t: 26 * zar(t) * (0.85 + 0.25 * mowa(t, st_, BE)))
    zt = R.swiatlo("POINT", tuple(BL + Vector((0, 0.16, gora + 0.30))), moc=0, kolor=TURKUS, rozm=0.06, nazwa="za_kartka")
    G.swiatlo_klatki(zt, N, lambda t: 9 * zar(t) * (0.8 + 0.4 * mowa(t, st_, BE)))
    R.swiatlo("AREA", (-2.2, -0.9, 2.7), (-0.4, 0.5, 1.4), 70, CHLOD, 1.0).visible_camera = False
    G.kamera(N, lambda t: dict(poz=(0.02, -2.72 + 0.11 * t, 1.20 + 0.012 * t), cel=(0.0, 0.6, klucze(t, (0, 1.42), (sp + 0.2, 1.50), (la, 0.96), (N / KL, 0.94))), ogn=26.0 + 0.7 * t, przysl=2.0, ostrosc=(0.0, 0.10, 1.2), reka=0.12))


# ------------------------------------------------------------------ 6. siedem gwoździ
def swiatlo_gwozdzi(moc=150):
    s = R.swiatlo("AREA", (-0.6, 0.6, 3.9), (0.05, 3.0, 2.2), moc, "FFCF96", 1.0, nazwa="gwozdzie_sw")
    s.visible_camera = False
    return s


def u6(N, D):
    """Mały kot siedzi pod ścianą; nad jego uszami siedem jasnych prostokątów i siedem gwoździ."""
    drzewo6(N, 26, (90, 1.0), las=False, moc=110, omin=((0.0, 1.1, 0.8), (0.85, 1.1, 0.9)))
    swiatlo_gwozdzi(210)
    cr = crycket(1.4)

    def gra(t):
        p = dict(poz=(0.02, 1.15, 0), kier=180, biodra=(0, 0.10, -0.46), stopaL=(0.40, -0.46, 0), stopaP=(-0.40, -0.46, 0), tulow=(-4, 0, 0), ogon=C.OGON_DOL)
        p["glowa"] = (15, klucze(t, (0, 14), (0.4, 12), (1.9, -14)), klucze(t, (0, 0), (1.9, 4)))      # wodzi głową od pierwszego do ostatniego
        p["siegL"], p["siegP"] = (0.36, -0.60, -0.10), (-0.36, -0.60, -0.10)
        p["biegunL"], p["biegunP"] = (0.9, 0.3, -0.5), (-0.9, 0.3, -0.5)
        p["uchoL"] = p["uchoP"] = (4, 6 + 26 * gl(t, 1.0, 2.0))
        return p
    G.graj(cr, gra, N, ziarno=2, zycie=0.5)
    blocky(N, lambda t: dict(blocky_stoi((0.98, 1.20, 0.02), 190, 0.10, 20)(t), wys=0.97 + 0.012 * math.sin(t * 3)))
    G.kamera(N, lambda t: dict(poz=(0.10 - 0.03 * t, -2.30 + 0.16 * t, 3.42 - 0.03 * t), cel=(0.0, 3.0, 2.12 + 0.03 * t), ogn=29 + 1.0 * t, przysl=2.4, ostrosc=(0, 2.9, 2.2), reka=0.12))


def u26(N, D):
    """Z bliska: oderwane paski z numerami urodzin i czubkami świeczek; na każdym o jedną więcej."""
    drzewo6(N, 22, (90, 2.2), las=False, moc=90, wiatr=0.6)
    swiatlo_gwozdzi(150)

    def w(t):
        x = -0.98 + 1.96 * (0.06 + 0.90 * t / (N / KL))
        return x, float(np.interp(x, [q[0] for q in K6.GWOZDZIE[:4]], [q[1] for q in K6.GWOZDZIE[:4]]))
    G.kamera(N, lambda t: dict(poz=(w(t)[0] * 0.90, 1.66, w(t)[1] - 0.20), cel=(w(t)[0], 3.02, w(t)[1] - 0.12), ogn=36, przysl=1.4, ostrosc=1.40, reka=0.10))


# ------------------------------------------------------------------ 7. kamienny palec
def bez_reszty(S, strona="L"):
    """Widać tylko rękę Strażnika: reszta ciała stoi za pniem i nie może rzucać cienia do środka."""
    reka = set(S["B"]["ramie" + strona].children_recursive)
    for o in S["B"]["root"].children_recursive:
        if o.type != "EMPTY" and o not in reka:
            o.hide_render = True


SIEDZ = K6.KRZ + Vector((0.05, 0.14, K6.SIED + 0.03))                                     # środek siedziska: tu leży nowy rysunek


def na_siedzisku(h):
    """Położenie i obrót kartki leżącej na siedzisku rysunkiem do góry, dołem ku pokojowi."""
    q = Q(O, K6.KRZ_K)
    return SIEDZ + q @ Vector((0, h / 2, 0)), q @ Q(X, -90)


def u7(N, D):
    """Wdech, „DA—” i kamienny palec na ustach: „Shhh. The dark hears every word.” Za jego plecami łapa w pręgi kładzie coś na krześle."""
    wd, kr, pa, kd, co = (T[k] - D for k in ("wdech", "krzyk", "palec", "kladzie", "cofa"))
    la, lb = (q - D for q in T["lapa"])
    drzewo6(N, 14, (-90, 2.4), gwozdzie=False, moc=130, omin=((0.36, 0.10, 0.98),), pyl=50)
    cr = crycket(1.6)
    DA = ((0.02, 0.40, 1.35),)
    PC = Vector((0.36, 0.10, 0))
    st_ = LEKTOR["c07"] - D

    def gra(t):
        mo = mowa(t, st_, DA) * (t < pa + 0.03)
        w = gl(t, wd - 0.10, kr - 0.12)
        b = gl(t, pa - 0.05, pa + 0.13)
        p = dict(poz=tuple(PC), kier=180, tulow=(-9 * w * (1 - b) - 3 * b, 0, 0), ogon=C.OGON)
        p["siegL"], p["siegP"] = (0.46 - 0.10 * b, -0.44, 0.04 + 0.16 * w + 0.10 * b), (-0.46 + 0.10 * b, -0.44, 0.04 + 0.16 * w + 0.10 * b)
        p["biegunL"], p["biegunP"] = (0.9, 0.3, -0.5), (-0.9, 0.3, -0.5)
        p["glowa"] = (klucze(t, (0, 2), (wd, 2), (kr - 0.10, 13), (pa - 0.05, 9), (pa + 0.13, -4), (pa + 0.5, 2), (N / KL, 3)), klucze(t, (0, 0), (pa + 0.8, 0), (pa + 1.6, 4)), 0)
        p["oczy"] = dict(zamk=klucze(t, (0, 0.12), (wd, 0.12), (kr - 0.12, 0.42), (kr, 0.10), (pa + 0.02, 0.0), (N / KL, 0.03)), dol=0.06, x=klucze(t, (0, 0), (pa + 0.45, 0.0), (pa + 0.7, -0.035), (pa + 2.4, -0.035), (pa + 2.6, 0.0)), z=klucze(t, (0, 0.0), (pa, 0.0), (pa + 0.12, -0.05), (pa + 0.6, 0.055), (N / KL, 0.05)), zrenica=klucze(t, (0, 0.12), (pa, 0.12), (pa + 0.12, 0.05), (pa + 1.8, 0.075)))
        p["brwi"] = klucze(t, (0, (0.05, 0.05, -4)), (kr, (0.02, 0.02, 10)), (pa + 0.1, (0.16, 0.16, -22)))
        p["usta"] = max(0.05 + 0.10 * w * (1 - b), mo)
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (4, 4)), (kr, (10, 6)), (pa, (10, 6)), (pa + 0.12, (50, 32)), (N / KL, (36, 26)))
        return p
    MO = {}

    def pk(kl, t, K):
        odswiez()
        MO[kl] = K["B"]["glowa"].matrix_world @ Vector((0, -C.GD - 0.20, 0.30))
    G.graj(cr, gra, N, ziarno=2, mrug=(0.10, pa + 1.55, pa + 3.6), po=pk, zycie=0.4)
    S = K3.straznik(0.5, korona=False)
    ks, gs = Vector((0.90, 0.08, -0.42)), Vector((-0.45, -0.35, -0.80))      # bardziej z boku niż z góry: palec pod okiem, nie na nim

    def st(t):
        k = max(1, min(N, int(round(t * KL)) + 1))
        u = wej(t, pa - 0.30, pa) if t < pa else 1.0
        od = gl(t, co, co + 0.42)
        c = MO.get(k, MO[1]) + Vector((-1.5, 0.0, 1.6)) * (1 - u) + Vector((-1.4, 0.0, 1.5)) * od + Vector((0.004 * math.sin(t * 9), 0, 0.006 * math.sin(t * 7)))
        return dict(poz=(-3.20, -1.65, -1.50), kier=90, rekaL=O3.palec_do(c, ks, -gs, "L", 1), palceL=(0.92, 0.02, 0.86, 0.95, 0.9))
    O3.straz(S, N, st)
    bez_reszty(S)
    # łapa w pręgi: od progu do krzesła i z powrotem
    L = G.lapa_zza_bramy(1.0, 1.22)
    ka = K6.kartka("rys_teraz.png", 0.44, zgi=0.03, ziarno=8, polysk=0.9, nazwa="nowa")
    H = 0.44 * 1.25
    p0, q0 = na_siedzisku(H)
    PR0, PR1 = Vector((0.36, -4.45, 0.95)), Vector((-0.46, -2.12, 0.93))
    for kl in range(-1, N + 3):
        t = (kl - 1) / KL
        u = gl(t, la, kd - 0.12) * (1 - gl(t, kd + 0.22, lb))
        c = PR0.lerp(PR1, u) + Vector((0, 0, 0.16 * math.sin(math.pi * u) - 0.10 * gl(t, kd - 0.25, kd) * (1 - gl(t, kd + 0.05, kd + 0.35)) + 0.012 * math.sin(t * 5)))
        G.lapa_klatka(L, kl, tuple(c), -151, 6 + 6 * gl(t, kd - 0.3, kd), 0, 0.42 * (1 - gl(t, kd, kd + 0.12)) + 0.10, 10, 6)
        odswiez()
        pw = L["dlon"].matrix_world @ Vector((0, -0.02, -0.24))
        s = gl(t, kd - 0.10, kd + 0.05)
        tr = pw + Vector((0, 0, -0.07)) + q0 @ Vector((0, 0, H * 0.30))
        ka.location, ka.rotation_quaternion = tr.lerp(p0, s), (q0 @ Q(X, 10 * (1 - s))).normalized()
        ka.hide_render = t < la - 0.1
        ka.keyframe_insert("hide_render", frame=kl)
        F.nagraj(ka, kl)
    R.swiatlo("AREA", (1.7, 2.3, 3.0), (0.3, 0.5, 1.8), 120, CIEPLO, 1.0).visible_camera = False
    R.swiatlo("AREA", (-2.2, 1.6, 3.4), (0.3, 0.5, 1.8), 130, CHLOD, 1.0).visible_camera = False
    R.swiatlo("AREA", (0.2, -1.2, 2.9), (-0.8, -2.0, 0.6), 46, "FFC890", 0.6).visible_camera = False
    blik_oczu(cr, (0.6, 2.7, 2.9), (0.3, 0.6, 2.0), 5, 0.20)
    G.kamera(N, lambda t: dict(poz=(-0.85 + 0.02 * t, 2.72 - 0.02 * t, 1.78), cel=(klucze(t, (0, 0.20), (la - 0.2, 0.18), (la + 0.7, -0.02)), 0, klucze(t, (0, 1.72), (la, 1.70), (la + 0.8, 1.56))), ogn=23.5 + 0.35 * t, przysl=1.5,
                               ostrosc=klucze(t, (0, 2.05), (la + 0.25, 2.05), (la + 0.62, 4.55), (lb - 0.05, 4.55), (lb + 0.30, 2.05))), ((pa, 0.030, 0.12),))


# ------------------------------------------------------------------ 8. tego tu nie było
def u8(N, D):
    """Z progu, oczami kogoś, kto przed chwilą wyszedł: szelest, Crycket się odwraca, na krześle leży świeża kartka."""
    sz, ob, bi = T["szelest"] - D, T["obrot"] - D, T["bierze"] - D
    drzewo6(N, 24, (90, 1.8), las=False, moc=120, omin=((0.36, 0.1, 0.9), (-0.42, -1.02, 0.9)))
    swiatlo_gwozdzi(110)
    cr = crycket(1.4)
    H = 0.44 * 1.25
    ka = K6.kartka("rys_teraz.png", 0.44, zgi=0.03, ziarno=8, polysk=0.9, nazwa="nowa")
    p0, q0 = na_siedzisku(H)
    A0, A1 = Vector((0.36, 0.10, 0)), Vector((-0.42, -1.02, 0))
    k1 = kier_do(*(SIEDZ - A1).to_2d())
    t0, t1 = ob + 0.62, bi - 0.34

    def gra(t):
        o = gl(t, ob, ob + 0.52)
        kr = kier_do(*(A1 - A0).to_2d())
        p = G.marsz(tuple(A0), kr, (A1 - A0).length / (2 * 1.9 * SC * (t1 - t0)), 1.9, SC, t, t0, t1, 0.0, 1.0)
        w = gl(t, t1 - 0.25, t1 + 0.10)
        p["kier"] = 180 + (kr - 180 if kr > 0 else kr + 180) * o + (k1 - kr) * w
        s = gl(t, bi - 0.42, bi)
        p["tulow"] = (p["tulow"][0] + 26 * s, 0, 0)
        p["biodra"] = tuple(Vector(p["biodra"]) + Vector((0, 0.10 * s, -0.16 * s)))
        p["glowa"] = (klucze(t, (0, 2), (ob, 3), (ob + 0.5, -4), (t1, -9), (bi, -4)), klucze(t, (0, 0), (sz + 0.02, 0), (sz + 0.18, -24), (ob + 0.4, -6), (t1, 0)), 0)
        p["oczy"] = dict(zamk=klucze(t, (0, 0.05), (ob + 0.5, 0.0), (bi, 0.16)), dol=0.08, z=klucze(t, (0, 0), (ob + 0.6, -0.03)), zrenica=0.10)
        p["brwi"] = (0.12, 0.12, -14)
        p["usta"] = 0.10
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (30, 24)), (sz, (30, 24)), (sz + 0.10, (-4, 0)), (bi, (6, 6)))
        if s > 0:
            G.dlon_do(p, SC, "P", tuple(SIEDZ + Vector((0.12, 0.28, 0.08 + 0.46 * gl(t, bi + 0.02, N / KL)))), s)
            G.dlon_do(p, SC, "L", tuple(SIEDZ + Vector((0.34, 0.10, 0.10 + 0.46 * gl(t, bi + 0.02, N / KL)))), s)
        return p

    def pk(kl, t, K):
        odswiez()
        u = gl(t, bi - 0.10, bi + 0.16)
        c = (dlon(K, "P") + dlon(K, "L")) / 2 + Vector((-0.10, -0.04, 0.02))
        ka.location = p0.lerp(c + q0 @ Vector((0, 0, H * 0.55)), u)
        ka.rotation_quaternion = q0 @ Q(X, 24 * gl(t, bi, N / KL)) if t >= sz + 0.25 else q0 @ Q(X, 5 * math.sin((t - sz) * 40) * gl(t, sz - 0.05, sz) * (1 - gl(t, sz + 0.05, sz + 0.25)))
        F.nagraj(ka, kl)
    G.graj(cr, gra, N, ziarno=2, mrug=(ob + 0.12, t1 - 0.1), po=pk, zycie=0.4)
    R.swiatlo("AREA", (0.9, -2.2, 3.0), (-0.3, -0.8, 1.3), 120, "FFD2A0", 0.9).visible_camera = False
    R.swiatlo("SPOT", (-0.2, -1.0, 2.9), tuple(SIEDZ), 260, "FFE2B8", 0.25).visible_camera = False       # świeża kartka jest najjaśniejsza w kadrze
    G.kamera(N, lambda t: dict(poz=(0.42 - 0.02 * t, -5.20 + 0.10 * t, 1.50), cel=(-0.36, -0.4, klucze(t, (0, 1.30), (N / KL, 1.16))), ogn=33 + 0.6 * t, przysl=2.0, ostrosc=klucze(t, (0, (0.3, -0.3, 1.9)), (ob + 0.5, (0.2, -0.4, 1.9)), (ob + 0.95, tuple(SIEDZ))), reka=0.22))


# ------------------------------------------------------------------ 9–10. to ja, od tyłu; YOU GOT SO BIG
def schowaj_glowe(K):
    """Kamera patrzy oczami postaci: zostają same łapy, bo z bliska przecinałaby głowę i tułów."""
    lapy = set(K["B"]["ramieL"].children_recursive) | set(K["B"]["ramieP"].children_recursive)
    for o in K["B"]["root"].children_recursive:
        if o.type != "EMPTY" and o not in lapy:
            o.hide_render = True


def z_bliska():
    """Po G.kamera: w widoku z oczu łapy zaczynają się tuż przy obiektywie i nie mogą być przecięte."""
    bpy.context.scene.camera.data.clip_start = 0.12


def w_lapach(N, D, plik, tyl=None, obrot=None, drzy=None, w=0.60, poz=(-0.10, -0.62, 0)):
    """Kartka przed oczami Crycketa (głowa schowana, kamera jest nim); obrot(t) 0..1 = odwracanie na drugą stronę, drzy(t) = drżenie łap."""
    cr = crycket(1.6)
    ka = K6.kartka(plik, w, tyl=tyl, zgi=0.05, ziarno=12, polysk=1.0, jasno=0.92, nazwa="w_lapach")
    H = w * 1.25
    PK = Vector(poz)
    sr = PK + Vector((0, 0.80, 1.40))                                                     # środek dolnego brzegu

    def rozw(t):
        o = obrot(t) if obrot else 0.0
        return 0.21 - 0.15 * math.sin(math.pi * o)

    def dr(t, i):
        return Vector((0.004 * math.sin(t * 31 + i * 2), 0, 0.006 * math.sin(t * 37 + i))) * (drzy(t) if drzy else 0.25)

    def gra(t):
        p = dict(poz=tuple(PK), kier=180, tulow=(4, 0, 0), ogon=C.OGON)
        for i, (s, zn) in enumerate((("L", -1), ("P", 1))):                               # patrzy w +Y, więc jego lewa jest po naszej lewej
            G.dlon_do(p, SC, s, tuple(sr + Vector((zn * rozw(t), -0.05, 0.05)) + dr(t, i)))
        p["biegunL"], p["biegunP"] = (0.9, 0.2, -0.8), (-0.9, 0.2, -0.8)
        return p

    def pk(kl, t, K):
        o = obrot(t) if obrot else 0.0
        q = Q(X, -17 + 5 * math.sin(math.pi * o)) @ Q(O, 180 * o) @ Q(Y, 1.5 * math.sin(t * 1.3))
        ka.location, ka.rotation_quaternion = sr + q @ Vector((0, 0, H - 0.03)) + dr(t, 0.5) + Vector((0, 0.03, 0)), q
        F.nagraj(ka, kl)
    G.graj(cr, gra, N, ziarno=2, po=pk, zycie=0.6)
    schowaj_glowe(cr)
    return cr, ka, sr, H


def u9(N, D):
    """Świeży tusz jeszcze błyszczy: na rysunku stoi on sam, od tyłu, pod tą ścianą."""
    bl = T["blyszczy"] - D
    drzewo6(N, 30, (90, 1.9), las=False, moc=110)
    swiatlo_gwozdzi(120)
    cr, ka, sr, H = w_lapach(N, D, "rys_teraz.png")
    # kropla tuszu, która jeszcze spływa
    kr = F.obiekt("kropla6", F.siatka("kropla6", *F.superel((0.011, 0.007, 0.016), 2.0, 10), F.m_gladki("tusz6", "0B0A12", 0.05, polysk=1.0)), ka)
    sm = F.obiekt("smuga6", F.siatka("smuga6", *F.superel((0.006, 0.003, 0.5), 3.0, 8), F.m_gladki("tusz6", "0B0A12", 0.05, polysk=1.0)), ka)
    for kl in range(-1, N + 3):
        t = (kl - 1) / KL
        u = 0.20 * gl(t, bl - 0.2, bl + 1.6) ** 1.2
        y = -0.012 - 0.05 * ((0.36 + u) / H) ** 2
        kr.location = (0.085, y, -0.36 - u)
        sm.location, sm.scale = (0.085, y + 0.006, -0.36 - u / 2), (1, 1, max(0.001, u))
        F.nagraj(kr, kl), F.nagraj(sm, kl, sk=True)
    s = R.swiatlo("AREA", (-1.4, -0.6, 3.0), tuple(sr + Vector((0, 0, 0.3))), 0, "FFE2B8", 0.35, nazwa="polysk")
    s.visible_camera = False
    for kl in range(-1, N + 3):                                                              # błysk przesuwa się po mokrych kreskach
        t = (kl - 1) / KL
        s.location = (-1.5 + 3.0 * gl(t, bl - 0.7, bl + 0.9), 0.75, 3.1)
        s.keyframe_insert("location", frame=kl)
    s.data.energy = 60
    R.swiatlo("AREA", (0.9, -1.8, 2.9), tuple(sr + Vector((0, 0, 0.3))), 60, "FFD8A8", 0.9).visible_camera = False
    G.kamera(N, lambda t: dict(poz=(-0.10, -1.16 + 0.05 * t, 2.12 - 0.01 * t), cel=(-0.10, 0.35, 1.70), ogn=30 + 1.4 * t, przysl=1.7, ostrosc=tuple(sr + Vector((0, 0.06, 0.34))), reka=0.14))
    z_bliska()


def u29(N, D):
    """Rozumie: „…From one minute ago.” Zagląda ponad kartką i powoli obraca ucho ku drzwiom za plecami."""
    ro = T["rozumie"] - D
    drzewo6(N, 14, (-90, 2.4), gwozdzie=False, moc=130, omin=((0.10, -0.40, 0.9),))
    cr = crycket(1.6)
    ka = K6.kartka("rys_teraz.png", 0.50, zgi=0.05, ziarno=12, nazwa="tylem", przesw=0.3)

    def gra(t):
        w = gl(t, ro + 0.55, ro + 1.25)
        p = dict(poz=(0.10, -0.40, 0), kier=180, tulow=(3, 0, 0), ogon=C.OGON)
        p["siegL"], p["siegP"] = (0.19, -0.80, 0.34), (-0.19, -0.80, 0.34)
        p["biegunL"], p["biegunP"] = (0.9, 0.2, -0.7), (-0.9, 0.2, -0.7)
        p["glowa"] = (klucze(t, (0, -9), (ro, -9), (ro + 0.30, 2), (N / KL, 3)), 9 * w, 3 * w)
        p["oczy"] = dict(zamk=klucze(t, (0, 0.30), (ro, 0.28), (ro + 0.25, 0.0)), dol=0.05, x=0.05 * w, z=klucze(t, (0, -0.05), (ro, -0.05), (ro + 0.25, 0.01)), zrenica=klucze(t, (0, 0.13), (ro + 0.1, 0.13), (ro + 0.4, 0.05)))
        p["brwi"] = klucze(t, (0, (0.05, 0.05, -8)), (ro + 0.3, (0.16, 0.16, -20)))
        p["usta"] = klucze(t, (0, 0.05), (ro + 0.2, 0.05), (ro + 0.6, 0.18))
        p["uchoL"] = klucze(t, (0, (6, 6)), (ro + 0.4, (0, 0)), (ro + 0.8, (20, 40)))
        p["uchoP"] = klucze(t, (0, (6, 6)), (ro + 0.55, (0, 0)), (ro + 0.95, (20, 40)))
        return p

    def pk(kl, t, K):
        odswiez()
        c = (dlon(K, "L") + dlon(K, "P")) / 2
        ka.rotation_quaternion = K["B"]["root"].matrix_world.to_quaternion() @ Q(O, 180) @ Q(X, -66)          # prawie płasko: napisu z tyłu jeszcze nie widać
        ka.location = c + Vector((0, 0.04, 0.0)) + ka.rotation_quaternion @ Vector((0, 0, 0.50 * 1.25 - 0.10))
        F.nagraj(ka, kl)
    G.graj(cr, gra, N, ziarno=2, mrug=(0.35,), po=pk, zycie=0.4)
    R.swiatlo("AREA", (1.7, 2.0, 3.0), (0.1, 0.1, 1.8), 130, CIEPLO, 1.0).visible_camera = False
    R.swiatlo("AREA", (-2.2, 1.2, 3.2), (0.1, 0.1, 1.8), 100, CHLOD, 1.0).visible_camera = False
    blik_oczu(cr, (0.6, 2.5, 2.9), (0.1, 0.1, 2.0), 5, 0.20)
    G.kamera(N, lambda t: dict(poz=(-0.10, 2.62 - 0.10 * t, 1.92), cel=(0.02, 0, 1.70), ogn=25 + 1.4 * t, przysl=1.5, ostrosc=(0.1, 0.12, 1.95), reka=0.12))


def u10(N, D):
    """Odwraca kartkę: YOU GOT SO BIG. Trzy sekundy ciszy, łapy zaczynają drżeć, na papier spada kropla."""
    od = T["odwraca"] - D
    drzewo6(N, 30, (90, 1.9), las=False, moc=100, pyl=40)
    swiatlo_gwozdzi(90)
    cr, ka, sr, H = w_lapach(N, D, "rys_teraz.png", "tyl.png", lambda t: gl(t, od - 0.12, od + 0.42), lambda t: 0.25 + 1.1 * gl(t, od + 1.3, od + 2.6))
    lz = od + 2.35                                                                        # łza ląduje na papierze
    pl = F.obiekt("mokre6", F.siatka("mokre6", *F.superel((0.024, 0.0007, 0.021), 2.0, 14), F.m_gladki("mokre6", "BDAE92", 0.16, polysk=0.6)), ka, (-0.25, 0.036, -0.43))
    m = F.m_gladki("lza", "DDF4FF", 0.02, przezr=0.85, polysk=1.0)
    lo = F.obiekt("lza6", F.siatka("lza6", *F.superel((0.017, 0.017, 0.024), 2.0, 10), m))
    for kl in range(-1, N + 3):
        t = (kl - 1) / KL
        pl.scale = (max(0.001, wyj(t, lz, lz + 0.5)),) * 3
        F.nagraj(pl, kl, sk=True)
        odswiez()
        c = ka.matrix_world @ Vector((-0.25, 0.05, -0.43))
        lo.location = c + Vector((0, -0.03, 4.9 * max(0.0, lz - t) ** 2))
        lo.scale = (1.0 if lz - 0.35 < t < lz else 0.001,) * 3
        F.nagraj(lo, kl, sk=True)
    R.swiatlo("AREA", (0.9, -1.8, 2.9), tuple(sr + Vector((0, 0, 0.3))), 78, "FFD8A8", 0.9).visible_camera = False
    G.kamera(N, lambda t: dict(poz=(-0.10, -1.16 + 0.03 * t, 2.12 - 0.01 * t), cel=(-0.10, 0.35, 1.70), ogn=30 + 1.7 * t, przysl=1.7, ostrosc=tuple(sr + Vector((0, 0.06, 0.34))), reka=0.10))
    z_bliska()


# ------------------------------------------------------------------ 11. gwizdanie za progiem i klapka
def u11(N, D):
    """Za progiem ktoś gwiżdże kołysankę; Crycket wybiega."""
    wy = T["wybiega"] - D
    drzewo6(N, 20, (-90, 2.4), gwozdzie=False, moc=120, podloga=0)
    cr = crycket(1.3)
    V, TE = 3.3, 3.7
    x0, y0 = 0.42, 0.55

    def gra(t):
        u = max(0.0, t - (wy - D * 0) + 0.05)
        p = G.marsz((x0, y0, 0), kier_do(-0.36, -3.4), V / (2 * TE * SC), TE, SC, t, wy - 0.05, 99.0, 0.0, 1.3)
        p["tulow"] = (14 * gl(t, wy - 0.1, wy + 0.1), 0, 0)
        p["glowa"] = (6, 0, 0)
        p["siegP"], p["siegL"] = (-0.36, -0.56 + 0.2 * math.sin(t * 23), 0.16), (0.36, -0.56 - 0.2 * math.sin(t * 23), 0.16)      # łokcie przy sobie: mieści się w drzwiczkach
        p["uchoL"] = p["uchoP"] = (34, 22)
        return p
    G.graj(cr, gra, N, ziarno=2, zycie=0.2, wiatr=-1.8)
    R.swiatlo("AREA", (0.2, -4.6, 2.4), (0, -2.0, 0.2), 240, TURKUS, 0.9, nazwa="mokry_blask").visible_camera = False
    R.swiatlo("AREA", (1.2, 2.2, 2.8), (0.2, -0.6, 1.2), 170, CIEPLO, 1.0).visible_camera = False
    G.kamera(N, lambda t: dict(poz=(-0.80, 2.60 - 0.25 * t, 0.70), cel=(0.10, -3.0, 1.02), ogn=25 + 1.0 * t, przysl=2.0, ostrosc=klucze(t, (0, (0, -1.2, 0.6)), (0.6, (0, -3.0, 0.8))), reka=0.26))


SG = 1.75                                                                                 # następna brama jest większa od pierwszej


def brama_krowa(M):
    """Następna brama: wrota z dziurą na wielką klapkę w żelaznej ramie, nad nią emaliowany znak z krową. Zwraca zawias klapki (oś X, + = na zewnątrz ku −Y)."""
    stare = set(bpy.data.objects)
    P.mur(M, -7.0, 7.0, 7.0)
    W = P.wrota(M, True, False)
    for o in [W["deska"]] + list(W["deska"].children_recursive):
        o.hide_render = True
    k = F.pusty("brama_k")
    x, w, h = P.DZ
    y = 0.150                                                                             # lico wrót
    for (dx, dz), (a, b) in zip(((0, h + 0.05), (-w / 2 - 0.03, h / 2), (w / 2 + 0.03, h / 2)), ((w + 0.24, 0.11), (0.11, h + 0.10), (0.11, h + 0.10))):
        F.obiekt("rama_k", F.siatka("rama_k", *F.klocek(a, 0.10, b, 0.018, 3), M["zelazo"]), None, (x + dx, y - 0.02, dz))
        for u in (-0.4, 0.4):
            F.obiekt("nit_k", F.siatka("nit_k", *F.superel((0.026, 0.024, 0.026), 2, 6), M["zelazo"]), None, (x + dx + (u * a if a > b else 0), y - 0.075, dz + (0 if a > b else u * b)))
    z = F.pusty("klapka", None, (x, y - 0.03, h - 0.015))
    F.obiekt("klapka_d", F.siatka("klapka_d", *F.klocek(w - 0.05, 0.055, h - 0.05, 0.022, 3), F.m_tekstura("klapka6", "deski", 0.55, (0.80, 0.42, 0.26), 1.05, (0.3, 0.8), 0.7, 0.03, roznica=0.2)), z, (0, 0, -(h - 0.05) / 2 - 0.01))
    for dz in (0.16, 0.62):
        F.obiekt("klapka_o", F.siatka("klapka_o", *F.klocek(w - 0.09, 0.030, 0.065, 0.010, 2), M["zelazo"]), z, (0, -0.036, -dz))
    F.obiekt("klapka_u", F.siatka("klapka_u", *F.torus(0.055, 0.013, 24, 8), M["zelazo"]), z, (0, -0.062, -0.40), (12, 0, 0))
    zn = K6.kartka("krowa.png", 0.50, 0.50, zgi=0.0, ziarno=1, polysk=0.6, jasno=0.95, nazwa="krowa")
    zn.location = (x + 0.02, y - 0.115, h + 0.72)
    zn.rotation_quaternion = Q(Y, -5)
    F.obiekt("krowa_t", F.siatka("krowa_t", *F.klocek(0.53, 0.035, 0.53, 0.015, 3), M["zelazo"]), zn, (0, 0.028, -0.25))
    for o in set(bpy.data.objects) - stare - {k}:
        if o.parent is None:
            o.parent = k
    k.scale = (SG,) * 3
    return z


def las_bramy(N, gest=150, moc=900):
    """Leśna ziemia przed następną bramą, pnie i świecące muchomory po bokach."""
    K3.podloze(-9, 9, -18, 0.6, ((-4.2, 3.2, -6.6, -0.3),), gest, 0.10, 0.05)
    for i, (x, y, r) in enumerate(((-5.6, -3.4, 1.2), (4.6, -2.6, 1.1), (5.8, -7.0, 1.3), (-6.4, -8.5, 1.4))):
        K3.pien(x, y, r, 15, 50 + i, nagi=True)
    for i, (x, y, h, r, za) in enumerate(((1.10, -0.75, 1.05, 0.56, 70), (1.75, -1.25, 0.62, 0.36, 30), (-2.75, -0.85, 0.80, 0.45, 50), (-3.35, -1.50, 0.46, 0.26, 18), (0.62, -1.35, 0.32, 0.19, 9))):
        K3.grzyb((x, y, 0.0), h, r, ("C23A2A", "7A2A6E", "B3242E")[i % 3], TURKUS, (4 * (-1) ** i, 3), 120 + i, 7, 1.0, za)
    R.mgla((0, -6, 4), (18, 22, 9), 0.030, "8FD8DC", 0.35)
    R.swiatlo("AREA", (-5.0, -8.0, 9.0), (-0.8, 0, 2.0), moc, CHLOD, 1.8).visible_camera = False
    R.swiatlo("AREA", (4.5, -6.0, 5.0), (-0.6, 0, 1.5), moc * 0.35, "BFE0FF", 1.6).visible_camera = False
    R.swiat("0B1826", 0.30)
    K3.pylki(N, (-4, 3), (-7, -0.6), (0.2, 4.5), 60, 0.012, bez=())


def u31(N, D):
    """Koniec pręgowanego ogona znika w klapce ze znakiem krowy; klapka jeszcze się buja."""
    kl0 = T["klapka"] - D
    M = P.mat()
    z = brama_krowa(M)
    las_bramy(N)
    ta = tata(0.9)
    XK = P.DZ[0] * SG
    K_ = [0.46, 0.856, 1.196, 1.489, 1.741]                                                # kolejne klapnięcia ze ścieżki dźwiękowej (dzwiek6.klapka)

    def gt(t):
        u = wej(t, kl0 + 0.12, kl0 + 0.44)
        p = dict(poz=(XK + 0.05 * math.sin(t * 16) * (1 - u), 0.62 + 2.2 * u, 0.0), kier=180, tulow=(34, 0, 0), biodra=(0, 0, -0.66), ogon=[(2, 0), (0, 5), (4, -10), (40, 16 * math.sin(t * 15)), (34, 10)])
        return p
    G.graj(ta, gt, N, ziarno=5, zycie=0.2)
    for o in ta["B"]["root"].children_recursive:                                            # widać tylko ogon; reszta jest już po drugiej stronie
        if o.type != "EMPTY" and "_ogon" not in o.name:
            o.hide_render = True
    for kl in range(-1, N + 3):
        t = (kl - 1) / KL
        s = t - kl0
        if s < 0:                                                                          # opada i opiera się na ogonie (pierwsze klapnięcie w dźwięku)
            kat = 58 - 20 * gl(t, 0.0, kl0)
        elif s < K_[0]:                                                                    # ogon wyślizguje się spod niej, klapka uderza o próg
            kat = 38 + 4 * math.sin(math.pi * min(1, s / 0.16)) - 42 * gl(s, 0.26, K_[0]) + 4 * gl(s, 0.30, K_[0])
        else:                                                                              # i buja się coraz krócej, w rytmie skrzypnięć
            i = sum(s >= q for q in K_) - 1
            a, b = K_[i], K_[i + 1] if i + 1 < len(K_) else K_[i] + 0.3
            kat = 17 * 0.62 ** i * math.sin(math.pi * min(1.0, (s - a) / (b - a)))
        z.rotation_quaternion = Q(X, -kat + 0.5 * math.sin(kl * 1.7))                       # nigdy zupełnie nieruchoma: przy zerowym ruchu deska znikała na jedną klatkę
        F.nagraj(z, kl, loc=False)
    R.swiatlo("AREA", (XK + 0.4, 2.6, 1.3), (XK, 0.0, 0.5), 120, "FFC27A", 0.9, nazwa="za_klapka").visible_camera = False      # ciepło po drugiej stronie
    R.swiatlo("SPOT", (-2.6, -4.6, 4.8), (XK, 0.2, 2.0), 900, "DCE8FF", 0.4)
    R.swiatlo("AREA", (1.0, -3.4, 2.0), (XK, -0.8, 0.4), 34, "FFE0B0", 0.6).visible_camera = False                        # koniec ogona
    G.kamera(N, lambda t: dict(poz=(0.05 - 0.06 * t, -5.30 + 0.30 * t, 1.02 + 0.05 * t), cel=(XK + 0.06, 0.2, 1.58), ogn=34 + 1.4 * t, przysl=2.4, ostrosc=(XK, 0.1, 1.2), reka=0.18), ((kl0, 0.014, 0.10),))


# ------------------------------------------------------------------ 12. jedenasty krok
PNIAK = Vector((-0.35, 13.4, 0))                                                         # puste drzewo z otwartymi drzwiczkami, z którego właśnie wybiegł


def las_drogi(N, moc=640, gest=180, pyl=70):
    O3.las3(N, trawa=((-3.0, 3.0, 1.2, 10.8),), gest=gest, moc=moc, tyl=220, pyl=pyl, pyl_od=6.0, y0=-2.0, bez=(2, 3), zaglab=0.05, wolne=((0.3, -1.0, 0.0, 13.0, 1.7),))
    dr = O5.K5.drzewo_drzwi(tuple(PNIAK), 0)
    for kl in (-1, N + 3):
        O5.K5.drzwi_klatka(dr, kl, 104.0)
    return dr


def czerwona(*ob):
    """Włóczka zostaje czerwona także w turkusowym świetle."""
    cz = K4.m_wloczka().copy()
    zc = next(x for x in cz.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    zc.inputs["Sheen Weight"].default_value = 0.10
    cz.node_tree.links.new(zc.inputs["Base Color"].links[0].from_socket, zc.inputs["Emission Color"])
    zc.inputs["Emission Strength"].default_value = 0.35
    for o in ob:
        o.data.materials[0] = cz


def u12(N, D):
    """Biegnie prosto na nas; włóczka napina się i szarpie go w pasie. Do klapki został jeden krok."""
    sz = T["szarp"] - D
    las_drogi(N)
    cr = crycket(1.4)
    pe, kon = petla_pas(cr, 0.10)
    wl = K4.wloczka(70, 0.030, 200)
    czerwona(pe, wl)
    V, TE, Y1 = 3.5, 3.9, 4.30

    def gra(t):
        s = t - sz
        y = Y1 + V * max(0.0, sz - t)
        cof = 0.42 * gl(t, sz, sz + 0.11) - 0.30 * gl(t, sz + 0.20, sz + 0.62)
        p = G.marsz((0, 0, 0), 0, V / (2 * TE * SC), TE, SC, t, -1.0, sz, 0.0, 1.35)
        n = gl(t, sz + 0.22, sz + 0.62)                                                    # napiera jeszcze raz, z wyciągniętą łapą
        j = gl(t, sz - 0.02, sz + 0.07) * (1 - gl(t, sz + 0.18, sz + 0.42))
        p["poz"] = (0.10, y + cof, p["poz"][2] * (s < 0) + 0.10 * imp(t, sz + 0.02, 0.22))
        p["kier"] = 0
        p["tulow"] = (18 * (1 - j) * (1 - n) - 20 * j + 24 * n, 0, 0)
        if s > 0:
            kr = math.sin(t * 15) * n * (1 - gl(t, sz + 1.2, sz + 1.5))
            p["stopaL"], p["stopaP"] = (0.30, 0.10 + 0.20 * n + 0.12 * kr, 0.05 * max(0, kr)), (-0.30, 0.22 * n - 0.12 * kr, 0.05 * max(0, -kr))
            p["biodra"] = (0, 0.05 * j - 0.04 * n, -0.06 * n)
        p["siegP"] = tuple(Vector((-0.56, -0.40 + 0.25 * math.sin(t * 24) * (s < 0), 0.20)).lerp(Vector((-0.30, -1.02, 0.56 + 0.02 * math.sin(t * 13))), gl(t, sz - 0.02, sz + 0.12)))
        p["siegL"] = tuple(Vector((0.56, -0.40 - 0.25 * math.sin(t * 24) * (s < 0), 0.20)).lerp(Vector((0.50, -0.70, 0.10)), gl(t, sz, sz + 0.3)))
        p["biegunL"], p["biegunP"] = (0.9, 0.2, -0.5), (-0.9, 0.2, -0.5)
        p["glowa"] = (klucze(t, (0, 8), (sz, 8), (sz + 0.08, -12), (sz + 0.35, 14), (N / KL, 12)), 0, 5 * n)
        p["oczy"] = dict(zamk=klucze(t, (0, 0.0), (sz, 0.0), (sz + 0.05, 0.9), (sz + 0.22, 0.05), (N / KL, 0.12)), dol=0.08, zrenica=klucze(t, (0, 0.09), (sz + 0.2, 0.06), (N / KL, 0.13)))
        p["brwi"] = klucze(t, (0, (0.04, 0.04, 10)), (sz, (0.04, 0.04, 10)), (sz + 0.3, (0.14, 0.14, -20)))
        p["usta"] = klucze(t, (0, 0.55), (sz, 0.6), (sz + 0.08, 0.9), (sz + 0.6, 0.35), (N / KL, 0.15))
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (34, 22)), (sz, (34, 22)), (sz + 0.10, (-10, 0)), (sz + 0.5, (22, 20)))
        return p

    def pk(kl, t, K):
        odswiez()
        k0 = K["B"]["biodra"].matrix_world @ kon
        na = gl(t, sz - 0.14, sz)
        dr_ = 0.035 * math.exp(-max(0, t - sz) / 0.4) * math.sin((t - sz) * 60) * (t > sz)
        q = nitka_miedzy(k0, PNIAK + Vector((0.05, -2.0, 0.55)), 0.42 * (1 - na) + 0.015 + dr_, 70, 0.10 * (1 - na), t * 5)
        wloczka_klatka(wl, kl, [Vector((a.x, a.y, max(0.10, a.z))) for a in q])
    G.graj(cr, gra, N, ziarno=2, mrug=(sz + 1.25,), po=pk, zycie=0.3, wiatr=-1.6)
    G.pyl(N, (sz, sz + 0.06), (-0.5, 0.6), (4.2, 4.8), (0.02, 0.10), 40, 0.016, "4E6A2A", 6.0)
    R.swiatlo("AREA", (-2.0, 0.8, 3.2), (0.1, 4.4, 1.6), 200, "DCE8FF", 1.4).visible_camera = False
    R.swiatlo("AREA", (1.9, 1.2, 1.6), (0.1, 4.4, 1.6), 70, "FFC890", 1.0).visible_camera = False
    blik_oczu(cr, (0.5, 0.6, 2.8), (0.1, 4.0, 2.0), 8, 0.25)
    G.kamera(N, lambda t: dict(poz=(1.75 - 0.05 * t, 1.30 + 0.05 * t, 1.08), cel=(klucze(t, (0, -0.02), (sz, -0.06), (sz + 0.5, -0.16), (N / KL, -0.30)), 5.0, klucze(t, (0, 1.40), (sz, 1.48), (N / KL, 1.50))), ogn=klucze(t, (0, 25), (sz, 26), (N / KL, 28.0)), przysl=2.0, ostrosc=klucze(t, (0, 5.6), (sz, 3.1), (N / KL, 3.0)), reka=klucze(t, (0, 0.34), (sz + 0.3, 0.14))), ((sz, 0.050, 0.14),))


LZ = float(opcja("--lz", "0.02"))


def petla_punkty(pe):
    """Punkty pętli w pasie, w układzie bioder."""
    d = pe.data
    return [Vector(v.co[:3]) for v in (d.vertices if hasattr(d, "vertices") else d.splines[0].points)]


def u32(N, D):
    """„I needed eleven.” Łapki znajdują supeł, rozwiązują go i puszczają koniec włóczki."""
    su, ro, pu = T["supel"] - D, T["rozwiazuje"] - D, T["puszcza"] - D
    las_drogi(N, 560, pyl=60)
    cr = crycket(1.6)
    pe, kon = petla_pas(cr, 0.10)
    wl = K4.wloczka(60, 0.030, 170)
    wz = K4.wloczka(48, 0.027, 60, "supel6")                                              # prawdziwy supeł z tej samej włóczki: na przodzie pętli, w pasie
    czerwona(pe, wl)
    wz.data.materials[0] = wl.data.materials[0]
    prz = [v for v in petla_punkty(pe) if abs(v.x) < 0.14 and v.y < 0]
    SU = Vector((-0.04, min(v.y for v in prz) - 0.035, sum(v.z for v in prz) / len(prz)))
    PC = Vector((0.06, 4.45, 0))

    def gra(t):
        w = gl(t, 0.0, su + 0.06)
        po = gl(t, pu + 0.02, pu + 0.30)
        sk = 0.018 * math.sin(t * 21) * gl(t, su + 0.1, su + 0.3) * (1 - gl(t, ro - 0.1, ro))
        p = dict(poz=tuple(PC), kier=0, tulow=(5 - 5 * po, 0, 0), ogon=C.OGON)
        roz = 0.10 * gl(t, ro - 0.12, ro + 0.05)
        a = Vector((SU.x + 0.34 + roz + sk, SU.y - 0.02, SU.z + LZ)), Vector((SU.x - 0.34 - roz + sk, SU.y - 0.02, SU.z + LZ))
        p["siegL"] = tuple(Vector((0.52, -0.40, 0.10)).lerp(a[0], w * (1 - po)))
        p["siegP"] = tuple(Vector((-0.52, -0.40, 0.10)).lerp(a[1], w).lerp(Vector((-0.44, -0.80, 0.12)), gl(t, ro + 0.06, pu)))
        p["biegunL"], p["biegunP"] = (0.9, 0.3, -0.4), (-0.9, 0.3, -0.4)
        p["glowa"] = (klucze(t, (0, 2), (su - 0.1, -17), (0.95, -17), (1.20, 3), (ro - 0.35, 3), (ro - 0.1, -14), (pu, -8), (pu + 0.25, 6)), 0, klucze(t, (0, 4), (1.0, -3), (N / KL, 2)))
        p["oczy"] = dict(zamk=klucze(t, (0, 0.10), (su, 0.32), (0.95, 0.32), (1.18, 0.08), (ro - 0.3, 0.08), (ro, 0.32), (pu + 0.2, 0.12)), dol=0.10, z=klucze(t, (0, 0), (su, -0.05), (0.95, -0.05), (1.2, 0.0), (ro, -0.05), (pu + 0.2, 0.01)), zrenica=0.12)
        p["brwi"] = klucze(t, (0, (0.10, 0.10, -14)), (1.2, (0.04, 0.04, 4)), (pu + 0.2, (0.0, 0.0, 16)))
        p["usta"] = 0.04
        p["usmiech"] = 0.5 * gl(t, pu + 0.1, pu + 0.4)
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (20, 18)), (1.2, (8, 6)), (pu + 0.2, (0, 0)))
        return p

    def pk(kl, t, K):
        odswiez()
        u = gl(t, ro, ro + 0.30)
        pe.location = (0, 0, -0.95 * wej(t, ro, ro + 0.30))
        pe.scale = (1 + 0.25 * u, 1 + 0.25 * u, 1)
        F.nagraj(pe, kl, sk=True)
        k0 = K["B"]["biodra"].matrix_world @ kon
        mb, tr = K["B"]["biodra"].matrix_world, gl(t, su - 0.12, su + 0.05)
        lu = (1 + 0.35 * gl(t, su + 0.25, ro - 0.10)) * (1 - 0.85 * gl(t, ro - 0.14, ro + 0.03))   # łapki luzują supeł, potem jednym ruchem go prostują
        konce = [mb @ (SU + Vector((x_ * 0.10, -0.03, -0.17))).lerp(mb.inverted() @ (dlon(K, s_) + lok(K, (0, -0.02, 0.02))), tr) for x_, s_ in ((-1, "P"), (1, "L"))]
        sr = mb @ (SU + Vector((0.02 * math.sin(t * 21) * gl(t, su + 0.1, su + 0.3) * (1 - gl(t, ro - 0.1, ro)), 0, 0)))
        fig = [sr + lok(K, (lu * 0.070 * math.sin(f_) * (1 + 0.45 * math.cos(2 * f_)), -0.030 - 0.026 * math.cos(1.5 * f_), lu * 0.060 * math.sin(2 * f_))) for f_ in (2 * math.pi * i / 31 for i in range(32))]
        wloczka_klatka(wz, kl, [konce[0].lerp(fig[0], (i / 8) ** 0.8) for i in range(8)] + fig + [fig[-1].lerp(konce[1], ((i + 1) / 8) ** 1.25) for i in range(8)], t < ro + 0.05)
        reka = dlon(K, "P") + lok(K, (0, -0.05, -0.08))
        x = gl(t, ro - 0.02, ro + 0.10)
        a = k0.lerp(reka, x)
        s = max(0.0, t - pu)                                                                # puszczony koniec ucieka w głąb lasu
        kon2 = PNIAK + Vector((0.05, -2.0, 0.55))
        a = a + (kon2 - a).normalized() * min(8.0, 26 * s * s + 3 * s) + Vector((0.10 * math.sin(s * 30) * min(1, s * 6), 0, 0.35 * math.sin(min(1, s * 3) * math.pi) - 0.5 * min(1, s * 2.5)))
        bok = lok(K, (-0.62, 0.05, 0)) + K["B"]["biodra"].matrix_world.to_translation()
        q = nitka_miedzy(a, kon2, 0.10 + 0.10 * x, 60, 0.03 + 0.10 * min(1, s * 5), t * 4 + s * 20)
        if s <= 0:                                                                          # od pasa omija biodro, nie idzie przez ciało
            q = [w_ + (Vector((bok.x, w_.y, w_.z)) - w_) * math.exp(-((w_.y - bok.y) / 0.42) ** 2) for w_ in q]
        wloczka_klatka(wl, kl, [Vector((v.x, v.y, max(0.10, v.z))) for v in q])
    G.graj(cr, gra, N, ziarno=2, mrug=(1.08, pu + 0.12), po=pk, zycie=0.5)
    R.swiatlo("AREA", (-2.0, 0.8, 3.2), (0.1, 4.4, 1.6), 190, "DCE8FF", 1.4).visible_camera = False
    R.swiatlo("AREA", (1.9, 1.2, 1.4), (0.1, 4.4, 1.4), 80, "FFC890", 1.0).visible_camera = False
    blik_oczu(cr, (0.5, 0.6, 2.8), (0.1, 4.0, 2.0), 8, 0.25)
    G.kamera(N, lambda t: dict(poz=(0.22 - 0.02 * t, 0.95 + 0.10 * t, 1.42), cel=(0.04, 4.4, klucze(t, (0, 1.48), (su + 0.1, 1.32), (N / KL, 1.44))), ogn=33 + 1.2 * t, przysl=1.8, ostrosc=2.98, reka=0.12))


# ------------------------------------------------------------------ 13. BACK SOON
def u13(N, D):
    """Plac: włóczka robi się luźna; babcia zwija ją łapa za łapą i z dziury wyjeżdża kartka na sznurku."""
    zw, ka_ = T["zwija"] - D, T["kartka"] - D
    M, W = O4.arena(N, czern=True, y0=-16.0, gora=9.0, mgla=0.022, swiat=0.42)
    W["fio"].data.energy = 90
    A1 = Vector((-3.05, -1.85, 0))
    O4.trojka(N, lambda t: dict(poz=tuple(A1), kier=0, kor=(0, 0, 0), kor_rot=(0, 0, 0), puls=(1, 1, 1)),
              lambda i, t: dict(u=0.0, uszy=(14, 20), brwi=-2.0, szczeka=0.0, jezyk=0.0, glowa=(30 + 4 * math.sin(t * 2 + i), -i * 6 + 20, i * 4), szyja=(-40, 0, 0), oczy=dict(zamk=0.30, zrenica=0.12, dol=0.20, z=-0.02), ogon=[(32, -i * 70 if i else 0), (6, 0), (4, 0), (4, 0)]), 0.8)
    bb = O4.babcia(1.4)
    PB = Vector((0.95, -2.55, 0))
    wl = K4.wloczka(59, 0.034, 150)
    zwoj = K4.wloczka(90, 0.030, 190, "zwoj6")
    czerwona(wl, zwoj)
    ka = K6.kartka("dziecko.png", 0.56, zgi=0.08, ziarno=21, nazwa="back_soon", jasno=0.92)
    H = 0.56 * 1.25
    DZI = Vector((P.DZ[0], 0.20, 0.10))
    f = 2.1                                                                               # chwytów na sekundę

    def fala(t, i):
        u = (max(0.0, t - zw) * f / 2 + i * 0.5) % 1.0
        return u

    def gb(t):
        p = dict(poz=tuple(PB), kier=204, tulow=(8, 5 * math.sin(max(0, t - zw) * f * math.pi), 0), ogon=C.OGON_DOL)
        a = gl(t, zw - 0.1, zw + 0.15) * (1 - gl(t, ka_ + 0.35, ka_ + 0.6))
        for i, (s, zn) in enumerate((("L", 1), ("P", -1))):
            u = fala(t, i)
            w = 0.5 - 0.5 * math.cos(2 * math.pi * u)
            p["sieg" + s] = tuple(Vector((zn * 0.24, -0.70, 0.12)).lerp(Vector((zn * 0.18, -0.46 - 0.26 * w, 0.02 + 0.13 * math.sin(2 * math.pi * u))), a))
            p["biegun" + s] = (zn * 1.0, 0.2, -0.5)
        p["glowa"] = (klucze(t, (0, -4), (ka_, -8), (ka_ + 0.4, -16)), 0, 3)
        p["oczy"] = dict(zamk=klucze(t, (0, 0.24), (ka_, 0.20), (ka_ + 0.3, 0.05)), dol=0.12, z=-0.03, zrenica=0.12)
        p["brwi"] = klucze(t, (0, (0.05, 0.05, -10)), (ka_ + 0.3, (0.13, 0.13, -18)))
        p["usta"] = 0.03
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (14, 14)), (ka_, (10, 8)), (ka_ + 0.25, (0, 0)))
        return p

    def pb(kl, t, K):
        odswiez()
        a, b = dlon(K, "P"), dlon(K, "L")
        u = gl(t, ka_ - 0.10, N / KL)                                                       # kartka wyjeżdża z dziury i sunie po bruku
        cel = DZI + Vector((0, 0.9, 0)) if t < ka_ - 0.10 else DZI + Vector((0, 0.5, 0)) + (Vector((0.42, -1.75, 0.10)) - DZI - Vector((0, 0.5, 0))) * u
        cel.z = max(0.07, cel.z)
        q = nitka_miedzy(a, cel, 0.16 + 0.22 * (1 - gl(t, zw, zw + 0.3)), 44, 0.03, t * 3)
        l2 = nitka_miedzy(b, a, 0.10, 8)
        l3 = [b + Vector((0.02 * math.sin(i), -0.01 * i, -0.11 * i)) for i in range(1, 9)]
        wloczka_klatka(wl, kl, [Vector((v.x, v.y, max(0.05, v.z))) for v in l3[::-1] + l2 + q[1:]])
        kier = math.degrees(math.atan2(a.x - cel.x, -(a.y - cel.y)))
        ka.location = cel
        ka.rotation_quaternion = Q(O, kier + 180) @ Q(X, -90) @ Q(Y, 3 * math.sin(t * 13) * (u < 0.98))
        F.nagraj(ka, kl)
        n = 90                                                                             # kłębowisko u stóp rośnie
        ile = 0.25 + 0.75 * gl(t, zw, N / KL)
        c = PB + lok(K, (0.10, -0.62, 0))
        wloczka_klatka(zwoj, kl, [c + Vector(((0.10 + 0.26 * ile * abs(math.sin(i * 0.37))) * math.cos(i * 0.62), (0.10 + 0.22 * ile * abs(math.sin(i * 0.37))) * math.sin(i * 0.62), 0.05 + 0.16 * ile * (i / n))) for i in range(n)])
    G.graj(bb, gb, N, ziarno=5, mrug=(0.4, ka_ + 0.5), po=pb, zycie=0.5)
    R.swiatlo("AREA", (2.6, -6.4, 3.4), (0.7, -2.4, 1.6), 260, "FFD2A0", 1.4).visible_camera = False
    G.kamera(N, lambda t: dict(poz=(-1.55 + 0.05 * t, -6.90 + 0.25 * t, 1.60), cel=(0.52, -1.6, 1.28), ogn=28 + 1.2 * t, przysl=2.0, ostrosc=klucze(t, (0, (0.9, -2.9, 1.6)), (ka_ + 0.1, (0.9, -2.9, 1.6)), (ka_ + 0.5, (0.3, -1.7, 0.6))), reka=0.14))


def u33(N, D):
    """Kartka w łapach babci: dziecinny rysunek Crycketa, kot i babcia, BACK SOON; w rogu przywiązana czerwona włóczka."""
    O4.arena(N, czern=True, y0=-16.0, gora=9.0, mgla=0.018, swiat=0.42)
    bb = O4.babcia(1.6)
    ka = K6.kartka("dziecko.png", 0.72, zgi=0.05, ziarno=21, nazwa="back_soon", jasno=0.92)
    H = 0.72 * 1.25
    PB = Vector((0.60, -3.70, 0))
    sr = PB + Vector((0, 0.98, 1.62))
    wl = K4.wloczka(40, 0.022, 120)
    wz = K4.wloczka(26, 0.020, 60, "kokarda")

    def gb(t):
        p = dict(poz=tuple(PB), kier=180, tulow=(4, 0, 0), ogon=C.OGON)
        for i, (s, zn) in enumerate((("L", -1), ("P", 1))):
            G.dlon_do(p, SB, s, tuple(sr + Vector((zn * 0.50, 0.06, 0.40 + 0.004 * math.sin(t * 7 + i)))))
        p["biegunL"], p["biegunP"] = (0.9, 0.2, -0.8), (-0.9, 0.2, -0.8)
        return p

    def pb(kl, t, K):
        q = Q(X, -17) @ Q(Y, 1.5 * math.sin(t * 1.4))
        ka.location, ka.rotation_quaternion = sr + q @ Vector((0, 0, H - 0.03)) + Vector((0, 0.03, 0)), q
        F.nagraj(ka, kl)
        odswiez()
        m = ka.matrix_world
        r = m @ Vector((0.305, -0.02, -0.055))                                              # róg z dziurką
        wloczka_klatka(wz, kl, [r + q @ Vector((0.050 * math.sin(2 * math.pi * i / 25) * (1 + 0.5 * math.cos(4 * math.pi * i / 25)), -0.020 - 0.006 * math.cos(i), 0.045 * math.sin(4 * math.pi * i / 25))) for i in range(26)])
        wloczka_klatka(wl, kl, nitka_miedzy(r, r + Vector((0.30, 0.30, -1.5)), 0.12, 40, 0.02, t))
    G.graj(bb, gb, N, ziarno=5, po=pb, zycie=0.6)
    schowaj_glowe(bb)
    R.swiatlo("AREA", (1.6, -5.4, 3.6), tuple(sr + Vector((0, 0, 0.4))), 110, "FFD8A8", 1.0).visible_camera = False
    G.kamera(N, lambda t: dict(poz=(0.60, -4.32 + 0.05 * t, 2.42), cel=(0.60, sr.y, 1.98), ogn=28.5 + 1.4 * t, przysl=1.7, ostrosc=tuple(sr + Vector((0, 0.08, 0.42))), reka=0.10))
    z_bliska()


def u34(N, D):
    """Babcia z bliska: czyta, uśmiecha się i płacze naraz. „…Just like his father.”"""
    st_, tw, lz = LEKTOR["babcia_k"] - D, T["twarz"] - D, T["lza"] - D
    BE = ((0.0, 0.34, 0.7), (0.42, 0.32, 0.65), (0.86, 0.28, 0.7), (1.30, 0.30, 0.9), (1.62, 0.26, 0.6))
    po = st_ + 1.10                                                                        # przed „father” podnosi wzrok
    O4.odwrot(N, 900, 420, 130)
    bb = O4.babcia(1.7)
    K2.usmiech(bb)
    ka = K6.kartka("dziecko.png", 0.62, zgi=0.06, ziarno=21, nazwa="back_soon", jasno=0.92)
    kr = O3.lza(bb, "L")
    PB = Vector((0.0, -3.45, 0))

    def gb(t):
        mo = mowa(t, st_, BE)
        w = gl(t, po, po + 0.55)                                                  # podnosi wzrok na bramę
        p = dict(poz=tuple(PB), kier=176, tulow=(4 - 3 * w, 0, 0), ogon=C.OGON_DOL)
        p["siegL"], p["siegP"] = (0.22, -0.74, 0.16 - 0.05 * w), (-0.22, -0.74, 0.16 - 0.05 * w)
        p["biegunL"], p["biegunP"] = (0.9, 0.2, -0.6), (-0.9, 0.2, -0.6)
        p["glowa"] = (klucze(t, (0, -13), (po - 0.05, -11), (po + 0.55, 3), (N / KL, 4)) + 1.5 * mo, 3 * w, klucze(t, (0, 3), (N / KL, -4)))
        p["oczy"] = dict(zamk=klucze(t, (0, 0.34), (po - 0.05, 0.32), (po + 0.50, 0.14), (lz, 0.22), (N / KL, 0.34)), dol=0.14 + 0.18 * w, z=klucze(t, (0, -0.05), (po - 0.05, -0.05), (po + 0.50, 0.01)), zrenica=0.13)
        p["brwi"] = klucze(t, (0, (0.10, 0.10, -16)), (po + 0.50, (0.13, 0.13, -22)))
        p["usta"] = 0.02 + 0.62 * mo
        p["usmiech"] = 0.25 + 0.45 * w
        p["uchoL"] = p["uchoP"] = (12, 16)
        return p

    def pb(kl, t, K):
        odswiez()
        c = (dlon(K, "L") + dlon(K, "P")) / 2
        ka.rotation_quaternion = K["B"]["root"].matrix_world.to_quaternion() @ Q(O, 180) @ Q(X, -26)
        ka.location = c + Vector((0, 0.05, 0)) + ka.rotation_quaternion @ Vector((0, 0, 0.62 * 1.25 - 0.10))
        F.nagraj(ka, kl)
        O3.lza_klatka(kr, kl, max(0.0, (t - lz + 0.35) / 1.9))
    G.graj(bb, gb, N, ziarno=5, mrug=(0.35, po + 0.20, lz - 0.1), po=pb, zycie=0.6, wiatr=0.4)
    R.swiatlo("AREA", (1.9, 0.6, 3.4), (0, -3.0, 2.2), 110, "FFD2A0", 1.2).visible_camera = False
    blik_oczu(bb, (0.7, 0.6, 3.4), (0, -3.0, 2.4), 8, 0.25)
    G.kamera(N, lambda t: dict(poz=(0.14 - 0.02 * t, 0.92 - 0.12 * t, 2.12), cel=(0.02, -3.4, 2.02), ogn=38 + 1.6 * t, przysl=1.4, ostrosc=(0, -2.85, 2.3), reka=0.10))


def zakres(nr):
    if nr in CZESCI:
        kn, od, do = CZESCI[nr]
        uj = UJECIA[kn - 1]
        a, b = int(round(od * KL)), int(round(do * KL))
        return "%s (%d)" % (uj[3], nr), od, b - a, a - int(round(uj[1] * KL)), kn
    _, od, do, nazwa = UJECIA[nr - 1]
    return nazwa, od, int(round(do * KL)) - int(round(od * KL)), 0, nr


if __name__ == "__main__":
    O4.A[:] = A
    O4.zakres, O4.opcja = zakres, opcja
    for _n in list(globals()):
        if _n[0] == "u" and _n[1:].isdigit():
            setattr(O4, _n, globals()[_n])
    O4.main()
