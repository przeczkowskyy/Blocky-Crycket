"""Smok z tuszu do szkicu Inkborn Dragon: głowa i żuchwa jako bryły, pieczęć obrysowana z arkusza.

    python -B swiat/atak_tuszu/smok_dane.py glowa                  # zrodla/Atak/DaneSmoka.luau i glowa.json (podgląd w Blenderze)
    PYTHONPATH=<shapely> python -B swiat/atak_tuszu/smok_dane.py pieczec   # zrodla/Atak/DanePieczeci.luau z arkusz.jpg
Układ głowy: jednostka ≈ długość pyska z czaszką, przód −Z, góra +Y. Barwy są w ścianach.
"""
import json
import math
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
CEL = os.path.join(TU, "zrodla", "Atak")
TUSZ, SREDNI, JASNY = (26, 24, 29), (62, 58, 67), (128, 122, 130)
KOSC, KOSC2 = (244, 232, 206), (206, 188, 158)
CZERW, ZAR, ZLOTO, JEZYK, PASZCZA = (236, 52, 26), (255, 196, 84), (255, 190, 66), (204, 70, 62), (92, 22, 26)


def los(i, k):
    x = math.sin(i * 127.1 + k * 311.7) * 43758.5453
    return x - math.floor(x)


def mix(a, b, x):
    return tuple(p + (q - p) * x for p, q in zip(a, b))


class Bryla:
    def __init__(self):
        self.t = []  # (a, b, c, barwa, neon)

    def tr(self, a, b, c, kol, srodek, neon=False):
        n = [(b[(i + 1) % 3] - a[(i + 1) % 3]) * (c[(i + 2) % 3] - a[(i + 2) % 3]) - (b[(i + 2) % 3] - a[(i + 2) % 3]) * (c[(i + 1) % 3] - a[(i + 1) % 3]) for i in range(3)]
        if sum(q * q for q in n) < 1e-14:
            return
        m = [(a[i] + b[i] + c[i]) / 3 - srodek[i] for i in range(3)]
        if sum(p * q for p, q in zip(n, m)) < 0:
            b, c = c, b
        self.t.append((a, b, c, kol, neon))

    def pierscienie(self, P, barwa, neon=False):
        """P: lista pierścieni po tyle samo punktów; barwa(i, j) → kolor; końce zamknięte"""
        n = len(P[0])
        sr = [tuple(sum(p[k] for p in r) / n for k in range(3)) for r in P]
        for i in range(len(P) - 1):
            o = tuple((sr[i][k] + sr[i + 1][k]) / 2 for k in range(3))
            for j in range(n):
                q = (j + 1) % n
                k = barwa(i, j)
                self.tr(P[i][j], P[i][q], P[i + 1][j], k, o, neon)
                self.tr(P[i][q], P[i + 1][q], P[i + 1][j], k, o, neon)
        for i, w in ((0, 1), (-1, -2)):
            for j in range(n):
                self.tr(P[i][j], P[i][(j + 1) % n], sr[i], barwa(0 if i == 0 else len(P) - 2, j), sr[w], neon)

    def loft(self, st, n, barwa, e=2.7):
        P = []
        for z, y, w, hg, hd in st:
            r = []
            for j in range(n):
                a = 2 * math.pi * (j + 0.5) / n
                c, s = math.cos(a), math.sin(a)
                x = w * math.copysign(abs(c) ** (2 / e), c)
                h = hg if s > 0 else hd
                r.append((x, y + h * math.copysign(abs(s) ** (2 / e), s), z))
            P.append(r)
        self.pierscienie(P, barwa)

    def kolec(self, tor, prom, barwa, n=6, plaski=1.0, neon=False, gest=3):
        """stożek po krzywej: tor = punkty, prom = promienie; plaski < 1 spłaszcza w osi X"""
        T, R = [], []
        m = len(tor)
        for i in range((m - 1) * gest + 1):
            s = i / gest
            k = min(int(s), m - 2)
            f = s - k
            p = [tor[max(0, k - 1)], tor[k], tor[k + 1], tor[min(m - 1, k + 2)]]
            T.append(tuple(0.5 * (2 * p[1][q] + (p[2][q] - p[0][q]) * f + (2 * p[0][q] - 5 * p[1][q] + 4 * p[2][q] - p[3][q]) * f * f + (3 * p[1][q] - p[0][q] - 3 * p[2][q] + p[3][q]) * f ** 3) for q in range(3)))
            R.append(prom[k] + (prom[k + 1] - prom[k]) * f)
        P = []
        for i, c in enumerate(T):
            a, b = T[max(0, i - 1)], T[min(len(T) - 1, i + 1)]
            d = [b[q] - a[q] for q in range(3)]
            dl = math.sqrt(sum(q * q for q in d)) or 1
            d = [q / dl for q in d]
            u = (0, 0, 1) if abs(d[1]) > 0.9 else (0, 1, 0)
            x = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]]
            l = math.sqrt(sum(q * q for q in x))
            x = [q / l for q in x]
            y = [x[1] * d[2] - x[2] * d[1], x[2] * d[0] - x[0] * d[2], x[0] * d[1] - x[1] * d[0]]
            P.append([tuple(c[q] + max(R[i], 0.002) * (x[q] * math.cos(2 * math.pi * j / n) * plaski + y[q] * math.sin(2 * math.pi * j / n)) for q in range(3)) for j in range(n)])
        self.pierscienie(P, barwa, neon)

    def kula(self, c, r, barwa, neon=False, n=8, m=5, obrot=0.0):
        P = []
        ca, sa = math.cos(obrot), math.sin(obrot)
        for i in range(1, m):
            f = math.pi * i / m
            pp = []
            for j in range(n):
                a = 2 * math.pi * j / n
                x, y, z = r[0] * math.sin(f) * math.cos(a), r[1] * math.sin(f) * math.sin(a), r[2] * math.cos(f)
                pp.append((c[0] + x, c[1] + y * ca - z * sa, c[2] + y * sa + z * ca))
            P.append(pp)
        self.pierscienie(P, lambda i, j: barwa, neon)


def wlosie(ziarno, jasnosc=0.5):
    """pasma pędzla: każda kolumna ścian ma swój odcień, który lekko pływa wzdłuż bryły"""
    def f(i, j):
        a = los(j, ziarno) * 0.75 + los(i * 7 + j, ziarno + 3) * 0.25
        return mix(TUSZ, SREDNI, a * 1.5) if a < 0.66 else mix(SREDNI, JASNY, (a - 0.66) / 0.34 * jasnosc * 2)
    return f


def glowa():
    G, Z = Bryla(), Bryla()
    G.loft([(0.62, 0.02, 0.13, 0.15, 0.15), (0.45, 0.04, 0.24, 0.24, 0.22), (0.25, 0.08, 0.30, 0.27, 0.22), (0.08, 0.11, 0.31, 0.25, 0.20), (-0.06, 0.11, 0.28, 0.21, 0.17),
            (-0.16, 0.07, 0.225, 0.16, 0.13), (-0.32, 0.02, 0.18, 0.125, 0.09), (-0.48, -0.01, 0.165, 0.10, 0.07), (-0.60, 0.0, 0.18, 0.115, 0.075), (-0.70, -0.01, 0.15, 0.10, 0.07), (-0.76, -0.02, 0.08, 0.05, 0.04)],
           18, wlosie(1.3))
    G.loft([(0.10, -0.075, 0.20, 0.01, 0.03), (-0.20, -0.055, 0.15, 0.01, 0.03), (-0.62, -0.06, 0.12, 0.01, 0.025)], 8, lambda i, j: PASZCZA)
    Z.loft([(0.26, -0.10, 0.22, 0.10, 0.13), (0.08, -0.16, 0.235, 0.06, 0.11), (-0.15, -0.165, 0.185, 0.045, 0.08), (-0.38, -0.16, 0.145, 0.04, 0.07), (-0.54, -0.15, 0.125, 0.045, 0.075), (-0.63, -0.14, 0.07, 0.03, 0.045)],
           16, wlosie(4.1))
    Z.loft([(0.06, -0.115, 0.13, 0.03, 0.02), (-0.20, -0.105, 0.10, 0.035, 0.02), (-0.40, -0.10, 0.07, 0.035, 0.02), (-0.47, -0.095, 0.03, 0.02, 0.01)], 8, lambda i, j: JEZYK)
    kosc = lambda i, j: mix(KOSC2, KOSC, los(j, 2.2))
    for s in (1, -1):
        zi = 10 + s
        # brew: ciężki wał nad okiem, zachodzi w grzywę
        G.kolec([(0.10 * s, 0.17, -0.40), (0.215 * s, 0.25, -0.22), (0.315 * s, 0.31, -0.02), (0.36 * s, 0.38, 0.20), (0.40 * s, 0.50, 0.42)], [0.02, 0.062, 0.078, 0.055, 0.004], wlosie(zi, 0.9), 7)
        G.kolec([(0.14 * s, 0.235, -0.37), (0.25 * s, 0.318, -0.20), (0.345 * s, 0.392, 0.0), (0.385 * s, 0.445, 0.20)], [0.004, 0.013, 0.013, 0.002], lambda i, j: ZLOTO, 4, neon=True)
        # oko: żar w ukośnym migdale
        G.kula((0.262 * s, 0.150, -0.150), (0.045, 0.058, 0.120), CZERW, True, obrot=-0.32)
        G.kula((0.288 * s, 0.150, -0.160), (0.034, 0.032, 0.060), ZAR, True, obrot=-0.32)
        # rogi
        G.kolec([(0.13 * s, 0.28, 0.08), (0.17 * s, 0.48, 0.24), (0.21 * s, 0.60, 0.50), (0.21 * s, 0.76, 0.80), (0.16 * s, 1.00, 0.98)], [0.085, 0.078, 0.060, 0.038, 0.002], wlosie(zi + 5, 1.0), 7)
        G.kolec([(0.21 * s, 0.25, 0.20), (0.29 * s, 0.34, 0.46), (0.33 * s, 0.50, 0.66)], [0.060, 0.042, 0.002], wlosie(zi + 6, 0.8), 6)
        G.kolec([(0.10 * s, 0.31, -0.02), (0.13 * s, 0.44, 0.06), (0.14 * s, 0.56, 0.20)], [0.045, 0.030, 0.002], wlosie(zi + 7), 6)
        # płetwy policzków
        for q, (a, b, c) in enumerate((((0.27, 0.10, 0.14), (0.40, 0.16, 0.36), (0.50, 0.24, 0.66)), ((0.28, 0.0, 0.16), (0.42, 0.0, 0.38), (0.54, 0.02, 0.70)), ((0.26, -0.08, 0.16), (0.38, -0.13, 0.36), (0.46, -0.20, 0.62)))):
            G.kolec([(p[0] * s, p[1], p[2]) for p in (a, b, c)], [0.085, 0.070, 0.002], wlosie(zi + 8 + q, 0.9), 6, 0.45)
        # nozdrza i fałdy pyska
        G.kula((0.098 * s, 0.085, -0.665), (0.062, 0.050, 0.070), mix(SREDNI, JASNY, 0.35), n=8, m=5)
        G.kula((0.128 * s, 0.092, -0.705), (0.030, 0.026, 0.036), (8, 7, 9), n=6, m=4)
        G.kolec([(0.17 * s, 0.02, -0.60), (0.20 * s, 0.045, -0.42), (0.23 * s, 0.03, -0.24), (0.29 * s, 0.05, -0.04)], [0.006, 0.030, 0.034, 0.004], wlosie(zi + 13, 1.0), 5)
        # zęby
        for z, d, r in ((-0.10, 0.07, 0.022), (-0.20, 0.085, 0.024), (-0.30, 0.075, 0.022), (-0.40, 0.09, 0.024), (-0.545, 0.17, 0.036), (-0.66, 0.08, 0.022)):
            x = (0.21 if z > -0.15 else 0.165 if z > -0.35 else 0.145 if z > -0.6 else 0.105) * s
            G.kolec([(x, -0.045, z), (x * 1.02, -0.05 - d * 0.6, z + 0.004), (x * 0.95, -0.05 - d, z + 0.03)], [r, r * 0.72, 0.001], kosc, 5, gest=1)
        for z, d, r in ((-0.16, 0.06, 0.020), (-0.26, 0.07, 0.020), (-0.36, 0.065, 0.020), (-0.485, 0.15, 0.032), (-0.585, 0.06, 0.018)):
            x = (0.16 if z > -0.2 else 0.13 if z > -0.4 else 0.105 if z > -0.55 else 0.06) * s
            Z.kolec([(x, -0.13, z), (x * 1.02, -0.13 + d * 0.6, z + 0.004), (x * 0.95, -0.13 + d, z + 0.025)], [r, r * 0.72, 0.001], kosc, 5, gest=1)
        # broda
        for q, (a, b, c) in enumerate((((0.05, -0.20, -0.55), (0.07, -0.31, -0.50), (0.06, -0.42, -0.38)), ((0.08, -0.21, -0.40), (0.10, -0.32, -0.32), (0.10, -0.44, -0.18)), ((0.13, -0.22, -0.18), (0.17, -0.31, -0.06), (0.18, -0.42, 0.10)), ((0.19, -0.22, 0.04), (0.25, -0.30, 0.18), (0.29, -0.36, 0.36)))):
            Z.kolec([(p[0] * s, p[1], p[2]) for p in (a, b, c)], [0.045, 0.032, 0.002], wlosie(zi + 14 + q, 0.8), 5, 0.6)
    for z, y, h in ((-0.55, 0.10, 0.07), (-0.42, 0.09, 0.10), (-0.28, 0.13, 0.12), (-0.12, 0.25, 0.14)):  # grzebień na pysku
        G.kolec([(0, y - 0.03, z), (0, y + h * 0.6, z + 0.05), (0, y + h, z + 0.14)], [0.045, 0.028, 0.002], wlosie(30 + z, 0.8), 5, 0.6)
    zapisz_glowe({"glowa": G, "zuchwa": Z})


def zapisz_glowe(cz):
    out = ["-- Wygenerowane przez swiat/atak_tuszu/smok_dane.py. v = x,y,z w tysięcznych, t = trzy wierzchołki i numer barwy.", "return {"]
    pod = {}
    for nazwa, b in cz.items():
        for neon in (False, True):
            tr = [t for t in b.t if t[4] == neon]
            if not tr:
                continue
            v, nr, kol, nk, tt = [], {}, [], {}, []
            for a, c, d, k, _ in tr:
                k = "%02X%02X%02X" % tuple(max(0, min(255, round(q / 4) * 4)) for q in k)
                if k not in nk:
                    kol.append(k)
                    nk[k] = len(kol)
                w = []
                for p in (a, c, d):
                    q = tuple(round(x * 1000) for x in p)
                    if q not in nr:
                        v.append(q)
                        nr[q] = len(v)
                    w.append(nr[q])
                if len(set(w)) == 3:
                    tt.append((*w, nk[k]))
            n = nazwa + ("_neon" if neon else "")
            pod[n] = dict(v=v, t=tt, k=kol)
            out.append("\t%s = { barwy = { %s }, v = { %s }, t = { %s } }," % (n, ",".join('"%s"' % k for k in kol), ",".join("%d,%d,%d" % q for q in v), ",".join("%d,%d,%d,%d" % q for q in tt)))
            print(n, "trójkątów", len(tt), "barw", len(kol))
    out.append("}")
    os.makedirs(CEL, exist_ok=True)
    open(os.path.join(CEL, "DaneSmoka.luau"), "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
    if len(sys.argv) > 2:
        json.dump(pod, open(sys.argv[2], "w"))


def pieczec():
    import cv2
    import numpy as np
    import shapely
    from shapely.geometry import Polygon
    ob = cv2.imdecode(np.fromfile(os.path.join(TU, "arkusz.jpg"), np.uint8), cv2.IMREAD_COLOR)
    r = [(x / 2.6 + 2060 * 1.044, y / 2.6 + 850 * 1.044) for x, y in ((40, 107), (816, 14), (923, 769), (127, 879))]
    N, M = 1000, 30
    H = cv2.getPerspectiveTransform(np.float32(r), np.float32([(M, M), (N - M, M), (N - M, N - M), (M, N - M)]))
    im = cv2.warpPerspective(ob, H, (N, N), flags=cv2.INTER_CUBIC).astype(np.float32)
    im = cv2.GaussianBlur(im, (0, 0), 1.6)
    B, G, R = im[..., 0], im[..., 1], im[..., 2]
    maska = ((R - (G + B) / 2 > 88) & (G < 132)).astype(np.uint8) * 255
    if len(sys.argv) > 2:
        cv2.imwrite(sys.argv[2], maska)
    kon, hie = cv2.findContours(maska, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    pola = []
    for i, k in enumerate(kon):
        if hie[0][i][3] >= 0 or cv2.contourArea(k) < 45:
            continue
        dziury, d = [], hie[0][i][2]
        while d >= 0:
            if cv2.contourArea(kon[d]) >= 40:
                dziury.append(kon[d][:, 0, :])
            d = hie[0][d][0]
        p = Polygon(k[:, 0, :], dziury).buffer(0).simplify(1.5)
        pola += list(p.geoms) if p.geom_type == "MultiPolygon" else [p]
    v, nr, t = [], {}, []
    for p in pola:
        if p.is_empty or p.area < 40:
            continue
        for c in shapely.constrained_delaunay_triangles(p).geoms:
            w = []
            for x, y in list(shapely.geometry.polygon.orient(c).exterior.coords)[:3]:
                q = (round((x / N - 0.5) * 2000), round((0.5 - y / N) * 2000))
                if q not in nr:
                    v.append(q)
                    nr[q] = len(v)
                w.append(nr[q])
            if len(set(w)) == 3:
                t.append(w)
    out = "-- Wygenerowane przez swiat/atak_tuszu/smok_dane.py: czerwień pieczęci z kadru 6 arkusza. x, y w tysięcznych, bok kwadratu = 2.\nreturn { v = { %s }, t = { %s } }\n" % (
        ",".join("%d,%d" % q for q in v), ",".join("%d,%d,%d" % tuple(q) for q in t))
    open(os.path.join(CEL, "DanePieczeci.luau"), "w", encoding="utf-8", newline="\n").write(out)
    print("pól", len(pola), "wierzchołków", len(v), "trójkątów", len(t), "znaków", len(out))


if __name__ == "__main__":
    {"glowa": glowa, "pieczec": pieczec}[sys.argv[1]]()
