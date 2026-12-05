# -*- coding: utf-8 -*-
"""Bramka echa przewodnika głosowego (static/v2/bramka.js) — kiedy własny mikrofon i głos drugiej osoby trafiają do przewodnika.

Uruchomienie (z katalogu panel/):  python -B -m unittest testy.test_bramka

Automat bramki jest sprawdzany w Node (testy/bramka.mjs) ze sztucznym zegarem: zamknięcie wejść na czas mowy przewodnika,
ogony po jej końcu, ręczne wyciszenie człowieka i reset po rozmowie. Osobno pilnujemy ustawień agenta, od których zależy,
czy przewodnik daje się przerwać (agent.json). Bez przeglądarki i bez mikrofonu; automat pomijany, gdy nie ma Node.
"""
import io
import json
import os
import shutil
import subprocess
import sys
import unittest

sys.dont_write_bytecode = True
PANEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@unittest.skipUnless(shutil.which("node"), "brak Node")
class TestBramkaEcha(unittest.TestCase):
    def test_automat_bramki(self):
        r = subprocess.run(["node", os.path.join(PANEL, "testy", "bramka.mjs"), os.path.join(PANEL, "static", "v2", "bramka.js")],
                           capture_output=True, timeout=60, cwd=PANEL, creationflags=0x08000000 if os.name == "nt" else 0)
        wyjscie = (r.stdout + r.stderr).decode("utf-8", "replace")
        self.assertEqual(r.returncode, 0, wyjscie)
        self.assertNotIn("BŁĄD", wyjscie, wyjscie)


class TestAgentNieDajeSiePrzerwacEchem(unittest.TestCase):
    def test_przewodnik_nie_przerywa_sobie(self):
        with io.open(os.path.join(PANEL, "przewodnik", "agent.json"), encoding="utf-8") as f:
            d = json.load(f)["conversation_config"]
        zdarzenia = d["conversation"].get("client_events")
        self.assertIsInstance(zdarzenia, list, "bez jawnej listy usługa włącza przerywanie (zdarzenie interruption)")
        self.assertNotIn("interruption", zdarzenia, "przerywanie wyłączone: echo głosu przewodnika nie może go urywać w pół zdania")
        self.assertIn("audio", zdarzenia)
        self.assertNotEqual(d["turn"].get("turn_eagerness"), "eager", "eager wchodzi w słowo przy każdej pauzie, także przy naradzie dwóch osób")

    def test_ekran_ma_bramke_echa(self):
        def czytaj(nazwa):
            with io.open(os.path.join(PANEL, "static", "v2", nazwa), encoding="utf-8") as f:
                return f.read()
        przew, pokoj = czytaj("przewodnik.js"), czytaj("pokoj.js")
        self.assertIn("utworzBramke", przew)
        self.assertIn("bramka.mowi(", przew, "tryb mówienia przewodnika musi zamykać bramkę")
        self.assertRegex(przew, r"brama\.connect\(w\.analyser\)", "głos drugiej osoby ma iść do przewodnika przez bramkę, nie prosto")
        self.assertIn("obserwujBramke", pokoj, "wspólny pokój ścisza dźwięk, gdy mówi przewodnik")
        for ustawienie in ("echoCancellation: true", "noiseSuppression: true", "autoGainControl: true"):
            self.assertIn(ustawienie, pokoj, "mikrofon wspólnego pokoju musi mieć włączone " + ustawienie)


if __name__ == "__main__":
    unittest.main()
