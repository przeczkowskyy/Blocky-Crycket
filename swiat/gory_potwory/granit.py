# -*- coding: utf-8 -*-
"""Wspólny język rodziny Gór (wzór: Kamienny Pasterz): ciosany granit, mech, śnieg, stary brąz, lodowobłękitne oczy.

Cegiełki (blok, pylon, rysa, belka, slepia, brwi) są te same co w rodzinie Pustyni — zmienia się paleta i akcenty.
"""
from swiat.pustynia_potwory.kamien import belka, brwi, slepia  # noqa: F401
from swiat.pustynia_potwory.straznik_klepsydry import blok, pylon, rysa  # noqa: F401

GRANIT = {"granit": "77738F", "granit_jasny": "A19DBE", "granit_ciemny": "4F4B66", "bazalt": "33303F", "szczelina": "1B1926",
          "snieg": "F4F8FF", "snieg_cien": "C9DDF2", "mech": "5C8C4B", "mech_jasny": "8ABB66", "mech_ciemny": "3E6638",
          "braz": "D0902C", "braz_ciemny": "8C5B1F", "drewno": "6E4C36", "drewno_jasne": "93694A",
          "lod": "6CCBFF", "lod_jasny": "E2F7FF", "sznur": "D8452E"}


def sopel(p, nazwa, pos, gr, dl, kolor="lod", mat="polysk", rot=(0, 0, 0)):
    """Sopel wiszący w dół: pos = miejsce zaczepu (góra), gr = grubość u góry, dl = długość."""
    pylon(p, nazwa, (pos[0], pos[1] - dl / 2.0, pos[2]), (gr, dl, gr), (0, 0), kolor, rot=(180 + rot[0], rot[1], rot[2]), f=0.0, mat=mat)


def czapa(p, nazwa, pos, size, kw=0.35, kolor="snieg"):
    """Płat śniegu leżący na bryle (miękka poducha)."""
    p.miekki(nazwa, pos, size, kolor, kw=kw, segm=3)


def dzwon(p, nazwa, pos, sz=1.0, kolor="braz", ciemny="braz_ciemny", serce="lod"):
    """Dzwon z brązu: pos = środek wysokości, sz = skala (1 = wysokość 2 study)."""
    prof = [(0, -1.0), (1.3, -1.0), (1.34, -0.78), (1.0, -0.36), (0.86, 0.34), (0.64, 0.78), (0.3, 0.97), (0, 1.0)]
    p.toczony(nazwa, pos, [(r * sz, y * sz) for r, y in prof], kolor, "zwykly", segm=14)
    p.toczony(nazwa + " rant", (pos[0], pos[1] - 0.96 * sz, pos[2]), [(0, -0.1 * sz), (1.38 * sz, -0.1 * sz), (1.38 * sz, 0.1 * sz), (0, 0.1 * sz)],
              ciemny, "zwykly", segm=14)
    p.kula(nazwa + " serce", (pos[0], pos[1] - 1.2 * sz, pos[2]), (0.5 * sz, 0.5 * sz, 0.5 * sz), serce, "swiecacy", segm=8)
