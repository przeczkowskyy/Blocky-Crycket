# -*- coding: utf-8 -*-
"""Odcinek 6 „Ten Steps Away”: podział na ujęcia (sekundy) i chwile zdarzeń wspólne dla obrazu i dźwięku.

Wyrównane do nagranych głosów 30.12.2026 (babcia i koniec: 31.12, nowe nagranie, bo stare urywało się w pół słowa); kod ujęć i dźwięk biorą chwile stąd.
"""
import math

UJECIA = [            # numer, od, do, nazwa
    (1, 0.0, 4.2, "ściany z rysunków"),
    (2, 4.2, 8.7, "krzesło, koc, luneta"),
    (3, 8.7, 12.0, "moje okno"),
    (4, 12.0, 18.6, "rysunek na każdy dzień"),
    (5, 18.6, 23.9, "głos taty"),
    (6, 23.9, 28.9, "siedem gwoździ"),
    (7, 28.9, 35.3, "kamienny palec"),
    (8, 35.3, 38.6, "tego tu nie było"),
    (9, 38.6, 44.4, "to ja, od tyłu"),
    (10, 44.4, 48.4, "YOU GOT SO BIG"),
    (11, 48.4, 52.0, "klapka ze znakiem krowy"),
    (12, 52.0, 57.4, "jedenasty krok"),
    (13, 57.4, 65.1, "BACK SOON"),
]
KONIEC, CZAS = 65.1, 66.7                     # od KONIEC czerń z napisem
T = dict(
    brzek=0.12, krzeslo=4.75, koc=5.72, luneta=6.62, zaglada=7.75, ostrosc=9.35,
    licznik=(12.25, 15.70), tata1=(14.05, 15.35), garnek=16.55, wstyd=17.45,
    spada=18.75, zapala=20.25, gasnie=23.25, gwozdzie=24.05, tort=(26.05, 27.20),
    wdech=29.15, krzyk=29.95, palec=30.32, lapa=(32.55, 34.75), kladzie=33.85, cofa=34.95,
    szelest=35.50, obrot=35.85, bierze=38.10, blyszczy=40.2, rozumie=42.30,
    odwraca=44.78, napis=45.25, wybiega=48.55, klapka=49.95, gwizd=(48.9, 51.55),
    bieg=52.0, szarp=52.95, supel=54.95, rozwiazuje=56.42, puszcza=56.78,
    zwija=57.5, kartka=58.75, wstawka=59.75, twarz=61.55, lza=63.55,
)
LEKTOR = {"n01b": 0.62, "n02a": 4.45, "n03a": 10.15, "n04_1": 12.55, "n04_2": 16.05, "ojciec": 20.55, "n06_1": 24.35, "n06_2": 26.10, "n06_3": 27.45,
          "c07": 29.95, "s1_1": 30.80, "s1_2": 32.05, "n08b": 36.85, "n09a": 39.35, "n09b": 42.30, "n12_1": 53.55, "n12_2": 55.15, "babcia_k": 61.85}
NAPISY = {"n01b": "For seven years, my dad was ten steps away.", "n02a": "He had a chair. A blanket. And a window.", "n03a": "It was MY window.",
          "n04_1": "One drawing for every day.", "n04_2": "Even the embarrassing ones.", "ojciec": "Good night, bud. Same time tomorrow.",
          "n06_1": "Only seven were missing.", "n06_2": "My birthdays.", "n06_3": "Somebody took them.", "c07": "DA—", "s1_1": "Shhh.", "s1_2": "The dark hears every word.",
          "n08b": "That wasn't there before.", "n09a": "It was me. From behind.", "n09b": "…From one minute ago.",
          "n12_1": "She gave me ten steps.", "n12_2": "I needed eleven.", "babcia_k": "…Just like his father."}
DNI = 2555


def licznik(t):
    """Numer dnia na ekranie w chwili t: rusza powoli, potem dni lecą coraz szybciej i zatrzymują się na 2555."""
    a, b = T["licznik"]
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return max(1, int(round(DNI * u ** 2.6)))


def tykniecia():
    """Chwile, w których licznik tyka (rosnąca gęstość) — do ścieżki dźwiękowej."""
    a, b = T["licznik"]
    return [round(a + (b - a) * (i / 34.0) ** 0.62, 3) for i in range(1, 35)]


def krople(t0=48.75, ile=6):
    """Chwile mokrych kroków oddalających się za progiem."""
    return [round(t0 + 0.21 * i + 0.02 * math.sin(i * 2.1), 3) for i in range(ile)]
