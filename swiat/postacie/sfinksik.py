# -*- coding: utf-8 -*-
"""Sfinksik (Little Sphinx) — pet jajka Pustyni (Desert Egg), styl Candy Sky; PROPOZYCJA (Paweł, 17.12.2026: „wrzućmy jajo pustyni oraz jego pety”).

Bryły, kości i klipy: swiat/postacie/pety_pustyni_candy.py (dane przebudowy: przebudowa_dane/sfinksik.json, zapis:
`python -B swiat/postacie/pety_pustyni_candy.py --zapisz`). Ten moduł tylko udostępnia model przebuduj.py i dane_petow.py.

    python -B swiat/postacie/przebuduj.py sfinksik --bez-filmow
"""
from swiat.postacie.biblioteka.postac import Postac
from swiat.postacie import przebudowa_pawla

ID = "sfinksik"
PALETA = {}
SLABOSCI = []


def zbuduj():
    if przebudowa_pawla.jest(ID):
        return przebudowa_pawla.zbuduj(ID, "Sfinksik", _klipy, PALETA)
    raise ValueError("brak przebudowa_dane/sfinksik.json — uruchom pety_pustyni_candy.py --zapisz")


def _klipy(p):
    raise ValueError("klipy sfinksik są w pety_pustyni_candy.KLIPY")
