# -*- coding: utf-8 -*-
"""KOT-DEMON V3 — w stylu nowej elfki; wzór: assets/raw/RasyKoty/styl_v3/demon.png. Status: propozycja, nic w grze.

Kolory i położenie cech z dzisiejszego kota (kot_demon.wg_rzutow): karmazynowe futro w pręgi, dwa czarne rogi
z pierścieniami przed uszami, żółte oczy pod skośną powieką, różowa mordka, krzywy uśmieszek z jednym kłem,
cienki ogon z grubym grotem w kształcie pika.
"""
import numpy as np

from swiat.postacie import koty_ras_v3 as B, koty_ras_v3_wspolne as W

NAZWA = "Kot-Demon"
KOLORY = {                                                   # (cień, baza, jasny, światło)
    "futro": ("8C132C", "C2283E", "D23A4C", "EE6A74"),
    "prega": ("661022", "921A2E", "A62438", "C04050"),
    "mordka": ("C45A72", "E97C90", "F496A6", "FFC2CC"),
    "ucho": ("D0708A", "F29AAA", "FAB2BE", "FFD6DC"),
    "futerko": ("D88C98", "F6C4C8", "FFDCDC", "FFF0EE"),
    "rog": ("121016", "26242C", "403E50", "8890B0"),         # czerń z chłodnym światłem, żeby bryła się czytała
    "koszulka": ("C4AE80", "EFE3C2", "FCF2D8", "FFFDF4"),
    "lamowka": ("94764A", "BC9C68", "D4B886", "EAD8AC"),
    "spodenki": ("121116", "1F1D22", "302D38", "6A6678"),
    "oko": ("D98A00", "FFC21A", "FFD43C", "FFEC8A"),
    "zrenica": ("3A1406", "521E0A", "6A2A10", "7A3414"),
    "biel": ("FFFFFF", "FFFFFF", "FFFFFF", "FFFFFF"),
    "tusz": ("26060E", "420C18", "5C1422", "86303C"),
    "nos": ("A03454", "D0506E", "E87088", "FFB4C0"),
}


def _korekta(x, y):
    """Zamiast poduszek i brody wspólnej czaszki (pod krzywym uśmieszkiem robiły plamy i „drugie usta”) jedna szeroka,
    miękka mordka: o tyle trzeba przesunąć przód głowy w z."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    return 0.043 * np.exp(-(x / 0.40) ** 4 - ((y - 2.23) / 0.24) ** 4) - B._wypuklosc(x, y)


def _glowa():
    c = B._czaszka()
    c.V = c.V.copy()
    przod = c.V[:, 2] > 0.6
    c.V[przod, 2] += _korekta(c.V[przod, 0], c.V[przod, 1])
    return c


_SIATKA = []


def _przod(x, y):
    """Przód głowy demona: większe z prawdziwej siatki i ze wzoru (jak W.z_przodu); dla liczb zwraca liczbę."""
    jedna = np.ndim(x) == 0
    x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float))
    if not _SIATKA:
        c = _glowa()
        t = c.V[np.asarray(c.F)]
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        _SIATKA.append(t[(n[:, 2] > 1e-9) & (t[:, :, 2].min(axis=1) > 0.2)])
    t = _SIATKA[0]
    a, b, d = t[:, 0], t[:, 1], t[:, 2]
    m = (b[:, 1] - d[:, 1]) * (a[:, 0] - d[:, 0]) + (d[:, 0] - b[:, 0]) * (a[:, 1] - d[:, 1])
    u = ((b[:, 1] - d[:, 1]) * (x[:, None] - d[:, 0]) + (d[:, 0] - b[:, 0]) * (y[:, None] - d[:, 1])) / m
    v = ((d[:, 1] - a[:, 1]) * (x[:, None] - d[:, 0]) + (a[:, 0] - d[:, 0]) * (y[:, None] - d[:, 1])) / m
    w = 1 - u - v
    zm = np.where((u > -1e-6) & (v > -1e-6) & (w > -1e-6), u * a[:, 2] + v * b[:, 2] + w * d[:, 2], -9.0).max(axis=1)
    z = np.maximum(zm, B.z_twarzy(x, y) + _korekta(x, y))
    return float(z[0]) if jedna else z


def _mordka(kontur, srodek):
    """Jak W.mordka, ale po gładkiej brodzie."""
    from scipy.interpolate import CubicSpline
    K = np.array(list(kontur) + [kontur[0]], float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))])
    K = CubicSpline(s, K, bc_type="periodic")(np.linspace(0, s[-1], 44, endpoint=False))
    return B.platek(K, srodek, _przod, 0.011, 0.0, "mordka",
                    lambda x, y, r: 0.62 + 0.16 * B.gl(y, 2.0, 2.35) - 0.10 * B.gl(r, 0.7, 1.0), pier=8)


def _rog():
    """Lewy róg: gładki, zakrzywiony, z trzema zaokrąglonymi pierścieniami i tępym szpicem."""
    P = [(0.42, 3.17, 0.245), (0.512, 3.42, 0.225), (0.540, 3.68, 0.19), (0.485, 3.92, 0.148), (0.34, 4.095, 0.12)]
    Q, t = B.gesto(P, 40, np.linspace(0, 1, len(P)))
    r = np.interp(t, [0, 0.25, 0.5, 0.75, 1.0], [0.172, 0.157, 0.130, 0.084, 0.028])
    fala = sum(np.exp(-((t - s) / 0.030) ** 2) for s in (0.22, 0.40, 0.57))
    row = sum(np.exp(-((t - s) / 0.022) ** 2) for s in (0.31, 0.49))
    r = r * (1 + 0.085 * fala - 0.035 * row)
    swiatlo = B._n(np.array([0.25, 0.55, 0.80]))

    c = B.rura(Q, r, None, "rog", seg=14, kap=(0.3, 0.9))
    V = c.V
    N = B.normalne(V, c.F)
    # jasność: chłodna smuga od przodu-góry, grzbiety pierścieni jaśniejsze
    blisko = np.argmin(np.linalg.norm(V[:, None] - Q[None], axis=2), axis=1)
    c.T = np.clip(0.30 + 0.20 * N[:, 1] + 0.42 * B.gl(N @ swiatlo, 0.60, 1.0) + 0.22 * np.clip(fala, 0, 1)[blisko]
                  - 0.12 * np.clip(row, 0, 1)[blisko], 0, 1)
    return c


def _grot():
    """Grot ogona: pik z zaokrąglonymi brzegami i grubością (nie płaska blaszka)."""
    zarys = [(0.0, 0.415), (0.075, 0.325), (0.155, 0.215), (0.205, 0.105), (0.195, 0.025), (0.140, -0.005),
             (0.075, 0.035), (0.040, 0.050), (0.0, 0.040)]
    pol = np.array(zarys + [(-x, y) for x, y in zarys[-2:0:-1]], float)
    K = []
    for i in range(len(pol)):
        a, b = pol[i], pol[(i + 1) % len(pol)]
        K += [a, a + (b - a) / 3, a + (b - a) * 2 / 3]
    K = np.array(K)
    K = 0.25 * np.roll(K, 1, axis=0) + 0.5 * K + 0.25 * np.roll(K, -1, axis=0)
    m, srodek = len(K), np.array([0.0, 0.15])

    nasada = np.array([0.927, 0.695, -0.880])
    os_ = B._n(np.array([0.13, 0.95, 0.27]))
    u = np.array([0.66, -0.25, 0.71])
    u = B._n(u - os_ * (u @ os_))
    g = np.cross(u, os_)

    warstwy = ((-0.066, 0.62), (-0.052, 0.90), (-0.024, 1.0), (0.024, 1.0), (0.052, 0.90), (0.066, 0.62))
    V = []
    for d, s in warstwy:
        xy = srodek + (K - srodek) * s
        V += list(nasada + np.outer(xy[:, 0], u) + np.outer(xy[:, 1], os_) + g * d)
    s0 = nasada + os_ * srodek[1]
    V += [s0 - g * 0.074, s0 + g * 0.074]
    F = B.krata(len(warstwy), m, True)
    n, o = len(V) - 2, (len(warstwy) - 1) * m
    for j in range(m):
        j2 = (j + 1) % m
        F += [(n, j2, j), (n + 1, o + j, o + j2)]
    return B.Czesc(np.array(V), F, "futro", lambda V, N: 0.55 + 0.24 * N[:, 1] + 0.14 * N[:, 0])


def _twarz():
    cz = [_mordka([(0, 2.44), (0.22, 2.42), (0.43, 2.30), (0.56, 2.08), (0.53, 1.94), (0.28, 1.89), (0, 1.885),
                    (-0.28, 1.89), (-0.53, 1.94), (-0.56, 2.08), (-0.43, 2.30), (-0.22, 2.42)], (0, 2.15))]

    # nos + krzywy uśmieszek: lewy kącik kota wyżej
    nos = B._nos_i_usta()[0]
    nos.V = nos.V + np.array([0, 0, float(_korekta(0, 2.455)) + 0.010])
    cz.append(nos)
    cz.append(B.kreska([(0, 2.40), (0, 2.335)], [0.012, 0.012], _przod, 0.012, 0.008, ile=4))
    for luk, w in (([(0, 2.338), (0.055, 2.296), (0.130, 2.286), (0.200, 2.318), (0.262, 2.385), (0.285, 2.425)],
                    [0.012, 0.016, 0.016, 0.015, 0.012, 0.005]),
                   ([(0, 2.338), (-0.052, 2.300), (-0.115, 2.292), (-0.175, 2.312), (-0.212, 2.345)],
                    [0.012, 0.015, 0.015, 0.012, 0.006])):
        cz.append(B.kreska(luk, w, _przod, 0.012, 0.008, ile=14))

    # jeden biały kieł pod uniesionym kącikiem (z cienkim ciemnym brzegiem)
    def trojkat(pts):
        P = np.array(pts, float)
        K = []
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]
            K += [a + (b - a) * f for f in (0.08, 0.36, 0.64, 0.92)]
        return np.array(K), tuple(P.mean(axis=0))
    k, s = trojkat([(0.096, 2.308), (0.214, 2.320), (0.160, 2.160)])
    cz.append(B.platek(k, s, _przod, 0.018, 0.0, "tusz", 0.45, pier=1))
    k, s = trojkat([(0.114, 2.297), (0.197, 2.306), (0.159, 2.190)])
    cz.append(B.platek(k, s, _przod, 0.022, 0.0, "biel", 1.0, pier=1))

    # oczy: złotożółte, powieka ścięta po skosie, pionowa źrenica; ciemny rąbek pod okiem, żeby nie ginęło w czerwieni
    x0, y0, a, b, pow_ = 0.40, 2.665, 0.172, 0.172, (0.34, 13.0)
    for zn in (1, -1):
        th = np.linspace(0, 2 * np.pi, 24, endpoint=False)
        cc, ss = B._se(th, 3.0)
        x = x0 + (a + 0.022) * cc
        y = np.minimum(y0 + (b + 0.022) * ss, y0 + b * pow_[0] + np.tan(np.radians(pow_[1])) * (x - x0))
        obw = [B.platek(np.column_stack([x, y]), (x0, y0 - b * 0.25), B.z_twarzy, 0.008, 0.0, "tusz", 0.45, pier=2)]
        oko = obw + W.oko(x0, y0, a, b, zrenica=(0.27, 0.74, 2.2), powieka=pow_, zn_blysk=zn, dol=0.92)
        brew = B.kreska([(0.245, 2.828), (0.34, 2.882), (0.47, 2.925)], [0.017, 0.030, 0.014], B.z_twarzy, 0.006, 0.010,
                        "tusz", 0.40, ile=9)
        oko.append(brew)
        cz += oko if zn > 0 else [k.lustro() for k in oko]
    return cz


def _pregi():
    def pr(P, w, ile):                                        # płasko przy futrze, bez wałków
        return W.prega(P, w, off=0.004, wys=0.004, ile=ile)
    # trzy przez czoło, czubek i górę tyłu głowy
    sr = pr([(0, 2.93, 0.76), (0, 3.18, 0.75), (0, 3.36, 0.55), (0, 3.36, 0.0), (0, 3.34, -0.55),
                  (0, 3.12, -0.77), (0, 2.80, -0.76)], [0.004, 0.064, 0.078, 0.078, 0.076, 0.058, 0.004], ile=40)
    bocz = pr([(0.20, 3.04, 0.76), (0.245, 3.22, 0.74), (0.26, 3.36, 0.52), (0.27, 3.36, 0.0),
                    (0.27, 3.34, -0.55), (0.265, 3.17, -0.76), (0.25, 2.98, -0.76)],
                   [0.004, 0.047, 0.058, 0.058, 0.055, 0.040, 0.004], ile=40)
    lewe = [bocz]
    # po trzy na bokach głowy, szpicem do pyska
    for y, z1, w in ((2.93, 0.22, 0.062), (2.62, 0.40, 0.078), (2.30, 0.14, 0.056)):
        lewe.append(pr([(0.84, y + 0.05, -0.62), (0.85, y + 0.035, -0.30), (0.85, y - 0.01, -0.02),
                             (0.85, y - 0.05, z1)], [w * 0.75, w, w * 0.66, 0.004], ile=20))
    # małe na policzkach, widoczne z przodu
    for y, x1, w in ((2.43, 0.57, 0.062), (2.17, 0.62, 0.050)):
        lewe.append(pr([(0.85, y, 0.50), (0.82, y, 0.73), (0.70, y + 0.012, 0.76), (x1, y + 0.028, 0.76)],
                       [w, w, w * 0.65, 0.004], ile=14))
    return [sr, *lewe, *[k.lustro() for k in lewe]]


def _ogon(c):
    """Cienki ogon na tych samych kościach co dziś; odcinki poprowadzone po osi dzisiejszych klocków (peleryny)."""
    dol = [(0.115, 0.30, -0.525), (0.32, 0.238, -0.682), (0.54, 0.230, -0.868), (0.75, 0.262, -1.015)]
    gora = [(0.75, 0.262, -1.015), (0.855, 0.365, -1.002), (0.912, 0.520, -0.950), (0.930, 0.640, -0.904),
            (0.937, 0.735, -0.870)]

    def T(V, N):
        return 0.52 + 0.22 * N[:, 1] - 0.10 * B.gl(V[:, 1], 0.4, 0.1)
    for nazwa, kosc, P, r, ile, kap in (("Ogon u nasady", "LowerTorso", W.OGON_NASADA, (0.086, 0.080), 6, (0.5, 0.8)),
                                        ("Ogon nasada", "Tail", dol, (0.080, 0.066), 8, (0.8, 0.8)),
                                        ("Ogon srodek", "TailTip", gora, (0.066, 0.052), 12, (0.8, 0.95))):
        c.dodaj(nazwa, kosc, B.rura(P, np.linspace(r[0], r[1], len(P)), None, "futro", seg=14, ile=ile, kap=kap, T=T))
    c.dodaj("Ogon grot", "TailTip", _grot())


def zbuduj():
    c = B.Cialo()
    c.dodaj("Glowa", "Head", _glowa())
    c.dodaj("Pregi", "Head", *_pregi())
    c.dodaj("Twarz", "Head", *_twarz())
    was = B._wasy()
    c.dodaj("Wasy", "Head", *was, *[k.lustro() for k in was])
    c.para("Rog {}", "Head", _rog())
    W.uszy_kocie(c, wys=0.69, szer=0.335, odch=23.0, futerko="futerko")
    B._tulow(c)
    _ogon(c)
    return c
