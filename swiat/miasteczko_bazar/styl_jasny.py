#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Styl jasnej sali na wybranych grupach miasteczka (D-262, pytanie 200; Karol 9.12: próbny kawałek).

To nie jest nowe miasteczko, tylko podmiana wyglądu w tym samym generatorze: części wskazanych grup (styl_jasny.json →
„grupy”) dostają kolory z palety jasnej sali (mapa stary kolor → nowy), tusz brązowy zamiast czarnego, materiały
z fakturą Roblox zamieniają się na SmoothPlastic, a materiały własne z teksturą (MaterialVariant) nie są im
przypisywane. Układ, wnętrza, NPC, punkty „E” i liczba części — bez zmian.

Używa generuj.py (po generuj(), przed przypisaniem tekstur). Do Studio: lataka_studio.py (łatka różnic, --cofnij).
"""
import colorsys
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
    if not any(x == "*" or g == x or g.startswith(x + "/") for x in K.get("grupy", [])):
        return False
    czl = set(g.split("/"))
    return not (czl & set(K.get("bez_zmian", [])))


def auto(kolor, A):
    """Kolor spoza mapy → odcień w duchu palety sali: jaśniej, trochę żywiej, zieleń w stronę żółtej trawy, ciemne → tusz."""
    r, g, b = (int(kolor[i:i + 2], 16) / 255 for i in (0, 2, 4))
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    if v < A.get("prog_tuszu", 0.22):
        return A.get("tusz", "6B4220")
    if 80 / 360 < h < 160 / 360 and s > 0.2:
        h = (95 + (h * 360 - 95) * A.get("scisk_zieleni", 0.45)) / 360
    v = A.get("v0", 0.55) + A.get("v1", 0.42) * v
    if s > 0.12:
        s = min(A.get("s_max", 0.85), s * A.get("s_mnoz", 1.08))
    if s > 0.04 and A.get("s_min"):
        s = max(s, A["s_min"])                       # tło: bez mgiełki — odcień zostaje, kolor nie szarzeje
    r, g, b = colorsys.hsv_to_rgb(h, s, min(v, 0.98))
    return "%02X%02X%02X" % (round(r * 255), round(g * 255), round(b * 255))


def zastosuj(czesci, grupy, materialy, K=None):
    """W miejscu: kolory i materiały części w grupach stylu. Zwraca zbiór indeksów części bez materiałów własnych."""
    K = K or wczytaj()
    if not K.get("grupy"):
        return set()
    mapa = {k.upper(): v.upper() for k, v in K.get("kolory", {}).items()}
    nazwy = sorted(K.get("nazwy", {}).items(), key=lambda kv: -len(kv[0]))
    gladkie = set(K.get("materialy_gladkie", []))
    A = K.get("auto")                                  # reguła dla kolorów spoza mapy (cała mapa, Karol 9.12)
    nazwy_gladkie = tuple(K.get("nazwy_gladkie", []))  # np. szyby: Neon → gładki kolor dnia
    AG = list(K.get("auto_grupy", {}).items())          # osobne reguły auto dla grup (np. dalekie tło: żywiej)
    na_kule = K.get("na_kule", {})                      # nazwa bloku → kula o średnicy (sx+sz)/2 × współczynnik
    cele = set(mapa.values()) | {v.upper() for _, v in nazwy} | {x.upper() for x in K.get("paleta", [])}
    smooth = materialy.index("SmoothPlastic")
    w_stylu = [_w_stylu(g, K) for g in grupy]
    bez = set()
    for i, c in enumerate(czesci):
        if not w_stylu[c[1]]:
            continue
        bez.add(i)
        po_nazwie = next((v for k, v in nazwy if c[14].startswith(k)), None)
        stary = c[11].upper()
        if po_nazwie:
            c[11] = po_nazwie.upper()
        elif stary in mapa:
            c[11] = mapa[stary]
        elif A and materialy[c[12]] != "Neon" and stary not in cele:     # kolor już z palety sali zostaje
            g = grupy[c[1]]
            Ag = next((dict(A, **v) for k, v in AG if ("/" + k + "/") in (g + "/")), A)
            c[11] = auto(stary, Ag)
        if materialy[c[12]] in gladkie or (nazwy_gladkie and c[14].startswith(nazwy_gladkie)):
            c[12] = smooth
        if na_kule and c[0] == 0 and c[14] in na_kule:   # 10.12.2026: korony drzew okrągłe jak na makiecie Pawła
            d = round((c[8] + c[10]) / 2.0 * na_kule[c[14]], 3)
            c[0], c[5], c[6], c[7], c[8], c[9], c[10] = 1, 0.0, 0.0, 0.0, d, d, d
    return bez


def warianty(czesci, bez, K=None):
    """Części stylu z rysowanym kaflem sali (styl_jasny.json → „tekstury”): indeks → nazwa wariantu z tekstury.json."""
    K = K or wczytaj()
    T = sorted(K.get("tekstury", {}).items(), key=lambda kv: -len(kv[0]))
    wyn = {}
    for i in bez:
        nazwa = czesci[i][14]
        if nazwa.endswith((" kontur", " gont", " fuga", " deska")):           # kontur, kreski i fugi zostają gładkie
            continue
        w = next((v for k, v in T if nazwa.startswith(k)), None)
        if w:
            wyn[i] = w
    return wyn
