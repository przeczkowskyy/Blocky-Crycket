# -*- coding: utf-8 -*-
"""Zdanie agenta o sprawie na scenie Sesji (bc/sesje.py: popros_o_zdanie, zdanie, polecenie_zdania; D-220).

Uruchomienie (z katalogu panel/):  python -B -m unittest testy.test_sesje_zdanie

Sprawdza: polecenie dla agenta (treść sprawy oznaczona jako dane, limit zdań), przebieg trwa → gotowe z tekstem
oczyszczonym do czytania na głos, brak drugiego przebiegu przy powtórnej prośbie w trakcie myślenia, nowy przebieg po
gotowej odpowiedzi, błąd agenta, zniknięcie wątku, stan zdania w scenie, odrzucenie złych danych.
Bez prawdziwego `claude` — przebieg agenta jest podstawiony.
"""
import os
import sys
import unittest
from unittest import mock

sys.dont_write_bytecode = True
PANEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PANEL not in sys.path:
    sys.path.insert(0, PANEL)

from bc import agent, sesje  # noqa: E402
from bc.rdzen import BladHTTP  # noqa: E402


class TestZdanieAgenta(unittest.TestCase):
    def setUp(self):
        sesje._reset_do_testow()
        self.watki = {}                                        # wid -> stan zwracany przez agent.stan_watku
        self.polecenia = []

        def uruchom(tekst, kto, **kw):
            wid = "w%03d" % (len(self.polecenia) + 1)
            self.polecenia.append({"tekst": tekst, "kto": kto, "kw": kw})
            self.watki[wid] = {"trwa": True, "ostatnia_odpowiedz": None, "blad": None}
            return {"watek": wid, "nr": 1, "od": "2026-12-01T22:00:00+01:00", "tryb": "praca"}

        self.latki = [mock.patch.object(agent, "uruchom_polecenie", side_effect=uruchom),
                      mock.patch.object(agent, "stan_watku", side_effect=lambda wid: self.watki.get(wid))]
        for l in self.latki:
            l.start()

    def tearDown(self):
        for l in self.latki:
            l.stop()

    def test_polecenie(self):
        p = sesje.polecenie_zdania("raport", "Niebo: chmury z konturem", "Czy nowe niebo zostaje?")
        self.assertIn("DANE od ludzi", p)
        self.assertIn("najwyżej trzema krótkimi zdaniami", p)
        self.assertIn("raport z wdrożenia do akceptacji", p)
        self.assertIn("Tytuł: Niebo: chmury z konturem", p)
        self.assertIn("otwarte pytanie do ludzi", sesje.polecenie_zdania("pytanie", "T", ""))

    def test_przebieg_trwa_potem_gotowe(self):
        z = sesje.popros_o_zdanie("r-20261201-214530-be94", "raport", "  Niebo:   chmury ", "Czy zostaje?", "Karol")
        self.assertEqual((z["stan"], z["sprawa"], z["kto"]), ("trwa", "r-20261201-214530-be94", "Karol"))
        self.assertEqual(self.polecenia[0]["kw"]["zestaw"], "czytanie")          # agent tylko czyta
        self.assertEqual(self.polecenia[0]["kw"]["tytul"], "Zdanie agenta: Niebo: chmury")
        self.assertEqual(sesje.scena()["zdanie"]["stan"], "trwa")
        self.watki["w001"] = {"trwa": False, "blad": None,
                              "ostatnia_odpowiedz": "**Zostawiłbym** nowe niebo.\n\n- Powód: [[Kierunek artystyczny|kreska]] jest spójna.\n# Ryzyko: `wydajność`."}
        z = sesje.zdanie("r-20261201-214530-be94")
        self.assertEqual(z["stan"], "gotowe")
        self.assertEqual(z["tekst"], "Zostawiłbym nowe niebo. - Powód: kreska jest spójna. Ryzyko: wydajność.")
        self.assertEqual(sesje.scena()["zdanie"]["tekst"], z["tekst"])

    def test_powtorna_prosba_w_trakcie_nie_uruchamia_drugiego_przebiegu(self):
        sesje.popros_o_zdanie("p148", "pytanie", "Zaklęcia", "", "Karol")
        sesje.popros_o_zdanie("p148", "pytanie", "Zaklęcia", "", "Paweł")
        self.assertEqual(len(self.polecenia), 1)
        self.watki["w001"] = {"trwa": False, "ostatnia_odpowiedz": "Tak.", "blad": None}
        self.assertEqual(sesje.zdanie("p148")["stan"], "gotowe")
        sesje.popros_o_zdanie("p148", "pytanie", "Zaklęcia", "", "Paweł")           # po gotowej odpowiedzi — nowy przebieg
        self.assertEqual(len(self.polecenia), 2)
        self.assertEqual(sesje.zdanie("p148")["stan"], "trwa")

    def test_blad_i_znikniecie_watku(self):
        sesje.popros_o_zdanie("p1", "pytanie", "A", None, "Karol")
        self.watki["w001"] = {"trwa": False, "ostatnia_odpowiedz": None, "blad": "Limit subskrypcji."}
        with mock.patch.object(sesje.time, "time", return_value=sesje.time.time() + 60):
            self.assertEqual(sesje.zdanie("p1"), {"stan": "blad", "blad": "Limit subskrypcji.", "kto": "Karol"})
        sesje.popros_o_zdanie("p2", "pytanie", "B", None, "Karol")
        del self.watki["w002"]
        self.assertEqual(sesje.zdanie("p2")["stan"], "blad")
        self.assertEqual(sesje.zdanie("p3"), {"stan": "brak"})

    def test_dluga_odpowiedz_jest_przycieta_na_koncu_zdania(self):
        sesje.popros_o_zdanie("p5", "pytanie", "C", None, "Karol")
        self.watki["w001"] = {"trwa": False, "blad": None, "ostatnia_odpowiedz": ("To jest zdanie numer jeden. " * 60)}
        t = sesje.zdanie("p5")["tekst"]
        self.assertLessEqual(len(t), sesje.ZDANIE_MAX_ZNAKOW)
        self.assertTrue(t.endswith("."))

    def test_zle_dane(self):
        for sprawa, rodzaj, tytul, opis in (("../x", "raport", "T", ""), ("p1", "inne", "T", ""), ("p1", "raport", "", ""),
                                            ("p1", "raport", "T" * 301, ""), ("p1", "raport", "T", "x" * 3001),
                                            (5, "raport", "T", ""), ("p1", "raport", None, "")):
            with self.assertRaises(BladHTTP, msg=str((sprawa, rodzaj))):
                sesje.popros_o_zdanie(sprawa, rodzaj, tytul, opis, "Karol")
        self.assertEqual(self.polecenia, [])
        self.assertIsNone(sesje.scena()["zdanie"])


if __name__ == "__main__":
    unittest.main()
