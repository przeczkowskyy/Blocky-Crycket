# -*- coding: utf-8 -*-
"""Tekstury jajek Bagna i Dżungli w stylu Candy Sky według ikon 2D (assets/processed/JajkaIkony2D/jajko_bagienne.png
i jajko_dzungli.png). Leśne jajko ma własny plik (tekstura_las.py).

Bagno: gładkie łuski z fazą — granat u góry, zieleń w środku, fiolet u dołu; limonkowe pęknięcia i żar pod łuskami.
Dżungla: duże kamienne płytki (zieleń, u góry kilka turkusowych, różowych i pomarańczowych) ze złotą fugą; komórki
liczone jako diagram Woronoja na prawdziwej powierzchni jaja, więc płytki nie ściskają się przy czubku.

UV jak w swiat/jajka_biomow/ksztalt.py: U = α / 2π (przód α = π), V = θ / π · V_MAX.

    python -B swiat/jajka_candy/tekstury_biomow.py   → tekstury/{bagno,dzungla}_{kolor,blask}.png
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, REPO)
from swiat.jajka_biomow import ksztalt as K  # noqa: E402

W, H = 2048, 1024
ZIARNO = 1512                # podział skorupy wspólny z scena.py


def jasniej(c, ile):
    return tuple(max(0, min(255, int(x + ile))) for x in c)


def mieszaj(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def promien(theta):
    return (1.0 - K.ZWEZENIE * math.cos(theta)) * math.sin(theta)


def wykoncz(nazwa, kolor, blask, ss, kreska, wnetrze, krawedz, kontur):
    """Linie podziału skorupy, duży połysk z ikony, pasy wnętrza i krawędzi, zapis."""
    w, h = kolor.size
    dk, db = ImageDraw.Draw(kolor), ImageDraw.Draw(blask)
    for linia in K.Podzial(ZIARNO).linie_uv():
        pts = [(u * w, v * h) for u, v in linia]
        dk.line(pts, fill=kreska, width=3 * ss)
        db.line(pts, fill=235, width=10 * ss)
    pol = Image.new("L", (w, h), 0)
    dp = ImageDraw.Draw(pol)
    for u_c in (0.635, 0.135):
        for t in range(0, 101):
            f = t / 100.0
            y = math.radians(34 + 40 * f) / math.pi * K.V_MAX * h
            x = (u_c + 0.018 * math.sin(f * math.pi) - 0.012 * f) * w
            gr = (12 + 20 * math.sin(f * math.pi)) * ss
            dp.ellipse((x - gr, y - gr * 0.6, x + gr, y + gr * 0.6), fill=225)
        x, y = (u_c - 0.004) * w, math.radians(86) / math.pi * K.V_MAX * h
        dp.ellipse((x - 24 * ss, y - 16 * ss, x + 24 * ss, y + 16 * ss), fill=225)
    pol = pol.filter(ImageFilter.GaussianBlur(3 * ss))
    kolor = Image.composite(Image.new("RGB", (w, h), (255, 255, 255)), kolor, pol)
    dk = ImageDraw.Draw(kolor)
    dk.rectangle((0, int(K.V_MAX * h), w, h), fill=kontur)
    db.rectangle((0, int(K.V_MAX * h), w, h), fill=0)
    dk.rectangle((0, int(K.PAS_WNETRZE[0] * h), w, int(K.PAS_WNETRZE[1] * h)), fill=wnetrze)
    dk.rectangle((0, int(K.PAS_KRAWEDZ[0] * h), w, int(K.PAS_KRAWEDZ[1] * h)), fill=krawedz)
    db.rectangle((0, int(K.PAS_KRAWEDZ[0] * h), w, int(K.PAS_KRAWEDZ[1] * h)), fill=255)
    kolor = kolor.resize((W, H), Image.LANCZOS)
    blask = blask.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.5))
    os.makedirs(os.path.join(TU, "tekstury"), exist_ok=True)
    kolor.save(os.path.join(TU, "tekstury", nazwa + "_kolor.png"))
    blask.save(os.path.join(TU, "tekstury", nazwa + "_blask.png"))
    kolor.resize((1024, 512)).save(os.path.join(TU, "tekstury", "_%s_podglad.jpg" % nazwa), quality=88)
    print("ok tekstury", nazwa)


# ------------------------------------------------------------------ Bagno
def bagno():
    r = random.Random(77)
    ss = 2
    w, h = W * ss, H * ss
    rzedy, n_rownik = 7, 8
    GRANAT, ZIELEN, FIOLET = (66, 96, 152), (104, 146, 52), (82, 80, 156)
    KONTUR, LIMA, LIMA_J = (12, 14, 26), (132, 240, 36), (226, 255, 120)
    kolor, blask = Image.new("RGB", (w, h), FIOLET), Image.new("L", (w, h), 0)
    dk, db = ImageDraw.Draw(kolor), ImageDraw.Draw(blask)
    pas = math.pi / rzedy
    rmax = max(promien(math.pi * i / 200) for i in range(201))
    obrys = [(-0.50, -0.50), (0.50, -0.50), (0.53, 0.10), (0.52, 0.55), (0.40, 0.92), (0.20, 1.22), (0.0, 1.44),
             (-0.20, 1.22), (-0.40, 0.92), (-0.52, 0.55), (-0.53, 0.10)]

    def xy(u, th):
        return (u * w, th / math.pi * K.V_MAX * h)
    for k in range(rzedy + 1, -1, -1):
        th = (k - 0.1) * pas
        n = max(4, int(round(n_rownik * promien(min(max(th + 0.5 * pas, 0.05), math.pi - 0.05)) / rmax)))
        faza = 0.5 if k % 2 else 0.0
        for i in range(n):
            u0, szer, wys = (i + faza) / n, 1.0 / n, pas
            przod = math.cos((u0 - 0.5) * 2 * math.pi)            # 1 = przód jaja, −1 = tył
            if k <= 2:
                baza, goraca = GRANAT, False
            elif k in (3, 4) and (abs(przod) > 0.6 or r.random() < 0.2):
                baza, goraca = ZIELEN, True                        # zielone, popękane łuski z przodu (i z tyłu)
            else:
                baza, goraca = FIOLET, k >= 5 and abs(przod) > 0.3
            baza = jasniej(baza, r.uniform(-6, 8))
            rysy = []
            if goraca:
                for _ in range(2 if baza[1] > 120 else 1):
                    du, dt = (-0.22 if _ == 0 else 0.2) + r.uniform(-0.06, 0.06), r.uniform(0.3, 0.42)
                    p = [(du, dt)]
                    for _ in range(r.randint(3, 4)):
                        p.append((p[-1][0] + r.choice((-1, 1)) * r.uniform(0.015, 0.05), p[-1][1] + r.uniform(0.18, 0.26)))
                    g, zn_ = p[1], r.choice((-1, 1))
                    rysy.append(p)
                    rysy.append([g, (g[0] + 0.05 * zn_, g[1] + 0.14), (g[0] + 0.07 * zn_, g[1] + 0.32)])
            for zaw in (-1, 0, 1):
                pts = [xy(u0 + zaw + du * szer, th + dt * wys) for du, dt in obrys]
                if max(p[0] for p in pts) < 0 or min(p[0] for p in pts) > w:
                    continue
                zamk = pts + [pts[0]]
                sr = xy(u0 + zaw, th + 0.42 * wys)

                def mn(s, dx=0.0, dy=0.0):
                    return [(sr[0] + (x - sr[0]) * s + dx, sr[1] + (y - sr[1]) * s + dy) for x, y in pts]
                if goraca:                               # żar pod brzegiem łuski
                    dk.line(zamk, fill=LIMA, width=44 * ss, joint="curve")
                    db.line(zamk, fill=255, width=38 * ss, joint="curve")
                    dk.line(zamk, fill=LIMA_J, width=28 * ss, joint="curve")
                else:
                    db.line(zamk, fill=110, width=30 * ss, joint="curve")
                dk.line(zamk, fill=KONTUR, width=18 * ss, joint="curve")
                db.polygon(pts, fill=0)
                dk.polygon(pts, fill=jasniej(baza, -26))           # faza: ciemny brzeg, jasny z lewej-góry, środek
                dk.polygon(mn(0.93, -4 * ss, -5 * ss), fill=jasniej(baza, 34))
                dk.polygon(mn(0.84, 2 * ss, 2 * ss), fill=baza)
                dk.polygon(mn(0.60, -10 * ss, -16 * ss), fill=jasniej(baza, 10))
                for p in rysy:
                    q = [xy(u0 + zaw + du * szer, th + dt * wys) for du, dt in p]
                    gr = 11 if p is rysy[0] or len(p) > 3 else 7
                    dk.line(q, fill=mieszaj(LIMA, baza, 0.35), width=(gr + 10) * ss, joint="curve")
                    dk.line(q, fill=LIMA, width=gr * ss, joint="curve")
                    dk.line(q, fill=LIMA_J, width=(gr // 2) * ss, joint="curve")
                    db.line(q, fill=255, width=(gr + 3) * ss, joint="curve")
    wykoncz("bagno", kolor, blask, ss, (40, 48, 84), (236, 246, 214), LIMA_J, KONTUR)


# ------------------------------------------------------------------ Dżungla
def dzungla():
    r = random.Random(41)
    ZIELEN = [(86, 176, 52), (74, 162, 50), (98, 188, 58)]
    TURKUS, ROZ, POM = (36, 150, 150), (232, 84, 128), (244, 134, 36)
    ZLOTO, KONTUR, RYSA_J = (222, 166, 62), (28, 34, 26), (255, 132, 200)
    # siatka punktów na powierzchni jaja
    th = np.minimum(np.arange(H, dtype=np.float32)[:, None] / H / K.V_MAX, 1.0) * math.pi
    al = np.arange(W, dtype=np.float32)[None, :] / W * 2 * math.pi
    prom = K.SZER / 2 * (1 - K.ZWEZENIE * np.cos(th)) * np.sin(th)
    X, Z = prom * np.sin(al), -prom * np.cos(al)
    Y = np.broadcast_to(K.WYS / 2 * np.cos(th), X.shape)

    def p3(t, a):
        ro = K.SZER / 2 * (1 - K.ZWEZENIE * math.cos(t)) * math.sin(t)
        return (ro * math.sin(a), K.WYS / 2 * math.cos(t), -ro * math.cos(a))
    sr, barwy = [], []
    krok = 0.345
    for k in range(10):                                           # rzędy środków płytek (co drugi przesunięty → romby)
        t = min(math.pi, 0.02 + k * krok)
        s = math.sin(t)
        n = 1 if s < 0.2 else 5 if s < 0.6 and k < 5 else 7 if s > 0.6 else 5
        for i in range(n):
            a = 2 * math.pi * (i + (0.5 if k % 2 else 0.0)) / n + r.uniform(-0.035, 0.035)
            if k == 0:
                b = ZIELEN[2]
            elif k == 1:
                b = [TURKUS, ROZ, ZIELEN[0], POM, TURKUS][i % 5]
            elif k == 2:
                b = [ZIELEN[1], POM, TURKUS, ROZ, TURKUS, ZIELEN[0], POM][i % 7]
            elif k in (3, 5) and r.random() < 0.16:
                b = r.choice((TURKUS, POM, ROZ))
            else:
                b = ZIELEN[r.randrange(3)]
            sr.append(p3(t + r.uniform(-0.02, 0.02) * (k > 0), a))
            barwy.append(b)
    d1, d2 = np.full(X.shape, 9.0, np.float32), np.full(X.shape, 9.0, np.float32)
    i1, i2 = np.zeros(X.shape, np.int32), np.zeros(X.shape, np.int32)
    for i, (cx, cy, cz) in enumerate(sr):
        d = (X - cx) ** 2 + (Y - cy) ** 2 + (Z - cz) ** 2
        bl = d < d1
        dr = (~bl) & (d < d2)
        d2[bl], i2[bl] = d1[bl], i1[bl]
        d1[bl], i1[bl] = d[bl], i
        d2[dr], i2[dr] = d[dr], i
    S = np.array(sr, np.float32)
    c1, c2 = S[i1], S[i2]
    roz = np.linalg.norm(c1 - c2, axis=2) + 1e-6
    brzeg = (d2 - d1) / (2 * roz)                                  # odległość od granicy płytki [m]
    # fala na brzegu: kamień nie jest idealnie prosty
    brzeg = brzeg + 0.0025 * np.sin(al * 23 + 5 * np.sin(th * 9)) * np.sin(th * 31)
    # kierunek: od granicy do środka w układzie (wschód, dół) powierzchni — do cieniowania fazy
    kier = c1 - c2
    wsch = kier[..., 0] * np.cos(al) + kier[..., 2] * np.sin(al)
    dol = -kier[..., 1]
    dl = np.sqrt(wsch ** 2 + dol ** 2) + 1e-6
    swiatlo = (wsch * 0.55 + dol * 0.83) / dl                     # > 0: krawędź górna-lewa (przód ma U rosnące w prawo)
    baza = np.array(barwy, np.float32)[i1]
    FUGA, KRESKA, FAZA = 0.026, 0.046, 0.095
    wyn = baza * 1.0
    f = (brzeg > KRESKA) & (brzeg < FAZA)
    wyn[f] = np.clip(baza[f] * (1 + 0.34 * swiatlo[f])[:, None] + 10, 0, 255)
    sr_ = brzeg >= FAZA
    wyn[sr_] = np.clip(baza[sr_] * 1.06 + 8, 0, 255)
    kr = (brzeg >= FAZA) & (brzeg < FAZA + 0.008)
    wyn[kr] = np.clip(baza[kr] * 1.3 + 20, 0, 255)
    wyn[(brzeg >= FUGA) & (brzeg <= KRESKA)] = KONTUR
    fu = brzeg < FUGA
    wyn[fu] = (np.array(ZLOTO, np.float32) * (1.12 - 0.5 * (np.abs(brzeg) / FUGA))[..., None])[fu]
    kolor = Image.fromarray(np.clip(wyn, 0, 255).astype(np.uint8), "RGB")
    blask = Image.fromarray((np.clip(1.15 - brzeg / FUGA, 0, 1) * 120 * fu).astype(np.uint8), "L")
    dk, db = ImageDraw.Draw(kolor), ImageDraw.Draw(blask)
    # drobne pęknięcia i wgniotki w kamieniu (rysowane od brzegu płytki do środka)
    for nr, (cx, cy, cz) in enumerate(sr):
        t = math.acos(max(-1, min(1, cy / (K.WYS / 2))))
        a = math.atan2(cx, -cz) % (2 * math.pi)
        if math.sin(t) < 0.45:
            continue
        x0, y0 = a / (2 * math.pi) * W, t / math.pi * K.V_MAX * H
        sk = W / (2 * math.pi * max(0.3, K.SZER / 2 * promien(t)))   # piksele na metr w poziomie
        ciem = jasniej(barwy[nr], -70)
        for _ in range(r.randint(1, 2)):
            k0 = r.uniform(0, 6.28)
            p = [(x0 + 0.27 * sk * math.cos(k0), y0 + 0.27 * 265 * math.sin(k0))]
            for j in range(3):
                p.append((p[-1][0] - 0.065 * sk * math.cos(k0 + r.uniform(-0.8, 0.8)), p[-1][1] - 0.065 * 265 * math.sin(k0 + r.uniform(-0.8, 0.8))))
            dk.line(p, fill=ciem, width=6, joint="curve")
        x1, y1 = x0 + r.uniform(-0.1, 0.1) * sk, y0 + r.uniform(-22, 22)
        dk.ellipse((x1 - 13, y1 - 8, x1 + 13, y1 + 8), fill=jasniej(barwy[nr], -38))
        dk.arc((x1 - 13, y1 - 8, x1 + 13, y1 + 8), 20, 160, fill=jasniej(barwy[nr], 50), width=3)

    # różowe pęknięcie z ikony: od fugi w dół z rozwidleniem, z przodu po prawej (i lustrzanie z tyłu)
    for u0 in (0.435, 0.935):
        def q(pts):
            return [(u0 * W + x * 1.25, (0.47 + y) * H) for x, y in pts]
        for pts, gr in ((q([(52, -0.04), (34, 0.02), (46, 0.07), (10, 0.12), (-14, 0.17), (-44, 0.205)]), 24),
                        (q([(34, 0.02), (62, 0.10), (50, 0.15), (74, 0.20)]), 18), (q([(50, 0.15), (28, 0.20), (20, 0.25)]), 14)):
            for rys, barwa, zap in ((dk, (128, 30, 84), 10), (dk, RYSA_J, 0), (dk, (255, 226, 244), -gr * 0.62), (db, 255, 4)):
                m = 60                                             # gładko zwężająca się rysa
                for i in range(m + 1):
                    f = i / float(m) * (len(pts) - 1)
                    a, u = min(int(f), len(pts) - 2), f - min(int(f), len(pts) - 2)
                    x = pts[a][0] + (pts[a + 1][0] - pts[a][0]) * u
                    y = pts[a][1] + (pts[a + 1][1] - pts[a][1]) * u
                    g = max(1.5, (gr * (1 - 0.8 * i / m) + zap) / 2)
                    rys.ellipse((x - g, y - g * 0.8, x + g, y + g * 0.8), fill=barwa)
    wykoncz("dzungla", kolor, blask, 1, (52, 66, 40), (252, 240, 216), (255, 190, 226), KONTUR)


if __name__ == "__main__":
    bagno()
    dzungla()
