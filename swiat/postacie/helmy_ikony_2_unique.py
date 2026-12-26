# -*- coding: utf-8 -*-
"""Kapelusz Kosmicznego Arcykota (Unique) według ikony, seria druga (Paweł 26.12.2026). Unique robi mocniejszy model.

Galaktyka na przodzie stożka: mgławica (błękit i róż) leży na materiale kapelusza, a na niej obraca się świecąca
spirala. Nad kapeluszem krążą planeta z pierścieniem i mały księżyc, jak w wersji z 4.12 (te same nazwy siatek).
"""
import math

from swiat.postacie import helmy_ikony_2 as D
from swiat.postacie import zbroje_gladkie_unique as U
from swiat.postacie.helmy_ikony import S, ZG, kula, loft, petla
from swiat.postacie.helmy_ikony import _iloczyn, _minus, _norm

SG, SW, SPL, SKS = "Swiec_Galaktyka", "Swiec_Gwiazdy", "Orbita_Planeta", "Orbita_Ksiezyc"
OS = [(0, 3.06, -0.02), (0.05, 3.56, -0.05), (0.09, 4.04, -0.1), (0.02, 4.42, -0.14), (-0.3, 4.62, -0.16),
      (-0.72, 4.52, -0.14), (-1.06, 4.42, -0.1), (-1.34, 4.6, -0.08), (-1.52, 4.74, -0.06)]
PR = [1.13, 0.92, 0.68, 0.46, 0.33, 0.24, 0.17, 0.12, 0.03]
SPLASZ = 0.94
PLANETA, KSIEZYC = ((0.05, 5.1, -0.15), 10.0, 1.15), ((0.05, 5.2, -0.15), 0.56)
GOS, GPR, _ = ZG.gesto(OS, PR, PR, 40)                   # ten sam gładki przebieg, z którego powstaje bryła
SRODEK = (0.06, 3.96)                                    # środek galaktyki na przodzie stożka (x, y)


def _sciana():
    """z(x, y) przedniej ściany stożka: gęste próbki tych samych przekrojów (prostopadłych do osi), które robi Blender."""
    import numpy as np
    from scipy.interpolate import LinearNDInterpolator
    C, r = np.array(GOS, float), np.array(GPR, float)
    st = np.gradient(C, axis=0)
    st /= np.linalg.norm(st, axis=1)[:, None]
    p = []
    for i in range(len(C)):
        w = np.array([1.0, 0, 0]) - st[i] * st[i][0]
        w /= np.linalg.norm(w)
        g = np.cross(w, st[i])
        g = g if g[2] > 0 else -g
        for k in np.linspace(0.0, math.pi, 61):
            c, s = math.cos(k), math.sin(k)
            q = C[i] + w * r[i] * math.copysign(abs(c) ** (2 / 2.4), c) + g * r[i] * SPLASZ * s ** (2 / 2.4)
            if q[1] < 4.75 and C[i][0] > -0.6:
                p.append(q)
    p = np.array(p)
    return LinearNDInterpolator(p[:, :2], p[:, 2])


_Z = _sciana()


def przod(x, y, wys=0.0):
    """Punkt na przedniej ścianie stożka odsunięty o `wys` od materiału."""
    d = 0.02
    z, zx, zy = (float(_Z(*q)) for q in ((x, y), (x + d, y), (x, y + d)))
    n = _norm((-(zx - z) / d, -(zy - z) / d, 1.0))
    return tuple(q + wys * n[i] for i, q in enumerate((x, y, z)))


def plama(r, ton, wys, ksztalt, sr, n=28, m=4):
    """Miękka plama mgławicy leżąca na ścianie stożka."""
    v = [przod(sr[0], sr[1], wys)]
    for j in range(1, m + 2):                              # ostatni pierścień: bok płata schowany w materiale
        for i in range(n):
            k = 2 * math.pi * i / n
            q = r * min(j, m) / m * ksztalt(k)
            v.append(przod(sr[0] + q * math.cos(k), sr[1] + q * math.sin(k), wys if j <= m else -0.05))
    f = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)]
    for j in range(m):
        a, b = 1 + j * n, 1 + (j + 1) * n
        f += [[a + i, b + i, b + (i + 1) % n, a + (i + 1) % n] for i in range(n)]
    return D.mesh(v, f, ton)


def gwiazda(siatka, p, r, ton="n", normalna=(0, 0, 1)):
    """Czteroramienna iskra ułożona na powierzchni."""
    nn = _norm(normalna)
    e1 = _norm(_iloczyn((0, 1, 0) if abs(nn[1]) < 0.9 else (0, 0, 1), nn))
    e2 = _norm(_iloczyn(nn, e1))
    return [loft(siatka, [tuple(p[i] - d[i] * r for i in range(3)), p, tuple(p[i] + d[i] * r for i in range(3))],
                 [0.006, r * 0.26, 0.006], [0.006, 0.03, 0.006], ton, segm=5, szer=_iloczyn(nn, d),
                 konce=("szpic", "szpic"), bez_decymacji=True) for d in (e1, e2)]


def arcykot(o):
    pal = dict(o["paleta"], a="41247C", aj="7446BE", ad="28164F", c="1C1140", r="B04CB4", rj="E08AD8", b="4A7EDC",
               bj="7CC4F0", g="F0D8FF", n="FFE9A8", p="E8924A", pj="F8C080", zj="F6D27A", u="F2A07A")

    def y_out(k):
        a = math.radians(k)
        return 3.2 + 0.13 * math.cos(a) + 0.07 * math.sin(2 * a + 0.6)

    def promien(k):
        return 1.0 - 0.13 * math.exp(-((k - 309.0) / 5.0) ** 2)                  # wycięcie ronda jak na ikonie
    cz, na = D.rondo("a", "c", r_out=(1.92, 1.68), y_in=3.26, y_out=y_out, grub=0.13, promien=promien, n=70,
                     brzeg="aj", gr_brzeg=0.065)
    cz.append(loft(S, OS, PR, [r * SPLASZ for r in PR], "a", n=2.4, segm=28, konce=("plaski", "kopula"), kopula=0.6,
                   ile=30, bez_decymacji=True, tony=[{"kat": [300, 350], "ton": "aj"}, {"kat": [100, 200], "ton": "ad"}]))
    for y, a, b, faz in ((3.42, 1.06, 0.99, 0.4), (3.58, 0.97, 0.9, 2.2)):               # fałdy u nasady
        cz.append(petla(y, a, b, 0.06, 0.045, "a", n=2.4, faluj=0.05, faz=faz, segm=6,
                        tony=[{"ny": [0.4, 1.0], "ton": "aj"}, {"ny": [-1.0, -0.35], "ton": "ad"}]))
    for k, t, a, b, ton in ((296, 0.62, 0.3, 0.13, "r"), (262, 0.62, 0.24, 0.12, "b"), (345, 0.55, 0.26, 0.15, "r"),
                            (190, 0.5, 0.2, 0.15, "b"), (90, 0.6, 0.34, 0.14, "r")):               # plamy na rondzie
        q = na(k, t, 0.0)
        cz.append(kula(S, q, 1.0, ton, skala=(a, 0.035, b), rot=(0, k - 270, 7 * math.cos(math.radians(k))), segm=14, n=4))
    # świecąca spirala (dwa ramiona): obraca się wokół osi prostopadłej do ściany stożka
    c0 = przod(SRODEK[0], SRODEK[1], 0.085)
    os_g = _norm(_minus(przod(SRODEK[0], SRODEK[1], 1.0), przod(SRODEK[0], SRODEK[1])))
    e1 = _norm(_iloczyn((0.0, 1.0, 0.0), os_g))
    e2 = _norm(_iloczyn(os_g, e1))
    # mgławica: błękitny obrzeż, róż i jasny środek pod spiralą
    cz.append(plama(0.455, "b", 0.02, lambda k: 1 + 0.07 * math.sin(3 * k + 0.5), SRODEK))
    cz.append(plama(0.36, "r", 0.034, lambda k: 1 + 0.08 * math.sin(3 * k + 2.2), SRODEK))
    cz.append(plama(0.23, "rj", 0.048, lambda k: 1 + 0.06 * math.sin(2 * k), SRODEK))

    def tarcza(r, k, wys=0.0):
        h = wys - 0.22 * r * r
        return tuple(c0[i] + r * math.cos(k) * e1[i] + r * math.sin(k) * e2[i] + h * os_g[i] for i in range(3))
    for faza in (0.0, math.pi):
        pts, sz = [], []
        for i in range(20):
            u = i / 19.0
            pts.append(tarcza(0.05 + 0.37 * u, faza + math.radians(330 * u), 0.015))
            sz.append(0.062 * (1 - 0.72 * u))
        cz.append(loft(SG, pts, sz, [0.03] * 20, "g", segm=5, szer=e2, kopula=0.6, bez_decymacji=True))
    cz.append(kula(SW, tarcza(0.0, 0.0, 0.03), 0.1, "n", skala=(1.0, 1.0, 0.7), segm=12, n=7))
    # iskry na stożku i rondzie
    for x, y, r in ((-0.5, 3.72, 0.08), (0.62, 3.66, 0.1), (0.2, 4.5, 0.07), (-0.44, 4.18, 0.05)):
        cz += gwiazda(SW, przod(x, y, 0.03), r, normalna=(x * 0.8, 0.45, 1.0))
    for k, t, r in ((283, 0.6, 0.1), (330, 0.7, 0.08), (205, 0.7, 0.09), (262, 0.35, 0.06), (60, 0.6, 0.1), (125, 0.65, 0.09)):
        cz += gwiazda(SW, na(k, t, 0.02), r, normalna=(0, 1, 0.15))
    # błękitna planetka z pierścieniem na rondzie (przód po lewej, jak na ikonie)
    p = na(238, 0.72, 0.09)
    cz.append(kula(S, p, 0.15, "b", segm=12, n=8, tony=[{"ny": [0.2, 1.0], "ton": "bj"}]))
    cz.append(kula(S, p, 0.15, "bj", skala=(1.75, 0.12, 1.75), rot=(24, 0, 20), segm=16, n=4))
    cz += D.uszy_male("a", "u")
    # planety nad kapeluszem (części ruchome)
    c1, _st, _rad, os1 = U._okrag(PLANETA[0], PLANETA[1], PLANETA[2], 300)
    cz.append(kula(SPL, c1, 0.2, "p", segm=14, n=8, tony=[{"y": [c1[1] - 0.03, c1[1] + 0.05], "ton": "pj"},
                                                         {"ny": [0.6, 1.0], "ton": "pj"}]))
    cz.append(kula(SPL, c1, 0.2, "zj", skala=(1.85, 0.11, 1.85), rot=(18, 0, 24), segm=16, n=4))
    os2 = _norm((0.19, 0.975, -0.10))
    kier = (-0.7, 0.0, 0.7)
    s = sum(kier[i] * os2[i] for i in range(3))
    kier = _norm(tuple(kier[i] - s * os2[i] for i in range(3)))
    c2 = tuple(KSIEZYC[0][i] + KSIEZYC[1] * kier[i] for i in range(3))
    cz.append(kula(SKS, c2, 0.12, "r", segm=10, n=6, tony=[{"ny": [0.3, 1.0], "ton": "rj"}]))
    w = D.wynik(pal, cz, ukryte_uszy=True, zaczep=(c0[0], c0[1], c0[2] + 0.08), neon={SG: "FFC8A4"})
    w["zaczepy"]["Efekt_Chmura"] = PLANETA[0]
    w["ruch"] = {SG: ZG.ruch(c0, os_g, predkosc=35.0), SPL: ZG.ruch(PLANETA[0], os1, predkosc=45.0),
                 SKS: ZG.ruch(KSIEZYC[0], os2, predkosc=-110.0)}
    w["budzety"] = {SG: 700, SW: 900, SPL: 520, SKS: 160}
    return w


HELMY = {"unique_arcykot_helm": ("unique_arcykot", arcykot, "Kapelusz Kosmicznego Arcykota")}
