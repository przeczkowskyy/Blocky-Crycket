# -*- coding: utf-8 -*-
"""Pingwin Ślizgacz (Slip Penguin) — pet jajka Lodowca (Frozen Egg), styl Candy Sky; PROPOZYCJA (Paweł, 22.12.2026).

Bryły, kości i klipy: swiat/postacie/pety_lodowca_candy.py (dane przebudowy: przebudowa_dane/pingwin_slizgacz.json, zapis:
`python -B swiat/postacie/pety_lodowca_candy.py --zapisz`). Ten moduł tylko udostępnia model przebuduj.py i dane_petow.py.

    python -B swiat/postacie/przebuduj.py pingwin_slizgacz --bez-filmow
"""
from swiat.postacie import przebudowa_pawla

ID = "pingwin_slizgacz"
PALETA = {}
SLABOSCI = []


def zbuduj():
    if przebudowa_pawla.jest(ID):
        return przebudowa_pawla.zbuduj(ID, "PingwinSlizgacz", _klipy, PALETA)
    raise ValueError("brak przebudowa_dane/pingwin_slizgacz.json — uruchom pety_lodowca_candy.py --zapisz")


def _klipy(p):
    raise ValueError("klipy pingwin_slizgacz są w pety_lodowca_candy.KLIPY")
