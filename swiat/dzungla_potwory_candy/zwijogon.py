# -*- coding: utf-8 -*-
"""ZWIJOGON w stylu Candy (D-294) — SZKIC. Kości, zaczepy i klipy z `swiat/postacie/zwijogon.py` bez zmian.

Ten sam kameleon: zielony tułów z grzebieniem liściowych ząbków, żółty pas wzdłuż boku i liście-łuski,
hełm z czerwoną krawędzią, oczy na wieżyczkach, łapy z pęczkami palców i ogon zwinięty w półtora obrotu ślimaka.
Zmiana: miękkie bryły, ogon jako gładka rura w pasy, duże błyszczące oczy; żywy akcent = czerwona krawędź hełmu.
"""
import math

from swiat.bagno_potwory_candy.cukier import oszczedz, powieksz
from swiat.las_potwory_candy.wspolne import BIEL, STRONY, TUSZ, kolec, lisc, lu, na_el, tarcza, z_oryginalu
from swiat.postacie import zwijogon as O

PALETA = {"lisc": "14CFA0", "lisc_jasny": "86F58C", "lisc_ciemny": "0A9690", "zylka": "E4FF7A", "brzuch": "FFF08A", "pas": "FFB41A",
          "kask": "FF3A82", "oko": "FFF6DC", "teczowka": "FFB41A", "turkus": "38D8FF", "paszcza": "A91E58", "pazur": "FFF4D6", "jezyk": "FF76AE"}
TULOW = ((0, 1.86, -0.1), (1.24, 1.3, 2.6))
LEB = ((0, 2.18, 1.62), (1.0, 0.88, 1.2))


def _cukier(p):
    """Runda 2: wielkie oczy na wieżyczkach (białko, tęczówka, błysk), większy hełm, landrynkowe kolory;
    liście-łuski po bokach zastąpione płaskimi cętkami (nic nie sterczy)."""
    for s, zn in STRONY:
        powieksz(p, ("Oko" + s,), lu(O.OKO, zn), 1.34)
    powieksz(p, ("Glowa",), (0.0, 2.4, 1.24), 1.16, ("Helm", "Krawedz", "Pas helmu"))
    oszczedz(p, miekkie=3, kule=8)


def zbuduj():
    p = z_oryginalu(O, "Zwijogon", PALETA)
    _tulow(p)
    _glowa(p)
    _oczy(p)
    _lapy(p)
    _ogon(p)
    _cukier(p)
    return p


def _tulow(p):
    with p.model("Cialo"):
        p.miekki("Tulow", TULOW[0], TULOW[1], "lisc", kw=0.12, segm=3)
        p.miekki("Brzuch", (0, 1.4, -0.05), (0.92, 0.5, 2.1), "brzuch", kw=0.12, segm=2)
        p.miekki("Kark", (0, 2.02, 1.05), (0.96, 0.92, 0.8), "lisc", kw=0.15, segm=2)
        for i, z in enumerate((0.95, 0.55, 0.15, -0.25, -0.65, -1.05)):
            y = TULOW[0][1] + 0.65 * math.sqrt(max(0.0, 1 - ((z + 0.1) / 1.3) ** 2)) - 0.05
            p.kula("Guz grzebienia", (0, y + 0.08, z), (0.3, 0.44 - 0.035 * i, 0.38), "pas" if i % 2 else "kask", rot=(-22, 0, 0), segm=8)
        for s, zn in STRONY:
            pts = [na_el(TULOW, zn * az, -12, 0.03)[0] for az in (30, 60, 90, 120, 150)]
            p.rura("Pas boku", pts, 0.065, "pas", segm=6, gest=1)
            for az, wz, d, kol in ((42, 22, 0.34, "kask"), (68, 30, 0.22, "pas"), (90, 18, 0.46, "lisc_jasny"), (122, 26, 0.3, "kask"),
                                   (142, 8, 0.2, "pas"), (64, -36, 0.32, "lisc_jasny"), (112, -34, 0.4, "lisc_jasny")):
                pt, rot = na_el(TULOW, zn * az, wz, -0.02)
                with p.uklad(pos=pt, obrot=rot):
                    tarcza(p, "Cetka", (0, 0, 0), d, d * 0.85, 0.09, kol, "matowy", 10)


def _glowa(p):
    with p.model("Glowa"):
        p.miekki("Leb", LEB[0], LEB[1], "lisc", kw=0.15, segm=3)
        p.miekki("Pysk", (0, 2.04, 2.2), (0.8, 0.62, 0.98), "lisc", kw=0.15, segm=2)
        for s, zn in STRONY:
            p.kula("Nozdrze", (zn * 0.13, 2.14, 2.66), (0.07, 0.06, 0.04), "paszcza", segm=5)
            pt, rot = na_el(LEB, zn * 78, -18, 0.01)
            p.miekki("Pas policzka", pt, (0.5, 0.13, 0.05), "pas", rot=rot, kw=0.3, segm=2)
        # hełm: owalny grzebień odchylony w tył, czerwona krawędź po grzbiecie
        with p.uklad(pos=(0, 2.78, 1.24), obrot=(-38, 0, 0)):
            p.miekki("Helm", (0, 0, 0), (0.56, 1.1, 0.86), "lisc", kw=0.25, segm=3)
            krawedz = [(0, 0.55 * math.cos(math.radians(t)), 0.43 * math.sin(math.radians(t))) for t in (-75, -40, 0, 40, 80)]
            p.rura("Krawedz helmu", krawedz, [0.06, 0.075, 0.08, 0.075, 0.05], "kask", segm=6, gest=1)
            for s, zn in STRONY:
                p.rura("Pas helmu", [(zn * 0.25, -0.25, 0.22), (zn * 0.27, 0.05, 0.25), (zn * 0.24, 0.3, 0.18)], 0.035, "kask", segm=5)
        p.miekki("Podniebienie", (0, 1.86, 1.95), (0.74, 0.05, 0.98), "paszcza", kw=0.4, segm=2)
    with p.model("Szczeka"):
        p.miekki("Zuchwa", (0, 1.72, 1.92), (0.82, 0.3, 1.22), "lisc", kw=0.2, segm=2)
        p.miekki("Broda", (0, 1.62, 1.55), (0.66, 0.2, 0.62), "brzuch", kw=0.2, segm=2)
        p.miekki("Wnetrze", (0, 1.85, 1.92), (0.7, 0.05, 1.1), "paszcza", kw=0.4, segm=2)
        p.miekki("Jezyk", (0, 1.88, 1.85), (0.26, 0.06, 0.8), "jezyk", "polysk", kw=0.3, segm=2)


def _oczy(p):
    for s, zn in STRONY:
        with p.model("Oko" + s), p.uklad(pos=lu(O.OKO, zn), obrot=(0, -45 * zn, 0)), p.uklad(obrot=(0, 0, -90 * zn)):
            p.toczony("Wiezyczka", (0, 0, 0), [(0.34, 0.0), (0.34, 0.16), (0.3, 0.32), (0.25, 0.42)], "lisc", segm=12)
            p.toczony("Pierscien", (0, 0.4, 0), [(0.26, 0.0), (0.27, 0.04), (0.25, 0.08)], "turkus", segm=12)
            p.kula("Oko", (0, 0.5, 0), (0.46, 0.46, 0.46), "oko", "polysk", segm=12)
            p.kula("Teczowka", (0, 0.69, 0), (0.32, 0.1, 0.32), "teczowka", "polysk", segm=10)
            p.kula("Zrenica", (0, 0.73, 0), (0.21, 0.07, 0.21), TUSZ, "polysk", segm=8)
            p.kula("Blysk", (0.07, 0.77, -0.06), (0.09, 0.04, 0.09), BIEL, "swiecacy", segm=6)


def _stopa(p, nazwa, zn, srodek, przod):
    p.miekki(nazwa, lu(srodek, zn), (0.44, 0.16, 0.42), "lisc", kw=0.3, segm=2)
    for i, (dx, ry) in enumerate(((-0.14, -28), (0.0, 0), (0.15, 30))):
        x = srodek[0] + dx
        a = lu((x, 0.08, srodek[2]), zn)
        b = lu((x + 0.22 * math.sin(math.radians(ry)), 0.07, przod + 0.08), zn)
        p.rura("Palec", [a, b], [0.075, 0.065], "lisc_jasny", segm=6, gest=1)
        kolec(p, "Pazur", (b[0], b[1], b[2] + 0.04 * (1 if przod > srodek[2] else -1)), 0.14, (90 if przod > srodek[2] else -90, 0, 0), 0.07, "pazur", segm=4)


def _lapy(p):
    for s, zn in STRONY:
        with p.model("Ramie" + s):
            p.rura("Ramie", [lu(O.BARK, zn), lu(O.LOKIEC, zn)], [0.2, 0.16], "lisc", segm=8, gest=1)
            p.kula("Lokiec", lu(O.LOKIEC, zn), (0.32, 0.32, 0.32), "lisc_ciemny", segm=8)
        with p.model("Przedramie" + s):
            p.rura("Przedramie", [lu(O.LOKIEC, zn), lu(O.NADGARSTEK, zn)], [0.15, 0.12], "lisc", segm=8, gest=1)
        with p.model("Dlon" + s):
            _stopa(p, "Dlon", zn, (0.9, 0.08, 1.3), 1.56)
        with p.model("Udo" + s):
            p.rura("Udo", [lu(O.BIODRO, zn), lu(O.KOLANO, zn)], [0.22, 0.17], "lisc", segm=8, gest=1)
            p.kula("Kolano", lu(O.KOLANO, zn), (0.36, 0.36, 0.36), "lisc_ciemny", segm=8)
        with p.model("Golen" + s):
            p.rura("Golen", [lu(O.KOLANO, zn), lu(O.KOSTKA, zn)], [0.16, 0.13], "lisc", segm=8, gest=1)
        with p.model("Stopa" + s):
            _stopa(p, "Stopa", zn, (0.9, 0.08, -0.74), -0.48)


def _ogon(p):
    """Spirala ogona w pasy: odcinki co 2 kroki w dwóch zieleniach, łączone na kościach Ogon1…Ogon4."""
    kroki = 24
    katy = [None] + [O.KAT_MAX * i / kroki for i in range(kroki + 1)]
    pkt = [O.OGON_START] + [O._spirala(k) for k in katy[1:]]
    for i in range(0, len(pkt) - 1, 2):
        sr = 0.0 if katy[i] is None else katy[min(i + 1, len(katy) - 1)]
        kosc = "Ogon%d" % (1 + sum(1 for g in O.GRANICE_OGONA[1:4] if sr >= g))
        odc = pkt[i:i + 3]
        r = [0.24 - 0.16 * ((katy[j] or 0.0) / O.KAT_MAX) for j in range(i, i + len(odc))]
        with p.model(kosc):
            p.rura("Ogon", odc, r, "lisc" if (i // 2) % 2 == 0 else "lisc_jasny", segm=8, gest=1)
            if (i // 2) % 2 == 1 and i < 20:
                a, b = odc[0], odc[-1]
                kat = math.degrees(math.atan2(b[1] - a[1], b[2] - a[2]))
                lisc(p, "Listek ogona", ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2), 0.32, 0.18, (kat, 90, 0), "lisc_ciemny", gr=0.2, segm=5)
