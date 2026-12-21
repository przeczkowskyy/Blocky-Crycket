# -*- coding: utf-8 -*-
"""RIMEBEARD YETI — klipy ruchu i walki (30 kl./s). Charakter: powolny i straszny; najpierw mrozi, potem miażdży.

Zaczyna walkę jako zaspa (`przebudzenie`) i kończy ją jako zaspa (`upadek`).
CHWILE = klatka trafienia. KROK_STUDY = ile studów przechodzi w jednym cyklu chodu.
"""
import math

from swiat.gory_potwory.klipy.narzedzia import drg, fala, kr, luk, nagraj

CHWILE = {"atak": 14, "umiejetnosc": 13, "miazdzacy_cios": 36, "trafienie": 4, "unik": 10}
KROK_STUDY = 3.4
RECE = (("L", 1), ("P", -1))


def _zaspa(q, ile):
    """Zwinięty w zaspę (ile = 0…1): tułów siada na ziemi, łeb chowa się pod nawis, ręce i nogi wsuwają się pod kopułę."""
    q.prz("Cialo", y=-1.75 * ile, z=0.3 * ile)
    q.obr("Piers", rx=16 * ile)
    q.obr("Glowa", rx=38 * ile)
    q.prz("Glowa", z=-1.1 * ile, y=-0.5 * ile)
    for s, zn in RECE:
        q.obr("Ramie" + s, rx=24 * ile, rz=zn * 10 * ile)
        q.prz("Ramie" + s, x=-zn * 0.9 * ile, y=0.9 * ile, z=-0.8 * ile)
        q.obr("Noga" + s, rx=-30 * ile)
        q.prz("Noga" + s, y=1.1 * ile, x=-zn * 0.3 * ile)


def idle(q, f):                                              # 3,0 s: ciężki oddech
    t = f / 90.0
    q.prz("Piers", y=0.1 * fala(t))
    q.obr("Piers", rx=1.6 * fala(t, 1, 0.08))
    q.obr("Glowa", rx=2.5 * fala(t, 1, -0.12), ry=kr(f, (0, 0), (40, 0), (50, 10), (64, 10), (74, 0), (90, 0)))
    q.obr("Broda", rx=3 * fala(t, 1, -0.25))
    for s, zn in RECE:
        q.obr("Ramie" + s, rz=zn * 1.5 * fala(t, 1, 0.1))
        q.prz("Ramie" + s, y=-0.1 * fala(t))                 # pięści zostają na ziemi


def przebudzenie(q, f):                                      # 2,0 s (tylko na start): zaspa pęka, yeti wstaje i otrzepuje śnieg
    ile = kr(f, (0, 1), (8, 1), (11, 0.94), (13, 1), (16, 0.92), (18, 1), (34, -0.06, "s"), (40, 0), (60, 0))
    _zaspa(q, ile)
    otrz = kr(f, (36, 0), (39, 1), (50, 1), (54, 0))
    q.obr("Piers", ry=9 * otrz * math.sin(2 * math.pi * (f - 36) / 5.0), rz=4 * otrz * math.sin(2 * math.pi * (f - 36) / 5.0 + 1.0))
    q.obr("Glowa", ry=-12 * otrz * math.sin(2 * math.pi * (f - 37) / 5.0), rx=kr(f, (22, 0), (32, -18), (40, 0)))
    q.obr("Broda", rx=drg(f, 34, 10, 7, 6))


def ruch(q, f):                                              # 1,3 s: długie kroki na pięściach
    t = f / 39.0
    q.prz("Cialo", y=0.14 * fala(t, 2, 0.1))
    q.obr("Piers", rz=4 * fala(t), ry=5 * fala(t, 1, 0.25), rx=2 * fala(t, 2))
    q.obr("Glowa", rz=-3 * fala(t), rx=2 * fala(t, 2, -0.1))
    q.obr("Broda", rx=4 * fala(t, 2, -0.3))
    for s, zn in RECE:
        w = fala(t, 1, 0.0 if zn > 0 else 0.5)               # > 0: ręka idzie w przód w powietrzu
        q.obr("Ramie" + s, rx=-9 - 13 * w)
        q.prz("Ramie" + s, y=0.3 * max(0.0, w))
        q.obr("Dlon" + s, rx=10 * max(0.0, w))
        q.obr("Noga" + s, rx=-18 * fala(t, 1, 0.5 if zn > 0 else 0.0))


def atak(q, f):                                              # 1,0 s: cios pięścią z góry (klatka 14)
    q.prz("Cialo", z=kr(f, (0, 0), (8, -0.4), (14, 1.3, "we3"), (18, 1.4), (30, 0)))
    q.obr("Piers", rx=kr(f, (0, 0), (8, -12), (14, 15, "we3"), (18, 12), (30, 0)), ry=kr(f, (0, 0), (8, 14), (14, -10, "we3"), (30, 0)), rz=kr(f, (0, 0), (8, -6), (14, 5), (30, 0)))
    q.obr("RamieP", rx=kr(f, (0, 0), (8, -118, "wy"), (10, -122), (14, -6, "we3"), (17, 2), (30, 0)), rz=kr(f, (0, 0), (8, 14), (14, -4), (30, 0)))
    q.obr("PrzedramieP", rx=kr(f, (0, 0), (8, -30), (14, 6, "we3"), (30, 0)))
    q.prz("RamieP", y=kr(f, (0, 0), (14, 0), (15, 0.25), (19, 0), (30, 0)))
    q.obr("RamieL", rx=kr(f, (0, 0), (8, 6), (14, -8), (30, 0)))
    q.obr("Glowa", rx=kr(f, (0, 0), (8, -12), (14, 10, "we3"), (30, 0)))
    q.obr("Broda", rx=drg(f, 14, 12, 7, 6))


def mrozny_oddech(q, f):                                     # 1,6 s: krótki, głęboki wdech, pochyla się nisko i dmucha po ziemi (wydech od klatki 13)
    drz = math.sin(2 * math.pi * f / 2.5) * kr(f, (12, 0), (14, 1), (33, 1), (37, 0))
    q.prz("Cialo", z=kr(f, (0, 0), (9, -0.55, "wy"), (13, 0.8, "we3"), (34, 0.8), (48, 0)), y=kr(f, (0, 0), (9, 0.12), (13, -0.3, "we3"), (34, -0.3), (48, 0)))
    q.obr("Piers", rx=kr(f, (0, 0), (9, -17, "wy"), (10, -18), (13, 22, "we3"), (34, 20), (48, 0)) + 0.7 * drz)
    q.obr("Glowa", rx=kr(f, (0, 0), (9, -26, "wy"), (10, -27), (13, 12, "we3"), (34, 10), (48, 0)) + 1.3 * drz,
          ry=kr(f, (13, 0), (20, 7, "s"), (28, -7, "s"), (34, 0), (48, 0)))
    q.prz("Glowa", z=kr(f, (0, 0), (9, -0.3), (13, 0.75, "we3"), (34, 0.75), (48, 0)))
    q.obr("Broda", rx=kr(f, (0, 0), (9, 16), (13, -34, "we3"), (34, -28), (40, 8), (44, -3), (48, 0)) + 6 * drz)
    for s, zn in RECE:
        q.obr("Ramie" + s, rx=kr(f, (0, 0), (9, -12), (13, 6, "we3"), (48, 0)), rz=zn * kr(f, (0, 0), (9, -14, "wy"), (13, 9, "we3"), (34, 9), (48, 0)))
        q.prz("Ramie" + s, y=kr(f, (0, 0), (9, 0.4), (13, 0.0, "we3"), (48, 0)))


def miazdzacy_cios(q, f):                                    # 1,9 s: zgarnia śnieg oburącz, ugniata głaz nad głową, rzuca (klatka 36)
    q.prz("Cialo", z=kr(f, (0, 0), (12, 0.3), (28, -0.5), (36, 1.0, "we3"), (42, 1.1), (57, 0)), y=kr(f, (0, 0), (12, -0.25), (28, 0.15), (36, -0.1), (57, 0)))
    q.obr("Piers", rx=kr(f, (0, 0), (12, 16), (26, -12, "s"), (31, -15), (36, 20, "we3"), (42, 16), (57, 0)))
    q.obr("Glowa", rx=kr(f, (0, 0), (12, 10), (26, -20), (31, -24), (36, 8, "we3"), (57, 0)))
    for s, zn in RECE:
        q.obr("Ramie" + s, rx=kr(f, (0, 0), (12, -10), (26, -150, "s"), (31, -158), (36, -42, "we3"), (40, -24), (57, 0)),
              rz=zn * kr(f, (0, 0), (6, -8), (12, 16), (26, 22), (31, 22), (36, 6), (57, 0)))
        q.obr("Przedramie" + s, rx=kr(f, (0, 0), (12, 8), (26, 36), (31, 40), (36, -10, "we3"), (57, 0)))
        q.prz("Ramie" + s, y=kr(f, (0, 0), (12, 0.2), (20, 0), (57, 0)))
        q.obr("Dlon" + s, rz=zn * kr(f, (0, 0), (12, 20), (31, 30), (36, 0), (57, 0)))
    q.obr("Broda", rx=kr(f, (0, 0), (26, 12), (36, -24, "we3"), (42, 10), (48, -5), (57, 0)))


def trafienie(q, f):                                         # 0,7 s: odpada płat śniegu, yeti warczy
    q.prz("Cialo", z=kr(f, (0, 0), (4, -0.7, "wy"), (21, 0)))
    q.obr("Piers", rx=kr(f, (0, 0), (4, -11, "wy"), (10, 6), (21, 0)), ry=kr(f, (0, 0), (4, 8), (21, 0)))
    q.obr("Glowa", ry=kr(f, (0, 0), (3, 18), (7, -14), (10, 0), (21, 0)), rx=kr(f, (0, 0), (4, -14), (10, 12, "we"), (14, 10), (21, 0)))
    q.prz("Glowa", z=kr(f, (0, 0), (8, 0), (11, 0.5, "we"), (15, 0.4), (21, 0)))
    q.obr("Broda", rx=kr(f, (0, 0), (10, 0), (12, -22), (15, -18), (21, 0)))
    for s, zn in RECE:
        q.prz("Ramie" + s, y=kr(f, (0, 0), (4, 0.3), (21, 0)))
        q.obr("Ramie" + s, rz=zn * kr(f, (0, 0), (4, -8), (21, 0)))


def unik(q, f):                                              # 0,9 s: ciężki krok w tył z zasłoną przedramieniem
    q.prz("Cialo", z=kr(f, (0, 0), (3, 0.1), (10, -1.7, "wy"), (17, -1.7), (27, 0)), y=luk(f, 3, 10, 0.25) + drg(f, 10, -0.08, 6, 3))
    q.obr("Piers", rx=kr(f, (0, 0), (10, -9, "wy"), (17, -9), (27, 0)), ry=kr(f, (0, 0), (10, -16, "wy"), (17, -16), (27, 0)))
    q.obr("RamieL", rx=kr(f, (0, 0), (9, -74, "wy"), (17, -74), (27, 0)), ry=kr(f, (0, 0), (9, -34, "wy"), (17, -34), (27, 0)))
    q.obr("PrzedramieL", rx=kr(f, (0, 0), (9, -36), (17, -36), (27, 0)))
    q.obr("Glowa", rx=kr(f, (0, 0), (9, 12), (17, 12), (27, 0)), ry=kr(f, (0, 0), (9, 12), (17, 12), (27, 0)))
    q.obr("RamieP", rx=kr(f, (0, 0), (10, -8), (27, 0)))
    q.prz("RamieP", y=kr(f, (0, 0), (10, 0.3), (27, 0)))
    for s, zn in RECE:
        q.obr("Noga" + s, rx=kr(f, (0, 0), (5, 18), (10, -8), (17, 0), (22, -14), (27, 0)))


def upadek(q, f):                                            # 2,5 s: klęka, pada twarzą w śnieg i znów wygląda jak zaspa
    ile = kr(f, (0, 0), (10, -0.05), (24, 0.5, "s"), (34, 0.45), (50, 1.0, "we"), (75, 1.0))
    _zaspa(q, ile)
    q.prz("Cialo", y=drg(f, 50, -0.1, 7, 4))
    q.obr("Piers", rz=kr(f, (0, 0), (10, 4), (24, -5), (34, 3), (50, 0), (75, 0)), rx=kr(f, (34, 0), (44, 10), (50, 0)))
    q.obr("Glowa", rx=kr(f, (0, 0), (10, -16), (24, 6), (34, -6), (50, 0), (75, 0)))
    q.obr("Broda", rx=kr(f, (0, 0), (10, 10), (24, -8), (75, 0)))


def wiwat(q, f):                                             # 2,0 s: bije pięściami w ziemię, na zmianę
    q.obr("Glowa", rx=kr(f, (0, 0), (8, -22, "wy"), (50, -22), (60, 0)) + 3 * math.sin(2 * math.pi * f / 6.0) * kr(f, (0, 0), (8, 1), (50, 1), (60, 0)))
    q.obr("Broda", rx=6 * math.sin(2 * math.pi * f / 6.0 + 1.0) * kr(f, (0, 0), (8, 1), (50, 1), (60, 0)))
    for s, zn in RECE:
        uderz = (10, 30) if zn > 0 else (20, 40)
        rx = sum(kr(f, (a - 8, 0), (a - 2, -58, "wy"), (a + 2, 3, "we3"), (a + 6, 0)) for a in uderz)
        q.obr("Ramie" + s, rx=rx)
        q.prz("Ramie" + s, y=sum(luk(f, a + 2, a + 6, 0.15) for a in uderz))
    q.prz("Cialo", y=sum(drg(f, a + 2, -0.12, 6, 3) for a in (10, 20, 30, 40)))
    q.obr("Piers", rz=kr(f, (0, 0), (8, 5), (12, -4), (18, -5), (22, 4), (28, 5), (32, -4), (38, -5), (42, 4), (52, 0), (60, 0)),
          rx=kr(f, (0, 0), (8, -6), (50, -6), (60, 0)))


def dodaj(p):
    nagraj(p, "idle", 90, idle, True)
    nagraj(p, "przebudzenie", 60, przebudzenie)
    nagraj(p, "ruch", 39, ruch, True)
    nagraj(p, "atak", 30, atak)
    nagraj(p, "umiejetnosc", 48, mrozny_oddech)
    nagraj(p, "miazdzacy_cios", 57, miazdzacy_cios)
    nagraj(p, "trafienie", 21, trafienie)
    nagraj(p, "unik", 27, unik)
    nagraj(p, "upadek", 75, upadek)
    nagraj(p, "wiwat", 60, wiwat)
