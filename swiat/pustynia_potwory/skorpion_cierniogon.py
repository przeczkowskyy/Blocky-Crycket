# -*- coding: utf-8 -*-
"""THORNTAIL SCORPION (Skorpion Cierniogon) — zwykły potwór Pustyni, Zwiadowca, Cactus Canyon 57–63. SZKIC do akceptacji.

Sylwetka: pulchny, niski skorpion w przygaszonej zieleni kaktusa, ze szczypcami jak rękawice bokserskie w gardzie
i ogonem z kaktusowych kul. Kremowe kolce i brzuch; jedyny żywy akcent to różowy kwiat nad głową.

Kości: Root > Cialo > {Glowa, RamieL > DlonL > KciukL, (P), Ogon1 > Ogon2 > Ogon3 > Ogon4 > Kwiat, Noga1..3 + L/P}.
"""
import math

from swiat.pustynia_potwory.ksztalty import STRONY, TUSZ, Stwor, lu, luk_poprzek, na_el

ID, NAZWA, ROLA = "skorpion_cierniogon", "Thorntail Scorpion", "Scout · poison and stun"
PALETA = {"zielen": "6C8A48", "zielen_jasna": "8FAA5E", "zielen_ciemna": "42603A", "kwiat": "F23D7F", "kwiat_ciemny": "C4205F", "krem": "FFEFCB",
          "zolty": "FFC61E", "teczowka": "A8742A", "usta": "2E2A22"}
KULE = (((0, 1.85, -2.05), 1.55), ((0, 3.0, -2.75), 1.4), ((0, 4.25, -2.6), 1.25), ((0, 5.2, -1.75), 1.1))
KWIAT = (0, 5.35, -0.6)


def zbuduj():
    p = Stwor(ID, NAZWA, PALETA)
    p.kosc("Cialo", "Root", (0, 1.35, 0), dl=0.8)
    p.kosc("Glowa", "Cialo", (0, 1.6, 0.8), dl=0.6)
    rodzic = "Cialo"
    for i, (c, d) in enumerate(KULE):
        st = (0, 1.6, -1.5) if i == 0 else tuple((KULE[i - 1][0][j] + c[j]) / 2 for j in range(3))
        p.kosc("Ogon%d" % (i + 1), rodzic, st, dl=0.6)
        rodzic = "Ogon%d" % (i + 1)
    p.kosc("Kwiat", rodzic, (0, 5.4, -1.2), dl=0.4)
    for s, zn in STRONY:
        p.kosc("Ramie" + s, "Cialo", lu((1.1, 1.3, 1.1), zn), dl=0.5)
        p.kosc("Dlon" + s, "Ramie" + s, lu((2.65, 1.4, 1.9), zn), dl=0.5)
        p.kosc("Kciuk" + s, "Dlon" + s, lu((2.2, 1.5, 2.6), zn), dl=0.3)
        for i, z in enumerate((0.55, -0.3, -1.15)):
            p.kosc("Noga%d%s" % (i + 1, s), "Cialo", lu((1.1, 1.2, z), zn), dl=0.4)

    with p.model("Cialo"):
        p.el("Brzuch", ((0, 0.95, -0.3), (2.5, 1.2, 3.6)), "krem")
        for i, (z, sx, sy, sz, kol) in enumerate(((0.45, 3.1, 2.05, 1.9, "zielen"), (-0.55, 2.9, 1.9, 1.7, "zielen"), (-1.4, 2.3, 1.6, 1.6, "zielen"))):
            el = ((0, 1.45 - 0.03 * i, z), (sx, sy, sz))
            p.el("Segment %d" % i, el, kol, segm=18)
            p.rura("Pas %d" % i, luk_poprzek(el, -0.42, 8, 172, 9, 0.0), [0.1] + [0.2] * 7 + [0.1], "zielen_ciemna", segm=8, gest=1)
        for x, z in ((0, 0.35), (0.55, -0.1), (-0.55, -0.1), (0, -0.85), (0.4, -1.1)):
            el = ((0, 1.45, z), (3.0, 2.05, 1.9))
            p.kula("Kropka", (x, 1.45 + 1.0 * math.sqrt(1 - (x / 1.5) ** 2) - (0.14 if z < -0.5 else 0.02), z), (0.24, 0.16, 0.24), "krem", segm=6)
    with p.model("Glowa"):
        el = ((0, 1.95, 1.3), (2.8, 2.3, 2.1))
        p.el("Glowa", el, "zielen", segm=20)
        p.oczy(el, 26, 17, 0.52, "teczowka", brew="zielen_ciemna", brew_kat=20, brew_wys=0.95)
        pt, rot = na_el(el, 0, -22, 0.02)
        with p.uklad(pos=pt, obrot=rot):
            p.miekki("Usta", (0.05, 0, 0), (0.95, 0.34, 0.22), "usta", rot=(0, 0, 6), kw=0.2)
            for x in (-0.22, 0.28):
                p.toczony("Kiel", (x, 0.12, 0.1), [(0, -0.26), (0.07, -0.12), (0.1, 0.0), (0, 0.04)], "FFFFFF", segm=8)
        for zn in (1, -1):
            pt, rot = na_el(el, zn * 47, -10, -0.02)
            p.kula("Rumieniec", pt, (0.5, 0.32, 0.1), "zielen_jasna", rot=rot, segm=10)
    for s, zn in STRONY:
        with p.model("Ramie" + s):
            p.rura("Ramie", [lu((1.0, 1.25, 1.0), zn), lu((2.1, 1.0, 1.1), zn), lu((2.65, 1.35, 1.9), zn)], [0.34, 0.36, 0.4], "zielen_ciemna", segm=10)
        with p.model("Dlon" + s):
            p.toczony("Mankiet", lu((2.68, 1.4, 1.95), zn), [(0, -0.28), (0.5, -0.26), (0.6, 0.0), (0.5, 0.26), (0, 0.28)], "krem", rot=(80, zn * 8, 0), segm=14)
            p.miekki("Rekawica", lu((2.75, 1.5, 2.7), zn), (1.7, 1.65, 1.8), "zielen_jasna", "zwykly", rot=(-10, zn * 8, 0), kw=0.12, segm=5)
            p.rura("Rekawica szew", [lu(v, zn) for v in ((3.36, 1.8, 3.2), (3.05, 1.82, 3.46), (2.65, 1.8, 3.53), (2.25, 1.8, 3.35))], 0.06, "zielen_ciemna", segm=6)
        with p.model("Kciuk" + s):
            p.rura("Kciuk", [lu((2.2, 1.5, 2.6), zn), lu((1.85, 1.75, 3.0), zn), lu((1.95, 1.95, 3.4), zn)], [0.36, 0.4, 0.3], "zielen_jasna", "zwykly", segm=10)
        for i, (z, zk) in enumerate(((0.55, 1.0), (-0.3, -0.35), (-1.15, -1.75))):
            with p.model("Noga%d%s" % (i + 1, s)):
                p.rura("Noga", [lu((1.0, 1.2, z), zn), lu((1.95, 1.65, (z + zk) / 2), zn), lu((2.35, 0.12, zk), zn)], [0.24, 0.23, 0.13], "zielen_ciemna", segm=8)
                p.kula("Kolano", lu((1.95, 1.65, (z + zk) / 2), zn), (0.52, 0.52, 0.52), "zielen", segm=8)
    _ogon(p)
    p.zaczep_w("RootAttachment", "Cialo", (0, 0, 0))
    p.zaczep_w("GlowaAttachment", "Glowa", (0, 1.8, 1.6))
    p.zaczep_w("ZadloAttachment", "Kwiat", (0, 5.0, 0.1))
    for s, zn in STRONY:
        p.zaczep_w("Piesc%sAttachment" % s, "Dlon" + s, lu((2.8, 1.5, 3.6), zn))
    return p


def _ogon(p):
    for i, (c, d) in enumerate(KULE):
        r = d / 2
        kat = (-25, -8, 25, 62)[i]                                # żebra ustawione wzdłuż łuku ogona
        with p.model("Ogon%d" % (i + 1)):
            prof = [(0, -r)] + [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in (-62, -35, -10, 15, 40, 65)] + [(0, r)]
            p.toczony("Kula kaktusa", c, prof, "zielen" if i % 2 else "zielen_jasna", rot=(kat, 0, 0), segm=18, zebra=(9, 0.14))
            el = (c, (d, d, d))
            for az, w in ((90, 10), (-90, 10), (55, 40), (-55, 40), (125, 35), (-125, 35), (180, 5), (30, -15), (-30, -15)):
                pt, rot = na_el(el, az, w, 0.0)
                p.toczony("Kolec", pt, [(0.085, -0.04), (0.06, 0.1), (0, 0.24)], "krem", rot=(rot[0] + 90, rot[1], 0), segm=5)
    with p.model("Kwiat", obrot=(0, 0, 0)):
        with p.uklad(pos=KWIAT, obrot=(20, 0, 0)):
            for n, dl, sz, t, kol in ((8, 1.15, 0.72, 62, "kwiat_ciemny"), (6, 0.95, 0.6, 38, "kwiat")):
                for i in range(n):
                    a = 360.0 * i / n + (0 if n == 8 else 30)
                    with p.uklad(obrot=(0, 0, a)):
                        with p.uklad(pos=(0, 0.12, 0), obrot=(90 - t, 0, 0)):
                            p.kula("Platek", (0, dl * 0.5, 0), (sz, dl, 0.22), kol, segm=8)
            p.kula("Slupek", (0, 0, 0.22), (0.62, 0.62, 0.5), "zolty", segm=12)
            p.toczony("Zadlo", (0, 0, 0.4), [(0.17, 0), (0.12, 0.2), (0, 0.6)], "krem", "polysk", rot=(90, 0, 0), segm=8)
        p.kula("Kielich", (0, 5.42, -0.95), (0.75, 0.75, 0.75), "zielen_ciemna", segm=10)
