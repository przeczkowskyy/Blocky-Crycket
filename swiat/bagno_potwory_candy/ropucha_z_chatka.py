# -*- coding: utf-8 -*-
"""ROPUCHA Z CHATKĄ, runda 3 — ogromne wojenne bydlę z wiedźmią chatką. Kości, zaczepy i klipy z
`swiat/postacie/ropucha_z_chatka.py` bez zmian. Model w „jednostkach ropuchy”, skala 2,9 jak w oryginale.

Kanciasty płaski łeb z ciężkimi powiekami i wąskimi pionowymi źrenicami, szeroka paszcza pełna kłów, pancerne guzy,
masywne barki i pazury; chatka przechylona, ze spiczastym dachem i oknami świecącymi jak drugie ślepia.
"""
from swiat.bagno_potwory_candy.groza import belka, blok, brew, pylon, slepia, zab
from swiat.las_potwory_candy.wspolne import STRONY, lu, z_oryginalu
from swiat.postacie import ropucha_z_chatka as O

PALETA = {"skora": "14804A", "skora_ciemna": "0A4A34", "skora_jasna": "34B05A", "brzuch": "D8A21E", "brzuch_cien": "9A6410",
          "cien": "0A1A14", "paszcza": "7A0E2A", "slep": "FFC400", "slep_jasny": "FFF07A", "zab": "F4E9B8", "guz": "0E5E44",
          "deska": "5A2C44", "deska_jasna": "7E3E58", "belka": "2E1426", "dach": "46207A", "dach_jasny": "6A34A8",
          "kamien": "625A86", "kamien_ciemny": "3C3458", "okno": "9CFF1E", "dym": "8A78B8", "dym_jasny": "B4A4E0", "mech": "4CB01E"}


def zbuduj():
    p = z_oryginalu(O, "Ropucha z Chatką", PALETA)
    _tulow(p)
    _glowa(p)
    _paszcza(p)
    _lapy(p)
    _chata(p)
    for i in range(3):
        with p.na("Dym%d" % i):
            for j, (pos, r) in enumerate((((0.0, -0.3, 0.0), 0.42), ((0.1, -0.12, 0.05), 0.28), ((-0.1, -0.42, -0.06), 0.3))):
                p.kula("Klab", pos, r, "dym" if j else "dym_jasny", segm=8)
    return p


def _guz(p, pos, sz, rot=(0, 0, 0), kolec=0.0, kolor="guz"):
    """Pancerny guz: ścięty kamieniowaty nagniotek, opcjonalnie z kolcem."""
    with p.uklad(pos=pos, obrot=rot):
        pylon(p, "Guz", (0, sz * 0.22, 0), (sz, sz * 0.44, sz), (sz * 0.5, sz * 0.5), kolor, f=0.03)
        if kolec:
            zab(p, "Guz kolec", (0, sz * 0.36, 0), sz * 0.46, kolec, "zab", rot=(-22, 0, 0))


def _tulow(p):
    with p.model("Cialo"):
        with p.uklad(pos=(0, 1.0, -0.45), obrot=(-8, 0, 0)):
            pylon(p, "Tulow", (0, 0.06, 0), (2.5, 1.34, 2.44), (2.06, 1.9), "skora", przes=(0, 0.14), f=0.2)
            pylon(p, "Zad", (0, -0.06, -1.12), (2.26, 1.06, 0.72), (1.5, 0.4), "skora_ciemna", przes=(0, 0.14), f=0.14)
            for zn in (1, -1):
                pylon(p, "Plyta barku", (zn * 1.04, 0.55, 0.52), (0.8, 0.62, 1.0), (0.42, 0.56), "skora_jasna", rot=(0, 0, -zn * 30), f=0.08)
                _guz(p, (zn * 1.2, 0.84, 0.55), 0.42, (0, 0, -zn * 38), 0.42)
                _guz(p, (zn * 1.22, 0.42, -0.35), 0.4, (0, 0, -zn * 66), 0.3)
                _guz(p, (zn * 1.16, 0.4, -1.0), 0.36, (-20, 0, -zn * 62), 0.34)
                _guz(p, (zn * 0.82, 0.72, -1.28), 0.4, (-42, 0, -zn * 28), 0.4)
                for y, z, s in ((0.05, 0.3, 0.3), (-0.2, -0.75, 0.26)):
                    _guz(p, (zn * 1.22, y, z), s, (0, 0, -zn * 92))
        pylon(p, "Brzuch", (0, 0.55, 0.05), (1.9, 0.62, 1.6), (2.2, 1.8), "brzuch", f=0.1)
        for y, w in ((0.36, 1.96), (0.58, 2.08)):
            blok(p, "Luska brzucha", (0, y, 0.9), (w * 0.8, 0.08, 0.1), "brzuch_cien", f=0.0)


def _glowa(p):
    with p.model("Glowa"):
        pylon(p, "Leb", (0, 1.6, 1.08), (3.04, 0.62, 1.6), (2.5, 1.24), "skora", przes=(0, -0.08), f=0.13)
        pylon(p, "Pysk plyta", (0, 1.94, 1.55), (1.3, 0.18, 0.66), (0.7, 0.4), "skora_jasna", rot=(8, 0, 0), f=0.04)
        for zn in (1, -1):
            blok(p, "Nozdrze", (zn * 0.28, 2.02, 1.8), (0.16, 0.07, 0.1), "cien", rot=(0, 0, zn * 20), f=0.0)
            pylon(p, "Oczny wal", (zn * 0.82, 2.14, 0.98), (1.02, 0.6, 0.92), (0.7, 0.5), "skora_ciemna", rot=(0, zn * 8, -zn * 6), f=0.1)
            pylon(p, "Policzek", (zn * 1.36, 1.56, 0.86), (0.42, 0.56, 1.0), (0.24, 0.5), "skora_jasna", rot=(0, 0, -zn * 16), f=0.05)
            for x, y, z, k in ((1.56, 1.6, 1.0, 76), (1.5, 1.72, 0.55, 62)):
                zab(p, "Kolec policzka", (zn * x, y, z), 0.24, 0.46, "zab", rot=(-14, 0, -zn * k))
        slepia(p, 0.74, 2.22, 1.54, 0.64, 0.34, "slep", "slep_jasny", "cien", kat=15, ob=10, zrenica="cien")
        brew(p, 0.79, 2.49, 1.46, (1.12, 0.28, 0.56), "skora_ciemna", kat=19, ob=10, f=0.06, nazwa="Powieka")
        for zn in (1, -1):
            zab(p, "Rog", (zn * 1.14, 2.56, 1.14), 0.3, 0.62, "zab", rot=(-34, 0, -zn * 42))
        _guz(p, (0, 2.0, 0.85), 0.5, (0, 0, 0), 0.36)
        _guz(p, (0, 1.98, 0.35), 0.4, (-20, 0, 0), 0.3)
        blok(p, "Podniebienie", (0, 1.31, 1.1), (2.6, 0.05, 1.45), "paszcza", f=0.0)
        for x, dl in ((-1.3, 0.34), (-1.0, 0.2), (-0.7, 0.26), (-0.4, 0.17), (-0.13, 0.22), (0.15, 0.16), (0.42, 0.24), (0.72, 0.18), (1.02, 0.28), (1.3, 0.36)):
            zab(p, "Zab", (x, 1.36, 1.88 - 0.07 * abs(x)), 0.2, dl, "zab", rot=(180, 0, 0), gl=0.14)


def _paszcza(p):
    with p.model("Szczeka"):
        pylon(p, "Zuchwa", (0, 1.04, 1.1), (2.56, 0.46, 1.4), (2.96, 1.6), "skora", przes=(0, 0.04), f=0.1)
        blok(p, "Warga", (0, 1.22, 1.87), (2.7, 0.1, 0.1), "skora_ciemna", f=0.02)
        pylon(p, "Gardlo", (0, 0.86, 1.0), (1.9, 0.18, 1.1), (2.3, 1.3), "brzuch", f=0.04)
        blok(p, "Wnetrze", (0, 1.27, 1.1), (2.6, 0.04, 1.45), "paszcza", f=0.0)
        for x, dl in ((-1.14, 0.46), (-0.55, 0.2), (0.0, 0.14), (0.55, 0.2), (1.14, 0.46)):
            zab(p, "Kiel", (x, 1.2, 1.9 - 0.06 * abs(x)), 0.24, dl, "zab", rot=(6, 0, -x * 9), gl=0.18)
        for zn in (1, -1):
            zab(p, "Kolec brody", (zn * 0.9, 0.96, 1.7), 0.24, 0.2, "guz", rot=(150, 0, zn * 20))
    with p.model("Wole"):
        pylon(p, "Wole", (0, 0.76, 0.98), (1.3, 0.46, 0.8), (1.8, 1.06), "brzuch", f=0.12)
        blok(p, "Wole falda", (0, 0.72, 1.44), (1.2, 0.07, 0.12), "brzuch_cien", f=0.0)


def _lapy(p):
    for s, zn in STRONY:
        with p.model("LapaP" + s):
            belka(p, "Ramie", lu((0.95, 1.12, 0.55), zn), lu((1.2, 0.56, 0.82), zn), 0.66, 0.46, "skora", f=0.08)
            belka(p, "Przedramie", lu((1.2, 0.62, 0.8), zn), lu((1.16, 0.18, 0.92), zn), 0.44, 0.5, "skora_jasna", f=0.06)
            _guz(p, lu((1.42, 0.9, 0.66), zn), 0.34, (0, 0, -zn * 55), 0.24)
        with p.model("DlonP" + s):
            pylon(p, "Dlon", lu((1.2, 0.12, 1.02), zn), (0.74, 0.24, 0.62), (0.52, 0.4), "skora", f=0.05)
            for x, z in ((0.92, 1.38), (1.22, 1.46), (1.52, 1.34)):
                belka(p, "Palec", lu((x * 0.8 + 0.24, 0.11, 1.12), zn), lu((x, 0.09, z), zn), 0.2, 0.16, "skora_jasna", f=0.02)
                zab(p, "Pazur", lu((x, 0.09, z - 0.02), zn), 0.15, 0.3, "zab", rot=(92, (x - 1.22) * 50 * zn, 0))
        with p.model("Udo" + s):
            belka(p, "Udo", lu(O.BIODRO, zn), lu((1.45, 0.78, 0.2), zn), 0.92, 0.6, "skora", f=0.14)
            _guz(p, lu((1.74, 1.0, -0.6), zn), 0.4, (0, 0, -zn * 70), 0.24)
        with p.model("Golen" + s):
            belka(p, "Golen", lu(O.KOLANO, zn), lu(O.PIETA, zn), 0.52, 0.4, "skora_jasna", f=0.07)
            zab(p, "Kolec kolana", lu((1.6, 0.78, 0.22), zn), 0.26, 0.36, "zab", rot=(50, 0, -zn * 40))
        with p.model("Stopa" + s):
            blok(p, "Pieta", lu((1.56, 0.2, -1.0), zn), (0.5, 0.38, 0.46), "skora", f=0.08)
            pylon(p, "Stopa", lu((1.66, 0.09, -0.42), zn), (0.6, 0.18, 1.26), (0.4, 1.0), "skora", rot=(0, zn * 8, 0), f=0.04)
            for x, z in ((1.46, 0.45), (1.74, 0.54), (1.98, 0.4)):
                belka(p, "Palec stopy", lu((x * 0.55 + 0.74, 0.08, 0.0), zn), lu((x, 0.08, z), zn), 0.19, 0.15, "skora_jasna", f=0.02)
                zab(p, "Pazur", lu((x, 0.08, z - 0.02), zn), 0.14, 0.28, "zab", rot=(92, (x - 1.72) * 60 * zn, 0))


def _okno(p, pos, sz, wy, rot, kat):
    """Okno jak ślepie: skośny świecący otwór pod ciężkim nadprożem."""
    with p.uklad(pos=pos, obrot=rot), p.uklad(obrot=(0, 0, kat)):
        blok(p, "Okno rama", (0, 0, 0), (sz + 0.1, wy + 0.1, 0.06), "belka", f=0.01)
        pylon(p, "Okno szyba", (0, 0, 0.04), (sz * 0.72, wy, 0.04), (sz, 0.04), "okno", f=0.0, mat="swiecacy")
        blok(p, "Okno szpros", (-kat * 0.001, 0, 0.07), (0.045, wy, 0.02), "belka", f=0.0)
        blok(p, "Nadproze", (0, wy / 2 + 0.05, 0.07), (sz + 0.18, 0.11, 0.1), "belka", f=0.01)


def _chata(p):
    K = O.KOMIN
    with p.model("Chata"), p.uklad(pos=O.CHATA, obrot=O.CHATA_OBROT), p.uklad(obrot=(-5, 0, 6)):
        blok(p, "Podloga", (0, 0.02, 0), (1.86, 0.12, 1.66), "belka", f=0.03)
        pylon(p, "Sciany", (0, 0.56, 0), (1.3, 1.02, 1.14), (1.58, 1.34), "deska", f=0.03)
        for x in (-1, 1):
            for z in (-1, 1):
                belka(p, "Slup", (x * 0.66, 0.02, z * 0.58), (x * 0.82, 1.14, z * 0.7), 0.15, 0.13, "belka", f=0.02)
        for x, y, rz in ((-0.34, 0.3, 24), (0.4, 0.22, -16)):
            blok(p, "Deska krzywa", (x, y, 0.64), (0.62, 0.13, 0.05), "deska_jasna", rot=(0, 0, rz), f=0.01)
        _okno(p, (-0.34, 0.68, 0.66), 0.42, 0.24, (0, 0, 0), -17)
        _okno(p, (0.34, 0.68, 0.66), 0.42, 0.24, (0, 0, 0), 17)
        _okno(p, (0.75, 0.6, 0.0), 0.36, 0.3, (0, 90, 0), 8)
        blok(p, "Drzwi", (-0.72, 0.4, -0.1), (0.08, 0.72, 0.44), "belka", f=0.02)
        # spiczasty, krzywy dach wiedźmy
        pylon(p, "Dach", (0, 1.34, 0), (2.06, 0.5, 1.84), (1.24, 1.1), "dach", f=0.04)
        pylon(p, "Dach", (0.03, 1.76, -0.02), (1.3, 0.42, 1.16), (0.62, 0.56), "dach_jasny", rot=(0, 7, -3), f=0.03)
        pylon(p, "Dach czubek", (0.1, 2.18, -0.04), (0.68, 0.56, 0.6), (0.06, 0.06), "dach", rot=(0, -6, -9), przes=(0.22, -0.06), f=0.02)
        for x, z in ((1.0, 0.9), (-1.0, 0.9), (1.0, -0.9), (-1.0, -0.9)):
            zab(p, "Rog dachu", (x * 0.94, 1.12, z * 0.94), 0.2, 0.44, "belka", rot=(z * 34, 0, -x * 46))
        for i, (dx, y, w) in enumerate(((0.0, 1.2, 0.46), (-0.05, 1.54, 0.42), (-0.1, 1.85, 0.44))):
            blok(p, "Komin", (K[0] + dx - 0.06, y, K[2]), (w, 0.34, w), "kamien" if i % 2 == 0 else "kamien_ciemny", rot=(0, 12 * i, 6 * (i % 2) - 3), f=0.04)
        blok(p, "Komin wieniec", (K[0] - 0.16, 2.03, K[2]), (0.56, 0.1, 0.56), "kamien_ciemny", rot=(0, 10, 7), f=0.02)
        belka(p, "Latarnia hak", (0.8, 1.14, 0.66), (1.04, 1.0, 0.76), 0.07, 0.06, "belka", f=0.0)
        blok(p, "Latarnia", (1.04, 0.82, 0.76), (0.16, 0.22, 0.16), "okno", f=0.01, mat="swiecacy")
        blok(p, "Latarnia daszek", (1.04, 0.95, 0.76), (0.22, 0.05, 0.22), "belka", f=0.0)
        pylon(p, "Mech dach", (0.62, 1.52, 0.5), (0.5, 0.14, 0.4), (0.26, 0.2), "mech", rot=(22, 0, -32), f=0.02)
