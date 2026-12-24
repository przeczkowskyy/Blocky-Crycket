#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TARCZE WOJOWNIKA W GRZE — dane przedmiotów (slot OffHand) z wynik/bronie_gladkie/tarcze_wdrozenie.json (modele:
bronie_gladkie_tarcze.py, 10 tarcz: Bagno, Dżungla, epicka, dwie legendy, Unique). Status: propozycja; LICZBY ROBOCZE
(Karol 3.12.2026: „ceny i statystyki robocze, w skali epickich i legend”; premie, nazwy i ceny do decyzji ludzi).

Czyta: bronie_klas_roblox.py (wgranie GLB, akcesoria w BronieKlas: zaczep LeftGripAttachment, części Swiec_*, efekty),
bronie_klas_sklep.py (katalog kowala i Unique), swiat/stroje_proba/dane.py (przymierzalnia, przez katalogi).

Wpis katalogu: slot OffHand, klasa wojownik, chwyt „tarcza” (lewa łapa), kot = (zaczep, pos, rot) z tarcze_wdrozenie.json
(układ biblioteki postaci, jak korekta chwytu broni), pula krainy jak bronie setów, kuźnia bierze je z puli swojej krainy
(klasa × slot × kraina). Unique (Skrzydło Smoka Burzy) nie jest sprzedawana ani wykuwana — osobny katalog Unique.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
WYNIK = os.path.join(TU, "wynik", "bronie_gladkie")
WDROZENIE = os.path.join(WYNIK, "tarcze_wdrozenie.json")
POLA_UNIQUE = "Unique (wspólna dla wszystkich krain)"
PULE = {"las": "Lv 1-10", "bagno": "Bagno, Lv 11-20", "dzungla": "Dżungla, Lv 21-30"}
ZASOBY = os.path.join(TU, "bronie_klas_zasoby.json")
# rzadkość tarczy z notatki sejfu → rzadkość pola „rzadkosc” katalogów (jak bronie setów: zwykły / epicki / legendary / unique)
RZADKOSC = {"rzadka": "zwykly", "zwykła": "zwykly", "epicka": "epicki", "legendarna": "legendary", "unique": "unique"}   # Karol 18.12 (zadanie: zwykłe Pustyni): „zwykła” — tarcze zwykłych setów Pustyni
# LICZBY ROBOCZE: klucz wdrożenia -> (wymagany poziom, cena w Rybkach, baza +0, krok za ulepszenie). Poziomy jak broń tego
# samego setu (Bagno 11 / 13 / 15, epicka 18, legenda 20; Dżungla 21 / 23 / 25, legenda 30), cena ok. 3/4 ceny broni setu;
# Kondycja i blok tarczy (ułamek 0–0,1) rosną z poziomem; Unique poza łańcuchem, mocniejsza od legend.
LICZBY = {
    # Las (5.12.2026, bronie_gladkie_tarcze_las.py; Paweł: „rób tarcze”): poziom jak zestaw, cena ok. 3/4 miecza zestawu
    "wieko_beczki": (1, 30, {"Constitution": 1, "tarcza": 0.02}, {"tarcza": 0.005}),
    "szalka_wagi": (3, 110, {"Constitution": 1, "tarcza": 0.025}, {"tarcza": 0.005}),
    "pokrywka_garnka": (5, 200, {"Constitution": 1, "tarcza": 0.03}, {"tarcza": 0.005}),
    "dno_banki": (7, 320, {"Constitution": 2, "tarcza": 0.03}, {"tarcza": 0.005}),
    "giermka": (10, 490, {"Constitution": 2, "tarcza": 0.035}, {"tarcza": 0.005}),
    "kolo_ratunkowe": (11, 600, {"Constitution": 2, "tarcza": 0.04}, {"tarcza": 0.01}),
    "kapelusz_muchomora": (13, 750, {"Constitution": 3, "tarcza": 0.05}, {"tarcza": 0.01}),
    "packa_na_muchy": (15, 900, {"Constitution": 3, "tarcza": 0.06}, {"tarcza": 0.01}),
    "pancerz_klodoklapa": (18, 1300, {"Constitution": 4, "tarcza": 0.07}, {"Constitution": 1, "tarcza": 0.01}),
    "muszla_przyplywu": (20, 1700, {"Constitution": 5, "tarcza": 0.08}, {"Constitution": 1, "tarcza": 0.01}),
    "parasol_plazowy": (21, 1400, {"Constitution": 5, "tarcza": 0.06}, {"tarcza": 0.01}),
    "plaster_ananasa": (23, 1600, {"Constitution": 5, "tarcza": 0.07}, {"tarcza": 0.01}),
    "kolo_sterowe": (25, 1800, {"Constitution": 6, "tarcza": 0.07}, {"tarcza": 0.01}),
    "zwiniety_pancernik": (30, 3000, {"Constitution": 8, "tarcza": 0.09}, {"Constitution": 1, "tarcza": 0.01}),
    "skrzydlo_smoka": (30, 0, {"Constitution": 10, "tarcza": 0.1}, {"Constitution": 1, "tarcza": 0.01}),
    # Karol 21.12.2026 (zadanie: Góry i trzy nowe Unique — D-319): tarcza Kapitana, liczby jak Skrzydło Smoka
    "ster_okretu": (30, 0, {"Constitution": 10, "tarcza": 0.1}, {"Constitution": 1, "tarcza": 0.01}),
}


# PRZESUNIĘCIE tarczy w układzie MODELU tarczy (x, y, z: y wzdłuż przedramienia ku łokciu, z = na zewnątrz): ujemne y = ku
# nadgarstkowi, dodatnie z = od przedramienia. Dobrane kontrolą klatek (tarcze_chwyt.py kontrola, 3.12.2026): przy samym
# chwycie z bronie_gladkie_tarcze.py tarcza wchodziła o 0,08 st w czapkę/głowę w klipach z uniesioną lewą łapą (wiwat, unik,
# ciosy specjalne atak_mlot, miazdzacy_cios, kamienna_skora). Jedno przesunięcie na stałe (bez przełączania w klipach) —
# w żadnym klipie nie wchodzi w ciało (≥ +0,0), idle/chód/atak z zapasem ≥ 0,3, ziemia ≥ 0 (zmieniało tylko `pos` kota).
# Karol 18.12.2026 (test z testerami, zrzut z walki: „Tarcza powinna leżeć bliżej do ciała”): z = +0,30 dawało lukę
# 0,33 st. między tarczą a łapą i 0,42 do przedramienia (wzdłuż przedramienia 0,49 / 0,55 / 0,61; pasy wisiały
# w powietrzu). Bliska tarcza wchodziła w głowę przy uniesionej łapie, bo jej środek leżał w połowie przedramienia —
# teraz siedzi na łapie (punkt chwytu przy pięści: y = −0,45, z = 0, pasy obejmują przedramię) i jest lekko odchylona
# (POCHYLENIE_W_LAPIE). Duże tarcze mają własne wartości z przeszukania siatki (t, y, z, psi) na klatkach klipów walki.
# Kontrola (tarcze_chwyt.py kontrola --rasy --swiat, 24 tarcze): luka do łapy −0,01…+0,06 (duże do 0,18), do
# przedramienia 0,04–0,14 (duże do 0,29); każdy klip walki ≥ +0,05 na gołym kocie i na 7 rasach, ziemia ≥ 0.
PRZESUNIECIE_DOM = (0.0, -0.45, 0.0)
PRZESUNIECIE = {
    "kolo_ratunkowe": (0.0, -0.25, 0.05), "packa_na_muchy": (0.0, -0.25, 0.0), "skrzydlo_smoka": (0.0, -0.35, 0.0),
    "straznik_karawany": (0.0, -0.35, 0.0), "szalka_wagi": (0.0, -0.35, 0.0), "rycerz_dzungla_tarcza": (0.0, -0.35, 0.0),
    "pancerz_klodoklapa": (0.0, -0.45, 0.05), "kolo_sterowe": (0.0, -0.45, 0.03),
    "parasol_plazowy": (0.0, -0.19, 0.08), "muszla_przyplywu": (0.0, -0.10, 0.10),
    "lopata_lawinowa": (0.0, -0.38, 0.02),
    "lionheart_tarcza": (0.0, -0.33, 0.30),   # Paweł 24.12 (set za Robuxy, D-333): futrzany mankiet rękawicy jej nie przebija
    "ster_okretu": (0.0, -0.50, 0.0),   # Karol 22.12 (zadanie: drobne poprawki Gór): mewa na barku Kapitana 0,12 → 0,065
}
# pochylenie tarczy w łapie w układzie MODELU tarczy, stopnie: (t wokół osi X — ujemne = góra tarczy bliżej
# przedramienia, psi wokół osi Y — osi przedramienia); K = Ry(psi)·Rx(t), obrót wokół punktu chwytu (0, 0, 0) GLB
POCHYLENIE_W_LAPIE_DOM = (-6.0, 0.0)
POCHYLENIE_W_LAPIE = {
    "kolo_ratunkowe": (0.0, 20.0), "packa_na_muchy": (0.0, 12.0), "skrzydlo_smoka": (0.0, 0.0),
    "pancerz_klodoklapa": (-6.0, 12.0),
    "parasol_plazowy": (6.0, 16.0), "muszla_przyplywu": (6.0, 20.0),
    "mur_kopczykow": (-3.0, 16.0),   # Karol 21.12 (zadanie: Góry): każdy klip walki ≥ +0,056 na gołym kocie i 7 rasach
    "lopata_lawinowa": (0.0, 0.0),
    "ster_okretu": (-9.0, 0.0),
    "lionheart_tarcza": (-18.0, -50.0),   # lew zwrócony do przodu (przeszukanie: set_lionheart.py chwyt tarcza)
}


def pos_z_przesunieciem(pos, rot, d):
    """pos + R(rot)·d: przesunięcie d w układzie modelu tarczy jako zmiana pos w układzie zaczepu (obrót rot bez zmian)."""
    from swiat.postacie.biblioteka.postac import macierz_obrotu
    R = macierz_obrotu(*rot)
    return [round(float(pos[i] + sum(R[i][j] * d[j] for j in range(3))), 4) for i in range(3)]


def _macierz_pochylenia(klucz):
    """K = Ry(psi)·Rx(t) — pochylenie tarczy w łapie (układ modelu tarczy)."""
    import math
    t, psi = POCHYLENIE_W_LAPIE.get(klucz, POCHYLENIE_W_LAPIE_DOM)
    ct, st = math.cos(math.radians(t)), math.sin(math.radians(t))
    cp, sp = math.cos(math.radians(psi)), math.sin(math.radians(psi))
    rx = ((1.0, 0.0, 0.0), (0.0, ct, -st), (0.0, st, ct))
    ry = ((cp, 0.0, sp), (0.0, 1.0, 0.0), (-sp, 0.0, cp))
    return tuple(tuple(sum(ry[i][k] * rx[k][j] for k in range(3)) for j in range(3)) for i in range(3))


def kot_tarczy(pos, rot, klucz):
    """(pos, rot) korekty kota w grze dla tarczy `klucz` z chwytu modelu (pos, rot z tarcze_wdrozenie.json /
    stare_zestawy_wdrozenie.json): punkt modelu P trafia do K·P + d (K — POCHYLENIE_W_LAPIE, d — PRZESUNIECIE), czyli
    obrót R(rot)·K i pos + R(rot)·d. Ten sam wzór liczy kontrola klatek (punkty_w_grze)."""
    from swiat.postacie.biblioteka.postac import katy_z_macierzy, macierz_obrotu, mnoz
    d = PRZESUNIECIE.get(klucz, PRZESUNIECIE_DOM)
    R = mnoz(macierz_obrotu(*rot), _macierz_pochylenia(klucz))
    return pos_z_przesunieciem(pos, rot, d), [round(float(a), 2) for a in katy_z_macierzy(R)]


def punkty_w_grze(P, klucz):
    """Punkty modelu tarczy (N×3, układ GLB) tak, jak leżą w grze względem chwytu modelu: K·P + d."""
    import numpy as np
    d = PRZESUNIECIE.get(klucz, PRZESUNIECIE_DOM)
    return np.asarray(P, float) @ np.asarray(_macierz_pochylenia(klucz)).T + np.asarray(d, float)


def _json(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def tarcze_do_gry(tylko=None):
    """Tarcze z modelem (GLB) gotowe do gry: lista słowników {id, klucz, nazwa, zestaw, klasa, kraina, rzadkosc,
    rzadkosc_zrodlo, glb, efekty_json, efekty, kot, poziom, cena, baza, krok, pula, miecz_zestawu, ikona_plik}."""
    if not os.path.isfile(WDROZENIE):
        return []
    wgrane = {k for k, v in (_json(ZASOBY) if os.path.isfile(ZASOBY) else {}).items() if isinstance(v, dict) and v.get("asset")}
    wynik = []
    for klucz, w in _json(WDROZENIE).items():
        if klucz not in LICZBY:
            continue
        glb = os.path.join(REPO, w["glb"])
        # GLB jest tylko na komputerze, który go zbudował (pliki .glb poza gitem) — tarcza już wgrana do Roblox też się liczy
        if not (os.path.isfile(glb) or w["id"] in wgrane) or (tylko and w["id"] not in tylko):
            continue
        ef = _json(os.path.join(REPO, w["efekty_json"])) if w.get("efekty_json") else None
        c = w["chwyt"]
        d = PRZESUNIECIE.get(klucz, PRZESUNIECIE_DOM)
        poziom, cena, baza, krok = LICZBY[klucz]
        wynik.append({
            "id": w["id"], "klucz": klucz, "nazwa": w["nazwa"], "zestaw": w["zestaw"], "klasa": w["klasa"],
            "kraina": w.get("kraina"), "rzadkosc": RZADKOSC[w["rzadkosc"]], "rzadkosc_zrodlo": w["rzadkosc"],
            "glb": glb, "efekty_json": os.path.join(REPO, w["efekty_json"]) if w.get("efekty_json") else None,
            "efekty": ef, "kot": dict(zip(("zaczep", "pos", "rot"), (c["zaczep"],) + kot_tarczy(c["pos"], c["rot"], klucz))),
            "przesuniecie": list(d), "pochylenie_w_lapie": list(POCHYLENIE_W_LAPIE.get(klucz, POCHYLENIE_W_LAPIE_DOM)),
            "poziom": poziom, "cena": cena, "baza": dict(baza), "krok": dict(krok),
            "pula": PULE[w["kraina"]] if w.get("kraina") else POLA_UNIQUE, "miecz_zestawu": w.get("miecz_zestawu"),
            "ikona_plik": w["ikona"]})
    return wynik


def main():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    for t in tarcze_do_gry():
        print("%-28s %-10s %-10s Lv %-2d %5d Rybek  %s  efekty: %s" % (
            t["id"], t["kraina"] or "unique", t["rzadkosc"], t["poziom"], t["cena"], t["baza"],
            (t["efekty"] or {}).get("efekty", "-")))


if __name__ == "__main__":
    main()
