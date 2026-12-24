# -*- coding: utf-8 -*-
"""Kiedy co gra w drugim pojedynku: Nine Lives kontra Tidal Claw (dwa zakończenia: fala_obrona i fala_gol).

Chwile zdarzeń czytam z `swiat/pojedynek_fala/zdarzenia.json`, więc po zmianie animacji wystarczy wygenerować ten plik
na nowo i puścić `miks.py fala_obrona fala_gol`. Strzelec (ogień) po lewej, bramkarz (woda) po prawej.
"""
import json
import pathlib

from kiedy import miau, nazwa, w
from kiedy_pojedynek import L, P, liczniki, znaki

DANE = json.loads((pathlib.Path(__file__).resolve().parents[1] / "pojedynek_fala" / "zdarzenia.json").read_text(encoding="utf-8"))


def ryk(t, db, **o):
    """Ryk ognistej łapy (strona strzelca)."""
    o = {"od": 0.42, "do": 1.55, "wejscie": 0.03, "wyjscie": 0.35, "pan": 0.1, **o}
    return w(t, "lapa_ryk_c", db, **o)


def plusk(t, db, **o):
    """Uderzenie wody (strona bramkarza); woda z generatora jest cienka, więc dostaje dół z uderzenia w złotą łapę."""
    pan, tempo = o.pop("pan", P), o.pop("tempo", 1.0)
    return [w(t, "fala_uderzenie", db, cieplo=0.8, gora=0.8, pan=pan, tempo=tempo, **o),
            w(t, "br_uderzenie", db - 5, do=0.8, tempo=0.85 * tempo, cieplo=1.0, gora=0.3, wyjscie=0.4, pan=pan)]


KOCIE = ((0.62, 1.60), (2.72, 3.62), (4.25, 5.35))  # trzy miauknięcia w nagraniu mokrych kociąt


def kocie(t, i, db, do=1.0, **o):
    """Jedno z trzech miauknięć małych duchów; `do` to część długości, którą zostawiam."""
    a, b = KOCIE[i]
    return w(t, "fala_duchy", db, **{"od": a, "do": a + (b - a) * do, "dol": 400, "wejscie": 0.02, "wyjscie": 0.12, "pan": -0.1, **o})


def pojedynek(gol):
    Z = {e["id"]: e["t"] for e in DANE["GOL" if gol else "OBRONA"]}
    U1, KON, PEK = Z["kopniecie"], Z["uderzenie_w_lape"], Z["plansza_peka"]
    zrywy = [Z[f"zryw_{i}"] for i in (1, 2, 3)]
    lista = [
        # strzelec: dziewięć żyć krąży i po kolei wpada w piłkę
        w(Z["duchy_kraza"] + 0.30, "lapa_ogniki", -13, gora=2.0, cieplo=0.4, dol=70, wejscie=0.4, wyjscie=0.8, pan=-0.2),
        w(Z["nazwa_strzelca_start"] - 0.22, "wstawka_wjazd", -11, cieplo=0.5, gora=0.6, pan=L),
        nazwa(Z["nazwa_strzelca_start"] - 0.10, 3.68, 4.87, pan=-0.22, bez_ciszy=True),
        # bramkarz: rękawice, księżyc, woda się podnosi
        w(Z["klasniecie"], "br_klasniecie", -2, tempo=0.9, cieplo=1.0, gora=0.8, pan=P, nad=True),
        w(Z["klasniecie"] + 0.02, "wstawka_wjazd", -12, tempo=0.92, cieplo=0.5, gora=0.6, pan=P),
        w(Z["ksiezyc"], "fala_ksiezyc", -9, cieplo=1.0, gora=1.0, wejscie=0.1, wyjscie=0.5, pan=P, bez_ciszy=True),
        # TIDAL tuż przed kopnięciem, CLAW tuż po nim: kopnięcie wpada w przerwę i nie zagłusza słów
        nazwa(U1 - 0.60, 5.68, 6.26, db=4, plik="glos_fala", pan=0.22, bez_ciszy=True),
        nazwa(U1 + 0.17, 6.90, 7.46, db=4, plik="glos_fala", pan=0.22, bez_ciszy=True),
        w(Z["fala_rosnie"], "fala_rosnie_b", -5, tempo=0.85, cieplo=0.8, gora=0.6, wejscie=0.15, wyjscie=0.5, pan=0.3, bez_ciszy=True),
        w(Z["fala_rosnie"], "br_posag", -13, od=0.1, tempo=0.8, cieplo=0.8, wejscie=0.2, wyjscie=0.5, pan=0.3, bez_ciszy=True),
        # strzał, kometa, uderzenie w falę
        w(U1, "kopniecie", -1, od=0.115, cieplo=1.0, gora=1.0, wejscie=0.004, pan=-0.2, nad=True),
        w(U1, "lapa_wybuch", -2, cieplo=0.9, gora=1.2, pan=-0.2, nad=True),
        w(U1 + 0.12, "lapa_kometa", -8, tempo=0.9, cieplo=0.5, pan=0.05),
        kocie(Z["uszy_w_dol"], 0, -7, tempo=1.35, do=0.45, pan=0.0),
        w(Z["fala_uderza"], "fala_rosnie_b", -6, od=0.9, do=1.7, tempo=1.1, cieplo=0.8, wejscie=0.05, wyjscie=0.2, pan=0.3),
        ryk(KON - 0.40, -4)] + plusk(KON, 2, pan=0.15) + [
        w(KON, "lapa_wybuch", -5, tempo=0.85, cieplo=0.9, gora=1.0, pan=0.05),
        w(KON + 0.1, "fala_napor", -13, od=0.3, do=1.6, cieplo=0.6, wejscie=0.2, wyjscie=0.2),
        # plansze
        w(Z["plansza_strzelca"], "wstawka_wjazd", -4, cieplo=0.7, gora=0.6, pan=L),
        w(Z["plansza_bramkarza"], "wstawka_wjazd", -4, tempo=0.9, cieplo=0.7, gora=0.6, pan=P),
        w(Z["zderzenie_plansz"], "br_zderzenie", 2, cieplo=1.0, gora=1.5),
        w(Z["zderzenie_plansz"], "wstawka_szklo", -11),
        w(Z["nazwa_strzelca"] + 0.02, "wstawka_nazwa", -9, pan=L), w(Z["nazwa_bramkarza"] + 0.02, "wstawka_nazwa", -9, tempo=0.9, pan=P)] + plusk(
        Z["ogien_kontra_woda"], -3, do=0.9, tempo=1.2, wyjscie=0.4, pan=0.1) + [
        w(Z["liczba_ataku"], "wstawka_znak", -1, tempo=0.85, cieplo=1.0, gora=0.8, pan=L), w(Z["liczba_obrony"], "wstawka_znak", -1, tempo=0.92, cieplo=1.0, gora=0.8, pan=P),
        # siłowanie: ogień, para i tykające liczby
        w(Z["liczby_maleja"], "fala_napor", -13, do=2.95, cieplo=0.8, wejscie=0.25, wyjscie=0.15),
        w(Z["liczby_maleja"], "br_posag", -14, od=0.1, do=1.5, tempo=0.62, cieplo=0.9, wejscie=0.3, wyjscie=0.3)]
    # dziewięć żyć wpada w piłkę, każde trochę wyżej i głośniej
    lista += [w(Z["duchy_wpadaja"] + 0.86 + 0.08 * (i - 1), "lapa_wpada", -15 + 0.7 * i, tempo=0.85 + 0.075 * i, gora=1.2, cieplo=0.5, pan=-0.2 + 0.15 * (-1) ** i) for i in range(1, 10)]
    lista += znaki(Z["znaki_strzelca"], L) + znaki(Z["znaki_bramkarza"], P) + liczniki(Z["liczby_maleja"], Z["zero"], zrywy)
    for i, t in enumerate(zrywy):
        ogien = (i % 2 == 0) != gol if i < 2 else gol  # komu siła rośnie: przy obronie strzelec, bramkarz, bramkarz; przy golu odwrotnie
        db = (-4, -4, -1)[i]
        lista += [w(t, "lapa_wybuch", db - 1, tempo=1.1 - 0.05 * i, cieplo=0.9, gora=1.0, pan=L), ryk(t, db - 1, do=1.15, tempo=1.1 - 0.05 * i, pan=L)] if ogien else plusk(
            t, db, do=0.8, tempo=1.32 - 0.08 * i, wyjscie=0.35)
    lista += [w(PEK, "czas_napiecie", -4, do=0.38, tempo=0.95, koniec=True, wyjscie=0.01, pan=P if gol else L),
              w(PEK, "sonic_pekniecie", 1, cieplo=0.8, gora=0.5, pan=0.25 if gol else -0.25),
              w(PEK + 0.35, "sonic_odlamki", -13, pan=0.3 if gol else -0.3),
              w(Z["plansza_wraca"], "wstawka_wjazd", -11, tempo=0.8, gora=0.4, pan=L if gol else P)]
    return lista + (koniec_gol(Z) if gol else koniec_obrona(Z))


def zycia_wracaja(t, trwa, db=-16):
    return [w(t + trwa * i / 9, "lapa_wpada", db, tempo=0.95 + 0.06 * i, gora=1.2, pan=0.1 - 0.05 * i) for i in range(9)]


def koniec_obrona(Z):
    Z_G, M = Z["zgniecenie"], Z["duchy_mokre"]
    return plusk(Z_G, 2, tempo=0.8, pan=0.2) + [
        w(Z_G, "fala_gasi", 0, cieplo=0.8, gora=0.6, wyjscie=0.4, pan=0.15),
        w(Z["fala_opada"], "fala_rosnie_b", -6, od=0.7, tempo=0.9, cieplo=0.6, wejscie=0.05, wyjscie=0.6, pan=0.25),
        # mokre duchy marudzą, każdy z innego miejsca
        kocie(M + 0.95, 1, -6, tempo=1.12, pan=0.05), kocie(M + 1.75, 0, -8, tempo=1.25, pan=-0.15), kocie(M + 2.55, 2, -9, tempo=1.18, pan=-0.3),
        w(Z["deszcz_kropel"] + 0.5, "fala_deszcz_b", -8, od=0.7, cieplo=0.4, wejscie=0.1, wyjscie=0.6, pan=0.2),
        w(Z["wybicie"], "wstawka_nazwa", -12, do=0.35, tempo=0.8, wyjscie=0.1, pan=P),
        w(Z["zlapana"], "br_zlapana", 3, cieplo=1.0, gora=0.6, pan=0.3), w(Z["zlapana"] + 0.02, "wstawka_oczy", -8, od=0.17, pan=0.3),
        w(Z["napis"], "wstawka_znak", 0, tempo=0.92, cieplo=1.0, gora=0.8, pan=-0.2), w(Z["napis"] + 0.03, "wstawka_nazwa", -6, tempo=1.1, pan=-0.2),
        w(Z["ladowanie"], "fala_wiadro", -6, cieplo=0.6, pan=P),
        w(Z["radosc"], "miau_b", -4, od=0.55, do=1.62, tempo=0.84, dol=200, gora=0.3, wejscie=0.01, wyjscie=0.15, pan=P),
        w(Z["radosc"] + 0.44, "krok", -10, tempo=0.8, pan=P),
        w(Z["ksiezyc_wraca"], "fala_ksiezyc", -15, wspak=True, cieplo=0.8, wejscie=0.2, wyjscie=0.4, pan=0.2),
        w(Z["wyrzut"], "wstawka_nazwa", -16, do=0.35, tempo=0.9, wyjscie=0.15, pan=0.25),
        w(Z["duchy_zapalaja"], "lapa_wybuch", -15, tempo=1.35, gora=1.0, wejscie=0.05, wyjscie=0.4, pan=-0.3),
        w(Z["pilka_wraca"], "odbicie", -9, cieplo=0.4, pan=-0.15), w(Z["pilka_wraca"] + 0.38, "odbicie", -14, tempo=1.08, cieplo=0.4, pan=-0.2)] + zycia_wracaja(
        Z["duchy_zapalaja"], 0.7)


def koniec_gol(Z):
    G, K, W = Z["gol"], Z["fala_peka"], Z["wiadro"]
    return [
        w(Z["fala_wrze"] + 0.02, "fala_wrze_b", -3, do=0.55, tempo=0.85, cieplo=0.8, gora=0.6, wejscie=0.05, wyjscie=0.05, pan=0.25),
        w(K, "fala_peka", 2, cieplo=0.9, gora=0.6, pan=0.25), w(K, "br_uderzenie", -3, do=0.9, tempo=0.8, cieplo=1.0, gora=0.4, wyjscie=0.4, pan=0.2),
        ryk(K - 0.10, -1, do=1.25, pan=0.2),
        w(Z["bramkarz_leci"] + 0.63, "fala_wiadro", -9, tempo=0.9, cieplo=0.6, pan=P),
        w(G, "lapa_uderzenie", 1, od=0.09, cieplo=1.0, gora=1.0, pan=0.3), w(G, "siatka", -6, od=0.30, pan=0.35),
        w(G + 0.06, "lapa_wybuch", -6, tempo=0.8, cieplo=0.9, gora=1.2, pan=0.3),
        w(Z["krople_spadaja"] + 0.25, "fala_deszcz_b", -8, od=0.7, cieplo=0.4, wejscie=0.05, wyjscie=0.6, pan=0.2),
        w(Z["napis"], "wstawka_znak", 0, tempo=0.85, cieplo=1.0, gora=0.8, pan=-0.2), w(Z["napis"] + 0.03, "wstawka_nazwa", -6, pan=-0.2),
        w(Z["odcisk"], "lapa_odcisk", -10, wejscie=0.05, wyjscie=0.4, pan=0.25),
        # żart: ostatnia porcja wody, cisza z kapaniem i kot otrząsa się z wody
        w(W - 0.42, "wstawka_nazwa", -15, do=0.4, tempo=0.75, wyjscie=0.05, pan=P),
        w(W, "fala_wiadro", 2, cieplo=0.9, gora=0.6, pan=P),
        w(Z["kapie"] + 0.12, "fala_deszcz_b", -11, od=2.05, pan=P),
        w(Z["otrzasa_sie"], "fala_otrzasa_b", -2, cieplo=0.5, gora=0.8, wyjscie=0.2, pan=P),
        w(Z["otrzasa_sie"] + 0.95, "br_zly", -9, od=0.10, do=0.9, tempo=1.4, dol=90, gora=1.2, wejscie=0.03, wyjscie=0.3, pan=P),
        miau(Z["piesc"], -6),
        w(Z["mala_fala"], "fala_rosnie_b", -13, od=0.3, tempo=1.25, wejscie=0.15, wyjscie=0.4, pan=0.05),
        w(Z["odcisk_gasnie"], "lapa_kometa", -18, tempo=0.8, wejscie=0.1, wyjscie=0.5, pan=0.25),
        w(Z["pilka_wraca"], "pop", -9, pan=-0.2), w(Z["pilka_wraca"] + 0.02, "odbicie", -10, cieplo=0.4, pan=-0.15),
        w(Z["pilka_wraca"] + 0.40, "odbicie", -14, tempo=1.08, cieplo=0.4, pan=-0.2)] + zycia_wracaja(Z["duchy_wracaja"] + 0.2, 1.4)


# strzał: (długość pętli, zdarzenia, wielkie uderzenia)
_z = {k: {e["id"]: e["t"] for e in DANE[k]} for k in ("OBRONA", "GOL")}
STRZALY = {
    "fala_obrona": (DANE["dlugosc"], pojedynek(False), [_z["OBRONA"][k] for k in ("kopniecie", "uderzenie_w_lape", "zderzenie_plansz", "plansza_peka", "zgniecenie")]),
    "fala_gol": (DANE["dlugosc"], pojedynek(True), [_z["GOL"][k] for k in ("kopniecie", "uderzenie_w_lape", "zderzenie_plansz", "plansza_peka", "fala_peka")])}
