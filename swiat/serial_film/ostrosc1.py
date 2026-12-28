# -*- coding: utf-8 -*-
"""Czy któraś klatka nie jest rozmazana na tle sąsiednich (bez Blendera, ok. pół minuty na odcinek).

    ODC=5 python -B swiat/serial_film/ostrosc1.py <katalog klatek> [--film <gotowy.mp4>] [--prog 0.8] [--procesy 3]

Bez --film: ostrość każdej klatki PNG wobec ośmiu sąsiednich w tym samym fragmencie ujęcia. Spadek na 1–2 klatkach zwykle znaczy szarpnięcie
(głowa kiwa się przy każdej sylabie), dłuższy to szybki ruch, który ma prawo być rozmyty: takie miejsca trzeba obejrzeć. Rozmiar inny niż w reszcie = klatka podglądowa.
Z --film: ostrość każdej klatki filmu wobec jej klatki PNG. Spadek znaczy, że do montażu weszła klatka podglądowa albo kompresja zjadła szczegóły (najczęściej tuż przed cięciem).
Skąd się wzięło: w wersji do odsłuchu odcinka 5 ostatnie 12 klatek jednego ujęcia było z małego podglądu i Karol od razu to zobaczył (28.12.2026).
"""
import os
import subprocess
import sys
from multiprocessing import Pool

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = sys.argv[1:]
opcja = lambda n, d: A[A.index(n) + 1] if n in A else d


def ostrosc(szary):
    return float(np.abs(cv2.Laplacian(szary, cv2.CV_16S)).mean())


def klatka(p):
    im = cv2.imread(p, 0) if os.path.exists(p) else None
    return (np.nan, None) if im is None else (ostrosc(im), im.shape[::-1])


def zakresy(lista):
    w = []
    for k in lista:
        if w and w[-1][1] == k - 1:
            w[-1][1] = k
        else:
            w.append([k, k])
    return ", ".join(str(a) if a == b else "%d–%d" % (a, b) for a, b in w)


def spadki(v, prog):
    zle = []
    for i, x in enumerate(v):
        s = np.r_[v[max(0, i - 4):i], v[i + 1:i + 5]]
        s = s[~np.isnan(s)]
        if len(s) and not np.isnan(x) and x < prog * np.median(s):
            zle.append(i)
    return zle


def main():
    import kolejka
    kat, film, prog = A[0], opcja("--film", ""), float(opcja("--prog", "0.8"))
    plan = kolejka.plan()
    lista = [os.path.join(kat, "u%02d" % kn, "%04d.png" % (k + prz)) for _, n, prz, kn in plan for k in range(1, n + 1)]
    with Pool(int(opcja("--procesy", "3"))) as pula:
        wyn = pula.map(klatka, lista, 16)
    v, roz = np.array([w[0] for w in wyn]), [w[1] for w in wyn]
    typowy = max(set(r for r in roz if r), key=roz.count)
    if film:
        sz, wy = [int(x) for x in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", film],
                                                 capture_output=True, text=True).stdout.strip().split(",")[:2]]
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", film, "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
        f = []
        while len(f) < len(v):
            b = p.stdout.read(sz * wy)
            if len(b) < sz * wy:
                break
            f.append(ostrosc(np.frombuffer(b, np.uint8).reshape(wy, sz)))
        p.kill()
        v = np.array(f + [np.nan] * (len(v) - len(f))) / v
    i0 = ile = 0
    for nr, n, prz, kn in plan:
        x, r = v[i0:i0 + n], roz[i0:i0 + n]
        if np.isnan(x).all():
            print("ujęcie %2d (część %d): nie ma klatek" % (kn, nr))
        else:
            z = [k + 1 + prz for k in (np.flatnonzero(x < prog * np.nanmedian(x)) if film else spadki(x, prog))]
            inny = [k + 1 + prz for k in range(n) if r[k] and r[k] != typowy]
            brak = int(np.isnan(x).sum())
            ile += len(z) + len(inny)
            print("ujęcie %2d (część %d), klatki %d–%d: ostrość %.2f–%.2f%s%s%s" % (kn, nr, prz + 1, prz + n, np.nanmin(x), np.nanmax(x), ", brakuje %d" % brak if brak else "",
                  ", MNIEJ OSTRE: " + zakresy(z) if z else "", ", INNY ROZMIAR: " + zakresy(inny) if inny else ""))
        i0 += n
    print("klatek do obejrzenia:", ile)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
