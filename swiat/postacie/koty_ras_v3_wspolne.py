# -*- coding: utf-8 -*-
"""KOTY RAS V3 — wspólne cegiełki ras innych niż elf (polecenie Pawła 24.12.2026: pozostałe koty w stylu nowej elfki).
Status: propozycja, nic w grze.

Baza (głowa, tułów, łapy, nos, wąsy, rura, bryla, platek, kreska) jest w koty_ras_v3.py i zostaje tam — ten plik tylko
z niej korzysta, więc poprawka elfki przechodzi na wszystkie rasy. Tu: kocie uszy, pręgi i łaty układane po głowie
i kończynach, mordka w osobnym kolorze, oko z powieką pod kątem, koci ogon z pierścieniami.

Układ jak w bazie: studa, świat kota w spoczynku, +X lewa strona kota, +Y góra, +Z przód.
"""
import math

import numpy as np

from swiat.postacie import koty_ras_v3 as B

_n, gl, gesto = B._n, B.gl, B.gesto



# =========================================================================== rzuty na powierzchnie: P → (punkt, normalna)
def na_glowe(P):
    """Punkty blisko głowy → punkt na jej powierzchni i normalna (przód, boki, tył, wierzch)."""
    P = np.atleast_2d(np.asarray(P, float))
    h, r = np.array([B.W, B.H, B.D]) / 2, B.R_GLOWY
    q = P - np.array([0, B.YC, 0])
    q[:, 0] /= B._skala_x(P[:, 1])
    w = np.max(np.abs(q) / (h - r), axis=1)                                # głęboko w środku: wypchnij od środka
    gl_ = w <= 1.0
    q[gl_] *= (1.02 * np.min(h / (h - r)) / np.maximum(w[gl_], 1e-6))[:, None]
    rdz = np.clip(q, -(h - r), h - r)
    N = _n(q - rdz)
    V = rdz + N * r
    y = V[:, 1] + B.YC
    V[:, 2] += np.where(V[:, 2] > h[2] - r, B._wypuklosc(V[:, 0], y), 0)
    V[:, 0] *= B._skala_x(y)
    V[:, 1] = y
    return V, N


def na_slup(x, ys, a, b=None, n=2.3, z=0.0):
    """Rzut na pionową kończynę (przekrój superelipsa a × b w wysokościach ys), np. przedramię albo łydkę."""
    from scipy.interpolate import PchipInterpolator
    fa, fb = PchipInterpolator(ys, a), PchipInterpolator(ys, a if b is None else b)

    def rzut(P):
        P = np.atleast_2d(np.asarray(P, float))
        y = np.clip(P[:, 1], ys[0], ys[-1])
        A, C = fa(y), fb(y)
        dx, dz = P[:, 0] - x, P[:, 2] - z
        s = (np.abs(dx / A) ** n + np.abs(dz / C) ** n) ** (1.0 / n)
        s = np.maximum(s, 1e-6)
        X, Z = dx / s, dz / s
        N = np.column_stack([np.sign(X) * np.abs(X / A) ** (n - 1) / A, np.zeros(len(P)),
                             np.sign(Z) * np.abs(Z / C) ** (n - 1) / C])
        return np.column_stack([x + X, P[:, 1], z + Z]), _n(N)
    return rzut


# kończyny lewej strony (+X) — wymiary z B._tulow; do Cialo.para(...), prawa strona robi się lustrem
na_przedramie = na_slup(0.86, [1.095, 1.16, 1.30, 1.405], [0.190, 0.188, 0.182, 0.184])
na_ramie = na_slup(0.86, [1.455, 1.60], [0.184, 0.184])
na_lydke = na_slup(0.30, [0.165, 0.22, 0.34, 0.445], [0.192, 0.188, 0.192, 0.198], [0.194, 0.190, 0.194, 0.200], n=2.5)


def _ku_normalnym(c, N):
    """Strona ścian według normalnych powierzchni (pasek może iść z czoła przez czubek na tył)."""
    F = np.asarray(c.F)
    f = np.cross(c.V[F[:, 1]] - c.V[F[:, 0]], c.V[F[:, 2]] - c.V[F[:, 0]])
    zle = np.einsum("ij,ij->i", f, N[F].mean(axis=1)) < 0
    F = F.copy()
    F[zle] = F[zle][:, ::-1]
    c.F = F
    return c


def prega(P, w, kolor="prega", rzut=na_glowe, off=0.004, wys=0.010, ile=16, T=0.5):
    """Pręga: krzywa 3D blisko powierzchni, półszerokość w punktach krzywej (0,004 na końcu = szpic)."""
    Q, ww = gesto(P, ile, w)
    Q, N = rzut(Q)
    tt = _n(np.gradient(Q, axis=0))
    bok = _n(np.cross(N, tt))
    u, h = (-1.0, -0.6, 0.0, 0.6, 1.0), (-0.016, 0.7, 1.0, 0.7, -0.016)
    V, NN = [], []
    for ui, hi in zip(u, h):
        p, n = rzut(Q + bok * (ui * ww)[:, None])
        V.append(p + n * ((off + wys * hi) if hi > 0 else hi))
        NN.append(n)
    V, NN = np.stack(V, axis=1).reshape(-1, 3), np.stack(NN, axis=1).reshape(-1, 3)
    c = B.Czesc(V, B.krata(ile, 5, False), kolor, T, zewn=(0, 0, 1), obrys=False)
    return _ku_normalnym(c, NN)


def lata(srodek, rx, ry, kat=0.0, kolor="lata", rzut=na_glowe, off=0.006, nierowno=0.12, ziarno=1, m=16, T=0.5):
    """Zaokrąglona łata (nieregularny owal) na dowolnej powierzchni; kat w stopniach w płaszczyźnie stycznej."""
    s, n = rzut(np.asarray(srodek, float)[None])
    s, n = s[0], n[0]
    gora = np.array([0, 1.0, 0]) if abs(n[1]) < 0.85 else np.array([0, 0, -1.0])
    ex = _n(np.cross(gora, n))
    ey = np.cross(n, ex)
    rnd = np.random.default_rng(ziarno)
    th = 2 * np.pi * np.arange(m) / m
    f = 1 + nierowno * (np.sin(2 * th + rnd.uniform(0, 6)) * 0.6 + np.sin(3 * th + rnd.uniform(0, 6)) * 0.4)
    ka = math.radians(kat)
    x, y = rx * f * np.cos(th), ry * f * np.sin(th)
    x, y = x * math.cos(ka) - y * math.sin(ka), x * math.sin(ka) + y * math.cos(ka)
    V, NN = [s + n * off], [n]
    for r, o in ((0.4, off), (0.8, off), (1.0, off * 0.8), (1.03, -0.016)):
        p, q = rzut(s + np.outer(x * r, ex) + np.outer(y * r, ey))
        V += list(p + q * o)
        NN += list(q)
    F = [(0, 1 + j, 1 + (j + 1) % m) for j in range(m)] + [tuple(1 + v for v in t) for t in B.krata(4, m, True)]
    c = B.Czesc(np.array(V), F, kolor, T, zewn=n, obrys=False)
    return _ku_normalnym(c, np.array(NN))


# =========================================================================== twarz
_PRZOD = {}


def z_przodu(x, y):
    """Najdalej wysunięty przód głowy w (x, y): większe z wzoru i z prawdziwej siatki czaszki (ta jest rzadsza i między
    wierzchołkami potrafi wyjść nad wzór — stąd dziury w płaskich plamach na mordce)."""
    x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float))
    if not _PRZOD:
        c = B._czaszka()
        t = c.V[np.asarray(c.F)]
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        _PRZOD["t"] = t[(n[:, 2] > 1e-9) & (t[:, :, 2].min(axis=1) > 0.2)]
    t = _PRZOD["t"]
    a, b, c = t[:, 0], t[:, 1], t[:, 2]
    m = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
    u = ((b[:, 1] - c[:, 1]) * (x[:, None] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (y[:, None] - c[:, 1])) / m
    v = ((c[:, 1] - a[:, 1]) * (x[:, None] - c[:, 0]) + (a[:, 0] - c[:, 0]) * (y[:, None] - c[:, 1])) / m
    w = 1 - u - v
    z = np.where((u > -1e-6) & (v > -1e-6) & (w > -1e-6), u * a[:, 2] + v * b[:, 2] + w * c[:, 2], -9.0).max(axis=1)
    return np.maximum(z, B.z_twarzy(x, y))


def mordka(kontur, srodek=(0.0, 2.22), kolor="mordka", off=0.010, T=None, pier=8, gesto_=44):
    """Mordka w osobnym kolorze z wyraźnym brzegiem: kontur 2D (x, y) na przodzie głowy, wygładzany.
    Nos, usta i kły kładź potem przez `nad(..., 0.010)`, żeby nie zginęły pod mordką."""
    from scipy.interpolate import CubicSpline
    K = np.array(list(kontur) + [kontur[0]], float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))])
    K = CubicSpline(s, K, bc_type="periodic")(np.linspace(0, s[-1], gesto_, endpoint=False))
    if T is None:
        def T(x, y, r):
            return 0.62 + 0.16 * gl(y, 2.0, 2.35) - 0.10 * gl(r, 0.7, 1.0)
    return B.platek(K, srodek, z_przodu, off, 0.0, kolor, T, pier=pier)


def splaszcz(x, y):
    """O ile cofnąć pyszczek i brodę bazy: pod ustami mordka ma być gładka (wypukłości dawały plamy i jasny „ząb”)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    return (0.075 * np.exp(-((np.abs(x) - 0.12) / 0.15) ** 2 - ((y - 2.285) / 0.115) ** 2)
            + 0.030 * np.exp(-(x / 0.16) ** 2 - ((y - 2.10) / 0.07) ** 2))


def cofnij(czesci):
    """Czaszka, nos i usta na tej samej, spłaszczonej powierzchni co `mordka_gladka`."""
    for c in czesci:
        c.V = c.V.copy()
        c.V[:, 2] -= np.where(c.V[:, 2] > 0.5, splaszcz(c.V[:, 0], c.V[:, 1]), 0)
    return czesci


def mordka_gladka(ys, hw, T=None, off=0.012):
    """Mordka jako równa krata: `hw` = połowa szerokości na wysokościach `ys` (rosnąco, na końcu 0). Gładkie cieniowanie
    i wyraźny brzeg. Czaszkę, nos i usta przepuść przez `cofnij`."""
    from scipy.interpolate import PchipInterpolator
    f = PchipInterpolator(ys, hw)
    a, b = ys[0], ys[-1]
    y = np.concatenate([[a, a + 0.009], np.linspace(a + 0.022, b - 0.075, 22), [b - 0.05, b - 0.03, b - 0.015, b - 0.005, b]])
    u = np.concatenate([[-1.025], np.sin(np.linspace(-np.pi / 2, np.pi / 2, 27)), [1.025]])
    X, Y = np.outer(f(y), u), np.repeat(y[:, None], len(u), axis=1)
    Z = B.z_twarzy(X, Y) - splaszcz(X, Y) + off
    Z[:, [0, -1]] -= 0.032                                     # rąbek schodzi pod futro
    V = np.stack([X, Y, Z], axis=2).reshape(-1, 3)
    t = 0.60 + 0.20 * gl(V[:, 1], 1.92, 2.34) if T is None else T(V[:, 0], V[:, 1])
    return B.Czesc(V, B.krata(len(y), len(u), False), "mordka", t, zewn=(0, 0, 1), obrys=False)


def nad(czesci, o=0.010):
    """Części twarzy podniesione o `o` do przodu (na mordkę)."""
    for c in czesci:
        c.V = c.V + np.array([0, 0, o])
    return czesci


def oko(x0, y0, a, b, zrenica=(0.50, 0.62, 2.6), powieka=None, zn_blysk=1, n=3.0, blyski=True, dol=0.95):
    """Lewe oko (+X) jak u elfki: płaska plama „oko” z jaśniejszym dołem, źrenica (część a, część b, n), dwa błyski,
    kreska powieki „tusz”. powieka=(wysokość, kąt): ścięcie od góry — wysokość w częściach b (1 = brak), kąt w stopniach,
    dodatni = zadziorne (wewnętrzny kąt niżej). Prawe oko: [k.lustro() for k in oko(..., zn_blysk=-1)]."""
    zf = B.z_twarzy

    def linia(x):
        if powieka is None:
            return np.full(np.shape(x), 9.0)
        return y0 + b * powieka[0] + math.tan(math.radians(powieka[1])) * (np.asarray(x, float) - x0)

    def owal(xs, ys, rx, ry, nn, m=24, zapas=0.0):
        c, s = B._se(np.linspace(0, 2 * np.pi, m, endpoint=False), nn)
        x, y = xs + rx * c, ys + ry * s
        return np.column_stack([x, np.minimum(y, linia(x) - zapas)])
    cz = [B.platek(owal(x0, y0, a, b, n), (x0, y0 - b * 0.25), zf, 0.012, 0.0, "oko", 0.42, pier=3)]
    d = [(x, min(y, y0 - b * 0.42)) for x, y in owal(x0, y0, a * 0.86, b * 0.88, n)]
    cz.append(B.platek(d, (x0, y0 - b * 0.65), zf, 0.017, 0.0, "oko", dol, pier=1))
    if zrenica:
        cz.append(B.platek(owal(x0, y0 + 0.01, a * zrenica[0], b * zrenica[1], zrenica[2], 18, 0.004), (x0, y0 - b * 0.1),
                           zf, 0.022, 0.0, "zrenica", 0.4, pier=1))
    if blyski:
        for dx, dy, r1, r2 in ((-0.42 * zn_blysk, 0.42, 0.30, 0.27), (0.42 * zn_blysk, -0.42, 0.15, 0.14)):
            yy = min(y0 + dy * b, float(linia(x0 + dx * a)) - r2 * b - 0.012)
            cz.append(B.platek(owal(x0 + dx * a, yy, r1 * a, r2 * b, 2.8, 12), (x0 + dx * a, yy), zf, 0.028, 0.0, "biel",
                               1.0, pier=1))
    if powieka is None:
        g = [(x0 - a * 0.92, y0 + b * 0.90), (x0 - a * 0.35, y0 + b * 1.09), (x0 + a * 0.40, y0 + b * 1.10),
             (x0 + a * 1.10, y0 + b * 0.92)]
        gr = [0.010, 0.020, 0.022, 0.012]
    else:
        xs = np.array([x0 - a * 1.02, x0 - a * 0.4, x0 + a * 0.4, x0 + a * 1.14])
        g = list(zip(xs, linia(xs) + np.array([-0.004, 0.006, 0.006, -0.002])))
        gr = [0.016, 0.026, 0.026, 0.010]
    cz.append(B.kreska(g, gr, zf, 0.012, 0.008, "tusz", 0.45, ile=9))   # niżej niż u elfki: hełmy siedzą tuż nad okiem
    return cz


# =========================================================================== uszy
def uszy_kocie(c, wys=0.70, szer=0.345, odch=20.0, obrot=20.0, przesun=0.10, kepka=True, zaokr=1.9, o=(0.6, 3.24, -0.13),
               srodek="ucho", futerko="futro"):
    """Średnie trójkątne uszy kota: muszla „Ucho {}”, wklęsły środek „Ucho srodek {}”, futerko „Ucho kepka {}”.
    Metoda jak wysokie uszy elfki. Zwraca (R, o) — obrót i zaczep ucha, żeby dołożyć np. kolczyk albo nacięcie."""
    R, o = B.obr(z=-odch) @ B.obr(y=obrot), np.asarray(o, float)
    nv, nu = 11, 9
    v = np.linspace(0, 1, nv) ** 0.85
    sr = 0.02 + przesun * v ** 1.5
    w = szer * (1 - 0.06 * (1 - gl(v, 0, 0.25))) * (1 - v ** zaokr) ** 0.80 + 0.022
    yy = -0.02 + wys * v
    gleb, wkl = 0.215 * (1 - v) ** 0.75 + 0.035, 0.115 * (1 - v) ** 0.6

    def przod(u, i):
        return 0.115 - 0.05 * v[i] - wkl[i] * np.cos(np.clip(np.abs(u) / 0.86, 0, 1) * np.pi / 2) ** 0.8 \
            - 0.05 * gl(np.abs(u), 0.88, 1.0)
    rz = []
    for i in range(nv):
        u = np.sin(np.linspace(-np.pi / 2, np.pi / 2, nu))
        f = np.column_stack([sr[i] + w[i] * u, np.full(nu, yy[i]), przod(u, i)])
        ub = u[::-1][1:-1]
        t = np.column_stack([sr[i] + w[i] * ub, np.full(nu - 2, yy[i]),
                             0.06 - 0.05 * v[i] - gleb[i] * np.sqrt(np.clip(1 - ub ** 2, 0, 1))])
        rz.append(np.vstack([f, t]))
    m = len(rz[0])
    V = np.vstack(rz + [[[sr[-1], yy[-1] + 0.018, 0.03]], [[0.02, -0.05, 0.0]]])
    F = B.krata(nv, m, True)
    for j in range(m):
        j2 = (j + 1) % m
        F += [((nv - 1) * m + j, (nv - 1) * m + j2, len(V) - 2), (j2, j, len(V) - 1)]
    T = np.concatenate([np.full(m, 0.44 + 0.18 * v[i]) for i in range(nv)] + [[0.6], [0.3]])
    c.para("Ucho {}", "Ear", B.Czesc(V @ R.T + o, F, "futro", T))
    ii = [i for i in range(nv) if 0.03 < v[i] < 0.88]
    V, T = [], []
    for i in ii:
        for u in np.linspace(-0.74, 0.74, 7):
            V.append((sr[i] + w[i] * u, yy[i], float(przod(u, i)) + 0.014))
            T.append(0.32 + 0.42 * abs(u) + 0.20 * v[i])
    c.para("Ucho srodek {}", "Ear", B.Czesc(np.array(V) @ R.T + o, B.krata(len(ii), 7, False), srodek, T, zewn=(0, 0, 1)))
    if kepka:
        kep = []
        for x, dl, kat in ((-0.17, 0.26, 12), (-0.07, 0.32, 3), (0.06, 0.27, -8), (0.17, 0.20, -20)):
            a = math.radians(kat)
            P = [(x, 0.03, 0.03), (x + 0.02 - math.sin(a) * dl * 0.5, 0.03 + dl * 0.55, 0.085),
                 (x + 0.03 - math.sin(a) * dl, 0.03 + dl, 0.055)]
            kep.append(B.rura(np.array(P) @ R.T + o, [0.066, 0.058, 0.004], [0.028, 0.026, 0.003], futerko, seg=5, ile=4,
                              szer=R @ np.array([1.0, 0, 0]), kap=(0.3, 0),
                              T=lambda V, N: 0.74 + 0.26 * gl(V[:, 1], 3.28, 3.6)))
        c.para("Ucho kepka {}", "Ear", *kep)
    return R, o


# =========================================================================== ogon
OGON_NASADA = [(0.06, 0.74, -0.42), (0.085, 0.56, -0.53), (0.10, 0.40, -0.545), (0.115, 0.30, -0.525)]   # LowerTorso
OGON_DOL = [(0.115, 0.30, -0.525), (0.32, 0.235, -0.715), (0.54, 0.222, -0.90), (0.74, 0.262, -1.045)]    # Tail
OGON_GORA = [(0.74, 0.262, -1.045), (0.845, 0.420, -1.040), (0.895, 0.660, -0.985), (0.925, 0.900, -0.915),
             (0.965, 1.100, -0.860), (1.010, 1.235, -0.830)]                                             # TailTip


def obrecz(P, r, t0, t1, kolor="prega", nad_=0.010, seg=14, ile=7, T=None):
    """Pierścień na rurze o osi P i promieniach r: od t0 do t1 (części długości), brzegi schodzą pod powierzchnię."""
    Q, rr = gesto(P, 80, r)
    t = np.array([t0, t0 + 0.012, (t0 + t1) / 2, t1 - 0.012, t1])
    f = np.linspace(0, 1, 80)
    q = np.column_stack([np.interp(t, f, Q[:, i]) for i in range(3)])
    ra = np.interp(t, f, rr) + np.array([-0.012, nad_, nad_, nad_, -0.012])
    c = B.rura(q, ra, None, kolor, seg=seg, kap=(0, 0), T=T or (lambda V, N: 0.50 + 0.20 * N[:, 1]))
    c.obrys = False
    return c


def ogon_koci(c, r=(0.095, 0.115, 0.128, 0.135, 0.138, 0.135, 0.125), pasy_dol=(), pasy_gora=(), koncowka=None,
              kolor_pasa="prega", kolor_konca="koniec", gora=None, seg=14):
    """Zwykły koci ogon na tych samych kościach co dziś. pasy_* = [(t0, t1), …]; koncowka = t, od którego kolor końca.
    r: promienie w nasadzie, na styku z kością Tail, w połowie, na styku z TailTip, dalej ku końcowi."""
    gora = gora or OGON_GORA

    def T(V, N):
        return 0.52 + 0.22 * N[:, 1] - 0.10 * gl(V[:, 1], 0.4, 0.1)
    c.dodaj("Ogon u nasady", "LowerTorso", B.rura(OGON_NASADA, np.linspace(r[0], r[1], 4), None, "futro", seg=seg, ile=6,
                                                 kap=(0.5, 0.8), T=T))
    rd = np.interp(np.linspace(0, 1, 4), [0, 0.5, 1], [r[1], r[2], r[3]])
    c.dodaj("Ogon nasada", "Tail", B.rura(OGON_DOL, rd, None, "futro", seg=seg, ile=8, kap=(0.8, 0.8), T=T),
            *[obrecz(OGON_DOL, rd, a, b, kolor_pasa, seg=seg) for a, b in pasy_dol])
    rg = np.interp(np.linspace(0, 1, len(gora)), [0, 0.35, 0.8, 1], [r[3], r[4], r[5], r[6]])
    c.dodaj("Ogon srodek", "TailTip", B.rura(gora, rg, None, "futro", seg=seg, ile=12, kap=(0.8, 0.95), T=T),
            *[obrecz(gora, rg, a, b, kolor_pasa, seg=seg) for a, b in pasy_gora])
    if koncowka is not None:
        Q, rr = gesto(gora, 60, rg)
        i = int(koncowka * 59)
        c.dodaj("Ogon koncowka", "TailTip", B.rura(np.vstack([Q[i:i + 1], Q[i + 1::4], Q[-1:]]),
                                                   np.concatenate([[rr[i] - 0.012], rr[i + 1::4] + 0.012, [rr[-1] + 0.012]]),
                                                   None, kolor_konca, seg=seg, kap=(0, 0.95),
                                                   T=lambda V, N: 0.58 + 0.24 * N[:, 1]))
