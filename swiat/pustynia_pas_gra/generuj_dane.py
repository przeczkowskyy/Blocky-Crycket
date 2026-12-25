#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dane gry Pustyni (Workspace/PustyniaPasGra) — TEN SAM generator co las-pas, Bagno i Dżungla
(swiat/las_pas_gra/generuj_dane.py) na konfiguracji Pustyni. Bez Studio.

    python -B swiat/pustynia_pas_gra/generuj_dane.py               # zapisuje cztery moduły i drukuje tabelę stref
    python -B swiat/pustynia_pas_gra/generuj_dane.py --sprawdz     # tylko sprawdza, czy pliki są aktualne (kod 1, gdy nie)
    python -B swiat/pustynia_pas_gra/generuj_dane.py --wyjscie DIR # zapis do innego folderu (testy determinizmu)

Wyjście (wygenerowane — nie edytować ręcznie):
  zrodla/DanePotworowPustyni.luau — strefy potworów Pustyni w formacie DanePotworow (w Studio Moduly/DanePotworow);
  zrodla/DanePustyni.luau         — liczby świata Pustyni w formacie DanePasa (Moduly/DanePasa) + pole biom;
  zrodla/AktorzyPustyni.luau      — wpisy pięciu aktorów Pustyni do tabeli odtwarzacza walki (geometria, klipy, punkty,
                                    nazwy, wygląd umiejętności) — czyta je Moduly/PrzygotowanieAktorow;
  silnik/DaneWalkiPustyni.luau    — tools/walka/dane_walki.json z dopisanymi przeciwnikami Pustyni (przeciwnicy.py);
                                    w Studio Moduly/Walka/Dane kontenera.

Wejścia (tylko odczyt): swiat/pustynia_pas/krotki (krótka mapa Pustyni Pawła: plan, znaczniki, części),
swiat/las_pas_gra (generator), swiat/dzungla_pas_gra (punkt przed bramą Pustyni w Dżungli dla graczy bez prawa
wejścia), przeciwnicy.py, tools/walka/dane_walki.json, swiat/pustynia_potwory/do_gry (rigi i klipy potworów Pawła:
walka.py liczy z nich wpisy aktorów).

Mapa: kontener mapy bierze się ze znaczników mapy (Workspace/PustyniaPas; do 18.12.2026 PustyniaPasSzkic, gdy Pustynia
była zamknięta — pytanie 244; otwarcie D-302, README).
"""
import importlib.util
import json
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if TU not in sys.path:
    sys.path.insert(0, TU)
import przeciwnicy  # noqa: E402


def _modul(nazwa, sciezka):
    spec = importlib.util.spec_from_file_location(nazwa, sciezka)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


PAS = os.path.join(REPO, "swiat", "las_pas_gra")
if PAS not in sys.path:
    sys.path.insert(0, PAS)
GEN = _modul("generuj_dane_las_pas_gra_dla_pustyni", os.path.join(PAS, "generuj_dane.py"))
GD_WALKI = _modul("generuj_dane_walki_dla_pustyni", os.path.join(REPO, "tools", "walka", "generuj_dane.py"))


def _modul_dzungli():
    """Generator Dżungli z JEJ przeciwnikami (pakiety mają moduł „przeciwnicy” — na czas wczytania podmiana)."""
    nasz = sys.modules.pop("przeciwnicy", None)
    sciezka = os.path.join(REPO, "swiat", "dzungla_pas_gra")
    sys.path.insert(0, sciezka)
    try:
        return _modul("generuj_dane_dzungli_dla_pustyni", os.path.join(sciezka, "generuj_dane.py"))
    finally:
        sys.path.remove(sciezka)
        sys.modules.pop("przeciwnicy", None)
        if nasz is not None:
            sys.modules["przeciwnicy"] = nasz


# dane Dżungli (poprzedni biom): punkt przed bramą Pustyni w Dżungli i atrybut jej otwarcia
DZ = _modul_dzungli()
zrodlo_mapy = GEN.zrodlo_mapy

MAPA_PUSTYNI = os.path.join(REPO, "swiat", "pustynia_pas", "krotki")
CEL_POTWOROW = os.path.join(TU, "zrodla", "DanePotworowPustyni.luau")
CEL_PASA = os.path.join(TU, "zrodla", "DanePustyni.luau")
CEL_AKTOROW = os.path.join(TU, "zrodla", "AktorzyPustyni.luau")
CEL_WALKI = os.path.join(TU, "silnik", "DaneWalkiPustyni.luau")
DO_GRY = os.path.join(REPO, "swiat", "pustynia_potwory", "do_gry")

# klucze GATUNKI = nazwy potworów z planu mapy Pustyni (Paweł pisał je od razu po angielsku — etykieta nad potworem
# to ta sama nazwa)
GATUNKI = {
    "Scarab Roller": "skarabeusz_kulacz",
    "Sandwhirl": "piaskowir",
    "Thorntail Scorpion": "skorpion_cierniogon",
    "Sandstone Sphinx": "kamienny_sfinks",
    "Hourglass Guardian": "straznik_klepsydry",
}
# Aktorzy walki (szablony modeli dla klienta): rigi Pawła z ReplicatedStorage/PustyniaPotwory/Aktorzy i klipy
# z ReplicatedStorage/PustyniaPotwory/Dane (swiat/pustynia_potwory/do_gry/wdroz.py). W Play kopiuje je
# Moduly/PrzygotowanieAktorow do Workspace/TestWalki2 — TestWalki2 w Edit zostaje bez zmian.
AKTORZY = [
    {"klucz": "skarabeusz_kulacz"}, {"klucz": "piaskowir"}, {"klucz": "skorpion_cierniogon"},
    {"klucz": "kamienny_sfinks"}, {"klucz": "straznik_klepsydry"},
]

# Poziomy stref (PRZYJĘTE, DO ZMIANY): balans v5 (10.12.2026, Karol) — Pustynia 45–65 (Dżungla kończy się Wężem na
# 45, przedmioty Pustyni 31–40 wg D-299). Plan mapy Pawła ma te same liczby (pole „poziomy”). Scalone strefy (D-096):
# poziomy całej przegrody rozdawane po miejscach; rzadki Sfinks na 64, Strażnik Klepsydry na 65.
POZIOMY_STREF = {"sr1": [45, 51], "sw1": [51, 57], "ts1": [57, 63], "t1": [64, 64]}
POZIOM_STRAZNIKA = 65
with open(os.path.join(MAPA_PUSTYNI, "plan_pustyni.json"), encoding="utf-8") as _f:
    _PLAN_KROTKI = json.load(_f)
with open(os.path.join(MAPA_PUSTYNI, "znaczniki.json"), encoding="utf-8") as _f:
    _ZN_KROTKIE = json.load(_f)
PUNKTY_STRUMIENIA_U = list(_PLAN_KROTKI["przelot_kamery"]["streaming_u"])
# mgła Pustyni: ciepła brzoskwinia z propozycji mapy (znaczniki → mgla → Atmosphere_jak_arena; arena Pustyni ma te
# same barwy, więc mapa i arena wyglądają jak jedno miejsce); wspólnego Lighting nie zmieniamy (MglaPasa u gracza)
MGLA_CEL = {"Density": 0.26, "Offset": 0.2, "Haze": 1.2, "Glare": 0.1, "Color": "F9E4CB", "Decay": "F2B8A0"}
# „gracz jest w Pustyni” zaczyna się 2 st za bramą Dżungli (jak Dżungla za bramą Bagna)
_U_OD = _PLAN_KROTKI["pas"]["u_od"]                      # brama Pustyni w Dżungli (krótki pas)
_U_CZESCI = _ZN_KROTKIE["pas"]["zakres_czesci_u"][1]
WEJSCIE_U = (round(_U_OD + 2, 2), round(_U_CZESCI + 10, 2))
RATUNEK_U = (_U_OD, round(_U_CZESCI + 150, 2))  # ratunek tylko od bramy Dżungli w głąb Pustyni


def _wymaganie():
    """Gracz bez otwartej bramy Pustyni (atrybut gracza z serwera Dżungli) jest odsyłany przed bramę w Dżungli."""
    _, _, dpa_dz = DZ.wszystko()
    p, q = dpa_dz["przedBrama"]["punkt"], dpa_dz["przedBrama"]["patrz"]
    wys = dpa_dz["przybycie"]["wysokosc"]
    b = dpa_dz["brama"]
    return {
        "atrybut": DZ.BIOM_DZUNGLI["atrybutStraznik"],
        # cofanie nieuprawnionych Dżungli sięga x bramy + głębokość — Pustynia pilnuje dopiero dalej (jedno pilnowanie)
        "odX": round(b["x"] + b["glebokosc"], 2),
        "punkt": [p[0], round(p[1] + wys, 2), p[2]], "patrz": [q[0], round(q[1] + wys, 2), q[2]],
        "komunikat": "The Desert lies behind the Jungle gate — defeat the Vine Serpent first.",
    }


BIOM_PUSTYNI = {
    "id": "pustynia", "nazwa": "Desert",
    "uchwyt": "PrzeniesDoPustyni",
    "pamiecPrzelot": "widzialPrzelotPustyni", "pamiecStraznik": "pokonalStraznikaPustyni",
    "atrybutPrzelot": "WidzialPrzelotPustyni", "atrybutStraznik": "PokonalStraznikaPustyni",
    "atrybutPunktu": "PunktPrzybyciaPustyni", "atrybutPatrz": "PatrzPrzybyciaPustyni",
    "straznik": "Hourglass Guardian",
    "komunikatBramy": "The Peaks gate is locked — defeat the Hourglass Guardian.",
    "przekieruj": False,
    "podpisBramy": "Peaks gate open — go past the arena",   # 25.12.2026: Góry są w grze (było „Peaks coming soon”)
    "banerBramy": "PEAKS GATE OPEN!",
    "podpisBanera": "Go past the Hourglass Circle — next: Peaks",
    "podpisBaneraWkrotce": "Beyond the Hourglass Circle — Peaks (coming soon)",
    "nastepny": {"mapa": "GoryPas", "nazwa": "Peaks"},
}

MAPA = dict(zrodlo_mapy.LAS)
MAPA.update({
    "plik_planu": os.path.join(MAPA_PUSTYNI, "plan_pustyni.json"),
    "plik_znacznikow": os.path.join(MAPA_PUSTYNI, "znaczniki.json"),
    "plik_czesci": os.path.join(MAPA_PUSTYNI, "czesci.json"),
    # Karol 18.12 (zadanie: otwarcie Pustyni, D-302): PustyniaPasSzkic → PustyniaPas
    "kontener": "PustyniaPas", "klucz_bramy": "brama_gor", "nazwa_bramy": "brama do Gór",
    "grupa_wrot": "BramaGor/Wrota", "grupa_palisady": "BramaGor/Palisada", "zapowiedz": "ZapowiedzGor",
    "opis_mapy": "swiat/pustynia_pas/krotki", "opis_planu": "plan_pustyni.json (krótki)",
})

NAGLOWEK_POTWOROW = """--[[
\tDanePotworow (PUSTYNIA) — WYGENEROWANE przez swiat/pustynia_pas_gra/generuj_dane.py z krótkiej mapy Pustyni
\t(swiat/pustynia_pas/krotki: plan_pustyni.json, znaczniki.json, czesci.json) i przeciwników Pustyni
\t(swiat/pustynia_pas_gra/przeciwnicy.py). NIE EDYTUJ RĘCZNIE: zmień plan, mapę albo konfigurację i uruchom
\tpython -B swiat/pustynia_pas_gra/generuj_dane.py.

\tFormat jak swiat/las_potwory/zrodla/DanePotworow.luau — w Studio Workspace/PustyniaPasGra/Moduly/DanePotworow; czytają
\tgo te same SerwerPotworow i KlientPotworow co w lesie. Współrzędne w układzie ŚWIATA (świat = (1100 + u; y; −700 + v)).
\tPoziomy stref z balansu v5 (POZIOMY_STREF w generatorze).
]]
if not game:GetService("RunService"):IsStudio() then
\treturn {}
end
"""

NAGLOWEK_PASA = """--[[
\tDanePasa (PUSTYNIA) — WYGENEROWANE przez swiat/pustynia_pas_gra/generuj_dane.py z planu i mapy Pustyni. NIE EDYTUJ
\tRĘCZNIE. Liczby świata dla SerwerPasa, KlientPasa i MglaPasa (te same skrypty co las-pas, Bagno i Dżungla): przybycie,
\tKamień Powrotu, brama do Gór i to, co za nią, mgła Pustyni, przelot kamery, Strażnik Klepsydry; pole biom — nazwy
\ti teksty Pustyni (uchwyt PrzeniesDoPustyni, klucze pamięci, prawo wejścia z bramy Pustyni w Dżungli).
\tProstokąty to { x1, x2, z1, z2 } w poziomie świata; punkty to { x, y, z }.
]]
if not game:GetService("RunService"):IsStudio() then
\treturn {}
end
"""

NAGLOWEK_AKTOROW = """--[[
\tAktorzy walki PUSTYNI — WYGENEROWANE przez swiat/pustynia_pas_gra/generuj_dane.py (wpisy liczy
\tswiat/pustynia_potwory/do_gry/walka.py z rigów i klipów Pawła). NIE EDYTUJ RĘCZNIE.
\taktorzy — wiersze tabeli odtwarzacza (TestWalki2/Moduly/TabelaAktorow), punkty — zaczepy rigów dla Punkt_Bron /
\tPunkt_Pocisk / Punkt_Piers, nazwy — napisy w walce, wyglad — zmiany wyglądu umiejętności (EfektyPustyni).
\tCzyta je Moduly/PrzygotowanieAktorow (tylko w Play).
]]
if not game:GetService("RunService"):IsStudio() then
\treturn {}
end
"""

NAGLOWEK_WALKI = """--[[
\tDane silnika walki DLA KONTENERA PUSTYNI — WYGENEROWANE przez swiat/pustynia_pas_gra/generuj_dane.py. NIE EDYTUJ RĘCZNIE.
\tTo tools/walka/dane_walki.json BEZ ZMIAN (ten sam plik co src/server/Walka/Dane.luau) z dopisanymi na końcu listy
\tprzeciwnikami Pustyni z swiat/pustynia_pas_gra/przeciwnicy.py. Silnik (Statystyki, Przeciwnicy, Umiejetnosci, Silnik)
\tjest tą samą kopią co w lesie — zmieniają się tylko dane.
]]
"""


def tekst_walki():
    return NAGLOWEK_WALKI + "\nreturn " + GD_WALKI.luau(przeciwnicy.dane_walki_pustyni(), 0) + "\n"


def _walka_pokazu():
    """swiat/pustynia_potwory/do_gry/walka.py (Pawła): wpisy aktorów z rigów; jego importy szukają w do_gry."""
    for s in (DO_GRY, REPO):
        if s not in sys.path:
            sys.path.insert(0, s)
    return _modul("walka_pustyni_dla_gry", os.path.join(DO_GRY, "walka.py"))


def dane_aktorow():
    W = _walka_pokazu()
    wd = sys.modules.get("wdroz") or __import__("wdroz")
    ids = [a["klucz"] for a in AKTORZY]
    d = W.modul(ids, wd.strefy_mapy())
    return {"aktorzy": d["aktorzy"], "punkty": d["punkty"], "nazwy": d["nazwy"], "wyglad": d["wyglad"]}


def tekst_aktorow():
    return NAGLOWEK_AKTOROW + "\nreturn " + GD_WALKI.luau(dane_aktorow(), 0) + "\n"


def _dodatkowe(m, dp, dpa):
    return {CEL_WALKI: tekst_walki(), CEL_AKTOROW: tekst_aktorow()}


def konfiguracja():
    k = dict(GEN.KONFIG)
    biom = dict(BIOM_PUSTYNI)
    biom["wymaganie"] = _wymaganie()
    k.update({
        "id": "pustynia",
        "mapa": MAPA,
        "gatunki": GATUNKI,
        "straznik_gatunek": "straznik_klepsydry",
        "poziomy": (1, 65),
        "poziomy_stref": POZIOMY_STREF,
        "poziom_straznika": POZIOM_STRAZNIKA,
        "punkty_strumienia_u": PUNKTY_STRUMIENIA_U,
        "mgla_cel": MGLA_CEL,
        "wejscie_u": WEJSCIE_U,
        "ratunek_u": RATUNEK_U,
        "napis_bramy": ("LOCKED", "Defeat the Hourglass Guardian"),
        "tabliczka": ("PEAKS — COMING SOON", "the next biome starts here"),
        "biom": biom,
        "cel_potworow": CEL_POTWOROW, "cel_pasa": CEL_PASA,
        "naglowek_potworow": NAGLOWEK_POTWOROW, "naglowek_pasa": NAGLOWEK_PASA,
        "polecenie": "python -B swiat/pustynia_pas_gra/generuj_dane.py",
        "opis_walki": "tools/walka/dane_walki.json + swiat/pustynia_pas_gra/przeciwnicy.py",
        "przeciwnicy_dodatkowi": [p["id"] for p in przeciwnicy.PRZEPISY],
        "pliki_aktorow": [os.path.abspath(__file__)],
        "dodatkowe_pliki": _dodatkowe,
        # mapa ma kilka części „Płyta” w Teren/Grunt (FindFirstChild w serwerze bierze pierwszą z nich) — bez kontroli
        # położenia Płyty; obecność mapy (Wygenerowane) serwer sprawdza dalej
        "kontrola_plyty": False,
    })
    return k


KONFIG = konfiguracja()


def wszystko(bez_mapy=False):
    return GEN.wszystko(bez_mapy=bez_mapy, k=KONFIG)


def main():
    GEN.main(KONFIG)


if __name__ == "__main__":
    main()
