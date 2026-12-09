#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PODGLĄD scenki kucia w stylu Candy Sky — scenografia (Paweł 10.12.2026: „przygotuj mi poglądową animację
wykuwania w tym stylu w oparciu o referencję”; referencja `assets/makiety/kucie-candy/00_referencja.jpg`,
uwaga Pawła: kowal ma jeden młot).

    python -B swiat/kucie_candy/generuj.py                     # → czesci.json
    python tools/studio_buduj.py swiat/kucie_candy/czesci.json
    python -B swiat/kucie_candy/pokaz.py kadry                 # kowal, sztaba i efekty (scenka.luau) + 4 kadry
    python -B swiat/kucie_candy/pokaz.py graj                  # odegranie całej scenki w Studio (Edit)

Kącik kuźni jak na referencji: miodowe belki i kremowy tynk, kamienny piec z łukiem i ogniem po prawej, stojak
z narzędziami na tylnej ścianie, kowadło na pniu na środku, warsztat, beczka z wodą, wiadro z węglem. Paleta jasnej
sali wyboru klasy (swiat/wybor_klasy_jasna, bez zmian w niej). Kowal to kopia NPC Karola (scenka.luau), stoi tak,
że twarz młota w klipie „kucie” trafia w sztabę na kowadle. Osobny kontener daleko od map; gra go nie używa.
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

KONTENER = "Workspace/KucieCandyPodglad"
PRZESUNIECIE = (0.0, 400.0, 5680.0)        # to samo w scenka.luau (SRODEK); 80 studów za podglądem enchantu
KOWADLO = (1.2, 0.9)                       # (x, z) środka blatu kowadła — scenka.luau stawia kowala względem niego
BLAT_KOWADLA = 2.5                         # wierzch kowadła (sztaba 0,3 wyżej = trafienie młota 2,81 nad podłogą)
K = 0.1

PALETA = dict(sala.PALETA)
PALETA.update({
    "kowadlo": "3C3A46", "kowadlo2": "55535F", "kowadlo3": "75737F", "kowadlo_kontur": "1E1C24",
    "pien": "A8642C", "pien2": "C98A4B", "pien_slój": "7A4518",
    "wegiel": "3A3440", "wegiel2": "55505E", "woda": "5CC6F2", "deska_podl": "C98B45", "deska_podl2": "B97B38",
    "deska_podl3": "D69A52", "kreska_podl": "8E5622", "narzedzie": "8A93AE", "narzedzie2": "6E7894",
    "trzonek": "8B5427", "skora": "8A5A30", "skora2": "6F4524",
    # cieplejszy kamień pieca niż w sali (w tym miejscu zimne światło otoczenia barwiło szary kamień na niebiesko)
    "komin": "C9AE92", "komin2": "B39A80", "komin3": "D9C3A8", "komin_kontur": "6E5440",
})


def lico(s, nazwa, pos, size, kolor, zapas=K):
    """Blok z cienkim konturem za licem (+Z do patrzącego)."""
    s.podkladka(nazwa + " kontur", pos, size, "tusz", zapas=zapas, cofnij=0.06)
    s.blok(nazwa, pos, size, kolor)


def podloga(s, rnd):
    with s.grupa("Podloga"), s.cechy(cien=False):
        s.blok("Podłoga spód", (0, -0.15, 0.0), (32.0, 0.3, 22.0), "kreska_podl")
        x = -16.0
        while x < 16.0:
            w = rnd.choice((1.5, 1.7, 1.9))
            z = -11.0 - rnd.uniform(0, 3.0)
            while z < 11.0:
                dl = rnd.uniform(4.0, 7.0)
                a, b = max(z, -11.0), min(z + dl, 11.0)
                if b - a > 0.4:
                    s.blok("Deska", (x + w / 2.0, 0.03, (a + b) / 2.0), (w - 0.1, 0.12, b - a - 0.1),
                       rnd.choice(("deska_podl", "deska_podl2", "deska_podl3")))
                z += dl
            x += w


def sciany(s, rnd):
    zt = -7.0
    with s.grupa("Sciana"):
        s.blok("Ściana", (0, 8.0, zt - 0.5), (32.0, 16.0, 1.0), "tynk")
        with s.uklad(pos=(0, 0, zt)):
            s.blok("Cokół spoina", (0, 1.1, 0.15), (32.0, 2.2, 0.3), "fuga")
            sala.kamienie(s, rnd, -16.0, 16.0, 0.0, 2.2, rzad=1.1, z=0.12)
            for x in (-13.5, -3.2, 3.6, 13.5):
                lico(s, "Słup", (x, 8.6, 0.25), (0.9, 12.8, 0.5), "drewno")
            lico(s, "Belka", (0, 14.6, 0.25), (32.0, 0.9, 0.5), "drewno")
            lico(s, "Belka dolna", (0, 2.5, 0.25), (32.0, 0.6, 0.5), "drewno")
            with s.cechy(kolizja=False, cien=False):
                for x in (-13.5, -3.2):
                    s.blok("Słup słój", (x + 0.18, 8.6, 0.52), (0.07, 11.0, 0.05), "drewno_jasne")
                # skośne zastrzały jak na referencji
                for x0, d in ((-3.2, -1), (-13.5, 1)):
                    s.belka("Zastrzał", (x0 + d * 0.4, 11.2, 0.3), (x0 + d * 3.4, 14.2, 0.3), 0.55, "drewno", "SmoothPlastic", szer=0.4)
                for x, y, w in ((-15.0, 6.0, 1.4), (-6.8, 12.4, 1.2), (-7.9, 13.0, 1.3)):
                    s.podkladka("Kamień kontur", (x, y, 0.09), (w, 0.5, 0.18), "fuga", zapas=0.07, cofnij=0.05)
                    s.blok("Kamień", (x, y, 0.09), (w, 0.5, 0.18), rnd.choice(("kamien", "kamien3")))
        for d in (-1, 1):
            s.blok("Ściana boczna", (d * 16.5, 8.0, 1.0), (1.0, 16.0, 17.0), "tynk")
            with s.uklad(pos=(d * 16.0, 0, 1.0), obrot=(0, -d * 90, 0)):
                s.blok("Cokół boczny", (0, 1.1, 0.15), (17.0, 2.2, 0.3), "kamien2")
                for x in (-5.0, 5.0):
                    lico(s, "Słup boczny", (x, 8.6, 0.25), (0.9, 12.8, 0.5), "drewno")
                lico(s, "Belka boczna", (0, 14.6, 0.25), (17.0, 0.9, 0.5), "drewno")
        s.blok("Strop", (0, 16.25, 1.0), (34.0, 0.5, 17.0), "deski")
        for z in (-4.0, 1.0, 6.0):
            lico(s, "Belka stropu", (0, 15.6, z), (32.0, 0.9, 0.9), "drewno")


def stojak_narzedzi(s):
    """Deska z hakami i wiszącymi narzędziami na tylnej ścianie (lewa strona kadru)."""
    zt = -6.6
    with s.grupa("Narzedzia"), s.cechy(kolizja=False):
        lico(s, "Deska narzędzi", (-8.4, 7.6, zt), (7.6, 0.6, 0.3), "drewno2")
        x = -11.6
        for i, rodzaj in enumerate(("klucz", "szczypce", "mlotek", "klucz", "szczypce", "pilnik", "mlotek")):
            s.walec("Hak", (x, 7.5, zt + 0.3), 0.07, 0.4, "zelazo", os="z")
            if rodzaj == "klucz":
                s.belka("Klucz", (x, 7.4, zt + 0.32), (x, 5.2, zt + 0.32), 0.22, "narzedzie", "SmoothPlastic", szer=0.08)
                s.walec("Klucz oko", (x, 5.0, zt + 0.32), 0.3, 0.08, "narzedzie", os="z")
                s.walec("Klucz oko dziura", (x, 4.95, zt + 0.37), 0.14, 0.06, "tynk", os="z")
            elif rodzaj == "szczypce":
                for d in (-1, 1):
                    s.belka("Szczypce ramię", (x, 7.4, zt + 0.32), (x + d * 0.3, 4.9, zt + 0.32), 0.14, "narzedzie2", "SmoothPlastic", szer=0.08)
                s.walec("Szczypce oś", (x, 6.6, zt + 0.36), 0.12, 0.08, "zelazo", os="z")
            elif rodzaj == "mlotek":
                s.belka("Młotek trzonek", (x, 7.4, zt + 0.32), (x, 5.4, zt + 0.32), 0.16, "trzonek", "SmoothPlastic", szer=0.1)
                s.blok("Młotek obuch", (x, 5.3, zt + 0.34), (0.9, 0.4, 0.34), "narzedzie2")
            else:
                s.belka("Pilnik", (x, 7.4, zt + 0.32), (x, 5.3, zt + 0.32), 0.12, "narzedzie", "SmoothPlastic", szer=0.08)
                s.blok("Pilnik rączka", (x, 7.0, zt + 0.34), (0.2, 0.6, 0.18), "trzonek")
            x += 1.05


def piec(s, rnd):
    """Kamienny piec z łukiem i ogniem przy tylnej ścianie po prawej, okap i komin do stropu."""
    with s.grupa("Piec"), s.uklad(pos=(8.6, 0, -5.0)):
        sz, wy, gl = 8.0, 6.6, 3.6
        s.podkladka("Piec kontur", (0, wy / 2.0, 0), (sz, wy, gl), "komin_kontur", zapas=0.12, cofnij=0.08)
        s.blok("Piec", (0, wy / 2.0, 0), (sz, wy, gl), "komin")
        with s.cechy(kolizja=False, cien=False):
            for _ in range(26):                                      # kamienie na licu
                x, y = rnd.uniform(-3.6, 3.6), rnd.uniform(0.5, wy - 0.4)
                if abs(x) < 2.6 and y < 5.0:
                    continue
                w, h = rnd.uniform(0.9, 1.5), rnd.uniform(0.55, 0.85)
                s.podkladka("Kamień pieca kontur", (x, y, gl / 2.0 + 0.04), (w, h, 0.16), "komin_kontur", zapas=0.06, cofnij=0.04)
                s.blok("Kamień pieca", (x, y, gl / 2.0 + 0.04), (w, h, 0.16), rnd.choice(("komin2", "komin3")))
        z = gl / 2.0
        s.blok("Palenisko", (0, 2.0, z - 0.3), (3.8, 2.8, 0.7), "sadza")
        s.walec("Palenisko łuk", (0, 3.4, z - 0.3), 1.9, 0.7, "sadza", os="z")
        n = 9
        for j in range(n + 1):
            a = math.pi * j / n
            s.blok("Kamień łuku kontur", (2.5 * math.cos(a), 3.4 + 2.5 * math.sin(a), z + 0.06), (1.12, 1.04, 0.5),
                   "komin_kontur", rot=(0, 0, math.degrees(a) - 90))
            s.blok("Kamień łuku", (2.5 * math.cos(a), 3.4 + 2.5 * math.sin(a), z + 0.12), (1.0, 0.92, 0.5),
                   "komin3" if j % 2 else "komin2", rot=(0, 0, math.degrees(a) - 90))
        for d in (-1, 1):
            s.blok("Filar paleniska", (d * 2.5, 1.7, z + 0.12), (1.0, 3.4, 0.5), "komin3")
        s.blok("Próg paleniska", (0, 0.55, z + 0.3), (5.6, 1.1, 1.0), "komin2")
        with s.grupa("Plomienie"), s.cechy(kolizja=False, cien=False):
            s.kula("Ogień", (0, 2.4, z - 0.05), 2.4, "ogien", "Neon", alfa=0.1)
            s.kula("Ogień", (0.3, 3.5, z - 0.05), 1.5, "ogien", "Neon", alfa=0.1)
            s.kula("Ogień", (-0.5, 3.1, z - 0.05), 1.2, "ogien", "Neon", alfa=0.1)
            s.kula("Żar", (0, 2.2, z + 0.05), 1.5, "ogien2", "Neon")
            s.kula("Żar", (0.1, 3.0, z + 0.05), 0.8, "ogien2", "Neon")
        for d in (-1, 1):
            s.walec("Polano", (d * 0.5, 1.4, z + 0.1), 0.3, 2.6, "drewno_ciemne", os="x", rot=(0, d * 26, 0))
        # okap i komin
        s.podkladka("Okap kontur", (0, wy + 0.5, 0.2), (sz + 0.4, 1.0, gl + 0.4), "tusz", zapas=0.1, cofnij=0.06)
        s.blok("Okap", (0, wy + 0.5, 0.2), (sz + 0.4, 1.0, gl + 0.4), "drewno")
        s.blok("Okap blask", (0, wy + 1.02, 0.3), (sz + 0.2, 0.06, gl + 0.2), "drewno2")
        s.blok("Komin dół", (0, wy + 1.6, -0.2), (5.6, 1.2, 3.0), "komin2")
        s.blok("Komin dół 2", (0, wy + 2.7, -0.3), (4.2, 1.0, 2.6), "komin")
        s.blok("Komin", (0, (wy + 3.8 + 16.0) / 2.0, -0.4), (3.2, 16.0 - wy - 3.8, 2.2), "komin")


def kowadlo(s):
    x, z = KOWADLO
    with s.grupa("Kowadlo"), s.uklad(pos=(x, 0, z)):
        h = 1.25                                                        # pień
        s.walec("Pień kontur", (0, h / 2.0, -0.12), 1.32, h + 0.08, "tusz", os="y")
        s.walec("Pień", (0, h / 2.0, 0), 1.2, h, "pien", os="y")
        s.walec("Pień wierzch", (0, h + 0.02, 0), 1.12, 0.06, "pien2", os="y")
        for r in (0.4, 0.75):
            s.walec("Pień słój", (0, h + 0.07, 0), r, 0.06, "pien_slój", os="y")
            s.walec("Pień słój środek", (0, h + 0.09, 0), r - 0.07, 0.06, "pien2", os="y")
        with s.cechy(kolizja=False, cien=False):
            for a in range(0, 360, 40):
                ra = math.radians(a + 10)
                s.blok("Pień kreska", (1.21 * math.sin(ra), h * 0.5, 1.21 * math.cos(ra)), (0.07, h - 0.3, 0.06), "pien_slój", rot=(0, a + 10, 0))
        y0 = h + 0.06                                                   # kowadło: stopa, talia, blat, róg
        s.podkladka("Stopa kontur", (0, y0 + 0.2, 0), (1.9, 0.4, 1.2), "kowadlo_kontur", zapas=0.08, cofnij=0.06)
        s.blok("Stopa", (0, y0 + 0.2, 0), (1.9, 0.4, 1.2), "kowadlo")
        s.blok("Talia", (0, y0 + 0.62, 0), (1.3, 0.45, 0.85), "kowadlo")
        yb = BLAT_KOWADLA
        s.podkladka("Blat kontur", (0, yb - 0.3, 0), (2.4, 0.6, 1.05), "kowadlo_kontur", zapas=0.09, cofnij=0.06)
        s.blok("Blat kowadła", (0, yb - 0.3, 0), (2.4, 0.6, 1.05), "kowadlo2")
        s.blok("Blat lico", (0, yb - 0.02, 0), (2.36, 0.06, 1.0), "kowadlo3")
        s.blok("Talia góra", (0, yb - 0.75, 0), (1.1, 0.4, 0.75), "kowadlo")
        s.klin("Róg", (1.85, yb - 0.28, 0), (0.75, 0.5, 1.3), "kowadlo2", rot=(0, -90, 0))
        s.blok("Pięta", (-1.45, yb - 0.24, 0), (0.5, 0.48, 0.8), "kowadlo2")
        s.blok("Blik", (-0.4, yb - 0.18, 0.54), (1.2, 0.08, 0.06), "kowadlo3")


def rekwizyty(s, rnd):
    # warsztat pod stojakiem narzędzi
    with s.grupa("Warsztat"), s.uklad(pos=(-8.6, 0, -4.6)):
        lico(s, "Blat warsztatu", (0, 3.0, 0), (6.4, 0.4, 2.2), "drewno2")
        for x in (-2.8, 2.8):
            lico(s, "Noga", (x, 1.4, 0.6), (0.5, 2.8, 0.5), "drewno")
        lico(s, "Półka warsztatu", (0, 0.9, 0.3), (6.0, 0.3, 1.6), "drewno")
        s.blok("Sztabka", (-1.4, 3.35, 0.2), (1.1, 0.3, 0.5), "stal")
        s.blok("Sztabka", (-1.3, 3.65, 0.25), (1.1, 0.3, 0.5), "kowadlo3", rot=(0, 12, 0))
        s.blok("Klinga", (1.2, 3.28, 0.2), (2.6, 0.16, 0.42), "stal", rot=(0, -8, 0))
        s.blok("Klinga rękojeść", (2.7, 3.3, 0.05), (0.8, 0.22, 0.22), "trzonek", rot=(0, -8, 0))
    # beczka z wodą do hartowania i wiadro z węglem przy piecu
    with s.grupa("Beczka"):
        sala.beczka(s, "Beczka z wodą", (-7.6, 0, 0.4), r=1.3, h=2.6)
        s.walec("Woda", (-7.6, 2.62, 0.4), 1.1, 0.06, "woda", os="y")
    with s.grupa("Wiadro"), s.uklad(pos=(4.6, 0, -2.2)):
        s.walec("Wiadro kontur", (0, 0.65, -0.1), 0.92, 1.3, "tusz", os="y")
        s.walec("Wiadro", (0, 0.65, 0), 0.85, 1.3, "zelazo", os="y")
        for i in range(7):
            a = i * 0.9
            s.kula("Węgiel", (0.45 * math.cos(a), 1.3 + 0.05 * (i % 2), 0.45 * math.sin(a)), 0.5, rnd.choice(("wegiel", "wegiel2")))
    # miecze oparte o ścianę obok pieca, skrzynia z rudą na pierwszym planie
    with s.grupa("Miecze"), s.cechy(kolizja=False):
        for i, x in enumerate((13.0, 13.7, 14.4)):
            s.belka("Miecz ostrze", (x, 0.8, -6.3), (x - 0.4, 4.4, -6.5), 0.32, "stal", "SmoothPlastic", szer=0.1)
            s.belka("Miecz jelec", (x - 0.55, 0.9, -6.2), (x + 0.55, 0.9, -6.2), 0.16, "zloto", "SmoothPlastic", szer=0.16)
    sala.skrzynia(s, "Skrzynia z rudą", (10.6, 0, 3.4), a=2.4, ry=-14)
    for i in range(5):
        s.kula("Ruda", (10.2 + 0.5 * (i % 3), 2.55 + 0.25 * (i // 3), 3.3 + 0.3 * (i % 2)), 0.6, ("kowadlo2", "zloto", "kowadlo3")[i % 3])


def scena(s):
    rnd = random.Random(11)
    podloga(s, rnd)
    sciany(s, rnd)
    stojak_narzedzi(s)
    piec(s, rnd)
    kowadlo(s)
    rekwizyty(s, rnd)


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
