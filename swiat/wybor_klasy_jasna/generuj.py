#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wstępny model JASNEJ sali wyboru klasy — podgląd według konceptu z 8.12.2026 (pytanie 198, Paweł: „spróbuj mi zrobić
wstępny model nowej sali wyboru postaci zgodnie z referencją”). Referencja: assets/makiety/candy-sky/17_sala_koncept.jpg.
    python -B swiat/wybor_klasy_jasna/generuj.py            # → czesci.json + ujecia.json
    python tools/studio_buduj.py swiat/wybor_klasy_jasna/czesci.json

Wersja 2 (8.12, Paweł: „Udoskonal ten model poglądowy sali”): podest z płytkami i łapą, chorągwie w żywych kolorach,
ukośne belki, girlanda proporczyków, kamienie kominka z konturem, rekwizyty na ladzie, rośliny; światła, snop i pyłki
stawia tools/studio/sala_jasna_swiatla.luau (po każdej przebudowie kontenera uruchom go ponownie).

To OSOBNA makieta: kontener Workspace/WyborKlasyJasnaPodglad stoi 200 studów za prawdziwą salą (Workspace/WyborKlasy),
której ani jej generatora (swiat/wybor_klasy) ten plik nie zmienia. Gra tej makiety nie używa.

Co inaczej niż w dzisiejszej sali: dzień zamiast nocy (niebo z chmurami za oknem), sala na wprost kamery (bez obrotu
22°), okno z trzema łukami na środku za podestem, kremowy tynk, miodowe drewno, błękitny kamień, jasna podłoga,
okrągły kominek z jasnego kamienia w prawym rogu, chorągwie z łapką, kolorowy dywan wokół podestu. Gładkie kolory
bez tekstur; ciemny kontur to podkładki pod belkami (bez Highlightów — limit silnika 31 zostaje dla prawdziwej sali).
Podest, kamera i wysokość blatu są te same co w swiat/wybor_klasy (ClassData.Scene), więc figury stają tak samo.
Układ: środek podestu na podłodze = (0, 0, 0), kamera od strony +Z, tylna ściana na −Z, prawa ściana na +X.
"""
import json
import math
import os
import random
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
from swiat.biblioteka.scena import Scena  # noqa: E402
from swiat.wybor_klasy import generuj as stara  # noqa: E402  (rekwizyty i podest z dzisiejszej sali, bez zmian w niej)

KONTENER = "Workspace/WyborKlasyJasnaPodglad"
PRZESUNIECIE = (0.0, 400.0, 4200.0)          # 200 studów za prawdziwą salą (ta stoi w (0, 400, 4000))
KAMERA = stara.KAMERA
W, TYL, PRZOD, WYS = 20.0, 15.0, 26.0, 15.0
COKOL = 4.2

PALETA = dict(stara.PALETA)
PALETA.update({
    "tusz": "5A371C",
    # kamień: jasny błękit zamiast fioletowej szarości
    "fuga": "7F9CC0", "kamien": "B5D2EE", "kamien2": "A5C4E4", "kamien3": "C8DFF4", "kamien_cien": "8FAFD2",
    "plyta": "BCCDE2", "plyta2": "AABFD9", "plyta3": "CDDAEA", "fuga_podlogi": "7890B4",
    "komin": "F1ECE2", "komin2": "DAD1C0", "komin3": "FBF7EE", "komin_kontur": "A2957E", "sadza": "3C3442",
    # tynk i drewno: krem i miód
    "tynk": "FFD88E", "tynk2": "F6C878", "drewno": "E88A1E", "drewno2": "F2A43A", "drewno_ciemne": "B4600F",
    "drewno_jasne": "F8C272", "deski": "E08A28", "deski_dachu": "EE9A34", "beczka": "CF7E22", "skrzynia": "EFA246",
    # tkaniny i dywan
    "czerwien": "F0503E", "zolty": "FFC21A", "pomarancz": "F27A1A", "turkus": "3FC4B4", "granat": "4F86E0",
    "dywan_n": "5B8DE6", "dywan_c": "F2735C", "dywan_z": "6FCF62", "dywan_k": "FBEFD2",
    # dzień za oknem
    "niebo": "58B8F5", "niebo2": "8FD2FA", "chmura": "FFFFFF", "rama_okna": "E4E9F1", "rama_okna2": "AEB9CB",
    # podest: błękitny blat, szary kamień
    "podest": "C3CCDA", "podest2": "DCE3EC", "podest_cien": "9EABC0", "podest_gora": "9FD8F6", "podest_srodek": "C6E9FB",
    "podest_fuga": "6FB4DC", "zloto": "FFB01C", "zloto2": "F09A12", "zloto_lam": "FFC53A", "plyta_blask": "DCE7F3",
    "doniczka": "D9703A", "lisc": "4FB648", "lisc2": "7AD05A", "sznur": "8A5A2A",
    "zelazo": "5A5562", "stal": "D2DAE6",
})


def obrys(s, nazwa, pos, size, zapas=0.16, cofnij=0.1, os_="z"):
    s.podkladka(nazwa + " kontur", pos, size, "tusz", zapas=zapas, cofnij=cofnij, os=os_)


def belka_sc(s, nazwa, pos, size, kolor="drewno"):
    """Belka na licu ściany (układ ściany: lico z = 0, +z do wnętrza) z ciemnym konturem."""
    obrys(s, nazwa, pos, size)
    s.blok(nazwa, pos, size, kolor)


def kamienie(s, rnd, x0, x1, y0, y1, rzad=1.4, z=0.12, kolory=("kamien", "kamien", "kamien2", "kamien3"), gl=0.5):
    y = y0
    k = 0
    while y < y1 - 0.2:
        h = min(rzad, y1 - y)
        x = x0 - (rnd.uniform(0.0, 2.0) if k % 2 else 0.0)
        while x < x1:
            sz = rnd.uniform(2.4, 4.2)
            a, b = max(x, x0), min(x + sz, x1)
            if b - a > 0.6:
                s.blok("Kamień", ((a + b) / 2.0, y + h / 2.0, z), (b - a - 0.18, h - 0.18, gl), rnd.choice(kolory))
            x += sz
        y += h
        k += 1


def podloga(s, rnd):
    with s.grupa("Podloga"):
        s.blok("Podłoga podkład", (0, -0.6, (PRZOD - TYL) / 2.0), (2 * W + 3, 1.2, TYL + PRZOD + 3), "fuga_podlogi")
        with s.cechy(cien=False):
            z = -TYL + 0.4
            while z < PRZOD - 1.0:
                gl = rnd.choice((4.6, 5.2, 5.8))
                x = -W + 0.4 - rnd.uniform(0.0, 3.0)
                while x < W - 0.4:
                    sz = rnd.uniform(4.5, 7.5)
                    a, b = max(x, -W + 0.4), min(x + sz, W - 0.4)
                    cx, cz = (a + b) / 2.0, z + gl / 2.0
                    if b - a > 1.2 and math.hypot(cx, cz) > 6.0:
                        s.blok("Płyta", (cx, 0.09, cz), (b - a - 0.3, 0.18, gl - 0.3), rnd.choice(("plyta", "plyta", "plyta2", "plyta3")))
                        if cz < 14 and rnd.random() < 0.55:
                            s.blok("Płyta blask", (cx - 0.15, 0.2, cz - 0.15), (b - a - 1.3, 0.05, gl - 1.3), "plyta_blask")
                    x += sz
                z += gl


def dywan(s):
    with s.grupa("Dywan"), s.cechy(cien=False, kolizja=False):
        for r, h, kolor in ((10.3, 0.22, "tusz"), (10.1, 0.24, "zolty"), (9.75, 0.26, "dywan_n"), (9.2, 0.28, "dywan_k"),
                            (9.0, 0.30, "dywan_c"), (8.55, 0.32, "dywan_z"), (8.25, 0.34, "dywan_k")):
            s.walec("Dywan", (0, h / 2.0, 0), r, h, kolor, os="y")


def chmura(s, x, y, z, k=1.0):
    for dx, dy, r in ((-1.1, 0.0, 0.8), (0.0, 0.35, 1.1), (1.15, 0.05, 0.75), (0.1, -0.25, 0.9)):
        s.walec("Chmura", (x + dx * k, y + dy * k, z), r * k, 0.06, "chmura", os="z")


def okno(s):
    """Potrójne okno z łukami: (0, 0, 0) = środek ściany na podłodze, lico ściany z = 0, +z do wnętrza.
    Niebo i chmury to płaskie tarcze na ścianie (bez otworu) — wystarcza na podgląd z kamery gracza."""
    with s.grupa("Okno"), s.cechy(kolizja=False, cien=False):
        for i, (cx, top) in enumerate(((-4.6, 10.4), (0.0, 11.7), (4.6, 10.4))):
            pr, sz, dol = 1.85, 3.7, 3.4
            s.blok("Rama kontur", (cx, (dol + top) / 2.0, 0.2), (sz + 1.9, top - dol, 0.5), "tusz")
            s.walec("Rama łuku kontur", (cx, top, 0.2), pr + 0.95, 0.5, "tusz", os="z")
            # kamienna rama: prostokąt i łuk, przed nimi niebo
            s.blok("Rama okna", (cx, (dol + top) / 2.0, 0.3), (sz + 1.5, top - dol, 0.6), "rama_okna")
            s.walec("Rama łuku", (cx, top, 0.3), pr + 0.75, 0.6, "rama_okna", os="z")
            s.blok("Niebo", (cx, (dol + top) / 2.0, 0.34), (sz, top - dol, 0.6), "niebo")
            s.walec("Niebo łuk", (cx, top, 0.34), pr, 0.6, "niebo", os="z")
            s.blok("Niebo dół", (cx, dol + 1.4, 0.36), (sz, 2.8, 0.6), "niebo2")
            n = 7                                                    # kamienie łuku z ciemną spoiną
            for j in range(n + 1):
                a = math.pi * j / n
                s.blok("Spoina łuku", (cx + (pr + 0.38) * math.cos(a), top + (pr + 0.38) * math.sin(a), 0.62),
                       (0.1, 0.8, 0.06), "rama_okna2", rot=(0, 0, math.degrees(a) - 90))
            for yy in (dol + 1.8, dol + 3.6, dol + 5.4):
                for d in (-1, 1):
                    s.blok("Spoina ramy", (cx + d * (sz / 2.0 + 0.38), yy, 0.62), (0.75, 0.1, 0.06), "rama_okna2")
            chmura(s, cx + (0.5, -0.3, -0.4)[i], (8.0, 10.4, 9.0)[i], 0.68, (0.85, 1.0, 0.8)[i])
        chmura(s, 0.9, 7.6, 0.68, 0.7)
        s.blok("Parapet", (0, 3.15, 0.75), (15.4, 0.5, 1.5), "rama_okna")
        obrys(s, "Parapet", (0, 3.15, 0.75), (15.4, 0.5, 1.5), zapas=0.12)


def lapa(s, x, y, z, kolor, k=1.0):
    with s.cechy(kolizja=False, cien=False):
        s.walec("Łapa", (x, y - 0.25 * k, z), 0.62 * k, 0.08, kolor, os="z")
        for dx, dy in ((-0.72, 0.42), (-0.26, 0.82), (0.26, 0.82), (0.72, 0.42)):
            s.walec("Łapa palec", (x + dx * k, y + dy * k, z), 0.27 * k, 0.08, kolor, os="z")


def choragiew(s, nazwa, kolor, znak, szer=3.2, dl=6.0):
    """Chorągiew z łapką: (0, 0, 0) = środek drążka, płat wisi w dół, lico ku +z."""
    with s.grupa("Choragwie"), s.cechy(kolizja=False):
        zab, m = 1.4, 0.28
        s.walec(nazwa + " drążek", (0, 0, 0), 0.2, szer + 1.2, "drewno_ciemne", os="x")
        for d in (-1, 1):
            s.kula(nazwa + " gałka", (d * (szer / 2.0 + 0.6), 0, 0), 0.6, "zloto")
        s.blok(nazwa + " kontur", (0, -0.1 - dl / 2.0, -0.08), (szer + 0.3, dl + 0.2, 0.16), "tusz")
        s.blok(nazwa + " lamówka", (0, -0.15 - dl / 2.0, 0), (szer, dl, 0.18), "zloto_lam")
        s.blok(nazwa, (0, -0.15 - dl / 2.0, 0.08), (szer - 2 * m, dl, 0.18), kolor)
        lx = szer / 2.0 - m - 0.25
        for d in (-1, 1):
            stara.trojkat(s, nazwa + " ząb kontur", (d * (szer / 2.0 + 0.15), -0.2 - dl), -d * (szer / 2.0 + 0.15), -zab - 0.2, -0.08, 0.16, "tusz")
            stara.trojkat(s, nazwa + " ząb lamówka", (d * szer / 2.0, -0.15 - dl), -d * szer / 2.0, -zab, 0, 0.18, "zloto_lam")
            stara.trojkat(s, nazwa + " ząb", (d * (szer / 2.0 - m), -0.15 - dl), -d * lx, -zab * lx / (szer / 2.0), 0.08, 0.18, kolor)
        s.blok(nazwa + " pas", (0, -0.75, 0.2), (szer - 2 * m, 0.34, 0.08), znak)
        lapa(s, 0, -0.15 - dl * 0.5, 0.2, znak, 0.9)


def podest(s):
    """Podest jak w grze (te same wymiary i wysokość blatu 2,15), w jasnych, gładkich kolorach, z płytkami na blacie."""
    with s.grupa("Podest"):
        s.walec("Stopień kontur", (0, 0.3, 0), 8.08, 0.6, "tusz", os="y")
        s.walec("Stopień", (0, 0.36, 0), 7.95, 0.72, "podest_cien", os="y")
        s.walec("Bęben podkład", (0, 1.25, 0), 7.0, 1.1, "fuga", os="y")
        n = 16
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n
            s.blok("Kamień podestu", (7.0 * math.sin(a), 1.25, 7.0 * math.cos(a)), (2.45, 0.92, 0.6),
                   "podest" if i % 3 else "podest2", rot=(0, math.degrees(a), 0))
        s.walec("Rant tusz", (0, 1.8, 0), 7.4, 0.16, "tusz", os="y")
        s.walec("Złota obwódka", (0, 1.98, 0), 7.12, 0.26, "zloto", os="y")
        s.walec("Blat tusz", (0, 2.02, 0), 6.5, 0.2, "tusz", os="y")
        s.walec("Blat podestu", (0, 2.05, 0), 6.32, 0.2, "podest_gora", os="y")
        with s.cechy(cien=False, kolizja=False):
            for i in range(6):                                        # spoiny płytek blatu
                s.blok("Spoina blatu", (0, 2.13, 0), (12.5, 0.05, 0.14), "podest_fuga", rot=(0, i * 30, 0))
            s.walec("Pierścień spoina", (0, 2.135, 0), 5.2, 0.05, "podest_fuga", os="y")
            s.walec("Pierścień płytek", (0, 2.14, 0), 5.06, 0.05, "podest_gora", os="y")
            for i in range(6):
                s.blok("Spoina blatu", (0, 2.145, 0), (10.0, 0.05, 0.14), "podest_fuga", rot=(0, i * 30 + 15, 0))
            s.walec("Pierścień złoty", (0, 2.15, 0), 4.05, 0.06, "zloto2", os="y")
            s.walec("Środek podestu", (0, 2.155, 0), 3.82, 0.06, "podest_srodek", os="y")
            s.walec("Łapa", (0, 2.165, 0.55), 1.15, 0.05, "zloto_lam", os="y")           # znak łapy na środku blatu
            for dx, dz in ((-1.35, -0.75), (-0.5, -1.5), (0.5, -1.5), (1.35, -0.75)):
                s.walec("Łapa palec", (dx, 2.165, dz), 0.5, 0.05, "zloto_lam", os="y")


def zastrzal(s, nazwa, p1, p2, z=0.5):
    """Ukośna belka szkieletu na licu ściany, z konturem."""
    s.belka(nazwa + " kontur", (p1[0], p1[1], z - 0.1), (p2[0], p2[1], z - 0.1), 1.0, "tusz", "SmoothPlastic", szer=0.4)
    s.belka(nazwa, (p1[0], p1[1], z), (p2[0], p2[1], z), 0.7, "drewno2", "SmoothPlastic", szer=0.45)


def girlanda(s, x0, x1, y, z, zwis=1.1, n=13):
    """Sznur kolorowych proporczyków zwisający łukiem między dwoma punktami (płaszczyzna XY, lico ku +z)."""
    kol = ("czerwien", "zolty", "turkus", "granat", "fiolet", "dywan_z")
    with s.grupa("Girlanda"), s.cechy(kolizja=False, cien=False):
        pop = None
        for i in range(n + 1):
            t = i / float(n)
            px, py = x0 + (x1 - x0) * t, y - zwis * 4 * t * (1 - t)
            if pop:
                s.belka("Sznur", (pop[0], pop[1], z), (px, py, z), 0.1, "sznur", "SmoothPlastic", szer=0.1)
                mx, my = (pop[0] + px) / 2.0, (pop[1] + py) / 2.0
                for d in (-1, 1):
                    stara.trojkat(s, "Proporczyk", (mx, my - 0.05), d * 0.5, -1.15, z + 0.02, 0.1, kol[(i - 1) % len(kol)])
            pop = (px, py)


def roslina(s, pos, k=1.0):
    x, y, z = pos
    with s.grupa("Rosliny"), s.cechy(kolizja=False):
        s.walec("Doniczka", (x, y + 0.45 * k, z), 0.55 * k, 0.9 * k, "doniczka", os="y")
        s.walec("Doniczka rant", (x, y + 0.9 * k, z), 0.65 * k, 0.2 * k, "doniczka", os="y")
        for dx, dy, dz, r, kolor in ((0, 1.5, 0, 1.3, "lisc"), (-0.5, 1.9, 0.1, 0.9, "lisc2"), (0.5, 2.0, -0.1, 0.85, "lisc2"), (0.05, 2.4, 0.1, 0.8, "lisc")):
            s.kula("Liście", (x + dx * k, y + dy * k, z + dz * k), r * k, kolor)


def latarnia(s, nazwa, x, z, y_hak, dl):
    with s.grupa("Latarnie"), s.cechy(kolizja=False):
        s.blok(nazwa + " łańcuch", (x, y_hak - dl / 2.0, z), (0.14, dl, 0.14), "zelazo")
        y = y_hak - dl
        s.blok(nazwa + " daszek", (x, y - 0.15, z), (1.3, 0.3, 1.3), "zelazo")
        s.blok(nazwa + " szkło", (x, y - 1.05, z), (0.95, 1.5, 0.95), "ogien2", "Neon")
        for dx in (-1, 1):
            for dz in (-1, 1):
                s.blok(nazwa + " pręt", (x + dx * 0.5, y - 1.05, z + dz * 0.5), (0.14, 1.6, 0.14), "zelazo")
        s.blok(nazwa + " dno", (x, y - 1.95, z), (1.2, 0.25, 1.2), "zelazo")


def sciana_tylna(s, rnd):
    with s.grupa("Sciana tylna"):
        s.blok("Tynk", (0, WYS / 2.0, -0.5), (2 * W + 1, WYS, 1.0), "tynk")
        s.blok("Cokół podkład", (0, COKOL / 2.0, 0.05), (2 * W, COKOL, 0.3), "fuga")
        kamienie(s, rnd, -W, W, 0.0, COKOL)
        # szkielet z miodowego drewna: słupy, rygiel nad cokołem, oczep
        belka_sc(s, "Rygiel", (0, COKOL + 0.35, 0.45), (2 * W, 0.7, 0.5))
        belka_sc(s, "Oczep", (0, WYS - 0.55, 0.5), (2 * W, 1.1, 0.6))
        for x in (-W + 0.6, -8.6, 8.6, W - 0.6):
            belka_sc(s, "Słup", (x, WYS / 2.0, 0.55), (1.1, WYS, 0.7))
        belka_sc(s, "Nadproże", (0, 13.75, 0.5), (16.0, 0.6, 0.5), "drewno2")
        for d in (-1, 1):                                             # zastrzały w skrajnych polach
            zastrzal(s, "Zastrzał", (d * (W - 1.2), COKOL + 0.8), (d * 15.2, 13.6))
            zastrzal(s, "Zastrzał", (d * 9.2, COKOL + 0.8), (d * 13.6, 9.2))
    with s.uklad(pos=(0, 0, 0.05)):
        okno(s)
    # chorągwie z łapką po obu stronach okna
    for x, kolor, znak in ((-11.0, "czerwien", "zolty"), (11.0, "zolty", "pomarancz")):
        with s.uklad(pos=(x, 13.0, 1.0)):
            choragiew(s, "Chorągiew", kolor, znak)
    girlanda(s, -8.0, 8.0, 14.6, 1.5)
    for x in (-7.0, 7.0):                                             # rośliny na końcach parapetu
        roslina(s, (x, 3.4, 0.9), 0.8)
    for x in (-8.6, 8.6):                                             # małe pochodnie na słupach przy oknie
        with s.uklad(pos=(x, 6.2, 1.3), skala=0.55):
            stara.pochodnia(s, "Pochodnia")


def sciana_boczna(s, rnd, kamien_do=COKOL):
    """Ściana boczna w układzie ściany (lico z = 0, +z do wnętrza); x ściany: −TYL (tył sali) … +PRZOD."""
    with s.grupa("Sciany boczne"):
        dl = TYL + PRZOD
        sx = (PRZOD - TYL) / 2.0
        s.blok("Tynk", (sx, WYS / 2.0, -0.5), (dl + 1, WYS, 1.0), "tynk")
        s.blok("Cokół podkład", (sx, kamien_do / 2.0, 0.05), (dl, kamien_do, 0.3), "fuga")
        kamienie(s, rnd, -TYL, PRZOD, 0.0, kamien_do, rzad=1.4 if kamien_do < 6 else 1.9)
        belka_sc(s, "Oczep", (sx, WYS - 0.55, 0.5), (dl, 1.1, 0.6))
        if kamien_do < WYS - 2:
            belka_sc(s, "Rygiel", (sx, kamien_do + 0.35, 0.45), (dl, 0.7, 0.5))
        for x in (-7.5, 0.5, 8.5, 17.0):
            belka_sc(s, "Słup", (x, WYS / 2.0, 0.55), (1.0, WYS, 0.7))
        if kamien_do < WYS - 2:
            zastrzal(s, "Zastrzał", (-14.2, kamien_do + 0.8), (-8.2, 13.6))
            zastrzal(s, "Zastrzał", (-0.2, kamien_do + 0.8), (-6.8, 13.6))


def kominek(s, rnd):
    """Okrągły kominek z jasnego kamienia: (0, 0, 0) = środek wieży na podłodze, palenisko ku +z."""
    R = 4.3
    with s.grupa("Kominek"):
        s.walec("Wieża kominka", (0, WYS / 2.0, 0), R, WYS, "komin", os="y")
        s.walec("Cokół kominka", (0, 0.5, 0), R + 0.5, 1.0, "komin2", os="y")
        for _ in range(38):                                           # pojedyncze kamienie na obwodzie (strona widoczna)
            a = math.radians(rnd.uniform(-95, 95))
            y = rnd.uniform(1.6, WYS - 1.0)
            if abs(a) < 0.62 and y < 9.4:
                continue
            sw, sh = rnd.uniform(1.1, 1.8), rnd.uniform(0.7, 1.0)
            s.blok("Kamień wieży kontur", ((R - 0.03) * math.sin(a), y, (R - 0.03) * math.cos(a)), (sw + 0.2, sh + 0.2, 0.22),
                   "komin_kontur", rot=(0, math.degrees(a), 0))
            s.blok("Kamień wieży", ((R + 0.05) * math.sin(a), y, (R + 0.05) * math.cos(a)), (sw, sh, 0.22),
                   rnd.choice(("komin2", "komin3", "komin2")), rot=(0, math.degrees(a), 0))
        # palenisko: ciemny otwór z łukiem, kamienie łuku, ogień, polana
        z = R - 0.25
        s.blok("Podstawa paleniska", (0, 0.55, z + 0.9), (6.6, 1.1, 2.6), "komin2")
        obrys(s, "Podstawa paleniska", (0, 0.55, z + 0.9), (6.6, 1.1, 2.6), zapas=0.12)
        s.blok("Palenisko", (0, 2.2, z + 0.25), (3.3, 2.2, 0.6), "sadza")
        s.walec("Palenisko łuk", (0, 3.3, z + 0.25), 1.65, 0.6, "sadza", os="z")
        n = 8
        for j in range(n + 1):
            a = math.pi * j / n
            s.blok("Kamień łuku kontur", (2.25 * math.cos(a), 3.3 + 2.25 * math.sin(a), z + 0.38), (1.25, 1.15, 0.7),
                   "komin_kontur", rot=(0, 0, math.degrees(a) - 90))
            s.blok("Kamień łuku", (2.25 * math.cos(a), 3.3 + 2.25 * math.sin(a), z + 0.45), (1.05, 0.95, 0.7),
                   "komin3" if j % 2 else "komin2", rot=(0, 0, math.degrees(a) - 90))
        for d in (-1, 1):
            s.blok("Filar paleniska", (d * 2.25, 2.15, z + 0.45), (1.0, 2.3, 0.7), "komin3")
        with s.grupa("Plomienie"), s.cechy(kolizja=False, cien=False):
            s.kula("Ogień", (0, 2.0, z + 0.7), 1.5, "ogien", "Neon", alfa=0.15)
            s.kula("Ogień", (0.1, 2.75, z + 0.7), 1.0, "ogien", "Neon", alfa=0.15)
            s.kula("Żar", (0, 1.9, z + 0.8), 0.95, "ogien2", "Neon")
            s.kula("Żar", (-0.05, 2.5, z + 0.8), 0.55, "ogien2", "Neon")
        for d in (-1, 1):
            s.walec("Polano", (d * 0.35, 1.3, z + 0.8), 0.28, 2.3, "drewno_ciemne", "Wood", os="x", rot=(0, d * 28, 0))
        # gzyms, tarcza i skrzyżowane miecze
        s.blok("Gzyms", (0, 6.5, z + 0.9), (7.6, 0.55, 2.0), "drewno")
        obrys(s, "Gzyms", (0, 6.5, z + 0.9), (7.6, 0.55, 2.0), zapas=0.12)
        with s.cechy(kolizja=False):
            for d in (-1, 1):
                s.belka("Miecz", (d * 2.3, 8.2, z + 0.42), (-d * 2.3, 12.2, z + 0.42), 0.32, "stal", "Metal", szer=0.12)
                s.belka("Rękojeść", (d * 2.3, 8.2, z + 0.44), (d * 1.75, 8.68, z + 0.44), 0.4, "drewno_ciemne", "Wood", szer=0.16)
            s.walec("Tarcza rant", (0, 10.2, z + 0.5), 1.95, 0.2, "stal", "Metal", os="z")
            s.walec("Tarcza", (0, 10.2, z + 0.58), 1.65, 0.2, "drewno", os="z")
            s.blok("Tarcza krzyż", (0, 10.2, z + 0.7), (3.2, 0.3, 0.06), "stal", "Metal", rot=(0, 0, 45))
            s.blok("Tarcza krzyż", (0, 10.2, z + 0.7), (3.2, 0.3, 0.06), "stal", "Metal", rot=(0, 0, -45))
            s.walec("Tarcza guz", (0, 10.2, z + 0.74), 0.5, 0.16, "stal", "Metal", os="z")


def polki(s):
    """Półki z miksturami i księgami na prawej ścianie (układ ściany)."""
    with s.grupa("Polki"), s.cechy(kolizja=False):
        kol = ("eliksir_r", "eliksir_t", "eliksir_z", "eliksir_f", "ogien")
        for i, y in enumerate((6.4, 9.3, 12.2)):
            s.blok("Półka", (0.6, y, 1.0), (9.6, 0.4, 1.9), "drewno2")
            obrys(s, "Półka", (0.6, y, 1.0), (9.6, 0.4, 1.9), zapas=0.1, cofnij=0.0)
            for d in (-1, 1):
                s.klin("Wspornik", (0.6 + d * 4.0, y - 0.75, 0.75), (0.35, 1.1, 1.4), "drewno_ciemne", rot=(0, 0, 180))
            for k in range(3):
                stara.eliksir(s, (-3.2 + k * 1.15 + i * 0.3, y + 0.2, 1.1), kol[(k + i) % len(kol)], r=0.42 if (k + i) % 2 else 0.5)
            stara.ksiazki(s, (1.6 + (i % 2) * 0.6, y + 0.2, 1.05), n=3 + i % 2)
            if i == 1:
                stara.sloj(s, (4.3, y + 0.2, 1.1), "zolty")


def lada(s):
    """Lada ze stołkami w prawym pierwszym planie (współrzędne sali)."""
    with s.grupa("Lada"):
        x, z0, z1 = 15.6, 0.5, 12.5
        s.blok("Lada", (x, 1.75, (z0 + z1) / 2.0), (3.0, 3.5, z1 - z0), "drewno")
        for z in (z0 + 1.2, (z0 + z1) / 2.0, z1 - 1.2):
            s.blok("Lada listwa", (x - 1.52, 1.75, z), (0.1, 3.2, 0.5), "drewno_ciemne")
        s.blok("Blat kontur", (x - 0.15, 3.56, (z0 + z1) / 2.0), (3.9, 0.2, z1 - z0 + 0.6), "tusz")
        s.blok("Blat", (x - 0.15, 3.8, (z0 + z1) / 2.0), (3.7, 0.4, z1 - z0 + 0.4), "drewno_jasne")
        stara.kufel(s, (x - 0.4, 4.0, 3.2), ry=200)
        stara.eliksir(s, (x + 0.2, 4.0, 8.4), "eliksir_t")
        with s.cechy(kolizja=False):
            s.walec("Talerz", (x - 0.3, 4.06, 5.6), 0.95, 0.12, "biel", os="y")
            s.blok("Ser", (x - 0.3, 4.42, 5.6), (1.0, 0.6, 0.8), "ser", rot=(0, 25, 0))
            s.walec("Chleb", (x - 0.2, 4.35, 10.6), 0.5, 1.7, "chleb", os="z", rot=(0, 20, 0))
            for dx, dz in ((0.0, 0.0), (0.55, 0.2), (0.25, 0.55)):
                s.kula("Jabłko", (x + 0.1 + dx, 4.32, 1.7 + dz), 0.62, "jablko")
    roslina(s, (15.9, 4.0, 11.9), 0.75)
    with s.grupa("Stolki"):
        for i, z in enumerate((2.6, 6.4, 10.2)):
            stara.stolek(s, (12.6 + (i % 2) * 0.4, 0.18, z), h=2.5, faza=i * 0.7)


def strop(s):
    with s.grupa("Strop"), s.cechy(kolizja=False):
        s.blok("Deski stropu", (0, WYS + 0.5, (PRZOD - TYL) / 2.0), (2 * W + 1, 1.0, TYL + PRZOD + 1), "deski_dachu")
        for z in range(int(-TYL) + 2, int(PRZOD), 3):                 # szczeliny desek
            s.blok("Szczelina", (0, WYS - 0.02, z), (2 * W, 0.06, 0.14), "drewno_ciemne")
        for x in (-12.5, -4.2, 4.2, 12.5):                            # belki wzdłuż sali (zbiegają się w perspektywie)
            s.blok("Belka stropu kontur", (x, WYS - 0.42, (PRZOD - TYL) / 2.0), (1.5, 0.3, TYL + PRZOD - 0.3), "tusz")
            s.blok("Belka stropu", (x, WYS - 0.7, (PRZOD - TYL) / 2.0), (1.2, 0.9, TYL + PRZOD), "drewno")
        for z in (-9.0, 1.0):
            s.blok("Ściąg kontur", (0, WYS - 1.42, z), (2 * W - 0.3, 0.3, 1.4), "tusz")
            s.blok("Ściąg", (0, WYS - 1.7, z), (2 * W, 0.9, 1.1), "drewno2")


def rekwizyty(s):
    with s.grupa("Skrzynie"):
        stara.skrzynia(s, "Skrzynia", (-13.2, 0.18, -11.6), a=3.0, ry=8)
        stara.skrzynia(s, "Skrzynia", (-9.8, 0.18, -12.0), a=3.0, ry=-6)
        stara.skrzynia(s, "Skrzynia", (-11.8, 3.2, -11.9), a=2.8, ry=14)
    with s.grupa("Beczki"):
        stara.beczka(s, "Beczka", (-16.2, 0.18, -3.5), r=1.7, h=3.8, jablka=True)
        stara.beczka(s, "Beczka", (-13.4, 0.18, 0.8), r=1.5, h=3.4)
        stara.beczka(s, "Beczka", (-16.6, 0.18, 2.6), r=1.5, h=3.4, jablka=True)
        stara.beczka(s, "Beczka", (10.6, 0.18, -11.9), r=1.2, h=2.6)


def buduj(s):
    rnd = random.Random(8)
    podloga(s, rnd)
    dywan(s)
    with s.uklad(pos=(0, 0, -TYL)):
        sciana_tylna(s, rnd)
    with s.uklad(pos=(W, 0, 0), obrot=(0, -90, 0)):                   # prawa: błękitny kamień do stropu, półki
        sciana_boczna(s, rnd, kamien_do=WYS - 1.1)
        with s.uklad(pos=(-0.5, 0, 0)):
            polki(s)
    with s.uklad(pos=(-W, 0, 0), obrot=(0, 90, 0)):                   # lewa: tynk nad niskim cokołem
        sciana_boczna(s, rnd)
    with s.uklad(pos=(W - 4.6, 0, -TYL + 4.4), obrot=(0, -38, 0)):
        kominek(s, rnd)
    strop(s)
    stara.zyrandol(s, "Żyrandol lewy", (-9.0, 11.6, -3.0), 3.0, WYS - 1.0, 6, 0.4, 22)
    stara.zyrandol(s, "Żyrandol prawy", (9.0, 11.6, -3.0), 3.0, WYS - 1.0, 6, 0.4, 22)
    latarnia(s, "Latarnia lewa", -6.6, -11.0, WYS - 1.0, 2.6)
    latarnia(s, "Latarnia prawa", 6.6, -11.0, WYS - 1.0, 2.6)
    lada(s)
    rekwizyty(s)
    podest(s)                                                          # wymiary podestu jak w grze (figury stają tak samo)


def main():
    s = Scena(KONTENER, paleta=PALETA)
    with s.uklad(pos=PRZESUNIECIE):
        buduj(s)
    s.obrysy = []                                                      # bez Highlightów w podglądzie (limit 31 w silniku)
    s.zapisz(os.path.join(TU, "czesci.json"))
    px, py, pz = PRZESUNIECIE
    (kx, ky, kz), (cx, cy, cz) = KAMERA
    with open(os.path.join(TU, "ujecia.json"), "w", encoding="utf-8") as f:
        json.dump([["a_gracz", [px + kx, py + ky, pz + kz], [px + cx, py + cy, pz + cz], 22, None]], f)
    st = s.statystyki()
    print("ok: %d części, %d grup" % (st["czesci"], len(st["grupy"])))
    print("zakres:", st["zakres"])
    uw = s.sprawdz(min_y=PRZESUNIECIE[1] - 6)
    for u in uw[:20]:
        print("  -", u)


if __name__ == "__main__":
    main()
