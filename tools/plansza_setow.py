#!/usr/bin/env python3
"""Plansze setów do akceptacji: ikony z arkusze_wytnij.py na kafelkach w kolorach rzadkości.

Użycie: python -B tools/plansza_setow.py <komplet.json> <folder wyjściowy> [--przedrostek nazwa]
Jedna plansza na klasę; wiersz = set z numerem, kolumna = część z literą („zmień 5B”).
"""
import argparse, json, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.stdout.reconfigure(encoding="utf-8")
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(REPO, "assets/makiety/candy-sky/kod/fonty/Nunito.ttf")
KOLOR = {"Common": (196, 202, 212), "Rare": (84, 164, 255), "Epic": (194, 104, 255), "Legendary": (255, 178, 44), "Unique": (226, 72, 150)}
SLOTY = [("helm", "Hełm"), ("klata", "Klata"), ("rekawice", "Rękawice"), ("pas", "Pas"), ("buty", "Buty"), ("bron", "Broń"), ("tarcza", "Tarcza")]
TLO_KLASY = {"Wojownik": ((92, 34, 44), (38, 18, 40)), "Zwiadowca": ((22, 78, 72), (16, 26, 48)), "Mag": ((56, 38, 116), (22, 18, 54))}
K, ODS, MARG, GLOWA = 236, 14, 34, 74


def czcionka(rozm, waga="Black"):
    f = ImageFont.truetype(FONT, rozm)
    try:
        f.set_variation_by_name(waga)
    except OSError:
        pass
    return f


def gradient(w, h, a, b):
    g = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / max(1, h - 1); g.putpixel((0, y), tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3)))
    return g.resize((w, h))


def miesz(a, b, t):
    return tuple(round(a[i] * (1 - t) + b[i] * t) for i in range(3))


def kafel(ikona, kolor, znak):
    maska = Image.new("L", (K * 2, K * 2), 0); ImageDraw.Draw(maska).rounded_rectangle((0, 0, K * 2 - 1, K * 2 - 1), 60, fill=255)
    maska = maska.resize((K, K), Image.LANCZOS)
    w = Image.new("RGBA", (K, K), (0, 0, 0, 0))
    w.paste(Image.new("RGB", (K, K), miesz(kolor, (255, 255, 255), 0.25)), (0, 0), maska)
    sr = K - 12; m2 = Image.new("L", (sr * 2, sr * 2), 0); ImageDraw.Draw(m2).rounded_rectangle((0, 0, sr * 2 - 1, sr * 2 - 1), 50, fill=255)
    m2 = m2.resize((sr, sr), Image.LANCZOS)
    w.paste(gradient(sr, sr, miesz(kolor, (20, 20, 44), 0.30), miesz(kolor, (20, 20, 44), 0.66)), (6, 6), m2)
    bl = Image.new("RGBA", (K, K), (0, 0, 0, 0)); ImageDraw.Draw(bl).ellipse((K * .16, K * .12, K * .84, K * .80), fill=(255, 255, 255, 62))
    w = Image.alpha_composite(w, bl.filter(ImageFilter.GaussianBlur(24)))
    b = K - 30; i = ikona.resize((b, b), Image.LANCZOS)
    cien = Image.new("RGBA", (K, K), (0, 0, 0, 0)); cien.paste((0, 0, 0, 110), (15, 21), i.getchannel("A"))
    w = Image.alpha_composite(w, cien.filter(ImageFilter.GaussianBlur(5)))
    n = Image.new("RGBA", (K, K), (0, 0, 0, 0)); n.paste(i, (15, 15), i); w = Image.alpha_composite(w, n)
    d = ImageDraw.Draw(w); d.text((15, 9), znak, font=czcionka(24), fill=(255, 255, 255, 235), stroke_width=3, stroke_fill=(20, 16, 40, 255))
    return w


def plansza(klasa, sety, ikony, od, cel):
    kol = [s for s in SLOTY if any(s[0] in z["czesci"] for _, z in sety)]
    W = 2 * MARG + len(kol) * K + (len(kol) - 1) * ODS
    H = 170 + len(sety) * (GLOWA + K + 22) + 20
    im = gradient(W, H, *TLO_KLASY[klasa]).convert("RGBA"); d = ImageDraw.Draw(im)
    d.text((MARG, 24), f"Góry — {klasa}", font=czcionka(64), fill="white")
    for i, (_, nazwa) in enumerate(kol):
        x = MARG + i * (K + ODS) + K / 2
        d.text((x, 138), f"{'ABCDEFG'[i]}  {nazwa}", font=czcionka(30, "ExtraBold"), fill=(255, 255, 255, 210), anchor="mm")
    y = 170
    for n, (sid, z) in enumerate(sety):
        c = KOLOR[z["rzadkosc"]]; nr = od + n
        d.rounded_rectangle((MARG, y + 8, W - MARG, y + GLOWA - 8), 20, fill=miesz(c, (20, 20, 44), 0.62))
        d.ellipse((MARG + 8, y + 13, MARG + 56, y + 61), fill=c); d.text((MARG + 32, y + 37), str(nr), font=czcionka(30), fill=(24, 18, 44), anchor="mm")
        d.text((MARG + 72, y + 37), z["pl"], font=czcionka(38), fill="white", anchor="lm")
        x2 = MARG + 72 + d.textlength(z["pl"], font=czcionka(38)) + 18
        d.text((x2, y + 40), z["nazwa"], font=czcionka(28, "Bold"), fill=(255, 255, 255, 185), anchor="lm")
        d.text((W - MARG - 20, y + 37), z["rzadkosc"] + (f"  Lv {z['lv']}" if z["lv"] else ""), font=czcionka(32), fill=miesz(c, (255, 255, 255), .35), anchor="rm")
        for i, (slot, _) in enumerate(kol):
            p = os.path.join(ikony, sid, slot + ".png")
            if slot in z["czesci"]:
                k = kafel(Image.open(p).convert("RGBA"), c, f"{nr}{'ABCDEFG'[i]}"); im.paste(k, (MARG + i * (K + ODS), y + GLOWA), k)
        y += GLOWA + K + 22
    im.convert("RGB").save(cel, quality=90); print(cel, im.size)


def main():
    p = argparse.ArgumentParser(); p.add_argument("komplet"); p.add_argument("wyjscie"); p.add_argument("--przedrostek", default="plansza"); o = p.parse_args()
    d = json.load(open(o.komplet, encoding="utf-8")); os.makedirs(o.wyjscie, exist_ok=True); od = 1
    for klasa in ("Wojownik", "Zwiadowca", "Mag"):
        sety = [(k, z) for k, z in d["sety"].items() if z["klasa"] == klasa]
        if sety:
            plansza(klasa, sety, os.path.join(REPO, d["wyjscie"]), od, os.path.join(o.wyjscie, f"{o.przedrostek}_{klasa.lower()}.jpg")); od += len(sety)


if __name__ == "__main__":
    main()
