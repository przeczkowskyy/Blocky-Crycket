#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generator „Miasteczko jako ciasny bazar” — składa scenę z klocków z uklad.json.

    python -B swiat/miasteczko_bazar/generuj.py            # → czesci.json + znaczniki.json + raport części
    python -B swiat/miasteczko_bazar/generuj.py --wyj X    # części do innego pliku (znaczniki zawsze obok generatora)

Kontener w Studio: Workspace/MiasteczkoBazar (osobny od Workspace/KrzyweMiasteczko, które zostaje do porównania).
W pliku części wszystko stoi już tam, gdzie ma stanąć w świecie Studio: świat = (X0 + x; y; Z0 + z), bez obrotu
(X0 = 994, Z0 = −700 z uklad.json; wschodni brzeg bazaru x 72 = X 1066 = początek pasa Lasu).
Wynik deterministyczny (random.Random(ziarno)). Kolejność: teren → budynki (moduły) → domy → stragany → łączniki i mury
→ rekwizyty → kulisy i tło → niewidzialne ściany → ścieżki-kody i start → zielsko na placu (kepki_trawy.py) → dalekie
miasto → kreska → zapis (bruk: jedna płyta w teren).
Kreska i tekstury (D-147, 25.11.2026): kolor tuszu i grubość listew oraz materiały własne (MaterialVariant) czyta
tekstury.json; do czesci.json dochodzi blok „tekstury”, który tools/studio_buduj.py nakłada przy budowie (tekstury.py).
Status: propozycja (16.11.2026), nie kanon.
"""
import argparse
import importlib
import json
import math
import os
import random
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from swiat.biblioteka.scena import Scena, KULA, WALEC  # noqa: E402
from swiat.krzywe_miasteczko import zestaw  # noqa: E402
from swiat.krzywe_miasteczko.paleta import PALETA, cien  # noqa: E402
from swiat.miasteczko_bazar import wspolne  # noqa: E402
from swiat.miasteczko_bazar import tekstury  # noqa: E402
from swiat.miasteczko_bazar import styl  # noqa: E402
from swiat.miasteczko_bazar import styl_jasny  # noqa: E402
from swiat.miasteczko_bazar import dalekie_miasto  # noqa: E402
from swiat.miasteczko_bazar import kepki_trawy  # noqa: E402
from swiat.miasteczko_bazar import rekwizyty_jasne  # noqa: E402
from swiat.miasteczko_bazar import zapory  # noqa: E402
from swiat.miasteczko_bazar import kontur_jasny  # noqa: E402
from swiat.miasteczko_bazar import choragwie  # noqa: E402

PLIK_UKLADU = os.path.join(TU, "uklad.json")
LIMIT, CEL = 12000, 8000


def wczytaj_uklad(plik=PLIK_UKLADU):
    with open(plik, encoding="utf-8") as f:
        return json.load(f)


def modul(nazwa):
    if nazwa.startswith("stare:"):
        return importlib.import_module("swiat.krzywe_miasteczko.budynki." + nazwa[6:])
    return importlib.import_module("swiat.miasteczko_bazar.budynki." + nazwa)


class Obrys:
    """Prostokąt obrotowy w płaszczyźnie (x, z) bazaru: środek, obrót ry (°), szer × gł (+ zapas)."""

    def __init__(self, nazwa, x, z, ry, w, d, zapas=0.0):
        self.nazwa, self.x, self.z = nazwa, x, z
        self.c, self.s = math.cos(math.radians(ry)), math.sin(math.radians(ry))
        self.w, self.d, self.zapas = w / 2.0 + zapas, d / 2.0 + zapas, zapas

    def zawiera(self, px, pz):
        dx, dz = px - self.x, pz - self.z
        lx = dx * self.c - dz * self.s                          # świat → lokalne (odwrotność obrotu ry)
        lz = dx * self.s + dz * self.c
        return abs(lx) <= self.w and abs(lz) <= self.d


def przeszkody_drzew(U, obrysy):
    """Prostokąty, w które nie wolno wpuszczać koron drzew (29.11.2026, Karol: „choinka przez mur wystaje”): obrysy
    budynków i domów placu, domy kulis (oba rzędy, wymiary jak w domy()), mury i łączniki z uklad.json."""
    P = list(obrysy)
    for lista in (U["kulisy_domy"], U.get("kulisy_domy_2", [])):
        for d in lista:
            P.append(Obrys("kulisy", d["x"], d["z"], d["ry"], KULISY_W, KULISY_D, 0.3))
    for m in U["mury"]:
        (ax, az), (bx, bz) = m["a"], m["b"]
        L = math.hypot(bx - ax, bz - az)
        P.append(Obrys("mur", (ax + bx) / 2.0, (az + bz) / 2.0, math.degrees(math.atan2(bx - ax, bz - az)) + 90.0, L, 2.4, 0.2))
    for l in U["laczniki"]:
        P.append(Obrys("łącznik", l["x"], l["z"], 0.0, l["dl"], 2.0, 0.2))
    return P


def miejsce_drzewa(x, z, r, przeszkody, kier=(0.0, 1.0), kroki=4, krok=2.5):
    """Punkt dla drzewa o promieniu korony r: (x, z), jeśli korona w nic nie wchodzi, inaczej przesunięty o krok…kroki ×
    krok w kierunku kier (od miasta) albo w bok; None = nie ma miejsca. Losowań nie zużywa."""
    def wolne(px, pz):
        return not any(Obrys(o.nazwa, o.x, o.z, math.degrees(math.atan2(o.s, o.c)), 2 * (o.w - o.zapas), 2 * (o.d - o.zapas),
                             o.zapas + r).zawiera(px, pz) for o in przeszkody)
    if wolne(x, z):
        return x, z
    for i in range(1, kroki + 1):
        for dx, dz in ((kier[0], kier[1]), (1.0, 0.0), (-1.0, 0.0)):
            px, pz = x + dx * krok * i, z + dz * krok * i
            if wolne(px, pz):
                return px, pz
    return None


# =========================================================================== teren
def teren(s, U):
    g = U["granice"]
    x0, x1 = g["czesci_x"]
    # 29.11.2026: skrzynka części sięga do x −120 (zachodni płot placu treningowego), ale grunt kończy się tam, gdzie
    # zaczyna się ziemia dalekiego miasta (dalekie_miasto.MIASTO) — inaczej dwie płyty w jednej płaszczyźnie migoczą
    x0 = max(x0, dalekie_miasto.MIASTO[0])
    z0, z1 = g["czesci_z"]
    P = U["poziomy"]
    with s.grupa("Teren"):
        s.blok("Grunt", ((x0 + x1) / 2.0, P["grunt"] / 2.0, (z0 + z1) / 2.0), (x1 - x0, P["grunt"], z1 - z0), "trawa")
    # Bruk całego pola gry jako JEDNA płyta (29.11.2026, Karol po graniu: „wygląda tak, jakby ktoś nakleił obrazek na
    # podłogę”). Wcześniej ok. 400 płyt 3,7 × 3,7–7,7 w trzech tonach ze szczelinami na brązową „Fugę bruku”: tekstura
    # zaczynała się od nowa w każdej płycie (wzór się nie łączył), a obraz Lp06 nie powtarza się bez szwów. Teraz jedna
    # część z mapą kocich łbów bez szwów (wariant BrukPlac w tekstury.json — ta sama wgrana mapa co KamienOkragly, inna
    # skala), także pod budynkami (ściany stoją na jej wierzchu, posadzki wnętrz są wyżej). Stoi tu, w miejscu dawnej
    # fugi, żeby liczba części przed budynkami się nie zmieniła (wspolne.skorupa wybiera kwiaty i półki wg len(czesci)).
    px0, px1 = g["pole_gry_x"]
    pz0, pz1 = g["pole_gry_z"]
    with s.grupa("Uliczka/Bruk"), s.cechy(cien=False):
        s.blok("Bruk plac", ((px0 + px1) / 2.0, (P["grunt"] + P["bruk"]) / 2.0, (pz0 + pz1) / 2.0),
               (px1 - px0 + 1.0, P["bruk"] - P["grunt"], pz1 - pz0 + 1.0), KOLOR_BRUKU)


# kolor kamieni bruku (mapa do barwienia KamienOkragly mnoży ten kolor; ciepła szarość, ciemniejsza od tynków)
KOLOR_BRUKU = "A89C8A"


# =========================================================================== budynki
def blokada_lochow(s):
    """Kłódka i łańcuchy na krzyż przed gardzielą Wrót lochów (D-042): grupa BramaLochow/Blokada — skrypt pokazuje ją
    każdemu graczowi osobno i chowa po odblokowaniu (animacja spadającej kłódki / cutscenka). Bez kolizji."""
    with s.grupa("BramaLochow/Blokada"), s.cechy(kolizja=False):
        for a, b in (((-6.5, 13.0), (6.5, 1.5)), ((6.5, 13.0), (-6.5, 1.5))):
            s.belka("Łańcuch blokady", (a[0], a[1], 7.4), (b[0], b[1], 7.4), 0.7, "metal_ciemny", "SmoothPlastic", 0.45)
        s.blok("Kłódka", (0, 6.6, 7.9), (3.6, 3.4, 1.2), "zloto")
        s.blok("Kłódka obrys", (0, 6.6, 7.55), (4.2, 4.0, 0.6), "tusz")
        s.blok("Kłódka dziurka", (0, 6.3, 8.55), (0.6, 1.2, 0.2), "tusz")
        for x in (-1.1, 1.1):
            s.blok("Kłódka pałąk", (x, 9.0, 7.9), (0.6, 1.8, 0.6), "metal_ciemny")
        s.blok("Kłódka pałąk", (0, 9.85, 7.9), (2.8, 0.6, 0.6), "metal_ciemny")


def budynki(s, U, obrysy):
    P = U["poziomy"]
    raport = {}
    for b in U["budynki"]:
        m = modul(b["modul"])
        # JAK_STARE (28.11.2026): moduły „w budowie” zastępujące stare bramy dostają te same znaczniki interakcji
        # i wejścia z uklad.json co dawne moduły stare:brama_* (dane pakietów gry bez zmian w kluczach)
        stary = b["modul"].startswith("stare:") or getattr(m, "JAK_STARE", False)
        y0 = P["stare_y0"] if stary else P["budynki_y0"]
        n0 = len(s.czesci)
        with s.uklad(pos=(b["x"], y0, b["z"]), obrot=(0, b["ry"], 0), grupa=m.NAZWA):
            m.buduj(s, random.Random(sum(map(ord, b["id"]))))
            if stary and "interakcja" in b:
                ix, iz = b["interakcja"]
                pola = dict(stoisko=(ix, 0.0, iz), podpowiedz=(ix, 4.6, iz - 1.0), grupa_zaczepu=s.korzen + "/" + m.NAZWA + "/_Interakcja",
                            czesc_stoiska="Punkt interakcji", nazwa=b.get("nazwa"), kier=(0, 0, 1))
                wspolne.znacznik(s, b.get("typ", "inne"), b["id"], (ix, 0.0, iz), **pola)
            if stary and "wejscie" in b:
                wspolne.znacznik(s, "wejscie", "wejscie_" + m.NAZWA, (0.0, 0.0, m.OBRYS[1] / 2.0 - 4.0), kier=(0, 0, 1),
                                 szer=b["wejscie"]["szer"], wys=b["wejscie"]["wys"], budynek=m.NAZWA,
                                 opis="przejście bramy (karta budynku w swiat/krzywe_miasteczko/PROJEKT.md)")
            if b["id"] == "brama_lochow":
                blokada_lochow(s)
                wspolne.znacznik(s, "blokada", "lochy_klodka", (0.0, 6.6, 7.9), grupa=s.korzen + "/BramaLochow/Blokada",
                                 opis="kłódka i łańcuchy (D-042): widoczne osobno dla każdego gracza, znikają po odblokowaniu")
        raport[m.NAZWA] = len(s.czesci) - n0
        w, d = m.OBRYS
        obrysy.append(Obrys(m.NAZWA, b["x"], b["z"], b["ry"], w, d, 0.2))
        r = math.radians(b["ry"])
        for cx, cz, w2, d2 in getattr(m, "OBRYSY_DODATKOWE", ()):     # dobudówki poza OBRYS (dziś żadnych)
            obrysy.append(Obrys(m.NAZWA + "+", b["x"] + cx * math.cos(r) + cz * math.sin(r),
                                b["z"] - cx * math.sin(r) + cz * math.cos(r), b["ry"], w2, d2, 0.2))
    return raport


# 29.11.2026 (sesja główna Karola i Pawła: „te budynki wszystkie, żeby urosły, były większe, masywniejsze, przykrywały
# większy obszar… strasznie nisko te budynki”): domy wyższe o 30% (od 27 st dwa piętra — styl.dom), domy kulis szersze
# i głębsze (16 × 14 → 18 × 15,5). Sklepy rosną w wspolne.skorupa (drugie piętro, wyższy dach).
WZROST_DOMOW = 1.3
KULISY_W, KULISY_D = 18.0, 15.5


def domy(s, U, rnd, obrysy):
    P = U["poziomy"]
    n0 = len(s.czesci)
    for i, d in enumerate(U["domy"]):
        if d.get("pominiety"):                                 # np. dom placyku — od 30.11.2026 stoi tam zagroda petów
            continue
        with s.uklad(pos=(d["x"], P["budynki_y0"], d["z"]), obrot=(0, d["ry"], 0), grupa="Domy/" + d["id"]):
            styl.dom(s, random.Random(100 + i), W=d["szer"], D=d["gl"], wys=d["wys"] * WZROST_DOMOW, kolor_dachu=d["dach"],
                     kolor_sciany=d["sciana"], wariant=d["wariant"], k=i)
        obrysy.append(Obrys(d["id"], d["x"], d["z"], d["ry"], d["szer"], d["gl"], 0.2))
    n1 = len(s.czesci)
    for i, d in enumerate(U["kulisy_domy"]):
        with s.uklad(pos=(d["x"], P["budynki_y0"], d["z"]), obrot=(0, d["ry"], 0), grupa="Kulisy/Domy"):
            styl.dom(s, random.Random(200 + i), W=KULISY_W, D=KULISY_D, wys=d["wys"] * WZROST_DOMOW, kolor_dachu=d["dach"],
                     kolor_sciany=d["sciana"], wariant=d["wariant"], k=i)
    for i, d in enumerate(U.get("kulisy_domy_2", [])):          # drugi rząd tła: dachy widać nad pierwszym
        with s.uklad(pos=(d["x"], U["poziomy"]["grunt"], d["z"]), obrot=(0, d["ry"], 0), grupa="Kulisy/Domy"):
            styl.dom(s, random.Random(300 + i), W=KULISY_W, D=KULISY_D, wys=d["wys"] * WZROST_DOMOW, kolor_dachu=d["dach"],
                     kolor_sciany=d["sciana"], wariant=d["wariant"], k=i + 3)
    return {"Domy": n1 - n0, "Kulisy/Domy": len(s.czesci) - n1}


def stragany(s, U):
    P = U["poziomy"]
    n0 = len(s.czesci)
    for i, st in enumerate(U["stragany"]):
        if st.get("pominiety"):                                # np. miejsce zajęte przez budynek (dziś żaden)
            continue
        with s.grupa("Stragany/Stragan%d" % (i + 1)):
            styl.stragan(s, (st["x"], P["budynki_y0"], st["z"]), ry=st["ry"], kolory=tuple(st["kolory"]), towar=st["towar"])
    return len(s.czesci) - n0


def mur(s, a, b, wys, rnd):
    """Odcinek muru: korpus kamien_cieply z kolizją, cokół, rant tuszem i blanki co 3,2 (co drugi niższy i w cieniu)."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dz)
    ry = math.degrees(math.atan2(-dz, dx))
    with s.uklad(pos=((a[0] + b[0]) / 2.0, 0.3, (a[1] + b[1]) / 2.0), obrot=(0, ry, 0)):
        s.blok("Mur", (0, wys / 2.0, 0), (L, wys, 1.8), "kamien_cieply")
        with s.cechy(kolizja=False):
            s.blok("Mur cokół", (0, 0.7, 0), (L + 0.2, 1.4, 2.3), "kamien_cokol", "Cobblestone")
            s.blok("Mur rant", (0, wys + 0.2, 0), (L + 0.3, 0.4, 2.1), "tusz")
            k = 0
            x = -L / 2.0 + 1.0
            while x < L / 2.0 - 0.8:
                h = 1.4 if k % 2 == 0 else 1.1
                s.blok("Mur blanka", (x, wys + 0.4 + h / 2.0, 0), (1.6, h, 1.9),
                       "kamien_cieply" if k % 2 == 0 else cien(s, "kamien_cieply", 0.85))
                x += 3.2
                k += 1


def laczniki_i_mury(s, U, rnd):
    n0 = len(s.czesci)
    P = U["poziomy"]
    with s.grupa("Mury"):
        for l in U["laczniki"]:
            wspolne.scianka(s, (l["x"], P["budynki_y0"], l["z"]), l["dl"], wys=10.0, kolor="kamien_cieply", gl=1.6)
        for m in U["mury"]:
            styl.mur(s, m["a"], m["b"], m["wys"])                 # 28.11.2026: styl low poly (dawne mur() zostaje)
    return len(s.czesci) - n0


# =========================================================================== rekwizyty
def trojka(s, rnd, x, z, ry, y=0.3):
    """Trójka duży–średni–mały: beczka z jabłkami, beczka z wodą, skrzynia (kolizja tylko korpusów, wys. ≥ 2,5)."""
    with s.uklad(pos=(x, y, z), obrot=(0, ry, 0)):
        zestaw.beczka(s, (0, 0, 0), "jablka", przechyl=(0, 6))
        zestaw.beczka(s, (3.4, 0, 0.6), "woda", r=1.5, h=3.6, przechyl=(4, -5))
        zestaw.skrzynia(s, (1.6, 0, -2.8), ry=rnd.uniform(-20, 20), dl=3.2, a=2.8, przechyl=8)


def rekwizyty(s, U, rnd, obrysy=()):
    n0 = len(s.czesci)
    P = U["poziomy"]
    y = P["budynki_y0"]
    with s.grupa("Rekwizyty/Latarnie"):
        for l in U["latarnie"]:
            styl.latarnia(s, (l["x"], y, l["z"]), ry=(-90 if l["strona"] == "pn" else 90))
    with s.grupa("Rekwizyty/Girlandy"):
        for g in U["girlandy"]:
            wspolne.girlanda(s, g["a"], g["b"], g["kolory"], ugiecie=1.8, n=11)
    with s.grupa("Rekwizyty/Plac"):
        # 29.11.2026: wielki portal krain (filary na x ±14) zajął kąty placu przy murze — beczki i skrzynia stąd budowane
        # „do kosza” (losowania dalszych rekwizytów zostają te same)
        kosz = Scena("kosz", paleta=PALETA)
        trojka(kosz, rnd, 13.4, -37.0, 10, y)                    # dawniej: kąt pn.-wsch. placu, przy murze
        zestaw.lawka(s, (15.0, y, -27.5), ry=-6)
        zestaw.choragiew(s, (-12.6, y, -40.0), kolor="dach_gildia", wys=13.0, ry=-20)
        zestaw.choragiew(s, (18.0, y, -40.0), kolor="dach_brama", wys=12.0, ry=200)
        zestaw.skrzynia(kosz, (-17.0, y, -37.5), ry=-15, dl=3.4, a=3.0, przechyl=6)
        zestaw.beczka(kosz, (-13.6, y, -36.0), "woda", przechyl=(0, -7))
    with s.grupa("Rekwizyty/Placyk"):
        # 26.11.2026 (zlecenie Karola: „ławka przy siłowni przeszkadza”): ławka z (−81; −14,5) stała w otwartym froncie
        # sali Training Center na osi przejścia — obie ławki stoją teraz w południowej części placyku, twarzą do studni
        # (studnia przesunięta na z = 6, uklad.json)
        zestaw.lawka(s, (-76.5, y, 18.0), ry=180)
        zestaw.lawka(s, (-85.5, y, 18.0), ry=180)
        # drzewo z kąta pn.-zach. placyku (−92; −29,5) usunięte 25.11.2026: w tym miejscu stoi sala Training Center
        # 29.11.2026: korona drzewa (−90; 36,5) wchodziła w dom placyku i w mur rogu placyku (między nimi 5,6 st) —
        # drzewo stoi teraz przy ławkach, na zachodnim skraju placyku, korona nad nimi (bez przenikania)
        styl.drzewo(s, (-90.0, y, 21.5), random.Random(12), skala=0.9, owoce=True)
        zestaw.kwiaty(s, (-92.0, y, -3.0), ry=90, kolory=("czerwien", "biel"))
        zestaw.kwiaty(s, (-92.0, y, 3.0), ry=90, kolory=("dach_sklep", "zloto"))
    with s.grupa("Rekwizyty/Zaulki"):
        trojka(s, rnd, 61.0, -37.0, -80, y)                     # kąt pn.-wsch. przy Bramie Leśnej
        trojka(s, rnd, 61.0, 37.0, 100, y)                      # kąt pd.-wsch.
        zestaw.skrzynia(s, (61.5, y, -28.0), ry=10, dl=3.0, a=2.6, przechyl=8)
        zestaw.beczka(s, (61.6, y, 29.0), "jablka", przechyl=(0, 5))
        trojka(s, rnd, -62.0, 37.0, 175, y)                     # za straganami
        # 30.11.2026: zagroda przeniesiona na północ — skrzynia wraca (przy zachodnim brzegu placu handlarza); kwiaty
        # sprzed dawnego straganu „klocki” (27; 22,4) stałyby w kuźni — usunięte
        zestaw.skrzynia(s, (-56.5, y, 37.5), ry=4, dl=3.6, a=3.0, przechyl=6)
    return len(s.czesci) - n0


# =========================================================================== kulisy i tło
def kulisy_i_tlo(s, U, rnd, obrysy=()):
    n0 = len(s.czesci)
    y = U["poziomy"]["grunt"]
    # 29.11.2026 (Karol: „choinka przez mur wystaje”): korona drzewa kulis nie może wchodzić w mur, łącznik ani dom —
    # drzewo przesuwa się od miasta albo w bok, a gdy miejsca nie ma, buduje się „do kosza” (losowania te same)
    przeszkody = przeszkody_drzew(U, obrysy)
    kosz = Scena("kosz", paleta=PALETA)

    def drzewo_kulis(f, x, z, zn, **kw):
        r = 5.6 * kw.get("skala", 1.0)          # korona drzewa: 8 × 8 st; świerk: podstawa 8,8 × 8,8 st (ostroslup: 2a × 2b)
        m = miejsce_drzewa(x, z, r, przeszkody, kier=(0.0, float(zn)))
        f(kosz if m is None else s, (m or (x, z))[0:1] + (y,) + (m or (x, z))[1:2], rnd, **kw)
    with s.grupa("Kulisy/Drzewa"):
        for zn in (-1, 1):
            x = -104.0
            k = 0
            while x < 64.0:
                z = zn * rnd.uniform(56.0, 60.0) if k % 2 else zn * rnd.uniform(71.0, 77.0)
                z += zn * (7.0 + (9.0 if zn < 0 and x < -45.0 else 0.0))   # 28.11.2026: plac szerszy, sala głębsza
                if k % 2 and any(abs(x - d["x"]) < 10.0 and d["z"] * zn > 0 for d in U.get("kulisy_domy_2", [])):
                    x += rnd.uniform(7.0, 10.0)
                    k += 1
                    continue
                if k % 3 == 1:
                    drzewo_kulis(styl.swierk, x, z, zn, skala=rnd.uniform(0.95, 1.15))
                else:
                    drzewo_kulis(styl.drzewo, x, z, zn, skala=rnd.uniform(0.95, 1.15))
                x += rnd.uniform(7.0, 10.0)
                k += 1
        # za Bramą Twierdzy — zielony prześwit „działki” zamiast domów
        for x, z in ((-8.0, 49.0), (6.0, 51.0), (-1.0, 57.0)):
            drzewo_kulis(styl.drzewo, x, z, 1, skala=1.05)
        # 30.11.2026: dom zachodni północny wrócił — świerk z (−108; −1,5) stoi między domami zachodu (−110,5; 0,5)
        for x, z in ((-103.0, -30.0), (-110.5, 0.5), (-103.0, 30.0)):
            # 27.11.2026: drzewo (−103; −30) stałoby w dużej sali Training Center — budowane „na brudno” (scena
            # do kosza), żeby losowania dalszych drzew, pagórków i chmur zostały te same.
            # 29.11.2026 (Karol: „choinka przez mur wystaje”): świerk (−103; 0) stał 0,6 st od lica muru „zachód”
            # (x −101,5) — gałęzie przechodziły przez mur; teraz 5,6 st dalej na zachód
            # 30.11.2026: sali nie ma — świerk (−103; −30) znów stawiany (drzewo_kulis odsuwa go od domu kulis)
            drzewo_kulis(styl.swierk, x, z, 1 if z > 0 else -1, skala=1.1)
    with s.grupa("Tlo"), s.cechy(kolizja=False, cien=False):
        # pagórki z trzech klocków (schodkowe, jak w stylu miasteczka) — nic nie schodzi pod grunt (Baseplate pod spodem)
        kol = (("lisc_ciemny", "igla", "lisc"), ("igla", "lisc_ciemny", "lisc_jasny"))
        for i, x in enumerate((-96.0, -70.0, -44.0, -16.0, 12.0, 38.0)):
            for zn in (-1, 1):
                a = rnd.uniform(18.0, 24.0)
                with s.uklad(pos=(x + rnd.uniform(-3, 3), U["poziomy"]["grunt"], zn * (95.0 + (9.0 if zn < 0 and x < -45 else 0.0) - a * 0.5)),
                             obrot=(0, rnd.uniform(-25, 25), 0)):
                    k = kol[(i + (zn > 0)) % 2]
                    for j, (f, h) in enumerate(((1.0, 5.0), (0.68, 4.5), (0.38, 3.5))):
                        s.blok("Pagórek", (rnd.uniform(-1, 1) * j, 5.0 * (j > 0) + 4.5 * (j > 1) + h / 2.0, 0),
                               (a * f, h, a * f * 0.8), k[j], rot=(0, 15 * j, 0))
    with s.grupa("Chmury"):
        for x, z, yy in ((-80.0, -72.0, 96.0), (-20.0, -76.0, 104.0), (30.0, -70.0, 92.0), (52.0, -76.0, 100.0)):
            zestaw.chmura(s, (x, yy, z), rnd, skala=0.9)
    return len(s.czesci) - n0


def niewidzialne(s, U):
    g = U["granice"]
    px0, px1 = g["pole_gry_x"]
    pz0, pz1 = g["pole_gry_z"]
    zp = g.get("zagroda_poza_polem", {})
    with s.grupa("Niewidzialne"), s.cechy(cien=False):
        # 30.11.2026: tył zagrody petów (na miejscu dawnego Training Center) wychodzi 2 st za północny brzeg pola —
        # północna ściana biegnie od wschodniego płotu zagrody (polnocna_sciana_od_x), a za tylnym płotem zagrody stoi
        # osobna ściana od zachodniej ściany pola do tyłu karczmy (zachodzi na północną, żeby nie było szczeliny)
        pn = zp.get("polnocna_sciana_od_x", px0 - 2.0)
        s.blok("Niewidzialna ściana", ((pn + px1 + 2.0) / 2.0, 30.0, pz0 - 1.5), (px1 + 2.0 - pn, 60.0, 2.0), "biel", alfa=1.0)
        s.blok("Niewidzialna ściana", ((px0 + px1) / 2.0, 30.0, pz1 + 1.5), (px1 - px0 + 4.0, 60.0, 2.0), "biel", alfa=1.0)
        zt = zp["z"][0] if zp else pz0 - 2.0
        n = 7
        if zp:
            xa, xb = px0 - 2.5, pn + 2.0
            s.blok("Niewidzialna ściana", ((xa + xb) / 2.0, 30.0, zt + 1.0), (xb - xa, 60.0, 2.0), "biel", alfa=1.0)
            n += 1
        # zachodnia ściana na całej długości (30.11.2026: sali, która ją przerywała, już nie ma)
        s.blok("Niewidzialna ściana", (px0 - 1.5, 30.0, (zt + pz1 + 2.0) / 2.0), (2.0, 60.0, pz1 + 2.0 - zt), "biel", alfa=1.0)
        # 29.11.2026 (D-170, przejście pieszo do Lasu): wschodnia ściana ma przerwę |z − z bramy| < PRZEJSCIE_POL za Bramą
        # Leśną, a od niej do brzegu pasa Lasu (x 72 = świat X 1066) biegną dwie ściany korytarza; dalej boki korytarza
        # stawia generator Lasu (swiat/las_pas/kulisy.py, ta sama liczba). Zamknięta brama zatrzymuje wrotami z kolizją —
        # otwiera je u siebie tylko gracz, który otworzył kłódkę (swiat/brama_klodka).
        bz = _brama_lesna_z(U)
        p = PRZEJSCIE_POL
        lo, hi = pz0 - 2.0, pz1 + 2.0
        for a, b_ in ((lo, bz - p), (bz + p, hi)):
            s.blok("Niewidzialna ściana", (px1 + 1.5, 30.0, (a + b_) / 2.0), (2.0, 60.0, b_ - a), "biel", alfa=1.0)
        xa, xb = px1 + 1.5, g["czesci_x"][1]
        for zn in (-1, 1):
            s.blok("Niewidzialna ściana", ((xa + xb) / 2.0, 30.0, bz + zn * (p + 1.0)), (xb - xa, 60.0, 2.0), "biel", alfa=1.0)
    return n


# pół szerokości przejścia pieszo do Lasu (D-170) — musi się równać swiat/las_pas/kulisy.py → PRZEJSCIE_POL
# (pilnuje test przejścia w swiat/brama_klodka/testy/test_brama.py)
PRZEJSCIE_POL = 6.5


def _brama_lesna_z(U):
    for b in U["budynki"]:
        if b.get("modul") == "brama_lesna":
            return float(b["z"])
    raise ValueError("uklad.json: brak Bramy Leśnej (modul brama_lesna)")


# =========================================================================== plac handlarza (30.11.2026)
def plac_handlarza(s, U):
    """Wybrukowany plac pod wózek handlarza (dawna zagroda petów): jaśniejsze płyty z kamiennym obrzeżem, płaskie
    (bez kolizji — gracz chodzi po bruku), i znacznik `plac_handlarza` (środek, wymiary, wolne miejsce pod wózek, front)
    dla agenta Pawła, który stawia tam sklep za Robuxy. Stragany przy tylnej krawędzi stawia stragany()."""
    ph = U.get("plac_handlarza")
    if not ph:
        return 0
    n0 = len(s.czesci)
    P = U["poziomy"]
    (x0, x1), (z0, z1) = ph["x"], ph["z"]
    cx, cz, w, d = (x0 + x1) / 2.0, (z0 + z1) / 2.0, x1 - x0, z1 - z0
    y = P["bruk"]
    with s.grupa("PlacHandlarza"), s.cechy(kolizja=False, cien=False):
        s.blok("Bruk placu handlarza", (cx, y + 0.03, cz), (w - 0.8, 0.06, d - 0.8), "C9BFAE", "Slate")
        for zz in (z0 + 0.25, z1 - 0.25):
            s.blok("Obrzeże placu", (cx, y + 0.05, zz), (w, 0.1, 0.5), "8E889C", "Slate")
        for xx in (x0 + 0.25, x1 - 0.25):
            s.blok("Obrzeże placu", (xx, y + 0.05, cz), (0.5, 0.1, d - 1.0), "8E889C", "Slate")
        (wx0, wx1), (wz0, wz1) = ph["wolne"]["x"], ph["wolne"]["z"]
        for xx, zz in ((wx0, wz0), (wx1, wz0), (wx0, wz1), (wx1, wz1)):        # narożniki miejsca pod wózek
            s.blok("Znak placu", (xx, y + 0.08, zz), (1.0, 0.06, 1.0), "A89C8A", "Slate", rot=(0, 45, 0))
    wspolne.znacznik(s, "plac_handlarza", "plac_handlarza", (cx, y, cz), kier=tuple(ph["kier_frontu"]),
                     wymiary=[round(w, 2), round(d, 2)], ry_frontu=180,
                     wolne_srodek=wspolne.swiat(s, ((wx0 + wx1) / 2.0, y, (wz0 + wz1) / 2.0)),
                     wolne_wymiary=[round(wx1 - wx0, 2), round(wz1 - wz0, 2)],
                     wolne_srodek_bazar=[round((wx0 + wx1) / 2.0, 3), y, round((wz0 + wz1) / 2.0, 3)],
                     opis="plac pod wózek handlarza (sklep za Robuxy, buduje Paweł) — środek placu na bruku, wymiary "
                          "[x, z] w studach, kier = front ku uliczce (−z), wolne_* = środek i wymiary miejsca bez straganów "
                          "(min. 14 × 10) pod wózek; stragany „jablka” i „klocki” stoją przy tylnej krawędzi")
    return len(s.czesci) - n0


# =========================================================================== start i ścieżki-kody
def start(s, U):
    st, P = U["start"], U["poziomy"]
    x, z = st["x"], st["z"]
    with s.grupa("Start"), s.cechy(kolizja=False, cien=False):
        s.walec("Start obrys", (x, P["bruk"] + 0.05, z), 3.4, 0.1, "tusz", os="y")
        s.walec("Start", (x, P["bruk"] + 0.1, z), 3.0, 0.12, "zloto", os="y")
        s.walec("Start środek", (x, P["bruk"] + 0.16, z), 1.6, 0.1, "biel", os="y")
        with s.uklad(pos=(x, P["bruk"] + 0.2, z), obrot=(0, 25, 0)):
            s.blok("Start klocek", (0, 0.15, 0), (2.0, 0.3, 1.0), "dach_karczma")
            for xx in (-0.5, 0.5):
                s.walec("Start wypustka", (xx, 0.35, 0), 0.3, 0.2, "dach_karczma", os="y")
        s.blok("Punkt startu", (x, P["bruk"] + 0.4, z), (2.0, 0.2, 2.0), "biel", alfa=1.0)
    k = math.radians(st["patrz_deg"])
    wspolne.znacznik(s, "start", "start", (x, P["bruk"], z), kier=(math.sin(k), 0, math.cos(k)),
                     opis="miejsce startu gracza (SpawnLocation w następnym etapie); patrzy wzdłuż uliczki ku Lasowi",
                     czesc="Punkt startu", grupa=s.korzen + "/Start")


def kody(s, U, X0, Z0):
    """Ścieżki-kody (orientacja bez napisów, jak w dzisiejszym miasteczku): przerywane pasy 1,2 szer. w kolorze dachu celu
    od kręgu startu do wejścia. Płaskie, bez kolizji i cienia."""
    st, P = U["start"], U["poziomy"]
    sx, sz = st["x"], st["z"]
    cele = {}
    for zn in wspolne.ZNACZNIKI:
        if zn["typ"] == "wejscie":
            cele[zn["budynek"]] = zn["swiat"]
        if zn["id"] == "portal_krain":
            cele["PortalKrain"] = zn["swiat"]
    nazwy = {"portal_krain": "PortalKrain", "brama_twierdzy": "BramaTwierdzy", "karczma": "Karczma",
             "sklep_magiczny": "SklepMagiczny", "zbrojownia": "Zbrojownia", "zagroda_petow": "ZagrodaPetow",
             "kuznia": "Kuznia", "brama_lochow": "BramaLochow"}
    n0 = len(s.czesci)
    with s.grupa("Uliczka/Kody"), s.cechy(kolizja=False, cien=False):
        for k in U["kody"]:
            c = cele.get(nazwy[k["do"]])
            if not c:
                continue
            tx, tz = c[0] - X0, c[2] - Z0
            dx, dz = tx - sx, tz - sz
            L = math.hypot(dx, dz)
            ux, uz = dx / L, dz / L
            ry = math.degrees(math.atan2(ux, uz))
            t = 4.2
            while t < L - 3.0:
                dl = min(2.4, L - 3.0 - t)
                if dl > 0.8:
                    s.blok("Kod", (sx + ux * (t + dl / 2.0), P["kody"] - 0.04, sz + uz * (t + dl / 2.0)), (1.2, 0.08, dl),
                           k["kolor"], rot=(0, ry, 0))
                t += 4.0
    return len(s.czesci) - n0


# =========================================================================== znaczniki
def _na_bazar(p, X0, Z0):
    return [round(p[0] - X0, 3), round(p[1], 3), round(p[2] - Z0, 3)]


def zapisz_znaczniki(U, plik, raport):
    X0, Z0 = U["swiat"]["X0"], U["swiat"]["Z0"]
    wszystkie = []
    for z in wspolne.ZNACZNIKI:
        z = dict(z)
        for k in ("swiat", "stoisko", "podpowiedz"):
            if k in z:
                z[k.replace("swiat", "bazar") if k == "swiat" else k + "_bazar"] = _na_bazar(z[k], X0, Z0)
        wszystkie.append(z)
    po_typie = {}
    for z in wszystkie:
        po_typie.setdefault(z["typ"], []).append(z)
    d = {
        "opis": "Znaczniki bazaru dla następnego etapu (SpawnLocation, ProximityPrompt „E” na sprzedawcach i uchwyt dla okien "
                "2D Pawła, portal krain → teleport, przejście na działkę, zagroda petów z tablicą limitu, tablica "
                "z rankingiem, kuźnia, plac handlarza, Wrota lochów, połączenie z Lasem; 30.11.2026: bez Training Center). Punkty `swiat` = świat Studio [X, Y, Z]; `bazar` = układ bazaru "
                "(swiat − (X0; 0; Z0)). Każdy punkt E to dwie niewidzialne części w grupie `grupa_zaczepu`: "
                "`czesc_stoiska` (gdzie staje gracz) i `czesc_podpowiedzi` (gdzie wstawić ProximityPrompt). "
                "Generuje swiat/miasteczko_bazar/generuj.py z uklad.json.",
        "status": "propozycja",
        "kontener": {"nazwa": U["swiat"]["kontener"], "X0": X0, "Z0": Z0, "obrot_y": 0,
                     "wzor": U["swiat"]["wzor"]},
        "uklad": "swiat/miasteczko_bazar/uklad.json",
        "bieg_st_s": U["bieg_st_s"],
        "start": po_typie.get("start", [None])[0],
        "sklepy": po_typie.get("sklep", []),
        "kuznia": po_typie.get("kuznia", [None])[0],
        "plac_handlarza": po_typie.get("plac_handlarza", [None])[0],
        "zagroda": {"punkt_e": po_typie.get("zagroda", [None])[0], "miejsca_petow": po_typie.get("miejsce_peta", []),
                    "tablica_limitu": po_typie.get("tablica_limitu", [None])[0]},
        "portal_krain": [z for z in wszystkie if z["typ"] in ("portal", "portal_srodek")],
        "dzialka": po_typie.get("dzialka", [None])[0],
        "lochy": {"punkt_e": po_typie.get("lochy", [None])[0], "blokada": po_typie.get("blokada", [None])[0]},
        "tablica": [z for z in wszystkie if z["typ"] == "tablica"],
        "las": {"brama_lesna": po_typie.get("las", [None])[0], "polaczenie": po_typie.get("polaczenie_las", [None])[0]},
        "wejscia": po_typie.get("wejscie", []),
        "ozdoby": po_typie.get("ozdoba", []),
        "czesci_na_budynek": raport,
        "wszystkie": wszystkie,
    }
    for k, v in wspolne.DODATKI.items():                       # bloki spoza „wszystkie” (dziś żadnych)
        d[k] = v
    with open(plik, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write("\n")


# =========================================================================== całość
def generuj(U=None):
    U = U or wczytaj_uklad()
    wspolne.ZNACZNIKI.clear()
    wspolne.DODATKI.clear()
    X0, Z0 = U["swiat"]["X0"], U["swiat"]["Z0"]
    s = Scena(U["swiat"]["kontener"], paleta=PALETA)
    rnd = random.Random(U["ziarno"])
    raport = {}
    obrysy = []
    with s.uklad(pos=(X0, 0.0, Z0)):
        n = len(s.czesci)
        teren(s, U)
        raport["Teren"] = len(s.czesci) - n
        raport.update(budynki(s, U, obrysy))
        raport.update(domy(s, U, random.Random(rnd.randint(0, 10 ** 6)), obrysy))
        raport["Stragany"] = stragany(s, U)
        raport["PlacHandlarza"] = plac_handlarza(s, U)
        raport["Mury"] = laczniki_i_mury(s, U, random.Random(rnd.randint(0, 10 ** 6)))
        raport["Rekwizyty"] = rekwizyty(s, U, random.Random(rnd.randint(0, 10 ** 6)), obrysy)
        raport["Kulisy i tło"] = kulisy_i_tlo(s, U, random.Random(rnd.randint(0, 10 ** 6)), obrysy)
        raport["Niewidzialne"] = niewidzialne(s, U)
        rnd.randint(0, 10 ** 6)          # dawne ziarno płyt bruku (29.11.2026: bruk to jedna płyta w teren())
        n = len(s.czesci)
        start(s, U)
        raport["Start"] = len(s.czesci) - n
        raport["Uliczka (kody)"] = kody(s, U, X0, Z0)
        # 29.11.2026 (Karol: „jakieś trawy pomiędzy tym… żeby to nie wyglądało takie plain”): niskie kępki trawy, chwasty,
        # drobne kwiatki i kamyki u podstaw murów, schodków, ławek, latarń i fontanny — z gotowej sceny, własne ziarno,
        # po wszystkim innym (poza dalekim miastem), więc reszta sceny i jej losowania się nie zmieniają
        # 10.12.2026 (zlecenie Pawła „Jasny świat”: puste miejsca wypełnić rekwizytami): donice, rabaty, ławki, worki
        # i drogowskaz z makiety Pawła oraz zestawy przy ścianach z siatki wolnych pól — po kodach i starcie (strefy
        # zakazu), przed zielskiem (kępki obrastają rekwizyty); własne ziarno, reszta sceny bez zmian
        raport.update(rekwizyty_jasne.buduj(s, U, obrysy, X0, Z0, U["ziarno"] * 1000 + 1012))
        raport.update(kepki_trawy.buduj(s, U, obrysy, X0, Z0, U["ziarno"] * 1000 + 2911))
        # 29.11.2026: dalekie miasto za murami (przedmieścia, dzielnice, zamek, katedra, góry) — własne ziarno, na końcu,
        # więc reszta sceny i jej losowania się nie zmieniają
        raport.update(dalekie_miasto.buduj(s, U["ziarno"] + 2911))
        # 9.12.2026 (zlecenie Pawła, „mapa zamknięta”): żywopłot na cokole wszędzie tam, gdzie gracz dochodzi do niewidzialnej
        # ściany bez widocznej zapory — bez losowania, na końcu, więc reszta sceny się nie zmienia
        raport.update(zapory.buduj(s, X0, Z0, U["poziomy"]["budynki_y0"]))
        g = U["granice"]
        wspolne.znacznik(s, "polaczenie_las", "polaczenie_las", (g["czesci_x"][1], U["poziomy"]["bruk"], 0.0),
                         kier=(1, 0, 0), las_od_X=U["swiat"]["las_od_X"],
                         opis="wschodni brzeg bazaru = początek pasa Lasu (u −34, ściana zamykająca Lasu); Brama Leśna stoi "
                              "7,5 st przed nim")
    # kreska w stylu sali wyboru rasy (D-147): kolor tuszu i grubość listew z tekstury.json (jedna linia „kreska”)
    s.kreska = tekstury.kreska(s.czesci, s.grupy, tekstury.wczytaj())
    return s, raport


def bez_kodow(d):
    """21.12.2026 (Paweł: „usunąć te kreski przerywane z głównej planszy miasteczka”): ścieżki-kody nie trafiają do mapy.
    kody() dalej je liczy, bo wyznaczają strefy bez rekwizytów i zielska — dzięki temu reszta placu stoi tak jak przedtem.
    Usuwa części z grupy Uliczka/Kody razem z ich wpisami w bloku tekstur (ta sama kolejność co części)."""
    gk = [i for i, g in enumerate(d["grupy"]) if g.endswith("/Uliczka/Kody")]
    zostaja = [i for i, c in enumerate(d["czesci"]) if c[1] not in gk]
    tc = d.get("tekstury", {}).get("czesci")
    if tc is not None:
        assert len(tc) == len(d["czesci"]), (len(tc), len(d["czesci"]))
        d["tekstury"]["czesci"] = [tc[i] for i in zostaja]
    usunietych = len(d["czesci"]) - len(zostaja)
    d["czesci"] = [d["czesci"][i] for i in zostaja]
    return usunietych


def wypisz_raport(s, raport):
    mats = s.materialy
    n = len(s.czesci)
    print("CZĘŚCI: %d (cel ok. %d, twardy limit %d)" % (n, CEL, LIMIT))
    for k in sorted(raport, key=lambda k: -raport[k]):
        print("  %-22s %5d" % (k, raport[k]))
    kule = sum(1 for c in s.czesci if c[0] == KULA)
    walce = sum(1 for c in s.czesci if c[0] == WALEC)
    neon = sum(1 for c in s.czesci if mats[c[12]] == "Neon")
    przezr = sum(1 for c in s.czesci if 0 < c[13] < 1)
    bez_kol = sum(1 for c in s.czesci if len(c) > 15 and c[15] & 1)
    bez_cien = sum(1 for c in s.czesci if len(c) > 15 and c[15] & 2)
    smooth = sum(1 for c in s.czesci if mats[c[12]] == "SmoothPlastic")
    print("SUFITY: kule %d, walce %d, Neon %d, półprzezroczyste %d, z kolizją %.0f%%, bez cienia %.0f%%, SmoothPlastic %.0f%%"
          % (kule, walce, neon, przezr, 100.0 * (n - bez_kol) / n, 100.0 * bez_cien / n, 100.0 * smooth / n))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="Generator „Miasteczko jako ciasny bazar”")
    ap.add_argument("--wyj", default=os.path.join(TU, "czesci.json"))
    a = ap.parse_args()
    U = wczytaj_uklad()
    s, raport = generuj(U)
    # styl jasnej sali (D-262, pytanie 200; próbka Karol 9.12): wybrane grupy → gładkie kolory palety sali, bez tekstur
    bez_tekstur = styl_jasny.zastosuj(s.czesci, s.grupy, s.materialy)
    if bez_tekstur and styl_jasny.wczytaj().get("kontur", True):
        # kontur sali (brąz 6B4220, 0,18 / 0,12 st): podkładki pod płytami i listwy na narożnikach brył — dopisane na końcu
        n_przed = len(s.czesci)
        g, sw = U["granice"], U["swiat"]
        n_pl, n_li = kontur_jasny.dodaj(s.czesci, s.grupy, s.materialy, granice=(
            sw["X0"] + g["czesci_x"][0], min(sw["X0"] + g["czesci_x"][1], sw.get("las_od_X", 1e9)),
            sw["Z0"] + g["czesci_z"][0], sw["Z0"] + g["czesci_z"][1]))
        n_go = kontur_jasny.gont(s.czesci, s.grupy, s.materialy)
        n_de = kontur_jasny.deski(s.czesci, s.grupy, s.materialy)
        gp = U["granice"]
        n_ch = choragwie.dodaj(s.czesci, s.grupy, s.materialy, (990.0, -700.0), (
            sw["X0"] + gp["pole_gry_x"][0], sw["X0"] + gp["pole_gry_x"][1], sw["Z0"] + gp["pole_gry_z"][0],
            sw["Z0"] + gp["pole_gry_z"][1]))
        print("CHORĄGWIE z łapką na murach: %d" % n_ch)
        bez_tekstur |= set(range(n_przed, len(s.czesci)))
        print("KONTUR SALI: podkładki %d, listwy narożne %d, kreski gontu %d, kreski desek %d" % (n_pl, n_li, n_go, n_de))
        rr = getattr(s, "raport_rekwizytow", None)
        if rr:
            print("REKWIZYTY SALI: zestawów z siatki %d (kandydatów %s); odpadły: %s" % (rr["zestawy_z_siatki"], "%d, %s" % (rr["kandydatow"], rr.get("licz")), "; ".join(rr["odpadly"]) or "nic"))
    # tekstury (D-147): materiały własne z tekstury.json → blok „tekstury” w czesci.json; nakłada je tools/studio_buduj.py
    R = tekstury.wczytaj()
    przyp = tekstury.przypisz(s.czesci, s.grupy, s.materialy, R)
    wj = styl_jasny.warianty(s.czesci, bez_tekstur)                 # rysowane kafle sali (bruk placu)
    przyp = [wj.get(i) if i in bez_tekstur else w for i, w in enumerate(przyp)]
    blok, brak = tekstury.blok_tekstur(R, przyp)
    tekstury.rozjasnij(s.czesci, [w if w not in brak else None for w in przyp], R)   # tekstury Lp (28.11.2026)
    d = s.json()
    d["tekstury"] = blok
    bez_kodow(d)
    # 2.01.2027 (Karol: „tekstury są pobugowane niektóre”): lica dwóch kolorów w jednej płaszczyźnie nie migoczą
    from swiat.biomy.migotanie_widoczne import popraw
    print("MIGOTANIE w kadrze: powiększone części %d, migoczących par było %d, zostało %d" % popraw(d))
    with open(a.wyj, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    zapisz_znaczniki(U, os.path.join(TU, "znaczniki.json"), raport)
    wypisz_raport(s, raport)
    print("KRESKA: kolor %s, grubość %s (przebarwione %d, zmieniony przekrój %d)" % (
        R["kreska"]["kolor"], R["kreska"].get("grubosc", 1.0), s.kreska[0], s.kreska[1]))
    print("TEKSTURY: %d z %d części, %d materiałów własnych%s" % (
        sum(1 for x in blok["czesci"] if x), len(s.czesci), len(blok["definicje"]),
        (" · bez wgranej mapy (gładkie): " + ", ".join(brak)) if brak else ""))
    if len(s.czesci) > LIMIT:
        print("BŁĄD: przekroczony twardy limit części")
        return 1
    print("ZAPISANO:", os.path.relpath(a.wyj, REPO).replace(os.sep, "/"), "i swiat/miasteczko_bazar/znaczniki.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
