# -*- coding: utf-8 -*-
"""FOREST TROLL (Leśny Troll) w stylu Candy — SZKIC. Kości, zaczepy i klipy z `swiat/postacie/lesny_troll.py`.

Ten sam przygarbiony olbrzym z kory: garb z mchem i czerwonymi grzybami, mała głowa z wielką żuchwą i kłami, ręce do
kolan, spódnica z liści i maczuga z wyrwanego pnia; zmiana: okrągłe, ciężkie bryły, cieplejszy brąz, wyraźne oczy
pod grubymi brwiami (groźny, nie słodki).
"""
import math

from swiat.las_potwory_candy.wspolne import STRONY, grzyb, kepa_mchu, kolec, lisc, na_el, oczy, z_oryginalu
from swiat.postacie import lesny_troll as O

PALETA = {"kora": "A06A3C", "kora_ciemna": "5E3722", "kora_jasna": "DDA465", "mech": "78D435", "mech_ciemny": "2C8B3C", "drewno": "D97A2B",
          "drewno_ciemne": "7A3E1A", "przelom": "FFDC94", "kosc": "FFF3D2", "grzyb": "F2362F", "oko": "FFC21A"}
BRZ = ((0, 1.05, 0.2), (4.1, 3.1, 3.5))
KLA = ((0, 2.85, 0.1), (4.9, 3.0, 3.4))
GAR = ((0, 3.95, -0.55), (4.3, 2.3, 2.9))


def zbuduj():
    p = z_oryginalu(O, "Forest Troll", PALETA)
    _nogi(p)
    _tulow(p)
    _glowa(p)
    _rece(p)
    _maczuga(p)
    return p


def _bruzda(p, el, pkt, r=0.07):
    p.rura("Bruzda", [na_el(el, a, v, -0.01)[0] for a, v in pkt], [r * 0.4] + [r] * (len(pkt) - 2) + [r * 0.4], "kora_ciemna", segm=4, gest=1)


def _nogi(p):
    for s, zn in STRONY:
        with p.na("Udo" + s, od="srodek"):
            p.kula("Udo", (0, 0.05, 0), (2.0, 2.0, 2.05), "kora", segm=10)
        with p.na("Golen" + s, od="srodek"):
            p.toczony("Golen", (0, 0, 0), [(0.66, -0.75), (0.84, -0.4), (0.82, 0.25), (0.55, 0.8)], "kora", segm=12)
            p.kula("Kolano", (0, 0.42, 0.62), (1.05, 0.8, 0.5), "kora_jasna", segm=6)
        with p.na("Stopa" + s, od="srodek", obrot=(0, zn * 14, 0)):
            p.miekki("Stopa", (0, 0.02, 0.02), (1.8, 0.82, 2.2), "kora_ciemna", kw=0.35, segm=2)
            for dx in (-0.55, 0.0, 0.55):
                p.kula("Palec", (dx, -0.09, 1.04 - abs(dx) * 0.2), (0.62, 0.56, 0.62), "kora", segm=6)
                kolec(p, "Pazur", (dx, 0.02, 1.2 - abs(dx) * 0.2), 0.27, (100, 0, 0), 0.36, "kosc", "polysk", prosty=True)
    with p.na("Biodra", od="srodek"):
        p.miekki("Biodra", (0, 0, 0), (3.8, 1.7, 2.7), "kora", kw=0.3, segm=2)
        p.toczony("Pas", (0, 0.42, 0), [(1.85, -0.22), (2.04, 0), (1.85, 0.22)], "mech_ciemny", segm=14, sz=0.74)
        # spódnica z grubych liści dookoła
        for i, (az, dl, k) in enumerate(((-36, 1.35, "mech"), (-12, 1.8, "mech_ciemny"), (13, 1.55, "mech"), (38, 1.25, "mech_ciemny"), (90, 1.25, "mech"),
                                         (-90, 1.25, "mech"), (150, 1.35, "mech"), (180, 1.65, "mech_ciemny"), (-150, 1.35, "mech"))):
            a = math.radians(az)
            lisc(p, "Lisc", (1.95 * math.sin(a), 0.42, 1.43 * math.cos(a)), dl, 0.92, (172, az, 0), k, gr=0.26, segm=6)


def _tulow(p):
    with p.na("Tulow", obrot=(O.LEAN, 0, 0)):
        p.el("Brzuch", BRZ, "kora", segm=14)
        p.kula("Brzuch jasny", (0, 0.95, 1.15), (3.0, 2.3, 1.75), "kora_jasna", segm=12)
        p.kula("Pepek", (0, 0.72, 2.0), (0.28, 0.24, 0.12), "kora_ciemna", segm=6)
        p.el("Klatka", KLA, "kora", segm=14)
        p.el("Garb", GAR, "kora", segm=12)
        for s, zn in STRONY:
            p.miekki("Piers", (zn * 0.88, 2.95, 1.32), (1.75, 1.2, 0.8), "kora_jasna", rot=(-6, zn * 18, -zn * 8), kw=0.2, segm=2)
            _bruzda(p, KLA, ((zn * 84, 24), (zn * 89, -4), (zn * 83, -32)), 0.1)
            _bruzda(p, BRZ, ((zn * 66, 18), (zn * 70, -2), (zn * 65, -22)), 0.08)
        # mech na garbie i karku, zwisa na plecy
        p.miekki("Mech garb", (0, 4.72, -0.72), (3.7, 1.0, 2.35), "mech_ciemny", kw=0.2, segm=3)
        for x, y, z, d, h in ((-0.95, 5.0, -0.45, 1.6, 0.7), (0.75, 5.02, -0.85, 1.7, 0.74), (0.1, 5.1, -0.2, 1.2, 0.56), (-1.45, 4.62, -1.1, 1.1, 0.8)):
            p.miekki("Mech kepa", (x, y, z), (d, h, d * 0.95), "mech", kw=0.12, segm=2)
        kepa_mchu(p, "Mech plecy", (0.5, 3.35, -1.75), (2.0, 1.4, 0.7), rot=(-14, 0, 8))
        for pos, h, r, rot in (((-0.95, 5.22, -0.65), 0.3, 0.52, (0, 0, 12)), ((-0.15, 5.22, -1.2), 0.2, 0.36, (-16, 0, 0)), ((0.95, 5.22, -0.4), 0.28, 0.45, (6, 0, -14)),
                               ((0.9, 3.35, -2.0), 0.2, 0.36, (-78, 0, 0))):
            grzyb(p, "Grzyb", pos, h, r, rot)


def _glowa(p):
    el = ((0, 0.0, 0), (2.15, 1.75, 1.8))
    with p.na("Glowa", od="srodek"):
        p.el("Glowa", el, "kora", segm=12)
        # małe, głęboko osadzone oczy pod jedną ciężką brwią — spojrzenie spode łba
        oczy(p, el, 25, 9, 0.28, "oko", spojrz=-0.1)
        for s, zn in STRONY:
            p.miekki("Brew", (zn * 0.44, 0.5, 0.86), (1.12, 0.44, 0.62), "kora_ciemna", rot=(10, zn * 14, zn * 22), kw=0.45, segm=2)
            with p.uklad(pos=(zn * 1.0, 0.1, -0.05), obrot=(-12, 0, -zn * 72)):
                p.toczony("Ucho", (0, 0, 0), [(0.24, 0), (0.32, 0.22), (0.22, 0.55), (0, 0.92)], "kora", segm=8, sz=0.55)
                p.toczony("Ucho srodek", (0, 0.08, 0.08), [(0.14, 0), (0.18, 0.16), (0, 0.6)], "kora_jasna", segm=6, sz=0.5)
        p.kula("Nos", (0, -0.2, 1.02), (0.82, 0.68, 0.72), "kora_jasna", segm=8)
        for zn in (1, -1):
            p.kula("Nos skrzydlo", (zn * 0.3, -0.3, 0.92), (0.4, 0.36, 0.42), "kora_jasna", segm=6)
        p.rura("Warga", [(-0.8, -0.62, 0.45), (-0.4, -0.56, 0.86), (0.4, -0.56, 0.86), (0.8, -0.62, 0.45)], 0.14, "kora_ciemna", segm=5, gest=1)
        kepa_mchu(p, "Mech glowa", (0.05, 0.84, -0.12), (1.5, 0.42, 1.25))
        grzyb(p, "Grzyb glowa", (-0.35, 0.98, -0.2), 0.14, 0.26, (0, 0, 12), kropki=1)
    with p.na("Szczeka", od="srodek"):
        p.miekki("Zuchwa", (0, -0.02, 0.02), (2.35, 0.95, 2.05), "kora", kw=0.4, segm=3)
        p.miekki("Podbrodek", (0, -0.2, 0.86), (1.4, 0.46, 0.5), "kora_jasna", kw=0.2, segm=2)
        p.kula("Usta", (0, 0.32, 0.5), (1.75, 0.26, 1.05), "kora_ciemna", segm=8)
        for x in (-0.34, -0.11, 0.12, 0.35):
            p.miekki("Zab", (x, 0.46, 0.84), (0.22, 0.28, 0.2), "kosc", "polysk", kw=0.8, segm=1)
        for zn in (1, -1):
            kolec(p, "Kiel", (zn * 0.76, 0.26, 0.74), 0.86, (0, 0, zn * 4), 0.42, "kosc", "polysk", segm=8)


def _rece(p):
    for s, zn in STRONY:
        with p.na("Ramie" + s, od="srodek"):
            p.toczony("Ramie", (0, 0, 0), [(0.55, -1.3), (0.72, -0.9), (0.82, 0), (0.86, 0.7), (0.6, 1.2)], "kora", segm=12)
            p.miekki("Mech bark", (zn * 0.05, 0.95, 0), (2.0, 1.05, 2.0), "mech_ciemny", kw=0.2, segm=2)
            p.miekki("Mech bark kepa", (zn * 0.05, 1.2, 0.1), (1.6, 0.8, 1.6), "mech", kw=0.15, segm=2)
            for z, dl in ((-0.5, 0.95), (0.05, 1.25), (0.6, 0.85)):
                kolec(p, "Mech zwis", (zn * 0.82, 0.85, z), dl, (180, 0, zn * 4), 0.56, "mech_ciemny", "matowy")
        with p.na("Przedramie" + s, od="srodek"):
            p.toczony("Przedramie", (0, 0, 0), [(0.7, -1.05), (0.96, -0.7), (1.04, -0.1), (0.9, 0.55), (0.6, 1.05)], "kora", segm=12)
            p.kula("Lokiec", (0, 0.65, -0.72), (1.0, 0.8, 0.5), "kora_jasna", segm=6)
            for az in (20,):
                a = math.radians(zn * az)
                p.rura("Bruzda", [(r * math.sin(a + d), y, r * math.cos(a + d)) for r, y, d in ((0.86, 0.6, 0), (1.0, 0.1, 0.12), (1.02, -0.4, 0))], [0.04, 0.09, 0.04], "kora_ciemna", segm=5, gest=1)
            p.toczony("Mankiet", (0, -0.85, 0), [(0.88, -0.22), (1.1, 0), (0.88, 0.22)], "mech_ciemny", segm=12)
        with p.na("Dlon" + s, od="srodek"):
            p.miekki("Piesc", (0, 0, 0), (2.0, 1.3, 1.85), "kora_ciemna", kw=0.35, segm=2)
            for x in (-0.6, -0.2, 0.2, 0.6):
                p.kula("Palec", (x, -0.22, 0.82 - abs(x) * 0.18), (0.46, 0.66, 0.46), "kora", segm=6)
                kolec(p, "Paznokiec", (x, -0.36, 0.95 - abs(x) * 0.18), 0.24, (160, 0, 0), 0.3, "kosc", "polysk", prosty=True)
            p.kula("Kciuk", (-zn * 0.9, 0.05, 0.4), (0.44, 0.74, 0.6), "kora", segm=6)


def _maczuga(p):
    G = O.MACZUGA_DL
    with p.na("Maczuga", obrot=O.MACZUGA_OBROT):
        p.toczony("Pien", (0, 0, 0), [(0.27, -0.86), (0.31, -0.8), (0.31, 0.3), (0.38, 1.0), (0.54, 2.2), (0.74, 3.1), (0.82, 3.6)], "drewno", segm=12)
        p.kula("Przelom", (0, -0.86, 0), (0.5, 0.12, 0.5), "przelom", segm=8)
        for x, y, z in ((0.5, 1.6, 0.12), (-0.1, 2.6, 0.62)):
            p.kula("Sek", (x, y, z), (0.36, 0.46, 0.36), "drewno_ciemne", segm=6)
        with p.uklad(pos=(-0.4, 2.2, 0), obrot=(0, 0, 55)):
            p.rura("Galazka", [(0, 0, 0), (0, 0.35, 0), (0, 0.66, 0)], [0.2, 0.15, 0.14], "drewno", segm=5, gest=1)
            p.kula("Galazka przelom", (0, 0.78, 0), (0.24, 0.1, 0.24), "przelom", segm=6)
        for y, r in ((3.0, 0.75),):
            p.toczony("Obrecz", (0, y, 0), [(r - 0.04, -0.14), (r + 0.09, 0), (r, 0.14)], "mech_ciemny", segm=12)
        p.kula("Bryla korzeni", (0, G, 0), (2.15, 1.7, 2.15), "drewno_ciemne", segm=10)
        # korzenie w tych samych kierunkach co w oryginale: w spoczynku żaden nie wchodzi w ziemię
        for th, fi, l1, zg, l2 in O.KORZENIE:
            c, s = math.cos(math.radians(fi)), math.sin(math.radians(fi))
            with p.uklad(pos=(0, G + 0.2, 0), obrot=(th * c, 0, th * s)):
                b = math.radians(zg)
                kon = (-l2 * math.sin(b) * s, 0.45 + l1 + l2 * math.cos(b), l2 * math.sin(b) * c)
                p.rura("Korzen", [(0, 0.2, 0), (0, 0.45 + l1, 0), kon], [0.3, 0.23, 0.09], "drewno_ciemne", segm=4, gest=1)
