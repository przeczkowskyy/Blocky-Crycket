# -*- coding: utf-8 -*-
"""Kiedy co gra w pojedynku strzelca z bramkarzem (dwa zakończenia: obrona i gol).

Chwile zdarzeń czytam z `swiat/pojedynek_bramkarz/zdarzenia.json`, więc po zmianie animacji wystarczy wygenerować ten plik
na nowo i puścić `miks.py obrona gol`. Strzelec stoi po lewej (pan < 0), bramkarz po prawej (pan > 0).
"""
import json
import pathlib

import numpy as np

from kiedy import nazwa, odbicia, w

L, P = -0.38, 0.38  # strona strzelca i bramkarza
DANE = json.loads((pathlib.Path(__file__).resolve().parents[1] / "pojedynek_bramkarz" / "zdarzenia.json").read_text(encoding="utf-8"))


def znaki(t, pan):
    return [w(t + 0.1 * i, "wstawka_znak", -8 + i, cieplo=0.9, gora=0.8, tempo=0.96 + 0.07 * i, pan=pan) for i in range(4)]


def liczniki(od, do, zrywy):
    """Tykanie spadających liczb: przy każdym zrywie wyraźnie szybsze, z czasem coraz niższe."""
    lista, t, i = [], od, 0
    while t < do - 0.02:
        zryw = any(0 <= t - z < 0.38 for z in zrywy)
        lista.append(w(t, "br_liczby", -17 + (3 if zryw else 0), od=0.19, do=0.31, tempo=1.35 - 0.45 * (t - od) / (do - od), wyjscie=0.03,
                       pan=0.45 * (-1) ** i))
        t += 0.05 if zryw else 0.115
        i += 1
    return lista


def pojedynek(gol):
    Z = {e["id"]: e["t"] for e in DANE["GOL" if gol else "OBRONA"]}
    U1, KON, PEK = Z["kopniecie"], Z["uderzenie_w_lape"], Z["plansza_peka"]
    zrywy = [Z[f"zryw_{i}"] for i in (1, 2, 3)]
    lista = [
        # strzelec odpala umiejętność
        w(Z["kropla"], "tusz_kropla", -4, wyjscie=0.3, pan=-0.2),
        w(Z["nazwa_strzelca_start"] - 0.22, "wstawka_wjazd", -11, cieplo=0.5, gora=0.6, pan=L),
        nazwa(Z["nazwa_strzelca_start"] - 0.21, 5.22, 7.58, zwarcie=1.32, wytnij=(5.60, 5.80), pan=-0.22, bez_ciszy=True),
        w(Z["papier"] + 0.02, "tusz_papier", -14, dol=250, wejscie=0.3, wyjscie=0.5),
        w(U1 - 1.35, "tusz_wstegi", -8, od=0.35, cieplo=0.3, wejscie=0.2, wyjscie=0.3, pan=-0.2),
        # chwilę później bramkarz odpala swoją
        w(Z["klasniecie"], "br_klasniecie", 0, cieplo=1.0, gora=1.6, pan=P, nad=True),
        w(Z["klasniecie"] + 0.02, "wstawka_wjazd", -12, tempo=0.92, cieplo=0.5, gora=0.6, pan=P),
        # LUCKY tuż przed kopnięciem, FORTRESS tuż po nim: kopnięcie wpada w przerwę i nie zagłusza słów
        nazwa(U1 - 0.57, 5.82, 6.60, zwarcie=1.4, db=4, plik="glos_bramkarza_b", pan=0.22, bez_ciszy=True),
        nazwa(U1 + 0.17, 7.00, 7.95, zwarcie=1.1, db=4, plik="glos_bramkarza_b", pan=0.22, bez_ciszy=True),
        w(Z["monety_kraza"] + 0.05, "br_monety", -19, od=0.5, wejscie=0.1, wyjscie=0.5, pan=P, bez_ciszy=True),
        w(Z["posag"], "br_posag", -10, cieplo=1.0, gora=1.0, wejscie=0.05, wyjscie=0.4, pan=0.3, bez_ciszy=True),
        # strzał, smok, łapa
        w(U1, "kopniecie", -1, od=0.115, cieplo=1.0, gora=1.0, wejscie=0.004, pan=-0.2, nad=True),
        w(U1, "tusz_pedzel", -1, do=0.45, gora=0.4, nad=True),
        w(U1 + 0.06, "tusz_lot", -12, tempo=1.25, cieplo=0.4, pan=0.05),
        w(Z["kiwanie"] + 0.25, "br_dzwonek", -14, pan=P), w(Z["kiwanie"] + 0.85, "br_dzwonek", -14, tempo=1.06, pan=P),
        w(Z["smok_ozywa"] + 0.42, "tusz_ryk_c", 3, od=0.28, do=1.75, tempo=1.12, cieplo=0.2, gora=0.6, wejscie=0.03, wyjscie=0.45, pan=-0.05),
        w(Z["lapa_wyrasta"], "br_lapa", -2, cieplo=0.8, gora=0.3, pan=0.3),
        w(KON, "br_uderzenie", 2, cieplo=1.0, gora=1.2, wyjscie=0.5, pan=0.15),
        w(KON, "tusz_chlust", -6, cieplo=0.3, gora=0.3, dol=60, pan=0.2),
        w(KON + 0.1, "br_napor", -15, od=0.3, do=1.5, wejscie=0.2, wyjscie=0.2),
        # plansze
        w(Z["plansza_strzelca"], "wstawka_wjazd", -4, cieplo=0.7, gora=0.6, pan=L),
        w(Z["plansza_bramkarza"], "wstawka_wjazd", -4, tempo=0.9, cieplo=0.7, gora=0.6, pan=P),
        w(Z["zderzenie_plansz"], "br_zderzenie", 2, cieplo=1.0, gora=1.5),
        w(Z["zderzenie_plansz"], "wstawka_szklo", -11),
        w(Z["nazwa_strzelca"] + 0.02, "wstawka_nazwa", -9, pan=L), w(Z["nazwa_bramkarza"] + 0.02, "wstawka_nazwa", -9, tempo=0.9, pan=P),
        w(Z["smok_kontra_lapa"], "br_uderzenie", -3, do=0.9, tempo=1.2, cieplo=0.8, gora=1.0, wyjscie=0.4),
        w(Z["liczba_ataku"], "wstawka_znak", -1, tempo=0.85, cieplo=1.0, gora=0.8, pan=L), w(Z["liczba_obrony"], "wstawka_znak", -1, tempo=0.92, cieplo=1.0, gora=0.8, pan=P),
        # siłowanie: iskry, dudnienie i tykające liczby; każdy zryw należy do jednej strony
        w(Z["liczby_maleja"], "br_napor", -13, od=0.3, do=2.95, wejscie=0.25, wyjscie=0.15),
        w(Z["liczby_maleja"], "br_posag", -11, od=0.1, do=1.5, tempo=0.62, cieplo=0.9, wejscie=0.3, wyjscie=0.3)]
    lista += znaki(Z["znaki_strzelca"], L) + znaki(Z["znaki_bramkarza"], P) + liczniki(Z["liczby_maleja"], Z["zero"], zrywy)
    for i, t in enumerate(zrywy):
        smok = (i % 2 == 0) != gol if i < 2 else gol  # komu siła rośnie: przy obronie strzelec, bramkarz, bramkarz; przy golu odwrotnie
        db = (-4, -4, -1)[i]
        lista += [w(t, "tusz_lot", db - 3, tempo=1.35, cieplo=0.5, pan=L), w(t, "tusz_ryk_c", db - 1, od=0.28, do=0.95, tempo=1.1 - 0.05 * i, wyjscie=0.3, pan=L)] if smok else [
            w(t, "br_uderzenie", db, do=0.8, tempo=1.32 - 0.08 * i, cieplo=0.9, gora=1.4, wyjscie=0.35, pan=P)]
    lista += [w(PEK, "czas_napiecie", -4, do=0.38, tempo=0.95, koniec=True, wyjscie=0.01, pan=P if gol else L),
              w(PEK, "sonic_pekniecie", 1, cieplo=0.8, gora=0.5, pan=0.25 if gol else -0.25),
              w(PEK + 0.35, "sonic_odlamki", -13, pan=0.3 if gol else -0.3),
              w(Z["plansza_wraca"], "wstawka_wjazd", -11, tempo=0.8, gora=0.4, pan=L if gol else P)]
    if gol:
        G = Z["gol"]
        lista += [
            w(Z["pekniecia"] + 0.05, "br_pekniecia", -3, gora=0.4, pan=0.2),
            w(Z["lapa_peka"], "br_lapa_peka", 1, cieplo=0.9, gora=0.2, pan=0.25),
            w(Z["bramkarz_leci"] + 0.63, "br_upadek", -6, cieplo=0.6, pan=P),
            w(G, "tusz_chlust", 1, cieplo=0.3, gora=0.3, dol=60, pan=0.3), w(G, "siatka", -6, od=0.30, pan=0.35),
            w(G + 0.02, "tusz_ryk", -14, tempo=0.85, dol=70, cieplo=0.8, pan=0.25),
            w(Z["kolory"], "tusz_kolory", -13, wejscie=0.15, wyjscie=0.6),
            w(Z["odlamki_spadaja"], "br_deszcz", -12, od=0.4, do=1.9, tempo=0.9, wejscie=0.05, wyjscie=0.6, pan=0.2),
            w(Z["posag_znika"], "br_posag", -14, od=0.1, tempo=0.9, cieplo=0.9, wejscie=0.2, wyjscie=0.6, pan=0.3),
            w(Z["napis"], "wstawka_znak", 0, tempo=0.85, cieplo=1.0, gora=0.8, pan=-0.2), w(Z["napis"] + 0.03, "wstawka_nazwa", -6, pan=-0.2),
            w(Z["pieczec"], "tusz_pieczec", 1, cieplo=0.8, gora=0.4, pan=0.2),
            w(Z["strzepniecie"], "tusz_strzepniecie", -8, pan=L),
            w(Z["rekawica"], "br_upadek", -2, tempo=1.15, cieplo=1.0, gora=0.8, pan=P),
            w(Z["rekawica"] + 0.12, "br_zly", -6, od=0.10, do=1.20, tempo=1.35, dol=90, gora=1.2, wejscie=0.03, wyjscie=0.4, pan=P),
            w(Z["pieczec_schnie"], "tusz_wysycha", -17, dol=500, wejscie=0.1, wyjscie=0.4, pan=0.2),
            w(Z["pilka_tonie"] + 0.1, "br_tonie", -9, gora=0.6, pan=0.3),
            w(Z["pilka_wraca"], "br_tonie", -9, do=0.45, tempo=1.35, gora=0.8, pan=-0.2), w(Z["pilka_wraca"] + 0.02, "pop", -9, pan=-0.2),
            w(Z["pilka_wraca"] + 0.55, "odbicie", -12, cieplo=0.4, pan=-0.2)]
    else:
        lista += [
            w(Z["zgniecenie"], "br_zgniecenie", 3, cieplo=0.9, gora=0.5, pan=0.2), w(Z["zgniecenie"], "br_uderzenie", -4, tempo=0.8, do=1.0, cieplo=1.0, gora=0.8, wyjscie=0.5, pan=0.2),
            w(Z["zgniecenie"] + 0.02, "tusz_chlust", -5, cieplo=0.3, gora=0.3, dol=60, pan=0.1),
            w(Z["kolory"] + 0.1, "tusz_kolory", -13, wejscie=0.15, wyjscie=0.6),
            w(Z["lapa_znika"], "br_lapa", -13, do=0.4, wspak=True, cieplo=0.6, wejscie=0.05, wyjscie=0.1, pan=0.3),
            w(Z["wybicie"], "wstawka_nazwa", -12, do=0.35, tempo=0.8, wyjscie=0.1, pan=P),
            w(Z["zlapana"], "br_zlapana", 3, cieplo=1.0, gora=0.6, pan=0.3), w(Z["zlapana"] + 0.02, "wstawka_oczy", -8, od=0.17, pan=0.3),
            w(Z["deszcz_monet"] + 0.90, "br_deszcz", -11, od=0.4, wejscie=0.1, wyjscie=0.8, pan=0.2),
            w(Z["napis"], "wstawka_znak", 0, tempo=0.92, cieplo=1.0, gora=0.8, pan=-0.2), w(Z["napis"] + 0.03, "wstawka_nazwa", -6, tempo=1.1, pan=-0.2),
            w(Z["ladowanie"], "br_upadek", -6, cieplo=0.6, pan=P),
            w(Z["radosc"], "miau_b", -4, od=0.55, do=1.62, tempo=0.84, dol=200, gora=0.3, wejscie=0.01, wyjscie=0.15, pan=P),
            w(Z["radosc"] + 0.44, "krok", -10, tempo=0.8, pan=P),
            w(Z["posag_znika"], "br_posag", -14, od=0.1, tempo=0.9, cieplo=0.9, wejscie=0.3, wyjscie=0.7, pan=0.3),
            w(Z["posag_znika"] + 0.1, "br_dzwonek", -17, tempo=0.95, pan=0.3),
            w(Z["wyrzut"], "wstawka_nazwa", -16, do=0.35, tempo=0.9, wyjscie=0.15, pan=0.25),
            w(Z["pilka_wraca"], "odbicie", -9, cieplo=0.4, pan=-0.15), w(Z["pilka_wraca"] + 0.38, "odbicie", -14, tempo=1.08, cieplo=0.4, pan=-0.2)]
    return lista


# strzał: (długość pętli, zdarzenia, wielkie uderzenia)
_z = {k: {e["id"]: e["t"] for e in DANE[k]} for k in ("OBRONA", "GOL")}
STRZALY = {
    "obrona": (DANE["dlugosc"], pojedynek(False), [_z["OBRONA"][k] for k in ("kopniecie", "uderzenie_w_lape", "zderzenie_plansz", "plansza_peka", "zgniecenie")]),
    "gol": (DANE["dlugosc"], pojedynek(True), [_z["GOL"][k] for k in ("kopniecie", "uderzenie_w_lape", "zderzenie_plansz", "plansza_peka", "lapa_peka")])}
