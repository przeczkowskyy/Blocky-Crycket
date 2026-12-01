# -*- coding: utf-8 -*-
"""Komendy głosowe nowego ekranu (static/v2/glos.js) — rozpoznawanie wypowiedzi, od którego zależy, co się zapisze.

Uruchomienie (z katalogu panel/):  python -B -m unittest testy.test_v2_komendy

Czysta funkcja `rozpoznajKomende` jest sprawdzana w Node (testy/v2_komendy.mjs): krótkie komendy, treść po „odpowiedź: …”
i „do poprawy: …”, zwrot „agent, …” oraz zwykłe zdania z rozmowy, które nie mogą niczego zapisać. Bez przeglądarki,
bez mikrofonu. Pomijany, gdy na komputerze nie ma Node.
"""
import os
import shutil
import subprocess
import sys
import unittest

sys.dont_write_bytecode = True
PANEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@unittest.skipUnless(shutil.which("node"), "brak Node")
class TestKomendyGlosowe(unittest.TestCase):
    def test_rozpoznawanie_komend(self):
        r = subprocess.run(["node", os.path.join(PANEL, "testy", "v2_komendy.mjs"), os.path.join(PANEL, "static", "v2", "glos.js")],
                           capture_output=True, timeout=60, cwd=PANEL, creationflags=0x08000000 if os.name == "nt" else 0)
        wyjscie = (r.stdout + r.stderr).decode("utf-8", "replace")
        self.assertEqual(r.returncode, 0, wyjscie)
        self.assertNotIn("BŁĄD", wyjscie, wyjscie)


if __name__ == "__main__":
    unittest.main()
