#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testy kuźni bez Studio (D-214, swiat/kuznia).

    python -B swiat/kuznia/testy/test_kuzni.py

1. Dane: DaneKuzni.luau aktualny; 5 składników na krainę = gatunki potworów krain; pula bez stopnia startowego.
2. Kontrola Luau: bilans bloków, strażnik Studio, zakazane wywołania, czysta logika, parser luau_mini, klient nie
   wysyła rzadkości ani statystyk (sprawdza serwer — tu: serwer nie czyta ich z argumentów).
3. Lustro: LogikaKuzni.luau w luau_mini = logika_kuzni.py — przypadki wzorcowe i 400 losowych wywołań.
4. Balans i reguły: szanse z tabeli (interpolacja), połowa szczęścia z niższej krainy, ochrona (pierwsze ≥ Rare,
   po 10 bez Epic → Epic), rozkład rzadkości z losowania, statystyki (Legendary ≥ 1,5× Common), wejście 4–16.
5. Sprzedaż (D-277).
6. Sety klas za Robuxy (D-333, D-336): zgodność z ofertą sklepu (src/shared/SklepRobuxDane.luau), brak w pulach,
   przyznanie bez dubli, sprzedaż za 1 Rybkę, ulepszanie ocen.
"""
import importlib.util
import json
import math
import os
import random
import re
import sys
import unittest

sys.dont_write_bytecode = True
TESTY = os.path.dirname(os.path.abspath(__file__))
PAKIET = os.path.dirname(TESTY)
REPO = os.path.dirname(os.path.dirname(PAKIET))
STAN = os.path.join(REPO, "swiat", "stan_gracza")
WALKA = os.path.join(REPO, "tools", "walka")
for _s in (os.path.join(STAN, "testy"), WALKA, PAKIET):
    if _s not in sys.path:
        sys.path.insert(0, _s)
import dane as DANE  # noqa: E402  (swiat/kuznia/dane.py — PAKIET jest pierwszy w sys.path)
import logika_kuzni as LK  # noqa: E402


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


try:
    import luau_mini as LM  # noqa: E402
except Exception:  # noqa: BLE001
    LM = None
SL = _modul("sprawdz_luau_las_potwory", os.path.join(REPO, "swiat", "las_potwory", "sprawdz_luau.py"))

D = DANE.dane_z_przypadkami()
ZRODLA = os.path.join(PAKIET, "zrodla")
PLIKI = sorted(n for n in os.listdir(ZRODLA) if n.endswith(".luau"))

ZAKAZANE_W_CZYSTEJ = ["workspace", "Instance", "task.", "os.", "require", "print(", "warn(", "Random"]
ZAKAZANE_ZASOBY = ["http" + "://", "https" + "://", "C:" + "\\", "/" + "Users/", "Insert" + "Service",
                   "Marketplace" + "Service", "Process" + "Receipt", "Data" + "Store", "GetAsync", "Asset" + "Service",
                   "rbxasset" + "id"]
# Paweł 5.12.2026: serwer kuźni pisze graczowi tylko StrojKuzni_<klasa> (wygląd wykutej zbroi gładkiej) i PelneSety
# (pełne sety z premią) — nigdy Złota ani tokenów (osobna reguła niżej)
SET_ATTRIBUTE = {"SerwerKuzni.server.luau": {"kontener", "rf", "rfE", "gracz"}, "KlientScenekKuzni.client.luau": {"kontener"}}
# klient scenek gra dźwięki z katalogu gry (Workspace/DzwiekGra): identyfikator arkusza czyta z modułu katalogu,
# więc adres zasobu składa w kodzie — bez żadnego identyfikatora liczbowego w źródle
ZASOBY_DOZWOLONE = {"KlientScenekKuzni.client.luau": {"rbxasset" + "id"}}


def sprawdz_luau(tekst, nazwa):
    bez_kom, bez_kom_nap = SL.rozbierz(tekst)
    bledy = SL.bilans(bez_kom_nap, nazwa) + SL.straznik(tekst, nazwa) + SL.zakazane(bez_kom, bez_kom_nap, nazwa)
    if "::" in bez_kom_nap:
        bledy.append("%s: rzutowanie `::`" % nazwa)
    if LM is not None:
        try:
            LM.Parser(tekst, nazwa, LM.Interpreter()).program()
        except LM.BladSkladni as e:
            bledy.append("%s: składnia (luau_mini): %s" % (nazwa, e))
    for z in ZAKAZANE_ZASOBY:
        if z in tekst and z not in ZASOBY_DOZWOLONE.get(nazwa, set()):
            bledy.append("%s: zakazany zasób „%s”" % (nazwa, z))
    if nazwa in ZASOBY_DOZWOLONE and re.search(r"\d{6,}", bez_kom):
        bledy.append("%s: identyfikator liczbowy w źródle (dźwięki tylko z katalogu gry)" % nazwa)
    if nazwa.endswith(".client.luau") and re.search(r"InvokeServer|FireServer", bez_kom):
        bledy.append("%s: klient scenek niczego nie wysyła do serwera" % nazwa)
    if nazwa == "LogikaKuzni.luau":
        reszta = bez_kom_nap.split("local L = {}", 1)[-1]
        for z in ZAKAZANE_W_CZYSTEJ + ["game", "ipairs", "table.remove", "table.sort", "string.match"]:
            if re.search(r"(?<![\w.])%s" % re.escape(z), reszta):
                bledy.append("%s: czysta logika używa „%s”" % (nazwa, z))
    for m in re.finditer(r"([\w.]+):SetAttribute\(", bez_kom):
        if m.group(1) not in SET_ATTRIBUTE.get(nazwa, set()):
            bledy.append("%s: SetAttribute na %s" % (nazwa, m.group(1)))
    if re.search(r'SetAttribute\(\s*("Gold"|S\.atrybutZlota|S\.atrybutTokenow|"TokenyKrainy_)', bez_kom):
        bledy.append("%s: kuźnia nie pisze Złota ani tokenów (robi to StanGracza)" % nazwa)
    if re.search(r"FireAllClients|InvokeClient", bez_kom):
        bledy.append("%s: FireAllClients / InvokeClient" % nazwa)
    return bledy


# ------------------------------------------------------------------------------------------------ 1. dane
class TestDanych(unittest.TestCase):
    def test_1a_aktualne(self):
        ok, _D = DANE.aktualny()
        self.assertTrue(ok, "uruchom python -B swiat/kuznia/dane.py")

    def test_1b_skladniki_i_gatunki(self):
        # Karol 17.12 (zadanie: kuźnia Pustyni): pięć składników na krainę (Pustynia czwarta), nie stałe 15
        self.assertEqual(len(D["skladniki"]), 5 * len(D["kolejnoscKrain"]))
        self.assertEqual(set(D["gatunki"]), {s["gatunek"] for s in D["skladniki"]})
        self.assertLessEqual(set(D["gatunki"]), DANE.gatunki_potworow())
        for k in D["kolejnoscKrain"]:
            rangi = sorted(s["ranga"] for s in D["skladniki"] if s["kraina"] == k)
            self.assertEqual(rangi, ["rzadki", "straznik", "zwykly", "zwykly", "zwykly"], k)

    def test_1c_pula(self):
        for pid, P in D["przedmioty"].items():
            self.assertIn(P["kraina"], D["krainy"], pid)
            if P.get("sklep"):
                continue        # D-333: sety za Robuxy są poza pulami (test_6a)
            self.assertIn(pid, D["pule"][P["klasa"]][P["slot"]][P["kraina"]])
        for k in ("wojownik", "zwiadowca", "mag"):
            for kr in D["kolejnoscKrain"]:
                self.assertTrue(LK.pula(D, k, "Weapon", kr), (k, kr))
        self.assertEqual(LK.pula(D, "mag", "OffHand", "las"), [])


# ------------------------------------------------------------------------------------------------ 2. Luau
class TestLuau(unittest.TestCase):
    def test_2a_kontrola(self):
        bledy = []
        for n in PLIKI:
            bledy += sprawdz_luau(czytaj(ZRODLA, n), n)
        self.assertEqual(bledy, [])
        self.assertIn("SerwerKuzni.server.luau", PLIKI)

    def test_2b_serwer_rozstrzyga(self):
        s = czytaj(ZRODLA, "SerwerKuzni.server.luau")
        # wynik losuje serwer: Random serwera, plan i wykonanie z logiki; klient przysyła tylko akcję, krainę, slot, wsad
        self.assertIn("Random.new", s)
        self.assertIn("L.plan(", s)
        self.assertIn("L.wykonaj(", s)
        self.assertNotRegex(s, r"OnServerInvoke = function\(gracz[^)]*rzadkosc")
        # płatność przed losowaniem: WydajZloto przed L.wykonaj w funkcji wykucia
        f = s[s.index("local function wykuj("):]
        self.assertLess(f.index("wydaj"), f.index("L.wykonaj("))
        # enchanter: płatność przed losowaniem, losuje serwer, klient z dodatkowym argumentem dostaje odmowę
        f = s[s.index("local function zaklnij("):]
        self.assertLess(f.index("wydaj"), f.index("L.zaklnij("))
        self.assertIn("celZaklecia", f[:f.index("L.zaklnij(")])
        p = s[s.index("local function prosbaE("):]
        self.assertLess(p.index('odmowa("zle_argumenty")'), p.index("pcall(zaklnij"))
        self.assertLess(p.index("punktMaga()"), p.index("pcall(zaklnij"))
        self.assertIn("scenkaEv:FireClient(", s)
        # ulepszanie ocen (D-245): przebieg losuje serwer, Rybki pobrane przed zapisem, klient podaje tylko uid,
        # statystykę i ocenę docelową; pudło niczego nie zapisuje
        f = s[s.index("local function ulepsz("):s.index("local function przyKowalu(")]
        self.assertLess(f.index("pl.kosztMaks"), f.index("L.ulepsz("))
        self.assertLess(f.index("L.ulepsz("), f.index("wydaj"))
        self.assertLess(f.index("wydaj"), f.index("zapisz("))
        self.assertIn("if sukces and not zapisz(", f)
        self.assertNotIn("przebieg", f[f.index("wydaj"):f.index("zapisz(")].replace("#przebieg", ""))
        self.assertIn("KlientScenekKuzni.client.luau", PLIKI)


# ------------------------------------------------------------------------------------------------ 3. lustro
def luau_logika():
    import atrapa_roblox as AR
    sw = AR.Swiat()
    Dl = sw.it.wykonaj(DANE.luau_danych(D), "DaneKuzni.luau")[0]
    Ll = sw.it.wykonaj(czytaj(ZRODLA, "LogikaKuzni.luau"), "LogikaKuzni.luau")[0]
    Pl = sw.it.wykonaj(DANE.luau_przypadkow(D), "DaneKuzniPrzypadki.luau")[0]
    return sw, Dl, Ll, Pl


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


@unittest.skipIf(LM is None, "brak tools/walka/luau_mini.py — Luau nie wykonany")
class TestLustra(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sw, cls.Dl, cls.Ll, cls.Pl = luau_logika()

    def wolaj(self, nazwa, *argi):
        w = self.sw.wolaj(self.Ll.get(nazwa), *[a if isinstance(a, LM.Tabela) else LM.do_luau(a) for a in argi])
        return [LM.z_luau(x) for x in w]

    def test_3a_przypadki_wzorcowe(self):
        ok, n, zle = self.wolaj("sprawdzPrzypadki", self.Dl, self.Pl)
        self.assertTrue(ok, zle)
        self.assertGreater(n, 150)

    def test_3b_losowe_wywolania(self):
        los = random.Random(7)
        ids = [s["id"] for s in D["skladniki"]]
        klasy = sorted(D["pule"])
        n_ok = 0

        def norm(v):
            return json.loads(json.dumps(v))
        for _ in range(560):  # 23.12.2026: 400 → 560, bo przy pięciu krainach (25 składników) rzadziej wychodzi dobry wsad
            dane = LK.nowe(D)
            dane = LK.dodaj_skladniki(D, dane, {i: los.randint(2, 8) for i in ids if los.random() < 0.8})
            dane["wykuc"] = los.choice([0, 1, 5, 20])
            dane["bezEpika"] = los.randint(0, 11)
            # Karol 20.12 (zadanie: D-309 litość Legendary): licznik litości przed progiem, na progu, w litości, pewność
            dane["bezLegendy"] = los.choice([0, 0, 30, 59, 60, 61, 75, 90, 108, 150])
            wsad = {}
            for i in los.sample(ids, los.choice([1, 2, 3, 4, 4, 4, 5])):
                wsad[i] = los.choice([1, 2, 3, 4, 4, 4, 4, 5])
            kr = los.choice(D["kolejnoscKrain"] * 4 + [None, "pustynia"])
            slot = los.choice(D["sloty"] * 4 + ["Nogi"])
            kl = los.choice(klasy)
            tok = {k: los.choice([0, 1, 1, 2]) for k in D["kolejnoscKrain"]}
            ok, pl = LK.plan(D, dane, kl, kr, slot, wsad, tok)
            wl = self.wolaj("plan", self.Dl, dane, kl, kr, slot, wsad, tok)
            self.assertTrue(rowne([ok, norm(pl)], wl), (ok, pl, wl))
            if not ok:
                continue
            n_ok += 1
            losy = [los.random() for _ in range(4 + len(D["statystyki"]))]
            d2, e, nowy = LK.wykonaj(D, dane, pl, wsad, losy, 99)
            wl = self.wolaj("wykonaj", self.Dl, dane, pl, wsad, losy, 99)
            self.assertTrue(rowne([norm(d2), norm(e), nowy], wl), (d2, e, nowy, wl))
            ok2, d3 = LK.zaloz(D, d2, kl, 99, e["uid"])
            self.assertTrue(ok2)
            ks = {e and D["przedmioty"][e["id"]]["slot"]: {"bron": los.randint(0, 3), "Luck": los.randint(0, 2)}}
            bez = los.random() < 0.5
            self.assertTrue(rowne(norm(LK.mod(D, d3, kl, ks, bez, 0.2828)), self.wolaj("mod", self.Dl, d3, kl, ks, bez, 0.2828)[0]))
            self.assertTrue(rowne(norm(LK.czyste(D, d3)), self.wolaj("czyste", self.Dl, d3)[0]))
        self.assertGreater(n_ok, 20)

    def test_3c_enchanter_losowo(self):
        los = random.Random(11)
        kl = sorted(D["pule"])[0]
        pids = sorted(p for p, P in D["przedmioty"].items() if P["klasa"] == kl)

        def norm(v):
            return json.loads(json.dumps(v))
        for _ in range(150):
            dane = LK.nowe(D)
            for i in range(los.randint(1, 4)):
                e = {"uid": "K%d" % (i + 1), "id": los.choice(pids), "rzadkosc": "rare", "statystyki": {"bron": 3},
                     "kraina": los.choice(D["kolejnoscKrain"]), "kiedy": 1}
                if los.random() < 0.4:
                    e["zaklecie"] = {"id": los.choice(D["enchanter"]["pula"]), "rzadkosc": "epic"}
                dane["egzemplarze"].append(e)
            uid = los.choice(["K1", "K2", "K3", "K7"])
            ok, pl = LK.plan_zaklecia(D, dane, uid)
            self.assertTrue(rowne([ok, norm(pl)], self.wolaj("planZaklecia", self.Dl, dane, uid)))
            losy = [los.random(), los.random()]
            w = LK.zaklnij(D, dane, uid, losy)
            self.assertTrue(rowne(norm(list(w)), self.wolaj("zaklnij", self.Dl, dane, uid, losy)), (w,))
            d2 = w[0]
            for e in d2["egzemplarze"]:
                d2["zalozone"][D["przedmioty"][e["id"]]["slot"]] = e["uid"]
            self.assertTrue(rowne(norm(LK.mod(D, d2, kl, {}, False, 0.1)), self.wolaj("mod", self.Dl, d2, kl, {}, False, 0.1)[0]))


# ------------------------------------------------------------------------------------------------ 4. balans i reguły
class TestRegul(unittest.TestCase):
    ids = [s["id"] for s in D["skladniki"]]

    def test_4a_tabela_szans(self):
        """D-283 (Karol 15.12): szanse stałe — ta sama tabela dla wsadu ze zwykłych składników; premia z drzewka tylko w górę, najwyżej
        maks na rzadkość, zabrana z Common; Unique stałe, małe (≤ 1%) i niezerowe (widoczne w oknie)."""
        T = D["szanse"]["stale"]
        K = D["rzadkosci"]["kolejnosc"]
        s = LK.szanse_stale(D, None)
        for r in K:
            self.assertAlmostEqual(s[r], T[r], places=6)
        self.assertAlmostEqual(sum(s.values()), 100, places=6)
        self.assertGreater(s["unique"], 0)
        self.assertLessEqual(s["unique"], 1)
        for w in ({"kula_slime": 4}, {"kiel_wilka": 16}, {"lisc_zwijogona": 4, "serce_gaju": 12}):
            ok, o = LK.ocena(D, dict(LK.nowe(D), wykuc=3), None, w)
            self.assertTrue(ok)
            n = sum(w.values()) - 4                             # zwykły składnik: tylko premia za liczbę sztuk (Paweł 23.12)
            ocz = LK.szanse_stale(D, {"rare": 0.8 * n, "epic": 0.5 * n, "legendary": 0.15 * n} if n else None)
            for r in K:
                self.assertAlmostEqual(o["szanse"][r], ocz[r], places=6)
            # Karol 20.12 (zadanie: D-309 litość Legendary): okno (ocena) pokazuje bazę także w środku litości
            ok, o = LK.ocena(D, dict(LK.nowe(D), wykuc=90, bezLegendy=75), None, w)
            for r in K:
                self.assertAlmostEqual(o["szanse"][r], ocz[r], places=6)
        maks = D["szanse"]["drzewko"]["maks"]
        p = LK.szanse_stale(D, {"legendary": 1.5, "epic": 999, "rare": -5, "x": 4})
        self.assertAlmostEqual(p["legendary"], T["legendary"] + 1.5, places=6)
        self.assertAlmostEqual(p["epic"], T["epic"] + maks, places=6)
        self.assertAlmostEqual(p["rare"], T["rare"], places=6)
        self.assertAlmostEqual(p["common"], T["common"] - 1.5 - maks, places=6)
        self.assertAlmostEqual(sum(p.values()), 100, places=6)

    def test_4l_szczescie_skladnikow_i_heks(self):
        """D-323 (Paweł 22.12): rzadkie składniki +0,1 i składniki Strażnika +0,25 punktu Legendary za sztukę, tylko z
        krainy wykucia, najwyżej +4; dodaje się premia heksu LUCKY FORGE i ukryta litość; Unique bez zmian."""
        T = D["szanse"]["stale"]
        dane = dict(LK.nowe(D), wykuc=3)
        for w, pkt in (({"kula_slime": 16}, 0), ({"mech_trolla": 4}, 0.4), ({"serce_gaju": 4}, 1), ({"serce_gaju": 16}, 4),
                       ({"mech_trolla": 6, "serce_gaju": 10}, 3.1), ({"kula_slime": 12, "serce_gaju": 4}, 1),
                       ({"pecherz_rechotka": 1, "serce_gaju": 15}, 0), ({"luska_weza": 4, "kula_slime": 12}, 1)):
            for drzewko in (0, 2):
                ok, o = LK.ocena(D, dane, None, w, {"legendary": drzewko} if drzewko else None)
                self.assertTrue(ok, w)
                self.assertAlmostEqual(o["premiaSkladnikow"], pkt, places=6, msg=w)
                n = sum(w.values()) - 4                          # Paweł 23.12: każda sztuka ponad 4 też podnosi szanse
                self.assertAlmostEqual(o["premiaLegendary"], pkt + 0.15 * n, places=6, msg=w)
                self.assertAlmostEqual(o["szanse"]["legendary"], T["legendary"] + pkt + drzewko + 0.15 * n, places=6, msg=w)
                self.assertAlmostEqual(o["szanse"]["common"], T["common"] - pkt - drzewko - 1.45 * n, places=6, msg=w)
                self.assertAlmostEqual(o["szanse"]["unique"], T["unique"], places=6)
        w = {"serce_gaju": 16}                                  # litość dokłada się do premii (rzut), okno jej nie pokazuje
        d = LK.dodaj_skladniki(D, dict(LK.nowe(D), wykuc=90, bezLegendy=64), w)
        ok, o = LK.plan(D, d, "wojownik", None, "Weapon", w, {k: 9 for k in D["kolejnoscKrain"]}, 10, {"legendary": 2})
        self.assertTrue(ok, o)
        self.assertAlmostEqual(o["szanse"]["legendary"], T["legendary"] + 4 + 2 + 0.15 * 12 + LK.litosc(D, d), places=6)
        # heks LUCKY FORGE: 5 × 0,4 = +2 punkty, serwer drzewka pisze atrybut czytany przez kuźnię
        drz = czytaj(REPO, "src", "shared", "SkillTreeData.luau")
        self.assertIn('name = "LUCKY FORGE", stat = "ForgeLuck", per = 0.4, max = 5', drz)  # Karol 22.12: nowy zapis węzłów (D-324)
        srv = czytaj(REPO, "src", "server", "SkillTree.server.luau")
        self.assertIn('"%slegendary"' % D["szanse"]["drzewko"]["atrybut"], srv)

    def test_4m_wiecej_skladnikow_wieksze_szanse(self):
        """Paweł 23.12.2026: każda dołożona sztuka podnosi Rare, Epic i Legendary, a Common spada; Unique stoi; suma 100."""
        dane = dict(LK.nowe(D), wykuc=3)
        poprz = None
        for n in range(4, 17):
            ok, o = LK.ocena(D, dane, None, {"kula_slime": n}, None)
            self.assertTrue(ok, n)
            sz = o["szanse"]
            self.assertAlmostEqual(sum(sz.values()), 100, places=6)
            if poprz:
                for r in ("rare", "epic", "legendary"):
                    self.assertGreater(sz[r], poprz[r], (n, r))
                self.assertLess(sz["common"], poprz["common"], n)
                self.assertAlmostEqual(sz["unique"], poprz["unique"], places=6)
            poprz = sz
        T = D["szanse"]["stale"]
        self.assertAlmostEqual(poprz["legendary"], T["legendary"] + 1.8, places=6)

    def test_4b_skladnik_wybiera_przedmiot(self):
        """D-283: najlepszy składnik wskazuje krainę i szczebel puli (Strażnik — najwyższy), więcej sztuk = szansa na
        następny, poziom gracza jako górna granica, składnik z niższej krainy to tylko wypełniacz."""
        self.assertEqual(LK.kraina_wykucia(D, None, {"kula_slime": 12, "pecherz_rechotka": 1}), "bagno")
        self.assertIsNone(LK.kraina_wykucia(D, "las", {"kula_slime": 3, "pecherz_rechotka": 1}))
        self.assertEqual(LK.najlepszy_skladnik(D, {"kula_slime": 3, "serce_gaju": 1})["id"], "serce_gaju")
        p = LK.pula(D, "wojownik", "Weapon", "las")
        poziomy = []
        for S in [s for s in D["skladniki"] if s["kraina"] == "las"]:
            c = LK.cel_w_puli(D, p, "common", S["pozycja"], 4, 99)
            poziomy.append(D["przedmioty"][c["drabina"][c["szczebel"] - 1][0]]["poziom"])
            self.assertEqual(c["szansaWyzej"], 0 if S["pozycja"] == D["pozycji"] else LK.szansa_wyzej(D, 4))
        self.assertEqual(poziomy, sorted(poziomy))              # dalszy składnik — nie słabszy przedmiot
        self.assertLess(poziomy[0], poziomy[-1])
        c = LK.cel_w_puli(D, p, "common", D["pozycji"], 16, 99)
        self.assertEqual(c["szczebel"], len(c["drabina"]))      # Strażnik — najwyższy szczebel
        self.assertEqual(LK.szansa_wyzej(D, 4), 0)
        self.assertGreater(LK.szansa_wyzej(D, 16), LK.szansa_wyzej(D, 8))
        # granica poziomu: Strażnik przy 3. poziomie gracza → najlepszy przedmiot do 3. poziomu
        c = LK.cel_w_puli(D, p, "common", D["pozycji"], 16, 3)
        self.assertLessEqual(D["przedmioty"][c["drabina"][c["szczebel"] - 1][0]]["poziom"], 3)
        self.assertNotIn("nastepny", c)
        # Legendary Bagna (L20) poniżej 20. poziomu → zapasowa grupa stopni; Unique (L30) poniżej 30. — też zapas
        pb = LK.pula(D, "wojownik", "Weapon", "bagno")
        for r, poziom in (("legendary", 15), ("unique", 25)):
            c = LK.cel_w_puli(D, pb, r, D["pozycji"], 16, poziom)
            pid = c["drabina"][c["szczebel"] - 1][0]
            self.assertLessEqual(D["przedmioty"][pid]["poziom"], poziom)
        c = LK.cel_w_puli(D, pb, "legendary", 1, 4, 20)
        self.assertEqual(D["przedmioty"][c["drabina"][c["szczebel"] - 1][0]]["stopien"], "legendary")
        # skok na następny szczebel w wykonaj: mały los 6 + 2n → następny, duży → bez zmian
        pelne = LK.dodaj_skladniki(D, LK.nowe(D), {"kula_slime": 16, "grzybek_muchomornika": 16})
        tok = {"las": 9}
        w = {"kula_slime": 15, "grzybek_muchomornika": 1}
        ok, pl = LK.plan(D, dict(pelne, wykuc=4), "wojownik", None, "Weapon", w, tok, 30)
        self.assertTrue(ok)
        n = len(D["statystyki"])
        los = [0.0] + [0.0] * (4 + 2 * n)
        _d, e1, _ = LK.wykonaj(D, dict(pelne, wykuc=4), pl, w, los + [0.99], 0)
        _d, e2, _ = LK.wykonaj(D, dict(pelne, wykuc=4), pl, w, los + [0.0], 0)
        self.assertLess(D["przedmioty"][e1["id"]]["poziom"], D["przedmioty"][e2["id"]]["poziom"])

    def test_4c_wejscie(self):
        s = self.ids
        self.assertEqual(LK.sprawdz_wsad(D, {s[0]: 3})[1], "za_malo")
        self.assertEqual(LK.sprawdz_wsad(D, {s[0]: 4, s[1]: 4, s[2]: 4, s[3]: 4, s[4]: 1})[1], "za_duzo")
        # stos jednego składnika z ustawień (Paweł 2.12: 16, wcześniej 4) — o jeden za dużo odmawia, pełny stos wolno
        stos = D["granice"]["stos"]
        self.assertEqual(LK.sprawdz_wsad(D, {s[0]: stos + 1})[1], "za_duzy_stos")
        self.assertTrue(LK.sprawdz_wsad(D, {s[0]: min(stos, D["granice"]["max"])})[0])
        self.assertEqual(LK.sprawdz_wsad(D, {s[0]: 1, s[1]: 1, s[2]: 1, s[3]: 1, s[4]: 1})[1], "za_duzo_slotow")
        self.assertEqual(LK.sprawdz_wsad(D, {"rzadkosc": 1, s[0]: 4})[1], "nieznany_skladnik")
        self.assertTrue(LK.sprawdz_wsad(D, {s[0]: 4, s[1]: 4, s[2]: 4, s[3]: 4})[0])
        pelne = LK.dodaj_skladniki(D, LK.nowe(D), {i: 4 for i in s})
        tok = {"las": 1, "bagno": 0, "dzungla": 0}
        if D["granice"]["tokenNaWykucie"] > 0:
            self.assertEqual(LK.plan(D, pelne, "wojownik", "bagno", "Weapon", {s[5]: 4}, tok), (False, "brak_tokenu"))
        else:
            # Karol 17.12 (zadanie 122, D-235): kuźnia bez wymogu tokenu krainy — wsad Bagna bez tokenu Bagna przechodzi
            self.assertTrue(LK.plan(D, pelne, "wojownik", "bagno", "Weapon", {s[5]: 4}, tok)[0])
        self.assertEqual(LK.plan(D, pelne, "wojownik", "bagno", "Weapon", {s[0]: 4}, tok), (False, "zla_kraina"))
        self.assertEqual(LK.plan(D, LK.nowe(D), "wojownik", "las", "Weapon", {s[0]: 4}, tok), (False, "brak_skladnikow"))
        self.assertTrue(LK.plan(D, pelne, "wojownik", "las", "Weapon", {s[0]: 4}, tok)[0])

    def test_4d_ochrona_i_rozklad(self):
        los = random.Random(3)
        pelne = LK.dodaj_skladniki(D, LK.nowe(D), {i: 9999 for i in self.ids})
        tok = {"las": 999, "bagno": 999, "dzungla": 999}
        d = pelne
        rz = []
        for _ in range(400):
            ok, pl = LK.plan(D, d, "wojownik", "las", "Chest", {"kula_slime": 4}, tok)
            self.assertTrue(ok)
            d, e, _n = LK.wykonaj(D, d, pl, {"kula_slime": 4}, [los.random() for _ in range(12)], 0)
            d["egzemplarze"] = []  # sprzedane (limit egzemplarzy nie przeszkadza w próbie rozkładu)
            d = LK.dodaj_skladniki(D, d, {"kula_slime": 4})  # D-291: limit 99 sztuk — wsad dokładany po każdym wykuciu
            rz.append(e["rzadkosc"])
        self.assertIn(rz[0], ("rare", "epic", "legendary"))
        # nigdy 11 z rzędu bez Epic (ochrona po 10)
        bez = 0
        for r in rz[1:]:
            bez = 0 if r in ("epic", "legendary", "unique") else bez + 1
            self.assertLessEqual(bez, 10)
        self.assertGreater(rz.count("common") / len(rz), 0.5)  # D-283 / D-309: 64% Common (minus ochrona i litość)
        self.assertLess(rz.count("common") / len(rz), 0.7)

    def test_4k_litosc_legendary(self):
        """Karol 20.12 (zadanie: D-309 litość Legendary): baza 2%; wykucie nr i od ostatniego Legendary/Unique ma
        Legendary 2 + max(0, i − 60) × 2 pkt % (61. → 4%, 62. → 6%), punkty z Common, potem Rare, Epic; Unique stałe
        0,5%; premia drzewka dodaje się; ochrona Epica działa dalej; licznik zeruje Legendary albo Unique, stary zapis
        bez pola = 0; okno (ocena, widok serwera) pokazuje bazę, licznik nigdzie nie wychodzi do klienta."""
        T = D["szanse"]["stale"]
        self.assertEqual((T["legendary"], T["common"], T["rare"], T["epic"], T["unique"]), (2, 64, 25, 8.5, 0.5))
        Li = D["ochrona"]["litosc"]
        self.assertEqual((Li["rzadkosc"], Li["od"], Li["naWykucie"]), ("legendary", 60, 2))
        pelne = LK.dodaj_skladniki(D, LK.nowe(D), {"kula_slime": 4})
        tok = {"las": 9}

        def plan(n, bez_epika=0, premia=None):
            ok, pl = LK.plan(D, dict(pelne, wykuc=200, bezEpika=bez_epika, bezLegendy=n), "wojownik", "las", "Weapon",
                             {"kula_slime": 4}, tok, 10, premia)
            self.assertTrue(ok, pl)
            self.assertAlmostEqual(sum(pl["szanse"].values()), 100, places=6)
            return pl["szanse"]
        for n in (0, 30, 59):                                   # wykucia 1–60: baza
            self.assertEqual(plan(n), LK.szanse_stale(D, None))
        for n, leg in ((60, 4), (61, 6), (75, 34), (100, 84)):  # wykucie 61 → 4%, 62 → 6%, 76 → 34%, 101 → 84%
            s = plan(n)
            self.assertAlmostEqual(s["legendary"], leg, places=6)
            self.assertAlmostEqual(s["unique"], 0.5, places=6)
            self.assertAlmostEqual(s["epic"], 8.5, places=6)
            self.assertAlmostEqual(s["common"] + s["rare"], 89 - (leg - 2), places=6)
        s = plan(100)                                           # Common skończony → z Rare
        self.assertEqual(s["common"], 0)
        self.assertAlmostEqual(s["rare"], 7, places=6)
        for n in (108, 150):                                    # wszystko poniżej zabrane → Legendary albo Unique pewne
            s = plan(n)
            self.assertEqual((s["common"], s["rare"], s["epic"]), (0, 0, 0))
            self.assertAlmostEqual(s["legendary"], 99.5, places=6)
        s = plan(75, bez_epika=10)                              # ochrona Epica nakłada się po litości
        self.assertEqual((s["common"], s["rare"]), (0, 0))
        self.assertAlmostEqual(s["epic"], 65.5, places=6)
        self.assertAlmostEqual(s["legendary"], 34, places=6)
        s = plan(60, premia={"legendary": 1.5})                 # premia drzewka dodaje się jak dotąd
        self.assertAlmostEqual(s["legendary"], 2 + 1.5 + 2, places=6)
        self.assertAlmostEqual(s["common"], 64 - 1.5 - 2, places=6)
        # licznik 75: jedno wykucie 34%, ale Legendary (albo Unique) w ciągu 10 kolejnych wykuć prawie pewna (≥ 99%)
        bez = 1.0
        for n in range(75, 85):
            s = plan(n)
            bez *= 1 - (s["legendary"] + s["unique"]) / 100
        self.assertLess(bez, 0.01)
        # licznik: Legendary i Unique zerują, reszta +1 (Epic zeruje tylko ochronę Epica); stary zapis bez pola = 0
        d = dict(pelne, wykuc=200, bezLegendy=75)
        ok, pl = LK.plan(D, d, "wojownik", "las", "Weapon", {"kula_slime": 4}, tok, 10)
        for x, r, po in ((0.1, "common", 76), (0.5, "rare", 76), (0.6, "epic", 76), (0.9, "legendary", 0),
                         (0.999, "unique", 0)):
            w, e, _n = LK.wykonaj(D, d, pl, {"kula_slime": 4}, [x] + [0.5] * 12, 0)
            self.assertEqual((e["rzadkosc"], w["bezLegendy"]), (r, po), x)
        stary = {k: v for k, v in d.items() if k != "bezLegendy"}
        self.assertEqual(LK.czyste(D, stary)["bezLegendy"], 0)
        self.assertEqual(LK.czyste(D, d)["bezLegendy"], 75)
        for zle in (-1, 2.5, "75", True):
            self.assertEqual(LK.czyste(D, dict(d, bezLegendy=zle))["bezLegendy"], 0)
        self.assertEqual(LK.nowe(D)["bezLegendy"], 0)
        # rozkład na logice gry (symulacja_d309.py, mniej graczy): średnio ok. 33 wykuć do Legendary albo Unique,
        # 90% graczy do ok. 68, nikt ponad 109 (od 109. wykucia Legendary albo Unique jest pewna)
        SY = _modul("symulacja_d309", os.path.join(PAKIET, "symulacja_d309.py"))
        r = SY.licz(D, 1500, 309)
        lu, le = r["legendaLubUnique"], r["legenda"]
        self.assertTrue(30 <= lu["srednia"] <= 36, lu)
        self.assertTrue(62 <= lu["p90"] <= 74, lu)
        self.assertLessEqual(lu["maks"], 109, lu)
        self.assertTrue(36 <= le["srednia"] <= 44, le)
        # serwer: okno dostaje szanse z oceny / bez litości; licznik i próg wychodzą tylko jako pasek { ile, prog }
        # (Paweł 23.12.2026, zmienia „licznik ukryty” z D-309) — bez procentów litości
        s = czytaj(ZRODLA, "SerwerKuzni.server.luau")
        self.assertEqual(s.count("bezLegendy"), 1)
        self.assertIn("litosc = { ile = st.dane.bezLegendy or 0, prog = ", s)
        self.assertNotIn("L.litosc(", s)
        self.assertNotIn("L.szanseZLitoscia", s)
        f = s[s.index('elseif akcja == "szanse" then'):]
        self.assertIn("L.ocena(D, st.dane", f[:600])
        f = s[s.index("local function widok("):s.index("local function widok(") + 3000]
        self.assertIn("L.szanseZGwarancja(D, L.szanseStale(D, premiaDrzewka(gracz)), L.gwarancja(D, st.dane))", f)
        f = s[s.index("local function wykuj("):s.index("local function zaloz(")]
        r_ = f[f.rindex("return {"):]
        self.assertNotIn("szanse", r_)

    def test_4e_statystyki(self):
        pid = "dzungla_kij_do_selfie"      # 6.12.2026: dawny rycerz_dzungla_miecz wypadł z puli (propozycja Karola 5.12)
        self.assertNotIn("Strength", D["przedmioty"][pid]["baza"])
        sr = {}
        for r in ("common", "legendary"):
            v = [LK.rzut_statystyk(D, pid, r, "dzungla", [0, 0] + [x / 100.0] * 10)["statystyki"]["bron"] for x in range(100)]
            sr[r] = sum(v) / len(v)
        self.assertGreaterEqual(sr["legendary"], 1.5 * sr["common"])
        # dodatkowa: pierwsza z listy (los 0.0), jej ocena z losu 4 + n (0.0 = najniższa ocena); statystyki dodatkowe
        # z bazy przedmiotu (losowane od 10.12.2026) idą tu na koniec listy (los 0.99), więc nie łączą się z dodatkową
        K0 = D["oceny"]["kolejnosc"][0]
        for r, kr in (("epic", "dzungla"), ("legendary", "las")):
            e = LK.rzut_statystyk(D, pid, r, kr, [0, 0] + [0.5] * 8 + [0.0, 0.0] + [0.99] * 5)
            R = D["rzadkosci"][r]
            ocz = max(D["rzut"]["najmniej"], math.floor(
                D["dodatkowa"]["wartosc"][kr] * R["mnoznikDodatkowej"] * D["oceny"]["mnoznik"][K0] + 0.5))
            self.assertEqual(e["statystyki"]["Strength"], ocz, r)
            self.assertEqual(e["dod"], "Strength")
            self.assertEqual(e["oceny"]["Strength"], K0)
        lo = LK.rzut_statystyk(D, pid, "common", "las", [0] * 12)
        self.assertNotIn("dod", lo)
        self.assertTrue(all(v >= 1 or k == "tarcza" for k, v in lo["statystyki"].items()))
        self.assertEqual(set(lo["statystyki"]), set(lo["oceny"]))

    def test_4i_losowe_statystyki_dodatkowe(self):
        """Paweł 10.12.2026: ten sam przedmiot z kuźni daje za każdym razem inne statystyki dodatkowe (tyle samo co wzór,
        o tych samych bazach, bez powtórzeń); główna statystyka slotu zostaje, egzemplarz pamięta swoje bazy."""
        self.assertTrue(D["oceny"]["losoweStatystyki"])
        lista = D["dodatkowa"]["statystyki"]
        pid = "dzungla_kij_do_selfie"
        P = D["przedmioty"][pid]
        bazy_wzoru = sorted(b for s, b in P["baza"].items() if b and s in lista)
        self.assertTrue(bazy_wzoru)
        los = random.Random(1012)
        widziane, rozrzuty = set(), []
        RB = D["oceny"]["rozrzutBroni"]
        for r in ("rare", "epic") * 150:
            e = LK.rzut_statystyk(D, pid, r, "las", [los.random() for _ in range(5 + 2 * len(D["statystyki"]))])
            self.assertIn("bron", e["statystyki"])
            dodatkowe = [s for s in e["statystyki"] if s in lista]
            # D-269: bez powtórzeń także ze statystyką dodatkową (Epic) — zawsze osobne statystyki
            self.assertEqual(len(dodatkowe), len(bazy_wzoru) + (1 if e.get("dod") else 0), e)
            self.assertEqual(sorted(b for s, b in e["bazy"].items() if s in lista), bazy_wzoru)
            widziane.update(dodatkowe)
            # wartość każdej statystyki wynika z jej oceny i z baz egzemplarza (nie wzoru)
            for s in e["statystyki"]:
                self.assertEqual(LK.wartosc_oceny(D, pid, r, "las", s, e["oceny"][s], s == e.get("dod"), e["bazy"]),
                                 e["statystyki"][s], s)
            # D-269: broń losuje własny rozrzut ciosu
            self.assertTrue(RB["min"] <= e["rozrzut"] <= RB["max"])
            rozrzuty.append(e["rozrzut"])
        self.assertEqual(widziane, set(lista))
        self.assertGreater(max(rozrzuty) - min(rozrzuty), (RB["max"] - RB["min"]) * 0.8)
        # ocena F nigdy nie osłabia (Paweł 10.12.2026), wyższe oceny wzmacniają
        self.assertEqual(D["oceny"]["mnoznik"]["F"], 1)
        self.assertEqual(D["oceny"]["mnoznikCiosu"]["F"], 1)
        # wpis do walki: ocena obrażeń mnoży cios, rozrzut broni idzie do stanu gracza
        P = D["przedmioty"][pid]
        dane = LK.nowe(D)
        dane["egzemplarze"] = [{"uid": "K1", "id": pid, "rzadkosc": "rare", "kraina": "las", "kiedy": 1,
                                "statystyki": {"bron": 3}, "oceny": {"bron": "A"}, "rozrzut": 0.27}]
        dane["zalozone"] = {"Weapon": "K1"}
        dane = LK.czyste(D, dane)
        m = LK.mod(D, dane, P["klasa"], {}, False, 0)
        self.assertEqual((m["mnoznik_broni"], m["rozrzut_broni"]), (D["oceny"]["mnoznikCiosu"]["A"], 0.27))
        dane["egzemplarze"][0]["oceny"] = {"bron": "F"}
        m = LK.mod(D, dane, P["klasa"], {}, False, 0)
        self.assertNotIn("mnoznik_broni", m)
        # nie-broń: bez rozrzutu
        zbroja = next(i for i, q in D["przedmioty"].items() if q["slot"] != "Weapon")
        self.assertNotIn("rozrzut", LK.rzut_statystyk(D, zbroja, "rare", "las", [0.5] * 30))

    def test_4g_oceny(self):
        """D-245: wartość rośnie z oceną, wykucie losuje oceny według wag, egzemplarz sprzed ocen dostaje ocenę z wartości."""
        K = D["oceny"]["kolejnosc"]
        self.assertEqual(K, ["F", "D", "C", "B", "A", "S", "SS", "SSS"])
        for pid, P in D["przedmioty"].items():
            for s, b in P["baza"].items():
                if not b:
                    continue
                for r in D["rzadkosci"]["kolejnosc"]:
                    v = [LK.wartosc_oceny(D, pid, r, "las", s, o, False) for o in K]
                    self.assertEqual(v, sorted(v), (pid, s, r))
                    self.assertGreater(v[-1], v[0], (pid, s, r))       # najwyższa ocena zawsze daje więcej niż najniższa
        # rozkład ocen przy wykuciu ≈ wagi
        los = random.Random(245)
        ile = {o: 0 for o in K}
        for _ in range(20000):
            ile[LK.ocena_z_losu(D, los.random())] += 1
        suma = sum(D["oceny"]["wagiWykucia"].values())
        for o in K:
            self.assertAlmostEqual(ile[o] / 20000, D["oceny"]["wagiWykucia"][o] / suma, delta=0.012)
        # egzemplarz sprzed ocen: ocena z wartości, a każdy stopień wyżej daje mu więcej
        pid = "dzungla_kij_do_selfie"
        for r in D["rzadkosci"]["kolejnosc"]:
            for mn in (1, 1.15, 2, 16):
                baza = LK.wartosc_oceny(D, pid, r, "dzungla", "bron", K[0], False)
                e = {"uid": "K1", "id": pid, "rzadkosc": r, "kraina": "dzungla", "statystyki": {"bron": math.floor(baza * mn)}}
                o = LK.ocena_statystyki(D, e, "bron")
                i = LK.indeks_oceny(D, o)
                self.assertLessEqual(LK.wartosc_oceny(D, pid, r, "dzungla", "bron", o, False), e["statystyki"]["bron"])
                if i < len(K):
                    self.assertGreater(LK.wartosc_oceny(D, pid, r, "dzungla", "bron", K[i], False), e["statystyki"]["bron"])

    def test_4h_ulepszanie_na_kole(self):
        """D-245, D-270: losowanie od obecnej oceny po jednym stopniu, pudło niczego nie zabiera, komplet trafień daje ocenę docelową."""
        G = D["oceny"]
        K = G["kolejnosc"]
        self.assertEqual(G["start"], "obecna")
        pid = "dzungla_kij_do_selfie"
        LUCK = D["dodatkowa"]["wartosc"]["dzungla"]  # Karol 18.12 (statystyki ×10): dawniej 6, teraz 6 × skala
        dane = LK.nowe(D)
        dane["egzemplarze"] = [
            {"uid": "K1", "id": pid, "rzadkosc": "epic", "kraina": "dzungla", "kiedy": 1,
             "statystyki": {"bron": LK.wartosc_oceny(D, pid, "epic", "dzungla", "bron", "C", False), "Luck": LUCK},
             "oceny": {"bron": "C", "Luck": "F"}, "dod": "Luck"}]
        dane["zalozone"] = {"Weapon": "K1"}
        dane = LK.czyste(D, dane)
        self.assertEqual(dane["egzemplarze"][0]["oceny"], {"bron": "C", "Luck": "F"})
        self.assertEqual(dane["egzemplarze"][0]["dod"], "Luck")
        for cel in ("F", "D", "C"):
            self.assertEqual(LK.plan_ulepszenia(D, dane, "K1", "bron", cel), (False, "ocena_nie_wyzsza"))
        self.assertEqual(LK.plan_ulepszenia(D, dane, "K1", "Strength", "A"), (False, "zla_statystyka"))
        self.assertEqual(LK.plan_ulepszenia(D, dane, "K1", "bron", "E"), (False, "zla_ocena"))
        self.assertEqual(LK.plan_ulepszenia(D, dane, "K9", "bron", "A"), (False, "nie_masz"))
        ok, pl = LK.plan_ulepszenia(D, dane, "K1", "bron", "A")
        self.assertTrue(ok)
        self.assertEqual(pl["kroki"], ["C", "B"])                    # D-270: od oceny, którą statystyka już ma (C)
        self.assertEqual(pl["szanse"], [G["szansaAwansu"][o] for o in pl["kroki"]])
        self.assertAlmostEqual(pl["szansa"], math.prod(G["szansaAwansu"][o] for o in ["C", "B"]), places=4)
        self.assertEqual(pl["kosztMaks"], 2 * G["kosztRolki"]["dzungla"] * G["mnoznikRolki"]["epic"])
        self.assertEqual(LK.plan_ulepszenia(D, dane, "K1", "bron", "A", True)[1]["kosztMaks"], 2 * G["kosztRolki"]["dzungla"])
        self.assertGreater(pl["potem"], pl["teraz"])
        # komplet trafień
        w, sukces, prz = LK.ulepsz(D, dane, pl, [0.0, G["szansaAwansu"]["B"] - 0.0001])
        self.assertTrue(sukces)
        self.assertEqual([(p["z"], p["na"], p["trafiona"]) for p in prz],
                         [("C", "B", True), ("B", "A", True)])
        e = w["egzemplarze"][0]
        self.assertEqual((e["oceny"]["bron"], e["statystyki"]["bron"], e["ulepszen"]), ("A", pl["potem"], 1))
        self.assertEqual((e["oceny"]["Luck"], e["statystyki"]["Luck"]), ("F", LUCK))    # inne statystyki bez zmian
        self.assertEqual(w["zalozone"], {"Weapon": "K1"})
        self.assertEqual(dane["egzemplarze"][0]["oceny"]["bron"], "C")                # wejście nietknięte
        # pudło na każdej rolce: nic się nie zmienia, przebieg kończy się na pudle
        for k in range(2):
            losy = [0.0] * k + [0.9999] + [0.0] * (1 - k)
            w, sukces, prz = LK.ulepsz(D, dane, pl, losy)
            self.assertFalse(sukces)
            self.assertEqual(len(prz), k + 1)
            self.assertFalse(prz[-1]["trafiona"])
            self.assertEqual(w, dane)
        # statystyka dodatkowa: wartość z krainy × mnożnik oceny
        ok, pl2 = LK.plan_ulepszenia(D, w, "K1", "Luck", "SSS")
        self.assertTrue(ok)
        self.assertEqual(len(pl2["kroki"]), len(K) - 1)
        self.assertEqual(pl2["potem"], math.floor(LUCK * 1 * G["mnoznik"]["SSS"] + 0.5))
        # najwyższa ocena: dalej się nie da
        w3, _s, _p = LK.ulepsz(D, dane, pl2, [0.0] * 7)
        self.assertEqual(LK.plan_ulepszenia(D, w3, "K1", "Luck", "SSS"), (False, "ocena_maks"))
        # częstość kompletu trafień ≈ łączna szansa
        los = random.Random(77)
        traf = sum(1 for _ in range(20000) if LK.ulepsz(D, dane, pl, [los.random() for _ in range(2)])[1])
        self.assertAlmostEqual(traf / 20000, pl["szansa"], delta=0.012)

    def test_4j_zapis_sprzed_skali_mnozony_raz(self):
        """Karol 18.12 (zadanie: statystyki ×10): egzemplarze zapisane przed skalą (pakiet bez skalaStatystyk) mają
        statystyki i bazy × skala po wczytaniu; zapis w bieżącej skali nie mnoży się drugi raz; tarcza bez zmian."""
        X = D["skalaStatystyk"]
        self.assertEqual(X, 10)
        self.assertEqual(LK.nowe(D)["skalaStatystyk"], X)
        stary = {"egzemplarze": [
            {"uid": "K1", "id": "dzungla_kij_do_selfie", "rzadkosc": "epic", "kraina": "dzungla", "kiedy": 1,
             "statystyki": {"bron": 17, "Luck": 6, "tarcza": 0.05}, "bazy": {"bron": 9, "Luck": 6, "tarcza": 0.05},
             "oceny": {"bron": "C", "Luck": "F"}, "dod": "Luck"}],
            "zalozone": {"Weapon": "K1"}}
        raz = LK.czyste(D, stary)
        e = raz["egzemplarze"][0]
        self.assertEqual(raz["skalaStatystyk"], X)
        self.assertEqual(e["statystyki"], {"bron": 17 * X, "Luck": 6 * X, "tarcza": 0.05})
        self.assertEqual(e["bazy"], {"bron": 9 * X, "Luck": 6 * X, "tarcza": 0.05})
        self.assertEqual(e["oceny"], {"bron": "C", "Luck": "F"})
        self.assertEqual(raz["zalozone"], {"Weapon": "K1"})
        self.assertEqual(LK.czyste(D, raz), raz, "drugie wczytanie nic nie mnoży")
        self.assertEqual(LK.czyste(D, dict(stary, skalaStatystyk=X))["egzemplarze"][0]["statystyki"]["bron"], 17)
        for zle in ("10", -1, 0, float("nan")):
            self.assertEqual(LK.mnoznik_skali(D, {"skalaStatystyk": zle}), X)  # złe pole = zapis sprzed skali

    def test_4f_enchanter(self):
        E = D["enchanter"]
        self.assertEqual(E["pula"], ["trucizna", "podpalenie", "mroz", "krwawienie", "piorun", "przebicie"])   # tylko zaklęcia znane silnikowi
        self.assertEqual(E["sloty"], ["Weapon"])
        # stała tabela rzadkości: 60 / 28 / 10 / 2 na równej siatce losów
        n = 10000
        rz = [LK.losuj_zaklecie(D, [(i + 0.5) / n, 0.3])["rzadkosc"] for i in range(n)]
        for r, p in (("common", 60), ("rare", 28), ("epic", 10), ("legendary", 2)):
            self.assertAlmostEqual(rz.count(r) * 100 / n, p, delta=0.05)
        self.assertNotIn("unique", rz)
        ids = {LK.losuj_zaklecie(D, [0.5, x / 10.0])["id"] for x in range(10)}
        self.assertEqual(ids, set(E["pula"]))
        self.assertEqual([LK.szansa_zaklecia(D, r) for r in ("common", "rare", "epic", "legendary")], [0.15, 0.25, 0.35, 0.5])
        # broń z tokenem: koszt według krainy egzemplarza, zbroja odmowa, nowe zaklęcie zastępuje poprzednie
        kl = sorted(D["pule"])[0]
        dane = LK.nowe(D)
        for i, (pid, kr) in enumerate([(D["pule"][kl]["Weapon"]["bagno"][0], "bagno"),
                                       (D["pule"][kl]["Chest"]["las"][0], "las")]):
            dane["egzemplarze"].append({"uid": "K%d" % (i + 1), "id": pid, "rzadkosc": "common", "statystyki": {},
                                        "kraina": kr, "kiedy": 0})
        ok, pl = LK.plan_zaklecia(D, dane, "K1")
        self.assertTrue(ok)
        self.assertEqual(pl["koszt"], 400)
        self.assertEqual(LK.plan_zaklecia(D, dane, "K2"), (False, "tylko_bron"))
        self.assertEqual(LK.plan_zaklecia(D, dane, "K9"), (False, "nie_masz"))
        d1, z1, p1 = LK.zaklnij(D, dane, "K1", [0.99, 0.9])
        self.assertEqual((z1, p1), ({"id": "przebicie", "rzadkosc": "legendary"}, None))
        d2, z2, p2 = LK.zaklnij(D, d1, "K1", [0.1, 0.1])
        self.assertEqual((z2, p2), ({"id": "trucizna", "rzadkosc": "common"}, z1))
        self.assertEqual(LK.egzemplarz(d2, "K1")["zaklecie"], z2)
        self.assertEqual(LK.plan_zaklecia(D, d2, "K1")[1]["poprzednie"], z2)
        # do walki tylko z założonej broni: wpis Modyfikatory ma `zaklecie`, po zdjęciu nie
        _ok, d3 = LK.zaloz(D, d2, kl, 99, "K1")
        self.assertEqual(LK.mod(D, d3, kl, {}, False, 0)["zaklecie"], "trucizna")
        self.assertNotIn("zaklecie", LK.mod(D, d2, kl, {}, False, 0))
        self.assertNotIn("zaklecie", LK.mod(D, d3, "inna", {}, False, 0))
        _ok, d4 = LK.zdejmij(D, d3, "K1")
        self.assertNotIn("zaklecie", LK.mod(D, d4, kl, {}, False, 0))
        self.assertEqual(LK.czyste(D, d3)["egzemplarze"][0]["zaklecie"], z2)


# ------------------------------------------------------------------------------------------------ 5. sprzedaż (D-277)
def _egz(pid, r, kraina, ocena="F", uid="T1", zaklecie=None):
    """Egzemplarz testowy: statystyki z bazy przedmiotu, każda z tą samą oceną."""
    P = D["przedmioty"][pid]
    st = {s: 1 for s in D["statystyki"] if P["baza"].get(s)}
    e = {"uid": uid, "id": pid, "rzadkosc": r, "kraina": kraina, "kiedy": 0, "statystyki": st,
         "oceny": {s: ocena for s in st}}
    if zaklecie:
        e["zaklecie"] = {"id": "trucizna", "rzadkosc": "common"}
    return e


class TestSprzedazy(unittest.TestCase):
    SP = D["sprzedaz"]

    def test_5a_cennik_b(self):
        """Ceny przy ocenie F z notatki (wariant B) i skrajne: Legendary Dżungla SSS 972, Unique Dżungla SSS z zaklęciem."""
        pid = D["pule"]["wojownik"]["Weapon"]["las"][0]
        tabela = {"las": [15, 25, 50, 120, 200], "bagno": [37, 62, 125, 300, 500], "dzungla": [67, 112, 225, 540, 900]}
        for kr, ceny in tabela.items():
            for r, c in zip(D["rzadkosci"]["kolejnosc"], ceny):
                self.assertEqual(LK.cena_sprzedazy(D, _egz(pid, r, kr)), c, (kr, r))
        self.assertEqual(LK.cena_sprzedazy(D, _egz(pid, "legendary", "dzungla", "SSS")), 972)
        self.assertEqual(LK.cena_sprzedazy(D, _egz(pid, "unique", "dzungla", "SSS", zaklecie=True)), 1690)
        self.assertEqual(LK.cena_sprzedazy(D, _egz(pid, "common", "las", zaklecie=True)), 30)        # 15 + 10% ze 150
        # średnia z ocen: dwie statystyki F i SSS → (1 + 1,8) / 2 = 1,4
        e = _egz(pid, "rare", "bagno")
        e["statystyki"] = {"bron": 5, "Luck": 2}
        e["oceny"] = {"bron": "F", "Luck": "SSS"}
        self.assertEqual(LK.cena_sprzedazy(D, e), math.floor(250 * 0.25 * 1.4))
        # najtańszy i najdroższy przedmiot w puli: zawsze ≥ 1 i ≤ kwotaMaks / maksNaRaz (40 naraz mieści się w limicie)
        najw = max(LK.cena_sprzedazy(D, _egz(pid, r, k, "SSS", zaklecie=True)) for r in D["rzadkosci"]["kolejnosc"]
                   for k in D["kolejnoscKrain"])
        self.assertLessEqual(najw * self.SP["maksNaRaz"], self.SP["kwotaMaks"])
        self.assertGreaterEqual(min(LK.cena_sprzedazy(D, _egz(p_, "common", "las")) for p_ in D["przedmioty"]), 1)

    def _oczekiwany_zwrot(self, L):
        """Średnia cena sprzedaży wykucia przy szczęściu L ÷ koszt wykucia (ten sam dla każdej krainy, bez zaklęcia)."""
        K = D["oceny"]["kolejnosc"]
        W = D["oceny"]["wagiWykucia"]
        em = sum(W[o] * self.SP["mnoznikOcen"][o] for o in K) / sum(W[o] for o in K)
        sz = LK.szanse_stale(D, L)
        return sum(sz[r] / 100 * self.SP["udzial"][r] for r in D["rzadkosci"]["kolejnosc"]) * em

    def test_5b_zwrot_mniejszy_niz_koszt(self):
        """Paweł: wykucie i sprzedaż zawsze tracą Rybki — przy stałych szansach (D-283) i z największą premią drzewka."""
        maks = D["szanse"]["drzewko"]["maks"]
        premie = (None, {"rare": maks, "epic": maks, "legendary": maks, "unique": maks})
        zwroty = {i: self._oczekiwany_zwrot(p) for i, p in enumerate(premie)}
        for L, z in zwroty.items():
            self.assertLess(z, 0.7, (L, z))
        # losowo przez prawdziwe wykucie (L.rzut_statystyk z ocenami i statystyką dodatkową) — zgodnie ze wzorem
        los = random.Random(277)
        for L, pr in enumerate(premie):
            sz = LK.szanse_stale(D, pr)
            suma, n = 0, 3000
            for _ in range(n):
                r = LK.losuj_rzadkosc(D, sz, los.random())
                kr = los.choice(D["kolejnoscKrain"])
                pula = [p_ for p_ in D["pule"]["wojownik"]["Chest"][kr]]
                c = LK.cel_w_puli(D, pula, r, los.randint(1, D["pozycji"]), 8, 99)
                pid = c["drabina"][c["szczebel"] - 1][0]
                rz = LK.rzut_statystyk(D, pid, r, kr, [los.random() for _ in range(5 + 2 * len(D["statystyki"]))])
                e = {"uid": "X", "id": pid, "rzadkosc": r, "kraina": kr, "kiedy": 0, **rz}
                suma += LK.cena_sprzedazy(D, e) / D["koszty"]["wykucie"][kr]
            self.assertLess(suma / n, 1)
            self.assertAlmostEqual(suma / n, zwroty[L], delta=0.04, msg=L)

    def test_5b2_rolka_drozsza_dla_rzadszych(self):
        """Karol 1.01.2027: „Im większe rarity w upgraderze tym droższe powinno być”. Każda rzadkość droższa od niższej,
        Common w starej cenie, a w poradniku (podstawowa) cena nie zależy od rzadkości."""
        G = D["oceny"]
        for kr in D["kolejnoscKrain"]:
            ceny = [LK.koszt_rolki(D, {"kraina": kr, "rzadkosc": r}) for r in D["rzadkosci"]["kolejnosc"]]
            self.assertEqual(ceny[0], G["kosztRolki"][kr])
            self.assertEqual(ceny, sorted(set(ceny)), kr)
            self.assertTrue(all(isinstance(c, int) for c in ceny), ceny)
            for r in D["rzadkosci"]["kolejnosc"]:
                self.assertEqual(LK.koszt_rolki(D, {"kraina": kr, "rzadkosc": r}, True), G["kosztRolki"][kr])
        s = open(os.path.join(REPO, "swiat", "kuznia", "zrodla", "SerwerKuzni.server.luau"), encoding="utf-8").read()
        self.assertIn('return gracz:GetAttribute("PoradnikTrwa") == true', s)
        self.assertEqual(s.count("cenaPodstawowa(gracz)"), 3)      # definicja, plany w oknie i samo ulepszenie

    def test_5c_kolo_ocen_sie_nie_zwraca(self):
        """Podniesienie jednej statystyki o stopień dodaje do ceny mniej niż średni koszt tej rolki (koszt ÷ szansa),
        nawet przy jednej statystyce i Unique."""
        G = D["oceny"]
        K = G["kolejnosc"]
        for kr in D["kolejnoscKrain"]:
            for r in D["rzadkosci"]["kolejnosc"]:
                for i in range(len(K) - 1):
                    przyrost = D["koszty"]["wykucie"][kr] * self.SP["udzial"][r] * (
                        self.SP["mnoznikOcen"][K[i + 1]] - self.SP["mnoznikOcen"][K[i]])
                    koszt = G["kosztRolki"][kr] / G["szansaAwansu"][K[i]]
                    self.assertLess(przyrost, koszt, (kr, r, K[i]))

    def test_5d_blokady(self):
        kl = "wojownik"
        bronie = D["pule"][kl]["Weapon"]["las"]
        zbroja = D["pule"][kl]["Chest"]["las"][0]
        dane = LK.nowe(D)
        dane["egzemplarze"] = [_egz(bronie[0], "common", "las", uid="W1"), _egz(bronie[0], "rare", "las", uid="W2"),
                               _egz(zbroja, "common", "las", uid="A1"), _egz(zbroja, "epic", "bagno", uid="A2"),
                               _egz(zbroja, "common", "las", "S", uid="A3"), _egz(bronie[0], "common", "las", uid="W3",
                                                                                 zaklecie=True)]
        dane["zalozone"] = {"Chest": "A1"}
        dane["odkryte"] = {bronie[0]: True}
        dane["nastepny"] = 9
        w = LK.sprzedaz(D, dane, kl, ["A1", "A2", "A3", "W3", "K9", 7, "W1", "W1"], False, 0)
        self.assertEqual(w["odmowy"], {"A1": "zalozony", "A2": "potwierdz", "A3": "potwierdz", "W3": "potwierdz",
                                       "K9": "nie_masz"})
        self.assertEqual(w["sprzedane"], ["W1"])
        self.assertEqual(w["suma"], 15)
        self.assertEqual([e["uid"] for e in w["dane"]["egzemplarze"]], ["W2", "A1", "A2", "A3", "W3"])
        self.assertEqual((w["dane"]["odkryte"], w["dane"]["nastepny"]), (dane["odkryte"], 9))
        self.assertEqual(len(dane["egzemplarze"]), 6)                                   # wejście nietknięte
        # ostatnia broń klasy: trzy bronie, kowal nic → trzecia zostaje; kowal ma broń → wszystkie idą
        w = LK.sprzedaz(D, dane, kl, ["W1", "W2", "W3"], True, 0)
        self.assertEqual((w["sprzedane"], w["odmowy"]), (["W1", "W2"], {"W3": "ostatnia_bron"}))
        w = LK.sprzedaz(D, dane, kl, ["W1", "W2", "W3"], True, 1)
        self.assertEqual((w["sprzedane"], w["odmowy"]), (["W1", "W2", "W3"], {}))
        self.assertEqual(w["suma"], 15 + 25 + 30)
        # cudza klasa: bronie innej klasy nie blokują
        self.assertEqual(LK.sprzedaz(D, dane, "mag", ["W1", "W2", "W3"], True, 0)["odmowy"], {})
        # założona broń zostaje, więc ostatnia z plecaka może iść
        d2 = dict(dane, zalozone={"Weapon": "W2"})
        w = LK.sprzedaz(D, d2, kl, ["W1", "W3", "W2"], True, 0)
        self.assertEqual((w["sprzedane"], w["odmowy"]), (["W1", "W3"], {"W2": "zalozony"}))
        # limit uid na wywołanie i kwota
        uidy = ["X%d" % i for i in range(self.SP["maksNaRaz"])] + ["W1"]
        w = LK.sprzedaz(D, dane, kl, uidy, True, 1)
        self.assertEqual(w["odmowy"]["W1"], "za_duzo")
        self.assertEqual(w["sprzedane"], [])
        Dk = dict(D, sprzedaz=dict(self.SP, kwotaMaks=40))
        w = LK.sprzedaz(Dk, dane, kl, ["W1", "W2", "A1"], True, 1)          # 15 + 25 = 40, A1 założony
        self.assertEqual((w["sprzedane"], w["suma"]), (["W1", "W2"], 40))
        w = LK.sprzedaz(Dk, dane, kl, ["W2", "W3", "W1"], True, 1)           # 25 + 30 > 40 → W3 za_duzo, W1 jeszcze się mieści
        self.assertEqual((w["sprzedane"], w["odmowy"], w["suma"]), (["W2", "W1"], {"W3": "za_duzo"}, 40))
        self.assertEqual(LK.sprzedaz(D, dane, kl, "W1", True, 0)["sprzedane"], [])
        # potwierdzenie: Epic+, zaklęcie, ocena od S — a ocena A i Rare bez zaklęcia nie
        self.assertTrue(LK.potwierdz_sprzedaz(D, _egz(zbroja, "epic", "las")))
        self.assertTrue(LK.potwierdz_sprzedaz(D, _egz(zbroja, "common", "las", "S")))
        self.assertTrue(LK.potwierdz_sprzedaz(D, _egz(bronie[0], "common", "las", zaklecie=True)))
        self.assertFalse(LK.potwierdz_sprzedaz(D, _egz(zbroja, "rare", "dzungla", "A")))

    def test_5e_serwer_i_stan(self):
        """Serwer: cena tylko z profilu, zapis bez egzemplarzy przed przychodem, przywrócenie przy odmowie przychodu;
        źródło przychodu zarejestrowane w stanie gracza, kwotaMaks w jego limicie."""
        s = czytaj(ZRODLA, "SerwerKuzni.server.luau")
        f = s[s.index("local function sprzedaj("):s.index("local AKCJE")]
        self.assertLess(f.index("L.sprzedaz("), f.index("zapisz(gracz, st, w.dane)"))
        self.assertLess(f.index("zapisz(gracz, st, w.dane)"), f.index('"przychod"'))
        self.assertLess(f.index('"przychod"'), f.index("zapisz(gracz, st, stare)"))
        self.assertIn("cena = L.cenaSprzedazy(D, e)", s)
        p_ = s[s.index('elseif akcja == "sprzedaj" then'):]
        self.assertLess(p_.index("st.zajety = true"), p_.index("pcall(sprzedaj"))
        self.assertLess(p_.index("pcall(sprzedaj"), p_.index("zwolnij(gracz, st)"))
        self.assertNotRegex(f, r"\b[abc]\.cena\b")
        zs = czytaj(STAN, "dane.py")
        przychody = re.search(r"^PAKIETY_PRZYCHODOW = (\[[^\]]*\])", zs, re.M).group(1)
        self.assertIn('"%s"' % D["stan"]["zrodloPrzychodu"], przychody)
        self.assertEqual(D["stan"]["zrodloPrzychodu"], D["kontener"])
        limit = int(re.search(r'"przychody": \{"zrodla": list\(PAKIETY_PRZYCHODOW\), "kwota_maks": (\d+)\}', zs).group(1))
        self.assertLessEqual(self.SP["kwotaMaks"], limit)
        self.assertIn('zrodla = { "PetyProba", "Kuznia", "Bizuteria" }', czytaj(STAN, "zrodla", "DaneStanu.luau"))
        for powod in ("nie_masz", "zalozony", "potwierdz", "ostatnia_bron", "za_duzo", "zajety", "nieczynna"):
            self.assertIn(powod, self.SP["teksty"])


# ------------------------------------------------------------------------------------------------ 6. sety za Robuxy
@unittest.skipIf(LM is None, "brak tools/walka/luau_mini.py — Luau nie wykonany")
class TestSetowSklepu(unittest.TestCase):
    """D-333, D-336 (Paweł 24.12.2026): legendarne sety klas za 449 R$ — stała zawartość, raz na konto, do ulepszania."""
    KLASY = {"Warrior": "wojownik", "Scout": "zwiadowca", "Mage": "mag"}

    @classmethod
    def setUpClass(cls):
        import luau_typy as LT
        cls.oferta = LT.modul_danych(os.path.join(REPO, "src", "shared", "SklepRobuxDane.luau"))["Sety"]
        cls.sw, cls.Dl, cls.Ll, cls.Pl = luau_logika()

    def nadaj(self, dane, sid):
        """L.nadajSet w Luau i w Pythonie — ma wyjść to samo."""
        py = LK.nadaj_set(D, dane, sid, 77)
        w = self.sw.wolaj(self.Ll.get("nadajSet"), self.Dl, LM.do_luau(dane), sid, 77.0)
        lu = [LM.z_luau(x) for x in w]
        self.assertEqual((lu[1], lu[2]), (py[1], py[2]), sid)
        self.assertEqual(lu[0]["egzemplarze"] or [], json.loads(json.dumps(py[0]["egzemplarze"])), sid)
        return py

    def test_6a_oferta_zgodna_z_kuznia(self):
        self.assertEqual({s["id"] for s in self.oferta}, set(D["setySklepu"]))
        RB = D["oceny"]["rozrzutBroni"]
        w_pulach = {pid for kl in D["pule"].values() for sl in kl.values() for kr in sl.values() for pid in kr}
        sklepowe = {pid for pid, P in D["przedmioty"].items() if P.get("sklep")}
        self.assertFalse(sklepowe & w_pulach, "setu nie da się wykuć ani wylosować")
        katalog = json.dumps(D["katalog"], ensure_ascii=False)
        for s in self.oferta:
            S = D["setySklepu"][s["id"]]
            self.assertEqual(self.KLASY[s["klasa"]], S["klasa"], s["id"])
            self.assertEqual(sorted(s["przedmioty"]), sorted(c["id"] for c in S["przedmioty"]), s["id"])
            self.assertEqual(s["oceny"], S["ocena"], s["id"])
            self.assertEqual(s["rozrzut"], math.floor((RB["min"] + RB["max"]) / 2 * 100 + 0.5) / 100, s["id"])
            self.assertEqual((s["cena"], s["rodzaj"]), (449, "pass"))
            self.assertGreater(s.get("silnyDo") or 99, s["poziom"])  # pole nieobowiązkowe: bez niego sklep nie podaje poziomu
            for pid in s["przedmioty"]:
                P = D["przedmioty"][pid]
                self.assertEqual((P["klasa"], P["sklep"], P["poziom"]), (S["klasa"], s["id"], s["poziom"]), pid)
                self.assertNotIn('"%s"' % pid, katalog, "katalog kucia bez setu")
        self.assertEqual(sorted(p for s in self.oferta for p in s["przedmioty"]), sorted(sklepowe))
        uidy = [c["uid"] for S in D["setySklepu"].values() for c in S["przedmioty"]]
        self.assertEqual(len(set(uidy)), len(uidy))

    def test_6b_przyznanie_bez_dubli_i_pelny_plecak(self):
        for sid, S in D["setySklepu"].items():
            n = len(S["przedmioty"])
            dane, nowe, brak = self.nadaj(LK.nowe(D), sid)
            self.assertEqual((nowe, brak), (n, 0), sid)
            for e, c in zip(dane["egzemplarze"], S["przedmioty"]):
                self.assertEqual((e["uid"], e["id"], e["rzadkosc"], e["kraina"]), (c["uid"], c["id"], "legendary", S["kraina"]))
                self.assertEqual(set(e["oceny"].values()), {S["ocena"]})
                self.assertEqual(set(e["statystyki"]), {s for s, b in D["przedmioty"][e["id"]]["baza"].items() if b})
                self.assertEqual("rozrzut" in e, D["przedmioty"][e["id"]]["slot"] == "Weapon", e["id"])
            self.assertEqual(LK.czyste(D, json.loads(json.dumps(dane)))["egzemplarze"], dane["egzemplarze"],
                             "zapis i odczyt profilu nic nie gubi")
            self.assertEqual(self.nadaj(dane, sid)[1:], (0, 0), "drugie wywołanie nic nie dodaje")
            # sprzedana część nie wraca, a cena to zawsze 1 Rybka (żadnej maszynki do Rybek)
            kl = S["klasa"]
            w = LK.sprzedaz(D, dane, kl, [c["uid"] for c in S["przedmioty"]], True, 1)
            self.assertEqual((len(w["sprzedane"]), w["suma"], w["odmowy"]), (n, n, {}), sid)
            self.assertEqual(self.nadaj(w["dane"], sid)[1:], (0, 0), "po sprzedaży set nie wraca")
            # pełny plecak: tyle, ile się mieści; reszta przy następnym wywołaniu, każda część raz
            pid = D["pule"][kl]["Weapon"]["las"][0]
            pelny = LK.nowe(D)
            pelny["egzemplarze"] = [_egz(pid, "common", "las", uid="K%d" % i) for i in range(D["egzemplarzeMaks"] - 2)]
            dane, nowe, brak = self.nadaj(pelny, sid)
            self.assertEqual((nowe, brak, len(dane["egzemplarze"])), (2, n - 2, D["egzemplarzeMaks"]))
            dane["egzemplarze"] = dane["egzemplarze"][10:]
            dane, nowe, brak = self.nadaj(dane, sid)
            self.assertEqual((nowe, brak), (n - 2, 0))
            self.assertEqual(sum(1 for e in dane["egzemplarze"] if e["uid"] in {c["uid"] for c in S["przedmioty"]}), n)
        self.assertEqual(self.nadaj(LK.nowe(D), "set_nieznany")[1:], (0, 0))

    def test_6c_ulepszanie_i_sprzedaz_ulepszonej(self):
        """Oceny części rosną jak w zwykłym przedmiocie (F → SSS, rolka w cenie krainy setu), a cena sprzedaży nie."""
        G = D["oceny"]
        for sid, S in D["setySklepu"].items():
            dane = LK.nadaj_set(D, LK.nowe(D), sid, 1)[0]
            for c in S["przedmioty"]:
                e = LK.egzemplarz(dane, c["uid"])
                for st in list(e["statystyki"]):
                    ok, pl = LK.plan_ulepszenia(D, dane, c["uid"], st, "SSS")
                    self.assertTrue(ok, (c, st, pl))
                    self.assertEqual(pl["kosztRolki"], G["kosztRolki"][S["kraina"]] * G["mnoznikRolki"]["legendary"])
                    dane, sukces, _ = LK.ulepsz(D, dane, pl, [0.0] * len(pl["kroki"]))
                    self.assertTrue(sukces)
                    po = LK.egzemplarz(dane, c["uid"])
                    self.assertGreater(po["statystyki"][st], e["statystyki"][st], (c, st))
                    self.assertEqual(po["oceny"][st], "SSS")
                self.assertEqual(LK.cena_sprzedazy(D, LK.egzemplarz(dane, c["uid"])), D["sprzedaz"]["najmniej"])
                self.assertTrue(LK.potwierdz_sprzedaz(D, LK.egzemplarz(dane, c["uid"])), "sprzedaż zawsze z pytaniem")
            self.assertEqual(LK.czyste(D, json.loads(json.dumps(dane)))["egzemplarze"], dane["egzemplarze"])

    def test_6d_legendy_nastepnej_krainy_wygrywaja(self):
        """Kryterium Pawła: set wyprzedza grę o jedną krainę, potem ustępuje — legenda Dżungli (F) bije część setu (F)
        w cios broni w każdej klasie, a legenda Lasu nie."""
        for sid, S in D["setySklepu"].items():
            bron = next(c["id"] for c in S["przedmioty"] if D["przedmioty"][c["id"]]["slot"] == "Weapon")
            cios = LK.wartosc_oceny(D, bron, "legendary", S["kraina"], "bron", "F", False, dict(D["przedmioty"][bron]["baza"]))

            def najlepsza(kr):
                return max(LK.wartosc_oceny(D, p, "legendary", kr, "bron", "F", False, dict(D["przedmioty"][p]["baza"]))
                           for p in D["pule"][S["klasa"]]["Weapon"][kr] if D["przedmioty"][p]["stopien"] == "legendary")
            self.assertGreater(cios, najlepsza("las"), sid)
            self.assertLess(cios, najlepsza("dzungla"), sid)

    def test_6e_serwer_wola_tylko_sklep(self):
        s = czytaj(ZRODLA, "SerwerKuzni.server.luau")
        f = s[s.index("local function setZaRobuxy("):s.index("-- skrót testera")]
        self.assertLess(f.index("st.zajety"), f.index("L.nadajSet("))
        self.assertLess(f.index("L.nadajSet("), f.index("zapisz(gracz, st, w)"))
        self.assertIn('elseif polecenie == "set" then', s[s.index("sygnalSklepu.OnInvoke"):])
        self.assertNotIn("setZaRobuxy", s[s.index("local AKCJE"):s.index("local sygnalPoradnika")], "klient tego nie wywoła")


@unittest.skipIf(LM is None, "brak tools/walka/luau_mini.py — Luau nie wykonany")
class TestLustraSprzedazy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sw, cls.Dl, cls.Ll, cls.Pl = luau_logika()

    def wolaj(self, nazwa, *argi):
        w = self.sw.wolaj(self.Ll.get(nazwa), *[a if isinstance(a, LM.Tabela) else LM.do_luau(a) for a in argi])
        return [LM.z_luau(x) for x in w]

    def test_5f_losowo(self):
        los = random.Random(2770)
        klasy = sorted(D["pule"])
        pids = sorted(D["przedmioty"])
        K = D["oceny"]["kolejnosc"]

        def norm(v):
            return json.loads(json.dumps(v))
        for i in range(120):
            dane = LK.nowe(D)
            for j in range(los.randint(1, 8)):
                pid = los.choice(pids)
                e = _egz(pid, los.choice(D["rzadkosci"]["kolejnosc"]), los.choice(D["kolejnoscKrain"]), uid="K%d" % j,
                         zaklecie=los.random() < 0.2)
                e["oceny"] = {s: los.choice(K) for s in e["statystyki"]}
                if los.random() < 0.2:
                    del e["oceny"]                                           # egzemplarz sprzed ocen
                dane["egzemplarze"].append(e)
            for e in dane["egzemplarze"]:
                if los.random() < 0.3:
                    dane["zalozone"][D["przedmioty"][e["id"]]["slot"]] = e["uid"]
            uidy = [los.choice(["K0", "K1", "K2", "K3", "K4", "K5", "K6", "K7", "K9", 5]) for _ in range(los.randint(0, 9))]
            if i % 10 == 0:
                uidy = ["X%d" % n for n in range(D["sprzedaz"]["maksNaRaz"] - 1)] + uidy
            kl = los.choice(klasy + ["inna"])
            pot = los.choice([True, False, None])
            bk = los.choice([0, 1, 2, None])
            py = LK.sprzedaz(D, dane, kl, uidy, pot, bk)
            lu = self.wolaj("sprzedaz", self.Dl, dane, kl, uidy, pot, bk)[0]
            self.assertTrue(rowne(norm(py), lu), (i, py, lu))
            for e in dane["egzemplarze"]:
                self.assertEqual(LK.cena_sprzedazy(D, e), self.wolaj("cenaSprzedazy", self.Dl, e)[0])
                self.assertEqual(LK.potwierdz_sprzedaz(D, e), self.wolaj("potwierdzSprzedaz", self.Dl, e)[0])


if __name__ == "__main__":
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    unittest.main(verbosity=1)
