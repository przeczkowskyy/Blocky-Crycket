#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Buduje w Roblox Studio kontener Workspace/PustyniaPasGra — „Pustynia w grze”: TEN SAM budowniczy i ten sam kod gry
co las-pas, Bagno i Dżungla (swiat/las_pas_gra/zbuduj.py, swiat/las_potwory), uruchomiony na danych Pustyni.

    python -B swiat/pustynia_pas_gra/zbuduj.py --sucho      # bez Studio: dane aktualne, kontrola Luau, strażniki, plan
    python -B swiat/pustynia_pas_gra/zbuduj.py              # buduje / odbudowuje Workspace/PustyniaPasGra (tryb Edit)
    python -B swiat/pustynia_pas_gra/zbuduj.py --skrypty    # tylko skrypty, moduły, zdalne i atrybuty Stale_*
    python -B swiat/pustynia_pas_gra/zbuduj.py --usun       # usuwa Workspace/PustyniaPasGra (inne krainy zostają)
    python -B swiat/pustynia_pas_gra/zbuduj.py --studio <studio_id>

Co jest inne niż w Dżungli (wszystko przez ustaw_konfiguracje budowniczego lasu):
  • kontener PustyniaPasGra, mapa Pawła Workspace/PustyniaPas (swiat/pustynia_pas/krotki; nazwa mapy z jej
    znaczników), szablony PustyniaPasGraSzablony (5 gatunków Pustyni), osobne GUI i prefiks, tytuł banera po Strażniku;
  • Moduly/DanePotworow ← zrodla/DanePotworowPustyni.luau, Moduly/DanePasa ← zrodla/DanePustyni.luau,
    Moduly/Walka/Dane ← silnik/DaneWalkiPustyni.luau;
  • dwa moduły więcej: Moduly/AktorzyPustyni (wpisy aktorów walki) i Moduly/PrzygotowanieAktorow — rigi potworów Pawła
    są w ReplicatedStorage/PustyniaPotwory, nie w Workspace/TestWalki2, więc w Play ten moduł dokłada je do
    TestWalki2 (serwer) i do tabeli odtwarzacza (klient); wspólny kod potworów wczytuje go, gdy jest;
  • uchwyt Sygnaly/PrzeniesDoPustyni zamiast PrzeniesDoLasu (przejście przez chmury);
  • poziomy bohatera w panelu testowym: auto, 30, 50, 60, 78.
PUSTYNIA OTWARTA (D-302, 18.12.2026, auto-akcept nocny wg D-301): mapa nazywa się PustyniaPas, więc brama Pustyni
w Dżungli otwiera się po Strażniku Dżungli, a pakiet jest w tools/publikacja_bc.json (wydanie zdejmuje strażnika Studio).
Do 18.12 mapa nazywała się PustyniaPasSzkic i --publikacja odmawiało (pytanie 244).
Zasady bezpieczeństwa te same co w lesie: jeden kontener z Wygenerowane, punkty historii, tylko tryb Edit, PlaceId
gry w każdym wysyłanym kodzie, niczego nie publikuje ani nie zapisuje, nie zmienia Lighting ani cudzych instancji.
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
ZB = _modul("zbuduj_las_pas_gra_dla_pustyni", os.path.join(PAS, "zbuduj.py"))

KONTENER = "PustyniaPasGra"
ZRODLO = "swiat/pustynia_pas_gra"
# mapa Pawła — generator bierze nazwę ze znaczników mapy
# Karol 18.12 (zadanie: otwarcie Pustyni, D-302): PustyniaPasSzkic → PustyniaPas
MAPA = "PustyniaPas"
SZABLONY = ["skarabeusz_kulacz", "piaskowir", "skorpion_cierniogon", "kamienny_sfinks", "straznik_klepsydry"]
DANE_POTWOROW = "swiat/pustynia_pas_gra/zrodla/DanePotworowPustyni.luau"
DANE_PASA = "swiat/pustynia_pas_gra/zrodla/DanePustyni.luau"
DANE_WALKI = "swiat/pustynia_pas_gra/silnik/DaneWalkiPustyni.luau"
UCHWYT = "PrzeniesDoPustyni"
DODATKOWE = [
    ("swiat/pustynia_pas_gra/zrodla/AktorzyPustyni.luau", "ModuleScript", "Moduly/AktorzyPustyni", None),
    ("swiat/pustynia_pas_gra/zrodla/PrzygotowanieAktorow.luau", "ModuleScript", "Moduly/PrzygotowanieAktorow", None),
]

STALE = dict(ZB.STALE)
STALE.update({
    "NAZWA_KONTENERA": KONTENER,
    "NAZWA_BIOMU": MAPA,
    "NAZWA_SZABLONOW": "PustyniaPasGraSzablony",
    "SZABLONY": ",".join(SZABLONY),
    "PREFIKS": "[PustyniaPasGra] ",
    "GUI_BOHATERA": "PustyniaPasGraBohater",
    "GUI_BANERA": "PustyniaPasGraBaner",
    "PANEL_Y": 8,
    "PANEL_PREFIKS": "Desert · ",
    # jak Dżungla: ujemny zapas — przy bramie Dżungli nigdy dwa panele naraz
    "PANEL_ZAPAS": -40,
    # Pustynia 45–65: 30 pewna przegrana, 50 i 60 walki z efektami (60 = góra strefy Skorpionów − 3), 78 próba
    # wygranej ze Strażnikiem Klepsydry (strażnik + 13, jak Dżungla)
    "POZIOMY_BOHATERA": "auto,30,50,60,78",
    "TYTUL_BANERA_STRAZNIKA": "HOURGLASS GUARDIAN DEFEATED!",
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

# Wpis pakietu w tools/publikacja_bc.json (Karol 18.12, zadanie: otwarcie Pustyni, D-302 — dopisany do listy; test 2a
# pilnuje, że oba są równe). Zapas poniżej działa tylko, gdyby wpisu w liście zabrakło — wtedy --publikacja odmawia.
WPIS_WYDANIA = {
    "pakiet": "pustynia_pas_gra", "kontenery": [KONTENER], "wydanie": ["--skrypty"], "proby": ["--skrypty"],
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
            raise SystemExit("Brak wpisu pustynia_pas_gra w tools/publikacja_bc.json — wersji do wydania nie buduję")
        return WPIS_WYDANIA


ZB.PUB.wpis = _wpis

if __name__ == "__main__":
    ZB.main()
