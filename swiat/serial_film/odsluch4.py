#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Podgląd do odsłuchu odcinka 4 (dane; składanie w odsluch.py).

    python -B swiat/serial_film/odsluch4.py <plik.mp4>
"""
import sys

import czasy4
from czasy4 import KONIEC, LEKTOR, NAPISY, T, UJECIA
from odsluch import napisy, zloz

OPIS = {  # numer: (kadr odcinka 1 na tło, opis obrazu)
    1: (57, "Zwolnione tempo: paszcza wilka leci prosto w kamerę i staje na drucie babci. Wokół rozwija się czerwona włóczka."),
    2: (49.8, "Chwilę wcześniej. Plecy Strażnika zasłaniają całą dziurę w bramie."),
    3: (43, "Strażnik odwraca głowę do dziury. Zielony kryształ gaśnie, mruga i zapala się na fioletowo."),
    4: (43, "Strażnik odsuwa się jak drzwi. W czerni zapalają się żółte oczy: para, druga, trzecia."),
    5: (45.8, "Babcia, nie odwracając głowy, zdejmuje okulary i sama wsuwa je Crycketowi na nos."),
    6: (17.5, "Zbliżenie: babcia zamyka oczy. Drut powoli zgrzyta o drut. Wiatr milknie."),
    7: (53.5, "Walka w trzech uderzeniach: pętla na pierwszym wilku, obrót przed dwoma następnymi, a na końcu widok z góry i czerwona spirala, która się zaciska."),
    8: (31.3, "Kurz opada: jeden ogromny czerwony sweter, trzy głowy, serce na piersi. Środkowy wilk kicha."),
    9: (13, "Crycket w za dużych okularach patrzy na wilki, potem na babcię. Babcia odgryza nitkę i dopiero potem mówi."),
    10: (48.5, "Fioletowe oko wypełnia całą dziurę. Babcia zasłania Crycketa łapą."),
    11: (38, "Babcia pstryka. Wilki siadają tyłem do nas i zatykają dziurę swetrem, z tej strony merdają trzy ogony."),
    12: (17.5, "Izba, kominek. Babcia wyciąga spod łóżka starą skrzynię."),
    13: (18.5, "W skrzyni medal LV. 99. Babcia patrzy na portret taty z bańką na mleko na głowie. Crycket też."),
    14: (17.5, "Crycket podchodzi bliżej. Babcia odwraca wzrok, druty milkną."),
    15: (21.5, "Blocky grzebie w skrzyni i wyciąga coś z policzka."),
    16: (14.5, "Zdjęcie: tata w smoczej zbroi śmieje się, a wtulona w niego jest biała kotka z małą koroną."),
    17: (14.5, "Crycket unosi zdjęcie w stronę babci. Babcia milczy. Blocky zapala się na turkusowo."),
    18: (45.8, "Blocky otwiera pyszczek i odzywa się głosem taty. Babcia zamyka oczy."),
}
BIEL, ZOLTY, CZERW, ROZ = (255, 255, 255), (255, 210, 80), (255, 50, 50), (255, 150, 170)
INNE = [(T["bonk"], 0.6, "“…Bonk?”"), (T["kicha"], 0.6, "*achoo*")]
DUZE = [(0.0, 3.65, "MY GRANDMA IS LEVEL 99", ZOLTY), (T["oczy"][0], 13.3, "THORN WOLF LV. 8 x3", CZERW), (T["plus99"], 31.6, "+99 COZY", ROZ),
        (T["medal"], 55.3, "LV. 99", ZOLTY), (T["glos_taty"], UJECIA[-1][2], "DAD'S VOICE", (120, 235, 225))]


if __name__ == "__main__":
    zloz(4, sys.argv[1], czasy4, OPIS, [n for n in napisy(LEKTOR, NAPISY, INNE) if n[2] != NAPISY["n01b"]], DUZE, KONIEC, "WHERE IS MY MOM?", "EP. 5 SOON")
