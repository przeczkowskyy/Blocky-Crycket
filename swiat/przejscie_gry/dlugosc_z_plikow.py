# -*- coding: utf-8 -*-
"""Długość gry policzona na plikach gry takich, jakie są (bez nakładek z propozycji balansu).

Bohater, potwory, krzywa doświadczenia, jajka i zagroda idą z plików gry; przedmioty z rachunku na prawdziwych
katalogach z 10.12.2026 (pula kuźni, rzadkość Common: broń ok. 6–8% tego, co daje poziom, pancerz ok. 0,9 × poziom,
statystyki ok. 2,2 × poziom). Styl gracza jak w balans_v5.py („typowy”: znane walki w tempie ×2, połowa pomijana).

Użycie:  python -B swiat/przejscie_gry/dlugosc_z_plikow.py [graczy_na_klasę=6] [pakiety, np. bez,starter]
Wynik to symulacja na silniku walki, nie pomiar na graczach.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
if TU not in sys.path:
    sys.path.insert(0, TU)
import balans_v5 as B  # noqa: E402
import symulacja_przejscia as SP  # noqa: E402

REALNE = {"bron": [0.6, 0.3], "pancerz_na_poziom": 0.9, "staty_na_poziom": 2.2, "wzorzec": ["common", "F"]}


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    n = int(argv[0]) if argv else 6
    pakiety = argv[1].split(",") if len(argv) > 1 else ["bez"]
    kr = SP.gra(None)["Ds"]["krzywa"]
    p = dict(B.DZIS, nazwa="gra z plików", krzywa={"a": kr["a"], "b": kr["b"]}, przedmioty=REALNE,
             zagroda=dict(B.V5["zagroda"], poziomy=[{"miejsc": 5, "cena": 0}], stawki_mnoznik=1.0, mnozniki_jajek=None))
    for pak in pakiety:
        s = B.podsumuj(B.policz(p, ["wojownik", "zwiadowca", "mag"], n, pakiet=pak))
        print(B.wiersz("pliki, krzywa %g × L^%g, %s" % (kr["a"], kr["b"], pak), s), flush=True)
        if pak == "bez":
            print(json.dumps({k: {q: round(v, 1) if isinstance(v, float) else v for q, v in d.items()}
                              for k, d in s["krainy"].items()}, ensure_ascii=False))
            print("wydatki:", {k: int(v) for k, v in s["wydane"].items()}, "| rzadkości:", s["rzadkosci"])


if __name__ == "__main__":
    main(sys.argv[1:])
