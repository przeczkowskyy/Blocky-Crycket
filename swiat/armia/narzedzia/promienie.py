"""Promienie za kotem na scenie otwierania: 1024 px, gładkie krawędzie. Zapisuje PNG pod podaną ścieżką."""
import sys
import numpy as np
from PIL import Image
N, S, ILE = 1024, 2, 14
R = N * S
y, x = np.mgrid[0:R, 0:R].astype(np.float32)
c = (R - 1) / 2
dx, dy = x - c, y - c
r = np.hypot(dx, dy) / c
f = (np.arctan2(dy, dx) / (2 * np.pi) * ILE) % 1.0
alfa = (f < 0.5) * np.clip((r - 0.03) / 0.22, 0, 1)
im = Image.fromarray((alfa * 255).astype(np.uint8)).resize((N, N), Image.LANCZOS)
w = Image.new('RGBA', (N, N), (255, 255, 255, 0))
w.putalpha(im)
w.save(sys.argv[1])
