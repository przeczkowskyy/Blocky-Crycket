# -*- coding: utf-8 -*-
"""SET KITSUNE — wspólne: paleta z ikon, ogon lisa z płomienną końcówką, płomyk. Status: propozycja.

Reszta brył pochodzi z set_lionheart_ksztalty / set_lionheart_wspolne (import, bez zmian w tamtych plikach)."""
import math

import numpy as np

from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie import set_lionheart_ksztalty as KS

loft = ZG.loft

# kolory o ton cieplejsze niż na ikonie (ZLECENIE_GORY.md: pod światłem gry żółty zielenieje, krem szarzeje).
# Klucze wj/w/wd są też potrzebne W.puch (set_lionheart_wspolne).
P = {
    "w": "F6F2FA", "wj": "FFFFFF", "wd": "D6CDEA", "wc": "A99BC4",              # biel lisa
    "r": "DC421C", "rj": "F46228", "rd": "B02E14", "rc": "7C1C10",              # czerwień kimona
    "k": "C8201C", "kj": "EC3A2A", "kd": "8E1210",                              # czerwony sznur i szarfa
    "o": "E85A1E", "u": "F4866A", "ud": "D65A44",                               # końce i wnętrze uszu
    "z": "FFB036", "zj": "FFD96A", "zd": "D67C26", "zc": "9A4E1A",              # złoto
    "t": "2A2430", "tj": "453D4F", "tc": "17131C",                              # czerń obi i łuczyska
    "n": "24C8BC", "nj": "7CF0E0", "nd": "148E90",                              # turkus lisiego ognia
    "p": "F8E2BC", "pd": "DFC08C",                                              # papier talizmanów
    "br": "8A4420", "brd": "5C2A12",                                            # podeszwa i obcas
}


def _n(v):
    v = np.asarray(v, float)
    d = np.linalg.norm(v)
    return v / d if d > 1e-9 else v


def ogon(S, p0, pa, pb, p1, gr, granica=0.66, zab=0.085, segm=10, pier=15, faza=0.0, tony=("w", "wj", "wd"),
         konc=("n", "nj", "nd")):
    """Puszysty ogon wzdłuż krzywej Béziera p0→p1: gruby w 55% długości, ze szpicem. Końcówka w barwie ognia z ZĘBATĄ
    granicą (płomienne języki z ikony) — zęby są w geometrii pierścienia, więc brzeg barwy jest ostry."""
    P0, PA, PB, P1 = (np.asarray(v, float) for v in (p0, pa, pb, p1))

    def pkt(t):
        u = 1 - t
        return u ** 3 * P0 + 3 * u * u * t * PA + 3 * u * t * t * PB + t ** 3 * P1

    def styczna(t):
        u = 1 - t
        return _n(3 * u * u * (PA - P0) + 6 * u * t * (PB - PA) + 3 * t * t * (P1 - PB))

    def promien(t):
        return gr * float(np.interp(t, [0, 0.12, 0.30, 0.52, 0.68, 0.84, 0.94, 1.0],
                                    [0.34, 0.55, 0.86, 1.0, 0.93, 0.60, 0.29, 0.02]))
    ng = 7                                                        # pierścienie białej części (do granicy włącznie)
    V, F, T = [], [], []
    ts_wszystkie = []
    for j in range(segm):
        zg = granica + (zab if (j + int(faza)) % 2 else -zab) * (1.0 if j % 4 < 2 else 0.7)
        a = [zg * i / (ng - 1) for i in range(ng)]
        b = [zg + (1.0 - zg) * i / (pier - ng) for i in range(1, pier - ng)]
        ts_wszystkie.append(a + b)
    ile = len(ts_wszystkie[0])
    ref = _n(np.cross(styczna(0.4), [0.0, 0.0, 1.0]))
    for i in range(ile):
        for j in range(segm):
            t = ts_wszystkie[j][i]
            Tn = styczna(t)
            A = _n(ref - Tn * np.dot(ref, Tn))
            B = np.cross(Tn, A)
            k = 2 * math.pi * j / segm
            V.append(pkt(t) + (A * math.cos(k) + B * math.sin(k)) * promien(t))
    for i in range(ile - 1):
        for j in range(segm):
            j2 = (j + 1) % segm
            F.append([i * segm + j, i * segm + j2, (i + 1) * segm + j2, (i + 1) * segm + j])
            barwy = konc if i >= ng - 1 else tony
            k = 2 * math.pi * (j + 0.5) / segm
            T.append(barwy[1] if math.sin(k) > 0.75 else (barwy[2] if math.sin(k) < -0.55 else barwy[0]))
    V.append(P1)
    q, o = len(V) - 1, (ile - 1) * segm
    for j in range(segm):
        F.append([o + j, o + (j + 1) % segm, q])
        T.append(konc[0])
    V.append(P0 - styczna(0.0) * gr * 0.2)
    q = len(V) - 1
    for j in range(segm):
        F.append([(j + 1) % segm, j, q])
        T.append(tony[2])
    return KS.siatka(S, V, F, T)


def plomyk(S, c, h, ton="n", jasny="nj", kier=(0.0, 1.0, 0.0), bok=(1.0, 0.0, 0.0), grub=0.3):
    """Płomień o wysokości h od nasady c: trzy języki (środkowy wysoki, dwa boczne niższe), płaski w stronę `bok`."""
    c, K, B = (np.asarray(v, float) for v in (c, kier, bok))
    cz = []
    for dx, dl, w, wyg, t in ((0.0, 1.0, 0.27, 0.14, ton), (-0.24, 0.62, 0.17, -0.20, ton), (0.25, 0.55, 0.15, 0.22, ton),
                              (0.02, 0.50, 0.14, 0.05, jasny)):
        p0 = c + B * (dx * h * 0.5)
        pc = c + B * (dx * h * 1.25) + K * (dl * h * 0.45)
        p1 = c + B * ((dx + wyg) * h) + K * (dl * h)
        wys = 1.35 if t == jasny else 1.0
        cz.append(loft(S, [tuple(np.round(q, 4)) for q in (p0, pc, p1)], [w * h * 0.8, w * h, w * h * 0.05],
                       [w * h * grub * 2 * wys, w * h * grub * 2.2 * wys, w * h * 0.04], t, n=2.0, segm=8,
                       szer=tuple(B), konce=("kopula", "szpic"), kopula=0.5, ile=5, bez_decymacji=True))
    return cz


def tasma(S, pts, r, ton, segm=6, ile=0, plaska=None, **kw):
    """Sznur / wstążka przez punkty (skrót nad loft). Końce domyślnie płasko zamknięte: zaokrąglenie potrajało
    liczbę trójkątów krótkich kresek."""
    kw.setdefault("konce", ("szpic", "szpic"))
    b = r if plaska is None else r * plaska
    return loft(S, [tuple(round(float(v), 4) for v in p) for p in pts], r, b, ton, segm=segm, kopula=0.6,
                ile=ile or max(4, 2 * len(pts) - 1), bez_decymacji=True, **kw)
