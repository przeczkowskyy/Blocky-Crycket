# -*- coding: utf-8 -*-
"""9 bramek do treningu (kolejność jak w Katalog.BRAMKI). Otwarta strona w +Z, y = 0 na ziemi, ok. 7 × 4,5 × 2,5 studa."""
import math
import random
from mathutils import Vector as V
from bryly import Model, superelipsa, luk, TAU

X, ZP, ZT, ZD, H, HT = 3.15, 1.05, -0.60, -1.20, 4.0, 3.45


def rogi(s):
    """bok s (−1/1): przód dół, przód góra, tył góra, tył dół."""
    return V((s * X, 0.2, ZP)), V((s * X, H, ZP)), V((s * X, HT, ZT)), V((s * X, 0.2, ZD))


def netka(m, A, B, C, D, nu, nv, szer, barwa, neon=False, skos=False):
    """siatka rozpięta na czworokącie A→B (u), A→D (v); paski widoczne z obu stron."""
    A, B, C, D = map(V, (A, B, C, D))
    P = lambda u, v: A.lerp(B, u).lerp(D.lerp(C, u), v)
    n = (B - A).cross(D - A).normalized()
    linie = []
    if skos:
        for k in range(1, nu + nv):
            s = k / nu  # u + v·nv/nu = s
            a = nv / nu
            v0, v1 = max(0, (s - 1) / a), min(1, s / a)
            if v1 - v0 > 0.04:
                linie.append(((s - a * v0, v0), (s - a * v1, v1)))
                linie.append(((1 - s + a * v0, v0), (1 - s + a * v1, v1)))
    else:
        linie += [((i / nu, 0), (i / nu, 1)) for i in range(1, nu)]
        linie += [((0, k / nv), (1, k / nv)) for k in range(1, nv)]
    for a, b in linie:
        m.pasek([P(*a), P(*b)], szer, n, barwa, neon=neon)


def netki(m, barwa, szer=0.07, nu=10, nv=6, neon=False, skos_bok=False, skos_tyl=False, boki=(-1, 1)):
    netka(m, (-X, HT, ZT), (X, HT, ZT), (X, 0.2, ZD), (-X, 0.2, ZD), nu, nv, szer, barwa, neon, skos_tyl)  # tył
    netka(m, (-X, H, ZP), (X, H, ZP), (X, HT, ZT), (-X, HT, ZT), nu, 3, szer, barwa, neon, skos_tyl)  # dach
    for s in boki:
        a, b, c, d = rogi(s)
        netka(m, a, d, c, b, 3 if not skos_bok else 4, 6 if not skos_bok else 8, szer, barwa, neon, skos_bok)


def drogi():
    """wszystkie belki ramy jako pary punktów."""
    out = {"poprzeczka": ((-X, H, ZP), (X, H, ZP)), "tyl_gora": ((-X, HT, ZT), (X, HT, ZT)), "tyl_dol": ((-X, 0.2, ZD), (X, 0.2, ZD))}
    for s, n in ((-1, "L"), (1, "P")):
        a, b, c, d = rogi(s)
        out.update({"slup" + n: ((s * X, 0.0, ZP), b), "dach" + n: (b, c), "skos" + n: (c, d), "dol" + n: (a, d)})
    return out


def opaska(m, a, b, u, r, dl, barwa, bok=8, kosc=None):
    """krótki pierścień na belce a→b w miejscu u."""
    a, b = V(a), V(b)
    k = (b - a).normalized()
    p = a.lerp(b, u)
    m.rura([p - k * dl / 2, p, p + k * dl / 2], lambda q: r * (1.0 if q in (0, 1) else 1.1), barwa, bok=bok, konce=False)
    n = k.orthogonal().normalized()
    w = k.cross(n)
    for s in (-1, 1):
        pkt = [p + k * s * dl / 2 + (n * math.cos(TAU * j / bok) + w * math.sin(TAU * j / bok)) * r for j in range(bok)]
        m.dodaj(pkt, [(0, j, j + 1) for j in range(1, bok - 1)], barwa, strona=lambda _, s=s: k * s)


# ----------------------------------------------------------------
def bramka01(m):
    D, D2, L, SZ, T = "8A4E22", "6E3A18", "B5732F", "E9BD74", "D9AE68"
    los = random.Random(3)
    netki(m, T, szer=0.10, nu=9, nv=5)
    for n, (a, b) in drogi().items():
        a, b = V(a), V(b)
        k = (b - a).normalized()
        a2, b2 = a - k * 0.3, b + k * 0.3
        if n.startswith("slup"):
            a2, b2 = a, b + V((0, 0.45, 0))
        r = 0.27 if n.startswith("slup") or n == "poprzeczka" else 0.17
        P = [a2.lerp(b2, i / 4) + V((los.uniform(-.05, .05), los.uniform(-.05, .05), los.uniform(-.05, .05))) for i in range(5)]
        m.rura(P, lambda q, r=r: r * (1.05 - 0.12 * math.sin(q * 9)), D if r > 0.2 else D2, bok=7)
        if r > 0.2:  # jasny przekrój pnia na końcu
            m.kula(tuple(b2 + (b2 - a2).normalized() * 0.12), (r * 0.8, r * 0.8, r * 0.8) if False else r * 0.72, L, seg=7, pas=3)
    for s in (-1, 1):
        a, b, c, d = rogi(s)
        m.rura([a + V((0, 0.1, 0)), c + V((0, -0.2, 0))], 0.14, D, bok=6)
        m.rura([(s * X, 1.6, ZP), (s * (X + 0.32), 2.05, ZP + 0.05)], lambda q: 0.13 - 0.06 * q, D, bok=5)
        for y in (H - 0.02, 0.45):
            for dy in (-0.13, 0.13):
                m.rura([(s * X + px, y + dy + 0.05 * px, ZP + pz) for px, pz in superelipsa(8, 0.32, 0.32, 2)] + [(s * X + 0.32, y + dy, ZP)], 0.075, SZ, bok=4, konce=False)


def bramka02(m):
    K, KC, KJ, TA, T = "D9984F", "B87636", "E8B46A", "B9BCC8", "D6A560"
    netki(m, T, szer=0.08, nu=8, nv=5, boki=(1,))
    d = drogi()
    for n, (a, b) in d.items():
        r = 0.27 if n.startswith("slup") or n == "poprzeczka" else 0.18
        m.rura([a, b], r, K, bok=9)
    for n, us in (("poprzeczka", (0.07, 0.36, 0.64, 0.93)), ("slupL", (0.1, 0.82)), ("slupP", (0.1, 0.82))):
        for u in us:
            opaska(m, *d[n], u, 0.31, 0.38, TA, bok=9)
    for x, z in ((-X, ZT), (X, ZT)):
        m.kula((x, HT, z), 0.27, TA, seg=8, pas=5)
    # tekturowa ściana z lewej
    a, b, c, dd = rogi(-1)
    ob = [(-ZP, 0.05), (-ZP, H - 0.15), (-ZT, HT - 0.05), (-ZD + 0.15, 0.05)]
    m.plyta(ob, (-X - 0.1, 0, 0), (0, 0, -1), (0, 1, 0), 0.26, KJ, faza=0.05)
    m.plyta([(-0.95, 0.1), (-0.85, 1.7), (1.25, 1.55), (1.3, 0.1)], (-X - 0.22, 0, 0), (0, 0, -1), (0, 1, 0), 0.12, KC, faza=0.03)
    for y, z, kat in ((2.5, 0.55, 8), (1.55, -0.45, -12), (0.45, 0.2, 5)):
        m.pudlo((-X - 0.3, y, z), (0.06, 0.34, 0.72), "F2D9A4", f=0.02, obr=(kat, 0, 0))


def bramka03(m):
    B, T, S = "FFFBF2", "D2CEC8", "EAE4DA"
    netki(m, T, szer=0.05, nu=13, nv=8)

    def rog(p, q, r):
        p, q, r = V(p), V(q), V(r)
        a, c = q + (p - q).normalized() * 0.5, q + (r - q).normalized() * 0.5
        return [a.lerp(q, t).lerp(q.lerp(c, t), t) for t in (0, 0.25, 0.5, 0.75, 1)]
    L0, L1, P1, P0 = (-X, 0.2, ZP), (-X, H, ZP), (X, H, ZP), (X, 0.2, ZP)
    m.rura([L0] + rog(L0, L1, P1) + rog(L1, P1, P0) + [P0], 0.28, B, bok=12)
    for s in (-1, 1):
        a, b, c, d = rogi(s)
        m.rura([b] + rog(b, c, d) + rog(c, d, a) + [a], 0.19, B, bok=9)
    for y, z in ((0.2, ZD), (HT, ZT)):
        m.rura([(-X, y, z), (X, y, z)], 0.15, S, bok=8)


def bramka04(m):
    R, C, Z, Z2, T = "FF2FC8", "1FE6FF", "3A2A55", "55407A", "4E4684"
    netki(m, T, szer=0.07, nu=12, nv=7, skos_bok=True, skos_tyl=True)
    d = drogi()

    def neon(n, c, r, u0=0.0, u1=1.0):
        a, b = map(V, d[n])
        m.rura([a.lerp(b, u0), a.lerp(b, u1)], r, c, bok=9, neon=True)
    for n in ("slupL", "slupP"):
        neon(n, R, 0.22)
    neon("poprzeczka", C, 0.22, 0, 0.5)
    neon("poprzeczka", R, 0.22, 0.5, 1)
    for s in "LP":
        for n in ("dach", "skos", "dol"):
            neon(n + s, C, 0.14)
    neon("tyl_dol", R, 0.12)
    neon("tyl_gora", Z2, 0.001) if False else m.rura(list(d["tyl_gora"]), 0.12, Z2, bok=6)
    for s in (-1, 1):
        x = s * X
        m.rura([(x, H - 0.55, ZP), (x, H - 0.08, ZP), (x - s * 0.12, H, ZP), (x - s * 0.6, H, ZP)], 0.33, Z, bok=9)
        m.rura([(x, 0.0, ZP), (x, 0.6, ZP)], 0.34, Z, bok=9)
        opaska(m, *d["slup" + ("L" if s < 0 else "P")], 0.5, 0.29, 0.3, Z2)
        m.kula((x, 0.22, ZD), 0.24, Z, seg=8, pas=5)
    opaska(m, *d["poprzeczka"], 0.5, 0.31, 0.45, Z2)


def bramka05(m):
    L, L2, J, SN, T = "9CDCFF", "74C4F4", "CDF0FF", "FFFFFF", "DDF4FF"
    los = random.Random(5)
    netki(m, T, szer=0.07, nu=10, nv=6)
    obr = lambda: (0, los.uniform(-6, 6), los.uniform(-3, 3))
    for s in (-1, 1):
        for k in range(3):  # trzy duże, obłe bryły lodu na słup
            m.blok((s * X + los.uniform(-.05, .05), 0.62 + k * 1.24, ZP), (1.02 - 0.04 * k, 1.34, 0.96), (L, L2, J)[(k + (s > 0)) % 3], obr=obr(), seg=10, pas=7)
        a, b, c, d = rogi(s)
        for z, y, gr in ((0.18, 0.40, 1.0), (-0.78, 0.36, 0.92)):
            m.blok((s * X, y, z), (0.70 * gr, 0.88 * gr, 1.02), (J, L2)[int(z > 0)], obr=(0, los.uniform(-7, 7), 0), seg=10, pas=6)
        for p, q in ((b, c), (c, d)):
            m.rura([p, q], 0.19, L, bok=8)
    for k in range(5):
        m.blok((-2.52 + k * 1.26, H + 0.06, ZP), (1.36, 0.96, 0.98), (J, L, L2)[k % 3], obr=obr(), seg=10, pas=7)
    m.rura([(-X, HT, ZT), (X, HT, ZT)], 0.16, L, bok=7)
    for x0, x1 in ((-3.62, -0.95), (0.55, 3.62)):  # gruby śnieg
        n = 7
        m.rura([(x0 + (x1 - x0) * i / n, H + 0.56 + 0.06 * (i % 2), ZP + 0.04) for i in range(n + 1)], lambda q: 0.27 + 0.17 * math.sin(math.pi * q) ** 0.6 + 0.04 * math.sin(q * 19), SN, bok=9)
        for i in range(3):  # nawisy
            x = x0 + (x1 - x0) * (i + 0.5) / 3
            m.kula((x, H + 0.44, ZP + 0.40), (0.46, 0.22 + 0.07 * (i % 2), 0.24), SN, seg=8, pas=5)
    for x, dl in ((-2.95, 0.55), (-2.25, 0.85), (-1.5, 0.45), (-0.45, 0.35), (0.35, 0.60), (1.2, 0.90), (2.1, 0.50), (2.8, 0.70)):  # sople
        m.rura([(x, H - 0.30, ZP + 0.45), (x, H - 0.30 - dl * 0.55, ZP + 0.47), (x, H - 0.30 - dl, ZP + 0.47)], lambda q: 0.14 * (1 - q) + 0.012, "F0FCFF", bok=6)


def bramka06(m):
    D, D2, D3, T, MT, FL, PA = "6A5248", "54403A", "7E6254", "D8AE6C", "AEB4C4", "3A2A2E", "F2D9B0"
    netki(m, T, szer=0.10, nu=9, nv=5)
    d = drogi()
    for n, (a, b) in d.items():
        a, b = V(a), V(b)
        if n == "poprzeczka":
            continue
        r = 0.36 if n.startswith("slup") else 0.22
        m.rura([a, a.lerp(b, 0.5) + V((0.03, 0, 0.03)), b], r, D if n.startswith("slup") else D2, bok=4)
    m.pudlo((0, H + 0.02, ZP), (7.25, 0.62, 0.66), D3, f=0.09, obr=(0, 0, 0.6))
    for x, y, dl in ((-1.8, H + 0.14, 1.9), (1.4, H - 0.10, 2.4), (0.2, H + 0.18, 1.0)):
        m.pudlo((x, y, ZP + 0.33), (dl, 0.05, 0.04), D2, f=0.012)
    for s in (-1, 1):
        m.kula((s * 2.95, H + 0.02, ZP + 0.34), (0.16, 0.16, 0.10), MT, seg=8, pas=4)
        for x, y in ((s * (X - 0.08), 2.6), (s * (X + 0.1), 1.0)):
            m.pudlo((x, y, ZP + 0.27), (0.05, 1.0, 0.04), D2, f=0.012, obr=(0, 0, 4 * s))
    m.rura([(-0.75, H, ZP), (-0.75, 5.55, ZP)], 0.11, D3, bok=6)
    m.kula((-0.75, 5.62, ZP), 0.17, PA, seg=7, pas=4)
    fl = [(0, 0.45), (0.5, 0.58), (1.1, 0.42), (1.75, 0.52), (1.55, 0.18), (1.9, -0.05), (1.6, -0.2), (1.8, -0.48), (1.1, -0.40), (0.5, -0.55), (0, -0.45)]
    m.plyta(fl, (-0.68, 4.95, ZP), (1, 0, 0), (0, 1, 0), 0.10, FL, faza=0.025)
    for du, dw, ru, rw in ((0, -0.12, 0.2, 0.16), (-0.25, 0.1, 0.075, 0.09), (-0.09, 0.21, 0.075, 0.09), (0.09, 0.21, 0.075, 0.09), (0.25, 0.1, 0.075, 0.09)):
        m.kula((0.12 + du, 4.95 + dw, ZP + 0.05), (ru, rw, 0.045), PA, seg=7, pas=3)


def bramka07(m):
    R, B, L, T = "FF4C9E", "FFF6FB", "FFD9EC", "FF8CC4"
    netki(m, T, szer=0.065, nu=10, nv=6, skos_bok=True)

    def cukierek(P, r, bok, n):
        """słupek w skośne paski: każda ścianka dzieli się przekątną wzdłuż spirali, więc barwa po trójkątach daje gładką granicę."""
        P = [V(p) for p in P]
        dl = [0]
        for a, b in zip(P, P[1:]):
            dl.append(dl[-1] + (b - a).length)
        Q = []
        for i in range(n + 1):
            s = dl[-1] * i / n
            k = max(j for j in range(len(P) - 1) if dl[j] <= s + 1e-6)
            Q.append(P[k].lerp(P[k + 1], (s - dl[k]) / (dl[k + 1] - dl[k])))
        przed = len(m.powloki)
        m.rura(Q, r, B, bok=bok)
        kol = m.powloki[przed][3]
        for q in range((n + 2) * bok * 2):  # pierścienie (z zaokrąglonymi końcami) × boki × 2 trójkąty
            i, j, tr = q // (2 * bok), (q // 2) % bok, q % 2
            if (i - j + tr) % 6 < 3:
                kol[q] = R
    for s in (-1, 1):
        a, b, c, d = rogi(s)
        cukierek([(s * X, 0.0, ZP), b], 0.37, 12, 19)
        cukierek([b, b.lerp(c, 0.5) + V((0, 0.25, 0)), c, c.lerp(d, 0.3) + V((0, 0, -0.1)), d, a], 0.22, 6, 26)
    m.rura([(-X, HT, ZT), (X, HT, ZT)], 0.16, L, bok=8)
    m.rura([(-X, 0.2, ZD), (X, 0.2, ZD)], 0.16, R, bok=8)
    m.rura([(-X - 0.2 + (2 * X + 0.4) * i / 14, H + 0.10 + 0.05 * math.sin(i * 1.9), ZP) for i in range(15)], lambda q: 0.47 + 0.05 * math.sin(q * 19), L, bok=12)
    for x, dl in ((-2.75, 0.75), (-1.75, 0.35), (-0.7, 0.60), (0.55, 0.30), (1.5, 0.85), (2.65, 0.45)):
        m.rura([(x, H, ZP + 0.36), (x, H - 0.28 - dl * 0.4, ZP + 0.41), (x, H - 0.28 - dl * 0.8, ZP + 0.41), (x, H - 0.28 - dl, ZP + 0.41)], lambda q: 0.2 - 0.06 * math.sin(math.pi * q) + 0.035 * q ** 2, L, bok=9)


def bramka08(m):
    Z, J, C, T, CZ, NB = "F5AE14", "FFD654", "D98C08", "F2B830", "F0386A", "3AA8FF"
    netki(m, T, szer=0.065, nu=10, nv=6, skos_bok=True)
    d = drogi()
    for n, (a, b) in d.items():
        r = 0.27 if n.startswith("slup") or n == "poprzeczka" else 0.16
        m.rura([a, b], r, Z, bok=8 if r > 0.2 else 5)
    for s in (-1, 1):
        x = s * X
        for y, r in ((0.18, 0.40), (0.55, 0.34), (H - 0.62, 0.34), (H, 0.40)):
            opaska(m, (x, y - 1, ZP), (x, y + 1, ZP), 0.5, r, 0.26, J, bok=7)
        m.kula((x, H + 0.34, ZP), 0.27, J, seg=7, pas=4)
        # zawijas przy narożniku
        P = []
        for i in range(9):
            a = math.radians(-90 + i * 48)
            r = 0.40 * (1 - i / 12)
            P.append((x - s * (0.95 - r * math.cos(a)), H + 0.55 + r * math.sin(a), ZP))
        m.rura([(x - s * 1.9, H + 0.26, ZP), (x - s * 1.35, H + 0.2, ZP)] + P, lambda q: 0.14 * (1 - 0.45 * q), J, bok=5)
    m.rura([(-1.5, H + 0.34, ZP), (1.5, H + 0.34, ZP)], 0.15, J, bok=8)
    kor = [(-0.85, 0), (0.85, 0), (1.0, 1.0), (0.48, 0.52), (0, 1.22), (-0.48, 0.52), (-1.0, 1.0)]
    m.plyta(kor, (0, H + 0.45, ZP), (1, 0, 0), (0, 1, 0), 0.34, Z, faza=0.06)
    m.pudlo((0, H + 0.56, ZP), (1.82, 0.26, 0.44), J, f=0.08)
    for x, y in ((-1.0, 1.0), (0, 1.22), (1.0, 1.0)):
        m.kula((x, H + 0.45 + y + 0.08, ZP), 0.17, J, seg=6, pas=4)
    for x, c, r in ((-0.5, NB, 0.11), (0, CZ, 0.16), (0.5, NB, 0.11)):
        m.kula((x, H + 0.57, ZP + 0.22), (r, r, r * 0.6), c, seg=6, pas=3)


def smoczek(m, pkt, promien, bok, grzbiet, brzuch, ku):
    """ciało smoka: łuski w szachownicę, a ściany patrzące ku `ku(p)` są brzuchem w pomarańczowe pasy."""
    P = [V(p) for p in pkt]
    przed = len(m.powloki)
    m.rura(P, promien, "000000", bok=bok, konce=True)
    klucz, v, tri, kol = m.powloki[przed]
    for n, (a, b, c) in enumerate(tri):
        s = (v[a] + v[b] + v[c]) / 3
        i = min(range(len(P)), key=lambda i: (P[i] - s).length)
        nrm = (v[b] - v[a]).cross(v[c] - v[a]).normalized()
        if nrm.dot(ku(P[i]).normalized()) > 0.62:
            kol[n] = brzuch[i % 2]
        else:
            kol[n] = grzbiet[(n // 2 + (n // (2 * bok))) % 2]


def bramka09(m):
    S, S2, S3, O, O2, N, RO, OK = "3A2832", "57363E", "241820", "F2620C", "FF9416", "FF5A00", "FFC22A", "FFE23A"
    netki(m, N, szer=0.08, nu=9, nv=5, neon=True)
    d = drogi()
    for n, (a, b) in d.items():
        if n != "poprzeczka":
            m.rura([a, b], 0.20 if n.startswith("slup") else 0.17, S3, bok=6)
    Y = H + 0.05

    def splot(s, y0, y1, faza, n=14):
        """spirala wokół słupka: od dołu (y0) do góry (y1)."""
        out = []
        for i in range(n):
            u = i / (n - 1)
            a = faza + u * TAU * 1.5
            out.append(V((s * X + 0.27 * math.cos(a), y0 + (y1 - y0) * u, ZP + 0.27 * math.sin(a))))
        return out
    lewy = splot(-1, 0.38, 3.65, math.radians(90))
    prawy = splot(1, 0.38, 3.65, math.radians(90))[::-1]
    ogon = [V(p) for p in ((-1.45, 0.14, ZP + 1.15), (-1.95, 0.18, ZP + 1.0), (-2.45, 0.24, ZP + 0.72), (-2.95, 0.30, ZP + 0.55))]
    gora = [V(p) for p in ((-X + 0.1, Y - 0.12, ZP), (-2.3, Y + 0.14, ZP), (-1.45, Y + 0.02, ZP), (-0.6, Y + 0.12, ZP - 0.05), (0.6, Y + 0.12, ZP - 0.05),
                            (1.45, Y + 0.02, ZP), (2.3, Y + 0.14, ZP), (X - 0.1, Y - 0.12, ZP))]
    koniec = [V(p) for p in ((2.95, 0.30, ZP + 0.55), (2.45, 0.24, ZP + 0.78), (1.95, 0.22, ZP + 0.82))]
    cialo = ogon + lewy + gora + prawy + koniec
    ku = lambda p: V((-p.x * 0.35, 2.0 - p.y if p.y > 3 else 0.0, 1.0))
    smoczek(m, cialo, lambda q: 0.09 + 0.27 * min(1.0, q / 0.14) if q < 0.9 else 0.36 - 1.2 * (q - 0.9), 8, (S, S2), (O, O2), ku)
    m.rura([(-1.45, 0.14, ZP + 1.15), (-1.15, 0.30, ZP + 1.22), (-0.95, 0.55, ZP + 1.20)], lambda q: 0.09 - 0.07 * q, O, bok=6)  # grot ogona
    # grzbiet: rząd zaokrąglonych płetw na poprzeczce i po zewnętrznej stronie słupków
    ob = [(-0.25, -0.1), (-0.14, 0.2), (0.05, 0.36), (0.15, 0.32), (0.16, 0.12), (0.26, -0.1)]
    for x, y, kat in ((-2.6, Y + 0.50, 14), (-1.85, Y + 0.44, 2), (1.85, Y + 0.44, -2), (2.6, Y + 0.50, -14),
                      (-X - 0.62, 3.0, 80), (X + 0.62, 3.0, -80), (-X - 0.62, 1.9, 90), (X + 0.62, 1.9, -90), (-X - 0.62, 0.85, 100), (X + 0.62, 0.85, -100)):
        a = math.radians(kat)
        m.plyta(ob, (x, y, ZP), (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), 0.2, O, prosta=True)
    # łuski: jasne romby na grzbiecie
    for x in (-2.55, -1.55, 1.55, 2.55):
        for y, z in ((Y + 0.30, ZP + 0.25), (Y + 0.12, ZP + 0.37)):
            m.plyta([(0, 0.15), (-0.17, 0), (0, -0.13), (0.17, 0)], (x + (0.3 if z > ZP + 0.3 else 0), y, z - (0.06 if z > ZP + 0.3 else 0)), (1, 0, 0), (0, 0.9, -0.45 if y > Y + 0.2 else -0.1), 0.07, S2, prosta=True)
    # wielka głowa leżąca na poprzeczce
    y = H + 0.28

    def glowa(c, r, barwa, seg=14, pas=9, neon=False):
        m.kula(c, r, barwa, seg=seg, pas=pas, neon=neon)
    glowa((0, y + 0.34, ZP + 0.14), (1.10, 0.82, 0.72), S, 14, 8)
    # pysk: obły, wysunięty do przodu i lekko w dół
    pier = []
    for z, w, gh, gd, cy in ((0.45, 0.82, 0.46, 0.34, 0.16), (0.85, 0.66, 0.34, 0.28, 0.08), (1.20, 0.58, 0.30, 0.24, 0.0), (1.48, 0.52, 0.28, 0.20, -0.04), (1.66, 0.34, 0.18, 0.13, -0.05)):
        pier.append([V((px, y + cy + pz * (gh if pz > 0 else gd), ZP + z)) for px, pz in superelipsa(14, w, 1.0, 2.6)])
    m.loft(pier, S)
    glowa((0, y - 0.34, ZP + 0.92), (0.54, 0.20, 0.62), O, 10, 6)  # żuchwa
    for s in (-1, 1):
        glowa((s * 0.27, y + 0.24, ZP + 1.50), (0.16, 0.13, 0.14), S2, 7, 5)
        glowa((s * 0.29, y + 0.28, ZP + 1.62), (0.06, 0.05, 0.04), S3, 6, 4)
        glowa((s * 0.56, y + 0.56, ZP + 0.66), (0.30, 0.23, 0.17), OK, 10, 6, True)
        glowa((s * 0.52, y + 0.55, ZP + 0.83), (0.06, 0.16, 0.05), S3, 6, 4)
        m.rura([(s * 1.00, y + 0.90, ZP + 0.52), (s * 0.55, y + 0.84, ZP + 0.80), (s * 0.16, y + 0.62, ZP + 0.78)], lambda q: 0.17 - 0.06 * q, S2, bok=6)  # brwi
        m.rura([(s * 0.58, y + 0.90, ZP + 0.02), (s * 1.02, y + 1.38, ZP - 0.16), (s * 1.10, y + 1.90, ZP - 0.30), (s * 0.94, y + 2.32, ZP - 0.28), (s * 0.72, y + 2.55, ZP - 0.20)],
               lambda q: 0.29 * (1 - 0.82 * q), RO, bok=7)
        m.rura([(s * 0.92, y + 0.36, ZP + 0.20), (s * 1.34, y + 0.48, ZP + 0.05), (s * 1.58, y + 0.78, ZP - 0.05)], lambda q: 0.22 * (1 - 0.8 * q), O, bok=7)  # ucho-płetwa
        for x, z, dl in ((0.38, 1.46, 0.26), (0.54, 1.05, 0.20)):
            m.rura([(s * x, y - 0.10, ZP + z), (s * x, y - 0.10 - dl, ZP + z + 0.03)], lambda q: 0.085 * (1 - q) + 0.008, "FFF4DA", bok=6)
    for k, (yy, z) in enumerate(((1.20, 0.02), (1.06, -0.36), (0.80, -0.56))):
        m.plyta(ob, (0, y + yy, ZP + z), (0, -0.4 * k, -1 + 0.3 * k), (0, 1, 0.4 * k), 0.2, O, prosta=True)


BRAMKI = {"bramka%02d" % i: f for i, f in enumerate((bramka01, bramka02, bramka03, bramka04, bramka05, bramka06, bramka07, bramka08, bramka09), 1)}


def zrob(ident):
    m = Model()
    BRAMKI[ident](m)
    return m
