# -*- coding: utf-8 -*-
"""Odczyt bębna kuźni z nagrania: która rzadkość stoi w okienku w każdej chwili (z barw paska).

    python -B beben.py r2_kuznia_5      # zapisuje robocze/reklama_gra/beben_<nagranie>.json dla klip_beben.py
"""
import sys, subprocess, json, os, numpy as np
sys.path.insert(0, os.getcwd()); sys.stdout.reconfigure(encoding="utf-8")
import montaz_gra as mg
p = sys.argv[1]
w, h, pts, ms = mg.info(p); d = mg.dziennik(p); ks = d[0][0]
print(p, w, h, "klatek", len(ms), "pierwsza klatka wzgledem kuznia_start", int(ms[ms >= 0][0]) - ks, "ms; zdarzenia", [(n, t - ks) for t, n, _ in d][:12])
# pasek przez srodek bebna: x 300..800, y 1478..1502 (1936)
x0, bw, y0, bh = 300, 500, 1482, 16
b = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(mg.NAGR, p + ".mp4"), "-vf", mg.BARWY.replace("format=rgb24", "crop=%d:%d:%d:%d,format=rgb24" % (bw, bh, x0, y0)), "-fps_mode", "passthrough", "-t", "5", "-f", "rawvideo", "-"], capture_output=True).stdout
a = np.frombuffer(b, np.uint8).reshape(-1, bh, bw, 3).astype(np.float32)
K = {"COMMON": (178, 182, 192), "RARE": (80, 155, 240), "EPIC": (180, 90, 240), "LEGENDARY": (245, 165, 35), "UNIQUE": (215, 60, 140)}
nz = list(K); kk = np.array([K[n] for n in nz], np.float32)
wyn = []
for i in range(len(a)):
    q = a[i].reshape(-1, 3); od = np.sqrt(((q[:, None] - kk[None]) ** 2).sum(-1)); j = od.argmin(1); ok = od.min(1) < 42
    u = np.bincount(j[ok], minlength=5) / len(q)
    wyn.append((int(ms[i]) - ks, nz[int(u.argmax())] if u.max() > 0.18 else None, round(float(u.max()), 2)))
sek, po = [], None
for t, n, u in wyn:
    if n and n != po:
        sek.append((t, n)); po = n
print(sek)
json.dump(sek, open(os.path.join(mg.ROB, "beben_%s.json" % p), "w"))
