# -*- coding: utf-8 -*-
"""Biżuteria Gór (21.12.2026, Paweł: „wdróżmy nowe amulety do gry”): z arkusza Higgsfield
`assets/refs/przedmioty_gory/gory_bizuteria.jpg` (4 x 3, ostatnia komórka drugiego rzędu pusta) robi 11 ikon
`BizN16..N19`, `BizP15..P17`, `BizT16..T19` tak jak tools/bizuteria_ikony_pustynia.py: kształty z arkusza, wycięcie
tła, trim, kwadrat 512 + @128 / @64 (tools/process_image.py), zamknięte białe oczka (dziury).

Poprawki z `assets/refs/przedmioty_gory/CZYTAJ.md`:
  - poświaty i iskry (Sopel Yeti, Złoty Koci Dzwoneczek z tęczą i iskierką, blask kamienia Karabińczyka) — zostaje tylko
    to, co leży wewnątrz czarnego obrysu przedmiotu (maska z wypełnionego obrysu); w grze blask robią cząsteczki;
  - Kompas: litery N, E, S, W na tarczy wymazane (zero tekstu w grafikach) — inpainting ciemnych pikseli w okienkach liter.

    python tools/bizuteria_ikony_gory.py            # tnie, obrabia, robi planszę _podglad_gory.jpg
    python tools/bizuteria_ikony_gory.py --podglad  # tylko plansza
"""
import os
import subprocess
import sys
import tempfile

import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(TU)
sys.path.insert(0, TU)
import bizuteria_ikony as BI  # noqa: E402  (dziury)
from bizuteria_ikony_pustynia import ksztalty_arkusza  # noqa: E402

ARKUSZ = os.path.join(REPO, "assets", "refs", "przedmioty_gory", "gory_bizuteria.jpg")
OUT = os.path.join(REPO, "assets", "processed", "Bizuteria")
# (wiersz, kolumna siatki 4 x 3 wg środka kształtu) -> id sztuki
POZYCJE = {(0, 0): "BizN16", (0, 1): "BizN17", (0, 2): "BizN18", (0, 3): "BizN19",
           (1, 0): "BizP15", (1, 1): "BizP16", (1, 2): "BizP17",
           (2, 0): "BizT16", (2, 1): "BizT17", (2, 2): "BizT18", (2, 3): "BizT19"}
# okienka liter kompasu (x0, y0, x1, y1 w pikselach arkusza 2400 x 1792) — ustawione na podglądzie
LITERY_KOMPASU = [(2122, 1416, 2168, 1465), (1979, 1462, 2028, 1505), (2165, 1562, 2208, 1608), (2017, 1602, 2058, 1648)]  # N, W, E, S


def tylko_w_obrysie(rgb, maska_ksztaltu):
    """Zostawia piksele wewnątrz czarnego obrysu (obrys domknięty i wypełniony); reszta kształtu (poświata, iskry) -> biel."""
    lum = rgb.astype(int) @ np.array([299, 587, 114]) // 1000
    obrys = (lum < 95) & ndimage.binary_dilation(maska_ksztaltu, iterations=4)
    obrys = ndimage.binary_closing(obrys, iterations=2)
    wnetrze = ndimage.binary_fill_holes(obrys)
    wnetrze = ndimage.binary_dilation(wnetrze, iterations=1)          # antyaliasing zewnętrznej krawędzi obrysu
    out = rgb.copy()
    out[~wnetrze] = 255
    return out


def bez_liter(rgb):
    if not LITERY_KOMPASU:
        return rgb
    lum = rgb.astype(int) @ np.array([299, 587, 114]) // 1000
    mask = np.zeros(lum.shape, np.uint8)
    for x0, y0, x1, y1 in LITERY_KOMPASU:
        mask[y0:y1, x0:x1] = (lum[y0:y1, x0:x1] < 150).astype(np.uint8)
    mask = cv2.dilate(mask, np.ones((3, 3), np.uint8), iterations=2)
    return cv2.inpaint(np.ascontiguousarray(rgb), mask, 6, cv2.INPAINT_TELEA)


def tnij():
    os.makedirs(OUT, exist_ok=True)
    arkusz = np.asarray(Image.open(ARKUSZ).convert("RGB"))
    H, W = arkusz.shape[:2]
    etyk, ksztalty = ksztalty_arkusza(arkusz.astype(int))
    if len(ksztalty) != len(POZYCJE):
        raise SystemExit("spodziewałem się %d kształtów, jest %d" % (len(POZYCJE), len(ksztalty)))
    tmp = tempfile.mkdtemp()
    for nr, s in ksztalty:
        ys, xs = np.where(etyk[s] == nr)
        cy, cx = ys.mean() + s[0].start, xs.mean() + s[1].start
        wid = POZYCJE[(min(2, int(cy / (H / 3))), min(3, int(cx / (W / 4))))]
        maska = ndimage.binary_dilation(etyk == nr, iterations=10)
        rgb = np.where(maska[..., None], arkusz, 255).astype(np.uint8)
        if wid == "BizT19":
            rgb = bez_liter(rgb)
        rgb = tylko_w_obrysie(rgb, etyk == nr)
        y0, y1, x0, x1 = s[0].start, s[0].stop, s[1].start, s[1].stop
        pad = 30
        okno = np.full((y1 - y0 + 2 * pad, x1 - x0 + 2 * pad, 3), 255, np.uint8)
        okno[pad:pad + y1 - y0, pad:pad + x1 - x0] = rgb[y0:y1, x0:x1]
        zrodlo = os.path.join(tmp, wid + ".png")
        Image.fromarray(okno).save(zrodlo)
        cel = os.path.join(OUT, wid + ".png")
        subprocess.run([sys.executable, os.path.join(TU, "process_image.py"), zrodlo, cel, "--category", "item", "--bg",
                        "flood", "--tolerance", "60"], check=True, stdout=subprocess.DEVNULL)
        BI.dziury(cel)
        print("ok", os.path.relpath(cel, REPO))


def podglad():
    ids = [POZYCJE[k] for k in sorted(POZYCJE)]
    s = 300
    o = Image.new("RGB", (4 * s, 3 * s), (60, 70, 110))
    d = ImageDraw.Draw(o)
    for k, f in enumerate(ids):
        r, c = divmod(k, 4)
        d.rectangle((c * s + 4, r * s + 4, c * s + s - 4, r * s + s - 4), fill=(46, 58, 96) if k % 2 else (225, 238, 250))
        im = Image.open(os.path.join(OUT, f + ".png")).convert("RGBA")
        im.thumbnail((s - 20, s - 20))
        o.paste(im, (c * s + (s - im.width) // 2, r * s + (s - im.height) // 2), im)
        d.text((c * s + 8, r * s + 8), f, fill=(240, 120, 60))
    o.save(os.path.join(OUT, "_podglad_gory.jpg"), quality=90)
    print("podgląd:", os.path.relpath(os.path.join(OUT, "_podglad_gory.jpg"), REPO))


if __name__ == "__main__":
    if "--podglad" not in sys.argv:
        tnij()
    podglad()
