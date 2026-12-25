# -*- coding: utf-8 -*-
"""STRAŻNIK TOPIELI w stylu Candy (D-294) — SZKIC. Kości, zaczepy i klipy z `swiat/postacie/straznik_topieli.py`.

Ten sam przygarbiony olbrzym z błota i korzeni: przewrócona łódka jak kapelusz (turkusowy pas, wiosło w tył),
w piersi zielona latarnia w klatce z korzeni, broda z mchu, bardzo długie ręce z pięściami-sękami nad kolanami,
spódnica z wodorostów, na barkach mech, trzcina i liść grzybienia z fioletowym kwiatem, mokre nogi.
Strażnik ma być groźny jak Grove Guardian i Hourglass Guardian: ciosane bryły (twardsze rogi), ciężki łuk brwiowy
nad wąskimi świecącymi szparkami oczu, zielona poświata w gardle; żywy akcent = zielona latarnia (i oczy).
"""
import math

from swiat.bagno_potwory_candy.cukier import oczy_wieksze, oszczedz, powieksz, przesun
from swiat.las_potwory_candy.wspolne import BIEL, STRONY, TUSZ, kepa_mchu, kolec, lisc, lu, slepia, tarcza, z_oryginalu
from swiat.postacie import straznik_topieli as O

PALETA = {"bloto": "BC7642", "bloto_jasne": "E49E58", "bloto_ciemne": "925236", "mokre": "1E7F78", "korzen": "87482A",
          "korzen_jasny": "CD8848", "mech": "93EA36", "mech_ciemny": "33B04C", "wodorost": "12996F", "wodorost_jasny": "3AD69A",
          "lodz": "E6A04E", "lodz_ciemna": "A45C30", "lodz_jasna": "FFD182", "farba": "17C9CE", "latarnia": "9CFF2E",
          "latarnia_jasna": "F4FFB0", "mosiadz": "FFB92E", "gardlo": "122B30", "trzcina": "F5C552", "palka": "7C3A22",
          "lisc": "4CC93C", "kwiat": "F25ACB", "kwiat_srodek": "FFE45A"}
KW = 0.72                                       # ciosane: twardsze rogi niż u zwykłych potworów


def _cukier(p):
    """Runda 2: latarnia w piersi i ślepia jako główny akcent, groźniej: łeb wysunięty i niżej, większe bary,
    sęki-kolce na barkach, cięższe pięści; mniej trójkątów (≤ 9000)."""
    x, y, z = O.SWIATLO
    powieksz(p, ("Latarnia",), (x, y, z - 0.35), 1.42)
    powieksz(p, ("Tulow",), (x, y, z - 0.35), 1.22, ("Wneka", "Zebro"))
    oczy_wieksze(p, "Glowa", 1.55)
    przesun(p, ("Glowa",), (0.0, 0.14, 0.12), ("Brew", "Luk brwiowy"))
    przesun(p, ("Glowa", "Broda"), (0.0, -0.22, 0.3))
    for zn, kosc in ((1, "DlonL"), (-1, "DlonP")):
        c = (zn * O.PIESC[0], O.PIESC[1], O.PIESC[2])
        powieksz(p, (kosc,), (c[0], c[1] + 0.6, c[2]), 1.08)
    with p.model("Tulow"):
        for zn in (1, -1):
            for dx, dz, dl, rz in ((0.9, 0.5, 2.0, 46), (1.35, -0.4, 1.5, 66), (0.2, -0.9, 1.6, 22)):
                kolec(p, "Sek kolec", (zn * (3.0 + dx), 11.0, 0.35 + dz), dl * 1.35, (0, 0, -zn * rz), 0.8, "korzen_jasny", "matowy", segm=6)
        for zn in (1, -1):
            p.rura("Zyla", [(zn * 1.75, 9.9, 2.2), (zn * 2.5, 10.4, 2.05), (zn * 2.7, 11.2, 1.9)], [0.13, 0.1, 0.05], "latarnia", "swiecacy", segm=5, gest=1)
    for zn in (1, -1):
        powieksz(p, ("Tulow",), (zn * 3.0, 11.6, 0.3), 1.08, ("Mech bark",))
    for c in p.czesci:                                  # krótsza broda, żeby latarnia była widoczna w całości
        if c["n"].startswith("Kosmyk"):
            c["s"] = (c["s"][0], c["s"][1] * 0.6, c["s"][2])
            c["p"] = (c["p"][0], c["p"][1] + 0.25, c["p"][2])
            c["pkt"] = [[r, y * 0.6] for r, y in c["pkt"]]
    przesun(p, ("Latarnia",), (0.0, -0.42, 0.22))
    przesun(p, ("Tulow",), (0.0, -0.32, 0.0), ("Wneka", "Zebro"))
    oszczedz(p, miekkie=2, kule=7, rury=5)


def zbuduj():
    p = z_oryginalu(O, "Strażnik Topieli", PALETA)
    _nogi(p)
    _biodra(p)
    _tulow(p)
    _latarnia(p)
    _glowa(p)
    _lodz(p)
    _rece(p)
    _cukier(p)
    return p


def _korzen(p, nazwa, a, b, gr, kolor="korzen"):
    m = tuple((a[i] + b[i]) / 2 + (0.08 if i == 0 else 0) for i in range(3))
    p.rura(nazwa, [a, m, b], [gr * 0.55, gr * 0.5, gr * 0.38], kolor, segm=6, gest=1)


def _nogi(p):
    for s, zn in STRONY:
        with p.model("Noga" + s):
            p.rura("Noga", [lu((1.5, 4.9, 0.0), zn), lu((1.62, 3.6, 0.08), zn), lu((1.7, 2.3, 0.15), zn)], [1.0, 0.95, 1.0], "bloto", segm=12, gest=1)
            p.miekki("Noga mokra", lu((1.72, 1.7, 0.18), zn), (2.1, 1.6, 2.1), "mokre", kw=0.5, segm=3)
            _korzen(p, "Korzen nogi", lu((1.0, 4.2, 0.95), zn), lu((1.9, 2.0, 1.15), zn), 0.34)
            _korzen(p, "Korzen nogi", lu((2.45, 4.0, 0.2), zn), lu((2.6, 2.3, -0.2), zn), 0.3)
        with p.model("Stopa" + s):
            p.miekki("Stopa", lu((1.75, 0.4, 0.55), zn), (2.2, 0.8, 2.8), "mokre", kw=KW, segm=3)
            for ry, dl in ((-30, 1.3), (5, 1.5), (40, 1.2)):
                kat = math.radians(ry * zn)
                a = (zn * 1.75, 0.34, 1.4)
                b = (a[0] + math.sin(kat) * dl, 0.16, a[2] + math.cos(kat) * dl)
                p.rura("Palec", [a, ((a[0] + b[0]) / 2, 0.3, (a[2] + b[2]) / 2), b], [0.24, 0.2, 0.1], "korzen", segm=6, gest=1)


def _biodra(p):
    with p.model("Biodra"):
        p.miekki("Miednica", (0, 5.0, 0.1), (4.7, 2.1, 3.2), "bloto", kw=0.6, segm=3)
        p.rura("Pas korzeni", [(-2.4, 5.85, 0.3), (-1.2, 5.95, 1.6), (0, 5.85, 1.95), (1.2, 5.95, 1.6), (2.4, 5.85, 0.3)], 0.26, "korzen", segm=8)
        n = 8
        for i in range(n):
            a = 2 * math.pi * (i + 0.3) / n
            x, z = 2.4 * math.sin(a), 0.2 + 1.62 * math.cos(a)
            dl = 1.5 + 0.5 * ((i * 7) % 5) / 4.0
            lisc(p, "Wodorost", (x, 5.6, z), dl, 0.6, (180 + 8 * math.cos(a), math.degrees(a), 0), "wodorost" if i % 2 else "wodorost_jasny", gr=0.22, segm=6)


def _tulow(p):
    with p.model("Tulow"):
        p.miekki("Brzuch", (0, 7.1, 0.35), (5.3, 2.8, 3.7), "bloto", kw=0.6, segm=3)
        with p.uklad(pos=(0, 9.5, 0.45), obrot=(12, 0, 0)):
            p.miekki("Piers", (0, 0, 0), (6.4, 3.0, 3.5), "bloto", kw=KW, segm=3)
            p.miekki("Garb", (0, 1.25, -0.9), (4.7, 1.4, 2.5), "bloto_jasne", kw=0.6, segm=3)
            p.miekki("Wneka", (0, -0.45, 1.6), (2.2, 2.3, 0.3), "gardlo", kw=0.6, segm=2)
            for x0, y0, x1, y1 in ((-1.5, 0.9, -0.9, -1.7), (1.5, 0.9, 0.9, -1.7), (-1.3, 1.0, 1.3, 1.0), (-1.2, -1.75, 1.2, -1.75)):
                _korzen(p, "Zebro", (x0, y0, 1.76), (x1, y1, 1.76), 0.42)
            for x, y, rz in ((-2.4, -0.2, 20), (2.4, -0.3, -18), (-2.1, 0.8, -35), (2.2, 0.7, 40)):
                with p.uklad(pos=(x, y, 1.72), obrot=(0, 0, rz)):
                    _korzen(p, "Korzen piersi", (0, -0.8, 0), (0, 0.8, 0), 0.34)
        for y, w, rz in ((6.4, 4.4, -5), (7.3, 4.8, 4)):
            with p.uklad(pos=(0, y, 2.2), obrot=(0, 0, rz)):
                p.rura("Korzen brzucha", [(-w / 2, 0, -0.3), (-w / 4, 0.05, 0.05), (0, 0, 0.12), (w / 4, 0.05, 0.05), (w / 2, 0, -0.3)], 0.17, "korzen", segm=6)
        for s, zn in STRONY:
            p.miekki("Bark", (zn * 3.05, 10.55, 0.35), (2.8, 2.3, 3.0), "bloto", rot=(0, 0, -zn * 10), kw=KW, segm=3)
            kepa_mchu(p, "Mech bark", (zn * 3.0, 11.68, 0.3), (2.0, 0.34, 2.2), rot=(0, 0, -zn * 10), ciemny="mech_ciemny", jasny="mech", kepy=2)
            p.rura("Mech zwis", [(zn * 4.2, 11.5, 0.6), (zn * 4.35, 10.9, 0.62), (zn * 4.3, 10.3, 0.6)], [0.3, 0.26, 0.12], "mech_ciemny", segm=6)
        for x, z, rx, rz, h in ((2.6, -0.3, -12, -16, 2.4), (3.0, 0.2, -4, -26, 2.0), (3.4, -0.5, -20, -8, 1.7)):
            with p.uklad(pos=(x, 11.6, z), obrot=(rx, 0, rz)):
                p.rura("Trzcina", [(0, 0, 0), (0.03, h * 0.5, 0), (0, h - 0.45, 0)], 0.07, "trzcina", segm=5)
                p.toczony("Palka", (0, h - 0.55, 0), [(0.1, 0), (0.15, 0.1), (0.15, 0.5), (0.07, 0.62)], "palka", segm=8)
        with p.uklad(pos=(-3.05, 11.85, 0.45), obrot=(4, 0, 9)):
            p.toczony("Lisc grzybienia", (0, 0, 0), [(0.85, 0.0), (0.85, 0.06), (0.0, 0.1)], "lisc", segm=14)
            p.toczony("Kwiat", (0.25, 0.08, 0.2), [(0.12, 0.0), (0.24, 0.1), (0.2, 0.26), (0.06, 0.3)], "kwiat", segm=10, zebra=(6, 0.3))
            p.kula("Kwiat srodek", (0.25, 0.34, 0.2), (0.16, 0.08, 0.16), "kwiat_srodek", segm=6)
        for pos, sz in (((0.9, 11.0, -1.75), (2.2, 1.2, 0.4)), ((-1.2, 9.6, -1.6), (1.6, 1.4, 0.4)), ((0.3, 8.0, -1.5), (2.4, 0.9, 0.4))):
            p.miekki("Mech plecy", pos, sz, "mech", rot=(-12 if pos[1] > 9 else 0, 0, 0), kw=0.3, segm=2)
        for pos, sz in (((2.2, 7.6, 1.6), (1.1, 1.0, 1.0)), ((-2.3, 6.7, 1.5), (1.0, 0.9, 1.0)), ((-1.6, 8.0, -1.6), (1.2, 1.0, 0.8))):
            p.miekki("Gruda", pos, sz, "bloto_ciemne", kw=0.5, segm=2)


def _latarnia(p):
    x, y, z = O.SWIATLO
    with p.model("Latarnia"):
        p.rura("Uchwyt", [(x, 9.72, z - 0.1), (x, 10.0, z - 0.3), (x, 10.2, z - 0.45)], 0.07, "mosiadz", "metal", segm=6)
        p.miekki("Daszek", (x, 9.62, z), (1.5, 0.26, 1.04), "mosiadz", "metal", kw=0.6, segm=2)
        p.miekki("Swiatlo", (x, y, z), (1.15, 1.3, 0.72), "latarnia", "swiecacy", kw=0.4, segm=3)
        p.kula("Swiatlo jadro", (x, y + 0.1, z + 0.3), (0.5, 0.6, 0.2), "latarnia_jasna", "swiecacy", segm=8)
        p.miekki("Podstawa", (x, 8.08, z), (1.5, 0.26, 1.04), "mosiadz", "metal", kw=0.6, segm=2)
        for dx in (-0.42, 0.0, 0.42):
            p.rura("Pret", [(x + dx, 8.15, z + 0.4), (x + dx, 9.55, z + 0.4)], 0.05, "mosiadz", "metal", segm=5, gest=1)
        for zn in (1, -1):
            p.miekki("Slupek", (x + zn * 0.66, y, z), (0.14, 1.42, 0.84), "mosiadz", "metal", kw=0.6, segm=2)


def _glowa(p):
    with p.model("Glowa"):
        p.miekki("Leb", (0, 12.45, 1.55), (3.1, 2.5, 2.7), "bloto", kw=KW, segm=3)
        p.miekki("Potylica", (0, 12.8, 0.45), (2.7, 1.7, 1.3), "bloto_jasne", kw=0.6, segm=2)
        # ciężki łuk brwiowy z korzenia i wąskie świecące szparki pod nim
        p.miekki("Luk brwiowy", (0, 13.1, 2.82), (3.4, 0.56, 0.86), "korzen", rot=(-8, 0, 0), kw=0.6, segm=2)
        for s, zn in STRONY:
            p.miekki("Brew", (zn * 0.82, 13.12, 3.08), (1.3, 0.38, 0.5), "korzen_jasny", rot=(-8, 0, zn * -22), kw=0.6, segm=2)
            p.miekki("Oczodol", (zn * 0.76, 12.7, 2.86), (1.0, 0.56, 0.2), "gardlo", kw=0.6, segm=2)
            slepia(p, (zn * 0.76, 12.68, 2.94), (0, 0, 0), 0.82, 0.24, zn, "latarnia", zrenica="2A4A16", jasny="latarnia_jasna",
                   obwodka="gardlo", s=s, zr=(0.14, 0.75), obrot=zn * 17)
            _korzen(p, "Korzen policzka", (zn * 1.42, 13.0, 2.45), (zn * 1.56, 11.6, 2.55), 0.3)
        p.miekki("Nos", (0.05, 12.2, 3.0), (0.7, 0.85, 0.56), "bloto_ciemne", rot=(0, 0, 6), kw=0.5, segm=2)
        p.miekki("Paszcza", (0, 11.62, 2.4), (2.0, 0.5, 0.7), "gardlo", kw=0.5, segm=2)
        p.miekki("Gardlo swiatlo", (0, 11.6, 2.16), (1.2, 0.28, 0.1), "latarnia", "swiecacy", kw=0.5, segm=2)
        for x in (-0.7, -0.25, 0.25, 0.7):
            kolec(p, "Zab", (x, 11.82, 2.72), 0.3, (180, 0, 0), 0.22, "lodz_jasna", "matowy", segm=5)
    with p.model("Broda"):
        p.miekki("Zuchwa", (0, 11.35, 2.1), (2.8, 0.8, 1.7), "bloto", kw=KW, segm=2)
        p.miekki("Broda", (0, 11.05, 2.85), (2.5, 1.0, 0.6), "mech", kw=0.4, segm=2)
        for i, (x, dl, kol) in enumerate(((-1.0, 1.0, "mech_ciemny"), (-0.55, 1.45, "mech"), (-0.1, 1.7, "mech"),
                                          (0.35, 1.5, "mech_ciemny"), (0.8, 1.2, "mech"), (1.1, 0.8, "mech_ciemny"))):
            kolec(p, "Kosmyk", (x, 10.75, 2.98 + 0.05 * (i % 2)), dl, (176, 0, (i - 2.5) * 3), 0.42, kol, "matowy", segm=6)


def _lodz(p):
    H, B = 1.35, 1.3
    with p.model("Lodz"), p.uklad(pos=O.LODZ, obrot=(-4, -6, 7)):
        for zn in (1, -1):
            with p.uklad(pos=(0, H / 2, zn * B), obrot=(-zn * 10, 0, 0)):
                p.miekki("Burta", (0, 0, 0), (5.2, H, 0.2), "lodz", kw=0.8, segm=2)
                p.miekki("Pas farby", (0, -H / 2 + 0.18, zn * 0.1), (5.4, 0.28, 0.08), "farba", kw=0.8, segm=2)
                p.rura("Deska burty", [(-2.5, -0.1, zn * 0.11), (2.5, -0.1, zn * 0.11)], 0.025, "lodz_ciemna", segm=4, gest=1)
        p.miekki("Dno", (0, H + 0.04, 0), (4.8, 0.2, 2.8), "lodz_jasna", kw=0.8, segm=2)
        for x in (-1.5, 0.0, 1.5):
            p.rura("Deska dna", [(x, H + 0.15, -1.3), (x, H + 0.15, 1.3)], 0.03, "lodz_ciemna", segm=4, gest=1)
        p.miekki("Ploza", (0, H + 0.2, 0), (4.5, 0.18, 0.32), "lodz_ciemna", kw=0.8, segm=2)
        for xn in (1, -1):
            p.miekki("Pawez", (xn * 2.7, H / 2, 0), (0.2, 1.62, 2.8), "lodz_ciemna", rot=(0, 0, xn * 31), kw=0.8, segm=2)
        kepa_mchu(p, "Mech dna", (-0.8, H + 0.18, 0.4), (1.6, 0.12, 1.1), ciemny="mech_ciemny", jasny="mech", kepy=1)
        with p.uklad(pos=(1.2, H + 0.15, -0.6), obrot=(-90, 0, 0)):
            tarcza(p, "Dziura", (0, 0, -0.03), 0.6, 0.45, 0.06, "gardlo", "matowy", 10)
        with p.uklad(pos=(-1.4, 0.2, -1.0), obrot=(-62, 18, 0)):
            p.rura("Wioslo", [(0, -0.2, 0), (0, 1.6, 0), (0, 3.2, 0)], 0.1, "lodz_jasna", segm=6)
            p.miekki("Pioro wiosla", (0, 3.7, 0), (0.62, 1.15, 0.12), "lodz", kw=0.4, segm=2)


def _rece(p):
    for s, zn in STRONY:
        with p.model("Ramie" + s):
            p.rura("Ramie", [lu((3.55, 10.6, 0.3), zn), lu((3.95, 8.8, 0.6), zn), lu(O.LOKIEC, zn)], [0.72, 0.68, 0.64], "bloto", segm=10, gest=1)
            _korzen(p, "Korzen ramienia", lu((3.0, 10.4, 1.0), zn), lu((4.6, 7.3, 1.4), zn), 0.4)
            _korzen(p, "Korzen ramienia", lu((4.3, 10.0, -0.4), zn), lu((4.8, 7.2, 0.4), zn), 0.34)
            p.miekki("Lokiec", lu(O.LOKIEC, zn), (1.6, 1.35, 1.5), "bloto_ciemne", rot=(0, 20, 0), kw=KW, segm=2)
        with p.model("Przedramie" + s):
            p.rura("Przedramie", [lu(O.LOKIEC, zn), lu((4.28, 5.6, 1.1), zn), lu((4.3, 4.3, 1.25), zn)], [0.76, 0.74, 0.7], "korzen_jasny", segm=10, gest=1)
            _korzen(p, "Korzen przedramienia", lu((3.55, 6.8, 1.45), zn), lu((3.75, 4.4, 1.9), zn), 0.42)
            _korzen(p, "Korzen przedramienia", lu((5.0, 6.6, 0.6), zn), lu((5.0, 4.2, 0.9), zn), 0.36)
            p.miekki("Mech przedramienia", lu((4.45, 6.3, 0.4), zn), (0.9, 1.1, 0.36), "mech", rot=(10, 0, 0), kw=0.3, segm=2)
        with p.model("Dlon" + s):
            p.miekki("Piesc", lu(O.PIESC, zn), (1.8, 1.9, 1.8), "mokre", kw=0.62, segm=3)
            for x in (3.8, 4.2, 4.6, 4.95):
                p.miekki("Kostka", lu((x, 2.6, 2.38), zn), (0.44, 0.58, 0.54), "korzen", rot=(20, 0, 0), kw=0.5, segm=2)
            p.miekki("Kciuk", lu((3.55, 3.15, 2.1), zn), (0.48, 0.84, 0.54), "korzen", rot=(0, 0, zn * 20), kw=0.5, segm=2)
            _korzen(p, "Wlos korzenia", lu((4.7, 2.3, 1.0), zn), lu((4.95, 1.75, 0.85), zn), 0.16)
            _korzen(p, "Wlos korzenia", lu((4.0, 2.2, 0.9), zn), lu((3.85, 1.8, 0.7), zn), 0.14)
