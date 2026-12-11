# -*- coding: utf-8 -*-
"""Biżuteria (D-271): tnie arkusz szkatułek i woreczków (2 rzędy po 3: Las, Bagno, Dżungla) na 6 plików.

    python tools/bizuteria_szkatulki.py

Tło arkusza ma rozmyte „duchy” z obrazu wzorcowego, więc zwykły flood od krawędzi nie wystarcza. Kształt przedmiotu =
obszar zamknięty czarnym obrysem: ciemne piksele (obrys) → wypełnienie dziur → największa bryła; poza nią przezroczyste.
Wynik: assets/processed/Bizuteria/BizSzkatulka{Las,Bagno,Dzungla}.png, BizWorek{…}.png (+ @128, @64) i _podglad_szkatulki.jpg.
"""
import os

import numpy as np
from PIL import Image
from scipy import ndimage

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RAW = os.path.join(REPO, "assets", "raw", "Bizuteria", "szkatulki_v1.png")
OUT = os.path.join(REPO, "assets", "processed", "Bizuteria")
NAZWY = (("BizSzkatulkaLas", "BizSzkatulkaBagno", "BizSzkatulkaDzungla"),
         ("BizWorekLas", "BizWorekBagno", "BizWorekDzungla"))
ROZMIAR = 512


def wytnij(kom):
    a = np.asarray(kom.convert("RGB")).astype(np.int32)
    lum = (a[..., 0] * 299 + a[..., 1] * 587 + a[..., 2] * 114) // 1000
    obrys = lum < 70
    obrys = ndimage.binary_closing(obrys, iterations=2)
    pelny = ndimage.binary_fill_holes(obrys)
    etyk, n = ndimage.label(pelny)
    if n == 0:
        raise SystemExit("brak obiektu w komórce")
    rozm = ndimage.sum(pelny, etyk, range(1, n + 1))
    maska = etyk == (int(np.argmax(rozm)) + 1)
    maska = ndimage.binary_fill_holes(maska)
    ys, xs = np.where(maska)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    rgba = np.dstack([a.astype(np.uint8), (maska * 255).astype(np.uint8)])[y0:y1, x0:x1]
    im = Image.fromarray(rgba, "RGBA")
    bok = int(max(im.size) * 1.06)
    kw = Image.new("RGBA", (bok, bok), (0, 0, 0, 0))
    kw.paste(im, ((bok - im.width) // 2, (bok - im.height) // 2))
    return kw.resize((ROZMIAR, ROZMIAR), Image.LANCZOS)


def main():
    os.makedirs(OUT, exist_ok=True)
    ark = Image.open(RAW)
    W, H = ark.size
    cw, ch = W / 3, H / 2
    pod = Image.new("RGB", (6 * 200, 200), (225, 238, 250))
    k = 0
    for r, rzad in enumerate(NAZWY):
        for c, nazwa in enumerate(rzad):
            kom = ark.crop((int(c * cw), int(r * ch), int((c + 1) * cw), int((r + 1) * ch)))
            im = wytnij(kom)
            im.save(os.path.join(OUT, nazwa + ".png"))
            for n in (128, 64):
                im.resize((n, n), Image.LANCZOS).save(os.path.join(OUT, "%s@%d.png" % (nazwa, n)))
            t = im.resize((190, 190), Image.LANCZOS)
            pod.paste(t, (k * 200 + 5, 5), t)
            k += 1
            print("ok", nazwa)
    pod.save(os.path.join(OUT, "_podglad_szkatulki.jpg"), quality=88)


if __name__ == "__main__":
    main()
