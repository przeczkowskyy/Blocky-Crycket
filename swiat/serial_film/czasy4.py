# -*- coding: utf-8 -*-
"""Odcinek 4 „My Grandma Is Level 99”: podział na ujęcia (sekundy) i chwile zdarzeń wspólne dla obrazu i dźwięku."""
UJECIA = [            # numer, od, do, nazwa
    (1, 0.0, 3.65, "paszcza wilka staje na drucie"),
    (2, 3.65, 6.30, "Strażnik zasłania dziurę"),
    (3, 6.30, 9.95, "oko gaśnie i wraca fioletowe"),
    (4, 9.95, 14.05, "trzy pary oczu"),
    (5, 14.05, 17.45, "Hold these, sweetie"),
    (6, 17.45, 19.55, "drut o drut, cisza"),
    (7, 19.55, 28.75, "walka na druty"),
    (8, 28.75, 32.95, "jeden sweter"),
    (9, 32.95, 37.35, "They looked cold"),
    (10, 37.35, 43.65, "fioletowe oko w dziurze"),
    (11, 43.65, 46.85, "Sit"),
    (12, 46.85, 50.95, "skrzynia spod łóżka"),
    (13, 50.95, 58.15, "LV. 99 i MILKMAN"),
    (14, 58.15, 64.05, "Somebody had to stay"),
    (15, 64.05, 67.25, "jeszcze jedna rzecz"),
    (16, 67.25, 73.75, "zdjęcie"),
    (17, 73.75, 76.75, "Is that my mom"),
    (18, 76.75, 80.85, "głos taty"),
]
KONIEC, CZAS = 80.85, 82.35                   # od KONIEC czerń z napisem
TAKT = 0.4                                    # walka idzie na siatce 150 uderzeń na minutę od 19.55
T = dict(
    stop=2.04, gasnie=6.62, mruga=(7.35, 7.70), fiolet=8.52, odsuwa=10.0, oczy=(11.25, 11.75, 12.25), bonk=13.42,
    okulary=14.62, na_nos=16.70, zgrzyt=17.75, cisza=19.20,
    walka=19.55, skok=(19.95, 22.75, 23.15), petla=(21.15, 24.35, 24.75), spirala=25.55, final=28.35,
    kurz=28.85, plus99=30.15, skomle=30.95, kicha=31.72, nitka=36.80,
    oko=37.42, pstryk=44.00, korek=45.72, ogon=(46.12, 46.36, 46.60),
    skrzynia=47.00, zamek=50.42, wieko=50.98, medal=51.85, akord=55.30, milkman=56.55,
    druty_stop=60.80, grzebie=64.10, plop=66.50, zdjecie=67.25, swiatlo=75.90, glos_taty=77.45,
)
LEKTOR = {"n01b": 0.28, "n02b": 3.92, "n03a": 6.75, "babcia6a_1": 15.02, "n04a": 26.02, "c01c": 33.22, "babcia6a_2": 35.48,
          "s1": 38.05, "babcia6a_3": 41.72, "babcia7_1": 44.27, "c02a": 48.25, "babcia6a_5": 52.32, "c03a": 56.55, "c04a": 58.72,
          "babcia6a_6": 61.92, "n05a": 64.35, "n06b": 67.72, "c05a": 74.12, "ojciecb": 77.45}
NAPISY = {"n01b": "My grandma knitted three wolves… into ONE sweater.", "n02b": "The Guardian was blocking the hole.",
          "n03a": "Then his eye… turned purple.", "babcia6a_1": "Hold these, sweetie.", "n04a": "And she never stopped knitting.",
          "c01c": "You… knitted them.", "babcia6a_2": "They looked cold.", "s1": "Where… is… the boy?",
          "babcia6a_3": "That is not him talking.", "babcia7_1": "Sit, Mittens.", "c02a": "Grandma… who ARE you?",
          "babcia6a_5": "I trained the greatest hero in the kingdom.", "c03a": "The MILKMAN?!", "c04a": "Then why don't you go get him?",
          "babcia6a_6": "…Somebody had to stay with you.", "n05a": "There was one more thing in there.",
          "n06b": "Everybody asks about my dad. Nobody ever asked about my mom. Not even me.", "c05a": "Is that… my mom?",
          "ojciecb": "Never tell him about his mom."}
