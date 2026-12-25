# -*- coding: utf-8 -*-
"""PANCERNIK RUIN w stylu Candy (D-294) — SZKIC. Kości, zaczepy i klipy z `swiat/postacie/pancernik_ruin.py` bez zmian.

Ten sam pancernik obrośnięty płytami starego kamienia: sześć pasów płyt na łuku sklepienia (przód z kołnierzem,
środek, tył z tarczą zadu), ryty-spirale na bokach, mech, paproć i kwiatek na grzbiecie, kamienny hełm ze znakiem,
długi ryj, duże uszy, ogon w kamiennych pierścieniach. Zmiana: płyty jak obłe kamienie, ryty jako wyżłobione
spirale, oczy z błyskiem; żywy akcent = turkusowe świecące szwy, pęknięcia i znak na hełmie.
"""
import math

from swiat.bagno_potwory_candy.cukier import oczy_wieksze, oszczedz, powieksz, przesun
from swiat.las_potwory_candy.wspolne import BIEL, STRONY, TUSZ, kepa_mchu, kolec, lisc, lu, oczy, z_oryginalu
from swiat.postacie import pancernik_ruin as O

PALETA = {"kamien": "9FB4E0", "kamien_jasny": "CFDCF8", "kamien_ciemny": "7282BC", "ryt": "22E8DC", "mech": "9AEC3C",
          "mech_ciemny": "27B858", "skora": "FFA656", "skora_ciemna": "D2663A", "pazur": "FFF0D2", "swiatlo": "2EF5E4",
          "kwiat": "FF2C72", "kwiat_srodek": "FFD426", "paszcza": "8E1E48", "teczowka": "7A3FD0"}
CY = O.CY_LUKU
LEB = ((0, 1.9, 2.5), (1.18, 0.98, 1.08))


def _cukier(p):
    """Runda 2: większa głowa z dużymi oczami, kamień w chłodnym lawendowym błękicie, świecące ryty, duży hibiskus."""
    powieksz(p, ("Glowa", "Szczeka"), (0.0, 1.95, 2.2), 1.12)
    oczy_wieksze(p, "Glowa", 1.9)
    przesun(p, ("Glowa",), (0.0, 0.0, 0.07), ("Oko",))
    przesun(p, ("Glowa",), (0.0, 0.17, -0.04), ("Helm", "Znak", "Mech helmu"))
    powieksz(p, ("Tyl",), (0.3, 3.45, -1.1), 2.0, ("Kwiatek",))
    for c in p.czesci:
        if c["n"] == "Ryt":
            c["m"] = "swiecacy"
    oszczedz(p, miekkie=2, kule=7, rury=5, gesto=("Ryt", "Paproc"))


def zbuduj():
    p = z_oryginalu(O, "Pancernik Ruin", PALETA)
    _pancerz(p)
    _ozdoby(p)
    _glowa(p)
    _ogon(p)
    _lapy(p)
    _cukier(p)
    return p


def _na_luku(kat, R, z):
    a = math.radians(kat)
    return (R * math.cos(a), CY + R * math.sin(a), z)


def _pas(p, nazwa, R, z, dl=0.8, kolory=("kamien", "kamien_jasny")):
    for i, kat in enumerate(O.KATY_PLYT):
        p.miekki(nazwa, _na_luku(kat, R, z), (1.14, 0.36, dl), kolory[i % 2], rot=(0, 0, kat - 90), kw=0.55, segm=2)


def _szew(p, nazwa, R, z):
    p.rura(nazwa, [_na_luku(k, R, z) for k in (20, 55, 90, 125, 160)], 0.09, "swiatlo", "swiecacy", segm=6, gest=1)


def _pancerz(p):
    with p.model("Cialo"):
        p.miekki("Brzuch", (0, 1.45, 0.0), (2.2, 1.0, 1.7), "skora", kw=0.3, segm=2)
        _pas(p, "Pancerz srodek A", 1.62, 0.36)
        _pas(p, "Pancerz srodek B", 1.62, -0.36, kolory=("kamien_jasny", "kamien"))
        _szew(p, "Szew przod", 1.68, 0.73)
        _szew(p, "Szew tyl", 1.68, -0.73)
        _szew(p, "Szew srodek", 1.68, 0.0)
    with p.model("Przod"):
        p.miekki("Piers", (0, 1.4, 1.35), (2.0, 0.9, 1.2), "skora", kw=0.3, segm=2)
        _pas(p, "Pancerz przod A", 1.56, 1.08)
        _pas(p, "Pancerz przod B", 1.46, 1.74, kolory=("kamien_jasny", "kamien"))
        _szew(p, "Szew przod B", 1.6, 1.42)
        p.miekki("Kolnierz", (0, 2.75, 2.12), (2.3, 1.0, 0.36), "kamien_ciemny", kw=0.6, segm=2)
        p.miekki("Kolnierz gora", (0, 3.15, 2.0), (1.8, 0.34, 0.5), "kamien", kw=0.6, segm=2)
    with p.model("Tyl"):
        p.miekki("Zad", (0, 1.4, -1.35), (2.0, 0.9, 1.2), "skora", kw=0.3, segm=2)
        _pas(p, "Pancerz tyl A", 1.56, -1.08)
        _pas(p, "Pancerz tyl B", 1.44, -1.74, kolory=("kamien_jasny", "kamien"))
        _szew(p, "Szew tyl B", 1.58, -1.42)
        p.miekki("Tarcza zadu", (0, 2.3, -2.12), (2.1, 1.3, 0.36), "kamien_ciemny", kw=0.6, segm=2)
        p.rura("Ryt zadu", [(0.0, 2.75, -2.31), (0.42, 2.3, -2.31), (0.0, 1.85, -2.31), (-0.42, 2.3, -2.31)], 0.05, "swiatlo", "swiecacy", segm=5, gest=1, zamk=True)


def _spirala(p, nazwa, kolor, mat="matowy"):
    pts = [(0.24 * (1 - t / 600) * math.cos(math.radians(t)), 0.0, 0.24 * (1 - t / 600) * math.sin(math.radians(t))) for t in range(0, 481, 40)]
    p.rura(nazwa, pts, 0.035, kolor, mat, segm=4, gest=1)


def _ozdoby(p):
    with p.model("Cialo"):
        for s, zn in STRONY:
            kat = 24 if zn > 0 else 156
            for z in (0.36, -0.36):
                with p.uklad(pos=_na_luku(kat, 1.81, z), obrot=(0, 0, kat - 90)):
                    _spirala(p, "Ryt", "ryt")
        p.rura("Pekniecie", [(0.55, 3.52, 0.55), (0.28, 3.53, 0.3), (0.12, 3.53, 0.12), (-0.12, 3.53, -0.02), (-0.3, 3.52, -0.22)], 0.04, "swiatlo", "swiecacy", segm=4, gest=1)
        kepa_mchu(p, "Mech grzbiet", (-0.4, 3.5, -0.3), (0.95, 0.22, 0.8), kepy=3)
        kepa_mchu(p, "Mech bok", (-1.25, 3.0, 0.2), (0.6, 0.2, 0.6), rot=(0, 0, 33))
        for rz, rx, h in ((-25, -15, 1.0), (15, 10, 0.85), (40, -30, 0.7), (-50, 20, 0.6)):
            lisc(p, "Paproc", (-0.45, 3.52, -0.35), h, 0.32, (rx, 0, rz), "mech_ciemny", zylka="mech", gr=0.2, segm=6)
    with p.model("Przod"):
        kepa_mchu(p, "Mech przod", (0.35, 3.36, 1.2), (0.7, 0.2, 0.55))
        p.rura("Pekniecie boku", [(-1.1, 3.05, 1.0), (-1.2, 2.85, 1.15), (-1.15, 2.7, 1.32)], 0.035, "swiatlo", "swiecacy", segm=4, gest=1)
    with p.model("Tyl"):
        kepa_mchu(p, "Mech tyl", (0.3, 3.32, -1.1), (0.8, 0.2, 0.6), ciemny="mech", jasny="mech_ciemny")
        for i in range(5):
            a = math.radians(90 + i * 72)
            p.kula("Kwiatek", (0.3 + 0.11 * math.cos(a), 3.48, -1.1 + 0.11 * math.sin(a)), (0.15, 0.06, 0.15), "kwiat", segm=6)
        p.kula("Kwiatek srodek", (0.3, 3.5, -1.1), (0.09, 0.06, 0.09), "kwiat_srodek", segm=5)
        for s, zn in STRONY:
            kat = 24 if zn > 0 else 156
            with p.uklad(pos=_na_luku(kat, 1.74, -1.08), obrot=(0, 0, kat - 90)):
                _spirala(p, "Ryt tyl", "ryt")
                p.kula("Ryt tyl srodek", (0, 0.02, 0), (0.12, 0.05, 0.12), "swiatlo", "swiecacy", segm=5)


def _glowa(p):
    with p.model("Glowa"):
        p.miekki("Szyja", (0, 1.75, 1.95), (1.1, 0.9, 0.62), "skora", kw=0.3, segm=2)
        p.miekki("Leb", LEB[0], LEB[1], "skora", kw=0.3, segm=3)
        p.toczony("Ryj", (0, 1.74, 2.95), [(0.36, 0.0), (0.33, 0.35), (0.24, 0.75), (0.17, 0.98)], "skora", rot=(90, 0, 0), segm=12, sz=0.8)
        p.kula("Nos", (0, 1.75, 3.93), (0.3, 0.24, 0.16), "skora_ciemna", "polysk", segm=8)
        for s, zn in STRONY:
            p.kula("Nozdrze", (zn * 0.06, 1.76, 4.0), (0.05, 0.06, 0.03), TUSZ, segm=4)
            p.miekki("Ucho", (zn * 0.64, 2.55, 2.2), (0.2, 0.64, 0.4), "skora_ciemna", rot=(-25, 0, -zn * 35), kw=0.3, segm=2)
            p.miekki("Ucho srodek", (zn * 0.68, 2.58, 2.25), (0.06, 0.44, 0.24), "skora", rot=(-25, 0, -zn * 35), kw=0.3, segm=2)
        oczy(p, LEB, 34, 8, 0.12, "teczowka", spojrz=0.0, segm=10)
        with p.uklad(pos=(0, 2.45, 2.62), obrot=(8, 0, 0)):
            p.miekki("Helm", (0, 0, 0), (1.3, 0.34, 1.3), "kamien", kw=0.6, segm=2)
            p.miekki("Helm czolo", (0, -0.06, 0.62), (1.08, 0.44, 0.26), "kamien_jasny", kw=0.55, segm=2)
            p.miekki("Znak", (0, -0.04, 0.76), (0.32, 0.07, 0.04), "swiatlo", "swiecacy", kw=0.3, segm=1)
            p.miekki("Znak 2", (0, -0.04, 0.76), (0.07, 0.32, 0.04), "swiatlo", "swiecacy", kw=0.3, segm=1)
            kepa_mchu(p, "Mech helmu", (0.2, 0.17, -0.2), (0.6, 0.18, 0.5))
    with p.model("Szczeka"):
        p.miekki("Zuchwa", (0, 1.47, 3.25), (0.58, 0.22, 1.2), "skora_ciemna", kw=0.35, segm=2)
        p.miekki("Wnetrze", (0, 1.57, 3.25), (0.46, 0.05, 1.1), "paszcza", kw=0.4, segm=2)


def _pierscien(p, nazwa, a, b, t, r, kolor):
    c = tuple(a[j] + (b[j] - a[j]) * t for j in range(3))
    d = tuple((b[j] - a[j]) * 0.07 for j in range(3))
    p.rura(nazwa, [tuple(c[j] - d[j] for j in range(3)), tuple(c[j] + d[j] for j in range(3))], r, kolor, segm=10, gest=1)


def _ogon(p):
    with p.model("Ogon1"):
        p.rura("Ogon nasada", [(0, 1.62, -1.95), O.OGON2], [0.32, 0.27], "skora", segm=8, gest=1)
        for i, (t, r) in enumerate(((0.15, 0.36), (0.5, 0.33), (0.85, 0.3))):
            _pierscien(p, "Pierscien", O.OGON1, O.OGON2, t, r, "kamien" if i % 2 else "kamien_jasny")
    with p.model("Ogon2"):
        koniec = (0.0, 0.42, -3.55)
        p.rura("Ogon koniec", [O.OGON2, koniec], [0.2, 0.09], "skora", segm=8, gest=1)
        for i, (t, r) in enumerate(((0.2, 0.25), (0.6, 0.19))):
            _pierscien(p, "Pierscien konca", O.OGON2, koniec, t, r, "kamien_jasny" if i % 2 else "kamien")


def _lapy(p):
    for s, zn in STRONY:
        for kosc, dlon, a, b in (("LapaP", "DlonP", O.BARK, O.DLON), ("LapaT", "StopaT", O.BIODRO, O.STOPA)):
            with p.model(kosc + s):
                p.rura("Lapa", [lu((a[0] - 0.05, a[1] + 0.25, a[2]), zn), lu(b, zn)], [0.34, 0.28], "skora", segm=8, gest=1)
                p.miekki("Luska lapy", lu((a[0] + 0.24, a[1] - 0.4, a[2] + 0.05), zn), (0.14, 0.45, 0.52), "kamien_ciemny", kw=0.55, segm=2)
            with p.model(dlon + s):
                p.miekki("Stopa", lu((b[0], 0.13, b[2] + 0.12), zn), (0.68, 0.26, 0.76), "skora_ciemna", kw=0.35, segm=2)
                for dx in (-0.2, 0.0, 0.2):
                    kolec(p, "Pazur", lu((b[0] + dx, 0.1, b[2] + 0.46), zn), 0.3, (80, 0, 0), 0.14, "pazur", segm=5)
