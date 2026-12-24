# -*- coding: utf-8 -*-
"""Blender dla Ryczącej Tarczy (set_lionheart_bron.py): ten sam przebieg co bronie_gladkie_tarcze_blender.py, z typem części
„siatka” (kosmyki grzywy z set_lionheart_ksztalty.py), który dopisuje klaty_nowe_blender.py. Status: propozycja."""
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
sys.path.insert(0, os.path.join(TU, "biblioteka"))
import klaty_nowe_blender  # noqa: E402,F401 — rejestruje typ „siatka” w BUDOWA
import bronie_gladkie_tarcze_blender as TB  # noqa: E402

if __name__ == "__main__":
    TB.main()
