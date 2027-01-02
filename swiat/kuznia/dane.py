#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generator danych kuźni (swiat/kuznia, D-214) — z ustawienia.json i katalogu kowala (swiat/kowal_proba/dane.py →
przedmioty z katalogów swiat/postacie/*sklep*.json; tylko odczyt).

    python -B swiat/kuznia/dane.py            # zapisuje zrodla/DaneKuzni.luau
    python -B swiat/kuznia/dane.py --sprawdz  # tylko sprawdza, czy plik jest aktualny (kod 1, gdy nie)

Pula wykuwania: przedmioty kowala stopni las / bagno / dzungla (+ katalogi setów, w tym Pustyni) (bez stopnia startowego — zestaw startowy klasy gracz
ma od początku), klasa × slot × kraina. Co sprawdza (błąd = BladDanych): po 5 składników na krainę, każdy gatunek ma dokładnie
jeden składnik i istnieje w danych potworów krain (DanePotworow*.luau), znane krainy, rangi i sloty, tabela szans
rośnie w szczęściu, koszty dodatnie. Przypadki wzorcowe liczy lustro logika_kuzni.py — LogikaKuzni.luau sprawdza je
w Studio (atrybut ZgodnoscLogiki) i w testach (luau_mini).
"""
import hashlib
import importlib.util
import json
import os
import random
import re
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if TU not in sys.path:
    sys.path.insert(0, TU)
import logika_kuzni as LK  # noqa: E402

ZRODLA = os.path.join(TU, "zrodla")
PLIK_DANYCH = os.path.join(ZRODLA, "DaneKuzni.luau")
# przypadki wzorcowe w osobnym module (5.12.2026): Source jednego skryptu Roblox ma limit 200 000 znaków,
# a przypadki zajmowały prawie połowę DaneKuzni — po rozdzieleniu pula przedmiotów może dalej rosnąć
PLIK_PRZYPADKOW = os.path.join(ZRODLA, "DaneKuzniPrzypadki.luau")
# Karol 22.12 (zadanie: przedmioty Gór i nowe Unique): druga połowa listy — jeden moduł miał 199 027 z 200 000 znaków
PLIK_PRZYPADKOW2 = os.path.join(ZRODLA, "DaneKuzniPrzypadki2.luau")
KOWAL = os.path.join(REPO, "swiat", "kowal_proba")
POTWORY = [os.path.join(REPO, "swiat", "las_pas_gra", "zrodla", "DanePotworowPasa.luau"),
           os.path.join(REPO, "swiat", "bagno_pas_gra", "zrodla", "DanePotworowBagna.luau"),
           os.path.join(REPO, "swiat", "dzungla_pas_gra", "zrodla", "DanePotworowDzungli.luau"),
           # Karol 17.12 (zadanie: kuźnia Pustyni — D-299): czwarta kraina
           os.path.join(REPO, "swiat", "pustynia_pas_gra", "zrodla", "DanePotworowPustyni.luau"),
           # Karol 21.12 (zadanie: Góry — D-319): piąta kraina; plik powstanie razem z warstwą gry pasa Gór
           os.path.join(REPO, "swiat", "gory_pas_gra", "zrodla", "DanePotworowGor.luau")]
POTWORY = [p for p in POTWORY if os.path.isfile(p) or "gory_pas_gra" not in p]
RANGI = ("zwykly", "rzadki", "straznik")
NIL = LK.NIL


class BladDanych(Exception):
    pass


def _modul(nazwa, sciezka):
    if nazwa in sys.modules:
        return sys.modules[nazwa]
    spec = importlib.util.spec_from_file_location(nazwa, sciezka)
    m = importlib.util.module_from_spec(spec)
    sys.modules[nazwa] = m
    spec.loader.exec_module(m)
    return m


def kowal():
    """Moduł dane.py kowala (katalog przedmiotów i zapis Luau) — pod własną nazwą, bez kolizji z tym plikiem."""
    if KOWAL not in sys.path:
        sys.path.append(KOWAL)
    return _modul("dane_kowala_dla_kuzni", os.path.join(KOWAL, "dane.py"))


def ustawienia():
    """Ustawienia kuźni bez krain z „otwarta”: false (Karol 21.12, zadanie: Góry — D-319): taka kraina, jej składniki i
    przedmioty nie wchodzą do danych gry. Otwarcie = usunięcie pola „otwarta” (albo true) i ponowne wygenerowanie."""
    with open(os.path.join(TU, "ustawienia.json"), encoding="utf-8") as f:
        U = json.load(f)
    zamkniete = {k for k, v in U["krainy"].items() if v.get("otwarta") is False}
    U["krainy"] = {k: v for k, v in U["krainy"].items() if k not in zamkniete}
    U["skladniki"] = [s for s in U["skladniki"] if s["kraina"] not in zamkniete]
    for tabela in (U["koszty"]["wykucie"], U["koszty"]["zaklecie"], U["dodatkowa"]["wartosc"]):
        for k in zamkniete:
            tabela.pop(k, None)
    U["_zamkniete"] = sorted(zamkniete)
    return U


def _otwarte(przedmioty):
    zamkniete = set(ustawienia()["_zamkniete"])
    return [p for p in przedmioty if p.get("stopien") not in zamkniete]


def gatunki_potworow():
    """Identyfikatory gatunków z danych potworów krain (klucze tabeli gatunki = { id = { nazwa = …"""
    wynik = set()
    for p in POTWORY:
        with open(p, encoding="utf-8") as f:
            tekst = f.read()
        wynik |= set(re.findall(r"^\t\t([a-z_]+) = \{ nazwa = ", tekst, re.M))
    return wynik


def poziomy_stref():
    """D-283: gatunek → najniższy poziom jego strefy (strefy = { … gatunek = "x", … poziomy = { a, b } …) — sprawdza,
    że pozycje składników w krainie idą po kolei stref (dalej w krainie = dalsza pozycja)."""
    wynik = {}
    for p in POTWORY:
        ostatni = None
        with open(p, encoding="utf-8") as f:
            for linia in f:
                m = re.match(r'\s*gatunek = "([a-z_]+)"', linia)
                if m:
                    ostatni = m.group(1)
                m = re.match(r"\s*poziomy = \{ (\d+), (\d+) \}", linia)
                if m and ostatni and ostatni not in wynik:
                    wynik[ostatni] = int(m.group(1))
    return wynik


# stopień przedmiotu (grade setu) z katalogów → klucz reguły szanse.stopnie_wg_rzadkosci
# D-285 (Karol 16.12.2026): stopień „rzadki” — sety Rare (swiat/postacie/rzadkie_sety.py), wypadają przy rzucie Rare
STOPNIE = {None: "zwykly", "zwykly": "zwykly", "common": "zwykly", "rzadki": "rzadki", "rare": "rzadki",
           "epicki": "epicki", "epic": "epicki", "legendary": "legendary", "legendarny": "legendary", "unique": "unique"}
POSTACIE = os.path.join(REPO, "swiat", "postacie")
KATALOGI_STOPNI = ["bronie_klas_sklep.json", "zestawy_sklep.json", "pula_wojownika_sklep.json"]
KATALOGI_ZBROI_KUZNI = ["zbroje_gladkie_krainy_sklep.json", "zbroje_gladkie_sklep.json",
                        "zbroje_gladkie_unique_sklep.json",
                        "zbroje_gladkie_las_sklep.json",   # D-285 (16.12): sety epickie i legendarne Lasu (sety_las_sklep.py)
                        "zbroje_gladkie_pustynia_sklep.json",   # Karol 17.12 (zadanie: kuźnia Pustyni — D-299): sety_pustynia_sklep.py
                        "zbroje_gladkie_gory_sklep.json"]   # Karol 21.12 (zadanie: Góry — D-319): sety_gory_sklep.py
# Paweł 15.12.2026 („nie widzę unique broni, a są”): bronie i tarcza Unique w puli kuźni na zasadach D-230
# (tylko przy rzucie Unique, w każdej krainie) — kowal nadal ich nie czyta
KATALOGI_BRONI_KUZNI = ["bronie_unique_sklep.json",
                        "bronie_las_legendy_sklep.json",   # D-285 (16.12): bronie setów Lasu, stopień „las” (sety_las_sklep.py)
                        "bronie_pustynia_sklep.json",      # Karol 17.12 (zadanie: kuźnia Pustyni): bronie i tarcze setów Pustyni
                        # Karol 18.12 (zadanie: stare bronie zestawów): 20 dawnych broni zestawów pod id klasyk_*, na
                        # szczeblach zwykłych przedmiotów krain (swiat/postacie/bronie_stare_zestawy_sklep.py)
                        "bronie_stare_zestawy_sklep.json",
                        "bronie_gory_sklep.json"]          # Karol 21.12 (zadanie: Góry — D-319): sety_gory_sklep.py

# D-333 (Paweł 24.12.2026): legendarne sety klas za Robuxy (swiat/postacie/sety_premium_sklep.py). Przedmioty z polem
# „sklep” są w D.przedmioty (egzemplarz, UPGRADE, zaklęcia, sprzedaż i Index działają jak zwykle), ale NIE ma ich
# w pulach ani w katalogu klasy — nie da się ich wykuć ani wylosować. Przyznaje je serwer (D.setySklepu, L.nadajSet).
KATALOGI_SKLEPU = ["zbroje_gladkie_premium_sklep.json", "bronie_premium_sklep.json"]
OCENA_SETU_SKLEPU = "F"   # ocena startowa każdej części; wyżej gracz ulepsza je sam w oknie UPGRADE


def _przedmioty_katalogu(nazwa):
    sciezka = os.path.join(POSTACIE, nazwa)
    if not os.path.isfile(sciezka):
        return []
    with open(sciezka, encoding="utf-8") as f:
        return list(json.load(f)["przedmioty"])


def stopnie_katalogow():
    """id → stopień (zwykly / rzadki / epicki / legendary / unique) przedmiotów kowala z polem rzadkosc."""
    w = {}
    for nazwa in KATALOGI_STOPNI:
        for p in _przedmioty_katalogu(nazwa):
            if p.get("rzadkosc") not in STOPNIE:
                raise BladDanych("%s: %s ma nieznany stopień %r" % (nazwa, p["id"], p.get("rzadkosc")))
            w[p["id"]] = STOPNIE[p.get("rzadkosc")]
    return w


def zbroje_kuzni():
    """Zbroje gładkie (części zestawów, bez broni) — pula wyłącznie kuźni (Q166 b)."""
    w = []
    for nazwa in KATALOGI_ZBROI_KUZNI:
        w += [p for p in _przedmioty_katalogu(nazwa) if not p.get("czesci") and p["slot"] != "Weapon"]
    return _otwarte(w)


def bronie_kuzni():
    """Bronie i tarcze Unique z osobnego katalogu — pula wyłącznie kuźni (Paweł 15.12.2026)."""
    w = []
    for nazwa in KATALOGI_BRONI_KUZNI:
        w += [p for p in _przedmioty_katalogu(nazwa) if p["slot"] in ("Weapon", "OffHand")]
    return _otwarte(w)


def podstawa():
    U = ustawienia()
    DK = kowal()
    UK = DK.ustawienia()
    # Karol 16.12.2026 (noc): gra jest po angielsku — nazwy przedmiotów z pola nazwa_en katalogów (te same co w oknie
    # Index, IndeksPrzedmioty); polskie zostają tylko w katalogach swiat/postacie
    P, _czesci, _klasy = DK.przedmioty(UK, DK.katalog(), DK.katalog_sklepu(), angielskie=True)
    krainy = U["krainy"]
    kolejnosc_krain = sorted(krainy, key=lambda k: krainy[k]["nr"])
    if [krainy[k]["nr"] for k in kolejnosc_krain] != list(range(1, len(krainy) + 1)):
        raise BladDanych("krainy: numery 1..n bez przerw")
    sloty = U["sloty"]
    # składniki
    sk = U["skladniki"]
    # Karol 17.12 (zadanie: kuźnia Pustyni): liczba składników = krainy × pozycje (sprawdzane niżej), nie stałe 15
    if len({s["id"] for s in sk}) != len(sk) or len({s["gatunek"] for s in sk}) != len(sk):
        raise BladDanych("składniki: różne id i różne gatunki")
    znane = gatunki_potworow()
    for s in sk:
        if s["kraina"] not in krainy or s["ranga"] not in RANGI:
            raise BladDanych("składnik %s: kraina albo ranga spoza ustawień" % s["id"])
        if s["gatunek"] not in znane:
            raise BladDanych("składnik %s: gatunek %s nie istnieje w danych potworów" % (s["id"], s["gatunek"]))
    # D-283 (Karol 15.12.2026): pozycja składnika w krainie zamiast szczęścia — zwykłe potwory w kolejności listy
    # (= kolejność stref), potem rzadki, na końcu Strażnik; sprawdzane z poziomami stref w danych potworów
    # Karol 16.12.2026 (noc): nazwa składnika po angielsku (nazwa_en w ustawieniach; polska zostaje w ustawieniach)
    skladniki = [{"id": s["id"], "nazwa": s.get("nazwa_en") or s["nazwa"], "gatunek": s["gatunek"], "kraina": s["kraina"],
                  "ranga": s["ranga"]} for s in sk]
    skladniki.sort(key=lambda s: (krainy[s["kraina"]]["nr"], RANGI.index(s["ranga"])))
    strefy = poziomy_stref()
    pozycji = None
    for k in krainy:
        lista = [s for s in skladniki if s["kraina"] == k]
        for i, s in enumerate(lista):
            s["pozycja"] = i + 1
        if pozycji is None:
            pozycji = len(lista)
        if len(lista) != pozycji or pozycji < 2:
            raise BladDanych("składniki: każda kraina ma tyle samo składników (pozycje 1..n)")
        prog = [strefy.get(s["gatunek"]) for s in lista]
        if None in prog or prog != sorted(prog):
            raise BladDanych("składniki %s: pozycje nie idą po kolei stref potworów (%s)" % (k, prog))
    # pula: przedmioty kowala stopni krain, klasa × slot × kraina
    przedmioty, pule, katalog = {}, {}, {}
    stopnie = stopnie_katalogow()
    for pid, p in sorted(P.items(), key=lambda kv: (kv[1]["klasa"], kv[1]["nrStopnia"], sloty.index(kv[1]["slot"])
                                                    if kv[1]["slot"] in sloty else 99, kv[1]["poziom"], kv[0])):
        if p["stopien"] not in krainy:
            continue  # stopień startowy (pulaBezStartowych)
        if p.get("tylkoStart"):
            continue  # D-240 (Paweł 6.12.2026): broń tylko z zestawu podstawowego klasy — nie da się jej wykuć
        if p["slot"] not in sloty:
            raise BladDanych("przedmiot %s: slot %s spoza ustawień" % (pid, p["slot"]))
        przedmioty[pid] = {"id": pid, "nazwa": p["nazwa"], "slot": p["slot"], "klasa": p["klasa"],
                           "kraina": p["stopien"], "poziom": p["poziom"], "baza": dict(p["baza"]),
                           "stopien": stopnie.get(pid, "zwykly")}
        pule.setdefault(p["klasa"], {}).setdefault(p["slot"], {}).setdefault(p["stopien"], []).append(pid)
        katalog.setdefault(p["klasa"], []).append(pid)
    # Q166 (b), Paweł 5.12: zbroje gładkie (Bagno, Dżungla, legendy, Unique) wyłącznie z kuźni — nie ma ich u kowala
    bronie_u = {b["id"] for b in bronie_kuzni()}
    for z in zbroje_kuzni() + bronie_kuzni():
        pid = z["id"]
        if pid in przedmioty:
            raise BladDanych("zbroja gładka %s: id już jest w puli kowala" % pid)
        if z["slot"] not in sloty or (z["slot"] == "Weapon" and pid not in bronie_u):
            raise BladDanych("zbroja gładka %s: slot %s" % (pid, z["slot"]))
        st = STOPNIE.get(z.get("rzadkosc"), "zwykly")
        gdzie = [z["stopien"]] if z.get("stopien") else list(kolejnosc_krain)  # Unique: każda kraina
        for k in gdzie:
            if k not in krainy:
                raise BladDanych("zbroja gładka %s: kraina %s" % (pid, k))
        # Karol 18.12 (zadanie: statystyki ×10): katalogi w dawnych punktach, baza × skala jak u kowala (skaluj_staty)
        przedmioty[pid] = {"id": pid, "nazwa": z.get("nazwa_en") or z["nazwa"], "slot": z["slot"], "klasa": z["klasa"],
                           "kraina": gdzie[-1], "poziom": z["poziom"], "baza": DK.skaluj_staty(dict(z["baza"])),
                           "stopien": st}
        for k in gdzie:
            pule.setdefault(z["klasa"], {}).setdefault(z["slot"], {}).setdefault(k, []).append(pid)
        katalog.setdefault(z["klasa"], []).append(pid)
    zapas_szczebli(krainy, kolejnosc_krain, pule, przedmioty)
    sety_sklepu = sety_za_robuxy(przedmioty, krainy, sloty, DK)
    staty = [s[0] for s in UK["statystyki"]]
    for s in U["dodatkowa"]["statystyki"]:
        if s not in staty:
            raise BladDanych("dodatkowa statystyka %s spoza statystyk kowala" % s)
    SS = U["szanse"]["stale"]
    if sorted(k for k in SS if not k.startswith("_")) != sorted(U["rzadkosci"]["kolejnosc"]) or \
            any(SS[r] < 0 for r in U["rzadkosci"]["kolejnosc"]) or \
            abs(sum(SS[r] for r in U["rzadkosci"]["kolejnosc"]) - 100) > 1e-9:
        raise BladDanych("szanse.stale: procent dla każdej rzadkości, ≥ 0, suma 100")
    DR = U["drabina"]
    if not (DR["wyzej"]["odSztuk"] >= 0 and 0 <= DR["wyzej"]["naSztuke"] <= 100 and 0 <= DR["wyzej"]["maks"] <= 100):
        raise BladDanych("drabina.wyzej: odSztuk ≥ 0, naSztuke i maks 0..100")
    if not (0 <= U["szanse"]["drzewko"]["maks"] <= 100):
        raise BladDanych("szanse.drzewko.maks 0..100")
    # Paweł 22.12.2026 (D-323): premia Legendary za lepsze składniki — punkty ≥ 0 dla każdej rangi, maks 0..100
    IL = U["szanse"]["ilosc"]   # Paweł 23.12.2026: procenty rosną z liczbą składników
    if not (IL["od"] >= 0) or not IL["naSztuke"] or any(
            r not in U["rzadkosci"]["kolejnosc"][1:] or v < 0 or v * (U["granice"]["max"] - IL["od"]) > U["szanse"]["drzewko"]["maks"]
            for r, v in IL["naSztuke"].items()):
        raise BladDanych("szanse.ilosc: od ≥ 0, naSztuke ≥ 0 dla rzadkości wyższych od pierwszej, przy pełnym wsadzie najwyżej drzewko.maks")
    SK = U["szanse"]["skladniki"]
    if SK["rzadkosc"] not in U["rzadkosci"]["kolejnosc"][1:] or sorted(SK["naSztuke"]) != ["rzadki", "straznik", "zwykly"] or \
            any(v < 0 for v in SK["naSztuke"].values()) or not (0 <= SK["maks"] <= 100):
        raise BladDanych("szanse.skladniki: rzadkosc wyższa od pierwszej, naSztuke ≥ 0 dla każdej rangi, maks 0..100")
    # Karol 20.12 (zadanie: D-309 litość Legendary): ukryta litość — rzadkość z listy, od ≥ 1 wykucia, przyrost 0..100 pkt
    # na wykucie, zabiera = rzadkości niższe od litości (bez niej samej)
    LI = U["ochrona"].get("litosc")
    if LI is not None:
        Kr = U["rzadkosci"]["kolejnosc"]
        if LI.get("rzadkosc") not in Kr or not (isinstance(LI.get("od"), int) and LI["od"] >= 1) or \
                not (0 < LI.get("naWykucie", 0) <= 100) or not LI.get("zabiera") or \
                any(r not in Kr or Kr.index(r) >= Kr.index(LI["rzadkosc"]) for r in LI["zabiera"]):
            raise BladDanych("ochrona.litosc: rzadkosc z kolejności, od ≥ 1, naWykucie 0..100, zabiera = niższe rzadkości")
    for k in krainy:
        if U["koszty"]["wykucie"].get(k, 0) < 1:
            raise BladDanych("koszty.wykucie.%s ≥ 1" % k)
    R = U["rzadkosci"]
    D = {
        "wersja": 1, "status": U["status"], "decyzja": U["decyzja"], "kontener": U["kontener"], "prefiks": U["prefiks"],
        "wersjaDanych": U["wersjaDanych"],
        "zdalne": dict(U["zdalne"]),
        "stan": dict(U["stan"]),
        "kowal": dict(U["kowal"]),
        "kontenery": list(U["kontenery_walk"]["kontenery"]), "sygnalWyniku": U["kontenery_walk"]["sygnal"],
        "granice": dict(U["granice"]),
        "lup": {r: dict(U["lup"][r]) for r in RANGI},
        "pozycji": pozycji,
        "drabina": {"wyzej": {k: v for k, v in U["drabina"]["wyzej"].items() if not k.startswith("_")},
                    "limitPoziomu": bool(U["drabina"]["limitPoziomu"]),
                    "uniqueBezLimitu": bool(U["drabina"]["uniqueBezLimitu"])},
        "krainy": {k: {"nr": v["nr"], "nazwa": v["nazwa"]} for k, v in krainy.items()},
        "kolejnoscKrain": kolejnosc_krain,
        "skladniki": skladniki,
        # 6.12.2026 (propozycja Karola z 5.12, zadanie Pawła): dawne id (stopnie D-106, zdjęte z gry 5.12) → przedmiot
        # puli tej samej klasy i slotu; czystyEgzemplarz podmienia id wykutego egzemplarza zamiast go wyrzucać
        "zamienniki": {k: v for k, v in sorted(DK.zamienniki(P, DK.katalog_sklepu()).items()) if v in przedmioty},
        "skladnikPoId": {s["id"]: s for s in skladniki},
        "gatunki": {s["gatunek"]: s["id"] for s in skladniki},
        "sloty": list(sloty),
        "zakladki": U["zakladki"],
        "klasyGracza": dict(UK["klasy_gracza"]), "klasaDomyslna": UK["klasa_domyslna"],
        "przedmioty": przedmioty, "pule": pule, "katalog": katalog, "setySklepu": sety_sklepu,
        "statystyki": staty,
        "koszty": U["koszty"],
        "szanse": U["szanse"],
        # Karol 20.12 (zadanie: D-309 litość Legendary): ochrona z litością (bez pól komentarza)
        "ochrona": {k: (dict(v) if isinstance(v, dict) else v) for k, v in U["ochrona"].items() if not k.startswith("_")},
        "rzadkosci": {"kolejnosc": list(R["kolejnosc"]), **{r: dict(R[r]) for r in R["kolejnosc"]}},
        "rzut": dict(U["rzut"]),
        # Karol 18.12 (zadanie: statystyki ×10, D-280): wartość statystyki dodatkowej (ustawienia w dawnych punktach)
        # × skala; skalaStatystyk = skala egzemplarzy w profilu — czyste() mnoży egzemplarze zapisane przed skalą
        "dodatkowa": dict(U["dodatkowa"], wartosc={k: v * DK.SKALA for k, v in U["dodatkowa"]["wartosc"].items()
                                                   if not k.startswith("_")}),
        "skalaStatystyk": DK.SKALA,
        "limity": dict(U["limity"]),
        "egzemplarzeMaks": U["egzemplarzeMaks"], "skladnikMaks": U["skladnikMaks"],
        "testy": dict(U["testy"]),
        "teksty": dict(U["teksty"]),
    }
    D["szanse"] = {"stale": {r: U["szanse"]["stale"][r] for r in R["kolejnosc"]},
                   "drzewko": {k: v for k, v in U["szanse"]["drzewko"].items() if not k.startswith("_")},
                   "ilosc": {k: v for k, v in U["szanse"]["ilosc"].items() if not k.startswith("_")},
                   "skladniki": {k: v for k, v in U["szanse"]["skladniki"].items() if not k.startswith("_")}}
    D["stopnieRzadkosci"] = {r: [list(g) for g in grupy] for r, grupy in U["szanse"]["stopnie_wg_rzadkosci"].items()
                             if not r.startswith("_")}
    for r in R["kolejnosc"]:
        grupy = D["stopnieRzadkosci"].get(r)
        if not grupy or any(st not in STOPNIE.values() for g in grupy for st in g):
            raise BladDanych("szanse.stopnie_wg_rzadkosci.%s: lista grup stopni %s" % (r, sorted(set(STOPNIE.values()))))
    D["enchanter"] = enchanter(U, R, krainy, sloty)
    D["oceny"] = oceny(U, krainy)
    D["sprzedaz"] = sprzedaz(U, R, krainy)
    S = U["scenka"]
    D["scenka"] = {k: (dict(v) if isinstance(v, dict) else v) for k, v in S.items() if not k.startswith("_")}
    for r in R["kolejnosc"]:
        if not re.fullmatch(r"[0-9A-F]{6}", R[r].get("kolor", "")):
            raise BladDanych("rzadkosci.%s.kolor: sześć cyfr szesnastkowych (scenki)" % r)
    if not (0 < S["czasS"] <= 6 and 10 <= S["zasiegSt"] <= 200):
        raise BladDanych("scenka: czasS 0..6 s, zasiegSt 10..200")
    return D


def sety_za_robuxy(przedmioty, krainy, sloty, DK):
    """D-333: dopisuje przedmioty setów za Robuxy do `przedmioty` (pole sklep = id pozycji w Shared.SklepRobuxDane) i
    zwraca D.setySklepu: id setu → klasa, rzadkość, kraina (koszt rolki), ocena startowa i części { id, uid } w kolejności
    slotów. Stałe uid (np. „LION_Helmet”) sprawia, że ponowne przyznanie niczego nie dubluje."""
    sety, uidy = {}, set()
    lista = [p for nazwa in KATALOGI_SKLEPU for p in _przedmioty_katalogu(nazwa)]
    for z in sorted(lista, key=lambda p: (p["sklep"], sloty.index(p["slot"]))):
        pid = z["id"]
        if pid in przedmioty:
            raise BladDanych("set za Robuxy: id %s jest już w danych kuźni" % pid)
        if z["stopien"] not in krainy or z["rzadkosc"] != "legendary":
            raise BladDanych("set za Robuxy %s: kraina %s, rzadkość %s" % (pid, z["stopien"], z["rzadkosc"]))
        przedmioty[pid] = {"id": pid, "nazwa": z["nazwa_en"], "slot": z["slot"], "klasa": z["klasa"],
                           "kraina": z["stopien"], "poziom": z["poziom"], "baza": DK.skaluj_staty(dict(z["baza"])),
                           "stopien": "legendary", "sklep": z["sklep"]}
        uid = "%s_%s" % (pid[:4].upper(), z["slot"])
        if len(uid) > 16 or uid in uidy:
            raise BladDanych("set za Robuxy %s: uid %s za długie albo powtórzone" % (pid, uid))
        uidy.add(uid)
        s = sety.setdefault(z["sklep"], {"klasa": z["klasa"], "rzadkosc": "legendary", "kraina": z["stopien"],
                                         "ocena": OCENA_SETU_SKLEPU, "przedmioty": []})
        if s["klasa"] != z["klasa"]:
            raise BladDanych("set za Robuxy %s: części różnych klas" % z["sklep"])
        s["przedmioty"].append({"id": pid, "uid": uid})
    return sety


def zapas_szczebli(krainy, kolejnosc_krain, pule, przedmioty):
    """Karol 17.12.2026 (zadanie: kuźnia Pustyni — D-299). Kraina z polem „zapasZPoprzedniej” (lista stopni, np. Pustynia,
    póki ma tylko legendy) bierze przedmioty brakujących stopni z puli poprzedniej krainy tej samej klasy i slotu. Bez tego
    rzut Common w krainie bez zwykłych przedmiotów spadałby na „całą pulę” (cel_w_puli) — legendę albo Unique jako Common.
    Stopień przestaje być pożyczany sam, gdy kraina dostanie własny przedmiot tego stopnia w tym slocie."""
    for i, k in enumerate(kolejnosc_krain):
        stopnie = krainy[k].get("zapasZPoprzedniej")
        if not stopnie or i == 0:
            continue
        poprz = kolejnosc_krain[i - 1]
        for S in pule.values():
            for P in S.values():
                wlasne = P.get(k, [])
                dodane = []
                for st in stopnie:
                    if not any(przedmioty[pid]["stopien"] == st for pid in wlasne):
                        dodane += [pid for pid in P.get(poprz, []) if przedmioty[pid]["stopien"] == st and pid not in dodane]
                if dodane:
                    P[k] = dodane + wlasne


SILNIK = os.path.join(REPO, "tools", "walka", "dane_walki.json")


def enchanter(U, R, krainy, sloty):
    """Sekcja enchantera dla logiki i serwera (etap 2): pula = zaklęcia znane silnikowi walki (sprawdzane z danymi
    silnika), szansaWalki = dzisiejsza stała szansa silnika (do pokazania obok szansy według rzadkości)."""
    E = U["enchanter"]
    with open(SILNIK, encoding="utf-8") as f:
        zs = json.load(f)["zaklecia"]
    if sorted(E["szanse"]) != sorted(E["szansaZadzialania"]) or abs(sum(E["szanse"].values()) - 100) > 1e-9:
        raise BladDanych("enchanter: szanse (suma 100) i szansaZadzialania dla tych samych rzadkości")
    for r, p in E["szansaZadzialania"].items():
        if r not in R["kolejnosc"] or not 0 < p <= 1:
            raise BladDanych("enchanter.szansaZadzialania.%s: rzadkość z listy, 0 < p ≤ 1" % r)
    if not E["sloty"] or any(s not in sloty for s in E["sloty"]):
        raise BladDanych("enchanter.sloty spoza slotów")
    for k in krainy:
        if U["koszty"]["zaklecie"].get(k, 0) < 1:
            raise BladDanych("koszty.zaklecie.%s ≥ 1" % k)
    zaklecia = []
    for z in E["zaklecia"]:
        if not z["wSilniku"]:
            continue
        if z["id"] not in zs or zs[z["id"]]["efekt"] != z["efekt"]:
            raise BladDanych("enchanter: zaklęcie %s nie istnieje w silniku walki (%s)" % (z["id"], SILNIK))
        zaklecia.append({"id": z["id"], "nazwa": z["tekst"], "nazwaPl": z["nazwa"], "opis": z["opis"],
                         "efekt": z["efekt"], "szansaWalki": zs[z["id"]]["szansa"]})
    if not zaklecia:
        raise BladDanych("enchanter: pusta pula zaklęć")
    M = E["mag"]
    return {"szanse": dict(E["szanse"]), "szansaZadzialania": dict(E["szansaZadzialania"]),
            "sloty": list(E["sloty"]), "zaklecia": zaklecia, "pula": [z["id"] for z in zaklecia],
            "mag": {"kontener": M["kontener"], "grupa": M["grupa"], "czesc": M["czesc"], "zapas": list(M["zapas"]),
                    "lada": M["lada"]}}


def oceny(U, krainy):
    """Oceny statystyk i ulepszanie na kole (D-245, Paweł 7.12.2026; liczby — propozycja, pytanie 185)."""
    G = U["oceny"]
    K = G["kolejnosc"]
    if len(K) < 2 or len(set(K)) != len(K) or any(not isinstance(o, str) or not o for o in K):
        raise BladDanych("oceny.kolejnosc: co najmniej dwie różne oceny")
    poprzedni = 0
    for o in K:
        m = G["mnoznik"].get(o, 0)
        if m <= 0 or m < poprzedni:
            raise BladDanych("oceny.mnoznik.%s: > 0 i nie mniejszy niż przy niższej ocenie" % o)
        poprzedni = m
        if G["wagiWykucia"].get(o, -1) < 0:
            raise BladDanych("oceny.wagiWykucia.%s ≥ 0" % o)
    if sum(G["wagiWykucia"][o] for o in K) <= 0:
        raise BladDanych("oceny.wagiWykucia: suma > 0")
    for o in K[:-1]:
        if not (0 < G["szansaAwansu"].get(o, 0) <= 1):
            raise BladDanych("oceny.szansaAwansu.%s: 0 < p ≤ 1" % o)
    for k in krainy:
        if G["kosztRolki"].get(k, 0) < 1 or int(G["kosztRolki"][k]) != G["kosztRolki"][k]:
            raise BladDanych("oceny.kosztRolki.%s: liczba całkowita ≥ 1" % k)
    poprzedni = 1
    for r in U["rzadkosci"]["kolejnosc"]:
        m = G["mnoznikRolki"].get(r, 0)
        if int(m) != m or m < poprzedni:
            raise BladDanych("oceny.mnoznikRolki.%s: liczba całkowita ≥ 1 i nie mniejsza niż przy niższej rzadkości" % r)
        poprzedni = m
    if G["start"] != "obecna" and G["start"] not in K:
        raise BladDanych("oceny.start: ocena z kolejnosc albo „obecna”")
    MC = G.get("mnoznikCiosu") or {o: 1 for o in K}
    poprzedni = 1
    for o in K:
        m = MC.get(o, 0)
        if m < poprzedni:
            raise BladDanych("oceny.mnoznikCiosu.%s: ≥ 1 i nie mniejszy niż przy niższej ocenie" % o)
        poprzedni = m
    RB = G.get("rozrzutBroni") or {"min": 0.1, "max": 0.1}
    if not (0 <= RB["min"] <= RB["max"] <= 0.5):
        raise BladDanych("oceny.rozrzutBroni: 0 ≤ min ≤ max ≤ 0,5")
    return {"kolejnosc": list(K), "mnoznik": {o: G["mnoznik"][o] for o in K},
            "wagiWykucia": {o: G["wagiWykucia"][o] for o in K},
            "szansaAwansu": {o: G["szansaAwansu"][o] for o in K[:-1]},
            "kosztRolki": {k: G["kosztRolki"][k] for k in krainy},
            "mnoznikRolki": {r: G["mnoznikRolki"][r] for r in U["rzadkosci"]["kolejnosc"]},
            "start": G["start"], "celWydatku": G["celWydatku"],
            "losoweStatystyki": bool(G.get("losoweStatystyki", False)),
            "mnoznikCiosu": {o: MC[o] for o in K}, "rozrzutBroni": {"min": RB["min"], "max": RB["max"]}}


def sprzedaz(U, R, krainy):
    """Cennik sprzedaży (D-277, Paweł 15.12.2026, wariant B). Sprawdza: udział dla każdej rzadkości (> 0, rośnie
    z rzadkością), mnożnik dla każdej oceny (≥ 1, rośnie), progi potwierdzenia z list, limity dodatnie."""
    SP = U["sprzedaz"]
    K = U["oceny"]["kolejnosc"]
    poprzedni = 0
    for r in R["kolejnosc"]:
        u = SP["udzial"].get(r, 0)
        if u <= 0 or u < poprzedni:
            raise BladDanych("sprzedaz.udzial.%s: > 0 i nie mniejszy niż przy niższej rzadkości" % r)
        poprzedni = u
    poprzedni = 1
    for o in K:
        m = SP["mnoznikOcen"].get(o, 0)
        if m < poprzedni:
            raise BladDanych("sprzedaz.mnoznikOcen.%s: ≥ 1 i nie mniejszy niż przy niższej ocenie" % o)
        poprzedni = m
    if set(SP["udzial"]) != set(R["kolejnosc"]) or set(SP["mnoznikOcen"]) != set(K):
        raise BladDanych("sprzedaz: udzial = rzadkości, mnoznikOcen = oceny (bez nadmiaru)")
    if SP["potwierdzOd"] not in R["kolejnosc"] or SP["potwierdzOcenaOd"] not in K:
        raise BladDanych("sprzedaz: potwierdzOd = rzadkość, potwierdzOcenaOd = ocena")
    if SP["slotBroni"] not in U["sloty"]:
        raise BladDanych("sprzedaz.slotBroni spoza slotów")
    for pole in ("najmniej", "maksNaRaz", "kwotaMaks"):
        if not isinstance(SP[pole], int) or SP[pole] < 1:
            raise BladDanych("sprzedaz.%s: liczba całkowita ≥ 1" % pole)
    if not 0 <= SP["udzialZaklecia"] <= 1:
        raise BladDanych("sprzedaz.udzialZaklecia: 0..1")
    return {"udzial": {r: SP["udzial"][r] for r in R["kolejnosc"]}, "mnoznikOcen": {o: SP["mnoznikOcen"][o] for o in K},
            "udzialZaklecia": SP["udzialZaklecia"], "najmniej": SP["najmniej"], "potwierdzOd": SP["potwierdzOd"],
            "potwierdzOcenaOd": SP["potwierdzOcenaOd"], "slotBroni": SP["slotBroni"], "maksNaRaz": SP["maksNaRaz"],
            "kwotaMaks": SP["kwotaMaks"], "teksty": dict(SP["teksty"])}


# ------------------------------------------------------------------------------------------------ przypadki wzorcowe
def _nil(v):
    if v is None:
        return NIL
    if isinstance(v, (list, tuple)):
        return [_nil(x) for x in v]
    if isinstance(v, dict):
        return {k: _nil(x) for k, x in v.items() if x is not None}
    return v


FUNKCJE = {
    "czyste": LK.czyste, "lupSkladnikow": LK.lup_skladnikow, "dodajSkladniki": LK.dodaj_skladniki,
    "tokenyDostepne": LK.tokeny_dostepne, "sprawdzWsad": LK.sprawdz_wsad, "krainaWykucia": LK.kraina_wykucia,
    "najlepszySkladnik": LK.najlepszy_skladnik, "szanseStale": LK.szanse_stale, "szansaWyzej": LK.szansa_wyzej,
    "premiaSkladnikow": LK.premia_skladnikow, "premiaRazem": LK.premia_razem, "premiaIlosci": LK.premia_ilosci,   # D-323
    "gwarancja": LK.gwarancja,
    "litosc": LK.litosc, "szanseZLitoscia": LK.szanse_z_litoscia,   # Karol 20.12 (zadanie: D-309 litość Legendary)
    "szanseZGwarancja": LK.szanse_z_gwarancja, "losujRzadkosc": LK.losuj_rzadkosc, "pula": LK.pula,
    "drabina": LK.drabina, "szczebel": LK.szczebel, "celWPuli": LK.cel_w_puli, "podglad": LK.podglad,
    "rzutStatystyk": LK.rzut_statystyk, "ocena": LK.ocena, "plan": LK.plan, "wykonaj": LK.wykonaj,
    "zaloz": LK.zaloz, "zdejmij": LK.zdejmij, "mod": LK.mod,
    "planZaklecia": LK.plan_zaklecia, "losujZaklecie": LK.losuj_zaklecie, "zaklnij": LK.zaklnij,
    "szansaZaklecia": LK.szansa_zaklecia,
    "planUlepszenia": LK.plan_ulepszenia, "ulepsz": LK.ulepsz, "kosztRolki": LK.koszt_rolki,
    "indeksOceny": LK.indeks_oceny, "wartoscOceny": LK.wartosc_oceny, "ocenaZLosu": LK.ocena_z_losu,
    "ocenaStatystyki": LK.ocena_statystyki, "ocenyEgzemplarza": LK.oceny_egzemplarza,
    "nadajSet": LK.nadaj_set,   # D-333: legendarny set za Robuxy
    "cenaSprzedazy": LK.cena_sprzedazy, "potwierdzSprzedaz": LK.potwierdz_sprzedaz, "sprzedaz": LK.sprzedaz,
}


def wywolaj(D, f, args):
    w = FUNKCJE[f](D, *args)
    return list(w) if isinstance(w, tuple) else [w]


def przypadki(D):
    los = random.Random(214)
    c = []

    def dodaj(f, *args):
        c.append({"f": f, "a": _nil(list(args)), "w": _nil(wywolaj(D, f, list(args)))})

    ids = [s["id"] for s in D["skladniki"]]
    las, bag, dz, pus = (ids[0:5], ids[5:10], ids[10:15], ids[15:20])
    nowe = LK.nowe(D)
    # Karol 17.12 (zadanie: kuźnia Pustyni): `pelne` bez składników Pustyni — każdy stan gracza w przypadkach niesie całą
    # mapę składników, a moduł przypadków ma limit 200 000 znaków; składniki Pustyni tylko w przypadkach Pustyni
    pelne = LK.dodaj_skladniki(D, nowe, {i: 8 for i in ids[:15]})
    pelne_p = LK.dodaj_skladniki(D, pelne, {pus[0]: 8, pus[4]: 8})
    tok = {"las": 3, "bagno": 2, "dzungla": 1}
    # łup składników
    for i, g in enumerate(D["gatunki"]):
        dodaj("lupSkladnikow", g, "wygrana", 0.3)
        if i < 15:
            dodaj("lupSkladnikow", g, "wygrana", 0.7)
    dodaj("lupSkladnikow", "lesny_slime", "wygrana", 0.0)      # przedział min–max: oba końce
    dodaj("lupSkladnikow", "lesny_slime", "wygrana", 0.999)
    dodaj("lupSkladnikow", "lesny_slime", "przegrana", 0.1)
    dodaj("lupSkladnikow", "nieznany", "wygrana", 0.1)
    dodaj("dodajSkladniki", nowe, {las[0]: 2, bag[4]: 3, "zly": 5})
    dodaj("tokenyDostepne", {"las": 4, "bagno": 0}, dict(nowe, bilansTokenow={"las": -1, "dzungla": 2}))
    # wsad
    wsady = [
        {las[0]: 4}, {las[0]: 3}, {las[0]: 4, las[1]: 4, las[2]: 4, las[3]: 4},
        {las[0]: 4, las[1]: 4, las[2]: 4, las[3]: 4, las[4]: 1}, {las[0]: 5}, {las[0]: 2.5, las[1]: 2},
        {"rzadkosc": 4}, {las[0]: 1, las[1]: 1, las[2]: 1, las[3]: 1, las[4]: 1}, {las[0]: 0, las[1]: 4},
        {las[4]: 4, bag[4]: 4, dz[4]: 4, dz[3]: 4}, {bag[0]: 2, dz[1]: 2},
    ]
    for w in wsady:
        dodaj("sprawdzWsad", w)
    dodaj("sprawdzWsad", "nie tabela")
    for k in ("las", "bagno", "dzungla", "pustynia", "szczyty", None):
        for w in ({las[0]: 2, bag[0]: 2}, {dz[4]: 4, las[4]: 4}, {bag[1]: 3, dz[0]: 3, las[0]: 1}):
            dodaj("krainaWykucia", k, w)
    # D-283: najlepszy składnik, stałe szanse z premią drzewka (w tym za dużą i błędną), szansa na następny szczebel
    for w in ({las[0]: 4}, {las[0]: 3, las[4]: 1}, {bag[0]: 2, las[4]: 6}, {dz[1]: 1, dz[0]: 9, bag[4]: 3}, {}, "x",
              {las[2]: 0, las[1]: 4}):
        dodaj("najlepszySkladnik", w)
    for pr in (None, {}, {"legendary": 1.5}, {"rare": 5, "epic": 3, "legendary": 99, "unique": 0.5}, {"epic": -4, "x": 3},
               {"rare": 70, "epic": 10, "legendary": 10}):
        dodaj("szanseStale", pr)
    for x in (0, 3, 4, 5, 8, 12, 16, 30):
        dodaj("szansaWyzej", x)
    # D-323 (Paweł 22.12.2026): premia Legendary za rzadkie składniki i składniki Strażnika z krainy wykucia
    for k, w in (("las", {las[0]: 16}), ("las", {las[4]: 4}), ("las", {las[4]: 16}), ("las", {las[3]: 5, las[4]: 3}),
                 ("bagno", {bag[0]: 4, las[4]: 12}), ("bagno", {bag[3]: 16}), (None, {las[4]: 4}), ("las", "x")):
        dodaj("premiaSkladnikow", k, w)
    for w in ({las[0]: 4}, {las[0]: 5}, {las[0]: 4, bag[4]: 7}, {las[0]: 8, dz[1]: 8}, {}, "x"):   # Paweł 23.12.2026
        dodaj("premiaIlosci", w)
    for pr, k, w in ((None, "las", {las[0]: 4}), (None, "las", {las[4]: 8}), ({"legendary": 2, "epic": 1}, "las", {las[4]: 16}),
                     ({"legendary": 2}, "las", {las[0]: 4})):
        dodaj("premiaRazem", pr, k, w)
    for st in ({"wykuc": 0, "bezEpika": 0}, {"wykuc": 3, "bezEpika": 9}, {"wykuc": 12, "bezEpika": 10}):
        dodaj("gwarancja", dict(nowe, **st))
    s16 = LK.szanse_stale(D, None)
    for gw in (None, "rare", "epic"):
        dodaj("szanseZGwarancja", s16, gw)
    for x in (0, 0.5, 0.66, 0.7, 0.8799, 0.88, 0.99, 0.999999):
        dodaj("losujRzadkosc", s16, x)
    dodaj("losujRzadkosc", LK.szanse_z_gwarancja(D, s16, "epic"), 0.1)
    # Karol 20.12 (zadanie: D-309 litość Legendary): punkty litości (licznik przed progiem, na progu, 75, pewność, stary
    # zapis bez pola, zła wartość), litość z Common → Rare → Epic, plan z litością i ochroną Epica naraz — małe stany
    # (limit Source 200 000 znaków; plan bez ochrony i wykucie z litością sprawdza test_kuzni.py losowo w lustrze)
    for n in (0, 59, 60, 75, 108, "x"):
        dodaj("litosc", {"bezLegendy": n})
    dodaj("litosc", {})
    for pkt in (0, 2, 32, 70, 120):
        dodaj("szanseZLitoscia", s16, pkt)
    maly = LK.dodaj_skladniki(D, dict(nowe, wykuc=80, bezEpika=10, bezLegendy=75), {las[0]: 4})
    dodaj("plan", maly, "wojownik", "las", "Weapon", {las[0]: 4}, tok, 5, None)
    # D-283: szczeble puli (Q166 b / D-230 — grupy stopni wg rzadkości), pozycja → szczebel, cel w puli z granicą
    # poziomu gracza (Unique L30 poniżej 30. poziomu → zapas), podgląd okna
    for kl, sl, k in (("wojownik", "Helmet", "bagno"), ("mag", "Weapon", "dzungla"), ("wojownik", "Weapon", "las")):
        p = LK.pula(D, kl, sl, k)
        dodaj("drabina", p, None)
        dodaj("drabina", p, ["epicki", "zwykly"])
    p = LK.pula(D, "wojownik", "Weapon", "bagno")       # zwykłe, epicki, legenda (L20) i Unique (L30)
    for r in D["rzadkosci"]["kolejnosc"]:
        for poz, razem, poziom in ((1, 4, 1), (3, 9, 14), (5, 16, 50)):
            dodaj("celWPuli", p, r, poz, razem, poziom)
    # Karol 17.12 (zadanie: kuźnia Pustyni): pula Pustyni — legenda L40, Unique i zapas szczebli z Dżungli
    p = LK.pula(D, "wojownik", "Helmet", "pustynia")
    for r, poz, razem, poziom in (("common", 5, 16, 45), ("legendary", 5, 16, 35),
                                  ("epic", 4, 12, 40)):    # Karol 18.12: epik Pustyni L38 (własny, nie z Dżungli)
        dodaj("celWPuli", p, r, poz, razem, poziom)
    dodaj("drabina", p, None)
    p = LK.pula(D, "mag", "Chest", "dzungla")          # trzy sety L21 = jeden szczebel
    for r, poz, razem, poziom in (("common", 5, 16, 26), ("epic", 4, 12, 26), ("unique", 2, 6, 29)):
        dodaj("celWPuli", p, r, poz, razem, poziom)
    for n in (1, 2, 3, 5):
        for poz in (1, 2, 3, 4, 5):
            dodaj("szczebel", n, poz)
    for kl, sl, kr, w, poziom in (("wojownik", "Weapon", None, {las[0]: 4}, 1), ("wojownik", "Weapon", None, {las[4]: 1, las[0]: 7}, 5),
                                  ("mag", "Chest", None, {bag[4]: 2, las[0]: 14}, 30), ("zwiadowca", "Weapon", "bagno", {bag[2]: 8}, 12),
                                  ("zwiadowca", "OffHand", None, {las[0]: 4}, 5), ("wojownik", "Weapon", "las", {bag[0]: 4}, 9),
                                  ("wojownik", "Weapon", None, {las[0]: 2}, 9), ("nikt", "Weapon", None, {las[0]: 4}, 9),
                                  ("wojownik", "OffHand", None, {pus[4]: 4, pus[0]: 4}, 45)):
        dodaj("podglad", kl, sl, kr, w, poziom)
    for kl in D["pule"]:
        for slot in D["sloty"]:
            dodaj("pula", kl, slot, "las")
    dodaj("pula", "nikt", "Weapon", "las")
    pids = sorted(p for p, P in D["przedmioty"].items() if not P.get("sklep"))   # sety za Robuxy mają własne przypadki
    for i in range(12):   # D-283: 16 zamiast 24 (limit Source 200 000 znaków); Karol 18.12: 12 (zapas pod sety Pustyni)
        pid = pids[(i * 7) % len(pids)]
        r = D["rzadkosci"]["kolejnosc"][i % 5]
        losy = [los.random() for _ in range(5 + 2 * len(D["statystyki"]))]
        dodaj("rzutStatystyk", pid, r, D["kolejnoscKrain"][i % 3], losy)
    # ocena, plan, wykonaj (D-283: kraina z najlepszego składnika; podana inna kraina → zla_kraina; premia drzewka)
    dodaj("ocena", nowe, "las", {las[0]: 4})
    dodaj("ocena", pelne, "dzungla", {las[4]: 4, dz[4]: 4})
    dodaj("ocena", pelne, "las", {las[4]: 4, dz[4]: 4})
    dodaj("ocena", pelne, None, {las[0]: 12, bag[1]: 1}, {"legendary": 2})
    dodaj("ocena", pelne, "szczyty", {las[4]: 4})
    dodaj("ocena", pelne, None, {pus[4]: 4, dz[4]: 4})       # Karol 17.12: Pustynia (czwarta kraina)
    dodaj("ocena", pelne, "las", {las[4]: 3})
    kl = sorted(D["pule"])[0]
    proby = [
        (pelne, kl, "las", "Weapon", {las[0]: 4, las[3]: 4}, tok, 10, None),
        (pelne, kl, "dzungla", "Helmet", {dz[4]: 4, las[4]: 4, bag[4]: 2}, tok, 30, {"epic": 2}),
        (pelne, kl, None, "Weapon", {bag[3]: 4, las[4]: 8}, tok, 12, None),
        (nowe, kl, "las", "Weapon", {las[0]: 4}, tok, 1, None),
        (pelne, kl, "las", "Nogi", {las[0]: 4}, tok, 1, None),
        (pelne, kl, "bagno", "Weapon", {las[0]: 4}, {"las": 1}, 1, None),
        (pelne, kl, None, "Weapon", {bag[0]: 4}, {"las": 1}, 1, None),
        (pelne, "nikt", "las", "Weapon", {las[0]: 4}, tok, 1, None),
        (pelne, kl, "las", "Weapon", {las[0]: 2}, tok, 1, None),
    ]
    for dane, k_, kr, slot, w, t, poziom, pr in proby:
        dodaj("plan", dane, k_, kr, slot, w, t, poziom, pr)
    # wykonaj: losy z losem skoku (6 + 2n) — małym (skok, gdy jest następny szczebel) i bez niego (krótsza lista)
    for i, (kr, slot, w, poziom) in enumerate([("las", "Weapon", {las[0]: 4, las[3]: 4}, 10),
                                               ("dzungla", "Chest", {dz[4]: 4, dz[3]: 4, las[4]: 4, bag[4]: 4}, 45),
                                               ("bagno", "Belt", {bag[0]: 4, bag[1]: 1}, 11),
                                               (None, "Weapon", {bag[2]: 1, las[0]: 8, las[1]: 7}, 30),
                                               ("pustynia", "Helmet", {pus[4]: 4, pus[0]: 4}, 45)]):
        pe = pelne_p if kr == "pustynia" else pelne
        for j, dane in enumerate((pe, dict(pe, wykuc=5, bezEpika=10, nastepny=7), dict(pe, wykuc=2, bezEpika=1))[:1 if kr == "pustynia" else 2 if kr is None else 3]):
            ok, pl = LK.plan(D, dane, kl, kr, slot, w, tok, poziom)
            if not ok:
                raise BladDanych("przypadek wykonaj: plan odrzucony (%s)" % pl)
            losy = [los.random() for _ in range(5 + 2 * len(D["statystyki"]))]
            if j < 2:
                losy.append(0.01 if j == 0 else 0.99)
            dodaj("wykonaj", dane, pl, w, losy, 1764600000 + i)
    # zakładanie i walka
    ok, pl = LK.plan(D, pelne, kl, "las", "Weapon", {las[0]: 4, las[3]: 4}, tok, 10)
    d1, e1, _n = LK.wykonaj(D, pelne, pl, {las[0]: 4, las[3]: 4}, [0.95, 0.2] + [0.5] * 9, 1)
    ok, pl = LK.plan(D, d1, kl, "las", "OffHand", {las[1]: 4}, tok, 10)
    if ok:
        d1, e2, _n = LK.wykonaj(D, d1, pl, {las[1]: 4}, [0.99, 0.0] + [0.9] * 9, 2)
    for poziom in (1, 50):
        dodaj("zaloz", d1, kl, poziom, e1["uid"])
    dodaj("zaloz", d1, "inna", 50, e1["uid"])
    dodaj("zaloz", d1, kl, 50, "K999")
    dodaj("zaloz", d1, kl, 50, 7)
    zal = dict(d1, zalozone={D["przedmioty"][e["id"]]["slot"]: e["uid"] for e in d1["egzemplarze"]})
    dodaj("zdejmij", zal, e1["uid"])
    dodaj("zdejmij", zal, "OffHand")
    dodaj("zdejmij", zal, "Helmet")
    for ks, bez in (({}, False), ({"Weapon": {"bron": 2, "Strength": 1}}, False), ({}, True),
                    ({"Weapon": {"bron": 9}, "OffHand": {"tarcza": 0.02, "Constitution": 1}}, False)):
        dodaj("mod", zal, kl, ks, bez, 0.2828)
    dodaj("mod", zal, "inna", {}, True, 0.2828)
    # enchanter: plan (broń, zbroja, brak, zły typ), losowanie, zaklęcie zastępuje poprzednie, wpis z zaklęciem
    zbroja = next((e for e in d1["egzemplarze"] if D["przedmioty"][e["id"]]["slot"] not in D["enchanter"]["sloty"]), None)
    for uid in (e1["uid"], zbroja and zbroja["uid"], "K999", 7, None):
        dodaj("planZaklecia", d1, uid)
    for x in (0, 0.3, 0.5999, 0.6, 0.8799, 0.88, 0.9799, 0.98, 0.999999):
        dodaj("losujZaklecie", [x, 1 - x])
    for r in ("common", "rare", "epic", "legendary", "unique", None):
        dodaj("szansaZaklecia", r)
    z1, _z, _p = LK.zaklnij(D, zal, e1["uid"], [0.95, 0.2])
    dodaj("zaklnij", zal, e1["uid"], [0.1, 0.7])
    dodaj("zaklnij", z1, e1["uid"], [0.99, 0.1])
    dodaj("zaklnij", z1, "K999", [0.5, 0.5])
    dodaj("planZaklecia", z1, e1["uid"])
    for kl_ in (kl, "inna"):
        dodaj("mod", z1, kl_, {"Weapon": {"bron": 2}}, False, 0.2828)
    dodaj("mod", dict(z1, zalozone={}), kl, {}, False, 0.2828)
    dodaj("czyste", z1)
    # oceny statystyk (D-245): wartość z oceny, ocena z losu, oceny egzemplarzy nowych i sprzed ocen
    for i in range(12):   # Karol 18.12 (zadanie: epiki Pustyni): 12 zamiast 16 (limit Source 200 000 znaków)
        pid = pids[(i * 11) % len(pids)]
        r = D["rzadkosci"]["kolejnosc"][i % 5]
        for s in D["statystyki"]:
            dodaj("wartoscOceny", pid, r, D["kolejnoscKrain"][i % 3], s, D["oceny"]["kolejnosc"][i % len(D["oceny"]["kolejnosc"])],
                  i % 4 == 0 and s in D["dodatkowa"]["statystyki"])
    for x in (0, 0.2, 0.3399, 0.34, 0.6, 0.78, 0.9, 0.95, 0.985, 0.9969, 0.997, 0.999999):
        dodaj("ocenaZLosu", x)
    for o in D["oceny"]["kolejnosc"] + ["E", "", None, 3]:
        dodaj("indeksOceny", o)
    for e in z1["egzemplarze"]:
        dodaj("ocenyEgzemplarza", e)
        stare = {k: v for k, v in e.items() if k not in ("oceny", "dod")}      # egzemplarz sprzed ocen
        dodaj("ocenyEgzemplarza", stare)
        dodaj("ocenyEgzemplarza", dict(stare, statystyki={s: v * 16 for s, v in e["statystyki"].items()}))
    # ulepszanie na kole: plan (każda statystyka i cel, złe argumenty, brak egzemplarza), komplet trafień, pudło
    # na pierwszej i na ostatniej rolce, egzemplarz założony i sprzed ocen, ocena najwyższa
    s1 = sorted(e1["statystyki"])[0]
    for si, s in enumerate(list(D["statystyki"]) + ["Nic", None, 5]):
        # D-283: mniej celów (limit 200 000 znaków); Karol 18.12 (zadanie: epiki Pustyni): cel SSS tylko dla pierwszej
        # statystyki, reszta tylko D — zapas pod kolejne sety Pustyni (plik przypadków miał 196 689 z 199 000 znaków)
        for cel in ((("D", "SSS") if si == 0 else ("D",)) if s in D["statystyki"] else ("A",)):
            dodaj("planUlepszenia", z1, e1["uid"], s, cel)
    for cel in D["oceny"]["kolejnosc"] + ["E", None, 7]:
        dodaj("planUlepszenia", z1, e1["uid"], s1, cel)
    dodaj("planUlepszenia", z1, e1["uid"], s1, "SSS", True)      # poradnik: sama cena krainy
    for i, r in enumerate(D["rzadkosci"]["kolejnosc"]):           # cena rolki wg rzadkości (Karol 1.01.2027)
        for podst in (False, True):
            dodaj("kosztRolki", {"kraina": D["kolejnoscKrain"][i % len(D["kolejnoscKrain"])], "rzadkosc": r}, podst)
    dodaj("planUlepszenia", z1, "K999", s1, "A")
    dodaj("planUlepszenia", z1, None, s1, "A")
    ostatnia = D["oceny"]["kolejnosc"][-1]
    _ok, pu = LK.plan_ulepszenia(D, z1, e1["uid"], s1, ostatnia)
    u1 = None
    if not _ok:
        pu = None
    else:
        n = len(pu["kroki"])
        dodaj("ulepsz", z1, pu, [0.0] * n)
        dodaj("ulepsz", z1, pu, [0.999999] + [0.0] * (n - 1))
        dodaj("ulepsz", z1, pu, [0.0] * (n - 1) + [0.999999])
        dodaj("ulepsz", z1, pu, [0.5] * n)
        u1, _s, _p = LK.ulepsz(D, z1, pu, [0.0] * n)
        dodaj("planUlepszenia", u1, e1["uid"], s1, ostatnia)
        dodaj("planUlepszenia", u1, e1["uid"], s1, "A")
        dodaj("czyste", u1)
        dodaj("mod", u1, kl, {}, False, 0.2828)
    stary = dict(z1, egzemplarze=[{k: v for k, v in e.items() if k not in ("oceny", "dod")} for e in z1["egzemplarze"]])
    for cel in ("D", "B", "S"):
        okS, ps = LK.plan_ulepszenia(D, stary, e1["uid"], s1, cel)
        dodaj("planUlepszenia", stary, e1["uid"], s1, cel)
        if okS:
            dodaj("ulepsz", stary, ps, [0.0] * len(ps["kroki"]))
    dodaj("czyste", dict(z1, egzemplarze=[dict(e, oceny={"bron": "E", "Luck": 5, "nic": "A"}, dod="tarcza",
                                              ulepszen=-1, mnoznik="x") for e in z1["egzemplarze"]]))
    dodaj("czyste", dict(z1, egzemplarze=[dict(e, oceny="A", dod=7, ulepszen=3, mnoznik=4) for e in z1["egzemplarze"]]))
    # sprzedaż (D-277): ceny (oceny, zaklęcie, egzemplarz sprzed ocen), potwierdzenie, blokady i limity — na
    # odchudzonych egzemplarzach (L.sprzedaz czyta tylko egzemplarze i zalozone; limit Source 200 000 znaków)
    for e in z1["egzemplarze"]:
        dodaj("cenaSprzedazy", e)
        dodaj("potwierdzSprzedaz", e)
    stare = {k: v for k, v in e1.items() if k not in ("oceny", "dod", "zaklecie", "bazy", "rozrzut", "kiedy")}
    dodaj("cenaSprzedazy", stare)          # egzemplarz sprzed ocen: oceny z wartości (L.ocenaStatystyki)
    dodaj("potwierdzSprzedaz", stare)
    K_ = D["oceny"]["kolejnosc"]
    for i, r in enumerate(D["rzadkosci"]["kolejnosc"]):
        oc = {s: K_[(i * 3 + j) % len(K_)] for j, s in enumerate(sorted(stare["statystyki"]))}
        dodaj("cenaSprzedazy", dict(stare, rzadkosc=r, kraina=D["kolejnoscKrain"][i % 3], oceny=oc))
    if u1 is not None:
        dodaj("cenaSprzedazy", LK.egzemplarz(u1, e1["uid"]))   # po ulepszeniu do najwyższej oceny
    lekki = {k: v for k, v in LK.egzemplarz(z1, e1["uid"]).items() if k in ("uid", "id", "rzadkosc", "kraina",
                                                                          "statystyki", "oceny", "zaklecie")}
    lekki["oceny"] = {s: lekki["oceny"].get(s, "F") for s in lekki["statystyki"]}
    zwykly = {k: v for k, v in lekki.items() if k != "zaklecie"}
    egz = [lekki, dict(zwykly, uid="C1", rzadkosc="common", oceny={s: "F" for s in zwykly["statystyki"]}),
           dict(zwykly, uid="R1", rzadkosc="rare", oceny={s: "B" for s in zwykly["statystyki"]})]
    zs = {"egzemplarze": egz, "zalozone": {}}
    k1 = lekki["uid"]
    for dane_s, kl_, uidy, potw, bk in (
            (dict(zs, zalozone={"Weapon": k1}), kl, [k1], True, 0),     # założona
            (zs, kl, ["C1", "R1", k1], True, None),                     # trzecia = ostatnia broń klasy
            (zs, kl, ["C1", "R1", k1], True, 1),                        # kowal ma broń klasy
            (zs, kl, [k1, "K999", 7, "C1", "C1"], False, 0),             # potwierdzenie, brak, nie-napis, powtórka
            (zs, kl, "nie lista", True, 0)):
        dodaj("sprzedaz", dane_s, kl_, uidy, potw, bk)
    # cudza klasa, limit uid na wywołanie i kwotaMaks sprawdza test_kuzni.py (lustro na losowych listach)
    # D-333 (Paweł 24.12.2026): set za Robuxy — pierwsze przyznanie, ponowne (nic nowego), dokończenie po sprzedanej części
    # (sprzedana nie wraca), nieznany set, cena sprzedaży części niezależna od ocen i zaklęcia, ulepszenie
    for sid in sorted(D["setySklepu"]):
        dodaj("nadajSet", nowe, sid, 1766600000)
    dodaj("nadajSet", nowe, "nie_ma", 1)
    if D["setySklepu"]:
        sid = sorted(D["setySklepu"])[0]
        cz = D["setySklepu"][sid]["przedmioty"]
        ds, _n, _b = LK.nadaj_set(D, nowe, sid, 1766600000)
        dodaj("nadajSet", ds, sid, 1766600001)
        reszta = dict(ds, egzemplarze=ds["egzemplarze"][:2], odkryte={cz[i]["id"]: True for i in (0, 1, 2)})
        dodaj("nadajSet", reszta, sid, 1766600002)
        czesc = ds["egzemplarze"][0]
        dodaj("cenaSprzedazy", czesc)
        dodaj("cenaSprzedazy", dict(czesc, oceny={s: "SSS" for s in czesc["statystyki"]},
                                    zaklecie={"id": "trucizna", "rzadkosc": "rare"}))
        dodaj("potwierdzSprzedaz", czesc)
        lekki_s = {"egzemplarze": ds["egzemplarze"][:1], "zalozone": {}}
        dodaj("planUlepszenia", lekki_s, czesc["uid"], "bron", "S")
    # czyste: dobre, zepsute, nadmiar
    dodaj("czyste", zal)
    dodaj("czyste", dict(zal, skalaStatystyk=1))   # Karol 18.12 (statystyki ×10): zapis sprzed skali — liczby ×10 raz
    dodaj("czyste", None)
    dodaj("czyste", {"skladniki": {las[0]: 3, "x": 2, las[1]: -1, las[2]: 1.5}, "egzemplarze": [
        e1, {"uid": "Z", "id": "nie_ma", "rzadkosc": "rare", "kraina": "las"}, dict(e1),
        {"uid": "Y", "id": e1["id"], "rzadkosc": "mityczna", "kraina": "las"},
        dict(e1, uid="Q", statystyki={"bron": "x", "Luck": 2}, zaklecie={"id": "trucizna", "rzadkosc": "rare"})],
        "zalozone": {"Weapon": e1["uid"], "Helmet": "Q", "OffHand": "brak"}, "odkryte": {e1["id"]: True, "x": True},
        "wykuc": -1, "bezEpika": 3, "nastepny": 0, "bilansTokenow": {"las": 2, "bagno": 0, "x": 4}})
    return c


def dane_z_przypadkami():
    D = podstawa()
    D["przypadki"] = przypadki(D)
    bez = {k: v for k, v in D.items() if k != "skrot"}
    D["skrot"] = hashlib.sha1(json.dumps(bez, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:12]
    return D


def luau_danych(D):
    DK = kowal()
    naglowek = ("--[[\n\tDaneKuzni — WYGENEROWANE przez swiat/kuznia/dane.py z ustawienia.json i katalogu kowala\n"
                "\t(swiat/kowal_proba/dane.py). NIE EDYTUJ RĘCZNIE: zmień źródło i uruchom python -B swiat/kuznia/dane.py\n"
                "\t(testy i zbuduj.py --sucho pilnują aktualności). D-214, liczby robocze (status propozycja).\n]]\n")
    return naglowek + DK.STRAZNIK + DK._luau({k: v for k, v in D.items() if k != "przypadki"}) + "\n"


def luau_przypadkow(D, czesc=0):
    """Lista przypadków wzorcowych (czyta ją L.sprawdzPrzypadki): 0 = cała (testy), 1 i 2 = połowy zapisywane do modułów
    DaneKuzniPrzypadki i DaneKuzniPrzypadki2 — SerwerKuzni skleja je w tej kolejności."""
    lista = D["przypadki"]
    if czesc:
        dl = [len(kowal()._luau(p, 2)) for p in lista]
        i, suma = 0, 0
        while suma < sum(dl) / 2:
            suma += dl[i]
            i += 1
        lista = lista[:i] if czesc == 1 else lista[i:]
    naglowek = ("--[[\n\tDaneKuzniPrzypadki — WYGENEROWANE przez swiat/kuznia/dane.py: przypadki wzorcowe logiki kuźni\n"
                "\t(osobny moduł, bo Source jednego skryptu ma limit 200 000 znaków). NIE EDYTUJ RĘCZNIE.\n]]\n")
    return naglowek + kowal().STRAZNIK + kowal()._luau(lista) + "\n"


def pliki(D):
    """(plik, treść) modułów danych kuźni."""
    return ((PLIK_DANYCH, luau_danych(D)), (PLIK_PRZYPADKOW, luau_przypadkow(D, 1)), (PLIK_PRZYPADKOW2, luau_przypadkow(D, 2)))


def zapisz():
    D = dane_z_przypadkami()
    os.makedirs(ZRODLA, exist_ok=True)
    for plik, tekst in pliki(D):
        with open(plik, "w", encoding="utf-8", newline="\n") as f:
            f.write(tekst)
    return D


def aktualny():
    D = dane_z_przypadkami()
    for plik, tekst in pliki(D):
        if not os.path.isfile(plik):
            return False, D
        with open(plik, encoding="utf-8") as f:
            if f.read() != tekst:
                return False, D
    return True, D


def main(argv):
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    try:
        if "--sprawdz" in argv:
            ok, D = aktualny()
            print("dane kuźni: %s (skrót %s)" % ("aktualne" if ok else "NIEAKTUALNE", D["skrot"]))
            return 0 if ok else 1
        D = zapisz()
    except BladDanych as e:
        print("BŁĄD DANYCH:", e)
        return 2
    pule = {k: sum(len(x) for s in v.values() for x in s.values()) for k, v in D["pule"].items()}
    print("zapisano: swiat/kuznia/zrodla/DaneKuzni.luau (%d znaków) i DaneKuzniPrzypadki.luau, …2.luau (%s znaków), skrót %s"
          % (len(luau_danych(D)), " + ".join(str(len(luau_przypadkow(D, i))) for i in (1, 2)), D["skrot"]))
    print("  składników %d, przedmiotów w puli %d (%s), przypadków wzorcowych %d"
          % (len(D["skladniki"]), sum(1 for p in D["przedmioty"].values() if not p.get("sklep")), ", ".join("%s %d" % kv for kv in sorted(pule.items())),
             len(D["przypadki"])))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
