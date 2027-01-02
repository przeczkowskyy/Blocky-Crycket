#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testy kowala na próbę bez Studio (swiat/kowal_proba). Uruchom: python -B swiat/kowal_proba/testy/test_kowala.py

1. Dane: pliki aktualne, katalog przedmiotów (stopień startowy: 18 całych + 2 części zbroi = 20 przedmiotów bohaterów;
   z przedmiotami do kupienia D-106 razem 72 całe + 8 części, od 27.11.2026 także 10 broni puli Lv 1–10 Maga
   i Zwiadowcy z bronie_klas_sklep.json — kupno sprawdza swiat/sklep_proba/testy), podstawowe
   zestawy, koszty, miejsce kuźni w bazarze, teksty dla gracza bez języka twórców.
2. Balans: podstawowy zestaw = dzisiejszy bohater ze wzoru (co do pola opisu) na poziomach 1–30; każdy wpis kowala
   przechodzi walidację Sygnaly/Modyfikatory (prawdziwa logika stanu gracza); bez tarczy Wojownik traci blok tarczy;
   pełny zestaw każdej klasy kosztuje tyle samo.
3. Lustro: LogikaKowala.luau w luau_mini = logika_kowala.py (przypadki wzorcowe, 600 losowych wywołań, 3 zepsute
   wersje logiki wykryte).
4. Rig kowala: klipy, nic pod ziemią w żadnej klatce, młot trafia w blat kowadła kuźni w klatce uderzenia.
5. PRAWDZIWE SerwerKowala + SerwerStanu (swiat/stan_gracza) + SerwerStrojow (swiat/stroje_proba) w luau_mini
   (atrapa Roblox): podstawowy zestaw na starcie, łup z przyrostu tokenów, nowy przedmiot założony, rozbiórka,
   ulepszenie (Złoto przez WydajZloto, za mało Złota / materiałów = odmowa bez zmian), zasięg, limit zapytań,
   zmiana klasy, zdjęta tarcza, przymierzalnia tylko z posiadanymi (i jak dawniej bez kowala), brak StanGracza,
   przebudowa StanGracza.
6. Narzędzia: kontrola Luau (też zmienionych plików przymierzalni), zbuduj.py --sucho, kod budowy parsuje się,
   brak ścieżek lokalnych, proba_play.py --sprawdz.
"""
import copy
import glob
import importlib.util
import json
import math
import os
import random
import re
import subprocess
import sys
import unittest

sys.dont_write_bytecode = True
TESTY = os.path.dirname(os.path.abspath(__file__))
PAKIET = os.path.dirname(TESTY)
REPO = os.path.dirname(os.path.dirname(PAKIET))
STAN = os.path.join(REPO, "swiat", "stan_gracza")
STROJE = os.path.join(REPO, "swiat", "stroje_proba")
WALKA = os.path.join(REPO, "tools", "walka")
for _s in (os.path.join(STAN, "testy"), WALKA, REPO, PAKIET):
    if _s not in sys.path:
        sys.path.insert(0, _s)
import dane as DANE  # noqa: E402  (swiat/kowal_proba/dane.py — PAKIET jest pierwszy w sys.path)
import logika_kowala as LK  # noqa: E402
import sprawdz_luau_kowala as SLK  # noqa: E402

LM = SLK.luau_mini()


def _modul(nazwa, sciezka):
    if nazwa in sys.modules:
        return sys.modules[nazwa]
    spec = importlib.util.spec_from_file_location(nazwa, sciezka)
    m = importlib.util.module_from_spec(spec)
    sys.modules[nazwa] = m
    spec.loader.exec_module(m)
    return m


def czytaj(*czesci):
    with open(os.path.join(*czesci), encoding="utf-8") as f:
        return f.read()


D, SCENA = DANE.dane_z_przypadkami()
ZRODLA = os.path.join(PAKIET, "zrodla")
DANE_LUAU = czytaj(ZRODLA, "DaneKowala.luau")
LOGIKA = czytaj(ZRODLA, "LogikaKowala.luau")
SERWER = czytaj(ZRODLA, "SerwerKowala.server.luau")


# D-272 (14.12.2026): mnożnik sprzętu z danych stanu gracza (wpisy kowala i kuźni przy złożeniu bohatera)
X_SPRZETU = _modul("dane_stanu_x_sprzetu", os.path.join(STAN, "dane.py")).MNOZNIK_SPRZETU
# 14.12.2026 (playtest #30): zestaw podstawowy to sama broń — tarcza Wojownika do testów bloku = pierwsza z listy łupu
TARCZA_W = next(p for p in D["klasy"]["wojownik"]["przedmioty"] if D["przedmioty"][p]["slot"] == "OffHand")


def _stan():
    DS = _modul("dane_stanu_test_kowala", os.path.join(STAN, "dane.py"))
    LS = _modul("logika_stanu", os.path.join(STAN, "logika_stanu.py"))
    return DS.dane_z_przypadkami()[1], LS


# ------------------------------------------------------------------------------------------------ 1. dane
class TestDanych(unittest.TestCase):
    def test_1p_bronie_puli(self):
        """27.11.2026: 10 broni puli (5 Maga, 5 Zwiadowcy) — slot broni, stopień leśny, w stopniu według poziomu;
        wyższy poziom tego samego stopnia zakłada się sam, równy i niższy czeka; inny stopień jak dotąd."""
        pula = [i for i, P in D["przedmioty"].items() if P.get("pula")]
        # 29.11.2026 (D-182): pula to 10 broni i 40 zbroi zestawów Lasu (po 4 na slot i klasę); 2.12.2026 (D-207 etap 3):
        # + 5 mieczy Wojownika
        # 3.12.2026: + 24 bronie setów Bagna i Dżungli (bronie_setow.py; stopnie bagno i dzungla, pule krain)
        self.assertEqual(len([i for i in pula if D["przedmioty"][i]["slot"] == "Weapon"]), 46)   # + 6 legend (3.12.2026), + Kamień na Kijku (D-240, 6.12.2026)
        # 2.12.2026 (D-207 etap 3, część 2): + 25 zbroi Wojownika (pula_wojownika_sklep.json, po 5 na slot)
        # + 6 legend krain i 9 tarcz Wojownika (3.12.2026), + 5 tarcz Lasu (5.12.2026), + Kamień na Kijku (6.12.2026)
        # 16.12.2026 (D-285, pytanie 228 a): + 10 zbroi zestawów Rare Lasu (Apprentice, Tracker)
        self.assertEqual(len(pula), 135)
        self.assertEqual(sorted({D["przedmioty"][i]["klasa"] for i in pula}), ["mag", "wojownik", "zwiadowca"])
        for k in ("mag", "zwiadowca", "wojownik"):
            bronie = [i for i in D["klasy"][k]["wszystkie"] if D["przedmioty"][i]["slot"] == "Weapon"
                      and D["przedmioty"][i]["nrStopnia"] == 1]
            poz = [D["przedmioty"][i]["poziom"] for i in bronie]
            self.assertEqual(poz, sorted(poz), k)
            # 5 z puli (5.12.2026: bez dawnej broni stopnia leśnego); Wojownik + Kamień na Kijku na start (D-240)
            self.assertEqual(len(bronie), 6 if k == "wojownik" else 5, k)
            # 3.12.2026: stopień bagienny — 4 bronie setów (Lv 11/13/15/18), według poziomu (5.12: bez dawnej broni stopnia)
            bagno = [i for i in D["klasy"][k]["wszystkie"] if D["przedmioty"][i]["slot"] == "Weapon"
                     and D["przedmioty"][i]["nrStopnia"] == 2]
            poz = [D["przedmioty"][i]["poziom"] for i in bagno]
            self.assertEqual(poz, sorted(poz), k)
            self.assertEqual(len(bagno), 5, k)   # 3.12.2026: + legenda Bagna (Lv 20, legendary)
            self.assertEqual(sorted(D["przedmioty"][i]["poziom"] for i in bagno if D["przedmioty"][i].get("pula")),
                             [11, 13, 15, 18, 20], k)
            # stopień dżungli: 4 bronie setów (Lv 21/23/25/28) (5.12: bez dawnej broni stopnia)
            dz = [i for i in D["klasy"][k]["wszystkie"] if D["przedmioty"][i]["slot"] == "Weapon"
                  and D["przedmioty"][i]["nrStopnia"] == 3]
            poz = [D["przedmioty"][i]["poziom"] for i in dz]
            self.assertEqual(poz, sorted(poz), k)
            self.assertEqual(len(dz), 5, k)   # 3.12.2026: + legenda Dżungli (Lv 30, legendary)
            self.assertEqual(sorted(D["przedmioty"][i]["poziom"] for i in dz if D["przedmioty"][i].get("pula")),
                             [21, 23, 25, 28, 30], k)
        P = D["przedmioty"]
        self.assertTrue(LK.czy_zalozyc(D, [], "mag_rozdzka_z_patyka"))                          # pusty slot
        self.assertTrue(LK.czy_zalozyc(D, ["mag_rozdzka_z_patyka"], "mag_kostur_ucznia"))       # Lv 1 → Lv 10
        self.assertFalse(LK.czy_zalozyc(D, ["mag_kostur_ucznia"], "mag_kostur_z_miotly"))       # Lv 10 → Lv 3
        self.assertFalse(LK.czy_zalozyc(D, ["bagno_kostur_swietlikow"], "mag_kostur_ucznia"))   # bagno > las
        self.assertTrue(LK.czy_zalozyc(D, ["mag_kostur_ucznia"], "bagno_kostur_swietlikow"))
        zal = LK.zalozone(D, "zwiadowca", {"przedmioty": {i: {"poziom": 0, "zapas": 0} for i in
                                                         ("zwiad_proca_z_galezi",
                                                          "zwiad_luk_tropiciela", "zwiad_noz_do_masla")},
                                           "materialy": 0}, None)
        self.assertIn("zwiad_luk_tropiciela", zal)
        self.assertEqual(sum(1 for i in zal if P[i]["slot"] == "Weapon"), 1)

    def test_1t_tarcze_wojownika(self):
        """3.12.2026: 9 tarcz Wojownika krain, 5.12.2026: + 5 tarcz Lasu (bronie_gladkie_tarcze_las.py) (tarcze_gra.py; Unique poza kowalem) — slot OffHand w puli swojej krainy,
        poziom, cena i moc rosną w obrębie slotu; wyższa tarcza zakłada się sama, niższa czeka; broń i tarcza nie
        wypierają się nawzajem."""
        P = D["przedmioty"]
        tarcze = sorted((i for i, x in P.items() if x.get("pula") and x["slot"] == "OffHand"), key=lambda i: P[i]["poziom"])
        self.assertEqual(len(tarcze), 14)
        self.assertEqual({P[i]["klasa"] for i in tarcze}, {"wojownik"})
        self.assertEqual([P[i]["stopien"] for i in tarcze], ["las"] * 5 + ["bagno"] * 5 + ["dzungla"] * 4)
        lancuch = [i for i in tarcze if not i.endswith(("muszla_przyplywu", "zwiniety_pancernik"))]   # legendy poza łańcuchem
        for a, b in zip(lancuch, lancuch[1:]):
            self.assertGreater(P[b]["poziom"], P[a]["poziom"], b)
            self.assertGreater(P[b]["cena"], P[a]["cena"], b)
        self.assertTrue(all(i in D["klasy"]["wojownik"]["wszystkie"] for i in tarcze))
        self.assertTrue(LK.czy_zalozyc(D, ["tarcza_kolo_ratunkowe"], "tarcza_packa_na_muchy"))
        self.assertFalse(LK.czy_zalozyc(D, ["tarcza_packa_na_muchy"], "tarcza_kolo_ratunkowe"))
        self.assertTrue(LK.czy_zalozyc(D, ["bagno_miecz_z_huby"], "tarcza_packa_na_muchy"))
        self.assertTrue(LK.czy_zalozyc(D, ["tarcza_wieko_beczki"], "tarcza_giermka"))
        self.assertTrue(LK.czy_zalozyc(D, ["kot_rycerz_giermek_miecz"], "tarcza_giermka"))

    def test_1w_zbroje_wojownika(self):
        """2.12.2026 (D-207 etap 3, część 2): 25 zbroi Wojownika z puli (pula_wojownika_sklep.json) — po 5 na slot,
        Lv 1/3/5/7/10 jak miecze zestawów, cena i statystyki rosną; zakłada się wyższy poziom tego samego stopnia."""
        P = D["przedmioty"]
        woj = [i for i, x in P.items() if x.get("pula") and x["klasa"] == "wojownik"
               and x["slot"] not in ("Weapon", "OffHand")]       # tarcze (OffHand, 3.12.2026): test_1t
        self.assertEqual(len(woj), 25)
        for slot in ("Helmet", "Chest", "Belt", "Gloves", "Boots"):
            wl = sorted((i for i in woj if P[i]["slot"] == slot), key=lambda i: P[i]["poziom"])
            self.assertEqual([P[i]["poziom"] for i in wl], [1, 3, 5, 7, 10], slot)
            self.assertTrue(all(i in D["klasy"]["wojownik"]["wszystkie"] for i in wl), slot)
        self.assertTrue(LK.czy_zalozyc(D, ["kot_rycerz_podworkowy_helm"], "kot_rycerz_giermek_helm"))
        self.assertFalse(LK.czy_zalozyc(D, ["kot_rycerz_giermek_helm"], "kot_rycerz_targowy_helm"))

    def test_1a_aktualne(self):
        zle, _D, _p = DANE.aktualny()
        self.assertEqual(zle, [], "uruchom python -B swiat/kowal_proba/dane.py")

    def test_1b_katalog_i_podstawowe(self):
        """5.12.2026 (Karol: „finalnie wyczyścić z gry stare bronie”): w danych tylko przedmioty puli na kota; dawny
        stopień startowy (ludzcy bohaterowie) i stopnie D-106 są tylko w tabeli zamienników."""
        KS = DANE.katalog_sklepu()
        dawne = [p for p in KS["dawne"] if p.get("sprzedawany")]
        self.assertEqual(len(dawne), 72)
        self.assertEqual(sorted(D["zamienniki"]), sorted(p["id"] for p in dawne), "każdy dawny przedmiot ma wpis")
        self.assertFalse(set(D["zamienniki"]) & set(D["przedmioty"]), "dawne nie wracają do danych")
        self.assertFalse(set(p["id"] for p in KS["dawne"]) & set(D["czesci"]), "dawne części zbroi też nie")
        for stary, nowy in D["zamienniki"].items():
            s0 = next(p for p in dawne if p["id"] == stary)
            if nowy:
                self.assertEqual((D["przedmioty"][nowy]["klasa"], D["przedmioty"][nowy]["slot"]),
                                 (s0["klasa"], s0["slot"]), stary)
                self.assertEqual(D["przedmioty"][nowy]["rzadkosc"], "Common", stary)
            else:
                self.assertEqual(s0["slot"], "OffHand", "bez odpowiednika tylko druga ręka Zwiadowcy: %s" % stary)
        self.assertEqual(D["zamienniki"]["rycerz_miecz"], "kot_rycerz_podworkowy_miecz")
        self.assertEqual(D["zamienniki"]["kot_mag_kostur"], "mag_rozdzka_z_patyka")
        self.assertIs(D["zamienniki"]["zwiadowca_luk"], False)
        # bronie i tarcze puli (59), zbroje Lasu Maga i Zwiadowcy (40), zbroje Wojownika (25); części zbroi już nie ma
        # 6.12.2026 (D-240): + Kamień na Kijku — broń tylko na start: w zestawie podstawowym Wojownika, poza łupem
        # 16.12.2026 (D-285): + 10 zbroi zestawów Rare Lasu (Apprentice, Tracker)
        self.assertEqual((len(D["przedmioty"]), len(D["czesci"])), (135, 0))
        kamien = "kot_rycerz_kamien_na_kijku"
        self.assertTrue(D["przedmioty"][kamien].get("tylkoStart"))
        # 14.12.2026 (Karol: start bez przedmiotów): zestaw podstawowy pusty — Kamień zostaje w katalogu, nikt go nie dostaje
        self.assertNotIn(kamien, D["klasy"]["wojownik"]["podstawowe"])
        self.assertEqual({k: Kl["podstawowe"] for k, Kl in D["klasy"].items()}, {k: [] for k in D["klasy"]})
        self.assertNotIn(kamien, D["klasy"]["wojownik"]["przedmioty"], "nie wypada z walk")
        self.assertNotIn("kot_rycerz_podworkowy_miecz", D["klasy"]["wojownik"]["podstawowe"])
        self.assertNotIn(kamien, D["zamienniki"].values(), "dawne zapisy nie dostają broni startowej")
        self.assertEqual(sorted({P["nrStopnia"] for P in D["przedmioty"].values()}), [1, 2, 3])
        self.assertTrue(all(P["rzadkosc"] in ("Common", "Rare", "Epic", "Legendary", "Unique")
                            for P in D["przedmioty"].values()))
        U = DANE.ustawienia()
        for k, Kl in D["klasy"].items():
            self.assertEqual(sorted(Kl["podstawowe"]), sorted(U["podstawowe"][k]), k)
            self.assertEqual(Kl["przedmioty"], [i for i in Kl["wszystkie"] if D["przedmioty"][i]["startowy"]], k)
            self.assertTrue(all(D["przedmioty"][i]["poziom"] <= U["start"]["poziom_maks"] for i in Kl["przedmioty"]))
            self.assertFalse(any(D["przedmioty"][i]["podstawowy"] for i in Kl["wszystkie"] if i not in Kl["podstawowe"]))
            sloty = [D["przedmioty"][i]["slot"] for i in Kl["przedmioty"]]
            self.assertEqual(len(sloty), len(set(sloty)), k)
            podst = {D["przedmioty"][i]["slot"] for i in Kl["podstawowe"]}
            # 14.12.2026 (Paweł, playtest #30): start bez stroju i bez tarczy; tego samego dnia Karol: bez żadnego przedmiotu
            self.assertEqual(podst, set(), k)
            for i in Kl["podstawowe"]:
                self.assertEqual(D["przedmioty"][i]["poziom"], 1, "podstawowy %s z puli Lv 1" % i)

    def test_1c_koszty(self):
        for pid, P in D["przedmioty"].items():
            for pole in ("zloto", "materialy"):
                t = P["koszt"][pole]
                self.assertEqual(len(t), D["ulepszenie"]["maks"], pid)
                self.assertTrue(all(t[i] <= t[i + 1] for i in range(len(t) - 1)), pid)
                self.assertTrue(all(isinstance(x, int) and x >= 1 for x in t), pid)
            self.assertIsNone(LK.koszt(D, pid, D["ulepszenie"]["maks"]))

    def test_1d_miejsce_kuzni(self):
        kz = D["kuznia"]
        uk = DANE._json(os.path.join(DANE.BAZAR, "uklad.json"))
        X0, Z0 = uk["swiat"]["X0"], uk["swiat"]["Z0"]
        g = uk["granice"]
        mn, mx = kz["zakres"]["min"], kz["zakres"]["max"]
        self.assertGreaterEqual(mn[0] - X0, g["pole_gry_x"][0])
        self.assertLessEqual(mx[0] - X0, g["pole_gry_x"][1])
        # 3.12.2026: kuźnia w miejscu dawnej zbrojowni — rząd północny (z < 0); do 2.12 rząd południowy
        self.assertLessEqual(mx[2] - Z0, -4.0, "kuźnia poza środkowym pasem uliczki (północna strona)")
        b = next(x for x in uk["budynki"] if x["id"] == "kuznia")        # obrys na ziemi (dach z okapem wystaje dalej)
        self.assertGreaterEqual(b["z"] - DANE.ustawienia()["kuznia"]["obrys"][1] / 2.0, g["pole_gry_z"][0])
        for s, odl in kz["odstepyE"].items():
            self.assertGreaterEqual(odl, DANE.ustawienia()["kuznia"]["odstep_e"], s)
        self.assertLess(math.hypot(kz["e"][0] - kz["kowal"][0], kz["e"][2] - kz["kowal"][2]), kz["zasieg"] + 1,
                        "punkt E blisko kowala")
        # 30.11.2026: kuźnię z klocków stawia mapa bazaru (swiat/miasteczko_bazar/budynki/kuznia.py) — tu tylko
        # niewidzialne zaczepy efektów; elementy kuźni sprawdzamy w częściach mapy (grupa Kuznia)
        U = DANE.ustawienia()
        if U["kuznia"].get("model") == "mapa":
            nazwy = {c[14] for c in DANE._czesci_kuzni_mapy(U["kuznia"])}
            # 11.12.2026: wnętrze ze scenki kuźni Pawła (swiat/miasteczko_bazar/wnetrza_candy.py) — piec z paleniskiem,
            # żarem i kominem, warsztat z deską narzędzi zamiast miecha i stojaka
            for n in ("Palenisko", "Żar", "Kowadło", "Kowadło blat", "Sztaba", "Blat warsztatu", "Deska narzędzi", "Szyld",
                      "Komin", "Beczka"):
                self.assertTrue(any(x.startswith(n) for x in nazwy), n)
            zaczepy = [c for c in SCENA.czesci]
            self.assertTrue(zaczepy and all(c[13] == 1.0 for c in zaczepy), "zaczepy niewidzialne")
            self.assertEqual({c[14] for c in zaczepy}, set(U["kuznia"]["zaczepy_z_mapy"]))
        else:
            nazwy = {c[14] for c in SCENA.czesci}
            for n in ("Palenisko", "Żar", "Kowadło", "Sztaba", "Miech skóra", "Stojak słup", "Szyld", "Komin", "Kadź"):
                self.assertIn(n, nazwy)
            self.assertEqual(SCENA.sprawdz(), [], "kontrola jakości sceny kuźni")

    def test_1e_teksty_dla_gracza(self):
        zle = re.compile(r"(swiat/|D-\d|atrybut|Studio|pakiet|KowalProba|_|\bid\b)")
        for k, t in D["teksty"].items():
            for x in (t if isinstance(t, list) else [t]):
                self.assertFalse(zle.search(x), "tekst %s: %r" % (k, x))
        # 29.11.2026 (pytanie 120): napisy kuźni po angielsku, bez znacznika „próba”, jak szyld BLACKSMITH w miasteczku
        self.assertEqual((D["teksty"]["tytul"], D["teksty"]["szyld"]), ("BLACKSMITH", "BLACKSMITH"))
        pl = re.compile(r"[ąćęłńóśźżĄĆĘŁŃÓŚŹŻ]|Rybk|Rybek|\bpróba|\bKuźn|\bKowal\b")
        widoczne = [x for t in D["teksty"].values() for x in (t if isinstance(t, list) else [t])]
        widoczne += list(D["nazwyKlas"].values()) + [s["nazwa"] for s in D["statystyki"]] + list(D["sloty"].values())
        # 8.12.2026 (Karol): nazwy przedmiotów też po angielsku (pole nazwa_en katalogów)
        widoczne += [p["nazwa"] for p in D["przedmioty"].values()]
        for x in widoczne:
            self.assertIsNone(pl.search(x), "polski napis dla gracza: %r" % x)

    def test_1f_odmiana_przy_liczbie(self):
        # od 29.11.2026 po angielsku: 1 material, każda inna liczba (z 0) materials; mechanizm odmiany (1 / 2–4 / 5+) zostaje
        oczek = {n: ("material" if n == 1 else "materials",) * 2 for n in (0, 1, 2, 3, 4, 5, 11, 12, 14, 21, 22, 24, 25, 104, 112)}
        for n, (m, d) in oczek.items():
            self.assertEqual(LK.ile_materialow(D, n), "%d %s" % (n, m))
            self.assertEqual(LK.ile_materialow_dop(D, n), "%d %s" % (n, d))
        self.assertEqual(LK.komunikat(D, "za_malo_materialow", 1),
                         "You need 1 material more — break down spare items.")
        # w oknie: koszt i rozbiórka z odmianą, bez skrótu „mat.”
        s = _zestaw("wojownik", 0)
        s["przedmioty"][D["klasy"]["wojownik"]["przedmioty"][0]]["zapas"] = 1
        for w in LK.widok(D, s, "wojownik", LK.zalozone(D, "wojownik", s, None), 0, "")["wiersze"]:
            for pole in ("koszt", "powod", "rozbiorka"):
                self.assertNotIn("mat.", w[pole])
                self.assertIsNone(re.search(r"\b1 materials|\b(0|[2-9]) material\b", w[pole]), w[pole])
        teksty = [t for t in D["teksty"].values() if isinstance(t, str)]
        self.assertFalse(any(re.search(r"%d (materia|mat\.)", t) for t in teksty), "liczba przy rzeczowniku bez odmiany")

    def test_1g_rybki_przy_liczbie(self):
        """Waluta to Rybki (D-146, atrybut Gold), po angielsku „fish” (HUD): jedna forma, bez „Złota”/„gold”."""
        oczek = {n: ("fish", "fish") for n in (0, 1, 2, 4, 5, 11, 12, 14, 21, 22, 25, 100, 101, 102, 112)}
        for n, (m, d) in oczek.items():
            self.assertEqual(LK.ile_rybek(D, n), "%d %s" % (n, m))
            self.assertEqual(LK.ile_rybek_dop(D, n), "%d %s" % (n, d))
        self.assertEqual(LK.komunikat(D, "za_malo_zlota", 1), "You need 1 fish more.")
        self.assertEqual(LK.komunikat(D, "za_malo_zlota", 150), "You need 150 fish more.")
        self.assertEqual(LK.komunikat(D, "za_malo_zlota", 22), "You need 22 fish more.")
        self.assertEqual(D["teksty"]["zloto"] % 150, "Fish: 150")
        self.assertEqual(D["teksty"]["koszt"] % (LK.ile_rybek(D, 22), LK.ile_materialow(D, 2)), "Cost: 22 fish + 2 materials")
        teksty = [x for t in D["teksty"].values() for x in (t if isinstance(t, list) else [t])]
        self.assertFalse([t for t in teksty if re.search(r"złot|Złot|ZŁOT|\bgold\b|\bcoins?\b", t, re.I)], "waluta to fish, nie gold")
        self.assertFalse(any(re.search(r"%d Ryb", t) for t in teksty), "liczba przy Rybkach bez odmiany")


# ------------------------------------------------------------------------------------------------ 2. balans
def _zestaw(klasa, poziom=0, tylko_podstawowy=False, bez=()):
    s = LK.nowe(D)
    for pid in D["klasy"][klasa]["przedmioty"]:
        if (tylko_podstawowy and not D["przedmioty"][pid]["podstawowy"]) or pid in bez:
            continue
        s["przedmioty"][pid] = {"poziom": poziom, "zapas": 0}
    return s


class TestBalansu(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.Ds, cls.LS = _stan()

    def bohater(self, k, L, stan):
        st = self.LS.rozdziel(self.Ds, self.Ds["rozklady"][k], self.LS.pula(self.Ds, L))
        o = self.LS.opis_bohatera(self.Ds, k, L, st)
        if stan is None:
            return o
        m = LK.mod(D, k, stan, LK.zalozone(D, k, stan, None))
        czysty, powod = self.LS.czysty_modyfikator(self.Ds, m)
        self.assertIsNotNone(czysty, "%s %s" % (powod, m))
        # D-272 (14.12.2026): serwer stanu mnoży wpis kowala (sprzęt) przy złożeniu bohatera — tak samo tutaj
        czysty = self.LS.sprzet_ze_skala(self.Ds, "kowal", czysty)
        return self.LS.opis_z_modyfikatorami(self.Ds, o, self.LS.zloz_modyfikatory(self.Ds, [czysty]))

    def test_2a_podstawowy_zestaw_jak_dzis(self):
        """5.12.2026: podstawowy zestaw to przedmioty puli Lv 1 — mała premia (pancerz +2, u Wojownika blok
        +2% i Kondycja +1) zamiast zera dawnego zestawu ludzkich bohaterów. Etap 2 balansu (11.12.2026): premia Broń
        katalogu broni ×5, więc broń Lv 1 daje +5 (było +1), a obrażenia z samego poziomu są o połowę mniejsze."""
        for k in D["klasy"]:
            s = LK.podstawowe(D, LK.nowe(D), k)[0]
            m = LK.mod(D, k, s, LK.zalozone(D, k, s, None))
            bron_zestawu = sum(D["przedmioty"][p]["baza"].get("bron", 0) for p in D["klasy"][k]["podstawowe"])
            self.assertEqual(m.get("bron", 0), bron_zestawu, k)
            self.assertLessEqual(bron_zestawu, 5, k)
            self.assertLessEqual(m.get("pancerz", 0), 2, k)
            self.assertLessEqual(m.get("tarcza", 0), 0.02, k)
            self.assertLessEqual(sum((m.get("statystyki") or {}).values()), 1, k)
            for L in (1, 10, 30):
                o, o0 = self.bohater(k, L, s), self.bohater(k, L, None)
                self.assertGreaterEqual(o["bron"]["obrazenia"], o0["bron"]["obrazenia"], "%s L%d" % (k, L))

    def test_2b_wpisy_przechodza_walidacje_stanu(self):
        los = random.Random(3)
        for _ in range(400):
            k = los.choice(list(D["klasy"]))
            s = LK.nowe(D)
            for pid in D["klasy"][k]["przedmioty"]:
                if los.random() < 0.7:
                    s["przedmioty"][pid] = {"poziom": los.randint(0, D["ulepszenie"]["maks"]), "zapas": los.randint(0, 3)}
            napis = None if los.random() < 0.3 else ",".join(p for p in D["klasy"][k]["przedmioty"] if los.random() < 0.6)
            m = LK.mod(D, k, s, LK.zalozone(D, k, s, napis))
            czysty, powod = self.LS.czysty_modyfikator(self.Ds, m)
            self.assertIsNotNone(czysty, "%s %s" % (powod, m))
            self.assertEqual(czysty, m)

    def test_2c_bez_tarczy_bez_bloku(self):
        tarcza = TARCZA_W
        s = _zestaw("wojownik", 0, True, bez=(tarcza,))
        self.assertAlmostEqual(LK.mod(D, "wojownik", s, LK.zalozone(D, "wojownik", s, None))["tarcza"], -D["blokTarczy"])
        self.assertEqual(self.bohater("wojownik", 5, s)["tarcza"]["blok"], 0)
        s2 = _zestaw("wojownik", 3)
        self.assertAlmostEqual(self.bohater("wojownik", 5, s2)["tarcza"]["blok"],
                               D["blokTarczy"] + LK.statystyki(D, tarcza, 3)["tarcza"])

    def test_2d_pelny_zestaw_klas_kosztuje_tyle_samo(self):
        sumy = {}
        for k, Kl in D["klasy"].items():
            sumy[k] = (sum(sum(D["przedmioty"][i]["koszt"]["zloto"]) for i in Kl["przedmioty"]),
                       sum(sum(D["przedmioty"][i]["koszt"]["materialy"]) for i in Kl["przedmioty"]))
        # 5.12.2026: lista startowa = przedmioty puli Lv 1 (Wojownik 7 z tarczą, Mag i Zwiadowca po 6, wagi z katalogów
        # puli — liczby robocze); pełne ulepszenie listy kosztuje klasy najwyżej 15% różnicy (dawniej 3% i 6% przy
        # zestawach ludzkich bohaterów)
        for k in sumy:
            self.assertLess(abs(sumy[k][0] - sumy["wojownik"][0]) / sumy["wojownik"][0], 0.15, sumy)
            self.assertLess(abs(sumy[k][1] - sumy["wojownik"][1]) / sumy["wojownik"][1], 0.15, sumy)

    def test_2e_pelny_zestaw_silniejszy_i_rowny(self):
        """Mała próba silnikiem: pełny zestaw +0 i najwyższy poziom dają więcej niż dziś, a klasy zostają blisko."""
        silnik = _modul("silnik", os.path.join(WALKA, "silnik.py"))
        wyniki = {}
        for k in D["klasy"]:
            for nazwa, s in (("dzis", None), ("pelny0", _zestaw(k, 0)), ("maks", _zestaw(k, D["ulepszenie"]["maks"]))):
                los = random.Random("2e-%s" % k)
                w = 0
                for i in range(240):
                    L = 8 + i % 3
                    o = self.bohater(k, L, s)
                    # D-272 (14.12.2026): sam poziom i zestaw +0 nie biją elity o poziom wyżej (0–2%), więc różnicę
                    # „dziś” kontra „+0” widać dopiero na przeciwnikach o poziom niżej (troll 8–14%)
                    r = silnik.symuluj(o, {"potwor": ("lesny_troll", "straznik_lasu")[i % 2], "poziom": L - 1},
                                       los.randrange(1, 2 ** 31 - 1))
                    w += r["wynik"] == "wygrana"
                wyniki[(k, nazwa)] = w / 240.0
        for k in D["klasy"]:
            self.assertGreater(wyniki[(k, "pelny0")], wyniki[(k, "dzis")], k)
            self.assertGreater(wyniki[(k, "maks")], wyniki[(k, "pelny0")] + 0.1, k)
        maks = [wyniki[(k, "maks")] for k in D["klasy"]]
        # 5.12.2026: lista startowa z puli Lv 1 (liczby robocze katalogów puli) — rozrzut klas do 0,15 (dawniej 0,12
        # przy zestawach ludzkich bohaterów)
        self.assertLess(max(maks) - min(maks), 0.15, wyniki)


# ------------------------------------------------------------------------------------------------ 3. lustro
def luau_logika(logika=LOGIKA):
    import atrapa_roblox as AR
    sw = AR.Swiat()
    Dl = sw.it.wykonaj(DANE_LUAU, "DaneKowala.luau")[0]
    Ll = sw.it.wykonaj(logika, "LogikaKowala.luau")[0]
    return sw, Dl, Ll


@unittest.skipIf(LM is None, "brak tools/walka/luau_mini.py — Luau nie wykonany")
class TestLustra(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sw, cls.Dl, cls.Ll = luau_logika()

    def wolaj(self, nazwa, *argi):
        w = self.sw.wolaj(self.Ll.get(nazwa), *[a if isinstance(a, LM.Tabela) else LM.do_luau(a) for a in argi])
        return [LM.z_luau(x) for x in w]

    def test_3a_przypadki_wzorcowe(self):
        ok, n, zle = self.wolaj("sprawdzPrzypadki", self.Dl)
        self.assertTrue(ok, zle)
        self.assertGreater(n, 150)

    def test_3b_losowe_wywolania(self):
        los = random.Random(11)

        def norm(v):
            return json.loads(json.dumps(v)) if v is not None else None

        def rowne(a, b):
            if isinstance(a, dict) and isinstance(b, list) and not b:
                return not a
            if isinstance(b, dict) and isinstance(a, list) and not a:
                return not b
            if isinstance(a, dict) and isinstance(b, dict):
                return set(a) == set(b) and all(rowne(a[k], b[k]) for k in a)
            if isinstance(a, list) and isinstance(b, list):
                return len(a) == len(b) and all(rowne(x, y) for x, y in zip(a, b))
            if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
                return abs(a - b) < 1e-9
            return a == b
        for _ in range(600):
            k = los.choice(list(D["klasy"]))
            ids = D["klasy"][k]["przedmioty"]
            s = LK.nowe(D)
            for pid in ids:
                if los.random() < 0.65:
                    s["przedmioty"][pid] = {"poziom": los.randint(0, D["ulepszenie"]["maks"]), "zapas": los.randint(0, 2)}
            s["materialy"] = los.randint(0, 12)
            s["bezLupu"] = los.randint(0, D["lup"]["ochrona"])
            napis = None if los.random() < 0.3 else ",".join(p for p in ids + list(D["czesci"]) if los.random() < 0.5)
            pid = los.choice(ids + ["nieznany"])
            zal = LK.zalozone(D, k, s, napis)
            self.assertTrue(rowne(norm(zal), self.wolaj("zalozone", self.Dl, k, s, napis)[0]))
            self.assertTrue(rowne(norm(LK.mod(D, k, s, zal)), self.wolaj("mod", self.Dl, k, s, zal)[0]))
            self.assertEqual(LK.stroj_do_ustawienia(D, k, s, napis), self.wolaj("strojDoUstawienia", self.Dl, k, s, napis)[0])
            self.assertEqual(LK.dostepne(D, s), self.wolaj("dostepne", self.Dl, s)[0])
            ok, w, z = LK.rozbierz(D, s, k, pid)
            wl = self.wolaj("rozbierz", self.Dl, s, k, pid)
            self.assertTrue(rowne([ok, norm(w), z], wl), (ok, w, z, wl))
            ok, w, z = LK.plan_ulepszenia(D, s, k, pid)
            wl = self.wolaj("planUlepszenia", self.Dl, s, k, pid)
            self.assertTrue(rowne([ok, norm(w), z], wl), (ok, w, z, wl))
            rg = los.choice(["zwykly", "rzadki", "straznik"])
            l1, l2 = los.random(), los.random()
            w, lup = LK.lup(D, s, k, rg, l1, l2)
            wl = self.wolaj("lup", self.Dl, s, k, rg, l1, l2)
            self.assertTrue(rowne(norm(w), wl[0]) and rowne(norm(lup), wl[1] if len(wl) > 1 else None), (w, lup, wl))
            zl = los.randint(0, 2000)
            self.assertTrue(rowne(norm(LK.widok(D, s, k, zal, zl, "Broń 30")),
                                  self.wolaj("widok", self.Dl, s, k, zal, zl, "Broń 30")[0]))
            r = los.choice([0, 1, 2, 3, 4, 5, 6, 7, 9, -1])
            self.assertEqual(LK.ranga(D, r), self.wolaj("ranga", self.Dl, r)[0])

    def test_3d_losowe_wywolania_z_kupionymi(self):
        """D-106: te same funkcje na danych gracza z przedmiotami wszystkich stopni + kupno, oferta, reguła zakładania."""
        los = random.Random(23)

        def norm(v):
            return json.loads(json.dumps(v)) if v is not None else None
        for _ in range(250):
            k = los.choice(list(D["klasy"]))
            ids = D["klasy"][k]["wszystkie"]
            s = LK.nowe(D)
            for pid in ids:
                if los.random() < 0.4:
                    s["przedmioty"][pid] = {"poziom": los.randint(0, D["ulepszenie"]["maks"]), "zapas": los.randint(0, 1)}
            s["materialy"] = los.randint(0, 12)
            czesci = [c for c, cal in D["czesci"].items() if D["przedmioty"][cal]["klasa"] == k]
            napis = None if los.random() < 0.3 else ",".join(p for p in ids + czesci if los.random() < 0.35)
            zal = LK.zalozone(D, k, s, napis)
            self.assertEqual(len(zal), len({D["przedmioty"][i]["slot"] for i in zal}), "jeden przedmiot na slot")
            self.assertEqual(norm(zal) or {}, self.wolaj("zalozone", self.Dl, k, s, napis)[0] or {})
            ml = self.wolaj("mod", self.Dl, k, s, zal)[0]
            self.assertEqual(json.dumps(norm(LK.mod(D, k, s, zal)) or {}, sort_keys=True), json.dumps(ml or {}, sort_keys=True))
            self.assertEqual(LK.stroj_do_ustawienia(D, k, s, napis), self.wolaj("strojDoUstawienia", self.Dl, k, s, napis)[0])
            self.assertEqual(LK.dostepne(D, s), self.wolaj("dostepne", self.Dl, s)[0])
            zl, poziom = los.randint(0, 3000), los.randint(1, 30)
            self.assertEqual(LK.mozna_ulepszyc(D, k, s, zl), self.wolaj("moznaUlepszyc", self.Dl, k, s, zl)[0])
            self.assertEqual(norm(LK.widok(D, s, k, zal, zl, "")), self.wolaj("widok", self.Dl, s, k, zal, zl, "")[0])
            self.assertEqual(norm(LK.oferta(D, s, k, poziom, zl, zal)), self.wolaj("oferta", self.Dl, s, k, poziom, zl, zal)[0])
            self.assertEqual(LK.stac_na(D, s, k, poziom, zl), self.wolaj("stacNa", self.Dl, s, k, poziom, zl)[0])
            pid = los.choice(ids + czesci + ["nieznany", los.choice(D["kolejnosc"])])
            ok, w, info = LK.kup(D, s, k, poziom, zl, pid)
            wl = self.wolaj("kup", self.Dl, s, k, poziom, zl, pid)
            self.assertEqual([ok, norm(w), norm(info)], wl, pid)
            if ok:
                self.assertEqual(w["przedmioty"][pid], {"poziom": 0, "zapas": 0})
                self.assertEqual(len(w["przedmioty"]), len(s["przedmioty"]) + 1)
            x = los.choice(ids)
            self.assertEqual(LK.czy_zalozyc(D, zal, x), self.wolaj("czyZalozyc", self.Dl, zal, x)[0])
            self.assertEqual(LK.stroj_z_przedmiotem(D, napis, x), self.wolaj("strojZPrzedmiotem", self.Dl, napis, x)[0])
            po = LK.zalozone(D, k, dict(s, przedmioty=dict(s["przedmioty"], **{x: {"poziom": 0, "zapas": 0}})),
                             LK.stroj_z_przedmiotem(D, napis, x))
            self.assertIn(x, po, "założony ręcznie przedmiot liczy się w swoim slocie")

    def test_3c_zepsute_wersje_wykryte(self):
        zepsute = [
            ("w.materialy += zysk", "w.materialy += zysk + 1"),                       # rozbiórka daje za dużo
            ("K.zloto[poziom + 1]", "K.zloto[poziom]"),                                # koszt o poziom za tani
            ("suma.tarcza = (suma.tarcza or 0) - D.blokTarczy", "suma.tarcza = (suma.tarcza or 0)"),  # tarcza za darmo
            ('return false, "za_malo_zlota", P.cena - zloto', 'return false, "za_malo_zlota", P.cena'),  # zła brakująca kwota
            ("return Z.nrStopnia < P.nrStopnia", "return Z.nrStopnia > P.nrStopnia"),       # reguła zakładania na odwrót
        ]
        for stare, nowe in zepsute:
            self.assertEqual(LOGIKA.count(stare), 1, stare)
            sw, Dl, Ll = luau_logika(LOGIKA.replace(stare, nowe))
            try:
                w = sw.wolaj(Ll.get("sprawdzPrzypadki"), Dl)
                ok = w[0]
            except Exception:  # noqa: BLE001 — błąd wykonania też jest wykryciem
                ok = False
            self.assertFalse(ok, "zepsuta logika przeszła: %s" % nowe)


# ------------------------------------------------------------------------------------------------ 4. rig kowala
def rig_kowala():
    import atrapa_roblox as AR
    sw = AR.Swiat()
    return LM.z_luau(sw.it.wykonaj(czytaj(ZRODLA, "RigKowal.luau"), "RigKowal.luau")[0])


def _obr(rx, ry, rz):
    from swiat.biblioteka.scena import macierz_obrotu
    return macierz_obrotu(math.degrees(rx), math.degrees(ry), math.degrees(rz))


def _mul(a, b):
    from swiat.biblioteka.scena import mnoz, razy_wektor
    v = razy_wektor(a[0], b[1])
    return (mnoz(a[0], b[0]), tuple(a[1][i] + v[i] for i in range(3)))


def _inv(a):
    from swiat.biblioteka.scena import razy_wektor
    Rt = tuple(tuple(a[0][j][i] for j in range(3)) for i in range(3))
    t = razy_wektor(Rt, a[1])
    return (Rt, (-t[0], -t[1], -t[2]))


I3 = ((1, 0, 0), (0, 1, 0), (0, 0, 1))


def poza_rigu(R, klip, f):
    """Ramki kości rigu w klatce f klipu (jak RigKowala: C0 · Transform · C1⁻¹, korzeń w hrp)."""
    kl = R["klipy"][klip]
    wiersz = kl["klatki"][f]
    tr = {}
    for j, ki in enumerate(kl["kosci"]):
        o = j * 6
        tr[ki] = (_obr(wiersz[o + 3], wiersz[o + 4], wiersz[o + 5]), (wiersz[o], wiersz[o + 1], wiersz[o + 2]))
    hrp = tuple(R["hrp"])
    kosci = {0: (I3, hrp)}
    for i, k in enumerate(R["kosci"], 1):
        rodzic, staw, srodek = k[1], k[2:5], k[5:8]
        srp = hrp if rodzic == 0 else tuple(R["kosci"][rodzic - 1][5:8])
        C0 = (I3, tuple(staw[a] - srp[a] for a in range(3)))
        C1 = (I3, tuple(staw[a] - srodek[a] for a in range(3)))
        kosci[i] = _mul(_mul(_mul(kosci[rodzic], C0), tr.get(i, (I3, (0, 0, 0)))), _inv(C1))
    return kosci


def czesci_w_pozie(R, kosci):
    w = []
    for c in R["czesci"]:
        ib = c[0]
        spoczynek = (I3, tuple(R["kosci"][ib - 1][5:8]))
        pr = (_obr(c[6], c[7], c[8]), tuple(c[3:6]))
        w.append((c[2], _mul(kosci[ib], _mul(_inv(spoczynek), pr)), c[9:12]))
    return w


class TestRigu(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.R = rig_kowala()

    def test_4a_klipy_i_nic_pod_ziemia(self):
        for klip in ("spoczynek", "kucie", "radosc"):
            self.assertIn(klip, self.R["klipy"])
            for f in range(len(self.R["klipy"][klip]["klatki"])):
                for nazwa, (Rm, t), s in czesci_w_pozie(self.R, poza_rigu(self.R, klip, f)):
                    pol = sum(abs(Rm[1][i]) * s[i] for i in range(3)) / 2
                    self.assertGreater(t[1] - pol, -0.06, "%s %s kl.%d" % (klip, nazwa, f))

    def test_4b_mlot_trafia_w_kowadlo(self):
        kl = self.R["klipy"]["kucie"]
        f = round(14 / (30 / (len(kl["klatki"]) - 1)))       # klatka 14 modelu (uderzenie) w próbkach co 2.
        twarz = next(t for n, (_r, t), _s in czesci_w_pozie(self.R, poza_rigu(self.R, "kucie", f)) if n == "Obuch twarz")
        kz = D["kuznia"]
        a = math.radians(kz["kowalRy"])
        x = kz["kowal"][0] + math.cos(a) * twarz[0] + math.sin(a) * twarz[2]
        z = kz["kowal"][2] - math.sin(a) * twarz[0] + math.cos(a) * twarz[2]
        y = kz["kowal"][1] + twarz[1]
        # 30.11.2026: kowadło stoi w kuźni mapy bazaru (części mapy), dawniej w scenie tego pakietu
        blat = next((c for c in SCENA.czesci if c[14] == "Kowadło blat"), None) or next(
            c for c in DANE._czesci_kuzni_mapy(DANE.ustawienia()["kuznia"]) if c[14] == "Kowadło blat")
        R = _obr(blat[5], blat[6], blat[7])
        lok = [sum(R[j][i] * ((x, y, z)[j] - blat[2 + j]) for j in range(3)) for i in range(3)]
        self.assertLess(abs(lok[0]), blat[8] / 2 + 0.1, "młot obok kowadła (wzdłuż): %s" % lok)
        self.assertLess(abs(lok[2]), blat[10] / 2 + 0.15, "młot obok kowadła (w poprzek): %s" % lok)
        self.assertLess(abs(lok[1]), 0.5, "młot nad / pod blatem: %s" % lok)


# ------------------------------------------------------------------------------------------------ 5. serwery w atrapie
class _Wywolanie:
    def __init__(self, sw, inst):
        self.sw, self.inst = sw, inst

    def __call__(self, _s, *argi):
        fn = self.inst.t.get("OnInvoke")
        if fn is None:
            return None
        w = self.sw.wolaj(fn, *argi)
        return w[0] if w else None


class SerweryOffline:
    """Prawdziwe SerwerKowala, SerwerStanu i SerwerStrojow w jednym interpreterze z atrapą Roblox (sama atrapa, bez
    testów — używają jej też testy sklepu swiat/sklep_proba)."""

    def uruchom(self, stan_gracza=True, stroje=True, zloto=0, klasa="Warrior", lup_z_walk=False):
        """lup_z_walk=True: przełącznik lup.wlaczony włączony na próbę (od 2.01.2027 w grze jest wyłączony, D-380)."""
        import atrapa_roblox as AR
        self.AR = AR
        self.dane_luau = DANE_LUAU
        if lup_z_walk:
            self.assertEqual(DANE_LUAU.count("\t\twlaczony = false,"), 1)
            self.dane_luau = DANE_LUAU.replace("\t\twlaczony = false,", "\t\twlaczony = true,")
        sw = AR.Swiat()
        g = sw.it.globalne.z
        g["task"].set("wait", lambda *a: None)
        self.losy = []
        losy = LM.Tabela()

        def nowy(*_):
            t = LM.Tabela()
            t.set("NextNumber", lambda _s: self.losy.pop(0) if self.losy else 0.99)
            return t
        losy.set("new", nowy)
        g["Random"] = losy
        bit = LM.Tabela()
        bit.set("band", lambda a, b: float(int(a) & int(b)))
        g["bit32"] = bit
        self.sw = sw
        self.gracz = self.nowy_gracz({"Level": 1, "XP": 0, "Gold": zloto, "Gems": 0, "Class": klasa})
        if stan_gracza:
            self.stan_gracza()
        if stroje:
            self.przymierzalnia()
        self.kontener_kowala()
        return sw

    def nowy_gracz(self, atrybuty):
        AR = self.AR
        gr = AR.Inst(self.sw, "Gracz1", "Player")
        zmiana = AR.Zdarzenie(self.sw)
        gr.t.set("AttributeChanged", zmiana.t)
        stara = gr.ustaw

        def ustaw(n, v):
            przed = gr.atrybuty.get(n)
            stara(n, v)
            if przed != gr.atrybuty.get(n):
                zmiana.odpal(n)
        gr.ustaw = ustaw
        gr.t.set("GetAttributes", lambda _s: LM.do_luau(dict(gr.atrybuty)))
        for k, v in atrybuty.items():
            gr.ustaw(k, v)
        self.sw.players.dodaj(gr)
        return gr

    def _potomkowie(self, inst):
        w = []
        for d in inst.dzieci:
            w.append(d.t)
            w += self._potomkowie(d)
        return w

    def _skrypt(self, kontener, tekst, nazwa):
        s = LM.Tabela()
        s.set("Parent", kontener.t)
        self.sw.it.globalne.z["script"] = s
        self.sw.it.wykonaj(tekst, nazwa)

    def stan_gracza(self):
        AR = self.AR
        ZBS = _modul("zbuduj_stanu_test_kowala", os.path.join(STAN, "zbuduj.py"))
        k, inne = AR.kontener_stanu(self.sw, {"DaneStanu": czytaj(STAN, "zrodla", "DaneStanu.luau"),
                                              "LogikaStanu": czytaj(STAN, "zrodla", "LogikaStanu.luau")}, ZBS.INNE)
        for o in inne.values():
            if o.klasa == "BindableFunction":
                o.t.set("Invoke", _Wywolanie(self.sw, o))
        if not self.sw.replicated.dziecko("Shared"):
            shared = AR.Inst(self.sw, "Shared", "Folder", self.sw.replicated)
            self.sw.modul(shared, "ClassData", wartosc=LM.do_luau({"Classes": []}))
        self.kstan, self.inne = k, inne
        self.sw.it.wykonaj(czytaj(STAN, "zrodla", "SerwerStanu.server.luau"), "SerwerStanu.server.luau")

    def przymierzalnia(self):
        AR = self.AR
        k = AR.Inst(self.sw, "StrojeProba", "Folder", self.sw.workspace)
        k.ustaw("Wygenerowane", True)
        f = {n: AR.Inst(self.sw, n, "Folder", k) for n in ("Moduly", "Zdalne", "Sygnaly")}
        self.sw.modul(f["Moduly"], "DaneStrojow", czytaj(STROJE, "zrodla", "DaneStrojow.luau"))
        self.sw.modul(f["Moduly"], "LogikaStrojow", czytaj(STROJE, "zrodla", "LogikaStrojow.luau"))
        # moduły stopni przymierzalni (D-106: DaneStrojowLas / Bagno / Dzungla) — scala je sam DaneStrojow
        for plik in sorted(glob.glob(os.path.join(STROJE, "zrodla", "DaneStrojow?*.luau"))):
            self.sw.modul(f["Moduly"], os.path.basename(plik)[:-len(".luau")], czytaj(plik))
        self.zmien = AR.Inst(self.sw, "ZmienStroj", "RemoteFunction", f["Zdalne"])
        st = AR.Inst(self.sw, "SterowanieSerwera", "BindableFunction", f["Sygnaly"])
        st.t.set("Invoke", _Wywolanie(self.sw, st))
        k.t.set("GetDescendants", lambda _s: AR.lista(self._potomkowie(k)))
        self.kstroje = k
        self._skrypt(k, czytaj(STROJE, "zrodla", "SerwerStrojow.server.luau"), "SerwerStrojow.server.luau")

    def kontener_kowala(self):
        AR = self.AR
        kp = AR.Inst(self.sw, "KowalProba", "Folder", self.sw.workspace)
        kp.ustaw("Wygenerowane", True)
        f = {n: AR.Inst(self.sw, n, "Folder", kp) for n in ("Moduly", "Zdalne", "Sygnaly", "Kuznia")}
        self.sw.modul(f["Moduly"], "DaneKowala", getattr(self, "dane_luau", DANE_LUAU))
        self.sw.modul(f["Moduly"], "LogikaKowala", LOGIKA)
        self.kuznia = AR.Inst(self.sw, "Kuznia", "RemoteFunction", f["Zdalne"])
        self.ev = AR.Inst(self.sw, "ZdarzeniaKowala", "RemoteEvent", f["Zdalne"])
        self.ev.t.set("FireClient", lambda _s, gracz, *a: self.sw.do_klienta.append((gracz, [AR.py(x) for x in a])))
        self.ster = AR.Inst(self.sw, "SterowanieSerwera", "BindableFunction", f["Sygnaly"])
        AR.Inst(self.sw, "SterowanieKlienta", "BindableFunction", f["Sygnaly"])
        self.sklep_f = AR.Inst(self.sw, "Sklep", "BindableFunction", f["Sygnaly"])
        self.sklep_f.t.set("Invoke", _Wywolanie(self.sw, self.sklep_f))
        e = AR.Inst(self.sw, "E", "BasePart", f["Kuznia"])
        self.pp = AR.Inst(self.sw, "Podpowiedz", "ProximityPrompt", e)
        self.pp.t.set("Enabled", False)
        self.pp.ustaw("Akcja", "kowal")
        kp.t.set("GetDescendants", lambda _s: AR.lista(self._potomkowie(kp)))
        self.kp = kp
        self._skrypt(kp, SERWER, "SerwerKowala.server.luau")

    # --- pomocnicze
    def atr(self, n, gr=None):
        v = (gr or self.gracz).atrybuty.get(n)
        return int(v) if isinstance(v, float) and v == int(v) else v

    def hak(self, *argi):
        w = self.sw.wolaj(self.ster.t.get("OnInvoke"), *[a if isinstance(a, LM.Tabela) else LM.do_luau(a) for a in argi])
        return LM.z_luau(w[0]) if w else None

    def kuznia_(self, akcja, pid=None, czas=1.0):
        self.sw.krok(czas)
        w = self.sw.wolaj(self.kuznia.t.get("OnServerInvoke"), self.gracz.t, akcja, pid)
        return LM.z_luau(w[0]) if w else None

    def stroj(self, akcja, klasa, arg=None):
        self.sw.krok(1.0)
        w = self.sw.wolaj(self.zmien.t.get("OnServerInvoke"), self.gracz.t, akcja, klasa, arg)
        return LM.z_luau(w[0]) if w else None

    def mody(self):
        f = self.inne["Modyfikatory"]
        w = self.sw.wolaj(f.t.get("OnInvoke"), "czytaj", self.gracz.t)
        return LM.z_luau(w[0])

    def bohater_stanu(self):
        f = self.inne["Bohater"]
        w = self.sw.wolaj(f.t.get("OnInvoke"), self.gracz.t)
        return LM.z_luau(w[0])

    def postaw(self, x=None, z=None):
        AR = self.AR
        e = D["kuznia"]["e"]
        postac = AR.Inst(self.sw, "Postac", "Model")
        hrp = AR.Inst(self.sw, "HumanoidRootPart", "BasePart", postac)
        hrp.t.set("Position", LM.do_luau({"X": e[0] + 1 if x is None else x, "Y": 3, "Z": e[2] + 1 if z is None else z}))
        self.gracz.t.set("Character", postac.t)

    def od_serwera(self, polecenie):
        return [a for _g, a in self.sw.do_klienta if a and a[0] == polecenie]

    def wygrana(self, tokeny=1, kraina="las"):
        n = (self.atr("TokenyKrainy_" + kraina) or 0) + tokeny
        self.gracz.ustaw("TokenyKrainy_" + kraina, float(n))

    def sklep(self, polecenie, pid=None):
        w = self.sw.wolaj(self.sklep_f.t.get("OnInvoke"), polecenie, self.gracz.t, pid)
        return LM.z_luau(w[0]) if w else None


@unittest.skipIf(LM is None, "brak tools/walka/luau_mini.py — Luau nie wykonany")
class TestSerweraOffline(SerweryOffline, unittest.TestCase):
    # --- testy
    def test_5a_start_podstawowy_zestaw_jak_dzis(self):
        self.uruchom()
        self.assertEqual(self.kp.atrybuty.get("SerwerKowalaGotowy"), True)
        n = sum(len(v) for v in D["przypadki"].values())
        self.assertTrue(str(self.kp.atrybuty.get("ZgodnoscLogikiKowala")).startswith("OK"))
        self.assertTrue(self.pp.t.get("Enabled"))
        self.assertEqual(self.kp.atrybuty.get("StanGraczaPodlaczony"), True)
        podst = D["klasy"]["wojownik"]["podstawowe"]
        self.assertEqual(self.atr("KowalDostepne"), ",".join(p for p in D["kolejnosc"] if p in podst))
        self.assertEqual(self.atr("KowalMaterialy"), 0)
        stroj = self.atr("StrojProba_wojownik")
        self.assertIsNotNone(stroj)
        for p in podst:
            self.assertIn(p, stroj.split(","))
        m = self.mody()
        self.assertIn("kowal", m["zrodla"])
        # 5.12.2026: podstawowy zestaw z puli Lv 1 (Miecz ze Sztachety, Wieko Beczki, zbroja Podwórkowa);
        # etap 2 balansu (11.12.2026): premia Broń katalogu ×5 — broń Lv 1 daje +5
        # D-272 (14.12.2026): złożenie w stanie gracza ma wpis kowala × mnożnik sprzętu (2,5): broń 5 → 12,5
        self.assertEqual(m["bron"], X_SPRZETU * sum(D["przedmioty"][p]["baza"].get("bron", 0) for p in podst))
        # 14.12.2026 (Karol: „pierwszy item po pierwszym forge'u”): zestaw pusty — start bez broni (było 12,5)
        self.assertEqual(m["bron"], 0)
        # 14.12.2026 (playtest #30): bez tarczy na start — wpis kowala zdejmuje blok tarczy ze wzoru
        self.assertAlmostEqual(m["tarcza"], -D["blokTarczy"])
        self.assertEqual(self.bohater_stanu()["tarcza"]["blok"], 0)
        self.assertEqual(self.sw.ostrzezenia, [])
        self.assertGreater(n, 100)

    def test_5m_zapis_postepu_czeka_na_wczytanie_profilu(self):
        # D-110 (19.11.2026): StanGracza wczytuje profil po wejściu (atrybut gracza StanGraczaWczytany = false do końca,
        # DanePakietu "czytaj" daje wtedy nil); kowal odkłada swój stan i po wczytaniu bierze dane z profilu — inaczej
        # wziąłby gracza za nowego i pierwsza zmiana nadpisałaby zapisane przedmioty
        self.uruchom()
        przed = self.hak("stan", self.gracz.t)["dane"]
        pid = next(p for p in D["klasy"]["wojownik"]["przedmioty"] if not D["przedmioty"][p]["podstawowy"])
        self.hak("daj", self.gracz.t, pid)
        self.assertIn(pid, self.atr("KowalDostepne").split(","))
        # „wczytany profil” bez pid (pamięć kowala go ma): ustawiamy go, zanim zacznie się wczytywanie
        f = self.inne["DanePakietu"]
        w = self.sw.wolaj(f.t.get("OnInvoke"), "zapisz", self.gracz.t, D["stan"]["pakiet"], LM.do_luau(przed))
        self.assertEqual(LM.z_luau(w[0]), {"ok": True})
        self.gracz.ustaw("StanGraczaWczytany", False)
        self.assertEqual(self.kuznia_("widok")["powod"], "brak_stanu", "w trakcie wczytywania kuźnia czeka")
        self.wygrana(1)  # łup w trakcie wczytywania: kowal nic nie pisze
        self.gracz.ustaw("StanGraczaWczytany", True)
        self.assertNotIn(pid, self.atr("KowalDostepne").split(","), "po wczytaniu dane z profilu, nie z pamięci")
        self.assertEqual(self.hak("stan", self.gracz.t)["dane"], przed)
        self.assertTrue(self.kuznia_("widok")["ok"])
        self.assertEqual([o for o in self.sw.ostrzezenia if "odrzucon" in o], [])

    def test_5n_stare_przedmioty_w_zapisie(self):
        """5.12.2026 (czystka starych broni): profil z dawnymi przedmiotami (ludzki Rycerz, stopnie D-106) i dawnym
        strojem wczytuje się bez błędu — dawne id zamienione na odpowiedniki tej samej klasy i slotu (poziom ulepszenia
        zostaje, zapasy się sumują), bez odpowiednika pominięte z ostrzeżeniem; zapis od razu przepisany."""
        self.uruchom()
        f = self.inne["DanePakietu"]
        stare = {"wersja": 1, "materialy": 9, "bezLupu": 0, "klasy": {"wojownik": True},
                 "przedmioty": {"rycerz_miecz": {"poziom": 3, "zapas": 1}, "rycerz_tarcza": {"poziom": 1, "zapas": 0},
                                "rycerz_zbroja": {"poziom": 2, "zapas": 0}, "rycerz_bagno_miecz": {"poziom": 4, "zapas": 2},
                                "zwiadowca_luk": {"poziom": 5, "zapas": 0}}}
        w = self.sw.wolaj(f.t.get("OnInvoke"), "zapisz", self.gracz.t, D["stan"]["pakiet"], LM.do_luau(stare))
        self.assertEqual(LM.z_luau(w[0]), {"ok": True})
        self.gracz.ustaw("StanGraczaWczytany", False)
        self.gracz.ustaw("StanGraczaWczytany", True)
        # 6.12.2026 (D-240): dawny strój ustawiany PO wczytaniu dawnego zapisu — świeży gracz z uruchom() ma w zestawie
        # podstawowym Kamień na Kijku, a nie miecz, więc ustawiony wcześniej strój straciłby broń, zanim zapis się wczyta
        self.gracz.ustaw("StrojProba_wojownik", "rycerz_miecz,rycerz_tarcza,rycerz_zbroja,rycerz_nogawice")
        dane = self.hak("stan", self.gracz.t)["dane"]
        # 16.12.2026 (D-285): Komarza Szpada (L15) jest teraz Rare, a zamiennik to zwykły przedmiot — Miecz z Huby (L13)
        self.assertEqual(dane["przedmioty"], {
            "kot_rycerz_podworkowy_miecz": {"poziom": 3, "zapas": 1}, "tarcza_wieko_beczki": {"poziom": 1, "zapas": 0},
            "kot_rycerz_podworkowy_zbroja": {"poziom": 2, "zapas": 0}, "bagno_miecz_z_huby": {"poziom": 4, "zapas": 2}})
        self.assertEqual(dane["materialy"], 9)
        w = self.sw.wolaj(f.t.get("OnInvoke"), "czytaj", self.gracz.t, D["stan"]["pakiet"])
        self.assertEqual(LM.z_luau(w[0])["przedmioty"], dane["przedmioty"], "przepisany zapis od razu w profilu")
        stroj = self.atr("StrojProba_wojownik").split(",")
        for p in ("kot_rycerz_podworkowy_miecz", "tarcza_wieko_beczki", "kot_rycerz_podworkowy_zbroja"):
            self.assertIn(p, stroj)
        self.assertFalse([p for p in stroj if p.startswith("rycerz_")], stroj)
        self.assertEqual([o for o in self.sw.ostrzezenia if "zwiadowca_luk" in o and "pominięty" in o].__len__(), 1)
        self.assertEqual([o for o in self.sw.ostrzezenia if "odrzucon" in o], [])
        self.assertTrue(self.kuznia_("widok")["ok"])
        oferta = self.sklep("oferta")
        self.assertTrue(oferta["ok"], oferta)

    def test_5b_lup_z_tokenow_nowy_przedmiot_zalozony(self):
        self.uruchom(lup_z_walk=True)
        przed = self.bohater_stanu()
        self.losy = [0.0, 0.5]                       # szansa trafiona, przedmiot ze środka listy klasy
        self.wygrana(1)
        lista = D["klasy"]["wojownik"]["przedmioty"]
        pid = lista[int(0.5 * len(lista))]
        self.assertFalse(D["przedmioty"][pid]["podstawowy"], pid)
        st = self.hak("stan", self.gracz.t)
        self.assertIn(pid, st["dane"]["przedmioty"])
        self.assertIn(pid, self.atr("StrojProba_wojownik").split(","), "nowy przedmiot od razu założony")
        self.assertIn(pid, self.atr("KowalDostepne").split(","))
        lup = self.od_serwera("lup")
        # zdarzenie "lup", nazwa, nowy, zalozony, rybki (SerwerKowala, nagłówek) — nowy przedmiot od razu założony
        self.assertEqual(lup[-1], ["lup", D["przedmioty"][pid]["nazwa"], True, True, 0])
        po = self.bohater_stanu()
        self.assertNotEqual(przed, po, "przedmiot z łupu zmienia bohatera walki")
        # wygrana bez trafienia: licznik ochrony rośnie, nic nie wypada
        self.losy = [0.99, 0.0]
        self.wygrana(2)
        self.assertEqual(self.hak("stan", self.gracz.t)["dane"]["bezLupu"], 1)
        # przyrost spoza zakresu (wczytanie / zbiór walk) — bez losowania
        self.losy = [0.0, 0.0]
        self.wygrana(40)
        self.assertEqual(self.hak("stan", self.gracz.t)["dane"]["bezLupu"], 1)
        self.assertEqual(len(self.od_serwera("lup")), 1)

    def test_5c_rozbiorka_i_zasieg(self):
        self.uruchom(lup_z_walk=True)
        # przedmiot z listy łupu, który gracz już ma (tarcza z zestawu podstawowego; od D-240 bronią startową jest
        # Kamień na Kijku spoza łupu, więc pierwszy na liście Miecz ze Sztachety nie jest posiadany) → zapas
        lista = D["klasy"]["wojownik"]["przedmioty"]
        # 14.12.2026 (playtest #30): zestaw podstawowy bez tarczy — gracz dostaje ją najpierw z haczyka „daj”
        miecz = TARCZA_W
        self.assertTrue(self.hak("daj", self.gracz.t, miecz)["ok"])
        self.losy = [0.0, (lista.index(miecz) + 0.5) / len(lista)]
        self.wygrana(1)
        self.assertEqual(self.od_serwera("lup")[-1][2], False)
        self.assertEqual(self.atr("KowalZapasy"), 1)
        r = self.kuznia_("rozbierz", miecz)
        self.assertEqual(r["powod"], "daleko", "bez postaci przy kowalu")
        self.postaw(D["kuznia"]["e"][0] + 30, D["kuznia"]["e"][2])
        self.assertEqual(self.kuznia_("rozbierz", miecz)["powod"], "daleko")
        self.postaw()
        r = self.kuznia_("rozbierz", miecz)
        self.assertTrue(r["ok"], r)
        self.assertEqual(self.atr("KowalMaterialy"), D["rozbiorka"]["materialy"])
        self.assertEqual(self.atr("KowalZapasy"), 0)
        self.assertEqual(self.kuznia_("rozbierz", miecz)["powod"], "brak_zapasu")
        self.assertEqual(self.kuznia_("rozbierz", "kot_mag_kostur")["powod"], "nieznany_przedmiot", "przedmiot innej klasy")
        self.assertEqual(self.kuznia_("cos")["powod"], "zla_akcja")
        self.assertEqual(self.kuznia_("rozbierz", "x" * 80)["powod"], "zly_argument")

    def _nagroda(self, pid):
        """Nagroda „przedmiot” mistrza gier (src/server/MistrzGier.server.luau → haczyk „lup”)."""
        lista = D["klasy"]["wojownik"]["przedmioty"]
        return self.hak("lup", self.gracz.t, "zwykly", (lista.index(pid) + 0.5) / len(lista))

    def test_5r_z_potworow_nie_wypadaja_przedmioty(self):
        """Karol 2.01.2027 (D-380): lup.wlaczony = false — wygrana (też strażnik, też po ochronie) nie losuje przedmiotu."""
        self.assertIs(D["lup"]["wlaczony"], False)
        self.uruchom()
        for _ in range(D["lup"]["ochrona"] + 2):
            self.losy = [0.0, 0.5]
            self.wygrana(6)
        self.assertEqual(self.od_serwera("lup"), [])
        dane = self.hak("stan", self.gracz.t)["dane"]
        self.assertEqual((dane["bezLupu"], [p for p in dane["przedmioty"] if not D["przedmioty"][p]["podstawowy"]]), (0, []))
        # nagroda „przedmiot” mistrza gier działa dalej
        self.assertTrue(self._nagroda(TARCZA_W)["ok"])
        self.assertEqual(self.od_serwera("lup")[-1], ["lup", D["przedmioty"][TARCZA_W]["nazwa"], True, True, 0])

    def test_5o_powtorzona_nagroda_to_od_razu_rybki(self):
        """Karol 2.01.2027 (uwagi graczy: „łup nie dodaje się do EQ”): nagroda, którą gracz już ma, zamienia się na Rybki —
        cena sprzedaży sztuki (ćwierć ceny sklepu), wypłata przez StanGracza; dawny zapas z profilu zostaje nietknięty."""
        self.uruchom(zloto=100)
        pid = TARCZA_W
        cena = max(1, int(D["przedmioty"][pid]["cena"] * 0.25))
        self._nagroda(pid)                                       # pierwsza sztuka: nowy przedmiot, bez Rybek
        self.assertEqual(self.od_serwera("lup")[-1], ["lup", D["przedmioty"][pid]["nazwa"], True, True, 0])
        self.assertEqual(self.atr("Gold"), 100)
        w = self._nagroda(pid)                                   # druga: Rybki, bez zapasu
        self.assertEqual((w["ok"], w["lup"]["nowy"], w["lup"]["rybki"]), (True, False, cena))
        self.assertEqual(self.od_serwera("lup")[-1], ["lup", D["przedmioty"][pid]["nazwa"], False, False, cena])
        self.assertEqual(self.atr("Gold"), 100 + cena)
        self.assertEqual(self.atr("KowalZapasy"), 0)
        dane = self.hak("stan", self.gracz.t)["dane"]
        self.assertEqual(dane["przedmioty"][pid], {"poziom": 0, "zapas": 0})
        self.assertEqual(dane["bezLupu"], 0)
        self.assertTrue(self.kp.atrybuty["OstatniLup"].endswith(":%s:rybki" % pid), self.kp.atrybuty["OstatniLup"])
        self.assertEqual(self.kstan.atrybuty["OstatniPrzychod"], "Gracz1:Kuznia:duplikat_kowala:+%dz" % cena)
        # ta sama kwota, którą ekwipunek pokazuje na guziku SELL
        oferta = {o["id"]: o for o in self.sklep("oferta")["oferta"]}
        self.assertEqual(oferta[pid]["cenaSprzedazy"], cena)
        # zapas z dawnego profilu (tu z haczyka „daj”) zostaje i dalej liczy się przy sprzedaży
        self.assertTrue(self.hak("daj", self.gracz.t, pid)["ok"])
        self._nagroda(pid)
        self.assertEqual(self.atr("KowalZapasy"), 1)
        self.assertEqual(self.atr("Gold"), 100 + 2 * cena)
        oferta = {o["id"]: o for o in self.sklep("oferta")["oferta"]}
        self.assertEqual(oferta[pid]["cenaSprzedazy"], 2 * cena)

    def test_5p_odmowa_wyplaty_daje_zapas(self):
        """Poradnik (sprzedaż zablokowana) albo odmowa stanu gracza: powtórzony przedmiot nie przepada — idzie do zapasu."""
        self.uruchom(zloto=100)
        pid = TARCZA_W
        self.assertTrue(self.hak("daj", self.gracz.t, pid)["ok"])
        self.gracz.ustaw("PoradnikTrwa", True)                   # nagroda mistrza gier w poradniku idzie haczykiem „lup”
        self.assertTrue(self._nagroda(pid)["ok"])
        self.assertEqual(self.od_serwera("lup")[-1][2:], [False, False, 0])
        self.assertEqual((self.atr("Gold"), self.atr("KowalZapasy")), (100, 1))
        self.gracz.ustaw("PoradnikTrwa", None)
        pety = self.inne["Pety"]
        stare = pety.t.get("OnInvoke")
        pety.t.set("OnInvoke", lambda *_a: LM.do_luau({"ok": False, "powod": "proba"}))
        self.assertTrue(self._nagroda(pid)["ok"])
        self.assertEqual((self.atr("Gold"), self.atr("KowalZapasy")), (100, 2))
        pety.t.set("OnInvoke", stare)
        self.assertTrue(self._nagroda(pid)["ok"])
        self.assertGreater(self.atr("Gold"), 100)
        self.assertEqual(self.atr("KowalZapasy"), 2)

    def test_5d_ulepszenie_zloto_i_materialy(self):
        self.uruchom(zloto=0)
        # 14.12.2026: zestaw podstawowy pusty — broń do ulepszenia gracz dostaje haczykiem „daj” i zakłada w przymierzalni
        miecz = next(i for i in D["klasy"]["wojownik"]["przedmioty"] if D["przedmioty"][i]["slot"] == "Weapon")
        self.assertTrue(self.hak("daj", self.gracz.t, miecz)["ok"])
        self.assertTrue(self.stroj("zaloz", "wojownik", miecz)["ok"])
        self.postaw()
        k = LK.koszt(D, miecz, 0)
        r = self.kuznia_("ulepsz", miecz)
        self.assertEqual(r["powod"], "za_malo_materialow")
        self.assertEqual(self.atr("Gold"), 0)
        self.assertEqual(self.hak("materialy", self.gracz.t, 5)["ok"], True)
        r = self.kuznia_("ulepsz", miecz)
        self.assertEqual(r["powod"], "za_malo_zlota", r)
        self.assertIn(str(k["zloto"]), r["tekst"])
        self.assertEqual(self.atr("Gold"), 0, "Złoto nigdy poniżej zera")
        self.assertEqual(self.atr("KowalMaterialy"), 5, "odmowa niczego nie zabiera")
        self.assertEqual(self.atr("KowalMoznaUlepszyc"), False, "bez Złota — wskazówka nie kusi ulepszeniem")
        self.assertEqual(self.atr("KowalUlepszen"), 0)
        self.gracz.ustaw("Gold", float(k["zloto"] + 7))
        self.assertEqual(self.atr("KowalMoznaUlepszyc"), True, "Złoto przyszło — atrybut od razu")
        przed = self.bohater_stanu()["bron"]["obrazenia"]
        r = self.kuznia_("ulepsz", miecz)
        self.assertTrue(r["ok"], r)
        self.assertEqual(self.atr("Gold"), 7)
        self.assertEqual(self.atr("KowalMaterialy"), 5 - k["materialy"])
        self.assertEqual(self.hak("stan", self.gracz.t)["dane"]["przedmioty"][miecz]["poziom"], 1)
        self.assertEqual(self.atr("KowalUlepszen"), 1, "po pierwszym ulepszeniu wskazówka „kowal” znika")
        self.assertEqual(self.bohater_stanu()["bron"]["obrazenia"], przed + X_SPRZETU * D["przedmioty"][miecz]["krok"]["bron"])
        self.assertEqual(self.od_serwera("ulepszono")[-1], ["ulepszono", miecz, 1])
        w = r["widok"]
        wiersz = next(x for x in w["wiersze"] if x["id"] == miecz)
        self.assertEqual(wiersz["poziom"], 1)
        self.assertTrue(w["bohater"].startswith(D["teksty"]["bohater"].split("%")[0]))

    def test_5e_limit_zapytan(self):
        self.uruchom()
        self.postaw()
        self.sw.krok(1)
        a = LM.z_luau(self.sw.wolaj(self.kuznia.t.get("OnServerInvoke"), self.gracz.t, "widok", None)[0])
        b = LM.z_luau(self.sw.wolaj(self.kuznia.t.get("OnServerInvoke"), self.gracz.t, "widok", None)[0])
        self.assertTrue(a["ok"])
        self.assertEqual(b["powod"], "za_szybko")

    def test_5f_zmiana_klasy(self):
        self.uruchom()
        self.gracz.ustaw("Class", "Mage")
        st = self.hak("stan", self.gracz.t)
        self.assertEqual(st["klasa"], "mag")
        for p in D["klasy"]["mag"]["podstawowe"]:
            self.assertIn(p, st["dane"]["przedmioty"])
        self.assertIsNotNone(self.atr("StrojProba_mag"))
        self.assertNotIn("tarcza", self.mody() if self.mody()["tarcza"] else {}, "Mag bez tarczy")

    def test_5g_zdjeta_tarcza_i_przymierzalnia_tylko_posiadane(self):
        self.uruchom()
        # 14.12.2026 (playtest #30): start bez tarczy — Wojownik bez bloku tarczy, dopóki jej nie zdobędzie
        self.assertAlmostEqual(self.mody()["tarcza"], -D["blokTarczy"])
        self.assertTrue(self.hak("daj", self.gracz.t, TARCZA_W)["ok"])
        self.assertTrue(self.stroj("zaloz", "wojownik", TARCZA_W)["ok"])
        r = self.stroj("zdejmij", "wojownik", "OffHand")
        self.assertTrue(r["ok"], r)
        self.assertAlmostEqual(self.mody()["tarcza"], -D["blokTarczy"])
        self.assertEqual(self.bohater_stanu()["tarcza"]["blok"], 0)
        helm = next(p for p in D["klasy"]["wojownik"]["przedmioty"] if D["przedmioty"][p]["slot"] == "Helmet")
        r = self.stroj("zaloz", "wojownik", helm)
        self.assertEqual(r["powod"], "nie_masz", "przymierzalnia nie zakłada nieposiadanego")
        # przy kowalu inne odmowy zostają jak dawniej (próba strojów S04): cudza klasa, część zbroi, nieznany przedmiot
        self.assertEqual(self.stroj("zaloz", "wojownik", "mag_szpiczasty_lejek")["powod"], "przedmiot_innej_klasy")
        self.assertEqual(self.stroj("zaloz", "wojownik", "rycerz_nogawice")["powod"], "czesc_zbroi")
        self.assertEqual(self.stroj("zaloz", "wojownik", "nie_ma")["powod"], "nieznany_przedmiot")
        self.assertEqual(self.stroj("dawny", "wojownik")["powod"], "dawny_niedostepny")
        # 5.12.2026: zestaw „komplet” przymierzalni to dawny strój ludzkiego Rycerza — przy kowalu gracz go nie ma
        r = self.stroj("zestaw", "wojownik", "komplet")
        self.assertTrue(r["ok"], r)
        self.assertNotIn(helm, r["stroj"].split(","))
        self.assertNotIn("rycerz_nogawice", r["stroj"].split(","), "dawnej części zbroi nikt już nie ma")
        tarcza = TARCZA_W
        r = self.stroj("zaloz", "wojownik", tarcza)
        self.assertTrue(r["ok"], r)
        self.assertAlmostEqual(self.mody()["tarcza"], 0.02, msg="tarcza znowu założona")

    def test_5h_przymierzalnia_bez_kowala_jak_dawniej(self):
        self.uruchom(stan_gracza=False)
        self.assertIsNone(self.atr("KowalDostepne"))
        helm = next(p for p in D["klasy"]["wojownik"]["przedmioty"] if D["przedmioty"][p]["slot"] == "Helmet")
        r = self.stroj("zaloz", "wojownik", helm)
        self.assertTrue(r["ok"], r)
        self.assertTrue(self.stroj("dawny", "wojownik")["ok"])

    def test_5i_bez_stanu_gracza(self):
        self.uruchom(stan_gracza=False)
        self.postaw()
        r = self.kuznia_("widok")
        self.assertEqual(r["powod"], "brak_stanu")
        self.assertEqual(r["tekst"], D["teksty"]["nieczynna"])
        self.assertEqual(self.kp.atrybuty.get("StanGraczaPodlaczony"), False)
        self.wygrana(1)
        self.assertEqual(self.od_serwera("lup"), [])
        self.assertEqual([o for o in self.sw.ostrzezenia if "KowalProba" in o], [])

    def test_5j_stan_gracza_pozniej_i_przebudowa(self):
        self.uruchom(stan_gracza=False)
        self.stan_gracza()
        self.sw.krok(D["stan"]["coIleS"] + 0.1)
        self.assertEqual(self.kp.atrybuty.get("StanGraczaPodlaczony"), True)
        self.assertIsNotNone(self.atr("KowalDostepne"))
        self.assertIn("kowal", self.mody()["zrodla"])
        # przebudowa StanGracza: nowy kontener — wpis kowala wraca bez działania gracza
        self.kstan.usun()
        self.stan_gracza()
        self.sw.krok(D["stan"]["coIleS"] + 0.1)
        self.assertIn("kowal", self.mody()["zrodla"])

    def test_5l_wejscie_sklepu(self):
        """D-106: Sygnaly/Sklep — oferta, kupno (Złoto przez WydajZloto), odmowa bez zmian, atrybut SklepStacNa."""
        self.uruchom()
        self.assertEqual(self.kp.atrybuty.get("WejscieSklepu"), True)
        self.gracz.ustaw("Level", 30.0)
        pas = next(i for i in D["klasy"]["wojownik"]["wszystkie"]
                   if D["przedmioty"][i]["nrStopnia"] == 1 and D["przedmioty"][i]["slot"] == "Belt")
        cena = D["przedmioty"][pas]["cena"]
        r = self.sklep("kup", pas)
        self.assertEqual((r["ok"], r["powod"], r["brakuje"]), (False, "za_malo_zlota", cena))
        self.assertNotIn(pas, self.hak("stan", self.gracz.t)["dane"]["przedmioty"])
        self.assertEqual(self.atr("SklepStacNa"), 0)
        self.gracz.ustaw("Gold", float(cena + 5))
        self.assertGreaterEqual(self.atr("SklepStacNa"), 1)
        of = self.sklep("oferta")
        self.assertEqual((of["ok"], of["zloto"], of["poziom"], of["klasa"]), (True, cena + 5, 30, "wojownik"))
        self.assertEqual(len(of["oferta"]), len(D["klasy"]["wojownik"]["wszystkie"]))
        r = self.sklep("kup", pas)
        self.assertTrue(r["ok"], r)
        self.assertEqual((self.atr("Gold"), r["zloto"], r["cena"]), (5, 5, cena))
        self.assertEqual(self.hak("stan", self.gracz.t)["dane"]["przedmioty"][pas], {"poziom": 0, "zapas": 0})
        self.assertEqual(self.sklep("kup", pas)["powod"], "masz")
        self.assertEqual(self.atr("Gold"), 5)
        self.assertEqual(self.kp.atrybuty.get("LicznikKupna"), 1)
        # kupiony przedmiot ulepsza się jak dzisiejsze: jest w oknie kowala gracza
        self.assertIn(pas, [w["id"] for w in self.hak("widok", self.gracz.t)["widok"]["wiersze"]])
        self.assertEqual([o for o in self.sw.ostrzezenia if "KowalProba" in o], [])

    def test_5k_bez_przymierzalni_licza_sie_wszystkie_posiadane(self):
        self.uruchom(stroje=False)
        helm = next(p for p in D["klasy"]["wojownik"]["przedmioty"] if D["przedmioty"][p]["slot"] == "Helmet")
        self.assertTrue(self.hak("daj", self.gracz.t, helm)["ok"])
        st = self.hak("stan", self.gracz.t)
        self.assertIn(helm, st["zalozone"])
        # 14.12.2026 (playtest #30): zestaw podstawowy bez zbroi — pancerz liczy się z samego hełmu
        self.assertEqual(self.mody()["pancerz"], X_SPRZETU * D["przedmioty"][helm]["baza"]["pancerz"])


# ------------------------------------------------------------------------------------------------ 6. narzędzia
class TestNarzedzi(unittest.TestCase):
    def test_6a_kontrola_luau(self):
        bledy, _p = SLK.sprawdz_pliki(SLK.pliki_pakietu(), wypisz=lambda *_: None)
        self.assertEqual(bledy, [])
        SLS = _modul("sprawdz_luau_strojow_test_kowala", os.path.join(STROJE, "sprawdz_luau_strojow.py"))
        pliki = [os.path.join(STROJE, "zrodla", p) for p in ("SerwerStrojow.server.luau", "KlientStrojow.client.luau",
                                                             "OknoStrojow.luau")]
        bledy, _p = SLS.sprawdz_pliki(pliki, wypisz=lambda *_: None)
        self.assertEqual(bledy, [], "zmienione pliki przymierzalni")

    def test_6b_zbuduj_sucho_i_kod_budowy(self):
        r = subprocess.run([sys.executable, "-B", os.path.join(PAKIET, "zbuduj.py"), "--sucho"], capture_output=True,
                           timeout=300, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        self.assertEqual(r.returncode, 0, r.stdout.decode("utf-8", "replace")[-2000:])
        if LM is not None:
            ZB = _modul("zbuduj_kowala_test", os.path.join(PAKIET, "zbuduj.py"))
            for nazwa, kod in ZB.wszystkie_kody().items():
                LM.Parser(ZB.NAGLOWEK_MIEJSCA.replace("__MIEJSCE__", "1") + kod, nazwa, LM.Interpreter()).program()

    def test_6c_bez_sciezek_lokalnych(self):
        # wzorce składane z kawałków, żeby ten plik sam ich nie zawierał
        zakazane = [re.compile(r"[A-Za-z]:\\" + "Users" + r"\\"), re.compile("App" + "Data"), re.compile("/" + "Users/")]
        for root, _d, pliki in os.walk(PAKIET):
            if "__pycache__" in root or os.sep + "klatki" in root:
                continue
            for p in pliki:
                if p.endswith((".py", ".luau", ".json", ".md")):
                    t = czytaj(root, p)
                    for z in zakazane:
                        self.assertIsNone(z.search(t), "%s: %s" % (p, z.pattern))

    def test_6d_proba_play_sprawdz(self):
        sciezka = os.path.join(TESTY, "proba_play.py")
        if not os.path.isfile(sciezka):
            self.skipTest("brak proba_play.py")
        r = subprocess.run([sys.executable, "-B", sciezka, "--sprawdz"], capture_output=True, timeout=300,
                           env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        self.assertEqual(r.returncode, 0, r.stdout.decode("utf-8", "replace")[-2000:])


if __name__ == "__main__":
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    unittest.main(verbosity=1)
