# -*- coding: utf-8 -*-
"""3 notatniki (Katalog.NOTATNIKI). Zawias to oś Y w początku układu; spoczynek = zamknięty, front w −Z, kartki sięgają w −X.
Kości: "Prawa" (tylna okładka z blokiem kartek i grzbietem), "Lewa" (przednia z łapką), "Kartka" (luźna strona).
Otwarcie: część.CFrame = zawias * CFrame.Angles(0, -kat, 0) dla "Lewa" i "Kartka" (kat 0 … π)."""
import math
from mathutils import Vector as V
from bryly import Model, superelipsa, TAU

W, Hh, T, G = 1.55, 2.10, 0.40, 0.09  # szerokość, wysokość, grubość całości, grubość okładki
KART, KART2 = "FFF2D6", "E8CFA0"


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


def baza(m, okl, lam):
    zf, zt = -T / 2 + G / 2, T / 2 - G / 2
    plat(m, -W, 0, Hh / 2, zf, G, okl, "Lewa")
    plat(m, -W, 0, Hh / 2, zt, G, okl, "Prawa")
    plat(m, -W + 0.09, -0.02, Hh / 2 - 0.09, 0.075, T / 2 - G + 0.03 + 0.03, KART, "Prawa", r=0.06, faza=0.02)
    for z in (0.02, 0.09):  # linie kartek na brzegu
        m.pudlo((-W + 0.085, 0, z), (0.02, Hh - 0.3, 0.015), KART2, f=0.004, kosc="Prawa")
    plat(m, -W + 0.12, -0.04, Hh / 2 - 0.12, -T / 2 + G + 0.012, 0.014, KART, "Lewa", r=0.05, faza=0.004)  # wyklejka
    plat(m, -W + 0.11, -0.03, Hh / 2 - 0.11, -0.055, 0.024, "FFF9EA", "Kartka", r=0.05, faza=0.007)
    for y in (0.5, 0.2, -0.1, -0.4):  # pismo na luźnej kartce
        kreska(m, -W / 2 - 0.02, y, -0.0685, W * 0.62, 0.035, "B9A88C", "Kartka")


def notes1(m):
    N, C, J, M = "2F8CF0", "1C62C4", "66B6FF", "D9DEEA"
    baza(m, N, C)
    kreska(m, -0.2, 0, -T / 2 - 0.006, 0.05, Hh - 0.1, C, "Lewa")
    lapa(m, -0.84, -0.02, -T / 2 - 0.02, 1.15, "FFFFFF")
    for k in range(5):  # spirala
        y = -0.78 + k * 0.39
        P = [(0.02 + 0.17 * math.cos(math.radians(a)), y + 0.03 * (a / 360), 0.24 * math.sin(math.radians(a))) for a in range(0, 361, 45)]
        m.rura(P, 0.052, M, bok=4, kosc="Prawa", konce=False)
        for z, ko in ((-T / 2 - 0.002, "Lewa"), (T / 2 + 0.002, "Prawa")):
            m.pudlo((-0.11, y, z), (0.09, 0.12, 0.012), "173E80", f=0.002, kosc=ko)


def notes2(m):
    F, C, J, SR, SZ = "8A3CC8", "5E2490", "A95BE0", "D6D9E6", "B98AE0"
    baza(m, F, C)
    m.rura([(0.0, -Hh / 2 + 0.06, 0), (0.0, Hh / 2 - 0.06, 0)], T / 2 - 0.01, C, bok=8, kosc="Prawa")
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
    baza(m, Z, C)
    m.rura([(0.0, -Hh / 2 + 0.05, 0), (0.0, Hh / 2 - 0.05, 0)], T / 2 + 0.01, C, bok=8, kosc="Prawa")
    for y in (-0.66, 0.0, 0.66):
        m.rura([(0.0, y - 0.05, 0), (0.0, y + 0.05, 0)], T / 2 + 0.05, J, bok=8, kosc="Prawa")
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
    m.kula((0.20, 0.05, 0), (0.07, 0.17, 0.11), CZ, seg=8, pas=5, kosc="Prawa")
    m.plyta([(-0.11, 0.1), (0.11, 0.1), (0.11, -0.34), (0, -0.23), (-0.11, -0.34)], (-W + 0.45, -Hh / 2 - 0.05, 0.07), (1, 0, 0), (0, 1, 0), 0.05, CZ2, faza=0.012, kosc="Prawa")


NOTATNIKI = {"notes1": notes1, "notes2": notes2, "notes3": notes3}


def zrob(ident):
    m = Model()
    NOTATNIKI[ident](m)
    return m
