# -*- coding: utf-8 -*-
"""Wrota lochów „w budowie” (D-168, lista Pawła z 28.11.2026): plac budowy w stylu low poly z wrotami zabitymi deskami
zamiast krzywych wrót z krzywe_miasteczko/budynki/brama_lochow.py (ten moduł zostaje bez zmian dla innych scen).
Funkcja miejsca jak dotąd: punkt interakcji (0; 14) → E „Zamknięte”, a kłódka z łańcuchami (grupa BramaLochow/Blokada,
rysuje ją generuj.py — D-042) wisi na deskach i znika u gracza po odblokowaniu."""
import os
import sys

_REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)

from swiat.krzywe_miasteczko import zestaw  # noqa: E402
from swiat.miasteczko_bazar import budowa  # noqa: E402

NAZWA = "BramaLochow"
OBRYS = (30, 20)
WYSOKOSC = 22
INTERAKCJA = (0.0, 14.0)
JAK_STARE = True


def buduj(s, rnd):
    budowa.plac_budowy(s, OBRYS[0], OBRYS[1], "dach_lochy", H=14.0, brama=False, wrota=True)
    zestaw.punkt_interakcji(s, NAZWA, INTERAKCJA)
