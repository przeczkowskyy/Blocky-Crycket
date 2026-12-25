# -*- coding: utf-8 -*-
"""Buduje siatki (i opcjonalnie rendery do planszy). Uruchamiać w Blenderze bez okna:

blender -b --factory-startup --python Crycket11/modele/zbuduj.py -- [--tylko but01,bramka01] [--render KATALOG] [--nie-zapisuj]
Potem plansza: python -B Crycket11/modele/plansza.py KATALOG
"""
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
from mathutils import Vector as V, Matrix
import bryly
import render

KOSTKA = -0.288  # podeszwa buta względem stawu RightFoot / LeftFoot (kot × 1.6)


def wszystkie():
    out = []
    for modul, folder, slownik in (("buty", "Buty", "BUTY"), ("bramki", "Bramki", "BRAMKI"), ("notatniki", "Notatniki", "NOTATNIKI")):
        if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), modul + ".py")):
            continue
        mod = importlib.import_module(modul)
        for ident in getattr(mod, slownik):
            out.append((ident, folder, mod))
    return out


def main():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    tylko = a[a.index("--tylko") + 1].split(",") if "--tylko" in a else None
    rend = a[a.index("--render") + 1] if "--render" in a else None
    buty = {}
    for ident, folder, mod in wszystkie():
        if tylko and ident not in tylko:
            continue
        m = mod.zrob(ident)
        siatki = m.siatki()
        if "--nie-zapisuj" not in a:
            dod = "przesun = { 0, %s, 0 }, -- m.CFrame = kość stopy * CFrame.new(przesun * skala)" % KOSTKA if folder == "Buty" else ""
            m.zapisz(folder, ident, "modele/%s.py" % mod.__name__, dod)
        print("MODEL %s: %d trójkątów, %d siatek" % (ident, sum(len(t) for *_, t in siatki), len(siatki)), flush=True)
        if folder == "Buty":
            buty[ident] = siatki
        if rend:
            render.model(folder, ident, siatki, rend)
    if rend and "--kot" in a:
        for para in a[a.index("--kot") + 1].split(","):
            render.kot(para, importlib.import_module("buty").zrob(para).siatki(), KOSTKA, rend)


main()
