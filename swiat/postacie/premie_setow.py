#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PREMIE SETÓW — premia za cały komplet zbroi (5 części: hełm, klata, rękawice, pas, buty).
Status: propozycja (Paweł 5.12.2026: „dorób te premie, żeby faktycznie działały — za cały kompletny set doliczały
te %, niech też się to wyświetla w opisie itemów: Set (nazwa setu) 1/5, premia za całość”), LICZBY ROBOCZE.

    python -B swiat/postacie/premie_setow.py            # zapisuje src/shared/PremieSetow.luau i wypisuje podsumowanie

Sety: zestawy Lasu (zestawy_sklep.json — Mag i Zwiadowca, pula_wojownika_sklep.json — Wojownik) i zbroje gładkie
(zbroje_gladkie_krainy_sklep.json, zbroje_gladkie_sklep.json, zbroje_gladkie_unique_sklep.json). Częścią setu jest
przedmiot o tym samym polu „zestaw” w slocie zbroi; broń nie liczy się do kompletu.

Premia = procent dwóch statystyk (klucz `procent` wpisu Modyfikatory pakietu stan_gracza — ten sam, którym działa pet):
główna statystyka klasy i druga, zmieniana co set, żeby sety jednej klasy różniły się wyborem. Liczby według stopnia
setu (tabela PROCENTY). Liczy i wysyła ją serwer kuźni (swiat/kuznia/zrodla/SerwerKuzni.server.luau, źródło
„sety”), pokazuje podpowiedź przedmiotu (src/client/PodpowiedzPrzedmiotu.luau).
"""
import json
import os
import re
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
WYJSCIE = os.path.join(REPO, "src", "shared", "PremieSetow.luau")

SLOTY_ZBROI = ["Helmet", "Chest", "Gloves", "Belt", "Boots"]
GLOWNA = {"wojownik": "Strength", "zwiadowca": "Dexterity", "mag": "Intelligence"}
DRUGIE = {"wojownik": ["Constitution", "Luck", "Dexterity"], "zwiadowca": ["Luck", "Constitution", "Strength"],
          "mag": ["Constitution", "Luck", "Dexterity"]}
# (główna %, druga %) — liczby robocze do balansu v4
PROCENTY = {("common", "las"): (5, 3), ("common", "bagno"): (6, 4), ("common", "dzungla"): (7, 5),
            ("epic", None): (10, 6), ("legendary", None): (15, 10), ("unique", None): (25, 15),
            # D-285 (Karol 16.12.2026): sety Rare (rzadkie_sety.py) — między zwykłym a epickim, według krainy
            ("rare", "las"): (7, 4), ("rare", "bagno"): (8, 5), ("rare", "dzungla"): (9, 6),
            # Karol 18.12.2026 (zadanie: rzadkie Pustyni): rzadki set Lv 35 jak w Dżungli (9, 6) — musi zostać poniżej
            # epickiego (10, 6); liczby robocze do balansu v4
            ("rare", "pustynia"): (9, 6),
            # Karol 18.12.2026 (zadanie: zwykłe Pustyni): zwykły set Lv 31/33 — ponad zwykłymi Dżungli (7, 5), poniżej
            # rzadkich Pustyni (9, 6); liczby robocze do balansu v4
            ("common", "pustynia"): (8, 5),
            # Karol 21.12.2026 (zadanie: Góry — D-319): zwykłe Lv 41/43 o punkt lepsze od Pustyni, rzadkie jak w Pustyni
            # (muszą zostać poniżej epickich 10, 6); liczby robocze
            ("common", "gory"): (8, 6), ("rare", "gory"): (9, 6)}
# Karol 21.12.2026 (zadanie: Góry): druga statystyka wpisana wprost (plan krainy §7), nie z rotacji
DRUGA_JAWNA = {"gory_legenda_pasterz": "Constitution", "gory_legenda_yeti": "Luck", "gory_legenda_burza": "Dexterity",
               "unique_kapitan": "Luck", "unique_kosmokot": "Constitution", "unique_szef": "Constitution",
               # D-333 (Paweł 24.12.2026): sety za Robuxy — premia z przyjętych arkuszy 48j, 48k, 48l
               "set_lionheart": "Constitution", "set_kitsune": "Luck", "set_prism": "Constitution"}
# sety dopisane w D-285 (Ucznia, Tropiciela, epickie zbroje Dżungli Wojownika i Zwiadowcy) — liczone na końcu
# rotacji drugiej statystyki, żeby druga statystyka dotychczasowych setów się nie przesunęła
DOPISANE_D285 = ("uczen", "tropiciel", "dzungla_straznik_slonca", "dzungla_zloty_jaguar",
                 # sety epickie i legendarne Lasu (katalog sety_las_sklep.py, 16.12.2026)
                 "las_epik_troll", "las_epik_wilk", "las_epik_szlam",
                 "las_legenda_straznik", "las_legenda_jelen", "las_legenda_zoladz",
                 # Karol 17.12.2026 (zadanie: kuźnia Pustyni): legendy Pustyni (sety_pustynia_sklep.py)
                 "pustynia_legenda_klepsydra", "pustynia_legenda_sfinks", "pustynia_legenda_faraon")
# Karol 18.12.2026 (zadanie: epiki Pustyni): epiki Lv 38 (sety_pustynia_sklep.py) — liczone na samym końcu klasy, żeby
# druga statystyka dotychczasowych setów (w tym legend Lasu i Pustyni) się nie przesunęła
DOPISANE_D299E = ("pustynia_epik_skarabeusz", "pustynia_epik_cierniogon", "pustynia_epik_piaskowir")
# Karol 18.12.2026 (zadanie: rzadkie Pustyni): rzadkie Lv 35 — po epikach, na samym końcu klasy (druga statystyka
# wcześniejszych setów się nie przesuwa)
DOPISANE_D299R = ("pustynia_rzadki_karawana", "pustynia_rzadki_wydmy", "pustynia_rzadki_astronom")
# Karol 18.12.2026 (zadanie: zwykłe Pustyni): zwykłe Lv 31 i 33 — po rzadkich, na samym końcu klasy (druga statystyka
# wcześniejszych setów się nie przesuwa)
DOPISANE_D299Z = ("pustynia_zwykly_piaskownica", "pustynia_zwykly_kaktus", "pustynia_zwykly_latawiec",
                  "pustynia_zwykly_daktyle", "pustynia_zwykly_plazowicz", "pustynia_zwykly_zaklinacz")
# Karol 21.12.2026 (zadanie: Góry): sety Gór i trzy nowe Unique na samym końcu klasy — druga statystyka wcześniejszych
# setów się nie przesuwa
DOPISANE_D319 = ("gory_", "unique_kapitan", "unique_kosmokot", "unique_szef")
# D-333 (Paweł 24.12.2026): sety za Robuxy na samym końcu klasy, z tego samego powodu
DOPISANE_D333 = ("set_lionheart", "set_kitsune", "set_prism")
RZADKOSCI = {None: "common", "common": "common", "zwykly": "common", "rare": "rare", "rzadki": "rare",
             "epic": "epic", "epicki": "epic",
             "legendary": "legendary", "unique": "unique"}
NAZWY_PL = {"Strength": "Siła", "Constitution": "Kondycja", "Intelligence": "Inteligencja", "Dexterity": "Zręczność",
            "Luck": "Szczęście"}


def _json(nazwa):
    with open(os.path.join(TU, nazwa), encoding="utf-8") as f:
        return json.load(f)["przedmioty"]


def _tekst(*czesci):
    with open(os.path.join(REPO, *czesci), encoding="utf-8") as f:
        return f.read()


def nazwy_setow():
    """id setu → nazwa w grze (EN): Index zbroi gładkich, StrojeKota (Las Maga i Zwiadowcy), moduł Wojownika."""
    n = {}
    for m in re.finditer(r'\{ id = "(\w+)", nazwa = "([^"]+)", klasa = ', _tekst("src", "shared", "ZbrojeGladkieIndeks.luau")):
        n[m.group(1)] = m.group(2)
    t = _tekst("src", "shared", "StrojeKota.luau")
    blok = re.search(r"S\.nazwyZestawow = \{(.*?)\n\}", t, re.S).group(1)
    for m in re.finditer(r'(\w+) = "([^"]+)"', blok):
        n.setdefault(m.group(1), m.group(2))
    t = _tekst("swiat", "stroje_proba", "zrodla", "StrojeKotaWojownika.luau")
    for m in re.finditer(r'(\w+) = "([^"]+)"', re.search(r"S\.nazwyZestawow = \{([^}]*)\}", t).group(1)):
        n.setdefault(m.group(1), m.group(2))
    return n


def sety():
    nazwy = nazwy_setow()
    zrodla = ["zestawy_sklep.json", "pula_wojownika_sklep.json", "zbroje_gladkie_krainy_sklep.json",
              "zbroje_gladkie_sklep.json", "zbroje_gladkie_unique_sklep.json",
              "zbroje_gladkie_las_sklep.json",     # D-285 (16.12.2026): sety epickie i legendarne Lasu
              "zbroje_gladkie_pustynia_sklep.json",   # Karol 17.12.2026 (zadanie: kuźnia Pustyni): sety Pustyni
              "zbroje_gladkie_gory_sklep.json",   # Karol 21.12.2026 (zadanie: Góry): sety Gór
              "zbroje_gladkie_premium_sklep.json"]   # D-333 (Paweł 24.12.2026): sety za Robuxy (sety_premium_sklep.py)
    zrodla = [p for p in zrodla if os.path.isfile(os.path.join(TU, p))]
    S = {}
    for plik in zrodla:
        for p in _json(plik):
            if p.get("slot") not in SLOTY_ZBROI or not p.get("zestaw") or p.get("czesci"):
                continue
            s = S.setdefault(p["zestaw"], {"id": p["zestaw"], "klasa": p["klasa"], "kraina": p.get("stopien"),
                                            "rzadkosc": RZADKOSCI[p.get("rzadkosc")], "czesci": {}})
            if p["slot"] in s["czesci"]:
                raise SystemExit("set %s: dwa przedmioty w slocie %s" % (p["zestaw"], p["slot"]))
            s["czesci"][p["slot"]] = p["id"]
    wynik, licz = [], {}
    # kolejność jak przed D-285 (Rare liczony jak zwykły, sety dopisane w D-285 na końcu klasy) —
    # druga statystyka dotychczasowych setów się nie przesuwa
    for sid in sorted(S, key=lambda i: (S[i]["klasa"], (i in DOPISANE_D285) + 2 * (i in DOPISANE_D299E) + 3 * (i in DOPISANE_D299R) + 4 * (i in DOPISANE_D299Z) + 5 * i.startswith(DOPISANE_D319) + 6 * (i in DOPISANE_D333), ["common", "epic", "legendary", "unique"].index(
                                            "common" if S[i]["rzadkosc"] == "rare" else S[i]["rzadkosc"]),
                                        S[i]["kraina"] or "~", i)):
        s = S[sid]
        if sorted(s["czesci"]) != sorted(SLOTY_ZBROI):
            raise SystemExit("set %s: części %s ≠ %s" % (sid, sorted(s["czesci"]), SLOTY_ZBROI))
        if sid not in nazwy:
            raise SystemExit("set %s: brak nazwy w grze" % sid)
        r = s["rzadkosc"]
        a, b = PROCENTY[(r, s["kraina"])] if r in ("common", "rare") else PROCENTY[(r, None)]
        i = licz.get(s["klasa"], 0)
        licz[s["klasa"]] = i + 1
        druga = DRUGA_JAWNA.get(sid) or DRUGIE[s["klasa"]][i % 3]
        premia = {GLOWNA[s["klasa"]]: a / 100, druga: b / 100}
        opis = "+%d%% %s, +%d%% %s" % (a, GLOWNA[s["klasa"]], b, druga)
        wynik.append(dict(s, nazwa=nazwy[sid], czesci=[s["czesci"][sl] for sl in SLOTY_ZBROI], premia=premia, opis=opis))
    return wynik


def luau(lista):
    w = ["-- WYGENEROWANE przez swiat/postacie/premie_setow.py — nie edytuj ręcznie.",
         "-- Premie setów (propozycja, liczby robocze; Paweł 5.12.2026): komplet 5 części zbroi = procent statystyk.",
         "-- Liczy serwer kuźni (źródło Modyfikatorów „sety”), pokazuje podpowiedź przedmiotu.",
         "local P = {}", "P.status = \"propozycja\"", "P.zestawy = {"]
    for s in lista:
        pr = ", ".join("%s = %s" % (k, repr(round(v, 4))) for k, v in sorted(s["premia"].items()))
        cz = ", ".join('"%s"' % c for c in s["czesci"])
        w.append('\t%s = { nazwa = "%s", klasa = "%s", rzadkosc = "%s", czesci = { %s }, premia = { %s }, opis = "%s" },'
                 % (s["id"], s["nazwa"].replace('"', '\\"'), s["klasa"], s["rzadkosc"], cz, pr, s["opis"]))
    w += ["}", "-- przedmiot → id setu", "P.czesc = {}", "for id, s in P.zestawy do", "\tfor _, c in s.czesci do",
          "\t\tP.czesc[c] = id", "\tend", "end", "",
          "-- ile części setu jest wśród założonych przedmiotów (lista albo słownik id → true)",
          "function P.ileZalozonych(sid: string, zalozone: { [any]: any }): number",
          "\tlocal s = P.zestawy[sid]", "\tif not s then", "\t\treturn 0", "\tend", "\tlocal jest = {}",
          "\tfor k, v in zalozone do", "\t\tjest[if type(k) == \"string\" and v == true then k else v] = true", "\tend",
          "\tlocal n = 0", "\tfor _, c in s.czesci do", "\t\tif jest[c] then", "\t\t\tn += 1", "\t\tend", "\tend",
          "\treturn n", "end", "",
          "-- premie wszystkich pełnych setów: { Strength = 0.05, … } (sumowane)",
          "function P.premieKompletow(zalozone: { [any]: any }): ({ [string]: number }, { string })",
          "\tlocal suma, pelne, widziane = {}, {}, {}", "\tfor _, id in zalozone do",
          "\t\tlocal sid = P.czesc[id]", "\t\tif sid and not widziane[sid] then", "\t\t\twidziane[sid] = true",
          "\t\t\tlocal s = P.zestawy[sid]", "\t\t\tif P.ileZalozonych(sid, zalozone) >= #s.czesci then",
          "\t\t\t\ttable.insert(pelne, sid)", "\t\t\t\tfor k, v in s.premia do",
          "\t\t\t\t\tsuma[k] = (suma[k] or 0) + v", "\t\t\t\tend", "\t\t\tend", "\t\tend", "\tend",
          "\ttable.sort(pelne)", "\treturn suma, pelne", "end", "", "return P", ""]
    return "\n".join(w)


def main():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    lista = sety()
    with open(WYJSCIE, "w", encoding="utf-8", newline="\n") as f:
        f.write(luau(lista))
    print("zapisano: src/shared/PremieSetow.luau — setów %d" % len(lista))
    for s in lista:
        print("  %-28s %-10s %-9s %s" % (s["id"], s["klasa"], s["rzadkosc"], s["opis"]))


if __name__ == "__main__":
    main()
