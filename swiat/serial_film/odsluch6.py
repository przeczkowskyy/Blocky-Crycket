#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Podgląd do odsłuchu odcinka 6 (dane; składanie w odsluch.py).

    python -B swiat/serial_film/odsluch6.py <plik.mp4>
"""
import sys

import czasy6
from czasy6 import KONIEC, LEKTOR, NAPISY, T, UJECIA
from odsluch import napisy, zloz

OPIS = {  # numer: (sekunda odcinka 5 na tło, opis obrazu)
    1: (67, "Włóczka napina się z brzękiem. Crycket stoi w pustym pniu, a ściany aż po czubek pokrywają setki rysunków."),
    2: (13, "Krzesło. Koc złożony w kostkę. Luneta wycelowana w dziurkę w korze. Obok butelka po mleku z dwoma kotkami."),
    3: (31, "Widok przez lunetę: szpara w bramie, plac, jego własne okno i łóżko z kołdrą."),
    4: (67, "Kamera wspina się po rysunkach: plac, okno, łóżko, dzień po dniu. W głębi, za progiem, przechodzi cień. Potem Crycket z głową w garnku."),
    5: (49.5, "Spada jedna kartka. Blocky łapie ją, zapala się na turkusowo i szepcze głosem taty."),
    6: (13, "Siedem gwoździ. Na każdym tylko oderwany róg: czubek tortu z jedną świeczką, z dwiema… z siedmioma."),
    7: (43, "Crycket chce zawołać tatę. Kamienny palec zamyka mu pyszczek. Za jego plecami pręgowana łapa kładzie coś na krześle."),
    8: (67, "Szelest. Crycket odwraca się do krzesła. Leży na nim kartka."),
    9: (49.5, "Atrament jeszcze błyszczy. Na rysunku mały kot stoi tyłem i patrzy na ścianę pełną rysunków."),
    10: (67, "Łapa odwraca kartkę. Cztery słowa. Trzy sekundy zupełnej ciszy."),
    11: (43, "Crycket wybiega. Na mchu mokre ślady łap, w następnej bramie kołysze się mała klapka ze znakiem krowy."),
    12: (43, "Włóczka zatrzymuje go w biegu. Patrzy na supeł, patrzy na bramę i odwiązuje go."),
    13: (31, "Babcia zwija luźną włóczkę. Na końcu wisi rysunek Crycketa: on i babcia, a pod nimi BACK SOON."),
}
BIEL, ZOLTY, TURKUS = (255, 255, 255), (255, 210, 80), (120, 235, 225)
DUZE = [(0.0, 3.6, "TEN STEPS AWAY", ZOLTY), (T["licznik"][0], 13.6, "DAY 1", BIEL), (13.6, 14.9, "DAY 812", BIEL), (14.9, 16.0, "DAY 2,555", ZOLTY),
        (T["zapala"], 23.2, "DAD'S VOICE", TURKUS), (T["napis"], 48.3, "YOU GOT SO BIG", BIEL), (T["wstawka"], T["twarz"], "BACK SOON", BIEL)]


if __name__ == "__main__":
    zloz(6, sys.argv[1], czasy6, OPIS, napisy(LEKTOR, NAPISY), DUZE, KONIEC, "DID YOU SEE HIM?", "EP. 7 SOON", film="ujecia/s1e5/odcinek5_master.mp4")
