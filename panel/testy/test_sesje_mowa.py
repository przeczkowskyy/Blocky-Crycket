# -*- coding: utf-8 -*-
"""Głos agenta z serwera (bc/sesje.py: mowa, GLOSY_MOWY) i pokój we wspólnej scenie.

Uruchomienie (z katalogu panel/):  python -B -m unittest testy.test_sesje_mowa

Sprawdza: plik z wypowiedzią powstaje raz i potem wraca z pamięci podręcznej, różne głosy to różne pliki, złe dane,
brak pakietu edge-tts (503), błąd usługi (502, bez śmieci na dysku), pokój w scenie (zmiana, zły pokój).
Bez sieci — synteza jest podstawiona.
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

from bc import sesje  # noqa: E402
from bc.rdzen import BladHTTP  # noqa: E402


class TestMowaAgenta(unittest.TestCase):
    def setUp(self):
        sesje._reset_do_testow()
        self.kat = tempfile.mkdtemp(prefix="bc_test_mowa_")
        self.wywolania = []

        def syntezuj(tekst, glos_uslugi, cel):
            self.wywolania.append((tekst, glos_uslugi))
            with open(cel, "wb") as f:
                f.write(b"ID3" + b"\0" * 400)

        self.latki = [mock.patch.object(sesje, "_kat_mowy", lambda: self.kat),
                      mock.patch.object(sesje, "_syntezuj", side_effect=syntezuj),
                      mock.patch.object(sesje, "mowa_dostepna", lambda: True)]
        for l in self.latki:
            l.start()

    def tearDown(self):
        for l in self.latki:
            l.stop()
        shutil.rmtree(self.kat, ignore_errors=True)

    def test_plik_i_pamiec_podreczna(self):
        p1 = sesje.mowa("  Cześć,   tu agent. ", "marek")
        self.assertTrue(os.path.isfile(p1) and p1.endswith(".mp3"))
        self.assertEqual(self.wywolania, [("Cześć, tu agent.", "pl-PL-MarekNeural")])   # białe znaki ściśnięte
        self.assertEqual(sesje.mowa("Cześć, tu agent.", "marek"), p1)                    # drugi raz bez syntezy
        self.assertEqual(len(self.wywolania), 1)
        p2 = sesje.mowa("Cześć, tu agent.", "andrew")
        self.assertNotEqual(p1, p2)
        self.assertEqual(self.wywolania[-1][1], "en-US-AndrewMultilingualNeural")
        self.assertEqual([n for n in os.listdir(self.kat) if n.endswith(".tmp")], [])

    def test_zle_dane(self):
        for tekst, glos in (("", "marek"), ("   ", "marek"), (None, "marek"), ("x" * 601, "marek"), ("Cześć", "nieznany"), ("Cześć", None)):
            with self.assertRaises(BladHTTP, msg=str((tekst, glos))):
                sesje.mowa(tekst, glos)
        self.assertEqual(self.wywolania, [])

    def test_brak_pakietu(self):
        with mock.patch.object(sesje, "mowa_dostepna", lambda: False):
            with self.assertRaises(BladHTTP) as k:
                sesje.mowa("Cześć", "marek")
        self.assertEqual(k.exception.status, 503)

    def test_blad_uslugi_nie_zostawia_plikow(self):
        with mock.patch.object(sesje, "_syntezuj", side_effect=RuntimeError("403")):
            with self.assertRaises(BladHTTP) as k:
                sesje.mowa("Cześć", "zofia")
        self.assertEqual(k.exception.status, 502)
        self.assertEqual(os.listdir(self.kat), [])

    def test_lista_glosow(self):
        s = sesje._t_mowa_stan(None)
        self.assertTrue(s["dostepna"])
        self.assertEqual([g["id"] for g in s["glosy"]], ["marek", "zofia", "andrew", "brian", "ava", "emma"])

    def test_pokoj_w_scenie(self):
        self.assertEqual(sesje.scena()["pokoj"], "")
        s = sesje.ustaw_scene("Karol", pokoj="plan")
        self.assertEqual((s["pokoj"], s["wersja"], s["kto"]), ("plan", 1, "Karol"))
        self.assertEqual(sesje.ustaw_scene("Paweł", sprawa="p1")["pokoj"], "plan")     # sama sprawa nie rusza pokoju
        self.assertEqual(sesje.ustaw_scene("Paweł", pokoj="")["pokoj"], "")            # "" = cała plansza
        with self.assertRaises(BladHTTP):
            sesje.ustaw_scene("Karol", pokoj="piwnica")


if __name__ == "__main__":
    unittest.main()
