#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Styl jasnej sali na wybranych grupach miasteczka (D-262, pytanie 200; Karol 9.12: próbny kawałek).

To nie jest nowe miasteczko, tylko podmiana wyglądu w tym samym generatorze: części wskazanych grup (styl_jasny.json →
„grupy”) dostają kolory z palety jasnej sali (mapa stary kolor → nowy), tusz brązowy zamiast czarnego, materiały
z fakturą Roblox zamieniają się na SmoothPlastic, a materiały własne z teksturą (MaterialVariant) nie są im
przypisywane. Układ, wnętrza, NPC, punkty „E” i liczba części — bez zmian.

Używa generuj.py (po generuj(), przed przypisaniem tekstur). Do Studio: lataka_studio.py (łatka różnic, --cofnij).
"""
import json
import os

TU = os.path.dirname(os.path.abspath(__file__))
PLIK = os.path.join(TU, "styl_jasny.json")
PRZEDROSTEK = "Workspace/MiasteczkoBazar/"


def wczytaj():
    if not os.path.isfile(PLIK):
        return {"grupy": []}
    with open(PLIK, encoding="utf-8") as f:
        return json.load(f)


def _w_stylu(grupa, K):
    g = grupa[len(PRZEDROSTEK):] if grupa.startswith(PRZEDROSTEK) else grupa
    if not any(g == x or g.startswith(x + "/") for x in K.get("grupy", [])):
        return False
    czl = set(g.split("/"))
    return not (czl & set(K.get("bez_zmian", [])))


def zastosuj(czesci, grupy, materialy, K=None):
    """W miejscu: kolory i materiały części w grupach stylu. Zwraca zbiór indeksów części bez materiałów własnych."""
    K = K or wczytaj()
    if not K.get("grupy"):
        return set()
    mapa = {k.upper(): v.upper() for k, v in K.get("kolory", {}).items()}
    nazwy = sorted(K.get("nazwy", {}).items(), key=lambda kv: -len(kv[0]))
    gladkie = set(K.get("materialy_gladkie", []))
    smooth = materialy.index("SmoothPlastic")
    w_stylu = [_w_stylu(g, K) for g in grupy]
    bez = set()
    for i, c in enumerate(czesci):
        if not w_stylu[c[1]]:
            continue
        bez.add(i)
        po_nazwie = next((v for k, v in nazwy if c[14].startswith(k)), None)
        c[11] = po_nazwie.upper() if po_nazwie else mapa.get(c[11].upper(), c[11])
        if materialy[c[12]] in gladkie:
            c[12] = smooth
    return bez
