# -*- coding: utf-8 -*-
"""KOT-CZŁOWIEK V3 (rudy) — w stylu nowej elfki; wzór: assets/raw/RasyKoty/styl_v3/czlowiek.png. Status: propozycja."""
import numpy as np

from swiat.postacie import koty_ras_v3 as B, koty_ras_v3_wspolne as W

NAZWA = "Kot-Człowiek"
KOLORY = {                                                   # (cień, baza, jasny, światło); render przyciemnia
    "futro": ("E45A0C", "FF8A28", "FFA03E", "FFC684"),
    "prega": ("B84004", "E45A0E", "F26A1A", "FF9048"),
    "mordka": ("EEBE86", "FFE0B2", "FFEDCF", "FFF9EA"),
    "koniec": ("EEBE86", "FFE0B2", "FFEDCF", "FFF9EA"),
    "ucho": ("D86C76", "F8969E", "FFBAB6", "FFDAD2"),
    "koszulka": ("CDB07A", "F3E0B4", "FFF1D2", "FFFDF4"),
    "lamowka": ("9C7A45", "C9A565", "DDBE82", "F0DCAE"),
    "spodenki": ("173F8C", "2A6BD8", "3F86EE", "86B6FF"),
    "oko": ("3A1E0E", "54301A", "6E4224", "9A6034"),
    "zrenica": ("1C0C08", "240F0A", "2C140C", "3A1C10"),
    "biel": ("FFFFFF", "FFFFFF", "FFFFFF", "FFFFFF"),
    "tusz": ("3A1A0A", "5A2A12", "743A1C", "8A5A36"),
    "nos": ("C8506C", "EE7F95", "FBA3B2", "FFD9DE"),
    "rumieniec": ("FF9836", "FF9046", "FC8658", "FC7C66"),     # T: brzeg (jak futro) → środek (róż)
}


WASY = 0.70                                                  # długość końców wąsów


MORDKA = ([1.868, 1.885, 1.92, 1.99, 2.09, 2.20, 2.30, 2.39, 2.46, 2.505, 2.525],
          [0.30, 0.43, 0.525, 0.575, 0.585, 0.535, 0.44, 0.32, 0.20, 0.10, 0.0])
_platek = B.platek                                           # błąd odwróconego środka naprawiony w bazie 24.12.2026


def _owal(x0, y0, rx, ry, m=28, n=2.15):
    c, s = B._se(np.linspace(0, 2 * np.pi, m, endpoint=False), n)
    return np.column_stack([x0 + rx * c, y0 + ry * s])


def _oko(zn):
    """Lewe oko (+X): duże, okrągłe, ciemnobrązowe; ciepły sierp u dołu, duży i mały błysk, krótka powieka.
    zn=-1: wersja do odbicia, żeby oba błyski świeciły z tej samej strony."""
    x0, y0, a, b, zf = 0.395, 2.668, 0.168, 0.182, B.z_twarzy
    cz = [_platek(_owal(x0, y0, a, b), (x0, y0), zf, 0.012, 0.0, "zrenica", 0.4, pier=4)]
    th = np.linspace(np.pi * 1.10, np.pi * 1.90, 15)           # sierp: dolny łuk i płytszy górny
    dol = np.column_stack([x0 + 0.88 * a * np.cos(th), y0 + 0.88 * b * np.sin(th)])
    gora = np.column_stack([dol[::-1, 0], y0 - b * (0.33 + 0.22 * np.sin(np.linspace(0, np.pi, 15)))])[1:-1]
    cz.append(_platek(np.vstack([dol, gora]), (x0, y0 - b * 0.68), zf, 0.018, 0.0, "oko", 0.85, pier=2))
    for dx, dy, r in ((-0.34 * zn, 0.36, 0.34), (0.40 * zn, -0.40, 0.16)):
        xs, ys = x0 + dx * a, y0 + dy * b
        cz.append(_platek(_owal(xs, ys, r * a, r * a, 16, 2.0), (xs, ys), zf, 0.025, 0.0, "biel", 1.0, pier=2))
    th = np.linspace(np.radians(142), np.radians(38), 6)
    g = np.column_stack([x0 + a * 1.02 * np.cos(th), y0 + b * 1.02 * np.sin(th)])
    cz.append(B.kreska(g, [0.004, 0.012, 0.015, 0.015, 0.012, 0.004], zf, 0.014, 0.008, "tusz", 0.3, ile=12))
    return cz


def _rumieniec():
    x, y = 0.545, 2.405
    return _platek(_owal(x, y, 0.135, 0.072, 24, 2.0), (x, y), W.z_przodu, 0.008, 0.0, "rumieniec",
                    lambda X, Y, r: 1.0 - B.gl(r, 0.25, 1.0), pier=5)


def _wasy():
    """Wąsy bazy skrócone: dłuższe końce wchodziły bliżej łuku z wieszaka w zamachu z góry niż dzisiejszy kot."""
    cz = B._wasy()
    for c in cz:
        x = c.V[:, 0]
        c.V[:, 0] = np.where(x > 0.8, 0.8 + (x - 0.8) * WASY, x)
    return cz


def _uszy(c):
    """Uszy kota z miękkim, zaokrąglonym kremowym futerkiem (bez ostrych „zębów”)."""
    R, o = W.uszy_kocie(c, kepka=False)
    kep = []
    for x, dl, kat in ((-0.10, 0.15, 22), (0.0, 0.21, 4), (0.10, 0.13, -18)):
        a = np.radians(kat)
        P = [(x, 0.05, 0.035), (x - np.sin(a) * dl * 0.5, 0.05 + dl * 0.5, 0.075),
             (x - np.sin(a) * dl, 0.05 + dl, 0.06)]
        kep.append(B.rura(np.array(P) @ R.T + o, [0.070, 0.066, 0.030], [0.030, 0.030, 0.016], "koniec", seg=8, ile=5,
                          szer=R @ np.array([1.0, 0, 0]), kap=(0.5, 0.9),
                          T=lambda V, N: 0.66 + 0.24 * B.gl(V[:, 1], 3.25, 3.55)))
    c.para("Ucho kepka {}", "Ear", *kep)


def _pregi_glowy(c):
    """Trzy grube pręgi od czoła przez czubek na górę tyłu i po dwie na bokach."""
    srodek = W.prega([(0, 3.00, 0.76), (0, 3.18, 0.75), (0, 3.37, 0.52), (0, 3.38, 0.0), (0, 3.37, -0.52),
                      (0, 3.12, -0.76), (0, 2.82, -0.76)], [0.004, 0.072, 0.102, 0.105, 0.10, 0.072, 0.004], ile=44)
    bok = [W.prega([(0.25, 3.09, 0.76), (0.265, 3.22, 0.73), (0.28, 3.36, 0.50), (0.28, 3.37, 0.0),
                    (0.28, 3.35, -0.53), (0.27, 3.14, -0.76), (0.26, 2.96, -0.76)],
                   [0.004, 0.054, 0.074, 0.076, 0.074, 0.05, 0.004], ile=40),
           W.prega([(0.62, 2.76, -0.77), (0.84, 2.74, -0.58), (0.86, 2.72, -0.25), (0.86, 2.69, 0.10)],
                   [0.085, 0.125, 0.115, 0.020], ile=22),
           W.prega([(0.62, 2.43, -0.77), (0.84, 2.42, -0.58), (0.86, 2.41, -0.30), (0.86, 2.39, -0.01)],
                   [0.075, 0.112, 0.105, 0.020], ile=22)]
    c.dodaj("Pregi", "Head", srodek, *bok, *[k.lustro() for k in bok])


def _pregi_rak(c):
    """Po dwie pręgi na przedramionach: od przodu przez zewnętrzny bok do tyłu."""
    pr = []
    for y in (1.325, 1.195):
        th = np.radians([105, 65, 20, -25, -70])
        P = [(0.86 + 0.2 * np.cos(t), y + d, 0.2 * np.sin(t)) for t, d in zip(th, (-0.012, 0.004, 0.01, 0.004, -0.012))]
        pr.append(W.prega(P, [0.004, 0.036, 0.042, 0.036, 0.004], rzut=W.na_przedramie, off=0.003, wys=0.006))
    c.para("Pregi reki {}", "LowerArm", *pr)


def zbuduj():
    c = B.Cialo()
    c.dodaj("Glowa", "Head", *W.cofnij([B._czaszka()]))
    _pregi_glowy(c)
    c.dodaj("Twarz", "Head", W.mordka_gladka(*MORDKA), *W.cofnij(W.nad(B._nos_i_usta())), *_oko(1), *[k.lustro() for k in _oko(-1)],
            _rumieniec(), _rumieniec().lustro())
    was = _wasy()
    c.dodaj("Wasy", "Head", *was, *[k.lustro() for k in was])
    _uszy(c)
    B._tulow(c)
    _pregi_rak(c)
    W.ogon_koci(c, pasy_dol=[(0.45, 0.62)], pasy_gora=[(0.12, 0.24), (0.36, 0.48), (0.58, 0.68)], koncowka=0.78)
    return c
