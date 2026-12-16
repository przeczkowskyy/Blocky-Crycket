# -*- coding: utf-8 -*-
"""Tekstury Desert Egg (dwa warianty) — ta sama bryła, podział skorupy, UV, połysk i pasy wnętrza co jajka Lasu, Bagna
i Dżungli: `wykoncz()` z swiat/jajka_candy/tekstury_biomow.py (tu z własnym folderem zapisu; tamtych plików nie ruszam).

A „Dune Layers”: falujące warstwy piaskowca jak tort, turkusowa polewa ze złotym brzegiem u góry, słońce i żarzące pęknięcia.
B „Pyramid Tiles”: romby-piramidki (miód, koral, turkus) z turkusową świecącą fugą i turkusowym czubkiem.

    python -B swiat/pustynia_potwory/tekstury_jajka.py   → tekstury/pustynia_{a,b}_{kolor,blask}.png
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, REPO)
from swiat.jajka_candy import tekstury_biomow as T  # noqa: E402

T.TU = TU
K, W, H = T.K, T.W, T.H
KONTUR = (44, 24, 34)


def siatka():
    th = np.minimum(np.arange(H, dtype=np.float32)[:, None] / H / K.V_MAX, 1.0) * math.pi
    al = np.arange(W, dtype=np.float32)[None, :] / W * 2 * math.pi
    return np.broadcast_to(th, (H, W)), np.broadcast_to(al, (H, W))


def pekniecie(dk, db, pts, gr, zar=(255, 122, 30), jasny=(255, 226, 120), ciemny=(120, 40, 24)):
    for rys, barwa, zap in ((dk, ciemny, 12), (dk, zar, 0), (dk, jasny, -gr * 0.6), (db, 255, 4)):
        for i in range(61):
            f = i / 60.0 * (len(pts) - 1)
            a = min(int(f), len(pts) - 2)
            u = f - a
            x, y = (pts[a][k] + (pts[a + 1][k] - pts[a][k]) * u for k in (0, 1))
            g = max(1.5, (gr * (1 - 0.75 * i / 60) + zap) / 2)
            rys.ellipse((x - g, y - g * 0.8, x + g, y + g * 0.8), fill=barwa)


def slonce(dk, db, u0, th0, r, zar=255):
    """Złoty znak słońca: tarcza z promieniami; poziomo rozciągnięty o kurczenie się obwodu."""
    ky = H * K.V_MAX / math.pi
    kx = W / (2 * math.pi) / max(0.3, T.promien(th0)) * (K.WYS / K.SZER)
    X, Y = u0 * W, th0 * ky

    def el(d, q, kol):
        d.ellipse((X - q * kx, Y - q * ky, X + q * kx, Y + q * ky), fill=kol)
    for q, kol in ((0.045, KONTUR), (0.0, (255, 196, 38))):
        for i in range(12):
            a = 2 * math.pi * i / 12
            dl = r * (1.75 if i % 2 == 0 else 1.5) + q * 2.2
            pol = 0.15 + q * 0.5
            pk = [(r * math.sin(a - pol * 1.5), r * math.cos(a - pol * 1.5)), (dl * math.sin(a), dl * math.cos(a)), (r * math.sin(a + pol * 1.5), r * math.cos(a + pol * 1.5))]
            dk.polygon([(X + x * kx, Y - y * ky) for x, y in pk], fill=kol)
        el(dk, r * 1.12 + q, kol)
    el(dk, r * 0.92, KONTUR)
    el(dk, r * 0.84, (255, 138, 30))
    el(dk, r * 0.6, (255, 190, 60))
    el(db, r * 0.84, zar)


def wariant_a():
    r = random.Random(5)
    th, al = siatka()
    GR = [0.0, 0.92, 1.28, 1.62, 1.95, 2.28, 2.62, 9.0]                  # granice warstw (θ)
    BAR = [(18, 172, 160), (255, 214, 140), (240, 108, 82), (250, 178, 52), (206, 92, 148), (242, 140, 48), (126, 84, 196)]
    wyn = np.zeros((H, W, 3), np.float32)
    blask = np.zeros((H, W), np.float32)
    fala = [0 * al]
    for k in range(1, 7):
        f1, f2 = r.uniform(0, 6.28), r.uniform(0, 6.28)
        a = 0.075 if k > 1 else 0.0
        g = GR[k] + a * np.sin(3 * al + f1) + a * 0.45 * np.sin(5 * al + f2)
        if k == 1:                                                       # polewa: zaokrąglone krople
            g = GR[1] + 0.17 * np.abs(np.cos(4.5 * al + 0.4)) ** 0.7 * np.where(np.cos(9 * al) > 2, 1, 1) + 0.06 * np.sin(2 * al + 1)
        fala.append(g)
    fala.append(0 * al + 9.0)
    for k in range(7):
        m = (th >= fala[k]) & (th < fala[k + 1])
        g0, g1 = th - fala[k], fala[k + 1] - th
        b = np.array(BAR[k], np.float32)
        kol = np.broadcast_to(b, (H, W, 3)).copy()
        kol = np.where((g0 < 0.085)[..., None] & (k > 0), np.clip(b * 1.12 + 26, 0, 255), kol)      # jasna faza u góry warstwy
        kol = np.where((g1 < 0.075)[..., None], b * 0.78, kol)                                        # cień u dołu
        sr = (g0 > 0.14) & (g1 > 0.1)
        zyla = np.abs(np.sin((g0 * 26 + 0.5 * np.sin(4 * al + k)))) < 0.14                             # drobne słoje piasku
        kol = np.where((sr & zyla & (k > 0))[..., None], b * 0.9, kol)
        wyn = np.where(m[..., None], kol, wyn)
    for k in range(1, 7):
        d = np.abs(th - fala[k])
        sz = 0.05 if k == 1 else 0.03
        wyn = np.where((d < sz + 0.022)[..., None], np.array(KONTUR, np.float32), wyn)
        wyn = np.where((d < sz)[..., None], np.array((255, 200, 64) if k in (1, 3, 5) else (255, 240, 206), np.float32), wyn)
        blask = np.maximum(blask, np.where(d < sz, 150 if k in (1, 3, 5) else 0, 0))
    kolor = Image.fromarray(np.clip(wyn, 0, 255).astype(np.uint8), "RGB")
    bl = Image.fromarray(blask.astype(np.uint8), "L")
    dk, db = ImageDraw.Draw(kolor), ImageDraw.Draw(bl)
    for u0 in (0.5, 0.0, 1.0):
        slonce(dk, db, u0, 1.52, 0.235)
    for u0 in (0.5, 0.0, 1.0):
        def q(p):
            return [(u0 * W + x, y * H) for x, y in p]
        pekniecie(dk, db, q([(150, 0.63), (112, 0.67), (138, 0.71), (84, 0.755), (100, 0.79)]), 20)
        pekniecie(dk, db, q([(138, 0.71), (190, 0.75), (178, 0.79)]), 14)
        pekniecie(dk, db, q([(-250, 0.50), (-206, 0.54), (-232, 0.59), (-176, 0.64)]), 18)
    T.wykoncz("pustynia_a", kolor, bl, 1, (196, 104, 70), (255, 240, 210), (255, 180, 80), KONTUR)


def wariant_b():
    r = random.Random(9)
    th, al = siatka()
    # współrzędna Merkatora na jaju: romby wszędzie mają podobne proporcje i maleją ku biegunom
    n = 4000
    t = np.linspace(0.02, math.pi - 0.02, n)
    pr = K.SZER / 2 * (1 - K.ZWEZENIE * np.cos(t)) * np.sin(t)
    y = K.WYS / 2 * np.cos(t)
    ds = np.hypot(np.gradient(pr, t), np.gradient(y, t))
    m = np.cumsum(ds / np.maximum(pr, 1e-3)) * (t[1] - t[0])
    m -= np.interp(math.pi * 0.55, t, m)
    M = np.interp(np.clip(th, 0.02, math.pi - 0.02), t, m)
    N = 9
    p = al / (2 * math.pi) * N
    q = M / (2 * math.pi) * N / 1.18
    a, b = p + q + 100.0, p - q + 100.0
    ia, ib = np.floor(a).astype(int), np.floor(b).astype(int)
    fa, fb = a - ia - 0.5, b - ib - 0.5
    rzad = ia - ib
    kol_ = (ia + ib) % (2 * N)
    MIOD, KORAL, TURK, KREM = (246, 166, 40), (236, 92, 70), (20, 170, 158), (255, 208, 120)
    paleta = {-4: TURK, -3: TURK, -2: MIOD, -1: KREM, 0: KORAL, 1: MIOD, 2: KORAL, 3: MIOD, 4: TURK}
    baza = np.zeros((H, W, 3), np.float32)
    for rz in range(-12, 13):
        for k in range(2 * N):
            ms = (rzad == rz) & (kol_ == k)
            if ms.any():
                c = paleta.get(rz, TURK)
                if rz in (0, 1) and r.random() < 0.18:
                    c = TURK
                baza[ms] = T.jasniej(c, r.uniform(-8, 8))
    brzeg = 0.5 - np.maximum(np.abs(fa), np.abs(fb))
    # piramidka: cztery ścianki, światło z góry-lewej
    sc = np.where(np.abs(fa) > np.abs(fb), np.where(fa < 0, 1.2, 0.78), np.where(fb > 0, 1.04, 0.92))
    wyn = np.clip(baza * sc[..., None] + np.where(sc > 1.1, 14, 0)[..., None], 0, 255)
    czub = brzeg > 0.40
    wyn = np.where(czub[..., None], np.clip(baza * 1.25 + 34, 0, 255), wyn)
    wyn = np.where((brzeg < 0.085)[..., None], np.array(KONTUR, np.float32), wyn)
    fuga = brzeg < 0.048
    wyn = np.where(fuga[..., None], np.array((70, 236, 214), np.float32), wyn)
    blask = np.where(fuga, 200, 0).astype(np.float32)
    cz = th < 0.5                                                        # czubek: gładka polewa ze złotym pierścieniem
    wyn = np.where(cz[..., None], np.array((20, 170, 158), np.float32), wyn)
    blask = np.where(cz, 0, blask)
    for dol, gor, c in ((0.44, 0.62, KONTUR), (0.47, 0.59, (255, 200, 56))):
        wyn = np.where(((th > dol) & (th < gor))[..., None], np.array(c, np.float32), wyn)
        blask = np.where((th > dol) & (th < gor), 0, blask)
    kolor = Image.fromarray(np.clip(wyn, 0, 255).astype(np.uint8), "RGB")
    bl = Image.fromarray(blask.astype(np.uint8), "L")
    dk, db = ImageDraw.Draw(kolor), ImageDraw.Draw(bl)
    for u0 in (0.5, 0.0, 1.0):
        slonce(dk, db, u0, 1.42, 0.2, 0)
        pekniecie(dk, db, [(u0 * W + x, v * H) for x, v in ((150, 0.60), (104, 0.65), (136, 0.70), (70, 0.75), (84, 0.80))], 20,
                  (70, 236, 214), (226, 255, 248), (14, 70, 76))
    T.wykoncz("pustynia_b", kolor, bl, 1, (150, 74, 60), (255, 240, 210), (130, 246, 226), KONTUR)


if __name__ == "__main__":
    wariant_a()
    wariant_b()
