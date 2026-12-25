# -*- coding: utf-8 -*-
"""RECHOTEK w stylu Candy (D-294) — SZKIC. Kości, zaczepy i klipy z `swiat/postacie/rechotek.py` bez zmian.

Ta sama przysadzista ropucha: płaski szeroki łeb, dwie wielkie pomarańczowe kule oczu na czubku, szeroki uśmiech
od boku do boku, kremowy brzuch i broda, kremowy pasek wzdłuż grzbietu, ciemne plamy, grube „szynki” tylnych łap.
Zmiana: miękkie bryły, poziome źrenice z błyskiem, palce z poduszeczkami; oliwka spokojniejsza, żywy akcent = oczy.
"""
from swiat.bagno_potwory_candy.cukier import oczy_wieksze
from swiat.las_potwory_candy.wspolne import BIEL, STRONY, TUSZ, lisc, lu, na_el, tarcza, z_oryginalu
from swiat.postacie import rechotek as O

PALETA = {"oliwka": "6FD62E", "oliwka_jasna": "B4F24E", "plama": "22A04A", "brzuch": "FFE766", "brzuch_cien": "F7B52E",
          "oko": "FF9D0A", "oko_cien": "FFD51F", "paszcza": "A12454", "jezyk": "FF6FA8", "palce": "FFC23D", "roz": "FF6F9C",
          "lilia": "FF5FA8", "lilia_srodek": "FFF06A"}


def _cukier(p):
    """Runda 2: wielkie pomarańczowe oczy, rumieńce i lilia wodna na grzbiecie."""
    oczy_wieksze(p, "Glowa", 1.2, ("Oko", "Zrenica", "Blysk"), srodek_y=0.14)
    with p.model("Glowa"):
        for zn in (1, -1):
            p.kula("Rumieniec", (zn * 0.93, 1.52, 1.8), (0.42, 0.22, 0.1), "roz", segm=8)
    with p.model("Cialo"):
        for i in range(6):
            lisc(p, "Lilia platek", (-0.34, 1.74, -0.72), 0.5, 0.3, (-62, i * 60, 0), "lilia", gr=0.3, segm=6)
        p.kula("Lilia srodek", (-0.34, 1.9, -0.72), (0.26, 0.2, 0.26), "lilia_srodek", segm=8)


def zbuduj():
    p = z_oryginalu(O, "Rechotek", PALETA)
    _tulow(p)
    _glowa(p)
    _paszcza(p)
    _lapy(p)
    _cukier(p)
    return p


def _plama(p, pos, sz, wy, rot, kolor="plama"):
    with p.uklad(pos=pos, obrot=rot):
        tarcza(p, "Plama", (0, 0, -0.03), sz, wy, 0.08, kolor, "matowy", 10)


def _tulow(p):
    with p.model("Cialo"):
        with p.uklad(pos=(0, 1.0, -0.45), obrot=(-9, 0, 0)):
            p.miekki("Tulow", (0, 0.08, 0), (2.42, 1.36, 2.34), "oliwka", kw=0.42, segm=3)
            p.miekki("Zad", (0, -0.05, -1.1), (2.0, 0.98, 0.7), "oliwka", kw=0.3, segm=2)
            p.rura("Pasek grzbietu", [(0, 0.6, 0.95), (0, 0.66, 0.3), (0, 0.65, -0.5), (0, 0.5, -1.1)], 0.075, "brzuch", segm=6)
            for x, z, sx, sz in ((0.55, 0.55, 0.46, 0.42), (-0.6, 0.3, 0.52, 0.5), (0.6, -0.45, 0.52, 0.56), (-0.5, -0.65, 0.42, 0.44)):
                _plama(p, (x, 0.72 - abs(x) * 0.12, z), sx, sz, (-90 + x * 20, 0, -x * 25))
            for zn in (1, -1):
                _plama(p, (zn * 1.2, 0.12, -0.7), 0.6, 0.36, (0, zn * 90, 0))
                _plama(p, (zn * 1.2, 0.26, 0.35), 0.32, 0.26, (0, zn * 90, 0))
            for x, z in ((0.95, -0.1), (-0.95, -0.25), (0.25, -0.95), (-0.3, 0.75), (0.5, 0.2), (-0.7, -0.8)):
                p.kula("Brodawka", (x, 0.6 if abs(x) > 0.9 else 0.74, z), (0.2, 0.13, 0.2), "oliwka_jasna", segm=6)
        p.miekki("Brzuch", (0, 0.58, 0.05), (2.06, 0.6, 1.66), "brzuch", kw=0.3, segm=2)
        for zn in (1, -1):
            p.miekki("Gruczol", (zn * 0.72, 1.83, 0.3), (0.5, 0.28, 0.76), "plama", kw=0.2, segm=2)


def _glowa(p):
    with p.model("Glowa"):
        p.miekki("Leb", (0, 1.66, 1.07), (2.64, 0.8, 1.5), "oliwka", kw=0.4, segm=3)
        p.miekki("Leb gora", (0, 2.04, 1.0), (2.1, 0.3, 1.16), "oliwka", kw=0.3, segm=2)
        _plama(p, (0.0, 2.17, 1.2), 0.38, 0.32, (-90, 0, 0))
        _plama(p, (0.42, 2.17, 0.62), 0.28, 0.24, (-90, 0, 0))
        # szeroki uśmiech od boku do boku, kąciki w górę
        p.rura("Usta", [(1.3, 1.4, 0.42), (1.33, 1.31, 1.0), (1.0, 1.3, 1.78), (0, 1.3, 1.83), (-1.0, 1.3, 1.78), (-1.33, 1.31, 1.0), (-1.3, 1.4, 0.42)],
               [0.03, 0.045, 0.05, 0.05, 0.05, 0.045, 0.03], TUSZ, segm=6)
        for s, zn in STRONY:
            p.kula("Nozdrze", (zn * 0.32, 1.88, 1.8), (0.13, 0.08, 0.07), TUSZ, segm=6)
            x = zn * 0.72
            p.toczony("Oko kopula", (x, 2.08, 0.95), [(0.42, 0.0), (0.44, 0.18), (0.4, 0.36)], "oliwka", segm=12)
            p.toczony("Oko powieka", (x, 2.36, 0.97), [(0.44, 0.0), (0.47, 0.06), (0.43, 0.13)], "plama", segm=14)
            p.kula("Oko", (x, 2.54, 1.0), (0.74, 0.72, 0.74), "oko", "polysk", segm=14, dokladnie=True)
            pt, rot = na_el(((x, 2.54, 1.0), (0.74, 0.72, 0.74)), zn * -8, 14, -0.02)
            with p.uklad(pos=pt, obrot=rot):
                tarcza(p, "Oko teczowka", (0, 0, -0.02), 0.6, 0.5, 0.06, "oko_cien", "polysk", 12)
                tarcza(p, "Zrenica", (0, 0, 0.0), 0.44, 0.32, 0.08, TUSZ, "polysk", 10)
                p.kula("Blysk", (-0.1, 0.12, 0.08), (0.15, 0.15, 0.08), BIEL, "swiecacy", segm=6)
                p.kula("Blysk maly", (0.12, -0.13, 0.07), (0.07, 0.07, 0.04), BIEL, "swiecacy", segm=6)
        p.miekki("Podniebienie", (0, 1.3, 1.1), (2.3, 0.05, 1.25), "paszcza", kw=0.5, segm=2)


def _paszcza(p):
    with p.model("Szczeka"):
        p.miekki("Zuchwa", (0, 1.1, 1.1), (2.52, 0.4, 1.42), "oliwka", kw=0.4, segm=2)
        p.miekki("Broda", (0, 1.02, 1.6), (2.2, 0.26, 0.42), "brzuch", kw=0.4, segm=2)
        p.miekki("Gardlo", (0, 0.92, 1.0), (2.2, 0.14, 1.2), "brzuch", kw=0.4, segm=2)
        p.miekki("Wnetrze", (0, 1.28, 1.1), (2.3, 0.04, 1.25), "paszcza", kw=0.5, segm=2)
    with p.model("Wole"):
        p.miekki("Wole", (0, 0.82, 0.95), (1.62, 0.44, 0.94), "brzuch", kw=0.15, segm=2)
        p.kula("Wole cien", (0, 0.74, 1.36), (1.1, 0.2, 0.12), "brzuch_cien", segm=8)
    with p.model("Jezyk"):
        p.rura("Jezyk", [(0, 1.2, -0.9), (0, 1.21, 0.4), (0, 1.19, 1.45)], 0.07, "jezyk", "polysk", segm=6)
        p.kula("Jezyk koniec", (0, 1.18, 1.55), (0.5, 0.2, 0.38), "jezyk", "polysk", segm=8)


def _lapy(p):
    for s, zn in STRONY:
        with p.model("LapaP" + s):
            p.rura("Ramie", [lu((0.95, 1.05, 0.55), zn), lu((1.08, 0.6, 0.75), zn), lu(O.NADGARSTEK, zn)], [0.24, 0.2, 0.17], "oliwka", segm=8, gest=1)
        with p.model("DlonP" + s):
            p.miekki("Dlon", lu((1.2, 0.08, 1.0), zn), (0.58, 0.16, 0.52), "oliwka", kw=0.3, segm=2)
            for x, z in ((1.0, 1.32), (1.22, 1.38), (1.44, 1.3)):
                p.rura("Palec", [lu((x * 0.9 + 0.12, 0.07, 1.1), zn), lu((x, 0.06, z), zn)], 0.055, "palce", segm=5)
                p.kula("Poduszka", lu((x, 0.06, z + 0.04), zn), (0.15, 0.1, 0.15), "palce", segm=6)
        with p.model("Udo" + s):
            p.rura("Udo", [lu(O.BIODRO, zn), lu((1.25, 0.86, -0.45), zn), lu(O.KOLANO, zn)], [0.5, 0.48, 0.3], "oliwka", segm=10, gest=1)
            _plama(p, lu((1.66, 0.95, -0.55), zn), 0.34, 0.5, (0, zn * 80, 0))
        with p.model("Golen" + s):
            p.rura("Golen", [lu(O.KOLANO, zn), lu((1.52, 0.5, -0.4), zn), lu(O.PIETA, zn)], [0.27, 0.24, 0.2], "oliwka", segm=8, gest=1)
        with p.model("Stopa" + s):
            p.kula("Pieta", lu((1.55, 0.2, -1.0), zn), (0.42, 0.36, 0.4), "oliwka", segm=8)
            p.miekki("Stopa", lu((1.62, 0.07, -0.4), zn), (0.52, 0.14, 1.2), "oliwka", rot=(0, zn * 8, 0), kw=0.4, segm=2)
            for x, z in ((1.48, 0.45), (1.72, 0.52), (1.92, 0.4)):
                p.rura("Palec stopy", [lu((x * 0.6 + 0.66, 0.06, 0.0), zn), lu((x, 0.05, z), zn)], 0.05, "palce", segm=5)
                p.kula("Poduszka", lu((x, 0.05, z + 0.04), zn), (0.15, 0.1, 0.15), "palce", segm=6)
