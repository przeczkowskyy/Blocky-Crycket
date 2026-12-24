#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Podgląd do odsłuchu odcinka 2: dane; składanie w odsluch.py.

    python -B swiat/serial_film/odsluch2.py <plik.mp4>
"""
import sys

import czasy2
from czasy2 import LEKTOR, NAPISY, T
from odsluch import napisy, zloz

OPIS = {  # numer: (kadr odcinka 1 na tło, opis obrazu)
    1: (31.3, "Świt po burzy. Młotek wbija gwóźdź tuż przed kamerą. Babcia klęczy pod bramą."),
    2: (28.5, "Dziura zabita deską. Crycket stoi za babcią."),
    3: (57, "Babcia odwraca się z gwoździami w zębach i słodko się uśmiecha."),
    4: (14.5, "Crycket kiwa głową. Za plecami trzyma talerz."),
    5: (33.2, "Łapa przechyla talerz do światła. Wydrapane pazurem: DON'T LOOK FOR ME"),
    6: (13, "Noc, namiot z kołdry, świeca. Crycket wiąże kamień do kija. ROCK ON A STICK · LV. 1"),
    7: (17.5, "Skrada się obok śpiącej babci. Podłoga skrzypi, druty milkną. Zastyga. Druty ruszają dalej."),
    8: (25.5, "Plac we mgle i księżyc. Mały kot pod wielką bramą."),
    9: (34.2, "Łapa puka w deskę."),
    10: (51.5, "Ucho przy desce. Coś odpukuje trzy razy. Szeroki uśmiech."),
    11: (39.2, "Cięcie równo z czwartym puknięciem. Uśmiech znika."),
    12: (38, "Powolny najazd na szparę w desce. Zza niej jego własny głos."),
    13: (41, "Trzy gwoździe wyskakują jeden po drugim. Deska pada. W czerni otwierają się oczy."),
    14: (43, "Crycket unosi broń. Przez dziurę przeciska się mały slime. FOREST SLIME · LV. 1"),
    15: (49.8, "Patrzą na siebie. Slime powtarza za lektorem."),
    16: (53.5, "Slime nieruchomieje i gwiżdże kołysankę taty. W środku zapala się turkus."),
    17: (48.5, "Slime otwiera pyszczek i mówi głosem taty."),
    18: (45.8, "Broń wypada z łap. Odpowiada ktoś z głębi. Podmuch gasi latarnię."),
}
INNE = [(T["glos_zza"], 1.6, "“Daddy?”"), (50.35, 0.8, "“Knock.”"), (54.72, 1.15, "“…everything they hear.”"), (64.95, 1.9, "“…A son?”")]
DUZE = [(t, t + 0.45, "KNOCK %d" % (i + 1), (255, 255, 255)) for i, t in enumerate(T["puk"])]
DUZE += [(t, t + 0.5, "KNOCK %d" % (i + 1), (255, 196, 90)) for i, t in enumerate(T["odpuk"])] + [(T["odpuk4"], T["odpuk4"] + 1.0, "KNOCK 4", (255, 50, 50))]


if __name__ == "__main__":
    zloz(2, sys.argv[1], czasy2, OPIS, napisy(LEKTOR, NAPISY, INNE), DUZE, 67.7, "WHO HEARD THAT?", "EP. 3 SOON")
