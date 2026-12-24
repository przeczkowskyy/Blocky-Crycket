# -*- coding: utf-8 -*-
"""KOT-ORK V3 — w stylu nowej elfki; cechy: assets/raw/RasyKoty/obroty_podstawowe/ork.jpg. Status: propozycja."""
import math

import numpy as np

from swiat.postacie import koty_ras_v3 as B, koty_ras_v3_wspolne as W

NAZWA = "Kot-Ork"
# Tekstura mieści 16 kolumn (B.tekstura: 512 px / 32), więc kolorów nie może być więcej: ogon ma końcówkę „prega”,
# brwi „tusz”, blizna „lamowka”, rzemień „spodenki”, szwy „pas”.
KOLORY = {                                                   # (cień, baza, jasny, światło)
    "futro": ("496624", "6C8E34", "7EA040", "9CBC5A"),
    "prega": ("2C4012", "46611F", "527126", "668A34"),
    "mordka": ("6E8838", "90AC52", "A2BE62", "BCD47E"),
    "ucho": ("374A1A", "4E6427", "62792F", "7C9444"),
    "koszulka": ("CDB07A", "F3E0B4", "FFF1D2", "FFFDF4"),
    "lamowka": ("8A6A3A", "B48E54", "C8A46A", "DEC08A"),
    "spodenki": ("55341A", "7A4E2C", "8E5E38", "B07C50"),
    "pas": ("321D10", "4C2D18", "623C22", "86583A"),
    "klamra": ("6E7886", "B4BECB", "DCE4EC", "FFFFFF"),
    "oko": ("B8B296", "E0DABC", "ECE7CC", "FFFCEA"),
    "zrenica": ("1C0E06", "2C180A", "3A2210", "4A2E18"),
    "biel": ("FFFFFF", "FFFFFF", "FFFFFF", "FFFFFF"),
    "tusz": ("1E2408", "2C340E", "3A4416", "4E5A22"),
    "nos": ("A85C62", "D98A8A", "E8A2A0", "F8C4BE"),
    "kiel": ("C4B490", "EFE3C0", "FFF6DC", "FFFFF4"),
    "wlosy": ("0C0A0A", "1E1A18", "34302E", "6A625E"),
}


# =========================================================================== twarz
def _zp(x, y):
    """W.z_przodu dla B.kreska, która pyta o pojedynczy punkt i chce liczby."""
    z = W.z_przodu(x, y)
    return z[0] if np.ndim(x) == 0 else z


def _oko_orka(x0, zn):
    """Kremowe oko z dużą brązową źrenicą i ciężką powieką pod kątem; błyski na źrenicy."""
    y0, a, b = 2.675, 0.172, 0.158
    cz = W.oko(x0, y0, a, b, zrenica=(0.52, 0.74, 2.4), powieka=(0.50, 15), blyski=False, dol=0.92)
    if zn < 0:
        cz = [k.lustro() for k in cz]
    for dx, dy, rx, ry in ((-0.034, 0.012, 0.030, 0.028), (0.036, -0.060, 0.016, 0.015)):
        xs, ys = zn * x0 + dx, y0 + dy
        th = np.linspace(0, 2 * np.pi, 10, endpoint=False)
        K = np.column_stack([xs + rx * np.cos(th), ys + ry * np.sin(th)])
        cz.append(B.platek(K, (xs, ys), B.z_twarzy, 0.028, 0.0, "biel", 1.0, pier=1))
    return cz


def _brew():
    br = B.kreska([(0.135, 2.768), (0.25, 2.815), (0.42, 2.882), (0.54, 2.918), (0.635, 2.905)],
                  [0.048, 0.072, 0.068, 0.050, 0.012], B.z_twarzy, 0.006, 0.014, "tusz",
                  0.40, ile=14)
    return [br, br.lustro()]


def _pysk():
    """Nos, usta wygięte w dół i dwa grube kły z dolnej wargi."""
    zf = _zp
    nos = B._nos_i_usta()[0]
    cz = [nos, B.kreska([(0, 2.40), (0, 2.325)], [0.013, 0.013], zf, 0.004, 0.010, ile=4)]
    for zn in (1, -1):
        luk = [(0, 2.322), (zn * 0.10, 2.305), (zn * 0.21, 2.268), (zn * 0.31, 2.205), (zn * 0.385, 2.120)]
        cz.append(B.kreska(luk, [0.019, 0.024, 0.024, 0.021, 0.007], zf, 0.004, 0.012, "zrenica", 0.4, ile=14))
    W.nad(cz)
    cz.append(B.kreska([(-0.085, 2.135), (0, 2.150), (0.085, 2.135)], [0.005, 0.016, 0.005], zf, 0.010, 0.006, "futro",
                       0.30, ile=8))                                 # cień dolnej wargi
    return cz


def _kiel(zn):
    """Krótki, gruby kieł z dolnej wargi — tam, gdzie dziś (x ±0,31), więc osłony podbródka wyglądają jak dziś."""
    P = []
    for x, y, o in ((0.280, 2.135, -0.010), (0.290, 2.200, 0.009), (0.305, 2.270, 0.022), (0.325, 2.335, 0.012)):
        P.append((zn * x, y, float(_zp(zn * x, y)) + o))
    return B.rura(P, [0.072, 0.066, 0.043, 0.007], [0.052, 0.048, 0.032, 0.006], "kiel", seg=10, ile=8,
                  kap=(0.5, 0.6), T=lambda V, N: 0.55 + 0.30 * N[:, 1] + 0.30 * B.gl(V[:, 1], 2.17, 2.31))


def _blizna():
    zf = _zp
    cz = [B.kreska([(0.475, 2.385), (0.545, 2.440), (0.610, 2.515)], [0.004, 0.019, 0.004], zf, 0.006, 0.010, "lamowka",
                   0.75, ile=9)]
    for x, y in ((0.522, 2.424), (0.573, 2.470)):
        cz.append(B.kreska([(x - 0.026, y + 0.028), (x + 0.026, y - 0.028)], [0.008, 0.008], zf, 0.006, 0.010, "lamowka",
                           0.70, ile=4))
    return cz


def _splaszcz_pysk(czesci, z0=0.755, k=0.30):
    """Dzisiejszy kot-ork ma pysk płaski, a osłony podbródka (kaptur, hełm ninja, rechotek) siedzą tuż przed nim:
    dolną część twarzy (poniżej nosa) ściskamy w głąb. Ten sam przelicznik dla czaszki i płatków, więc nic się nie przebija."""
    for c in czesci:
        V = c.V.copy()
        waga = B.gl(V[:, 1], 2.45, 2.37) * B.gl(V[:, 2], 0.0, 0.3)
        V[:, 2] -= waga * np.maximum(V[:, 2] - z0, 0) * (1 - k)
        c.V = V


# =========================================================================== uszy
def _ucho(c, strona, naciecie=False, wys=0.56, szer=0.375, odch=21.0, obrot=18.0, o=(0.60, 3.24, -0.13)):
    """Niskie, szerokie ucho (metoda W.uszy_kocie, gęstsze w pionie); `naciecie` = gładki wrąb na zewnętrznym brzegu."""
    R, o = B.obr(z=-odch) @ B.obr(y=obrot), np.asarray(o, float)
    nv, nu = 25, 13
    v = np.linspace(0, 1, nv) ** 0.9
    sr = 0.02 + 0.07 * v ** 1.5
    w = szer * (1 - 0.06 * (1 - B.gl(v, 0, 0.25))) * (1 - v ** 1.9) ** 0.80 + 0.024
    yy = -0.02 + wys * v
    gleb, wkl = 0.205 * (1 - v) ** 0.75 + 0.040, 0.110 * (1 - v) ** 0.6
    wrab = np.clip(1 - np.abs(v - 0.56) / 0.17, 0, 1) ** 0.8 if naciecie else np.zeros(nv)

    def x_(u, i):
        u = np.asarray(u, float)
        return sr[i] + w[i] * u * (1 - 0.92 * wrab[i] * B.gl(u, 0.0, 0.9))

    def przod(u, i):
        return 0.115 - 0.05 * v[i] - wkl[i] * np.cos(np.clip(np.abs(u) / 0.86, 0, 1) * np.pi / 2) ** 0.8 \
            - 0.05 * B.gl(np.abs(u), 0.88, 1.0)
    rz = []
    for i in range(nv):
        u = np.sin(np.linspace(-np.pi / 2, np.pi / 2, nu))
        f = np.column_stack([x_(u, i), np.full(nu, yy[i]), przod(u, i)])
        ub = u[::-1][1:-1]
        t = np.column_stack([x_(ub, i), np.full(nu - 2, yy[i]),
                             0.06 - 0.05 * v[i] - gleb[i] * np.sqrt(np.clip(1 - ub ** 2, 0, 1))])
        rz.append(np.vstack([f, t]))
    m = len(rz[0])
    V = np.vstack(rz + [[[sr[-1], yy[-1] + 0.018, 0.03]], [[0.02, -0.05, 0.0]]])
    F = B.krata(nv, m, True)
    for j in range(m):
        j2 = (j + 1) % m
        F += [((nv - 1) * m + j, (nv - 1) * m + j2, len(V) - 2), (j2, j, len(V) - 1)]
    T = np.concatenate([np.full(m, 0.44 + 0.18 * v[i]) for i in range(nv)] + [[0.6], [0.3]])
    musz = B.Czesc(V @ R.T + o, F, "futro", T)
    ii = [i for i in range(nv) if 0.03 < v[i] < 0.86]
    V, T = [], []
    for i in ii:
        for u in np.linspace(-0.72, 0.72, 7):
            V.append((float(x_(u, i)), yy[i], float(przod(u, i)) + 0.014))
            T.append(0.30 + 0.45 * abs(u) + 0.20 * v[i])
    srodek = B.Czesc(np.array(V) @ R.T + o, B.krata(len(ii), 7, False), "ucho", T, zewn=(0, 0, 1))
    kep = []
    for x, dl, kat in ((-0.14, 0.14, 14), (-0.05, 0.19, 2), (0.05, 0.13, -12)):
        a = math.radians(kat)
        P = [(x, 0.03, 0.03), (x + 0.02 - math.sin(a) * dl * 0.5, 0.03 + dl * 0.55, 0.085),
             (x + 0.03 - math.sin(a) * dl, 0.03 + dl, 0.055)]
        kep.append(B.rura(np.array(P) @ R.T + o, [0.062, 0.052, 0.004], [0.028, 0.026, 0.003], "futro", seg=5, ile=4,
                          szer=R @ np.array([1.0, 0, 0]), kap=(0.3, 0),
                          T=lambda V, N: 0.72 + 0.26 * B.gl(V[:, 1], 3.28, 3.6)))
    kosc, lit = ("LeftEar", "L") if strona > 0 else ("RightEar", "P")
    for nazwa, lista in (("Ucho %s", [musz]), ("Ucho srodek %s", [srodek]), ("Ucho kepka %s", kep)):
        c.dodaj(nazwa % lit, kosc, *[k if strona > 0 else k.lustro() for k in lista])


# =========================================================================== kok
def _kok(c):
    """Mały kok z pasm włosów zwiniętych w kulkę, rzemień z węzłem i luźnym końcem. Mieści się w dzisiejszym koku."""
    s = np.array([0, 3.748, -0.12])
    r = np.array([0.192, 0.182, 0.190])

    def T(V, N):
        return 0.28 + 0.24 * N[:, 1] + 0.42 * np.exp(-((V[:, 1] - 3.855) / 0.050) ** 2) * B.gl(N[:, 2], -0.1, 0.8)
    kok = [B.bryla(s, r * 0.92, "wlosy", n=2.1, seg=16, pier=10, T=T)]
    for i, (ox, oz, t0) in enumerate(((68, 0, 0.0), (38, 34, 1.9), (30, -40, 3.6), (8, 14, 0.9), (-20, -18, 2.7),
                                      (80, 55, 4.4), (55, -68, 5.3))):
        R = B.obr(y=i * 23) @ B.obr(x=ox, z=oz)
        th = t0 + np.linspace(0, 1.45 * np.pi, 9)
        P = np.column_stack([np.cos(th), np.zeros(9), np.sin(th)]) @ R.T
        rad = np.array([0.008, 0.030, 0.040, 0.044, 0.045, 0.044, 0.040, 0.030, 0.006])
        kok.append(B.rura(s + P * r * 0.97, rad, rad * 0.72, "wlosy", seg=7, ile=14, norm=P, kap=(0, 0), T=T))
    c.dodaj("Kok", "Head", *kok)
    c.dodaj("Kok nasada", "Head", B.rura([(0, 3.33, -0.12), (0, 3.43, -0.12), (0, 3.52, -0.12), (0, 3.60, -0.12)],
                                         [0.17, 0.12, 0.085, 0.10], None, "wlosy", seg=14, kap=(0, 0.3),
                                         T=lambda V, N: 0.34 + 0.25 * N[:, 1]))
    th = np.linspace(0, 2 * np.pi, 19)
    sz = []
    for y in (3.510, 3.553):
        P = np.column_stack([0.108 * np.cos(th), y + 0.006 * np.sin(3 * th), -0.12 + 0.108 * np.sin(th)])
        sz.append(B.rura(P, 0.025, None, "spodenki", seg=7, szer=(0, 1, 0), kap=(0, 0),
                         T=lambda V, N: 0.55 + 0.30 * N[:, 1]))
    sz.append(B.bryla((0.068, 3.532, -0.028), (0.042, 0.040, 0.034), "spodenki", seg=10, pier=6, T=0.7))
    for x1, y1, z1 in ((0.135, 3.415, 0.070), (0.045, 3.400, 0.105)):
        sz.append(B.rura([(0.068, 3.528, -0.022), ((0.068 + x1) / 2, 3.490, 0.050), (x1, y1, z1)],
                         [0.022, 0.020, 0.012], [0.014, 0.012, 0.008], "spodenki", seg=6, ile=6, kap=(0.2, 0.6), T=0.6))
    c.dodaj("Sznurek", "Head", *sz)


# =========================================================================== strój
def _stroj(c):
    """Koszulka wpuszczona w spodenki, szwy, skórzany pas ze szlufkami i srebrną klamrą."""
    for k in c.s["Koszulka"]["cz"]:                                # dół koszulki schowany pod pasem
        t = B.gl(k.V[:, 1], 1.20, 1.06)
        k.V = k.V * np.column_stack([1 - 0.052 * t, np.ones(len(t)), 1 - 0.060 * t])
    ys = [0.965, 1.00, 1.06, 1.10, 1.30, 1.55, 1.74, 1.83, 1.875]
    zf = B._przekroj(None, ys, [0.735, 0.748, 0.742, 0.712, 0.672, 0.672, 0.668, 0.610, 0.500],
                     [0.555, 0.568, 0.562, 0.535, 0.505, 0.505, 0.500, 0.455, 0.370], 3.6)
    szwy = []

    def szew(x, y, kat, dl=0.040, ff=zf):
        a = math.radians(kat)
        d = np.array([math.cos(a), math.sin(a)]) * dl
        szwy.append(B.kreska([(x - d[0], y - d[1]), (x + d[0], y + d[1])], [0.010, 0.010], ff, 0.012, 0.012, "pas", 0.6,
                             ile=4))
    for zn in (1, -1):
        for x, y, kat in ((0.175, 1.790, 32), (0.110, 1.690, 40)):         # przy dekolcie, w poprzek lamówki
            szew(zn * x, y, zn * kat, 0.048)
        linia = [(zn * 0.430, 1.800), (zn * 0.485, 1.705), (zn * 0.515, 1.610)]   # wszycie rękawa
        szwy.append(B.kreska(linia, [0.007, 0.007, 0.005], zf, 0.008, 0.008, "lamowka", 0.5, ile=9))
        for x, y, kat in ((0.452, 1.762, 28), (0.492, 1.686, 18), (0.510, 1.622, 8)):
            szew(zn * x, y, zn * kat)
    c.dodaj("Koszulka", "UpperTorso", *szwy)

    n, a, b = 3.6, 0.718, 0.547
    yp = [0.932, 0.945, 0.975, 1.025, 1.055, 1.068]
    pas = B.rura([(0, y, 0) for y in yp], [a - .030, a - .004, a, a, a - .004, a - .030],
                 [b - .030, b - .004, b, b, b - .004, b - .030], "pas", n=n, seg=40, kap=(0.01, 0.01),
                 T=lambda V, N: 0.46 + 0.30 * N[:, 1] + 0.10 * B.gl(V[:, 2], 0.2, 0.55))
    zp = B._przekroj(None, [0.93, 1.07], [a, a], [b, b], n)
    cz = [pas]
    for y in (0.952, 1.048):                                       # przeszycia pasa
        for zn in (1, -1):
            cz.append(B.kreska([(zn * x, y) for x in (0.20, 0.34, 0.48, 0.60)], [0.0045] * 4, zp, 0.002, 0.004,
                               "lamowka", 0.7, ile=10))
    for x in (-0.47, 0.34):                                        # szlufki
        cz.append(B.bryla((x, 1.0, float(zp(x, 1.0)) + 0.004), (0.036, 0.082, 0.020), "pas", n=4.0, seg=10, pier=6,
                          T=0.75))
    for x in (0.215, 0.265):                                       # dziurki w wolnym końcu
        cz.append(B.bryla((x, 1.0, float(zp(x, 1.0)) + 0.002), (0.013, 0.013, 0.008), "zrenica", seg=8, pier=4, T=0.3))
    T = lambda V, N: 0.45 + 0.40 * N[:, 1] + 0.30 * np.exp(-((V[:, 0] + V[:, 1] - 0.92) / 0.05) ** 2)
    zk = b + 0.020
    for x, y, hx, hy in ((0.0, 1.074, 0.135, 0.026), (0.0, 0.926, 0.135, 0.026),
                         (-0.110, 1.0, 0.028, 0.092), (0.110, 1.0, 0.028, 0.092)):
        cz.append(B.bryla((x, y, zk), (hx, hy, 0.022), "klamra", n=4.0, seg=14, pier=8, T=T))
    cz.append(B.bryla((0.040, 1.0, zk + 0.008), (0.085, 0.016, 0.014), "klamra", n=3.0, seg=10, pier=6, T=T))
    c.dodaj("Pas", "LowerTorso", *cz)


def zbuduj():
    c = B.Cialo()
    c.dodaj("Glowa", "Head", B._czaszka())
    pr = [W.prega([(0, 2.90, 0.76), (0, 3.12, 0.75), (0, 3.36, 0.56), (0, 3.36, 0.16)], [0.004, 0.055, 0.075, 0.035])]
    bok = [W.prega([(0.24, 3.04, 0.76), (0.29, 3.21, 0.72), (0.34, 3.36, 0.52), (0.35, 3.36, 0.22)],
                   [0.004, 0.046, 0.062, 0.028]),
           W.prega([(0.85, 2.60, 0.02), (0.85, 2.565, 0.42), (0.76, 2.535, 0.72), (0.63, 2.515, 0.77)],
                   [0.062, 0.055, 0.028, 0.004]),
           W.prega([(0.85, 2.34, 0.02), (0.85, 2.315, 0.42), (0.77, 2.29, 0.72), (0.65, 2.27, 0.77)],
                   [0.060, 0.052, 0.026, 0.004])]
    c.dodaj("Pregi", "Head", *pr, *bok, *[k.lustro() for k in bok])
    mor = W.mordka([(0, 2.45), (0.22, 2.43), (0.42, 2.31), (0.55, 2.10), (0.52, 1.93), (0.28, 1.885), (0, 1.88),
                    (-0.28, 1.885), (-0.52, 1.93), (-0.55, 2.10), (-0.42, 2.31), (-0.22, 2.43)], (0, 2.15),
                   T=lambda x, y, r: 0.52 + 0.14 * B.gl(y, 2.0, 2.35) - 0.10 * B.gl(r, 0.7, 1.0))
    c.dodaj("Twarz", "Head", mor, *_pysk(), *_oko_orka(0.385, 1), *_oko_orka(0.385, -1), *_brew(), *_blizna())
    for zn, lit in ((1, "L"), (-1, "P")):                          # osobne siatki, jak dziś „Kiel L/P”
        c.dodaj("Kiel " + lit, "Head", _kiel(zn))
    _splaszcz_pysk(c.s["Glowa"]["cz"] + c.s["Twarz"]["cz"])
    was = B._wasy()[1:]                                           # po dwa wąsy, jak na wzorze
    for w in was:                                                 # krótsze, do dzisiejszych: łuk z wieszaka je mijał o włos
        w.V = w.V - np.outer(np.maximum(w.V[:, 0] - 0.665, 0) * 0.25, [1.0, 0, 0])
    c.dodaj("Wasy", "Head", *was, *[k.lustro() for k in was])
    _ucho(c, 1)
    _ucho(c, -1, naciecie=True)
    _kok(c)
    B._tulow(c)
    _stroj(c)
    W.ogon_koci(c, r=(0.092, 0.108, 0.116, 0.120, 0.122, 0.118, 0.108),
                pasy_dol=[(0.20, 0.36), (0.62, 0.78)], pasy_gora=[(0.12, 0.25), (0.40, 0.53), (0.68, 0.80)], koncowka=0.90,
                kolor_konca="prega")
    return c
