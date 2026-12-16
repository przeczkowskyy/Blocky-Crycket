# -*- coding: utf-8 -*-
"""Plansza „obecny obok nowego” potworów Dżungli w stylu Candy (D-294; Blender bez okna, 0 kredytów).

    python -B swiat/dzungla_potwory_candy/render.py robocze gebokwiat      # obecny i nowy obok siebie + atak
    python -B swiat/dzungla_potwory_candy/render.py plansza                # podglad/przed_po.jpg dla gotowych modeli

Kod planszy i robocze: `swiat/bagno_potwory_candy/render.py` (ten sam silnik renderu co plansze Lasu).
"""
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(TU)))
from swiat.bagno_potwory_candy import render as RB  # noqa: E402

DZUNGLA = ["gebokwiat", "zwijogon", "kokosowy_silacz", "pancernik_ruin", "waz_stu_lian"]
OPIS = {"gebokwiat": "Snapbloom · Gębokwiat", "zwijogon": "Curltail · Zwijogon", "kokosowy_silacz": "Coconut Brute · Kokosowy Siłacz",
        "pancernik_ruin": "Ruin Armadillo · Pancernik Ruin", "waz_stu_lian": "Hundred-Vine Serpent · Wąż Stu Lian"}

if __name__ == "__main__":
    if (sys.argv[1] if len(sys.argv) > 1 else "plansza") == "robocze":
        RB.robocze("swiat.dzungla_potwory_candy", sys.argv[2].split(","))
    else:
        RB.plansza("swiat.dzungla_potwory_candy", DZUNGLA, OPIS, "Dżungla — potwory obecne i nowe (D-294, do akceptacji)",
                   os.path.join(TU, "podglad", "przed_po.jpg"))
