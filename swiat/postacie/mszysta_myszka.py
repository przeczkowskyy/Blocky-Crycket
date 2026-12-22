# -*- coding: utf-8 -*-
"""Mszysta Myszka (Moss Mouse) — pet jajka Lodowca (Frozen Egg), styl Candy Sky; PROPOZYCJA (Paweł, 22.12.2026).

Bryły, kości i klipy: swiat/postacie/pety_lodowca_candy.py (dane przebudowy: przebudowa_dane/mszysta_myszka.json, zapis:
`python -B swiat/postacie/pety_lodowca_candy.py --zapisz`). Ten moduł tylko udostępnia model przebuduj.py i dane_petow.py.

    python -B swiat/postacie/przebuduj.py mszysta_myszka --bez-filmow
"""
from swiat.postacie import przebudowa_pawla

ID = "mszysta_myszka"
PALETA = {}
SLABOSCI = []


def zbuduj():
    if przebudowa_pawla.jest(ID):
        return przebudowa_pawla.zbuduj(ID, "MszystaMyszka", _klipy, PALETA)
    raise ValueError("brak przebudowa_dane/mszysta_myszka.json — uruchom pety_lodowca_candy.py --zapisz")


def _klipy(p):
    raise ValueError("klipy mszysta_myszka są w pety_lodowca_candy.KLIPY")
