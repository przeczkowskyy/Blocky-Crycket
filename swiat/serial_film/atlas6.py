# -*- coding: utf-8 -*-
"""Rysunki taty do odcinka 6: klatki -> tusz (tusz.py), czerwona kredka na szaliku, odręczne „DAY N”; dwa atlasy na ściany drzewa.

    python -B swiat/serial_film/atlas6.py <katalog z maly_*.png> <katalog z klatkami e2_u01_0089.png …>

Wynik w ujecia/s1e6/rysunki (poza repo): rys_<nazwa>.png (duże, na kartki z bliska), atlas0.png i atlas1.png (8 × 6 rysunków, każdy 512 × 640).
"""
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tusz import tusz  # noqa: E402

M = os.path.join(os.environ["LOCALAPPDATA"], "BlockyCrycket", "marketing")
WY = os.path.join(M, "ujecia", "s1e6", "rysunki")
CZC = "C:/Windows/Fonts/Inkfree.ttf"
SZ, WS = 700, 875                                              # proporcja kartki 4 : 5
KOL, WIE, KW, KH = 8, 6, 512, 640
# nazwa: (dzień, pionowe miejsce wycinka 0..1 dla klatek 9:16)
MALE = dict(lozko=1, okno=63, pierwsze_kroki=298, wloczka=512, czeka=812, garnek=1033, garnek_spi=1034, patyk=1204, skok=1533, zab=1722, macha=1871, babcia=2188)
# kadry z odcinków tylko na dni od 1700 w górę (Crycket jest już duży) i bez Blocky'ego: poznali się dopiero w tym tygodniu
KADRY = dict(e2_u02_0046=0.75, e2_u04_0014=0.35, e2_u04_0054=0.30, e2_u06_0070=0.45, e2_u07_0020=0.60, e3_u20_0020=0.40, e4_u05_0016=0.60, e4_u09_0021=0.55, e4_u14_0028=0.50, e3_u03_0033=0.45)


def wczytaj(p):
    im = cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_COLOR)
    if im is None:
        sys.exit("nie czytam: " + p)
    return im


def wytnij(im, y=0.5, zoom=1.0, x=0.5):
    h, w = im.shape[:2]
    a = min(w, h * 0.8) / zoom
    b = a / 0.8
    x0, y0 = int((w - a) * x), int((h - b) * y)
    return im[y0:y0 + int(b), x0:x0 + int(a)]


def kredka(im, rys, ziarno, od=0.42):
    """Szalik (ciemna, nasycona czerwień) pociągnięty czerwoną kredką: ukośne kreski, które trochę wychodzą za kontur."""
    m = cv2.resize(im, (rys.shape[1], rys.shape[0]), interpolation=cv2.INTER_AREA)
    m = cv2.bilateralFilter(m, 9, 32, 9)
    h = cv2.cvtColor(m, cv2.COLOR_BGR2HSV).astype(np.int32)
    ma = (((h[..., 0] < 5) | (h[..., 0] > 172)) & (h[..., 1] > 120) & (h[..., 2] < 170) & (h[..., 2] > 24)).astype(np.uint8)
    ma[:int(od * ma.shape[0])] = 0                              # różowe uszy to nie szalik
    ma = cv2.morphologyEx(ma, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, et, st, _ = cv2.connectedComponentsWithStats(ma)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < 1500:
            ma[et == i] = 0
    ma = cv2.GaussianBlur(cv2.dilate(ma, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1.6)
    y, x = np.mgrid[0:rys.shape[0], 0:rys.shape[1]].astype(np.float32)
    los = np.random.default_rng(ziarno)
    fa = cv2.GaussianBlur(los.normal(0, 1, ma.shape).astype(np.float32), (0, 0), 10) * 60
    kr = 0.62 + 0.38 * np.clip(np.sin((x * 0.8 + y * 0.6 + fa) * 2 * np.pi / 9) * 2 + 0.6, 0, 1)
    u = (ma * kr)[..., None] * 0.86
    cz = np.array((58, 48, 196), np.float32) / 255
    return np.clip(rys.astype(np.float32) * (1 - u + u * cz), 0, 255).astype(np.uint8)


def podpis(rys, tekst, sk=1.0, ziarno=0):
    los = np.random.default_rng(ziarno)
    im = Image.fromarray(cv2.cvtColor(rys, cv2.COLOR_BGR2RGB))
    f = ImageFont.truetype(CZC, int(im.width * 0.135 * sk))
    a = f.getbbox(tekst)
    w, h = a[2] - a[0] + 30, a[3] - a[1] + 30
    t = Image.new("L", (w, h), 0)
    ImageDraw.Draw(t).text((15 - a[0], 15 - a[1]), tekst, fill=255, font=f, stroke_width=max(1, int(im.width * 0.0035)), stroke_fill=255)
    t = t.rotate(float(los.uniform(-4, 5)), resample=Image.BICUBIC, expand=True)
    x, y = int(im.width * 0.055 + los.uniform(0, 12)), int(im.height * 0.965 - t.height)
    pod = Image.new("RGB", t.size, (240, 228, 206))                                     # przetarty papier pod napisem, żeby kreskowanie go nie zjadło
    b = np.asarray(t, np.float32)
    mg = cv2.GaussianBlur(cv2.dilate(b, np.ones((15, 15), np.uint8)), (0, 0), 5)
    im.paste(pod, (x, y), Image.fromarray(np.clip(mg * 0.95, 0, 255).astype(np.uint8)))
    im.paste(Image.new("RGB", t.size, (30, 26, 44)), (x, y), t)
    return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)


def zapisz(p, im):
    cv2.imencode(".png", im)[1].tofile(p)


def atrament(tekst, w, h, sk, kat=0.0, ziarno=0, gr=0.004, odstep=1.02):
    """Pusta kartka z odręcznym napisem w wierszach (BGR)."""
    pus = np.full((h, w, 3), 255, np.uint8)
    im = Image.fromarray(cv2.cvtColor(tusz(pus, w, ziarno), cv2.COLOR_BGR2RGB))
    f = ImageFont.truetype(CZC, int(w * sk))
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    wiersze = tekst.split("\n")
    krok = int(w * sk * odstep)
    y = (h - krok * len(wiersze)) // 2
    los = np.random.default_rng(ziarno)
    for t in wiersze:
        a = f.getbbox(t)
        d.text(((w - (a[2] - a[0])) // 2 - a[0] + int(los.uniform(-14, 14)), y - a[1] // 2), t, fill=255, font=f, stroke_width=max(1, int(w * gr)), stroke_fill=255)
        y += krok
    m = m.rotate(kat, resample=Image.BICUBIC)
    im.paste(Image.new("RGB", (w, h), (28, 26, 48)), (0, 0), m)
    return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)


def kreski(im, pkt, kolor, gr, los, drg=3.0):
    """Kredka świecowa: łamana z drżeniem ręki, z ziarnem papieru prześwitującym przez kolor."""
    p = np.asarray(pkt, float)
    dl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    s = np.arange(0, dl[-1], 3.0)
    q = np.stack([np.interp(s, dl, p[:, k]) for k in (0, 1)], 1) + cv2.GaussianBlur(los.normal(0, drg * 4, (len(s), 2)).astype(np.float32), (1, 21), 0)
    ma = np.zeros(im.shape[:2], np.uint8)
    cv2.polylines(ma, [np.round(q).astype(np.int32).reshape(-1, 1, 2)], False, 255, gr, cv2.LINE_AA)
    z = cv2.GaussianBlur(los.normal(0, 1, im.shape[:2]).astype(np.float32), (0, 0), 1.3) * 3
    u = (ma.astype(np.float32) / 255 * np.clip(0.80 + z * 0.55, 0.12, 1))[..., None] * 0.92
    im[:] = np.clip(im.astype(np.float32) * (1 - u) + np.array(kolor[::-1], np.float32) * u, 0, 255).astype(np.uint8)


def zamaluj(im, x0, y0, x1, y1, kolor, los, gr=9, co=13):
    """Zygzak w prostokącie: dziecko zamalowuje sweter."""
    y, k, p = y0, 0, []
    while y < y1:
        p += [(x0, y), (x1, y + co * 0.5)] if k % 2 == 0 else [(x1, y), (x0, y + co * 0.5)]
        y, k = y + co, k + 1
    kreski(im, p, kolor, gr, los, 2.0)


def kolo(cx, cy, r, n=40, sp=1.0, a0=0.0, a1=6.6):
    a = np.linspace(a0, a1, n)
    return np.stack([cx + r * np.cos(a), cy + r * sp * np.sin(a)], 1)


def dziecko():
    """Rysunek małego Crycketa: babcia i on trzymają się za ręce, słońce i krzywe BACK SOON."""
    w, h = 800, 1000
    los = np.random.default_rng(3)
    im = tusz(np.full((h, w, 3), 255, np.uint8), w, 77)
    CZA, SZA, POM, CZE, ZOL, NIE, FIO = (40, 34, 40), (128, 124, 134), (236, 116, 30), (206, 34, 36), (244, 190, 30), (52, 104, 200), (110, 74, 130)
    kreski(im, kolo(690, 130, 62), ZOL, 13, los)
    for a in np.linspace(0, 6.28, 9)[:-1]:
        kreski(im, [(690 + 84 * np.cos(a), 130 + 84 * np.sin(a)), (690 + 126 * np.cos(a), 130 + 126 * np.sin(a))], ZOL, 11, los)

    def kot(cx, zi, r, kol, tul, wys, brwi=False):
        g = zi - wys - r
        kreski(im, kolo(cx, g, r, 50, 0.92), kol, 13, los)
        for zn in (-1, 1):
            kreski(im, [(cx + zn * r * 0.86, g - r * 0.46), (cx + zn * r * 0.80, g - r * 1.42), (cx + zn * r * 0.26, g - r * 0.90)], kol, 13, los)
            cv2.circle(im, (int(cx + zn * r * 0.36), int(g - r * 0.10)), int(r * 0.10), CZA[::-1], -1, cv2.LINE_AA)
            for k in (-0.10, 0.10):
                kreski(im, [(cx + zn * r * 0.55, g + r * 0.30), (cx + zn * r * 1.32, g + r * (0.30 + k * 2.4))], CZA, 4, los, 1.5)
        kreski(im, kolo(cx, g + r * 0.16, r * 0.44, 20, 0.85, 0.35, 2.8), CZA, 8, los)
        zamaluj(im, cx - r * 0.62, zi - wys, cx + r * 0.62, zi - wys * 0.26, tul, los)
        for zn in (-1, 1):
            kreski(im, [(cx + zn * r * 0.36, zi - wys * 0.26), (cx + zn * r * 0.40, zi)], kol, 13, los)
        return g
    kot(250, 740, 118, SZA, FIO, 230)
    kreski(im, kolo(250 - 44, 740 - 230 - 118 - 14, 34), (190, 140, 30), 6, los, 1.5)
    kreski(im, kolo(250 + 44, 740 - 230 - 118 - 14, 34), (190, 140, 30), 6, los, 1.5)
    kot(545, 740, 92, POM, NIE, 150)
    kreski(im, [(545 - 60, 610), (545 + 60, 612)], CZE, 20, los)
    kreski(im, [(545 + 26, 612), (545 + 34, 690)], CZE, 20, los)
    kreski(im, [(320, 560), (400, 640), (486, 640)], SZA, 13, los)
    kreski(im, [(40, 752), (300, 744), (560, 752), (770, 742)], (70, 150, 60), 15, los)
    f = ImageFont.truetype("C:/Windows/Fonts/comicbd.ttf", 112)
    p = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))
    x = 46
    for i, l in enumerate("BACK SOON"):                                                    # każda litera osobno, krzywo; N odwrotnie, jak to u malucha
        if l == " ":
            x += 34
            continue
        t = Image.new("L", (170, 210), 0)
        ImageDraw.Draw(t).text((20, 10), l, fill=255, font=f, stroke_width=2, stroke_fill=255)
        if i == 8:
            t = t.transpose(Image.FLIP_LEFT_RIGHT)
        b = t.getbbox()
        t = t.crop(b).rotate(float(los.uniform(-11, 11)), resample=Image.BICUBIC, expand=True)
        p.paste(Image.new("RGB", t.size, CZE), (int(x), int(806 + los.uniform(-12, 16))), t)
        x += t.width + 3
    return cv2.cvtColor(np.asarray(p), cv2.COLOR_RGB2BGR)


def resztka(n):
    """Górny pasek zdartego rysunku z urodzin: dzień i czubki n świeczek."""
    w, h = 700, 300
    im = tusz(np.full((h, w, 3), 255, np.uint8), w, 300 + n, 10)
    im = np.concatenate([podpis(im[:150], "DAY %d" % (365 * n), 1.18, n), im[150:]])
    los = np.random.default_rng(n)
    for i in range(n):
        x = 350 + (i - (n - 1) / 2) * 66
        kreski(im, [(x - 11, 300), (x - 11, 246), (x + 11, 246), (x + 11, 300)], (30, 26, 44), 5, los, 1.0)
        kreski(im, [(x, 242), (x - 13, 216), (x, 180), (x + 13, 216), (x, 242)], (196, 48, 58), 6, los, 1.0)
    return im


def krowa():
    """Emaliowany znak przy klapce: głowa krowy i strzałka w dół."""
    s = 700
    im = Image.new("RGB", (s, s), (238, 240, 236))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((26, 26, s - 26, s - 26), 60, outline=(30, 72, 150), width=20)
    c = (24, 26, 34)
    for zn in (-1, 1):
        X = lambda x: 350 + zn * x
        d.polygon([(X(118), 200), (X(190), 96), (X(206), 108), (X(176), 230)], fill=c)                      # róg
        d.ellipse(sorted((X(160), X(280))) [0:1] + [232] + sorted((X(160), X(280)))[1:] + [312], fill=c)     # ucho
    d.rounded_rectangle((200, 190, 500, 520), 110, fill=c)
    d.ellipse((190, 400, 510, 600), fill=c)
    for zn in (-1, 1):
        d.ellipse((350 + zn * 84 - 28, 292, 350 + zn * 84 + 28, 348), fill=(238, 240, 236))
        d.ellipse((350 + zn * 72 - 22, 480, 350 + zn * 72 + 22, 534), fill=(238, 240, 236))
    d.polygon([(330, 200), (372, 200), (404, 300), (352, 380), (312, 300)], fill=(238, 240, 236))
    return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)


def drobne():
    zapisz(os.path.join(WY, "tyl.png"), atrament("YOU GOT\nSO BIG", SZ, WS, 0.205, 4, 9, 0.006, 1.12))
    zapisz(os.path.join(WY, "dziecko.png"), dziecko())
    zapisz(os.path.join(WY, "krowa.png"), krowa())
    for n in range(1, 8):
        zapisz(os.path.join(WY, "resztka%d.png" % n), resztka(n))


def teraz(plik):
    """Najnowszy rysunek: Crycket od tyłu z włóczką w pasie, z klatki ujęcia 1 (pion 9:16, wycięte 4:5)."""
    im = wczytaj(plik)
    h, w = im.shape[:2]
    g = int(h * 0.13)
    im = cv2.resize(im[g:g + int(w * 1.25)], (SZ, WS), interpolation=cv2.INTER_AREA)
    r = tusz(im, SZ, 91)
    zapisz(os.path.join(WY, "rys_teraz.png"), kredka(im, r, 5))


def main():
    if sys.argv[1:] == ["drobne"]:
        return drobne()
    if sys.argv[1:2] == ["teraz"]:
        return teraz(sys.argv[2])
    a, b = sys.argv[1:3]
    os.makedirs(WY, exist_ok=True)
    drobne()
    zr = [(n, wczytaj(os.path.join(a, "maly_%s.png" % n)), 0.5) for n in MALE] + [(n, wczytaj(os.path.join(b, n + ".png")), y) for n, y in KADRY.items()]

    def duzy(k):
        i, (n, im, y) = k
        w = wytnij(im, y)
        r = tusz(cv2.resize(w, (SZ, WS), interpolation=cv2.INTER_AREA), SZ, 40 + i)
        if n in MALE:
            r = kredka(w, r, i)
        return n, r
    with ThreadPoolExecutor(3) as ex:
        duze = dict(ex.map(duzy, enumerate(zr)))
    for i, (n, r) in enumerate(duze.items()):
        zapisz(os.path.join(WY, "rys_%s.png" % n), podpis(r, "DAY %d" % MALE[n], 1.0, i) if n in MALE else r)
    los = np.random.default_rng(6)
    kaf = []                                                    # 96 kafli: każdy rysunek kilka razy, inaczej przycięty albo odbity, z innym dniem
    dni = np.sort(los.choice([d for d in range(2, 2554) if d % 365], KOL * WIE * 2, replace=False))      # urodzin (co 365 dni) na ścianach nie ma
    naz = list(duze)
    ml = np.concatenate([los.permutation(len(MALE)) for _ in range(9)])
    ws = np.concatenate([los.permutation(len(naz)) for _ in range(5)])
    kol = [ml[i] if d < 1700 else ws[i] for i, d in enumerate(dni)]

    def kafel(k):
        i, j = k
        n, im, y = zr[j]
        q = np.random.default_rng(1000 + i)
        w = wytnij(im, float(np.clip(y + q.uniform(-0.08, 0.08), 0, 1)), float(q.uniform(1.0, 1.28)), float(q.uniform(0.35, 0.65)))
        if q.random() < 0.45 and not n.startswith("garnek"):
            w = w[:, ::-1].copy()
        r = tusz(cv2.resize(w, (KW, KH), interpolation=cv2.INTER_AREA), KW, 200 + i, 24)
        if n in MALE:
            r = kredka(w, r, i)
        return podpis(r, "DAY %d" % dni[i], 1.15, i)
    with ThreadPoolExecutor(3) as ex:
        kaf = list(ex.map(kafel, enumerate(kol)))
    for a_ in range(2):
        s = np.zeros((WIE * KH, KOL * KW, 3), np.uint8)
        for i in range(KOL * WIE):
            r, c = divmod(i, KOL)
            s[r * KH:(r + 1) * KH, c * KW:(c + 1) * KW] = kaf[a_ * KOL * WIE + i]
        zapisz(os.path.join(WY, "atlas%d.png" % a_), s)
        print(os.path.join(WY, "atlas%d.png" % a_), s.shape)


if __name__ == "__main__":
    main()
