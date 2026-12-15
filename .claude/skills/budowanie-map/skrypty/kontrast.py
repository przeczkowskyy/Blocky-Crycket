#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kontrast jasności par kolorów (L* z CIELAB, 0 = czerń, 100 = biel) — czy ścieżka odcina się od gruntu, landmark od nieba.

    python -B .claude/skills/budowanie-map/skrypty/kontrast.py FFF1D6:FDEDE6 FFF1D6:FFE3B3
    python -B .claude/skills/budowanie-map/skrypty/kontrast.py --paleta swiat.pustynia_pas.kontekst:KOLORY_PUSTYNI pu_trakt:pu_sol

Progi (skill budowanie-map): ścieżka ↔ grunt ΔL* ≥ 8, a gdy mniej — obrzeże ścieżki z ΔL* ≥ 15 do obu stron;
landmark ↔ tło za nim ΔL* ≥ 15; dwie sąsiednie strefy: różny odcień albo ΔL* ≥ 5.
"""
import argparse
import importlib
import os
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
if REPO not in sys.path:
    sys.path.insert(0, REPO)


def lab_l(hexkol):
    h = hexkol.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    y = 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
    return 116.0 * y ** (1.0 / 3.0) - 16.0 if y > 0.008856 else 903.3 * y


def main():
    ap = argparse.ArgumentParser(description="Kontrast L* par kolorów")
    ap.add_argument("pary", nargs="+", help="KOLOR1:KOLOR2 (RRGGBB albo klucz palety)")
    ap.add_argument("--paleta", default="", help="moduł:SŁOWNIK, np. swiat.pustynia_pas.kontekst:KOLORY_PUSTYNI")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    pal = {}
    if a.paleta:
        mod, nazwa = a.paleta.split(":")
        pal = getattr(importlib.import_module(mod), nazwa)
    for para in a.pary:
        k1, k2 = para.split(":")
        h1, h2 = pal.get(k1, k1), pal.get(k2, k2)
        l1, l2 = lab_l(h1), lab_l(h2)
        d = abs(l1 - l2)
        ocena = "dobrze" if d >= 15 else ("wystarczy dla ścieżki" if d >= 8 else "ZA MAŁO — zlewa się na telefonie")
        print("%-22s L*=%5.1f   %-22s L*=%5.1f   ΔL*=%5.1f  %s" % (k1, l1, k2, l2, d, ocena))


if __name__ == "__main__":
    main()
