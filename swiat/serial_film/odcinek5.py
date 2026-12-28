# -*- coding: utf-8 -*-
"""Odcinek 5 „My Sword Is Made of the Gate”: ujęcia pod ścieżkę dźwiękową (czasy5.py; na razie czasy robocze).

    python -B swiat/serial_film/blender.py odcinek5.py <ujecie> <katalog> [--klatki 1,40,80] [--rozm 810x1440] [--probki 48] [--gest 1.0]

Ustawienia od 21 w górę to dalsze części dłuższych ujęć (tablica CZESCI); klatki trafiają do katalogu swojego ujęcia.
Kuźnia: kamera patrzy zwykle w +Y (na mur z oknem), palenisko po lewej, kowadło w (0,35; 0,35), kier=0 patrzy na widza.
Kuźnia: 1, 21, 3, 4, 24, 25, 5; izba: 2, 22; plac: 6; las ze Strażnikiem: 7, 8, 28, 29, 9, 10, 30, 31, 11, 32, 12, 13.
"""
import math
import os
import sys
import time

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
import odcinek2 as O2  # noqa: E402
import odcinek3 as O3  # noqa: E402
import odcinek4 as O4  # noqa: E402
import plan_brama as P  # noqa: E402
import plan_pokoj as Z  # noqa: E402
import rekwizyty2 as K2  # noqa: E402
import rekwizyty3 as K3  # noqa: E402
import rekwizyty4 as K4  # noqa: E402
import rekwizyty5 as K5  # noqa: E402
from odcinek4 import nitka_miedzy  # noqa: E402
from rekwizyty4 import wloczka_klatka  # noqa: E402
import rezyser as R  # noqa: E402
from czasy5 import LEKTOR, STAPNIECIA, T, UJECIA, beben_pole, krok12  # noqa: E402
from film import gl, imp, klucze, odc, rad, szum, wej, wyj  # noqa: E402,F401
from odcinek2 import crycket, dlon, lok, mowa, trzymaj  # noqa: E402,F401

F.SZKIC = float(opcja("--gest", "1.0"))
KL = R.KL
SC, SB, SK = 0.8, 0.95, 1.32
CHLOD, CIEPLO, OGIEN, ZLOTO = "9FBEFF", "FFB870", "FF9A4A", "FFC23D"
Q, X, Y, O = K5.Q, (1, 0, 0), (0, 1, 0), (0, 0, 1)
KOW = Vector((0.35, 0.35, 1.0))                                                          # środek blatu kowadła
CZESCI = {1: (1, 0.0, 2.04), 21: (1, 2.04, 6.0), 2: (2, 6.0, 9.95), 22: (2, 9.95, 15.0), 4: (4, 19.0, 21.50), 24: (4, 21.50, 22.95), 25: (4, 22.95, 25.5),
          8: (8, 37.4, 39.35), 28: (8, 39.35, 41.60), 29: (8, 41.60, 43.9), 10: (10, 48.4, 49.25), 30: (10, 49.25, 50.90), 31: (10, 50.90, 54.4), 11: (11, 54.4, 57.2), 32: (11, 57.2, 59.9)}


# mikser zaczyna głos od pierwszej głoski, a sylaby niżej są liczone od początku pliku: o tyle sekund ciszy trzeba cofnąć usta
PRZED = dict(babcia_1=0.04, babcia_2=0.05, babcia_3=0.07, babcia_4=0.02, c02a=0.06, kowal=0.06)


def slowa(kto, *s):
    return LEKTOR[kto] - PRZED.get(kto, 0.0), list(s)


def zdanie(t, D, *kwestie):
    """0..1 przez całą kwestię: głowa unosi się raz na zdanie. Skinienie przy każdej sylabie rozmywało w zbliżeniu co kilka klatek."""
    w = 0.0
    for st, sy in kwestie:
        a, b = st - D + sy[0][0], st - D + sy[-1][0] + sy[-1][1]
        w = max(w, gl(t, a - 0.24, a + 0.14) * (1 - gl(t, b - 0.02, b + 0.42)))
    return w


def mow(t, D, kto_sylaby):
    st, sy = kto_sylaby
    return mowa(t, st - D, sy)


WHERE = slowa("c01a", (0.03, 0.14, 0.7), (0.17, 0.29, 0.8), (0.50, 0.24, 0.6))
PROM = slowa("babcia_1", (0.02, 0.15, 0.6), (0.27, 0.16, 0.8), (0.43, 0.14, 0.4), (0.74, 0.19, 0.8), (1.03, 0.10, 0.4), (1.26, 0.31, 0.9))
MEAS = slowa("babcia_2", (0.03, 0.12, 0.6), (0.16, 0.18, 0.8), (0.46, 0.14, 0.6), (0.62, 0.26, 1.0), (0.95, 0.20, 0.6))
TEN = slowa("babcia_3", (0.10, 0.34, 0.8), (0.78, 0.22, 0.8))
NOT11 = slowa("babcia_4", (0.05, 0.20, 0.9), (0.27, 0.10, 0.5), (0.37, 0.13, 0.9), (0.51, 0.16, 0.5))
PLANK = slowa("c02a", (0.0, 0.12, 0.5), (0.19, 0.12, 0.6), (0.34, 0.30, 1.0), (0.66, 0.10, 0.3))
SWORD = slowa("kowal", (0.02, 0.14, 0.7), (0.25, 0.13, 0.6), (0.62, 0.42, 1.0))


def baza(z, y):
    """Obrót, po którym oś Z rekwizytu patrzy w `z`, a oś Y możliwie w `y` (w świecie)."""
    z = Vector(z).normalized()
    y = Vector(y)
    y = (y - z * y.dot(z)).normalized()
    return Matrix((y.cross(z), y, z)).transposed().to_quaternion()


def ustaw(ob, kl, poz, z, y):
    ob.location, ob.rotation_quaternion = poz, baza(z, y)
    F.nagraj(ob, kl)


def kuznia(N, ogien=420, pyl=26, **k):
    """Kuźnia z żywym ogniem i drobinami w snopie światła; zwraca (materiały, płomienie, światło ognia)."""
    M = K5.mat5()
    pl, sw = K5.kuznia(M, **k)
    Z.migotaj(pl, sw, 1, N, ogien)
    if pyl:
        K5.K3.pylki(N, (-2.6, 2.6), (-2.2, 2.2), (0.5, 3.0), pyl, 0.006, "FFC98A", 2.2, 9, 0.05)
    return M, pl, sw


def blysk_mlota(N, D, poz, moc=900):
    """Światło iskier: rozbłysk przy każdym uderzeniu i szybkie gaśnięcie."""
    s = R.swiatlo("POINT", poz, moc=0, kolor="FFB25A", rozm=0.10, nazwa="blysk")
    G.swiatlo_klatki(s, N, lambda t: moc * max(math.exp(-(t - (m - D)) / 0.085) if t >= m - D else 0.0 for m in T["mlot"]))
    return s


def bez_oczu(sw, *aktorzy):
    """Duże światło nie odbija się w gałkach: plama wielkości źrenicy zakrywała ją i kot patrzył jak nieżywy."""
    kol = bpy.data.collections.new("bez_oczu_" + sw.name)
    for a in aktorzy:
        for q in a["B"]["root"].children_recursive:
            if q.type == "MESH" and "_oko" in q.name:
                kol.objects.link(q)
    for q in kol.collection_objects:
        q.light_linking.link_state = "EXCLUDE"
    sw.light_linking.receiver_collection = kol
    return sw


def blik_oczu(aktor, poz, cel, moc=4, rozm=0.2, kolor="FFE9C8"):
    """Światło tylko dla gałek: mały błysk przy źrenicy; nic poza oczami go nie dostaje ani nie zasłania (okap, daszek)."""
    sw = R.swiatlo("AREA", poz, cel, moc, kolor, rozm, nazwa="blik")
    kol = bpy.data.collections.new("blik_" + sw.name)
    for q in aktor["B"]["root"].children_recursive:
        if q.type == "MESH" and "_oko" in q.name:
            kol.objects.link(q)
    sw.light_linking.receiver_collection = sw.light_linking.blocker_collection = kol
    sw.visible_camera = False
    return sw


def mlot_kowala():
    m = K2.mlotek()
    m.scale = (1.75,) * 3
    return m


def cios(t, chw, gora=1.0, zam=0.24):
    """Uniesienie młota 0..1: zamach przed każdą chwilą z `chw`, spadek w 0,08 s, odbicie."""
    w = 0.0
    for c in chw:
        w = max(w, gora * gl(t, c - zam - 0.10, c - 0.085) * (1 - wej(t, c - 0.085, c)))
    ost = chw[-1]
    if t > ost:
        w = max(w, 0.10 * imp(t, ost, 0.16))
    return w


# ------------------------------------------------------------------ 1. trzy uderzenia młota
def u1(N, D):
    """Zza kowadła: młot kowala trzy razy trafia w rozżarzoną deskę, iskry lecą w obiektyw."""
    M, pl, sw = kuznia(N)
    chw = [m - D for m in T["mlot"]]
    m = K5.miecz(M, zar=True)
    pun = Vector((0.24, 0.30, 1.075))                                                   # tu trafia obuch
    chwyt = Vector((1.12, 0.33, 1.055))
    for kl in range(-1, N + 3):
        t = (kl - 1) / KL
        pod = sum(0.020 * math.exp(-(t - c) / 0.05) * math.cos((t - c) * 70) for c in chw if t >= c)
        ustaw(m, kl, chwyt + Vector((0, 0, abs(pod))), (-1, 0.02, 0.0), (0, 0, 1))
        K5.zar_klatka(m, kl, 0.75 + 0.8 * sum(math.exp(-(t - c) / 0.20) for c in chw if t >= c) - 0.10 * t)
    kw = K5.kowal(1.1)
    ml = mlot_kowala()

    def gk(t):
        g = cios(t, chw)
        p = dict(poz=(0.80, 1.52, 0), kier=6, tulow=(16 - 9 * g, 5 * g, 0), glowa=(-20 + 8 * g, 4, 3), ogon=C.OGON)
        G.dlon_do(p, SK, "P", (0.10 + 0.06 * g, 1.16 + 0.06 * g, 1.30 + 0.92 * g))
        p["biegunP"] = (-0.9, 0.4, -0.3)
        G.dlon_do(p, SK, "L", (1.22, 0.62, 1.12))
        p["oczy"], p["brwi"] = dict(zamk=0.30, z=-0.05, zrenica=0.07), (0.0, 0.0, 26)
        return p

    def pk(kl, t, K):
        bpy.context.view_layer.update()
        g = cios(t, chw)
        r = dlon(K, "P")
        cel = pun + Vector((0, 0, 0.12))
        d0 = (cel - r).normalized()                                                      # trzonek przy uderzeniu wskazuje kowadło
        a = rad(58 * g)
        d = Vector((d0.x, d0.y * math.cos(a) - 0.0, 0)).normalized() * math.cos(math.asin(max(-1, min(1, d0.z))) + a) + Vector((0, 0, math.sin(math.asin(max(-1, min(1, d0.z))) + a)))
        ustaw(ml, kl, r, d, (0, -0.35 * g, -1))
    G.graj(kw, gk, N, ziarno=8, po=pk, zycie=0.3)
    K5.iskry(N, chw, tuple(pun + Vector((0, -0.05, 0.03))), 90, 4.6, (0, -0.75, 0.75), 0.62, 0.0085, 55, dno=1.02)
    blysk_mlota(N, D, tuple(pun + Vector((0, -0.35, 0.35))), 420)
    R.swiatlo("AREA", (0.20, 0.02, 1.16), (0.62, 1.15, 2.35), 46, "FF7A34", 0.5)                      # żar deski na brodzie i twarzy kowala
    R.swiatlo("AREA", (2.7, 2.5, 3.5), (0.6, 1.1, 2.2), 330, CHLOD, 1.0)                              # kontra ze świtu
    R.swiatlo("AREA", (2.4, -1.6, 3.0), (0.4, 0.7, 1.5), 150, CHLOD, 1.4)
    R.swiatlo("AREA", (-1.8, -1.4, 1.9), (0.4, 0.8, 1.7), 120, OGIEN, 1.0)
    G.kamera(N, lambda t: dict(poz=(-0.30 + 0.06 * t, -3.05 + 0.16 * t, 1.30), cel=(0.52, 0.80, 1.80 - 0.04 * t), ogn=27 + 1.2 * t, przysl=2.0, ostrosc=(0.24, 0.20, 1.1), reka=0.20, przechyl=-3),
             tuple((c, 0.050, 0.11) for c in chw))


def u21(N, D):
    """Przez ogień: łapa wyciąga miecz z żaru; ostrze staje przed twarzą (oczy patrzą zza niego), potem odsuwa się na bok i widać dumę."""
    M, pl, sw = kuznia(N, 130, zar_moc=0.16, plom=0.22)                                   # kamera stoi za ogniem: żar i płomienie przygaszone
    a, b, c, e = (T[k] - D for k in ("chwyt", "wyciaga", "gora", "duma"))
    G.swiatlo_klatki(sw, N, lambda t: klucze(t, (0, 22), (b + 0.15, 26), (b + 0.7, 120)) * (1 + 0.10 * szum(t, 31, 3.3)))
    m = K5.miecz(M, zar=True)
    cr = crycket(1.5)
    x0 = -2.28
    xk = x0 + 0.16                                                                        # oś kota
    b1, b2 = c + 0.42, c + 1.02                                                           # ostrze odsuwa się na bok

    def droga(t):
        """(chwyt, kierunek ostrza, kierunek płazu): prosto do siebie spod okapu, w górę przed twarz, na bok. Ostrze cały czas przed pyszczkiem."""
        u, w, s = gl(t, b, b + 0.55), gl(t, b + 0.42, c), gl(t, b1, b2)
        kat = rad(-7 + 91 * w)
        p = Vector((x0 + 0.02, 1.30, 1.34)).lerp(Vector((x0 + 0.05, 0.52, 1.30)), u)
        p = Vector((p.x + (xk - x0 - 0.05) * w, p.y + 0.38 * gl(w, 0.52, 1.0), p.z - 0.28 * w))
        p += Vector((0.50 * s, -0.03 * s, -0.04 * s))
        chw = 0.055 * imp(t, b2 - 0.10, 0.55)                                              # druga łapa puszcza i ciężar ciągnie ostrze w bok
        return p, Vector((0.15 * s + chw, math.cos(kat), math.sin(kat))), Vector((0, -math.sin(kat), math.cos(kat)))      # płaz obraca się razem z ostrzem

    def gra(t):
        p0, d0, _ = droga(t)
        u, w, s = gl(t, b, b + 0.55), gl(t, b + 0.42, c), gl(t, b1, b2)
        p = dict(poz=(xk, 0.66 - 0.52 * u, 0), kier=180 + 4 * w - 7 * s, tulow=(12 - 10 * u - 6 * w, -6 * w + 2 * s, 0), ogon=C.OGON)
        G.dlon_do(p, SC, "P", tuple(p0))
        G.dlon_do(p, SC, "L", tuple(p0 - d0.normalized() * 0.16 + Vector((-0.03, -0.02, 0))), gl(t, b + 0.30, b + 0.75) * (1 - gl(t, b1 - 0.12, b1 + 0.30)), (0.50, -0.34, 0.12))
        p["biegunP"], p["biegunL"] = (-0.9, 0.3 - 0.2 * w, -0.7 - 0.5 * w), (0.9, 0.3, -0.7 + 0.5 * s)
        p["glowa"] = (klucze(t, (0, -6), (b, -10), (c - 0.3, 4), (c + 0.1, 8), (b1, 2), (e, 5), (e + 0.4, 2)), klucze(t, (0, 0), (c, 0), (b1, 0), (b2, -9), (e + 0.35, 2)), klucze(t, (0, 0), (b1, 0), (e, 5), (e + 0.4, 7)))
        p["oczy"] = dict(zamk=klucze(t, (0, 0.26), (b + 0.4, 0.12), (c, 0.0), (e, 0.02), (e + 0.22, 0.24)), dol=klucze(t, (0, 0.10), (e, 0.08), (e + 0.22, 0.30)), z=klucze(t, (0, -0.05), (b + 0.4, 0.0), (c, 0.05), (b1, 0.03), (e, 0.02)), zrenica=klucze(t, (0, 0.08), (c, 0.15), (e, 0.13)))
        p["brwi"] = klucze(t, (0, (-0.02, -0.02, 24)), (c - 0.2, (0.10, 0.10, -4)), (e, (0.10, 0.10, -4)), (e + 0.25, (0.0, 0.05, 20)))
        p["usta"] = klucze(t, (0, 0.05), (c, 0.22), (e, 0.10), (e + 0.3, 0.04))
        p["usmiech"] = klucze(t, (0, 0.1), (c, 0.3), (b2, 0.5), (e + 0.2, 1.0))
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (16, 8)), (c, (0, 0)))
        return p

    def pk(kl, t, K):
        bpy.context.view_layer.update()
        _, d, n = droga(t)
        ustaw(m, kl, dlon(K, "P"), d, n)
        K5.zar_klatka(m, kl, klucze(t, (0, 0.95), (c, 0.90), (N / KL, 0.42)))
    G.graj(cr, gra, N, ziarno=2, mrug=(b1 + 0.12,), po=pk, zycie=0.6)
    K5.iskry(N, (a + 0.05, b + 0.06, b + 0.20), (x0, 2.0, 1.22), 34, 2.2, (0, 0.1, 1.0), 0.6, 0.007, 45, g=1.8, zycie=(0.5, 1.5))
    bez_oczu(R.swiatlo("AREA", (x0 + 0.1, 1.62, 1.12), (x0, 0.4, 1.45), 15, "FF9348", 0.9, nazwa="zar_dol"), cr)      # ogień oświetla twarz od dołu
    bez_oczu(sw, cr)
    blik_oczu(cr, (xk + 0.34, 2.25, 2.42), (xk, 0.5, 1.95), 9, 0.20, "FFD9A8")
    R.swiatlo("AREA", (x0 + 2.4, -1.4, 2.7), (x0, 0.2, 1.5), 210, CHLOD, 1.2)                         # kontra ze świtu
    R.swiatlo("AREA", (x0 - 1.6, -0.9, 2.4), (x0, 0.3, 1.6), 90, "FFB27A", 0.9)
    G.kamera(N, lambda t: dict(poz=(x0 + klucze(t, (0, 0.10), (c, 0.14), (b2 + 0.1, 0.26)), klucze(t, (0, 2.95), (c, 2.95), (b2 + 0.1, 3.14)), klucze(t, (0, 1.44), (b + 0.3, 1.46), (c, 1.62), (b2, 1.66))),
                               cel=(x0 + klucze(t, (0, 0.02), (c, 0.14), (b2 + 0.1, 0.32)), 0.5, klucze(t, (0, 1.22), (b + 0.35, 1.36), (c, 1.74), (b2 + 0.1, 1.80))),
                               ogn=klucze(t, (0, 38), (b, 38), (c, 30), (b2 + 0.1, 23.8), (N / KL, 25.2)), przysl=1.8, ostrosc=klucze(t, (0, (x0, 1.35, 1.3)), (b + 0.2, (x0, 1.0, 1.3)), (c - 0.2, (xk, 0.75, 1.9))), reka=0.14))


# ------------------------------------------------------------------ 2. babcia odmierza dziesięć kroków
def petla_pas(K, z, zw=2.0, r=0.030, n=96, luz=0.022):
    """Włóczka owinięta w pasie: punkty leżą na ubraniu (promienie do osi ciała); wisi na biodrach, więc idzie za ciałem."""
    b = K["B"]["biodra"]
    bpy.context.view_layer.update()
    siatki = [o for o in b.children_recursive if o.type == "MESH" and not o.hide_render and not any(q in o.name for q in ("_ram", "_prz", "_dlon", "_pal", "_kciuk", "_reka", "_ogon", "_glowa", "_szal", "_oko", "_ucho", "_stop", "_lapa"))]
    od = b.matrix_world.inverted()
    pk = []
    for i in range(n):
        u = i / (n - 1)
        fi = 2 * math.pi * zw * u + 0.4
        k = Vector((math.cos(fi), math.sin(fi), 0))
        zz = z + 0.055 * (u - 0.5) * zw + 0.010 * math.sin(fi * 3)
        naj = 0.0
        for o in siatki:
            m = o.matrix_world.inverted() @ b.matrix_world
            a, c = m @ (Vector((0, 0, zz)) + k * 1.6), m @ Vector((0, 0, zz))
            ok, traf, _, _ = o.ray_cast(a, (c - a).normalized(), distance=(c - a).length)
            if ok:
                w = od @ (o.matrix_world @ traf)
                naj = max(naj, math.hypot(w.x, w.y))
        pk.append(k * ((naj or 0.5) + luz + r) + Vector((0, 0, zz)))
    for _ in range(3):                                                                   # włóczka naciąga się równo, nie wchodzi w fałdy
        pk = [pk[0]] + [Vector((*(0.25 * pk[i - 1] + 0.5 * pk[i] + 0.25 * pk[i + 1]).to_2d(), pk[i].z)) for i in range(1, n - 1)] + [pk[-1]]
    o = K4.wloczka(n, r, 40, "petla_pas")
    for q, w in zip(o.data.splines[0].points, pk):
        q.co = (*w, 1.0)
    o.parent = b
    return o, pk[-1]


def izba5(N, **k):
    """Izba o świcie: ogień dogasa, przez okno wchodzi szare światło."""
    M = O4.izba4(N, **{**dict(ogien=120, chlod=330, cieplo=95, twarze=62, swiat=0.42), **k})
    return M


def u2(N, D):
    """Babcia bez słowa zaciska włóczkę w pasie Crycketa; on podnosi oczy znad zdjęcia: „Where are they?”."""
    sz, sp = T["szarp"] - D, T["spojrz"] - D
    M = izba5(N)
    bb, cr = O4.babcia(1.3), crycket(1.3)
    K2.usmiech(bb)
    zd = K4.zdjecie(O4.ZDJECIE, 0.62)
    pe, kon = petla_pas(cr, 0.10)
    wl = K4.wloczka(38, 0.030, 90)
    PC5, PB5 = (-0.96, -2.45), (1.10, -1.62)
    KON = {}

    def gra(t):
        mo = mow(t, D, WHERE)
        j = imp(t, sz, 0.42)
        w = gl(t, sp, sp + 0.32)
        p = dict(poz=(PC5[0] + 0.07 * j, PC5[1], 0.05 * j), kier=40, tulow=(4 - 7 * j, 5 * j, -5 * j), ogon=C.OGON_DOL)
        p["glowa"] = (klucze(t, (0, -17), (sz, -17), (sz + 0.10, -2), (sp, -10), (sp + 0.32, 12)) + 1.5 * mo, klucze(t, (0, -8), (sp, -8), (sp + 0.35, 6)), klucze(t, (0, 3), (sp + 0.4, -5)))
        p["siegL"], p["siegP"] = (0.20, -0.74, 0.30 + 0.05 * j), (-0.34, -0.70, 0.22 + 0.05 * j)
        p["biegunL"], p["biegunP"] = (0.9, 0.3, -0.6), (-0.9, 0.3, -0.6)
        p["oczy"] = dict(zamk=klucze(t, (0, 0.34), (sz, 0.34), (sz + 0.08, 0.0), (N / KL, 0.02)), dol=0.06 + 0.10 * w, z=klucze(t, (0, -0.05), (sp, -0.03), (sp + 0.25, 0.04)), x=0.02 * w, zrenica=0.12 + 0.035 * w)
        p["brwi"] = klucze(t, (0, (0.04, 0.04, -14)), (sp, (0.05, 0.05, -14)), (sp + 0.4, (0.12, 0.12, -20)))
        p["usta"] = 0.04 + 0.72 * mo
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (14, 26)), (sz, (14, 26)), (sz + 0.12, (0, 4)), (sp + 0.6, (14, 18)))
        return p

    def pk(kl, t, K):
        bpy.context.view_layer.update()
        c = (dlon(K, "L") + dlon(K, "P")) / 2
        n = lok(K, (0.10, -0.55, 0.62)).normalized()                                      # obraz patrzy w oczy Crycketa, do nas widać go z ukosa
        zd.location, zd.rotation_quaternion = c + Vector((0, 0, 0.16)), baza(Vector((0, 0, 1)) - n * 0.2, n)
        F.nagraj(zd, kl)
        KON[kl] = K["B"]["biodra"].matrix_world @ kon
    G.graj(cr, gra, N, ziarno=2, mrug=(sp + 0.05, sp + 2.0), po=pk, zycie=0.5)

    def gb(t):
        mo = mow(t, D, PROM)
        ci = gl(t, sz - 0.30, sz) * (1 - 0.55 * gl(t, sz + 0.12, sz + 0.55))                # ciągnie nitkę do siebie i luzuje
        od = gl(t, sp + 0.55, sp + 1.0) * (1 - gl(t, sp + 1.75, sp + 2.1))                   # po pytaniu ucieka wzrokiem
        p = dict(poz=(*PB5, 0), kier=-48 + 8 * od, tulow=(10 - 9 * ci, 8 * ci, 0), ogon=C.OGON_DOL)
        p["siegP"], p["siegL"] = (-0.30 + 0.05 * ci, -0.88 + 0.30 * ci, 0.10 + 0.16 * ci), (0.42 + 0.20 * ci, -0.72 + 0.34 * ci, 0.16 + 0.22 * ci)
        p["biegunL"], p["biegunP"] = (1.0, 0.2, -0.5), (-1.0, 0.2, -0.5)
        p["glowa"] = (klucze(t, (0, -16), (sp + 0.3, -12), (sp + 0.9, -15), (sp + 2.0, -5)) + 3.0 * mo, klucze(t, (0, 0), (sp + 0.5, 0), (sp + 1.0, 24), (sp + 1.75, 24), (sp + 2.1, 2)), 3)
        p["oczy"] = dict(zamk=klucze(t, (0, 0.34), (sp + 0.4, 0.26), (sp + 1.0, 0.55), (sp + 1.8, 0.50), (sp + 2.1, 0.22)), dol=0.12, z=klucze(t, (0, -0.05), (sp + 0.5, 0.0), (sp + 1.0, -0.05), (sp + 2.1, 0.0)), zrenica=0.12)
        p["brwi"] = klucze(t, (0, (0.02, 0.02, 4)), (sp + 0.5, (0.03, 0.03, 0)), (sp + 1.0, (0.10, 0.10, -20)))
        p["usta"] = 0.02 + 0.92 * mo
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (6, 4)), (sp + 0.5, (6, 4)), (sp + 1.0, (28, 18)))
        return p

    def pb(kl, t, K):
        bpy.context.view_layer.update()
        a, b = dlon(K, "P"), dlon(K, "L")
        k0 = KON.get(kl, KON[min(KON, key=lambda q: abs(q - kl))])
        na = gl(t, sz - 0.16, sz) * (1 - 0.7 * gl(t, sz + 0.15, sz + 0.6))
        l1 = nitka_miedzy(k0, a, 0.20 * (1 - na) + 0.01, 26, 0.03 * (1 - na), t * 2)
        l2 = nitka_miedzy(a, b, 0.10 * (1 - na) + 0.02, 8)
        z = b + Vector((0.10, -0.06, 0))
        l3 = [b.lerp(z, i / 5) + Vector((0.03 * math.sin(i), 0, -0.62 * (i / 5) ** 1.4)) for i in range(1, 7)]
        wloczka_klatka(wl, kl, l1 + l2[1:-1] + l3)
    G.graj(bb, gb, N, ziarno=5, mrug=(sp + 0.62, sp + 2.0), po=pb, zycie=0.5)
    R.swiatlo("AREA", (-3.2, -5.4, 3.0), (PC5[0], PC5[1] - 0.4, 1.7), 95, CHLOD, 1.1).visible_camera = False
    G.kamera(N, lambda t: dict(poz=(0.02 + 0.03 * t, -8.75 + 0.20 * t, 2.02), cel=(0.08, -1.9, 1.58), ogn=30.5 + 0.8 * t, przysl=1.4, ostrosc=(-0.7, -2.8, 1.8), reka=0.12), ((sz, 0.006, 0.10),))      # szerzej: dwie głowy obok siebie, każda z całą twarzą


def u22(N, D):
    """„But I can measure.” Babcia odmierza włóczkę łapami: raz, dwa, trzy, supeł. „Ten steps. Not eleven.”"""
    mi, su, na = [q - D for q in T["mierz"]], T["supel"] - D, T["nachyl"] - D
    M = izba5(N, portret=False)
    bb, cr = O4.babcia(1.5), crycket(1.0)
    K2.usmiech(bb)                                                                        # cztery kwestie z rzędu w zbliżeniu: wargi, język, kły
    PB5 = (0.52, -1.75)
    wl = K4.wloczka(60, 0.026, 140)
    wz = F.obiekt("supel5", F.siatka("supel5", *F.superel((0.075, 0.060, 0.065), 2.2, 12), K4.m_wloczka()))
    ko = [K4.wloczka(14, 0.020, 24, "supel_k%d" % i) for i in range(2)]

    def rozl(t):
        """Rozstaw łap 0..1: rozchyla, składa; po ostatnim razie trzyma supeł przed sobą."""
        w = 0.0
        for q in mi:
            w = max(w, gl(t, q - 0.30, q) * (1 - gl(t, q + 0.12, q + 0.36)))
        return w

    def gb(t):
        mo = sum(mow(t, D, q) for q in (PROM, MEAS, TEN, NOT11))
        r, s, n = rozl(t), gl(t, mi[2] + 0.15, su), gl(t, na - 0.15, na + 0.35)
        p = dict(poz=(*PB5, 0), kier=-14, tulow=(3 + 9 * n, 0, 0), ogon=C.OGON_DOL)
        p["siegL"] = tuple(Vector((0.26 + 0.62 * r, -0.80 + 0.14 * r, 0.34 + 0.10 * r)).lerp(Vector((0.16, -0.90, 0.22)), s))
        p["siegP"] = tuple(Vector((-0.26 - 0.62 * r, -0.80 + 0.14 * r, 0.34 + 0.10 * r)).lerp(Vector((-0.20, -0.88 - 0.10 * n, 0.44 + 0.05 * n)), s))
        p["biegunL"], p["biegunP"] = (1.0, 0.2, -0.5), (-1.0, 0.2, -0.5)
        # głowa uniesiona na czas kwestii: przy spuszczonej futro zasłania usta; groźbę robią oczy i brwi
        p["glowa"] = (klucze(t, (0, -3), (mi[0], -3), (mi[2], -4), (su, 0), (na, 1), (na + 0.4, 3)) + 3.6 * zdanie(t, D, MEAS, TEN, NOT11) + 0.4 * mo, klucze(t, (0, 0), (mi[0], 6), (mi[1], -5), (mi[2], 5), (su, 0)), klucze(t, (0, 0), (na, 0), (na + 0.4, 4)))
        p["oczy"] = dict(zamk=klucze(t, (0, 0.22), (mi[0] - 0.1, 0.36), (mi[2], 0.36), (su, 0.16), (na, 0.16), (na + 0.35, 0.34)), dol=0.10 + 0.14 * n, z=klucze(t, (0, -0.02), (mi[0], -0.05), (mi[2], -0.05), (su, 0.01), (na + 0.35, 0.045)), zrenica=klucze(t, (0, 0.12), (na, 0.12), (na + 0.35, 0.085)))
        p["brwi"] = klucze(t, (0, (0.05, 0.05, -10)), (su, (0.04, 0.04, 0)), (na, (0.04, 0.04, 0)), (na + 0.35, (-0.02, 0.06, 18)))
        p["usta"] = 0.02 + 0.95 * mo
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (10, 6)), (na, (6, 4)), (na + 0.3, (22, 14)))
        return p

    def pb(kl, t, K):
        bpy.context.view_layer.update()
        a, b = dlon(K, "P"), dlon(K, "L")
        s = gl(t, mi[2] + 0.15, su)
        l1 = nitka_miedzy(a, b, 0.05 * (1 - rozl(t)) + 0.01, 24)
        prz = lok(K, (0, -0.12, 0))
        ogA = [a + prz * min(1, i / 3) + Vector((-0.02 * math.sin(i * 0.8 + t), 0, -0.085 * i)) for i in range(1, 19)]          # koniec, który już odmierzyła
        ogB = [b + prz * min(1, i / 3) + Vector((0.02 * math.sin(i * 0.7 + t * 1.3), 0, -0.085 * i)) for i in range(1, 19)]
        wloczka_klatka(wl, kl, ogA[::-1] + l1 + ogB)
        c = a + lok(K, (0, -0.16, 0.10))
        wz.location = c
        wz.scale = (max(0.001, s),) * 3
        F.nagraj(wz, kl, sk=True)
        for i, o in enumerate(ko):
            zn = 1 if i else -1
            wloczka_klatka(o, kl, [c + lok(K, (zn * 0.022 * j, -0.01, 0.006 * j - 0.0016 * j * j)) for j in range(14)], s > 0.5)
    G.graj(bb, gb, N, ziarno=5, mrug=(0.30, su + 0.10), po=pb, zycie=0.5)

    def gra(t):                                                                           # tył głowy Crycketa na pierwszym planie
        p = dict(poz=(-0.98, -3.55, 0), kier=146, tulow=(-3, 0, 0), glowa=(12, 0, klucze(t, (0, 0), (na + 0.4, 0), (na + 0.8, -7))), ogon=C.OGON_DOL)
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (8, 6)), (na + 0.4, (8, 6)), (na + 0.7, (20, 22)))
        return p
    G.graj(cr, gra, N, ziarno=2, zycie=0.5)
    R.swiatlo("AREA", (2.6, -5.2, 3.0), (PB5[0], PB5[1] - 0.4, 2.2), 120, "FFC890", 1.0).visible_camera = False
    G.kamera(N, lambda t: dict(poz=(-0.42 + 0.05 * t, -7.15 + 0.24 * t, 2.42 - 0.02 * t), cel=(0.40, -2.0, 2.02 + 0.03 * t), ogn=40 + 1.9 * t, przysl=1.2, ostrosc=(PB5[0], PB5[1] - 0.75, 2.2), reka=0.12))


# ------------------------------------------------------------------ 3. pół deski i cztery gwoździe
def pniak(poz, h=0.92, r=0.40):
    v, f = F.obrotowa([(0.0, 0.0), (r * 1.06, 0.0), (r, 0.08), (r * 0.97, h - 0.05), (r * 0.92, h), (0.0, h)], 44, lambda fi, q, z: 1 + 0.03 * math.sin(fi * 7 + 1) if q > 0.1 else 1.0)
    return F.obiekt("pniak3", K5.K3.siatka_uw("pniak3", v, f, v, K5.K3.m_kora("kora5", "1E140E", "6A4630", 1.0, 0.0, 0.05)), None, poz)


def u3(N, D):
    """Blocky wypluwa na kowadło pół deski z bramy, Crycket dorzuca cztery gwoździe; czwarty po namyśle."""
    M, pl, sw = kuznia(N, 460)
    ps = T["plask"] - D
    gw = [g - D for g in T["gwozdzie"]]
    pniak((-0.78, 0.30, 0))
    S = K2.slime()
    LOT = 0.30                                                                           # lot deski z pyszczka

    def sl(t):
        na = gl(t, ps - LOT - 0.42, ps - LOT - 0.10)                                      # nabiera, puchnie
        pl_ = imp(t, ps - LOT - 0.06, 0.34)
        ul = gl(t, ps + 0.35, ps + 0.75)
        return dict(poz=(-0.78, 0.30, 0.92), kier=62, wys=1 + 0.10 * na * (1 - gl(t, ps - LOT, ps - LOT + 0.1)) - 0.16 * pl_ + 0.012 * math.sin(t * 2.6), dl=1 + 0.10 * pl_,
                    usta=(0.55 + 0.45 * pl_ - 0.05 * ul, 0.22 + 1.5 * pl_), mrug=max(0.85 * imp(t, ps - LOT - 0.12, 0.36), imp(t, ps + 1.2, 0.16)), patrz=(0.010, -0.006 + 0.012 * ul), listek=(10 * pl_ + 4 * math.sin(t * 2.4), 6 * na), blask=0.12, moc=26)
    O3.slime_w(S, N, sl)
    # deska: ta sama, z której będzie miecz, tylko bez rękojeści i jelca
    de = K5.miecz(M)
    for o in de.children:
        if o.name.split(".")[0] in ("miecz_jelec", "miecz_gw", "miecz_gwk", "miecz_gwl", "miecz_rek", "miecz_gal", "miecz_owoj", "miecz_kon"):
            o.hide_render = True
            o.location.z -= 50
    sr = Vector((0, 0, 0.90))                                                            # środek deski w jej układzie
    lezy = Vector((0.30, 0.34, 1.062))
    glut = F.m_gladki("glut5", "4FBF4A", 0.06, polysk=1.0, przezr=0.55, sss=0.3)
    for i, (x, z, r) in enumerate(((-0.05, 0.55, 0.085), (0.07, 0.92, 0.06), (-0.08, 1.22, 0.07), (0.02, 1.40, 0.045))):
        F.obiekt("glut", F.siatka("glut", *F.superel((r, 0.026, r * 1.25), 2.2, 10), glut), de, (x, 0.052, z))
    for kl in range(-1, N + 3):
        t = (kl - 1) / KL
        u = odc(t, ps - LOT, ps)
        st = Vector((-0.40, 0.34, 1.30))
        p = st.lerp(lezy, u) + Vector((0, 0, 0.62 * u * (1 - u) * 2))
        odb = 0.055 * imp(t, ps, 0.20) + 0.018 * imp(t, ps + 0.20, 0.13)
        kat = klucze(t, (ps - LOT, -58), (ps, 0), (ps + 0.10, 5), (ps + 0.20, -2), (ps + 0.32, 0))
        dz = Vector((math.cos(rad(kat)), 0.03, math.sin(rad(kat))))
        y = Vector((0, 0, 1))
        q = baza(dz, y)
        sk = max(0.001, gl(t, ps - LOT - 0.02, ps - LOT + 0.10))
        de.scale = (sk,) * 3
        de.rotation_quaternion = q
        de.location = p + Vector((0, 0, odb)) - q @ (sr * sk)
        F.nagraj(de, kl, sk=True)
    # gwoździe: spadają z łapy na deskę, trzeci się toczy, czwarty dopiero po spojrzeniu na kowala
    cr = crycket(1.4)
    pod = [Vector((0.22, 0.30, 1.135)), Vector((0.40, 0.40, 1.135)), Vector((0.06, 0.38, 1.135)), Vector((0.30, 0.20, 1.135))]
    kon = [(24, 80), (-50, 86), (10, 84), (70, 82)]
    GZ = 1.6                                                                             # czytelne na telefonie
    gz = [K2.gwozdz(0.21, GZ) for _ in gw]

    def reka_g(t):
        p = Vector((0.62, 0.72, 1.62))
        for i, g in enumerate(gw):
            c = pod[i] + Vector((0.05, 0.10, 0.46))
            p = p.lerp(c, gl(t, g - 0.42, g - 0.22) * (1 - gl(t, g - 0.10, g + 0.06)) if i < 3 else gl(t, g - 0.55, g - 0.28) * (1 - gl(t, g - 0.05, g + 0.15)))
        return p

    def gra(t):
        p = dict(poz=(1.16, 1.02, 0.0), kier=-42, tulow=(11, -4, 0), ogon=C.OGON)
        G.dlon_do(p, SC, "P", tuple(reka_g(t)))
        p["biegunP"] = (-0.9, 0.6, 0.1)
        G.dlon_do(p, SC, "L", (1.04, 0.40, 1.10))
        zer = gl(t, gw[2] + 0.14, gw[2] + 0.34) * (1 - gl(t, gw[3] - 0.30, gw[3] - 0.10))        # zerka w górę na kowala
        p["glowa"] = (-13 + 22 * zer, -6 + 34 * zer, 4 * zer)
        p["oczy"] = dict(zamk=0.10 * (1 - zer), z=-0.05 + 0.10 * zer, x=-0.02 + 0.06 * zer, zrenica=0.12)
        p["brwi"] = (0.02 + 0.10 * zer, 0.02 + 0.14 * zer, 8 - 14 * zer)
        p["usta"] = 0.05
        return p

    def pk(kl, t, K):
        bpy.context.view_layer.update()
        r = dlon(K, "P", (0, -0.05, -0.30))
        for i, (o, g) in enumerate(zip(gz, gw)):
            spad = 0.20
            if t < g - spad:
                o.location, o.rotation_quaternion = r + Vector((0.012 * (i - 1.5), 0, 0)), baza((0, -1, 0.2), (0, 0, -1))
                o.scale = (GZ if t > (gw[i - 1] + 0.10 if i else -9) else 0.001,) * 3
            else:
                u = odc(t, g - spad, g)
                h = pod[i] + Vector((0.03, 0.08, 0.40)) * (1 - u) * 1.0
                h.z = pod[i].z + 0.42 * (1 - u * u) + 0.075 * imp(t, g, 0.16) + 0.02 * imp(t, g + 0.16, 0.10)
                az, el = kon[i]
                w = klucze(t, (g - spad, 0.0), (g, 0.7), (g + 0.16, 1.0))
                kr = Vector((math.cos(rad(az)) * math.sin(rad(el)), math.sin(rad(az)) * math.sin(rad(el)), -math.cos(rad(el))))
                o.location, o.rotation_quaternion = h, baza((0, 0.4, 1), Vector((0.1, 0, -1)).lerp(kr, w))
                o.scale = (GZ,) * 3
            F.nagraj(o, kl, sk=True)
    G.graj(cr, gra, N, ziarno=2, mrug=(gw[0] - 0.5, gw[3] + 0.3), po=pk, zycie=0.6)
    for i, g in enumerate(gw):
        K5.iskry(N, (g,), tuple(pod[i]), 5, 1.3, (0, -0.2, 1), 0.7, 0.005, 30, ziarno=i, zycie=(0.15, 0.35))
    # kowal czeka z założonymi rękami: w kadrze broda, fartuch i rękawice
    kw = K5.kowal(0.8)

    def gk(t):
        p = dict(poz=(0.10, 2.68, 0), kier=-4, tulow=(4, 0, 0), glowa=(-12, 6 * gl(t, gw[3] - 0.6, gw[3]), 4), ogon=C.OGON)
        p["siegP"], p["siegL"] = (0.20, -0.66, 0.36), (-0.18, -0.78, 0.44)
        p["biegunP"], p["biegunL"] = (-1, 0.1, -0.4), (1, 0.1, -0.4)
        p["oczy"], p["brwi"] = dict(zamk=0.34, z=-0.05, zrenica=0.08), (-0.01, 0.06 * gl(t, gw[2] + 0.2, gw[2] + 0.4), 16)
        return p
    G.graj(kw, gk, N, ziarno=8, mrug=(1.4,), zycie=0.5)
    R.swiatlo("AREA", (-1.7, -1.9, 2.6), (0.2, 0.4, 1.25), 150, "FFC08A", 1.2)
    R.swiatlo("AREA", (2.5, -0.9, 2.9), (0.3, 0.6, 1.2), 130, CHLOD, 1.1)
    G.kamera(N, lambda t: dict(poz=(0.02 + 0.02 * t, -3.25 + 0.12 * t, 2.00 - 0.02 * t), cel=(0.20, 0.55, 1.66), ogn=29.5 + 0.8 * t, przysl=2.0, ostrosc=klucze(t, (0, (-0.6, 0.1, 1.3)), (ps - 0.1, (0.2, 0.2, 1.15))), reka=0.14),
             ((ps, 0.014, 0.12),) + tuple((g, 0.004, 0.08) for g in gw))


# ------------------------------------------------------------------ 4. bęben rzadkości
def plan_bebna(N, D, z=3.45):
    """Bęben wisi wysoko nad kowadłem, ponad uszami Crycketa (czubek głowy 2,7, uszy 3,1); zwraca materiały i bęben z nagranym obrotem."""
    M, pl, sw = kuznia(N, 420)
    B = K5.beben(M, wys=z)
    B["k"].location = (KOW.x, 0.95, z)
    for kl in range(-1, N + 3):
        t = D + (kl - 1) / KL
        K5.beben_klatka(B, kl, 45 * beben_pole(t), 1.0)
    m = K5.miecz(M)                                                                       # niedokończony miecz czeka na wyrok
    m.location, m.rotation_quaternion = (1.02, 0.30, 1.056), baza((-1, 0.10, 0), (0, 0, 1))
    return M, B, m


def zloty_blask(N, D, poz, cel, moc, rozm=1.6):
    """Złote światło z bębna: rośnie, gdy LEGENDARY dochodzi na wprost, i gaśnie po ostatnim tyknięciu."""
    s = R.swiatlo("AREA", poz, cel, 0, ZLOTO, rozm, nazwa="zloto")
    G.swiatlo_klatki(s, N, lambda t: moc * gl(t + D, T["zloto"], T["zloto"] + 0.9) * (1 - gl(t + D, T["tik"] + 0.02, T["tik"] + 0.16)) * (1 + 0.05 * math.sin(t * 9)))
    return s


def u4(N, D):
    """Zza uszu Crycketa: bęben kręci się jak szalony i zwalnia; słowa rzadkości przelatują jedno po drugim."""
    M, B, m = plan_bebna(N, D)
    cr = crycket(1.3)

    def gra(t):
        pod = 0.05 * abs(math.sin(t * 9.0)) * (1 - gl(t, 1.2, 2.0))
        p = dict(poz=(KOW.x - 0.02, -0.92, pod), kier=180, tulow=(-4, 0, 0), glowa=(16, 3 * math.sin(t * 5) * (1 - gl(t, 1.0, 1.8)), 0), ogon=C.OGON)
        p["siegP"], p["siegL"] = (-0.62, -0.42, 0.60), (0.62, -0.42, 0.60)
        p["oczy"] = dict(zrenica=0.15)
        p["uchoL"] = p["uchoP"] = (0, 0)
        return p
    G.graj(cr, gra, N, ziarno=2, zycie=0.6)
    zloty_blask(N, D, (KOW.x, 0.05, 3.25), (KOW.x, -1.2, 1.7), 130)
    R.swiatlo("AREA", (KOW.x - 1.6, -2.4, 3.6), (KOW.x, 0.4, 3.40), 170, "FFD2A4", 1.4)                 # bęben czytelny od pierwszej klatki
    R.swiatlo("AREA", (KOW.x + 2.2, -1.0, 3.6), (KOW.x, -0.8, 1.7), 140, CHLOD, 1.0)
    G.kamera(N, lambda t: dict(poz=(KOW.x + 0.02, -5.45 + 0.26 * t, 3.08), cel=(KOW.x, 0.9, 2.34), ogn=27.0 + 1.0 * t, przysl=2.2, ostrosc=(KOW.x, 0.25, 3.40), reka=0.12), ((0.02, 0.012, 0.3),))


def u24(N, D):
    """Twarz Crycketa: oczy jak spodki, złote światło pełznie po futrze."""
    M, B, m = plan_bebna(N, D)
    cr = crycket(1.7)

    def gra(t):
        n = gl(t, 0.35, 1.2)
        p = dict(poz=(KOW.x, -0.92, 0), kier=180, tulow=(-6 - 2 * n, 0, 0), glowa=(10 + 5 * n, 2, -3 * n), ogon=C.OGON)
        p["siegP"], p["siegL"] = (-0.17, -0.56, 0.84 + 0.05 * n), (0.17, -0.56, 0.84 + 0.05 * n)       # łapki złożone pod brodą
        p["biegunP"], p["biegunL"] = (-0.9, 0.2, -0.8), (0.9, 0.2, -0.8)
        p["oczy"] = dict(zamk=0.0, dol=0.04 + 0.10 * n, z=0.045, zrenica=0.12 + 0.05 * n)
        p["brwi"] = (0.10 + 0.06 * n, 0.10 + 0.06 * n, -12 - 6 * n)
        p["usta"] = 0.10 + 0.26 * n
        p["uchoL"] = p["uchoP"] = (0, 0)
        return p
    G.graj(cr, gra, N, ziarno=2, mrug=(0.18,), zycie=0.5)
    bez_oczu(zloty_blask(N, D, (KOW.x, 0.15, 3.00), (KOW.x, -0.95, 1.65), 90, 2.2), cr)
    zloty_blask(N, D, (KOW.x + 0.55, 0.35, 2.95), (KOW.x, -0.95, 1.75), 8, 0.42)                 # mały złoty błysk w oku zamiast wielkiej plamy
    R.swiatlo("AREA", (KOW.x - 1.6, 0.3, 1.5), (KOW.x, -1.0, 1.6), 30, "FFB27A", 1.0)
    R.swiatlo("AREA", (KOW.x + 1.9, -2.6, 2.8), (KOW.x, -1.0, 1.7), 170, CHLOD, 1.0)
    G.kamera(N, lambda t: dict(poz=(KOW.x + 0.05, 1.35 - 0.08 * t, 1.56), cel=(KOW.x, -1.05, 1.64), ogn=35 + 2.0 * t, przysl=1.8, ostrosc=(KOW.x, -0.40, 1.66), reka=0.10))


def u25(N, D):
    """LEGENDARY na wprost… chwieje się… i jedno tyknięcie za dużo: COMMON. Uszy Crycketa opadają."""
    M, B, m = plan_bebna(N, D)
    cr = crycket(1.3)
    tk = T["tik"] - D

    def gra(t):
        sm = gl(t, tk + 0.42, tk + 1.05)
        p = dict(poz=(KOW.x - 0.02, -0.92, 0), kier=180, tulow=(-6 + 14 * sm, 0, 0), glowa=(17 - 26 * sm, 0, 7 * imp(t, tk + 0.10, 0.5)), ogon=C.OGON)
        p["siegP"] = (-0.17 - 0.30 * sm, -0.56 + 0.40 * sm, 0.84 - 0.72 * sm)
        p["siegL"] = (0.17 + 0.30 * sm, -0.56 + 0.40 * sm, 0.84 - 0.72 * sm)
        p["uchoL"], p["uchoP"] = (0, 78 * gl(t, tk + 0.34, tk + 0.95)), (0, 78 * gl(t, tk + 0.46, tk + 1.05))
        return p
    G.graj(cr, gra, N, ziarno=2, zycie=0.4)
    zloty_blask(N, D, (KOW.x, 0.05, 3.25), (KOW.x, -1.2, 1.7), 150)
    R.swiatlo("AREA", (KOW.x - 1.6, -2.4, 3.6), (KOW.x, 0.4, 3.40), 150, "FFD2A4", 1.4)
    R.swiatlo("AREA", (KOW.x + 2.2, -1.0, 3.6), (KOW.x, -0.8, 1.7), 140, CHLOD, 1.0)
    G.kamera(N, lambda t: dict(poz=(KOW.x + 0.02, klucze(t, (0, -4.95), (tk, -4.65), (N / KL, -4.75)), 3.10), cel=(KOW.x, 0.9, klucze(t, (0, 2.55), (tk + 0.4, 2.55), (tk + 1.2, 2.36))), ogn=27.5, przysl=2.2, ostrosc=(KOW.x, 0.25, 3.40), reka=klucze(t, (0, 0.10), (tk - 0.2, 0.04), (tk + 0.1, 0.10))), ((tk + 0.14, 0.010, 0.10),))


# ------------------------------------------------------------------ 5. It's a plank. It's a SWORD.
def u5(N, D):
    """Crycket patrzy na deskę; nad jego głowę wchodzi wielka rękawica, a za nią obrażona twarz kowala."""
    M, pl, sw = kuznia(N, 430, kow=(1.9, 1.7))
    wz, rk = T["westchnal"] - D, T["rekawica"] - D
    m = K5.miecz(M)
    cr = crycket(1.5)

    def ugina(t):                                                                         # ciężka rękawica wciska małego w ziemię; dzięki temu widać też pysk kowala
        return klucze(t, (0, 0.0), (rk - 0.02, 0.0), (rk + 0.09, -0.46), (rk + 0.34, -0.36))

    def gra(t):
        mo = mow(t, D, PLANK)
        prz = gl(t, rk + 0.05, rk + 0.35)
        p = dict(poz=(0, -0.55, 0), kier=0, tulow=(5 - 4 * prz, 0, 0), biodra=(0, 0, ugina(t)), ogon=C.OGON_DOL)
        p["siegP"], p["siegL"] = (-0.20, -0.82, 0.29), (0.24, -0.76, 0.36)
        p["biegunP"], p["biegunL"] = (-0.9, 0.3, -0.8), (0.9, 0.3, -0.8)
        # patrzy na deskę, podnosi oczy prosto w kamerę i dopiero wtedy mówi: „It's a plank.”
        p["glowa"] = (klucze(t, (0, -21), (wz - 0.05, -21), (wz + 0.17, -6), (rk - 0.02, -6), (rk + 0.08, -26), (rk + 0.45, 2), (rk + 0.9, 7)) + 3 * mo, klucze(t, (0, 6), (wz, 6), (wz + 0.2, 1), (rk, 1), (rk + 0.35, -4)), klucze(t, (0, 5), (rk, 3), (rk + 0.3, 0)))
        p["oczy"] = dict(zamk=klucze(t, (0, 0.40), (wz, 0.40), (wz + 0.2, 0.33), (rk, 0.33), (rk + 0.22, 0.0)), dol=0.12, z=klucze(t, (0, -0.06), (wz - 0.05, -0.06), (wz + 0.12, 0.0), (rk, 0.0), (rk + 0.3, 0.06)), zrenica=klucze(t, (0, 0.12), (rk + 0.1, 0.12), (rk + 0.3, 0.07)))
        p["brwi"] = klucze(t, (0, (0.02, 0.02, -16)), (rk, (0.02, 0.02, -16)), (rk + 0.25, (0.15, 0.15, -20)))
        p["usta"] = max(0.03, 0.85 * mo, 0.20 * prz)
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (10, 62)), (rk - 0.02, (10, 56)), (rk + 0.06, (4, 84)))      # rękawica przygniata uszy
        return p

    def pk(kl, t, K):
        bpy.context.view_layer.update()
        ustaw(m, kl, dlon(K, "P"), (0.80, -0.16, klucze(t, (rk + 0.05, 0.40), (rk + 0.45, 0.56))), (0.1, -1, 0.05))
    G.graj(cr, gra, N, ziarno=2, mrug=(0.35, rk + 1.4), po=pk, zycie=0.5)
    kw = K5.kowal(1.3)
    K2.usmiech(kw)                                                                        # prawdziwe wargi i język: ma słowo „SWORD”

    def gk(t):
        w = K5.F.back(t, rk, rk + 0.42, 0.9)                                              # pochyla się nad małym
        mo = mow(t, D, SWORD)
        p = dict(poz=(0.12, 1.00 - 0.12 * w, 0.46), kier=-2, tulow=(3 + 5 * w, -13 * w, 0), ogon=C.OGON)              # stoi na stopniu za małym
        p["glowa"] = (-6 + 4 * w + 8 * mo * w, 3 + 10 * w, -4 * w)
        G.dlon_do(p, SK, "P", tuple(Vector((-1.10, 0.35, 1.45)).lerp(Vector((-0.62, -0.30, 3.30)), gl(t, rk - 0.34, rk - 0.10)).lerp(Vector((-0.44, -0.52, 2.72 + ugina(t) - 0.03 * mo)), odc(t, rk - 0.10, rk + 0.04))))
        G.dlon_do(p, SK, "L", (1.25, 0.45, 1.20))
        p["biegunP"], p["biegunL"] = (-1, 0.2, 0.1), (1, 0.2, -0.5)
        p["oczy"] = dict(zamk=klucze(t, (0, 0.2), (rk + 0.3, 0.16), (rk + 0.62, 0.02)), dol=0.16, z=-0.06, x=-0.01, zrenica=klucze(t, (0, 0.10), (rk + 0.5, 0.10), (rk + 0.7, 0.05)))
        p["brwi"] = (-0.02 + 0.05 * mo, -0.02 + 0.05 * mo, 30)
        p["usta"] = max(0.03, 0.95 * mo)
        p["uchoL"] = p["uchoP"] = (18 * w, 12 * w)
        return p
    G.graj(kw, gk, N, ziarno=8, mrug=(rk + 1.9,), zycie=0.4)
    R.swiatlo("AREA", (-1.9, -2.7, 2.5), (0, -0.2, 1.7), 170, "FFC08A", 1.2)
    R.swiatlo("AREA", (2.4, -1.4, 3.2), (0.1, 0.2, 2.0), 170, CHLOD, 1.0)
    R.swiatlo("AREA", (0.3, 2.9, 3.9), (0.1, 0.6, 2.8), 150, OGIEN, 1.0)
    G.kamera(N, lambda t: dict(poz=(0.05, klucze(t, (0, -3.45), (rk, -3.50), (rk + 0.6, -4.75)), klucze(t, (0, 1.50), (rk, 1.52), (rk + 0.6, 2.45))), cel=(klucze(t, (0, 0.06), (rk + 0.6, 0.04)), 0, klucze(t, (0, 1.34), (rk, 1.36), (rk + 0.6, 2.50))), ogn=klucze(t, (0, 36), (rk, 36.5), (rk + 0.6, 32.0), (N / KL, 33.5)), przysl=2.0,
                               ostrosc=klucze(t, (0, (0, -1.1, 1.5)), (rk + 0.25, (0, -1.1, 1.5)), (rk + 0.55, (0.1, 0.0, 3.2))), reka=0.13), ((rk + 0.72, 0.012, 0.18),))


# ------------------------------------------------------------------ 6. plac o świcie
def u6(N, D):
    """Szary świt: wilki w swetrze odsuwają się od dziury, babcia trzyma koniec włóczki, Crycket z mieczem idzie do bramy."""
    HO = (0.55, 0.86, 1.17, 1.48)                                                        # podskoki swetra w bok
    M, W = O4.arena(N, czern=True, y0=-19.0, gora=9.0, mgla=0.030, swiat=0.62)
    W["fio"].data.energy = 60
    R.swiatlo("AREA", (-6.5, -9.0, 8.5), (0.0, -3.5, 1.2), 900, "FFC9A6", 3.0).visible_camera = False     # pierwszy blask dnia
    A0, A1 = Vector((-0.93, -1.42, 0)), Vector((-3.05, -1.85, 0))

    def grupa(t):
        k = sum(gl(t, h, h + 0.22) for h in HO) / len(HO)
        z = sum(0.15 * math.sin(math.pi * odc(t, h, h + 0.22)) for h in HO)
        si = max(1 - gl(t, HO[0] - 0.30, HO[0]), gl(t, HO[-1] + 0.30, HO[-1] + 0.62))
        return dict(poz=tuple(A0.lerp(A1, k) + Vector((0, 0, z))), kier=0, kor=(0, 0.35 * si, -0.60 * si), kor_rot=(-33 * si, 0, 0), puls=(1, 1, 1))

    def glowy(i, t):
        si = max(1 - gl(t, HO[0] - 0.30, HO[0]), gl(t, HO[-1] + 0.30, HO[-1] + 0.62))
        ra = gl(t, HO[-1] + 0.7, HO[-1] + 1.1)
        hop = sum(imp(t, h, 0.28) for h in HO)
        pat = gl(t, 2.0, 2.6)                                                             # wodzą nosami za małym kotem
        w = dict(u=si, uszy=(12 + 20 * hop, 20 - 8 * ra), brwi=-2.4, szczeka=0.20 * ra, jezyk=0.4 * ra)
        w["glowa"] = (37 + 7 * si + 6 * hop, -i * 6 + 24 * pat, i * 4)
        w["szyja"] = (-40 + 26 * si, 0, 0)
        w["oczy"] = dict(zamk=0.18, zrenica=0.12, dol=0.20 + 0.2 * ra, z=-0.02)
        w["ogon"] = [(32, -i * 70 if i else 0), (6, 0), (4, 0), (4, 0)]
        return w
    O4.trojka(N, grupa, glowy, 1.0)
    bb, cr = O4.babcia(1.2), crycket(1.2)
    m = K5.miecz(M if isinstance(M, dict) else P.mat())
    S = K2.slime()
    pe, kon = petla_pas(cr, 0.10)
    wl = K4.wloczka(70, 0.034, 220)
    V, Y0, X0, KC = 1.02, -8.70, -1.30, 177.0                                             # tempo, start, kierunek marszu do dziury
    TE = 1.55
    dr_ = Vector((math.sin(rad(KC)), -math.cos(rad(KC)), 0))
    KON = {}

    def gra(t):
        p = G.marsz((X0, Y0, 0), KC, V / (2 * TE * SC), TE, SC, t, 0.0, 99.0, 0.0, 1.0)
        p["tulow"] = (5, 0, 0)
        p["glowa"] = (6, 3 * math.sin(t * 1.4), 0)
        p["siegP"] = (-0.96, -0.30, 0.40)
        p["biegunP"] = (0.0, 0.5, -0.9)                                                    # łokieć w dół i do tyłu: obok ostrza, nie w nim
        p["uchoL"] = p["uchoP"] = (6, 6)
        return p

    def pk(kl, t, K):
        bpy.context.view_layer.update()
        ustaw(m, kl, dlon(K, "P"), lok(K, (-0.24, 0.28, 0.92)), lok(K, (0, -1, 0.1)))      # miecz niesiony pionowo: między głową kota a babcią
        KON[kl] = K["B"]["biodra"].matrix_world @ kon
    G.graj(cr, gra, N, ziarno=2, po=pk, zycie=0.4, wiatr=0.5)

    def sl(t):
        f = (t * 1.9) % 1.0
        h = math.sin(math.pi * f)
        return dict(poz=tuple(Vector((X0 + 1.30, Y0 - 0.35, 0.26 * h)) + dr_ * V * t), kier=KC, wys=1 + 0.14 * h - 0.20 * max(0, 1 - f * 7), dl=1 - 0.06 * h, usta=(0.5, 0.2), mrug=0.0, patrz=(0, 0), listek=(16 * math.cos(math.pi * f), 0), blask=0.10, moc=22)
    O3.slime_w(S, N, sl)

    def gb(t):
        p = dict(poz=(1.04, -2.40, 0), kier=-24, tulow=(3, 0, 0), ogon=C.OGON)            # przy samej dziurze: od niej liczy się dziesięć kroków
        p["siegP"], p["siegL"] = (-0.42, -0.86, 0.22 + 0.02 * math.sin(t * 1.7)), (0.30, -0.70, 0.02)
        p["biegunP"], p["biegunL"] = (-0.9, 0.2, -0.6), (0.9, 0.2, -0.6)
        p["glowa"] = (-6, -8 + 3 * math.sin(t * 0.8), 2)
        p["oczy"], p["brwi"], p["usta"] = dict(zamk=0.24, dol=0.12, z=-0.02, zrenica=0.12), (0.07, 0.07, -14), 0.02
        p["uchoL"] = p["uchoP"] = (10, 8)
        return p

    def pb(kl, t, K):
        bpy.context.view_layer.update()
        a = dlon(K, "P")
        k0 = KON.get(kl, KON[min(KON, key=lambda q: abs(q - kl))])
        pkt = nitka_miedzy(a, k0, 0.42, 58, 0.05, t * 0.7)
        pkt = [Vector((q.x, q.y, max(0.05, q.z))) for q in pkt]
        b = dlon(K, "L")
        ogo = [a.lerp(b, i / 5) + Vector((0, 0, -0.10 * math.sin(math.pi * i / 5))) for i in range(6)] + [b + Vector((0.01 * i, 0, -0.14 * i)) for i in range(1, 7)]
        wloczka_klatka(wl, kl, ogo[::-1] + pkt)
    G.graj(bb, gb, N, ziarno=5, po=pb, zycie=0.5, wiatr=0.6)
    R.swiatlo("AREA", (2.8, -13.0, 3.6), (-0.9, -6.5, 1.2), 420, "DCE4FF", 2.0).visible_camera = False      # wypełnienie: plecy małego kota
    G.kamera(N, lambda t: dict(poz=(0.95 - 0.04 * t, -13.4 + 0.36 * t, 2.15 - 0.03 * t), cel=(-0.92, -2.2, 1.62 - 0.03 * t), ogn=30 + 0.8 * t, przysl=2.8, ostrosc=klucze(t, (0, (-0.93, -1.6, 1.2)), (1.6, (-0.93, -2.0, 1.2)), (2.6, (-1.0, -5.6, 1.2)), (N / KL, (-0.95, -3.6, 1.2))), reka=0.14))


# ------------------------------------------------------------------ 7–8. las: fioletowe oko i jedna pętla
STR, LAS_K = O3.STR, dict(gest=200, pyl=70)
FIOLET, TURKUS_ = O4.FIOLET, O3.TURKUS


def straznik5(gest=0.7, korona=True):
    """Strażnik z fioletowym głosem w środku: oczy, kryształ i klejnot mają drugą barwę sterowaną „fioletem” 0..1."""
    K3.m_krysztal(True)
    K3._mat_oko_s("oko_s", kol2=O4.FIOLETOWE)
    S = K3.straznik(gest, korona=korona)
    S["f"] = [q for q in [S["krysztal"], S.get("klejnot")] + [o["oko"] for o in S["oczy"]] if q]
    return S


def straz5(S, N, fn, a=-2):
    """Jak O3.straz; dodatkowo fiolet 0..1, pad = kąt przewrócenia na plecy, wz = podniesienie (leżący opiera się plecami o ziemię)."""
    zi, fi = Vector(F.hex_("3CFF74")[:3]), Vector(F.hex_(FIOLET)[:3])
    for kl in range(a, N + 3):
        d = dict(fn((kl - 1) / KL))
        f, pad, wz = d.pop("fiolet", 1.0), d.pop("pad", None), d.pop("wz", 0.0)
        if pad is not None and d.pop("swiat", False):                                       # cele dłoni podane w świecie: przelicz na stojącego
            stoi = Matrix.Translation(Vector(d["poz"])) @ Q(O, d.get("kier", 0)).to_matrix().to_4x4()
            lezy = Matrix.Translation(Vector(d["poz"]) + Vector((0, 0, wz))) @ (Q(O, d.get("kier", 0)) @ Q(X, -pad)).to_matrix().to_4x4()
            m = stoi @ lezy.inverted()
            for r in ("rekaL", "rekaP"):
                if d.get(r):
                    d[r] = (m @ Vector(d[r][0]),) + tuple(m.to_3x3() @ Vector(q) for q in d[r][1:])
        d.pop("swiat", None)
        K3.straznik_poza(S, kl, **d)
        if pad is not None:
            r = S["B"]["root"]
            r.location, r.rotation_quaternion = Vector(d["poz"]) + Vector((0, 0, wz)), Q(O, d.get("kier", 0)) @ Q(X, -pad)
            F.nagraj(r, kl)
        for o in S["f"]:
            o["fiolet"] = float(f)
            o.keyframe_insert('["fiolet"]', frame=kl)
        S["krysztal_sw"].data.color = zi.lerp(fi, f)
        S["krysztal_sw"].data.keyframe_insert("color", frame=kl)


def kier_do(dx, dy):
    return math.degrees(math.atan2(dx, -dy))


def miecz_w_dol(m, kl, K, k=(-0.22, -0.80, -0.30)):
    ustaw(m, kl, dlon(K, "P"), lok(K, k), lok(K, (-1, 0, 0.2)))


def u7(N, D):
    """Mały kot przed ciemnością; nad nim jedno po drugim otwierają się fioletowe oczy."""
    ok, ok2 = T["oko"] - D, T["oko2"] - D
    O3.las3(N, trawa=((-3.2, 3.4, 0.3, 8.4),), gest=210, moc=260, tyl=260, pyl=60, y0=-3.0, wolne=((0.3, -0.9, 0.2, 7.4, 1.1),))     # trawa aż pod obiektyw: jej brzeg był widać na dole kadru
    S = straznik5(0.7)

    def st(t):
        o1, o2 = gl(t, ok, ok + 0.16), gl(t, ok2, ok2 + 0.13)
        return dict(poz=(*STR, 0), tulow=(8 + 10 * gl(t, ok, N / KL), 0, 0), glowa=(-22 - 14 * gl(t, ok, ok + 0.9), 0, 0), oczy=dict(zamk=1 - 0.90 * o1, zamkP=1 - 0.90 * o2, zrenica=klucze(t, (ok, 0.09), (ok + 0.35, 0.035)), moc=1.5, z=-0.02), brwi=(0.0, 0.9 * o2), krysztal=1.0 * gl(t, ok2 + 0.10, ok2 + 0.6), sila=60, stopaL=O3.KROK)
    straz5(S, N, st)
    cr = crycket(1.3)
    m = K5.miecz(K5.mat5())

    def gra(t):
        c = gl(t, ok2 - 0.05, ok2 + 0.25)
        p = dict(poz=(0.30, 4.55 - 0.22 * c, 0), kier=180, tulow=(4 - 10 * c, 0, 0), glowa=(16 + 10 * c, 0, 0), stopaL=(0.30, -0.08, 0), stopaP=(-0.30, 0.10 + 0.16 * c, 0), ogon=C.OGON)
        p["siegP"], p["siegL"] = (-0.70, -0.46, 0.10), (0.52, -0.40, 0.10)
        p["biegunP"] = (-0.9, 0.3, -0.4)
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (6, 6)), (ok, (6, 6)), (ok + 0.14, (30, 18)), (ok2 + 0.2, (44, 26)))
        return p
    G.graj(cr, gra, N, ziarno=2, po=lambda kl, t, K: (bpy.context.view_layer.update(), miecz_w_dol(m, kl, K, (-0.55, -0.45, 0.70))), zycie=0.5)
    R.swiatlo("AREA", (-2.6, 1.2, 3.2), (0.3, 4.6, 1.3), 170, CHLOD, 1.2).visible_camera = False
    G.kamera(N, lambda t: dict(poz=(0.42, -1.05 + 0.20 * t, 0.62), cel=(-0.02, 7.2, 3.62), ogn=25.5 + 0.6 * t, przysl=2.4, ostrosc=klucze(t, (0, (0.3, 4.0, 1.4)), (ok - 0.05, (0.3, 4.0, 1.4)), (ok + 0.3, (*STR, 6.2))), reka=0.14), ((ok + 0.02, 0.010, 0.12), (ok2 + 0.02, 0.016, 0.16)))


def u8(N, D):
    """Kamienna dłoń zgarnia powietrze: mały wjeżdża ślizgiem pod palcami."""
    ch = T["chwyt5"] - D
    O3.las3(N, trawa=((-3.2, 3.4, 0.7, 8.0),), gest=200, moc=620, tyl=420, pyl=50, y0=-3.0, wolne=((0.3, -0.9, 0.4, 8.6, 1.2),))
    S = straznik5(0.6)
    ZL = Vector((0.10, 7.05, 2.30))                                                       # nadgarstek w chwili zaciśnięcia

    def st(t):
        u = gl(t, ch - 0.55, ch)
        w = gl(t, ch + 0.35, ch + 1.0)
        c = Vector((-2.9, 6.6, 4.6)).lerp(ZL, u) + Vector((0, 0, 0.10 * imp(t, ch, 0.25)))
        c = c.lerp(Vector((-1.10, 6.70, 4.30)), w)
        zac = gl(t, ch - 0.10, ch + 0.05)
        return dict(poz=(*STR, 0), tulow=(26 + 14 * u - 16 * w, -10 * u, 0), glowa=(-28 - 8 * u + 4 * w, -4 - 14 * w, 4 * w), oczy=dict(zamk=0.10 + 0.5 * imp(t, ch + 0.8, 0.24), zrenica=0.035 + 0.04 * w, moc=1.4, z=-0.03, x=-0.03 * w), brwi=(0.5 * w, 0.9 * (1 - w)), krysztal=0.9, sila=50, stopaL=O3.KROK,
                    rekaP=(c, Vector((0.10, -0.30, -0.95)).lerp(Vector((0.35, -0.55, 0.60)), w), Vector((0.0, -0.95, 0.30)).lerp(Vector((-0.6, 0.6, 0.5)), w), (-1, 0.3, 0.2)), palceP=[0.10 + 0.85 * zac] * 5,
                    rekaL=(Vector((2.9, 7.7, 3.5)).lerp(Vector((3.1, 7.9, 4.3)), gl(t, ch - 0.5, ch)), (0.55, -0.35, 0.55), (0.1, 0.95, 0.2), (1, 0.4, -0.4)), palceL=0.25)       # w bok i w górę: zwisająca stała na drodze kota
    straz5(S, N, st)
    cr = crycket(1.4)
    m = K5.miecz(K5.mat5())
    pe, kon = petla_pas(cr, 0.10)
    wl = K4.wloczka(44, 0.030, 160)
    V, TE = 3.9, 3.7
    ts = ch - 0.26                                                                        # początek ślizgu

    def droga(t):
        y = 3.55 + V * min(t, ts) + 3.4 * max(0.0, min(t, ch + 0.55) - ts)
        x = 0.15 + 2.15 * gl(t, ts - 0.10, ch + 0.42)                                     # szeroko, obok nogi olbrzyma
        return x, y

    def gra(t):
        x, y = droga(t)
        s = gl(t, ts - 0.07, ts + 0.20) * (1 - gl(t, ch + 0.34, ch + 0.60))                    # sześć klatek na położenie się: krócej wygląda jak przeskok
        p = G.marsz((0, 0, 0), 180, V / (2 * TE * SC), TE, SC, t, 0.0, 99.0, 0.0, 1.3)
        p["poz"] = (x, y, 0.02 + p["poz"][2])
        p["kier"] = 180 - 42 * gl(t, ts - 0.08, ch) + 30 * gl(t, ch + 0.22, ch + 0.6)
        p["tulow"] = (18 - 52 * s, 0, 8 * s)
        if s > 0.01:                                                                       # ślizg na plecach pod palcami
            p["stopaL"], p["stopaP"] = (0.26, -0.70 * s, 0.10 * s), (-0.26, -0.55 * s, 0.05 * s)
            p["biodra"] = (0, 0.10 * s, -0.42 * s)
        p["glowa"] = (8 + 26 * s, 0, 0)
        p["siegP"], p["siegL"] = (-0.72, -0.20, 0.12), (0.62, -0.10, 0.30)
        p["biegunP"] = (-0.5, 0.1, -1.0)                                                  # łokieć pod mieczem, nie w nim
        p["uchoL"] = p["uchoP"] = (30, 20)
        return p

    def pk(kl, t, K):
        bpy.context.view_layer.update()
        ustaw(m, kl, dlon(K, "P"), lok(K, (-0.55, 0.62, 0.40)), lok(K, (0, -0.3, 1)))
        k0 = K["B"]["biodra"].matrix_world @ kon
        pkt = nitka_miedzy(k0, (-0.80, -1.5, 0.30), 0.30, 44, 0.10, t * 6)
        wloczka_klatka(wl, kl, [Vector((q.x, q.y, max(0.06, q.z))) for q in pkt])
    G.graj(cr, gra, N, ziarno=2, po=pk, zycie=0.2, wiatr=-2.2)
    G.pyl(N, (ch,), (-0.8, 0.8), (6.2, 7.4), (0.05, 0.9), 90, 0.018, "4E5A3A", 5.0)
    G.pyl(N, [ts + 0.05 * i for i in range(8)], (0.2, 1.2), (5.6, 7.6), (0.02, 0.06), 9, 0.014, "4E6A2A", 6.0)
    R.swiatlo("AREA", (3.4, 1.4, 3.6), (0.4, 6.0, 1.4), 240, "CFE6FF", 1.4).visible_camera = False
    R.swiatlo("AREA", (-3.8, 3.0, 4.6), (-0.3, 7.4, 3.6), 260, "BFD4FF", 1.4).visible_camera = False
    G.kamera(N, lambda t: dict(poz=(0.75, -0.35 + 1.05 * gl(t, 0, ch), 0.72), cel=(0.10 + 0.40 * gl(t, ts, ch + 0.5), 7.2, 2.72 - 0.25 * gl(t, ch - 0.3, ch)), ogn=25.0, przysl=2.4, ostrosc=(0.3, 6.4, 1.6), reka=0.30), ((ch, 0.050, 0.14),))


NOGI = Vector((STR[0], STR[1] - 0.10, 0))                                                 # środek między nogami olbrzyma


def obwod(fi, h=1.0, z=0.98):
    """Punkt włóczki na nogach Strażnika (elipsa); h = luz."""
    a = rad(fi)
    return NOGI + Vector((1.52 * h * math.cos(a), 0.98 * h * math.sin(a), z))


def u28(N, D):
    """Jedno okrążenie: włóczka owija nogi olbrzyma, a on szuka kota nie z tej strony."""
    sz = T["szarp5"] - D
    O3.las3(N, trawa=((-3.4, 3.6, 4.2, 11.4),), gest=210, moc=820, tyl=560, pyl=50, bez=(1,), zaglab=0.05, wolne=((3.4, 3.0, -0.2, 9.0, 1.5), (-0.2, 6.2, -0.2, 11.6, 2.4)))
    S = straznik5(0.6, korona=False)
    F0, F1 = -30.0, 288.0

    def fi_(t):
        return F0 + (F1 - F0) * min(1.0, max(0.0, t / (sz - 0.10)))

    def st(t):
        u = (fi_(max(0.0, t - 0.45)) - 60) / 1.0                                            # głowa spóźniona o pół sekundy
        g = 34 * math.sin(rad(u))
        def r(x, y, h):                                                                    # ręce idą za skrętem tułowia
            return Vector((*STR, 0)) + Q(O, 0.4 * g) @ Vector((x, y, h))
        return dict(poz=(*STR, 0), tulow=(20, 0.4 * g, 0), glowa=(-34, 0.8 * g, 0), oczy=dict(zamk=0.08, zrenica=0.05, moc=1.4, z=-0.04), brwi=(0.3, 0.3), krysztal=0.8, sila=40, stopaL=O3.KROK, palceL=0.2, palceP=0.2,
                    rekaL=(r(3.1, -1.3, 4.4), (0.45, -0.30, 0.80), (0.1, 0.95, 0.2), (1, 0.4, -0.4)), rekaP=(r(-3.1, -1.3, 4.4), (-0.45, -0.30, 0.80), (-0.1, 0.95, 0.2), (-1, 0.4, -0.4)))
    straz5(S, N, st)
    cr = crycket(1.3)
    m = K5.miecz(K5.mat5())
    pe, kon = petla_pas(cr, 0.10)
    wl = K4.wloczka(96, 0.036, 320)
    TE = 4.4

    def miejsce(t):
        a = rad(fi_(t))
        wyb = max(0.0, t - (sz - 0.10))
        return NOGI + Vector((2.35 * math.cos(a), 2.05 * math.sin(a), 0)) + Vector((0.9, -2.6, 0)) * wyb

    def gra(t):
        a, b = miejsce(t - 0.09), miejsce(t + 0.09)                                       # szersze okno: przy szarpnięciu obraca się przez kilka klatek
        v = (b - a) / 0.18
        p = G.marsz((0, 0, 0), 0, max(0.6, v.length) / (2 * TE * SC), TE, SC, t, -1.0, 99.0, 0.0, 1.35)
        sz_ = gl(t, sz - 0.05, sz + 0.05)
        p["poz"] = tuple(miejsce(t) + Vector((0, 0, p["poz"][2])))
        p["kier"] = kier_do(v.x, v.y)
        p["tulow"] = (20 - 30 * sz_, 0, -12 * (1 - sz_))
        p["glowa"] = (10, 0, 0)
        p["siegP"], p["siegL"] = (-0.72, -0.20, 0.20), (0.62, -0.30, 0.20)
        p["biegunP"] = (-0.5, 0.1, -1.0)
        p["usta"] = 0.6
        p["oczy"] = dict(zamk=0.05, zrenica=0.11)
        p["brwi"] = (0.0, 0.0, 16)
        p["uchoL"] = p["uchoP"] = (32, 22)
        return p

    def pk(kl, t, K):
        bpy.context.view_layer.update()
        ustaw(m, kl, dlon(K, "P"), lok(K, (-0.55, 0.62, 0.40)), lok(K, (0, -0.3, 1)))
        k0 = K["B"]["biodra"].matrix_world @ kon
        f = fi_(t)
        h = 1.22 - 0.22 * gl(t, sz - 0.12, sz)
        n1, n2, n3 = 14, 64, 18
        st_ = obwod(F0 - 40, h)
        l1 = nitka_miedzy((-0.9, 0.4, 0.30), st_, 0.25 * (1 - gl(t, sz - 0.12, sz)), n1, 0.05, t * 5)
        l2 = [obwod(F0 - 40 + (max(f, F0) - F0 + 40) * i / (n2 - 1), h, 0.98 + 0.10 * i / (n2 - 1)) for i in range(n2)]
        l3 = nitka_miedzy(l2[-1], k0, 0.10 * (1 - gl(t, sz - 0.12, sz)), n3, 0.04, t * 7)
        wloczka_klatka(wl, kl, l1 + l2 + l3)
    G.graj(cr, gra, N, ziarno=2, po=pk, zycie=0.2, wiatr=-2.0)
    G.pyl(N, [0.12 * i for i in range(1, 17)], (-2.6, 2.2), (6.8, 10.8), (0.02, 0.06), 9, 0.014, "4E6A2A", 6.0)
    R.swiatlo("AREA", (2.2, 3.0, 5.4), (0, 8.6, 1.2), 420, "CFE6FF", 1.6).visible_camera = False
    G.kamera(N, lambda t: dict(poz=(2.55 - 0.15 * t, 2.35 + 0.15 * t, 4.35), cel=(-0.10, 8.55, 1.50), ogn=26.5 + 0.6 * t, przysl=3.2, ostrosc=(0.0, 8.0, 0.9), reka=0.22), ((sz, 0.022, 0.10),))


def u29(N, D):
    """Olbrzym powoli leci na plecy jak ścięte drzewo. BUM."""
    pa, bu = T["pada"] - D, T["bum"] - D
    O3.las3(N, trawa=((-3.2, 3.4, -1.6, 9.0),), gest=190, moc=900, tyl=700, pyl=60, y0=-4.0, bez=(1, 3), wolne=((3.4, -0.5, 0.0, 9.0, 1.6), (-0.2, 8.0, -0.2, 17.5, 2.6)))
    S = straznik5(0.7)

    def kat(t):
        u = max(0.0, min(1.0, (t - pa) / (bu - pa)))
        return 90 * u ** 2.5 - (3.0 * imp(t, bu, 0.34) + 1.0 * imp(t, bu + 0.34, 0.2) if t > bu else 0.0) + 2.2 * math.sin(t * 9) * gl(t, 0, 0.2) * (1 - gl(t, pa, pa + 0.4))

    def st(t):
        k = kat(t)
        r = gl(t, 0.0, 0.45)
        f = math.sin(t * 11) * (1 - gl(t, bu - 0.2, bu))
        sx, sy = STR
        return dict(poz=(*STR, 0), pad=k, wz=1.28 * math.sin(rad(max(0, min(90, k)))), tulow=(20 - 26 * r, 0, 0), glowa=(-30 + 22 * r, 0, 5 * f), oczy=dict(zamk=0.0, dol=0.0, zrenica=0.028, moc=1.4), brwi=(0.9 * r, 0.0), krysztal=0.9, sila=60,
                    rekaL=(Vector((sx + 2.7, sy - 1.0 + 0.4 * f, 6.4 + 0.5 * f)), (0.5, -0.2, 0.85), (0.2, 0.95, 0.1), (1, 0.4, -0.4)), rekaP=(Vector((sx - 2.7, sy - 1.0 - 0.4 * f, 6.4 - 0.5 * f)), (-0.5, -0.2, 0.85), (-0.2, 0.95, 0.1), (-1, 0.4, -0.4)), palceL=0.05, palceP=0.05)
    straz5(S, N, st)
    wn = K4.wloczka(90, 0.036, 300)
    for kl in range(-1, N + 3):                                                             # pętla na kostkach idzie razem z nogami
        r = S["B"]["root"]
        bpy.context.scene.frame_set(kl)
        mt = r.matrix_world @ (Matrix.Translation(Vector((*STR, 0)))).inverted()
        wloczka_klatka(wn, kl, [mt @ obwod(360 * 1.6 * i / 89, 1.0, 0.92 + 0.18 * i / 89) for i in range(90)])
    cr = crycket(1.4)
    m = K5.miecz(K5.mat5())
    pe, kon = petla_pas(cr, 0.10)
    wl = K4.wloczka(30, 0.030, 90)

    def gra(t):
        q = gl(t, bu - 0.05, bu + 0.10)
        p = dict(poz=(-0.42, 5.00, 0.16 * imp(t, bu + 0.02, 0.30)), kier=174, tulow=(-16 + 16 * gl(t, pa, pa + 0.5), 0, 0), glowa=(klucze(t, (0, 20), (pa + 0.9, 24), (bu, 4)), 6, 0), stopaL=(0.32, -0.34, 0), stopaP=(-0.30, 0.10, 0), ogon=C.OGON)
        p["siegP"], p["siegL"] = (-0.78, -0.30, 0.20), (0.46, -0.52, 0.20 + 0.45 * q)
        p["biegunP"] = (-0.9, 0.3, -0.4)
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (18, 10)), (bu - 0.1, (4, 0)), (bu + 0.08, (56, 34)))
        return p

    def pk(kl, t, K):
        bpy.context.view_layer.update()
        ustaw(m, kl, dlon(K, "P"), lok(K, (-0.55, -0.35, 0.72)), lok(K, (0, -0.3, 1)))
        k0 = K["B"]["biodra"].matrix_world @ kon
        cel = obwod(-60, 1.0, 0.70)
        wloczka_klatka(wl, kl, nitka_miedzy(k0, cel, 0.02 + 0.5 * gl(t, pa + 0.2, bu), 30, 0.02, t * 4))
    G.graj(cr, gra, N, ziarno=2, po=pk, zycie=0.4)
    G.pyl(N, (bu, bu + 0.05), (-2.4, 2.2), (9.5, 16.5), (0.05, 0.6), 160, 0.030, "5A6A4A", 4.0)
    G.pyl(N, (bu + 0.1,), (-3.5, 3.5), (3.5, 10.0), (4.5, 7.5), 70, 0.024, "5A7A3A", 2.2)               # liście z koron
    G.dym(N, (0.0, 11.0, 0.5), bu, 40, 0.10, 2.4, 2.4, "8FA08A")
    R.swiatlo("AREA", (4.2, 1.2, 4.4), (0.4, 7.0, 2.2), 420, "CFE6FF", 1.8).visible_camera = False
    G.kamera(N, lambda t: dict(poz=(2.05 - 0.10 * t, -1.35 + 0.15 * t, 0.95), cel=(-0.02, 9.2, klucze(t, (0, 3.60), (pa + 0.7, 3.50), (bu, 2.45), (N / KL, 2.35))), ogn=25.5, przysl=2.8, ostrosc=(0.0, 8.8, 2.5), reka=0.18), ((bu, 0.120, 0.22),))


# ------------------------------------------------------------------ 9–11. na piersi olbrzyma
LEZY = dict(poz=(-0.20, 3.90, 0), pad=90.0, wz=1.28, tulow=(-4, 0, 0))                     # leży na plecach głową w głąb lasu
KRY = Vector((-0.20, 8.62, 2.66))                                                         # czubek kryształu, gdy leży
ST5 = Vector((-0.20, 7.42, 2.42))                                                         # tu Crycket stoi na jego piersi (na omszałym głazie `plyta`)


def plyta():
    """Płaski głaz na piersi Strażnika pod łapami Crycketa: pierś ma wgłębienia i kot wisiałby nad nimi."""
    v, f = K3.glaz((0.70, 0.56, 0.19), 3.8, 70, 905, 0.07)
    o = K5.obiekt("s_plyta", K5.siatka("s_plyta", v, f, K3.materialy()["kamien"], True), None, (ST5.x, ST5.y + 0.10, ST5.z - 0.185), None)
    return K3._gladz(o, 0.05)


def las_lezy(N, **k):
    """Las wokół leżącego: polana bez pni między kamerą (po stronie głowy) a Crycketem."""
    O3.las3(N, **{**dict(trawa=((-3.4, 3.4, 1.0, 12.5),), gest=150, moc=760, tyl=420, pyl=60, y0=-6.0, bez=(3,), wolne=((-0.2, 2.0, -0.2, 15.5, 2.8),)), **k})


def zlamany(M):
    """Miecz pęknięty w dwóch trzecich: (rękojeść z dolną częścią, czubek na drzazdze); czubek ma zawias w punkcie pęknięcia."""
    import bmesh
    ZP = 1.06
    dol, gora = K5.miecz(M), K5.miecz(M)
    dol.name, gora.name = "miecz_dol", "miecz_gora"
    zaw = K5.pusty("miecz_zawias", dol, (0, 0, ZP))
    n = Vector((0.55, 0.0, 1.0)).normalized()
    for kor, gorna in ((dol, False), (gora, True)):
        for o in [q for q in kor.children_recursive if q.type == "MESH"]:
            o.data = o.data.copy()
            m = kor.matrix_world.inverted() @ o.matrix_world
            bm = bmesh.new()
            bm.from_mesh(o.data)
            co, no = m.inverted() @ Vector((0, 0, ZP)), (m.inverted().to_3x3() @ n).normalized()
            g = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_inner=gorna, clear_outer=not gorna)
            kr = [e for e in g["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
            if kr:
                bmesh.ops.holes_fill(bm, edges=kr, sides=0)
            bm.to_mesh(o.data)
            bm.free()
    gora.parent = zaw
    gora.location = (0, 0, -ZP)
    return dol, zaw, gora


def na_piersi(p):
    if not bpy.data.objects.get("s_plyta"):
        plyta()
    p.setdefault("stopaL", (0.30, -0.10, 0))
    p.setdefault("stopaP", (-0.30, 0.12, 0))
    p.setdefault("ogon", C.OGON)
    p["poz"], p["kier"] = tuple(ST5 + Vector(p.get("d", (0, 0, 0)))), p.get("kier", 180)
    p.pop("d", None)
    return p


def cyfry(tekst, kolor="FFFFFF", sk=0.62):
    """Liczba obrażeń jak w grze: biały napis z czarną obwódką, zwrócony do kamery w głębi lasu (+Y)."""
    k = K5.pusty("obrazenia")
    r = Q(O, 180) @ Q(X, 90)
    a = K4._napis(tekst, sk, 0.030, F.m_swiatlo("cyfry_" + kolor, kolor, 2.6), k, (0, 0.030, 0), r)
    b = K4._napis(tekst, sk, 0.012, F.m_gladki("cyfry_cz", "050308", 0.9), k, (0, 0, 0), r)
    b.data.offset = 0.045
    return k


def u9(N, D):
    """Crycket z całej siły wali deską w kryształ. −2. Świerszcz. Czubek miecza odpada."""
    ci, od = T["cios"] - D, T["odpada"] - D
    s1, s2 = [q - D for q in T["swierszcz"]]
    las_lezy(N)
    S = straznik5(0.6)
    straz5(S, N, lambda t: dict(LEZY, glowa=(24, 0, 0), oczy=dict(zamk=0.18 + 0.75 * imp(t, s1 + 0.3, 0.22), zrenica=0.05, moc=1.3, z=0.05), brwi=(0.35 * gl(t, ci + 0.3, ci + 0.8), 0.2), krysztal=0.9 + 0.5 * imp(t, ci, 0.2), sila=70, oddech=0.0))
    cr = crycket(1.5)
    M = K5.mat5()
    caly = K5.miecz(M)
    dol, zaw, gora = zlamany(M)
    cy = cyfry("-2")

    def gra(t):
        m = gl(t, ci - 0.16, ci - 0.005)
        s = t - ci
        dr_ = math.exp(-max(0, s) / 0.16) * math.sin(s * 95) if s > 0 else 0
        hop = 0.62 * math.sin(math.pi * odc(t, 0.0, ci - 0.03)) if t < ci else 0.0
        c, k = O3.bron_w_gorze(t, m)
        p = na_piersi(dict(d=(0, -1.15 * (1 - gl(t, 0.0, ci - 0.05)), hop)))
        p["tulow"] = (12 + 20 * m + 1.5 * dr_, 6 * m, 0)
        w = gl(t, s1 + 0.15, s1 + 0.55)                                                    # patrzy na liczbę, na miecz, na nas
        p["glowa"] = (klucze(t, (0, 6), (ci, 16), (s1 + 0.1, 18), (s1 + 0.5, 30), (s2, 30), (s2 + 0.3, 14), (od + 0.1, 6)) + 3 * dr_, klucze(t, (0, 0), (s1 + 0.1, 0), (s1 + 0.5, 6), (s2 + 0.3, -8)), 0)
        p["siegP"], p["biegunP"] = (c.x, c.y, c.z + 0.02 * dr_), (-1.0, 0.2, 0.0)
        p["siegL"] = tuple(Vector((0.62, -0.50, 0.70)).lerp(Vector((0.05, -1.02, 0.10)), m))
        p["usta"] = klucze(t, (0, 1.2), (ci, 1.3), (ci + 0.14, 0.08))
        p["oczy"] = dict(zamk=klucze(t, (0, 0.16), (ci - 0.10, 0.20), (ci - 0.02, 1.0), (ci + 0.14, 1.0), (ci + 0.34, 0.0), (s2 + 0.4, 0.0), (od + 0.35, 0.34)), dol=0.10, x=klucze(t, (0, 0), (s1 + 0.1, 0.0), (s1 + 0.4, 0.03), (s2, 0.03), (s2 + 0.25, -0.02)), z=klucze(t, (0, 0), (s1 + 0.4, 0.06), (s2, 0.06), (s2 + 0.3, -0.04), (od + 0.2, -0.05)), zrenica=0.09)
        p["brwi"] = klucze(t, (0, (-0.02, -0.02, 30)), (ci + 0.1, (-0.02, -0.02, 30)), (ci + 0.4, (0.10, 0.10, -8)), (od + 0.3, (0.04, 0.10, -14)))
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (24, 16)), (ci + 0.05, (24, 16)), (ci + 0.35, (0, 0)), (od, (4, 6)), (od + 0.35, (14, 44)))
        return p

    def pk(kl, t, K):
        bpy.context.view_layer.update()
        _, k = O3.bron_w_gorze(t, gl(t, ci - 0.16, ci - 0.005))
        s = t - ci
        dr_ = math.exp(-max(0, s) / 0.18) * math.sin(s * 90) if s > 0 else 0
        kr = lok(K, k + Vector((0.04 * dr_, 0, 0.06 * dr_)))
        pl = t >= ci
        for o, wid in ((caly, not pl), (dol, pl)):
            ustaw(o, kl, dlon(K, "P"), kr, lok(K, (-1, 0, 0.15)))
            for q in o.children_recursive:
                if q.type == "MESH" and q.name.split("_")[0] == "miecz":
                    q.hide_render = not wid
                    q.keyframe_insert("hide_render", frame=kl)
        u = odc(t, od, od + 0.42)
        kat = 16 * gl(t, ci, ci + 0.06) + 7 * dr_ + 3 * math.sin(t * 5) * gl(t, ci + 0.2, ci + 0.6) + 60 * gl(t, od - 0.05, od + 0.10)
        zaw.rotation_quaternion = Q(Y, -kat) @ Q(X, -340 * u)
        g = dol.matrix_world.to_3x3().inverted() @ Vector((0.10 * u, 0.10 * u, -2.3 * u * u))
        zaw.location = Vector((0, 0, 1.06)) + g
        F.nagraj(zaw, kl)
        a = gl(t, ci + 0.02, ci + 0.12)
        cy.location = KRY + Vector((0.50, 0.35, 0.50 + 0.75 * wyj(t, ci + 0.02, ci + 0.50) + 0.10 * gl(t, ci + 0.5, ci + 2.4)))
        cy.scale = (max(0.001, a * (1 + 0.45 * imp(t, ci + 0.03, 0.22)) * (1 - gl(t, ci + 2.1, ci + 2.4))),) * 3
        F.nagraj(cy, kl, rot=False, sk=True)
    G.graj(cr, gra, N, ziarno=2, mrug=(s1 + 0.62, s2 + 0.55), po=pk, zycie=0.3)
    K5.iskry(N, (ci,), tuple(KRY + Vector((0, 0, 0.05))), 34, 2.2, (0, 0.3, 1), 0.8, 0.007, 30, zycie=(0.2, 0.5))
    G.pyl(N, (ci,), (KRY.x - 0.3, KRY.x + 0.3), (KRY.y - 0.4, KRY.y + 0.2), (KRY.z, KRY.z + 0.3), 30, 0.016, "8A6A44", 6.0, 2.7)
    R.swiatlo("AREA", (-2.2, 11.6, 5.6), tuple(ST5 + Vector((0, 0, 1.2))), 210, "DCE8FF", 1.4).visible_camera = False
    bez_oczu(R.swiatlo("AREA", (0.2, 9.9, 3.1), tuple(ST5 + Vector((0, 0, 1.3))), 46, FIOLET, 0.9, nazwa="fiolet_dol"), cr).visible_camera = False
    G.kamera(N, lambda t: dict(poz=(0.62 - 0.05 * t, 12.15 - 0.10 * t, 3.60), cel=(-0.02, 7.4, klucze(t, (0, 3.93), (ci, 3.70), (N / KL, 3.68))), ogn=32 + 0.6 * t, przysl=2.2, ostrosc=(-0.2, 7.9, 3.68), reka=0.12), ((ci, 0.045, 0.12),))


def garsc(t, z, st=0.0):
    """Wielka prawa dłoń Strażnika zamyka się wokół Crycketa od prawej strony kadru (z lewej sterczy złamana deska); z = zaciśnięcie 0..1, st = drżenie."""
    c = Vector((-2.15, 8.44, 3.18)).lerp(Vector((-1.58, 8.24, 3.38)), z) + Vector((0.012 * math.sin(t * 61), 0, 0.010 * math.sin(t * 53))) * st
    return dict(rekaP=(c, Vector((0.80, -0.25, 0.42)).lerp(Vector((0.88, -0.38, 0.12)), z), Vector((-0.35, -0.90, 0.25)), (-1, 0.3, 0.3)), palceP=[0.06 + 0.50 * z] * 4 + [0.10 + 0.55 * z])


def w_garsci(N, D, S, t0, t1, tz, tl=99.0, cofa=99.0):
    """Wspólne ustawienie: dłoń nadlatuje w t0–t1, drży od tz, od `cofa` puszcza."""
    def st(t):
        z = gl(t, t0, t1) * (1 - gl(t, cofa, cofa + 0.9))
        f = 1.0 - 0.55 * gl(t, tz, tz + 1.4) * (0.6 + 0.4 * math.sin(t * 6.0))
        return dict(LEZY, fiolet=f, glowa=(24, 0, 0), oczy=dict(zamk=0.08, zrenica=0.04, moc=1.4, z=0.05), brwi=(0.0, 0.8 * f), krysztal=0.95 + 0.25 * math.sin(t * 13) * gl(t, tz, tz + 0.3), sila=70, swiat=True, **garsc(t, z, gl(t, tz - 0.1, tz) * (1 - gl(t, tz + 2.2, tz + 2.8))))
    straz5(S, N, st)


def u10(N, D):
    """Wielka dłoń zamyka się wokół małego kota."""
    ga = T["garsc"] - D
    las_lezy(N)
    S = straznik5(0.6)
    w_garsci(N, D, S, ga - 0.42, ga + 0.10, 99.0)
    cr = crycket(1.5)
    dol, zaw, gora = zlamany(K5.mat5())
    for q in gora.children_recursive:
        q.hide_render = True

    def gra(t):
        o = gl(t, ga - 0.40, ga - 0.12)
        p = na_piersi(dict(tulow=(10 - 14 * o, 0, 0)))
        p["glowa"] = (10 + 6 * o, 14 * o, 0)
        p["siegP"], p["siegL"] = (-0.48, -0.70, 0.10 + 0.2 * o), (0.42 - 0.22 * o, -0.60, 0.20 + 0.56 * o)
        p["oczy"] = dict(zamk=0.30 * (1 - o), dol=0.05, x=0.05 * o, z=0.03 * o, zrenica=0.09 - 0.045 * o)
        p["brwi"] = (0.04 + 0.12 * o, 0.10 + 0.06 * o, -14 - 6 * o)
        p["usta"] = 0.10 + 0.5 * o
        p["uchoL"] = p["uchoP"] = (14 + 30 * o, 44 - 14 * o)
        return p
    G.graj(cr, gra, N, ziarno=2, po=lambda kl, t, K: (bpy.context.view_layer.update(), ustaw(dol, kl, dlon(K, "P"), lok(K, (-0.30, -0.85, 0.25)), lok(K, (-1, 0, 0.15)))), zycie=0.3)
    R.swiatlo("AREA", (-2.2, 11.6, 5.6), tuple(ST5 + Vector((0, 0, 1.2))), 210, "DCE8FF", 1.4).visible_camera = False
    R.swiatlo("AREA", (0.2, 9.9, 3.1), tuple(ST5 + Vector((0, 0, 1.3))), 46, FIOLET, 0.9).visible_camera = False
    G.kamera(N, lambda t: dict(poz=(0.05, 12.6, 3.66), cel=(-0.40, 7.4, 3.73), ogn=30 + 3.0 * t, przysl=2.2, ostrosc=(-0.1, 7.9, 3.68), reka=0.16), ((ga + 0.08, 0.040, 0.16),))


def u30(N, D):
    """Blocky zapala się turkusem i mówi głosem taty: „Be gentle.”"""
    las_lezy(N, y0=-6.0, gest=170, bez=(0, 3), wolne=((-3.05, 2.4, -2.45, 7.2, 1.7), (-0.2, 2.0, -0.2, 15.5, 2.8)))
    st_ = LEKTOR["ojcieca"] - D
    BE = ("ojcieca", (0.0, 0.26, 0.8), (0.34, 0.24, 1.0), (0.60, 0.26, 0.6))
    S = K2.slime()

    def sl(t):
        mo = mowa(t, st_, BE[1:])
        z = gl(t, st_ - 0.10, st_ + 0.10)
        return dict(poz=(-2.55, 6.30, 0.06), kier=-14, wys=1 + 0.012 * math.sin(t * 3) + 0.06 * mo, blask=0.25 + 0.95 * z, moc=74, usta=(0.55 + 0.25 * mo, 0.20 + 0.90 * mo), mrug=0.0, patrz=(0.010, 0.016), listek=(5 * math.sin(t * 2.6), 5 * z))
    O3.slime_w(S, N, sl)
    R.swiatlo("AREA", (-4.2, 3.4, 2.6), (-2.5, 6.2, 0.6), 60, "CFE6FF", 1.0).visible_camera = False
    G.kamera(N, lambda t: dict(poz=(-3.05, 2.75 + 0.18 * t, 0.86), cel=(-2.52, 6.2, 0.74), ogn=37 + 2.0 * t, przysl=1.4, ostrosc=(-2.6, 5.7, 0.7), reka=0.10))


def u31(N, D):
    """Kamienne palce zatrzymują się o włos od futra: drżą i powoli puszczają, a w oczach walczą dwa kolory."""
    tz = 0.05
    las_lezy(N)
    S = straznik5(0.6)
    w_garsci(N, D, S, -1.2, -0.5, tz, cofa=2.35)
    cr = crycket(1.6)
    dol, zaw, gora = zlamany(K5.mat5())
    for q in gora.children_recursive:
        q.hide_render = True

    def gra(t):
        r = gl(t, 1.55, 2.15)
        p = na_piersi(dict(tulow=(-3 + 4 * r, 0, 0)))
        p["glowa"] = (klucze(t, (0, 14), (0.9, 12), (1.7, 4), (3.2, 2)), klucze(t, (0, 16), (0.8, 14), (1.6, -4), (3.2, -2)), klucze(t, (0, 0), (1.8, 5)))
        p["siegP"], p["siegL"] = (-0.48, -0.66, 0.30), (0.20, -0.58, 0.76)                      # lewa łapa przy brodzie, nad kamiennymi palcami
        p["oczy"] = dict(zamk=klucze(t, (0, 0.92), (0.25, 0.92), (0.55, 0.10), (N / KL, 0.02)), dol=0.08, x=klucze(t, (0, 0.05), (0.9, 0.05), (1.5, 0.0)), z=klucze(t, (0, 0.03), (1.5, -0.04)), zrenica=klucze(t, (0, 0.05), (1.4, 0.06), (2.4, 0.13)))
        p["brwi"] = klucze(t, (0, (0.15, 0.15, -20)), (1.6, (0.13, 0.13, -18)))
        p["usta"] = klucze(t, (0, 0.35), (1.2, 0.20), (2.2, 0.08))
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (52, 30)), (0.6, (40, 26)), (2.2, (8, 6)))
        return p
    G.graj(cr, gra, N, ziarno=2, mrug=(1.35,), po=lambda kl, t, K: (bpy.context.view_layer.update(), ustaw(dol, kl, dlon(K, "P"), lok(K, (-0.30, -0.85, 0.25)), lok(K, (-1, 0, 0.15)))), zycie=0.5)
    R.swiatlo("AREA", (-2.2, 11.6, 5.6), tuple(ST5 + Vector((0, 0, 1.2))), 190, "DCE8FF", 1.4).visible_camera = False
    lf = R.swiatlo("AREA", (0.2, 9.9, 3.1), tuple(ST5 + Vector((0, 0, 1.3))), 46, FIOLET, 0.9)
    lf.visible_camera = False
    G.kamera(N, lambda t: dict(poz=(0.20 - 0.04 * t, 11.9 - 0.16 * t, 3.74), cel=(-0.40, 7.4, 3.80), ogn=36 + 1.4 * t, przysl=1.8, ostrosc=(-0.1, 7.9, 3.88), reka=0.12))


def swiatla_piersi(fiolet=46, klucz=210):
    """Klucz z góry i odblask kryształu na twarzy kota; zwraca światło kryształu."""
    R.swiatlo("AREA", (-2.2, 11.6, 5.6), tuple(ST5 + Vector((0, 0, 1.2))), klucz, "DCE8FF", 1.4).visible_camera = False
    f = R.swiatlo("AREA", (0.2, 9.9, 3.1), tuple(ST5 + Vector((0, 0, 1.3))), fiolet, FIOLET, 0.9)
    f.visible_camera = False
    return f


def u11(N, D):
    """Crycket odkłada miecz, wyciąga jedną łapkę i delikatnie puka w kryształ. Pik."""
    od, pi = T["odklada"] - D, T["pik"] - D
    las_lezy(N)
    S = straznik5(0.6)
    straz5(S, N, lambda t: dict(LEZY, glowa=(4, 0, 0), oczy=dict(zamk=0.25, zrenica=0.05, moc=1.2, z=0.05), brwi=(0.2, 0.2), krysztal=0.85 + 0.9 * imp(t, pi, 0.5), sila=60))
    cr = crycket(1.6)
    dol, zaw, gora = zlamany(K5.mat5())
    for q in gora.children_recursive:
        q.hide_render = True
    PIK = Vector((-0.06, 8.60, 2.84))                                                     # łapka dotyka płaskiego czubka kryształu (z = 2,66)
    KLADZ = Vector((0.52, 8.26, 2.50))                                                    # po prawej ręce kota: ta sama łapa odkłada, a potem puka
    BOK = (38, 8, 0, -14, -14, -10)                                                       # koniec szalika zsunięty na lewą łapę: nie zasłania pukania

    def gra(t):
        o = gl(t, 0.10, od)                                                               # kuca i odkłada
        w = gl(t, od + 0.20, pi - 0.45)                                                   # łapka zawisa nad kryształem
        d = gl(t, pi - 0.30, pi) - 0.55 * gl(t, pi + 0.10, pi + 0.45)
        p = na_piersi(dict(d=(0, 0.46, 0)))
        p["stopaL"], p["stopaP"] = (0.30, 0.14, 0.0), (-0.30, 0.22, 0.0)
        p["biodra"] = (0.08 * w, 0.14 * (1 - o) - 0.24 * w, -0.40 * o)                    # kuca, a do pukania pochyla się w przód; stopy stoją
        p["tulow"] = (8 + 20 * o + 9 * w, -10 * w, 0)
        G.dlon_do(p, SC, "P", tuple(Vector((0.10, 8.32, 3.40)).lerp(KLADZ, o).lerp(PIK + Vector((0.08, 0.12, 0.26)), w).lerp(PIK, max(0.0, d)) + Vector((0.12, 0.22, 0.06)) * math.sin(math.pi * w)))
        G.dlon_do(p, SC, "L", (-0.78, 8.30, 2.62), o, (0.36, -0.62, 0.44))
        p["biegunP"], p["biegunL"] = (-0.9, 0.3, -0.3), (0.9, 0.3, -0.3)
        p["dlonP"] = (-22 * w, 0, 0)
        p["glowa"] = (klucze(t, (0, 0), (od, -14), (od + 0.5, -4), (pi, -6), (pi + 0.4, 0)), klucze(t, (0, 0), (od - 0.1, 14), (od + 0.4, 0)), klucze(t, (0, 0), (pi - 0.3, 5), (pi + 0.5, 7)))
        p["oczy"] = dict(zamk=klucze(t, (0, 0.18), (od, 0.30), (od + 0.4, 0.14), (pi - 0.05, 0.22), (pi + 0.3, 0.08)), dol=0.08, z=klucze(t, (0, -0.02), (od, -0.05), (pi, -0.05)), zrenica=0.13)
        p["brwi"] = klucze(t, (0, (0.10, 0.10, -14)), (pi, (0.13, 0.13, -20)))
        p["usta"] = 0.04 + 0.08 * gl(t, pi - 0.3, pi)
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (10, 10)), (pi - 0.05, (18, 14)), (pi + 0.15, (0, 0)))
        return p

    def pk(kl, t, K):
        bpy.context.view_layer.update()
        u = gl(t, od - 0.02, od + 0.06)
        q1 = baza(lok(K, (-0.30, -0.85, 0.05)), lok(K, (-0.2, 0, 1)))
        dol.location = dlon(K, "P").lerp(KLADZ + Vector((0, 0, 0.02)), u)
        dol.rotation_quaternion = q1.slerp(baza((0.84, 0.50, -0.20), (0, 0, 1)), u)
        F.nagraj(dol, kl)
        for i, cz in enumerate(K["B"]["szalik"]):
            cz.rotation_quaternion = Q(Y, -BOK[i] * gl(t, 0.10, od)) @ cz.rotation_quaternion
            F.nagraj(cz, kl, loc=False)
    G.graj(cr, gra, N, ziarno=2, mrug=(od + 0.35, pi + 0.62), po=pk, zycie=0.4)
    swiatla_piersi(52)
    G.kamera(N, lambda t: dict(poz=(2.72 - 0.11 * t, 10.86 - 0.10 * t, 3.72 - 0.09 * t), cel=(-0.15, klucze(t, (0, 8.28), (od + 0.35, 8.70), (3, 8.76)), klucze(t, (0, 3.50), (od + 0.3, 3.26), (3, 3.20))), ogn=26.5 + 1.3 * t, przysl=2.2
                               , ostrosc=klucze(t, (0, (-0.1, 8.3, 3.6)), (pi - 0.5, (-0.1, 8.7, 3.4)), (pi - 0.1, tuple(PIK))), reka=0.10))                   # z boku i nisko: widać całą łapkę i buzię


def u32(N, D):
    """Fioletowa skorupa pęka, oczy robią się zielone: „…That was gentle.”"""
    sk, st_ = T["skorupa"] - D, LEKTOR["s2"] - D
    BE = ((0.35, 0.22, 0.7), (0.60, 0.20, 0.6), (0.84, 0.34, 1.0), (1.20, 0.26, 0.5))
    las_lezy(N, trawa=((-3.4, 3.4, 4.0, 13.5),))
    S = straznik5(1.0)

    def f_(t):
        return 1 - gl(t, sk, sk + 0.55)

    def st(t):
        mo = mowa(t, st_, BE)
        g = 1 - f_(t)
        return dict(LEZY, fiolet=f_(t), glowa=(-12 - 3 * mo, 2 * math.sin(t * 1.2), 3 * g), oczy=dict(zamk=klucze(t, (0, 0.10), (sk, 0.0), (sk + 0.25, 0.0), (sk + 0.9, 0.30)) + 0.9 * imp(t, sk + 0.62, 0.22), dol=0.08 + 0.22 * g, zrenica=0.04 + 0.05 * g, moc=1.3, z=0.03), brwi=(0.55 * g + 0.15 * mo, 0.6 * (1 - g)), krysztal=0.95 + 0.7 * imp(t, sk, 0.5), sila=90, broda=(-7 * mo, 0), oddech=math.sin(t * 1.6))
    straz5(S, N, st)
    O4.iskry(N, ((sk, 0.05),), lambda t: KRY + Vector((0, 0, 0.15)), 60, 2.6, 0.020, "B45CFF")
    O4.iskry(N, ((sk + 0.10, 0.05),), lambda t: Vector((-0.20, 10.4, 2.75)), 40, 1.8, 0.014, "B45CFF")
    zi = R.swiatlo("AREA", (-0.2, 8.7, 4.4), (-0.2, 10.4, 2.4), 0, "66FF93", 1.2)
    zi.visible_camera = False
    G.swiatlo_klatki(zi, N, lambda t: 70 * (1 - f_(t)))
    R.swiatlo("AREA", (2.6, 8.0, 5.8), (-0.2, 10.4, 2.4), 260, "DCE8FF", 1.4).visible_camera = False
    R.swiatlo("AREA", (-3.2, 11.5, 4.6), (-0.2, 10.4, 2.4), 150, CHLOD, 1.2).visible_camera = False
    G.kamera(N, lambda t: dict(poz=(0.70 - 0.08 * t, 7.05 + 0.10 * t, 5.60 - 0.06 * t), cel=(-0.18, 9.50, 2.62), ogn=38 + 2.2 * t, przysl=2.4, ostrosc=(-0.2, 10.2, 2.7), reka=0.10), ((sk, 0.012, 0.20),))


# ------------------------------------------------------------------ 12–13. strzegł drzwiczek
DRZEWO = Vector((-0.35, 13.4, 0))                                                        # lico drzwiczek wypada na y = 11,2
#            x      y     h     r     żarówka     muchomory przy ścieżce, od nas do drzwiczek; stoją w pasie widocznym między Blockym a kotem
SCIEZKA = ((0.64, 6.80, 0.34, 0.20, 8), (-0.86, 7.40, 0.46, 0.27, 10), (0.74, 7.70, 0.40, 0.24, 9), (0.74, 9.95, 0.52, 0.30, 12), (-2.35, 11.60, 1.10, 0.62, 40), (0.52, 10.55, 0.36, 0.21, 9), (-1.22, 10.80, 0.42, 0.25, 10))


def para_tylem(N, y=5.2, gest=1.2):
    """Crycket i Blocky tyłem do kamery, z podniesionymi głowami."""
    cr = crycket(gest)
    S = K2.slime()
    return cr, S


def u12(N, D):
    """Strażnik odsuwa się: za plecami stoi puste drzewo z małymi drzwiczkami, a muchomory zapalają się jeden po drugim."""
    ws, gr = T["wstaje"] - D, [q - D for q in T["grzyby"]]
    GR = O3.las3(N, trawa=((-3.4, 3.6, 2.0, 11.0),), gest=190, moc=560, tyl=300, pyl=90, y0=-3.0, bez=(2, 3), zaglab=0.05, wolne=((0.4, -1.0, 0.0, 9.0, 1.9), (0.0, 9.0, -0.35, 14.0, 2.3)))
    dr = K5.drzewo_drzwi(tuple(DRZEWO), 0)
    for kl in range(-1, N + 3):
        K5.drzwi_klatka(dr, kl, 0.0)
    for g in GR:                                                                          # tło ledwo się tli i jaśnieje na końcu
        for kl in range(-1, N + 3):
            K3.grzyb_klatka(g, kl, 0.10 + 0.55 * gl((kl - 1) / KL, gr[3], gr[-1] + 0.6))
    for i, (x, y, h, r, za) in enumerate(SCIEZKA):
        g = K3.grzyb((x, y, float(K3._teren(np.array(x), np.array(y)))), h, r, ("C23A2A", "B3242E", "7A2A6E")[i % 3], TURKUS_, (3 - 2 * (i % 4), 5 if x < 0 else -5), 70 + i, 6, 1.0, za)
        for kl in range(-1, N + 3):
            t = (kl - 1) / KL
            K3.grzyb_klatka(g, kl, 0.03 + 1.05 * gl(t, gr[i], gr[i] + 0.20) + 0.7 * imp(t, gr[i] + 0.04, 0.35))
    S = straznik5(0.7)

    ODS = Vector((-3.70, 1.20, 0))                                                        # tyle odchodzi w bok
    BA = {q: Vector(K3.w3(K3.PIW["stopa" + q][0])) for q in "LP"}

    def st(t):
        (fp, zp), (fl, zl) = krok12(t + D, "P"), krok12(t + D, "L")
        u = 0.5 * (fp + fl)                                                                # tułów idzie między stopami
        k = zp - zl
        sch = gl(t, 0.0, ws + 0.5)

        def stopa(f, h, q):                                                                # stopa stoi w miejscu, dopóki nie przyjdzie jej kolej
            w = Q(O, -26 * u) @ (ODS * ((f - u) / K3.GS) + Q(O, 26 * f) @ BA[q]) - BA[q]
            return (w.x, w.y, 0.70 * h)
        return dict(poz=(STR[0] + ODS.x * u, STR[1] + ODS.y * u, 0), kier=26 * u, biodra=(0, 0, 0.07 * (zp + zl)), fiolet=0.0, tulow=(26 - 20 * sch + 1.5 * (zp + zl), -6 * u, 4.0 * k), glowa=(-26 + 8 * sch, klucze(t, (0, 0), (ws + 0.4, 0), (ws + 1.6, -20), (3.4, -20), (4.1, 6)), 0), oczy=dict(zamk=0.22 + 0.8 * imp(t, 2.6, 0.24), dol=0.20, zrenica=0.09, moc=1.1), brwi=(0.45, 0), krysztal=0.85, sila=60, stopaL=stopa(fl, zl, "L"), stopaP=stopa(fp, zp, "P"),
                    rekaL=(Vector((STR[0] + ODS.x * u + 2.35, STR[1] + ODS.y * u - 0.9, 3.4 + 0.5 * gl(t, ws + 1.5, ws + 2.1))), (0.55, 0.55, -0.45), (0.5, -0.5, 0.7), (1, 0.4, -0.3)), palceL=0.15, palceP=0.4)
    straz5(S, N, st)
    cr, sl_ = para_tylem(N)

    def gra(t):
        p = dict(poz=(1.35, 5.15, 0), kier=180, tulow=(-2, 0, 0), glowa=(klucze(t, (0, 26), (ws + 1.2, 22), (ws + 2.2, 4)), klucze(t, (0, 10), (ws + 0.4, 10), (ws + 1.6, 26), (ws + 2.4, 12)), 0), ogon=C.OGON)
        p["siegP"], p["siegL"] = (-0.52, -0.34, 0.06), (0.52, -0.34, 0.06)
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (16, 12)), (ws + 1.8, (0, 0)))
        return p
    G.graj(cr, gra, N, ziarno=2, zycie=0.6)
    O3.slime_w(sl_, N, lambda t: dict(poz=(-1.02, 5.35, 0.10 * imp(t, gr[0], 0.34)), kier=186, wys=1 + 0.012 * math.sin(t * 3) + 0.10 * imp(t, gr[0], 0.34), blask=0.35, moc=30, listek=(5 * math.sin(t * 2.3), 0)))
    R.swiatlo("AREA", (3.6, 2.4, 4.6), (0.4, 6.0, 1.6), 240, "CFE6FF", 1.6).visible_camera = False
    R.swiatlo("AREA", (-1.6, 9.6, 2.6), tuple(DRZEWO + Vector((0, -1.2, 1.4))), 170, "BFE6FF", 1.4).visible_camera = False
    G.kamera(N, lambda t: dict(poz=(0.42 - 0.03 * t, -1.35 + 0.34 * t, 1.62), cel=(-0.10 + 0.24 * gl(t, ws + 1.0, ws + 2.4), 11.0, klucze(t, (0, 3.55), (ws + 0.8, 3.45), (ws + 2.6, 2.45))), ogn=26.5 + 1.5 * t, przysl=2.8, ostrosc=klucze(t, (0, (*STR, 5.0)), (ws + 1.4, (*STR, 4.0)), (ws + 2.2, tuple(DRZEWO + Vector((0, -1.5, 0.9))))), reka=0.14), [(q - D, 0.020, 0.16) for q in STAPNIECIA])
    G.pyl(N, [q - D for q in STAPNIECIA], (-4.6, -0.4), (7.6, 10.2), (0.03, 0.20), 26, 0.020, "4E5A3A", 4.0)


def u13(N, D):
    """Przed progiem: na włóczce został jeden luźny krok. Drzwiczki skrzypią same i na twarz pada ciepłe światło."""
    li, dz = T["liczy"] - D, T["drzwi"] - D
    BE = slowa("c03a", (0.04, 0.14, 0.8), (0.42, 0.16, 0.8), (0.70, 0.24, 0.8))
    O3.las3(N, trawa=((-3.0, 3.0, 3.0, 11.5),), gest=190, moc=640, tyl=0, pyl=70, y0=-4.0, bez=(2, 3), zaglab=0.05, wolne=((0.15, 2.0, 0.15, 13.0, 1.5),))
    cr = crycket(1.7)
    pe, kon = petla_pas(cr, 0.10)
    # trzy odcinki włóczki, każdy ze skrętem na swoją długość (jedna krzywa dawała gęste pierścienie), i materiał, który zostaje czerwony w turkusowym świetle
    wl = [K4.wloczka(n, 0.028, s, "nitka13" + z_) for n, s, z_ in ((12, 8, "a"), (30, 15, "b"), (28, 105, "c"))]
    cz = K4.m_wloczka().copy()
    zc = next(x for x in cz.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    zc.inputs["Sheen Weight"].default_value = 0.10
    cz.node_tree.links.new(zc.inputs["Base Color"].links[0].from_socket, zc.inputs["Emission Color"])
    zc.inputs["Emission Strength"].default_value = 0.35
    for o in wl + [pe]:
        o.data.materials[0] = cz
    PC = Vector((0.12, 9.55, 0))                                                           # 1,65 od lica drzwiczek; kamera stoi w progu (drzewa tu nie budujemy)

    def gra(t):
        mo = mow(t, D, BE)
        s = gl(t, dz, dz + 0.9)
        p = dict(poz=tuple(PC), kier=180, tulow=(5 - 6 * s, 0, 0), ogon=C.OGON)
        p["siegP"], p["siegL"] = (-0.26, -0.74, 0.22 + 0.05 * gl(t, li - 0.6, li)), (0.34, -0.66, 0.12)
        p["biegunP"], p["biegunL"] = (-0.9, 0.3, -0.5), (0.9, 0.3, -0.5)
        p["glowa"] = (klucze(t, (0, 8), (0.12, 7), (li - 0.28, -19), (li + 0.9, -19), (li + 1.35, 1), (dz, 2), (dz + 0.5, 7)) + 1.4 * mo, klucze(t, (0, 0), (li, 4), (li + 1.2, 0)), klucze(t, (0, 0), (dz + 0.2, 0), (dz + 0.8, -6)))
        p["oczy"] = dict(zamk=klucze(t, (0, 0.04), (li - 0.5, 0.34), (li + 0.9, 0.34), (li + 1.3, 0.05), (dz + 0.3, 0.0)), dol=0.06 + 0.05 * s, z=klucze(t, (0, 0.0), (li - 0.4, -0.05), (li + 1.3, 0.0)), zrenica=klucze(t, (0, 0.13), (dz, 0.13), (dz + 0.5, 0.075)))
        p["brwi"] = klucze(t, (0, (0.06, 0.06, -10)), (li + 1.3, (0.10, 0.10, -16)), (dz + 0.4, (0.16, 0.16, -20)))
        p["usta"] = 0.04 + 0.66 * mo + 0.16 * s
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (6, 4)), (dz - 0.05, (6, 6)), (dz + 0.12, (-6, 0)))
        return p

    def pk(kl, t, K):
        bpy.context.view_layer.update()
        k0 = K["B"]["biodra"].matrix_world @ kon
        a, b = dlon(K, "P"), dlon(K, "L")
        l1 = nitka_miedzy(k0, b, 0.06, 12)
        l2 = nitka_miedzy(b, a, 0.27 - 0.03 * math.sin(t * 2), 30, 0.02, t)                # luźny ostatni krok zwisa między łapami
        l3 = nitka_miedzy(a, (0.9, 2.2, 0.35), 0.25, 28)
        for o, q in zip(wl, (l1, l2, l3)):
            wloczka_klatka(o, kl, q)
    G.graj(cr, gra, N, ziarno=2, mrug=(0.30, li + 1.25, dz + 0.75), po=pk, zycie=0.6)
    S = K2.slime()
    O3.slime_w(S, N, lambda t: dict(poz=(1.02, 9.05, 0), kier=168, wys=1 + 0.012 * math.sin(t * 3) - 0.10 * gl(t, dz, dz + 0.3), blask=0.25, moc=26, usta=(0.45, 0.15 + 0.5 * gl(t, dz, dz + 0.3)), patrz=(0, 0.01), mrug=imp(t, 1.7, 0.16), listek=(4 * math.sin(t * 2.2), 0)))
    cw = R.swiatlo("AREA", (0.55, 12.6, 1.25), (0.10, 9.4, 1.7), 0, "FFB45A", 0.35)
    cw.visible_camera = False
    G.swiatlo_klatki(cw, N, lambda t: 9 + 190 * gl(t, dz, dz + 1.1) * (1 + 0.04 * math.sin(t * 7)))
    R.swiatlo("AREA", (-2.4, 11.6, 3.8), (0.1, 9.4, 1.8), 95, "DCE8FF", 1.4).visible_camera = False
    R.swiatlo("AREA", (2.6, 6.6, 3.6), (0.1, 9.4, 1.8), 210, TURKUS_, 1.2).visible_camera = False
    G.kamera(N, lambda t: dict(poz=(-0.10 + 0.02 * t, 13.0 - 0.14 * t, 1.58), cel=(0.20, 9.4, klucze(t, (0, 1.72), (li - 0.4, 1.50), (li + 0.9, 1.50), (li + 1.5, 1.74))), ogn=33 + 1.5 * t, przysl=1.4, ostrosc=klucze(t, (0, (0.1, 9.0, 1.9)), (li - 0.5, (0.1, 10.2, 1.2)), (li + 0.9, (0.1, 10.2, 1.2)), (li + 1.35, (0.1, 10.1, 1.9))), reka=0.11))


# ------------------------------------------------------------------ uruchomienie
KOLEJNOSC = [1, 21, 2, 22, 3, 4, 24, 25, 5, 6, 7, 8, 28, 29, 9, 10, 30, 31, 11, 32, 12, 13]


def zakres(nr):
    """(nazwa, początek w filmie, liczba klatek, przesunięcie numerów, katalog ujęcia)."""
    if nr in CZESCI:
        kn, od, do = CZESCI[nr]
        uj = UJECIA[kn - 1]
        a, b = int(round(od * KL)), int(round(do * KL))
        return "%s (%d)" % (uj[3], nr), od, b - a, a - int(round(uj[1] * KL)), kn
    _, od, do, nazwa = UJECIA[nr - 1]
    return nazwa, od, int(round(do * KL)) - int(round(od * KL)), 0, nr


if __name__ == "__main__":
    O4.A[:] = A
    O4.zakres, O4.opcja = zakres, opcja                                                  # wspólna pętla renderu z odcinka 4
    for _n in list(globals()):
        if _n[0] == "u" and _n[1:].isdigit():
            setattr(O4, _n, globals()[_n])
    O4.main()
