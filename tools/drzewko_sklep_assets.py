#!/usr/bin/env python3
"""Grafiki drzewka heksagonalnego (D-204) i sklepu Robux (D-202) — Paweł 30.11.2026.

1. Kafle heksów rysowane kodem (bez Higgsfield): HexTile (biały kafel z czarnym obrysem i bokiem „3D” — kolor nadaje
   ImageColor3), HexFill (sama górna ścianka — ciecz napełniania), HexGlow (poświata), HexSpark (iskra fajerwerku).
2. Obróbka generacji Higgsfield z assets/raw/: SkillTreeBgHex (tło), HudWideSkills (przycisk HUD), SklepHandlarzOkno
   (okno-płaszcz), SklepRobuxIkony (arkusz 3×3 → 9 ikon ShopIcon*).
Wynik: assets/processed/DrzewkoHeksy/ i assets/processed/SklepRobux/ + layout.json (ułamki do kodu) + contact.png.

Użycie: python tools/drzewko_sklep_assets.py
"""
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from process_image import remove_bg_flood, trim  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "assets/raw"
OUT_H = ROOT / "assets/processed/DrzewkoHeksy"
OUT_S = ROOT / "assets/processed/SklepRobux"
SS = 4  # nadpróbkowanie
W, H = 512, 472  # kafel: heks płaskim bokiem do góry + bok „3D” u dołu
LIFT = 26  # o tyle górna ścianka jest wyżej niż spód (grubość kafla)
OUTLINE = 14
IKONY = ["ShopIconStarter", "ShopIconMega", "ShopIconVip", "ShopIconGold2x", "ShopIconLuck2x", "ShopIconPetBag",
         "ShopIconGemsS", "ShopIconGemsM", "ShopIconGemsL"]


def heks(cx, cy, r):
    return [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(0, 360, 60)]


def maska(cx, cy, r, zaokr=10):
    """Maska heksa (L) w rozmiarze kafla, z zaokrąglonymi rogami (rozmycie + próg)."""
    m = Image.new("L", (W * SS, H * SS), 0)
    ImageDraw.Draw(m).polygon(heks(cx * SS, cy * SS, r * SS), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(zaokr * SS)).point(lambda v: 255 if v > 127 else 0)
    return m


def maly(im):
    return im.resize((W, H), Image.LANCZOS)


def kafle():
    OUT_H.mkdir(parents=True, exist_ok=True)
    r = W / 2 - 4
    hh = r * math.sqrt(3) / 2  # połowa wysokości heksa
    cy_top = 4 + hh  # środek górnej ścianki
    cy_bot = cy_top + LIFT
    zewn = ImageChops.lighter(maska(W / 2, cy_top, r), maska(W / 2, cy_bot, r))  # sylwetka z bokiem
    bok = ImageChops.lighter(maska(W / 2, cy_top, r - OUTLINE), maska(W / 2, cy_bot, r - OUTLINE))
    gora = maska(W / 2, cy_top, r - OUTLINE)
    lico = maska(W / 2, cy_top, r - OUTLINE - 12)  # wewnętrzna ścianka (jaśniejsza), wokół niej ciemniejsza faza

    big = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    big.paste((12, 10, 14, 255), mask=zewn)  # czarny obrys
    big.paste((118, 118, 118, 255), mask=bok)  # bok kafla (po zabarwieniu: ciemniejszy odcień)
    big.paste((178, 178, 178, 255), mask=gora)  # faza
    grad = Image.linear_gradient("L").resize((W * SS, H * SS))  # 0 u góry → 255 u dołu
    jasnosc = grad.point(lambda v: int(238 - 44 * v / 255))
    big.paste(Image.merge("RGBA", (jasnosc, jasnosc, jasnosc, Image.new("L", jasnosc.size, 255))), mask=lico)
    # połysk: jasny łuk w lewym górnym rogu ścianki
    polysk = Image.new("L", (W * SS, H * SS), 0)
    d = ImageDraw.Draw(polysk)
    d.ellipse([70 * SS, 34 * SS, 250 * SS, 96 * SS], fill=255)
    d.ellipse([84 * SS, 52 * SS, 290 * SS, 130 * SS], fill=0)
    polysk = ImageChops.multiply(polysk.filter(ImageFilter.GaussianBlur(2 * SS)), lico)
    big.paste((255, 255, 255, 255), mask=polysk)
    maly(big).save(OUT_H / "HexTile.png")

    fill = Image.new("RGBA", (W * SS, H * SS), (255, 255, 255, 0))
    fill.putalpha(gora)
    maly(fill).save(OUT_H / "HexFill.png")

    # poświata: rozmyta sylwetka na większym płótnie (kafel zajmuje środek)
    GW, GH = 704, 640
    g = Image.new("L", (GW, GH), 0)
    g.paste(zewn.resize((W, H), Image.LANCZOS), ((GW - W) // 2, (GH - H) // 2))
    g = g.filter(ImageFilter.GaussianBlur(34))
    glow = Image.new("RGBA", (GW, GH), (255, 255, 255, 0))
    glow.putalpha(g.point(lambda v: min(255, int(v * 1.25))))
    glow.save(OUT_H / "HexGlow.png")

    # iskra: czteroramienna gwiazdka
    n = 128 * SS
    s = Image.new("L", (n, n), 0)
    c = n / 2
    pts = []
    for i in range(8):
        rr = c * (0.96 if i % 2 == 0 else 0.2)
        a = math.radians(i * 45 - 90)
        pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
    ImageDraw.Draw(s).polygon(pts, fill=255)
    spark = Image.new("RGBA", (n, n), (255, 255, 255, 0))
    spark.putalpha(s.filter(ImageFilter.GaussianBlur(SS)))
    spark.resize((128, 128), Image.LANCZOS).save(OUT_H / "HexSpark.png")

    return {
        "tile": [W, H], "glow": [GW, GH],
        # górna ścianka w ułamkach wysokości kafla (do napełniania): góra i dół
        "face_top": round((cy_top - hh + OUTLINE) / H, 4), "face_bottom": round((cy_top + hh - OUTLINE) / H, 4),
        "face_center_y": round(cy_top / H, 4),
        # odstęp środków sąsiednich heksów w szerokościach kafla: kolumna 0.75·2r, wiersz √3·r
        "radius": round(r / W, 4),
    }


def bez_tla(im, tol=28):
    return trim(remove_bg_flood(im.convert("RGBA"), tol))


def higgsfield():
    OUT_S.mkdir(parents=True, exist_ok=True)
    info = {}
    tlo = Image.open(RAW / "SkillTreeBgHex/v1.png").convert("RGB").resize((1920, 1072), Image.LANCZOS)
    tlo.save(OUT_H / "SkillTreeBgHex.png")

    b = bez_tla(Image.open(RAW / "HudWideSkills/v1.png"))
    info["hud_ratio"] = round(b.width / b.height, 4)
    b.resize((1024, 334), Image.LANCZOS).save(OUT_H / "HudWideSkills.png")

    o = bez_tla(Image.open(RAW / "SklepHandlarzOkno/v1.png"))
    o.thumbnail((1024, 1024), Image.LANCZOS)
    o.save(OUT_S / "SklepHandlarzOkno.png")
    # prostokąt podszewki (ciemny granat) w ułamkach obrazu: wiersze i kolumny, gdzie granat zajmuje większość
    px = o.convert("RGB")
    ciemne = Image.eval(px.convert("L"), lambda v: 255 if v < 52 else 0)
    r, g, bl = px.split()
    granat = ImageChops.multiply(ciemne, Image.eval(ImageChops.subtract(bl, r), lambda v: 255 if v > 8 else 0))
    lewa = granat.crop((0, 0, int(o.width * 0.66), o.height))  # bez postaci po prawej (kaptur też jest ciemny)
    kol = [sum(1 for y in range(0, o.height, 2) if lewa.getpixel((x, y))) * 2 / o.height for x in range(lewa.width)]
    wie = [sum(1 for x in range(0, lewa.width, 2) if lewa.getpixel((x, y))) * 2 / lewa.width for y in range(o.height)]
    xs = [x for x, v in enumerate(kol) if v > 0.55]
    ys = [y for y, v in enumerate(wie) if v > 0.55]
    info["okno"] = {"size": list(o.size), "podszewka": [round(xs[0] / o.width, 4), round(ys[0] / o.height, 4),
                                                       round(xs[-1] / o.width, 4), round(ys[-1] / o.height, 4)]}

    ark = remove_bg_flood(Image.open(RAW / "SklepRobuxIkony/v1.png").convert("RGBA"), 28)
    cw, ch = ark.width // 3, ark.height // 3
    for i, nazwa in enumerate(IKONY):
        k = trim(ark.crop(((i % 3) * cw, (i // 3) * ch, (i % 3 + 1) * cw, (i // 3 + 1) * ch)))
        bok = int(max(k.size) * 1.06)
        kw = Image.new("RGBA", (bok, bok), (0, 0, 0, 0))
        kw.paste(k, ((bok - k.width) // 2, (bok - k.height) // 2))
        kw.resize((512, 512), Image.LANCZOS).save(OUT_S / f"{nazwa}.png")
    return info


def plansza():
    pliki = [OUT_H / n for n in ("HexTile.png", "HexFill.png", "HexGlow.png", "HexSpark.png", "HudWideSkills.png",
                                 "SkillTreeBgHex.png")]
    pliki += [OUT_S / "SklepHandlarzOkno.png"] + [OUT_S / f"{n}.png" for n in IKONY]
    kom = 200
    kol = 6
    wier = math.ceil(len(pliki) / kol)
    p = Image.new("RGB", (kol * kom, wier * kom), (58, 46, 60))
    for i, f in enumerate(pliki):
        im = Image.open(f).convert("RGBA")
        im.thumbnail((kom - 16, kom - 16), Image.LANCZOS)
        p.paste(im, ((i % kol) * kom + (kom - im.width) // 2, (i // kol) * kom + (kom - im.height) // 2), im)
    p.save(OUT_S / "contact.png")


def main():
    layout = {"hex": kafle(), **higgsfield()}
    (OUT_H / "layout.json").write_text(json.dumps(layout, indent=2) + "\n", encoding="utf-8")
    plansza()
    print(json.dumps(layout))


if __name__ == "__main__":
    main()
