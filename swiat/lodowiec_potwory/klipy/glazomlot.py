# -*- coding: utf-8 -*-
"""SLABHAMMER — klipy ruchu i walki (30 kl./s). Charakter: ciężki, uparty, trochę niezdarny; wańka-wstańka z kamiennym blatem.

Całe ciało kiwa się na krawędzi stopy (`_przechyl`), a blat i chorągiewka spóźniają się za szyją.
CHWILE = klatka trafienia. KROK_STUDY = droga jednego podskoku.
"""
import math

from swiat.gory_potwory.klipy.narzedzia import drg, fala, kr, luk, nagraj

CHWILE = {"atak": 13, "miazdzacy_cios": 30, "kamienna_skora": 13, "trafienie": 4, "unik": 9}
KROK_STUDY = 3.6
STAW = 0.5                                                    # wysokość stawu Noga nad ziemią


def _przechyl(q, rx, r=1.6):
    """Przechył całego ciała wokół krawędzi stopy: rx > 0 na przednią krawędź, rx < 0 na tylną."""
    q.wokol("Noga", rx, (-STAW, r if rx > 0 else -r))


def _bokiem(q, rz, r=1.65):
    a, x, y = math.radians(rz), (-r if rz > 0 else r), -STAW
    q.obr("Noga", rz=rz)
    q.prz("Noga", x=x - (x * math.cos(a) - y * math.sin(a)), y=y - (x * math.sin(a) + y * math.cos(a)))


def _flaga(q, f, sila=1.0, okres=12.0):
    q.obr("Choragiewka", rx=6 * sila * math.sin(2 * math.pi * f / okres), rz=8 * sila * math.sin(2 * math.pi * f / okres + 1.2))


def idle(q, f):                                              # 2,8 s: kiwa się na boki, blat dogania szyję
    t = f / 84.0
    _bokiem(q, 3.6 * fala(t))
    q.obr("Szyja", rz=2.5 * fala(t, 1, -0.06), rx=1.5 * fala(t, 2))
    q.obr("Plyta", rz=4.0 * fala(t, 1, -0.14), ry=5 * fala(t, 1, 0.2), rx=1.5 * fala(t, 2, -0.1))
    q.obr("Choragiewka", rz=9 * fala(t, 1, -0.24), rx=4 * fala(t, 3))


def ruch(q, f):                                              # 1,0 s: przysiad, podskok na jednej nodze, ciężkie lądowanie
    lot = luk(f, 7, 20, 1.15)
    q.prz("Noga", y=lot)
    q.obr("Noga", rx=kr(f, (0, 0), (7, 9), (13, -7), (20, -3), (23, 5), (30, 0)))
    q.prz("Szyja", y=kr(f, (0, 0), (6, -0.35), (10, 0.12), (19, 0.05), (22, -0.42), (26, 0.05), (30, 0)))
    q.obr("Szyja", rx=kr(f, (0, 0), (7, 6), (13, -5), (22, 7), (30, 0)))
    q.prz("Plyta", y=kr(f, (0, 0), (6, -0.2), (12, 0.25), (19, 0.3), (23, -0.35), (27, 0.06), (30, 0)))
    q.obr("Plyta", rx=kr(f, (0, 0), (8, 5), (14, -7), (23, 9), (30, 0)), rz=3 * fala(f / 30.0))
    q.obr("Choragiewka", rx=kr(f, (0, 0), (8, 16), (15, -14), (23, 24), (27, -8), (30, 0)))


def atak(q, f):                                              # 1,0 s: odchył i uderzenie przednią krawędzią blatu (klatka 13)
    _przechyl(q, kr(f, (0, 0), (8, -13, "wy"), (13, 24, "we3"), (16, 21), (24, -4), (30, 0)))
    q.prz("Noga", z=kr(f, (0, 0), (8, -0.3), (13, 0.9, "we3"), (30, 0)))
    q.obr("Szyja", rx=kr(f, (0, 0), (8, -11, "wy"), (13, 20, "we3"), (16, 16), (30, 0)))
    q.obr("Plyta", rx=kr(f, (0, 0), (8, -14, "wy"), (13, 22, "we3"), (17, 8), (21, 16), (30, 0)))
    q.obr("Choragiewka", rx=kr(f, (0, 0), (8, 20), (13, -34, "we3"), (17, 26), (22, -12), (30, 0)))


def topple(q, f):                                            # 2,1 s: kiwa się w tył, wyskakuje i pada całym ciałem jak młot (klatka 30), odbija do pionu
    kat = kr(f, (0, 0), (6, 6), (18, -21, "s"), (22, -22), (30, 74, "we3"), (33, 66, "wy"), (36, 72), (40, 71), (54, -9), (59, 5), (64, 0))
    _przechyl(q, kat)
    q.prz("Noga", y=luk(f, 20, 30, 1.7) + drg(f, 30, 0.3, 7, 3), z=kr(f, (0, 0), (18, -0.7), (30, 1.0, "we"), (40, 1.0), (56, 0)))
    q.prz("Szyja", y=kr(f, (0, 0), (18, -0.3), (24, 0.15), (30, 0), (64, 0)))
    q.obr("Plyta", rx=kr(f, (0, 0), (18, -10), (24, -14), (30, 12, "we3"), (34, 2), (44, -5), (56, 7), (64, 0)), ry=kr(f, (0, 0), (18, -9), (30, 0), (64, 0)))
    q.obr("Choragiewka", rx=kr(f, (0, 0), (18, 14), (26, 40), (30, -40, "we3"), (34, 30), (39, -16), (46, 6), (56, -18), (64, 0)))


def tuck_in(q, f):                                           # 1,8 s: szyja wjeżdża pod blat, na wierzchu zostaje sam kamień (klatka 13), potem wychyla się
    il = kr(f, (0, 0), (5, -0.12), (13, 1.0, "we"), (15, 0.94), (17, 1.0), (40, 1.0), (47, -0.05, "wy"), (54, 0))
    q.prz("Szyja", y=-1.25 * il)
    q.prz("Plyta", y=-1.15 * il)
    drz = math.sin(2 * math.pi * f / 3.0) * kr(f, (13, 0), (15, 1), (24, 0.3), (38, 0.3), (40, 0))
    q.obr("Plyta", rz=1.8 * drz, ry=kr(f, (0, 0), (13, 14, "we"), (40, 14), (50, 0)))
    q.prz("Noga", y=luk(f, 6, 13, 0.3))
    q.obr("Choragiewka", rx=drg(f, 13, 26, 7, 6), rz=6 * drz)


def trafienie(q, f):                                         # 0,8 s: zakołysał się jak wańka-wstańka
    _przechyl(q, kr(f, (0, 0), (4, -16, "wy"), (11, 8), (17, -3), (24, 0)))
    q.obr("Szyja", rx=kr(f, (0, 0), (4, -6), (12, 5), (24, 0)))
    q.obr("Plyta", rx=kr(f, (0, 0), (5, -12, "wy"), (12, 10), (18, -4), (24, 0)), ry=kr(f, (0, 0), (4, 10), (14, -4), (24, 0)))
    q.obr("Choragiewka", rx=kr(f, (0, 0), (5, 30, "wy"), (12, -22), (18, 9), (24, 0)))


def unik(q, f):                                              # 0,9 s: jeden ciężki sus w bok, blat zostaje w tyle (klatka 9)
    q.prz("Noga", x=kr(f, (0, 0), (2, 0.1), (9, -2.6, "wy"), (14, -2.6), (25, 0)), y=luk(f, 2, 10, 1.0) + luk(f, 15, 24, 0.6))
    q.obr("Noga", rz=kr(f, (0, 0), (5, -10), (11, 9), (16, 3), (20, 6), (27, 0)))
    q.obr("Plyta", rz=kr(f, (0, 0), (5, -12), (12, 14), (18, -5), (27, 0)))
    q.obr("Choragiewka", rz=kr(f, (0, 0), (5, -26), (12, 30), (19, -10), (27, 0)))


def upadek(q, f):                                            # 2,3 s: noga pęka, chwieje się coraz mocniej, pada na bok, blat zsuwa się i staje na sztorc
    kat = kr(f, (0, 0), (8, 7), (17, -10), (27, 12), (34, 10), (44, 72, "we3"), (48, 65, "wy"), (52, 71), (70, 71))
    _bokiem(q, kat)
    q.obr("Szyja", rz=kr(f, (0, 0), (8, 4), (17, -6), (27, 7), (44, 3), (70, 3)))
    q.prz("Plyta", x=0, y=kr(f, (40, 0), (48, 0.55, "wy"), (70, 0.55)))
    q.obr("Plyta", rz=kr(f, (0, 0), (8, 7), (17, -11), (27, 14), (44, 1, "we"), (50, 7), (56, 3), (70, 3)))
    q.obr("Choragiewka", rz=kr(f, (0, 0), (17, 14), (27, -18), (42, -46), (46, 34, "we"), (51, -10), (56, 8), (70, 0)))


def wiwat(q, f):                                             # 2,0 s: dwa podskoki, kręci blatem jak talerzem na kiju
    for a in (4, 22):
        q.prz("Noga", y=luk(f, a, a + 12, 1.2) + drg(f, a + 12, -0.06, 6, 3))
        q.prz("Szyja", y=kr(f, (a - 3, 0), (a, -0.35), (a + 5, 0.1), (a + 11, 0), (a + 14, -0.4), (a + 18, 0)))
    q.obr("Plyta", ry=kr(f, (4, 0), (44, 720, "s"), (60, 720)), rz=6 * math.sin(2 * math.pi * f / 15.0) * kr(f, (4, 0), (10, 1), (40, 1), (50, 0)))
    _flaga(q, f, 2.0 * kr(f, (0, 0), (8, 1), (46, 1), (60, 0)), 9.0)


def dodaj(p):
    nagraj(p, "idle", 84, idle, True)
    nagraj(p, "ruch", 30, ruch, True)
    nagraj(p, "atak", 30, atak)
    nagraj(p, "miazdzacy_cios", 64, topple)
    nagraj(p, "kamienna_skora", 54, tuck_in)
    nagraj(p, "trafienie", 24, trafienie)
    nagraj(p, "unik", 27, unik)
    nagraj(p, "upadek", 70, upadek)
    nagraj(p, "wiwat", 60, wiwat)
