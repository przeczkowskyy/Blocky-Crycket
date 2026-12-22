# -*- coding: utf-8 -*-
"""Mały Narwal (Narwhal Calf) — pet jajka Lodowca (Frozen Egg), styl Candy Sky; PROPOZYCJA (Paweł, 22.12.2026).

Bryły, kości i klipy: swiat/postacie/pety_lodowca_candy.py (dane przebudowy: przebudowa_dane/maly_narwal.json, zapis:
`python -B swiat/postacie/pety_lodowca_candy.py --zapisz`). Ten moduł tylko udostępnia model przebuduj.py i dane_petow.py.

    python -B swiat/postacie/przebuduj.py maly_narwal --bez-filmow
"""
from swiat.postacie import przebudowa_pawla

ID = "maly_narwal"
PALETA = {}
SLABOSCI = []


def zbuduj():
    if przebudowa_pawla.jest(ID):
        return przebudowa_pawla.zbuduj(ID, "MalyNarwal", _klipy, PALETA)
    raise ValueError("brak przebudowa_dane/maly_narwal.json — uruchom pety_lodowca_candy.py --zapisz")


def _klipy(p):
    raise ValueError("klipy maly_narwal są w pety_lodowca_candy.KLIPY")
