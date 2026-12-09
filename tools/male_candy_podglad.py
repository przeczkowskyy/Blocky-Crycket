#!/usr/bin/env python3
"""Podgląd małych elementów Candy Sky złożonych z części na dysku (przed wgraniem do Roblox): teleport (makieta 12),
mistrz gier (26) i podpowiedzi E (27). Tło = makieta z rozmytymi dawnymi elementami; układ i proporcje te same co w
kodzie (src/client/TeleportEtykietyClient, MistrzGier3DClient, PodpowiedziEClient), ekran 1920 × 1080.

    python tools/male_candy_podglad.py
Wynik: assets/processed/CandyMale/_podglad_teleport.jpg, _podglad_mistrz.jpg, _podglad_podpowiedzi.jpg
"""
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import indeks_sklep_candy_podglad as P  # noqa: E402

ROOT = P.ROOT
CM = ROOT / "assets/processed/CandyMale"
MAK = ROOT / "assets/makiety/candy-sky"
GRANAT = (26, 44, 88)
PIG = {"Zolta": "CandyPillYellow", "Niebieska": "CandyPillBlue", "Zielona": "CandyPillGreen", "Czerwona": "CandyPillRed",
       "Pomaranczowa": "MalePigulkaPomaranczowa", "Szara": "MalePigulkaSzara", "Granatowa": "MalePigulkaGranatowa",
       "Biala": "MalePigulkaBiala"}


INNE = {"Klodka": "PetyOknoIkony/klodka.png", "Lapa": "PetyOknoIkony/lapa.png", "Rybka": "Fish.png"}


def ob(n):
    p = CM / f"{n}.png"
    if n in INNE:
        p = ROOT / "assets/processed" / INNE[n]
    return Image.open(p).convert("RGBA") if p.exists() else P.obraz(n)


def pig(t, kolor, x, y, w, h):
    """Pigułka jak CandyMale.pigulka: końce w skali wysokości (lewy górny róg x, y)."""
    im = ob(PIG[kolor])
    t.alpha_composite(P.slice9(im, w, h, im.height // 2 - 1, h / im.height), (round(x), round(y)))


def czesc(t, n, cx, cy, w, h):
    P.wklej(t, P.fit(ob(n), w, h), cx, cy, "mm")


def napis(d, xy, s, px, szer, kolor=(255, 255, 255), obrys=None, kotwica="mm"):
    while px > 8 and d.textlength(s, font=P.lg(px)) > szer:
        px -= 1
    P.tekst(d, xy, s, P.lg(px), kolor, kotwica, max(2, px * 0.09) if obrys is None else obrys)


def tlo(nazwa, prostokaty):
    """Makieta z wymazanymi dawnymi elementami (OpenCV inpaint w podanych prostokątach) — tylko w podglądzie."""
    import cv2
    import numpy as np
    t = Image.open(MAK / nazwa).convert("RGB").resize((1920, 1080), Image.LANCZOS)
    a = np.asarray(t)[:, :, ::-1].copy()
    m = np.zeros(a.shape[:2], np.uint8)
    for x0, y0, x1, y1 in prostokaty:
        m[y0:y1, x0:x1] = 255
    a = cv2.inpaint(a, m, 9, cv2.INPAINT_TELEA)
    return Image.fromarray(a[:, :, ::-1].copy()).convert("RGBA")


def teleport():
    t = tlo("12_teleport_etykiety.jpg", [(698, 40, 1224, 142), (740, 143, 1180, 202), (18, 562, 1902, 664),
                                         (740, 340, 1180, 448), (806, 936, 1114, 1024)])
    d = ImageDraw.Draw(t)
    # tytuł 0,27 ekranu (proporcja 5,9) od 4% wysokości, podtytuł 0,22 (9) od 13,5%, BACK 0,155 (3,8) do 95%
    w, h = 1920 * 0.27, 1920 * 0.27 / 5.9
    pig(t, "Zolta", 960 - w / 2, 43, w, h)
    napis(d, (960, 43 + h * 0.46), "TELEPORT", 64, w * 0.8, obrys=4)
    w2, h2 = 1920 * 0.22, 1920 * 0.22 / 9
    pig(t, "Granatowa", 960 - w2 / 2, 146, w2, h2)
    napis(d, (960, 146 + h2 * 0.48), "PICK A LAND TO TRAVEL", 28, w2 * 0.84, obrys=2)
    w3, h3 = 1920 * 0.155, 1920 * 0.155 / 3.8
    pig(t, "Czerwona", 960 - w3 / 2, 1026 - h3, w3, h3)
    napis(d, (960, 1026 - h3 + h3 * 0.45), "BACK", 56, w3 * 0.7, obrys=4)
    # pigułki pod płytkami (środki płytek z makiety, dół płytek ok. y 560)
    xs = [125, 333, 541, 750, 958, 1170, 1378, 1586, 1795]
    nazwy = ["TOWN", "FOREST", "SWAMP", "JUNGLE", "DESERT", "MOUNTAINS", "GLACIER", "VOLCANO", "CRYSTALS"]
    szer = 208 * 0.94
    wys = szer / 3.7
    y1 = 560
    for i, (x, n) in enumerate(zip(xs, nazwy)):
        zamk = i >= 2
        kolor = "Zolta" if i == 4 else "Zielona" if i == 1 else "Szara" if zamk else "Pomaranczowa"
        pig(t, kolor, x - szer / 2, y1 + wys * 0.05, szer, wys)
        napis(d, (x, y1 + wys * 0.05 + wys * 0.46), n, 40, szer * 0.84, obrys=3)
        if zamk or i == 1:
            tu = i == 1
            pw, ph = szer * 0.66, wys * 0.62
            px0, py0 = x - pw / 2, y1 + wys * 1.12
            pig(t, "Zolta" if tu else "Granatowa", px0, py0, pw, ph)
            if tu:
                napis(d, (x, py0 + ph * 0.48), "YOU ARE HERE", 26, pw * 0.86, obrys=2)
            else:
                czesc(t, "Klodka", px0 + pw * 0.03 + ph * 0.6, py0 + ph * 0.46, ph * 1.2, ph * 1.2)
                napis(d, (px0 + pw * 0.6, py0 + ph * 0.48), "LOCKED", 26, pw * 0.6, obrys=2)
    # dymek odmowy nad wskazaną zamkniętą Pustynią (góra płytki ok. y 450)
    y0, x = 450, 958
    sw = wys * 0.75
    dw, dh = szer * 2.1, wys * 1.05
    im = ob("MaleDymek")
    t.alpha_composite(P.slice9(im, dw, dh, 34, dh / im.height), (round(x - dw / 2), round(y0 - sw * 1.05 - dh)))
    czesc(t, "MaleStrzalkaDol", x, y0 - sw * 1.1 + sw / 2, sw, sw)
    napis(d, (x, y0 - sw * 1.05 - dh * 0.52), "BEAT THE JUNGLE BOSS FIRST", 30, dw * 0.88, kolor=(240, 84, 72), obrys=2)
    return t


def mistrz():
    t = tlo("26_hazardzista.jpg", [(36, 50, 464, 140), (66, 144, 294, 208), (1606, 50, 1894, 140),
                                   (1456, 716, 1884, 800), (1446, 822, 1892, 977), (1528, 986, 1812, 1027)])
    d = ImageDraw.Draw(t)
    W, H = 1920, 1080

    def p(kolor, x, y, szer, ar):
        w = W * szer
        h = w / ar
        pig(t, kolor, W * x, H * y, w, h)
        return W * x, H * y, w, h

    x, y, w, h = p("Zolta", 0.022, 0.05, 0.215, 4.6)
    napis(d, (x + w / 2, y + h * 0.45), "GAME MASTER", 40, w * 0.84, obrys=3)
    x, y, w, h = p("Niebieska", 0.037, 0.137, 0.113, 3.9)
    napis(d, (x + w / 2, y + h * 0.46), "BOARD 1", 26, w * 0.8, obrys=2)
    x, y, w, h = p("Czerwona", 0.838, 0.05, 0.145, 3.6)
    czesc(t, "MalePowrot", x + w * 0.08 + h * 0.33, y + h * 0.47, h * 0.66, h * 0.66)
    napis(d, (x + w * 0.6, y + h * 0.47), "LEAVE", 40, w * 0.56, obrys=3)
    x, y, w, h = p("Biala", 0.762, 0.665, 0.218, 5.6)
    czesc(t, "Rybka", x + w * 0.15, y + h * 0.46, w * 0.2, h * 0.7)
    napis(d, (x + w * 0.6, y + h * 0.48), "FREE ROLL", 40, w * 0.68, kolor=(96, 214, 72), obrys=3)
    x, y, w, h = p("Zielona", 0.755, 0.765, 0.228, 3.05)
    czesc(t, "MaleKostka", x + w * 0.07 + h * 0.37, y + h * 0.47, h * 0.74, h * 0.74)
    napis(d, (x + w * 0.64, y + h * 0.47), "ROLL", 64, w * 0.56, obrys=4)
    napis(d, (W * (0.755 + 0.114), H * 0.93), "NEXT FREE ROLL IN 3:59:12", 22, W * 0.228, obrys=2)
    return t


def podpowiedz(t, d, cx, gora, obiekt, akcja, rodzaj, f=0.85):
    """Podpowiedź jak PodpowiedziEClient: ramka 300 × 116 j., tabliczka 264 × 82 na dole, pigułka nazwy 192 × 42."""
    def u(n):
        return n * f
    pw, ph = u(264), u(82)
    px0, py0 = cx - pw / 2, gora + u(116) - ph
    pig(t, "Biala", px0, py0, pw, ph)
    nw, nh = u(192), u(42)
    pig(t, "Niebieska", cx - nw / 2, gora, nw, nh)
    napis(d, (cx, gora + nh * 0.46), obiekt, round(u(24)), nw * 0.84, obrys=max(1, u(2.5)))
    kx, ky, ks = px0 + u(11) + u(31), py0 + ph / 2, u(62)
    if rodzaj == "dotyk":
        czesc(t, "MaleGuzikZolty", kx, ky, ks, ks)
        czesc(t, "Lapa", kx, ky - ks * 0.04, ks * 0.6, ks * 0.6)
    elif rodzaj == "pad":
        czesc(t, "MaleGuzikNiebieski", kx, ky, ks, ks)
        napis(d, (kx, ky - ks * 0.05), "X", round(u(42)), ks * 0.62, obrys=max(1, u(3)))
    else:
        czesc(t, "MaleKlawisz", kx, ky, ks, ks)
        napis(d, (kx, ky - ks * 0.05), "E", round(u(42)), ks * 0.6, kolor=GRANAT, obrys=0)
    if rodzaj == "przytrzymanie":
        r = ob("MalePierscien").resize((round(ks * 1.3),) * 2, Image.LANCZOS)
        r = P.barw(r, "58CC48")
        m = Image.new("L", r.size, 0)
        ImageDraw.Draw(m).pieslice((0, 0, r.width, r.height), -90, -90 + 270, fill=255)
        a = r.split()[3]
        r.putalpha(ImageChops.multiply(a, m))
        P.wklej(t, r, kx, ky, "mm")
    napis(d, (px0 + u(84), py0 + ph * 0.5), akcja, round(u(42)), pw - u(100), kolor=GRANAT, obrys=0, kotwica="lm")


def podpowiedzi():
    boksy = [(355, 248, 605, 378), (1292, 248, 1588, 378), (343, 518, 617, 648), (1305, 518, 1576, 648),
             (318, 788, 642, 918), (1315, 788, 1566, 918)]
    t = tlo("27_podpowiedzi.jpg", boksy)
    d = ImageDraw.Draw(t)
    podpowiedz(t, d, 480, 262, "GAME MASTER", "PLAY", "klawisz")
    podpowiedz(t, d, 1440, 262, "QUEST BOARD", "QUESTS", "klawisz")
    podpowiedz(t, d, 480, 532, "FOREST EGG", "HATCH", "przytrzymanie")
    podpowiedz(t, d, 1440, 532, "BLACKSMITH", "FORGE", "klawisz")
    podpowiedz(t, d, 480, 802, "ENCHANTER", "ENCHANT", "dotyk")
    podpowiedz(t, d, 1440, 802, "MERCHANT CART", "SHOP", "pad")
    return t


def main():
    for n, f in (("teleport", teleport), ("mistrz", mistrz), ("podpowiedzi", podpowiedzi)):
        f().convert("RGB").save(CM / f"_podglad_{n}.jpg", quality=90)
        print("ok", CM / f"_podglad_{n}.jpg")


if __name__ == "__main__":
    main()
