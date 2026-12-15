# -*- coding: utf-8 -*-
"""Tekstura leśnego jajka w stylu Candy Sky według ikony 2D (assets/processed/JajkaIkony2D/jajko_lesne.png):
zachodzące na siebie łuski (jak szyszka) — mszysta zieleń w ciemnej, korowej obwódce, turkusowy blask w szczelinach,
gruby ciemny kontur, połysk. Osobna maska blasku (szczeliny i linie podziału skorupy — świecą przy wykluciu).

UV jak w swiat/jajka_biomow/ksztalt.py: U = α / 2π (wokół; przód α = π), V = θ / π · V_MAX (od czubka w dół).
PROPOZYCJA (Paweł 15.12.2026, uwaga #8 z playtestu) — gra tego jeszcze nie używa.

    python -B swiat/jajka_candy/tekstura_las.py   → tekstury/las_kolor.png, tekstury/las_blask.png
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, REPO)
from swiat.jajka_biomow import ksztalt as K  # noqa: E402

W, H = 2048, 1024
SS = 2                      # nadpróbkowanie (rysunek 2× większy, potem zmniejszony)
ZIARNO = 1512
RZEDY = 7                   # rzędów łusek od czubka do dna
N_ROWNIK = 7                # łusek w najszerszym rzędzie (na ikonie widać ok. 3 w poprzek)

KONTUR = (14, 34, 34)
KORA_GORA = (38, 142, 112)      # czubek: morska zieleń
KORA_SRODEK = (50, 106, 60)      # środek: zielonobrązowa kora
KORA_DOL = (38, 86, 54)
SLOJE = (26, 54, 46)
MECH = [(128, 146, 50), (112, 138, 52), (140, 152, 58)]
MECH_JASNY = [(164, 176, 66), (148, 168, 70), (176, 184, 74)]
BLASK = (52, 228, 220)
BLASK_JASNY = (176, 255, 246)
WNETRZE = (236, 250, 240)

# obrys łuski: (du w szerokościach łuski, dθ w wysokościach rzędu); czubek w dół
OBRYS = [(-0.50, -0.50), (0.50, -0.50), (0.56, 0.22), (0.53, 0.68), (0.31, 1.14), (0.0, 1.50),
         (-0.31, 1.14), (-0.53, 0.68), (-0.56, 0.22)]


def mieszaj(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def jasniej(c, ile):
    return tuple(min(255, int(x + ile)) for x in c)


def promien(theta):
    return (1.0 - K.ZWEZENIE * math.cos(theta)) * math.sin(theta)


def main():
    r = random.Random(ZIARNO)
    w, h = W * SS, H * SS
    kolor = Image.new("RGB", (w, h), KORA_DOL)
    blask = Image.new("L", (w, h), 0)
    dk, db = ImageDraw.Draw(kolor), ImageDraw.Draw(blask)
    pas = math.pi / RZEDY
    rmax = max(promien(math.pi * i / 200) for i in range(201))

    def xy(u, theta):
        return (u * w, theta / math.pi * K.V_MAX * h)

    def wielokat(pts, skala, srodek):
        return [(srodek[0] + (x - srodek[0]) * skala, srodek[1] + (y - srodek[1]) * skala) for x, y in pts]

    def plama(sr, rx, ry, kolor, zeby=9):
        pts = []
        for i in range(zeby * 2):
            k = 2 * math.pi * i / (zeby * 2)
            f = r.uniform(0.78, 1.0) if i % 2 else r.uniform(0.92, 1.12)
            pts.append((sr[0] + rx * f * math.cos(k), sr[1] + ry * f * math.sin(k)))
        dk.polygon(pts, fill=kolor)

    # od dna do czubka: wyższe rzędy zachodzą na niższe
    for k in range(RZEDY + 1, -1, -1):
        th = (k - 0.1) * pas
        n = max(4, int(round(N_ROWNIK * promien(min(max(th + 0.5 * pas, 0.05), math.pi - 0.05)) / rmax)))
        faza = (0.5 if k % 2 else 0.0) + r.uniform(-0.05, 0.05)
        poz = k / float(RZEDY)
        kora_rz = mieszaj(KORA_GORA, KORA_SRODEK, min(1.0, poz / 0.4)) if poz < 0.4 else mieszaj(KORA_SRODEK, KORA_DOL, (poz - 0.4) / 0.6)
        for i in range(n):
            u0 = (i + faza) / n
            szer = 1.0 / n
            wys = pas * r.uniform(0.97, 1.05)
            ton = r.randrange(len(MECH))
            kora = jasniej(kora_rz, r.uniform(-6, 8))
            ma_mech = poz > 0.18 and r.random() < 0.82
            plamy = [(r.uniform(-0.05, 0.05), r.uniform(0.66, 0.78), r.uniform(0.25, 0.31), r.uniform(0.27, 0.33))]
            for zaw in (-1, 0, 1):                       # zawinięcie U
                pts = [xy(u0 + zaw + du * szer, th + dt * wys) for du, dt in OBRYS]
                if max(p[0] for p in pts) < 0 or min(p[0] for p in pts) > w:
                    continue
                sr = xy(u0 + zaw, th + 0.4 * wys)
                zamk = pts + [pts[0]]
                # blask w szczelinie pod brzegiem łuski, kontur, kora, jaśniejszy środek, mech, słoje
                dk.line(zamk, fill=BLASK, width=62 * SS, joint="curve")
                db.line(zamk, fill=255, width=54 * SS, joint="curve")
                dk.line(zamk, fill=BLASK_JASNY, width=40 * SS, joint="curve")
                dk.line(zamk, fill=KONTUR, width=22 * SS, joint="curve")
                dk.polygon(pts, fill=kora)
                db.polygon(pts, fill=0)
                dk.polygon(wielokat(pts, 0.78, xy(u0 + zaw - 0.03 * szer, th + 0.55 * wys)), fill=jasniej(kora, 22))
                sx, sy = szer * w, wys / math.pi * K.V_MAX * h
                if ma_mech:
                    for du, dt, rx, ry in plamy:
                        c = xy(u0 + zaw + du * szer, th + dt * wys)
                        plama(c, rx * sx, ry * sy, MECH[ton])
                        plama((c[0] - 0.04 * sx, c[1] - 0.07 * sy), rx * sx * 0.62, ry * sy * 0.55, MECH_JASNY[ton], 7)
                for du, d0, d1 in ((-0.39, 0.38, 0.78), (0.4, 0.42, 0.82), (0.03, 1.08, 1.36), (-0.2, 0.3, 0.42), (0.22, 0.28, 0.42)):
                    a, b = xy(u0 + zaw + du * szer, th + d0 * wys), xy(u0 + zaw + du * szer * 0.82, th + d1 * wys)
                    dk.line([a, b], fill=SLOJE, width=6 * SS)
                p = xy(u0 + zaw - 0.3 * szer, th + 0.5 * wys)
                dk.ellipse((p[0] - 16 * SS, p[1] - 8 * SS, p[0] + 16 * SS, p[1] + 8 * SS), fill=jasniej(kora, 70))

    # linie podziału skorupy (te same co w siatce): w kolorze cienka ciemna kreska, w masce pełny blask
    p = K.Podzial(ZIARNO)
    for linia in p.linie_uv():
        pts = [(u * w, v * h) for u, v in linia]
        dk.line(pts, fill=(30, 66, 58), width=3 * SS)
        db.line(pts, fill=235, width=10 * SS)

    # duży połysk (jak na ikonie): długi łuk i kropka, z przodu po lewej i lustrzanie z tyłu
    pol = Image.new("L", (w, h), 0)
    dp = ImageDraw.Draw(pol)
    for u_c in (0.635, 0.135):
        for t in range(0, 101):
            f = t / 100.0
            th = math.radians(34 + 40 * f)
            u = u_c + 0.018 * math.sin(f * math.pi) - 0.012 * f
            gr = (12 + 20 * math.sin(f * math.pi)) * SS
            x, y = xy(u, th)
            dp.ellipse((x - gr, y - gr * 0.6, x + gr, y + gr * 0.6), fill=225)
        x, y = xy(u_c - 0.004, math.radians(86))
        dp.ellipse((x - 24 * SS, y - 16 * SS, x + 24 * SS, y + 16 * SS), fill=225)
    pol = pol.filter(ImageFilter.GaussianBlur(3 * SS))
    kolor = Image.composite(Image.new("RGB", (w, h), (255, 255, 255)), kolor, pol)
    dk = ImageDraw.Draw(kolor)

    # pasy wnętrza i krawędzi skorupy (poniżej V_MAX)
    dk.rectangle((0, int(K.V_MAX * h), w, h), fill=KONTUR)
    db.rectangle((0, int(K.V_MAX * h), w, h), fill=0)
    dk.rectangle((0, int(K.PAS_WNETRZE[0] * h), w, int(K.PAS_WNETRZE[1] * h)), fill=WNETRZE)
    dk.rectangle((0, int(K.PAS_KRAWEDZ[0] * h), w, int(K.PAS_KRAWEDZ[1] * h)), fill=BLASK_JASNY)
    db.rectangle((0, int(K.PAS_KRAWEDZ[0] * h), w, int(K.PAS_KRAWEDZ[1] * h)), fill=255)

    kolor = kolor.resize((W, H), Image.LANCZOS)
    blask = blask.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.5))
    os.makedirs(os.path.join(TU, "tekstury"), exist_ok=True)
    kolor.save(os.path.join(TU, "tekstury", "las_kolor.png"))
    blask.save(os.path.join(TU, "tekstury", "las_blask.png"))
    kolor.resize((1024, 512)).save(os.path.join(TU, "tekstury", "_las_podglad.jpg"), quality=88)
    print("ok tekstury lasu")


if __name__ == "__main__":
    main()
