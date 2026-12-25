# -*- coding: utf-8 -*-
"""ROPUCHA Z CHATKĄ w stylu Candy (D-294) — SZKIC. Kości, zaczepy i klipy z `swiat/postacie/ropucha_z_chatka.py`.

Ta sama ogromna stara ropucha w brodawkach z krzywą chatką z desek na grzbiecie: dwuspadowy dach z mchem, krzywy
kamienny komin z dymem, ciepło świecące okienko i latarenka; małe oczy pod ciężkimi powiekami, obwisła skóra pod
pyskiem, worek pod gardłem. Zmiana: miękkie bryły (ten sam rodzaj co u Rechotka), deski i kamienie z zaokrągleniem;
ciemna oliwka spokojniejsza, żywy akcent = ciepłe okienko. Model w „jednostkach ropuchy”, skala 2,9 jak w oryginale.
"""
import math

from swiat.bagno_potwory_candy.cukier import oszczedz, powieksz
from swiat.bagno_potwory_candy.rechotek import _plama
from swiat.las_potwory_candy.wspolne import BIEL, STRONY, TUSZ, kepa_mchu, lu, na_el, tarcza, z_oryginalu
from swiat.postacie import ropucha_z_chatka as O

PALETA = {"oliwka": "2FB865", "oliwka_jasna": "8FE66A", "plama": "167A55", "brzuch": "FFE58A", "brzuch_cien": "F7B93A",
          "oko": "FF9D0A", "teczowka": "FFC81F", "powieka": "1F9A5A", "paszcza": "A12454", "palce": "FFC23D", "deska": "FFE0A8",
          "deska_jasna": "FFF3D2", "deska_ciemna": "C9813F", "belka": "8E4A2E", "dach": "F2466A", "dach_cien": "C92A58",
          "mech": "A2EE3E", "mech_ciemny": "3DB544", "kamien": "C9BAF0", "kamien_ciemny": "9A86D0", "sadza": "3A2A48",
          "okno": "FFD22E", "dym": "F6EEFF", "dym_jasny": "FFFFFF", "sznur": "9A5A30", "biel": "FFF8EA", "brew": "FFF3D2", "roz": "FF6F9C"}


def zbuduj():
    p = z_oryginalu(O, "Ropucha z Chatką", PALETA)
    _tulow(p)
    _glowa(p)
    _paszcza(p)
    _lapy(p)
    _chata(p)
    for i in range(3):
        with p.na("Dym%d" % i):
            for j, (pos, r) in enumerate((((0.0, -0.3, 0.0), 0.44), ((0.08, -0.15, 0.05), 0.3), ((-0.08, -0.4, -0.06), 0.32), ((0.05, -0.55, -0.04), 0.34))):
                p.kula("Klab", pos, r, "dym" if j else "dym_jasny", segm=10)
    powieksz(p, ("Chata",), tuple(O.CHATA[i] + (1.0 if i == 1 else 0.0) for i in range(3)), 1.1)
    oszczedz(p, miekkie=2, kule=6, rury=5, gesto=("Deski", "Palec", "Dach", "Usta", "Sznur", "Falda", "Slup", "Brew", "Okno"))
    # `pg` (spłaszczenie bryły toczonej w Z) jest w bibliotece skalowane razem z modelem jak przesunięcie czubka
    # ostrosłupa — przy skali 2,9 bryły toczone wychodziły 2,9 raza za głębokie; tu skalę odejmujemy z góry
    for c in p.czesci:
        if c["k"] == "toczony" and c.get("pg"):
            c["pg"] = [v / p.skala for v in c["pg"]]
    return p


def _tulow(p):
    with p.model("Cialo"):
        with p.uklad(pos=(0, 1.0, -0.45), obrot=(-7, 0, 0)):
            p.miekki("Tulow", (0, 0.08, 0), (2.56, 1.36, 2.4), "oliwka", kw=0.42, segm=3)
            p.miekki("Zad", (0, -0.05, -1.12), (2.1, 0.98, 0.7), "oliwka", kw=0.3, segm=2)
            for zn in (1, -1):
                _plama(p, (zn * 1.27, 0.12, -0.7), 0.7, 0.4, (0, zn * 90, 0))
                _plama(p, (zn * 1.27, 0.27, 0.42), 0.4, 0.3, (0, zn * 90, 0))
                p.rura("Sznur", [(zn * 0.9, 0.78, -0.15), (zn * 1.26, 0.5, -0.15), (zn * 1.3, -0.3, -0.15)], 0.04, "sznur", segm=5)
            for x, y, z in ((1.05, 0.62, 0.7), (-1.08, 0.6, 0.5), (1.12, 0.5, -0.9), (-1.1, 0.55, -1.0), (0.75, 0.76, 0.85), (-0.7, 0.76, 0.9),
                            (1.27, -0.1, 0.0), (-1.27, -0.05, -0.3), (1.25, 0.3, -1.1), (-1.25, 0.35, 0.95), (0.2, 0.0, -1.43), (-0.35, -0.25, -1.43)):
                p.kula("Brodawka", (x, y, z), (0.2, 0.15, 0.2), "oliwka_jasna", segm=6)
        p.miekki("Brzuch", (0, 0.57, 0.05), (2.16, 0.6, 1.7), "brzuch", kw=0.3, segm=2)
        for zn in (1, -1):
            p.miekki("Gruczol", (zn * 0.75, 1.82, 0.32), (0.54, 0.28, 0.76), "plama", kw=0.2, segm=2)
            p.kula("Gruczol brodawka", (zn * 0.75, 1.97, 0.36), (0.18, 0.1, 0.18), "oliwka_jasna", segm=6)


def _glowa(p):
    with p.model("Glowa"):
        p.miekki("Leb", (0, 1.64, 1.07), (2.74, 0.78, 1.5), "oliwka", kw=0.4, segm=3)
        p.miekki("Leb gora", (0, 2.02, 1.0), (2.2, 0.28, 1.16), "oliwka", kw=0.3, segm=2)
        _plama(p, (0.3, 2.14, 1.25), 0.44, 0.34, (-90, 0, 0))
        for x, z in ((0.55, 1.5), (-0.7, 1.35), (0.95, 0.75), (-0.2, 0.62)):
            p.kula("Brodawka leb", (x, 2.14, z), (0.16, 0.1, 0.16), "oliwka_jasna", segm=6)
        p.rura("Usta", [(1.36, 1.22, 0.42), (1.38, 1.29, 1.0), (1.05, 1.29, 1.8), (0, 1.29, 1.84), (-1.05, 1.29, 1.8), (-1.38, 1.29, 1.0), (-1.36, 1.22, 0.42)],
               [0.03, 0.045, 0.05, 0.05, 0.05, 0.045, 0.03], TUSZ, segm=6)
        for s, zn in STRONY:
            p.kula("Nozdrze", (zn * 0.34, 1.86, 1.8), (0.14, 0.08, 0.07), TUSZ, segm=6)
            # pełne, żywe oczy z krzaczastymi brwiami (stara, ale bystra „babcia ropucha”)
            x = zn * 0.76
            p.toczony("Oko kopula", (x, 2.04, 0.95), [(0.4, 0.0), (0.42, 0.18), (0.36, 0.32)], "oliwka", segm=12)
            el = ((x, 2.46, 1.02), (0.68, 0.68, 0.66))
            p.el("Oko", el, "biel", "polysk", segm=14)
            pt, rot = na_el(el, zn * -8, 0, -0.03)
            with p.uklad(pos=pt, obrot=rot):
                tarcza(p, "Teczowka", (0, 0, -0.01), 0.5, 0.52, 0.07, "teczowka", "polysk", 12)
                tarcza(p, "Zrenica", (0, 0, 0.02), 0.32, 0.36, 0.08, TUSZ, "polysk", 10)
                p.kula("Blysk", (-0.09, 0.11, 0.11), (0.14, 0.14, 0.06), BIEL, "swiecacy", segm=6)
                p.kula("Blysk maly", (0.09, -0.1, 0.11), (0.07, 0.07, 0.04), BIEL, "swiecacy", segm=6)
            p.rura("Brew", [(x - zn * 0.3, 2.8, 1.18), (x, 2.89, 1.24), (x + zn * 0.34, 2.82, 1.1), (x + zn * 0.48, 2.68, 1.0)],
                   [0.07, 0.11, 0.09, 0.04], "brew", segm=6)
            p.kula("Rumieniec", (zn * 0.98, 1.5, 1.82), (0.44, 0.22, 0.1), "roz", segm=8)
        p.miekki("Podniebienie", (0, 1.29, 1.1), (2.4, 0.05, 1.25), "paszcza", kw=0.5, segm=2)


def _paszcza(p):
    with p.model("Szczeka"):
        p.miekki("Zuchwa", (0, 1.08, 1.1), (2.62, 0.4, 1.42), "oliwka", kw=0.4, segm=2)
        p.miekki("Gardlo", (0, 0.9, 1.0), (2.3, 0.14, 1.2), "brzuch", kw=0.4, segm=2)
        p.miekki("Wnetrze", (0, 1.26, 1.1), (2.4, 0.04, 1.25), "paszcza", kw=0.5, segm=2)
        p.rura("Falda", [(-1.05, 0.9, 1.5), (0, 0.84, 1.66), (1.05, 0.9, 1.5)], 0.08, "plama", segm=6)
        p.rura("Falda 2", [(-0.7, 0.94, 1.46), (0, 0.9, 1.56), (0.7, 0.94, 1.46)], 0.05, "brzuch_cien", segm=6)
    with p.model("Wole"):
        p.miekki("Wole", (0, 0.8, 0.95), (1.72, 0.46, 0.98), "brzuch", kw=0.15, segm=2)
        p.kula("Wole cien", (0, 0.72, 1.38), (1.2, 0.2, 0.12), "brzuch_cien", segm=8)


def _lapy(p):
    for s, zn in STRONY:
        with p.model("LapaP" + s):
            p.rura("Ramie", [lu((0.95, 1.05, 0.55), zn), lu((1.08, 0.6, 0.75), zn), lu(O.NADGARSTEK, zn)], [0.26, 0.22, 0.19], "oliwka", segm=8, gest=1)
            p.kula("Brodawka ramie", lu((1.26, 0.6, 0.8), zn), (0.12, 0.14, 0.14), "oliwka_jasna", segm=6)
        with p.model("DlonP" + s):
            p.miekki("Dlon", lu((1.2, 0.08, 1.0), zn), (0.62, 0.16, 0.56), "oliwka", kw=0.3, segm=2)
            for x, z in ((0.98, 1.34), (1.22, 1.4), (1.46, 1.32)):
                p.rura("Palec", [lu((x * 0.9 + 0.12, 0.07, 1.1), zn), lu((x, 0.06, z), zn)], 0.06, "palce", segm=5)
                p.kula("Poduszka", lu((x, 0.06, z + 0.04), zn), (0.16, 0.1, 0.16), "palce", segm=6)
        with p.model("Udo" + s):
            p.rura("Udo", [lu(O.BIODRO, zn), lu((1.25, 0.86, -0.45), zn), lu(O.KOLANO, zn)], [0.52, 0.5, 0.32], "oliwka", segm=10, gest=1)
            _plama(p, lu((1.7, 0.95, -0.55), zn), 0.36, 0.52, (0, zn * 80, 0))
        with p.model("Golen" + s):
            p.rura("Golen", [lu(O.KOLANO, zn), lu((1.52, 0.5, -0.4), zn), lu(O.PIETA, zn)], [0.28, 0.25, 0.21], "oliwka", segm=8, gest=1)
        with p.model("Stopa" + s):
            p.kula("Pieta", lu((1.55, 0.2, -1.0), zn), (0.44, 0.38, 0.42), "oliwka", segm=8)
            p.miekki("Stopa", lu((1.62, 0.07, -0.4), zn), (0.54, 0.14, 1.24), "oliwka", rot=(0, zn * 8, 0), kw=0.4, segm=2)
            for x, z in ((1.48, 0.45), (1.72, 0.52), (1.92, 0.4)):
                p.rura("Palec stopy", [lu((x * 0.6 + 0.66, 0.06, 0.0), zn), lu((x, 0.05, z), zn)], 0.055, "palce", segm=5)
                p.kula("Poduszka", lu((x, 0.05, z + 0.04), zn), (0.16, 0.1, 0.16), "palce", segm=6)


def _okno(p, pos, sz, wy, rot):
    with p.uklad(pos=pos, obrot=rot):
        p.miekki("Okno rama", (0, 0, 0), (sz, wy, 0.06), "belka", kw=0.85, segm=2)
        p.miekki("Okno szyba", (0, 0, 0.03), (sz - 0.1, wy - 0.1, 0.03), "okno", "swiecacy", kw=0.85, segm=2)
        p.rura("Okno krzyz", [(0, -wy / 2 + 0.05, 0.06), (0, wy / 2 - 0.05, 0.06)], 0.018, "belka", segm=4, gest=1)
        p.rura("Okno krzyz", [(-sz / 2 + 0.05, 0, 0.06), (sz / 2 - 0.05, 0, 0.06)], 0.018, "belka", segm=4, gest=1)


def _chata(p):
    K = O.KOMIN
    with p.model("Chata"), p.uklad(pos=O.CHATA, obrot=O.CHATA_OBROT):
        p.miekki("Podloga", (0, 0.0, 0), (1.8, 0.1, 1.6), "deska_ciemna", kw=0.85, segm=2)
        p.miekki("Sciany", (0, 0.52, 0), (1.45, 0.98, 1.25), "deska", kw=0.9, segm=2)
        for x in (-0.73, 0.73):
            for z in (-0.62, 0.62):
                p.rura("Slup", [(x, 0.02, z), (x + 0.01, 0.52, z), (x, 1.02, z)], 0.06, "belka", segm=6, gest=1)
        for y in (0.3, 0.62):
            for zn in (1, -1):
                p.rura("Deski", [(-0.68, y, zn * 0.632), (0.68, y + 0.01, zn * 0.632)], 0.014, "deska_ciemna", segm=4, gest=1)
                p.rura("Deski", [(zn * 0.732, y, -0.58), (zn * 0.732, y + 0.01, 0.58)], 0.014, "deska_ciemna", segm=4, gest=1)
        p.miekki("Deska jasna", (-0.3, 0.33, 0.64), (0.5, 0.2, 0.03), "deska_jasna", rot=(0, 0, 4), kw=0.85, segm=2)
        _okno(p, (0.32, 0.56, 0.655), 0.48, 0.44, (0, 0, 3))
        _okno(p, (0.75, 0.5, 0.18), 0.4, 0.36, (0, 90, 0))
        p.miekki("Parapet", (0.32, 0.32, 0.69), (0.54, 0.05, 0.1), "deska_jasna", kw=0.85, segm=2)
        p.miekki("Drzwi", (-0.74, 0.36, -0.1), (0.05, 0.66, 0.44), "deska_ciemna", kw=0.85, segm=2)
        p.kula("Klamka", (-0.77, 0.36, 0.05), (0.06, 0.06, 0.06), "kamien", "metal", segm=6)
        for zn in (1, -1):
            with p.uklad(pos=(0, 1.62, 0), obrot=(0, 0, -zn * 36)):
                # trzy rzędy zaokrąglonych dachówek od kalenicy w dół; lokalnie +X idzie w stronę okapu lewej połaci
                for k, (d, kol) in enumerate(((0.18, "dach"), (0.52, "dach_cien"), (0.88, "dach"))):
                    p.miekki("Dach", (zn * d, -0.02 + 0.035 * k, 0), (0.44, 0.14, 1.78), kol, kw=0.6, segm=2)
                p.rura("Dach okap", [(zn * 1.11, 0.05, -0.92), (zn * 1.11, 0.05, 0.92)], 0.07, "biel", segm=6, gest=1)
                for xx, zz in ((0.25, 0.45), (0.55, -0.2), (0.86, 0.35), (0.8, -0.6)):
                    p.kula("Groszek", (zn * xx, 0.12 + 0.02 * int(xx > 0.4), zz), (0.2, 0.06, 0.2), "biel", segm=8)
                for zz in (0.9, -0.9):
                    p.rura("Dach brzeg", [(zn * 0.02, 0.04, zz), (zn * 1.11, 0.04, zz)], 0.06, "biel", segm=6, gest=1)
        for z in (0.66,):
            with p.uklad(pos=(0, 1.2, z)):
                tarcza(p, "Okienko rama", (0, 0, 0), 0.34, 0.34, 0.05, "belka", "matowy", 12)
                tarcza(p, "Okienko", (0, 0, 0.03), 0.25, 0.25, 0.05, "okno", "swiecacy", 12)
        kepa_mchu(p, "Mech prog", (-0.62, 0.1, 0.68), (0.5, 0.16, 0.34), ciemny="mech_ciemny", jasny="mech", kepy=1)
        for i in range(5):
            a = i * 1.2566
            p.kula("Kwiatek", (-0.62 + 0.09 * math.cos(a), 0.24 + 0.09 * math.sin(a), 0.86), (0.13, 0.13, 0.06), "roz", segm=6)
        p.kula("Kwiatek srodek", (-0.62, 0.24, 0.89), (0.08, 0.08, 0.05), "okno", segm=6)
        for z in (0.62, -0.62):
            p.klin("Szczyt", (0.36, 1.2, z), (0.74, 0.5, 0.05), "deska", "matowy", rot=(0, -90, 0) if z > 0 else (0, 90, 0))
            p.klin("Szczyt", (-0.36, 1.2, z), (0.74, 0.5, 0.05), "deska", "matowy", rot=(0, 90, 0) if z > 0 else (0, -90, 0))
        p.rura("Kalenica", [(0, 1.64, -0.95), (0, 1.64, 0.95)], 0.1, "biel", segm=6, gest=1)
        for i, (dx, y, w) in enumerate(((0.0, 0.95, 0.56), (-0.02, 1.25, 0.54), (-0.04, 1.53, 0.52), (-0.07, 1.78, 0.52))):
            p.miekki("Komin", (K[0] + dx + 0.07, y, K[2]), (w, 0.32, w), "kamien" if i % 2 == 0 else "kamien_ciemny", rot=(0, 12 * i, 0), kw=0.7, segm=2)
        p.toczony("Komin wieniec", (K[0], 1.9, K[2]), [(0.3, 0.0), (0.33, 0.05), (0.3, 0.1), (0.2, 0.1)], "kamien_ciemny", segm=10)
        p.kula("Komin sadza", (K[0], 1.99, K[2]), (0.4, 0.06, 0.4), "sadza", segm=8)
        p.rura("Latarnia sznur", [(0.88, 0.95, 0.55), (0.88, 0.78, 0.55)], 0.012, "sznur", segm=4, gest=1)
        p.kula("Latarnia", (0.88, 0.7, 0.55), (0.14, 0.17, 0.14), "okno", "swiecacy", segm=8)
