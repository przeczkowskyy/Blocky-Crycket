# -*- coding: utf-8 -*-
"""Odcinek 1 „The Gate Took My Dad”: podział na ujęcia (sekundy) i chwile zdarzeń wspólne dla obrazu i dźwięku."""
UJECIA = [            # numer, od, do, nazwa
    (1, 0.0, 3.3, "tata idzie do bramy"),
    (2, 3.3, 7.2, "ostatnie spojrzenie i trzask wrót"),
    (3, 7.2, 11.5, "siedem świeczek"),
    (4, 11.5, 16.2, "zdmuchnięcie"),
    (5, 16.2, 20.3, "babcia przestaje dziergać"),
    (6, 20.3, 23.6, "północ, skrzyp drzwi"),
    (7, 23.6, 27.8, "babcia w burzy z tortem"),
    (8, 27.8, 30.9, "za beczką"),
    (9, 30.9, 35.8, "deska, talerz, trzy puknięcia"),
    (10, 35.8, 40.0, "coś odpukuje"),
    (11, 40.0, 44.2, "łapa zabiera tort"),
    (12, 44.2, 47.2, "błyskawica"),
    (13, 47.2, 50.6, "te same pręgi"),
    (14, 50.6, 52.4, "Daddy?"),
    (15, 52.4, 55.3, "łapa zastyga"),
    (16, 55.3, 58.1, "Go back to bed"),
]
CZAS = 59.5                                   # od 58,1 czerń
T = dict(
    trzask=6.72, zdmuch=15.74, druty_stop=18.95, dzwon=20.35, drzwi=22.45, deska=31.75, talerz=33.05,
    puk=(33.95, 34.50, 35.05), odpuk=(36.55, 37.20, 37.85), lapa=40.55, ciagnie=42.55, blysk=45.42, gwizd=52.75,
)
LEKTOR = {"l01": 0.32, "l02": 3.45, "l03": 7.50, "l04": 11.78, "l05": 16.62, "l06": 20.85, "l07": 23.95, "l08": 28.20,
          "l09": 38.22, "l10": 40.95, "l11": 44.42, "l12": 48.35, "l13a": 51.10, "babcia1": 55.95}
