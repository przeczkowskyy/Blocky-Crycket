# -*- coding: utf-8 -*-
"""HOURGLASS GUARDIAN (Strażnik Klepsydry) — strażnik krainy Pustynia, Hourglass Ring 65. SZKIC do akceptacji.

Sylwetka: ogromny golem z kulistych głazów jak makaroniki (ochra, koral, lila), w piersi klepsydra ze świecącym złotym
piaskiem w turkusowej oprawie, za głową korona ze słonecznych promieni, dłonie płaskie jak łopaty.

Kości: Root > Cialo > {Piers > {Klepsydra, Glowa > Korona, RamieL > PrzedramieL > DlonL, (P)}, NogaL > StopaL, (P)}.
Klepsydra obraca się wokół własnego środka (zmiana fazy walki).
"""
import math

from swiat.pustynia_potwory.ksztalty import STRONY, TUSZ, Stwor, lu, na_el, petla_na

ID, NAZWA, ROLA = "straznik_klepsydry", "Hourglass Guardian", "Realm guardian · plays with time"
PALETA = {"ochra": "E39A22", "ochra_jasna": "FFC04A", "ochra_ciemna": "B06A14", "koral": "E5533F", "koral_ciemny": "B53428", "lila": "8D5AD6",
          "lila_jasna": "B68BF2", "krem": "FFE3AE", "turkus": "10ADA2", "turkus_jasny": "46E0D0", "szklo": "A6F0EC", "piasek": "FFC21A",
          "wneka": "3A1E4E", "slonce": "FFC91F", "slonce_ciemne": "F58A14"}


def makaronik(p, nazwa, pos, d, h, kolor, rot=(0, 0, 0), krem="krem", sz=1.0, segm=16):
    """Głaz-makaronik: dwie miękkie połówki i jasny krem w szwie."""
    r, q = d / 2.0, h / 2.0
    g = 0.11 * h
    pol = [(r * 0.9, g), (r, g + (q - g) * 0.28), (r * 0.93, g + (q - g) * 0.62), (r * 0.66, g + (q - g) * 0.9), (0, q)]
    p.toczony(nazwa + " gora", pos, [(0, g)] + pol, kolor, rot=rot, segm=segm, sz=sz)
    p.toczony(nazwa + " dol", pos, [(0, -q)] + [(a, -b) for a, b in pol[:-1][::-1]] + [(0, -g)], kolor, rot=rot, segm=segm, sz=sz)
    p.toczony(nazwa + " krem", pos, [(0, -g * 1.3), (r * 0.9, -g * 1.2), (r * 0.955, 0), (r * 0.9, g * 1.2), (0, g * 1.3)], krem, rot=rot, segm=segm, sz=sz)


def zbuduj():
    p = Stwor(ID, NAZWA, PALETA)
    p.kosc("Cialo", "Root", (0, 3.2, 0), dl=1.0)
    p.kosc("Piers", "Cialo", (0, 3.9, 0), dl=1.2)
    KL = (0, 5.75, 2.72)
    p.kosc("Klepsydra", "Piers", KL, dl=0.8)
    p.kosc("Glowa", "Piers", (0, 8.0, 0.4), dl=1.0)
    p.kosc("Korona", "Glowa", (0, 9.3, -0.3), dl=0.8)
    for s, zn in STRONY:
        p.kosc("Ramie" + s, "Piers", lu((3.0, 7.2, 0), zn), dl=0.8)
        p.kosc("Przedramie" + s, "Ramie" + s, lu((4.1, 5.1, 0.25), zn), dl=0.8)
        p.kosc("Dlon" + s, "Przedramie" + s, lu((4.25, 3.1, 0.6), zn), dl=0.6)
        p.kosc("Noga" + s, "Cialo", lu((1.35, 2.7, 0), zn), dl=0.8)
        p.kosc("Stopa" + s, "Noga" + s, lu((1.55, 1.0, 0.1), zn), dl=0.6)

    with p.model("Cialo"):
        makaronik(p, "Biodra", (0, 3.1, 0), 4.2, 2.1, "lila", sz=0.86)
    TUL = ((0, 5.85, 0), (6.2, 5.2, 4.7))
    with p.model("Piers"):
        p.el("Tulow", TUL, "ochra", segm=24)
        p.el("Wneka", ((0, 5.75, 1.2), (4.4, 4.9, 2.5)), "wneka", segm=18)
        p.rura("Oprawa wneki", petla_na(TUL, 0, -2, 37, 46, 18, 0.0), 0.3, "turkus", "zwykly", segm=10, gest=2, zamk=True)
        for az in (-64, 64, 90, -90):                             # zdobienia: kropki-nity na bokach
            pt, rot = na_el(TUL, az, 4, 0.0)
            p.kula("Nit", pt, (0.6, 0.6, 0.26), "ochra_ciemna", rot=rot, segm=10)
        p.rura("Pekniecie", [na_el(TUL, a, w, 0.0)[0] for a, w in ((46, 44), (54, 32), (48, 22), (57, 12))], [0.05, 0.1, 0.1, 0.05], "piasek", "swiecacy", segm=5, gest=1)
        p.rura("Pekniecie", [na_el(TUL, a, w, 0.0)[0] for a, w in ((-60, -12), (-69, -22), (-60, -32), (-68, -42))], [0.05, 0.1, 0.1, 0.05], "piasek", "swiecacy", segm=5, gest=1)
    _klepsydra(p, KL)
    _glowa(p)
    for s, zn in STRONY:
        with p.model("Ramie" + s):
            makaronik(p, "Bark", lu((3.35, 7.25, 0.0), zn), 3.0, 2.3, "koral", rot=(0, 0, zn * -32))
            p.kula("Ramie", lu((4.0, 5.7, 0.15), zn), (1.6, 1.7, 1.6), "ochra_ciemna", segm=14)
        with p.model("Przedramie" + s):
            makaronik(p, "Przedramie", lu((4.2, 4.15, 0.4), zn), 2.5, 2.4, "lila", rot=(-10, 0, zn * 5))
        with p.model("Dlon" + s):
            p.miekki("Dlon", lu((4.3, 2.35, 0.8), zn), (1.15, 1.9, 2.1), "ochra", rot=(-8, 0, zn * 4), kw=0.25, segm=4)
            for i, dz in enumerate((-0.62, 0.02, 0.66)):
                p.miekki("Palec", lu((4.25, 1.45 + 0.06 * i, 0.85 + dz), zn), (0.95, 1.15, 0.74), "ochra_jasna", rot=(-8, 0, zn * 6), kw=0.15, segm=3)
            p.miekki("Kciuk", lu((3.62, 2.3, 1.5), zn), (0.7, 1.15, 0.7), "ochra_jasna", rot=(-22, 0, zn * -24), kw=0.15, segm=3)
        with p.model("Noga" + s):
            p.kula("Noga", lu((1.45, 1.75, 0.0), zn), (2.1, 2.1, 2.1), "ochra_ciemna", segm=14)
        with p.model("Stopa" + s):
            makaronik(p, "Stopa", lu((1.6, 0.72, 0.35), zn), 2.75, 1.42, "koral", sz=1.12)
            for dx in (-0.62, 0.0, 0.62):
                p.kula("Palec stopy", lu((1.6 + dx, 0.42, 1.78 - abs(dx) * 0.25), zn), (0.66, 0.66, 0.6), "krem", segm=10)
    p.zaczep_w("RootAttachment", "Cialo", (0, 0, 0))
    p.zaczep_w("GlowaAttachment", "Piers", (0, 6.0, 2.4))
    p.zaczep_w("KoronaAttachment", "Korona", (0, 10.4, 0.2))
    return p


def _klepsydra(p, c):
    with p.model("Klepsydra"):
        H = 1.5                                                  # połowa wysokości szkła
        for zn in (1, -1):
            p.toczony("Oprawa", (c[0], c[1] + zn * (H + 0.12), c[2]), [(0, -0.2), (1.0, -0.2), (1.12, -0.08), (1.12, 0.08), (1.0, 0.2), (0, 0.2)], "turkus", "zwykly", segm=18)
            p.toczony("Oprawa zloto", (c[0], c[1] + zn * (H - 0.12), c[2]), [(0.86, -0.1), (0.98, 0), (0.86, 0.1)], "slonce", "zwykly", segm=18)
        # góra: szkło nad piaskiem; dół: szkło nad usypanym kopcem (piasek świeci)
        p.toczony("Szklo gora", c, [(0.83, 0.82), (0.86, 1.05), (0.78, 1.4), (0, 1.42)], "szklo", "polysk", segm=16)
        p.toczony("Piasek gora", c, [(0.13, 0.0), (0.3, 0.22), (0.66, 0.5), (0.83, 0.82), (0, 0.9)], "piasek", "swiecacy", segm=16)
        p.toczony("Szklo dol", c, [(0.83, -0.82), (0.66, -0.5), (0.3, -0.22), (0.13, 0.0)], "szklo", "polysk", segm=16)
        p.toczony("Piasek dol", c, [(0, -1.42), (0.78, -1.4), (0.87, -1.05), (0.84, -0.8), (0, -0.78)], "piasek", "swiecacy", segm=16)
        p.toczony("Pierscien", c, [(0.1, -0.13), (0.3, -0.1), (0.3, 0.1), (0.1, 0.13)], "slonce", "zwykly", segm=14)
        for zn in (1, -1):
            p.rura("Slupek", [(c[0] + zn * 1.0, c[1] - H, c[2] - 0.05), (c[0] + zn * 1.06, c[1], c[2] - 0.05), (c[0] + zn * 1.0, c[1] + H, c[2] - 0.05)], 0.14, "turkus_jasny", "zwykly", segm=8)
        p.kula("Blysk", (c[0] - 0.36, c[1] + 1.08, c[2] + 0.72), (0.2, 0.4, 0.14), "FFFFFF", "swiecacy", rot=(0, -26, 0), segm=8)


def _glowa(p):
    el = ((0, 8.85, 0.65), (3.5, 2.7, 3.0))
    with p.model("Glowa"):
        p.el("Glowa", el, "ochra_jasna", segm=20)
        p.oczy(el, 25, 2, 0.46, "turkus", brew=None)
        for s, zn in STRONY:
            pt, rot = na_el(el, zn * 24, 22, 0.02)
            p.miekki("Brew", pt, (1.55, 0.62, 0.75), "koral", rot=(rot[0], rot[1], zn * 17), kw=0.45)
        p.rura("Usta", [na_el(el, a, w, 0.0)[0] for a, w in ((-24, -27), (-10, -24), (10, -24), (24, -27))], 0.085, "ochra_ciemna", segm=6)
        p.rura("Brodka", [(0, 7.75, 1.75), (0, 7.45, 2.1), (0, 7.05, 2.2)], [0.36, 0.32, 0.38], "turkus", "zwykly", segm=10)
        for zn in (1, -1):
            pt, rot = na_el(el, zn * 82, 2, 0.0)
            makaronik(p, "Ucho", pt, 1.15, 0.6, "lila", rot=(0, 0, 90), segm=14)
    with p.model("Korona"):
        p.rura("Obrecz", [na_el(el, 360.0 * i / 16, 40 - 6 * math.cos(2 * math.pi * i / 16), 0.0)[0] for i in range(16)], 0.26, "turkus", "zwykly", segm=8, gest=2, zamk=True)
        pt, rot = na_el(el, 0, 38, 0.2)
        p.kula("Klejnot", pt, (0.66, 0.66, 0.4), "koral", "polysk", rot=rot, segm=12)
        for i in range(9):                                       # wachlarz promieni
            a = -92 + 23 * i
            dl = 1.75 if i % 2 == 0 else 1.2
            with p.uklad(pos=(0, 9.05, -0.15), obrot=(0, 0, a)):
                p.toczony("Promien", (0, 1.35, 0), [(0.34, 0), (0.4, 0.25), (0.3, dl * 0.6), (0.12, dl * 0.95), (0, dl)], "slonce" if i % 2 == 0 else "slonce_ciemne",
                          "zwykly", segm=10, sz=0.6)
        p.kula("Tarcza slonca", (0, 9.05, -0.2), (3.7, 3.7, 0.6), "slonce_ciemne", "zwykly", segm=20)
