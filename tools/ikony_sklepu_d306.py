"""Ikony nowych produktów sklepu za Robuxy (D-306, Karol 19.12.2026; agent Karola) — złożone w PIL z grafik gry,
bez generowania (jak ikony AUTO PASS, SKIP PASS i tempa walki z tools/ikony_tempa_walki.py).

  ShopIconExp2x.png   karnet 2X EXP: gwiazda doświadczenia z heksa drzewka (HexExp) + naklejka „x2”
  ShopIconExp30.png   2X EXP na 30 min: ta sama gwiazda + naklejka „x2” + pigułka „30 MIN” z zegarkiem

STARTER PACK i VIP biorą gotowe ikony sklepu (assets/processed/SklepRobux/ShopIconStarter.png, ShopIconVip.png).

    python -B tools/ikony_sklepu_d306.py     → assets/processed/SklepRobux/ShopIconExp2x.png, ShopIconExp30.png
"""
from __future__ import annotations

import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.dont_write_bytecode = True
KORZEN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(KORZEN, "tools"))
import ikony_tempa_walki as ITW  # noqa: E402

WYJ = os.path.join(KORZEN, "assets", "processed", "SklepRobux")
GWIAZDA = os.path.join(KORZEN, "assets", "processed", "DrzewkoHeksy", "HexExp.png")
R, S = ITW.R, ITW.S
CZARNY = ITW.CZARNY


def _gwiazda(skala: float, x: int, y: int) -> Image.Image:
    c = R * S
    o = Image.new("RGBA", (c, c), (0, 0, 0, 0))
    g = Image.open(GWIAZDA).convert("RGBA")
    b = int(c * skala)
    g = g.resize((b, b), Image.LANCZOS)
    o.alpha_composite(g, (int(x * S), int(y * S)))
    return o


def _naklejka(obraz: Image.Image, tekst: str, cx: int, cy: int, r: int, px: int) -> Image.Image:
    """naklejka jak w ikonach tempa walki (białe kółko, czarny kontur, czerwony napis) w dowolnym miejscu"""
    k = lambda v: int(v * S)  # noqa: E731
    d = ImageDraw.Draw(obraz)
    font = ImageFont.truetype(ITW.FONT, k(px))
    bb = d.textbbox((0, 0), tekst, font=font)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    cx, cy, r = k(cx), k(cy), k(r)
    d.ellipse((cx - r - k(14), cy - r - k(14), cx + r + k(14), cy + r + k(14)), fill=CZARNY)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, 255))
    d.text((cx - w // 2 - bb[0], cy - h // 2 - bb[1] + k(4)), tekst, font=font, fill=(214, 52, 74, 255),
           stroke_width=k(4), stroke_fill=(120, 20, 40, 255))
    return obraz


def _pigulka(obraz: Image.Image, tekst: str) -> Image.Image:
    """niebieska pigułka na całą szerokość dołu: zegarek i napis (np. „30 MIN”), gruby czarny kontur"""
    k = lambda v: int(v * S)  # noqa: E731
    d = ImageDraw.Draw(obraz)
    x0, y0, x1, y1 = k(26), k(382), k(486), k(490)
    d.rounded_rectangle((x0 - k(12), y0 - k(12), x1 + k(12), y1 + k(12)), radius=k(66), fill=CZARNY)
    pas = ITW._gradient(x1 - x0, y1 - y0, (110, 200, 255), (40, 110, 230))
    maska = Image.new("L", (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(maska).rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), radius=k(54), fill=255)
    obraz.paste(pas, (x0, y0), maska)
    # zegarek: białe kółko z czarnym konturem i wskazówkami
    cx, cy, r = x0 + k(62), (y0 + y1) // 2, k(38)
    d.ellipse((cx - r - k(9), cy - r - k(9), cx + r + k(9), cy + r + k(9)), fill=CZARNY)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, 255))
    d.line([(cx, cy), (cx, cy - k(25))], fill=CZARNY, width=k(9))
    d.line([(cx, cy), (cx + k(19), cy + k(8))], fill=CZARNY, width=k(9))
    font = ImageFont.truetype(ITW.FONT, k(86))
    bb = d.textbbox((0, 0), tekst, font=font)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    lewo = cx + r + k(22)
    tx = lewo + ((x1 - k(18)) - lewo - w) // 2 - bb[0]
    ty = (y0 + y1) // 2 - h // 2 - bb[1] + k(3)
    d.text((tx, ty), tekst, font=font, fill=(255, 255, 255, 255), stroke_width=k(7), stroke_fill=CZARNY)
    return obraz


def zrob() -> list:
    os.makedirs(WYJ, exist_ok=True)
    pliki = []
    o = ITW._naklejka(_gwiazda(0.86, 8, 4), "x2").resize((R, R), Image.LANCZOS)
    p = os.path.join(WYJ, "ShopIconExp2x.png")
    o.save(p)
    pliki.append(p)
    o = _gwiazda(0.74, 34, -6)
    o = _naklejka(o, "x2", 404, 262, 86, 104)
    o = _pigulka(o, "30 MIN").resize((R, R), Image.LANCZOS)
    p = os.path.join(WYJ, "ShopIconExp30.png")
    o.save(p)
    pliki.append(p)
    return pliki


if __name__ == "__main__":
    for p in zrob():
        print(os.path.relpath(p, KORZEN))
