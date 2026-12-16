# -*- coding: utf-8 -*-
"""GROVE GUARDIAN (Strażnik Gaju) w stylu Candy — SZKIC. Kości, zaczepy i klipy z `swiat/postacie/straznik_gaju.py`.

Ten sam dostojny kolos: kamienne głazy i plecione drewno, korona z gałęzi z liśćmi, zielony kryształ w piersi ze
świecącymi żyłkami, broda z korzonków, korzenie zamiast stóp; zmiana: okrągłe głazy, cieplejszy kamień, soczysty mech,
większa głowa z brwiami i świecącymi oczami.
"""
import math

from swiat.las_potwory_candy.wspolne import STRONY, TUSZ, kepa_mchu, lisc, lu, na_el, slepia, w, z_oryginalu
from swiat.postacie import straznik_gaju as O

PALETA = {"kamien": "978F68", "kamien_jasny": "CFC493", "kamien_ciemny": "5F5742", "drewno": "A65F2C", "drewno_ciemne": "643418", "mech": "78D435",
          "mech_ciemny": "2C8B3C", "szczelina": "2C2233", "krysztal": "1EE03C", "krysztal_jasny": "D6FFD0", "krysztal_zgasly": "5A6E62"}
SZ = 0.62                                                      # spłaszczenie tułowia (głębokość do szerokości)
PROF = [(1.5, 6.15), (2.0, 6.55), (2.38, 7.4), (2.75, 8.5), (2.86, 9.4), (2.55, 10.2), (1.7, 10.72), (0, 10.9)]
GL = ((0, 11.55, 0.46), (3.15, 2.65, 2.85))


def _lico(x, y, wysun=0.0):
    """Punkt na przedniej ścianie tułowia."""
    for (r0, y0), (r1, y1) in zip(PROF, PROF[1:]):
        if y0 <= y <= y1:
            r = r0 + (r1 - r0) * (y - y0) / (y1 - y0)
            return (x, y, SZ * math.sqrt(max(0.0, r * r - x * x)) + wysun)
    raise ValueError(y)


def zbuduj():
    p = z_oryginalu(O, "Grove Guardian", PALETA)
    _nogi(p)
    _tulow(p)
    _krysztal(p)
    _glowa(p)
    _korona(p)
    _rece(p)
    _korzenie(p)
    return p


def _pas(p, nazwa, pos, r, h, kolor, sz=1.0, segm=14, rot=(0, 0, 0)):
    p.toczony(nazwa, pos, [(r * 0.9, -h / 2), (r, 0), (r * 0.9, h / 2)], kolor, rot=rot, segm=segm, sz=sz)


def _nogi(p):
    for s, zn in STRONY:
        X = zn * O.X_NOGI
        with p.model("Stopa" + s):
            p.toczony("Pniak", (X, 0, 0), [(1.08, 0.1), (1.0, 0.5), (0.76, 1.12)], "drewno", segm=10)
            for a, dl in ((-26, 1.95), (16, 2.15), (66, 1.95), (125, 1.8), (200, 1.6)):
                k = (zn * math.sin(math.radians(a)), math.cos(math.radians(a)))
                p.rura("Korzen", [(X + 0.5 * k[0], 0.62, 0.5 * k[1]), (X + 1.15 * k[0], 0.3, 1.15 * k[1]), (X + (dl - 0.1) * k[0], 0.13, (dl - 0.1) * k[1])],
                       [0.44, 0.32, 0.13], "drewno_ciemne", segm=4, gest=1)
        with p.model("Golen" + s):
            p.toczony("Pien", (X, 0, 0), [(0.88, 0.85), (0.76, 2.0), (0.72, 3.1)], "drewno", segm=10)
            for y, r in ((1.5, 0.84), (2.35, 0.78)):
                _pas(p, "Splot", (X, y, 0), r + 0.06, 0.26, "drewno_ciemne", segm=8)
            p.kula("Kolano", (X, 3.05, 0.45), (1.4, 1.15, 1.15), "kamien_jasny", segm=6)
        with p.model("Udo" + s):
            p.miekki("Udo", (X, 4.15, 0), (2.08, 2.45, 2.2), "kamien", kw=0.6, segm=3)
            p.miekki("Udo plyta", (X + zn * 0.1, 4.2, 0.94), (1.25, 1.35, 0.5), "kamien_jasny", kw=0.45, segm=2)
            kepa_mchu(p, "Mech udo", (X + zn * 0.5, 5.05, 0.1), (1.0, 0.6, 1.4), rot=(0, 0, -zn * 36), kepy=1)
    with p.model("Biodra"):
        p.miekki("Miednica", (0, 5.65, 0), (4.0, 1.9, 2.9), "kamien", kw=0.45, segm=3)
        for x, dl, k in ((-0.62, 1.5, "mech"), (0.6, 1.4, "mech"), (0.0, 2.0, "mech_ciemny")):      # przepaska z liści
            lisc(p, "Przepaska", (x, 6.2, 1.42 + 0.08 * (x == 0)), dl, 1.0, (176, 0, -x * 10), k, gr=0.3, segm=6)
        _pas(p, "Pas", (0, 6.28, 0), 2.1, 0.55, "drewno", sz=0.72, segm=16)


def _tulow(p):
    with p.model("Tulow"):
        p.toczony("Tulow", (0, 0, 0), PROF, "kamien", segm=16, sz=SZ)
        # splot w pasie
        for zn in (1,):
            p.rura("Splot pasa", [((2.18 + 0.03 * k) * math.sin(2 * math.pi * i / 12), 6.72 + zn * (0.13 if i % 2 else -0.13), 1.36 * math.cos(2 * math.pi * i / 12)) for k, i in ((0, j) for j in range(12))],
                   0.26, "drewno" if zn > 0 else "drewno_ciemne", segm=5, gest=1, zamk=True)
        # dwie płyty piersi po bokach kryształu
        for s, zn in STRONY:
            q = _lico(zn * 1.5, 9.6)
            p.miekki("Piers", (q[0], q[1], q[2] - 0.08), (1.75, 1.15, 0.6), "kamien_jasny", rot=(-16, zn * 24, -zn * 10), kw=0.45, segm=2)
            p.rura("Rysa", [_lico(zn * a, y, 0.0) for a, y in ((1.7, 8.4), (1.95, 8.0), (1.72, 7.7), (1.95, 7.2))], [0.04, 0.09, 0.09, 0.04], "szczelina", segm=4, gest=1)
            # mech zwisający z barków na tułów (głaz barku obraca się pod nim)
            kepa_mchu(p, "Mech bark", (zn * 2.75, 10.72, 0.0), (2.1, 0.85, 2.2), rot=(0, 0, -zn * 14))
            lisc(p, "Mech zwis", (zn * 1.95, 10.5, 1.15), 1.0, 0.62, (168, 0, -zn * 8), "mech_ciemny", gr=0.5, segm=6)
        kepa_mchu(p, "Mech kark", (0, 10.6, -0.85), (2.9, 0.8, 1.3), kepy=1)
        kepa_mchu(p, "Mech plecy", (0.95, 8.0, -1.65), (1.7, 1.6, 0.6), rot=(0, 0, 14), kepy=1)
        # pnącze z prawego barku wzdłuż kryształu (łamie symetrię) z liśćmi
        p.rura("Pnacze", [(-2.5, 10.5, 0.9), _lico(-2.05, 9.9, 0.18), _lico(-1.95, 8.9, 0.08), _lico(-1.5, 7.9, 0.06), _lico(-1.55, 6.95, 0.06)], [0.19, 0.18, 0.16, 0.14, 0.1], "drewno", segm=5, gest=1)
        for (x, y), rz in (((-2.0, 9.1), 60), ((-1.7, 8.3), -50), ((-1.5, 7.5), 70)):
            lisc(p, "Pnacze lisc", _lico(x, y, 0.16), 0.66, 0.44, (-18, 0, rz), "mech", gr=0.34, segm=6)
        for a, b, k in ((-1, 1, "drewno_ciemne"),):
            p.rura("Pnacze plecy", [(a * 2.0, 10.1, -1.25), (a * 0.9, 9.0, -1.66), (b * 0.5, 7.8, -1.58), (b * 1.3, 6.8, -1.1)], 0.18, k, segm=4, gest=1)
        # gniazdo kryształu: ciemna wnęka i pleciony pierścień z drewna i kamieni
        kx, ky, _ = O.KRYSZTAL
        z0 = _lico(0, ky)[2]
        p.kula("Gniazdo", (kx, ky, z0 - 0.12), (2.0, 2.3, 0.5), "szczelina", segm=8)
        p.rura("Oprawa", [(0.98 * math.sin(2 * math.pi * i / 12), ky + 1.14 * math.cos(2 * math.pi * i / 12), z0 + 0.08 - 0.1 * abs(math.sin(2 * math.pi * i / 12))) for i in range(12)], 0.22, "drewno", "zwykly", segm=5, gest=1, zamk=True)
        for a in (0, 90, 180, 270):
            b = math.radians(a)
            p.kula("Oprawa kamien", (1.0 * math.sin(b), ky + 1.16 * math.cos(b), z0 + 0.12 - 0.1 * abs(math.sin(b))), (0.6, 0.6, 0.5), "kamien_jasny", "zwykly", segm=6)


def _klejnot(p, nazwa, pos, sr, wys, kolor, mat, segm=6):
    """Oszlifowany kryształ: sześcioboczny, z płaską rondystą (jedyna celowo kanciasta bryła)."""
    r, h = sr / 2.0, wys / 2.0
    p._dodaj("toczony", nazwa, pos, (sr, wys, sr), kolor, mat, (0, 0, 0), 0.0, seg=segm, pg=lambda q: [1.0, 1.0],
             pkt=[[0, -h], [r, -h * 0.36], [r, h * 0.3], [r * 0.5, h * 0.82], [0, h]])


def _krysztal(p):
    with p.na("Krysztal"):
        _klejnot(p, "Krysztal", (0, 0, 0), 1.25, 1.95, "krysztal", "swiecacy")
        p.kula("Krysztal odblask", (-0.2, 0.32, 0.46), (0.22, 0.55, 0.14), "krysztal_jasny", "swiecacy", rot=(-6, -14, -8), segm=6)
    with p.na("Zgasly"):
        _klejnot(p, "Zgasly", (0, 0, 0), 1.25, 1.95, "krysztal_zgasly", "zwykly")
    with p.model("Blask"):                                     # żyłki chowają się o 0,08 w głąb — wystają tylko 0,05
        for sx in (1, -1):
            for sy in (1, -1):
                pk = [_lico(sx * a, O.KRYSZTAL[1] + sy * b, -0.05) for a, b in ((0.85, 0.95), (1.12, 1.1), (1.2, 1.42), (1.5, 1.62))]
                p.rura("Zylka", pk, [0.11, 0.11, 0.11, 0.07], "krysztal", "swiecacy", segm=4, gest=1)


def _glowa(p):
    with p.model("Glowa"):
        p.el("Glowa", GL, "kamien", segm=14)
        for s, zn in STRONY:
            pt, rot = na_el(GL, zn * 25, 3, -0.06)
            slepia(p, pt, rot, 0.78, 0.66, zn, "krysztal", "0B3B22", jasny="krysztal_jasny", obwodka="szczelina", s=s, zr=(0.2, 0.7), obrot=zn * 10)
            pt, rot = na_el(GL, zn * 23, 23, 0.1)
            p.miekki("Brew", pt, (1.65, 0.72, 1.0), "kamien_jasny", rot=(8, zn * 17, zn * 21), kw=0.55, segm=2)
            pt, rot = na_el(GL, zn * 40, -21, -0.05)
            p.kula("Policzek", pt, (0.85, 0.5, 0.3), "kamien_jasny", rot=rot, segm=6)
            p.rura("Rysa", [na_el(GL, zn * a, b, -0.01)[0] for a, b in ((62, 20), (70, 8), (62, 0), (69, -16))], [0.04, 0.09, 0.09, 0.04], "szczelina", segm=4, gest=1)
        p.miekki("Nos", (0, 11.18, 1.9), (0.72, 0.86, 0.74), "kamien_jasny", rot=(-12, 0, 0), kw=0.5, segm=2)
        p.kula("Usta", (0, 10.62, 1.35), (1.85, 0.6, 0.95), "szczelina", segm=8)
        for x in (-0.52, -0.18, 0.18, 0.52):
            p.miekki("Zab", (x, 10.66, 1.72 - abs(x) * 0.2), (0.28, 0.24, 0.2), "kamien_jasny", kw=0.8, segm=1)
    with p.model("Szczeka"):
        p.miekki("Szczeka", (0, 10.4, 1.25), (2.25, 0.74, 1.45), "kamien", kw=0.5, segm=3)
        p.kula("Podbrodek", (0, 10.3, 1.85), (1.15, 0.5, 0.4), "kamien_jasny", segm=6)
        for i, (x, dl) in enumerate(((-0.72, 0.5), (-0.37, 0.7), (0.0, 0.82), (0.37, 0.7), (0.72, 0.5))):
            p.rura("Broda", [(x, 10.2, 1.62), (x * 1.06, 10.1 - dl * 0.5, 1.98), (x * 1.12, 10.12 - dl, 2.06)], [0.21, 0.18, 0.08], "drewno" if i % 2 else "drewno_ciemne", segm=4, gest=1)
    with p.model("Powieki"):                                   # schowane w głowie nad oczami, klip: (0, −0,52, 0,46)
        for s, zn in STRONY:
            pt, rot = na_el(GL, zn * 25, 3, -0.06)
            p.kula("Powieka", (pt[0], pt[1] - O.ZAMKNIETE[1], pt[2] - O.ZAMKNIETE[2] + 0.07), (1.02, 0.9, 0.42), "kamien_ciemny", rot=(rot[0], rot[1], zn * 10), segm=8)


def _korona(p):
    K = p.staw("Korona")
    with p.model("Korona"):
        kepa_mchu(p, "Mech glowa", (0, K[1] + 0.02, 0.36), (2.5, 0.5, 2.1))
        yb = K[1] - 0.22
        for zn, k in ((1, "drewno"), (-1, "drewno_ciemne")):
            p.rura("Obrecz", [(1.46 * math.sin(2 * math.pi * i / 12), yb + zn * (0.13 if i % 2 else -0.13) + 0.1 * math.cos(2 * math.pi * i / 12), K[2] + 1.36 * math.cos(2 * math.pi * i / 12)) for i in range(12)],
                   0.2, k, segm=5, gest=1, zamk=True)
        _klejnot(p, "Klejnot korony", (0, yb + 0.22, K[2] + 1.56), 0.52, 0.82, "krysztal", "swiecacy")

        def g(pkt, szer):
            p.rura("Galaz", [(a * O.SG, K[1] + b, K[2] + c * O.SG) for a, b, c in pkt], [v * 0.6 for v in szer], "drewno", segm=4, gest=1)

        def kepka(a, b, c, r, n=3):
            for i in range(n):
                q = 2 * math.pi * i / n + a
                p.kula("Liscie", (a * O.SG + 0.42 * r * math.sin(q), K[1] + b + 0.16 * r * (i % 2), K[2] + c * O.SG + 0.42 * r * math.cos(q)), (r * 1.15, r * 0.95, r * 1.15),
                       "mech" if i % 2 == 0 else "mech_ciemny", segm=6)

        for s, zn in STRONY:
            g([(zn * 0.8, -0.05, 0.05), (zn * 1.4, 0.65, 0.0), (zn * 1.95, 1.2, -0.08), (zn * 2.5, 1.36, -0.15)], [0.56, 0.5, 0.38, 0.2])
            g([(zn * 1.95, 1.15, -0.08), (zn * 1.8, 1.5, 0.0)], [0.34, 0.18])
            g([(zn * 0.5, -0.05, 0.72), (zn * 0.8, 0.6, 0.95), (zn * 0.9, 1.0, 1.1)], [0.4, 0.32, 0.18])
            g([(zn * 0.7, -0.05, -0.55), (zn * 1.15, 0.6, -1.0), (zn * 1.4, 1.0, -1.35)], [0.42, 0.34, 0.18])
            kepka(zn * 2.45, 1.3, -0.12, 0.72)
            kepka(zn * 1.8, 1.45, 0.0, 0.52, 2)
            kepka(zn * 0.88, 1.0, 1.08, 0.52, 2)
            kepka(zn * 1.38, 0.98, -1.32, 0.52, 2)
        g([(0.0, -0.05, -0.5), (0.12, 0.8, -0.8), (-0.1, 1.2, -1.05)], [0.44, 0.34, 0.18])
        kepka(-0.08, 1.24, -1.02, 0.6)


def _rece(p):
    for s, zn in STRONY:
        X = zn * O.X_BARK
        with p.model("Ramie" + s):
            p.miekki("Glaz barku", (X, O.Y_BARK, 0), (2.5, 2.4, 2.5), "kamien", "zwykly", kw=0.45, segm=3)
            p.rura("Ramie", [(X, 9.0, 0), (X, 8.1, 0), (X, 7.1, 0)], [0.7, 0.68, 0.62], "drewno", segm=8, gest=1)
            _pas(p, "Ramie splot", (X, 7.95, 0), 0.78, 0.28, "drewno_ciemne", segm=8)
        with p.model("Przedramie" + s):
            p.toczony("Przedramie", (X, 0, 0.05), [(0.8, 4.95), (1.0, 5.25), (1.05, 5.9), (0.92, 6.6), (0.55, 7.2)], "kamien", segm=10)
            p.kula("Lokiec", (X, 7.1, -0.2), (1.5, 1.15, 1.4), "kamien_jasny", segm=6)
            _pas(p, "Przedramie pas", (X, 5.5, 0.05), 1.12, 0.46, "drewno", segm=12)
            kepa_mchu(p, "Mech przedramie", (X + zn * 0.75, 6.4, 0.0), (0.8, 1.0, 1.3), rot=(0, 0, -zn * 12), kepy=1)
        with p.model("Dlon" + s):
            p.miekki("Piesc", (X, 4.1, 0.05), (2.15, 1.6, 2.1), "kamien_ciemny", kw=0.5, segm=2)
            for x in (-0.72, -0.24, 0.24, 0.72):
                p.kula("Palec", (X + x, 3.82, 0.98 - abs(x) * 0.18), (0.56, 0.84, 0.52), "kamien", segm=6)
            p.kula("Kciuk", (X - zn * 0.96, 4.2, 0.55), (0.5, 0.95, 0.78), "kamien", segm=6)


def _korzenie(p):
    """Korzenie umiejętności: trzy człony teleskopu, poza klipem schowane w tułowiu (wymiary jak w oryginale)."""
    for i in range(len(O.KORZENIE_U)):
        n = "K%d" % (i + 1)
        with p.na(n + "A"):
            p.toczony("Korzen A", (0, 0, 0), [(0.66, 0), (0.5, O.KA)], "drewno", segm=7)
            p.rura("Korzen zylka", [(0.6, 0.3, 0.12), (0.22, 1.75, 0.5)], 0.08, "krysztal", "swiecacy", segm=4, gest=1)
            for j in range(2):
                a = math.radians(45 + 180 * j + 17 * i)
                p.kula("Ziemia", (0.74 * math.sin(a), 0.42, 0.74 * math.cos(a)), (0.6, 0.34, 0.46), "kamien_ciemny" if j % 2 else "drewno_ciemne", rot=(0, math.degrees(a), 0), segm=6)
        with p.na(n + "B"):
            p.toczony("Korzen B", (0, 0.02, 0), [(0.48, 0), (0.35, O.KB)], "drewno", segm=7)
            if i % 2 == 0:
                lisc(p, "Korzen lisc", (0.34, 1.2, 0.05), 0.55, 0.36, (0, 0, -52), "mech", gr=0.34, segm=5)
        with p.na(n + "C"):
            p.toczony("Korzen C", (0, 0.03, 0), [(0.35, 0), (0.24, O.KC * 0.6), (0, O.KC)], "drewno", segm=7)
