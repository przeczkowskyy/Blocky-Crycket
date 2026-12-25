# -*- coding: utf-8 -*-
"""PANCERNIK RUIN, runda 3 — chodząca forteca. Kości, zaczepy i klipy z `swiat/postacie/pancernik_ruin.py` bez zmian.

Grube ciosane płyty zachodzące na siebie z zębatą krawędzią, wysoki garb, niski łeb-taran pod kamiennym hełmem,
wąskie turkusowe ślepia, świecące szwy i runy, ciężkie łapy z dużymi pazurami, ogon-maczuga.
"""
import math

from swiat.bagno_potwory_candy.groza import belka, blok, brew, pylon, slepia, zab, zyla
from swiat.las_potwory_candy.wspolne import STRONY, lu, z_oryginalu
from swiat.postacie import pancernik_ruin as O

PALETA = {"kamien": "7A8ECC", "kamien_jasny": "A0B2E6", "kamien_ciemny": "58649E", "krawedz": "D2DCFF", "cien": "0E0C20",
          "swiatlo": "14F5E0", "swiatlo_jasne": "C8FFF8", "skora": "CC623A", "skora_ciemna": "9A3C32", "pazur": "F2E2B0",
          "mech": "3CBC50", "mech_ciemny": "24905A", "paszcza": "6E0E2E"}
CY = O.CY_LUKU
KATY = (0, 40, 90, 140, 180)


def zbuduj():
    p = z_oryginalu(O, "Pancernik Ruin", PALETA)
    _pancerz(p)
    _glowa(p)
    _ogon(p)
    _lapy(p)
    return p


def _na_luku(kat, R, z):
    a = math.radians(kat)
    return (R * math.cos(a), CY + R * math.sin(a), z)


def _pas(p, R, z, dl, kolor, kolec, katy=KATY):
    """Pas płyt na łuku sklepienia: każda płyta ma uniesioną tylną krawędź i ostry ząb — sylwetka jak piła."""
    for i, kat in enumerate(katy):
        sz = 1.08 * R / 1.6
        with p.uklad(pos=_na_luku(kat, R, z), obrot=(0, 0, kat - 90)), p.uklad(obrot=(9, 0, 0)):
            pylon(p, "Plyta", (0, 0.04, 0), (sz, 0.46, dl), (sz * 0.72, dl * 0.72), kolor, przes=(0, -dl * 0.14), f=0.05)
            blok(p, "Krawedz", (0, 0.2, -dl * 0.5), (sz * 0.8, 0.14, 0.2), "krawedz", f=0.02)
            if kolec and kat in (40, 90, 140):
                zab(p, "Kolec", (0, 0.18, -dl * 0.18), 0.5, kolec * (1.3 if kat == 90 else 0.42), "krawedz", rot=(-40, 0, 0), gl=0.56)


def _szew(p, R, z):
    zyla(p, [_na_luku(k, R + (0.04 if i % 2 else -0.04), z + (0.12 if i % 2 else -0.12)) for i, k in enumerate((8, 30, 55, 80, 100, 125, 150, 172))], 0.11, "swiatlo", "Szew")


def _runa(p, zn, R, z):
    kat = 18 if zn > 0 else 162
    with p.uklad(pos=_na_luku(kat, R, z), obrot=(0, 0, kat - 90)):
        zyla(p, [(-0.2, 0.0, 0.22), (0.02, 0.0, 0.02), (-0.18, 0.0, -0.06), (0.18, 0.0, -0.26)], 0.08, "swiatlo", "Runa")


def _pancerz(p):
    with p.model("Cialo"):
        pylon(p, "Brzuch", (0, 1.45, 0.0), (1.9, 1.0, 1.7), (2.4, 1.7), "skora_ciemna", f=0.14)
        blok(p, "Rdzen", (0, 2.55, 0.0), (2.5, 1.3, 1.5), "kamien_ciemny", f=0.3)
        _pas(p, 1.7, 0.4, 0.88, "kamien", 0.62)
        _pas(p, 1.8, -0.34, 0.92, "kamien_jasny", 0.76)
        for R, z in ((1.8, 0.82), (1.82, -0.78)):
            _szew(p, R, z)
        for zn in (1, -1):
            _runa(p, zn, 1.86, 0.3)
            _runa(p, zn, 1.96, -0.42)
    with p.model("Przod"):
        pylon(p, "Piers", (0, 1.4, 1.35), (1.9, 0.9, 1.2), (2.3, 1.2), "skora_ciemna", f=0.14)
        blok(p, "Rdzen przod", (0, 2.4, 1.3), (2.3, 1.2, 1.1), "kamien_ciemny", f=0.28)
        _pas(p, 1.58, 1.12, 0.84, "kamien", 0.5)
        _pas(p, 1.34, 1.78, 0.72, "kamien_jasny", 0.0)
        _szew(p, 1.6, 1.5)
        pylon(p, "Kolnierz", (0, 2.78, 2.14), (2.3, 0.7, 0.56), (1.5, 0.3), "kamien_ciemny", rot=(16, 0, 0), f=0.08)
        for zn in (1, -1):
            pylon(p, "Naramiennik", (zn * 1.14, 2.0, 1.45), (0.56, 1.1, 1.3), (0.3, 0.9), "kamien_jasny", rot=(0, 0, -zn * 34), f=0.08)
            zab(p, "Kolec barku", (zn * 1.3, 2.5, 1.45), 0.5, 0.8, "krawedz", rot=(-28, 0, -zn * 32))
            _runa(p, zn, 1.72, 1.2)
    with p.model("Tyl"):
        pylon(p, "Zad", (0, 1.4, -1.35), (1.9, 0.9, 1.2), (2.3, 1.2), "skora_ciemna", f=0.14)
        blok(p, "Rdzen tyl", (0, 2.4, -1.3), (2.3, 1.2, 1.1), "kamien_ciemny", f=0.28)
        _pas(p, 1.64, -1.1, 0.88, "kamien", 0.66)
        _pas(p, 1.4, -1.78, 0.8, "kamien_jasny", 0.5)
        _szew(p, 1.66, -1.48)
        pylon(p, "Tarcza zadu", (0, 2.25, -2.16), (2.1, 1.3, 0.4), (1.3, 0.3), "kamien_ciemny", f=0.08)
        zyla(p, [(0.0, 2.75, -2.38), (0.42, 2.3, -2.4), (0.0, 1.85, -2.4), (-0.42, 2.3, -2.4), (0.0, 2.75, -2.38)], 0.08, "swiatlo", "Runa zadu")
        for zn in (1, -1):
            _runa(p, zn, 1.8, -1.15)


def _glowa(p):
    with p.model("Glowa"):
        pylon(p, "Szyja", (0, 1.75, 2.0), (1.2, 0.96, 0.66), (1.0, 0.6), "skora_ciemna", f=0.1)
        pylon(p, "Leb", (0, 1.82, 2.6), (1.36, 0.86, 1.15), (1.1, 0.9), "skora", f=0.12)
        belka(p, "Ryj", (0, 1.76, 3.0), (0, 1.66, 3.8), 0.66, 0.42, "skora", f=0.06)
        pylon(p, "Nos plyta", (0, 2.0, 3.55), (0.56, 0.22, 0.72), (0.3, 0.5), "kamien", rot=(8, 0, 0), f=0.03)
        zab(p, "Rog nosa", (0, 2.04, 3.56), 0.34, 0.36, "krawedz", rot=(34, 0, 0))
        # ślepia głęboko pod okapem hełmu
        slepia(p, 0.44, 2.09, 3.23, 0.52, 0.22, "swiatlo", "swiatlo_jasne", "cien", kat=22, ob=20)
        brew(p, 0.48, 2.37, 3.16, (0.74, 0.3, 0.56), "kamien_ciemny", kat=25, ob=20, f=0.04, nazwa="Helm brew")
        pylon(p, "Helm", (0, 2.55, 2.55), (1.56, 0.5, 1.4), (0.9, 1.0), "kamien", przes=(0, -0.14), f=0.08)
        pylon(p, "Helm kil", (0, 2.82, 2.7), (0.36, 0.34, 1.3), (0.12, 0.8), "krawedz", przes=(0, -0.1), f=0.02)
        blok(p, "Znak", (0, 2.46, 3.28), (0.12, 0.3, 0.06), "swiatlo", f=0.0, mat="swiecacy")
        for zn in (1, -1):
            pylon(p, "Helm policzek", (zn * 0.76, 1.95, 2.75), (0.3, 0.8, 0.9), (0.2, 0.6), "kamien_jasny", rot=(0, zn * 8, -zn * 8), f=0.05)
            zab(p, "Rog helmu", (zn * 0.72, 2.6, 2.4), 0.38, 0.9, "krawedz", rot=(-36, 0, -zn * 52))
            belka(p, "Ucho", (zn * 0.55, 2.5, 2.05), (zn * 0.95, 3.0, 1.78), 0.3, 0.0, "skora_ciemna", f=0.0)
            for z, dl in ((3.2, 0.26), (3.5, 0.18)):
                zab(p, "Zab", (zn * 0.24, 1.55, z), 0.14, dl, "pazur", rot=(180, 0, 0))
    with p.model("Szczeka"):
        belka(p, "Zuchwa", (0, 1.44, 2.65), (0, 1.4, 3.75), 0.56, 0.36, "skora_ciemna", f=0.05)
        blok(p, "Wnetrze", (0, 1.58, 3.25), (0.44, 0.05, 1.05), "paszcza", f=0.0)
        for zn in (1, -1):
            zab(p, "Kiel", (zn * 0.3, 1.5, 3.55), 0.22, 0.55, "pazur", rot=(12, 0, -zn * 26))


def _ogon(p):
    def pierscien(a, b, t, r, kolor):
        c = tuple(a[j] + (b[j] - a[j]) * t for j in range(3))
        d = tuple((b[j] - a[j]) * 0.13 for j in range(3))
        belka(p, "Pierscien", tuple(c[j] - d[j] for j in range(3)), tuple(c[j] + d[j] for j in range(3)), r * 2, r * 1.6, kolor, f=0.04)
        for zn in (1, -1):
            zab(p, "Kolec ogona", (c[0] + zn * r * 0.75, c[1] + r * 0.3, c[2]), 0.22, 0.42, "krawedz", rot=(-36, 0, -zn * 55))
        zab(p, "Kolec ogona", (c[0], c[1] + r * 0.8, c[2]), 0.24, 0.45, "krawedz", rot=(-42, 0, 0))

    koniec = (0.0, 0.68, -3.2)
    with p.model("Ogon1"):
        belka(p, "Ogon nasada", (0, 1.62, -1.95), O.OGON2, 0.62, 0.5, "skora_ciemna", f=0.08)
        for i, (t, r) in enumerate(((0.3, 0.38), (0.75, 0.33))):
            pierscien(O.OGON1, O.OGON2, t, r, "kamien" if i % 2 else "kamien_jasny")
    with p.model("Ogon2"):
        belka(p, "Ogon koniec", O.OGON2, koniec, 0.4, 0.28, "skora_ciemna", f=0.03)
        pierscien(O.OGON2, koniec, 0.3, 0.27, "kamien")
        blok(p, "Maczuga", (0, 0.76, -3.25), (0.62, 0.56, 0.62), "kamien_jasny", rot=(20, 45, 0), f=0.08)
        for x, y, z, rot in ((0.28, 0.8, -3.25, (0, 0, -80)), (-0.28, 0.8, -3.25, (0, 0, 80)), (0, 1.02, -3.25, (0, 0, 0)), (0, 0.84, -3.52, (-90, 0, 0))):
            zab(p, "Kolec maczugi", (x, y, z), 0.26, 0.32, "krawedz", rot=rot)


def _lapy(p):
    for s, zn in STRONY:
        for kosc, dlon, a, b in (("LapaP", "DlonP", O.BARK, O.DLON), ("LapaT", "StopaT", O.BIODRO, O.STOPA)):
            with p.model(kosc + s):
                belka(p, "Lapa", lu((a[0] - 0.05, a[1] + 0.3, a[2]), zn), lu((b[0] + 0.06, b[1] + 0.1, b[2]), zn), 0.86, 0.72, "skora", f=0.12)
                pylon(p, "Luska lapy", lu((a[0] + 0.42, a[1] - 0.3, a[2] + 0.08), zn), (0.3, 0.86, 0.86), (0.16, 0.5), "kamien", rot=(0, 0, -zn * 6), f=0.05)
                zab(p, "Kolec lapy", lu((a[0] + 0.4, a[1] - 0.1, a[2] - 0.1), zn), 0.3, 0.4, "krawedz", rot=(-50, 0, -zn * 45))
            with p.model(dlon + s):
                pylon(p, "Stopa", lu((b[0] + 0.06, 0.2, b[2] + 0.12), zn), (0.96, 0.4, 0.98), (0.74, 0.72), "skora_ciemna", f=0.08)
                for dx in (-0.3, 0.0, 0.3):
                    zab(p, "Pazur", lu((b[0] + 0.06 + dx, 0.17, b[2] + 0.5), zn), 0.27, 0.56, "pazur", rot=(96, dx * 40 * zn, 0))
