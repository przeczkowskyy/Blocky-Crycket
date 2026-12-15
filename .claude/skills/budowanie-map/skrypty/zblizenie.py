#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Zbliżenie jednej struktury pasa w podglądzie Pillow (bez Blendera i Studio) — kamera z oczu gracza albo z ukosa.

    python -B .claude/skills/budowanie-map/skrypty/zblizenie.py --pas pustynia_pas --u 3262 --cel 3330 --wyj <plik.jpg>
    python -B .claude/skills/budowanie-map/skrypty/zblizenie.py --pas pustynia_pas --u 3240 --v -30 --wys 30 --cel 3300 --cel-v -62 --wyj <plik.jpg>

u, v = współrzędne pasa (u wzdłuż, v w poprzek; świat Studio = (1100 + u, y, −700 + v)). Wysokość oczu gracza na
telefonie ≈ 5,5–6 (kamera za plecami), ujęcie „z ukosa” ≈ 30. Rysownik lasu-pasa: NIE jest to wygląd z Roblox (brak cieni,
Neonu, gładkich kul i walców — walce rysuje jako wielokąty). Zapisuj do scratchpadu, nie do repo.
"""
import argparse
import importlib
import os
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
if REPO not in sys.path:
    sys.path.insert(0, REPO)


def main():
    ap = argparse.ArgumentParser(description="Zbliżenie struktury pasa (podgląd Pillow)")
    ap.add_argument("--pas", default="pustynia_pas", help="folder w swiat/ z czesci.json (np. pustynia_pas, dzungla_pas)")
    ap.add_argument("--u", type=float, required=True, help="u kamery")
    ap.add_argument("--v", type=float, default=0.0, help="v kamery")
    ap.add_argument("--wys", type=float, default=5.5, help="wysokość kamery (oczy gracza 5,5–6)")
    ap.add_argument("--cel", type=float, required=True, help="u punktu, na który patrzy kamera")
    ap.add_argument("--cel-v", type=float, default=None, help="v celu (domyślnie = v kamery)")
    ap.add_argument("--cel-wys", type=float, default=8.0)
    ap.add_argument("--fov", type=float, default=62.0)
    ap.add_argument("--szer", type=int, default=1000)
    ap.add_argument("--wyj", required=True, help="plik .jpg (najlepiej w scratchpadzie)")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        P = importlib.import_module("swiat.%s.podglad" % a.pas)
        if hasattr(P, "ustaw_niebo"):
            P.ustaw_niebo()
    except ImportError:
        P = None
    rys = importlib.import_module("swiat.las_pas.podglad")
    _, sciany = rys.wczytaj(os.path.join(REPO, "swiat", a.pas, "czesci.json"))
    cv = a.v if a.cel_v is None else a.cel_v
    img = rys.kadr_perspektywa(sciany, (rys.X0 + a.u, a.wys, rys.Z0 + a.v), (rys.X0 + a.cel, a.cel_wys, rys.Z0 + cv), a.fov,
                               a.szer, int(a.szer * 0.625), mgla=330.0)
    img.save(a.wyj, quality=86)
    print("zapisano", a.wyj)


if __name__ == "__main__":
    main()
