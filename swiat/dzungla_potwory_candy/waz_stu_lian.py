# -*- coding: utf-8 -*-
"""WĄŻ STU LIAN, runda 3 — smocza żmija. Kości, zaczepy i klipy z `swiat/postacie/waz_stu_lian.py` bez zmian.

Gruby splot i kark z cierniami z liany, szeroki kanciasty łeb z ciężkimi łukami brwiowymi, wąskie świecące ślepia,
długie kły widoczne przy zamkniętym pysku, kaptur-kwiat z ostrych płatków w głębokiej czerwieni.
"""
import math

from swiat.bagno_potwory_candy.cukier import powieksz
from swiat.bagno_potwory_candy.groza import belka, blok, brew, pylon, slepia, zab
from swiat.las_potwory_candy.wspolne import STRONY, z_oryginalu
from swiat.postacie import waz_stu_lian as O

PALETA = {"liana": "0C7A44", "liana_ciemna": "064A36", "liana_jasna": "3CB428", "drewno": "8A3410", "brzuch": "D8C41E",
          "brzuch_cien": "A8860E", "platek": "B80A2C", "platek_ciemny": "5E0620", "platek_jasny": "F0302E", "zar": "FFB014",
          "oko": "FFE414", "oko_jasne": "FFFBC0", "cien": "041A14", "kiel": "F6ECC0", "paszcza": "5E0820", "jezyk": "FF2A4A"}
L = O._lb


def zbuduj():
    p = z_oryginalu(O, "Wąż Stu Lian", PALETA)
    _cialo(p)
    _szyja(p)
    _glowa(p)
    _kaptur(p)
    powieksz(p, ("Glowa", "Szczeka", "Jezyk"), L((0, 13.3, 2.0)), 1.08, ("Kark", "Czaszka", "Pysk", "Nos", "Rog", "Oczodol", "Oko", "Luk",
             "Skron", "Ciern", "Nozdrze", "Kiel", "Zab", "Podniebienie", "Zuchwa", "Podgardle", "Wnetrze", "Gardlo", "Jezyk", "Widelec"))
    return p


def _rama(a, b):
    """Kierunek, bok (poziomo) i góra odcinka a→b."""
    d = [b[j] - a[j] for j in range(3)]
    n = math.sqrt(sum(x * x for x in d)) or 1.0
    d = [x / n for x in d]
    bok = [d[2], 0.0, -d[0]]
    nb = math.sqrt(bok[0] ** 2 + bok[2] ** 2) or 1.0
    bok = [bok[0] / nb, 0.0, bok[2] / nb]
    gora = [d[1] * bok[2] - d[2] * bok[1], d[2] * bok[0] - d[0] * bok[2], d[0] * bok[1] - d[1] * bok[0]]
    if gora[1] < 0:
        gora = [-x for x in gora]
    return d, bok, gora


def _ciern(p, c, kier, dl, gr, kolor="drewno"):
    """Cierń od punktu c w kierunku kier."""
    n = math.sqrt(sum(v * v for v in kier)) or 1.0
    belka(p, "Ciern", c, tuple(c[j] + kier[j] / n * dl for j in range(3)), gr, 0.0, kolor, f=0.0)


def _pnacze(p, pts, rs, faza):
    out = []
    for i, c in enumerate(pts):
        _, bok, gora = _rama(pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)])
        al = math.radians(90 + 70 * math.sin(i * 0.9 + faza))
        out.append(tuple(c[j] + rs[i] * 0.95 * (math.cos(al) * bok[j] + math.sin(al) * gora[j]) for j in range(3)))
    p.rura("Pnacze", out, [x * 0.2 for x in rs], "drewno", segm=5, gest=1)


def _cialo(p):
    krok = 22.5
    n = int(O.KAT_ZWOJU / krok)
    dane = [O._zwoj(i * krok) for i in range(n + 1)]
    pts = [d[0] for d in dane] + [O.SZYJA[0]]
    rs = [d[1] * 0.56 for d in dane] + [1.35]
    pts = [(x, y + 0.1, z) for x, y, z in pts[:-1]] + pts[-1:]     # spód zwoju nie tonie w ziemi
    gr_ogona = int(O.KONIEC_OGONA / krok) + 1
    with p.model("Ogon"):
        p.rura("Ogon", pts[:gr_ogona + 1], rs[:gr_ogona + 1], "liana", segm=7, gest=1)
        for kat in (-40, 0, 40):
            a = math.radians(kat)
            _ciern(p, pts[0], (math.sin(a) + 0.4, 0.35, math.cos(a)), 0.9, 0.3)
    with p.model("Zwoj"):
        p.rura("Zwoj", pts[gr_ogona - 1:], rs[gr_ogona - 1:], "liana", segm=8, gest=1)
        _pnacze(p, pts[gr_ogona:], rs[gr_ogona:], 0.0)
        for i in range(gr_ogona, n):
            c, r = pts[i], rs[i]
            _, bok, _g = _rama(pts[i - 1], pts[i + 1])
            naz = (math.sin(math.radians(-90.0 + i * krok)), 0.0, math.cos(math.radians(-90.0 + i * krok)))
            with p.uklad(pos=(c[0] + naz[0] * r * 0.34, c[1] + r * 0.72, c[2] + naz[2] * r * 0.34), obrot=(0, -90.0 + i * krok, 0)):
                pylon(p, "Luska", (0, 0.12, 0), (r * 0.95, 0.36, r * 1.0), (r * 0.5, r * 0.6), "liana_ciemna" if i % 2 else "liana_jasna", rot=(26, 0, 0), f=0.06)
            if i % 2 == 0:
                _ciern(p, (c[0] + naz[0] * r * 0.7, c[1] + r * 0.6, c[2] + naz[2] * r * 0.7), (naz[0], 0.9, naz[2]), 0.95 * r, 0.42 * r)


def _szyja(p):
    punkty = O.SZYJA + [O.GLOWA]
    for k, kosc in enumerate(("Szyja1", "Szyja2", "Szyja3")):
        a, b = punkty[k], punkty[k + 1]
        g0 = 1.46 - 0.1 * k
        pts = [tuple(a[j] + (b[j] - a[j]) * t for j in range(3)) for t in (-0.08, 0.33, 0.66, 1.04)]
        rs = [g0, g0 * 0.97, g0 * 0.93, g0 * 0.89]
        with p.model(kosc):
            p.rura("Szyja", pts, rs, "liana" if k % 2 == 0 else "liana_ciemna", segm=8, gest=1)
            d, _, _ = _rama(a, b)
            nz = (0.0, -d[2], d[1])                                    # „przód” szyi (brzuch)
            rx = math.degrees(math.atan2(nz[2], nz[1]))
            for t in (0.1, 0.34, 0.58, 0.82):
                c = tuple(a[j] + (b[j] - a[j]) * t for j in range(3))
                r = g0 * 0.9
                pylon(p, "Brzuszna plyta", (c[0], c[1] + nz[1] * r * 0.9, c[2] + nz[2] * r * 0.9), (r * 1.3, 0.36, 0.98), (r * 1.0, 0.68),
                      "brzuch" if int(t * 100) % 48 == 10 else "brzuch_cien", rot=(rx, 0, 0), f=0.07)
                for zn in (1, -1):
                    _ciern(p, (c[0] + zn * r * 0.9, c[1] - nz[1] * r * 0.25, c[2] - nz[2] * r * 0.25), (zn, -nz[1] * 0.3 + 0.55, -nz[2] * 0.6), 1.05, 0.5)
                _ciern(p, (c[0], c[1] - nz[1] * r * 0.9, c[2] - nz[2] * r * 0.9), (0.0, -nz[1] + 0.6, -nz[2]), 1.2, 0.55, "liana_jasna")


def _glowa(p):
    with p.model("Glowa"):
        pylon(p, "Kark", L((0, 12.85, 1.55)), (3.0, 1.8, 1.6), (2.6, 1.4), "liana_ciemna", f=0.3)
        pylon(p, "Czaszka", L((0, 13.05, 2.45)), (3.9, 1.5, 2.3), (2.9, 2.0), "liana", przes=(0, -0.15), f=0.22)
        belka(p, "Pysk", L((0, 12.98, 3.0)), L((0, 12.86, 4.55)), 1.9, 1.3, "liana", f=0.18)
        pylon(p, "Nos plyta", L((0, 13.42, 4.05)), (1.3, 0.34, 1.2), (0.7, 0.8), "liana_ciemna", rot=(6, 0, 0), f=0.06)
        zab(p, "Rog nosa", L((0, 13.5, 4.4)), 0.55, 0.9, "kiel", rot=(20, 0, 0))
        slepia(p, 1.3, L((0, 13.42, 0))[1], L((0, 0, 3.8))[2], 1.25, 0.46, "oko", "oko_jasne", "cien", kat=24, ob=34, zrenica="cien")
        brew(p, 1.3, L((0, 13.82, 0))[1], L((0, 0, 3.66))[2], (1.9, 0.6, 1.2), "liana_ciemna", kat=28, ob=30, f=0.1, nazwa="Luk brwiowy")
        for zn in (1, -1):
            pylon(p, "Skron", L((zn * 1.45, 13.05, 2.5)), (0.9, 1.3, 2.0), (0.5, 1.3), "liana_jasna", rot=(0, zn * 14, -zn * 12), f=0.14)
            belka(p, "Rog", L((zn * 1.0, 13.7, 2.4)), L((zn * 2.1, 14.75, 0.7)), 0.75, 0.0, "kiel", f=0.0)
            for y, z, x, dl in ((13.2, 2.0, 2.0, 1.3), (12.7, 2.2, 1.95, 1.05)):
                _ciern(p, L((zn * x * 0.85, y, z)), (zn, 0.2 if y > 13 else -0.15, -0.8), dl * 1.25, 0.6)
            blok(p, "Nozdrze", L((zn * 0.34, 13.2, 4.61)), (0.3, 0.14, 0.1), "cien", rot=(0, 0, zn * 26), f=0.0)
            # długie kły na zewnątrz żuchwy, widoczne przy zamkniętym pysku
            zab(p, "Kiel", L((zn * 0.86, 12.5, 4.15)), 0.5, 1.75, "kiel", rot=(184, 0, zn * 6))
            for z, dl in ((3.62, 0.5), (3.12, 0.75), (2.62, 0.46)):
                zab(p, "Zab", L((zn * 0.98, 12.5, z)), 0.32, dl, "kiel", rot=(180, 0, zn * 6))
        blok(p, "Podniebienie", L((0, 12.42, 3.12)), (1.9, 0.08, 2.9), "paszcza", f=0.0)
    with p.model("Szczeka"):
        pylon(p, "Zuchwa", L((0, 12.08, 3.0)), (1.6, 0.7, 2.95), (2.05, 3.4), "liana_ciemna", f=0.14)
        pylon(p, "Podgardle", L((0, 11.74, 2.6)), (1.1, 0.34, 2.2), (1.55, 2.5), "brzuch_cien", f=0.08)
        blok(p, "Wnetrze", L((0, 12.42, 3.08)), (1.85, 0.08, 2.8), "paszcza", f=0.0)
        blok(p, "Gardlo zar", L((0, 12.47, 2.4)), (0.8, 0.06, 1.0), "zar", f=0.0, mat="swiecacy")
        for zn in (1, -1):
            zab(p, "Kiel dolny", L((zn * 0.62, 12.34, 4.1)), 0.34, 0.5, "kiel", rot=(-8, 0, -zn * 8))
            _ciern(p, L((zn * 0.9, 12.0, 2.2)), (zn, -0.3, -0.6), 0.9, 0.42)
    with p.model("Jezyk"):
        p.rura("Jezyk", [L((0, 12.48, 2.95)), L((0, 12.48, 4.1))], 0.09, "jezyk", "polysk", segm=5, gest=1)
        for s, zn in STRONY:
            p.rura("Widelec", [L((0, 12.48, 4.05)), L((zn * 0.16, 12.48, 4.55))], [0.08, 0.03], "jezyk", "polysk", segm=5, gest=1)


def _platek(p, kat, dl, szer):
    """Płatek jak klinga: szeroki w połowie, ostry szpic, ciemna nasada, jasne ostrze po środku."""
    with p.uklad(pos=O.KAPTUR, obrot=(0, 0, kat - 90)), p.uklad(pos=(0, 0.7, 0), obrot=(-10, 0, 0)):
        pylon(p, "Platek nasada", (0, dl * 0.2, 0), (szer * 0.5, dl * 0.4, 0.3), (szer, 0.3), "platek_ciemny", f=0.04)
        pylon(p, "Platek", (0, dl * 0.7, 0), (szer, dl * 0.6, 0.3), (0, 0.06), "platek", f=0.02)
        zab(p, "Platek ostrze", (0, dl * 0.2, 0.2), szer * 0.24, dl * 0.68, "platek_jasny", gl=0.12)
        for zn in (1, -1):
            zab(p, "Platek hak", (zn * szer * 0.36, dl * 0.5, 0), 0.34, 0.8, "platek_ciemny", rot=(0, 0, -zn * 52), gl=0.18)


def _kaptur(p):
    for kosc, katy in {"KapturL": (-26, 8, 42), "KapturG": (72, 108), "KapturP": (138, 172, 206)}.items():
        with p.model(kosc):
            for kat in katy:
                _platek(p, kat, 3.2 if kat not in (-26, 206) else 2.6, 1.6)
    with p.model("Glowa"):
        k = O.KAPTUR
        p.walec("Srodek kwiatu", (k[0], k[1], k[2] - 0.2), (2.3, 0.4, 2.3), "platek_ciemny", "matowy", rot=(90, 0, 0), faza=0.08, segm=8)
