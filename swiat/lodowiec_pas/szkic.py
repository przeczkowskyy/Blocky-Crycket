#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Szkic pasa Lodowca z brył (PROPOZYCJA, tylko do oceny układu — to nie jest generator mapy do gry).

    python -B swiat/lodowiec_pas/szkic.py              # części, kontrola i dwie plansze → podglad/
    python -B swiat/lodowiec_pas/szkic.py --robocze    # małe klatki do folderu tymczasowego
    python -B swiat/lodowiec_pas/szkic.py --kontrola   # bez renderu: liczba części i kontrast palety

Układ: o = studów od wejścia (0…972), v = w poprzek (v < 0 lewa strona idącego). Podział długości jak w Pustyni i Górach.
"""
import argparse
import json
import math
import os
import random
import subprocess
import sys
import tempfile

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, REPO)
from swiat.biblioteka.scena import Scena  # noqa: E402

P = {"lod": "93D2E6", "lod2": "7CC3DE", "lod3": "A9DDEA", "plac": "4F9CC4", "plac_rant": "D4F0F7", "glebia": "1F4A86", "sciana": "5AA9D2", "sciana2": "3D86BC",
     "sciana_ciemna": "2A6199", "szron": "F2F8FB", "rozowy": "F9C9D2", "morena": "4A5072", "morena2": "5B6288", "morena_rant": "A3ABC9", "glaz": "383D5C",
     "glaz2": "565D83", "woda": "27B7CF", "woda_j": "7DE6EC", "pom": "F5821F", "pom2": "C2591B", "drewno": "8A5F3E", "stal": "5A6688", "stal_j": "C8D2E4",
     "wisnia": "D63A4C", "wisnia_j": "F07382", "mech": "6FA544", "mech2": "4C7D35", "mieta": "6FF2C0", "zorza": "FF6FB8", "fiolet": "9A7BFF", "ryba": "F7A53B",
     "ryba2": "FFE0A0", "bazalt": "2B2530", "lawa": "FF6A1A", "kiel": "F4E4C3", "tusz": "1C2140", "morze": "2C6FA6"}
CZAPY = ("lod2", "lod", "lod3", "lod2", "rozowy")            # kulisy: jasny lód, nie biel; różowy = „arbuzowy śnieg”
STREFY = [("Coldpaw Camp", "Obóz Zimna Łapa", 2, 70, "F5821F"), ("Mossball Flats", "Omszała Tafla", 82, 274, "6FA544"),
          ("Aurora Station", "Stacja Zorza", 294, 486, "FF6FB8"), ("Table Rows", "Lodowe Stoły", 502, 694, "565D83"),
          ("Cherry Falls", "Wiśniowy Wodospad", 710, 810, "D63A4C"), ("Mammoth's Rest", "Leże Mamuta", 826, 914, "85503B"),
          ("Gate to the Volcano", "Brama Wulkanu", 914, 972, "FF6A1A")]
PRZEJSCIA = [("Drabina nad szczeliną", 76), ("Mostek", 284), ("Brama seraków", 494), ("Błękitne Gardło (tunel)", 702), ("Most z kry", 818)]
LANDMARKI = [("Balon pogodowy", 40, 27), ("Wielka Ryba w lodzie", 160, -29), ("Talerz radaru", 392, 29), ("Studnia (moulin)", 474, 27), ("Wielki Stół", 604, 28),
             ("Wiśniowy Wodospad", 762, -40), ("Kły-wrota", 838, -20), ("Czarny Kieł", 925, -78)]
ZAGRODY = [(114, -12, "85–87"), (178, 12, "87–89"), (242, -12, "89–91"), (326, 12, "91–93"), (390, -12, "93–95"), (450, 12, "95–97"),
           (537, -12, "97–99"), (598, 12, "99–101"), (660, -12, "101–103")]
OS = [(0, 0), (84, 0), (114, 8), (146, 0), (178, -8), (210, 0), (242, 8), (266, 0), (302, 0), (326, -8), (358, 0), (390, 8), (420, 0), (450, -8), (480, 0),
      (508, 0), (537, 8), (568, 0), (598, -8), (629, 0), (660, 8), (688, 0), (722, 0), (762, 17), (802, 0), (972, 0)]


def os_v(o):
    for (a, va), (b, vb) in zip(OS, OS[1:]):
        if a <= o <= b:
            t = (o - a) / float(b - a)
            return va + (vb - va) * (3 * t * t - 2 * t ** 3)
    return 0.0


def buduj():
    s, r = Scena("Workspace/LodowiecSzkic", paleta=P), random.Random(6)

    def blok_lodu(x, z, w, h, d, kol="sciana", ry=None, y=0.0, prz=4.0, czapa="szron", nazwa="Serak"):
        """Cięty blok lodu z ciemniejszą stopą i jasną czapą."""
        ry = r.uniform(-14, 14) if ry is None else ry
        with s.uklad(pos=(x, y, z), obrot=(r.uniform(-prz, prz), ry, r.uniform(-prz, prz))):
            s.blok(nazwa, (0, h * 0.5 - 0.4, 0), (w, h, d), kol)
            s.blok(nazwa + " stopa", (0, h * 0.14 - 0.4, 0), (w + 0.3, h * 0.28, d + 0.3), "sciana_ciemna")
            if czapa:
                s.blok(nazwa + " czapa", (0, h - 0.4 + min(0.5, h * 0.05), 0), (w * 1.03, min(1.0, h * 0.1), d * 1.03), czapa)

    def grupa_serakow(x, z, w, h, n=3, kol=("sciana", "sciana2")):
        for i in range(n):
            k = (1.0, 0.62, 0.38)[i % 3]
            blok_lodu(x + (0, w * 0.75, -w * 0.7)[i % 3], z + r.uniform(-1, 1) * w * 0.3, w * (0.75 + 0.35 * k), h * k, w * 0.8, kol[i % len(kol)])

    def flaga(x, z, h=5.0):
        s.walec("Tyczka", (x, h / 2, z), 0.13, h, "drewno")
        s.klin("Chorągiewka", (x + 0.95, h - 0.6, z), (0.14, 1.1, 1.8), "pom", rot=(0, 90, 0))

    def ostroslup(nazwa, x, y, z, a, b, h, kol):
        s.ostroslup(nazwa, (x, y, z), a, b, h, kol)

    # ------------------------------------------------------------------ grunt
    with s.grupa("Teren"):
        for i in range(16):
            o0, o1 = i * 61.0, (i + 1) * 61.0
            s.blok("Lód", ((o0 + o1) / 2, -2.0, 0), (o1 - o0, 4.0, 72), ("lod", "lod3", "lod", "lod2")[i % 4])
        for i in range(70):                                                   # płaskie tafle innego odcienia; różowy śnieg tylko łatami
            o, v = r.uniform(90, 900), r.uniform(-33, 33)
            s.blok("Tafla", (o, 0.03 + 0.012 * (i % 6), v), (r.uniform(6, 15), 0.1, r.uniform(4, 9)), r.choice(("lod2", "lod3", "lod2", "rozowy")), rot=(0, r.uniform(0, 180), 0))
        for o, w in ((76, 8.5), (818, 9.0)):                                    # szczeliny w poprzek
            s.blok("Szczelina", (o, 0.06, 0), (w, 0.3, 74), "glebia")
            for k in range(12):
                for zn in (-1, 1):
                    s.blok("Brzeg szczeliny", (o + zn * (w / 2 + 0.4), 0.3, -35 + 6.4 * k), (1.5, 0.8, 5.8), "szron", rot=(0, r.uniform(-9, 9), 0))
        for i in range(26):                                                   # szczeliny podłużne po bokach (bez wejścia w ścieżkę)
            o, zn = 90 + i * 24.0 + r.uniform(-5, 5), r.choice((-1, 1))
            if 690 < o < 830:
                continue
            s.blok("Rysa", (o, 0.12, zn * r.uniform(30, 35)), (r.uniform(9, 17), 0.12, 0.9), "glebia", rot=(0, r.uniform(-16, 16), 0))
    with s.grupa("Morena"):                                                    # ścieżka: ciemna morena środkowa z jasnym rantem
        o = 0.0
        while o < 914:
            v0, v1 = os_v(o), os_v(o + 6)
            ry = -math.degrees(math.atan2(v1 - v0, 6))
            if not (71 < o < 78 or 812 < o < 822):
                s.blok("Rant", (o + 3, 0.2, (v0 + v1) / 2), (7.2, 0.4, 11.6), "morena_rant", rot=(0, ry, 0))
                s.blok("Morena", (o + 3, 0.27, (v0 + v1) / 2), (7.2, 0.42, 9.4), ("morena", "morena2")[int(o / 6) % 2], rot=(0, ry, 0))
            if int(o) % 24 == 0:
                flaga(o + 3, v0 + (7.2 if int(o) % 48 else -7.2))
            if r.random() < 0.55:
                g = r.uniform(0.8, 1.7)
                s.blok("Kamień", (o, g * 0.3, v0 + r.choice((-1, 1)) * r.uniform(6.2, 7.6)), (g * 1.4, g, g), r.choice(("glaz", "glaz2")), rot=(r.uniform(-15, 15), r.uniform(0, 90), 10))
            o += 6.0
    with s.grupa("Rzeka"):                                                     # turkusowa rzeka: lewa → pod mostkiem → prawa → studnia
        pk = [(88, -31), (130, -25), (210, -28), (262, -26), (278, -14), (284, 0), (290, 14), (312, 27), (380, 21), (440, 26), (474, 27)]
        for (a, va), (b, vb) in zip(pk, pk[1:]):
            n = max(2, int((b - a) / 9))
            for i in range(n):
                t = (i + 0.5) / n
                s.blok("Rzeka brzeg", (a + (b - a) * t, 0.16, va + (vb - va) * t), (math.hypot(b - a, vb - va) / n + 2, 0.3, 7.0), "szron", rot=(0, -math.degrees(math.atan2(vb - va, b - a)), 0))
                s.blok("Rzeka", (a + (b - a) * t, 0.2, va + (vb - va) * t), (math.hypot(b - a, vb - va) / n + 2, 0.34, 5.0), ("woda", "woda_j")[i % 5 == 2], rot=(0, -math.degrees(math.atan2(vb - va, b - a)), 0))
        for i, (R, kol) in enumerate(((9.0, "szron"), (7.6, "woda_j"), (6.0, "woda"), (4.4, "sciana2"), (2.8, "glebia"))):
            s.walec("Studnia", (474, 0.3 + 0.08 * i, 27), R, 0.5, kol)
        for k in range(7):
            s.blok("Mostek", (277.0 + 2.3 * k, 1.0 + 0.5 * math.sin(math.pi * k / 6), 0), (2.1, 0.5, 11), "drewno")
    with s.grupa("Przejscia"):
        for k in range(8):
            s.blok("Drabina deska", (71.4 + 1.3 * k, 0.75, 0), (0.95, 0.3, 9.6), "drewno")
        for zn in (-1, 1):
            s.blok("Drabina", (76, 0.85, zn * 5.0), (12.5, 0.5, 0.5), "pom")
            for i in range(4):                                                 # brama seraków
                blok_lodu(488 + 4.2 * i, zn * (15 + 3 * (i % 2)), 6, 16 + 6 * ((i + 1) % 3), 9, ("sciana", "sciana2")[i % 2], prz=6)
            blok_lodu(494, zn * 29, 15, 13, 14, "sciana2")
        # Błękitne Gardło: tunel 24 st
        for i in range(5):
            x = 691 + 5.6 * i
            for zn in (-1, 1):
                blok_lodu(x, zn * 15.5, 6.2, 19, 9, ("sciana2", "sciana")[i % 2], ry=0, prz=1, czapa=None, nazwa="Gardło")
                blok_lodu(x, zn * 28, 6.2, 24 + 3 * (i % 3), 17, ("sciana", "sciana2")[i % 2], ry=0, prz=1, nazwa="Gardło")
                s.blok("Gardło skos", (x, 19.2, zn * 9.4), (6.2, 4.5, 10), ("sciana", "sciana2")[i % 2], rot=(zn * 32, 0, 0))
            s.blok("Gardło strop", (x, 22.6, 0), (6.2, 4.4, 14), ("sciana2", "sciana")[i % 2])
            s.blok("Gardło śnieg", (x, 25.2, 0), (6.3, 1.0, 16), "szron")
            for z in (-6, -2.5, 3.5):
                s.blok("Sopel", (x, 19.6, z), (0.6, 2.2, 0.6), "plac_rant")
        for k in range(4):                                                      # most z kry
            s.blok("Kra mostu", (813.6 + 3.0 * k, 0.5, (0.6, -0.8, 0.7, 0)[k]), (3.3, 0.8, 12), "szron", rot=(0, (4, -5, 3, -2)[k], 0))
    with s.grupa("Zagrody"):
        for i, (o, v, _) in enumerate(ZAGRODY):
            for R, y, kol in ((16.4, 0.24, "plac_rant"), (15.2, 0.32, "plac")):
                s.blok("Plac", (o, y, v), (R * 1.84, 0.4, R * 0.98), kol)
                s.walec("Plac bok", (o - R * 0.62, y, v), R * 0.62, 0.38, kol)
                s.walec("Plac bok", (o + R * 0.62, y, v), R * 0.62, 0.38, kol)
            for k in range(3):                                                  # słoje lodu na podłodze
                s.blok("Słój", (o - 7 + 7 * k, 0.56, v), (0.7, 0.06, 9), "lod2", rot=(0, 12, 0))
            zn = 1 if v > 0 else -1
            for dx in (-21, 21):
                grupa_serakow(o + dx, v + zn * 12, 3.0, 5.5, 2)
    # ------------------------------------------------------------------ strefy
    with s.grupa("Oboz"):
        for x, z, k in ((22, -20, 1.0), (40, -25, 0.8), (56, -19, 0.9)):         # namioty
            with s.uklad(pos=(x, 0, z), obrot=(0, 20 * k, 0), skala=k):
                ostroslup("Namiot", 0, 0, 0, 10, 10, 7.5, "pom")
                ostroslup("Namiot wejście", 0, 0, 3.6, 3.4, 3.4, 3.6, "tusz")
                s.blok("Namiot śnieg", (0, 0.25, 0), (11.5, 0.5, 11.5), "szron")
        for i, kol in enumerate(("lod3", "sciana", "szron", "sciana2", "lod3")):  # Kamień Powrotu = rdzeń lodowy
            s.walec("Rdzeń lodowy", (12, 1.0 + 1.6 * i, 9), 1.7, 1.6, kol)
        s.walec("Gniazdo jajka", (28, 0.4, 14), 5.2, 0.8, "szron")
        s.walec("Gniazdo jajka", (28, 0.7, 14), 4.0, 0.7, "plac")
        s.blok("Jajko w lodzie", (28, 3.0, 14), (4.4, 4.4, 4.4), "lod3", alfa=0.45)
        s.kula("Jajko", (28, 4.0, 14), 3.6, "fiolet")
        s.walec("Maszt", (40, 9, 27), 0.35, 18, "stal")
        s.belka("Lina balonu", (40, 18, 27), (46, 34, 30), 0.15, "tusz")
        s.kula("Balon pogodowy", (46, 38, 30), 11, "pom")
        s.blok("Balon pas", (46, 38, 30), (11.1, 1.6, 6), "szron")
        for k in range(5):
            s.blok("Skrzynia", (56 + 3 * (k % 3), 1.1 + 2.0 * (k // 3), 24), (2.6, 2.0, 2.6), ("drewno", "pom2")[k % 2], rot=(0, 9 * k, 0))
    with s.grupa("Wielka ryba"):
        with s.uklad(pos=(160, 0, -31), obrot=(0, 5, 0)):
            s.kula("Ryba", (-5.5, 8.6, 0), 9.5, "ryba")
            s.kula("Ryba", (0, 8.8, 0), 11, "ryba")
            s.kula("Ryba", (5.5, 8.6, 0), 8.6, "ryba")
            s.klin("Ryba ogon", (12, 11.2, 0), (1.6, 5.5, 6.5), "pom2", rot=(0, 90, 0))
            s.klin("Ryba ogon", (12, 6.0, 0), (1.6, 5.5, 6.5), "pom2", rot=(180, 90, 0))
            s.klin("Ryba płetwa", (0, 15, 0), (1.4, 3.6, 6), "pom2", rot=(0, 90, 0))
            s.kula("Ryba oko", (-8.6, 10.0, 3.2), 2.8, "szron")
            s.kula("Ryba oko", (-9.0, 10.1, 4.0), 1.5, "tusz")
            s.blok("Blok lodu", (0, 9.0, 0), (31, 18, 13), "lod3", alfa=0.62)
            s.blok("Blok lodu czapa", (0, 18.4, 0), (32, 1.2, 14), "szron")
            s.blok("Blok lodu stopa", (0, 0.6, 0), (33, 1.8, 15), "sciana2")
            for x in (-6, 6):                                                   # wieża wiertnicza nad blokiem
                for z in (-5, 5):
                    s.belka("Wieża", (x, 18, z), (0, 35, 0), 0.8, "pom")
            s.walec("Wiertło", (0, 25, 0), 0.5, 15, "stal")
            s.blok("Wieża szczyt", (0, 35, 0), (3.6, 1.6, 3.6), "stal")
        for o, v, d in ((96, 27, 4), (102, 31, 6), (139, 28, 9), (147, 33, 5), (206, -30, 7), (214, -33, 4), (226, 29, 5), (258, 31, 8)):
            s.kula("Kłąb mchu", (o, d * 0.42, v), d, ("mech", "mech2")[int(d) % 2])
        for k in range(12):                                                    # okrągłe oczka z wodą
            o, v = 100 + 14 * k, (-1) ** k * r.uniform(24, 30)
            s.walec("Oczko", (o, 0.2, v), 1.9, 0.3, "szron")
            s.walec("Oczko", (o, 0.25, v), 1.4, 0.32, "woda")
    with s.grupa("Stacja"):
        with s.uklad(pos=(392, 0, 32), obrot=(0, 0, 0)):                         # talerz radaru zapadnięty w lód
            s.walec("Maszt talerza", (0, 6, 2), 1.4, 14, "stal")
            with s.uklad(pos=(0, 15, -1), obrot=(-58, 14, 0)):
                s.walec("Talerz", (0, 0, 0), 12.5, 1.4, "stal_j")
                s.walec("Talerz środek", (0, 0.5, 0), 10.5, 1.0, "szron")
                s.walec("Talerz oczko", (0, 0.9, 0), 3.4, 0.8, "pom")
                s.walec("Talerz igła", (0, 5, 0), 0.4, 9, "stal")
                s.kula("Talerz światło", (0, 9.8, 0), 2.0, "zorza", "Neon")
        blok_lodu(380, 35, 9, 9, 8)
        blok_lodu(405, 35, 8, 13, 8, "sciana2")
        for x, z in ((322, -28), (340, -31), (430, -29)):                         # moduły stacji na nogach
            for dx in (-3.4, 3.4):
                for dz in (-2.6, 2.6):
                    s.walec("Noga modułu", (x + dx, 2, z + dz), 0.35, 4, "stal")
            s.blok("Moduł", (x, 6.6, z), (11, 5.4, 7.5), "pom")
            s.blok("Moduł pas", (x, 6.6, z), (11.2, 1.3, 7.7), "stal_j")
            s.blok("Moduł dach", (x, 9.6, z), (11.6, 0.8, 8.2), "szron")
            s.blok("Moduł okno", (x, 7.4, z + 3.85), (4, 1.5, 0.3), "mieta", "Neon")
        for k in range(6):
            s.walec("Słup światła", (304 + 34 * k, 2.6, (-1) ** k * 23), 0.4, 5.2, "stal")
            s.kula("Słup światła", (304 + 34 * k, 5.6, (-1) ** k * 23), 1.4, ("mieta", "zorza")[k % 2], "Neon")
    with s.grupa("Stoly"):
        def stol(x, z, h, w, ry=0.0):
            s.walec("Noga stołu", (x, h * 0.42, z), w * 0.17, h * 0.84, "sciana")
            s.walec("Noga stołu", (x, h * 0.1, z), w * 0.27, h * 0.2, "sciana2")
            s.walec("Noga stołu", (x, h * 0.78, z), w * 0.25, h * 0.12, "lod3")
            with s.uklad(pos=(x, h, z), obrot=(r.uniform(-4, 4), ry, r.uniform(-5, 5))):
                s.blok("Stół", (0, 0, 0), (w, w * 0.2, w * 0.72), "glaz")
                s.blok("Stół", (w * 0.05, w * 0.15, 0), (w * 0.78, w * 0.14, w * 0.6), "glaz2", rot=(0, 13, 0))
                s.blok("Stół śnieg", (0, w * 0.235, 0), (w * 0.55, w * 0.05, w * 0.42), "szron", rot=(0, 24, 0))
        stol(604, 29, 21, 25, 10)
        for o, v, h, w in ((516, 27, 8, 9), (556, 29, 11, 11), (571, -27, 7, 8), (586, -31, 12, 13), (622, -28, 9, 10), (636, 30, 7, 8), (648, 25, 10, 9), (681, 28, 12, 12), (521, -31, 11, 11)):
            stol(o, v, h, w, r.uniform(0, 60))
        for k in range(16):
            g = r.uniform(1.5, 3.4)
            s.blok("Głaz", (508 + 11.5 * k, g * 0.35, (-1) ** k * r.uniform(24, 33)), (g * 1.4, g, g * 1.1), r.choice(("glaz", "glaz2")), rot=(12, r.uniform(0, 90), 9))
    with s.grupa("Wisniowy wodospad"):
        for R, y, kol in ((25, 0.22, "szron"), (23.4, 0.3, "woda"), (15, 0.36, "woda_j")):
            s.walec("Jezioro", (760, y, -10), R, 0.4, kol)
        s.walec("Przerębel", (760, 0.45, -8), 6.0, 0.4, "glebia")
        for k in range(12):
            a = 2 * math.pi * k / 12
            s.blok("Kra", (760 + 7.4 * math.cos(a), 0.9, -8 + 7.4 * math.sin(a)), (3.2, 1.3, 2.4), "szron", rot=(0, -math.degrees(a) + 90, 0))
        for i in range(9):                                                      # ściana i czerwone kaskady
            blok_lodu(728 + 8 * i, -41 - 2 * (i % 2), 9, 24 + 5 * ((i * 3) % 4), 9, ("sciana", "sciana2")[i % 2], prz=2)
        for x, w, h in ((757, 4.2, 29), (762.5, 6.4, 33), (768, 3.4, 26)):
            s.blok("Wodospad", (x, h / 2, -35.6), (w, h, 2.2), "wisnia")
            s.blok("Wodospad jasny", (x + 0.5, h / 2, -34.4), (w * 0.35, h, 0.5), "wisnia_j")
        for x, z, R in ((762, -30, 7.5), (756, -25, 5), (768, -24, 4.2)):
            s.walec("Wiśniowa woda", (x, 0.52 + 0.01 * R, z), R, 0.3, "wisnia")
        for i in range(9):
            blok_lodu(724 + 9.5 * i, 36, 8, 9 + 5 * (i % 3), 8, ("sciana2", "sciana")[i % 2])
    with s.grupa("Leze mamuta"):
        for R, y, kol in ((28, 0.2, "szron"), (26.5, 0.3, "plac"), (20.5, 0.36, "lod2"), (19.6, 0.42, "plac"), (13.5, 0.48, "lod2"), (12.6, 0.54, "plac"), (6.5, 0.6, "lod2"), (5.6, 0.66, "plac")):
            s.walec("Krąg słojów", (882, y, 0), R, 0.4, kol)
        for i in range(13):                                                     # amfiteatr z seraków
            a = math.radians(-78 + 13 * i)
            for zn in (-1, 1):
                x, z = 882 + 34 * math.sin(a), zn * 34 * math.cos(a)
                if abs(z) < 13:
                    continue
                blok_lodu(x, z, 7.5, 12 + 7 * ((i * 2 + (zn > 0)) % 4), 7, ("sciana", "sciana2")[i % 2], ry=math.degrees(a) * zn)
        for zn in (-1, 1):                                                      # Kły-wrota: dwa olbrzymie kły nad wejściem
            pk = [(836, 0, zn * 21), (834, 9, zn * 23), (833, 18, zn * 20), (833, 25, zn * 13), (834, 28.5, zn * 5)]
            for i, (a, b) in enumerate(zip(pk, pk[1:])):
                s.belka("Kieł", a, b, 4.6 - 0.9 * i, "kiel", "SmoothPlastic")
            blok_lodu(836, zn * 21, 8, 5, 8, "sciana")
    with s.grupa("Brama"):
        for zn in (-1, 1):
            for i in range(4):
                blok_lodu(938 + 3 * (i % 2), zn * (12 + 7.5 * i), 8, 22 - 2.5 * i, 8, ("sciana", "sciana2")[i % 2], prz=2)
            blok_lodu(939, zn * 9.5, 6, 19, 6, "bazalt", ry=0, prz=0, czapa=None)
            s.blok("Szczelina żaru", (935.8, 9, zn * 9.5), (0.5, 14, 0.8), "lawa", "Neon")
        s.blok("Nadproże", (939, 20.4, 0), (6.5, 4, 25), "bazalt")
        s.blok("Nadproże śnieg", (939, 23, 0), (7.5, 1.4, 27), "szron")
        s.blok("Wrota", (940, 9.2, 0), (2, 18.4, 13.4), "sciana2")
        s.walec("Kłódka", (938.6, 8.6, 0), 2.4, 1.0, "pom", os="x")
        s.blok("Ziemia wulkanu", (962, -0.5, 0), (40, 2, 72), "bazalt")
        for k in range(9):
            s.blok("Żar", (948 + 3.2 * k, 0.6, -30 + 7.4 * k), (5, 0.2, 1.2), "lawa", "Neon", rot=(0, 30 * k, 0))
        for x, z, h in ((962, -24, 26), (966, 22, 34), (956, 31, 18)):
            ostroslup("Komin", x, 0, z, 16, 16, h, "bazalt")
            s.kula("Para", (x, h + 3, z), 7, "szron")
    # ------------------------------------------------------------------ kulisy, każda część krainy inaczej
    with s.grupa("Kulisy"):
        s.blok("Morze", (480, -7, 92), (1040, 2, 90), "morze")
        s.blok("Podnóże", (480, -4, -82), (1000, 6, 76), "sciana2")
        o = -4.0
        while o < 960:
            w = r.uniform(9, 14)
            if o < 290:                                                         # szeroko i nisko po obu stronach
                hl, hp = r.uniform(5, 11), r.uniform(3, 7)
            elif o < 490:                                                       # wysoka ściana po prawej
                hl, hp = r.uniform(7, 13), r.uniform(20, 34)
            elif o < 690:                                                       # wysoka ściana po lewej, z prawej morze gór lodowych
                hl, hp = r.uniform(24, 42), r.uniform(4, 8)
            elif o < 835:                                                       # kanion po obu stronach
                hl, hp = r.uniform(26, 44), r.uniform(18, 30)
            else:                                                              # niżej po lewej: okno na Czarny Kieł
                hl, hp = r.uniform(9, 15), r.uniform(18, 30)
            for zn, h in ((-1, hl), (1, hp)):
                blok_lodu(o + w / 2, zn * (46 + r.uniform(-1, 2)), w + 1.5, h, 13, r.choice(("sciana", "sciana2")), ry=r.uniform(-10, 10), prz=3, czapa=r.choice(CZAPY))
                blok_lodu(o + w / 2 + 4, zn * 59, w + 3, h * r.uniform(1.15, 1.6), 13, r.choice(("sciana2", "sciana")), ry=r.uniform(-12, 12), prz=3, czapa=r.choice(CZAPY))
            o += w
        for k in range(15):                                                     # góry lodowe na morzu
            x, z, w = 20 + 66 * k + r.uniform(-14, 14), r.uniform(82, 128), r.uniform(10, 24)
            blok_lodu(x, z, w, w * r.uniform(0.6, 1.2), w * 0.8, "sciana", y=-6, prz=7, czapa=r.choice(CZAPY))
        for k in range(10):                                                    # dalekie turnie wystające z lodu (nunataki)
            x = 30 + 95 * k
            ostroslup("Nunatak", x, 0, -94, r.uniform(26, 40), 26, r.uniform(30, 52), ("glaz2", "morena2")[k % 2])
        with s.uklad(pos=(925, 0, -84), obrot=(0, 16, -5)):                       # Czarny Kieł
            ostroslup("Czarny Kieł", 0, 0, 0, 46, 40, 112, "glaz")
            ostroslup("Czarny Kieł", -15, 0, 5, 30, 28, 62, "glaz2")
            ostroslup("Czarny Kieł", 17, 0, 4, 26, 24, 46, "tusz")
        for j, (kol, y0, z0) in enumerate((("mieta", 86, -150), ("zorza", 100, -158), ("fiolet", 113, -166))):   # zorza
            for k in range(40):
                x = -40 + 27 * k
                s.blok("Zorza", (x, y0 + 9 * math.sin(k * 0.45 + j), z0 + 10 * math.sin(k * 0.6 + j)), (28, 17 - 3 * j, 0.6), kol, "Neon", rot=(0, 20 * math.cos(k * 0.6 + j), 5 * math.cos(k * 0.45)), alfa=0.35)
    return s


GORA = [("gora_%d" % i, 122 + 244 * i) for i in range(4)]
UKOS = [("ukos_1", (-34, 84, 128), (120, 0, -10), "Obóz, Omszała Tafla, Wielka Ryba w lodzie"),
        ("ukos_2", (236, 92, -132), (372, 0, 12), "Stacja Zorza: rzeka płynie do studni (widok od lewej)"),
        ("ukos_3", (478, 92, 134), (610, 0, -14), "Lodowe Stoły i Błękitne Gardło"),
        ("ukos_4", (668, 104, 138), (842, 6, -14), "Wiśniowy Wodospad, Leże Mamuta, Brama Wulkanu")]
OCZY = [("oczy_1", 88, (150, 11, -24), "1 · Wielka Ryba widoczna od wejścia"), ("oczy_2", 336, (392, 12, 26), "2 · talerz radaru"),
        ("oczy_3", 552, (604, 14, 24), "3 · Wielki Stół"), ("oczy_4", 668, (712, 10, 0), "przejście · Błękitne Gardło"),
        ("oczy_5", 716, (764, 11, -30), "4 · Wiśniowy Wodospad"), ("oczy_6", 798, (878, 24, -20), "5 · Kły-wrota i Czarny Kieł")]


def ujecia():
    u = [[n, [o, 420.0, 0.0], [o, 0.0, 0.0], 35.0, 250.0] for n, o in GORA]
    u += [[n, list(k), list(c), 30.0, None] for n, k, c, _ in UKOS]
    u += [[n, [o, 6.2, os_v(o)], list(c), 18.0, None] for n, o, c, _ in OCZY]
    return u


def kontrola(s):
    sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "budowanie-map", "skrypty"))
    from kontrast import lab_l
    print("części szkicu:", len(s.czesci))
    print("kontrast jasności (ΔL*):")
    for a, b, prog in (("morena", "lod", 25), ("morena", "morena_rant", 15), ("morena_rant", "lod", 4), ("plac", "lod", 15), ("plac", "plac_rant", 15), ("sciana", "lod", 8), ("wisnia", "sciana", 12)):
        d = abs(lab_l(P[a]) - lab_l(P[b]))
        print("  %-12s %-12s %5.1f  %s" % (a, b, d, "ok" if d >= prog else "ZA MAŁO"))
    for n, k in (("mech zgrai", "5E9440"), ("pomarańcz zorzoskopu", "F5821F"), ("głaz głazomłota", "454B6C"), ("skóra narwala", "46558F"), ("futro mamuta", "85503B")):
        print("  %-24s na placu %5.1f" % (n, abs(lab_l(k) - lab_l(P["plac"]))))
    jasne = sum(c[8] * c[10] for c in s.czesci if c[11] in (P["szron"], "F2F8FB") and abs(c[4]) < 36)
    print("  biel/szron w polu gry (rzut z góry, górna granica): %.0f%%" % (100 * jasne / (972 * 72)))


def _f(px, gruba=True):
    from PIL import ImageFont
    return ImageFont.truetype(r"C:\Windows\Fonts\segoeui%s.ttf" % ("b" if gruba else ""), px)


TLO, TUSZ, SZARY = (244, 249, 252), (33, 40, 74), (92, 104, 138)


def plansze(kl, n):
    from PIL import Image, ImageDraw
    os.makedirs(os.path.join(TU, "podglad"), exist_ok=True)
    kw = [Image.open(os.path.join(kl, g + ".jpg")).convert("RGB") for g, _ in GORA]
    px = kw[0].width / 250.0
    cw, ch = int(244 * px), int(176 * px)
    pas = Image.new("RGB", (cw * 4, ch))
    for i, im in enumerate(kw):
        x0, y0 = (im.width - cw) // 2, (im.height - ch) // 2
        pas.paste(im.crop((x0, y0, x0 + cw, y0 + ch)), (i * cw, 0))
    W, mar = 2400, 24
    pas = pas.resize((W, int(pas.height * W / pas.width)), Image.LANCZOS)
    st, kaf = W / 976.0, (W - 16) // 2
    uk = [Image.open(os.path.join(kl, u[0] + ".jpg")).convert("RGB") for u in UKOS]
    uk = [im.resize((kaf, int(im.height * kaf / im.width)), Image.LANCZOS) for im in uk]
    kh, y0 = uk[0].height, 206
    S = Image.new("RGB", (W + 2 * mar, y0 + pas.height + 62 + 2 * (kh + 50) + 10), TLO)
    d = ImageDraw.Draw(S)
    d.text((mar, 10), "Lodowiec — Brainfreeze Glacier: szkic pasa z góry", font=_f(44), fill=TUSZ)
    d.text((mar, 70), "Wejście z Gór po lewej, brama Wulkanu po prawej. Ciemna morena = ścieżka, ciemnoniebieskie place = walki, turkus = rzeka. Szkic z %d brył, to nie jest mapa do gry." % n,
           font=_f(24, False), fill=SZARY)
    S.paste(pas, (mar, y0))
    for i, (en, pl, a, b, kol) in enumerate(STREFY):
        x1, x2 = mar + a * st, mar + b * st
        d.rectangle((x1, y0 - 18, x2, y0 - 6), fill=tuple(int(kol[k:k + 2], 16) for k in (0, 2, 4)))
        waska = x2 - x1 < 260
        f1, f2 = _f(18 if waska else 26), _f(15 if waska else 19, False)
        x = min(x1, S.width - mar - max(d.textlength("%d · %s" % (i, en), font=f1), d.textlength(pl, font=f2)))
        dy = -34 if i == 6 else 0
        d.text((x, y0 - 72 + dy), "%d · %s" % (i, en), font=f1, fill=TUSZ)
        d.text((x, y0 - 44 + dy * 0.98), pl, font=f2, fill=SZARY)
    ym = y0 + pas.height / 2.0
    for o, v, lv in ZAGRODY:
        t = "Lv " + lv
        d.text((mar + o * st - d.textlength(t, font=_f(17)) / 2, ym + v * st - 12), t, font=_f(17), fill=(255, 255, 255), stroke_width=3, stroke_fill=TUSZ)
    for t, o, v in (("Narwal 104", 760, -8), ("Mamut 105", 882, 0)):
        d.text((mar + o * st - d.textlength(t, font=_f(17)) / 2, ym + v * st - 12), t, font=_f(17), fill=(255, 255, 255), stroke_width=3, stroke_fill=TUSZ)
    for t, o, v in LANDMARKI:
        x, y, f1 = mar + o * st, ym + v * st, _f(18)
        d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(214, 58, 140), outline=(255, 255, 255), width=2)
        w = d.textlength(t, font=f1)
        xt = x + 11 if x + 14 + w < S.width - mar else x - 11 - w
        d.text((xt, y - 13), t, font=f1, fill=(255, 255, 255), stroke_width=3, stroke_fill=TUSZ)
    for t, o in PRZEJSCIA:
        x = mar + o * st
        d.line((x, y0 + pas.height - 8, x, y0 + pas.height + 8), fill=TUSZ, width=3)
        d.text((x - d.textlength(t, font=_f(18, False)) / 2, y0 + pas.height + 10), t, font=_f(18, False), fill=TUSZ)
    y = y0 + pas.height + 50
    for i, im in enumerate(uk):
        x, yy = mar + (i % 2) * (kaf + 16), y + (i // 2) * (kh + 50)
        S.paste(im, (x, yy))
        d.text((x + 4, yy + kh + 6), UKOS[i][3], font=_f(24), fill=TUSZ)
    S.save(os.path.join(TU, "podglad", "pas_z_gory.jpg"), quality=86)
    ok = [Image.open(os.path.join(kl, u[0] + ".jpg")).convert("RGB") for u in OCZY]
    kw2 = 780
    ok = [im.resize((kw2, int(im.height * kw2 / im.width)), Image.LANCZOS) for im in ok]
    kh2 = ok[0].height
    S = Image.new("RGB", (2 * mar + 2 * kw2 + 14, 104 + 3 * (kh2 + 48)), TLO)
    d = ImageDraw.Draw(S)
    d.text((mar, 8), "Lodowiec z oczu gracza", font=_f(38), fill=TUSZ)
    d.text((mar, 58), "Kamera 6 studów nad ścieżką. Kolory z Blendera, w świetle gry wyjdą jaśniejsze", font=_f(22, False), fill=SZARY)
    for i, im in enumerate(ok):
        x, yy = mar + (i % 2) * (kw2 + 14), 100 + (i // 2) * (kh2 + 48)
        S.paste(im, (x, yy))
        d.text((x + 4, yy + kh2 + 4), OCZY[i][3], font=_f(24), fill=TUSZ)
    S.save(os.path.join(TU, "podglad", "z_oczu_gracza.jpg"), quality=86)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--robocze", action="store_true")
    ap.add_argument("--kontrola", action="store_true")
    ap.add_argument("--zloz", action="store_true", help="złóż plansze z gotowych klatek")
    a = ap.parse_args()
    s = buduj()
    kontrola(s)
    if a.kontrola:
        return 0
    kl = os.path.join(tempfile.gettempdir(), "lodowiec_pas_rob" if a.robocze else "lodowiec_pas")
    os.makedirs(kl, exist_ok=True)
    if not a.zloz:
        s.zapisz(os.path.join(kl, "czesci.json"))
        with open(os.path.join(kl, "ujecia.json"), "w", encoding="utf-8") as f:
            json.dump(ujecia(), f)
        k = subprocess.run([sys.executable, "-B", os.path.join(REPO, "swiat", "biblioteka", "podglad.py"), "--json", os.path.join(kl, "czesci.json"), "--wyj", kl, "--ujecia",
                            os.path.join(kl, "ujecia.json"), "--szer", "640" if a.robocze else "1200", "--probki", "8" if a.robocze else "20"]).returncode
        if k:
            return k
    if a.robocze:
        print("klatki:", kl)
    else:
        plansze(kl, len(s.czesci))
    return 0


if __name__ == "__main__":
    sys.exit(main())
