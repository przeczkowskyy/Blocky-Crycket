# -*- coding: utf-8 -*-
"""Odbiór nagród questów: CLAIM i CLAIM ALL (Karol 2.01.2027, zadanie: uwagi graczy) bez Roblox Studio:

    python -B -m unittest swiat/stan_gracza/testy/test_questy_odbior.py

Prawdziwe skrypty w luau_mini na atrapie Roblox (test_sklepu_robux.Serwer): src/server/Questy i SerwerStanu z zapisem.
Sprawdzane: suma nagród i jeden komunikat, każda nagroda raz, poradnik, profil przed wczytaniem, odmowa wypłaty w środku.
"""
import importlib.util
import os
import re
import unittest

TU = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("test_sklepu_robux_qo", os.path.join(TU, "test_sklepu_robux.py"))
TS = importlib.util.module_from_spec(_s)
_s.loader.exec_module(TS)
LM, LT, AR = TS.LM, TS.LT, TS.AR
SRC = os.path.join(TS.REPO, "src")


def czytaj(*sciezka):
    with open(os.path.join(SRC, *sciezka), encoding="utf-8-sig") as f:
        return f.read().replace("\r\n", "\n")


QUESTY = czytaj("server", "Questy.server.luau")
# nagroda questa z tabeli NAGRODY (jedyne źródło liczb)
NAGRODY = {m[0]: (int(m[1]), m[2]) for m in re.findall(r'^\t(\w+) = \{ (\d+), "(fish|gems)" \}', QUESTY, re.M)}
GOTOWE = ("o_poziom5", "o_straznik_las", "o_bagno")     # questy gotowe z samych atrybutów gracza
ATRYBUTY = {"Level": 5, "PokonalStraznikaLasu": True, "WidzialPrzelotBagna": True}


class Serwer(TS.Serwer):
    def __init__(self, magazyn, **k):
        super().__init__(magazyn, pety=False, kuznia=False, **k)
        it = self.sw.it
        it.globalne.z["os"].set("date", lambda *_a: "20270102")
        it.globalne.z.setdefault("assert", self._assert)
        postep = AR.Inst(self.sw, "QuestPostep", "BindableEvent", self.sw.uslugi["ServerStorage"])
        postep.t.set("Event", AR.Zdarzenie(self.sw).t)
        self.sw.modul(self.shared, "Liczby", wartosc=LT.wykonaj(it, czytaj("shared", "Liczby.luau"), "Liczby")[0])
        petla = "\twhile true do\n\t\ttask.wait(WYSYLKA_CO)\n"                # wysyłka stanu co sekundę: tu niepotrzebna
        assert QUESTY.count(petla) == 1
        LT.wykonaj(it, QUESTY.replace(petla, "\twhile false do\n\t\ttask.wait(WYSYLKA_CO)\n"), "Questy.server.luau")

    @staticmethod
    def _assert(v=None, opis="assertion failed!", *_a):
        if not LM.prawda(v):
            raise LM.BladLuau(str(opis))
        return v

    def q(self, g, *argi):
        self.sw.krok(1)
        rf = self.sw.replicated.dziecko("Questy")
        return LM.z_luau(self.sw.wolaj(rf.get("OnServerInvoke"), g.t, *argi)[0])

    def waluty(self, g):
        return tuple(int(g.atrybuty.get(a) or 0) for a in ("Gold", "Gems"))

    def gracz(self, uid=101):
        g = self.dolacz(uid)
        for a, v in ATRYBUTY.items():
            g.ustaw(a, v)
        self.sw.krok(3)
        return g


def odebrane(w):
    return {q["id"] for lista in (w["dzienne"], w["osiagniecia"]) for q in lista if q["odebrane"]}


@unittest.skipIf(LM is None, "brak tools/walka/luau_mini.py")
class TestOdbioru(unittest.TestCase):
    def suma(self, ktore):
        return tuple(sum(NAGRODY[i][0] for i in ktore if NAGRODY[i][1] == w) for w in ("fish", "gems"))

    def test_o1_wszystko_naraz(self):
        m = AR.Magazyn()
        s = Serwer(m)
        g = s.gracz()
        przed = s.waluty(g)
        w = s.q(g, "stan")
        self.assertEqual({q["id"] for q in w["dzienne"] + w["osiagniecia"] if q["gotowe"]}, set(GOTOWE))
        w = s.q(g, "odbierz_wszystko")
        ryby, gemy = self.suma(GOTOWE)
        self.assertTrue(w["ok"], w)
        self.assertEqual(w["tekst"], "+%d FISH  +%d GEMS  (3 QUESTS)" % (ryby, gemy))
        self.assertEqual(odebrane(w), set(GOTOWE))
        po = s.waluty(g)
        self.assertEqual((po[0] - przed[0], po[1] - przed[1]), (ryby, gemy))
        # drugi raz nic nie daje, pojedynczy odbiór tego samego questa też nie
        self.assertEqual(s.q(g, "odbierz_wszystko")["tekst"], "Nothing to claim yet")
        self.assertEqual(s.q(g, "odbierz", "o_bagno")["tekst"], "Already claimed")
        self.assertEqual(s.waluty(g), po)
        self.assertEqual(set(s.pakiet(g, "questy")["odebrane"]), set(GOTOWE), "odebrane od razu w profilu")

    def test_o2_pojedynczy_jak_dotad(self):
        s = Serwer(AR.Magazyn())
        g = s.gracz()
        przed = s.waluty(g)
        self.assertEqual(s.q(g, "odbierz", "o_kucie1")["tekst"], "Not finished yet")
        w = s.q(g, "odbierz", "o_bagno")
        self.assertEqual(w["tekst"], "+%d FISH" % NAGRODY["o_bagno"][0])
        self.assertEqual(odebrane(w), {"o_bagno"})
        self.assertEqual(s.waluty(g), (przed[0] + NAGRODY["o_bagno"][0], przed[1]))
        w = s.q(g, "odbierz_wszystko")                                  # reszta bez już odebranego
        self.assertEqual(w["tekst"], "+%d GEMS  (2 QUESTS)" % self.suma(("o_poziom5", "o_straznik_las"))[1])

    def test_o3_poradnik_i_profil_przed_wczytaniem(self):
        s = Serwer(AR.Magazyn())
        g = s.gracz()
        przed = s.waluty(g)
        g.ustaw("PoradnikTrwa", True)
        for argi in (("odbierz_wszystko",), ("odbierz", "o_bagno")):
            w = s.q(g, *argi)
            self.assertEqual(w["tekst"], "Finish the tutorial first!")
            self.assertEqual(odebrane(w), set())
        self.assertEqual(s.waluty(g), przed)

    def test_o4_odmowa_wyplaty_nic_nie_gubi(self):
        s = Serwer(AR.Magazyn())
        g = s.gracz()
        f = s.inne["SterowanieSerwera"]
        prawdziwe, ile = f.t.get("OnInvoke"), [0]

        def druga_odmowa(polecenie, *argi):
            if polecenie == "nagroda":
                ile[0] += 1
                if ile[0] == 2:
                    return LM.do_luau({"ok": False, "powod": "proba"})
            return s.sw.wolaj(prawdziwe, polecenie, *argi)[0]
        f.t.set("OnInvoke", druga_odmowa)
        w = s.q(g, "odbierz_wszystko")
        self.assertEqual(len(odebrane(w)), 1)
        self.assertTrue(w["tekst"].endswith("(1 QUEST)"), w["tekst"])
        w = s.q(g, "odbierz_wszystko")                                  # reszta czeka i daje się odebrać
        self.assertEqual(odebrane(w), set(GOTOWE))
        self.assertEqual(ile[0], 4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
