#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Podstawy geometrii makiety (macierze 3 x 3, Rama, Zbior czesci) - wspolne dla makieta.py i miniatury.py.
Wydzielone z makieta.py 28.11.2026 (bez zmian w logice); opis formatu czesci: makieta.py."""
import math

# ------------------------------------------------------------------ macierze 3 × 3 (wiersze)
def _rx(a):
    c, s = math.cos(a), math.sin(a)
    return [[1, 0, 0], [0, c, -s], [0, s, c]]


def _ry(a):
    c, s = math.cos(a), math.sin(a)
    return [[c, 0, s], [0, 1, 0], [-s, 0, c]]


def _rz(a):
    c, s = math.cos(a), math.sin(a)
    return [[c, -s, 0], [s, c, 0], [0, 0, 1]]


def mm(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def mv(a, v):
    return [sum(a[i][k] * v[k] for k in range(3)) for i in range(3)]


def orient(rx=0.0, ry=0.0, rz=0.0):
    """Jak Orientation w Roblox (CFrame.fromOrientation): obrót Y, potem X, potem Z (stopnie)."""
    return mm(mm(_ry(math.radians(ry)), _rx(math.radians(rx))), _rz(math.radians(rz)))


def kolumny(x, y, z):
    """Macierz z osi (prawo, góra, tył) — kolumny, jak CFrame.fromMatrix."""
    return [[x[0], y[0], z[0]], [x[1], y[1], z[1]], [x[2], y[2], z[2]]]


JEDN = orient()


class Rama:
    """Położenie i obrót (dla podzespołów: kłódka, tabliczka, strzałka)."""

    def __init__(self, poz=(0, 0, 0), R=None):
        self.poz = list(poz)
        self.R = R or JEDN

    def razy(self, poz=(0, 0, 0), R=None):
        R = R or JEDN
        p = mv(self.R, list(poz))
        return Rama([self.poz[i] + p[i] for i in range(3)], mm(self.R, R))


def _norm(v):
    d = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / d for x in v]


def _krzyz(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def ku_kamerze(nachylenie_stopnie):
    """Obrót, po którym przód części (−Z, ściana Front) patrzy na kamerę makiety (z góry pod kątem nachylenia)."""
    a = math.radians(nachylenie_stopnie)
    przod = [0.0, math.sin(a), math.cos(a)]          # kierunek do kamery
    tyl = [-x for x in przod]                        # oś Z części (LookVector = −Z = przod)
    gora = _norm(_krzyz(tyl, [1.0, 0.0, 0.0]))       # Y = Z × X
    gora = gora if gora[1] > 0 else [-x for x in gora]
    prawo = _norm(_krzyz(gora, tyl))
    return kolumny(prawo, gora, tyl)


# ------------------------------------------------------------------ zbiór części
class Zbior:
    def __init__(self):
        self.czesci = []

    def dodaj(self, n, r, rama, c, g, rola="akcent", k="Part", s="Block", m="SmoothPlastic", t=0.0, cien=True, **dod):
        R = rama.R
        cf = [round(x, 4) for x in rama.poz] + [round(R[i][j], 6) for i in range(3) for j in range(3)]
        cz = {"n": n, "k": k, "s": s, "r": [round(x, 3) for x in r], "cf": cf, "c": c.upper(), "m": m,
              "t": t, "g": g, "rola": rola, "cien": cien}
        cz.update(dod)
        self.czesci.append(cz)
        return cz

    def blok(self, n, r, poz, c, g, obr=(0, 0, 0), baza=None, **kw):
        baza = baza or Rama()
        return self.dodaj(n, r, baza.razy(poz, orient(*obr)), c, g, **kw)

    def kula(self, n, d, poz, c, g, baza=None, **kw):
        return self.blok(n, (d, d, d), poz, c, g, baza=baza, s="Ball", **kw)

    def walec(self, n, wys, sred, poz, c, g, obr=(0, 0, 0), baza=None, **kw):
        """Walec pionowy (oś Roblox to X — obracamy o 90° wokół Z)."""
        baza = baza or Rama()
        R = mm(orient(*obr), orient(0, 0, 90))
        return self.dodaj(n, (wys, sred, sred), baza.razy(poz, R), c, g, s="Cylinder", **kw)
