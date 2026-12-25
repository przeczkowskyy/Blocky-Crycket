# -*- coding: utf-8 -*-
"""Klatka filmu -> rysunek tuszem na papierze: „rysunki taty” z odcinka 6 i wspomnienie z odcinka 9.

    python -B swiat/serial_film/tusz.py <klatka.png> <rysunek.png> [<klatka2.png> <rysunek2.png> …]

Bez karty graficznej, ok. 1 s na rysunek. Brać surowe klatki z renderu (bez napisów).
Ta sama liczba w `ziarno` daje ten sam papier i te same fale kreski, więc w ruchu zmieniać ją co 3-4 klatki
(rysunek wtedy „żyje”), a na nieruchomych kartkach dać każdej inną.
"""
import sys
import cv2
import numpy as np

cv2.setNumThreads(1)                                   # nie zabiera procesora innym pracom
PAPIER = (206, 228, 240)                               # BGR
TUSZ = (52, 34, 26)
# prog jasnosci, kat kreskowania, odstep kresek, grubosc: im ciemniej, tym wiecej warstw
WARSTWY = ((0.40, 0.80, 7.0, 0.46), (0.25, -0.75, 7.0, 0.50), (0.13, 0.05, 6.0, 0.62))


def tusz(klatka, szer=700, ziarno=1, margines=34):
    wys = int(szer * klatka.shape[0] / klatka.shape[1])
    im = cv2.resize(klatka, (szer, wys), interpolation=cv2.INTER_AREA)
    for _ in range(3):                                 # futro znika, zostają plamy i krawędzie
        im = cv2.bilateralFilter(im, 9, 32, 9)
    g = cv2.createCLAHE(2.2, (6, 6)).apply(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)).astype(np.float32) / 255
    los = np.random.default_rng(ziarno)
    szum = lambda s: cv2.GaussianBlur(los.normal(0, 1, (wys, szer)).astype(np.float32), (0, 0), s)
    # kreska konturu (różnica dwóch rozmyć z ostrym progiem)
    d = cv2.GaussianBlur(g, (0, 0), 1.6) - 0.965 * cv2.GaussianBlur(g, (0, 0), 2.6)
    kontur = np.where(d > 0.004, 1.0, 1.0 + np.tanh(42 * (d - 0.004)))
    # kreskowanie cieni
    jasn = cv2.GaussianBlur(g, (0, 0), 5)
    y, x = np.mgrid[0:wys, 0:szer].astype(np.float32)
    fala, cien = szum(14) * 26, np.ones_like(g)
    for prog, kat, odstep, grub in WARSTWY:
        kr = np.sin((x * np.cos(kat) + y * np.sin(kat) + fala) * 2 * np.pi / odstep) * 0.5 + 0.5
        cien *= 1 - np.clip((prog - jasn) * 14, 0, 1) * (kr < grub) * 0.80
    t = np.clip(kontur, 0, 1) * cv2.GaussianBlur(cien.astype(np.float32), (0, 0), 0.6)
    # nierówny biały margines i ziarno papieru
    brzeg = np.minimum.reduce([x, szer - 1 - x, y, wys - 1 - y]) + szum(9) * 60
    t = 1 - (1 - t) * np.clip((brzeg - margines) / 10, 0, 1)
    pap, ink = np.array(PAPIER, np.float32), np.array(TUSZ, np.float32)
    wyn = (ink + (pap - ink) * t[..., None]) * (1 + szum(1.1) * 0.035)[..., None]
    return np.clip(wyn, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    A = sys.argv[1:]
    if len(A) < 2 or len(A) % 2:
        sys.exit(__doc__)
    for i, (skad, dokad) in enumerate(zip(A[::2], A[1::2]), 1):
        k = cv2.imdecode(np.fromfile(skad, np.uint8), cv2.IMREAD_COLOR)
        if k is None:
            sys.exit("nie czytam obrazu: " + skad)
        cv2.imencode(".png", tusz(k, ziarno=i))[1].tofile(dokad)
        print(dokad)
