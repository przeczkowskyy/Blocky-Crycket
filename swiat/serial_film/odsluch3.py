#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Podgląd do odsłuchu odcinka 3 (dane; składanie w odsluch.py).

    python -B swiat/serial_film/odsluch3.py <plik.mp4>
"""
import sys

import czasy3
from czasy3 import KONIEC, LEKTOR, NAPISY, T
from odsluch import napisy, zloz

OPIS = {  # numer: (kadr odcinka 1 na tło, opis obrazu)
    1: (57, "Zwolnione tempo. Crycket leci prosto w kamerę, Blocky trzyma się szalika zębami. Z tyłu wielki kamienny palec."),
    2: (43, "Czerń. Blocky zapala się na turkusowo i oświetla dwie twarze."),
    3: (41, "Crycket zaciska węzeł szalika i patrzy na dziurę w bramie."),
    4: (34.2, "Crycket nadgryza deskę na pokaz. Blocky patrzy, powtarza i odgryza pół deski."),
    5: (45.8, "Zbliżenie: kwadratowy slime z drzazgą w uśmiechu. Wypluwa gwoździe."),
    6: (38, "Od drugiej strony: w dziurze uszy, głowa się klinuje i wyskakuje jak korek."),
    7: (49.8, "Wielki las nocą: olbrzymie pnie, świecące muchomory, pyłki. Malutki kot na dole kadru."),
    8: (13, "Kamera jedzie wzdłuż tylnej ściany bramy. Siedem wypalonych świeczek w równym rzędzie."),
    9: (14.5, "Twarz Crycketa. Łapa dotyka ostatniej świeczki."),
    10: (38, "Na świeczki spada cień. „Drzewo” za plecami przestawia korzeń."),
    11: (49.8, "Od korzeni w górę: kamień, mech, zielony kryształ. Otwierają się oczy. GROVE GUARDIAN · BOSS · LV. 10"),
    12: (17.5, "Crycket wyciąga broń, łapy mu drżą. CRYCKET · LV. 1"),
    13: (53.5, "Biegnie z okrzykiem i wali kamieniem w korzeń."),
    14: (49.8, "Nic. Strażnik powoli patrzy w dół. Obaj czekają."),
    15: (41, "Jeden palec. Delikatne puknięcie w czoło. Crycket znika z kadru przez dziurę."),
    16: (31.3, "Plac. Crycket ląduje w stercie prania babci, wystaje jedno ucho. Blocky robi plask."),
    17: (48.5, "W dziurze jedno wielkie zielone oko. Blocky odzywa się głosem taty."),
    18: (45.8, "Na przemian: mokre oczy kota i oko Strażnika."),
    19: (43, "Za Strażnikiem światła gasną jedno po drugim, coraz bliżej. Oko robi się wielkie ze strachu."),
    20: (28.5, "Crycket wpada na czyjeś kapcie. Kamera w górę: babcia, dwa druty skrzyżowane jak miecze. GRANDMA · LV. 99"),
}
BIEL, ZOLTY, CZERW = (255, 255, 255), (255, 210, 80), (255, 50, 50)
INNE = [(T["slime_son"], 0.6, "“…A son?”"), (T["slime_bonk"], 0.8, "“Bonk.”")]
DUZE = [(0.0, 2.95, "MY FIRST BOSS FIGHT", ZOLTY), (T["chrup"][0], 14.95, "CHOMP", BIEL), (T["chrup"][1], 15.7, "CHOMP", BIEL),
        (T["bonk"], 47.55, "-1", BIEL), (T["swierszcz"][0], 49.3, "*cricket*", (170, 180, 195)), (T["wystrzal"], 52.65, "ONE HIT", CZERW)]


if __name__ == "__main__":
    zloz(3, sys.argv[1], czasy3, OPIS, [n for n in napisy(LEKTOR, NAPISY, INNE) if n[2] != NAPISY["n01b"]], DUZE, KONIEC, "WHO IS GRANDMA?", "EP. 4 SOON")
