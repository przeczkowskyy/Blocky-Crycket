#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Podgląd do odsłuchu odcinka 5 (dane; składanie w odsluch.py).

    python -B swiat/serial_film/odsluch5.py <plik.mp4>
"""
import sys

import czasy5
from czasy5 import KONIEC, LEKTOR, NAPISY, T, UJECIA
from odsluch import napisy, zloz

OPIS = {  # numer: (kadr odcinka 1 na tło, opis obrazu)
    1: (52, "Kuźnia. Młot wali w deskę, iskry lecą w kamerę. Crycket podnosi z ognia ogromny miecz."),
    2: (17.5, "Chwilę wcześniej, świt w izbie. Babcia bez słowa owija Crycketa w pasie czerwoną włóczką i odmierza ją łapą."),
    3: (13, "Kuźnia: Blocky wypluwa na kowadło pół deski z bramy. Crycket dosypuje gwoździe: trzy szybko, czwarty po namyśle."),
    4: (54, "Bęben rzadkości zwalnia: RARE, EPIC, LEGENDARY. Twarz kota robi się złota… i jeszcze jedno tyknięcie."),
    5: (13, "Crycket patrzy na deskę. Nad jego głowę wchodzi wielka rękawica kowala."),
    6: (57, "Plac o świcie, mgła. Wilki w swetrze odsuwają się od dziury w bramie, babcia trzyma koniec włóczki."),
    7: (43, "Z ciemności nad małym kotem otwiera się wielkie fioletowe oko."),
    8: (43, "Kamienna dłoń próbuje złapać Crycketa i chybia, a on biegnie z włóczką wokół nóg. Olbrzym powoli leci jak ścięte drzewo."),
    9: (45.8, "Crycket wskakuje na leżącego Strażnika i uderza z całej siły w kryształ. Od miecza odpada kawałek."),
    10: (48.5, "Kamienna dłoń zamyka się wokół Crycketa. Blocky zapala się na turkusowo i odzywa się głosem taty. Palce stają."),
    11: (43, "Crycket odkłada miecz, podnosi jedną łapkę i delikatnie puka w kryształ. Cisza. Fioletowa skorupa pęka."),
    12: (57, "Strażnik wstaje i odsuwa się. Za nim stoi puste drzewo z małymi drzwiczkami, a muchomory zapalają się aż do progu."),
    13: (52, "Crycket liczy: na włóczce został jeden luźny krok. Drzwiczki uchylają się same, na jego twarz pada ciepłe światło."),
}
BIEL, ZOLTY, FIOL, SZARY, TURKUS = (255, 255, 255), (255, 210, 80), (190, 120, 255), (206, 214, 224), (120, 235, 225)
DUZE = [(0.0, 3.3, "MY SWORD IS MADE OF THE GATE", ZOLTY), (T["zloto"], T["tik"], "LEGENDARY", ZOLTY), (T["tik"], 25.5, "COMMON", SZARY), (T["oko2"], 37.4, "ROUND TWO", FIOL),
        (T["minus"], 45.7, "-2", BIEL), (T["garsc"] + 0.28, T["garsc"] + 2.0, "DAD'S VOICE", TURKUS), (59.95, 61.6, "LEVEL UP · LV. 11", ZOLTY)]


if __name__ == "__main__":
    zloz(5, sys.argv[1], czasy5, OPIS, napisy(LEKTOR, NAPISY), DUZE, KONIEC, "WHAT'S BEHIND THE DOOR?", "EP. 6 SOON")
