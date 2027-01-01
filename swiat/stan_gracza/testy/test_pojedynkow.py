# -*- coding: utf-8 -*-
"""Zasady pojedynków i rankingu tygodnia (D-373, Paweł 1.01.2027) bez Roblox Studio:

    python -B -m unittest swiat/stan_gracza/testy/test_pojedynkow.py

Prawdziwy src/shared/PojedynkiDane.luau w luau_mini: punkty, tydzień, progi nagród, Rybki i dziennik widziany przez
drugiego gracza.
"""
import importlib.util
import os
import unittest

TU = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("test_sklepu_robux_pj", os.path.join(TU, "test_sklepu_robux.py"))
TS = importlib.util.module_from_spec(_s)
_s.loader.exec_module(TS)
LM, LT, AR = TS.LM, TS.LT, TS.AR
PLIK = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(TU))), "src", "shared", "PojedynkiDane.luau")


class TestPojedynkow(unittest.TestCase):
    def luau(self, kod):
        """wartości zwrócone przez kod, który ma pod ręką tabelę Dane"""
        with open(PLIK, encoding="utf-8-sig") as f:
            t = f.read().replace("\r\n", "\n").rstrip()
        self.assertTrue(t.endswith("return Dane"))
        it = LM.Interpreter()
        it.globalne.z["ipairs"] = lambda x: AR.lista([x.get(float(i + 1)) for i in range(int(x.dlugosc()))])
        klon = "table.clone = function(x) local o = {} for k, v in x do o[k] = v end return o end\n"  # brak w luau_mini
        return list(LT.wykonaj(it, klon + t[:-len("return Dane")] + kod, "PojedynkiDane"))

    def test_punkty(self):
        w = self.luau("""return Dane.zaWygrana(50, 50), Dane.zaWygrana(10, 90), Dane.zaWygrana(90, 10),
            Dane.zaPrzegrana(20), Dane.zaPrzegrana(5)""")
        self.assertEqual(w, [20, 35, 5, 5, 1])

    def test_tydzien_od_poniedzialku_utc(self):
        pon = 20454 * 86400  # 1.01.2026 = doba 20454 (czwartek); poniedziałek 5.01.2026 = doba 20458
        w = self.luau("""local p = %d + 4 * 86400
            return Dane.tydzien(p) - Dane.tydzien(p - 1), Dane.tydzien(p + 7 * 86400 - 1) - Dane.tydzien(p),
            Dane.doKonca(p), Dane.doKonca(p + 7 * 86400 - 1)""" % pon)
        self.assertEqual(w, [1, 0, 7 * 86400, 1])

    def test_progi(self):
        w = self.luau("""return Dane.prog(1, 100), Dane.prog(1, 99), Dane.prog(2, 300), Dane.prog(3, 300), Dane.prog(10, 50),
            Dane.prog(11, 20), Dane.prog(100, 1), Dane.prog(500, 1), Dane.prog(501, 1), Dane.prog(5, 0) == nil""")
        self.assertEqual(w, [1, 4, 2, 3, 4, 5, 6, 7, 8, True])

    def test_nagrody_maleja_z_miejscem(self):
        w = self.luau("""for i = 2, #Dane.PROGI do local a, b = Dane.PROGI[i - 1], Dane.PROGI[i]
            if b.diamenty >= a.diamenty or b.walki >= a.walki or b.doMiejsca <= a.doMiejsca then return false, i end end
            return true, #Dane.PROGI""")
        self.assertEqual(w, [True, 8])

    def test_rybki_do_dwoch_cyfr_i_z_limitem(self):
        w = self.luau("return Dane.rybki(3, 1), Dane.rybki(150, 10), Dane.rybki(150, 5000), Dane.rybki(3, nil)")
        self.assertEqual(w, [70, 15000, 1000000, 70])

    def test_lustro(self):
        w = self.luau("""local w = { wynik = "wygrana", strony = { gracz = { id = 1 }, wrog = { id = 2 } }, czas = 9, dziennik = {
                { kto = "gracz", cel = "wrog", hp_gracz = 10, hp_wrog = 4, mana_gracz = 1, mana_wrog = 2 } } }
            local l = Dane.lustro(w) local z = l.dziennik[1]
            return l.wynik, l.strony.gracz.id, z.kto, z.cel, z.hp_gracz, z.hp_wrog, z.mana_gracz, l.czas, w.dziennik[1].kto,
                Dane.lustro(l).wynik""")
        self.assertEqual(w, ["przegrana", 2, "wrog", "gracz", 4, 10, 2, 9, "gracz", "wygrana"])


if __name__ == "__main__":
    unittest.main()
