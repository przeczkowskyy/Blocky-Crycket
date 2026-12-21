# -*- coding: utf-8 -*-
"""Owieczka-Chmurka (Cloud Lamb) — pet jajka Gór (Peak Egg), styl Candy Sky; PROPOZYCJA (Paweł, 21.12.2026: „zbudować jajko gór, animacje oraz pety tego jaja”).

Bryły, kości i klipy: swiat/postacie/pety_gor_candy.py (dane przebudowy: przebudowa_dane/owieczka_chmurka.json, zapis:
`python -B swiat/postacie/pety_gor_candy.py --zapisz`). Ten moduł tylko udostępnia model przebuduj.py i dane_petow.py.

    python -B swiat/postacie/przebuduj.py owieczka_chmurka --bez-filmow
"""
from swiat.postacie import przebudowa_pawla

ID = "owieczka_chmurka"
PALETA = {}
SLABOSCI = []


def zbuduj():
    if przebudowa_pawla.jest(ID):
        return przebudowa_pawla.zbuduj(ID, "OwieczkaChmurka", _klipy, PALETA)
    raise ValueError("brak przebudowa_dane/owieczka_chmurka.json — uruchom pety_gor_candy.py --zapisz")


def _klipy(p):
    raise ValueError("klipy owieczka_chmurka są w pety_gor_candy.KLIPY")
