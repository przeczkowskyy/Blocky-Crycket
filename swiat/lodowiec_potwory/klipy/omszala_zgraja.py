# -*- coding: utf-8 -*-
"""MOSSBALL PACK — klipy ruchu i walki (30 kl./s). Charakter: trzy rozbrykane kłębki; duży dowodzi, najmniejszy zawsze się spieszy.

Klab1 = duży, Klab2 = średni, Klab3 = najmniejszy. Toczenie = pełne obroty rx (droga = obwód kuli), więc nic się nie ślizga.
CHWILE = klatka trafienia. Umiejętność grana „z miejsca” wypuszcza efekt w klatce 13. KROK_STUDY = droga jednego cyklu toczenia.
"""
import math

from swiat.gory_potwory.klipy.narzedzia import drg, fala, kr, luk, nagraj

CHWILE = {"atak": 12, "umiejetnosc": 22, "skupienie": 13, "trafienie": 4, "unik": 8}
KROK_STUDY = 22.0
D, S, M = "Klab1", "Klab2", "Klab3"
WIEZA = {D: (0.55, -0.05, 0.0), S: (-1.95, 3.1, -0.9), M: (2.6, 5.3, -1.3)}      # przesunięcia ze stada do wieży


def _do_wiezy(q, d, s, m, skok=0.0):
    """d, s, m = 0…1: ile każda kula przeszła ze stada na swoje miejsce w wieży; `skok` dokłada łuk ponad prostą drogą."""
    for k, u in ((D, d), (S, s), (M, m)):
        x, y, z = WIEZA[k]
        q.prz(k, x=x * u, y=y * u + skok * math.sin(math.pi * min(1.0, max(0.0, u))), z=z * u)


def idle(q, f):                                              # 2,7 s: duży sapie, średni się obraca, mały nie umie ustać w miejscu
    t = f / 80.0
    q.prz(D, y=0.05 * fala(t, 2))
    q.obr(D, rx=3 * fala(t, 1), ry=kr(f, (0, 0), (30, 0), (38, 12), (56, 12), (64, 0), (80, 0)), rz=2 * fala(t, 1, 0.25))
    q.prz(S, y=luk(f, 26, 34, 0.45) + drg(f, 34, -0.1, 6, 3))
    q.obr(S, ry=kr(f, (0, 0), (26, 0), (34, -34), (58, -34), (68, 0), (80, 0)), rz=3 * fala(t, 1))
    q.prz(M, y=luk(f, 6, 13, 0.6) + luk(f, 14, 20, 0.35) + luk(f, 50, 58, 0.8) + drg(f, 58, -0.12, 6, 3))
    q.obr(M, ry=kr(f, (0, 0), (6, 0), (13, 30), (40, 30), (50, 0), (80, 0)), rx=kr(f, (50, 0), (58, 360, "l")), rz=4 * fala(t, 2))


def ruch(q, f):                                              # 3,0 s na 22 study: duży 2 obroty, mniejsze po 3; mały podskakuje i nadrabia
    t = f / 90.0
    q.obr(D, rx=720 * t)
    q.prz(D, y=0.1 * abs(fala(t, 2)), x=0.12 * fala(t, 2))
    q.obr(S, rx=1080 * t)
    q.prz(S, y=0.16 * abs(fala(t, 3, 0.1)), z=0.35 * fala(t, 1, 0.2), x=0.2 * fala(t, 1))
    q.obr(M, rx=1080 * t + 0.0)
    q.prz(M, y=1.0 * abs(fala(t, 3, 0.3)) ** 2, z=0.9 * fala(t, 1, 0.55), x=0.25 * fala(t, 2, 0.4))


def atak(q, f):                                              # 0,9 s: duży cofa się jak kula do kręgli i taranuje (klatka 12)
    q.prz(D, z=kr(f, (0, 0), (6, -1.1, "wy"), (12, 3.0, "we3"), (15, 2.6, "wy"), (27, 0)), y=luk(f, 9, 13, 0.35) + luk(f, 12, 19, 0.7) + drg(f, 19, -0.1, 6, 3))
    q.obr(D, rx=kr(f, (0, 0), (6, -70, "wy"), (12, 360, "we"), (15, 330), (27, 360)))
    for k, o in ((S, 0), (M, 2)):
        q.prz(k, y=luk(f, 10 + o, 17 + o, 0.7), z=kr(f, (0, 0), (6, -0.3), (12, 0.4), (27, 0)))
        q.obr(k, rx=kr(f, (0, 0), (6, -14), (12, 14), (20, -5), (27, 0)))


def bowling(q, f):                                           # 1,5 s: mały, średni, duży — trzy uderzenia po kolei (klatki 10, 15, 22)
    for k, a, b, dal, wys in ((M, 2, 10, 4.2, 1.3), (S, 7, 15, 4.0, 1.0), (D, 13, 22, 4.6, 0.5)):
        x0 = {M: 2.3, S: -1.8, D: 0.4}[k]
        kon = b + 14 if k != D else 44
        q.prz(k, z=kr(f, (a - 2, 0), (a + 2, -0.9, "wy"), (b, dal, "we"), (kon, 0)), x=kr(f, (a, 0), (b, x0), (kon, 0)),
              y=luk(f, a + 2, b, wys) + luk(f, b, b + 8, wys * 1.1) + luk(f, b + 8, kon, 0.45))
        q.obr(k, rx=kr(f, (a - 2, 0), (a + 2, -50, "wy"), (b, 360, "we"), (kon, 720)))


def totem(q, f):                                             # 1,9 s: wskakują na siebie (wieża stoi w klatce 13), kołyszą się, zeskakują
    s = kr(f, (0, 0), (1, 0), (9, 1), (42, 1), (50, 0))
    m = kr(f, (0, 0), (4, 0), (13, 1), (40, 1), (47, 0))
    _do_wiezy(q, kr(f, (0, 0), (6, 1), (46, 1), (54, 0)), s, m, 1.3)
    chw = kr(f, (13, 0), (17, 1), (38, 1), (42, 0)) * math.sin(2 * math.pi * (f - 13) / 13.0)
    q.prz(S, x=0.35 * chw, y=drg(f, 13, -0.14, 7, 4))
    q.prz(M, x=0.85 * chw, y=drg(f, 13, -0.24, 7, 4) + luk(f, 22, 30, 0.7))
    q.prz(D, y=drg(f, 9, -0.12, 6, 4))
    q.obr(D, rz=-4 * chw, ry=kr(f, (6, 0), (13, 18), (38, 18), (50, 0)))
    q.obr(S, rz=-9 * chw, ry=kr(f, (9, 0), (13, -20), (30, -20), (46, 0)))
    q.obr(M, rz=-14 * chw, ry=kr(f, (22, 0), (30, 360, "l")), rx=kr(f, (4, 0), (13, 360), (40, 360), (47, 720)))


def trafienie(q, f):                                         # 0,6 s: rozjeżdżają się jak kule bilardowe
    for k, x, z, o in ((D, 0.0, -0.9, 0), (S, 1.0, -0.6, 1), (M, -1.2, -0.7, 2)):
        q.prz(k, x=kr(f, (o, 0), (4 + o, x, "wy"), (18, 0)), z=kr(f, (o, 0), (4 + o, z, "wy"), (18, 0)), y=luk(f, o, 8 + o, 0.5))
        q.obr(k, rx=kr(f, (o, 0), (4 + o, -40, "wy"), (18, 0)), rz=kr(f, (o, 0), (5 + o, -18 * (1 if x >= 0 else -1), "wy"), (18, 0)))


def unik(q, f):                                              # 0,9 s: rozpryskują się na trzy strony, cios przelatuje środkiem (klatka 8)
    for k, x, y, z in ((D, -2.7, 1.2, -1.2), (S, 2.8, 2.2, -0.6), (M, -0.6, 4.6, -1.8)):
        q.prz(k, x=kr(f, (0, 0), (8, x, "wy"), (13, x), (24, 0)), z=kr(f, (0, 0), (8, z, "wy"), (13, z), (24, 0)),
              y=kr(f, (0, 0), (1, -0.1), (8, y, "wy"), (15, 0, "we"), (27, 0)) + luk(f, 16, 24, 0.5))
        q.obr(k, rx=kr(f, (0, 0), (8, -200, "wy"), (15, -360), (27, -360)), rz=kr(f, (0, 0), (8, -40 if x > 0 else 40), (24, 0)))


def upadek(q, f):                                            # 2,2 s: podskok, rozsypują się i zastygają do góry nogami; mały toczy się najdalej
    for k, x, z, obr, a in ((D, -0.3, -0.6, -170, 24), (S, 2.4, -1.4, -520, 32), (M, -2.6, 2.6, 560, 46)):
        r = {D: 0.0, S: 0.0, M: 0.0}[k]
        q.prz(k, y=luk(f, 2, 12, 1.6) + luk(f, 12, 20, 0.6) + luk(f, 20, 25, 0.2) + r, x=kr(f, (2, 0), (a, x, "wy3"), (66, x)), z=kr(f, (2, 0), (a, z, "wy3"), (66, z)))
        q.obr(k, rx=kr(f, (0, 0), (a, obr, "wy3"), (a + 6, obr + 14), (a + 12, obr - 6), (a + 18, obr), (66, obr)), rz=kr(f, (2, 0), (a, 14 if x > 0 else -12, "wy"), (66, 14 if x > 0 else -12)))


def wiwat(q, f):                                             # 2,0 s: wieża zwycięzców, mały skacze na czubku dwa razy
    _do_wiezy(q, kr(f, (0, 0), (6, 1), (52, 1), (60, 0)), kr(f, (0, 0), (8, 1), (50, 1), (58, 0)), kr(f, (2, 0), (12, 1), (48, 1), (57, 0)), 1.1)
    for a in (16, 30):
        q.prz(M, y=luk(f, a, a + 11, 2.2) + drg(f, a + 11, -0.2, 6, 3) * (1 if a == 30 or f < 30 else 0))
        q.prz(S, y=drg(f, a + 11, -0.12, 6, 3) * (1 if a == 30 or f < 30 else 0))
    q.obr(M, ry=kr(f, (16, 0), (27, 360), (30, 360), (41, 720)), rx=kr(f, (2, 0), (12, 360), (48, 360), (57, 720)))
    q.obr(D, rz=4 * math.sin(2 * math.pi * f / 20.0) * kr(f, (8, 0), (12, 1), (46, 1), (52, 0)))


def dodaj(p):
    nagraj(p, "idle", 80, idle, True)
    nagraj(p, "ruch", 90, ruch, True)
    nagraj(p, "atak", 27, atak)
    nagraj(p, "umiejetnosc", 46, bowling)
    nagraj(p, "skupienie", 57, totem)
    nagraj(p, "trafienie", 21, trafienie)
    nagraj(p, "unik", 27, unik)
    nagraj(p, "upadek", 66, upadek)
    nagraj(p, "wiwat", 60, wiwat)
