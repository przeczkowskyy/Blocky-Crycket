# -*- coding: utf-8 -*-
"""Reklama „One Hit” z nagrań gry, wersja 2: chwile zdarzeń wspólne dla obrazu i dźwięku (sekundy reklamy, siatka 120 uderzeń na minutę)."""
CZAS = 38.0
CIECIA = [0, 2.0, 3.0, 4.0, 5.5, 6.5, 7.0, 8.5, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0, 18.0, 20.0, 21.0, 22.5, 25.0, 26.5, 28.0, 29.5, 30.0, 30.5, 31.0]
T = dict(
    uderza=1.50, porazka=2.25,
    tnie=(3.5,), awans=4.0, konfetti=4.62,
    mlot=(5.5, 6.0, 6.25), tyk=(5.62, 5.75, 5.88, 6.04, 6.20, 6.36), staje_beben=6.5, legenda=7.0,
    drzy=(8.5, 9.0, 9.5), peka=10.0, legendarny=10.75, jelonek=11.0, mew=11.14,
    zmiana=(12.0, 14.0, 16.0, 18.0), ciosy=((13.5, 0), (15.5, 0), (17.5, 1)),   # (chwila, krytyczny)
    licznik=(18.05, 18.95),
    cisza=20.0, swierszcz=20.3,
    zamach_wroga=22.55, blok=23.0, swierszcz2=23.28, zamach=23.75, cios=24.5,
    chmura=25.0, piorun=25.8, runiecie=26.75, huk=27.42,
    klodka=28.1, wrota=(28.25, 29.5), bossowie=(29.5, 30.0, 30.5),
    logo=31.0, out=31.5, free=32.3, szukaj=33.0,
    stop=33.88, twoja=36.5, hop=37.5,                 # muzyka staje, głowa Strażnika mówi, potem „Your turn!”
)
LEKTOR = {"n01c2": 0.10, "n02a": 4.02, "n03a": 12.15, "n03b": 14.2, "n03c": 16.1, "c01b": 21.2, "n04a": 28.12, "n05a": 31.5, "s1": 33.90, "n06a": 36.5}
TEMPO = {"n03c": 1.14}                        # szybciej bez zmiany wysokości głosu
