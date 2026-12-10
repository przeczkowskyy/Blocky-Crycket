#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testy kuźni bez Studio (D-214, swiat/kuznia).

    python -B swiat/kuznia/testy/test_kuzni.py

1. Dane: DaneKuzni.luau aktualny; 15 składników = 15 gatunków potworów krain; pula bez stopnia startowego.
2. Kontrola Luau: bilans bloków, strażnik Studio, zakazane wywołania, czysta logika, parser luau_mini, klient nie
   wysyła rzadkości ani statystyk (sprawdza serwer — tu: serwer nie czyta ich z argumentów).
3. Lustro: LogikaKuzni.luau w luau_mini = logika_kuzni.py — przypadki wzorcowe i 400 losowych wywołań.
4. Balans i reguły: szanse z tabeli (interpolacja), połowa szczęścia z niższej krainy, ochrona (pierwsze ≥ Rare,
   po 10 bez Epic → Epic), rozkład rzadkości z losowania, statystyki (Legendary ≥ 1,5× Common), wejście 4–16.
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
        self.assertEqual(len(D["skladniki"]), 15)
        self.assertEqual(set(D["gatunki"]), {s["gatunek"] for s in D["skladniki"]})
        self.assertLessEqual(set(D["gatunki"]), DANE.gatunki_potworow())
        for k in D["kolejnoscKrain"]:
            rangi = sorted(s["ranga"] for s in D["skladniki"] if s["kraina"] == k)
            self.assertEqual(rangi, ["rzadki", "straznik", "zwykly", "zwykly", "zwykly"], k)

    def test_1c_pula(self):
        for pid, P in D["przedmioty"].items():
            self.assertIn(P["kraina"], D["krainy"], pid)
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
        for _ in range(400):
            dane = LK.nowe(D)
            dane = LK.dodaj_skladniki(D, dane, {i: los.randint(2, 8) for i in ids if los.random() < 0.8})
            dane["wykuc"] = los.choice([0, 1, 5, 20])
            dane["bezEpika"] = los.randint(0, 11)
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
        T = D["szanse"]["tabela"]
        U = D["szanse"]["unique"]
        for wiersz in T[1:]:
            s = LK.szanse_z_tabeli(D, wiersz[0])
            u = U["procent"] if U["aktywne"] and wiersz[0] >= U["od"] else 0  # Unique zabiera z Common
            self.assertAlmostEqual(s["common"], wiersz[1] - u, places=6)
            self.assertAlmostEqual(s["unique"], u, places=6)
            self.assertAlmostEqual(s["legendary"], wiersz[4], places=6)
        s = LK.szanse_z_tabeli(D, 32)  # w pół drogi 16 → 48
        self.assertAlmostEqual(s["epic"], (11.5 + 26) / 2, places=6)
        self.assertEqual(LK.szanse_z_tabeli(D, 1000), LK.szanse_z_tabeli(D, 192))
        for x in (4, 7.5, 16, 50, 192):
            self.assertAlmostEqual(sum(LK.szanse_z_tabeli(D, x).values()), 100, places=6)
        # Q166 (b), Paweł 5.12: Unique bardzo rzadkie — tylko od progu szczęścia, poniżej zero
        self.assertEqual(LK.szanse_z_tabeli(D, U["od"] - 1)["unique"], 0)
        self.assertLessEqual(LK.szanse_z_tabeli(D, 192)["unique"], 1)

    def test_4b_polowa_z_nizszej_krainy(self):
        serce, luska = "serce_gaju", "luska_weza"
        self.assertEqual(LK.szczescie(D, "las", {serce: 4}), 48)
        self.assertEqual(LK.szczescie(D, "dzungla", {serce: 4}), 24)
        self.assertEqual(LK.szczescie(D, "las", {luska: 4}), 48)  # wyższa kraina niż token — pełne
        self.assertEqual(LK.szczescie(D, "bagno", {"kula_slime": 3}), 1.5)
        self.assertEqual(LK.szczescie(D, "las", {"kula_slime": 4}), 4)
        self.assertEqual(LK.szczescie(D, "dzungla", {serce: 4, luska: 4, "perla_topieli": 4, "plyta_pancernika": 4}),
                         24 + 48 + 24 + 16)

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
        self.assertEqual(LK.plan(D, pelne, "wojownik", "bagno", "Weapon", {s[0]: 4}, tok), (False, "brak_tokenu"))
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
            rz.append(e["rzadkosc"])
        self.assertIn(rz[0], ("rare", "epic", "legendary"))
        # nigdy 11 z rzędu bez Epic (ochrona po 10)
        bez = 0
        for r in rz[1:]:
            bez = 0 if r in ("epic", "legendary", "unique") else bez + 1
            self.assertLessEqual(bez, 10)
        self.assertGreater(rz.count("common") / len(rz), 0.6)  # L = 4: 85% Common (minus ochrona)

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
        """D-245: losowanie od F po jednym stopniu, pudło niczego nie zabiera, komplet trafień daje ocenę docelową."""
        G = D["oceny"]
        K = G["kolejnosc"]
        self.assertEqual(G["start"], "F")
        pid = "dzungla_kij_do_selfie"
        dane = LK.nowe(D)
        dane["egzemplarze"] = [
            {"uid": "K1", "id": pid, "rzadkosc": "epic", "kraina": "dzungla", "kiedy": 1,
             "statystyki": {"bron": LK.wartosc_oceny(D, pid, "epic", "dzungla", "bron", "C", False), "Luck": 6},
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
        self.assertEqual(pl["kroki"], ["F", "D", "C", "B"])          # zawsze od F, choć statystyka ma już C
        self.assertEqual(pl["szanse"], [G["szansaAwansu"][o] for o in pl["kroki"]])
        self.assertAlmostEqual(pl["szansa"], math.prod(G["szansaAwansu"][o] for o in ["F", "D", "C", "B"]), places=4)
        self.assertEqual(pl["kosztMaks"], 4 * G["kosztRolki"]["dzungla"])
        self.assertGreater(pl["potem"], pl["teraz"])
        # komplet trafień
        w, sukces, prz = LK.ulepsz(D, dane, pl, [0.0, 0.5, 0.69, 0.5499])
        self.assertTrue(sukces)
        self.assertEqual([(p["z"], p["na"], p["trafiona"]) for p in prz],
                         [("F", "D", True), ("D", "C", True), ("C", "B", True), ("B", "A", True)])
        e = w["egzemplarze"][0]
        self.assertEqual((e["oceny"]["bron"], e["statystyki"]["bron"], e["ulepszen"]), ("A", pl["potem"], 1))
        self.assertEqual((e["oceny"]["Luck"], e["statystyki"]["Luck"]), ("F", 6))    # inne statystyki bez zmian
        self.assertEqual(w["zalozone"], {"Weapon": "K1"})
        self.assertEqual(dane["egzemplarze"][0]["oceny"]["bron"], "C")                # wejście nietknięte
        # pudło na każdej rolce: nic się nie zmienia, przebieg kończy się na pudle
        for k in range(4):
            losy = [0.0] * k + [0.9999] + [0.0] * (3 - k)
            w, sukces, prz = LK.ulepsz(D, dane, pl, losy)
            self.assertFalse(sukces)
            self.assertEqual(len(prz), k + 1)
            self.assertFalse(prz[-1]["trafiona"])
            self.assertEqual(w, dane)
        # statystyka dodatkowa: wartość z krainy × mnożnik oceny
        ok, pl2 = LK.plan_ulepszenia(D, w, "K1", "Luck", "SSS")
        self.assertTrue(ok)
        self.assertEqual(len(pl2["kroki"]), len(K) - 1)
        self.assertEqual(pl2["potem"], math.floor(6 * 1 * G["mnoznik"]["SSS"] + 0.5))
        # najwyższa ocena: dalej się nie da
        w3, _s, _p = LK.ulepsz(D, dane, pl2, [0.0] * 7)
        self.assertEqual(LK.plan_ulepszenia(D, w3, "K1", "Luck", "SSS"), (False, "ocena_maks"))
        # częstość kompletu trafień ≈ łączna szansa
        los = random.Random(77)
        traf = sum(1 for _ in range(20000) if LK.ulepsz(D, dane, pl, [los.random() for _ in range(4)])[1])
        self.assertAlmostEqual(traf / 20000, pl["szansa"], delta=0.012)

    def test_4f_enchanter(self):
        E = D["enchanter"]
        self.assertEqual(E["pula"], ["trucizna", "podpalenie"])   # tylko zaklęcia znane silnikowi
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
        self.assertEqual((z1, p1), ({"id": "podpalenie", "rzadkosc": "legendary"}, None))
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


if __name__ == "__main__":
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    unittest.main(verbosity=1)
