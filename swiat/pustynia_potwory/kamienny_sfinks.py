# -*- coding: utf-8 -*-
"""SANDSTONE SPHINX (Kamienny Sfinks) — rzadki potwór Pustyni, Wojownik / Mag, Sphinx Ruins 64. SZKIC do akceptacji.

Sylwetka: siedzący kot-posąg z miodowego piaskowca, nakrycie głowy w turkusowo-złote pasy, jarzące się kryształowe oczy,
naszyjnik z klejnotem, świecące pęknięcia, ogon owinięty wokół łap.

Kości: Root > Cialo > {Piers > {Glowa > Szczeka, LapaPL > DlonPL, (P)}, LapaTL > StopaTL, (P), Ogon1 > Ogon2}.
"""
import math

from swiat.pustynia_potwory.ksztalty import STRONY, TUSZ, Stwor, lu, luk_poprzek, na_el, petla_na

ID, NAZWA, ROLA = "kamienny_sfinks", "Sandstone Sphinx", "Rare · wakes up angry"
PALETA = {"miod": "DB8A26", "miod_jasny": "F5B451", "miod_ciemny": "A85F18", "turkus": "0FA79C", "zloto": "FFC328", "swiatlo": "2FF0DC",
          "klejnot": "F23D6E", "nos": "7A3A1E"}


def zbuduj():
    p = Stwor(ID, NAZWA, PALETA)
    p.kosc("Cialo", "Root", (0, 1.7, -0.9), dl=0.9)
    p.kosc("Piers", "Cialo", (0, 2.5, -0.1), dl=0.9)
    p.kosc("Glowa", "Piers", (0, 4.1, 0.45), dl=0.8)
    p.kosc("Szczeka", "Glowa", (0, 4.35, 1.5), dl=0.3)
    p.kosc("Ogon1", "Cialo", (0, 0.7, -2.1), dl=0.6)
    p.kosc("Ogon2", "Ogon1", (2.55, 0.45, -0.6), dl=0.6)
    for s, zn in STRONY:
        p.kosc("LapaP" + s, "Piers", lu((0.68, 2.6, 0.75), zn), dl=0.5)
        p.kosc("DlonP" + s, "LapaP" + s, lu((0.75, 0.55, 1.2), zn), dl=0.3)
        p.kosc("LapaT" + s, "Cialo", lu((1.2, 1.4, -0.9), zn), dl=0.5)
        p.kosc("StopaT" + s, "LapaT" + s, lu((1.55, 0.4, 0.2), zn), dl=0.3)

    with p.model("Cialo"):
        p.el("Zad", ((0, 1.65, -1.05), (3.0, 2.9, 2.7)), "miod", segm=18)
    with p.model("Piers"):
        tul = ((0, 2.75, -0.1), (2.6, 3.7, 2.5))
        p.el("Tulow", tul, "miod", segm=18, rot=(-14, 0, 0))
        pi = ((0, 2.75, 0.45), (2.0, 2.5, 1.7))
        p.el("Piers", pi, "miod_jasny", segm=16)
        ob = ((0, 3.55, 0.35), (2.75, 1.7, 2.6))                  # szeroki naszyjnik
        for y, r, kol in ((3.42, 1.42, "turkus"), (3.7, 1.28, "zloto"), (3.95, 1.1, "turkus")):
            p.rura("Naszyjnik", [(r * math.sin(2 * math.pi * i / 14), y - 0.16 * math.cos(2 * math.pi * i / 14), 0.32 + r * 0.93 * math.cos(2 * math.pi * i / 14))
                                 for i in range(14)], 0.2, kol, "zwykly", segm=6, gest=1, zamk=True)
        p.kula("Klejnot oprawa", (0, 3.0, 1.62), (0.82, 0.82, 0.34), "zloto", "zwykly", segm=12)
        p.kula("Klejnot", (0, 3.0, 1.72), (0.54, 0.54, 0.4), "klejnot", "polysk", segm=10)
        _pekniecie(p, [(-1.02, 3.0, 0.75), (-1.12, 2.6, 0.55), (-1.02, 2.3, 0.72), (-1.1, 1.95, 0.5)])
    for s, zn in STRONY:
        with p.model("LapaP" + s):
            p.rura("Lapa", [lu((0.7, 2.75, 0.55), zn), lu((0.74, 1.6, 1.0), zn), lu((0.76, 0.55, 1.2), zn)], [0.5, 0.48, 0.46], "miod", segm=12)
            p.toczony("Bransoleta", lu((0.755, 0.95, 1.14), zn), [(0.5, -0.2), (0.6, -0.12), (0.6, 0.12), (0.5, 0.2)], "turkus", "zwykly", segm=14)
        with p.model("DlonP" + s):
            _lapa(p, lu((0.78, 0.4, 1.55), zn), (1.2, 0.8, 1.6))
        with p.model("LapaT" + s):
            el = (lu((1.22, 1.35, -0.75), zn), (1.6, 2.5, 2.7))
            p.el("Udo", el, "miod", segm=16)
            if zn > 0:
                _pekniecie(p, [na_el(el, a, w, 0.0)[0] for a, w in ((62, 42), (72, 22), (58, 8), (70, -12))])
                _pekniecie(p, [na_el(el, a, w, 0.0)[0] for a, w in ((58, 8), (44, 0), (40, -14))])
        with p.model("StopaT" + s):
            _lapa(p, lu((1.62, 0.34, 0.25), zn), (1.0, 0.68, 1.55))
    _glowa(p)
    tor = [(0.2, 0.75, -2.2), (1.5, 0.5, -2.35), (2.45, 0.42, -1.6), (2.65, 0.4, -0.4)]
    with p.model("Ogon1"):
        p.rura("Ogon", tor, [0.36, 0.36, 0.35, 0.34], "miod", segm=10, gest=3)
    with p.model("Ogon2"):
        p.rura("Ogon koniec", [(2.65, 0.4, -0.45), (2.62, 0.42, 0.6), (2.2, 0.5, 1.6)], [0.34, 0.33, 0.32], "miod", segm=10, gest=4)
        p.rura("Ogon pas", [(2.5, 0.45, 1.05), (2.36, 0.47, 1.35)], 0.4, "turkus", "zwykly", segm=12, gest=1)
        p.kula("Ogon kita", (1.95, 0.56, 2.05), (0.95, 0.95, 1.2), "miod_ciemny", rot=(0, -35, 0), segm=12)
    p.zaczep_w("RootAttachment", "Cialo", (0, 0, 0))
    p.zaczep_w("GlowaAttachment", "Piers", (0, 3.0, 0.9))
    p.zaczep_w("OczyAttachment", "Glowa", (0, 5.1, 1.9))
    return p


def _lapa(p, c, s):
    p.miekki("Lapa dlon", c, s, "miod_jasny", kw=0.3)
    for dx in (-0.2, 0.2):
        p.rura("Palce", [(c[0] + dx * s[0], c[1] + 0.3 * s[1], c[2] + 0.36 * s[2]), (c[0] + dx * s[0], c[1] - 0.05, c[2] + 0.49 * s[2]),
                         (c[0] + dx * s[0], c[1] - 0.32 * s[1], c[2] + 0.46 * s[2])], 0.055, "miod_ciemny", segm=5, gest=1)


def _pekniecie(p, pts):
    p.rura("Pekniecie", pts, [0.04] + [0.085] * (len(pts) - 2) + [0.04], "swiatlo", "swiecacy", segm=5, gest=1)


def _glowa(p):
    el = ((0, 5.0, 0.75), (3.0, 2.45, 2.4))
    with p.model("Glowa"):
        p.el("Glowa", el, "miod", segm=20)
        # nakrycie głowy w pasy: kopuła i pasy od ucha do ucha, płaty po bokach
        kop = ((0, 5.2, 0.35), (3.5, 2.75, 2.75))
        p.el("Nakrycie", kop, "turkus", "zwykly", segm=20)
        for u in (0.52, 0.08, -0.36, -0.75):
            p.rura("Nakrycie pas", luk_poprzek(kop, u, 2, 178, 9, -0.03), 0.19, "zloto", "zwykly", segm=6, gest=2)
        p.rura("Opaska", [na_el(el, a, w, 0.06)[0] for a, w in ((-72, 18), (-50, 36), (-25, 46), (0, 49), (25, 46), (50, 36), (72, 18))], 0.2,
               "zloto", "zwykly", segm=8)
        for s, zn in STRONY:
            for i in range(6):
                y = 4.95 - 0.36 * i
                p.miekki("Plat nakrycia", lu((1.62 - 0.04 * i, y, 0.55 + 0.06 * i), zn), (0.86 - 0.02 * i, 0.52, 1.25 - 0.07 * i),
                         "turkus" if i % 2 else "zloto", "zwykly", rot=(0, 0, zn * -5), kw=0.18, segm=3)
            # kocie uszy
            with p.uklad(pos=lu((0.98, 6.2, 0.55), zn), obrot=(-6, 0, zn * -17)):
                p.toczony("Ucho", (0, 0, 0), [(0.62, -0.3), (0.56, 0.15), (0.36, 0.65), (0.14, 1.0), (0, 1.1)], "miod", segm=12, sz=0.6)
                p.toczony("Ucho srodek", (0, 0.02, 0.2), [(0.38, -0.1), (0.33, 0.2), (0.16, 0.6), (0, 0.8)], "klejnot", segm=10, sz=0.5)
            # kryształowe oczy
            pt, rot = na_el(el, zn * 27, 5, -0.06)
            with p.uklad(pos=pt, obrot=rot):
                p.kula("Oko oprawa", (0, 0, -0.02), (1.14, 1.2, 0.42), TUSZ, segm=14, dokladnie=True)
                p.kula("Oko", (0, -0.02, 0.1), (0.94, 1.0, 0.44), "swiatlo", "swiecacy", segm=14, dokladnie=True)
                p.kula("Oko zrenica", (zn * -0.06, 0, 0.24), (0.24, 0.72, 0.18), "0A5E66", "polysk", segm=10, dokladnie=True)
                p.kula("Oko blysk", (-0.2, 0.26, 0.27), (0.24, 0.26, 0.12), "FFFFFF", "swiecacy", segm=8)
                p.miekki("Powieka", (0, 0.5, 0.08), (1.35, 0.46, 0.5), "miod_ciemny", rot=(0, 0, zn * 14), kw=0.4)
                p.rura("Kreska oka", [(zn * 0.5, -0.3, 0.1), (zn * 0.8, -0.5, 0.02), (zn * 1.05, -0.45, -0.1)], [0.1, 0.09, 0.04], TUSZ, segm=6)
        for zn in (1, -1):
            p.kula("Pyszczek", (zn * 0.34, 4.56, 1.8), (0.86, 0.7, 0.72), "miod_jasny", segm=12)
        p.kula("Nos", (0, 4.78, 2.08), (0.46, 0.32, 0.3), "nos", "zwykly", segm=10)
        # ozdoba na czole: słońce
        p.kula("Slonce oprawa", (0, 6.02, 1.5), (0.86, 0.86, 0.36), "turkus", "zwykly", rot=(-28, 0, 0), segm=14)
        p.kula("Slonce", (0, 6.04, 1.58), (0.58, 0.58, 0.36), "klejnot", "polysk", rot=(-28, 0, 0), segm=12)
    with p.model("Szczeka"):
        p.kula("Broda", (0, 4.18, 1.62), (0.92, 0.6, 0.8), "miod_jasny", segm=12)
        p.rura("Brodka", [(0, 3.98, 1.5), (0, 3.62, 1.72), (0, 3.36, 1.78)], [0.17, 0.16, 0.2], "turkus", "zwykly", segm=10)
