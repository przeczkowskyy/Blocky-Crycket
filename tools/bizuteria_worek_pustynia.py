# -*- coding: utf-8 -*-
"""Sakwa Pustyni (18.12.2026, Karol — zadanie „braki Pustyni”): ikona `BizWorekPustynia` = ikona sakwy Dżungli
(`BizWorekDzungla`) przebarwiona z pomarańczu na piaskowe złoto (bez nowego modelu 3D ani generacji). Zmienia tylko
nasycone odcienie pomarańczu (worek), rzemień, moneta i turkusowy klejnot zostają.

    python tools/bizuteria_worek_pustynia.py
"""
import os

import numpy as np
from PIL import Image

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(REPO, "assets", "processed", "Bizuteria")


def main():
    im = Image.open(os.path.join(OUT, "BizWorekDzungla.png")).convert("RGBA")
    a = np.asarray(im).astype(np.float32)
    hsv = np.asarray(im.convert("RGB").convert("HSV")).astype(np.float32)
    h, s, v = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
    # miękkie wagi (bez ostrych plam): odcień pomarańczu (0–44°) i nasycenie > ok. 0,35–0,65
    w = np.clip((s - 0.35) / 0.3, 0, 1) * np.clip(h / 10, 0, 1) * np.clip((44 - h) / 6, 0, 1) * (a[..., 3] > 0)
    h = h + 15 * w                           # pomarańcz → złoto
    s = s * (1 - 0.28 * w)                   # mniej nasycenia = piasek
    v = v + (np.minimum(1, v * 1.08 + 0.03) - v) * w
    nowy = np.stack([h * 255 / 360, s * 255, v * 255], axis=-1).clip(0, 255).astype(np.uint8)
    rgb = Image.fromarray(nowy, "HSV").convert("RGB")
    wyn = Image.merge("RGBA", (*rgb.split(), im.split()[3]))
    wyn.save(os.path.join(OUT, "BizWorekPustynia.png"))
    for n in (128, 64):
        wyn.resize((n, n), Image.LANCZOS).save(os.path.join(OUT, "BizWorekPustynia@%d.png" % n))
    print("BizWorekPustynia.png zapisane")


if __name__ == "__main__":
    main()
