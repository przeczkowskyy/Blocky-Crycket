# -*- coding: utf-8 -*-
"""Wielbladek (Camel Calf) — pet jajka Pustyni (Desert Egg), styl Candy Sky; PROPOZYCJA (Paweł, 17.12.2026: „wrzućmy jajo pustyni oraz jego pety”).

Bryły, kości i klipy: swiat/postacie/pety_pustyni_candy.py (dane przebudowy: przebudowa_dane/wielbladek.json, zapis:
`python -B swiat/postacie/pety_pustyni_candy.py --zapisz`). Ten moduł tylko udostępnia model przebuduj.py i dane_petow.py.

    python -B swiat/postacie/przebuduj.py wielbladek --bez-filmow
"""
from swiat.postacie.biblioteka.postac import Postac
from swiat.postacie import przebudowa_pawla

ID = "wielbladek"
PALETA = {}
SLABOSCI = []


def zbuduj():
    if przebudowa_pawla.jest(ID):
        return przebudowa_pawla.zbuduj(ID, "Wielbladek", _klipy, PALETA)
    raise ValueError("brak przebudowa_dane/wielbladek.json — uruchom pety_pustyni_candy.py --zapisz")


def _klipy(p):
    raise ValueError("klipy wielbladek są w pety_pustyni_candy.KLIPY")
