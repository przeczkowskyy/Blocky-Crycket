# -*- coding: utf-8 -*-
"""SCARAB ROLLER (Skarabeusz Kulacz) — zwykły potwór Pustyni, Wojownik, Rolling Dunes 45–51. SZKIC, wersja 3 (rodzina Strażnika).

Sylwetka: niski bazaltowy żuk, na grzbiecie dwie ciosane, schodkowe płyty jak kamienny amulet (złoty rant, turkusowa
inkrustacja), w szczelinie między nimi i pod rantem żar; masywny róg z przodu. Przednią łapą trzyma kulę zbitego
piaskowca z wbitymi odłamkami ruin.

Kości (bez zmian): Root > Cialo > {Glowa > {CzulekL, CzulekP}, PancerzL, PancerzP, NogaP/S/T + L/P}, Root > Kula.
"""
from swiat.pustynia_potwory.kamien import KAMIEN, belka, blok, brwi, odb, pylon, romb, rysa, slepia
from swiat.pustynia_potwory.ksztalty import STRONY, Stwor, lu, na_el

ID, NAZWA, ROLA = "skarabeusz_kulacz", "Scarab Roller", "Warrior · toughest shell"
PALETA = dict(KAMIEN, kula="D2914C")
KULA = ((-2.35, 1.55, 1.95), (3.0, 3.0, 3.0))
PLYTA = [(0.1, 0.62), (1.0, 0.55), (1.66, -0.15), (1.74, -1.2), (1.2, -2.15), (0.1, -2.6)]


def zbuduj():
    p = Stwor(ID, NAZWA, PALETA)
    p.kosc("Cialo", "Root", (0, 1.6, 0), dl=0.8)
    p.kosc("Glowa", "Cialo", (0, 1.6, 1.35), dl=0.5)
    for s, zn in STRONY:
        p.kosc("Czulek" + s, "Glowa", lu((0.5, 2.2, 2.0), zn), dl=0.4)
        p.kosc("Pancerz" + s, "Cialo", lu((0.15, 2.7, 0.55), zn), dl=0.6)
        for n, st in (("P", (0.95, 1.25, 1.0)), ("S", (1.15, 1.2, 0.0)), ("T", (1.05, 1.2, -1.0))):
            p.kosc("Noga" + n + s, "Cialo", lu(st, zn), dl=0.4)
    p.kosc("Kula", "Root", KULA[0], dl=0.6)

    with p.model("Cialo"):
        pylon(p, "Tulow", (0, 1.2, -0.75), (2.0, 0.95, 3.0), (2.7, 3.3), "bazalt")
        # żar pod pancerzem: pasek pod rantem i szczelina między płytami
        p.warstwy("Zar", (0, 0, 0), odb(PLYTA, 1) + odb(PLYTA, -1)[::-1], [(1.62, 0.9), (2.0, 0.9)], "zar", "swiecacy")
        blok(p, "Zar szczelina", (0, 2.45, -0.95), (0.16, 1.1, 2.9), "zar", f=0.0, mat="swiecacy")
        for s, zn in STRONY:
            for x, z, r in ((1.5, -0.2, 8), (1.55, -1.1, -6), (1.15, -1.95, -40)):
                blok(p, "Zebro", lu((x, 1.75, z), zn), (0.3, 0.5, 0.4), "bazalt", rot=(0, zn * r, 0), f=0.05)
        p.warstwy("Kark", (0, 0, 0), [(-1.3, 0.5), (1.3, 0.5), (1.55, 1.0), (0.95, 1.8), (-0.95, 1.8), (-1.55, 1.0)],
                  [(1.3, 0.86), (1.5, 1.0), (2.2, 0.96), (2.45, 0.78)], "kamien_ciemny")
        p.warstwy("Kark stopien", (0, 0, 0), [(-0.9, 0.6), (0.9, 0.6), (1.0, 1.0), (0.6, 1.5), (-0.6, 1.5), (-1.0, 1.0)],
                  [(2.4, 1.0), (2.56, 1.0)], "zloto", "zwykly")
        p.warstwy("Kark plyta", (0, 0, 0), [(-0.9, 0.6), (0.9, 0.6), (1.0, 1.0), (0.6, 1.5), (-0.6, 1.5), (-1.0, 1.0)],
                  [(2.54, 0.8), (2.64, 0.78)], "turkus", "zwykly")
    for s, zn in STRONY:
        os, pl = (zn * 0.1, -0.95), odb(PLYTA, zn)
        with p.model("Pancerz" + s):
            p.warstwy("Rant", (0, 0, 0), pl, [(1.95, 1.04), (2.0, 1.08), (2.12, 1.08), (2.16, 1.04)], "zloto", "zwykly", os=os)
            p.warstwy("Plyta", (0, 0, 0), pl, [(2.14, 1.0), (2.52, 0.95), (2.64, 0.87)], "kamien_ciemny", os=os)
            p.warstwy("Inkrustacja", (0, 0, 0), pl, [(2.6, 0.84), (2.86, 0.81)], "turkus", "zwykly", os=os)
            p.warstwy("Plyta stopien", (0, 0, 0), pl, [(2.8, 0.7), (3.06, 0.65), (3.14, 0.57)], "kamien_jasny", os=os)
            p.warstwy("Plyta szczyt", (0, 0, 0), pl, [(3.12, 0.42), (3.32, 0.38), (3.38, 0.31)], "kamien_ciemny", os=os)
            rysa(p, [lu(v, zn) for v in ((1.35, 2.62, 0.02), (1.42, 2.4, -0.25), (1.68, 2.3, -0.3), (1.72, 2.14, -0.62))], "zar", 0.08, "swiecacy")
    _glowa(p)
    for s, zn in STRONY:
        for n, a, b, c in (("P", (0.9, 1.25, 1.0), (1.75, 1.5, 1.55), (1.95, 0.0, 2.0)),
                           ("S", (1.1, 1.2, 0.0), (2.05, 1.5, 0.05), (2.35, 0.0, 0.15)),
                           ("T", (1.0, 1.2, -1.1), (1.9, 1.45, -1.6), (2.15, 0.0, -2.05))):
            if n == "P" and s == "P":                            # prawa przednia oparta na kuli
                b, c = (1.2, 2.45, 1.35), (1.75, 3.0, 1.75)
            with p.model("Noga" + n + s):
                belka(p, "Udo", lu(a, zn), lu(b, zn), 0.4, 0.5, "bazalt")
                belka(p, "Golen", lu((b[0], b[1] + (0.1 if c[1] < 1 else -0.1), b[2]), zn), lu(c, zn), 0.56, 0.22, "kamien_ciemny")
                blok(p, "Kolano", lu(b, zn), (0.5, 0.42, 0.56), "kamien_jasny", rot=(0, zn * 25, zn * 20), f=0.07)
    with p.model("Kula"):
        p.el("Kula piaskowca", KULA, "kula", segm=12)
        for i, (az, w, sz, wy, kol) in enumerate(((8, 20, 1.15, 0.75, "kamien"), (52, -8, 0.8, 0.9, "kamien_ciemny"), (-42, 2, 0.85, 1.05, "kamien"), (28, 58, 0.95, 0.7, "kamien"),
                                                  (-38, 46, 0.8, 0.65, "kamien_ciemny"), (12, -32, 0.95, 0.6, "kamien"), (-88, 16, 1.0, 0.8, "kamien_ciemny"), (-60, -34, 0.8, 0.6, "kamien_jasny"),
                                                  (-140, 8, 1.1, 0.9, "kamien"), (160, 35, 0.9, 0.9, "kamien_jasny"))):
            pt, rot = na_el(KULA, az, w, -0.04)
            blok(p, "Odlamek", pt, (sz, wy, 0.42), kol, rot=(rot[0], rot[1], 37 * i % 60 - 30), f=0.08)
        pt, rot = na_el(KULA, 8, 20, 0.17)
        romb(p, "Odlamek znak", pt, 0.36, rot=rot)
        pt, rot = na_el(KULA, -42, 2, 0.16)
        blok(p, "Odlamek listwa", pt, (0.62, 0.16, 0.12), "zloto", rot=(rot[0], rot[1], 22), f=0.03, mat="zwykly")
        rysa(p, [na_el(KULA, a, w, 0.0)[0] for a, w in ((-16, 34), (-20, 14), (-8, 2), (-18, -14), (-8, -28))], "zar", 0.07, "swiecacy")
    p.zaczep_w("RootAttachment", "Cialo", (0, 0, 0))
    p.zaczep_w("GlowaAttachment", "Cialo", (0, 2.0, 1.4))
    p.zaczep_w("KulaAttachment", "Kula", KULA[0])
    from swiat.pustynia_potwory.klipy import skarabeusz_kulacz as klipy
    klipy.dodaj(p)
    p.ustaw_poze_renderu("idle", 0)
    return p


def _glowa(p):
    with p.model("Glowa"):
        pylon(p, "Glowa", (0, 1.5, 2.1), (1.75, 1.2, 1.3), (1.5, 1.05), "bazalt")
        blok(p, "Oczodol", (0, 1.66, 2.68), (1.45, 0.42, 0.2), "cien", f=0.0)
        slepia(p, 0.45, 1.66, 2.8, 0.62)
        brwi(p, 0.5, 2.02, 2.62, (1.05, 0.4, 0.8), "kamien_jasny")
        for x, dl in ((0.0, 0.75), (0.45, 0.65), (-0.45, 0.65), (0.84, 0.5), (-0.84, 0.5)):      # zębata łopata pod pyskiem
            belka(p, "Lopata", (x * 0.9, 1.12, 2.45), (x * 1.1, 0.86, 2.75 + dl * 0.6), 0.44, 0.2, "kamien", f=0.05)
        belka(p, "Rog", (0, 1.9, 2.1), (0, 2.75, 2.85), 1.05, 0.8, "kamien_jasny", f=0.1)
        belka(p, "Rog obrecz", (0, 2.6, 2.74), (0, 2.78, 2.87), 0.94, 0.9, "zloto", f=0.05, mat="zwykly")
        belka(p, "Rog", (0, 2.7, 2.83), (0, 3.4, 3.12), 0.74, 0.52, "kamien_jasny", f=0.08)
        belka(p, "Rog szpic", (0, 3.3, 3.14), (0, 4.15, 2.82), 0.52, 0.12, "kamien_jasny", f=0.03)
    for s, zn in STRONY:
        with p.model("Czulek" + s):
            belka(p, "Czulek", lu((0.62, 2.05, 2.1), zn), lu((1.15, 2.75, 2.5), zn), 0.16, 0.12, "kamien_ciemny", f=0.0)
            blok(p, "Czulek koniec", lu((1.22, 2.85, 2.55), zn), (0.3, 0.42, 0.3), "turkus", rot=(20, 0, zn * -35), f=0.05, mat="zwykly")
