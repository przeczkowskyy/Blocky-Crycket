# -*- coding: utf-8 -*-
"""Odcinek 2 „My Dad Knocks Three Times”: podział na ujęcia (sekundy) i chwile zdarzeń wspólne dla obrazu i dźwięku."""
UJECIA = [            # numer, od, do, nazwa
    (1, 0.0, 4.95, "młotek i gwoździe o świcie"),
    (2, 4.95, 7.55, "deska przybita"),
    (3, 7.55, 10.25, "babcia: zły sen"),
    (4, 10.25, 13.25, "talerz za plecami"),
    (5, 13.25, 17.35, "DON'T LOOK FOR ME"),
    (6, 17.35, 21.25, "namiot z kołdry, kamień na kiju"),
    (7, 21.25, 25.55, "obok śpiącej babci, druty milkną"),
    (8, 25.55, 28.35, "plac we mgle"),
    (9, 28.35, 30.75, "trzy puknięcia"),
    (10, 30.75, 35.95, "trzy odpowiedzi, uśmiech"),
    (11, 35.95, 39.50, "czwarte puknięcie"),
    (12, 39.50, 44.05, "własny głos zza deski"),
    (13, 44.05, 47.90, "gwoździe wyskakują, deska pada"),
    (14, 47.90, 51.20, "mały slime"),
    (15, 51.20, 55.90, "powtarza wszystko"),
    (16, 55.90, 59.50, "gwiżdże kołysankę"),
    (17, 59.50, 63.00, "głos taty"),
    (18, 63.00, 67.70, "głos z głębi, latarnia gaśnie"),
]
CZAS = 69.2                                   # od 67,7 czerń z napisem
T = dict(
    mlot=(0.05, 0.43, 0.81), mlot_koniec=7.40, drapanie=15.25, bron_gotowa=20.05,
    krok=(21.55, 22.15, 22.75), skrzyp=23.25, druty_stop=23.42, druty_znow=24.65,
    puk=(28.75, 29.30, 29.85), odpuk=(32.00, 32.65, 33.30), odpuk4=36.00,
    glos_zza=40.35, gwozdzie=(44.40, 45.00, 45.60), deska_pada=46.30, oczy=47.00,
    przeciska=48.15, plop=49.75, swiatlo=56.15, gwizd=56.50, bron_spada=63.40, podmuch=66.55, ciemnosc=67.55,
)
LEKTOR = {"n01a": 0.90, "n02b": 5.12, "babcia_d": 8.10, "n03c": 10.50, "n04a": 13.55, "n05b": 17.70, "n06a": 25.95,
          "n07b": 34.40, "n08a": 37.05, "n09a": 42.10, "n10c": 51.40, "ojciec_b": 60.20}
NAPISY = {"n01a": "Last night, something behind this gate ate my birthday cake.", "n02b": "This morning, Grandma nailed it shut.",
          "babcia_d": "You had a bad dream, sweetie.", "n03c": "But my cake plate was back. Licked clean.",
          "n04a": "Except… for four words.", "n05b": "So that night… I went looking.", "n06a": "I knocked three times. Like she did.",
          "n07b": "Dad?", "n08a": "My dad… knocks three times.", "n09a": "That… was MY voice.",
          "n10c": "It was a slime. They copy everything they hear.", "ojciec_b": "He can never know I have a son."}
