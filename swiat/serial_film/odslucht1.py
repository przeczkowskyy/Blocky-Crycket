#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Podgląd do odsłuchu trailera „One Hit” (dane; składanie w odsluch.py).

    python -B swiat/serial_film/odslucht1.py <plik.mp4>
"""
import sys

import czasyt1
from czasyt1 import CZAS, LEKTOR, NAPISY, T, UJECIA
from odsluch import napisy, zloz

OPIS = {  # numer: (kadr odcinka 3 na tło, opis obrazu)
    1: (50.9, "Polana, z tyłu zamknięta brama. Wielki kamienny palec zjeżdża na małego kota. Pik! Kot leci prosto w kamerę."),
    2: (54.3, "Miękkie lądowanie w praniu babci. Wystaje jedno ucho, potem dwoje zaciętych oczu."),
    3: (30, "Kuźnia. Kot sam wali młotem w rozżarzone ostrze, iskry lecą w kamerę."),
    4: (30, "Nad kowadłem kręci się losowanie rzadkości. Złote światło, kot podnosi miecz."),
    5: (18, "Jajko drży, pęka, wielki cień i ryk… a w środku stoi mały Żołędziak z mieczykiem."),
    6: (25, "Kot idzie prosto w kamerę. Las, zbroja z garnka w kropki, w tle zostaje odbity slime."),
    7: (33, "Ten sam krok, błysk: bagno i zbroja z paszczy Kłodokłapa."),
    8: (42, "Błysk: pustynia i zbroja Skarabeusza."),
    9: (73, "Błysk: burza, smocza zbroja i piorunowy miecz. Kot staje."),
    10: (50.9, "Dokładnie ten sam kadr co na początku. Palec zjeżdża tak samo, ale kot zatrzymuje go jedną łapą."),
    11: (46.5, "Zamach w zwolnionym tempie i jeden cios. Strażnik powoli przewraca się na plecy jak ścięte drzewo."),
    12: (24, "Spada kłódka, brama otwiera się powoli, a za nią światło. Kot i Żołędziak stoją na brzuchu Strażnika."),
    13: (24, "Kamera odjeżdża, wchodzą logo i napisy. Na końcu Strażnik otwiera jedno oko."),
}
BIEL, ZOLTY, CZERW, FIOL = (255, 255, 255), (255, 210, 80), (255, 60, 50), (150, 225, 255)
Z = T["zmiana"]
DUZE = [(0.0, T["pik"], "LVL 1", BIEL), (T["wystrzal"] + 0.25, 3.0, "ONE HIT", CZERW), (T["tyk"][0], 7.94, "COMMON", (190, 195, 200)), (7.94, 8.2, "RARE", (90, 170, 255)),
        (8.2, T["legenda"], "EPIC", (190, 110, 255)), (T["legenda"], 9.5, "LEGENDARY", ZOLTY), (Z[0], Z[1], "LVL 12", BIEL), (Z[1], Z[2], "LVL 87", BIEL),
        (Z[2], Z[3], "LVL 340", ZOLTY), (Z[3], 19.5, "LVL 999", FIOL), (T["cios"] + 0.2, 25.0, "ONE HIT", CZERW), (T["logo"], T["out"], "CATCRAFTIA", BIEL),
        (T["out"], T["free"], "OUT NOW", ZOLTY), (T["free"], T["szukaj"], "PLAY FREE ON ROBLOX", ZOLTY), (T["szukaj"], CZAS, "SEARCH: CATCRAFTIA", BIEL)]


if __name__ == "__main__":
    zloz("t1", sys.argv[1], czasyt1, OPIS, napisy(LEKTOR, NAPISY), DUZE, CZAS, "", "", film="ujecia/s1e3/odcinek3_master.mp4")
