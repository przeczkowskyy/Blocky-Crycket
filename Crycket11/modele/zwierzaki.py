# -*- coding: utf-8 -*-
"""Dwanaście zwierzaków Crycket 11 według arkusza gra3_zwierzaki (kolejność jak w Katalog.luau): kształty, barwy, kości.

    blender -b --factory-startup --python-exit-code 1 --python Crycket11/modele/zwierzaki.py -- [--plansza <folder poza repo>] [id …]
Bez id: wszystkie. Wynik: Crycket11/zrodla/wspolne/Zwierzaki/Dane/<id>.luau; plansza: <folder>/<id>.png (kąt jak na arkuszu).
Bryły i zapis: zwierzaki_bryly.py. Kości L są po lewej stronie zwierzaka (−X); na wzorze to prawa strona obrazka.
"""
import math
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
import numpy as np  # noqa: E402
import zwierzaki_bryly as B  # noqa: E402
from zwierzaki_bryly import bryla, el, fib, hexy, kap, klocek, kreska, lancuch, latka, luk, mix, obrecz, obrot, pas, polprz, surowa  # noqa: E402

OKO, POLIK, LINIA = "24143A", "FF93A4", "3A1E3E"
PODLOGA = polprz((0, -1, 0), 0.0)  # podeszwy są płaskie


# ---------------------------------------------------------------- wspólne części
def oczy(z, s, x, y, rx=0.105, ry=0.14, barwa=OKO, dol="6A4468", blysk="FFFFFF"):
    """para wypukłych, błyszczących oczu na kości Oczy (mruga, gdy spłaszcza się w pionie)"""
    P = [s.przod(q * x, y) for q in (-1, 1)]
    z.kosc("Oczy", "Glowa", (P[0] + P[1]) / 2)
    z.stale.add("Oczy")
    for p in P:
        z.daj("Oczy", latka(s, p, rx, ry, lambda a, b: B_mix(barwa, dol, max(0, -b - 0.25) * 0.9), 0.0, 12, ((0.62, 0.032), (1.0, -0.004)), 0.040))
        z.daj("Oczy", latka(s, p + [rx * 0.30, ry * 0.40, 0], rx * 0.36, ry * 0.34, blysk, 0.046, 8))
        z.daj("Oczy", latka(s, p + [-rx * 0.30, -ry * 0.42, 0], rx * 0.17, ry * 0.15, blysk, 0.043, 6))


def B_mix(a, b, x):
    c = mix(hexy(a), hexy(b), min(1, x))
    return "".join("%02X" % round(q * 255) for q in c)


def poliki(z, s, x, y, rx=0.115, ry=0.075, barwa=POLIK, kosc="Glowa"):
    for q in (-1, 1):
        z.daj(kosc, latka(s, s.przod(q * x, y), rx, ry, barwa, 0.008, 10))


def usmiech(z, s, y, sz=0.085, gl=0.045, gr=0.026, barwa=LINIA, kosc="Glowa", nos=None):
    """dwa łuki jak litera „w”; nos: skąd schodzi kreska"""
    for q in (-1, 1):
        z.daj(kosc, kreska(s, [s.przod(q * a * sz, y - b * gl) for a, b in ((0, 0), (0.35, 0.85), (0.72, 0.85), (1.05, 0.1))], gr, barwa, 0.010, n=6))
    if nos:
        z.daj(kosc, kreska(s, [s.przod(0, nos), s.przod(0, y - 0.004)], gr, barwa, 0.010, konce=1))


def nogi(z, x, pz, tz, r, g, barwa, maski=(), ile=60, x2=None, stopa=1.12):
    """cztery krótkie łapy: kości NogaL1, NogaP1 (przód), NogaL2, NogaP2 (tył)"""
    for nr, zz, xx in ((1, pz, x), (2, tz, x2 or x)):
        for q, n in ((-1, "L"), (1, "P")):
            k = "Noga%s%d" % (n, nr)
            s = kap((q * xx, g, zz), (q * xx * 1.03, r * 0.8, zz - 0.01), r, r * stopa).iloczyn(PODLOGA, 0.06)
            z.kosc(k, "Tulow", (q * xx, g, zz))
            z.daj(k, bryla(s, ile, barwa, maski, gest=26))


def elipsa(cx, cy, rx, ry, przod=True):
    """maska: elipsa w rzucie z przodu"""
    def f(P):
        d = 1 - np.sqrt(((P[:, 0] - cx) / rx) ** 2 + ((P[:, 1] - cy) / ry) ** 2)
        return np.minimum(d * min(rx, ry), -P[:, 2]) if przod else d * min(rx, ry)
    return f


def serce(f):
    """obrys liścia koniczyny: wcięcie u góry, ostry koniec u dołu"""
    d = abs((math.degrees(f) - 90 + 180) % 360 - 180)
    return float(np.interp(d, (0, 22, 58, 100, 140, 180), (0.74, 1.0, 1.04, 0.84, 0.74, 1.0)))


def koniczyna(p, kier, r, barwa="4DB437", jasny="86D45E", kat=0):
    """czterolistna koniczyna: cztery wypukłe serca i ogonek, przodem do `kier`"""
    kier = np.array(kier, float)
    kier /= np.linalg.norm(kier)
    p = np.array(p, float)
    tlo = el(p - kier * 4, 4)
    w = []
    for i in range(4):
        a = 45 + 90 * i + kat
        d = np.array((-math.cos(math.radians(a)), math.sin(math.radians(a)), 0))  # patrzymy od przodu, więc x jest odwrócony
        d = d - kier * (d @ kier)
        w.append(latka(tlo, p + d / np.linalg.norm(d) * r * 0.53, r * 0.53, r * 0.56, lambda x, y: B_mix(jasny, barwa, (x * x + y * y) ** 0.5 * 1.3), 0.0, 10, ((0.72, r * 0.20), (1.0, -r * 0.05)), r * 0.13, kat=90 - a if kier[2] < 0 else a - 90, ksztalt=serce))
    q = np.array((-0.35, -1.0, 0)) - kier * (np.array((-0.35, -1.0, 0)) @ kier)
    w.append(kreska(tlo, [p + q * r * u + kier * 0.02 for u in (0.1, 0.7, 1.25)], r * 0.22, "3E9A2E", 0.02, konce=0.8))
    return w


def rog_paski(p0, p1, r0, r1, barwy, ile=5, seg=7, skos=0.35):
    """róg w skośne pasy: każdy pas to osobny pierścień"""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    o = (p1 - p0) / np.linalg.norm(p1 - p0)
    x = np.cross(o, (0.3, 0.1, 1.0))
    x /= np.linalg.norm(x)
    y = np.cross(o, x)
    dl = np.linalg.norm(p1 - p0)
    V, N, C, T = [], [], [], []
    for i in range(ile):
        b = len(V)
        for u in (i / ile, (i + 1) / ile):
            for a in range(seg):
                f = a / seg * 2 * math.pi
                h = u + (skos / ile * math.cos(f) if 0 < u < 1 else 0)
                k = x * math.cos(f) + y * math.sin(f)
                V.append(p0 + o * dl * h + k * mix(r0, r1, h))
                N.append(k * 0.95 + o * 0.3)
                C.append(hexy(barwy[i % 2]))
        for a in range(seg):
            c = (a + 1) % seg
            T += [(b + a, b + c, b + seg + a), (b + c, b + seg + c, b + seg + a)]
    V, N, T = np.array(V), np.array(N), np.array(T)
    if (np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) * N[T[:, 0]]).sum() < 0:
        T = T[:, ::-1]
    k = surowa(V, T, "FFFFFF", N)
    k.barwy = [np.array(C)]
    return k


def obroc(s, p, M):
    p = np.array(p, float)
    w = np.array([[x, y, q] for x in (s.lo[0], s.hi[0]) for y in (s.lo[1], s.hi[1]) for q in (s.lo[2], s.hi[2])]) @ M.T + p
    return B.S(lambda P: s.f((P - p) @ M), w.min(0), w.max(0))


# ---------------------------------------------------------------- 1. Clover Bunny
def krolik():
    z = B.Zwierz("krolik", 2.55, "8C7FD0", 0.42)
    bial = "FBF8FF"
    g = el((0, 1.30, -0.20), (0.66, 0.56, 0.58)).plus(el((0, 1.15, -0.22), (0.76, 0.42, 0.60)), 0.25)
    t = el((0, 0.54, 0.16), (0.58, 0.44, 0.64)).plus(el((0, 0.60, -0.18), (0.50, 0.40, 0.36)), 0.2)
    z.kosc("Tulow", "", (0, 0.55, 0.15))
    z.daj("Tulow", bryla(t, 200, bial, sym=True))
    z.kosc("Glowa", "Tulow", (0, 0.86, -0.08))
    z.daj("Glowa", bryla(g, 360, bial, sym=True))
    oczy(z, g, 0.33, 1.27)
    poliki(z, g, 0.53, 1.07)
    z.daj("Glowa", latka(g, g.przod(0, 1.175), 0.052, 0.036, "F5829A", 0.0, 8, ((1.0, 0.0),), 0.03))
    usmiech(z, g, 1.115)
    for q, n in ((-1, "L"), (1, "P")):
        u = kap((0, 0.06, 0), (0, 0.62, 0), 0.17, 0.235).tr(s=(1, 1, 0.55)).tr((q * 0.30, 1.70, -0.14), (4, 0, -q * (15 if q > 0 else 20)))
        M, p = obrot(4, 0, -q * (15 if q > 0 else 20)), np.array((q * 0.30, 1.70, -0.14))

        def srodek(P, M=M, p=p):
            L = (P - p) @ M
            return np.minimum(1 - np.sqrt((L[:, 0] / 0.14) ** 2 + ((L[:, 1] - 0.44) / 0.33) ** 2), -L[:, 2] * 8) * 0.115
        z.kosc("Ucho" + n, "Glowa", (q * 0.30, 1.74, -0.14))
        z.daj("Ucho" + n, bryla(u, 150, bial, [(srodek, "FBAFB0")]))
    nogi(z, 0.31, -0.26, 0.48, 0.19, 0.32, bial)
    z.kosc("Ogon", "Tulow", (0, 0.60, 0.70))
    z.daj("Ogon", bryla(el((0, 0.70, 0.92), (0.27, 0.26, 0.25)), 60, bial, gest=20))
    z.daj("Glowa", *koniczyna((-0.49, 1.72, -0.56), (-0.40, 0.25, -1), 0.30, kat=12))
    return z


# ---------------------------------------------------------------- 2. Striker Duck
def kaczka():
    z = B.Zwierz("kaczka", 2.15, "D0661E", 0.40)
    zol = "FFCB3C"
    g = el((0, 1.50, -0.10), (0.62, 0.56, 0.58)).plus(el((0, 1.36, -0.12), (0.66, 0.42, 0.58)), 0.2)
    t = el((0, 0.74, 0.02), (0.68, 0.56, 0.62)).plus(kap((0, 0.74, 0.40), (0, 1.08, 0.86), 0.28, 0.08), 0.18)
    z.kosc("Tulow", "", (0, 0.60, 0.05))
    z.daj("Tulow", bryla(t, 260, zol, sym=True))
    z.kosc("Glowa", "Tulow", (0, 1.08, -0.02))
    z.daj("Glowa", bryla(g, 300, zol, sym=True))
    oczy(z, g, 0.30, 1.50, 0.095, 0.13)
    poliki(z, g, 0.47, 1.31)
    d = el((0, 1.33, -0.72), (0.31, 0.09, 0.27), (-8, 0, 0)).plus(el((0, 1.39, -0.66), (0.16, 0.10, 0.21)), 0.08)
    d = d.plus(el((0, 1.27, -0.64), (0.21, 0.07, 0.20), (8, 0, 0)), 0.02)
    z.daj("Glowa", bryla(d, 120, "FF8A1A", [(lambda P: 1.300 + 0.05 * (P[:, 0] / 0.2) ** 2 - P[:, 1], "D9691A")], sym=True, gest=36))
    # opaska z węzłem
    kr = [g.traf((3 * math.cos(f), 1.79 + 0.04 * math.sin(f), -0.10 + 3 * math.sin(f)), (-math.cos(f), 0, -math.sin(f))) for f in np.arange(24) / 24 * 2 * math.pi]
    z.daj("Glowa", pas(g, kr, 0.20, 0.045, "E23A34", zamk=True))
    w = np.array((-0.60, 1.80, 0.10))
    wez = el(w, (0.10, 0.12, 0.12)).plus(kap(w, w + (-0.24, 0.17, 0.05), 0.06, 0.13).tr(), 0.03).plus(kap(w, w + (-0.20, -0.17, 0.05), 0.06, 0.12), 0.03)
    z.daj("Glowa", bryla(wez, 110, "CF2B2E", gest=30))
    c = kap((0, 2.00, -0.08), (0.15, 2.20, -0.10), 0.10, 0.05).plus(kap((0, 2.0, -0.08), (-0.04, 2.30, -0.06), 0.11, 0.05), 0.05).plus(kap((0, 2.0, -0.06), (-0.20, 2.17, -0.02), 0.09, 0.045), 0.05)
    z.daj("Glowa", bryla(c, 110, "FFD65A", gest=30))
    for q, n in ((-1, "L"), (1, "P")):
        s = el((q * 0.68, 0.80, 0.12), (0.13, 0.26, 0.36), (-14, 0, 0)).plus(kap((q * 0.70, 0.78, 0.34), (q * 0.74, 0.94, 0.56), 0.13, 0.05), 0.08)
        z.kosc("Skrz" + n, "Tulow", (q * 0.62, 0.98, -0.02))
        z.daj("Skrz" + n, bryla(s, 110, "FFB92A", gest=30))
        s = kap((q * 0.25, 0.28, 0.0), (q * 0.25, 0.08, 0.0), 0.085, 0.085)
        for a in (-0.13, 0, 0.13):
            s = s.plus(kap((q * 0.25, 0.07, 0.02), (q * 0.25 + a, 0.055, -0.25 + abs(a) * 0.3), 0.075, 0.075), 0.07)
        z.kosc("Noga%s1" % n, "Tulow", (q * 0.25, 0.30, 0))
        z.daj("Noga%s1" % n, bryla(s.iloczyn(PODLOGA, 0.03), 90, "F58A1F", gest=32))
    return z


def ogon_puszysty(z, pkt, r, barwa, czubek, prog, ile=150):
    s = lancuch(luk(pkt, 7), np.interp(np.linspace(0, 1, 7), np.linspace(0, 1, len(r)), r), 0.10)
    z.kosc("Ogon", "Tulow", pkt[0])

    def f(P):
        return P[:, 1] - prog - 0.07 * np.abs(((P[:, 0] * 4.2 + P[:, 2] * 4.2) % 2) - 1) * 2
    z.daj("Ogon", bryla(s, ile, barwa, [(f, czubek)]))


# ---------------------------------------------------------------- 3. Winger Fox
def lis():
    z = B.Zwierz("lis", 2.45, "8E2A3A", 0.40)
    rud, krem, braz = "F57A22", "FFF3E2", "5B2D26"
    g = el((0, 1.30, -0.20), (0.66, 0.52, 0.56)).plus(el((0, 1.14, -0.24), (0.70, 0.36, 0.56)), 0.2)
    for q in (-1, 1):
        g = g.plus(kap((q * 0.52, 1.14, -0.24), (q * 0.86, 1.04, -0.18), 0.21, 0.04), 0.12)
    g = g.plus(el((0, 1.12, -0.70), (0.24, 0.16, 0.18)), 0.14)
    g = g.tr((0, 0.12, 0))
    z.kosc("Tulow", "", (0, 0.55, 0.15))
    t = el((0, 0.54, 0.16), (0.50, 0.42, 0.60)).plus(el((0, 0.62, -0.18), (0.44, 0.40, 0.34)), 0.2)

    def piers(P):
        return np.minimum(0.72 - 0.0 * P[:, 0] - 0.35 * np.abs(P[:, 0]) - 0.0 - np.maximum(0, 0.36 - P[:, 1]) * 9 - np.maximum(0, np.abs(P[:, 0]) - 0.24) * 6 - 0.3, -P[:, 2] - 0.25)
    z.daj("Tulow", bryla(t, 150, rud, [(piers, krem)], sym=True))
    # szalik
    zie, czz = "49A83C", "35872F"
    sz = obrecz(0.47, 0.15, 0.13, 0.98).tr((0, 0.90, -0.10), (6, 0, 0))
    z.daj("Tulow", bryla(sz, 130, zie, gest=50))
    k = klocek((0.125, 0.25, 0.055), 0.05).tr((-0.17, 0.62, -0.66), (-9, 0, -5))
    for a in (-0.085, 0, 0.085):
        k = k.plus(klocek((0.034, 0.06, 0.035), 0.03).tr((-0.195 + a, 0.35, -0.62), (-9, 0, -5)), 0.01)
    z.daj("Tulow", bryla(k, 80, zie, [(lambda P: 0.415 - P[:, 1], czz)], gest=44))
    z.daj("Tulow", bryla(el((-0.15, 0.89, -0.64), (0.165, 0.16, 0.11)), 40, "56B948", gest=20))
    z.kosc("Glowa", "Tulow", (0, 0.92, -0.08))

    def bialy(P):
        x = np.abs(P[:, 0])
        return np.minimum(1.25 + 0.09 * np.exp(-(x / 0.13) ** 2) + 0.13 * np.clip((x - 0.35) / 0.4, 0, 1) - P[:, 1], -P[:, 2] - 0.02)
    z.daj("Glowa", bryla(g, 264, rud, [(bialy, krem)], sym=True))
    oczy(z, g, 0.31, 1.42)
    poliki(z, g, 0.52, 1.24)
    z.daj("Glowa", latka(g, g.przod(0, 1.32), 0.085, 0.058, "3A1E2E", 0.0, 10, ((0.6, 0.030), (1.0, -0.004)), 0.045))
    usmiech(z, g, 1.21, 0.10)
    for q, n in ((-1, "L"), (1, "P")):
        p, M = np.array((q * 0.39, 1.70, -0.16)), obrot(6, 0, -q * 14)
        u = obroc(kap((0, 0, 0), (0, 0.56, 0), 0.30, 0.055).tr(s=(1, 1, 0.5)), p, M)

        def srodek(P, M=M, p=p):
            L = (P - p) @ M
            return np.minimum(0.19 - np.abs(L[:, 0]) - 0.38 * L[:, 1], -L[:, 2] - 0.02)

        def czub(P, M=M, p=p):
            return ((P - p) @ M)[:, 1] - 0.24 + 0.35 * np.abs(((P - p) @ M)[:, 0])
        z.kosc("Ucho" + n, "Glowa", (q * 0.38, 1.76, -0.16))
        z.daj("Ucho" + n, bryla(u, 96, rud, [(czub, braz), (srodek, "FFE3CC")], gest=36))
    nogi(z, 0.28, -0.26, 0.46, 0.175, 0.34, rud, [(lambda P: 0.21 - P[:, 1], braz)], 46)
    ogon_puszysty(z, [(0, 0.55, 0.62), (-0.20, 0.52, 0.98), (-0.42, 0.85, 1.20), (-0.52, 1.28, 1.16), (-0.56, 1.62, 0.98)], (0.11, 0.25, 0.31, 0.25, 0.04), rud, krem, 1.12, 110)
    return z


# ---------------------------------------------------------------- 4. Golden Stag
def jelen():
    z = B.Zwierz("jelen", 2.85, "B07A4A", 0.34)
    krem, jas, braz, zlo = "F2D7A4", "FFF0D0", "6E4632", "F7B733"
    g = el((0, 1.36, -0.24), (0.60, 0.52, 0.54)).plus(el((0, 1.21, -0.28), (0.63, 0.37, 0.56)), 0.2).plus(el((0, 1.14, -0.76), (0.20, 0.15, 0.14)), 0.12)
    t = el((0, 0.66, 0.16), (0.44, 0.37, 0.58)).plus(el((0, 0.76, -0.16), (0.36, 0.36, 0.32)), 0.18)
    z.kosc("Tulow", "", (0, 0.66, 0.15))
    z.daj("Tulow", bryla(t, 150, krem, [(lambda P: 0.20 - np.hypot(P[:, 0], (P[:, 1] - 0.62) * 0.7) - 8 * np.maximum(0, P[:, 2] + 0.25), jas)], sym=True))
    for q in (-1, 1):
        for y, x, r in ((0.72, -0.12, 0.135), (0.76, 0.42, 0.115)):
            c = t.traf((q * 3, y, x), (-q, 0, 0))
            for i in range(4):
                a = math.radians(45 + 90 * i)
                z.daj("Tulow", latka(t, c + [0, r * 0.72 * math.sin(a), r * 0.72 * math.cos(a)], r * 0.62, r * 0.66, "55B53F", 0.010, 7, kat=math.degrees(a) - 90 if q > 0 else 90 - math.degrees(a), ksztalt=lambda f: 1.0))
    z.kosc("Glowa", "Tulow", (0, 0.98, -0.12))
    z.daj("Glowa", bryla(g, 280, krem, [(elipsa(0, 1.18, 0.50, 0.38), jas)], sym=True))
    oczy(z, g, 0.31, 1.32, 0.10, 0.135)
    poliki(z, g, 0.48, 1.13)
    z.daj("Glowa", latka(g, g.przod(0, 1.215), 0.085, 0.06, "5B3328", 0.0, 10, ((0.6, 0.030), (1.0, -0.004)), 0.045))
    usmiech(z, g, 1.10, 0.085)
    for x, y, rx, ry in ((0.0, 1.76, 0.055, 0.075), (0.14, 1.70, 0.045, 0.06), (-0.14, 1.70, 0.045, 0.06)):
        z.daj("Glowa", latka(g, g.traf((x, y + 0.8, -3), (0, -0.28, 1)), rx, ry, "FFF9E8", 0.008, 8))
    for q, n in ((-1, "L"), (1, "P")):
        p, M = np.array((q * 0.50, 1.52, -0.16)), obrot(0, q * 18, q * 14)
        u = obroc(kap((0, 0, 0), (q * 0.30, 0, 0), 0.13, 0.19).plus(kap((q * 0.30, 0, 0), (q * 0.60, 0.02, 0), 0.19, 0.04), 0.05).tr(s=(1, 1.1, 0.5)), p, M)

        def srodek(P, M=M, p=p, q=q):
            L = (P - p) @ M
            return np.minimum(1 - np.hypot((L[:, 0] * q - 0.31) / 0.22, L[:, 1] / 0.125), -L[:, 2] * 9) * 0.1
        z.kosc("Ucho" + n, "Glowa", p)
        z.daj("Ucho" + n, bryla(u, 84, krem, [(srodek, "F9A9A4")], gest=34))
        rog = lancuch(luk([(q * 0.24, 1.78, -0.22), (q * 0.36, 2.02, -0.20), (q * 0.35, 2.26, -0.18), (q * 0.44, 2.52, -0.16)], 6), (0.085, 0.080, 0.074, 0.068, 0.060, 0.050), 0.02)
        rog = rog.plus(kap((q * 0.36, 2.04, -0.20), (q * 0.60, 2.24, -0.18), 0.065, 0.048), 0.03).plus(kap((q * 0.36, 2.28, -0.18), (q * 0.22, 2.42, -0.20), 0.055, 0.042), 0.03)
        z.daj("Glowa", bryla(rog, 96, zlo, gest=50))
        for c, a, r in (((q * 0.62, 2.10, -0.24), -q * 70, 0.17), ((q * 0.18, 2.22, -0.24), q * 60, 0.16), ((q * 0.60, 2.44, -0.22), -q * 40, 0.16)):
            z.daj("Glowa", bryla(kap((0, -0.7 * r, 0), (0, 0.9 * r, 0), 0.52 * r, 0.12 * r).tr(s=(1, 1, 0.5)).tr(c, (0, 0, a)), 20, "4FAF3C", gest=18, wygladz=1))
    nogi(z, 0.24, -0.20, 0.50, 0.15, 0.44, krem, [(lambda P: 0.14 - P[:, 1], braz)], 44, stopa=1.05)
    z.kosc("Ogon", "Tulow", (0, 0.84, 0.66))
    z.daj("Ogon", bryla(kap((0, 0.86, 0.70), (0, 1.12, 0.90), 0.12, 0.05), 40, jas, gest=20))
    return z


# ---------------------------------------------------------------- 5. Cactus Hedgehog
def jez():
    z = B.Zwierz("jez", 2.10, "1D5A5A", 0.40)
    cie, jas = "2F8544", "8FD34F"
    sk = el((0, 0.98, 0.24), (0.88, 0.82, 0.78))
    br = el((0, 0.66, -0.36), (0.63, 0.52, 0.48))
    z.kosc("Tulow", "", (0, 0.60, 0.10))
    z.daj("Tulow", bryla(sk, 200, cie, sym=True), bryla(br, 130, jas, sym=True))
    V, T, N = [], [], []
    for i, d in enumerate(fib(100)):
        if d[1] < -0.62 or (d @ np.array([0, -0.22, -1]) / 1.024) > 0.60:
            continue
        p = sk.traf(np.array([0, 0.98, 0.24]) + d * 3, -d)
        n = sk.grad(p[None])[0]
        n = n + np.array([0, 0.30, 0.22])
        n /= np.linalg.norm(n)
        x = np.cross(n, [0.3, 1, 0.2])
        x /= np.linalg.norm(x)
        y = np.cross(n, x)
        b = len(V)
        for a in range(4):
            r = x * math.cos(a * math.pi / 2 + i) + y * math.sin(a * math.pi / 2 + i)
            V.append(p + r * 0.155 - n * 0.03)
            N.append((r + n * 0.5) / np.linalg.norm(r + n * 0.5))
        V.append(p + n * 0.145)
        N.append(n)
        T += [(b + a, b + (a + 1) % 4, b + 4) for a in range(4)]
    V, T, N = np.array(V), np.array(T), np.array(N)
    if (np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) * N[T[:, 2]]).sum() < 0:
        T = T[:, ::-1]
    k = surowa(V, T, cie, N)
    k.barwy = [np.array([hexy("2F8544"), hexy("2F8544"), hexy("2F8544"), hexy("2F8544"), hexy("5DB552")] * (len(V) // 5))]
    z.daj("Tulow", k)
    # kwiat na głowie
    p, M = np.array((-0.50, 1.78, -0.26)), obrot(0, 18, 0) @ obrot(24, 0, 0)
    kw = None
    for i in range(5):
        a = math.radians(90 + 72 * i)
        e = kap((0.07 * math.cos(a), 0.07 * math.sin(a), 0), (0.23 * math.cos(a), 0.23 * math.sin(a), 0), 0.08, 0.135).tr(s=(1, 1, 0.55))
        kw = kw.plus(e, 0.015) if kw else e
    z.daj("Tulow", bryla(obroc(kw, p, M), 170, "FF7DB4", gest=40))
    z.daj("Tulow", bryla(obroc(el((0, 0, -0.06), (0.10, 0.10, 0.055)), p, M), 28, "FFC93A", gest=16))
    z.kosc("Glowa", "Tulow", (0, 0.86, -0.20))
    g = el((0, 1.12, -0.44), (0.60, 0.47, 0.46)).plus(el((0, 1.00, -0.48), (0.62, 0.34, 0.44)), 0.15)
    z.daj("Glowa", bryla(g, 200, jas, sym=True))
    for q in (-1, 1):
        u = el((q * 0.45, 1.50, -0.50), (0.16, 0.16, 0.10))
        z.daj("Glowa", bryla(u, 44, jas, [(elipsa(q * 0.45, 1.50, 0.10, 0.10), "F59AA0")], gest=20))
    oczy(z, g, 0.29, 1.17, 0.095, 0.125)
    poliki(z, g, 0.44, 1.00)
    z.daj("Glowa", latka(g, g.przod(0, 1.09), 0.075, 0.052, "5B3328", 0.0, 10, ((0.6, 0.030), (1.0, -0.004)), 0.045))
    usmiech(z, g, 1.00, 0.08)
    for q, n in ((-1, "L"), (1, "P")):
        z.kosc("Reka" + n, "Tulow", (q * 0.50, 0.78, -0.66))
        z.daj("Reka" + n, bryla(kap((q * 0.50, 0.76, -0.64), (q * 0.32, 0.66, -0.84), 0.095, 0.085), 34, "82C945", gest=18))
    nogi(z, 0.32, -0.40, 0.44, 0.165, 0.26, jas, (), 46)
    return z


# ---------------------------------------------------------------- 6. Dune Fennec
def fenek():
    z = B.Zwierz("fenek", 2.60, "A8643C", 0.36)
    pia, jas, braz = "F0BE80", "FFE9C6", "8A5230"
    g = el((0, 1.14, -0.20), (0.60, 0.47, 0.52)).plus(el((0, 1.01, -0.24), (0.63, 0.33, 0.53)), 0.2)
    for q in (-1, 1):
        g = g.plus(kap((q * 0.46, 1.00, -0.24), (q * 0.76, 0.91, -0.18), 0.18, 0.035), 0.12)
    g = g.plus(el((0, 0.98, -0.70), (0.17, 0.12, 0.13)), 0.12)
    t = el((0, 0.50, 0.14), (0.42, 0.35, 0.52)).plus(el((0, 0.58, -0.16), (0.37, 0.35, 0.30)), 0.18)

    def piers(P):
        return np.minimum(P[:, 1] - 0.50 - 0.09 * np.abs(((P[:, 0] + 0.08) * 12.5) % 2 - 1), -P[:, 2] - 0.12)
    z.kosc("Tulow", "", (0, 0.50, 0.14))
    z.daj("Tulow", bryla(t, 170, pia, [(piers, "FFF6E4")], sym=True))
    z.kosc("Glowa", "Tulow", (0, 0.78, -0.10))

    def twarz(P):
        x = np.abs(P[:, 0])
        return np.minimum(1.03 + 0.34 * np.exp(-((x - 0.27) / 0.17) ** 2) + 0.10 * np.clip((x - 0.4) / 0.3, 0, 1) - P[:, 1], -P[:, 2] - 0.05)
    z.daj("Glowa", bryla(g, 290, pia, [(twarz, jas)], sym=True))
    oczy(z, g, 0.29, 1.12, 0.12, 0.145, "3A1A1C", "D07A34")
    for q in (-1, 1):
        z.daj("Oczy", kreska(g, [g.przod(q * x, y) for x, y in ((0.175, 1.175), (0.215, 1.235), (0.29, 1.262), (0.365, 1.235), (0.405, 1.185), (0.475, 1.225))], 0.05, OKO, 0.03, konce=0.25))
    poliki(z, g, 0.45, 0.955)
    z.daj("Glowa", latka(g, g.przod(0, 1.035), 0.068, 0.048, "4A2424", 0.0, 10, ((0.6, 0.026), (1.0, -0.004)), 0.040))
    usmiech(z, g, 0.95, 0.075)
    for q, n in ((-1, "L"), (1, "P")):
        p, M = np.array((q * 0.36, 1.42, -0.12)), obrot(4, 0, -q * 27)
        ks = kap((0, 0.10, 0), (0, 0.46, 0), 0.24, 0.36).plus(kap((0, 0.46, 0), (0, 1.08, 0), 0.36, 0.06), 0.05).tr(s=(1, 1, 0.36))
        u = obroc(ks, p, M)

        def srodek(P, M=M, p=p):
            L = (P - p) @ M
            y = L[:, 1]
            return np.minimum(np.where(y < 0.46, 0.13 + 0.27 * y, 0.254 - 0.39 * (y - 0.46)) - np.abs(L[:, 0]), -L[:, 2] - 0.01)
        def puch(P, M=M, p=p, q=q):
            L = (P - p) @ M
            return np.minimum(srodek(P), 0.42 + q * 0.45 * L[:, 0] - 0.11 * np.abs((L[:, 0] * 9 + 10) % 2 - 1) - L[:, 1])
        z.kosc("Ucho" + n, "Glowa", (q * 0.36, 1.46, -0.12))
        z.daj("Ucho" + n, bryla(u, 160, pia, [(srodek, "F19C92"), (puch, "FFF6E8")], gest=44))
    nogi(z, 0.23, -0.22, 0.42, 0.145, 0.34, pia, (), 56)
    ogon_puszysty(z, [(0, 0.50, 0.55), (-0.18, 0.46, 0.86), (-0.40, 0.72, 1.06), (-0.50, 1.06, 1.02), (-0.56, 1.36, 0.88)], (0.09, 0.19, 0.25, 0.21, 0.04), pia, braz, 0.96, 140)
    return z


# ---------------------------------------------------------------- 7. Golden Scarab
def skarabeusz():
    z = B.Zwierz("skarabeusz", 1.95, "123E78", 0.45)
    mor, cie, zlo = "1FBBA6", "149A90", "F7B530"
    g = el((0, 0.74, -0.50), (0.72, 0.60, 0.56))
    p = el((0, 0.88, 0.36), (0.90, 0.82, 0.90))
    z.kosc("Tulow", "", (0, 0.70, 0.30))

    def cialo(P):
        return p.f(P)
    gora = p.iloczyn(lambda P: 0.42 - P[:, 1], 0.05)
    z.daj("Tulow", bryla(gora, 280, mor, [(lambda P: 0.022 - np.abs(P[:, 0]) - 9 * np.maximum(0, 0.6 - P[:, 1]), "0E6F74")], sym=True))
    lu = [p.traf((3 * math.cos(f), 0.45 + 3 * math.sin(f), -0.16 + 0.10 * math.sin(f)), (-math.cos(f), -math.sin(f), 0)) for f in np.linspace(0, math.pi, 17)]
    z.daj("Tulow", pas(p, lu, 0.19, 0.06, zlo))
    lu = [p.traf((3 * math.cos(f), 0.46, 0.30 + 3 * math.sin(f)), (-math.cos(f), 0, -math.sin(f))) for f in np.linspace(-0.62, math.pi + 0.62, 21)]
    z.daj("Tulow", pas(p, lu, 0.17, 0.06, zlo))
    z.daj("Tulow", bryla(el((0, 0.42, 0.30), (0.70, 0.24, 0.72)), 70, "7D4A30", gest=26))
    z.daj("Tulow", latka(p, p.traf((-0.62, 1.9, -0.1), (0.25, -1, 0.35)), 0.20, 0.085, "B8F5E6", 0.010, 10, kat=-28))
    z.kosc("Glowa", "Tulow", (0, 0.74, -0.16))
    z.daj("Glowa", bryla(g, 270, mor, sym=True))
    oczy(z, g, 0.33, 0.77, 0.10, 0.14)
    poliki(z, g, 0.53, 0.60)
    z.daj("Glowa", kreska(g, [g.przod(x, y) for x, y in ((-0.10, 0.635), (-0.05, 0.60), (0, 0.588), (0.05, 0.60), (0.10, 0.635))], 0.028, LINIA, 0.010))
    z.daj("Glowa", latka(g, g.przod(0.14, 1.16), 0.17, 0.075, "B8F5E6", 0.010, 10, kat=8), latka(g, g.przod(-0.16, 1.15), 0.055, 0.045, "B8F5E6", 0.010, 8))
    for q, n in ((-1, "L"), (1, "P")):
        r = lancuch(luk([(q * 0.36, 1.18, -0.50), (q * 0.56, 1.40, -0.52), (q * 0.60, 1.66, -0.54), (q * 0.46, 1.92, -0.56)], 6), (0.13, 0.125, 0.115, 0.10, 0.075, 0.035), 0.03)
        r = r.plus(kap((q * 0.58, 1.58, -0.54), (q * 0.37, 1.72, -0.58), 0.09, 0.035), 0.05).plus(kap((q * 0.58, 1.66, -0.54), (q * 0.68, 1.88, -0.54), 0.08, 0.03), 0.04)
        z.kosc("Ucho" + n, "Glowa", (q * 0.38, 1.20, -0.50))
        z.daj("Ucho" + n, bryla(r, 130, zlo, gest=46))
        for i, (a, b) in enumerate(((-0.30, -0.42), (0.28, 0.30), (0.80, 1.00))):
            k = "Noga%s%d" % (n, i + 1)
            z.kosc(k, "Tulow", (q * 0.52, 0.42, a))
            s = kap((q * 0.52, 0.42, a), (q * 0.76, 0.26, (a + b) / 2), 0.10, 0.13).plus(kap((q * 0.76, 0.26, (a + b) / 2), (q * 0.82, 0.10, b), 0.13, 0.10), 0.03)
            z.daj(k, bryla(s.iloczyn(PODLOGA, 0.03), 46, cie, gest=24))
    return z


# ---------------------------------------------------------------- 8. Little Sphinx
def sfinks():
    z = B.Zwierz("sfinks", 2.30, "8A4A3A", 0.36)
    pia, jas, nieb, zlo = "E5A95C", "FFD9A0", "3E6FD0", "FFBE3C"
    g = el((0, 1.22, -0.36), (0.55, 0.47, 0.44)).plus(el((0, 1.09, -0.40), (0.57, 0.33, 0.44)), 0.18).plus(el((0, 1.03, -0.80), (0.20, 0.13, 0.10)), 0.10)
    t = el((0, 0.56, 0.24), (0.46, 0.38, 0.62)).plus(el((0, 0.64, -0.14), (0.42, 0.40, 0.34)), 0.2)
    z.kosc("Tulow", "", (0, 0.56, 0.20))
    z.daj("Tulow", bryla(t, 180, pia, [(elipsa(0, 0.50, 0.24, 0.24), jas)], sym=True))
    z.kosc("Glowa", "Tulow", (0, 0.92, -0.10))
    z.daj("Glowa", bryla(g, 230, pia, sym=True))
    oczy(z, g, 0.28, 1.24, 0.092, 0.125)
    poliki(z, g, 0.42, 1.06)
    z.daj("Glowa", latka(g, g.przod(0, 1.115), 0.09, 0.058, "7A3F2A", 0.0, 10, ((0.6, 0.030), (1.0, -0.004)), 0.045))
    usmiech(z, g, 1.00, 0.085)
    # chusta: kopuła i dwa płaty, pasy rozchodzą się promieniście od twarzy
    ch = el((0, 1.28, -0.06), (0.84, 0.74, 0.62))
    for q in (-1, 1):
        ch = ch.plus(klocek((0.21, 0.46, 0.15), 0.12).tr((q * 0.66, 0.96, -0.34), (6, q * 22, q * 7)), 0.14)

    O, V, N, C, T = np.array((0, 1.10, -0.10)), [], [], [], []
    TH = [math.radians(q) for q in (50, 60, 72, 92, 118, 150, 176)]
    ile = 25
    for i in range(ile):
        kol, b0 = hexy(nieb if i % 2 else zlo), len(V)
        for a in (i / ile, (i + 1) / ile):
            a = math.radians(-64 + 308 * a)
            for th in TH:
                d = np.array((math.sin(th) * math.cos(a), math.sin(th) * math.sin(a), -math.cos(th)))
                V.append(ch.traf(O + d * 3, -d))
                C.append(kol)
        for q in range(len(TH) - 1):
            a, m = b0 + q, len(TH)
            T += [(a, a + 1, a + m), (a + 1, a + m + 1, a + m)]
    V, T = np.array(V), np.array(T)
    N = ch.grad(V)
    if (np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) * N[T[:, 0]]).sum() < 0:
        T = T[:, ::-1]
    k = surowa(V, T, zlo, N)
    k.barwy = [np.array(C)]
    z.daj("Glowa", k)
    op = [O + np.array((math.sin(TH[0]) * math.cos(a), math.sin(TH[0]) * math.sin(a), -math.cos(TH[0]))) * 0.72 for a in np.radians(np.linspace(20, 160, 13))]
    z.daj("Glowa", pas(ch, op, 0.13, 0.05, "FFCB4A"))
    ko = lancuch([(0, 1.68, -0.60), (0, 1.80, -0.70), (0, 1.93, -0.68), (0, 1.97, -0.56)], (0.075, 0.075, 0.085, 0.06), 0.03)
    z.daj("Glowa", bryla(ko, 56, "FFCB4A", gest=30))
    z.daj("Glowa", bryla(klocek((0.085, 0.15, 0.07), 0.05).tr((0, 0.74, -0.72), (10, 0, 0)), 44, nieb, [(lambda P: 0.02 - np.abs((P[:, 1] * 9) % 1 - 0.5) * 0.111, zlo)], gest=26))
    for q in (-1, 1):
        u = el((q * 0.47, 1.56, -0.60), (0.155, 0.155, 0.10))
        z.daj("Glowa", bryla(u, 46, pia, [(elipsa(q * 0.47, 1.555, 0.095, 0.095), "F2A08C")], gest=20))
    nogi(z, 0.27, -0.28, 0.58, 0.17, 0.34, pia, (), 54, stopa=1.2)
    og = luk([(0, 0.62, 0.80), (-0.10, 0.56, 1.10), (-0.24, 0.78, 1.32), (-0.30, 1.10, 1.28)], 7)
    z.kosc("Ogon", "Tulow", (0, 0.62, 0.78))
    z.daj("Ogon", bryla(lancuch(og, [0.06] * 7, 0.01), 60, pia, gest=40))
    z.daj("Ogon", bryla(kap((-0.30, 1.12, 1.28), (-0.26, 1.44, 1.16), 0.13, 0.035), 40, "7A432C", gest=20))
    return z


# ---------------------------------------------------------------- 9. Gummy Bear
def mis():
    z = B.Zwierz("mis", 2.15, "8E0A3E", 0.30)

    def zel(P, N):  # żelek: brzegi i spód świecą na różowo, środek jest głębszy
        x = np.clip(1 - np.abs(N[:, 2]) * 1.15, 0, 1)[:, None]
        return mix(hexy("E32237"), hexy("FF6285"), x * 0.85)
    g = el((0, 1.48, -0.04), (0.62, 0.53, 0.50)).plus(el((0, 1.36, -0.06), (0.64, 0.38, 0.50)), 0.15)
    for q in (-1, 1):
        g = g.plus(el((q * 0.47, 1.90, 0.0), (0.22, 0.22, 0.15)), 0.06)
    t = el((0, 0.76, 0.02), (0.57, 0.58, 0.46)).plus(el((0, 0.56, 0.0), (0.58, 0.40, 0.46)), 0.15)
    z.kosc("Tulow", "", (0, 0.55, 0))
    z.daj("Tulow", bryla(t, 230, zel, sym=True))
    z.kosc("Glowa", "Tulow", (0, 1.08, 0))

    def ucho(P):
        return np.maximum(elipsa(-0.47, 1.90, 0.12, 0.12)(P), elipsa(0.47, 1.90, 0.12, 0.12)(P))
    z.daj("Glowa", bryla(g, 420, zel, [(ucho, "FF8FA2")], sym=True, gest=52))
    m = el((0, 1.35, -0.50), (0.24, 0.18, 0.13))
    z.daj("Glowa", bryla(m, 70, "F75068", gest=24))
    oczy(z, g, 0.30, 1.52, 0.092, 0.12, "4A0820", "9A2040")
    z.daj("Glowa", latka(m, m.przod(0, 1.43), 0.085, 0.055, "6A0E28", 0.0, 10, ((0.6, 0.030), (1.0, -0.004)), 0.045))
    usmiech(z, m, 1.315, 0.085, barwa="6A0E28", nos=1.40)
    bl = "FFD0D8"
    z.daj("Glowa", latka(g, g.przod(0.20, 1.86), 0.15, 0.05, bl, 0.010, 10, kat=-14), latka(g, g.przod(0.42, 1.74), 0.045, 0.045, bl, 0.010, 7))
    z.daj("Tulow", latka(t, t.przod(0.27, 0.86), 0.055, 0.15, bl, 0.010, 9, kat=-14), latka(t, t.przod(0.33, 0.62), 0.04, 0.05, bl, 0.010, 7))
    for q, n in ((-1, "L"), (1, "P")):
        s = kap((q * 0.50, 0.96, -0.10), (q * 0.56, 0.74, -0.44), 0.165, 0.185)
        z.kosc("Reka" + n, "Tulow", (q * 0.50, 0.98, -0.10))
        z.daj("Reka" + n, bryla(s, 80, zel, gest=24), latka(s, (q * 0.53, 0.80, -0.64), 0.09, 0.075, "FF93A6", 0.008, 9))
        s = kap((q * 0.29, 0.34, -0.02), (q * 0.31, 0.20, -0.08), 0.25, 0.235).iloczyn(PODLOGA, 0.08)
        z.kosc("Noga%s1" % n, "Tulow", (q * 0.29, 0.40, 0))
        z.daj("Noga%s1" % n, bryla(s, 90, zel, gest=26), latka(s, s.przod(q * 0.36, 0.26), 0.05, 0.08, bl, 0.010, 8))
    return z


# ---------------------------------------------------------------- 10. Cupcake Hamster
def chomik():
    z = B.Zwierz("chomik", 2.30, "8A3A5A", 0.34)
    z.kosc("Tulow", "", (0, 0.30, 0))
    pasy = ["5AA8F0", "FF7FB0", "7ED957", "FFC845", "9B7BEA", "FF9A4A", "55D0C0"]
    V, N, C, T = [], [], [], []
    n = 21
    for i in range(n):  # papilotka: wypukłe, kolorowe pasy
        kol, b = hexy(pasy[i % 7]), len(V)
        for j, (y, r, c) in enumerate(((0.0, 0.58, 0.86), (0.38, 0.71, 1.0), (0.77, 0.84, 1.0))):
            for u in (0, 0.5, 1):
                f = (i + u) / n * 2 * math.pi
                rr = r + (0.035 if u == 0.5 else -0.012)
                V.append((math.cos(f) * rr, y + 0, math.sin(f) * rr))
                q = f + (u - 0.5) * 0.7
                N.append((math.cos(q), -0.25, math.sin(q)))
                C.append(kol * c)
        for j in range(2):
            for u in range(2):
                a = b + j * 3 + u
                T += [(a, a + 3, a + 1), (a + 1, a + 3, a + 4)]
    V, N, T = np.array(V), np.array(N), np.array(T)
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    if (np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) * N[T[:, 0]]).sum() < 0:
        T = T[:, ::-1]
    p = surowa(V, T, "FFFFFF", N)
    p.barwy = [np.array(C)]
    z.daj("Tulow", p)
    c = el((0, 0.84, 0), (0.95, 0.22, 0.95)).plus(el((0, 0.96, 0), (0.80, 0.22, 0.80)), 0.1)
    z.daj("Tulow", bryla(c, 170, "DD8A3E", gest=44))
    for i in range(11):
        f = i / 11 * 2 * math.pi + 0.3 * math.sin(i * 5)
        q = c.traf((math.cos(f) * 0.80, 3, math.sin(f) * 0.80), (0, -1, 0))
        z.daj("Tulow", latka(c, q, 0.022, 0.065, ["FF8FC0", "7FD0FF", "FFF0C0", "A6E77A"][i % 4], 0.012, 6, kat=i * 67))
    z.kosc("Glowa", "Tulow", (0, 0.92, -0.06))
    rud, krem = "EE9D48", "FFF7EC"
    g = el((0, 1.430, -0.10), (0.62, 0.48, 0.54)).plus(el((0, 1.290, -0.16), (0.72, 0.36, 0.56)), 0.2)

    def bialy(P):
        x = np.abs(P[:, 0])
        return np.minimum(1.270 + 0.15 * np.exp(-(x / 0.12) ** 2) + 0.06 * np.clip((x - 0.4) / 0.3, 0, 1) - P[:, 1], -P[:, 2] - 0.03)
    z.daj("Glowa", bryla(g, 300, rud, [(bialy, krem)], sym=True))
    oczy(z, g, 0.29, 1.450, 0.095, 0.125)
    poliki(z, g, 0.50, 1.260)
    for q in (-1, 1):
        z.daj("Glowa", latka(g, g.przod(q * 0.11, 1.730), 0.035, 0.09, "B8682C", 0.010, 7, kat=q * 10))
    z.daj("Glowa", latka(g, g.przod(0, 1.355), 0.05, 0.036, "F47C93", 0.0, 8, ((1.0, 0.0),), 0.03))
    usmiech(z, g, 1.295, 0.08)
    z.daj("Glowa", latka(g, g.przod(0, 1.232), 0.042, 0.036, "E8506A", 0.008, 8))
    for q, n_ in ((-1, "L"), (1, "P")):
        u = el((q * 0.50, 1.770, -0.06), (0.17, 0.18, 0.10))
        z.kosc("Ucho" + n_, "Glowa", (q * 0.46, 1.670, -0.06))
        z.daj("Ucho" + n_, bryla(u, 50, rud, [(elipsa(q * 0.50, 1.770, 0.105, 0.115), "FFA6A4")], gest=22))
        z.kosc("Reka" + n_, "Tulow", (q * 0.28, 1.00, -0.52))
        l = el((q * 0.30, 1.06, -0.68), (0.135, 0.115, 0.15))
        z.daj("Reka" + n_, bryla(l, 36, "FFD9C4", gest=18))
    k = el((0, 1.92, -0.08), (0.38, 0.14, 0.36)).plus(el((0, 2.04, -0.08), (0.25, 0.12, 0.24)), 0.04)

    def krem_(P, N):
        f = np.arctan2(P[:, 2] + 0.08, P[:, 0]) * 3 + P[:, 1] * 16
        a = (0.5 + 0.5 * np.sin(f))[:, None]
        b = (0.5 + 0.5 * np.sin(f + 2.1))[:, None]
        return mix(mix(hexy("FFF8EE"), hexy("FFB6D6"), a), hexy("A9E2FF"), b * b)
    z.daj("Glowa", bryla(k, 110, krem_, gest=30))
    w = el((0, 2.24, -0.08), (0.175, 0.17, 0.175))
    z.daj("Glowa", bryla(w, 70, "D81E44", gest=22), latka(w, w.przod(0.06, 2.30), 0.04, 0.03, "FFC0CC", 0.008, 7))
    z.daj("Glowa", bryla(lancuch([(0, 2.39, -0.08), (0.03, 2.50, -0.08), (0.13, 2.60, -0.10)], (0.028, 0.028, 0.035), 0.01), 24, "7A4A2C", gest=26, wygladz=1))
    return z


# ---------------------------------------------------------------- 11. Cotton Sheep
def owca():
    z = B.Zwierz("owca", 2.10, "7A6AD8", 0.30)

    def klab(sr, r, n, rk, k, warunek=lambda d: True):
        s = el(sr, r)
        for i, d in enumerate(fib(n)):
            if warunek(d):
                s = s.plus(el(np.array(sr) + d * np.array(r) * 0.86, rk * (0.9 + 0.2 * math.sin(i * 2.4))), k)
        return s

    def wata(rdzen, gr):
        def f(P, N):
            a = np.sin(P[:, 0] * 4.6 + P[:, 1] * 2.6 + 0.2) + np.sin(P[:, 1] * 4.6 - P[:, 2] * 3.2 + 1.0) + 0.8 * np.sin(P[:, 0] * 2.4 - P[:, 2] * 4.8 + P[:, 1])
            x = np.clip(0.5 + a * 0.75, 0, 1)
            x = (x * x * (3 - 2 * x))[:, None]
            gl = np.clip(1 - rdzen.f(P) / gr, 0, 1)[:, None] ** 1.5  # zagłębienia między kłębkami są ciemniejsze
            return mix(mix(hexy("8CCBFA"), hexy("FF9FD6"), x), mix(hexy("6C93E4"), hexy("CE74D0"), x), gl * 0.75)
        return f
    r0, r1 = (0, 0.98, 0.16), (0.76, 0.68, 0.74)
    w = klab(r0, r1, 24, 0.31, 0.03, lambda d: True)
    z.kosc("Tulow", "", (0, 0.80, 0.18))
    z.daj("Tulow", bryla(w, 620, wata(el(r0, r1), 0.24), gest=64, wygladz=1))
    z.kosc("Glowa", "Tulow", (0, 1.10, -0.30))
    g = el((0, 1.18, -0.62), (0.42, 0.42, 0.32)).plus(el((0, 1.07, -0.63), (0.43, 0.30, 0.32)), 0.15)
    z.daj("Glowa", bryla(g, 170, "FBC9B8", sym=True))
    oczy(z, g, 0.22, 1.18, 0.080, 0.11)
    poliki(z, g, 0.33, 1.02, 0.085, 0.055)
    usmiech(z, g, 1.00, 0.075, nos=1.045)
    cz = None
    for x, y, zz, r in ((0, 1.64, -0.70, 0.25), (-0.27, 1.56, -0.66, 0.22), (0.27, 1.56, -0.66, 0.22), (-0.45, 1.34, -0.56, 0.19), (0.45, 1.34, -0.56, 0.19), (0.13, 1.78, -0.44, 0.22), (-0.14, 1.76, -0.44, 0.22)):
        e = el((x, y, zz), (r, r * 0.92, r))
        cz = cz.plus(e, 0.05) if cz else e
    z.daj("Glowa", bryla(cz, 230, wata(el((0, 1.50, -0.48), (0.50, 0.38, 0.22)), 0.13), gest=46, wygladz=1))
    for q, n in ((-1, "L"), (1, "P")):
        p, M = np.array((q * 0.44, 1.36, -0.66)), obrot(0, q * 12, -q * 14)
        u = obroc(kap((0, 0, 0), (q * 0.26, 0, 0), 0.085, 0.115).plus(kap((q * 0.26, 0, 0), (q * 0.42, 0, 0), 0.115, 0.04), 0.03).tr(s=(1, 1, 0.6)), p, M)

        def srodek(P, M=M, p=p, q=q):
            L = (P - p) @ M
            return np.minimum(1 - np.hypot((L[:, 0] * q - 0.25) / 0.14, L[:, 1] / 0.065), -L[:, 2] * 9) * 0.07
        z.kosc("Ucho" + n, "Glowa", p)
        z.daj("Ucho" + n, bryla(u, 56, "FBC9B8", [(srodek, "F593A0")], gest=28))
    nogi(z, 0.30, -0.24, 0.52, 0.125, 0.36, "F3A8A4", [(lambda P: 0.09 - P[:, 1], "D98288")], 40)
    return z


# ---------------------------------------------------------------- 12. Rainbow Dragon
def smoczek():
    z = B.Zwierz("smoczek", 2.45, "6A4AC0", 0.26)
    TE = [(0.0, "FF9CC4"), (0.20, "FFB994"), (0.38, "FFE57C"), (0.56, "9BE9B4"), (0.74, "86C8FB"), (0.90, "B79BF2"), (1.0, "A583EA")]

    def tecza(u):
        u = np.clip(u, 0, 1)
        return np.stack([np.interp(u, [a for a, _ in TE], [hexy(b)[i] for _, b in TE]) for i in range(3)], 1)

    def tg(P, N):
        return tecza((1.98 - P[:, 1]) * 0.78 + (P[:, 2] + 0.35) * 0.42 + 0.06)

    def tc(P, N):
        return tecza(0.46 + (1.10 - P[:, 1]) * 0.30 + P[:, 2] * 0.36)
    g = el((0, 1.52, -0.10), (0.58, 0.50, 0.52)).plus(el((0, 1.38, -0.14), (0.60, 0.36, 0.50)), 0.15).plus(el((0, 1.31, -0.58), (0.42, 0.25, 0.31)), 0.16)
    t = el((0, 0.70, 0.06), (0.47, 0.50, 0.46)).plus(el((0, 0.52, 0.08), (0.50, 0.38, 0.48)), 0.15)
    og = luk([(0, 0.46, 0.36), (-0.08, 0.36, 0.76), (-0.26, 0.38, 1.12), (-0.44, 0.62, 1.34), (-0.50, 0.92, 1.36)], 8)
    ro = np.interp(np.linspace(0, 1, 8), (0, 0.3, 0.6, 1), (0.30, 0.25, 0.16, 0.03))
    z.kosc("Tulow", "", (0, 0.56, 0.05))
    krem = "FFEBB4"
    z.daj("Tulow", bryla(t, 170, tc, [(elipsa(0, 0.64, 0.31, 0.46), krem)], sym=True))
    for y in (0.42, 0.60, 0.78):
        z.daj("Tulow", kreska(t, [t.przod(x, y - 0.02 * math.cos(x * 5)) for x in (-0.25, -0.12, 0, 0.12, 0.25)], 0.022, "E8C27A", 0.008))
    z.kosc("Glowa", "Tulow", (0, 1.10, 0.0))
    z.daj("Glowa", bryla(g, 290, tg, sym=True))
    oczy(z, g, 0.32, 1.52, 0.10, 0.135)
    poliki(z, g, 0.47, 1.32, 0.10, 0.065)
    for q in (-1, 1):
        z.daj("Glowa", latka(g, g.przod(q * 0.09, 1.40), 0.022, 0.018, "4E7F9C", 0.008, 6))
    z.daj("Glowa", kreska(g, [g.przod(x, y) for x, y in ((-0.27, 1.27), (-0.17, 1.215), (0, 1.205), (0.17, 1.215), (0.27, 1.27))], 0.026, LINIA, 0.010, n=8))
    k = g.przod(0.17, 1.205)
    z.daj("Glowa", surowa([k + (-0.035, 0, -0.012), k + (0.035, 0.008, -0.012), k + (0, -0.065, -0.03)], [(0, 1, 2)], "FFFFFF", [(0, 0, -1)] * 3))

    z.daj("Glowa", rog_paski((0, 1.90, -0.36), (0, 2.46, -0.52), 0.155, 0.02, ("FF86A2", "FFF4F0"), 6, 8))
    for q in (-1, 1):
        z.daj("Glowa", rog_paski((q * 0.38, 1.82, 0.02), (q * 0.64, 2.20, 0.06), 0.145, 0.025, ("FFF4F0", "FF7A92"), 5, 7))

    def kolce(pkt, kier, r, h, barwa, kosc):
        for p, k in zip(pkt, kier):
            p, k = np.array(p, float), np.array(k, float)
            z.daj(kosc, bryla(kap(p, p + k * h, r, r * 0.25).tr(), 12, barwa, gest=12, wygladz=0))
    kolce([(0, 2.00, 0.02), (0, 1.86, 0.28), (0, 1.60, 0.42)], [(0, 1, 0.15), (0, 0.75, 0.65), (0, 0.3, 0.95)], 0.09, 0.15, "7FE0C4", "Glowa")
    for q, n in ((-1, "L"), (1, "P")):  # płetwiaste uszy
        p, M = np.array((q * 0.52, 1.50, 0.08)), obrot(0, q * 24, 0)
        u = None
        for f, l in ((38, 0.34), (6, 0.36), (-26, 0.28)):
            d = np.array((q * math.cos(math.radians(f)), math.sin(math.radians(f)), 0))
            e = kap((0, 0, 0), d * l, 0.10, 0.035)
            u = u.plus(e, 0.05) if u else e
        z.kosc("Ucho" + n, "Glowa", p)
        z.daj("Ucho" + n, bryla(obroc(u.tr(s=(1, 1, 0.5)), p, M), 50, "9EC4FA", gest=30))
        z.kosc("Reka" + n, "Tulow", (q * 0.40, 0.88, -0.14))
        z.daj("Reka" + n, bryla(kap((q * 0.42, 0.86, -0.14), (q * 0.45, 0.64, -0.40), 0.10, 0.095), 36, "9BE3CE", gest=20))
        s = kap((q * 0.27, 0.34, 0.0), (q * 0.29, 0.16, -0.08), 0.20, 0.185).iloczyn(PODLOGA, 0.06)
        z.kosc("Noga%s1" % n, "Tulow", (q * 0.27, 0.36, 0.02))
        z.daj("Noga%s1" % n, bryla(s, 54, "8FC6F8", gest=24))
        for x in (-0.09, 0, 0.09):
            z.daj("Noga%s1" % n, latka(s, s.przod(q * 0.29 + x, 0.075), 0.03, 0.04, "FFF6FF", 0.012, 6))
        # skrzydło: palczasta błona, dwie strony
        o = np.array((q * 0.20, 1.02, 0.42))
        pk = [(0, 0), (0.34, 0.52), (0.92, 0.66), (0.76, 0.40), (0.80, 0.16), (0.56, 0.12), (0.46, -0.10), (0.24, -0.04)]
        V, N, T = [], [], []
        for st in (1, -1):
            b0 = len(V)
            for i, (x, y) in enumerate(pk):
                V.append(o + np.array((q * x * 0.86, y * 0.9, x * 0.42 + st * (0.028 if i < 3 else 0.008))))
                N.append(np.array((-q * 0.40, 0.1, 0.9)) * st)
            for i in range(1, len(pk) - 1):
                T.append((b0, b0 + i, b0 + i + 1) if (q > 0) == (st < 0) else (b0, b0 + i + 1, b0 + i))
        V, T, N = np.array(V), np.array(T), np.array(N)
        for i, x in enumerate(T):
            if np.cross(V[x[1]] - V[x[0]], V[x[2]] - V[x[0]]) @ N[x[0]] < 0:
                T[i] = x[::-1]
        z.kosc("Skrz" + n, "Tulow", o)
        z.daj("Skrz" + n, surowa(V, T, "FF9FC2", N / np.linalg.norm(N, axis=1, keepdims=True)))
        po = lambda x, y: o + np.array((q * x * 0.86, y * 0.9, x * 0.42))
        z.daj("Skrz" + n, bryla(lancuch([po(0, 0), po(0.34, 0.53), po(0.93, 0.67)], (0.05, 0.05, 0.022), 0.02), 34, "B58CF0", gest=30))
        for x, y in ((0.76, 0.40), (0.56, 0.12)):
            z.daj("Skrz" + n, bryla(kap(po(0.34, 0.50), po(x, y), 0.03, 0.014), 12, "B58CF0", gest=26, wygladz=0))
    z.kosc("Ogon", "Tulow", (0, 0.46, 0.40))
    z.daj("Ogon", bryla(lancuch(og, ro, 0.05), 110, tc, gest=44))
    st = np.gradient(og, axis=0)
    gr = [np.cross(np.cross(s / np.linalg.norm(s), [0, 1, 0]), s / np.linalg.norm(s)) for s in st]
    ii = [1, 2, 3, 4, 5]
    kolce([og[i] + gr[i] * ro[i] * 0.85 for i in ii], [gr[i] for i in ii], 0.07, 0.12, "C08AF0", "Ogon")
    return z


WSZYSTKIE = [krolik, kaczka, lis, jelen, jez, fenek, skarabeusz, sfinks, mis, chomik, owca, smoczek]


def main():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = None
    if "--plansza" in a:
        i = a.index("--plansza")
        out = a[i + 1]
        del a[i:i + 2]
    cel = os.path.join(os.path.dirname(TU), "zrodla", "wspolne", "Zwierzaki", "Dane")
    os.makedirs(cel, exist_ok=True)
    gotowe = []
    for f in WSZYSTKIE:
        if a and f.__name__ not in a:
            continue
        z = f()
        w = z.gotowe()
        txt, il = B.luau(z, w)
        open(os.path.join(cel, z.id + ".luau"), "w", encoding="utf-8", newline="\n").write(txt)
        print("ZWIERZ", z.id, "trojkatow", il, "wierzcholkow", sum(len(x[0]) for x in w.values()), "znakow", len(txt), "siatek", len(w), flush=True)
        gotowe.append((z, w))
    if out:
        os.makedirs(out, exist_ok=True)
        for z, w in gotowe:
            mt = B.scena(500, 500)
            B.slonce((-0.5, 0.9, -0.9), 2.2)
            B.wstaw(w, z, mt, (0, 0, 0), 0)
            h = z.wys / 2
            B.kamera((-5.2, h + 2.2, -8.5), (0, h, 0.1), z.wys * 1.22)
            B.zdjecie(os.path.join(out, z.id + ".png"))


if __name__ == "__main__":
    main()
