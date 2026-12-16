# -*- coding: utf-8 -*-
"""THORN WOLF (Cierniowy Wilk) w stylu Candy — SZKIC. Kości, zaczepy i klipy z `swiat/postacie/cierniowy_wilk.py`.

Ten sam wilk z łbem nisko: głęboka pierś, wcięta talia, kolce jeżyny na grzbiecie, świecące bursztynowe oczy i ogon jak
zarośla; zmiana: okrągła pierś i czaszka, puszysta grzywa, grube kremowe kolce, żywszy granat futra.
"""
import math

from swiat.las_potwory_candy.wspolne import BIEL, STRONY, TUSZ, kolec, lisc, lu, na_el, slepia, w, z_oryginalu
from swiat.postacie import cierniowy_wilk as O

PALETA = {"futro": "4C5684", "futro_ciemne": "2A2E55", "futro_jasne": "B4C0E2", "pnacze": "5FC23A", "pnacze_ciemne": "238A45", "kolec": "FFE9B0",
          "kosc": "FFFBEA", "gardlo": "8E1F44", "jezyk": "FF6F8E", "bursztyn": "FF7A08", "bursztyn_jasny": "FFB52E", "jezyna": "C22C74"}
KL = ((0, 2.42, 0.82), (1.5, 1.42, 1.85))                      # klatka
ZD = ((0, 2.45, -1.2), (1.3, 1.12, 1.25))                      # zad
CZ = ((0, 3.28, 2.2), (1.62, 1.34, 1.4))                       # czaszka


def zbuduj():
    p = z_oryginalu(O, "Thorn Wolf", PALETA)
    _tulow(p)
    _glowa(p)
    _lapy(p)
    _ogon(p)
    return p


def _ped(p, el, u, f0, f1, r=0.07, ile=7, fala=0.12):
    """Pęd jeżyny w poprzek bryły: od lewego boku przez grzbiet do prawego, lekko wężykiem."""
    (cx, cy, cz), (sx, sy, sz) = el
    pk = []
    for i in range(ile):
        f = math.radians(f0 + (f1 - f0) * i / (ile - 1.0))
        v = u + fala * math.sin(i * 1.9)
        q = math.sqrt(1 - v * v)
        pk.append((cx + q * math.cos(f) * sx / 2, cy + q * math.sin(f) * sy / 2, cz + v * sz / 2))
    p.rura("Ped", pk, r, "pnacze", segm=5, gest=1)


def _tulow(p):
    with p.model("Klatka"):
        p.el("Klatka", KL, "futro", segm=14)
        p.miekki("Krawat", (0, 2.1, 1.5), (0.95, 1.05, 0.6), "futro_jasne", kw=0.1, rot=(-14, 0, 0), segm=2)
        for x, dl in ((-0.27, 0.46), (0.0, 0.62), (0.27, 0.46)):
            kolec(p, "Kryza", (x, 1.9, 1.5), dl, (172, 0, -x * 40), 0.4, "futro_jasne", "matowy")
        # kolce jeżyny wzdłuż grzbietu i po bokach (grube, kremowe)
        for z, dl in ((1.0, 0.5), (0.45, 0.62), (-0.02, 0.5)):
            pt, _ = na_el(KL, 0 if z > KL[0][2] else 180, 90 - abs(z - KL[0][2]) * 62, -0.06)
            kolec(p, "Kolec grzbiet", pt, dl, (-34, 0, 0), 0.32, "kolec")
        for s, zn in STRONY:
            for az, v, dl in ((118, 46, 0.4), (96, 12, 0.34)):
                pt, rot = na_el(KL, zn * az, v, -0.05)
                with p.uklad(pos=pt, obrot=rot):
                    kolec(p, "Kolec bok", (0, 0, 0), dl, (66, 0, 0), 0.24, "kolec")
            pt, rot = na_el(KL, zn * 72, 8, 0.0)
            with p.uklad(pos=pt, obrot=rot):
                lisc(p, "Lisc", (0, 0, 0), 0.42, 0.3, (30, 0, zn * 50), "pnacze_ciemne")
        _ped(p, KL, 0.22, 2, 178)
    with p.model("Zad"):
        p.rura("Talia", [(0, 2.48, 0.0), (0, 2.5, -0.45), (0, 2.46, -1.0)], [0.5, 0.43, 0.5], "futro", segm=8, gest=1)
        p.el("Zad", ZD, "futro", segm=12)
        p.kula("Talia spod", (0, 2.18, -0.35), (0.56, 0.36, 0.95), "futro_jasne", segm=8)
        for z, y, dl in ((-0.42, 2.88, 0.48), (-0.92, 2.96, 0.58), (-1.4, 2.93, 0.44)):
            kolec(p, "Kolec zad", (0, y, z), dl, (-40, 0, 0), 0.3, "kolec")
        for s, zn in STRONY:
            pt, rot = na_el(ZD, zn * 100, 30, -0.05)
            with p.uklad(pos=pt, obrot=rot):
                kolec(p, "Kolec biodro", (0, 0, 0), 0.34, (66, 0, 0), 0.22, "kolec")
        _ped(p, ZD, 0.1, 8, 172)


def _glowa(p):
    with p.model("Glowa"):
        p.rura("Szyja", [(0, 2.62, 1.15), (0, 2.95, 1.6), (0, 3.15, 2.0)], [0.6, 0.56, 0.5], "futro", segm=10, gest=1)
        p.el("Czaszka", CZ, "futro", segm=14)
        p.toczony("Kufa", (0, 3.02, 2.65), [(0.46, 0), (0.44, 0.45), (0.36, 0.85), (0.22, 1.06), (0, 1.12)], "futro", rot=(90, 0, 0), segm=12, sz=0.74)
        for s, zn in STRONY:
            p.kula("Kufa policzek", (zn * 0.2, 2.93, 3.35), (0.44, 0.36, 0.72), "futro_jasne", segm=10)
            kolec(p, "Kiel gorny", (zn * 0.27, 2.86, 3.5), 0.34, (180, 0, 0), 0.17, "kosc", "polysk")
            pt, rot = na_el(CZ, zn * 27, 11, -0.07)
            slepia(p, pt, rot, 0.5, 0.42, zn, "bursztyn", "2A0E1C", jasny="bursztyn_jasny", s=s, zr=(0.24, 0.72), obrot=zn * 12)
            pt, rot = na_el(CZ, zn * 25, 35, 0.03)
            p.miekki("Brew", (pt[0], pt[1] - 0.03, pt[2] + 0.06), (0.72, 0.26, 0.38), "futro_ciemne", rot=(8, zn * 16, zn * 24), kw=0.4, segm=2)
            for y, z, dl, kat in ((3.02, 2.05, 0.62, 112), (2.74, 1.95, 0.5, 128), (3.3, 1.9, 0.5, 96)):
                kolec(p, "Bokobrod", (zn * 0.58, y, z), dl, (-18, 0, -zn * kat), 0.42, "futro", "matowy")
        p.kula("Nos", (0, 3.22, 3.68), (0.42, 0.3, 0.3), TUSZ, "polysk", segm=10)
        p.kula("Nos blysk", (-0.07, 3.31, 3.79), (0.13, 0.07, 0.06), BIEL, "swiecacy", segm=6)
        p.kula("Podniebienie", (0, 2.83, 3.15), (0.56, 0.12, 0.95), "gardlo", segm=8)
        # grzywa: pulchne kosmyki do tyłu
        for x, y, z, dl, rz in ((0, 3.86, 1.95, 0.72, 0), (0.36, 3.7, 1.8, 0.66, -26), (-0.36, 3.7, 1.8, 0.66, 26), (0, 3.55, 1.5, 0.7, 0), (0.42, 3.3, 1.45, 0.6, -44), (-0.42, 3.3, 1.45, 0.6, 44)):
            kolec(p, "Grzywa", (x, y, z), dl, (-58, 0, rz), 0.46, "futro_ciemne", "matowy")
        # obroża z pędu z kolcami
        with p.uklad(pos=(0, 2.86, 1.62), obrot=(38, 0, 0)):
            p.rura("Obroza", [(0.66 * math.sin(2 * math.pi * i / 10), 0.04 * (-1) ** i, 0.63 * math.cos(2 * math.pi * i / 10)) for i in range(10)], 0.09, "pnacze", segm=5, gest=1, zamk=True)
            for a in (-70, -24, 24, 70):
                with p.uklad(obrot=(0, a, 0)):
                    kolec(p, "Obroza kolec", (0, 0, 0.62), 0.26, (90, 0, 0), 0.17, "kolec", segm=5, prosty=True)
    with p.model("Szczeka"):
        p.toczony("Zuchwa", (0, 2.72, 2.5), [(0.3, 0), (0.33, 0.4), (0.27, 0.85), (0, 1.06)], "futro", rot=(90, 0, 0), segm=10, sz=0.5)
        p.kula("Broda", (0, 2.64, 3.35), (0.38, 0.24, 0.34), "futro_jasne", segm=8)
        p.kula("Jezyk", (0, 2.85, 3.02), (0.34, 0.12, 0.8), "jezyk", "polysk", segm=8)
        for s, zn in STRONY:
            kolec(p, "Kiel dolny", (zn * 0.17, 2.78, 3.28), 0.2, (0, 0, 0), 0.12, "kosc", "polysk", segm=5, prosty=True)
    for s, zn in STRONY:
        with p.na("Ucho" + s, obrot=(-8, 0, -zn * 16)):
            p.toczony("Ucho", (0, -0.12, 0), [(0.25, 0), (0.29, 0.2), (0.2, 0.55), (0, 0.98)], "futro", segm=8, sz=0.6)
            p.toczony("Ucho srodek", (0, -0.02, 0.09), [(0.15, 0), (0.18, 0.16), (0.11, 0.42), (0, 0.68)], "jezyna", segm=6, sz=0.5)
    with p.model("Powieki"):                                   # schowane w czaszce, klip wysuwa je o 0,29 do przodu
        for s, zn in STRONY:
            pt, rot = na_el(CZ, zn * 27, 11, -0.07)
            p.kula("Powieka", w((pt[0], pt[1], pt[2] - 0.26), rot, (0, 0, 0.0)), (0.66, 0.58, 0.3), "futro_ciemne", rot=(rot[0], rot[1], zn * 12), segm=8)


def _lapy(p):
    for s, zn in STRONY:
        x = zn * O.X_LAP
        with p.model("LapaPrzod%s_Gora" % s):
            p.rura("Ramie", [(x * 1.12, 2.2, 0.98), (x * 1.06, 1.7, 1.0), (x, 1.2, 1.0)], [0.4, 0.31, 0.21], "futro", segm=8, gest=1)
            kolec(p, "Lokiec", (x, 1.4, 0.85), 0.34, (-118, 0, 0), 0.24, "futro_ciemne", "matowy", segm=5)
        with p.model("LapaPrzod%s_Dol" % s):
            p.rura("Przedramie", [(x, 1.22, 1.0), (x, 0.8, 1.02), (x, 0.42, 1.02)], [0.22, 0.19, 0.2], "futro", segm=8, gest=1)
        with p.model("LapaPrzod%s_Stopa" % s):
            _lapa(p, x, 1.14)
        with p.model("LapaTyl%s_Gora" % s):
            p.kula("Udo", (x * 1.14, 1.95, -1.15), (0.66, 1.32, 1.0), "futro", rot=(-16, 0, 0), segm=10)
        with p.model("LapaTyl%s_Dol" % s):
            p.rura("Golen", [(x, 1.42, -1.02), (x, 0.82, -1.46), (x, 0.36, -1.43)], [0.27, 0.2, 0.19], "futro", segm=8, gest=1)
        with p.model("LapaTyl%s_Stopa" % s):
            _lapa(p, x, -1.31)


def _lapa(p, x, z):
    p.miekki("Lapa", (x, 0.2, z), (0.58, 0.4, 0.72), "futro_ciemne", kw=0.25, segm=2)
    for dx in (-0.17, 0.0, 0.17):
        p.kula("Palec", (x + dx, 0.13, z + 0.31 - abs(dx) * 0.3), (0.22, 0.25, 0.25), "futro_ciemne", segm=6)
        kolec(p, "Pazur", (x + dx, 0.1, z + 0.39 - abs(dx) * 0.3), 0.15, (88, 0, 0), 0.1, "kosc", "polysk", segm=5, prosty=True)


def _ogon(p):
    with p.na("Ogon", obrot=(O.OGON_KAT, 0, 0)):
        p.rura("Ogon nasada", [(0, -0.1, 0), (0, 0.3, 0), (0, 0.62, 0)], [0.26, 0.3, 0.34], "futro", segm=8, gest=1)
    with p.na("OgonKoniec", obrot=(O.OGON_KAT, 0, 0)):
        el = ((0, 0.72, 0), (1.06, 1.5, 1.06))
        p.el("Kita", el, "futro_ciemne", segm=10)
        # gęstwina: liście i kolce na przemian, na końcu jeżyna
        for i, (fi, y, dl, th) in enumerate(((90, 0.3, 0.6, 52), (210, 0.35, 0.55, 52), (330, 0.4, 0.55, 52), (30, 0.72, 0.62, 44), (150, 0.76, 0.62, 44), (270, 0.8, 0.55, 46),
                                             (80, 1.12, 0.66, 24), (200, 1.14, 0.62, 24), (320, 1.16, 0.62, 24))):
            a = math.radians(fi)
            r = 0.5 * math.sqrt(max(0.05, 1 - ((y - 0.72) / 0.75) ** 2))
            with p.uklad(pos=(r * math.cos(a), y, r * math.sin(a)), obrot=(th * math.sin(a), 0, -th * math.cos(a))):
                lisc(p, "Ogon lisc", (0, -0.06, 0), dl, 0.42, (0, 90 - fi, 0), "pnacze" if i % 2 else "pnacze_ciemne", gr=0.34, segm=6)
        for fi, y in ((150, 0.5), (30, 0.48), (90, 0.95), (270, 1.05), (215, 0.85), (325, 0.9)):
            a = math.radians(fi)
            with p.uklad(pos=(0.48 * math.cos(a), y, 0.48 * math.sin(a)), obrot=(66 * math.sin(a), 0, -66 * math.cos(a))):
                kolec(p, "Ogon kolec", (0, -0.04, 0), 0.4, (0, 0, 0), 0.2, "kolec", segm=5)
        p.kula("Jezyna", (0.2, 1.22, 0.36), (0.34, 0.34, 0.34), "jezyna", "polysk", segm=8)
        p.kula("Jezyna", (-0.28, 1.02, 0.42), (0.28, 0.28, 0.28), "jezyna", "polysk", segm=8)
