#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wstępny model JASNEJ sali wyboru klasy — podgląd według konceptu z 8.12.2026 (pytanie 198, Paweł: „spróbuj mi zrobić
wstępny model nowej sali wyboru postaci zgodnie z referencją”). Referencja: assets/makiety/candy-sky/17_sala_koncept.jpg.
    python -B swiat/wybor_klasy_jasna/generuj.py            # → czesci.json + ujecia.json
    python tools/studio_buduj.py swiat/wybor_klasy_jasna/czesci.json

Wersja 2 (8.12, Paweł: „Udoskonal ten model poglądowy sali”): podest z płytkami i łapą, chorągwie w żywych kolorach,
ukośne belki, girlanda proporczyków, kamienie kominka z konturem, rekwizyty na ladzie, rośliny; światła, snop i pyłki
stawia tools/studio/sala_jasna_swiatla.luau (po każdej przebudowie kontenera uruchom go ponownie).

Wersja 3 (8.12, Paweł: „staraj się maksymalnie oddać […] tą kolorystykę […] jak na referencji […] nie takie
ciężkie, ciemne kreski […] żeby one były maksymalnie cienkie”): paleta pobrana z referencji (kremowy tynk, miodowe
drewno, jasnoszara podłoga, szary kamień podestu i kominka), cienki brązowy kontur, własne beczki, skrzynie, stołki,
żyrandole i pochodnie bez ciemnych okuć, kamienny łuk w lewej ścianie, chorągwie z ostrym końcem jak na obrazku,
pierścienie przy podeście szare z jednym złotym paskiem (Paweł: bez kolorowych pasków). Girlanda, rośliny i ukośne
belki z wersji 2 wypadły — nie ma ich na referencji.

Od 10.12.2026 (Paweł: „zamieniamy starą salkę” na tę z makiety) to SALA W GRZE: kontener Workspace/WyborKlasy
w (0, 400, 4000), w miejscu starej sali. Stara sala (swiat/wybor_klasy) zostaje w repo jako źródło rekwizytów i podestu
(importowanych niżej) i da się ją odbudować: python tools/studio_buduj.py swiat/wybor_klasy/czesci.json --obrysy.
Po budowie: python tools/studio/sala_jasna_swiatla.luau (światła, snop, pyłki, grupy trwałe przy streamingu).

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

KONTENER = "Workspace/WyborKlasy"               # sala w grze od 10.12.2026 (wcześniej podgląd WyborKlasyJasnaPodglad)
PRZESUNIECIE = (0.0, 400.0, 4000.0)          # środek podestu = ClassData.Scene.center (bez wysokości blatu)
KAMERA = stara.KAMERA
W, TYL, PRZOD, WYS = 20.0, 15.0, 26.0, 15.0
COKOL = 2.2                                  # niski cokół z niebieskiego kamienia
SLUP = 9.4                                   # słupy tylnej ściany po bokach okna

PALETA = dict(stara.PALETA)
PALETA.update({
    # kontur: ciepły brąz, kładziony cienko (0,09 studa) — nie czarna gruba kreska
    "tusz": "6B4220",
    # kreski detalu (Paweł 8.12): między kamieniami podestu, klepkami beczek, deskami skrzyń i lady. Ciemniejszy odcień
    # materiału zamiast czerni i grubość ok. 0,1 studa — cieńsza czarna kreska rwała się na pikselach
    "kreska_kamien": "596074", "kreska_beczka": "6A3216", "kreska_stal": "4C5474", "kreska_skrzynia": "8A5218",
    "kreska_drewno": "96581C", "kreska_lada": "86491A",
    # tynk i drewno z referencji: krem i miód
    "tynk": "F2D9AE", "tynk2": "EBD0A4", "drewno": "DB9336", "drewno2": "E8AB4C", "drewno_ciemne": "B26B22",
    "drewno_jasne": "F2C470", "deski": "C27F2C", "deski_dachu": "E2A248",
    # niebieski kamień cokołu i pasa pod stropem
    "fuga": "5E86B2", "kamien": "8DB3D6", "kamien2": "7BA4CB", "kamien3": "A5C5E1",
    # podłoga: jasne szaroniebieskie płyty, cienka spoina
    "plyta": "A3B9D2", "plyta2": "90A9C6", "plyta3": "B5C8DC", "fuga_podlogi": "5C7CAB",
    # szary kamień: kominek, okno, łuk przejścia
    "komin": "C2BCB4", "komin2": "ADA79F", "komin3": "D6D1C9", "komin_kontur": "6F6860", "sadza": "4A3F4C",
    "rama_okna": "E0D8C6", "rama_okna2": "8C8170", "wneka": "9AA9C0", "wneka2": "8495AF",
    # tkaniny
    "czerwien": "DC4A44", "turkus": "2FA896", "zolty": "F2B920", "pomarancz": "EE8A1E",
    # dzień za oknem
    "niebo": "74C6F6", "niebo2": "A6DEFC", "chmura": "FFFFFF",
    # podest: szary kamień, złoty rant, bladoniebieski blat
    "podest": "A2A7B4", "podest2": "B6BAC5", "podest_cien": "8B92A2", "fuga_podestu": "687084",
    "podest_gora": "B4E0F3", "podest_srodek": "C8EAF8", "podest_fuga": "5FA6CC",
    "zloto": "FBBE2A", "zloto2": "E89C1C", "zloto_lam": "FFD24C",
    # rekwizyty
    "beczka": "A85A2A", "beczka2": "BC6C34", "obrecz": "6F789C", "skrzynia": "D08A36", "skrzynia_rama": "A9661F",
    "lada": "BD722A", "lada2": "A25E1E", "zyr": "B47A42", "zyr2": "8F5F32", "zelazo": "6E5D56", "stal": "BFC9D8",
    "swieca": "FFF6E0", "jablko": "E0392F",
})

KONTUR = 0.12


def obrys(s, nazwa, pos, size, zapas=KONTUR, cofnij=0.08, os_="z"):
    s.podkladka(nazwa + " kontur", pos, size, "tusz", zapas=zapas, cofnij=cofnij, os=os_)


def belka_sc(s, nazwa, pos, size, kolor="drewno"):
    """Belka na licu ściany (układ ściany: lico z = 0, +z do wnętrza) z cienkim konturem."""
    obrys(s, nazwa, pos, size)
    s.blok(nazwa, pos, size, kolor)


def kamienie(s, rnd, x0, x1, y0, y1, rzad=1.1, z=0.12, kolory=("kamien", "kamien", "kamien2", "kamien3"), gl=0.5,
             szer=(1.9, 3.3)):
    y = y0
    k = 0
    while y < y1 - 0.2:
        h = min(rzad, y1 - y)
        x = x0 - (rnd.uniform(0.0, 1.6) if k % 2 else 0.0)
        while x < x1:
            sz = rnd.uniform(*szer)
            a, b = max(x, x0), min(x + sz, x1)
            if b - a > 0.5:
                s.blok("Kamień", ((a + b) / 2.0, y + h / 2.0, z), (b - a - 0.13, h - 0.13, gl), rnd.choice(kolory))
            x += sz
        y += h
        k += 1


def podloga(s, rnd):
    """Jasne płyty różnej wielkości z cienką spoiną (jak na referencji), bez płyt pod pierścieniami podestu."""
    with s.grupa("Podloga"):
        s.blok("Podłoga podkład", (0, -0.44, (PRZOD - TYL) / 2.0), (2 * W + 3, 1.2, TYL + PRZOD + 3), "fuga_podlogi")  # spoina prawie równo z płytami — widać ją też pod płaskim kątem
        with s.cechy(cien=False):
            z = -TYL + 0.3
            while z < PRZOD - 1.0:
                gl = rnd.choice((2.8, 3.2, 3.6))
                x = -W + 0.3 - rnd.uniform(0.0, 2.4)
                while x < W - 0.3:
                    sz = rnd.uniform(3.0, 5.6)
                    a, b = max(x, -W + 0.3), min(x + sz, W - 0.3)
                    cx, cz = (a + b) / 2.0, z + gl / 2.0
                    if b - a > 0.9 and math.hypot(cx, cz) > 8.4:
                        s.blok("Płyta", (cx, 0.09, cz), (b - a - 0.24, 0.18, gl - 0.24), rnd.choice(("plyta", "plyta", "plyta2", "plyta3")))
                    x += sz
                z += gl
            s.walec("Płyta pod podestem", (0, 0.09, 0), 11.6, 0.18, "plyta", os="y")


def dywan(s):
    """Pierścienie u stóp podestu: jeden złoty pasek, reszta w szarościach kamienia podestu (Paweł 8.12: bez kolorowych)."""
    with s.grupa("Dywan"), s.cechy(cien=False, kolizja=False):
        for r, h, kolor in ((10.28, 0.07, "tusz"), (10.2, 0.24, "zloto"), (9.78, 0.26, "podest_cien"), (9.66, 0.28, "podest2"),
                            (8.5, 0.3, "podest")):
            s.walec("Dywan", (0, h / 2.0, 0), r, h, kolor, os="y")


def chmura(s, x, y, z, k=1.0):
    for dx, dy, r in ((-1.1, 0.0, 0.8), (0.0, 0.35, 1.1), (1.15, 0.05, 0.75), (0.1, -0.25, 0.9)):
        s.walec("Chmura", (x + dx * k, y + dy * k, z), r * k, 0.06, "chmura", os="z")


def luk_kamienny(s, nazwa, cx, y_sp, pr, gr, z, dol, n=9, kolor="rama_okna", spoina="rama_okna2", gleb=0.6):
    """Kamienna oprawa otworu z łukiem: światło otworu ma połowę szerokości `pr`, łuk zaczyna się na y_sp, oprawa
    ma grubość `gr`, dół na `dol`. Cienki kontur, spoiny kamieni na łuku i filarach."""
    s.blok(nazwa + " kontur", (cx, (dol + y_sp) / 2.0, z - 0.1), (2 * (pr + gr + KONTUR), y_sp - dol, gleb), "tusz")
    s.walec(nazwa + " łuk kontur", (cx, y_sp, z - 0.1), pr + gr + KONTUR, gleb, "tusz", os="z")
    s.blok(nazwa, (cx, (dol + y_sp) / 2.0, z), (2 * (pr + gr), y_sp - dol, gleb), kolor)
    s.walec(nazwa + " łuk", (cx, y_sp, z), pr + gr, gleb, kolor, os="z")
    for j in range(1, n):
        a = math.pi * j / n
        s.blok(nazwa + " spoina", (cx + (pr + gr / 2.0) * math.cos(a), y_sp + (pr + gr / 2.0) * math.sin(a), z + gleb / 2.0 + 0.01),
               (0.1, gr - 0.12, 0.06), spoina, rot=(0, 0, math.degrees(a) - 90))
    yy = dol + 1.3
    while yy < y_sp - 0.3:
        for d in (-1, 1):
            s.blok(nazwa + " spoina", (cx + d * (pr + gr / 2.0), yy, z + gleb / 2.0 + 0.01), (gr - 0.12, 0.1, 0.06), spoina)
        yy += 1.3


def okno(s):
    """Potrójne okno z kamiennymi łukami: (0, 0, 0) = środek ściany na podłodze, lico ściany z = 0, +z do wnętrza.
    Niebo i chmury to płaskie tarcze na ścianie (bez otworu) — wystarcza na podgląd z kamery gracza."""
    with s.grupa("Okno"), s.cechy(kolizja=False, cien=False):
        pr, gr, dol = 1.85, 1.15, 3.3
        for i, (cx, top) in enumerate(((-5.0, 9.4), (5.0, 9.4), (0.0, 11.0))):
            luk_kamienny(s, "Rama okna", cx, top, pr, gr, 0.3 + (0.03 if i == 2 else 0.0), dol)
            zz = 0.36 + (0.03 if i == 2 else 0.0)
            s.blok("Niebo", (cx, (dol + top) / 2.0, zz), (2 * pr, top - dol, 0.6), "niebo")
            s.walec("Niebo łuk", (cx, top, zz), pr, 0.6, "niebo", os="z")
            s.blok("Niebo dół", (cx, dol + 1.3, zz + 0.02), (2 * pr, 2.6, 0.6), "niebo2")
            chmura(s, cx + (0.4, -0.3, 0.2)[i], (7.4, 8.2, 9.6)[i], zz + 0.33, (0.8, 0.75, 0.95)[i])
        chmura(s, -0.6, 6.0, 0.72, 0.6)
        obrys(s, "Parapet", (0, 3.05, 0.8), (16.0, 0.5, 1.5))
        s.blok("Parapet", (0, 3.05, 0.8), (16.0, 0.5, 1.5), "rama_okna")


def lapa(s, x, y, z, kolor, k=1.0):
    with s.cechy(kolizja=False, cien=False):
        s.walec("Łapa", (x, y - 0.25 * k, z), 0.62 * k, 0.08, kolor, os="z")
        for dx, dy in ((-0.72, 0.42), (-0.26, 0.82), (0.26, 0.82), (0.72, 0.42)):
            s.walec("Łapa palec", (x + dx * k, y + dy * k, z), 0.27 * k, 0.08, kolor, os="z")


def choragiew(s, nazwa, kolor, lamowka, znak="zloto_lam", szer=2.8, dl=5.0):
    """Chorągiew z łapką i ostrym końcem (jak na referencji): (0, 0, 0) = środek drążka, płat wisi w dół, lico ku +z."""
    with s.grupa("Choragwie"), s.cechy(kolizja=False):
        zab, m, k = 1.25, 0.24, 0.07
        s.walec(nazwa + " drążek", (0, 0, 0), 0.17, szer + 1.0, "drewno_ciemne", os="x")
        for d in (-1, 1):
            s.kula(nazwa + " gałka", (d * (szer / 2.0 + 0.5), 0, 0), 0.5, "zloto")
        s.blok(nazwa + " kontur", (0, -0.1 - dl / 2.0, -0.06), (szer + 2 * k, dl + 0.1, 0.12), "tusz")
        s.blok(nazwa + " lamówka", (0, -0.15 - dl / 2.0, 0), (szer, dl, 0.14), lamowka)
        s.blok(nazwa, (0, -0.15 - dl / 2.0, 0.06), (szer - 2 * m, dl, 0.14), kolor)
        for d in (-1, 1):                                             # ostry koniec: dwa trójkąty do środka
            stara.trojkat(s, nazwa + " koniec kontur", (0, -0.15 - dl), d * (szer / 2.0 + k), -(zab + 2 * k), -0.06, 0.12, "tusz")
            stara.trojkat(s, nazwa + " koniec lamówka", (0, -0.15 - dl), d * szer / 2.0, -zab, 0, 0.14, lamowka)
            stara.trojkat(s, nazwa + " koniec", (0, -0.15 - dl), d * (szer / 2.0 - m), -(zab - 2 * m), 0.06, 0.14, kolor)
        lapa(s, 0, -0.15 - dl * 0.52, 0.16, znak, 0.8)


def podest(s):
    """Podest jak w grze (te same wymiary i wysokość blatu 2,15): szary kamień w dwóch rzędach, złoty rant, jasny blat."""
    with s.grupa("Podest"):
        s.walec("Stopień kontur", (0, 0.335, 0), 7.95 + KONTUR, 0.07, "tusz", os="y")
        s.walec("Stopień", (0, 0.36, 0), 7.95, 0.72, "podest_cien", os="y")
        s.walec("Bęben podkład", (0, 1.25, 0), 7.2, 1.1, "kreska_kamien", os="y")
        n = 13
        for rz, (y, h) in enumerate(((0.985, 0.55), (1.565, 0.55))):
            for i in range(n):
                a = 2 * math.pi * (i + 0.5 * rz + 0.25) / n
                sa, ca, ro, w = math.sin(a), math.cos(a), (0, math.degrees(a), 0), 3.56
                s.blok("Kamień podestu", (7.0 * sa, y, 7.0 * ca), (w, h, 0.6),
                       ("podest", "podest2", "podest", "podest_cien")[(i + rz) % 4] if (i * 3 + rz) % 5 else "podest2", rot=ro)
                with s.cechy(cien=False, kolizja=False):              # spoina na licu: pas u dołu kamienia i pion na styku z sąsiadem
                    s.blok("Spoina podestu", (7.27 * sa, y - h / 2.0 + 0.05, 7.27 * ca), (w, 0.1, 0.1), "kreska_kamien", rot=ro)
                    b = a + math.pi / n
                    s.blok("Spoina podestu", (7.49 * math.sin(b), y, 7.49 * math.cos(b)), (0.1, h, 0.1), "kreska_kamien", rot=(0, math.degrees(b), 0))
        s.walec("Rant kontur", (0, 1.84, 0), 7.3 + KONTUR, 0.07, "tusz", os="y")
        s.walec("Złota obwódka", (0, 1.98, 0), 7.3, 0.3, "zloto", os="y")
        s.walec("Złota obwódka blask", (0, 2.1, 0), 7.02, 0.1, "zloto_lam", os="y")
        s.walec("Blat kontur", (0, 2.04, 0), 6.38, 0.2, "zloto2", os="y")
        s.walec("Blat podestu", (0, 2.05, 0), 6.3, 0.2, "podest_gora", os="y")
        with s.cechy(cien=False, kolizja=False):
            for i in range(6):                                        # spoiny płytek blatu
                s.blok("Spoina blatu", (0, 2.13, 0), (12.5, 0.05, 0.1), "podest_fuga", rot=(0, i * 30, 0))
            s.walec("Pierścień spoina", (0, 2.135, 0), 5.16, 0.05, "podest_fuga", os="y")
            s.walec("Pierścień płytek", (0, 2.14, 0), 5.06, 0.05, "podest_gora", os="y")
            for i in range(6):
                s.blok("Spoina blatu", (0, 2.145, 0), (10.0, 0.05, 0.1), "podest_fuga", rot=(0, i * 30 + 15, 0))
            s.walec("Pierścień złoty", (0, 2.15, 0), 3.92, 0.06, "zloto", os="y")
            s.walec("Środek podestu", (0, 2.155, 0), 3.8, 0.06, "podest_srodek", os="y")
            s.walec("Łapa", (0, 2.165, 0.55), 1.15, 0.05, "zloto_lam", os="y")           # znak łapy na środku blatu
            for dx, dz in ((-1.35, -0.75), (-0.5, -1.5), (0.5, -1.5), (1.35, -0.75)):
                s.walec("Łapa palec", (dx, 2.165, dz), 0.5, 0.05, "zloto_lam", os="y")


def pochodnia(s, nazwa, k=1.0):
    """Mała pochodnia na ścianie: (0, 0, 0) = punkt na licu, +z do wnętrza. Bez ciemnych okuć."""
    with s.grupa("Pochodnie"), s.cechy(kolizja=False), s.uklad(skala=k):
        s.blok(nazwa + " uchwyt", (0, 0, 0.3), (0.5, 0.5, 0.6), "zelazo")
        with s.uklad(pos=(0, -0.5, 0.6), obrot=(22, 0, 0)):
            s.walec(nazwa + " trzonek", (0, 0.9, 0), 0.2, 1.8, "drewno_ciemne", os="y")
            s.walec(nazwa + " kosz", (0, 1.75, 0), 0.36, 0.45, "zelazo", os="y")
        ty, tz = -0.5 + 2.0 * math.cos(math.radians(22)), 0.6 + 2.0 * math.sin(math.radians(22))
        with s.grupa("Plomienie"), s.cechy(kolizja=False, cien=False):
            s.kula(nazwa + " płomień", (0, ty + 0.35, tz), 0.85, "ogien", "Neon", alfa=0.2)
            s.kula(nazwa + " płomień", (0.03, ty + 0.85, tz), 0.5, "ogien", "Neon", alfa=0.2)
            s.kula(nazwa + " żar", (0, ty + 0.32, tz), 0.5, "ogien2", "Neon")


def latarnia(s, nazwa, x, y, z, wysieg=1.5):
    """Latarnia na wysięgniku ze słupa: (x, y, z) = punkt mocowania wysięgnika na licu słupa, +z do wnętrza."""
    with s.grupa("Latarnie"), s.cechy(kolizja=False):
        s.blok(nazwa + " wysięgnik", (x, y, z + wysieg / 2.0), (0.16, 0.16, wysieg), "zelazo")
        zz = z + wysieg - 0.1
        s.blok(nazwa + " łańcuch", (x, y - 0.45, zz), (0.1, 0.9, 0.1), "zelazo")
        yy = y - 0.9
        stara.trojkat(s, nazwa + " daszek", (x, yy - 0.1), 0.75, 0.6, zz, 1.3, "zelazo")
        stara.trojkat(s, nazwa + " daszek", (x, yy - 0.1), -0.75, 0.6, zz, 1.3, "zelazo")
        s.blok(nazwa + " okap", (x, yy - 0.16, zz), (1.5, 0.14, 1.4), "zelazo")
        s.blok(nazwa + " szkło", (x, yy - 1.05, zz), (0.95, 1.65, 0.95), "ogien2", "Neon")
        for dx in (-1, 1):
            for dz in (-1, 1):
                s.blok(nazwa + " pręt", (x + dx * 0.5, yy - 1.05, zz + dz * 0.5), (0.11, 1.7, 0.11), "zelazo")
        s.blok(nazwa + " dno", (x, yy - 1.98, zz), (1.2, 0.2, 1.2), "zelazo")


def zyrandol(s, nazwa, x, y, z, r, y_hak):
    """Drewniana obręcz ze świecami na trzech łańcuchach (jak na referencji), bez ciemnych okuć."""
    with s.grupa("Zyrandole"), s.cechy(kolizja=False):
        n = 16
        seg = 2 * r * math.sin(math.pi / n) + 0.14
        for i in range(n):
            a = 2 * math.pi * i / n
            px, pz, ro = x + r * math.cos(a), z + r * math.sin(a), (0, -math.degrees(a) + 90, 0)
            s.blok(nazwa + " obręcz", (px, y, pz), (seg, 0.5, 0.62), "zyr", rot=ro)
            s.blok(nazwa + " obręcz spód", (px, y - 0.3, pz), (seg, 0.12, 0.74), "zyr2", rot=ro)
        for i in range(3):
            a = 2 * math.pi * i / 3.0 + 0.5
            s.belka(nazwa + " łańcuch", (x + r * math.cos(a), y + 0.2, z + r * math.sin(a)), (x, y + r * 1.1, z), 0.13, "zelazo", "SmoothPlastic")
        s.blok(nazwa + " pręt", (x, (y + r * 1.1 + y_hak) / 2.0, z), (0.18, y_hak - y - r * 1.1, 0.18), "zelazo")
        for i in range(4):
            a = 2 * math.pi * (i + 0.5) / 4.0
            cx, cz = x + r * math.cos(a), z + r * math.sin(a)
            s.walec(nazwa + " miseczka", (cx, y + 0.31, cz), 0.36, 0.12, "zelazo", os="y")
            s.walec(nazwa + " świeca", (cx, y + 0.82, cz), 0.2, 0.9, "swieca", os="y")
            with s.grupa("Plomienie"), s.cechy(cien=False):
                s.kula(nazwa + " płomień", (cx, y + 1.5, cz), 0.42, "ogien2", "Neon")
                s.kula(nazwa + " płomień", (cx, y + 1.76, cz), 0.22, "ogien", "Neon")


def beczka(s, nazwa, pos, r=1.5, h=3.5, jablka=False):
    with s.grupa("Beczki"), s.uklad(pos=pos):
        s.walec(nazwa, (0, h / 2.0, 0), r, h, "beczka", os="y")
        s.walec(nazwa + " brzuch", (0, h / 2.0, 0), r + 0.14, h * 0.46, "beczka2", os="y")
        for d in (0.17, 0.83):
            s.walec(nazwa + " obręcz", (0, h * d, 0), r + 0.17, 0.26, "obrecz", os="y")
            for dy in (-0.15, 0.15):
                s.walec(nazwa + " obręcz kreska", (0, h * d + dy, 0), r + 0.18 + (0.13 if (d < 0.5) == (dy > 0) else 0.0), 0.07, "kreska_stal", os="y")
        s.walec(nazwa + " rant", (0, h + 0.02, 0), r + 0.03, 0.12, "beczka2", os="y")
        s.walec(nazwa + " wieko kreska", (0, h + 0.045, 0), r - 0.14, 0.1, "kreska_beczka", os="y")
        s.walec(nazwa + " wieko", (0, h + 0.05, 0), r - 0.24, 0.1, "drewno_jasne", os="y")
        with s.cechy(kolizja=False, cien=False):                      # klepki: cienkie pionowe kreski na pobocznicy
            n = 12
            for i in range(n):
                a = 2 * math.pi * (i + 0.5) / n
                s.blok(nazwa + " klepka", (r * math.sin(a), h / 2.0, r * math.cos(a)), (0.1, h - 0.08, 0.08), "kreska_beczka", rot=(0, math.degrees(a), 0))
                s.blok(nazwa + " klepka", ((r + 0.14) * math.sin(a), h / 2.0, (r + 0.14) * math.cos(a)), (0.1, h * 0.46, 0.08), "kreska_beczka", rot=(0, math.degrees(a), 0))
        if jablka:
            with s.cechy(kolizja=False, cien=False):
                for k, (ax, az) in enumerate(((0, 0), (0.6, 0.2), (-0.55, 0.3), (0.1, -0.6), (-0.3, -0.4), (0.45, -0.35))):
                    s.kula(nazwa + " jabłko", (ax * r / 1.5, h + 0.3 + (0.32 if k == 0 else 0.0), az * r / 1.5), 0.7, "jablko")
                    if k < 3:
                        s.blok(nazwa + " listek", (ax * r / 1.5 + 0.1, h + 0.68 + (0.32 if k == 0 else 0.0), az * r / 1.5), (0.26, 0.1, 0.14), "lisc2", rot=(0, 30, 25))


def skrzynia(s, nazwa, pos, a=3.0, ry=0.0):
    with s.grupa("Skrzynie"), s.uklad(pos=pos, obrot=(0, ry, 0)):
        s.blok(nazwa, (0, a / 2.0, 0), (a, a, a), "skrzynia")
        g = 0.34
        for dx in (-1, 1):
            for dz in (-1, 1):
                s.blok(nazwa + " narożnik", (dx * (a / 2.0 - g / 2.0 + 0.07), a / 2.0, dz * (a / 2.0 - g / 2.0 + 0.07)),
                       (g, a + 0.1, g), "skrzynia_rama")
        for yy in (g / 2.0 - 0.02, a - g / 2.0 + 0.02):
            s.blok(nazwa + " rama", (0, yy, 0), (a + 0.08, g, a + 0.08), "skrzynia_rama")
        with s.cechy(kolizja=False, cien=False):
            for yy in (a / 3.0, 2 * a / 3.0):
                s.blok(nazwa + " deska", (0, yy, a / 2.0), (a - 2 * g, 0.09, 0.06), "kreska_skrzynia")
                s.blok(nazwa + " deska", (a / 2.0, yy, 0), (0.06, 0.09, a - 2 * g), "kreska_skrzynia")
            for dx in (-1, 1):
                s.blok(nazwa + " rama kreska", (dx * (a / 2.0 - g + 0.03), a / 2.0, a / 2.0 + 0.045), (0.05, a - 2 * g, 0.05), "kreska_skrzynia")
            for yy in (g + 0.01, a - g - 0.01):
                s.blok(nazwa + " rama kreska", (0, yy, a / 2.0 + 0.045), (a - 2 * g, 0.05, 0.05), "kreska_skrzynia")
        k = a / 2.0 - g
        s.belka(nazwa + " ukos", (-k, g, a / 2.0 + 0.03), (k, a - g, a / 2.0 + 0.03), 0.32, "skrzynia_rama", "SmoothPlastic", szer=0.12)
        s.belka(nazwa + " ukos", (a / 2.0 + 0.03, g, k), (a / 2.0 + 0.03, a - g, -k), 0.32, "skrzynia_rama", "SmoothPlastic", szer=0.12)


def stolek(s, pos, h=2.3, faza=0.0):
    """Stołek na czterech nogach ze szczeblami, jasne drewno, bez ciemnego rantu."""
    x, y, z = pos
    with s.grupa("Stolki"):
        s.walec("Stołek siedzisko", (x, y + h, z), 1.02, 0.42, "drewno", os="y")
        s.walec("Stołek blat", (x, y + h + 0.2, z), 0.9, 0.06, "drewno2", os="y")
        s.walec("Stołek kreska", (x, y + h - 0.19, z), 1.045, 0.08, "kreska_drewno", os="y")
        nogi = []
        for k in range(4):
            a = math.pi / 4.0 + k * math.pi / 2.0 + faza
            g, d = (x + 0.55 * math.cos(a), y + h - 0.2, z + 0.55 * math.sin(a)), (x + 0.95 * math.cos(a), y, z + 0.95 * math.sin(a))
            s.belka("Stołek noga", g, d, 0.3, "drewno", "SmoothPlastic")
            t = 0.62
            nogi.append((g[0] + (d[0] - g[0]) * t, g[1] + (d[1] - g[1]) * t, g[2] + (d[2] - g[2]) * t))
        for k in range(4):
            s.belka("Stołek szczebel", nogi[k], nogi[(k + 1) % 4], 0.15, "drewno_ciemne", "SmoothPlastic")


def kufel(s, pos, ry=0.0):
    x, y, z = pos
    with s.cechy(kolizja=False):
        s.walec("Kufel", (x, y + 0.5, z), 0.45, 1.0, "drewno2", os="y")
        for d in (0.2, 0.8):
            s.walec("Kufel obręcz", (x, y + d, z), 0.49, 0.12, "obrecz", os="y")
        s.walec("Kufel piana", (x, y + 1.02, z), 0.4, 0.08, "biel", os="y")
        a = math.radians(ry)
        s.blok("Kufel ucho", (x + 0.6 * math.cos(a), y + 0.5, z + 0.6 * math.sin(a)), (0.34, 0.56, 0.16), "drewno", rot=(0, -ry, 0))


def sciana_tylna(s, rnd):
    with s.grupa("Sciana tylna"):
        s.blok("Tynk", (0, WYS / 2.0, -0.5), (2 * W + 1, WYS, 1.0), "tynk")
        s.blok("Cokół podkład", (0, COKOL / 2.0, 0.05), (2 * W, COKOL, 0.3), "fuga")
        kamienie(s, rnd, -W, W, 0.0, COKOL)
        # szkielet z miodowego drewna: słupy, rygiel nad cokołem, oczep, nadproże nad oknem
        belka_sc(s, "Rygiel", (0, COKOL + 0.3, 0.45), (2 * W, 0.6, 0.5))
        belka_sc(s, "Oczep", (0, WYS - 0.55, 0.5), (2 * W, 1.1, 0.6))
        for x in (-W + 0.6, -SLUP, SLUP, W - 0.6):
            belka_sc(s, "Słup", (x, WYS / 2.0, 0.55), (1.1, WYS, 0.7))
        belka_sc(s, "Nadproże", (0, 12.9, 0.5), (2 * SLUP - 1.1, 0.7, 0.5), "drewno2")
        belka_sc(s, "Rygiel boczny", (-(SLUP + W) / 2.0, 8.6, 0.45), (W - SLUP - 1.1, 0.6, 0.5), "drewno2")
    with s.uklad(pos=(0, 0, 0.05)):
        okno(s)
    # chorągwie z łapką po obu stronach okna: czerwona i żółta, obie z turkusową lamówką (jak na referencji)
    with s.uklad(pos=(-13.6, 12.6, 0.95)):
        choragiew(s, "Chorągiew czerwona", "czerwien", "turkus")
    with s.uklad(pos=(11.5, 12.6, 0.95)):
        choragiew(s, "Chorągiew żółta", "zolty", "turkus", znak="pomarancz", szer=2.5)
    for i, x in enumerate((-SLUP, SLUP)):                             # latarnia wysoko i pochodnia niżej na słupach przy oknie
        latarnia(s, "Latarnia " + ("lewa", "prawa")[i], x, 12.2, 0.9)
        with s.uklad(pos=(x, 5.6, 0.9)):
            pochodnia(s, "Pochodnia")


def bok(s, rnd, strona):
    """Ściana boczna w układzie ściany (lico z = 0, +z do wnętrza). strona = +1 prawa, −1 lewa; współrzędne podawane
    jako światowe z (−TYL tył sali … PRZOD przód), funkcja u() zamienia je na x układu ściany."""
    def u(z):
        return z * strona

    def odc(z0, z1):
        return (u(z0) + u(z1)) / 2.0, abs(z1 - z0)

    with s.grupa("Sciany boczne"):
        sx, dl = odc(-TYL, PRZOD)
        s.blok("Tynk", (sx, WYS / 2.0, -0.5), (dl + 1, WYS, 1.0), "tynk")
        s.blok("Cokół podkład", (sx, COKOL / 2.0, 0.05), (dl, COKOL, 0.3), "fuga")
        kamienie(s, rnd, min(u(-TYL), u(PRZOD)), max(u(-TYL), u(PRZOD)), 0.0, COKOL)
        belka_sc(s, "Oczep", (sx, WYS - 0.55, 0.5), (dl, 1.1, 0.6))
        belka_sc(s, "Rygiel", (sx, COKOL + 0.3, 0.45), (dl, 0.6, 0.5))
        slupy = (-3.4, 6.0, 15.5) if strona > 0 else (-4.4, 5.0, 14.5)
        for z in slupy:
            belka_sc(s, "Słup", (u(z), WYS / 2.0, 0.55), (1.0, WYS, 0.7))
        if strona > 0:
            # prawa: pas niebieskiego kamienia pod stropem (jak w prawym górnym rogu referencji)
            y0, y1 = 10.3, WYS - 1.1
            s.blok("Pas kamienia podkład", (sx, (y0 + y1) / 2.0, 0.05), (dl, y1 - y0, 0.3), "fuga")
            kamienie(s, rnd, -TYL, PRZOD, y0, y1, rzad=1.2, szer=(2.2, 3.6))
            belka_sc(s, "Rygiel górny", (sx, y0 - 0.3, 0.45), (dl, 0.6, 0.5), "drewno2")
            for z in slupy:
                belka_sc(s, "Słup góra", (u(z), (y0 + WYS) / 2.0, 0.6), (1.0, WYS - y0, 0.7))
        else:
            c, dlr = odc(-4.4, PRZOD)
            belka_sc(s, "Rygiel środkowy", (c, 8.4, 0.45), (dlr, 0.7, 0.5), "drewno2")
            with s.cechy(kolizja=False):                               # kilka odsłoniętych kamieni w tynku
                for dz, dy, w in ((0.0, 0.0, 1.5), (1.6, 0.0, 1.2), (0.5, 0.85, 1.7)):
                    obrys(s, "Kamień w tynku", (u(8.4 + dz), 3.6 + dy, 0.1), (w, 0.75, 0.3), zapas=0.06)
                    s.blok("Kamień w tynku", (u(8.4 + dz), 3.6 + dy, 0.1), (w, 0.75, 0.3), ("kamien", "kamien3", "kamien2")[int(dz * 2) % 3])


def przejscie(s):
    """Kamienny łuk przejścia w lewej ścianie (układ ściany, środek otworu x = 0)."""
    with s.grupa("Przejscie"), s.cechy(kolizja=False, cien=False):
        luk_kamienny(s, "Łuk przejścia", 0, 4.3, 1.75, 1.05, 0.35, 0.0, n=9, kolor="komin3", spoina="komin_kontur", gleb=0.7)
        s.blok("Wnęka", (0, 2.15, 0.42), (3.5, 4.3, 0.7), "wneka")
        s.walec("Wnęka łuk", (0, 4.3, 0.42), 1.75, 0.7, "wneka", os="z")
        s.blok("Wnęka głąb", (-0.5, 2.0, 0.45), (2.5, 4.0, 0.7), "wneka2")
        s.walec("Wnęka głąb łuk", (-0.5, 4.0, 0.45), 1.25, 0.7, "wneka2", os="z")


def kominek(s, rnd):
    """Okrągły kominek z szarego kamienia: (0, 0, 0) = środek wieży na podłodze, palenisko ku +z."""
    R = 3.9
    with s.grupa("Kominek"):
        s.walec("Wieża kominka", (0, WYS / 2.0, 0), R, WYS, "komin", os="y")
        s.walec("Cokół kominka", (0, 0.45, 0), R + 0.5, 0.9, "komin2", os="y")
        for _ in range(40):                                           # pojedyncze kamienie na obwodzie (strona widoczna)
            a = math.radians(rnd.uniform(-95, 95))
            y = rnd.uniform(1.6, WYS - 1.0)
            if abs(a) < 0.72 and y < 9.2:
                continue
            sw, sh = rnd.uniform(1.0, 1.6), rnd.uniform(0.65, 0.95)
            s.blok("Kamień wieży kontur", ((R - 0.04) * math.sin(a), y, (R - 0.04) * math.cos(a)), (sw + 0.12, sh + 0.12, 0.22),
                   "komin_kontur", rot=(0, math.degrees(a), 0))
            s.blok("Kamień wieży", ((R + 0.03) * math.sin(a), y, (R + 0.03) * math.cos(a)), (sw, sh, 0.22),
                   rnd.choice(("komin2", "komin3", "komin3")), rot=(0, math.degrees(a), 0))
        # palenisko: otwór z łukiem, kamienie łuku, ogień, polana
        z = R - 0.25
        s.blok("Podstawa paleniska", (0, 0.4, z + 0.8), (6.0, 0.8, 2.2), "komin3")      # sam jasny kamień, bez brązowej podkładki (Paweł 8.12)
        s.blok("Palenisko", (0, 2.1, z + 0.25), (3.0, 2.2, 0.6), "sadza")
        s.walec("Palenisko łuk", (0, 3.2, z + 0.25), 1.5, 0.6, "sadza", os="z")
        n = 8
        for j in range(n + 1):
            a = math.pi * j / n
            s.blok("Kamień łuku kontur", (2.05 * math.cos(a), 3.2 + 2.05 * math.sin(a), z + 0.38), (1.08, 1.02, 0.7),
                   "komin_kontur", rot=(0, 0, math.degrees(a) - 90))
            s.blok("Kamień łuku", (2.05 * math.cos(a), 3.2 + 2.05 * math.sin(a), z + 0.45), (0.96, 0.9, 0.7),
                   "komin3" if j % 2 else "komin2", rot=(0, 0, math.degrees(a) - 90))
        for d in (-1, 1):
            s.blok("Filar paleniska", (d * 2.05, 2.05, z + 0.45), (0.9, 2.2, 0.7), "komin3")
        with s.grupa("Plomienie"), s.cechy(kolizja=False, cien=False):
            s.kula("Ogień", (0, 1.95, z + 0.7), 1.5, "ogien", "Neon", alfa=0.15)
            s.kula("Ogień", (0.1, 2.7, z + 0.7), 1.0, "ogien", "Neon", alfa=0.15)
            s.kula("Żar", (0, 1.85, z + 0.8), 0.95, "ogien2", "Neon")
            s.kula("Żar", (-0.05, 2.45, z + 0.8), 0.55, "ogien2", "Neon")
        for d in (-1, 1):
            s.walec("Polano", (d * 0.35, 1.25, z + 0.8), 0.26, 2.2, "drewno_ciemne", os="x", rot=(0, d * 28, 0))
        # gzyms, tarcza i skrzyżowane miecze
        obrys(s, "Gzyms", (0, 6.1, z + 0.9), (7.2, 0.55, 2.0))
        s.blok("Gzyms", (0, 6.1, z + 0.9), (7.2, 0.55, 2.0), "drewno")
        s.blok("Gzyms blask", (0, 6.39, z + 0.9), (7.0, 0.06, 1.8), "drewno2")
        with s.cechy(kolizja=False):
            for d in (-1, 1):
                s.belka("Miecz", (d * 2.2, 7.9, z + 0.42), (-d * 2.2, 11.7, z + 0.42), 0.3, "stal", "SmoothPlastic", szer=0.12)
                s.belka("Rękojeść", (d * 2.2, 7.9, z + 0.44), (d * 1.7, 8.33, z + 0.44), 0.36, "drewno_ciemne", "SmoothPlastic", szer=0.16)
                s.belka("Jelec", (d * 1.45, 8.75, z + 0.45), (d * 2.05, 8.1, z + 0.45), 0.2, "zloto", "SmoothPlastic", szer=0.16)
            s.walec("Tarcza kontur", (0, 9.8, z + 0.46), 1.9 + KONTUR, 0.16, "tusz", os="z")
            s.walec("Tarcza rant", (0, 9.8, z + 0.5), 1.9, 0.2, "stal", os="z")
            s.walec("Tarcza", (0, 9.8, z + 0.58), 1.6, 0.2, "drewno", os="z")
            s.blok("Tarcza krzyż", (0, 9.8, z + 0.7), (3.1, 0.28, 0.06), "stal", rot=(0, 0, 45))
            s.blok("Tarcza krzyż", (0, 9.8, z + 0.7), (3.1, 0.28, 0.06), "stal", rot=(0, 0, -45))
            s.walec("Tarcza guz", (0, 9.8, z + 0.74), 0.5, 0.16, "stal", os="z")


def polka(s, x, y, dl):
    obrys(s, "Półka", (x, y, 0.95), (dl, 0.36, 1.7), cofnij=0.0)
    s.blok("Półka", (x, y, 0.95), (dl, 0.36, 1.7), "drewno2")
    for d in (-1, 1):
        s.klin("Wspornik", (x + d * (dl / 2.0 - 0.7), y - 0.68, 0.7), (0.3, 1.0, 1.3), "drewno_ciemne", rot=(0, 0, 180))


def polki(s):
    """Półki z miksturami i księgami na prawej ścianie (układ ściany: x = światowe z)."""
    with s.grupa("Polki"), s.cechy(kolizja=False):
        kol = ("eliksir_z", "eliksir_t", "eliksir_r", "eliksir_f", "eliksir_r", "zolty")
        for i, y in enumerate((5.5, 7.9)):                            # bliżej kominka: dwa rzędy mikstur
            polka(s, -8.6 + 5.0, y, 4.8)
            for k in range(3):
                stara.eliksir(s, (-4.9 + k * 1.2, y + 0.18, 1.05), kol[(k + i * 3) % len(kol)], r=0.42 if (k + i) % 2 else 0.48)
        polka(s, 2.2, 6.4, 5.2)                                        # bliżej kamery: duża butla i księgi
        stara.eliksir(s, (0.6, 6.58, 1.05), "pomarancz", r=0.62)
        stara.ksiazki(s, (2.4, 6.58, 1.0), n=4)
        polka(s, 2.2, 8.9, 5.2)
        stara.ksiazki(s, (0.4, 9.08, 1.0), n=3)
        stara.eliksir(s, (3.6, 9.08, 1.05), "eliksir_t", r=0.45)


def lada(s):
    """Lada ze stołkami po prawej (współrzędne sali): front z desek, jasny blat, kufel."""
    with s.grupa("Lada"):
        x, z0, z1 = 16.4, -3.0, 12.5
        s.blok("Lada", (x, 1.7, (z0 + z1) / 2.0), (3.0, 3.4, z1 - z0), "lada")
        z = z0 + 0.9
        while z < z1 - 0.3:
            s.blok("Lada deska", (x - 1.5, 1.7, z), (0.06, 3.3, 0.1), "kreska_lada")
            z += 1.15
        s.blok("Lada listwa", (x - 1.54, 0.3, (z0 + z1) / 2.0), (0.12, 0.6, z1 - z0), "lada2")
        s.blok("Lada czoło", (x, 1.7, z0 - 0.02), (3.0, 3.4, 0.06), "lada2")
        s.blok("Blat kontur", (x - 0.15, 3.52, (z0 + z1) / 2.0), (3.7 + 2 * KONTUR, 0.2, z1 - z0 + 0.4 + 2 * KONTUR), "tusz")
        s.blok("Blat", (x - 0.15, 3.7, (z0 + z1) / 2.0), (3.7, 0.4, z1 - z0 + 0.4), "drewno2")
        s.blok("Blat blask", (x - 0.15, 3.91, (z0 + z1) / 2.0), (3.4, 0.06, z1 - z0 + 0.1), "drewno_jasne")
        kufel(s, (x - 0.7, 3.92, 0.4), ry=250)
    for i, (sxx, szz) in enumerate(((12.9, -0.9), (12.5, 2.3), (11.9, 5.3))):
        stolek(s, (sxx, 0.18, szz), h=2.3, faza=i * 0.5)


def strop(s):
    with s.grupa("Strop"), s.cechy(kolizja=False):
        s.blok("Deski stropu", (0, WYS + 0.5, (PRZOD - TYL) / 2.0), (2 * W + 1, 1.0, TYL + PRZOD + 1), "deski_dachu")
        for z in range(int(-TYL) + 2, int(PRZOD), 2):                 # szczeliny desek
            s.blok("Szczelina", (0, WYS - 0.01, z), (2 * W, 0.06, 0.08), "deski")
        for x in (-12.5, -4.2, 4.2, 12.5):                            # belki wzdłuż sali (zbiegają się w perspektywie)
            s.blok("Belka stropu kontur", (x, WYS - 0.4, (PRZOD - TYL) / 2.0), (1.2 + 2 * KONTUR, 0.3, TYL + PRZOD - 0.3), "tusz")
            s.blok("Belka stropu", (x, WYS - 0.7, (PRZOD - TYL) / 2.0), (1.2, 0.9, TYL + PRZOD), "drewno")
            s.blok("Belka stropu spód", (x, WYS - 1.16, (PRZOD - TYL) / 2.0), (1.0, 0.06, TYL + PRZOD - 0.4), "drewno2")
        for z in (-9.0, 1.0):
            s.blok("Ściąg kontur", (0, WYS - 1.4, z), (2 * W - 0.3, 0.3, 1.1 + 2 * KONTUR), "tusz")
            s.blok("Ściąg", (0, WYS - 1.7, z), (2 * W, 0.9, 1.1), "drewno2")


def rekwizyty(s):
    skrzynia(s, "Skrzynia", (-15.6, 0.18, -12.2), a=3.0, ry=6)
    skrzynia(s, "Skrzynia", (-12.3, 0.18, -12.4), a=3.0, ry=-5)
    skrzynia(s, "Skrzynia", (-14.2, 3.2, -12.4), a=2.8, ry=12)
    beczka(s, "Beczka", (-13.9, 0.18, -3.6), r=1.4, h=3.2)
    beczka(s, "Beczka", (-16.4, 0.18, 0.2), r=1.5, h=3.4, jablka=True)
    beczka(s, "Beczka", (-13.6, 0.18, 3.6), r=1.6, h=3.6, jablka=True)
    beczka(s, "Beczka", (13.4, 0.18, -4.9), r=1.0, h=2.2)


def buduj(s):
    rnd = random.Random(8)
    podloga(s, rnd)
    dywan(s)
    with s.uklad(pos=(0, 0, -TYL)):
        sciana_tylna(s, rnd)
    with s.uklad(pos=(W, 0, 0), obrot=(0, -90, 0)):                   # prawa: tynk, pas kamienia pod stropem, półki
        bok(s, rnd, 1)
        polki(s)
    with s.uklad(pos=(-W, 0, 0), obrot=(0, 90, 0)):                   # lewa: tynk, łuk przejścia, dwie chorągwie
        bok(s, rnd, -1)
        with s.uklad(pos=(8.2, 0, 0)):
            przejscie(s)
        with s.uklad(pos=(9.9, 12.9, 0.95)):
            choragiew(s, "Chorągiew boczna czerwona", "czerwien", "zloto_lam", szer=2.3, dl=4.4)
        with s.uklad(pos=(6.7, 12.3, 0.95)):
            choragiew(s, "Chorągiew boczna turkusowa", "turkus", "zloto_lam", szer=2.3, dl=4.4)
        with s.uklad(pos=(4.4, 5.6, 0.9)):
            pochodnia(s, "Pochodnia")
    with s.uklad(pos=(W - 4.1, 0, -TYL + 4.1), obrot=(0, -38, 0)):
        kominek(s, rnd)
    strop(s)
    zyrandol(s, "Żyrandol lewy", -9.0, 11.2, -3.0, 2.9, WYS - 1.0)
    zyrandol(s, "Żyrandol prawy", 9.0, 11.2, -3.0, 2.9, WYS - 1.0)
    lada(s)
    rekwizyty(s)
    podest(s)                                                          # wymiary podestu jak w grze (figury stają tak samo)


def main():
    s = Scena(KONTENER, paleta=PALETA)
    with s.uklad(pos=PRZESUNIECIE):
        buduj(s)
    s.obrysy = []                                                      # bez Highlightów (limit 31 w silniku; kontur z podkładek)
    # migotanie (Paweł 10.12: „tekstury mrugają, prześwitują”): ściany w jednej płaszczyźnie rozsunięte o 0,012 studa
    sys.path.insert(0, os.path.join(TU, "..", "..", "tools"))
    from zfighting import rozsun
    print("migotanie: przesunięto %d części" % rozsun(s.czesci))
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
