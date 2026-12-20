# -*- coding: utf-8 -*-
"""CRAGTOOTH MARMOT — klipy ruchu i walki (30 kl./s). Charakter: czujny i szybki; stoi słupka, gwiżdże, znika w norze.

CHWILE = klatka trafienia (atak ma dwa cięcia: 8 i 15). KROK_STUDY = ile studów przechodzi w jednym cyklu biegu.
"""
import math

from swiat.gory_potwory.klipy.narzedzia import drg, fala, kr, luk, nagraj

CHWILE = {"atak": 8, "atak_2": 15, "umiejetnosc": 22, "skupienie": 18, "trafienie": 3, "unik": 6}
KROK_STUDY = 2.4
STOPY, REKI = ("StopaL", "StopaP"), ("RekaL", "RekaP")
OS_STOP = (-0.05, 0.4)                                       # linia stóp od stawu Cialo: (dy, dz)
OS_ZADU = (-0.4, -0.95)                                      # punkt, na którym przewraca się na grzbiet


def idle(q, f):                                              # 2,2 s: stoi słupka, rozgląda się, węszy
    t = f / 66.0
    q.prz("Cialo", y=0.03 * fala(t, 2))
    q.obr("Glowa", ry=kr(f, (0, 0), (10, 36, "wy"), (24, 36), (34, -32, "wy"), (50, -32), (60, 0), (66, 0)),
          rx=kr(f, (0, 0), (10, -6), (24, -6), (26, 3), (28, -6), (30, 3), (32, -6), (34, 0), (66, 0)))
    q.obr("Cialo", ry=kr(f, (0, 0), (12, 8), (26, 8), (38, -8), (52, -8), (62, 0), (66, 0)))
    for n, zn in (("RekaL", 1), ("RekaP", -1)):
        q.obr(n, rx=3 * fala(t, 2, 0.2 * zn))
    q.obr("Ogon", ry=kr(f, (0, 0), (36, 0), (40, 14), (44, -12), (48, 8), (52, 0), (66, 0)))


def ruch(q, f):                                              # 0,8 s: szybki bieg na czterech łapach
    t = f / 24.0
    q.wokol("Cialo", 50, OS_STOP, STOPY)
    q.prz("Cialo", y=0.12 * fala(t, 2) - 0.05)
    q.obr("Cialo", rx=4 * fala(t, 2, 0.15))
    q.obr("Glowa", rx=-42 + 5 * fala(t, 2, -0.1))
    q.obr("RekaL", rx=-26 + 36 * fala(t))
    q.obr("RekaP", rx=-26 - 36 * fala(t))
    q.obr("StopaL", rx=-24 * fala(t, 1, 0.5))
    q.obr("StopaP", rx=-24 * fala(t))
    q.obr("Ogon", rx=-30 + 10 * fala(t, 2, -0.3))


def atak(q, f):                                              # 0,8 s: dwa szybkie cięcia pazurami (klatki 8 i 15)
    q.prz("Cialo", z=kr(f, (0, 0), (4, -0.2), (8, 1.1, "we3"), (15, 1.4), (24, 0)), y=luk(f, 4, 9, 0.2))
    q.wokol("Cialo", kr(f, (0, 0), (4, -6), (8, 14, "we3"), (15, 16), (24, 0)), OS_STOP, STOPY)
    q.obr("Cialo", ry=kr(f, (0, 0), (4, -22), (8, 20, "we3"), (11, 24), (15, -22, "we3"), (18, -24), (24, 0)))
    q.obr("RekaP", rx=kr(f, (0, 0), (4, -115, "wy"), (8, 26, "we3"), (11, 30), (24, 0)), rz=kr(f, (0, 0), (4, 30), (8, -20), (24, 0)))
    q.obr("RekaL", rx=kr(f, (0, 0), (8, 0), (11, -115, "wy"), (15, 26, "we3"), (18, 30), (24, 0)), rz=kr(f, (0, 0), (8, 0), (11, -30), (15, 20), (24, 0)))
    q.obr("Glowa", rx=kr(f, (0, 0), (4, -10), (8, 0), (24, 0)), ry=kr(f, (0, 0), (4, 16), (8, -14), (11, -16), (15, 14), (24, 0)))


def rozszarpanie(q, f):                                      # 1,4 s: skok na cel, pięć drapnięć, odskok (trafienie w klatce 22)
    q.prz("Cialo", z=kr(f, (0, 0), (8, -0.3), (14, 3.4, "wy"), (27, 3.4), (36, 0, "wy"), (42, 0)),
          y=luk(f, 8, 14, 1.5) + luk(f, 27, 36, 1.2) - kr(f, (0, 0), (8, 0.3), (10, 0), (36, 0), (38, 0.18), (42, 0)))
    q.wokol("Cialo", kr(f, (0, 0), (8, 18), (11, -10), (14, 22, "we"), (27, 22), (31, -16), (36, 8), (42, 0)) + (5 * math.sin(2 * math.pi * f / 4.8) if 14 < f < 27 else 0.0),
            OS_STOP, STOPY)
    drap = kr(f, (13, 0), (15, 1), (26, 1), (28, 0))
    for n, zn in (("RekaL", 1), ("RekaP", -1)):
        q.obr(n, rx=kr(f, (0, 0), (8, 30), (13, -110, "wy"), (14, -110), (27, -40), (33, -60), (42, 0)) * (1 - drap) + drap * (-50 + zn * 64 * math.sin(2 * math.pi * (f - 14) / 4.8)),
              rz=zn * kr(f, (0, 0), (13, -24), (27, -10), (42, 0)))
    q.obr("Glowa", rx=kr(f, (0, 0), (8, 10), (13, -20), (15, 6), (27, 6), (31, -14), (42, 0)))
    for n in STOPY:
        q.obr(n, rx=kr(f, (8, 0), (11, 30), (14, -10), (27, 0), (31, 34), (36, 0)))
    q.obr("Ogon", rx=kr(f, (0, 0), (8, -10), (12, 30), (16, 0), (27, 0), (31, 30), (38, 0)))


def skupienie(q, f):                                         # 1,2 s: staje słupka, nabiera powietrza, gwiżdże (klatka 18)
    drz = math.sin(2 * math.pi * f / 2.4) * kr(f, (17, 0), (19, 1), (28, 1), (32, 0))
    q.prz("Cialo", y=kr(f, (0, 0), (5, -0.1), (15, 0.14, "wy"), (17, 0.1), (30, 0.1), (36, 0)))
    q.wokol("Cialo", kr(f, (0, 0), (15, -10, "wy"), (18, 6, "we3"), (30, 6), (36, 0)), OS_STOP, STOPY)
    q.prz("Glowa", y=kr(f, (0, 0), (15, 0.18, "wy"), (18, 0.1), (30, 0.1), (36, 0)), z=0.03 * drz)
    q.obr("Glowa", rx=kr(f, (0, 0), (15, -28, "wy"), (18, 8, "we3"), (30, 8), (36, 0)) + 1.5 * drz)
    for n, zn in (("RekaL", 1), ("RekaP", -1)):
        q.obr(n, rx=kr(f, (0, 0), (15, 26), (18, -16, "we3"), (30, -16), (36, 0)), rz=zn * kr(f, (0, 0), (15, 30, "wy"), (18, 12), (30, 12), (36, 0)))
    q.obr("Ogon", rx=kr(f, (0, 0), (15, -14), (18, 10), (36, 0)))


def trafienie(q, f):                                         # 0,5 s: przewraca się na plecy i od razu wstaje
    q.wokol("Cialo", kr(f, (0, 0), (5, -84, "wy"), (8, -84), (15, 0, "s")), OS_ZADU)
    q.prz("Cialo", z=kr(f, (0, 0), (5, -0.5), (15, 0)), y=luk(f, 8, 15, 0.35))
    for n, zn in (("StopaL", 1), ("StopaP", -1)):
        q.obr(n, rx=kr(f, (0, 0), (4, -30), (7, 20 * zn), (10, -20 * zn), (15, 0)))
    for n, zn in (("RekaL", 1), ("RekaP", -1)):
        q.obr(n, rx=kr(f, (0, 0), (4, -70), (9, -40), (15, 0)), rz=zn * kr(f, (0, 0), (4, -30), (15, 0)))
    q.obr("Glowa", rx=kr(f, (0, 0), (3, -18), (7, 26), (15, 0)))
    q.obr("Ogon", rx=kr(f, (0, 0), (5, -40), (15, 0)))


def unik(q, f):                                              # 0,9 s: nurkuje w norę, wygląda z dziury obok, wraca tą samą drogą
    dol = -3.9
    q.prz("Cialo", y=kr(f, (0, 0), (2, 0.15), (6, dol, "we"), (8, dol), (12, -1.5, "wy3"), (16, -1.5), (19, dol, "we"), (21, dol), (26, 0.12, "wy3"), (27, 0)),
          x=kr(f, (0, 0), (6, 0), (8, 1.5), (19, 1.5), (21, 0), (27, 0)))
    q.obr("Glowa", rx=kr(f, (0, 0), (2, -14), (6, 20), (12, -10), (16, -10), (19, 20), (26, -8), (27, 0)), ry=kr(f, (8, 0), (13, -30), (16, -30), (19, 0)))
    for n, zn in (("RekaL", 1), ("RekaP", -1)):
        q.obr(n, rx=kr(f, (0, 0), (2, -40), (6, -150, "we"), (12, -30), (16, -30), (19, -150), (26, -20), (27, 0)), rz=zn * kr(f, (0, 0), (6, -14), (27, 0)))
    q.obr("Ogon", rx=kr(f, (0, 0), (5, 50), (8, 0), (27, 0)))


def upadek(q, f):                                            # 2,0 s: chwieje się, pada na grzbiet, łapy opadają
    q.obr("Cialo", rz=kr(f, (0, 0), (8, 12), (18, -12), (27, 8), (33, 0), (60, 0)))
    q.wokol("Cialo", kr(f, (0, 0), (27, -6), (33, -10), (44, -88, "we"), (47, -80), (50, -88), (60, -88)), OS_ZADU)
    q.prz("Cialo", y=drg(f, 44, -0.05, 6, 4))
    q.obr("Glowa", rx=kr(f, (0, 0), (8, 6), (27, 12), (40, -20), (46, 14), (60, 8)), ry=kr(f, (0, 0), (8, -14), (18, 14), (27, -8), (33, 0), (60, 0)))
    for n, zn in (("RekaL", 1), ("RekaP", -1)):
        q.obr(n, rx=kr(f, (0, 0), (27, 10), (40, -80), (46, -30), (52, -6), (60, -6)), rz=zn * kr(f, (0, 0), (8, 14), (27, 8), (44, -40), (52, -55, "wy"), (60, -55)))
    for n, zn in (("StopaL", 1), ("StopaP", -1)):
        q.obr(n, rx=kr(f, (33, 0), (44, -40), (48, -10 + 12 * zn), (54, 16), (60, 16)))
    q.obr("Ogon", rx=kr(f, (33, 0), (44, -50), (60, -50)))


def wiwat(q, f):                                             # 2,0 s: stoi słupka i gwiżdże w górę, trzy razy
    gwizd = sum(luk(f, a, a + 12, 1.0) for a in (12, 26, 40))
    q.prz("Cialo", y=kr(f, (0, 0), (6, -0.1), (12, 0.12, "wy"), (52, 0.12), (60, 0)) + 0.06 * gwizd)
    q.wokol("Cialo", kr(f, (0, 0), (12, -8, "wy"), (52, -8), (60, 0)), OS_STOP, STOPY)
    q.prz("Glowa", y=kr(f, (0, 0), (12, 0.15), (52, 0.15), (60, 0)))
    q.obr("Glowa", rx=kr(f, (0, 0), (12, -34, "wy"), (52, -34), (60, 0)) - 8 * gwizd)
    for n, zn in (("RekaL", 1), ("RekaP", -1)):
        q.obr(n, rx=kr(f, (0, 0), (12, -120, "wy"), (52, -120), (60, 0)) - 16 * gwizd, rz=zn * kr(f, (0, 0), (12, -26), (52, -26), (60, 0)))
    q.obr("Ogon", ry=kr(f, (0, 0), (12, 0), (52, 0), (60, 0)) + 16 * math.sin(2 * math.pi * f / 14.0) * kr(f, (0, 0), (12, 1), (50, 1), (60, 0)))


def dodaj(p):
    nagraj(p, "idle", 66, idle, True)
    nagraj(p, "ruch", 24, ruch, True)
    nagraj(p, "atak", 24, atak)
    nagraj(p, "umiejetnosc", 42, rozszarpanie)
    nagraj(p, "skupienie", 36, skupienie)
    nagraj(p, "trafienie", 15, trafienie)
    nagraj(p, "unik", 27, unik)
    nagraj(p, "upadek", 60, upadek)
    nagraj(p, "wiwat", 60, wiwat)
