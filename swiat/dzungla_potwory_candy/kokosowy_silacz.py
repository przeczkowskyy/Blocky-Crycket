# -*- coding: utf-8 -*-
"""KOKOSOWY SIŁACZ w stylu Candy (D-294) — SZKIC. Kości, zaczepy i klipy z `swiat/postacie/kokosowy_silacz.py` bez zmian.

Ta sama krępa małpa-siłacz: ogromne barki, beczkowata pierś, łeb nisko, długie ręce z karwaszami z liści
i kokosami w pięściach tuż nad ziemią, krótkie pałąkowate nogi, pas z liany ze złotą klamrą-kwiatem, opaska z liści.
Zmiana: miękkie bryły, rury rąk i nóg, kokosy z włóknami i trzema oczkami, oczy z brwią; żywy akcent = czerwony
kwiat za uchem i w klamrze.
"""
import math

from swiat.bagno_potwory_candy.cukier import oczy_wieksze, oszczedz, powieksz, przesun
from swiat.las_potwory_candy.wspolne import BIEL, STRONY, TUSZ, kolec, lisc, lu, na_el, oczy, z_oryginalu
from swiat.postacie import kokosowy_silacz as O

PALETA = {"futro": "C4692A", "futro_ciemne": "8E421C", "futro_jasne": "EE9440", "skora": "FFB870", "twarz": "FFD8A0",
          "dlon": "7C3A24", "kokos": "B0702E", "kokos_wlokno": "FFD98A", "kokos_oko": "33180A", "lisc": "1FC05C",
          "lisc_jasny": "93EC3A", "liana": "0E9460", "kwiat": "FF2C72", "zloto": "FFC71E", "turkus": "30E0E8", "zab": "FFFAEA",
          "teczowka": "8A4A20", "miazsz": "FFFBEA"}
TWARZ = ((0, 6.0, 1.15), (1.3, 1.1, 0.9))


def _cukier(p):
    """Runda 2: większy łeb z dużymi oczami, większe kokosy w pięściach, naramiennik z połówki kokosa z kwiatem."""
    powieksz(p, ("Glowa", "Szczeka"), (0.0, 6.02, 0.95), 1.3)
    oczy_wieksze(p, "Glowa", 1.45)
    przesun(p, ("Glowa",), (0.0, 0.07, 0.02), ("Brew",))
    for s, zn in STRONY:
        powieksz(p, ("Kokos" + s, "Dlon" + s), lu(O.KOKOS, zn), 1.07)
    with p.model("Tulow"):
        with p.uklad(pos=(1.85, 5.82, 0.15), obrot=(0, 0, -28)):
            p.toczony("Naramiennik", (0, 0, 0), [(0.82, 0.0), (0.76, 0.28), (0.56, 0.5), (0.0, 0.6)], "kokos", segm=12)
            p.toczony("Naramiennik miazsz", (0, -0.1, 0), [(0.9, 0.0), (0.9, 0.12)], "miazsz", segm=14)
        for i in range(5):
            a = math.radians(90 + i * 72)
            p.kula("Hibiskus", (1.9 + 0.3 * math.cos(a), 6.05 + 0.3 * math.sin(a), 0.9), (0.46, 0.46, 0.2), "kwiat", segm=8)
        p.kula("Hibiskus srodek", (1.9, 6.05, 1.02), (0.26, 0.26, 0.18), "zloto", segm=8)
    oszczedz(p, miekkie=2, kule=7, rury=6)


def zbuduj():
    p = z_oryginalu(O, "Kokosowy Siłacz", PALETA)
    _nogi(p)
    _biodra(p)
    _tulow(p)
    _glowa(p)
    _rece(p)
    _kokosy(p)
    _cukier(p)
    return p


def _nogi(p):
    for s, zn in STRONY:
        with p.model("Udo" + s):
            p.rura("Udo", [lu((0.66, 2.45, 0.0), zn), lu((0.82, 1.85, 0.2), zn), lu(O.KOLANO, zn)], [0.52, 0.48, 0.44], "futro", segm=10, gest=1)
        with p.model("Golen" + s):
            p.rura("Golen", [lu(O.KOLANO, zn), lu(O.KOSTKA, zn)], [0.43, 0.36], "futro", segm=10, gest=1)
            kolec(p, "Kepka", lu((1.22, 0.95, 0.12), zn), 0.32, (0, 0, -zn * 70), 0.16, "futro_ciemne", segm=5)
        with p.model("Stopa" + s):
            p.miekki("Stopa", lu((0.88, 0.17, 0.38), zn), (0.86, 0.34, 1.3), "dlon", kw=0.35, segm=2)
            for x in (0.64, 0.88, 1.1):
                p.kula("Palec stopy", lu((x, 0.12, 1.06), zn), (0.24, 0.22, 0.34), "dlon", segm=6)
            p.kula("Kciuk stopy", lu((0.44, 0.13, 0.66), zn), (0.26, 0.24, 0.36), "dlon", rot=(0, zn * 35, 0), segm=6)


def _biodra(p):
    with p.model("Biodra"):
        p.miekki("Miednica", (0, 2.55, -0.05), (2.15, 1.0, 1.6), "futro", kw=0.3, segm=3)
        p.miekki("Pas", (0, 2.98, 0.0), (2.34, 0.36, 1.82), "liana", kw=0.45, segm=2)
        with p.uklad(pos=(0, 2.98, 0.9)):
            p.toczony("Klamra", (0, 0, 0), [(0.42, 0.0), (0.42, 0.06), (0.34, 0.12)], "zloto", "metal", rot=(90, 0, 0), segm=14)
            for i in range(5):
                a = math.radians(90 + i * 72)
                p.kula("Platek klamry", (0.2 * math.cos(a), 0.2 * math.sin(a), 0.12), (0.22, 0.22, 0.08), "kwiat", segm=6)
            p.kula("Kamyk", (0, 0, 0.15), (0.16, 0.16, 0.1), "turkus", "polysk", segm=6)
        for s, zn in STRONY:
            lisc(p, "Lisc pasa", (zn * 0.75, 2.86, 0.86), 0.55, 0.36, (-8, 0, zn * 160), "lisc", zylka="lisc_jasny", gr=0.2, segm=6)


def _tulow(p):
    with p.model("Tulow"):
        with p.uklad(pos=(0, 4.25, 0.1), obrot=(8, 0, 0)):
            p.miekki("Tors", (0, 0, 0), (2.9, 2.6, 2.0), "futro", kw=0.32, segm=3)
            p.miekki("Kark", (0, 1.22, -0.45), (2.3, 0.9, 1.3), "futro_ciemne", kw=0.35, segm=2)
            for s, zn in STRONY:
                p.miekki("Piers", (zn * 0.62, 0.48, 0.86), (1.15, 0.95, 0.4), "skora", kw=0.3, segm=2)
            p.miekki("Brzuch", (0, -0.62, 0.86), (1.5, 1.15, 0.4), "skora", kw=0.3, segm=2)
            p.rura("Linia brzucha", [(0, -0.12, 1.05), (0, -0.62, 1.07), (0, -1.1, 1.03)], 0.03, "futro_jasne", segm=4)
        for s, zn in STRONY:
            p.miekki("Bark", (zn * 1.72, 5.2, 0.1), (1.42, 1.32, 1.5), "futro", rot=(0, 0, -zn * 8), kw=0.32, segm=2)
            for dz in (-0.35, 0.0, 0.3):
                kolec(p, "Kepka barku", (zn * 2.1, 5.7, 0.1 + dz), 0.32, (0, 0, -zn * 40), 0.2, "futro_ciemne", segm=5)


def _glowa(p):
    with p.model("Glowa"):
        p.miekki("Leb", (0, 6.1, 0.8), (1.55, 1.35, 1.35), "futro", kw=0.3, segm=3)
        for dx, rz in ((-0.18, 25), (0.0, 0), (0.18, -25)):
            kolec(p, "Czub", (dx, 6.72, 0.62), 0.32, (-20, 0, rz), 0.22, "futro_ciemne", segm=5)
        p.miekki("Twarz", (0, 5.98, 1.36), (1.2, 0.98, 0.36), "twarz", kw=0.4, segm=2)
        p.miekki("Pysk", (0, 5.76, 1.52), (0.98, 0.52, 0.52), "twarz", kw=0.35, segm=2)
        oczy(p, TWARZ, 26, 12, 0.16, "teczowka", spojrz=0.0, segm=10)
        for s, zn in STRONY:
            p.miekki("Brew", (zn * 0.3, 6.33, 1.52), (0.5, 0.18, 0.26), "futro_ciemne", rot=(0, 0, zn * 14), kw=0.4, segm=2)
            p.kula("Nozdrze", (zn * 0.14, 5.88, 1.79), (0.12, 0.08, 0.05), "dlon", segm=5)
            p.miekki("Ucho", (zn * 0.86, 6.08, 0.78), (0.26, 0.5, 0.44), "twarz", kw=0.3, segm=2)
            p.kula("Ucho srodek", (zn * 0.98, 6.08, 0.78), (0.05, 0.3, 0.26), "skora", segm=6)
        p.miekki("Opaska", (0, 6.5, 0.8), (1.64, 0.2, 1.44), "lisc", kw=0.45, segm=2)
        for x, rz, kol in ((0.28, -20, "lisc"), (0.0, 0, "lisc_jasny"), (-0.28, 20, "lisc")):
            lisc(p, "Lisc opaski", (x, 6.55, 0.15), 0.62, 0.3, (-125, 0, rz), kol, gr=0.2, segm=6)
        with p.uklad(pos=(-0.82, 6.55, 1.02), obrot=(0, -40, 0)):
            for i in range(5):
                a = math.radians(90 + i * 72)
                p.kula("Kwiat", (0.15 * math.cos(a), 0.15 * math.sin(a), 0), (0.24, 0.24, 0.09), "kwiat", segm=6)
            p.kula("Kwiat srodek", (0, 0, 0.05), (0.13, 0.13, 0.08), "zloto", segm=6)
    with p.model("Szczeka"):
        p.miekki("Zuchwa", (0, 5.38, 1.4), (0.95, 0.36, 0.64), "twarz", kw=0.35, segm=2)
        p.rura("Usta", [(-0.32, 5.58, 1.66), (0, 5.53, 1.74), (0.32, 5.58, 1.66)], 0.035, TUSZ, segm=4)
        for s, zn in STRONY:
            kolec(p, "Kiel", (zn * 0.24, 5.55, 1.68), 0.16, (0, 0, 0), 0.1, "zab", "polysk", segm=5)


def _rece(p):
    for s, zn in STRONY:
        with p.model("Ramie" + s):
            p.rura("Ramie", [lu((1.8, 5.45, 0.1), zn), lu((2.1, 4.6, 0.2), zn), lu(O.LOKIEC, zn)], [0.55, 0.5, 0.46], "futro", segm=10, gest=1)
            p.kula("Lokiec", lu(O.LOKIEC, zn), (0.95, 0.9, 0.95), "futro_ciemne", segm=8)
        with p.model("Przedramie" + s):
            p.rura("Przedramie", [lu(O.LOKIEC, zn), lu((2.35, 2.55, 0.55), zn)], [0.56, 0.54], "futro", segm=10, gest=1)
            with p.uklad(pos=lu((2.34, 2.5, 0.54), zn), obrot=(9, 0, -zn * 5)):
                p.toczony("Karwasz", (0, 0, 0), [(0.6, 0.0), (0.63, 0.25), (0.62, 0.5), (0.66, 0.56), (0.6, 0.62)], "lisc", segm=14)
                for k in (-40, 0, 40):
                    a = math.radians(k + (0 if zn > 0 else 180))
                    lisc(p, "Lisc karwasza", (0.62 * math.sin(a), 0.62, 0.62 * math.cos(a)), 0.4, 0.26, (0, k + (0 if zn > 0 else 180), 0), "lisc_jasny", gr=0.2, segm=5)
        with p.model("Dlon" + s):
            p.miekki("Piesc", lu((2.37, 2.08, 0.62), zn), (0.98, 0.74, 0.98), "dlon", kw=0.35, segm=2)
            for x in (2.08, 2.28, 2.48, 2.68):
                p.miekki("Palec", lu((x, 1.74, 1.3), zn), (0.22, 0.44, 0.26), "dlon", rot=(18, 0, 0), kw=0.3, segm=2)
            p.miekki("Kciuk", lu((1.86, 1.76, 0.95), zn), (0.24, 0.42, 0.28), "dlon", rot=(0, 0, zn * 15), kw=0.3, segm=2)


def _kokosy(p):
    R = O.R_KOKOSA
    for s, zn in STRONY:
        with p.model("Kokos" + s):
            c = lu(O.KOKOS, zn)
            p.kula("Kokos", c, (2 * R, 2 * R, 2 * R), "kokos", segm=12)
            for ry in (-50, 10, 70):
                with p.uklad(pos=c, obrot=(0, ry, 0)):
                    luk = [(0, R * 1.01 * math.sin(math.radians(t)), R * 1.01 * math.cos(math.radians(t))) for t in (-60, -30, 0, 30, 60)]
                    p.rura("Wlokno", luk, 0.035, "kokos_wlokno", segm=4)
            for az, wz in ((-14, -30), (14, -30), (0, -12)):
                pt, rot = na_el((c, (2 * R, 2 * R, 2 * R)), az, wz, 0.0)
                p.kula("Oczko", pt, (0.13, 0.13, 0.06), "kokos_oko", rot=rot, segm=6)
