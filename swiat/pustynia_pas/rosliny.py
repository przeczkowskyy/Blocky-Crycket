# -*- coding: utf-8 -*-
"""Rośliny i małe bryły Pustyni w stylu Candy Sky — od razu okrągłe (kule i walce), w gotowych kolorach `pu_*`.

Zasady stylu (swiat/pustynia_pas/STYL_CANDY.md): korony i kaktusy z kul, żadnych ciemnych pierścieni „tusz” u stóp,
kolizję ma tylko pień / trzon, drobiazgi bez kolizji i cienia. Każda funkcja buduje w BIEŻĄCYM układzie wywołującego:
pos = podstawa na ziemi, ry = obrót wokół pionu, k = skala. Zwraca (wysokość, promień na ziemi). Liczba części przy
funkcji. Kto pożycza te rzeczy (np. arena walki), dokłada `kontekst.KOLORY_PUSTYNI` do swojej palety.
"""
import math
import os
import sys

_TU = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(os.path.dirname(_TU))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)

from swiat.krzywe_miasteczko.zestaw import lamana  # noqa: E402
from swiat.pustynia_pas.kontekst import ton  # noqa: E402

KWIATY = ("pu_rozowy", "pu_zolty", "pu_biel", "pu_koral", "pu_lila")
KAMYKI = ("pu_lila_jasna", "pu_koral_jasny", "pu_smietana", "pu_ochra_jasna", "pu_lila")
SUCHE = ("pu_ochra_jasna", "pu_koral_jasny", "pu_herbatnik_jasny")
WARSTWY = ("pu_koral", "pu_ochra", "pu_lila", "pu_koral_jasny", "pu_ochra_jasna")


# =========================================================================== kaktusy
def kaktus_kolumnowy(s, rnd, pos, k=1.0, ry=0.0, f=1.0, ramiona=2, kwiat=True, kolce=True):
    """Kaktus kolumnowy jak z kapsuł: trzon (walec + kula na szczycie), ramiona (kula-łokieć, walec w górę, kula),
    białe kolce-kropki, różowy kwiat z żółtym środkiem. Kolizję ma tylko trzon. Wys. ok. 6,4·k.
    2 + 3·ramiona + 3 (kolce) + 2 (kwiat) części — domyślnie 13; bez kolców i kwiatu 8."""
    x, y, z = pos
    kol, kol_j = ton(s, "pu_mieta", f), ton(s, "pu_mieta_jasna", f)
    h = 5.4 * k
    with s.uklad(pos=(x, y, z), obrot=(0, ry, 0)):
        with s.cechy(kolizja=True):
            s.walec("Kaktus", (0, h / 2.0 - 0.2, 0), 0.9 * k, h + 0.4, kol, os="y")
        with s.cechy(kolizja=False):
            s.kula("Kaktus kula", (0, h, 0), 1.8 * k, kol_j)
            for i in range(ramiona):
                q = -1 if i % 2 == 0 else 1
                h0 = (2.0 + 1.1 * i) * k
                dl = (2.0 - 0.3 * i) * k
                xr = q * 1.75 * k
                s.kula("Kaktus kula", (xr, h0, 0), 1.3 * k, kol)
                s.walec("Kaktus ramię", (xr, h0 + dl / 2.0, 0), 0.55 * k, dl, kol, os="y")
                s.kula("Kaktus kula", (xr, h0 + dl, 0), 1.1 * k, kol_j)
            with s.cechy(cien=False):
                if kolce:
                    for i in range(3):
                        a = math.radians(120 * i + rnd.uniform(-30, 30))
                        s.kula("Kaktus kolec", (0.88 * k * math.cos(a), h * (0.25 + 0.25 * i), 0.88 * k * math.sin(a)), 0.32, "pu_biel")
                if kwiat:
                    s.kula("Kwiat kaktusa", (0.2 * k, h + 0.95 * k, 0), 0.85 * k, "pu_rozowy")
                    s.kula("Kwiat środek", (0.2 * k, h + 1.3 * k, 0), 0.4 * k, "pu_zolty")
    return h + 1.5 * k, 2.4 * k


def kaktus_kulka(s, rnd, pos, k=1.0, kwiat=True, male=2):
    """Kaktus-kulka: duża miętowa kula lekko wkopana, `male` mniejszych obok, kolce-kropki, kwiat. Bez kolizji.
    Wys. ok. 2,1·k (k ≤ 0,62 → niższy niż 1,4: wolno przy placach walki). 2 + male + (1 kwiat) części."""
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(0, rnd.uniform(0, 360), 0)), s.cechy(kolizja=False):
        s.kula("Kaktus kula", (0, 0.85 * k, 0), 2.2 * k, rnd.choice(("pu_mieta", "pu_mieta", "pu_mieta_jasna")))
        for i in range(male):
            a = math.radians(140 * i + rnd.uniform(0, 80))
            d = rnd.uniform(1.0, 1.4) * k
            s.kula("Kaktus kula", (1.35 * k * math.cos(a), d * 0.38, 1.35 * k * math.sin(a)), d, rnd.choice(("pu_mieta_jasna", "pu_mieta_ciemna")))
        with s.cechy(cien=False):
            s.kula("Kaktus kolec", (0.5 * k, 1.75 * k, 0.45 * k), 0.3, "pu_biel")
            if kwiat:
                s.kula("Kwiat kaktusa", (-0.1 * k, 2.0 * k, 0), 0.6 * k, rnd.choice(("pu_rozowy", "pu_rozowy", "pu_zolty")))
    return 2.3 * k, 1.9 * k


def opuncja(s, rnd, pos, k=1.0, ry=0.0):
    """Opuncja z płaskich dysków: 4 dyski (walce na sztorc) rosnące jeden z drugiego w wachlarz, dwa różowe owoce.
    Bez kolizji. Wys. ok. 4,2·k. 6 części."""
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(0, ry, 0)), s.cechy(kolizja=False):
        for px, py, r, rz, kol in ((0.0, 1.1, 1.25, 0, "pu_mieta"), (-1.1, 2.5, 1.0, 22, "pu_mieta_jasna"),
                                   (1.15, 2.6, 0.95, -25, "pu_mieta"), (0.1, 3.5, 0.8, 4, "pu_mieta_jasna")):
            s.walec("Opuncja", (px * k, py * k, 0), r * k, 0.5 * k, kol, os="z", rot=(0, rnd.uniform(-14, 14), rz))
        with s.cechy(cien=False):
            s.kula("Owoc opuncji", (-1.5 * k, 3.5 * k, 0), 0.6 * k, "pu_rozowy")
            s.kula("Owoc opuncji", (0.3 * k, 4.35 * k, 0), 0.55 * k, "pu_rozowy")
    return 4.6 * k, 2.2 * k


# =========================================================================== palmy i zieleń oazy
def palma(s, rnd, pos, k=1.0, ry=0.0, f=1.0, daktyle=True, lekka=False):
    """Palma z kulistą koroną: pień z 3 segmentów wygięty łukiem w jedną stronę, w dwóch odcieniach karmelu (pierścienie),
    korona z dużej kuli i 3 mniejszych (lekka: 2), kiść pomarańczowych daktyli. Kolizję ma tylko pień. Wys. ok. 15·k.
    9 części (lekka 6)."""
    x, y, z = pos
    zn = rnd.choice((-1, 1))
    with s.uklad(pos=(x, y, z), obrot=(0, ry, 0)):
        with s.cechy(kolizja=True):
            xe, ye, _ = lamana(s, "Palma pień", [(5.2 * k, 1.25 * k, zn * rnd.uniform(3, 6)), (4.6 * k, 1.1 * k, zn * rnd.uniform(5, 8)),
                                                 (3.8 * k, 0.95 * k, zn * rnd.uniform(4, 7))],
                               ("pu_pien_palmy", "pu_pien_palmy_jasny"), start=(0.0, -0.3))
        with s.cechy(kolizja=False):
            with s.uklad(pos=(xe, ye, 0)):
                s.kula("Korona palmy", (0, 1.0 * k, 0), 6.2 * k, ton(s, "pu_palma", f))
                for i in range(2 if lekka else 3):
                    a = math.radians(120 * i + rnd.uniform(-25, 25))
                    s.kula("Korona palmy", (2.7 * k * math.cos(a), rnd.uniform(-0.2, 0.9) * k, 2.7 * k * math.sin(a)),
                           rnd.uniform(3.6, 4.4) * k, ton(s, "pu_palma_jasna" if i % 2 == 0 else "pu_palma_ciemna", f))
                if daktyle and not lekka:
                    with s.cechy(cien=False):
                        s.kula("Daktyle", (0.6 * k, -1.9 * k, 0.5 * k), 0.95 * k, "pomarancz")
                        s.kula("Daktyle", (-0.4 * k, -2.0 * k, -0.5 * k), 0.8 * k, "pu_zolty")
    return ye + 4.1 * k, 4.6 * k


def trawa(s, rnd, pos, wys=1.0, n=None, kolory=("pu_palma", "pu_palma_jasna", "pu_palma_ciemna")):
    """Kępa trawy z 3–5 źdźbeł (kliny narożne z ostrym czubkiem), najwyższe pośrodku — jak detale.kepa_trawy z podglądu
    Pawła, bez ciemnej podkładki. Bez kolizji i cienia. n części."""
    x, y, z = pos
    n = n or rnd.randint(3, 5)
    kat0 = rnd.uniform(0, 360)
    with s.cechy(kolizja=False, cien=False):
        for i in range(n):
            if i == 0:
                px, pz, h = 0.0, 0.0, wys * rnd.uniform(0.95, 1.1)
            else:
                a = math.radians(kat0 + 360.0 * (i - 1) / max(1, n - 1) + rnd.uniform(-28, 28))
                r = rnd.uniform(0.14, 0.3)
                px, pz, h = r * math.cos(a), r * math.sin(a), wys * rnd.uniform(0.6, 0.85)
            sz = rnd.uniform(0.26, 0.36)
            s.naroznik("Kępka trawy", (x + px, y + h / 2.0, z + pz), (sz, h, sz * 0.85), kolory[i % len(kolory)],
                       rot=(rnd.uniform(-12, 12), rnd.uniform(0, 360), rnd.uniform(-12, 12)))
    return wys, 0.5


def krzaczek(s, rnd, pos, k=1.0, kolory=SUCHE, owoce=False):
    """Suchy krzaczek-kulka (pustynny „biegacz”): 2–3 kule w ciepłych pastelach, opcjonalnie dwie jagody. Bez kolizji.
    Wys. ok. 1,3·k. 2–5 części."""
    x, y, z = pos
    n = rnd.choice((2, 3))
    with s.cechy(kolizja=False, cien=False):
        s.kula("Krzaczek", (x, y + 0.5 * k, z), 1.3 * k, rnd.choice(kolory))
        for i in range(n - 1):
            a = math.radians(rnd.uniform(0, 360))
            d = rnd.uniform(0.7, 1.0) * k
            s.kula("Krzaczek", (x + 0.75 * k * math.cos(a), y + d * 0.42, z + 0.75 * k * math.sin(a)), d, rnd.choice(kolory))
        if owoce:
            for q in (-1, 1):
                s.kula("Jagoda pustyni", (x + q * 0.4 * k, y + 1.05 * k, z + 0.3 * k * q), 0.3, "pu_rozowy")
    return 1.3 * k, 1.1 * k


def kwiatki(s, rnd, pos, kolor=None, n=3, k=1.0):
    """Kępka kwiatków pustyni: zielona poduszka (płaski dysk) i n kulek-kwiatków na niej, jeden z jasnym środkiem.
    Bez kolizji i cienia. Wys. ok. 0,8·k. n + 2 części."""
    x, y, z = pos
    kol = kolor or rnd.choice(KWIATY[:3])
    with s.cechy(kolizja=False, cien=False):
        s.walec("Poduszka kwiatów", (x, y + 0.14 * k, z), 0.75 * k, 0.28 * k, rnd.choice(("pu_palma", "pu_mieta_jasna")), os="y")
        for i in range(n):
            a = math.radians(360.0 * i / n + rnd.uniform(-30, 30))
            r = rnd.uniform(0.2, 0.45) * k
            s.kula("Kwiatek pustyni", (x + r * math.cos(a), y + rnd.uniform(0.38, 0.55) * k, z + r * math.sin(a)),
                   rnd.uniform(0.4, 0.55) * k, kol if i else rnd.choice(KWIATY))
        s.kula("Kwiat środek", (x, y + 0.72 * k, z), 0.26 * k, "pu_zolty" if kol != "pu_zolty" else "pu_biel")
    return 0.85 * k, 0.8 * k


# =========================================================================== kamienie, kule piasku, sól
def kamyki(s, rnd, pos, n=3, k=1.0, kolory=KAMYKI):
    """Okrągłe kamyki: n kulek wkopanych do połowy, w pastelach skał. Bez kolizji i cienia. Wys. ≤ 0,5·k. n części."""
    x, y, z = pos
    with s.cechy(kolizja=False, cien=False):
        for i in range(n):
            a = math.radians(rnd.uniform(0, 360))
            r = rnd.uniform(0.0, 0.8) * k
            d = rnd.uniform(0.45, 0.95) * k
            s.kula("Kamyk", (x + r * math.cos(a), y + d * 0.18, z + r * math.sin(a)), d, rnd.choice(kolory))
    return 0.5 * k, 1.0 * k


def glaz_okragly(s, rnd, pos, k=1.0, kolory=("pu_koral", "pu_ochra", "pu_lila"), kolizja=False):
    """Okrągły głaz jak makaronik: dwie kule (większa i mniejsza) i jasna czapka. Wys. ok. 2,6·k. 3 części."""
    x, y, z = pos
    kol = rnd.choice(kolory)
    with s.cechy(kolizja=kolizja):
        s.kula("Głaz okrągły", (x, y + 0.9 * k, z), 3.0 * k, kol)
    with s.cechy(kolizja=False):
        a = math.radians(rnd.uniform(0, 360))
        s.kula("Głaz okrągły", (x + 1.5 * k * math.cos(a), y + 0.55 * k, z + 1.5 * k * math.sin(a)), 1.9 * k, ton(s, kol, 0.94))
        with s.cechy(cien=False):
            s.walec("Głaz czapka", (x, y + 2.2 * k, z), 1.0 * k, 0.3 * k, "pu_smietana", os="y")
    return 2.6 * k, 2.2 * k


def kula_piasku(s, rnd, pos, d=2.0, kwiatki_=True, slad=True):
    """Kula piasku skarabeusza: kula, dwa kwiatki wbite w nią, płaski ślad toczenia za nią. Bez kolizji.
    Wys. d (d ≤ 1,4 → wolno przy placach walki). 1–4 części."""
    x, y, z = pos
    a = math.radians(rnd.uniform(0, 360))
    with s.cechy(kolizja=False):
        s.kula("Kula piasku", (x, y + d * 0.46, z), d, rnd.choice(("pu_piasek_cien", "pu_piasek_ciemny", "pu_piasek_cien")))
        with s.cechy(cien=False):
            if kwiatki_:
                s.kula("Kwiatek pustyni", (x + 0.3 * d * math.cos(a), y + d * 0.9, z + 0.3 * d * math.sin(a)), 0.36, rnd.choice(KWIATY[:3]))
                s.kula("Kwiatek pustyni", (x - 0.42 * d * math.cos(a + 1.2), y + d * 0.7, z - 0.42 * d * math.sin(a + 1.2)), 0.3,
                       rnd.choice(KWIATY[:3]))
            if slad:
                s.blok("Ślad toczenia", (x - (d * 0.5 + 1.6) * math.cos(a), y + 0.05, z - (d * 0.5 + 1.6) * math.sin(a)),
                       (3.2, 0.06, d * 0.55), "pu_piasek_ciemny", rot=(0, -math.degrees(a), 0))
    return d, d * 0.6


def krysztal_soli(s, rnd, pos, k=1.0, n=3, czubki=True, neon=False, kolory=("pu_krysztal", "pu_krysztal_jasny", "pu_krysztal_ciemny")):
    """Kępa kryształów: najwyższy pośrodku, reszta odchylona na boki; każdy to graniasty słupek (blok na ukos) zakończony
    OSTRYM szpicem (sześcian tej samej grubości postawiony na rogu, o ton jaśniejszy) — czyta się jako kryształ, nie
    klocek. Jedna rodzina różu (Paweł 16.12). Bez kolizji. Wys. ok. 3,6·k. 2·n części."""
    x, y, z = pos
    hmax = 0.0
    jasniej = {"pu_krysztal": "pu_krysztal_jasny", "pu_krysztal_ciemny": "pu_krysztal", "pu_krysztal_jasny": "pu_smietana"}
    with s.uklad(pos=(x, y, z), obrot=(0, rnd.uniform(0, 90), 0)), s.cechy(kolizja=False):
        for i in range(n):
            a = math.radians(360.0 * i / max(1, n - 1) + rnd.uniform(-18, 18))
            r = (0.0 if i == 0 else rnd.uniform(0.55, 0.85)) * k
            h = (rnd.uniform(2.6, 3.1) if i == 0 else rnd.uniform(1.1, 1.9)) * k
            g = (1.0 if i == 0 else rnd.uniform(0.58, 0.8)) * k
            przech = 0.0 if i == 0 else rnd.uniform(16, 30)
            kol = kolory[i % len(kolory)]
            with s.uklad(pos=(r * math.cos(a), 0, r * math.sin(a)), obrot=(0, -math.degrees(a), -przech)):
                s.blok("Kryształ soli", (0, h / 2.0 - 0.15 * k, 0), (g, h + 0.3 * k, g), kol, rot=(0, 45, 0))
                with s.cechy(cien=False):
                    s.blok("Kryształ czubek", (0, h, 0), (g, g, g), jasniej.get(kol, kol), rot=(35.26, 45, 45))
            hmax = max(hmax, h + 0.87 * g)
    return hmax, 1.4 * k


# =========================================================================== wydmy-bezy i mesy-torty
def beza(s, rnd, pos, r=8.0, h=None, kolor="pu_piasek", f=1.0, czubek=True, kolizja=False, ry=None):
    """Wydma-beza: dwa niskie dyski (schodki bezy), kopuła z kuli i jasny czubek jak kleks bitej śmietany. Dyski i kula
    mają lekki obrót wokół pionu (nie są „osiowe”, więc przycinarka ich nie przycina). Dół kuli nie schodzi poniżej −3.
    Wys. h (domyślnie 0,8·r; h ≤ r). 4 części (bez czubka 3)."""
    x, y, z = pos
    h = min(float(h or 0.8 * r), r)
    ry = rnd.uniform(8, 80) if ry is None else ry
    a = math.radians(rnd.uniform(0, 360))
    k1, k2, k3 = ton(s, kolor, f * 0.96), ton(s, kolor, f), ton(s, "pu_piasek_jasny", min(1.0, f + 0.02))
    h1, h2 = 0.3 * h, 0.56 * h
    rs = min(max(0.47 * r, 0.47 * h), (h + 3.4) / 2.0)          # dół kopuły nie niżej niż −3,4
    with s.cechy(kolizja=kolizja):
        s.walec("Wydma beza", (x, y + h1 / 2.0 - 0.3, z), r, h1 + 0.6, k1, os="y", rot=(0, ry, 0))
    with s.cechy(kolizja=False):
        dx, dz = 0.12 * r * math.cos(a), 0.12 * r * math.sin(a)
        s.walec("Wydma beza", (x + dx, y + (h1 + h2) / 2.0, z + dz), 0.74 * r, h2 - h1 + 0.1, k2, os="y", rot=(0, ry, 0))
        s.kula("Wydma kopuła", (x + 1.6 * dx, y + h - rs, z + 1.6 * dz), 2 * rs, k2)
        if czubek:
            with s.cechy(cien=False):
                s.kula("Wydma czubek", (x + 2.2 * dx, y + h - 0.1 * rs, z + 2.2 * dz), 0.5 * rs, k3)
    return h, r


def mesa_tort(s, rnd, pos, r=7.0, wys=18.0, warstwy=4, kolory=WARSTWY, f=1.0, polewa=True, ozdoba=True, kolizja=False,
              tlo=False):
    """Mesa-tort: `warstwy` walców w kolorach skał (koral / ochra / lila), każdy trochę węższy i lekko przesunięty, na
    wierzchu kremowa polewa (szerszy płaski dysk) z trzema kroplami i ozdobą: kaktus-kulka albo różowa „wisienka”.
    Walce lekko obrócone wokół pionu (przycinarka ich nie przycina). Kolizję ma najwyżej dolna warstwa.
    warstwy + 1 (polewa) + 2 (krople) + 1 (ozdoba) części; tlo=True → same warstwy i polewa, bez cienia."""
    x, y, z = pos
    i0 = rnd.randint(0, len(kolory) - 1)
    hw = wys / float(warstwy)
    yy = y
    rr = r
    px, pz = x, z
    with s.cechy(cien=not tlo):
        for i in range(warstwy):
            kol = ton(s, kolory[(i0 + i) % len(kolory)], f)
            with s.cechy(kolizja=kolizja and i == 0):
                s.walec("Mesa warstwa", (px, yy + hw / 2.0 - (0.4 if i == 0 else 0.0), pz), rr, hw + (0.8 if i == 0 else 0.1), kol,
                        os="y", rot=(0, rnd.uniform(8, 80), 0))
            yy += hw
            rr *= rnd.uniform(0.86, 0.94)
            px += rnd.uniform(-0.05, 0.05) * r
            pz += rnd.uniform(-0.05, 0.05) * r
        with s.cechy(kolizja=False):
            if polewa:
                s.walec("Mesa polewa", (px, yy + 0.3, pz), rr / 0.9 * 1.04, 0.7, ton(s, "pu_smietana", min(1.0, f)), os="y",
                        rot=(0, rnd.uniform(8, 80), 0))
            if not tlo:
                for i in range(2):
                    a = math.radians(180 * i + rnd.uniform(-60, 60))
                    d = rnd.uniform(0.22, 0.32) * r
                    s.kula("Mesa kropla", (px + rr * 1.08 * math.cos(a), yy - 0.15 * d, pz + rr * 1.08 * math.sin(a)), d, "pu_smietana")
                if ozdoba:
                    if rnd.random() < 0.5:
                        s.kula("Kaktus kula", (px, yy + 0.6 + 0.16 * r, pz), 0.42 * r, "pu_mieta")
                    else:
                        s.kula("Mesa wisienka", (px, yy + 0.6 + 0.12 * r, pz), 0.3 * r, "pu_rozowy")
    return yy + 1.0, r


def skala_tort(s, rnd, pos, k=1.0, ry=0.0, kolory=WARSTWY, kolizja=True):
    """Skałka z warstw jak kawałek tortu: trzy kanciaste warstwy (bloki obrócone w kontrze, coraz mniejsze) i kremowa
    czapa. Kolizję ma dolna warstwa. Wys. ok. 5,4·k. 4 części."""
    x, y, z = pos
    i0 = rnd.randint(0, len(kolory) - 1)
    with s.uklad(pos=(x, y, z), obrot=(0, ry + rnd.uniform(5, 40), 0)):
        with s.cechy(kolizja=kolizja):
            s.blok("Skała warstwa", (0, 0.8 * k - 0.3, 0), (4.6 * k, 1.6 * k + 0.6, 4.0 * k), kolory[i0 % len(kolory)])
        with s.cechy(kolizja=False):
            s.blok("Skała warstwa", (0.2 * k, 2.4 * k, 0.1 * k), (3.8 * k, 1.7 * k, 3.3 * k), kolory[(i0 + 1) % len(kolory)], rot=(0, 14, 0))
            s.blok("Skała warstwa", (-0.1 * k, 4.0 * k, 0), (2.9 * k, 1.6 * k, 2.6 * k), kolory[(i0 + 2) % len(kolory)], rot=(0, -11, 0))
            s.blok("Skała czapa", (-0.1 * k, 5.0 * k, 0), (3.2 * k, 0.5 * k, 2.9 * k), "pu_smietana", rot=(0, -11, 0))
    return 5.3 * k, 2.6 * k


# =========================================================================== zapowiedź Gór
def sosna_lody(s, rnd, pos, k=1.0):
    """Sosenka Gór jak gałki lodów: pień i trzy malejące kule (mięta, mięta jasna, śnieg). Kolizja w pniu. Wys. ok. 7·k.
    4 części."""
    x, y, z = pos
    with s.cechy(kolizja=True):
        s.walec("Sosna pień", (x, y + 1.0 * k, z), 0.45 * k, 2.4 * k, "pu_karmel", os="y")
    with s.cechy(kolizja=False):
        s.kula("Sosna gałka", (x, y + 3.0 * k, z), 3.4 * k, "pu_sosna")
        s.kula("Sosna gałka", (x, y + 4.9 * k, z), 2.5 * k, "pu_mieta_jasna")
        s.kula("Sosna gałka", (x, y + 6.2 * k, z), 1.6 * k, "pu_snieg")
    return 7.0 * k, 1.7 * k
