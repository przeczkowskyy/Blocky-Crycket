# -*- coding: utf-8 -*-
"""FOREST SLIME (Leśny Slime) w stylu Candy — SZKIC. Kości, zaczepy i klipy z `swiat/postacie/lesny_slime.py`.

Ten sam sześcian galarety z kiełkiem, liściem i grzybkiem; zmiana: poduszkowata bryła, ciemniejsza stopka, duże oczy
z białkiem. Ciało jest jednolicie zielone jak w obecnym modelu; od trawy odcina je ciemna
stopka, jasna czapa na górze i ciemny kiełek. Wszystkie miny leżą na płaskim licu i wystają najwyżej 0,09 — klipy chowają je o 0,1 w głąb.
"""
import math

from swiat.las_potwory_candy.wspolne import BIEL, STRONY, TUSZ, kolec, lisc, tarcza, z_na_miekkim, z_oryginalu
from swiat.postacie import lesny_slime as O

PALETA = {"galareta": "7EDB57", "galareta_jasna": "B6F58A", "czapa": "A9F07C", "stopka": "0B5E34", "stopka_jasna": "14803F", "kielek": "0F8A4C", "kielek_jasny": "7FE36A",
          "teczowka": "18A06A", "brew": "16834A", "rumieniec": "FF7F9E", "jezyk": "FF6F8E", "lisc": "F2A52B", "lisc_zylka": "C97A14",
          "grzyb": "EE3B34", "trzon": "FFF0CF", "kwas": "D8FF4A"}
CIALO, ROZM, KW = (0.0, O.H / 2, 0.0), (2.74, O.H, 2.84), 0.6


def _lico(x, y):
    return z_na_miekkim(x, y, CIALO, ROZM, KW)


def zbuduj():
    p = z_oryginalu(O, "Forest Slime", PALETA)
    _galareta(p)
    _kielek(p)
    _oczy(p)
    _usta(p)
    _ruchome(p)
    return p


def _galareta(p):
    with p.model("Dol"):
        p.miekki("Galareta", CIALO, ROZM, "galareta", "poswiata", kw=KW, segm=5)
        p.miekki("Czapa", (0, O.H - 0.2, 0), (2.5, 0.5, 2.6), "czapa", "poswiata", kw=0.5, segm=3)
        p.miekki("Stopka", (0, 0.24, 0), (3.0, 0.5, 3.06), "stopka", "zwykly", kw=0.45, segm=2)
        for i, (x, z, d) in enumerate(((-0.95, 1.38, 0.5), (0.55, 1.42, 0.66), (1.38, 0.1, 0.6), (-1.38, 0.35, 0.56))):
            p.miekki("Stopka fala", (x, 0.36, z), (d if abs(z) > 1 else 0.3, 0.46, 0.3 if abs(z) > 1 else d), "stopka", "zwykly", kw=0.05, segm=2)
        # połysk galaretki na górnych rogach i rumieńce na licu (spłaszczają się razem z bryłą)
        p.kula("Odblask", (-0.82, 2.3, _lico(-0.82, 2.3) - 0.02), (0.62, 0.22, 0.1), BIEL, "swiecacy", rot=(-30, -20, 24), segm=8)
        p.kula("Odblask maly", (-0.38, 2.46, _lico(-0.38, 2.46) - 0.02), (0.2, 0.15, 0.1), BIEL, "swiecacy", rot=(-34, -8, 10), segm=6)
        for s, zn in STRONY:
            p.kula("Rumieniec", (zn * 1.02, 0.84, _lico(1.02, 0.84) + 0.0), (0.38, 0.24, 0.08), "rumieniec", rot=(0, zn * 26, 0), segm=8)
        # bąbelki oraz liść i grzybek zatopione w prawym boku i w plecach
        for x, y, z, d in ((1.37, 1.9, -0.5, 0.3), (1.37, 1.45, -0.85, 0.2), (-1.37, 2.05, 0.55, 0.26), (0.75, 1.9, -1.4, 0.3)):
            p.kula("Babel", (x, y, z), (0.1 if abs(x) > 1.2 else d, d, d if abs(x) > 1.2 else 0.1), "galareta_jasna", "polysk", segm=6, dokladnie=True)
        with p.uklad(pos=(-1.35, 1.55, -0.1), obrot=(0, -90, 0)):
            lisc(p, "Lisc w galarecie", (-0.35, -0.28, 0), 1.0, 0.56, (0, 0, -52), "lisc", "lisc_zylka", gr=0.2)
        for pos, ry in (((-1.36, 0.6, -0.75), -90), ((-0.7, 0.95, -1.39), 180)):
            with p.uklad(pos=pos, obrot=(0, ry, 0)):
                p.kula("Trzon w galarecie", (0, 0.12, 0), (0.26, 0.42, 0.12), "trzon", segm=6)
                p.kula("Kapelusz w galarecie", (0, 0.42, 0.02), (0.72, 0.4, 0.16), "grzyb", segm=8)
                p.kula("Kropka w galarecie", (0.14, 0.45, 0.09), (0.16, 0.14, 0.06), "trzon", segm=6)


def _kielek(p):
    h = O.KIELEK_H
    with p.na("Kielek"):
        p.rura("Lodyzka", [(0, -0.12, 0), (0.03, h * 0.5, 0.02), (0, h + 0.02, 0)], [0.15, 0.1, 0.1], "kielek", segm=6, gest=1)
    for s, zn in STRONY:
        with p.na("Listek" + s):
            lisc(p, "Listek", (0, -0.04, 0), 0.86, 0.56, (-52, 0, -zn * 60), "kielek", "kielek_jasny", gr=0.3)


def _oczy(p):
    Y = O.YO + 0.1
    for s, zn in STRONY:
        x = zn * 0.57
        z = _lico(x, Y) - 0.005
        with p.model("Oczy"), p.uklad(pos=(x, Y, z - 0.034), obrot=(0, zn * 10, 0)):
            # płaskie warstwy: razem 0,09 grubości, żeby schowane o 0,1 oko znikało pod licem
            tarcza(p, "Oko obwodka", (0, 0, 0), 0.9, 1.06, 0.045, TUSZ, "matowy", 12)
            tarcza(p, "Oko bialko", (0, 0, 0.018), 0.78, 0.94, 0.04, BIEL, segm=12)
            tarcza(p, "Oko teczowka", (-zn * 0.05, -0.03, 0.04), 0.6, 0.74, 0.03, "teczowka")
            tarcza(p, "Oko zrenica", (-zn * 0.05, -0.02, 0.054), 0.42, 0.55, 0.023, TUSZ, segm=10)
            tarcza(p, "Oko blysk", (-0.14, 0.16, 0.062), 0.22, 0.26, 0.02, BIEL, "swiecacy", 8)
            tarcza(p, "Oko blysk", (0.1, -0.16, 0.062), 0.11, 0.12, 0.02, BIEL, "swiecacy", 6)
        with p.model("Oczy"):
            yb = Y + 0.64
            p.miekki("Brew", (zn * 0.56, yb, _lico(zn * 0.56, yb) - 0.005), (0.62, 0.2, 0.12), "brew", rot=(-12, zn * 12, zn * 13), kw=0.4, segm=2)
        # pozostałe miny: w spoczynku 0,1 głębiej, klip wysuwa tę, której potrzebuje
        z0 = _lico(0.57, Y) - 0.1 - 0.012
        for kosc, pk in (("Powieki", [(-0.34, 0.1), (-0.13, -0.09), (0.13, -0.09), (0.34, 0.1)]),
                         ("OczyRad", [(-0.34, -0.14), (-0.15, 0.14), (0.15, 0.14), (0.34, -0.14)]),
                         ("OczyZac", [(zn * 0.3, 0.26), (-zn * 0.22, 0.0)]), ("OczyZac", [(-zn * 0.22, 0.0), (zn * 0.3, -0.26)])):
            with p.model(kosc):
                p.rura("Mina " + kosc + s, [(x + a, Y + b, z0 - 0.17 * (zn * a)) for a, b in pk], 0.072, TUSZ, "polysk", segm=4, gest=1)
        with p.model("OczyWiel"), p.uklad(pos=(x, Y + 0.02, z - 0.128), obrot=(0, zn * 10, 0)):
            tarcza(p, "Wiel obwodka", (0, 0, 0), 1.0, 1.2, 0.05, TUSZ, "matowy", 12)
            tarcza(p, "Wiel bialko", (0, 0, 0.02), 0.88, 1.06, 0.045, BIEL, segm=12)
            tarcza(p, "Wiel zrenica", (-zn * 0.05, 0, 0.055), 0.3, 0.38, 0.025, TUSZ, segm=8)
            tarcza(p, "Wiel blysk", (-zn * 0.05 - 0.06, 0.09, 0.075), 0.1, 0.12, 0.014, BIEL, "swiecacy", 6)


def _usta(p):
    Y = O.YU - 0.04
    z, z0 = _lico(0, Y) + 0.0, _lico(0, Y) - 0.1
    with p.model("Usta"):
        tarcza(p, "Usmiech", (0, Y, z - 0.01), 0.42, 0.3, 0.06, TUSZ, segm=10)
        p.miekki("Usmiech gora", (0, Y + 0.13, z + 0.005), (0.5, 0.15, 0.1), "galareta", "poswiata", kw=0.4, segm=2)
        p.kula("Usmiech jezyk", (0.01, Y - 0.07, z + 0.03), (0.22, 0.12, 0.05), "jezyk", segm=6)
        kolec(p, "Zabek", (-0.11, Y + 0.075, z + 0.045), 0.1, (180, 0, 0), 0.09, BIEL, "polysk", 5, True)
    with p.model("UstaO"):
        tarcza(p, "Buzia o", (0, Y, z0), 0.36, 0.42, 0.06, TUSZ, segm=10)
        p.kula("Buzia o jezyk", (0, Y - 0.1, z0 + 0.03), (0.2, 0.13, 0.05), "jezyk", segm=6)
    with p.model("UstaRad"):
        tarcza(p, "Buzia rad", (0, Y, z0), 0.6, 0.46, 0.06, TUSZ, segm=12)
        p.miekki("Buzia rad gora", (0, Y + 0.19, z0 + 0.004), (0.68, 0.19, 0.11), "galareta", "poswiata", kw=0.4, segm=2)
        p.kula("Buzia rad jezyk", (0, Y - 0.12, z0 + 0.034), (0.32, 0.17, 0.05), "jezyk", segm=6)
    with p.model("UstaFala"):
        p.rura("Falka", [(-0.26 + 0.13 * i, Y + 0.05 * (1 if i % 2 else -1), z0 + 0.01) for i in range(5)], 0.06, TUSZ, "polysk", segm=5, gest=1)


def _ruchome(p):
    with p.na("Policzki"):
        for s, zn in STRONY:
            p.kula("Policzek", (zn * 0.86, 0, -0.32), (0.56, 0.48, 0.36), "galareta", "poswiata", segm=8)
            p.kula("Policzek rumieniec", (zn * 0.88, -0.01, -0.18), (0.36, 0.24, 0.1), "rumieniec", segm=6)
    for n, (st, (nx, _, nz)) in O.BOKI.items():
        with p.na(n):
            hb = 0.55 if n == "Przod" else O.H_BRZ
            dl = O.W - (1.5 if n == "Przod" else 1.0)
            p.kula("Brzuszek", (0, 0, 0), (O.T_BRZ, hb, dl) if nx else (dl, hb, O.T_BRZ), "galareta", "poswiata", segm=10, dokladnie=True)
    with p.na("Lisc", obrot=(0, 25, 0)):
        lisc(p, "Lisc", (-0.6, 0, 0), 1.25, 0.66, (-90, 0, -90), "lisc", "lisc_zylka", gr=0.16)
    with p.na("Grzybek"):
        h, kh = O.GRZYB_H
        p.toczony("Trzon", (0, 0, 0), [(0.15, 0), (0.11, h * 0.6), (0.13, h)], "trzon", segm=6)
        p.kula("Kapelusz", (0, h + 0.1, 0), (0.78, 0.46, 0.78), "grzyb", segm=8)
        p.kula("Kropka", (0.1, h + 0.3, 0.08), (0.18, 0.08, 0.18), "trzon", segm=6)
    with p.na("Kula"):
        p.kula("Banka kwasu", (0, 0, 0), O.R_KULA * 2, "kwas", "swiecacy", segm=10, dokladnie=True)
        p.kula("Banka blysk", (-0.1, 0.12, O.R_KULA - 0.07), (0.15, 0.17, 0.08), BIEL, "swiecacy", segm=6)
    with p.na("Plusk"):
        for x, z, a, b in ((0, 0, 1.3, 1.0), (0.42, 0.3, 0.62, 0.52), (-0.45, -0.25, 0.5, 0.44)):
            p.kula("Kaluza", (x, 0.03, z), (a, 0.1, b), "kwas", "swiecacy", segm=8)
        for i in range(6):
            a, r = math.radians(30 + 60 * i), 0.14 if i % 2 else 0.1
            p.kula("Korona", (0.55 * math.sin(a), 0.1 + r * 0.6, 0.45 * math.cos(a)), r * 2, "kwas", "swiecacy", segm=6)
    for n, (_, _, r) in O.KROPLE.items():
        with p.na(n):
            p.miekki("Kropelka", (0, r * 0.82, 0), (2.2 * r, 1.64 * r, 2.2 * r), "stopka_jasna", "zwykly", kw=0.05, segm=2)
            p.kula("Kropelka blysk", (-r * 0.35, r * 1.3, r * 0.6), (r * 0.5, r * 0.4, r * 0.3), BIEL, "swiecacy", segm=6)
