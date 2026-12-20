# -*- coding: utf-8 -*-
"""BELLHORN RAM — klipy ruchu i walki (30 kl./s). Charakter: uparty taran, bije rzadko, ale mocno; dzwon gra przy każdym ruchu.

CHWILE = klatka trafienia. KROK_STUDY = ile studów przechodzi w jednym cyklu chodu.
"""
import math

from swiat.gory_potwory.klipy.narzedzia import drg, fala, kr, luk, nagraj

CHWILE = {"atak": 12, "umiejetnosc": 28, "ogluszajace_uderzenie": 26, "trafienie": 4, "unik": 11}
KROK_STUDY = 3.1
PRZOD, TYL = ("NogaPrzodL", "NogaPrzodP"), ("NogaTylL", "NogaTylP")
BIODRA_TYL = (-0.7, -1.6)                                    # linia tylnych bioder od stawu Cialo: (dy, dz)
DZWON = (0.0, -0.65, 2.75)                                   # staw dzwonu od stawu Cialo


def idle(q, f):                                              # 2,6 s: oddech, grzebie kopytem, dzwon się kołysze
    t = f / 78.0
    q.prz("Cialo", y=0.05 * fala(t))
    q.obr("Cialo", rx=0.8 * fala(t, 1, 0.1))
    q.obr("Glowa", rx=3 * fala(t, 1, -0.12) + kr(f, (26, 0), (34, 9), (50, 9), (58, 0)), ry=5 * fala(t, 1, 0.25))
    q.obr("Dzwon", rz=5 * fala(t, 2, 0.1), rx=3 * fala(t, 1, -0.2) + kr(f, (39, 0), (41, 8), (45, -6), (49, 4), (53, -2), (57, 0)))
    q.obr("NogaPrzodP", rx=kr(f, (28, 0), (34, -30, "wy"), (39, 16, "we"), (44, -28, "wy"), (49, 16, "we"), (56, 0)))
    q.obr("Ogon", ry=kr(f, (60, 0), (63, 20), (66, -20), (69, 14), (72, -10), (76, 0)))


def ruch(q, f):                                              # 1,0 s: ciężki kłus z opuszczonym łbem
    t = f / 30.0
    for n, faza in (("NogaPrzodL", 0.0), ("NogaTylP", 0.05), ("NogaPrzodP", 0.5), ("NogaTylL", 0.55)):
        q.obr(n, rx=-24 * fala(t, 1, faza))
    q.prz("Cialo", y=0.12 * fala(t, 2, 0.1) - 0.05)
    q.obr("Cialo", rx=3 + 1.5 * fala(t, 2, 0.3), rz=2 * fala(t))
    q.obr("Glowa", rx=14 + 4 * fala(t, 2, -0.15), rz=-2 * fala(t))
    q.obr("Dzwon", rx=-10 + 12 * fala(t, 2, -0.3), rz=8 * fala(t, 1, -0.1))
    q.obr("Ogon", rx=12 * fala(t, 2, -0.4))


def atak(q, f):                                              # 0,9 s: zamach rogami z boku, trafienie w klatce 12
    q.prz("Cialo", z=kr(f, (0, 0), (7, -0.5), (12, 1.7, "we3"), (15, 1.9, "wy"), (27, 0)), y=luk(f, 8, 14, 0.22) - kr(f, (0, 0), (7, 0.08), (9, 0)))
    q.obr("Cialo", ry=kr(f, (0, 0), (7, -12), (12, 14, "we3"), (15, 17, "wy"), (27, 0)), rx=kr(f, (0, 0), (7, -3), (12, 6, "we3"), (27, 0)))
    q.obr("Glowa", ry=kr(f, (0, 0), (7, -40), (12, 36, "we3"), (15, 44, "wy"), (20, 20), (27, 0)),
          rz=kr(f, (0, 0), (7, -14), (12, 16, "we3"), (27, 0)), rx=kr(f, (0, 0), (7, 10), (12, 4), (27, 0)))
    q.obr("Dzwon", rz=kr(f, (0, 0), (7, 18), (13, -30, "we3"), (17, 22), (21, -12), (27, 0)))
    for n in PRZOD:
        q.obr(n, rx=kr(f, (0, 0), (7, 10), (12, -16, "we3"), (27, 0)))
    for n in TYL:
        q.obr(n, rx=kr(f, (0, 0), (7, -6), (12, 14, "we3"), (27, 0)))


def szarza(q, f):                                            # 1,7 s: cofa się, dwa razy szura, szarżuje, hamuje za celem i wraca
    q.prz("Cialo", z=kr(f, (0, 0), (10, -1.5), (21, -1.7), (28, 4.4, "we"), (33, 5.2, "wy3"), (36, 5.2), (43, 2.5), (51, 0)),
          y=luk(f, 36, 43, 0.8) + luk(f, 43, 51, 0.6) + (0.22 * abs(math.sin(math.pi * (f - 21) / 3.5)) if 21 < f < 28 else 0.0))
    q.obr("Glowa", rx=kr(f, (0, 0), (10, 22), (21, 28), (27, 30), (29, -14, "wy"), (34, 6), (51, 0)))
    q.obr("NogaPrzodL", rx=kr(f, (10, 0), (13, -30, "wy"), (15.5, 14, "we"), (18, -30, "wy"), (20.5, 14, "we"), (22, 0)))
    if 21 < f <= 28:                                         # galop: przód i tył na zmianę
        g = math.sin(2 * math.pi * (f - 21) / 4.7)
        for n in PRZOD:
            q.obr(n, rx=-34 * g)
        for n in TYL:
            q.obr(n, rx=34 * g)
    hamuje = kr(f, (28, 0), (30, 1, "wy"), (35, 1), (38, 0))
    for n in PRZOD + TYL:                                    # hamowanie: sztywne nogi wysunięte w przód
        q.obr(n, rx=-26 * hamuje + (12 * math.sin(math.pi * (f - 36) / 7.5) if 36 < f < 51 else 0.0))
    q.obr("Cialo", rx=-8 * hamuje + kr(f, (0, 0), (10, 4), (21, 6), (28, 3), (51, 0)))
    q.obr("Dzwon", rx=kr(f, (0, 0), (21, 0), (25, -28), (28, -28), (30, 34, "wy"), (34, -20), (38, 12), (43, -8), (51, 0)), rz=drg(f, 29, 14, 6, 7))
    q.obr("Ogon", rx=kr(f, (0, 0), (21, 0), (25, -30), (30, 20), (51, 0)))


def ogluszenie(q, f):                                        # 1,5 s: staje dęba i wali łbem w ziemię, dzwon bije (klatka 26)
    kat = kr(f, (0, 0), (5, 5), (17, -40, "wy"), (21, -42), (26, 9, "we3"), (30, 2), (45, 0))
    q.wokol("Cialo", kat, BIODRA_TYL, TYL)
    q.prz("Cialo", y=drg(f, 26, -0.12, 7, 5))
    for n in PRZOD:
        q.obr(n, rx=kr(f, (0, 0), (5, 6), (17, -48, "wy"), (21, -54), (26, -9, "we3"), (30, 0), (45, 0)))
    leb = kr(f, (0, 0), (5, 10), (17, -18), (21, -22), (26, 36, "we3"), (30, 24), (38, 6), (45, 0))
    q.obr("Glowa", rx=leb)
    q.obr("Dzwon", rx=-(kat + leb) * 0.9 + kr(f, (0, 0), (17, -8), (25, 8), (28, -40, "wy"), (32, 32), (36, -20), (40, 10), (45, 0)))   # wisi pionowo i bije
    q.obr("Ogon", rx=kr(f, (0, 0), (17, 30), (26, -25), (45, 0)))


def trafienie(q, f):                                         # 0,6 s: potrząsa łbem, dzwon brzęczy
    q.prz("Cialo", z=kr(f, (0, 0), (4, -0.6, "wy"), (18, 0)))
    q.obr("Cialo", rx=kr(f, (0, 0), (4, -7, "wy"), (18, 0)))
    q.obr("Glowa", ry=kr(f, (0, 0), (3, 22), (7, -18), (11, 10), (15, -4), (18, 0)), rx=kr(f, (0, 0), (4, -10), (18, 0)))
    q.obr("Dzwon", rz=kr(f, (0, 0), (4, -28), (8, 24), (12, -14), (16, 6), (18, 0)))


def unik(q, f):                                              # 0,9 s: krótki skok w bok na sztywnych nogach
    q.prz("Cialo", x=kr(f, (4, 0), (11, 2.3), (17, 2.3), (25, 0)), y=luk(f, 4, 11, 0.9) + luk(f, 17, 25, 0.6) - kr(f, (0, 0), (4, 0.12), (6, 0)) + drg(f, 11, -0.08, 5, 3))
    q.obr("Cialo", rz=kr(f, (4, 0), (7, 10), (11, -6), (14, 0), (17, 0), (21, -8), (25, 3), (27, 0)))
    for n, zn in (("NogaPrzodL", 1), ("NogaTylL", 1), ("NogaPrzodP", -1), ("NogaTylP", -1)):
        q.obr(n, rz=zn * (-9 * (luk(f, 4, 11, 1) + luk(f, 17, 25, 1))))
    q.obr("Dzwon", rz=kr(f, (4, 0), (8, -26), (12, 22), (16, -10), (21, 16), (25, -8), (27, 0)))
    q.obr("Glowa", rz=kr(f, (4, 0), (8, -8), (12, 6), (27, 0)))


def upadek(q, f):                                            # 2,0 s: uginają się nogi, przewraca się na bok, dzwon odpada i toczy się
    kat = kr(f, (22, 0), (34, 84, "we"), (37, 78), (40, 84), (60, 84))                                  # przewrót na prawy bok
    q.prz("Cialo", y=kr(f, (0, 0), (5, 0.08), (14, -1.15, "we"), (17, -1.05), (20, -1.15), (22, -1.15), (34, -0.75), (60, -0.75)) + drg(f, 34, -0.06, 6, 4),
          x=kr(f, (22, 0), (34, -1.0), (60, -1.0)))
    q.obr("Cialo", rz=kat + kr(f, (0, 0), (8, -3), (14, 2), (22, 0)), rx=kr(f, (0, 0), (10, 5), (22, 0)))
    for n in PRZOD:
        q.obr(n, rx=kr(f, (0, 0), (5, -4), (14, 68, "we"), (60, 68)))
    for n in TYL:
        q.obr(n, rx=kr(f, (2, 0), (16, -66, "we"), (60, -66)))
    q.obr("Glowa", rx=kr(f, (0, 0), (5, -8), (14, 16), (22, 20), (34, 8), (60, 8)), ry=kr(f, (22, 0), (36, -14), (60, -14)))
    q.obr("Ogon", ry=kr(f, (34, 0), (38, 20), (42, -12), (46, 0)))
    # dzwon: zrywa się przy pierwszym uderzeniu o ziemię, kładzie się na boku i sunie w przód.
    # Cel podany w układzie modelu, przesunięcie przeliczone do układu przewracającego się tułowia.
    if f >= 14:
        cel = (kr(f, (14, 0), (40, 0.5), (60, 0.5)), kr(f, (14, -1.15), (22, -1.2), (60, -1.2)), kr(f, (14, 0), (44, 2.0, "wy"), (60, 2.0)))
        a, (cx, cy, _) = math.radians(-kat), q.t["Cialo"]
        wx, wy = DZWON[0] + cel[0] - cx, DZWON[1] + cel[1] - cy
        q.prz("Dzwon", x=wx * math.cos(a) - wy * math.sin(a) - DZWON[0], y=wx * math.sin(a) + wy * math.cos(a) - DZWON[1], z=cel[2])
        q.obr("Dzwon", rx=-kr(f, (14, 0), (22, 92, "we"), (60, 92)) * (1 - kat / 84.0))   # kładzie się kloszem w przód, a gdy tułów się przewraca — w bok (oś dzwonu idzie za tułowiem)


def wiwat(q, f):                                             # 2,0 s: dwa razy staje dęba i tupie
    kat = kr(f, (0, 0), (4, 4), (14, -34, "wy"), (18, -36), (23, 4, "we3"), (26, 0), (30, 3), (40, -34, "wy"), (44, -36), (49, 4, "we3"), (53, 0), (60, 0))
    q.wokol("Cialo", kat, BIODRA_TYL, TYL)
    q.prz("Cialo", y=drg(f, 23, -0.1, 6, 4) + drg(f, 49, -0.1, 6, 4))
    w_gorze = kr(f, (4, 0), (14, 1), (18, 1), (23, 0), (30, 0), (40, 1), (44, 1), (49, 0))
    for i, n in enumerate(PRZOD):
        q.obr(n, rx=w_gorze * (-42 + 16 * math.sin(2 * math.pi * f / 6.0 + i * math.pi)))
    leb = -16 * w_gorze + drg(f, 23, 12, 8, 5) + drg(f, 49, 12, 8, 5)
    q.obr("Glowa", rx=leb)
    q.obr("Dzwon", rx=-(kat + leb) * 0.9 + kr(f, (0, 0), (14, -6), (23, 8), (25, -32), (29, 24), (33, -12), (40, -6), (49, 8), (51, -32), (55, 22), (58, -8), (60, 0)))
    q.obr("Ogon", ry=18 * math.sin(2 * math.pi * f / 10.0) * kr(f, (0, 0), (10, 1), (50, 1), (60, 0)))


def dodaj(p):
    nagraj(p, "idle", 78, idle, True)
    nagraj(p, "ruch", 30, ruch, True)
    nagraj(p, "atak", 27, atak)
    nagraj(p, "umiejetnosc", 51, szarza)
    nagraj(p, "ogluszajace_uderzenie", 45, ogluszenie)
    nagraj(p, "trafienie", 18, trafienie)
    nagraj(p, "unik", 27, unik)
    nagraj(p, "upadek", 60, upadek)
    nagraj(p, "wiwat", 60, wiwat)
