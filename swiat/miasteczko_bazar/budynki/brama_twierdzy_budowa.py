# -*- coding: utf-8 -*-
"""Brama Twierdzy „w budowie” (D-168, lista Pawła z 28.11.2026): plac budowy w stylu low poly zamiast krzywej bramy
z krzywe_miasteczko/budynki/brama_twierdzy.py (ten moduł zostaje bez zmian dla innych scen). Funkcja miejsca jak dotąd:
punkt interakcji (0; 13) przed frontem → E „przejście na działkę” (pakiet swiat/miasteczko_bazar_gra); znaczniki
interakcji i wejścia dopisuje generuj.py z uklad.json (JAK_STARE)."""
import os
import sys

_REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)

from swiat.krzywe_miasteczko import zestaw  # noqa: E402
from swiat.miasteczko_bazar import budowa  # noqa: E402

NAZWA = "BramaTwierdzy"
OBRYS = (32, 18)
WYSOKOSC = 22
INTERAKCJA = (0.0, 13.0)
JAK_STARE = True


def buduj(s, rnd):
    budowa.plac_budowy(s, OBRYS[0], OBRYS[1], "dach_twierdza", H=14.0, brama=True)
    zestaw.punkt_interakcji(s, NAZWA, INTERAKCJA)
