# -*- coding: utf-8 -*-
"""KŁODOKŁAP, runda 3 — pękający pień z paszczą. Kości, zaczepy i klipy z `swiat/postacie/klodoklap.py` bez zmian.

Kanciasta kora w ostrych płatach, szczęki z drzazg i nierównych zębów, żar w pęknięciach i gardle, wąskie ślepia pod
korzeniastą brwią, odłamane konary jako grzbiet, słoje na przekrojach (ogon, czoło paszczy, boczne kikuty).
"""
import math

from swiat.bagno_potwory_candy.groza import belka, blok, brew, pylon, slepia, zab, zyla
from swiat.las_potwory_candy.wspolne import STRONY, z_oryginalu
from swiat.postacie import klodoklap as O

PALETA = {"kora": "A04A14", "kora_ciemna": "561F10", "kora_jasna": "CC6E20", "drewno": "F2BC5C", "drewno_cien": "B8701E",
          "cien": "24090A", "zar": "FF7200", "zar_jasny": "FFE23A", "zab": "FFEBB8", "mech": "2E8C2A", "mech_jasny": "66C422"}
Y = O.Y_OS


def zbuduj():
    p = z_oryginalu(O, "Kłodokłap", PALETA)
    _pien(p)
    _paszcza(p)
    _konar(p)
    _lapy(p)
    return p


def _na_pniu(kat, r, z):
    a = math.radians(kat)
    return (r * math.cos(a), Y + r * math.sin(a), z)


def _sloje(p, pos, bok, obrot=(0, 0, 0)):
    """Przekrój pnia licem w +Z układu: ośmiokątne słoje na przemian."""
    with p.uklad(pos=pos, obrot=obrot):
        for i, (d, k) in enumerate(((1.0, "kora_ciemna"), (0.84, "drewno"), (0.62, "drewno_cien"), (0.45, "drewno"), (0.24, "drewno_cien"), (0.1, "kora_ciemna"))):
            p.walec("Sloj", (0, 0, 0.012 * i), (bok * d, 0.07, bok * d), k, "matowy", rot=(90, 0, 0), faza=0.0, segm=8)


def _pien(p):
    with p.model("Cialo"):
        p.walec("Pien", (0, Y, -1.07), (1.72, 5.1, 1.72), "kora_ciemna", "matowy", rot=(90, 0, 0), faza=0.06, segm=8)
        # ostre płaty kory: trzy rzędy zachodzące na siebie, przednia krawędź każdego sterczy
        for rz, z in enumerate((0.65, -0.85, -2.35)):
            for i, kat in enumerate((-20, 25, 70, 112, 157, 202)):
                d = z - 0.24 * (i % 2)
                with p.uklad(pos=_na_pniu(kat, 0.86, d), obrot=(0, 0, kat - 90)):
                    pylon(p, "Plat kory", (0, 0.06, 0), (0.66, 0.22, 1.5), (0.4, 1.1), "kora" if (i + rz) % 2 else "kora_jasna",
                          rot=(5, 0, 0), przes=(0, -0.22), f=0.03)
                    zab(p, "Drzazga", (0.05, 0.1, -0.55), 0.3, 0.34, "kora_jasna", rot=(-66, 0, 0), gl=0.12)
        # żarzące się pęknięcia między płatami
        for kat, z0 in ((3, 1.2), (47, 0.2), (133, 0.9), (178, -0.2), (90, -1.4), (10, -1.9), (170, -2.4)):
            zyla(p, [_na_pniu(kat, 0.9, z0), _na_pniu(kat + 8, 0.93, z0 - 0.42), _na_pniu(kat - 6, 0.93, z0 - 0.8), _na_pniu(kat + 4, 0.9, z0 - 1.3)], 0.065, "zar")
        # odłamane konary jako grzbiet
        for x, z, h, k, rx in ((0.12, 0.75, 0.62, -14, -34), (-0.3, -0.15, 0.78, 18, -28), (0.3, -0.75, 0.56, -26, -40), (-0.12, -2.45, 0.8, 8, -36), (0.22, -3.1, 0.55, -18, -44)):
            with p.uklad(pos=(x, 2.56, z), obrot=(rx, 0, k), skala=0.74):
                pylon(p, "Konar", (0, h * 0.45, 0), (0.42, h * 0.9, 0.42), (0.26, 0.26), "kora", f=0.03)
                for dx, dl in ((-0.08, 0.34), (0.08, 0.2)):
                    zab(p, "Konar drzazga", (dx, h * 0.86, 0), 0.16, dl, "drewno")
        # boczne kikuty ze słojami zwróconymi w przód
        for zn, z in ((1, -0.1), (-1, -1.6)):
            belka(p, "Kikut", (zn * 0.6, 1.85, z - 0.45), (zn * 1.22, 2.0, z + 0.12), 0.62, 0.52, "kora", f=0.03)
            _sloje(p, (zn * 1.26, 2.01, z + 0.16), 0.56, (-6, zn * 46, 0))
        for zn, z in ((1, -1.3), (-1, 0.4)):
            pylon(p, "Mech zwis", (zn * 0.5, 2.62, z), (0.56, 0.18, 1.0), (0.3, 0.7), "mech", rot=(0, 0, -zn * 26), f=0.03)
    with p.model("Ogon"):
        p.walec("Ogon", (0, Y, -3.88), (1.66, 0.75, 1.66), "kora", "matowy", rot=(90, 0, 0), faza=0.05, segm=8)
        _sloje(p, (0, Y, -4.27), 1.6, (0, 180, 0))
        for kat in (15, 75, 135, 200, 255, 330):
            zab(p, "Drzazga ogona", _na_pniu(kat, 0.74, -4.0), 0.3, 0.55, "drewno_cien", rot=(-100, 0, kat - 90), gl=0.16)


def _konar(p):
    with p.model("Grzyb"):                       # ta sama kość co grzyb: tu odłamany konar z żarem w przełomie
        with p.uklad(pos=(0.38, 2.58, -1.6), obrot=(-30, 0, -22), skala=0.74):
            pylon(p, "Konar duzy", (0, 0.24, 0), (0.54, 0.5, 0.54), (0.38, 0.38), "kora_jasna", f=0.03)
            blok(p, "Przelom zar", (0, 0.49, 0), (0.28, 0.08, 0.28), "zar_jasny", f=0.0, mat="swiecacy")
            for dx, dz, dl in ((0.16, 0.0, 0.4), (-0.15, 0.1, 0.26), (0.0, -0.15, 0.32)):
                zab(p, "Konar drzazga", (dx, 0.45, dz), 0.14, dl, "drewno")


def _paszcza(p):
    with p.model("Glowa"):
        pylon(p, "Szczeka gorna", (0, Y + 0.44, 2.35), (1.98, 0.72, 2.1), (1.64, 1.9), "kora", f=0.07)
        pylon(p, "Nos", (0, Y + 0.42, 3.68), (1.62, 0.68, 0.78), (1.2, 0.6), "kora_jasna", f=0.06)
        _sloje(p, (0, Y + 0.36, 4.09), 0.56)
        for zn in (1, -1):
            pylon(p, "Plat glowy", (zn * 0.72, Y + 0.8, 1.85), (0.6, 0.34, 1.3), (0.34, 0.9), "kora_jasna", rot=(-6, 0, -zn * 18), przes=(0, -0.2), f=0.03)
            zab(p, "Drzazga glowy", (zn * 0.78, Y + 0.92, 1.45), 0.34, 0.66, "kora_ciemna", rot=(-58, 0, -zn * 30))
            zyla(p, [(zn * 0.96, Y + 0.62, 2.0), (zn * 0.99, Y + 0.38, 2.4), (zn * 0.95, Y + 0.56, 2.75), (zn * 0.9, Y + 0.34, 3.15)], 0.05, "zar")
        slepia(p, 0.54, Y + 0.93, 3.2, 0.66, 0.29, "zar_jasny", "drewno", "cien", kat=20, ob=16)
        brew(p, 0.57, Y + 1.2, 3.12, (0.8, 0.28, 0.52), "kora_ciemna", kat=24, ob=16, f=0.04)
        for zn in (1, -1):
            belka(p, "Korzen brwi", (zn * 0.82, Y + 1.24, 3.1), (zn * 1.12, Y + 1.5, 2.1), 0.22, 0.0, "kora_ciemna", f=0.0)
        blok(p, "Podniebienie", (0, Y + 0.07, 2.7), (1.56, 0.07, 2.5), "cien", f=0.0)
        pylon(p, "Zar gory", (0, Y + 0.04, 1.9), (0.3, 0.05, 1.0), (0.3, 1.0), "zar", f=0.0, mat="swiecacy")
        for zn in (1, -1):
            for z, dl, g, x in ((1.75, 0.26, 0.2, 0.82), (2.15, 0.46, 0.26, 0.86), (2.55, 0.3, 0.2, 0.84), (2.95, 0.54, 0.3, 0.82), (3.4, 0.32, 0.22, 0.76)):
                zab(p, "Zab", (zn * x, Y + 0.14, z), g, dl, "zab", rot=(180, 0, -zn * 5))
            zab(p, "Kiel", (zn * 0.52, Y + 0.2, 4.0), 0.32, 0.78, "zab", rot=(176, 0, -zn * 7))
        zab(p, "Zab przedni", (0.1, Y + 0.12, 4.02), 0.22, 0.34, "zab", rot=(180, 0, 8))
    with p.model("Szczeka"):
        pylon(p, "Szczeka dolna", (0, Y - 0.56, 2.66), (1.6, 0.66, 2.6), (1.98, 2.86), "kora", f=0.07)
        pylon(p, "Broda", (0, Y - 0.72, 3.75), (1.0, 0.42, 0.7), (1.3, 0.9), "kora_ciemna", f=0.05)
        blok(p, "Jezor", (0, Y - 0.2, 2.7), (1.56, 0.07, 2.5), "cien", f=0.0)
        for x, z, w, d in ((0.0, 1.9, 0.5, 1.1), (0.22, 2.55, 0.2, 0.6), (-0.16, 2.75, 0.14, 0.8)):
            blok(p, "Zar dolu", (x, Y - 0.16, z), (w, 0.05, d), "zar", rot=(0, x * 60, 0), f=0.0, mat="swiecacy")
        for x, z, dl in ((0.6, 4.05, 0.62), (0.2, 4.12, 0.28), (-0.25, 4.1, 0.4), (-0.68, 4.02, 0.56)):
            zab(p, "Drzazga przednia", (x, Y - 0.3, z), 0.24, dl, "zab", rot=(6, 0, -x * 10))
        for zn in (1, -1):
            zyla(p, [(zn * 0.95, Y - 0.4, 1.7), (zn * 0.93, Y - 0.62, 2.2), (zn * 0.93, Y - 0.45, 2.6), (zn * 0.88, Y - 0.66, 3.2)], 0.045, "zar")
            for z, dl, g in ((1.95, 0.34, 0.22), (2.35, 0.24, 0.18), (2.75, 0.44, 0.26), (3.18, 0.26, 0.2), (3.66, 0.48, 0.27)):
                zab(p, "Zab dol", (zn * 0.9, Y - 0.24, z), g, dl, "zab", rot=(0, 0, -zn * 8))
        for x, rz, dl in ((0.55, -22, 0.36), (-0.5, 18, 0.36), (0.05, 0, 0.2)):
            zab(p, "Drzazga brody", (x, Y - 0.82, 3.5), 0.26, dl, "drewno_cien", rot=(158, 0, rz))


def _lapy(p):
    for s, zn, z in O.LAPY:
        bark = (zn * O.BARK[0], O.BARK[1] + 0.15, z)
        kol = (zn * (O.KOLANO[0] + 0.08), O.KOLANO[1] + 0.1, z + O.KOLANO[2])
        with p.model("Lapa" + s):
            belka(p, "Korzen gorny", bark, kol, 0.66, 0.52, "kora", f=0.05)
            blok(p, "Kolano", kol, (0.72, 0.6, 0.68), "kora_ciemna", rot=(12, zn * 30, zn * 16), f=0.07)
            zab(p, "Ciern kolana", (kol[0], kol[1] + 0.24, kol[2] - 0.1), 0.3, 0.5, "kora_jasna", rot=(-30, 0, -zn * 34))
        with p.model("Stopa" + s):
            dol = (zn * O.STOPA_X, 0.22, z + 0.3)
            belka(p, "Korzen dolny", kol, dol, 0.5, 0.48, "kora", f=0.05)
            blok(p, "Stopa", (dol[0], 0.17, dol[2] + 0.05), (0.62, 0.32, 0.62), "kora_ciemna", rot=(0, zn * 20, 0), f=0.06)
            for ry, dl in ((-34, 0.7), (6, 0.82), (48, 0.66)):
                zab(p, "Szpon", (dol[0] + zn * 0.12, 0.15, dol[2] + 0.18), 0.24, dl, "drewno", rot=(94, ry * zn, 0))
