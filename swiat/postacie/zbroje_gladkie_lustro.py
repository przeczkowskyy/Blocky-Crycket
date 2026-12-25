# -*- coding: utf-8 -*-
"""PRAWDZIWE LUSTRO SIATKI PARZYSTEJ (25.12.2026, sety za Robuxy, D-333).

Pole „para” w zbroje_gladkie.py kładzie na prawej kości TĘ SAMĄ siatkę („x”: bez obrotu, „y180”: obrócona) — dobre tylko
dla części symetrycznych. Część niesymetryczna (rękaw, dzwonek z boku, ognik przy pięcie) pokazuje wtedy po prawej
swoją wewnętrzną stronę, a świecący rdzeń z osobnej siatki wisi obok buta (KITSUNE w Play, 25.12.2026).

    siatki, czesci, efekty = rozdziel_pary(siatki, czesci, efekty, ["Rekaw", "Mankiet"])

Każda wskazana siatka traci „para” i dostaje bliźniaczkę „<nazwa>_Prawa” na kości Right… z częściami odbitymi w X.
Liczba trójkątów na kocie się nie zmienia (gra i tak kładła dwie kopie)."""
import json

from swiat.postacie import klaty_nowe as KN

PRAWA = "_Prawa"


def _ton(r, typ):
    r = dict(r)
    if "fala" in r or (typ != "loft" and "kat" in r):
        raise ValueError("ton bez lustra: %s w %s" % (r, typ))
    if "kat" in r:                                   # B = T × A zmienia zwrot w lustrze: kąt przekroju → −kąt
        r["kat"] = [round((360.0 - r["kat"][1]) % 360.0, 4), round((360.0 - r["kat"][0]) % 360.0, 4)]
    if "x" in r:
        r["x"] = [-r["x"][1], -r["x"][0]]
    if "n" in r:
        r["n"] = [-r["n"][0]] + list(r["n"][1:])
    return r


def odbij(cz):
    """Część odbita w płaszczyźnie x = 0 razem z kierunkiem szerokości i regułami tonów."""
    c = json.loads(json.dumps(cz))
    if c["typ"] == "siatka":
        w = KN.lustro_siatki(c)
        if c.get("rampa"):
            w["rampa"] = {k: [r[0], r[1][::-1]] for k, r in c["rampa"].items()}
        return w
    if c["typ"] == "loft":
        c["punkty"] = [[-p[0], p[1], p[2]] for p in c["punkty"]]
        s = c.get("szer", (1.0, 0.0, 0.0))
        c["szer"] = [-s[0], s[1], s[2]]
    elif c["typ"] == "obrot":
        c["srodek"] = [-c["srodek"][0], c["srodek"][1], c["srodek"][2]]
        r = c.get("rot", [0, 0, 0])
        c["rot"] = [r[0], -r[1], -r[2]]
        for k in c.get("kropki") or []:
            if "kier" in k:
                k["kier"] = [-k["kier"][0], k["kier"][1], k["kier"][2]]
    else:
        raise ValueError("typ bez lustra: " + c["typ"])
    c["tony"] = [_ton(r, c["typ"]) for r in c.get("tony") or []]
    return c


def rozdziel_pary(siatki, czesci, efekty, nazwy):
    """(siatki, części, efekty) z bliźniaczkami na kościach Right… dla siatek `nazwy` (dotąd z polem „para”)."""
    s, cz = {}, list(czesci)
    for n, o in siatki.items():
        s[n] = dict(o)
        if n in nazwy:
            if not s[n].pop("para", None) or not o["kosc"].startswith("Left"):
                raise ValueError("%s: to nie jest siatka parzysta" % n)
    for n in nazwy:
        s[n + PRAWA] = dict(s[n], kosc="Right" + siatki[n]["kosc"][4:])
        for c in czesci:
            if c["siatka"] == n:
                cz.append(dict(odbij(c), siatka=n + PRAWA))
    if efekty and efekty.get("czesci"):
        efekty = json.loads(json.dumps(efekty))
        for n in nazwy:
            if n in efekty["czesci"]:
                efekty["czesci"][n + PRAWA] = dict(efekty["czesci"][n])
    return s, cz, efekty
