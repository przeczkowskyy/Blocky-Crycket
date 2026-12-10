#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PODGLĄD: pierwszy odcinek lasu w stylu Candy Sky (jak jasne miasteczko i sala wyboru). Status: propozycja.

Paweł 10.12.2026: „zróbmy na razie część tego lasu. Pierwszą, żeby widzieć w ogóle potencjał […] jak by to mogło
wyglądać” — więcej drobiazgów jak w miasteczku, „żeby nie było takie gołe”, bez ciemnych obwódek, styl Candy Sky.

To KOPIA odcinka gry (swiat/las_pas/krotki/czesci.json, mapa Karola — bez zmian) od wejścia z miasteczka do pierwszej
polany walki, postawiona obok gry w osobnym kontenerze Workspace/LasPasJasnyPodglad (Z −1300 studów od mapy). Gra jej
nie używa; skrypt obrysu krain (ObrysKlockowClient) jej nie dotyka, więc ciemnych ramek nie ma.

Co robi z kopią:
  - kolory: mapa i reguła „auto” stylu jasnego miasteczka (swiat/miasteczko_bazar/styl_jasny.json, styl_jasny.auto)
    — jaśniej, trochę żywiej, zieleń w stronę trawy sali, tusz brązowy 6B4220 zamiast prawie czarnego;
  - korony drzew i krzaki z klocków → kule (jak „na_kule” w miasteczku i drzewa tła za miasteczkiem);
  - drobiazgi: latarnie przy ścieżce, chorągiewki na bramie, grzyby w kropki, kępy kwiatów, krzaki z owocami,
    donice z kwiatami i drogowskaz; żywopłot z kul zamyka odcinek.

    python -B swiat/las_jasny/generuj.py                 # → czesci.json (+ raport liczby części)
    python tools/studio_buduj.py swiat/las_jasny/czesci.json          # buduje podgląd w Studio
    python tools/studio_buduj.py swiat/las_jasny/czesci.json --usun   # usuwa podgląd
"""
import json
import math
import os
import random
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, os.path.join(REPO, "swiat", "miasteczko_bazar"))
import styl_jasny  # noqa: E402  (funkcja auto i paleta stylu jasnego miasteczka)
sys.path.insert(0, TU)
import detale  # noqa: E402  (kreski desek i kory, most z poręczami, kamyki)

ZRODLO = os.path.join(REPO, "swiat", "las_pas", "krotki", "czesci.json")
WYJ = os.path.join(TU, "czesci.json")
STARY, NOWY = "Workspace/LasPas", "Workspace/LasPasJasnyPodglad"
X0, X1 = 1066.0, 1282.0          # odcinek: wejście z miasteczka → pierwsza polana walki (m1, x 1227–1265)
DZ = -1300.0                     # przesunięcie podglądu (wolne miejsce, sprawdzone w Studio 10.12)
Z_SR = -700.0                    # oś pasa w grze
POLE = 30.0                      # pół szerokości pola gry, w którym stawiamy drobiazgi
TUSZ = "6B4220"
NEON = 1                         # indeks materiału Neon w „materialy”

# części, które zostają kanciaste (bramy, płoty, kamienie, mostek…); korony i krzaki → kule
NA_KULE = ("Korona", "Krzak", "Czapa")
WYSOKIE = ("Kulisa korona",)    # wysokie korony kulis → dwie kule jedna nad drugą


def kolor(stary, K, A):
    mapa = {k.upper(): v.upper() for k, v in K.get("kolory", {}).items()}
    s = stary.upper()
    if s in mapa:
        return mapa[s]
    if s in {x.upper() for x in K.get("paleta", [])}:
        return s
    return styl_jasny.auto(s, A)


def wczytaj():
    with open(ZRODLO, encoding="utf-8") as f:
        return json.load(f)


def przytnij(c):
    """Duże płyty (grunt) przycięte do odcinka; zwraca None, gdy część jest poza odcinkiem."""
    x, sx = c[2], c[8]
    obrot = abs(c[6]) % math.pi
    if sx > 60 and obrot < 0.01 and abs(c[5]) < 0.01 and abs(c[7]) < 0.01:
        a, b = max(x - sx / 2, X0), min(x + sx / 2, X1 + 4)
        if b <= a:
            return None
        c = list(c)
        c[2], c[8] = (a + b) / 2, b - a
        return c
    return c if X0 - 6 <= x <= X1 else None


def zbuduj():
    d = wczytaj()
    K = styl_jasny.wczytaj()
    A = K.get("auto", {})
    G = d["grupy"]
    grupy = [g.replace(STARY, NOWY, 1) for g in G]
    czesci = []
    for c in d["czesci"]:
        c = przytnij(c)
        if c is None:
            continue
        c = list(c)
        c[4] += DZ
        nazwa = c[14]
        if c[12] != NEON:
            c[11] = kolor(c[11], K, A)
        if "tusz" in nazwa and c[0] == 0 and max(c[8], c[10]) > 1.5:
            c[11] = "A8702F"         # podstawy pni („Pień tusz”): ciepły brąz zamiast ciemnej plamy pod drzewem
        if c[0] == 0 and nazwa.startswith(WYSOKIE) and c[9] > 1.4 * max(c[8], c[10]):
            sr = round((c[8] + c[10]) / 2 * 1.15, 3)
            for dy in (-c[9] / 4, c[9] / 4):
                k = list(c)
                k[0], k[3] = 1, c[3] + dy
                k[5] = k[6] = k[7] = 0.0
                k[8] = k[9] = k[10] = sr if dy < 0 else round(sr * 0.85, 3)
                czesci.append(k)
            continue
        if c[0] == 0 and nazwa.startswith(NA_KULE + WYSOKIE):
            sr = max((c[8] + c[10]) / 2, c[9]) * (0.95 if nazwa.startswith("Korona") else 1.05)
            c[0] = 1
            c[5] = c[6] = c[7] = 0.0
            c[8] = c[9] = c[10] = round(sr, 3)
        czesci.append(c)
    return d, grupy, czesci


# ---------------------------------------------------------------- drobiazgi
class Plan:
    def __init__(self, grupy, czesci):
        self.grupy, self.czesci = grupy, czesci
        self.zajete = []          # prostokąty XZ (x0, z0, x1, z1) przeszkód
        self.sciezka = []         # środki części ścieżki (x, z, pół szerokości)
        for c in czesci:
            g = grupy[c[1]]
            if "/Sciezka" in g:
                self.sciezka.append((c[2], c[4], max(c[8], c[10]) / 2))
                continue
            if "/Teren" in g or c[3] - c[9] / 2 > 8 or c[13] >= 0.9:   # wysoko albo niewidzialne ściany
                continue
            ry = abs(c[6]) % math.pi
            if ry < 0.05 or abs(ry - math.pi) < 0.05:
                hx, hz = c[8] / 2, c[10] / 2
            elif abs(ry - math.pi / 2) < 0.05:
                hx, hz = c[10] / 2, c[8] / 2
            else:
                hx = hz = max(c[8], c[10]) / 2
            self.zajete.append((c[2] - hx, c[4] - hz, c[2] + hx, c[4] + hz))

    def grupa(self, nazwa):
        g = NOWY + "/Candy/" + nazwa
        if g not in self.grupy:
            self.grupy.append(g)
        return self.grupy.index(g)

    def z_sciezki(self, x):
        najb = min(self.sciezka, key=lambda s: abs(s[0] - x))
        return najb[1]

    def wolne(self, x, z, r, od_sciezki=3.0):
        if not (X0 + 4 < x < X1 - 3) or abs(z - (Z_SR + DZ)) > POLE:
            return False
        if abs(z - self.z_sciezki(x)) < od_sciezki + r:
            return False
        for (a, b, c, e) in self.zajete:
            if a - r < x < c + r and b - r < z < e + r:
                return False
        return True

    def wolne_detal(self, x, z, r):
        for (a, b, c, e) in self.zajete:
            if a - r < x < c + r and b - r < z < e + r:
                return False
        return True

    def zajmij(self, x, z, r):
        self.zajete.append((x - r, z - r, x + r, z + r))

    def dodaj(self, gr, ks, poz, roz, kol, nazwa, obr=(0.0, 0.0, 0.0), mat=0, cechy=3):
        self.czesci.append([ks, gr, round(poz[0], 3), round(poz[1], 3), round(poz[2], 3),
                            round(obr[0], 4), round(obr[1], 4), round(obr[2], 4),
                            round(roz[0], 3), round(roz[1], 3), round(roz[2], 3), kol, mat, 0.0, nazwa, cechy])


# Paweł 10.12 po Play: „strasznie tłoczno… ograniczyć na jakąś liczbę” (było 18 / 46 / 16)
LIMITY = {"grzyb": 7, "kwiaty": 18, "krzak": 6}

KWIATY = ("FF8FC0", "FFD34D", "B48CFF", "FFFFFF", "FF7A5C", "7FD3FF")


def latarnie(P):
    gr = P.grupa("Latarnie")
    strona = 1
    x = X0 + 14
    while x < X1 - 6:
        z = P.z_sciezki(x) + strona * 5.3
        if P.wolne(x, z, 0.8, od_sciezki=4.3):
            P.dodaj(gr, 0, (x, 2.6, z), (0.45, 5.2, 0.45), "B26B22", "Latarnia słup", cechy=2)
            P.dodaj(gr, 0, (x, 5.35, z), (1.3, 0.3, 1.3), TUSZ, "Latarnia daszek", cechy=3)
            P.dodaj(gr, 0, (x, 4.6, z), (0.9, 1.1, 0.9), "FFE58A", "Latarnia światło", mat=NEON, cechy=3)
            P.dodaj(gr, 0, (x, 4.0, z), (1.1, 0.2, 1.1), TUSZ, "Latarnia podstawa", cechy=3)
            P.zajmij(x, z, 1.0)
            strona = -strona
        x += 15


def choragiewki(P):
    """Sznur z chorągiewkami między pniami bramy (BramaPniakow) i drugi przy polanie walki."""
    gr = P.grupa("Choragiewki")
    for (x, z0, z1, y) in ((1158.0, Z_SR + DZ - 9, Z_SR + DZ + 9, 7.5), (1222.0, Z_SR + DZ - 14, Z_SR + DZ + 14, 8.5)):
        dl = z1 - z0
        P.dodaj(gr, 0, (x, y, (z0 + z1) / 2), (0.12, 0.12, dl), "8A5A2B", "Sznurek")
        n = int(dl / 1.6)
        for i in range(n):
            z = z0 + (i + 0.5) * dl / n
            # górna krawędź chorągiewki przy sznurze (po Play Pawła: zwisały po łuku pod prostym sznurem i „lewitowały”)
            P.dodaj(gr, 3, (x, y - 0.5, z), (0.08, 0.9, 0.8), KWIATY[i % len(KWIATY)], "Chorągiewka",
                    obr=(math.pi, 0.0, 0.0))
        for zp in (z0, z1):                              # słupki od ziemi do sznura (bez nich sznur wisiał w powietrzu)
            P.dodaj(gr, 0, (x, (y + 0.4 - 0.3) / 2, zp), (0.5, y + 0.7, 0.5), "B26B22", "Słupek chorągiewek", cechy=2)
            P.dodaj(gr, 1, (x, y + 0.45, zp), (0.65, 0.65, 0.65), "DB9336", "Słupek gałka")


def grzyb(P, gr, x, z, s):
    P.dodaj(gr, 2, (x, 0.55 * s, z), (1.1 * s, 0.55 * s, 0.55 * s), "FFF1D6", "Grzyb nóżka", obr=(0, 0, math.pi / 2))
    P.dodaj(gr, 1, (x, 1.15 * s, z), (1.7 * s,) * 3, "F2564A", "Grzyb kapelusz")
    for k in range(3):
        a = k * 2.1 + x
        P.dodaj(gr, 1, (x + 0.55 * s * math.cos(a), 1.75 * s, z + 0.55 * s * math.sin(a)), (0.32 * s,) * 3, "FFFFFF",
                "Grzyb kropka")


def kepa_kwiatow(P, gr, x, z, rnd):
    P.dodaj(gr, 1, (x, 0.15, z), (1.3, 1.3, 1.3), "6FCB4E", "Kwiaty liście")
    kol = rnd.choice(KWIATY)
    for k in range(4):
        a = k * math.pi / 2 + rnd.random()
        P.dodaj(gr, 1, (x + 0.55 * math.cos(a), 0.75, z + 0.55 * math.sin(a)), (0.55, 0.55, 0.55),
                kol if k % 2 == 0 else "FFF6D0", "Kwiatek")


def krzak_z_owocami(P, gr, x, z, rnd):
    r = rnd.uniform(1.1, 1.5)
    P.dodaj(gr, 1, (x, r * 0.7, z), (2 * r,) * 3, rnd.choice(("6FCB4E", "8ADB5A", "4FB046")), "Krzak okrągły", cechy=2)
    for k in range(3):
        a = rnd.random() * 2 * math.pi
        P.dodaj(gr, 1, (x + 0.85 * r * math.cos(a), r * 0.95, z + 0.85 * r * math.sin(a)), (0.4, 0.4, 0.4),
                rnd.choice(("E23B4E", "FFB43C", "8C5BD8")), "Owoc")


def donice(P):
    gr = P.grupa("Donice")
    zs = Z_SR + DZ
    for (x, z) in ((1098.5, zs - 5.5), (1098.5, zs + 5.5), (1110.0, zs - 5.0), (1110.0, zs + 5.0)):
        if not P.wolne(x, z, 0.9, od_sciezki=2.0):
            continue
        P.dodaj(gr, 2, (x, 0.45, z), (0.9, 1.4, 1.4), "C27F2C", "Donica", obr=(0, 0, math.pi / 2), cechy=2)
        P.dodaj(gr, 2, (x, 0.95, z), (0.15, 1.55, 1.55), "B26B22", "Donica brzeg", obr=(0, 0, math.pi / 2))
        for k, kol in enumerate(("FF8FC0", "FFD34D", "FFFFFF")):
            a = k * 2.1
            P.dodaj(gr, 1, (x + 0.35 * math.cos(a), 1.35, z + 0.35 * math.sin(a)), (0.6, 0.6, 0.6), kol, "Kwiat donicy")
        P.zajmij(x, z, 1.0)


def drogowskaz(P):
    gr = P.grupa("Drogowskaz")
    x, z = 1114.0, Z_SR + DZ + 7.5
    if not P.wolne(x, z, 1.2, od_sciezki=2.5):
        z = Z_SR + DZ - 7.5
    P.dodaj(gr, 0, (x, 2.2, z), (0.45, 4.4, 0.45), "B26B22", "Drogowskaz słup", cechy=2)
    P.dodaj(gr, 0, (x + 0.9, 3.7, z), (2.2, 0.7, 0.18), "F2C470", "Drogowskaz deska las")
    P.dodaj(gr, 0, (x - 0.9, 3.0, z), (2.2, 0.7, 0.18), "DB9336", "Drogowskaz deska miasto")
    P.dodaj(gr, 1, (x, 4.55, z), (0.6, 0.6, 0.6), "F2564A", "Drogowskaz gałka")
    P.zajmij(x, z, 1.5)


def zywoplot(P):
    """Koniec odcinka: rząd okrągłych krzaków w poprzek pasa (podgląd się tu kończy)."""
    gr = P.grupa("Zywoplot")
    z = Z_SR + DZ - 40
    i = 0
    while z <= Z_SR + DZ + 40:
        r = 2.0 + 0.4 * (i % 3) / 2
        P.dodaj(gr, 1, (X1 + 1.5, r * 0.9, z), (2 * r,) * 3, ("4FB046", "6FCB4E", "8ADB5A")[i % 3], "Żywopłot", cechy=2)
        z += 3.2
        i += 1


def rozsyp(P, rnd):
    gr_g, gr_k, gr_o = P.grupa("Grzyby"), P.grupa("Kwiaty"), P.grupa("Krzaki")
    ile = {"grzyb": 0, "kwiaty": 0, "krzak": 0}
    proby = 0
    while proby < 6000 and (ile["grzyb"] < LIMITY["grzyb"] or ile["kwiaty"] < LIMITY["kwiaty"] or ile["krzak"] < LIMITY["krzak"]):
        proby += 1
        x = rnd.uniform(X0 + 5, X1 - 4)
        z = rnd.uniform(Z_SR + DZ - POLE, Z_SR + DZ + POLE)
        rodzaj = rnd.choice(("grzyb", "kwiaty", "kwiaty", "krzak"))
        r = {"grzyb": 1.1, "kwiaty": 0.9, "krzak": 1.8}[rodzaj]
        limit = LIMITY[rodzaj]
        if ile[rodzaj] >= limit or not P.wolne(x, z, r, od_sciezki=2.0 if rodzaj == "kwiaty" else 3.0):
            continue
        if rodzaj == "grzyb":
            grzyb(P, gr_g, x, z, rnd.uniform(0.8, 1.3))
            if rnd.random() < 0.3:
                grzyb(P, gr_g, x + 1.1, z + 0.6, 0.6)
        elif rodzaj == "kwiaty":
            kepa_kwiatow(P, gr_k, x, z, rnd)
        else:
            krzak_z_owocami(P, gr_o, x, z, rnd)
        P.zajmij(x, z, r)
        ile[rodzaj] += 1
    return ile


def main():
    d, grupy, czesci = zbuduj()
    kopia = len(czesci)
    P = Plan(grupy, czesci)
    rnd = random.Random(1012)
    detale.wszystko(P, X0, X1, Z_SR + DZ, POLE)
    latarnie(P)
    choragiewki(P)
    donice(P)
    drogowskaz(P)
    ile = rozsyp(P, rnd)
    zywoplot(P)
    detale.drewno(P)                 # po drogowskazie i rekwizytach: kreski na drewnie
    kepy = detale.reszta(P, Z_SR + DZ)   # kreski na kamieniach, wodzie, ścieżce, lampionach, grzybach; więcej trawy
    print("dodatkowe kępy trawy: %d" % kepy)
    wynik = {"wersja": 1, "generator": "biblioteka-v2", "grupy": P.grupy, "materialy": d["materialy"],
             "czesci": P.czesci}
    with open(WYJ, "w", encoding="utf-8") as f:
        json.dump(wynik, f, ensure_ascii=False, separators=(",", ":"))
    print("odcinek: %d części z mapy gry, %d drobiazgów (%s), razem %d" % (
        kopia, len(P.czesci) - kopia, ", ".join("%s %d" % kv for kv in ile.items()), len(P.czesci)))


if __name__ == "__main__":
    main()
