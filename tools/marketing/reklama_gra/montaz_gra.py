#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Montaż reklamy z nagrań gry (60 kl./s, 1080 × 1920). Lista cięć i napisy: moduł edl.py (UJECIA, PLAN, CZAS, SCIEZKA),
a dla innego filmu moduł ze zmiennej BC_EDL (np. BC_EDL=klip_beben).

    python -B montaz_gra.py <wyjscie.mp4> [--klatka s plik.jpg …] [--od s] [--do s] [--procesy 3] [--bez-dzwieku]
Czas źródła liczy się z paska czasu u dołu nagrania (24 pola: biel, 22 bity ms zegara gry, czerń), więc cięcia trafiają
w zdarzenia z dziennika niezależnie od opóźnienia nagrywarki.
"""
import importlib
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
sys.path.insert(0, TU)
REPO = os.environ.get("BC_REPO") or os.path.abspath(os.path.join(TU, "..", "..", ".."))
M = os.path.join(os.environ["LOCALAPPDATA"], "BlockyCrycket", "marketing")
NAGR = os.path.join(M, "nagrania", "outnow")
ROB = os.path.join(M, "robocze", "reklama_gra")       # kawałki filmu i tabele barw: poza repozytorium
os.makedirs(ROB, exist_ok=True)
KL, SZ, WY = 60, 1080, 1920
EDL = os.environ.get("BC_EDL", "edl")
CZ = os.path.join(REPO, "assets", "fonts", "LuckiestGuy-Regular.ttf")
LOGO = os.path.join(REPO, "assets", "processed", "LogoCatcraftia.png")
BIALY, ZOLTY, CZERW, NIEB = (255, 250, 240), (255, 214, 64), (255, 84, 66), (140, 226, 255)
NW = 0x08000000 if os.name == "nt" else 0
_f, _n, _prz, _win = {}, {}, {}, None
# Studio zapisuje barwy macierzą BT.709 bez oznaczenia w pliku; ffmpeg zakłada wtedy BT.601 i rudy kot wychodzi oliwkowy
BARWY = "scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24"
# kopie „…c” (bez płatków śniegu) powstały z odczytu BT.601 i zapisu BT.709, więc najpierw cofamy tę zamianę
BARWY_C = "scale=in_color_matrix=bt709:in_range=tv:out_color_matrix=bt601:out_range=tv,format=yuv444p,"


# ---------------------------------------------------------------- źródła
def info(plik):
    """(szerokość, wysokość, pts[], ms[]) — z pamięcią podręczną obok pliku."""
    p = os.path.join(NAGR, plik + ".mp4")
    c = os.path.join(NAGR, plik + ".npz")
    if os.path.isfile(c) and os.path.getmtime(c) >= os.path.getmtime(p):
        z = np.load(c)
        return int(z["w"]), int(z["h"]), z["pts"], z["ms"]
    w, h = [int(x) for x in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", p],
                                           capture_output=True, text=True, creationflags=NW).stdout.strip().split(",")[:2]]
    t = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time", "-of", "csv=p=0", p],
                       capture_output=True, text=True, creationflags=NW).stdout
    pts = np.array(sorted(float(x.strip().strip(",")) for x in t.split() if x.strip().strip(",")))
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", "crop=%d:2:0:%d,format=gray" % (w, h - 7), "-fps_mode", "passthrough", "-f", "rawvideo", "-"],
                       capture_output=True, creationflags=NW).stdout
    a = np.frombuffer(b, np.uint8).reshape(-1, 2, w).mean(axis=1)
    x = ((np.arange(24) + 0.5) * w / 24).astype(int)
    v = a[:, x] > 128
    ms = np.zeros(len(a), np.int64)
    for i in range(22):
        ms += v[:, 22 - i].astype(np.int64) << i
    zle = ~(v[:, 0] & ~v[:, 23])
    ms[zle] = -1
    n = min(len(pts), len(ms))
    pts, ms = pts[:n], ms[:n]
    np.savez(c, w=w, h=h, pts=pts, ms=ms)
    return w, h, pts, ms


def dziennik(plik):
    with open(os.path.join(NAGR, plik + ".json"), encoding="utf-8") as f:
        d = json.load(f)["dziennik"]
    return [(t % 4194304, n, (x or {}) if not isinstance(x, str) else x) for t, n, x in [(q + [None])[:3] for q in d]]


def ev(plik, nazwa, nr=0, **war):
    """ms zegara gry nr-tego zdarzenia o tej nazwie (np. ev('ko_1', 'cios', 0, kto='wrog'))."""
    w = [t for t, n, d in dziennik(plik) if n == nazwa and all((d or {}).get(k) == v for k, v in war.items())]
    return w[nr]


# ---------------------------------------------------------------- napisy
def czc(px):
    if px not in _f:
        _f[px] = ImageFont.truetype(CZ, px)
    return _f[px]


def napis(txt, kol, px, kontur=0.11, cien=0.55, gradient=None, linie=1.0):
    txt = txt.upper()
    k = (txt, kol, px, kontur, gradient)
    if k in _n:
        return _n[k]
    f = czc(px)
    li = txt.split("\n")
    wl = int(px * 1.02 * linie)
    m = int(px * 0.55)
    im = Image.new("L", (int(max(f.getlength(q) for q in li)) + 2 * m, wl * len(li) + 2 * m), 0)
    dm = ImageDraw.Draw(im)
    gr = max(2, int(px * kontur))
    for i, q in enumerate(li):
        dm.text(((im.size[0] - f.getlength(q)) / 2, m + i * wl), q, font=f, fill=255, stroke_width=gr)
    mk = np.asarray(im)
    dol = np.roll(mk, int(px * 0.06), axis=0)
    c = cv2.GaussianBlur(mk, (0, 0), px * 0.12)
    ob = np.zeros(mk.shape + (4,), np.uint8)
    ob[..., 3] = np.maximum((c * cien).astype(np.uint8), np.maximum(mk, dol))
    ob[..., :3] = (18, 16, 40)
    w = Image.fromarray(ob, "RGBA")
    wyp = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(wyp)
    for i, q in enumerate(li):
        d.text(((im.size[0] - f.getlength(q)) / 2, m + i * wl), q, font=f, fill=255)
    kolor = Image.new("RGBA", im.size, kol + (255,))
    if gradient:
        yy = np.linspace(0, 1, im.size[1])[:, None]
        g = np.zeros((im.size[1], im.size[0], 4), np.uint8)
        for ch in range(3):
            g[..., ch] = (kol[ch] * (1 - yy) + gradient[ch] * yy).astype(np.uint8)
        g[..., 3] = 255
        kolor = Image.fromarray(g, "RGBA")
    w.paste(kolor, (0, 0), wyp)
    _n[k] = w
    return w


def wklej(kl, im, cx, cy, sk=1.0, alfa=1.0, obrot=0.0):
    if abs(sk - 1) > 1e-3:
        im = im.resize((max(1, int(im.size[0] * sk)), max(1, int(im.size[1] * sk))), Image.BICUBIC)
    if obrot:
        im = im.rotate(obrot, Image.BICUBIC, expand=True)
    if alfa < 0.999:
        im = im.copy()
        im.putalpha(im.getchannel("A").point(lambda v: int(v * alfa)))
    kl.paste(im, (int(cx - im.size[0] / 2), int(cy - im.size[1] / 2)), im)


# ---------------------------------------------------------------- obraz
def barwa(x, eks=1.0, gam=1.12, nas=1.16):
    """Korekta barw (x: liczby 0…1): cienie chłodniejsze, światła cieplejsze, miękkie ramię, nasycenie."""
    x = np.power(np.clip(x * eks, 0, 1.4), gam)
    lum = (x @ np.array([0.2126, 0.7152, 0.0722]))[..., None]
    x = x + np.clip(0.42 - lum, 0, 1) * np.array([-0.018, 0.002, 0.030]) + np.clip(lum - 0.55, 0, 1) * np.array([0.04, 0.012, -0.03])
    x = np.clip(x, 0, 1)
    x = x * 0.66 + (x * x * (3 - 2 * x)) * 0.34
    lum = (x @ np.array([0.2126, 0.7152, 0.0722]))[..., None]
    return np.clip(lum + (x - lum) * nas, 0, 1)


def kostka(kolor):
    """Korekta barw jako plik .cube dla ffmpeg (liczy się przy odczycie, na wielu wątkach)."""
    n = 33
    naz = "gra3_%s.cube" % "_".join("%s%g" % kv for kv in sorted(kolor.items())) if kolor else "gra3.cube"
    p = os.path.join(ROB, naz)
    if not os.path.isfile(p):
        g = np.linspace(0, 1, n)
        b, gg, r = np.meshgrid(g, g, g, indexing="ij")
        w = barwa(np.stack([r, gg, b], -1), **kolor).reshape(-1, 3)
        tmp = p + ".%d" % os.getpid()
        with open(tmp, "w", encoding="ascii") as f:
            f.write("LUT_3D_SIZE %d\n" % n + "\n".join("%.5f %.5f %.5f" % tuple(q) for q in w) + "\n")
        os.replace(tmp, p)
    return naz


def poswiata(im):
    """Miękki blask jasnych miejsc i winieta."""
    global _win
    m = cv2.resize(im, (SZ // 6, WY // 6), interpolation=cv2.INTER_AREA).astype(np.float32)
    j = np.clip((m.min(axis=2, keepdims=True) * 0.5 + m.max(axis=2, keepdims=True) * 0.5 - 205) / 50.0, 0, 1) * m * 0.17
    b = cv2.GaussianBlur(j, (0, 0), 6) * 0.55 + cv2.GaussianBlur(j, (0, 0), 22) * 0.55
    im = cv2.add(im, cv2.resize(np.clip(b, 0, 255).astype(np.uint8), (SZ, WY), interpolation=cv2.INTER_LINEAR))
    if _win is None:
        yy, xx = np.mgrid[0:WY, 0:SZ].astype(np.float32)
        r = np.sqrt(((xx / SZ - 0.5) / 0.80) ** 2 + ((yy / WY - 0.48) / 0.82) ** 2)
        w = 1 - 0.20 * np.clip((r - 0.44) / 0.55, 0, 1) ** 1.8
        _win = np.repeat(w[..., None], 3, 2).astype(np.float32)
    return cv2.multiply(im, _win, dtype=cv2.CV_8U)


def ms_zrodla(u, t):
    """Czas źródła (ms zegara gry) dla chwili t reklamy: klucze [(t, ms)…] albo początek i tempo."""
    k = u.get("klucze")
    if k:
        if t <= k[0][0]:
            return k[0][1]
        for (a, x), (b, y) in zip(k, k[1:]):
            if t <= b:
                return x + (y - x) * (t - a) / (b - a)
        return k[-1][1] + (t - k[-1][0]) * 1000
    return u["ms"] + (t - u["od"]) * 1000 * u.get("tempo", 1.0)


def przesuniecie(u, ms, t):
    """Do ±9 ms: ustawia takt filmu na klatkach nagrania, żeby jak najmniej klatek trzeba było liczyć (tylko w tempie zbliżonym do 1)."""
    k = u.get("klucze")
    if not k:
        return 0.0
    for (a, x), (b, y) in zip(k, k[1:]):
        if a - 1e-9 <= t <= b or b == k[-1][0]:
            tempo = (y - x) / (b - a) / 1000
            if not 0.97 <= tempo <= 1.03:
                return 0.0
            if (id(u), a) not in _prz:
                v = ms[ms >= 0]
                v = v[(v >= min(x, y)) & (v <= max(x, y))]
                f = np.exp(2j * np.pi * (v - x) / (1000 / 60.0)).mean() if len(v) else 1
                _prz[(id(u), a)] = float(np.angle(f) / (2 * np.pi) * 1000 / 60.0) if abs(f) > 0.4 else 0.0
            return _prz[(id(u), a)]
    return 0.0


def kadr(im, u, t, h_uz):
    """Przycięcie i zbliżenie: kadr = [(t, cx, cy, zoom)…] w ułamkach obrazu; wstrząs i ukłucia zoomu z listy „ciosy”."""
    h, w = h_uz, im.shape[1]
    cx, cy, z = 0.5, 0.5, 1.0
    k = u.get("kadr")
    if k:
        if t <= k[0][0]:
            cx, cy, z = k[0][1:]
        elif t >= k[-1][0]:
            cx, cy, z = k[-1][1:]
        else:
            for a, b in zip(k, k[1:]):
                if a[0] <= t <= b[0]:
                    q = (t - a[0]) / max(1e-6, b[0] - a[0])
                    q = q * q * (3 - 2 * q)
                    cx, cy, z = [a[i] + (b[i] - a[i]) * q for i in (1, 2, 3)]
                    break
    dx = dy = 0.0
    for tc, sila in u.get("ciosy", ()):
        d = t - tc
        if 0 <= d < 0.6:
            e = math.exp(-d * 9)
            z *= 1 + 0.05 * sila * e
            dx += 16 * sila * e * math.sin(d * 95)
            dy += 13 * sila * e * math.cos(d * 83)
    baza = max(SZ / w, WY / h) * z
    kw, kh = SZ / baza, WY / baza
    x = min(max(cx * w - kw / 2, 0), w - kw)
    y = min(max(cy * h - kh / 2, 0), h - kh)
    x = min(max(x + dx / baza, 0), w - kw)
    y = min(max(y + dy / baza, 0), h - kh)
    mac = np.array([[baza, 0, -x * baza], [0, baza, -y * baza]], np.float32)
    return cv2.warpAffine(im[:h], mac, (SZ, WY), flags=cv2.INTER_CUBIC if baza > 0.8 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)


def ujecie(e, t):
    for i, u in enumerate(e.UJECIA):
        if u["od"] <= t < u["do"] - 1e-6:
            return i, u
    return len(e.UJECIA) - 1, e.UJECIA[-1]


class Zrodlo:
    """Klatki jednego ujęcia czytane po kolei; pamięta bieżącą i następną (do klatek pośrednich)."""

    def __init__(self, plik, i0, kolor):
        self.w, self.h, self.pts, self.ms = info(plik)
        self.ok = np.where(self.ms >= 0)[0]
        self.i = i0
        self.p = subprocess.Popen(["ffmpeg", "-v", "fatal", "-ss", "%.5f" % max(0, self.pts[i0] - 0.004), "-i", os.path.join(NAGR, plik + ".mp4"),
                                   "-vf", BARWY_C * plik.endswith("c") + BARWY + (",lut3d=file=%s:interp=trilinear" % kostka(kolor) if kolor is not None else ""), "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                  stdout=subprocess.PIPE, creationflags=NW, bufsize=self.w * self.h * 3, cwd=ROB)
        self.buf = {i0: self._czytaj()}
        self.para = None

    def _czytaj(self):
        b = self.p.stdout.read(self.w * self.h * 3)
        return np.frombuffer(b, np.uint8).reshape(self.h, self.w, 3) if len(b) == self.w * self.h * 3 else None

    def daj(self, i):
        while self.i < i:
            n = self._czytaj()
            if n is None:
                break
            self.i += 1
            self.buf[self.i] = n
            for k in [k for k in self.buf if k < self.i - 3]:
                del self.buf[k]
        return self.buf.get(i, self.buf[max(self.buf)])

    def chwila(self, x, maks=None, gora=0.0):
        """Obraz w chwili x (ms zegara gry): klatka z nagrania albo pośrednia; maks = największy średni ruch (px), przy którym liczymy pośrednie;
        gora = górna część kadru (ułamek), w której zostają prawdziwe klatki (wyskakujący napis gry w klatce pośredniej się rozmazuje)."""
        import plynnosc
        v = self.ms[self.ok]
        j = int(np.searchsorted(v, x, side="right")) - 1
        if j < 0 or j >= len(v) - 1:
            return self.daj(int(self.ok[min(max(j, 0), len(v) - 1)]))
        i0, i1, d = int(self.ok[j]), int(self.ok[j + 1]), float(v[j + 1] - v[j])
        q = (x - v[j]) / max(d, 1.0)
        if q * d < 4.5 or d < 22 and q < 0.5:
            return self.daj(i0)
        if (1 - q) * d < 4.5 or d < 22 or d > 130:
            return self.daj(i1 if q >= 0.5 else i0)
        a = self.daj(i0)
        b = self.daj(i1)
        hp = self.h - 14
        if self.para is None or self.para[0] != i0:
            pr = plynnosc.przeplyw(a[:hp], b[:hp])
            self.para = (i0, pr, float(np.sqrt((pr[0] ** 2).sum(-1)).mean()) / plynnosc.SK)
        if maks and self.para[2] > maks:
            return a if q < 0.5 else b
        r, self.zauf = plynnosc.posrednia(a[:hp], b[:hp], self.para[1], q)
        if gora:
            k = int(hp * gora)
            m = np.clip((k - np.arange(k, dtype=np.float32)) / 60, 0, 1)[:, None, None]
            r = r.copy()
            r[:k] = np.rint((a if q < 0.5 else b)[:k] * m + r[:k] * (1 - m)).astype(np.uint8)
        return r

    def koniec(self):
        self.p.kill()


def indeks(ms, x):
    ok = np.where(ms >= 0)[0]
    j = np.searchsorted(ms[ok], x)
    j = min(max(j, 0), len(ok) - 1)
    if j > 0 and abs(ms[ok[j - 1]] - x) <= abs(ms[ok[j]] - x):
        j -= 1
    return int(ok[j])


def klatka(e, u, z, t):
    if z is None:
        im = np.zeros((WY, SZ, 3), np.uint8)
    else:
        im = z.chwila(ms_zrodla(u, t) + przesuniecie(u, z.ms, t), u.get("maks_ruch"), u.get("gora", 0) if t >= u["od"] + 0.5 else 0) if u.get("plynnie", True) else z.daj(indeks(z.ms, ms_zrodla(u, t)))
        im = kadr(im, u, t, z.h - 14)
    im = poswiata(im)
    k = Image.fromarray(im).convert("RGBA")
    e.nakladki(sys.modules[__name__], k, t, u)
    r = np.asarray(k.convert("RGB"))
    for tb, sila, czas in getattr(e, "BLYSKI", ()):
        if 0 <= t - tb < czas:
            q = sila * (1 - (t - tb) / czas)
            r = cv2.addWeighted(r, 1 - q, r, 0, 255 * q)
    return r


def zrodlo(u, t):
    if not u.get("plik"):
        return None
    ms = info(u["plik"])[3]
    return Zrodlo(u["plik"], max(0, indeks(ms, ms_zrodla(u, t)) - 2), u.get("kolor", {}))


def kawalek(arg):
    f0, f1, cel = arg
    e = importlib.import_module(EDL)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (SZ, WY), "-r", str(KL), "-i", "-",
           "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", cel]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, creationflags=NW)
    z, nr = None, None
    for f in range(f0, f1):
        t = f / KL
        i, u = ujecie(e, t)
        if i != nr:
            if z:
                z.koniec()
            z, nr = zrodlo(u, t), i
        p.stdin.write(klatka(e, u, z, t).tobytes())
    if z:
        z.koniec()
    p.stdin.close()
    return p.wait()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    e = importlib.import_module(EDL)
    a = sys.argv[1:]
    if "--klatka" in a:
        i = a.index("--klatka")
        for s, p in zip(a[i + 1::2], a[i + 2::2]):
            t = float(s)
            _, u = ujecie(e, t)
            z = zrodlo(u, t)
            Image.fromarray(klatka(e, u, z, t)).save(p, quality=90)
            if z:
                z.koniec()
        return
    od = float(a[a.index("--od") + 1]) if "--od" in a else 0.0
    do = float(a[a.index("--do") + 1]) if "--do" in a else e.CZAS
    n = int(a[a.index("--procesy") + 1]) if "--procesy" in a else 3
    for u in e.UJECIA:
        if u.get("plik"):
            info(u["plik"])
    f0, f1 = int(round(od * KL)), int(round(do * KL))
    ciecia = sorted({f0, f1} | {int(round(u["od"] * KL)) for u in e.UJECIA if f0 < u["od"] * KL < f1})
    tmp = os.path.join(ROB, "_kaw" + ("" if EDL == "edl" else "_" + EDL))
    os.makedirs(tmp, exist_ok=True)
    zad = [(x, y, os.path.join(tmp, "k_%05d_%05d.mp4" % (x, y))) for x, y in zip(ciecia, ciecia[1:])]
    # --tylko 10.9-12,33-37: tylko kawałki z tych zakresów, reszta z poprzedniego przebiegu
    zak = [[float(v) * KL for v in q.split("-")] for q in a[a.index("--tylko") + 1].split(",")] if "--tylko" in a else None
    rob = [z for z in zad if zak is None or not os.path.isfile(z[2]) or any(z[0] < q[1] and z[1] > q[0] for q in zak)]
    with Pool(n) as pula:
        if any(pula.map(kawalek, rob, chunksize=1)):
            sys.exit("ffmpeg: błąd zapisu kawałka")
    lista = os.path.join(tmp, "lista.txt")
    with open(lista, "w", encoding="utf-8") as f:
        f.write("".join("file '%s'\n" % z[2].replace("\\", "/") for z in zad))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista]
    if "--bez-dzwieku" not in a:
        cmd += ["-ss", "%.4f" % od, "-i", e.SCIEZKA, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "256k"]
    cmd += ["-t", "%.4f" % ((f1 - f0) / KL), "-c:v", "copy", "-movflags", "+faststart", a[0]]
    if subprocess.run(cmd, creationflags=NW).returncode:
        sys.exit("ffmpeg: błąd łączenia")
    print("gotowe:", a[0], "%.2f s" % ((f1 - f0) / KL))


if __name__ == "__main__":
    main()
