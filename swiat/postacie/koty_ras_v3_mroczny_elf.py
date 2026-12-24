# -*- coding: utf-8 -*-
"""KOT-MROCZNY ELF V3 — w stylu nowej elfki; wzór: assets/raw/RasyKoty/styl_v3/mroczny_elf.png. Status: propozycja."""
import math

import numpy as np

from swiat.postacie import koty_ras_v3 as B, koty_ras_v3_wspolne as W

NAZWA = "Kot-Mroczny elf"
KOLORY = {                                                   # (cień, baza, jasny, światło); najwyżej 16 (tekstura 512/32)
    "futro": ("34304C", "544C78", "70679C", "9C92C8"),
    "lapy": ("1C1928", "2C273C", "403A58", "665E8A"),
    "ucho": ("44245C", "66407E", "8454A0", "AA7CC8"),
    "mordka": ("6E649A", "908AB8", "A79ECC", "C6BEE4"),
    "wlosy": ("A79DC8", "DFD9F0", "F8F5FF", "FFFFFF"),
    "koszulka": ("CDB07A", "F3E0B4", "FFF1D2", "FFFDF4"),
    "lamowka": ("9C7A45", "C9A565", "DDBE82", "F0DCAE"),
    "spodenki": ("262250", "3A3566", "504A88", "7A72B8"),
    "oko": ("7426D4", "A050FF", "C48CFF", "EAD4FF"),
    "zrenica": ("24084A", "2E0C5C", "3C1474", "4A1C88"),
    "biel": ("FFFFFF", "FFFFFF", "FFFFFF", "FFFFFF"),
    "tusz": ("141020", "1E1930", "2C2642", "443C60"),
    "nos": ("17131F", "2A2638", "453F5C", "8880A8"),
    "runa": ("9440F4", "C27CFF", "E2BCFF", "FBF2FF"),
    "plomien": ("8428E0", "A655FF", "DCB8FF", "FFFAFF"),
}
gl = B.gl
C_GL = np.array([0.0, B.YC, 0.0])                             # środek głowy
H_GL = np.array([B.W, B.H, B.D]) / 2


# =========================================================================== włosy: czapa zaczesana do kucyka
GUMKA = np.array([0.0, 3.40, -0.50])
# linia włosów: od środka czoła lewym bokiem (+X) na kark; prawa strona to lustro
BRZEG = [(0.0, 3.27, 0.76), (0.34, 3.28, 0.76), (0.64, 3.20, 0.74), (0.83, 3.04, 0.60), (0.86, 2.93, 0.30),
         (0.86, 2.92, 0.02), (0.86, 2.50, -0.24), (0.83, 2.28, -0.55), (0.55, 2.20, -0.76), (0.0, 2.15, -0.78)]


def _na_kierunku(d):
    """Punkt i normalna na powierzchni głowy w kierunku d (od środka)."""
    d = B._n(d)
    return W.na_glowe(C_GL + d * H_GL * 0.35)


def _czapa(pasm=18, kol=6, ziarno=7):
    """Grube gładkie pasma od linii włosów do gumki, ułożone po głowie; każde to wypukły grzbiet ze szpicem u dołu."""
    rnd = np.random.default_rng(ziarno)
    petla = np.array(BRZEG + [(-x, y, z) for x, y, z in BRZEG[-2:0:-1]] + [BRZEG[0]], float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(petla, axis=0), axis=1))])
    N = pasm * kol
    q = np.arange(N) / N * s[-1]
    P0 = np.column_stack([np.interp(q, s, petla[:, i]) for i in range(3)])
    ostrze = np.abs(np.sin(math.pi * (np.arange(N) % kol) / kol)) ** 3
    P0[:, 1] -= 0.11 * ostrze * gl(P0[:, 2], 0.45, 0.10)           # z boków i z tyłu pasma kończą się szpicami
    d0 = B._n((P0 - C_GL) / H_GL)
    dg = B._n((GUMKA - C_GL) / H_GL)
    los = rnd.uniform(-1, 1, pasm)
    wiersze = [(0.0, -1.0), (0.012, 0.55), (0.05, 0.85)] + [(t, 1.0) for t in np.linspace(0.11, 1.0, 12)]
    V, T, K = [], [], []
    for t, obw in wiersze:
        gr = np.array([abs(math.sin(math.pi * (j % kol) / kol)) for j in range(N)]) ** 0.7
        pas = np.arange(N) // kol
        t0 = 0.055 * (1 - gr) * (1 - t) ** 3                            # rowki zaczynają się wyżej: szpiczasty brzeg
        tt = np.clip(t + t0, 0, 1)[:, None]
        P, Nn = _na_kierunku(d0 * (1 - tt) + dg * tt)
        amp = (0.036 + 0.030 * math.sin(math.pi * min(1.0, t * 1.15)) + 0.010 * los[pas]) * (0.55 + 0.45 * gl(P[:, 1], 2.75, 3.3))
        wys = 0.016 + amp * gr + 0.065 * gl(P[:, 1], 3.05, 3.33) * gl(t, 0.0, 0.22)
        if obw < 0:
            wys = np.full(N, -0.018)
        else:
            wys = wys * obw
        V.append(P + Nn * wys[:, None])
        blask = 0.30 * np.exp(-((t - 0.30 - 0.04 * los[pas]) / 0.085) ** 2) * gr
        T.append(0.34 + 0.34 * gr + 0.05 * los[pas] + blask + 0.10 * Nn[:, 1] - 0.10 * gl(P[:, 1], 2.7, 2.2))
        K.append((0.25 if t < 0.02 else 0.55) * (1 - gr))
    V, T = np.array(V), np.array(T)
    obrys = 0.12 + 0.45 * np.array([1.0 if j % kol == 0 else 0.0 for j in range(N)])
    c = B.Czesc(V.reshape(-1, 3), B.krata(len(wiersze), N, True), "wlosy", T.reshape(-1),
                obrys=np.tile(obrys, len(wiersze)))
    _, NN = W.na_glowe(c.V)
    W._ku_normalnym(c, NN)
    # zamknięcie pod gumką
    return c


def _blask(V, N):
    return (0.52 + 0.20 * N[:, 1] + 0.22 * np.exp(-((V[:, 1] - 3.12) / 0.11) ** 2)
            + 0.10 * np.exp(-((V[:, 1] - 2.30) / 0.16) ** 2) - 0.14 * gl(V[:, 1], 2.15, 1.85))


def _kosmyk(P, a, b, lift=0.0, seg=10, ile=14, kap=(0.6, 0.0), T=_blask, obrys=0.8):
    """Płaskie grube pasmo leżące na głowie: punkty rzutowane na powierzchnię, uniesione o grubość + lift."""
    P = np.asarray(P, float)
    Q, Nn = W.na_glowe(P)
    a, b = np.asarray(a, float), np.asarray(b, float)
    w = np.broadcast_to(np.asarray(lift, float), (len(P),))
    Q = Q + Nn * (b * 0.55 + 0.012 + w)[:, None]
    c = B.rura(Q, a, b, "wlosy", n=2.1, seg=seg, ile=ile, norm=Nn, kap=kap, T=T)
    c.obrys = obrys
    return c


def _grzywka():
    """Przedziałek nad lewym okiem, główna fala na prawą stronę kota; szpice schodzą na czoło, półksiężyc i oboje
    oczu zostają odsłonięte (dół pasm nad okiem y > 2,9, niżej tylko za zewnętrznym kącikiem)."""
    prawa = [
        # górne pasmo fali: przez czoło na skroń, szpic nad zewnętrznym kącikiem oka
        _kosmyk([(0.34, 3.36, 0.52), (0.12, 3.34, 0.76), (-0.18, 3.28, 0.77), (-0.42, 3.15, 0.77), (-0.54, 3.00, 0.77),
                 (-0.56, 2.90, 0.77)], [0.05, 0.12, 0.15, 0.125, 0.07, 0.003], [0.035, 0.05, 0.055, 0.048, 0.03, 0.003],
                lift=[0, 0.02, 0.022, 0.016, 0.01, 0.006]),
        # dłuższe, zewnętrzne: obok oka na policzek
        _kosmyk([(0.20, 3.36, 0.40), (-0.16, 3.37, 0.66), (-0.52, 3.29, 0.74), (-0.71, 3.07, 0.76), (-0.77, 2.74, 0.76),
                 (-0.68, 2.40, 0.76)], [0.05, 0.12, 0.17, 0.155, 0.095, 0.003], [0.036, 0.056, 0.068, 0.058, 0.036, 0.003],
                lift=[0.01, 0.04, 0.045, 0.03, 0.012, 0.004]),
        # krótki szpic obok półksiężyca
        _kosmyk([(0.20, 3.37, 0.60), (-0.04, 3.32, 0.77), (-0.21, 3.20, 0.77), (-0.25, 3.02, 0.77)],
                [0.05, 0.09, 0.07, 0.003], [0.03, 0.042, 0.034, 0.003], lift=0.014, ile=10),
    ]
    lewa = [
        _kosmyk([(0.20, 3.36, 0.52), (0.40, 3.33, 0.76), (0.56, 3.20, 0.77), (0.62, 3.04, 0.77), (0.60, 2.90, 0.77)],
                [0.06, 0.13, 0.125, 0.075, 0.003], [0.036, 0.062, 0.056, 0.032, 0.003],
                lift=[0.012, 0.035, 0.028, 0.012, 0.004]),
        _kosmyk([(0.28, 3.36, 0.34), (0.54, 3.37, 0.64), (0.76, 3.20, 0.72), (0.83, 2.96, 0.74), (0.81, 2.68, 0.74)],
                [0.05, 0.12, 0.13, 0.085, 0.003], [0.032, 0.048, 0.048, 0.032, 0.003]),
        _kosmyk([(0.26, 3.37, 0.60), (0.29, 3.29, 0.77), (0.31, 3.18, 0.77), (0.28, 3.06, 0.77)],
                [0.04, 0.07, 0.05, 0.003], [0.028, 0.038, 0.028, 0.003], lift=0.016, ile=8),
    ]
    return lewa, prawa


def _pasmo():
    """Jedno długie pasmo przed uchem, przy policzku, do brody (lewa strona), z krótkim kosmykiem pod spodem."""
    def pas(P, a, b):
        c = B.rura(P, a, b, "wlosy", n=2.1, seg=10, ile=16, norm=(0.45, 0.0, 0.9), kap=(0.5, 0.0), T=_blask)
        c.obrys = 0.85
        return c
    return [pas([(0.83, 3.08, 0.58), (0.91, 2.82, 0.68), (0.925, 2.50, 0.70), (0.90, 2.20, 0.72), (0.86, 1.98, 0.74),
                 (0.80, 1.80, 0.76)], [0.06, 0.085, 0.092, 0.08, 0.055, 0.003], [0.038, 0.048, 0.048, 0.04, 0.028, 0.003]),
            pas([(0.86, 2.96, 0.46), (0.92, 2.70, 0.52), (0.915, 2.46, 0.48), (0.89, 2.28, 0.44)],
                [0.045, 0.07, 0.05, 0.003], [0.03, 0.038, 0.028, 0.003])]


def _wstega(P, a, b, n_zeb=5, zab=0.13, seg=30, ile=24, T0=0.0, obrys=0.85, faza=0.0):
    """Gruby ogon włosów: przekrój superelipsy z podłużnymi grzbietami (pasma), na końcu szpic."""
    Q, aa, bb = B.gesto(P, ile, a, b)
    tt = B._n(np.gradient(Q, axis=0))
    s = np.tile(np.array([1.0, 0, 0]), (ile, 1))
    A = B._n(s - (s * tt).sum(1, keepdims=True) * tt)
    Bb = np.cross(tt, A)
    th = 2 * np.pi * np.arange(seg) / seg
    V, T, O = [], [], []
    for i in range(ile):
        u = i / (ile - 1)
        g = np.abs(np.sin(th * n_zeb / 2 + faza + 0.5 * u)) ** 0.6
        f = 1 - zab + zab * 1.6 * g
        V.append(Q[i] + np.outer(np.cos(th) * aa[i] * f, A[i]) + np.outer(np.sin(th) * bb[i] * f, Bb[i]))
        y = Q[i][1]
        T.append(0.36 + 0.30 * g + T0 + 0.30 * math.exp(-((y - 3.55) / 0.17) ** 2) * g
                 + 0.24 * math.exp(-((y - 2.45) / 0.20) ** 2) * g)
        O.append(np.where(g < 0.35, 0.9, 0.35))
    V = np.vstack(V + [Q[:1], Q[-1:] + tt[-1:] * 0.01])
    F = B.krata(ile, seg, True)
    m, o = ile * seg, (ile - 1) * seg
    for j in range(seg):
        j2 = (j + 1) % seg
        F += [(m, j2, j), (m + 1, o + j, o + j2)]
    c = B.Czesc(V, F, "wlosy", np.concatenate(T + [[0.4], [0.6]]))
    c.obrys = np.concatenate(O + [[0.5], [0.5]])
    c.T = np.clip(c.T + 0.14 * B.normalne(c.V, c.F)[:, 1], 0, 1)
    return c


def _kucyk():
    cz = [_wstega([(0, 3.40, -0.40), (0, 3.74, -0.53), (0, 3.88, -0.80), (0, 3.64, -1.12), (0, 3.12, -1.21),
                   (0, 2.55, -1.15), (0.02, 2.02, -1.08), (0.05, 1.60, -1.11), (-0.02, 1.25, -1.26)],
                  [0.14, 0.24, 0.34, 0.38, 0.35, 0.28, 0.20, 0.11, 0.004],
                  [0.13, 0.22, 0.27, 0.27, 0.23, 0.19, 0.14, 0.08, 0.004], n_zeb=7, seg=28, ile=22)]
    for zn, dol, x in ((1, 1.75, 0.28), (-1, 2.10, 0.27)):
        cz.append(_wstega([(zn * 0.08, 3.66, -0.66), (zn * 0.18, 3.50, -0.96), (zn * x, 3.00, -1.04),
                           (zn * x, 2.50, -1.03), (zn * (x - 0.10), (2.50 + dol) / 2 - 0.02, -1.06),
                           (zn * (x - 0.02), dol, -1.14)],
                          [0.05, 0.11, 0.13, 0.12, 0.08, 0.004], [0.04, 0.07, 0.08, 0.07, 0.05, 0.004],
                          n_zeb=4, seg=16, ile=18, T0=-0.04, faza=1.0))
    # zawadiacki kosmyk na szczycie łuku
    cz.append(_wstega([(0.02, 3.76, -0.62), (0.06, 4.04, -0.68), (0.14, 4.13, -0.90), (0.24, 3.98, -1.12)],
                      [0.09, 0.10, 0.065, 0.004], [0.06, 0.06, 0.04, 0.004], n_zeb=3, seg=12, ile=10, faza=0.7))
    return cz


def _gumka():
    o = np.array([0.0, 3.56, -0.47])
    os_ = B._n(np.array([0.0, 0.80, -0.55]))
    A = np.array([1.0, 0, 0])
    Bb = np.cross(os_, A)
    th = np.linspace(0, 2 * np.pi, 21)
    P = o + np.outer(np.cos(th) * 0.185, A) + np.outer(np.sin(th) * 0.155, Bb)
    c = B.rura(P, 0.058, None, "spodenki", seg=8, szer=tuple(os_), kap=(0, 0), T=lambda V, N: 0.55 + 0.35 * N[:, 1])
    return c


def _wlosy(c):
    c.dodaj("Wlosy", "Head", _czapa())
    lewa, prawa = _grzywka()
    c.dodaj("Grzywka L", "Head", *lewa)
    c.dodaj("Grzywka P", "Head", *prawa)
    pas = _pasmo()
    c.dodaj("Pasmo L", "Head", *pas)
    c.dodaj("Pasmo P", "Head", *[k.lustro() for k in pas])
    c.dodaj("Kucyk", "Head", *_kucyk())
    c.dodaj("Kucyk gumka", "Head", _gumka())


# =========================================================================== uszy
def _uszy(c):
    """Wysokie spiczaste uszy odchylone na boki, fioletowe w środku, bez pędzelka (metoda jak wysokie uszy elfki)."""
    R, o = B.obr(z=-28) @ B.obr(y=22), np.array([0.6, 3.24, -0.13])
    nv, nu = 13, 9
    v = np.linspace(0, 1, nv) ** 0.9
    sr = 0.04 + 0.16 * v ** 1.7
    w = 0.335 * (1 - 0.08 * (1 - gl(v, 0, 0.2))) * (1 - v ** 1.25) ** 0.90 + 0.012
    yy = 0.03 + 1.17 * v
    gleb = 0.22 * (1 - v) ** 0.75 + 0.028
    wkl = 0.13 * (1 - v) ** 0.6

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
    V = np.vstack(rz + [[[sr[-1] + 0.008, yy[-1] + 0.035, 0.03]], [[0.04, 0.0, 0.0]]])
    F = B.krata(nv, m, True)
    for j in range(m):
        j2 = (j + 1) % m
        F += [((nv - 1) * m + j, (nv - 1) * m + j2, len(V) - 2), (j2, j, len(V) - 1)]
    T = np.concatenate([np.full(m, 0.62 - 0.22 * v[i]) for i in range(nv)] + [[0.3], [0.4]])
    c.para("Ucho {}", "Ear", B.Czesc(V @ R.T + o, F, "lapy", T))
    ii = [i for i in range(nv) if 0.03 < v[i] < 0.90]
    V, T = [], []
    for i in ii:
        for u in np.linspace(-0.72, 0.72, 7):
            V.append((sr[i] + w[i] * u, yy[i], float(przod(u, i)) + 0.014))
            T.append(0.24 + 0.55 * abs(u) + 0.16 * (1 - v[i]))
    c.para("Ucho srodek {}", "Ear", B.Czesc(np.array(V) @ R.T + o, B.krata(len(ii), 7, False), "ucho", T, zewn=(0, 0, 1)))
    # dwa krótkie kosmyki futra u nasady ucha
    kep = []
    for x, dl, kat in ((-0.12, 0.30, 8), (0.02, 0.22, -6)):
        a = math.radians(kat)
        P = [(x, 0.06, 0.03), (x + 0.02 - math.sin(a) * dl * 0.5, 0.06 + dl * 0.55, 0.08),
             (x + 0.03 - math.sin(a) * dl, 0.06 + dl, 0.05)]
        kep.append(B.rura(np.array(P) @ R.T + o, [0.055, 0.048, 0.004], [0.026, 0.024, 0.003], "ucho", seg=5, ile=4,
                          szer=R @ np.array([1.0, 0, 0]), kap=(0.3, 0), T=0.8))
    c.para("Ucho kepka {}", "Ear", *kep)


# =========================================================================== twarz
def _linia(P, w, off, kolor, T=0.7, ile=12, wys=0.008):
    def zf(x, y):
        z = W.z_przodu(x, y)
        return z if np.ndim(x) else z[0]
    return B.kreska(P, w, zf, off, wys, kolor, T, ile=ile)


def _oko(zn):
    """Fioletowe oko z wąską źrenicą i powieką pod kątem, na ciemnej obwódce; dwa błyski."""
    x0, y0, a, b = 0.39, 2.67, 0.170, 0.168
    powieka = (0.52, 13)
    cz = W.oko(x0, y0, a, b, zrenica=(0.30, 0.66, 2.0), powieka=powieka, zn_blysk=1 if zn > 0 else -1, n=2.6)
    k = math.tan(math.radians(powieka[1]))
    th = np.linspace(0, 2 * np.pi, 26, endpoint=False)
    co, si = B._se(th, 2.6)
    x, y = x0 + (a + 0.022) * co, y0 + (b + 0.022) * si
    y = np.minimum(y, y0 + b * powieka[0] + k * (x - x0) + 0.01)
    cz.insert(0, B.platek(np.column_stack([x, y]), (x0, y0 - b * 0.25), B.z_twarzy, 0.007, 0.0, "tusz", 0.3, pier=3))
    return cz if zn > 0 else [q.lustro() for q in cz]


def _twarz(c):
    mor = W.mordka_gladka([1.868, 1.885, 1.93, 2.00, 2.10, 2.22, 2.32, 2.40, 2.46, 2.495, 2.51],
                          [0.22, 0.31, 0.40, 0.445, 0.455, 0.42, 0.365, 0.29, 0.20, 0.10, 0.0],
                          T=lambda x, y: 0.50 + 0.14 * gl(y, 1.95, 2.35))
    nos = B._nos_i_usta()[0]
    zf = B.z_twarzy
    usta = [B.kreska([(0, 2.40), (0, 2.335)], [0.012, 0.012], zf, ile=4),
            # półuśmiech: lewy kącik (+X) wyżej
            B.kreska([(0, 2.338), (0.05, 2.300), (0.12, 2.296), (0.19, 2.340), (0.232, 2.405)],
                     [0.012, 0.015, 0.016, 0.014, 0.006], zf, ile=12),
            B.kreska([(0, 2.338), (-0.05, 2.298), (-0.11, 2.292), (-0.17, 2.315), (-0.205, 2.350)],
                     [0.012, 0.015, 0.015, 0.012, 0.005], zf, ile=12)]
    kiel = B.platek([(0.096, 2.298), (0.124, 2.212), (0.152, 2.302), (0.124, 2.306)], (0.124, 2.278), W.z_przodu, 0.026,
                    0.004, "biel", 0.9, pier=2)
    # półksiężyc na czole: poświata pod spodem, jasny sierp na wierzchu
    th = np.radians(np.linspace(48, 312, 7))
    luk = np.column_stack([0.005 + 0.098 * np.cos(th), 3.055 + 0.105 * np.sin(th)])
    ksiez = [_linia(luk, [0.012, 0.040, 0.056, 0.062, 0.056, 0.040, 0.012], 0.006, "oko", 0.45, 18, 0.004),
             _linia(luk, [0.004, 0.022, 0.036, 0.042, 0.036, 0.022, 0.004], 0.014, "runa", 0.84, 18)]
    pazury = []
    for P, w in (([(0.555, 2.485), (0.650, 2.415), (0.745, 2.300)], 0.026),
                 ([(0.515, 2.355), (0.590, 2.290), (0.655, 2.185)], 0.022)):
        for k in (1, -1):
            Q = [(k * x, y) for x, y in P]
            pazury += [_linia(Q, [0.008, w + 0.012, 0.006], 0.005, "oko", 0.45, 9, 0.003),
                       _linia(Q, [0.003, w, 0.002], 0.013, "runa", 0.86, 9)]
    c.dodaj("Twarz", "Head", mor, *W.cofnij([*W.nad([nos, *usta]), kiel]), *_oko(1), *_oko(-1), *ksiez, *pazury)
    was = B._wasy()
    for k in was:
        k.kolor, k.T = "wlosy", np.full(len(k.V), 0.5)
    c.dodaj("Wasy", "Head", *was, *[k.lustro() for k in was])


# =========================================================================== runy na przedramionach
def _runy(c):
    """Trzy proste znaki na zewnętrznej stronie przedramienia (rysowane w płaszczyźnie z–y)."""
    znaki = [
        (1.352, [[(0, -0.040), (0, 0.040)], [(0, 0.040), (0.045, 0.012)], [(0, 0.004), (0.040, -0.022)]]),
        (1.250, [[(-0.030, 0.040), (0.030, 0.012), (-0.030, -0.014), (0.028, -0.040)]]),
        (1.148, [[(-0.032, -0.038), (-0.032, 0.036), (0.032, 0.036), (0.032, -0.038)]]),
    ]
    cz = []
    for y, linie in znaki:
        for L in linie:
            # każda prosta kreska osobno: na ostrym zakręcie jeden pasek składał się na siebie (odwrócone ściany)
            for (z0, y0), (z1, y1) in zip(L[:-1], L[1:]):
                P = [(1.06, y + y0 + (y1 - y0) * t, z0 + (z1 - z0) * t) for t in (0.0, 0.5, 1.0)]
                cz.append(W.prega(P, [0.012] * 3, "runa", rzut=W.na_przedramie, off=0.006, wys=0.008, ile=5, T=0.85))
    c.para("Runy {}", "LowerArm", *cz)


# =========================================================================== ogon z płomieniem
def _jezyk(P, a, b=None, T=None):
    return B.rura(P, a, b, "plomien", seg=12, ile=12, kap=(0.8, 0.0), T=T)


def _ogon(c):
    gora = [(0.74, 0.262, -1.045), (0.850, 0.350, -1.050), (0.925, 0.500, -1.030), (0.940, 0.660, -0.990),
            (0.915, 0.800, -0.955)]
    W.ogon_koci(c, r=(0.072, 0.064, 0.060, 0.058, 0.062, 0.058, 0.055), gora=gora)

    def T(V, N):                                              # prawie biały środek, fiolet na czubkach i brzegach
        d = np.hypot((V[:, 0] - 0.91) / 0.20, (V[:, 1] - 0.93) / 0.27)
        return np.clip(1.02 - 0.78 * gl(d, 0.25, 1.15), 0, 1)
    cz = [_jezyk([(0.915, 0.735, -0.965), (0.915, 0.86, -0.945), (0.895, 1.02, -0.915), (0.875, 1.17, -0.885),
                  (0.915, 1.30, -0.865), (0.985, 1.43, -0.845)], [0.055, 0.170, 0.160, 0.105, 0.060, 0.004],
                 [0.055, 0.170, 0.155, 0.100, 0.055, 0.004], T),
          _jezyk([(0.90, 0.80, -0.955), (0.825, 0.93, -0.955), (0.785, 1.06, -0.955), (0.800, 1.22, -0.945)],
                 [0.06, 0.092, 0.055, 0.003], [0.060, 0.095, 0.055, 0.003], T),
          _jezyk([(0.93, 0.80, -0.955), (1.03, 0.90, -0.93), (1.085, 1.01, -0.92), (1.085, 1.14, -0.91)],
                 [0.06, 0.085, 0.048, 0.003], [0.055, 0.072, 0.042, 0.003], T)]
    o = np.array([0.915, 0.76, -0.955])
    for k in cz:
        k.V = o + (k.V - o) * np.array([1.14, 1.04, 0.80]) - np.array([0, 0, 0.035])   # płasko: szata Maga w czarach
    c.dodaj("Ogon plomien", "TailTip", *cz)


def zbuduj():
    c = B.Cialo()
    c.dodaj("Glowa", "Head", *W.cofnij([B._czaszka()]))
    _twarz(c)
    _wlosy(c)
    _uszy(c)
    B._tulow(c)
    for nazwa in ("Lapa", "Lapka"):                           # łapy i dłonie ciemniejsze
        for s in ("L", "P"):
            for k in c.s["%s|%s" % (nazwa, s)]["cz"]:
                if k.kolor == "futro":
                    k.kolor = "lapy"
                elif k.kolor == "ucho":
                    k.kolor = "mordka"
    _runy(c)
    _ogon(c)
    return c
