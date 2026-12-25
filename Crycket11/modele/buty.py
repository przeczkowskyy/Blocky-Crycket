# -*- coding: utf-8 -*-
"""12 butów na PRAWĄ łapę kotka (kolejność jak w Katalog.BUTY). y = 0: spód podeszwy (korki pod spodem), x = z = 0: pod kostką.

Łapa kotka (DaneKota × 1.6): x ±0.40, y 0..0.29, z −1.08..0.30; goleń nad nią ±0.34 od y 0.26 do 0.74.
Sąsiednia noga: środek buta stoi 0.48 od osi kotka, więc po wewnętrznej stronie (−X) but kończy się na 0.475.
Szablon: pękaty nosek i cholewka z przekrojów po 20 punktów (17 przekrojów, gęściej na końcach), gruby kołnierz, gruba podeszwa z okrągłymi korkami.
"""
import math
import random
from mathutils import Vector as V
from bryly import Model, superelipsa, luk, TAU

SRX = 0.022  # środek buta lekko na zewnątrz
Y0 = 0.17    # dół cholewki (chowa się w podeszwie)
ZF, ZB = -1.24, 0.52


def _gl(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def profil(z):
    """pół szerokości, środek wysokości i pół wysokości (w górę, w dół) przekroju w miejscu z."""
    if z < -0.74:  # balonowy nosek
        k = max(0.0, 1 - ((-0.74 - z) / 0.50) ** 2.3) ** (1 / 2.3)
    elif z > 0.14:  # zaokrąglona pięta
        k = max(0.0, 1 - ((z - 0.14) / 0.38) ** 2.8) ** (1 / 2.8)
    else:
        k = 1.0
    gora = 0.70 - 0.07 * math.exp(-((z + 0.42) / 0.17) ** 2)  # lekkie przewężenie za noskiem
    cy = 0.39
    return 0.47 * k, cy, (gora - cy) * k, (cy - Y0 + 0.05) * k


def surf(z, a, d=0.0):
    """punkt na cholewce: a = kąt w przekroju (0 = bok zewnętrzny, 90 = grzbiet, 180 = bok wewnętrzny), d = odsunięcie."""
    w, cy, bg, bd = profil(z)
    t = math.radians(a)
    c, s = math.cos(t), math.sin(t)
    e = 3.0 if s < 0 else 2.35
    b = bg if s >= 0 else bd
    y = cy + math.copysign(abs(s) ** (2 / e), s) * (b + d)
    return V((SRX + math.copysign(abs(c) ** (2 / e), c) * (w + d), max(Y0, y), z))


def zewn(c):
    return V((c.x - SRX, c.y - 0.4, (c.z + 0.35) * 0.3))


def przekroje(n):
    return [ZF + (ZB - ZF) * (1 - math.cos(math.pi * (0.04 + 0.92 * i / (n - 1)))) / 2 for i in range(n)]


def lata(m, z0, z1, a0, a1, barwa, d=0.018, nz=2, na=8, neon=False):
    """łata na cholewce; z0/z1 mogą być funkcjami drugiej zmiennej."""
    def f(u, v):
        za = z0(v) if callable(z0) else z0
        zb = z1(v) if callable(z1) else z1
        return surf(za + (zb - za) * u, a0 + (a1 - a0) * v, d)
    m.siatka_uv(f, nz, na, barwa, zewn, neon=neon)


def cholewka(m, barwa, neon=False, N=20, M=17):
    """barwa: "RRGGBB" albo f(z, kąt)."""
    zs = przekroje(M)
    pier = [[surf(z, 360 * j / N - 90) for j in range(N)] for z in zs]
    f = barwa if not isinstance(barwa, str) else (lambda z, a: barwa)
    m.loft(pier, lambda i, j: f((zs[i] + zs[i + 1]) / 2, (360 * (j + 0.5) / N - 90) % 360), neon=neon)


def obrys(d):
    """zaokrąglony obrys podeszwy (x, z) z zapasem d."""
    out = []
    for i in range(11):  # nosek
        t = math.pi * i / 10
        c, s = math.cos(t), math.sin(t)
        out.append((math.copysign(abs(c) ** (2 / 2.3), c) * (0.47 + d), -0.74 - abs(s) ** (2 / 2.3) * (0.50 + d)))
    out += [(-0.47 - d, -0.42), (-0.47 - d, -0.12)]
    for i in range(9):  # pięta
        t = math.pi + math.pi * i / 8
        c, s = math.cos(t), math.sin(t)
        out.append((math.copysign(abs(c) ** (2 / 2.8), c) * (0.47 + d), 0.14 + abs(s) ** (2 / 2.8) * (0.38 + d)))
    out += [(0.47 + d, -0.12), (0.47 + d, -0.42)]
    return [(SRX + x, z) for x, z in out]


KORKI = ((0.25, -0.95), (-0.25, -0.95), (0.29, -0.52), (-0.29, -0.52), (0.27, 0.22), (-0.27, 0.22))


def podeszwa(m, barwa, y1=0.24, d=0.015, korki="", lugi=None, bok=8):
    pier = [[V((x, y, z)) for x, z in obrys(dd)] for y, dd in ((0.0, d - 0.055), (0.035, d - 0.008), (0.12, d), (y1 - 0.04, d - 0.006), (y1, d - 0.05))]
    m.loft(pier, barwa)
    if lugi:  # gruby bieżnik kalosza
        for z in (-0.98, -0.64, -0.30, 0.03, 0.34):
            for s in (-1, 1):
                m.loft([[V((SRX + s * 0.33 + px, y, z + pz)) for px, pz in superelipsa(8, r, r, 4, 0.5)] for y, r in ((-0.10, 0.09), (-0.07, 0.13), (0.05, 0.14))], lugi)
    else:
        for x, z in KORKI:
            pier = [[V((SRX + x + px, y, z + pz)) for px, pz in superelipsa(bok, r, r, 2)] for y, r in ((-0.115, 0.065), (-0.085, 0.105), (0.02, 0.115))]
            m.loft(pier, korki or barwa, dna=(True, False))


def _kolo(a, b, y, przech, n=20):
    return [V((SRX + px, y + przech * pz / b, 0.035 + pz)) for px, pz in superelipsa(n, a, b, 2.4)]


def kolnierz(m, y, barwa, r=0.09, a=0.40, b=0.40, n=20, bok=7):
    P = _kolo(a, b, y, 0.05, n)
    pkt, tri = [], []
    for i, p in enumerate(P):  # zamknięty obwarzanek: przekrój w płaszczyźnie promień–pion
        s = (P[(i + 1) % n] - P[i - 1]).normalized()
        u = V((0, 1, 0)) - s * s.y
        u.normalize()
        w = s.cross(u)
        pkt += [p + (w * math.cos(TAU * j / bok) + u * math.sin(TAU * j / bok)) * r for j in range(bok)]
    for i in range(n):
        for j in range(bok):
            a0, a1 = i * bok + j, i * bok + (j + 1) % bok
            b0, b1 = ((i + 1) % n) * bok + j, ((i + 1) % n) * bok + (j + 1) % bok
            tri += [(a0, a1, b1), (a0, b1, b0)]
    m.dodaj(pkt, tri, barwa)


def komin(m, barwa, gora=0.86, rant="", wnetrze="3A2A3C", a=0.41, b=0.41, r=0.09, neon=False, obwodka=True):
    """krótka cholewka wokół kostki z grubym miękkim kołnierzem i otworem na goleń."""
    n = 20
    m.loft([_kolo(a * k, b * k, yy, pr, n) for yy, k, pr in ((0.34, 1.03, 0), (0.60, 1.0, 0.02), (gora, 0.98, 0.05))], barwa, dna=(False, False), neon=neon)
    gr = _kolo(a - 0.07, b - 0.07, gora + 0.02, 0.05, n)
    dno = _kolo(a - 0.09, b - 0.09, gora - 0.16, 0.05, n)
    m.siatka_uv(lambda u, v: _po(gr, dno, u, v), n, 1, wnetrze, lambda c: V((SRX - c.x, 0.1, 0.035 - c.z)))
    m.dodaj(dno + [V((SRX, gora - 0.18, 0.035))], [(n, j, (j + 1) % n) for j in range(n)], wnetrze, strona=lambda c: V((0, 1, 0)))
    if obwodka:
        kolnierz(m, gora + 0.01, rant or barwa, r=r, a=a - 0.01, b=b - 0.01)


def _po(A, B, u, v):
    n = len(A)
    i = int(round(u * n)) % n
    return A[i].lerp(B[i], v)


def jezyk(m, barwa, gora=1.06):
    P = [(0.60, -0.56), (0.74, -0.44), (0.90, -0.40), (gora, -0.43), (gora + 0.05, -0.45)]
    pier = []
    for (y, z), (w, t) in zip(P, ((0.24, 0.08), (0.27, 0.10), (0.27, 0.10), (0.21, 0.09), (0.10, 0.04))):
        pier.append([V((SRX + px, y + pz * 0.35, z + pz)) for px, pz in superelipsa(10, w, t, 3)])
    m.loft(pier, barwa)


def sznurowki(m, barwa, zs=(-0.79, -0.63, -0.47), r=0.055):
    for z in zs:
        m.rura([surf(z, a, 0.035) for a in (48, 69, 90, 111, 132)], r, barwa, bok=6)


def paski(m, barwa, zs, szer=0.11, a0=4, a1=72, na=6, skos=0.24):
    for z in zs:
        for aa, bb in ((a0, a1), (180 - a0, 180 - a1)):
            lata(m, lambda v, z=z: z - skos * v, lambda v, z=z: z - skos * v + szer, aa, bb, barwa, d=0.022, nz=1, na=na)


def boki():
    """(x płaszczyzny boku, u, znak) — ozdoby na obu bokach; u biegnie do przodu (−Z) na boku zewnętrznym."""
    return ((SRX + 0.445, (0, 0, -1), 1), (SRX - 0.445, (0, 0, 1), -1))


def znak_na_boku(m, obr, y, z, gr, barwa, faza=0.025, prosta=False, neon=False):
    for x, u, s in boki():
        ob = [(a * s, b) for a, b in obr]  # ten sam kształt „przodem” po obu stronach
        m.plyta(ob, (x, y, z), u, (0, 1, 0), gr, barwa, faza=faza, prosta=prosta, neon=neon)


def nosek(barwa_noska, barwa, z=-0.90):
    return lambda zz, a: barwa_noska if zz < z else barwa


def owal(m, p, r, barwa, seg=10, pas=6):
    m.kula(p, r, barwa, seg=seg, pas=pas)


# ---------------------------------------------------------------- dwanaście butów
def but01(m):
    BIALY, SZARY, MIETA, SZN, J = "FFFBF4", "B4AEC4", "5FE0A8", "8F8AAE", "E6E1EC"
    cholewka(m, nosek(J, BIALY, -0.98)); podeszwa(m, SZARY); komin(m, BIALY, rant=J); jezyk(m, BIALY); sznurowki(m, SZN)
    paski(m, MIETA, (-0.30,), szer=0.30)
    owal(m, (SRX, 0.60, 0.47), (0.17, 0.22, 0.08), MIETA)


def lisc(s=1.0, kat=34):
    P = []
    for i in range(12):
        t = TAU * i / 12
        x = math.cos(t) * 0.28
        y = math.sin(t) * 0.17 * (1 - 0.35 * max(0, math.cos(t)))
        if i == 0:
            x = 0.34
        c, sn = math.cos(math.radians(kat)), math.sin(math.radians(kat))
        P.append(((x * c - y * sn) * s, (x * sn + y * c) * s))
    return P


def but02(m):
    Z, C, J = "55B832", "2F7426", "B4EA62"
    cholewka(m, nosek("78CC46", Z)); podeszwa(m, C); komin(m, Z, rant="78CC46"); jezyk(m, "78CC46"); sznurowki(m, "2C6430")
    znak_na_boku(m, lisc(0.92, 145), 0.58, 0.10, 0.09, J, prosta=True)
    for x, u, s in boki():
        m.rura([(x + 0.05 * s, 0.45, 0.29), (x + 0.05 * s, 0.58, 0.10), (x + 0.05 * s, 0.70, -0.08)], 0.022, C, bok=3)
    m.plyta(lisc(0.82, 90), (SRX, 0.64, 0.50), (-1, 0, 0), (0, 1, 0), 0.10, J, prosta=True)
    m.rura([(SRX, 0.43, 0.555), (SRX, 0.64, 0.565), (SRX, 0.82, 0.55)], 0.022, C, bok=3)


def but03(m):
    Z, J, O, C = "FFB60E", "FFD23C", "F76D12", "DC5E0C"
    cholewka(m, Z); podeszwa(m, O, y1=0.27, d=0.022, lugi=C)
    komin(m, Z, gora=1.14, rant=J, wnetrze="E07A10", a=0.43, b=0.43, r=0.10)
    lata(m, -1.04, -0.80, 56, 84, "FFF2B0", nz=3, na=3)
    owal(m, (SRX, 0.64, 0.49), (0.13, 0.22, 0.07), J)


def but04(m):
    N, J, B = "3C9CF4", "86CAFF", "FFFFFF"
    cholewka(m, lambda z, a: J if z < -0.96 or z > 0.36 else N)
    podeszwa(m, "F6F7FF", korki="84ACE4"); komin(m, N, rant=J, wnetrze="1F3A70"); jezyk(m, J); sznurowki(m, B)
    paski(m, B, (-0.56, -0.33, -0.10), szer=0.11, na=5)
    owal(m, (SRX, 0.66, 0.47), (0.08, 0.22, 0.08), B, seg=8, pas=5)


def krysztal(m, p, kier, r, dl, barwa):
    p, k = V(p), V(kier).normalized()
    a = k.orthogonal().normalized()
    b = k.cross(a)
    pier = [[p + k * h + (a * math.cos(TAU * j / 6) + b * math.sin(TAU * j / 6)) * rr for j in range(6)] for h, rr in ((-0.10, r * 0.7), (dl * 0.62, r), (dl, 0.004))]
    m.loft(pier, lambda i, j: barwa if j % 3 else "E4F8FF")


def but05(m):
    L, J, C = "BCEBFF", "EAFAFF", "62B6EC"
    cholewka(m, nosek(J, L, -0.94)); podeszwa(m, C, korki="C4EEFF"); komin(m, L, rant=J, wnetrze="3E7AAE"); jezyk(m, J)
    for p, k, r, dl in (((0.00, 0.62, 0.43), (0.02, 0.72, 0.70), 0.16, 0.68), ((0.23, 0.46, 0.43), (0.55, 0.38, 0.74), 0.13, 0.52),
                        ((-0.20, 0.44, 0.43), (-0.28, 0.40, 0.87), 0.12, 0.46), ((0.38, 0.40, 0.20), (0.50, 0.82, 0.42), 0.13, 0.52),
                        ((0.40, 0.27, -0.06), (0.72, 0.52, 0.30), 0.10, 0.34), ((-0.34, 0.56, 0.28), (-0.20, 0.88, 0.45), 0.11, 0.44),
                        ((0.03, 0.34, 0.48), (0.08, 0.05, 1.0), 0.11, 0.36), ((0.30, 0.66, 0.30), (0.35, 0.93, 0.25), 0.08, 0.34)):
        krysztal(m, (SRX + p[0], p[1], p[2]), k, r, dl, "8CD6FC")


def but06(m):
    T, J, B, P, G = "28C4D4", "8CEAF0", "F6FFFF", "BFF2F8", "1A86B0"
    cholewka(m, nosek(J, T, -0.98), N=18, M=16); podeszwa(m, "CFF5FA", korki="2FB0CC", bok=6); komin(m, T, rant=J, wnetrze="125E78"); jezyk(m, J)
    for a0, sg in ((0, 1), (180, -1)):
        kat = lambda a, a0=a0, sg=sg: a0 + sg * a
        fala = lambda u: -14 + 14 * math.sin(u * 3.5 * math.pi + 0.4) ** 2 + 6 * (1 - u)
        m.siatka_uv(lambda u, v: surf(-1.12 + 1.56 * u, kat(-34 + (fala(u) + 34) * v), 0.022), 10, 2, P, zewn)  # piana
    for x, u, s in boki():
        xx = x + 0.035 * s
        P2 = [(x - 0.02 * s, 0.30, -0.78), (xx, 0.30, -0.48), (xx, 0.33, -0.16)]
        cy, cz = 0.56, 0.02
        for i in range(13):  # zawinięty grzebień
            a = math.radians(-95 + i * 30)
            r = 0.29 * (1 - i / 19)
            P2.append((xx + 0.015 * s * i / 12, cy + r * math.sin(a), cz + r * math.cos(a)))
        m.rura(P2, lambda q: 0.05 + 0.075 * math.sin(math.pi * min(1, q * 1.25)) ** 0.7 if q < 0.8 else 0.075 - 0.2 * (q - 0.8), B, bok=8)
        m.rura([(xx - 0.02 * s, 0.38, -0.56), (xx - 0.01 * s, 0.50, -0.38), (xx - 0.02 * s, 0.54, -0.24)], lambda q: 0.06 - 0.03 * q, G, bok=5)
    m.rura(luk((SRX - 0.30, 0.42, 0.50), (SRX + 0.30, 0.42, 0.50), (0, 0.24, 0.07), 7), lambda q: 0.05 + 0.05 * math.sin(math.pi * q), B, bok=6)


def but07(m):
    R, L, W = "FF70B0", "FFE9F4", "EDAA62"
    cholewka(m, R, N=18, M=16); podeszwa(m, W, korki="D98A45", bok=6); komin(m, R, gora=0.90, rant=L, wnetrze="B8407A", r=0.10)
    n = 24
    zwis = lambda u: 0.68 - 0.07 * math.sin(TAU * u * 5) ** 2

    def polewa(u, v):
        t = TAU * u
        c, s = math.cos(t), math.sin(t)
        k = 0.425 + 0.045 * math.sin(math.pi * min(1, v * 1.15))
        x = math.copysign(abs(c) ** (2 / 2.7), c) * k
        z = math.copysign(abs(s) ** (2 / 2.7), s) * k
        return V((SRX + x, 0.93 + 0.05 * s + (zwis(u) - 0.93 - 0.05 * s) * v, 0.035 + z))
    m.siatka_uv(polewa, n, 2, L, lambda c: V((c.x - SRX, 0, c.z - 0.035)))
    # grube zacieki wystające ponad but: (kąt wokół kostki w stopniach, dolny koniec)
    for kat, y in ((15, 0.34), (68, 0.52), (115, 0.45), (170, 0.30), (232, 0.54), (305, 0.50)):
        c, s = math.cos(math.radians(kat)), math.sin(math.radians(kat))

        def pkt(k, yy):
            return (SRX + math.copysign(abs(c) ** (2 / 2.7), c) * k, yy, 0.035 + math.copysign(abs(s) ** (2 / 2.7), s) * k)
        dol = 0.515 if abs(c) > 0.6 else 0.50
        kon = dol if y < 0.45 else 0.475
        m.rura([pkt(0.44, 0.80), pkt(0.47, 0.80 - (0.80 - y) * 0.45), pkt(kon, y + 0.07), pkt(kon, y)], lambda q: 0.072 + 0.02 * q ** 2, L, bok=7)
    los = random.Random(4)
    barwy = ["FFF06A", "4FD0FF", "7CEB80", "FFFFFF", "B86CFF"]
    n = 0
    for z, a in ((-1.04, 30), (-1.06, 112), (-0.86, 70), (-0.82, 152), (-0.66, 25), (-0.62, 115), (-0.44, 72), (-0.36, 158), (-0.32, 14), (0.06, 16), (-0.02, 164)):
        p = surf(z, a, 0.03)
        q = surf(z + los.uniform(-0.09, 0.09), a + los.uniform(-14, 14), 0.03)
        if (q - p).length < 0.03:
            q = surf(z + 0.09, a, 0.03)
        m.rura([p, p + (q - p).normalized() * 0.085], 0.033, barwy[n % 5], bok=4)
        n += 1


def plomien(m, x, y, z):
    def kr(r, zz):
        return [V((SRX + x + px, y + py, zz)) for px, py in superelipsa(10, r, r, 2)]
    m.loft([kr(0.10, z), kr(0.165, z + 0.09), kr(0.17, z + 0.17), kr(0.13, z + 0.27), kr(0.055, z + 0.36)], "FF8A10", neon=True)
    m.kula((SRX + x, y, z + 0.37), (0.085, 0.085, 0.11), "FFDC30", seg=8, pas=5, neon=True)


def but08(m):
    R, C, J, SZ, O = "EE3CB2", "BC1C8E", "FF82D2", "9A96B0", "FF5A20"
    cholewka(m, nosek(C, R, -0.86), N=18, M=16); podeszwa(m, J, korki="C82A9C", bok=6); komin(m, R, rant=J, wnetrze="6E0E58"); jezyk(m, J)
    for x, y in ((0.245, 0.60), (-0.245, 0.60)):  # dwie dysze na pięcie
        def kr(r, z):
            return [V((SRX + x + px, y + py, z)) for px, py in superelipsa(10, r, r, 2)]
        m.loft([kr(0.10, 0.34), kr(0.18, 0.46), kr(0.195, 0.62), kr(0.16, 0.74)], O)
        m.loft([kr(0.17, 0.72), kr(0.18, 0.77), kr(0.17, 0.82), kr(0.10, 0.83)], SZ)
        plomien(m, x, y, 0.82)
    lata(m, -0.28, 0.30, 4, 26, J, nz=4, na=2)
    lata(m, -0.28, 0.30, 176, 154, J, nz=4, na=2)


def tarcza_z_lapa(m, c, u, barwa, gr=0.09, prosta=False):
    c, u = V(c), V(u)
    w = V((0, 1, 0))
    n = u.cross(w).normalized()
    tarcza = [(-0.19, 0.17), (0, 0.23), (0.19, 0.17), (0.17, -0.07), (0, -0.22), (-0.17, -0.07)]
    m.plyta(tarcza, c, u, w, gr, barwa, faza=0.028, prosta=prosta)
    o = c + n * (gr / 2 + 0.006)
    for du, dw, ru, rw, k in ((0, -0.045, 0.082, 0.065, 8), (0.095, 0.045, 0.034, 0.042, 4), (0.035, 0.095, 0.034, 0.042, 4), (-0.035, 0.095, 0.034, 0.042, 4), (-0.095, 0.045, 0.034, 0.042, 4)):
        p = [o + u * (du + a) + w * (dw + b) for a, b in superelipsa(k, ru, rw, 2)]
        m.dodaj(p, [(0, i, i + 1) for i in range(1, k - 1)], "6A300C", strona=lambda _: n)


def but09(m):
    F, Z, J = "6E1EB6", "F5B01C", "FFD45C"
    cholewka(m, nosek("8A32D6", F, -0.92)); podeszwa(m, Z, korki="DA900E", bok=6); komin(m, F, rant=Z, wnetrze="2C0850"); jezyk(m, Z); sznurowki(m, J)
    m.rura([surf(-0.92, a, 0.012) for a in (-10, 25, 60, 90, 120, 155, 190)], 0.038, Z, bok=4)
    for x, u, s in boki():
        tarcza_z_lapa(m, (x, 0.62, 0.10), u, Z, prosta=True)
    tarcza_z_lapa(m, (SRX, 0.66, 0.50), (-1, 0, 0), Z, gr=0.10, prosta=True)


def but10(m):
    Z, J, O = "FFC00A", "FFDA3A", "F8690A"
    cholewka(m, nosek(J, Z, -0.88)); podeszwa(m, O, korki="D25A08"); komin(m, Z, rant=J, wnetrze="B05808"); jezyk(m, J)
    bl = [(-0.03, 0.40), (-0.32, 0.33), (-0.13, 0.06), (-0.28, 0.02), (0.30, -0.36), (0.09, -0.05), (0.25, -0.01)]
    znak_na_boku(m, [(-u * 1.0, w) for u, w in bl], 0.60, 0.07, 0.14, O, faza=0.05)
    m.plyta([(u * 0.78, w * 0.78) for u, w in bl], (SRX, 0.64, 0.52), (-1, 0, 0), (0, 1, 0), 0.14, O, faza=0.04)


def plytka(m, f, z0, z1, a0, a1, barwa, los, nz=2, na=3):
    """płyta skały: czworokąt o nierównych rogach na powierzchni f(z, a); szczeliny między płytami to lawa pod spodem."""
    def wezel(z, a, dz, da):  # rozchwianie zależy tylko od węzła siatki, więc sąsiednie płyty pasują i szczelina ma stałą szerokość
        return (z + 0.07 * math.sin(a * 0.071 + z * 7.0) + dz, a + 11 * math.sin(z * 9.0 + a * 0.043) + da)
    sz = 0.012 if z1 > z0 else -0.012
    rogi = [wezel(z0, a0, sz, 1.5), wezel(z1, a0, -sz, 1.5), wezel(z1, a1, -sz, -1.5), wezel(z0, a1, sz, -1.5)]
    def g(u, v):
        za = rogi[0][0] + (rogi[1][0] - rogi[0][0]) * u
        zb = rogi[3][0] + (rogi[2][0] - rogi[3][0]) * u
        aa = rogi[0][1] + (rogi[1][1] - rogi[0][1]) * u
        ab = rogi[3][1] + (rogi[2][1] - rogi[3][1]) * u
        r = 0.0 if 0 < u < 1 or 0 < v < 1 else 1.0  # rogi lekko ścięte
        uu, vv = u + (0.5 - u) * 0.07 * r, v + (0.5 - v) * 0.07 * r
        za = rogi[0][0] + (rogi[1][0] - rogi[0][0]) * uu
        zb = rogi[3][0] + (rogi[2][0] - rogi[3][0]) * uu
        aa = rogi[0][1] + (rogi[1][1] - rogi[0][1]) * uu
        ab = rogi[3][1] + (rogi[2][1] - rogi[3][1]) * uu
        return f(min(ZB, max(ZF, za + (zb - za) * vv)) if f is surf else za + (zb - za) * vv, aa + (ab - aa) * vv, 0.04 if 0 < u < 1 and 0 < v < 1 else 0.022)
    m.siatka_uv(g, nz, na, barwa, lambda c: V((c.x - SRX, c.y - 0.45, (c.z + 0.1) * 0.5)))


def but11(m):
    S, S2, S3, O = "3E2A2E", "2C1C22", "52383A", "FF7206"
    los = random.Random(11)
    cholewka(m, O, neon=True, N=16, M=13)
    podeszwa(m, "8A2A10", korki="F06A0C")
    komin(m, O, rant=S, wnetrze="FF9A10", neon=True, r=0.085)
    jezyk(m, S2)
    m.siatka_uv(lambda u, v: surf(ZF + 0.22 * u, -25 + 230 * v, 0.036), 4, 7, S, zewn)  # płyta na czubku
    m.siatka_uv(lambda u, v: surf(0.36 + 0.15 * u, 35 + 110 * v, 0.034), 2, 4, S2, zewn)  # i na pięcie
    zs = [-1.30, -0.86, -0.42, 0.04, 0.62]
    for k, (z0, z1) in enumerate(zip(zs, zs[1:])):
        podz = (-34, 34, 108, 214) if k % 2 == 0 else (-34, 2, 72, 146, 214)
        for a0, a1 in zip(podz, podz[1:]):
            plytka(m, surf, z0, z1, a0, a1, los.choice((S, S, S2, S3)), los, nz=3, na=4)

    def walec(y, t, d):
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        return V((SRX + math.copysign(abs(c) ** (2 / 2.7), c) * (0.412 + d), y + 0.02 * s, 0.035 + math.copysign(abs(s) ** (2 / 2.7), s) * (0.412 + d)))
    for i in range(5):
        t = i * 72 + 12
        plytka(m, walec, 0.60, 0.84, t, t + 72, los.choice((S, S2, S3)), los, nz=2, na=4)


def pioro(m, o, kier, plask, dl, szer, barwa):
    """obłe pióro: spłaszczona kropla wzdłuż kier; plask = kierunek grubości."""
    o, k, n = V(o), V(kier).normalized(), V(plask).normalized()
    n = (n - k * n.dot(k)).normalized()
    w = k.cross(n)
    pier = []
    for u, s in ((0.0, 0.45), (0.22, 0.85), (0.50, 1.0), (0.76, 0.92), (0.92, 0.66), (1.0, 0.22)):
        pier.append([o + k * dl * u + w * math.cos(TAU * j / 8) * szer * s + n * math.sin(TAU * j / 8) * 0.062 * (0.5 + s / 2) for j in range(8)])
    m.loft(pier, barwa)


def but12(m):
    B, Z, J = "FFFDF6", "F2B028", "FFCE52"
    cholewka(m, nosek(J, B, -0.86), N=18, M=16); podeszwa(m, J, korki="E09A18", bok=6); komin(m, B, rant=Z, wnetrze="8A5A20"); jezyk(m, Z); sznurowki(m, J, (-0.74, -0.53))
    for s in (1, -1):  # skrzydełko: trzy obłe pióra w tył i w górę
        o = V((SRX + s * 0.44, 0.58, -0.02))
        n = (s, -0.10, -0.40)
        for i, (kier, dl, sz, bar) in enumerate((((0.34, 0.80, 0.50), 0.84, 0.16, B), ((0.40, 0.45, 0.80), 0.74, 0.15, "F0F2FF"), ((0.38, 0.08, 0.92), 0.58, 0.135, B))):
            pioro(m, o + V((s * 0.025 * i, -0.085 * i, 0.02 * i)), (s * kier[0], kier[1], kier[2]), n, dl, sz, bar)
        m.kula((SRX + s * 0.47, 0.56, 0.02), (0.10, 0.17, 0.17), B, seg=8, pas=5)


BUTY = {"but%02d" % i: f for i, f in enumerate((but01, but02, but03, but04, but05, but06, but07, but08, but09, but10, but11, but12), 1)}


def zrob(ident):
    m = Model()
    BUTY[ident](m)
    return m
