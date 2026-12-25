# -*- coding: utf-8 -*-
"""Gładkie bryły zwierzaków (Blender 5, w tle): kształt jest funkcją odległości, więc części zlewają się miękko,
a normalne liczą się wprost z funkcji i model wygląda gładko także przy małej liczbie trójkątów.

Układ jak w Roblox: X w prawo, Y w górę, przód −Z, studa. Strona L to lewa strona zwierzaka (−X).
Kolejność: funkcja → gęsta siatka → Decimate (Blender) → powrót wierzchołków na powierzchnię → cięcie po masce barwy.
Masek nie maluje się po wierzchołkach: trójkąty są przecinane, dlatego granice barw są ostre.
"""
import math

import bpy
import numpy as np

ZN = 90  # ile znaków alfabetu ma zapis danych


def hexy(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def mix(a, b, x):
    return a + (b - a) * x


def obrot(rx, ry, rz):
    """jak CFrame.Angles, stopnie"""
    a, b, c = (math.radians(q) for q in (rx, ry, rz))
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return X @ Y @ Z


# =========================================================================== funkcje odległości
class S:
    def __init__(self, f, lo, hi):
        self.f, self.lo, self.hi = f, np.array(lo, float), np.array(hi, float)

    def __call__(self, P):
        return self.f(P)

    def plus(self, o, k=0.0):
        def f(P):
            a, b = self.f(P), o.f(P)
            if k <= 0:
                return np.minimum(a, b)
            h = np.maximum(k - np.abs(a - b), 0) / k
            return np.minimum(a, b) - h * h * k / 4
        return S(f, np.minimum(self.lo, o.lo), np.maximum(self.hi, o.hi))

    def iloczyn(self, g, k=0.0):
        g = g.f if isinstance(g, S) else g

        def f(P):
            a, b = self.f(P), g(P)
            if k <= 0:
                return np.maximum(a, b)
            h = np.maximum(k - np.abs(a - b), 0) / k
            return np.maximum(a, b) + h * h * k / 4
        return S(f, self.lo, self.hi)

    def minus(self, o, k=0.0):
        return self.iloczyn(lambda P: -o.f(P), k)

    def grubiej(self, d):
        return S(lambda P: self.f(P) - d, self.lo - d, self.hi + d)

    def tr(self, p=(0, 0, 0), rot=(0, 0, 0), s=(1, 1, 1)):
        """kształt zbudowany w zerze → miejsce w zwierzaku (skala, obrót, przesunięcie)"""
        R, p, s = obrot(*rot), np.array(p, float), np.array(s if hasattr(s, "__len__") else (s,) * 3, float)
        w = np.array([[x, y, z] for x in (self.lo[0], self.hi[0]) for y in (self.lo[1], self.hi[1]) for z in (self.lo[2], self.hi[2])])
        w = (w * s) @ R.T + p
        return S(lambda P: self.f(((P - p) @ R) / s) * s.min(), w.min(0), w.max(0))

    def lustro(self):
        """odbicie na drugą stronę"""
        m = np.array([-1, 1, 1])
        return S(lambda P: self.f(P * m), np.array([-self.hi[0], self.lo[1], self.lo[2]]), np.array([-self.lo[0], self.hi[1], self.hi[2]]))

    def grad(self, P, e=0.002):
        g = np.stack([self.f(P + d) - self.f(P - d) for d in np.eye(3) * e], 1)
        return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)

    def rzut(self, P, ile=5):
        P = np.array(P, float)
        for _ in range(ile):
            d, n = self.f(P), self.grad(P)
            pr = (self.f(P + n * 0.004) - self.f(P - n * 0.004)) / 0.008  # funkcje są przybliżone, więc krok dzielimy przez nachylenie
            P = P - n * np.clip(d / np.clip(pr, 0.25, 4), -0.12, 0.12)[:, None]
        return P

    def traf(self, o, d):
        """pierwszy punkt powierzchni na promieniu"""
        o, d = np.array(o, float), np.array(d, float)
        d = d / np.linalg.norm(d)
        t = np.linspace(0, 8, 1600)
        f = self.f(o + t[:, None] * d)
        i = np.argmax(f < 0)
        assert f[i] < 0, "promień nie trafia"
        a, b = t[max(0, i - 1)], t[i]
        for _ in range(20):
            m = (a + b) / 2
            if self.f((o + m * d)[None])[0] < 0:
                b = m
            else:
                a = m
        return o + a * d

    def przod(self, x, y):
        return self.traf((x, y, -4), (0, 0, 1))


def el(c, r, rot=(0, 0, 0)):
    r = np.array(r if hasattr(r, "__len__") else (r,) * 3, float)

    def f(P):
        q = P / r
        a, b = np.linalg.norm(q, axis=1), np.linalg.norm(q / r, axis=1)
        return np.where(a < 1e-6, -r.min(), a * (a - 1) / np.maximum(b, 1e-9))
    return S(f, -r, r).tr(c, rot)


def kap(a, b, ra, rb):
    a, b = np.array(a, float), np.array(b, float)
    ba = b - a

    def f(P):
        h = np.clip((P - a) @ ba / max(ba @ ba, 1e-9), 0, 1)
        return np.linalg.norm(P - a - h[:, None] * ba, axis=1) - (ra + (rb - ra) * h)
    m = max(ra, rb)
    return S(f, np.minimum(a, b) - m, np.maximum(a, b) + m)


def lancuch(pkt, r, k=0.04):
    s = kap(pkt[0], pkt[1], r[0], r[1])
    for i in range(1, len(pkt) - 1):
        s = s.plus(kap(pkt[i], pkt[i + 1], r[i], r[i + 1]), k)
    return s


def luk(pkt, n):
    """gładka krzywa przez punkty (Catmull–Rom)"""
    p = np.array(pkt, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    w = []
    for t in np.linspace(0, len(pkt) - 1, n):
        i = min(int(t), len(pkt) - 2)
        x = t - i
        a, b, c, d = p[i:i + 4]
        w.append(0.5 * (2 * b + (c - a) * x + (2 * a - 5 * b + 4 * c - d) * x * x + (3 * b - a - 3 * c + d) * x ** 3))
    return np.array(w)


def klocek(r, f):
    """prostopadłościan o półwymiarach r, zaokrąglony o f, w zerze"""
    r = np.array(r, float)

    def g(P):
        q = np.abs(P) - (r - f)
        return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - f
    return S(g, -r, r)


def obrecz(R, a, b, sz=1.0):
    """pierścień wokół osi Y; a: połowa grubości w bok, b: w pionie, sz: spłaszczenie wzdłuż Z"""
    def g(P):
        q = np.hypot(P[:, 0], P[:, 2] / sz) - R
        d = np.hypot(q / a, P[:, 1] / b)
        return (d - 1) * min(a, b)
    return S(g, (-R - a, -b, (-R - a) * sz), (R + a, b, (R + a) * sz))


def polprz(n, d):
    """wnętrze: n·p < d"""
    n = np.array(n, float)
    n = n / np.linalg.norm(n)
    return lambda P: P @ n - d


# =========================================================================== siatka
def _gesta(s, gest):
    lo, hi = s.lo - 0.03, s.hi + 0.03
    h = (hi - lo).max() / gest
    n = np.ceil((hi - lo) / h).astype(int) + 2
    os_ = [lo[i] + h * (np.arange(n[i]) - 0.5) for i in range(3)]
    G = np.stack(np.meshgrid(*os_, indexing="ij"), -1)
    F = s.f(G.reshape(-1, 3)).reshape(n)
    zn = F < 0
    kom = n - 1
    suma, ile = np.zeros((*kom, 3)), np.zeros(tuple(kom))
    rogi = [(0, 0), (0, 1), (1, 0), (1, 1)]
    for o in range(3):
        a, b = [q for q in range(3) if q != o]
        for i, j in rogi:
            od, do = [slice(0, -1)] * 3, [slice(0, -1)] * 3
            od[a] = do[a] = slice(i, n[a] - 1 + i)
            od[b] = do[b] = slice(j, n[b] - 1 + j)
            do[o] = slice(1, None)
            f0, f1 = F[tuple(od)], F[tuple(do)]
            m = (f0 < 0) != (f1 < 0)
            t = np.where(m, f0 / np.where(m, f0 - f1, 1), 0)
            p = G[tuple(od)] + (G[tuple(do)] - G[tuple(od)]) * t[..., None]
            suma += p * m[..., None]
            ile += m
    nr = -np.ones(tuple(kom), int)
    ma = ile > 0
    nr[ma] = np.arange(ma.sum())
    V = suma[ma] / ile[ma][:, None]
    Q = []
    for o in range(3):
        a, b = [(1, 2), (2, 0), (0, 1)][o]
        wyc = [slice(1, -1)] * 3
        wyc[o] = slice(0, -1)
        dru = list(wyc)
        dru[o] = slice(1, None)
        z0, z1 = zn[tuple(wyc)], zn[tuple(dru)]
        for m, odw in ((z0 & ~z1, False), (~z0 & z1, True)):
            I = np.argwhere(m)
            I[:, a] += 1
            I[:, b] += 1

            def kk(da, db):
                J = I.copy()
                J[:, a] -= da
                J[:, b] -= db
                return nr[J[:, 0], J[:, 1], J[:, 2]]
            q = np.stack([kk(1, 1), kk(0, 1), kk(0, 0), kk(1, 0)], 1)
            Q.append(q[:, ::-1] if odw else q)
    return V, np.concatenate(Q)


def _uprosc(V, F, ile, sym):
    me = bpy.data.meshes.new("t")
    me.from_pydata(V.tolist(), [], F.tolist())
    ob = bpy.data.objects.new("t", me)
    bpy.context.scene.collection.objects.link(ob)
    tr = ob.modifiers.new("t", "TRIANGULATE")
    tr.quad_method = "SHORTEST_DIAGONAL"
    d = ob.modifiers.new("d", "DECIMATE")
    d.ratio = min(1.0, ile / (2 * len(F)))
    d.use_symmetry, d.symmetry_axis = sym, "X"
    d.use_collapse_triangulate = True
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m = e.to_mesh()
    v = np.empty(len(m.vertices) * 3)
    m.vertices.foreach_get("co", v)
    m.calc_loop_triangles()
    t = np.empty(len(m.loop_triangles) * 3, np.int32)
    m.loop_triangles.foreach_get("vertices", t)
    e.to_mesh_clear()
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    return v.reshape(-1, 3), t.reshape(-1, 3).astype(int)


class Bryla:
    """trójkąty z barwą strefy: V, N (na wierzchołek), T (trójkąty), K (numer barwy trójkąta), barwy (napis hex albo funkcja (P, N) → RGB)"""

    def __init__(self, V, N, T, barwa):
        self.V, self.N, self.T, self.K, self.barwy = V, N, T, np.zeros(len(T), int), [barwa]
        self.s = None  # kształt, w którym chowają się cudze trójkąty


def bryla(s, ile, barwa, maski=(), sym=False, gest=44, wygladz=3):
    V, F = _gesta(s, gest)
    V, T = _uprosc(V, F, ile, sym)
    for _ in range(wygladz):  # równe trójkąty: krok ku średniej sąsiadów i powrót na powierzchnię
        su, il = np.zeros_like(V), np.zeros(len(V))
        for a, b in ((0, 1), (1, 2), (2, 0)):
            np.add.at(su, T[:, a], V[T[:, b]])
            np.add.at(su, T[:, b], V[T[:, a]])
            np.add.at(il, T[:, a], 1)
            np.add.at(il, T[:, b], 1)
        V = s.rzut(V + 0.35 * (su / np.maximum(il, 1)[:, None] - V), 2)
    V = s.rzut(V, 4)
    N = s.grad(V)
    if (np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) * N[T[:, 0]]).sum() < 0:
        T = T[:, ::-1]
    b = Bryla(V, N, T, barwa)
    b.s = s
    for f, k in maski:
        tnij(b, s, f, k)
    return b


def tnij(b, s, f, barwa):
    """tam, gdzie f(P) > 0, trójkąty dostają nową barwę; granica idzie dokładnie po f = 0"""
    b.barwy.append(barwa)
    nr = len(b.barwy) - 1
    V = b.V
    w = f(V)
    dl = np.full(len(V), 9.0)
    for a, c in ((0, 1), (1, 2), (2, 0)):
        L = np.linalg.norm(V[b.T[:, a]] - V[b.T[:, c]], axis=1)
        np.minimum.at(dl, b.T[:, a], L)
        np.minimum.at(dl, b.T[:, c], L)
    # wierzchołki leżące prawie na granicy przesuwamy na nią, żeby nie robić drzazg
    g = np.stack([f(V + d) - f(V - d) for d in np.eye(3) * 0.004], 1) / 0.008
    g -= (g * b.N).sum(1, keepdims=True) * b.N
    m = np.linalg.norm(g, axis=1)
    blisko = (np.abs(w) < 0.28 * dl * m) & (m > 1e-3)
    if blisko.any():
        q = V[blisko] - g[blisko] * (w[blisko] / m[blisko] ** 2)[:, None]
        V[blisko] = s.rzut(q, 3)
        w = f(V)
        w[blisko] = 0.0
        b.N = s.grad(V)
    zn = np.where(np.abs(w) < 1e-9, 0, np.sign(w)).astype(int)
    T, K, nowe, kr = [], [], [], {}

    def przeciecie(i, j):
        k = (min(i, j), max(i, j))
        if k not in kr:
            x = w[i] / (w[i] - w[j])
            kr[k] = len(V) + len(nowe)
            nowe.append(V[i] + (V[j] - V[i]) * x)
        return kr[k]
    for t, k in zip(b.T, b.K):
        z = zn[t]
        if (z >= 0).all() and (z > 0).any():
            T.append(tuple(t)); K.append(nr)
        elif (z <= 0).all():
            T.append(tuple(t)); K.append(k)
        else:
            t = list(t)
            if (z == 0).any():  # jeden wierzchołek na granicy, dwa po różnych stronach
                while zn[t[0]] != 0:
                    t = t[1:] + t[:1]
                p = przeciecie(t[1], t[2])
                T += [(t[0], t[1], p), (t[0], p, t[2])]
                K += [nr if zn[t[1]] > 0 else k, nr if zn[t[2]] > 0 else k]
            else:
                sam = 1 if (z > 0).sum() == 1 else -1
                while zn[t[0]] != sam:
                    t = t[1:] + t[:1]
                p, q = przeciecie(t[0], t[1]), przeciecie(t[0], t[2])
                a, c = (nr, k) if sam > 0 else (k, nr)
                T += [(t[0], p, q), (p, t[1], t[2]), (p, t[2], q)]
                K += [a, c, c]
    if nowe:
        b.V = np.vstack([V, s.rzut(np.array(nowe), 3)])
        b.N = s.grad(b.V)
    b.T, b.K = np.array(T), np.array(K)


def latka(s, c, rx, ry, barwa, off=0.012, seg=12, pier=((1.0, 0.0),), srodek=0.0, kat=0.0, ksztalt=None):
    """płaska albo wypukła plamka na powierzchni s. c: punkt przy powierzchni; pier: (część promienia, wysokość) od środka;
    barwa: hex albo funkcja (x, y w promieniach, x ku +X) → hex"""
    c = s.rzut(np.array([c], float), 6)[0]
    n = s.grad(c[None])[0]
    y = np.array([0, 1, 0.0]) if abs(n[1]) < 0.9 else np.array([0, 0, 1.0])
    y = y - n * (y @ n)
    y /= np.linalg.norm(y)
    x = np.cross(y, n)
    if x[0] < 0 and abs(n[0]) < 0.8:
        x = -x
    a = math.radians(kat)
    x, y = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a)
    P, H, B = [c], [srodek], [(0, 0)]
    for u, h in pier:
        for i in range(seg):
            f = 2 * math.pi * i / seg
            k = ksztalt(f) if ksztalt else 1.0
            B.append((u * k * math.cos(f), u * k * math.sin(f)))
            P.append(c + x * (rx * B[-1][0]) + y * (ry * B[-1][1]))
            H.append(h)
    P = s.rzut(np.array(P), 5)
    N = s.grad(P)
    V = P + N * (off + np.array(H))[:, None]
    T = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]
    for r in range(len(pier) - 1):
        a0, b0 = 1 + r * seg, 1 + (r + 1) * seg
        for i in range(seg):
            j = (i + 1) % seg
            T += [(a0 + i, b0 + i, b0 + j), (a0 + i, b0 + j, a0 + j)]
    T = np.array(T)
    m = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    if (m * N[T[:, 0]]).sum() < 0:
        T = T[:, ::-1]
    if len(pier) > 1:  # wypukła: normalne z kształtu
        M = np.zeros_like(V)
        m = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
        for q in range(3):
            np.add.at(M, T[:, q], m)
        N = M / np.maximum(np.linalg.norm(M, axis=1, keepdims=True), 1e-9)
    b = Bryla(V, N, T, barwa)
    if callable(barwa):
        b.barwy = [np.array([hexy(barwa(*q)) for q in B])]
    return b


def kreska(s, pkt, szer, barwa, off=0.012, konce=0.35, n=None):
    """wstążka po powierzchni: usta, szwy, pręgi. pkt: punkty przy powierzchni"""
    p = luk(pkt, n) if n else np.array(pkt, float)
    p = s.rzut(p, 6)
    N = s.grad(p)
    T0 = np.gradient(p, axis=0)
    b = np.cross(N, T0)
    b /= np.maximum(np.linalg.norm(b, axis=1, keepdims=True), 1e-9)
    w = np.full(len(p), szer / 2)
    w[0] *= konce
    w[-1] *= konce
    V = np.vstack([p + b * w[:, None], p - b * w[:, None]]) + np.vstack([N, N]) * off
    m = len(p)
    T = []
    for i in range(m - 1):
        T += [(i, i + 1, m + i), (i + 1, m + i + 1, m + i)]
    T = np.array(T)
    q = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    if (q * N[T[:, 0] % m]).sum() < 0:
        T = T[:, ::-1]
    return Bryla(V, np.vstack([N, N]), T, barwa)


def pas(s, pkt, szer, gr, barwa, zamk=False, n=None):
    """wypukła taśma leżąca na powierzchni s (opaska, złoty rant): 6 trójkątów na odcinek"""
    p = luk(pkt, n) if n else np.array(pkt, float)
    p = s.rzut(p, 6)
    M = s.grad(p)
    st = np.roll(p, -1, 0) - np.roll(p, 1, 0) if zamk else np.gradient(p, axis=0)
    b = np.cross(M, st)
    b /= np.linalg.norm(b, axis=1, keepdims=True)
    V, N = [], []
    for u, h, k in ((-1, -0.02, -0.9), (-0.62, gr, -0.45), (0.62, gr, 0.45), (1, -0.02, 0.9)):
        V.append(p + b * (u * szer / 2) + M * h)
        N.append(M * math.cos(k * 1.3) + b * math.sin(k * 1.3))
    m, T = len(p), []
    for i in range(m if zamk else m - 1):
        j = (i + 1) % m
        for q in range(3):
            T += [(q * m + i, q * m + j, q * m + m + i), (q * m + j, q * m + m + j, q * m + m + i)]
    V, N, T = np.vstack(V), np.vstack(N), np.array(T)
    if (np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) * N[T[:, 0]]).sum() < 0:
        T = T[:, ::-1]
    return Bryla(V, N, T, barwa)


def surowa(V, T, barwa, N=None):
    """gotowe trójkąty (stożki, papilotka, skrzydła)"""
    V, T = np.array(V, float), np.array(T, int)
    if N is None:
        N = np.zeros_like(V)
        m = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
        for q in range(3):
            np.add.at(N, T[:, q], m)
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    return Bryla(V, np.array(N, float), T, barwa)


def fib(n):
    """n równo rozłożonych kierunków"""
    i = np.arange(n) + 0.5
    y = 1 - 2 * i / n
    r = np.sqrt(1 - y * y)
    f = i * math.pi * (3 - math.sqrt(5))
    return np.stack([np.cos(f) * r, y, np.sin(f) * r], 1)


# =========================================================================== zwierzak: kości i zapis
class Zwierz:
    def __init__(self, id_, wys, cien="3A2A6A", ile_cienia=0.20):
        self.id, self.wys, self.cien, self.ile = id_, wys, hexy(cien), ile_cienia
        self.kosci, self.cz, self.stale = [], {}, set()

    def kosc(self, n, rodzic, p):
        self.kosci.append((n, rodzic, np.array(p, float)))
        self.cz.setdefault(n, [])

    def daj(self, kosc, *br):
        self.cz[kosc] += list(br)

    def gotowe(self):
        """{kosc: (V, N, C, T)} w skali docelowej; barwa dostaje miękki cień od spodu"""
        rodz = {n: r for n, r, _ in self.kosci}
        for n, br in self.cz.items():  # trójkąty schowane głęboko w innej bryle nie są potrzebne
            for b in br:
                chowa = [(o.s, 0.03) for o in br if o is not b and o.s]
                chowa += [(o.s, 0.09) for o in self.cz.get(rodz[n], ()) if o.s]
                if n == "Tulow":
                    chowa += [(o.s, 0.15) for o in self.cz["Glowa"] if o.s]
                for sd, gl in chowa:
                    m = (sd.f(b.V) < -gl)[b.T].all(1)
                    if m.any():
                        b.T, b.K = b.T[~m], b.K[~m]
            self.cz[n] = [b for b in br if len(b.T)]
        dol, gora = 9, -9
        for br in self.cz.values():
            for b in br:
                dol, gora = min(dol, b.V[:, 1].min()), max(gora, b.V[:, 1].max())
        k = self.wys / (gora - dol)
        w = {}
        for n, r, p in self.kosci:
            VV, NN, CC, TT, baza = [], [], [], [], 0
            for b in self.cz[n]:
                T = b.T
                para = np.stack([T.ravel(), np.repeat(b.K, 3)], 1)
                u, odw = np.unique(para, axis=0, return_inverse=True)
                P, N = b.V[u[:, 0]], b.N[u[:, 0]]
                C = np.zeros_like(P)
                for q, ba in enumerate(b.barwy):
                    m = u[:, 1] == q
                    if not m.any():
                        continue
                    if isinstance(ba, str):
                        C[m] = hexy(ba)
                    elif isinstance(ba, np.ndarray):
                        C[m] = ba[u[m, 0]]
                    else:
                        C[m] = ba(P[m], N[m])
                if n not in self.stale:
                    x = np.clip(0.42 - 0.75 * N[:, 1], 0, 1) * self.ile
                    x = x * np.clip(C.max(1) * 1.4, 0, 1)
                    C = C * (1 - x[:, None]) + (C * 0.45 + self.cien * 0.35) * x[:, None]
                VV.append((P - p) * k); NN.append(N); CC.append(C)
                TT.append(odw.reshape(-1, 3) + baza)
                baza += len(P)
            if VV:
                w[n] = (np.vstack(VV), np.vstack(NN), np.clip(np.vstack(CC), 0, 1), np.vstack(TT))
        self.k, self.dol = k, dol
        return w

    def staw(self, n):
        for a, r, p in self.kosci:
            if a == n:
                return (p - np.array([0, self.dol, 0])) * self.k
        raise KeyError(n)


def znaki(a):
    """liczby 0–89 → znaki bez „]”"""
    a = np.asarray(a, int).ravel()
    assert a.min() >= 0 and a.max() < ZN, (a.min(), a.max())
    a = a + 35
    a[a == 93] = 125
    return bytes(a.astype(np.uint8)).decode("ascii")


def koduj(V, N, C, T, zakres=2.5):
    q = np.clip(np.round((V + zakres) / (2 * zakres) * 8099), 0, 8099).astype(int)
    m = np.clip(np.round((N + 1) / 2 * 89), 0, 89).astype(int)
    c = np.clip(np.round(C * 89), 0, 89).astype(int)
    w = np.concatenate([np.stack([q[:, 0] // 90, q[:, 0] % 90, q[:, 1] // 90, q[:, 1] % 90, q[:, 2] // 90, q[:, 2] % 90], 1), m, c], 1)
    t = np.stack([T // 90, T % 90], -1).reshape(len(T), 6)
    return znaki(w), znaki(t)


def luau(z, w, opis="", zakres=2.5):
    il = sum(len(x[3]) for x in w.values())
    P = np.vstack([x[0] + z.staw(n) for n, x in w.items()])
    r = float(np.quantile(np.hypot(P[:, 0], P[:, 2]), 0.93))
    o = ["-- Wygenerowane przez Crycket11/modele/zwierzaki.py%s. Trójkątów: %d." % (opis, il),
         "-- v: 12 znaków na wierzchołek (położenie od stawu 3×2, normalna 3, barwa 3), t: 6 znaków na trójkąt. Czyta to Siatka.luau.",
         "return {", '\tid = "%s", wys = %.3f, r = %.3f, zakres = %s, trojkaty = %d,' % (z.id, z.wys, r, zakres, il), "\tkosci = {"]
    for n, ro, p in z.kosci:
        o.append('\t\t{ "%s", "%s", %.4f, %.4f, %.4f },' % (n, ro, *z.staw(n)))
    o += ["\t},", "\tsiatki = {"]
    for n, x in w.items():
        v, t = koduj(*x, zakres=zakres)
        o.append('\t\t{ kosc = "%s"%s, v = [[%s]], t = [[%s]] },' % (n, ", stale = true" if n in z.stale else "", v, t))
    o += ["\t},", "}"]
    return "\n".join(o) + "\n", il


# =========================================================================== podgląd w Blenderze
def scena(szer, wys):
    sc = bpy.context.scene
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = szer, wys
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    sc.eevee.taa_render_samples = 16
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.78, 0.76, 0.86, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.75
    mt = bpy.data.materials.new("barwy")
    mt.use_nodes = True
    n = mt.node_tree
    a = n.nodes.new("ShaderNodeVertexColor")
    a.layer_name = "Barwa"
    p = n.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.42
    n.links.new(a.outputs["Color"], p.inputs["Base Color"])
    return mt


def slonce(kier, moc):
    l = bpy.data.lights.new("s", "SUN")
    l.energy, l.angle = moc, 0.3
    o = bpy.data.objects.new("s", l)
    bpy.context.scene.collection.objects.link(o)
    from mathutils import Vector
    o.rotation_euler = Vector((kier[0], -kier[2], kier[1])).to_track_quat("Z", "Y").to_euler()


def wstaw(w, z, mt, miejsce, kat):
    """zwierzak do sceny Blendera (Roblox X,Y,Z → Blender X,−Z,Y); kat: obrót wokół osi pionowej"""
    c, s = math.cos(math.radians(kat)), math.sin(math.radians(kat))
    R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    for n, (V, N, C, T) in w.items():
        P, M = (V + z.staw(n)) @ R.T + np.array(miejsce), N @ R.T
        me = bpy.data.meshes.new(n)
        me.from_pydata(np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1).tolist(), [], T.tolist())
        me.polygons.foreach_set("use_smooth", [True] * len(T))
        me.normals_split_custom_set_from_vertices(np.stack([M[:, 0], -M[:, 2], M[:, 1]], 1).tolist())
        a = me.color_attributes.new("Barwa", "FLOAT_COLOR", "POINT")
        lin = np.where(C <= 0.04045, C / 12.92, ((C + 0.055) / 1.055) ** 2.4)
        a.data.foreach_set("color", np.concatenate([lin, np.ones((len(C), 1))], 1).astype(np.float32).ravel())
        me.materials.append(mt)
        ob = bpy.data.objects.new(n, me)
        bpy.context.scene.collection.objects.link(ob)


def kamera(oczy, cel, wielkosc):
    from mathutils import Vector
    c = bpy.data.cameras.new("k")
    c.type, c.ortho_scale = "ORTHO", wielkosc
    c.clip_end = 500
    o = bpy.data.objects.new("k", c)
    bpy.context.scene.collection.objects.link(o)
    a, b = Vector((oczy[0], -oczy[2], oczy[1])), Vector((cel[0], -cel[2], cel[1]))
    o.location = a
    o.rotation_euler = (a - b).to_track_quat("Z", "Y").to_euler()
    bpy.context.scene.camera = o


def zdjecie(plik):
    bpy.context.scene.render.filepath = plik
    bpy.context.scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
