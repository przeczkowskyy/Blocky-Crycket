# -*- coding: utf-8 -*-
"""Odcinek 2 serii „W tym miasteczku”: „Nigdy powyżej +9”. Kolejność i długość ujęć (film3.py), kwestie i napisy."""
FPS = 30
PLAN = [("kuznia", 3.4), ("plusy", 3.5), ("stop", 1.4), ("nic", 2.3), ("dziesiec", 2.1), ("kowala", 1.6), ("lawka", 1.2), ("koty", 1.4),
        ("papa", 3.6), ("krzyk", 2.0), ("zrozumial", 2.3), ("jedenascie", 1.0), ("rosnie", 2.3), ("wkapuscie", 4.9)]
CIOSY = (1.35, 2.05, 2.75)                                                    # uderzenia +1, +5, +9 w ujęciu „plusy”
CHRUP = 2.25                                                                  # w ujęciu „papa”: paszcza ucina piosenkę
POCZ = {}
_t = 0.0
for _n, _d in PLAN:
    POCZ[_n] = round(_t, 3)
    _t += _d
DL = dict(PLAN)
RAZEM = round(_t, 3)
N = round(RAZEM * FPS)
# kwestia: (głos, tekst, ujęcie, przesunięcie od początku ujęcia); „|” dzieli napis na części pokazywane po kolei; b1–b3 mają duże liczby w montaz3.py
KWESTIE = {
    "a1": ("lektor", "W tym miasteczku kowal | ulepszy ci wszystko, | ale nigdy powyżej | plus dziewięć.", "kuznia", 0.0),
    "a2": ("lektor", "Patryk przyniósł | kapustkę.", "plusy", 0.1),
    "b1": ("lektor", "Plus jeden!", "plusy", CIOSY[0]),
    "b2": ("lektor", "Plus pięć!", "plusy", CIOSY[1]),
    "b3": ("lektor", "Plus dziewięć!", "plusy", CIOSY[2]),
    "a4": ("lektor", "Kowal powiedział: stop.", "stop", 0.05),
    "a5": ("lektor", "Patryk nie powiedział nic.", "nic", 0.15),
    "a6": ("lektor", "Kapustka zjadła kowala.", "kowala", 0.05),
    "a7": ("lektor", "Potem ławkę.", "lawka", 0.05),
    "a8": ("lektor", "Potem dwa koty.", "koty", 0.05),
    "k1": ("kot", "Patryyyyyyk!", "krzyk", 0.05),
    "a9": ("lektor", "I wtedy Patryk zrozumiał, | co musi zrobić.", "zrozumial", 0.1),
    "a10": ("lektor", "W tym miasteczku | wszyscy mieszkamy | w wielkiej kapuście.", "wkapuscie", 0.35),
}
