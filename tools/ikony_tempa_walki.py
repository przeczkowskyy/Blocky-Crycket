"""Ikony heksów tempa walki i przepustki SKIP PASS (D-291, Karol 16.12.2026; agent Karola).

Rysowane w PIL bez generowania: gruby czarny kontur, płaska kreskówkowa farba z jaśniejszym blaskiem — jak reszta
heksów drzewka (assets/processed/DrzewkoHeksy). Strzałki „przewijania” (▶▶) w złocie, do tego naklejka ×2 / ×3 / ×4
czcionką gry (LuckiestGuy). SKIP PASS: ▶▶| w różu.

    python tools/ikony_tempa_walki.py        → assets/processed/TempoWalki/Hex{Speed2,Speed3,Speed4,SkipFight}.png
"""
from __future__ import annotations

import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

KORZEN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WYJ = os.path.join(KORZEN, "assets", "processed", "TempoWalki")
FONT = os.path.join(KORZEN, "assets", "fonts", "LuckiestGuy-Regular.ttf")
S = 3  # nadpróbkowanie
R = 512
CZARNY = (28, 22, 30, 255)


def _gradient(w: int, h: int, gora: tuple, dol: tuple) -> Image.Image:
    g = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(g)
    for y in range(h):
        t = y / max(1, h - 1)
        d.line([(0, y), (w, y)], fill=tuple(int(gora[i] + (dol[i] - gora[i]) * t) for i in range(3)) + (255,))
    return g


def _obrys(d: ImageDraw.ImageDraw, w: list, grubosc: int, kolor):
    """gruby, zaokrąglony kontur wielokąta (linia z kółkami w narożnikach) — szybciej niż filtr maksimum"""
    d.polygon(w, fill=kolor)
    d.line(w + [w[0]], fill=kolor, width=grubosc, joint="curve")
    r = grubosc // 2
    for x, y in w:
        d.ellipse((x - r, y - r, x + r, y + r), fill=kolor)


def _skurcz(w: list, o: float) -> list:
    sx = sum(p[0] for p in w) / len(w)
    sy = sum(p[1] for p in w) / len(w)
    return [(sx + (x - sx) * o, sy + (y - sy) * o) for x, y in w]


def _strzalki(z_paskiem: bool, gora, dol, blask) -> Image.Image:
    c = R * S
    k = lambda v: int(v * S)  # noqa: E731
    y0, y1, ym = k(130), k(382), k(256)
    if z_paskiem:
        ksztalty = [[(k(70), y0), (k(70), y1), (k(232), ym)], [(k(222), y0), (k(222), y1), (k(384), ym)],
                    [(k(398), y0), (k(446), y0), (k(446), y1), (k(398), y1)]]
    else:
        ksztalty = [[(k(48), k(84)), (k(48), k(352)), (k(226), k(218))], [(k(210), k(84)), (k(210), k(352)), (k(388), k(218))]]
    obraz = Image.new("RGBA", (c, c), (0, 0, 0, 0))
    d = ImageDraw.Draw(obraz)
    for w in ksztalty:
        _obrys(d, w, k(30), CZARNY)
    maska = Image.new("L", (c, c), 0)
    dm = ImageDraw.Draw(maska)
    for w in ksztalty:
        _obrys(dm, w, k(6), 255)
    obraz.paste(_gradient(c, c, gora, dol), (0, 0), maska)
    # blask: górna połowa pomniejszonego kształtu
    bl = Image.new("L", (c, c), 0)
    db = ImageDraw.Draw(bl)
    for w in ksztalty:
        db.polygon(_skurcz(w, 0.62), fill=140)
    db.rectangle((0, k(250), c, c), fill=0)
    obraz.paste(Image.new("RGBA", (c, c), blask), (0, 0), bl.filter(ImageFilter.GaussianBlur(k(5))))
    return obraz


def _naklejka(obraz: Image.Image, tekst: str) -> Image.Image:
    k = lambda v: int(v * S)  # noqa: E731
    d = ImageDraw.Draw(obraz)
    font = ImageFont.truetype(FONT, k(118))
    bbox = d.textbbox((0, 0), tekst, font=font)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    # kółko naklejki w prawym dolnym rogu, całe w obrazie (kontur 14 px, margines 6 px)
    cx, cy, r = k(388), k(388), k(104)
    d.ellipse((cx - r - k(14), cy - r - k(14), cx + r + k(14), cy + r + k(14)), fill=CZARNY)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, 255))
    d.text((cx - w // 2 - bbox[0], cy - h // 2 - bbox[1] + k(4)), tekst, font=font, fill=(214, 52, 74, 255),
           stroke_width=k(4), stroke_fill=(120, 20, 40, 255))
    return obraz


def zrob():
    os.makedirs(WYJ, exist_ok=True)
    zloto = ((255, 226, 92), (245, 150, 30), (255, 250, 210, 255))
    roz = ((255, 140, 200), (200, 50, 140), (255, 225, 240, 255))
    pliki = []
    for n in (2, 3, 4):
        o = _strzalki(False, *zloto)
        o = _naklejka(o, f"x{n}")
        o = o.resize((R, R), Image.LANCZOS)
        p = os.path.join(WYJ, f"HexSpeed{n}.png")
        o.save(p)
        pliki.append(p)
    o = _strzalki(True, *roz).resize((R, R), Image.LANCZOS)
    p = os.path.join(WYJ, "HexSkipFight.png")
    o.save(p)
    pliki.append(p)
    return pliki


if __name__ == "__main__":
    for p in zrob():
        print(os.path.relpath(p, KORZEN))
