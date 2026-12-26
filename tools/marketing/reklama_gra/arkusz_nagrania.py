#!/usr/bin/env python3
"""arkusz_nagrania.py <wyj.jpg> <szer> <kolumn> <ujęcie:od:do:krok> …: stykówka nagrania w ms zegara gry od pierwszego zdarzenia dziennika."""
import sys, cv2, numpy as np
import montaz_gra as m
wyj, W, K = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
kaf = []
for x in sys.argv[4:]:
    p, od, do, kr = x.split(":")
    w, h, pts, ms = m.info(p)
    d = m.dziennik(p)
    t0 = d[0][0] if d else ms[0]
    z = m.Zrodlo(p, m.indeks(ms, t0 + float(od)), {})
    t = float(od)
    rz = []
    while t < float(do) - 1e-6:
        i = m.indeks(ms, t0 + t)
        im = z.daj(i)[: h - 14]
        k = cv2.resize(im, (W, int(W * im.shape[0] / im.shape[1])), interpolation=cv2.INTER_AREA)
        cv2.rectangle(k, (0, 0), (W, 20), (0, 0, 0), -1)
        cv2.putText(k, "%s %d" % (p[:9], ms[i] - t0), (3, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 0), 1, cv2.LINE_AA)
        rz.append(k); t += float(kr)
    z.koniec()
    while len(rz) % K: rz.append(np.zeros_like(rz[0]))
    kaf += rz
r = [np.hstack(kaf[i:i + K]) for i in range(0, len(kaf), K)]
cv2.imwrite(wyj, cv2.cvtColor(np.vstack(r), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 84])
print(wyj, len(kaf))
