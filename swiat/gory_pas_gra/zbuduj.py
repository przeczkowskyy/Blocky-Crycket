#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Buduje w Roblox Studio kontener Workspace/GoryPasGra — „Góry w grze”: TEN SAM budowniczy i ten sam kod gry co
las-pas, Bagno, Dżungla i Pustynia (swiat/las_pas_gra/zbuduj.py, swiat/las_potwory), uruchomiony na danych Gór.

    python -B swiat/gory_pas_gra/zbuduj.py --sucho      # bez Studio: dane aktualne, kontrola Luau, strażniki, plan
    python -B swiat/gory_pas_gra/zbuduj.py              # buduje / odbudowuje Workspace/GoryPasGra (tryb Edit)
    python -B swiat/gory_pas_gra/zbuduj.py --skrypty    # tylko skrypty, moduły, zdalne i atrybuty Stale_*
    python -B swiat/gory_pas_gra/zbuduj.py --usun       # usuwa Workspace/GoryPasGra (inne krainy zostają)
    python -B swiat/gory_pas_gra/zbuduj.py --studio <studio_id>

Co jest inne niż w Pustyni: kontener, mapa (Workspace/GoryPas), szablony, dane, uchwyt Sygnaly/PrzeniesDoGor i dwa moduły
Moduly/AktorzyGor i Moduly/PrzygotowanieAktorow (rigi i klipy z ReplicatedStorage/GoryPotwory, efekty EfektyGor).
Zasady bezpieczeństwa te same co w lesie: jeden kontener z Wygenerowane, punkty historii, tylko tryb Edit, PlaceId gry
w każdym wysyłanym kodzie, niczego nie publikuje ani nie zapisuje, nie zmienia Lighting ani cudzych instancji.
"""
import importlib.util
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
PAS = os.path.join(REPO, "swiat", "las_pas_gra")


def _modul(nazwa, sciezka):
    spec = importlib.util.spec_from_file_location(nazwa, sciezka)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# osobna kopia modułu budowniczego lasu (jego globalne podmieniamy tylko w tej kopii)
ZB = _modul("zbuduj_las_pas_gra_dla_gor", os.path.join(PAS, "zbuduj.py"))

KONTENER = "GoryPasGra"
ZRODLO = "swiat/gory_pas_gra"
MAPA = "GoryPas"
SZABLONY = ["baran_dzwonnik", "swistak_skalnik", "orzel_wichroskrzydly", "yeti_szronobrody", "kamienny_pasterz"]
DANE_POTWOROW = "swiat/gory_pas_gra/zrodla/DanePotworowGor.luau"
DANE_PASA = "swiat/gory_pas_gra/zrodla/DaneGor.luau"
DANE_WALKI = "swiat/gory_pas_gra/silnik/DaneWalkiGor.luau"
UCHWYT = "PrzeniesDoGor"
DODATKOWE = [
    ("swiat/gory_pas_gra/zrodla/AktorzyGor.luau", "ModuleScript", "Moduly/AktorzyGor", None),
    ("swiat/gory_pas_gra/zrodla/PrzygotowanieAktorow.luau", "ModuleScript", "Moduly/PrzygotowanieAktorow", None),
]

STALE = dict(ZB.STALE)
STALE.update({
    "NAZWA_KONTENERA": KONTENER,
    "NAZWA_BIOMU": MAPA,
    "NAZWA_SZABLONOW": "GoryPasGraSzablony",
    "SZABLONY": ",".join(SZABLONY),
    "PREFIKS": "[GoryPasGra] ",
    "GUI_BOHATERA": "GoryPasGraBohater",
    "GUI_BANERA": "GoryPasGraBaner",
    "PANEL_Y": 8,
    "PANEL_PREFIKS": "Peaks · ",
    # jak Pustynia: ujemny zapas — przy bramie Pustyni nigdy dwa panele naraz
    "PANEL_ZAPAS": -40,
    # Góry 65–85: 50 pewna przegrana, 70 i 80 walki z efektami, 98 próba wygranej ze Strażnikiem (strażnik + 13, jak Pustynia)
    "POZIOMY_BOHATERA": "auto,50,70,80,98",
    "TYTUL_BANERA_STRAZNIKA": "STONE SHEPHERD DEFEATED!",
})


def _skrypty():
    wynik = []
    for plik, klasa, sciezka, kontekst in ZB.SKRYPTY:
        if sciezka == "Moduly/DanePotworow":
            plik = DANE_POTWOROW
        elif sciezka == "Moduly/DanePasa":
            plik = DANE_PASA
        wynik.append((plik, klasa, sciezka, kontekst))
    return wynik + DODATKOWE


def _silnik():
    return [(DANE_WALKI if sciezka == "Moduly/Walka/Dane" else plik, sciezka) for plik, sciezka in ZB.SILNIK]


def _inne():
    return [(k, "Sygnaly/" + UCHWYT if p == "Sygnaly/PrzeniesDoLasu" else p) for k, p in ZB.INNE]


KONFIG = {
    "KONTENER": KONTENER, "ZRODLO": ZRODLO, "MAPA": MAPA, "SZABLONY": SZABLONY, "STALE": STALE,
    "SKRYPTY": _skrypty(), "SILNIK": _silnik(), "INNE": _inne(),
    "GENERATOR": os.path.join(TU, "generuj_dane.py"),
    "ZRODLA_LUAU": [os.path.join(PAS, "zrodla"), os.path.join(TU, "zrodla")],
}
ZB.ustaw_konfiguracje(KONFIG)

# Wpis pakietu w tools/publikacja_bc.json (test 2a pilnuje, że oba są równe). Zapas poniżej działa tylko, gdyby wpisu
# w liście zabrakło — wtedy --publikacja odmawia.
WPIS_WYDANIA = {
    "pakiet": "gory_pas_gra", "kontenery": [KONTENER], "wydanie": ["--skrypty"], "proby": ["--skrypty"],
    "haczyki_testowe": ["Sygnaly/SterowanieSerwera", "Sygnaly/SterowaniePasa", "Sygnaly/SterowaniePasaKlienta"],
    "haczyki_gry": {"Sygnaly/SterowanieKlienta": "KlientPasa i swiat/cutscenka_biomu"},
}
_wpis_z_listy = ZB.PUB.wpis


def _wpis(pakiet):
    try:
        return _wpis_z_listy(pakiet)
    except ZB.PUB.BladWydania:
        if pakiet != WPIS_WYDANIA["pakiet"]:
            raise
        if "--publikacja" in sys.argv:
            raise SystemExit("Brak wpisu gory_pas_gra w tools/publikacja_bc.json — wersji do wydania nie buduję")
        return WPIS_WYDANIA


ZB.PUB.wpis = _wpis

if __name__ == "__main__":
    ZB.main()
