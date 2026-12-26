#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ikony produktów Robux (Creator Hub) z przyjętych grafik sklepu. Roblox przycina ikonę do koła, więc treść stoi w środku.

    python -B tools/ikony_produktow.py [podglad.jpg]     # → assets/makiety/miniatura/produkty/<id>.png (512 × 512)

Ustawia je `python -B tools/produkty_roblox.py ikony --studio <id> --tylko …`.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZR = os.path.join(REPO, "assets", "processed")
CEL = os.path.join(REPO, "assets", "makiety", "miniatura", "produkty")
CZCIONKA = os.path.join(REPO, "assets", "fonts", "LuckiestGuy-Regular.ttf")
B = 1024
# id → (grafika, skala względem boku, środek x, góra y, kolor środka tła, kolor brzegu, napis)
IKONY = {
    "jajko1": ("SklepPremium/JajkoPremium.png", 0.80, 0.50, 0.12, "C77BFF", "35207E", "x1"),
    "jajko5": ("SklepPremium/JajkoPremium.png", 0.80, 0.50, 0.12, "C77BFF", "35207E", "x5"),
    "jajko10": ("SklepPremium/JajkoPremium.png", 0.80, 0.50, 0.12, "C77BFF", "35207E", "x10"),
    "demigod": ("RaceSelect/RaceDemigod_v3.png", 1.00, 0.50, 0.00, "FFE9A8", "E08A1E", ""),
    "set_lionheart": ("SklepPremium/KotLionheart.png", 1.28, 0.52, 0.10, "FFD27A", "9E2A1C", ""),
    "set_kitsune": ("SklepPremium/KotKitsune.png", 1.20, 0.50, 0.08, "8FF3F0", "1E2A6E", ""),
    "set_prism": ("SklepPremium/KotPrism.png", 1.28, 0.50, 0.08, "F2B8FF", "4A1E8C", ""),
    "exp15": ("SklepRobux/ShopIconPotionExp.png", 0.76, 0.50, 0.12, "FFE9A8", "7A3FD0", ""),
    "gems15": ("SklepRobux/ShopIconPotionGems.png", 0.76, 0.50, 0.12, "D9F6FF", "C23C86", ""),
    "stats15": ("SklepRobux/ShopIconPotionStats.png", 0.76, 0.50, 0.12, "FFF0B8", "D9601C", ""),
}


def _rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def ikona(gr, skala, sx, gy, jasny, ciemny, napis):
    tlo = Image.new("RGB", (B, B), _rgb(ciemny))
    maska = Image.radial_gradient("L").resize((B, B)).point(lambda v: max(0, 255 - int(v * 1.45)))
    tlo = Image.composite(Image.new("RGB", (B, B), _rgb(jasny)), tlo, maska).convert("RGBA")
    promienie = Image.new("L", (B, B), 0)
    d = ImageDraw.Draw(promienie)
    for k in range(12):
        d.pieslice((-B // 2, -B // 2, B * 3 // 2, B * 3 // 2), k * 30, k * 30 + 15, fill=34)
    tlo = Image.composite(Image.new("RGBA", (B, B), (255, 255, 255, 255)), tlo, promienie.filter(ImageFilter.GaussianBlur(3)))
    m = Image.open(os.path.join(ZR, *gr.split("/"))).convert("RGBA")
    m = m.crop(m.getchannel("A").getbbox())
    k = skala * B / max(m.size)
    m = m.resize((round(m.width * k), round(m.height * k)), Image.LANCZOS)
    x, y = round(sx * B - m.width / 2), round(gy * B)
    warstwa = Image.new("RGBA", (B, B))
    warstwa.paste(m, (x, y), m)
    cien = Image.new("RGBA", (B, B), (20, 8, 40, 0))
    cien.putalpha(warstwa.getchannel("A").filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.45)))
    tlo.alpha_composite(cien)
    tlo.alpha_composite(warstwa)
    if napis:
        ImageDraw.Draw(tlo).text((B * 0.70, B * 0.76), napis, font=ImageFont.truetype(CZCIONKA, 250), anchor="mm",
                                 fill="#FFE34D", stroke_width=26, stroke_fill="#1B1240")
    return tlo.convert("RGB").resize((512, 512), Image.LANCZOS)


def main():
    os.makedirs(CEL, exist_ok=True)
    gotowe = []
    for i, dane in IKONY.items():
        m = ikona(*dane)
        m.save(os.path.join(CEL, i + ".png"), optimize=True)
        gotowe.append(m)
    if len(sys.argv) > 1:                     # podgląd: tak, jak pokaże je Roblox (koło)
        kolo = Image.new("L", (512, 512), 0)
        ImageDraw.Draw(kolo).ellipse((0, 0, 511, 511), fill=255)
        p = Image.new("RGB", (4 * 330, (len(gotowe) + 3) // 4 * 330), "#23262d")
        for n, m in enumerate(gotowe):
            p.paste(m.resize((310, 310)), ((n % 4) * 330 + 10, (n // 4) * 330 + 10), kolo.resize((310, 310)))
        p.save(sys.argv[1], quality=90)
    print("ok:", ", ".join(IKONY))


if __name__ == "__main__":
    main()
