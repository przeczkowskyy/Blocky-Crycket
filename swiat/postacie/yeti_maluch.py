# -*- coding: utf-8 -*-
"""Yeti Maluch (Little Yeti) — pet jajka Gór (Peak Egg), styl Candy Sky; PROPOZYCJA (Paweł, 21.12.2026: „zbudować jajko gór, animacje oraz pety tego jaja”).

Bryły, kości i klipy: swiat/postacie/pety_gor_candy.py (dane przebudowy: przebudowa_dane/yeti_maluch.json, zapis:
`python -B swiat/postacie/pety_gor_candy.py --zapisz`). Ten moduł tylko udostępnia model przebuduj.py i dane_petow.py.

    python -B swiat/postacie/przebuduj.py yeti_maluch --bez-filmow
"""
from swiat.postacie import przebudowa_pawla

ID = "yeti_maluch"
PALETA = {}
SLABOSCI = []


def zbuduj():
    if przebudowa_pawla.jest(ID):
        return przebudowa_pawla.zbuduj(ID, "YetiMaluch", _klipy, PALETA)
    raise ValueError("brak przebudowa_dane/yeti_maluch.json — uruchom pety_gor_candy.py --zapisz")


def _klipy(p):
    raise ValueError("klipy yeti_maluch są w pety_gor_candy.KLIPY")
