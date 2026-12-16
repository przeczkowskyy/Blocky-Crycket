# -*- coding: utf-8 -*-
"""Składanie plansz (PIL) w układzie `swiat/pustynia_potwory/plansze.py` i pomiar kontrastu z trawą."""
import json
import os

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from swiat.pustynia_potwory.plansze import SZARY, TLO, TUSZ, f, karta, srodek

TU = os.path.dirname(os.path.abspath(__file__))
POD = os.path.join(TU, "podglad")
OPIS = {"lesny_slime": ("Forest Slime", "Leśny Slime", "3FA62F"), "muchomornik": ("Shroomling", "Muchomornik", "D8322A"), "cierniowy_wilk": ("Thorn Wolf", "Cierniowy Wilk", "5565B8"),
        "lesny_troll": ("Forest Troll", "Leśny Troll", "A06A3C"), "straznik_gaju": ("Grove Guardian", "Strażnik Gaju", "2C8B3C")}
PUSTYNIA = {"skarabeusz_kulacz": "Scarab Roller", "skorpion_cierniogon": "Thorntail Scorpion", "straznik_klepsydry": "Hourglass Guardian"}


def pigulka(d, cx, y, t, kol, r=22):
    fo = f(r)
    dl = d.textlength(t, font=fo)
    d.rounded_rectangle((cx - dl / 2 - 16, y, cx + dl / 2 + 16, y + r + 11), (r + 11) // 2, fill="#" + kol)
    d.text((cx - dl / 2, y), t, font=fo, fill="white")


def zrob(model, blender, TMP, LAS, SZCZYT, TRAFIENIE):
    uj = []
    for n in LAS:
        uj.append({"t": "rzad", "ids": ["stary:" + n, n], "plik": "pp_%s.png" % n, "wym": [1560, 646] if n == "straznik_gaju" else [1160, 740], "odstep": 1.0, "margines": 1.1})
        uj.append({"t": "portret", "ids": [n], "plik": "at_%s.png" % n, "kier": [0.62, 0.22, 1.0], "wym": [1020, 900] if n in LAS[:3] else [1542, 1040], "klip": "atak", "klatki": SZCZYT, "margines": 1.12})
    for n in TRAFIENIE:
        uj.append({"t": "portret", "ids": [n], "plik": "tr_%s.png" % n, "kier": [1.0, 0.08, 0.55], "wym": [400, 340], "klip": "atak", "klatki": TRAFIENIE, "margines": 1.1})
    uj.append({"t": "rzad", "ids": ["kot_mag"] + LAS, "plik": "r_las.png", "wym": [1560, 660], "odstep": 0.8})
    uj.append({"t": "rzad", "ids": list(PUSTYNIA), "plik": "r_pustynia.png", "wym": [1560, 560], "odstep": 3.2, "skala_z": "r_las.png"})
    if blender:                                                # None = samo składanie z gotowych renderów
        blender({"modele": {n: model(n) for n in ["stary:" + n for n in LAS] + LAS + ["kot_mag"] + list(PUSTYNIA)}, "ujecia": uj})
    L = json.load(open(os.path.join(TMP, "liczby.json")))

    def otw(n):
        return Image.open(os.path.join(TMP, n))

    def podpisy(S, plik, x, y, h, skala, t, r):
        d, op = ImageDraw.Draw(S), json.load(open(os.path.join(TMP, plik + ".json")))
        for n, s in t.items():
            srodek(d, x + (op[n][0] + op[n][2]) / 2 * skala, y + h + 8, s, f(r), TUSZ)

    # 1. przed i po
    S = Image.new("RGB", (1600, 2116), TLO)
    d = ImageDraw.Draw(S)
    d.text((24, 10), "Potwory Lasu — obecne i w stylu Candy (szkic)", font=f(42), fill=TUSZ)
    for i, n in enumerate(LAS):
        duzy = i == 4
        x, y = (20, 1342) if duzy else (20 + (i % 2) * 789, 84 + (i // 2) * 629)
        wys, sz = (646, 1560) if duzy else (492, 771)
        im = otw("pp_%s.png" % n)
        sk = sz / im.width
        karta(S, im, x, y, sz, wys)
        podpisy(S, "pp_%s.png" % n, x, y, wys, sk, {"stary:" + n: "OBECNY", n: "NOWY"}, 26)
        pigulka(ImageDraw.Draw(S), x + sz / 2, y + wys + 52, "%s · %s" % OPIS[n][:2], OPIS[n][2], 25)
    S = S.crop((0, 0, 1600, 2090))
    S.save(os.path.join(POD, "przed_po.jpg"), quality=90)
    # 2. rodzina
    S = Image.new("RGB", (1600, 1500), TLO)
    d = ImageDraw.Draw(S)
    d.text((24, 10), "Las i Pustynia — czy to jedna rodzina?", font=f(42), fill=TUSZ)
    d.text((24, 72), "Nowy Las, w jednej skali z graczem", font=f(26), fill=SZARY)
    karta(S, otw("r_las.png"), 20, 112, 1560, 660)
    podpisy(S, "r_las.png", 20, 112, 660, 1.0, dict({"kot_mag": "Gracz (kot)"}, **{n: OPIS[n][0] for n in LAS}), 22)
    d.text((24, 836), "Pustynia po poprawkach, ta sama skala", font=f(26), fill=SZARY)
    karta(S, otw("r_pustynia.png"), 20, 876, 1560, 560)
    podpisy(S, "r_pustynia.png", 20, 876, 560, 1.0, PUSTYNIA, 22)
    S.save(os.path.join(POD, "rodzina.jpg"), quality=90)
    # 3. atak
    S = Image.new("RGB", (1600, 1486), TLO)
    d = ImageDraw.Draw(S)
    d.text((24, 10), "Nowe modele na obecnych klipach — szczyt ataku", font=f(42), fill=TUSZ)
    for i, n in enumerate(LAS):
        x, y, a, b = (20 + i * 526, 76, 508, 448) if i < 3 else (20 + (i - 3) * 789, 872, 771, 520)
        karta(S, otw("at_%s.png" % n), x, y, a, b)
        srodek(d, x + a / 2, y + b + 6, OPIS[n][0], f(34))
        srodek(d, x + a / 2, y + b + 48, ("trafienie (kl. %d)" % SZCZYT[n]) if SZCZYT[n] == TRAFIENIE.get(n, SZCZYT[n]) else "zamach (kl. %d), niżej trafienie (kl. %d)" % (SZCZYT[n], TRAFIENIE[n]), f(22, False), SZARY)
        if n in TRAFIENIE:
            karta(S, otw("tr_%s.png" % n), x + a // 2 - 120, y + b + 84, 240, 204)
    S.save(os.path.join(POD, "atak.jpg"), quality=90)
    for n in LAS:
        print(n, "przed", L["stary:" + n], "po", L[n])


def _lab(p):
    q = []
    for v in p:
        v /= 255.0
        q.append(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4)
    x = (0.4124 * q[0] + 0.3576 * q[1] + 0.1805 * q[2]) / 0.9505
    y = 0.2126 * q[0] + 0.7152 * q[1] + 0.0722 * q[2]
    z = (0.0193 * q[0] + 0.1192 * q[1] + 0.9505 * q[2]) / 1.089
    g = [t ** (1 / 3.0) if t > 0.008856 else 7.787 * t + 16 / 116.0 for t in (x, y, z)]
    return 116 * g[1] - 16, 500 * (g[0] - g[1]), 200 * (g[1] - g[2])


def kontrast(TMP, ids):
    """Bez obrysu: jaka część brzegu sylwetki różni się od trawy wyraźnie (różnica barw ΔE76 > 25)."""
    for n in ids:
        for k in ("stary_" + n, n):
            im = Image.open(os.path.join(TMP, "k_%s_obraz.png" % k)).convert("RGB")
            m = Image.open(os.path.join(TMP, "k_%s_maska.png" % k)).getchannel("A").point(lambda v: 255 if v > 128 else 0)
            wn = ImageChops.subtract(m.filter(ImageFilter.MinFilter(3)), m.filter(ImageFilter.MinFilter(9)))
            tr = _lab(im.getpixel((4, 4)))
            px, mp, r = im.load(), wn.load(), []
            for y in range(im.height):
                for x in range(im.width):
                    if mp[x, y]:
                        q = _lab(px[x, y])
                        r.append(sum((q[i] - tr[i]) ** 2 for i in range(3)) ** 0.5)
            r.sort()
            print("KONTRAST %-22s mediana ΔE %.0f, wyraźny brzeg %.0f%%" % (k, r[len(r) // 2], 100.0 * sum(v > 25 for v in r) / len(r)))
