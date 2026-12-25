#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Obrazki placu z klocków w pixel arcie: jeden atlas rysowany w kodzie (własne wzory, bez cudzych grafik).

python -B Crycket11/narzedzia/mieszanka_atlas.py [--podglad <plik.png>]
  → assets/processed/Crycket11/C11AMix.png              (1024 × 1024, każdy piksel powiększony 4 razy bez wygładzania)
  → Crycket11/zrodla/wspolne/MieszankaAtlas.luau        (gdzie leży każdy obrazek i która barwa klocka ma którą skórę)
Potem: tools/asset_wgraj_serie.py C11AMix, a numer obrazu wpisuje się w Mieszanka.luau (OBRAZ).
Kwiaty, kępy, siatka bramki i flaga są takie same jak w pikselowym placu; skóry klocków zaczynają się od KLOCEK Z PIKSELOWĄ SKÓRĄ.
Nowa barwa klocka: dopisz wiersz w SKORY (nazwa, rampa, materiał p/d/l/k/c/t/f, który ton jest bazą, przesunięcie klucza barwy).
"""
import math, os, random, sys
import numpy as np
from PIL import Image

TU = os.path.dirname(os.path.abspath(__file__))
C11 = os.path.dirname(TU)
WY = os.path.join(os.path.dirname(C11), "assets", "processed", "Crycket11", "C11AMix.png")
LUA = os.path.join(C11, "zrodla", "wspolne", "MieszankaAtlas.luau")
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
# zagrody w kolejności Lobby.BARWY_ZAGROD
ZAGRODY = [rampa("ffd4c8 ffb0a4 ff8480 ea5c66 bc405a 84304e"), rampa("fff0b0 ffd878 ffb242 f48e32 cc6832 8e4238"),
           rampa("dcffd8 b0ffba 74f294 40cc7c 2a9a68 20685a"), rampa("ccf0ff 98dcff 5cc0ff 3898ea 2c70c0 244a8c"),
           rampa("ecdcff d4b8ff b48cff 9066e2 6e4aba 4c3482"), rampa("ffdef4 ffb8e4 ff8cd2 e462b4 b84294 80306e")]  # o ton jaśniejsze, bo bramy patrzą w cień; zielona idzie w miętę i odcina się od żywopłotu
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

# ---------------------------------------------------------------- materiały i wycinanki
def gladkie(r, z, t=2):  # materiał: jedna barwa z rzadkim punktowaniem
    a, R = pusty(k=r[t]), los(z)
    for y in range(N):
        for x in range(N):
            if (x + 2 * y) % 8 == 0 and y % 4 == 1: pt(a, x, y, r[t - 1])
            if (x + 2 * y) % 8 == 4 and y % 4 == 3: pt(a, x, y, r[t + 1])
    return a
zapisz("m_biel", gladkie(BIEL, 2, 1)); zapisz("m_grafit", gladkie(GRAFIT, 4))  # piłka
a = pusty(k=h("2c54b0"))
for q in range(N):
    for p in (4, 12): pt(a, q, p, h("20408c")); pt(a, p, q, h("20408c"))
for q in range(N):
    for p in (3, 11): pt(a, q, p, BIEL[1]); pt(a, p, q, BIEL[1])
zapisz("siatka", a)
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
rysunek("flaga", ["aaaaaa..........", "abbbbbbbbb......", "abbbbbbbbbbbbb..", "abbbbbbbbbbbbbbb", "abbbbbbbbbbbbbc.", "bbbbbbbbbbccc...", "bbbbbccccc......", "bccccc..........", "cc.............."], {"a": ZLOTO[0], "b": ZLOTO[2], "c": ZLOTO[4]})

# ================================================================ KLOCEK Z PIKSELOWĄ SKÓRĄ
# Skóra klocka: przód 4 i 2 pola szeroki (32 i 16 pikseli), w wysokości pełnego klocka (9) i płytki (3). Inne długości Mieszanka.luau składa z lewego i prawego końca.
# Barwa ma swoją rampę i materiał; klocek o barwie spoza listy bierze skórę neutralną „n” mnożoną przez barwę wierzchołka.
def mie(a, b, q): return tuple(int(x * q + y * (1 - q)) for x, y in zip(a, b))
NEUT = [tuple(int(255 * q) for q in k) for k in ((1, 1, 1), (.97, .97, .97), (.92, .92, .92), (.79, .77, .83), (.62, .59, .71), (.47, .43, .59))]
ZAPAS = {}
def skora(mat, r, w, hh, t, z):
    a, R = pusty(w, hh, r[t]), los(z)
    def T(i): return r[max(0, min(5, i))]
    dol, pr_ = hh - 1, w - 1
    if mat == "p":  # gładki klocek: jasny brzeg z góry i lewej, odblask, punktowany cień przy dole
        if hh > 3:
            for y in range(hh - 4, dol):
                for x in range(w):
                    if prog(x, y) < (y - hh + 5) * .16: pt(a, x, y, T(t + 1))
            pr(a, 2, 2, 4, 2, T(t - 2)); pt(a, 2, 3, T(t - 2)); pt(a, w - 4, 2, T(t - 1)); pt(a, w - 3, 2, T(t - 1))
        else: pr(a, 2, 1, 3, 1, T(t - 1))
    elif mat == "q":  # czysty klocek (zagrody): jasny pas u góry i pełny ciemniejszy pas przy dole, bez kropek
        if hh > 3:
            pr(a, 0, 1, pr_, 1, T(t - 1)); pr(a, 0, dol - 1, pr_, dol - 1, T(t + 1)); pr(a, 2, 3, 3, 3, T(t - 2)); pt(a, 2, 4, T(t - 2))
        else: pr(a, 2, 1, 3, 1, T(t - 1))
    elif mat == "d":  # drewno: dwie deski na klocek, słoje i kołki
        for y in range(hh):
            if hh > 3 and y == 4: pr(a, 0, y, pr_, y, T(t + 1))
            if hh > 3 and y == 5: pr(a, 0, y, pr_, y, T(t - 1))
        for y in ((1, 2, 3, 6, 7) if hh > 3 else (1,)):
            for _ in range(w // 16):
                x, d = R.randrange(2, w - 5), R.randrange(2, 6)
                pr(a, x, y, min(pr_ - 1, x + d), y, T(t + (1 if R.random() < .6 else -1)))
        if hh > 3:
            for x in (2, w - 3): pt(a, x, 2, T(t + 2)); pt(a, x, 7, T(t + 2))
    elif mat == "l":  # liście: spokojna plama, parę listków o pół tonu; światło i cień robi barwa klocków, nie obrazek
        L1, L3 = mie(T(t - 1), T(t), .55), mie(T(t + 1), T(t), .55)
        for i in range(w // 8 if hh > 3 else w // 16):
            x, y = i * (8 if hh > 3 else 16) + R.randrange(1, 4), 2 + (i % 2) * 3 if hh > 3 else 1
            for dx, dy, q in ((0, 0, L1), (1, 0, L1), (2, 0, L1), (0, 1, L1), (3, 1, L3), (1, 1, L3), (2, 1, L3)) if hh > 3 else ((0, 0, L1), (1, 0, L1)): pt(a, x + dx, y + dy, q, False)
        pr(a, 0, 0, pr_, 0, L1); pr(a, 0, dol, pr_, dol, mie(T(t + 1), T(t), .9 if hh > 3 else .7)); pr(a, pr_, 1, pr_, dol, L3)
        return a
    elif mat == "k":  # kamień: łaty i rysy
        for _ in range(w * hh // 24):
            x, y = R.randrange(1, w - 3), R.randrange(hh)
            pr(a, x, y, x + R.randrange(1, 3), y, T(t + 1 if R.random() < .7 else t - 1))
        if hh > 3:
            for x0 in range(10, w - 4, 14):
                for i, (dx, dy) in enumerate(((0, 0), (1, 1), (1, 2), (2, 3))): pt(a, x0 + dx, 3 + dy, T(t + 2))
            for x in range(w):
                if prog(x, 6) < .4: pt(a, x, 7, T(t + 1))
    elif mat == "c":  # drobna cegła: dwa rzędy na klocek
        for y in range(hh):
            rz = 0 if y < 5 else 1
            for x in range(w):
                q = (x + 4 * rz) % 8
                if hh > 3 and y == 4: pt(a, x, y, T(t + 1))
                elif q == 7 and y < dol: pt(a, x, y, T(t + 1))
                elif (q == 0 or y == 5) and hh > 3: pt(a, x, y, T(t - 1))
        for x0 in range(0, w, 8):
            if R.random() < .5 and hh > 3: pr(a, x0 + 1, 1, min(pr_, x0 + 6), 3, T(t + 1) if R.random() < .35 else T(t - 1))
    elif mat == "t":  # tkanina daszku: fałdy
        for y in range(hh):
            for x in range(w):
                q = x % 4
                if q == 1: pt(a, x, y, T(t - 1))
                elif q == 3 and (y + x // 4) % 2 == 0: pt(a, x, y, T(t + 1))
    elif mat in ("f", "g"):  # futro: krótkie kreski; g: z pręgą
        for _ in range(w * hh // 30):
            x, y = R.randrange(1, w - 2), R.randrange(hh)
            q = T(t - 1 if R.random() < .65 else t + 1); pt(a, x, y, q); pt(a, x, y + 1, q, False)
        if mat == "g":
            if hh > 3: pr(a, 0, 3, pr_, 5, POMAR[3]); pr(a, 0, 6, pr_, 6, POMAR[4])
            else: pr(a, 0, 1, pr_, 1, POMAR[3])
    # wspólne dla wszystkich: jasna krawędź z góry i lewej, ciemna z dołu i prawej, czyli spoina
    m = mat == "l"
    for x in range(w):
        if not m or R.random() < .6: pt(a, x, 0, T(t - 1))
        pt(a, x, dol, T(t + (2 if hh > 3 else 1)))
    for y in range(hh):
        if not m or y % 2: pt(a, 0, y, T(t - 1))
        pt(a, pr_, y, T(t + (2 if mat in "lk" else 1)))
    if hh > 3: pt(a, 0, 0, T(t - 2) if not m else T(t)); pt(a, pr_, dol, T(t + 3))
    return a
def prz(k, d): return "%02x%02x%02x" % (k[0], k[1], k[2] + d)
LISC2 = rampa("c8f078 a4e25e 80cc4e 5cb048 409048 2e7044")
JFUTRO = rampa("fffbe0 fff4c4 ffe8a0 f4cc78 d8a460 aa7a54")
WISNIA = rampa("ffe2ee ffbcd8 ff9ac4 ee78ac cc5890 98407a")
WISNIA2 = rampa("fff6fa ffe0ee ffc6de f6a4c8 dc80ac a85c90")
SKORY = [("czerw", CZERW, "p", 2, 0), ("blekit", BLEKIT, "p", 2, 0), ("ziel", ZIEL, "p", 2, 0), ("zloto", ZLOTO, "p", 2, 0), ("fiolet", FIOLET, "p", 2, 0),
         ("biel", BIEL, "p", 1, 0), ("grafit", GRAFIT, "p", 2, 0), ("atrament", ATRAMENT, "p", 2, 0), ("roz", ROZ, "p", 2, 0), ("pomar", POMAR, "p", 2, 0),
         ("krem", KREM, "c", 1, 0), ("drewno", DREWNO, "d", 2, 0), ("morski", MORSKI, "d", 1, 0), ("lila", FIOLET, "d", 1, 0),
         ("lisc", LISC, "l", 2, 0), ("lisc2", LISC2, "l", 2, 0), ("sad", SAD, "l", 2, 0), ("igla", IGLA, "l", 2, 0), ("wisnia", WISNIA, "l", 2, 0), ("wisnia2", WISNIA2, "l", 2, 0), ("kamien", KAMIEN, "k", 1, 0),
         ("futro", ZLOTO, "f", 2, 1), ("pregi", ZLOTO, "g", 2, 2), ("jasne", JFUTRO, "f", 1, 0),
         ("t_czerw", CZERW, "t", 2, 1), ("t_ziel", ZIEL, "t", 2, 1), ("t_blekit", BLEKIT, "t", 2, 1), ("t_biel", BIEL, "t", 1, 1)]
SKORY += [("z%d" % (i + 1), r, "q", 2, 0) for i, r in enumerate(ZAGRODY)]
KLUCZE = []
def moj(n, a, rodzaj="obraz", zap=1):
    zapisz(n, a, rodzaj); ZAPAS[n] = zap
for i, (n, r, mat, t, d) in enumerate(SKORY + [("n", NEUT, "p", 2, 0)]):
    if n != "n": KLUCZE.append((prz(r[t], d), n))
    for w, wn in ((32, 4), (16, 2)):
        moj("s_%s_%db" % (n, wn), skora(mat, r, w, 9, t, 100 + i * 7 + wn)); moj("s_%s_%dp" % (n, wn), skora(mat, r, w, 3, t, 500 + i * 7 + wn))
# wierzchy klocków, neutralne: g gładki, w pod prawdziwą wypustkę (cień wokół niej), r z wypustką narysowaną
WYP = ["........", "..aaaa..", ".abbbbc.", ".abbbbc.", ".abbbbc.", ".abbbbc.", "..cccc..", "..dddd.."]
def wypustka(a, x0, y0, kl):
    for y, w in enumerate(WYP):
        for x, c in enumerate(w):
            if c in kl and kl[c] is not None: pt(a, x0 + x, y0 + y, kl[c])
def wierzch(rodz, w, d):
    r, a = NEUT, pusty(w, d, NEUT[2])
    for y in range(d):
        for x in range(w):
            if x == 0 or y == 0: pt(a, x, y, r[0])
            if x == w - 1 or y == d - 1: pt(a, x, y, r[3])
    for i in range(0, w, 8):
        for j in range(0, d, 8):
            if rodz == "w":
                for q in range(2, 7): pt(a, i + q, j + 7, r[4]); pt(a, i + 7, j + q, r[4])
                pt(a, i + 7, j + 7, r[4])
            elif rodz == "r": wypustka(a, i, j, {"a": r[0], "b": r[1], "c": r[3], "d": r[4]})
    if rodz == "g" and w > 8: pr(a, 2, 2, 4, 2, r[0]); pt(a, 2, 3, r[0])
    return a
for rodz in "gwr":
    for w in (4, 2, 1):
        for d in (2, 1): moj("%s%dx%d" % (rodz, w, d), wierzch(rodz, w * 8, d * 8))
a = pusty(8, 8, NEUT[1])  # wierzch prawdziwej wypustki
wypustka(a, 0, 0, {"a": NEUT[0], "b": NEUT[1], "c": NEUT[2]}); pr(a, 2, 2, 3, 2, NEUT[0]); moj("wt", a)
a = pusty(6, 2, NEUT[2]); pr(a, 0, 1, 5, 1, NEUT[4]); pt(a, 0, 0, NEUT[0]); pt(a, 5, 0, NEUT[3]); moj("wb", a)
a, KROPKA = pusty(), mie(NEUT[2], NEUT[3], .5)  # mozaika: 8 × 8 małych klocków po 2 × 2 piksele, neutralnych; światło z lewej u góry, kropka cienia lekka, żeby biel z daleka nie szarzała
for y in range(N):
    for x in range(N): pt(a, x, y, ((NEUT[0], NEUT[1]), (NEUT[1], KROPKA))[y % 2][x % 2])
moj("mm", a, "pole", 2); moj("mp", pusty(4, 4, NEUT[0]), "pole", 2)  # mp: gładka barwa wypustki
# ziemia: spokojna trawa z pikseli; wypustka jest okrągła, symetryczna i o pół tonu od tła
ZWYP = [".aaaa.", "abbbba", "bbbbbb", "bbbbbb", "dbbbbd", ".cccc."]  # jasny brzeg od góry, ciemny od dołu, lewa strona taka sama jak prawa
def murawa(r, z, wyp=(), kepki=0, kwiat=None):  # wyp: na których z czterech pól stoi wypustka
    a, R = pusty(k=r[2]), los(z)
    kl = {"a": mie(r[1], r[2], .6), "b": mie(r[1], r[2], .28), "c": mie(r[3], r[2], .5), "d": mie(r[3], r[2], .3)}
    for i, j in wyp:
        for y, w in enumerate(ZWYP):
            for x, c in enumerate(w):
                if c != ".": pt(a, i * 8 + x + 1, j * 8 + y + 1, kl[c])
    wolne = [(i, j) for i in (0, 1) for j in (0, 1) if (i, j) not in wyp]
    for q in range(kepki):  # źdźbła na wolnych polach
        i, j = wolne[q % len(wolne)]
        x, y = i * 8 + R.randrange(1, 5), j * 8 + R.randrange(2, 6)
        pt(a, x, y - 1, kl["a"]); pt(a, x + 2, y - 1, kl["a"]); pt(a, x, y, kl["a"]); pt(a, x + 1, y, kl["c"]); pt(a, x + 2, y, kl["c"])
    if kwiat:  # kwiat 5 × 5 pikseli
        for (x, y), k in zip(((3, 3), (11, 11)), kwiat):
            for dy, w in enumerate((".aa..", "aabb.", "abzyb", ".byyb", "..bb.")):
                for dx, c in enumerate(w):
                    if c != ".": pt(a, x + dx - 1, y + dy - 1, {"a": k[0], "b": k[1], "z": ZLOTO[1] if k is not ZLOTO else POMAR[1], "y": ZLOTO[2] if k is not ZLOTO else POMAR[2]}[c])
    return a
WSZ = ((0, 0), (1, 0), (0, 1), (1, 1))
moj("trawa1", murawa(TRAWA, 11, WSZ), "pole", 2); moj("trawa2", murawa(TRAWA, 14, WSZ[1:], 1), "pole", 2); moj("trawa3", murawa(TRAWA, 13, WSZ[1:3], 2), "pole", 2)
moj("pasA", murawa(JASNA, 51, WSZ), "pole", 2); moj("pasB", murawa(CIEMNA, 61, WSZ), "pole", 2)
moj("laka1", murawa(TRAWA, 41, (), 0, [ROZ, BIEL]), "pole", 2); moj("laka2", murawa(TRAWA, 47, (), 0, [ZLOTO, FIOLET]), "pole", 2)
def chodnik(z):  # gładkie płytki 2 × 1 pole, rzędy przesunięte
    r, a, R = PIASEK, pusty(), los(z)
    for j in range(2):
        for x in range(N):
            q = (x + 8 * j) % N
            for v in range(8):
                t = 1 if (j + (z % 2)) % 2 == 0 else 2
                k = 3 if q == 15 or v == 7 else t - 1 if q == 0 or v == 0 else t
                if prog(x, v) < (v - 4) * .1 and k == t: k = t + 1 if t == 1 else t
                pt(a, x, j * 8 + v, r[k])
        for _ in range(2):
            x = (R.randrange(3, 12) + 8 * j) % N
            pt(a, x, j * 8 + R.randrange(2, 6), r[2 if j else 1])
    return a
for i in range(2): moj("bruk%d" % (i + 1), chodnik(30 + 2 * i), "pole", 2)
a = pusty()  # podłoga zagrody, neutralna: płytki 1 × 1 pole w szachownicę
for y in range(N):
    for x in range(N):
        u, v, t = x % 8, y % 8, (x // 8 + y // 8) % 2
        q = (.99 if t == 0 else .965) * (1 if u and v and u < 7 and v < 7 else .92 if u == 7 or v == 7 else 1.03)  # spokojna: zwierzaki mają się od niej odcinać
        pt(a, x, y, tuple(min(255, int(255 * q * m)) for m in ((1, 1, 1) if q > .9 else (.98, .97, 1.04))))
moj("posadzka", a, "pole", 2)

# ---------------------------------------------------------------- układanie i zapis
def zapas(a, rodzaj, G):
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
# pola skór, z których plac nie korzysta (sprawdzone też dla zagród 22 × 24); Mieszanka.bok zastępuje brakujące sąsiednim
NIE = {
    "2b": "atrament fiolet pomar t_biel t_blekit t_czerw t_ziel",
    "2p": "krem lila lisc morski wisnia",
    "4b": "atrament biel drewno grafit jasne pomar roz t_biel t_blekit t_czerw t_ziel z1 z2 z3 z4 z5 z6",
    "4p": "atrament futro grafit igla jasne krem lila lisc morski pomar pregi roz sad t_biel t_blekit t_czerw t_ziel wisnia wisnia2",
}
KOL[:] = [n for n in KOL if not (n.startswith("s_") and n[2:].rsplit("_", 1)[0] in NIE.get(n.rsplit("_", 1)[1], "").split())]
def uloz(zs, zw, klucz):  # zs: zapas wokół skór, zw: wokół wierzchów i obrazków leżących na klockach; None, gdy się nie mieszczą
    kartka, zajete, gdzie = atlas.copy(), np.zeros((BOK, BOK), bool), {}
    # pola w kolejności rysowania (sąsiadują podobne barwy), potem reszta od największych
    for n in [n for n in KOL if OBR[n][1] == "pole"] + sorted((n for n in KOL if OBR[n][1] != "pole"), key=lambda n: klucz(*OBR[n][0].shape[:2])):
        a, rodz = OBR[n]
        G = zs if n.startswith("s_") else zw if ZAPAS.get(n) == 1 else ZAPAS.get(n, 2)
        H, W = a.shape[0] + 2 * G, a.shape[1] + 2 * G
        s = np.zeros((BOK + 1, BOK + 1), int); s[1:, 1:] = zajete.cumsum(0).cumsum(1)
        w = np.argwhere(s[H:, W:] - s[:-H, W:] - s[H:, :-W] + s[:-H, :-W] == 0)
        if not len(w): return None
        y, x = w[0]
        zajete[y:y + H, x:x + W] = True
        kartka[y:y + H, x:x + W] = zapas(a, rodz, G)
        gdzie[n] = (x + G, y + G, a.shape[1], a.shape[0])
    return kartka, gdzie, zajete
KLUCZE_UKL = (lambda d, s: (-d, -s), lambda d, s: (-s, -d), lambda d, s: -d * s)
for zs, zw in ((4, 2), (3, 2), (2, 2), (2, 1), (1, 1)):  # najszerszy zapas, jaki się mieści: im szerszy, tym mniej z daleka skóry biorą barwę od sąsiadów
    wynik = next((w for w in (uloz(zs, zw, k) for k in KLUCZE_UKL) if w), None)
    if wynik: break
else: sys.exit("Atlas pełny")
atlas, gdzie, zajete = wynik
Image.fromarray(atlas).resize((BOK * S, BOK * S), Image.NEAREST).save(WY, optimize=True)
w = ["-- Zapisuje to narzedzia/mieszanka_atlas.py; nie poprawiaj ręcznie.",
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
w.append("}, skory = { -- barwa klocka → jego skóra")
for k, n in KLUCZE: w.append("\t[0x%s] = \"%s\"," % (k, n))
open(LUA, "w", encoding="utf-8", newline="\n").write("\n".join(w) + "\n} }\n")
print("zapas skór %d, obrazków %d, zajęte %.0f%% atlasu, prostokątów w wycinankach %d, %s %d KB" % (zs, len(KOL), 100 * zajete.mean(), razem, os.path.basename(WY), os.path.getsize(WY) // 1024))
if "--podglad" in sys.argv:
    Image.fromarray(atlas).resize((BOK * 5, BOK * 5), Image.NEAREST).save(sys.argv[sys.argv.index("--podglad") + 1])
