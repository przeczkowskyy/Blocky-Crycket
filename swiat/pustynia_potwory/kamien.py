# -*- coding: utf-8 -*-
"""Wspólny język rodziny Pustyni (wzór: Strażnik Klepsydry): ciosane bryły, paleta piaskowca, wąskie świecące oczy."""
import math

from swiat.pustynia_potwory.straznik_klepsydry import blok, pylon, rysa  # noqa: F401  (te same cegiełki co u Strażnika)

KAMIEN = {"kamien": "A8602F", "kamien_jasny": "D68F4A", "kamien_ciemny": "5A3230", "bazalt": "3B2630", "cien": "4A261E", "nalot": "F6CE86",
          "zar": "FF7A0A", "zar_jasny": "FFD75A", "zar_rdzen": "FFF3B8", "zloto": "E8A820", "turkus": "149C92"}


def odb(plan, zn):
    """Plan płyty dla strony: zn = 1 lewa (+X), −1 prawa."""
    return [(zn * a, b) for a, b in plan]


def belka(p, nazwa, a, b, g0, g1, kolor, f=0.07, mat="matowy"):
    """Ciosana belka od punktu a do b: kwadratowy przekrój g0 przy a, g1 przy b (0 = szpic)."""
    d = [b[i] - a[i] for i in range(3)]
    dl = math.sqrt(sum(v * v for v in d))
    rot = (90 - math.degrees(math.asin(max(-1, min(1, d[1] / dl)))), math.degrees(math.atan2(d[0], d[2])) if abs(d[0]) + abs(d[2]) > 1e-6 else 0.0, 0)
    pylon(p, nazwa, tuple((a[i] + b[i]) / 2.0 for i in range(3)), (g0, dl, g0), (g1, g1), kolor, rot=rot, f=f, mat=mat)


def tafla(p, nazwa, pos, plan, warstwy, kolor, mat="matowy", rot=(0, 0, 0), os=None):
    """Płyta stojąca: plan = [(x, y), …] widziany od przodu, warstwy = [(z, skala), …] od tyłu do lica."""
    ox, oy = os or (sum(q[0] for q in plan) / len(plan), sum(q[1] for q in plan) / len(plan))
    p.loft(nazwa, [[(ox + (x - ox) * s, oy + (y - oy) * s, z) for x, y in plan] for z, s in warstwy], kolor, mat, pos, rot)


def slepia(p, x, y, z, szer, kolor="zar", rdzen="zar_rdzen", kat=15, ob=8):
    """Para wąskich świecących oczu opadających do środka (proporcje jak u Strażnika)."""
    for zn in (1, -1):
        pylon(p, "Oko", (zn * x, y, z), (szer, szer * 0.45, 0.14), (szer * 0.74, 0.12), kolor, rot=(0, zn * ob, zn * kat), przes=(zn * szer * 0.08, 0), f=0.0, mat="swiecacy")
        blok(p, "Oko srodek", (zn * x * 0.96, y - 0.02, z + 0.05), (szer * 0.4, szer * 0.16, 0.1), rdzen, rot=(0, zn * ob, zn * kat), f=0.0, mat="swiecacy")


def brwi(p, x, y, z, size, kolor="kamien_jasny", kat=17, ob=10, f=0.09):
    """Ciężki łuk brwiowy z dwóch płyt nad oczami."""
    for zn in (1, -1):
        pylon(p, "Brew", (zn * x, y, z), size, (size[0] * 0.9, size[2] * 0.63), kolor, rot=(4, zn * ob, zn * kat), przes=(0, -0.1 * size[2]), f=f)


def romb(p, nazwa, pos, bok, kolor="turkus", rot=(0, 0, 0), gr=0.14):
    blok(p, nazwa, pos, (bok, bok, gr), kolor, rot=(rot[0], rot[1], 45), f=0.04, mat="polysk")
