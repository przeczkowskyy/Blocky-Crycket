# -*- coding: utf-8 -*-
"""GALEWING EAGLE — klipy ruchu i walki (30 kl./s). Charakter: dumny i czujny; siedzi jak w płaszczu, a gdy rozkłada
skrzydła, robi się dwa razy większy. Wszystko robi skrzydłami: tnie, rzuca piórami, wzbija się.

CHWILE = klatka trafienia; dwie umiejętności grają „z miejsca” (styl pocisk), więc wypuszczają efekt w klatce 13.
KROK_STUDY = ile studów przechodzi w jednym cyklu podskoków.
Skrzydła: rz unosi skrzydło w bok (lewe +, prawe −), ry przesuwa je w przód (lewe −, prawe +).
"""
import math

from swiat.gory_potwory.klipy.narzedzia import drg, fala, kr, luk, nagraj

CHWILE = {"atak": 12, "umiejetnosc": 13, "uscisk_korzeni": 13, "trafienie": 4, "unik": 8}
KROK_STUDY = 2.6
SKRZ = (("L", 1), ("P", -1))
NOGI = ("NogaL", "NogaP")
OS_STOP = (-2.2, 0.3)                                        # linia stóp od stawu Cialo: (dy, dz)


def _skrzydla(q, unies, przod=0.0, lotki=0.0, skret=0.0, lewe=1.0, prawe=1.0):
    """Oba skrzydła naraz: unies = w bok i w górę (stopnie), przod = zamach w przód, lotki = rozłożenie długich piór,
    skret = przekręcenie płaszczyzny skrzydła (rx). lewe / prawe = mnożniki dla jednej strony."""
    for s, zn in SKRZ:
        m = lewe if zn > 0 else prawe
        q.obr("Skrzydlo" + s, rz=zn * unies * m, ry=-zn * przod * m, rx=skret * m)
        q.obr("Lotki" + s, rz=zn * lotki * m)


def idle(q, f):                                              # 2,4 s: oddech, ptasie zerknięcia łbem, stroszy pióra
    t = f / 72.0
    q.prz("Cialo", y=0.05 * fala(t))
    q.obr("Cialo", rx=1.0 * fala(t, 1, 0.1))
    q.obr("Glowa", ry=kr(f, (0, 0), (8, 0), (11, 34, "wy3"), (26, 34), (29, -28, "wy3"), (46, -28), (50, 0, "wy3"), (72, 0)),
          rz=kr(f, (0, 0), (30, 0), (34, -12, "wy"), (46, -12), (50, 0), (72, 0)), rx=1.5 * fala(t, 1, -0.1))
    q.obr("Czub", rx=kr(f, (0, 0), (11, 0), (14, -14), (18, 4), (22, 0), (29, 0), (32, -14), (36, 4), (40, 0), (72, 0)))
    strosz = kr(f, (52, 0), (55, 1, "wy"), (62, 1), (68, 0, "s"), (72, 0))
    drz = math.sin(2 * math.pi * f / 3.0) * strosz
    _skrzydla(q, 2.0 * fala(t, 1, 0.15) + 9 * strosz + 2.5 * drz, lotki=6 * strosz + 3 * drz)
    q.obr("Ogon", rx=3 * fala(t, 1, -0.2) - 10 * strosz, ry=6 * drz)
    q.obr("Szal", rx=4 * fala(t, 2, 0.1), rz=3 * fala(t, 1, 0.3))


def ruch(q, f):                                              # 0,8 s: dwa ptasie podskoki, skrzydła łapią równowagę
    t = f / 24.0
    hop = abs(math.sin(2 * math.pi * t))
    q.prz("Cialo", y=0.42 * hop - 0.06)
    q.obr("Cialo", rx=10 + 4 * fala(t, 2, 0.1))
    q.obr("Glowa", rx=-10 - 5 * fala(t, 2, 0.05), ry=4 * fala(t))
    q.obr("Czub", rx=-10 * fala(t, 2, -0.15))
    _skrzydla(q, 24 - 16 * fala(t, 2, 0.12), przod=-8, lotki=10 - 8 * fala(t, 2, 0.0))
    q.obr("NogaL", rx=-30 * fala(t, 2, 0.0) * (1 if t < 0.5 else 0.5))
    q.obr("NogaP", rx=-30 * fala(t, 2, 0.0) * (0.5 if t < 0.5 else 1))
    q.obr("Ogon", rx=-12 + 12 * fala(t, 2, -0.25))
    q.obr("Szal", rx=10 + 8 * fala(t, 2, -0.2))


def atak(q, f):                                              # 0,9 s: odchyla się, lewe skrzydło tnie z góry w poprzek (klatka 12), łopot po ciosie
    q.prz("Cialo", z=kr(f, (0, 0), (7, -0.6, "wy"), (12, 1.5, "we3"), (14, 1.65), (18, 1.3, "wy"), (27, 0, "s")),
          y=luk(f, 8, 14, 0.5) - kr(f, (0, 0), (7, 0.18, "wy"), (9, 0)) + drg(f, 14, -0.08, 6, 4))
    q.obr("Cialo", ry=kr(f, (0, 0), (7, 30, "wy"), (12, -24, "we3"), (14, -30), (19, -14, "wy"), (27, 0, "s")),
          rx=kr(f, (0, 0), (7, -10, "wy"), (12, 14, "we3"), (16, 8), (27, 0)), rz=kr(f, (0, 0), (7, 8), (12, -8, "we3"), (27, 0)))
    q.obr("SkrzydloL", rz=kr(f, (0, 0), (7, 118, "wy"), (9, 122), (12, 62, "we3"), (14, 50), (20, 22, "wy"), (27, 0, "s")),
          ry=kr(f, (0, 0), (7, 38, "wy"), (9, 42), (12, -78, "we3"), (14, -88), (20, -30, "wy"), (27, 0, "s")),
          rx=kr(f, (0, 0), (7, -20), (12, 30, "we3"), (20, 8), (27, 0)))
    q.obr("LotkiL", rz=kr(f, (0, 0), (7, 30, "wy"), (12, 44, "we3"), (15, 10), (18, 26), (22, 6), (27, 0)))
    q.obr("SkrzydloP", rz=kr(f, (0, 0), (7, -26, "wy"), (12, -44, "we3"), (18, -18), (27, 0)), ry=kr(f, (0, 0), (7, -10), (12, -26, "we3"), (27, 0)))
    q.obr("LotkiP", rz=kr(f, (0, 0), (12, -14), (27, 0)))
    q.obr("Glowa", rx=kr(f, (0, 0), (7, -16, "wy"), (12, 12, "we3"), (16, 4), (27, 0)), ry=kr(f, (0, 0), (7, -24), (12, 18, "we3"), (27, 0)))
    q.obr("Czub", rx=kr(f, (0, 0), (7, 12), (12, -22, "we3"), (17, 10), (22, -4), (27, 0)))
    q.obr("Ogon", rx=kr(f, (0, 0), (7, 20), (12, -26, "we3"), (18, 8), (27, 0)))
    q.obr("Szal", rx=kr(f, (0, 0), (7, -16), (12, 26, "we3"), (18, -10), (23, 5), (27, 0)))
    for n in NOGI:
        q.obr(n, rx=kr(f, (0, 0), (7, 14, "wy"), (11, -24), (14, 0), (27, 0)))


def piora(q, f):                                             # 1,6 s: skrzydła w górę i w tył, zamach obu w przód — lecą pióra z sopli (klatka 13), trzyma, składa
    drz = math.sin(2 * math.pi * f / 2.6) * kr(f, (13, 0), (15, 1), (26, 1), (31, 0))
    q.prz("Cialo", z=kr(f, (0, 0), (9, -0.5, "wy"), (13, 0.75, "we3"), (30, 0.7), (48, 0, "s")),
          y=kr(f, (0, 0), (9, 0.3, "wy"), (13, -0.22, "we3"), (30, -0.2), (48, 0, "s")))
    q.obr("Cialo", rx=kr(f, (0, 0), (9, -16, "wy"), (10, -17), (13, 20, "we3"), (30, 17), (48, 0, "s")) + 0.6 * drz)
    q.obr("Glowa", rx=kr(f, (0, 0), (9, -22, "wy"), (13, -6, "we3"), (30, -8), (48, 0)) + drz,
          ry=kr(f, (30, 0), (36, 14, "s"), (42, -8, "s"), (48, 0)))
    q.obr("Czub", rx=kr(f, (0, 0), (9, 16), (13, -26, "we3"), (18, 8), (23, -4), (48, 0)))
    _skrzydla(q, kr(f, (0, 0), (9, 132, "wy"), (10, 136), (13, 74, "we3"), (30, 70), (38, 16, "s"), (43, -3), (48, 0)) + 2 * drz,
              przod=kr(f, (0, 0), (9, -34, "wy"), (10, -36), (13, 72, "we3"), (16, 80), (30, 74), (38, 10, "s"), (48, 0)),
              lotki=kr(f, (0, 0), (9, 36, "wy"), (13, 52, "we3"), (16, 20), (19, 34), (30, 28), (40, 0), (48, 0)) + 4 * drz,
              skret=kr(f, (0, 0), (9, -24), (13, 34, "we3"), (30, 28), (40, 0), (48, 0)))
    q.obr("Ogon", rx=kr(f, (0, 0), (9, 26, "wy"), (13, -30, "we3"), (30, -22), (48, 0)))
    q.obr("Szal", rx=kr(f, (0, 0), (9, -18), (13, 30, "we3"), (20, -8), (30, 6), (48, 0)) + 3 * drz)
    for n in NOGI:
        q.obr(n, rx=kr(f, (0, 0), (9, 10), (13, -14, "we3"), (30, -12), (48, 0)))


def klatka(q, f):                                            # 1,7 s: owija się skrzydłami, wybija w górę (klatka 13), wisi na dwóch uderzeniach skrzydeł i zrzuca pióra, opada
    wisi = kr(f, (9, 0), (13, 1, "wy3"), (32, 1), (42, 0, "we"), (51, 0))
    bicie = math.sin(2 * math.pi * (f - 13) / 9.5)             # > 0: skrzydła w górze
    q.prz("Cialo", y=kr(f, (0, 0), (9, -0.35, "wy"), (13, 2.1, "wy3"), (32, 2.3), (42, 0.0, "we"), (44, -0.22), (51, 0)) + 0.3 * wisi * -bicie)
    q.obr("Cialo", rx=kr(f, (0, 0), (9, 12, "wy"), (13, -14, "wy3"), (32, -10), (42, 6), (51, 0)) + 3 * wisi * bicie)
    q.obr("Glowa", rx=kr(f, (0, 0), (9, 14, "wy"), (13, -6), (18, 18, "s"), (32, 20), (42, 0), (51, 0)))
    q.obr("Czub", rx=kr(f, (0, 0), (9, 10), (13, 24, "wy3"), (18, -10), (32, -6), (42, 20), (47, -6), (51, 0)))
    _skrzydla(q, kr(f, (0, 0), (9, -8, "wy"), (13, 104, "wy3"), (32, 100), (42, 30, "we"), (46, -4), (51, 0)) + 30 * wisi * bicie,
              przod=kr(f, (0, 0), (9, 30, "wy"), (13, 6, "wy3"), (32, 10), (42, 0), (51, 0)) + 12 * wisi * (1 - bicie),
              lotki=kr(f, (0, 0), (9, -6), (13, 40, "wy3"), (32, 36), (42, 8), (51, 0)) + 22 * wisi * -bicie,
              skret=kr(f, (0, 0), (13, 16), (32, 14), (42, 0), (51, 0)) + 14 * wisi * bicie)
    for n, zn in (("NogaL", 1), ("NogaP", -1)):                # w locie nogi wiszą i przebierają
        q.obr(n, rx=kr(f, (0, 0), (9, 16, "wy"), (13, 34, "wy3"), (32, 30), (42, -14, "we"), (46, 0), (51, 0)) + 8 * wisi * math.sin(2 * math.pi * f / 7.0 + zn))
    q.obr("Ogon", rx=kr(f, (0, 0), (9, 22), (13, -34, "wy3"), (32, -26), (42, 16), (47, -4), (51, 0)) + 8 * wisi * bicie)
    q.obr("Szal", rx=kr(f, (0, 0), (13, 28, "wy3"), (32, 20), (42, -18), (47, 6), (51, 0)) + 8 * wisi * bicie)


def trafienie(q, f):                                         # 0,6 s: odrzuca go w tył, skrzydła rozchylają się i trzepocą
    q.prz("Cialo", z=kr(f, (0, 0), (4, -0.7, "wy"), (18, 0, "s")), y=luk(f, 1, 8, 0.18))
    q.obr("Cialo", rx=kr(f, (0, 0), (4, -13, "wy"), (10, 3), (18, 0)), rz=kr(f, (0, 0), (4, 5), (9, -3), (18, 0)))
    q.obr("Glowa", rx=kr(f, (0, 0), (3, 16, "wy"), (8, -12), (13, 4), (18, 0)), ry=kr(f, (0, 0), (4, -16), (9, 10), (14, -4), (18, 0)))
    q.obr("Czub", rx=kr(f, (0, 0), (3, 22), (8, -18), (13, 8), (18, 0)))
    trz = math.sin(2 * math.pi * f / 3.2) * kr(f, (3, 0), (5, 1), (11, 1), (16, 0))
    _skrzydla(q, kr(f, (0, 0), (4, 42, "wy"), (9, 22), (18, 0, "s")) + 7 * trz, lotki=kr(f, (0, 0), (4, 20), (18, 0)) + 6 * trz)
    q.obr("Ogon", rx=kr(f, (0, 0), (4, -30, "wy"), (10, 8), (18, 0)))
    q.obr("Szal", rx=kr(f, (0, 0), (4, 26, "wy"), (9, -12), (14, 5), (18, 0)))
    for n in NOGI:
        q.obr(n, rx=kr(f, (0, 0), (4, 12), (10, -4), (18, 0)))


def unik(q, f):                                              # 0,9 s: jedno mocne uderzenie skrzydeł w dół — wyskakuje w górę i w tył (szczyt w klatce 8), opada na miejsce
    q.prz("Cialo", y=kr(f, (0, 0), (2, -0.3, "wy"), (8, 2.7, "wy3"), (12, 2.8), (20, 0, "we"), (22, -0.2), (27, 0)),
          z=kr(f, (0, 0), (2, 0), (8, -1.3, "wy"), (13, -1.3), (22, 0, "s"), (27, 0)))
    q.obr("Cialo", rx=kr(f, (0, 0), (2, 8), (8, -18, "wy"), (13, -14), (20, 8, "we"), (24, 0), (27, 0)))
    _skrzydla(q, kr(f, (0, 0), (2, 118, "wy"), (6, 20, "we3"), (9, 60, "s"), (12, 112, "wy"), (16, 36, "we"), (20, 70), (23, 10), (27, 0)),
              przod=kr(f, (0, 0), (2, -10), (6, 26, "we3"), (12, 0), (27, 0)),
              lotki=kr(f, (0, 0), (2, 34, "wy"), (6, -8, "we3"), (12, 34), (16, 0), (20, 24), (27, 0)),
              skret=kr(f, (0, 0), (2, -14), (6, 24, "we3"), (12, -10), (16, 18), (27, 0)))
    q.obr("Glowa", rx=kr(f, (0, 0), (2, -10), (8, 22, "wy"), (13, 20), (20, -8), (27, 0)))
    q.obr("Czub", rx=kr(f, (0, 0), (6, 26), (10, -16), (16, 14), (22, -8), (27, 0)))
    for n in NOGI:
        q.obr(n, rx=kr(f, (0, 0), (2, 16), (8, 40, "wy"), (13, 34), (20, -16, "we"), (23, 0), (27, 0)))
    q.obr("Ogon", rx=kr(f, (0, 0), (6, -36), (13, -24), (20, 18), (24, -4), (27, 0)))
    q.obr("Szal", rx=kr(f, (0, 0), (8, 30, "wy"), (13, 20), (20, -20), (24, 6), (27, 0)))


def upadek(q, f):                                            # 2,0 s: chwieje się, skrzydła opadają, pada na pierś ze skrzydłami na boki, czub klapie
    kat = kr(f, (0, 0), (10, -8), (22, 6), (30, -4), (36, 4), (48, 84, "we"), (51, 78), (54, 84), (60, 84))
    q.wokol("Cialo", kat, OS_STOP)
    q.prz("Cialo", y=kr(f, (36, 0), (48, 0.55, "we"), (60, 0.55)) + drg(f, 48, -0.06, 6, 4))   # leży na piersi, nie wchodzi w ziemię
    q.obr("Cialo", rz=kr(f, (0, 0), (10, 7), (22, -7), (30, 5), (36, 0), (60, 0)))
    q.obr("Glowa", rx=kr(f, (0, 0), (10, 10), (22, -14), (36, -6), (48, -62, "we"), (52, -50), (56, -58), (60, -58)),
          ry=kr(f, (0, 0), (10, -18), (22, 18), (30, -8), (36, 0), (48, 26, "we"), (60, 26)))
    q.obr("Czub", rx=kr(f, (0, 0), (36, 0), (48, -30, "we"), (52, 26), (56, 40, "wy"), (60, 40)))
    _skrzydla(q, kr(f, (0, 0), (10, 18), (22, 34), (36, 46), (48, 82, "we"), (51, 74), (54, 80), (60, 80)),
              lotki=kr(f, (0, 0), (22, 10), (36, 16), (48, 8), (60, 8)), przod=kr(f, (36, 0), (48, 14), (60, 14)))
    q.obr("LotkiL", rz=drg(f, 49, 10, 5, 4))
    q.obr("LotkiP", rz=-drg(f, 50, 10, 5, 4))
    for n, zn in (("NogaL", 1), ("NogaP", -1)):
        q.obr(n, rx=kr(f, (0, 0), (36, 0), (48, -70, "we"), (52, -60 + 10 * zn), (60, -64)))
    q.obr("Ogon", rx=kr(f, (0, 0), (36, 0), (44, -30), (48, 20, "we"), (53, -10), (57, 4), (60, 0)))
    q.obr("Szal", rx=kr(f, (0, 0), (36, 0), (48, -60, "we"), (60, -60)))


def wiwat(q, f):                                             # 2,0 s: rozkłada skrzydła na całą szerokość, dwa dumne uderzenia, łeb w górę
    rozlozone = kr(f, (0, 0), (10, 1, "wy"), (50, 1), (60, 0, "s"))
    bicie = sum(luk(f, a, a + 14, 1.0) for a in (16, 32))
    q.prz("Cialo", y=kr(f, (0, 0), (6, -0.15), (10, 0.2, "wy"), (50, 0.2), (60, 0)) + 0.5 * bicie)
    q.obr("Cialo", rx=-10 * rozlozone + 4 * bicie)
    q.obr("Glowa", rx=-26 * rozlozone - 8 * bicie, ry=kr(f, (10, 0), (20, 12, "s"), (36, -12, "s"), (50, 0, "s"), (60, 0)))
    q.obr("Czub", rx=14 * rozlozone - 20 * bicie)
    _skrzydla(q, 96 * rozlozone - 46 * bicie, przod=10 * rozlozone + 14 * bicie, lotki=30 * rozlozone - 18 * bicie, skret=10 * bicie)
    for n in NOGI:
        q.obr(n, rx=22 * bicie)
    q.obr("Ogon", rx=-22 * rozlozone + 16 * bicie)
    q.obr("Szal", rx=14 * rozlozone + 14 * bicie)


def dodaj(p):
    nagraj(p, "idle", 72, idle, True)
    nagraj(p, "ruch", 24, ruch, True)
    nagraj(p, "atak", 27, atak)
    nagraj(p, "umiejetnosc", 48, piora)
    nagraj(p, "uscisk_korzeni", 51, klatka)
    nagraj(p, "trafienie", 18, trafienie)
    nagraj(p, "unik", 27, unik)
    nagraj(p, "upadek", 60, upadek)
    nagraj(p, "wiwat", 60, wiwat)
