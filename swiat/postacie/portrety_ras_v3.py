#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Portrety siedmiu ras z nowych modeli v3 (Paweł 24.12.2026: „tak zrob”), bez generacji obrazów.

    python -B swiat/postacie/portrety_ras_v3.py glowy    # Blender: głowy na przezroczystym tle (CACHE/portret_<rasa>.png)
    python -B swiat/postacie/portrety_ras_v3.py zloz     # tło z kodu + głowa → assets/processed/RacePortraits/Portrait<Id>_v3.png
    python -B swiat/postacie/portrety_ras_v3.py ikony    # okrągłe ikony → assets/processed/RaceSelect/Race<Id>_v3.png

Ikony (Paweł 24.12.2026: „tak”): Shared.RaceIcons — wybór rasy i pionek Mistrza Gier, `tools/raceselect_assets.py --tylko-luau`.
W grze: Shared.RacePortraits.Glowa (HUD, ekwipunek, drzewko, walka). Potem manifest, wgranie i
`tools/raceportraits_assets.py --tylko-luau`.
"""
import math
import os
import random
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path[:0] = [REPO, TU]
sys.dont_write_bytecode = True
ID = {"czlowiek": "Human", "polbog": "Demigod", "elf": "Elf", "goblin": "Goblin", "mroczny_elf": "DarkElf", "ork": "Orc",
      "demon": "Demon"}
WYJ = os.path.join(REPO, "assets", "processed", "RacePortraits")
KIERUNEK = (-0.45, 0.10, 1.0)                                # twarz w prawo, jak na dotychczasowych portretach
B = 1024                                                     # praca w 1024, zapis 512
# kadr: nad najwyższym punktem (uszy, rogi, kita, aureola) zostaje ZAPAS boku, dół tuż pod brodą z kołnierzem (DOL)
ZAPAS, DOL = 0.035, 0.915


def glowy(*tylko):
    from swiat.postacie import bronie_gladkie as BG
    from swiat.postacie import koty_ras_v3 as K
    from swiat.postacie import koty_ras_v3_rasy as R
    os.makedirs(K.CACHE, exist_ok=True)
    rasy, tmp = [], None
    # goblin drugi raz szerzej: w kadrze portretu końce uszu wychodzą poza obraz, a ikona potrzebuje całych
    for plik, rasa, zasieg in [(r, r, 1.5) for r in ID] + [("goblin_szeroki", "goblin", 1.85)]:
        if tylko and plik not in tylko:
            continue
        if rasa != "elf":
            R.zaladuj(rasa)
        tmp, png, cialo = K._dane_ciala(rasa)
        p, pak = K._pakiet(rasa, tmp, nowy=True)
        rasy.append({"zasieg": zasieg, "cialo": cialo, "tekstura": png, "kot": {
            "nowy": True, "tmp": tmp, "klip": "idle", "klatka": 0, "kierunek": KIERUNEK, "rozmiar": 1400, "zbroje": [],
            "wyj": os.path.join(K.CACHE, "portret_%s.png" % plik), "plik_pakietu": pak, "id_modelu": p.id}})
    stary, BG.SKRYPT_BLENDERA = BG.SKRYPT_BLENDERA, os.path.join(TU, "portrety_ras_v3_blender.py")
    try:
        BG.blender({"wyj": K.CACHE, "tmp": tmp, "rasy": rasy}, tmp)
    finally:
        BG.SKRYPT_BLENDERA = stary


# ------------------------------------------------------------------------------------------------ tła (motywy starych portretów)
def _hex(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _pion(gora, dol):
    import numpy as np
    from PIL import Image
    t = np.linspace(0, 1, B)[:, None, None]
    a = np.array(_hex(gora))[None, None] * (1 - t) + np.array(_hex(dol))[None, None] * t
    return Image.fromarray(np.broadcast_to(a, (B, B, 3)).astype("uint8")).convert("RGBA")


def _warstwa(im, rysuj, rozmycie=0):
    from PIL import Image, ImageDraw, ImageFilter
    w = Image.new("RGBA", im.size, (0, 0, 0, 0))
    rysuj(ImageDraw.Draw(w))
    im.alpha_composite(w.filter(ImageFilter.GaussianBlur(rozmycie)) if rozmycie else w)


def _kolo(d, x, y, r, k, a=255):
    d.ellipse((x - r, y - r, x + r, y + r), fill=_hex(k) + (a,))


def _gwiazda(d, x, y, r, k, a=255):
    p = [(x + (r if i % 2 == 0 else r * 0.24) * math.sin(i * math.pi / 4),
          y - (r if i % 2 == 0 else r * 0.24) * math.cos(i * math.pi / 4)) for i in range(8)]
    d.polygon(p, fill=_hex(k) + (a,))


def _chmury(im, kolor, cien, y0):
    def rys(d):
        for sx in (0.02, 0.98):
            for dx, dy, r in ((0, 0, 150), (110, 40, 120), (-110, 40, 120), (190, 95, 95), (-190, 95, 95)):
                _kolo(d, sx * B + dx, y0 + dy + 14, r, cien)
        for sx in (0.02, 0.98):
            for dx, dy, r in ((0, 0, 150), (110, 40, 120), (-110, 40, 120), (190, 95, 95), (-190, 95, 95)):
                _kolo(d, sx * B + dx, y0 + dy, r - 6, kolor)
    _warstwa(im, rys, 2)


def tlo(rasa):
    los = random.Random(rasa)
    if rasa == "czlowiek":
        im = _pion("3E9BE8", "A9DDFB")
        _chmury(im, "FFFFFF", "CBE6F8", 640)
        _warstwa(im, lambda d: [_kolo(d, 130 + x, 190 + y, r, "FFFFFF", 210) for x, y, r in ((0, 0, 48), (56, 14, 38), (-54, 16, 36))], 3)
    elif rasa == "polbog":
        im = _pion("F7A81E", "FFE58A")

        def promienie(d):
            for i in range(18):
                a, b = math.radians(i * 20), math.radians(i * 20 + 10)
                d.polygon([(B / 2, 430), (B / 2 + 1500 * math.cos(a), 430 + 1500 * math.sin(a)),
                           (B / 2 + 1500 * math.cos(b), 430 + 1500 * math.sin(b))], fill=(255, 246, 190, 120))
        _warstwa(im, promienie, 5)
        _warstwa(im, lambda d: _kolo(d, B / 2, 400, 330, "FFFBE0", 120), 90)
        _chmury(im, "FFFDF2", "F6D994", 760)
    elif rasa == "elf":
        im = _pion("8CCB52", "2F7A3C")
        _warstwa(im, lambda d: d.polygon([(520, -40), (900, -40), (420, B), (-60, B)], fill=(240, 255, 170, 90)), 40)

        def liscie(d):
            for _ in range(46):
                strona = los.choice((0.10, 0.90))
                x, y = strona * B + los.uniform(-130, 130), los.uniform(0, B)
                r, a = los.uniform(40, 82), los.uniform(0, math.pi)
                q = [(x + r * math.cos(t) * math.cos(a) - 0.42 * r * math.sin(t) * abs(math.sin(t)) * math.sin(a),
                      y + r * math.cos(t) * math.sin(a) + 0.42 * r * math.sin(t) * abs(math.sin(t)) * math.cos(a))
                     for t in [i * math.pi / 12 for i in range(24)]]
                d.polygon(q, fill=_hex(los.choice(("2C6E35", "3C8A3F", "57A845", "256030"))) + (235,))
        _warstwa(im, liscie, 3)
    elif rasa == "goblin":
        im = _pion("7A3410", "F29A2B")

        def jaskinia(d):
            for x, w, h in ((60, 120, 330), (250, 90, 170), (420, 100, 120), (640, 100, 140), (800, 100, 210), (970, 130, 360)):
                d.polygon([(x - w, -10), (x + w, -10), (x, h)], fill=_hex("54210C") + (255,))
        _warstwa(im, jaskinia, 3)

        def monety(d):
            for i in range(90):
                x = los.uniform(0, B)
                y = 830 - 190 * abs(x / B - 0.5) * 2 + los.uniform(0, 330)
                d.ellipse((x - 44, y - 26, x + 44, y + 30), fill=_hex("A85A10") + (255,))
                d.ellipse((x - 44, y - 32, x + 44, y + 22), fill=_hex("FFC933") + (255,))
                d.ellipse((x - 26, y - 21, x + 26, y + 11), fill=_hex("FFE27A") + (255,))
        _warstwa(im, monety, 1)
        _warstwa(im, lambda d: [_gwiazda(d, x, y, r, "FFF6C4") for x, y, r in ((110, 560, 60), (915, 590, 52), (960, 470, 30))], 1)
    elif rasa == "mroczny_elf":
        im = _pion("2A1258", "8B3FC4")
        _warstwa(im, lambda d: _kolo(d, B / 2, 470, 380, "C67BFF", 95), 110)
        _warstwa(im, lambda d: [_gwiazda(d, los.uniform(0, B), los.uniform(0, 860), los.uniform(12, 34), "F3E3FF", 240)
                                for _ in range(30)], 1)
    elif rasa == "ork":
        im = _pion("F0C998", "C98457")

        def skaly(d):
            for x0, kier in ((0, 1), (B, -1)):
                for i, (w, k) in enumerate(((330, "B9714A"), (235, "9A5636"), (140, "7D4229"))):
                    p = [(x0, -10)]
                    for y in range(-10, B + 60, 130):
                        p.append((x0 + kier * (w + los.uniform(-34, 34)), y))
                    d.polygon(p + [(x0, B + 60)], fill=_hex(k) + (255,))
        _warstwa(im, skaly, 2)
        _warstwa(im, lambda d: [_kolo(d, x * B, 1010, 150, "E9BF93", 150) for x in (0.02, 0.2, 0.8, 0.98)], 34)
    else:
        im = _pion("3A0A18", "E2461B")

        def ogien(d):
            for k, h, n in (("C22A14", 430, 9), ("F2701D", 320, 10), ("FFC23A", 200, 11)):
                for i in range(n):
                    x = (i + 0.5) / n * B
                    hh = h * (0.55 + 0.75 * abs(x / B - 0.5) * 2) * los.uniform(0.8, 1.15)
                    w = B / n * 0.85
                    p = [(x - w, B + 10)] + [(x + w * math.sin(t * 5 + i) * 0.35 * t - w * (1 - t) ** 0.7, B - hh * t) for t in
                                             [j / 10 for j in range(11)]]
                    p += [(x + w * math.sin(t * 5 + i) * 0.35 * t + w * (1 - t) ** 0.7, B - hh * t) for t in
                          [j / 10 for j in range(10, -1, -1)]] + [(x + w, B + 10)]
                    d.polygon(p, fill=_hex(k) + (255,))
        _warstwa(im, ogien, 4)
        _warstwa(im, lambda d: [_kolo(d, los.uniform(0, B), los.uniform(60, 760), los.uniform(5, 13), "FFB347", 235) for _ in range(34)], 1)
    return im


def zloz():
    from PIL import Image, ImageFilter
    from swiat.postacie import koty_ras_v3 as K
    os.makedirs(WYJ, exist_ok=True)
    gotowe = []
    for rasa, i in ID.items():
        g = Image.open(os.path.join(K.CACHE, "portret_%s.png" % rasa)).convert("RGBA")
        gora = g.getchannel("A").getbbox()[1]
        l, _g, p, _d = g.crop((0, 0, g.width, round(0.62 * g.width))).getchannel("A").getbbox()     # bez rękawów
        b = max(0.78 * g.width, (DOL * g.width - gora) / (1 - ZAPAS), min((p - l) * 1.02, 1.0 * g.width))
        x, y = (l + p - b) / 2, DOL * g.width - b
        g = g.crop((round(x), round(y), round(x + b), round(y + b))).resize((B, B), Image.LANCZOS)
        im = tlo(rasa)
        a = g.getchannel("A")
        for r, kol, sila in ((26, (255, 255, 255), 0.55), (0, (18, 14, 24), 1.0)):   # jasna poświata i ciemny kontur sylwetki
            m = a.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(r or 1.2)).point(lambda v, s=sila: int(v * s))
            im.paste(Image.new("RGBA", im.size, kol + (255,)), (0, 0), m)
        im.alpha_composite(g)
        im = im.convert("RGB").resize((512, 512), Image.LANCZOS)
        im.save(os.path.join(WYJ, "Portrait%s_v3.png" % i), optimize=True)
        gotowe.append((i, im))
    # podgląd: nowe nad starymi, u góry w rozmiarze z gry
    pl = Image.new("RGB", (7 * 260, 2 * 260 + 96), (46, 110, 190))
    for n, (i, im) in enumerate(gotowe):
        s = Image.open(os.path.join(WYJ, "Portrait%s_v2.png" % i)).convert("RGB")
        pl.paste(im.resize((72, 72), Image.LANCZOS), (n * 260 + 50, 12))
        pl.paste(s.resize((72, 72), Image.LANCZOS), (n * 260 + 138, 12))
        pl.paste(im.resize((250, 250), Image.LANCZOS), (n * 260 + 5, 96))
        pl.paste(s.resize((250, 250), Image.LANCZOS), (n * 260 + 5, 356))
    pl.save(os.path.join(K.WYNIK, "portrety_v3.jpg"), quality=88)


# ------------------------------------------------------------------------------------------------ okrągłe ikony ras
IKONY = os.path.join(REPO, "assets", "processed", "RaceSelect")
KOLO = {"czlowiek": ("5FB2F2", "1F5FB5"), "polbog": ("FFF3C9", "D9A441"), "elf": ("7CCB6A", "24733A"), "goblin": ("FFA23C", "C9470F"),
        "mroczny_elf": ("B777E8", "4E1F87"), "ork": ("C9B98A", "6F5A34"), "demon": ("F2603F", "8E1220")}
R_OBRYSU = 0.400                                             # odtąd na zewnątrz bierzemy pierścień z ciemnym obrysem z obecnych ikon
R_OKNA = 0.41                                                # promień wnętrza pierścienia; tyle widać na wyborze rasy (1 / 1,22 / 2)


def _okrag(pkt):
    """Najmniejszy okrąg na punktach (Badoiu–Clarkson)."""
    import numpy as np
    c = (pkt.min(0) + pkt.max(0)) / 2
    for i in range(1, 4000):
        c = c + (pkt[np.argmax(((pkt - c) ** 2).sum(1))] - c) / (i + 1)
    return c, float(np.sqrt(((pkt - c) ** 2).sum(1).max()))


def ikony():
    import numpy as np
    from PIL import Image
    from swiat.postacie import koty_ras_v3 as K
    yy, xx = np.mgrid[0:B, 0:B] / B + 0.5 / B - 0.5
    rr = np.hypot(xx, yy)

    def maska(r):                                            # koło o promieniu r z miękką krawędzią
        return Image.fromarray((np.clip((r - rr) * B / 2 + 0.5, 0, 1) * 255).astype("uint8"))
    wzor = Image.open(os.path.join(IKONY, "RaceHuman_v2.png")).convert("RGBA").resize((B, B), Image.LANCZOS)
    pierscien = Image.fromarray(np.dstack([np.asarray(wzor)[..., :3], np.minimum(np.asarray(wzor)[..., 3], 255 - np.asarray(maska(R_OBRYSU)))]))
    gotowe = []
    for rasa, i in ID.items():
        g = Image.open(os.path.join(K.CACHE, "portret_%s.png" % ("goblin_szeroki" if rasa == "goblin" else rasa))).convert("RGBA")
        # wąsy nie decydują o wielkości: liczą się rzędy i kolumny z grubszą bryłą
        gr = np.asarray(g.getchannel("A").resize((140, 140), Image.BOX))[:112] > 190
        y, x = np.nonzero(gr)
        c, r = _okrag(np.stack([(x + 0.5) / 140, (y + 0.5) / 140], 1))
        r += 0.004
        sk = (R_OKNA - 0.018) / r                            # ułamek ikony na ułamek rendera
        bok = round(sk * B)
        gl = Image.new("RGBA", (B, B), (0, 0, 0, 0))
        gl.alpha_composite(g.resize((bok, bok), Image.LANCZOS).crop((max(0, round(c[0] * bok - B / 2)), max(0, round(c[1] * bok - B / 2)), bok, bok)).crop((0, 0, B, B)),
                           (max(0, round(B / 2 - c[0] * bok)), max(0, round(B / 2 - c[1] * bok))))
        jas, cie = (np.array(_hex(h), float) for h in KOLO[rasa])
        t = np.clip(np.hypot(xx, yy + 0.10) / 0.52, 0, 1)[..., None] ** 1.3
        tl = Image.fromarray((jas * (1 - t) + cie * t).astype("uint8")).convert("RGBA")
        tl.alpha_composite(gl)
        im = Image.new("RGBA", (B, B), (0, 0, 0, 0))
        im.paste(tl, (0, 0), maska(R_OKNA + 0.012))
        im.alpha_composite(pierscien)
        im = im.resize((512, 512), Image.LANCZOS)
        im.save(os.path.join(IKONY, "Race%s_v3.png" % i), optimize=True)
        gotowe.append((i, im))
    # podgląd: pełne nowe, pełne stare, przycięte jak na wyborze rasy
    pl = Image.new("RGB", (7 * 260, 260 * 2 + 150), (120, 160, 200))
    m = maska(0.5).resize((120, 120), Image.LANCZOS)
    for n, (i, im) in enumerate(gotowe):
        s = Image.open(os.path.join(IKONY, "Race%s_v2.png" % i)).convert("RGBA").resize((512, 512), Image.LANCZOS)
        for w, q in enumerate((im, s)):
            z = q.resize((250, 250), Image.LANCZOS)
            pl.paste(z, (n * 260 + 5, w * 260 + 5), z)
            k = q.crop((46, 46, 466, 466)).resize((120, 120), Image.LANCZOS)
            pl.paste(k.convert("RGB"), (n * 260 + 6 + w * 126, 535), m)
    pl.save(os.path.join(K.WYNIK, "ikony_v3.jpg"), quality=88)


if __name__ == "__main__":
    {"glowy": glowy, "zloz": zloz, "ikony": ikony}[sys.argv[1]](*sys.argv[2:])
