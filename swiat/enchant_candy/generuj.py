#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PODGLĄD scenki enchantu w stylu Candy Sky — scenografia (Paweł 9.12.2026: „przerób naszą animację maga pod ten
styl… nie dodawaj do gry, tylko zrób poglądową, jak by mogła wyglądać animacja enchantu w takim stylu”).

    python -B swiat/enchant_candy/generuj.py                   # → czesci.json
    python tools/studio_buduj.py swiat/enchant_candy/czesci.json
    python -B swiat/enchant_candy/pokaz.py kadry               # mag, miecz i efekty (scenka.luau) + 4 kadry
    python -B swiat/enchant_candy/pokaz.py graj                # odegranie całej scenki w Studio (Edit)

Scenografia to kącik sklepu maga jak na referencji (`assets/makiety/enchant-candy/00_referencja.jpg`): lada z miodowego
drewna z cienkim konturem, półki z kolorowymi miksturami i zwojami, dzban ze zwojami na pierwszym planie, chorągiew
z łapą, okno z niebem. Paleta i rekwizyty jasnej sali wyboru klasy (swiat/wybor_klasy_jasna, bez zmian w niej).
Osobny kontener Workspace/EnchantCandyPodglad daleko od map; gra go nie używa.
"""
import math
import os
import random
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
from swiat.biblioteka.scena import Scena  # noqa: E402
from swiat.wybor_klasy_jasna import generuj as sala  # noqa: E402

KONTENER = "Workspace/EnchantCandyPodglad"
PRZESUNIECIE = (0.0, 400.0, 5600.0)        # to samo przesunięcie w scenka.luau (ŚRODEK)
K = 0.1

PALETA = dict(sala.PALETA)
PALETA.update({
    "e_czerwony": "F2545B", "e_zielony": "4CD07D", "e_fiolet": "A86BF2", "e_pomarancz": "FF9F43", "e_turkus": "3DD6D0",
    "e_roz": "FF7EB6", "e_zolty": "FFD23F", "e_niebieski": "5AA9FF", "szklo": "DFF3FF", "korek": "C98A4B",
    "zwoj": "F6E7C1", "zwoj2": "E8D3A0", "wstazka": "D9434B", "dzban": "5F7FA8", "dzban2": "7695BD",
    "ksiega_c": "C8414B", "ksiega_n": "3E6FC2", "ksiega_z": "3F9E5A", "ksiega_f": "7E57C2", "kartki": "FFF4DC",
})
ELIKSIRY = ("e_czerwony", "e_zielony", "e_fiolet", "e_pomarancz", "e_turkus", "e_roz", "e_zolty", "e_niebieski")


def ciem(k, f=0.8):
    h = PALETA.get(k, k)
    return "%02X%02X%02X" % tuple(int(int(h[i:i + 2], 16) * f) for i in (0, 2, 4))


def lico(s, nazwa, pos, size, kolor, zapas=K):
    """Blok z cienkim konturem za licem (+Z do patrzącego)."""
    s.podkladka(nazwa + " kontur", pos, size, "tusz", zapas=zapas, cofnij=0.06)
    s.blok(nazwa, pos, size, kolor)


def eliksir(s, rnd, x, y, z, k=1.0, kolor=None):
    kol = kolor or rnd.choice(ELIKSIRY)
    ksz = rnd.random()
    with s.grupa("Eliksiry"), s.cechy(kolizja=False):
        if ksz < 0.55:                                               # kulista butla
            r = 0.55 * k
            s.kula("Butla kontur", (x, y + r, z - 0.22), 2 * r + 0.16, "tusz")
            s.kula("Butla", (x, y + r, z), 2 * r, "szklo")
            s.kula("Płyn", (x, y + r * 0.82, z + 0.05), 2 * r * 0.86, kol)
            s.kula("Blik", (x - r * 0.35, y + r * 1.3, z + r * 0.7), r * 0.32, "biel")
            yh = y + 2 * r
        else:                                                         # wysoka flaszka
            h, r = 1.3 * k, 0.4 * k
            s.walec("Butla kontur", (x, y + h / 2.0, z - 0.22), r + 0.08, h + 0.12, "tusz", os="y")
            s.walec("Butla", (x, y + h / 2.0, z), r, h, "szklo", os="y")
            s.walec("Płyn", (x, y + h * 0.36, z + 0.02), r * 0.92, h * 0.66, kol, os="y")
            s.blok("Blik", (x - r * 0.45, y + h * 0.62, z + r * 0.8), (0.08, h * 0.4, 0.06), "biel")
            yh = y + h
        s.walec("Szyjka", (x, yh + 0.22 * k, z), 0.16 * k, 0.44 * k, "szklo", os="y")
        s.walec("Korek", (x, yh + 0.5 * k, z), 0.2 * k, 0.3 * k, "korek", os="y")


def zwoj(s, x, y, z, dl=1.8, r=0.24, ry=0.0, rz=0.0):
    with s.grupa("Zwoje"), s.cechy(kolizja=False), s.uklad(pos=(x, y, z), obrot=(0, ry, rz)):
        s.walec("Zwój kontur", (0, 0, -0.16), r + 0.06, dl + 0.06, "tusz", os="x")
        s.walec("Zwój", (0, 0, 0), r, dl, "zwoj", os="x")
        for d in (-1, 1):
            s.walec("Zwój koniec", (d * (dl / 2.0 + 0.05), 0, 0), r * 0.62, 0.12, "zwoj2", os="x")
        s.walec("Wstążka", (0, 0, 0), r + 0.03, 0.16, "wstazka", os="x")


def ksiega(s, x, y, z, kolor, gr=0.42, ry=0.0):
    with s.grupa("Ksiegi"), s.cechy(kolizja=False), s.uklad(pos=(x, y, z), obrot=(0, ry, 0)):
        s.blok("Księga kontur", (0, 0.92, -0.12), (gr + 0.14, 1.96, 1.1), "tusz")
        s.blok("Księga", (0, 0.92, 0), (gr, 1.84, 1.1), kolor)
        s.blok("Kartki", (0, 0.92, 0.04), (gr - 0.1, 1.7, 1.06), "kartki")
        s.blok("Grzbiet pasek", (0, 1.4, 0.56), (gr + 0.02, 0.12, 0.06), "zloto")
        s.blok("Grzbiet pasek", (0, 0.45, 0.56), (gr + 0.02, 0.12, 0.06), "zloto")


def polka(s, rnd, x0, x1, y, z, co):
    with s.grupa("Polki"):
        lico(s, "Półka", ((x0 + x1) / 2.0, y, z + 0.75), (x1 - x0, 0.32, 1.5), "drewno2")
        with s.cechy(kolizja=False, cien=False):
            s.blok("Półka kreska", ((x0 + x1) / 2.0, y - 0.05, z + 1.51), (x1 - x0 - 0.2, 0.06, 0.06), "kreska_drewno")
        for x in (x0 + 0.5, x1 - 0.5):
            s.klin("Wspornik", (x, y - 0.61, z + 0.5), (0.24, 0.9, 1.0), "drewno", rot=(180, 0, 0))
    x = x0 + 0.55
    while x < x1 - 0.5:
        if co == "eliksiry" or rnd.random() < 0.45:
            eliksir(s, rnd, x, y + 0.16, z + 0.8, rnd.uniform(0.8, 1.1))
            x += rnd.uniform(1.15, 1.45)
        elif rnd.random() < 0.5:
            n = rnd.randint(3, 5)
            for i in range(n):
                ksiega(s, x + i * 0.46, y + 0.16, z + 0.8, rnd.choice(("ksiega_c", "ksiega_n", "ksiega_z", "ksiega_f")), ry=rnd.uniform(-4, 4))
            x += n * 0.46 + 0.5
        else:
            for i in range(3):
                zwoj(s, x + 0.9, y + 0.4 + i * 0.44, z + 0.9 - (i % 2) * 0.15, dl=1.7, ry=rnd.uniform(-8, 8))
            x += 2.2


def scena(s):
    rnd = random.Random(9)
    # podłoga z jasnych płyt
    with s.grupa("Podloga"), s.cechy(cien=False):
        s.blok("Podłoga spoina", (0, -0.15, -1.0), (34.0, 0.3, 22.0), "fuga_podlogi")
        z = -12.0
        while z < 10.0:
            gl = rnd.choice((2.6, 3.0, 3.4))
            x = -17.0 - rnd.uniform(0, 2.0)
            while x < 17.0:
                sz = rnd.uniform(3.0, 4.6)
                a, b = max(x, -17.0), min(x + sz, 17.0)
                s.blok("Płyta", ((a + b) / 2.0, 0.02, z + gl / 2.0), (b - a - 0.14, 0.12, gl - 0.14), rnd.choice(("plyta", "plyta2", "plyta3")))
                x += sz
            z += gl
    # tylna ściana
    zt = -7.0
    with s.grupa("Sciana"):
        s.blok("Ściana", (0, 8.0, zt - 0.5), (34.0, 16.0, 1.0), "tynk")
        with s.uklad(pos=(0, 0, zt)):
            s.blok("Cokół spoina", (0, 1.1, 0.15), (34.0, 2.2, 0.3), "fuga")
            sala.kamienie(s, rnd, -17.0, 17.0, 0.0, 2.2, rzad=1.1, z=0.12)
            for x in (-12.0, -1.6, 1.6, 12.0):
                lico(s, "Słup", (x, 8.6, 0.25), (0.9, 12.8, 0.5), "drewno")
            lico(s, "Belka", (0, 14.6, 0.25), (34.0, 0.9, 0.5), "drewno")
            lico(s, "Belka dolna", (0, 2.5, 0.25), (34.0, 0.6, 0.5), "drewno")
            with s.cechy(kolizja=False, cien=False):
                for x in (-12.0, 12.0):
                    s.blok("Słup słój", (x + 0.18, 8.6, 0.52), (0.07, 11.0, 0.05), "drewno_jasne")
                s.blok("Belka słój", (0, 14.75, 0.52), (32.0, 0.07, 0.05), "drewno_jasne")
            # kamienie w tynku
            with s.cechy(kolizja=False, cien=False):
                for x, y, w in ((-15.2, 6.0, 1.4), (-14.1, 6.62, 1.2), (14.6, 11.4, 1.5), (15.5, 12.02, 1.1), (6.8, 13.0, 1.3)):
                    s.podkladka("Kamień kontur", (x, y, 0.09), (w, 0.5, 0.18), "fuga", zapas=0.07, cofnij=0.05)
                    s.blok("Kamień", (x, y, 0.09), (w, 0.5, 0.18), rnd.choice(("kamien", "kamien3")))
            # chorągiew z łapą między słupami
            with s.uklad(pos=(0, 13.2, 0.75)):
                s.blok("Chorągiew uchwyt", (0, 0, -0.4), (0.2, 0.2, 0.8), "zelazo")
                sala.choragiew(s, "Chorągiew", "fiolet", "zloto_lam", szer=2.4, dl=4.4)
            # okno z niebem po prawej
            with s.cechy(kolizja=False, cien=False):
                sala.luk_kamienny(s, "Okno", 14.6, 10.2, 1.7, 0.9, 0.2, 6.0, n=7)
                s.blok("Niebo", (14.6, 8.1, 0.28), (3.4, 4.2, 0.4), "niebo")
                s.walec("Niebo łuk", (14.6, 10.2, 0.28), 1.7, 0.4, "niebo", os="z")
                sala.chmura(s, 14.2, 8.4, 0.52, 0.55)
                s.blok("Okno szczeblina", (14.6, 8.4, 0.5), (0.16, 4.4, 0.1), "rama_okna")
        # półki: lewa (mikstury), prawa (zwoje, księgi, mikstury)
        for y in (5.2, 7.8, 10.4):
            polka(s, rnd, -11.2, -2.4, y, zt, "eliksiry")
            polka(s, rnd, 2.4, 11.2, y, zt, "mieszane")
    # podest za ladą (mag stoi wyżej, widać go od pasa w górę jak na referencji)
    with s.grupa("Podest"):
        s.blok("Podest maga", (-3.4, 0.6, -2.6), (5.0, 1.2, 3.4), "deski")
    # boczne ściany i strop z belkami (kadr nie wychodzi w niebo)
    with s.grupa("Sciana"):
        for d in (-1, 1):
            s.blok("Ściana boczna", (d * 17.5, 8.0, 1.0), (1.0, 16.0, 17.0), "tynk")
            with s.uklad(pos=(d * 17.0, 0, 1.0), obrot=(0, -d * 90, 0)):
                s.blok("Cokół boczny", (0, 1.1, 0.15), (17.0, 2.2, 0.3), "kamien2")
                for x in (-5.0, 5.0):
                    lico(s, "Słup boczny", (x, 8.6, 0.25), (0.9, 12.8, 0.5), "drewno")
                lico(s, "Belka boczna", (0, 14.6, 0.25), (17.0, 0.9, 0.5), "drewno")
        s.blok("Strop", (0, 16.25, 1.0), (36.0, 0.5, 17.0), "deski")
        for z in (-4.0, 1.0, 6.0):
            lico(s, "Belka stropu", (0, 15.6, z), (34.0, 0.9, 0.9), "drewno")
    # lada
    with s.grupa("Lada"):
        dl, h, gl = 17.0, 3.5, 3.2
        lico(s, "Lada front", (0, h / 2.0, 0), (dl, h, gl), "lada")
        with s.cechy(kolizja=False, cien=False):
            for i in range(1, 12):
                s.blok("Lada deska", (-dl / 2.0 + i * dl / 12.0, h / 2.0 - 0.2, gl / 2.0 + 0.02), (0.08, h - 0.8, 0.06), "kreska_lada")
            for x in (-dl / 2.0 + 0.35, -2.8, 2.8, dl / 2.0 - 0.35):
                s.blok("Lada słupek", (x, h / 2.0, gl / 2.0 + 0.1), (0.6, h, 0.22), "drewno")
            s.blok("Lada listwa", (0, 0.35, gl / 2.0 + 0.1), (dl, 0.5, 0.24), "drewno")
            s.blok("Lada listwa kreska", (0, 0.62, gl / 2.0 + 0.23), (dl - 0.4, 0.06, 0.06), "kreska_drewno")
            sala.lapa(s, 0, 1.95, gl / 2.0 + 0.22, "zloto_lam", 0.62)
        s.podkladka("Blat kontur", (0, h + 0.17, 0.1), (dl + 0.7, 0.34, gl + 0.7), "tusz", zapas=0.08, cofnij=0.05, os="y")
        s.blok("Blat", (0, h + 0.17, 0.1), (dl + 0.7, 0.34, gl + 0.7), "drewno2")
        with s.cechy(kolizja=False, cien=False):
            for zz in (-0.9, 0.3, 1.5):
                s.blok("Blat deska", (0, h + 0.36, zz), (dl + 0.6, 0.06, 0.06), "kreska_drewno")
    # rekwizyty na ladzie (środek blatu x −1…4 zostaje wolny na krąg run)
    yb = 3.84
    with s.grupa("NaLadzie"):
        for i, (x, z) in enumerate(((-7.9, -0.3), (-7.1, 0.6))):
            s.walec("Świeca", (x, yb + 0.6 + i * 0.3, z), 0.24, 1.2 + i * 0.6, "swieca", os="y")
            s.kula("Płomień", (x, yb + 1.35 + i * 0.6, z), 0.36, "ogien2", "Neon")
        s.walec("Świecznik", (-7.5, yb + 0.06, 0.15), 0.9, 0.12, "zloto", os="y")
        with s.uklad(pos=(-6.0, yb, 0.6), obrot=(0, 0, 90)):
            ksiega(s, 0.25, -0.95, 0, "ksiega_f", gr=0.5)
            ksiega(s, 0.75, -0.95, 0.05, "ksiega_n", gr=0.45, ry=8)
        for i, x in enumerate((6.4, 7.3, 8.1)):
            eliksir(s, rnd, x, yb, 0.4 - (i % 2) * 0.5, 0.85, ("e_roz", "e_turkus", "e_zolty")[i])
        sala.kufel(s, (5.4, yb, 1.0), 40)
    # dzban ze zwojami na pierwszym planie (jak na referencji) i beczka
    with s.grupa("Dzban"), s.uklad(pos=(-8.6, 0, 4.2)):
        s.walec("Dzban kontur", (0, 1.6, -0.3), 1.6, 3.3, "tusz", os="y")
        s.walec("Dzban", (0, 1.6, 0), 1.45, 3.2, "dzban", os="y")
        s.walec("Dzban brzuch", (0, 1.45, 0), 1.6, 1.4, "dzban2", os="y")
        s.walec("Dzban rant", (0, 3.25, 0), 1.6, 0.3, ciem("dzban", 0.85), os="y")
        for dx, dz, rx, rz in ((-0.5, 0.2, -12, 10), (0.3, -0.3, 8, -14), (0.6, 0.4, 14, 6), (-0.2, -0.6, -6, -8), (0.0, 0.1, 0, 2)):
            with s.uklad(pos=(dx, 3.2, dz), obrot=(rx, 0, rz)):
                zwoj(s, 0, 0.8, 0, dl=2.4, r=0.26, rz=90)
    sala.beczka(s, "Beczka z jabłkami", (11.6, 0, 3.2), r=1.4, h=3.0, jablka=True)
    sala.skrzynia(s, "Skrzynia", (-12.0, 0, 1.0), a=2.6, ry=16)


def main():
    s = Scena(KONTENER, paleta=PALETA)
    with s.uklad(pos=PRZESUNIECIE):
        scena(s)
    s.obrysy = []
    s.zapisz(os.path.join(TU, "czesci.json"))
    st = s.statystyki()
    print("ok: %d części" % st["czesci"])
    uw = s.sprawdz(min_y=PRZESUNIECIE[1] - 2)
    print("uwag kontroli: %d" % len(uw))
    for u in uw[:8]:
        print("  -", u)


if __name__ == "__main__":
    main()
