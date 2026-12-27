# -*- coding: utf-8 -*-
"""Czy film nie miga groźnie dla osób wrażliwych na światło (nasi widzowie to także dzieci).

    python -B blyski.py film.mp4 [mapa.png]

Dla każdego punktu liczy pary przeciwnych zmian jasności względnej o co najmniej 0,10 (ciemniejsza poniżej 0,80), a potem błyski całego pola:
w ciągu trzech klatek duża część kadru jaśnieje i zaraz ciemnieje. Dwie granice pola:
- 25% ekranu, reguła telewizyjna ITU-R BT.1702: musi być OK;
- 6,6% kadru, WCAG 2.3.1 dla telefonu z 30 cm: podpowiedź, liczy też zwykły ruch, więc przy szybkim przelocie przekracza granicę bez migania.
Granica w obu: 3 błyski na sekundę. mapa.png pokazuje, które miejsca kadru zmieniają się najczęściej.
"""
import subprocess
import sys

import numpy as np

W, H = 108, 192


def wczytaj(plik):
    """(klatki na sekundę, zmiany [klatka, y, x], udział kadru, który w klatce pojaśniał / pociemniał)"""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", plik], capture_output=True, text=True).stdout.strip().split("/")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", plik, "-vf", "scale=%d:%d:flags=area" % (W, H), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    v = np.arange(256, dtype=np.float32) / 255
    lin = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
    dno = szczyt = kier = None
    zmiany, pole = [], []
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            break
        y = lin[np.frombuffer(b, np.uint8).reshape(H, W, 3)] @ np.array([.2126, .7152, .0722], np.float32)
        if dno is None:
            dno, szczyt, kier = y.copy(), y.copy(), np.zeros((H, W), np.int8)
        gora, dol = (y - dno >= .10) & (dno < .80) & (kier != 1), (szczyt - y >= .10) & (y < .80) & (kier != -1)
        zm = gora | dol
        kier[gora], kier[dol] = 1, -1
        dno, szczyt = np.where(zm, y, np.minimum(dno, y)), np.where(zm, y, np.maximum(szczyt, y))
        zmiany.append(zm)
        pole.append((gora.mean(), dol.mean()))
    return float(r[0]) / float(r[1]), np.array(zmiany, np.uint8), np.array(pole)


def najwiecej(pole, fps, granica):
    """Najwyższa liczba błysków pola w sekundzie i chwile, w których przekracza 3."""
    u, d = (np.convolve(pole[:, i], np.ones(3), "same") for i in (0, 1))
    zd = []
    for i in range(len(pole)):
        for zn, a, b in ((1, u[i], d[i]), (-1, d[i], u[i])):
            if a >= granica and a >= b and (not zd or zd[-1][1] != zn):
                zd.append((i / fps, zn))
    ile = [(t, sum(1 for q, _ in zd if t <= q < t + 1) / 2) for t, _ in zd]
    return max((n for _, n in ile), default=0.0), sorted({round(t, 1) for t, n in ile if n > 3})


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    fps, zmiany, pole = wczytaj(sys.argv[1])
    print("klatek %d, %.0f/s" % (len(zmiany), fps))
    zle = False
    for naz, gr in (("telewizja, 25% ekranu", .25), ("telefon z bliska, 6,6% kadru (podpowiedź)", .066)):
        n, gdzie = najwiecej(pole, fps, gr)
        zle |= gr == .25 and n > 3
        print("  %s: najwyżej %.1f błysku na sekundę — %s" % (naz, n, "OK" if n <= 3 else "ponad 3 od %s s" % gdzie[:10]))
    if len(sys.argv) > 2:
        from PIL import Image
        n = int(round(fps))
        s = np.concatenate([np.zeros((1, H, W), np.int32), np.cumsum(zmiany, 0, dtype=np.int32)])
        naj = max(((s[min(len(zmiany), i + n)] - s[i]) / 2 for i in range(0, max(1, len(zmiany) - n + 1), max(1, n // 10))), key=lambda m: (m > 3).mean())
        Image.fromarray(np.clip(naj * 25, 0, 255).astype(np.uint8)).resize((540, 960), 0).save(sys.argv[2])
    sys.exit(1 if zle else 0)


if __name__ == "__main__":
    main()
