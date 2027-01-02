# -*- coding: utf-8 -*-
"""Film 2 „Ostatnia kapustka” (TikTok, pion, 30 kl./s): legenda, pojedynek Patryka z Papa Fritasem i koty.

    blender -b --factory-startup --python swiat/film_patryk/film2.py -- <repo> <folder klatek> [--kl 0:9999:1] [--rozm 1080x1920] [--probki 16] [--chwile s,s]

Scena i postacie są w film.py (film 1), długości ujęć w czasy2.py. Ujęcia z filmu 1 idą przez stary(numer, u).
"""
import importlib.util
import math
import os
import random
import sys
import time

import bpy
from mathutils import Matrix, Vector

_A = sys.argv[sys.argv.index("--") + 1:]


def _modul(n):
    s = importlib.util.spec_from_file_location(n, _A[0] + "/swiat/film_patryk/%s.py" % n)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


F, T2 = _modul("film"), _modul("czasy2")
globals().update({k: v for k, v in vars(F).items() if not k.startswith("__")})
F.C = [100.0 * i for i in range(10)]                                          # każde ujęcie filmu 1 dostaje własne sto sekund


def stary(n, u):
    F.klatka(100.0 * n + u)


# ------------------------------------------------------------------ nowe rekwizyty
def kopia(o, rodzic=None):
    k = o.copy()
    sc.collection.objects.link(k)
    k.parent = rodzic
    k.matrix_parent_inverse = Matrix()
    for d in o.children:
        kopia(d, k)
    return k


KAPY = [kopia(KAP) for _ in range(12)]
MIECZ_P = kopia(RUDY["miecz"], PAT["rekaP"])                                  # miecz w łapie Patryka
MIECZ_P.location, MIECZ_P.rotation_euler = (0, -0.15, -1.0), (math.radians(90), 0, 0)
MIECZ_L = kopia(RUDY["miecz"])                                                # miecz w locie
KRZYK = kula("krzyk", 0.3, "4A0F18", RUDY["glowa"], (0, -0.86, 0.3), (1, 0.35, 1.2), szor=0.5)
klocek("jezyk", (0.3, 0.12, 0.16), "E86A6A", KRZYK, (0, -0.07, -0.2), 0.06)
PORTAL = pusty("portal_zly")
PORTAL.rotation_euler = (math.radians(90), 0, 0)
for _r, _k, _z, _s in ((8.9, "3A0610", 0, 0), (8.5, "FF2A1E", .1, 1.5), (6.4, "FFB02E", .2, 1.6), (5.4, "C4121A", .3, 1.0), (3.4, "FF5A2A", .4, 2.2)):
    _o = klocek("krag", (2 * _r, 2 * _r, 0.1), _k, PORTAL, (0, 0, _z), 0, swieci=_s)
    _v = [( _r * math.cos(i * math.pi / 24), _r * math.sin(i * math.pi / 24), 0) for i in range(48)]
    _me = bpy.data.meshes.new("krag")
    _me.from_pydata(_v, [], [tuple(range(48))])
    _me.materials.append(mat(_k, swieci=_s))
    _o.data = _me
for _i in range(9):
    _a = _i * 2 * math.pi / 9
    klocek("smuga", (3.4, 0.45, 0.1), "FFD23F", PORTAL, (6.3 * math.cos(_a), 6.3 * math.sin(_a), 0.5), 0, (0, 0, _a + 1.9), swieci=1.5)
NOWE = KAPY + [MIECZ_P, MIECZ_L, PORTAL, KRZYK]
STAWY = ("tulow", "glowa", "rekaL", "rekaP", "nogaL", "nogaP", "uchoL", "uchoP")
_niebo, _slon = tuple(_bg.inputs[0].default_value), tuple(_L.color)


def zero():
    for P in (RUDY, ELF, DEMON, PAT, ZIEM):
        for k in STAWY:
            if k in P and k != "reka":
                P[k].rotation_euler = (0, 0, 0)
    for s, x in (("L", 1), ("P", -1)):
        ZIEM["noga" + s].location.z = 1.5
    ZIEM["usta"].scale = (1, 1, 1)
    KAP.scale, KAP.rotation_euler = (1.15,) * 3, (0, 0, .4)
    MIECZ_P.scale = (1.35,) * 3
    _bg.inputs[0].default_value, _bg.inputs[1].default_value = _niebo, 0.95
    _L.color, _L.energy = _slon, 3.1
    sc.view_settings.exposure = 0.0


def pokaz(*P):
    for p in P:
        ukryj(p["korzen"] if isinstance(p, dict) else p, False)
        if p is PAT:
            MIECZ_P.hide_render = True
            miny(PAT, 0.45)
        if p is RUDY:
            ukryj(KRZYK, True)


def bez_miecza(*P):
    for p in P:
        ukryj(p["miecz"], True)


def zly_portal(u=1.0, t=0.0):
    ukryj(PORTAL, False)
    PORTAL.location = O + Vector((-6, 32.9, 13))
    PORTAL.scale = (max(.01, u),) * 3
    PORTAL.rotation_euler = (math.radians(90), 0, 0)
    PORTAL.rotation_euler.rotate_axis("Z", -t * 1.6)


def ziemniak_rece(a, b=None):
    """a: odchylenie rąk od tułowia w stopniach (0 = w dół, 180 = w górę)."""
    rot(ZIEM, "rekaL", 0, -a, 0); rot(ZIEM, "rekaP", 0, a if b is None else b, 0)


def kapustka_na(poz, sk=1.15, spl=0.0):
    ukryj(KAP, False)
    KAP.location = O + Vector(poz)
    KAP.scale = (sk * (1 + spl), sk * (1 + spl), sk * (1 - spl))


def gwiazdki(u, sr, r=1.5, wys=1.6, sk=1.6, szyb=1.3):
    for i, g in enumerate(GWIAZDY):
        f = (u * szyb + i / 12) % 1
        a = i * 2.4
        g.hide_render = False
        g.location = O + Vector((sr[0] + math.cos(a) * (.35 + f * r), sr[1], sr[2] + math.sin(a) * (.4 + f * wys)))
        s = sk * math.sin(math.pi * f)
        g.scale, g.rotation_euler = (s, s, s), (0, f * 1.5, 0)


# ------------------------------------------------------------------ ujęcia
def w_lape(u, t, chwila, kx, ky):
    """Żart z pilnowaniem: kot powoli sięga po kapustkę, Patryk kładzie na niej łapę, nawet nie patrząc."""
    pokaz(PAT, RUDY)
    bez_miecza(RUDY)
    myje(PAT, t)
    ustaw(PAT, (0.95, 0, 0), 4)
    p = gl(u, chwila, chwila + .1)
    k = math.exp(-9 * max(0, u - chwila - .1)) * p
    kapustka_na((kx, ky, 0), 1.15, .22 * k)
    r = PAT["rekaP"].rotation_euler
    rot(PAT, "rekaP", lin(math.degrees(r.x), -57, p), 0, lin(math.degrees(r.z), 8, p))
    sieg = gl(u, .25, chwila - .05) * (1 - p)
    odsk = gl(u, chwila + .05, chwila + .3)
    ustaw(RUDY, (-2.1 + .35 * sieg - .25 * odsk, -0.9, .7 * math.sin(math.pi * od(u, chwila + .05, chwila + .32))), 62 - 14 * odsk, 10 * sieg)
    stoi(RUDY, u)
    rot(RUDY, "rekaL", -80 * sieg - 150 * odsk, 0, 6); rot(RUDY, "rekaP", -66 * sieg - 150 * odsk, 0, -6)
    rot(RUDY, "glowa", 8 * sieg, 0, 0)


def u_pilnuje(u, d, t):
    w_lape(u, t, 1.55, 0.25, -1.3)
    kamera((-0.35, -10.3, 2.7), (-0.35, 0, 2.2), 31, .25 * math.exp(-8 * (u - 1.6)) if u > 1.6 else 0, t)


def dawno():
    _bg.inputs[0].default_value, _bg.inputs[1].default_value = hexl("F0B070"), 0.75
    _L.color, _L.energy = (1, .72, .42), 2.6


def u_lore(u, d, t):
    dawno()
    pokaz(ZIEM)
    zly_portal(1, t)
    poch = 0.0
    R = random.Random(5)
    for i, k in enumerate(KAPY):
        x, y = (i % 4 - 1.5) * 1.75 + R.uniform(-.25, .25), -3.2 + (i // 4) * 2.1
        t0 = .45 + .17 * (11 - i) * .95
        f = od(u, t0, t0 + .55)
        ukryj(k, f >= 1)
        drz = .1 * math.sin(u * 40 + i) * gl(u, t0 - .3, t0)
        a, b = Vector((x + drz, y, 0)), Vector((-.25, 3.0, 3.1))
        q = a.lerp(b, f * f) + Vector((0, 0, 2.4 * math.sin(math.pi * f)))
        k.location = O + q
        s = 1.25 * (1 - .6 * f)
        k.scale, k.rotation_euler = (s, s, s), (f * 7, f * 4, i)
        poch += math.exp(-9 * max(0, u - t0 - .55)) if f >= 1 else 0
    poch = min(1, poch)
    ustaw(ZIEM, (-.25, 5.2, 0), 0, 0, 4 * math.sin(u * 11), (1 + .07 * poch, 1 + .07 * poch, 1 - .05 * poch))
    ziemniak_rece(105 + 12 * math.sin(u * 13), 105 - 12 * math.sin(u * 13))
    ZIEM["usta"].scale = (1.35, 1, 1.25 - .35 * poch)
    kamera((lin(-.5, .6, u / d), -11.6, 2.5), (0, 3, 3.7), 27, .1, t)


def u_jedna(u, d, t):
    dawno()
    pokaz(PAT)
    s = .62
    ustaw(PAT, (0, 0, 0), 5 * math.sin(u * 2), 0, 0, s)
    for k, x in (("L", 1), ("P", -1)):
        rot(PAT, "reka" + k, -72, 0, -30 * x)
        rot(PAT, "ucho" + k, 10, 42 * x + 3 * math.sin(u * 22), 0)
    rot(PAT, "glowa", 6, 0, 2.5 * math.sin(u * 30))
    miny(PAT, 0.0, -.8)
    kapustka_na((0, -.98 * s - .1, .42), .82)
    kamera((0, lin(-6.9, -5.4, gl(u, 0, d)), 1.75), (0, 0, 1.45), 33)


def u_portal(u, d, t):
    pokaz(PAT, ZIEM)
    sc.view_settings.exposure = -.55 * gl(u, .1, .6)
    zly_portal(back(u, .15, .6, 1.3), t)
    ustaw(PAT, (1.35, -1.0, 0), 172)
    myje(PAT, t)
    kapustka_na((-.55, -1.3, 0))
    w = gl(u, .7, 1.9)
    if u < .7:
        ukryj(ZIEM["korzen"], True)
    ustaw(ZIEM, (-6, 31.5, lin(5.5, 7.6, w)), 0, 0, 5 * math.sin(u * 9), lin(.35, 1.5, w))
    ziemniak_rece(lin(20, 130, w))
    kamera((.4, lin(-10.2, -9.3, u / d), 2.5), (-1.3, 8, 5.2), 27, .16 * gl(u, .3, 1), t)


def u_frita(u, d, t):
    """Wejście Papa Fritasa i taniec: tu w aplikacji wchodzi oryginalna piosenka."""
    pokaz(PAT, ZIEM, ELF, DEMON)
    zly_portal(1, t)
    sc.view_settings.exposure = -.3 * (1 - gl(u, .6, 1.2))
    kapustka_na((0.35, -2.6, 0))
    lad = .6
    s = gl(u, 0, lad)
    gn = math.exp(-7 * max(0, u - lad)) * math.cos(22 * max(0, u - lad)) * .2 if u > lad else -.08
    b = math.pi * 2 * 2.1 * max(0, u - 1.0)                                   # dwa ruchy na sekundę
    tan = gl(u, .95, 1.2)
    ustaw(ZIEM, (-.6 + .5 * math.sin(b / 2) * tan, lin(13, 5, s), (4.2 * math.sin(math.pi * od(u, 0, lad)) if u < lad else 0) + lin(3, 0, s) + .3 * abs(math.sin(b / 2)) * tan),
          12 * math.sin(b / 2) * tan, 0, 9 * math.sin(b / 2) * tan, (1 + gn, 1 + gn, 1 - gn))
    ziemniak_rece(lin(30, 95, tan) + 55 * math.sin(b / 2) * tan, lin(30, 95, tan) - 55 * math.sin(b / 2) * tan)
    for k, x in (("L", 1), ("P", -1)):
        rot(ZIEM, "noga" + k, 22 * math.sin(b / 2 + (x > 0) * math.pi) * tan)
    ZIEM["usta"].scale = (1.1, 1, .5 + .75 * abs(math.sin(b)) if u > 1 else 1.1)
    myje(PAT, t); ustaw(PAT, (1.75, -1.7, 0), 10)
    for P, x, yy, fz in ((ELF, -3.6, 1.0, .3), (DEMON, 3.9, 1.4, .6)):
        ustaw(P, (x, yy, .4 * math.sin(math.pi * od(u, lad, lad + .3))), 180)
        stoi(P, u, fz)
    if u > lad:
        wybuch(PYL, u - lad, (0, 4.6, .2), 9, .75, .8, 3, 3)
    z = gl(u, 1.2, 2.0)
    kamera((lin(.1, .25, z), lin(-11.8, -10.2, z), lin(2.3, 2.9, z)), (lin(0, .1, z), 3, lin(4.0, 3.7, z)), 27, .9 * math.exp(-4 * (u - lad)) if u > lad else 0, t)


def u_atak(u, d, t):
    pokaz(ZIEM, RUDY, ELF, DEMON)
    zly_portal(1, t)
    ob, trz = 0.0, 0.0
    for P, a, c, t0, zn in ((ELF, (-4.6, -.5, 0), (-1.9, 3.4, 1.6), .1, -1), (DEMON, (4.6, -.8, 0), (1.9, 3.4, 1.6), .6, 1), (RUDY, (-.7, -4.2, 0), (-.2, 2.3, 2.2), 1.1, .25)):
        f, g = od(u, t0, t0 + .38), max(0, u - t0 - .38)
        a, c = Vector(a), Vector(c)
        obr = {-1: 120, 1: -120}.get(zn, 180)
        if g == 0:
            p = a.lerp(c, f) + Vector((0, 0, 1.2 * math.sin(math.pi * f)))
            ustaw(P, p, obr)
            bieg(P, t, 4)
            rot(P, "rekaP", -165 + 120 * gl(f, .75, 1))
        else:
            p = c + Vector((zn * 11 * g, -7 * g, 7.5 * g - 9 * g * g))
            p.z = max(p.z, .3)
            ustaw(P, p, obr + 500 * g, 560 * g)
            rot(P, "rekaL", -160); rot(P, "rekaP", -150); rot(P, "nogaL", 30); rot(P, "nogaP", -30)
            trz = max(trz, math.exp(-7 * g))
            if g < .5:
                wybuch(PYL[::1], g, c, 7, .5, .5, int(t0 * 10), 4)
        ob += 360 * gl(u, t0 + .2, t0 + .62)
    if u < 1.02:                                                              # rudy wpada z dołu kadru dopiero na swoją kolej
        ukryj(RUDY["korzen"], True)
    ustaw(ZIEM, (0, 4.8, 0), ob, 0, 0, (1 + .08 * trz, 1 + .08 * trz, 1 - .06 * trz))
    ziemniak_rece(92)
    ZIEM["usta"].scale = (1.2, 1, .9)
    kamera((.2, -11.8, 2.7), (.1, 3, 3.9), 27, .6 * trz, t)


def u_kupa(u, d, t):
    pokaz(RUDY, ELF, DEMON)
    sp = 1 - back(u, 0, .22, 1.5)
    for P, poz, obr, po, pr in ((ELF, (1.5, .6, .75), 90, -88, 0), (DEMON, (-1.7, .5, 1.45), -80, -84, 0), (RUDY, (.1, -.25, 1.45 + 3 * sp), 20, 8, 14)):
        ustaw(P, poz, obr, po, pr)
    for P in (ELF, DEMON, RUDY):
        rot(P, "nogaL", -70 + 5 * math.sin(u * 9)); rot(P, "nogaP", -84 - 5 * math.sin(u * 8)); rot(P, "rekaL", -20, 0, 20); rot(P, "rekaP", -20, 0, -20)
    bez_miecza(RUDY, ELF, DEMON)
    rot(RUDY, "glowa", 6, 10 * math.sin(u * 7), 0)
    for i, g in enumerate(GWIAZDY[:6]):
        a = u * 5 + i * math.pi / 3
        g.hide_render = False
        g.location = O + Vector((.1 + 1.5 * math.cos(a), .2 + 1.0 * math.sin(a), 4.95 + .12 * math.sin(a * 2)))
        g.scale, g.rotation_euler = (1.3,) * 3, (0, u * 4, 0)
    kamera((0, -11, 2.9), (0, 0, 2.9), 30, .4 * math.exp(-8 * u), t)


def u_krzyk(u, d, t):
    """Kot krzyczy PATRYYYYK: tu w aplikacji wchodzi oryginalny krzyk."""
    pokaz(RUDY)
    bez_miecza(RUDY)
    ukryj(KRZYK, False)
    o = gl(u, .02, .15) * (1 - gl(u, d - .2, d - .05))
    KRZYK.scale = (.5 + .6 * o, 1, .15 + (1.15 + .12 * math.sin(u * 45)) * o)
    ustaw(RUDY, (0, 0, 0), 0)
    rot(RUDY, "rekaL", -168 + 5 * math.sin(u * 38), 0, 20); rot(RUDY, "rekaP", -168 - 5 * math.sin(u * 38), 0, -20)
    rot(RUDY, "glowa", -7 * o, 0, 2 * math.sin(u * 50) * o)
    kamera((0, lin(-7.4, -5.0, gl(u, 0, d)), 2.3), (0, 0, 2.55), 33, .16 * o, t)


def u_vs(u, d, t):
    pokaz(PAT, ZIEM)
    zly_portal(1, t)
    sc.view_settings.exposure = -.45
    w = back(u, 0, .3, 1.1)
    ustaw(PAT, (lin(-7, -2.15, w), -2.2, 0), 42, 0, 0, 1.12)
    miny(PAT, .9, 1, True)
    for k, x in (("L", 1), ("P", -1)):
        rot(PAT, "reka" + k, -18, 0, 0); rot(PAT, "ucho" + k, -14 + 4 * math.sin(u * 9 + x), 7 * x)
    ustaw(ZIEM, (lin(9, 1.75, w), 4.2, 0), -32, 0, 3 * math.sin(u * 6))
    ziemniak_rece(38 + 6 * math.sin(u * 6))
    ZIEM["usta"].scale = (1.1, 1, .6)
    for i, l in enumerate(LISC):
        f = (u * .55 + i / 26) % 1
        l.hide_render = False
        l.location = O + Vector((lin(-8, 8, f), -3 + (i * 37 % 60) / 8, .4 + (i * 53 % 40) / 9 + .5 * math.sin(f * 14 + i)))
        l.rotation_euler, l.scale = (f * 20 + i, f * 13, i), (.8,) * 3
    kamera((lin(.5, -.2, u / d), lin(-13.2, -12.2, u / d), 1.4), (-.1, 3, 3.7), 27)


SKOKI = [(-1.6, 0.0), (1.3, .42), (-.7, .82), (1.7, 1.22), (-1.3, 1.62), (-1.3, 9)]


def u_ostrzal(u, d, t):
    pokaz(PAT, ZIEM)
    zly_portal(1, t)
    ustaw(ZIEM, (0, 5.6, 0), 0, -4, 3 * math.sin(u * 20))
    ziemniak_rece(70 + 8 * math.sin(u * 30))
    ZIEM["usta"].scale = (1.3, 1, .75 + .5 * abs(math.sin(u * 45)))
    i = max(k for k in range(5) if u >= SKOKI[k][1])
    x0, x1 = SKOKI[max(0, i - 1)][0], SKOKI[i][0]
    f = od(u, SKOKI[i][1], SKOKI[i][1] + .24)
    s = f * f * (3 - 2 * f)
    ustaw(PAT, (lin(x0, x1, s), -1.9, 1.25 * math.sin(math.pi * f)), 180 + 25 * math.sin(math.pi * f) * (1 if x1 > x0 else -1), -8, 26 * math.sin(math.pi * f) * (1 if x1 > x0 else -1))
    miny(PAT, .9, 1, True)
    for k, x in (("L", 1), ("P", -1)):
        rot(PAT, "reka" + k, -50 - 60 * math.sin(math.pi * f), 0, 12 * x); rot(PAT, "ucho" + k, -35 * math.sin(math.pi * f) - 6, 8 * x)
    R = random.Random(2)
    for j, fr in enumerate(FRY[:60]):
        tj = .1 + j * .036
        cel = Vector((R.uniform(-3.4, 3.4), -13, R.uniform(-.6, 2.4)))
        g = od(u, tj, tj + .5)
        if 0 < g < 1:
            p0 = Vector((0, 3.4, 3.5))
            fr.hide_render = False
            fr.location = O + p0.lerp(cel, g)
            fr.rotation_euler = (cel - p0).to_track_quat("Z", "Y").to_euler()
            fr.scale = (1.15,) * 3
    kamera((.25, -11.8, 3.3), (.1, 3, 3.5), 27, .16, t)


def u_lutnia(u, d, t):
    """Patryk kopie ziemniaka w brzuch, ale bez miecza to za mało: dostaje pięścią i leci."""
    pokaz(PAT, ZIEM)
    zly_portal(1, t)
    h1, h2 = .34, .98
    f = od(u, 0, h1)
    g = max(0, u - h2)
    w1 = math.exp(-5 * (u - h1)) * math.sin(22 * (u - h1)) if u > h1 else 0
    ustaw(ZIEM, (0, 5.2 + .5 * (gl(u, h1, h1 + .1) - gl(u, .7, .95)), 0), 0, -7 * w1, 26 * (gl(u, .82, h2) - gl(u, h2 + .1, h2 + .5)) * -1, (1 + .09 * w1, 1 - .05 * w1, 1 - .07 * w1))
    zam = gl(u, .62, .84)
    ud = gl(u, .88, h2)
    rot(ZIEM, "rekaL", -95 * ud, -lin(40, 120, zam) + 90 * ud, 0); rot(ZIEM, "rekaP", 0, 40, 0)
    ZIEM["usta"].scale = (1.1, 1, .5 + .8 * gl(u, h1, h1 + .05) - .5 * gl(u, .7, .9))
    a, b = Vector((-1.3, -1.9, 0)), Vector((.15, 2.0, 2.3))
    if g == 0:
        p = a.lerp(b, f) + Vector((0, 0, 1.1 * math.sin(math.pi * f))) + Vector((0, -.8, -1.0)) * gl(u, h1 + .05, h2 - .05)
        ustaw(PAT, p, 180, -38 * f + 30 * gl(u, h1, h1 + .3))
        for k in "LP":
            rot(PAT, "reka" + k, -120 if u < h1 + .25 else -40); rot(PAT, "ucho" + k, 40 * f)
        miny(PAT, .9, 1, True)
    else:
        p = b + Vector((-.3 * g - .0, -11.5 * g, 4.2 * g - 10 * g * g - 1.0 * (1 - g)))
        p.y, p.z = max(p.y, -3.4), max(p.z, .25)
        ustaw(PAT, p, 180 + 250 * min(g, .55), -720 * min(g, .5))
        for k, x in (("L", 1), ("P", -1)):
            rot(PAT, "reka" + k, -150, 0, 20 * x)
        miny(PAT, 0, 0)
    for h, c, z in ((h1, (0, 2.9, 2.6), 4), (h2, (.2, 1.6, 2.4), 9)):
        if 0 <= u - h < .45:
            wybuch(PYL, u - h, c, 8, .55, .45, z, 4)
    tr = (math.exp(-7 * (u - h1)) if u > h1 else 0) + (1.3 * math.exp(-6 * g) if g else 0)
    kamera((.2, -11.8, 2.8), (.1, 3, 3.6), 27, .6 * tr, t)


def u_lezy(u, d, t):
    pokaz(PAT, ZIEM, RUDY)
    zly_portal(1, t)
    sc.view_settings.exposure = -.3
    ustaw(PAT, (1.35, -3.7, .62), 75, -84)
    miny(PAT, .8, -.5)
    for k, x in (("L", 1), ("P", -1)):
        rot(PAT, "reka" + k, -25 + 6 * math.sin(u * 7), 0, 35 * x); rot(PAT, "ucho" + k, 25, 16 * x)
    kr = u * 1.5
    ustaw(ZIEM, (.9, lin(8.5, 5.2, u / d), .25 * abs(math.sin(kr * math.pi))), -4, 0, 6 * math.sin(kr * math.pi))
    rot(ZIEM, "nogaL", 26 * math.sin(kr * math.pi)); rot(ZIEM, "nogaP", -26 * math.sin(kr * math.pi))
    ziemniak_rece(60 + 50 * math.sin(kr * math.pi), 60 - 50 * math.sin(kr * math.pi))
    ZIEM["usta"].scale = (1.3, 1, .8 + .5 * abs(math.sin(u * 14)))
    we, rz = gl(u, 0, .35), 1.25
    ustaw(RUDY, (lin(-7, -2.15, we), .3, .2 * abs(math.sin(u * 12)) * (1 - od(u, .35, .4))), 62)
    bieg(RUDY, t, 3.4) if u < .36 else stoi(RUDY, u)
    k = gl(u, .5, .8)
    m = gl(u, rz - .05, rz + .1)
    rot(RUDY, "rekaP", lin(-45, -190, k) + 130 * m); rot(RUDY, "rekaL", -30)
    if u > .1:
        ukryj(KRZYK, not (.3 < u < 1.35))
        KRZYK.scale = (.75, 1, .35 + .6 * abs(math.sin(u * 11)))
    if u > rz:
        bez_miecza(RUDY)
        g = u - rz
        ukryj(MIECZ_L, False)
        MIECZ_L.location = O + Vector((-2.0 + 2.9 * g, -.3 - 1.5 * g, 3.4 + 8.5 * g - 4 * g * g))
        MIECZ_L.rotation_euler, MIECZ_L.scale = (math.radians(90), 15 * g, 0), (1.4,) * 3
    else:
        RUDY["miecz"].scale = (1.3,) * 3
    kamera((-.45, -12.2, 2.3), (-.35, 1.5, 3.3), 28, .3 * math.exp(-6 * ((kr % 1))) * .5, t)


def u_lapie(u, d, t):
    pokaz(PAT)
    sc.view_settings.exposure = -.5 * (1 - gl(u, .32, .42))
    h = .36
    ustaw(PAT, (0, 0, .25 * math.sin(math.pi * od(u, h, h + .25))), 8)
    miny(PAT, .9, 1, True)
    rot(PAT, "rekaP", -176 - 6 * math.exp(-6 * max(0, u - h)) * math.sin(30 * max(0, u - h)), 0, -6); rot(PAT, "rekaL", 14, 0, 16)
    for k, x in (("L", 1), ("P", -1)):
        rot(PAT, "ucho" + k, -10 * gl(u, h, h + .1), 10 * x)
    if u < h:
        ukryj(MIECZ_L, False)
        f = u / h
        MIECZ_L.location = O + Vector((lin(1.2, -.62, f), -.4, lin(9.5, 2.9, f)))
        MIECZ_L.rotation_euler, MIECZ_L.scale = (0, 12 * (1 - f), 0), (1.5,) * 3
    else:
        MIECZ_P.hide_render = False
        MIECZ_P.scale, MIECZ_P.rotation_euler = (1.5,) * 3, (math.radians(180), 0, 0)
        gwiazdki(u - h, (-.6, -.9, 4.4), 2.0, 2.0, 2.0, 1.1)
    kamera((.15, lin(-8.6, -7.9, u / d), 1.0), (.0, 0, 3.05), 29, .35 * math.exp(-7 * (u - h)) if u > h else 0, t)


def u_cios(u, d, t):
    stary(7, u)
    MIECZ_P.hide_render = False
    MIECZ_P.scale, MIECZ_P.rotation_euler = (1.5,) * 3, (math.radians(70), 0, 0)
    if u < 1:
        zly_portal(1, t)


def u_uczta(u, d, t):
    pokaz(PAT, RUDY, ELF, DEMON)
    bez_miecza(RUDY, ELF, DEMON)
    frytki(u + .4)
    myje(PAT, t); ustaw(PAT, (1.05, -1.6, 0), 12)
    for P, x, y, fz in ((RUDY, -1.55, -1.1, 0), (ELF, -2.8, 2.6, .35), (DEMON, 2.5, 2.9, .7)):
        f = (u * 1.9 + fz) % 1
        we = gl(u, .15 + fz * .3, .5 + fz * .3)
        ustaw(P, (x + (1 - we) * (-6 if x < 0 else 6), y, .95 * math.sin(math.pi * f)), (20 if x < 0 else -20) + 12 * math.sin(u * 6 + fz))
        rot(P, "rekaL", -165 + 14 * math.sin(u * 20), 0, 16); rot(P, "rekaP", -165 - 14 * math.sin(u * 20), 0, -16)
        rot(P, "nogaL", -25 * math.sin(math.pi * f)); rot(P, "nogaP", 20 * math.sin(math.pi * f))
    kamera((-.1, lin(-10.8, -10.0, u / d), 2.8), (-.1, 0, 2.8), 29)


def u_final(u, d, t):
    w_lape(u, t, 1.5, .25, -1.3)
    frytki(u + 3.2)
    for fr in FRY:                                                            # frytki nie leżą w postaciach
        p = fr.location - O
        if (abs(p.x - .5) < 1.5 and abs(p.y + .5) < 1.5) or (abs(p.x + 2) < 1.2 and abs(p.y + .9) < 1.1):
            fr.hide_render = True
    ukryj(MIECZ_L, False)
    MIECZ_L.location = O + Vector((2.25, .9, 2.35))
    MIECZ_L.rotation_euler, MIECZ_L.scale = (0, math.radians(188), math.radians(-20)), (1.5,) * 3
    kamera((-.35, lin(-10.8, -10.2, u / d), 2.8), (-.35, 0, 2.4), 31, .25 * math.exp(-8 * (u - 1.55)) if u > 1.55 else 0, t)


STARE = {"walka": 0, "oprocz": 1, "kapustka": 2, "zgniot": 5, "onie": 6}


def klatka2(t):
    n, d = T2.PLAN[-1]
    for k, dl in T2.PLAN:
        if t < T2.POCZ[k] + dl - 1e-6:
            n, d = k, dl
            break
    u = t - T2.POCZ[n]
    zero()
    for o in NOWE:
        ukryj(o, True)
    if n in STARE:
        stary(STARE[n], u)
        MIECZ_P.hide_render = True
        ukryj(KRZYK, True)
        return
    F.klatka(900.0)                                                           # chowa wszystko i zeruje efekty
    for o in F.WSZ + list(FRY) + list(GWIAZDY):
        ukryj(o, True)
    zero()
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
    wyb = [int(float(x) * T2.FPS) for x in F.arg("--chwile", "").split(",") if x] or range(a, min(b, T2.N), k)
    t0, ile = time.time(), 0
    for f in wyb:
        p = "%s/k%04d.png" % (F.OUT, f)
        if os.path.exists(p):
            continue
        klatka2(f / T2.FPS)
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        ile += 1
    print("GOTOWE", ile, "klatek", round(time.time() - t0, 1), "s", flush=True)
