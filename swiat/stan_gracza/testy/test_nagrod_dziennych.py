# -*- coding: utf-8 -*-
"""Nagrody dzienne (D-354, Paweł 26.12.2026) bez Roblox Studio:

    python -B -m unittest swiat/stan_gracza/testy/test_nagrod_dziennych.py

Prawdziwe skrypty serwera w luau_mini na jednej atrapie Roblox (test_sklepu_robux.Serwer): src/server/NagrodyDzienne,
SklepRobux (mikstura szóstego dnia) i SerwerStanu z zapisem. Sprawdzane: raz na dobę UTC, kolejność siedmiu nagród i nowy
tydzień, opuszczony dzień, powrót na inny serwer, poradnik, profil przed wczytaniem, cofnięcie po nieudanej wypłacie.
"""
import importlib.util
import os
import unittest

TU = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("test_sklepu_robux_nd", os.path.join(TU, "test_sklepu_robux.py"))
TS = importlib.util.module_from_spec(_s)
_s.loader.exec_module(TS)
LM, LT, AR = TS.LM, TS.LT, TS.AR

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(TU))), "src")


def czytaj(*sciezka):
    with open(os.path.join(SRC, *sciezka), encoding="utf-8-sig") as f:
        return f.read().replace("\r\n", "\n")


DANE = LT.modul_danych(os.path.join(SRC, "shared", "NagrodyDzienneDane.luau"))
NAGRODY = DANE["NAGRODY"]
DZIEN0 = 20000


class Serwer(TS.Serwer):
    """serwer ze sklepem i nagrodami dziennymi; doba = self.doba (os.time oddaje południe tej doby)"""

    def __init__(self, magazyn, doba=DZIEN0, sklep_boosty=True, **k):
        super().__init__(magazyn, pety=False, kuznia=False, **k)
        self.doba = doba
        it = self.sw.it
        it.globalne.z["os"].set("time", lambda *_a: float(self.doba * 86400 + 43200))
        self.sw.modul(self.shared, "NagrodyDzienneDane",
                      wartosc=LT.wykonaj(it, czytaj("shared", "NagrodyDzienneDane.luau"), "NagrodyDzienneDane")[0])
        if not sklep_boosty:
            self.sw.uslugi["ServerStorage"].dziecko("SklepBoosty").set("Name", "Brak")
        # 1.01.2027: wypłata przez src/server/NagrodyWspolne; kuźnia i pety to tu dwie proste atrapy sygnałów
        serwer = AR.Inst(self.sw, "Server", "Folder")
        self.sw.modul(serwer, "NagrodyWspolne", wartosc=LT.wykonaj(it, czytaj("server", "NagrodyWspolne.luau"), "NagrodyWspolne")[0])
        self.sw.modul(serwer, "Telemetria", wartosc=LM.Tabela())
        self._skrypt(serwer)
        self.plecak_pelny, self.wydane = False, []
        self._atrapa("Kuznia", "SerwerKuzniGotowy", "Sklep", self._kuznia)
        self._atrapa("PetyProba", "SerwerPetowGotowy", "SterowanieSerwera", self._pety)
        LT.wykonaj(it, czytaj("server", "NagrodyDzienne.server.luau"), "NagrodyDzienne.server.luau")

    def _atrapa(self, kontener, gotowy, nazwa, fn):
        k = AR.Inst(self.sw, kontener, "Folder", self.sw.workspace)
        k.ustaw(gotowy, True)
        o = AR.Inst(self.sw, nazwa, "BindableFunction", AR.Inst(self.sw, "Sygnaly", "Folder", k))
        o.t.set("Invoke", lambda _s, *a: LM.do_luau(fn(*a)))

    def _kuznia(self, polecenie, _gracz, rzadkosc):
        if self.plecak_pelny:
            return {"ok": False, "powod": "pelno"}
        self.wydane.append((polecenie, rzadkosc))
        return {"ok": True, "przedmiot": {"id": "x", "nazwa": "X", "rzadkosc": rzadkosc}}

    def _pety(self, polecenie, _gracz, a, b=None):
        if polecenie == "premium_losuj":
            return {"ok": True, "wyniki": [{"pet": "gummy", "nazwa": "Gummy", "rzadkosc": "rzadki"}] * int(b)}
        self.wydane.append((polecenie, "gummy"))
        return {"ok": True, "dane": [{"pet": "gummy", "nowy": True}], "reszta": []}

    def nd(self, g, akcja):
        self.sw.krok(1)
        rf = self.sw.replicated.dziecko("NagrodyDzienne")
        return LM.z_luau(self.sw.wolaj(rf.get("OnServerInvoke"), g.t, akcja)[0])

    def stan(self, g):
        self.sw.krok(1.5)
        return {a: g.atrybuty.get(a) or 0 for a in ("Gold", "Gems", "XP", "Level")}


def rybki(walki, poziom):
    n, krok = walki * (22 + 9 * (poziom - 1)), 10
    while n / krok >= 100:
        krok *= 10
    return int(n / krok + 0.5) * krok


@unittest.skipIf(LM is None, "brak tools/walka/luau_mini.py")
class TestNagrodDziennych(unittest.TestCase):
    def test_d1_dane(self):
        self.assertEqual(len(NAGRODY), 7)
        self.assertIn(DANE["ZRODLO"], TS.D["nagrody"]["zrodla"])
        for n in NAGRODY:
            self.assertTrue(n.get("walki") or n.get("diamenty") or n.get("boost") or n.get("przedmiot"), n)
            if "boost" in n:
                self.assertIn(n["boost"], TS.DANE["BOOSTY"])
                self.assertGreater(n["boostS"], 0)

    def test_d2_tydzien_po_kolei_i_od_nowa(self):
        s = Serwer(AR.Magazyn())
        g = s.dolacz()
        for i in range(9):
            s.doba = DZIEN0 + i
            n, przed = NAGRODY[i % 7], s.stan(g)
            self.assertEqual(s.nd(g, "stan"), {"ok": True, "dzien": i % 7 + 1, "gotowa": True, "zaS": 43200})
            w = s.nd(g, "odbierz")
            self.assertTrue(w["ok"], w)
            r = rybki(n["walki"], przed["Level"]) if "walki" in n else 0
            o = w["odebrano"]
            self.assertEqual({a: o[a] for a in ("dzien", "rybki", "diamenty", "boostS")},
                             {"dzien": i % 7 + 1, "rybki": r, "diamenty": n.get("diamenty", 0), "boostS": n.get("boostS", 0)})
            self.assertEqual("przedmiot" in o, "przedmiot" in n)
            self.assertEqual(bool(o.get("pety")), "jajka" in n)
            po = s.stan(g)
            self.assertEqual({a: po[a] - przed[a] for a in po}, {"Gold": r, "Gems": n.get("diamenty", 0), "XP": 0, "Level": 0}, i)
            self.assertEqual((w["dzien"], w["gotowa"]), ((i + 1) % 7 + 1, False))
            self.assertEqual(s.nd(g, "odbierz"), {"ok": False, "powod": "jutro"})
            self.assertEqual(s.stan(g), po, "drugi odbiór tego samego dnia nic nie daje")
        self.assertEqual(s.wydane, [("losowy", "rare"), ("premium_daj", "gummy")])
        self.assertEqual(s.pakiet(g, DANE["PAKIET"]), {"d": DZIEN0 + 8, "n": 9})

    def test_d3_opuszczone_dni_i_inny_serwer(self):
        m = AR.Magazyn()
        s = Serwer(m)
        g = s.dolacz()
        self.assertTrue(s.nd(g, "odbierz")["ok"])
        s.sw.krok(1.5)
        s.wyjdz(g)
        b = Serwer(m)                                                  # ten sam dzień
        g = b.dolacz()
        self.assertEqual(b.nd(g, "odbierz"), {"ok": False, "powod": "jutro"})
        b.doba += 12                                                   # przerwa: czeka dzień 2, nic nie przepadło
        self.assertEqual(b.nd(g, "odbierz")["odebrano"]["dzien"], 2)
        b.doba -= 3                                                    # zegar serwera cofnięty: bez drugiej nagrody
        self.assertEqual(b.nd(g, "odbierz"), {"ok": False, "powod": "jutro"})

    def test_d4_szosty_dzien_mikstura(self):
        s = Serwer(AR.Magazyn())
        g = s.dolacz()
        s.sygnal("StanGracza", "DanePakietu", "zapisz", g.t, DANE["PAKIET"], {"d": DZIEN0 - 1, "n": 5})
        s.petla(2)
        w = s.nd(g, "odbierz")
        self.assertEqual({a: w["odebrano"][a] for a in ("dzien", "rybki", "diamenty", "boostS")}, {"dzien": 6, "rybki": 0, "diamenty": 0, "boostS": 900})
        s.petla(2)
        self.assertEqual(g.atrybuty.get("PremiaXPSklep"), 1)
        self.assertGreater(s.pakiet(g)["b"], 850)

    def test_d5_nieudana_wyplata_cofa_odbior(self):
        s = Serwer(AR.Magazyn(), sklep_boosty=False)
        g = s.dolacz()
        pakiet = {"d": DZIEN0 - 1, "n": 5}
        s.sygnal("StanGracza", "DanePakietu", "zapisz", g.t, DANE["PAKIET"], pakiet)
        self.assertEqual(s.nd(g, "odbierz"), {"ok": False, "powod": "blad"})
        self.assertEqual(s.pakiet(g, DANE["PAKIET"]), pakiet)
        self.assertTrue(s.nd(g, "stan")["gotowa"])

    def test_d7_pelny_plecak_nagroda_czeka(self):
        s = Serwer(AR.Magazyn())
        g = s.dolacz()
        pakiet = {"d": DZIEN0 - 1, "n": 2}
        s.sygnal("StanGracza", "DanePakietu", "zapisz", g.t, DANE["PAKIET"], pakiet)
        s.plecak_pelny = True
        self.assertEqual(s.nd(g, "odbierz"), {"ok": False, "powod": "pelno"})
        self.assertEqual(s.pakiet(g, DANE["PAKIET"]), pakiet)
        s.plecak_pelny = False
        self.assertTrue(s.nd(g, "odbierz")["ok"])

    def test_d6_poradnik_i_wczytywanie(self):
        s = Serwer(AR.Magazyn(), studio=False)
        g = s.dolacz()
        g.ustaw("PoradnikTrwa", True)
        self.assertEqual(s.nd(g, "odbierz"), {"ok": False, "powod": "poradnik"})
        g.ustaw("PoradnikTrwa", None)
        for wartosc in (False, None):
            g.ustaw("StanGraczaWczytany", wartosc)
            for akcja in ("stan", "odbierz"):
                self.assertEqual(s.nd(g, akcja), {"ok": False, "powod": "wczytywanie"}, wartosc)
        g.ustaw("StanGraczaWczytany", True)
        self.assertTrue(s.nd(g, "odbierz")["ok"])
        self.assertEqual(s.nd(g, "cos"), {"ok": False, "powod": "nieznane"})


if __name__ == "__main__":
    unittest.main()
