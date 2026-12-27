# -*- coding: utf-8 -*-
"""Poświata za kotem przy otwieraniu pudła: miękkie promienie i jasny środek, zanikające do zera przy brzegu.
Użycie: python halo.py <plik.png>"""
import sys
import numpy as np
from PIL import Image

N, PROB = 1024, 2
n = N * PROB
y, x = np.mgrid[0:n, 0:n].astype(np.float32)
x = (x + 0.5) / n * 2 - 1
y = (y + 0.5) / n * 2 - 1
r = np.sqrt(x * x + y * y)
a = np.arctan2(y, x)
k = 14
fala = np.cos(a * k)
szer = 0.035 / np.maximum(r, 0.02)                     # miękki brzeg promienia, stała szerokość w pikselach
prom = np.clip(0.5 + fala / np.minimum(k * szer * 0.5, 1.2), 0, 1)
brzeg = np.clip((0.985 - r) / 0.62, 0, 1)
brzeg = brzeg * brzeg * (3 - 2 * brzeg)
srodek = np.exp(-(r / 0.3) ** 2)
alfa = np.clip(prom * brzeg * 0.85 + srodek * 0.75, 0, 1) * np.clip((0.99 - r) / 0.05, 0, 1)
alfa = np.asarray(Image.fromarray((alfa * 255).astype(np.uint8)).resize((N, N), Image.LANCZOS))
im = np.full((N, N, 4), 255, np.uint8)
im[..., 3] = alfa
Image.fromarray(im).save(sys.argv[1])
print(sys.argv[1], im.shape)
