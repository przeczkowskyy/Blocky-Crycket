#!/usr/bin/env python3
"""Makieta 48: nowe okno sklepu za Robuxy (lista Pawła 24.12.2026, pkt 10, 12, 13, 13.1, 14, 22; D-332, D-333, D-334).
Składa okno z prawdziwych części okna sklepu (assets/processed/CandyOkna, CandyKit, CandyMale, CandyKarta) i z nowych
grafik wyciętych z arkuszy assets/raw/SklepPremium2412 (assets/processed/SklepPremium, NIEWGRANE do Roblox).
Napisy dokładane tutaj, nie przez generator. Ceny jajka 99 / 449 / 799, szanse, premie petów i liczby setu = propozycja.

    python -B tools/sklep_premium_makieta.py            -> assets/makiety/candy-sky/48*.jpg
    python -B tools/sklep_premium_makieta.py 48a 48c    -> tylko wybrane okna (bez arkusza zbiorczego)
    python -B tools/sklep_premium_makieta.py 53         -> 53a karnety, 53b mikstury (D-353)
    python -B tools/sklep_premium_makieta.py arkusze    -> 48i-48m: jajko z petami, trzy sety z listą części, ikony petów
"""
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import karta_candy_podglad as KP  # noqa: E402  (karta przedmiotu — ta sama co w grze)

P = ROOT / "assets/processed"
RAW = ROOT / "assets/raw/SklepPremium2412"
CEL = ROOT / "assets/makiety/candy-sky"
FONTY = CEL / "kod/fonty"
S = 2                                      # piksele robocze na piksel makiety 1920 × 1080
INK, GRANAT, NIEB, BIALY = (20, 14, 28), (26, 44, 88), (78, 122, 172), (255, 255, 255)
ZLOTY = (255, 222, 84)
W, H = 1920, 1080
OKNO, WN = (97, 36, 1823, 1036), (188, 226, 1732, 942)
TX, TSZ, WYS = 194, 1500, WN[3] - WN[1]    # lista: lewy brzeg, szerokość, widoczna wysokość

PETY = [("PetGummyCub", "GUMMY CUB", "rare", 36, "Strength", "+20%", "+20% STR"),
        ("PetSprinkleHedgehog", "SPRINKLE HEDGEHOG", "rare", 26, "Luck", "+20%", "+20% LUCK"),
        ("PetLolliChameleon", "LOLLI CHAMELEON", "epic", 20, "Intelligence", "+35%", "+35% INT"),
        ("PetCupcakeCrab", "CUPCAKE CRAB", "epic", 12, "Armor", "+35%", "+35% ARM"),
        ("PetCosmicAxolotl", "COSMIC AXOLOTL", "legendary", 5, "Dexterity", "+50%", "+50% DEX"),
        ("PetPrismPegasus", "PRISM PEGASUS", "unique", 1, None, "+20% ALL", "+20% ALL STATS")]
assert sum(p[3] for p in PETY) == 100
CENY = [("1 EGG", 99, None), ("5 EGGS", 449, "-9%"), ("10 EGGS", 799, "-19%")]
SLOTY = [("Weapon", "WEAPON"), ("OffHand", "SHIELD"), ("Helmet", "HELMET"), ("Chest", "CHEST"), ("Gloves", "GLOVES"),
         ("Belt", "BELT"), ("Boots", "BOOTS")]
SETY = {"WARRIOR": ("Lionheart", "LIONHEART", "baner_wojownik", 7), "SCOUT": ("Kitsune", "KITSUNE", "baner_zwiadowca", 6),
        "MAGE": ("Prism", "PRISM ARCHMAGE", "baner_mag", 6)}
RZ = {"common": "808A98", "uncommon": "3AA848", "rare": "2C84E2", "epic": "9E5CE2", "legendary": "E89616", "unique": "E24896"}


def hexc(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def wczytaj(sciezka):
    return Image.open(P / f"{sciezka}.png").convert("RGBA")


def font(nazwa, px):
    f = ImageFont.truetype(str(FONTY / nazwa), max(6, round(px * S)))
    if nazwa == "Fredoka.ttf":
        try:
            f.set_variation_by_name("SemiBold")
        except Exception:
            pass
    return f


class Plotno:
    """Obraz w pikselach makiety (rysuje w S×)."""

    def __init__(self, w, h, kolor=(0, 0, 0, 0)):
        self.im = Image.new("RGBA", (round(w * S), round(h * S)), kolor)

    def wklej(self, im, x, y, w=None, h=None, kotw="lt"):
        """im wpasowany w w × h (proporcje zachowane); kotw: lt / mm / mb"""
        if w:
            h = h or w
            f = min(w * S / im.width, h * S / im.height)
            im = im.resize((max(1, round(im.width * f)), max(1, round(im.height * f))), Image.LANCZOS)
        x, y = round(x * S), round(y * S)
        if kotw[0] == "m":
            x -= im.width // 2
        if kotw[1] == "m":
            y -= im.height // 2
        elif kotw[1] == "b":
            y -= im.height
        x0, y0 = max(0, -x), max(0, -y)
        if x0 or y0:
            im = im.crop((x0, y0, im.width, im.height))
        self.im.alpha_composite(im, (max(0, x), max(0, y)))

    def napis(self, x, y, t, px, kolor=BIALY, kotw="mm", obrys=0.0, krój="LuckiestGuy.ttf", maks=None, cien=0):
        d = ImageDraw.Draw(self.im)
        f = font(krój, px)
        while maks and d.textlength(t, font=f) > maks * S and px > 10:
            px -= 1
            f = font(krój, px)
        if krój == "LuckiestGuy.ttf":
            y += px * 0.045                # Luckiest Guy siedzi wysoko w wierszu
        o = round(obrys * S)
        if cien:
            d.text((x * S, (y + cien) * S), t, font=f, fill=INK, anchor=kotw, stroke_width=o, stroke_fill=INK)
        d.text((x * S, y * S), t, font=f, fill=kolor, anchor=kotw, stroke_width=o, stroke_fill=INK)
        return d.textlength(t, font=f) / S

    def tekst(self, x, y, t, px, kolor=GRANAT, kotw="lm", obrys=0.0, maks=None):
        return self.napis(x, y, t, px, kolor, kotw, obrys, "Fredoka.ttf", maks)

    def lamany(self, x, y, t, px, szer, wiersze=3, odst=1.18, kolor=GRANAT, obrys=0.0):
        d = ImageDraw.Draw(self.im)
        while True:
            f, wyn, w = font("Fredoka.ttf", px), [], ""
            for s in t.split():
                if d.textlength((w + " " + s).strip(), font=f) > szer * S:
                    wyn.append(w)
                    w = s
                else:
                    w = (w + " " + s).strip()
            wyn.append(w)
            if len(wyn) <= wiersze or px < 16:
                break
            px -= 1
        for i, w in enumerate(wyn):
            self.napis(x, y + i * px * odst, w, px, kolor, "lt", obrys, "Fredoka.ttf")
        return len(wyn) * px * odst


def slice9(im, w, h, r, skala):
    """jak ScaleType.Slice: w, h w pikselach makiety, r = róg w pikselach obrazu, skala = piksele makiety na piksel obrazu"""
    w, h = round(w * S), round(h * S)
    iw, ih = im.size
    rs = min(max(1, round(r * skala * S)), w // 2, h // 2)
    out = Image.new("RGBA", (w, h))
    for sx0, sx1, dx0, dx1 in ((0, r, 0, rs), (r, iw - r, rs, w - rs), (iw - r, iw, w - rs, w)):
        for sy0, sy1, dy0, dy1 in ((0, r, 0, rs), (r, ih - r, rs, h - rs), (ih - r, ih, h - rs, h)):
            if dx1 > dx0 and dy1 > dy0 and sx1 > sx0 and sy1 > sy0:
                out.alpha_composite(im.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0), Image.LANCZOS), (dx0, dy0))
    return out


def pigulka(sciezka, w, h):
    im = wczytaj(sciezka)
    return slice9(im, w, h, im.height // 2 - 2, h / im.height)


def zaokr(im, r):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), round(r * S), fill=255)
    im = im.convert("RGBA")
    im.putalpha(ImageChops.multiply(im.getchannel("A"), m))
    return im


def poswiata(w, h, kolor, moc):
    im = Image.new("L", (round(w * S / 4), round(h * S / 4)), 0)
    ImageDraw.Draw(im).ellipse((im.width * .16, im.height * .16, im.width * .84, im.height * .84), fill=moc)
    im = im.filter(ImageFilter.GaussianBlur(im.width * .09)).resize((round(w * S), round(h * S)), Image.BICUBIC)
    o = Image.new("RGBA", im.size, kolor + (0,))
    o.putalpha(im)
    return o


def karta_tla(plik, w, h, od=(0.0, 0.0), szer=1.0, r=34):
    """Karta z generowanym tłem: wycinek od (x, y) o szerokości `szer` obrazu, gruby obrys INK i jasna linia w środku."""
    im = Image.open(RAW / f"{plik}.png").convert("RGB")
    cw = im.width * szer
    ch = cw * h / w
    x, y = im.width * od[0], im.height * od[1]
    assert x + cw <= im.width + 1 and y + ch <= im.height + 1, (plik, x + cw, y + ch, im.size)
    p = Plotno(w, h)
    p.im.alpha_composite(zaokr(im.crop((round(x), round(y), round(x + cw), round(y + ch))).resize(p.im.size, Image.LANCZOS), r))
    return p


def rama_karty(p, w, h, r=34):
    d = ImageDraw.Draw(p.im)
    d.rounded_rectangle((5 * S, 5 * S, (w - 5) * S - 1, (h - 5) * S - 1), (r - 5) * S, outline=(255, 255, 255, 255), width=4 * S)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), r * S, outline=INK, width=round(6 * S))


def cien_lewy(p, w, h, do, moc):
    """łagodne przyciemnienie od lewej pod napisy"""
    g = Image.new("L", (256, 1))
    g.putdata([round(moc * max(0, 1 - i / 255) ** 1.2) for i in range(256)])
    g = g.resize((round(do * S), round(h * S)))
    war = Image.new("RGBA", p.im.size)
    war.paste(Image.new("RGBA", g.size, (24, 8, 44, 255)), (0, 0), g)
    a = ImageChops.multiply(war.getchannel("A"), p.im.getchannel("A"))
    war.putalpha(a)
    p.im.alpha_composite(war)


def guzik_ceny(p, x, y, w, h, cena, px, przed=None, nakl=None, czesc="CandyOkna/SklKup"):
    p.wklej(pigulka(czesc, w, h), x, y)
    rb = wczytaj("CandyOkna/SklRobux")
    d = ImageDraw.Draw(p.im)
    f = font("LuckiestGuy.ttf", px)
    ws = d.textlength(str(cena), font=f) / S
    ik = px * 1.0
    wp = d.textlength(przed, font=f) / S + px * 0.45 if przed else 0
    x0 = x + (w - (wp + ik + 7 + ws)) / 2
    sr = y + h * 0.46
    if przed:
        p.napis(x0, sr, przed, px, BIALY, "lm", px * 0.085)
    p.wklej(rb, x0 + wp + ik / 2, sr, ik, ik, "mm")
    p.napis(x0 + wp + ik + 7, sr, str(cena), px, BIALY, "lm", px * 0.085)
    if nakl:
        naklejka(p, x + w - 40, y - 6, nakl, 92)


def naklejka(p, cx, cy, t, w=124, px=None):
    nk = wczytaj("CandyOkna/SklNaklejka")
    q = Plotno(w, w * nk.height / nk.width)
    q.wklej(nk, 0, 0, w)
    lay = Plotno(w, w * nk.height / nk.width)
    lay.napis(w / 2, w * nk.height / nk.width * 0.46, t, px or w * 0.235, BIALY, "mm", w * 0.017, maks=w * 0.74)
    q.im.alpha_composite(lay.im.rotate(9, resample=Image.BICUBIC))
    p.wklej(q.im, cx, cy, kotw="mm")


def ramka(rz, obraz, bok, wyp=0.70):
    """kafel w ramce rzadkości z CandyKit z obrazem w środku"""
    r = wczytaj(f"CandyKit/CandyFrame{rz.capitalize()}")
    p = Plotno(bok, bok * r.height / r.width)
    p.wklej(r, 0, 0, bok, bok * r.height / r.width)
    if obraz:
        im = wczytaj(obraz)
        im = im.crop(im.getbbox())
        p.wklej(im, bok * 0.5, bok * 0.495, bok * wyp, bok * wyp, "mm")
    return p.im


# ---------------------------------------------------------------- karty listy

def karta_jajka():
    w, h = TSZ, 604
    p = karta_tla("tlo_jajko", w, h, (0.10, 0.10), 0.90)
    p.wklej(poswiata(470, 520, (255, 240, 255), 150), 216, 326, kotw="mm")
    p.wklej(wczytaj("SklepPremium/JajkoPremium"), 214, 340, 384, 400, "mm")
    p.napis(38, 62, "STARCANDY EGG", 70, ZLOTY, "lm", 5, cien=3)
    p.tekst(40, 116, "6 new pets that live only in this egg", 30, BIALY, "lm", 2.5)
    # ODDS
    p.wklej(pigulka("CandyMale/MalePigulkaGranatowa", 196, 74), w - 226, 28)
    p.napis(w - 226 + 98, 63, "ODDS", 38, BIALY, "mm", 3)
    # pety: rosną z rzadkością, wspólna linia dołu
    boki, odst = [136, 144, 154, 166, 186, 222], 13
    dol = 432
    x = w - 34 - sum(boki) - odst * 5
    x0 = x
    for (plik, _, rz, szansa, stat, krotka, _), bok in zip(PETY, boki):
        cx = x + bok / 2
        if rz == "unique":
            p.wklej(poswiata(bok * 1.75, bok * 1.75, (255, 244, 170), 190), cx, dol - bok / 2, kotw="mm")
        elif rz == "legendary":
            p.wklej(poswiata(bok * 1.45, bok * 1.45, (255, 206, 96), 120), cx, dol - bok / 2, kotw="mm")
        k = ramka(rz, f"SklepPremium/{plik}", bok, 0.72)
        p.wklej(k, x, dol - k.height / S)
        p.napis(cx, dol - k.height / S - 23 - (4 if rz == "unique" else 0), f"{szansa}%", 40 if rz != "unique" else 54,
                BIALY if rz != "unique" else ZLOTY, "mm", 3.5)
        # premia pod kaflem
        pw, ph = bok - 6, 42
        p.wklej(pigulka("CandyMale/MalePigulkaGranatowa", pw, ph), x + 3, dol - 12)
        if stat:
            fw = ImageDraw.Draw(p.im).textlength(krotka, font=font("LuckiestGuy.ttf", 25)) / S
            sx = cx - (32 + fw) / 2
            p.wklej(wczytaj(f"StatIkony/{stat}"), sx + 14, dol + 8, 30, 30, "mm")
            p.napis(sx + 33, dol + 8, krotka, 25, BIALY, "lm", 2)
        else:
            p.napis(cx, dol + 8, "+20% ALL STATS", 25, ZLOTY, "mm", 2, maks=pw - 26)
        x += bok + odst
    # trzy guziki
    gw = (w - 34 - x0 - 2 * 18) / 3
    for i, (ile, cena, nakl) in enumerate(CENY):
        guzik_ceny(p, x0 + i * (gw + 18), 490, gw, 88, cena, 42, ile, nakl)
    rama_karty(p, w, h)
    return p.im


def karta_setu(klasa, wybrany=None):
    kod, nazwa, baner, ile = SETY[klasa]
    w, hb, h = TSZ, 452, 704
    p = Plotno(w, h)
    p.im.alpha_composite(slice9(wczytaj("CandyOkna/SklKarta"), w, h, 34, 0.9))
    b = karta_tla(baner, w, hb, (0.0, 0.005), 1.0)
    cien_lewy(b, w, hb, 860, 190)
    # zakładki klas (najpierw klasa gracza)
    for i, k in enumerate(SETY):
        akt = k == klasa
        b.wklej(pigulka("CandyKit/CandyPillYellow" if akt else "CandyMale/MalePigulkaGranatowa", 196, 64), 34 + i * 208, 30)
        b.napis(34 + i * 208 + 98, 60, k, 32, BIALY, "mm", 3)
    b.napis(38, 146, "LEGENDARY SET", 36, ZLOTY, "lm", 3)
    b.napis(36, 206, nazwa, 92, BIALY, "lm", 6, maks=700, cien=4)
    b.tekst(40, 274, f"All {ile} pieces for your {klasa.capitalize()}", 31, BIALY, "lm", 2.5)
    b.tekst(40, 312, "Strong until Lv 20, then loot wins", 31, BIALY, "lm", 2.5)
    guzik_ceny(b, 36, 342, 356, 88, 499, 47, "BUY")
    rama_karty(b, w, hb)
    p.im.alpha_composite(b.im)
    czesci = [s for s in SLOTY if s[0] != "OffHand" or klasa == "WARRIOR"]
    bok = 174
    odst = min(30, (w - 60 - len(czesci) * bok) / (len(czesci) - 1))
    x = (w - len(czesci) * bok - (len(czesci) - 1) * odst) / 2
    srodki = {}
    for slot, napis in czesci:
        k = ramka("legendary", f"SklepPremium/{kod}{slot}", bok, 0.73)
        if slot == wybrany:
            p.wklej(poswiata(bok * 1.5, bok * 1.5, (255, 180, 40), 210), x + bok / 2, hb + 18 + bok / 2, kotw="mm")
        p.wklej(k, x, hb + 16)
        p.napis(x + bok / 2, hb + 16 + bok + 26, napis, 28, BIALY, "mm", 2.8)
        srodki[slot] = (x + bok / 2, hb + 16)
        x += bok + odst
    return p.im, srodki


def karta_demigoda(kupiony):
    w, h = TSZ, 440
    im = Image.open(RAW / "baner_demigod.png").convert("RGB")
    y0, y1 = round(im.height * 0.035), round(im.height * 0.793)
    podz, cel = round(im.width * 0.47), round((y1 - y0) * w / h)
    sz = Image.new("RGB", (cel, y1 - y0))
    sz.paste(im.crop((0, y0, podz, y1)), (0, 0))
    sz.paste(im.crop((podz, y0, im.width, y1)).resize((cel - podz, y1 - y0), Image.LANCZOS), (podz, 0))
    p = Plotno(w, h)
    p.im.alpha_composite(zaokr(sz.resize(p.im.size, Image.LANCZOS), 34))
    x = 760
    p.napis(x + 2, 62, "PREMIUM RACE", 36, ZLOTY, "lm", 3)
    p.napis(x, 130, "DEMIGOD", 104, BIALY, "lm", 6, cien=4)
    p.napis(x + 4, 212, "+6% TO ALL STATS", 48, ZLOTY, "lm", 4)
    p.tekst(x + 4, 268, "Yours forever, on this account.", 31, BIALY, "lm", 2.5)
    if not kupiony:
        p.tekst(x + 4, 306, "Already have a race? Switch after you buy.", 31, BIALY, "lm", 2.5)
        guzik_ceny(p, x, 332, 356, 88, 399, 47, "BUY")
    else:
        p.tekst(x + 4, 306, "Tap USE to switch your race to Demigod.", 31, BIALY, "lm", 2.5)
        p.wklej(pigulka("CandyKit/CandyPillYellow", 356, 88), x, 332)
        p.napis(x + 178, 332 + 41, "USE", 52, BIALY, "mm", 4)
        p.wklej(pigulka("CandyMale/MalePigulkaGranatowa", 220, 66), x + 376, 343)
        p.napis(x + 376 + 110, 343 + 31, "OWNED", 34, (150, 240, 130), "mm", 3)
    rama_karty(p, w, h)
    return p.im


def karta_produktu(w, h, ikona, nazwa, opis, cena, nakl=None, kupiony=False):
    p = Plotno(w, h + 14)
    y = 14
    p.wklej(slice9(wczytaj("CandyOkna/SklKarta"), w, h, 34, 0.9), 0, y)
    bok = h - 24
    p.wklej(wczytaj("CandyOkna/SklRamkaIkony").resize((round(bok * S), round(bok * S)), Image.LANCZOS), 12, y + 12)
    p.wklej(wczytaj(ikona), 12 + bok / 2, y + 12 + bok / 2, bok * 0.84, bok * 0.84, "mm")
    if nakl:
        naklejka(p, 74, y + 25, nakl, 136)
    tx = bok + 34
    p.napis(tx, y + 38, nazwa, 46, BIALY, "lm", 3.5, maks=w - tx - 16)
    p.lamany(tx, y + 70, opis, 28, w - tx - 20, 3 if w > 600 else 2)
    if kupiony:
        p.wklej(pigulka("CandyMale/MalePigulkaSzara", 220, 66), w - 234, y + h - 78)
        p.napis(w - 124, y + h - 78 + 31, "OWNED", 34, BIALY, "mm", 3)
    else:
        guzik_ceny(p, w - 234, y + h - 78, 220, 66, cena, 38)
    return p.im


BUNDLES = [("SklepRobux/ShopIconStarter", "STARTER PACK", "Rare weapon for your class, all stats grade B, + 150 Diamonds.", 99, "ONE TIME")]
PASSY = [("SklepRobux/ShopIconVip", "VIP", "+20% EXP, 6th pet pen slot, VIP tag. Every day: 50 Diamonds and 15 min of 2X EXP.", 249, None),
         ("SklepRobux/ShopIconExp2x", "2X EXP", "Double EXP from every fight, forever. Adds up with VIP and potions.", 499, None),
         ("SklepRobux/ShopIconFish2x", "2X FISH", "Double Fish from every fight, forever. Adds up with potions.", 149, None),
         ("AUTO", "AUTO PASS", "Tap AUTO in a biome: your cat finds monsters and fights by itself.", 249, "POPULAR"),
         ("SKIP", "SKIP PASS", "SKIP button in biome fights: see the result at once.", 399, None)]
# D-353 (Paweł 26.12.2026): mikstury na czas; ceny 49, 25, 39 i karnet 2X FISH 149 = propozycja
MIKSTURY = [("SklepRobux/ShopIconPotionExpS", "2X EXP 15 MIN", "Double EXP from fights for 15 min of play time. Buy again to add more time.", 49, None),
            ("SklepRobux/ShopIconPotionExpL", "2X EXP 30 MIN", "Double EXP from fights for 30 min of play time. Buy again to add more time.", 79, "BEST VALUE"),
            ("SklepRobux/ShopIconPotionFishS", "2X FISH 15 MIN", "Double Fish from fights for 15 min of play time. Buy again to add more time.", 25, None),
            ("SklepRobux/ShopIconPotionFishL", "2X FISH 30 MIN", "Double Fish from fights for 30 min of play time. Buy again to add more time.", 39, "BEST VALUE")]
GEMY = [("SklepRobux/ShopIconGemsS", "HANDFUL", "150 Diamonds", 49, None), ("SklepRobux/ShopIconGemsM", "BAG", "700 Diamonds", 199, None),
        ("SklepRobux/ShopIconGemsL", "CHEST", "3K Diamonds", 799, "BEST VALUE")]


def ikona_passu(kod):
    if kod not in ("AUTO", "SKIP"):
        return kod
    for k in ("AutoWalka/HexAutoFight",) if kod == "AUTO" else ("TempoWalki/HexSkipFight",):
        if (P / f"{k}.png").exists():
            return k
    raise FileNotFoundError(kod)


def lista(klasa="WARRIOR", wybrany=None, demigod=False):
    """cała przewijana lista → (obraz, {nazwa karty: y}, środki kafli setu)"""
    ODST, y, el, gdzie = 18, 10, [], {}

    def dodaj(im, nazwa=None, x=0, dalej=True):
        nonlocal y
        if nazwa:
            gdzie[nazwa] = y
        el.append((im, x, y))
        if dalej:
            y += im.height / S + ODST

    def sekcja(t, czesc, sz):
        nonlocal y
        q = Plotno(sz, 48)
        pg = pigulka(czesc, sz, 48)
        q.wklej(KP.barwa(pg, (240, 86, 158)) if czesc.endswith("Biala") else pg, 0, 0)
        q.napis(sz / 2, 22, t, 30, BIALY, "mm", 3)
        gdzie[t] = y
        el.append((q.im, 0, y))
        y += 48 + 2

    dodaj(karta_jajka(), "jajko")
    st, srodki = karta_setu(klasa, wybrany)
    dodaj(st, "set")
    dodaj(karta_demigoda(demigod), "demigod")
    pol = (TSZ - ODST) / 2
    for tytul, czesc, sz, poz in (("BUNDLES", "CandyOkna/SklSekcjaPomaranczowa", 206, BUNDLES), ("GAME PASSES", "CandyOkna/SklSekcjaFioletowa", 262, PASSY),
                                  ("POTIONS", "CandyMale/MalePigulkaBiala", 206, MIKSTURY)):
        sekcja(tytul, czesc, sz)
        for i, (ik, n, o, c, nk) in enumerate(poz):
            sama = len(poz) == 1                # samotna karta na całą szerokość
            dodaj(karta_produktu(TSZ if sama else pol, 222, ikona_passu(ik), n, o, c, nk), None, (i % 2) * (pol + ODST),
                  i % 2 == 1 or i == len(poz) - 1)
    sekcja("DIAMONDS", "CandyOkna/SklSekcjaNiebieska", 226)
    trz = (TSZ - 2 * ODST) / 3
    for i, (ik, n, o, c, nk) in enumerate(GEMY):
        dodaj(karta_produktu(trz, 206, ik, n, o, c, nk), None, i * (trz + ODST), i == 2)
    p = Plotno(TSZ, y)
    for im, x, yy in el:
        p.wklej(im, x, yy)
    return p.im, gdzie, srodki


# ---------------------------------------------------------------- okno

_tlo = None


def tlo_gry():
    global _tlo
    if _tlo is None:
        im = Image.open(P / "EkranLadowania/KeyArtKoty.jpg").convert("RGB").resize((W, H), Image.LANCZOS)
        im = im.filter(ImageFilter.GaussianBlur(11))
        _tlo = Image.blend(im, Image.new("RGB", im.size, (18, 16, 34)), 0.45).resize((W * S, H * S)).convert("RGBA")
    return _tlo.copy()


def okno(ls, przew, gemy="1.25K"):
    p = Plotno(1, 1)
    p.im = tlo_gry()
    sh = wczytaj("CandyOkna/SklHandlarz")
    p.wklej(sh, 292, 112, 176, 176, "mb")
    kaf = [wczytaj(f"CandyOkna/OknoPlyta{i}") for i in range(1, 5)]
    cal = Image.new("RGBA", (kaf[0].width * 2, kaf[0].height * 2))
    for i, k in enumerate(kaf):
        cal.alpha_composite(k, ((i % 2) * kaf[0].width, (i // 2) * kaf[0].height))
    p.wklej(cal.resize((round((OKNO[2] - OKNO[0]) * S), round((OKNO[3] - OKNO[1]) * S)), Image.LANCZOS), OKNO[0], OKNO[1])
    p.napis(961, 93, "SHOP", 70, BIALY, "mm", 4.5)
    p.wklej(wczytaj("CandyKit/CandyX"), 1787, 113, 96, 96, "mm")
    # CODES (jak dziś w grze, z podkładem) i licznik Diamentów
    d = ImageDraw.Draw(p.im)
    d.rounded_rectangle((147 * S, 109 * S, 440 * S, 175 * S), 33 * S, fill=(18, 5, 30))
    p.wklej(KP.barwa(pigulka("CandyMale/MalePigulkaBiala", 296, 68), (240, 84, 158)), 146, 108)
    b = wczytaj("CandyOkna/OpcjeIkony").crop((635, 8, 811, 159))
    p.wklej(b, 196, 140, 62, 62, "mm")
    p.napis(306, 140, "CODES", 35, BIALY, "mm", 3.5)
    p.wklej(wczytaj("CandyOkna/SklLicznik"), 1530, 143, 250, 60, "mm")
    p.wklej(wczytaj("CandyOkna/SklDiament"), 1404, 140, 70, 70, "mm")
    p.napis(1518, 142, gemy, 32, BIALY, "mm", 3)
    # lista przycięta do wnętrza
    lh = ls.height / S
    przew = max(0, min(przew, lh - WYS))
    wyc = ls.crop((0, round(przew * S), ls.width, round((przew + WYS) * S)))
    p.im.alpha_composite(wyc, (TX * S, WN[1] * S))
    # pasek przewijania
    sx, szer = 1709, 16
    d = ImageDraw.Draw(p.im)
    d.rounded_rectangle((sx * S, (WN[1] + 6) * S, (sx + szer) * S, (WN[3] - 6) * S), 8 * S, fill=(196, 220, 242), outline=(120, 160, 204), width=S)
    tor = WYS - 12
    sh_, sy = tor * WYS / lh, tor * przew / lh
    d.rounded_rectangle((sx * S, (WN[1] + 6 + sy) * S, (sx + szer) * S, (WN[1] + 6 + sy + sh_) * S), 8 * S, fill=(58, 142, 222), outline=INK, width=round(2.5 * S))
    return p, przew


def karta_statow(p, cx, dol):
    """karta przedmiotu po dotknięciu (ta sama co w grze), nad kaflem; liczby = propozycja (Lv 20 legendary, ocena F)"""
    k = KP.karta("ROYAL LION PLATE", "legendary", "LEGENDARY · CHEST · LV 1", [("ARM", "200", None), ("CON", "80", None)],
                 ("SET BONUS: 5 ARMOR PIECES", (255, 190, 60), ["+15% Strength, +10% Constitution"]))
    f = 1.2
    k = k.resize((round(k.width * f * S / 2), round(k.height * f * S / 2)), Image.LANCZOS)
    x = cx * S - k.width / 2
    x = max(x, (WN[0] + 8) * S)
    y = dol * S - k.height
    cien = Image.new("RGBA", k.size, (10, 6, 30, 0))
    cien.putalpha(k.getchannel("A").point(lambda v: v * 120 // 255))
    p.im.alpha_composite(cien.filter(ImageFilter.GaussianBlur(9 * S)), (round(x), round(y + 6 * S)))
    p.im.alpha_composite(k, (round(x), round(y)))


def okienko_szans(p):
    """ODDS: pełna lista petów z szansą i premią, na przyciemnionej liście"""
    cz = Image.new("RGBA", p.im.size)
    d = ImageDraw.Draw(cz)
    d.rounded_rectangle((WN[0] * S, WN[1] * S, WN[2] * S, WN[3] * S), 20 * S, fill=(14, 10, 40, 165))
    p.im.alpha_composite(cz)
    w, h = 1040, 700
    x, y = (WN[0] + WN[2] - w) / 2, WN[1] + 8
    pan = slice9(wczytaj("CandyOkna/SklKarta"), w, h, 34, 0.9)
    d = ImageDraw.Draw(p.im)
    d.rounded_rectangle((round((x - 5) * S), round((y - 5) * S), round((x + w + 5) * S), round((y + h + 5) * S)), 34 * S, fill=INK)
    p.im.alpha_composite(pan, (round(x * S), round(y * S)))
    p.napis(x + 34, y + 46, "STARCANDY EGG ODDS", 48, BIALY, "lm", 4)
    p.wklej(wczytaj("CandyKit/CandyX"), x + w - 46, y + 46, 70, 70, "mm")
    yy = y + 90
    for plik, nazwa, rz, szansa, stat, _, dluga in PETY:
        p.im.alpha_composite(slice9(wczytaj("CandyOkna/IdxPanelZloty" if rz == "unique" else "CandyOkna/IdxPanel"), w - 48, 84, 30, 0.7), (round((x + 24) * S), round(yy * S)))
        p.wklej(ramka(rz, f"SklepPremium/{plik}", 76, 0.72), x + 34, yy + 3)
        p.napis(x + 128, yy + 28, nazwa, 34, BIALY, "lm", 3)
        p.tekst(x + 129, yy + 61, rz.upper(), 24, hexc(RZ[rz]), "lm")
        if stat:
            p.wklej(wczytaj(f"StatIkony/{stat}"), x + 600, yy + 42, 44, 44, "mm")
        p.napis(x + 630, yy + 43, dluga, 32, BIALY, "lm", 3, maks=230)
        p.napis(x + w - 46, yy + 43, f"{szansa}%", 48, ZLOTY if rz == "unique" else BIALY, "rm", 4)
        yy += 89
    p.tekst(x + w / 2, yy + 22, "Every egg is rolled on its own. x5 and x10 have the same odds.", 28, GRANAT, "mm")
    p.tekst(x + w / 2, yy + 54, "The bonus works while the pet is by your side.", 26, NIEB, "mm")


def okna(ktore):
    wyn = {}

    def zapisz(kod, nazwa, p):
        im = p.im.convert("RGB").resize((W, H), Image.LANCZOS)
        im.save(CEL / f"{kod}_{nazwa}.jpg", quality=92)
        wyn[kod] = im
        print(kod, nazwa, flush=True)

    chce = lambda k: not ktore or k in ktore  # noqa: E731
    if any(chce(k) for k in ("48a", "48b", "48c", "48f")):
        ls, g, sr = lista("WARRIOR")
        if chce("48a"):
            zapisz("48a", "sklep_jajko_premium", okno(ls, 0)[0])
        if chce("48b"):
            p, _ = okno(ls, 0)
            okienko_szans(p)
            zapisz("48b", "sklep_szanse_jajka", p)
        if chce("48f"):
            zapisz("48f", "sklep_demigod_kup", okno(ls, g["demigod"] - 10)[0])
    if chce("48c"):
        ls, g, sr = lista("WARRIOR", "Chest")
        p, prz = okno(ls, g["set"] - 6)
        cx, y = sr["Chest"]
        karta_statow(p, TX + cx, WN[1] + g["set"] - prz + y + 6)
        zapisz("48c", "sklep_set_wojownik", p)
    for kod, kl, n in (("48d", "SCOUT", "sklep_set_zwiadowca"), ("48e", "MAGE", "sklep_set_mag")):
        if chce(kod):
            ls, g, _ = lista(kl)
            zapisz(kod, n, okno(ls, g["set"] - 6)[0])
    if chce("48g") or chce("48h"):
        ls, g, _ = lista("WARRIOR", None, True)
        if chce("48g"):
            zapisz("48g", "sklep_demigod_po_zakupie", okno(ls, g["demigod"] - 10)[0])
        if chce("48h"):
            zapisz("48h", "sklep_karnety_diamenty", okno(ls, 99999)[0])
    if ktore and "53" in ktore:                 # D-353: karnety i mikstury
        ls, g, _ = lista("WARRIOR")
        zapisz("53a", "sklep_karnety", okno(ls, g["GAME PASSES"] - 8)[0])
        zapisz("53b", "sklep_mikstury", okno(ls, g["POTIONS"] - 8)[0])
    return wyn


def arkusz(wyn):
    opisy = {"48a": "1. Góra listy: jajko premium", "48b": "2. Po kliknięciu ODDS: wszystkie szanse", "48c": "3. Set Wojownika, dotknięta zbroja",
             "48d": "4. Set Zwiadowcy", "48e": "5. Set Maga", "48f": "6. Demigod przed zakupem", "48g": "7. Demigod po zakupie",
             "48h": "8. Dół listy: karnety i Diamenty"}
    ow, oh, og = 1440, 810, 64
    t = Image.new("RGB", (2 * ow + 60, 4 * (oh + og) + 20), (24, 20, 44))
    d = ImageDraw.Draw(t)
    f = _nunito(38)
    for i, k in enumerate(sorted(wyn)):
        x, y = 20 + (i % 2) * (ow + 20), 10 + (i // 2) * (oh + og)
        d.text((x + 8, y + og / 2), opisy[k], font=f, fill=(255, 255, 255), anchor="lm")
        t.paste(wyn[k].resize((ow, oh), Image.LANCZOS), (x, y + og))
    t.save(CEL / "48_sklep_premium.jpg", quality=90)
    print("48_sklep_premium.jpg", t.size)


# ---------------------------------------------------------------- arkusze projektów z opisem (do akceptacji)

ZESTAWY = {
    "48j_arkusz_set_wojownik": ("set_wojownik_lionheart", "Set Wojownika: LIONHEART, 7 części", "Lionheart", [
        ("Weapon", "Lionheart Blade", "DMG 700 · STR 100 · CON 80"), ("OffHand", "Roaring Shield", "BLOCK 16% · CON 100 · STR 80"),
        ("Helmet", "Lion Mane Helm", "ARM 100 · CON 100 · STR 80"), ("Chest", "Royal Lion Plate", "ARM 200 · CON 80"),
        ("Gloves", "Golden Claw Gauntlets", "STR 160 · CON 80"), ("Belt", "Pride Belt", "CON 100 · STR 80"),
        ("Boots", "Lion Paw Greaves", "DEX 160 · STR 80")], "Komplet 5 części zbroi: +15% STR, +10% CON"),
    "48k_arkusz_set_zwiadowca": ("set_zwiadowca_kitsune", "Set Zwiadowcy: KITSUNE, 6 części", "Kitsune", [
        ("Weapon", "Foxfire Bow", "DMG 700 · LUCK 100 · DEX 80"), ("Helmet", "Fox Mask Hood", "ARM 100 · DEX 160 · CON 80"),
        ("Chest", "Nine-Tail Cloak", "ARM 200 · DEX 80"), ("Gloves", "Foxpaw Gloves", "STR 160 · DEX 80"),
        ("Belt", "Spirit Bell Sash", "CON 100 · DEX 80"), ("Boots", "Moonstep Boots", "DEX 160 · CON 80")],
        "Komplet 5 części zbroi: +15% DEX, +10% LUCK"),
    "48l_arkusz_set_mag": ("set_mag_prism", "Set Maga: PRISM ARCHMAGE, 6 części", "Prism", [
        ("Weapon", "Prism Staff", "DMG 700 · INT 120 · LUCK 80"), ("Helmet", "Prism Crown Hat", "INT 160 · CON 100 · LUCK 80"),
        ("Chest", "Prismweave Robe", "ARM 240 · CON 100 · INT 80"), ("Gloves", "Shardlight Gloves", "INT 160 · CON 80"),
        ("Belt", "Rainbow Core Belt", "CON 100 · STR 100 · INT 80"), ("Boots", "Crystal Boots", "DEX 160 · INT 80")],
        "Komplet 5 części zbroi: +15% INT, +10% CON"),
}
IKONY = [("Pustynia", "PetyIkony2D", ["kaktusik", "fenek", "wielbladek", "skarabeusz", "sfinksik"], "dziś w grze (render modelu)"),
         ("Góry", "PetyIkony2D", ["swistaczek", "owieczka_chmurka", "pandka", "irbis", "yeti_maluch"], "dziś w grze (render modelu)"),
         ("Lodowiec", "PetyIkony2D_lodowiec", ["mszysta_myszka", "pingwin_slizgacz", "maly_mors", "maly_narwal", "mamucik"], "nowe, z modelu (kraina jeszcze poza grą)")]


def _nunito(px):
    f = ImageFont.truetype(str(FONTY / "Nunito.ttf"), px)
    f.set_variation_by_axes([700])
    return f


def _pl(t, x, y, napis, px, kolor=GRANAT, kotw="lm", maks=None):
    d = ImageDraw.Draw(t)
    while maks and d.textlength(napis, font=_nunito(px)) > maks:
        px -= 1
    d.text((x, y), napis, font=_nunito(px), fill=kolor, anchor=kotw)


def arkusze_projektow():
    def plansza(plik, tytul, wys):
        im = Image.open(RAW / f"{plik}.png").convert("RGB").resize((1920, 1072), Image.LANCZOS)
        t = Image.new("RGB", (1920, 80 + 1072 + wys), BIALY)
        ImageDraw.Draw(t).rectangle((0, 0, 1920, 80), fill=(24, 20, 44))
        _pl(t, 30, 40, tytul, 42, BIALY)
        t.paste(im, (0, 80))
        ImageDraw.Draw(t).rectangle((0, 1152, 1920, 1152 + wys), fill=(226, 240, 252))
        return t

    def pole(t, i, kol, y0, h, ramka_im, nazwa, l1, l2):
        w = 1920 // kol
        x, y = (i % kol) * w + 24, y0 + (i // kol) * h
        r = ramka_im.convert("RGBA")
        r.thumbnail((112, 114), Image.LANCZOS)
        t.paste(r, (x, y), r)
        _pl(t, x + 126, y + 24, nazwa, 28, maks=w - 160)
        _pl(t, x + 126, y + 60, l1, 25, (70, 96, 150))
        _pl(t, x + 126, y + 90, l2, 24, (70, 96, 150), maks=w - 160)

    t = plansza("jajko_premium_pety", "Jajko premium STARCANDY EGG i sześć petów (propozycja, szanse razem 100%)", 330)
    for i, (plik, nazwa, rz, szansa, _, _, dluga) in enumerate(PETY):
        pole(t, i, 3, 1174, 134, ramka(rz, f"SklepPremium/{plik}", 112, 0.72), nazwa.title(), f"{rz.capitalize()}, szansa {szansa}%", dluga)
    _pl(t, 960, 1454, "Pegaz jest na arkuszu dwa razy: stoi i leci (to ten sam pet). Ceny 99 / 449 / 799 czekają na zgodę Pawła.", 27, GRANAT, "mm")
    t.save(CEL / "48i_arkusz_jajko_premium.jpg", quality=91)
    for kod, (plik, tytul, kot, czesci, komplet) in ZESTAWY.items():
        rz = (len(czesci) + 3) // 4 if len(czesci) > 6 else 2
        kol = 4 if len(czesci) > 6 else 3
        t = plansza(plik, tytul, rz * 134 + 74)
        nazwy = dict(SLOTY)
        for i, (slot, nazwa, staty) in enumerate(czesci):
            pole(t, i, kol, 1174, 134, ramka("legendary", f"SklepPremium/{kot}{slot}", 112, 0.73), nazwa, nazwy[slot].capitalize(), staty)
        _pl(t, 960, 1174 + rz * 134 + 20, komplet + ". Siła jak legendy Bagna z Lv 20, zakładanie od Lv 1. Liczby to propozycja.", 27, GRANAT, "mm")
        t.save(CEL / f"{kod}.jpg", quality=91)
    # ikony petów: dziś i propozycja 2D
    bok = 250
    t = Image.new("RGB", (60 + 5 * (2 * bok + 40), 100 + 3 * (bok + 130)), (247, 251, 255))
    ImageDraw.Draw(t).rectangle((0, 0, t.width, 84), fill=(24, 20, 44))
    _pl(t, 30, 42, "Ikony petów: po lewej z modelu 3D, po prawej propozycja 2D w stylu 15 pierwszych petów", 42, BIALY)
    for r, (kraina, kat, pety, opis) in enumerate(IKONY):
        y = 100 + r * (bok + 130)
        _pl(t, 40, y + 28, f"{kraina}: {opis}", 34)
        for i, p in enumerate(pety):
            for j, sc in enumerate((P / kat / f"{p}.png", P / "SklepPremium/PetyIkony2D_propozycja" / f"{p}.png")):
                k = Image.open(sc).convert("RGBA")
                k = k.crop(k.getbbox())
                k.thumbnail((bok - 20, bok - 20), Image.LANCZOS)
                x = 40 + i * (2 * bok + 40) + j * bok
                if j:
                    ImageDraw.Draw(t).rounded_rectangle((x, y + 56, x + bok - 4, y + 56 + bok), 24, fill=(214, 240, 218))
                t.paste(k, (x + (bok - 4 - k.width) // 2, y + 56 + (bok - k.height) // 2), k)
    t.save(CEL / "48m_ikony_petow.jpg", quality=91)
    print("arkusze ok")


if __name__ == "__main__":
    ktore = [a for a in sys.argv[1:] if a.startswith(("48", "53")) or a == "arkusze"]
    w_ = okna(ktore)
    if not ktore:
        arkusz(w_)
    if not ktore or "arkusze" in sys.argv:
        arkusze_projektow()
