#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Balans 29.11.2026 — bronie puli, zestawy zbroi wspólne dla klas (D-173), potwory: stan gry i warianty A / B.

    python -B swiat/przejscie_gry/balans_2911.py                   # 40 graczy na klasę: balans_2911.json + tabele na ekran
    python -B swiat/przejscie_gry/balans_2911.py --przebiegow 12   # szybka próba
    python -B swiat/przejscie_gry/balans_2911.py --warianty A --tryby ze_sklepem --przebiegow 8

PROPOZYCJA LICZB, NIE KANON — DO PRZELICZENIA PO ZMIANACH Z 30.11.2026 (trening wypadł z gry; sposoby gry z AFK
usunięte z listy, minuta AFK już nie liczona). Bez Studio, pliki gry zostają nietknięte: warianty to zmiany na kopii danych
(symulacja_przejscia.zastosuj_zmiany — „przedmioty”, „komplety”, „potwor”, „lup”, „domieszka”). Liczby przedmiotów
wariantów liczą wzory niżej (WZORY), żeby jedna gałka zmieniała całą linię; tabele w BALANS_2911.md pokazują wynik.
"""
import argparse
import json
import math
import os
import statistics
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
if TU not in sys.path:
    sys.path.insert(0, TU)
import symulacja_przejscia as SP  # noqa: E402

# ====================================================================================================================
# PRZEDMIOTY WARIANTÓW
# ====================================================================================================================
POZIOMY_PULI = [1, 3, 5, 7, 10]                  # bronie puli Lv 1–10 (D-167): pięć na klasę
POZIOMY_ZESTAWOW = [1, 3, 5, 7]                  # zestawy 1–4 z ikon 28.11 (zestaw 5 Ucznia / Tropiciela — później)
BRONIE_PULI = {                                  # id w danych kowala (Wojownik: nowe miecze z notatki puli; Lv 7 = dzisiejszy)
    "mag": ["mag_rozdzka_z_patyka", "mag_kostur_z_miotly", "mag_walek_czarodziejski", "mag_rozdzka_ze_swieczki",
            "mag_kostur_ucznia"],
    "zwiadowca": ["zwiad_proca_z_galezi", "zwiad_luk_z_wieszaka", "zwiad_noz_do_masla", "zwiad_sztylet_z_szyszki",
                  "zwiad_luk_tropiciela"],
    "wojownik": ["NOWY:Miecz ze Sztachety", "NOWY:Tasak Rzeźnika Bolka", "NOWY:Pogrzebacz z Kominka",
                 "rycerz_las_miecz", "NOWY:Miecz Giermka"],
}
DRUGA_STATYSTYKA = {"mag": "Intelligence", "zwiadowca": "Luck", "wojownik": "Strength"}
WAGA_KLASY = {"mag": 1.75, "zwiadowca": 1, "wojownik": 1}       # waga ulepszeń jak dziś (kowal)
# stara broń leśna Lv 7 Maga i Zwiadowcy dubluje broń puli Lv 7 (te same liczby i cena) — znika z oferty
STARA_BRON_LASU = ["kot_mag_las_kostur", "zwiadowca_las_sztylet"]
# zbroja leśna klas (hełm, klata, rękawice, buty, pas) — zastępują ją zestawy wspólne (D-173, „bez starego obok nowego”)
STARA_ZBROJA_LASU = ["rycerz_las_zbroja", "rycerz_las_helm", "rycerz_las_rekawice", "rycerz_las_buty", "rycerz_las_pas",
                     "zwiadowca_las_kurtka", "zwiadowca_las_kaptur", "zwiadowca_las_rekawice", "zwiadowca_las_buty",
                     "zwiadowca_las_pas", "kot_mag_las_szata", "kot_mag_las_kapelusz", "kot_mag_las_pas"]
SLOTY_ZESTAWU = [("Helmet", "Helm", 0.22), ("Chest", "Klata", 0.26), ("Gloves", "Rekawice", 0.18),
                 ("Belt", "Pas", 0.16), ("Boots", "Buty", 0.18)]       # udział punktów zestawu w części
# dwie linie zestawów z ikon 28.11: „mądra” (ikony Maga: Uczeń) i „zwinna” (ikony Zwiadowcy: Włóczęga); każda klasa
# może założyć obie (D-173)
LINIE = {"Mag": ("Constitution", "Intelligence"), "Zwiadowca": ("Strength", "Dexterity")}


def _ikony():
    with open(os.path.join(SP.REPO, "swiat", "postacie", "ikony_zestawow.json"), encoding="utf-8") as f:
        return json.load(f)["ikony"]


def _rozdziel(punkty, staty):
    """Punkty części między dwie statystyki linii (pierwsza dostaje resztę)."""
    a = int(math.ceil(punkty / 2.0))
    return {staty[0]: a, staty[1]: punkty - a} if punkty - a > 0 else {staty[0]: a}


def _punkty(st):
    return sum(v for k, v in st.items() if k not in ("pancerz", "tarcza", "bron")) + st.get("bron", 0) \
        + st.get("pancerz", 0) / 3.0 + 100 * st.get("tarcza", 0)


def _waga(W, klasa, lv):
    """Waga ulepszeń u kowala (koszt = 150 / 300 / 450 / 650 / 900 Rybek × waga, kowal sprawdza 0,5–3): dziś stała
    (1, Mag 1,75), w wariantach rośnie z wymaganym poziomem — inaczej tanie ulepszenia broni leśnej wypierają zakup
    broni Bagna i Dżungli."""
    w = WAGA_KLASY.get(klasa, 1) * (W.get("waga_a", 1.0) + W.get("waga_b", 0.0) * lv)
    return round(min(3.0, max(0.5, w)), 2)


def przedmioty_wariantu(W):
    """Gałki wariantu → zmiany „przedmioty” i „komplety” dla zastosuj_zmiany + tabela liczb do raportu."""
    G0 = SP.gra()
    Dk = G0["Dk"]
    zmien, dodaj, usun, tabela = {}, [], list(STARA_BRON_LASU) + list(STARA_ZBROJA_LASU), []
    # --- bronie puli
    for klasa, ids in BRONIE_PULI.items():
        for n, (pid, lv) in enumerate(zip(ids, POZIOMY_PULI)):
            bron = int(round(W["bron_k"] * lv + W["bron_c"]))
            druga = int(round(W["druga_k"] * lv + W["druga_c"]))
            baza = {"bron": bron}
            if druga > 0:
                baza[DRUGA_STATYSTYKA[klasa]] = druga
            krok = {"bron": max(1, int(round(W["krok_udzial"] * bron)))}
            if klasa == "mag":
                krok["Intelligence"] = max(1, int(round(W["krok_udzial"] * max(druga, 1))))
            cena = int(5 * round((W["cena_broni"] * lv + W["cena_broni_c"]) / 5.0))
            pola = {"cena": cena, "poziom": lv, "baza": baza, "krok": krok, "waga": _waga(W, klasa, lv)}
            if pid.startswith("NOWY:"):
                nowy = "rycerz_pula_%d" % lv
                dodaj.append(dict(pola, id=nowy, nazwa=pid[5:], slot="Weapon", klasa="wojownik", stopien="las",
                                  nrStopnia=1))
                nazwa = pid[5:] + " (nowy)"
            else:
                zmien[pid] = pola
                nazwa = Dk["przedmioty"][pid]["nazwa"]
            stare = Dk["przedmioty"].get(pid, {})
            tabela.append({"co": "bron", "klasa": klasa, "nazwa": nazwa, "poziom": lv, "cena": cena, "baza": baza,
                           "krok": krok, "waga": pola["waga"], "dzis": {"cena": stare.get("cena"), "baza": stare.get("baza"),
                                                  "krok": stare.get("krok")} if stare else None})
    # --- zestawy zbroi wspólne (D-173)
    ik = _ikony()
    komplety = {}
    for linia, staty in LINIE.items():
        for nr, lv in enumerate(POZIOMY_ZESTAWOW, start=1):
            suma = W["zestaw_k"] * lv + W["zestaw_c"]
            cena = W["cena_zestawu"] * lv + W["cena_zestawu_c"]
            zid = "zestaw_%s%d" % (linia.lower(), nr)
            czesci = []
            for slot, nazwa_slotu, udzial in SLOTY_ZESTAWU:
                pkt = max(1, int(round(suma * udzial)))
                baza = _rozdziel(pkt, staty)
                if slot == "Chest":
                    baza["pancerz"] = int(round(W["pancerz_k"] * lv + W["pancerz_c"]))
                krok = {staty[0]: 1} if W["krok_udzial"] * pkt < 1.5 else {staty[0]: 1, staty[1]: 1}
                c = int(5 * round(cena * udzial / 5.0))
                klucz = "Zestaw_%s%d_%s" % (linia, nr, nazwa_slotu)
                nazwa = ik[klucz]["nazwa"] if klucz in ik else klucz
                dodaj.append({"id": klucz.lower(), "nazwa": nazwa, "slot": slot, "klasa": "*", "stopien": "las",
                              "nrStopnia": 1, "poziom": lv, "cena": c, "waga": _waga(W, "*", lv), "baza": baza, "krok": krok,
                              "zestaw": zid})
                czesci.append({"slot": slot, "nazwa": nazwa, "cena": c, "baza": baza, "krok": krok})
            premia = int(round(W["komplet_k"] * lv + W["komplet_c"])) if W.get("komplet_k") is not None else 0
            if premia > 0:
                komplety[zid] = {"czesci": len(SLOTY_ZESTAWU), "mod": {"statystyki": _rozdziel(premia, staty)}}
            tabela.append({"co": "zestaw", "linia": linia, "nr": nr, "poziom": lv, "czesci": czesci, "waga": _waga(W, "*", lv),
                           "cena": sum(c["cena"] for c in czesci), "premia": premia})
    # --- wyższe stopnie (Bagno, Dżungla) i druga ręka lasu: przeskalowane do wzoru (te same statystyki, większe liczby)
    for pid, P in Dk["przedmioty"].items():
        if pid in usun or pid in zmien or P.get("pula") or P["nrStopnia"] == 0:
            continue
        if P["nrStopnia"] == 1 and P["slot"] != "OffHand":
            continue
        lv = P["poziom"]
        if P["slot"] == "Weapon":               # Broń ze wzoru broni, druga statystyka (Int Maga) ze wzoru drugiej
            bron = int(round(W["bron_k"] * lv + W["bron_c"]))
            druga = max(1, int(round(W["druga_k"] * lv + W["druga_c"])))
            baza = {k: (bron if k == "bron" else druga) for k in P["baza"]}
            krok = {k: max(1, int(round(W["krok_udzial"] * (bron if k == "bron" else druga)))) for k in P["krok"]}
            cena = int(5 * round(P["cena"] * W["cena_wyzsze"] / 5.0))
            zmien[pid] = {"baza": baza, "krok": krok, "cena": cena, "waga": _waga(W, P["klasa"], lv)}
            tabela.append({"co": "wyzsze", "klasa": P["klasa"], "nazwa": P["nazwa"], "id": pid, "slot": P["slot"],
                           "poziom": lv, "cena": cena, "baza": baza, "krok": krok, "waga": zmien[pid]["waga"],
                           "dzis": {"cena": P["cena"], "baza": P["baza"], "krok": P["krok"]}})
            continue
        if P["slot"] == "OffHand" and "bron" in P["baza"]:
            cel = (W["bron_k"] * lv + W["bron_c"]) * W["luk_udzial"]   # łuk Zwiadowcy w drugiej ręce: część broni
        elif P["slot"] == "OffHand":
            cel = W["zestaw_k"] * lv * 0.12 + 1  # tarcza: Kondycja (blok zostaje)
        else:
            udz = dict((s, u) for s, _n, u in SLOTY_ZESTAWU)[P["slot"]]
            cel = (W["zestaw_k"] * lv + W["zestaw_c"]) * udz
        # Pancerz × pancerz_wyzsze; reszta punktów celu idzie w statystyki (×f); klata z samym Pancerzem dostaje
        # Kondycję (Pancerz przedmiotu jest dziś wart ok. 1/3 punktu statystyki i nie działa na magię)
        pancerz = int(round(P["baza"].get("pancerz", 0) * W["pancerz_wyzsze"]))
        staty = {k: v for k, v in P["baza"].items() if k not in ("pancerz", "tarcza")}
        cel_st = max(0.0, cel - pancerz / 3.0)
        baza, krok = {}, {}
        if staty:
            f = max(1.0, cel_st / float(sum(staty.values())))
            baza = {k: int(round(v * f)) for k, v in staty.items()}
            krok = {k: max(1, int(round(v * max(1.0, f * W["krok_wyzsze"])))) for k, v in P["krok"].items()
                    if k not in ("pancerz", "tarcza")}
        elif cel_st >= 1:
            f = 1.0
            baza = {"Constitution": int(round(cel_st))}
            krok = {"Constitution": max(1, int(round(cel_st * W["krok_udzial"] * 2)))}
        else:
            f = 1.0
        if pancerz:
            baza["pancerz"] = pancerz
        for k in ("pancerz", "tarcza"):
            if k in P["krok"]:
                krok[k] = P["krok"][k] if k == "tarcza" else int(round(P["krok"][k] * W["pancerz_wyzsze"]))
        if "tarcza" in P["baza"]:
            baza["tarcza"] = P["baza"]["tarcza"]
        cena = int(5 * round(P["cena"] * W["cena_wyzsze"] / 5.0))
        zmien[pid] = {"baza": baza, "krok": krok, "cena": cena, "waga": _waga(W, P["klasa"], lv)}
        tabela.append({"co": "wyzsze", "klasa": P["klasa"], "nazwa": P["nazwa"], "id": pid, "slot": P["slot"],
                       "poziom": lv, "cena": cena, "baza": baza, "krok": krok, "waga": zmien[pid]["waga"],
                       "dzis": {"cena": P["cena"], "baza": P["baza"], "krok": P["krok"]}})
    return {"usun": usun, "zmien": zmien, "dodaj": dodaj}, komplety, tabela


# Gałki wariantów. bron_k / bron_c: Broń = k × poziom + c (bohater ma bez przedmiotów broń 4 × poziom + 8, więc
# A ≈ +25%, B ≈ +45% obrażeń broni); druga_*: druga statystyka broni (Int Maga, Szczęście Zwiadowcy, Siła Wojownika);
# zestaw_*: punkty całego zestawu (5 części) = k × poziom + c (pula poziomu to 30 + 10 × (poziom − 1): A ≈ 25%,
# B ≈ 40% puli); pancerz_*: Pancerz klaty; cena = cena_* × poziom + cena_*_c (zestaw: wszystkie 5 części razem);
# krok_udzial: ulepszenie u kowala ≈ tyle bazy na poziom; *_wyzsze: Bagno i Dżungla (mnożnik ceny, pancerza, kroku);
# komplet_*: premia za 5 części (None = bez premii; w grze jej nie ma); waga_a + waga_b × poziom: mnożnik wagi
# ulepszeń klasy (_waga)
WZORY = {
    "A": {"nazwa": "A — sprzęt ×2–4, mocniejsi Strażnicy, litość, mieszane zagrody",
          "bron_k": 1.0, "bron_c": 2, "druga_k": 0.35, "druga_c": -0.3, "krok_udzial": 0.06, "luk_udzial": 0.45,
          "zestaw_k": 2.5, "zestaw_c": 5, "pancerz_k": 0.6, "pancerz_c": 2, "pancerz_wyzsze": 1.5,
          "cena_broni": 60, "cena_broni_c": -10, "cena_zestawu": 100, "cena_zestawu_c": 20, "cena_wyzsze": 1.0,
          "krok_wyzsze": 0.6, "komplet_k": None, "komplet_c": 0, "waga_a": 0.75, "waga_b": 1 / 12.0},
    "B": {"nazwa": "B — sprzęt ×4–7 jako główna nagroda, mocniejsze potwory, litość, mieszane zagrody",
          "bron_k": 1.8, "bron_c": 3.6, "druga_k": 0.55, "druga_c": 0.2, "krok_udzial": 0.05, "luk_udzial": 0.45,
          "zestaw_k": 4.0, "zestaw_c": 8, "pancerz_k": 1.0, "pancerz_c": 2, "pancerz_wyzsze": 2.0,
          "cena_broni": 70, "cena_broni_c": -15, "cena_zestawu": 115, "cena_zestawu_c": 25, "cena_wyzsze": 1.15,
          "krok_wyzsze": 0.6, "komplet_k": None, "komplet_c": 0, "waga_a": 0.75, "waga_b": 1 / 12.0},
}
# Potwory i reszta świata wariantów (zastosuj_zmiany): życie / broń potworów, łup, mieszane zagrody
def _mocniejszy(zycie=0.0, cios=1.0):
    """Potwór: życie (dodatek do modyfikatora) i cios (mnożnik Broni i Siły potwora — bazy i przyrostu na poziom)."""
    z = {}
    if zycie:
        z["zycie"] = zycie
    if cios != 1.0:
        z["bron"] = cios
        z["statystyki"] = {"sila": cios}
    return z


MIESZANE = {"udzial": 0.35}                       # ok. co trzecie odrodzenie w zagrodzie: gatunek sąsiedniej zagrody
LITOSC = {"za_przegrana": 0.1, "maks": 0.4}         # Strażnik −10% życia i ciosu za każdą przegraną (najwyżej −40%)
SWIAT_WARIANTU = {
    # A: zwykłe potwory bez zmian, Strażnicy mocniej biją (dziś typowy gracz bije Topiel i Węża za 1. razem w ok. 80%)
    "A": {"potwor": {"straznik_lasu": _mocniejszy(0.0, 1.15), "straznik_topieli": _mocniejszy(0.0, 1.3),
                     "waz_stu_lian": _mocniejszy(0.3, 1.35)},
          "domieszka": MIESZANE, "litosc": LITOSC},
    # B: zwykłe potwory Bagna i Dżungli mocniej biją (sprzęt jest potrzebny), Strażnicy pod sprzęt
    "B": {"potwor": {"bagno": _mocniejszy(0.0, 1.1), "dzungla": _mocniejszy(0.0, 1.15),
                     "straznik_lasu": _mocniejszy(0.1, 1.25), "straznik_topieli": _mocniejszy(0.25, 1.25),
                     "waz_stu_lian": _mocniejszy(0.35, 1.3)},
          "domieszka": MIESZANE, "litosc": LITOSC},
}
NAZWY_WARIANTOW = {"stan": "Stan gry 29.11 (pliki gry)", "stan_mieszane": "Stan gry + same mieszane zagrody"}


def zmiany_wariantu(wid):
    if wid == "stan":
        return {}
    if wid == "stan_mieszane":                      # dla porównania: dzisiejsza gra + same mieszane zagrody
        return {"domieszka": MIESZANE}
    przedm, komplety, _t = przedmioty_wariantu(WZORY[wid])
    z = {"przedmioty": przedm}
    if komplety:
        z["komplety"] = komplety
    z.update(SWIAT_WARIANTU.get(wid) or {})
    return z


# ====================================================================================================================
# POMIAR
# ====================================================================================================================
TRYBY = ["walki", "wszystko", "ze_sklepem", "typowy_sila", "niecierpliwy"]   # 30.11.2026: bez sposobów z treningiem AFK
EFEKT_W = ("ze_sklepem",)          # w tych sposobach gry mierzony efekt każdej wizyty z zakupem (wolniej)
EFEKT_WALK = 120
# wizyta z zakupem jest „odczuwalna”, gdy szansa ze Strażnikiem krainy rośnie o ≥ 5 pp albo walka w zagrodzie jest
# krótsza o ≥ 8% (próg roboczy, mój)
ODCZUWALNY = (5.0, -8.0)


def _jeden(G, klasa, tryb, z):
    w = SP.przejscie(G, klasa, tryb, "po_zmianie", z, efekt_zakupow=EFEKT_WALK if tryb in EFEKT_W else 0)
    zd = [t for t, r in w["zdarzenia"] if t <= 60.0]
    przerwy = [b - a for a, b in zip([0.0] + zd, zd + [min(60.0, w["czas_min"])])]
    return {
        "ok": w["ukonczone"], "czas": w["czas_min"], "aktywne": w["min_aktywne"], "afk": w["min_trening"],
        "biomy": {b: m["min"] for b, m in w["biomy_min"].items()},
        "straznicy": {b: (s["proby"], s["przegrane"]) for b, s in w["straznicy"].items()},
        "zarobione": w["zarobione"], "stracone": w["stracone"], "zloto": w["zloto"], "zloto_max": w["zloto_max"],
        "wydane_na": w["wydane_na"], "seria": w["seria_potwora"], "seria_kto": w["seria_potwora_kto"],
        "kupione": len(w["kupione"]), "ulepszen": w["ulepszen"], "poziom": w["poziom"], "min_walk": w["min_walk"],
        "kupione_las": sum(1 for k in w["kupione"] if k[1] <= 10),
        "zakupy": [(round(100 * (e["szansa_po"] - e["szansa_przed"]), 1),
                    round(100 * (e["czas_po"] / e["czas_przed"] - 1), 1), e["zakupow"], e["koszt"], e["poziom"],
                    e["bron"])
                   for e in w["zakupy"]],
        "nagrody_60": len(zd), "nagrody_60_rodzaje": {r: sum(1 for t, q in w["zdarzenia"] if t <= 60 and q == r)
                                                       for r in ("poziom", "przedmiot", "lup", "pet", "zagroda")},
        "przerwa_60": max(przerwy) if przerwy else None,
        "pierwszy_zakup": next((k[0] for k in w["kupione"]), None),
    }


def _zadanie(arg):
    wid, tryb, klasa, ziarna = arg
    G = SP.gra(zmiany_wariantu(wid))
    return arg[:3], [_jeden(G, klasa, tryb, z) for z in ziarna]


def med(xs):
    xs = [x for x in xs if x is not None]
    return round(statistics.median(xs), 1) if xs else None


def p90(xs):
    xs = sorted(x for x in xs if x is not None)
    return round(SP.kwantyl(xs, 0.9), 1) if xs else None


def podsumuj(lista):
    """Przebiegi jednej klasy → miary z BALANS_2711 (+ zakupy i nagrody pierwszej godziny)."""
    ok = [r for r in lista if r["ok"]]
    P = {"n": len(lista), "ukonczylo": round(100.0 * len(ok) / len(lista), 1),
         "czas": med([r["czas"] for r in ok]), "czas_p10": round(SP.kwantyl([r["czas"] for r in ok], 0.1), 1) if ok else None,
         "czas_p90": p90([r["czas"] for r in ok]), "aktywne": med([r["aktywne"] for r in ok]),
         "afk": med([r["afk"] for r in ok]), "seria": med([r["seria"] for r in lista]),
         "seria_p90": p90([r["seria"] for r in lista]), "zarobione": med([r["zarobione"] for r in ok]),
         "stracone": med([r["stracone"] for r in ok]), "zloto": med([r["zloto"] for r in ok]),
         "zloto_max": med([r["zloto_max"] for r in ok]), "kupione": med([r["kupione"] for r in ok]),
         "kupione_las": med([r["kupione_las"] for r in ok]),
         "ulepszen": med([r["ulepszen"] for r in ok]), "poziom": med([r["poziom"] for r in ok]),
         "min_walk": med([r["min_walk"] for r in ok]),
         "nagrody_60": med([r["nagrody_60"] for r in lista]), "przerwa_60": med([r["przerwa_60"] for r in lista]),
         "pierwszy_zakup": med([r["pierwszy_zakup"] for r in lista])}
    P["wydane_na"] = {k: med([r["wydane_na"][k] for r in ok]) for k in lista[0]["wydane_na"]}
    P["nagrody_60_rodzaje"] = {k: med([r["nagrody_60_rodzaje"][k] for r in lista])
                               for k in lista[0]["nagrody_60_rodzaje"]}
    P["biomy"] = {b: med([r["biomy"].get(b) for r in lista]) for b in ("las", "bagno", "dzungla")}
    P["straznicy"] = {}
    for b in ("las", "bagno", "dzungla"):
        byli = [r["straznicy"][b] for r in lista if r["straznicy"][b][0] > 0]
        if byli:
            P["straznicy"][b] = {"pierwszy": round(100.0 * sum(1 for p, q in byli if p == 1 and q == 0) / len(byli)),
                                 "utknelo": round(100.0 * sum(1 for p, q in byli if q >= SP.CZAS["utknal_od_prob"])
                                                  / len(byli))}
    zak = [e for r in lista for e in r["zakupy"] if e[2] > 0]
    if zak:
        P["zakup_szansa_pp"] = med([e[0] for e in zak])
        P["zakup_czas_proc"] = med([e[1] for e in zak])
        P["zakup_odczuwalny"] = round(100.0 * sum(1 for e in zak if e[0] >= ODCZUWALNY[0] or e[1] <= ODCZUWALNY[1])
                                      / len(zak))
        P["wizyt_z_zakupem"] = len(zak)
        zb = [e for e in zak if e[5]]
        if zb:
            P["bron_szansa_pp"] = med([e[0] for e in zb])
            P["bron_czas_proc"] = med([e[1] for e in zb])
        P["szansa_suma_pp"] = med([sum(e[0] for e in r["zakupy"]) for r in lista])
    return P


def srednia_klas(K, *sciezka):
    xs = []
    for P in K.values():
        x = P
        for s in sciezka:
            x = x.get(s) if isinstance(x, dict) else None
            if x is None:
                break
        if isinstance(x, (int, float)):
            xs.append(x)
    return round(sum(xs) / len(xs), 1) if xs else None


def policz(warianty, tryby, przebiegow, procesy, ziarno=29):
    zadania = [(wid, t, k, [ziarno * 1000 + n for n in range(przebiegow)])
               for wid in warianty for t in tryby for k in ("wojownik", "zwiadowca", "mag")]
    if procesy <= 1:
        wyn = [_zadanie(z) for z in zadania]
    else:
        import multiprocessing
        with multiprocessing.Pool(procesy) as pula:
            wyn = pula.map(_zadanie, zadania, chunksize=1)
    R = {}
    for (wid, t, k), lista in wyn:
        R.setdefault(wid, {}).setdefault(t, {})[k] = podsumuj(lista)
    return R


def minuta_afk(R, wid):
    """Ile minut walki oszczędza minuta AFK (jak w BALANS_2711: (czas „Tylko walki” − czas bez AFK „Walki + AFK”) / AFK)."""
    try:
        a = srednia_klas(R[wid]["walki"], "czas")
        b = srednia_klas(R[wid]["walki_afk"], "aktywne")
        c = srednia_klas(R[wid]["walki_afk"], "afk")
        return round((a - b) / c, 2)
    except (KeyError, TypeError, ZeroDivisionError):
        return None


NAZWY_TRYBOW = {"walki": "Tylko walki", "walki_afk": "Walki + AFK 10 min/h", "wszystko": "Walki + kowal + pety (bez sklepu)",
                "ze_sklepem": "**Typowy: wszystko + sklep zbrojmistrza**", "typowy_sila": "Typowy, idzie dalej, gdy wygrywa łatwo",
                "afk_duzo": "Gracz AFK 20 min/h", "afk_przeskok": "AFK i przeskakiwanie", "niecierpliwy": "Niecierpliwy (bez treningu)"}


def tabela_glowna(R, wid):
    w = ["| Sposób gry | Koniec (min) | Las / Bagno / Dżungla | Strażnik za 1. razem (%) | Utknęło (%) | Seria (med / p90) "
         "| Rybki stracone / zarobione | Zostaje na końcu |", "|---|---:|---|---|---|---|---|---:|"]
    for t in R[wid]:
        K = R[wid][t]
        st = lambda b, p: srednia_klas(K, "straznicy", b, p)  # noqa: E731
        w.append("| %s | %s | %s | %s | %s | %s / %s | %s / %s | %s |" % (
            NAZWY_TRYBOW.get(t, t), _f(srednia_klas(K, "czas")),
            " / ".join(_f(srednia_klas(K, "biomy", b)) for b in ("las", "bagno", "dzungla")),
            " / ".join(_f(st(b, "pierwszy"), 1) for b in ("las", "bagno", "dzungla")),
            " / ".join(_f(st(b, "utknelo"), 1) for b in ("las", "bagno", "dzungla")),
            _f(srednia_klas(K, "seria")), _f(srednia_klas(K, "seria_p90")),
            _f(srednia_klas(K, "stracone"), 1), _f(srednia_klas(K, "zarobione"), 1), _f(srednia_klas(K, "zloto"), 1)))
    return "\n".join(w)


def _f(x, cale=False):
    if x is None:
        return "—"
    if cale:
        x = int(round(x))
    if isinstance(x, float) and abs(x - round(x)) < 0.05:
        x = int(round(x))
    if isinstance(x, (int,)) and abs(x) >= 1000:
        return "{:,}".format(x).replace(",", " ")
    if isinstance(x, float):
        return ("%.1f" % x).replace(".", ",")
    return str(x)


def tabela_zakupow(R, wid, tryb="ze_sklepem"):
    if tryb not in R[wid]:
        return ""
    w = ["| Klasa | Kupionych (w lesie) | Ulepszeń | Wydane: przedmioty / kowal / jajka | Wizyta z zakupem: szansa ze Strażnikiem (pp) / czas walki (%) "
         "| Wizyta z bronią | Wizyt odczuwalnych | Minut oglądania walk | Pierwszy zakup (min) | Nagród w 1. godzinie / najdłuższa przerwa (min) |",
         "|---|---|---:|---|---|---|---:|---:|---:|---|"]
    for k, P in R[wid][tryb].items():
        w.append("| %s | %s (%s) | %s | %s | %s / %s | %s / %s | %s%% | %s | %s | %s / %s |" % (
            k, _f(P["kupione"]), _f(P["kupione_las"]), _f(P["ulepszen"]),
            " / ".join(_f(P["wydane_na"][c], 1) for c in ("przedmioty", "kowal", "jajka")),
            _f(P.get("zakup_szansa_pp")), _f(P.get("zakup_czas_proc")),
            _f(P.get("bron_szansa_pp")), _f(P.get("bron_czas_proc")), _f(P.get("zakup_odczuwalny")),
            _f(P.get("min_walk")), _f(P["pierwszy_zakup"]), _f(P["nagrody_60"]), _f(P["przerwa_60"])))
    return "\n".join(w)


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--przebiegow", type=int, default=40)
    ap.add_argument("--procesy", type=int, default=3)
    ap.add_argument("--warianty", default="stan,A,B")
    ap.add_argument("--tryby", default=",".join(TRYBY))
    ap.add_argument("--json", default=os.path.join(TU, "balans_2911.json"))
    ap.add_argument("--bez-zapisu", action="store_true")
    a = ap.parse_args(argv)
    t0 = time.time()
    warianty = [x for x in a.warianty.split(",") if x]
    R = policz(warianty, [t for t in a.tryby.split(",") if t], a.przebiegow, a.procesy)
    out = {"meta": {"data": time.strftime("%Y-%m-%d"), "przebiegow": a.przebiegow, "wzory": WZORY,
                    "swiat_wariantu": SWIAT_WARIANTU, "sposoby_gry": {t: SP.TRYBY[t] for t in a.tryby.split(",") if t}},
           "wyniki": R, "minuta_afk": {w: minuta_afk(R, w) for w in warianty},
           "przedmioty": {w: przedmioty_wariantu(WZORY[w])[2] for w in warianty if w in WZORY}}
    for wid in warianty:
        print("\n### %s\n" % (WZORY[wid]["nazwa"] if wid in WZORY else NAZWY_WARIANTOW.get(wid, wid)))
        print(tabela_glowna(R, wid))
        print("\nMinuta AFK oszczędza %s min walki.\n" % _f(out["minuta_afk"][wid]))
        print(tabela_zakupow(R, wid))
    if not a.bez_zapisu:
        with open(a.json, "w", encoding="utf-8", newline="\n") as f:
            json.dump(out, f, ensure_ascii=False, indent=1, sort_keys=True)
        print("\nzapisano: %s" % os.path.relpath(a.json, SP.REPO))
    print("czas liczenia: %.0f s" % (time.time() - t0), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
