#!/usr/bin/env python3
"""Podgląd złożenia karty przedmiotu i menu kołowego Candy Sky z części z tools/karta_candy_czesci.py — te same wymiary
co w grze (src/client/PodpowiedzPrzedmiotu.luau, src/client/MenuKolowe.luau), obok makiety 03 i 04 do porównania.

    python tools/karta_candy_podglad.py      ->  assets/processed/CandyKarta/_podglad_zlozenie.jpg
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/processed/CandyKarta"
FONTY = ROOT / "assets/makiety/candy-sky/kod/fonty"
MAKIETY = ROOT / "assets/makiety/candy-sky"
S = 2                       # piksele podglądu na piksel projektu karty
SZER = 300
INK, GRANAT, SZARY = (16, 14, 20), (38, 58, 100), (120, 132, 156)
KOLOR = {"common": "808A98", "uncommon": "3AA848", "rare": "2C84E2", "epic": "9E5CE2", "legendary": "E89616", "unique": "E24896"}
OCENY = {"F": (150, 158, 172), "D": (196, 138, 92), "C": (98, 208, 110), "B": (79, 170, 255), "A": (190, 120, 255), "S": (255, 198, 60)}
IKONY = {"STR": (0, 0), "CON": (128, 0), "INT": (256, 0), "DEX": (384, 0), "LUCK": (0, 128), "ARM": (128, 128), "DMG": (256, 128),
         "BLOCK": (384, 128)}
K = json.loads((OUT / "karta.json").read_text(encoding="utf-8"))
KA, PR = K["karta"], K["pierscien"]
F = SZER / KA["obraz"][0]


def font(nazwa, rozmiar):
    f = ImageFont.truetype(str(FONTY / nazwa), max(6, round(rozmiar)))
    if nazwa == "Fredoka.ttf":
        try:
            f.set_variation_by_name("SemiBold")
        except Exception:
            pass
    return f


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def barwa(obraz, kolor):
    """Jak ImageColor3 w Roblox: mnożenie obrazu przez kolor."""
    r, g, b, a = obraz.split()
    return Image.merge("RGBA", (r.point(lambda v: v * kolor[0] // 255), g.point(lambda v: v * kolor[1] // 255),
                                b.point(lambda v: v * kolor[2] // 255), a))


def tekst(d, xy, napis, f, kolor, kotwica="mm", obrys=0):
    d.text(xy, napis, font=f, fill=kolor, anchor=kotwica, stroke_width=round(obrys), stroke_fill=INK)


def karta(nazwa, rzadkosc, linia, wiersze, zaklecie=None):
    """wiersze = [(skrót, liczba, ocena albo None)], zaklecie = (tytuł, kolor, [linie opisu])"""
    gora, dol_ramy = KA["slice_gora"] * F, KA["dol_wnetrza_od_dolu"] * F
    min_wys = (KA["slice_gora"] + KA["slice_dol"]) * F + 4
    n = len(wiersze)
    skok = 44 if n <= 4 else 40 if n == 5 else 36 if n == 6 else 32
    y = gora + 6 + n * skok
    if zaklecie:
        y += 2 + 10 + 27 + 16 * len(zaklecie[2]) + 6
    wys = max(min_wys, y + 8 + dol_ramy)
    # rama: górny brzeg, rozciągnięty środek, dolny brzeg (Slice)
    rama = Image.open(OUT / "CandyKartaRama.png").convert("RGBA")
    w, h = rama.size
    g, dl = KA["slice_gora"], KA["slice_dol"]
    cel_h = round(wys / F)
    plotno = Image.new("RGBA", (w, cel_h), (0, 0, 0, 0))
    plotno.paste(rama.crop((0, 0, w, g)), (0, 0))
    plotno.paste(rama.crop((0, g, w, h - dl)).resize((w, cel_h - g - dl), Image.BILINEAR), (0, g))
    plotno.paste(rama.crop((0, h - dl, w, h)), (0, cel_h - dl))
    nag = barwa(Image.open(OUT / "CandyKartaNaglowek.png").convert("RGBA"), hexrgb(KOLOR[rzadkosc]))
    plotno.alpha_composite(nag, (KA["naglowek"][0], KA["naglowek"][1]))
    im = plotno.resize((SZER * S, round(wys * S)), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    ny, nh = KA["fiolet"][0] * F, (KA["fiolet"][1] - KA["fiolet"][0]) * F
    fn = font("LuckiestGuy.ttf", 30 * S)
    while d.textlength(nazwa, font=fn) > (SZER - 52) * S:
        fn = font("LuckiestGuy.ttf", fn.size - 2)
    tekst(d, (SZER * S / 2, (ny + nh * 0.36) * S), nazwa, fn, (255, 255, 255), obrys=2.5 * S)
    kn = hexrgb(KOLOR[rzadkosc])
    jasny = tuple(round(c + (255 - c) * 0.84) for c in kn)
    tekst(d, (SZER * S / 2, (ny + nh * 0.79) * S), linia, font("Fredoka.ttf", 14 * S), jasny)
    z_ocenami = any(o for _, _, o in wiersze)
    x0, x1 = 40, SZER - 36
    x_liczby = x1 - 28
    x_nazwy = x0 + 38 if z_ocenami else x0
    arkusz = Image.open(ROOT / "assets/processed/StatIkonyArkusz.png").convert("RGBA")
    plakietka = Image.open(OUT / "CandyKartaOcena.png").convert("RGBA")
    yy = gora + 6
    for skrot, liczba, ocena in wiersze:
        cy = (yy + skok / 2) * S
        if ocena:
            p = barwa(plakietka, OCENY[ocena]).resize((28 * S, 28 * S), Image.LANCZOS)
            im.alpha_composite(p, (x0 * S, round(cy - 14 * S)))
            tekst(d, ((x0 + 14) * S, cy - 1.5 * S), ocena, font("LuckiestGuy.ttf", 17 * S), (255, 255, 255), obrys=1.5 * S)
        tekst(d, (x_nazwy * S, cy), skrot, font("Fredoka.ttf", 16 * S), GRANAT, "lm")
        fl = font("LuckiestGuy.ttf", 20 * S)
        lewa = x_nazwy * S + d.textlength(skrot, font=font("Fredoka.ttf", 16 * S)) + 8 * S
        while d.textlength(liczba, font=fl) > x_liczby * S - lewa:
            fl = font("LuckiestGuy.ttf", fl.size - 1)
        tekst(d, (x_liczby * S, cy + 1 * S), liczba, fl, (255, 255, 255), "rm", obrys=2 * S)
        ox, oy = IKONY[skrot]
        ik = arkusz.crop((ox, oy, ox + 128, oy + 128)).resize((24 * S, 24 * S), Image.LANCZOS)
        im.alpha_composite(ik, ((x1 - 24) * S, round(cy - 12 * S)))
        yy += skok
    if zaklecie:
        tytul, kolor, opis = zaklecie
        yy += 2
        d.rounded_rectangle(((x0 - 2) * S, yy * S, (SZER - x0 + 2) * S, (yy + 2) * S), radius=S, fill=(190, 218, 242))
        yy += 10
        tekst(d, (SZER * S / 2, (yy + 12) * S), tytul, font("LuckiestGuy.ttf", 18 * S), kolor, obrys=2 * S)
        yy += 27
        ciemny = tuple(round(c + (t - c) * 0.68) for c, t in zip(kolor, (10, 30, 30)))
        for l in opis:
            tekst(d, (SZER * S / 2, (yy + 8) * S), l, font("Fredoka.ttf", 13 * S), ciemny)
            yy += 16
    return im


def menu(srodek, pola, srednica=228):
    """pola = [(ikona, napis, podpis albo None, skala ikony)] — pierwsze u góry, drugie na dole"""
    D = srednica * S
    im = Image.open(OUT / "CandyMenuPierscien.png").convert("RGBA").resize((D, D), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    r_otw = PR["r_pasa_wewn"]
    r_sr = (r_otw + 0.488) / 2
    bok = round(D * r_otw * 1.5)
    ik = Image.open(srodek).convert("RGBA")
    ik.thumbnail((bok, bok), Image.LANCZOS)
    im.alpha_composite(ik, ((D - ik.width) // 2, (D - ik.height) // 2))
    for (ikona, napis, podpis, si), znak in zip(pola, (-1, 1)):
        cy = D / 2 + znak * r_sr * D
        b = round(D * 0.17 * si)
        fn, fp = font("LuckiestGuy.ttf", D * 0.082), font("LuckiestGuy.ttf", D * 0.07)
        szer_t = max(d.textlength(napis, font=fn), d.textlength(podpis, font=fp) if podpis else 0)
        odst = round(D * 0.022)
        x = (D - (b + odst + szer_t)) / 2
        o = Image.open(ikona).convert("RGBA")
        o.thumbnail((b, b), Image.LANCZOS)
        im.alpha_composite(o, (round(x + (b - o.width) / 2), round(cy - o.height / 2)))
        tx = x + b + odst
        if podpis:
            tekst(d, (tx, cy - D * 0.035), napis, fn, (255, 255, 255), "lm", obrys=max(1.5, D * 0.009))
            tekst(d, (tx, cy + D * 0.041), podpis, fp, (255, 221, 90), "lm", obrys=max(1.5, D * 0.008))
        else:
            tekst(d, (tx, cy), napis, fn, (255, 255, 255), "lm", obrys=max(1.5, D * 0.009))
    return im


def main():
    mint = (126, 240, 150)
    k1 = karta("JUNGLE STAFF", "epic", "EPIC · JUNGLE",
               [("DMG", "10.95-11.2K", "A"), ("INT", "10.95K", "B"), ("LUCK", "1.25K", "S"), ("DEX", "940", "C")],
               ("ENCHANT: POISON II", mint, ["On hit: a chance to poison", "the enemy (damage over time)."]))
    k2 = karta("APPRENTICE STAFF", "common", "COMMON · FOREST", [("DMG", "23-28", None), ("INT", "4", None), ("LUCK", "2", None)])
    k3 = karta("KNIGHT HELMET  +2", "legendary", "LEGENDARY · SWAMP",
               [("ARM", "86", None), ("STR", "12", None), ("CON", "31", None), ("DEX", "7", None), ("LUCK", "5", None)])
    m = menu(ROOT / "assets/processed/ItemApprenticeStaff.png",
             [(OUT / "CandyMenuRybka.png", "SELL", "SOON", 1.0), (OUT / "CandyMenuAnuluj.png", "CANCEL", None, 0.62)])
    mk3 = Image.open(MAKIETY / "03_karta_przedmiotu.png").convert("RGBA")
    mk3 = mk3.resize((SZER * S, round(mk3.height * SZER * S / mk3.width)), Image.LANCZOS)
    mk4 = Image.open(MAKIETY / "04_menu_kolowe.jpg").convert("RGBA")
    mk4 = mk4.crop((560, 330, 1360, 1130)) if mk4.width > 1500 else mk4
    mk4.thumbnail((520, 520), Image.LANCZOS)
    odst = 36
    szer = odst + sum(x.width + odst for x in (mk3, k1, k2, k3)) + max(m.width, mk4.width) + odst
    wys = max(mk3.height, k1.height, k3.height, m.height + mk4.height + 80) + 110
    tlo = Image.new("RGBA", (szer, wys), (203, 226, 246, 255))
    d = ImageDraw.Draw(tlo)
    x = odst
    fo = font("Nunito.ttf", 26)
    for obraz, podpis in ((mk3, "MAKIETA 03"), (k1, "W GRZE: z ocenami i zaklęciem"), (k2, "W GRZE: dziś (bez ocen)"),
                          (k3, "W GRZE: 5 statystyk")):
        tekst(d, (x + obraz.width / 2, 40), podpis, fo, GRANAT)
        tlo.alpha_composite(obraz, (x, 80))
        x += obraz.width + odst
    tekst(d, (x + m.width / 2, 40), "W GRZE: menu kołowe", fo, GRANAT)
    ciemne = Image.new("RGBA", (m.width + 40, m.height + 40), (60, 70, 96, 255))
    tlo.alpha_composite(ciemne, (x - 20, 70))
    tlo.alpha_composite(m, (x, 90))
    tekst(d, (x + mk4.width / 2, m.height + 150), "MAKIETA 04", fo, GRANAT)
    tlo.alpha_composite(mk4, (x, m.height + 180))
    wynik = tlo.convert("RGB")
    wynik.thumbnail((2400, 2400), Image.LANCZOS)
    wynik.save(OUT / "_podglad_zlozenie.jpg", quality=90)
    print(wynik.size)


if __name__ == "__main__":
    main()
