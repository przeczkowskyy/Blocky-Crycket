# -*- coding: utf-8 -*-
"""Trailer na premierę „One Hit” (ODC=t1): podział na ujęcia (sekundy) i chwile zdarzeń wspólne dla obrazu i dźwięku.

Siatka 120 uderzeń na minutę: uderzenie co 0,5 s, czyli 12 klatek. Każde cięcie wypada na uderzeniu."""
UJECIA = [            # numer, od, do, nazwa
    (1, 0.0, 3.0, "jeden palec"),
    (2, 3.0, 5.5, "pranie babci"),
    (3, 5.5, 7.5, "kuźnia"),
    (4, 7.5, 9.5, "LEGENDARY"),
    (5, 9.5, 11.5, "jajko"),
    (6, 11.5, 13.5, "las, garnek w kropki"),
    (7, 13.5, 15.5, "bagno, Logjaw"),
    (8, 15.5, 17.5, "pustynia, Scarab"),
    (9, 17.5, 19.5, "burza, Storm Dragon"),
    (10, 19.5, 22.5, "Remember me"),
    (11, 22.5, 25.0, "jeden cios"),
    (12, 25.0, 27.5, "brama"),
    (13, 27.5, 33.5, "logo"),
]
KONIEC = CZAS = 33.5
TAKT = 0.5
T = dict(
    pik=1.50, wystrzal=1.71, plask=3.30, ucho=3.62, oczy=3.95, klamerka=3.78,
    mlot=(5.5, 6.0, 6.5, 7.0), tyk=(7.50, 7.56, 7.63, 7.71, 7.81, 7.94, 8.11, 8.33), legenda=8.50,
    drzy=(9.5, 10.0), peka=10.5, ryk=10.54, mew=11.12,
    zmiana=(11.5, 13.5, 15.5, 17.5), odbija=(13.0, 15.0, 17.0), staje=18.5,
    lapie=21.0, swierszcz=21.22, zamach=22.62, cios=23.5, huk=24.62,
    klodka=25.25, wrota=(25.5, 27.4), logo=27.5, out=28.0, free=28.5, szukaj=29.25, oko=30.05, mew2=33.0,
)
LEKTOR = {"n01a": 0.12, "n02a": 3.98, "n03a": 11.68, "n03b": 13.86, "n03c": 15.60, "c01b": 21.66, "n04a": 25.46, "n05a": 28.02, "s1": 30.25}
TEMPO = {"n03c": 1.14, "s1": 1.08}            # szybciej bez zmiany wysokości głosu
NAPISY = {"n01a": "I was level one.", "n02a": "So I got to work.", "n03a": "Just one more level!", "n03b": "One more!", "n03c": "Okay… LAST one.",
          "c01b": "Remember me?", "n04a": "And that was only the FIRST gate.", "n05a": "Out now! Free on Roblox!", "s1": "That… was NOT gentle."}
