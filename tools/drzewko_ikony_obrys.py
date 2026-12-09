#!/usr/bin/env python3
"""Domknięty ciemny obrys wokół ikon heksów drzewka, które giną na białym kaflu Candy Sky (D-256: Power Slash,
Mana Flow, Ice Bolt — „domknięty czarny obrys programem”, bez nowej generacji).

Ikona jest lekko zmniejszana (zapas na obrys), potem pod nią kładziony jest obrys koloru tuszu: maska ikony
rozszerzona o promień R z miękką krawędzią. Jasne smugi (np. zamach miecza) dostają ten sam obrys, więc nie
rozpływają się w bieli. Oryginały zostają w assets/processed/DrzewkoHeksy/_przed_obrysem/.

    python tools/drzewko_ikony_obrys.py            # HexPowerSlash, HexManaFlow, HexIceBolt
    python tools/drzewko_ikony_obrys.py HexX ...   # wybrane
"""
import sys
import shutil
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "assets/processed/DrzewkoHeksy"
KOPIA = DIR / "_przed_obrysem"
DOMYSLNE = ["HexPowerSlash", "HexManaFlow", "HexIceBolt"]
TUSZ = (16, 14, 20)
R = 11          # grubość obrysu w pikselach obrazu 512
ZAPAS = 0.92    # zmniejszenie ikony, żeby obrys nie wyszedł poza kadr
# próg maski; wyżej = blady, wygaszony ogon (np. zamach miecza) zostaje odcięty zamiast dostać obrys z prostą krawędzią
PROG = {"HexPowerSlash": 0.8}
# przycięcie kołem (promień w ułamku szerokości): smuga ucięta kadrem źródła kończy się łukiem zamiast prostą
KOLO = {"HexPowerSlash": 0.41}


def obrysuj(im: Image.Image, prog: float = 0.35, kolo: float | None = None) -> Image.Image:
    w, h = im.size
    mala = im.resize((round(w * ZAPAS), round(h * ZAPAS)), Image.LANCZOS)
    plotno = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    plotno.alpha_composite(mala, ((w - mala.width) // 2, (h - mala.height) // 2))
    a = np.asarray(plotno.getchannel("A")).astype(np.float32) / 255
    maska = a > prog
    if kolo:
        yy, xx = np.mgrid[0:h, 0:w]
        rgb = np.asarray(plotno.convert("RGB")).astype(np.float32)
        jasna = rgb.mean(axis=2) > 170          # tylko jasna smuga; ciemny obrys i głowica miecza zostają
        maska &= ~(jasna & (np.hypot(xx - w / 2, yy - h / 2) >= kolo * w))
    if prog > 0.35 or kolo:
        # odcięcie bladego ogona: zostaje tylko część z pełnym kryciem (wygładzona o 1 px)
        miekka = ndimage.gaussian_filter(maska.astype(np.float32), 1.0)
        aa = np.asarray(plotno).copy()
        aa[..., 3] = (np.minimum(a, miekka) * 255).astype(np.uint8)
        plotno = Image.fromarray(aa, "RGBA")
    # odległość od ikony -> miękka krawędź obrysu
    d = ndimage.distance_transform_edt(~maska)
    obrys = np.clip(R + 0.5 - d, 0, 1)
    pod = np.zeros((h, w, 4), np.uint8)
    pod[..., 0], pod[..., 1], pod[..., 2] = TUSZ
    pod[..., 3] = (obrys * 255).astype(np.uint8)
    wynik = Image.fromarray(pod, "RGBA")
    wynik.alpha_composite(plotno)
    return wynik


def main():
    nazwy = sys.argv[1:] or DOMYSLNE
    KOPIA.mkdir(exist_ok=True)
    for n in nazwy:
        p = DIR / f"{n}.png"
        k = KOPIA / f"{n}.png"
        if not k.exists():
            shutil.copy2(p, k)
        obrysuj(Image.open(k).convert("RGBA"), PROG.get(n, 0.35), KOLO.get(n)).save(p)
        print("ok", n)


if __name__ == "__main__":
    main()
