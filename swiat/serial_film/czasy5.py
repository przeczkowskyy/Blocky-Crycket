# -*- coding: utf-8 -*-
"""Odcinek 5 „My Sword Is Made of the Gate”: podział na ujęcia (sekundy) i chwile zdarzeń wspólne dla obrazu i dźwięku.

Wyrównane do nagranych głosów 28.12.2026; kod ujęć i dźwięk biorą chwile stąd.
"""
import math

UJECIA = [            # numer, od, do, nazwa
    (1, 0.0, 6.0, "młot, iskry, miecz z ognia"),
    (2, 6.0, 15.0, "babcia odmierza dziesięć kroków"),
    (3, 15.0, 19.0, "pół deski i cztery gwoździe"),
    (4, 19.0, 25.5, "bęben rzadkości"),
    (5, 25.5, 29.5, "It's a SWORD"),
    (6, 29.5, 34.9, "plac o świcie"),
    (7, 34.9, 37.4, "fioletowe oko"),
    (8, 37.4, 43.9, "pętla z włóczki"),
    (9, 43.9, 48.4, "minus dwa"),
    (10, 48.4, 54.4, "Be gentle"),
    (11, 54.4, 59.9, "jeden palec"),
    (12, 59.9, 65.4, "He was guarding a door"),
    (13, 65.4, 70.0, "One step left"),
]
KONIEC, CZAS = 70.0, 71.5                     # od KONIEC czerń z napisem
T = dict(
    mlot=(0.12, 0.48, 0.84), z_ognia=2.04, chwyt=2.20, wyciaga=2.42, gora=3.55, duma=4.75,
    szarp=6.42, spojrz=6.70, mierz=(10.25, 10.95, 11.60), supel=12.35, nachyl=13.35,
    plask=15.72, gwozdzie=(16.80, 17.18, 17.56, 18.42),
    beben=19.0, zloto=21.55, twarz=21.50, wraca=22.95, chwieje=22.60, tik=23.72,
    westchnal=25.70, rekawica=26.80, tabliczka=28.42,                          # „COMMON · LV. 1” tuż po słowie „SWORD”
    oko=35.45, oko2=35.95, chwyt5=38.20, szarp5=41.42, pada=41.75, bum=43.25,
    cios=44.62, minus=44.66, swierszcz=(45.25, 46.10), odpada=47.45,
    garsc=49.02, stop=50.10, odklada=55.05, pik=56.35, skorupa=57.35, wstaje=60.15, grzyby=(61.7, 62.1, 62.5, 62.9, 63.3, 63.7, 64.1),
    liczy=66.35, drzwi=68.75,
)
LEKTOR = {"n01a": 0.98, "c01a": 7.0, "babcia_1": 8.38, "babcia_2": 10.30, "babcia_3": 12.40, "babcia_4": 13.72, "n02a": 15.1, "c02a": 25.85, "kowal": 27.32, "n03a": 29.8, "n04a": 40.4,
          "n05a": 45.8, "ojcieca": 49.3, "n06a": 51.0, "s2": 57.9, "n07a": 60.4, "c03a": 67.5}
NAPISY = {"n01a": "The gate took my dad. So I made a sword… out of the gate.", "c01a": "Where are they?",
          "babcia_1": "I promised not to tell.", "babcia_2": "But I can measure.", "babcia_3": "Ten steps.", "babcia_4": "Not eleven.",
          "n02a": "First, I needed a real weapon.", "c02a": "It's a plank.", "kowal": "It's a SWORD.",
          "n03a": "The Guardian was my dad's friend. Somebody else was in there now.", "n04a": "But I'd been watching Grandma.",
          "n05a": "Twice as strong as last time.", "ojcieca": "Be gentle.", "n06a": "He'd made a promise. Somewhere in there… he remembered.",
          "s2": "…That was gentle.", "n07a": "He was never guarding the gate. He was guarding a door.", "c03a": "…One step left."}

# ujęcie 12: Strażnik odchodzi w bok dwoma krokami; prawa noga prowadzi, lewa dostawia (ułamki czasu ODSUWA: od, do, przebyta droga)
ODSUWA = (60.25, 62.20)
KROKI12 = {"P": ((0.00, 0.30, 0.55), (0.50, 0.78, 1.0)), "L": ((0.24, 0.52, 0.55), (0.74, 1.0, 1.0))}
STAPNIECIA = tuple(round(ODSUWA[0] + b * (ODSUWA[1] - ODSUWA[0]), 3) for b in (0.30, 0.52, 0.78, 1.0))


def krok12(t, noga):
    """(ułamek drogi, uniesienie 0..1) stopy w chwili filmu t."""
    u = (t - ODSUWA[0]) / (ODSUWA[1] - ODSUWA[0])
    f = h = p = 0.0
    for a, b, c in KROKI12[noga]:
        q = min(1.0, max(0.0, (u - a) / (b - a)))
        f += (c - p) * q * q * (3 - 2 * q)
        h += math.sin(math.pi * q)
        p = c
    return f, h


# bęben: numer pola (KOLEJNOSC w rekwizyty5) na wprost w chwili t; 31 = LEGENDARY, 32 = COMMON
POLE_ZLOTE, ROZPED, OBROT_KONIEC = 31, 24.0, 22.35


def beben_pole(t):
    """Pole na wprost (ułamek = między polami): rozpęd, zwalnianie do LEGENDARY, chwiejne pełzanie i jedno tyknięcie za dużo."""
    a, b = T["beben"], OBROT_KONIEC
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    s = POLE_ZLOTE - ROZPED * (1 - u) ** 2.55
    if t < a:
        s = POLE_ZLOTE - ROZPED - (a - t) * ROZPED * 2.55 / (b - a)
    if t > T["chwieje"]:
        w = min(1.0, (t - T["chwieje"]) / (T["tik"] - T["chwieje"]))
        s += 0.40 * w ** 2.4
    if t > T["tik"]:
        x = t - T["tik"]
        v = min(1.0, x / 0.17)
        s = POLE_ZLOTE + 0.40 + 0.60 * v * v * (3 - 2 * v) + (0.085 * math.exp(-(x - 0.17) * 11) * math.sin((x - 0.17) * 30) if x > 0.17 else 0.0)
    return s


def tykniecia(krok=0.0005):
    """Chwile, w których kołek puszcza skórzany język (środek między polami) — do ścieżki dźwiękowej."""
    wy, t = [], T["beben"] - 0.2
    p = int(beben_pole(t) + 0.5)
    while t < T["tik"] + 0.6:
        n = int(beben_pole(t) + 0.5)
        if n > p:
            wy.append(round(t, 3))
            p = n
        t += krok
    return wy
