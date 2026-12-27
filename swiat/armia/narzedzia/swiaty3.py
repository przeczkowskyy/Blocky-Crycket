# -*- coding: utf-8 -*-
"""Trzeci i czwarty świat (ogród _o, gabinet weterynarza _w) → pliki do Robloxa, bez ruszania modeli kuchni, łazienki i kotów.
Uruchomić: python -B swiaty3.py [swiat] [obrazki]

swiat   : modele/swiaty3.js → wynik/armia/armia_swiat3.glb (siatki u3_<rzecz>_Rzecz) i gra/klient/DaneSwiatow3.luau
obrazki : kafelki podłogi, toru, ścian i tapety obu światów (1024×1024, bez szwu przy powtarzaniu)
Kolory TYLKO z palety kuchni (paleta.json, jest już w grze); obcy kolor zamieniamy na najbliższy z tej samej klasy i wypisujemy, na jaki.
"""
import json, math, os, sys, time
import numpy as np
from PIL import Image, ImageDraw
from eksport import Glb, KOM, SZER, WYNIK, KLIENT, luau, rgb, Przegladarka

Q = .62
P = {k: i for i, k in enumerate(json.load(open(os.path.join(WYNIK, "paleta.json"), encoding="utf-8")))}
zamiany = {}


def numer(k):
    """numer koloru w palecie; obcy → najbliższy z tej samej klasy (matt i fur liczymy razem)"""
    if k in P: return P[k]
    kl = {"matt": ("matt", "fur"), "fur": ("fur", "matt")}.get(k[6:], (k[6:],)); c = rgb(k[:6])
    for q in kl:
        if k[:6] + q in P: return P[k[:6] + q]
    naj = min((q for q in P if q[6:] in kl), key=lambda q: float(((rgb(q[:6]) - c) * np.array([.55, .75, .4])) @ (rgb(q[:6]) - c)))
    zamiany["#" + k] = "#" + naj; return P[naj]


def swiat():
    t0 = time.time(); G, spis, dane = Glb(), {}, {}
    with Przegladarka(400, 300) as s:
        for id in s.evaluate("listy()")["swiat3"]:
            o = s.evaluate("([i,q])=>eksportRzeczy(i,q)", [id, Q]); W, tr = {}, 0
            for cz, c in o["cz"].items():
                p, nn, I, F = np.array(c["P"], "f8").reshape(-1, 3), np.array(c["N"], "f8").reshape(-1, 3), np.array(c["I"], "u4"), np.array(c["F"], "f8"); uv = np.zeros((len(p), 2))
                assert np.isfinite(p).all() and np.isfinite(nn).all(), id
                for a, b, k in c["K"]: i = numer(k); uv[a:b, 0] = ((i % SZER) + .5) / SZER; uv[a:b, 1] = ((i // SZER) * KOM + 1.5 + (1 - np.clip(F[a:b], .4, 1)) / .6 * (KOM - 3)) / (SZER * KOM)
                n = "u3_%s_%s" % (id, cz); G.dodaj(n, p, nn, uv, I); W[cz] = [n, *c["o"], *c["r"]]; tr += len(I) // 3
            dane[id] = {"cz": W}; spis[id] = tr
    roz = G.zapisz(os.path.join(WYNIK, "armia_swiat3.glb")); print("  armia_swiat3.glb: %d rzeczy, %d siatek, %.1f MB, %.0f s" % (len(spis), len(G.ms), roz / 1e6, time.time() - t0))
    for p, n in (("_o", "ogród"), ("_w", "gabinet")):
        q = {k: v for k, v in spis.items() if k.endswith(p)}
        if q: print("  %s: %d rzeczy, %d trójkątów; %s" % (n, len(q), sum(q.values()), " ".join("%s %d" % x for x in q.items())))
    if zamiany: print("  obce kolory → z palety:", ", ".join("%s→%s" % x for x in zamiany.items()))
    with open(os.path.join(KLIENT, "DaneSwiatow3.luau"), "w", encoding="utf-8", newline="\n") as f:
        f.write("--!nocheck\n-- Wygenerowane: narzedzia/swiaty3.py. Nie edytować ręcznie. Układ jak część „kuchnia” w DaneLazienki: ogród (_o) i gabinet weterynarza (_w).\nreturn {\n\tkuchnia = {\n")
        for id, v in dane.items(): f.write("\t\t%s = {\n%s\t\t},\n" % (id, "".join("\t\t\t%s = %s,\n" % (n, luau(x)) for n, x in v.items())))
        f.write("\t},\n}\n")


# ---------------------------------------------------------------------------------------------- kafelki
hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


class Plotno:
    """rysunek 1024×1024 liczony 4× większy; każdy kształt powtarza się po drugiej stronie, więc nie ma szwu"""
    N, q = 1024, 4

    def __init__(s, tlo): s.im = Image.new("RGB", (s.N * s.q, s.N * s.q), hx(tlo)); s.d = ImageDraw.Draw(s.im)

    def pole(s, pkt, c, pion=(-1024, 0, 1024)):
        xs, ys = [p[0] for p in pkt], [p[1] for p in pkt]
        for ox in (-s.N, 0, s.N):
            for oy in pion:
                if max(xs) + ox < 0 or min(xs) + ox > s.N or max(ys) + oy < 0 or min(ys) + oy > s.N: continue
                s.d.polygon([((x + ox) * s.q, (y + oy) * s.q) for x, y in pkt], fill=hx(c))

    def kolo(s, x, y, rx, ry, c, kat=0):
        a, b = math.cos(math.radians(kat)), math.sin(math.radians(kat)); s.pole([(x + math.cos(t) * rx * a - math.sin(t) * ry * b, y + math.cos(t) * rx * b + math.sin(t) * ry * a) for t in (i / 48 * math.tau for i in range(48))], c)

    def ramka(s, x, y, w, h, r, c):
        s.pole([(x + w / 2 + sx * (w / 2 - r) + math.cos(t) * r, y + h / 2 + sy * (h / 2 - r) + math.sin(t) * r) for sx, sy, t0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for t in (math.radians(t0 + i * 9) for i in range(11))], c)

    def lapka(s, x, y, r, c, kat=0):
        a, b = math.cos(math.radians(kat)), math.sin(math.radians(kat))
        for u, v, rx, ry, t in ((0, 14, 29, 23, 0), (-33, -10, 10.5, 14, -24), (-12.5, -29, 11.5, 15.5, -7), (12.5, -29, 11.5, 15.5, 7), (33, -10, 10.5, 14, 24)): s.kolo(x + (u * a - v * b) * r, y + (u * b + v * a) * r, rx * r, ry * r, c, kat + t)

    def serce(s, x, y, r, c, kat=0):
        a, b = math.cos(math.radians(kat)), math.sin(math.radians(kat)); P_ = []
        for i in range(60):
            t = i / 60 * math.tau; u, v = 16 * math.sin(t) ** 3 / 17 * r, -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17 * r; P_.append((x + u * a - v * b, y + u * b + v * a))
        s.pole(P_, c)

    def kwiatek(s, x, y, r, c, cs="#FFD23A", n=5, kat=0):
        for i in range(n): t = math.radians(kat + i * 360 / n); s.kolo(x + math.cos(t) * r * .58, y + math.sin(t) * r * .58, r * .46, r * .36, c, math.degrees(t))
        s.kolo(x, y, r * .3, r * .3, cs)

    def trawka(s, x, y, h, c, n=3):
        for i in range(n):
            t = (i / (n - 1) - .5) * 2; w = h * .16; s.pole([(x + t * w * 1.3 - w, y), (x + t * w * 1.3 + w, y), (x + t * h * .62 + w * .3, y - h * (1 - abs(t) * .32) * .6), (x + t * h * .8, y - h * (1 - abs(t) * .32))], c)

    def zapisz(s, nazwa): s.im.resize((s.N, s.N), Image.LANCZOS).save(os.path.join(WYNIK, nazwa + ".png"), optimize=True); print("  %s.png" % nazwa)


def ogrod():
    # trawnik strzyżony w szachownicę, kilka kępek i stokrotek
    p = Plotno("#98D172")
    for y in range(4):
        for x in range(4):
            if (x + y) % 2: p.ramka(x * 256 - 1, y * 256 - 1, 258, 258, 34, "#88C463")
    for x, y, h, c in ((70, 120, 30, 0), (196, 210, 24, 0), (372, 96, 28, 1), (470, 190, 24, 1), (600, 90, 24, 0), (706, 214, 30, 0), (880, 130, 28, 1), (980, 60, 24, 1), (98, 420, 28, 1), (330, 360, 24, 0), (452, 470, 30, 0), (590, 430, 28, 1), (740, 340, 24, 1), (838, 400, 24, 0), (960, 480, 30, 0),
                       (60, 640, 24, 0), (210, 720, 30, 0), (350, 610, 28, 1), (466, 740, 24, 1), (620, 640, 30, 0), (820, 700, 28, 1), (984, 590, 24, 1), (140, 930, 28, 1), (300, 870, 24, 0), (420, 990, 30, 0), (560, 900, 28, 1), (690, 980, 24, 1), (860, 880, 30, 0), (970, 960, 24, 0)): p.trawka(x, y, h, "#77B653" if c else "#83C05E")
    for x, y, r, c in ((160, 80, 17, "#FFFDF6"), (430, 300, 15, "#FFFDF6"), (668, 470, 17, "#FFF1A8"), (900, 250, 15, "#FFFDF6"), (246, 560, 15, "#FFD3E1"), (560, 770, 17, "#FFFDF6"), (778, 600, 15, "#FFFDF6"), (90, 800, 15, "#FFF1A8"), (930, 790, 17, "#FFD3E1"), (380, 780, 15, "#FFFDF6")): p.kwiatek(x, y, r, c, "#FFC636" if c != "#FFF1A8" else "#FF9A2E", 6, x)
    p.zapisz("podloga_o")
    # ścieżka z zaokrąglonych płyt kamiennych, między nimi trawa
    p = Plotno("#A5D07A"); K = [("#F8EBCF", "#FFF7E6"), ("#F1DFBA", "#FAEED3"), ("#FBF1DC", "#FFFBF0"), ("#F4E4C4", "#FDF3DE")]
    for i, (x, y, w, h) in enumerate(((0, 0, 604, 341), (604, 0, 420, 341), (0, 341, 392, 342), (392, 341, 632, 342), (0, 683, 648, 341), (648, 683, 376, 341))):
        c, j = K[(i * 3 + i // 2) % 4]; g = 11; p.ramka(x + g, y + g + 5, w - 2 * g, h - 2 * g, 62, "#D6BF90"); p.ramka(x + g, y + g, w - 2 * g, h - 2 * g - 5, 62, j); p.ramka(x + g + 9, y + g + 10, w - 2 * g - 14, h - 2 * g - 17, 56, c)
    for x, y, r, k in ((250, 190, 1.15, -14), (720, 520, 1.15, 12), (330, 860, 1.15, 6)): p.lapka(x, y, r, "#EBD6AC", k)
    for x, y in ((604, 330), (392, 680), (648, 1016), (30, 350), (1000, 676)): p.trawka(x, y + 14, 34, "#7FC455"); p.trawka(x + 12, y + 16, 24, "#93D167")
    p.zapisz("tor_o")
    # żywopłot: rzędy zaokrąglonych liści i kwiatki
    p = Plotno("#2F8743"); n, rz = 7, 10; w = 1024 / n; hh = 1024 / rz; raz = (0,)  # rzędy od góry do dołu bez zawijania w pionie: kolejność nakładania jest wtedy wszędzie ta sama
    for y in range(-2, rz + 2):
        for x in range(n):
            k = ((x * 5 + (y % rz) * 3 + (x * (y % rz)) % 4) % 5); c, j, d = (("#4FB35A", "#74CC76", "#3F9E4D"), ("#5CBF62", "#82D681", "#46A853"), ("#46A853", "#68C36C", "#38934A"), ("#57BA5E", "#7CD17C", "#43A450"), ("#4FB35A", "#74CC76", "#3F9E4D"))[k]
            cx, cy, t = (x + (y % 2) * .5 + .5) * w, (y + .5) * hh, ((x * 7 + (y % rz) * 11) % 7 - 3) * 4.4; a, b = math.cos(math.radians(t)), math.sin(math.radians(t))
            f = lambda u, v, a=a, b=b, cx=cx, cy=cy: (cx + u * a - v * b, cy + u * b + v * a)
            lis = lambda s, dy=0: [f(math.sin(q) * abs(math.sin(q / 2)) ** .5 * 82 * s, -math.cos(q) * 88 * s + 16 + dy) for q in (i / 40 * math.tau for i in range(40))]
            p.pole(lis(1.08, 9), "#287A3B", raz); p.pole(lis(1), c, raz); p.pole([f(u * .62 - 14, v * .62 - 12) for u, v in ((math.sin(q) * abs(math.sin(q / 2)) ** .5 * 82, -math.cos(q) * 88 + 16) for q in (i / 40 * math.tau for i in range(40)))], j, raz); p.pole([f(u * .5 - 9, v * .52 - 5) for u, v in ((math.sin(q) * abs(math.sin(q / 2)) ** .5 * 82, -math.cos(q) * 88 + 16) for q in (i / 40 * math.tau for i in range(40)))], c, raz); p.pole([f(-3.4, -52), f(3.4, -52), f(2, 74), f(-2, 74)], d, raz)
    for x, y, s, c in ((150, 170, 50, "#FF8FC0"), (640, 90, 44, "#FFFDF6"), (900, 330, 50, "#FFD23A"), (400, 430, 46, "#FFFDF6"), (120, 640, 44, "#FFD23A"), (720, 640, 50, "#FF8FC0"), (380, 850, 50, "#FF8FC0"), (930, 880, 44, "#FFFDF6")): p.kwiatek(x + 3, y + 7, s, "#287A3B", "#287A3B", 5, x); p.kwiatek(x, y, s, c, "#FF9A2E" if c == "#FFD23A" else "#FFC636", 5, x)
    p.zapisz("sciana_o_kafle")
    # niebo: miękkie chmury, dwie w kształcie łapek
    p = Plotno("#A8DFF8")
    for x, y, r in ((110, 500, 9), (560, 250, 8), (930, 560, 9), (470, 960, 8)): p.serce(x, y, r * 2, "#C4EAFB", x % 30 - 15)
    for x, y, s in ((250, 230, 1.3), (740, 770, 1.42)):
        for dy, c in ((10, "#D3EFFC"), (0, "#FFFFFF")):
            for u, v, a in ((-92, 14, 46), (-38, -16, 62), (34, -26, 70), (96, 10, 50)): p.kolo(x + u * s, y + v * s + dy, a * s, a * s, c)
            p.ramka(x - 138 * s, y + 6 * s + dy, 284 * s, 56 * s, 28 * s, c)
    for x, y, s, k in ((210, 700, 2.5, -10), (790, 300, 1.9, 12)): p.lapka(x, y + 9, s, "#D3EFFC", k); p.lapka(x, y, s, "#FFFFFF", k)
    p.zapisz("tapeta_o")


def gabinet():
    # jasne płytki: biel i mięta, na co czwartej łapka
    p = Plotno("#B4DFD2")
    for y in range(4):
        for x in range(4):
            c, j = (("#F6FFFC", "#FFFFFF"), ("#CDF0E5", "#DDF7EF"))[(x + y) % 2]; p.ramka(x * 256 + 4, y * 256 + 4, 248, 248, 22, j); p.ramka(x * 256 + 9, y * 256 + 11, 239, 237, 18, c)
            if (x, y) in ((0, 0), (2, 2), (3, 1), (1, 3)): p.lapka(x * 256 + 128, y * 256 + 130, 1.5, "#E2F8F1" if (x + y) % 2 == 0 else "#BDE7DA", (x * 37 + y * 11) % 40 - 20)
    p.zapisz("podloga_w")
    # tor: miękka mata w dwóch odcieniach fioletu z sercami i łapkami na przemian
    p = Plotno("#A895EC")
    for y in range(4):
        for x in range(4):
            c, j = (("#EFE9FF", "#FBF9FF"), ("#C9BBF8", "#DACFFC"))[(x + y) % 2]; p.ramka(x * 256 + 4, y * 256 + 4, 248, 248, 40, j); p.ramka(x * 256 + 10, y * 256 + 12, 237, 235, 34, c)
    p.zapisz("tor_w")
    # ściana: małe płytki, pas serduszek
    p = Plotno("#F7FFFC")
    for y in range(8):
        for x in range(8):
            c, j = (("#B9EBDD", "#CFF4EA"), ("#A3E1D0", "#BDEEE0"))[(x + y) % 2]
            if y % 4 == 3: c, j = (("#FFD9E3", "#FFE8EE"), ("#FFC9D8", "#FFDDE7"))[x % 2]
            p.ramka(x * 128 + 4, y * 128 + 4, 120, 120, 16, j); p.ramka(x * 128 + 7, y * 128 + 9, 115, 113, 13, c)
            if y % 4 == 3 and x % 2: p.serce(x * 128 + 64, y * 128 + 66, 34, "#FF8FB4")
    p.zapisz("sciana_w_kafle")
    # tapeta: łapki i serca na jasnym różu
    p = Plotno("#FFF0F2")
    for x in range(0, 1024, 256): p.pole([(x, 0), (x + 128, 0), (x + 128, 1024), (x, 1024)], "#FFE8EC")
    for i, (x, y) in enumerate((x * 256 + (128 if y % 2 else 0) + 64, y * 128 + 64) for y in range(8) for x in range(4)):
        if (i + i // 4) % 2: p.lapka(x, y, 1.02, "#FFCBD8", (i * 29) % 36 - 18)
        else: p.serce(x, y, 27, "#BFEBDD" if i % 4 else "#FFB5C8", (i * 17) % 30 - 15)
    p.zapisz("tapeta_w")


if __name__ == "__main__":
    for c in sys.argv[1:] or ["swiat", "obrazki"]:
        print(c); swiat() if c == "swiat" else (ogrod(), gabinet()) if c == "obrazki" else None
