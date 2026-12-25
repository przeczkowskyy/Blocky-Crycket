# -*- coding: utf-8 -*-
"""BULGOTNIK, runda 4 — błotny szaman, cwany, nie wściekły. Kości, zaczepy i klipy z `swiat/postacie/bulgotnik.py` bez zmian.

Przygarbiony kopiec błota z grubymi zaciekami, bańka trującego gazu wysunięta w przód, duże oczy ze źrenicami,
krzywy psotny uśmiech, ognik (w swoim zaczepie) jak główne światło.
"""
from swiat.bagno_potwory_candy.groza import belka, blok, pylon, zab
from swiat.las_potwory_candy.wspolne import STRONY, z_oryginalu
from swiat.postacie import bulgotnik as O

PALETA = {"bloto": "C4622C", "bloto_ciemne": "904232", "bloto_jasne": "F29240", "cien": "1C0B14", "banka": "1AC6AA",
          "banka_ciemna": "10908A", "banka_jasna": "50ECB6", "slep": "EEFF2A", "slep_jasny": "FFFFD0", "ognik": "D9FF1F",
          "ognik_jasny": "FBFFC0", "zab": "E8E4A8", "drewno": "9A4A20", "drewno_ciemne": "703020", "mech": "4CBA34"}
KZ = 0.28                                        # o ile bańka jest wysunięta w przód (przygarbienie)


def zbuduj():
    p = z_oryginalu(O, "Bulgotnik", PALETA)
    _nogi(p)
    _kopiec(p)
    _banka(p)
    _rece(p)
    _kij(p)
    return p


def _nogi(p):
    for s, zn in STRONY:
        with p.model("Noga" + s):
            pylon(p, "Noga", (zn * 0.55, 0.45, 0.0), (0.56, 0.62, 0.58), (0.7, 0.7), "bloto_ciemne", f=0.05)
        with p.model("Stopa" + s):
            pylon(p, "Stopa", (zn * 0.58, 0.14, 0.14), (0.8, 0.28, 0.96), (0.6, 0.6), "bloto_ciemne", f=0.05)
            for x in (0.3, 0.6, 0.9):
                zab(p, "Pazur", (zn * x, 0.12, 0.52), 0.17, 0.4, "zab", rot=(92, zn * (x - 0.6) * 50, 0))


def _kopiec(p):
    with p.model("Cialo"):
        pylon(p, "Kopiec dol", (0, 0.98, -0.05), (2.44, 0.8, 2.2), (2.24, 1.98), "bloto_ciemne", f=0.14)
        pylon(p, "Kopiec", (0, 1.72, -0.12), (2.36, 0.78, 2.18), (1.82, 1.66), "bloto", rot=(0, 7, -3), f=0.14)
        pylon(p, "Kopiec gora", (0.02, 2.34, -0.36), (1.9, 0.56, 1.6), (1.36, 1.0), "bloto", rot=(0, -6, 3), f=0.12)
        # garb za głową i dwa ciężkie barki
        pylon(p, "Garb", (0.05, 2.9, -0.82), (1.7, 0.8, 0.9), (0.8, 0.4), "bloto_jasne", przes=(0.1, -0.1), f=0.1)
        for zn in (1, -1):
            pylon(p, "Bark", (zn * 0.8, 2.44, -0.26), (0.72, 0.66, 1.2), (0.4, 0.6), "bloto_jasne", rot=(0, zn * 10, -zn * 18), f=0.09)
        # grube, okrągłe zacieki błota
        for x, y, z, dl, g in ((-0.82, 2.14, 0.8, 0.44, 0.17), (0.86, 2.14, 0.8, 0.52, 0.18), (-0.6, 1.38, 0.94, 0.42, 0.18), (0.16, 1.38, 1.0, 0.58, 0.2),
                               (0.82, 1.38, 0.9, 0.34, 0.16), (-1.06, 1.38, -0.1, 0.46, 0.17), (1.14, 1.38, -0.2, 0.4, 0.17)):
            p.rura("Zaciek", [(x, y + 0.08, z - 0.06), (x, y - dl * 0.5, z), (x, y - dl, z)], [g * 0.75, g * 0.7, g], "bloto_jasne", segm=7, gest=1)
            p.kula("Zaciek kropla", (x, y - dl, z), g * 2.1, "bloto_jasne", segm=8)
        for x, y, z, r in ((0.5, 2.05, -1.12, 0.46), (-0.55, 1.55, -1.18, 0.56), (-0.2, 2.6, -1.05, 0.34)):
            p.kula("Babel", (x, y, z), r, "banka_jasna", "polysk", segm=8)


def _banka(p):
    with p.model("Glowa"):
        p.toczony("Kolnierz", (0, 2.46, KZ - 0.05), [(0.7, 0.0), (0.88, 0.14), (0.7, 0.3)], "bloto_ciemne", segm=10, sz=0.9)
        p.kula("Banka rdzen", (0, 3.3, KZ), (1.56, 1.5, 1.46), "banka", "polysk", segm=10, dokladnie=True)
        # większe oczy z widoczną źrenicą, brew luźniejsza (jedna uniesiona), krzywy psotny uśmiech
        for zn in (1, -1):
            with p.uklad(pos=(zn * 0.37, 3.36, KZ + 0.76), obrot=(0, zn * 20, zn * 6)):
                p.kula("Oczodol", (0, 0, -0.05), (0.62, 0.52, 0.18), "cien", segm=10)
                p.kula("Oko", (0, 0, 0.03), (0.48, 0.38, 0.14), "slep", "swiecacy", segm=10)
                p.kula("Zrenica", (-zn * 0.04, -0.02, 0.11), (0.15, 0.21, 0.07), "cien", segm=8)
                p.kula("Blysk", (-zn * 0.04 + 0.04, 0.05, 0.15), 0.06, "slep_jasny", "swiecacy", segm=6)
            blok(p, "Brew", (zn * 0.4, 3.66 + (0.06 if zn > 0 else 0.0), KZ + 0.73), (0.58, 0.15, 0.24), "banka_ciemna",
                 rot=(8, zn * 20, 13 if zn > 0 else -9), f=0.05)
        usta = [(-0.54, 2.98, KZ + 0.6), (-0.3, 2.86, KZ + 0.74), (0.0, 2.82, KZ + 0.77), (0.3, 2.88, KZ + 0.74), (0.6, 3.1, KZ + 0.56)]
        p.rura("Usta", usta, [0.04, 0.09, 0.1, 0.09, 0.04], "cien", segm=6, gest=1)
        for x, y, dl, dol in ((-0.24, 2.93, 0.15, True), (0.34, 2.96, 0.13, True), (0.06, 2.77, 0.12, False)):
            zab(p, "Zab", (x, y, KZ + 0.86), 0.15, dl, "zab", rot=(180 if dol else 0, 0, 0), gl=0.08)
    for s, zn in STRONY:
        with p.model("Banka" + s):
            p.kula("Plat", (zn * 0.45, 3.32, KZ - 0.3), (0.72, 1.14, 1.0), "banka", "polysk", segm=8)
    with p.model("BankaG"):
        p.kula("Plat G", (0, 3.82, KZ - 0.2), (1.06, 0.6, 0.98), "banka", "polysk", segm=8)


def _rece(p):
    for s, zn in STRONY:
        with p.model("Ramie" + s):
            belka(p, "Ramie", (zn * 0.98, 2.14, 0.04), (zn * 1.22, 1.32, 0.22), 0.34, 0.5, "bloto_ciemne", f=0.05)
            pylon(p, "Dlon", (zn * 1.24, 1.16, 0.26), (0.46, 0.44, 0.52), (0.58, 0.6), "bloto", f=0.06)
            for dx in (-0.16, 0.02, 0.19):
                zab(p, "Palec", (zn * 1.24 + dx, 1.0, 0.45), 0.14, 0.34, "zab", rot=(150, 0, 0))


def _kij(p):
    og = (-1.12, 3.52, 0.12)                                    # dokładnie w OgnikAttachment
    with p.model("Kij"):
        for a, b, g in (((-1.3, 0.1, 0.34), (-1.4, 1.35, 0.24), 0.17), ((-1.4, 1.35, 0.24), (-1.28, 2.3, 0.22), 0.2), ((-1.28, 2.3, 0.22), (-1.14, 3.16, 0.12), 0.18)):
            belka(p, "Kij", a, b, g, g * 0.95, "drewno", f=0.02)
        blok(p, "Sek", (-1.36, 1.84, 0.24), (0.34, 0.2, 0.3), "drewno_ciemne", rot=(0, 30, 14), f=0.03)
        zab(p, "Ciern", (-1.4, 2.6, 0.22), 0.14, 0.36, "drewno_ciemne", rot=(0, 0, 62))
        for dx, dz in ((0.3, 0.0), (-0.22, 0.2), (-0.14, -0.24)):
            belka(p, "Szpon", (og[0] + dx * 0.25, 3.1, og[2] + dz * 0.25), (og[0] + dx, 3.5, og[2] + dz), 0.14, 0.12, "drewno_ciemne", f=0.0)
            belka(p, "Szpon czubek", (og[0] + dx, 3.5, og[2] + dz), (og[0] + dx * 0.4, 3.92, og[2] + dz * 0.4), 0.12, 0.0, "drewno_ciemne", f=0.0)
        p.kula("Ognik", og, (0.52, 0.56, 0.52), "ognik", "swiecacy", segm=10, dokladnie=True)
        p.kula("Ognik jadro", (og[0], og[1] - 0.02, og[2] + 0.22), (0.26, 0.3, 0.14), "ognik_jasny", "swiecacy", segm=8)
        for dx, h, k in ((-0.14, 0.34, 24), (0.02, 0.56, -4), (0.16, 0.3, -30)):
            zab(p, "Plomyk", (og[0] + dx, og[1] + 0.18, og[2]), 0.2, h, "ognik", rot=(0, 0, k), mat="swiecacy")
