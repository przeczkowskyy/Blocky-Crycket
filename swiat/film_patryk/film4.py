# -*- coding: utf-8 -*-
"""Odcinek 3 „Ktoś zjada nam dom” (TikTok, pion, 30 kl./s): miasteczko w wielkiej kapuście, z której co noc znika kawałek.

    blender -b --factory-startup --python swiat/film_patryk/film4.py -- <repo> <folder klatek> [--kl 0:9999:1] [--rozm 1080x1920] [--probki 8] [--chwile s,s]

Postacie, wnętrze kapusty i pozy pochodzą z film.py, film2.py i film3.py, długości ujęć z czasy4.py. Nowe tu: nadgryzione dziury
i ruina ścian, pole kapust na zewnątrz, drugi Patryk (WP, ten większy), policzki i żucie, łóżko Marka, dach kowala, drzwi, frytkownica i stół.
"""
import importlib.util
import math
import os
import random
import sys
import time

import bmesh
import bpy
from mathutils import Matrix, Vector

_A = sys.argv[sys.argv.index("--") + 1:]


def _modul(n):
    s = importlib.util.spec_from_file_location(n, _A[0] + "/swiat/film_patryk/%s.py" % n)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


M3 = _modul("film3")
T4 = _modul("czasy4")
globals().update({k: v for k, v in vars(M3).items() if not k.startswith("__")})
_W = M3._W
SCIANY = [o for o in _W.children_recursive if o.type == "MESH"]
OKNA = [o for o in _W.children if o.name.startswith("okno")]
DRABINA = [o for o in WN.children if o.name.startswith(("drabina", "szczebel"))]
LAMPKI = [o for o in WN.children if o.name.startswith("lampka")]
ESTRADA = [o for o in WN.children if o.name.startswith("estrada")]
LAMPY = [(o, o.data.energy, tuple(o.data.color)) for o in WNETRZE if o.type == "LIGHT"]


# ------------------------------------------------------------------ policzki, żucie, paszcza królika
def geba(P):
    G = P["glowa"]
    g = {"ruch": [(o, o.location.copy()) for o in G.children if o.name.startswith(("pysk", "nos", "kreska", "zab", "was"))]}
    g["policzki"] = []
    for x in (-1, 1):
        p = pusty("pol", G, (.56 * x, -.5, .2))
        kula("pol", .44, "E9C58E", p, (0, 0, 0), (1, .85, .9), podz=3)
        g["policzki"].append((p, x))
    g["lisc"] = l = pusty("listek", G, (.2, -.95, .1))
    lisc(l, 0, -60, 60, 46, "7CC94C", r=.24, wyw=.15, fala=.04, poz=(.1, .2, -.16), ziarno=3)
    g["paszcza"] = z = pusty("paszcza", G, (0, -.93, .12))
    kula("otw", .5, "3A0A12", z, (0, 0, -.3), (1, .3, 1.1), szor=.5)
    kula("jez", .3, "E86A6A", z, (0, -.1, -.58), (1, .3, .7), szor=.4)
    for x in (-1, 1):
        klocek("siekacz", (.2, .1, .34), "FFFFFF", z, (.11 * x, -.13, .08), .03)
    return g


def zuje(P, g, t, peln=1.0, tempo=1.7, otw=0.0, listek=True):
    """peln: ile ma w policzkach; otw: otwarcie pyska (tylko ten większy)."""
    f = t * tempo * 2 * math.pi
    for o, b in g["ruch"]:
        o.location = b + Vector((.055 * math.sin(f), 0, .04 * math.sin(2 * f) + .16 * min(1, otw))) * (1 if peln or otw else 0)
    for p, x in g["policzki"]:
        ukryj(p, peln <= .05)
        s = max(.05, peln) * (1 + .13 * math.sin(f + (1.5 if x > 0 else 0)))
        p.scale = (s, s, s)
    ukryj(g["lisc"], not listek or peln <= .05)
    g["lisc"].rotation_euler = (.3 * math.sin(f), .25 * math.sin(f * .5), 0)
    ukryj(g["paszcza"], otw <= 0)
    g["paszcza"].scale = (.7 + .5 * otw, 1, max(.05, otw))


GEBA = geba(PAT)


def pokaz(*P):
    M3.pokaz(*P)
    if PAT in P:                                                              # policzki, listek i paszcza dopiero na życzenie zuje()
        zuje(PAT, GEBA, 0, 0, 1, 0, False)


WP = F.patryk()                                                               # ten większy Patryk
GEBA_W = geba(WP)
NAJ = kopia(WP["korzen"])                                                     # i jeszcze większy, na horyzoncie


# ------------------------------------------------------------------ nadgryzienia
def zarys(r, n, ziarno):
    """Brzeg nadgryziony n razy: łuki na zewnątrz, ostre ząbki do środka."""
    R = random.Random(ziarno)
    A = [R.uniform(.86, 1.1) for _ in range(n)]
    L = []
    for i in range(n * 10):
        u = i / 10
        L.append((2 * math.pi * i / (n * 10), r * (.84 + .17 * math.sin(math.pi * (u % 1)) ** .7) * (A[int(u)] * (1 - u % 1) + A[(int(u) + 1) % n] * (u % 1))))
    return [(q * math.sin(a), q * math.cos(a)) for a, q in L]


def plaski(nazwa, pkt, kolor, rodzic, y, swieci=0.0):
    me = bpy.data.meshes.new(nazwa)
    me.from_pydata([(x, y, z) for x, z in pkt], [], [tuple(range(len(pkt)))])
    me.materials.append(mat(kolor, .6, swieci))
    return F._ob(nazwa, me, rodzic, (0, 0, 0))


def dziura(r, ziarno, uszy=False):
    """Wygryziona dziura w ścianie: jasny brzeg przekroju, a za nią niebo, pole i dalekie kapusty."""
    d = pusty("dziura")
    Z = zarys(r, 11, ziarno)
    n = len(Z)
    me = bpy.data.meshes.new("brzeg")
    me.from_pydata([(x * k, y, z * k) for k, y in ((1.13, .25), (1.06, -.3), (1.0, -.25), (.985, .5)) for x, z in Z], [],
                   [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)])
    me.materials.append(mat("E6F5B4", .5, .25))
    F._ob("brzeg", me, d, (0, 0, 0))
    plaski("niebo", Z, "8FCBFF", d, .45, .95)
    ho = -.3 * r
    dol = [(x, min(z, ho + .05 * r * math.sin(x * 2 / r))) for x, z in Z]
    plaski("pole", dol, "A8743F", d, .4, .55)
    for x, z, s in ((-.5, .0, .2), (.08, .03, .13), (.52, -.02, .24)):
        kula("daleka", s * r, "7CC94C", d, (x * r, .1, ho + z * r + s * r * .5), (1, .25, .85), swieci=.25, podz=3)
    for x, z, s in ((-.35, .55, .16), (.3, .42, .12)):
        kula("chmura", s * r, "FFFFFF", d, (x * r, .3, z * r), (1.7, .15, .6), swieci=.9, podz=3)
    if uszy:                                                                  # dla uważnych: dwa wielkie ucha za polem
        for x in (-.12, .1):
            klocek("ucho", (.13 * r, .1, .5 * r), "C8964F", d, (x * r + .18 * r, .34, ho + .36 * r), .05, (0, x * .8, 0), swieci=.3)
            klocek("czub", (.125 * r, .1, .16 * r), "2A1D14", d, (x * r * 1.62 + .18 * r, .3, ho + .6 * r), .05, (0, x * .8, 0))
    return d


DZ1, DZ2 = dziura(4.6, 5, True), dziura(3.3, 9)


def daj_dziure(d, poz, sk=1.0):
    ukryj(d, False)
    d.location, d.scale = O + Vector(poz), (sk,) * 3
    for o in OKNA + DRABINA:                                                  # okna i drabina w miejscu dziury też zjedzone
        q = o.matrix_world.translation - O if o.type != "EMPTY" else Vector(o.location) + Vector((0, 0, 9))
        if math.hypot(q.x - poz[0], q.z - poz[2]) < 7:
            ukryj(o, True)


def nadgryz(L, sfery):
    """Wycina kule z liści: liść przez różnicę brył, żyłki przez usunięcie ścianek."""
    kule = []
    for p, r in sfery:
        k = kula("zabek", r, "FFFFFF", None, p, podz=3)
        kule.append((k, p, r))
    bpy.context.view_layer.update()
    for o in L:
        if o.name.startswith("lisc"):
            for k, _, _ in kule:
                m = o.modifiers.new("b", "BOOLEAN")
                m.operation, m.object, m.solver = "DIFFERENCE", k, "EXACT"
            bpy.context.view_layer.update()
            me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            o.modifiers.clear()
            o.data = me
        else:
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if any((o.matrix_world @ f.calc_center_median() - p).length < r + .15 for _, p, r in kule)], context="FACES")
            bm.to_mesh(o.data)
            bm.free()
    for k, _, _ in kule:
        bpy.data.objects.remove(k)


# ------------------------------------------------------------------ ruina i pole kapust
RU = pusty("ruina", None, KW)
_R9 = pusty("r9", RU, (0, 0, 9))
_wys = {0: -24, 40: -18, 80: 6, 120: 14, 160: 20, 200: 20, 240: 16, 280: 10, 320: -16}
for _i, (_az, _el) in enumerate(_wys.items()):                                # wysokość resztki ściany według kierunku (0 = za postaciami)
    _ile = len(_R9.children)
    _a0 = 180 - _az                                                           # lisc() liczy kierunek od przodu (−Y)
    lisc(_R9, _a0, -48, _el + 22, 30, ("9CCB57", "8DC04B", "A9D566")[_i % 3], "E2F4B4", r=17 + .25 * (_i % 2), wyw=.02, fala=.012, ziarno=_i + 160, dosrodka=True)
    _R = random.Random(_i + 4)
    _sf = []
    for _k in range(-3, 4):
        _A2, _E2 = math.radians(_a0 + _k * 10.5), math.radians(_el + _R.uniform(0, 7) + 9)
        _sf.append((KW + Vector((0, 0, 9)) + Vector((17 * math.cos(_E2) * math.sin(_A2), -17 * math.cos(_E2) * math.cos(_A2), 17 * math.sin(_E2))), _R.uniform(2.5, 3.1)))
        _sf.append((KW + Vector((0, 0, 9)) + Vector((17 * math.cos(_E2 + .24) * math.sin(_A2), -17 * math.cos(_E2 + .24) * math.cos(_A2), 17 * math.sin(_E2 + .24))), 3.4))
    nadgryz(list(_R9.children)[_ile:], _sf)
ZIEMIA = -3.0
_me = bpy.data.meshes.new("gleba")
_me.from_pydata([(-900, -300, 0), (900, -300, 0), (900, 1400, 0), (-900, 1400, 0)], [], [(0, 1, 2, 3)])
_me.materials.append(mat("9A6537", .9))
F._ob("gleba", _me, RU, (0, 0, ZIEMIA))
for _i in range(26):                                                          # grządki
    klocek("grzadka", (900, 5, 1.6), ("8A5830", "A97142")[_i % 2], RU, (0, 24 + 15 * _i, ZIEMIA), .5)
POLE = []
_R = random.Random(12)
for _x, _y in ((-62, 48), (64, 60), (-46, 118), (50, 132), (-118, 92), (122, 104), (-96, 176), (100, 190), (-20, 210), (30, 260), (-150, 240), (160, 260), (-41, 8), (45, 14)):
    _k = kopia(GL, RU)
    _k.location, _k.scale, _k.rotation_euler = (_x, _y, ZIEMIA - 1), (34 * _R.uniform(.85, 1.1),) * 3, (0, 0, _R.uniform(0, 6))
    POLE.append(_k)
    for _j in range(5):                                                       # światła okien sąsiednich miasteczek
        _a = math.radians(-50 + 25 * _j + _R.uniform(-6, 6))
        kula("okienko", 1.2, "FFC23C", RU, (_x + 18.5 * math.sin(_a), _y - 18.5 * math.cos(_a), ZIEMIA + _R.uniform(9, 21)), (1, .6, 1), swieci=1.6, podz=2)
KSIEZYC = kula("ksiezyc", 9, "FFF3C4", RU, (-42, 190, 88), swieci=1.5)
GWIAZDKI = [kula("gwiazdka", .9, "FFFFFF", RU, (_R.uniform(-150, 150), 300, _R.uniform(50, 190)), swieci=3, podz=1) for _ in range(46)]
OSTATNIA = pusty("ostatnia", None)                                            # ostatnia ściana: pada na zewnątrz
for _i, (_x, _k) in enumerate(((-4.2, "9CCB57"), (4.3, "A9D566"), (0, "8DC04B"))):
    lisc(OSTATNIA, 0, -4, 80, 38, _k, "E2F4B4", r=17, wyw=.03, fala=.012, poz=(_x, 16.6 - .35 * _i, -1.0), sk=(1, 1, .78), ziarno=_i + 200)
_P0 = KW + Vector((0, 0, -60))


# ------------------------------------------------------------------ rekwizyty
def dach():
    """Budka kowala: dwa słupy i dach z gontów; po ugryzieniu zostają słupy z ogryzkami."""
    e, g = pusty("budka"), pusty("dach")
    for x in (-1, 1):
        klocek("slup", (.34, .34, 5.0), "8B5A2E", e, (2.5 * x, 0, 2.5), .06)
        klocek("ogryzek", (.7, .8, .5), "D94A3A", e, (2.45 * x, 0, 5.15), .12, (0, .3 * x, 0))
        for i in range(4):
            klocek("gont", (1.0, 4.4, .24), ("D94A3A", "B8342A")[i % 2], g, (x * (.45 + .78 * i), 0, 7.0 - .62 * i), .07, (0, math.radians(38 * x), 0))
    klocek("kalenica", (.5, 4.6, .4), "8E241C", g, (0, 0, 7.3), .1)
    return e, g


BUDKA, DACH = dach()
KROPLE = [klocek("kropla", (.06, .06, .5), "6FC3FF", None, (0, 0, -50), 0, swieci=.6) for _ in range(40)]


def lozko():
    e, c, m = pusty("lozko"), pusty("czesc"), pusty("czapka")
    klocek("wezg", (.4, 3.2, 3.0), "8B5A2E", e, (-3.0, 0, 1.5), .12)
    klocek("rama", (2.0, 3.0, .6), "A8642C", e, (-2.0, 0, .8), .1)
    klocek("materac", (1.9, 2.8, .5), "F4F1E4", e, (-2.0, 0, 1.3), .15)
    klocek("poduszka", (1.0, 2.2, .5), "FFFFFF", e, (-2.3, 0, 1.75), .2)
    for i, (y, r) in enumerate(((-1.1, .5), (-.3, .62), (.6, .55), (1.25, .4))):
        kula("slad", r, "E2D9C0", e, (-.98 + .1 * (i % 2), y, 1.2), (.35, 1, .9), podz=3)
    klocek("rama", (4.0, 3.0, .6), "A8642C", c, (1.0, 0, .8), .1)
    klocek("materac", (4.0, 2.8, .5), "F4F1E4", c, (1.0, 0, 1.3), .15)
    klocek("koldra", (3.6, 3.1, .9), "5B8FE0", c, (1.1, 0, 1.75), .35)
    for i in range(3):
        klocek("pasek", (.3, 3.14, .92), "FFD23F", c, (.1 + 1.0 * i, 0, 1.755), .3)
    klocek("przednog", (.4, 3.2, 1.9), "8B5A2E", c, (3.1, 0, 1.0), .12)
    for i in range(5):
        kula("cz", .55 - .1 * i, "D94A3A", m, (.1 * i * i * .5, 0, .2 + .28 * i), podz=3)
    kula("pompon", .2, "FFFFFF", m, (.85, 0, 1.5), podz=3)
    klocek("otok", (1.25, 1.25, .3), "FFFFFF", m, (0, 0, 0), .12)
    return e, c, m


LOZKO, LOZKO2, CZAPKA = lozko()
napis3d("MAREK", .8, "FFF1C8", LOZKO, (-2.05, -1.62, .8))
MAREK = F.kot("mroczny_elf", False)
WIDLY, POCH = [], []
for _i in range(3):
    _e = pusty("widly")
    klocek("trzon", (.13, .13, 4.4), "8B5A2E", _e, (0, 0, 2.2), .03); klocek("belka", (.95, .12, .14), "8C96A8", _e, (0, 0, 4.4), .03)
    for _x in (-.42, 0, .42):
        klocek("zab", (.11, .1, .95), "C3CCDA", _e, (_x, 0, 4.9), .03)
    WIDLY.append(_e)
for _i in range(2):
    _e = pusty("pochodnia")
    klocek("trzon", (.2, .2, 2.4), "6B4220", _e, (0, 0, 1.2), .05); klocek("owoj", (.34, .34, .5), "4A2C14", _e, (0, 0, 2.4), .08)
    for _r, _k, _z, _s in ((.42, "FF7A1E", 3.0, 3.0), (.28, "FFD23F", 2.95, 4.0)):
        kula("plomien", _r, _k, _e, (0, -.1 * (_r < .3), _z), (1, 1, 1.7), swieci=_s, podz=3)
    POCH.append(_e)


def drzwi():
    e, s = pusty("drzwi"), pusty("skrzydlo")
    for x in (-1, 1):
        klocek("oscieznica", (.8, 1.0, 9.0), "8E5622", e, (3.5 * x, 0, 4.5), .15)
    klocek("nadproze", (8.4, 1.1, 1.0), "8E5622", e, (0, 0, 9.3), .2)
    klocek("noc", (6.4, .1, 9.0), "FFE9A8", e, (0, .5, 4.5), 0, swieci=1.1)
    for i in range(5):
        klocek("deska", (1.2, .4, 8.8), ("B9743A", "A8642C")[i % 2], s, (-2.4 + 1.2 * i, 0, 4.4), .08)
    for z in (1.8, 7.0):
        klocek("okucie", (6.0, .5, .5), "55617A", s, (0, 0, z), .08)
    kula("galka", .3, "FFD23F", s, (2.3, -.4, 4.2), podz=3)
    return e, s


DRZWI, SKRZ = drzwi()


def frytkownica():
    e = pusty("frytkownica")
    for s, p in (((7.0, .5, 3.4), (0, -2.3, 2.3)), ((7.0, .5, 3.4), (0, 2.3, 2.3)), ((.5, 4.6, 3.4), (-3.3, 0, 2.3)), ((.5, 4.6, 3.4), (3.3, 0, 2.3))):
        klocek("sciana", s, "AEB9C9", e, p, .15, szor=.3)
    klocek("rant", (7.4, .7, .35), "D6DEE8", e, (0, -2.35, 4.0), .12, szor=.25)
    klocek("plytka", (3.6, .1, 1.2), "D94A3A", e, (0, -2.58, 2.3), .1)
    napis3d("FRYTKI", 1.0, "FFF1C8", e, (0, -2.7, 2.3))
    klocek("olej", (6.2, 4.2, .2), "FFB820", e, (0, 0, 3.5), 0, swieci=.9, szor=.2)
    for x in (-2.6, 2.6):
        klocek("noga", (.5, 3.6, .7), "55617A", e, (x, 0, .35), .1)
    for i in range(7):
        kula("ogien", .42, ("FF7A1E", "FFD23F")[i % 2], e, (-2.1 + .7 * i, -1.6, .35), (.8, .5, 1.3), swieci=3, podz=2)
    return e


FRYT = frytkownica()
BABLE = [kula("babel", .2, "FFD86B", None, (0, 0, -50), swieci=.9, podz=2) for _ in range(16)]
DESKA_ = klocek("deska", (6.0, 1.6, .3), "A8642C", None, (0, 0, -50), .06)
STOL = pusty("stol")
klocek("blat", (9.4, 2.6, .35), "A8642C", STOL, (0, 0, 1.55), .1)
for _x in (-4, 4):
    klocek("noga", (.4, 2.0, 1.5), "7A4518", STOL, (_x, 0, .75), .08)
klocek("karton", (1.9, 1.1, .8), "E23B33", STOL, (0, -.5, 2.1), .12)          # karton z głowy Papa Fritasa
_R = random.Random(2)
for _i in range(26):
    klocek("fr", (.17, .17, _R.uniform(.8, 1.35)), ("FFD23F", "FFC02B", "FFE070")[_i % 3], STOL, (_R.uniform(-.75, .75), _R.uniform(-.85, -.2), 2.5), .03, (_R.uniform(-.25, .25), _R.uniform(-.35, .35), 0))
LAMPA = pusty("lampa_reczna")
klocek("daszek", (.7, .7, .2), "6B4220", LAMPA, (0, 0, .45), .06); klocek("szyba", (.5, .5, .7), "FFE28A", LAMPA, (0, 0, 0), .08, swieci=3.5); klocek("dno", (.7, .7, .15), "6B4220", LAMPA, (0, 0, -.42), .05)
LAMPA_SW = swiatlo("reczna", (0, 0, -50), 0, (1, .82, .5), .5)
ZREN = [(o, o.location.copy()) for o in ZIEM["tulow"].children if o.name.startswith("zren")]
POT = [kula("pot", .16, "8FD4FF", None, (0, 0, -50), (.8, .6, 1.3), szor=.1, podz=2) for _ in range(5)]
KAWAL = pusty("kawal")                                                        # kawał ściany w łapach Patryka
lisc(KAWAL, 0, -50, 50, 46, "8DC04B", "E2F4B4", r=1.0, wyw=.12, fala=.05, poz=(0, .8, 0), ziarno=77)
NOWE4 = [WP["korzen"], NAJ, DZ1, DZ2, RU, OSTATNIA, BUDKA, DACH, LOZKO, LOZKO2, CZAPKA, MAREK["korzen"], DRZWI, SKRZ, FRYT, DESKA_, STOL, LAMPA, KAWAL] + WIDLY + POCH + KROPLE + BABLE + POT


# ------------------------------------------------------------------ miejsca
def sala(noc=0.0):
    """Wnętrze kapusty; noc 0..1 gasi lampy i niebieszczy światło."""
    scena(KW)
    _L.energy = 0
    a, b = hexl("CFE89A"), hexl("2A3A78")
    _bg.inputs[0].default_value = tuple(lin(x, y, noc) for x, y in zip(a, b))
    _bg.inputs[1].default_value = lin(.42, .3, noc)
    for o, e, k in LAMPY:
        o.data.energy = e * lin(1, .05, noc)
        o.data.color = tuple(lin(x, y, noc) for x, y in zip(k, (.5, .65, 1)))


def ruina(noc=0.0):
    """Z kapusty zostały ogryzki ścian, dookoła widać pole."""
    sala(noc)
    for o in SCIANY + DRABINA + LAMPKI + ESTRADA:
        o.hide_render = True
    ukryj(RU, False)
    ukryj(KSIEZYC, noc < .5)
    for g in GWIAZDKI:
        g.hide_render = noc < .5
    a, b = hexl("BFDDFF"), hexl("1B2A66")
    _bg.inputs[0].default_value = tuple(lin(x, y, noc) for x, y in zip(a, b))
    _bg.inputs[1].default_value = lin(.95, .55, noc)
    _L.energy, _L.color = lin(3.1, .45, noc), tuple(lin(x, y, noc) for x, y in zip(M3._slon if hasattr(M3, "_slon") else (1, .93, .8), (.55, .7, 1)))
    for o, e, k in LAMPY:
        o.data.energy = e * lin(0, .03, noc)
    sc.view_settings.exposure = -.3 * (1 - noc)


def chrup_lisc(g, poz, ziarno=0, sila=7):
    if 0 <= g < 1:
        wybuch(LISC, g, poz, sila, 1.6, .95, ziarno, 5)


def w_reke(o, poz, przech=0.0, sk=1.0):
    ukryj(o, False)
    o.location, o.rotation_euler, o.scale = O + Vector(poz), (0, math.radians(przech), 0), (sk,) * 3


def wielki(poz, sk, peln=1.0, t=0.0, otw=0.0, obr=0.0, pochyl=0.0, zm=.35, zl=0.0):
    ukryj(WP["korzen"], False)
    for k in STAWY:
        if k in WP:
            WP[k].rotation_euler = (0, 0, 0)
    ustaw(WP, poz, obr, pochyl, 0, sk)
    for k, x in (("L", 1), ("P", -1)):
        rot(WP, "reka" + k, -14, 0, 4 * x); rot(WP, "ucho" + k, 4, 9 * x)
    miny(WP, zm, zl)
    zuje(WP, GEBA_W, t, peln, 1.1, otw, False)


# ------------------------------------------------------------------ ujęcia
def u_dziura(u, d, t):
    """Rano: wielka dziura w ścianie. Kowal i koty stoją i patrzą, rudy odwraca się do kamery i rozkłada łapy."""
    sala()
    daj_dziure(DZ1, (0, 14.4, 7.7), 1.12)
    for o in ESTRADA:
        o.hide_render = True
    kowal((-3.5, 4.2, 0), 160, mlot_=False, sk=.95)
    rot(KOW, "rekaP", -150, 0, 26 + 6 * math.sin(u * 16)); rot(KOW, "lokiecP", -30); rot(KOW, "glowa", 0, 6 * math.sin(u * 5), 0)     # drapie się po głowie
    for P, x, y, o in ((ELF, 4.1, 4.4, 196), (DEMON, -.7, 6.4, 178)):
        pokaz(P); bez_miecza(P); ustaw(P, (x, y, 0), o); rot(P, "glowa", -12)
    pokaz(RUDY); bez_miecza(RUDY)
    ob = gl(u, 1.35, 1.7)
    ustaw(RUDY, (1.55, -1.0, .35 * math.sin(math.pi * ob)), lin(200, 4, ob))
    wz = back(u, 1.7, 1.95)
    rot(RUDY, "rekaL", lin(0, -40, wz), 0, 62 * wz); rot(RUDY, "rekaP", lin(0, -40, wz), 0, -62 * wz); rot(RUDY, "glowa", -4, 12 * wz)
    for i, l in enumerate(LISC[:14]):                                         # okruchy po nocnej uczcie
        R = random.Random(i + 70)
        l.hide_render = False
        l.location, l.rotation_euler, l.scale = O + Vector((R.uniform(-4, 4), R.uniform(6.5, 11), .12)), (0, 0, R.uniform(0, 6)), (2.2, 2.2, 1.5)
    kamera((lin(-.5, .2, u / d), lin(-10.6, -8.6, gl(u, 0, d)), 3.3), (.1, 3, lin(4.9, 4.6, u / d)), 27, 0, t)


def u_sciana(u, d, t):
    """Poniedziałek: kowal kuje, za nim ktoś wygryza ścianę."""
    sala()
    h = T4.GRYZ["sciana"]
    g = u - h
    if g >= 0:
        daj_dziure(DZ2, (-2.3, 14.4, 7.6), lin(.5, 1.35, back(u, h, h + .16, 2.5)))
        chrup_lisc(g, (-1.6, 10, 6.5), 11, 9)
    ukryj(KOWADLO, False)
    KOWADLO.location, KOWADLO.scale = O + Vector((.1, -1.2, 0)), (.95,) * 3
    c = (.15, .55)
    k_, po = zamach(u, c)
    ob = gl(u, h + .12, h + .35)
    kowal((1.1, 1.2, 0), lin(14, 150, ob), strach=0, mlot_=True)
    rot(KOW, "rekaP", lin(k_, -20, ob), 0, 14 * (1 - ob)); rot(KOW, "lokiecP", -12); rot(KOW, "rekaL", -30 * (1 - ob)); rot(KOW, "glowa", 10 * (1 - ob))
    if po < .4:
        iskry(po, (.05, -1.3, 2.7), 5, int(u * 9), .4)
    kamera((-.3, lin(-9.8, -9.2, u / d), 3.4), (-.15, 3, 4.5), 27, .5 * math.exp(-7 * g) if g > 0 else 0, t)


def u_dach(u, d, t):
    """Wtorek: kowal siedzi pod daszkiem, daszek znika i zaczyna na niego kapać."""
    sala()
    h = T4.GRYZ["dach"]
    g = u - h
    for o in ESTRADA:
        o.hide_render = True
    ukryj(BUDKA, False); ukryj(DACH, g >= 0)
    BUDKA.location = DACH.location = O + Vector((0, 1.0, 0))
    DACH.scale = (1, 1, 1)
    for o in BUDKA.children:
        if o.name.startswith("ogryzek"):
            o.hide_render = g < 0
    kowal((0, 1.0, 0), 0, mlot_=False, usta=0)
    ukryj(KOW["szczypce"], True)
    rot(KOW, "rekaL", -52, 0, -24); rot(KOW, "rekaP", -52, 0, 24)
    rot(KOW, "glowa", -24 * gl(u, h + .12, h + .3) + 24 * gl(u, h + .42, h + .56))
    if g >= 0:
        chrup_lisc(g, (0, 0, 7), 12, 6)
        wybuch(FRY_D, g, (0, .5, 7), 6, .8, .9, 62, 5)
        for i, k in enumerate(KROPLE):
            f = (u * 2.6 + i * .137) % 1
            if g > .12 + .1 * f:
                k.hide_render = False
                k.location = O + Vector((-1.9 + (i * 37 % 39) / 10, -.9 + (i * 17 % 30) / 10, lin(11, 0, f)))
    kamera((lin(.25, 0, u / d), -11.2, 3.0), (0, 1, 4.6), 27, .5 * math.exp(-7 * g) if g > 0 else 0, t)


def u_marek(u, d, t):
    """Środa: Marek śpi w łóżku, chrup, zostaje pół łóżka i szlafmyca, która powoli opada."""
    sala(.5)
    h = T4.GRYZ["marek"]
    g = u - h
    for o in ESTRADA:
        o.hide_render = True
    sk, p = .88, Vector((0, .5, 0))
    for o in (LOZKO, LOZKO2):
        ukryj(o, o is LOZKO2 and g >= 0)
        o.location, o.scale = O + p, (sk,) * 3
    for o in LOZKO.children:
        if o.name.startswith("slad"):
            o.hide_render = g < 0
    ukryj(CZAPKA, False)
    od_ = .05 * math.sin(u * 4)
    if g < 0:
        pokaz(MAREK)
        ustaw(MAREK, p + Vector((.35, -.3, 1.95 + od_)), 90, -84, 0, .8)          # leży na plecach, głową na poduszce
        MAREK["korzen"].rotation_euler = (math.radians(-90), 0, math.radians(90))
        CZAPKA.location, CZAPKA.rotation_euler = O + p + Vector((-1.95, -.3, 1.95 + od_)), (0, math.radians(-82), 0)
    else:
        chrup_lisc(g, (.5, 0, 2), 13, 6)
        wybuch(FRY_D, g, (.8, 0, 1.6), 7, .9, .9, 63, 5)
        f = gl(u, h + .05, h + .85)
        CZAPKA.location = O + p + Vector((-1.8 + .6 * math.sin(f * 7) * (1 - f), -.5, lin(5.4, 1.95, f)))
        CZAPKA.rotation_euler = (0, .35 * math.sin(f * 7) * (1 - f), 0)
    CZAPKA.scale = (.8,) * 3
    kamera((lin(.1, -.2, u / d), lin(-10.4, -9.6, gl(u, 0, d)), 4.4), (-.05, 0, 2.7), 29, .6 * math.exp(-7 * g) if g > 0 else 0, t)


def tlum(u, dr=0.0, ktorzy=(0, 1, 2, 3)):
    """Mieszkańcy z widłami i pochodniami po bokach kadru, twarzami do środka."""
    for i, (P, x, y, o) in enumerate(((RUDY, -2.05, -1.2, 24), (DEMON, 2.1, -1.0, -24), (ELF, -3.9, 1.6, 20), (KOW, 4.1, 1.8, -18))):
        if i not in ktorzy:
            continue
        b = .22 * abs(math.sin(u * 7 + i * 1.3)) * (1 - dr)
        if P is KOW:
            kowal((x, y, b), o, mlot_=False, sk=.9)
            rot(KOW, "rekaP", -95, 0, 8); rot(KOW, "lokiecP", -30); rot(KOW, "rekaL", -12, 0, 8)
            w_reke(WIDLY[2], (x - 1.9, y - 1.6, 1.1 + 2 * b), -4, 1.05)
            continue
        pokaz(P); bez_miecza(P)
        ustaw(P, (x, y, b), o)
        zn = 1 if x < 0 else -1
        rot(P, "rekaL" if zn < 0 else "rekaP", -92, 0, -10 * zn); rot(P, "rekaP" if zn < 0 else "rekaL", -18, 0, 8 * zn)
        q = (x - .95 * zn, y - .95, .2 + 2 * b)
        if P is ELF:
            w_reke(WIDLY[0], q, -5 * zn)
        else:
            w_reke(POCH[0 if P is RUDY else 1], (q[0], q[1], .9 + 2 * b), -7 * zn)
    for i, p in enumerate(POCH):                                              # płomienie migoczą
        for o in p.children:
            if o.name.startswith("plomien"):
                o.scale = (1, 1, 1 + .18 * math.sin(u * 23 + i * 2) + .1 * math.sin(u * 41))


def u_zebranie(u, d, t):
    """Tłum się gorączkuje, a z tyłu na pniaku stoi Patryk z pełnymi policzkami. Powoli żuje."""
    sala(.3)
    daj_dziure(DZ2, (0, 14.6, 7.6), 1.55)
    tlum(u, gl(u, 1.1, 1.3))
    pokaz(PAT)
    ustaw(PAT, (0, 4.4, 1.1), 0, 0, 0, 1.12)
    patryk_luz(t, .35)
    zuje(PAT, GEBA, u, 1.0, 1.5)
    z = gl(u, .95, 2.0)
    kamera((0, lin(-11.8, -4.6, z), lin(3.6, 4.1, z)), (0, 4, lin(4.0, 4.05, z)), lin(27, 32, z), 0, t)


def papa_taniec(u, y=0.0, x=0.0, sk=.84, tan=1.0):
    b = math.pi * 2 * 2.1 * u
    pokaz(ZIEM)
    ustaw(ZIEM, (x + .6 * math.sin(b / 2) * tan, y, .32 * abs(math.sin(b / 2)) * tan), 13 * math.sin(b / 2) * tan, 0, 10 * math.sin(b / 2) * tan, sk)
    ziemniak_rece(95 + 55 * math.sin(b / 2), 95 - 55 * math.sin(b / 2))
    for k, s in (("L", 1), ("P", -1)):
        rot(ZIEM, "noga" + k, 24 * math.sin(b / 2 + (s > 0) * math.pi) * tan)
    ZIEM["usta"].scale = (1.1, 1, .5 + .75 * abs(math.sin(b)))


def u_papa(u, d, t):
    """Kopniak, drzwi lecą na kamerę, Papa Fritas wchodzi tanecznym krokiem."""
    sala(.1)
    for o in ESTRADA + DRABINA:
        o.hide_render = True
    for o in OKNA:
        q = Vector(o.location) + Vector((0, 0, 9))
        if abs(q.x) < 6 and q.z < 12:
            ukryj(o, True)
    h = T4.KOP
    g = max(0, u - h)
    ukryj(DRZWI, False); ukryj(SKRZ, g > .8)
    DRZWI.location = O + Vector((0, 11.5, 0))
    SKRZ.location = O + Vector((1.5 * g, 11.2 - 26 * g, 7 * g - 9 * g * g + .15 * math.sin(u * 60) * (g == 0)))
    SKRZ.rotation_euler = (math.radians(-250 * g), math.radians(60 * g), 0)
    we = gl(u, h, h + .7)
    papa_taniec(max(0, u - h), lin(11.0, 2.6, we), 0, .84, gl(u, h + .1, h + .5))
    for P, x, y, o in ((RUDY, -3.5, -1.4, 150), (DEMON, 3.5, -1.2, -150), (ELF, -4.6, 3.0, 110)):
        pokaz(P); bez_miecza(P)
        ustaw(P, (x, y, .5 * math.sin(math.pi * od(u, h, h + .3))), o)
        rot(P, "rekaL", -25 * (g > 0), 0, 18); rot(P, "rekaP", -25 * (g > 0), 0, -18)
    if g:
        wybuch(PYL, g, (0, 11, 1), 9, .9, .8, 4, 3)
    kamera((.15, lin(-12.6, -11.4, u / d), 2.8), (.05, 3, 4.0), 27, .9 * math.exp(-6 * g) if g else .1, t)


def u_chrupiacy(u, d, t):
    """Muzyka staje. Papa Fritas zastyga w pół kroku, widły zbliżają się z boków. Rudy odgryza mu frytkę z głowy."""
    sala(.35)
    for o in ESTRADA:
        o.hide_render = True
    pokaz(ZIEM)
    ustaw(ZIEM, (0, 2.6, 0), 5, 0, 6, .84)
    dr = math.sin(u * 50) * .8 * gl(u, 1.4, 2.0)
    ziemniak_rece(128 - 40 * gl(u, .9, 1.5) + dr, 62 - 10 * gl(u, .9, 1.5) - dr)
    rot(ZIEM, "nogaL", 24)
    ZIEM["usta"].scale = (lin(1.1, .55, gl(u, .1, .35)), 1, lin(1.0, .22, gl(u, .1, .35)))
    px = -.2 * gl(u, .55, .65) + .4 * gl(u, 1.15, 1.25) - .2 * gl(u, 1.9, 2.0)
    for o, b in ZREN:
        o.location = b + Vector((px, 0, 0))
    for i, o in enumerate(WIDLY[:2] + POCH):                                  # las wideł wjeżdża z boków
        zn = -1 if i % 2 == 0 else 1
        w_reke(o, (zn * lin(6.4, 3.35 + .5 * (i > 1), gl(u, .5 + .15 * i, 1.3 + .15 * i)), .2 - .8 * (i > 1), .9 + .06 * math.sin(u * 9 + i)), -18 * zn, 1.0)
    for i, p in enumerate(POT):
        f = (u * .9 + i / 5) % 1
        if u > .7:
            p.hide_render = False
            p.location = O + Vector(((-1) ** i * (1.15 + .12 * i), .9 - .2 * (i % 2), lin(6.6, 3.0, f)))
    h = T4.FRYTA
    pod = gl(u, 1.75, 2.2)
    pokaz(RUDY); bez_miecza(RUDY)
    ustaw(RUDY, (lin(5.6, 2.35, pod), -1.6, 0), -14)
    rot(RUDY, "rekaP", lin(-20, -128, gl(u, 2.15, 2.4)), 0, 10); rot(RUDY, "glowa", -6, 0, 10)
    f = FRY[2]
    f.hide_render = u < 2.15
    f.scale = (.85, .85, .72 if u < h else .4)
    f.location, f.rotation_euler = O + Vector((1.78 if u < h else 1.95, -2.72, 2.02)), (-.35, math.radians(-74), 0)
    if u >= h:
        wybuch(FRY_D, u - h, (2.0, -2.8, 2.1), 3, .25, .5, 64, 2)
    z = gl(u, .3, 2.1)
    kamera((lin(0, .15, z), lin(-10.6, -9.0, z), 3.5), (lin(0, .25, z), 2, lin(3.9, 3.75, z)), lin(27, 29, z), .04, t)


def u_winny(u, d, t):
    """Papa Fritas na desce nad frytkownicą macha na pożegnanie. Deska się przechyla. Plusk, a w górę lecą frytki."""
    sala(.35)
    for o in ESTRADA:
        o.hide_render = True
    h = T4.PLUSK
    sp = .98
    g = max(0, u - h)
    ukryj(FRYT, False)
    FRYT.location = O + Vector((0, 1.4, 0))
    for i, o in enumerate(x for x in FRYT.children if x.name.startswith("ogien")):
        o.scale = (1, 1, 1 + .3 * math.sin(u * 21 + i * 1.7))
    for i, b in enumerate(BABLE):
        f = (u * 1.7 + i * .29) % 1
        b.hide_render = False
        b.location, b.scale = O + Vector((-2.6 + (i * 31 % 53) / 10, 1.4 - 1.5 + (i * 17 % 30) / 10, 3.6 + .25 * f)), (.5 + f,) * 3
    DESKA_.hide_render = False
    prz = gl(u, .8, sp + .1)
    DESKA_.location, DESKA_.rotation_euler = O + Vector((3.3, 1.6, 5.4 - .5 * prz)), (0, math.radians(-16 * prz), 0)
    f = od(u, sp, h)
    if not g:
        pokaz(ZIEM)
        ustaw(ZIEM, (lin(.9, .1, gl(u, .8, h)), 1.6, lin(5.5, 1.2, f * f)), 0, 0, -22 * f - 7 * prz, .56)
        ziemniak_rece(lin(20, 150, f), 145 + 26 * math.sin(u * 17))
        ZIEM["usta"].scale = (.75, 1, .3 + .8 * f)
    else:
        wybuch(FRY_D, g, (0, .5, 4.2), 7, 1, .9, 65, 8)
        for i, o in enumerate(FRY[:46]):                                      # gotowe frytki strzelają w górę
            R = random.Random(i * 7)
            vx, vy, vz = R.uniform(-3.4, 3.4), R.uniform(-3, 0), R.uniform(8, 15)
            z = 4 + vz * g - 13 * g * g
            o.hide_render = z < 2.5
            o.location = O + Vector((R.uniform(-2, 2) + vx * g, .8 + vy * g, z))
            o.rotation_euler, o.scale = (R.uniform(0, 6) + 7 * g, R.uniform(0, 6) + 5 * g, 0), (1, 1, .8)
    for P, x, y, o in ((RUDY, -4.0, -1.8, 155), (DEMON, 4.1, -2.0, -155)):
        pokaz(P); bez_miecza(P); ustaw(P, (x, y, 0), o, 0, 0, .9); rot(P, "glowa", -14)
    kamera((lin(-.3, 0, u / d), lin(-12.8, -12.0, u / d), 3.6), (0, 1, 4.9), 26, .8 * math.exp(-6 * g) if g else 0, t)


def u_noc(u, d, t):
    """Noc. Wszyscy w ciszy jedzą frytki z kartonu Papa Fritasa. Coś chrupie, zastygają."""
    sala(.86)
    for o in ESTRADA:
        o.hide_render = True
    c1, c2 = T4.CHRUPY
    st = gl(u, c1 + .02, c1 + .12)
    ukryj(STOL, False)
    STOL.location = O + Vector((0, -.6, 0))
    k = -2.6 * gl(u, c1 + .1, c1 + .3) + 5.2 * gl(u, c2 + .05, c2 + .25)
    for i, (P, x) in enumerate(((ELF, -3.15), (RUDY, -1.35), (DEMON, 1.35))):
        pokaz(P); bez_miecza(P)
        ustaw(P, (x, 1.0, .8), 0, 0, 0, .95)
        f = (math.sin(u * 8 + i * 2) * .5 + .5) * (1 - st)
        rot(P, "rekaP", lin(-62, -118, f), 0, 14); rot(P, "rekaL", -50, 0, -8)
        rot(P, "glowa", 0, 0, 12 * k)
        o = FRY[20 + i]
        o.hide_render, o.scale = False, (.8, .8, .5)
        o.location, o.rotation_euler = O + Vector((x - .5, lin(-.35, -.1, f), lin(2.0, 2.75, f))), (math.radians(lin(-20, -60, f)), 0, 0)
    kowal((3.6, 1.7, .2), -8, mlot_=False, sk=.82)
    f = (math.sin(u * 7 + 5) * .5 + .5) * (1 - st)
    rot(KOW, "rekaP", lin(-50, -92, f), 0, 8); rot(KOW, "lokiecP", -50); rot(KOW, "rekaL", -45); rot(KOW, "glowa", 0, 0, 12 * k)
    LAMPA_SW.location, LAMPA_SW.data.energy = O + Vector((0, -2.2, 6.0)), 420 * (1 - .75 * gl(u, c2 + .3, d))
    kamera((0, lin(-10.4, -9.2, gl(u, 0, d)), 3.9), (0, 1, 3.4), 27, 0, t)


def u_krzyk(u, d, t):
    """Rudy unosi lampę i wrzeszczy. Za nim przyłapany Patryk z pełną gębą, a dalej nie ma już pół domu."""
    ruina(1)
    sw = gl(u, .05, .14)
    pokaz(RUDY); bez_miecza(RUDY)
    ukryj(KRZYK, False)
    o = gl(u, .05, .18)
    KRZYK.scale = (.5 + .6 * o, 1, .15 + (1.15 + .12 * math.sin(u * 45)) * o)
    ustaw(RUDY, (-1.25, -3.6, .1 * abs(math.sin(u * 20))), 20, 0, 0, 1.0)
    rot(RUDY, "rekaP", -158, 0, -18); rot(RUDY, "rekaL", -150 + 8 * math.sin(u * 36), 0, 24); rot(RUDY, "glowa", -7 * o, 0, 2 * math.sin(u * 50))
    w_reke(LAMPA, (-2.35, -4.3, 4.0), 8 * math.sin(u * 9), .9)
    LAMPA_SW.location, LAMPA_SW.data.energy = O + Vector((.6, -5.4, 4.8)), 520 * sw
    pokaz(PAT)
    ustaw(PAT, (1.75, 1.2, 0), -8, 0, 0, 1.05)
    patryk_luz(t, .1)
    zuje(PAT, GEBA, 0, 1.25, 1.5)                                             # zastygł
    rot(PAT, "rekaL", -78, 0, -20); rot(PAT, "rekaP", -78, 0, 20)
    ukryj(KAWAL, False)
    KAWAL.location, KAWAL.scale, KAWAL.rotation_euler = O + Vector((1.6, -.62, .95)), (.72,) * 3, (.35, 0, 0)
    sc.view_settings.exposure = lin(-2.2, .1, sw)
    kamera((lin(-.1, .1, u / d), lin(-11.6, -10.4, gl(u, 0, d)), 2.9), (.1, 2, 3.7), 29, .16 * o, t)


def u_przeprosil(u, d, t):
    """Zbliżenie: Patryk patrzy w kamerę, żuje, przełyka, oczy mu się żarzą."""
    ruina(1)
    h = T4.GULP
    g = max(0, u - h)
    pokaz(PAT)
    ustaw(PAT, (0, 0, 0), 0, 0, 0, (1 + .05 * math.exp(-6 * g) * (g > 0), 1 + .05 * math.exp(-6 * g) * (g > 0), 1 - .06 * math.exp(-6 * g) * math.cos(20 * g) * (g > 0)))
    patryk_luz(t, .3)
    pel = 1.2 * (1 - gl(u, h - .1, h + .04))
    zuje(PAT, GEBA, u, pel, 1.5, 0, u < h - .25)
    rot(PAT, "glowa", -9 * gl(u, h - .2, h) * (1 - gl(u, h + .05, h + .3)))
    zl = gl(u, 1.95, 2.25)
    miny(PAT, lin(.3, .92, zl), zl, u > 2.2)
    for k, x in (("L", 1), ("P", -1)):
        rot(PAT, "ucho" + k, lin(4, -12, zl) + 26 * math.exp(-7 * g) * (g > 0), 9 * x)
    LAMPA_SW.location, LAMPA_SW.data.energy = O + Vector((-2.8, -6.6, 5.0)), lin(700, 330, zl)
    sc.view_settings.exposure = .1 - .35 * zl
    kamera((-.1, lin(-8.2, -6.1, gl(u, 0, 2.4)), 2.5), (0, 0, lin(2.7, 2.95, u / d)), 31, .05 * zl, t)


def u_pada(u, d, t):
    """Patryk odgryza kawałek ostatniej ściany. Ściana wali się na zewnątrz, a za nią patrzą wielkie oczy."""
    h, b = T4.GRYZ["pada"], T4.HUK
    pad = od(u, .68, b) ** 2.2
    noc = 1 - gl(u, .7, 1.25)
    ruina(noc)
    ukryj(OSTATNIA, False)
    OSTATNIA.location = O + Vector((0, 13.2, 0)) 
    OSTATNIA.rotation_euler = (math.radians(-88 * pad + .7 * math.sin(u * 60) * (h < u < .7)), 0, 0)
    pokaz(PAT)
    gr = gl(u, .2, h) * (1 - gl(u, h + .04, h + .25))
    ustaw(PAT, (0, lin(-1.2, .2, gl(u, .05, .4)), 0), 180, 16 * gr)
    patryk_luz(t)
    rot(PAT, "glowa", 14 * gr - 16 * gl(u, 1.25, 1.6))
    zuje(PAT, GEBA, u, gl(u, h, h + .1), 1.6, 0, False)
    if u > h:
        chrup_lisc(u - h, (0, 2.5, 2.6), 15, 5)
    g = max(0, u - b)
    if g:
        wybuch(PYL, g, (0, 17, 0), 14, 1.5, .9, 6, 4)
    if u > .7:
        wielki((0, 33 - 1.5 * gl(u, 1.3, d), lin(-62, -28.5, gl(u, .7, 1.2))), 14, 1.0, u, zm=.25)
    LAMPA_SW.location, LAMPA_SW.data.energy = O + Vector((-3, -6, 5)), lin(1500, 500, noc)   # w dzień doświetla Patryka, bo stoi w cieniu
    kamera((lin(.1, 0, u / d), lin(-9.6, -8.8, u / d), 3.1), (0, 8, lin(4.4, 5.4, gl(u, .8, 1.5))), 26, .3 * math.exp(-8 * (u - h)) * (u > h) + 1.1 * math.exp(-5 * g) * (g > 0), t)


def u_wiekszy(u, d, t):
    """Szeroko: mały Patryk w ruinie, nad nim Patryk wielki jak góra. Obaj żują w tym samym rytmie."""
    ruina(0)
    wielki((0, 62, -3), 15, 1.0, u, zm=.35)
    zuje(WP, GEBA_W, u, 1.0, 1.5, 0, False)
    pokaz(PAT)
    ustaw(PAT, (.0, -4.2, 0), lin(180, 0, gl(u, 2.0, 2.35)), 0, 0, .8)
    patryk_luz(t)
    zuje(PAT, GEBA, u, 1.0, 1.5, 0, False)
    rot(PAT, "glowa", -18 * (1 - gl(u, 1.9, 2.2)))
    LAMPA_SW.location, LAMPA_SW.data.energy = O + Vector((-3, -10.5, 5)), 1500
    kamera((lin(-.5, .3, u / d), lin(-13.0, -14.4, gl(u, 0, d)), 1.5), (0, 6, lin(7.5, 8.2, gl(u, 0, 1.2))), 23, .08, t)


def u_polyka(u, d, t):
    """Wielki Patryk otwiera pysk i łyka wszystko razem z kamerą."""
    ruina(0)
    k = T4.KLAP
    f = gl(u, .05, k)
    wielki((0, lin(46, 21, f ** 1.5), lin(-20, -25, f)), 14, 0, u, 1.25 * gl(u, 0, .3), zm=.3)
    pokaz(PAT)
    ustaw(PAT, (0, -4.2, 0), 0, 0, 0, .8)
    patryk_luz(t)
    LAMPA_SW.location, LAMPA_SW.data.energy = O + Vector((-3, -10.5, 5)), 1500
    sc.view_settings.exposure = -5 * gl(u, k - .2, k)
    kamera((0, -13.5, 1.9), (0, 6, 7.4), 23, .3 * f, t)


def u_brzuch(u, d, t):
    """Pole kapust, słońce. Wielki Patryk siedzi i nic nie mówi, brzuch podskakuje mu do piosenki. Za nim wschodzi jeszcze większy."""
    ruina(0)
    for o in RU.children_recursive:
        if o.parent is _R9 or o.parent is RU and o.name.startswith("podloga"):
            o.hide_render = True
    for o in WNETRZE:
        o.hide_render = True
    b = math.pi * 2 * 2.1 * u
    wielki((0, 40, -3), 15, .8 * (1 - gl(u, .9, 1.1)), u, zm=.35)
    s = 1 + .12 * abs(math.sin(b))
    for o, x in BRZUCH:
        o.scale = (s, 1 + .5 * (s - 1), s)
    ukryj(NAJ, False)
    w = gl(u, 1.9, 3.0)
    NAJ.location, NAJ.scale = O + Vector((-215, 640, lin(-1000, -360, w))), (200,) * 3
    for o in NAJ_ZBEDNE:
        o.hide_render = True
    kamera((lin(1, 0, u / d), lin(-58, -66, u / d), 17), (-3, 40, 39), 24, 0, t)


BRZUCH = [(o, 0) for o in WP["tulow"].children if o.name.startswith(("brzuch", "piers", "cialo"))]
NAJ_ZBEDNE = [o for o in NAJ.children_recursive if o.name.startswith(("zar", "pol", "lisc", "zyly", "otw", "jez", "siekacz"))]


def klatka4(t):
    n, d = T4.PLAN[-1]
    for k, dl in T4.PLAN:
        if t < T4.POCZ[k] + dl - 1e-6:
            n, d = k, dl
            break
    u = t - T4.POCZ[n]
    O[:] = PLAC
    F.klatka(900.0)
    for o in F.WSZ + list(FRY) + list(GWIAZDY) + NOWE + NOWE3 + NOWE4 + [MLOT_P]:
        ukryj(o, True)
    for z in (DROB, LISC, PYL):
        for o in z:
            o.hide_render = True
    zero()
    for k in STAWY:
        if k in MAREK:
            MAREK[k].rotation_euler = (0, 0, 0)
    for o, b in ZREN:
        o.location = b
    for o, _ in BRZUCH:
        o.scale = (1, 1, 1)
    zuje(PAT, GEBA, 0, 0, 1, 0, False)
    LAMPA_SW.data.energy = 0
    KOW["mlot"].rotation_euler = (math.radians(-18), 0, 0)
    globals()["u_" + n](u, d, t)
    if PAT["korzen"].children[0].name and PAT["tulow"].children[0].hide_render:   # bez Patryka w kadrze chowamy też policzki
        for p, _ in GEBA["policzki"]:
            ukryj(p, True)


if __name__ == "__main__":
    a, b, k = (int(x) for x in F.arg("--kl", "0:9999:1").split(":"))
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = (int(x) for x in F.arg("--rozm", "1080x1920").split("x"))
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.compression = 20
    sc.render.use_persistent_data = True
    sc.eevee.taa_render_samples = int(F.arg("--probki", "8"))
    sc.view_settings.view_transform = "Standard"
    os.makedirs(F.OUT, exist_ok=True)
    wyb = [int(round(float(x) * T4.FPS)) for x in F.arg("--chwile", "").split(",") if x] or range(a, min(b, T4.N), k)
    t0, ile = time.time(), 0
    for f in wyb:
        p = "%s/k%04d.png" % (F.OUT, f)
        if os.path.exists(p):
            continue
        klatka4(f / T4.FPS)
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        ile += 1
    print("GOTOWE", ile, "klatek", round(time.time() - t0, 1), "s", flush=True)
