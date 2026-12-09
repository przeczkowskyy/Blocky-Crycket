#!/usr/bin/env python3
"""Podgląd złożonych okien kuźni (FORGE, UPGRADE), koła ocen i enchantera z części na dysku (przed wgraniem do
Roblox): ten sam układ co w kodzie okien (piksele makiety 1920 × 1080, src/client/CandyKuznia.luau), przykładowe
dane. Wynik: assets/processed/CandyKuznia/_podglad.jpg (arkusz 2 × 2) i _podglad_<ekran>.jpg.

    python tools/kuznia_enchanter_candy_podglad.py
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import indeks_sklep_candy_podglad as P  # noqa: E402

ROOT = P.ROOT
CK = ROOT / "assets/processed/CandyKuznia"
D = json.loads((CK / "kuznia.json").read_text(encoding="utf-8"))
GRANAT, NIEB, INK = P.GRANAT, P.NIEB, P.INK
tekst, lg, fr, fit, wklej, slice9, barw, hexc = P.tekst, P.lg, P.fr, P.fit, P.wklej, P.slice9, P.barw, P.hexc
OCENY = ["F", "D", "C", "B", "A", "S", "SS", "SSS"]
KOL_OC = {"F": (150, 158, 172), "D": (196, 138, 92), "C": (98, 208, 110), "B": (79, 170, 255), "A": (190, 120, 255),
          "S": (255, 198, 60), "SS": (255, 112, 58), "SSS": (255, 160, 220)}
RZ = {"common": "808A98", "rare": "2C84E2", "epic": "9E5CE2", "legendary": "E89616"}


def ob(n):
    for p in (CK / f"{n}.png", ROOT / f"assets/processed/{n}.png", ROOT / f"assets/processed/Kuznia/{n}.png",
              ROOT / f"assets/processed/StatIkony/{n}.png", ROOT / f"assets/processed/IkonyPrzedmiotow/{n}.png"):
        if p.exists():
            return Image.open(p).convert("RGBA")
    return P.obraz(n)


def plyt(n, w, h, r=None, s=None):
    im = ob(n)
    return slice9(im, w, h, r or im.height // 2 - 2, s or (1 if r else h / im.height))


def prost(t, n, box, r=None, s=None):
    """Płytka 9-slice jak Rama.plytka w grze (r = róg w px obrazu, s = SliceScale)."""
    x0, y0, x1, y1 = box
    t.alpha_composite(plyt(n, x1 - x0, y1 - y0, r, s), (round(x0), round(y0)))


def kafel(t, ikona, rz, x, y, s, pytajnik=False):
    ram = ob("CandyFrame" + rz.capitalize()) if not pytajnik else ob("KuzKafel")
    wklej(t, ram.resize((s, s), Image.LANCZOS), x, y, "mm")
    if ikona:
        ik = fit(ob(ikona), s * 0.68, s * 0.68)
        if pytajnik:
            ik = barw(ik, "27436E")
        wklej(t, ik, x, y, "mm")
    if pytajnik:
        tekst(ImageDraw.Draw(t), (x, y), "?", P.lg(s * 0.55), obrys=4)


def zakladki(t, d, akt):
    for i, n in enumerate(("FORGE", "UPGRADE")):
        z = fit(P.obraz("DrzZakladkaZolta" if n == akt else "DrzZakladkaNiebieska"), 214, 60)
        wklej(t, z, 242 + i * 232, 143, "mm")
        tekst(d, (242 + i * 232, 142), n, lg(32), obrys=3)


def guzik_zielony(t, d, cx, cy, w, h, napis, px):
    wklej(t, P.pigulka("SklKup", w, h), cx, cy, "mm")
    tekst(d, (cx, cy - 2), napis, lg(px), obrys=4)


def tekst_w(d, xy, t, rozmiar, szer, czcionka=None, **kw):
    """Tekst zmniejszany, aż zmieści się w szerokości pola — jak TextScaled z MaxTextSize w grze."""
    czcionka = czcionka or lg
    px = rozmiar
    while px > 8 and d.textlength(t, font=czcionka(px)) > szer:
        px -= 1
    tekst(d, xy, t, czcionka(px), **kw)


def ocena(t, d, o, x, y, r, przygaszona=False):
    """Plakietka oceny z arkusza (Ocena<X>.png, referencja Pawła 9.12) o wysokości 2r; przygaszona = szara i bledsza."""
    im = ob("Ocena" + o)
    h = round(2 * r)
    im = im.resize((round(h * im.width / im.height), h), Image.LANCZOS)
    if przygaszona:
        im = barw(im, "78768A")
        a = im.getchannel("A").point(lambda v: v * 3 // 4)
        im.putalpha(a)
    wklej(t, im, x, y, "mm")


def pasek(t, x0, x1, y, h, zloty):
    """Pasek osi ocen z arkusza (KuzPasekZloty / KuzPasekPusty) od x0 do x1."""
    im = ob("KuzPasekZloty" if zloty else "KuzPasekPusty")
    t.alpha_composite(slice9(im, x1 - x0, h, im.height // 2, h / im.height), (round(x0), round(y - h / 2)))


def zaznaczenie(t, x, y, s):
    """Złota ramka wyboru z arkusza (KuzZaznaczenie) wokół kafla o boku s."""
    wklej(t, ob("KuzZaznaczenie").resize((s + 12, s + 12), Image.LANCZOS), x, y, "mm")


def info(t, d, box, napis, px):
    """Miętowa pigułka podpowiedzi z arkusza (KuzInfo) z napisem dopasowanym do szerokości."""
    x0, y0, x1, y1 = box
    im = ob("KuzInfo")
    t.alpha_composite(slice9(im, x1 - x0, y1 - y0, im.height // 2 - 2, (y1 - y0) / im.height), (x0, y0))
    tekst_w(d, ((x0 + x1) / 2, (y0 + y1) / 2), napis, px, x1 - x0 - 48, fr, kolor=(40, 120, 50))


def luk(t, cx, cy, srednica, kolor, szansa, krycie=1.0):
    """Pasek szansy: biały pierścień z arkusza (KuzPierscien) barwiony i przycięty do łuku wokół dołu koła."""
    s = round(srednica)
    pier = barw(ob("KuzPierscien").resize((s, s), Image.LANCZOS), kolor)
    maska = Image.new("L", (s, s), 0)
    ImageDraw.Draw(maska).pieslice((0, 0, s, s), 90 - 180 * szansa, 90 + 180 * szansa, fill=round(255 * krycie))
    a = Image.composite(pier.getchannel("A").point(lambda v: round(v * krycie)), Image.new("L", (s, s), 0), maska)
    pier.putalpha(a)
    wklej(t, pier, cx, cy, "mm")


def forge():
    t, tw, d = P.rama("FORGE")
    zakladki(tw, d, "FORGE")
    for box in ((196, 236, 646, 932), (664, 236, 1226, 932), (1244, 236, 1722, 932)):
        prost(tw, "KuzPanel", box, 40, 0.7)
    for i, (n, ak) in enumerate((("WEAPONS", True), ("ARMOR", False))):
        z = fit(P.obraz("DrzZakladkaZolta" if ak else "DrzZakladkaNiebieska"), 196, 54)
        wklej(tw, z, 312 + i * 218, 272, "mm")
        tekst(d, (312 + i * 218, 271), n, lg(28), obrys=3)
    bronie = ["kot_mag_las_kostur", "kot_mag_bagno_kostur", "zwiadowca_las_luk", "kot_mag_dzungla_kostur", "rycerz_bagno_miecz"]
    for i in range(15):
        x, y = 258 + (i % 4) * 106, 360 + (i // 4) * 106
        if i < 5:
            kafel(tw, bronie[i] if (ROOT / f"assets/processed/IkonyPrzedmiotow/{bronie[i]}.png").exists() else "kot_mag_kostur",
                  ["common", "rare", "rare", "epic", "epic"][i], x, y, 92)
        else:
            kafel(tw, None, "common", x, y, 92, True)
    tekst(d, (421, 874), "Found 5 / 15", fr(24), NIEB)
    sy = fit(ob("KuzSylwetka"), 190, 190)
    wklej(tw, sy, 945, 340, "mm")
    tekst(d, (952, 330), "?", lg(110), obrys=6)
    tekst(d, (945, 458), "FORGING: RANDOM WEAPON", lg(30), obrys=3)
    skl = ["KuzniaSklKulaSlime", "KuzniaSklLisc", None, None]
    for i in range(4):
        x = 780 + i * 110
        wklej(tw, ob("KuzGniazdo").resize((92, 92), Image.LANCZOS), x, 543, "mm")
        if skl[i]:
            wklej(tw, P.obraz("KuzKafel") if False else ob("KuzKafel").resize((92, 92), Image.LANCZOS), x, 543, "mm")
            wklej(tw, fit(ob(skl[i]), 64, 64), x, 540, "mm")
            tekst(d, (x + 26, 568), "x3" if i == 0 else "x2", lg(22), obrys=2.5, kotwica="rm")
    tor = plyt("KuzTor", 400, 50)
    wyp = P.pigulka("IdxKrainaZielona", 88, 44)
    tor.alpha_composite(wyp, (3, 3))
    wklej(tw, tor, 966, 650, "mm")
    wklej(tw, fit(ob("KuzKoniczyna"), 86, 86), 768, 648, "mm")
    tekst(d, (980, 650), "LUCK 11 / 192", lg(28), obrys=3)
    for i, (rz, p) in enumerate((("common", "79%"), ("rare", "16%"), ("epic", "4.6%"), ("legendary", "0.4%"))):
        pl = barw(P.pigulka("IdxPlakietka", 112, 38), RZ[rz])
        wklej(tw, pl, 765 + i * 124, 716, "mm")
        tekst(d, (765 + i * 124, 715), p, lg(22), obrys=2.5)
    tekst(d, (945, 766), "5 / 16  (min 4)", fr(24), NIEB)
    guzik_zielony(tw, d, 905, 848, 330, 88, "FORGE", 52)
    wklej(tw, fit(ob("KuzGuzikNiebieski"), 78, 78), 1138, 848, "mm")
    tekst(d, (1138, 846), "?", lg(46), obrys=3)
    tekst(d, (1483, 272), "LOOT", lg(40), obrys=3.5)
    lup = ["KuzniaSklKulaSlime", "KuzniaSklGrzyb", "KuzniaSklKiel", "KuzniaSklLisc", "KuzniaSklKora", "KuzniaSklKomin",
           "KuzniaSklLuska", "KuzniaSklKosc", "KuzniaSklJedwab", "KuzniaSklLupina", "KuzniaSklGrzybek", "KuzniaSklKielWilka"]
    for i, n in enumerate(lup):
        x, y = 1353 + (i % 3) * 130, 372 + (i // 3) * 136
        kafel(tw, n, ["common", "common", "rare", "legendary"][i % 4], x, y, 112)
        tekst(d, (x - 46, y - 44), "+" + str([1, 1, 4, 12][i % 4]), lg(22), (140, 240, 110), "lm", 2.5)
        tekst(d, (x + 48, y + 40), "x" + str((i * 7) % 9), lg(22), kotwica="rm", obrys=2.5)
    t.alpha_composite(tw)
    return t


def upgrade():
    t, tw, d = P.rama("UPGRADE")
    zakladki(tw, d, "UPGRADE")
    prost(tw, "KuzPanel", (196, 236, 696, 932), 40, 0.7)
    prost(tw, "KuzPanel", (716, 236, 1722, 932), 40, 0.7)
    tekst(d, (446, 272), "YOUR ITEMS", lg(40), obrys=3.5)
    ik = ["kot_mag_las_kostur", "kot_mag_bagno_szata", "kot_mag_dzungla_kostur", "kot_mag_las_kapelusz", "kot_mag_pas",
          "kot_mag_bagno_kostur", "kot_mag_szata", "kot_mag_las_pas", "kot_mag_dzungla_szata", "kot_mag_kapelusz"]
    for i, n in enumerate(ik):
        kafel(tw, n, ["rare", "common", "epic", "common", "rare"][i % 5], 270 + (i % 4) * 116, 370 + (i // 4) * 116, 102)
    zaznaczenie(tw, 270, 370, 102)
    wklej(tw, fit(ob("KuzPodest"), 264, 138), 896, 436, "mm")
    kafel(tw, "kot_mag_las_kostur", "rare", 896, 340, 150)
    tekst(d, (1090, 264), "STICK WAND", lg(46), (90, 160, 230), "lm", 4)
    tekst(d, (1706, 266), "1. Pick a stat", fr(24), NIEB, "rm")
    for i, (o, st, wart, wyb) in enumerate((("C", "Damage", "7", False), ("D", "Intelligence", "6 > 10", True), ("F", "Strength", "3", False))):
        y = 332 + i * 64
        prost(tw, "KuzWierszZloty" if wyb else "KuzWiersz", (1090, y - 28, 1706, y + 28))
        ocena(tw, d, o, 1126, y, 22)
        wklej(tw, fit(ob(st), 38, 38), 1182, y, "mm")
        tekst(d, (1214, y), {"Damage": "DMG", "Intelligence": "INT", "Strength": "STR"}[st], lg(34), kotwica="lm", obrys=3)
        tekst(d, (1694, y), wart, lg(36), (98, 208, 110) if wyb else (255, 255, 255), "rm", 3)
    tekst(d, (760, 528), "2. Pick your goal", fr(24), NIEB, "lm")
    tekst(d, (1696, 528), "total chance from F", fr(22), NIEB, "rm")
    proc = ["start", "92%", "75%", "53%", "29%", "12%", "3.3%", "0.6%"]
    pasek(tw, 800, 1636, 621, 26, False)
    pasek(tw, 800, 1288, 621, 26, True)
    for i, o in enumerate(OCENY):
        x = 800 + i * 119.4
        if o == "A":
            wklej(tw, fit(ob("KuzZlotyPierscien"), 104, 104), x, 621, "mm")
        ocena(tw, d, o, x, 621, 33, i > 4)
        tekst(d, (x, 686), proc[i], lg(24) if i else fr(22), (255, 255, 255) if i else NIEB, obrys=2.5 if i else 0)
    for x, n, k in ((919, "NOW", "2C84E2"), (1278, "GOAL", "E89616")):
        wklej(tw, barw(P.pigulka("IdxPlakietka", 70, 30), k), x, 562, "mm")
        tekst(d, (x, 561), n, lg(18), obrys=2)
    prost(tw, "EncKarta", (760, 730, 1228, 838), 60, 0.5)
    wklej(tw, fit(ob("Intelligence"), 42, 42), 808, 766, "mm")
    tekst(d, (836, 766), "INT", lg(30), kotwica="lm", obrys=3)
    ocena(tw, d, "D", 946, 766, 19)
    tekst(d, (974, 766), "6  >", lg(28), kotwica="lm", obrys=3)
    ocena(tw, d, "A", 1092, 766, 19)
    tekst(d, (1120, 766), "10", lg(30), (98, 208, 110), "lm", 3)
    tekst(d, (994, 806), "4 rolls in a row  -  29% to reach A", fr(21), GRANAT)
    guzik_zielony(tw, d, 1474, 778, 436, 96, "", 50)
    tekst(d, (1300, 776), "UPGRADE", lg(50), kotwica="lm", obrys=4)
    tekst(d, (1610, 778), "15", lg(40), kotwica="rm", obrys=3)
    ryb = ROOT / "assets/processed/CandyKarta/CandyMenuRybka.png"
    wklej(tw, fit(Image.open(ryb).convert("RGBA") if ryb.exists() else ob("KuzKoniczyna"), 50, 50), 1640, 778, "mm")
    info(tw, d, (760, 868, 1696, 916), "Each roll starts at F and costs 15 fish  -  a miss ends the try  -  your item is never lost", 22)
    t.alpha_composite(tw)
    return t


def kolo():
    t = upgrade().convert("RGBA")
    ciem = Image.new("RGBA", t.size, (0, 0, 0, 115))
    t.alpha_composite(ciem)
    tw = Image.new("RGBA", t.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(tw)
    prost(tw, "KuzOkienko", (545, 95, 1377, 985), 90)
    wklej(tw, P.pigulka("DrzZakladkaZolta", 476, 76), 960, 150, "mm")
    wklej(tw, fit(ob("Intelligence"), 50, 50), 790, 148, "mm")
    tekst(d, (980, 148), "UPGRADING INT", lg(40), obrys=3.5)
    # najdłuższa oś (F → SSS), jak w KoloOcen: najwyżej 600 px, wyśrodkowana w okienku, plakietki 50 px, GOAL pod celem
    sx, krok = 961 - 300, 600 / 7
    pasek(tw, sx, sx + 600, 245, 22, False)
    pasek(tw, sx, sx + krok + 8, 245, 22, True)
    for i, o in enumerate(OCENY):
        x = sx + i * krok
        ocena(tw, d, o, x, 245, 31 if o == "D" else 25, i > 1)
    tekst(d, (sx + 600, 291), "GOAL", lg(20), (255, 214, 90), obrys=2.5)
    k = ob("KuzKolo").resize((470, 470), Image.LANCZOS)
    wklej(tw, k, 960, 545, "mm")
    rz = D["kolo"]["torZew"] * 470
    luk(tw, 960, 545, 2 * rz + 18, "%02X%02X%02X" % KOL_OC["D"], 0.82, 0.28)  # poświata, jak w grze
    luk(tw, 960, 545, 2 * rz, "%02X%02X%02X" % KOL_OC["D"], 0.82)
    ocena(tw, d, "D", 960, 520, 52)
    wklej(tw, barw(P.pigulka("IdxPlakietka", 120, 34), "2C84E2"), 960, 438, "mm")
    tekst(d, (960, 437), "GRADE", lg(22), obrys=2)
    tekst(d, (960, 606), "82%", lg(48), KOL_OC["D"], obrys=4)
    tekst(d, (960, 644), "CHANCE", fr(20), NIEB)
    w = fit(ob("KuzWskazowka"), 90, 108).rotate(-150, expand=True)
    wklej(tw, w, 1062, 760, "mm")
    prost(tw, "KuzWiersz", (612, 809, 1308, 873))
    tekst(d, (718, 841), "ROLL 2 / 4", lg(32), obrys=3)
    wklej(tw, fit(ob("Intelligence"), 42, 42), 862, 841, "mm")
    tekst(d, (890, 841), "INT", lg(30), kotwica="lm", obrys=3)
    ocena(tw, d, "D", 984, 841, 20)
    tekst(d, (1060, 841), "6 > 7", lg(32), (98, 208, 110), obrys=3)
    tekst(d, (1222, 841), "15", lg(32), kotwica="rm", obrys=3)
    for cx, n, k in ((775, "HIT = GRADE UP", "SklKup"), (1147, "MISS = ROLL ENDS, ITEM SAFE", "EncPigulka")):
        wklej(tw, P.pigulka(k, 350, 52) if k == "SklKup" else plyt(k, 350, 52), cx, 919, "mm")
        tekst_w(d, (cx, 918), n, 24, 300, obrys=2.5)
    t.alpha_composite(tw)
    return t


def enchanter():
    t, tw, d = P.rama("ENCHANTER")
    prost(tw, "KuzPanel", (196, 236, 650, 932), 40, 0.7)
    tekst(d, (423, 272), "YOUR WEAPONS", lg(40), obrys=3.5)
    bronie = ["kot_mag_las_kostur", "kot_mag_bagno_kostur", "kot_mag_dzungla_kostur", "kot_mag_kostur", "rycerz_bagno_miecz",
              "kot_mag_las_kostur", "kot_mag_bagno_kostur", "kot_mag_dzungla_kostur", "kot_mag_kostur"]
    for i in range(12):
        x, y = 262 + (i % 4) * 107, 366 + (i // 4) * 107
        if i < len(bronie):
            kafel(tw, bronie[i], ["rare", "epic", "common", "rare"][i % 4], x, y, 96)
            if i in (0, 2, 5):
                wklej(tw, fit(ob(["EnchanterZakOgien", "EnchanterZakTrucizna", "EnchanterZakPiorun"][i % 3]), 40, 40), x + 32, y + 32, "mm")
        else:
            wklej(tw, ob("KuzKafel").resize((96, 96), Image.LANCZOS), x, y, "mm")
    zaznaczenie(tw, 262, 366, 96)
    info(tw, d, (226, 874, 620, 920), "WEAPONS ONLY  -  9 owned", 22)
    fi = ob("EncFiolet")
    tw.alpha_composite(slice9(fi, 672, 696, 56, 0.6), (668, 236))
    s = ob("EncScena").resize((644, round(644 * 594 / 1024)), Image.LANCZOS)
    m = Image.new("L", s.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, s.width - 1, s.height - 1), 24, fill=255)
    s.putalpha(Image.composite(s.getchannel("A"), m, m))
    wklej(tw, s, 682, 250)
    kafel(tw, "kot_mag_las_kostur", "rare", 1004, 400, 170)
    tekst(d, (1004, 688), "STICK WAND", lg(50), (120, 190, 255), obrys=4)
    e = ob("EncGuzik")
    wklej(tw, e.resize((460, round(460 * e.height / e.width)), Image.LANCZOS), 1004, 812, "mm")
    tekst(d, (1004, 808), "ENCHANT", lg(56), obrys=4.5)
    for y0, y1, nag in ((262, 588, "CURRENT SPELL"), (630, 800, "SPELL CHANCES")):
        prost(tw, "EncKarta", (1364, y0, 1714, y1), 60, 0.5)
        wklej(tw, plyt("EncPigulka", 250, 46), 1539, y0 - 6, "mm")
        tekst(d, (1539, y0 - 7), nag, lg(24), obrys=2.5)
    kafel(tw, "EnchanterZakOgien", "common", 1539, 350, 108)
    tekst(d, (1539, 436), "FLAME I", lg(40), obrys=3.5)
    wklej(tw, barw(P.pigulka("IdxPlakietka", 220, 30), RZ["common"]), 1539, 476, "mm")
    tekst(d, (1539, 475), "COMMON - TIER I", lg(18), obrys=2)
    tekst(d, (1539, 510), "Burn on 10% of hits", fr(22), GRANAT)
    tekst(d, (1539, 540), "A new spell replaces it", fr(18), NIEB)
    for i, (rz, n) in enumerate((("common", "COMMON 60%"), ("rare", "RARE 28%"), ("epic", "EPIC 10%"), ("legendary", "LEGEND 2%"))):
        x, y = 1458 + (i % 2) * 162, 684 + (i // 2) * 58
        wklej(tw, barw(P.pigulka("IdxPlakietka", 148, 42), RZ[rz]), x, y, "mm")
        tekst(d, (x, y - 1), n, lg(20), obrys=2)
    for x, n, g, z in ((1462, "ODDS", "KuzGuzikNiebieski", "?"), (1616, "SPELLS", "KuzGuzikFioletowy", "")):
        wklej(tw, fit(ob(g), 88, 88), x, 852, "mm")
        if z:
            tekst(d, (x, 850), z, lg(50), obrys=3.5)
        else:
            wklej(tw, fit(ob("EnchanterKsiega"), 56, 56), x, 852, "mm")
        tekst(d, (x, 914), n, lg(24), obrys=2.5)
    t.alpha_composite(tw)
    return t


ZAKLECIA = [("VENOM", "EnchanterZakTrucizna", "common", "Poison on 10 / 15 / 20% of hits"),
            ("FLAME", "EnchanterZakOgien", "common", "Burn on 10 / 15 / 20% of hits"),
            ("SHARPNESS", "EnchanterZakObrazenia", "common", "+4 / 8 / 12% weapon damage"),
            ("FROST", "EnchanterZakLod", "rare", "Slow on 12 / 18 / 25% of hits"),
            ("BLEED", "EnchanterZakKrew", "rare", "Bleed on 12 / 18 / 25% of hits"),
            ("PRECISION", "EnchanterZakSzansaKryt", "rare", "+2 / 4 / 6% critical chance"),
            ("BRUTALITY", "EnchanterZakKrytyk", "epic", "+15 / 25 / 40% critical damage"),
            ("THUNDER", "EnchanterZakPiorun", "epic", "Magic strike on 15 / 22 / 30% of hits"),
            ("PIERCING", "EnchanterZakPrzebicie", "epic", "Ignores 8 / 14 / 20% of enemy armor"),
            ("LIFESTEAL", "EnchanterZakWampiryzm", "legendary", "Heals 3 / 5 / 8% of damage dealt"),
            ("RADIANCE", "EnchanterZakSwiatlo", "legendary", "Heal on 20 / 30 / 40% of hits")]
SZ_RZ = {"common": "20.0%", "rare": "9.33%", "epic": "3.33%", "legendary": "1.00%"}


def okienko_na_enchanterze(W, H, tytul):
    """Przyciemniony enchanter i jasne okienko W × H na środku (jak L.okienko); zwraca t, warstwę, rysownik i początek."""
    t = enchanter().convert("RGBA")
    t.alpha_composite(Image.new("RGBA", t.size, (0, 0, 0, 115)))
    tw = Image.new("RGBA", t.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(tw)
    x0, y0 = (1920 - W) // 2, (1080 - H) // 2
    prost(tw, "KuzOkienko", (x0, y0, x0 + W, y0 + H), 90)
    wklej(tw, fit(P.obraz("DrzZakladkaZolta"), 420, 84), x0 + W / 2, y0 + 2, "mm")
    tekst_w(d, (x0 + W / 2, y0), tytul, 44, 300, obrys=3.5)
    return t, tw, d, x0, y0


def naglowek(tw, d, x, y, w, napis):
    wklej(tw, plyt("EncPigulka", w, 46), x, y, "mm")
    tekst_w(d, (x, y - 1), napis, 24, w * 0.86, obrys=2.5)


def chip(tw, d, x, y, w, h, rz):
    wklej(tw, barw(P.pigulka("IdxPlakietka", w, h), RZ[rz]), x, y, "mm")
    tekst_w(d, (x, y - 1), rz.upper(), 16, w * 0.86, obrys=2)


def kolor_nazwy(rz):
    return (255, 255, 255) if rz == "common" else hexc(RZ[rz])


def odds():
    W, H = 1230, 900
    t, tw, d, X, Y = okienko_na_enchanterze(W, H, "REAL ODDS")
    prost(tw, "EncKarta", (X + 34, Y + 80, X + 728, Y + 824), 60, 0.5)
    naglowek(tw, d, X + 381, Y + 78, 280, "WHICH SPELL")
    krok = min(63, 660 / len(ZAKLECIA))
    poprz = None
    for i, (n, ik, rz, _) in enumerate(ZAKLECIA):
        y = Y + 120 + krok / 2 + i * krok
        if poprz and poprz != rz:
            lin = ob("EncLinia")
            tw.alpha_composite(slice9(lin, 644, 6, 10, 6 / lin.height), (X + 60, round(y - krok / 2 - 3)))
        poprz = rz
        kafel(tw, ik, rz, X + 92, y, round(krok - 8))
        tekst_w(d, (X + 134, y), n, 34, 250, kolor=kolor_nazwy(rz), kotwica="lm", obrys=3)
        chip(tw, d, X + 480, y, 150, 32, rz)
        tekst(d, (X + 700, y), SZ_RZ[rz], lg(34), kotwica="rm", obrys=3)
    prost(tw, "EncKarta", (X + 758, Y + 80, X + 1198, Y + 406), 60, 0.5)
    naglowek(tw, d, X + 978, Y + 78, 310, "WHICH TIER")
    for i, p in enumerate(("60.0%", "30.0%", "10.0%")):
        y = Y + 160 + i * 84
        wklej(tw, fit(ob(f"EncTier{i + 1}"), 64, 64), X + 822, y, "mm")
        tekst(d, (X + 868, y), "TIER " + "I" * (i + 1), lg(34), kotwica="lm", obrys=3)
        tekst(d, (X + 1170, y), p, lg(34), kotwica="rm", obrys=3)
    ik_ = ob("EncInfoKarta")
    tw.alpha_composite(slice9(ik_, 440, 186, 40, 0.7), (X + 758, Y + 432))
    wklej(tw, fit(ob("EncGwiazdka"), 62, 62), X + 978, Y + 484, "mm")
    tekst(d, (X + 978, Y + 548), "Luck does not change", fr(26), GRANAT)
    tekst(d, (X + 978, Y + 580), "these odds (yet).", fr(26), GRANAT)
    wklej(tw, fit(ob("EnchanterZakSzansaKryt"), 140, 140), X + 978, Y + 740, "mm")
    tekst(d, (X + W / 2, Y + H - 58), "TAP ANYWHERE TO CLOSE", fr(22), NIEB)
    t.alpha_composite(tw)
    return t


def ksiega():
    W, H = 1620, 930
    t, tw, d, X, Y = okienko_na_enchanterze(W, H, "SPELLS")
    wklej(tw, fit(ob("EnchanterKsiega"), 62, 62), X + W / 2 - 118, Y, "mm")
    wierszy = (len(ZAKLECIA) + 2) // 2
    krok = min(136, 790 / wierszy)
    h = round(krok - 14)

    def poloz(n):
        kol = 0 if n < wierszy else 1
        w = n if kol == 0 else n - wierszy
        return X + 32 + kol * 796, Y + 68 + w * krok

    for n, (nazwa, ik, rz, opis) in enumerate(ZAKLECIA):
        x, y = poloz(n)
        prost(tw, "KuzWiersz", (x, y, x + 764, y + h), 44, 0.55)
        ps = barw(ob("EncPasek"), RZ[rz])
        tw.alpha_composite(slice9(ps, 10, h - 30, ps.width // 2 - 1, 10 / ps.width), (round(x + 14), round(y + 15)))
        kafel(tw, ik, rz, x + 34 + (h - 24) / 2, y + h / 2, h - 24)
        tx = x + 34 + h - 24 + 16
        tekst_w(d, (tx, y + h * 0.3), nazwa, 36, 300, kolor=kolor_nazwy(rz), kotwica="lm", obrys=3)
        chip(tw, d, x + 536, y + h * 0.3, 150, 32, rz)
        tekst(d, (x + 746, y + h * 0.3), SZ_RZ[rz], lg(34), kotwica="rm", obrys=3)
        for k in range(3):
            wklej(tw, fit(ob(f"EncTier{k + 1}"), 38, 38), tx + 18 + k * 44, y + h * 0.72, "mm")
        tekst_w(d, (tx + 142, y + h * 0.72), opis, 24, 764 - (tx - x) - 160, fr, kolor=GRANAT, kotwica="lm")
    x, y = poloz(len(ZAKLECIA))
    tw.alpha_composite(slice9(ob("EncInfoKarta"), 764, h, 40, 0.7), (round(x), round(y)))
    tekst(d, (x + 382, y + h * 0.36), "One spell per weapon.", fr(28), GRANAT)
    tekst(d, (x + 382, y + h * 0.68), "A new spell replaces the old one.", fr(24), (44, 132, 226))
    tekst(d, (X + W / 2, Y + H - 58), "TAP ANYWHERE TO CLOSE", fr(22), NIEB)
    t.alpha_composite(tw)
    return t


def main():
    for n, f in (("odds", odds), ("ksiega", ksiega)):
        f().convert("RGB").save(CK / f"_podglad_{n}.jpg", quality=88)
    ekrany = {"forge": forge(), "upgrade": upgrade(), "kolo": kolo(), "enchanter": enchanter()}
    for n, im in ekrany.items():
        im.convert("RGB").save(CK / f"_podglad_{n}.jpg", quality=88)
    ark = Image.new("RGB", (1920, 1080))
    for i, im in enumerate(ekrany.values()):
        ark.paste(im.convert("RGB").resize((960, 540), Image.LANCZOS), ((i % 2) * 960, (i // 2) * 540))
    ark.save(CK / "_podglad.jpg", quality=90)


if __name__ == "__main__":
    main()
