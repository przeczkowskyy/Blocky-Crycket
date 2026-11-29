#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Eksport petów jajka Lasu i Bagna z podglądów Pawła do danych modeli w grze (Karol, 29.11.2026: „niechaj wgra
wszystkie te pety, które zrobiłeś i przygotowałeś… Pamiętaj o naszym pipelinie z Blendera”).

    python -B tools/pety_przebudowa_eksport.py las bagno        # zapis swiat/postacie/przebudowa_dane/<id>.json
    python -B tools/pety_przebudowa_eksport.py las --sucho      # tylko liczby części na kość, bez zapisu
    python -B swiat/pety_proba/dane_petow.py                    # rigi i dane petów
    python -B swiat/postacie/przebuduj.py <id> --bez-filmow     # plansze, ikony, FBX/GLB z Blendera
    python -B swiat/pety_proba/zbuduj.py --skrypty              # moduły do Studio (tryb Edit)

Skąd bryły: źródło podglądu (tools/studio/pet_lasu_podglad.luau → Workspace/PetLasuPodglad, Paweł wybrał „wersję 1”;
tools/studio/pety_bagna_podglad.luau → Workspace/PetyBagnaPodglad według arkuszy assets/refs/pety_bagno/) jest
uruchamiane w Studio z czterema podmianami: kontener powstaje poza Workspace (Parent = nil), bez punktów historii,
bez szukania i usuwania kontenera Pawła, a na końcu zamiast podsumowania zwraca JSON (tools/studio/
pety_przebudowa_eksport.luau). Podglądów Pawła w Workspace nic nie rusza i nie muszą istnieć; działa w trybie Edit.

Kości: podglądy Lasu i Bagna nie mają atrybutu Kosc (Dżungla ma — tools/pety_dzungli_eksport.py), więc część trafia
do kości według nazwy i położenia (funkcje KOSCI niżej; strona L = +X jak w modelach). Pomijane: efekty rzadkości
z podglądu (krąg, runy, kwiaty wokół kopyt, snopy, duszki, wir, motyle — robi je gra przy pecie, KlientPetow) i
przezroczyste powłoki (Transparency ≥ 0,5 — rig petów rysuje wszystko pełne). Pet unoszący się w podglądzie
(atrybut modelu Unoszenie) dostaje tę wysokość do y, żeby y = 0 było ziemią. Dalej: swiat/postacie/przebudowa_pawla.py.
"""
import argparse
import json
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(TU)
sys.path.insert(0, TU)

CEL = os.path.join(REPO, "swiat", "postacie", "przebudowa_dane")
FRAGMENT = os.path.join(TU, "studio", "pety_przebudowa_eksport.luau")
PROG_PRZEZROCZYSTOSCI = 0.5


def _lp(x):
    return "L" if x > 0 else "P"


# ------------------------------------------------------------------ kości według nazw i położeń (układ podglądu)
def k_zoledziak(n, x, y, z):
    if n in ("Nóżka", "Stopa"):
        return "Noga" + _lp(x)
    if n in ("Czapka", "Czapka spód", "Daszek", "Prążek", "Odgryziony kawałek", "Wyszczerbienie", "Okruszek"):
        return "Czapka"
    if n in ("Ogonek", "Listek", "Listek żyłka"):
        return "Ogonek"
    if n in ("Ramię", "Przedramię", "Paluszek") or n.startswith("Miecz"):
        return "Reka" + _lp(x)                         # miecz w ręce po +X (po prawej dla patrzącego)
    return "Tulow"


def k_mchowy_slimak(n, x, y, z):
    if n in ("Czułek", "Czułek kulka", "Czułek kropka"):
        return "Czulek" + _lp(x)
    if n in ("Głowa", "Połysk", "Oko", "Tęczówka", "Źrenica", "Błysk", "Brew", "Rumieniec", "Gogle oprawka",
             "Gogle szkło", "Pasek gogli", "Uśmiech", "Język"):
        return "Glowa"
    if n in ("Muchomor nóżka", "Muchomor", "Kropka"):
        return "Grzybek"
    if n in ("Noga", "Koniec ogona", "Pierś", "Brzuszek"):
        return "Cialo"
    return "Muszla"                                    # muszla, mech, flaga, dopalacz z szyszki


def k_lisciolis(n, x, y, z):
    if n in ("Noga uniesiona", "Łapa uniesiona"):
        return "LapaPrzodL"
    if n in ("Noga", "Łapa"):
        return "Lapa" + ("Przod" if z > 0 else "Tyl") + _lp(x)
    if n in ("Ogon", "Ogon koniec"):
        return "Ogon"
    if n == "Liść ogona":
        return "OgonLisc"
    if n in ("Ucho-liść", "Ucho żyłka"):
        return "Ucho" + _lp(x)
    if n in ("Tułów", "Pierś", "Listek kołnierza", "Miecz na plecach", "Jelec"):
        return "Tulow"
    return "Glowa"


SWIETLIKI_SOWY = [(-3.6, 5.6, 1.0), (3.9, 3.6, 1.2), (-3.2, 2.2, 1.6), (2.6, 8.6, 0.4)]


def k_swietlikowka(n, x, y, z):
    if n in ("Lotka", "Lotka koniec", "Bark"):
        return "Skrzydlo" + _lp(x)
    if n in ("Ucho", "Ucho koniec"):
        return "Piorko" + _lp(x)
    if n in ("Łapka", "Pazurek", "Tułów", "Brzuch", "Piórko", "Półksiężyc", "Półksiężyc wycięcie"):
        return "Tulow"
    if n in ("Świetlik", "Skrzydełko"):                # trzy świetliki krążą (kości Swietlik1–3), czwarty przy kapeluszu
        d = [(x - a) ** 2 + (y - b) ** 2 + (z - c) ** 2 for a, b, c in SWIETLIKI_SOWY]
        i = d.index(min(d))
        return "Swietlik%d" % (i + 1) if i < 3 else "Glowa"
    return "Glowa"                                     # głowa, twarz, kapelusz z lampionem


def k_jelonek_gaju(n, x, y, z):
    if n in ("Udo uniesione", "Noga złota uniesiona", "Kopytko uniesione"):
        return "NogaPrzodL"
    if n in ("Udo", "Noga złota", "Kopytko"):
        return "Noga" + ("Przod" if z > 0 else "Tyl") + _lp(x)
    if n in ("Ogonek", "Ogonek spód"):
        return "Ogonek"
    if n in ("Szyja", "Liść naszyjnika", "Klejnot"):
        return "Szyja"
    if n in ("Tułów", "Brzuch", "Plamka", "Pierś"):
        return "Tulow"
    if n in ("Ucho", "Ucho środek"):
        return "Ucho" + _lp(x)
    if n in ("Poroże", "Poroże odnoga", "Poroże połysk", "Kwiatek", "Kwiatek środek"):
        return "Poroze"
    return "Glowa"                                     # głowa, oczy, gniazdo z pisklęciem


def k_palkus(n, x, y, z):
    if n in ("Udo", "Łydka", "Stopa"):
        return "Noga" + _lp(x)
    if n in ("Ramię", "Biceps", "Przedramię", "Pięść"):
        return "Reka" + _lp(x)
    if n in ("Tułów", "Biodra"):
        return "Tulow"
    if n in ("Łodyżka", "Listek") or n.startswith("Ważka"):
        return "Szpic"
    return "Kolba"                                     # głowa-pałka z twarzą


def k_nenufarek(n, x, y, z):
    if n == "Nóżka":
        return "NogaTyl" + _lp(x)
    if n in ("Rączka", "Trzcina", "Trzcina pałka"):
        return "NogaPrzod" + _lp(x)                    # przednie łapki = rączki (żółwik stoi)
    if n in ("Tułów", "Plastron", "Plastron linia", "Skorupa", "Skorupa łuska"):
        return "Tulow"
    if n == "Ogonek":
        return "Ogonek"
    if n in ("Liść lilii", "Liść środek", "Liść wcięcie", "Płatek", "Płatek środkowy", "Lotos środek"):
        return "Kwiat"
    return "Glowa"


def k_wazeczka(n, x, y, z):
    if n == "Skrzydło górne":
        return "SkrzydloPrzod" + _lp(x)
    if n == "Skrzydło dolne":
        return "SkrzydloTyl" + _lp(x)
    if n == "Żyłka":
        return ("SkrzydloPrzod" if y > 2.4 else "SkrzydloTyl") + _lp(x)
    if n in ("Tułów", "Brzuszek", "Brzuszek linia", "Ręka", "Bark", "Szal", "Szal koniec", "Nóżka"):
        return "Tulow"
    if n == "Ogon":
        return "Odwlok" if y > -1.2 else "Ogon"
    if n == "Lampka ogona":
        return "Ogon"
    return "Glowa"


def k_ognik(n, x, y, z):
    if n == "Czubek płomienia":
        return "Plomien"
    if n == "Czubek mały":
        return "Plomyk"
    if n == "Ogon płomienia":
        return "Smuga" if y > -1.3 else "Smuga2"
    if n in ("Rączka", "Rączka płomyk", "Pięść", "Kciuk"):
        return "Raczka" + _lp(x)
    if n in ("Płomyczek", "Płomyczek czubek", "Iskra"):
        return "Iskra1" if x < 0 else "Iskra2"         # płomyczki i iskierki krążą (kości Iskra1, Iskra2)
    return "Tulow"                                     # płomyk-duszek i latarnia


def k_perlowa_wydra(n, x, y, z):
    if n in ("Ogon", "Ogon środek"):
        return "Ogon"
    if n == "Ogon koniec":
        return "Ogon2"
    if n in ("Noga", "Stopa", "Palec"):
        return "Noga" + _lp(x)
    if n in ("Ramię", "Dłoń"):
        return "Lapa" + _lp(x)
    if n in ("Perła", "Perła połysk", "Iskra"):
        return "Perla"
    if n in ("Peleryna", "Peleryna bok", "Tułów", "Brzuch", "Muszelka naszyjnika"):
        return "Tulow"
    return "Glowa"                                     # głowa, korona z muszli


# efekty legendarnego jelonka z podglądu — w grze robi je KlientPetow przy pecie (D-176), nie model
EFEKTY_JELONKA = {"Krąg światła", "Fala światła", "Runa", "Łodyżka", "Kwiat", "Kwiat środek", "Kępka",
                  "Snop światła", "Duszek", "Wirujący liść", "Motyl", "Motyl skrzydło"}

# materiał zamiast tego z podglądu: rzadsze pety świecą (Neon; test_2b — epicki i legendarny mają ≥ 3 świecące
# bryły, pospolity, zwykły i rzadki żadnej). W podglądzie poroże jest szklane z lampką, a w rigu nie ma świateł.
MATERIALY = {
    "jelonek_gaju": {"Poroże": "swiecacy", "Poroże odnoga": "swiecacy", "Klejnot": "swiecacy"},
    "ognik": {"Czubek płomienia": "swiecacy", "Czubek mały": "swiecacy", "Płomyczek": "swiecacy",
              "Płomyczek czubek": "swiecacy", "Rączka płomyk": "swiecacy"},
    "perlowa_wydra": {"Perła": "poswiata"},       # Neon robił z perły białą plamę na pyszczku (plansza 29.11)
}

# poprawki względem podglądu (y, z w układzie podglądu): wydra — perła i dłonie niżej, bo w podglądzie perła zasłania
# pyszczek na każdym ujęciu z góry; w arkuszu Pawła (perlowa_wydra_obroty.jpg) perła jest na piersi, pod brodą
POPRAWKI = {
    "perlowa_wydra": {"Perła": (-0.8, 0.1), "Perła połysk": (-0.8, 0.1), "Iskra": (-0.8, 0.1), "Dłoń": (-0.6, 0.05)},
}


def popraw(pet_id, czesci):
    """Poprawki POPRAWKI[pet_id] (przesunięcie y, z) dla części o tych nazwach — po przypisaniu kości."""
    w = POPRAWKI.get(pet_id, {})
    for c in czesci:
        if c["n"] in w:
            dy, dz = w[c["n"]]
            c["p"] = [c["p"][0], round(c["p"][1] + dy, 3), round(c["p"][2] + dz, 3)]
    return czesci


PODGLADY = {
    "las": {"skrypt": os.path.join(TU, "studio", "pet_lasu_podglad.luau"), "nazwa": "PetLasuPodglad",
            "pety": [("zoledziak", "Acorny", k_zoledziak, set()),
                     ("mchowy_slimak", "Mossy Snail", k_mchowy_slimak, set()),
                     ("lisciolis", "Leaf Fox", k_lisciolis, set()),
                     ("swietlikowka", "Glow Owl", k_swietlikowka, {"Lampion"}),   # słoik ze szkła zasłaniałby światło
                     ("jelonek_gaju", "Grove Fawn", k_jelonek_gaju, EFEKTY_JELONKA)]},
    "bagno": {"skrypt": os.path.join(TU, "studio", "pety_bagna_podglad.luau"), "nazwa": "PetyBagnaPodglad",
              "pety": [("palkus", "Cattail", k_palkus, set()),
                       ("nenufarek", "Lily Turtle", k_nenufarek, set()),
                       ("wazeczka", "Dragonfly", k_wazeczka, set()),
                       ("ognik", "Wisp", k_ognik, set()),
                       ("perlowa_wydra", "Pearl Otter", k_perlowa_wydra, set())]},
}


def kod_eksportu(podglad):
    """Źródło podglądu z podmianami (budowa poza Workspace) i fragmentem eksportu na początku."""
    zrodlo = open(podglad["skrypt"], encoding="utf-8").read()
    fragment = open(FRAGMENT, encoding="utf-8").read()
    podmiany = [
        ('local CHS = game:GetService("ChangeHistoryService")',
         "local CHS = { TryBeginRecording = function() return nil end, FinishRecording = function() end }"),
        ('local NAZWA = "%s"' % podglad["nazwa"], 'local NAZWA = "%s"' % (podglad["nazwa"] + "EksportBezWorkspace")),
        ("local stary = workspace:FindFirstChild(NAZWA)", "local stary = nil"),
        ("kont.Parent = workspace", "kont.Parent = nil"),
    ]
    for stare, nowe in podmiany:
        if zrodlo.count(stare) != 1:
            raise SystemExit("podgląd %s zmienił się: %r występuje %d razy" % (podglad["skrypt"], stare, zrodlo.count(stare)))
        zrodlo = zrodlo.replace(stare, nowe)
    i = zrodlo.rfind("\nreturn string.format(")
    if i < 0:
        raise SystemExit("podgląd %s: brak końcowego return string.format(" % podglad["skrypt"])
    j = zrodlo.find("\n", i + 1)
    zrodlo = zrodlo[:i] + "\nreturn __EKSPORT(kont)" + (zrodlo[j:] if j >= 0 else "") + "\n"
    if "workspace:" in zrodlo.replace('workspace:FindFirstChild("Baseplate")', ""):
        raise SystemExit("podgląd %s: odwołanie do Workspace poza odczytem Baseplate — przejrzyj podmiany" % podglad["skrypt"])
    return fragment + "\n" + zrodlo


def czesci_peta(dane, nazwa, reguly, pomin, materialy=None):
    """Części jednego peta w układzie modelu (y = 0 na ziemi) z kością; pominięte efekty i przezroczyste powłoki."""
    m = next((x for x in dane["pety"] if x["nazwa"] == nazwa), None)
    if m is None:
        raise SystemExit("brak peta %s w podglądzie" % nazwa)
    dy = float(m.get("unoszenie") or 0)
    wynik, pominiete = [], []
    for c in m["czesci"]:
        if c["n"] in pomin or c["t"] >= PROG_PRZEZROCZYSTOSCI:
            pominiete.append(c["n"])
            continue
        x, y, z = c["p"]
        kosc = reguly(c["n"], x, y, z)
        wpis = {k: c[k] for k in ("n", "k", "r", "s", "c", "m")}
        wpis["m"] = (materialy or {}).get(c["n"], wpis["m"])
        wpis["p"] = [x, round(y + dy, 3), z]
        wpis["kosc"] = kosc
        wynik.append(wpis)
    return wynik, pominiete


def zapisz(pet_id, nazwa, skrypt, czesci):
    os.makedirs(CEL, exist_ok=True)
    with open(os.path.join(CEL, pet_id + ".json"), "w", encoding="utf-8", newline="\n") as f:
        f.write('{"nazwa": %s, "zrodlo": %s, "czesci": [\n' % (json.dumps(nazwa),
                                                              json.dumps(os.path.relpath(skrypt, REPO).replace(os.sep, "/"))))
        f.write(",\n".join(" " + json.dumps(c, ensure_ascii=False, sort_keys=True) for c in czesci))
        f.write("\n]}\n")


def main():
    ap = argparse.ArgumentParser(description="Pety z podglądów Pawła → swiat/postacie/przebudowa_dane/<id>.json")
    ap.add_argument("podglady", nargs="+", choices=sorted(PODGLADY))
    ap.add_argument("--sucho", action="store_true", help="bez zapisu plików (tylko liczby)")
    ap.add_argument("--tylko", default="", help="tylko te pety (id po przecinku)")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    tylko = set(filter(None, a.tylko.split(",")))
    from studio_mcp import StudioMCP, first_studio_id
    with StudioMCP() as s:
        sid = first_studio_id(s)
        tryb = next((o.get("mode") for o in s.studios() if isinstance(o, dict) and o.get("id") == sid), None)
        if tryb != "Edit":
            print("STOP: Studio nie jest w trybie Edit (%s)." % tryb)
            return 1
        for nazwa_podgladu in a.podglady:
            P = PODGLADY[nazwa_podgladu]
            r = s.call("execute_luau", {"code": kod_eksportu(P), "datamodel_type": "Edit", "studio_id": sid})
            tekst = r["text"].strip()
            if r["is_error"] or not tekst.startswith("{"):
                print("BŁĄD %s: %s" % (nazwa_podgladu, tekst[:400]))
                return 1
            dane = json.loads(tekst)
            for pet_id, nazwa, reguly, pomin in P["pety"]:
                if tylko and pet_id not in tylko:
                    continue
                czesci, pominiete = czesci_peta(dane, nazwa, reguly, pomin, MATERIALY.get(pet_id))
                czesci = popraw(pet_id, czesci)
                kosci = {}
                for c in czesci:
                    kosci[c["kosc"]] = kosci.get(c["kosc"], 0) + 1
                if not a.sucho:
                    zapisz(pet_id, nazwa, P["skrypt"], czesci)
                print("%-14s %3d części (pominięte %d: %s)  %s" % (pet_id, len(czesci), len(pominiete),
                                                                   ", ".join(sorted(set(pominiete))) or "-", kosci))
    return 0


if __name__ == "__main__":
    sys.exit(main())
