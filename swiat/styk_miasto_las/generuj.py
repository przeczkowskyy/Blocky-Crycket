#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Styk miasteczka i Lasu — zielony pas między murem miasta a ścianą lasu (Karol 16.12.2026, D-292).

Karol po swojej grze 16.12: „Przestrzeń między miastem a lasem powinna być zakryta, w jakiś sposób.” oraz „Krzaki spod
drzwi do usunięcia.” Za Bramą Leśną (x ≈ 1059) był pusty korytarz trawy szeroki na ok. 10 studów: między żywopłotem
miasta (x ≈ 1061) a skałami i drzewami ściany lasu (x ≈ 1072), otwarty na oba końce, z dwiema łatami podłoża (grunt
miasta kończy się na x 1066, płyta lasu zaczyna się tam w innym odcieniu). Pod bramą leżały dwie kuliste kępy i trzy
płytki bruku — usunięte z generatora bramy (swiat/miasteczko_bazar/budynki/brama_lesna.py).

Ten pakiet stawia w osobnym kontenerze `Workspace/StykMiastoLas`:
  - jedną płytę trawy w kolorze płyty lasu nad oboma gruntami (łata znika),
  - piaskową ścieżkę od progu bramy do początku ścieżki lasu (ten sam kolor i wysokość co „Ścieżka Przejście”),
  - zieleń w stylu Candy Sky: przy ścieżce niskie kępy (nie zasłaniają Bramy Pniaków), dalej drzewa w trójkątach
    duży–średni–mały, kępy i skały w odcieniach skał ściany lasu, a na obu końcach korytarza duże drzewa-korki.
Kolizja tylko na pniach i dużych skałach (i tak za niewidzialnymi ścianami), drobiazg bez cienia.

    python -B swiat/styk_miasto_las/generuj.py                       # → czesci.json (+ liczba części)
    python tools/studio_buduj.py swiat/styk_miasto_las/czesci.json   # buduje / odbudowuje kontener w Studio
    python tools/studio_buduj.py swiat/styk_miasto_las/czesci.json --usun
"""
import json
import math
import os
import random

TU = os.path.dirname(os.path.abspath(__file__))
WYJ = os.path.join(TU, "czesci.json")
KORZEN = "Workspace/StykMiastoLas"
Z0 = -700.0                         # oś ścieżki (środek Bramy Leśnej i Traktu lasu)
X_ZYWOPLOT = 1061.6                 # zewnętrzna strona żywopłotu miasta
X_LAS = 1072.5                      # pierwsze skały i drzewa ściany lasu
D_ZYWOPLOT = 43.0                   # żywopłot i mur miasta kończą się na |z − Z0| ≈ 43
D_KONIEC = 108.0                    # grunt miasta kończy się na |z − Z0| = 110
LIMIT = 700

BEZ_KOLIZJI, BEZ_CIENIA = 1, 2
PNIE = ("C27F2C", "B26B22", "BF7A30")
KORONY = ("95DE45", "77D435", "9EEB48", "8BDB3F", "A6E85A")
KRZAKI = ("4FB046", "6EC253", "8FD65C", "5CBF4A")
OWOCE = ("DC4A44", "FFB43C", "FF8FB1")
SKALY = ("A5C5E1", "B5C8DC", "9DBBD8")
KWIATY = ("FFE066", "FF9EC7", "B9A6FF", "FFFFFF", "7FD3FF")


class Plik:
    def __init__(self):
        self.grupy, self.czesci = [], []

    def g(self, nazwa):
        sciezka = KORZEN + "/" + nazwa
        if sciezka not in self.grupy:
            self.grupy.append(sciezka)
        return self.grupy.index(sciezka)

    def dodaj(self, ks, grupa, pos, rot, roz, kol, nazwa, cechy=0):
        r3 = lambda v: [round(float(a), 3) for a in v]
        self.czesci.append([ks, grupa, *r3(pos), *[round(float(a), 4) for a in rot], *r3(roz), kol, 0, 0.0, nazwa, cechy])


def drzewo(P, los, gr, x, z, s):
    """Pień z kreską kory i trzy kule korony (spód ciemniejszy, wierzch jasny) — jak drzewa ściany lasu."""
    h = los.uniform(5.2, 6.6) * s
    ry = los.uniform(0, math.pi)
    przechyl = los.uniform(-0.06, 0.06)
    P.dodaj(0, gr, (x, h / 2 - 0.3, z), (0, ry, przechyl), (1.35 * s, h, 1.35 * s), los.choice(PNIE), "Pień")
    P.dodaj(0, gr, (x + 0.69 * s * math.cos(ry), h * 0.45, z - 0.69 * s * math.sin(ry)), (0, ry, przechyl),
            (0.06, h * 0.55, 0.32 * s), "7D4B18", "Kora kreska", BEZ_KOLIZJI | BEZ_CIENIA)
    a = los.uniform(0, 2 * math.pi)
    P.dodaj(1, gr, (x, h + 1.0 * s, z), (0, 0, 0), (6.6 * s,) * 3, "77D435", "Korona spód", BEZ_KOLIZJI)
    P.dodaj(1, gr, (x + 1.0 * s * math.cos(a), h + 3.3 * s, z + 1.0 * s * math.sin(a)), (0, 0, 0), (5.4 * s,) * 3,
            los.choice(KORONY), "Korona", BEZ_KOLIZJI)
    P.dodaj(1, gr, (x - 0.8 * s * math.cos(a), h + 5.0 * s, z - 0.8 * s * math.sin(a)), (0, 0, 0), (3.6 * s,) * 3,
            los.choice(KORONY[2:]), "Korona wierzch", BEZ_KOLIZJI)


def kepa(P, los, gr, x, z, s, owoce=False):
    """Kępa z trzech kul (1 : 0,7 : 0,48), wkopana w grunt, w trójkąt — nie w szereg."""
    a = los.uniform(0, 2 * math.pi)
    for i, (k, dx, dz) in enumerate(((1.0, 0, 0), (0.7, 1.55, 0.6), (0.48, -1.2, 1.05))):
        d = 3.1 * s * k
        cx = x + s * (dx * math.cos(a) - dz * math.sin(a))
        cz = z + s * (dx * math.sin(a) + dz * math.cos(a))
        P.dodaj(1, gr, (cx, d * 0.38, cz), (0, 0, 0), (d, d, d), KRZAKI[(i + int(a * 10)) % len(KRZAKI)],
                "Krzak", BEZ_KOLIZJI | (BEZ_CIENIA if s < 0.8 else 0))
    if owoce:
        kol = los.choice(OWOCE)
        for j in range(3):
            b = a + 0.9 + j * 0.8
            r = 1.45 * s
            P.dodaj(1, gr, (x + r * math.cos(b), 1.15 * s + 0.25 * j * s, z + r * math.sin(b)), (0, 0, 0),
                    (0.5, 0.5, 0.5), kol, "Owoc", BEZ_KOLIZJI | BEZ_CIENIA)


def skaly(P, los, gr, x, z, s):
    """Trzy skały duża–średnia–mała w odcieniach skał ściany lasu, z mchem na największej."""
    a = los.uniform(0, 2 * math.pi)
    for i, (k, dx, dz) in enumerate(((1.0, 0, 0), (0.62, 2.4, 0.9), (0.36, -1.7, 1.6))):
        sx, sy, sz = 3.8 * s * k, 2.8 * s * k, 3.2 * s * k
        cx = x + s * (dx * math.cos(a) - dz * math.sin(a))
        cz = z + s * (dx * math.sin(a) + dz * math.cos(a))
        rot = (los.uniform(-0.15, 0.15), los.uniform(0, math.pi), los.uniform(-0.15, 0.15))
        P.dodaj(0, gr, (cx, sy * 0.36, cz), rot, (sx, sy, sz), SKALY[i % len(SKALY)], "Skała",
                0 if i == 0 else (BEZ_KOLIZJI | BEZ_CIENIA))
        if i == 0:
            P.dodaj(0, gr, (cx, sy * 0.36 + sy / 2 - 0.08, cz), (0, rot[1], 0), (sx * 0.62, 0.32, sz * 0.55),
                    "8BDF3B", "Mech", BEZ_KOLIZJI | BEZ_CIENIA)


def kwiatek(P, los, gr, x, z):
    P.dodaj(0, gr, (x, 0.42, z), (0, 0, 0), (0.12, 0.6, 0.12), "6DC652", "Łodyżka", BEZ_KOLIZJI | BEZ_CIENIA)
    P.dodaj(1, gr, (x, 0.78, z), (0, 0, 0), (0.55, 0.55, 0.55), los.choice(KWIATY), "Kwiatek", BEZ_KOLIZJI | BEZ_CIENIA)


def generuj():
    los = random.Random(1612)
    P = Plik()

    # 1. podłoże: jedna płyta w kolorze płyty lasu nad gruntem miasta (góra 0,10) i lasu (0,00)
    g = P.g("Grunt")
    x0, x1 = X_ZYWOPLOT, X_LAS + 1.0
    P.dodaj(0, g, ((x0 + x1) / 2, -0.34, Z0), (0, 0, 0), (x1 - x0, 1.0, 2 * D_ZYWOPLOT), "5FBE49", "Trawa styku",
            BEZ_CIENIA)
    xs = 1055.0                                  # za końcem żywopłotu korytarz otwiera się na zachód
    for strona in (1, -1):
        zc = Z0 + strona * (D_ZYWOPLOT + D_KONIEC) / 2
        P.dodaj(0, g, ((xs + x1) / 2, -0.34, zc), (0, 0, 0), (x1 - xs, 1.0, D_KONIEC - D_ZYWOPLOT), "5FBE49",
                "Trawa styku", BEZ_CIENIA)

    # 2. ścieżka od progu bramy (x 1060,6, góra progu 0,6) do „Ścieżki Przejście” lasu (x 1066,1, góra 0,30)
    g = P.g("Sciezka")
    P.dodaj(0, g, ((1060.5 + 1066.3) / 2, 0.15, Z0), (0, 0, 0), (5.8, 0.3, 8.0), "F0D092", "Ścieżka", BEZ_CIENIA)
    for dx, dz in ((1062.0, -1.8), (1064.4, 2.1), (1063.1, 0.4)):
        P.dodaj(2, g, (dx, 0.31, Z0 + dz), (0, 0, math.pi / 2), (0.02, 0.9, 0.9), "FFE2A4", "Ścieżka plamka",
                BEZ_KOLIZJI | BEZ_CIENIA)

    for strona, nazwa in ((1, "Polnoc"), (-1, "Poludnie")):
        gp = P.g("Przy_sciezce/" + nazwa)
        gk = P.g("Korytarz/" + nazwa)
        gz = P.g("Korki/" + nazwa)
        z = lambda d: Z0 + strona * d

        # 3. przy ścieżce: niskie kępy i kwiaty (kadr na Bramę Pniaków zostaje otwarty)
        kepa(P, los, gp, 1063.9, z(9.6), 0.85, owoce=True)
        kepa(P, los, gp, 1069.4, z(10.4), 0.95)
        for i in range(4):
            kwiatek(P, los, gp, los.uniform(1062.4, 1070.5), z(los.uniform(7.0, 8.2)))

        # 4. korytarz między żywopłotem a lasem: drzewa na przemian bliżej miasta i bliżej lasu
        d, i = 15.5, 0
        while d < D_ZYWOPLOT - 2:
            x = 1064.6 if i % 2 == 0 else 1069.7
            drzewo(P, los, gk, x + los.uniform(-0.5, 0.5), z(d), los.uniform(0.95, 1.12))
            kepa(P, los, gk, (1069.4 if i % 2 == 0 else 1064.2), z(d + los.uniform(-1.0, 1.0)), los.uniform(0.7, 0.95),
                 owoce=(i % 3 == 1))
            d += los.uniform(7.2, 8.4)
            i += 1
        skaly(P, los, gk, 1066.9, z(13.2), 0.8)
        skaly(P, los, gk, 1067.2, z(D_ZYWOPLOT - 4.0), 1.0)

        # 5. za końcem żywopłotu: korytarz szerszy (x 1056–1072) — gęsto drzewa, kępy, skały
        d = D_ZYWOPLOT + 2.5
        rzad = 0
        while d < D_KONIEC:
            koniec = d > 78
            skala = (1.25, 1.45) if koniec else (1.0, 1.2)
            xs_rzad = (1058.4, 1065.2, 1071.0) if rzad % 2 == 0 else (1061.6, 1068.4)
            for x in xs_rzad:
                drzewo(P, los, gz if koniec else gk, x + los.uniform(-0.8, 0.8), z(d + los.uniform(-1.2, 1.2)),
                       los.uniform(*skala))
            kepa(P, los, gz if koniec else gk, los.uniform(1057.5, 1071.0), z(d + 3.6), los.uniform(0.85, 1.15),
                 owoce=(rzad % 2 == 1))
            if rzad % 3 == 1:
                skaly(P, los, gz if koniec else gk, los.uniform(1058.5, 1069.5), z(d + 2.2), los.uniform(1.0, 1.4))
            d += 7.6 if not koniec else 8.6
            rzad += 1

    assert len(P.czesci) <= LIMIT, len(P.czesci)
    return {"wersja": 1, "generator": "biblioteka-v2", "grupy": P.grupy, "materialy": ["SmoothPlastic", "Neon"],
            "czesci": P.czesci}


def main():
    d = generuj()
    with open(WYJ, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    print("czesci.json: %d części, %d grup" % (len(d["czesci"]), len(d["grupy"])))


if __name__ == "__main__":
    main()
