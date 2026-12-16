# -*- coding: utf-8 -*-
"""SCARAB ROLLER (Skarabeusz Kulacz) — zwykły potwór Pustyni, Wojownik, Rolling Dunes 45–51. SZKIC do akceptacji.

Sylwetka: okrągły żuk z pancerzem z dwóch połówek (karmel z turkusowymi pasami), turkusowy kark, złoty róg-łopatka,
czułki z kulkami; przednią łapką trzyma kulę ubitego piasku wielkości siebie.

Kości: Root > Cialo > {Glowa > {CzulekL, CzulekP}, PancerzL, PancerzP, NogaP/S/T + L/P}, Root > Kula (toczy się sama).
"""
from swiat.pustynia_potwory.ksztalty import STRONY, TUSZ, Stwor, lu, luk_wzdluz, na_el

ID, NAZWA, ROLA = "skarabeusz_kulacz", "Scarab Roller", "Warrior · toughest shell"
PALETA = {"karmel": "D9681A", "karmel_jasny": "F28C2E", "turkus": "12A79B", "turkus_jasny": "3FD6C4", "cialo": "4A2748",
          "cialo_jasne": "6B3A66", "zloto": "F7B21E", "piasek": "C98A3C", "piasek_ciemny": "A66A28", "roz": "F2457E", "krem": "FFE9C2"}


def zbuduj():
    p = Stwor(ID, NAZWA, PALETA)
    p.kosc("Cialo", "Root", (0, 1.6, 0), dl=0.8)
    p.kosc("Glowa", "Cialo", (0, 1.6, 1.35), dl=0.5)
    for s, zn in STRONY:
        p.kosc("Czulek" + s, "Glowa", lu((0.5, 2.2, 2.0), zn), dl=0.4)
        p.kosc("Pancerz" + s, "Cialo", lu((0.15, 2.7, 0.55), zn), dl=0.6)
        for n, st in (("P", (0.95, 1.25, 1.0)), ("S", (1.15, 1.2, 0.0)), ("T", (1.05, 1.2, -1.0))):
            p.kosc("Noga" + n + s, "Cialo", lu(st, zn), dl=0.4)
    KULA = ((-2.35, 1.55, 1.95), (3.1, 3.1, 3.1))
    p.kosc("Kula", "Root", KULA[0], dl=0.6)

    with p.model("Cialo"):
        p.el("Brzuch", ((0, 1.35, -0.25), (2.9, 1.7, 3.6)), "cialo")
        kark = ((0, 1.95, 0.72), (3.0, 2.2, 1.9))
        p.el("Kark", kark, "turkus", "zwykly", segm=18)
        p.rura("Kark rant", luk_wzdluz(kark, 0.0, 20, 100, 5, 0.0), 0.1, "turkus_jasny", "zwykly", segm=6)
    for s, zn in STRONY:
        el = ((zn * 0.6, 2.05, -0.7), (2.3, 3.3, 3.5))
        with p.model("Pancerz" + s):
            p.el("Pancerz", el, "karmel", "zwykly", segm=18)
            for u, r in ((zn * 0.18, 0.15), (zn * 0.66, 0.13)):
                p.rura("Pas", luk_wzdluz(el, u, 38, 168, 8, -0.02), [r * 0.5] + [r] * 6 + [r * 0.5], "turkus", "zwykly", segm=6, gest=2)
            pt, rot = na_el(el, zn * 62, 34)
            p.kula("Polysk", pt, (0.62, 0.3, 0.12), "karmel_jasny", "zwykly", rot=rot, segm=10)
    _glowa(p)
    # łapki: lewa przednia na ziemi, prawa przednia oparta na kuli
    for s, zn in STRONY:
        for n, a, b, c in (("P", (0.9, 1.25, 1.0), (1.75, 1.5, 1.55), (1.95, 0.22, 2.0)),
                           ("S", (1.1, 1.2, 0.0), (2.0, 1.45, 0.05), (2.3, 0.22, 0.15)),
                           ("T", (1.0, 1.2, -1.1), (1.85, 1.4, -1.6), (2.1, 0.22, -2.05))):
            if n == "P" and s == "P":
                b, c = (1.25, 2.35, 1.35), (1.55, 3.0, 1.55)
            with p.model("Noga" + n + s):
                p.rura("Noga", [lu(a, zn), lu(b, zn), lu(c, zn)], [0.26, 0.24, 0.2], "cialo_jasne", segm=8, gest=2)
                p.kula("Stopa", lu((c[0], c[1], c[2] + 0.06), zn), (0.56, 0.44, 0.66), "zloto", "matowy", segm=10)
    with p.model("Kula"):
        p.el("Kula piasku", KULA, "piasek", segm=20)
        for az, w, d in ((10, 25, 0.9), (60, -20, 0.8), (-50, -10, 1.0), (120, 30, 0.85), (200, 0, 1.0), (0, 80, 0.9), (20, -38, 0.7)):
            pt, rot = na_el(KULA, az, w, -0.05)
            p.kula("Grudka", pt, (d, d * 0.8, 0.26), "piasek_ciemny", rot=rot, segm=8)
        for az, w, kol, r in ((28, 2, "roz", 0.42), (-28, 38, "turkus_jasny", 0.34), (72, 40, "krem", 0.3), (-62, 8, "roz", 0.3)):
            _kwiat(p, KULA, az, w, r, kol)
    p.zaczep_w("RootAttachment", "Cialo", (0, 0, 0))
    p.zaczep_w("GlowaAttachment", "Cialo", (0, 2.0, 1.4))
    p.zaczep_w("KulaAttachment", "Kula", KULA[0])
    return p


def _kwiat(p, el, az, w, r, kolor):
    import math
    pt, rot = na_el(el, az, w, 0.02)
    with p.uklad(pos=pt, obrot=rot):
        for i in range(5):
            a = 2 * math.pi * i / 5
            p.kula("Platek", (math.sin(a) * r * 0.62, math.cos(a) * r * 0.62, 0.04), (r * 0.85, r * 1.05, 0.2), kolor,
                   rot=(0, 0, -math.degrees(a)), segm=6)
        p.kula("Platek srodek", (0, 0, 0.1), (r * 0.7, r * 0.7, 0.26), "zloto", segm=8)


def _glowa(p):
    el = ((0, 1.6, 1.85), (2.3, 1.9, 1.7))
    with p.model("Glowa"):
        p.el("Glowa", el, "cialo", segm=18)
        p.oczy(el, 30, 15, 0.43, "karmel_jasny", brew="zloto", brew_kat=17, brew_wys=0.95)
        # łopatka jak u prawdziwego skarabeusza: pięć zaokrąglonych zębów pod buzią
        for x, y, z, d in ((0, 0.78, 2.52, 0.56), (0.48, 0.86, 2.42, 0.5), (-0.48, 0.86, 2.42, 0.5), (0.88, 1.04, 2.16, 0.42), (-0.88, 1.04, 2.16, 0.42)):
            p.miekki("Lopatka", (x, y, z), (d * 1.15, 0.34, 0.8), "cialo_jasne", rot=(14, x * 40, 0), kw=0.25, segm=3)
        p.rura("Usmiech", [na_el(el, a, w, 0.02)[0] for a, w in ((-22, -13), (-8, -21), (8, -21), (22, -13))], 0.07, "krem", segm=6)
        p.rura("Rog", [(0, 2.3, 2.2), (0, 2.85, 2.75), (0, 3.45, 2.75), (0, 3.7, 2.5)], [0.34, 0.28, 0.18, 0.08], "zloto", "zwykly", segm=10)
    for s, zn in STRONY:
        with p.model("Czulek" + s):
            k = lu((1.5, 3.25, 2.35), zn)
            p.rura("Czulek", [lu((0.6, 2.2, 1.95), zn), lu((0.95, 3.0, 2.1), zn), k], 0.09, "cialo_jasne", segm=6)
            p.kula("Czulek kulka", k, (0.5, 0.5, 0.5), "turkus_jasny", "zwykly", segm=12)
