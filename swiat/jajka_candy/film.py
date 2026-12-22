# -*- coding: utf-8 -*-
"""Obróbka klatek wyklucia jajek Candy (Las, Bagno, Dżungla): poświata, nakładka 2D (napisy etapów, pasek 5 kliknięć, BOOM!,
WHO IS IT?!, napis rzadkości z prawdziwą szansą, premie peta, karta peta), błysk i winieta ekranu, film MP4 i plansza.
PODGLĄD do akceptacji (Paweł 15.12.2026) — gra tego nie używa. Napisy oparte o grę: wyklucie to 5 kliknięć, szanse
i premie petów z swiat/pety_proba (DanePetow.luau), nazwy rzadkości i kolory z ustawienia.json.

    python swiat/jajka_candy/film.py [uklad ...]      (domyślnie: lista WSZYSTKIE)
Wejście: klatki/<uklad>/0001.png … i rzuty.json (z scena.py). Wyjście: filmy/<uklad>.mp4, filmy/<uklad>_plansza.jpg.
"""
import json
import math
import os
import shutil
import subprocess
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
FONTY = os.path.join(REPO, "assets", "makiety", "candy-sky", "kod", "fonty")
WSZYSTKIE = ["las_x1_common", "las_x1_legendary", "las_x2", "las_x3", "bagno_x1_legendary", "dzungla_x1_legendary"]

RZADKOSC = {   # nazwa w grze, kolor (swiat/pety_proba/ustawienia.json), ranga
    "pospolity": ("COMMON", (184, 194, 204), 0), "zwykly": ("UNCOMMON", (107, 214, 107), 1),
    "rzadki": ("RARE", (79, 179, 255), 2), "epicki": ("EPIC", (194, 123, 255), 3),
    "legendarny": ("LEGENDARY", (255, 194, 61), 4),
}
PETY = {       # nazwa, umiejętność, opis, krótkie premie (DanePetow.luau); szansa zależy od rzadkości
    "zoledziak": ("Acorny", "Gatherer", "+2% Fish from fights", ["+2% FISH"]),
    "mchowy_slimak": ("Mossy Snail", "Shell", "+3% Armor", ["+3% ARMOR"]),
    "lisciolis": ("Leaf Fox", "Fox Cunning", "+15% Dexterity, +15% Luck", ["+15% DEX", "+15% LUCK"]),
    "swietlikowka": ("Glow Owl", "Firefly Glow", "+20% Intelligence, +5% XP from fights", ["+20% INT", "+5% XP"]),
    "jelonek_gaju": ("Grove Fawn", "Crystal Antlers", "+20% Strength, +5% Fish and XP from fights", ["+20% STR", "+5% FISH & XP"]),
    "palkus": ("Cattail", "Club", "+3% Strength", ["+3% STR"]),
    "nenufarek": ("Lily Turtle", "Calm Waters", "+3% Constitution", ["+3% CON"]),
    "wazeczka": ("Dragonfly", "Venom Sting", "Poisons the enemy on hit (30%)", ["POISON HITS!"]),
    "ognik": ("Wisp", "Wandering Flame", "Sets the enemy ablaze on hit (25%)", ["FIRE HITS!"]),
    "perlowa_wydra": ("Pearl Otter", "Pearl of the Mire", "+15% Constitution, +6% Fish and XP from fights", ["+15% CON", "+6% FISH & XP"]),
    "ananasik": ("Pineapplet", "Sweet Juice", "+3% Dexterity", ["+3% DEX"]),
    "leniwczyk": ("Lazy Sloth", "Sleepy Lessons", "+2% XP from fights", ["+2% XP"]),
    "tukanik": ("Toucanet", "Hunter's Beak", "+15% Strength, +5% Luck", ["+15% STR", "+5% LUCK"]),
    "posazek": ("Ruin Idol", "Ruin Stone", "+30% Constitution, skills come more often", ["+30% CON", "FASTER SKILLS"]),
    "jaguarek": ("Jaguar Cub", "Call of the Jungle", "+20% Luck, +5% Fish and XP from fights", ["+20% LUCK", "+5% FISH & XP"]),
    # Góry (21.12.2026, PROPOZYCJA): umiejętności i premie robocze — tylko do filmu scenki, w grze jeszcze ich nie ma
    "swistaczek": ("Whistle Pup", "Alarm Whistle", "+3% Dexterity", ["+3% DEX"]),
    "owieczka_chmurka": ("Cloud Lamb", "Woolly Coat", "+3% Constitution", ["+3% CON"]),
    "pandka": ("Scarf Panda", "Warm Scarf", "+15% Constitution, +5% Dexterity", ["+15% CON", "+5% DEX"]),
    "irbis": ("Frostpaw Leopard", "Snowflake Pounce", "Freezes the enemy on hit (25%)", ["FREEZE HITS!"]),
    "yeti_maluch": ("Little Yeti", "Avalanche Roar", "+20% Constitution, +5% Fish and XP from fights", ["+20% CON", "+5% FISH & XP"]),
    # Lodowiec (22.12.2026, PROPOZYCJA): to samo zastrzeżenie — premie robocze, tylko do filmu scenki
    "mszysta_myszka": ("Moss Mouse", "Rolling Moss", "+5% Dexterity", ["+5% DEX"]),
    "pingwin_slizgacz": ("Slip Penguin", "Belly Slide", "+5% Luck", ["+5% LUCK"]),
    "maly_mors": ("Walrus Pup", "Big Applause", "+15% Strength, +5% Constitution", ["+15% STR", "+5% CON"]),
    "maly_narwal": ("Narwhal Calf", "Bubble Breach", "+35% Intelligence, +5% XP from fights", ["+35% INT", "+5% XP"]),
    "mamucik": ("Little Mammoth", "Aurora Call", "+50% Strength, +6% Fish and XP from fights", ["+50% STR", "+6% FISH & XP"]),
}
SZANSE = {"pospolity": ("50%", "1 IN 2"), "zwykly": ("25%", "1 IN 4"), "rzadki": ("15%", "1 IN 7"),
          "epicki": ("8%", "1 IN 12"), "legendarny": ("2%", "1 IN 50")}      # te same w trzech jajkach
ENERGIA = {"las": (110, 240, 228), "bagno": (170, 255, 80), "dzungla": (255, 140, 205), "gory": (214, 240, 255), "lodowiec": (111, 242, 192)}
# zapowiedź przed wybuchem: kolor energii zdradza rzadkość (tak będzie w grze)
ZAPOWIEDZ = {0: "ALMOST!", 1: "ALMOST!", 2: "OOH! BLUE GLOW?!", 3: "WHOA! PURPLE GLOW?!", 4: "NO WAY! GOLD GLOW?!"}
KONTUR = (26, 30, 58)
_FONTY, _NAPISY, _WINIETA = {}, {}, {}


def font(nazwa, rozmiar):
    k = (nazwa, max(8, int(rozmiar)))
    if k not in _FONTY:
        _FONTY[k] = ImageFont.truetype(os.path.join(FONTY, nazwa), k[1])
    return _FONTY[k]


def bloom(im):
    jas = im.convert("L").point(lambda v: 0 if v < 218 else int((v - 218) * 255 / 37))
    blask = Image.composite(im, Image.new("RGB", im.size), jas)
    a = blask.filter(ImageFilter.GaussianBlur(9))
    b = blask.filter(ImageFilter.GaussianBlur(26))
    return ImageChops.screen(im, ImageChops.screen(a, b).point(lambda v: int(v * 0.7)))


def sprezyna(t):
    """0 → 1 z przeskokiem (napisy „wskakują”)."""
    if t <= 0:
        return 0.0
    if t >= 1:
        return 1.0
    return 1 - (1 - t) ** 3 * (1 - 3.2 * t)


def napis(tekst, rozmiar, kolor, poswiata=None, cien=True):
    """Napis z grubym ciemnym obrysem (i opcjonalną barwną poświatą) na przezroczystym tle; z pamięcią podręczną."""
    k = (tekst, int(rozmiar), kolor, poswiata, cien)
    if k in _NAPISY:
        return _NAPISY[k]
    f = font("LuckiestGuy.ttf", rozmiar)
    gr = max(3, f.size // 9)
    b = f.getbbox(tekst, stroke_width=gr)
    m = 8 + (f.size // 3 if poswiata else 0)
    im = Image.new("RGBA", (b[2] - b[0] + 2 * m, b[3] - b[1] + 2 * m + gr), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x, y = m - b[0], m - b[1]
    if poswiata:
        g = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).text((x, y), tekst, font=f, fill=poswiata + (255,), stroke_width=gr + f.size // 7, stroke_fill=poswiata + (255,))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(f.size / 6.0)))
        d = ImageDraw.Draw(im)
    if cien:
        d.text((x, y + gr), tekst, font=f, fill=KONTUR, stroke_width=gr, stroke_fill=KONTUR)
    d.text((x, y), tekst, font=f, fill=kolor, stroke_width=gr, stroke_fill=KONTUR)
    # jaśniejsza górna połowa liter (cukierkowy połysk)
    gora = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(gora).text((x, y), tekst, font=f, fill=(255, 255, 255, 70))
    maska = Image.new("L", im.size, 0)
    ImageDraw.Draw(maska).rectangle((0, 0, im.width, y + (b[3] + b[1]) // 2 - 2), fill=255)
    gora.putalpha(ImageChops.multiply(gora.getchannel("A"), maska))
    im.alpha_composite(gora)
    _NAPISY[k] = im
    return im


def wklej(tlo, im, srodek, skala=1.0, alfa=1.0, obrot=0.0):
    if skala <= 0.03 or alfa <= 0.03:
        return
    if abs(skala - 1.0) > 1e-3:
        im = im.resize((max(1, int(im.width * skala)), max(1, int(im.height * skala))), Image.LANCZOS)
    if abs(obrot) > 0.1:
        im = im.rotate(obrot, expand=True, resample=Image.BICUBIC)
    if alfa < 1.0:
        im = im.copy()
        im.putalpha(im.getchannel("A").point(lambda v: int(v * alfa)))
    tlo.alpha_composite(im, (int(srodek[0] - im.width / 2), int(srodek[1] - im.height / 2)))


def haslo(tlo, nr, tekst, rozmiar, kolor, srodek, f0, f1, obrot=0.0, poswiata=None, puls=0.0):
    """Hasło, które wskakuje w klatce f0, lekko się kołysze i znika przed f1."""
    if nr < f0 or nr > f1:
        return
    s = sprezyna((nr - f0) / 7.0) * (1.0 + puls * abs(math.sin((nr - f0) * 0.4)))
    a = min(1.0, (f1 - nr) / 4.0)
    wklej(tlo, napis(tekst, rozmiar, kolor, poswiata), srodek, s, a, obrot + 1.5 * math.sin(nr * 0.35))


def pigulka(tekst, kolor, rozmiar, jasny_tekst=True):
    f = font("LuckiestGuy.ttf", rozmiar)
    t = napis(tekst, rozmiar, (255, 255, 255) if jasny_tekst else (255, 232, 120), cien=False)
    w, h = t.width + int(f.size * 0.9), int(f.size * 1.75)
    im = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 3, w + 7, h + 7), h // 2 + 4, fill=KONTUR)
    d.rounded_rectangle((4, 4, w + 3, h + 3), h // 2, fill=kolor)
    d.rounded_rectangle((4 + h // 3, 7, w + 3 - h // 3, 4 + h // 3), h // 6, fill=tuple(min(255, c + 45) for c in kolor))
    im.alpha_composite(t, ((im.width - t.width) // 2, (im.height - t.height) // 2 - 1))
    return im


def karta(pet, rzadkosc, szer=620):
    """Karta peta w stylu Candy Sky (wzór: makieta 41): nazwa, rzadkość, szansa, umiejętność, plakietka NEW!."""
    nazwa, skill, opis, _ = PETY[pet]
    szansa = SZANSE[rzadkosc][0]
    rz, kol, _ = RZADKOSC[rzadkosc]
    wys = 232
    im = Image.new("RGBA", (szer + 120, wys + 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0 = 20, 40
    d.rounded_rectangle((x0 - 6, y0 - 4, x0 + szer + 6, y0 + wys + 10), 34, fill=KONTUR)
    d.rounded_rectangle((x0, y0, x0 + szer, y0 + wys), 28, fill=(150, 208, 250))
    d.rounded_rectangle((x0 + 7, y0 + 7, x0 + szer - 7, y0 + wys - 7), 22, fill=(196, 228, 252))
    d.rounded_rectangle((x0 + 7, y0 + 7, x0 + szer - 7, y0 + 30), 22, fill=(222, 240, 255))
    t = napis(nazwa.upper(), 46, (255, 255, 255))
    im.alpha_composite(t, (x0 + (szer - t.width) // 2, y0 + 6))
    p1 = pigulka(rz, tuple(int(c * 0.92) for c in kol), 22)
    p2 = pigulka(szansa + " CHANCE", (40, 52, 110), 22, jasny_tekst=False)
    odst = 22
    px = x0 + (szer - p1.width - p2.width - odst) // 2
    im.alpha_composite(p1, (px, y0 + 76))
    im.alpha_composite(p2, (px + p1.width + odst, y0 + 76))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0 + 26, y0 + 132, x0 + szer - 26, y0 + wys - 18), 18, fill=(160, 196, 232))
    d.rounded_rectangle((x0 + 29, y0 + 135, x0 + szer - 29, y0 + wys - 21), 15, fill=(238, 246, 255))
    t = napis(skill.upper(), 24, (255, 208, 64), cien=False)
    im.alpha_composite(t, (x0 + (szer - t.width) // 2, y0 + 132))
    d = ImageDraw.Draw(im)
    f2 = font("Fredoka.ttf", 21)
    b = d.textbbox((0, 0), opis, font=f2)
    d.text((x0 + (szer - (b[2] - b[0])) // 2, y0 + 176), opis, font=f2, fill=(34, 44, 92))
    # plakietka NEW!: miękka, zaokrąglona, lekko obrócona
    n = Image.new("RGBA", (150, 74), (0, 0, 0, 0))
    dn = ImageDraw.Draw(n)
    dn.rounded_rectangle((0, 3, 149, 73), 34, fill=KONTUR)
    dn.rounded_rectangle((5, 5, 144, 66), 30, fill=(255, 92, 124))
    dn.rounded_rectangle((22, 9, 128, 24), 8, fill=(255, 150, 170))
    tn = napis("NEW!", 34, (255, 255, 255), cien=False)
    n.alpha_composite(tn, ((150 - tn.width) // 2, (74 - tn.height) // 2 - 2))
    n = n.rotate(12, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(n, (x0 + szer - 96, 0))
    return im


def mala_karta(pet, rzadkosc, szer=300):
    nazwa, _, _, premie = PETY[pet]
    szansa = SZANSE[rzadkosc][0]
    rz, kol, _ = RZADKOSC[rzadkosc]
    wys = 136
    im = Image.new("RGBA", (szer + 16, wys + 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 2, szer + 15, wys + 15), 26, fill=KONTUR)
    d.rounded_rectangle((5, 5, szer + 10, wys + 8), 22, fill=(150, 208, 250))
    d.rounded_rectangle((10, 10, szer + 5, wys + 3), 18, fill=(204, 232, 253))
    t = napis(nazwa.upper(), 30, (255, 255, 255))
    im.alpha_composite(t, ((im.width - t.width) // 2, 8))
    p = pigulka(rz + "  " + szansa, tuple(int(c * 0.92) for c in kol), 17)
    im.alpha_composite(p, ((im.width - p.width) // 2, 56))
    t = napis("  ".join(premie), 19, (255, 220, 90), cien=False)
    im.alpha_composite(t, ((im.width - t.width) // 2, 94))
    return im


def pasek(klikniec, puls):
    """Pasek wykluwania: 5 kliknięć gracza (tak działa jajko w grze) i zachęta TAP!."""
    w, h = 380, 34
    im = Image.new("RGBA", (w + 200, 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    t = napis("HATCHING…  %d / 5" % klikniec, 24, (255, 255, 255), cien=False)
    im.alpha_composite(t, ((w - t.width) // 2 + 4, 0))
    d = ImageDraw.Draw(im)
    y = 52
    d.rounded_rectangle((0, y - 3, w + 8, y + h + 7), 22, fill=KONTUR)
    d.rounded_rectangle((5, y + 2, w + 3, y + h), 16, fill=(40, 52, 110))
    for i in range(5):
        x0 = 9 + i * (w - 8) // 5
        x1 = x0 + (w - 8) // 5 - 6
        pelny = i < klikniec
        d.rounded_rectangle((x0, y + 6, x1, y + h - 4), 10, fill=(96, 236, 214) if pelny else (62, 78, 150))
        if pelny:
            d.rounded_rectangle((x0 + 6, y + 8, x1 - 6, y + 14), 4, fill=(190, 255, 244))
    tp = pigulka("TAP!", (255, 122, 60), 26)
    s = 1.0 + 0.22 * puls
    tp = tp.resize((int(tp.width * s), int(tp.height * s)), Image.LANCZOS).rotate(-8, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(tp, (w + 22, y - 12 - int(6 * puls)))
    return im


def winieta(rozmiar, kolor, moc):
    k = (rozmiar, kolor)
    if k not in _WINIETA:
        w, h = rozmiar
        m = Image.new("L", (w // 8, h // 8), 0)
        px = m.load()
        for y in range(m.height):
            for x in range(m.width):
                dx, dy = (x / m.width - 0.5) * 2, (y / m.height - 0.5) * 2
                r = math.sqrt(dx * dx * 0.85 + dy * dy)
                px[x, y] = int(255 * max(0.0, min(1.0, (r - 0.62) / 0.6)) ** 1.4)
        _WINIETA[k] = (m.resize(rozmiar, Image.BICUBIC), Image.new("RGBA", rozmiar, kolor + (255,)))
    maska, warstwa = _WINIETA[k]
    w2 = warstwa.copy()
    w2.putalpha(maska.point(lambda v: int(v * moc)))
    return w2


def kreski_ruchu(d, nr, ex, ey, jedn, moc):
    """Krótkie łuki po bokach jajka: drżenie (im dalszy etap, tym więcej i mocniej)."""
    if (nr // 2) % 2:
        return
    for strona in (-1, 1):
        for k in range(moc):
            rx, ry = (1.12 + 0.16 * k) * jedn, (1.5 + 0.12 * k) * jedn
            drg = 6 * math.sin(nr * 1.7 + k)
            a0 = (-52 + 26 * k + drg) if strona > 0 else (180 - (-52 + 26 * k + drg) - 26)
            d.arc((ex - rx, ey - ry, ex + rx, ey + ry), a0, a0 + 26, fill=(236, 252, 255, 230), width=5)


def przerob(uklad):
    kl = os.path.join(TU, "klatki", uklad)
    po = os.path.join(TU, "klatki", uklad + "_film")
    os.makedirs(po, exist_ok=True)
    for p in os.listdir(po):
        os.remove(os.path.join(po, p))
    with open(os.path.join(kl, "rzuty.json"), encoding="utf-8") as f:
        rz = json.load(f)
    jajka, et = rz["jajka"], rz["etapy"]
    TURKUS = ENERGIA[rz["biom"]]                     # barwa energii jajka, zanim zdradzi rzadkość
    jasna = tuple(int(c + (255 - c) * 0.3) for c in TURKUS)
    S2, S3, S4, kliki = et["S2"], et["S3"], et["S4"], et["kliki"]
    ODS, OPA, LAD, LOT = et["odslona"], et["opadanie"], et["ladowanie"], et["lot"]
    wiele = len(jajka) > 1
    karty = [mala_karta(j["pet"], j["rzadkosc"]) if wiele else karta(j["pet"], j["rzadkosc"]) for j in jajka]
    pierwszy, ostatni = min(j["wybuch"] for j in jajka), max(j["wybuch"] for j in jajka)
    naj = max(jajka, key=lambda j: RZADKOSC[j["rzadkosc"]][2])
    pliki = sorted(p for p in os.listdir(kl) if p.endswith(".png"))
    for p in pliki:
        nr = int(p[:4])
        im = bloom(Image.open(os.path.join(kl, p)).convert("RGB")).convert("RGBA")
        W, H = im.size
        dane = rz["klatki"][str(nr)]
        # winieta w barwie energii: turkus w etapach 2–3, od etapu 4 barwa najrzadszego peta
        if S2 <= nr < ostatni + OPA:
            kol_w = TURKUS if nr < S4 else RZADKOSC[naj["rzadkosc"]][1]
            moc = min(1.0, (nr - S2) / 30.0) * 0.45 * min(1.0, (ostatni + OPA - nr) / 10.0)
            moc *= 0.8 + 0.2 * math.sin(nr * 0.5)
            im.alpha_composite(winieta((W, H), kol_w, moc))
        d = ImageDraw.Draw(im)
        for i, j in enumerate(jajka):
            B = j["wybuch"]
            nazwa_rz, kol, ranga = RZADKOSC[j["rzadkosc"]]
            px, py, jedn, _ = dane["pety"][i]
            ex, ey, ej = dane["jajka"][i]
            px, py, ex, ey = px * W, py * H, ex * W, ey * H
            m = jedn * H                      # 1 metr sceny w pikselach przy pecie
            me = ej * H
            pet, szansa = PETY[j["pet"]], SZANSE[j["rzadkosc"]]
            if nr < B:
                kreski_ruchu(d, nr, ex, ey, me, 1 if nr < S2 else 2 if nr < S3 else 3)
            if not wiele:
                # hasła etapów po bokach jajka
                haslo(im, nr, "RUMBLE…", me * 0.36, (236, 250, 255), (ex - me * 2.3, ey - me * 0.9), 4, S2 - 2, 8)
                haslo(im, nr, "CRACK!", me * 0.5, jasna, (ex + me * 2.3, ey - me * 1.0), S2, S3 - 2, -9, TURKUS)
                haslo(im, nr, "IT'S GLOWING!", me * 0.44, (255, 255, 255), (ex - me * 2.5, ey - me * 0.6), S3, S4 - 2, 7, TURKUS)
                haslo(im, nr, ZAPOWIEDZ[ranga], me * (0.4 + 0.03 * ranga), kol if ranga >= 2 else (255, 255, 255),
                      (ex, ey - me * 2.05), S4, B - 1, -3, kol, 0.06 if ranga >= 2 else 0.0)
                if ranga >= 3:
                    haslo(im, nr, "ONLY %s CHANCE?!" % szansa[0], me * 0.3, (255, 255, 255), (ex - me * 2.5, ey + me * 0.5),
                          S4 + 10, B - 1, 6, kol)
            # BOOM! przy wybuchu
            if B <= nr <= B + 16:
                s = sprezyna((nr - B) / 5.0) * (1.0 + 0.5 * max(0.0, 1 - (nr - B) / 6.0))
                wklej(im, napis("BOOM!", me * (0.75 if wiele else 1.05), (255, 214, 64), (255, 150, 40)),
                      (ex + 6 * math.sin(nr * 2.1), ey - me * 0.2), s, min(1.0, (B + 16 - nr) / 5.0), -6)
            # WHO IS IT?! i znaki zapytania przy świecącej sylwetce
            if B + 9 <= nr < B + ODS:
                if not wiele:
                    haslo(im, nr, "WHO IS IT?!", m * 0.5, (255, 255, 255), (px, py - m * 1.75), B + 9, B + ODS - 1, 0, kol, 0.05)
                for strona, faza in ((-1, 0.0), (1, 1.6)):
                    q = napis("?", m * 0.6, kol, kol)
                    wklej(im, q, (px + strona * m * 1.35, py - m * 0.2 + 8 * math.sin(nr * 0.5 + faza)),
                          sprezyna((nr - B - 9 - 3 * (strona > 0)) / 6.0), min(1.0, (B + ODS - nr) / 3.0), 14 * strona)
            # odsłona: napis rzadkości nad petem (pulsuje u Epic i Legendary), pod nim prawdziwa szansa
            f0 = B + ODS + 2
            lot = j.get("lot", B + LOT)
            koniec_n = min(x.get("lot", 10 ** 6) for x in jajka) + 1 if wiele else B + LAD + 6
            if f0 <= nr <= koniec_n:
                puls = 1.0 + (0.04 if ranga >= 3 else 0.0) * abs(((nr - B) % 16) / 8.0 - 1)
                a = min(1.0, (koniec_n - nr) / 5.0)
                n = napis(nazwa_rz + ("!" if ranga >= 2 else ""), m * (0.5 if wiele else 0.66), kol, kol if ranga >= 2 else None)
                ny = max(py - m * (1.34 if wiele else 1.5), n.height * 0.5 + 6)
                wklej(im, n, (px, ny), sprezyna((nr - f0) / 8.0) * puls, a, -3)
                if nr >= f0 + 8 and not wiele:
                    tekst = (szansa[1] + "!  " + szansa[0] + " CHANCE") if ranga >= 2 else (szansa[0] + " CHANCE")
                    wklej(im, pigulka(tekst, (40, 52, 110), m * 0.19, jasny_tekst=False), (px, py + m * 1.2),
                          sprezyna((nr - f0 - 8) / 7.0), a)
            # triumf: NEW PET! i prawdziwe premie peta wyskakują po kolei
            if not wiele and B + ODS + 12 <= nr < B + OPA + 4:
                haslo(im, nr, "NEW PET!", m * 0.46, (255, 120, 150), (px - m * 2.5, py - m * 0.35), B + ODS + 12, B + OPA + 3, 9, (255, 120, 150))
                for k, premia in enumerate(pet[3]):
                    haslo(im, nr, premia, m * 0.4, (150, 255, 170), (px + m * 2.55, py - m * 0.55 + k * m * 0.55),
                          B + ODS + 18 + 8 * k, B + OPA + 3, -7, (90, 220, 120))
            # karta peta po lądowaniu (przy ×2 / ×3 małe karty pod każdym, po ostatnim lądowaniu)
            if wiele:
                t = (nr - ostatni - LAD - 2 - 4 * i) / 9.0
                if t > 0:
                    a = min(1.0, t * 2, (lot + 4 - nr) / 5.0)
                    wklej(im, karty[i], (ex, H - 86), 0.6 + 0.4 * sprezyna(t), a)
            else:
                t = (nr - B - LAD - 4) / 10.0
                if t > 0:
                    s = sprezyna(t)
                    a = min(1.0, t * 2, (B + LOT + 4 - nr) / 5.0)
                    wklej(im, karty[i], (W / 2 + 20, H * 0.205 + (1 - min(1.0, s)) * 60), 0.62 + 0.2 * s, a)
        if wiele:
            # wspólne hasła na górze i plakietka liczby jajek (premia z drzewka: podwójne / potrójne wyklucie)
            g = (W / 2, H * 0.12)
            haslo(im, nr, "%s HATCH  ×%d" % ("DOUBLE" if len(jajka) == 2 else "TRIPLE", len(jajka)), 46, (255, 232, 120), g, 3, S2 - 2, 0, (255, 170, 60))
            haslo(im, nr, "CRACK!", 54, jasna, g, S2, S3 - 2, -3, TURKUS)
            haslo(im, nr, "THEY'RE GLOWING!", 50, (255, 255, 255), g, S3, S4 - 2, 2, TURKUS)
            haslo(im, nr, "WHAT'S INSIDE?!", 50, (255, 255, 255), g, S4, pierwszy - 1, -2, RZADKOSC[naj["rzadkosc"]][1], 0.05)
        # pasek 5 kliknięć do pierwszego wybuchu
        if nr < pierwszy:
            n_k = sum(1 for k in kliki if nr >= k)
            puls = max([0.0] + [1 - (nr - k) / 6.0 for k in kliki if 0 <= nr - k < 6])
            pk = pasek(n_k, puls)
            im.alpha_composite(pk, (int(W / 2 - 194), H - 122))
        # błysk całego ekranu przy każdym wybuchu i przy odsłonie rzadkiego peta
        for j in jajka:
            for f0, moc in ((j["wybuch"], 0.85), (j["wybuch"] + ODS, 0.25 + 0.1 * RZADKOSC[j["rzadkosc"]][2])):
                if f0 <= nr < f0 + 7:
                    im.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * moc * (1 - (nr - f0) / 7.0)))))
        d = ImageDraw.Draw(im)
        d.text((14, 10), "podgląd z Blendera", font=font("Nunito.ttf", 16),
               fill=(230, 240, 250), stroke_width=2, stroke_fill=KONTUR)
        im.convert("RGB").save(os.path.join(po, p))
    ff = shutil.which("ffmpeg")
    if not ff:
        import imageio_ffmpeg
        ff = imageio_ffmpeg.get_ffmpeg_exe()
    os.makedirs(os.path.join(TU, "filmy"), exist_ok=True)
    wyj = os.path.join(TU, "filmy", uklad + ".mp4")
    subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", str(rz["fps"]), "-i", os.path.join(po, "%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", wyj], check=True)
    kadry = [(S2 * 2 // 3, "drży"), ((S2 * 2 + S3) // 3, "pęknięcia"), ((S3 * 2 + S4) // 3, "blask i promienie"), (pierwszy - 6, "wyładowania"),
             (pierwszy + 3, "wybuch"), (ostatni + 20, "kto to?"), (ostatni + ODS + 14, "odsłona"),
             (ostatni + OPA - 5, "triumf"), (ostatni + LAD + 22, "nowy pet"), (ostatni + LOT + 9, "leci do gracza")]
    w, h = 512, 288
    pl = Image.new("RGB", (w * 5, h * 2), "white")
    fo = font("Nunito.ttf", 18)
    for i, (k, opis) in enumerate(kadry):
        im = Image.open(os.path.join(po, "%04d.png" % min(k, rz["koniec"]))).convert("RGB").resize((w, h), Image.LANCZOS)
        d = ImageDraw.Draw(im)
        tekst = "%d. %s" % (i + 1, opis)
        d.rounded_rectangle((8, h - 36, 24 + d.textlength(tekst, font=fo), h - 8), 12, fill=KONTUR)
        d.text((16, h - 34), tekst, fill="white", font=fo)
        pl.paste(im, ((i % 5) * w, (i // 5) * h))
    pl.save(os.path.join(TU, "filmy", uklad + "_plansza.jpg"), quality=88)
    print("ok:", uklad, len(pliki), "klatek ->", wyj)


if __name__ == "__main__":
    for u in (sys.argv[1:] or WSZYSTKIE):
        przerob(u)
