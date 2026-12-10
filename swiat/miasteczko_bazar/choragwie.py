#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chorągwie ze złotą łapką na murach od strony placu (styl jasnej sali, zlecenie Pawła 9.12.2026 — „znaki
rozpoznawcze: chorągwie z łapką”; w jego makiecie wiszą na murach, wieżach i domach).

Na każdym odcinku muru („Kamień muru”) co ok. 10 st, na licu zwróconym do środka pola gry, wisi chorągiew: złoty drążek,
płat w kolorze dachów sali z brązowym konturem, jaskółczy ogon u dołu i złota łapka (poduszka i cztery palce jako krążki).
Tylko tam, gdzie lico jest w polu gry i przed nim jest pusto (żadna część nie stoi bliżej niż 1,2 st). Bez kolizji.
Dopisuje części na końcu sceny (świat), bez losowania.
"""
import math

from swiat.miasteczko_bazar.zapory import _aabb

ZLOTO, TUSZ = "F2C23C", "6B4220"
KOLORY = ("DC4A44", "5677B8", "2FA896", "8E6BD8")
ODSTEP = 10.0
SKALA = 1.4       # chorągiew 2,5 × 4 st — czytelna z kamery na telefonie


def dodaj(czesci, grupy, materialy, srodek, pole, flagi=1):
    """srodek = (x, z) środka pola gry; pole = (x0, x1, z0, z1). Zwraca liczbę chorągwi."""
    smooth = materialy.index("SmoothPlastic")
    przeszkody = [(_aabb(c), id(c)) for c in czesci if c[13] < 0.98 and not grupy[c[1]].endswith("/Zielsko")
                  and not c[14].endswith((" kontur", " gont"))]          # kontur obróconego muru nie zasłania lica
    nowe, n = [], 0
    k = 0
    for c in list(czesci):
        if c[14] != "Kamień muru" or abs(c[5]) > 0.02 or abs(c[7]) > 0.02:   # kąty w radianach
            continue
        ry = c[6]                                        # radiany (10.12.2026: było radians(radiany))
        nx, nz = math.sin(ry), math.cos(ry)              # lokalne +Z w świecie
        tx, tz = math.cos(ry), -math.sin(ry)             # lokalne +X w świecie
        L, H, T = c[8], c[9], c[10]
        zn = 1.0 if (srodek[0] - c[2]) * nx + (srodek[1] - c[4]) * nz > 0 else -1.0
        ile = max(1, int(L // ODSTEP))
        for j in range(ile):
            u = -L / 2.0 + (j + 0.5) * L / ile
            fx = c[2] + tx * u + zn * nx * (T / 2.0)
            fz = c[4] + tz * u + zn * nz * (T / 2.0)
            if not (pole[0] < fx < pole[1] and pole[2] < fz < pole[3]):
                continue
            y_gora = c[3] + H / 2.0 - 0.7
            # pusto przed licem: skrzynka 3,4 × 5 × 1,2 st
            bx = [fx + tx * a + zn * nx * b for a in (-1.7, 1.7) for b in (0.05, 1.2)]
            bz = [fz + tz * a + zn * nz * b for a in (-1.7, 1.7) for b in (0.05, 1.2)]
            x0, x1, z0, z1 = min(bx), max(bx), min(bz), max(bz)
            y0, y1 = y_gora - 5.0, y_gora
            if any(b[0] < x1 and b[1] > x0 and b[2] < z1 and b[3] > z0 and b[4] < y1 and b[5] > y0 and i != id(c)
                   for b, i in przeszkody):
                continue
            kol = KOLORY[k % len(KOLORY)]
            k += 1
            n += 1

            def p(a, y, b):                                  # a wzdłuż muru, b od lica w stronę placu
                return (fx + tx * a + zn * nx * b, y, fz + tz * a + zn * nz * b)

            def blok(nazwa, a, y, b, sx, sy, sz, kolor):
                x, yy, z = p(a, y, b)
                nowe.append([0, c[1], x, yy, z, 0.0, c[6], 0.0, sx, sy, sz, kolor, smooth, 0.0, nazwa, flagi])

            def krazek(nazwa, a, y, b, d, kolor):
                x, yy, z = p(a, y, b)
                ryk = c[6] - 90.0 if zn > 0 else c[6] + 90.0
                nowe.append([2, c[1], x, yy, z, 0.0, ryk, 0.0, 0.08, d, d, kolor, smooth, 0.0, nazwa, flagi])

            S = SKALA
            yc = y_gora - 1.55 * S
            blok("Chorągiew drążek", 0, y_gora, 0.3, 2.4 * S, 0.24, 0.24, ZLOTO)
            blok("Chorągiew kontur", 0, yc, 0.16, 1.8 * S + 0.24, 2.9 * S + 0.24, 0.06, TUSZ)
            blok("Chorągiew płat", 0, yc, 0.22, 1.8 * S, 2.9 * S, 0.1, kol)
            blok("Chorągiew ogon", -0.5 * S, yc - 1.75 * S, 0.22, 0.8 * S, 0.6 * S, 0.1, kol)
            blok("Chorągiew ogon", 0.5 * S, yc - 1.75 * S, 0.22, 0.8 * S, 0.6 * S, 0.1, kol)
            blok("Chorągiew rant", 0, yc + 1.2 * S, 0.32, 1.8 * S - 0.06, 0.2, 0.06, ZLOTO)
            krazek("Chorągiew łapka", 0, yc - 0.25 * S, 0.3, 0.78 * S, ZLOTO)
            for dx, dy in ((-0.42, 0.28), (-0.15, 0.48), (0.15, 0.48), (0.42, 0.28)):
                krazek("Chorągiew łapka palec", dx * S, yc + (dy - 0.25) * S, 0.3, 0.3 * S, ZLOTO)
    czesci.extend(nowe)
    return n
