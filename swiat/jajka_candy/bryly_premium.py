# -*- coding: utf-8 -*-
"""Gładkie bryły petów i jajka PREMIUM (Starcandy Egg) — same numpy/scipy/skimage, bez Blendera. PROPOZYCJA
(Paweł 24.12.2026: modele 3D według arkusza 48i).

Czym różni się od petów krain (listy kul i walców w swiat/postacie/pety_*_candy.py): każda kość ma JEDNĄ gładką siatkę
z pola odległości (miękkie łączenie brył), a cały pet jedną teksturę 1024 × 1024 malowaną z tych samych brył: paski,
rumieńce, oczy, cień w zagłębieniach. Kości, układ i klipy zostają takie same jak u petów krain (Postac, przód +Z,
lewa strona peta +X, y = 0 na ziemi, 1 jednostka = 1 stud).

Droga jednego modelu (pilnuje jej plansza_premium.py):
  1. siatki_wstepne()  pole odległości → gęsta siatka (marching cubes) i zapis .npz
  2. Blender           upraszczanie do budżetu trójkątów i rozłożenie UV (pety_premium_blender.py -- siatki)
  3. dokoncz()         wierzchołki wracają na powierzchnię, normalne z pola, cień, tekstura .png i .npz
  4. Blender           kości, klipy, eksport, rendery (pety_premium_blender.py -- model)
"""
import math
import os

for _w in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_w, "2")            # obok pracuje Studio i Blender: mało pamięci

import numpy as np

PACZKA = 120000


# =========================================================================== drobne
def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255.0


def jedn(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def gl(a, b, x):
    """Łagodny próg 0 → 1 między a i b (a > b: odwrócony)."""
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def mies(a, b, t):
    return a + (b - a) * np.asarray(t)[..., None]


def smin(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.minimum(a, b) - h * h * h * k / 6.0


def smax(a, b, k):
    return -smin(-a, -b, k)


def obr(rx=0.0, ry=0.0, rz=0.0):
    """Macierz obrotu Ry · Rx · Rz (stopnie), jak CFrame.fromOrientation."""
    x, y, z = (math.radians(a) for a in (rx, ry, rz))
    X = np.array([[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]])
    Y = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    Z = np.array([[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1]])
    return Y @ X @ Z


def uklad(z, gora=(0, 1, 0)):
    """Macierz, której kolumna Z = kierunek z (np. normalna naklejki), Y możliwie w górę."""
    z = jedn(z)
    g = np.asarray(gora, float)
    if abs(np.dot(z, jedn(g))) > 0.995:
        g = np.array([0.0, 0.0, -1.0])
    x = jedn(np.cross(g, z))
    return np.stack([x, np.cross(z, x), z], 1)


# =========================================================================== pola odległości (ujemne = w środku)
class Pole:
    def __init__(self, f, lo, hi):
        self.f, self.lo, self.hi = f, np.asarray(lo, float), np.asarray(hi, float)

    def __call__(self, P):
        return self.f(P)

    def lustro(self):
        """Odbicie w płaszczyźnie x = 0."""
        z = np.array([-1.0, 1, 1])
        return Pole(lambda P: self.f(P * z), (-self.hi[0], self.lo[1], self.lo[2]), (-self.lo[0], self.hi[1], self.hi[2]))


def elipsoida(c, r, R=None):
    c = np.asarray(c, float)
    r = np.asarray(r if np.ndim(r) else (r, r, r), float)
    R = np.eye(3) if R is None else R

    def f(P):
        q = (P - c) @ R
        k0 = np.linalg.norm(q / r, axis=1)
        k1 = np.linalg.norm(q / (r * r), axis=1)
        return np.where(k1 < 1e-9, -r.min(), k0 * (k0 - 1.0) / np.maximum(k1, 1e-9))
    z = np.sqrt(((R * r) ** 2).sum(1))
    return Pole(f, c - z, c + z)


kula = elipsoida


def kapsula(a, b, ra, rb=None):
    a, b = np.asarray(a, float), np.asarray(b, float)
    rb = ra if rb is None else rb
    d = b - a
    dd = float(d @ d)

    def f(P):
        t = np.clip((P - a) @ d / dd, 0, 1)
        return np.linalg.norm(P - a - t[:, None] * d, axis=1) - (ra + (rb - ra) * t)
    m = max(ra, rb)
    return Pole(f, np.minimum(a, b) - m, np.maximum(a, b) + m)


def blok(c, s, r=0.03, R=None):
    """Prostopadłościan o pełnych bokach s z zaokrągleniem r."""
    c, h = np.asarray(c, float), np.asarray(s, float) / 2 - r
    R = np.eye(3) if R is None else R

    def f(P):
        q = np.abs((P - c) @ R) - h
        return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r
    z = np.abs(R) @ (h + r)
    return Pole(f, c - z, c + z)


def walec(c, r, wys, faza=0.03, R=None):
    """Walec wzdłuż lokalnej osi Y (pełna wysokość wys), zaokrąglone krawędzie."""
    c = np.asarray(c, float)
    R = np.eye(3) if R is None else R

    def f(P):
        q = (P - c) @ R
        d = np.stack([np.hypot(q[:, 0], q[:, 2]) - r + faza, np.abs(q[:, 1]) - wys / 2 + faza], 1)
        return np.linalg.norm(np.maximum(d, 0), axis=1) + np.minimum(d.max(1), 0) - faza
    z = np.abs(R) @ np.array([r, wys / 2, r])
    return Pole(f, c - z, c + z)


def torus(c, R0, r, R=None, sk=(1.0, 1.0)):
    """Pierścień wokół lokalnej osi Y; sk = (szerokość, wysokość) przekroju względem r."""
    c = np.asarray(c, float)
    R = np.eye(3) if R is None else R

    def f(P):
        q = (P - c) @ R
        a, b = (np.hypot(q[:, 0], q[:, 2]) - R0) / sk[0], q[:, 1] / sk[1]
        return (np.hypot(a, b) - r) * min(sk)
    z = np.abs(R) @ np.array([R0 + r * sk[0], r * sk[1], R0 + r * sk[0]])
    return Pole(f, c - z, c + z)


def catmull(P, ile):
    """Gładka krzywa przez punkty (Catmull-Rom); działa też na promieniach (kolumnach)."""
    P = np.asarray(P, float)
    if P.ndim == 1:
        P = P[:, None]
    n = len(P) - 1
    t = np.linspace(0, n, ile)
    i = np.minimum(t.astype(int), n - 1)
    f = (t - i)[:, None]
    p1, p2 = P[i], P[i + 1]
    p0 = np.where((i > 0)[:, None], P[np.maximum(i - 1, 0)], 2 * p1 - p2)
    p3 = np.where((i + 2 <= n)[:, None], P[np.minimum(i + 2, n)], 2 * p2 - p1)
    return 0.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)


class Wstega(Pole):
    """Pasmo włosów / pióro / ogon: krzywa przez punkty `pkt`, półszerokość `w`, półgrubość `h` (listy przy punktach),
    `n` = kierunek płaskiej strony (jeden wektor albo lista). `rowki` = ile pasm z rowkami, `gl_r` = głębokość rowka.
    param(P) → (t 0…1 wzdłuż, u −1…1 w poprzek, v w grubość) — z tego malują się paski."""

    def __init__(self, pkt, w, h, n=(0, 0, 1), ile=28, rowki=0, gl_r=0.12):
        pkt = np.asarray(pkt, float)
        m = len(pkt)

        def rozc(x):
            x = np.asarray(x, float)
            if x.ndim == 0:
                x = np.full(m, float(x))
            if len(x) != m:
                x = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(x)), x)
            return np.maximum(catmull(x, ile)[:, 0], 0.004)
        self.C = catmull(pkt, ile)
        self.w, self.h = rozc(w), rozc(h)
        T = jedn(np.gradient(self.C, axis=0))
        n = np.asarray(n, float)
        N = np.tile(n, (ile, 1)) if n.ndim == 1 else catmull(n if len(n) == m else np.stack(
            [np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(n)), n[:, j]) for j in range(3)], 1), ile)
        N = jedn(N - (N * T).sum(1, keepdims=True) * T)
        self.T, self.N, self.B = T, N, np.cross(N, T)
        self.rowki, self.gl_r = rowki, gl_r
        self.t0, self.t1 = 0.0, 1.0
        self.koniec = 1.0                                     # wysokość czubka rury w półgrubościach (mniej = tępy koniec)
        self._zakres()

    def _zakres(self):
        mx = np.maximum(self.w, self.h)[:, None]
        super().__init__(self._f, (self.C - mx).min(0), (self.C + mx).max(0))

    def odcinek(self, t0, t1):
        """Kawałek tej samej wstęgi (dwie kości jednego ogona): te same paski i to samo t."""
        import copy
        o = copy.copy(self)
        n = len(self.C) - 1
        i0, i1 = int(round(t0 * n)), int(round(t1 * n))
        for a in ("C", "w", "h", "T", "N", "B"):
            setattr(o, a, getattr(self, a)[i0:i1 + 1])
        o.t0, o.t1 = i0 / n, i1 / n
        o._zakres()
        return o

    def _lok(self, P):
        A, D = self.C[:-1], self.C[1:] - self.C[:-1]
        dd = (D * D).sum(1)
        naj, nt, ni = np.full(len(P), 1e9), np.zeros(len(P)), np.zeros(len(P), int)
        for i in range(len(A)):
            t = np.clip((P - A[i]) @ D[i] / dd[i], 0, 1)
            q = P - A[i] - t[:, None] * D[i]
            d = (q * q).sum(1)
            m = d < naj
            naj[m], nt[m], ni[m] = d[m], t[m], i
        f = nt[:, None]

        def mi(X):
            return X[ni] * (1 - f) + X[ni + 1] * f
        w = self.w[ni] * (1 - nt) + self.w[ni + 1] * nt
        h = self.h[ni] * (1 - nt) + self.h[ni + 1] * nt
        T, N = jedn(mi(self.T)), mi(self.N)
        N = jedn(N - (N * T).sum(1, keepdims=True) * T)
        B = np.cross(N, T)
        q = P - mi(self.C)
        return (ni + nt) / len(A), (q * B).sum(1), (q * N).sum(1), (q * T).sum(1), w, h

    def _f(self, P):
        _t, a, b, c, w, h = self._lok(P)
        if self.rowki:
            u = np.clip(a / w, -1, 1)
            h = h * (1 - self.gl_r * (0.5 + 0.5 * np.cos(np.pi * (u + 1) * self.rowki)) * (np.abs(u) < 0.96))
        k0 = np.sqrt((a / w) ** 2 + (b / h) ** 2 + (c / h) ** 2)
        k1 = np.sqrt((a / w ** 2) ** 2 + (b / h ** 2) ** 2 + (c / h ** 2) ** 2)
        return np.where(k1 < 1e-9, -h, k0 * (k0 - 1) / np.maximum(k1, 1e-9))

    def siatka(self, nt=10, nk=10, tyl=None):
        """Równa siatka rury po krzywej (bez marching cubes: pióra i włosy bez poszarpanych brzegów). nt = pierścienie,
        nk = wierzchołki przodu od brzegu do brzegu, tyl = to samo z tyłu (domyślnie tyle samo). Zwraca V, F i UV rogów (pasek przodu i pasek tyłu, w studach)."""
        tyl = tyl or nk
        x = np.linspace(0, len(self.C) - 1, nt)
        i = np.minimum(x.astype(int), len(self.C) - 2)
        g = (x - i)[:, None]

        def mi(X):
            X = X if X.ndim > 1 else X[:, None]
            return X[i] * (1 - g) + X[i + 1] * g
        C, w, h, T = mi(self.C), mi(self.w), mi(self.h), jedn(mi(self.T))
        N = mi(self.N)
        N = jedn(N - (N * T).sum(1, keepdims=True) * T)
        Q = np.cross(N, T)
        if self.rowki and nk >= self.rowki:                   # wierzchołki w rowkach i na grzbietach pasm
            up = np.linspace(-1, 1, nk + 1)
        else:
            up = -np.cos(np.linspace(0, math.pi, nk + 1))
        ut = -np.cos(np.linspace(0, math.pi, tyl + 1))
        u = np.concatenate([up, ut[::-1][1:-1]])
        zn = np.concatenate([np.ones(len(up)), -np.ones(len(ut) - 2)])
        v = zn * np.sqrt(np.clip(1 - u * u, 0, 1))
        if self.rowki:
            v = v * (1 - self.gl_r * (0.5 + 0.5 * np.cos(np.pi * (u + 1) * self.rowki)) * (np.abs(u) < 0.96))
        m = len(u)
        V = C[:, None] + Q[:, None] * (w * u)[..., None] + N[:, None] * (h * v)[..., None]
        F, U = [], []
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
        X = np.linalg.norm(np.diff(np.concatenate([V, V[:, :1]], 1), axis=1), axis=2)             # szerokości pól na pierścieniu
        X = np.concatenate([np.zeros((nt, 1)), np.cumsum(X, 1)], 1)
        sr_p, sr_t = X[:, nk:nk + 1] / 2, (X[:, nk:nk + 1] + X[:, m:m + 1]) / 2
        odst = float(X.max()) * 1.2 + 0.05

        def uv(j, k, przod):                                    # pasek rozwinięty od osi, więc zwężenia nie skręcają pasów
            return (X[j, k] - (sr_p if przod else sr_t)[j, 0] + (0 if przod else odst), L[j])
        for j in range(nt - 1):
            for k in range(m):
                q, r = k < nk, (k + 1) % m
                a, b = j * m + k, j * m + r
                F += [(a, b, b + m), (a, b + m, a + m)]
                U += [(uv(j, k, q), uv(j, k + 1, q), uv(j + 1, k + 1, q)), (uv(j, k, q), uv(j + 1, k + 1, q), uv(j + 1, k, q))]
        V = np.concatenate([V.reshape(-1, 3), [C[0] - T[0] * h[0] * self.koniec, C[-1] + T[-1] * h[-1] * self.koniec]])
        for k in range(m):
            q, r, z = k < nk, (k + 1) % m, nt - 1
            sr = 0.0 if q else odst
            F += [(r, k, len(V) - 2), (z * m + k, z * m + r, len(V) - 1)]
            U += [(uv(0, k + 1, q), uv(0, k, q), (sr, -h[0, 0])), (uv(z, k, q), uv(z, k + 1, q), (sr, L[-1] + h[-1, 0]))]
        F, U = np.array(F), np.array(U, float)
        o = C.mean(0)
        if np.einsum("ij,ij->i", V[F[:, 0]] - o, np.cross(V[F[:, 1]] - o, V[F[:, 2]] - o)).sum() < 0:
            F, U = F[:, ::-1], U[:, ::-1]
        return V, F, U

    def param(self, P):
        t, a, b, _c, w, h = self._lok(P)
        return self.t0 + (self.t1 - self.t0) * t, a / w, b / h


def gwiazda2d(x, y, r, wciecie=0.5, zaokr=0.0, ramion=5):
    """Odległość do pięcioramiennej gwiazdy (ramię w górę); wciecie = promień wklęsły / wypukły."""
    an = math.pi / ramion
    kat = np.arctan2(x, y)
    kat = np.abs((kat + an) % (2 * an) - an)
    R = np.hypot(x, y)
    px, py = R * np.cos(kat), R * np.sin(kat)
    ax, ay = r - zaokr, 0.0
    bx, by = (r * wciecie - zaokr * 0.6) * math.cos(an), (r * wciecie - zaokr * 0.6) * math.sin(an)
    ex, ey = bx - ax, by - ay
    t = np.clip(((px - ax) * ex + (py - ay) * ey) / (ex * ex + ey * ey), 0, 1)
    d = np.hypot(px - ax - t * ex, py - ay - t * ey)
    w_srodku = ex * (py - ay) - ey * (px - ax) > 0
    return np.where(w_srodku, -d, d) - zaokr


def gwiazda(c, r, grub, R=None, wciecie=0.52, zaokr=None, pekata=1.0):
    """Wypukła gwiazdka-cukierek: lokalne X, Y w płaszczyźnie gwiazdy, Z = grubość (pół grubości = grub)."""
    c = np.asarray(c, float)
    R = np.eye(3) if R is None else R
    zaokr = r * 0.14 if zaokr is None else zaokr
    wn = r * wciecie * 0.8                                   # mniej więcej największa głębokość pola w środku

    def f(P):
        q = (P - c) @ R
        d = gwiazda2d(q[:, 0], q[:, 1], r, wciecie, zaokr)
        z = np.abs(q[:, 2])
        g = grub * np.sqrt(np.clip(-d / wn, 0, 1.4) + 1e-6) ** pekata
        return np.where(d < 0, np.maximum(z - g, d * 0.9) * 0.75, np.hypot(np.maximum(d, 0), z))
    z = np.abs(R) @ np.array([r, r, grub * 1.3])
    return Pole(f, c - z, c + z)


def suma(*pola, k=0.0):
    def f(P):
        d = pola[0](P)
        for p in pola[1:]:
            d = smin(d, p(P), k)
        return d
    return Pole(f, np.min([p.lo for p in pola], 0), np.max([p.hi for p in pola], 0))


def roznica(a, b, k=0.02):
    return Pole(lambda P: smax(a(P), -b(P), k), a.lo, a.hi)


def czesc_wspolna(a, b, k=0.02):
    return Pole(lambda P: smax(a(P), b(P), k), np.maximum(a.lo, b.lo), np.minimum(a.hi, b.hi))


def grubiej(a, ile):
    return Pole(lambda P: a(P) - ile, a.lo - ile, a.hi + ile)


def grad(f, P, e=0.006):
    G = np.empty_like(P)
    for i in range(3):
        d = np.zeros(3)
        d[i] = e
        G[:, i] = (f(P + d) - f(P - d)) / (2 * e)
    return G


def na_powierzchni(f, p, kierunek, daleko=3.0):
    """Punkt powierzchni na półprostej p + t · kierunek, patrząc Z ZEWNĄTRZ (ostatnie przejście), i normalna."""
    k = jedn(kierunek)
    t = np.linspace(0, daleko, 1500)
    d = f(np.asarray(p, float) + t[:, None] * k)
    w = np.nonzero(d < 0)[0]
    if not len(w):
        raise ValueError("półprosta %s → %s nie trafia w bryłę" % (p, kierunek))
    a, b = t[w[-1]], t[min(w[-1] + 1, len(t) - 1)]
    for _ in range(24):
        s = (a + b) / 2
        if f((np.asarray(p, float) + s * k)[None])[0] < 0:
            a = s
        else:
            b = s
    q = np.asarray(p, float) + a * k
    return q, jedn(grad(f, q[None], 0.02))[0]


# =========================================================================== kolory: funkcje (P, N) → RGB 0…1 (sRGB)
def barwa(h):
    c = hexc(h)
    return lambda P, N: np.tile(c, (len(P), 1))


def przejscie(stopnie, os_=(0, 1, 0), od=0.0, do=1.0):
    """Przejście kolorów wzdłuż osi: stopnie = [hex, …] równo między od i do."""
    K = np.array([hexc(h) for h in stopnie])
    o = np.asarray(os_, float)

    def f(P, N):
        return paleta(K, np.clip((P @ o - od) / (do - od), 0, 1))
    return f


def paleta(K, t):
    K = np.asarray(K)
    x = np.clip(t, 0, 1) * (len(K) - 1)
    i = np.minimum(x.astype(int), len(K) - 2)
    return mies(K[i], K[i + 1], x - i)


def plama(c, n, rx, ry, kolor, moc=1.0, miekko=0.25, gora=(0, 1, 0), obrot=0.0, glebokosc=None):
    """Naklejka malowana na teksturze: elipsa o środku c, patrząca w stronę n. → funkcja nakładająca kolor."""
    M = uklad(n, gora) @ obr(0, 0, obrot)
    c, k = np.asarray(c, float), hexc(kolor)
    gd = glebokosc or max(rx, ry)

    def nal(P, N, K):
        q = (P - c) @ M
        r = np.hypot(q[:, 0] / rx, q[:, 1] / ry)
        a = moc * gl(1.0, 1.0 - miekko, r) * (np.abs(q[:, 2]) < gd) * gl(0.0, 0.25, N @ M[:, 2])
        return mies(K, k, a)
    return nal


def kreska(pkt, grub, kolor, moc=1.0, zwez=True):
    """Kreska malowana na powierzchni (uśmiech, brew): gładka łamana przez punkty leżące na powierzchni."""
    C = catmull(np.asarray(pkt, float), 24)
    k = hexc(kolor)

    def nal(P, N, K):
        a = np.zeros(len(P))
        bl = np.nonzero(np.all((P > C.min(0) - 0.1) & (P < C.max(0) + 0.1), axis=1))[0]
        if len(bl):
            Q = P[bl]
            naj = np.full(len(Q), 9.0)
            for i in range(len(C) - 1):
                d = C[i + 1] - C[i]
                t = np.clip((Q - C[i]) @ d / (d @ d), 0, 1)
                q = Q - C[i] - t[:, None] * d
                s = (i + t) / (len(C) - 1)
                g = grub * (0.55 + 0.45 * np.sin(np.pi * s)) if zwez else grub
                naj = np.minimum(naj, np.linalg.norm(q, axis=1) / g)
            a[bl] = gl(1.0, 0.75, naj)
        return mies(K, k, moc * a)
    return nal


def gwiazdka_malowana(c, n, r, kolor, obrot=0.0, ramion=5, wciecie=0.5, moc=1.0):
    M = uklad(n) @ obr(0, 0, obrot)
    c, k = np.asarray(c, float), hexc(kolor)

    def nal(P, N, K):
        q = (P - c) @ M
        d = gwiazda2d(q[:, 0], q[:, 1], r, wciecie, r * 0.08 if ramion == 5 else 0.0, ramion)
        return mies(K, k, moc * gl(0.004, -0.004, d) * (np.abs(q[:, 2]) < r * 1.5) * (N @ M[:, 2] > 0.1))
    return nal


def malowane(baza, *nakladki):
    def f(P, N):
        K = baza(P, N)
        for n in nakladki:
            K = n(P, N, K)
        return K
    return f


def cien_dolu(baza, kolor, moc=0.6, prog=(0.15, -0.85)):
    """Barwny cień od spodu (na ikonach fiolet pod bielą): mnoży przez kolor tam, gdzie normalna patrzy w dół."""
    k = hexc(kolor)

    def f(P, N):
        K = baza(P, N)
        return K * mies(np.ones(3), k, moc * gl(prog[0], prog[1], N[:, 1]))
    return f


# =========================================================================== bryła = jedna siatka na kości
class Cz:
    """Składnik bryły: pole odległości, kolor, promień miękkiego łączenia z poprzednimi składnikami."""

    def __init__(self, pole, kol, k=0.0):
        self.p, self.kol, self.k = pole, (barwa(kol) if isinstance(kol, str) else kol), k


class Bryla:
    """Siatka na kości `kosc`. tri = ile trójkątów zostaje, h = oczko siatki wstępnej, uv = gęstość tekstury,
    para = True: zbuduj też odbicie na kości z P zamiast L (wspólne UV), odejmij = [(pole, k)],
    V/F = gotowa siatka (płaskie ścianki, bez pola), cien = kolor zagłębień,
    rury = [(Wstega, kolor, pierścienie, wierzchołki przodu[, tyłu])] = równe siatki po krzywej zamiast cz."""

    def __init__(self, nazwa, kosc, cz=None, tri=600, h=0.035, uv=1.0, para=False, odejmij=(), cien="6E4A78", moc_cienia=0.55,
                 V=None, F=None, kol=None, bez_cienia=False, miks=0.0, rury=None, e=None):
        self.nazwa, self.kosc, self.cz, self.tri, self.h, self.uv, self.para = nazwa, kosc, cz or [], tri, h, uv, para
        self.odejmij, self.cien, self.moc, self.V, self.F, self.kol = odejmij, hexc(cien), moc_cienia, V, F, kol
        self.bez_cienia, self.miks, self.e = bez_cienia, miks, e or h * 0.45
        self.rury = rury
        if rury:
            self.cz = [Cz(r[0], r[1]) for r in rury]
            S = [r[0].siatka(*r[2:]) for r in rury]
            od = np.cumsum([0] + [len(x[0]) for x in S])
            self.Vr, self.Fr = np.concatenate([x[0] for x in S]), np.concatenate([x[1] + o for x, o in zip(S, od)])
            self.nr_rury = np.concatenate([np.full(len(x[0]), i) for i, x in enumerate(S)])
            y, U = 0.0, []                                     # każda rura w swoim miejscu UV (wyspy układa Blender)
            for x in S:
                q = x[2] - x[2].min((0, 1))
                U.append(q + (0.0, y))
                y += q[..., 1].max() + 0.1
            self.Ur = np.concatenate(U)

    def pole(self, P):
        d = None
        for c in self.cz:
            x = c.p(P)
            d = x if d is None else smin(d, x, c.k)
        for p, k in self.odejmij:
            d = smax(d, -p(P), k)
        return d

    def zakres(self):
        z = 2.5 * self.h
        return np.min([c.p.lo for c in self.cz], 0) - z, np.max([c.p.hi for c in self.cz], 0) + z

    def kolor(self, P, N):
        if self.kol is not None:
            return self.kol(P, N)
        if len(self.cz) == 1:
            return self.cz[0].kol(P, N)
        D = np.stack([c.p(P) for c in self.cz], 1)
        if self.miks:
            W = np.exp(-(D - D.min(1, keepdims=True)) / self.miks)
            W /= W.sum(1, keepdims=True)
            return sum(W[:, i:i + 1] * c.kol(P, N) for i, c in enumerate(self.cz))
        i, K = D.argmin(1), np.zeros((len(P), 3))
        for j, c in enumerate(self.cz):
            m = i == j
            if m.any():
                K[m] = c.kol(P[m], N[m])
        return K


def paczkami(f, P, *inne):
    if len(P) <= PACZKA:
        return f(P, *inne)
    return np.concatenate([f(P[i:i + PACZKA], *[x[i:i + PACZKA] for x in inne]) for i in range(0, len(P), PACZKA)])


def siatka_wstepna(b):
    from skimage.measure import marching_cubes
    if b.V is not None:
        return np.asarray(b.V, float), np.asarray(b.F, int)
    if b.rury:
        return b.Vr, b.Fr
    lo, hi = b.zakres()
    n = np.ceil((hi - lo) / b.h).astype(int) + 1
    osie = [lo[i] + np.arange(n[i]) * b.h for i in range(3)]
    G = np.stack(np.meshgrid(*osie, indexing="ij"), -1).reshape(-1, 3)
    D = paczkami(b.pole, G).reshape(n)
    V, F, _n, _w = marching_cubes(D, 0.0, spacing=(b.h,) * 3)
    V = V + lo
    a = V[F]
    if np.einsum("ij,ij->i", a[:, 0], np.cross(a[:, 1], a[:, 2])).sum() < 0:
        F = F[:, ::-1]
    return V, F


def siatki_wstepne(bryly, plik):
    dane = {}
    for i, b in enumerate(bryly):
        V, F = siatka_wstepna(b)
        dane["V%d" % i], dane["F%d" % i] = V.astype(np.float32), F.astype(np.int32)
        dane["o%d" % i] = np.array([b.tri, b.uv, 1.0 if b.V is not None or b.rury else 0.0])
        if b.rury:
            dane["U%d" % i] = b.Ur.astype(np.float32)
        print("  %-22s %-12s gęsta %6d → %d" % (b.nazwa, b.kosc, len(F), len(F) if b.rury else min(b.tri, len(F))), flush=True)
    np.savez(plik, ile=len(bryly), **dane)


# =========================================================================== tekstura
def _raster(UV, R):
    import numba

    @numba.njit(cache=False)
    def f(UV, R):
        nr = np.full((R, R), -1, np.int32)
        bar = np.zeros((R, R, 2), np.float32)
        for t in range(len(UV)):
            ax, ay = UV[t, 0, 0] * R - 0.5, UV[t, 0, 1] * R - 0.5
            bx, by = UV[t, 1, 0] * R - 0.5, UV[t, 1, 1] * R - 0.5
            cx, cy = UV[t, 2, 0] * R - 0.5, UV[t, 2, 1] * R - 0.5
            det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
            if abs(det) < 1e-9:
                continue
            x0, x1 = max(0, int(min(ax, bx, cx)) - 1), min(R - 1, int(max(ax, bx, cx)) + 2)
            y0, y1 = max(0, int(min(ay, by, cy)) - 1), min(R - 1, int(max(ay, by, cy)) + 2)
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    u = ((x - ax) * (cy - ay) - (cx - ax) * (y - ay)) / det
                    v = ((bx - ax) * (y - ay) - (x - ax) * (by - ay)) / det
                    if u >= -0.002 and v >= -0.002 and u + v <= 1.002:
                        nr[y, x] = t
                        bar[y, x, 0], bar[y, x, 1] = u, v
        return nr, bar
    return f(UV.astype(np.float64), R)


def zasloniecie(P, N, pola, zasieg=0.42):
    """0…1: jak bardzo punkt jest w zagłębieniu (próbki pola całego peta wzdłuż normalnej)."""
    w, s = np.zeros(len(P)), 0.0
    for d, m in ((0.05, 0.8), (0.11, 1.0), (0.2, 0.9), (0.31, 0.7), (zasieg, 0.5)):
        Q = P + N * d
        D = np.full(len(P), 9.0)
        for lo, hi, f in pola:
            m_ = np.nonzero(np.all((Q > lo - d) & (Q < hi + d), axis=1))[0]
            if len(m_):
                D[m_] = np.minimum(D[m_], f(Q[m_]))
        w += m * np.clip(1.0 - D / d, 0, 1.3)
        s += m
    return np.clip(w / s, 0, 1)


def dokoncz(bryly, plik_b, png, plik_c, R=1024, ss=2, uv_mapa=None, pola=()):
    """Po Blenderze: wierzchołki na powierzchnię, normalne, cień, tekstura. Zapis: V, N, F, UV, kość, nazwa."""
    from PIL import Image
    from scipy import ndimage
    d = np.load(plik_b)
    wyn, UVw, NR = [], [], []
    pola = list(pola)                                       # (lo, hi, pole) brył spoza listy, które też rzucają cień
    for b in bryly:
        if b.V is None and not b.bez_cienia:
            lo, hi = b.zakres()
            pola.append((lo, hi, b.pole))
            if b.para:
                z = np.array([-1.0, 1, 1])
                pola.append((np.array([-hi[0], lo[1], lo[2]]), np.array([-lo[0], hi[1], hi[2]]), lambda P, f=b.pole, z=z: f(P * z)))
    for i, b in enumerate(bryly):
        V, F, UV = d["V%d" % i].astype(float), d["F%d" % i].astype(int), d["U%d" % i].astype(float)
        if b.V is None and not b.rury:                      # płatek zerowej grubości po upraszczaniu (te same trzy wierzchołki z dwóch stron)
            _q, nr_, il_ = np.unique(np.sort(F, 1), axis=0, return_inverse=True, return_counts=True)
            m = il_[np.ravel(nr_)] == 1
            F, UV = F[m], UV[m]
        if uv_mapa:
            UV = uv_mapa(UV)
        if b.rury:                                          # Blender nie zmienia kolejności wierzchołków gotowej siatki
            N = np.zeros_like(V)
            for j, c in enumerate(b.cz):
                m = b.nr_rury == j
                N[m] = jedn(grad(c.p, V[m], 0.008))
        elif b.V is None:
            for _ in range(4):
                g = grad(b.pole, V, b.e)
                x = b.pole(V)
                V = V - np.clip(x / np.maximum((g * g).sum(1), 0.05), -b.h, b.h)[:, None] * g
            N = jedn(grad(b.pole, V, b.e))
            # pole ma czasem fałdę: normalna przeciwna do ścian zostaje zastąpiona średnią ścian
            fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
            S = np.zeros_like(V)
            for j in range(3):
                np.add.at(S, F[:, j], fn)
            S = jedn(S)
            zle = (N * S).sum(1) < 0.35
            N[zle] = S[zle]
        else:
            fn = jedn(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]))
            V, N, F = V[F].reshape(-1, 3), np.repeat(fn, 3, 0), np.arange(len(F) * 3).reshape(-1, 3)
        A = np.zeros(len(V)) if b.bez_cienia else zasloniecie(V, N, pola)
        for _ in range(2):                                  # wygładzenie cienia po sąsiadach
            s, il = np.zeros(len(V)), np.zeros(len(V))
            for j in range(3):
                np.add.at(s, F[:, j], A[F[:, (j + 1) % 3]] + A[F[:, (j + 2) % 3]])
                np.add.at(il, F[:, j], 2)
            A = 0.5 * A + 0.5 * s / np.maximum(il, 1)
        wyn.append((V, N, F, UV, A))
        UVw.append(UV)
        NR.append(np.full(len(F), i))
    UVa, NR = np.concatenate(UVw), np.concatenate(NR)
    r = R * ss
    nr, bar = _raster(UVa, r)
    maska = nr >= 0
    obraz = np.zeros((r, r, 3), np.float32)
    od = np.cumsum([0] + [len(x[2]) for x in wyn])
    for i, b in enumerate(bryly):
        m = maska & (nr >= od[i]) & (nr < od[i + 1])
        if not m.any():
            continue
        V, N, F, _u, A = wyn[i]
        T = F[nr[m] - od[i]]
        u, v = bar[m][:, 0:1].astype(float), bar[m][:, 1:2].astype(float)
        w = 1 - u - v
        P = w * V[T[:, 0]] + u * V[T[:, 1]] + v * V[T[:, 2]]
        Nn = jedn(w * N[T[:, 0]] + u * N[T[:, 1]] + v * N[T[:, 2]])
        ao = (w[:, 0] * A[T[:, 0]] + u[:, 0] * A[T[:, 1]] + v[:, 0] * A[T[:, 2]])
        if b.rury:
            K, jr = np.zeros((len(P), 3)), b.nr_rury[T[:, 0]]
            for j, c in enumerate(b.cz):
                q = jr == j
                if q.any():
                    K[q] = paczkami(c.kol, P[q], Nn[q])
        else:
            K = paczkami(b.kolor, P, Nn)
        obraz[m] = np.clip(K * mies(np.ones(3), b.cien, np.clip(ao * b.moc * 1.6, 0, 0.85)), 0, 1)
    if ss > 1:                                              # zmniejszenie z maską (bez ciemnych brzegów wysp)
        wg = maska.astype(np.float32)
        ob = (obraz * wg[..., None]).reshape(R, ss, R, ss, 3).sum((1, 3))
        w2 = wg.reshape(R, ss, R, ss).sum((1, 3))
        maska = w2 > 0
        obraz = ob / np.maximum(w2, 1)[..., None]
    ix = ndimage.distance_transform_edt(~maska, return_distances=False, return_indices=True)
    obraz = obraz[ix[0], ix[1]]                             # kolor wysp rozlany na tło: bez szwów przy mipmapach
    Image.fromarray((np.clip(obraz[::-1], 0, 1) * 255 + 0.5).astype(np.uint8)).save(png, optimize=True)
    dane, n = {}, 0
    for (V, N, F, UV, _A), b in zip(wyn, bryly):
        for lustro in ((False, True) if b.para else (False,)):
            z = np.array([-1.0, 1, 1]) if lustro else np.ones(3)
            dane["V%d" % n], dane["N%d" % n] = V * z, N * z
            dane["F%d" % n], dane["U%d" % n] = (F[:, ::-1], UV[:, ::-1]) if lustro else (F, UV)
            kosc = b.kosc[:-1] + "P" if lustro and b.kosc.endswith("L") else b.kosc
            dane["k%d" % n], dane["n%d" % n] = np.array(kosc), np.array(b.nazwa + (" P" if lustro else ""))
            n += 1
    np.savez(plik_c, ile=n, **dane)
    tri = sum(len(dane["F%d" % i]) for i in range(n))
    print("  gotowe: %d siatek, %d trójkątów, zajętość tekstury %.0f%%" % (n, tri, 100 * maska.mean()), flush=True)
    return tri
