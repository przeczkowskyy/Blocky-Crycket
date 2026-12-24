# -*- coding: utf-8 -*-
"""Odcinek 3 „My First Boss Fight”: podział na ujęcia (sekundy) i chwile zdarzeń wspólne dla obrazu i dźwięku."""
UJECIA = [            # numer, od, do, nazwa
    (1, 0.0, 2.95, "lot w zwolnionym tempie"),
    (2, 2.95, 7.15, "Blocky zapala się w ciemności"),
    (3, 7.15, 9.0, "węzeł szalika"),
    (4, 9.0, 15.75, "skub i CHOMP"),
    (5, 15.75, 20.55, "imię dla Blocky'ego"),
    (6, 20.55, 22.35, "korek z butelki"),
    (7, 22.35, 27.2, "las za bramą"),
    (8, 27.2, 31.9, "siedem świeczek"),
    (9, 31.9, 36.6, "on też je zapalał"),
    (10, 36.6, 38.6, "korzeń się rusza"),
    (11, 38.6, 43.0, "Strażnik otwiera oczy"),
    (12, 43.0, 45.3, "kamień na kiju"),
    (13, 45.3, 47.6, "szarża"),
    (14, 47.6, 50.4, "świerszcz"),
    (15, 50.4, 52.7, "jeden palec"),
    (16, 52.7, 55.2, "pranie babci"),
    (17, 55.2, 63.4, "That was gentle"),
    (18, 63.4, 71.0, "ukrywa ciebie"),
    (19, 71.0, 76.3, "światła gasną"),
    (20, 76.3, 80.5, "babcia i druty"),
]
KONIEC, CZAS = 80.5, 82.0                     # od KONIEC czerń z napisem
T = dict(
    slime_son=6.55, skub=(11.60, 11.80), chrup=(14.50, 15.12), gwozdzie=(15.98, 16.24, 16.50, 17.02), bek=20.08, korek=21.80,
    pozytywka=27.2, urwana=36.92, korzen=37.0, oczy=40.9, tabl_boss=41.3, tabl_kot=44.55, krzyk=45.42, bonk=47.0, swierszcz=(47.95, 48.72),
    slime_bonk=49.55, pik=51.15, wystrzal=51.42, pranie=53.05, plask=53.95, klamerka=54.55,
    gasnie=(71.25, 71.80, 72.25, 74.10, 76.12), kapcie=76.75, szing=77.50, tabl_babcia=77.75,
)
LEKTOR = {"n01b": 0.28, "n02a": 3.20, "n03a": 7.30, "n04c": 9.10, "n04e": 12.00, "n05a": 17.22, "n06a": 23.00, "n07a": 27.35, "n08b": 32.15,
          "n09a": 43.20, "s1": 55.50, "ojcieca": 59.98, "s2": 61.40, "n10b": 63.55, "s3": 66.40, "s7": 72.75, "babciab": 78.05}
TEMPO = {"n04c": 1.08, "n04e": 1.08, "n05a": 1.05, "n07a": 1.06, "s1": 1.12, "s3": 1.12}      # szybciej bez zmiany wysokości głosu
NAPISY = {"n01b": "My first boss fight… lasted one second.", "n02a": "Something in the dark just learned my dad's secret. Me.",
          "n03a": "I had to find him first.", "n04c": "The hole was way too small for my head.", "n04e": "Luckily, slimes copy everything you do.",
          "n05a": "I named him Blocky. Because… look at him.", "n06a": "Nobody comes back from here. Nobody said it was beautiful.",
          "n07a": "Then I saw the candles. Seven. One for every birthday.", "n08b": "I'd been lighting them for him. He'd been lighting them… for me.",
          "n09a": "I had a rock. On a stick.", "s1": "Your father… asked me to keep you out.", "ojcieca": "Be gentle.", "s2": "…That was gentle.",
          "n10b": "Then why is he hiding from me?", "s3": "He is not hiding from you. He is hiding you.", "s7": "He knows. Run, little one.", "babciab": "Get behind me."}
