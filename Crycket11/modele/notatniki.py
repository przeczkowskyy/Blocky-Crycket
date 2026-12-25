# -*- coding: utf-8 -*-
"""3 notatniki (Katalog.NOTATNIKI). Zawias to oś Y w początku układu; spoczynek = zamknięty, front w −Z, kartki sięgają w −X.
Kości: "Lewa" (przednia okładka z połową kartek), "Prawa" (tylna okładka z drugą połową), "Grzbiet", "K1" … "K7" (kawałki luźnej kartki,
każdy w swoim układzie: początek przy grzbiecie, dalej w −X). Otwarcie: część.CFrame = zawias * CFrame.Angles(0, -kat, 0), kat 0 … π.
Otwarta książka pokazuje strony w −Z; po prawej ręce czytającego leży "Prawa". Ruch: klient/Rzeczy.luau."""
import math
import random
from mathutils import Vector as V
from bryly import Model, superelipsa, TAU

W, Hh, T, G = 1.55, 2.10, 0.40, 0.09  # szerokość, wysokość, grubość całości, grubość okładki
KART, KART2 = "FFF2D6", "E8CFA0"
KSZER, KILE = 1.44, 7  # luźna kartka: szerokość i liczba kawałków (te same liczby w Rzeczy.luau)
KH = Hh / 2 - 0.10


def obrys(x0, x1, h, r=0.14):
    out = []
    for cx, cy, a0 in ((x1 - r, h - r, 0), (x0 + r, h - r, 90), (x0 + r, -h + r, 180), (x1 - r, -h + r, 270)):
        out += [(cx + r * math.cos(math.radians(a0 + k * 30)), cy + r * math.sin(math.radians(a0 + k * 30))) for k in (0, 1.5, 3)]
    return out


def plat(m, x0, x1, h, z, gr, barwa, kosc, r=0.14, faza=0.03):
    """płyta w płaszczyźnie XY o środku grubości z."""
    m.plyta(obrys(x0, x1, h, r), (0, 0, z), (1, 0, 0), (0, 1, 0), gr, barwa, faza=faza, kosc=kosc)


def lapa(m, cx, cy, z, s, barwa, kosc="Lewa"):
    for du, dw, ru, rw in ((0, -0.11, 0.25, 0.20), (-0.29, 0.13, 0.095, 0.12), (-0.11, 0.27, 0.095, 0.12), (0.11, 0.27, 0.095, 0.12), (0.29, 0.13, 0.095, 0.12)):
        ob = [(a, b) for a, b in superelipsa(9 if rw > 0.15 else 6, ru * s, rw * s, 2.2)]
        m.plyta(ob, (cx + du * s, cy + dw * s, z), (1, 0, 0), (0, 1, 0), 0.07, barwa, faza=0.025, kosc=kosc)


def kreska(m, x, y, z, sx, sy, barwa, kosc):
    """płaski prostokąt patrzący w −Z (przeszycie, linijka pisma)."""
    m.dodaj([(x - sx / 2, y - sy / 2, z), (x + sx / 2, y - sy / 2, z), (x + sx / 2, y + sy / 2, z), (x - sx / 2, y + sy / 2, z)],
            [(0, 1, 2), (0, 2, 3)], barwa, kosc=kosc, strona=lambda _: V((0, 0, -1)))


def pismo(m, kosc, strona, x0, z, atrament, akcent, ziarno, kol=(0, 14), rysunek=False):
    """drobne znaki w siatce 14 kolumn: rząd nagłówka, wiersze i mała piłka narysowana w rogu. strona −1: patrzy w −Z, +1: w +Z.
    x0: krawędź przy grzbiecie; kol: które kolumny należą do tego kawałka; z(x): wysokość strony."""
    los = random.Random(ziarno)
    kom = KSZER / 14
    pr = []  # (kolumna, x, y, sx, sy, barwa)
    for w in range(9):
        y = KH - 0.23 - w * 0.198
        w_n = w == 0
        dl = 7 if w_n else (12 if w not in (4, 8) else 7)
        for k in range(1, 1 + dl):
            r = [los.random() for _ in range(6)]
            if r[0] < 0.12 and not w_n:
                continue  # odstęp między słowami
            if rysunek and w >= 5 and k >= 7:
                continue
            xs = x0 - (k + 0.5) * kom
            sz, wy = (0.080, 0.125) if w_n else (0.066, 0.092)
            b = akcent if w_n else atrament
            g = 0.026 if w_n else 0.019
            pr.append((k, xs, y + wy * (0.5 if r[1] < 0.5 else 0.1), sz, g, b))  # kreska pozioma
            pr.append((k, xs + (r[2] - 0.5) * sz * 0.7, y, g, wy, b))  # pionowa
            if r[3] < 0.7:
                pr.append((k, xs, y - wy * 0.42, sz * (0.6 + 0.4 * r[4]), g, b))
    for k, x, y, sx, sy, b in pr:
        if kol[0] <= k < kol[1]:
            kreska(m, x, y, z(x) + strona * 0.004, sx, sy, b, kosc, strona)
    if rysunek:  # piłka: obręcz i łatka
        cx, cy, r = x0 - 10.0 * kom, -KH + 0.42, 0.27
        n = 20
        def pkt(a, q):
            return (cx + math.cos(a) * q, cy + math.sin(a) * q)
        for i in range(n):
            a0, a1 = TAU * i / n, TAU * (i + 1) / n
            wielok(m, [pkt(a0, r), pkt(a1, r), pkt(a1, r - 0.03), pkt(a0, r - 0.03)], z, strona, akcent, kosc, x0, kom, kol)
        wielok(m, [pkt(math.pi / 2 + TAU * i / 5, 0.10) for i in range(5)], z, strona, akcent, kosc, x0, kom, kol)
        for i in range(5):
            a = math.pi / 2 + TAU * i / 5
            c, s = math.cos(a), math.sin(a)
            P = [(cx + c * q - s * h, cy + s * q + c * h) for q, h in ((0.09, -0.012), (0.25, -0.012), (0.25, 0.012), (0.09, 0.012))]
            wielok(m, P, z, strona, akcent, kosc, x0, kom, kol)


def tnij(P, x, znak):
    """część wielokąta po stronie znak*(px − x) >= 0"""
    out = []
    for i, a in enumerate(P):
        b = P[(i + 1) % len(P)]
        da, db = znak * (a[0] - x), znak * (b[0] - x)
        if da >= 0:
            out.append(a)
        if da * db < 0:
            t = da / (da - db)
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def wielok(m, P, z, strona, barwa, kosc, x0, kom, kol):
    """płaski wypukły wielokąt przycięty do kolumn tego kawałka kartki"""
    P = tnij(tnij(P, x0 - kol[0] * kom, -1), x0 - kol[1] * kom, 1)
    if len(P) >= 3:
        m.dodaj([(x, y, z(x) + strona * 0.004) for x, y in P], [(0, i, i + 1) for i in range(1, len(P) - 1)], barwa, kosc=kosc, strona=lambda _: V((0, 0, strona)))


def kreska(m, x, y, z, sx, sy, barwa, kosc, strona=-1):
    """płaski prostokąt patrzący w −Z albo +Z (przeszycie, kreska pisma)."""
    m.dodaj([(x - sx / 2, y - sy / 2, z), (x + sx / 2, y - sy / 2, z), (x + sx / 2, y + sy / 2, z), (x - sx / 2, y + sy / 2, z)],
            [(0, 1, 2), (0, 2, 3)], barwa, kosc=kosc, strona=lambda _: V((0, 0, strona)))


def kartki(m, kosc, strona, kart, brzeg):
    """połowa bloku kartek: od okładki do środka książki, przy grzbiecie i na brzegu lekko opada."""
    x0, x1, n = -0.02, -0.02 - KSZER - 0.02, 10
    def z(x):
        u = min(1, max(0, (x - x0) / (x1 - x0)))
        return -strona * (0.012 + 0.055 * (1 - u) ** 5 + 0.018 * u ** 8)
    dno = -strona * (T / 2 - G - 0.004)
    X = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    for y0, y1, st in ((-KH, KH, None),):
        m.dodaj([(x, y, z(x)) for x in X for y in (y0, y1)], [t for i in range(n) for t in ((2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2))], kart, kosc=kosc, strona=lambda _: V((0, 0, strona)))
    for y, zn in ((KH, 1), (-KH, -1)):
        m.dodaj([(x, y, q) for x in X for q in (z(x), dno)], [t for i in range(n) for t in ((2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2))], brzeg, kosc=kosc, strona=lambda _, zn=zn: V((0, zn, 0)))
    m.dodaj([(x1, y, q) for y in (-KH, KH) for q in (z(x1), dno)], [(0, 1, 3), (0, 3, 2)], brzeg, kosc=kosc, strona=lambda _: V((-1, 0, 0)))
    for k in (0.35, 0.68):  # linie kartek na brzegu
        q = z(x1) + (dno - z(x1)) * k
        m.pudlo((x1, 0, q), (0.012, 2 * KH - 0.1, 0.012), KART2 if brzeg != KART2 else kart, f=0.002, kosc=kosc)
    return z


def baza(m, okl, lam, kart=KART, brzeg="F3DDB0", atrament="6E5A86", akcent="E0447C", spod=None):
    """okładki, kartki ze znakami i luźna kartka; spod: barwa wewnętrznej strony okładek"""
    zf, zt = -T / 2 + G / 2, T / 2 - G / 2
    plat(m, -W, 0, Hh / 2, zf, G, okl, "Lewa")
    plat(m, -W, 0, Hh / 2, zt, G, okl, "Prawa")
    zp = kartki(m, "Prawa", -1, kart, brzeg)
    zl = kartki(m, "Lewa", 1, kart, brzeg)
    pismo(m, "Prawa", -1, -0.03, zp, atrament, akcent, 5)
    pismo(m, "Lewa", 1, -0.03, zl, atrament, akcent, 8, rysunek=True)
    s = KSZER / KILE
    for i in range(KILE):  # wierzch jak strona po prawej, spód jak strona po lewej: po przewróceniu nic nie przeskakuje
        k = "K%d" % (i + 1)
        g, zak = 0.012, 0.012 if i < KILE - 1 else 0
        m.dodaj([(x, y, z) for z in (-g / 2, g / 2) for x, y in ((0.004, -KH), (-s - zak, -KH), (-s - zak, KH), (0.004, KH))],
                [(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6), (0, 4, 5), (0, 5, 1), (3, 2, 6), (3, 6, 7), (1, 5, 6), (1, 6, 2), (0, 3, 7), (0, 7, 4)], kart, kosc=k)
        pismo(m, k, -1, i * s, lambda x: -g / 2, atrament, akcent, 5, kol=(2 * i, 2 * i + 2))
        pismo(m, k, 1, i * s, lambda x: g / 2, atrament, akcent, 8, kol=(2 * i, 2 * i + 2), rysunek=True)


def notes1(m):
    N, C, J, M = "2F8CF0", "1C62C4", "66B6FF", "D9DEEA"
    baza(m, N, C, kart="FFFBF0", brzeg="E6E2EE", atrament="4A6FB4", akcent="F0526E")
    kreska(m, -0.2, 0, -T / 2 - 0.006, 0.05, Hh - 0.1, C, "Lewa")
    lapa(m, -0.84, -0.02, -T / 2 - 0.02, 1.15, "FFFFFF")
    for k in range(5):  # spirala
        y = -0.78 + k * 0.39
        P = [(0.02 + 0.17 * math.cos(math.radians(a)), y + 0.03 * (a / 360), 0.24 * math.sin(math.radians(a))) for a in range(0, 361, 45)]
        m.rura(P, 0.052, M, bok=4, kosc="Grzbiet", konce=False)
        for z, ko in ((-T / 2 - 0.002, "Lewa"), (T / 2 + 0.002, "Prawa")):
            m.pudlo((-0.11, y, z), (0.09, 0.12, 0.012), "173E80", f=0.002, kosc=ko)


def notes2(m):
    F, C, J, SR, SZ = "8A3CC8", "5E2490", "A95BE0", "D6D9E6", "B98AE0"
    baza(m, F, C, kart="FFF1D2", brzeg="EBCF9A", atrament="7A5AA0", akcent="A83CD0")
    m.rura([(0.0, -Hh / 2 + 0.06, 0), (0.0, Hh / 2 - 0.06, 0)], T / 2 - 0.01, C, bok=8, kosc="Grzbiet")
    zf = -T / 2 - 0.006
    for k in range(9):  # przeszycie
        y = -0.82 + k * 0.205
        for x in (-0.24, -W + 0.12):
            kreska(m, x, y, zf, 0.03, 0.11, SZ, "Lewa")
    for k in range(5):
        for y in (Hh / 2 - 0.12, -Hh / 2 + 0.12):
            kreska(m, -0.36 - k * 0.22, y, zf, 0.11, 0.03, SZ, "Lewa")
    lapa(m, -0.80, 0.02, -T / 2 - 0.02, 1.1, SR)
    for y, zn in ((Hh / 2, 1), (-Hh / 2, -1)):  # metalowe narożniki
        tr = [(-W - 0.025, y + 0.025 * zn), (-W + 0.40, y + 0.025 * zn), (-W - 0.025, y - 0.425 * zn)]
        for z, ko in ((-T / 2 + 0.035, "Lewa"), (T / 2 - 0.035, "Prawa")):
            m.plyta(tr, (0, 0, z), (1, 0, 0), (0, 1, 0), 0.14, SR, faza=0.022, kosc=ko)
    m.pudlo((-W + 0.12, 0, -T / 2 - 0.035), (0.46, 0.30, 0.07), J, f=0.035, kosc="Lewa")  # zapinka
    m.pudlo((-W - 0.07, 0, 0), (0.09, 0.30, T + 0.1), J, f=0.03, kosc="Lewa")
    m.kula((-W + 0.24, 0, -T / 2 - 0.085), (0.09, 0.09, 0.045), SR, seg=9, pas=4, kosc="Lewa")


def notes3(m):
    Z, J, C, B, CZ, CZ2 = "F2AE18", "FFD554", "B4740A", "7A4416", "E22A44", "C01430"
    baza(m, Z, C, kart="FFE7B4", brzeg="DDAE62", atrament="8A5426", akcent="D02A3A")
    m.rura([(0.0, -Hh / 2 + 0.05, 0), (0.0, Hh / 2 - 0.05, 0)], T / 2 + 0.01, C, bok=8, kosc="Grzbiet")
    for y in (-0.66, 0.0, 0.66):
        m.rura([(0.0, y - 0.05, 0), (0.0, y + 0.05, 0)], T / 2 + 0.05, J, bok=8, kosc="Grzbiet")
    zf = -T / 2
    plat(m, -W + 0.15, -0.26, Hh / 2 - 0.15, zf - 0.012, 0.05, J, "Lewa", r=0.12, faza=0.018)
    plat(m, -W + 0.26, -0.37, Hh / 2 - 0.28, zf - 0.035, 0.04, B, "Lewa", r=0.2, faza=0.012)
    lapa(m, -0.82, -0.03, zf - 0.075, 0.95, J)
    for x in (-W + 0.14, -0.2):
        for y in (-Hh / 2 + 0.14, Hh / 2 - 0.14):
            m.pudlo((x, y, zf - 0.035), (0.27, 0.27, 0.07), Z, f=0.04, kosc="Lewa")
            m.kula((x, y, zf - 0.075), (0.06, 0.06, 0.035), J, seg=5, pas=3, kosc="Lewa")
    m.pudlo((-W + 0.08, 0, zf - 0.04), (0.34, 0.42, 0.08), J, f=0.04, kosc="Lewa")
    m.plyta([(0, 0.14), (-0.11, 0), (0, -0.14), (0.11, 0)], (-W + 0.11, 0, zf - 0.10), (1, 0, 0), (0, 1, 0), 0.06, CZ, faza=0.028, kosc="Lewa")
    m.kula((0.24, 0.05, 0), (0.07, 0.17, 0.11), CZ, seg=8, pas=5, kosc="Grzbiet")
    m.plyta([(-0.11, 0.1), (0.11, 0.1), (0.11, -0.34), (0, -0.23), (-0.11, -0.34)], (-W + 0.45, -Hh / 2 - 0.05, 0.07), (1, 0, 0), (0, 1, 0), 0.05, CZ2, faza=0.012, kosc="Prawa")


NOTATNIKI = {"notes1": notes1, "notes2": notes2, "notes3": notes3}


def zrob(ident):
    m = Model()
    NOTATNIKI[ident](m)
    return m
