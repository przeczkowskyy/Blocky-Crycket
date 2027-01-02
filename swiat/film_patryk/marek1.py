# -*- coding: utf-8 -*-
"""Seria „Marek ginie codziennie”, odcinek 1 „Marek przeżył” (TikTok, pion, 30 kl./s).

    blender -b --factory-startup --python swiat/film_patryk/marek1.py -- <repo> <folder klatek> --potwory <folder> [--kl 0:9999:1] [--rozm 1080x1920] [--probki 8] [--chwile s,s]

Marek (mroczny elf), koty, kowal, plac i jajko to modele z gry; troll i galareta też, razem z klipami ataku: potwory_blend.py zapisuje je
do <folder>. Pozy i rekwizyty pochodzą z film.py … film4.py, długości ujęć z czasy_m1.py. Nowe tu: pokój Marka z licznikiem, zegar, łapa.
"""
import importlib.util
import json
import math
import os
import random
import sys
import time

import bpy
from mathutils import Vector

_A = sys.argv[sys.argv.index("--") + 1:]


def _modul(n):
    s = importlib.util.spec_from_file_location(n, _A[0] + "/swiat/film_patryk/%s.py" % n)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


M4 = _modul("film4")
TM = _modul("czasy_m1")
globals().update({k: v for k, v in vars(M4).items() if not k.startswith("__")})
M3 = M4.M3
KP = Vector((3000.0, 2300.0, 0.3))                                            # pokój Marka


# ------------------------------------------------------------------ postacie
MAREK2, MAREK3 = F.kot("mroczny_elf", False), F.kot("mroczny_elf", False)
ORK, GOB, BOG = F.kot("ork", False), F.kot("goblin", False), F.kot("polbog", False)
LAPA = kopia(MAREK["rekaP"])                                                  # łapa, która macha, gdy po Marku nie widać nic więcej


class Potwor:
    """Model i klipy z gry; zaczep w pustym obiekcie, żeby dało się go skalować i stawiać jak resztę."""

    def __init__(s, n):
        p = F.arg("--potwory", "")
        s.j = json.load(open("%s/%s.json" % (p, n), encoding="utf-8"))
        with bpy.data.libraries.load("%s/%s.blend" % (p, n)) as (a, b):
            b.objects, b.actions = list(a.objects), list(a.actions)
        s.korzen = pusty(n)
        for o in b.objects:
            sc.collection.objects.link(o)
            if o.parent is None:
                o.parent = s.korzen
        s.arm = next(o for o in b.objects if o.type == "ARMATURE")
        s.ak = {k: next(a for a in b.actions if a.name.split(".0")[0] == v.split(".0")[0]) for k, v in s.j["akcje"].items()}

    def daj(s, klip, f, poz, obr=0.0, sk=1.0, pochyl=0.0):
        ukryj(s.korzen, False)
        ad = s.arm.animation_data_create()
        if ad.action is not s.ak[klip]:
            ad.action = None
            for b in s.arm.pose.bones:
                b.matrix_basis.identity()
            ad.action = s.ak[klip]
            if ad.action_slot is None:
                ad.action_slot = s.ak[klip].slots[0]
        f = min(max(f, 0), s.j["dlugosc"][klip])
        sc.frame_set(int(f), subframe=f - int(f))
        s.korzen.location = O + Vector(poz)
        s.korzen.rotation_euler = (math.radians(pochyl), 0, math.radians(obr))
        s.korzen.scale = (sk,) * 3 if not isinstance(sk, tuple) else sk


TROLL, GAL = Potwor("lesny_troll"), Potwor("lesny_slime")


# ------------------------------------------------------------------ rekwizyty
def jajko():
    bpy.ops.import_scene.gltf(filepath=_A[0] + "/swiat/jajka_candy/modele/jajko_candy_las.glb")
    e = pusty("wielkie_jajko")
    for o in list(bpy.context.selected_objects):
        if o.name.startswith(("Nest", "Leaves")) or o.type != "MESH":         # bez gniazda: samo jajko się toczy
            o.hide_render = True
            if o.type == "MESH":
                bpy.data.objects.remove(o)
            continue
        mw = o.matrix_world.copy()
        o.parent = e
        o.matrix_parent_inverse.identity()
        o.matrix_local = mw
        o.location.z -= 1.45
    return e


JAJKO = jajko()


def zegar():
    z = pusty("zegar")
    klocek("slup", (.9, .9, 7.4), "6B4BB8", z, (0, 0, 3.7), .15); klocek("stopa", (1.9, 1.9, .7), "4E3590", z, (0, 0, .35), .15)
    klocek("skrzynia", (4.0, 1.3, 4.0), "6B4BB8", z, (0, 0, 9.0), .5); klocek("daszek", (4.6, 1.7, .6), "FFD23F", z, (0, 0, 11.2), .2)
    kula("czub", .45, "FFD23F", z, (0, 0, 11.8), podz=3)
    kula("tarcza", 1.7, "FFF6DC", z, (0, -.62, 9.0), (1, .09, 1), swieci=.55)
    for i in range(12):
        a = i * math.pi / 6
        klocek("kreska", (.16, .1, .42 if i % 3 == 0 else .22), "3A2A5C", z, (1.38 * math.sin(a), -.8, 9.0 + 1.38 * math.cos(a)), .02, (0, a, 0))
    w = []
    for dl, gr, k in ((.95, .24, "3A2A5C"), (1.3, .15, "E23B33")):
        p = pusty("wskazowka", z, (0, -.86 - .04 * len(w), 9.0))
        klocek("w", (gr, .08, dl), k, p, (0, 0, dl / 2 - .1), .03)
        w.append(p)
    kula("os", .17, "3A2A5C", z, (0, -.95, 9.0), podz=2)
    return z, w


ZEGAR, WSK = zegar()


def godzina(h, poz, sk=1.0):
    ukryj(ZEGAR, False)
    ZEGAR.location, ZEGAR.scale = O + Vector(poz), (sk,) * 3
    WSK[0].rotation_euler = (0, h / 12 * 2 * math.pi, 0)
    WSK[1].rotation_euler = (0, (h % 1) * 2 * math.pi, 0)


def pokoj():
    """Sypialnia: deski, duże okno, licznik śmierci na ścianie."""
    p = pusty("pokoj", None, KP)
    ox, x0, x1, z0, z1, y = .3, -2.5, 3.1, 3.3, 7.1, 4.2
    for i in range(14):
        x = -9.75 + 1.5 * i
        k = ("8C6BD6", "7F5FCB")[i % 2]
        if x0 - .7 < x < x1 + .7:
            klocek("deska", (1.5, .3, z0 + .1), k, p, (x, y, z0 / 2), .04); klocek("deska", (1.5, .3, 8), k, p, (x, y, z1 + 4), .04)
        else:
            klocek("deska", (1.5, .3, 15), k, p, (x, y, 7.5), .04)
    klocek("bok", (.9, .32, z1 - z0 + .4), "8C6BD6", p, (x0 - .1, y, (z0 + z1) / 2), .03); klocek("bok", (.9, .32, z1 - z0 + .4), "7F5FCB", p, (x1 + .1, y, (z0 + z1) / 2), .03)
    klocek("listwa", (22, .5, .8), "FFD9A0", p, (0, y - .1, .4), .1)
    for i in range(12):
        klocek("podloga", (22, 1.6, .3), ("D99A5B", "CC8B4C")[i % 2], p, (0, 4.2 - 1.6 * i, -.15), .03)
    kula("dywan", 4.4, "FF7FB2", p, (0, -.6, 0), (1, .62, .02)); kula("dywan2", 3.5, "FFC3DC", p, (0, -.6, .05), (1, .6, .02))
    cx, cz, w, h = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0 + .2, z1 - z0
    for s, q in (((w + .6, .5, .4), (cx, y - .1, z1 + .1)), ((w + .9, .9, .35), (cx, y - .25, z0 - .1)), ((.4, .5, h), (x0 + .2, y - .1, cz)), ((.4, .5, h), (x1 - .2, y - .1, cz)),
                 ((.2, .25, h), (cx, y, cz))):
        klocek("rama", s, "FFF1D6", p, q, .08)
    for zn in (-1, 1):                                                        # zasłony
        for i in range(3):
            klocek("zaslona", (.42, .3, h + .9), ("FF5E8A", "F0457A")[i % 2], p, (cx + zn * (w / 2 + .05 + .36 * i), y - .45, cz - .1), .14)
    klocek("karnisz", (w + 3.2, .2, .2), "FFD23F", p, (cx, y - .5, z1 + .55), .08)
    t = pusty("licznik", p, (cx, y - .35, 9.0))
    klocek("tablica", (5.6, .3, 1.9), "4A2C14", t, (0, 0, 0), .15); klocek("lico", (5.2, .2, 1.55), "F0D298", t, (0, -.12, 0), .08)
    napis3d("ZGINĄŁ:", .92, "5A1F10", t, (-1.05, -.26, 0))
    klocek("karta", (1.75, .12, 1.2), "FFF8E4", t, (1.55, -.24, 0), .08)
    liczby = {n: napis3d(str(n), 1.05, "D92B2B", t, (1.55, -.34, 0)) for n in (213, 214, 217, 218)}
    dzien, noc = (klocek(n, (30, .1, 24), k, p, (0, 16, 8), 0, swieci=s) for n, k, s in (("niebo_d", "8FD0FF", 1.0), ("niebo_n", "1A2860", .8)))
    gw = [kula("gw", .07, "FFFFFF", p, (random.Random(i).uniform(-6, 6), 15.8, random.Random(i + 50).uniform(4, 12)), swieci=3, podz=1) for i in range(26)]
    gw.append(kula("ks", .8, "FFF3C4", p, (3.2, 15.7, 8.2), swieci=1.5, podz=3))
    return p, liczby, dzien, noc, gw


POKOJ, LICZBY, DZIEN_, NOC_, GW_ = pokoj()
LAMPA_P, LAMPA_O = swiatlo("pokojowa", KP + Vector((-3, -7, 9.5)), 0, (1, .9, .74), 1.6), swiatlo("za_oknem", KP + Vector((.3, 5.6, 2.6)), 0, (1, .75, .45), .5)
DZIURA_ = pusty("dziura_w_bruku")
kula("d", 1.25, "2A2140", DZIURA_, (0, 0, .02), (1, .8, .03), podz=3)
for _i in range(11):
    _a = _i * 2 * math.pi / 11
    klocek("kostka", (.75, .5, .34), ("A3CDF5", "8EBEEE", "7FB0E4")[_i % 3], DZIURA_, (1.4 * math.cos(_a), 1.15 * math.sin(_a), .16), .08, (.5 * math.sin(_a * 3), .45, _a))
KONF = []
for _i in range(70):
    KONF.append(klocek("konf", (.24, .04, .16), ("FF5E8A", "FFD23F", "58C94F", "6FC3FF", "B16BE8")[_i % 5], None, (0, 0, -50), 0, swieci=.35))
NOWE5 = [MAREK2["korzen"], MAREK3["korzen"], ORK["korzen"], GOB["korzen"], BOG["korzen"], LAPA, TROLL.korzen, GAL.korzen, JAJKO, ZEGAR, POKOJ, DZIURA_] + KONF
WIDOWNIA = (RUDY, ELF, DEMON, ORK, GOB, BOG)


# ------------------------------------------------------------------ miejsca i pozy
def plac(noc=0.0):
    scena(PLAC)
    a, b = hexl("BFDDFF"), hexl("1D2B68")
    _bg.inputs[0].default_value = tuple(lin(x, y, noc) for x, y in zip(a, b))
    _bg.inputs[1].default_value = lin(.95, .6, noc)
    _L.energy, _L.color = lin(3.1, .5, noc), tuple(lin(x, y, noc) for x, y in zip((1, .93, .8), (.55, .7, 1)))


def sypialnia(noc=0.0, licznik=214):
    scena(KP)
    ukryj(POKOJ, False)
    for n, o in LICZBY.items():
        o.hide_render = n != licznik
    for o in [NOC_] + GW_:
        o.hide_render = noc < .5
    DZIEN_.hide_render = noc >= .5
    a, b = hexl("FFE2C4"), hexl("28346E")
    _bg.inputs[0].default_value = tuple(lin(x, y, noc) for x, y in zip(a, b))
    _bg.inputs[1].default_value = lin(.55, .75, noc)
    _L.energy = 0
    LAMPA_P.data.energy, LAMPA_P.data.color = lin(1700, 1350, noc), tuple(lin(x, y, noc) for x, y in zip((1, .9, .74), (.5, .6, 1)))


def lozko_daj(poz=(0, .6, 0), sk=.92):
    for o in (LOZKO, LOZKO2):
        ukryj(o, False)
        o.location, o.scale = O + Vector(poz), (sk,) * 3
    for o in LOZKO.children:
        if o.name.startswith("slad"):
            o.hide_render = True


def w_lozku(P, x, wys, obr=0.0, sk=.86):
    """wys 0 = schowany pod kołdrą, 1 = siedzi."""
    if wys <= .02:
        return
    pokaz(P)
    ustaw(P, (x, .75, lin(-2.4, .85, wys)), obr, 0, 0, sk)


def macha_lapa(poz, t, sila=1.0, sk=1.15, pada=0.0):
    ukryj(LAPA, False)
    LAPA.location = O + Vector(poz)
    LAPA.rotation_euler = (math.pi, math.radians(26 * math.sin(t * 15) * sila + 105 * pada), 0)
    LAPA.scale = (sk,) * 3


def patrzy(P, x, y, cx=0.0, cy=0.0, z=0.0, sk=1.0, **kw):
    """Postać stoi w (x, y) i patrzy na (cx, cy)."""
    a = math.degrees(math.atan2(cx - x, -(cy - y)))
    if P is KOW:
        kowal((x, y, z), a, mlot_=False, sk=sk, **kw)
        return
    pokaz(P)
    if "miecz" in P:
        bez_miecza(P)
    ustaw(P, (x, y, z), a, kw.get("pochyl", 0), 0, sk)


def macha(P, t, reka="L"):
    """Łapa idzie bokiem do góry: uniesiona prosto chowałaby się za dużą głową."""
    zn = 1 if reka == "L" else -1
    rot(P, "reka" + reka, 0, -zn * (128 + 26 * math.sin(t * 15)), 0)
    P["reka" + reka].scale = (1.5,) * 3


def wiwat(P, t, s=1.0):
    for zn, r in ((1, "L"), (-1, "P")):
        rot(P, "reka" + r, 0, -zn * s * (126 + 18 * math.sin(t * 20 + zn)), 0)
        P["reka" + r].scale = (1 + .3 * s,) * 3


def rozklada(P, s=1.0):
    rot(P, "rekaL", -20 * s, -66 * s, 0); rot(P, "rekaP", -20 * s, 66 * s, 0)


def gwiazdy_pyk(g, poz, r=2.2):
    for i, o in enumerate(GWIAZDY):
        if 0 <= g < .5:
            a, k = i * 2 * math.pi / 12, g / .5
            o.hide_render = False
            o.location = O + Vector(poz) + Vector((math.cos(a) * r * (.5 + k), -.9, math.sin(a) * r * (.5 + k)))
            s = 2.0 * math.sin(math.pi * min(1, k + .15))
            o.scale, o.rotation_euler = (s, s, s), (0, a + 4 * k, 0)


def konfetti(g, poz, ile=70):
    for i, o in enumerate(KONF[:ile]):
        R = random.Random(i * 31)
        if g < 0:
            return
        a, v, vz = R.uniform(0, 6.28), R.uniform(1, 4.5), R.uniform(7, 14)
        z = poz[2] + vz * g - 7 * g * g if g < vz / 14 else poz[2] + vz * vz / 28 - 3.2 * (g - vz / 14)
        o.hide_render = z < .1
        o.location = O + Vector((poz[0] + math.cos(a) * v * min(g, 1.2), poz[1] + math.sin(a) * v * min(g, 1.2), z))
        o.rotation_euler = (g * R.uniform(-9, 9), g * R.uniform(-9, 9), a)
        o.scale = (1.4,) * 3


def wstrz(g, sila, tlum=6.0):
    return sila * math.exp(-tlum * g) if g >= 0 else 0.0


# ------------------------------------------------------------------ ujęcia
def u_macha(u, d, t):
    """Marek macha do kamery. Nad nim podnosi się maczuga. Bum: z bruku wystaje tylko machająca łapa."""
    plac()
    h = TM.KIJ
    g = u - h
    f = lin(3, 24, od(u, 0, h - .17)) if u < h - .17 else lin(24, 30, od(u, h - .17, h)) if u < h else lin(30, 42, od(u, h, h + .3)) if u < h + .3 else lin(42, 60, od(u, h + .3, h + .75))
    TROLL.daj("umiejetnosc", f, (2.75, 6.0, 0), 0, .8)
    if g < 0:
        pokaz(MAREK)
        stoi(MAREK, t); macha(MAREK, t, "P")
        rot(MAREK, "glowa", 0, 7 * math.sin(u * 6), 0)
        ustaw(MAREK, (0, -1.2, .12 * abs(math.sin(u * 8))), 0)
    else:
        ukryj(DZIURA_, False)
        DZIURA_.location, DZIURA_.scale = O + Vector((0, -1.9, 0)), (1, 1, 1)
        wybuch(PYL, g, (0, -1.9, .2), 9, .36, .45, 3, 4)
        macha_lapa((0, -2.0, lin(-2.2, .25, back(u, h + .5, h + .68))), t, sk=1.9)
    kamera((lin(-.5, .3, u / d), lin(-11.4, -10.2, gl(u, h, d)), lin(3.0, 3.6, gl(u, h, d))), (0, 2, lin(4.7, 3.6, gl(u, h + .1, d))), 26, .05 + wstrz(g, 1.1), t)


def u_lozko(u, d, t):
    """Pyk: Marek wyskakuje spod własnej kołdry, a licznik na ścianie przeskakuje."""
    k = TM.LICZ
    sypialnia(0, 213 if u < k else 214)
    for n, o in LICZBY.items():
        o.scale = (1, max(.05, abs(1 - 2 * od(u, k - .12, k + .12))), 1)
    lozko_daj()
    w = back(u, TM.PYK, TM.PYK + .22, 2.6)
    w_lozku(MAREK, 0, w)
    wiwat(MAREK, t, 1 - .85 * gl(u, .55, .8))
    rot(MAREK, "glowa", -14 * gl(u, k, k + .2), 10 * math.sin(u * 9) * (1 - od(u, .3, .9)), 22 * gl(u, k, k + .2))
    gwiazdy_pyk(u - TM.PYK, (0, .6, 3.4))
    if u > TM.PYK:
        wybuch(PYL, u - TM.PYK, (0, .4, 2.2), 6, .36, .42, 12, 3)
    kamera((.2, lin(-10.2, -9.4, gl(u, 0, d)), 4.5), (.15, 2, 4.0), 31, wstrz(u - TM.PYK, .35), t)


def u_galareta(u, d, t):
    """Galareta wskakuje na Marka. Widać już tylko łapę na czubku."""
    plac()
    h = TM.CHLUP
    g = u - h
    s = od(u, .12, h)
    sq = .32 * math.exp(-7 * g) * math.cos(20 * g) if g >= 0 else -.14 * math.sin(math.pi * s)
    GAL.daj("idle" if g < 0 else "wiwat", 4 if g < 0 else min(39, g * 42), (lin(3.6, 0, s), lin(3.6, -.6, s), 6.6 * math.sin(math.pi * s) * (g < 0)), lin(-35, 0, s), (1.55 * (1 + sq), 1.55 * (1 + sq), 1.55 * (1 - sq)))
    if g < 0:
        pokaz(MAREK)
        stoi(MAREK, t); macha(MAREK, t, "P")
        ustaw(MAREK, (0, -.6, 0), 0)
        rot(MAREK, "glowa", -30 * gl(u, .3, .55), 0, 0)
    else:
        if g > .24:                                                           # z czubka, głęboko w środku, żeby rękaw nie przebijał boku
            macha_lapa((.9, .2, lin(2.4, 5.0, back(u, h + .24, h + .42))), t, .6, 2.1)
        wybuch(DROB[0::3], g, (0, -1, .4), 8, .36, .6, 2, 6)
    kamera((lin(.4, -.2, u / d), lin(-11.6, -10.6, u / d), 3.1), (.1, 0, 3.9), 26, .05 + wstrz(g, .7), t)


def u_kowadlo(u, d, t):
    """Kowal „ulepsza” Marka: jeden cios i na kowadle leży naleśnik z machającą łapą."""
    plac()
    h = TM.LUP
    g = u - h
    ukryj(KOWADLO, False)
    KOWADLO.location, KOWADLO.scale = O + Vector((.1, -1.2, 0)), (.95,) * 3
    k_, po = zamach(u, (h,), .5)
    kowal((-.4, 1.3, 0), 14, mlot_=True, sk=1.06)
    rot(KOW, "rekaP", lin(k_, -150, gl(u, h + .2, h + .5)), 0, 14); rot(KOW, "lokiecP", -12); rot(KOW, "rekaL", -30); rot(KOW, "glowa", 10 + 10 * gl(u, h + .1, h + .3))
    s = .74
    pokaz(MAREK)
    stoi(MAREK, t)
    if g < 0:
        macha(MAREK, t)
        ustaw(MAREK, (.05, -1.35, 2.42), 0, 0, 0, s)
    else:
        q = 1 + .25 * math.exp(-8 * g) * math.cos(26 * g)
        ustaw(MAREK, (.05, -1.35, 2.42), 0, 0, 0, (s * 1.45 * q, s * 1.3 * q, s * .32 / q))
        iskry(g, (.05, -1.5, 2.7), 7, 4, .55)
        blask(g, (.05, -2.2, 3.0), 2.6)
        if g > .38:
            macha_lapa((1.1, -1.9, lin(1.6, 3.3, back(u, h + .38, h + .53))), t, sk=1.3)
    kamera((-.3, lin(-9.9, -9.0, u / d), 4.6), (-.05, 2, 4.3), 27, wstrz(g, .7), t)


def u_jajko(u, d, t):
    """Marek ucieka prosto na kamerę, za nim toczy się wielkie jajko. Zostaje płaski Marek."""
    plac()
    h = TM.PLASK
    g = u - h
    sk = 2.5
    y = lin(13, -3.2, od(u, 0, h)) if g < 0 else -3.2 - 17 * g
    x = .2 if g < 0 else .2 - 9 * g
    ukryj(JAJKO, False)
    JAJKO.location, JAJKO.scale = O + Vector((x, y, 1.42 * sk + .25 * abs(math.sin(u * 13)))), (sk,) * 3
    JAJKO.rotation_euler = ((13 - y) / (1.42 * sk), 0, .5)
    pokaz(MAREK)
    if g < 0:
        b = bieg(MAREK, t, 4.4, 0, "panika")
        ustaw(MAREK, (.1, lin(5.4, -2.0, od(u, 0, h)), b), 0, 8)
        wiwat(MAREK, t * 1.4)
    else:
        for k in ("nogaL", "nogaP"):
            rot(MAREK, k, 0, 0, 16 if k[-1] == "L" else -16)
        rot(MAREK, "rekaL", 0, -70, 0); rot(MAREK, "rekaP", 0, 70, 0)
        ustaw(MAREK, (.1, -3.3, .06), 0, -90, 0, (1.25, .05, 1.15))
        macha_lapa((-1.75, -2.4, lin(-1.9, .1, back(u, h + .32, h + .5))), t, sk=1.5)
        wybuch(PYL, g, (0, -2.5, .2), 8, .32, .4, 7, 3)
    kamera((lin(.3, .1, u / d), lin(-11.5, -10.8, u / d), lin(3.4, 6.6, gl(u, h - .1, h + .45))), (.1, lin(2, -1.6, gl(u, h - .1, h + .45)), lin(3.9, .6, gl(u, h - .1, h + .45))), 26, .12 + wstrz(g, .9), t)


KOLO = ((RUDY, -2.5, .9), (ELF, 2.5, .9), (DEMON, -3.9, 3.0), (ORK, 3.9, 3.0), (GOB, -1.75, 4.0), (BOG, 1.75, 4.2), (KOW, -2.3, 7.4))


def u_niezginal(u, d, t):
    """Marek stoi cały i zdrowy. Całe miasteczko gapi się na niego w ciszy."""
    plac()
    for i, (P, x, y) in enumerate(KOLO):
        patrzy(P, x, y, 0, -1.6)
        rot(P, "glowa", 3 * math.sin(t * 2 + i), 0, 0)
    TROLL.daj("idle", u * 24 % 72, (2.9, 10.5, 0), -12, .8)
    GAL.daj("idle", u * 30 % 60, (-5.6, 9.0, 0), 20, 1.25)
    pokaz(MAREK)
    stoi(MAREK, t)
    kr = -38 * gl(u, 1.0, 1.15) + 76 * gl(u, 1.45, 1.6) - 38 * gl(u, 1.95, 2.1)
    ustaw(MAREK, (0, -1.6, 0), 0)
    rot(MAREK, "glowa", 0, 0, kr)
    kamera((0, lin(-12.6, -9.4, gl(u, .2, d)), lin(3.8, 3.2, gl(u, .2, d))), (0, 2, lin(4.6, 3.7, gl(u, .2, d))), 27, .02, t)


def u_poludnie(u, d, t):
    """Maczuga trafia obok, kowadło spada obok, zegar bije południe. Marek dalej stoi i wzrusza ramionami."""
    plac()
    a, b = TM.PUDLA
    f = lin(18, 24, od(u, 0, a - .17)) if u < a - .17 else lin(24, 30, od(u, a - .17, a)) if u < a else lin(30, 44, od(u, a, 1.8)) if u < 1.8 else lin(44, 60, od(u, 1.8, 2.5))
    TROLL.daj("umiejetnosc", f, (.1, 7.0, 0), 0, .8)
    godzina(lin(11.2, 12.0, gl(u, .2, 1.3)), (-4.9, 10.5, 0), 1.0)
    if u > b - .22:
        ukryj(KOWADLO, False)
        sp = od(u, b - .22, b) ** 1.5
        KOWADLO.location, KOWADLO.scale = O + Vector((2.55, -.8, lin(13, 0, sp))), (.8,) * 3
        KOWADLO.rotation_euler = (0, 0, .3)
    pokaz(MAREK)
    stoi(MAREK, t)
    hop = .55 * math.sin(math.pi * od(u, a, a + .3)) + .6 * math.sin(math.pi * od(u, b, b + .3))
    wz = back(u, 2.2, 2.42)
    rozklada(MAREK, wz)
    ustaw(MAREK, (0, -1.5, hop), 0)
    rot(MAREK, "glowa", 0, 12 * wz, 34 * gl(u, a + .08, a + .2) * (1 - gl(u, b - .02, b + .05)) - 34 * gl(u, b + .05, b + .17) * (1 - gl(u, 1.6, 1.8)))
    for c, x, y in ((a, -2.7, -.6), (b, 2.5, -.9)):
        if u > c:
            wybuch(PYL, u - c, (x, y, .2), 7, .34, .42, int(c * 10), 3) if c == b or u < b else None
    kamera((0, lin(-11.8, -11.0, u / d), 3.3), (-.1, 2, 4.9), 25, .03 + wstrz(u - a, .8) + wstrz(u - b, .8), t)


def u_okno(u, d, t):
    """Wieczór. Marek w łóżku, a za oknem wyrastają kolejne głowy. Ogląda się i chowa pod kołdrę."""
    sypialnia(1, 217)
    lozko_daj()
    LAMPA_O.data.energy = 190
    for i, (P, x, y, z, c, sk) in enumerate(((RUDY, -1.2, 6.4, 2.1, .15, 1.0), (DEMON, 1.9, 6.6, 2.0, .4, 1.0), (BOG, .35, 8.0, 2.4, .65, 1.0), (ELF, 3.1, 8.2, 3.2, .8, .9), (GOB, -2.3, 8.0, 3.2, .9, .9))):
        patrzy(P, x, y, 0, -6, lin(-3.5, z, back(u, c, c + .3, 1.2)), sk)
    TROLL.daj("idle", 20, (.9, 13.2, lin(-7, 1.0, back(u, 1.05, 1.5, 1.0))), 0, .74)
    sz = gl(u, 1.45, 1.62)
    wraca = gl(u, 1.95, 2.05)
    w_lozku(MAREK, 0, lin(1, .0, gl(u, 2.12, 2.3)) if u < 2.45 else .38 * gl(u, 2.45, 2.6), lin(0, 176, sz) * (1 - wraca))
    if u < 2.45:
        rot(MAREK, "rekaL", -30); rot(MAREK, "rekaP", -30)
    kamera((.2, lin(-10.2, -8.9, gl(u, 0, 1.9)), 4.5), (.2, 2, 4.1), 32, wstrz(u - 2.2, .2), t)


def u_polnoc(u, d, t):
    """Noc na placu. Zegar dochodzi do dwunastej, gong i Marek skacze z radości."""
    plac(1)
    h = TM.GONG
    g = u - h
    godzina(lin(11.93, 12.0, od(u, 0, h)), (0, 6.2, 0), 1.0 + .05 * math.exp(-6 * g) * math.cos(30 * g) * (g > 0))
    LAMPA_SW.location, LAMPA_SW.data.energy = O + Vector((-3.2, -6.5, 6.5)), 2000
    pokaz(MAREK)
    stoi(MAREK, t)
    ob = gl(u, h + .05, h + .22)
    sk = 1.5 * abs(math.sin(max(0, u - h - .2) * 7.2)) * (u > h + .2)
    ustaw(MAREK, (0, -1.3, sk), lin(180, 360, ob))
    rot(MAREK, "glowa", -24 * (1 - ob), 0, 0)
    if ob > .5:
        wiwat(MAREK, t)
        for k, s in (("L", 1), ("P", -1)):
            rot(MAREK, "noga" + k, 0, -18 * s * min(1, sk), 0)
    konfetti(g - .05, (0, -.4, 1.5))
    kamera((lin(.4, -.3, u / d), lin(-10.4, -11.2, gl(u, h, d)), 2.7), (0, 2, 5.1), 25, .03 + wstrz(g, .35), t)


def u_tlum(u, d, t):
    """Całe miasteczko biegnie go uściskać. Kupa radości, chrup, wystaje jedna łapa."""
    plac(1)
    h = TM.CHRUP
    g = u - h
    LAMPA_SW.location, LAMPA_SW.data.energy = O + Vector((-3.2, -8.5, 6.5)), 2400
    if u < h:
        pokaz(MAREK)
        stoi(MAREK, t)
        ustaw(MAREK, (0, -.7, .5 * abs(math.sin(u * 9))), 0)
        wiwat(MAREK, t)
    gn = 1 - .13 * math.exp(-5 * g) * math.cos(24 * g) if g > 0 else 1                 # kupa ugniata się i sprężynuje
    for i, (P, x0, y0, x1, y1, z1, a1, c) in enumerate(((RUDY, -6.4, -2.5, -1.3, -1.9, 0, 26, .0), (ELF, 6.4, -2.0, 1.3, -1.9, 0, -26, .1), (DEMON, -8.5, 3, -2.5, .1, .5, 34, .15), (ORK, 8.5, 3.5, 2.5, .1, .5, -34, .05),
                                                        (GOB, -3, 12, -1.15, -.1, 3.0, 16, .1), (BOG, 3, 12, 1.25, .1, 3.1, -16, .2), (KOW, 0, 14, 0, 2.2, 1.4, 0, .15))):
        s = od(u, c, h - .05)
        kon = gl(s, .78, 1)
        x, y = lin(x0, x1, s), lin(y0, y1, s)
        z = (lin(0, z1, kon) + (2.0 if z1 > 2 else .8) * math.sin(math.pi * od(s, .74, 1))) * gn
        a = lin(math.degrees(math.atan2(-x, 1.0 + y)) if s < .99 else a1, a1, kon)
        if abs(math.degrees(math.atan2(-x, 1.0 + y)) - a1) > 180:
            a = a1
        if P is KOW:
            kowal((x, y, z + .3 * abs(math.sin(u * 18)) * (s < 1)), 0, mlot_=False)
            rot(KOW, "rekaL", -95, 0, 30 * (1 - s)); rot(KOW, "rekaP", -95, 0, -30 * (1 - s))
            continue
        pokaz(P)
        if "miecz" in P:
            bez_miecza(P)
        b = bieg(P, t, 4.6, i * .3) if s < 1 else 0
        ustaw(P, (x, y, z + b), a, 8 * kon, (-9 if x1 < 0 else 9) * kon * (z1 > 2), (1 + .7 * (1 - gn), 1, gn))
        rot(P, "rekaL", -95, 0, 30 * (1 - kon)); rot(P, "rekaP", -95, 0, -30 * (1 - kon))
        rot(P, "glowa", 0, (8 if x1 < 0 else -8) * kon, 0)
    if g > 0:
        macha_lapa((.05, -.4, lin(4.6, 7.3, back(u, h + .12, h + .28))), t, 1 - od(u, h + .42, h + .5), 2.1, gl(u, h + .5, h + .66))
        wybuch(PYL, g, (0, -2.4, .3), 9, .3, .42, 9, 3)
    kamera((0, lin(-12.0, -11.2, gl(u, 0, h)), 3.6), (0, 1, 4.6), 26, .08 + wstrz(g, .9), t)


def u_cisza(u, d, t):
    """Tłum się cofa. Na bruku płaski Marek. Spuszczone głowy, a potem wszyscy patrzą na widza: to nie my."""
    plac(1)
    LAMPA_SW.location, LAMPA_SW.data.energy = O + Vector((-3.2, -8.5, 7.5)), 2600
    wina = gl(u, 1.62, 1.8)
    for i, (P, x, y) in enumerate(((RUDY, -2.9, -.6), (DEMON, -3.1, 2.4), (GOB, -1.15, 3.2), (BOG, 1.15, 3.2), (ORK, 3.1, 2.4), (ELF, 2.9, -.6), (KOW, 0, 6.0))):
        k = gl(u, 0, .35)
        x, y = x * lin(.75, 1, k), lin(y - .9, y, k)
        cx, cy = lin(0, x * .8, wina), lin(-2.2, -11, wina)
        patrzy(P, x, y, cx, cy)
        for r in ("rekaL", "rekaP"):
            rot(P, r, lin(-6, 16, wina))
        rot(P, "glowa", lin(24 * gl(u, .25, .5), -7, wina), 0, 0)
    pokaz(MAREK)
    rot(MAREK, "nogaL", 0, 0, 16); rot(MAREK, "nogaP", 0, 0, -16); rot(MAREK, "rekaL", 0, -70, 0); rot(MAREK, "rekaP", 0, 70, 0)
    ustaw(MAREK, (0, -3.0, .06), 0, -90, 0, (1.25, .05, 1.1))
    kamera((0, lin(-11.6, -11.0, u / d), 7.0), (0, lin(-.9, -.6, u / d), 1.7), 27, .01, t)


def u_dwoch(u, d, t):
    """Łóżko. Pyk, Marek. Pyk, drugi Marek. Patrzą na siebie. A potem między nimi rusza się jeszcze coś."""
    p1, p2, p3 = TM.PYKI
    sypialnia(0, 217 if u < .6 else 218)
    lozko_daj()
    od_ = .55 * back(u, p3, p3 + .18, 2.0)                                     # odsuwają się od trzeciego
    w_lozku(MAREK, -1.45 - od_, back(u, p1, p1 + .22, 2.6), 0)
    w_lozku(MAREK2, 1.45 + od_, back(u, p2, p2 + .22, 2.6), 0)
    for P in (MAREK, MAREK2):
        stoi(P, t, 2 if P is MAREK2 else 0)
    o1, o2 = gl(u, p2 + .05, p2 + .2), gl(u, p2 + .45, p2 + .6)                # patrzą na siebie
    od3 = gl(u, 2.35, 2.55) * (1 - gl(u, p3 + .05, p3 + .15))                 # potem do kamery
    dol = gl(u, p3 + .05, p3 + .2)
    rot(MAREK, "glowa", 9 * dol, 0, (62 - 8 * dol) * o1 * (1 - od3)); rot(MAREK2, "glowa", 9 * dol, 0, -(62 - 8 * dol) * o2 * (1 - od3))
    if 1.1 < u < 1.75:
        macha(MAREK, t, "P")
    if 1.65 < u < 2.3:
        macha(MAREK2, t)
    for c, x in ((p1, -1.45), (p2, 1.45)):
        if 0 <= u - c < .6:
            gwiazdy_pyk(u - c, (x, .6, 3.4))
            wybuch(PYL, u - c, (x, .4, 2.2), 6, .3, .34, int(c * 20), 3)
    if u > p3:                                                                # spod kołdry wygląda trzeci Marek
        stoi(MAREK3, t, 1)
        w_lozku(MAREK3, 0, .72 * back(u, p3, p3 + .2, 1.8), 0, .7)
    kamera((.1, lin(-10.2, -9.3, gl(u, 0, 3.4)), 4.5), (.1, 2, 4.0), 31, wstrz(u - p1, .3) * (u > p1) + wstrz(u - p2, .3) * (u > p2), t)


def klatka5(t):
    n, d = TM.PLAN[-1]
    for k, dl in TM.PLAN:
        if t < TM.POCZ[k] + dl - 1e-6:
            n, d = k, dl
            break
    u = t - TM.POCZ[n]
    O[:] = PLAC
    F.klatka(900.0)
    for o in F.WSZ + list(FRY) + list(GWIAZDY) + NOWE + NOWE3 + NOWE4 + NOWE5 + [MLOT_P]:
        ukryj(o, True)
    for z in (DROB, LISC, PYL):
        for o in z:
            o.hide_render = True
    zero()
    for P in (MAREK, MAREK2, MAREK3, ORK, GOB, BOG):
        for k in STAWY:
            if k in P:
                P[k].rotation_euler = (0, 0, 0)
        for k in ("rekaL", "rekaP"):
            P[k].scale = (1, 1, 1)
    for L in (LAMPA_SW, LAMPA_P, LAMPA_O):
        L.data.energy = 0
    KOWADLO.rotation_euler = (0, 0, 0)
    KOW["mlot"].rotation_euler = (math.radians(-18), 0, 0)
    for p, _ in GEBA["policzki"]:
        ukryj(p, True)
    LAMPA_SW.data.shadow_soft_size = .22                                      # twardszy cień: bez ziarna przy 16 próbkach
    globals()["u_" + n](u, d, t)
    for o in sc.objects:                                                      # zgaszone lampy i tak zajmowałyby pamięć cieni
        if o.type == "LIGHT":
            o.hide_render = o.data.energy <= 0


if __name__ == "__main__":
    a, b, k = (int(x) for x in F.arg("--kl", "0:9999:1").split(":"))
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = (int(x) for x in F.arg("--rozm", "1080x1920").split("x"))
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.compression = 20
    sc.render.use_persistent_data = True
    sc.eevee.taa_render_samples = int(F.arg("--probki", "8"))
    sc.eevee.shadow_pool_size = "1024"
    sc.eevee.shadow_resolution_scale = float(F.arg("--cienie", ".5"))
    sc.view_settings.view_transform = "Standard"
    os.makedirs(F.OUT, exist_ok=True)
    wyb = [int(round(float(x) * TM.FPS)) for x in F.arg("--chwile", "").split(",") if x] or range(a, min(b, TM.N), k)
    t0, ile = time.time(), 0
    for f in wyb:
        p = "%s/k%04d.png" % (F.OUT, f)
        if os.path.exists(p):
            continue
        klatka5(f / TM.FPS)
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        ile += 1
    print("GOTOWE", ile, "klatek", round(time.time() - t0, 1), "s", flush=True)
