# -*- coding: utf-8 -*-
"""ZBROJE GŁADKIE — nakrycia głowy z nagród dziennych. Status: propozycja (30.12.2026), czeka na ocenę ludzi.

Skąd: pierwszy gracz po premierze napisał, że nagrody dzienne go nie ciągną i że trzeciego dnia chciałby coś, czego
nie da się zdobyć inaczej. Pierwsza sztuka: KORONA KRÓLA ŻOŁĘDZIA — król daje graczowi klucz do pierwszej bramy,
więc po trzech dniach daje mu małą kopię swojej korony. To wygląd, bez statystyk.

Korona jest cienką opaską dookoła głowy (własna pętla, bo `SZ.obrecz` jest pełną bryłą i wygląda jak poduszka): uszy,
czubek głowy, kok i irokez zostają na wierzchu, dlatego pasuje na wszystkie 7 ras. Zęby stoją tylko z przodu i z tyłu, po bokach jest miejsce na uszy.

Budowa: python -B swiat/postacie/zbroje_gladkie.py buduj nagroda_korona   (plansza i kontrola: tak samo)
Nie ma tu ikony z arkusza: pole `arkusz` wskazuje istniejący plik tylko dlatego, że wymaga go plansza.
"""
import math

from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie.zbroje_gladkie_bagno import OPASKA_KW, Zestaw, _s

loft, kula = ZG.loft, ZG.kula

PK = {"z": "FFC22E", "zd": "D8901A", "zj": "FFE27A",                    # złoto
      "p": "FFF4DC", "r": "E23B5A", "rj": "FF8FA0", "n": "3E9BEA", "nj": "A6DAFF",   # perły, rubin, szafir
      "o": "D98A3A", "oj": "F3B466", "c": "7A4A28", "cj": "9C653A", "u": "F0A6B4"}   # żołądź: orzech, czapeczka
KO = Zestaw("nagroda_korona", "Korona Króla Żołędzia", "wojownik", "bagno_1_wojownik.jpg", PK, rzadkosc="epicki",
            uszy="z")

A, B, CZ, N = 0.985, 0.885, 0.0, 6.0                                      # tuż przy klocku głowy (0,85 × 0,75)
Y0, Y1 = 2.97, 3.24


def na_obreczy(kat, y, wys=0.0):
    """Punkt na obręczy: 270° = przód, 90° = tył (jak w SZ.kopula_pkt); `wys` = odsunięcie na zewnątrz."""
    k = math.radians(kat)
    c, s = math.cos(k), -math.sin(k)
    return ((A + wys) * math.copysign(abs(c) ** (2.0 / N), c), y,
            CZ + (B + wys) * math.copysign(abs(s) ** (2.0 / N), s))


def kat_x(x, przod=True):
    """Kąt punktu obręczy o danym x na przedniej albo tylnej ścianie (na rogach kąt zmienia się skokowo)."""
    c = math.copysign(min(1.0, abs(x) / A) ** (N / 2.0), x)
    k = math.degrees(math.acos(c))
    return 360.0 - k if przod else k


def petla(S, y, wys, polowa, grub, ton, n=4.0, segm=12, tony=None):
    """Zamknięta opaska po obrysie głowy; styk wypada z tyłu, pod kamieniem."""
    pts = []
    for i in range(65):                                                   # gęściej na rogach: równy krok kąta w obrysie
        q = na_obreczy(90 + 360.0 * i / 64, y, wys)
        if not pts or math.dist(pts[-1], q) > 0.055:
            pts.append(q)
    pts[-1] = pts[0]
    return loft(S, pts, [polowa] * len(pts), [grub] * len(pts), ton, n=n, segm=segm, szer=(0, 1, 0),
                konce=("plaski", "plaski"), bez_decymacji=True, tony=tony)


def styczna(kat):
    p, q = na_obreczy(kat - 2.0, 0.0), na_obreczy(kat + 2.0, 0.0)
    dx, dz = q[0] - p[0], q[2] - p[2]
    d = math.hypot(dx, dz) or 1.0
    return (dx / d, 0.0, dz / d)


def zab(S, kat, wys, szer):
    """Ząb korony: szeroka nasada w obręczy, miękki szpic lekko odchylony na zewnątrz, na nim perła."""
    dol, sr, gora = na_obreczy(kat, Y1 - 0.06, -0.035), na_obreczy(kat, Y1 + wys * 0.5, -0.01), \
        na_obreczy(kat, Y1 + wys, 0.045)
    return [loft(S, [dol, sr, gora], [szer, szer * 0.56, 0.05], [0.055, 0.05, 0.04], "z", n=2.4, segm=10, bez_decymacji=True,
                 szer=styczna(kat), konce=("plaski", "kopula"), kopula=0.6, ile=5,
                 tony=[{"ny": [0.35, 1.0], "ton": "zj"}]),
            kula(S, (gora[0], gora[1] + 0.05, gora[2]), 0.07, "p", segm=10, n=6)]


def kamien(S, kat, ton, jasny, r=0.075):
    """Kamień w złotej oprawie na środku obręczy."""
    y = (Y0 + Y1) / 2
    q, w = na_obreczy(kat, y, 0.012), na_obreczy(kat, y, 0.045)
    return [kula(S, q, r * 1.32, "zd", skala=(1.0, 1.0, 1.0), segm=10, n=6),
            kula(S, w, r * 1.12, ton, segm=10, n=6, tony=[{"ny": [0.45, 1.0], "ton": jasny}])]


def korona():
    S = "Helm"
    cz = [petla(S, (Y0 + Y1) / 2, 0.0, (Y1 - Y0) / 2, 0.045, "z", segm=8),
          petla(S, Y0 + 0.01, 0.012, 0.036, 0.062, "zd", n=2.0, segm=6),
          petla(S, Y1 - 0.01, 0.012, 0.03, 0.056, "zj", n=2.0, segm=6)]
    for x, wys, szer, przod in ((0.0, 0.52, 0.22, True), (0.46, 0.36, 0.19, True), (0.86, 0.27, 0.13, True),
                                (0.0, 0.4, 0.22, False), (0.46, 0.32, 0.19, False), (0.86, 0.25, 0.13, False)):
        for zn in ((1,) if x == 0.0 else (-1, 1)):
            cz += zab(S, kat_x(x * zn, przod), wys, szer)
    # żołądź na czole — znak króla
    q = na_obreczy(270, 3.1, 0.05)
    cz.append(kula(S, (q[0], q[1] - 0.035, q[2]), 0.13, "o", skala=(0.92, 1.25, 0.8), segm=12, n=8, bez_decymacji=True,
                   tony=[{"ny": [0.2, 1.0], "ton": "oj"}]))
    cz.append(kula(S, (q[0], q[1] + 0.085, q[2]), 0.15, "c", skala=(1.0, 0.62, 0.86), segm=12, n=6, bez_decymacji=True,
                   tony=[{"ny": [0.5, 1.0], "ton": "cj"}]))
    cz.append(kula(S, (q[0], q[1] + 0.19, q[2]), 0.04, "c", skala=(0.8, 1.3, 0.8), segm=6, n=5))
    for zn in (-1, 1):
        cz += kamien(S, kat_x(0.46 * zn), "r", "rj")
        cz += kamien(S, 270 + 90 * zn, "n", "nj", r=0.07)
        cz += kamien(S, kat_x(0.46 * zn, False), "n", "nj", r=0.07)
    cz += kamien(S, 90, "r", "rj")
    kw = dict(OPASKA_KW)
    kw["przechodzi"] = list(kw["przechodzi"]) + ["^Ucho", "^Kolczyk", "^Kok", "^Sznurek", "^Rog", "^Aureola"]
    return KO.rzecz("helm", "Korona Króla Żołędzia", "King Acorn's Crown", (60, 60, 280, 280),
                    {S: _s("Head", 5000)}, cz, **kw)


def nagroda_korona():
    return KO.zestaw("nagroda dzienna, dzień 3", [korona()])


def zarejestruj(zg=None):
    zg = zg or ZG
    zg.ZESTAWY["nagroda_korona"] = nagroda_korona
