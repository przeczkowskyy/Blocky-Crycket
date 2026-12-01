# -*- coding: utf-8 -*-
"""Wspólna scena Sesji w nowym ekranie (bc/sesje.py: scena, ustaw_scene; D-220).

Uruchomienie (z katalogu panel/):  python -B -m unittest testy.test_sesje_scena

Sprawdza: stan początkowy, zmianę sprawy (wersja rośnie, podpis osoby), odliczanie zapisu (opis przycięty, ile sekund
zostało, wygaśnięcie), koniec odliczania, „zapisano” (licznik zapisów rośnie i kasuje odliczanie), odrzucenie złych danych.
Bez serwera, bez sieci.
"""
import os
import sys
import time
import unittest
from unittest import mock

sys.dont_write_bytecode = True
PANEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PANEL not in sys.path:
    sys.path.insert(0, PANEL)

from bc import sesje  # noqa: E402
from bc.rdzen import BladHTTP  # noqa: E402


class TestScenaSesji(unittest.TestCase):
    def setUp(self):
        sesje._reset_do_testow()

    def test_stan_poczatkowy(self):
        s = sesje.scena()
        self.assertEqual((s["wersja"], s["sprawa"], s["czeka"], s["zapisy"]), (0, "", None, 0))

    def test_zmiana_sprawy(self):
        s = sesje.ustaw_scene("Karol", sprawa="r-20261201-214530-be94")
        self.assertEqual((s["wersja"], s["sprawa"], s["kto"]), (1, "r-20261201-214530-be94", "Karol"))
        s = sesje.ustaw_scene("Paweł", sprawa="p148")
        self.assertEqual((s["wersja"], s["sprawa"], s["kto"]), (2, "p148", "Paweł"))
        self.assertTrue(s["czas"])

    def test_odliczanie_i_koniec(self):
        s = sesje.ustaw_scene("Karol", czeka={"opis": "  „Akceptujemy” —   Niebo  " + "x" * 400, "sekundy": 6})
        self.assertEqual(s["czeka"]["kto"], "Karol")
        self.assertEqual(s["czeka"]["zostalo"], 6)
        self.assertEqual(len(s["czeka"]["opis"]), sesje.SCENA_MAX_OPIS)
        self.assertTrue(s["czeka"]["opis"].startswith("„Akceptujemy” — Niebo"))      # białe znaki ściśnięte
        self.assertNotIn("do", s["czeka"])                                              # bez surowego znacznika czasu
        with mock.patch.object(sesje.time, "time", return_value=time.time() + 4):
            self.assertEqual(sesje.scena()["czeka"]["zostalo"], 2)
        with mock.patch.object(sesje.time, "time", return_value=time.time() + 7):
            self.assertIsNone(sesje.scena()["czeka"])                                   # po czasie odliczanie znika samo
        self.assertIsNone(sesje.ustaw_scene("Karol", czeka=None)["czeka"])

    def test_zapisano_kasuje_odliczanie(self):
        sesje.ustaw_scene("Karol", sprawa="p1", czeka={"opis": "Odpowiedź", "sekundy": 6})
        s = sesje.ustaw_scene("Karol", sprawa="p2", zapisano=True)
        self.assertEqual((s["zapisy"], s["czeka"], s["sprawa"]), (1, None, "p2"))

    def test_sama_sprawa_nie_rusza_odliczania(self):
        sesje.ustaw_scene("Karol", czeka={"opis": "Akceptujemy", "sekundy": 6})
        self.assertIsNotNone(sesje.ustaw_scene("Paweł", sprawa="p3")["czeka"])

    def test_zle_dane(self):
        for zle in ({"sprawa": "../x"}, {"sprawa": 5}, {"sprawa": "a" * 81},
                    {"czeka": {"opis": "", "sekundy": 5}}, {"czeka": {"opis": "x", "sekundy": 0}},
                    {"czeka": {"opis": "x", "sekundy": 99}}, {"czeka": {"opis": "x", "sekundy": True}},
                    {"czeka": {"opis": "x", "sekundy": 5, "inne": 1}}, {"czeka": "tak"}):
            with self.assertRaises(BladHTTP, msg=str(zle)):
                sesje.ustaw_scene("Karol", **zle)
        self.assertEqual(sesje.scena()["wersja"], 0)                                    # złe dane niczego nie zmieniły


if __name__ == "__main__":
    unittest.main()
