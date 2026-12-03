# -*- coding: utf-8 -*-
"""Film w raporcie (bc/raporty.py: _przygotuj_film): przyjmuje krótkie MP4 i WEBM, odrzuca inne pliki i za duże.

Uruchomienie (z katalogu panel/):  python -B -m unittest testy.test_raporty_film
"""
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

sys.dont_write_bytecode = True
PANEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PANEL not in sys.path:
    sys.path.insert(0, PANEL)

from bc import raporty  # noqa: E402
from bc.rdzen import BladHTTP  # noqa: E402


class TestFilmWRaporcie(unittest.TestCase):
    def setUp(self):
        self.kat = tempfile.mkdtemp(prefix="bc-film-")
        self.addCleanup(shutil.rmtree, self.kat, True)

    def _plik(self, nazwa, tresc):
        p = os.path.join(self.kat, nazwa)
        with open(p, "wb") as f:
            f.write(tresc)
        return p

    def test_mp4_i_webm_przechodza_bez_zmian(self):
        mp4 = b"\x00\x00\x00\x20ftypisom" + b"\x00" * 64
        webm = b"\x1a\x45\xdf\xa3" + b"\x00" * 64
        self.assertEqual(raporty._przygotuj_film(self._plik("a.mp4", mp4)), (".mp4", mp4))
        self.assertEqual(raporty._przygotuj_film(self._plik("b.webm", webm)), (".webm", webm))
        self.assertEqual(raporty._przygotuj_film(self._plik("zla-nazwa.txt", mp4))[0], ".mp4")   # liczy się treść, nie nazwa

    def test_inny_plik_za_duzy_i_brak_pliku_sa_odrzucane(self):
        for sciezka in (self._plik("obraz.mp4", b"\x89PNG\r\n\x1a\n" + b"\x00" * 32), os.path.join(self.kat, "nie-ma.mp4")):
            with self.assertRaises(BladHTTP) as k:
                raporty._przygotuj_film(sciezka)
            self.assertEqual(k.exception.status, 400)
        duzy = self._plik("duzy.mp4", b"\x00\x00\x00\x20ftypisom" + b"\x00" * 200)
        with mock.patch.object(raporty, "MAX_FILM_BAJTY", 100), self.assertRaises(BladHTTP) as k:
            raporty._przygotuj_film(duzy)
        self.assertIn("limit", str(k.exception))

    def test_trasa_pliku_zna_rozszerzenia_filmow(self):
        self.assertIn(".mp4", raporty.ROZSZERZENIA_FILMOW)
        self.assertIn(".webm", raporty.ROZSZERZENIA_FILMOW)
        self.assertLessEqual(raporty.MAX_FILM_BAJTY, 10 * 1024 * 1024)   # dane panelu idą do publicznego repozytorium


if __name__ == "__main__":
    unittest.main()
