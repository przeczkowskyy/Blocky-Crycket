# -*- coding: utf-8 -*-
"""Film 2 „Ostatnia kapustka”: kolejność i długość ujęć (film2.py), kwestie i napisy (glos_lokalny.py, montaz2.py)."""
FPS = 30
# ujęcie, długość w sekundach
PLAN = [("walka", 2.7), ("oprocz", 1.6), ("kapustka", 2.6), ("pilnuje", 3.0), ("lore", 3.3), ("jedna", 1.9), ("portal", 2.1), ("frita", 3.6),
        ("atak", 2.2), ("kupa", 1.4), ("zgniot", 1.2), ("krzyk", 1.9), ("onie", 1.9), ("vs", 2.2), ("ostrzal", 2.0), ("lutnia", 1.7),
        ("lezy", 2.0), ("lapie", 1.2), ("cios", 1.5), ("uczta", 2.7), ("final", 3.6)]
POCZ = {}
_t = 0.0
for _n, _d in PLAN:
    POCZ[_n] = round(_t, 3)
    _t += _d
DL = dict(PLAN)
RAZEM = round(_t, 3)
N = round(RAZEM * FPS)
# kwestia: (głos, tekst, ujęcie, przesunięcie od początku ujęcia); bez pliku wav kwestia jest samym napisem; d1 i d2 mają własne duże napisy w montaz2.py
KWESTIE = {
    "a1": ("lektor", "W tym miasteczku każdy walczy z potworami.", "walka", 0.0),
    "a2": ("lektor", "Oprócz Patryka.", "oprocz", 0.1),
    "k1": ("kot", "Patryk, kapustka?", "kapustka", 0.35),
    "a3": ("lektor", "On jej nie je. On jej pilnuje.", "pilnuje", 0.1),
    "a4": ("lektor", "Sto lat temu Papa Fritas ukradł wszystkie kapustki.", "lore", 0.05),
    "a5": ("lektor", "Została tylko jedna.", "jedna", 0.05),
    "a6": ("lektor", "I dzisiaj po nią wrócił.", "portal", 0.15),
    "d1": ("lektor", "Papa Fritas!", "frita", 0.65),
    "a7": ("lektor", "Koty próbowały go zatrzymać.", "atak", 0.0),
    "a8": ("lektor", "Nie wyszło.", "kupa", 0.15),
    "d2": ("lektor", "Kapustka!", "zgniot", 0.5),
    "k2": ("kot", "Patryyyyyyk!", "krzyk", 0.1),
    "a9": ("lektor", "O nie.", "onie", 1.15),
    "a10": ("lektor", "Patryk kontra Papa Fritas.", "vs", 0.1),
    "k3": ("kot", "Patryk, łap miecz!", "lezy", 0.25),
    "a11": ("lektor", "Jeden cios.", "cios", 0.3),
    "a12": ("lektor", "I tak miasteczko dostało darmowe frytki.", "uczta", 0.1),
    "a13": ("lektor", "Nigdy nie ruszaj kapustki Patryka.", "final", 0.1),
}
