#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rig króla przy Bramie Leśnej → zrodla/RigKrola.luau (wygenerowany, nie edytować ręcznie).

    python -B swiat/brama_klodka/dane_krola.py              # zapisuje zrodla/RigKrola.luau (gdy się zmienił)
    python -B swiat/brama_klodka/dane_krola.py --sprawdz    # kod 1, gdy plik jest nieaktualny

Źródło: moduł postaci swiat/postacie/npc_krol.py (Blender pipeline: przebuduj.py npc_krol robi plansze i film klipu
rzutu). Rig z klocków liczy ta sama funkcja co NPC bazaru (swiat/npc_gra/dane.py: rig_npc — kości R15, bryły, klipy
próbkowane liniowo bez Blendera), tylko klipy idą co klatkę (30 kl./s), bo rzut jest szybki. Gra składa króla u klienta
modułem RigNpc pakietu npc_gra (kopia w kontenerze bramy, zbuduj.py) i sama odtwarza klipy przez Motor6D.Transform —
nic nie jest wgrywane, działa też w opublikowanej grze. Do danych dochodzą chwile zdarzeń klipu rzutu w sekundach
(npc_krol.ZDARZENIA: chwyt klucza, pokaz, puszczenie) i numer kości prawej dłoni.
"""
import argparse
import importlib.util
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
ZRODLA = os.path.join(TU, "zrodla")
PLIK = "RigKrola.luau"
WPIS = {"id": "krol", "modul": "npc_krol", "postac": "npc_krol",
        "klipy": {"spoczynek": "spoczynek", "powitanie": "powitanie", "gest": "gest", "rzut": "rzut", "bieg": "bieg"}}


def _npc_dane():
    spec = importlib.util.spec_from_file_location("npc_gra_dane_dla_bramy", os.path.join(REPO, "swiat", "npc_gra", "dane.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def rig():
    from swiat.postacie import npc_krol as K
    DN = _npc_dane()
    U = dict(DN.ustawienia())
    U["probkowanie"] = dict(U["probkowanie"], co_ile_klatek=1)
    U["klipy_domyslne"] = {}
    r = DN.rig_npc(U, WPIS)
    nazwy = [k[0] for k in r["kosci"]]
    r["zdarzenia"] = {k: round(v / float(K.FPS), 4) for k, v in K.ZDARZENIA.items()}
    r["dlon"] = nazwy.index("RightHand") + 1
    r["lewa"] = nazwy.index("LeftHand") + 1
    return DN, r


def tresc():
    DN, r = rig()
    bez = {k: v for k, v in r.items() if k not in ("uwagi", "szerokosc", "glebokosc", "spod")}
    return ("--[[\n\tRigKrola — rig z klocków króla przy Bramie Leśnej (skala 1), WYGENEROWANY przez\n"
            "\tswiat/brama_klodka/dane_krola.py z modułu swiat/postacie/npc_krol.py (funkcja rig_npc pakietu npc_gra).\n"
            "\tUkład jak Rig_<id> pakietu npc_gra + zdarzenia klipu rzutu (sekundy) i kości dłoni. NIE EDYTUJ RĘCZNIE.\n]]\n"
            + DN.STRAZNIK + DN.luau(bez) + "\n")


def main():
    for st in (sys.stdout, sys.stderr):
        if hasattr(st, "reconfigure"):
            st.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--sprawdz", action="store_true")
    a = ap.parse_args()
    tekst = tresc()
    sciezka = os.path.join(ZRODLA, PLIK)
    try:
        with open(sciezka, encoding="utf-8") as f:
            jest = f.read()
    except OSError:
        jest = None
    if a.sprawdz:
        print("RigKrola.luau", "aktualny" if jest == tekst else "NIEAKTUALNY", "(%d znaków)" % len(tekst))
        sys.exit(0 if jest == tekst else 1)
    if jest != tekst:
        with open(sciezka, "w", encoding="utf-8", newline="\n") as f:
            f.write(tekst)
    print("zapisano" if jest != tekst else "bez zmian", os.path.relpath(sciezka, REPO).replace("\\", "/"),
          "(%d znaków)" % len(tekst))


if __name__ == "__main__":
    main()
