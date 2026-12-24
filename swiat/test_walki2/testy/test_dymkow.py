# -*- coding: utf-8 -*-
"""Dymki i liczby walki BEZ Studia: całe walki z prawdziwym kodem odtwarzacza i InterfejsWalki2 (podglad_ciosow.zmierz_walke).

    python -B swiat/test_walki2/testy/test_dymkow.py        # ok. 2 min

Na ekranie Galaxy A06 (705 × 338) przy ×1 i ×4: każdy zamówiony napis wchodzi na ekran, napisy nie nachodzą na siebie ani na
twarze, litery mają co najmniej 14 punktów, stos nie skacze z jednej strony postaci na drugą, a ramki wracają do puli.
"""
import os
import sys
import unittest

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
if TU not in sys.path:
    sys.path.insert(0, TU)
import podglad_ciosow as PC  # noqa: E402

WALKI = ("wojownik:cierniowy_wilk:5:2", "zwiadowca:muchomornik:10:3")
LITERA = 14          # punkty: najmniejszy czytelny tekst na telefonie


class Dymki(unittest.TestCase):
    def sprawdz(self, wpis, tempo):
        m = PC.zmierz_walke(wpis, tempo)
        self.assertEqual(m["ostrzezenia"], [])
        self.assertGreater(m["zamowiono"], 4)
        self.assertEqual((m["pokazano"], m["czeka"]), (m["zamowiono"], 0), "napis nie wszedł na ekran")
        self.assertEqual((m["nakladanie"], m["naCelu"]), (0, 0), "napis na napisie albo na małej postaci")
        self.assertLessEqual(m["naGlowie"], 0.2)
        self.assertGreaterEqual(m["litera"][0], LITERA, m["litera"][1])
        self.assertLessEqual(m["przeskoki"], max(2, m["zamowiono"] // 5), "stos skacze między stronami postaci")
        self.assertLessEqual(m["pula"], 8, "pula rośnie: napisy nie wracają do użycia")


for _w in WALKI:
    for _t in (1, 4):
        def _test(self, w=_w, t=_t):
            self.sprawdz(w, t)
        setattr(Dymki, "test_%s_x%d" % (_w.split(":")[1], _t), _test)


if __name__ == "__main__":
    unittest.main(verbosity=2)
