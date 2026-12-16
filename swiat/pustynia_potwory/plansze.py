# -*- coding: utf-8 -*-
"""Składanie trzech plansz do akceptacji (PIL) z renderów Blendera."""
import glob
import json
import os
import subprocess

from PIL import Image, ImageDraw, ImageFont

TU = os.path.dirname(os.path.abspath(__file__))
POD = os.path.join(TU, "podglad")
TLO, TUSZ, SZARY = (255, 246, 228), (46, 27, 62), (122, 98, 128)
OPIS = {"skarabeusz_kulacz": ("Scarab Roller", "Warrior · lvl 45–51", "E2703F"), "piaskowir": ("Sandwhirl", "Mage · lvl 51–57", "8D5AD6"),
        "skorpion_cierniogon": ("Thorntail Scorpion", "Scout · lvl 57–63", "4F7A42"), "kamienny_sfinks": ("Sandstone Sphinx", "Rare · lvl 64", "2F7FD8"),
        "straznik_klepsydry": ("Hourglass Guardian", "Realm Guardian · lvl 65", "B5651D")}


def f(r, gruba=True):
    return ImageFont.truetype(r"C:\Windows\Fonts\segoeui%s.ttf" % ("b" if gruba else ""), r)


def srodek(d, x, y, t, fo, kol=TUSZ):
    d.text((x - d.textlength(t, font=fo) / 2, y), t, font=fo, fill=kol)


def karta(S, im, x, y, w, h, nazwa=None, rola=None, kol=None, dol=76):
    """Render w zaokrąglonej ramce i podpis pod nim."""
    im = im.convert("RGB").resize((w, h), Image.LANCZOS)
    m = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, 2 * w - 1, 2 * h - 1), 44, fill=255)
    S.paste(im, (x, y), m.resize((w, h), Image.LANCZOS))
    d = ImageDraw.Draw(S)
    if nazwa:
        srodek(d, x + w / 2, y + h + 6, nazwa, f(34))
        fo = f(23)
        dl = d.textlength(rola, font=fo)
        cx, cy = x + w / 2, y + h + 52
        d.rounded_rectangle((cx - dl / 2 - 16, cy, cx + dl / 2 + 16, cy + 34), 17, fill="#" + kol)
        d.text((cx - dl / 2, cy), rola, font=fo, fill="white")


def rzad(S, TMP, plik, y, podpisy, rozm=24):
    im = Image.open(os.path.join(TMP, plik)).convert("RGB")
    op = json.load(open(os.path.join(TMP, plik + ".json")))
    karta(S, im, (S.width - im.width) // 2, y, im.width, im.height)
    d, x0 = ImageDraw.Draw(S), (S.width - im.width) // 2
    for n, t in podpisy.items():
        a = op[n]
        for i, linia in enumerate(t.split("\n")):
            srodek(d, x0 + (a[0] + a[2]) / 2, y + im.height + 8 + i * (rozm + 5), linia, f(rozm, i == 0), TUSZ if i == 0 else SZARY)


def zrob(model, blender, TMP, NOWE):
    stare = ["muchomornik", "lesny_troll", "bulgotnik", "gebokwiat", "pancernik_ruin"]
    ids = NOWE + stare + ["kot_mag"]
    kier = (0.5, 0.2, 1.0)
    uj = [{"t": "portret", "ids": [n], "plik": "p_%s.png" % n, "kier": kier, "wym": [1020, 900] if i < 3 else [1542, 840], "margines": 1.1} for i, n in enumerate(NOWE)]
    uj.append({"t": "rzad", "ids": ["kot_mag"] + NOWE, "plik": "r_skala.png", "wym": [1560, 560], "odstep": 0.7})
    uj.append({"t": "rzad", "ids": NOWE, "plik": "r_nowe.png", "wym": [1560, 560], "odstep": 0.7})
    uj.append({"t": "rzad", "ids": ["muchomornik", "lesny_troll", "bulgotnik", "gebokwiat", "pancernik_ruin"], "plik": "r_stare.png", "wym": [1560, 520], "odstep": 0.9})
    uj.append({"t": "rzad", "ids": ["pancernik_ruin", "skarabeusz_kulacz", "gebokwiat", "piaskowir", "skorpion_cierniogon", "lesny_troll", "kamienny_sfinks"],
               "plik": "r_mix.png", "wym": [1560, 440], "odstep": 0.6})
    blender({"modele": {n: model(n) for n in ids}, "ujecia": uj})
    L = json.load(open(os.path.join(TMP, "liczby.json")))
    # 1. przeciwnicy
    S = Image.new("RGB", (1600, 1806), TLO)
    d = ImageDraw.Draw(S)
    d.text((24, 10), "Sunpan Dunes — pięciu przeciwników (szkic)", font=f(42), fill=TUSZ)
    w = 508
    for i, n in enumerate(NOWE[:3]):
        karta(S, Image.open(os.path.join(TMP, "p_%s.png" % n)), 20 + i * (w + 18), 76, w, 448, *OPIS[n])
    for i, n in enumerate(NOWE[3:]):
        karta(S, Image.open(os.path.join(TMP, "p_%s.png" % n)), 20 + i * 789, 636, 771, 420, *OPIS[n])
    d.text((24, 1156), "W jednej skali z graczem", font=f(28), fill=TUSZ)
    rzad(S, TMP, "r_skala.png", 1200, dict({"kot_mag": "Gracz (kot)"}, **{n: OPIS[n][0] for n in NOWE}), 22)
    S.save(os.path.join(POD, "przeciwnicy.jpg"), quality=90)
    # 2. porównanie
    S = Image.new("RGB", (1600, 1480), TLO)
    d = ImageDraw.Draw(S)
    d.text((24, 10), "Czy styl się zgadza? Stare i nowe potwory", font=f(42), fill=TUSZ)
    P = {"pancernik_ruin": "Pancernik Ruin\nDżungla", "gebokwiat": "Gębokwiat\nDżungla", "lesny_troll": "Leśny Troll\nLas", "muchomornik": "Muchomornik\nLas",
         "bulgotnik": "Bulgotnik\nBagno"}
    d.text((24, 72), "Obok siebie, w jednej skali", font=f(26), fill=SZARY)
    rzad(S, TMP, "r_mix.png", 112, dict({k: v for k, v in P.items() if k in ("pancernik_ruin", "gebokwiat", "lesny_troll")},
                                       **{n: OPIS[n][0].replace("Thorntail ", "").replace("Sandstone ", "") + "\nPustynia (nowy)" for n in NOWE[:4]}), 22)
    d.text((24, 630), "Stare: Las, Bagno, Dżungla", font=f(26), fill=SZARY)
    a = Image.open(os.path.join(TMP, "r_stare.png"))
    b = Image.open(os.path.join(TMP, "r_nowe.png"))
    karta(S, a.resize((1080, 360)), 260, 670, 1080, 360)
    d.text((24, 1046), "Nowe: Pustynia", font=f(26), fill=SZARY)
    karta(S, b.resize((1080, 388)), 260, 1080, 1080, 388)
    S.save(os.path.join(POD, "porownanie.jpg"), quality=90)
    for n in NOWE:
        print(n, L[n])


def poprawki(model, blender, TMP):
    """Runda 2: skorpion i Strażnik Klepsydry przed i po, niżej Strażnik Klepsydry obok Strażnika Gaju (wersja Candy)."""
    S2, K, G = "skorpion_cierniogon", "straznik_klepsydry", "straznik_gaju"
    uj = [{"t": "rzad", "ids": ["przed:" + S2, S2], "plik": "n_skorpion.png", "wym": [1560, 560], "odstep": 1.6, "margines": 1.1},
          {"t": "rzad", "ids": ["przed:" + K, K], "plik": "n_klepsydra.png", "wym": [1560, 760], "odstep": 1.8, "margines": 1.06},
          {"t": "rzad", "ids": ["kot_mag", K, G], "plik": "n_straznicy.png", "wym": [1560, 800], "odstep": 1.6, "margines": 1.06}]
    blender({"modele": {n: model(n) for n in ("przed:" + S2, S2, "przed:" + K, K, "kot_mag", G)}, "ujecia": uj})
    S = Image.new("RGB", (1600, 2490), TLO)
    d = ImageDraw.Draw(S)
    d.text((24, 10), "Pustynia — poprawki: skorpion i Strażnik Klepsydry", font=f(42), fill=TUSZ)
    d.text((24, 74), "Thorntail Scorpion: spokojniejsze kolory, ta sama bryła", font=f(26), fill=SZARY)
    rzad(S, TMP, "n_skorpion.png", 116, {"przed:" + S2: "PRZED", S2: "PO"}, 28)
    d.text((24, 734), "Hourglass Guardian: zbudowany od nowa", font=f(26), fill=SZARY)
    rzad(S, TMP, "n_klepsydra.png", 776, {"przed:" + K: "PRZED", K: "PO"}, 28)
    d.text((24, 1596), "Dwaj strażnicy krain w jednej skali", font=f(26), fill=SZARY)
    rzad(S, TMP, "n_straznicy.png", 1638, {"kot_mag": "Gracz (kot)", K: "Hourglass Guardian", G: "Grove Guardian"}, 28)
    S.save(os.path.join(POD, "poprawki.jpg"), quality=90)


def jajka(TMP):
    exe = sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender *\blender.exe"))[-1]
    r = subprocess.run([exe, "-b", "--factory-startup", "--python-exit-code", "1", "--python", os.path.join(TU, "jajko_blender.py"), "--", TMP], capture_output=True, timeout=900)
    if r.returncode:
        print((r.stdout + r.stderr).decode("utf-8", "replace")[-3000:])
        raise SystemExit(1)
    S = Image.new("RGB", (1600, 1180), TLO)
    d = ImageDraw.Draw(S)
    d.text((24, 10), "Desert Egg — dwa warianty zdobienia (szkic)", font=f(42), fill=TUSZ)
    for i, (b, t, o) in enumerate((("a", "A  Dune Layers", "warstwy wydm, polewa, słońce"), ("b", "B  Pyramid Tiles", "piramidki z turkusową fugą"))):
        x = 20 + i * 790
        for j, k in enumerate(("przod", "34")):
            karta(S, Image.open(os.path.join(TMP, "j_pustynia_%s_%s.png" % (b, k))).crop((90, 0, 690, 700)), x + j * 388, 80, 380, 444)
            srodek(d, x + j * 388 + 190, 528, ("przód", "3/4")[j], f(22, False), SZARY)
        srodek(d, x + 384, 560, t, f(36))
        srodek(d, x + 384, 606, o, f(24, False), SZARY)
        if b == "a":
            d.rounded_rectangle((x + 10, 568, x + 150, 606), 19, fill=(31, 163, 119))
            srodek(d, x + 80, 570, "polecam", f(24), "white")
    d.text((24, 664), "Obok jajek, które już są w grze", font=f(28), fill=TUSZ)
    im = Image.open(os.path.join(TMP, "j_rzad.png"))
    karta(S, im, 20, 712, 1560, 400)
    for i, t in enumerate(("Las", "Bagno", "Dżungla", "Pustynia A", "Pustynia B")):
        srodek(d, 20 + 1560 * (0.5 + (i - 2) * 0.2025), 1120, t, f(28))
    S.save(os.path.join(POD, "jajko.jpg"), quality=90)
