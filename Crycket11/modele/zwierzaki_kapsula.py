# -*- coding: utf-8 -*-
"""Kapsuła z piłki (ikony 1–2 w rzędzie 3 arkusza gra4_ikony) i znak zapytania na sylwetkę zwierzaka.

    blender -b --factory-startup --python-exit-code 1 --python Crycket11/modele/zwierzaki_kapsula.py -- [--plansza <folder poza repo>]
Wynik: Zwierzaki/Dane/kapsula.luau (średnica 1, łaty jak w Siatki.pilka: zwykłą piłkę można podmienić bez skoku) i znak.luau.
Kości kapsuły: Dol (miska), GoraL, GoraP (połówki wieka na zawiasach po bokach), Pas (złota obręcz), Zamek (medal z łapką, przód −Z).
"""
import math
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
import numpy as np  # noqa: E402
import zwierzaki_bryly as B  # noqa: E402
from zwierzaki_bryly import S, bryla, el, hexy, kreska, lancuch, latka, luk, mix, surowa  # noqa: E402

BIEL, SZEW, LATA = "FFF6E2", "96604A", "4A2428"
ZLO, ZLO_J, ZLO_C = "FFB92E", "FFDD78", "D98A1C"
PHI = (1 + math.sqrt(5)) / 2
IKO = []
for a in (-1, 1):
    for b in (-PHI, PHI):
        IKO += [(0, a, b), (a, b, 0), (b, 0, a)]
IKO = np.array(IKO) / math.sqrt(1 + PHI * PHI)
KR = [(i, j) for i in range(12) for j in range(i + 1, 12) if IKO[i] @ IKO[j] > 0.4]
SC = [(i, j, k) for i, j in KR for k in range(j + 1, 12) if IKO[i] @ IKO[k] > 0.4 and IKO[j] @ IKO[k] > 0.4]
SZESC = np.array([(IKO[i] + IKO[j] + IKO[k]) / np.linalg.norm(IKO[i] + IKO[j] + IKO[k]) for i, j, k in SC])


def laty(P):
    d = P / np.maximum(np.linalg.norm(P, axis=1, keepdims=True), 1e-9)
    return ((d @ IKO.T).max(1) / 2.327 - (d @ SZESC.T).max(1) / 2.267) * 1.2


def wytnij(b, ktore):
    c = b.V[b.T].mean(1)
    m = ktore(c)
    k = B.Bryla(b.V, b.N, b.T[m], BIEL)
    k.K, k.barwy = b.K[m], b.barwy
    return k


def rura(pkt, r, barwa, seg=5):
    p = np.array(pkt, float)
    st = np.gradient(p, axis=0)
    st /= np.linalg.norm(st, axis=1, keepdims=True)
    n = p / np.linalg.norm(p, axis=1, keepdims=True)  # od środka kuli
    n -= st * (n * st).sum(1, keepdims=True)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    b = np.cross(st, n)
    V, N, C, T = [], [], [], []
    for i in range(len(p)):
        for q in range(seg):
            f = q / seg * 2 * math.pi
            k = n[i] * math.cos(f) + b[i] * math.sin(f)
            V.append(p[i] + k * r)
            N.append(k)
            C.append(mix(hexy(barwa), hexy(ZLO_J), max(0, k[1]) * 0.8))
    for i in range(len(p) - 1):
        for q in range(seg):
            j = (q + 1) % seg
            T += [(i * seg + q, i * seg + seg + q, i * seg + j), (i * seg + j, i * seg + seg + q, i * seg + seg + j)]
    V, N, T = np.array(V), np.array(N), np.array(T)
    if (np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) * N[T[:, 0]]).sum() < 0:
        T = T[:, ::-1]
    w = surowa(V, T, barwa, N)
    w.barwy = [np.array(C)]
    return w


def kapsula():
    z = B.Zwierz("kapsula", 1.0, "8C7FD0", 0.30)
    kula = el((0, 0, 0), 0.5)
    b = bryla(kula, 560, BIEL, [(lambda P: P[:, 1], BIEL), (lambda P: np.minimum(P[:, 0], P[:, 1] + 1e-4), BIEL), (laty, LATA)], gest=40)
    wn = el((0, 0, 0), 0.45)
    w = bryla(wn, 190, "B8701E", [(lambda P: P[:, 1], "C98226"), (lambda P: np.minimum(P[:, 0], P[:, 1] + 1e-4), "C98226")], gest=30)
    w.T, w.N = w.T[:, ::-1], -w.N  # wnętrze patrzy do środka
    z.kosc("Dol", "", (0, 0, 0))
    z.kosc("Glowa", "Dol", (0, 0, 0))  # pusta: Zwierz.gotowe pyta o głowę
    czesci = {"Dol": lambda c: c[:, 1] < 0, "GoraL": lambda c: (c[:, 1] > 0) & (c[:, 0] < 0), "GoraP": lambda c: (c[:, 1] > 0) & (c[:, 0] > 0)}
    z.kosc("GoraL", "Dol", (-0.5, 0, 0))
    z.kosc("GoraP", "Dol", (0.5, 0, 0))
    for n, f in czesci.items():
        z.daj(n, wytnij(b, f), wytnij(w, f))
    for i, j in KR:  # szwy między sześciokątami
        s0, s1 = [h for h in SZESC if h @ IKO[i] > 0.7 and h @ IKO[j] > 0.7]
        m = (IKO[i] + IKO[j]) / 2
        u = np.linspace(0, 1, 400)[:, None]
        u = u[np.argmax(laty((IKO[i] - m) * u + m) > 0)] + 0.01  # szew kończy się na brzegu ciemnej łaty
        a, c = (IKO[i] - m) * u + m, (IKO[j] - m) * u + m
        a, c = a / np.linalg.norm(a) * 0.5, c / np.linalg.norm(c) * 0.5
        k = kreska(kula, [a, (a + c) / 2, c], 0.016, SZEW, 0.0022, konce=1)
        for n, f in czesci.items():
            q = wytnij(k, f)
            if len(q.T):
                z.daj(n, q)
    r = 0.476
    z.daj("Dol", rura([(math.cos(f) * r, -0.004, math.sin(f) * r) for f in np.linspace(0, 2 * math.pi, 25)], 0.030, ZLO))
    for q, n in ((-1, "GoraL"), (1, "GoraP")):
        z.daj(n, rura([(q * math.sin(f) * r, 0.012, math.cos(f) * r) for f in np.linspace(0, math.pi, 13)], 0.028, ZLO))
        z.daj(n, rura([(q * 0.014, math.sin(f) * 0.468, math.cos(f) * 0.468) for f in np.linspace(0, math.pi, 15)], 0.024, ZLO))
    # pas: dwie wypukłe obręcze
    z.kosc("Pas", "Dol", (0, 0, 0))
    pr = [(0.485, -0.125, ZLO_C), (0.532, -0.115, ZLO), (0.550, -0.066, ZLO_J), (0.533, -0.016, ZLO_C), (0.533, 0.016, ZLO_C), (0.550, 0.066, ZLO_J), (0.532, 0.115, ZLO), (0.485, 0.125, ZLO)]
    V, N, C, T, seg = [], [], [], [], 30
    for i in range(seg):
        f = i / seg * 2 * math.pi
        for q, (rr, y, k) in enumerate(pr):
            d = np.array(pr[min(q + 1, 7)][:2]) - np.array(pr[max(q - 1, 0)][:2])
            V.append((math.cos(f) * rr, y, math.sin(f) * rr))
            N.append(np.array((math.cos(f) * d[1], -d[0], math.sin(f) * d[1])) / np.hypot(*d))
            C.append(hexy(k))
        for q in range(7):
            a, c = i * 8 + q, (i + 1) % seg * 8 + q
            T += [(a, a + 1, c), (a + 1, c + 1, c)]
    p = surowa(V, T, ZLO, N)
    if (np.cross(p.V[p.T[:, 1]] - p.V[p.T[:, 0]], p.V[p.T[:, 2]] - p.V[p.T[:, 0]]) * p.N[p.T[:, 0]]).sum() < 0:
        p.T = p.T[:, ::-1]
    p.barwy = [np.array(C)]
    z.daj("Pas", p)
    # zamek: medal z łapką
    z.kosc("Zamek", "Dol", (0, 0, -0.55))

    def walec(R, h, f):
        def g(P):
            q = np.stack([np.hypot(P[:, 0], P[:, 1]) - R + f, np.abs(P[:, 2]) - h + f], 1)
            return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - f
        return S(g, (-R, -R, -h), (R, R, h))
    m = walec(0.205, 0.045, 0.03).tr((0, 0, -0.555))
    m2 = walec(0.158, 0.02, 0.012).tr((0, 0, -0.598))
    z.daj("Zamek", bryla(m, 150, ZLO, gest=34), bryla(m2, 110, ZLO_J, gest=34))
    for x, y, rx, ry, k in ((0, -0.035, 0.070, 0.055, 0), (-0.092, 0.018, 0.026, 0.034, 24), (-0.036, 0.072, 0.027, 0.037, 8), (0.036, 0.072, 0.027, 0.037, -8), (0.092, 0.018, 0.026, 0.034, -24)):
        z.daj("Zamek", latka(m2, (x, y, -0.70), rx, ry, "9A5A1C", 0.003, 10, kat=k))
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


def main():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    cel = os.path.join(os.path.dirname(TU), "zrodla", "wspolne", "Zwierzaki", "Dane")
    for f in (kapsula, znak):
        z = f()
        w = z.gotowe()
        w = {k: x for k, x in w.items() if len(x[3])}
        txt, il = B.luau(z, w)
        open(os.path.join(cel, z.id + ".luau"), "w", encoding="utf-8", newline="\n").write(txt.replace("zwierzaki.py", "zwierzaki_kapsula.py"))
        print("ZWIERZ", z.id, "trojkatow", il, "znakow", len(txt), {k: len(x[3]) for k, x in w.items()}, flush=True)
        if "--plansza" in a:
            mt = B.scena(500, 500)
            B.slonce((-0.5, 0.9, -0.9), 2.2)
            B.wstaw(w, z, mt, (0, 0, 0), 0)
            B.kamera((-1.5, 1.6, -8.5), (0, 0.5, 0), 1.5)
            B.zdjecie(os.path.join(a[a.index("--plansza") + 1], z.id + ".png"))


main()
