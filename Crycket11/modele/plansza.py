# -*- coding: utf-8 -*-
"""Plansza: wycinek arkusza wzorów obok renderów. python -B Crycket11/modele/plansza.py KATALOG_RENDEROW [plik.jpg]"""
import os
import sys
from PIL import Image, ImageDraw

C11 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WZ = os.path.join(os.path.dirname(C11), "assets", "raw", "Crycket11")


def wytnij(plik, kol, rzad, nk, nr, xs=None, ys=None):
    im = Image.open(os.path.join(WZ, plik)).convert("RGB")
    W, H = im.size
    k = W / 1500
    if xs:
        return im.crop((int(xs[kol] * k), int(ys[rzad] * k), int(xs[kol + 1] * k), int(ys[rzad + 1] * k)))
    return im.crop((W * kol // nk, H * rzad // nr, W * (kol + 1) // nk, H * (rzad + 1) // nr))


def wklej(pl, im, x, y, w, h):
    im = im.copy()
    im.thumbnail((w, h), Image.LANCZOS)
    pl.paste(im, (x + (w - im.width) // 2, y + (h - im.height) // 2), im if im.mode == "RGBA" else None)


def main():
    kat = sys.argv[1]
    wyj = sys.argv[2] if len(sys.argv) > 2 else os.path.join(kat, "plansza.jpg")
    jest = lambda n: os.path.exists(os.path.join(kat, n))
    otw = lambda n: Image.open(os.path.join(kat, n)).convert("RGBA")
    wiersze = []  # (wysokość, funkcja rysująca)
    buty = [i for i in range(1, 13) if jest("but%02d_34.png" % i)]
    bramki = [i for i in range(1, 10) if jest("bramka%02d_34.png" % i)]
    notesy = [i for i in range(1, 4) if jest("notes%d_34.png" % i)]
    koty = sorted(f for f in os.listdir(kat) if f.startswith("kot_"))
    WS = 2000
    hb = 250 * ((len(buty) + 1) // 2)
    hg = 250 * ((len(bramki) + 1) // 2)
    hn = 270 if notesy else 0
    hk = 500 if koty else 0
    pl = Image.new("RGB", (WS, hb + hg + hn + hk + 10), (226, 232, 244))
    d = ImageDraw.Draw(pl)
    for n, i in enumerate(buty):
        x, y = (n % 2) * 1000, (n // 2) * 250
        d.rectangle((x + 2, y + 2, x + 998, y + 248), outline=(190, 196, 214))
        wklej(pl, wytnij("gra1_buty.png", (i - 1) % 4, (i - 1) // 4, 4, 3, (0, 390, 760, 1120, 1500), (30, 370, 750, 1100)), x, y, 250, 250)
        for k, s in enumerate(("bok", "34", "tyl")):
            wklej(pl, otw("but%02d_%s.png" % (i, s)), x + 250 + k * 250, y + 3, 250, 244)
        d.text((x + 8, y + 6), "but%02d" % i, fill=(40, 30, 70))
    for n, i in enumerate(bramki):
        x, y = (n % 2) * 1000, hb + (n // 2) * 250
        d.rectangle((x + 2, y + 2, x + 998, y + 248), outline=(190, 196, 214))
        wklej(pl, wytnij("gra2_bramki.png", (i - 1) % 3, (i - 1) // 3, 3, 3, (30, 505, 1000, 1500), (50, 390, 750, 1090)), x + 10, y, 420, 246)
        wklej(pl, otw("bramka%02d_34.png" % i), x + 500, y + 4, 440, 242)
        d.text((x + 8, y + 6), "bramka%02d" % i, fill=(40, 30, 70))
    for n, i in enumerate(notesy):
        x, y = n * 666, hb + hg
        wklej(pl, wytnij("gra4_ikony.png", i, 1, 5, 4, (30, 325, 625, 925, 1200), (0, 300, 560)), x, y, 200, 260)
        wklej(pl, otw("notes%d_34.png" % i), x + 195, y, 200, 260)
        wklej(pl, otw("notes%d_otw.png" % i), x + 395, y, 265, 260)
    for n, f in enumerate(koty[:5]):
        wklej(pl, otw(f), n * 400, hb + hg + hn, 400, 490)
    pl.save(wyj, quality=88)
    print(wyj, pl.size)


if __name__ == "__main__":
    main()
