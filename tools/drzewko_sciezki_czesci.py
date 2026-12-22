#!/usr/bin/env python3
"""Dodatkowe części okna drzewka ze ścieżkami (Karol 22.12.2026): czerwony kafel heksa (z fioletowego, sama zmiana barwy),
grot strzałki w czterech kierunkach (biały z czarnym obrysem — kolor nadaje ImageColor3) i kłódka na zamknięte heksy.

    python tools/drzewko_sciezki_czesci.py   ->  assets/processed/CandyDrzewko/DrzHeksCzerwony.png (256 px, podgląd),
        ostre/DrzHeksCzerwony512.png (do gry, jak pozostałe kafle), DrzGroty.png, DrzKlodka.png

DrzGroty.png: 512 × 128, pola 128 px w kolejności prawo, dół, lewo, góra (ImageRectOffset = 128 × numer).
"""
import colorsys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/processed/CandyDrzewko"
INK = (16, 14, 20, 255)


def przebarw(zrodlo: str, cel: str, odcien: float, nasycenie: float, jasnosc: float):
    """Zmiana barwy kolorowych pikseli (obrys i biel zostają)."""
    im = np.asarray(Image.open(OUT / f"{zrodlo}.png").convert("RGBA")).astype(np.float32) / 255
    out = im.copy()
    h, w, _ = im.shape
    for y in range(h):
        for x in range(w):
            r, g, b, a = im[y, x]
            if a == 0:
                continue
            H, L, S = colorsys.rgb_to_hls(r, g, b)
            if S > 0.12 and L > 0.16:  # granatowy obrys zostaje; blask gaśnie do bieli bez kropek
                S *= min(1, max(0, (0.95 - L) / 0.08))
                out[y, x, :3] = colorsys.hls_to_rgb(odcien, min(1, L * (jasnosc if S > 0.05 else 1)), min(1, S * nasycenie))
    Image.fromarray((out * 255).round().astype(np.uint8), "RGBA").save(OUT / f"{cel}.png")


def groty():
    S = 4
    b = 128 * S
    k = Image.new("RGBA", (b, b), (0, 0, 0, 0))
    d = ImageDraw.Draw(k)
    pkt = [(30, 18), (112, 64), (30, 110), (46, 64)]
    pkt = [(x * S, y * S) for x, y in pkt]
    d.polygon(pkt, fill=INK)
    d.line(pkt + [pkt[0], pkt[1]], fill=INK, width=20 * S, joint="curve")
    for x, y in pkt:
        d.ellipse((x - 10 * S, y - 10 * S, x + 10 * S, y + 10 * S), fill=INK)
    d.polygon(pkt, fill=(255, 255, 255, 255))
    k = k.resize((128, 128), Image.LANCZOS)
    ark = Image.new("RGBA", (512, 128), (0, 0, 0, 0))
    for i in range(4):  # prawo, dół, lewo, góra
        ark.paste(k.rotate(-90 * i), (128 * i, 0))
    ark.save(OUT / "DrzGroty.png")


def klodka():
    S = 4
    k = Image.new("RGBA", (128 * S, 128 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(k)
    def r(x0, y0, x1, y1, p, f):
        d.rounded_rectangle((x0 * S, y0 * S, x1 * S, y1 * S), p * S, fill=f)
    d.arc((34 * S, 8 * S, 94 * S, 80 * S), 180, 360, fill=INK, width=26 * S)
    r(34, 42, 60, 66, 0, INK); r(68, 42, 94, 66, 0, INK)
    d.arc((41 * S, 15 * S, 87 * S, 73 * S), 180, 360, fill=(206, 216, 230, 255), width=12 * S)
    r(41, 42, 53, 62, 0, (206, 216, 230, 255)); r(75, 42, 87, 62, 0, (206, 216, 230, 255))
    r(16, 52, 112, 122, 18, INK)
    r(23, 59, 105, 115, 12, (244, 178, 30, 255))
    r(23, 59, 105, 82, 12, (255, 214, 74, 255)); r(23, 72, 105, 84, 0, (244, 178, 30, 255))
    d.ellipse((54 * S, 76 * S, 74 * S, 96 * S), fill=INK)
    r(60, 90, 68, 106, 3, INK)
    k.resize((128, 128), Image.LANCZOS).save(OUT / "DrzKlodka.png")


if __name__ == "__main__":
    przebarw("DrzHeksFioletowy", "DrzHeksCzerwony", 4 / 360, 1.15, 0.94)
    przebarw("ostre/DrzHeksFioletowy512", "ostre/DrzHeksCzerwony512", 4 / 360, 1.15, 0.94)
    groty()
    klodka()
    print("ok")
