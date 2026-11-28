# -*- coding: utf-8 -*-
"""Studnia-pomnik Pierwszego Klocka w stylu low poly (D-168, etap 2, 28.11.2026) — zastępuje w miasteczku krzywą
studnię z krzywe_miasteczko/budynki/studnia_pomnik.py (ten moduł zostaje bez zmian dla innych scen). Punkt
orientacyjny placyku przy Training Center, bez E w grze; punkt interakcji (0; 13) i znaczniki jak dotąd (JAK_STARE —
generuj.py dopisuje je z uklad.json). Wygląd: styl.studnia."""
import os
import sys

_REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)

from swiat.krzywe_miasteczko import zestaw  # noqa: E402
from swiat.miasteczko_bazar import styl  # noqa: E402

NAZWA = "StudniaPomnik"
OBRYS = (18, 18)
WYSOKOSC = 14
INTERAKCJA = (0.0, 13.0)
JAK_STARE = True


def buduj(s, rnd):
    styl.studnia(s)
    zestaw.punkt_interakcji(s, NAZWA, INTERAKCJA)
