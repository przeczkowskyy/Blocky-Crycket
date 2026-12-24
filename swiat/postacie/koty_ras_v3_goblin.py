# -*- coding: utf-8 -*-
"""KOT-GOBLIN V3 — w stylu nowej elfki; wzór: assets/raw/RasyKoty/styl_v3/goblin.png. Status: propozycja, nic w grze."""
import math

import numpy as np

from swiat.postacie import koty_ras_v3 as B, koty_ras_v3_wspolne as W

NAZWA = "Kot-Goblin"
KOLORY = {        # (cień, baza, jasny, światło); NAJWYŻEJ 16 — tekstura() ma 16 kolumn, dalsze biorą cudzy kolor
    "futro": ("649E12", "90D628", "A6E63A", "CCF76A"),
    "prega": ("3A7616", "58A226", "68B430", "86CC48"),
    "mordka": ("98C038", "C6E856", "D8F472", "ECFC9E"),
    "ucho": ("1C440C", "35701A", "448624", "62A638"),       # wnętrze uszu i poduszki łap
    "wlosy": ("143808", "2A621A", "3A7C26", "56A03C"),
    "koszulka": ("CDB07A", "F3E0B4", "FFF1D2", "FFFDF4"),
    "lamowka": ("9C7A45", "C9A565", "DDBE82", "F0DCAE"),
    "spodenki": ("6E3408", "B05A10", "C96C1A", "E8923C"),
    "oko": ("D89600", "FFD21A", "FFE244", "FFF698"),
    "zrenica": ("241004", "241004", "301806", "301806"),
    "biel": ("FFFFFF", "FFFFFF", "FFFFFF", "FFFFFF"),
    "tusz": ("14240A", "22380F", "304C16", "46661F"),
    "usta": ("260E08", "3C1810", "4E2418", "683420"),
    "zeby": ("D4CCAE", "F6EFD8", "FFFAEA", "FFFFFF"),
    "zloto": ("A86C00", "EDAA14", "FFCA2E", "FFF08C"),
    "rumieniec": ("7E5228", "A06C38", "B07C46", "C89A64"),
}


def _gladki(K, razy=3):
    """Zamknięty wielokąt ze ściętymi rogami (Chaikin) — zaokrąglone wcięcia."""
    K = np.asarray(K, float)
    for _ in range(razy):
        N = np.roll(K, -1, axis=0)
        K = np.stack([0.75 * K + 0.25 * N, 0.25 * K + 0.75 * N], axis=1).reshape(-1, K.shape[1])
    return K


def _lamana(P, razy=3):
    """To samo dla otwartej łamanej (końce zostają)."""
    P = np.asarray(P, float)
    for _ in range(razy):
        a, b = P[:-1], P[1:]
        P = np.vstack([P[:1], np.stack([0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b], axis=1).reshape(-1, 3), P[-1:]])
    return P


def _pas(x0, x1, gora, dol, off, kolor, T, n=24, wiersze=4, rabek=True):
    """Płaska plama na przodzie twarzy między krzywymi dol(x) i gora(x) — usta, zęby, brwi."""
    xs = np.linspace(x0, x1, n)
    a, b = dol(xs), np.maximum(gora(xs), dol(xs) + 0.002)
    t = np.linspace(0, 1, wiersze)[:, None]
    X = np.tile(xs, (wiersze, 1))
    Y = a[None] * (1 - t) + b[None] * t
    Z = W.z_przodu(X.ravel(), Y.ravel()).reshape(X.shape) + off
    if rabek:                                                 # brzegi schodzą pod powierzchnię
        X, Y, Z = (np.pad(v, 1, mode="edge") for v in (X, Y, Z))
        for v in (Z,):
            v[0], v[-1], v[:, 0], v[:, -1] = v[0] - off - 0.015, v[-1] - off - 0.015, v[:, 0] - off - 0.015, \
                v[:, -1] - off - 0.015
    V = np.stack([X.ravel(), Y.ravel(), Z.ravel()], axis=1)
    return B.Czesc(V, B.krata(X.shape[0], X.shape[1], False), kolor, T, zewn=(0, 0, 1))


def _zf(x, y):
    """W.z_przodu dla jednego punktu (B.kreska chce liczby, nie tablicy)."""
    return W.z_przodu(x, y)[0]


# =========================================================================== uszy nietoperza
_UCHO = [(0.56, 2.93), (0.90, 2.94), (1.18, 2.98), (1.40, 3.07), (1.33, 3.21), (1.42, 3.29), (1.58, 3.30),
         (1.66, 3.50), (1.50, 3.60), (1.60, 3.68), (1.74, 3.70), (1.80, 3.96), (1.83, 4.23), (1.55, 4.17),
         (1.20, 4.00), (0.88, 3.74), (0.62, 3.46), (0.48, 3.20)]
_SRODEK = np.array([1.12, 3.46])


def _uszy(c):
    K = _gladki(_UCHO, 3)[::2]
    m = len(K)

    def warstwa(r, z, K_=K):
        XY = _SRODEK + (K_ - _SRODEK) * r
        return np.column_stack([XY, np.full(len(XY), z)])
    przod = ((0.25, -0.115), (0.52, -0.095), (0.72, -0.055), (0.84, -0.005), (0.93, 0.022), (1.0, -0.035))
    tyl = ((1.0, -0.105), (0.90, -0.170), (0.65, -0.208), (0.35, -0.218))
    rz = [warstwa(r, z) for r, z in przod + tyl]
    V = np.vstack(rz + [[[*_SRODEK, -0.12]], [[*_SRODEK, -0.22]]])
    F = B.krata(len(rz), m, True)
    n0, n1, o = len(V) - 2, len(V) - 1, (len(rz) - 1) * m
    for j in range(m):
        j2 = (j + 1) % m
        F += [(n0, j2, j), (n1, o + j, o + j2)]
    T = np.concatenate([np.full(m, t) for t in (0.50, 0.50, 0.52, 0.66, 0.72, 0.60, 0.46, 0.44, 0.46, 0.48)] + [[0.5, 0.48]])
    T = np.clip(T + 0.14 * B.gl(V[:, 1], 3.1, 4.1) - 0.05, 0, 1)
    c.para("Ucho {}", "Ear", B.Czesc(V, F, "futro", T))

    # ciemne wnętrze: ten sam kształt mniejszy, przy głowie sięga niżej
    ws = ((0.25, -0.103), (0.52, -0.083), (0.70, -0.046), (0.76, -0.030))
    rz = [warstwa(r, z) for r, z in ws]
    V = np.vstack([[[*_SRODEK, -0.107]]] + rz)
    F = [(0, 1 + (j + 1) % m, 1 + j) for j in range(m)] + [tuple(1 + v for v in f) for f in B.krata(len(rz), m, True)]
    T = np.clip(0.34 + 0.30 * B.gl(V[:, 1], 3.2, 4.0) + 0.10 * B.gl(V[:, 0], 0.9, 1.6), 0, 1)
    c.para("Ucho srodek {}", "Ear", B.Czesc(V, F, "ucho", T, zewn=(0, 0, 1)))

    # złote kółko na dolnym brzegu lewego ucha
    a = np.linspace(0, 2 * np.pi, 21)
    P = np.column_stack([1.475 + 0.125 * np.cos(a), 3.195 + 0.14 * np.sin(a), -0.04 + 0.055 * np.cos(a)])
    c.dodaj("Ucho kepka L", "LeftEar", B.rura(P, 0.046, None, "zloto", seg=8, kap=(0, 0), norm=(0, 0, 1),
                                              T=lambda V, N: 0.45 + 0.5 * B.gl(N[:, 1] + N[:, 2], -0.3, 1.2)))


# =========================================================================== irokez
def _irokez(c):
    def T(V, N):
        return 0.36 + 0.24 * N[:, 1] + 0.30 * B.gl(V[:, 1], 3.45, 4.05) + 0.10 * np.abs(N[:, 0])
    pas = [(0, 3.18, 0.735), (0, 3.31, 0.70), (0, 3.362, 0.52), (0, 3.362, 0.0), (0, 3.362, -0.55), (0, 3.30, -0.71),
           (0, 3.14, -0.762), (0, 2.70, -0.762), (0, 2.25, -0.762), (0, 1.95, -0.745)]
    cz = [B.rura(_lamana(pas, 2), 0.115, 0.028, "wlosy", seg=8, kap=(0.8, 1.0), T=T)]
    # gruba podstawa grzebienia: wypełnia przerwy między kosmykami (kapelusze z otwartym wnętrzem)
    cz.append(B.rura([(0, 3.36, 0.52), (0, 3.45, 0.15), (0, 3.47, -0.25), (0, 3.45, -0.54), (0, 3.41, -0.72)],
                     [0.10, 0.155, 0.170, 0.170, 0.150], [0.08, 0.130, 0.140, 0.140, 0.120], "wlosy", n=3.6, seg=8, ile=8,
                     kap=(0.6, 0.4), T=T))
    # (nasada, środek, czubek, szerokość w bok, grubość wzdłuż)
    for p0, p1, p2, a, b in (
            ((0, 3.30, 0.61), (0, 3.57, 0.66), (0, 3.75, 0.57), 0.135, 0.15),
            ((0, 3.30, 0.34), (0, 3.70, 0.37), (0, 3.95, 0.17), 0.130, 0.19),
            ((0, 3.30, 0.04), (0, 3.78, 0.02), (0, 4.085, -0.24), 0.135, 0.21),
            ((0, 3.30, -0.28), (0, 3.73, -0.37), (0, 3.95, -0.66), 0.130, 0.20),
            ((0, 3.25, -0.52), (0, 3.52, -0.63), (0, 3.66, -0.82), 0.120, 0.16),
            ((0, 3.00, -0.68), (0, 3.10, -0.84), (0, 3.03, -0.94), 0.105, 0.15)):
        P = _lamana([p0, p1, p2], 2)
        t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        t = t / t[-1]
        f = np.clip((1 - t) * (1 + 0.75 * t), 0.02, 1)   # szpic, nie kciuk
        cz.append(B.rura(P, a * 1.3 * f, b * f, "wlosy", n=2.2, seg=8, kap=(0.6, 0.3), T=T))
    # płaskie jodełki w dół po potylicy
    for y, a in ((2.86, 0.150), (2.57, 0.135), (2.30, 0.118)):
        cz.append(B.rura([(0, y + 0.10, -0.755), (0, y - 0.06, -0.79), (0, y - 0.34, -0.765)], [a, a * 0.9, 0.008],
                         [0.035, 0.045, 0.006], "wlosy", seg=8, ile=6, kap=(0.6, 0),
                         T=lambda V, N: 0.34 + 0.40 * B.gl(V[:, 1], 2.0, 3.0) - 0.20 * N[:, 1]))
    c.dodaj("Irokez", "Head", *cz)


# =========================================================================== twarz
def _nos():
    P = [(0, 2.80, 0.765), (0, 2.65, 0.870), (0, 2.49, 0.955), (0, 2.37, 0.990), (0, 2.28, 0.975), (0, 2.205, 0.915)]

    def T(V, N):
        return 0.34 + 0.30 * N[:, 1] + 0.12 * B.gl(N[:, 2], 0.3, 1.0) + 0.06 * N[:, 0]
    nos = B.rura(P, [0.052, 0.084, 0.122, 0.165, 0.125, 0.030], [0.040, 0.075, 0.100, 0.122, 0.095, 0.026], "futro",
                 n=2.2, seg=14, ile=16, kap=(0.4, 0.8), T=T)
    skrzydla = [B.bryla((zn * 0.115, 2.355, 0.925), (0.072, 0.070, 0.085), "futro", n=2.0, seg=10, pier=6, T=T)
                for zn in (1, -1)]
    brodawka = B.bryla((0.090, 2.53, 1.020), (0.040, 0.040, 0.036), "prega", n=2.0, seg=8, pier=5,
                       T=lambda V, N: 0.45 + 0.4 * N[:, 1])
    nasada = B.bryla((0, 2.775, 0.772), (0.105, 0.110, 0.034), "futro", n=2.4, seg=12, pier=6, T=T)
    return [nos, nasada, *skrzydla, brodawka]


def _usta():
    def gora(x):
        u = np.clip(x / 0.54, -1, 1)
        return 2.150 + 0.165 * np.abs(u) ** 2.2 + 0.030 * u

    def dol(x):
        u = np.clip(x / 0.54, -1, 1)
        return 2.150 + 0.165 * np.abs(u) ** 2.2 + 0.030 * u - 0.215 * np.clip(1 - np.abs(u) ** 2.4, 0, 1)
    cz = [_pas(-0.54, 0.54, gora, dol, 0.017, "usta", 0.42, n=28, wiersze=4)]

    def zab(x, sz, dl, gorny=True, kolor="zeby", off=0.024, ostry=0.0):
        def s(xs):                                            # 0 na bokach zęba, 1 w środku (zaokrąglony koniec)
            q = np.clip(np.abs(xs - x) / (sz / 2), 0, 1)
            return (1 - ostry) * (1 - q ** 5) ** 0.45 + ostry * (1 - 0.85 * q)
        if gorny:
            return _pas(x - sz / 2, x + sz / 2, lambda v: gora(v) - 0.004,
                        lambda v: np.maximum(gora(v) - dl * s(v), dol(v) + 0.004), off, kolor,
                        0.62, n=7, wiersze=3, rabek=False)
        return _pas(x - sz / 2, x + sz / 2, lambda v: np.minimum(dol(v) + dl * s(v), gora(v) - 0.004),
                    lambda v: dol(v) + 0.004, off, kolor, 0.55, n=7, wiersze=3, rabek=False)
    cz += [zab(x, sz, dl) for x, sz, dl in ((-0.375, 0.112, 0.092), (-0.248, 0.135, 0.118), (-0.100, 0.150, 0.128),
                                            (0.056, 0.150, 0.128), (0.204, 0.138, 0.118), (0.338, 0.118, 0.096))]
    cz += [zab(x, sz, dl, False) for x, sz, dl in ((-0.225, 0.115, 0.075), (-0.090, 0.115, 0.062), (0.045, 0.115, 0.062))]
    cz.append(zab(0.245, 0.14, 0.180, False, "zloto", 0.030, 0.75))
    zf = _zf
    xs = np.linspace(-0.54, 0.54, 13)
    for f, w in ((gora, 0.014), (dol, 0.016)):
        cz.append(B.kreska(list(zip(xs, f(xs))), [0.006] + [w] * 11 + [0.006], zf, 0.026, 0.008, "tusz", 0.4, ile=20))
    for zn in (1, -1):                                        # zawinięte kąciki
        x, y = zn * 0.54, float(gora(zn * 0.54))
        cz.append(B.kreska([(x - zn * 0.012, y + 0.070), (x + zn * 0.022, y + 0.020), (x + zn * 0.030, y - 0.050)],
                           [0.008, 0.015, 0.006], zf, 0.014, 0.010, "tusz", 0.4, ile=9))
    return cz


def _brew(zn):
    """Gruba, zadziorna brew: nisko przy nosie, wysoko na zewnątrz, z dwoma kosmykami na wierzchu."""
    xs0 = [0.105, 0.16, 0.30, 0.44, 0.50, 0.55, 0.61, 0.66, 0.72]
    yg = [2.915, 2.965, 3.015, 3.095, 3.070, 3.125, 3.085, 3.115, 3.045]
    xd, yd = [0.105, 0.22, 0.45, 0.62, 0.72], [2.870, 2.855, 2.945, 2.990, 3.040]

    def g(x):
        return np.interp(np.abs(x), xs0, yg)

    def d(x):
        return np.interp(np.abs(x), xd, yd)
    x0, x1 = (0.105, 0.72) if zn > 0 else (-0.72, -0.105)
    return _pas(x0, x1, g, d, 0.012, "wlosy", 0.40, n=22, wiersze=4)


def _wasy():
    cz = []
    for P in (((0.665, 2.40), (0.79, 2.475), (0.89, 2.40), (1.00, 2.495), (1.10, 2.475)),
              ((0.665, 2.29), (0.80, 2.255), (0.90, 2.32), (1.01, 2.235), (1.12, 2.26)),
              ((0.665, 2.17), (0.78, 2.12), (0.86, 2.165), (0.96, 2.085), (1.03, 2.08))):
        Q = _lamana([(x, y, 0.70 + 0.075 * B.gl(x, 0.66, 0.9)) for x, y in P], 2)
        cz.append(B.rura(Q, np.linspace(0.012, 0.005, len(Q)), None, "tusz", seg=5, kap=(0, 0.5), T=0.6))
    for k in cz:
        k.obrys = False
    return cz


def _splaszcz(czesci, ile=0.65):
    """Pyszczek goblina płaski jak dziś: poduszki wspólnej czaszki przebijały maski kapturów i hełmów."""
    for k in czesci:
        V = k.V.copy()
        m = V[:, 2] > 0.55
        V[m, 2] -= ile * B._wypuklosc(V[m, 0] / B._skala_x(V[m, 1]), V[m, 1])
        k.V = V
    return czesci


def _twarz(c):
    mor = W.mordka([(0, 2.43), (0.24, 2.41), (0.44, 2.33), (0.64, 2.20), (0.66, 1.98), (0.50, 1.895), (0, 1.875),
                    (-0.50, 1.895), (-0.66, 1.98), (-0.64, 2.20), (-0.44, 2.33), (-0.24, 2.41)], (0, 2.12))
    oko_l = W.oko(0.405, 2.72, 0.160, 0.135, zrenica=(0.19, 0.74, 2.3), powieka=(0.56, 15.0), n=3.2)
    oko_p = W.oko(0.420, 2.72, 0.182, 0.155, zrenica=(0.18, 0.74, 2.3), powieka=(0.58, 15.0), zn_blysk=-1, n=3.2)
    c.dodaj("Twarz", "Head", *_splaszcz([mor, *_usta(), *oko_l, *[k.lustro() for k in oko_p], _brew(1), _brew(-1)]))
    c.dodaj("Nos", "Head", *_nos())                        # osobna siatka: bryła, która zakrywa wnętrze nakryć
    rum = []
    for zn in (1, -1):
        rum.append(W.lata((zn * 0.66, 2.43, 0.80), 0.135, 0.078, kat=zn * 8, kolor="rumieniec", nierowno=0.03, off=0.007))
        rum += [B.kreska([(zn * x, 2.405), (zn * (x + 0.028), 2.458)], [0.006, 0.006], _zf, 0.012, 0.004, "usta",
                         0.9, ile=4) for x in (0.61, 0.66, 0.71)]
    c.dodaj("Rumience", "Head", *_splaszcz(rum))
    was = _wasy()
    c.dodaj("Wasy", "Head", *was, *[k.lustro() for k in was])


def _laty(c):
    # głowa: (punkt, rx, ry, kąt, ziarno)
    g = [((-0.50, 3.22, 0.75), 0.13, 0.085, 20, 1), ((0.55, 3.25, 0.75), 0.10, 0.075, -15, 2),
         ((0.20, 3.17, 0.76), 0.045, 0.045, 0, 3), ((-0.14, 3.09, 0.76), 0.032, 0.032, 0, 4),
         ((0.85, 2.24, -0.20), 0.25, 0.21, -25, 5), ((0.85, 2.72, -0.42), 0.13, 0.11, 0, 6),
         ((0.85, 2.64, -0.14), 0.065, 0.065, 0, 7), ((-0.85, 2.38, 0.22), 0.11, 0.20, 10, 8),
         ((-0.85, 2.00, -0.15), 0.17, 0.11, 0, 9), ((-0.85, 2.80, -0.35), 0.09, 0.09, 0, 10),
         ((-0.48, 2.76, -0.75), 0.14, 0.19, -20, 11), ((-0.55, 2.40, -0.75), 0.055, 0.055, 0, 12),
         ((0.48, 2.17, -0.75), 0.14, 0.11, 30, 13), ((0.62, 2.75, -0.75), 0.05, 0.08, 0, 14),
         ((-0.52, 3.36, 0.20), 0.14, 0.17, 0, 15), ((0.55, 3.36, -0.30), 0.11, 0.13, 0, 16)]
    c.dodaj("Laty", "Head", *[W.lata(p, rx, ry, kat, kolor="prega", ziarno=z, m=12, T=0.55) for p, rx, ry, kat, z in g])

    # łata przy skroni leży odrobinę wyżej: pod nią opaska zwiadowcy nie pokazuje wnętrza
    c.dodaj("Laty", "Head", W.lata((-0.85, 3.10, -0.50), 0.13, 0.11, kolor="prega", ziarno=17, m=12, off=0.017, T=0.55))

    def na(rzut, lista):
        return [W.lata(p, r, r * s, kat, kolor="prega", rzut=rzut, ziarno=z, m=12, T=0.55) for p, r, s, kat, z in lista]
    rl = na(W.na_przedramie, [((1.05, 1.31, 0.09), 0.085, 1.1, 0, 2), ((0.93, 1.17, 0.19), 0.038, 1.0, 0, 3),
                              ((1.06, 1.18, -0.08), 0.045, 1.0, 0, 4)])
    rp = na(W.na_przedramie, [((1.05, 1.22, 0.07), 0.075, 1.2, 25, 6), ((0.97, 1.36, 0.16), 0.042, 1.0, 0, 7),
                              ((1.02, 1.32, -0.13), 0.060, 1.0, 0, 8)])
    nl = na(W.na_lydke, [((0.38, 0.33, 0.19), 0.070, 1.0, 0, 9), ((0.50, 0.24, 0.03), 0.045, 1.0, 0, 10),
                         ((0.26, 0.24, 0.20), 0.030, 1.0, 0, 11)])
    np_ = na(W.na_lydke, [((0.32, 0.27, 0.20), 0.052, 1.0, 0, 12), ((0.48, 0.35, -0.07), 0.065, 1.0, 0, 13)])
    c.dodaj("Laty reka L", "LeftLowerArm", *rl)
    c.dodaj("Laty reka P", "RightLowerArm", *[k.lustro() for k in rp])
    c.dodaj("Laty noga L", "LeftLowerLeg", *nl)
    c.dodaj("Laty noga P", "RightLowerLeg", *[k.lustro() for k in np_])


# =========================================================================== ogon w zygzak
def _ogon(c):
    def T(V, N):
        return 0.52 + 0.24 * N[:, 1]
    c.dodaj("Ogon u nasady", "LowerTorso", B.rura(W.OGON_NASADA[:3] + [(0.112, 0.34, -0.535)],
                                                  [0.095, 0.085, 0.078, 0.066], None, "futro", seg=12, ile=6,
                                                  kap=(0.5, 0.3), T=T))
    c.dodaj("Ogon nasada", "Tail", B.rura(W.OGON_DOL, [0.074, 0.068, 0.068, 0.074], None, "futro", seg=12, ile=8,
                                          kap=(0.8, 0.8), T=T))
    P = _lamana([(0.74, 0.262, -1.045), (1.03, 0.55, -1.17), (0.80, 0.90, -0.88), (1.05, 1.19, -0.96),
                 (1.06, 1.31, -0.88)], 3)
    c.dodaj("Ogon srodek", "TailTip", B.rura(P, 0.075, None, "futro", seg=10, kap=(0.8, 0.8), T=T))
    baza = np.array([1.058, 1.23, -0.93])
    os_ = B._n([0.20, 1.0, -0.10])
    u = B._n(np.cross(os_, [0, 0, 1.0]))
    v = np.cross(os_, u)
    kep = []
    for du, dv, dl, r in ((0, 0, 0.26, 0.100), (0.09, 0.02, 0.20, 0.066), (-0.06, -0.01, 0.20, 0.066),
                          (0.02, 0.09, 0.18, 0.066), (-0.03, -0.13, 0.20, 0.070), (0.15, 0, 0.13, 0.050),
                          (-0.10, 0.03, 0.12, 0.050)):
        bok = u * du + v * dv
        P = [baza, baza + os_ * dl * 0.45 + bok * 0.75, baza + os_ * dl + bok * 1.1]
        kep.append(B.rura(P, [0.062, r, 0.004], None, "wlosy", seg=7, ile=5, kap=(0.6, 0),
                          T=lambda V, N: 0.36 + 0.24 * N[:, 1] + 0.30 * B.gl(V[:, 1], 1.25, 1.6)))
    c.dodaj("Ogon kepka", "TailTip", *kep)


def zbuduj():
    c = B.Cialo()
    c.dodaj("Glowa", "Head", *_splaszcz([B._czaszka()]))
    _twarz(c)
    _laty(c)
    _irokez(c)
    _uszy(c)
    B._tulow(c)
    _ogon(c)
    return c
