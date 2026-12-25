# -*- coding: utf-8 -*-
"""KOKOSOWY SIŁACZ, runda 4 — goryl-taran. Kości, zaczepy i klipy z `swiat/postacie/kokosowy_silacz.py` bez zmian.

Bardzo szerokie bary i klatka z garbem, mały łeb wciśnięty nisko między barki, potężne przedramiona i pięści
z kokosów, ciężki łuk brwiowy, wąskie bursztynowe ślepia, dwa kły z dolnej szczęki; futro w dużych tępych płatach.
"""
from swiat.bagno_potwory_candy.groza import belka, blok, brew, pylon, slepia, zab
from swiat.las_potwory_candy.wspolne import STRONY, lu, z_oryginalu
from swiat.postacie import kokosowy_silacz as O

# Barwy starego goryla (Paweł 25.12.2026: „zmiana barw goryla na stare brązowe, model zostaje”): wartości z `O.PALETA`.
PALETA = {"futro": "5C3A22", "futro_ciemne": "432817", "futro_jasne": "70482A", "skora": "B07A44", "skora_jasna": "D9A066",
          "dlon": "3B2618", "kokos": "A06A36", "kokos_wlokno": "D2A46A", "cien": "0E0814", "slep": "FFB400", "slep_jasny": "FFF07A",
          "zab": "F4EEDC", "lisc": "2FA34A", "liana": "1F7A36", "zloto": "F2B030", "paszcza": "5A0818"}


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
        with p.model("Stopa" + s):
            pylon(p, "Stopa", lu((0.92, 0.22, 0.36), zn), (1.04, 0.44, 1.4), (0.8, 1.0), "dlon", f=0.1)
            for x in (0.62, 0.92, 1.22):
                blok(p, "Palec stopy", lu((x, 0.16, 1.08), zn), (0.27, 0.26, 0.3), "skora_jasna", f=0.08)


def _biodra(p):
    with p.model("Biodra"):
        pylon(p, "Miednica", (0, 2.6, -0.05), (1.6, 1.0, 1.35), (2.0, 1.55), "futro", f=0.2)
        blok(p, "Pas", (0, 3.02, 0.0), (2.14, 0.34, 1.68), "liana", f=0.08)
        blok(p, "Klamra", (0, 3.0, 0.9), (0.52, 0.52, 0.16), "zloto", rot=(0, 0, 45), f=0.05)
        for x, h in ((-0.6, 0.72), (0.0, 0.56), (0.6, 0.74)):
            pylon(p, "Lisc pasa", (x, 2.86 - h / 2.0, 0.89), (0.26, h, 0.12), (0.62, 0.14), "lisc", rot=(0, 0, x * 14), f=0.05)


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
            # futro: drugi i trzeci płat, tępe i zaokrąglone
            blok(p, "Plat barku", (zn * 2.72, 5.9, -0.15), (1.0, 0.8, 1.8), "futro_ciemne", rot=(0, 0, -zn * 30), f=0.3)
            blok(p, "Plat karku", (zn * 1.05, 6.52, -0.45), (1.2, 0.56, 1.3), "futro", rot=(-10, 0, -zn * 16), f=0.24)
        pylon(p, "Garb", (0, 6.05, -0.72), (3.0, 1.35, 1.5), (1.7, 0.8), "futro_ciemne", przes=(0, -0.15), f=0.3)
        pylon(p, "Siwy grzbiet", (0, 5.5, -1.3), (2.0, 1.5, 0.45), (1.6, 0.25), "futro_jasne", rot=(-8, 0, 0), f=0.08)


def _glowa(p):
    with p.model("Glowa"):
        pylon(p, "Czaszka", (0, 5.82, 1.18), (1.42, 1.02, 1.2), (1.02, 0.86), "futro", przes=(0, -0.14), f=0.2)
        # kopulasty czub czaszki — znak goryla
        pylon(p, "Czub", (0, 6.48, 0.96), (0.96, 0.46, 0.96), (0.46, 0.5), "futro_ciemne", przes=(0, -0.1), f=0.14)
        blok(p, "Twarz", (0, 5.72, 1.78), (1.24, 0.7, 0.22), "cien", f=0.05)
        slepia(p, 0.35, 5.79, 1.93, 0.5, 0.21, "slep", "slep_jasny", "cien", kat=18, ob=8)
        brew(p, 0.4, 6.09, 1.9, (0.84, 0.34, 0.62), "futro_ciemne", kat=19, ob=10, f=0.1)
        # szeroki płaski nos i wysunięty, jaśniejszy pysk
        pylon(p, "Pysk", (0, 5.42, 1.92), (1.06, 0.42, 0.6), (0.8, 0.46), "skora_jasna", f=0.14)
        blok(p, "Nos", (0, 5.54, 2.2), (0.66, 0.24, 0.2), "skora", f=0.08)
        for zn in (1, -1):
            blok(p, "Nozdrze", (zn * 0.16, 5.53, 2.31), (0.18, 0.12, 0.06), "cien", rot=(0, 0, zn * 20), f=0.02)
            pylon(p, "Policzek", (zn * 0.68, 5.5, 1.55), (0.34, 0.62, 0.72), (0.46, 0.5), "skora", rot=(0, zn * 12, zn * 8), f=0.1)
            p.kula("Ucho", (zn * 0.76, 5.9, 1.0), (0.24, 0.46, 0.4), "skora", segm=8)
    with p.model("Szczeka"):
        pylon(p, "Zuchwa", (0, 5.08, 1.66), (0.98, 0.42, 0.86), (1.24, 1.02), "skora", f=0.1)
        blok(p, "Paszcza", (0, 5.3, 1.86), (0.94, 0.14, 0.5), "paszcza", f=0.0)
        for zn in (1, -1):
            zab(p, "Kiel", (zn * 0.45, 5.18, 2.14), 0.24, 0.52, "zab", rot=(8, 0, -zn * 8))


def _rece(p):
    for s, zn in STRONY:
        with p.model("Ramie" + s):
            belka(p, "Ramie", lu((1.95, 5.5, 0.08), zn), lu(O.LOKIEC, zn), 1.35, 1.0, "futro_ciemne", f=0.24)
        with p.model("Przedramie" + s):
            blok(p, "Lokiec", lu((2.28, 3.75, 0.3), zn), (1.0, 0.86, 1.0), "futro_ciemne", rot=(0, 20, 0), f=0.16)
            blok(p, "Plat lokcia", lu((2.42, 3.82, -0.06), zn), (0.86, 0.7, 0.62), "futro", rot=(-30, 0, -zn * 20), f=0.24)
            pylon(p, "Przedramie", lu((2.36, 3.16, 0.48), zn), (1.6, 1.3, 1.55), (1.0, 1.0), "futro", rot=(-9, 0, zn * 4), f=0.24)
            blok(p, "Karwasz", lu((2.38, 2.72, 0.53), zn), (1.68, 0.34, 1.62), "liana", rot=(-9, 0, zn * 4), f=0.07)
            for dx in (-0.36, 0.36):
                pylon(p, "Lisc karwasza", lu((2.38 + dx * 1.1, 3.04, 1.34), zn), (0.52, 0.56, 0.14), (0.22, 0.12), "lisc", rot=(-6, 0, -dx * 36 * zn), f=0.05)
        with p.model("Dlon" + s):
            pylon(p, "Piesc", lu((2.42, 2.12, 0.66), zn), (1.36, 0.6, 1.3), (1.1, 1.1), "dlon", f=0.16)
            for x in (1.98, 2.3, 2.62, 2.94):
                blok(p, "Palec", lu((x, 1.92, 1.5), zn), (0.29, 0.44, 0.34), "dlon", rot=(16, 0, 0), f=0.1)
            blok(p, "Kciuk", lu((1.62, 1.66, 0.98), zn), (0.34, 0.66, 0.46), "dlon", rot=(0, 0, zn * 16), f=0.08)


def _kokosy(p):
    for s, zn in STRONY:
        with p.model("Kokos" + s):
            c = lu((O.KOKOS[0] + 0.02, O.KOKOS[1] - 0.06, O.KOKOS[2]), zn)
            p.kula("Kokos", c, (1.6, 1.46, 1.6), "kokos", segm=8, dokladnie=True)
            for ry in (-50, 10, 70):
                with p.uklad(pos=c, obrot=(0, ry, 0)):
                    p.rura("Wlokno", [(0, -0.56, 0.6), (0, 0, 0.82), (0, 0.5, 0.62)], 0.055, "kokos_wlokno", segm=4, gest=1)
