#!/usr/bin/env python3
"""Podgląd złożenia okna drzewka Candy Sky z części z tools/drzewko_candy_czesci.py — te same wymiary i układ co w grze
(src/client/SkillTreeClient.client.luau), przykładowy stan gałęzi Wojownika jak na makiecie 05, obok makieta.

    python tools/drzewko_candy_podglad.py   ->  assets/processed/CandyDrzewko/_podglad_zlozenie.jpg
"""
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/processed/CandyDrzewko"
FONTY = ROOT / "assets/makiety/candy-sky/kod/fonty"
D = json.loads((OUT / "drzewko.json").read_text(encoding="utf-8"))
INK = (16, 14, 20)
HW = 150
HO = D["heks"]["obraz"]
HH = HW * HO[1] / HO[0]
R = 0.535 * HW
FT, FB = D["heks"]["lico_gora"], D["heks"]["lico_dol"]
FCY = (FT + FB) / 2
FH = (FB - FT) * HH
MAP = D["mapa"]
F = 146 / HW                     # zoom 1,2: kafel 146 px makiety
KOLOR = {"Stats": "Niebieski", "Income": "Zielony", "Skills": "Fioletowy"}
STAT = {"HexStr": "Strength", "HexCon": "Constitution", "HexInt": "Intelligence", "HexDex": "Dexterity",
        "HexLuck": "Luck", "HexArmor": "Armor"}
# (id, q, r, ikona, nazwa, gałąź, stan, poziom, maks, cena)  stan: own / open / hid
WEZLY = [
    ("Hero", 0, 0, "HexHero", "HERO", None, "own", 1, 1, 0),
    ("Str1", -1, 0, "HexStr", "STR I", "Stats", "own", 3, 5, 60), ("Con1", -1, 1, "HexCon", "CON I", "Stats", "own", 2, 5, 45),
    ("Int1", -1, -1, "HexInt", "INT I", "Stats", "open", 0, 5, 20), ("Dex1", -2, 0, "HexDex", "DEX I", "Stats", "open", 0, 5, 20),
    ("Arm1", -2, 1, "HexArmor", "ARMOR I", "Stats", "open", 0, 5, 20), ("Luck1", -2, 2, "HexLuck", "LUCK I", "Stats", "own", 5, 5, 0),
    ("Str2", -3, 1, "", "", "Stats", "hid", 0, 5, 0), ("Con2", -3, 2, "", "", "Stats", "hid", 0, 5, 0),
    ("Gold1", 1, -1, "HexGold", "GOLD I", "Income", "own", 2, 5, 45), ("Exp1", 1, 0, "HexExp", "EXP I", "Income", "own", 1, 5, 30),
    ("Loot", 2, -1, "HexTreasure", "TREASURE", "Income", "open", 0, 5, 20), ("Gold2", 2, -2, "HexGold", "GOLD II", "Income", "open", 0, 5, 20),
    ("Exp2", 2, 0, "HexExp", "EXP II", "Income", "open", 0, 5, 20),
    ("Slot1", 0, 1, "HexSkillSlot", "SKILL SLOT I", "Skills", "own", 1, 1, 0), ("Slash", 0, 2, "HexPowerSlash", "POWER SLASH", "Skills", "open", 0, 5, 20),
    ("Block", 1, 1, "HexShieldBlock", "SHIELD BLOCK", "Skills", "open", 0, 5, 20), ("Crush", -1, 2, "HexCrushingBlow", "CRUSHING BLOW", "Skills", "open", 0, 5, 20),
    ("Slot2", 0, 3, "", "", "Skills", "hid", 0, 1, 0), ("Stone", 1, 2, "", "", "Skills", "hid", 0, 5, 0),
    ("Cry", -1, 3, "", "", "Skills", "hid", 0, 5, 0), ("Colossus", 2, 1, "", "", "Skills", "hid", 0, 1, 0),
]


def font(nazwa, px):
    return ImageFont.truetype(str(FONTY / nazwa), max(6, round(px)))


def tekst(d, xy, t, f, kolor=(255, 255, 255), kotwica="mm", obrys=0):
    d.text(xy, t, font=f, fill=kolor, anchor=kotwica, stroke_width=round(obrys), stroke_fill=INK)


def dopasuj(d, t, nazwa, maks, szer):
    px = maks
    while px > 6 and d.textlength(t, font=font(nazwa, px)) > szer:
        px -= 1
    return font(nazwa, px)


def heks(w):
    _, q, r, ikona, nazwa, galaz, stan, lv, mx, cena = w
    S = 2                                           # nadpróbkowanie kafla
    W, H = round(HW * S), round(HH * S)
    kolor = "Zloty" if galaz is None else KOLOR[galaz]
    pelny = stan == "own" and lv >= mx
    plik = "Szary" if stan == "hid" else ("Zloty" if galaz is None else (kolor if pelny else "Bialy"))
    k = Image.open(OUT / f"DrzHeks{plik}.png").convert("RGBA").resize((W, H), Image.LANCZOS)
    if stan == "own" and not pelny and lv > 0:
        wys = lv / mx * FH * S
        c = Image.open(OUT / f"DrzHeks{kolor}.png").convert("RGBA").resize((W, H), Image.LANCZOS)
        y0 = round(FB * H - wys)
        k.alpha_composite(c.crop((0, y0, W, H)), (0, y0))
        b = Image.open(OUT / "DrzHeksBialy.png").convert("RGBA").resize((W, H), Image.LANCZOS)
        k.alpha_composite(b.crop((0, y0, W, y0 + 4 * S)), (0, y0))
    d = ImageDraw.Draw(k)
    cy = H * FCY
    if stan == "hid":
        tekst(d, (W / 2, cy), "?", font("LuckiestGuy.ttf", HH * 0.5 * S), obrys=4 * S)
        return k
    bok = HW * (0.40 if ikona in STAT else 0.38 if ikona == "HexHero" else 0.46) * S
    if ikona in STAT:
        ik = Image.open(ROOT / f"assets/processed/StatIkony/{STAT[ikona]}.png").convert("RGBA")
    elif ikona == "HexHero":
        p = Image.open(ROOT / "assets/processed/RacePortraits/PortraitHuman_v2.png").convert("RGBA")
        bk = min(p.size)
        p = p.crop(((p.width - bk) // 2, 0, (p.width + bk) // 2, bk)).resize((round(bok), round(bok)), Image.LANCZOS)
        m = Image.new("L", p.size, 0)
        ImageDraw.Draw(m).ellipse((0, 0, p.width - 1, p.height - 1), fill=255)
        ik = Image.new("RGBA", p.size, (0, 0, 0, 0))
        ik.paste(p, (0, 0), m)
        ImageDraw.Draw(ik).ellipse((1, 1, p.width - 2, p.height - 2), outline=INK, width=3 * S)
    else:
        ik = Image.open(ROOT / f"assets/processed/DrzewkoHeksy/{ikona}.png").convert("RGBA")
    ik.thumbnail((round(bok), round(bok)), Image.LANCZOS)
    k.alpha_composite(ik, (round(W / 2 - ik.width / 2), round(cy - HW * 0.13 * S - ik.height / 2)))
    fn = dopasuj(d, nazwa, "LuckiestGuy.ttf", 15 * S, HW * 0.74 * S)
    tekst(d, (W / 2, cy + HW * 0.155 * S), nazwa, fn, obrys=2.5 * S)
    y2 = cy + HW * 0.32 * S
    if pelny:
        tekst(d, (W / 2, y2), "OPEN" if galaz is None else "MAX", font("LuckiestGuy.ttf", 15 * S), (255, 226, 96), obrys=2.5 * S)
    else:
        g = Image.open(ROOT / "assets/processed/Gem.png").convert("RGBA")
        g.thumbnail((18 * S, 16 * S), Image.LANCZOS)
        ft = font("LuckiestGuy.ttf", 16 * S)
        tw = d.textlength(str(cena), font=ft)
        x0 = W / 2 - (g.width + 4 * S + tw) / 2
        k.alpha_composite(g, (round(x0), round(y2 - g.height / 2)))
        tekst(d, (x0 + g.width + 4 * S, y2), str(cena), ft, kotwica="lm", obrys=2.5 * S)
        if stan == "own":
            tekst(d, (W * 0.8, H * 0.14), f"{lv}/{mx}", font("LuckiestGuy.ttf", 14 * S), (255, 226, 96), obrys=2.5 * S)
    return k


def okno():
    P0 = D["panel"]
    ek = Image.new("RGBA", (1920, 1080), (70, 80, 100, 255))
    tw, th = D["kafle"]
    pl = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    for i, (cx, cy) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)], 1):
        pl.alpha_composite(Image.open(OUT / f"DrzOkno{i}.png").convert("RGBA"), (cx * tw // 2, cy * th // 2))
    ek.alpha_composite(pl.resize((P0[2] - P0[0], P0[3] - P0[1]), Image.LANCZOS), (P0[0], P0[1]))
    # mapa: środek plastra na środku pola mapy
    mapa = Image.new("RGBA", (MAP[2] - MAP[0], MAP[3] - MAP[1]), (0, 0, 0, 0))
    xs = [1.5 * w[1] * R for w in WEZLY]
    ys = [math.sqrt(3) * (w[2] + w[1] / 2) * R for w in WEZLY]
    sx, sy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    for w, x, y in zip(WEZLY, xs, ys):
        k = heks(w)
        k = k.resize((round(HW * F), round(HH * F)), Image.LANCZOS)
        px = mapa.width / 2 + (x - sx) * F - k.width / 2
        py = mapa.height / 2 + (y - sy) * F - k.height * FCY
        mapa.alpha_composite(k, (round(px), round(py)))
    ek.alpha_composite(mapa, (MAP[0], MAP[1]))
    d = ImageDraw.Draw(ek)
    tekst(d, (MAP[2] - 40, MAP[3] - 40), "DRAG TO MOVE  ·  SCROLL TO ZOOM", font("LuckiestGuy.ttf", 24), (120, 160, 212), "rm")
    b = D["baner"]
    tekst(d, ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2 - 2), "SKILL TREE", dopasuj(d, "SKILL TREE", "LuckiestGuy.ttf", 66, (b[2] - b[0]) * 0.78), obrys=4)
    for i, (nazwa, plik) in enumerate((("PLAYER", "DrzZakladkaZolta"), ("PETS", "DrzZakladkaNiebieska"))):
        z = Image.open(OUT / f"{plik}.png").convert("RGBA")
        z.thumbnail((194, 58), Image.LANCZOS)
        cx = (227, 431)[i]
        ek.alpha_composite(z, (round(cx - z.width / 2), round(143 - z.height / 2)))
        tekst(d, (cx, 143 - 1), nazwa, dopasuj(d, nazwa, "LuckiestGuy.ttf", 34, 150), obrys=3)
    lz = Image.open(OUT / "DrzLicznik.png").convert("RGBA")
    lz.thumbnail((178, 57), Image.LANCZOS)
    ek.alpha_composite(lz, (round(1546 - lz.width / 2), round(143 - lz.height / 2)))
    g = Image.open(ROOT / "assets/processed/Gem.png").convert("RGBA")
    g.thumbnail((52, 52), Image.LANCZOS)
    ek.alpha_composite(g, (1474 - g.width // 2, 143 - g.height // 2))
    tekst(d, (1546 + 178 * 0.06, 143), "860", font("LuckiestGuy.ttf", 36), obrys=3)
    x = Image.open(ROOT / "assets/processed/CandyKit/CandyX.png").convert("RGBA")
    x.thumbnail((96, 96), Image.LANCZOS)
    ek.alpha_composite(x, (1787 - x.width // 2, 113 - x.height // 2))
    return ek


def main():
    gra = okno().convert("RGB")
    mk = Image.open(ROOT / "assets/makiety/candy-sky/05_drzewko_player.jpg").convert("RGB")
    ark = Image.new("RGB", (1920, 1080 * 2 + 60), (203, 226, 246))
    d = ImageDraw.Draw(ark)
    ark.paste(mk, (0, 40))
    ark.paste(gra, (0, 1080 + 60))
    f = font("Nunito.ttf", 30)
    d.text((20, 4), "MAKIETA 05", font=f, fill=(38, 58, 100))
    d.text((20, 1080 + 22), "W GRZE (złożone z wygenerowanych części, przykładowy stan Wojownika)", font=f, fill=(38, 58, 100))
    ark.resize((1280, round(ark.height * 1280 / 1920)), Image.LANCZOS).save(OUT / "_podglad_zlozenie.jpg", quality=88)
    gra.save(OUT / "_podglad_gra.jpg", quality=90)
    print("ok")


if __name__ == "__main__":
    main()
