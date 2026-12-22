# -*- coding: utf-8 -*-
"""DRILLHORN NARWHAL — klipy ruchu i walki (30 kl./s). Charakter: łobuz z wiertarką; znika pod lodem i wyskakuje tam, gdzie nie patrzysz.

Pod lód schodzi naprawdę (kości jadą w dół); przerębel „Kra” chowa się razem z nim, gdy płynie. Róg kręci się wokół
WŁASNEJ osi (`_wiertlo`), dlatego jego obrót liczy macierz, a nie jeden kąt.
CHWILE = klatka trafienia; Brine Spout gra „z miejsca” (klatka 13).
"""
import math

from swiat.gory_potwory.klipy.narzedzia import drg, fala, kr, luk, nagraj
from swiat.postacie.biblioteka.postac import katy_z_macierzy

CHWILE = {"atak": 12, "umiejetnosc": 40, "kwasny_plusk": 13, "trafienie": 4, "unik": 8}
KROK_STUDY = 7.0
OS_ROGU = (0.0, math.cos(math.radians(62)), math.sin(math.radians(62)))
POD = -7.6                                                    # tak głęboko chowa się cały kadłub


def _wiertlo(q, kat):
    x, y, z = OS_ROGU
    a = math.radians(kat)
    c, s, t = math.cos(a), math.sin(a), 1 - math.cos(a)
    m = ((t * x * x + c, t * x * y - s * z, t * x * z + s * y), (t * x * y + s * z, t * y * y + c, t * y * z - s * x),
         (t * x * z - s * y, t * y * z + s * x, t * z * z + c))
    q.obr("Rog", *katy_z_macierzy(m))


def _pletwy(q, rz, rx=0.0):
    q.obr("PletwaL", rz=rz, rx=rx)
    q.obr("PletwaP", rz=-rz, rx=rx)


def idle(q, f):                                              # 3,0 s: kołysze się na wodzie, chlapie płetwą, co jakiś czas uruchamia wiertło
    t = f / 90.0
    q.prz("Cialo", y=0.22 * fala(t, 2))
    q.obr("Cialo", rx=2.5 * fala(t, 2, 0.2), rz=2.5 * fala(t))
    q.obr("Glowa", ry=kr(f, (0, 0), (18, 0), (28, 20), (44, 20), (54, 0), (90, 0)), rx=-2.5 * fala(t, 2, 0.1), rz=2 * fala(t, 1, 0.3))
    q.obr("Ogon", ry=16 * fala(t, 2), rx=6 * fala(t, 2, 0.25))
    _pletwy(q, 7 * fala(t, 2, 0.1) + 22 * sum(luk(f, a, a + 6, 1) for a in (60, 67)))
    _wiertlo(q, kr(f, (0, 0), (62, 0), (82, 1080, "s"), (90, 1080)))


def ruch(q, f):                                              # 1,6 s: płynie pod lodem, nad lodem tylko róg, czoło i tnąca płetwa ogonowa
    t = f / 48.0
    q.prz("Cialo", y=-4.35 + 0.3 * fala(t, 1))
    q.obr("Cialo", rx=12 + 5 * fala(t, 1, 0.25))
    q.obr("Glowa", rx=-10 - 4 * fala(t, 1, 0.2), ry=6 * fala(t))
    q.prz("Kra", y=-1.3)
    q.obr("Ogon", ry=24 * fala(t), rx=8 * fala(t, 2))
    q.prz("Ogon", z=1.6 + 0.3 * fala(t, 1, 0.3), y=-0.25)
    _pletwy(q, 20)
    _wiertlo(q, 1440 * t)


def atak(q, f):                                              # 0,9 s: rozkręca wiertło i dźga (klatka 12)
    q.prz("Cialo", z=kr(f, (0, 0), (7, -0.8, "wy"), (12, 1.5, "we3"), (16, 1.3), (27, 0)), y=kr(f, (0, 0), (7, 0.5, "wy"), (12, -0.4, "we3"), (27, 0)))
    q.obr("Cialo", rx=kr(f, (0, 0), (7, -14, "wy"), (12, 26, "we3"), (16, 22), (27, 0)))
    q.obr("Glowa", rx=kr(f, (0, 0), (7, -12, "wy"), (12, 14, "we3"), (17, 8), (27, 0)))
    _pletwy(q, kr(f, (0, 0), (7, 34, "wy"), (12, -8, "we3"), (27, 0)))
    q.obr("Ogon", rx=kr(f, (0, 0), (7, 14), (12, -22, "we3"), (20, 8), (27, 0)))
    _wiertlo(q, kr(f, (0, 0), (14, 1440, "we"), (27, 1800, "wy")))


def breach(q, f):                                            # 2,3 s: nurkuje, płetwa podpływa pod cel, wyskakuje wysoko i spada (klatka 40)
    y = kr(f, (0, 0), (4, 0.6, "wy"), (12, POD, "we"), (23, POD), (31, 5.4, "wy3"), (34, 5.6), (40, -0.4, "we3"), (44, 0.5), (50, POD * 0.62, "s"), (56, POD * 0.62), (66, 0.2), (72, 0))
    z = kr(f, (0, 0), (12, 0), (23, 4.4), (31, 5.2), (40, 7.4), (46, 7.4), (54, 0), (72, 0))
    q.prz("Cialo", y=y, z=z)
    q.obr("Cialo", rx=kr(f, (0, 0), (4, -10), (12, 38, "we"), (22, -28), (31, -20), (35, 12), (40, 58, "we3"), (46, 30), (54, 0), (66, -5), (72, 0)),
          rz=kr(f, (23, 0), (32, 12), (40, 0)))
    q.obr("Glowa", rx=kr(f, (0, 0), (4, -8), (12, 10), (23, -12), (34, -6), (40, 12, "we"), (50, 0), (72, 0)))
    _pletwy(q, kr(f, (0, 0), (4, 30), (12, 0), (24, 0), (31, 48, "wy"), (36, 52), (40, 14, "we"), (72, 0)))
    q.prz("Ogon", z=kr(f, (0, 0), (10, 0), (22, 6.0, "s"), (24, 6.0), (50, 6.0), (51, 0), (72, 0)), y=kr(f, (0, 0), (20, 0), (24, -4.2, "we"), (52, -4.2), (64, 0), (72, 0)))
    q.obr("Ogon", ry=20 * math.sin(2 * math.pi * f / 8.0) * kr(f, (0, 0), (10, 1), (22, 1), (24, 0)))
    q.prz("Kra", y=kr(f, (0, 0), (10, 0), (13, -0.15), (22, 0), (30, 0.35, "wy"), (34, 0), (39, 0), (41, -0.5, "we"), (46, 0.15), (72, 0)))
    _wiertlo(q, kr(f, (0, 0), (12, 720, "we"), (31, 2520), (40, 2880), (72, 2880)))


def solanka(q, f):                                           # 1,5 s: nabiera wody (pęcznieje w dół), odchyla łeb i pluje fontanną (klatka 13)
    drz = math.sin(2 * math.pi * f / 2.6) * kr(f, (13, 0), (15, 1), (27, 1), (31, 0))
    q.prz("Cialo", y=kr(f, (0, 0), (9, -1.1, "wy"), (13, 0.75, "we3"), (28, 0.6), (45, 0)), z=kr(f, (0, 0), (9, -0.5), (13, 0.5, "we3"), (28, 0.4), (45, 0)))
    q.obr("Cialo", rx=kr(f, (0, 0), (9, 8, "wy"), (13, -6, "we3"), (28, -5), (45, 0)) + 0.6 * drz)
    q.obr("Glowa", rx=kr(f, (0, 0), (9, 15, "wy"), (13, -24, "we3"), (28, -20), (38, 5), (45, 0)) + 1.6 * drz)
    _pletwy(q, kr(f, (0, 0), (9, 40, "wy"), (13, -6, "we3"), (28, 0), (45, 0)) + 4 * drz)
    q.obr("Ogon", rx=kr(f, (0, 0), (9, -14), (13, 24, "we3"), (28, 16), (45, 0)))
    _wiertlo(q, kr(f, (0, 0), (45, 360, "s")))


def trafienie(q, f):                                         # 0,7 s: odrzuca go w tył, zapada się po szyję i wypływa
    q.prz("Cialo", y=kr(f, (0, 0), (4, -1.3, "wy"), (12, 0.35), (17, -0.1), (21, 0)), z=kr(f, (0, 0), (4, -0.8, "wy"), (21, 0)))
    q.obr("Cialo", rx=kr(f, (0, 0), (4, -13, "wy"), (12, 5), (21, 0)), rz=kr(f, (0, 0), (4, 6), (12, -3), (21, 0)))
    q.obr("Glowa", ry=kr(f, (0, 0), (3, 22, "wy"), (8, -16), (14, 5), (21, 0)))
    _pletwy(q, kr(f, (0, 0), (4, 36, "wy"), (21, 0)))
    q.obr("Ogon", ry=kr(f, (0, 0), (4, -26, "wy"), (12, 12), (21, 0)))
    _wiertlo(q, kr(f, (0, 0), (21, -360, "wy")))


def unik(q, f):                                              # 0,9 s: chlup pod lód (klatka 8), nad wodą zostaje sam czubek rogu, wynurza się
    q.prz("Cialo", y=kr(f, (0, 0), (2, 0.3), (8, -7.0, "we"), (15, -7.0), (22, 0.6, "wy"), (27, 0)))
    q.obr("Cialo", rx=kr(f, (0, 0), (8, -8), (15, -8), (22, 4), (27, 0)))
    q.obr("Glowa", rx=kr(f, (0, 0), (8, -16), (15, -16), (23, 5), (27, 0)))
    _pletwy(q, kr(f, (0, 0), (3, 46, "wy"), (8, 60), (15, 20), (27, 0)))
    q.prz("Kra", y=drg(f, 7, -0.25, 9, 6))
    q.obr("Ogon", rx=kr(f, (0, 0), (8, -16), (15, 12), (27, 0)))
    _wiertlo(q, kr(f, (0, 0), (27, 720)))


def upadek(q, f):                                            # 2,3 s: wiertło staje, przewraca się na bok i unosi na wodzie brzuchem do góry
    q.prz("Cialo", y=kr(f, (0, 0), (8, 0.7, "wy"), (22, -0.6), (32, -0.2), (46, -1.2, "we"), (70, -1.0)) + 0.12 * math.sin(f / 5.0) * kr(f, (46, 0), (52, 1), (64, 1), (70, 0)),
          x=kr(f, (30, 0), (46, 1.0), (70, 1.0)))
    q.obr("Cialo", rz=kr(f, (0, 0), (10, 9), (22, -11), (32, 5), (46, -74, "we"), (52, -66), (58, -71), (70, -70)), rx=kr(f, (0, 0), (10, -12), (32, 0), (46, -16), (70, -16)))
    q.obr("Glowa", rx=kr(f, (0, 0), (10, -16), (22, 8), (46, -14), (70, -10)), rz=kr(f, (40, 0), (50, -14), (70, -14)))
    _pletwy(q, kr(f, (0, 0), (10, 40, "wy"), (22, 10), (46, 48, "we"), (52, 30), (70, 36)))
    q.obr("Ogon", rx=kr(f, (0, 0), (10, 18), (30, -10), (50, 34), (70, 34)), rz=kr(f, (34, 0), (50, 20), (70, 20)))
    q.prz("Ogon", y=kr(f, (34, 0), (56, -1.3), (70, -1.3)))
    _wiertlo(q, kr(f, (0, 0), (30, 900, "wy3"), (70, 900)))


def wiwat(q, f):                                             # 2,1 s: salto w tył nad przeręblem i plusk
    q.prz("Cialo", y=kr(f, (0, 0), (10, -4.8, "s"), (20, 7.6, "wy3"), (24, 7.8), (34, -2.6, "we"), (42, 0.5), (48, -0.15), (54, 0)))
    q.obr("Cialo", rx=kr(f, (0, 0), (10, 10), (14, 0), (34, -360, "l"), (63, -360)))
    _pletwy(q, kr(f, (0, 0), (10, 0), (18, 60, "wy"), (30, 60), (36, 0), (44, 34), (52, 0)))
    q.obr("Ogon", ry=20 * math.sin(2 * math.pi * f / 9.0) * kr(f, (0, 0), (6, 1), (52, 1), (63, 0)))
    q.prz("Kra", y=drg(f, 13, 0.4, 9, 5) + drg(f, 33, -0.5, 9, 6))
    _wiertlo(q, kr(f, (0, 0), (40, 2880), (63, 2880)))


def dodaj(p):
    nagraj(p, "idle", 90, idle, True)
    nagraj(p, "ruch", 48, ruch, True)
    nagraj(p, "atak", 27, atak)
    nagraj(p, "umiejetnosc", 72, breach)
    nagraj(p, "kwasny_plusk", 45, solanka)
    nagraj(p, "trafienie", 21, trafienie)
    nagraj(p, "unik", 27, unik)
    nagraj(p, "upadek", 70, upadek)
    nagraj(p, "wiwat", 63, wiwat)
