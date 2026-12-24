#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tablica klatek do przeglądu: tablica.py <katalog> <wyjscie.jpg> [ujęcia np. 1-6] [szerokość kafla] [kolumny]"""
import glob
import os
import sys

from PIL import Image, ImageDraw

kat, wyj = sys.argv[1], sys.argv[2]
zak = sys.argv[3] if len(sys.argv) > 3 else "1-16"
sz = int(sys.argv[4]) if len(sys.argv) > 4 else 300
kol = int(sys.argv[5]) if len(sys.argv) > 5 else 6
a, b = (zak.split("-") + [zak])[:2] if "-" in zak else (zak, zak)
pl = [p for i in range(int(a), int(b) + 1) for p in sorted(glob.glob(os.path.join(kat, "u%02d" % i, "*.png")))]
wy = sz * 16 // 9
im = Image.new("RGB", (kol * sz, ((len(pl) + kol - 1) // kol) * wy), (30, 30, 30))
d = ImageDraw.Draw(im)
for i, p in enumerate(pl):
    q = Image.open(p).convert("RGB").resize((sz, wy), Image.LANCZOS)
    x, y = (i % kol) * sz, (i // kol) * wy
    im.paste(q, (x, y))
    d.text((x + 5, y + 4), "%s/%s" % (os.path.basename(os.path.dirname(p)), os.path.basename(p)[:4]), fill=(255, 255, 0))
im.save(wyj, quality=90)
print(len(pl), im.size)
