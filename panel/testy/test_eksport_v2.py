# -*- coding: utf-8 -*-
"""Lekki eksport nowego ekranu (narzedzia/eksport_v2.py) — na podstawionym pełnym lustrze, bez serwera.

Uruchomienie (z katalogu panel/):  python -B -m unittest testy.test_eksport_v2

Sprawdza: strona główna to nowy ekran, kopiowane są tylko dane potrzebnych tras, zrzuty tylko raportów czekających
albo najnowszych (po jednym), znacznik „bez starego panelu” w tryb.js, brak plików spoza listy (np. Assety), zgłoszenie
brakujących tras.
"""
import json
import os
import shutil
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
PANEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PANEL not in sys.path:
    sys.path.insert(0, PANEL)

from bc.statyczny import klucz  # noqa: E402
from narzedzia import eksport_v2  # noqa: E402


def _plik(sciezka, tresc=b"x"):
    os.makedirs(os.path.dirname(sciezka), exist_ok=True)
    with open(sciezka, "wb") as f:
        f.write(tresc if isinstance(tresc, bytes) else tresc.encode("utf-8"))


class TestLekkiEksport(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="bc_test_lekki_")
        self.pelne = os.path.join(self.tmp, "pelne")
        self.cel = os.path.join(self.tmp, "cel")
        for p in ("v2.html", "index.html", "app.js", "v2/v2.js", "v2/v2.css", "v2/fonty/a.woff2", "wspolne/api.js",
                  "wspolne/rozmowa.js", "wspolne/ui.js", "api/assety/plik/KeyArt.png"):
            _plik(os.path.join(self.pelne, p), "stare" if p == "index.html" else "x")
        _plik(os.path.join(self.pelne, "tryb.js"), "window.BC_STATYCZNY = true;\n")
        raporty = [{"id": "r-%02d" % i, "czas": "2026-12-01T%02d:00:00+01:00" % i, "status": "informacja",
                    "zrzuty": ["zrzut_1.jpg", "zrzut_2.jpg"]} for i in range(1, 13)]
        raporty[0]["status"] = "czeka"                          # najstarszy, ale czeka — jego zrzut ma być
        raporty[5]["zrzuty"] = []
        for r in raporty:
            for z in r["zrzuty"]:
                _plik(os.path.join(self.pelne, "api", "raporty", r["id"], "plik", z))
        for t in eksport_v2.TRASY[:-1]:                         # bez ostatniej trasy (harmonogram) — ma być zgłoszona
            _plik(os.path.join(self.pelne, "dane", klucz(t) + ".json"), json.dumps({"raporty": raporty} if t == "/api/raporty" else {}))
        _plik(os.path.join(self.pelne, "dane", klucz("/api/assety") + ".json"), "{}")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_lekki_eksport(self):
        w = eksport_v2.eksportuj(self.cel, pelne=self.pelne)
        jest = lambda p: os.path.isfile(os.path.join(self.cel, p))
        self.assertTrue(jest("index.html") and jest("v2.html") and jest("v2/v2.js") and jest("v2/fonty/a.woff2") and jest("wspolne/api.js") and jest("wspolne/rozmowa.js"))
        with open(os.path.join(self.cel, "index.html"), encoding="utf-8") as f:
            self.assertEqual(f.read(), "x")                    # strona główna to nowy ekran, nie stary panel
        with open(os.path.join(self.cel, "tryb.js"), encoding="utf-8") as f:
            tryb = f.read()
        self.assertIn("window.BC_STATYCZNY = true;", tryb)
        self.assertIn("window.BC_BEZ_STAREGO = true;", tryb)
        self.assertFalse(jest("app.js") or jest("wspolne/ui.js") or os.path.isdir(os.path.join(self.cel, "api", "assety")))
        self.assertFalse(jest("dane/" + klucz("/api/assety") + ".json"))
        self.assertEqual(w["braki"], [eksport_v2.TRASY[-1]])
        # zrzuty: 8 najnowszych (r-12 … r-05, z czego r-06 nie ma zrzutów) po pierwszym zrzucie + czekający r-01 ze wszystkimi
        self.assertEqual(w["zrzuty"], 9)
        for rid in ("r-12", "r-05", "r-01"):
            self.assertTrue(jest("api/raporty/%s/plik/zrzut_1.jpg" % rid), rid)
        self.assertTrue(jest("api/raporty/r-01/plik/zrzut_2.jpg"))    # sprawa do decyzji: wszystkie obrazy
        for rid in ("r-12", "r-05"):
            self.assertFalse(jest("api/raporty/%s/plik/zrzut_2.jpg" % rid), rid)
        for rid in ("r-04", "r-02"):
            self.assertFalse(os.path.isdir(os.path.join(self.cel, "api", "raporty", rid)), rid)
        self.assertEqual(w["pliki"], sum(len(n) for _, _, n in os.walk(self.cel)))

    def test_wersja_dla_chmury_ma_znacznik(self):
        eksport_v2.eksportuj(self.cel, pelne=self.pelne)
        with open(os.path.join(self.cel, "tryb.js"), encoding="utf-8") as f:
            self.assertNotIn("BC_CHMURA", f.read())               # zwykły lekki eksport nie pyta żadnego serwera
        eksport_v2.eksportuj(self.cel, pelne=self.pelne, chmura=True)
        with open(os.path.join(self.cel, "tryb.js"), encoding="utf-8") as f:
            tryb = f.read()
        self.assertIn("window.BC_CHMURA = true;", tryb)
        self.assertIn("window.BC_BEZ_STAREGO = true;", tryb)

    def test_ponowny_eksport_czysci_folder(self):
        _plik(os.path.join(self.cel, "stary_plik.txt"))
        eksport_v2.eksportuj(self.cel, pelne=self.pelne)
        self.assertFalse(os.path.exists(os.path.join(self.cel, "stary_plik.txt")))


if __name__ == "__main__":
    unittest.main()
