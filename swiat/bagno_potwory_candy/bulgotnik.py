# -*- coding: utf-8 -*-
"""BULGOTNIK w stylu Candy (D-294) — SZKIC. Kości, zaczepy i klipy z `swiat/postacie/bulgotnik.py` bez zmian.

Ten sam mały błotny szaman: schodkowy kopiec z błota na krótkich nóżkach, głowa = bańka gazu z oczami, krzywy kij
ze świecącym ognikiem w szponie, bąble i dwie pałki trzciny na grzbiecie, naszyjnik z muszli. Zmiana: miękkie stopnie
z zaciekami, duże oczy na bańce, spokojniejsze błoto; jedyny żywy akcent to ognik.
"""
from swiat.bagno_potwory_candy.cukier import oczy_wieksze, powieksz, przesun
from swiat.las_potwory_candy.wspolne import BIEL, STRONY, TUSZ, kolec, lisc, na_el, oczy, tarcza, z_oryginalu
from swiat.postacie import bulgotnik as O

PALETA = {"bloto": "C07A46", "bloto_ciemne": "8F5532", "bloto_jasne": "F0AE68", "banka": "7CF5D6", "banka_ciemna": "35C9B8",
          "ognik": "C8FF2E", "mech": "86E03C", "trzcina": "F2C45A", "palka": "8A4526", "drewno": "B06A38",
          "drewno_ciemne": "7A4428", "muszla": "FFF3D6", "teczowka": "8A3FE0", "usta": "17806E", "lilia": "FF5FA8", "lilia_srodek": "FFD83A"}


def _cukier(p):
    """Runda 2: bańka-głowa i oczy wyraźnie większe (czytelne z daleka), ognik mocniejszy, różowa lilia na barku."""
    banka = ("Glowa", "BankaL", "BankaP", "BankaG")
    powieksz(p, banka, (0.0, 3.86, -0.06), 1.2)
    oczy_wieksze(p, "Glowa", 1.2)
    przesun(p, ("Glowa",), (0.0, 0.05, 0.03), ("Brew",))
    powieksz(p, ("Kij",), O.OGNIK, 1.18, ("Ognik", "Plomyk"))
    with p.model("Cialo"):
        for i in range(6):
            lisc(p, "Lilia platek", (0.92, 2.22, 0.55), 0.46, 0.26, (48, 0, i * 60), "lilia", gr=0.3, segm=6)
        p.kula("Lilia srodek", (0.92, 2.27, 0.68), (0.24, 0.24, 0.18), "lilia_srodek", segm=8)


def zbuduj():
    p = z_oryginalu(O, "Bulgotnik", PALETA)
    _nogi(p)
    _kopiec(p)
    _banka(p)
    _rece(p)
    _kij(p)
    _cukier(p)
    return p


def _nogi(p):
    for s, zn in STRONY:
        with p.model("Noga" + s):
            p.miekki("Noga", (zn * 0.5, 0.4, 0.0), (0.46, 0.6, 0.48), "bloto_ciemne", kw=0.3, segm=2)
        with p.model("Stopa" + s):
            p.miekki("Stopa", (zn * 0.52, 0.1, 0.12), (0.6, 0.2, 0.74), "bloto_ciemne", kw=0.45, segm=2)
            for x, ry in ((0.36, -15), (0.68, 18)):
                kolec(p, "Korzonek", (zn * x, 0.06, 0.4), 0.34, (90, zn * ry, 0), 0.13, "drewno", "matowy", segm=5, prosty=True)


STOPNIE = (((0, 0.95, -0.05), (2.4, 0.74, 2.05), "bloto"), ((0.05, 1.53, -0.08), (2.12, 0.66, 1.84), "bloto"),
           ((-0.04, 2.05, -0.1), (1.76, 0.56, 1.52), "bloto"), ((0.0, 2.42, -0.1), (1.3, 0.36, 1.16), "bloto_jasne"))


def _kopiec(p):
    with p.model("Cialo"):
        for i, (pos, sz, k) in enumerate(STOPNIE):
            p.miekki("Kopiec %d" % i, pos, sz, k, kw=0.42, segm=3)
        # zacieki: krople błota spływające z brzegów stopni
        for x, y, z, h in ((-0.55, 1.3, 0.95, 0.4), (0.25, 1.28, 0.95, 0.3), (0.7, 1.84, 0.81, 0.34), (-0.3, 1.82, 0.82, 0.28)):
            p.rura("Zaciek", [(x, y, z - 0.03), (x + 0.02, y - h * 0.6, z), (x, y - h, z - 0.01)], [0.06, 0.055, 0.085], "bloto_jasne", segm=6, gest=1)
        for pos, sz in (((1.08, 1.0, 0.5), (0.56, 0.5, 0.56)), ((-1.12, 1.05, -0.4), (0.5, 0.54, 0.64)), ((0.88, 1.62, -0.6), (0.5, 0.44, 0.5)),
                        ((-0.92, 1.52, 0.45), (0.44, 0.44, 0.44)), ((0.6, 2.12, 0.45), (0.42, 0.34, 0.42))):
            p.miekki("Gruda", pos, sz, "bloto_ciemne", kw=0.2, segm=2)
        # naszyjnik z muszli ślimaków (kremowe spiralki na brzuchu)
        for x, y in ((-0.62, 1.74), (-0.31, 1.64), (0.0, 1.6), (0.31, 1.64), (0.62, 1.74)):
            with p.uklad(pos=(x, y, 0.88 - abs(x) * 0.08)):
                tarcza(p, "Muszla", (0, 0, 0), 0.24, 0.24, 0.1, "muszla", "polysk", 10)
                tarcza(p, "Muszla zwoj", (0.02, 0.02, 0.06), 0.1, 0.1, 0.05, "drewno", "matowy", 8)
        p.rura("Sznurek", [(-0.75, 1.82, 0.78), (-0.31, 1.66, 0.9), (0.0, 1.62, 0.92), (0.31, 1.66, 0.9), (0.75, 1.82, 0.78)], 0.025, "trzcina", segm=5)
        for pos, sz in (((-0.55, 1.88, 0.2), (0.7, 0.16, 0.6)), ((0.6, 2.38, -0.3), (0.52, 0.14, 0.56)), ((0.7, 1.3, -0.52), (0.7, 0.16, 0.66))):
            p.miekki("Mech", pos, sz, "mech", kw=0.25, segm=2)
        # bąble gazu na grzbiecie (do połowy w błocie)
        for pos, r in (((0.4, 2.0, -0.8), 0.44), ((-0.5, 1.62, -0.94), 0.52), ((0.1, 2.45, -0.62), 0.36), ((-0.25, 1.15, -1.02), 0.4), ((0.75, 1.42, -0.95), 0.36)):
            p.kula("Babel", pos, r, "banka", "polysk", segm=10)
            p.kula("Babel blysk", (pos[0] - r * 0.18, pos[1] + r * 0.26, pos[2] - r * 0.3), (r * 0.26, r * 0.18, r * 0.1), BIEL, "swiecacy", segm=6)
        # dwie pałki trzciny wbite w grzbiet
        for x, rz, rx, h in ((-0.45, 14, 22, 1.3), (-0.15, -6, 30, 1.05)):
            with p.uklad(pos=(x, 2.0, -0.55), obrot=(-rx, 0, rz)):
                p.rura("Trzcina", [(0, 0, 0), (0.02, h * 0.5, 0), (0, h - 0.2, 0)], 0.045, "trzcina", segm=5)
                p.toczony("Palka", (0, h - 0.3, 0), [(0.06, 0), (0.1, 0.06), (0.1, 0.3), (0.05, 0.38)], "palka", segm=8)
                lisc(p, "Lisc trzciny", (0, h * 0.35, 0), 0.5, 0.12, (0, 0, -30), "mech", gr=0.3, segm=5)


BANKA = (O.RDZEN, (1.5, 1.5, 1.5))


def _banka(p):
    with p.model("Glowa"):
        p.toczony("Kolnierz", (0, 2.52, -0.02), [(0.56, 0.0), (0.7, 0.08), (0.68, 0.2), (0.5, 0.26)], "bloto_ciemne", segm=14, sz=0.9)
        p.el("Banka rdzen", BANKA, "banka", "polysk", segm=16)
        oczy(p, BANKA, 22, 6, 0.22, "teczowka", spojrz=0.05)
        for s, zn in STRONY:
            pt, rot = na_el(BANKA, zn * 22, 30, 0.02)
            p.miekki("Brew", pt, (0.38, 0.1, 0.12), "banka_ciemna", rot=(rot[0], rot[1], zn * -10), kw=0.4, segm=2)
        p.rura("Usmiech", [na_el(BANKA, a, v, 0.01)[0] for a, v in ((-20, -20), (-6, -26), (10, -25), (22, -16))], [0.035, 0.05, 0.05, 0.03], "usta", segm=6)
        pt, rot = na_el(BANKA, -30, 42, 0.0)
        p.kula("Odblask", pt, (0.34, 0.14, 0.05), BIEL, "swiecacy", rot=(rot[0], rot[1], 25), segm=8)
    for s, zn in STRONY:
        with p.model("Banka" + s):
            p.kula("Plat", (zn * 0.5, 3.35, -0.06), (0.8, 1.2, 1.12), "banka", "polysk", segm=12)
            p.kula("Wir", (zn * 0.86, 3.3, -0.06), (0.08, 0.36, 0.5), "banka_ciemna", "matowy", segm=8)
    with p.model("BankaG"):
        p.kula("Plat G", (0, 3.86, -0.06), (1.1, 0.64, 1.04), "banka", "polysk", segm=12)
        p.kula("Babelek", (-0.32, 4.1, -0.15), 0.24, "banka_ciemna", "polysk", segm=8)


def _rece(p):
    for s, zn in STRONY:
        with p.model("Ramie" + s):
            p.rura("Ramie", [(zn * 0.86, 2.1, 0.04), (zn * 1.08, 1.7, 0.12), (zn * 1.2, 1.32, 0.2)], [0.19, 0.17, 0.16], "bloto_ciemne", segm=8, gest=1)
            p.miekki("Dlon", (zn * 1.22, 1.16, 0.22), (0.42, 0.38, 0.42), "bloto_ciemne", kw=0.2, segm=2)
            kolec(p, "Palec", (zn * 1.12, 1.06, 0.38), 0.22, (150, 0, 0), 0.11, "drewno", "matowy", segm=5, prosty=True)


def _kij(p):
    og = O.OGNIK
    with p.model("Kij"):
        p.rura("Kij", [(-1.25, 0.12, 0.3), (-1.2, 1.3, 0.22), (-1.29, 2.4, 0.2), (-1.12, 3.2, 0.12)], [0.09, 0.1, 0.1, 0.09], "drewno", segm=8)
        p.kula("Sek", (-1.27, 1.85, 0.21), (0.27, 0.12, 0.27), "drewno_ciemne", segm=8)
        p.toczony("Owijka", (-1.21, 1.35, 0.22), [(0.12, 0), (0.135, 0.07), (0.12, 0.15)], "mech", segm=8)
        for dx, dz in ((0.26, 0.0), (-0.16, 0.2), (-0.14, -0.2)):
            p.rura("Szpon", [(og[0] + dx * 0.3, 3.16, og[2] + dz * 0.3), (og[0] + dx, 3.5, og[2] + dz), (og[0] + dx * 0.55, 3.84, og[2] + dz * 0.55)],
                   [0.05, 0.045, 0.025], "drewno_ciemne", segm=5)
        p.kula("Ognik", og, (0.46, 0.46, 0.46), "ognik", "swiecacy", segm=12, dokladnie=True)
        p.kula("Ognik blysk", (og[0] - 0.08, og[1] + 0.1, og[2] + 0.18), (0.12, 0.12, 0.06), BIEL, "swiecacy", segm=6)
        kolec(p, "Plomyk", (og[0] + 0.03, og[1] + 0.18, og[2]), 0.34, (0, 0, 12), 0.18, "ognik", "swiecacy", segm=6)
