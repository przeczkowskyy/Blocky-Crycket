#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dalekie tło krain (29.11.2026, Karol po graniu: „…jak wyglądam w bok… żeby nie widzieć pustki, tylko faktycznie
widzieć rozciągający się bardzo daleko las”). Las, Bagno i Dżungla to długie pasy w linii (oś Z −700, gracz idzie
w +X); za kulisami (|v| ≤ 80) i płytą krainy (|v| ≤ 84) była pustka — przez szpary między pniami widać było niebo,
a z oddalonej kamery płaską pustkę. Ten moduł stawia po obu stronach każdej krainy dalszy krajobraz jej biomu:

    python -B swiat/biomy/dalekie_tlo.py              # → swiat/biomy/dalekie_tlo/{las,bagno,dzungla}.json + tabela
    python -B swiat/biomy/dalekie_tlo.py --sprawdz    # kontrola (kod 1): pliki aktualne, nic nie zachodzi, cechy, budżet

Warstwy (v = odległość od osi pasa; każda kraina tylko w swoim odcinku X — tła krain stykają się, nie nachodzą):
  0. Ziemia |v| 84–660 — płyty pod tłem (Baseplate kończy się na X 1024); tam, gdzie leży już ziemia tła miasteczka
     (Tlo/Miasto/Ziemia sięga do X 1706), płyt nie ma — tło stoi na ziemi miasteczka;
  1. Blisko |v| 86–165 — pierwszy rząd drzew (pień + korona; w Bagnie trzciny, martwe drzewa i cyprysy, w Dżungli
     palmy), za nim ciemna „gęstwina” (niskie bryły w cieniu lasu: przez szpary w kulisach widać las, nie niebo)
     i korony nad nią;
  2. Dalej |v| 165–340 — gęste korony coraz większe i jaśniejsze, świerki / cyprysy / drzewa-parasole wystające nad
     korony, w Bagnie rozlewiska, w Dżungli ruiny piramid;
  3. Horyzont |v| 360–660 — zalesione wzgórza i góry (w Dżungli strome turnie), prawie w kolorze nieba.
  Koniec (tylko Dżungla, X za końcem pasa do końca rezerwacji Pustyni): ziemia piasku w linii pasa (sama płyta
     −0,05…0 — za bramą Dżungli gracz chodzi po niewidzialnej podłodze DzunglaPasGra z wierzchem na −0,05),
     po bokach dżungla rzednąca w wydmy i stoliwa. Cała grupa do usunięcia, gdy powstanie Pustynia.

Tanio, pod telefon (StreamingEnabled): proste bryły (blok, klin, klin narożny) w płaskich kolorach, bez tekstur, bez
kolizji i bez cienia, poza zasięgiem gracza; głębia bez mgły — kolor mieszany z barwą nieba MGLA tym mocniej, im dalej
(Lighting i Atmosphere nietknięte). W Studio każda kraina ma OSOBNY kontener (LasPasTlo, BagnoPasTlo, DzunglaPasTlo):
krótkie mapy krain (krotki/czesci.json), ich kontrole (|v| ≤ 90) i skróty danych gry zostają bez zmian, a pełna
przebudowa krainy nie kasuje tła. Modele tła dostają LevelOfDetail = StreamingMesh (dalekie_tlo_studio.py).

Nic nie zachodzi na: części krótkich map trzech krain, części miasteczka z jego tłem (oprócz płyt ziemi, na których
tło stoi), kontenery w Studio spoza repo (OMIJAJ, odczyt 29.11.2026) i linię dalszych krain (rezerwacja Pustyni…,
|v| ≤ 90) — poza płytą ziemi grupy Koniec. Wymiary krain czyta z krotki/czesci.json (płyta krainy), więc po zmianie
długości map (przycinarka) wystarczy uruchomić ten moduł ponownie. Losowanie z własnym ziarnem na krainę.
Status: propozycja (do oceny Karola).
"""
import argparse
import json
import math
import os
import random
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from swiat.biblioteka.scena import Scena, macierz_obrotu  # noqa: E402

WYJ = os.path.join(TU, "dalekie_tlo")
MIASTO = "swiat/miasteczko_bazar/czesci.json"
MGLA = "C3D6E8"                 # barwa „powietrza” przy horyzoncie (ta sama co w tle miasteczka)
OS_Z = -700.0                   # oś pasów krain (świat Z)
V_PLYTY = 84.0                  # płyta krainy: |v| ≤ 84
V_TLA = 85.0                    # żadna bryła tła (poza ziemią) nie wchodzi bliżej osi
V_MAX = 660.0
V_BLISKO = 220.0                # granica bliższej (ciemniejszej) i dalszej ziemi
LIMIT = 760                     # części na krainę (zamówienie: ok. 400–700)
TOL = 0.02
# dalsze krainy (Pustynia, Góry…, plan_dzungli.json → kolejne_biomy) stoją w linii pasa: X od końca Dżungli do 4460,
# |v| ≤ 90 (plan pisze X 2360, ale krótka Dżungla z zapowiedzią Pustyni sięga do ok. 2386)
REZERWACJA = (2360.0, 4460.0, OS_Z - 90.0, OS_Z + 90.0)
KONIEC_X = 2780.0               # koniec rezerwacji Pustyni — dalej tła nie stawiamy
Y_KONIEC = (-0.05, 0.0)         # płyta grupy Koniec w linii pasa: na niewidzialnej podłodze DzunglaPasGra/ZaBrama (wierzch −0,05),
                                # wierzch równo z płytą Dżungli, pod ścianą ZaBrama (spód 0)
# kontenery w Studio, których nie ma w plikach repo czytanych tutaj (odczyt Studio 29.11.2026, zapas 6 st):
# (x0, x1, y0, y1, z0, z1)
OMIJAJ = (
    ("MiasteczkoLowPolyPodglad", (908.0, 1046.0, -6.0, 61.0, -548.0, -452.0)),
    ("LasLowPolyPodglad", (745.0, 907.0, -12.0, 25.0, -552.0, -449.0)),
    ("KowalProba", (1039.0, 1060.0, -6.0, 18.0, -701.0, -681.0)),
    ("LasPasGra/ZaBrama", (1513.0, 1586.0, -1.5, 40.0, -737.0, -663.0)),
    ("BagnoPasGra/ZaBrama", (1933.0, 2006.0, -1.5, 40.0, -737.0, -663.0)),
    ("DzunglaPasGra/ZaBrama/Podloga", (2354.0, 2424.0, -1.05, -0.05, -736.0, -664.0)),
    ("DzunglaPasGra/ZaBrama/Sciana", (2423.0, 2425.0, 0.0, 40.0, -736.0, -664.0)),
    ("DzunglaPasGra/ZaBrama/Tabliczka", (2371.0, 2373.0, 0.0, 8.5, -705.5, -694.5)),
    ("DzunglaPasGra/Brama", (2352.0, 2355.0, 0.0, 40.0, -736.0, -664.0)),
    ("Baseplate", (-1024.0, 1024.0, -16.0, 0.0, -1024.0, 1024.0)),
)
STRONY = ((-1, "Pn"), (1, "Pd"))   # v < 0 = północ (−Z), v > 0 = południe (+Z)

KRAINY = (
    {"id": "las", "kontener": "LasPasTlo", "mapa": "swiat/las_pas/krotki/czesci.json", "ziarno": 291101},
    {"id": "bagno", "kontener": "BagnoPasTlo", "mapa": "swiat/bagno_pas/krotki/czesci.json", "ziarno": 291102},
    {"id": "dzungla", "kontener": "DzunglaPasTlo", "mapa": "swiat/dzungla_pas/krotki/czesci.json", "ziarno": 291103},
)

# palety biomów (płaskie kolory; bliżej horyzontu mieszane z MGLA)
PALETY = {
    "las": {"ziemia": "5E9E3A", "ziemia_kolory": ("77B753", "91C286"),   # = ziemia tła miasteczka (bez szwu)
            "korony": ("38722F", "30642C", "427C36", "2A5A2B", "3A7333"), "pien": "5B4332",
            "swierk": ("2E6338", "285A33", "35703C"), "gestwina": ("2A4F2C", "2F5732"), "wzgorze": "5E9E48",
            "gory": ("5E8F6A", "6E8FA0", "5A7F70")},
    "bagno": {"ziemia": "56663E", "korony": ("4F6E40", "5A7A48", "465F38", "3E5734"), "pien": "6E675C",
              "suche": ("8C857A", "766F64", "6E675C"), "trzcina": ("B59A52", "9C8F4E", "8E8F4E"), "cypr": ("47573A", "3F4F36"),
              "woda": ("4E6E5E", "56786A"), "gestwina": ("34402E", "3A4632"), "wzgorze": "667A50",
              "gory": ("6E8070", "7A8A90", "687A6A")},
    "dzungla": {"ziemia": "387F38", "korony": ("1E7032", "185E2A", "267A36", "1F6A30", "2F8238"), "pien": "8C6A44",
                "palma_lisc": ("288A38", "207A30"), "gestwina": ("1E4F2C", "235A30"), "kamien": ("8E9A82", "7A8A6E", "B5BDA3"),
                "wzgorze": "3F8F45", "gory": ("4F8F6A", "5A9A7A", "4A8070"), "piasek": "F2CC7E", "ochra": ("C08A55", "D9A85E")},
}


def mgla(kolor, f):
    """Kolor zmieszany z barwą horyzontu (f = 0 bez zmian, 1 = sam kolor nieba)."""
    f = max(0.0, min(1.0, f))
    a = [int(kolor[i:i + 2], 16) for i in (0, 2, 4)]
    b = [int(MGLA[i:i + 2], 16) for i in (0, 2, 4)]
    return "%02X%02X%02X" % tuple(int(round(x + (y - x) * f)) for x, y in zip(a, b))


def f_mgly(v):
    """Ile „powietrza” w odległości |v| od osi: przy pasie 0, w połowie tła ok. 0,07, przy horyzoncie ok. 0,2.
    Mało, bo resztę robi Atmosphere miejsca (gęstość 0,3) — przy mocniejszym mieszaniu tło wychodziło miętowe."""
    return max(0.0, min(0.25, (abs(v) - V_TLA) * 0.00035))


def aabb(c):
    """Skrzynka części (x0, x1, y0, y1, z0, z1) z uwzględnieniem obrotu."""
    R = macierz_obrotu(math.degrees(c[5]), math.degrees(c[6]), math.degrees(c[7]))
    h = [(abs(R[i][0]) * c[8] + abs(R[i][1]) * c[9] + abs(R[i][2]) * c[10]) / 2.0 for i in range(3)]
    return (c[2] - h[0], c[2] + h[0], c[3] - h[1], c[3] + h[1], c[4] - h[2], c[4] + h[2])


def zachodzi(a, b, tol=TOL):
    return (a[0] < b[1] - tol and b[0] < a[1] - tol and a[2] < b[3] - tol and b[2] < a[3] - tol
            and a[4] < b[5] - tol and b[4] < a[5] - tol)


def _json(sciezka):
    with open(os.path.join(REPO, sciezka), encoding="utf-8") as f:
        return json.load(f)


# ============================================================================================ przeszkody i ziemia
class Przeszkody:
    """Siatka skrzynek (komórka 48 st) — szybkie sprawdzanie, czy bryła tła nie wchodzi w cudzą część."""
    K = 48.0

    def __init__(self):
        self.siatka, self.lista = {}, []

    def dodaj(self, box, opis, piramida=None):
        """piramida = (cx, cz, pół podstawy, wysokość, y podstawy) — góra z czterech klinów narożnych sprawdzana
        dokładnie (skrzynka ostrosłupa jest dużo większa niż on sam: przy jego podstawie zostaje miejsce na las)."""
        i = len(self.lista)
        self.lista.append((box, opis, piramida))
        for gx in range(int(math.floor(box[0] / self.K)), int(math.floor(box[1] / self.K)) + 1):
            for gz in range(int(math.floor(box[4] / self.K)), int(math.floor(box[5] / self.K)) + 1):
                self.siatka.setdefault((gx, gz), []).append(i)

    def kolizja(self, box):
        widziane = set()
        for gx in range(int(math.floor(box[0] / self.K)), int(math.floor(box[1] / self.K)) + 1):
            for gz in range(int(math.floor(box[4] / self.K)), int(math.floor(box[5] / self.K)) + 1):
                for i in self.siatka.get((gx, gz), ()):
                    if i not in widziane:
                        widziane.add(i)
                        if zachodzi(box, self.lista[i][0]) and self._w_piramidzie(box, self.lista[i][2]):
                            return self.lista[i][1]
        return None

    @staticmethod
    def _w_piramidzie(b, pir):
        if pir is None:
            return True
        cx, cz, a2, h, y0 = pir
        m = max(0.0, b[0] - cx, cx - b[1], b[4] - cz, cz - b[5])
        if m >= a2 - TOL:
            return False
        return b[2] < y0 + h * (1.0 - m / a2) - TOL


def rezerwacja(krainy):
    """Skrzynka linii dalszych krain (od końca Dżungli)."""
    return (max(REZERWACJA[0], krainy["dzungla"][1]), REZERWACJA[1], -1e3, 1e3, REZERWACJA[2], REZERWACJA[3])


def czy_ziemia(c, nazwa_grupy):
    """Płyta ziemi tła miasteczka albo jego gruntu — tło może na niej stać (nie jest przeszkodą)."""
    return ("Ziemia" in nazwa_grupy or "ziemia" in c[14]) and c[9] <= 0.5 and c[3] + c[9] / 2.0 <= 0.15


def kontekst():
    """Wymiary krain (płyta krótkiej mapy), przeszkody i prostokąty ziemi, która już leży (miasteczko, płyty krain)."""
    krainy, przesz, ziemia_jest = {}, Przeszkody(), []
    for K in KRAINY:
        d = _json(K["mapa"])
        plyta = max(d["czesci"], key=lambda c: c[8] * c[10])
        x0, x1 = plyta[2] - plyta[8] / 2.0, plyta[2] + plyta[8] / 2.0
        krainy[K["id"]] = (round(x0, 3), round(x1, 3))
        ziemia_jest.append((x0, x1, plyta[4] - plyta[10] / 2.0, plyta[4] + plyta[10] / 2.0))
        for c in d["czesci"]:
            przesz.dodaj(aabb(c), "%s: %s" % (K["mapa"].split("/")[1], d["grupy"][c[1]].split("/", 2)[-1]))
    m = _json(MIASTO)
    cz = m["czesci"]
    i = 0
    while i < len(cz):
        c = cz[i]
        g = m["grupy"][c[1]]
        if czy_ziemia(c, g):
            b = aabb(c)
            ziemia_jest.append((b[0], b[1], b[4], b[5]))
        elif c[0] == 4 and c[14] == "Daleka góra" and i + 3 < len(cz) and all(
                cz[i + k][0] == 4 and cz[i + k][14] == c[14] and abs(cz[i + k][9] - c[9]) < 1e-3 for k in range(4)):
            # góra tła miasteczka = cztery kliny narożne (ostrosłup bez obrotu) — jedna przeszkoda o kształcie ostrosłupa
            boxy = [aabb(cz[i + k]) for k in range(4)]
            b = (min(x[0] for x in boxy), max(x[1] for x in boxy), min(x[2] for x in boxy), max(x[3] for x in boxy),
                 min(x[4] for x in boxy), max(x[5] for x in boxy))
            pir = ((b[0] + b[1]) / 2.0, (b[4] + b[5]) / 2.0, max(b[1] - b[0], b[5] - b[4]) / 2.0, b[3] - b[2], b[2])
            przesz.dodaj(b, "miasteczko: " + g.split("/", 2)[-1], piramida=pir)
            i += 4
            continue
        else:
            przesz.dodaj(aabb(c), "miasteczko: " + g.split("/", 2)[-1])
        i += 1
    for nazwa, box in OMIJAJ:
        przesz.dodaj(box, "Studio: " + nazwa)
    return krainy, przesz, ziemia_jest


def roznica(r, d):
    """Prostokąt r minus prostokąt d → lista rozłącznych prostokątów (x0, x1, z0, z1)."""
    x0, x1, z0, z1 = r
    a0, a1, b0, b1 = d
    if a1 <= x0 or a0 >= x1 or b1 <= z0 or b0 >= z1:
        return [r]
    out = []
    if a0 > x0:
        out.append((x0, a0, z0, z1))
    if a1 < x1:
        out.append((a1, x1, z0, z1))
    m0, m1 = max(x0, a0), min(x1, a1)
    if b0 > z0:
        out.append((m0, m1, z0, b0))
    if b1 < z1:
        out.append((m0, m1, b1, z1))
    return out


def odejmij(prostokaty, dziury):
    wynik = list(prostokaty)
    for d in dziury:
        wynik = [q for r in wynik for q in roznica(r, d)]
    return [r for r in wynik if r[1] - r[0] > 0.3 and r[3] - r[2] > 0.3]


# ============================================================================================ bryły
class Budowa:
    """Scena tła jednej krainy + stawianie rzeczy z kontrolą (cofnięcie, gdy rzecz wchodzi w cudzą część, w pas
    krainy, w rezerwację dalszych krain albo wychodzi poza odcinek X krainy)."""

    def __init__(self, K, x0, x1, przesz, rez):
        self.K, self.x0, self.x1, self.przesz, self.rez = K, x0, x1, przesz, rez
        self.s = Scena("Workspace/" + K["kontener"])
        self.odrzucone = {}

    def postaw(self, bud, x_min=None, x_max=None, w_rezerwacji=False):
        s = self.s
        n0 = len(s.czesci)
        bud()
        x_min = self.x0 if x_min is None else x_min
        x_max = self.x1 if x_max is None else x_max
        powod = None
        for c in s.czesci[n0:]:
            b = aabb(c)
            if b[0] < x_min - TOL or b[1] > x_max + TOL:
                powod = "poza odcinkiem krainy"
            elif b[4] < OS_Z + V_TLA and b[5] > OS_Z - V_TLA:
                powod = "w pasie krainy"
            elif not w_rezerwacji and zachodzi(b, self.rez):
                powod = "w rezerwacji dalszych krain"
            else:
                powod = self.przesz.kolizja(b)
                if powod:
                    powod = powod.split(":")[0]
            if powod:
                break
        if powod:
            del s.czesci[n0:]
            self.odrzucone[powod] = self.odrzucone.get(powod, 0) + 1
            return False
        return True


def z_od_v(zn, v):
    return OS_Z + zn * v


def korona(s, rnd, x, y, z, a, kol, plask=(0.75, 1.0)):
    """Korona-sześcian obrócona jak kulisy krain (low poly z klocków)."""
    s.blok("Daleka korona", (x, y, z), (a, a * rnd.uniform(*plask), a * rnd.uniform(0.85, 1.1)), kol,
           rot=(rnd.uniform(-14, 14), rnd.uniform(0, 90), rnd.uniform(-14, 14)))


def ostroslup(s, nazwa, x, y, z, a, h, kol, ry=0.0):
    """Ostrosłup o kwadratowej podstawie a × a (cztery kliny narożne) — świerk, góra, turnia."""
    with s.uklad(pos=(x, y, z), obrot=(0, ry, 0)):
        s.ostroslup(nazwa, (0.0, 0.0, 0.0), a / 2.0, a / 2.0, h, kol)


def drzewo(s, rnd, x, z, f, P, h=None, a=None):
    """Pień + korona. Części: 2."""
    h = h or rnd.uniform(7.0, 11.0)
    a = a or rnd.uniform(11.0, 15.0)
    s.blok("Daleki pień", (x, h / 2.0, z), (1.8, h, 1.8), mgla(P["pien"], f), rot=(0, rnd.uniform(0, 90), 0))
    korona(s, rnd, x, h + a * 0.32, z, a, mgla(rnd.choice(P["korony"]), f))


def swierk(s, rnd, x, z, f, P, a, h):
    ostroslup(s, "Daleki świerk", x, 0.0, z, a, h, mgla(rnd.choice(P["swierk"]), f), ry=rnd.uniform(0, 90))


def wzgorze(s, rnd, x, z, szer, wys, kol, f):
    """Wzgórze ze schodkowych brył (jak w tle miasteczka). Części: 3. Zwraca wysokość wierzchu."""
    with s.uklad(pos=(x, 0.0, z), obrot=(0, rnd.uniform(-20, 20), 0)):
        y = 0.0
        for j, (k, hh) in enumerate(((1.0, 0.45), (0.66, 0.33), (0.36, 0.22))):
            s.blok("Dalekie wzgórze", (rnd.uniform(-1, 1) * j * 2, y + wys * hh / 2.0, 0), (szer * k, wys * hh, szer * k * 0.8),
                   mgla(kol, f - 0.03 * j), rot=(0, 12 * j, 0))
            y += wys * hh
    return y


def gestwina(B, rnd, zn, P, v0=100.0, v1=110.0, h=(14.0, 22.0)):
    """Ciemna, zwarta ściana lasu za pierwszym rzędem — przez szpary w kulisach widać las, nie niebo."""
    s = B.s
    x = B.x0 + rnd.uniform(0.0, 4.0)
    n = 0
    while x < B.x1 - 4.0:
        dl = rnd.uniform(16.0, 26.0)
        g = rnd.uniform(8.0, 11.0)
        v = rnd.uniform(v0 + g / 2.0 + 1.5, v1)
        hh = rnd.uniform(*h)
        xc = min(x + dl / 2.0, B.x1 - dl / 2.0 - 0.5)

        def bud(xc=xc, v=v, dl=dl, g=g, hh=hh):
            s.blok("Daleka gęstwina", (xc, hh / 2.0, z_od_v(zn, v)), (dl, hh, g), mgla(rnd.choice(P["gestwina"]), 0.04),
                   rot=(0, rnd.uniform(-5, 5), 0))
        n += B.postaw(bud)
        x += dl * rnd.uniform(0.78, 0.92)
    return n


PROBY = ((0.0, 0.0), (0.0, 9.0), (5.0, -6.0))     # przesunięcia (wzdłuż ku środkowi krainy, w poprzek) kolejnych prób


def rzedy(B, rnd, zn, rzedy_v, krok, bud_rzecz):
    """Rzędy rzeczy wzdłuż krainy: rzedy_v = [(v0, v1)], krok = (min, max) st; bud_rzecz(x, v) → funkcja budowy.
    Rzecz, która by zachodziła (cudza część, koniec odcinka), dostaje jeszcze dwie próby obok (nowe losowanie rozmiaru)."""
    n = 0
    srodek = (B.x0 + B.x1) / 2.0
    for v0, v1 in rzedy_v:
        x = B.x0 + rnd.uniform(1.0, krok[0])
        while x < B.x1 - 1.0:
            v = rnd.uniform(v0, v1)
            for dx, dv in PROBY:
                if B.postaw(bud_rzecz(x + (dx if x < srodek else -dx), v + dv)):
                    n += 1
                    break
            x += rnd.uniform(*krok)
    return n


# ============================================================================================ biomy
def las(B, rnd, zn, P):
    s = B.s
    st = {}

    def rzad1(x, v):
        f = f_mgly(v)
        if rnd.random() < 0.35:
            a, h = rnd.uniform(8.5, 11.0), rnd.uniform(22.0, 30.0)
            return lambda: swierk(s, rnd, x, z_od_v(zn, v + a * 0.25), f, P, a, h)
        return lambda: drzewo(s, rnd, x, z_od_v(zn, v + 4.0), f, P)

    def korony_blisko(x, v):
        f = f_mgly(v)
        if rnd.random() < 0.18:
            a, h = rnd.uniform(11.0, 15.0), rnd.uniform(32.0, 42.0)
            return lambda: swierk(s, rnd, x, z_od_v(zn, v), f, P, a, h)
        a = rnd.uniform(17.0, 25.0)
        return lambda: korona(s, rnd, x, a * 0.5 + rnd.uniform(4.0, 11.0), z_od_v(zn, v), a, mgla(rnd.choice(P["korony"]), f))

    def korony_dalej(x, v):
        f = f_mgly(v)
        if rnd.random() < 0.14:
            a, h = rnd.uniform(16.0, 22.0), rnd.uniform(44.0, 60.0)
            return lambda: swierk(s, rnd, x, z_od_v(zn, v), f, P, a, h)
        a = rnd.uniform(28.0, 42.0)
        return lambda: korona(s, rnd, x, a * 0.45 + rnd.uniform(1.0, 8.0), z_od_v(zn, v), a, mgla(rnd.choice(P["korony"]), f))

    with s.grupa("%s/Blisko" % B.strona):
        st["rząd 1"] = rzedy(B, rnd, zn, [(92.0, 96.0)], (11.0, 15.0), rzad1)
        st["gęstwina"] = gestwina(B, rnd, zn, P)
        st["korony blisko"] = rzedy(B, rnd, zn, [(114.0, 122.0), (132.0, 142.0), (150.0, 160.0)], (11.0, 15.0),
                                    korony_blisko)
    with s.grupa("%s/Dalej" % B.strona):
        st["korony dalej"] = rzedy(B, rnd, zn, [(174.0, 188.0), (206.0, 220.0), (238.0, 254.0), (272.0, 290.0),
                                                (308.0, 326.0)], (20.0, 26.0), korony_dalej)
    with s.grupa("%s/Horyzont" % B.strona):
        st["horyzont"] = horyzont(B, rnd, zn, P, gory_h=(70.0, 140.0))
    return st


def horyzont(B, rnd, zn, P, gory_h, gory_a=(120.0, 200.0), turnie=False, wzg_h=(22.0, 38.0)):
    """Zalesione wzgórza (|v| 370–470) i góry (|v| 520–640) prawie w kolorze nieba."""
    s = B.s
    n = 0
    x = B.x0 + rnd.uniform(20.0, 60.0)
    while x < B.x1 - 20.0:
        v = rnd.uniform(380.0, 450.0)
        f = f_mgly(v)
        szer, wys = rnd.uniform(60.0, 100.0), rnd.uniform(*wzg_h)

        def bud(x=x, v=v, f=f, szer=szer, wys=wys):
            z = z_od_v(zn, v)
            top = wzgorze(s, rnd, x, z, szer, wys, P["wzgorze"], f)
            for _ in range(3):
                a = rnd.uniform(18.0, 26.0)
                korona(s, rnd, x + rnd.uniform(-szer * 0.25, szer * 0.25), top * rnd.uniform(0.55, 0.85) + a * 0.3,
                       z + rnd.uniform(-szer * 0.15, szer * 0.15), a, mgla(rnd.choice(P["korony"]), f + 0.05))
        n += B.postaw(bud)
        x += rnd.uniform(85.0, 120.0)
    x = B.x0 + rnd.uniform(0.0, 50.0)
    while x < B.x1:
        v = rnd.uniform(540.0, 620.0)
        a = rnd.uniform(*gory_a)
        h = rnd.uniform(*gory_h)
        if not turnie:
            h = min(h, a * 0.7)
        kol = rnd.choice(P["gory"])
        f = 0.32 + rnd.uniform(-0.04, 0.04)
        for _ in range(4):
            if B.postaw(lambda x=x, v=v, a=a, h=h, kol=kol, f=f: ostroslup(
                    s, "Daleka góra", x, 0.0, z_od_v(zn, v), a, h, mgla(kol, f), ry=rnd.uniform(-15, 15))):
                n += 1
                break
            a *= 0.8
            h *= 0.85
        x += rnd.uniform(110.0, 160.0)
    return n


def bagno(B, rnd, zn, P):
    s = B.s
    st = {}

    def suche(x, z, f, h):
        """Martwe drzewo: przechylony pień i jeden–dwa kikuty gałęzi. Części: 2–3."""
        kol = mgla(rnd.choice(P["suche"]), f)
        rz, rx = rnd.uniform(-7, 7), rnd.uniform(-5, 5)
        s.blok("Dalekie suche drzewo", (x, h / 2.0, z), (1.5, h, 1.5), kol, rot=(rx, rnd.uniform(0, 90), rz))
        for _ in range(rnd.randint(1, 2)):
            dl = rnd.uniform(5.0, 8.0)
            yy = h * rnd.uniform(0.55, 0.85)
            kat = rnd.choice((-1, 1)) * rnd.uniform(35, 60)
            with s.uklad(pos=(x, yy, z), obrot=(0, rnd.uniform(0, 180), 0)):
                s.blok("Dalekie suche drzewo", (dl * 0.35 * (1 if kat > 0 else -1), dl * 0.3, 0), (0.9, dl, 0.9), kol,
                       rot=(0, 0, -kat))

    def trzcina(x, z, f):
        """Kępa trzciny: dwie–trzy wąskie wiechy. Części: 2–3."""
        for _ in range(rnd.randint(2, 3)):
            h = rnd.uniform(5.0, 9.0)
            s.blok("Daleka trzcina", (x + rnd.uniform(-1.6, 1.6), h / 2.0, z + rnd.uniform(-1.6, 1.6)), (0.9, h, 0.9),
                   mgla(rnd.choice(P["trzcina"]), f), rot=(rnd.uniform(-9, 9), rnd.uniform(0, 90), rnd.uniform(-9, 9)))

    def cypr(x, z, f, h, a):
        """Cypryś błotny: szeroka nasada pnia i wąska, wysoka korona. Części: 2."""
        s.blok("Daleki cypryś", (x, 2.0, z), (a * 0.45, 4.0, a * 0.45), mgla(P["pien"], f), rot=(0, rnd.uniform(0, 90), 0))
        s.blok("Daleki cypryś", (x, 3.0 + h / 2.0, z), (a, h, a * rnd.uniform(0.8, 1.0)), mgla(rnd.choice(P["cypr"]), f),
               rot=(rnd.uniform(-4, 4), rnd.uniform(0, 90), rnd.uniform(-4, 4)))

    def wierzba(x, z, f, a):
        """Niska, płaska korona nad mokradłem (wierzba, olcha). Części: 1."""
        korona(s, rnd, x, a * 0.3 + rnd.uniform(4.0, 9.0), z, a, mgla(rnd.choice(P["korony"]), f), plask=(0.45, 0.65))

    def rozlewisko(x, z, f, dl, sz):
        s.blok("Dalekie rozlewisko", (x, 0.18, z), (dl, 0.12, sz), mgla(rnd.choice(P["woda"]), f), rot=(0, rnd.uniform(-30, 30), 0))

    def rzad1(x, v):
        f = f_mgly(v)
        los = rnd.random()
        if los < 0.36:
            return lambda: trzcina(x, z_od_v(zn, v + 2.0), f)
        if los < 0.7:
            h = rnd.uniform(13.0, 21.0)
            return lambda: suche(x, z_od_v(zn, v + 5.0), f, h)
        h, a = rnd.uniform(14.0, 20.0), rnd.uniform(6.0, 8.0)
        return lambda: cypr(x, z_od_v(zn, v + a * 0.75), f, h, a)

    def blisko(x, v):
        f = f_mgly(v)
        los = rnd.random()
        if los < 0.5:
            a = rnd.uniform(15.0, 22.0)
            return lambda: wierzba(x, z_od_v(zn, v), f, a)
        if los < 0.75:
            h, a = rnd.uniform(18.0, 26.0), rnd.uniform(7.0, 9.0)
            return lambda: cypr(x, z_od_v(zn, v), f, h, a)
        h = rnd.uniform(18.0, 26.0)
        return lambda: suche(x, z_od_v(zn, v), f, h)

    def dalej(x, v):
        f = f_mgly(v)
        los = rnd.random()
        if los < 0.55:
            a = rnd.uniform(26.0, 38.0)
            return lambda: wierzba(x, z_od_v(zn, v), f, a)
        if los < 0.82:
            h, a = rnd.uniform(24.0, 34.0), rnd.uniform(8.0, 11.0)
            return lambda: cypr(x, z_od_v(zn, v), f, h, a)
        h = rnd.uniform(22.0, 32.0)
        return lambda: suche(x, z_od_v(zn, v), f, h)

    def woda(x, v):
        f = f_mgly(v)
        dl, sz = rnd.uniform(24.0, 60.0) * (1.0 + v / 400.0), rnd.uniform(12.0, 28.0) * (1.0 + v / 400.0)
        return lambda: rozlewisko(x, z_od_v(zn, v), f, dl, sz)

    with s.grupa("%s/Blisko" % B.strona):
        st["rozlewiska blisko"] = rzedy(B, rnd, zn, [(98.0, 104.0)], (34.0, 52.0), woda)
        st["rząd 1"] = rzedy(B, rnd, zn, [(91.0, 95.0)], (9.0, 13.0), rzad1)
        st["gęstwina"] = gestwina(B, rnd, zn, P, h=(12.0, 18.0))
        st["korony blisko"] = rzedy(B, rnd, zn, [(118.0, 126.0), (140.0, 152.0)], (14.0, 19.0), blisko)
    with s.grupa("%s/Dalej" % B.strona):
        st["rozlewiska dalej"] = rzedy(B, rnd, zn, [(170.0, 200.0), (240.0, 290.0)], (55.0, 85.0), woda)
        st["korony dalej"] = rzedy(B, rnd, zn, [(176.0, 192.0), (218.0, 236.0), (262.0, 282.0), (306.0, 326.0)],
                                   (21.0, 29.0), dalej)
    with s.grupa("%s/Horyzont" % B.strona):
        st["horyzont"] = horyzont(B, rnd, zn, P, gory_h=(40.0, 80.0), gory_a=(140.0, 210.0), wzg_h=(12.0, 22.0))
    return st


def dzungla(B, rnd, zn, P, koniec=False):
    s = B.s
    st = {}

    def palma(x, z, f, h):
        """Palma: przechylony pień i dwa skrzyżowane, opadające liście. Części: 3."""
        rz = rnd.choice((-1, 1)) * rnd.uniform(4, 11)
        ry = rnd.uniform(0, 180)
        with s.uklad(pos=(x, 0.0, z), obrot=(0, ry, 0)):
            s.blok("Daleka palma", (math.sin(math.radians(-rz)) * h / 2.0, h / 2.0, 0), (1.4, h, 1.4), mgla(P["pien"], f),
                   rot=(0, 0, rz))
            top = (math.sin(math.radians(-rz)) * h, h, 0)
            kol = mgla(rnd.choice(P["palma_lisc"]), f)
            for k in (0, 90):
                s.blok("Daleki liść palmy", top, (15.0, 0.7, 4.0), kol, rot=(rnd.uniform(-10, 10), k + rnd.uniform(-15, 15), 0))

    def parasol(x, z, f, h, a):
        """Drzewo-parasol wystające nad dżunglę: wysoki pień i płaska, szeroka korona. Części: 2."""
        s.blok("Daleki pień", (x, h / 2.0, z), (2.2, h, 2.2), mgla(P["pien"], f), rot=(0, rnd.uniform(0, 90), 0))
        s.blok("Daleka korona", (x, h + 2.5, z), (a, 5.0, a * rnd.uniform(0.8, 1.0)), mgla(rnd.choice(P["korony"]), f),
               rot=(rnd.uniform(-5, 5), rnd.uniform(0, 90), rnd.uniform(-5, 5)))

    def piramida(x, z, f, a, h):
        """Ruina piramidy schodkowej: cztery stopnie i świątynka na szczycie. Części: 5."""
        ry = rnd.uniform(-10, 10)
        with s.uklad(pos=(x, 0.0, z), obrot=(0, ry, 0)):
            y, k = 0.0, 1.0
            for j in range(4):
                hh = h * 0.21
                s.blok("Daleka piramida", (0, y + hh / 2.0, 0), (a * k, hh, a * k), mgla(P["kamien"][j % 2], f))
                y += hh
                k -= 0.2
            s.blok("Daleka świątynia", (0, y + h * 0.08, 0), (a * 0.18, h * 0.16, a * 0.18), mgla(P["kamien"][2], f))

    def rzad1(x, v):
        f = f_mgly(v)
        if rnd.random() < 0.42:
            h = rnd.uniform(14.0, 22.0)
            return lambda: palma(x, z_od_v(zn, v + 9.0), f, h)
        return lambda: drzewo(s, rnd, x, z_od_v(zn, v + 4.0), f, P, h=rnd.uniform(8.0, 12.0), a=rnd.uniform(11.0, 15.0))

    def blisko(x, v):
        f = f_mgly(v)
        los = rnd.random()
        if los < 0.15:
            h, a = rnd.uniform(28.0, 38.0), rnd.uniform(22.0, 30.0)
            return lambda: parasol(x, z_od_v(zn, v), f, h, a)
        if los < 0.27:
            h = rnd.uniform(24.0, 32.0)
            return lambda: palma(x, z_od_v(zn, v), f, h)
        a = rnd.uniform(16.0, 24.0)
        return lambda: korona(s, rnd, x, a * 0.5 + rnd.uniform(4.0, 12.0), z_od_v(zn, v), a, mgla(rnd.choice(P["korony"]), f))

    def dalej(x, v):
        f = f_mgly(v)
        if rnd.random() < 0.16:
            h, a = rnd.uniform(40.0, 52.0), rnd.uniform(28.0, 38.0)
            return lambda: parasol(x, z_od_v(zn, v), f, h, a)
        a = rnd.uniform(28.0, 42.0)
        return lambda: korona(s, rnd, x, a * 0.45 + rnd.uniform(1.0, 9.0), z_od_v(zn, v), a, mgla(rnd.choice(P["korony"]), f))

    with s.grupa("%s/Blisko" % B.strona):
        st["rząd 1"] = rzedy(B, rnd, zn, [(92.0, 96.0)], (12.0, 16.0), rzad1)
        st["gęstwina"] = gestwina(B, rnd, zn, P, h=(16.0, 24.0))
        st["korony blisko"] = rzedy(B, rnd, zn, [(114.0, 122.0), (132.0, 142.0), (150.0, 160.0)], (14.0, 18.0), blisko)
    with s.grupa("%s/Dalej" % B.strona):
        st["korony dalej"] = rzedy(B, rnd, zn, [(178.0, 192.0), (216.0, 232.0), (256.0, 274.0), (298.0, 318.0)],
                                   (24.0, 30.0), dalej)
        n = 0
        for _ in range(2):                                      # ruiny piramid nad koronami
            x = rnd.uniform(B.x0 + 60.0, B.x1 - 60.0)
            v = rnd.uniform(200.0, 300.0)
            a, h = rnd.uniform(46.0, 62.0), rnd.uniform(48.0, 62.0)
            n += B.postaw(lambda x=x, v=v, a=a, h=h: piramida(x, z_od_v(zn, v), f_mgly(v), a, h))
        st["ruiny"] = n
    with s.grupa("%s/Horyzont" % B.strona):
        st["horyzont"] = horyzont(B, rnd, zn, P, gory_h=(110.0, 170.0), gory_a=(90.0, 140.0), turnie=True)
    return st


def koniec_dzungli(B, rnd, P, x0, x1):
    """Za końcem Dżungli (X x0…x1, rezerwacja Pustyni): po bokach dżungla rzednie w wydmy i stoliwa."""
    s = B.s
    st = {}
    for zn, strona in STRONY:
        with s.grupa("Koniec/%s" % strona):
            n = 0
            x = x0 + rnd.uniform(2.0, 10.0)
            while x < x1 - 10.0:                                  # rzednące korony
                t = (x - x0) / (x1 - x0)
                for v0, v1 in ((112.0, 150.0), (200.0, 300.0)):
                    if rnd.random() < 0.9 - t * 1.1:
                        v = rnd.uniform(v0, v1)
                        a = rnd.uniform(18.0, 30.0)
                        n += B.postaw(lambda x=x, v=v, a=a: korona(s, rnd, x, a * 0.5 + rnd.uniform(2.0, 9.0), z_od_v(zn, v), a,
                                                                   mgla(rnd.choice(P["korony"]), f_mgly(v))), x_min=x0, x_max=x1)
                x += rnd.uniform(18.0, 26.0)
            x = x0 + rnd.uniform(80.0, 120.0)
            while x < x1 - 20.0:                                  # wydmy (dwa kliny) i stoliwa (blok + płaski wierzch)
                v = rnd.uniform(120.0, 420.0)
                f = f_mgly(v)
                if rnd.random() < 0.65:
                    dl, h, sz = rnd.uniform(40.0, 80.0), rnd.uniform(8.0, 16.0), rnd.uniform(24.0, 40.0)

                    def bud(x=x, v=v, f=f, dl=dl, h=h, sz=sz):
                        with s.uklad(pos=(x, 0.0, z_od_v(zn, v)), obrot=(0, rnd.uniform(-25, 25), 0)):
                            kol = mgla(P["piasek"], f + 0.04)
                            s.klin("Daleka wydma", (0, h / 2.0, -sz * 0.3), (dl, h, sz * 0.6), kol)
                            s.klin("Daleka wydma", (0, h / 2.0, sz * 0.2), (dl, h, sz * 0.4), mgla(P["ochra"][1], f + 0.04),
                                   rot=(0, 180, 0))
                else:
                    a, h = rnd.uniform(30.0, 55.0), rnd.uniform(18.0, 34.0)

                    def bud(x=x, v=v, f=f, a=a, h=h):
                        with s.uklad(pos=(x, 0.0, z_od_v(zn, v)), obrot=(0, rnd.uniform(0, 90), 0)):
                            s.blok("Dalekie stoliwo", (0, h / 2.0, 0), (a, h, a * 0.7), mgla(P["ochra"][0], f))
                            s.blok("Dalekie stoliwo", (0, h + 1.0, 0), (a * 1.08, 2.0, a * 0.76), mgla(P["ochra"][1], f))
                n += B.postaw(bud, x_min=x0, x_max=x1)
                x += rnd.uniform(35.0, 60.0)
            x = x0 + rnd.uniform(40.0, 90.0)
            while x < x1:                                          # góry na horyzoncie
                v = rnd.uniform(540.0, 620.0)
                a, h = rnd.uniform(110.0, 160.0), rnd.uniform(90.0, 140.0)
                kol = rnd.choice(P["gory"])
                n += B.postaw(lambda x=x, v=v, a=a, h=h, kol=kol: ostroslup(
                    s, "Daleka góra", x, 0.0, z_od_v(zn, v), a, h, mgla(kol, 0.34), ry=rnd.uniform(-15, 15)),
                    x_min=x0, x_max=x1)
                x += rnd.uniform(120.0, 160.0)
        st["koniec " + strona] = n
    return st


BIOMY = {"las": las, "bagno": bagno, "dzungla": dzungla}


def ziemia(B, ziemia_jest, P, x0, x1, grupa="Ziemia", y=(0.0, 0.1), kolory=None, v_od=V_PLYTY):
    """Płyty ziemi |v| v_od…V_MAX w X x0…x1 tam, gdzie nie leży już ziemia (miasteczko, płyty krain)."""
    s = B.s
    blisko, daleko = kolory or P.get("ziemia_kolory") or (mgla(P["ziemia"], 0.05), mgla(P["ziemia"], 0.22))
    n = 0
    with s.grupa(grupa):
        for zn, _ in STRONY:
            for va, vb, kol in ((v_od, V_BLISKO, blisko), (V_BLISKO, V_MAX, daleko)):
                za, zb = sorted((z_od_v(zn, va), z_od_v(zn, vb)))
                for r in odejmij([(x0, x1, za, zb)], ziemia_jest):
                    s.blok("Daleka ziemia", ((r[0] + r[1]) / 2.0, (y[0] + y[1]) / 2.0, (r[2] + r[3]) / 2.0),
                           (r[1] - r[0], y[1] - y[0], r[3] - r[2]), kol)
                    n += 1
    return n


def buduj(K, krainy, przesz, ziemia_jest):
    """Scena tła jednej krainy i raport {grupa/warstwa: liczba rzeczy}."""
    x0, x1 = krainy[K["id"]]
    P = PALETY[K["id"]]
    rnd = random.Random(K["ziarno"])
    B = Budowa(K, x0, x1, przesz, rezerwacja(krainy))
    raport = {}
    with B.s.cechy(kolizja=False, cien=False):
        raport["ziemia (płyty)"] = ziemia(B, ziemia_jest, P, x0, x1)
        for zn, strona in STRONY:
            B.strona = strona
            for k, v in BIOMY[K["id"]](B, rnd, zn, P).items():
                raport["%s %s" % (strona, k)] = v
        if K["id"] == "dzungla" and x1 < KONIEC_X:
            # ziemia za końcem: w linii pasa piasek (0,4 niżej — nad niewidzialną podłogą za bramą), po bokach jak w Dżungli
            pias = (mgla(P["piasek"], 0.05), mgla(P["piasek"], 0.22))
            with B.s.grupa("Koniec/Ziemia"):
                za, zb = REZERWACJA[2], REZERWACJA[3]
                for r, kol in (((x1, KONIEC_X, za, zb), pias[0]),):
                    B.s.blok("Daleka ziemia", ((r[0] + r[1]) / 2.0, sum(Y_KONIEC) / 2.0, (r[2] + r[3]) / 2.0),
                             (r[1] - r[0], Y_KONIEC[1] - Y_KONIEC[0], r[3] - r[2]), kol)
            raport["Koniec ziemia"] = 1 + ziemia(B, ziemia_jest, P, x1, KONIEC_X, grupa="Koniec/Ziemia", kolory=pias, v_od=90.0)
            raport.update(koniec_dzungli(B, rnd, P, x1, KONIEC_X))
    return B, raport


def segmentuj(s, dl=128.0):
    """Grupy Blisko/Dalej dzielone na odcinki O_nn co `dl` st wzdłuż X (Model = jednostka StreamingMesh)."""
    nowe = []
    for c in s.czesci:
        g = s.grupy[c[1]]
        if g.endswith("/Blisko") or g.endswith("/Dalej"):
            g = "%s/O_%02d" % (g, int((c[2] - 1000.0) // dl))
        nowe.append(g)
    grupy = sorted(set(nowe))
    for c, g in zip(s.czesci, nowe):
        c[1] = grupy.index(g)
    s.grupy = grupy


def wszystko():
    """{kraina: (json, raport, odrzucone)} — wynik deterministyczny."""
    krainy, przesz, ziemia_jest = kontekst()
    wynik = {}
    for K in KRAINY:
        B, raport = buduj(K, krainy, przesz, ziemia_jest)
        segmentuj(B.s)
        d = B.s.json()
        d["opis"] = ("Dalekie tło krainy %s (swiat/biomy/dalekie_tlo.py) — generowane, nie edytować ręcznie; "
                     "odcinek X %.1f–%.1f" % (K["id"], krainy[K["id"]][0], krainy[K["id"]][1]))
        wynik[K["id"]] = (d, raport, B.odrzucone)
    return wynik, krainy


def tekst(d):
    return json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n"


def plik(kid):
    return os.path.join(WYJ, kid + ".json")


# ============================================================================================ kontrola
def kontrola(wynik, krainy):
    """Lista błędów (pusta = dobrze)."""
    bledy = []
    _, przesz, ziemia_jest = kontekst()
    for K in KRAINY:
        d = wynik[K["id"]][0]
        cz = d["czesci"]
        x0, x1 = krainy[K["id"]]
        if not os.path.isfile(plik(K["id"])):
            bledy.append("%s: brak pliku %s" % (K["id"], os.path.relpath(plik(K["id"]), REPO)))
        else:
            with open(plik(K["id"]), encoding="utf-8") as f:
                if f.read() != tekst(d):
                    bledy.append("%s: plik nieaktualny — python -B swiat/biomy/dalekie_tlo.py" % K["id"])
        if len(cz) > LIMIT:
            bledy.append("%s: %d części > limit %d" % (K["id"], len(cz), LIMIT))
        if any(not g.startswith("Workspace/%s/" % K["kontener"]) for g in d["grupy"]):
            bledy.append("%s: grupa spoza kontenera %s" % (K["id"], K["kontener"]))
        x_max = KONIEC_X if K["id"] == "dzungla" else x1
        for c in cz:
            g = d["grupy"][c[1]]
            opis = "%s: %s „%s” (%.0f, %.0f, %.0f)" % (K["id"], g.split("/", 2)[-1], c[14], c[2], c[3], c[4])
            if len(c) < 16 or c[15] != 3:
                bledy.append("z kolizją albo cieniem: " + opis)
            if c[13] != 0.0 or d["materialy"][c[12]] != "SmoothPlastic":
                bledy.append("przezroczystość albo materiał inny niż SmoothPlastic: " + opis)
            b = aabb(c)
            if b[0] < x0 - TOL or b[1] > x_max + TOL:
                bledy.append("poza odcinkiem X krainy: " + opis)
            plyta = c[14] == "Daleka ziemia"
            koniec = "/Koniec/" in g
            if not plyta and b[4] < OS_Z + V_TLA and b[5] > OS_Z - V_TLA:
                bledy.append("w pasie krainy (|v| < %.0f): " % V_TLA + opis)
            if not (plyta and koniec) and zachodzi(b, rezerwacja(krainy)):
                bledy.append("w rezerwacji dalszych krain: " + opis)
            if plyta:
                for z in ziemia_jest:
                    if zachodzi((b[0], b[1], 0, 1, b[4], b[5]), (z[0], z[1], 0, 1, z[2], z[3])):
                        bledy.append("płyta ziemi na cudzej ziemi: " + opis)
                        break
            kto = przesz.kolizja(b)
            if kto:
                bledy.append("zachodzi na [%s]: %s" % (kto, opis))
        uwagi = []
        sc = Scena("Workspace/" + K["kontener"])
        sc.czesci, sc.grupy = cz, d["grupy"]
        uwagi = [u for u in sc.sprawdz(min_y=-2.0) if not u.startswith("migotanie")]
        bledy += ["%s: %s" % (K["id"], u) for u in uwagi]
    # tła krain nie nachodzą na siebie (ziemia) i stykają się bez przerwy
    for a, b in zip(KRAINY, KRAINY[1:]):
        if abs(krainy[a["id"]][1] - krainy[b["id"]][0]) > 0.05:
            bledy.append("odcinki X krain %s i %s nie stykają się (%.2f ≠ %.2f)" % (a["id"], b["id"], krainy[a["id"]][1],
                                                                                    krainy[b["id"]][0]))
    return bledy


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Dalekie tło krain (Las, Bagno, Dżungla)")
    ap.add_argument("--sprawdz", action="store_true", help="tylko kontrola (kod 1 = błąd), bez zapisu")
    a = ap.parse_args()
    wynik, krainy = wszystko()
    if not a.sprawdz:
        os.makedirs(WYJ, exist_ok=True)
        for kid, (d, _, _) in wynik.items():
            with open(plik(kid), "w", encoding="utf-8", newline="\n") as f:
                f.write(tekst(d))
    for kid, (d, raport, odrz) in wynik.items():
        print("%s (%s, X %.1f–%.1f): %d części, %d grup" % (kid, d["grupy"][0].split("/")[1], krainy[kid][0], krainy[kid][1],
                                                          len(d["czesci"]), len(d["grupy"])))
        print("   rzeczy: " + ", ".join("%s %d" % kv for kv in raport.items()))
        if odrz:
            print("   odrzucone (zachodziłyby): " + ", ".join("%s %d" % kv for kv in sorted(odrz.items())))
    bledy = kontrola(wynik, krainy)
    for b in bledy[:40]:
        print("BŁĄD: " + b)
    if len(bledy) > 40:
        print("… i jeszcze %d błędów" % (len(bledy) - 40))
    print("kontrola: %s" % ("0 błędów" if not bledy else "%d błędów" % len(bledy)))
    return 1 if bledy else 0


if __name__ == "__main__":
    sys.exit(main())
