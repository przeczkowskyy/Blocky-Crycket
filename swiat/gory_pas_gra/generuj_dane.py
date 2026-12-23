#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dane gry Gór (Workspace/GoryPasGra) — TEN SAM generator co las-pas, Bagno, Dżungla i Pustynia
(swiat/las_pas_gra/generuj_dane.py) na konfiguracji Gór. Bez Studio.

    python -B swiat/gory_pas_gra/generuj_dane.py               # zapisuje cztery moduły i drukuje tabelę stref
    python -B swiat/gory_pas_gra/generuj_dane.py --sprawdz     # tylko sprawdza, czy pliki są aktualne (kod 1, gdy nie)
    python -B swiat/gory_pas_gra/generuj_dane.py --wyjscie DIR # zapis do innego folderu (testy determinizmu)

Wyjście (wygenerowane — nie edytować ręcznie):
  zrodla/DanePotworowGor.luau — strefy potworów Gór w formacie DanePotworow (w Studio Moduly/DanePotworow);
  zrodla/DaneGor.luau         — liczby świata Gór w formacie DanePasa (Moduly/DanePasa) + pole biom;
  zrodla/AktorzyGor.luau      — wpisy pięciu aktorów Gór do tabeli odtwarzacza walki (czyta je Moduly/PrzygotowanieAktorow);
  silnik/DaneWalkiGor.luau    — tools/walka/dane_walki.json z dopisanymi przeciwnikami Gór (przeciwnicy.py).

Wejścia (tylko odczyt): swiat/gory_pas/krotki (krótka mapa Gór), swiat/las_pas_gra (generator), swiat/pustynia_pas_gra
(punkt przed bramą Gór w Pustyni dla graczy bez prawa wejścia), przeciwnicy.py, tools/walka/dane_walki.json,
swiat/gory_potwory/do_gry (rigi i klipy: walka.py liczy z nich wpisy aktorów).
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
GEN = _modul("generuj_dane_las_pas_gra_dla_gor", os.path.join(PAS, "generuj_dane.py"))
GD_WALKI = _modul("generuj_dane_walki_dla_gor", os.path.join(REPO, "tools", "walka", "generuj_dane.py"))


def _modul_pustyni():
    """Generator Pustyni z JEJ przeciwnikami (pakiety mają moduł „przeciwnicy” — na czas wczytania podmiana)."""
    nasz = sys.modules.pop("przeciwnicy", None)
    sciezka = os.path.join(REPO, "swiat", "pustynia_pas_gra")
    sys.path.insert(0, sciezka)
    try:
        return _modul("generuj_dane_dzungli_dla_gor", os.path.join(sciezka, "generuj_dane.py"))
    finally:
        sys.path.remove(sciezka)
        sys.modules.pop("przeciwnicy", None)
        if nasz is not None:
            sys.modules["przeciwnicy"] = nasz


# dane Pustyni (poprzedni biom): punkt przed bramą Gór w Pustyni i atrybut jej otwarcia
PU = _modul_pustyni()
zrodlo_mapy = GEN.zrodlo_mapy

MAPA_GOR = os.path.join(REPO, "swiat", "gory_pas", "krotki")
CEL_POTWOROW = os.path.join(TU, "zrodla", "DanePotworowGor.luau")
CEL_PASA = os.path.join(TU, "zrodla", "DaneGor.luau")
CEL_AKTOROW = os.path.join(TU, "zrodla", "AktorzyGor.luau")
CEL_WALKI = os.path.join(TU, "silnik", "DaneWalkiGor.luau")
DO_GRY = os.path.join(REPO, "swiat", "gory_potwory", "do_gry")

# klucze GATUNKI = nazwy potworów z planu mapy Gór (etykieta nad potworem to ta sama nazwa)
GATUNKI = {
    "Bellhorn Ram": "baran_dzwonnik",
    "Cragtooth Marmot": "swistak_skalnik",
    "Galewing Eagle": "orzel_wichroskrzydly",
    "Rimebeard Yeti": "yeti_szronobrody",
    "Stone Shepherd": "kamienny_pasterz",
}
# Aktorzy walki (szablony modeli dla klienta): rigi Pawła z ReplicatedStorage/GoryPotwory/Aktorzy i klipy
# z ReplicatedStorage/GoryPotwory/Dane (swiat/gory_potwory/do_gry/wdroz.py). W Play kopiuje je
# Moduly/PrzygotowanieAktorow do Workspace/TestWalki2 — TestWalki2 w Edit zostaje bez zmian.
AKTORZY = [
    {"klucz": "baran_dzwonnik"}, {"klucz": "swistak_skalnik"}, {"klucz": "orzel_wichroskrzydly"},
    {"klucz": "yeti_szronobrody"}, {"klucz": "kamienny_pasterz"},
]

# Poziomy stref (PRZYJĘTE, DO ZMIANY): plan krainy §8 — Góry 65–85 (Pustynia kończy się Strażnikiem na 65). Scalone
# strefy (D-096): poziomy całej przegrody rozdawane po miejscach; rzadki Yeti na 84, Kamienny Pasterz na 85.
POZIOMY_STREF = {"br1": [65, 71], "cm1": [71, 77], "wc1": [77, 83], "ry1": [84, 84]}
POZIOM_STRAZNIKA = 85
# zagrody Gór leżą po jednej stronie Szlaku, więc pętle są krótsze niż w innych krainach (80–85 st zamiast 120), a potwory
# większe — mniej sztuk naraz niż w D-107 (7 / 8), odrodzenie to samo (2 s)
GESTOSC = dict(GEN.GESTOSC_D107)
GESTOSC["zwykla"] = {"naraz": 5, "max": 6, "odrodzenie_s": 2}
GESTOSC["strefy"] = {}
with open(os.path.join(MAPA_GOR, "plan_gor.json"), encoding="utf-8") as _f:
    _PLAN_KROTKI = json.load(_f)
with open(os.path.join(MAPA_GOR, "znaczniki.json"), encoding="utf-8") as _f:
    _ZN_KROTKIE = json.load(_f)
PUNKTY_STRUMIENIA_U = list(_PLAN_KROTKI["przelot_kamery"]["streaming_u"])
# mgła Gór: chłodny błękit z propozycji mapy (FogColor DDEBFA, koniec 550); wspólnego Lighting nie zmieniamy (MglaPasa u gracza)
MGLA_CEL = {"Density": 0.24, "Offset": 0.2, "Haze": 1.1, "Glare": 0.1, "Color": "DDEBFA", "Decay": "A9BFE8"}
# „gracz jest w Górach” zaczyna się 2 st za bramą Pustyni (jak Pustynia za bramą Dżungli)
_U_OD = _PLAN_KROTKI["pas"]["u_od"]                      # brama Gór w Pustyni (krótki pas)
_U_CZESCI = _ZN_KROTKIE["pas"]["zakres_czesci_u"][1]
WEJSCIE_U = (round(_U_OD + 2, 2), round(_U_CZESCI + 10, 2))
RATUNEK_U = (_U_OD, round(_U_CZESCI + 150, 2))  # ratunek tylko od bramy Pustyni w głąb Gór


def _wymaganie():
    """Gracz bez otwartej bramy Gór (atrybut gracza z serwera Pustyni) jest odsyłany przed bramę w Pustyni."""
    _, _, dpa_pu = PU.wszystko()
    p, q = dpa_pu["przedBrama"]["punkt"], dpa_pu["przedBrama"]["patrz"]
    wys = dpa_pu["przybycie"]["wysokosc"]
    b = dpa_pu["brama"]
    return {
        "atrybut": PU.BIOM_PUSTYNI["atrybutStraznik"],
        # cofanie nieuprawnionych Pustyni sięga x bramy + głębokość — Góry pilnują dopiero dalej (jedno pilnowanie)
        "odX": round(b["x"] + b["glebokosc"], 2),
        "punkt": [p[0], round(p[1] + wys, 2), p[2]], "patrz": [q[0], round(q[1] + wys, 2), q[2]],
        "komunikat": "The Peaks lie behind the Desert gate — defeat the Hourglass Guardian first.",
    }


BIOM_GOR = {
    "id": "gory", "nazwa": "Peaks",
    "uchwyt": "PrzeniesDoGor",
    "pamiecPrzelot": "widzialPrzelotGor", "pamiecStraznik": "pokonalStraznikaGor",
    "atrybutPrzelot": "WidzialPrzelotGor", "atrybutStraznik": "PokonalStraznikaGor",
    "atrybutPunktu": "PunktPrzybyciaGor", "atrybutPatrz": "PatrzPrzybyciaGor",
    "straznik": "Stone Shepherd",
    "komunikatBramy": "The Glacier gate is locked — defeat the Stone Shepherd.",
    "przekieruj": False,
    "podpisBramy": "Glacier gate open — Glacier coming soon",
    "banerBramy": "GLACIER GATE OPEN!",
    "podpisBanera": "Go past the Shepherd's Ring — next: Glacier",
    "podpisBaneraWkrotce": "Beyond the Shepherd's Ring — Glacier (coming soon)",
    "nastepny": {"mapa": "LodowiecPas", "nazwa": "Glacier"},
}

MAPA = dict(zrodlo_mapy.LAS)
MAPA.update({
    "plik_planu": os.path.join(MAPA_GOR, "plan_gor.json"),
    "plik_znacznikow": os.path.join(MAPA_GOR, "znaczniki.json"),
    "plik_czesci": os.path.join(MAPA_GOR, "czesci.json"),
    "kontener": "GoryPas", "klucz_bramy": "brama_lodowca", "nazwa_bramy": "brama do Lodowca",
    "grupa_wrot": "BramaLodowca/Wrota", "grupa_palisady": "BramaLodowca/Palisada", "zapowiedz": "ZapowiedzLodowca",
    "opis_mapy": "swiat/gory_pas/krotki", "opis_planu": "plan_gor.json (krótki)",
})

NAGLOWEK_POTWOROW = """--[[
\tDanePotworow (GÓRY) — WYGENEROWANE przez swiat/gory_pas_gra/generuj_dane.py z krótkiej mapy Gór
\t(swiat/gory_pas/krotki: plan_gor.json, znaczniki.json, czesci.json) i przeciwników Gór
\t(swiat/gory_pas_gra/przeciwnicy.py). NIE EDYTUJ RĘCZNIE: zmień plan, mapę albo konfigurację i uruchom
\tpython -B swiat/gory_pas_gra/generuj_dane.py.

\tFormat jak swiat/las_potwory/zrodla/DanePotworow.luau — w Studio Workspace/GoryPasGra/Moduly/DanePotworow; czytają
\tgo te same SerwerPotworow i KlientPotworow co w lesie. Współrzędne w układzie ŚWIATA (świat = (1100 + u; y; −700 + v)).
\tPoziomy stref z planu krainy (POZIOMY_STREF w generatorze).
]]
if not game:GetService("RunService"):IsStudio() then
\treturn {}
end
"""

NAGLOWEK_PASA = """--[[
\tDanePasa (GÓRY) — WYGENEROWANE przez swiat/gory_pas_gra/generuj_dane.py z planu i mapy Gór. NIE EDYTUJ
\tRĘCZNIE. Liczby świata dla SerwerPasa, KlientPasa i MglaPasa (te same skrypty co las-pas, Bagno, Dżungla i Pustynia): przybycie,
\tKamień Powrotu, brama do Lodowca i to, co za nią, mgła Gór, przelot kamery, Kamienny Pasterz; pole biom — nazwy
\ti teksty Gór (uchwyt PrzeniesDoGor, klucze pamięci, prawo wejścia z bramy Gór w Pustyni).
\tProstokąty to { x1, x2, z1, z2 } w poziomie świata; punkty to { x, y, z }.
]]
if not game:GetService("RunService"):IsStudio() then
\treturn {}
end
"""

NAGLOWEK_AKTOROW = """--[[
\tAktorzy walki GÓR — WYGENEROWANE przez swiat/gory_pas_gra/generuj_dane.py (wpisy liczy
\tswiat/gory_potwory/do_gry/walka.py z rigów i klipów Gór). NIE EDYTUJ RĘCZNIE.
\taktorzy — wiersze tabeli odtwarzacza (TestWalki2/Moduly/TabelaAktorow), punkty — zaczepy rigów dla Punkt_Bron /
\tPunkt_Pocisk / Punkt_Piers, nazwy — napisy w walce, wyglad — zmiany wyglądu umiejętności (EfektyGor).
\tCzyta je Moduly/PrzygotowanieAktorow (tylko w Play).
]]
if not game:GetService("RunService"):IsStudio() then
\treturn {}
end
"""

NAGLOWEK_WALKI = """--[[
\tDane silnika walki DLA KONTENERA GÓR — WYGENEROWANE przez swiat/gory_pas_gra/generuj_dane.py. NIE EDYTUJ RĘCZNIE.
\tTo tools/walka/dane_walki.json BEZ ZMIAN (ten sam plik co src/server/Walka/Dane.luau) z dopisanymi na końcu listy
\tprzeciwnikami Gór z swiat/gory_pas_gra/przeciwnicy.py. Silnik (Statystyki, Przeciwnicy, Umiejetnosci, Silnik)
\tjest tą samą kopią co w lesie — zmieniają się tylko dane.
]]
"""


def tekst_walki():
    return NAGLOWEK_WALKI + "\nreturn " + GD_WALKI.luau(przeciwnicy.dane_walki_gor(), 0) + "\n"


def _walka_pokazu():
    """swiat/gory_potwory/do_gry/walka.py (Pawła): wpisy aktorów z rigów; jego importy szukają w do_gry."""
    for s in (DO_GRY, REPO):
        if s not in sys.path:
            sys.path.insert(0, s)
    return _modul("walka_gor_dla_gry", os.path.join(DO_GRY, "walka.py"))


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
    biom = dict(BIOM_GOR)
    biom["wymaganie"] = _wymaganie()
    k.update({
        "id": "gory",
        "mapa": MAPA,
        "gatunki": GATUNKI,
        "straznik_gatunek": "kamienny_pasterz",
        "poziomy": (1, 85),
        "gestosc": GESTOSC,
        "poziomy_stref": POZIOMY_STREF,
        "poziom_straznika": POZIOM_STRAZNIKA,
        "punkty_strumienia_u": PUNKTY_STRUMIENIA_U,
        "mgla_cel": MGLA_CEL,
        "ryk": ("wiwat", 2.5),
        "wejscie_u": WEJSCIE_U,
        "ratunek_u": RATUNEK_U,
        "napis_bramy": ("LOCKED", "Defeat the Stone Shepherd"),
        "tabliczka": ("GLACIER — COMING SOON", "the next biome starts here"),
        "biom": biom,
        "cel_potworow": CEL_POTWOROW, "cel_pasa": CEL_PASA,
        "naglowek_potworow": NAGLOWEK_POTWOROW, "naglowek_pasa": NAGLOWEK_PASA,
        "polecenie": "python -B swiat/gory_pas_gra/generuj_dane.py",
        "opis_walki": "tools/walka/dane_walki.json + swiat/gory_pas_gra/przeciwnicy.py",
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
