# -*- coding: utf-8 -*-
"""Seria „Marek ginie codziennie”, odcinek 1 „Marek przeżył”. Kolejność i długość ujęć (marek1.py), kwestie i napisy."""
FPS = 30
PLAN = [("macha", 2.3), ("lozko", 1.7), ("galareta", 1.6), ("kowadlo", 1.5), ("jajko", 1.7), ("niezginal", 2.5), ("poludnie", 2.9), ("okno", 2.7), ("polnoc", 2.7),
        ("tlum", 2.1), ("cisza", 2.5), ("dwoch", 4.6)]
KIJ = 1.15                                                                    # „macha”: maczuga trafia
PYK = .15                                                                     # „lozko”: Marek wraca
LICZ = .75                                                                    # licznik przeskakuje
CHLUP = .8                                                                    # „galareta”
LUP = .8                                                                      # „kowadlo”
PLASK = .8                                                                    # „jajko”
PUDLA = (.5, 1.05)                                                            # „poludnie”: maczuga i kowadło obok
GONG = 1.2                                                                    # „polnoc”
CHRUP = 1.35                                                                  # „tlum”
PYKI = (.2, 1.0, 3.75)                                                        # „dwoch”: pierwszy, drugi i coś trzeciego pod kołdrą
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
    "a1": ("lektor", "W tym miasteczku | Marek ginie codziennie.", "macha", 0.0),
    "a2": ("lektor", "I codziennie wstaje.", "lozko", .1),
    "a3": ("lektor", "Raz przez galaretę.", "galareta", .03),
    "a4": ("lektor", "Raz przez kowala.", "kowadlo", .05),
    "a5": ("lektor", "Raz przez jajko.", "jajko", .05),
    "a6": ("lektor", "Aż pewnego dnia | Marek nie zginął.", "niezginal", .15),
    "a7": ("lektor", "Minęło południe.", "poludnie", 1.3),
    "a8": ("lektor", "Nic.", "poludnie", 2.3),
    "a9": ("lektor", "Ludzie zaczęli się martwić.", "okno", .2),
    "a10": ("lektor", "Marek przeżył cały dzień.", "polnoc", .05),
    "m2": ("marek", "Przeżyłem!", "polnoc", 1.4),
    "k1": ("tlum", "Mareeeeek!", "tlum", 0.0),
    "a11": ("lektor", "Udusiliśmy go z radości.", "cisza", .6),
    "m1": ("marek", "Cześć!", "dwoch", 1.15),
    "m3": ("marek", "Cześć?", "dwoch", 1.7),
    "a12": ("lektor", "W tym miasteczku jest teraz | dwóch Marków.", "dwoch", 2.25),
}
