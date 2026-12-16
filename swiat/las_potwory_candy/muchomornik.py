# -*- coding: utf-8 -*-
"""SHROOMLING (Muchomornik) w stylu Candy — SZKIC. Kości, zaczepy i klipy z `swiat/postacie/muchomornik.py`.

Ten sam złośliwy szaman: ogromny przekrzywiony kapelusz w kropki, broda z mchu, biała falbana, chodaki i krzywa laska
ze świecącą bulwą; zmiana: pulchna kopuła zamiast ośmiokąta, duże oczy z brwiami, miękkie łapki.
"""
import math

from swiat.las_potwory_candy.wspolne import BIEL, STRONY, TUSZ, kolec, lisc, na_el, oczy, tarcza, z_oryginalu
from swiat.postacie import muchomornik as O

PALETA = {"kapelusz": "F0302E", "kapelusz_cien": "B01A2A", "kropka": "FFF8E6", "trzon": "FFE3B0", "powieka": "F0C48C", "blaszki": "F7C99A",
          "nos": "F59A7A", "rumieniec": "FF8A7A", "mech": "6FD13A", "mech_ciemny": "2E9440", "drewno": "A8642A", "drewno_ciemne": "6E3A1C",
          "zarodnik": "7CFF3C", "teczowka": "3FAE2E", "zoladz": "F2A52B"}


def zbuduj():
    p = z_oryginalu(O, "Shroomling", PALETA)
    _cialo(p)
    _glowa(p)
    _kapelusz(p)
    _rece(p)
    _laska(p)
    for nazwa, lista in (("Zarodnik", O.ZARODNIKI), ("ZarodekL", O.ZARODKI_L)):
        for i, (_, r) in enumerate(lista):
            with p.na("%s%d" % (nazwa, i)):
                p.kula("Zarodnik", (0, 0, 0), r * (1.15 if nazwa == "Zarodnik" else 1.9), "zarodnik", "swiecacy", segm=6)
    return p


def _cialo(p):
    for s, zn in STRONY:
        x = zn * O.X_NOGI
        with p.model("Noga" + s):
            p.kula("Noga", (x, 0.38, 0), (0.42, 0.46, 0.42), "trzon", segm=8)
        with p.model("Stopa" + s):
            p.miekki("Chodak", (x, 0.15, 0.1), (0.52, 0.32, 0.74), "drewno_ciemne", "zwykly", kw=0.3, segm=2)
            p.kula("Chodak czubek", (x, 0.24, 0.44), (0.26, 0.24, 0.26), "drewno_ciemne", "zwykly", segm=8)
            p.kula("Chodak obszycie", (x, 0.27, -0.02), (0.46, 0.13, 0.46), "drewno", segm=8)
    with p.model("Biodra"):
        p.toczony("Spodenki", (0, 0, 0), [(0.34, 0.4), (0.53, 0.49), (0.59, 0.68), (0.56, 0.86)], "drewno", segm=12, sz=0.9)
    with p.model("Tulow"):
        p.toczony("Brzuch", (0, 0, 0.02), [(0.53, 0.8), (0.6, 0.98), (0.6, 1.16), (0.55, 1.36), (0.42, 1.52)], "trzon", segm=14, sz=0.88)
        p.toczony("Pas", (0, 0.86, 0.02), [(0.55, -0.08), (0.63, -0.05), (0.63, 0.05), (0.55, 0.08)], "mech_ciemny", segm=14, sz=0.9)
        p.kula("Zoladz", (0.26, 0.82, 0.6), (0.24, 0.28, 0.18), "zoladz", "zwykly", segm=8)
        p.kula("Zoladz czapka", (0.26, 0.94, 0.6), (0.28, 0.14, 0.22), "drewno_ciemne", segm=8)
        # falbana pod szyją jak u prawdziwego muchomora
        p.toczony("Falbana", (0, 1.42, 0), [(0.46, 0.12), (0.6, 0.08), (0.75, -0.12), (0.7, -0.16), (0.46, -0.02)], "kropka", segm=20, zebra=(10, 0.1), sz=0.88)


GL = ((0, 1.98, 0.02), (1.42, 1.2, 1.3))


def _glowa(p):
    with p.model("Glowa"):
        p.el("Glowa", GL, "trzon", segm=12)
        oczy(p, GL, 25, 3, 0.27, "teczowka", spojrz=-0.02)
        for s, zn in STRONY:
            pt, rot = na_el(GL, zn * 23, 33, 0.06)
            p.miekki("Brew", (pt[0], pt[1] + (0.02 if zn > 0 else -0.03), pt[2] + 0.08), (0.62, 0.2, 0.26), "mech_ciemny", rot=(0, zn * 14, zn * (14 if zn > 0 else 24)), kw=0.4, segm=2)
            pt, rot = na_el(GL, zn * 46, -20, -0.02)
            p.kula("Rumieniec", pt, (0.26, 0.18, 0.08), "rumieniec", rot=rot, segm=8)
            p.miekki("Bokobrod", (zn * 0.61, 1.74, 0.16), (0.2, 0.44, 0.44), "mech_ciemny", kw=0.2, segm=2)
        p.kula("Nos", (0.02, 1.83, 0.76), (0.36, 0.3, 0.34), "nos", "zwykly", segm=10)
        p.kula("Nos blysk", (-0.06, 1.91, 0.92), (0.12, 0.08, 0.05), BIEL, "swiecacy", segm=6)
        p.rura("Usmieszek", [na_el(GL, a, v, 0.02)[0] for a, v in ((-22, -33), (-4, -32), (15, -27), (27, -17))], [0.045, 0.06, 0.06, 0.04], TUSZ, segm=6)
        kolec(p, "Zab", (-0.13, 1.67, 0.64), 0.15, (170, 0, 0), 0.13, BIEL, "polysk", 5, True)
        p.miekki("Czubek mech", (0.03, 2.52, 0.1), (1.06, 0.4, 1.0), "mech", kw=0.3, segm=2)
        for zn in (1, -1):                                     # grzywka z mchu zasłania powieki schowane na czole
            p.miekki("Grzywka", (zn * 0.3, 2.42, 0.66), (0.66, 0.4, 0.34), "mech", rot=(-14, zn * 18, -zn * 8), kw=0.3, segm=2)
    with p.model("Broda"):
        p.miekki("Broda", (0, 1.4, 0.64), (0.82, 0.48, 0.34), "mech", kw=0.2)
        for zn in (1, -1):
            p.kula("Was", (zn * 0.27, 1.58, 0.68), (0.56, 0.2, 0.26), "mech", rot=(0, 0, zn * 14), segm=8)
        for x, dl, sz, k in ((-0.23, 0.46, 0.3, "mech_ciemny"), (0.02, 0.66, 0.36, "mech"), (0.25, 0.42, 0.28, "mech_ciemny")):
            kolec(p, "Kosmyk", (x, 1.32, 0.68), dl, (180, 0, 0), sz, k, "matowy")
    # powieki: połówka powieki chowa się pod kapeluszem, klip ściąga ją na oko (0, −0,4, 0,11)
    with p.model("Powieki"):
        for s, zn in STRONY:
            pt, rot = na_el(GL, zn * 25, 4, -0.0265)
            p.kula("Powieka", (pt[0], pt[1] + 0.46, pt[2] - 0.035), (0.62, 0.71, 0.27), "powieka", rot=rot, segm=10, dokladnie=True)


def _kapelusz(p):
    a, b, h, y0 = 1.475, 1.325, 0.95, 0.17                    # promienie ronda, wysokość i początek kopuły
    sz = b / a
    with p.model("Kapelusz"), p.uklad(pos=O.KAP, obrot=O.KAP_POCHYL):
        p.toczony("Blaszki", (0, 0, 0), [(0.3, 0.06), (1.28, -0.02), (1.34, 0.06)], "blaszki", segm=16, zebra=(8, 0.06), sz=sz)
        p.toczony("Rondo", (0, 0, 0), [(1.2, 0.0), (1.4, -0.06), (1.5, 0.06), (1.47, 0.18)], "kapelusz_cien", segm=18, sz=sz)
        prof = [(a * math.cos(math.radians(t)), y0 + h * math.sin(math.radians(t))) for t in (0, 18, 36, 54, 72)] + [(0, y0 + h)]
        p._dodaj("toczony", "Kopula", (0, y0 + h / 2, 0), (2 * a, h, 2 * b), "kapelusz", "zwykly", (0, 0, 0), 0.0, seg=18, pg=lambda q: [1.0, sz],
                 pkt=[[r, y - y0 - h / 2] for r, y in prof])
        el = ((0, y0, 0), (2 * a, 2 * h, 2 * b))
        for az, w, d in ((0, 24, 0.62), (48, 16, 0.42), (92, 28, 0.58), (138, 18, 0.46), (182, 26, 0.6), (226, 16, 0.42), (268, 27, 0.56), (312, 17, 0.46),
                         (28, 55, 0.5), (118, 56, 0.46), (205, 58, 0.48), (292, 55, 0.48), (0, 86, 0.56)):
            pt, rot = na_el(el, az, w, -0.01)
            with p.uklad(pos=pt, obrot=rot):
                tarcza(p, "Kropka", (0, 0, -0.05), d, d * 0.94, 0.12, "kropka", "matowy", 10)
        pt, rot = na_el(el, -32, 40, 0.0)
        p.kula("Polysk", pt, (0.34, 0.14, 0.05), BIEL, "swiecacy", rot=(rot[0], rot[1], 20), segm=8)


def _rece(p):
    for s, zn in STRONY:
        with p.model("Ramie" + s):
            p.rura("Ramie", [(zn * 0.58, 1.38, 0), (zn * 0.74, 1.24, 0), (zn * 0.79, 1.0, 0)], [0.17, 0.2, 0.18], "trzon", segm=8, gest=1)
        with p.model("Dlon" + s):
            p.kula("Mankiet", (zn * 0.8, 0.99, 0.02), (0.5, 0.24, 0.5), "mech_ciemny", segm=10)
            p.miekki("Dlon", (zn * 0.82, 0.78, 0.04), (0.44, 0.46, 0.5), "trzon", kw=0.2)
            p.kula("Kciuk", (zn * 0.68, 0.86, 0.27), (0.2, 0.26, 0.2), "trzon", segm=6)


def _laska(p):
    with p.na("Laska"):
        p.rura("Laska", [(0.03, -0.68, 0), (0.0, -0.4, 0), (0.05, 0.1, 0), (-0.02, 0.55, 0.02), (0.03, 0.95, 0), (-0.13, 1.2, 0), (-0.36, 1.2, 0), (-0.42, 1.06, 0)],
               [0.09, 0.085, 0.095, 0.095, 0.095, 0.095, 0.085, 0.06], "drewno", segm=8)
        for y, x in ((-0.12, 0.03), (0.5, -0.01)):
            p.kula("Sek", (x, y, 0), (0.27, 0.15, 0.27), "drewno_ciemne", segm=8)
        lisc(p, "Listek", (0.04, 0.42, 0.06), 0.36, 0.24, (62, 20, 0), "mech")
        p.kula("Bulwa", O.BULWA, (0.4, 0.42, 0.4), "zarodnik", "swiecacy", segm=12, dokladnie=True)
        p.kula("Bulwa blysk", (O.BULWA[0] - 0.07, O.BULWA[1] + 0.08, 0.16), (0.1, 0.12, 0.06), BIEL, "swiecacy", segm=6)
        for rx, rz in ((0, 42), (0, -42), (42, 0)):
            with p.uklad(pos=(0.02, -0.6, 0), obrot=(rx, 0, rz)):
                kolec(p, "Korzonek", (0, 0.02, 0), 0.2, (180, 0, 0), 0.14, "drewno_ciemne", "matowy", segm=5, prosty=True)
