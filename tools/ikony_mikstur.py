"""Ikony mikstur w sklepie za Robuxy i nagród dziennych (D-353, D-354, Paweł 26.12.2026).

  ShopIconPotionExp / Gems / Stats           butelki z arkuszy Higgsfield (nano_banana_2_1, 26.12.2026, jeden wariant)
                                             + naklejka „x2”, „+3”, „+10%”
  ShopIconDailyCalendar, ShopIconDailyChest  przycisk nagród dziennych w HUD i skrzynia siódmego dnia
  Arkusze: assets/raw/SklepMikstury2612/mikstury_arkusz.png (butelka EXP) i arkusz2.png (reszta)

    python -B tools/ikony_mikstur.py     → assets/processed/SklepRobux/*.png + podgląd w assets/makiety/candy-sky/
"""
from __future__ import annotations

import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.dont_write_bytecode = True
KORZEN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(KORZEN, "tools"))
import ikony_sklepu_d306 as D306  # noqa: E402

R, S, WYJ = D306.R, D306.S, D306.WYJ
RAW = os.path.join(KORZEN, "assets", "raw", "SklepMikstury2612")
# nazwa: (arkusz, kolumna, wiersz, wysokość w polu, środek x, naklejka (napis, rozmiar pisma, promień))
IKONY = {
    "ShopIconPotionExp": ("mikstury_arkusz.png", 0, 0, 0.90, 0.44, ("x2", 88, 106)),
    "ShopIconPotionGems": ("arkusz2.png", 0, 0, 0.90, 0.44, ("+3", 88, 106)),
    "ShopIconPotionStats": ("arkusz2.png", 1, 0, 0.90, 0.44, ("+10%", 96, 66)),
    "ShopIconDailyCalendar": ("arkusz2.png", 0, 1, 0.98, 0.5, None),
    "ShopIconDailyChest": ("arkusz2.png", 1, 1, 0.98, 0.5, None),
}


def wytnij(im: Image.Image) -> Image.Image:
    """biel dotykająca brzegu → przezroczystość; miękka krawędź z jasności (kontur jest czarny)"""
    im = im.convert("RGB")
    ram = Image.new("RGB", (im.width + 2, im.height + 2), (255, 255, 255))
    ram.paste(im, (1, 1))
    ImageDraw.floodfill(ram, (0, 0), (255, 0, 255), thresh=60)
    r, g, b = ram.split()
    tlo = ImageChops.multiply(ImageChops.multiply(r.point(lambda v: 255 * (v == 255)), g.point(lambda v: 255 * (v == 0))),
                              b.point(lambda v: 255 * (v == 255))).crop((1, 1, im.width + 1, im.height + 1))
    # piksele konturu tuż przy tle mieszają czerń z bielą: krycie = ciemność, kolor = czerń konturu
    przy = ImageChops.subtract(tlo.filter(ImageFilter.MaxFilter(5)), tlo)
    kryje = ImageChops.invert(im.convert("L")).point(lambda v: min(255, v * 255 // 225))
    a = Image.composite(kryje, ImageChops.invert(tlo), przy)
    w = Image.composite(Image.new("RGB", im.size, (18, 14, 26)), im, przy).convert("RGBA")
    w.putalpha(a)
    return w.crop(w.getbbox())


def zloz(im: Image.Image, wys: float, x: float, naklejka) -> Image.Image:
    """obraz o wysokości `wys` (ułamek pola), środek w x, i naklejka w prawym dolnym rogu"""
    c = R * S
    o = Image.new("RGBA", (c, c), (0, 0, 0, 0))
    f = min(c * wys / im.height, c * (0.9 if naklejka else 0.98) / im.width)
    im = im.resize((round(im.width * f), round(im.height * f)), Image.LANCZOS)
    o.alpha_composite(im, (max(0, round(c * x - im.width / 2)), round((c - im.height) / 2)))
    if naklejka:
        o = D306._naklejka(o, naklejka[0], 400, 400, naklejka[1], naklejka[2])
    return o.resize((R, R), Image.LANCZOS)


def main() -> None:
    ikony = {}
    for nazwa, (plik, i, j, wys, x, naklejka) in IKONY.items():
        ark = Image.open(os.path.join(RAW, plik))
        p = ark.width // 2
        ikony[nazwa] = zloz(wytnij(ark.crop((i * p, j * p, i * p + p, j * p + p))), wys, x, naklejka)
    pod = Image.new("RGB", (len(ikony) * 270 + 10, 380), (150, 200, 240))
    for n, (nazwa, im) in enumerate(ikony.items()):
        im.save(os.path.join(WYJ, nazwa + ".png"))
        for bok, x, y in ((256, n * 270 + 12, 10), (72, n * 270 + 100, 290)):
            m = im.resize((bok, bok), Image.LANCZOS)
            pod.paste(m, (x, y), m)
    pod.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(KORZEN, "assets", "makiety", "candy-sky", "53_ikony_mikstur.jpg"), quality=92)


if __name__ == "__main__":
    main()
