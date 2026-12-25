#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Montaż odcinka 1: korekcja barw filmu, napisy słowo w słowo z lektorem, znaki serii, dźwięk.

    python -B swiat/serial_film/montaz1.py <katalog klatek> <wyjscie.mp4> [--szer 1080] [--od s] [--do s] [--klatka s plik.jpg]
Klatki: <katalog>/uNN/0001.png (dowolna rozdzielczość 9:16). Czasy słów: <marketing>/scenariusze/s1e1_slowa.json.
"""
import json
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, TU)
from czasy1 import CZAS, LEKTOR, T, UJECIA  # noqa: E402

M = os.path.join(os.environ["LOCALAPPDATA"], "BlockyCrycket", "marketing")
KL = 24
CZ = os.path.join(REPO, "assets", "fonts", "LuckiestGuy-Regular.ttf")
CZ_NUTY = r"C:\Windows\Fonts\seguisym.ttf"
A = sys.argv[1:]


def opcja(n, d):
    return A[A.index(n) + 1] if n in A else d


SZ = int(opcja("--szer", "1080"))
WY = SZ * 16 // 9
S = SZ / 1080.0
BIALY, ZOLTY, CZERW, BABCI = (255, 250, 240), (255, 208, 64), (255, 74, 60), (214, 200, 255)

# ------------------------------------------------------------------ napisy: (kwestia, pierwsze słowo, ostatnie, tekst, kolor, rozmiar)
KAWALKI = [
    ("l01", 0, 4, "THE NIGHT I WAS BORN", BIALY, 1), ("l01", 5, 8, "MY DAD WENT TO", BIALY, 1), ("l01", 9, 10, "GET MILK", ZOLTY, 1.15),
    ("l02", 0, 2, "HE WALKED THROUGH", BIALY, 1), ("l02", 3, 5, "THE ONE GATE", BIALY, 1), ("l02", 6, 9, "NOBODY COMES BACK FROM", CZERW, 1.05),
    ("l03", 0, 1, "SEVEN YEARS", BIALY, 1), ("l03", 2, 3, "EVERY BIRTHDAY", BIALY, 1), ("l03", 4, 8, "I LIT HIM A CANDLE", ZOLTY, 1),
    ("l04", 0, 2, "EVERYONE TOLD ME", BIALY, 1), ("l04", 3, 6, "TO LET HIM GO", BIALY, 1), ("l04", 7, 9, "SO THIS YEAR", BIALY, 1), ("l04", 10, 11, "I DID", ZOLTY, 1.15),
    ("l05", 0, 2, "I TOLD GRANDMA", BIALY, 1), ("l05", 3, 6, "I WAS DONE WAITING", BIALY, 1), ("l05", 7, 9, "SHE STOPPED KNITTING", ZOLTY, 1),
    ("l06", 0, 2, "AND AT MIDNIGHT", BIALY, 1), ("l06", 3, 6, "I HEARD THE DOOR", ZOLTY, 1),
    ("l07", 0, 0, "GRANDMA", BIALY, 1.1), ("l07", 1, 3, "IN THE STORM", BIALY, 1), ("l07", 4, 7, "WITH A PIECE OF", BIALY, 1), ("l07", 8, 10, "MY BIRTHDAY CAKE", ZOLTY, 1.05),
    ("l08", 0, 1, "SHE KNOCKED", BIALY, 1), ("l08", 2, 4, "ON THE GATE", BIALY, 1), ("l08", 5, 6, "THREE TIMES", ZOLTY, 1.05),
    ("l09", 0, 1, "AND SOMETHING", BIALY, 1), ("l09", 2, 3, "KNOCKED BACK", CZERW, 1.15),
    ("l10", 0, 1, "SEVEN YEARS", BIALY, 1), ("l10", 2, 4, "SHE'D BEEN FEEDING", BIALY, 1), ("l10", 5, 7, "SOMETHING IN THERE", CZERW, 1.05),
    ("l11", 0, 2, "THEN LIGHTNING HIT", BIALY, 1), ("l11", 3, 5, "AND I SAW", BIALY, 1), ("l11", 6, 7, "ITS PAW", ZOLTY, 1.15),
    ("l12", 0, 1, "IT HAD", BIALY, 1), ("l12", 2, 3, "MY STRIPES", ZOLTY, 1.2),
    ("l13a", 0, 0, "DADDY?", BIALY, 1.45),
    ("babcia1", 0, 3, "\u201cGO BACK TO BED,", BABCI, 1), ("babcia1", 4, 4, "CRYCKET.\u201d", BABCI, 1.2),
]
NAP_Y = 1420


def plan_napisow():
    sl = json.load(open(os.path.join(M, "scenariusze", "s1e1_slowa.json"), encoding="utf-8"))
    wy = []
    for q, a, b, txt, kol, r in KAWALKI:
        t0 = LEKTOR[q]
        wy.append([t0 + sl[q][a][1], t0 + sl[q][b][2] + 0.10, txt, kol, r, NAP_Y, "napis"])
    for x, y in zip(wy, wy[1:]):                                           # napis trzyma się do następnego, jeśli przerwa jest krótka
        if y[0] - x[1] < 0.35:
            x[1] = y[0]
        else:
            x[1] += 0.22
        x[1] = min(x[1], y[0])
    for t in T["puk"]:
        wy.append([t, t + 0.46, "KNOCK", BIALY, 1.15, 1180, "puk"])
    for t in T["odpuk"]:
        wy.append([t, t + 0.56, "KNOCK", CZERW, 1.9, 900, "odpuk"])
    from odcinek1_lata import LATA
    gr = list(LATA) + [2.95]
    for i in range(7):
        wy.append([7.2 + gr[i], 7.2 + gr[i + 1], "YEAR %d" % (i + 1), BIALY, 1.5, 470, "rok"])
    return wy


# ------------------------------------------------------------------ rysowanie
_pam = {}


def czc(px, plik=CZ):
    k = (px, plik)
    if k not in _pam:
        _pam[k] = ImageFont.truetype(plik, px)
    return _pam[k]


def lamanie(txt, f, szer):
    w, wiersz = [], ""
    for s in txt.split():
        n = (wiersz + " " + s).strip()
        if f.getlength(n) <= szer or not wiersz:
            wiersz = n
        else:
            w.append(wiersz)
            wiersz = s
    return w + [wiersz]


def napis(txt, kol, px, szer=930, kontur=0.10, plik=CZ, cien=0.55):
    """Obraz RGBA napisu z ciemnym konturem i miękkim cieniem."""
    k = (txt, kol, px, plik)
    if k in _pam:
        return _pam[k]
    f = czc(max(6, int(px * S)), plik)
    li = lamanie(txt, f, szer * S)
    wl = int(px * S * 1.02)
    m = int(px * S * 0.5)
    im = Image.new("RGBA", (int(max(f.getlength(q) for q in li)) + 2 * m, wl * len(li) + 2 * m), (0, 0, 0, 0))
    maska = Image.new("L", im.size, 0)
    dm = ImageDraw.Draw(maska)
    gr = max(1, int(px * S * kontur))
    for i, q in enumerate(li):
        x = (im.size[0] - f.getlength(q)) / 2
        dm.text((x, m + i * wl), q, font=f, fill=255, stroke_width=gr)
    c = cv2.GaussianBlur(np.asarray(maska), (0, 0), px * S * 0.12)
    ob = np.zeros((im.size[1], im.size[0], 4), np.uint8)
    ob[..., 3] = np.maximum((c * cien).astype(np.uint8), (np.asarray(maska) * 0.92).astype(np.uint8))
    ob[..., :3] = (8, 7, 12)
    im = Image.fromarray(ob, "RGBA")
    d = ImageDraw.Draw(im)
    for i, q in enumerate(li):
        x = (im.size[0] - f.getlength(q)) / 2
        d.text((x, m + i * wl), q, font=f, fill=kol + (255,))
    _pam[k] = im
    return im


def wklej(kl, im, cx, cy, sk=1.0, alfa=1.0, obrot=0.0):
    if sk != 1.0 or obrot:
        im = im.resize((max(1, int(im.size[0] * sk)), max(1, int(im.size[1] * sk))), Image.BICUBIC)
        if obrot:
            im = im.rotate(obrot, Image.BICUBIC, expand=True)
    if alfa < 1:
        im = im.copy()
        im.putalpha(im.getchannel("A").point(lambda v: int(v * alfa)))
    kl.alpha_composite(im, (int(cx * S - im.size[0] / 2), int(cy * S - im.size[1] / 2))) if 0 <= int(cx * S - im.size[0] / 2) and 0 <= int(cy * S - im.size[1] / 2) else kl.paste(im, (int(cx * S - im.size[0] / 2), int(cy * S - im.size[1] / 2)), im)


def tabliczka(kl, t, cx, cy, sk=1.0, alfa=1.0, rozsyp=0.0):
    """Tabliczka z gry nad głową babci: „GRANDMA  LV. 99” — migocze jak zakłócenie."""
    k = ("tab",)
    if k not in _pam:
        im = Image.new("RGBA", (int(560 * S), int(170 * S)), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((8 * S, 8 * S, 552 * S, 162 * S), 26 * S, fill=(12, 10, 20, 205), outline=(255, 74, 60, 255), width=max(1, int(6 * S)))
        f1, f2 = czc(int(46 * S)), czc(int(72 * S))
        d.text(((560 * S - f1.getlength("GRANDMA")) / 2, 24 * S), "GRANDMA", font=f1, fill=(255, 250, 240, 255))
        d.text(((560 * S - f2.getlength("LV. 99")) / 2, 76 * S), "LV. 99", font=f2, fill=(255, 74, 60, 255))
        _pam[k] = im
    im = _pam[k]
    if rozsyp:                                                             # rozjechane kanały i przesunięte pasy
        a = np.asarray(im).copy()
        r = np.random.default_rng(int(t * KL))
        for _ in range(5):
            y = int(r.integers(0, a.shape[0] - 6))
            a[y:y + int(26 * S) + 2] = np.roll(a[y:y + int(26 * S) + 2], int(r.normal(0, 40 * S * rozsyp)), axis=1)
        im = Image.fromarray(a, "RGBA")
    wklej(kl, im, cx, cy, sk, alfa)


# ------------------------------------------------------------------ obraz
# ekspozycja, gamma (rozjaśnienie cieni) — wyrównane po obejrzeniu tablicy klatek
KOREKTA = {1: (1.08, 0.92), 2: (1.06, 0.92), 3: (1.12, 0.90), 4: (1.02, 0.93), 5: (1.10, 0.92), 6: (1.15, 0.88), 7: (1.10, 0.90), 8: (1.12, 0.88), 9: (1.12, 0.88),
           10: (1.25, 0.84), 11: (1.18, 0.86), 12: (0.90, 1.02), 13: (0.93, 0.98), 14: (0.94, 0.99), 15: (1.18, 0.86), 16: (1.02, 0.94)}
_win = None
_ziarno = None


def gradacja(im, uj, f):
    global _win, _ziarno
    x = im.astype(np.float32) / 255.0
    eks, gam = KOREKTA.get(uj, (1, 1))
    x = np.power(np.clip(x * eks, 0, 1.5), gam)
    # poświata: jasne miejsca (płomienie, okna, błyski) rozlewają się miękko; cieplejsze niż źródło
    m = cv2.resize(x, (SZ // 6, WY // 6), interpolation=cv2.INTER_AREA)
    j = np.clip(m.max(axis=2, keepdims=True) - 0.62, 0, 1) * m
    b = cv2.GaussianBlur(j, (0, 0), 5 * S) * 0.9 + cv2.GaussianBlur(j, (0, 0), 20 * S) * 1.3
    x = x + cv2.resize(b, (SZ, WY), interpolation=cv2.INTER_LINEAR) * np.array([1.0, 0.86, 0.72], np.float32)
    # krzywa S, chłodne cienie i ciepłe światła
    lum = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    x = x + np.clip(0.45 - lum, 0, 1) * np.array([-0.030, 0.004, 0.040], np.float32) * np.clip(lum * 9, 0, 1) + np.clip(lum - 0.5, 0, 1) * np.array([0.05, 0.012, -0.05], np.float32)
    x = np.clip(x, 0, 1.4)
    x = x / (1 + np.maximum(0, x - 0.82) * 0.55)                           # miękkie światła
    x = np.clip(x, 0, 1)
    x = x * (1 - 0.30) + (x * x * (3 - 2 * x)) * 0.30
    lum = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    x = lum + (x - lum) * 1.10
    if _win is None:
        yy, xx = np.mgrid[0:WY, 0:SZ].astype(np.float32)
        r = np.sqrt(((xx / SZ - 0.5) / 0.78) ** 2 + ((yy / WY - 0.48) / 0.80) ** 2)
        _win = (1 - 0.42 * np.clip((r - 0.42) / 0.55, 0, 1) ** 1.8)[..., None]
        g = np.random.default_rng(1).normal(0, 1, (WY + 64, SZ + 64)).astype(np.float32)
        _ziarno = cv2.GaussianBlur(g, (0, 0), 0.8) * 1.6
    x = x * _win
    r = np.random.default_rng(f)
    oy, ox = r.integers(0, 64, 2)
    x = x + _ziarno[oy:oy + WY, ox:ox + SZ, None] * 0.011 * (1.2 - lum)
    return (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)


def ujecie(f):
    for n, a, b, _ in UJECIA:
        if int(round(a * KL)) <= f < int(round(b * KL)):
            return n, f - int(round(a * KL)) + 1
    return None, 0


def klatka(f):
    t = f / KL
    kat = A[0]
    uj, lk = ujecie(f)
    if uj:
        p = os.path.join(kat, "u%02d" % uj, "%04d.png" % lk)
        im = cv2.imread(p)
        if im is None:
            im = np.zeros((WY, SZ, 3), np.uint8)
        im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
        if im.shape[1] != SZ:
            im = cv2.resize(im, (SZ, WY), interpolation=cv2.INTER_LANCZOS4)
            if SZ >= 1000:                                                 # lekkie wyostrzenie po powiększeniu
                im = cv2.addWeighted(im, 1.35, cv2.GaussianBlur(im, (0, 0), 1.3), -0.35, 0)
        im = gradacja(im, uj, f)
    else:
        im = np.zeros((WY, SZ, 3), np.uint8)
    k = Image.fromarray(im).convert("RGBA")
    # --- znak serii
    if uj:
        wklej(k, napis("THE GATE TOOK MY DAD", BIALY, 38, kontur=0.09), 540, 236, 1, 0.80 if t > 3.1 else 0.0)
        wklej(k, napis("EP. 1", ZOLTY, 34, kontur=0.09), 540, 282, 1, 0.85 if t > 3.1 else 0.0)
        if t <= 3.3:                                                       # tytuł-hak od pierwszej klatki
            a = 1 - max(0.0, (t - 3.0) / 0.3)
            wklej(k, napis("THE GATE TOOK MY DAD", BIALY, 122, 900), 540, 375, 1 + 0.02 * t, max(0, a))
            wklej(k, napis("EP. 1", ZOLTY, 60), 540, 565, 1, max(0, a))
    for od, do, txt, kol, r, y, typ in PLAN:
        if not (od <= t < do):
            continue
        u = (t - od) * KL
        sk = {0: 0.82, 1: 1.07, 2: 1.03}.get(int(u), 1.0)
        cx, ob = 540, 0.0
        if typ == "odpuk":
            e = math.exp(-(t - od) / 0.10)
            sk = 1 + 0.45 * e
            i = T["odpuk"].index(min(T["odpuk"], key=lambda q: abs(q - od)))
            cx, y, ob = (400, 660, 540)[i] + 16 * e * math.sin(t * 90), (760, 900, 1060)[i] + 14 * e * math.cos(t * 77), (7, -6, 3)[i]
        elif typ == "puk":
            i = T["puk"].index(min(T["puk"], key=lambda q: abs(q - od)))
            cx, y, ob = (290, 470, 660)[i], (1150, 1215, 1160)[i], (6, -3, -7)[i]
        elif typ == "rok":
            sk = {0: 1.18, 1: 1.05}.get(int(u), 1.0)
        a = 1.0
        if typ in ("puk", "odpuk"):
            a = min(1.0, (do - t) / 0.12)
        wklej(k, napis(txt, kol, int(84 * r), 940), cx, y, sk, a, ob)
    # --- nuty kołysanki: tata przy bramie i potem gwizd zza bramy
    for poc, kon, cx, cy, gest in ((0.7, 6.6, 760, 800, 0.62), (52.8, 55.2, 560, 900, 0.50)):
        if poc <= t < kon and uj:
            for i in range(int((kon - poc) / gest)):
                q = t - poc - i * gest
                if 0 <= q < 1.5:
                    z = napis("\u266a" if i % 2 else "\u266b", (190, 240, 235) if poc < 10 else (255, 214, 140), 74, plik=CZ_NUTY, kontur=0.05)
                    wklej(k, z, cx + 60 * math.sin(i * 2.1) + 34 * math.sin(q * 3 + i), cy - 170 * q, 0.7 + 0.25 * q, 0.75 * min(1, q / 0.15) * max(0, 1 - q / 1.5), 10 * math.sin(q * 3 + i))
    # --- tabliczka z gry
    e = T["druty_stop"]
    if e + 0.30 <= t < e + 1.22 and uj == 5:
        q = int((t - e - 0.30) * KL)
        if q not in (2, 3, 7, 15):
            tabliczka(k, t, *TAB5, 1.0, 0.95, 1.0 if q in (0, 1, 4, 8, 14, 16, 17) else 0.0)
    if 55.75 <= t < 57.75 and uj == 16:
        q = int((t - 55.75) * KL)
        if q not in (1, 4, 5) and q < 44:
            tabliczka(k, t, *TAB16, 1.0, 0.95, 1.0 if q in (0, 2, 3, 6, 42, 43) else 0.0)
    # --- zakończenie na czerni
    if t >= 58.22:
        q = t - 58.22
        wklej(k, napis("WHY IS HE HIDING?", BIALY, 128, 900), 540, 860, {0: 0.9, 1: 1.05}.get(int(q * KL), 1.0), 1)
        if q > 0.42:
            wklej(k, napis("EP. 2 SOON", ZOLTY, 66), 540, 1110, 1, min(1, (q - 0.42) / 0.12))
    return np.asarray(k.convert("RGB"))


TAB5 = (560, 470)
TAB16 = (500, 520)
PLAN = plan_napisow()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if "--klatka" in A:
        i = A.index("--klatka")
        for s, p in zip(A[i + 1::2], A[i + 2::2]):
            Image.fromarray(klatka(int(round(float(s) * KL)))).save(p, quality=92)
        return
    f0, f1 = int(round(float(opcja("--od", "0")) * KL)), int(round(float(opcja("--do", str(CZAS))) * KL))
    wyj = A[1]
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (SZ, WY), "-r", str(KL), "-i", "-",
           "-ss", "%.4f" % (f0 / KL), "-i", os.path.join(M, "muzyka", "s1e1", "sciezka.wav"), "-t", "%.4f" % ((f1 - f0) / KL),
           "-c:v", "libx264", "-preset", "medium", "-crf", opcja("--crf", "17"), "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
           "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", wyj]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, creationflags=0x08000000)
    with Pool(int(opcja("--procesy", "3"))) as pula:
        for im in pula.imap(klatka, range(f0, f1), chunksize=4):
            p.stdin.write(im.tobytes())
    p.stdin.close()
    if p.wait():
        sys.exit("ffmpeg: błąd zapisu")
    print("gotowe:", wyj, "%.2f s" % ((f1 - f0) / KL))


if __name__ == "__main__":
    main()
