# -*- coding: utf-8 -*-
"""Długość gry policzona na plikach gry takich, jakie są (bez nakładek z propozycji balansu).

Bohater (wzór broni i pancerza z poziomu, pula punktów), potwory, krzywa doświadczenia, jajka i zagroda idą z
plików gry; premia broni z katalogu broni (prosta przez pulę kuźni: premia Broń od poziomu przedmiotu, rzadkość
Common); zbroje z rachunku na prawdziwych katalogach z 10.12.2026 (pancerz ok. 0,9 × poziom, statystyki ok.
2,2 × poziom); oceny F–SSS, mnożnik ciosu, rozrzut broni i koło ocen z ustawień kuźni (D-269).
Styl gracza jak w balans_v5.py („typowy”: znane walki w tempie ×2, połowa pomijana).

Użycie:  python -B swiat/przejscie_gry/dlugosc_z_plikow.py [graczy_na_klasę=6] [--kolo F|S|SSS] [--bez-ocen]
                                                           [--przed-etapem2] [--pakiety bez,starter] [--bez-kuzni]
  --kolo           do jakiej oceny typowy gracz kręci kołem ocen (F = nie kręci wcale; domyślnie S)
  --bez-ocen       stan sprzed D-269: wszystkie przedmioty z oceną F, bez mnożnika ciosu i bez koła
  --bez-kuzni      gracz nie kuje i nie wraca do miasta — same walki od startu do Strażnika Dżungli (14.12.2026,
                   uwaga Pawła: „przeszedł całą grę bez wykucia ani jednego przedmiotu, spamił walki”); bez petów i drzewka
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
    start = u.get("start", "F")
    if start not in ("F", "obecna"):
        raise SystemExit("koło ocen startuje od „%s” — ten rachunek zna start od F albo od obecnej oceny" % start)
    kol, wagi = u["kolejnosc"], u["wagiWykucia"]
    suma = float(sum(wagi.values()))
    # średnia liczba rolek, żeby dojść od F do oceny: „F” — każda próba zaczyna od F, pierwsze pudło ją kończy;
    # „obecna” (ustawienie Pawła od 12–13.12) — koło startuje od oceny przedmiotu, pudło niczego nie zabiera,
    # więc każdy stopień kosztuje średnio 1 / szansa rolek
    rolki, p, e = {kol[0]: 0.0}, 1.0, 0.0
    for a, b in zip(kol, kol[1:]):
        if start == "obecna":
            e += 1.0 / u["szansaAwansu"][a]
            rolki[b] = e
            continue
        e += p
        p *= u["szansaAwansu"][a]
        rolki[b] = e / p
    return {"oceny": dict(u["mnoznik"]), "cios_oceny": dict(u["mnoznikCiosu"]),
            "oceny_przy_wykuciu": {o: wagi[o] / suma for o in kol}, "rolki_do": rolki, "rolka": dict(u["kosztRolki"]),
            "rozrzut_broni": (u["rozrzutBroni"]["min"], u["rozrzutBroni"]["max"]), "rolek_na_slot": ROLEK_NA_SLOT,
            "kolo_od_F": start == "F"}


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
    # D-272 (14.12.2026): stan gracza mnoży wpisy kowala i kuźni (broń, pancerz, statystyki) przy złożeniu bohatera
    xs = (Ds.get("modyfikatory", {}).get("sprzet") or {}).get("mnoznik", 1)
    if xs != 1:
        I = p["przedmioty"]
        I["bron"] = [I["bron"][0] * xs, I["bron"][1] * xs]
        I["pancerz_na_poziom"], I["staty_na_poziom"] = I["pancerz_na_poziom"] * xs, I["staty_na_poziom"] * xs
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
    bez_kuzni = "--bez-kuzni" in argv
    # 14.12.2026 (Karol: „sprzęt ma dawać dużo większe statystyki niż poziom… samym levelem po 100 godzin”):
    # --poziom-x F mnoży przyrost siły z poziomu (broń, pancerz, punkty statystyk na poziom), --sprzet-x G mnoży siłę
    # z przedmiotów (premia broni, pancerz i statystyki zbroi), --limit-h H wydłuża limit przebiegu (domyślnie 25 h)
    def _liczba(flaga, dom):
        return float(argv[argv.index(flaga) + 1]) if flaga in argv else dom
    fx, gx = _liczba("--poziom-x", 1.0), _liczba("--sprzet-x", 1.0)
    B.CZAS["limit_min"] = _liczba("--limit-h", 25.0) * 60.0
    if fx != 1.0:
        for k in ("bron_na_poziom", "pancerz_na_poziom", "pula_na_poziom"):
            p["bohater"][k] = p["bohater"][k] * fx
    if gx != 1.0:
        I = p["przedmioty"]
        I["bron"] = [I["bron"][0] * gx, I["bron"][1] * gx]
        I["pancerz_na_poziom"], I["staty_na_poziom"] = I["pancerz_na_poziom"] * gx, I["staty_na_poziom"] * gx
    if "--sufit" in argv:                               # np. --sufit las=12,bagno=26,dzungla=45 (propozycja 14.12)
        p["sufit_krainy"] = {k: int(v) for k, v in (x.split("=") for x in argv[argv.index("--sufit") + 1].split(","))}
        p["ponad_sufit_xp"] = float(argv[argv.index("--ponad") + 1]) if "--ponad" in argv else 0.1
    if bez_kuzni:
        B.STYL["wsad"] = 10 ** 9                      # wsadu nigdy nie ma → ani wykucia, ani wizyt w mieście
    opis = "bez ocen" if bez_ocen else ("oceny, koło do %s" % kolo if kolo != "F" else "oceny, bez koła")
    if przed:
        opis += ", PRZED ETAPEM 2"
    if bez_kuzni:
        opis = "BEZ KUŹNI (same walki)"
    if fx != 1.0 or gx != 1.0:
        opis += ", poziom ×%s, sprzęt ×%s" % (fx, gx)
    if "sufit_krainy" in p:
        opis += ", sufit %s" % p["sufit_krainy"]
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
