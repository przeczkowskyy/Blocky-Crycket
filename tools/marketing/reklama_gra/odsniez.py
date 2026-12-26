#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Usuwa z ujęcia duże płatki śniegu tuż przed kamerą (cząstki gry): odsniez.py <ujęcie> <od ms> <do ms> [min. średnica px] [--podglad plik.jpg]
Płatek = płaskie, prawie białe koło, którego chwilę wcześniej i później w tym miejscu nie ma. W jego miejsce wchodzi tło policzone
przepływem optycznym z najbliższych czystych klatek przed i po. Wynik: <ujęcie>c.mp4 z tym samym paskiem czasu i dziennikiem."""
import json, os, shutil, subprocess, sys
import cv2
import numpy as np
import edl as e
import montaz_gra as mg
import plynnosc as pl

PASEK = 14


def klatki(plik):
    w, h, pts, ms = mg.info(plik)
    p = subprocess.Popen(["ffmpeg", "-v", "fatal", "-i", os.path.join(mg.NAGR, plik + ".mp4"), "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         stdout=subprocess.PIPE, creationflags=mg.NW, bufsize=w * h * 3)
    while True:
        b = p.stdout.read(w * h * 3)
        if len(b) < w * h * 3:
            return
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3)


def biale(im):
    mn, mx = im.min(2).astype(np.int16), im.max(2).astype(np.int16)
    return ((mn > 226) & (mx - mn < 22)).astype(np.uint8)


def platki(kl, i, dmin):
    """Maska płatków na klatce i (pełna rozdzielczość, bez paska czasu)."""
    h = kl[i].shape[0] - PASEK
    b = biale(kl[i][:h])
    stale = np.zeros_like(b)
    n = 0
    for k in (-5, -4, 4, 5):
        if 0 <= i + k < len(kl):
            stale += biale(kl[i + k][:h])
            n += 1
    kand = (b & (stale <= n // 4)).astype(np.uint8)
    kand = cv2.morphologyEx(kand, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    # margines z białym brzegiem, żeby otwarcie nie zjadało płatków uciętych kadrem
    z = int(dmin * 0.32)
    d = cv2.copyMakeBorder(kand, 2 * z, 2 * z, 2 * z, 2 * z, cv2.BORDER_REPLICATE)
    kand = cv2.morphologyEx(d, cv2.MORPH_OPEN, pl._kolo(z))[2 * z:-2 * z, 2 * z:-2 * z].copy()
    ile, et, st, sr = cv2.connectedComponentsWithStats(kand)
    maska, opis = np.zeros_like(b), []
    for j in range(1, ile):
        x, y, w, hh, pole = st[j]
        (cx, cy), r = cv2.minEnclosingCircle(np.argwhere(et == j)[:, ::-1].astype(np.float32))
        if x <= 1 or y <= 1 or x + w >= b.shape[1] - 1 or y + hh >= b.shape[0] - 1:
            # płatek ucięty brzegiem kadru: koło dopasowane do widocznego łuku
            kon = max(cv2.findContours((et == j).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)[:, 0, :].astype(np.float64)
            kon = kon[(kon[:, 0] > 3) & (kon[:, 1] > 3) & (kon[:, 0] < b.shape[1] - 4) & (kon[:, 1] < b.shape[0] - 4)]
            if len(kon) > 40:
                M = np.c_[2 * kon, np.ones(len(kon))]
                u = np.linalg.lstsq(M, (kon ** 2).sum(1), rcond=None)[0]
                rr = np.sqrt(max(1.0, u[2] + u[0] ** 2 + u[1] ** 2))
                bl = np.abs(np.hypot(kon[:, 0] - u[0], kon[:, 1] - u[1]) - rr)
                if np.median(bl) < 0.03 * rr + 2 and rr < 700:
                    cx, cy, r = u[0], u[1], rr
        if 2 * r < dmin:
            continue
        kolo = np.zeros_like(b)
        cv2.circle(kolo, (int(round(cx)), int(round(cy))), int(round(r)), 1, -1)
        wyp = pole / max(1, kolo.sum())                                   # ile z koła (w kadrze) jest białe
        if wyp > 0.72:
            cv2.circle(maska, (int(round(cx)), int(round(cy))), int(round(r * 1.05 + 7)), 1, -1)
            opis.append((int(cx), int(cy), int(2 * r), round(float(wyp), 2)))
    return maska, opis


def main():
    plik, od, do = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    dmin = float(sys.argv[4]) if len(sys.argv) > 4 and not sys.argv[4].startswith("--") else 60
    w, h, pts, ms = mg.info(plik)
    i0, i1 = mg.indeks(ms, e.r(plik, od)), mg.indeks(ms, e.r(plik, do))
    t0 = e._t0[plik]
    kl = list(klatki(plik))
    m = {}
    for i in range(i0, i1 + 1):
        maska, opis = platki(kl, i, dmin)
        if opis:
            m[i] = maska
            print(i, ms[i] - t0, opis)
    # koła podane ręcznie: --kolo ms:cx:cy:srednica (np. płatek ledwie wystający zza brzegu)
    for k, x in enumerate(sys.argv):
        if x == "--kolo":
            q, cx, cy, d = [float(v) for v in sys.argv[k + 1].split(":")]
            i = mg.indeks(ms, e.r(plik, q))
            m[i] = m.get(i, np.zeros((h - PASEK, w), np.uint8)).copy()
            cv2.circle(m[i], (int(cx), int(cy)), int(d / 2 * 1.05 + 7), 1, -1)
    m = dict(sorted(m.items()))
    zero = np.zeros((h - PASEK, w), np.uint8)
    wyn, pog = {}, []
    for i, maska in m.items():
        rob = kl[i].copy()
        a = i - 1
        while a > 0 and (m.get(a, zero) & maska).any():
            a -= 1
        b = i + 1
        while b < len(kl) - 1 and (m.get(b, zero) & maska).any():
            b += 1
        A, B = kl[a][:h - PASEK], kl[b][:h - PASEK]
        q = (ms[i] - ms[a]) / max(1, ms[b] - ms[a])
        r, z = pl.posrednia(A, B, pl.przeplyw(A, B), q, prog=0.0)
        mk = cv2.GaussianBlur(maska.astype(np.float32), (0, 0), 3)
        mk = np.maximum(mk, cv2.erode(maska, np.ones((5, 5), np.uint8)).astype(np.float32))
        rob[:h - PASEK] = cv2.blendLinear(r, np.ascontiguousarray(rob[:h - PASEK]), mk, 1 - mk)
        wyn[i] = rob
        pog.append((i, a, b, z))
    print("oczyszczone klatki:", len(wyn), [(int(ms[i] - t0), int(ms[a] - t0), int(ms[b] - t0), round(z, 2)) for i, a, b, z in pog])
    if "--podglad" in sys.argv and wyn:
        S = 220
        f = lambda im: cv2.resize(im, (S, int(S * im.shape[0] / im.shape[1])), interpolation=cv2.INTER_AREA)
        wyb = list(wyn)[:18]
        wier = [np.hstack([np.vstack([f(kl[i]), f(wyn[i])]) for i in wyb[k:k + 9]]) for k in range(0, len(wyb), 9)]
        sz = max(x.shape[1] for x in wier)
        wier = [np.pad(x, ((0, 0), (0, sz - x.shape[1]), (0, 0))) for x in wier]
        cv2.imwrite(sys.argv[sys.argv.index("--podglad") + 1], cv2.cvtColor(np.vstack(wier), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 86])
    if "--zapis" in sys.argv:
        cel = os.path.join(mg.NAGR, plik + "c")
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (w, h), "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "fast",
                              "-crf", "10", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", cel + ".mp4"], stdin=subprocess.PIPE, creationflags=mg.NW)
        for i, k in enumerate(kl):
            p.stdin.write(wyn.get(i, k).tobytes())
        p.stdin.close()
        p.wait()
        shutil.copy(os.path.join(mg.NAGR, plik + ".json"), cel + ".json")
        w2, h2, pts2, ms2 = mg.info(plik + "c")
        print("zapisane:", cel + ".mp4", "klatek", len(ms2), "zgodnych czasów", int((ms2 == ms[:len(ms2)]).sum()))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
