"""Ikony mikstur i karnetu 2X FISH w sklepie za Robuxy (D-353, Paweł 26.12.2026).

  ShopIconPotionExpS/L, ShopIconPotionFishS/L   butelki z arkusza Higgsfield (nano_banana_2_1, 26.12.2026, jeden wariant)
                                                assets/raw/SklepMikstury2612/mikstury_arkusz.png + naklejka „x2”
  ShopIconFish2x                                złota rybka z gry (GoldFish) + naklejka „x2”, bez generowania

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
ARKUSZ = os.path.join(KORZEN, "assets", "raw", "SklepMikstury2612", "mikstury_arkusz.png")
RYBKA = os.path.join(KORZEN, "assets", "processed", "GoldFish.png")
POLA = {"ShopIconPotionExpS": (0, 0), "ShopIconPotionExpL": (1, 0), "ShopIconPotionFishS": (0, 1), "ShopIconPotionFishL": (1, 1)}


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


def zloz(im: Image.Image, wys: float, x: float) -> Image.Image:
    """obraz o wysokości `wys` (ułamek pola), środek w x, plus naklejka x2 w prawym dolnym rogu"""
    c = R * S
    o = Image.new("RGBA", (c, c), (0, 0, 0, 0))
    f = min(c * wys / im.height, c * 0.9 / im.width)
    im = im.resize((round(im.width * f), round(im.height * f)), Image.LANCZOS)
    o.alpha_composite(im, (max(0, round(c * x - im.width / 2)), round((c - im.height) / 2)))
    return D306._naklejka(o, "x2", 400, 400, 88, 106).resize((R, R), Image.LANCZOS)


def main() -> None:
    ark = Image.open(ARKUSZ)
    p = ark.width // 2
    ikony = {}
    for nazwa, (i, j) in POLA.items():
        ikony[nazwa] = zloz(wytnij(ark.crop((i * p, j * p, i * p + p, j * p + p))), 0.98 if nazwa.endswith("L") else 0.84, 0.44)
    ryb = Image.open(RYBKA).convert("RGBA")
    ikony["ShopIconFish2x"] = zloz(ryb.crop(ryb.getbbox()), 0.86, 0.47)
    pod = Image.new("RGB", (len(ikony) * 270 + 10, 380), (150, 200, 240))
    for n, (nazwa, im) in enumerate(ikony.items()):
        im.save(os.path.join(WYJ, nazwa + ".png"))
        for bok, x, y in ((256, n * 270 + 12, 10), (72, n * 270 + 100, 290)):
            m = im.resize((bok, bok), Image.LANCZOS)
            pod.paste(m, (x, y), m)
    pod.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(KORZEN, "assets", "makiety", "candy-sky", "53_ikony_mikstur.jpg"), quality=92)


if __name__ == "__main__":
    main()
