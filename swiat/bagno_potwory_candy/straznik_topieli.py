# -*- coding: utf-8 -*-
"""STRAŻNIK TOPIELI, runda 3 — finałowy boss Bagna. Kości, zaczepy i klipy z `swiat/postacie/straznik_topieli.py`.

Trapezowy tors na wąskich biodrach, ogromne bary z korzeniami-rogami i pięści-kłody, łeb nisko i w przód, przewrócona
łódź ułożona dziobem do przodu jak kaptur (wąskie ślepia w jej cieniu), latarnia w piersi jako żarzące się serce za
żebrami z korzeni, brew w V, szczęka z drewnianych kłów, broda z ciemnych glonów.
"""
from swiat.bagno_potwory_candy.groza import belka, blok, brew, pylon, slepia, zab, zyla
from swiat.las_potwory_candy.wspolne import STRONY, lu, z_oryginalu
from swiat.postacie import straznik_topieli as O

PALETA = {"kora": "8C3C14", "kora_jasna": "BE5E1C", "kora_ciemna": "4A1C14", "cien": "170A10", "mokre": "0E5A52", "mokre_jasne": "17867A",
          "mech": "22A04A", "mech_ciemny": "0F6A3C", "glon": "0C5040", "glon_jasny": "128060", "lodz": "A8541A", "lodz_ciemna": "5A2410",
          "farba": "0FB8B0", "zar": "B4FF14", "zar_jasny": "E4FF5A", "zab": "F0D894", "trzcina": "C89A3C", "palka": "5A2616"}


def zbuduj():
    p = z_oryginalu(O, "Strażnik Topieli", PALETA)
    _nogi(p)
    _biodra(p)
    _tulow(p)
    _latarnia(p)
    _glowa(p)
    _lodz(p)
    _rece(p)
    return p


def _nogi(p):
    for s, zn in STRONY:
        with p.model("Noga" + s):
            belka(p, "Udo", lu((1.4, 4.9, 0.0), zn), lu((1.75, 2.5, 0.12), zn), 1.7, 1.55, "kora", f=0.2)
            pylon(p, "Golen", lu((1.82, 1.8, 0.16), zn), (2.5, 2.1, 2.4), (1.7, 1.7), "kora_ciemna", rot=(0, zn * 8, 0), f=0.24)
            pylon(p, "Nagolennik", lu((1.8, 2.3, 1.25), zn), (1.5, 1.5, 0.5), (0.7, 0.3), "kora_jasna", rot=(8, 0, -zn * 4), f=0.08)
            zab(p, "Kolec kolana", lu((2.1, 2.9, 1.3), zn), 0.6, 1.1, "zab", rot=(52, 0, -zn * 24))
        with p.model("Stopa" + s):
            pylon(p, "Stopa", lu((1.85, 0.5, 0.55), zn), (2.7, 1.0, 3.0), (1.9, 2.0), "mokre", rot=(0, zn * 8, 0), f=0.18)
            for x, ry in ((1.05, -20), (1.95, 8), (2.8, 38)):
                belka(p, "Korzen palca", lu((x * 0.6 + 0.75, 0.55, 1.4), zn), lu((x, 0.3, 2.3), zn), 0.66, 0.46, "kora_jasna", f=0.05)
                zab(p, "Szpon", lu((x, 0.32, 2.2), zn), 0.42, 0.8, "zab", rot=(100, ry * zn, 0))


def _biodra(p):
    with p.model("Biodra"):
        pylon(p, "Miednica", (0, 4.95, 0.1), (3.4, 1.9, 2.6), (3.9, 2.9), "kora_ciemna", f=0.22)
        blok(p, "Pas", (0, 5.85, 0.15), (4.1, 0.6, 3.1), "kora", f=0.12)
        pylon(p, "Klamra", (0, 5.6, 1.75), (0.8, 1.1, 0.4), (1.3, 0.4), "kora_jasna", f=0.08)
        blok(p, "Klamra zar", (0, 5.6, 1.98), (0.3, 0.46, 0.1), "zar", rot=(0, 0, 45), f=0.0, mat="swiecacy")
        for x, z, ry, h in ((-1.7, 1.55, -22, 1.9), (-0.9, 1.75, -6, 2.4), (0.9, 1.75, 6, 2.2), (1.7, 1.55, 22, 2.0), (-2.05, 0.4, -88, 1.7),
                            (2.05, 0.3, 90, 1.8), (-1.3, -1.35, 190, 2.0), (0.0, -1.5, 180, 2.3), (1.3, -1.35, 170, 1.9)):
            zab(p, "Glon", (x, 5.65, z), 0.95, h, "glon" if int(h * 10) % 2 else "glon_jasny", rot=(180, ry, 0), gl=0.3)


def _korzen(p, a, b, c, g, kolor="kora_jasna"):
    belka(p, "Korzen", a, b, g, g * 0.85, kolor, f=0.04)
    belka(p, "Korzen", b, c, g * 0.85, g * 0.55, kolor, f=0.04)


def _tulow(p):
    with p.model("Tulow"):
        pylon(p, "Brzuch", (0, 7.05, 0.3), (3.5, 2.7, 2.7), (5.0, 3.4), "kora_ciemna", f=0.3)
        for y, w in ((6.5, 2.7), (7.35, 3.3)):
            blok(p, "Plyta brzucha", (0, y, 1.85 + (y - 6.5) * 0.3), (w, 0.62, 0.5), "kora", rot=(10, 0, 0), f=0.1)
        pylon(p, "Piers", (0, 9.6, 0.25), (5.2, 3.2, 3.5), (8.0, 3.8), "kora", f=0.36)
        pylon(p, "Garb", (0, 11.8, -0.55), (7.0, 1.6, 2.9), (4.4, 1.6), "kora_ciemna", przes=(0, -0.35), f=0.3)
        # serce: ciemna jama, piersiowe płyty i żebra z korzeni na latarni
        blok(p, "Wneka", (0, 9.05, 1.92), (2.9, 3.0, 0.3), "cien", f=0.1)
        for zn in (1, -1):
            pylon(p, "Plyta piersi", (zn * 2.5, 10.1, 1.95), (2.2, 2.3, 0.75), (2.5, 0.5), "kora_jasna", rot=(0, zn * 10, zn * 7), f=0.18)
            for y0, y1, y2 in ((10.55, 10.1, 9.95), (9.3, 8.95, 9.1), (8.05, 8.0, 8.4)):
                _korzen(p, (zn * 1.95, y0, 1.95), (zn * 1.2, y1, 2.95), (zn * 0.55, y2, 2.9), 0.42, "kora_jasna")
            zyla(p, [(zn * 1.7, 9.0, 2.15), (zn * 2.4, 8.55, 2.15), (zn * 2.3, 8.1, 2.1), (zn * 2.85, 7.6, 1.85)], 0.11, "zar")
            zyla(p, [(zn * 1.9, 10.6, 2.35), (zn * 2.6, 10.25, 2.4), (zn * 3.0, 10.7, 2.3), (zn * 3.6, 10.45, 2.1)], 0.1, "zar")
            # korzenie-rogi nad barkami
            _korzen(p, (zn * 2.6, 11.6, -0.7), (zn * 4.0, 13.3, -1.2), (zn * 4.2, 15.0, -0.7), 0.95, "kora")
            zab(p, "Rog", (zn * 4.2, 14.8, -0.72), 0.6, 1.0, "zab", rot=(16, 0, -zn * 8))
            _korzen(p, (zn * 3.0, 11.3, -0.4), (zn * 4.9, 12.6, -0.9), (zn * 5.8, 14.0, -0.6), 0.66, "kora")
            zab(p, "Rog", (zn * 5.75, 13.85, -0.62), 0.42, 0.85, "zab", rot=(10, 0, -zn * 28))
            pylon(p, "Mech bary", (zn * 2.5, 12.45, -0.25), (2.2, 0.55, 2.0), (1.4, 1.2), "mech_ciemny", rot=(0, 0, -zn * 14), f=0.14)
            for dx, dl in ((-0.5, 1.4), (0.3, 1.9), (0.95, 1.1)):
                zab(p, "Glon barku", (zn * (3.0 + dx), 12.3, 0.95), 0.6, dl, "glon_jasny", rot=(180, 0, 0), gl=0.22)
        for x, y, z, k in ((0.0, 12.3, -1.25, 0), (-1.4, 12.1, -1.35, 22), (1.4, 12.1, -1.35, -22), (0.0, 10.6, -1.3, 0)):
            zab(p, "Kolec grzbietu", (x, y, z), 0.9, 1.15, "kora_jasna", rot=(-52, 0, k))
        for x, y, w, h in ((1.4, 9.6, 2.0, 1.4), (-1.6, 8.0, 1.6, 1.2), (0.3, 11.0, 2.6, 1.0)):
            blok(p, "Mech plecy", (x, y, -1.62), (w, h, 0.4), "mech_ciemny", rot=(0, 0, x * 8), f=0.12)


def _latarnia(p):
    x, y, z = O.SWIATLO
    with p.model("Latarnia"):
        belka(p, "Uchwyt", (x, 9.7, z - 0.15), (x, 10.35, z - 0.5), 0.2, 0.2, "kora_ciemna", f=0.0)
        pylon(p, "Serce", (x, y + 0.42, z + 0.05), (1.7, 0.86, 0.95), (0.9, 0.55), "zar", f=0.1, mat="swiecacy")
        pylon(p, "Serce", (x, y - 0.44, z + 0.05), (0.7, 0.9, 0.45), (1.7, 0.95), "zar", f=0.1, mat="swiecacy")
        blok(p, "Serce jadro", (x, y + 0.1, z + 0.55), (0.46, 0.46, 0.12), "zar_jasny", rot=(0, 0, 45), f=0.04, mat="swiecacy")
        blok(p, "Daszek", (x, y + 0.95, z), (1.5, 0.22, 1.05), "kora_ciemna", f=0.05)
        for dx in (-0.45, 0.45):
            belka(p, "Pret", (x + dx * 1.3, y + 0.9, z + 0.52), (x + dx * 0.4, y - 0.95, z + 0.52), 0.14, 0.12, "kora_ciemna", f=0.0)


def _glowa(p):
    with p.model("Glowa"):
        pylon(p, "Leb", (0, 12.0, 2.15), (2.6, 2.3, 2.3), (3.2, 2.4), "kora_ciemna", f=0.24)
        blok(p, "Twarz cien", (0, 12.12, 3.28), (2.66, 1.0, 0.2), "cien", f=0.04)
        slepia(p, 0.76, 12.12, 3.6, 1.14, 0.45, "zar", "zar_jasny", "cien", kat=21, ob=8)
        brew(p, 0.86, 12.66, 3.48, (1.62, 0.52, 1.0), "kora", kat=24, ob=8, f=0.1)
        pylon(p, "Nos", (0, 11.78, 3.45), (0.72, 0.8, 0.56), (0.3, 0.3), "kora_jasna", przes=(0, -0.08), f=0.05)
        for zn in (1, -1):
            pylon(p, "Policzek", (zn * 1.42, 11.6, 2.85), (0.8, 1.2, 1.1), (1.05, 0.7), "kora", rot=(0, 0, zn * 6), f=0.12)
        blok(p, "Paszcza", (0, 11.25, 2.85), (2.2, 0.5, 1.0), "cien", f=0.04)
        blok(p, "Gardlo zar", (0, 11.22, 3.3), (1.3, 0.22, 0.14), "zar", f=0.0, mat="swiecacy")
        for x, dl in ((-0.95, 0.56), (-0.55, 0.34), (-0.18, 0.44), (0.2, 0.3), (0.56, 0.42), (0.95, 0.6)):
            zab(p, "Zab", (x, 11.5, 3.42), 0.34, dl, "zab", rot=(180, 0, 0), gl=0.22)
    with p.model("Broda"):
        pylon(p, "Zuchwa", (0, 10.72, 2.5), (2.2, 0.72, 1.7), (2.9, 2.0), "kora", f=0.14)
        for x, dl, g in ((-1.2, 0.95, 0.46), (-0.52, 0.42, 0.3), (0.52, 0.42, 0.3), (1.2, 0.95, 0.46)):
            zab(p, "Kiel", (x, 10.98, 3.4), g, dl, "zab", rot=(10, 0, -x * 10))
        for x, dl, k in ((-1.15, 0.8, "glon"), (-0.62, 0.62, "glon_jasny"), (0.66, 0.7, "glon_jasny"), (1.2, 0.9, "glon")):
            zab(p, "Glon brody", (x, 10.5, 3.2), 0.5, dl, k, rot=(180, 0, x * 7), gl=0.2)


def _lodz(p):
    """Łódź do góry dnem, dziobem w przód nad oczami — zamiast kapelusza długi, ostry kaptur z kilem."""
    with p.model("Lodz"), p.uklad(pos=(0, 13.25, 1.3), obrot=(9, 0, 0)):
        for zn in (1, -1):
            # burty jako dwie pochyłe deski zbiegające się w dziób
            p.warstwy("Burta", (zn * 1.2, 0.0, 0.0), [(-0.16, -2.6), (0.16, -2.6), (0.16, 0.9), (-zn * 1.1, 3.2), (-zn * 1.34, 3.05), (-0.16, 0.9)],
                      [(-0.55, 1.0), (0.55, 0.92)], "lodz", "matowy", rot=(0, 0, zn * 26))
            belka(p, "Pas farby", (zn * 1.62, -0.42, -2.5), (zn * 1.62, -0.42, 1.0), 0.22, 0.22, "farba", f=0.0)
            belka(p, "Pas farby", (zn * 1.62, -0.42, 0.95), (zn * 0.2, -0.3, 3.15), 0.22, 0.16, "farba", f=0.0)
        pylon(p, "Dno", (0, 0.62, -0.75), (2.4, 0.4, 3.7), (1.3, 3.3), "lodz_ciemna", f=0.06)
        pylon(p, "Dno dziobu", (0, 0.56, 1.75), (1.9, 0.32, 1.5), (0.2, 1.3), "lodz_ciemna", przes=(0, 0.25), f=0.04)
        belka(p, "Kil", (0, 0.95, -2.4), (0, 0.9, 1.7), 0.36, 0.34, "kora_ciemna", f=0.02)
        belka(p, "Stewa", (0, 0.9, 1.65), (0, 0.15, 3.25), 0.4, 0.24, "kora_ciemna", f=0.02)
        zab(p, "Dziob", (0, 0.3, 3.1), 0.46, 0.8, "zab", rot=(62, 0, 0))
        blok(p, "Pawez", (0, 0.0, -2.62), (2.9, 1.3, 0.26), "lodz_ciemna", rot=(14, 0, 0), f=0.05)
        for z, h in ((-1.9, 0.6), (-0.7, 0.75), (0.5, 0.6)):
            zab(p, "Zebro kila", (0, 1.05, z), 0.4, h, "lodz", rot=(-34, 0, 0), gl=0.7)
        belka(p, "Wioslo", (-0.9, 0.6, -1.0), (-2.3, 1.1, -3.4), 0.24, 0.22, "lodz", f=0.0)
        pylon(p, "Pioro wiosla", (-2.55, 1.2, -3.85), (0.7, 1.1, 0.2), (0.4, 0.2), "lodz_ciemna", rot=(-60, 30, 0), f=0.03)


def _rece(p):
    for s, zn in STRONY:
        with p.model("Ramie" + s):
            pylon(p, "Bark", lu((4.15, 10.7, 0.25), zn), (2.4, 2.5, 3.0), (3.3, 3.4), "kora", rot=(0, 0, -zn * 16), f=0.34)
            pylon(p, "Bark plyta", lu((4.6, 12.2, 0.2), zn), (2.8, 0.8, 3.0), (1.6, 2.0), "kora_jasna", rot=(0, 0, -zn * 22), f=0.18)
            for x, y, z, dl, g, k in ((5.0, 12.5, 0.9, 1.5, 0.9, 30), (5.5, 12.2, -0.5, 1.2, 0.75, 52), (3.9, 12.6, -0.6, 1.1, 0.7, 6)):
                zab(p, "Kolec barku", lu((x, y, z), zn), g, dl, "zab", rot=(z * 14, 0, -zn * k))
            belka(p, "Ramie", lu((4.05, 10.0, 0.4), zn), lu(O.LOKIEC, zn), 1.5, 1.35, "kora_ciemna", f=0.2)
        with p.model("Przedramie" + s):
            blok(p, "Lokiec", lu(O.LOKIEC, zn), (1.8, 1.4, 1.8), "kora", rot=(0, 25, 0), f=0.2)
            zab(p, "Kolec lokcia", lu((4.4, 7.2, 0.1), zn), 0.8, 1.5, "zab", rot=(-118, 0, 0))
            belka(p, "Przedramie", lu((4.22, 6.9, 0.95), zn), lu((4.32, 4.35, 1.28), zn), 1.6, 2.35, "kora_jasna", f=0.26)
            _korzen(p, lu((3.6, 6.8, 1.6), zn), lu((3.85, 5.6, 2.35), zn), lu((3.6, 4.5, 2.4), zn), 0.55, "kora")
            _korzen(p, lu((4.9, 6.9, 1.4), zn), lu((5.55, 5.8, 1.5), zn), lu((5.45, 4.5, 2.0), zn), 0.55, "kora")
            zyla(p, [lu((4.4, 6.5, 2.05), zn), lu((4.1, 5.9, 2.25), zn), lu((4.5, 5.4, 2.4), zn), lu((4.25, 4.8, 2.55), zn)], 0.11, "zar")
        with p.model("Dlon" + s):
            pylon(p, "Piesc", lu((4.45, 3.3, 1.55), zn), (2.3, 2.2, 2.4), (2.7, 2.6), "mokre", f=0.34)
            blok(p, "Mankiet", lu((4.35, 4.25, 1.35), zn), (2.75, 0.56, 2.6), "kora_ciemna", f=0.1)
            for x in (3.6, 4.2, 4.8, 5.35):
                blok(p, "Kostka", lu((x, 2.85, 2.82), zn), (0.54, 0.8, 0.5), "mokre_jasne", rot=(16, 0, 0), f=0.09)
                zab(p, "Kolec kostki", lu((x, 3.2, 2.98), zn), 0.4, 0.72, "zab", rot=(62, 0, 0))
            pylon(p, "Kciuk", lu((3.15, 3.0, 2.4), zn), (0.66, 1.2, 0.8), (0.4, 0.4), "mokre_jasne", rot=(30, 0, zn * 22), f=0.07)
