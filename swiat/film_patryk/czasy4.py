# -*- coding: utf-8 -*-
"""Odcinek 3 serii „W tym miasteczku”: „Ktoś zjada nam dom”. Kolejność i długość ujęć (film4.py), kwestie i napisy."""
FPS = 30
PLAN = [("dziura", 2.9), ("sciana", 1.5), ("dach", 1.3), ("marek", 1.9), ("zebranie", 2.7), ("papa", 3.0), ("chrupiacy", 3.2), ("winny", 2.1), ("noc", 2.7),
        ("krzyk", 2.0), ("przeprosil", 2.7), ("pada", 2.0), ("wiekszy", 2.9), ("polyka", 1.0), ("brzuch", 3.6)]
GRYZ = {"sciana": .72, "dach": .62, "marek": .92, "pada": .5}                 # chwila, w której coś znika w paszczy
KOP, STOP_PIOSENKI = .25, 3.0                                                 # „papa”: kopniak w drzwi i koniec piosenki
FRYTA = 2.65                                                                  # „chrupiacy”: kot odgryza frytkę
PLUSK = 1.4                                                                   # „winny”
CHRUPY = (1.62, 2.16)                                                         # „noc”: coś chrupie w ciemności
GULP = 1.6                                                                    # „przeprosil”
HUK = 1.15                                                                    # „pada”: ściana uderza o ziemię
KLAP = .8                                                                     # „polyka”
POCZ = {}
_t = 0.0
for _n, _d in PLAN:
    POCZ[_n] = round(_t, 3)
    _t += _d
DL = dict(PLAN)
RAZEM = round(_t, 3)
N = round(RAZEM * FPS)
# kwestia: (głos, tekst, ujęcie, przesunięcie od początku ujęcia); „|” dzieli napis na części pokazywane po kolei
KWESTIE = {
    "a1": ("lektor", "W tym miasteczku | mieszkamy w kapuście.", "dziura", 0.0),
    "a2": ("lektor", "I ktoś ją | w nocy zjada.", "dziura", 1.55),
    "a3": ("lektor", "W poniedziałek | zniknęła ściana.", "sciana", 0.05),
    "a4": ("lektor", "We wtorek dach.", "dach", 0.05),
    "a5": ("lektor", "W środę Marek.", "marek", 0.1),
    "a6": ("lektor", "Zwołaliśmy zebranie.", "zebranie", 0.05),
    "a7": ("lektor", "Patryk nie powiedział nic.", "zebranie", 1.15),
    "a8": ("lektor", "Papa Fritas był nowy.", "chrupiacy", 0.35),
    "a9": ("lektor", "I podejrzanie chrupiący.", "chrupiacy", 1.45),
    "a10": ("lektor", "Więc był winny.", "winny", 0.1),
    "a11": ("lektor", "Tej nocy | znowu coś chrupało.", "noc", 0.2),
    "k1": ("kot", "Patryyyyyyk!", "krzyk", 0.05),
    "a12": ("lektor", "Patryk nie przeprosił.", "przeprosil", 0.45),
    "a13": ("lektor", "W tym miasteczku | każdy Patryk | ma większego Patryka.", "wiekszy", 0.35),
}
