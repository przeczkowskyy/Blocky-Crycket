#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Przeciwnicy Pustyni dla silnika walki v3 — dane BEZ zmiany silnika i bez zmiany tools/walka/dane_walki.json.

    python -B swiat/pustynia_pas_gra/przeciwnicy.py              # tabela: wygrane trzech klas wzorcowych z każdym gatunkiem
    python -B swiat/pustynia_pas_gra/przeciwnicy.py --ziaren 400
    python -B swiat/pustynia_pas_gra/przeciwnicy.py --przed      # to samo dla liczb sprzed strojenia (bez słownika BALANS)

Skąd liczby (propozycja, „przyjęte, do zmiany”) — ten sam przepis co Bagno i Dżungla:
  • Potwór Pustyni = potwór lasu o podobnej roli × mnożnik krainy k = 1,22 (plan krainy, §3): broń i Siła × k,
    modyfikator życia (1 + życie) × k − 1, Pancerz bez zmian; potem modyfikatory gatunku (wartości końcowe).
  • Gatunki, klasy, umiejętności i modyfikatory gatunku: Paweł (plan krainy §3 i swiat/pustynia_potwory/do_gry/walka.py,
    17.12.2026). Próbne walki w Studio (walka.py) biorą liczby STĄD, więc próba i gra walczą tak samo.
  • Strojenie (17.12.2026, zlecenie Karola „doprowadź do poziomu Dżungli”): BALANS niżej nadpisuje modyfikatory —
    zwykłe potwory jak w Dżungli (ok. 70–80% wygranych klas wzorcowych, rozstęp klas ≤ 10 pp), rzadki Sfinks jak
    Pancernik Ruin (ok. 40–50%), Strażnik Klepsydry jak Wąż Stu Lian według D-111 (wzorcowi o poziom wyżej
    ok. 34 / 40 / 34%). Tabela przed i po: README.
  • Poziomy stref są w generuj_dane.py (POZIOMY_STREF): Pustynia 45 → 65 (Dżungla kończy się Wężem na 45).

Silnik: kontener Pustyni dostaje kopię modułu Dane z dopisanymi przeciwnikami Pustyni (generuj_dane.py →
silnik/DaneWalkiPustyni.luau), reszta silnika bez zmian.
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
K_BIOMU = 1.22   # plan krainy §3 (robocze k ≈ 1,22): Bagno 1,14, Dżungla 1,19
KRAINA = "pustynia"
# Doświadczenie × tyle (baza i przyrost na poziom łupu lasu). Przy krzywej 14 × L^2,2 (tools/walka/tempo.py) i tym
# samym łupie bazy Pustynia (poziomy 45 → 65) wymaga tylu samo zwykłych walk co Dżungla (26 → 45, × 6): ok. 495.
# Tempo całej gry (D-280: ok. 2 h na krainę z kuźnią) ustali optymalizacja — to liczba robocza.
MNOZNIK_DOSWIADCZENIA = 11.0

# przepis: potwór lasu (baza) × k, potem modyfikatory gatunku (Paweł, walka.py) i strojenie (BALANS)
PRZEPISY = [
    {
        "id": "skarabeusz_kulacz", "nazwa": "Scarab Roller", "ranga": "zwykly", "baza": "lesny_troll", "klasa": "wojownik",
        "charakter": "uparty żuk w pancerzu z piaskowca: pcha kulę ruin i chowa się pod płyty, rzadko unika",
        "wyglad": "Prawie czarny żuk z dwiema schodkowymi płytami piaskowca, złoty rant i turkusowy pas, masywny róg; "
                  "pcha jasną kulę z odłamków ruin.",
        "umiejetnosci": ["miazdzacy_cios", "kamienna_skora"],
        "modyfikatory": {"pancerz": 0.35, "zycie": -0.15, "unik": -0.03, "odpornosc": -0.1, "cios": 0.05},
        "cecha": "twardy pancerz i Kamienna skóra — pasywki broni z kuźni idą obok pancerza",
    },
    {
        "id": "piaskowir", "nazwa": "Sandwhirl", "ranga": "zwykly", "baza": "muchomornik", "klasa": "mag",
        "charakter": "wir piasku z kamienną maską: rzuca rozżarzonym szkłem i stawia ścianę piasku; kruchy, odporny na magię",
        "wyglad": "Lej z ostrych wstęg piasku ze świecącym rdzeniem i pierścieniem ruin, pęknięta kamienna maska, dwie "
                  "oderwane kamienne dłonie.",
        "umiejetnosci": ["kula_ognia", "bariera"],
        "modyfikatory": {"odpornosc": 0.35, "zycie": -0.3, "unik": 0.03},
        "cecha": "pierwszy zwykły potwór, który podpala, i jedyny z barierą; wysoka odporność na magię",
    },
    {
        "id": "skorpion_cierniogon", "nazwa": "Thorntail Scorpion", "ranga": "zwykly", "baza": "cierniowy_wilk",
        "klasa": "zwiadowca",
        "charakter": "szybki skorpion w kamiennych segmentach: truje kolcem kaktusa z ogona i ogłusza szczypcami",
        "wyglad": "Skorpion z czerwonawego kamienia, kleszcze z zębami, ogon jak kolczasty kaktus z przygaszonym "
                  "czerwonym kwiatem.",
        "umiejetnosci": ["zatruta_strzala", "ogluszajace_uderzenie"],
        "modyfikatory": {"unik": 0.07, "zycie": -0.4, "stosy_trucizny": 1},
        "cecha": "trucizna i ogłuszenie w jednym potworze, częsty unik",
    },
    {
        "id": "kamienny_sfinks", "nazwa": "Sandstone Sphinx", "ranga": "rzadki", "baza": "lesny_troll", "klasa": "wojownik",
        "charakter": "rzadki ciosany posąg kota-sfinksa: skacze łapami z góry, a po Kryształowym spojrzeniu bije celnie",
        "wyglad": "Posąg siedzącego kota-sfinksa, nakrycie głowy w starte pasy złota i turkusu, odłamane ucho, "
                  "turkusowe oczy i świecące pęknięcia.",
        "umiejetnosci": ["uderzenie_z_gory", "skupienie"],
        "modyfikatory": {"zycie": 0.45, "cios": 0.15, "pancerz": 0.25, "krytyk": 0.05},
        "cecha": "Skupienie przed skokiem z góry; kamień odporny na magię",
    },
    {
        "id": "straznik_klepsydry", "nazwa": "Hourglass Guardian", "ranga": "straznik", "baza": "straznik_lasu",
        "klasa": "straznik",
        "charakter": "strażnik Pustyni: kolos z ciosanego piaskowca z klepsydrą w piersi; twardnieje, trzęsie ziemią "
                     "i pali promieniem słońca",
        "wyglad": "Zgarbiony kolos z piaskowca, barki jak schodkowe piramidy, korona z obelisków, klepsydra świeci "
                  "w otwartej piersi.",
        "umiejetnosci": ["miazdzacy_cios", "kula_ognia", "kamienna_skora"],
        "modyfikatory": {"zycie": 0.15, "pancerz": 0.3, "odpornosc": 0.15, "zysk_many": 0.25},
        "cecha": "Kamienna skóra, Sand Quake (miażdżący cios) i Sun Beam (podpalenie) w jednym strażniku",
    },
]

# Strojenie 17.12.2026 (agent Karola, propozycja do oceny): wartości KOŃCOWE modyfikatorów po przepisie Pawła.
# Przed strojeniem (liczby Pawła, poziomy stref, 300 ziaren, W / Z / M, ten sam poziom): Scarab 66 / 74 / 90% (rozstęp
# 24 pp — Mag za łatwo, Wojownik za trudno przez pancerz), Sandwhirl 59 / 59 / 50%, Skorpion 69 / 69 / 65%, Sfinks
# 8 / 15 / 12%, Strażnik 17 / 22 / 15%. Po strojeniu: Scarab 72 / 77 / 84%, Sandwhirl 73 / 71 / 64%, Skorpion bez zmian,
# Sfinks 41 / 34 / 46%, Strażnik 36 / 33 / 34% (gracz o poziom wyżej 37 / 36 / 36%). Dżungla dziś: zwykłe 64–84%,
# Pancernik Ruin 30 / 42 / 52%, Wąż Stu Lian 22 / 20 / 18% (D-111 chciał 34 / 40 / 34% — Strażnik celuje w D-111).
BALANS = {
    "skarabeusz_kulacz": {"pancerz": 0.1, "odpornosc": 0.5},
    "piaskowir": {"zycie": -0.45},
    "skorpion_cierniogon": {},
    "kamienny_sfinks": {"zycie": 0.15, "cios": 0.0, "pancerz": 0.1, "odpornosc": 0.8},
    "straznik_klepsydry": {"zycie": -0.06, "pancerz": 0.15, "odpornosc": 0.05},
}

# łup jak u bazy (pary [baza, na poziom] rosną same z poziomem); kraina Pustyni (tokeny Pustyni)
LUP_PO_RANDZE = {"zwykly": "cierniowy_wilk", "rzadki": "lesny_troll", "straznik": "straznik_lasu"}
# D-278 (Paweł 15.12.2026, wariant W2): Diamenty przy trafieniu (szansa jak w lesie: zwykły 10%, rzadki i strażnik
# zawsze) — ile sztuk na rangę; Las 2 / 5 / 5, Bagno 4 / 8 / 8, Dżungla 6 / 12 / 12 → Pustynia 8 / 16 / 16 (plan §3)
GEMY_PO_RANDZE = {"zwykly": 8, "rzadki": 16, "straznik": 16}


def dane_lasu():
    with open(PLIK_WALKI, encoding="utf-8") as f:
        return json.load(f)


def przeciwnicy(dane=None, balans=True):
    """Lista przeciwników Pustyni w formacie tools/walka/dane_walki.json (pole „przeciwnicy”)."""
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


def dane_walki_pustyni():
    """Dane silnika dla kontenera Pustyni: dane lasu bez zmian + przeciwnicy Pustyni na końcu listy."""
    d = dane_lasu()
    d["przeciwnicy"] = d["przeciwnicy"] + przeciwnicy(d)
    return d


def zaladuj_do_silnika(silnik, balans=True):
    """Dopisuje przeciwników Pustyni do portu w Pythonie (tylko w pamięci procesu; do testów i tabeli)."""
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
    "skarabeusz_kulacz": [(45, 45), (51, 51)],
    "piaskowir": [(51, 51), (57, 57)],
    "skorpion_cierniogon": [(57, 57), (63, 63)],
    "kamienny_sfinks": [(64, 64), (64, 65)],
    "straznik_klepsydry": [(65, 65), (65, 66)],
}


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Przeciwnicy Pustyni: tabela wygranych klas wzorcowych")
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
