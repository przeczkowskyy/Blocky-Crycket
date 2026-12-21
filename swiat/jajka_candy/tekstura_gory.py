# -*- coding: utf-8 -*-
"""Tekstura jajka Gór (Peak Egg) w stylu Candy Sky — PROPOZYCJA (Paweł 21.12.2026: „zbudować jajko gór, animacje oraz
pety tego jaja”; wygląd z B&C/Gra/Góry — plan krainy (propozycja).md, §5).

- skorupa z liliowej skały w łuski jak dachówki (zaokrąglony dół, rzędy z przesunięciem, ku dołowi ciemniej);
- w połowie wysokości wełniany pas z norweskim wzorem (czerwień i krem: obwódki w „wszy”, zygzaki, gwiazdy Selbu);
- dwa szronowe pęknięcia (biel z błękitem, świecą w masce blasku);
- czubek pod czapą śniegu jest biały (czapa to osobna bryła 3D: gniazdo_gory.czapa_sniegu).

UV jak w swiat/jajka_biomow/ksztalt.py: U = α / 2π (przód α = π), V = θ / π · V_MAX. Pas wełny leży poniżej linii
podziału skorupy (θ 1,08–1,36), więc zostaje na dolnej skorupie.

    python -B swiat/jajka_candy/tekstura_gory.py   → tekstury/gory_{kolor,blask}.png (+ _gory_podglad.jpg)
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, REPO)
sys.path.insert(0, TU)
from swiat.jajka_biomow import ksztalt as K  # noqa: E402
from tekstury_biomow import W, H, jasniej, promien, wykoncz  # noqa: E402

# kolory ciemniejsze i bardziej nasycone niż paleta na papierze (światło gry rozjaśnia)
SKALA = [(150, 136, 206), (138, 126, 198), (160, 148, 214), (126, 120, 190)]   # liliowa skała
SKALA_DOL = (104, 98, 170)
KONTUR = (34, 30, 68)
SNIEG = (250, 248, 255)
CZERWIEN, CZERWIEN_C, KREM = (214, 44, 62), (150, 24, 42), (255, 240, 214)
SZRON, SZRON_C = (214, 244, 255), (86, 136, 214)
PAS = (1.5, 2.0)            # θ wełnianego pasa


def v(th):
    return th / math.pi * K.V_MAX


def dachowki(dk, db, ss, r):
    """Łuski-dachówki od dołu do góry (górny rząd nachodzi na dolny)."""
    w, h = W * ss, H * ss
    rzedy, n_rownik = 11, 11
    pas = (math.pi - 0.42) / rzedy
    rmax = max(promien(math.pi * i / 200) for i in range(201))
    ksz = [(-0.52, -0.35), (0.52, -0.35), (0.53, 0.45), (0.47, 0.78), (0.33, 1.0), (0.12, 1.12), (-0.12, 1.12),
           (-0.33, 1.0), (-0.47, 0.78), (-0.53, 0.45)]
    for k in range(rzedy, -1, -1):
        th = 0.42 + k * pas
        n = max(5, int(round(n_rownik * promien(min(max(th + 0.5 * pas, 0.05), math.pi - 0.05)) / rmax)))
        faza = 0.5 if k % 2 else 0.0
        for i in range(n):
            u0, szer = (i + faza) / n, 1.0 / n
            t_dol = min(1.0, max(0.0, (th - 1.7) / 1.2))
            baza = SKALA[r.randrange(len(SKALA))]
            baza = tuple(int(baza[j] + (SKALA_DOL[j] - baza[j]) * t_dol) for j in range(3))
            baza = jasniej(baza, r.uniform(-7, 7))
            for zaw in (-1, 0, 1):
                pts = [((u0 + zaw + du * szer) * w, v(th + dt * pas) * h) for du, dt in ksz]
                if max(p[0] for p in pts) < 0 or min(p[0] for p in pts) > w:
                    continue
                sr = ((u0 + zaw) * w, v(th + 0.4 * pas) * h)

                def mn(s, dx=0.0, dy=0.0):
                    return [(sr[0] + (x - sr[0]) * s + dx, sr[1] + (y - sr[1]) * s + dy) for x, y in pts]
                dk.polygon(mn(1.0, 0, 7 * ss), fill=jasniej(baza, -58))           # cień pod dolnym brzegiem
                dk.polygon(pts, fill=KONTUR)
                db.polygon(mn(1.0), fill=70)
                db.polygon(mn(0.9), fill=0)
                dk.polygon(mn(0.94), fill=jasniej(baza, -22))
                dk.polygon(mn(0.88, -3 * ss, -4 * ss), fill=jasniej(baza, 30))   # faza: jasno z lewej-góry
                dk.polygon(mn(0.8, 2 * ss, 3 * ss), fill=baza)
                dk.ellipse((sr[0] - szer * w * 0.2, sr[1] - 5 * ss, sr[0] - szer * w * 0.05, sr[1] + 3 * ss),
                           fill=jasniej(baza, 20))
                if r.random() < 0.18:                                             # warstwa jak wafel
                    y = sr[1] + 0.25 * pas / math.pi * K.V_MAX * h
                    dk.line([(sr[0] - szer * w * 0.28, y), (sr[0] + szer * w * 0.28, y + 3 * ss)], fill=jasniej(baza, -30),
                            width=4 * ss)


def snieg_czubka(dk, db, ss):
    w, h = W * ss, H * ss
    dk.rectangle((0, 0, w, int(v(0.5) * h)), fill=SNIEG)
    db.rectangle((0, 0, w, int(v(0.5) * h)), fill=0)


def gwiazda_selbu(dk, x, y, r, sx, kol, srodek):
    """Ośmioramienna gwiazda z rombów (norweski sweter); sx = rozciągnięcie poziome (piksele na metr w U vs V)."""
    for i in range(8):
        a = math.pi / 4 * i
        c, s = math.cos(a), math.sin(a)
        romb = [(0, 0), (0.62, 0.2), (1.0, 0), (0.62, -0.2)]
        pts = [(x + (px * c - py * s) * r * sx, y + (px * s + py * c) * r) for px, py in romb]
        dk.polygon(pts, fill=kol)
    dk.rectangle((x - 0.13 * r * sx, y - 0.13 * r, x + 0.13 * r * sx, y + 0.13 * r), fill=srodek)


def welna(dk, db, ss, r):
    """Wełniany pas: krem, czerwone obwódki z kropkami, zygzaki, rząd gwiazd Selbu i krzyżyków, oczka dzianiny."""
    w, h = W * ss, H * ss
    y0, y1 = v(PAS[0]) * h, v(PAS[1]) * h
    wys = y1 - y0
    sx = 1.45                                  # na równiku piksel U jest ~1,5× „krótszy” od piksela V

    def fala(x, faza):
        return 3 * ss * math.sin(x / (38 * ss) + faza)
    # tło i lekko falujący brzeg z obrysem (pas wystaje jak dzianina)
    gora = [(x, y0 + fala(x, 0)) for x in range(0, w + 8 * ss, 8 * ss)]
    dol = [(x, y1 + fala(x, 1.7)) for x in range(w, -8 * ss, -8 * ss)]
    dk.polygon(gora + dol, fill=KREM)
    db.polygon(gora + dol, fill=0)
    pasek = wys * 0.17
    for yy, kier in ((y0, 1), (y1, -1)):
        a, b = (yy, yy + pasek) if kier > 0 else (yy - pasek, yy)
        dk.rectangle((0, a, w, b), fill=CZERWIEN)
        n = int(w / (26 * ss * sx))
        for i in range(n):                                               # „wszy”: kremowe kropki na czerwieni
            x = (i + 0.5) * w / n
            dk.rectangle((x - 3.5 * ss * sx, (a + b) / 2 - 3.5 * ss, x + 3.5 * ss * sx, (a + b) / 2 + 3.5 * ss), fill=KREM)
    # zygzaki pod i nad środkiem
    for yy, odw in ((y0 + wys * 0.27, 1), (y1 - wys * 0.27, -1)):
        n = int(w / (30 * ss * sx))
        pts = []
        for i in range(n + 1):
            x = i * w / n
            pts.append((x, yy + odw * (5 * ss if i % 2 else -5 * ss)))
        dk.line(pts, fill=CZERWIEN, width=6 * ss)
    # środek: gwiazdy Selbu na przemian z krzyżykami
    ile = 12
    yc = (y0 + y1) / 2
    for i in range(ile * 2):
        x = (i + 0.5) * w / (ile * 2)
        if i % 2 == 0:
            gwiazda_selbu(dk, x, yc, wys * 0.2, sx, CZERWIEN, KREM)
        else:
            for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                s = 4.5 * ss
                dk.rectangle((x + dx * 2 * s * sx - s * sx, yc + dy * 2 * s - s, x + dx * 2 * s * sx + s * sx, yc + dy * 2 * s + s),
                             fill=CZERWIEN_C if (dx or dy) else CZERWIEN)
    # obrys brzegów pasa (dzianina leży na skorupie)
    dk.line(gora, fill=KONTUR, width=5 * ss)
    dk.line(dol, fill=KONTUR, width=5 * ss)
    dk.line([(x, y + 6 * ss) for x, y in gora], fill=jasniej(CZERWIEN, 40), width=2 * ss)


def oczka(kolor, ss):
    """Faktura dzianiny na pasie: delikatne V co kilka pikseli (mnożenie jasności)."""
    w, h = kolor.size
    y0, y1 = int(v(PAS[0]) * h), int(v(PAS[1]) * h)
    px = kolor.load()
    kx, ky = int(9 * ss * 1.45), int(9 * ss)
    for y in range(y0 + 6 * ss, y1 - 6 * ss):
        ry = (y - y0) % ky
        for x in range(0, w):
            rx = (x + ((y - y0) // ky % 2) * kx // 2) % kx
            # dwa ukośne ramiona V
            d = abs(abs(rx - kx / 2) - (ky - ry) * kx / (2 * ky))
            if d < 0.9 * ss:
                c = px[x, y]
                px[x, y] = (int(c[0] * 0.9), int(c[1] * 0.88), int(c[2] * 0.88))


def pekniecia_szronu(dk, db, ss):
    """Dwa szronowe pęknięcia (przód po prawej i tył) z odgałęzieniami i kryształkami szronu wzdłuż."""
    w, h = W * ss, H * ss
    for u0 in (0.44, 0.94):
        def q(pts):
            return [(u0 * w + x * ss * 2.0, (v(1.3) + y * 1.25) * h) for x, y in pts]
        galezie = ((q([(54, -0.02), (34, 0.03), (48, 0.075), (14, 0.115), (-8, 0.15)]), 30),
                   (q([(34, 0.03), (66, 0.07), (58, 0.105), (80, 0.13)]), 22),
                   (q([(48, 0.075), (26, 0.1), (30, 0.125)]), 16))
        for pts, gr in galezie:
            for rys, barwa, zap in ((dk, SZRON_C, 10), (dk, SZRON, 0), (dk, (255, 255, 255), -gr * 0.6), (db, 255, 6)):
                m = 60
                for i in range(m + 1):
                    f = i / float(m) * (len(pts) - 1)
                    a = min(int(f), len(pts) - 2)
                    t = f - a
                    x = pts[a][0] + (pts[a + 1][0] - pts[a][0]) * t
                    y = pts[a][1] + (pts[a + 1][1] - pts[a][1]) * t
                    g = max(1.5, (gr * (1 - 0.75 * i / m) + zap) / 2) * ss
                    rys.ellipse((x - g, y - g * 0.8, x + g, y + g * 0.8), fill=barwa)
            # kryształki szronu (małe gwiazdki) wzdłuż rysy
            for x, y in pts[1:]:
                for i in range(3):
                    a = math.pi / 3 * i
                    dl = 9 * ss
                    for rys, barwa, gr in ((dk, SZRON_C, 5), (dk, (255, 255, 255), 2), (db, 255, 4)):
                        rys.line([(x - dl * math.cos(a) * 1.4, y - dl * math.sin(a)), (x + dl * math.cos(a) * 1.4, y + dl * math.sin(a))],
                                 fill=barwa, width=gr * ss)


def gory():
    r = random.Random(65)
    ss = 2
    kolor = Image.new("RGB", (W * ss, H * ss), SKALA_DOL)
    blask = Image.new("L", (W * ss, H * ss), 0)
    dk, db = ImageDraw.Draw(kolor), ImageDraw.Draw(blask)
    dachowki(dk, db, ss, r)
    snieg_czubka(dk, db, ss)
    welna(dk, db, ss, r)
    oczka(kolor, ss)
    dk, db = ImageDraw.Draw(kolor), ImageDraw.Draw(blask)
    pekniecia_szronu(dk, db, ss)
    wykoncz("gory", kolor, blask, ss, (40, 38, 82), (240, 246, 255), (214, 240, 255), KONTUR)


if __name__ == "__main__":
    gory()
