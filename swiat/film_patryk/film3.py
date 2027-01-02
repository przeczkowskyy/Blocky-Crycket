# -*- coding: utf-8 -*-
"""Odcinek 2 „Nigdy powyżej +9” (TikTok, pion, 30 kl./s): kowal, Patryk i kapustka, która zjada miasteczko.

    blender -b --factory-startup --python swiat/film_patryk/film3.py -- <repo> <folder klatek> [--kl 0:9999:1] [--rozm 1080x1920] [--probki 16] [--chwile s,s]

Postacie i plac są w film.py, wspólne rekwizyty w film2.py, długości ujęć w czasy3.py. Kuźnia: swiat/kucie_candy, kowal:
swiat/kowal_proba/zrodla/RigKowal.luau, ławka i latarnia: swiat/miasteczko_bazar (to samo co w grze). Żarłoczna kapustka
i wnętrze wielkiej kapusty to nowe bryły. Trzy miejsca zdjęć: plac (PLAC), kuźnia (KU), wnętrze kapusty (KW); wektor O
z film.py przestawia się na miejsce ujęcia, więc kamera() i ustaw() zawsze liczą od jego środka.
"""
import importlib.util
import json
import math
import os
import random
import re
import sys
import time

import bpy
from mathutils import Matrix, Vector, noise

_A = sys.argv[sys.argv.index("--") + 1:]


def _modul(n):
    s = importlib.util.spec_from_file_location(n, _A[0] + "/swiat/film_patryk/%s.py" % n)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


M2 = _modul("film2")
F, T3 = M2.F, _modul("czasy3")
globals().update({k: v for k, v in vars(M2).items() if not k.startswith("__")})
PLAC, KU, KW = Vector(O), Vector((3000.0, 700.0, 0.3)), Vector((3000.0, 1500.0, 0.3))
PLAN_OB = [o for o in bpy.data.objects if o.name.startswith("plan")]


_dzieci = {}


def ukryj(o, ile):
    """Jak w film.py, ale z pamięcią hierarchii i bez zapisów, które nic nie zmieniają: każdy zapis każe Blenderowi liczyć obiekt od nowa."""
    if o.name not in _dzieci:
        _dzieci[o.name] = [o] + list(o.children_recursive)
    for x in _dzieci[o.name]:
        if x.hide_render != ile:
            x.hide_render = ile


F.ukryj = M2.ukryj = ukryj


def pokaz(*P):
    M2.pokaz(*P)
    if PAT in P:
        ukryj(MLOT_P, True)


def scena(m):
    O[:] = m
    for L, gdzie in ((PLAN_OB, PLAC), (KUZNIA, KU), (WNETRZE, KW)):
        for o in L:
            if o.hide_render != (m is not gdzie):
                o.hide_render = m is not gdzie


# ------------------------------------------------------------------ bryły wprost z danych gry
OBR = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))                               # Roblox → Blender
JEDN = klocki.siatki_jednostkowe()


def macierz(x, y, z, rx, ry, rz, sx, sy, sz, ks):
    R = OBR @ klocki.obrot_rbx(rx, ry, rz) @ OBR.transposed()
    s = (min(sx, sy, sz),) * 3 if ks == 1 else (sx, min(sy, sz), min(sy, sz)) if ks == 2 else (sx, sz, sy)
    return Matrix.Translation(OBR @ Vector((x, y, z))) @ R.to_4x4() @ Matrix.Diagonal((*s, 1.0))


def scal(nazwa, lista, rodzic=None, poz=(0, 0, 0)):
    """lista (macierz, kształt, materiał) → jedna siatka na materiał."""
    gr, wyn = {}, []
    for m, ks, mt in lista:
        gr.setdefault(mt, []).append((m, JEDN[ks]))
    for mt, L in gr.items():
        V, S, G = [], [], []
        for m, me in L:
            n = len(V)
            V += [m @ v.co for v in me.vertices]
            S += [[n + i for i in p.vertices] for p in me.polygons]
            G += [p.use_smooth for p in me.polygons]
        me = bpy.data.meshes.new(nazwa)
        me.from_pydata(V, [], S)
        me.polygons.foreach_set("use_smooth", G)
        me.materials.append(mt)
        o = bpy.data.objects.new(nazwa, me)
        sc.collection.objects.link(o)
        o.parent, o.location = rodzic, poz
        wyn.append(o)
    return wyn


def czesci(plik):
    d = json.load(open(_A[0] + "/" + plik, encoding="utf-8"))
    return [(d["grupy"][c[1]].split("/", 2)[-1], c[0], list(c[2:11]), c[11], d["materialy"][c[12]]) for c in d["czesci"]]


def mt_gry(kolor, material):
    return mat(kolor, swieci=3.0) if material == "Neon" else mat(kolor, .65)


_l = []
for g, ks, p, kol, ma in czesci("swiat/kucie_candy/czesci.json"):
    p[1] -= 400; p[2] -= 5680
    if g in ("Piec", "Plomienie"):                                            # palenisko bliżej środka: pion kadru jest wąski
        p[0] -= 4.6; p[2] -= 2.0
    if g == "Wiadro":
        p[0] -= .6
    _l.append((macierz(*p, ks), ks, mt_gry(kol, ma)))
KUZNIA = scal("kuznia", _l, None, KU)
_baz = czesci("swiat/miasteczko_bazar/czesci.json")


def z_bazaru(grupa, x, z, r, obr=0.0):
    """Rekwizyt z placu: części grupy w promieniu r od (x, z), początek na ziemi pod środkiem."""
    e = pusty(grupa)
    T = Matrix.Rotation(obr, 4, "Z") @ Matrix.Translation(Vector((-x, z, -.3)))
    scal(grupa, [(T @ macierz(*p, ks), ks, mt_gry(kol, ma)) for g, ks, p, kol, ma in _baz if g.endswith(grupa) and math.hypot(p[0] - x, p[2] - z) < r], e)
    return e


LAWKA = z_bazaru("Rekwizyty/Lawki", 914.0, -708.0, 5)
LATARNIA = z_bazaru("Rekwizyty/Latarnie", 976.4, -723.0, 4, 0.0)

# kowal: kości i bryły z rigu gry; obrót o 180°, żeby w spoczynku patrzył do kamery jak koty
_s = open(_A[0] + "/swiat/kowal_proba/zrodla/RigKowal.luau", encoding="utf-8").read()
_c = _s[_s.index("\tczesci = {"):_s.index("\tmaterialy = ")]
_Z = Matrix.Rotation(math.pi, 4, "Z")
KOW = {"korzen": pusty("Kowal")}
_st = {"tulow": (0, 0, 1.65), "glowa": (0, 0, 3.95), "rekaL": (2.05, 0, 3.7), "rekaP": (-2.05, 0, 3.7), "lokiecL": (2.05, 0, 2.95), "lokiecP": (-2.05, 0, 2.95),
       "nogaL": (.625, 0, 1.65), "nogaP": (-.625, 0, 1.65), "mlot": (-2.05, 0, 1.75), "szczypce": (2.05, 0, 1.75)}
for _k, _r in (("tulow", "korzen"), ("glowa", "tulow"), ("rekaL", "tulow"), ("rekaP", "tulow"), ("lokiecL", "rekaL"), ("lokiecP", "rekaP"), ("nogaL", "korzen"),
               ("nogaP", "korzen"), ("mlot", "lokiecP"), ("szczypce", "lokiecL")):
    KOW[_k] = pusty(_k, KOW[_r], Vector(_st[_k]) - Vector(_st.get(_r, (0, 0, 0))))
_kosc = {1: "tulow", 2: "tulow", 3: "glowa", 4: "rekaL", 5: "lokiecL", 6: "lokiecL", 7: "nogaL", 8: "nogaL", 9: "nogaL", 10: "rekaP", 11: "lokiecP", 12: "lokiecP",
         13: "nogaP", 14: "nogaP", 15: "nogaP"}
for _w in re.findall(r'\{ (\d+), (\d), "([^"]*)", ([^"]+), "(\w{6})", (\d), "" \}', _c):
    _n, _ks, _k = _w[2], int(_w[1]), _kosc[int(_w[0])]
    if _n in ("Trzonek", "Obuch", "Obuch twarz", "Obuch klin", "Obuch opaska", "Mlotek w kieszeni"):
        continue                                                              # młot jest osobnym rekwizytem (MLOTY)
    if _n.startswith(("Szczypce", "Zar")):
        _k = "szczypce"
    _p = [float(x) for x in _w[3].split(",")]
    _m = Matrix.Translation(-Vector(_st[_k])) @ _Z @ macierz(*_p, _ks)
    _ob, _skos = _m.decompose()[:2], _m.to_scale()
    if _ks == 0:
        _o = klocek("kow", _skos, _w[4], KOW[_k], _ob[0], .07)
    else:
        _o = bpy.data.objects.new("kow", JEDN[_ks].copy())
        sc.collection.objects.link(_o)
        _o.data.materials.clear()
        _o.data.materials.append(mat(_w[4]))
        _o.parent, _o.location, _o.scale = KOW[_k], _ob[0], _skos
    _o.rotation_mode = "QUATERNION"
    _o.rotation_quaternion = _ob[1]
KOW_USTA = kula("usta", .3, "3A0F14", KOW["glowa"], (0, -.79, .2), (1, .3, .8), szor=.5)
KOW_OCZY = []
for _x in (-1, 1):                                                            # wytrzeszcz na strach
    _e = pusty("wytrzeszcz", KOW["glowa"], (.36 * _x, -.76, .8))
    kula("b", .27, "FFFFFF", _e, (0, 0, 0), (1, .4, 1.1), szor=.3, podz=3)
    kula("z", .1, "15100C", _e, (0, -.11, 0), (1, .4, 1), podz=2)
    KOW_OCZY.append(_e)


def mlot(rodzic, poz, sk=1.0):
    """Młot kowala; początek w miejscu chwytu, trzonek w dół −Z, twarz obucha w −Y."""
    m = pusty("mlot", rodzic, poz)
    klocek("trzonek", (.22, .22, 1.9), "8B5A2E", m, (0, 0, -.55), .05)
    klocek("obuch", (.78, 1.35, .78), "55617A", m, (0, 0, -1.65), .1)
    klocek("opaska", (.84, .24, .84), "D9A441", m, (0, 0, -1.65), .05)
    for y in (-.72, .72):
        klocek("twarz", (.86, .16, .86), "C3CCDA", m, (0, y, -1.65), .06)
    m.scale = (sk,) * 3
    return m


MLOT_K = mlot(KOW["mlot"], (0, 0, 0), .95)
MLOT_P = mlot(PAT["rekaP"], (0, -.1, -1.0), 1.0)
MLOT_S = mlot(None, (0, 0, -60))                                              # młot w powietrzu, między łapami


# ------------------------------------------------------------------ liście kapusty: łaty na kuli z falistym brzegiem i żyłkami
def lisc(rodzic, az, el0, el1, szer, kolor, zyla="D9F3A8", r=1.0, wyw=.12, fala=.05, poz=(0, 0, 0), sk=(1, 1, 1), ziarno=0, dosrodka=False, swieci=0.0):
    """Łata kuli od wysokości el0 do el1 (stopnie), szeroka na ±szer, środkiem w kierunku az (0 = przód, −Y)."""
    R = random.Random(ziarno * 7 + 3)
    f1, f2 = R.uniform(0, 6), R.uniform(0, 6)
    zn = -1 if dosrodka else 1

    def p(a, b, nad=0.0):
        obrys = max(.02, math.sin(math.pi * (.14 + .82 * b)) ** .55)
        kr = max(abs(a), b) ** 3
        q = r + zn * (nad + wyw * b ** 3 + wyw * .5 * abs(a) ** 3 + fala * kr * (math.sin(a * 8 + f1) + .7 * math.sin(b * 11 + a * 4 + f2)))
        A_, E_ = math.radians(az + a * szer * obrys), math.radians(el0 + (el1 - el0) * b)
        return Vector((q * math.cos(E_) * math.sin(A_) * sk[0], -q * math.cos(E_) * math.cos(A_) * sk[1], q * math.sin(E_) * sk[2]))

    na, nb = 20, 18
    V = [p(-1 + 2 * i / na, j / nb) for j in range(nb + 1) for i in range(na + 1)]
    S = [(j * (na + 1) + i, j * (na + 1) + i + 1, (j + 1) * (na + 1) + i + 1, (j + 1) * (na + 1) + i) for j in range(nb) for i in range(na)]
    me = bpy.data.meshes.new("lisc")
    me.from_pydata(V, [], S)
    me.materials.append(mat(kolor, .5, swieci))
    o = F._ob("lisc", me, rodzic, poz)
    g = o.modifiers.new("g", "SOLIDIFY")
    g.thickness, g.offset = .035 * r, 0
    V, S = [], []

    def wst(pkt, gr):                                                         # żyłka: wąska wstążka po liściu
        n = len(V)
        for i, (a, b) in enumerate(pkt):
            w = gr * (1 - .75 * i / (len(pkt) - 1))
            d = Vector(pkt[min(i + 1, len(pkt) - 1)]) - Vector(pkt[max(i - 1, 0)])
            d = Vector((-d.y, d.x)).normalized() if d.length else Vector((1, 0))
            for s_ in (-1, 1):
                V.append(p(a + s_ * w * d.x, min(1, max(0, b + s_ * w * d.y * .6)), .03 * r))
        for i in range(len(pkt) - 1):
            S.append((n + 2 * i, n + 2 * i + 1, n + 2 * i + 3, n + 2 * i + 2))

    wst([(0, j / 12 * .93) for j in range(13)], .075)
    for b0 in (.12, .3, .48, .66):
        for s_ in (-1, 1):
            wst([(s_ * .82 * j / 8, min(.97, b0 + .26 * (j / 8) ** .8)) for j in range(9)], .035)
    me = bpy.data.meshes.new("zyly")
    me.from_pydata(V, [], S)
    me.materials.append(mat(zyla, .6, swieci * 1.3))
    F._ob("zyly", me, rodzic, poz)
    return o


def glowka():
    """Zwykła kapustka z kuźni: ta sama wielkość co w odcinku 1 (promień 0,5), ładniejsze liście."""
    k = pusty("glowka")
    w = pusty("g", k, (0, 0, .5))
    kula("rdzen", .47, "B7E37A", w, (0, 0, .02))
    for i, (az, el0, el1, sz, kol, r, wyw) in enumerate(((20, -60, 82, 66, "A6DB6A", .5, 0), (150, -60, 84, 70, "97D05C", .505, .01), (265, -60, 80, 66, "A6DB6A", .51, .015),
                                                         (-62, -75, 46, 62, "74C24A", .54, .16), (68, -75, 42, 62, "69B842", .55, .17), (180, -75, 50, 66, "74C24A", .56, .15), (4, -78, 12, 60, "5FAF3C", .57, .16))):
        lisc(w, az, el0, el1, sz, kol, r=r, wyw=wyw, fala=.022, ziarno=i)
    return k


def polkula(rodzic, r, gora, kolor, sk=(1, 1, 1), szor=.5):
    me = bpy.data.meshes.new("polkula")
    V, S, n, m = [], [], 36, 10
    for j in range(m + 1):
        e = math.radians(90 * j / m) * (1 if gora else -1)
        V += [(r * math.cos(e) * math.sin(2 * math.pi * i / n) * sk[0], -r * math.cos(e) * math.cos(2 * math.pi * i / n) * sk[1], r * math.sin(e) * sk[2]) for i in range(n)]
    for j in range(m):
        S += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    me.from_pydata(V, [], S)
    me.materials.append(mat(kolor, szor))
    return F._ob("polkula", me, rodzic, (0, 0, 0))


def warga(rodzic, kolor, z):
    V = [(r * math.sin(a * math.pi / 24), -r * math.cos(a * math.pi / 24), z) for r in (.79, 1.0) for a in range(48)]
    me = bpy.data.meshes.new("warga")
    me.from_pydata(V, [], [(i, (i + 1) % 48, 48 + (i + 1) % 48, 48 + i) for i in range(48)])
    me.materials.append(mat(kolor, .5))
    return F._ob("warga", me, rodzic, (0, 0, 0))


def gardlo(rodzic):
    """Tylna ściana paszczy: bez niej przez otwartą paszczę widać liście z tyłu."""
    V = [(.93 * math.cos(math.radians(e)) * math.sin(math.radians(a)), -.93 * math.cos(math.radians(e)) * math.cos(math.radians(a)), .88 * math.sin(math.radians(e))) for e in range(-4, 73, 7) for a in range(100, 261, 10)]
    n = 17
    me = bpy.data.meshes.new("gardlo")
    me.from_pydata(V, [], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(V) // n - 1) for i in range(n - 1)])
    me.materials.append(mat("3E0B16", .5))
    return F._ob("gardlo", me, rodzic, (0, 0, 0))


def zab(rodzic, az, r, dl, gora, szer=.13):
    """Kanciasty ząb na brzegu paszczy; górne wiszą w dół, dolne sterczą w górę."""
    a = math.radians(az)
    me = bpy.data.meshes.new("zab")
    z = -dl if gora else dl
    me.from_pydata([(-szer, -.05, 0), (szer, -.05, 0), (szer, .07, 0), (-szer, .07, 0), (-.02, -.02, z), (.02, -.02, z), (.02, .02, z), (-.02, .02, z)], [],
                   [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    me.materials.append(mat("FFFDF2", .35))
    o = F._ob("zab", me, rodzic, (r * math.sin(a), -r * math.cos(a), .03 if gora else -.03), (0, 0, a))
    for p_ in me.polygons:
        p_.use_smooth = False
    return o


def zarlok():
    """Kapustka po +10: dolna misa, górna czasza na zawiasie z tyłu (paszcza), zęby, oczy i liście. Promień 1, stoi na ziemi."""
    Z = {"korzen": pusty("zarlok")}
    Z["cialo"] = c = pusty("cialo", Z["korzen"], (0, 0, .92))
    polkula(c, 1.0, False, "A6DB6A", (1, 1, .92))
    polkula(c, .8, False, "5A1220", (1, 1, .85), .4)                          # wnętrze paszczy
    warga(c, "C4EC8E", -.004)
    gardlo(c)
    kula("jezyk", .5, "F0788A", c, (0, -.14, -.16), (1, 1.1, .4), szor=.35)
    Z["szczeka"] = s = pusty("szczeka", c, (0, .72, 0))
    g = pusty("czasza", s, (0, -.72, 0))
    polkula(g, 1.0, True, "B2E275", (1, 1, .95))
    polkula(g, .8, True, "6E1828", (1, 1, .9), .4)
    warga(g, "C4EC8E", .004)
    for i in range(9):
        zab(g, -76 + 19 * i, .985, .3 if i % 2 == 0 else .22, True)
    for i in range(8):
        zab(c, -66.5 + 19 * i, .95, .24, False, .12)
    for i, (az, e0, e1, sz, kol) in enumerate(((180, 2, 96, 74, "8FCC55"), (118, 2, 88, 50, "9AD45F"), (-118, 2, 88, 50, "86C64E"))):
        lisc(g, az, e0, e1, sz, kol, r=1.03, wyw=.05, fala=.025, ziarno=i + 20)
    for i, (az, e1, kol) in enumerate(((150, 128, "74C24A"), (-150, 124, "69B842"), (180, 120, "7FCB50"))):     # czupryna
        lisc(g, az, 55, e1, 24, kol, r=1.12, wyw=.45, fala=.05, ziarno=i + 30)
    for i, (az, kol, e1) in enumerate(((72, "74C24A", 22), (-72, "69B842", 26), (140, "62B03E", 14), (-140, "74C24A", 12), (180, "5FAF3C", 10), (28, "5FAF3C", -14), (-28, "69B842", -16))):
        lisc(c, az, -80, e1, 46, kol, r=1.07, wyw=.3, fala=.06, sk=(1, 1, .92), ziarno=i + 40)
    Z["oczy"] = []
    for x in (-1, 1):
        e = pusty("oko", g, (.36 * x, -.8, .5))
        kula("bialko", .3, "FFFFFF", e, (0, 0, 0), (1, .62, 1.12), szor=.25)
        zr = pusty("zr", e, (0, 0, 0))
        kula("tecz", .17, "FF9A1F", zr, (-.03 * x, -.14, 0), (1, .42, 1.1), szor=.25, podz=3)
        kula("zren", .095, "150B08", zr, (-.03 * x, -.19, 0), (.75, .42, 1.5), szor=.15, podz=3)
        klocek("blik", (.06, .03, .06), "FFFFFF", zr, (.05, -.235, .09), .01, swieci=.8)
        po = pusty("powieka", g, (.38 * x, -.88, .82))
        klocek("brew", (.62, .2, .15), "4E9A32", po, (0, 0, 0), .06)
        Z["oczy"].append((e, zr, po, x))
    return Z


GL, ZAR = glowka(), zarlok()


def zar_ust(poz, sk=1.0, otw=0.0, obr=0.0, pochyl=0.0, przech=0.0, oczy=1.0, zlosc=1.0, patrz=(0, 0), spl=0.0):
    """Ustawia żarłoka: otw = kąt paszczy w stopniach, spl = zgniecenie (dodatnie niższy), patrz = ruch źrenic."""
    ukryj(ZAR["korzen"], False)
    K = ZAR["korzen"]
    K.location = O + Vector(poz)
    K.rotation_euler = (math.radians(pochyl), math.radians(przech), math.radians(obr))
    K.scale = (sk * (1 + spl), sk * (1 + spl), sk * (1 - spl))
    ZAR["szczeka"].rotation_euler = (math.radians(-otw), 0, 0)
    for e, zr, po, x in ZAR["oczy"]:
        e.scale = (1, 1, max(.04, oczy))
        zr.location = (patrz[0], 0, patrz[1])
        po.rotation_euler = (0, math.radians(-24 * zlosc * x), 0)
        po.location.z = .82 - .2 * (1 - oczy) - .04 * zlosc


def gl_ust(poz, sk=1.15, spl=0.0, obr=(0, 0, .4)):
    ukryj(GL, False)
    GL.location, GL.scale, GL.rotation_euler = O + Vector(poz), (sk * (1 + spl), sk * (1 + spl), sk * (1 - spl)), obr


# ------------------------------------------------------------------ iskry, blask, tablica
ISKRY = [klocek("iskra", (.07, .07, .34), ("FFD23F", "FF9A2E", "FFF3B0")[i % 3], None, (0, 0, -50), 0, swieci=7) for i in range(40)]
BLASK = pusty("blask")
for _r, _k, _y, _sw in ((1.0, "FF9A2E", .1, 1.6), (.78, "FFE14A", .0, 2.0), (.5, "FFFFFF", -.1, 2.5)):
    _R = random.Random(8)
    _v = [((_r * (_R.uniform(.82, 1.1) if i % 2 == 0 else .58)) * math.sin(i * math.pi / 14), _y, (_r * (_R.uniform(.82, 1.1) if i % 2 == 0 else .58)) * math.cos(i * math.pi / 14)) for i in range(28)]
    _me = bpy.data.meshes.new("blask")
    _me.from_pydata(_v, [], [tuple(range(28))])
    _me.materials.append(mat(_k, swieci=_sw))
    F._ob("blask", _me, BLASK, (0, 0, 0))
MIECZ_A = kopia(RUDY["miecz"])                                                # miecz na kowadle
CZC = bpy.data.fonts.load(_A[0] + "/assets/fonts/LuckiestGuy-Regular.ttf")


def napis3d(txt, rozm, kolor, rodzic, poz, rot_=(90, 0, 0), grub=.03, swieci=0.0):
    c = bpy.data.curves.new("napis", "FONT")
    c.body, c.font, c.size, c.extrude, c.align_x, c.align_y = txt, CZC, rozm, grub, "CENTER", "CENTER"
    c.materials.append(mat(kolor, .5, swieci))
    o = bpy.data.objects.new("napis", c)
    sc.collection.objects.link(o)
    o.parent, o.location, o.rotation_euler = rodzic, poz, [math.radians(x) for x in rot_]
    return o


TABL = pusty("tablica", None, KU + Vector((-1.95, 5.2, 9.3)))
klocek("deska", (5.0, .25, 3.0), "7A4518", TABL, (0, 0, 0), .12)
klocek("lico", (4.6, .2, 2.6), "F0D298", TABL, (0, -.1, 0), .08)
napis3d("NIGDY", 1.15, "5A1F10", TABL, (0, -.24, .62))
napis3d("POWYŻEJ +9", .92, "C01812", TABL, (0, -.24, -.52))
for _x in (-1.5, 1.5):
    klocek("lancuch", (.1, .1, 2.2), "55535F", TABL, (_x, 0, 2.2), .02)
KUZNIA += [o for o in TABL.children_recursive]


def iskry(t, poz, sila=6.0, ziarno=0, czas=.5):
    for i, o in enumerate(ISKRY):
        R = random.Random(ziarno * 313 + i)
        u = t / (czas * R.uniform(.6, 1))
        if not 0 <= u < 1:
            continue
        a, v, g = R.uniform(0, 6.28), R.uniform(.4, 1) * sila, R.uniform(.3, 1) * sila
        vx = Vector((math.cos(a) * v, math.sin(a) * v, g - 16 * t))
        o.hide_render = False
        o.location = O + Vector(poz) + Vector((vx.x * t, vx.y * t, g * t - 8 * t * t))
        o.rotation_euler = vx.to_track_quat("Z", "Y").to_euler()
        o.scale = (1 - u, 1 - u, 1.3 - u)


def blask(t, poz, r=2.0, czas=.2):
    """Komiksowy rozbłysk uderzenia: gwiazda wyskakuje i chudnie."""
    if 0 <= t < czas:
        ukryj(BLASK, False)
        k = t / czas
        s = r * (.55 + .45 * min(1, k * 3)) * (1 - max(0, k - .55) / .45 * .9)
        BLASK.location, BLASK.scale = O + Vector(poz), (s, 1, s)
        BLASK.rotation_euler = (0, .5 * k + r, 0)


def swiatlo(nazwa, poz, moc, kolor, r=.6):
    L = bpy.data.lights.new(nazwa, "POINT")
    L.energy, L.color, L.shadow_soft_size = moc, kolor, r
    o = bpy.data.objects.new(nazwa, L)
    sc.collection.objects.link(o)
    o.location = poz
    return o


KUZNIA += [swiatlo("ogien", KU + Vector((3.9, 4.0, 3.6)), 1500, (1, .55, .2)), swiatlo("lampa", KU + Vector((-2.5, -6, 9)), 1600, (1, .86, .62), 1.5)]


# ------------------------------------------------------------------ wnętrze wielkiej kapusty
def okno(rodzic, az, z, r, ramka="8E5622", sw=1.15):
    """Okrągłe okienko mieszkania w ścianie z liścia, z parapetem."""
    a = math.radians(az)
    R_ = math.sqrt(max(1, r * r - (z - 9) ** 2)) - .7
    e = pusty("okno", rodzic, (R_ * math.sin(a), R_ * math.cos(a), z))
    e.rotation_euler = (0, 0, -a)
    for (ra, kol, y, s) in ((1.35, ramka, 0, 0), (1.08, "FFC23C", -.12, sw)):
        c = klocek("kolo", (1, 1, 1), kol, e, (0, y, 0), 0, **({"swieci": s} if s else {}))
        V = [(ra * math.cos(i * math.pi / 16), yy, ra * math.sin(i * math.pi / 16)) for yy in (-.14, .5) for i in range(32)]
        me = bpy.data.meshes.new("kolo")
        me.from_pydata(V, [], [tuple(range(32))] + [(i, (i + 1) % 32, 32 + (i + 1) % 32, 32 + i) for i in range(32)])
        me.materials.append(mat(kol, .6, s))
        c.data = me
    klocek("szpros", (.14, .12, 2.1), ramka, e, (0, -.3, 0), .03); klocek("szpros", (2.1, .12, .14), ramka, e, (0, -.3, 0), .03)
    klocek("parapet", (2.9, .9, .22), "A8642C", e, (0, -.4, -1.35), .06)
    return e


WN = pusty("wnetrze", None, KW)
_W = pusty("sciana", WN, (0, 0, 9))
for _i in range(9):                                                           # ściany: dwa rzędy liści widzianych od środka
    lisc(_W, 20 + _i * 40, -48, 30, 25, ("9CCB57", "8DC04B", "A9D566")[_i % 3], "E2F4B4", r=17 + .25 * (_i % 2), wyw=.02, fala=.012, ziarno=_i + 60, dosrodka=True)
for _i in range(7):
    lisc(_W, _i * 51.4, 8, 88, 36, ("7FB543", "8FC250")[_i % 2], "D2EC9C", r=18 + .3 * (_i % 2), wyw=.02, fala=.012, ziarno=_i + 80, dosrodka=True)
polkula(_W, 19.2, True, "5E9434"); polkula(_W, 19.2, False, "5E9434")
_pod = kula("podloga", 15.5, "86BC4A", WN, (0, 0, -1.0), (1, 1, .066), .0)
for _i in range(11):                                                          # żyły podłogi zbiegają się za plecami postaci
    _a = math.radians(-75 + 15 * _i)
    klocek("zyla", (.34, 17, .1), "C4E58C", WN, (8.0 * math.sin(_a), 9 - 8.5 * math.cos(_a), .0), .04, (0, 0, _a))
for _i, (_az, _z) in enumerate(((-16, 7.2), (14, 6.6), (-33, 10.6), (-2, 11.4), (29, 10.4), (-50, 6.4), (47, 6.8), (12, 15.0), (-19, 14.6))):
    okno(_W, _az, _z - 9 + 9, 17)
for _o in _W.children:                                                        # okna liczone od podłogi, ściana od środka kuli
    if _o.name.startswith("okno"):
        _o.location.z -= 9
for _i in range(2):                                                           # girlandy lampek przez całą salę
    for _j in range(15):
        _u = _j / 14
        _p = Vector((lin(-10, 10, _u), 5 + 3 * _i - 2 * _u, 9.8 + 2.6 * _i - 7 * _u * (1 - _u)))
        kula("lampka", .2, ("FFC93C", "FF7A4A", "FF6FAE", "5FD0FF")[_j % 4], WN, _p, podz=2, swieci=1.6)
_o = bpy.data.objects.new("estrada", JEDN[2].copy())                          # pień-estrada dla Papa Fritasa
sc.collection.objects.link(_o)
_o.data.materials.clear(); _o.data.materials.append(mat("C98A4B"))
_o.parent, _o.location, _o.rotation_euler, _o.scale = WN, (.1, 5.4, .55), (0, math.pi / 2, 0), (1.1, 5.6, 5.6)
_o = _o.copy(); sc.collection.objects.link(_o); _o.data = _o.data.copy(); _o.data.materials.clear(); _o.data.materials.append(mat("8E5622")); _o.location.z, _o.scale = .45, (1.0, 6.0, 6.0)
klocek("drabina", (.16, .16, 7), "A8642C", WN, (-5.0, 12.4, 3.4), .03, (math.radians(-8), 0, 0)); klocek("drabina", (.16, .16, 7), "A8642C", WN, (-3.9, 12.4, 3.4), .03, (math.radians(-8), 0, 0))
for _i in range(8):
    klocek("szczebel", (1.2, .12, .14), "C98A4B", WN, (-4.45, 12.0 + _i * .11, .6 + _i * .8), .03)
WNETRZE = [o for o in WN.children_recursive if o.type != "EMPTY"]
WNETRZE += [swiatlo("w1", KW + Vector((0, -6, 10)), 2300, (1, .9, .68), 2.5), swiatlo("w2", KW + Vector((-5, 7, 8)), 1300, (1, .8, .45), 2), swiatlo("w3", KW + Vector((6, 6, 9)), 1000, (1, .9, .6), 2)]
# kowadło do wnętrza
KOWADLO = pusty("kowadlo2")
scal("kowadlo", [(Matrix.Translation((-1.2, .9, 0)) @ macierz(p[0], p[1] - 400, p[2] - 5680, *p[3:], ks), ks, mt_gry(kol, ma))
                 for g, ks, p, kol, ma in czesci("swiat/kucie_candy/czesci.json") if g == "Kowadlo"], KOWADLO)
RUDY_OKNO, ELF_OKNO = kopia(ELF["korzen"]), kopia(DEMON["korzen"])            # sąsiedzi w oknach
NOWE3 = [GL, ZAR["korzen"], KOW["korzen"], MLOT_S, LAWKA, LATARNIA, BLASK, MIECZ_A, KOWADLO, RUDY_OKNO, ELF_OKNO] + ISKRY


# ------------------------------------------------------------------ pozy
def kowal(poz, obr=0.0, strach=0.0, usta=0.0, mlot_=True, szcz=False, **kw):
    pokaz(KOW)
    for k in STAWY + ("lokiecL", "lokiecP"):
        if k in KOW:
            KOW[k].rotation_euler = (0, 0, 0)
    ustaw(KOW, poz, obr, **kw)
    ukryj(MLOT_K, not mlot_)
    ukryj(KOW["szczypce"], not szcz)
    for e in KOW_OCZY:
        ukryj(e, strach <= 0)
        e.scale = (max(.05, strach),) * 3
    KOW_USTA.hide_render = usta <= 0
    KOW_USTA.scale = (1, 1, max(.1, usta))


def zamach(u, chwile, przed=.3, gora=-165, dol=-62):
    """Kąt ręki z młotem: między ciosami w górze, cios trwa 0,09 s. Zwraca (kąt, czas od ostatniego ciosu)."""
    kat, po = dol, 9.0
    for c in chwile:
        if c - przed <= u < c:
            kat = lin(dol, gora, gl(u, c - przed, c - .1)) if u < c - .09 else lin(gora, dol, od(u, c - .09, c) ** 2)
        if u >= c:
            po = u - c
    return kat, po


def patryk_luz(t, zm=.35):
    """Patryk stoi i patrzy bez słowa: nieruchomy jak w memie, drga mu tylko ucho."""
    for k, x in (("L", 1), ("P", -1)):
        rot(PAT, "reka" + k, -14, 0, 4 * x)
        rot(PAT, "ucho" + k, 4 + (7 if x > 0 and (t * .9) % 1 < .12 else 0), 9 * x)
    miny(PAT, zm, 0)


def mlot_pat(kat_x=-90, sk=1.0):
    ukryj(MLOT_P, False)
    MLOT_P.rotation_euler, MLOT_P.scale = (math.radians(kat_x), 0, 0), (sk,) * 3


KOWX, BLAT = 1.2, 2.53                                                        # kowadło w kuźni: x i wysokość blatu
NAK = (KOWX - .1, -.9, BLAT)


# ------------------------------------------------------------------ ujęcia
def u_kuznia(u, d, t):
    """Kowal ulepsza po kolei miecz, kapelusz z frytek i kota; potem pokazuje na tablicę."""
    scena(KU)
    c = (.45, 1.05, 1.65)
    k, po = zamach(u, c, dol=-62 if u < 1.2 else -98)
    wsk = gl(u, 2.05, 2.35)
    kowal((KOWX + 1.0, 2.8, 0), 14 - 20 * wsk, szcz=u < 2)
    rot(KOW, "rekaP", lin(k, -18, wsk), 128 * wsk + 5 * math.sin(u * 15) * wsk, 1); rot(KOW, "lokiecP", lin(-12, 0, wsk))
    rot(KOW, "rekaL", lin(-38, -8, wsk), 0, lin(-18, 0, wsk)); rot(KOW, "tulow", 9 * (1 - wsk) * (1 - math.exp(-8 * po)))
    rot(KOW, "glowa", lin(12, -6, wsk), 0, 10 * wsk)
    i = 0 if u < .75 else 1 if u < 1.35 else 2
    w = back(u, (0, .75, 1.35)[i], (0, .75, 1.35)[i] + .2) if i else 1
    sp = math.exp(-9 * po) * .25
    if i == 0:
        ukryj(MIECZ_A, False)
        MIECZ_A.location, MIECZ_A.scale = O + Vector((KOWX - 1.5, -1.1, BLAT + .16)), (1.35,) * 3
        MIECZ_A.rotation_euler = (math.radians(70), math.radians(90), 0)
    elif i == 1:
        for j, f in enumerate(FRY[:9]):
            f.hide_render = False
            f.location = O + Vector(NAK) + Vector(((j % 3 - 1) * .32, (j // 3 - 1) * .25, .62 * w * (1 - sp)))
            f.rotation_euler, f.scale = (.1 * (j // 3 - 1), .22 * (j % 3 - 1), 0), (.9, .9, .65 * w * (1 - sp))
    else:
        pokaz(RUDY); bez_miecza(RUDY)
        ustaw(RUDY, (NAK[0] - .1, NAK[1], BLAT + .02), 0, 0, 0, (.62 * (1 + sp) * w, .62 * (1 + sp) * w, .62 * (1 - sp) * w))
        rot(RUDY, "rekaL", -30 - 120 * math.exp(-4 * po), 0, 16); rot(RUDY, "rekaP", -30 - 120 * math.exp(-4 * po), 0, -16)
        if po < 9 and u > c[2]:
            gwiazdki(u - c[2], (NAK[0], -1.3, BLAT + 2.2), 1.2, 1.1, 1.3)
    for n, x in enumerate(c):
        if u >= x and u - x < .5:
            iskry(u - x, (NAK[0], -1.0, BLAT + .4 + .9 * (n == 2)), 6, n)
            blask(u - x, (NAK[0], -1.0, BLAT + .4 + .9 * (n == 2)), .7, .1)
    kamera((lin(.1, -.35, gl(u, 1.9, 2.5)), lin(-10.8, -9.8, u / d), lin(3.4, 3.7, wsk)), (lin(.75, .05, wsk), 1, lin(3.7, 4.7, wsk)), 29, .3 * math.exp(-9 * po), t)


CIOSY = T3.CIOSY
ROZM = (1.15, 1.6, 2.15, 2.9)


def u_plusy(u, d, t):
    scena(KU)
    k, po = zamach(u, CIOSY, dol=(-80, -80, -90, -102)[sum(u >= c - .2 for c in CIOSY)])
    n = sum(u >= c for c in CIOSY)
    kowal((KOWX + 1.15, 2.9, 0), 16, mlot_=True)
    rot(KOW, "rekaP", k, 0, -4); rot(KOW, "lokiecP", -12); rot(KOW, "rekaL", -20, 0, 12)
    rot(KOW, "glowa", 10, 0, 0)
    sk = ROZM[n] if not n else lin(ROZM[n - 1], ROZM[n], back(u, CIOSY[n - 1], CIOSY[n - 1] + .25, 2.5))
    sp = .28 * math.exp(-8 * po) * math.cos(20 * po)
    daje = gl(u, .55, 1.0)                                                    # Patryk wnosi kapustkę i kładzie na kowadle
    we = gl(u, 0, .5)
    px = lin(-5.6, -1.25, we)
    pokaz(PAT)
    ustaw(PAT, (px, -1.5, .16 * abs(math.sin(u * 12)) * (1 - we)), lin(88, 62, daje))
    for kk, x in (("L", 1), ("P", -1)):
        rot(PAT, "reka" + kk, lin(-82, -14, gl(u, 1.0, 1.25)), 0, -12 * x); rot(PAT, "ucho" + kk, 5 + 30 * math.exp(-6 * po) * (n > 0), 9 * x)
    miny(PAT, .35)
    a, b = Vector((px + 1.62, -1.5, 1.45)), Vector(NAK)
    q = a.lerp(b, daje) + Vector((0, 0, .9 * math.sin(math.pi * daje)))
    gl_ust(q, sk, sp, (0, 0, .4))
    for i, c in enumerate(CIOSY):
        if 0 <= u - c < .5:
            iskry(u - c, (NAK[0], -1.0, BLAT + ROZM[i] * .8), 7, i + 5); blask(u - c, (NAK[0], -1.0, BLAT + ROZM[i]), .9, .1)
            wybuch(LISC, u - c, (NAK[0], -1, BLAT + 1), 4, 1, .7, i + 30, 4)
    kamera((lin(-.25, .1, u / d), lin(-10.0, -9.4, u / d), 3.5), (lin(.0, .2, u / d), 0, 3.5), 29, .35 * math.exp(-8 * po) if n else 0, t)


def u_stop(u, d, t):
    """Znad ramienia Patryka: kowal staje przed kowadłem z wyciągniętą rękawicą, kapustka drży za nim."""
    scena(KU)
    w = back(u, 0, .28, 1.3)
    gl_ust((NAK[0] - .2, NAK[1] + .2, NAK[2]), ROZM[3] * (1 + .015 * math.sin(u * 40)), 0, (0, 0, .4))
    kowal((lin(4.6, .95, w), -2.9, .5 * math.sin(math.pi * od(u, 0, .28))), -6, usta=.9 if .25 < u < 1.2 else 0)
    rot(KOW, "rekaL", lin(-20, -86, w) + 3 * math.sin(u * 30), 0, -16); rot(KOW, "lokiecL", -22); rot(KOW, "rekaP", -12, 22, 0)
    rot(KOW, "glowa", 2, 0, 8 * math.sin(max(0, u - .4) * 16) * (1 - gl(u, 1.0, 1.3)))
    pokaz(PAT)
    ustaw(PAT, (-1.45, -6.6, 0), 156)
    patryk_luz(t)
    kamera((lin(-.35, -.2, u / d), lin(-13.4, -13.0, u / d), 3.7), (.05, -2, 3.3), 29, .2 * math.exp(-8 * u), t)


def u_nic(u, d, t):
    """Cisza: zbliżenie Patryka, powoli wyciąga łapę i wyjmuje kowalowi młot z ręki."""
    scena(KU)
    gl_ust((NAK[0] + .6, NAK[1] + .6, NAK[2]), ROZM[3], 0)
    bierze, podn = gl(u, .75, 1.15), gl(u, 1.3, 1.75)
    kowal((1.7, -2.3, 0), -12, strach=gl(u, 1.25, 1.4), mlot_=u < 1.15)
    rot(KOW, "rekaP", lin(-42, -30, podn), 0, 4); rot(KOW, "lokiecP", -22); rot(KOW, "rekaL", -12, 0, 14)
    rot(KOW, "glowa", 16 * gl(u, 1.25, 1.5), 0, -22)
    KOW["mlot"].rotation_euler = (math.radians(-112), 0, 0)
    pokaz(PAT)
    ustaw(PAT, (lin(-1.55, -1.2, podn), -4.0, 0), lin(70, 4, gl(u, 1.35, 1.9)))
    patryk_luz(t, .4)
    rot(PAT, "rekaP", lin(lin(-14, -112, bierze), -168, podn), 0, lin(10 * bierze, -4, podn))
    if u >= 1.15:
        mlot_pat(lin(-66, -6, podn), 1.0)
    kamera((lin(-.35, -.75, gl(u, .2, 2.2)), lin(-12.2, -10.0, gl(u, .2, 2.2)), 2.9), (lin(-.1, -.7, gl(u, 1.2, 2.2)), -3, lin(2.9, 3.0, u / d)), 29, 0, t)


def u_dziesiec(u, d, t):
    """+10: cios Patryka, błysk, kapustka pęcznieje, otwiera oczy i się uśmiecha."""
    scena(KU)
    h = .32
    g = u - h
    kat = lin(-175, -58, od(u, h - .1, h) ** 2)
    pokaz(PAT)
    ustaw(PAT, (-1.55 - .6 * gl(u, 1.3, 1.6), -2.4, .5 * math.sin(math.pi * od(u, 0, h))), 52)
    patryk_luz(t, .4)
    rot(PAT, "rekaP", kat, 0, 10)
    mlot_pat(-32)
    strach = gl(u, .8, .95)
    kowal((KOWX + 1.6, 3.2, 0), 10, strach=strach, usta=strach * 1.1, mlot_=False)
    rot(KOW, "rekaL", -165 * strach + 4 * math.sin(u * 40), 0, 18); rot(KOW, "rekaP", -165 * strach - 4 * math.sin(u * 40), 0, -18)
    if g < .1:
        gl_ust(NAK, ROZM[3], .3 * od(g, 0, .05))
    else:
        r = lin(1.5, 1.95, back(u, h + .1, h + .5, 2.5))
        drz = .03 * math.sin(u * 70) * (1 - gl(u, .8, 1))
        zar_ust((NAK[0] + drz, NAK[1], BLAT - .05), r, 7 * gl(u, 1.35, 1.5) + 4 * math.sin(u * 30) * gl(u, 1.5, 1.6), -12, 0, 0, back(u, .78, .95, 2.5), gl(u, 1.25, 1.45),
                (.04 * math.sin(u * 9) * (1 - gl(u, 1.2, 1.35)) - .04, 0), .12 * math.exp(-6 * max(0, g - .1)) * math.cos(18 * g))
    if g >= 0:
        blask(g, (NAK[0], NAK[1] - 2.2, BLAT + 1.6), 3.4, .2)
        iskry(g, (NAK[0], -1.0, BLAT + 1.6), 10, 9, .7)
        wybuch(LISC, g, (NAK[0], -1, BLAT + 1.5), 7, 1, .9, 41, 5)
    sc.view_settings.exposure = -.35 * gl(u, .7, 1.0)
    z = gl(u, .9, 1.7)
    kamera((lin(-.1, .4, z), lin(-10.2, -8.0, z), 3.7), (lin(.1, .8, z), 0, lin(3.7, 4.1, z)), 29, .7 * math.exp(-6 * g) if g > 0 else 0, t)


def u_kowala(u, d, t):
    """Żarłok zeskakuje z kowadła za kowala, kłap: z paszczy wystają wierzgające buty, potem gulp."""
    scena(KU)
    h, g = .52, 1.08
    sk = gl(u, .05, h - .06)
    r = lin(1.95, 2.6, sk)
    p = Vector((NAK[0], NAK[1], BLAT)).lerp(Vector((.35, -2.4, 0)), sk) + Vector((0, 0, 3.2 * math.sin(math.pi * sk)))
    zam, wc = gl(u, h - .05, h + .03), gl(u, .84, g)
    zar_ust(p, r, lin(lin(20, 78, gl(u, 0, .35)), 27 + 4 * math.sin(u * 42), zam) * (1 - wc), lin(-6, 0, sk), lin(0, 26, gl(u, .25, h)) * (1 - zam), 4 * math.sin(u * 42) * zam * (1 - wc), 1, 1, (0, -.06 * (1 - zam)),
            .2 * math.exp(-7 * (u - g)) * math.cos(16 * (u - g)) if u > g else .1 * zam * (1 - wc))
    kr = math.sin(u * 44)
    if u < h:
        kowal((.35 + .1 * kr, -5.0, 0), 0, strach=1, usta=1.2, mlot_=False, sk=.95)
        rot(KOW, "rekaL", -165, 0, 20 + 8 * kr); rot(KOW, "rekaP", -165, 0, -20 + 8 * kr)
    elif u < g - .05:                                                         # wystają tylko nogi, podeszwami do kamery
        kowal((.35, lin(-6.35, -4.3, wc), lin(1.35, 1.7, wc)), 0, mlot_=False, sk=1.15, pochyl=-48)
        ukryj(KOW["tulow"], True)
        rot(KOW, "nogaL", 30 * kr); rot(KOW, "nogaP", -30 * kr)
    for c, q in ((h, 6), (g, 7)):
        if u > c:
            wybuch(LISC, u - c, (.35, -5, 2.6), 4, 1, .8, 51 + q, 4)
    kamera((.15, lin(-14.6, -13.6, u / d), 3.0), (.25, -3, 3.3), 29, .5 * math.exp(-7 * max(0, u - h)) * (u > h), t)


def u_lawka(u, d, t):
    """Na placu: żarłok ląduje za ławką, łapie ją w zęby w poprzek i chrup, lecą drzazgi."""
    scena(PLAC)
    l, c, h = .26, .5, .74
    f = gl(u, 0, l)
    wz = gl(u, .2, c)
    g = max(0, u - h)
    r = 2.7
    ukryj(LAWKA, u >= h)
    LAWKA.location = O + Vector((-.1, lin(-3.6, -2.95, wz), lin(0, .95, wz) + .05 * math.sin(u * 60) * (u > c)))
    LAWKA.rotation_euler, LAWKA.scale = (math.radians(-12 * wz), math.radians(5 * math.sin(u * 30) * wz), 0), (.92,) * 3
    zu = max(0, math.sin(g * 24)) * gl(g, .1, .2)
    zar_ust((-.1, lin(3.5, .2, f), 4.5 * (1 - f * f) * (u < l)), r, lin(lin(40, 74, f), 33, gl(u, c - .07, c)) * (1 - gl(u, h - .03, h + .05)) + 8 * zu, 0, 5 * wz * (u < h), 4 * math.sin(u * 30) * (c < u < h), 1, 1, (0, -.07 * (u < h)),
            .14 * math.exp(-8 * max(0, u - l)) * (u > l) + .15 * math.exp(-8 * g) * (u > h))
    if u > h:
        wybuch(FRY_D, g, (-.1, -3.4, 2.6), 7, .8, .9, 61, 6)
    if u > l:
        wybuch(PYL, u - l, (-.1, -2.0, .2), 7, .5, .6, 3, 2)
    kamera((.2, -12.9, 2.4), (-.1, 0, 2.7), 29, .5 * math.exp(-7 * (u - l)) * (u > l) + .5 * math.exp(-7 * g) * (u > h), t)


def u_koty(u, d, t):
    """Dwa koty uciekają na kamerę, żarłok toczy się za nimi i łyka oba naraz."""
    scena(PLAC)
    h = .95
    f = od(u, 0, h)
    r = 3.5
    hop = abs(math.sin(u * 9.5))
    y = lin(6.5, -1.4, f ** 1.15)
    g = max(0, u - h)
    zar_ust((0, y, .9 * hop * (u < h)), r, (lin(28, 66, gl(u, .3, .85)) + 6 * math.sin(u * 25)) * (1 - gl(u, h - .06, h + .05)), 0, 6, 4 * math.sin(u * 9.5) * (u < h), 1, 1, (0, -.06), .14 * math.exp(-7 * g) * (u > h) - .05 * hop * (u < h))
    if u < h:
        for P, x, fz in ((ELF, -1.05, 0), (DEMON, 1.05, .4)):
            pokaz(P); bez_miecza(P)
            hh = bieg(P, t, 4.4, fz, "panika")
            ws = gl(u, h - .16, h)
            ustaw(P, (x * (1 - .5 * ws), lin(-1.2, -4.6, f) + 1.4 * ws, hh + 1.6 * ws), 0, -12 * ws, 0, 1 - .2 * ws)
    if u > h:
        wybuch(LISC, g, (0, -4, 2), 5, 1, .8, 71, 4)
    kamera((.15, lin(-13.6, -14.2, f), 1.7), (0, 0, 3.0), 29, .18 * hop + .5 * math.exp(-7 * g) * (u > h), t)


def u_papa(u, d, t):
    """Papa Fritas wchodzi tanecznym krokiem; nad nim wyrasta paszcza i w pół słowa: chrup. Zostaje jedna frytka."""
    scena(PLAC)
    h = T3.CHRUP
    g = max(0, u - h)
    pokaz(*(() if g else (ZIEM,)))
    zly_portal(1, t)
    b = math.pi * 2 * 2.1 * u
    we = gl(u, 0, .45)
    y = lin(9, 2.2, we)
    if not g:
        ws = gl(u, h - .12, h)
        ustaw(ZIEM, (.6 * math.sin(b / 2), y, lin(1.6, 0, we) + .32 * abs(math.sin(b / 2)) + 3.5 * ws), 13 * math.sin(b / 2), 0, 10 * math.sin(b / 2), .86 * (1 - .1 * ws))
        ziemniak_rece(95 + 55 * math.sin(b / 2), 95 - 55 * math.sin(b / 2))
        for k, x in (("L", 1), ("P", -1)):
            rot(ZIEM, "noga" + k, 24 * math.sin(b / 2 + (x > 0) * math.pi))
        ZIEM["usta"].scale = (1.1, 1, .5 + .75 * abs(math.sin(b)))
    wy = gl(u, 1.15, 1.85)                                                    # paszcza podnosi się zza niego
    ud = gl(u, h - .16, h)
    r = 5.0
    zu = max(0, math.sin(g * 15)) * gl(g, .35, .5) * (1 - gl(g, 1.1, 1.2))
    zar_ust((0, lin(8.6, 3.4, ud), lin(-13.5, 1.2, wy) * (1 - ud) if not g else 0), r, lin(4, 70, gl(u, 1.45, 2.0)) * (1 - gl(u, h - .05, h + .05)) + 6 * zu, 0, 12 * ud * (not g), 0, 1, 1 - .9 * gl(g, .3, .5),
            (.05 * math.sin(g * 4) * (g > .4), -.07 * (not g)), .13 * math.exp(-7 * g) * (g > 0) * math.cos(14 * g) + .03 * zu)
    sc.view_settings.exposure = -.3 * wy * (1 - gl(g, .1, .3))
    if g:
        f = FRY[3]                                                            # ostatnia frytka spada i kołysze się na ziemi
        f.hide_render = False
        z = max(.18, 5.5 + 2.0 * g - 9 * g * g)
        f.location, f.rotation_euler, f.scale = O + Vector((-.9, -3.6, z)), (math.pi / 2 * gl(g, .5, .9) + (5 * g if z > .2 else 0) * (1 - gl(g, .8, .95)), .4, .7), (1.5,) * 3
        wybuch(PYL, g, (0, -1.5, .2), 10, .8, .8, 5, 3)
    kamera((.25, lin(-13.4, -14.0, wy), lin(2.5, 2.2, wy)), (.05, 3, lin(3.6, 4.5, wy)), 27, (1.0 * math.exp(-6 * g) if g else 0) + .1 * wy * (not g), t)


def u_krzyk(u, d, t):
    """Ostatni kot trzyma się latarni, paszcza go wciąga; krzyczy, łapy puszczają, leci."""
    scena(PLAC)
    ukryj(LATARNIA, False)
    LATARNIA.location, LATARNIA.rotation_euler, LATARNIA.scale = O + Vector((1.8, -2.0, 0)), (0, 0, 0), (.84,) * 3
    pusc = 1.72
    g = max(0, u - pusc)
    pokaz(RUDY); bez_miecza(RUDY)
    ukryj(KRZYK, False)
    o = gl(u, .02, .15)
    KRZYK.scale = (.5 + .6 * o, 1, .15 + (1.15 + .12 * math.sin(u * 45)) * o)
    fl = math.sin(u * 23)
    p = Vector((-1.1 - 15 * g, -2.55 + 9 * g, 2.75 + .12 * fl + 2.5 * g))
    ustaw(RUDY, p, 0, 0, 80 + 4 * fl + 300 * g, 1.0 if not g else max(.3, 1 - 1.6 * g))
    rot(RUDY, "rekaL", -176, 0, 2); rot(RUDY, "rekaP", -176, 0, -2)          # łapy na słupie, ciało poziomo
    rot(RUDY, "nogaL", 26 * math.sin(u * 31), 0, 0); rot(RUDY, "nogaP", -26 * math.sin(u * 31), 0, 0)
    rot(RUDY, "glowa", 0, -38, 0)
    zar_ust((-7.4, 11, 0), 6.4, 74 + 4 * math.sin(u * 17), 36, 0, 0, 1, 1, (.03, -.05), 0)
    sc.view_settings.exposure = -.2
    for i, l in enumerate(LISC + DROB[:10]):                                  # śmieci lecą do paszczy
        f = (u * 1.1 + i / 30) % 1
        a = Vector((3.5 + (i * 37 % 30) / 10, -5 + (i * 53 % 60) / 10, .5 + (i * 29 % 60) / 10))
        q = a.lerp(Vector((-4.6, 6.0, 6.5)), f * f)
        l.hide_render = False
        l.location = O + q + Vector((0, 0, .5 * math.sin(f * 9 + i)))
        s = (.9 if l in LISC else .22) * (1 - .6 * f)
        l.rotation_euler, l.scale = (f * 17 + i, f * 11, i), (s,) * 3
    kamera((-.1, lin(-11.2, -10.2, gl(u, 0, d)), 2.5), (-.1, 0, 3.5), 29, .2, t)


def u_zrozumial(u, d, t):
    """Zbliżenie: młot wolno wjeżdża w kadr obok nieruchomej twarzy Patryka, powieki schodzą, oczy się żarzą."""
    scena(PLAC)
    pokaz(PAT)
    ustaw(PAT, (0, 0, 0), 0)
    patryk_luz(0, .25)
    p = gl(u, .7, 1.75)
    rot(PAT, "rekaP", lin(-10, -172, p), 0, lin(0, -14, p)); rot(PAT, "rekaL", -8)
    mlot_pat(lin(-60, -4, p), 1.0)
    zl = gl(u, 1.5, 1.85)
    miny(PAT, lin(.25, .92, zl), zl, u > 1.9)
    for k, x in (("L", 1), ("P", -1)):
        rot(PAT, "ucho" + k, lin(4, -12, zl), 9 * x)
    sc.view_settings.exposure = -.95 * gl(u, 1.0, 1.9)
    zar_ust((-4.6, 21, 0), 8.0, 30 + 8 * math.sin(u * 5), 14, 0, 0, 1, 1, (.05, -.05))
    kamera((-.15, lin(-8.6, -6.4, gl(u, 0, 2.2)), 2.5), (-.25, 0, lin(2.6, 3.0, p)), 31, .05 * zl, t)


def u_jedenascie(u, d, t):
    """+11: skok z młotem i cios w czoło żarłoka."""
    scena(PLAC)
    h = .42
    f = gl(u, 0, h)
    g = max(0, u - h)
    zar_ust((0, 5.0, 0), 5.0, 26 * (1 - gl(u, h, h + .05)), 0, 0, 0, 1, 1 - 1.6 * (g > 0), (0, .07), .26 * math.exp(-5 * g) * (g > 0))
    pokaz(PAT)
    q = Vector((-3.2, -5.5, 0)).lerp(Vector((.25, -.4, 6.4)), f) + Vector((0, 0, 2.6 * math.sin(math.pi * f)))
    ustaw(PAT, q - Vector((0, .6 * g, -1.2 * g + 4 * g * g)), 168, lin(20, -18, od(u, h - .12, h)))
    miny(PAT, .9, 1, True)
    rot(PAT, "rekaP", lin(-185, -70, od(u, h - .1, h) ** 2), 0, 6); rot(PAT, "rekaL", lin(-170, -60, od(u, h - .1, h)), 0, -6)
    for k, x in (("L", 1), ("P", -1)):
        rot(PAT, "ucho" + k, 45 * (1 - f) + 10, 8 * x)
    mlot_pat(-30, 1.25)
    if g:
        blask(g, (.1, -2.6, 7.4), 4.3, .22); iskry(g, (.1, -.5, 8), 15, 21, .6); wybuch(LISC, g, (0, 0, 7), 9, 1, .9, 81, 5)
    kamera((.2, -12.8, 2.6), (0, 3, 4.9), 27, 1.1 * math.exp(-5 * g) if g else .1, t)


def u_rosnie(u, d, t):
    """Cisza, potem kapustka puchnie ponad całe miasteczko, przechyla się i połyka kamerę."""
    scena(PLAC)
    ro = gl(u, .3, 1.35)
    r = lin(5, 19, ro) * (1 + .02 * math.sin(u * 30) * gl(u, .2, .3) * (1 - gl(u, 1.3, 1.5)))
    po, lec = gl(u, 1.4, 1.85), gl(u, 1.8, 2.25) ** 1.5
    zar_ust((0, lin(5, 27, ro) - 24 * lec, 1.5 * lec), r, 76 * po, 0, 52 * po, 0, 1, .1 + .9 * gl(u, 1.2, 1.4), (0, -.09 * gl(u, .8, 1.2)), .05 * math.sin(u * 9) * (1 - gl(u, 1, 1.3)))
    pokaz(PAT)
    ustaw(PAT, (-.5, -7.0, 0), 180)
    patryk_luz(t)
    rot(PAT, "glowa", -22 * gl(u, .5, 1.2))
    mlot_pat(-120)
    sc.view_settings.exposure = -.45 * gl(u, .5, 1.3) - 3.5 * gl(u, 2.12, 2.3)
    kamera((.15, -14.8, 1.7), (0, 3, lin(4.2, 9.0, gl(u, .3, 1.3))), 20, .2 * gl(u, .3, .5) + .4 * lec, t)


def u_wkapuscie(u, d, t):
    """Wnętrze: wszyscy już tu mieszkają. Patryk myje ucho, kowal kuje, koty na ławce, Papa Fritas kończy piosenkę."""
    scena(KW)
    _bg.inputs[0].default_value, _bg.inputs[1].default_value = hexl("CFE89A"), .42
    _L.energy = 0
    pokaz(PAT); myje(PAT, t); ustaw(PAT, (.75, -5.6, 0), 12, 0, 0, .86)
    b = math.pi * 2 * 2.1 * u
    pokaz(ZIEM)
    ustaw(ZIEM, (.1 + .35 * math.sin(b / 2), 5.4, 1.1 + .3 * abs(math.sin(b / 2))), 12 * math.sin(b / 2), 0, 9 * math.sin(b / 2), .84)
    ziemniak_rece(95 + 55 * math.sin(b / 2), 95 - 55 * math.sin(b / 2))
    for k, x in (("L", 1), ("P", -1)):
        rot(ZIEM, "noga" + k, 22 * math.sin(b / 2 + (x > 0) * math.pi))
    ZIEM["usta"].scale = (1.1, 1, .5 + .75 * abs(math.sin(b)))
    ukryj(LAWKA, False)
    LAWKA.location, LAWKA.rotation_euler, LAWKA.scale = O + Vector((-2.75, -2.0, 0)), (0, 0, math.radians(24)), (.56,) * 3
    for P, x, y, fz in ((ELF, -3.4, -2.35, 0), (DEMON, -2.1, -1.8, 1.5)):    # siedzą i kiwają się do piosenki
        pokaz(P); bez_miecza(P)
        ustaw(P, (x, y, .78), 24, 0, 7 * math.sin(b / 2 + fz), .78)
        rot(P, "nogaL", -84 + 9 * math.sin(u * 7 + fz)); rot(P, "nogaP", -84 - 9 * math.sin(u * 7 + fz)); rot(P, "rekaL", -25, 0, 8); rot(P, "rekaP", -25, 0, -8)
    ukryj(KOWADLO, False)
    KOWADLO.location, KOWADLO.scale = O + Vector((3.15, -1.5, 0)), (.72,) * 3
    c = [.5 + .62 * i for i in range(8)]
    k_, po = zamach(u, c)
    kowal((3.75, .25, 0), 14, sk=.74)
    rot(KOW, "rekaP", k_, 0, 18); rot(KOW, "lokiecP", -12); rot(KOW, "rekaL", -30, 0, 8); rot(KOW, "glowa", 10)
    if po < .5:
        iskry(po, (3.1, -1.6, 2.0), 4, int(u * 2), .4)
    ukryj(LATARNIA, False)
    LATARNIA.location, LATARNIA.rotation_euler, LATARNIA.scale = O + Vector((-4.1, 2.6, 0)), (0, 0, 0), (.86,) * 3
    pokaz(RUDY); bez_miecza(RUDY)                                             # rudy dalej trzyma się latarni
    ustaw(RUDY, (-3.35, 2.45, 3.3), -72, 0, 0, .8)
    rot(RUDY, "rekaL", -95, 0, -22); rot(RUDY, "rekaP", -95, 0, 22); rot(RUDY, "nogaL", -70, 0, -16); rot(RUDY, "nogaP", -70, 0, 16); rot(RUDY, "glowa", 0, 0, 55 + 10 * math.sin(u * 3))
    for o_, az, z, fz in ((RUDY_OKNO, 14, 6.6, 0), (ELF_OKNO, -33, 10.6, 1)):
        a = math.radians(az)
        R_ = math.sqrt(17 ** 2 - (z - 9) ** 2) - 1.9
        ukryj(o_, False)
        o_.location = O + Vector((R_ * math.sin(a), R_ * math.cos(a), z - 1.3 + .12 * abs(math.sin(u * 6 + fz))))
        o_.rotation_euler, o_.scale = (0, math.radians(6 * math.sin(u * 6 + fz)), -a), (.7,) * 3
    w = gl(u, 0, 1.6)
    sc.view_settings.exposure = -2.5 * (1 - gl(u, 0, .3))
    kamera((lin(.3, 0, w) + .35 * gl(u, 1.2, d), lin(-11.5, -15.8, w) + 1.5 * gl(u, 1.2, d), lin(3.0, 4.6, w)), (lin(.6, 0, w), 2, lin(3.0, 5.0, w)), lin(29, 27, w), 0, t)


FRY_D = [klocek("drzazga", (.18, .18, 1.3), ("E8AB4C", "BA893D", "6B4220")[i % 3], None, (0, 0, -50), .03) for i in range(14)]
NOWE3 += FRY_D


def klatka3(t):
    n, d = T3.PLAN[-1]
    for k, dl in T3.PLAN:
        if t < T3.POCZ[k] + dl - 1e-6:
            n, d = k, dl
            break
    u = t - T3.POCZ[n]
    O[:] = PLAC
    F.klatka(900.0)
    for o in F.WSZ + list(FRY) + list(GWIAZDY) + NOWE + NOWE3 + [MLOT_P]:
        ukryj(o, True)
    for z in (DROB, LISC, PYL):
        for o in z:
            o.hide_render = True
    zero()
    KOW["mlot"].rotation_euler = (math.radians(-18), 0, 0)
    globals()["u_" + n](u, d, t)


if __name__ == "__main__":
    a, b, k = (int(x) for x in F.arg("--kl", "0:9999:1").split(":"))
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = (int(x) for x in F.arg("--rozm", "1080x1920").split("x"))
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.compression = 20
    sc.render.use_persistent_data = True
    sc.eevee.taa_render_samples = int(F.arg("--probki", "16"))
    sc.view_settings.view_transform = "Standard"
    os.makedirs(F.OUT, exist_ok=True)
    wyb = [int(round(float(x) * T3.FPS)) for x in F.arg("--chwile", "").split(",") if x] or range(a, min(b, T3.N), k)
    t0, ile = time.time(), 0
    for f in wyb:
        p = "%s/k%04d.png" % (F.OUT, f)
        if os.path.exists(p):
            continue
        klatka3(f / T3.FPS)
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        ile += 1
    print("GOTOWE", ile, "klatek", round(time.time() - t0, 1), "s", flush=True)
