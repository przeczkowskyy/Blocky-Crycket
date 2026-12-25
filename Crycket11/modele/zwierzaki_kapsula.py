# -*- coding: utf-8 -*-
"""Kapsuła z piłki, kula orbu i znak zapytania na sylwetkę zwierzaka.

    blender -b --factory-startup --python-exit-code 1 --python Crycket11/modele/zwierzaki_kapsula.py -- [--plansza <folder poza repo>] [--stara <stary kapsula.luau>]
Wynik: Zwierzaki/Dane/kapsula.luau (kula o średnicy 1, łaty tam, gdzie w Siatki.pilka: zwykłą piłkę można podmienić bez skoku), orb.luau, a z --znak także znak.luau.

Kapsuła to piłka-kotek: wypukłe łaty, dwie połówki z grubymi złotymi krawędziami (razem robią pas), kocie uszy na wieku, skobel z różową łapką,
zawias z tyłu, w środku pikowana różowa wyściółka. Bez czerwono-białych połówek, czarnego pasa i okrągłego guzika (cudza marka).
Kości: Dol (miska), KrawD (dolna krawędź), Gora (wieko, zawias z tyłu), KrawG (górna krawędź), Uszy (wyskakują skalą od środka kuli), Skobel (staw: jego
górna oś, przód −Z).
"""
import math
import os
import re
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
import numpy as np  # noqa: E402
import zwierzaki_bryly as B  # noqa: E402
from zwierzaki_bryly import bryla, el, hexy, kap, klocek, lancuch, latka, luk, mix, surowa  # noqa: E402

KREM, KREM_C, SZEW = "FFF4DE", "EBCFB4", "7A4636"
LATA, LATA_J, LATA_S = "47222A", "7E4238", "2A1218"
ZLO, ZLO_J, ZLO_C, ZLO_B = "FFB62A", "FFE28A", "D27F12", "9A5208"
ROZ, ROZ_J, ROZ_C = "F0588E", "FF9CBE", "A82A62"
PHI = (1 + math.sqrt(5)) / 2
IKO = []
for a in (-1, 1):
    for b in (-PHI, PHI):
        IKO += [(0, a, b), (a, b, 0), (b, 0, a)]
IKO = np.array(IKO) / math.sqrt(1 + PHI * PHI)
KR = [(i, j) for i in range(12) for j in range(i + 1, 12) if IKO[i] @ IKO[j] > 0.4]
SC = [(i, j, k) for i, j in KR for k in range(j + 1, 12) if IKO[i] @ IKO[k] > 0.4 and IKO[j] @ IKO[k] > 0.4]
SZESC = np.array([(IKO[i] + IKO[j] + IKO[k]) / np.linalg.norm(IKO[i] + IKO[j] + IKO[k]) for i, j, k in SC])
SW = np.array([-0.40, 0.72, -0.57])  # skąd „świeci” namalowany połysk
SW /= np.linalg.norm(SW)


def jedn(p):
    return p / np.maximum(np.linalg.norm(p, axis=-1, keepdims=True), 1e-9)


def lata(P):  # > 0 na ciemnej łacie
    d = jedn(P)
    return ((d @ IKO.T).max(1) / 2.327 - (d @ SZESC.T).max(1) / 2.267) * 1.2


def plynnie(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def skladaj(V, N, C, T):
    V, N, C, T = np.array(V, float), jedn(np.array(N, float)), np.array(C, float), np.array(T, int)
    m = (np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) * (N[T[:, 0]] + N[T[:, 1]] + N[T[:, 2]])).sum(1) < 0
    T[m] = T[m][:, ::-1]
    b = surowa(V, T, KREM, N)
    b.barwy = [C]
    return b


# =========================================================================== piłka z wypukłych łat, przecięta na równiku
def panele():
    """[(ciemna?, środek, brzeg)]; brzeg: punkty wielokąta na kuli, po dwa odcinki na bok"""
    def rog(i, j):
        a, b = 0.0, 0.5
        for _ in range(30):
            s = (a + b) / 2
            if lata((IKO[i] * (1 - s) + IKO[j] * s)[None])[0] > 0:
                a = s
            else:
                b = s
        return jedn(IKO[i] * (1 - a) + IKO[j] * a)

    def brzeg(pkt):
        w = []
        for q, p in enumerate(pkt):
            n = pkt[(q + 1) % len(pkt)]
            w += [p, jedn(p + n)]
        return np.array(w)
    out = []
    for i in range(12):
        c = IKO[i]
        u = jedn(np.cross(c, (0.31, 0.77, 0.55)))
        v = np.cross(c, u)
        r = [rog(i, j) for j in range(12) if j != i and IKO[i] @ IKO[j] > 0.4]
        r.sort(key=lambda p: math.atan2(p @ v, p @ u))
        out.append((True, c, brzeg(r)))
    for q, (i, j, k) in enumerate(SC):
        out.append((False, SZESC[q], brzeg([rog(i, j), rog(j, i), rog(j, k), rog(k, j), rog(k, i), rog(i, k)])))
    return out


PIER = [(0.70, 0.5012, 0.05), (0.915, 0.4965, 0.42), (1.0, 0.4875, 0.0)]  # część drogi do brzegu, promień, pochylenie normalnej ku szwowi


def skorupa():
    V, N, C, T = [], [], [], []
    for ciemna, c, br in panele():
        baza = len(V)
        V.append(c * 0.5025), N.append(c), C.append(None)
        for f, r, po in PIER:
            for b in br:
                d = jedn(c * (1 - f) + b * f)
                bok = jedn(b - c * (b @ c))
                V.append(d * r), N.append(d + bok * po), C.append(None)
        n = len(br)
        for i in range(baza, len(V)):
            m = jedn(N[i])
            s = max(0.0, m @ SW)
            if ciemna:
                k = mix(hexy(LATA), hexy(LATA_J), 0.85 * s ** 2.2)
            else:
                k = mix(hexy(KREM_C), hexy(KREM), plynnie(-0.35, 0.45, m[1] * 0.75 + s * 0.4))
            if i >= baza + 1 + 2 * n:
                k = hexy(LATA_S if ciemna else SZEW)
            C[i] = k
        for i in range(n):
            j = (i + 1) % n
            T.append((baza, baza + 1 + i, baza + 1 + j))
            for q in range(len(PIER) - 1):
                a, b = baza + 1 + q * n, baza + 1 + (q + 1) * n
                T += [(a + i, b + i, b + j), (a + i, b + j, a + j)]
    V, N, C = np.array(V), jedn(np.array(N)), np.array(C)
    polowy = []
    for zn in (-1, 1):  # dokładne cięcie płaszczyzną y = 0
        v, n, c, t = [], [], [], []
        for tr in T:
            w = [(V[i], N[i], C[i]) for i in tr]
            out = []
            for q in range(3):
                a, b = w[q], w[(q + 1) % 3]
                ya, yb = a[0][1] * zn, b[0][1] * zn
                if ya >= 0:
                    out.append(a)
                if (ya > 0) != (yb > 0) and abs(ya - yb) > 1e-9:
                    x = ya / (ya - yb)
                    out.append(tuple(mix(a[o], b[o], x) for o in range(3)))
            for q in range(1, len(out) - 1):
                p = [out[0], out[q], out[q + 1]]
                if np.linalg.norm(np.cross(p[1][0] - p[0][0], p[2][0] - p[0][0])) < 2e-7:
                    continue
                t.append((len(v), len(v) + 1, len(v) + 2))
                for o in p:
                    v.append(o[0]), n.append(o[1]), c.append(o[2])
        # te same wierzchołki z powrotem razem
        k = np.round(np.hstack([np.array(v), np.array(n) * 0.2, np.array(c) * 0.2]), 5)
        _, od, odw = np.unique(k, axis=0, return_index=True, return_inverse=True)
        polowy.append(skladaj(np.array(v)[od], np.array(n)[od], np.array(c)[od], odw.reshape(-1)[np.array(t)]))
    return polowy


# =========================================================================== złoto, krawędzie, wyściółka
def zloto(N, jasniej=0.0):
    """metal zabawki: pas światła u góry, ciemniejszy horyzont, ciepły odblask od dołu"""
    N = jedn(np.array(N, float))
    d = N @ SW
    tab = [(-1.0, "E79A2C"), (-0.55, ZLO_B), (-0.12, ZLO_C), (0.30, ZLO), (0.62, "FFCB4C"), (0.86, ZLO_J), (1.0, "FFF4CE")]
    C = np.array([[np.interp(x, [q[0] for q in tab], [hexy(q[1])[o] for q in tab]) for o in range(3)] for x in np.clip(d + jasniej, -1, 1)])
    return C


SEG = 36
KRAW = [(0.484, -0.138), (0.526, -0.134), (0.558, -0.110), (0.574, -0.072), (0.569, -0.034), (0.548, -0.008), (0.520, 0.0), (0.446, 0.0), (0.424, -0.014), (0.416, -0.050)]


def krawedz(zn):
    """gruba złota krawędź połówki; zn −1 dolna, 1 górna (odbicie)"""
    p = np.array(KRAW)
    n = np.zeros_like(p)
    for q in range(len(p)):
        a, b = p[max(q - 1, 0)], p[min(q + 1, len(p) - 1)]
        d = b - a
        n[q] = (-d[1], d[0]) / np.hypot(*d) if False else (d[1], -d[0]) / np.hypot(*d)
    n[6], n[7] = (0.12, 0.99), (-0.12, 0.99)  # płaska warga
    V, N, C, T = [], [], [], []
    for i in range(SEG):
        f = i / SEG * 2 * math.pi
        for q, (r, y) in enumerate(p):
            V.append((math.cos(f) * r, -zn * y, math.sin(f) * r))
            N.append((math.cos(f) * n[q][0], -zn * n[q][1], math.sin(f) * n[q][0]))
        for q in range(len(p) - 1):
            a, c = i * len(p) + q, (i + 1) % SEG * len(p) + q
            T += [(a, a + 1, c), (a + 1, c + 1, c)]
    C = zloto(N)
    for i in range(SEG):  # szpara między połówkami i podcięcie pod pasem ciemniejsze, warga jasna
        for q, k in ((0, ZLO_B), (1, ZLO_C), (5, "B86A0C"), (6, "FFC94A"), (7, "FFD873"), (8, ZLO_C), (9, ZLO_B)):
            C[i * len(p) + q] = mix(C[i * len(p) + q], hexy(k), 0.85)
    return skladaj(V, N, C, T)


LOBY, WYS_W = 9, 5


def wysciolka(zn, gl, na_lob=4):
    """pikowana poduszka: podłużne wałki od krawędzi do środka; zn jak w krawedz, gl: głębokość"""
    n = LOBY * na_lob

    def pkt(f, v):
        w = abs(math.sin(LOBY * f / 2)) ** 0.62  # 0 na przeszyciu, 1 na grzbiecie wałka
        pr, gg = 0.420 * math.cos(v * math.pi / 2) ** 0.85, 0.022 + gl * math.sin(v * math.pi / 2) ** 0.9
        if v == 0:  # brzeg schowany pod wargą, bez szpar
            return np.array([math.cos(f) * 0.428, zn * 0.020, math.sin(f) * 0.428]), w
        puch = 0.040 * w * math.sin(math.pi * min(1, 0.10 + v * 0.95)) ** 0.7
        s = max(0.05, 1 - puch / 0.42)
        return np.array([math.cos(f) * pr * s, zn * (gg - puch * 0.8), math.sin(f) * pr * s]), w
    V, C = [], []
    for i in range(n):
        f = i / n * 2 * math.pi
        for q in range(WYS_W):
            p, w = pkt(f, q / WYS_W)
            V.append(p)
            k = mix(hexy(ROZ_C), hexy(ROZ), plynnie(0.0, 0.75, np.array(w)))
            C.append(mix(k, hexy(ROZ_J), 0.55 * float(w) ** 3 * (1 - 0.5 * q / WYS_W)) * (1 - 0.16 * (q == 0)))
    V.append(np.array([0, zn * (0.022 + gl), 0]))
    C.append(hexy(ROZ_C))
    T = []
    for i in range(n):
        j = (i + 1) % n
        for q in range(WYS_W - 1):
            a, c = i * WYS_W + q, j * WYS_W + q
            T += [(a, a + 1, c), (a + 1, c + 1, c)]
        T.append((i * WYS_W + WYS_W - 1, n * WYS_W, j * WYS_W + WYS_W - 1))
    V, T = np.array(V), np.array(T)
    N = np.zeros_like(V)
    m = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    m *= np.where((m * V[T].mean(1)).sum(1) > 0, -1, 1)[:, None]  # wszystko patrzy do środka
    for q in range(3):
        np.add.at(N, T[:, q], m)
    return skladaj(V, N, C, T)


def lapka(z, kosc, s, c, sk, barwa, wyp, gora=1, off=0.004):
    """łapka z czterech opuszków i poduszki, każdy wypukły; c: środek, gora: gdzie palce"""
    for x, y, rx, ry, k, w in ((0, -0.030, 0.064, 0.050, 0, 1.0), (-0.078, 0.022, 0.023, 0.031, 26, 0.7), (-0.030, 0.066, 0.025, 0.035, 9, 0.75), (0.030, 0.066, 0.025, 0.035, -9, 0.75), (0.078, 0.022, 0.023, 0.031, -26, 0.7)):
        def ksztalt(f, x=x):
            return 1 + 0.10 * math.cos(3 * f + math.pi / 2) if x == 0 else 1  # poduszka lekko trójkątna
        jas, cie = mix(hexy(barwa), hexy("FFFFFF"), 0.35), hexy(barwa) * 0.72

        def kol(a, b):
            q = a * -0.5 + b * 0.8 * gora
            return "".join("%02X" % int(round(255 * v)) for v in np.clip(mix(cie, jas, 0.5 + 0.5 * q / 1.0), 0, 1))
        p = np.array(c, float) + (np.array([x * sk, y * sk * gora, 0]) if abs(c[2]) > 0.3 else np.array([x * sk, 0, -y * sk]))
        z.daj(kosc, latka(s, p, rx * sk, ry * sk, kol, off, 10, pier=((0.62, wyp * w * 0.78), (1.0, -0.004)), srodek=wyp * w, kat=k * gora, ksztalt=ksztalt))


# =========================================================================== kapsuła
def kapsula():
    z = B.Zwierz("kapsula", 1.0, "8C7FD0", 0.24)
    z.kosc("Dol", "", (0, 0, 0))
    z.kosc("KrawD", "Dol", (0, 0, 0))
    z.kosc("Gora", "Dol", (0, 0, 0.590))
    z.kosc("KrawG", "Gora", (0, 0, 0))
    z.kosc("Uszy", "Gora", (0, 0, 0))
    z.kosc("Skobel", "Gora", (0, 0.108, -0.600))
    dol, gora = skorupa()
    z.daj("Dol", dol, wysciolka(-1, 0.31))
    z.daj("Gora", gora, wysciolka(1, 0.34))
    z.daj("KrawD", krawedz(-1))
    z.daj("KrawG", krawedz(1))
    # guzik na dnie wieka: złoty krążek z łapką, widać go, gdy wieko stoi otwarte (palce w górę otwartego wieka, czyli ku −Z)
    guz = el((0, 0.352, 0), (0.115, 0.050, 0.115))
    z.daj("Gora", bryla(guz, 90, lambda P, N: zloto(N * (1, -1, 1)), gest=26))
    lapka(z, "Gora", guz, (0, 0.30, 0), 0.92, "C0306E", 0.010)

    # zawias z tyłu: trzy ogniwa na wspólnej osi i blaszki do krawędzi
    zl = lambda P, N: zloto(N)  # noqa: E731
    for x in (-0.105, 0.105):
        z.daj("KrawD", bryla(kap((x - 0.036, 0, 0.590), (x + 0.036, 0, 0.590), 0.036, 0.036), 54, zl, gest=22),
              bryla(klocek((0.050, 0.050, 0.022), 0.016).tr((x, -0.052, 0.572)), 36, zl, gest=20))
    z.daj("KrawG", bryla(kap((-0.040, 0, 0.590), (0.040, 0, 0.590), 0.038, 0.038), 54, zl, gest=22),
          bryla(klocek((0.055, 0.052, 0.022), 0.016).tr((0, 0.054, 0.572)), 36, zl, gest=20))

    # uszy: szerokie trójkąty o zaokrąglonym czubku, wypukłe z tyłu, z przodu różowe wgłębienie; podstawa schowana w kuli
    for s in (-1, 1):
        n1, n2 = np.array([-0.900, 0.436, 0]), np.array([0.872, 0.490, 0])
        ucho = el((0, 0.02, 0), (0.30, 0.34, 0.070)).iloczyn(lambda P: np.maximum(P @ n1, P @ n2) - 0.118, 0.045).iloczyn(lambda P: P @ n1 - 0.118, 0.05).iloczyn(lambda P: P @ n2 - 0.118, 0.05)
        ucho.lo, ucho.hi = np.array([-0.22, -0.13, -0.09]), np.array([0.22, 0.30, 0.09])
        ucho = ucho.iloczyn(lambda P: -P[:, 1] - 0.10, 0.02)
        gdzie, kat = np.array([-0.262, 0.408, -0.030]), (6, 14, 25)
        ucho = ucho.tr(gdzie, kat).iloczyn(lambda P: 0.462 - np.linalg.norm(P, axis=1), 0.01)  # nic nie wystaje do wnętrza wieka
        if s > 0:
            ucho = ucho.lustro()

        def tu(P, s=s, gdzie=gdzie, kat=kat):  # punkt w układzie ucha
            return (P * (-s, 1, 1) - gdzie) @ B.obrot(*kat)

        def wnetrze(P, tu=tu, n1=n1, n2=n2):  # różowy trójkąt z przodu ucha
            q = tu(P)
            a, b = q @ n1, q @ n2
            k = np.maximum(a, b) + np.maximum(0.05 - np.abs(a - b), 0) ** 2 / 0.2
            return np.minimum(np.minimum(0.074 - k, q[:, 1] + 0.01), -q[:, 2] * 0.8)

        def roz(P, N, tu=tu):
            q = tu(P)
            return mix(hexy("CF3E74"), hexy("FF90B4"), plynnie(0.02, 0.085, np.abs(q[:, 0]) + 0.35 * np.maximum(q[:, 1] - 0.06, 0))[:, None])
        z.daj("Uszy", bryla(ucho, 260, lambda P, N: mix(hexy(LATA), hexy(LATA_J), 0.9 * np.clip(N @ SW, 0, 1)[:, None] ** 1.8), [(wnetrze, roz)], gest=36))

    # skobel: tarcza na przegubie górnej krawędzi, zachodzi na dolną; na niej łapka jak kocie opuszki
    pl = klocek((0.152, 0.158, 0.032), 0.030).iloczyn(lambda P: np.hypot(P[:, 0] / 0.152, np.minimum(P[:, 1] + 0.02, 0) / 0.138) * 0.15 - 0.15, 0.03).tr((0, -0.048, -0.606))
    z.daj("Skobel", bryla(pl, 190, zl, gest=40))
    wkl = klocek((0.122, 0.126, 0.016), 0.014).iloczyn(lambda P: np.hypot(P[:, 0] / 0.122, np.minimum(P[:, 1] + 0.02, 0) / 0.106) * 0.12 - 0.12, 0.025).tr((0, -0.048, -0.630))
    z.daj("Skobel", bryla(wkl, 110, lambda P, N: mix(zloto(N), hexy("B4660C"), 0.62), gest=36))
    lapka(z, "Skobel", wkl, (0, -0.058, -0.70), 1.12, "FF5F92", 0.022)
    z.daj("Skobel", bryla(kap((-0.105, 0.108, -0.600), (0.105, 0.108, -0.600), 0.031, 0.031), 70, zl, gest=26))
    for x in (-0.134, 0.134):  # uchwyty przegubu
        z.daj("KrawG", bryla(el((x, 0.104, -0.580), (0.025, 0.042, 0.046)), 44, zl, gest=20))
    lo = min(b.V[:, 1].min() for x in z.cz.values() for b in x)
    z.wys = max(b.V[:, 1].max() for x in z.cz.values() for b in x) - lo  # skala 1: średnica kuli zostaje równa 1
    return z


def orb():
    """Kula światła o średnicy 1, zawsze zwrócona −Z do kamery, więc wystarczy przednia połowa. Szarości: barwę klasy nadaje kod."""
    z = B.Zwierz("orb", 1.0)
    for n in ("Kula", "Blik", "Lapka"):
        z.kosc(n, "", (0, 0, 0))
        z.stale.add(n)
    seg, V, N, C, T = 28, [(0, 0, -0.5)], [(0, 0, -1)], [], []
    PR = [(0, 0.90), (0.30, 0.95), (0.55, 1.0), (0.74, 0.90), (0.88, 0.66), (0.965, 0.46), (1.0, 0.36)]  # część promienia, jasność
    for r, _ in PR[1:]:
        for i in range(seg):
            f = i / seg * 2 * math.pi
            d = (math.cos(f) * r, math.sin(f) * r, -math.sqrt(max(0, 1 - r * r)))
            V.append(np.array(d) * 0.5), N.append(d)
    for i, v in enumerate(V):
        j = PR[0][1] if i == 0 else PR[1 + (i - 1) // seg][1]
        C.append([min(1, j * (1 + 0.16 * v[1] / 0.5 * (1 - j * 0.4)))] * 3)
    T += [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]
    for q in range(len(PR) - 2):
        a, b = 1 + q * seg, 1 + (q + 1) * seg
        for i in range(seg):
            j = (i + 1) % seg
            T += [(a + i, b + i, b + j), (a + i, b + j, a + j)]
    z.daj("Kula", skladaj(V, N, C, T))
    kula = el((0, 0, 0), 0.5)
    # połysk: rogalik u góry po lewej stronie widza (+X) i kropka naprzeciwko
    lu = [(0.5 * 0.80 * math.cos(math.radians(f)), 0.5 * 0.80 * math.sin(math.radians(f)), -0.5 * 0.60) for f in np.linspace(28, 82, 9)]
    z.daj("Blik", B.kreska(kula, lu, 0.062, "FFFFFF", 0.012, konce=0.1), latka(kula, (0.5 * 0.80 * math.cos(math.radians(8)), 0.5 * 0.80 * math.sin(math.radians(8)), -0.3), 0.026, 0.026, "FFFFFF", 0.012, 10),
          latka(kula, (-0.5 * 0.70, -0.5 * 0.52, -0.25), 0.030, 0.018, "FFFFFF", 0.012, 10, kat=40))
    sk = 1.95
    for x, y, rx, ry, k in ((0, -0.030, 0.064, 0.050, 0), (-0.078, 0.022, 0.023, 0.031, 26), (-0.030, 0.066, 0.025, 0.035, 9), (0.030, 0.066, 0.025, 0.035, -9), (0.078, 0.022, 0.023, 0.031, -26)):
        z.daj("Lapka", latka(kula, (x * sk, y * sk - 0.02, -0.6), rx * sk, ry * sk, "FFFFFF", 0.010, 14, pier=((0.6, 0), (1.0, 0)), kat=k, ksztalt=(lambda f: 1 + 0.10 * math.cos(3 * f + math.pi / 2)) if x == 0 else None))
    lo = min(b.V[:, 1].min() for x in z.cz.values() for b in x)
    z.wys = max(b.V[:, 1].max() for x in z.cz.values() for b in x) - lo
    return z


def znak():
    z = B.Zwierz("znak", 1.0, "B9A8F0", 0.25)
    z.kosc("Znak", "", (0, 0.5, 0))
    z.kosc("Glowa", "Znak", (0, 0.5, 0))
    z.kosc("Tulow", "Znak", (0, 0.5, 0))
    a = [(0.25 * math.cos(math.radians(f)), 0.70 + 0.215 * math.sin(math.radians(f)), 0) for f in (188, 150, 112, 75, 38, 0, -32)] + [(0.10, 0.50, 0), (0.015, 0.41, 0), (0.0, 0.31, 0)]
    a = [(-x, y, q) for x, y, q in a]  # czytany od przodu (−Z), więc +X zwierzaka jest po lewej stronie widza
    s = lancuch(luk(a, 16), [0.088] * 16, 0.01).tr(s=(1, 1, 0.9))
    z.daj("Znak", bryla(s, 210, "FFFFFF", gest=50))
    z.daj("Znak", bryla(el((0, 0.10, 0), (0.105, 0.10, 0.09)), 60, "FFFFFF", gest=20))
    return z


# =========================================================================== plansza
def z_luau(plik):
    """gotowy plik Dane → {kosc: (V w skali modelu, N, C, T)}"""
    t = open(plik, encoding="utf-8").read()
    zak = float(re.search(r"zakres = ([\d.]+)", t).group(1))
    st = {m[0]: np.array([float(q) for q in m[1:]]) for m in re.findall(r'\{ "(\w+)", "\w*", ([-\d.]+), ([-\d.]+), ([-\d.]+) \}', t)}
    w = {}
    for k, v, tr in re.findall(r'kosc = "(\w+)".*?v = \[\[(.*?)\]\], t = \[\[(.*?)\]\]', t, re.S):
        a, b = (np.array([58 if c == 125 else c - 35 for c in x.encode()]) for x in (v, tr))
        a, b = a.reshape(-1, 12), b.reshape(-1, 6)
        P = np.stack([a[:, q] * 90 + a[:, q + 1] for q in (0, 2, 4)], 1) / 8099 * 2 * zak - zak
        w[k] = (P + st[k], a[:, 6:9] / 44.5 - 1, a[:, 9:12] / 89, np.stack([b[:, q] * 90 + b[:, q + 1] for q in (0, 2, 4)], 1))
    return w, st


def ustaw(w, st, wieko=0.0, skobel=0.0, uszy=1.0):
    """kapsuła zamknięta albo otwarta (stopnie)"""
    out = {}
    for n, (V, N, C, T) in w.items():
        V, N = V.copy(), N.copy()

        def obroc(o, kat):
            R = B.obrot(kat, 0, 0)
            return (V - o) @ R.T + o, N @ R.T
        if n == "Uszy":
            V = (V - st["Dol"]) * uszy + st["Dol"]
        if n == "Skobel":
            V, N = obroc(st["Skobel"], skobel)
        if n in ("Gora", "KrawG", "Uszy", "Skobel"):
            V, N = obroc(st["Gora"], wieko)
        out[n] = (V, N, C, T)
    return out


class Zero:
    def staw(self, _):
        return np.zeros(3)


def plansza(plik, stary=None):
    from mathutils import Matrix  # noqa: F401
    mt = B.scena(1900, 1000)
    B.slonce((-0.5, 0.9, -0.9), 2.2)
    cel = os.path.join(os.path.dirname(TU), "zrodla", "wspolne", "Zwierzaki", "Dane", "kapsula.luau")
    w, st = z_luau(cel)
    # rząd 1: zamknięta z przodu, z boku, z tyłu, z góry pod kątem; rząd 2: szpara, otwarta na wprost, otwarta z boku, stara
    for i, (kat, kw) in enumerate((((-18, {})), (62, {}), (180, {}), (25, dict(wieko=9)), (0, dict(wieko=112, skobel=150)), (38, dict(wieko=112, skobel=150)), (90, dict(wieko=112, skobel=150)))):
        B.wstaw(ustaw(w, st, **kw), Zero(), mt, ((i % 4) * 1.75, -(i // 4) * 2.0, 0), kat)
    if stary:
        ws, _ = z_luau(stary)
        B.wstaw(ws, Zero(), mt, (3 * 1.75, -2.0, 0), -18)
    wo, _ = z_luau(cel.replace("kapsula", "orb"))
    for i, k in enumerate(("969EB2", "2EC454", "2484FF", "9E40FF", "FFAC10")):
        q = {n: (V * 0.8, N, C * hexy(k) if n == "Kula" else C * mix(hexy(k), hexy("FFFFFF"), 0.45 if n == "Lapka" else 0.92), T) for n, (V, N, C, T) in wo.items()}
        B.wstaw(q, Zero(), mt, (i * 1.0 + 0.6, 1.28, 0), 0)
    B.kamera((2.6, 3.0, -9.0), (2.6, -0.02, 0), 7.3)
    B.zdjecie(plik)


def main():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    cel = os.path.join(os.path.dirname(TU), "zrodla", "wspolne", "Zwierzaki", "Dane")
    for f in (kapsula, orb, znak) if "--znak" in a else (kapsula, orb):
        z = f()
        w = z.gotowe()
        w = {k: x for k, x in w.items() if len(x[3])}
        txt, il = B.luau(z, w, zakres=2.5 if z.id == "znak" else 1.3)
        open(os.path.join(cel, z.id + ".luau"), "w", encoding="utf-8", newline="\n").write(txt.replace("zwierzaki.py", "zwierzaki_kapsula.py"))
        print("ZWIERZ", z.id, "wys", round(z.wys, 3), "trojkatow", il, "znakow", len(txt), {k: len(x[3]) for k, x in w.items()}, flush=True)
    if "--plansza" in a:
        plansza(os.path.join(a[a.index("--plansza") + 1], "kapsula.png"), a[a.index("--stara") + 1] if "--stara" in a else None)


main()
