# -*- coding: utf-8 -*-
"""Krótki film 1 „NOT Mittens” (Crycket odpowiada na komentarz): podział na ujęcia i chwile zdarzeń wspólne dla obrazu i dźwięku.

Cięcia leżą na uderzeniach muzyki skradania (co ok. 0,715 s); film zapętla się: „Mittens is fine.” → „My name is NOT Mittens.”"""
UJECIA = [            # numer, od, do, nazwa
    (1, 0.0, 2.86, "My name is NOT Mittens"),
    (2, 2.86, 3.93, "Blocky wyskakuje"),
    (3, 3.93, 5.01, "Crycket, spokojnie"),
    (4, 5.01, 5.72, "Blocky, bliżej"),
    (5, 5.72, 7.15, "Crycket przez zęby"),
    (6, 7.15, 8.57, "Blocky przechyla głowę"),
    (7, 8.57, 10.80, "głos z dziury"),
    (8, 10.80, 13.25, "Mittens is fine"),
]
KONIEC = CZAS = 13.25
T = dict(swierszcz=2.36, hop=(2.86, 5.01), przechyl=7.20, cisza=8.50, glab=8.84, serce=10.85)
LEKTOR = {"n1a": 0.20, "m1": 2.93, "n2a": 4.05, "m2": 5.06, "n3a": 5.96, "m3": 7.36, "g1": 8.84, "n4b": 11.00}
NAPISY = {"n1a": "My name is NOT Mittens.", "m1": "Mittens!", "n2a": "Crycket.", "m2": "Mittens!", "n3a": "Cryc… ket.", "m3": "…Mittens?",
          "g1": "…Mittens?", "n4b": "Mittens is fine. Mittens is fine."}
