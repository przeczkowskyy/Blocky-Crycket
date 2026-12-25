#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tekstury placu w pixel arcie: jeden atlas rysowany w kodzie (własne wzory, bez cudzych grafik).

python -B Crycket11/narzedzia/piksele_atlas.py [--podglad <plik.png>]
  → assets/processed/Crycket11/C11APixel.png            (1024 × 1024, każdy piksel powiększony 4 razy bez wygładzania)
  → Crycket11/zrodla/wspolne/PikseleAtlas.luau          (gdzie w atlasie leży każdy obrazek i jaki ma kształt)
Potem: tools/asset_wgraj_serie.py C11APixel, a numer obrazu wpisuje się w Piksele.luau.

Pole ma 16 × 16 pikseli i pokrywa 4 × 4 study. Wokół każdego obrazka jest zapas (G pikseli), żeby z daleka nie mieszał się z sąsiadem:
pola zawijają się w nim same na siebie, a wycinanki (kwiaty, but, napisy) rozlewają swoją barwę brzegu.
"""
import math, os, random, sys
import numpy as np
from PIL import Image

TU = os.path.dirname(os.path.abspath(__file__))
C11 = os.path.dirname(TU)
WY = os.path.join(os.path.dirname(C11), "assets", "processed", "Crycket11", "C11APixel.png")
LUA = os.path.join(C11, "zrodla", "wspolne", "PikseleAtlas.luau")
S, BOK, G, N = 4, 256, 2, 16  # powiększenie, bok atlasu w pikselach, zapas, bok pola

# ---------------------------------------------------------------- palety: od światła do cienia, cień idzie w stronę fioletu
def h(s): return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
def rampa(s): return [h(x) for x in s.split()]
TRAWA = rampa("a4e868 88da62 70c854 5cb84e 46a04c 34804c")
JASNA = rampa("b8f27a a0e86c 88da62 74ca56 5cb450 469a4c")
CIEMNA = rampa("88da62 74cc58 60bc4e 4eaa4a 3c9248 2e764a")
PIASEK = rampa("fff0c4 fae0a4 f2cc88 e0b06e c28e58 9a6a4e")
KAMIEN = rampa("f4f0f6 dcd6e2 c0bace a29cb8 807a9e 5e567e")
DREWNO = rampa("eab878 d29656 b87842 985c38 764434 56302e")
ZIEMIA = rampa("dca46a c48650 a86c42 8a5238 6c3e34 502e30")
LISC = rampa("9ae45c 72cc4e 52b248 389446 287646 1e5a44")
SAD = rampa("c4f06c a0dc56 7ec64c 60ac46 468e44 347044")
IGLA = rampa("7cd884 54bc70 38a060 268454 1c684c 164e46")
CZERW = rampa("ff9a7c fa6e58 ee423a cc2c40 a01e42 74163e")
POMAR = rampa("ffd27a ffb45a ff9632 e87428 c05230 8e3a34")
ZLOTO = rampa("fff2a0 ffdc62 ffbe3a ee9a2a c87428 965430")
ZIEL = rampa("90e87c 5ed068 2eaa54 1e8c50 166e4c 125444")
MORSKI = rampa("a4f0ea 74dcdc 4cbeca 349eb4 267e9c 1e5e7e")
BLEKIT = rampa("8cccff 5ca8fa 3084f0 2464d2 204aa8 1c367e")
FIOLET = rampa("ccaafc ac82f4 8a5ce8 6e42c8 54309e 3e2474")
ROZ = rampa("ffc2dc ff9cc4 ff7ab0 e4589a b63e82 842c68")
BIEL = rampa("fffdf6 f4f0ee e2dce8 c8c0d8 a49cc0 7e76a2")
KREM = rampa("fff8e0 fcecc4 f2d8a4 deba86 bc946e 90705e")
GRAFIT = rampa("8e88a8 6c6688 524c6e 3e3858 2e2844 201c32")
ATRAMENT = rampa("7a5cd0 5a40a8 422c84 34226c 281a56 1c1240")
ZAGRODY = [CZERW, POMAR, ZIEL, BLEKIT, FIOLET, ROZ]  # kolejność jak Lobby.BARWY_ZAGROD
ZAGRODY = [rampa("ffb4a8 ff968e ff7878 e25a68 b4405c 80304e"), rampa("ffe09a ffc870 ffaa46 e88a36 be6636 8c483a"),
           rampa("b4f090 90e076 6ece60 50b054 3a904e 2c6e48"), rampa("a8e0ff 7cc8ff 50b0fa 3a8edc 2e6cb4 264e88"),
           rampa("d8c0ff c09cfc a67af4 8860d2 6a48a8 4c347c"), rampa("ffc8e8 ffa2d8 fa78c8 da5aac ae448a 7e326a")]
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
def prog(x, y): return BAYER[y % 4][x % 4]

OBR = {}  # nazwa → (tablica RGBA, rodzaj)   rodzaj: "pole" (zawija się) albo "wycinanka"
KOL = []
def zapisz(n, a, rodzaj="pole"):
    assert n not in OBR, n
    OBR[n] = (np.array(a, dtype=np.uint8), rodzaj); KOL.append(n)
def pusty(w=N, hh=N, k=None):
    a = np.zeros((hh, w, 4), np.uint8)
    if k is not None: a[:, :] = (*k, 255)
    return a
def pt(a, x, y, k, zaw=True):
    H, W = a.shape[:2]
    if zaw: x %= W; y %= H
    if 0 <= x < W and 0 <= y < H: a[y, x] = (*k, 255)
def pr(a, x0, y0, x1, y1, k):  # prostokąt włącznie
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1): pt(a, x, y, k, False)
def los(z): return random.Random(z)

# ---------------------------------------------------------------- ziemia
def trawa(r, z, kepek, kwiat=None):
    a, R = pusty(k=r[2]), los(z)
    for _ in range(5): # większe plamy o ton jaśniejsze, rzadkie
        x, y = R.randrange(N), R.randrange(N)
        for dx in range(-2, 3):
            for dy in range(-1, 2):
                if abs(dx) + abs(dy) * 1.6 < 2.7 and (x + dx + y + dy) % 2 == 0: pt(a, x + dx, y + dy, r[1])
    zaj = []
    for _ in range(kepek):  # źdźbła: jasny czubek, ciemna nasada
        for _ in range(20):
            x, y = R.randrange(N), R.randrange(N)
            if all(min(abs(x - u), N - abs(x - u)) + min(abs(y - v), N - abs(y - v)) > 4 for u, v in zaj): break
        zaj.append((x, y))
        w = R.randrange(3)
        if w == 0: q = [(0, 0, 1), (0, 1, 3), (1, 1, 3), (2, 0, 1)]
        elif w == 1: q = [(0, 0, 0), (0, 1, 1), (0, 2, 3)]
        else: q = [(0, 0, 1), (1, 1, 3), (2, 0, 1), (2, 1, 3)]
        for dx, dy, i in q: pt(a, x + dx, y + dy, r[i])
    if kwiat:
        for i in range(3):
            x, y = R.randrange(1, 14) , 2 + i * 5
            k = kwiat[i % len(kwiat)]
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): pt(a, x + dx, y + dy, k[0] if dy < 1 else k[2])
            pt(a, x, y, ZLOTO[2] if k is not ZLOTO else CZERW[2]); pt(a, x + 1, y + 1, r[4])
    return a
def bruk(z):  # płyty 8 × 8 w dwóch odcieniach, z jasną krawędzią od góry
    r, a, R = PIASEK, pusty(), los(z)
    for i in range(2):
        for j in range(2):
            t = 1 if (i + j) % 2 == 0 else 2
            for y in range(8):
                for x in range(8):
                    k = t
                    if x == 7 or y == 7: k = 3
                    elif x == 0 or y == 0: k = t - 1
                    pt(a, i * 8 + x, j * 8 + y, r[k])
            for _ in range(3):
                x, y = R.randrange(1, 6), R.randrange(1, 6)
                pt(a, i * 8 + x, j * 8 + y, r[t + 1]); pt(a, i * 8 + x + 1, j * 8 + y, r[t + 1] if R.random() < .4 else r[t])
            if R.random() < .5: pt(a, i * 8 + 7, j * 8 + 7, r[2])
    return a
def zacieniuj(a, ile, m=(0.70, 0.76, 0.84)):  # cień z punktów: ile ćwiartek pikseli przechodzi w ciemniejszą barwę
    b = a.copy()
    for y in range(a.shape[0]):
        for x in range(a.shape[1]):
            if prog(x, y) < ile / 4:
                c = a[y, x, :3].astype(float)
                b[y, x, :3] = (c * m).astype(np.uint8)
    return b
for i in range(3):
    t = trawa(TRAWA, 11 + i, (5, 7, 3)[i])
    for c in range(5): zapisz("trawa%d_%d" % (i + 1, c), zacieniuj(t, c))
for i in range(2):
    t = bruk(31 + i)
    for c in range(5): zapisz("bruk%d_%d" % (i + 1, c), zacieniuj(t, c, (0.80, 0.73, 0.74)))
zapisz("laka1", trawa(TRAWA, 41, 3, [BIEL, ROZ, BIEL]))
zapisz("laka2", trawa(TRAWA, 47, 3, [ZLOTO, FIOLET, ZLOTO]))
for i in range(2):
    zapisz("pasA%d" % (i + 1), trawa(JASNA, 51 + i, 4 + i))
    zapisz("pasB%d" % (i + 1), trawa(CIEMNA, 61 + i, 4 + i))

# ---------------------------------------------------------------- budulec
def szum(a, r, R, ile, od, do):
    for _ in range(ile):
        x, y = R.randrange(N), R.randrange(N)
        for i in range(od, do + 1):
            if tuple(a[y, x, :3]) == r[i]: pt(a, x, y, r[min(5, i + 1)]); break
def cegly(r, z, wys=8, szer=16, mech=False):
    a, R = pusty(), los(z)
    for y in range(N):
        rz = y // wys
        for x in range(N):
            q = (x + (szer // 2 if rz % 2 else 0)) % szer
            nr = ((x + (szer // 2 if rz % 2 else 0)) // szer) % (N // szer) + rz * 7
            t = 1 + (los(z * 31 + nr).random() > .5)
            v = y % wys
            k = 4 if v == wys - 1 or q == szer - 1 else t - 1 if v == 0 or q == 0 else t + 1 if v == wys - 2 or q == szer - 2 else t
            pt(a, x, y, r[k])
    szum(a, r, R, 14, 1, 2)
    if mech:
        for _ in range(3):
            x, y = R.randrange(N), R.choice((0, 8))
            for d in range(R.randrange(3, 6)):
                pt(a, x + d, y, LISC[1]); pt(a, x + d, y + 1, LISC[2 + d % 2])
                if d % 3 == 1: pt(a, x + d, y + 2, LISC[3])
    return a
def deski(r, z, ile=4, pion=False, t=2):  # deski po 4 piksele; t: jasność
    a, R = pusty(), los(z)
    w = N // ile
    for i in range(ile):
        zl = R.randrange(3, 13)
        for y in range(w):
            for x in range(N):
                k = t - 1 if y == 0 else t + 2 if y == w - 1 else t
                if x == zl and y < w - 1: k = t + 1
                if x == zl + 1 and y < w - 1: k = t - 1
                pt(a, x, i * w + y, r[min(5, k)])
        for _ in range(2):
            x, y, d = R.randrange(N), i * w + R.randrange(1, max(2, w - 1)), R.randrange(2, 5)
            for q in range(d): pt(a, x + q, y, r[min(5, t + 1)])
        for x in (zl - 2, zl + 3): pt(a, x, i * w + 1, r[min(5, t + 2)])
    return np.transpose(a, (1, 0, 2)) if pion else a
def liscie(r, z, kwiaty=None):
    a, R = pusty(k=r[4]), los(z)
    for i in range(30):
        x, y = R.randrange(N), R.randrange(N)
        t = 1 + (i % 3 == 0) + (i < 12)
        for dx, dy, d in ((0, 0, 0), (1, 0, 0), (-1, 0, 0), (0, -1, -1), (1, -1, -1), (0, 1, 1), (-1, 1, 1), (2, 1, 2), (1, 1, 1)):
            pt(a, x + dx, y + dy, r[max(0, min(5, t + d))])
    if kwiaty:
        for i, k in enumerate(kwiaty):
            x, y = (3, 11, 6)[i], (4, 7, 12)[i]
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    if abs(dx) + abs(dy) < 3: pt(a, x + dx, y + dy, k[0] if dy < 0 or dx < 0 else k[2] if dx + dy > 1 else k[1])
            pt(a, x, y, ZLOTO[2] if k is not ZLOTO else POMAR[3]); pt(a, x + 1, y, ZLOTO[3] if k is not ZLOTO else POMAR[4])
    return a
def gladkie(r, z, t=2):  # materiał: jedna barwa z rzadkim punktowaniem
    a, R = pusty(k=r[t]), los(z)
    for y in range(N):
        for x in range(N):
            if (x + 2 * y) % 8 == 0 and y % 4 == 1: pt(a, x, y, r[t - 1])
            if (x + 2 * y) % 8 == 4 and y % 4 == 3: pt(a, x, y, r[t + 1])
    return a
def futro(r, z, t=2):
    a, R = pusty(k=r[t]), los(z)
    for _ in range(9):
        x, y, k = R.randrange(N), R.randrange(N), R.choice((t - 1, t - 1, t + 1))
        pt(a, x, y, r[k]); pt(a, x, y + 1, r[k])
        if R.random() < .5: pt(a, x + 1, y + 1, r[k])
    return a
def dachowki(r):
    a = pusty()
    for y in range(N):
        rz, v = y // 4, y % 4
        for x in range(N):
            u = (x + (4 if rz % 2 else 0)) % 8
            k = 1 if v == 0 else 2
            if v == 3: k = 4 if u in (0, 7) else 3
            if u == 7 and v < 3: k = 3
            if u == 1 and v in (1, 2): k = 1
            pt(a, x, y, r[k])
    return a
def pasy(r):  # daszek: barwny pas i biały pas, z cieniem przy szwie
    a = pusty()
    for y in range(N):
        for x in range(N):
            q, u = (r, x) if x < 8 else (BIEL, x - 8)
            k = 1 if u == 0 else 3 if u == 7 else 2 if q is r else 0
            if q is BIEL and u == 0: k = 0
            if q is BIEL and u == 7: k = 2
            pt(a, x, y, q[k])
    return a
zapisz("kamien1", cegly(KAMIEN, 3)); zapisz("kamien2", cegly(KAMIEN, 4, mech=True))
zapisz("cegla", cegly(KREM, 5, 4, 8)); zapisz("dach", dachowki(CZERW))
zapisz("deski", deski(DREWNO, 1)); zapisz("kora", deski(DREWNO, 2, 4, True, 3))
a = pusty(k=DREWNO[1])
for q, k in ((7, 4), (5, 1), (4, 3), (3, 1), (2, 2), (1, 1)):
    for y in range(N):
        for x in range(N):
            if max(abs(x - 7.5), abs(y - 7.5)) <= q + .5: pt(a, x, y, DREWNO[k])
zapisz("sloje", a)
for n, r, z in (("lisc", LISC, 1), ("sad", SAD, 2), ("igla", IGLA, 3)):
    for i in range(2): zapisz("%s%d" % (n, i + 1), liscie(r, z * 10 + i))
zapisz("lisc3", liscie(LISC, 14, [ROZ, BIEL, ZLOTO])); zapisz("lisc4", liscie(LISC, 15, [BIEL, FIOLET, ROZ]))
a = liscie(SAD, 25)
for x, y in ((3, 4), (11, 9), (6, 13)):
    for dx, dy, k in ((0, 0, 1), (1, 0, 2), (0, 1, 2), (1, 1, 3), (0, -1, None)):
        pt(a, x + dx, y + dy, CZERW[k] if k is not None else ZIEMIA[4])
zapisz("sad3", a)
for n, r in (("morski", MORSKI), ("krem", KREM), ("fiolet", FIOLET), ("czerw", CZERW), ("ziel", ZIEL), ("blekit", BLEKIT), ("biel", BIEL), ("zloto", ZLOTO)):
    zapisz("d_" + n, deski(r, len(n) * 7, t=1 if n in ("krem", "biel", "morski") else 2))
def posadzka(r):
    a = pusty()
    def jas(i, m): return tuple(int(c + (255 - c) * m) for c in r[i])
    for y in range(N):
        for x in range(N):
            t = 0 if (x // 8 + y // 8) % 2 == 0 else 1
            u, v = x % 8, y % 8
            k = jas(1, .42) if t == 0 else jas(1, .22)
            if u == 7 or v == 7: k = jas(2, .05)
            elif u == 0 or v == 0: k = jas(0, .5 if t == 0 else .3)
            pt(a, x, y, k)
    return a
for i, r in enumerate(ZAGRODY):
    zapisz("z%d" % (i + 1), deski(r, 70 + i)); zapisz("p%d" % (i + 1), posadzka(r))
for n, r in (("czerw", CZERW), ("ziel", ZIEL), ("blekit", BLEKIT)):
    zapisz("pasy_" + n, pasy(r))
    s = pusty(16, 6)
    for q, x0, t in ((r, 0, 2), (BIEL, 8, 0)):  # falbana: dwa półkola
        for y in range(6):
            w = (0, 0, 0, 1, 2, 3)[y]
            for x in range(w, 8 - w): pt(s, x0 + x, y, q[t + 2 if y == 5 or x == 7 - w else t + 1 if y == 4 else t], False)
    zapisz("falbana_" + n, s, "wycinanka")
zapisz("m_czerw", gladkie(CZERW, 1)); zapisz("m_biel", gladkie(BIEL, 2, 1)); zapisz("m_blekit", gladkie(BLEKIT, 3)); zapisz("m_grafit", gladkie(GRAFIT, 4))
zapisz("m_ziel", gladkie(ZIEL, 5)); zapisz("m_pomar", gladkie(POMAR, 6)); zapisz("m_fiolet", gladkie(FIOLET, 7)); zapisz("m_atrament", gladkie(ATRAMENT, 8))
zapisz("futro", futro(ZLOTO, 1)); zapisz("futro_jasne", futro(rampa("fffbe0 fff4c4 ffe8a0 f4cc78 d8a460 aa7a54"), 2, 1))
a = futro(ZLOTO, 3)
for y in range(N):  # pręgi
    if y % 8 in (2, 3, 4):
        for x in range(N): pt(a, x, y, POMAR[3 if y % 8 < 4 else 4])
zapisz("futro_pregi", a)
a = pusty(k=BIEL[0])
for y in range(N):
    for x in range(N):
        if prog(x, y) < (y - 6) / 14: pt(a, x, y, h("dfeafc"))
zapisz("chmura", a); zapisz("chmura_dol", gladkie([h("ffffff"), h("e6effc"), h("d6e4f8"), h("c2d4f0"), h("b0c4e6"), h("9ab0d8")], 1, 2))
def skarpa(r, okap):  # bok pagórka: zielone zbocze z kępami, u góry jaśniejsza trawa zwisa jak grzywka
    a, R = pusty(k=r[3]), los(8)
    for _ in range(9):
        x, y = R.randrange(N), R.randrange(N)
        pt(a, x, y, r[2]); pt(a, x + 1, y, r[2]); pt(a, x, y + 1, r[4]); pt(a, x + 1, y + 1, r[4]); pt(a, x + 2, y + 1, r[4])
    if okap:
        for x in range(N):
            g = (4, 3, 3, 5, 6, 4, 3, 4, 5, 5, 3, 4, 6, 5, 4, 3)[x]
            for y in range(g + 1): pt(a, x, y, r[1 if y == 0 else 2 if y < g else 4])
    return a
zapisz("zbocze", skarpa(TRAWA, False)); zapisz("skarpa", skarpa(TRAWA, True))
a = pusty()  # kosz pleciony
for y in range(N):
    for x in range(N):
        u, v = x % 8, y % 8
        gora = (u < 4) == (v < 4)
        k = (1 if v % 4 == 0 else 3 if v % 4 == 3 else 2) if gora else (2 if u % 4 == 0 else 4 if u % 4 == 3 else 3)
        pt(a, x, y, DREWNO[k])
zapisz("kosz", a)
a = pusty(k=BIEL[0])
for y in range(N):
    if y % 2: pr(a, 0, y, 15, y, BIEL[2])
zapisz("kartki", a)
a = pusty(k=h("2c54b0"))
for q in range(N):
    for p in (4, 12): pt(a, q, p, h("20408c")); pt(a, p, q, h("20408c"))
for q in range(N):
    for p in (3, 11): pt(a, q, p, BIEL[1]); pt(a, p, q, BIEL[1])
zapisz("siatka", a)
zapisz("tablica", deski(ATRAMENT, 5, 2, t=2))
# półki z towarem: 16 × 16, tło sklepu, na dole deska
def polka(tlo, t):
    a = pusty(k=tlo[t])
    for y in range(12):
        for x in range(N):
            if prog(x, y) < (4 - y) / 6: pt(a, x, y, tlo[t + 1])
    pr(a, 0, 13, 15, 13, DREWNO[0]); pr(a, 0, 14, 15, 14, DREWNO[2]); pr(a, 0, 15, 15, 15, DREWNO[4])
    return a
a = polka(MORSKI, 3)
for x, r, w in ((0, CZERW, 7), (8, BLEKIT, 8)):  # pudełka na buty
    for y0, q in ((7, r), (1, ZLOTO if r is CZERW else ZIEL)):
        pr(a, x, y0, x + w - 1, y0 + 1, q[1]); pr(a, x, y0 + 2, x + w - 1, y0 + 5, q[2]); pr(a, x + w - 1, y0, x + w - 1, y0 + 5, q[3]); pr(a, x + 2, y0 + 3, x + 4, y0 + 4, BIEL[0])
zapisz("towar_buty", a)
a = polka(KREM, 3)
for x0, c in ((0, GRAFIT), (8, CZERW)):  # piłki
    for y in range(8):
        for x in range(8):
            if (x - 3.5) ** 2 + (y - 3.5) ** 2 < 14.5: pt(a, x0 + x, 5 + y, BIEL[2 if x + y > 9 else 0])
    for x, y in ((3, 3), (4, 3), (3, 4), (4, 4), (0, 3), (7, 4), (3, 0), (4, 7), (1, 6), (6, 1)): pt(a, x0 + x, 5 + y, c[3])
zapisz("towar_bramki", a)
a, x = polka(FIOLET, 4), 0
for w, r, g in ((3, CZERW, 11), (2, ZLOTO, 9), (3, BLEKIT, 12), (3, ZIEL, 8), (2, ROZ, 11), (3, POMAR, 10)):  # zeszyty
    pr(a, x, 13 - g, x + w - 1, 12, r[2]); pr(a, x, 13 - g, x, 12, r[1]); pr(a, x + w - 1, 13 - g, x + w - 1, 12, r[4]); pr(a, x, 15 - g, x + w - 1, 15 - g, BIEL[0]); x += w
zapisz("towar_notatniki", a)

# ---------------------------------------------------------------- wycinanki z liter
def rysunek(n, wiersze, kl, dopisz=None):
    H, W = len(wiersze), max(map(len, wiersze))
    a = pusty(W, H)
    for y, w in enumerate(wiersze):
        for x, c in enumerate(w):
            if c not in ". ": pt(a, x, y, kl[c], False)
    if dopisz: dopisz(a)
    zapisz(n, a, "wycinanka")
def kwiatek(n, r, tulipan=False):
    kl = {"a": r[0], "b": r[1], "c": r[2], "d": r[4], "z": ZLOTO[1] if r is not ZLOTO else POMAR[2], "y": ZLOTO[3] if r is not ZLOTO else POMAR[4],
          "g": LISC[1], "h": LISC[2], "i": LISC[4]}
    if tulipan:
        w = ["...a..b..c...",
             "...ab.bb.cc..",
             "...abbbbccc..",
             "...abbbcccd..",
             "...abbbcccd..",
             "....bbcccd...",
             ".....cccd....",
             "......hi.....",
             "......gi.....",
             ".g....gi...g.",
             ".gg...gi..gh.",
             "..gh..gi.ghi.",
             "..ghh.gi.hhi.",
             "...ghhgihhi..",
             "....ghgihi...",
             ".....hgii...."]
    else:
        w = ["....aab......",
             "...aabbc.....",
             ".aa.abc.bb...",
             "aabbzzzbbbc..",
             "aabzzzyybcc..",
             ".bbzzyybbc...",
             "..b.zyy.cd...",
             "...bbccd.....",
             "...bcccd.....",
             ".....gi......",
             ".....gi..gg..",
             ".gg..gi.ghh..",
             ".ghh.gighi...",
             "..ghhgihi....",
             "...hhgii.....",
             ".....gi......"]
    rysunek(n, w, kl)
kwiatek("kw_biel", BIEL); kwiatek("kw_roz", ROZ, True); kwiatek("kw_zloto", ZLOTO, True); kwiatek("kw_fiolet", FIOLET)
kl = {"a": TRAWA[0], "b": TRAWA[1], "c": TRAWA[3], "d": TRAWA[4]}
rysunek("kepa1", ["...a.......a....", "...a...a...ab...", "a..ab..a..ab..a.", "ab..b..ab.ab.ab.", ".b..bb.ab.b..b..", ".bc.bb.bb.bc.bc.", ".cc.bc.bc.cc.cc.", "..cc.cc.cccd.cd.", "..cd.cdcd.cdcd.."], kl)
rysunek("kepa2", ["......a......", ".a....ab...a.", ".ab...bb..ab.", "..bb..bc..bc.", "..bc.bc..bc..", "...ccbc.bcd..", "....cdcdcd..."], kl)
rysunek("fred1", ["bbbbbbbbbbbbbbbb", "bcbbbbcbbbbbbcbb", "cc.bbcc.bbcbcc.b", "c...cc...c.cc..c", "....c......c...."], {"b": TRAWA[2], "c": TRAWA[3]})
rysunek("fred2", ["bbbbbbbbbbbbbbbb", "bbbcbbbbbcbbbbbb", "cbcc.bcbcc.bbcbb", "ccc..cc.c...cc.c", ".c....c......c.."], {"b": TRAWA[2], "c": TRAWA[3]})
LAPA = ["....aa..aa....", "...aaaaaaaa...", "...aaaaaaaa...", "aa.aaa..aaa.aa", "aaa.a....a.aaa", "aaa..aaaa..aaa", ".aa.aaaaaa.aa.", "...aaaaaaaa...", "..aaaaaaaaaa..", "..aaaaaaaaaa..", "..aaaa..aaaa..", "...aa....aa..."]
rysunek("lapa", LAPA, {"a": BIEL[0]})
def lapaDuza():
    a = pusty(28, 26)
    def el(cx, cy, rx, ry):
        for y in range(26):
            for x in range(28):
                if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 < 1: pt(a, x, y, BIEL[0], False)
    el(14, 18.5, 8.4, 6.8); el(3.7, 11.5, 3.4, 4.4); el(10, 5, 3.6, 4.8); el(18, 5, 3.6, 4.8); el(24.3, 11.5, 3.4, 4.4)
    return a
zapisz("lapa2", lapaDuza(), "wycinanka")
rysunek("strzalka", ["......aa......", ".....aaaa.....", "....aaaaaa....", "...aaaaaaaa...", "..aaaaaaaaaa..", ".aaaaaaaaaaaa.", "aaaaaaaaaaaaaa", "bbbbaaaaaabbbb", "....aaaaaa....", "....aaaaaa....", "....aaaaaa....", "....aaaaaa....", "....bbbbbb...."], {"a": BIEL[0], "b": BIEL[3]})

# but: bok trampka, nosek z lewej, 44 × 34
def but():
    W, H = 44, 34
    a = pusty(W, H)
    C, B, N2 = CZERW, BIEL, BLEKIT
    def gora(x):  # od którego wiersza zaczyna się cholewka
        if x >= 25: return 0 + max(0, (x - 40)) // 2 + (3 if x == 43 else 0)
        if x >= 19: return int(1 + (25 - x) * 1.0)
        if x >= 6: return int(7 + (19 - x) * 0.72)
        return int(17 + (6 - x) * 1.4)
    for x in range(W):
        g = gora(x)
        for y in range(g, 26):
            k = C[2]
            if y == g: k = C[0]
            elif y == g + 1: k = C[1]
            elif prog(x, y) < (y - 14) / 16: k = C[3]
            pt(a, x, y, k, False)
    for x in range(W):  # nosek
        g = gora(x)
        for y in range(g, 26):
            if x < 11 and (x - 11) ** 2 / 121 + (y - 26) ** 2 / 90 < 1: pt(a, x, y, B[0 if y < 22 else 1 if y < 24 else 2], False)
            if x < 13 and abs((x - 11) ** 2 / 121 + (y - 26) ** 2 / 90 - 1.12) < .14: pt(a, x, y, C[4], False)
    for y in range(26, 34):  # podeszwa: biała guma i niebieski pas
        zw = 1 if y == 33 else 0
        for x in range(zw, W - zw):
            k = B[0] if y in (26, 27) else N2[1] if y == 28 else N2[2] if y in (29, 30) else B[1] if y == 31 else B[2] if y == 32 else B[3]
            pt(a, x, y, k, False)
    for x in range(2, W - 2, 4): pt(a, x, 32, B[4], False)
    pr(a, 26, 2, 42, 4, ATRAMENT[3]); pr(a, 26, 4, 42, 4, ATRAMENT[2])  # wejście
    pr(a, 25, 5, 43, 6, B[0]); pr(a, 25, 7, 43, 7, B[2])
    for i, (x, y) in enumerate(((13, 13), (16, 11), (19, 8), (22, 6))):  # sznurówki
        for d in range(4): pt(a, x + d, y + d, B[0], False); pt(a, x + d, y + d + 1, B[3], False)
    for y, w in enumerate(LAPA):  # odcisk na boku
        for x, c in enumerate(w):
            if c == "a": pt(a, 27 + x, 11 + y, B[0], False)
    for y in range(9, 26): pt(a, 24 - (y - 9) // 6, y, C[4], False)
    return a
zapisz("but", but(), "wycinanka")
# okładka notatnika 28 × 40
def okladka():
    a = pusty(28, 40, BLEKIT[2])
    for y in range(40):
        for x in range(28):
            if (x + y) % 8 == 0: pt(a, x, y, BLEKIT[1])
    pr(a, 0, 0, 27, 1, BLEKIT[0]); pr(a, 0, 38, 27, 39, BLEKIT[4]); pr(a, 0, 0, 3, 39, BLEKIT[4]); pr(a, 4, 0, 4, 39, BLEKIT[3]); pr(a, 27, 0, 27, 39, BLEKIT[3])
    pr(a, 8, 7, 24, 23, BIEL[0]); pr(a, 8, 23, 24, 23, BIEL[3]); pr(a, 24, 7, 24, 23, BIEL[2])
    for y, w in enumerate(LAPA):
        for x, c in enumerate(w):
            if c == "a": pt(a, 9 + x, 9 + y, BLEKIT[3])
    for y, w in ((28, 17), (32, 12)): pr(a, 8, y, 7 + w, y + 1, ZLOTO[2]); pr(a, 8, y + 1, 7 + w, y + 1, ZLOTO[3])
    return a
zapisz("okladka", okladka(), "obraz")
def olowek():
    a = pusty(10, 44)
    for y in range(44):
        if y < 6: r, t, w = ROZ, 1, 0 if y else 1
        elif y < 9: r, t, w = KAMIEN, 1, 0
        elif y < 33: r, t, w = ZLOTO, 1, 0
        else: r, t, w = KREM, 1, (y - 33) // 2
        for x in range(w, 10 - w):
            k = t - 1 if x < 2 else t if x < 5 else t + 1 if x < 8 else t + 2
            q = r
            if y >= 39: q, k = ATRAMENT, 2 + (x > 5)
            if y in (7,) and r is KAMIEN: k = 3
            pt(a, x, y, q[k], False)
    for x in range(10):
        if x % 4 in (1, 2): pt(a, x, 33, ZLOTO[2], False)
    return a
zapisz("olowek", olowek(), "wycinanka")
def buzia():  # przód głowy pomnika 48 × 40: oczy, nos, pyszczek, pręgi na czole
    a = np.tile(OBR["futro"][0], (3, 3, 1))[:40, :48].copy()
    J, O, E = rampa("fffbe0 fff4c4 ffe8a0 f4cc78 d8a460 aa7a54"), POMAR, h("3a2220")
    for x0 in (15, 22, 29): pr(a, x0, 0, x0 + 3, 9 if x0 == 22 else 6, O[3]); pr(a, x0, 9 if x0 == 22 else 6, x0 + 3, 9 if x0 == 22 else 6, O[4])
    for s in (0, 1):
        def q(x0, y0, x1, y1, k): pr(a, *((x0, y0, x1, y1) if s == 0 else (47 - x1, y0, 47 - x0, y1)), k)
        q(0, 17, 5, 19, O[3]); q(0, 24, 4, 26, O[3])
        q(9, 14, 15, 25, E); q(10, 13, 14, 26, E); q(4, 27, 10, 30, ROZ[1]); q(5, 26, 9, 31, ROZ[1])
    for x0 in (11, 34): pr(a, x0, 15, x0 + 2, 18, BIEL[0]); pr(a, x0 + 2, 22, x0 + 2, 23, BIEL[0])
    for y in range(24, 38):
        for x in range(12, 36):
            if ((x - 23.5) / 11.5) ** 2 + ((y - 31) / 7) ** 2 < 1: pt(a, x, y, J[0 if y < 34 else 1 if y < 36 else 2])
    pr(a, 21, 24, 26, 25, ROZ[2]); pr(a, 22, 26, 25, 27, ROZ[3]); pr(a, 23, 28, 24, 30, E)
    pr(a, 18, 31, 22, 32, E); pr(a, 25, 31, 29, 32, E); pr(a, 16, 30, 17, 31, E); pr(a, 30, 30, 31, 31, E)
    return a
zapisz("buzia", buzia(), "obraz")
rysunek("flaga", ["aaaaaa..........", "abbbbbbbbb......", "abbbbbbbbbbbbb..", "abbbbbbbbbbbbbbb", "abbbbbbbbbbbbbc.", "bbbbbbbbbbccc...", "bbbbbccccc......", "bccccc..........", "cc.............."], {"a": ZLOTO[0], "b": ZLOTO[2], "c": ZLOTO[4]})

# ---------------------------------------------------------------- szyldy sklepów: własna czcionka 5 × 7, gruba, z cieniem
FONT = {"S": ["01111", "11000", "11110", "01111", "00011", "00011", "11110"], "H": ["11011", "11011", "11111", "11111", "11011", "11011", "11011"],
        "O": ["01110", "11011", "11011", "11011", "11011", "11011", "01110"], "E": ["11111", "11000", "11110", "11110", "11000", "11000", "11111"],
        "G": ["01111", "11000", "11000", "11011", "11011", "11011", "01111"], "A": ["01110", "11011", "11011", "11111", "11011", "11011", "11011"],
        "L": ["11000", "11000", "11000", "11000", "11000", "11000", "11111"], "N": ["11001", "11101", "11101", "11111", "10111", "10111", "10011"],
        "T": ["11111", "11111", "01110", "01110", "01110", "01110", "01110"], "B": ["11110", "11011", "11110", "11110", "11011", "11011", "11110"],
        "K": ["11011", "11011", "11110", "11100", "11110", "11011", "11011"]}
def szyld(t, r):
    W, H = 68, 14
    a = pusty(W, H, ATRAMENT[2])
    for x in range(W):
        for y in range(H):
            if (x // 8 + y // 7) % 2 == 0 and prog(x, y) < .25: pt(a, x, y, ATRAMENT[3])
    pr(a, 0, 0, W - 1, 0, r[0]); pr(a, 0, 0, 0, H - 1, r[1]); pr(a, 0, H - 1, W - 1, H - 1, r[3]); pr(a, W - 1, 0, W - 1, H - 1, r[3])
    odst = 7 if len(t) > 6 else 8
    x0 = (W - (len(t) * odst - (odst - 6))) // 2
    for i, c in enumerate(t):
        for y, w in enumerate(FONT[c]):
            for x, b in enumerate(w):
                if b == "1":
                    pt(a, x0 + i * odst + x + 1, 3 + y + 1, ATRAMENT[5])
        for y, w in enumerate(FONT[c]):
            for x, b in enumerate(w):
                if b == "1": pt(a, x0 + i * odst + x, 3 + y, BIEL[0] if y < 5 else BIEL[1])
    return a
zapisz("sz_buty", szyld("SHOES", CZERW), "obraz"); zapisz("sz_bramki", szyld("GOALS", ZIEL), "obraz"); zapisz("sz_notatniki", szyld("NOTEBOOKS", BLEKIT), "obraz")

# ---------------------------------------------------------------- układanie i zapis
def zapas(a, rodzaj):
    H, W = a.shape[:2]
    if rodzaj == "pole":
        return np.pad(a, ((G, G), (G, G), (0, 0)), mode="wrap")[:, :, :3]
    b = np.pad(a, ((G, G), (G, G), (0, 0)), mode="edge" if rodzaj == "obraz" else "constant")
    kr = b[:, :, 3] > 0
    k = b[:, :, :3].astype(int)
    while not kr.all():  # rozlewanie barwy brzegu na puste piksele
        nk, nm = k.copy(), kr.copy()
        for y, x in zip(*np.where(~kr)):
            s = [(y + dy, x + dx) for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)) if 0 <= y + dy < b.shape[0] and 0 <= x + dx < b.shape[1] and kr[y + dy, x + dx]]
            if s: nk[y, x] = np.mean([k[q] for q in s], axis=0); nm[y, x] = True
        k, kr = nk, nm
    return k.astype(np.uint8)
def prostokaty(m):  # wycinanka → jak najmniej prostokątów
    m, out = m.copy(), []
    H, W = m.shape
    while m.any():
        naj = None
        for y in range(H):
            for x in range(W):
                if not m[y, x]: continue
                szer = W - x
                for d in range(H - y):
                    if not m[y + d, x]: break
                    w = 0
                    while w < szer and m[y + d, x + w]: w += 1
                    szer = min(szer, w)
                    if naj is None or szer * (d + 1) > naj[0]: naj = (szer * (d + 1), x, y, szer, d + 1)
        _, x, y, w, d = naj
        m[y:y + d, x:x + w] = False
        out.append((x, y, w, d))
    return out
def krawedzie(m):  # brzeg wycinanki: { x, y, długość, strona }, strona: 1 góra, 2 dół, 3 lewo, 4 prawo
    H, W = m.shape
    q = np.pad(m, 1)
    out = []
    for s, (dy, dx) in ((1, (-1, 0)), (2, (1, 0))):
        for y in range(H):
            x = 0
            while x < W:
                if m[y, x] and not q[y + 1 + dy, x + 1]:
                    d = 1
                    while x + d < W and m[y, x + d] and not q[y + 1 + dy, x + d + 1]: d += 1
                    out.append((x, y, d, s)); x += d
                else: x += 1
    for s, dx in ((3, -1), (4, 1)):
        for x in range(W):
            y = 0
            while y < H:
                if m[y, x] and not q[y + 1, x + 1 + dx]:
                    d = 1
                    while y + d < H and m[y + d, x] and not q[y + d + 1, x + 1 + dx]: d += 1
                    out.append((x, y, d, s)); y += d
                else: y += 1
    return out
atlas = np.zeros((BOK, BOK, 3), np.uint8); atlas[:, :] = TRAWA[2]
gdzie = {}
# pola w kolejności rysowania (sąsiadują podobne barwy), potem reszta od najwyższych
kolej = [n for n in KOL if OBR[n][1] == "pole"] + sorted((n for n in KOL if OBR[n][1] != "pole"), key=lambda n: -OBR[n][0].shape[0])
zajete = np.zeros((BOK, BOK), bool)
for n in kolej:
    a, rodz = OBR[n]
    H, W = a.shape[0] + 2 * G, a.shape[1] + 2 * G
    for y in range(0, BOK - H + 1):
        wolne = None
        for x in range(0, BOK - W + 1):
            if not zajete[y, x] and not zajete[y:y + H, x:x + W].any(): wolne = x; break
        if wolne is not None: break
    else: sys.exit("Atlas pełny przy " + n)
    zajete[y:y + H, wolne:wolne + W] = True
    atlas[y:y + H, wolne:wolne + W] = zapas(a, rodz)
    gdzie[n] = (wolne + G, y + G, a.shape[1], a.shape[0])
Image.fromarray(atlas).resize((BOK * S, BOK * S), Image.NEAREST).save(WY, optimize=True)
w = ["-- Zapisuje to narzedzia/piksele_atlas.py; nie poprawiaj ręcznie.",
     "-- nazwa = { x, y, szerokość, wysokość } w pikselach atlasu (bok %d); wycinanki mają jeszcze prostokąty p = { x, y, w, h, … } i brzeg b = { x, y, długość, strona, … }" % BOK,
     "return { BOK = %d, POLE = %d, o = {" % (BOK, N)]
razem = 0
for n in KOL:
    a, rodz = OBR[n]
    s = "\t%s = { %d, %d, %d, %d" % (n, *gdzie[n])
    if rodz == "wycinanka":
        m = a[:, :, 3] > 0
        p, b = prostokaty(m), krawedzie(m)
        razem += len(p)
        s += ", p = { %s }, b = { %s }" % (", ".join("%d, %d, %d, %d" % q for q in p), ", ".join("%d, %d, %d, %d" % q for q in b))
    w.append(s + " },")
open(LUA, "w", encoding="utf-8", newline="\n").write("\n".join(w) + "\n} }\n")
print("obrazków %d, zajęte %.0f%% atlasu, prostokątów w wycinankach %d, %s %d KB" % (len(KOL), 100 * zajete.mean(), razem, os.path.basename(WY), os.path.getsize(WY) // 1024))
if "--podglad" in sys.argv:
    Image.fromarray(atlas).resize((BOK * 5, BOK * 5), Image.NEAREST).save(sys.argv[sys.argv.index("--podglad") + 1])
