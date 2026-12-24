# -*- coding: utf-8 -*-
"""SET LIONHEART — kształty liczone w Pythonie (typ części „siatka”, zob. klaty_nowe_blender.py). Status: propozycja.

Zamknięte bryły z tonem palety na każdej ścianie, bez decymacji (Decimate łamał miękkie formy na fasetki):
  kosmyk      — pulchna, wygięta kępka włosów: ciemniejsza nasada, jaśniejsze końce, pasmo światła na grzbiecie;
  bryla_obla  — zaokrąglona bryła pod grzywą (zamyka prześwity między kępkami);
  maska       — twarz hełmu: dziób, łuk brwiowy, policzki i wypukła krawędź otworu, z jednego płata;
  futro       — pierścień białego futra z obłych pagórków na wspólnym wałku (nie sznur kulek);
  obrecz_pasa — pas z rantem i wpuszczonym, ciemnym wierzchem.
Układ danych jak w zbroje_gladkie.py: świat kota w spoczynku, studa, +X lewa strona kota, +Y góra, +Z przód."""
import math

import numpy as np


def _n(v):
    v = np.asarray(v, float)
    d = np.linalg.norm(v)
    return v / d if d > 1e-9 else v


def siatka(S, v, f, t, **kw):
    cz = {"typ": "siatka", "siatka": S, "v": np.round(np.asarray(v, float), 4).tolist(), "f": [list(map(int, q)) for q in f],
          "t": list(t), "bez_decymacji": True}
    cz.update(kw)
    return cz


def lustro(cz):
    """Odbicie części „siatka” w X."""
    c = dict(cz)
    c["v"] = [[-p[0], p[1], p[2]] for p in cz["v"]]
    c["f"] = [list(f[::-1]) for f in cz["f"]]
    return c


# =========================================================================== kępka włosów
_GORA5 = ((-1.0, 0.0), (-0.64, 0.74), (-0.15, 1.0), (0.23, 0.98), (0.68, 0.72), (1.0, 0.0))    # wąskie pasmo światła obok środka
_GORA3 = ((-1.0, 0.0), (0.0, 1.0), (1.0, 0.0))
_SPOD1 = ((0.0, -0.5),)


def kosmyk(S, p0, pc, p1, N0, w, g, tony, ile=6, drobny=False, nasada=0.20, koniec=0.86, pasmo=True):
    """Kępka od nasady p0 przez punkt wygięcia pc do końca p1 (krzywa Béziera). N0 = kierunek „na zewnątrz” (grzbiet),
    w = pół szerokości, g = wysokość grzbietu; tony = (nasada, środek, światło). `drobny` — mniej ścian (ozdoby)."""
    p0, pc, p1, N0 = (np.asarray(v, float) for v in (p0, pc, p1, N0))
    gora, spod = (_GORA3 if drobny else _GORA5), _SPOD1
    prz = np.array(gora + spod)
    k = len(prz)
    tt = np.array([0.0, 0.16, 0.36, 0.57, 0.77, 0.92]) if ile == 6 else np.linspace(0.0, 0.88, ile)
    fw = np.interp(tt, [0, 0.16, 0.36, 0.57, 0.77, 0.92, 1], [0.74, 0.94, 1.0, 0.88, 0.60, 0.28, 0.0])
    fg = np.interp(tt, [0, 0.16, 0.36, 0.57, 0.77, 0.92, 1], [0.60, 0.95, 1.0, 0.90, 0.68, 0.38, 0.0])
    V = []
    for t, a, b in zip(tt, fw, fg):
        P = (1 - t) ** 2 * p0 + 2 * t * (1 - t) * pc + t * t * p1
        T = _n(2 * (1 - t) * (pc - p0) + 2 * t * (p1 - pc))
        A = _n(np.cross(N0, T))
        B = np.cross(T, A)
        zw = float(np.interp(t, [0.0, 0.16, 0.36, 0.60, 0.77, 0.92], [0.05, 0.05, 1.0, 0.9, 0.7, 0.05]))    # pasmo światła: szpic z obu stron
        for m, (x, y) in enumerate(prz):
            if not drobny and m in (2, 3):
                x = 0.05 + (x - 0.05) * zw
            V.append(P + A * (x * a * w) + B * (y * b * g))
    F, Tn = [], []
    ng = len(gora) - 1
    srodek = (2,) if ng == 5 else (0,)
    ciemny, sredni, jasny = tony

    def ton(t, j):
        if j >= ng:
            return ciemny
        if t < nasada:
            return ciemny
        if t > koniec or (pasmo and j in srodek and t > nasada):
            return jasny
        return sredni
    for i in range(len(tt) - 1):
        tm = (tt[i] + tt[i + 1]) / 2
        for j in range(k):
            j2 = (j + 1) % k
            F.append([i * k + j, i * k + j2, (i + 1) * k + j2, (i + 1) * k + j])
            Tn.append(ton(tm, j))
    V.append(p1)
    q, o = len(V) - 1, (len(tt) - 1) * k
    for j in range(k):
        F.append([o + j, o + (j + 1) % k, q])
        Tn.append(ton(0.96, j))
    V.append(p0 - _n(pc - p0) * g * 0.3)
    q = len(V) - 1
    for j in range(k):
        F.append([(j + 1) % k, j, q])
        Tn.append(ciemny)
    return siatka(S, V, F, Tn)


def bryla_obla(S, c, r, ton, n=2.4, segm=18, pier=9, spod=None, przytnij=None):
    """Superelipsoida o środku c i promieniach r = (rx, ry, rz); `przytnij(P)` może przesunąć punkty (np. wciąć przód)."""
    V, F, T = [], [], []
    e = 2.0 / n

    def pw(x):
        return math.copysign(abs(x) ** e, x)
    for i in range(1, pier):
        a = -math.pi / 2 + math.pi * i / pier
        for j in range(segm):
            b = 2 * math.pi * j / segm
            V.append([c[0] + r[0] * pw(math.cos(a)) * pw(math.cos(b)), c[1] + r[1] * pw(math.sin(a)),
                      c[2] + r[2] * pw(math.cos(a)) * pw(math.sin(b))])
    V += [[c[0], c[1] - r[1], c[2]], [c[0], c[1] + r[1], c[2]]]
    if przytnij:
        V = [przytnij(p) for p in V]
    for i in range(pier - 2):
        for j in range(segm):
            j2 = (j + 1) % segm
            F.append([i * segm + j, (i + 1) * segm + j, (i + 1) * segm + j2, i * segm + j2])
            T.append(spod if spod and i < 2 else ton)
    d, g = len(V) - 2, len(V) - 1
    o = (pier - 2) * segm
    for j in range(segm):
        j2 = (j + 1) % segm
        F += [[j, j2, d], [o + j2, o + j, g]]
        T += [spod or ton, ton]
    return siatka(S, V, F, T)


# =========================================================================== twarz hełmu
class Czolo:
    """Przednia powierzchnia hełmu: superelipsa w poziomie (a, b, n), głębokość b zależna od wysokości."""

    def __init__(self, a=1.26, n=6.0, b_dol=0.84, b_gora=0.88, y0=2.75, y1=3.05, cz=0.0):
        self.a, self.n, self.b0, self.b1, self.y0, self.y1, self.cz = a, n, b_dol, b_gora, y0, y1, cz

    def z(self, x, y):
        u = np.clip((y - self.y0) / (self.y1 - self.y0), 0.0, 1.0)
        b = self.b0 + (self.b1 - self.b0) * u * u * (3 - 2 * u)
        c = np.clip(np.abs(x) / self.a, 0.0, 0.9995)
        return self.cz + b * (1 - c ** self.n) ** (1 / self.n)

    def pkt(self, x, y, h=0.0):
        e = 2e-3
        dx = (self.z(x + e, y) - self.z(x - e, y)) / (2 * e)
        N = _n([-dx, 0.0, 1.0])
        return np.array([x, y, self.z(x, y)]) + N * h


def _linia(pkt, ile):
    """Gładka krzywa przez punkty (x, y) z `ile` próbkami po długości."""
    from scipy.interpolate import PchipInterpolator
    P = np.array(pkt, float)
    s = np.concatenate([[0.0], np.cumsum(np.maximum(1e-6, np.linalg.norm(np.diff(P, axis=0), axis=1)))])
    return PchipInterpolator(s / s[-1], P), s / s[-1]


def maska(S, pow_, otwor, brzeg, ton="z", jasny="zj", rowek="zc", ciemny="zd", grub=0.09, gesto=2, dziob=0.11):
    """Płat twarzy hełmu (obie połowy) między krawędzią otworu a brzegiem zewnętrznym; `otwor` i `brzeg` to tak samo liczne
    listy (x, y) od środka dzioba do dołu policzka po stronie +X. Przekrój: wypukły rant przy otworze, ciemny rowek,
    gładka płyta (podwójna linia z ikony)."""
    n = len(otwor)
    u = np.linspace(0, n - 1, (n - 1) * gesto + 1)
    from scipy.interpolate import PchipInterpolator
    I = PchipInterpolator(np.arange(n), np.array(otwor, float))(u)
    O = PchipInterpolator(np.arange(n), np.array(brzeg, float))(u)
    I = np.concatenate([(I[1:] * [-1, 1])[::-1], I])
    O = np.concatenate([(O[1:] * [-1, 1])[::-1], O])
    m = len(I)
    # (odległość od otworu w studach albo ułamek od brzegu, wysokość, ton pasa za tym punktem)
    prof = [(0.0, 0.50, jasny), (0.02, 1.15, jasny), (0.085, 1.15, rowek), (0.103, 0.78, ton), (0.125, 0.92, ton)]
    V, rzad = [], []
    for i in range(m):
        d = O[i] - I[i]
        L = max(1e-6, float(np.linalg.norm(d)))
        w = [(min(0.7, s / L), h) for s, h, _t in prof] + [(0.0, 0.0)] * 0
        w += [(max(w[-1][0], 1 - 0.07 / L), 0.98), (1.0, 0.62)]
        r = []
        for v, h in w:
            q = I[i] + d * v
            garb = dziob * max(0.0, 1.0 - abs(q[0]) / 0.17) * float(np.clip((3.22 - q[1]) / 0.25, 0.0, 1.0))
            V.append(pow_.pkt(q[0], q[1], grub * h + garb * 0.45))
            r.append(len(V) - 1)
        for v in (1.0, 0.0):                                       # spód płata
            q = I[i] + d * v
            V.append(pow_.pkt(q[0], q[1], 0.0))
            r.append(len(V) - 1)
        rzad.append(r)
    ile = len(rzad[0])
    pas = [t for _s, _h, t in prof] + [jasny, ciemny, ciemny, jasny]
    pas = pas[:ile]
    F, T = [], []
    for i in range(m - 1):
        for j in range(ile):
            j2 = (j + 1) % ile
            F.append([rzad[i][j], rzad[i + 1][j], rzad[i + 1][j2], rzad[i][j2]])
            T.append(pas[j])
    F += [rzad[0][:], rzad[-1][::-1]]
    T += [ciemny, ciemny]
    return siatka(S, V, F, T)


def pierscien(S, p, R, z, rz, rr, ton, jasny, ciemny, n=32, segm=8, **kw):
    """Zamknięta obręcz bez szwu na licu tarczy; p(x, y, z) = układ tarczy, rz × rr = półosie przekroju."""
    V, F, T = [], [], []
    for i in range(n):
        k = 2 * math.pi * i / n
        for j in range(segm):
            q = 2 * math.pi * (j + 0.5) / segm
            r = R + rr * math.cos(q)
            V.append(p(r * math.cos(k), r * math.sin(k), z + rz * math.sin(q)))
    for i in range(n):
        for j in range(segm):
            i2, j2 = (i + 1) % n, (j + 1) % segm
            F.append([i * segm + j, i2 * segm + j, i2 * segm + j2, i * segm + j2])
            ny = math.sin(2 * math.pi * (i + 0.5) / n) * math.cos(2 * math.pi * (j + 1) / segm)
            T.append(jasny if ny > 0.45 else (ciemny if ny < -0.45 else ton))
    return siatka(S, V, F, T, **kw)


# =========================================================================== futro
def futro(S, c, os_, r1, r2, r, lob=0.35, ile=9, rzedy=(35.0, -38.0), segm=30, prz=8, tony=("wj", "w", "wd"), skos=0.0,
          faza=0.0, rnd=None):
    """Pierścień futra: wałek o promieniu r wokół elipsy (r1, r2) w płaszczyźnie prostopadłej do `os_` („x” albo „y”),
    z dwoma rzędami obłych pagórków (`lob` = wysokość pagórka jako część r). Jedna zamknięta bryła."""
    c = np.asarray(c, float)
    os_ = {"x": (np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0])),
           "y": (np.array([0, 1.0, 0]), np.array([1.0, 0, 0]), np.array([0, 0, 1.0]))}[os_]
    N, E1, E2 = os_
    obw = 2 * math.pi * math.sqrt((r1 * r1 + r2 * r2) / 2)
    krok = obw / ile
    gorki = []
    for q, psi in enumerate(rzedy):
        for i in range(ile):
            skala = 1.0 if rnd is None else rnd.uniform(0.86, 1.14)
            gorki.append(((i + (0.5 if q % 2 else 0.0) + faza) / ile * 2 * math.pi, math.radians(psi), skala))
    V, F, T = [], [], []
    for i in range(segm):
        th = 2 * math.pi * i / segm
        P = c + E1 * (r1 * math.cos(th)) + E2 * (r2 * math.sin(th))
        E = _n(E1 * (r2 * math.cos(th)) + E2 * (r1 * math.sin(th)))
        for j in range(prz):
            psi = 2 * math.pi * j / prz
            h = 0.0
            for g_th, g_psi, sk in gorki:
                d1 = (((th - g_th + math.pi) % (2 * math.pi)) - math.pi) * obw / (2 * math.pi)
                d2 = (((psi - g_psi + math.pi) % (2 * math.pi)) - math.pi) * r
                ro = krok * 0.60 * sk
                h = max(h, 1.0 - (d1 * d1 + d2 * d2 * 0.7) / (ro * ro))
            h = math.sqrt(max(0.0, h))
            R = r * (0.66 + (lob + 0.12) * h)
            V.append(P + (E * math.cos(psi) + N * math.sin(psi)) * R + N * (skos * math.cos(th)))
    j_, b_, d_ = tony
    for i in range(segm):
        i2 = (i + 1) % segm
        for j in range(prz):
            jj = (j + 1) % prz
            F.append([i * prz + j, i2 * prz + j, i2 * prz + jj, i * prz + jj])
            th, psi = 2 * math.pi * (i + 0.5) / segm, 2 * math.pi * (j + 0.5) / prz      # ton z wałka, nie z pagórków: bez łat
            ny = float((_n(E1 * (r2 * math.cos(th)) + E2 * (r1 * math.sin(th))) * math.cos(psi) + N * math.sin(psi))[1])
            T.append(j_ if ny > 0.30 else (d_ if ny < -0.62 else b_))
    return siatka(S, V, F, T)


# =========================================================================== pas
def obrecz_pasa(S, a, b, cz, n, prof, segm=36):
    """Pas z profilu [(cofnięcie od obwodu, y, ton ściany za punktem)] od środka spodu do środka wierzchu."""
    V, F, T = [], [], []
    e = 2.0 / n

    def pw(x):
        return math.copysign(abs(x) ** e, x)
    for d, y, _t in prof:
        for j in range(segm):
            k = 2 * math.pi * (j + 0.5) / segm
            V.append([(a - d) * pw(math.cos(k)), y, cz + (b - d) * pw(math.sin(k))])
    for i in range(len(prof) - 1):
        for j in range(segm):
            j2 = (j + 1) % segm
            F.append([i * segm + j, (i + 1) * segm + j, (i + 1) * segm + j2, i * segm + j2])
            T.append(prof[i][2])
    F += [list(range(segm)), [(len(prof) - 1) * segm + j for j in range(segm)][::-1]]
    T += [prof[0][2], prof[-1][2]]
    return siatka(S, V, F, T)
