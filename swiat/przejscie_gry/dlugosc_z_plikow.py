# -*- coding: utf-8 -*-
"""Długość gry policzona na plikach gry takich, jakie są (bez nakładek z propozycji balansu).

Bohater (wzór broni i pancerza z poziomu, pula punktów), potwory, krzywa doświadczenia, jajka i zagroda idą z
plików gry; premia broni z katalogu broni (prosta przez pulę kuźni: premia Broń od poziomu przedmiotu, rzadkość
Common); zbroje z rachunku na prawdziwych katalogach z 10.12.2026 (pancerz ok. 0,9 × poziom, statystyki ok.
2,2 × poziom); oceny F–SSS, mnożnik ciosu, rozrzut broni i koło ocen z ustawień kuźni (D-269).
Styl gracza jak w balans_v5.py („typowy”: znane walki w tempie ×2, połowa pomijana).

Użycie:  python -B swiat/przejscie_gry/dlugosc_z_plikow.py [graczy_na_klasę=6] [--kolo F|S|SSS] [--bez-ocen]
                                                           [--przed-etapem2] [--pakiety bez,starter]
  --kolo           do jakiej oceny typowy gracz kręci kołem ocen (F = nie kręci wcale; domyślnie S)
  --bez-ocen       stan sprzed D-269: wszystkie przedmioty z oceną F, bez mnożnika ciosu i bez koła
  --przed-etapem2  do porównania: liczby sprzed etapu 2 balansu (11.12.2026) — premia broni pięć razy mniejsza,
                   obrażenia z poziomu 8 + 4 × poziom, pancerz z poziomu 3 + 1,5 × poziom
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

ZBROJE = {"pancerz_na_poziom": 0.9, "staty_na_poziom": 2.2, "wzorzec": ["common", "F"]}
PRZED_ETAPEM2 = {"bron": [0.6, 0.3], "bohater": {"bron_baza": 8, "bron_na_poziom": 4, "pancerz_baza": 3.0, "pancerz_na_poziom": 1.5}}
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


def bron_z_katalogu():
    """[a, b]: premia Broń zwykłej broni z puli kuźni ≈ a + b × poziom przedmiotu (prosta najmniejszych kwadratów
    przez katalog broni; bez legend i broni startowej)."""
    with open(os.path.join(REPO, "swiat", "postacie", "bronie_klas_sklep.json"), encoding="utf-8") as f:
        prz = json.load(f)["przedmioty"]
    pkt = [(p["poziom"], p["baza"]["bron"]) for p in prz if p["slot"] == "Weapon" and "bron" in p["baza"]
           and p.get("rzadkosc") != "legendary" and not p.get("tylko_start")]
    n = float(len(pkt))
    sx, sy = sum(x for x, _ in pkt), sum(y for _, y in pkt)
    sxx, sxy = sum(x * x for x, _ in pkt), sum(x * y for x, y in pkt)
    b = (n * sxy - sx * sy) / (n * sxx - sx * sx)
    return [round((sy - b * sx) / n, 3), round(b, 3)]


def liczby(bez_ocen=False, kolo="S", przed_etapem2=False):
    Ds = SP.gra(None)["Ds"]
    kr, W = Ds["krzywa"], Ds["wzor"]
    bohater = {"pula_baza": Ds["pula"]["baza"], "pula_na_poziom": Ds["pula"]["na_poziom"],
               "bron_baza": W["bron_baza"], "bron_na_poziom": W["bron_na_poziom"],
               "pancerz_baza": W["pancerz_baza"], "pancerz_na_poziom": W["pancerz_na_poziom"]}
    p = dict(B.DZIS, nazwa="gra z plików", krzywa={"a": kr["a"], "b": kr["b"]}, bohater=bohater,
             przedmioty=dict(ZBROJE, bron=bron_z_katalogu()),
             zagroda=dict(B.V5["zagroda"], poziomy=[{"miejsc": 5, "cena": 0}], stawki_mnoznik=1.0, mnozniki_jajek=None))
    if not bez_ocen:
        p.update(oceny_z_kuzni())
        if kolo == "F":
            p["rolki_do"] = {}
    if przed_etapem2:
        p["nazwa"] = "gra z plików, przed etapem 2"
        p["przedmioty"] = dict(ZBROJE, bron=PRZED_ETAPEM2["bron"])
        p["bohater"] = dict(p["bohater"], **PRZED_ETAPEM2["bohater"])
    return p


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    liczbowe = [a for a in argv if a.isdigit()]
    n = int(liczbowe[0]) if liczbowe else 6
    kolo = argv[argv.index("--kolo") + 1] if "--kolo" in argv else "S"
    pakiety = argv[argv.index("--pakiety") + 1].split(",") if "--pakiety" in argv else ["bez"]
    bez_ocen, przed = "--bez-ocen" in argv, "--przed-etapem2" in argv
    p = liczby(bez_ocen, kolo, przed)
    B.STYL["ocena_maks"] = kolo
    opis = "bez ocen" if bez_ocen else ("oceny, koło do %s" % kolo if kolo != "F" else "oceny, bez koła")
    if przed:
        opis += ", PRZED ETAPEM 2"
    print("bohater z poziomu: broń %(bron_baza)s + %(bron_na_poziom)s × poziom, pancerz %(pancerz_baza)s + "
          "%(pancerz_na_poziom)s × poziom" % p["bohater"], "| premia broni z katalogu: %s + %s × poziom przedmiotu"
          % tuple(p["przedmioty"]["bron"]))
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
