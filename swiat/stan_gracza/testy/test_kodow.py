# -*- coding: utf-8 -*-
"""Kody promocyjne (Karol 2.01.2027, zadanie: kody z filmów) bez Roblox Studio:

    python -B swiat/stan_gracza/testy/test_kodow.py

TestZasad: czyste funkcje src/server/KodyGry (wpis listy, decyzja, kolejka, numer) i magazyn z atrapą DataStore.
TestSerwera: prawdziwe src/server/Opcje i SerwerStanu z zapisem na jednej atrapie Roblox (test_sklepu_robux.Serwer):
lista i jej awarie, kod w poradniku wypłacony po wyzerowaniu walut (także po powrocie na inny serwer), nieudana wypłata,
numer miejsca, stare profile. TestNarzedzia: skrypty Luau z tools/kody_gry.py. TestPlikow: kolejność końca poradnika w jego serwerze, składnia plików klienta, brak
prawdziwych kodów w repo. W testach wyłącznie kody przykładowe (PRZYKLAD…).
"""
import importlib.util
import json
import os
import re
import sys
import unittest

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("test_sklepu_robux_k", os.path.join(TU, "test_sklepu_robux.py"))
TS = importlib.util.module_from_spec(_s)
_s.loader.exec_module(TS)
LM, LT, AR = TS.LM, TS.LT, TS.AR
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TU)))
SRC = os.path.join(REPO, "src")
WZORY = {"%s+": r"[ \t\r\n\f\v]+", "[^A-Z0-9_%-]": r"[^A-Z0-9_\-]"}   # tylko wzorce użyte w KodyGry


def czytaj(*sciezka):
    with open(os.path.join(*sciezka), encoding="utf-8-sig") as f:
        return f.read().replace("\r\n", "\n")


def biblioteka(it):
    """Funkcje Luau, których nie ma w luau_mini, a używa ich KodyGry albo Opcje."""
    g = it.globalne.z

    def gsub(st, wzor, na):
        w, n = re.subn(WZORY[wzor], na, st)
        return w, float(n)

    def find(st, wzor, *_a):
        m = re.search(WZORY[wzor], st)
        return (float(m.start() + 1), float(m.end())) if m else None
    g["string"].set("gsub", gsub)
    g["string"].set("find", find)
    g["string"].set("upper", lambda st: st.upper())
    g["math"].set("random", lambda *_a: 0.5)
    g["math"].set("clamp", LM.zacisk)
    g["select"] = lambda co, *a: float(len(a)) if co == "#" else tuple(a[int(co) - 1:])
    if g.get("ipairs") is None:
        g["ipairs"] = lambda t: AR.lista([t.get(float(i + 1)) for i in range(int(t.dlugosc()))])


class Kody:
    """Atrapa DataStore wspólna dla serwerów: nazwa magazynu → klucz → wartość. bledy = { klucz: ile razy padnie }
    („*” = każdy); wtracenie = funkcja wołana raz między odczytem a zapisem UpdateAsync (drugi serwer w tej samej
    chwili) — jak w Roblox przekształcenie idzie wtedy jeszcze raz na świeżej wartości."""

    def __init__(self):
        self.dane, self.user_ids, self.bledy, self.wywolania, self.wtracenie = {}, {}, {}, [], None

    def magazyn(self, wolaj, nazwa):
        d = self.dane.setdefault(nazwa, {})
        t = LM.Tabela()

        def start(co, klucz):
            self.wywolania.append((co, nazwa, klucz))
            for k in (klucz, "*"):
                if self.bledy.get(k, 0) > 0:
                    self.bledy[k] -= 1
                    raise LM.BladLuau("502: atrapa niedostępna")

        def get(_s, klucz, *_a):
            start("Get", klucz)
            return LM.do_luau(d.get(klucz))

        def update(_s, klucz, fn):
            start("Update", klucz)
            while True:
                stary = d.get(klucz)
                w = wolaj(fn, LM.do_luau(stary))
                if self.wtracenie:
                    h, self.wtracenie = self.wtracenie, None
                    h()
                if d.get(klucz) == stary:
                    break
            if not w or w[0] is None:
                return None
            d[klucz] = LM.z_luau(w[0])
            if len(w) > 1:
                self.user_ids[klucz] = LM.z_luau(w[1])
            return w[0]
        t.set("GetAsync", get)
        t.set("UpdateAsync", update)
        return t


class TestZasad(unittest.TestCase):
    def setUp(self):
        self.it = LM.Interpreter()
        biblioteka(self.it)
        self.K = LT.wykonaj(self.it, czytaj(SRC, "server", "KodyGry.luau"), "KodyGry")[0]
        self.log = []

    def f(self, nazwa, *a):
        return [LM.z_luau(x) for x in self.it.wywolaj(self.K.get(nazwa), [LM.do_luau(x) for x in a])]

    def nowy(self, kody, budzet=None):
        s = LM.Tabela()
        s.set("magazyn", lambda n: kody.magazyn(lambda fn, *a: self.it.wywolaj(fn, list(a)), n))
        s.set("teraz", lambda: 1000.0)
        s.set("log", self.log.append)
        if budzet is not None:
            s.set("budzet", lambda: float(budzet))
        o = self.it.wywolaj(self.K.get("nowy"), [s])[0]
        return o, lambda n, *a: [LM.z_luau(x) for x in self.it.wywolaj(o.get(n), [LM.do_luau(x) for x in a])]

    def test_z1_wpis(self):
        dobry = {"rybki": 500, "diamenty": 10, "miejsce": True, "wygasa": 99}
        self.assertEqual(self.f("wpis", dobry)[0], dobry)
        self.assertEqual(self.f("wpis", {"rybki": 999999, "diamenty": 101.7})[0], {"rybki": 5000, "diamenty": 100, "miejsce": False})
        self.assertEqual(self.f("wpis", {"diamenty": 3.9})[0], {"rybki": 0, "diamenty": 3, "miejsce": False})
        self.assertEqual(self.f("wpis", {"miejsce": True})[0]["miejsce"], True)
        for zly, powod in (({"rybki": -1}, "zla_kwota"), ({"rybki": "5"}, "zla_kwota"), ({"rybki": float("nan")}, "zla_kwota"),
                           ({"diamenty": float("inf")}, "zla_kwota"), ({}, "pusty"), ({"rybki": 0}, "pusty"), (5, "zly_wpis"),
                           ({"rybki": 5, "miejsce": 1}, "zle_miejsce"), ({"rybki": 5, "wygasa": "jutro"}, "zly_termin")):
            self.assertEqual(self.f("wpis", zly), [None, powod], zly)

    def test_z2_lista(self):
        self.assertEqual(self.f("czystaLista", None), [{}, {}])
        for zepsuta in (5, "x", {}, {"kody": 1}):
            self.assertIsNone(self.f("czystaLista", zepsuta)[0])
        lista, uwagi = self.f("czystaLista", {"kody": {"PRZYKLAD1": {"rybki": 5}, "przyklad2": {"rybki": 5},
                                                       "PRZYKLAD3": {"rybki": -5}, "ZA DLUGI": {"rybki": 1}}})
        self.assertEqual(list(lista), ["PRZYKLAD1"])
        self.assertEqual(len(uwagi), 3)
        self.assertNotIn("PRZYKLAD3", " ".join(uwagi), "dziennik bez całych kodów")
        dane = LT.wykonaj(self.it, czytaj(SRC, "shared", "OpcjeDane.luau"), "OpcjeDane")[0]
        self.assertEqual(self.K.get("KodMaks"), dane.get("KodMaks"))

    def test_z3_decyzja(self):
        s = {"wczytane": True, "kody": {"UZYTY": True}, "czeka": [{"k": "CZEKA"}]}
        d = {"rybki": 5, "diamenty": 0, "miejsce": False}

        def co(kod, def_=d, znana=True, teraz=10, p="po", stan=s):
            return self.f("decyzja", stan, kod, def_, znana, teraz, p)[0]
        self.assertEqual(co("K1"), "wyplac")
        self.assertEqual(co("K1", p="trwa"), "odloz")
        self.assertEqual(co("K1", p="niewiadomo"), "za_szybko")
        self.assertEqual(co("K1", stan=dict(s, wczytane=False)), "wczytywanie")
        for p in ("po", "trwa", "niewiadomo"):
            self.assertEqual(co(None, None, p=p), "zly")
            self.assertEqual(co("K1", None, p=p), "zly", "nieważny kod także w poradniku")
            self.assertEqual(co("K1", None, znana=False, p=p), "blad", "listy nigdy nie wczytano")
            self.assertEqual(co("UZYTY", None, znana=False, p=p), "uzyty")
            self.assertEqual(co("CZEKA", p=p), "czeka")
            self.assertEqual(co("K1", dict(d, wygasa=10), p=p), "wygasl")
        self.assertEqual(co("K1", dict(d, wygasa=11)), "wyplac")
        self.assertEqual(co("K1", p="trwa", stan=dict(s, czeka=[{"k": "C%d" % i} for i in range(5)])), "pelno")

    def test_z4_kolejka(self):
        w = self.f("odloz", [], "PRZYKLAD1", {"rybki": 5, "diamenty": 2, "miejsce": True})[0]
        self.assertEqual(w, [{"k": "PRZYKLAD1", "r": 5, "g": 2, "m": True}])
        self.assertEqual(self.f("kolejka", w + w + [{"k": "male"}, 7, {"k": "PRZYKLAD2", "r": -1}, {"r": 5}], {})[0], w)
        self.assertEqual(self.f("kolejka", w, {"PRZYKLAD1": True})[0], {}, "użyty nie wraca")
        self.assertEqual(self.f("kolejka", None, {})[0], {})
        self.assertEqual(self.f("zdejmij", w, "PRZYKLAD1")[0], {})

    def test_z5_numery(self):
        self.assertEqual([self.f("nastepnyNumer", x) for x in (None, 0, 2, 41, 99, 100, 500)], [[3], [3], [3], [42], [100], [None], [None]])
        kody = Kody()
        o, f = self.nowy(kody)
        kody.wtracenie = lambda: self.assertEqual(f("numer", 7), ["ok", 3])   # drugi serwer w tej samej chwili
        self.assertEqual(f("numer", 5), ["ok", 4])
        self.assertEqual(f("numer", 5), ["ok", 4], "drugi raz ten sam numer")
        self.assertEqual((kody.dane["KodyGry"]["licznik_miejsc"], kody.user_ids["miejsce_5"]), (4, [5]))
        self.assertEqual(kody.dane["KodyMiejsca"]["miejsce_5"], {"nr": 4, "czas": 1000})
        kody.bledy = {"licznik_miejsc": 1}
        self.assertEqual(f("numer", 8)[0], "blad")
        kody.bledy = {}
        numery = [f("numer", 100 + i) for i in range(98)]
        self.assertEqual([n[1] for n in numery[:96]], list(range(5, 101)))
        self.assertEqual([n[0] for n in numery[96:]], ["brak", "brak"])
        kody.dane["KodyGry"]["licznik_miejsc"] = "x"
        self.assertEqual(f("numer", 999)[0], "blad", "zepsuty licznik nie startuje od nowa")

    def test_z6_numer_bez_klucza(self):
        kody = Kody()
        o, f = self.nowy(kody)
        f("numer", 1)
        stary = kody.magazyn
        # licznik działa, klucz gracza nie: numer wraca z „blad”, a następna próba dopisuje sam klucz
        zly = {"n": 1}

        def magazyn(w, nazwa):
            t = stary(w, nazwa)
            if nazwa == "KodyMiejsca" and zly["n"]:
                def update(*_a):
                    raise LM.BladLuau("502")
                t.set("UpdateAsync", update)
            return t
        kody.magazyn = magazyn
        self.assertEqual(f("numer", 2), ["blad", 4])
        zly["n"] = 0
        self.assertEqual(f("numer", 2, 4), ["ok", 4])
        self.assertEqual(kody.dane["KodyGry"]["licznik_miejsc"], 4, "licznik ruszony raz")

    def test_z7_lista_i_uzycia(self):
        kody = Kody()
        kody.dane["KodyGry"] = {"lista": {"kody": {"PRZYKLAD1": {"rybki": 5}}}}
        o, f = self.nowy(kody)
        kody.bledy = {"lista": 2}
        self.assertEqual((f("odswiez"), f("odswiez")), ([False], [False]))
        self.assertIsNone(o.get("lista"))
        self.assertEqual(len(self.log), 1, "ta sama awaria raz w dzienniku")
        self.assertEqual(f("odswiez"), [True])
        kody.bledy = {"lista": 1}
        self.assertEqual(f("odswiez"), [False])
        kody.dane["KodyGry"]["lista"] = "zepsuta"
        self.assertEqual(f("odswiez"), [False])
        self.assertIn("PRZYKLAD1", LM.z_luau(o.get("lista")), "zostaje ostatnia dobra lista")
        for _ in range(3):
            f("policz", "PRZYKLAD1")
        kody.bledy = {"uzycia": 1}
        self.assertEqual(f("zapiszUzycia"), [False])
        f("policz", "PRZYKLAD1")
        self.assertEqual((f("zapiszUzycia"), f("zapiszUzycia")), ([True], [True]))
        self.assertEqual(kody.dane["KodyGry"]["uzycia"], {"PRZYKLAD1": 4})
        _o, g = self.nowy(Kody(), budzet=2)
        self.assertEqual((g("odswiez"), g("numer", 5)), ([False], ["blad", None]), "mały budżet: pierwszeństwo ma zapis graczy")


class Serwer(TS.Serwer):
    """serwer gry ze stanem gracza i Opcjami; poradnik = pusty kontener, resztę robią metody niżej"""

    def __init__(self, magazyn, kody, **k):
        super().__init__(magazyn, pety=False, kuznia=False, **k)
        sw, it = self.sw, self.sw.it
        biblioteka(it)
        rt = LM.Tabela()
        for n in ("StandardRead", "StandardWrite", "UpdateAsync"):
            rt.set(n, n)
        it.globalne.z["Enum"].set("DataStoreRequestType", rt)
        stare = sw.uslugi["DataStoreService"].t.get("GetDataStore")
        sw.uslugi["DataStoreService"].t.set("GetDataStore", lambda s, n, *a: (
            kody.magazyn(sw.wolaj, n) if n.startswith("Kody") else sw.wolaj(stare, s, n, *a)[0]))
        sw.modul(self.shared, "OpcjeDane", wartosc=LT.wykonaj(it, czytaj(SRC, "shared", "OpcjeDane.luau"), "OpcjeDane")[0])
        sw.modul(self.shared, "Changelog", wartosc=LM.do_luau([{"id": "w1"}]))
        serwer = AR.Inst(sw, "Server", "Folder")
        sw.modul(serwer, "KodyGry", wartosc=LT.wykonaj(it, czytaj(SRC, "server", "KodyGry.luau"), "KodyGry")[0])
        sw.modul(serwer, "Telemetria", wartosc=LM.Tabela())
        self._skrypt(serwer)
        AR.Inst(sw, "Poradnik", "Folder", sw.workspace)
        self.psuj_wyplate = False
        nagroda = self.sw.instancje[id(sw.workspace.dziecko("StanGracza"))].t.get("FindFirstChild")(None, "Sygnaly")
        f = self.sw.instancje[id(nagroda)].dziecko("SterowanieSerwera")
        invoke = f.get("Invoke")
        f.set("Invoke", lambda s, p, *a: LM.do_luau({"ok": False, "powod": "atrapa"}) if p == "nagroda" and self.psuj_wyplate
              else sw.wolaj(invoke, s, p, *a)[0])
        LT.wykonaj(it, czytaj(SRC, "server", "Opcje.server.luau"), "Opcje.server.luau")

    def kod(self, g, tekst, krok=3):
        self.sw.krok(krok)
        return LM.z_luau(self.sw.wolaj(self.sw.replicated.dziecko("Opcje").get("OnServerInvoke"), g.t, "kod", tekst)[0])

    def waluty(self, g):
        return g.atrybuty.get("Gold") or 0, g.atrybuty.get("Gems") or 0

    def zdarzenia_kodow(self):
        return [a for n, _g, a in self.sw.do_klienta if n == "OpcjeZdarzenie"]

    def start_poradnika(self, g):
        """jak SerwerPoradnika.aktywuj: atrybut i wpis w profilu, dar Rybek króla"""
        g.ustaw("PoradnikTrwa", True)
        self.sygnal("StanGracza", "DanePakietu", "zapisz", g.t, "poradnik", {"v": 1, "krok": "krol", "koniec": False})
        self.sygnal("StanGracza", "SterowanieSerwera", "nagroda", g.t, {"zloto": 715, "gemy": 20}, "Poradnik")

    def koniec_poradnika(self, g):
        """kolejność jak w SerwerPoradnika.ustawKrok (pilnuje jej TestPlikow): profil → zerowanie → PoradnikTrwa = false"""
        self.sygnal("StanGracza", "DanePakietu", "zapisz", g.t, "poradnik", {"v": 1, "krok": "gotowe", "koniec": True})
        self.sygnal("StanGracza", "SterowanieSerwera", "po_poradniku", g.t, {"gemyZostaje": 0})
        g.ustaw("PoradnikTrwa", False)


def lista(**kody):
    k = Kody()
    k.dane["KodyGry"] = {"lista": {"kody": kody}}
    return k


DOBRY = {"rybki": 500, "diamenty": 10, "miejsce": True}


@unittest.skipIf(LM is None, "brak tools/walka/luau_mini.py")
class TestSerwera(unittest.TestCase):
    def wzor(self, kody, m=None, **k):
        s = Serwer(m or AR.Magazyn(), kody, studio=False, **k)
        return s, s.dolacz()

    def test_s1_po_poradniku_od_razu(self):
        kody = lista(PRZYKLAD1=DOBRY, STARY1={"rybki": 5, "wygasa": 1})
        s, g = self.wzor(kody)
        s.sygnal("StanGracza", "DanePakietu", "zapisz", g.t, "poradnik", {"koniec": True})
        przed = s.waluty(g)
        self.assertEqual(s.kod(g, " przyklad1 "), {"ok": True, "tekst": "Code redeemed!", "nagroda": {"rybki": 500, "diamenty": 10}})
        self.assertEqual(s.waluty(g), (przed[0] + 500, przed[1] + 10))
        self.assertEqual(s.kod(g, "PRZYKLAD1", krok=0.5)["powod"], "za_szybko", "limit prób zostaje")
        self.assertEqual(s.kod(g, "PRZYKLAD1")["tekst"], "Already used")
        self.assertEqual(s.kod(g, "STARY1")["tekst"], "Code expired")
        self.assertEqual(s.kod(g, "NIEMA")["tekst"], "Invalid code")
        self.assertEqual(s.kod(g, "PROBA")["tekst"], "Invalid code", "kod próbny tylko w Studio")
        self.assertEqual(s.waluty(g), (przed[0] + 500, przed[1] + 10))
        self.assertEqual(g.atrybuty.get("Miejsce100"), 3)
        self.assertEqual(s.zdarzenia_kodow(), [["miejsce", 3]])
        self.assertEqual(s.pakiet(g, "opcje")["nr"], 3)
        s.sw.krok(400)
        self.assertEqual(kody.dane["KodyGry"]["uzycia"], {"PRZYKLAD1": 1})
        self.assertNotIn("KodyGry_Studio", kody.dane)
        odczyty = [w for w in kody.wywolania if w == ("Get", "KodyGry", "lista")]
        self.assertLess(len(odczyty), 9, "odczyt listy ok. raz na minutę")

    def test_s2_lista_niedostepna(self):
        kody = lista(PRZYKLAD1=DOBRY)
        kody.bledy = {"lista": 2}
        s = Serwer(AR.Magazyn(), kody, studio=False)
        g = s.dolacz()
        s.sygnal("StanGracza", "DanePakietu", "zapisz", g.t, "poradnik", {"koniec": True})
        self.assertEqual(s.kod(g, "PRZYKLAD1")["tekst"], "Try again later")
        s.sw.krok(40)
        kody.dane["KodyGry"]["lista"]["kody"]["PRZYKLAD2"] = {"rybki": 7}      # nowy kod bez publikacji gry
        self.assertTrue(s.kod(g, "PRZYKLAD1")["ok"])
        s.sw.krok(80)
        kody.bledy = {"lista": 99}
        s.sw.krok(200)
        self.assertEqual(s.kod(g, "PRZYKLAD2")["nagroda"], {"rybki": 7, "diamenty": 0})

    def test_s3_w_poradniku_i_po_nim(self):
        kody = lista(PRZYKLAD1=DOBRY)
        s, g = self.wzor(kody)
        s.start_poradnika(g)
        self.assertEqual(s.kod(g, "NIEMA")["tekst"], "Invalid code")
        w = s.kod(g, "PRZYKLAD1")
        self.assertEqual((w["ok"], w["tekst"]), (True, "Saved! Your reward comes after the tutorial."))
        self.assertTrue(s.kod(g, "PRZYKLAD1")["ok"], "drugi raz: dalej zapamiętany")
        self.assertEqual(s.waluty(g), (715, 20))
        del kody.dane["KodyGry"]["lista"]["kody"]["PRZYKLAD1"]     # zdjęty z listy przed końcem poradnika: obiecane zostaje
        s.sw.krok(120)
        self.assertEqual(s.waluty(g), (715, 20))
        s.koniec_poradnika(g)
        s.sw.krok(1)
        self.assertEqual(s.waluty(g), (500, 10), "nagroda po wyzerowaniu, nie przed")
        self.assertEqual(s.zdarzenia_kodow(), [["nagroda", {"rybki": 500, "diamenty": 10}], ["miejsce", 3]])
        s.sw.krok(120)
        self.assertEqual(s.waluty(g), (500, 10))
        self.assertEqual(s.kod(g, "PRZYKLAD1")["tekst"], "Already used")
        p = s.pakiet(g, "opcje")
        self.assertEqual((p["kody"], p.get("czeka"), p["nr"], p.get("mc")), ({"PRZYKLAD1": True}, None, 3, None))

    def test_s4_wyjscie_i_powrot(self):
        kody, m = lista(PRZYKLAD1=DOBRY), AR.Magazyn()
        s, g = self.wzor(kody, m)
        s.start_poradnika(g)
        self.assertTrue(s.kod(g, "PRZYKLAD1")["ok"])
        s.sw.krok(10)
        s.wyjdz(g)
        s.sw.krok(5)
        b = Serwer(m, kody, studio=False)                          # powrót w środku poradnika, na inny serwer
        b.sw.czas = s.sw.czas
        g = b.dolacz()
        b.sw.krok(60)
        self.assertEqual(b.zdarzenia_kodow(), [], "profil mówi: poradnik w toku — czekamy na jego koniec")
        g.ustaw("PoradnikTrwa", True)
        b.sygnal("StanGracza", "DanePakietu", "zapisz", g.t, "poradnik", {"krok": "gotowe", "koniec": True})
        b.sygnal("StanGracza", "SterowanieSerwera", "po_poradniku", g.t, {"gemyZostaje": 0})
        b.sw.krok(3)
        b.wyjdz(g)                                                 # wyszedł, zanim ktokolwiek zdążył wypłacić
        b.sw.krok(5)
        c = Serwer(m, kody, studio=False)
        c.sw.czas = b.sw.czas
        g = c.dolacz()
        c.sw.krok(5)
        self.assertEqual(c.waluty(g), (500, 10))
        self.assertEqual(c.zdarzenia_kodow()[0], ["nagroda", {"rybki": 500, "diamenty": 10}])
        c.sw.krok(60)
        c.wyjdz(g)
        c.sw.krok(5)
        d = Serwer(m, kody, studio=False)
        d.sw.czas = c.sw.czas
        g = d.dolacz()
        d.sw.krok(60)
        self.assertEqual(d.waluty(g), (500, 10), "drugi raz nic nie przychodzi")
        self.assertEqual((g.atrybuty.get("Miejsce100"), d.zdarzenia_kodow()), (3, []))

    def test_s5_nieudana_wyplata(self):
        s, g = self.wzor(lista(PRZYKLAD1=DOBRY))
        s.start_poradnika(g)
        s.kod(g, "PRZYKLAD1")
        s.psuj_wyplate = True
        s.koniec_poradnika(g)
        s.sw.krok(50)
        self.assertEqual(s.waluty(g), (0, 0))
        p = s.pakiet(g, "opcje")
        self.assertEqual((p["kody"], len(p["czeka"])), ({}, 1), "kod dalej czeka")
        self.assertEqual(s.kod(g, "PRZYKLAD1")["tekst"], "Your reward is on its way!")
        s.psuj_wyplate = False
        s.sw.krok(20)
        self.assertEqual(s.waluty(g), (500, 10))
        s.sw.krok(60)
        self.assertEqual(s.waluty(g), (500, 10))

    def test_s6_awaria_numeru_nie_wstrzymuje_nagrody(self):
        kody, m = lista(PRZYKLAD1=DOBRY), AR.Magazyn()
        s, g = self.wzor(kody, m)
        s.sygnal("StanGracza", "DanePakietu", "zapisz", g.t, "poradnik", {"koniec": True})
        s.sw.krok(3)
        kody.bledy = {"*": 99}
        self.assertTrue(s.kod(g, "PRZYKLAD1")["ok"])
        s.sw.krok(200)
        self.assertEqual(s.waluty(g), (500, 10))
        self.assertIsNone(g.atrybuty.get("Miejsce100"))
        self.assertTrue(s.pakiet(g, "opcje")["mc"])
        s.wyjdz(g)
        s.sw.krok(5)
        kody.bledy = {}
        b = Serwer(m, kody, studio=False)
        b.sw.czas = s.sw.czas
        g = b.dolacz()
        b.sw.krok(3)
        self.assertEqual((g.atrybuty.get("Miejsce100"), b.zdarzenia_kodow()), (3, [["miejsce", 3]]))
        self.assertIsNone(b.pakiet(g, "opcje").get("mc"))

    def test_s7_stary_profil_i_setka(self):
        kody = lista(PRZYKLAD1=DOBRY)
        kody.dane["KodyGry"]["licznik_miejsc"] = 100
        s = Serwer(AR.Magazyn(), kody)                             # Studio: osobne magazyny, kody próbne działają
        g = s.dolacz()
        s.sygnal("StanGracza", "DanePakietu", "zapisz", g.t, "opcje", {"m": 40, "d": 30, "a": True, "p": "epic", "ch": "w1", "kody": {"DAWNY": True}})
        s.wyjdz(g)
        g = s.dolacz()
        s.sw.krok(12)
        self.assertEqual(s.kod(g, "PRZYKLAD1")["tekst"], "Invalid code", "Studio czyta listę KodyGry_Studio")
        self.assertTrue(s.kod(g, "PROBA")["ok"])
        self.assertEqual(s.kod(g, "PROBASTARA")["tekst"], "Code expired")
        b = Serwer(AR.Magazyn(), kody, studio=False)
        g = b.dolacz()
        b.sygnal("StanGracza", "DanePakietu", "zapisz", g.t, "poradnik", {"koniec": True})
        self.assertTrue(b.kod(g, "PRZYKLAD1")["ok"])
        b.sw.krok(60)
        self.assertEqual((b.waluty(g), g.atrybuty.get("Miejsce100")), ((500, 10), None), "po setnym nagroda bez numeru")
        self.assertIsNone(b.pakiet(g, "opcje").get("mc"))

    def test_s8_start_poradnika_tuz_po_wejsciu(self):
        """profil bez wpisu poradnika: przez 10 s nie wiadomo, czy to nowy gracz, więc niczego nie wypłacamy"""
        s, g = self.wzor(lista(PRZYKLAD1=DOBRY))                   # dolacz = 6 s
        self.assertEqual(s.kod(g, "PRZYKLAD1", krok=0)["powod"], "za_szybko")
        self.assertEqual(s.waluty(g), (0, 0))
        self.assertTrue(s.kod(g, "PRZYKLAD1", krok=12)["ok"], "weteran bez poradnika")
        self.assertEqual(s.waluty(g), (500, 10))


class TestNarzedzia(unittest.TestCase):
    """tools/kody_gry.py: jego skrypty Luau na tej samej atrapie magazynu (most do Studio sprawdza dopiero Studio)"""

    def setUp(self):
        sys.path.insert(0, os.path.join(REPO, "tools"))
        import kody_gry
        self.N, self.kody = kody_gry, Kody()
        self.Z = kody_gry.zasady()

    def luau(self, nazwa, proba=False, **arg):
        sw = AR.Swiat()
        biblioteka(sw.it)
        sw.uslugi["RunService"].t.set("IsRunning", lambda _s: False)
        sw.uslugi["HttpService"].t.set("JSONEncode", lambda _s, v: json.dumps(LM.z_luau(v)))
        dss = AR.Inst(sw, "DataStoreService", "DataStoreService")

        def magazyn(_s, n):
            t = self.kody.magazyn(sw.wolaj, n)

            def klucze(_t, przedrostek, _ile):
                s = LM.Tabela()
                s.set("IsFinished", True)
                s.set("GetCurrentPage", lambda _x: AR.lista([k for k in self.kody.dane[n] if k.startswith(przedrostek)]))
                return s
            t.set("ListKeysAsync", klucze)
            return t
        dss.t.set("GetDataStore", magazyn)
        sw.uslugi["DataStoreService"] = dss
        w = LT.wykonaj(sw.it, self.N.skrypt(nazwa, self.N.argumenty(self.Z, proba, **arg)), nazwa)[0]
        return w if w.startswith("BLAD") else json.loads(w)

    def test_n1_dodaj_wylacz_wyniki(self):
        wpis = dict(DOBRY, wygasa=5000000)
        w = self.luau("zmien", kod="PRZYKLAD1", wpis=wpis, zapisz=False)
        self.assertEqual((w["jest"], w["zapisano"], self.kody.dane.get("KodyGry")), (wpis, False, {}), "na sucho nic nie pisze")
        self.assertTrue(self.luau("zmien", kod="PRZYKLAD1", wpis=wpis, zapisz=True)["zapisano"])
        self.assertEqual(self.luau("lista")["lista"]["kody"], {"PRZYKLAD1": wpis})
        self.assertIn("BLAD", self.luau("zmien", kod="NIEMA", zapisz=True))
        w = self.luau("zmien", kod="PRZYKLAD1", zapisz=True)
        self.assertEqual((w["bylo"], w["jest"]), (wpis, dict(wpis, wygasa=1000)))
        self.luau("zmien", proba=True, kod="PRZYKLAD2", wpis={"rybki": 5}, zapisz=True)
        self.assertEqual(list(self.kody.dane["KodyGry_Studio"]["lista"]["kody"]), ["PRZYKLAD2"])
        self.kody.dane["KodyGry"].update(uzycia={"PRZYKLAD1": 7}, licznik_miejsc=4)
        self.kody.dane["KodyMiejsca"] = {"miejsce_5": {"nr": 3}, "miejsce_6": {"nr": 4}}
        self.assertEqual(self.luau("wyniki"), {"uzycia": {"PRZYKLAD1": 7}, "licznik": 4, "zajete": 2})
        self.assertEqual({n for _c, n, _k in self.kody.wywolania}, {"KodyGry", "KodyGry_Studio"}, "żadnych innych magazynów")

    def test_n2_zepsuta_lista(self):
        self.kody.dane["KodyGry"] = {"lista": "x"}
        self.assertIn("zepsuty", self.luau("zmien", kod="PRZYKLAD1", wpis={"rybki": 5}, zapisz=True))
        self.assertEqual(self.kody.dane["KodyGry"]["lista"], "x")

    def test_n3_zle_argumenty(self):
        for argv in (["dodaj", "zły kod!", "--rybki", "5"], ["dodaj", "PRZYKLAD1"], ["dodaj", "PRZYKLAD1", "--rybki", "5001"],
                     ["dodaj", "PRZYKLAD1", "--rybki", "5", "--wygasa", "2020-01-01 10:00"]):
            with self.assertRaises(SystemExit):
                self.N.main(argv)


class TestPlikow(unittest.TestCase):
    def test_p1_kolejnosc_konca_poradnika(self):
        """sygnał wypłaty (PoradnikTrwa = false) dopiero po zerowaniu walut i po zapisie końca w profilu"""
        t = czytaj(REPO, "swiat", "poradnik", "zrodla", "SerwerPoradnika.server.luau")
        krok = t[t.index("local function ustawKrok("):t.index("zdarzenie = function(gracz, nazwa)")]
        miejsca = [krok.index(x) for x in ("w.st.koniec = true", "zapiszProfil(gracz, w)", "wyzerujWaluty(gracz, w)",
                                           "gracz:SetAttribute(A.trwa, false)")]
        self.assertEqual(miejsca, sorted(miejsca))
        d = czytaj(REPO, "swiat", "poradnik", "zrodla", "DanePoradnika.luau")
        self.assertIn('trwa = "PoradnikTrwa"', d)
        self.assertIn('pakiet = "poradnik"', d)

    def test_p2_skladnia(self):
        for p in (("server", "KodyGry.luau"), ("server", "Opcje.server.luau"), ("shared", "OpcjeDane.luau"),
                  ("client", "SklepRobuxClient.client.luau"), ("client", "NazwyGraczyClient.client.luau")):
            LT.skladnia(czytaj(SRC, *p), p[1])

    def test_p3_repo_bez_kodow(self):
        t = czytaj(SRC, "server", "Opcje.server.luau")
        self.assertEqual(re.findall(r"PROBNE\.(\w+) =", t), ["PROBA", "PROBASTARA"])


if __name__ == "__main__":
    unittest.main()
