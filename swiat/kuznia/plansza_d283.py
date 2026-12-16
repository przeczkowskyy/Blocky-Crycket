#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Plansza PNG dla Karola: tabela „składnik → przedmiot” (D-283), stałe szanse i wyniki symulacji.

    python -B swiat/kuznia/plansza_d283.py wyniki.json plansza.png   # wyniki.json z symulacja_d283.py --json
"""
import json
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
if TU not in sys.path:
    sys.path.insert(0, TU)
import dane as DN  # noqa: E402
import logika_kuzni as LK  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

FONT = "C:/Windows/Fonts/arial.ttf"
FONT_B = "C:/Windows/Fonts/arialbd.ttf"
KOLOR_KRAINY = {"las": (96, 200, 96), "bagno": (150, 120, 220), "dzungla": (255, 160, 70)}
KOLOR_RZ = {"common": (184, 194, 204), "rare": (79, 179, 255), "epic": (194, 123, 255), "legendary": (255, 194, 61),
            "unique": (255, 90, 78)}
NAZWA_KRAINY = {"las": "LAS", "bagno": "BAGNO", "dzungla": "DŻUNGLA"}
KOLUMNY = [("wojownik", "Weapon", "Wojownik: broń"), ("wojownik", "OffHand", "Wojownik: tarcza"),
           ("mag", "Weapon", "Mag: broń"), ("zwiadowca", "Weapon", "Zwiadowca: broń"), ("wojownik", "Helmet", "Zbroja (np. hełm)")]


def f(rozm, gruby=False):
    return ImageFont.truetype(FONT_B if gruby else FONT, rozm)


def krotka(D, pid):
    n = D["przedmioty"][pid]["nazwa"]
    return n if len(n) <= 20 else n[:19] + "…"


def komorka(D, klasa, slot, kraina, pozycja, rzadkosc):
    p = LK.pula(D, klasa, slot, kraina)
    if not p:
        return None
    c = LK.cel_w_puli(D, p, rzadkosc, pozycja, 4, 99)   # bez granicy poziomu: co wskazuje sam składnik
    sz = c["drabina"][c["szczebel"] - 1]
    P = D["przedmioty"][sz[0]]
    tekst = ("%d setów " % len(sz) if len(sz) > 1 else "") + ("" if len(sz) > 1 else krotka(D, sz[0]))
    return "L%d %s" % (P["poziom"], tekst.strip()), "%d/%d" % (c["szczebel"], len(c["drabina"])), P["stopien"]


def main(argv):
    D = DN.podstawa()
    W = json.load(open(argv[0], encoding="utf-8"))
    szer, wys = 1900, 1560
    img = Image.new("RGB", (szer, wys), (18, 30, 56))
    d = ImageDraw.Draw(img)
    d.text((40, 24), "Kuźnia D-283 — składnik wybiera przedmiot, szanse rzadkości stałe", font=f(44, True), fill=(255, 255, 255))
    d.text((40, 80), "Liczby robocze (D-283 15.12, sety Rare i poziomy zbroi D-285 16.12) — łatwo zmienić w swiat/kuznia/ustawienia.json",
           font=f(24), fill=(170, 190, 220))
    # stałe szanse
    x = 40
    d.text((x, 124), "STAŁE SZANSE (każde wykucie)", font=f(28, True), fill=(255, 255, 255))
    x = 500
    for r in D["rzadkosci"]["kolejnosc"]:
        t = "%s %s%%" % (D["rzadkosci"][r]["nazwa"].upper(), ("%g" % D["szanse"]["stale"][r]).replace(".", ","))
        if r == "unique":
            t += " (przedmiot ???)"
        w = d.textlength(t, font=f(28, True)) + 30
        d.rounded_rectangle((x, 118, x + w, 162), 20, fill=KOLOR_RZ[r])
        d.text((x + 15, 124), t, font=f(28, True), fill=(20, 24, 40))
        x += w + 14
    WY = D["drabina"]["wyzej"]
    d.text((40, 180), "Ochrona bez zmian: 1. wykucie zawsze Rare, Epic najpóźniej po 10 wykuciach bez Epica.  Drzewko gracza: "
           "punkt zaczepienia (dziś +0).", font=f(24), fill=(210, 220, 240))
    d.text((40, 214), "Więcej sztuk = szansa na NASTĘPNY przedmiot w puli: 4 szt. 0%% · 8 szt. %d%% · 12 szt. %d%% · 16 szt. %d%% "
           "(liczą się też słabe składniki i te z niższej krainy)" % (LK.szansa_wyzej(D, 8), LK.szansa_wyzej(D, 12),
                                                                  LK.szansa_wyzej(D, 16)), font=f(24), fill=(140, 240, 110))
    d.text((40, 248), "Najlepszy składnik wsadu wskazuje krainę i przedmiot. Poziom gracza = górna granica (przedmiot powyżej "
           "jego poziomu nie wypada — wtedy najlepszy, który założy).", font=f(24), fill=(210, 220, 240))
    # tabela
    y0, wiersz = 296, 46
    kol_x = [40, 400, 720, 1010, 1300, 1590]
    d.rectangle((40, y0, szer - 40, y0 + wiersz), fill=(36, 58, 100))
    d.text((52, y0 + 9), "Składnik (pozycja)", font=f(24, True), fill=(255, 255, 255))
    for i, (_k, _s, nazwa) in enumerate(KOLUMNY):
        d.text((kol_x[i + 1] + 8, y0 + 9), nazwa, font=f(24, True), fill=(255, 255, 255))
    y = y0 + wiersz
    for k in D["kolejnoscKrain"]:
        for S in [s for s in D["skladniki"] if s["kraina"] == k]:
            tlo = (26, 42, 76) if S["pozycja"] % 2 else (30, 48, 86)
            d.rectangle((40, y, szer - 40, y + wiersz), fill=tlo)
            d.rectangle((40, y, 50, y + wiersz), fill=KOLOR_KRAINY[k])
            ranga = {"zwykly": "", "rzadki": " (rzadki)", "straznik": " (Strażnik)"}[S["ranga"]]
            d.text((60, y + 10), "%s %d. %s%s" % (NAZWA_KRAINY[k][:3], S["pozycja"], S["nazwa"], ranga), font=f(19), fill=(255, 255, 255))
            for i, (kl, sl, _n) in enumerate(KOLUMNY):
                c = komorka(D, kl, sl, k, S["pozycja"], "common")
                if c is None:
                    continue
                t, sz, _st = c
                d.text((kol_x[i + 1] + 8, y + 4), t, font=f(20), fill=(235, 240, 250))
                # pod nazwą: szczebel, a dalej co dałby rzut Rare (D-285: grupa setów Rare) i rzut Epic
                x, czc = kol_x[i + 1] + 8, f(14)
                koniec = (kol_x[i + 2] if i + 2 < len(kol_x) else szer - 40) - 6
                d.text((x, y + 26), sz, font=czc, fill=(150, 175, 215))
                x += d.textlength(sz, font=czc)
                for rz, lit, kolor in (("rare", "R", KOLOR_RZ["rare"]), ("epic", "E", (205, 160, 255))):
                    e = komorka(D, kl, sl, k, S["pozycja"], rz)
                    if e and e[0] != t:
                        s = " · %s: %s" % (lit, e[0])
                        while len(s) > 8 and x + d.textlength(s, font=czc) > koniec:
                            s = s[:-2] + "…"
                        d.text((x, y + 26), s, font=czc, fill=kolor)
                        x += d.textlength(s, font=czc)
            y += wiersz
    # wyniki symulacji
    y += 18
    d.text((40, y), "SYMULACJA (2000 przejść, 3 krainy × 250 walk, mieszanka 85/12/3, Wojownik; bez ekonomii Rybek):",
           font=f(26, True), fill=(255, 255, 255))
    y += 40
    naglowki = ["Sposób wsadu", "wykuć/grę", "1. Epic (walka)", "1. Legendary (walka med / p90)", "Legendary/grę",
                "Unique: rzut / przedmiot", "Najwyższy przedmiot puli*"]
    kx = [40, 360, 520, 730, 1110, 1290, 1600]
    for i, h in enumerate(naglowki):
        d.text((kx[i], y), h, font=f(20, True), fill=(170, 190, 220))
    y += 30
    nazwy = {"caly": "cały zapas (8–16 szt.)", "po_jednej": "1 najlepsza + 7 słabych", "minimum": "zawsze 4 sztuki"}
    for pol, w in W["polityki"].items():
        p = w["pierwsze"]
        kol = [nazwy.get(pol, pol), "%.0f" % w["wykuc_srednio"], "%g" % p["epic"]["walka_mediana"],
               "%g / %g" % (p["legendary"]["walka_mediana"], p["legendary"]["walka_p90"]), "%.1f" % w["legendary_srednio"],
               "%.0f%% / %.0f%%" % (w["unique_choc_raz"], w["prawdziwy_unique_choc_raz"]),
               "Bagno %.0f%% · Dżungla %.0f%%" % (w["gorny"]["bagno"], w["gorny"]["dzungla"])]
        for i, t in enumerate(kol):
            d.text((kx[i], y), t, font=f(22), fill=(255, 255, 255))
        y += 32
    y += 8
    d.text((40, y), "Dziś (szczęście ze składników): 1. Legendary po ok. 383 walkach (mediana). Wariant (g) z pytania 224: ok. 92. "
           "D-283 z tabelą powyżej: ok. 92 (p90 ok. 300).", font=f(22), fill=(255, 194, 61))
    y += 32
    d.text((40, y), "* udział wykuć Common/Rare broni Bagna i Dżungli, które trafiły w najlepszy zwykły przedmiot puli. Zbroje Bagna i "
           "Dżungli: poziom setu = poziom broni o tej samej nazwie (D-285). R = rzut Rare, E = rzut Epic.", font=f(19), fill=(150, 175, 215))
    y += 26
    d.text((40, y), "Rzut Legendary dał przedmiot legendarny w ok. 40% (reszta: przedmiot drabiny w rzadkości Legendary — Las nie ma "
           "legend, Bagno L20, Dżungla L30); Unique L30 tylko od 30. poziomu.", font=f(19), fill=(150, 175, 215))
    img = img.crop((0, 0, szer, min(wys, y + 44)))
    img.save(argv[1])
    print("zapisano", argv[1], img.size)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
