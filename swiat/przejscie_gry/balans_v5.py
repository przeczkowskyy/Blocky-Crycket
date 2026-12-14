#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Balans v5 — „gra na ok. 8 godzin” (zlecenie Karola z 10.12.2026). PROPOZYCJA LICZB, NIE KANON. Bez Roblox Studio.

    python -B swiat/przejscie_gry/balans_v5.py                      # tabela: dziś kontra v5, trzy klasy
    python -B swiat/przejscie_gry/balans_v5.py --przebiegow 20      # więcej graczy na wiersz (dokładniej, wolniej)
    python -B swiat/przejscie_gry/balans_v5.py --pakiety            # ile przyspieszają płatne pakiety (v5)
    python -B swiat/przejscie_gry/balans_v5.py --jeden mag v5 7     # jeden gracz: przebieg po kolei
    python -B swiat/przejscie_gry/balans_v5.py --zapis              # zapisuje balans_v5.json obok

Po co osobny plik: symulacja_przejscia.py liczy starego kowala i sklep, a nie zna kuźni ze składników, ocen F–SSS,
setów ani drzewka za Diamenty. Ten model jest lżejszy (jeden gracz, proste zasady zachowania), ale KAŻDĄ WALKĘ liczy
ten sam port silnika (tools/walka/silnik.py) na tych samych danych potworów, a bohatera składa prawdziwa logika stanu
gracza (swiat/stan_gracza/logika_stanu.py). Dane gry wczytuje symulacja_przejscia.gra().

Co jest w modelu: walki (zagrody, rzadki potwór, Strażnik), doświadczenie i poziomy, Rybki, składniki, kuźnia (szczęście
wsadu, tabela rzadkości, ochrona pierwszego wykucia i „Epic po 10”), oceny F–SSS (rolki za Rybki), premia za komplet,
jajka i pety (aktywny + zagroda z Rybkami na sekundę), drzewko za Diamenty, płatne pakiety, czas w mieście.
Czego nie ma: enchantera, questów, mistrza gier, sprzedaży petów, kilku graczy na serwerze.

ZESTAWY LICZB: DZIS = przybliżenie gry z plików (do porównania — pełny rachunek „dziś” daje symulacja_przejscia.py),
V5 = propozycja. Opis: B&C/Gra/Balans v5 — gra na ok. 8 godzin (propozycja).md.
"""
import argparse
import copy
import json
import math
import os
import random
import statistics
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
if TU not in sys.path:
    sys.path.insert(0, TU)
import symulacja_przejscia as SP  # noqa: E402

silnik, LS, LP = SP.silnik, SP.LS, SP.LP

KRAINY = ["las", "bagno", "dzungla"]
PANCERZE = ["OffHand", "Helmet", "Chest", "Gloves", "Boots", "Belt"]
ZAKLADKA_ZBROI = ["Helmet", "Chest", "Gloves", "Boots", "Belt"]
# udział slotu w puli statystyk i Pancerza z przedmiotów (suma 1)
WAGI = {"OffHand": 0.12, "Helmet": 0.18, "Chest": 0.27, "Gloves": 0.13, "Boots": 0.17, "Belt": 0.13}
RZADKOSCI = ["common", "rare", "epic", "legendary", "unique"]
OCENY = ["F", "D", "C", "B", "A", "S", "SS", "SSS"]

# ====================================================================================================================
# CZAS I ZACHOWANIE GRACZA (założenia, nie liczby gry)
# ====================================================================================================================
CZAS = {
    "dojscie_s": {"zwykly": 9.0, "rzadki": 15.0, "straznik": 6.0},   # jak symulacja_przejscia.CZAS
    "ekran_wyniku_s": 3.0,
    "pominiecie_s": 1.5,
    "wizyta_miasto_s": 40.0,      # Kamień Powrotu → bazar → z powrotem
    "wizyta_co_s": 300.0,         # do miasta najwyżej raz na 5 minut (chyba że przed Strażnikiem)
    "wykucie_s": 14.0,            # wybór wsadu, scenka kucia, założenie
    "rolka_s": 3.0,               # jedno zakręcenie kołem ocen
    "jajko_s": 25.0,
    "drzewko_s": 6.0,             # jeden zakup w drzewku
    "zagroda_s": 10.0,
    "nowa_kraina_s": 60.0,        # przelot, rozejrzenie się
    "poznawanie_s": {"las": 300.0, "bagno": 120.0, "dzungla": 120.0},   # pierwsze wizyty u NPC, czytanie okien
    "limit_min": 1500.0,
}
STYL = {
    "pomija_znane": 0.5, "tempo_znane": 2, "tempo_nowe": 1,   # jak styl „zwykly” symulacji przejścia
    "wsad": 8,                   # ile składników wkłada do jednego wykucia (4–16)
    "ocena_maks": "S",           # typowy gracz kręci najwyżej do S (SS to średnio 110 rolek na przedmiot)
    "ponad_poziom": 3,           # bije potwory najwyżej o tyle poziomów nad sobą (silny sprzęt = wyższe potwory = szybciej)
    "straznik_ponizej": 3,       # na Strażnika idzie najwcześniej tyle poziomów przed jego poziomem
    "jajek_na_kraine": 4,
    "zapas_rybek": 1.0,          # po zakupie ma zostać co najmniej tyle × koszt wykucia
    "proba_straznika_od": 0.30,  # idzie na Strażnika, gdy szacuje szansę co najmniej taką
    "min_szansa_zagrody": 0.75,  # szuka potwora, z którym wygrywa co najmniej tak często
}

# ====================================================================================================================
# LICZBY: DZIŚ (przybliżenie) I PROPOZYCJA V5
# ====================================================================================================================
TABELA_SZANS = [[4, 85, 12, 3, 0.03], [16, 66, 22, 11.5, 0.5], [48, 39, 33, 26, 2], [96, 22, 33, 40, 5],
                [192, 10, 30, 52, 8]]      # swiat/kuznia/ustawienia.json → szanse.tabela (plik Pawła, tylko odczyt)
KUZNIA_DZIS = {
    "koszt": {"las": 100, "bagno": 250, "dzungla": 450},
    "lup": {"zwykly": [1, 3], "rzadki": [2, 4], "straznik": [3, 6]},
    "szczescie": {"zwykly": 1, "rzadki": 4, "straznik": 12},
    "nizsza_kraina": 0.5,
    "tabela": TABELA_SZANS, "unique": {"od": 96, "procent": 0.5},
    "pierwsze": "rare", "bez_epika": 10,
    "szansa_broni": 0.5,          # zakładka WEAPONS: broń albo druga ręka
}
DRZEWKO_DZIS = [   # węzły, które dziś działają (src/shared/SkillTreeData.luau): koszt (10 + 5 × głębokość) × poziom
    {"id": "Player_Root", "glebokosc": 0, "maks": 1, "efekt": None},
    {"id": "Str1", "glebokosc": 1, "maks": 5, "efekt": ("staty", 0.02 * 0.26)},   # +2% jednej statystyki ≈ jej udział
    {"id": "Con1", "glebokosc": 1, "maks": 5, "efekt": ("staty", 0.02 * 0.28)},
    {"id": "Gold1", "glebokosc": 1, "maks": 5, "efekt": ("zloto", 0.03)},
    {"id": "Exp1", "glebokosc": 1, "maks": 5, "efekt": ("xp", 0.03)},
    {"id": "Loot", "glebokosc": 2, "maks": 5, "efekt": ("lup", 0.02)},
    {"id": "Gold2", "glebokosc": 2, "maks": 5, "efekt": ("zloto", 0.04)},
    {"id": "Exp2", "glebokosc": 2, "maks": 5, "efekt": ("xp", 0.04)},
    {"id": "All", "glebokosc": 4, "maks": 5, "efekt": ("staty", 0.01)},
]

DZIS = {
    "nazwa": "dziś (przybliżenie z plików gry)",
    "poziomy": {},
    "krzywa": {"a": 11.71, "b": 1.6},
    "lup": {},
    # bohater: pula 30 + 10 na poziom, broń 8 + 4 × poziom, pancerz 3 + 1,5 × poziom (tools/walka/wzorcowe.py)
    "bohater": {"pula_baza": 30, "pula_na_poziom": 10, "bron_baza": 8, "bron_na_poziom": 4,
                "pancerz_baza": 3.0, "pancerz_na_poziom": 1.5},
    # przedmioty dają dziś mało: broń +1…+12, zbroje po kilka punktów
    "przedmioty": {"bron": [1.0, 0.37], "pancerz_na_poziom": 0.25, "staty_na_poziom": 1.0, "wzorzec": ["common", "F"]},
    "rzadkosci": {"common": 1.0, "rare": 1.25, "epic": 1.5, "legendary": 2.0, "unique": 2.0},
    "oceny": {o: 1.0 for o in OCENY},       # ocen F–SSS nie ma jeszcze na serwerze
    "oceny_przy_wykuciu": {"F": 1.0},
    "rolki_do": {}, "rolka": {"las": 15, "bagno": 40, "dzungla": 75},
    "kuznia": dict(KUZNIA_DZIS, poziom_przedmiotu="pula"),
    "komplet": 0.10,
    "gemy": {"za_poziom": 10, "za_straznika": 100, "start": 0, "za_zagrode": 0},
    "drzewko": DRZEWKO_DZIS, "koszt_drzewka": lambda gl, poziom: 10 if gl == 0 else (10 + 5 * gl) * poziom,
    "zagroda": {"poziomy": [{"miejsc": 5, "cena": 0}], "stawki_mnoznik": 1.0, "mnozniki_jajek": None},
    "start_bron": {"K": 1, "rz": "common", "oc": "F"},
}

V5 = {
    "nazwa": "v5 — propozycja „ok. 8 godzin”",
    # zagrody na poziomach przedmiotów z katalogu: Las 1–10, Bagno 11–20, Dżungla 21–30
    "poziomy": {"bagno/r1": [11, 15], "bagno/b1": [15, 19], "bagno/k1": [19, 23], "bagno/t1": [23, 24],
                "bagno/straznik": [25, 25],
                "dzungla/z1": [26, 32], "dzungla/g1": [32, 38], "dzungla/o1": [38, 43], "dzungla/t1": [43, 44],
                "dzungla/straznik": [45, 45]},
    "krzywa": {"a": 35.0, "b": 1.6},
    "lup": {"bagno": {"doswiadczenie": 1.3}, "dzungla": {"doswiadczenie": 1.35}},
    "jajka_ceny": {"jajko_lesne": 300, "jajko_bagienne": 1500, "jajko_dzungli": 4000},
    # POŁOWA siły z poziomu, połowa z przedmiotów (D-242, odpowiedź Karola na pytanie 182, pytanie 202 wariant b):
    # pula 30 + 5 na poziom (było 10), broń 8 + 2 × poziom (było 4), pancerz 3 + 0,75 × poziom (było 1,5)
    "bohater": {"pula_baza": 30, "pula_na_poziom": 5, "bron_baza": 8, "bron_na_poziom": 2,
                "pancerz_baza": 3.0, "pancerz_na_poziom": 0.75},
    # komplet przedmiotów „wzorcowych” (Rare, ocena C, poziom = poziom gracza) dokłada drugą połowę — razem tyle, co
    # dziś wzór od poziomu, więc potwory nie wymagają strojenia od nowa
    "przedmioty": {"bron": [0.0, 2.0], "pancerz_na_poziom": 0.75, "staty_na_poziom": 5.0, "wzorzec": ["rare", "C"]},
    "rzadkosci": {"common": 1.0, "rare": 1.25, "epic": 1.55, "legendary": 2.0, "unique": 2.6},
    "oceny": {"F": 1.0, "D": 1.1, "C": 1.2, "B": 1.3, "A": 1.45, "S": 1.6, "SS": 1.8, "SSS": 2.0},
    "oceny_przy_wykuciu": {"F": 0.34, "D": 0.26, "C": 0.18, "B": 0.11, "A": 0.06, "S": 0.035, "SS": 0.012, "SSS": 0.003},
    "rolki_do": {"F": 0, "D": 1.1, "C": 2.5, "B": 5, "A": 11, "S": 30, "SS": 110, "SSS": 620},   # średnio rolek od F
    "rolka": {"las": 15, "bagno": 75, "dzungla": 180},
    "kuznia": dict(KUZNIA_DZIS, poziom_przedmiotu="gracz",    # przedmiot dostaje poziom gracza (do sufitu krainy)
                   koszt={"las": 100, "bagno": 500, "dzungla": 1200}),
    "komplet": 0.10,
    "gemy": {"za_poziom": 10, "za_straznika": 100, "start": 10, "za_zagrode": 15},
    "drzewko": None,       # wpisane niżej (DRZEWKO_V5)
    "koszt_drzewka": lambda gl, poziom: 10 if gl == 0 else int(round((10 + 5 * gl) * (1 + 0.5 * (poziom - 1)))),
    "zagroda": {"poziomy": [{"miejsc": 3, "cena": 0}, {"miejsc": 4, "cena": 500}, {"miejsc": 5, "cena": 1500},
                            {"miejsc": 6, "cena": 4000}, {"miejsc": 7, "cena": 8000}, {"miejsc": 8, "cena": 15000}],
                "stawki_mnoznik": 2.5, "mnozniki_jajek": {"jajko_lesne": 1.0, "jajko_bagienne": 4.0, "jajko_dzungli": 8.5}},
    "start_bron": {"K": 1, "rz": "rare", "oc": "C"},     # broń startowa klasy = wzorzec 1. poziomu (+2 obrażeń)
}
# Drzewko v5: „ulepszenia za awans”. efekt = (rodzaj, ile na poziom). Rodzaje liczone w modelu: staty (ułamek wszystkich
# statystyk), zloto, xp, lup (jedno i drugie), skladniki (szansa na dodatkowy składnik), szczescie (dodatek do szczęścia
# wsadu), tempo (krótsze dojście i karta wyniku), zagroda (Rybki z zagrody), rabat (taniej w kuźni i na kole ocen).
DRZEWKO_V5 = [
    {"id": "Hero_Root", "glebokosc": 0, "maks": 1, "efekt": None},
    {"id": "Power1", "glebokosc": 1, "maks": 5, "efekt": ("staty", 0.02)},
    {"id": "Gold1", "glebokosc": 1, "maks": 5, "efekt": ("zloto", 0.04)},
    {"id": "Exp1", "glebokosc": 1, "maks": 5, "efekt": ("xp", 0.04)},
    {"id": "SwiftPaws", "glebokosc": 1, "maks": 5, "efekt": ("tempo", 0.05)},
    {"id": "Scavenger", "glebokosc": 2, "maks": 5, "efekt": ("skladniki", 0.10)},
    {"id": "ForgeLuck", "glebokosc": 2, "maks": 5, "efekt": ("szczescie", 2.0)},
    {"id": "Power2", "glebokosc": 2, "maks": 5, "efekt": ("staty", 0.03)},
    {"id": "Bargain", "glebokosc": 2, "maks": 5, "efekt": ("rabat", 0.04)},
    {"id": "Treasure", "glebokosc": 2, "maks": 5, "efekt": ("lup", 0.03)},
    {"id": "FishFeast", "glebokosc": 2, "maks": 5, "efekt": ("zagroda", 0.10)},
    {"id": "Gold2", "glebokosc": 3, "maks": 5, "efekt": ("zloto", 0.05)},
    {"id": "Exp2", "glebokosc": 3, "maks": 5, "efekt": ("xp", 0.05)},
    {"id": "Power3", "glebokosc": 3, "maks": 5, "efekt": ("staty", 0.03)},
]
V5["drzewko"] = DRZEWKO_V5

# Wariant wdrożeniowy v5: bez zmiany logiki kuźni (plik Pawła) — przedmiot z puli krainy ma poziom z katalogu, a katalog
# jest przemapowany na poziomy 1–45 (10 progów na krainę). Wykuty przedmiot o poziomie wyższym niż gracz czeka w plecaku.
PROGI = {"las": list(range(1, 11)), "bagno": [11, 13, 14, 16, 17, 19, 20, 22, 23, 25],
         "dzungla": [26, 28, 30, 32, 34, 36, 38, 41, 43, 45]}
V5_PROGI = dict(V5, nazwa="v5 — wariant wdrożeniowy (poziomy przedmiotów z katalogu)",
                kuznia=dict(V5["kuznia"], poziom_przedmiotu="progi", progi=PROGI))
# Wariant „30 poziomów” do porównania: krainy 1–10 / 11–20 / 21–30 jak katalog dziś, ta sama krzywa
V5_30 = dict(V5, nazwa="v5 — 30 poziomów (do porównania)",
             poziomy={"bagno/r1": [11, 13], "bagno/b1": [14, 16], "bagno/k1": [17, 19], "bagno/t1": [19, 20],
                      "bagno/straznik": [20, 20], "dzungla/z1": [21, 23], "dzungla/g1": [24, 26],
                      "dzungla/o1": [27, 29], "dzungla/t1": [29, 30], "dzungla/straznik": [30, 30]},
             krzywa={"a": 14.0, "b": 2.2}, lup={})

PAKIETY = {   # co model rozumie z oferty sklepu Robux (src/shared/SklepRobuxDane.luau — atrapy, ceny robocze)
    "bez": {},
    "gold2x": {"zloto_x": 2.0},
    "luck2x": {"szczescie_x": 2.0},
    "vip": {"zloto_plus": 0.10},
    "starter": {"gemy": 500, "bron": {"K": 1, "rz": "epic", "oc": "A"}},
    "xp2x": {"xp_x": 2.0},                    # PROPOZYCJA nowego passa: podwójne doświadczenie
    "auto": {"tempo": 0.5},                   # PROPOZYCJA: auto-walka w zagrodzie (dojście i karta wyniku o połowę krótsze)
    # warianty auto-walki do oceny „czy to nie za mocne” (pytanie Karola 10.12): auto_pelna = biegnie sama do każdego
    # potwora, każdą znaną walkę pomija; auto_rowne = to samo, ale tylko potwory do własnego poziomu;
    # auto_slabsze = tylko potwory co najmniej 2 poziomy pod graczem (bezpieczna farma)
    "auto_pelna": {"tempo": 0.7, "pomija": 1.0},
    "auto_rowne": {"tempo": 0.7, "pomija": 1.0, "ponad_poziom": 0},
    "auto_slabsze": {"tempo": 0.7, "pomija": 1.0, "ponad_poziom": -2},
    "gems_s": {"gemy": 500},
    "gems_m": {"gemy": 2500},
    "wszystko": {"zloto_x": 2.0, "szczescie_x": 2.0, "zloto_plus": 0.10, "gemy": 3000},
    "wszystko_v5": {"zloto_x": 2.0, "szczescie_x": 2.0, "zloto_plus": 0.10, "gemy": 3000, "xp_x": 2.0, "tempo": 0.5},
}
CENY_PAKIETOW = {"gold2x": 149, "luck2x": 149, "vip": 299, "starter": 99, "gems_s": 49, "gems_m": 199,
                 "xp2x": 199, "auto": 249, "wszystko": 149 + 149 + 299 + 99 + 199,
                 "wszystko_v5": 149 + 149 + 299 + 99 + 199 + 199 + 249}


# ====================================================================================================================
# DANE GRY Z NAKŁADKĄ ZESTAWU
# ====================================================================================================================
def swiat(P):
    """Kopia danych gry z poziomami zagród, krzywą i wzorem bohatera zestawu P."""
    zm = {}
    if P["poziomy"]:
        zm["poziomy"] = P["poziomy"]
    if P["lup"]:
        zm["lup"] = P["lup"]
    G = SP.gra(zm or None)
    G["Ds"]["krzywa"]["a"], G["Ds"]["krzywa"]["b"] = P["krzywa"]["a"], P["krzywa"]["b"]
    B = P["bohater"]
    W = G["Ds"]["wzor"]
    W["bron_baza"], W["bron_na_poziom"] = B["bron_baza"], B["bron_na_poziom"]
    W["pancerz_baza"], W["pancerz_na_poziom"] = B["pancerz_baza"], B["pancerz_na_poziom"]
    for jid, cena in (P.get("jajka_ceny") or {}).items():
        next(j for j in G["Dp"]["jajka"] if j["id"] == jid)["cena"]["stala"] = cena
    return G


def wzorzec(P):
    rz, oc = P["przedmioty"]["wzorzec"]
    return P["rzadkosci"][rz] * P["oceny"][oc]


def moc(P, it):
    """Mnożnik przedmiotu względem wzorcowego (1,0 = wzorzec)."""
    return P["rzadkosci"][it["rz"]] * P["oceny"][it["oc"]] / wzorzec(P)


def cios(P, it):
    """D-269 (kuźnia, 10.12.2026): ocena obrażeń wykutej broni mnoży CAŁY cios broni (z poziomu i z przedmiotu).
    1,0, gdy zestaw liczb nie ma „cios_oceny” (stan sprzed D-269)."""
    C = P.get("cios_oceny")
    return C[it["oc"]] if C else 1.0


def wartosc(P, slot, it, L=None):
    I = P["przedmioty"]
    if slot == "Weapon":
        premia = (I["bron"][0] + I["bron"][1] * it["K"]) * moc(P, it)
        if P.get("cios_oceny") and L is not None:
            # gracz porównuje bronie po ciosie z karty: (cios z poziomu + premia przedmiotu) × ocena obrażeń
            B = P["bohater"]
            return (B["bron_baza"] + B["bron_na_poziom"] * L + premia) * cios(P, it)
        return premia
    return it["K"] * moc(P, it)


def szanse_rzadkosci(K, szczescie):
    """Tabela szans kuźni: liniowo między wierszami, poza zakresem wartości skrajne → {rzadkość: ułamek}."""
    T = K["tabela"]
    if szczescie <= T[0][0]:
        w = T[0][1:]
    elif szczescie >= T[-1][0]:
        w = T[-1][1:]
    else:
        for a, b in zip(T, T[1:]):
            if a[0] <= szczescie <= b[0]:
                u = (szczescie - a[0]) / float(b[0] - a[0])
                w = [x + (y - x) * u for x, y in zip(a[1:], b[1:])]
                break
    s = {"common": w[0], "rare": w[1], "epic": w[2], "legendary": w[3], "unique": 0.0}
    if szczescie >= K["unique"]["od"]:
        s["unique"] = K["unique"]["procent"]
        s["common"] = max(0.0, s["common"] - s["unique"])
    suma = sum(s.values())
    return {k: v / suma for k, v in s.items()}


def losuj_z(rozklad, r):
    x = 0.0
    ost = None
    for k, v in rozklad.items():
        x += v
        ost = k
        if r < x:
            return k
    return ost


# ====================================================================================================================
# JEDEN GRACZ
# ====================================================================================================================
def przejscie(G, P, klasa, ziarno, pakiet="bez", sledz=None):
    Ds, Dp = G["Ds"], G["Dp"]
    los = random.Random("%s|%s|%s|%d" % (P["nazwa"], klasa, pakiet, ziarno))
    X = PAKIETY[pakiet]
    K = P["kuznia"]
    I = P["przedmioty"]
    atrybuty = list(Ds["atrybuty_statystyk"].values())
    pety_rzadkosc = {r["id"]: i for i, r in enumerate(Dp["rzadkosci"])}
    stawki = dict(Dp["zagroda"]["stawki_s"])
    mn_jajek = P["zagroda"]["mnozniki_jajek"] or Dp["zagroda"]["mnozniki_jajek"]
    pet_po_id = {p["id"]: p for p in Dp["pety"]}
    sufity = {b["id"]: b["strefy"][-1]["od"] for b in G["biomy"]}

    L, xp, zloto, gemy = 1, 0, 0.0, float(P["gemy"]["start"] + X.get("gemy", 0))
    czas = 0.0
    sprzet = {"Weapon": dict(X.get("bron") or P["start_bron"], kraina="las")}
    skladniki = {k: {"zwykly": 0, "rzadki": 0, "straznik": 0} for k in KRAINY}
    wykuc, bez_epika = 0, 0
    plecak = []      # wykute przedmioty o poziomie wyższym niż gracz (tryb „progi”) — zakładane po awansie
    drzewko = {}
    premie = {"staty": 0.0, "zloto": 0.0, "xp": 0.0, "skladniki": 0.0, "szczescie": 0.0, "tempo": 0.0, "zagroda": 0.0,
              "rabat": 0.0}
    tempo_pakietu = X.get("tempo", 0.0)
    ponad = X.get("ponad_poziom", STYL["ponad_poziom"])
    pomija = X.get("pomija", STYL["pomija_znane"])
    pety, aktywny, zagroda_poz, jajek = [], None, 0, {k: 0 for k in KRAINY}
    t_zagroda, rybki_zagrody = 0.0, 0.0
    wersja = [0]
    szac = {}
    znane = set()
    R = {"krainy": {}, "poziomy": [], "wykuc": 0, "rzadkosci_wykuc": {r: 0 for r in RZADKOSCI}, "zarobione": 0.0,
         "wydane": {"kuznia": 0.0, "oceny": 0.0, "jajka": 0.0, "zagroda": 0.0}, "gemy_zdobyte": gemy, "gemy_wydane": 0.0,
         "rybki_zagrody": 0.0, "walki": 0, "przegrane": 0, "skonczyl": False}

    def komplet():
        kr = [sprzet[s]["kraina"] for s in ZAKLADKA_ZBROI if s in sprzet]  # uproszczenie: komplet = 5 części zbroi z jednej krainy
        return len(kr) == len(ZAKLADKA_ZBROI) and len(set(kr)) == 1

    def bohater():
        B = P["bohater"]
        staty = B["pula_baza"] + B["pula_na_poziom"] * (L - 1)
        pancerz = 0.0
        for s in PANCERZE:
            it = sprzet.get(s)
            if it:
                m = moc(P, it)
                staty += WAGI[s] * I["staty_na_poziom"] * it["K"] * m
                pancerz += WAGI[s] * I["pancerz_na_poziom"] * it["K"] * m
        it = sprzet.get("Weapon")
        bron = (I["bron"][0] + I["bron"][1] * it["K"]) * moc(P, it) if it else 0.0
        st = LS.rozdziel(Ds, Ds["rozklady"][klasa], int(round(staty)))
        o = LS.opis_bohatera(Ds, klasa, L, st)
        mody = [{"bron": round(bron, 2), "pancerz": round(pancerz, 2)}]
        if it and P.get("cios_oceny"):
            mody[0]["mnoznik_broni"] = cios(P, it)
            if it.get("rozrzut") is not None:
                mody[0]["rozrzut_broni"] = it["rozrzut"]
        proc = premie["staty"] + (P["komplet"] if komplet() else 0.0)
        if proc > 0:
            mody.append({"procent": {a: min(1.0, round(proc, 4)) for a in atrybuty}})
        lz, lx = min(0.5, premie["zloto"]), min(0.5, premie["xp"])
        if lz > 0 or lx > 0:
            mody.append({"lup": {"zloto": round(lz, 4), "doswiadczenie": round(lx, 4)}})
        if aktywny:
            mp = LP.mod_peta(Dp, aktywny)
            if mp:
                mody.append(mp)
        z = LS.zloz_modyfikatory(Ds, [SP._czysty(G, m, "v5") for m in mody])
        return LS.opis_z_modyfikatorami(Ds, o, z), z["lup"]

    def szansa(gat, pz, n=20):
        k = (wersja[0], gat, pz)
        if k not in szac:
            o, _ = bohater()
            szac[k] = sum(silnik.symuluj(o, {"potwor": gat, "poziom": pz}, 1000 + i)["wynik"] == "wygrana"
                          for i in range(n)) / float(n)
        return szac[k]

    def zagroda_tik():
        nonlocal zloto, t_zagroda, rybki_zagrody
        if pety:
            miejsc = P["zagroda"]["poziomy"][zagroda_poz]["miejsc"]
            stoja = sorted([p for p in pety if p != aktywny] or [],
                           key=lambda q: -(stawki[pet_po_id[q]["rzadkosc"]] * mn_jajek[pet_po_id[q]["jajko"]]))[:miejsc]
            na_s = sum(stawki[pet_po_id[q]["rzadkosc"]] * mn_jajek[pet_po_id[q]["jajko"]] for q in stoja)
            na_s *= P["zagroda"]["stawki_mnoznik"] * (1 + premie["zagroda"])
            d = na_s * max(0.0, czas - t_zagroda)
            zloto += d
            rybki_zagrody += d
        t_zagroda = czas

    def wykuj(kraina):
        nonlocal zloto, wykuc, bez_epika, czas
        nr = KRAINY.index(kraina)
        koszt = K["koszt"][kraina] * (1 - premie["rabat"])
        # wsad: najpierw najcenniejsze składniki tej krainy, potem niższych krain (połowa szczęścia)
        zostalo, szcz = STYL["wsad"], 0.0
        for kr in [kraina] + [k for k in reversed(KRAINY[:nr])]:
            for ranga in ("straznik", "rzadki", "zwykly"):
                n = min(zostalo, skladniki[kr][ranga])
                if n > 0:
                    skladniki[kr][ranga] -= n
                    zostalo -= n
                    szcz += n * K["szczescie"][ranga] * (1.0 if kr == kraina else K["nizsza_kraina"])
        szcz = (szcz + premie["szczescie"]) * X.get("szczescie_x", 1.0)
        s = szanse_rzadkosci(K, szcz)
        rz = losuj_z(s, los.random())
        if wykuc == 0 and RZADKOSCI.index(rz) < RZADKOSCI.index(K["pierwsze"]):
            rz = K["pierwsze"]
        if bez_epika >= K["bez_epika"] and RZADKOSCI.index(rz) < RZADKOSCI.index("epic"):
            rz = "epic"
        bez_epika = 0 if RZADKOSCI.index(rz) >= RZADKOSCI.index("epic") else bez_epika + 1
        wykuc += 1
        zloto -= koszt
        R["wydane"]["kuznia"] += koszt
        R["wykuc"] += 1
        R["rzadkosci_wykuc"][rz] += 1
        czas += CZAS["wykucie_s"]
        sufit = sufity[kraina]
        bron_stara = sprzet["Weapon"]["K"] < L - 2 or (sprzet["Weapon"]["rz"] == "common" and los.random() < 0.25)
        if bron_stara:
            slot = "Weapon" if los.random() < K["szansa_broni"] else "OffHand"
        else:
            slot = los.choice(ZAKLADKA_ZBROI)
        if K["poziom_przedmiotu"] == "gracz":
            kp = min(L, sufit)
        elif K["poziom_przedmiotu"] == "progi":
            kp = los.choice(K["progi"][kraina])
            if kp > L:
                plecak.append((slot, {"K": kp, "rz": rz, "oc": losuj_z(P["oceny_przy_wykuciu"], los.random()),
                                      "kraina": kraina}))
                return
        else:
            kp = los.randint(nr * 10 + 1, (nr + 1) * 10)      # katalog: Las 1–10, Bagno 11–20, Dżungla 21–30
            if kp > L:
                return      # za wysoki poziom przedmiotu — leży w plecaku (model go nie zakłada)
        oc = losuj_z(P["oceny_przy_wykuciu"], los.random())
        nowy = {"K": kp, "rz": rz, "oc": oc, "kraina": kraina}
        if slot == "Weapon" and P.get("rozrzut_broni"):
            nowy["rozrzut"] = round(los.uniform(*P["rozrzut_broni"]), 3)      # D-269: każda wykuta broń ma własny rozrzut
        if slot not in sprzet or wartosc(P, slot, nowy, L) > wartosc(P, slot, sprzet[slot], L):
            sprzet[slot] = nowy
            wersja[0] += 1

    def oceny(kraina):
        nonlocal zloto, czas
        Rd = P["rolki_do"]
        if not Rd:
            return
        zapas = K["koszt"][kraina] * STYL["zapas_rybek"] * 2
        na_slot = P.get("rolek_na_slot") or {}      # ile statystyk przedmiotu trzeba przekręcić (D-269: każda ma swoją ocenę)
        while True:      # zachłannie: najtańszy następny stopień wśród założonych przedmiotów tej krainy (broń liczona podwójnie)
            naj = None
            for slot in ["Weapon"] + PANCERZE:
                it = sprzet.get(slot)
                if not it or OCENY.index(it["oc"]) >= OCENY.index(STYL["ocena_maks"]):
                    continue
                # D-269: ocena obrażeń mnoży cały cios, więc opłaca się kręcić także starą broń z poprzedniej krainy
                if it["kraina"] != kraina and not (slot == "Weapon" and P.get("cios_oceny")):
                    continue
                nast = OCENY[OCENY.index(it["oc"]) + 1]
                # koło startujące od F (D-269): ocena z wykucia nic nie daje na kole — płaci się całą drogę od F,
                # więc liczy się to, ile rolek gracz już w ten przedmiot włożył, a nie ocena, z którą go wykuł
                juz = it.get("rolek", 0.0) if P.get("kolo_od_F") else Rd[it["oc"]]
                rolek = max(1.0, Rd[nast] - juz) * na_slot.get(slot, 1.0)
                cena = P["rolka"][it["kraina"]] * (1 - premie["rabat"])      # rolka kosztuje według krainy przedmiotu
                waga = rolek * cena / (2.0 if slot == "Weapon" else 1.0)
                if naj is None or waga < naj[0]:
                    naj = (waga, rolek, it, nast, cena)
            if naj is None or zloto - naj[1] * naj[4] < zapas:
                return
            _, rolek, it, nast, cena = naj
            it["rolek"] = Rd[nast]
            R["rolek"] = R.get("rolek", 0.0) + rolek
            zloto -= rolek * cena
            R["wydane"]["oceny"] += rolek * cena
            czas += rolek * CZAS["rolka_s"]
            it["oc"] = nast
            wersja[0] += 1

    def jajka(kraina):
        nonlocal zloto, czas, aktywny
        j = LP.jajko_krainy(Dp, kraina)
        if not j:
            return
        cena = j["cena"]["stala"]
        while jajek[kraina] < STYL["jajek_na_kraine"] and zloto >= cena * 1.5:
            zloto -= cena
            R["wydane"]["jajka"] += cena
            jajek[kraina] += 1
            czas += CZAS["jajko_s"]
            pid = LP.losuj(Dp, j, los.random())
            pety.append(pid)
            naj = max(pety, key=lambda q: (pety_rzadkosc[pet_po_id[q]["rzadkosc"]], mn_jajek[pet_po_id[q]["jajko"]]))
            if naj != aktywny:
                aktywny = naj
                wersja[0] += 1
        # miejsca w zagrodzie
        nonlocal zagroda_poz
        Z = P["zagroda"]["poziomy"]
        while zagroda_poz + 1 < len(Z) and len(pety) - 1 > Z[zagroda_poz]["miejsc"] and zloto >= Z[zagroda_poz + 1]["cena"] * 2:
            zagroda_poz += 1
            zloto -= Z[zagroda_poz]["cena"]
            R["wydane"]["zagroda"] += Z[zagroda_poz]["cena"]
            czas += CZAS["zagroda_s"]

    def kup_drzewko():
        nonlocal gemy, czas
        while True:
            naj = None
            for w in P["drzewko"]:
                p = drzewko.get(w["id"], 0)
                if p >= w["maks"]:
                    continue
                if w["glebokosc"] > 0 and drzewko.get(P["drzewko"][0]["id"], 0) < 1:
                    continue
                c = P["koszt_drzewka"](w["glebokosc"], p + 1)
                if naj is None or c < naj[0]:
                    naj = (c, w)
            if naj is None or naj[0] > gemy:
                return
            c, w = naj
            gemy -= c
            R["gemy_wydane"] += c
            drzewko[w["id"]] = drzewko.get(w["id"], 0) + 1
            czas += CZAS["drzewko_s"]
            if w["efekt"]:
                rodzaj, ile = w["efekt"]
                if rodzaj == "lup":
                    premie["zloto"] += ile
                    premie["xp"] += ile
                else:
                    premie[rodzaj] += ile
                wersja[0] += 1

    def miasto(kraina):
        nonlocal czas
        zagroda_tik()
        t0 = czas
        czas += CZAS["wizyta_miasto_s"]
        # wykucia: dopóki jest wsad i Rybki
        def wsadu():
            nr = KRAINY.index(kraina)
            return sum(sum(skladniki[k].values()) for k in KRAINY[:nr + 1])
        n = 0
        while wsadu() >= STYL["wsad"] and zloto >= K["koszt"][kraina] * (1 - premie["rabat"]) and n < 12:
            wykuj(kraina)
            n += 1
        jajka(kraina)
        oceny(kraina)
        kup_drzewko()
        return czas - t0

    stan_kr = None
    for bi, b in enumerate(G["biomy"]):
        kraina = b["id"]
        strefy = b["strefy"]
        zwykle = [s for s in strefy if not s["straznik"]]
        straznik = strefy[-1]
        kr = {"start": czas, "t_walki": 0.0, "t_miasto": 0.0, "walki": 0, "przegrane": 0, "proby_straznika": 0,
              "poziom_start": L, "wykuc": 0, "awanse": 0}
        R["krainy"][kraina] = kr
        czas += CZAS["nowa_kraina_s"] if bi > 0 else 0.0
        czas += CZAS["poznawanie_s"][kraina]
        kr["t_miasto"] += CZAS["poznawanie_s"][kraina]
        ost_wizyta = czas
        rzadki_od = 0.0
        straznik_od = 0.0
        wersja_po_przegranej = -1
        zaliczone = set()
        pokonany = False
        wyk0 = R["wykuc"]
        while not pokonany:
            if czas > CZAS["limit_min"] * 60:
                kr["koniec"] = czas
                R["czas_min"] = czas / 60.0
                R["poziom"] = L
                return R
            # ---- wizyta w mieście
            nr = KRAINY.index(kraina)
            wsad_jest = sum(sum(skladniki[k].values()) for k in KRAINY[:nr + 1]) >= STYL["wsad"]
            bron_stara = sprzet["Weapon"]["K"] < L - 2
            chce_straznika = (L >= straznik["od"] - STYL["straznik_ponizej"] and wersja_po_przegranej != wersja[0]
                              and czas >= straznik_od)
            if (wsad_jest and (wykuc == 0 or czas - ost_wizyta >= CZAS["wizyta_co_s"]
                               or (bron_stara and czas - ost_wizyta >= 90))) \
                    or (chce_straznika and wsad_jest and czas - ost_wizyta >= 60):
                kr["t_miasto"] += miasto(kraina)
                ost_wizyta = czas
            # ---- cel
            cel = None
            if chce_straznika and szansa(straznik["gatunek"], straznik["od"]) >= STYL["proba_straznika_od"]:
                cel = straznik
            pz = None
            if cel is None:
                # najwyższa zagroda i najwyższy poziom potwora (do własnego + 1), z którym szacuje dość dużą szansę;
                # gdy nigdzie jej nie ma — najsłabszy potwór pierwszej zagrody krainy
                for s in reversed([s for s in zwykle if s["od"] <= L + ponad]):
                    if s["ranga"] == "rzadki" and czas < rzadki_od:
                        continue
                    for p in range(min(L + ponad, s["do"]), s["od"] - 1, -1):
                        if szansa(s["gatunek"], p) >= STYL["min_szansa_zagrody"]:
                            cel, pz = s, p
                            break
                    if cel is not None:
                        break
                if cel is None:
                    cel, pz = zwykle[0], zwykle[0]["od"]
            gat = cel["gatunek"]
            if cel["straznik"]:
                pz = cel["od"]
            ranga = "straznik" if cel["straznik"] else cel["ranga"]
            # ---- walka
            t0 = czas
            czas += CZAS["dojscie_s"][ranga] * (1 - min(0.5, premie["tempo"])) * (1 - (0.0 if cel["straznik"] else tempo_pakietu))
            o, premia = bohater()
            r = silnik.symuluj(o, {"potwor": gat, "poziom": pz}, los.randrange(1, 2 ** 31 - 1))
            wygrana = r["wynik"] == "wygrana"
            znany = gat in znane
            if cel["straznik"]:
                t_widok = r["czas"]
            elif znany and los.random() < pomija:
                t_widok = CZAS["pominiecie_s"]
            else:
                tempo = STYL["tempo_znane"] if znany else STYL["tempo_nowe"]
                t_widok = (r["czas"] - G["final_s"]) / tempo + G["final_s"]
            czas += t_widok + CZAS["ekran_wyniku_s"] * (1 - min(0.5, premie["tempo"])) * (1 - (0.0 if cel["straznik"] else tempo_pakietu))
            znane.add(gat)
            kr["walki"] += 1
            R["walki"] += 1
            lup = r["lup"]
            dod = LS.premia_lupu(Ds, lup, premia)
            L0 = L
            zysk = int(round((lup["doswiadczenie"] + dod["doswiadczenie"]) * X.get("xp_x", 1.0)))
            suf = (P.get("sufit_krainy") or {}).get(kraina)     # 14.12.2026: propozycja miękkiego sufitu poziomu krainy
            if suf and L >= suf:
                zysk = int(round(zysk * P.get("ponad_sufit_xp", 0.1)))
            L, xp, awanse = LS.awans(Ds, L, xp, zysk)
            if awanse:
                gemy += P["gemy"]["za_poziom"] * awanse
                R["gemy_zdobyte"] += P["gemy"]["za_poziom"] * awanse
                kr["awanse"] += awanse
                for _ in range(awanse):
                    R["poziomy"].append(round(czas / 60.0, 2))
                wersja[0] += 1
                for wpis in [w for w in plecak if w[1]["K"] <= L]:
                    plecak.remove(wpis)
                    sl, it = wpis
                    if sl not in sprzet or wartosc(P, sl, it, L) > wartosc(P, sl, sprzet[sl], L):
                        sprzet[sl] = it
            if wygrana:
                zl = (lup["zloto"] + dod["zloto"]) * X.get("zloto_x", 1.0) * (1 + X.get("zloto_plus", 0.0))
                zloto += zl
                R["zarobione"] += zl
                g1 = lup.get("gemy", 0)
                gemy += g1
                R["gemy_zdobyte"] += g1
                lo, hi = K["lup"][ranga]
                n = los.randint(lo, hi)
                if los.random() < premie["skladniki"]:
                    n += 1
                skladniki[kraina][ranga] += n
                if cel["id"] not in zaliczone:
                    zaliczone.add(cel["id"])
                    if P["gemy"]["za_zagrode"] and not cel["straznik"]:
                        gemy += P["gemy"]["za_zagrode"]
                        R["gemy_zdobyte"] += P["gemy"]["za_zagrode"]
                if cel["straznik"]:
                    gemy += P["gemy"]["za_straznika"]
                    R["gemy_zdobyte"] += P["gemy"]["za_straznika"]
                    pokonany = True
                elif ranga == "rzadki":
                    rzadki_od = czas + cel["odrodzenie"]
            else:
                kr["przegrane"] += 1
                R["przegrane"] += 1
                kara = LS.kara_przegranej(Ds, zloto, pz, Ds["kara"]["procent"])
                zloto -= kara
                if cel["straznik"]:
                    wersja_po_przegranej = wersja[0]
                    straznik_od = czas + cel["odrodzenie"]
            if cel["straznik"]:
                kr["proby_straznika"] += 1
                if "poziom_pierwszej_proby" not in kr:
                    kr["poziom_pierwszej_proby"] = L0
            kr["t_walki"] += czas - t0
            if sledz is not None:
                sledz.append((round(czas / 60.0, 1), kraina, cel["id"], gat, pz, L, r["wynik"], int(zloto), int(gemy),
                              {s: "%d%s%s" % (it["K"], it["rz"][0], it["oc"]) for s, it in sprzet.items()}))
        zagroda_tik()
        kr["koniec"] = czas
        kr["min"] = (czas - kr["start"]) / 60.0
        kr["poziom_koniec"] = L
        kr["wykuc"] = R["wykuc"] - wyk0
        kr["bron"] = "%s/%s" % (sprzet["Weapon"]["kraina"], sprzet["Weapon"]["oc"])      # skąd i z jaką oceną jest broń
        kr["zloto_po"] = zloto
    R["skonczyl"] = True
    R["czas_min"] = czas / 60.0
    R["poziom"] = L
    R["zloto_zostalo"] = zloto
    R["gemy_zostalo"] = gemy
    R["rybki_zagrody"] = rybki_zagrody
    R["sprzet"] = {s: dict(it) for s, it in sprzet.items()}
    R["drzewko"] = dict(drzewko)
    R["pety"] = list(pety)
    odst = [b - a for a, b in zip(R["poziomy"], R["poziomy"][1:])]
    R["najdluzej_bez_awansu_min"] = max(odst) if odst else 0.0
    return R


# ====================================================================================================================
# ZESTAWIENIA
# ====================================================================================================================
def med(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else float("nan")


def policz(P, klasy, przebiegow, pakiet="bez", ziarno0=1):
    G = swiat(P)
    W = []
    for klasa in klasy:
        for z in range(przebiegow):
            W.append((klasa, przejscie(G, P, klasa, ziarno0 + z, pakiet)))
    return W


def podsumuj(W):
    S = {"graczy": len(W), "skonczylo": sum(1 for _, r in W if r["skonczyl"])}
    ok = [r for _, r in W if r["skonczyl"]]
    if not ok:
        return S
    S["czas_min"] = med([r["czas_min"] for r in ok])
    S["walki"] = med([r["walki"] for r in ok])
    S["przegrane"] = med([r["przegrane"] for r in ok])
    S["wykuc"] = med([r["wykuc"] for r in ok])
    S["zarobione"] = med([r["zarobione"] for r in ok])
    S["zostalo"] = med([r["zloto_zostalo"] for r in ok])
    S["rybki_zagrody"] = med([r["rybki_zagrody"] for r in ok])
    S["gemy_zdobyte"] = med([r["gemy_zdobyte"] for r in ok])
    S["gemy_wydane"] = med([r["gemy_wydane"] for r in ok])
    S["bez_awansu"] = med([r["najdluzej_bez_awansu_min"] for r in ok])
    S["wydane"] = {k: med([r["wydane"][k] for r in ok]) for k in ok[0]["wydane"]}
    S["rolek"] = med([r.get("rolek", 0.0) for r in ok])
    S["rzadkosci"] = {k: round(statistics.mean([r["rzadkosci_wykuc"][k] for r in ok]), 2) for k in RZADKOSCI}
    S["krainy"] = {}
    for kr in KRAINY:
        S["krainy"][kr] = {p: med([r["krainy"][kr].get(p) for r in ok]) for p in
                          ("min", "walki", "przegrane", "proby_straznika", "poziom_koniec", "wykuc", "poziom_pierwszej_proby")}
        S["krainy"][kr]["t_walki_min"] = med([r["krainy"][kr]["t_walki"] / 60.0 for r in ok])
        S["krainy"][kr]["t_miasto_min"] = med([r["krainy"][kr]["t_miasto"] / 60.0 for r in ok])
        bronie = [r["krainy"][kr].get("bron") for r in ok if r["krainy"][kr].get("bron")]
        S["krainy"][kr]["bron"] = {b: bronie.count(b) for b in sorted(set(bronie))}
    return S


def wiersz(nazwa, S):
    if "czas_min" not in S:
        return "%-34s nikt nie skończył (%d graczy)" % (nazwa, S["graczy"])
    k = S["krainy"]
    return ("%-34s %5.0f min (%4.1f h) | Las %4.0f  Bagno %4.0f  Dżungla %4.0f | walk %5.0f, przegr. %3.0f | wykuć %3.0f | "
            "Rybki %7.0f, zostaje %6.0f, zagroda %6.0f | Diam. %4.0f/%4.0f | bez awansu do %4.1f min | skończyło %d/%d" % (
                nazwa, S["czas_min"], S["czas_min"] / 60.0, k["las"]["min"], k["bagno"]["min"], k["dzungla"]["min"],
                S["walki"], S["przegrane"], S["wykuc"], S["zarobione"], S["zostalo"], S["rybki_zagrody"],
                S["gemy_wydane"], S["gemy_zdobyte"], S["bez_awansu"], S["skonczylo"], S["graczy"]))


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Balans v5 — gra na ok. 8 godzin (propozycja)")
    ap.add_argument("--przebiegow", type=int, default=6)
    ap.add_argument("--klasy", default="wojownik,zwiadowca,mag")
    ap.add_argument("--pakiety", action="store_true")
    ap.add_argument("--jeden", nargs=3, metavar=("KLASA", "ZESTAW", "ZIARNO"))
    ap.add_argument("--zapis", action="store_true")
    ap.add_argument("--tylko", default="")
    a = ap.parse_args(argv)
    klasy = a.klasy.split(",")
    ZESTAWY = {"dzis": DZIS, "v5": V5, "v5_progi": V5_PROGI, "v5_30": V5_30}
    if a.jeden:
        P = ZESTAWY[a.jeden[1]]
        sl = []
        r = przejscie(swiat(P), P, a.jeden[0], int(a.jeden[2]), sledz=sl)
        ost = None
        for w in sl:
            if ost is None or w[5] != ost or w[6] == "przegrana" or w[2] == "straznik":
                print(w)
            ost = w[5]
        print(json.dumps({k: v for k, v in r.items() if k != "poziomy"}, ensure_ascii=False, indent=1, default=str))
        return
    wynik = {}
    for zid, P in ZESTAWY.items():
        if a.tylko and zid not in a.tylko.split(","):
            continue
        for klasa in klasy:
            S = podsumuj(policz(P, [klasa], a.przebiegow))
            wynik["%s/%s" % (zid, klasa)] = S
            print(wiersz("%s · %s" % (zid, klasa), S))
            if "krainy" in S:
                for kr in KRAINY:
                    x = S["krainy"][kr]
                    print("      %-8s %5.0f min: walki %4.0f min (%3.0f walk, %2.0f przegr.), miasto %4.0f min, wykuć %3.0f, "
                          "Strażnik: prób %1.0f od poz. %2.0f, koniec na poz. %2.0f" % (
                              kr, x["min"], x["t_walki_min"], x["walki"], x["przegrane"], x["t_miasto_min"], x["wykuc"],
                              x["proby_straznika"], x["poziom_pierwszej_proby"], x["poziom_koniec"]))
                print("      wydatki Rybek:", {k: int(v) for k, v in S["wydane"].items()}, "| wykucia wg rzadkości:", S["rzadkosci"])
    if a.pakiety:
        print("\nPłatne pakiety (v5, wszystkie klasy razem):")
        baza = None
        for pid in PAKIETY:
            S = podsumuj(policz(V5, klasy, a.przebiegow, pid))
            wynik["pakiet/" + pid] = S
            if pid == "bez":
                baza = S.get("czas_min")
            if "czas_min" in S and baza:
                osz = baza - S["czas_min"]
                cena = CENY_PAKIETOW.get(pid)
                print("  %-10s %5.0f min (%4.1f h)  oszczędza %4.0f min (%3.0f%%)%s" % (
                    pid, S["czas_min"], S["czas_min"] / 60.0, osz, 100.0 * osz / baza,
                    ("  · %d R$ → %.0f R$ za godzinę" % (cena, cena / (osz / 60.0))) if cena and osz > 1 else ""))
    if a.zapis:
        with open(os.path.join(TU, "balans_v5.json"), "w", encoding="utf-8") as f:
            json.dump(wynik, f, ensure_ascii=False, indent=1, default=str)


if __name__ == "__main__":
    main()
