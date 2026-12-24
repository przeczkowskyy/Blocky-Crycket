# -*- coding: utf-8 -*-
"""Kiedy co gra w trzecim pojedynku: Galaxy Yarn kontra Cardboard Titan (dwa zakończenia: klebek_obrona i klebek_gol).

Chwile zdarzeń czytam z `swiat/pojedynek_klebek/zdarzenia.json`, więc po zmianie animacji wystarczy wygenerować ten plik
na nowo i puścić `miks.py klebek_obrona klebek_gol`. Strzelec (włóczka) po lewej, bramkarz (karton) po prawej.
"""
import json
import pathlib

from kiedy import miau, nazwa, w
from kiedy_pojedynek import L, P, liczniki, znaki

DANE = json.loads((pathlib.Path(__file__).resolve().parents[1] / "pojedynek_klebek" / "zdarzenia.json").read_text(encoding="utf-8"))


def lup(t, db, **o):
    """Wielkie pudło uderza: karton z góry, dół z uderzenia w złotą łapę."""
    pan, tempo, dol = o.pop("pan", P), o.pop("tempo", 1.0), o.pop("spod", -6)
    return [w(t, "karton_uderzenie", db, cieplo=0.8, gora=0.8, pan=pan, tempo=tempo, **o),
            w(t, "br_uderzenie", db + dol, do=0.8, tempo=0.8 * tempo, cieplo=1.0, gora=0.3, wyjscie=0.4, pan=pan)]


def szarpniecie(t, db, **o):
    """Nitki szarpią: świst warkocza i krótkie skrzypnięcie napiętej liny (strona strzelca)."""
    pan, tempo = o.pop("pan", L), o.pop("tempo", 1.0)
    return [w(t, "nitka_lapie", db, tempo=tempo, cieplo=0.9, gora=1.2, pan=pan),
            w(t, "nitka_zacisk_b", db - 5, od=0.75, do=1.55, tempo=1.25 * tempo, gora=0.6, wejscie=0.02, wyjscie=0.25, pan=pan),
            w(t, "nitka_swieci", db - 9, od=0.40, do=1.2, tempo=tempo, wyjscie=0.4, pan=pan)]


def pudla(czasy, db, pan=P, tempo=1.0):
    """Kolejne pudła siadają na miejsce, każde trochę niżej i głośniej."""
    n = max(1, len(czasy) - 1)
    return [w(t, "karton_pudlo", db + 4 * i / n, do=0.75, tempo=tempo * (1.45 - 0.45 * i / n), cieplo=0.6, gora=0.5, pan=pan + 0.12 * (-1) ** i)
            for i, t in enumerate(czasy)]


def pojedynek(gol):
    Z = {e["id"]: e["t"] for e in DANE["GOL" if gol else "OBRONA"]}
    U1, KON, PEK = Z["kopniecie"], Z["uderzenie_w_lape"], Z["plansza_peka"]
    zrywy = [Z[f"zryw_{i}"] for i in (1, 2, 3)]
    lista = [
        # strzelec: nitka z szalika świeci i owija piłkę
        w(0.18, "krok", -13, pan=-0.3), w(0.40, "krok", -12, tempo=1.05, pan=-0.3),
        w(Z["nitka"], "nitka_swieci", -9, od=0.40, do=1.5, tempo=0.9, wyjscie=0.6, pan=-0.2, bez_ciszy=True),
        w(Z["pociagniecie_1"], "wstawka_nazwa", -13, do=0.30, tempo=1.25, wyjscie=0.1, pan=-0.25),
        w(Z["pociagniecie_2"], "wstawka_nazwa", -11, do=0.35, tempo=1.05, wyjscie=0.1, pan=-0.25),
        w(Z["strzepniecie"], "nitka_lapie", -9, tempo=1.35, cieplo=0.4, gora=1.2, pan=-0.2),
        w(Z["strzepniecie"] + 0.10, "nitka_swieci", -11, tempo=1.1, wyjscie=0.5, pan=-0.15),
        w(Z["nazwa_strzelca_start"] - 0.22, "wstawka_wjazd", -11, cieplo=0.5, gora=0.6, pan=L),
        # GALAXY YARN, a zaraz po nim, już przed kopnięciem, CARDBOARD
        nazwa(Z["nazwa_strzelca_start"] - 0.30, 0.48, 2.20, zwarcie=1.18, db=4, plik="glos_strzelca_wloczka", pan=-0.22, bez_ciszy=True),
        w(Z["klebek"], "nitka_nawija_b", -12, slizg=(0.35, 0.80), koniec=True, wejscie=0.3, wyjscie=0.06, pan=-0.25),
        w(Z["nawija"] + 0.25, "tusz_wstegi", -11, tempo=1.1, wejscie=0.2, wyjscie=0.3, pan=-0.15),
        w(Z["klebek"], "wstawka_oczy", -10, od=0.17, tempo=0.9, pan=-0.2),
        # bramkarz: klaśnięcie, arkusze lecą i składają się w tytana
        w(Z["klasniecie"], "br_klasniecie", -2, tempo=0.95, cieplo=1.0, gora=0.8, pan=P, nad=True),
        w(Z["klasniecie"] + 0.02, "wstawka_wjazd", -12, tempo=0.92, cieplo=0.5, gora=0.6, pan=P),
        nazwa(U1 - 0.70, 7.82, 8.62, zwarcie=1.18, db=4, plik="glos_karton", pan=0.22, bez_ciszy=True),
        nazwa(U1 + 0.17, 11.00, 11.46, db=4, plik="glos_karton", pan=0.22, bez_ciszy=True),
        w(Z["karton_leci"] + 0.25, "tusz_papier", -13, dol=250, wejscie=0.2, wyjscie=0.4, pan=0.3),
        w(Z["karton_leci"] + 0.85, "karton_napor", -12, od=0.55, do=1.35, tempo=1.2, wejscie=0.05, wyjscie=0.2, pan=0.3)] + pudla(
        [Z["biodra"], Z["tulow"]], -8, tempo=0.62) + pudla([Z[k] for k in ("bark_1", "bark_2", "ramie_1", "ramie_2", "przedramie_1", "przedramie_2", "dlon_1", "dlon_2")], -12) + [
        w(Z[k] + 0.05 * i, "karton_pudlo", -17, do=0.6, tempo=2.1 + 0.12 * i, pan=0.3 - 0.1 * (-1) ** i) for i, k in enumerate(("dlon_1",) * 3 + ("dlon_2",) * 4, 1)] + [
        w(Z[k], "karton_tasma", db, tempo=v, pan=0.35) for k, db, v in (("tasma_1", -10, 1.0), ("tasma_2", -12, 1.12), ("tasma_3", -10, 0.95))] + lup(
        Z["glowa"], -4, spod=-12, tempo=1.1, pan=0.3) + pudla([Z["ucho_1"], Z["ucho_2"]], -14, tempo=1.6) + [
        w(Z["oczy"], "wstawka_oczy", -7, od=0.17, tempo=0.85, pan=0.3), w(Z["oczy"] + 0.02, "br_posag", -14, od=0.1, do=1.1, tempo=0.75, cieplo=0.8, wejscie=0.05, wyjscie=0.3, pan=0.3),
        # strzał, warkocze, uderzenie między łapy
        w(U1, "kopniecie", -1, od=0.115, cieplo=1.0, gora=1.0, wejscie=0.004, pan=-0.2, nad=True),
        w(U1, "nitka_lapie", -4, tempo=1.1, cieplo=0.8, gora=1.0, pan=-0.2, nad=True),
        w(U1 + 0.75, "nitka_lot", -7, tempo=0.9, cieplo=0.6, gora=0.6, pan=0.05),
        w(Z["tytan_rusza"] + 0.30, "wstawka_wjazd", -12, do=0.5, tempo=0.75, wyjscie=0.1, pan=0.25), w(Z["tytan_rusza"] + 0.05, "karton_napor", -10, od=0.55, do=1.35, cieplo=0.5, wejscie=0.05, wyjscie=0.1, pan=0.3)] + lup(KON, 2, pan=0.15) + szarpniecie(
        KON + 0.03, -3, tempo=0.95, pan=0.0) + [
        w(Z["zwoje"] + 0.14, "wstawka_nazwa", -12, do=0.3, tempo=1.35, wyjscie=0.1, pan=-0.05), w(Z["zwoje"] + 0.40, "wstawka_nazwa", -11, do=0.3, tempo=1.5, wyjscie=0.1, pan=0.2),
        w(KON + 0.1, "nitka_zacisk_b", -12, od=0.2, do=1.3, wejscie=0.2, wyjscie=0.2),
        # plansze
        w(Z["plansza_strzelca"], "wstawka_wjazd", -4, cieplo=0.7, gora=0.6, pan=L),
        w(Z["plansza_bramkarza"], "wstawka_wjazd", -4, tempo=0.9, cieplo=0.7, gora=0.6, pan=P),
        w(Z["zderzenie_plansz"], "br_zderzenie", 2, cieplo=1.0, gora=1.5),
        w(Z["zderzenie_plansz"], "wstawka_szklo", -11),
        w(Z["nazwa_strzelca"] + 0.02, "wstawka_nazwa", -9, pan=L), w(Z["nazwa_bramkarza"] + 0.02, "wstawka_nazwa", -9, tempo=0.9, pan=P)] + lup(
        Z["wloczka_kontra_karton"], -3, tempo=1.15, pan=0.15) + szarpniecie(Z["wloczka_kontra_karton"], -7, pan=-0.15) + [
        w(Z["liczba_ataku"], "wstawka_znak", -1, tempo=0.85, cieplo=1.0, gora=0.8, pan=L), w(Z["liczba_obrony"], "wstawka_znak", -1, tempo=0.92, cieplo=1.0, gora=0.8, pan=P),
        # siłowanie: napięta lina, trzeszcząca tektura i tykające liczby
        w(Z["liczby_maleja"], "nitka_zacisk_b", -13, slizg=(0.55, 0.85), cieplo=0.5, wejscie=0.3, wyjscie=0.2, pan=-0.2),
        w(Z["liczby_maleja"] + 0.95, "karton_napor", -13, cieplo=0.5, wejscie=0.2, wyjscie=0.2, pan=0.25),
        w(Z["liczby_maleja"], "br_posag", -15, od=0.1, do=1.5, tempo=0.62, cieplo=0.9, wejscie=0.3, wyjscie=0.3)]
    lista += znaki(Z["znaki_strzelca"], L) + znaki(Z["znaki_bramkarza"], P) + liczniki(Z["liczby_maleja"], Z["zero"], zrywy)
    for i, t in enumerate(zrywy):
        wloczka = (i % 2 == 0) != gol if i < 2 else gol  # komu siła rośnie: przy obronie strzelec, bramkarz, bramkarz; przy golu odwrotnie
        db = (-4, -4, -1)[i]
        lista += szarpniecie(t, db, tempo=1.1 - 0.05 * i) if wloczka else lup(t, db, tempo=1.3 - 0.08 * i)
    lista += [w(PEK, "czas_napiecie", -4, do=0.38, tempo=0.95, koniec=True, wyjscie=0.01, pan=P if gol else L),
              w(PEK, "sonic_pekniecie", 1, cieplo=0.8, gora=0.5, pan=0.25 if gol else -0.25),
              w(PEK + 0.35, "sonic_odlamki", -13, pan=0.3 if gol else -0.3),
              w(Z["plansza_wraca"], "wstawka_wjazd", -11, tempo=0.8, gora=0.4, pan=L if gol else P)]
    return lista + (koniec_gol(Z) if gol else koniec_obrona(Z))


def koniec_obrona(Z):
    A, B, C = Z["zamkniecie"], Z["pudlo_uderza"], Z["wieko"]
    return pudla([A + 0.02, A + 0.09, A + 0.16, A + 0.22], -7, pan=0.2, tempo=1.1) + lup(B, 2, spod=-4, tempo=0.85, pan=0.2) + [
        w(C, "karton_pudlo", 1, tempo=1.0, cieplo=0.8, gora=0.8, pan=0.25),
        w(Z["wyskok_pilki"] + 0.02, "pop", -5, tempo=0.8, pan=0.25), w(Z["bramkarz_siada"], "karton_pudlo", -7, tempo=1.3, cieplo=0.5, pan=0.3),
        w(Z["tasma_na_wieku"] + 0.06, "karton_tasma", -8, pan=0.25), w(Z["tasma_na_wieku"] + 0.18, "karton_tasma", -10, tempo=1.15, pan=0.3),
        w(Z["zlapana"], "br_zlapana", 3, cieplo=1.0, gora=0.6, pan=0.3), w(Z["zlapana"] + 0.02, "wstawka_oczy", -8, od=0.17, pan=0.3),
        w(Z["napis"], "wstawka_znak", 0, tempo=0.92, cieplo=1.0, gora=0.8, pan=-0.2), w(Z["napis"] + 0.03, "wstawka_nazwa", -6, tempo=1.1, pan=-0.2),
        w(Z["radosc"] - 0.03, "miau_b", -4, od=0.55, do=1.62, tempo=0.84, dol=200, gora=0.3, wejscie=0.01, wyjscie=0.15, pan=P),
        w(Z["odskok_strzelca"] + 0.52, "krok", -10, tempo=0.95, pan=L),
        w(Z["wyrzut"], "wstawka_nazwa", -14, do=0.35, tempo=0.9, wyjscie=0.15, pan=0.25),
        w(Z["rozklad"], "karton_pudlo", -8, tempo=1.1, cieplo=0.4, pan=0.2),
        w(Z["rozklad"] + 0.15, "karton_napor", -9, od=0.55, do=1.45, wejscie=0.05, wyjscie=0.3, pan=0.25),
        w(Z["sciany_klapia"], "karton_uderzenie", -5, tempo=1.25, cieplo=0.6, gora=0.8, pan=0.2), w(Z["ladowanie"], "krok", -8, tempo=0.8, pan=P),
        w(Z["arkusze_odlatuja"] + 0.15, "tusz_papier", -13, dol=250, wspak=True, wejscie=0.1, wyjscie=0.4, pan=0.3),
        w(Z["pilka_wraca"], "odbicie", -9, cieplo=0.4, pan=-0.15), w(Z["pilka_wraca"] + 0.38, "odbicie", -14, tempo=1.08, cieplo=0.4, pan=-0.2)]


def koniec_gol(Z):
    A, K, G, H, S = Z["nitki_obiegaja"], Z["rozpad"], Z["gol"], Z["pudlo_na_glowe"], Z["lasso"]
    return [
        w(K, "nitka_zacisk_b", -2, od=0.8, do=1.9, slizg=(1.1, 2.0), koniec=True, cieplo=0.5, gora=0.5, wejscie=0.08, wyjscie=0.01, pan=0.15)] + szarpniecie(A + 0.12, -6, pan=0.05) + lup(
        K, 2, tempo=0.85, pan=0.2) + [
        w(K, "karton_rozpad", 0, cieplo=0.8, gora=0.6, wyjscie=0.5, pan=0.25), w(K, "nitka_lapie", -3, tempo=0.9, cieplo=0.8, gora=1.0, pan=0.1),
        w(G, "siatka", -3, od=0.30, pan=0.35), w(G, "lapa_uderzenie", -1, od=0.09, cieplo=1.0, gora=0.8, pan=0.3), w(G + 0.02, "nitka_swieci", -6, od=0.35, tempo=0.9, wyjscie=0.5, pan=0.3),
        w(Z["napis"], "wstawka_znak", 0, tempo=0.85, cieplo=1.0, gora=0.8, pan=-0.2), w(Z["napis"] + 0.03, "wstawka_nazwa", -6, pan=-0.2),
        # deszcz pudeł, sznur i żart: ostatnie pudło na głowę
        w(Z["bramkarz_siada"], "krok", -7, tempo=0.7, pan=P), w(Z["sznur_na_bramkarzu"] + 0.10, "nitka_zacisk_b", -12, od=0.75, do=1.2, tempo=1.5, wejscie=0.01, wyjscie=0.1, pan=P),
        w(Z["pudla_spadaja"], "karton_uderzenie", -4, tempo=1.1, cieplo=0.7, gora=0.6, pan=0.1), w(Z["pudla_spadaja"] + 0.25, "karton_uderzenie", -5, tempo=1.2, cieplo=0.7, gora=0.6, pan=0.35),
        w(Z["pudla_spadaja"] + 0.42, "karton_uderzenie", -5, tempo=1.05, cieplo=0.7, gora=0.6, pan=0.2)] + pudla(
        [Z["pudla_spadaja"] + x for x in (0.10, 0.17, 0.33, 0.50, 0.60)], -9, tempo=1.2) + pudla([Z["pudla_spadaja"] + x for x in (0.74, 0.90, 1.22)], -16, tempo=1.7) + [
        w(H - 0.30, "wstawka_nazwa", -15, do=0.35, tempo=0.75, wyjscie=0.05, pan=P),
        w(H, "karton_glowa", 3, cieplo=0.9, gora=0.6, pan=P), w(H + 0.02, "karton_uderzenie", -8, tempo=1.3, cieplo=0.4, pan=P),
        w(H + 0.42, "br_dzwonek", -14, tempo=0.8, pan=P),
        w(Z["wyglada"] + 0.05, "karton_napor", -13, od=0.90, do=1.25, tempo=1.4, pan=P), w(Z["zrzuca_pudlo"], "karton_pudlo", -6, tempo=1.25, cieplo=0.5, pan=P), w(14.80, "karton_glowa", -8, tempo=1.1, cieplo=0.4, pan=0.45),
        w(Z["pudla_odlatuja"] + 0.30, "tusz_papier", -15, dol=250, wspak=True, wejscie=0.1, wyjscie=0.4, pan=0.3), w(Z["otrzasa_sie"] + 0.02, "fala_otrzasa_b", -10, cieplo=0.3, gora=0.6, wyjscie=0.2, pan=P),
        w(Z["otrzasa_sie"] + 0.70, "br_zly", -9, od=0.10, do=0.9, tempo=1.4, dol=90, gora=1.2, wejscie=0.03, wyjscie=0.3, pan=P),
        # strzelec: dwa podskoki, okrzyk i lasso z nitki
        w(Z["podskok_1"] + 0.40, "krok", -10, tempo=0.85, pan=L), w(Z["podskok_2"] + 0.40, "krok", -10, tempo=0.85, pan=L), miau(Z["podskok_2"] + 0.02, -8),
        w(S + 0.10, "wstawka_nazwa", -11, do=0.4, tempo=0.95, wyjscie=0.15, pan=L), w(S + 0.32, "nitka_lapie", -9, tempo=1.3, gora=1.0, pan=-0.2),
        w(Z["lasso_lapie"], "nitka_lapie", -6, tempo=1.1, cieplo=0.8, gora=0.8, pan=0.2),
        w(Z["szarpniecie"], "nitka_zacisk_b", -9, od=0.75, do=1.3, tempo=1.3, wejscie=0.01, wyjscie=0.2, pan=-0.2), w(Z["szarpniecie"] + 0.05, "tusz_wstegi", -13, tempo=1.2, wyjscie=0.3, pan=0.0),
        w(Z["odskok_strzelca"] + 0.46, "krok", -10, tempo=0.95, pan=L),
        w(Z["pilka_wraca"], "pop", -9, pan=-0.2), w(Z["pilka_wraca"] + 0.02, "odbicie", -10, cieplo=0.4, pan=-0.15),
        w(Z["pilka_wraca"] + 0.40, "odbicie", -14, tempo=1.08, cieplo=0.4, pan=-0.2)]


# strzał: (długość pętli, zdarzenia, wielkie uderzenia)
_z = {k: {e["id"]: e["t"] for e in DANE[k]} for k in ("OBRONA", "GOL")}
STRZALY = {
    "klebek_obrona": (DANE["dlugosc"], pojedynek(False), [_z["OBRONA"][k] for k in ("kopniecie", "uderzenie_w_lape", "zderzenie_plansz", "plansza_peka", "pudlo_uderza")]),
    "klebek_gol": (DANE["dlugosc"], pojedynek(True), [_z["GOL"][k] for k in ("kopniecie", "uderzenie_w_lape", "zderzenie_plansz", "plansza_peka", "rozpad")])}
