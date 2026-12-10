#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PODGLĄD: leśna arena walki Karola („Polana Pod Koronami”, swiat/areny_walki/las) w stylu Candy Sky. Status: propozycja.

Paweł 10.12.2026: „weź tą na przykład starą arenę Karola i po prostu nałóż na nią te efekty i Candy Sky i tyle.
A nie róbmy w ogóle nowej” — do makiety ekranu walki ze statystykami (pytanie 214) i do pokazania agentowi Karola.

KOPIA areny (plik Karola bez zmian) w osobnym kontenerze Workspace/ArenaLasJasnaPodglad, przesunięta o DZ studów;
gra jej nie używa. Ta sama metoda co podgląd lasu (swiat/las_jasny/generuj.py):
  - kolory: mapa i reguła „auto” stylu jasnego miasteczka (swiat/miasteczko_bazar/styl_jasny.json);
  - korony, krzaki, igły i czapy z klocków → kule; wysokie korony → dwie kule;
  - podstawy pni w ciepłym brązie, ciemne dalekie sylwety jaśnieją (bez mgły „ciemnego lasu”).

    python -B swiat/areny_jasne/generuj.py
    python tools/studio_buduj.py swiat/areny_jasne/czesci.json          # buduje podgląd w Studio
    python tools/studio_buduj.py swiat/areny_jasne/czesci.json --usun   # usuwa podgląd
"""
import json
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, os.path.join(REPO, "swiat", "miasteczko_bazar"))
import styl_jasny  # noqa: E402

ZRODLO = os.path.join(REPO, "swiat", "areny_walki", "las", "czesci.json")
WYJ = os.path.join(TU, "czesci.json")
STARY, NOWY = "Workspace/ArenyWalki/Las", "Workspace/ArenaLasJasnaPodglad"
DZ = -1000.0          # środek sceny (−3000, 0, 1000) → (−3000, 0, 0)
NEON = 5              # indeks materiału Neon w „materialy” areny
NA_KULE = ("Korona", "Krzak", "Igły", "Czubek", "Jarzębina", "Kępka", "Mech")
WYSOKIE_MIN = 1.4     # korona wyższa niż 1,4 × szerokość → dwie kule


def kolor(stary, K, A):
    mapa = {k.upper(): v.upper() for k, v in K.get("kolory", {}).items()}
    s = stary.upper()
    if s in mapa:
        return mapa[s]
    if s in {x.upper() for x in K.get("paleta", [])}:
        return s
    return styl_jasny.auto(s, A)


def jasniej(hex_, k):
    r, g, b = (int(hex_[i:i + 2], 16) for i in (0, 2, 4))
    return "%02X%02X%02X" % tuple(min(255, int(c + (255 - c) * k)) for c in (r, g, b))


def main():
    with open(ZRODLO, encoding="utf-8") as f:
        d = json.load(f)
    K = styl_jasny.wczytaj()
    A = K.get("auto", {})
    grupy = [g.replace(STARY, NOWY, 1) for g in d["grupy"]]
    czesci = []
    kule = 0
    for c in d["czesci"]:
        c = list(c)
        c[4] += DZ
        nazwa = c[14]
        grupa = grupy[c[1]]
        if c[12] != NEON:
            c[11] = kolor(c[11], K, A)
        if nazwa.startswith(("Pień", "Olbrzym", "Pniak", "Trzon")) and c[0] == 0:
            c[11] = "A8702F" if nazwa.startswith(("Pień", "Olbrzym")) else c[11]
        if grupa.endswith("/Dal"):
            c[11] = jasniej(c[11], 0.35)        # dalekie sylwety jaśniej — pogodne tło zamiast ciemnej głębi
        if c[0] == 0 and nazwa.startswith(NA_KULE):
            w = (c[8] + c[10]) / 2
            if c[9] > WYSOKIE_MIN * max(c[8], c[10]):
                sr = round(w * 1.15, 3)
                for dy, s in ((-c[9] / 4, sr), (c[9] / 4, round(sr * 0.85, 3))):
                    k = list(c)
                    k[0], k[3] = 1, c[3] + dy
                    k[5] = k[6] = k[7] = 0.0
                    k[8] = k[9] = k[10] = s
                    czesci.append(k)
                kule += 2
                continue
            sr = max(w, c[9]) * 1.0
            c[0] = 1
            c[5] = c[6] = c[7] = 0.0
            c[8] = c[9] = c[10] = round(sr, 3)
            kule += 1
        czesci.append(c)
    wynik = dict(d)
    wynik["generator"] = "swiat/areny_jasne/generuj.py (kopia areny Karola w stylu Candy Sky, podgląd)"
    wynik["grupy"] = grupy
    wynik["czesci"] = czesci
    with open(WYJ, "w", encoding="utf-8") as f:
        json.dump(wynik, f, ensure_ascii=False, separators=(",", ":"))
    print("części: %d (kule: %d) → %s" % (len(czesci), kule, WYJ))


if __name__ == "__main__":
    main()
