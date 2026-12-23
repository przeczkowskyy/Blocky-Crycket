#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Przeciwnicy Gór dla silnika walki v3 — dane BEZ zmiany silnika i bez zmiany tools/walka/dane_walki.json.

    python -B swiat/gory_pas_gra/przeciwnicy.py              # tabela: wygrane trzech klas wzorcowych z każdym gatunkiem
    python -B swiat/gory_pas_gra/przeciwnicy.py --ziaren 400
    python -B swiat/gory_pas_gra/przeciwnicy.py --przed      # to samo dla liczb sprzed strojenia (bez słownika BALANS)

Skąd liczby (propozycja, „przyjęte, do zmiany”) — ten sam przepis co Bagno, Dżungla i Pustynia:
  • Potwór Gór = potwór lasu o podobnej roli × mnożnik krainy k = 1,30 (plan krainy, §3): broń i Siła × k, modyfikator
    życia (1 + życie) × k − 1, Pancerz bez zmian; potem modyfikatory gatunku (wartości końcowe).
  • Gatunki, klasy, umiejętności: plan krainy §3 i swiat/gory_potwory/do_gry/walka.py (nazwy ruchów i efekty). Próbne
    walki w Studio (walka.py) biorą liczby STĄD, więc próba i gra walczą tak samo.
  • Strojenie (BALANS, 23.12.2026) — cele jak w Pustyni: zwykłe potwory ok. 70–80% wygranych klas wzorcowych i rozstęp
    klas ≤ 10 pp, rzadki Yeti ok. 40–50%, Strażnik ok. 34 / 40 / 34% (D-111).
  • Poziomy stref są w generuj_dane.py (POZIOMY_STREF): Góry 65 → 85 (Pustynia kończy się Strażnikiem na 65).

Silnik: kontener Gór dostaje kopię modułu Dane z dopisanymi przeciwnikami Gór (generuj_dane.py →
silnik/DaneWalkiGor.luau), reszta silnika bez zmian.
"""
import argparse
import copy
import json
import os
import statistics
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
WALKA = os.path.join(REPO, "tools", "walka")
if WALKA not in sys.path:
    sys.path.insert(0, WALKA)

PLIK_WALKI = os.path.join(WALKA, "dane_walki.json")
K_BIOMU = 1.30   # plan krainy §3: Bagno 1,14, Dżungla 1,19, Pustynia 1,22
KRAINA = "gory"
# Doświadczenie × tyle (baza i przyrost na poziom łupu lasu): tyle samo zwykłych walk na krainę co w Dżungli i Pustyni
# (ok. 495) przy krzywej 14 × L^2,2 (tools/walka/tempo.py) i poziomach 65 → 85. Liczba robocza, tempo ustali optymalizacja.
MNOZNIK_DOSWIADCZENIA = 16.2

PRZEPISY = [
    {
        "id": "baran_dzwonnik", "nazwa": "Bellhorn Ram", "ranga": "zwykly", "baza": "lesny_troll", "klasa": "wojownik",
        "charakter": "uparty baran z dzwonem na szyi: bierze rozbieg i taranuje rogami, a uderzeniem dzwonu ogłusza",
        "wyglad": "Masywny baran z wełną jak zaspa, skręcone rogi z granitu i wielki dzwon z brązu na czerwonej obroży.",
        "umiejetnosci": ["miazdzacy_cios", "ogluszajace_uderzenie"],
        "modyfikatory": {"zycie": 0.2, "cios": 0.1, "unik": -0.03},
        "cecha": "dużo życia i ogłuszenie — walka na wytrzymałość",
    },
    {
        "id": "swistak_skalnik", "nazwa": "Cragtooth Marmot", "ranga": "zwykly", "baza": "cierniowy_wilk", "klasa": "zwiadowca",
        "charakter": "szybki świstak-górnik: gwiżdże, skupia się i drapie pazurami jak kilofem; kruchy, często unika",
        "wyglad": "Pulchny świstak z zębami z kryształu, kamiennym hełmem i pazurami jak kilofy.",
        "umiejetnosci": ["rozszarpanie", "skupienie"],
        "modyfikatory": {"unik": 0.08, "zycie": -0.35, "krytyk": 0.05},
        "cecha": "krwawienie i celne ciosy po gwizdku",
    },
    {
        "id": "orzel_wichroskrzydly", "nazwa": "Galewing Eagle", "ranga": "zwykly", "baza": "muchomornik", "klasa": "mag",
        "charakter": "orzeł przełęczy: strzela lodowymi piórami i zamyka gracza w klatce z piór; odporny na magię",
        "wyglad": "Orzeł o skrzydłach z lodowych piór, z szafirowymi oczami i wirem wiatru pod szponami.",
        "umiejetnosci": ["lodowy_pocisk", "uscisk_korzeni"],
        "modyfikatory": {"odpornosc": 0.3, "zycie": -0.3, "moc": 0.1},
        "cecha": "spowolnienie i unieruchomienie w jednym potworze; wysoka odporność na magię",
    },
    {
        "id": "yeti_szronobrody", "nazwa": "Rimebeard Yeti", "ranga": "rzadki", "baza": "lesny_troll", "klasa": "wojownik",
        "charakter": "rzadki olbrzym z Półki Lawin: zieje szronem i ciska śnieżnym głazem; powolny, bije bardzo mocno",
        "wyglad": "Biały kudłaty olbrzym z brodą z sopli i niebieskimi rogami.",
        "umiejetnosci": ["lodowy_pocisk", "miazdzacy_cios"],
        "modyfikatory": {"zycie": 0.45, "cios": 0.15, "odpornosc": 0.2, "unik": -0.05},
        "cecha": "spowalnia oddechem, a potem rzuca głazem",
    },
    {
        "id": "kamienny_pasterz", "nazwa": "Stone Shepherd", "ranga": "straznik", "baza": "straznik_lasu", "klasa": "straznik",
        "charakter": "strażnik Gór: kamienny pasterz z laską i dzwonem; ogłusza biciem dzwonu, wypuszcza kamienną owcę i zamraża wiatrem ze szczytu",
        "wyglad": "Olbrzym z granitowych głazów w pelerynie z czerwonej kraty, laska z latarnią i kamienna owca u nogi.",
        "umiejetnosci": ["ogluszajace_uderzenie", "miazdzacy_cios", "lodowy_pocisk"],
        "modyfikatory": {"zycie": 0.2, "pancerz": 0.2, "odpornosc": 0.2},
        "cecha": "trzy różne umiejętności: ogłuszenie, mocny cios i spowolnienie",
    },
]

# Strojenie 23.12.2026 (agent Pawła, propozycja): wartości KOŃCOWE modyfikatorów po przepisie. Tabela przed i po: README.
BALANS = {
    "baran_dzwonnik": {"zycie": -0.25, "cios": -0.05, "pancerz": 0, "odpornosc": 0.9},
    "swistak_skalnik": {"zycie": -0.45, "unik": 0.03, "pancerz": 0, "odpornosc": 0.2},
    "orzel_wichroskrzydly": {"zycie": -0.5, "pancerz": 0, "odpornosc": 0.1, "moc": -0.1, "unik": 0},
    "yeti_szronobrody": {"zycie": 0.15, "cios": -0.05, "pancerz": 0, "odpornosc": 0.6, "moc": 0},
    "kamienny_pasterz": {"zycie": 0.12, "pancerz": 0.15, "odpornosc": 0.2, "cios": 0, "moc": 0},
}

# łup jak u bazy (pary [baza, na poziom] rosną same z poziomem); kraina Gór
LUP_PO_RANDZE = {"zwykly": "cierniowy_wilk", "rzadki": "lesny_troll", "straznik": "straznik_lasu"}
# D-278 (Paweł 15.12.2026, wariant W2): Diamenty przy trafieniu (szansa jak w lesie: zwykły 10%, rzadki i strażnik
# zawsze) — ile sztuk na rangę; Las 2 / 5 / 5, Bagno 4 / 8 / 8, Dżungla 6 / 12 / 12, Pustynia 8 / 16 / 16 → Góry 10 / 20 / 20 (plan §8)
GEMY_PO_RANDZE = {"zwykly": 10, "rzadki": 20, "straznik": 20}


def dane_lasu():
    with open(PLIK_WALKI, encoding="utf-8") as f:
        return json.load(f)


def przeciwnicy(dane=None, balans=True):
    """Lista przeciwników Gór w formacie tools/walka/dane_walki.json (pole „przeciwnicy”)."""
    dane = dane or dane_lasu()
    po_id = {p["id"]: p for p in dane["przeciwnicy"]}
    mod_id = {m["id"]: m for m in dane["modyfikatory"]}
    wynik = []
    for p in PRZEPISY:
        b = copy.deepcopy(po_id[p["baza"]])
        k = K_BIOMU
        d = {
            "id": p["id"], "nazwa": p["nazwa"], "ranga": p["ranga"], "kraina": KRAINA,
            "charakter": p["charakter"], "wyglad": p["wyglad"], "klasa": p["klasa"],
            "statystyki": b["statystyki"],
            "bron": [round(b["bron"][0] * k, 4), round(b["bron"][1] * k, 4)],
            "pancerz_przedmiotow": b["pancerz_przedmiotow"],
            "tarcza": p.get("tarcza", b["tarcza"]),
            "modyfikatory": dict(b["modyfikatory"]),
            "umiejetnosci": list(p["umiejetnosci"]),
            "lup": copy.deepcopy(po_id[LUP_PO_RANDZE[p["ranga"]]]["lup"]),
        }
        d["lup"]["doswiadczenie"] = [round(x * MNOZNIK_DOSWIADCZENIA, 4) for x in d["lup"]["doswiadczenie"]]
        d["lup"]["gemy"] = GEMY_PO_RANDZE[p["ranga"]]
        d["statystyki"]["sila"] = [round(x * k, 4) for x in d["statystyki"]["sila"]]
        d["modyfikatory"]["zycie"] = round((1 + d["modyfikatory"].get("zycie", 0)) * k - 1, 4)
        d["modyfikatory"].update(p.get("modyfikatory") or {})
        if balans:
            d["modyfikatory"].update(BALANS.get(p["id"]) or {})
        for klucz, w in d["modyfikatory"].items():
            m = mod_id[klucz]
            if not m["min"] <= w <= m["max"]:
                raise ValueError("%s: modyfikator %s = %s poza %s…%s" % (p["id"], klucz, w, m["min"], m["max"]))
        for u in d["umiejetnosci"]:
            if u not in dane["umiejetnosci"] and u not in dane["pasywne"]:
                raise ValueError("%s: nieznana umiejętność %s (silnik jej nie zna)" % (p["id"], u))
        if not 0 <= d["tarcza"] <= dane["stale"]["blok_maks"]:
            raise ValueError("%s: tarcza poza 0…blok_maks" % p["id"])
        wynik.append(d)
    return wynik


def przeciwnik(pid, dane=None, balans=True):
    return next(d for d in przeciwnicy(dane, balans) if d["id"] == pid)


def dane_walki_gor():
    """Dane silnika dla kontenera Gór: dane lasu bez zmian + przeciwnicy Gór na końcu listy."""
    d = dane_lasu()
    d["przeciwnicy"] = d["przeciwnicy"] + przeciwnicy(d)
    return d


def zaladuj_do_silnika(silnik, balans=True):
    """Dopisuje przeciwników Gór do portu w Pythonie (tylko w pamięci procesu; do testów i tabeli)."""
    for d in przeciwnicy(balans=balans):
        silnik.PRZECIWNICY[d["id"]] = d
    return silnik


def tabela(ziaren=300, poziomy=None, balans=True):
    """[(id, poziom potwora, poziom gracza, {klasa: % wygranych})]."""
    import silnik
    import wzorcowe
    zaladuj_do_silnika(silnik, balans)
    poziomy = poziomy or POZIOMY_TABELI
    wiersze = []
    for pid, pary in poziomy.items():
        for L_potwor, L_gracz in pary:
            wyn = {}
            for kl in wzorcowe.KLASY:
                g = wzorcowe.postac(kl, L_gracz)
                n = sum(silnik.symuluj(g, {"potwor": pid, "poziom": L_potwor}, z)["wynik"] == "wygrana"
                        for z in range(1, ziaren + 1))
                wyn[kl] = 100.0 * n / ziaren
            wiersze.append((pid, L_potwor, L_gracz, wyn))
    return wiersze


# poziom potwora, poziom gracza: wejście do strefy (gracz = potwór), góra strefy i — przy rzadkim i strażniku —
# gracz o poziom wyżej (jak D-111 przy Wężu Stu Lian); poziomy z generuj_dane.POZIOMY_STREF
POZIOMY_TABELI = {
    "baran_dzwonnik": [(65, 65), (71, 71)],
    "swistak_skalnik": [(71, 71), (77, 77)],
    "orzel_wichroskrzydly": [(77, 77), (83, 83)],
    "yeti_szronobrody": [(84, 84), (84, 85)],
    "kamienny_pasterz": [(85, 85), (85, 86)],
}


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Przeciwnicy Gór: tabela wygranych klas wzorcowych")
    ap.add_argument("--ziaren", type=int, default=300)
    ap.add_argument("--przed", action="store_true", help="liczby sprzed strojenia (bez BALANS)")
    a = ap.parse_args()
    print("| gatunek | poz. potwora | poz. gracza | Wojownik | Zwiadowca | Mag | średnio | rozstęp klas |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    for pid, Lp, Lg, w in tabela(a.ziaren, balans=not a.przed):
        sr = statistics.mean(w.values())
        print("| %s | %d | %d | %.0f%% | %.0f%% | %.0f%% | %.0f%% | %.0f pp |" % (
            pid, Lp, Lg, w["wojownik"], w["zwiadowca"], w["mag"], sr, max(w.values()) - min(w.values())))


if __name__ == "__main__":
    main()
