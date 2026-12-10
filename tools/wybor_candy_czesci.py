#!/usr/bin/env python3
"""Części ekranów wyboru klasy i rasy oraz ekranu ładowania w stylu Candy Sky (polecenie Pawła 2026-12-10:
„wedle makiety uzupełniamy też UI wyboru postaci […] możesz sobie je wygenerować i poskładać” + „nowy loading screen”).

Wejście (assets/raw/, poza repozytorium): WyborKomponenty/v1_1.png — jeden arkusz Higgsfield (nano_banana_2_1, 4K,
wzór: makiety assets/makiety/candy-sky/14_wybor_rasy.jpg i 15_ekran_ladowania.jpg), 23 elementy na białym tle.
Wynik: assets/processed/CandyWybor/Wyb*.png (dłuższy bok ≤ 1024 px — Roblox i tak zmniejsza większe), wybor.json
(rozmiary i środki 9-slice w pikselach plików) oraz arkusz kontrolny _podglad_czesci.jpg.

    python tools/wybor_candy_czesci.py
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from eq_candy_okno import wytnij  # noqa: E402  (biel od brzegu -> przezroczystość, brzeg w kolorze konturu)

ZR = ROOT / "assets/raw/WyborKomponenty/v1_1.png"
OUT = ROOT / "assets/processed/CandyWybor"
MAX = 1024

# kolejność jak w wykrywaniu (wiersz, potem x); None = element pominięty
NAZWY = [
    "WybPanel", "WybTytul", "WybPlay",
    "WybNaglowekNiebieski", "WybNaglowekZielony", "WybNaglowekFioletowy", "WybNaglowekCzerwony", "WybNaglowekSzary",
    "WybKafel", "WybPasekTor", "WybStrzalkaL", "WybStrzalkaP", "WybPasekFill",
    "WybPierscien", "WybPierscienWybrany", None, "WybKlodka", "WybPremium", "WybKropka", "WybKropkaPusta",
    "LadTor", "LadFill", "LadWskazowka",
]
PUSTY_SRODEK = {"WybPierscien", "WybPierscienWybrany"}   # biały środek pierścieni = przezroczysty (portret pod spodem)


def ramki(a):
    m = a.min(axis=2) < 236
    m = ndimage.binary_fill_holes(ndimage.binary_closing(m, iterations=3))
    lab, _ = ndimage.label(m)
    bx = []
    for s in ndimage.find_objects(lab):
        if (s[0].stop - s[0].start) * (s[1].stop - s[1].start) >= 4000:
            bx.append((s[1].start, s[0].start, s[1].stop, s[0].stop))   # x0, y0, x1, y1
    bx.sort(key=lambda b: (round(b[1] / 300), b[0]))
    return bx


def zmniejsz(im):
    bb = im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    if bb:                                         # przycięcie do samego elementu (bez pustych pasów)
        im = im.crop((max(0, bb[0] - 2), max(0, bb[1] - 2), min(im.width, bb[2] + 2), min(im.height, bb[3] + 2)))
    k = min(1.0, MAX / max(im.size))
    return im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS) if k < 1 else im


def main():
    src = Image.open(ZR).convert("RGB")
    a = np.asarray(src).astype(np.int16)
    bx = ramki(a)
    if len(bx) != len(NAZWY):
        sys.exit("Wykryto %d elementów zamiast %d — arkusz inny niż ten, pod który napisano narzędzie" % (len(bx), len(NAZWY)))
    OUT.mkdir(parents=True, exist_ok=True)
    info = {}
    P = 6
    for nazwa, (x0, y0, x1, y1) in zip(NAZWY, bx):
        if not nazwa:
            continue
        box = (x0 - P, y0 - P, x1 + P, y1 + P)
        if nazwa == "LadFill":                       # pasek z łapką: łapka to koło przy prawym końcu
            r = (y1 - y0) / 2
            cx, cy = x1 - r, (y0 + y1) / 2
            kn, _ = wytnij(src.crop((int(cx - r - P), y0 - P, x1 + P, y1 + P)))
            mk = Image.new("L", kn.size, 0)
            m4 = round(r * 0.04)   # koło odrobinę mniejsze: bez sierpa żółtego paska pod łapką
            ImageDraw.Draw(mk).ellipse((P + m4, P + m4, kn.width - P - m4, kn.height - P - m4), fill=255)
            kn.putalpha(Image.fromarray(np.minimum(np.asarray(kn.getchannel("A")), np.asarray(mk))))
            kn = zmniejsz(kn)
            kn.save(OUT / "LadLapka.png")
            info["LadLapka"] = {"w": kn.width, "h": kn.height}
            box = (x0 - P, y0 - P, int(cx - r * 1.1), y1 + P)   # sam pasek do brzegu łapki (prawy koniec pod łapką)
        im, _ = wytnij(src.crop(box))
        if nazwa in PUSTY_SRODEK:
            al = np.asarray(im.getchannel("A")).copy()
            rgb = np.asarray(im.convert("RGB")).astype(np.int16)
            lab, _ = ndimage.label(rgb.min(axis=2) > 225)
            c = lab[im.height // 2, im.width // 2]
            if c:
                srodek = ndimage.binary_dilation(lab == c, iterations=2)
                al[srodek] = 0
                im.putalpha(Image.fromarray(al))
        im = zmniejsz(im)
        im.save(OUT / (nazwa + ".png"))
        info[nazwa] = {"w": im.width, "h": im.height}
    # nagłówki w jednym rozmiarze (kolor podmieniany w grze bez zmiany kawałków ImageRect) + białe wersje do barwienia
    # ImageColor3 (rasy bez własnego koloru nagłówka, pasek w kolorze klasy — Paweł 17.11)
    ref = Image.open(OUT / "WybNaglowekNiebieski.png")
    for n in [k for k in info if k.startswith("WybNaglowek")]:
        im = Image.open(OUT / (n + ".png"))
        if im.size != ref.size:
            im = im.resize(ref.size, Image.LANCZOS)
            im.save(OUT / (n + ".png"))
        info[n] = {"w": im.width, "h": im.height}
    for zr, cel in (("WybNaglowekSzary", "WybNaglowekBialy"), ("WybPasekFill", "WybPasekFillBialy")):
        im = Image.open(OUT / (zr + ".png")).convert("RGBA")
        rgb = np.asarray(im.convert("RGB")).astype(np.float32)
        lum = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
        al = np.asarray(im.getchannel("A")) > 200
        cialo = np.percentile(lum[al & (lum > 60)], 50)         # typowa jasność środka (bez konturu)
        w = np.clip(lum * (235.0 / cialo), 0, 255).astype(np.uint8)
        out = Image.merge("RGBA", (Image.fromarray(w),) * 3 + (im.getchannel("A"),))
        out.save(OUT / (cel + ".png"))
        info[cel] = {"w": out.width, "h": out.height}
    (OUT / "wybor.json").write_text(json.dumps(info, indent=1, ensure_ascii=False), encoding="utf-8")
    # arkusz kontrolny na szachownicy (widać przezroczystość)
    W = 1800
    pod = Image.new("RGB", (W, 1700), (200, 200, 200))
    d = ImageDraw.Draw(pod)
    for yy in range(0, 1700, 20):
        for xx in range(0, W, 20):
            if (xx // 20 + yy // 20) % 2:
                d.rectangle((xx, yy, xx + 19, yy + 19), fill=(235, 235, 235))
    x = y = 10
    hw = 0
    for n in info:
        im = Image.open(OUT / (n + ".png"))
        k = min(1.0, 160 / im.height, 420 / im.width)
        im = im.resize((round(im.width * k), round(im.height * k)))
        if x + im.width > W:
            x, y = 10, y + hw + 30
            hw = 0
        pod.paste(im, (x, y), im)
        d.text((x, y + im.height + 2), n, fill=(0, 0, 0))
        x += im.width + 20
        hw = max(hw, im.height)
    pod.save(OUT / "_podglad_czesci.jpg", quality=88)
    print("ok: %d części -> %s" % (len(info), OUT))


if __name__ == "__main__":
    main()
