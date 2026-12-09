#!/usr/bin/env python3
"""Podgląd złożonych okien Index (ITEMS i PETS) i sklepu za Robuxy z części na dysku (przed wgraniem do Roblox):
ten sam układ co w src/client/OknoIndeksuClient.client.luau i SklepRobuxClient.client.luau (piksele makiety
1920 × 1080), przykładowe dane, plus ikony drzewka przed i po poprawce. Wynik: assets/processed/CandyOkna/_podglad.jpg
(arkusz 2 × 2) i _podglad_<okno>.jpg w pełnej wielkości.

    python tools/indeks_sklep_candy_podglad.py
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
C = ROOT / "assets/processed/CandyOkna"
FONTY = ROOT / "assets/makiety/candy-sky/kod/fonty"
INK = (20, 14, 18)
GRANAT = (26, 44, 88)
NIEB = (78, 122, 172)
ZLOTY = (255, 194, 61)
KOLOR = {"common": "808A98", "uncommon": "3AA848", "rare": "2C84E2", "epic": "9E5CE2", "legendary": "E89616", "unique": "E24896"}
D = json.loads((C / "okna.json").read_text(encoding="utf-8"))
OK = D["okno"]
WN = OK["wnetrze"]


def hexc(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def font(n, px):
    return ImageFont.truetype(str(FONTY / n), max(6, round(px)))


def lg(px):
    return font("LuckiestGuy.ttf", px)


def fr(px):
    return font("Fredoka.ttf", px)


def tekst(d, xy, t, f, kolor=(255, 255, 255), kotwica="mm", obrys=0):
    d.text(xy, t, font=f, fill=kolor, anchor=kotwica, stroke_width=round(obrys), stroke_fill=INK)


def obraz(nazwa):
    for p in (C / f"{nazwa}.png", ROOT / f"assets/processed/CandyKit/{nazwa}.png", ROOT / f"assets/processed/CandyDrzewko/{nazwa}.png"):
        if p.exists():
            return Image.open(p).convert("RGBA")
    raise FileNotFoundError(nazwa)


def fit(im, w, h):
    im = im.copy()
    im.thumbnail((round(w), round(h)), Image.LANCZOS)
    return im


def wklej(t, im, x, y, kotwica="lt"):
    x, y = round(x), round(y)
    if kotwica == "mm":
        x, y = x - im.width // 2, y - im.height // 2
    t.alpha_composite(im, (max(0, x), max(0, y)))


def slice9(im, w, h, r, s):
    """9-polowe skalowanie jak ScaleType.Slice: rogi r px obrazu w skali s, boki i środek rozciągnięte."""
    w, h = round(w), round(h)
    iw, ih = im.size
    rs = max(1, round(r * s))
    rs = min(rs, w // 2, h // 2)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    xs = [(0, r, 0, rs), (r, iw - r, rs, w - rs), (iw - r, iw, w - rs, w)]
    ys = [(0, r, 0, rs), (r, ih - r, rs, h - rs), (ih - r, ih, h - rs, h)]
    for sx0, sx1, dx0, dx1 in xs:
        for sy0, sy1, dy0, dy1 in ys:
            if dx1 > dx0 and dy1 > dy0 and sx1 > sx0 and sy1 > sy0:
                out.alpha_composite(im.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0), Image.LANCZOS), (dx0, dy0))
    return out


def pigulka(nazwa, w, h):
    im = obraz(nazwa)
    return slice9(im, w, h, im.height // 2 - 2, h / im.height)


def barw(im, kolor):
    a = im.copy()
    r, g, b = hexc(kolor)
    px = a.load()
    for y in range(a.height):
        for x in range(a.width):
            pr, pg, pb, pa = px[x, y]
            px[x, y] = (pr * r // 255, pg * g // 255, pb * b // 255, pa)
    return a


def rama(tytul):
    t = Image.new("RGBA", (1920, 1080), (70, 60, 90, 255))
    tw = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    p = OK["panel"]
    kafle = [obraz(f"OknoPlyta{i}") for i in range(1, 5)]
    pw, ph = p[2] - p[0], p[3] - p[1]
    cale = Image.new("RGBA", (kafle[0].width * 2, kafle[0].height * 2))
    for i, k in enumerate(kafle):
        cale.alpha_composite(k, ((i % 2) * kafle[0].width, (i // 2) * kafle[0].height))
    tw.alpha_composite(cale.resize((pw, ph), Image.LANCZOS), (p[0], p[1]))
    d = ImageDraw.Draw(tw)
    b = OK["baner"]
    tekst(d, ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2 - 2), tytul, lg(70), obrys=4)
    wklej(tw, fit(obraz("CandyX"), 96, 96), 1787, 113, "mm")
    return t, tw, d


def indeks_items():
    t, tw, d = rama("INDEX")
    for i, (n, akt) in enumerate((("PETS", False), ("ITEMS", True))):
        z = fit(obraz("DrzZakladkaZolta" if akt else "DrzZakladkaNiebieska"), 194, 58)
        wklej(tw, z, 227 + i * 204, 143, "mm")
        tekst(d, (227 + i * 204, 142), n, lg(34), obrys=3)
    pas = pigulka("IdxPasek", 306, 46)
    pas.alpha_composite(pigulka("IdxKrainaZielona", 300 * 27 / 105, 40), (3, 3))
    wklej(tw, pas, 1477, 143, "mm")
    tekst(d, (1477, 143), "FOUND 27 / 105", lg(28), obrys=3)
    x0, y0 = WN[0] + 12, WN[1] + 10
    for i, (n, cz, c) in enumerate((("FOREST", "IdxKrainaZielona", "10/35"), ("SWAMP", "IdxKrainaTurkusowa", "14/35"),
                                    ("JUNGLE", "IdxKrainaPomaranczowa", "3/28"), ("UNIQUE", "IdxKrainaFioletowa", "0/7"))):
        s = 1.08 if n == "SWAMP" else 1
        pg = pigulka(cz, 212 * s, 50 * s)
        x = x0 + i * 226
        wklej(tw, pg, x + 106, y0 + 27, "mm")
        tekst(d, (x + 22, y0 + 27), n, lg(28), kotwica="lm", obrys=2.5)
        tekst(d, (x + 190, y0 + 28), c, lg(22), kotwica="rm", obrys=2)
    tekst(d, (WN[2] - 12, y0 + 27), "Tap a found piece to try it on your cat", fr(26), NIEB, "rm")
    zestawy = [("RAFTSMAN", "common", "Lv 11+", "bagno_flisak", 7), ("TOADSTOOL KNIGHT", "common", "Lv 11+", "bagno_muchomor", 4),
               ("MOSQUITO HUNTER", "common", "Lv 11+", "", 2), ("LOGJAW ARMOR", "epic", "Lv 16+", "", 1),
               ("DROWNED KING", "legendary", "Lv 20+", "", 0)]
    sloty = ["Weapon", "Shield", "Helmet", "Chest", "Gloves", "Belt", "Boots"]
    ik = {2: "helm", 3: "klata", 4: "rekawice", 5: "pas", 6: "buty"}
    szer = WN[2] - WN[0] - 24
    kw = (szer - 16) / 2
    wys = [0, 0]
    ly = WN[1] + 74
    for nazwa, rz, lv, wzor, mam in zestawy:
        k = 0 if wys[0] <= wys[1] else 1
        x, y = x0 + k * (kw + 16), ly + wys[k]
        h = 60 + 120 + 14
        pan = obraz("IdxPanelZloty" if mam == 7 else "IdxPanel")
        wklej(tw, slice9(pan, kw, h, 30, 0.8), x, y)
        tekst(d, (x + 20, y + 32), nazwa, lg(36), kotwica="lm", obrys=3)
        xr = x + kw - 18
        tekst(d, (xr, y + 32), f"{mam}/7", lg(36), ZLOTY if mam == 7 else (255, 255, 255), "rm", 3)
        xr -= d.textlength(f"{mam}/7", font=lg(36)) + 12
        pl = barw(pigulka("IdxPlakietka", 130, 34), KOLOR[rz])
        wklej(tw, pl, xr - 130, y + 15)
        tekst(d, (xr - 65, y + 32), rz.upper(), lg(22), obrys=2)
        xr -= 142
        tekst(d, (xr, y + 32), lv, fr(26), NIEB, "rm")
        cw = (kw - 28) / 7
        for i in range(7):
            cx = x + 14 + i * cw + cw / 2
            znal = i < mam
            if znal:
                ramka = obraz("IdxSlot") if rz == "common" else obraz("CandyFrame" + rz.capitalize())
                s = fit(ramka, 90, 90)
                if wzor and i in ik and (ROOT / f"assets/processed/ZbrojeIkony/{wzor}_{ik[i]}.png").exists():
                    s.alpha_composite(fit(Image.open(ROOT / f"assets/processed/ZbrojeIkony/{wzor}_{ik[i]}.png").convert("RGBA"), 68, 68), (11, 11))
            else:
                s = fit(obraz("IdxSlotPusty"), 90, 90)
            wklej(tw, s, cx, y + 60 + 45, "mm")
            tekst(d, (cx, y + 60 + 106), sloty[i] if znal else "???", fr(22), GRANAT if znal else (143, 169, 200))
        wys[k] += h + 14
    t.alpha_composite(tw)
    return t


def indeks_pets():
    t, tw, d = rama("INDEX")
    for i, (n, akt) in enumerate((("PETS", True), ("ITEMS", False))):
        wklej(tw, fit(obraz("DrzZakladkaZolta" if akt else "DrzZakladkaNiebieska"), 194, 58), 227 + i * 204, 143, "mm")
        tekst(d, (227 + i * 204, 142), n, lg(34), obrys=3)
    pas = pigulka("IdxPasek", 306, 46)
    pas.alpha_composite(pigulka("IdxKrainaZielona", 300 * 8 / 15, 40), (3, 3))
    wklej(tw, pas, 1477, 143, "mm")
    tekst(d, (1477, 143), "FOUND 8 / 15", lg(28), obrys=3)
    rzedy = [("jajko_lesne", [("zoledziak", "ACORNY", "common", "+2% fish from fights"), ("mchowy_slimak", "MOSSY SNAIL", "uncommon", "+3% Armor"),
                               ("lisciolis", "LEAF FOX", "rare", "+15% Dexterity and Luck"), ("swietlikowka", "GLOW OWL", "epic", "Light: faster mana"),
                               ("jelonek_gaju", None, None, None)]),
             ("jajko_bagienne", [("palkus", "CATTAIL", "common", "+3% Strength"), ("nenufarek", "LILY TURTLE", "uncommon", "+3% Constitution"),
                                 ("wazeczka", None, None, None), ("ognik", "WISP", "epic", "Fire: sets enemy ablaze"), ("perlowa_wydra", None, None, None)]),
             ("jajko_dzungli", [("ananasik", "PINEAPPLET", "common", "+3% Dexterity"), ("leniwczyk", None, None, None), ("tukanik", None, None, None),
                                ("posazek", None, None, None), ("jaguarek", None, None, None)])]
    x0, szer = WN[0] + 12, WN[2] - WN[0] - 24
    wh = WN[3] - WN[1]
    wys = (wh - 20 - 28) // 3
    for ri, (jaj, pety) in enumerate(rzedy):
        y = WN[1] + 10 + ri * (wys + 14)
        wklej(tw, slice9(obraz("IdxPanel"), szer, wys, 30, 0.8), x0, y)
        jw = min(150, wys * 0.62)
        e = fit(Image.open(ROOT / f"assets/processed/JajkaIkony2D/{jaj}.png").convert("RGBA"), jw * 0.9, jw)
        wklej(tw, e, x0 + 110 - e.width / 2, y + 8)
        mam = sum(1 for p in pety if p[1])
        tekst(d, (x0 + 110, y + wys - 30), f"{mam}/5", lg(48), obrys=3.5)
        kol = (szer - 240) / 5
        kaf = min(124, wys * 0.52, kol * 0.62)
        for i, (pid, nazwa, rz, bonus) in enumerate(pety):
            cx = x0 + 230 + (i + 0.5) * kol
            ik = fit(Image.open(ROOT / f"assets/processed/PetyIkony2D/{pid}.png").convert("RGBA"), kaf * 0.8, kaf * 0.8)
            if nazwa:
                tl = fit(obraz("CandyFrame" + rz.capitalize()), kaf, kaf)
            else:
                tl = fit(obraz("IdxKafel"), kaf, kaf)
                a = ik.getchannel("A")
                ik = Image.new("RGBA", ik.size, (39, 67, 110, 255))
                ik.putalpha(a.point(lambda v: v * 217 // 255))
            tl.alpha_composite(ik, ((tl.width - ik.width) // 2, (tl.height - ik.height) // 2))
            wklej(tw, tl, cx - tl.width / 2, y + 10)
            dd = ImageDraw.Draw(tw)
            ny = y + 10 + kaf + 2
            if nazwa:
                tekst(dd, (cx, ny + 15), nazwa, lg(28), obrys=2.5)
                tekst(dd, (cx, ny + 41), rz.upper(), fr(22), hexc(KOLOR[rz]))
                tekst(dd, (cx, ny + 64), bonus, fr(19), GRANAT)
            else:
                tekst(dd, (cx, y + 10 + kaf / 2), "?", lg(80), obrys=4)
                tekst(dd, (cx, ny + 15), "???", lg(28), obrys=2.5)
    t.alpha_composite(tw)
    return t


def sklep():
    t, tw, d = rama("SHOP")
    h = obraz("SklHandlarz")
    h = h.resize((176, round(176 * h.height / h.width)), Image.LANCZOS)
    t.alpha_composite(h, (292 - 88, 112 - h.height))  # za płytą okna
    wklej(tw, pigulka("SklPssst", 326, 52), 297, 143, "mm")
    tekst(d, (297, 143), "PSSST... WANNA BUY?", lg(28), (255, 210, 74), obrys=3)
    li = fit(obraz("SklLicznik"), 250, 60)
    wklej(tw, li, 1530, 143, "mm")
    wklej(tw, fit(obraz("SklDiament"), 70, 70), 1404, 140, "mm")
    tekst(d, (1530 - 250 * 0.03, 143), "1.25K", lg(32), obrys=3)
    ikony = {"starter": "ShopIconStarter", "mega": "ShopIconMega", "vip": "ShopIconVip", "gold2x": "ShopIconGold2x", "luck2x": "ShopIconLuck2x",
             "petbag": "ShopIconPetBag", "gems_s": "ShopIconGemsS", "gems_m": "ShopIconGemsM", "gems_l": "ShopIconGemsL"}
    sekcje = [("BUNDLES", "SklSekcjaPomaranczowa", 178, [("starter", "STARTER PACK", "Sword, potions and 500 Diamonds. One per player.", 99, "ONE TIME"),
                                                          ("mega", "MEGA PACK", "Legendary egg, 5K Diamonds and a pile of gold.", 399, None)]),
              ("GAME PASSES", "SklSekcjaFioletowa", 226, [("vip", "VIP", "VIP tag, daily gift, +10% gold.", 299, "POPULAR"),
                                                         ("gold2x", "2X GOLD", "Double gold from every fight.", 149, None),
                                                         ("luck2x", "2X LUCK", "Better eggs and loot.", 149, None), ("petbag", "PET STORAGE", "+30 pet slots.", 99, None)]),
              ("DIAMONDS", "SklSekcjaNiebieska", 196, [("gems_s", "HANDFUL", "500 Diamonds", 49, None), ("gems_m", "BAG", "2.5K Diamonds", 199, None),
                                                      ("gems_l", "CHEST", "12K Diamonds", 799, "BEST VALUE")])]
    X0, X1 = WN[0] + 14, WN[2] - 14
    y = WN[1] + 10
    for tytul, cz, sw, poz in sekcje:
        wklej(tw, pigulka(cz, sw, 40), X0, y)
        tekst(d, (X0 + sw / 2, y + 20), tytul, lg(26), obrys=2.5)
        y += 46
        n = len(poz)
        w = (X1 - X0 - (n - 1) * 16) / n
        waska = n >= 4
        for i, (pid, nazwa, opis, cena, nakl) in enumerate(poz):
            x = X0 + i * (w + 16)
            wklej(tw, slice9(obraz("SklKarta"), w, 172, 34, 0.8), x, y)
            bok = 156
            rb = obraz("SklRamkaIkony").resize((bok, bok), Image.LANCZOS)
            rb.alpha_composite(fit(Image.open(ROOT / f"assets/processed/SklepRobux/{ikony[pid]}.png").convert("RGBA"), bok * 0.84, bok * 0.84),
                               (round(bok * 0.08), round(bok * 0.08)))
            wklej(tw, rb, x + 8, y + 8)
            if nakl:
                nk = fit(obraz("SklNaklejka"), 122, 70)
                wklej(tw, nk, x - 8, y - 12)
                lay = Image.new("RGBA", (nk.width, nk.height), (0, 0, 0, 0))
                tekst(ImageDraw.Draw(lay), (nk.width / 2, nk.height * 0.47), nakl, lg(20 if len(nakl) < 9 else 16), obrys=2)
                lay = lay.rotate(9, resample=Image.BICUBIC)
                tw.alpha_composite(lay, (round(x - 8), round(y - 12)))
                d = ImageDraw.Draw(tw)
            tx = x + bok + 26
            tekst(d, (tx, y + 12 + (18 if waska else 22)), nazwa, lg(34 if waska else 42), kotwica="lm", obrys=3)
            # opis w 1–2 wierszach
            f = fr(21 if waska else 25)
            maxw = w - bok - 40
            slowa, wiersze, wiersz = opis.split(), [], ""
            for s in slowa:
                if d.textlength((wiersz + " " + s).strip(), font=f) > maxw:
                    wiersze.append(wiersz)
                    wiersz = s
                else:
                    wiersz = (wiersz + " " + s).strip()
            wiersze.append(wiersz)
            for j, l in enumerate(wiersze[:2]):
                tekst(d, (tx, y + (50 if waska else 60) + j * (24 if waska else 28)), l, f, GRANAT, "lt")
            gw, gh = (148, 52) if waska else (210, 60)
            g = pigulka("SklKup", gw, gh)
            gx, gy = x + w - 12 - gw, y + 172 - 12 - gh
            wklej(tw, g, gx, gy)
            rbx = fit(obraz("SklRobux"), gh * 0.5, gh * 0.5)
            ft = lg(gh * 0.56)
            tl = d.textlength(str(cena), font=ft)
            sx = gx + gw / 2 - (rbx.width + 6 + tl) / 2
            wklej(tw, rbx, sx, gy + gh * 0.47 - rbx.height / 2)
            tekst(d, (sx + rbx.width + 6, gy + gh * 0.47), str(cena), ft, kotwica="lm", obrys=3)
        y += 172 + 12
    t.alpha_composite(tw)
    return t


def ikony_drzewka():
    t = Image.new("RGBA", (1920, 1080), (246, 250, 255, 255))
    d = ImageDraw.Draw(t)
    tekst(d, (960, 70), "SKILL TREE ICONS — BEFORE / AFTER", lg(56), obrys=3)
    bialy = fit(obraz("DrzHeksBialy"), 300, 300)
    for i, n in enumerate(("HexPowerSlash", "HexManaFlow", "HexIceBolt", "HexDiveStrike", "HexAgility")):
        cx = 200 + i * 380
        for j, p in enumerate((ROOT / f"assets/processed/DrzewkoHeksy/_przed_obrysem/{n}.png", ROOT / f"assets/processed/DrzewkoHeksy/{n}.png")):
            h = bialy.copy()
            ik = fit(Image.open(p).convert("RGBA"), h.width * 0.5, h.width * 0.5)
            h.alpha_composite(ik, ((h.width - ik.width) // 2, round(h.height * 0.16)))
            wklej(t, h, cx, 330 + j * 420, "mm")
        tekst(d, (cx, 140), n[3:].upper(), lg(34), obrys=2.5)
    tekst(d, (40, 330), "BEFORE", lg(30), GRANAT, "lm")
    tekst(d, (40, 750), "AFTER", lg(30), GRANAT, "lm")
    return t


def main():
    okna = {"indeks_items": indeks_items(), "indeks_pets": indeks_pets(), "sklep": sklep(), "ikony_drzewka": ikony_drzewka()}
    ark = Image.new("RGB", (1920, 1080))
    for i, (n, im) in enumerate(okna.items()):
        im.convert("RGB").save(C / f"_podglad_{n}.jpg", quality=90)
        ark.paste(im.convert("RGB").resize((960, 540), Image.LANCZOS), ((i % 2) * 960, (i // 2) * 540))
    ark.save(C / "_podglad.jpg", quality=90)
    print("ok", C / "_podglad.jpg")


if __name__ == "__main__":
    main()
