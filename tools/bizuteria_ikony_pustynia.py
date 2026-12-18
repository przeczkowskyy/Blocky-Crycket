# -*- coding: utf-8 -*-
"""Biżuteria Pustyni (18.12.2026, Karol — zadanie „braki Pustyni”): z arkusza Higgsfield
`assets/refs/przedmioty_pustynia/pustynia_bizuteria.jpg` (4 x 3, ostatnia komórka pusta; przedmioty wychodzą poza siatkę,
więc tniemy po spójnych kształtach, nie po kratkach) robi 11 ikon `Biz{N,P,T}12..15` jak tools/bizuteria_ikony.py:
wycięcie białego tła, trim, kwadrat 512 + @128 / @64 (tools/process_image.py), zamknięte białe oczka (dziury).

Poprawki z notatki `assets/refs/przedmioty_pustynia/CZYTAJ.md`:
  - łańcuszki / sznurki Skarabeusza, Oka Sfinksa i Ankh były ucięte górną krawędzią arkusza — przycinamy je kawałek nad
    zawieszką i zamykamy czarnym obrysem (końce wyglądają na ucięte celowo, tak jak starsze naszyjniki);
  - Kapsel Lemoniady: wymazane „bazgroły jak litery” (kolorowe kreski na wieku) i dorysowany kawałek dzielącej linii;
  - poświat na tym arkuszu nie ma (tęcza Ankh to jego własny kolor).

    python tools/bizuteria_ikony_pustynia.py            # tnie, obrabia, robi planszę _podglad_pustynia.jpg
    python tools/bizuteria_ikony_pustynia.py --podglad  # tylko plansza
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

ARKUSZ = os.path.join(REPO, "assets", "refs", "przedmioty_pustynia", "pustynia_bizuteria.jpg")
OUT = os.path.join(REPO, "assets", "processed", "Bizuteria")
# (wiersz, kolumna siatki 4 x 3 wg środka kształtu) -> id sztuki
POZYCJE = {(0, 0): "BizN12", (0, 1): "BizN13", (0, 2): "BizN14", (0, 3): "BizN15",
           (1, 0): "BizP12", (1, 1): "BizP13", (1, 2): "BizP14",
           (2, 0): "BizT12", (2, 1): "BizT13", (2, 2): "BizT14", (2, 3): "BizT15"}
# y (w pikselach arkusza), powyżej którego łańcuszek jest odcięty (ok. 100 px nad uchem zawieszki)
CIECIE = {"BizN13": 70, "BizN14": 70, "BizN15": 45}


def ksztalty_arkusza(a):
    m = a.min(axis=2) < 225
    m = ndimage.binary_closing(m, iterations=3)
    m = ndimage.binary_opening(m, iterations=2)
    etyk, n = ndimage.label(m)
    wyn = []
    for i, s in enumerate(ndimage.find_objects(etyk)):
        if (etyk[s] == i + 1).sum() > 2000:
            wyn.append((i + 1, s))
    return etyk, wyn


def popraw_kapsel(c):
    """c = wycinek RGB (uint8) kształtu Kapsla: usuwa bazgroły z wieka (małe żółte plamki na czerwieni, małe bordowe
    znaki na żółci, „trójkąt” przy dzielącej linii) i odtwarza dzielącą linię według dopasowanego wielomianu."""
    ci = c.astype(int)
    R, G, B = ci[..., 0], ci[..., 1], ci[..., 2]
    lum = (R * 299 + G * 587 + B * 114) // 1000
    yellow = (R > 200) & (G > 150) & (B < 130)
    maroon = (R > 80) & (R < 190) & (G < 85) & (B < 100) & (lum > 45)
    poly = (np.array([(110, 190), (190, 100), (330, 45), (480, 45), (590, 85), (660, 140), (680, 230), (630, 320),
                      (530, 410), (400, 470), (260, 470), (150, 420), (105, 330)]) // 2).astype(np.int32)
    pm = np.zeros(lum.shape, np.uint8)
    cv2.fillPoly(pm, [poly], 1)
    pm = pm.astype(bool)
    mask = np.zeros(lum.shape, np.uint8)
    l, n = ndimage.label(yellow & pm)
    for i in range(1, n + 1):
        k = l == i
        if 12 <= k.sum() < 2000:
            mask[k] = 1
    big = None
    l, n = ndimage.label(maroon & pm)
    for i in range(1, n + 1):
        k = l == i
        s = k.sum()
        if s < 12:
            continue
        if s > 2500:
            big = k
            continue
        ys, xs = np.where(k)
        if xs.max() - xs.min() <= 60 and ys.max() - ys.min() <= 80:
            mask[k] = 1
    mask = cv2.dilate(mask, np.ones((3, 3), np.uint8), iterations=2)
    mask[~pm] = 0
    res = cv2.inpaint(c, mask, 5, cv2.INPAINT_TELEA)
    if big is None:
        return res
    # linia dzieląca (kolor i środek z nietkniętych odcinków), zatarcie „trójkąta” i jej dorysowanie
    col = tuple(int(v) for v in np.median(c[big], axis=0))
    xs_f, ys_f = [], []
    for x in list(range(125, 196)) + list(range(280, 311)):
        ys = np.where(big[:, x])[0]
        if len(ys):
            xs_f.append(x)
            ys_f.append(np.median(ys))
    f = np.poly1d(np.polyfit(xs_f, ys_f, 3))
    pl = np.array([(x, f(x)) for x in np.arange(170, 300, 2)], np.int32)
    zone = np.zeros(lum.shape, np.uint8)
    cv2.polylines(zone, [pl], False, 1, thickness=44)
    cv2.fillPoly(zone, [np.array([(204, 72), (268, 72), (276, 92), (240, 118), (206, 148), (194, 142)], np.int32)], 1)
    zone[~pm] = 0

    def plama(x, y, r=4):
        return np.median(res[y - r:y + r + 1, x - r:x + r + 1].reshape(-1, 3), axis=0)

    yy, xx = np.mgrid[0:lum.shape[0], 0:lum.shape[1]]
    zolty = (plama(230, 55) + plama(170, 112)) / 2   # czyste miejsca pasa żółci (nie „trójkąt”)
    fill = np.where((yy > f(xx))[..., None], plama(250, 150), zolty)
    w = cv2.GaussianBlur(zone.astype(np.float32), (0, 0), 2.0)[..., None]
    wyn = (res * (1 - w) + fill * w).astype(np.uint8)
    cv2.polylines(wyn, [pl], False, col, thickness=8, lineType=cv2.LINE_AA)
    return wyn


def zamknij_ciecie(rgb, y):
    """Odcina wszystko nad wierszem y i zamyka przekrój łańcuszka czarnym obrysem (7 wierszy)."""
    rgb[:y] = 255
    wiersz = rgb[y + 3].min(axis=1) < 200
    etyk, n = ndimage.label(wiersz)
    for i in range(1, n + 1):
        xs = np.where(etyk == i)[0]
        rgb[y:y + 7, xs.min():xs.max() + 1] = (22, 18, 20)
    return rgb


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
        y0, y1, x0, x1 = s[0].start, s[0].stop, s[1].start, s[1].stop
        if wid == "BizP12":
            rgb[y0:y1, x0:x1] = popraw_kapsel(np.ascontiguousarray(rgb[y0:y1, x0:x1]))
        if wid in CIECIE:
            rgb = zamknij_ciecie(rgb, CIECIE[wid])
            y0 = CIECIE[wid]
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
    s = 200
    o = Image.new("RGB", (4 * s, 3 * s), (60, 70, 110))
    d = ImageDraw.Draw(o)
    for k, f in enumerate(ids):
        r, c = divmod(k, 4)
        d.rectangle((c * s + 4, r * s + 4, c * s + s - 4, r * s + s - 4), fill=(225, 238, 250))
        im = Image.open(os.path.join(OUT, f + ".png")).convert("RGBA")
        im.thumbnail((s - 16, s - 16))
        o.paste(im, (c * s + (s - im.width) // 2, r * s + (s - im.height) // 2), im)
        d.text((c * s + 8, r * s + 8), f, fill=(40, 50, 90))
    o.save(os.path.join(OUT, "_podglad_pustynia.jpg"), quality=88)
    print("podgląd:", os.path.relpath(os.path.join(OUT, "_podglad_pustynia.jpg"), REPO))


if __name__ == "__main__":
    if "--podglad" not in sys.argv:
        tnij()
    podglad()
