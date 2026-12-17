# -*- coding: utf-8 -*-
"""Skarabeusz (Sun Scarab) — pet jajka Pustyni (Desert Egg), styl Candy Sky; PROPOZYCJA (Paweł, 17.12.2026: „wrzućmy jajo pustyni oraz jego pety”).

Bryły, kości i klipy: swiat/postacie/pety_pustyni_candy.py (dane przebudowy: przebudowa_dane/skarabeusz.json, zapis:
`python -B swiat/postacie/pety_pustyni_candy.py --zapisz`). Ten moduł tylko udostępnia model przebuduj.py i dane_petow.py.

    python -B swiat/postacie/przebuduj.py skarabeusz --bez-filmow
"""
from swiat.postacie.biblioteka.postac import Postac
from swiat.postacie import przebudowa_pawla

ID = "skarabeusz"
PALETA = {}
SLABOSCI = []


def zbuduj():
    if przebudowa_pawla.jest(ID):
        return przebudowa_pawla.zbuduj(ID, "Skarabeusz", _klipy, PALETA)
    raise ValueError("brak przebudowa_dane/skarabeusz.json — uruchom pety_pustyni_candy.py --zapisz")


def _klipy(p):
    raise ValueError("klipy skarabeusz są w pety_pustyni_candy.KLIPY")
