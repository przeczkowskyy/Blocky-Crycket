# -*- coding: utf-8 -*-
"""GĘBOKWIAT w stylu Candy (D-294) — SZKIC. Kości, zaczepy i klipy z `swiat/postacie/gebokwiat.py` bez zmian.

Ten sam wielki kwiat z paszczą: osiem czerwonych płatków z żółtymi czubkami wokół żółtej tarczy przeciętej paszczą
z kremowymi zębami, oczy nad paszczą, gruba łodyga z dwoma liśćmi-rękami, cebulka z liśćmi i dwie krótkie nóżki
z rozczapierzonych korzeni, krople rosy. Zmiana: miękkie płatki-liście, duże oczy z brwiami, zieleń spokojniejsza;
żywy akcent = czerwone płatki.
"""
import math

from swiat.bagno_potwory_candy.cukier import oczy_wieksze, oszczedz, powieksz, przesun
from swiat.las_potwory_candy.wspolne import BIEL, STRONY, TUSZ, kolec, lisc, lu, na_el, oczy, z_oryginalu
from swiat.postacie import gebokwiat as O

PALETA = {"lodyga": "2EC45C", "lodyga_jasna": "92EC48", "lodyga_ciemna": "149058", "zylka": "E4FF7A", "platek": "FF3556",
          "platek_nasada": "C8105A", "platek_czubek": "FFD426", "tarcza": "FFCB36", "tarcza_ciemna": "F08A18", "paszcza": "7C1248",
          "jezyk": "FF76AE", "zab": "FFFAEA", "korzen": "A35E2E", "korzen_jasny": "D29248", "rosa": "34EAF0", "teczowka": "12B86E"}
T = O.TARCZA
GORA = ((T[0], T[1] + 0.3, T[2]), (1.44, 0.9, 0.42))


def _cukier(p):
    """Runda 2: liście-ręce wysunięte przed płatki i większe, dużo większe oczy, soczyste kolory."""
    for s, zn in STRONY:
        a = lu(O.LISC, zn)
        powieksz(p, ("Lisc" + s,), a, 1.28)
        przesun(p, ("Lisc" + s,), (zn * 0.2, -0.12, 0.55))
        przesun(p, ("Lisc" + s,), (-zn * 0.16, 0.05, -0.28), ("Ogonek",))
        przesun(p, ("Lisc" + s,), (0.0, 0.0, -0.26), ("Rosa",))
        with p.model("Lisc" + s):
            p.rura("Ogonek nasada", [lu((0.12, 2.22, 0.08), zn), lu((0.55, 2.14, 0.45), zn), lu((0.86, 2.2, 0.62), zn)], 0.09, "lodyga_ciemna", segm=6, gest=1)
    oczy_wieksze(p, "Glowa", 1.5, srodek_y=-0.06)
    przesun(p, ("Glowa",), (0.0, 0.1, 0.05), ("Brew",))
    oszczedz(p, miekkie=3, kule=8)


def zbuduj():
    p = z_oryginalu(O, "Gębokwiat", PALETA)
    _nogi(p)
    _cebulka(p)
    _lodyga(p)
    _liscie(p)
    _tarcza(p)
    _platki(p)
    _cukier(p)
    return p


def _nogi(p):
    for s, zn in STRONY:
        with p.model("Noga" + s):
            p.rura("Nozka", [lu((0.45, 0.78, 0.0), zn), lu((0.52, 0.45, 0.04), zn), lu(O.KOSTKA, zn)], [0.24, 0.22, 0.2], "korzen", segm=8, gest=1)
            p.rura("Wlokno", [lu((0.64, 0.62, 0.14), zn), lu((0.7, 0.24, 0.18), zn)], 0.05, "korzen_jasny", segm=5, gest=1)
        with p.model("Stopa" + s):
            p.miekki("Stopa", lu((0.55, 0.1, 0.12), zn), (0.52, 0.22, 0.56), "korzen", kw=0.3, segm=2)
            for ry, dl in ((-40, 0.55), (-5, 0.65), (35, 0.55), (150, 0.45)):
                kat = math.radians(ry * zn)
                a = (zn * 0.55, 0.08, 0.15)
                b = (a[0] + math.sin(kat) * dl, 0.05, a[2] + math.cos(kat) * dl)
                p.rura("Korzonek", [a, ((a[0] + b[0]) / 2, 0.1, (a[2] + b[2]) / 2), b], [0.08, 0.07, 0.035], "korzen", segm=5)


def _cebulka(p):
    with p.model("Cialo"):
        p.kula("Cebulka", (0, 1.02, 0.0), (1.66, 1.16, 1.54), "lodyga_ciemna", segm=14)
        p.toczony("Cebulka gora", (0, 1.44, 0), [(0.44, 0.0), (0.4, 0.14), (0.28, 0.2)], "lodyga", segm=12)
        p.toczony("Cebulka dol", (0, 0.44, 0), [(0.3, 0.0), (0.5, 0.06), (0.48, 0.16)], "korzen", segm=12)
        for zn, k in ((1, "lodyga"), (-1, "lodyga"), (0, "lodyga_jasna")):
            p.rura("Luska", [(zn * 0.42, 1.36, 0.6 - abs(zn) * 0.04), (zn * 0.45, 1.04, 0.72 - abs(zn) * 0.1), (zn * 0.4, 0.72, 0.6 - abs(zn) * 0.04)],
                   0.05, k, segm=5)
        for i, (kat, h) in enumerate(((20, 0.55), (160, 0.5), (215, 0.6), (325, 0.55), (265, 0.45))):
            a = math.radians(kat)
            lisc(p, "Lisc nasady", (0.45 * math.cos(a), 1.25, 0.4 * math.sin(a)), h + 0.2, 0.36, (math.degrees(math.atan2(math.sin(a), 0)) * 0 - 40 * math.sin(a), -kat + 90, -40 * math.cos(a)),
                 "lodyga_jasna" if i % 2 else "lodyga", gr=0.25, segm=6)


def _lodyga(p):
    with p.model("Lodyga1"):
        p.rura("Lodyga dol", [O.LODYGA1, (0, 1.95, 0.02), O.LODYGA2], [0.3, 0.27, 0.26], "lodyga", segm=10, gest=1)
        p.toczony("Wezel", (0, 2.12, 0.06), [(0.28, 0.0), (0.34, 0.08), (0.28, 0.16)], "lodyga_ciemna", segm=12)
    with p.model("Lodyga2"):
        p.rura("Lodyga gora", [O.LODYGA2, (0, 2.85, 0.14), O.GLOWA], [0.26, 0.24, 0.22], "lodyga", segm=10, gest=1)


def _liscie(p):
    for s, zn in STRONY:
        with p.model("Lisc" + s):
            a, b = lu(O.LISC, zn), lu(O.KONIEC_LISCIA, zn)
            p.rura("Ogonek liscia", [a, lu((0.5, 2.28, 0.1), zn)], 0.08, "lodyga_ciemna", segm=6, gest=1)
            dx, dy = b[0] - lu((0.45, 2.25, 0.09), zn)[0], b[1] - 2.25
            kat = math.degrees(math.atan2(dx, dy))
            lisc(p, "Lisc", lu((0.45, 2.25, 0.09), zn), math.hypot(dx, dy) + 0.25, 0.7, (0, zn * 10, -kat), "lodyga", zylka="zylka", gr=0.2, segm=8)
            p.kula("Rosa", lu((1.1, 2.66, 0.36), zn), (0.16, 0.16, 0.16), "rosa", "polysk", segm=8)
            p.kula("Rosa blysk", lu((1.08, 2.7, 0.43), zn), (0.05, 0.05, 0.03), BIEL, "swiecacy", segm=4)


def _tarcza(p):
    x, y, z = T
    with p.model("Glowa"):
        p.toczony("Kielich", (0, y, z - 0.34), [(0.5, -0.18), (0.66, -0.05), (0.62, 0.1)], "lodyga", rot=(90, 0, 0), segm=14)
        p.rura("Szyja kwiatu", [(0, 3.12, 0.16), (0, 3.28, 0.26)], 0.24, "lodyga", segm=8, gest=1)
        p.miekki("Tarcza gora", (0, y + 0.37, z), (2 * O.R_TARCZY, 0.76, 0.38), "tarcza", kw=0.05, segm=3)
        p.miekki("Gardlo", (0, y, z - 0.06), (1.16, 0.5, 0.14), "paszcza", kw=0.3, segm=2)
        p.miekki("Podniebienie", (0, y + 0.03, z), (1.22, 0.05, 0.3), "paszcza", kw=0.5, segm=2)
        for xx in (-0.48, -0.24, 0.0, 0.24, 0.48):
            kolec(p, "Zab", (xx, y + 0.02, z + 0.1), 0.17, (180, 0, 0), 0.14, "zab", "polysk", segm=5)
        oczy(p, GORA, 22, 10, 0.15, "teczowka", spojrz=0.0, segm=10)
        for s, zn in STRONY:
            pt, rot = na_el(GORA, zn * 22, 46, 0.02)
            p.miekki("Brew", pt, (0.32, 0.08, 0.1), "tarcza_ciemna", rot=(rot[0], rot[1], -zn * 18), kw=0.4, segm=2)
            for dx, dy in ((0.56, 0.18), (0.48, 0.5)):
                p.kula("Kropka", (zn * dx, y + dy, z + 0.17), (0.09, 0.09, 0.04), "tarcza_ciemna", segm=6)
    with p.model("Szczeka"):
        p.miekki("Tarcza dol", (0, y - 0.37, z), (2 * O.R_TARCZY, 0.76, 0.38), "tarcza", kw=0.05, segm=3)
        p.miekki("Jezyk", (0, y - 0.06, z - 0.02), (0.62, 0.1, 0.32), "jezyk", "polysk", kw=0.2, segm=2)
        p.miekki("Dno paszczy", (0, y - 0.03, z), (1.22, 0.05, 0.3), "paszcza", kw=0.5, segm=2)
        for xx in (-0.36, -0.12, 0.12, 0.36):
            kolec(p, "Zab dol", (xx, y - 0.02, z + 0.1), 0.15, (0, 0, 0), 0.13, "zab", "polysk", segm=5)


def _platek(p, kat, dl=0.95, szer=0.66):
    with p.uklad(pos=O._na_tarczy(kat, O.R_TARCZY - 0.14, -0.12), obrot=(0, 0, kat - 90)), p.uklad(obrot=(-14, 0, 0)):
        lisc(p, "Platek", (0, 0, 0), dl + 0.25, szer, (0, 0, 0), "platek", gr=0.26, segm=8)
        lisc(p, "Platek nasada", (0, 0.02, 0.03), 0.42, szer * 0.62, (0, 0, 0), "platek_nasada", gr=0.3, segm=6)
        p.kula("Platek czubek", (0, dl + 0.02, 0.02), (szer * 0.5, 0.3, 0.12), "platek_czubek", segm=8)


def _platki(p):
    for kosc, katy in {"PlatkiG": (45, 90, 135), "PlatkiL": (0, 330), "PlatkiP": (180, 210), "PlatkiD": (240, 270, 300)}.items():
        with p.model(kosc):
            for kat in katy:
                _platek(p, kat)
    with p.model("Glowa"):
        for kat in (22, 112, 202, 292):
            with p.uklad(pos=O._na_tarczy(kat, 0.72, -0.36), obrot=(0, 0, kat - 90)):
                lisc(p, "Dzialka", (0, 0, 0), 0.56, 0.4, (-20, 0, 0), "lodyga_ciemna", gr=0.25, segm=6)
