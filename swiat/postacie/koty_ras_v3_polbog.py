# -*- coding: utf-8 -*-
"""KOT-PÓŁBÓG V3 (złoty) — w stylu nowej elfki; wzór: assets/raw/RasyKoty/styl_v3/polbog.png. Status: propozycja.

Cechy: złote futro z pręgami, turkusowe oczy z jasną pionową źrenicą, znak słońca na czole, aureola (gładki torus
w dzisiejszym położeniu), biała koszulka ze złotą lamówką, ciemniejsze złotobrązowe spodenki, ogon z jasną końcówką.
"""
import math

import numpy as np

from swiat.postacie import koty_ras_v3 as B, koty_ras_v3_wspolne as W

NAZWA = "Kot-Półbóg"
KOLORY = {                                                   # (cień, baza, jasny, światło)
    "futro": ("D2930E", "F2C230", "FFD445", "FFE684"),
    "prega": ("A9700A", "CF9416", "DCA41E", "EEC048"),
    "mordka": ("E8C460", "FFE58A", "FFEEAA", "FFF8D4"),
    "koniec": ("E8CC78", "FFEBA4", "FFF3C4", "FFFBE6"),
    "ucho": ("A86E38", "C98A4A", "DCA868", "EECB94"),
    "koszulka": ("C4C0CC", "F4F1EA", "FCFAF5", "FFFFFF"),
    "lamowka": ("8A5A08", "BE8610", "D49C1C", "F0C04C"),
    "spodenki": ("644006", "96640C", "AC7814", "C8942C"),
    "oko": ("08BCB4", "14E4D4", "48F4E2", "B4FFF2"),
    "biel": ("FFFFFF", "FFFFFF", "FFFFFF", "FFFFFF"),
    "zrenica": ("D8FFFA", "E8FFFC", "F4FFFE", "FFFFFF"),
    "tusz": ("4A2C08", "6E4410", "865818", "9C7030"),
    "nos": ("A8603C", "D08A62", "E2A47C", "F4C8A4"),
    "aureola": ("FFA800", "FFC400", "FFD414", "FFE65A"),
}


def _aureola(R=0.66, r=0.042, y=4.37, pochyl=0.32, n=56, m=10):
    """Zamknięty torus bez szwu (wierzchołki wspólne w obu kierunkach), położenie i pochylenie jak dziś."""
    V, F = [], []
    nachyl = np.array([0.0, 1.0, pochyl]) / math.hypot(1.0, pochyl)          # normalna płaszczyzny pierścienia
    for i in range(n):
        a = 2 * math.pi * i / n
        p = np.array([R * math.cos(a), y - pochyl * R * math.sin(a), R * math.sin(a)])
        prom = B._n(p - np.array([0.0, y, 0.0]))
        for j in range(m):
            f = 2 * math.pi * j / m
            V.append(p + r * (math.cos(f) * prom + math.sin(f) * nachyl))
    for i in range(n):
        for j in range(m):
            a, b = i * m + j, i * m + (j + 1) % m
            c, d = ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j
            F += [(a, b, c), (a, c, d)]
    return B.Czesc(np.array(V), F, "aureola", lambda V, N: 0.70 + 0.20 * N[:, 1])


def _slonce(y=3.015, r=0.052):
    """Znak słońca: kółko i osiem krótkich promieni, płasko na czole."""
    kat = np.linspace(0, 2 * np.pi, 16, endpoint=False)
    cz = [B.platek(np.column_stack([r * np.cos(kat), y + r * np.sin(kat)]), (0, y), W.z_przodu, 0.012, 0.0, "prega",
                   0.12, pier=2)]
    for i in range(8):
        a = i * math.pi / 4
        u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        s = np.array([0.0, y])
        k = [s + u * (r + 0.018) + v * 0.019, s + u * (r + 0.072), s + u * (r + 0.018) - v * 0.019, s + u * (r + 0.010)]
        cz.append(B.platek(np.array(k), s + u * (r + 0.032), W.z_przodu, 0.012, 0.0, "prega", 0.12, pier=1))
    return cz


def _oko(x0=0.395, y0=2.675, a=0.170, b=0.200, zn=1):
    """Lewe oko (+X): turkusowa plama w ciemnozłotej obwódce, wąska biaława pionowa źrenica, mały błysk, spokojna
    prawie pozioma powieka."""
    zf = B.z_twarzy
    powieka = (0.80, 3.0)
    cz = W.oko(x0, y0, a, b, zrenica=None, powieka=powieka, blyski=False, n=2.4, dol=0.70)

    for k, t in zip([k for k in cz if k.kolor == "oko"], (0.68, 1.0)):     # jaśniej niż zwykłe oko: ma „świecić”
        k.T = np.full(len(k.V), t)

    def owal(xs, ys, rx, ry, nn, m=20):
        c, s = B._se(np.linspace(0, 2 * np.pi, m, endpoint=False), nn)
        return np.column_stack([xs + rx * c, ys + ry * s])
    obw = owal(x0, y0, a * 1.10, b * 1.09, 2.4, 24)
    linia = y0 + b * powieka[0] + math.tan(math.radians(powieka[1])) * (obw[:, 0] - x0)
    obw[:, 1] = np.minimum(obw[:, 1], linia)
    cz.insert(0, B.platek(obw, (x0, y0 - b * 0.2), zf, 0.007, 0.0, "prega", 0.2, pier=3))
    cz.append(B.platek(owal(x0, y0 - 0.012, a * 0.19, b * 0.56, 2.0), (x0, y0 - 0.012), zf, 0.023, 0.0, "zrenica", 1.0,
                       pier=1))
    g = (x0 + zn * a * 0.46, y0 + b * 0.36)
    cz.append(B.platek(owal(g[0], g[1], a * 0.15, b * 0.13, 2.4, 12), g, zf, 0.028, 0.0, "biel", 1.0, pier=1))
    return cz


def _zlote_brzegi(c, siatka, ponizej):
    """Dolny pas siatki (rękaw, koszulka) przemalowany na złoto — bez nowej geometrii, więc nic nie wystaje."""
    cz = c.s[siatka]["cz"]
    k = cz[0]
    dol = (k.V[k.F][:, :, 1] <= ponizej).all(axis=1)
    zloty, reszta = B.copy.copy(k), B.copy.copy(k)
    zloty.F, zloty.kolor, zloty.T = k.F[dol], "lamowka", np.full(len(k.V), 0.55)
    reszta.F = k.F[~dol]
    for x, f in ((zloty, zloty.F), (reszta, reszta.F)):      # tylko użyte wierzchołki
        uzyte = np.unique(f)
        x.V, x.T, x.F = x.V[uzyte], x.T[uzyte], np.searchsorted(uzyte, f)
    cz[0:1] = [reszta, zloty]


def zbuduj():
    def prega(P, w, **k):                                    # płasko i matowo: wypukłe świeciły jak lakier
        return W.prega(P, w, off=0.005, wys=0.008, T=0.42, **k)
    c = B.Cialo()
    c.dodaj("Glowa", "Head", *W.cofnij([B._czaszka()]))
    # trzy pręgi: od czoła (nad znakiem słońca) przez czubek na tył
    pr = [prega([(0, 3.14, 0.76), (0, 3.30, 0.68), (0, 3.36, 0.45), (0, 3.36, -0.35), (0, 3.22, -0.74),
                   (0, 3.00, -0.76)], [0.004, 0.066, 0.064, 0.062, 0.05, 0.004], ile=30)]
    bok = [prega([(0.28, 3.13, 0.76), (0.30, 3.29, 0.68), (0.30, 3.36, 0.45), (0.30, 3.36, -0.30),
                    (0.29, 3.20, -0.74)], [0.004, 0.052, 0.052, 0.048, 0.004], ile=26),
           prega([(0.86, 2.52, 0.12), (0.86, 2.50, 0.48), (0.73, 2.47, 0.74), (0.60, 2.46, 0.78)],
                   [0.040, 0.052, 0.034, 0.004]),
           prega([(0.86, 2.30, 0.14), (0.86, 2.27, 0.48), (0.74, 2.24, 0.73), (0.63, 2.22, 0.77)],
                   [0.036, 0.046, 0.030, 0.004])]
    c.dodaj("Pregi", "Head", *pr, *bok, *[k.lustro() for k in bok])
    mor = W.mordka_gladka([1.868, 1.885, 1.93, 2.00, 2.10, 2.20, 2.30, 2.38, 2.43, 2.465, 2.48],
                          [0.26, 0.38, 0.47, 0.505, 0.51, 0.475, 0.40, 0.30, 0.20, 0.10, 0.0])
    brwi = W.lata((0.43, 3.035, 0.76), 0.098, 0.046, kat=18, kolor="mordka", nierowno=0.0, T=0.6)
    c.dodaj("Twarz", "Head", mor, *W.cofnij(W.nad(B._nos_i_usta())), *_slonce(), brwi, brwi.lustro(), *_oko(),
            *[k.lustro() for k in _oko(zn=-1)])
    c.dodaj("Aureola", "Head", _aureola())
    W.uszy_kocie(c, futerko="koniec")
    B._tulow(c)
    for k in c.s["Koszulka"]["cz"][2:4]:                    # brzeg dekoltu (w bazie jasny) → złoty
        k.kolor, k.T = "lamowka", np.full(len(k.V), 0.55)
    _zlote_brzegi(c, "Koszulka", 1.061)
    for s in ("Rekaw|L", "Rekaw|P"):
        _zlote_brzegi(c, s, 1.601)
    W.ogon_koci(c, koncowka=0.72)
    return c
