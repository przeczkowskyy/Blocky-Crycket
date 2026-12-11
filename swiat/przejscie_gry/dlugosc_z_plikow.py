# -*- coding: utf-8 -*-
"""Długość gry policzona na plikach gry takich, jakie są (bez nakładek z propozycji balansu).

Bohater, potwory, krzywa doświadczenia, jajka i zagroda idą z plików gry; przedmioty z rachunku na prawdziwych
katalogach z 10.12.2026 (pula kuźni, rzadkość Common: broń ok. 6–8% tego, co daje poziom, pancerz ok. 0,9 × poziom,
statystyki ok. 2,2 × poziom); oceny F–SSS, mnożnik ciosu, rozrzut broni i koło ocen z ustawień kuźni (D-269).
Styl gracza jak w balans_v5.py („typowy”: znane walki w tempie ×2, połowa pomijana).

Użycie:  python -B swiat/przejscie_gry/dlugosc_z_plikow.py [graczy_na_klasę=6] [--kolo F|S|SSS] [--bez-ocen]
                                                           [--etap2] [--pakiety bez,starter]
  --kolo      do jakiej oceny typowy gracz kręci kołem ocen (F = nie kręci wcale; domyślnie S)
  --bez-ocen  stan sprzed D-269: wszystkie przedmioty z oceną F, bez mnożnika ciosu i bez koła
  --etap2     PROPOZYCJA (nie ma jej w grze): premia broni pięć razy większa, cios z poziomu 8 + 2 × poziom,
              pancerz z poziomu 3 + 0,75 × poziom — do porównania, nie do odczytu „jak jest”
Wynik to symulacja na silniku walki, nie pomiar na graczach.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if TU not in sys.path:
    sys.path.insert(0, TU)
import balans_v5 as B  # noqa: E402
import symulacja_przejscia as SP  # noqa: E402

REALNE = {"bron": [0.6, 0.3], "pancerz_na_poziom": 0.9, "staty_na_poziom": 2.2, "wzorzec": ["common", "F"]}
# ile statystyk przedmiotu trzeba przekręcić kołem, żeby cały przedmiot miał daną ocenę (założenie: zbroja = pancerz
# i dwie statystyki dodatkowe; przy broni liczy się ocena obrażeń)
ROLEK_NA_SLOT = dict({s: 3.0 for s in B.PANCERZE}, Weapon=1.0)


def oceny_z_kuzni():
    """Liczby ocen z ustawień kuźni (plik Pawła — tylko czytany)."""
    with open(os.path.join(REPO, "swiat", "kuznia", "ustawienia.json"), encoding="utf-8") as f:
        u = json.load(f)["oceny"]
    if u.get("start") != "F":
        raise SystemExit("koło ocen startuje od „%s” — ten rachunek zna tylko start od F" % u.get("start"))
    kol, wagi = u["kolejnosc"], u["wagiWykucia"]
    suma = float(sum(wagi.values()))
    # średnia liczba rolek, żeby dojść od F do oceny: każda próba zaczyna od F, pierwsze pudło ją kończy
    rolki, p, e = {kol[0]: 0.0}, 1.0, 0.0
    for a, b in zip(kol, kol[1:]):
        e += p
        p *= u["szansaAwansu"][a]
        rolki[b] = e / p
    return {"oceny": dict(u["mnoznik"]), "cios_oceny": dict(u["mnoznikCiosu"]),
            "oceny_przy_wykuciu": {o: wagi[o] / suma for o in kol}, "rolki_do": rolki, "rolka": dict(u["kosztRolki"]),
            "rozrzut_broni": (u["rozrzutBroni"]["min"], u["rozrzutBroni"]["max"]), "rolek_na_slot": ROLEK_NA_SLOT,
            "kolo_od_F": True}


def liczby(bez_ocen=False, kolo="S", etap2=False):
    kr = SP.gra(None)["Ds"]["krzywa"]
    p = dict(B.DZIS, nazwa="gra z plików", krzywa={"a": kr["a"], "b": kr["b"]}, przedmioty=REALNE,
             zagroda=dict(B.V5["zagroda"], poziomy=[{"miejsc": 5, "cena": 0}], stawki_mnoznik=1.0, mnozniki_jajek=None))
    if not bez_ocen:
        p.update(oceny_z_kuzni())
        if kolo == "F":
            p["rolki_do"] = {}
    if etap2:
        p["nazwa"] = "gra z plików + etap 2"
        p["przedmioty"] = dict(REALNE, bron=[REALNE["bron"][0] * 5, REALNE["bron"][1] * 5])
        p["bohater"] = dict(p["bohater"], bron_na_poziom=2, pancerz_na_poziom=0.75)
    return p


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    liczbowe = [a for a in argv if a.isdigit()]
    n = int(liczbowe[0]) if liczbowe else 6
    kolo = argv[argv.index("--kolo") + 1] if "--kolo" in argv else "S"
    pakiety = argv[argv.index("--pakiety") + 1].split(",") if "--pakiety" in argv else ["bez"]
    bez_ocen, etap2 = "--bez-ocen" in argv, "--etap2" in argv
    p = liczby(bez_ocen, kolo, etap2)
    B.STYL["ocena_maks"] = kolo
    opis = "bez ocen" if bez_ocen else ("oceny, koło do %s" % kolo if kolo != "F" else "oceny, bez koła")
    if etap2:
        opis += ", ETAP 2"
    for pak in pakiety:
        s = B.podsumuj(B.policz(p, ["wojownik", "zwiadowca", "mag"], n, pakiet=pak))
        print(B.wiersz("pliki, %s, %s" % (opis, pak), s), flush=True)
        if pak == "bez" and "krainy" in s:
            print(json.dumps({k: {q: round(v, 1) if isinstance(v, float) else v for q, v in d.items()}
                              for k, d in s["krainy"].items()}, ensure_ascii=False))
            print("wydatki:", {k: int(v) for k, v in s["wydane"].items()}, "| rolek koła:", int(s.get("rolek", 0)),
                  "| rzadkości:", s["rzadkosci"])


if __name__ == "__main__":
    main(sys.argv[1:])
