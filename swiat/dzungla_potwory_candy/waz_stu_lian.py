# -*- coding: utf-8 -*-
"""WĄŻ STU LIAN w stylu Candy (D-294) — SZKIC. Kości, zaczepy i klipy z `swiat/postacie/waz_stu_lian.py` bez zmian.

Ten sam strażnik Dżungli: ogromny wąż spleciony z lian, zwinięty w spiralę, z czerwono-żółtym kwiatem-kapturem za
łbem, liście, kwiatki i krople rosy na zwoju, łuski brzucha na szyi, kły i rozwidlony język.
Zmiana: ciało jako gładka rura z dwoma splecionymi pasmami (jasna liana i drewno), łeb ciosany (prawie kanciasty),
ciężkie brwi i wąskie świecące ślepia (groźny jak Strażnik Gaju); żywy akcent = czerwony kwiat-kaptur.
"""
import math

from swiat.bagno_potwory_candy.cukier import oczy_wieksze, powieksz, przesun
from swiat.las_potwory_candy.wspolne import STRONY, TUSZ, kolec, lisc, slepia, z_oryginalu
from swiat.postacie import waz_stu_lian as O

PALETA = {"liana": "13C873", "liana_ciemna": "07926A", "liana_jasna": "95F23E", "drewno": "C06A2C", "luska": "F2FF9A",
          "lisc": "2CD45E", "platek": "FF2A66", "platek_ciemny": "BE0E58", "platek_nasada": "FFC71E", "kwiat": "FF2C72",
          "kwiat_zolty": "FFD426", "rosa": "34EAF0", "oko": "FFD514", "oko_jasne": "FFFBC0", "kiel": "FFFAEA",
          "paszcza": "7C1240", "jezyk": "FF3D6A"}
KW = 0.72
S = O.SKALA_LBA


def L(v):
    return O._lb(v)


def R(sz):
    return tuple(S * x for x in sz)


def _cukier(p):
    """Runda 2: większy łeb i wielkie świecące ślepia względem kaptura, jaskrawa liana i różowo-czerwony kwiat."""
    powieksz(p, ("Glowa", "Szczeka", "Jezyk"), L((0, 13.0, 2.0)), 1.08, ("Kark", "Leb", "Pysk", "Czubek", "Grzbiet", "Pasmo glowy",
             "Luk", "Oko", "Nozdrze", "Kiel", "Liscie", "Podniebienie", "Zuchwa", "Podgardle", "Wnetrze", "Jezyk", "Widelec"))
    oczy_wieksze(p, "Glowa", 1.45, srodek_y=-0.05)
    przesun(p, ("Glowa",), (0.0, 0.2, 0.02), ("Luk",))


def zbuduj():
    p = z_oryginalu(O, "Wąż Stu Lian", PALETA)
    _cialo(p)
    _szyja(p)
    _glowa(p)
    _kaptur(p)
    _cukier(p)
    return p


def _rama(a, b):
    """Kierunek, bok (poziomo) i góra odcinka a→b."""
    d = [b[j] - a[j] for j in range(3)]
    n = math.sqrt(sum(x * x for x in d)) or 1.0
    d = [x / n for x in d]
    bok = [d[2], 0.0, -d[0]]
    nb = math.sqrt(bok[0] ** 2 + bok[2] ** 2) or 1.0
    bok = [bok[0] / nb, 0.0, bok[2] / nb]
    gora = [d[1] * bok[2] - d[2] * bok[1], d[2] * bok[0] - d[0] * bok[2], d[0] * bok[1] - d[1] * bok[0]]
    if gora[1] < 0:
        gora = [-x for x in gora]
    return d, bok, gora


def _pasma(p, nazwa, pts, rs, faza=0.0):
    """Dwa splecione pasma na wierzchu i bokach odcinka (fala po górnej połowie przekroju)."""
    for k, (kol, przes) in enumerate((("liana_jasna", 0.0), ("drewno", math.pi))):
        out = []
        for i, c in enumerate(pts):
            a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
            _, bok, gora = _rama(a, b)
            al = math.radians(90 + 65 * math.sin(i * 0.9 + przes + faza))
            r = rs[i] * 0.93
            out.append(tuple(c[j] + r * (math.cos(al) * bok[j] + math.sin(al) * gora[j]) for j in range(3)))
        p.rura(nazwa, out, [x * 0.24 for x in rs], kol, segm=6, gest=1)


def _cialo(p):
    krok = 18.0
    n = int(O.KAT_ZWOJU / krok)
    dane = [O._zwoj(i * krok) for i in range(n + 1)]
    pts = [d[0] for d in dane] + [O.SZYJA[0]]
    rs = [d[1] / 2 for d in dane] + [1.15]
    gr_ogona = int(O.KONIEC_OGONA / krok) + 1
    with p.model("Ogon"):
        p.rura("Ogon", pts[:gr_ogona + 1], rs[:gr_ogona + 1], "liana", segm=10, gest=1)
        c = pts[0]
        for rx, ry in ((-30, 60), (10, 100), (-60, 130)):
            with p.uklad(pos=c, obrot=(0, ry, 0)):
                lisc(p, "Listek ogona", (0, 0, 0), 0.8, 0.42, (rx + 90, 0, 0), "liana_jasna", zylka="lisc", gr=0.2, segm=6)
    with p.model("Zwoj"):
        p.rura("Zwoj", pts[gr_ogona - 1:], rs[gr_ogona - 1:], "liana", segm=12, gest=1)
        _pasma(p, "Pasmo zwoju", pts[gr_ogona:], rs[gr_ogona:])
        for i in range(gr_ogona, n):
            c, r = pts[i], rs[i]
            if r < 0.75:
                continue
            kat = math.radians(-90.0 + i * krok)
            naz = (math.sin(kat), 0.0, math.cos(kat))
            if i % 4 == 2:
                with p.uklad(pos=(c[0] + naz[0] * r * 0.85, c[1] + r * 0.5, c[2] + naz[2] * r * 0.85), obrot=(0, math.degrees(kat), 0)):
                    lisc(p, "Lisc zwoju", (0, 0, 0), 1.1, 0.7, (55, 0, 0), "lisc", zylka="liana_jasna", gr=0.2, segm=6)
            if i % 7 == 4:
                for j in range(5):
                    al = math.radians(j * 72)
                    p.kula("Kwiatek", (c[0] + 0.19 * math.cos(al), c[1] + r * 0.98, c[2] + 0.19 * math.sin(al)), (0.26, 0.09, 0.26),
                           "kwiat" if i % 2 else "kwiat_zolty", segm=6)
                p.kula("Kwiatek srodek", (c[0], c[1] + r + 0.03, c[2]), (0.14, 0.08, 0.14), "kwiat_zolty" if i % 2 else "kwiat", segm=5)
            if i % 9 == 6:
                p.kula("Rosa", (c[0], c[1] + r * 0.95, c[2] + 0.35), (0.24, 0.24, 0.24), "rosa", "polysk", segm=8)


def _szyja(p):
    punkty = O.SZYJA + [O.GLOWA]
    for k, kosc in enumerate(("Szyja1", "Szyja2", "Szyja3")):
        a, b = punkty[k], punkty[k + 1]
        g0 = (2.45 - 0.2 * k) / 2
        pts = [tuple(a[j] + (b[j] - a[j]) * t for j in range(3)) for t in (-0.08, 0.33, 0.66, 1.04)]
        rs = [g0 * 0.96, g0 * 0.94, g0 * 0.9, g0 * 0.86]
        with p.model(kosc):
            p.rura("Szyja", pts, rs, "liana" if k % 2 == 0 else "liana_ciemna", segm=12, gest=1)
            _pasma(p, "Pasmo szyi", pts, rs, faza=k * 1.3)
            d, _, _ = _rama(a, b)
            nz = (0.0, -d[2], d[1])
            rx = math.degrees(math.atan2(nz[2], nz[1]))
            for t in (0.12, 0.45, 0.78):
                c = tuple(a[j] + (b[j] - a[j]) * t for j in range(3))
                r = g0 * 0.9
                p.miekki("Luska", (c[0], c[1] + nz[1] * r * 0.9, c[2] + nz[2] * r * 0.9), (r * 1.2, 0.2, 1.05), "luska", rot=(rx, 0, 0), kw=0.5, segm=2)
            if k == 1:
                lisc(p, "Lisc szyi", (1.05, 7.6, -2.0), 1.1, 0.6, (20, 0, -35), "lisc", zylka="liana_jasna", gr=0.2, segm=6)
                p.kula("Rosa szyi", (1.2, 8.0, -1.6), (0.24, 0.24, 0.24), "rosa", "polysk", segm=8)


def _glowa(p):
    with p.model("Glowa"):
        p.miekki("Kark", L((0, 12.75, 1.55)), R((2.0, 1.3, 1.2)), "liana_ciemna", kw=0.6, segm=2)
        p.miekki("Leb", L((0, 13.0, 2.65)), R((2.4, 1.15, 2.0)), "liana", kw=KW, segm=3)
        p.miekki("Pysk", L((0, 12.9, 4.0)), R((1.8, 0.95, 1.35)), "liana", kw=KW, segm=3)
        p.miekki("Czubek pyska", L((0, 12.88, 4.68)), R((1.25, 0.78, 0.36)), "liana_ciemna", kw=0.6, segm=2)
        p.miekki("Grzbiet glowy", L((0, 13.6, 2.7)), R((1.3, 0.18, 2.2)), "liana_ciemna", kw=KW, segm=2)
        p.rura("Pasmo glowy", [L((0.15, 13.68, 1.4)), L((0.28, 13.7, 2.4)), L((0.12, 13.66, 3.5))], 0.12, "drewno", segm=6, gest=1)
        for s, zn in STRONY:
            p.miekki("Luk brwiowy", L((zn * 0.82, 13.64, 3.42)), R((1.0, 0.42, 1.0)), "liana_ciemna", rot=(0, zn * 12, zn * 16), kw=KW, segm=2)
            slepia(p, L((zn * 1.13, 13.3, 3.5)), (0, zn * 42, 0), 1.15, 0.52, zn, "oko", zrenica="2A1A10", jasny="oko_jasne", s=s,
                   zr=(0.2, 0.82), obrot=zn * 8)
            p.kula("Nozdrze", L((zn * 0.32, 13.15, 4.86)), (0.22, 0.13, 0.08), TUSZ, segm=5)
            kolec(p, "Kiel", L((zn * 0.5, 12.6, 4.5)), 0.8, (190, 0, 0), 0.24, "kiel", "polysk", segm=6)
            lisc(p, "Liscie policzka", L((zn * 1.2, 12.6, 2.1)), 0.9, 0.5, (-15, zn * 90, zn * 20), "lisc", gr=0.2, segm=6)
        p.miekki("Podniebienie", L((0, 12.42, 3.3)), R((1.55, 0.06, 2.6)), "paszcza", kw=0.4, segm=2)
    with p.model("Szczeka"):
        p.miekki("Zuchwa", L((0, 12.15, 3.2)), R((1.85, 0.5, 2.9)), "liana", kw=KW, segm=2)
        p.miekki("Podgardle", L((0, 11.92, 2.6)), R((1.5, 0.22, 2.0)), "luska", kw=0.6, segm=2)
        p.miekki("Wnetrze", L((0, 12.42, 3.25)), R((1.5, 0.06, 2.5)), "paszcza", kw=0.4, segm=2)
        for s, zn in STRONY:
            kolec(p, "Kiel dolny", L((zn * 0.55, 12.38, 4.3)), 0.42, (-10, 0, 0), 0.17, "kiel", "polysk", segm=5)
    with p.model("Jezyk"):
        p.rura("Jezyk", [L((0, 12.48, 2.95)), L((0, 12.48, 4.1))], 0.09, "jezyk", "polysk", segm=6, gest=1)
        for s, zn in STRONY:
            p.rura("Widelec", [L((0, 12.48, 4.05)), L((zn * 0.16, 12.48, 4.55))], [0.08, 0.03], "jezyk", "polysk", segm=5, gest=1)


def _platek(p, kat, dl=2.6, szer=1.45):
    with p.uklad(pos=O.KAPTUR, obrot=(0, 0, kat - 90)), p.uklad(pos=(0, 0.75, 0), obrot=(-10, 0, 0)):
        lisc(p, "Platek", (0, 0, 0), dl + 0.5, szer, (0, 0, 0), "platek", zylka="platek_ciemny", gr=0.22, segm=8)
        lisc(p, "Platek nasada", (0, 0.0, 0.06), 0.95, szer * 0.7, (0, 0, 0), "platek_nasada", gr=0.24, segm=6)
        p.kula("Platek czubek", (0, dl + 0.2, 0.04), (szer * 0.42, 0.42, 0.16), "platek_ciemny", segm=8)


def _kaptur(p):
    for kosc, katy in {"KapturL": (-28, 8, 42), "KapturG": (72, 108), "KapturP": (138, 172, 208)}.items():
        with p.model(kosc):
            for kat in katy:
                _platek(p, kat)
    with p.model("Glowa"):
        k = O.KAPTUR
        p.toczony("Srodek kwiatu", (k[0], k[1], k[2] - 0.3), [(0.78, 0.0), (0.76, 0.14), (0.55, 0.3)], "kwiat_zolty", rot=(90, 0, 0), segm=14)
        p.kula("Rosa kwiatu", (k[0], k[1] + 0.35, k[2] + 0.02), (0.36, 0.36, 0.2), "rosa", "polysk", segm=8)
