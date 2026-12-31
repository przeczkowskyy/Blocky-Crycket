#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Okładka odcinka: osobny kadr (okladka1_kadr.py … okladka6_kadr.py) albo klatka filmu, korekcja barw i tytuł w środku bezpiecznym (Instagram przycina siatkę do 3:4).

    python -B swiat/serial_film/okladka1.py <kadr.png> <wyjscie.jpg> [--uj 14] [--y 420] [--odc 1] [--szer 1080]
--uj = numer ujęcia, z którego brać nastawy koloru (KOREKTA w montaz1.py).
"""
import sys

import cv2
import numpy as np
from PIL import Image

import montaz1 as m

ODC = m.opcja("--odc", "1")
if ODC in ("2", "3", "4", "5", "6"):
    __import__("montaz" + ODC)                                                  # podmienia KOREKTA w montaz1


def main():
    kadr, wyj = sys.argv[1], sys.argv[2]
    uj, y = int(m.opcja("--uj", "14")), float(m.opcja("--y", "420"))
    im = cv2.cvtColor(cv2.imread(kadr), cv2.COLOR_BGR2RGB)
    if im.shape[1] != m.SZ:
        im = cv2.resize(im, (m.SZ, m.WY), interpolation=cv2.INTER_LANCZOS4)
        im = cv2.addWeighted(im, 1.35, cv2.GaussianBlur(im, (0, 0), 1.3), -0.35, 0)
    im = m.gradacja(im, uj, 1)
    cien = np.exp(-(((np.arange(m.WY) / m.S - y - 60) / 260.0) ** 2))[:, None, None] * 0.38    # lekki cień pod tytułem
    k = Image.fromarray((im * (1 - cien)).astype(np.uint8)).convert("RGBA")
    g, d = {"1": ("THE GATE TOOK", "MY DAD"), "2": ("MY DAD KNOCKS", "THREE TIMES"), "3": ("MY FIRST BOSS", "FIGHT"), "4": ("MY GRANDMA IS", "LEVEL 99"), "5": ("MY SWORD IS MADE", "OF THE GATE"), "6": ("TEN STEPS", "AWAY")}[ODC]
    r = 112 if len(g) > 14 else 138                                                    # dłuższa linia mieści się tylko mniejszą czcionką
    m.wklej(k, m.napis(g, m.BIALY, r, 1040), 540, y - r / 2)
    m.wklej(k, m.napis(d, m.BIALY, r, 1040), 540, y + r / 2)
    m.wklej(k, m.napis("EP. " + ODC, m.ZOLTY, 78), 540, y + 190)
    k.convert("RGB").save(wyj, quality=94)


if __name__ == "__main__":
    main()
