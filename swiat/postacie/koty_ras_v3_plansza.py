# -*- coding: utf-8 -*-
"""Plansza makiety kota rasy v3 (koty_ras_v3.py plansza <rasa>): dzisiejszy kot nad nowym w tych samych ujęciach, wzór,
nowy kot w zbrojach. Rendery bierze z CACHE (komenda `rendery`), wynik: wynik/koty_ras_v3/<rasa>_makieta.jpg."""
import json
import os

from PIL import Image, ImageDraw, ImageFont

from swiat.postacie import koty_ras_v3 as K

TLO, TUSZ, SZARY = (247, 243, 236), (38, 32, 44), (110, 104, 118)
K1, K2, M = 480, 610, 28                              # bok kafla, wysokość kafla ze zbroją i margines


def _czc(r, gruba=False):
    for n in (("segoeuib.ttf", "arialbd.ttf") if gruba else ("segoeui.ttf", "arial.ttf")):
        try:
            return ImageFont.truetype(n, r)
        except OSError:
            continue
    return ImageFont.load_default()


def _kafel(nazwa, w, h=None):
    h = h or w
    im = Image.open(os.path.join(K.CACHE, nazwa + ".png")).convert("RGB")
    b = im.width
    kh = int(b * h / w) if h <= w else b
    y0 = (b - kh) // 2
    return im.crop((0, y0, b, y0 + kh)).resize((w, h), Image.LANCZOS)


def _wzor(sciezka, w, h):
    im = Image.open(sciezka).convert("RGB")
    im.thumbnail((w, h), Image.LANCZOS)
    o = Image.new("RGB", (w, h), (255, 255, 255))
    o.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    return o


OPISY = {"las_zwiad4": "Zwiadowca: płaszcz i kaptur", "legenda_pancernik": "Wojownik: ciężka zbroja i hełm",
         "las_woj5": "Giermek: miecz i tarcza"}
UJ = {"34": "", "tyl34": ", tył", "cios": ", w ciosie"}


def _kontrola(rasa):
    """Zdania pod planszą: liczby z plików zapisanych przez komendy `zbroje` i `bronie`."""
    from swiat.postacie import zbroje_gladkie as Z
    zb, br = (json.load(open(os.path.join(K.WYNIK, "%s_%s.json" % (rasa, n)), encoding="utf-8")) for n in ("zbroje", "bronie"))
    Z._dolacz()
    prz = [w for w in zb.values() if w["przebicia"]]
    maks = max([p[2] for w in prz for p in w["przebicia"]] or [0])
    ruch = [w for w in zb.values() if w["ruch"]]
    return ["Kontrola przenikania",
            "Zbroje: sprawdzone %d z %d zestawów. W %d nic nie przebija, w %d (opaski na włosach) włosy wystają najwyżej o %s studa." % (
                len(zb), len(Z.ZESTAWY), len(zb) - len(prz), len(prz), ("%.2f" % maks).replace(".", ",")),
            "W ruchu i ciosach: %d zestawów nie gorzej niż dziś, w %d kot wchodzi w zbroję najwyżej o %s studa głębiej. Broń i tarcze: %d, gorzej niż dziś %d." % (
                len(zb) - len(ruch), len(ruch), ("%.2f" % max([r[0] for w in ruch for r in w["ruch"]] or [0])).replace(".", ","),
                len(br), sum(w["gorzej"] for w in br.values())),
            "Pozostałych %d zestawów (między innymi Pustynia i Góry) nie ma na tym komputerze, więc nie są jeszcze sprawdzone." % (
                len(Z.ZESTAWY) - len(zb))]


def plansza(rasa):
    stopka = _kontrola(rasa)
    W = 4 * K1 + 5 * M
    H = 130 + 2 * (K1 + 50) + 50 + 500 + 60 + 2 * (K2 + 46) + 30 + 40 * max(1, len(stopka))
    o = Image.new("RGB", (W, H), TLO)
    d = ImageDraw.Draw(o)
    d.text((M, 22), "%s: nowy model do zatwierdzenia" % K.RASY[rasa]["nazwa"].replace("Kot-", "Kot "), font=_czc(46, True), fill=TUSZ)
    d.text((M, 82), "Te same kości, animacje, chwyty i wymiary. Nic nie jest wgrane do gry.", font=_czc(26), fill=SZARY)
    y = 130
    for typ, podpis in (("stary", "DZIŚ W GRZE"), ("nowy", "NOWY")):
        for i, (kadr, op) in enumerate((("przod", "przód"), ("34", "3/4"), ("bok", "bok"), ("tyl", "tył"))):
            x = M + i * (K1 + M)
            o.paste(_kafel("%s_%s_%s" % (rasa, typ, kadr), K1), (x, y))
            d.text((x + 4, y + K1 + 4), "%s, %s" % (podpis, op), font=_czc(26, typ == "nowy"), fill=TUSZ if typ == "nowy" else SZARY)
        y += K1 + 50
    d.text((M, y + 2), "Wzór i zbliżenie twarzy", font=_czc(30, True), fill=TUSZ)
    y += 50
    w1 = 2 * K1 + M
    o.paste(_wzor(os.path.join(K.REPO, "assets", "raw", "RasyKoty", "obroty_podstawowe", "elf.jpg"), w1, 500), (M, y))
    o.paste(_kafel(rasa + "_nowy_twarz", K1, K1).resize((500, 500), Image.LANCZOS).crop((10, 0, 490, 500)), (M * 3 + 2 * K1, y))
    o.paste(_wzor(os.path.join(K.REPO, "assets", "raw", "RasyKoty", "kot_elf.png"), K1, 500), (M * 4 + 3 * K1, y))
    y += 500 + 14
    d.text((M, y), "Nowy kot w zbrojach z gry", font=_czc(30, True), fill=TUSZ)
    y += 46
    kaf = [(z, u) for z, uj in K.PRZYMIARKA for u in uj]
    w3 = (W - 4 * M) // 3
    for i, (z, u) in enumerate(kaf):
        kol, wr = i % 3, i // 3
        x = M + kol * (w3 + M)
        im = Image.open(os.path.join(K.CACHE, "%s_zb_%s_%s.png" % (rasa, z, u))).convert("RGB")
        b = im.width
        kh = int(b * K2 / w3)
        yo = int((b - kh) * 0.45)
        o.paste(im.crop((0, yo, b, yo + kh)).resize((w3, K2), Image.LANCZOS), (x, y + wr * (K2 + 46)))
        d.text((x + 4, y + wr * (K2 + 46) + K2 + 4), OPISY[z] + UJ[u], font=_czc(26), fill=TUSZ)
    y += 2 * (K2 + 46) + 6
    for i, t in enumerate(stopka):
        d.text((M, y + i * 38), t, font=_czc(26, i == 0), fill=TUSZ)
    os.makedirs(K.WYNIK, exist_ok=True)
    wyj = os.path.join(K.WYNIK, rasa + "_makieta.jpg")
    o.save(wyj, quality=90)
    print(wyj, o.size)
    return wyj
