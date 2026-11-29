# -*- coding: utf-8 -*-
"""Testy stylu low poly krain (D-171) — bez Studio:  python -B swiat/biomy/test_styl_lowpoly.py

1. krótkie mapy w krotki/ są aktualne (przycinarka + styl dają te same bajty — ponowne zbudowanie = ten sam wynik);
2. kontur nie przekracza limit_proc części krainy i składa się z listew tuszu bez kolizji i cienia;
3. blok „tekstury” pasuje do części, a każdy użyty obraz jest wgrany i zatwierdzony (obrazy.json);
4. żaden Highlight (limit 31 w silniku) — styl nie zostawia w pliku „obrysy”.
"""
import json
import os
import sys
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, REPO)
from swiat.biomy import przycinarka as PR  # noqa: E402
from swiat.biomy import styl_lowpoly as SL  # noqa: E402

S = SL.wczytaj()


def mapa(biom):
    with open(os.path.join(REPO, "swiat", biom + "_pas", "krotki", "czesci.json"), encoding="utf-8") as f:
        return json.load(f)


class TestStylu(unittest.TestCase):
    def test_1_krotkie_mapy_aktualne(self):
        _, pliki, _ = PR.wszystko()
        for sciezka, tekst in pliki.items():
            with open(sciezka, encoding="utf-8", newline="") as f:
                self.assertEqual(f.read(), tekst, os.path.relpath(sciezka, REPO))

    def test_2_kontur_w_limicie(self):
        for biom, B in S["biomy"].items():
            d = mapa(biom)
            kon = [c for c in d["czesci"] if c[14] == "Kontur"]
            self.assertTrue(kon, biom)
            n0 = len(d["czesci"]) - len(kon)
            self.assertLessEqual(len(kon), n0 * B["kontur"]["limit_proc"] / 100.0, biom)
            for c in kon:
                self.assertEqual(c[11], S["tusz"])
                self.assertEqual(c[15], 3)                      # bez kolizji i bez cienia

    def test_3_tekstury_zgodne_i_zatwierdzone(self):
        with open(SL.T.OBRAZY_LP, encoding="utf-8") as f:
            obrazy = json.load(f)["obrazy"]
        for biom, B in S["biomy"].items():
            d = mapa(biom)
            tk = d["tekstury"]
            self.assertEqual(len(tk["czesci"]), len(d["czesci"]), biom)
            self.assertEqual(tk["kontener"], B["kontener"])
            for def_ in tk["definicje"]:
                self.assertTrue(def_[0].startswith(B["prefiks"]), def_[0])
                self.assertTrue(def_[2].startswith("rbxassetid://"), def_[0])
                nazwa = def_[0][len(B["prefiks"]):]
                e = obrazy[S["warianty"][nazwa]["obraz_lp"]]
                self.assertEqual(e["moderacja"], "Approved", nazwa)
                self.assertEqual(def_[2], "rbxassetid://" + str(e["obraz"]), nazwa)
            self.assertTrue(all(0 <= x <= len(tk["definicje"]) for x in tk["czesci"]))

    def test_4_bez_highlightow(self):
        for biom in S["biomy"]:
            self.assertFalse(mapa(biom).get("obrysy"), biom)


if __name__ == "__main__":
    unittest.main(verbosity=1)
