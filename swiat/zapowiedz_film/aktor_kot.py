#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rudy kot (rasa Human, „GINGER”) do filmu — ten sam model co w grze, zbudowany narzędziem
swiat/postacie/roblox_postac.py, ale w osobnym miejscu filmowym (plik lokalny, PlaceId 0) i we własnym
kontenerze Workspace/FilmAktorzy. Bez klipów: film animuje stawy własnymi klipami (zrodla/KlipyFilmu.luau).

    python -B swiat/zapowiedz_film/aktor_kot.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
POSTACIE = os.path.join(ROOT, "swiat", "postacie")
sys.path.insert(0, ROOT)
sys.path.insert(0, POSTACIE)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import roblox_postac as R  # noqa: E402

R.PLACE_ID = 0                         # miejsce filmowe to plik lokalny, nie miejsce gry
R.KONTENER = "FilmAktorzy"
R.PRZESUNIECIE = (0.0, 0.0)
R.ROZMIESZCZENIE = {"kot_czlowiek_wg_rzutow": {"poz": (0.0, -40.0), "patrz": (0.0, -50.0), "nazwa": "Kot"}}
_stare = R.postacie_z_modulu


def postacie_z_modulu(sciezka):
    nazwa = os.path.basename(sciezka)[:-3]
    if nazwa == "kot_czlowiek_wg_rzutow":
        return [R.wczytaj_modul(os.path.join(POSTACIE, "koty_wg_rzutow.py")).zbuduj_kota("czlowiek")]
    return _stare(sciezka)


R.postacie_z_modulu = postacie_z_modulu

if __name__ == "__main__":
    sys.argv = [sys.argv[0], "--tylko", "kot_czlowiek_wg_rzutow", "--bez-klipow", "--bez-pokazu",
                "--wyj", os.path.join(ROOT, "build", "zapowiedz_film")] + sys.argv[1:]
    R.main()
