#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Eksport przebudowanych petów jajka Dżungli z podglądu w Studio do danych modeli (Paweł, 29.11.2026).

    python tools/studio_mcp.py luau tools/studio/pety_dzungli_podglad.luau   # najpierw: podgląd w trybie Edit
    python -B tools/pety_dzungli_eksport.py                                  # zapis swiat/postacie/przebudowa_dane/*.json
    python -B swiat/pety_proba/dane_petow.py                                 # rigi i dane petów
    python -B swiat/pety_proba/zbuduj.py --skrypty                           # moduły do Studio (tryb Edit)

Tylko odczyt Studio (tryb Edit — w Play części podglądu się ruszają). Dalej: swiat/postacie/przebudowa_pawla.py.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(TU)
sys.path.insert(0, TU)
from studio_mcp import StudioMCP, first_studio_id  # noqa: E402

PETY = [("ananasik", "Pineapplet"), ("leniwczyk", "Lazy Sloth"), ("tukanik", "Toucanet"), ("posazek", "Ruin Idol"),
        ("jaguarek", "Jaguar Cub")]
SZABLON = os.path.join(TU, "studio", "pety_dzungli_eksport.luau")
CEL = os.path.join(REPO, "swiat", "postacie", "przebudowa_dane")


def main():
    kod = open(SZABLON, encoding="utf-8").read()
    os.makedirs(CEL, exist_ok=True)
    with StudioMCP() as s:
        okna = [o for o in s.studios() if isinstance(o, dict)]
        sid = first_studio_id(s)
        tryb = next((o.get("mode") for o in okna if o.get("id") == sid), None)
        if tryb != "Edit":
            print("STOP: Studio nie jest w trybie Edit (%s) — w Play części podglądu się ruszają." % tryb)
            return 1
        for pet_id, nazwa in PETY:
            r = s.call("execute_luau", {"code": kod.replace("__PET__", nazwa), "datamodel_type": "Edit", "studio_id": sid})
            tekst = r["text"].strip()
            if r["is_error"] or not tekst.startswith("{"):
                print("BŁĄD %s: %s" % (pet_id, tekst[:300]))
                return 1
            dane = json.loads(tekst)
            kosci = {}
            for c in dane["czesci"]:
                kosci[c["kosc"]] = kosci.get(c["kosc"], 0) + 1
            with open(os.path.join(CEL, pet_id + ".json"), "w", encoding="utf-8", newline="\n") as f:
                f.write('{"nazwa": %s, "zrodlo": "tools/studio/pety_dzungli_podglad.luau", "czesci": [\n' % json.dumps(dane["nazwa"]))
                f.write(",\n".join(" " + json.dumps(c, ensure_ascii=False, sort_keys=True) for c in dane["czesci"]))
                f.write("\n]}\n")
            print("%-10s %3d części  %s" % (pet_id, len(dane["czesci"]), kosci))
    return 0


if __name__ == "__main__":
    sys.exit(main())
