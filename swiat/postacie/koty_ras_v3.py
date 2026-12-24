# -*- coding: utf-8 -*-
"""KOTY RAS V3 — gładkie modele kotów ras (polecenie Pawła 24.12.2026: „ulepszyć modele kotów ras”; najpierw elf,
reszta po zatwierdzeniu). Status: propozycja, nic w grze.

Czym różni się od koty_wg_rzutow.py (koty z klocków, dziś w grze): ciało to kilkadziesiąt gładkich siatek, każda
przypięta do jednej kości kota — ta sama metoda co gładkie zbroje i bronie. NIE zmieniają się: kości, klipy, chwyty,
zaczepy ani wymiary. Nowe bryły leżą w obwiedni dzisiejszego kota (komenda `obwiednia`), dlatego zbroje, hełmy, tarcze
i bronie pasują bez przeróbek (komenda `zbroje`).

Geometria powstaje tutaj (numpy), w ŚWIECIE kota w spoczynku (studa, +X lewa strona kota, +Y góra, +Z przód). Kolor:
jedna tekstura na rasę — kolumna = materiał, wysokość = jasność (0 cień … 1 światło), więc przejścia są gładkie bez
malowania. Cień w zagłębieniach dolicza Blender (koty_ras_v3_blender.py) do tej samej jasności.

Nazwy siatek trzymają się zasad gry: „Wlosy…” i „Warkocz…” chowają hełmy (StrojeKota „ukrywa”), z „Ucho …”
i „Ucho srodek …” gra robi osłony uszu, „kepka” nie wchodzi do osłony. Elf ma JEDNĄ parę uszu (Paweł 24.11).

    python -B swiat/postacie/koty_ras_v3.py obwiednia elf           # ile nowe ciało wystaje poza dzisiejsze
    python -B swiat/postacie/koty_ras_v3.py zbroje elf [zestaw …]   # przebicia przez zbroje: spoczynek i klipy
    python -B swiat/postacie/koty_ras_v3.py bronie elf              # broń i tarcza w łapie w klipach walki
    python -B swiat/postacie/koty_ras_v3.py rendery elf [--tylko a,b]  # Blender: ujęcia do makiety
    python -B swiat/postacie/koty_ras_v3.py film elf                # Blender + ffmpeg: animacje obok siebie (mp4)
    python -B swiat/postacie/koty_ras_v3.py plansza elf             # jeden obraz do zatwierdzenia
"""
import copy
import json
import math
import os
import sys
import tempfile

for _w in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_w, "1")                        # każdy proces kontroli rezerwowałby pamięć na wszystkie wątki

import numpy as np

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
sys.dont_write_bytecode = True

WYNIK = os.path.join(TU, "wynik", "koty_ras_v3")
SKRYPT = os.path.join(TU, "koty_ras_v3_blender.py")
PROCESY = int(os.environ.get("KOTY_PROCESY", 4))          # więcej = brak pamięci, gdy obok pracuje Studio i Blender
CACHE = os.path.join(tempfile.gettempdir(), "koty_ras_v3")

# =========================================================================== kolory (0 = cień … 1 = światło)
RASY = {
    "elf": {
        "nazwa": "Kot-Elf",
        "kolory": {
            "futro": ("E09A5C", "FFC98C", "FFDCAC", "FFEFD2"),
            "wlosy": ("F5C044",) * 4,                          # jeden odcień (Paweł 24.12): bez połysku i cieniowania
            "ucho": ("CF6672", "EE9098", "F8B2B0", "FFD6CE"),
            "koszulka": ("CDB07A", "F3E0B4", "FFF1D2", "FFFDF4"),
            "lamowka": ("9C7A45", "C9A565", "DDBE82", "F0DCAE"),
            "spodenki": ("154D2B", "25813F", "35A055", "70D088"),
            "zielen": ("14803A", "32BB4F", "5EDD6C", "B4FBA0"),
            "oko": ("1E8A3E", "2FB24F", "46CF62", "7BE884"),
            "bialko": ("C9D8CC", "EEF5EC", "FFFFFF", "FFFFFF"),
            "zrenica": ("12301C", "12301C", "173A23", "173A23"),
            "biel": ("FFFFFF", "FFFFFF", "FFFFFF", "FFFFFF"),
            "tusz": ("3A2012", "56331D", "6E4528", "8A5A36"),
            "brew": ("8A5A22", "A8722E", "BF883C", "D8A458"),
            "ornament": ("B9782C", "D2923E", "E0A650", "F0C070"),
            "nos": ("C8506C", "EE7F95", "FBA3B2", "FFD9DE"),
        }},
}
W, H, D = 1.7, 1.5, 1.5                                   # głowa: te same wymiary co dziś
YC = 2.6                                                  # środek głowy w świecie
R_GLOWY = 0.17                                            # dziś ścięcie 0,14; większe odsłania wnętrze hełmów


# =========================================================================== cegiełki
def gl(x, a, b):
    """Gładkie przejście 0 → 1 między a i b (działa też dla a > b)."""
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _n(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def _se(th, n):
    c, s = np.cos(th), np.sin(th)
    return np.sign(c) * np.abs(c) ** (2.0 / n), np.sign(s) * np.abs(s) ** (2.0 / n)


def normalne(V, F):
    N = np.zeros_like(V)
    f = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    for i in range(3):
        np.add.at(N, F[:, i], f)
    return _n(N)


def krata(nw, nk, zamknij):
    """Trójkąty siatki wierszy × kolumn (wiersz po wierszu); zamknij = kolumny zawijają się."""
    F = []
    for i in range(nw - 1):
        for j in range(nk if zamknij else nk - 1):
            j2 = (j + 1) % nk
            a, b, c, d = i * nk + j, i * nk + j2, (i + 1) * nk + j2, (i + 1) * nk + j
            F += [(a, b, c), (a, c, d)]
    return F


def gesto(P, ile, *kan):
    from scipy.interpolate import PchipInterpolator
    P = np.asarray(P, float)
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    t = np.linspace(0, s[-1], ile)
    wyn = [PchipInterpolator(s, P)(t)]
    for k in kan:
        k = np.asarray(k if np.ndim(k) else [k] * len(P), float)
        wyn.append(PchipInterpolator(s, k)(t))
    return wyn


class Czesc:
    """Kawałek siatki w jednym kolorze: wierzchołki, trójkąty, jasność wierzchołków."""

    def __init__(self, V, F, kolor, T=None, zewn=None, obrys=None):
        self.V, self.F, self.kolor = np.asarray(V, float), np.asarray(F, int), kolor
        # ściany na zewnątrz: znak objętości (bryły zamknięte) albo podany kierunek (płatki na twarzy)
        f = np.cross(self.V[self.F[:, 1]] - self.V[self.F[:, 0]], self.V[self.F[:, 2]] - self.V[self.F[:, 0]])
        if zewn is None:
            c = self.V.mean(axis=0)
            znak = float(np.einsum("ij,ij->", self.V[self.F[:, 0]] - c, f))
        else:
            znak = float((f @ np.asarray(zewn, float)).sum())
        if znak < 0:
            self.F = self.F[:, ::-1]
        self.obrys = (zewn is None) if obrys is None else obrys   # kontur w renderze: nie na płatkach twarzy
        N = normalne(self.V, self.F)
        if T is None:
            T = 0.5 + 0.16 * N[:, 1]
        elif callable(T):
            T = T(self.V, N)
        self.T = np.broadcast_to(np.asarray(T, float), (len(self.V),)).copy()

    def lustro(self):
        c = copy.copy(self)
        c.V = self.V * np.array([-1.0, 1.0, 1.0])
        c.F = self.F[:, ::-1]
        c.T = self.T.copy()
        return c


def rura(P, a, b=None, kolor="futro", n=2.0, seg=12, ile=None, szer=(1, 0, 0), norm=None, kap=(0.8, 0.8), T=None):
    """Przeciągnięty przekrój (superelipsa a × b). `szer` = kierunek osi a; `norm` = kierunek osi b w punktach."""
    P = np.asarray(P, float)
    k = len(P)
    a = np.asarray(a if np.ndim(a) else [a] * k, float)
    b = a if b is None else np.asarray(b if np.ndim(b) else [b] * k, float)
    if norm is not None:
        norm = np.asarray(norm, float)
        norm = np.tile(norm, (k, 1)) if norm.ndim == 1 else norm
    if ile:
        kan = [a, b] + ([norm[:, i] for i in range(3)] if norm is not None else [])
        w = gesto(P, ile, *kan)
        P, a, b = w[0], w[1], w[2]
        if norm is not None:
            norm = np.stack(w[3:6], axis=1)
    k = len(P)
    tt = _n(np.gradient(P, axis=0))
    if norm is not None:
        B = _n(norm - (norm * tt).sum(1, keepdims=True) * tt)
        A = np.cross(B, tt)
    else:
        s = np.tile(np.asarray(szer, float), (k, 1))
        A = _n(s - (s * tt).sum(1, keepdims=True) * tt)
        B = np.cross(tt, A)
    pier = [(P[i], A[i], B[i], a[i], b[i]) for i in range(k)]

    def czapka(i, kier, r):
        if r <= 0:
            return [], P[i] + tt[i] * kier * 0.002
        r = min(a[i], b[i]) * r
        return [(P[i] + tt[i] * kier * r * math.sin(f), A[i], B[i], a[i] * math.cos(f), b[i] * math.cos(f))
                for f in (math.radians(32), math.radians(62))], P[i] + tt[i] * kier * r
    p0, c0 = czapka(0, -1, kap[0])
    p1, c1 = czapka(k - 1, 1, kap[1])
    pier = p0[::-1] + pier + p1
    cs, sn = _se(2 * np.pi * np.arange(seg) / seg, n)
    V = np.concatenate([c + np.outer(cs * aa, A_) + np.outer(sn * bb, B_) for c, A_, B_, aa, bb in pier])
    F = krata(len(pier), seg, True)
    m = len(V)
    V = np.vstack([V, c0, c1])
    o = (len(pier) - 1) * seg
    for j in range(seg):
        j2 = (j + 1) % seg
        F += [(m, j2, j), (m + 1, o + j, o + j2)]
    return Czesc(V, F, kolor, T)


def bryla(c, h, kolor="futro", n=2.6, seg=16, pier=10, rot=None, T=None):
    """Superelipsoida: środek, półwymiary, n = 2 kula … 5 prawie klocek; rot = macierz 3×3."""
    fi = np.linspace(-np.pi / 2, np.pi / 2, pier + 1)[1:-1]
    cs, sn = _se(2 * np.pi * np.arange(seg) / seg, n)
    V = []
    for f in fi:
        cf, sf = _se(f, n)
        V.append(np.stack([cs * cf, np.full(seg, sf), sn * cf], axis=1))
    V = np.vstack(V + [[[0, -1, 0]], [[0, 1, 0]]]) * np.asarray(h, float)
    F = krata(len(fi), seg, True)
    m, o = len(V) - 2, (len(fi) - 1) * seg
    for j in range(seg):
        j2 = (j + 1) % seg
        F += [(m, j2, j), (m + 1, o + j, o + j2)]
    if rot is not None:
        V = V @ np.asarray(rot, float).T
    return Czesc(V + np.asarray(c, float), F, kolor, T)


def obr(x=0, y=0, z=0):
    x, y, z = (math.radians(v) for v in (x, y, z))
    X = np.array([[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]])
    Y = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    Z = np.array([[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1]])
    return Z @ Y @ X


def platek(kontur, srodek, zf, off, kopula=0.0, kolor="biel", T=0.6, pier=3):
    """Płatek na powierzchni (twarz, koszulka): gwiaździsty kontur 2D, leży `off` nad powierzchnią zf(x, y)."""
    K, s = np.asarray(kontur, float), np.asarray(srodek, float)
    XY, rr = [s[None]], [np.zeros(1)]
    for i in range(1, pier + 1):
        r = i / pier
        XY.append(s + (K - s) * r)
        rr.append(np.full(len(K), r))
    XY.append(K + (K - s) * 0.02)
    rr.append(np.full(len(K), 1.0))
    XY, rr = np.vstack(XY), np.concatenate(rr)
    z = zf(XY[:, 0], XY[:, 1]) + off + kopula * (1 - rr ** 2)
    z[-len(K):] -= off + 0.02                                    # rąbek schodzi pod powierzchnię
    m = len(K)
    F = [(0, 1 + (j + 1) % m, 1 + j) for j in range(m)]          # kolejność jak w krata(): Roblox nie rysuje tyłu ścian
    F += [tuple(1 + v for v in f) for f in krata(pier + 1, m, True)]
    t = T(XY[:, 0], XY[:, 1], rr) if callable(T) else T
    return Czesc(np.column_stack([XY, z]), F, kolor, t, zewn=(0, 0, 1))


def kreska(P2, w, zf, off=0.004, wys=0.012, kolor="tusz", T=0.5, ile=14):
    """Wypukła kreska na powierzchni: krzywa 2D, półszerokość w punktach krzywej."""
    P, w = gesto(np.column_stack([np.asarray(P2, float), np.zeros(len(P2))]), ile, w)
    tt = _n(np.gradient(P[:, :2], axis=0))
    nn = np.column_stack([-tt[:, 1], tt[:, 0]])
    V, u, h = [], (-1.0, -0.62, 0.0, 0.62, 1.0), (-0.02, 0.6, 1.0, 0.6, -0.02)
    for i in range(ile):
        for ui, hi in zip(u, h):
            q = P[i, :2] + nn[i] * ui * w[i]
            V.append((q[0], q[1], float(zf(q[0], q[1])) + (off + wys * hi if hi > 0 else -0.015)))
    return Czesc(V, krata(ile, 5, False), kolor, T, zewn=(0, 0, 1))


# =========================================================================== ciało: zbiór siatek na kościach
class Cialo:
    def __init__(self):
        self.s = {}

    def dodaj(self, nazwa, kosc, *cz):
        self.s.setdefault(nazwa, {"kosc": kosc, "cz": []})["cz"] += list(cz)

    def para(self, nazwa, kosc, *cz):
        """Siatka lewej strony (+X) i jej odbicie; nazwa „Ucho {}” dostaje L / P jak w dzisiejszych modelach."""
        self.dodaj(nazwa.format("L"), "Left" + kosc if kosc not in ("Head",) else kosc, *cz)
        self.dodaj(nazwa.format("P"), "Right" + kosc if kosc not in ("Head",) else kosc, *[c.lustro() for c in cz])

    def zlozone(self):
        """{nazwa: (kość, V, F, T, numer koloru wierzchołka jako nazwa)}."""
        wyn = {}
        for n, d in self.s.items():
            V, F, T, K, O, o = [], [], [], [], [], 0
            for c in d["cz"]:
                V.append(c.V)
                F.append(c.F + o)
                T.append(c.T)
                K += [c.kolor] * len(c.V)
                O += np.broadcast_to(np.asarray(c.obrys, float), (len(c.V),)).round(3).tolist()
                o += len(c.V)
            wyn[n] = (d["kosc"], np.vstack(V), np.vstack(F), np.clip(np.concatenate(T), 0, 1), K, O)
        return wyn


# ------------------------------------------------------------------------------------------- głowa (wspólna)
def _skala_x(y):
    """Czubek głowy odrobinę węższy (dziś: prosty klocek 1,7); policzki i broda pełne — tam opierają się hełmy."""
    return 1.0 - 0.04 * gl(y, 2.95, 3.35)


def _wypuklosc(x, y):
    """Pyszczek (dwie poduszki) i broda — w granicach dzisiejszego nosa i mordki (z do 0,82)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    return (0.075 * np.exp(-((np.abs(x) - 0.12) / 0.15) ** 2 - ((y - 2.285) / 0.115) ** 2)
            + 0.03 * np.exp(-(x / 0.16) ** 2 - ((y - 2.10) / 0.07) ** 2)
            + 0.02 * np.exp(-(x / 0.10) ** 2 - ((y - 2.50) / 0.16) ** 2))


def z_twarzy(x, y):
    x, y = np.asarray(x, float) / _skala_x(y), np.asarray(y, float)
    dx = np.maximum(np.abs(x) - (W / 2 - R_GLOWY), 0)
    dy = np.maximum(np.abs(y - YC) - (H / 2 - R_GLOWY), 0)
    return D / 2 - R_GLOWY + np.sqrt(np.maximum(R_GLOWY ** 2 - dx ** 2 - dy ** 2, 0)) + _wypuklosc(x, y)


def _czaszka():
    """Zaokrąglony sześcian o gęstszej siatce z przodu (pyszczek i gładkie rozjaśnienie mordki)."""
    h, r = np.array([W, H, D]) / 2, R_GLOWY
    katy = np.tan(np.radians([45, 20])) * r

    def os_(hi, m):
        pl = np.linspace(-(hi - r), hi - r, m)
        k = (hi - r) + katy[::-1]
        return np.concatenate([-k[::-1], pl, k])
    ox, oy, oz = os_(h[0], 11), os_(h[1], 9), os_(h[2], 3)
    pkt, idx, F = [], {}, []

    def w(p):
        kl = tuple(np.round(p, 5))
        if kl not in idx:
            idx[kl] = len(pkt)
            pkt.append(p)
        return idx[kl]
    for os_a, (ga, gb, i, j, l) in enumerate(((oy, oz, 1, 2, 0), (ox, oz, 0, 2, 1), (ox, oy, 0, 1, 2))):
        for zn in (1, -1):
            for a in range(len(ga) - 1):
                for b in range(len(gb) - 1):
                    q = []
                    for da, db in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        p = np.zeros(3)
                        p[i], p[j], p[l] = ga[a + da], gb[b + db], zn * h[l]
                        q.append(w(p))
                    n = np.cross(np.array(pkt[q[1]]) - pkt[q[0]], np.array(pkt[q[2]]) - pkt[q[0]])
                    if n[l] * zn < 0:
                        q = q[::-1]
                    F += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    P = np.array(pkt)
    rdz = np.clip(P, -(h - r), h - r)
    V = rdz + _n(P - rdz) * r
    y = V[:, 1] + YC
    przod = V[:, 2] > h[2] - r
    V[:, 2] += np.where(przod, _wypuklosc(V[:, 0], y), 0)
    V[:, 0] *= _skala_x(y)
    V[:, 1] = y

    def T(V, N):
        x, y, z = V.T
        t = 0.60 + 0.10 * N[:, 1] - 0.10 * gl(z, 0.2, -0.7)
        f = gl(z, 0.35, 0.72)
        t += f * 0.42 * np.exp(-(x / 0.40) ** 4 - ((y - 2.22) / 0.27) ** 4)       # jasna mordka
        t += f * 0.12 * np.exp(-(x / 0.16) ** 2 - ((y - 2.75) / 0.30) ** 2)       # jasny grzbiet nosa i czoło
        t -= f * 0.10 * gl(np.abs(x), 0.55, 0.85)                                 # boki twarzy cieplejsze
        return t
    return Czesc(V, F, "futro", T)


def _nos_i_usta():
    zf = z_twarzy
    V = bryla((0, 0, 0), (0.095, 0.062, 0.045), "nos", n=2.4, seg=14, pier=8).V.copy()
    b = bryla((0, 0, 0), (0.095, 0.062, 0.045), "nos", n=2.4, seg=14, pier=8)
    V[:, 0] *= 0.62 + 0.38 * gl(V[:, 1], -0.062, 0.035)            # trójkątny: wąski u dołu
    V += np.array([0, 2.455, float(zf(0, 2.455)) + 0.012])
    nos = Czesc(V, b.F, "nos", lambda V, N: 0.5 + 0.45 * gl(N[:, 1], 0.1, 0.9), obrys=False)
    cz = [nos, kreska([(0, 2.40), (0, 2.335)], [0.012, 0.012], zf, ile=4)]
    for zn in (1, -1):
        luk = [(0, 2.338), (zn * 0.05, 2.298), (zn * 0.115, 2.290), (zn * 0.175, 2.318), (zn * 0.212, 2.368)]
        cz.append(kreska(luk, [0.012, 0.015, 0.015, 0.013, 0.006], zf, ile=12))
    return cz


def _wasy():
    cz = []
    for y0, y1, dl in ((2.42, 2.53, 1.12), (2.33, 2.33, 1.16), (2.24, 2.13, 1.10)):
        P = [(0.665, y0, 0.690), (0.80, (y0 * 0.6 + y1 * 0.4) + 0.018, 0.775), (0.98, y0 * 0.25 + y1 * 0.75 + 0.012, 0.785),
             (dl, y1 - 0.012, 0.77)]
        cz.append(rura(P, [0.011, 0.011, 0.009, 0.003], None, "tusz", seg=5, ile=6, kap=(0, 0), T=0.4))
    for c in cz:
        c.obrys = False
    return cz


def _oko(x0, y0, a, b, zn_blysk=1):
    """Lewe oko (+X), proste i kreskówkowe (Paweł 24.12: „zbyt realistyczne oczy”): płaska zielona plama o kształcie
    zaokrąglonego klocka z jaśniejszym dołem, duża ciemna źrenica, jeden duży i jeden mały błysk, krótka brązowa
    powieka. Bez białka, gradientu tęczówki, rzęs i czarnej obwódki (uwaga z 26.11: oczy elfki łagodne)."""
    zf = z_twarzy

    def owal(xs, ys, rx, ry, n, m=20):
        c, s = _se(np.linspace(0, 2 * np.pi, m, endpoint=False), n)
        return np.column_stack([xs + rx * c, ys + ry * s])
    cz = [platek(owal(x0, y0, a, b, 3.0, 24), (x0, y0), zf, 0.012, 0.0, "oko", 0.42, pier=2)]
    dol = [(x, min(y, y0 - b * 0.42)) for x, y in owal(x0, y0, a * 0.86, b * 0.88, 3.0, 24)]
    cz.append(platek(dol, (x0, y0 - b * 0.65), zf, 0.017, 0.0, "oko", 0.95, pier=1))
    cz.append(platek(owal(x0, y0 + 0.01, a * 0.50, b * 0.62, 2.6, 18), (x0, y0 + 0.01), zf, 0.022, 0.0, "zrenica", 0.4,
                     pier=1))
    for dx, dy, r1, r2 in ((-0.42 * zn_blysk, 0.42, 0.30, 0.27), (0.42 * zn_blysk, -0.42, 0.15, 0.14)):
        cz.append(platek(owal(x0 + dx * a, y0 + dy * b, r1 * a, r2 * b, 2.8, 12), (x0 + dx * a, y0 + dy * b), zf, 0.028,
                         0.0, "biel", 1.0, pier=1))
    cz.append(kreska([(x0 - a * 0.92, y0 + b * 0.90), (x0 - a * 0.35, y0 + b * 1.09), (x0 + a * 0.40, y0 + b * 1.10),
                      (x0 + a * 1.10, y0 + b * 0.92)], [0.010, 0.020, 0.022, 0.012], zf, 0.014, 0.014, "tusz", 0.45,
                     ile=9))
    return cz


def _uszy_wysokie(c, kepka=True):
    """Wysokie uszy rysia: zewnętrzna muszla, wklęsły różowy środek, futerko u nasady, pędzelek na czubku.
    Układ: staw ucha (0,6; 3,24; −0,05), odchylenie 22° na bok — jak dziś."""
    R, o = obr(z=-22) @ obr(y=24), np.array([0.6, 3.24, -0.13])
    nv, nu = 13, 9
    v = np.linspace(0, 1, nv) ** 0.9
    sr = 0.05 + 0.20 * v ** 1.6
    w = 0.335 * (1 - 0.10 * (1 - gl(v, 0, 0.2))) * (1 - v ** 1.55) ** 0.85 + 0.018
    yy = 0.05 + 1.14 * v
    gleb = 0.235 * (1 - v) ** 0.75 + 0.03
    wkl = 0.14 * (1 - v) ** 0.6

    def przod(u, i):
        return 0.115 - 0.05 * v[i] - wkl[i] * np.cos(np.clip(np.abs(u) / 0.86, 0, 1) * np.pi / 2) ** 0.8 \
            - 0.05 * gl(np.abs(u), 0.88, 1.0)
    rz = []
    for i in range(nv):
        u = np.sin(np.linspace(-np.pi / 2, np.pi / 2, nu))
        f = np.column_stack([sr[i] + w[i] * u, np.full(nu, yy[i]), przod(u, i)])
        ub = u[::-1][1:-1]
        t = np.column_stack([sr[i] + w[i] * ub * 1.0, np.full(nu - 2, yy[i]),
                             0.06 - 0.05 * v[i] - gleb[i] * np.sqrt(np.clip(1 - ub ** 2, 0, 1))])
        rz.append(np.vstack([f, t]))
    m = len(rz[0])
    V = np.vstack(rz + [[[sr[-1] + 0.01, yy[-1] + 0.03, 0.03]], [[0.05, 0.02, 0.0]]])
    F = krata(nv, m, True)
    for j in range(m):
        j2 = (j + 1) % m
        F += [((nv - 1) * m + j, (nv - 1) * m + j2, len(V) - 2), (j2, j, len(V) - 1)]
    T = np.concatenate([np.full(m, 0.42 + 0.22 * v[i]) for i in range(nv)] + [[0.6], [0.3]])
    c.para("Ucho {}", "Ear", Czesc(V @ R.T + o, F, "futro", T))
    ni, V, T = 7, [], []
    ii = [i for i in range(nv) if 0.03 < v[i] < 0.90]
    for i in ii:
        for u in np.linspace(-0.74, 0.74, ni):
            V.append((sr[i] + w[i] * u, yy[i], float(przod(u, i)) + 0.014))
            T.append(0.30 + 0.45 * abs(u) + 0.22 * v[i])
    c.para("Ucho srodek {}", "Ear", Czesc(np.array(V) @ R.T + o, krata(len(ii), ni, False), "ucho", T, zewn=(0, 0, 1)))
    kep = []
    for x, dl, kat in ((-0.17, 0.40, 10), (-0.07, 0.48, 2), (0.06, 0.40, -9), (0.17, 0.30, -20)):
        a = math.radians(kat)
        P = [(x, 0.10, 0.03), (x + 0.02 - math.sin(a) * dl * 0.5, 0.10 + dl * 0.55, 0.085),
             (x + 0.03 - math.sin(a) * dl, 0.10 + dl, 0.055)]
        kep.append(rura(np.array(P) @ R.T + o, [0.07, 0.062, 0.004], [0.028, 0.026, 0.003], "futro", seg=5, ile=4,
                        szer=R @ np.array([1.0, 0, 0]), kap=(0.3, 0), T=lambda V, N: 0.72 + 0.28 * gl(V[:, 1], 3.35, 3.8)))
    if kepka:
        for dx, dl, r in ((0.02, 0.26, 0.050), (0.13, 0.18, 0.034), (-0.09, 0.16, 0.032)):
            P = [(sr[-1] - 0.02, yy[-1] - 0.09, 0.0), (sr[-1] + dx * 0.55, yy[-1] + dl * 0.45, 0.0),
                 (sr[-1] + dx * 1.35, yy[-1] + dl, -0.01)]
            kep.append(rura(np.array(P) @ R.T + o, [r * 0.8, r, 0.003], None, "brew", seg=6, ile=4, kap=(0.3, 0),
                            T=lambda V, N: 0.35 + 0.6 * gl(V[:, 1], 4.15, 4.42)))
    c.para("Ucho kepka {}", "Ear", *kep)


# ------------------------------------------------------------------------------------------- tułów i łapy (wspólne)
def _przekroj(y, ys, a, b, n):
    from scipy.interpolate import PchipInterpolator
    fa, fb = PchipInterpolator(ys, a), PchipInterpolator(ys, b)

    def z(x, yy):
        aa, bb = fa(np.clip(yy, ys[0], ys[-1])), fb(np.clip(yy, ys[0], ys[-1]))
        return bb * (1 - np.clip(np.abs(x) / aa, 0, 0.999) ** n) ** (1.0 / n)
    return z


def _tulow(c):
    # koszulka: ramiona zaokrąglone, talia węższa, dół lekko rozszerzony z podwinięciem
    ys = [0.965, 1.00, 1.06, 1.10, 1.30, 1.55, 1.74, 1.83, 1.875]
    a = [0.735, 0.748, 0.742, 0.712, 0.672, 0.672, 0.668, 0.610, 0.500]
    b = [0.555, 0.568, 0.562, 0.535, 0.505, 0.505, 0.500, 0.455, 0.370]
    n = 3.6
    kosz = rura([(0, y, 0) for y in ys], a, b, "koszulka", n=n, seg=26, kap=(0.01, 0.01))
    # miękkie fałdy w talii
    V = kosz.V.copy()
    fala = 0.012 * np.sin(V[:, 0] * 13 + V[:, 1] * 5) * gl(V[:, 1], 1.55, 1.25) * gl(V[:, 1], 1.05, 1.14)
    V[:, 2] += np.sign(V[:, 2]) * fala
    kosz = Czesc(V, kosz.F, "koszulka", lambda V, N: 0.60 + 0.14 * N[:, 1] + 0.10 * gl(V[:, 1], 1.1, 1.7)
                 - 0.30 * gl(V[:, 1], 1.0, 0.95) + 6.0 * np.interp(np.arange(len(V)), np.arange(len(fala)), fala))
    zf = _przekroj(None, ys, a, b, n)
    V_k = [(-0.155, 1.845), (-0.10, 1.76), (-0.045, 1.675), (0, 1.625), (0.045, 1.675), (0.10, 1.76), (0.155, 1.845),
           (0.08, 1.862), (0, 1.867), (-0.08, 1.862)]
    dek = platek(V_k, (0, 1.77), zf, 0.006, 0.0, "futro", 0.42, pier=2)
    lam = [kreska([(zn * 0.175, 1.855), (zn * 0.105, 1.752), (zn * 0.045, 1.662), (0, 1.602)],
                  [0.026, 0.026, 0.025, 0.022], zf, 0.006, 0.020, "koszulka", 0.90, ile=8) for zn in (1, -1)]
    szew = []
    for zn in (1, -1):                                             # szew podwinięcia z przodu i z tyłu
        pas = [(x, 1.083 + 0.0 * x) for x in np.linspace(-0.60, 0.60, 9)]
        k = kreska(pas, [0.007] * 9, zf, 0.003, 0.006, "lamowka", 0.55, ile=14)
        if zn < 0:
            k = Czesc(k.V * np.array([1, 1, -1.0]), k.F, "lamowka", 0.55, zewn=(0, 0, -1))
        szew.append(k)
    c.dodaj("Koszulka", "UpperTorso", kosz, dek, *lam, *szew)
    # spodenki: biodra + nogawki z mankietem
    yb, ab, bb = [0.725, 0.80, 0.90, 1.00], [0.640, 0.672, 0.675, 0.640], [0.470, 0.500, 0.505, 0.480]
    zs = _przekroj(None, yb, ab, bb, 3.6)
    kiesz = [kreska([(zn * 0.30, 0.955), (zn * 0.36, 0.875), (zn * 0.47, 0.835), (zn * 0.585, 0.835)], [0.012] * 4, zs,
                    0.004, 0.012, "spodenki", 0.92, ile=9) for zn in (1, -1)]
    c.dodaj("Spodenki", "LowerTorso", rura([(0, y, 0) for y in yb], ab, bb, "spodenki", n=3.6, seg=24, kap=(0.01, 0.05)),
            kreska([(0, 0.96), (0.004, 0.86), (0, 0.76)], [0.010] * 3, zs, 0.004, 0.010, "spodenki", 0.18, ile=6), *kiesz)
    yn = [0.478, 0.492, 0.535, 0.552, 0.64, 0.745]
    c.para("Nogawka", "UpperLeg", rura([(0.3, y, 0) for y in yn], [0.262, 0.282, 0.284, 0.268, 0.268, 0.272],
                                       [0.268, 0.290, 0.292, 0.275, 0.280, 0.288], "spodenki", n=3.0, seg=18,
                                       kap=(0.05, 0.12), T=lambda V, N: 0.50 + 0.18 * N[:, 1] + 0.24 * gl(V[:, 1], 0.56, 0.53)
                                       - 0.35 * gl(V[:, 1], 0.49, 0.46)))
    # łydka i łapa z trzema palcami
    c.para("Lydka", "LowerLeg", rura([(0.3, y, z) for y, z in ((0.165, 0.0), (0.22, 0.0), (0.34, 0), (0.445, 0))],
                                     [0.192, 0.188, 0.192, 0.198], [0.194, 0.190, 0.194, 0.200], "futro", n=2.5, seg=14,
                                     kap=(0.03, 0.06)))
    lapa = [bryla((0.3, 0.092, 0.17), (0.238, 0.092, 0.350), "futro", n=2.7, seg=14, pier=7,
                  T=lambda V, N: 0.50 + 0.22 * N[:, 1] + 0.14 * gl(V[:, 2], 0.2, 0.5))]
    for x, z, r in ((0.148, 0.505, 0.090), (0.30, 0.548, 0.096), (0.452, 0.505, 0.090)):
        lapa.append(bryla((x, 0.084, z), (r, 0.082, 0.112), "futro", n=2.2, seg=9, pier=6,
                          T=lambda V, N: 0.66 + 0.24 * N[:, 1]))
    c.para("Lapa", "Foot", *lapa)
    # ręce: rękaw z mankietem, ramię, przedramię, łapka z palcami i poduszkami
    x = 0.86
    yr = [1.535, 1.552, 1.600, 1.616, 1.72, 1.80, 1.845]
    rek = rura([(x, y, 0) for y in yr], [0.264, 0.287, 0.288, 0.272, 0.268, 0.246, 0.175],
               [0.264, 0.287, 0.288, 0.272, 0.268, 0.246, 0.175], "koszulka", n=8.0, seg=20, kap=(0.02, 0.03),
               T=lambda V, N: 0.60 + 0.16 * N[:, 1] + 0.10 * gl(V[:, 1], 1.62, 1.59) - 0.35 * gl(V[:, 1], 1.555, 1.53))
    c.para("Rekaw", "UpperArm", rek, rura([(x, 1.455, 0), (x, 1.60, 0)], [0.184, 0.184], None, "futro", n=2.3, seg=14,
                                          kap=(0.12, 0.1)))
    c.para("Przedramie", "LowerArm", rura([(x, y, 0) for y in (1.095, 1.16, 1.30, 1.405)], [0.190, 0.188, 0.182, 0.184],
                                          None, "futro", n=2.3, seg=14, kap=(0.12, 0.12)))
    dlon = [bryla((x, 0.895, 0), (0.205, 0.158, 0.205), "futro", n=2.7, seg=14, pier=8,
                  T=lambda V, N: 0.52 + 0.16 * N[:, 1] + 0.12 * gl(V[:, 2], 0, 0.2))]
    for dx, r in ((-0.118, 0.080), (0.0, 0.086), (0.118, 0.080)):
        dlon.append(bryla((x + dx, 0.800, 0.095), (r, 0.088, 0.108), "futro", n=2.2, seg=8, pier=6,
                          T=lambda V, N: 0.70 + 0.18 * N[:, 1]))
    dlon.append(bryla((x, 0.835, -0.188), (0.080, 0.050, 0.030), "ucho", n=2.2, seg=8, pier=4, T=0.55))
    for dx in (-0.105, 0.0, 0.105):
        dlon.append(bryla((x + dx, 0.925 - abs(dx) * 0.2, -0.190), (0.032, 0.034, 0.024), "ucho", seg=6, pier=4, T=0.6))
    c.para("Lapka", "Hand", *dlon)


# ------------------------------------------------------------------------------------------- włosy elfa
def _obwod(n=7.0, a=0.900, b=0.885, zc=-0.093, gest=4000):
    """Obrys włosów z góry: punkty co równy odcinek od środka czoła przez lewy bok (+X) i tył."""
    th = np.linspace(0, 2 * np.pi, gest)
    c, s = _se(th, n)
    P = np.column_stack([a * s, zc + b * c])
    d = np.diff(P, axis=0)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(d, axis=1))])
    k = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
    L = L + 0.20 * np.concatenate([[0], np.cumsum(np.abs(np.diff(k, prepend=k[0])))])     # gęściej na rogach głowy
    return P, L


def _brzeg_wlosow(x, z):
    """Dolny brzeg włosów: czoło w łuk od przedziałka, skroń odsłania bok twarzy, za uchem długie do talii."""
    x = abs(x)
    czolo = 3.345 - 0.36 * (x / 0.72) ** 2.6              # brzeg pod grubymi kosmykami, nie na czole
    bok = 2.80 - 0.72 * gl(z, 0.50, 0.12) - 0.62 * gl(z, -0.16, -0.48)
    tyl = 0.80 + 0.66 * (x / 0.92) ** 1.35
    y = bok + (czolo - bok) * gl(z, 0.62, 0.79) * gl(x, 0.90, 0.72)
    return y + (tyl - y) * gl(z, -0.36, -0.74)


def _czupryna(pasm=22, kol=4, ziarno=5):
    """Włosy zaczesane od przedziałka nad czołem na boki i do tyłu: siatka biegunowa z biegunem przy czole, każde
    pasmo to wypukły grzbiet, dół pasma kończy się szpicem."""
    rnd = np.random.default_rng(ziarno)
    P, L = _obwod()
    N = pasm * kol
    szer = 1 + 0.42 * rnd.uniform(-1, 1, pasm // 2)                         # szerokości pasm: różne, symetryczne L/P
    szer = np.concatenate([szer, szer[::-1]])
    gran = np.concatenate([[0], np.cumsum(szer)]) / szer.sum()
    q = np.array([gran[j // kol] + (gran[j // kol + 1] - gran[j // kol]) * (j % kol) / kol for j in range(N)]) * L[-1]
    B = np.column_stack([np.interp(q, L, P[:, i]) for i in range(2)])
    bieg = np.array([0.0, 0.46])
    y0, rc = 3.395, 0.20
    polowa = rnd.uniform(-1, 1, pasm)
    los = np.array([polowa[min(i, pasm - 1 - i)] for i in range(pasm)])     # pasma symetryczne L/P
    gora, rog, pion, wew = 4, 4, 9, 2
    wiersze = gora + rog + pion + wew
    V = np.zeros((wiersze, N, 3))
    for j in range(N):
        pas, fr = j // kol, (j % kol) / kol
        gr = abs(math.sin(math.pi * fr)) ** 0.75                            # 0 w rowku, 1 na grzbiecie
        d = B[j] - bieg
        Rj = np.linalg.norm(d)
        d = d / Rj
        nn = _n(np.array([abs(B[j][0] / 0.905) ** 5 * np.sign(B[j][0]) / 0.905,
                          abs((B[j][1] + 0.093) / 0.885) ** 5 * np.sign(B[j][1] + 0.093) / 0.885]))
        dol = _brzeg_wlosow(*B[j]) + (0.17 * (1 - gr) + 0.09 * los[pas]) * gl(B[j][1], 0.74, 0.55)
        r = min(rc, Rj * 0.75, max(0.035, y0 - dol - 0.01))                 # brzeg nad czołem: bez zakładki w dół
        tyl = gl(B[j][1], -0.35, -0.70)
        prz = []
        for i in range(gora):                                               # wierzch: od przedziałka do krawędzi
            s = (i / gora) ** 0.9 * (Rj - r)
            prz.append((bieg + d * s, y0, np.array([0, 1.0, 0]), 0.35 + 0.65 * i / gora))
        for i in range(rog):                                                # zaokrąglenie na bok głowy
            f = math.pi / 2 * i / (rog - 1)
            prz.append((bieg + d * (Rj - r + r * math.sin(f)), y0 - r + r * math.cos(f),
                        np.array([nn[0] * math.sin(f), math.cos(f), nn[1] * math.sin(f)]), 1.0))
        yk = y0 - r
        for i in range(1, pion + 1):                                        # w dół do końców pasm
            f = (i / pion) ** 0.92
            prz.append((B[j].copy(), yk + (dol - yk) * f, np.array([nn[0], 0, nn[1]]), 1.0 + 0.5 * f))
        for i, (xz, y, nor, amp) in enumerate(prz):
            p = np.array([xz[0], y, xz[1]])
            if i < gora + rog:                                              # kopuła, z rowkiem przedziałka
                kop = max(0.0, 1 - abs(p[0] / 0.925) ** 2.3) * max(0.0, 1 - abs((p[2] + 0.093) / 0.885) ** 2.3)
                p[1] += 0.205 * kop
                p[1] -= 0.045 * math.exp(-(p[0] / 0.045) ** 2) * gl(p[2], -0.35, 0.25)
            w = gl(p[1], 1.95, dol) * tyl if dol < 1.9 else 0.0             # opadające plecy: zwężenie i fala
            p[0] *= 1 - 0.34 * w ** 1.3
            p[0] += 0.035 * math.sin(p[1] * 4.2 + abs(B[j][0]) * 5) * np.sign(B[j][0]) * gl(abs(B[j][0]), 0.1, 0.4) * tyl * gl(p[1], 3.0, 2.0)
            p[2] -= 0.085 * math.sin(math.pi * min(1.0, w * 0.95)) * (1 - 0.35 * abs(p[0]))
            p[2] += 0.05 * w ** 3
            p[2] = min(p[2], p[2] + (-0.800 - p[2]) * float(gl(w, 0.0, 0.35)))  # za plecami, nie w barkach
            a_ = (0.075 + 0.030 * los[pas]) * amp * (gr - 0.45) * (1.0 if i > 0 else 0.0)
            if a_ > 0:                                                      # tył u góry: opaski i kapelusze leżą przy głowie
                a_ *= 1 - 0.85 * float(gl(p[1], 3.12, 3.30) * gl(p[2], -0.45, -0.75))
            if a_ > 0.052:                                                  # boki pod rondem kapelusza: niższe grzbiety
                a_ -= (a_ - 0.052) * float(gl(p[1], 2.45, 2.70))
            V[i, j] = p + nor * a_
        for k in range(wew):                                                # spód: pasmo ma grubość
            i = gora + rog + pion + k
            p = V[gora + rog + pion - 1 - 2 * k, j].copy()
            nor = np.array([nn[0], 0, nn[1]])
            V[i, j] = p - nor * (0.04 + 0.02 * k)
    grz = np.array([abs(math.sin(math.pi * (j % kol) / kol)) for j in range(N)])
    kontur = np.repeat(np.array([0.25] * gora + [0.55] * rog + [0.8] * pion + [0.0] * wew)[:, None], N, 1) * grz
    kontur = kontur * np.where((B[:, 1] > 0.55) & (np.abs(B[:, 0]) < 0.85), 0.0, 1.0)      # nad czołem leżą kosmyki
    # ostatni wiersz pionu ściągnięty ku środkowi pasma (szpic)
    i = gora + rog + pion - 1
    for j in range(N):
        pas = j // kol
        sr = pas * kol + kol // 2
        k = 0.45 * float(gl(B[j][1], 0.74, 0.55))
        V[i, j, [0, 2]] += (V[i, sr % N, [0, 2]] - V[i, j, [0, 2]]) * k
    c = Czesc(V.reshape(-1, 3), krata(wiersze, N, True), "wlosy", 0.5, obrys=kontur.reshape(-1))
    F = np.asarray(c.F)
    A = V.reshape(-1, 3)                                                    # kierunek ścian po wierzchu głowy
    f = np.cross(A[F[:, 1]] - A[F[:, 0]], A[F[:, 2]] - A[F[:, 0]])
    if f[(A[F[:, 0], 1] > 3.4)][:, 1].sum() < 0:
        c.F = F[:, ::-1]
    return c


def _warkocz(P, r, sx, sz, okres, norm, seg=5, na_okres=7, zwez=0.75):
    """Prawdziwy splot z trzech pasm wzdłuż krzywej P; norm = kierunek „do patrzącego”."""
    dl = np.linalg.norm(np.diff(np.asarray(P, float), axis=0), axis=1).sum()
    ile = max(8, int(round(dl / okres * na_okres)))
    norm = np.asarray(norm, float)
    norm = np.tile(norm, (len(P), 1)) if norm.ndim == 1 else norm
    Q, nx, ny, nz = gesto(P, ile, norm[:, 0], norm[:, 1], norm[:, 2])
    tt = _n(np.gradient(Q, axis=0))
    B = np.column_stack([nx, ny, nz])
    B = _n(B - (B * tt).sum(1, keepdims=True) * tt)
    A = np.cross(B, tt)
    t = np.linspace(0, 1, ile)
    sk = 1 - (1 - zwez) * t
    cz = []
    for k in range(3):
        f = 2 * np.pi * (t * dl / okres + k / 3.0)
        S = Q + A * (sx * sk * np.sin(f))[:, None] + B * (sz * sk * np.sin(2 * f))[:, None]
        cz.append(rura(S, r * sk, r * sk * 0.86, "wlosy", seg=seg, norm=B, kap=(0, 0), T=0.5))
    return cz


def _wlosy_elfa(c):
    cz = [_czupryna()]
    lok = []
    # trzy grube kosmyki od przedziałka: wzdłuż linii czoła, przez skroń i przed uchem w dół
    for P, N, a, b in (
        ([(-0.060, 3.372, 0.745), (0.18, 3.362, 0.800), (0.42, 3.285, 0.812), (0.65, 3.105, 0.802), (0.795, 2.830, 0.750),
          (0.872, 2.500, 0.700), (0.862, 2.220, 0.685), (0.778, 1.950, 0.685)],
         [(0, .6, .8), (.05, .45, .9), (.15, .35, .93), (.35, .2, .9), (.7, .05, .75), (.9, 0, .5), (.85, 0, .5), (.6, 0, .8)],
         [0.075, 0.098, 0.112, 0.116, 0.108, 0.092, 0.080, 0.050], [0.034, 0.036, 0.036, 0.034, 0.030, 0.030, 0.034, 0.030]),
        ([(-0.060, 3.500, 0.560), (0.24, 3.520, 0.625), (0.52, 3.478, 0.640), (0.770, 3.345, 0.600), (0.888, 3.060, 0.500),
          (0.906, 2.700, 0.390), (0.902, 2.360, 0.320), (0.888, 2.080, 0.300)],
         [(0, 1, .4), (.1, .95, .5), (.25, .9, .45), (.65, .7, .35), (.97, .2, .25), (1, 0, .15), (1, 0, .1), (1, 0, .1)],
         [0.075, 0.105, 0.125, 0.130, 0.122, 0.105, 0.080, 0.012], [0.034, 0.042, 0.046, 0.046, 0.040, 0.038, 0.034, 0.010]),
    ):
        lok.append(rura(P, a, b, "wlosy", seg=8, ile=13, norm=N, kap=(0.4, 0.3), T=0.5))
        lok[-1].obrys = 0.75 * gl(np.abs(lok[-1].V[:, 0]), 0.10, 0.30)
    for k in lok:
        cz += [k, k.lustro()]
    # dwa warkoczyki od skroni na tył głowy (rzut „BACK”)
    P = [(0.915, 2.900, -0.42), (0.925, 2.825, -0.72), (0.875, 2.740, -0.935), (0.700, 2.660, -1.020), (0.500, 2.570, -1.028),
         (0.330, 2.470, -1.020)]
    Nn = [(1, 0, 0), (1, 0, -.2), (.7, 0, -.7), (.2, 0, -1), (0, 0, -1), (0, 0, -1)]
    male = _warkocz(P, 0.040, 0.040, 0.020, 0.235, Nn, seg=4, na_okres=4)
    male.append(rura([(0.335, 2.475, -1.012), (0.27, 2.405, -1.018), (0.225, 2.310, -1.000)], [0.030, 0.042, 0.004],
                     [0.026, 0.030, 0.004], "wlosy", seg=6, ile=5, norm=(0, 0, -1), kap=(0.4, 0), T=0.5))
    male.append(bryla((0.330, 2.470, -1.014), (0.042, 0.042, 0.036), "spodenki", seg=8, pier=6, T=0.7))
    cz += male + [k.lustro() for k in male]
    c.dodaj("Wlosy", "Head", *cz)
    # warkocze na ramionach (tam, gdzie dziś): splot, zielona gumka, pędzelek
    P = [(0.772, 2.010, 0.690), (0.758, 1.800, 0.690), (0.742, 1.500, 0.680), (0.738, 1.200, 0.672), (0.738, 0.915, 0.668)]
    w = _warkocz(P, 0.060, 0.052, 0.026, 0.36, (0.25, 0, 1), seg=5, na_okres=6, zwez=0.72)
    w.append(rura([(0.738, 0.925, 0.668), (0.738, 0.868, 0.668)], [0.068, 0.068], None, "zielen", seg=10, kap=(0.35, 0.35),
                  T=0.5))
    for dx, dz, dl, r in ((0, 0.012, 0.225, 0.060), (0.05, -0.01, 0.17, 0.036), (-0.05, -0.01, 0.17, 0.036)):
        w.append(rura([(0.738 + dx * 0.3, 0.870, 0.668), (0.738 + dx, 0.870 - dl * 0.5, 0.670 + dz),
                       (0.738 + dx * 1.1, 0.870 - dl, 0.668 + dz)], [r * 0.7, r, 0.004], None, "wlosy", seg=7, ile=6,
                      kap=(0.3, 0), T=0.5))
    c.para("Warkocz {}", "Head", *w)


def _spirala(x, y, r, obr_, start, zn=1, w=0.013, ogon=None):
    th = np.linspace(0, 2 * np.pi * obr_, 18)
    rr = r * (0.16 + 0.84 * th / th[-1])
    P = [(x + zn * a * math.cos(start + t), y + a * math.sin(start + t)) for a, t in zip(rr, th)]
    if ogon:
        P += ogon
    sz = np.interp(np.linspace(0, 1, len(P)), [0, 0.2, 0.75, 1], [w * 0.9, w, w, w * 0.25])
    return kreska(P, sz, z_twarzy, 0.003, 0.007, "ornament", 0.42, ile=15)


def _twarz_elfa(c):
    cz = _nos_i_usta()
    oko = _oko(0.390, 2.680, 0.158, 0.205)
    prawe = [k.lustro() for k in _oko(0.390, 2.680, 0.158, 0.205, zn_blysk=-1)]
    brew = [kreska([(0.245, 2.965), (0.34, 3.000), (0.45, 3.002), (0.545, 2.965)], [0.014, 0.022, 0.020, 0.008], z_twarzy,
                   0.004, 0.018, "brew", 0.55, ile=11)]
    # znaki elfa: zawijas nad brwią i na policzku
    zn = [_spirala(0.205, 3.120, 0.050, 1.2, -0.4), _spirala(0.590, 2.395, 0.070, 1.3, 1.2, w=0.015)]
    # liść na czole: blaszka z jaśniejszym nerwem
    lis = [(0.0, 3.205), (0.045, 3.150), (0.070, 3.085), (0.060, 3.020), (0.018, 2.965), (-0.012, 2.925), (-0.030, 2.968),
           (-0.062, 3.020), (-0.066, 3.080), (-0.040, 3.145)]
    from scipy.interpolate import CubicSpline
    K = np.array(lis + [lis[0]])
    s = np.arange(len(K))
    K = CubicSpline(s, K)(np.linspace(0, len(lis), 22, endpoint=False))
    lisc = [platek(K, (0, 3.05), z_twarzy, 0.012, 0.020, "zielen", lambda x, y, r: 0.40 + 0.45 * gl(x, 0.05, -0.05)),
            kreska([(-0.008, 2.945), (0.010, 3.05), (0.002, 3.165)], [0.009, 0.007, 0.002], z_twarzy, 0.030, 0.006,
                   "zielen", 1.0, ile=7)]
    c.dodaj("Twarz", "Head", *cz, *oko, *prawe, *brew, *[k.lustro() for k in brew], *zn, *[k.lustro() for k in zn], *lisc)
    was = _wasy()
    c.dodaj("Wasy", "Head", *was, *[k.lustro() for k in was])


def _kita_elfa(c):
    """Puszysta kita: te same trzy odcinki na tych samych kościach co dziś, koniec odchylony od pleców (nie wchodzi we
    włosy), zielony czubek z postrzępionym brzegiem."""
    def T(V, N):
        return 0.52 + 0.22 * N[:, 1] - 0.10 * gl(V[:, 1], 0.4, 0.1)
    c.dodaj("Ogon u nasady", "LowerTorso", rura([(0.06, 0.74, -0.42), (0.085, 0.56, -0.53), (0.10, 0.40, -0.545),
                                                 (0.115, 0.30, -0.525)], [0.128, 0.135, 0.136, 0.134], None, "futro",
                                                seg=12, ile=7, kap=(0.5, 0.8), T=T))
    c.dodaj("Ogon nasada", "Tail", rura([(0.115, 0.30, -0.525), (0.32, 0.235, -0.715), (0.54, 0.222, -0.90),
                                         (0.74, 0.262, -1.055)], [0.130, 0.146, 0.168, 0.198], None, "futro", seg=14,
                                        ile=8, kap=(0.8, 0.8), T=T))
    P = [(0.74, 0.262, -1.055), (0.870, 0.420, -1.050), (0.935, 0.660, -1.010), (0.945, 0.930, -0.985),
         (0.950, 1.170, -1.020), (1.000, 1.370, -1.075), (1.095, 1.500, -1.130)]
    r = [0.190, 0.240, 0.268, 0.255, 0.198, 0.112, 0.012]
    kita = rura(P, r, None, "futro", seg=14, ile=12, kap=(0.8, 0.0), T=lambda V, N: 0.56 + 0.20 * N[:, 1])
    # zielona końcówka: płaszcz na tej samej krzywej z ząbkowanym początkiem
    Q, rr = gesto(P, 60, r)
    tt = _n(np.gradient(Q, axis=0))
    A = _n(np.array([1.0, 0, 0]) - (tt @ np.array([1.0, 0, 0]))[:, None] * tt)
    B = np.cross(tt, A)
    kol, wier = 24, 7
    V, tj = [], []
    for i in range(wier):
        for j in range(kol):
            zab = (0.5 + 0.5 * math.cos(2 * math.pi * j / 4.0)) * (0.75 + 0.25 * math.cos(j * 1.7))
            t0 = 0.655 - 0.125 * zab
            t = t0 + (1.0 - t0) * (i / (wier - 1)) ** 0.85
            f = t * 59
            i0 = min(58, int(f))
            u = f - i0
            q, ra = Q[i0] * (1 - u) + Q[i0 + 1] * u, rr[i0] * (1 - u) + rr[i0 + 1] * u
            AA, BB = A[i0], B[i0]
            th = 2 * math.pi * j / kol
            ra = ra + (0.002 if i == 0 else 0.022) * (1.0 if t < 0.97 else 0.2)
            V.append(q + AA * ra * math.cos(th) + BB * ra * math.sin(th))
            tj.append(0.34 + 0.46 * t0 * (i / (wier - 1)) + 0.10 * zab)
    ziel = Czesc(V, krata(wier, kol, True), "zielen", None)
    ziel.T = np.clip(np.array(tj) + 0.14 * normalne(ziel.V, ziel.F)[:, 1], 0, 1)
    c.dodaj("Kita", "TailTip", kita, ziel)


def zbuduj_elfa():
    c = Cialo()
    c.dodaj("Glowa", "Head", _czaszka())
    _twarz_elfa(c)
    _wlosy_elfa(c)
    _uszy_wysokie(c)
    _tulow(c)
    _kita_elfa(c)
    return c


BUDOWA = {"elf": zbuduj_elfa}


def siatki(rasa):
    """{klucz: {nazwa, kosc, V, F, T, kolor}} — nazwa jak w grze; kości lewa/prawa mają własne siatki."""
    wyn = {}
    for n, (kosc, V, F, T, K, O) in BUDOWA[rasa]().zlozone().items():
        wyn[n] = {"nazwa": n, "kosc": kosc, "V": V, "F": F, "T": T, "K": K, "O": O}
    return wyn


def _para_nazw(c_para=Cialo.para):
    """Nazwy bez „{}” (Lapa, Rekaw…) powtarzają się na obu kościach jak w dzisiejszym modelu — klucz dostaje stronę."""
    def para(self, nazwa, kosc, *cz):
        if "{}" not in nazwa:
            self.s.setdefault(nazwa + "|L", {"kosc": "Left" + kosc, "cz": []})["cz"] += list(cz)
            self.s.setdefault(nazwa + "|P", {"kosc": "Right" + kosc, "cz": []})["cz"] += [c.lustro() for c in cz]
        else:
            c_para(self, nazwa, kosc, *cz)
    return para


Cialo.para = _para_nazw()


# =========================================================================== kontrola: obwiednia i zbroje
def _probki(V, F, krok=0.05):
    from swiat.postacie import zbroje_gladkie as Z
    P, _ = Z._probki(V, F, krok)
    return np.vstack([V, P])


_STARY = {}


def stary(rasa):
    """Dzisiejszy kot rasy: (postać, bryły, macierze spoczynku)."""
    if rasa not in _STARY:
        from swiat.postacie import pula_wojownika_stroje as S
        p, b, _ = S.scena(rasa, [])
        _STARY[rasa] = (S, p, b, S.KM._fk(p, {}))
    return _STARY[rasa]


def _glowa(k):
    return "Head" if k in ("LeftEar", "RightEar") else k


def niezgodne(V, F):
    """Ile krawędzi ma po obu stronach ściany o przeciwnym kierunku (w Roblox jedna z nich byłaby dziurą)."""
    inv = np.unique(np.round(V, 5), axis=0, return_inverse=True)[1].ravel()
    G = inv[np.asarray(F, int)]
    G = G[(G[:, 0] != G[:, 1]) & (G[:, 1] != G[:, 2]) & (G[:, 0] != G[:, 2])]
    kr = {}
    for a, b in np.concatenate([G[:, [0, 1]], G[:, [1, 2]], G[:, [2, 0]]]).tolist():
        kr.setdefault((min(a, b), max(a, b)), []).append(a < b)
    return sum(1 for v in kr.values() if len(v) == 2 and v[0] == v[1])


def obwiednia(rasa, wypisz=True):
    """Najdalsze wysunięcie każdej nowej siatki poza dzisiejsze bryły tej samej kości (stud)."""
    S, p, bryly, W0 = stary(rasa)
    wyn = {}
    for kl, s in siatki(rasa).items():
        Q = _probki(s["V"], s["F"], 0.06)
        moje = [b for b in bryly if _glowa(b["kosc"]) == _glowa(s["kosc"])]
        g = np.max([S._glebokosc(b, S._lokalnie(W0, b["kosc"], Q)) for b in moje], axis=0)
        i = int(g.argmin())
        wyn[kl] = (round(float(max(0, -g.min())), 3), round(float((g < -0.02).mean()), 3), np.round(Q[i], 2).tolist(),
                   len(s["F"]))
    if wypisz:
        for k, (x, u, gdzie, tr) in wyn.items():
            print("%-18s poza obwiednią najdalej %.3f (powierzchni > 0,02: %4.1f%%) w %s | %d trójkątów" % (k, x, 100 * u, gdzie, tr))
        zle = {kl: n for kl, s in siatki(rasa).items() if (n := niezgodne(s["V"], s["F"]))}
        print("ściany w złą stronę:", zle or "0 krawędzi")
        print("razem trójkątów:", sum(v[3] for v in wyn.values()), "| siatek:", len(wyn), "| dzisiejszy kot: brył", len(bryly))
    return wyn


_PAMIEC = {}


def _raz(klucz, licz):
    """Wynik wspólny dla wszystkich zestawów, liczony raz na proces."""
    if klucz not in _PAMIEC:
        _PAMIEC[klucz] = licz()
    return _PAMIEC[klucz]


def _wystaje(rasa):
    """Punkty nowego ciała poza dzisiejszym: [(kość, nazwa, punkty, o ile)]."""
    S, _p, bryly, W0 = stary(rasa)
    wyn = []
    for kl, s in _raz(("siatki", rasa), lambda: siatki(rasa)).items():
        Q = _probki(s["V"], s["F"], 0.05)
        g = np.max([S._glebokosc(b, S._lokalnie(W0, b["kosc"], Q)) for b in bryly if _glowa(b["kosc"]) == _glowa(s["kosc"])],
                   axis=0)
        if (g < -0.004).any():
            wyn.append((s["kosc"], kl.split("|")[0], Q[g < -0.004], -g[g < -0.004]))
    return wyn


def _pozy(rasa, krok, klasa):
    """Pozy klipów ruchu i walki tej klasy: [(klip, klatka, {kość: (R, t)})]."""
    from swiat.postacie import bronie_gladkie as BG
    S, p, _b, _W0 = stary(rasa)
    klipy = [k for k in p.klipy if k.nazwa in S.KLIPY]
    klipy += [k for k in BG.aktor("kot_" + klasa).klipy if k.nazwa not in S.KLIPY and not k.nazwa.startswith("upadek")]
    return [(kl.nazwa, f, {k: (np.array(w[0], float), np.array(w[1], float))
                           for k, w in S.KM._fk(p, S.KM._poza_klatki(p, kl, f)).items()})
            for kl in klipy for f in range(0, kl.dlugosc + 1, krok)]


def _w_starym(S, W0, b, Q):
    """Punkt schowany w dzisiejszym klocku, z uwzględnieniem ścięcia krawędzi (klocki głowy, koszulki…)."""
    q = S._lokalnie(W0, b["kosc"], Q)
    m = S._glebokosc(b, q) > 0.004
    f = SCIECIE.get(b["n"], 0.05)
    if m.any() and b["n"] in SCIECIE:
        lo, hi = S._punkty(b).min(axis=0), S._punkty(b).max(axis=0)
        r = np.sort((hi - lo) / 2 - np.abs(q - (hi + lo) / 2), axis=1)       # odległości od ścian, rosnąco
        m &= r[:, 0] + r[:, 1] > f
    return m


SCIECIE = {"Glowa": 0.14, "Koszulka": 0.08, "Rekaw": 0.05, "Spodenki": 0.06, "Nogawka": 0.05, "Lydka": 0.05, "Lapa": 0.06,
           "Lapka": 0.08, "Ogon u nasady": 0.04}


def _widoczne(P, N, T3):
    """Które punkty P (z normalnymi N) widać z zewnątrz: co najmniej 3 z 26 kierunków wychodzą bez trafienia w T3."""
    k = 26
    i = np.arange(k) + 0.5
    y = 1 - 1.6 * i / k                                               # od góry do lekko z dołu
    r = np.sqrt(np.maximum(0, 1 - y * y))
    kier = np.stack([r * np.cos(i * 2.399963), y, r * np.sin(i * 2.399963)], axis=1).astype("float32")
    A, E1, E2 = (x.astype("float32") for x in (T3[:, 0], T3[:, 1] - T3[:, 0], T3[:, 2] - T3[:, 0]))
    wyn = np.zeros(len(P), int)
    for d in kier:
        h = np.cross(d, E2)
        a = np.einsum("ij,ij->i", E1, h)
        dobre = np.abs(a) > 1e-9
        f = np.where(dobre, 1 / np.where(dobre, a, 1), 0)
        for j, (p, n) in enumerate(zip(P.astype("float32"), N)):
            if n @ d <= 0.05:                                         # ściana odwrócona od patrzącego
                continue
            s = p + d * 0.012 - A
            u = f * np.einsum("ij,ij->i", s, h)
            q = np.cross(s, E1)
            v = f * (q @ d)
            t = f * np.einsum("ij,ij->i", E2, q)
            if not (dobre & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0.004)).any():
                wyn[j] += 1
    return wyn >= 3


def _zbroja(arg):
    """Jedna zbroja na nowym i dzisiejszym kocie. Przebicie = punkt nowego ciała poza zbroją, choć najbliższy punkt
    dzisiejszego ciała jest pod nią. Ruch = części innych kości w zbroi w klipach, nowy kot minus dzisiejszy."""
    rasa, zid, krok = arg
    from scipy.spatial import cKDTree
    from swiat.postacie import zbroje_gladkie as Z
    S, p, bryly, W0 = stary(rasa)
    z = Z.opis_zestawu(zid)
    prz = [Z._uzupelnij(q) for q in z["przedmioty"]]
    pw = [x for q in prz for x in Z.powloki(q)]
    ukrywa = [w for q in prz for w in (q.get("ukrywa") or ())]
    uszy = any(q.get("uszy") for q in prz)
    zakryte = {k for q in prz for k in (q.get("zakrywa") or ())}
    sr = {k: np.array(v, float) for k, v in Z.srodki().items()}

    def widoczna(kosc, nazwa):
        return not ((kosc == "Head" and S._wzorzec(nazwa, ukrywa)) or (uszy and kosc in ("LeftEar", "RightEar")) or kosc in zakryte)
    stare = [(b["kosc"], b["n"], S._swiat(W0, b["kosc"], S._punkty(b, 0.06))) for b in bryly if widoczna(b["kosc"], b["n"])]
    moje_siatki = _raz(("siatki", rasa), lambda: siatki(rasa))
    nowe = [w for w in _raz(("wystaje", rasa), lambda: _wystaje(rasa)) if widoczna(w[0], w[1])]
    przebicia = []
    for O in pw:
        A = [Q for k, n, Q in stare if _glowa(k) == O.kosc]
        if not A:
            continue
        A = np.vstack(A)
        gA = O.glebokosc(A - sr[O.kosc])
        drz = cKDTree(A)
        for k, n, Q, poza in nowe:
            if _glowa(k) != O.kosc:
                continue
            gQ = O.glebokosc(Q - sr[O.kosc])
            odl, i = drz.query(Q)
            m = (gA[i] > 0.01) & (gQ < -0.005) & (gQ > -0.25)
            if m.any():
                x = float(np.minimum(np.minimum(-gQ[m], odl[m]), poza[m]).max())
                if x > 0.02:
                    przebicia.append((O.nazwa, n, round(x, 3), np.round(Q[m][0], 2).tolist()))

    odslania, T3 = [], None
    bryly_n = {}
    for kl, s in moje_siatki.items():
        if widoczna(s["kosc"], kl.split("|")[0]) and s["kosc"] in sr and s["kosc"] not in ("LeftEar", "RightEar") and kl not in ("Twarz", "Wasy"):
            bryly_n.setdefault(s["kosc"], []).append(Z.Powloka(kl, s["kosc"], s["V"] - sr[s["kosc"]], s["F"]))
    for O in pw:
        k = O.kosc
        moje = [b for b in bryly if b["kosc"] == k and widoczna(k, b["n"])
                and np.ptp(S._punkty(b), axis=0).min() > 0.09]
        if not moje or k not in bryly_n:
            continue
        for _drz, P, N, _lo, _hi, _T in O.bryly:
            Q = P + sr[k]
            i = np.nonzero(np.any([_w_starym(S, W0, b, Q) for b in moje], axis=0))[0]                       # dziś w ciele
            if not len(i):
                continue
            g = np.max([B.glebokosc(P[i]) for B in bryly_n[k]], axis=0)
            i, g = i[g < -0.012], g[g < -0.012]
            if not len(i):
                continue
            i, g = i[::1 + len(i) // 60], g[::1 + len(i) // 60]
            if T3 is None:
                T3 = np.concatenate([x[5] + sr[X.kosc] for X in pw for x in X.bryly]
                                    + [s["V"][s["F"]] for kl, s in moje_siatki.items() if widoczna(s["kosc"], kl.split("|")[0])])
            w = _widoczne(Q[i], N[i], T3)
            if w.any():
                naj = np.nonzero(w)[0][g[w].argmin()]
                odslania.append((O.nazwa, k, round(float(-g[naj]), 3), int(w.sum()), np.round(Q[i][naj], 2).tolist()))

    def ruch(zbior):
        naj = {}
        for klip, f, WW in _raz(("pozy", rasa, krok, z["klasa"]), lambda: _pozy(rasa, krok, z["klasa"])):
            for k, n, Q0 in zbior:
                R0, t0 = np.array(W0[k][0], float), np.array(W0[k][1], float)
                R, t = WW[k]
                Q = (Q0 - t0) @ R0 @ R.T + t
                for O in pw:
                    if _glowa(k) == O.kosc:
                        continue
                    Ro, to = WW[O.kosc]
                    c = Ro @ (sr[O.kosc] - np.array(W0[O.kosc][1], float)) + to
                    q = (Q - c) @ Ro
                    q = q[np.linalg.norm(q, axis=1) < O.promien + 0.02]
                    if not len(q):
                        continue
                    x = float(O.glebokosc(q, potwierdz=True).max())
                    kk = (O.nazwa, k)
                    if x > naj.get(kk, (0, ""))[0]:
                        naj[kk] = (x, "%s:%d" % (klip, f))
        return naj
    rs, rn = ruch([(k, n, Q[::2]) for k, n, Q in stare]), ruch([(k, n, Q) for k, n, Q, _p in nowe])
    gorzej = sorted(((round(v[0] - rs.get(k, (0,))[0], 3), k[0], k[1], v[1]) for k, v in rn.items()), reverse=True)
    return zid, przebicia, [g for g in gorzej if g[0] > 0.03], len(pw), odslania


def _chwyt(wpis):
    """Chwyt broni w łapie: z katalogu gry, a gdy go tam nie ma, z danych broni (bronie Maga i Zwiadowcy)."""
    from swiat.postacie import bronie_gladkie as BG
    if wpis.get("kot"):
        return wpis["kot"]
    zacz, pos, ob = BG.kot_z_bronia(wpis["id"])[4]
    return {"zaczep": zacz, "pos": pos, "rot": ob}


def _bron(arg):
    """Broń albo tarcza z katalogu gry w łapie: najmniejszy odstęp od miejsc nowego ciała wystających poza dzisiejsze
    i od dzisiejszego ciała, w klipach walki tej klasy (łapa i przedramię, które trzymają, pominięte)."""
    rasa, wpis, glb, krok = arg
    from scipy.spatial import cKDTree
    from swiat.postacie import bron_w_zbroi as BZ, bronie_gladkie as BG, bronie_gladkie_tarcze as TT
    from swiat.postacie.biblioteka.postac import macierz_obrotu
    S, p, bryly, W0 = stary(rasa)
    kot = _chwyt(wpis)
    klasa = wpis["klasa"] if wpis["klasa"] in ("mag", "zwiadowca") else "wojownik"
    rodz = wpis.get("rodzaj") if wpis.get("rodzaj") not in (None, "tarcza") else {"wojownik": "miecz", "zwiadowca": "luk", "mag": "kostur"}[klasa]
    nazwy = BZ.klipy_walki(klasa, rodz)
    aktor = BG.aktor("kot_mag" if klasa == "mag" else "kot_" + klasa)
    kosc, R, t = p._ramka_zaczepu(kot["zaczep"])
    B = TT.powierzchnia_glb(glb)[:3000] @ np.array(macierz_obrotu(*kot["rot"]), float).T + np.array(kot["pos"], float)
    B = B @ np.array(R, float).T + np.array(t, float)
    trzyma = (kosc, kosc.replace("Hand", "LowerArm"))

    def na(W, k, Q):
        R0, t0, R1, t1 = (np.array(x, float) for x in (W0[k][0], W0[k][1], W[k][0], W[k][1]))
        return (Q - t0) @ R0 @ R1.T + t1
    st = [(b["kosc"], S._swiat(W0, b["kosc"], S._punkty(b, 0.06))) for b in bryly if b["kosc"] not in trzyma]
    no = []
    for s in siatki(rasa).values():
        if s["kosc"] in trzyma:
            continue
        Q = _probki(s["V"], s["F"], 0.05)
        g = np.max([S._glebokosc(b, S._lokalnie(W0, b["kosc"], Q)) for b in bryly if _glowa(b["kosc"]) == _glowa(s["kosc"])], axis=0)
        if (g < -0.004).any():
            no.append((s["kosc"], Q[g < -0.004]))
    # broń jest sztywna: jedno drzewo w spoczynku, a punkty ciała przenoszone do ramki łapy (odległości te same)
    drz, DAL = cKDTree(B), 0.5
    kn, ks = ([(k, np.concatenate([q for j, q in L if j == k])) for k in sorted({j for j, _q in L})] for L in (no, st))

    def odstep(W, L):
        R0, t0, R1, t1 = (np.array(x, float) for x in (W0[kosc][0], W0[kosc][1], W[kosc][0], W[kosc][1]))
        Q = np.concatenate([na(W, k, q) for k, q in L])
        return min(DAL, float(drz.query((Q - t1) @ R1 @ R0.T + t0, distance_upper_bound=DAL)[0].min()))
    naj, bliski = (9.0, 9.0, ""), None
    for kl in aktor.klipy:
        if kl.nazwa not in nazwy:
            continue
        for f in range(0, kl.dlugosc + 1, krok):
            W = S.KM._fk(p, S.KM._poza_klatki(p, kl, f))
            dn, ds = odstep(W, kn), odstep(W, ks)
            w = (dn, ds, "%s:%d" % (kl.nazwa, f))
            if dn - ds < naj[0] - naj[1] or naj[0] == 9.0:
                naj = w
            if dn < 0.03 and (bliski is None or dn - ds < bliski[0] - bliski[1]):
                bliski = w                                # klatka z dotknięciem ma pierwszeństwo przed samą różnicą
    naj = bliski or naj
    return wpis["id"], round(naj[0], 3), round(naj[1], 3), naj[2]


def bronie(rasa, krok=3):
    from concurrent.futures import ProcessPoolExecutor
    from swiat.postacie import bronie_gladkie as BG
    with open(os.path.join(TU, "bronie_klas_sklep.json"), encoding="utf-8") as f:
        kat = next(v for v in json.load(f).values() if isinstance(v, list))
    zad = [(rasa, w, os.path.join(BG.WYNIK, w["id"] + ".glb"), krok) for w in kat
           if os.path.exists(os.path.join(BG.WYNIK, w["id"] + ".glb"))]
    with ProcessPoolExecutor(max_workers=PROCESY) as ex:
        wyn = list(ex.map(_bron, zad))
    gorsze = [w for w in wyn if w[1] < 0.03 and w[1] < w[2] - 0.01]
    for w in wyn:
        print("%-28s najbliżej nowych miejsc %.3f, dzisiejsze ciało w tej klatce %.3f (%s)%s" % (w + ("  GORZEJ" if w in gorsze else "",)))
    print("broni i tarcz: %d, gorzej niż dziś: %d" % (len(wyn), len(gorsze)))
    os.makedirs(WYNIK, exist_ok=True)
    with open(os.path.join(WYNIK, rasa + "_bronie.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({w[0]: {"nowe": w[1], "dzis": w[2], "klatka": w[3], "gorzej": w in gorsze} for w in wyn}, f, ensure_ascii=False, indent=1)
    return wyn


def dostepne():
    from swiat.postacie import zbroje_gladkie as Z
    Z._dolacz()
    wyn = []
    for zid in Z.ZESTAWY:
        ids = [q["id"] for q in Z.opis_zestawu(zid)["przedmioty"]]
        if all(os.path.exists(os.path.join(Z.WYNIK, i + r)) for i in ids for r in (".glb", "_siatki.json")):
            wyn.append(zid)
    return wyn


def zbroje(rasa, wybor=(), krok=5):
    from concurrent.futures import ProcessPoolExecutor
    zest = list(wybor) or dostepne()
    with ProcessPoolExecutor(max_workers=PROCESY) as ex:
        wyn = list(ex.map(_zbroja, [(rasa, z, krok) for z in zest]))
    for zid, pb, ru, n, od in wyn:
        print("%-28s przebicia: %s | odsłania wnętrze: %s | ruch gorszy niż dziś: %s" % (zid, pb or "0", od or "0", ru[:3] or "0"))
    czyste = sum(1 for w in wyn if not w[1] and not w[2] and not w[4])
    print("zestawów: %d, bez pogorszenia: %d, części zbroi: %d" % (len(wyn), czyste, sum(w[3] for w in wyn)))
    os.makedirs(WYNIK, exist_ok=True)
    if not wybor:
        with open(os.path.join(WYNIK, rasa + "_zbroje.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump({w[0]: {"przebicia": w[1], "ruch": w[2], "odslania": w[4]} for w in wyn}, f, ensure_ascii=False, indent=1)
    return wyn


# =========================================================================== tekstura i rendery
def tekstura(rasa, sciezka, K=32, WYS=512):
    """Kolumna K px = kolor, od dołu (0 = cień) do góry (1 = światło). Zwraca {kolor: u środka kolumny}."""
    from PIL import Image
    kol = RASY[rasa]["kolory"]
    a = np.zeros((WYS, WYS, 3))
    u = {}
    for i, (n, h) in enumerate(kol.items()):
        c = np.array([[int(x[j:j + 2], 16) for j in (0, 2, 4)] for x in h], float)
        v = np.clip((np.arange(WYS) + 0.5) / WYS, 0, 1)
        g = np.stack([np.interp(v, [0.0, 0.36, 0.66, 1.0], c[:, k]) for k in range(3)], axis=1)
        a[:, i * K:(i + 1) * K] = g[::-1][:, None]
        u[n] = (i + 0.5) * K / WYS
    os.makedirs(os.path.dirname(sciezka), exist_ok=True)
    Image.fromarray(a.round().astype("uint8")).save(sciezka)
    return u


KADRY = {"przod": (0.0, 0.06, 1.0), "bok": (1.0, 0.06, 0.0), "tyl": (0.0, 0.10, -1.0), "34": (0.62, 0.16, 1.0),
         "34p": (-0.62, 0.16, 1.0), "tyl34": (-0.7, 0.24, -1.0), "twarz": (0.30, 0.05, 1.0)}
# zbroje do makiety: lekka z kapturem (Zwiadowca), ciężka z hełmem (Wojownik), Giermek z mieczem i tarczą w łapach
PRZYMIARKA = (("las_zwiad4", ("34", "tyl34")), ("legenda_pancernik", ("34", "tyl34")), ("las_woj5", ("34", "cios")))
STARE_W_ZBROI = False                                     # True: także dzisiejszy kot w tych zbrojach (do porównania)
W_LAPACH = {"las_woj5": ("kot_rycerz_giermek_miecz", "tarcza_giermka")}
# film z animacjami: (podpis, klip, kierunek kamery, broń w łapach); atak_miecz = klip `atak` Kota-Wojownika
FILM = (("Stoi", "idle", "34", ()), ("Idzie", "chod", "34", ()), ("Biegnie", "bieg", "34", ()), ("Skacze", "skok", "34", ()),
        ("Cieszy się", "wiwat", "34", ()), ("Robi unik", "unik", "34", ()),
        ("Cios mieczem", "atak_miecz", "34p", ("kot_rycerz_giermek_miecz", "tarcza_giermka")),
        ("Rzuca kulę ognia", "kula_ognia", "34p", ("mag_kostur_ucznia",)))


def _lapy(p, bronie):
    """Broń i tarcza zestawu w chwycie z katalogu gry (ramka jak w kot_w_komplecie.rendery)."""
    from swiat.postacie import bronie_gladkie as BG
    from swiat.postacie.biblioteka.postac import macierz_obrotu, mnoz, razy_wektor
    with open(os.path.join(TU, "bronie_klas_sklep.json"), encoding="utf-8") as f:
        kat = {w["id"]: w for v in json.load(f).values() if isinstance(v, list) for w in v}
    lapy = []
    for i in bronie:
        k = _chwyt(kat[i])
        kosc, R, t = p._ramka_zaczepu(k["zaczep"])
        v = razy_wektor(R, k["pos"])
        lapy.append({"glb": os.path.join(BG.WYNIK, i + ".glb"), "kosc": kosc, "t0": [t[j] + v[j] for j in range(3)],
                     "R0": [list(r) for r in mnoz(R, macierz_obrotu(*k["rot"]))]})
    return lapy


def _pakiet(rasa, tmp, zbroja=None, nowy=False):
    from swiat.postacie import pula_wojownika_stroje as S
    from swiat.postacie.biblioteka.postac import pakiet, zapisz_json
    if nowy:
        p = copy.deepcopy(S.cialo_rasy(rasa))
        p.id = "kot_v3_" + rasa
        p.czesci = [dict(next(c for c in p.czesci if c["n"] == "Glowa"), s=(0.2, 0.2, 0.2), f=0.0)]
        p._bryly = p._pkt = None
        from swiat.postacie import bronie_gladkie as BG
        woj = {k.nazwa: copy.deepcopy(k) for k in BG.aktor("kot_wojownik").klipy}
        woj["atak"].nazwa = "atak_miecz"                    # „atak” kota rasy to cios Maga
        p.klipy = list(p.klipy) + [woj["idle_miecz"], woj["atak"]]
    else:
        wpisy = [{"uszy": q.get("uszy"), "ukrywa": q.get("ukrywa"), "zakrywa": q.get("zakrywa"), "bryly": []}
                 for q in (zbroja["przedmioty"] if zbroja else ())]
        p = S.postac_w_stroju(rasa, wpisy, "kot_v2_%s_%s" % (rasa, zbroja["id"] if zbroja else "goly"), "Kot")
    plik = os.path.join(tmp, p.id + ".json")
    zapisz_json(pakiet([p]), plik)
    return p, plik


def _dane_ciala(rasa):
    """Tekstura i siatki nowego ciała dla Blendera: (katalog roboczy, png, json)."""
    tmp = tempfile.mkdtemp(prefix="kv3_")
    png = os.path.join(CACHE, rasa + "_kolor.png")
    u = tekstura(rasa, png)
    dane = {kl: {"kosc": s["kosc"], "V": s["V"].round(5).tolist(), "F": s["F"].tolist(), "T": s["T"].round(4).tolist(),
                 "U": [u[k] for k in s["K"]], "O": s["O"]} for kl, s in siatki(rasa).items()}
    cialo = os.path.join(tmp, "cialo.json")
    with open(cialo, "w", encoding="utf-8") as f:
        json.dump(dane, f)
    return tmp, png, cialo


def _blender(opis, tmp):
    from swiat.postacie import bronie_gladkie as BG
    stary_skrypt, BG.SKRYPT_BLENDERA = BG.SKRYPT_BLENDERA, SKRYPT
    try:
        BG.blender(opis, tmp)
    finally:
        BG.SKRYPT_BLENDERA = stary_skrypt


def _najnizej(rasa, p, klip):
    """Najniższy punkt ciała w klipie: podłoga filmu (w biegu i skoku kota unosi dopiero gra); skok jest w powietrzu."""
    S, _p, _b, W0 = stary(rasa)
    k = next(x for x in p.klipy if x.nazwa == klip)
    y = 0.0
    for f in range(0, k.dlugosc + 1):
        W = S.KM._fk(p, S.KM._poza_klatki(p, k, f))
        for s in _raz(("siatki", rasa), lambda: siatki(rasa)).values():
            (R0, t0), (R1, t1) = ((np.array(X[s["kosc"]][0], float), np.array(X[s["kosc"]][1], float)) for X in (W0, W))
            y = min(y, float(((s["V"] - t0) @ R0 @ R1.T + t1)[:, 1].min()))
    return y - (0.55 if klip == "skok" else 0.0)


def film(rasa, rozmiar=400, sekundy=8, fps=30):
    """wynik/koty_ras_v3/<rasa>_animacje.mp4: klipy z listy FILM obok siebie, 4 w rzędzie."""
    import subprocess
    import shutil
    from PIL import Image, ImageDraw
    from swiat.postacie import koty_ras_v3_plansza as PL
    os.makedirs(CACHE, exist_ok=True)
    tmp, png, cialo = _dane_ciala(rasa)
    p, pak = _pakiet(rasa, tmp, nowy=True)
    dl = {k.nazwa: (k.dlugosc, k.petla) for k in p.klipy}
    koty = []
    for i, (_op, klip, kadr, bron) in enumerate(FILM):
        kat = os.path.join(tmp, "film%d" % i)
        os.makedirs(kat)
        koty.append({"nowy": True, "tmp": tmp, "klip": klip, "klatka": 0, "kierunek": KADRY[kadr], "rozmiar": rozmiar,
                     "wyj": kat, "zbroje": [], "plik_pakietu": pak, "id_modelu": p.id, "przedmioty": _lapy(p, bron),
                     "probki": 12, "margines": 1.2, "podloga": _najnizej(rasa, p, klip), "klatki": dl[klip][0] + (0 if dl[klip][1] else 1)})
    _blender({"wyj": CACHE, "tmp": tmp, "cialo": cialo, "tekstura": png, "koty": koty,
              "glb": os.path.join(CACHE, rasa + ".glb")}, tmp)
    czc, pas = PL._czc(24, True), 40
    kaf = []
    for k, (op, klip, _kd, _b) in zip(koty, FILM):
        kl = []
        for j in range(k["klatki"]):
            im = Image.new("RGB", (rozmiar, rozmiar + pas), PL.TLO)
            im.paste(Image.open(os.path.join(k["wyj"], "k_%04d.jpg" % j)), (0, 0))
            ImageDraw.Draw(im).text((10, rozmiar + 3), op, font=czc, fill=PL.TUSZ)
            kl.append(im)
        kaf.append(kl if dl[klip][1] else kl + [kl[-1]] * 14)   # klip jednorazowy: chwila przerwy przed powtórką
    wyj = os.path.join(WYNIK, rasa + "_animacje.mp4")
    os.makedirs(WYNIK, exist_ok=True)
    ff = subprocess.Popen([shutil.which("ffmpeg") or "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", "%dx%d" % (4 * rozmiar, 2 * (rozmiar + pas)), "-r", str(fps), "-i", "-", "-c:v", "libx264",
                           "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", wyj], stdin=subprocess.PIPE)
    for t in range(sekundy * fps):
        kadr = Image.new("RGB", (4 * rozmiar, 2 * (rozmiar + pas)))
        for i, kl in enumerate(kaf):
            kadr.paste(kl[t % len(kl)], (i % 4 * rozmiar, i // 4 * (rozmiar + pas)))
        ff.stdin.write(kadr.tobytes())
    ff.stdin.close()
    if ff.wait():
        raise SystemExit("ffmpeg: błąd")
    print(wyj, "| klatki klipów:", [(k["klip"], k["klatki"]) for k in koty])


def rendery(rasa, tylko=(), szybko=False):
    from swiat.postacie import zbroje_gladkie as Z
    os.makedirs(CACHE, exist_ok=True)
    tmp, png, cialo = _dane_ciala(rasa)
    pn, pakn = _pakiet(rasa, tmp, nowy=True)
    ps, paks = _pakiet(rasa, tmp)
    koty = []

    def kot(nazwa, nowy, kadr, zid=None, klip="idle", klatka=0, rozmiar=820, blisko=False):
        if tylko and nazwa not in tylko:
            return
        k = {"nowy": nowy, "tmp": tmp, "klip": klip, "klatka": klatka, "kierunek": KADRY[kadr], "rozmiar": rozmiar,
             "wyj": os.path.join(CACHE, "%s_%s.png" % (rasa, nazwa)), "zbroje": [], "blisko": blisko}
        z = Z.opis_zestawu(zid) if zid else None
        if z:
            prz = [Z._uzupelnij(q) for q in z["przedmioty"]]
            k["zbroje"] = [{"glb": os.path.join(Z.WYNIK, q["id"] + ".glb"), "siatki": q["siatki"]} for q in prz]
            k["ukrywa"] = [w for q in prz for w in (q.get("ukrywa") or ())]
            k["zakrywa"] = sorted({w for q in prz for w in (q.get("zakrywa") or ())})
            k["uszy"] = next((q["uszy"] for q in prz if q.get("uszy")), None)
        if nowy:
            k["plik_pakietu"], k["id_modelu"] = pakn, pn.id
        else:
            p, pak = _pakiet(rasa, tmp, z) if z else (ps, paks)
            k["plik_pakietu"], k["id_modelu"] = pak, p.id
        koty.append(k)
    for kadr in ("przod", "bok", "tyl", "34"):
        kot("nowy_" + kadr, True, kadr)
        kot("stary_" + kadr, False, kadr)
    kot("nowy_twarz", True, "twarz", blisko=True)
    for zid, ujecia in PRZYMIARKA:
        for uj in ujecia:
            bron = zid in W_LAPACH
            kl = ("atak_miecz", 11) if uj == "cios" else ("idle_miecz" if bron else "idle", 0)
            if STARE_W_ZBROI:
                kot("sz_%s_%s" % (zid, uj), False, "34p" if uj == "cios" else uj, zid, *kl)
            kot("zb_%s_%s" % (zid, uj), True, "34p" if uj == "cios" else uj, zid, *kl)
            if koty and bron and koty[-1]["wyj"].endswith("%s_%s.png" % (zid, uj)):
                koty[-1]["przedmioty"] = _lapy(pn, W_LAPACH[zid])
    if szybko:
        for k in koty:
            k["rozmiar"], k["probki"] = 560, 12
    _blender({"wyj": CACHE, "tmp": tmp, "cialo": cialo, "tekstura": png, "koty": koty,
              "glb": os.path.join(CACHE, rasa + ".glb")}, tmp)
    return [k["wyj"] for k in koty]


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return
    kom, rasa, reszta = argv[0], argv[1], argv[2:]
    if kom == "obwiednia":
        obwiednia(rasa)
    elif kom == "zbroje":
        zbroje(rasa, reszta)
    elif kom == "bronie":
        bronie(rasa)
    elif kom == "rendery":
        t = [r.split("=", 1)[1] for r in reszta if r.startswith("--tylko=")]
        for x in rendery(rasa, tuple(t[0].split(",")) if t else (), "--szybko" in reszta):
            print(x)
    elif kom == "film":
        film(rasa)
    elif kom == "plansza":
        from swiat.postacie import koty_ras_v3_plansza as PL
        PL.plansza(rasa)


if __name__ == "__main__":
    main(sys.argv[1:])
