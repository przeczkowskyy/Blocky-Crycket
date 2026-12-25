# -*- coding: utf-8 -*-
"""SET KITSUNE — kształty drugiej rundy (24.12.2026): miękki kaptur z jednej siatki, kępki futra na przedramieniu,
bryłowy lisi ognik. Status: propozycja. Zamknięte bryły bez decymacji, układ danych jak w zbroje_gladkie.py
(świat kota w spoczynku, studa, +X lewa strona kota, +Y góra, +Z przód)."""
import math

import numpy as np

from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie import set_lionheart_ksztalty as KS

loft = ZG.loft

# =========================================================================== KAPTUR
# połowy konturów (x >= 0) od brody do szczytu: grzbiet miękkiego rantu i otwór w płaszczyźnie twarzy
GRZBIET = ((0.0, 1.86), (0.36, 1.87), (0.68, 1.96), (0.94, 2.17), (1.055, 2.44), (1.015, 2.78), (0.905, 3.10), (0.635, 3.30),
           (0.29, 3.385), (0.0, 3.46))
TWARZ = ((0.0, 1.95), (0.34, 1.96), (0.62, 2.03), (0.82, 2.20), (0.90, 2.46), (0.87, 2.74), (0.74, 2.90), (0.50, 2.98),
         (0.24, 3.000), (0.0, 3.015))
# wnęka po bokach pyszczka: mieści wąsy (do x 1,17, z 0,77), wyżej schodzi do otworu twarzy
WNEKA = ((0.0, 1.95), (0.36, 1.955), (0.70, 1.98), (0.98, 2.08), (1.065, 2.32), (1.055, 2.52), (1.010, 2.62), (0.88, 2.78), (0.52, 2.965),
         (0.24, 3.000), (0.0, 3.015))
SR = (0.0, 2.50)                       # środek, z którego liczymy kąty rantu
CY = 2.65                              # środek przekrojów skorupy
# przekroje skorupy od rantu do karku: z, pół szerokości, góra, dół, wykładnik góry
PRZEKROJE = ((0.770, 1.242, 3.700, 1.78, 3.6), (0.54, 1.228, 3.690, 1.81, 3.2), (0.30, 1.228, 3.735, 1.83, 3.1), (0.00, 1.230, 3.780, 1.85, 3.0),
             (-0.26, 1.225, 3.825, 1.86, 2.9), (-0.48, 1.195, 3.810, 1.87, 3.0), (-0.66, 1.150, 3.735, 1.87, 3.1),
             (-0.80, 1.080, 3.620, 1.89, 3.1), (-0.90, 0.960, 3.460, 1.96, 2.8), (-0.965, 0.790, 3.290, 2.10, 2.5))
TYL = ((0.82, -1.000), (0.66, -1.013), (0.50, -1.021), (0.34, -1.026), (0.17, -1.028))   # płaski tył: skala, z
BIEGUN = (0.0, 2.66, -1.03)
# fałdy materiału: łamana przy powierzchni, wysokość, szerokość; pod każdą lawendowa bruzda
FALDY = (
    (((-1.02, 2.42, -0.72), (-0.62, 2.16, -0.98), (0.02, 2.06, -1.02), (0.64, 2.18, -0.98), (1.02, 2.44, -0.72)), 0.066, 0.125),
    (((-1.05, 2.92, -0.66), (-0.58, 2.62, -0.98), (0.04, 2.50, -1.02), (0.60, 2.60, -0.98), (1.06, 2.88, -0.66)), 0.070, 0.130),
    (((-0.80, 3.36, -0.80), (-0.42, 3.08, -0.98), (0.08, 2.96, -1.02), (0.52, 3.05, -0.99)), 0.058, 0.120),
    (((1.18, 3.22, -0.05), (1.23, 2.72, 0.10), (1.20, 2.16, 0.42)), 0.050, 0.110),
    (((-1.18, 3.22, -0.05), (-1.23, 2.72, 0.10), (-1.20, 2.16, 0.42)), 0.050, 0.110),
    (((1.17, 3.00, -0.55), (1.22, 2.50, -0.34), (1.20, 2.04, 0.08)), 0.050, 0.110),
    (((-1.17, 3.00, -0.55), (-1.22, 2.50, -0.34), (-1.20, 2.04, 0.08)), 0.050, 0.110),
)
CZUB = ((0.0, 3.60, -0.80), (0.0, 0.13, -0.40), 0.42)    # środek, przesunięcie, promień: lekko spiczasty czub ku tyłowi


def _kontur(pol, kat):
    """Punkt konturu (lustrzanego) w kierunku `kat` (0 = w dół, π = w górę) ze środka SR."""
    P = np.array(pol, float)
    P = np.concatenate([P, (P * [-1, 1])[::-1][1:-1]])
    # gładko: krzywa Catmulla-Roma zamknięta, gęsto próbkowana
    n, G = len(P), []
    for i in range(n):
        a, b, c, d = P[(i - 1) % n], P[i], P[(i + 1) % n], P[(i + 2) % n]
        for t in np.linspace(0, 1, 12, endpoint=False):
            G.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    G = np.array(G)
    k = np.unwrap(np.arctan2(G[:, 0] - SR[0], -(G[:, 1] - SR[1])))
    k0 = k[0]
    kk = np.concatenate([k, [k0 + 2 * math.pi]])
    G = np.vstack([G, G[:1]])
    w = (np.asarray(kat) - k0) % (2 * math.pi) + k0
    return np.stack([np.interp(w, kk, G[:, 0]), np.interp(w, kk, G[:, 1])], axis=-1)


def _przekroj(kat, a, yt, yb, n, dol=3.6):
    """Superelipsa o różnej górze i dole; punkt w kierunku kąta (0 = w dół) ze środka (0, CY)."""
    s, c = np.sin(kat), -np.cos(kat)
    b = np.where(c >= 0, yt - CY, CY - yb)
    nn = np.where(c >= 0, n, dol)
    r = (np.abs(s / a) ** nn + np.abs(c / b) ** nn) ** (-1.0 / nn)
    return np.stack([r * s, CY + r * c], axis=-1)


def _normalne(V, F):
    N = np.zeros_like(V)
    for f in F:
        p = V[list(f)]
        n = np.cross(p[1] - p[0], p[2] - p[0]) if len(f) == 3 else np.cross(p[2] - p[0], p[3] - p[1])
        for i in f:
            N[i] += n
    return N / np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]


def _odl_lamanej(V, L):
    """Odległość punktów od łamanej i parametr 0–1 wzdłuż niej."""
    L = np.array(L, float)
    dl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))])
    d, t = np.full(len(V), 9.0), np.zeros(len(V))
    for i in range(len(L) - 1):
        u = L[i + 1] - L[i]
        q = np.clip(((V - L[i]) @ u) / (u @ u), 0, 1)
        e = np.linalg.norm(V - L[i] - q[:, None] * u, axis=1)
        m = e < d
        d[m], t[m] = e[m], ((dl[i] + q * (dl[i + 1] - dl[i])) / dl[-1])[m]
    return d, t


def kaptur(S, segm=48, tony=("w", "wj", "wd"), wnetrze="wd", glebia="wc"):
    """Miękki kaptur: gruby zawinięty rant, lawendowe wnętrze schodzące do twarzy, rowek szwu, skorupa z fałdami
    i spiczastym czubem z tyłu. Jedna zamknięta bryła (twarz odsłonięta, głowa w środku) + lawendowe bruzdy fałd."""
    b_, j_, d_ = tony
    kat = 2 * math.pi * (np.arange(segm) + 0.0) / segm
    G, T = _kontur(GRZBIET, kat), _kontur(TWARZ, kat)
    dg = np.roll(G, -1, axis=0) - np.roll(G, 1, axis=0)
    Ng = np.stack([dg[:, 1], -dg[:, 0]], axis=-1)
    Ng /= np.linalg.norm(Ng, axis=1)[:, None]
    if ((G - SR) * Ng).sum() < 0:
        Ng = -Ng
    zr = np.interp(G[:, 1], [1.86, 2.2, 3.0, 3.49], [0.90, 0.86, 0.95, 1.03])
    R, ton = [], []                                              # pierścienie 3D i ton pasa ZA pierścieniem

    def dodaj(xy, z, t):
        R.append(np.column_stack([xy, np.broadcast_to(z, (segm,))]))
        ton.append(t)
    dodaj(np.array(SR) + (T - SR) * 0.80, 0.46, glebia)
    dodaj(T * [0.98, 1.0], 0.640, wnetrze)
    dodaj(_kontur(WNEKA, kat), 0.735, wnetrze)
    dodaj(G - Ng * 0.055, zr - 0.035, wnetrze)
    dodaj(G - Ng * 0.040, zr + 0.040, None)
    dodaj(G + Ng * 0.025, zr + 0.088, None)
    dodaj(G + Ng * 0.095, zr + 0.062, None)
    dodaj(G + Ng * 0.135, zr - 0.020, None)
    dodaj(G + Ng * 0.132, zr - 0.085, "rowek")
    dodaj(G + Ng * 0.108, zr - 0.120, "rowek")
    dodaj(G + Ng * 0.138, zr - 0.165, None)
    for z, a, yt, yb, n in PRZEKROJE:
        dodaj(_przekroj(kat, a, yt, yb, n, 3.6 if z > -0.4 else 3.1), z, None)
    ost, zt = R[-1][:, :2], None
    for s, zt in TYL:
        dodaj(np.array(BIEGUN[:2]) + (ost - BIEGUN[:2]) * s / 1.0, zt, None)
    V = np.vstack(R + [np.array([[SR[0], SR[1], 0.44], BIEGUN])])
    F, pas = [], []
    for i in range(len(R) - 1):
        for j in range(segm):
            j2 = (j + 1) % segm
            F.append([i * segm + j, i * segm + j2, (i + 1) * segm + j2, (i + 1) * segm + j])
            pas.append(ton[i])
    p0, p1, o = len(V) - 2, len(V) - 1, (len(R) - 1) * segm
    for j in range(segm):
        j2 = (j + 1) % segm
        F.append([j2, j, p0])
        pas.append(glebia)
        F.append([o + j, o + j2, p1])
        pas.append(None)
    N = _normalne(V, F)
    if ((V - [0, 2.6, 0.0]) * N)[11 * segm:-2].sum() < 0:
        F = [f[::-1] for f in F]
        N = -N
    skor = np.zeros(len(V), bool)
    skor[11 * segm:] = True
    skor[-2] = False
    # czub: wyciągnięty miękko do tyłu i w górę
    sr, prz, rr = (np.array(CZUB[0]), np.array(CZUB[1]), CZUB[2])
    d = np.linalg.norm((V - sr) * [1.0, 1.0, 0.85], axis=1) / rr
    waga = np.exp(-d ** 1.35) * skor
    V = V + waga[:, None] * prz
    # fałdy: grzbiet i bruzda poniżej
    N = _normalne(V, F)
    from scipy.spatial import cKDTree
    drz = cKDTree(V[skor])
    ix = np.nonzero(skor)[0]
    P, bruzdy = np.zeros(len(V)), []
    for L, A, w in FALDY:
        L = np.array(L, float)
        gl = np.array([[np.interp(t, np.linspace(0, 1, len(L)), L[:, k]) for k in range(3)] for t in np.linspace(0, 1, 9)])
        gl[1:-1] = (gl[:-2] + 2 * gl[1:-1] + gl[2:]) / 4
        dd, t = _odl_lamanej(V, gl)
        zan = np.sin(np.pi * np.clip(t, 0.0, 1.0)) ** 0.6
        P = np.maximum(P, A * np.exp(-(dd / w) ** 2) * zan * skor)
        dol = gl + np.array([0.0, -0.75 * w, 0.0]) + (np.array([0.0, -0.35 * w, 0.0]) if abs(L[0][0] - L[-1][0]) > 0.5
                                                     else np.array([0.0, 0.2 * w, 0.9 * w]))
        dd, t = _odl_lamanej(V, dol)
        P = P - 0.45 * A * np.exp(-(dd / (0.6 * w)) ** 2) * np.sin(np.pi * np.clip(t, 0, 1)) ** 0.6 * skor
        bruzdy.append(dol)
    V = V + N * P[:, None]
    N = _normalne(V, F)
    tt = []
    for f, p in zip(F, pas):
        if p == "rowek":
            tt.append(d_)
        elif p:
            tt.append(p)
        else:
            ny = N[f].mean(axis=0)[1]
            tt.append(j_ if ny > 0.50 else (d_ if ny < -0.62 else b_))
    cz = [KS.siatka(S, V, F, tt)]
    # bruzdy: cienkie lawendowe kreski wtopione w materiał (zwężone na końcach)
    pr, no = [], []
    for f in F:
        if not skor[f].all():
            continue
        q = V[f]
        for u in np.linspace(0.0, 1.0, 5):
            for v in np.linspace(0.0, 1.0, 5):
                w_ = ((1 - u) * (1 - v), u * (1 - v), u * v, (1 - u) * v) if len(f) == 4 else (1 - u, u * (1 - v), u * v)
                pr.append(sum(k * x for k, x in zip(w_, q)))
                no.append(sum(k * x for k, x in zip(w_, N[f])))
    pr, no = np.array(pr), np.array(no)
    dr = cKDTree(pr)
    for dol in bruzdy:
        pk = dol.copy()
        for _ in range(3):                                       # na powierzchnię, potem wygładzenie (kreska bez drgań)
            _d, i = dr.query(pk, k=6)
            pk = pr[i].mean(axis=1)
            pk[1:-1] = (pk[:-2] + 2 * pk[1:-1] + pk[2:]) / 4
        no_ = no[i].mean(axis=1)
        pk = pk + no_ / np.linalg.norm(no_, axis=1)[:, None] * 0.006
        m = len(pk)
        sz = [0.004 + 0.022 * math.sin(math.pi * k / (m - 1)) ** 0.7 for k in range(m)]
        cz.append(loft(S, [tuple(np.round(p, 4)) for p in pk], sz, sz, glebia, segm=5,
                       szer=(0, 1, 0), konce=("szpic", "szpic"), bez_decymacji=True))
    return cz


# =========================================================================== FUTRO Z POSTRZĘPIONYM BRZEGIEM
def futro_brzeg(S, x, y0, zwrot, r0, r1, dolina, konce, ile, rnd, faza=0.0, ksztalt=1.6, na=6, wyb=0.026, gr=0.055,
                z0=0.0, tony=("w", "wj", "wd")):
    """Rękaw sierści z jednego kawałka: od y0 w górę (zwrot = 1) albo w dół (−1), brzeg rozchodzi się w `ile` pulchnych
    kępek o własnej długości (konce = od, do) i pochyleniu. ksztalt: 1,6 — miękko zaostrzone kępki, 2,5 — obłe fale;
    na = liczba ścian na kępkę."""
    b_, j_, d_ = tony
    n = ile * na
    dl = [rnd.uniform(*konce) for _ in range(ile)]
    sk = [rnd.uniform(-0.16, 0.16) for _ in range(ile)]
    ks = [1.0 - abs(2.0 * u / na - 1.0) ** ksztalt for u in range(na)]
    V = []

    def rzad(v, wew):
        for j in range(n):
            i, u = j // na, j % na
            k = 2 * math.pi * (j / n) + faza
            h = dolina + (dl[i] - dolina) * ks[u]
            if u == 0:                                           # dolinka między sąsiednimi kępkami
                h = dolina * (0.9 + 0.2 * ((i * 7) % 3) / 2.0)
            k += sk[i] * v * v * ks[u]
            r = r0 + (r1 - r0) * v + wyb * ks[u] * math.sin(math.pi * min(1.0, 0.25 + 0.7 * v))
            if wew:
                r -= gr * (1.0 - 0.75 * v)
            V.append([x + r * math.cos(k), y0 + zwrot * v * h, z0 + r * math.sin(k)])
    for v, wew in ((0.0, 0), (0.38, 0), (0.72, 0), (1.0, 0), (0.70, 1), (0.0, 1)):
        rzad(v, wew)
    F, T = [], []
    for a in range(6):
        b = (a + 1) % 6
        for j in range(n):
            j2 = (j + 1) % n
            f = [a * n + j, a * n + j2, b * n + j2, b * n + j]
            F.append(f if zwrot < 0 else f[::-1])
            u = j % na
            T.append(d_ if a >= 3 or (u == na - 1 and a >= 1) else (j_ if a >= 1 and 0 < u < na - 2 else b_))
    return KS.siatka(S, V, F, T)


# =========================================================================== LISI OGNIK
def _n(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def ognik(S, SN, c, h, kier=(0.0, 1.0, 0.0), bok=(0.0, 0.0, 1.0), wyg=1.0, gr=0.62, jezyki=3):
    """Bryłowy płomyk z ikony: pękata nasada i trzy wygięte języki (S) o prawie okrągłym przekroju w siatce S (turkus
    z ciemną nasadą), jasny rdzeń po zewnętrznej w świecącej siatce SN."""
    K, B = _n(kier), _n(bok)
    B = _n(B - K * (B @ K))
    N = np.cross(B, K)                                           # na zewnątrz buta
    if N[0] < 0:
        N = -N
    c = np.asarray(c, float)

    def p(u, v, w):
        return tuple(np.round(c + (B * u + K * v + N * w) * h, 4))
    cz = []
    #        nasada u, wygięcia u (środek, koniec), wysokość, pół szerokości, odsunięcie
    plan = ((0.00, 0.12, -0.12, 0.08, 1.00, 0.235, 0.00), (-0.22, -0.40, -0.36, -0.52, 0.60, 0.150, 0.03),
            (0.22, 0.38, 0.33, 0.48, 0.74, 0.150, -0.02))[:jezyki]
    for u0, u1, u2, u3, wys, sz, od in plan:
        u1, u2, u3 = u0 + (u1 - u0) * wyg, u0 + (u2 - u0) * wyg, u0 + (u3 - u0) * wyg
        w_ = [0.55 * sz, 1.0 * sz, 0.82 * sz, 0.42 * sz, 0.02]
        cz.append(loft(S, [p(u0 * 0.6, 0.0, od), p(u1 * 0.8, 0.22 * wys, od + 0.02), p(u1, 0.45 * wys, od + 0.03),
                           p(u2, 0.74 * wys, od + 0.01), p(u3, wys, od - 0.02)], [q * h for q in w_],
                       [q * h * gr * 1.35 for q in w_], "n", segm=8, szer=tuple(B), konce=("kopula", "szpic"), kopula=0.6,
                       ile=7, bez_decymacji=True, tony=[{"t": [0.62, 1.0], "ton": "nj"}]))
    # rdzeń: jasna kropla z ogonkiem, wystaje z zewnętrznej strony płomienia
    r = 0.105
    cz.append(loft(SN, [p(0.01, 0.08, 0.17), p(0.07, 0.22, 0.215), p(0.05, 0.40, 0.195), p(-0.04, 0.62, 0.11)],
                   [0.6 * r * h, r * h, 0.62 * r * h, 0.01 * h], [0.55 * r * h, 0.9 * r * h, 0.6 * r * h, 0.01 * h], "nj",
                   segm=7, szer=tuple(B), konce=("kopula", "szpic"), kopula=0.7, ile=5, bez_decymacji=True))
    return cz
