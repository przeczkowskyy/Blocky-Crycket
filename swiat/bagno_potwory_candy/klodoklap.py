# -*- coding: utf-8 -*-
"""KŁODOKŁAP w stylu Candy (D-294) — SZKIC. Kości, zaczepy i klipy z `swiat/postacie/klodoklap.py` bez zmian.

Ta sama żywa omszała kłoda na czterech łapach-korzeniach: przód rozcięty w paszczę z kołkami i czterema kłami, sęki-oczy
z bursztynowym blaskiem, pas mchu i grzyb na grzbiecie, ścięty tył ze słojami. Zmiana: okrągły pień z żebrami kory,
miękkie szczęki, pulchne korzenie; kora i mech spokojniejsze, żywy akcent = bursztynowe oczy.
"""
import math

from swiat.bagno_potwory_candy.cukier import oczy_wieksze, oszczedz, przesun
from swiat.las_potwory_candy.wspolne import BIEL, STRONY, TUSZ, grzyb, kepa_mchu, kolec, lisc, slepia, tarcza, z_oryginalu
from swiat.postacie import klodoklap as O

PALETA = {"kora": "C97C36", "kora_ciemna": "94501F", "kora_jasna": "EBA552", "drewno": "FFE6AE", "drewno_cien": "F7C266",
          "sloj": "C77F35", "prochno": "8E2446", "mech": "8DEB35", "mech_ciemny": "2FAE46", "grzyb": "FF3D6E",
          "kosc": "FFF4DC", "oko": "FFC30F", "oko_jasne": "FFF27A", "zab": "FFFBEA", "swiatlo": "3CF5E0"}
Y = O.Y_OS
R = 0.97


def _cukier(p):
    """Runda 2: miodowe drewno, soczysty mech, większe ślepia, słoje także na sękach i turkusowe grzybki-lampki —
    ma się czytać jako żywa kłoda, nie krokodyl."""
    oczy_wieksze(p, "Glowa", 1.45, srodek_y=-0.03)
    oszczedz(p, miekkie=2, kule=7, rury=5, gesto=("Palec", "Kosmyk", "Korzen", "Warga", "Lampka"))
    przesun(p, ("Glowa",), (0.0, 0.1, -0.02), ("Brew",))
    przesun(p, ("Grzyb",), (0.0, -0.1, 0.0))
    with p.model("Cialo"):
        for zn, z in ((1, -2.75), (1, -0.95), (-1, -2.3), (-1, -0.75)):
            with p.uklad(pos=(zn * 0.93, 1.62, z), obrot=(0, zn * 90, 0)):
                tarcza(p, "Sek", (0, 0, 0), 0.62, 0.62, 0.1, "kora_ciemna", "matowy", 8)
                tarcza(p, "Sek sloj", (0, 0, 0.05), 0.44, 0.44, 0.08, "drewno", "matowy", 8)
                tarcza(p, "Sek srodek", (0, 0, 0.09), 0.18, 0.18, 0.07, "sloj", "matowy", 6)
        for x, z, h, r in ((-0.72, 0.6, 0.22, 0.2), (-0.86, 0.25, 0.14, 0.13), (0.8, -3.0, 0.2, 0.18)):
            p.rura("Lampka nozka", [(x, 2.2, z), (x * 1.08, 2.3 + h, z)], 0.05, "kosc", segm=5, gest=1)
            p.kula("Lampka", (x * 1.08, 2.36 + h, z), (r * 2, r * 1.3, r * 2), "swiatlo", "swiecacy", segm=8)
        for rz in (-35, 30):
            lisc(p, "Pednik", (0.0, 2.7, -0.15), 0.55, 0.34, (-10, 0, rz), "mech", zylka="mech_ciemny", gr=0.22, segm=6)


def zbuduj():
    p = z_oryginalu(O, "Kłodokłap", PALETA)
    _pien(p)
    _paszcza(p)
    with p.model("Grzyb"):
        grzyb(p, "Grzyb", (0.35, 2.66, -1.6), 0.26, 0.42, czapka="grzyb", noga="kosc", kropki=3)
        grzyb(p, "Grzybek", (0.0, 2.68, -2.05), 0.16, 0.22, rot=(0, 0, -12), czapka="grzyb", noga="kosc", kropki=1)
    _lapy(p)
    _cukier(p)
    return p


def _walec(p, nazwa, z0, z1, kolor, r=R, zebra=(14, 0.05)):
    with p.uklad(pos=(0, Y, (z0 + z1) / 2.0), obrot=(90, 0, 0)):
        h = (z1 - z0) / 2.0
        p.toczony(nazwa, (0, 0, 0), [(r * 0.9, -h), (r, -h + 0.08), (r, h - 0.08), (r * 0.9, h)], kolor, segm=16, zebra=zebra)


def _sloje(p, z, zn):
    with p.uklad(pos=(0, Y, z), obrot=(0, 0 if zn > 0 else 180, 0)):
        tarcza(p, "Sloje", (0, 0, 0), 1.72, 1.72, 0.06, "drewno", "matowy", 16)
        for d, k in ((1.2, "sloj"), (0.95, "drewno_cien"), (0.5, "sloj"), (0.22, "drewno_cien")):
            tarcza(p, "Sloj", (0, 0, 0.02), d, d, 0.06, k, "matowy", 14)


def _pien(p):
    with p.model("Cialo"):
        _walec(p, "Pien", -3.6, 1.45, "kora")
        kepa_mchu(p, "Mech grzbiet", (0, 2.66, -1.2), (1.1, 0.28, 3.4), ciemny="mech_ciemny", jasny="mech", kepy=2)
        for zn, z, h in ((1, -0.3, 0.6), (1, -2.2, 0.8), (-1, -1.3, 0.7), (-1, 0.6, 0.5), (1, -3.2, 0.45)):
            p.rura("Kosmyk", [(zn * 0.62, 2.5, z), (zn * 0.86, 2.3, z + 0.03), (zn * 0.98, 2.3 - h, z)], [0.1, 0.09, 0.05], "mech", segm=6)
        for zn, z in ((1, -1.7), (-1, -0.2)):
            with p.uklad(pos=(zn * 0.86, 2.2, z), obrot=(0, 0, -zn * 55)):
                p.toczony("Kikut", (0, 0, 0), [(0.2, 0.0), (0.18, 0.3), (0.16, 0.5)], "kora", segm=10)
                p.toczony("Kikut przekroj", (0, 0.5, 0), [(0.15, 0.0), (0.06, 0.04)], "drewno", segm=10)
    with p.model("Ogon"):
        _walec(p, "Ogon", -4.25, -3.5, "kora")
        _sloje(p, -4.27, -1)
        for x, rz, rx in ((0.45, 20, -30), (-0.35, -15, -40)):
            with p.uklad(pos=(x, 0.95, -4.0), obrot=(rx, 0, rz)):
                kolec(p, "Korzonek", (0, 0, 0), 0.6, (180, 0, 0), 0.16, "kora_ciemna", "matowy", segm=5)


def _paszcza(p):
    z0, z1 = 1.3, 4.1
    with p.model("Glowa"):
        p.miekki("Szczeka gorna", (0, Y + 0.47, (z0 + z1) / 2), (1.94, 0.94, z1 - z0), "kora", kw=0.55, segm=3)
        p.miekki("Nos", (0, 2.52, 3.78), (1.4, 0.3, 0.64), "kora_jasna", kw=0.4, segm=2)
        p.miekki("Podniebienie", (0, Y + 0.03, 2.75), (1.62, 0.06, 2.6), "prochno", kw=0.5, segm=2)
        for s, zn in STRONY:
            p.rura("Warga", [(zn * 0.9, Y + 0.07, 1.4), (zn * 0.92, Y + 0.07, 2.8), (zn * 0.8, Y + 0.07, 3.95)], 0.06, "drewno", segm=5)
            for z in (1.8, 2.35, 2.9, 3.45):
                kolec(p, "Kolek", (zn * 0.68, Y + 0.04, z), 0.3, (180, 0, 0), 0.17, "zab", "polysk", segm=6)
            kolec(p, "Kiel", (zn * 0.42, Y + 0.08, 4.0), 0.5, (172, 0, -zn * 6), 0.24, "zab", "polysk", segm=6)
            # sęk-oko: jasny wał kory, ciemna dziupla i bursztynowe ślepie (groźnie zmrużone pod mchem)
            p.toczony("Oko sek", (zn * 0.58, 2.62, 2.0), [(0.3, 0.0), (0.32, 0.12), (0.22, 0.26)], "kora_jasna", segm=12)
            slepia(p, (zn * 0.58, 2.8, 2.2), (-34, 0, 0), 0.42, 0.24, zn, "oko", zrenica="3A2210", jasny="oko_jasne", s=s, zr=(0.2, 0.7))
            p.miekki("Brew", (zn * 0.58, 2.96, 2.02), (0.56, 0.16, 0.34), "mech_ciemny", rot=(0, 0, -zn * 14), kw=0.3, segm=2)
        kepa_mchu(p, "Mech leb", (0, 2.68, 3.0), (0.84, 0.18, 1.3), ciemny="mech_ciemny", jasny="mech", kepy=1)
    with p.model("Szczeka"):
        p.miekki("Szczeka dolna", (0, Y - 0.05 - 0.47, (z0 + z1 - 0.05) / 2), (1.94, 0.94, z1 - 0.05 - z0), "kora", kw=0.55, segm=3)
        p.miekki("Jezor", (0, Y - 0.07, 2.7), (1.62, 0.06, 2.5), "prochno", kw=0.5, segm=2)
        p.miekki("Broda", (0, Y - 0.62, 3.6), (1.3, 0.3, 0.9), "kora_jasna", kw=0.4, segm=2)
        for s, zn in STRONY:
            p.rura("Warga dol", [(zn * 0.9, Y - 0.12, 1.5), (zn * 0.92, Y - 0.12, 2.8), (zn * 0.8, Y - 0.12, 3.9)], 0.05, "drewno", segm=5)
            for z in (2.05, 2.6, 3.15, 3.7):
                kolec(p, "Kolek dol", (zn * 0.7, Y - 0.12, z), 0.26, (0, 0, 0), 0.16, "zab", "polysk", segm=6)
            kolec(p, "Kiel dol", (zn * 0.7, Y - 0.15, 4.0), 0.46, (8, 0, zn * 6), 0.22, "zab", "polysk", segm=6)


def _lapy(p):
    for s, zn, z in O.LAPY:
        bark = (zn * O.BARK[0], O.BARK[1] + 0.1, z)
        kol = (zn * O.KOLANO[0], O.KOLANO[1], z + O.KOLANO[2])
        with p.model("Lapa" + s):
            p.rura("Korzen gorny", [bark, ((bark[0] + kol[0]) / 2 + zn * 0.08, (bark[1] + kol[1]) / 2 + 0.12, (bark[2] + kol[2]) / 2), kol],
                   [0.32, 0.28, 0.26], "kora", segm=8, gest=1)
            p.miekki("Kolano", kol, (0.62, 0.52, 0.6), "kora_ciemna", rot=(0, 30, 0), kw=0.2, segm=2)
        with p.model("Stopa" + s):
            dol = (zn * O.STOPA_X, 0.14, z + 0.3)
            p.rura("Korzen dolny", [kol, dol], [0.25, 0.22], "kora", segm=8, gest=1)
            for ry, dl in ((-35, 0.6), (5, 0.7), (45, 0.55)):
                kat = math.radians(ry * zn)
                kon = (dol[0] + zn * 0.12 + math.sin(kat) * dl, 0.06, dol[2] + math.cos(kat) * dl)
                p.rura("Palec", [(dol[0], 0.12, dol[2]), ((dol[0] + kon[0]) / 2, 0.12, (dol[2] + kon[2]) / 2), kon], [0.1, 0.08, 0.04], "kora_ciemna", segm=5)
