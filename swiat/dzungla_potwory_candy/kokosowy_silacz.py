# -*- coding: utf-8 -*-
"""KOKOSOWY SIŁACZ, runda 3 — goryl-taran. Kości, zaczepy i klipy z `swiat/postacie/kokosowy_silacz.py` bez zmian.

Bardzo szerokie bary i klatka z garbem, mały łeb wciśnięty nisko między barki, potężne przedramiona i pięści
z kokosów, ciężki łuk brwiowy, wąskie bursztynowe ślepia, wyszczerz z kłami z dolnej szczęki.
"""
from swiat.bagno_potwory_candy.groza import belka, blok, brew, pylon, slepia, zab
from swiat.las_potwory_candy.wspolne import STRONY, lu, z_oryginalu
from swiat.postacie import kokosowy_silacz as O

PALETA = {"futro": "AA3A18", "futro_ciemne": "6C2024", "futro_jasne": "DE6014", "skora": "C86C24", "skora_jasna": "E0913C",
          "dlon": "2E1016", "kokos": "8A4410", "kokos_wlokno": "E8B04A", "cien": "14050A", "slep": "FFB400", "slep_jasny": "FFF07A",
          "zab": "F8EBC0", "lisc": "168A46", "liana": "0C5A38", "zloto": "D9940C", "paszcza": "5A0818"}


def zbuduj():
    p = z_oryginalu(O, "Kokosowy Siłacz", PALETA)
    _nogi(p)
    _biodra(p)
    _tulow(p)
    _glowa(p)
    _rece(p)
    _kokosy(p)
    return p


def _nogi(p):
    for s, zn in STRONY:
        with p.model("Udo" + s):
            belka(p, "Udo", lu((0.62, 2.55, -0.02), zn), lu(O.KOLANO, zn), 1.16, 0.9, "futro_ciemne", f=0.16)
        with p.model("Golen" + s):
            belka(p, "Golen", lu(O.KOLANO, zn), lu(O.KOSTKA, zn), 0.94, 0.76, "futro", f=0.14)
            zab(p, "Kepka", lu((1.2, 1.15, 0.2), zn), 0.4, 0.55, "futro_jasne", rot=(0, 0, -zn * 115))
        with p.model("Stopa" + s):
            pylon(p, "Stopa", lu((0.92, 0.22, 0.36), zn), (1.04, 0.44, 1.4), (0.8, 1.0), "dlon", f=0.1)
            for x in (0.62, 0.92, 1.22):
                zab(p, "Pazur", lu((x, 0.16, 1.02), zn), 0.22, 0.34, "zab", rot=(100, 0, 0))


def _biodra(p):
    with p.model("Biodra"):
        pylon(p, "Miednica", (0, 2.6, -0.05), (1.6, 1.0, 1.35), (2.0, 1.55), "futro", f=0.2)
        blok(p, "Pas", (0, 3.02, 0.0), (2.14, 0.34, 1.68), "liana", f=0.08)
        blok(p, "Klamra", (0, 3.0, 0.9), (0.52, 0.52, 0.16), "zloto", rot=(0, 0, 45), f=0.05)
        for x, h in ((-0.7, 0.85), (-0.28, 0.6), (0.28, 0.62), (0.7, 0.88)):
            zab(p, "Lisc pasa", (x, 2.9, 0.84), 0.46, h, "lisc", rot=(180, 0, x * 12), gl=0.14)


def _tulow(p):
    with p.model("Tulow"):
        pylon(p, "Brzuch", (0, 3.65, 0.08), (1.9, 1.4, 1.55), (2.8, 1.85), "futro_ciemne", f=0.26)
        pylon(p, "Klatka", (0, 5.0, 0.0), (3.1, 1.7, 2.1), (4.4, 2.3), "futro", rot=(8, 0, 0), f=0.36)
        for zn in (1, -1):
            pylon(p, "Piers", (zn * 0.92, 4.9, 1.1), (1.5, 1.25, 0.55), (1.76, 0.36), "skora", rot=(8, zn * 6, zn * 7), f=0.14)
            for y, w in ((3.98, 0.66), (3.45, 0.56)):
                blok(p, "Brzuch kostka", (zn * w * 0.55, y, 0.93 + (y - 3.45) * 0.14), (w, 0.44, 0.3), "skora", rot=(6, 0, -zn * 4), f=0.08)
            # ogromne bary ponad łbem
            pylon(p, "Bark", (zn * 2.2, 5.75, -0.05), (1.9, 1.45, 2.1), (1.25, 1.4), "futro", rot=(0, 0, -zn * 16), f=0.34)
            pylon(p, "Bark grzywa", (zn * 2.0, 6.42, -0.3), (1.6, 0.5, 1.6), (0.8, 0.9), "futro_jasne", rot=(0, 0, -zn * 14), f=0.1)
            for dx, dz, h, k in ((0.3, -0.1, 0.62, 30), (0.82, -0.35, 0.55, 55), (-0.2, -0.55, 0.55, 8)):
                zab(p, "Kepka barku", (zn * (2.1 + dx), 6.4, dz), 0.52, h, "futro_ciemne", rot=(-20, 0, -zn * k))
        pylon(p, "Garb", (0, 6.05, -0.72), (3.0, 1.35, 1.5), (1.7, 0.8), "futro_ciemne", przes=(0, -0.15), f=0.3)
        pylon(p, "Siwy grzbiet", (0, 5.5, -1.3), (2.0, 1.5, 0.45), (1.6, 0.25), "futro_jasne", rot=(-8, 0, 0), f=0.08)
        for x, h in ((-0.7, 0.55), (0.0, 0.75), (0.7, 0.55)):
            zab(p, "Grzywa garbu", (x, 6.6, -0.85), 0.56, h, "futro_jasne", rot=(-34, 0, -x * 26))


def _glowa(p):
    with p.model("Glowa"):
        pylon(p, "Czaszka", (0, 5.82, 1.18), (1.42, 1.02, 1.2), (1.02, 0.86), "futro_ciemne", przes=(0, -0.14), f=0.16)
        blok(p, "Twarz", (0, 5.72, 1.78), (1.24, 0.7, 0.22), "cien", f=0.05)
        slepia(p, 0.35, 5.79, 1.93, 0.5, 0.21, "slep", "slep_jasny", "cien", kat=20, ob=8)
        brew(p, 0.4, 6.09, 1.88, (0.82, 0.32, 0.6), "futro", kat=23, ob=10, f=0.06)
        pylon(p, "Nos", (0, 5.54, 2.02), (0.66, 0.34, 0.42), (0.34, 0.26), "skora", przes=(0, -0.05), f=0.04)
        for zn in (1, -1):
            blok(p, "Nozdrze", (zn * 0.14, 5.55, 2.22), (0.14, 0.09, 0.06), "cien", rot=(0, 0, zn * 26), f=0.0)
            pylon(p, "Policzek", (zn * 0.68, 5.5, 1.55), (0.34, 0.62, 0.72), (0.46, 0.5), "skora", rot=(0, zn * 12, zn * 8), f=0.07)
            zab(p, "Ucho", (zn * 0.66, 6.0, 0.9), 0.36, 0.45, "skora", rot=(-10, 0, -zn * 68), gl=0.2)
            zab(p, "Kiel gorny", (zn * 0.3, 5.44, 2.02), 0.17, 0.26, "zab", rot=(180, 0, 0))
        for x, h, k in ((-0.24, 0.42, 20), (0.02, 0.56, 0), (0.28, 0.4, -24)):
            zab(p, "Czub", (x, 6.24, 0.95), 0.34, h, "futro_jasne", rot=(-30, 0, k))
    with p.model("Szczeka"):
        pylon(p, "Zuchwa", (0, 5.08, 1.66), (0.98, 0.42, 0.86), (1.24, 1.02), "skora", f=0.08)
        blok(p, "Paszcza", (0, 5.3, 1.86), (0.94, 0.14, 0.5), "paszcza", f=0.0)
        for zn in (1, -1):
            zab(p, "Kiel", (zn * 0.46, 5.18, 2.14), 0.22, 0.54, "zab", rot=(8, 0, -zn * 10))
        for x in (-0.16, 0.16):
            zab(p, "Zab dolny", (x, 5.28, 2.12), 0.13, 0.17, "zab")


def _rece(p):
    for s, zn in STRONY:
        with p.model("Ramie" + s):
            belka(p, "Ramie", lu((1.95, 5.5, 0.08), zn), lu(O.LOKIEC, zn), 1.35, 1.0, "futro_ciemne", f=0.24)
        with p.model("Przedramie" + s):
            blok(p, "Lokiec", lu((2.28, 3.75, 0.3), zn), (1.0, 0.86, 1.0), "futro_ciemne", rot=(0, 20, 0), f=0.16)
            zab(p, "Kepka lokcia", lu((2.45, 3.9, -0.1), zn), 0.55, 0.8, "futro_jasne", rot=(-120, 0, -zn * 20))
            pylon(p, "Przedramie", lu((2.36, 3.16, 0.48), zn), (1.6, 1.3, 1.55), (1.0, 1.0), "futro", rot=(-9, 0, zn * 4), f=0.24)
            blok(p, "Karwasz", lu((2.38, 2.72, 0.53), zn), (1.68, 0.34, 1.62), "liana", rot=(-9, 0, zn * 4), f=0.07)
            for dx in (-0.5, 0.0, 0.5):
                zab(p, "Lisc karwasza", lu((2.38 + dx, 2.82, 1.33), zn), 0.38, 0.5, "lisc", rot=(10, 0, -dx * 40 * zn), gl=0.1)
        with p.model("Dlon" + s):
            pylon(p, "Piesc", lu((2.42, 2.12, 0.66), zn), (1.36, 0.6, 1.3), (1.1, 1.1), "dlon", f=0.16)
            for x in (1.98, 2.3, 2.62, 2.94):
                blok(p, "Palec", lu((x, 1.68, 1.54), zn), (0.29, 0.66, 0.36), "dlon", rot=(16, 0, 0), f=0.07)
                zab(p, "Knykiec", lu((x, 2.0, 1.56), zn), 0.22, 0.34, "zab", rot=(66, 0, 0))
            blok(p, "Kciuk", lu((1.62, 1.66, 0.98), zn), (0.34, 0.66, 0.46), "dlon", rot=(0, 0, zn * 16), f=0.08)


def _kokosy(p):
    for s, zn in STRONY:
        with p.model("Kokos" + s):
            c = lu((O.KOKOS[0] + 0.02, O.KOKOS[1] - 0.06, O.KOKOS[2]), zn)
            p.kula("Kokos", c, (1.6, 1.46, 1.6), "kokos", segm=8, dokladnie=True)
            for ry in (-50, 10, 70):
                with p.uklad(pos=c, obrot=(0, ry, 0)):
                    p.rura("Wlokno", [(0, -0.56, 0.6), (0, 0, 0.82), (0, 0.5, 0.62)], 0.055, "kokos_wlokno", segm=4, gest=1)
            for x, y, z in ((0.82, -0.1, 0.0), (0.62, -0.45, -0.35), (0.62, 0.2, -0.5)):
                zab(p, "Kokos kolec", (c[0] + zn * x * 0.82, c[1] + y, c[2] + z), 0.3, 0.42, "zab", rot=(z * 40, 0, -zn * (90 - y * 60)))
