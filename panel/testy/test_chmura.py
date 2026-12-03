# -*- coding: utf-8 -*-
"""Panel w chmurze po stronie komputera (bc/chmura.py): stałe kody osobiste, zapis wpisów ze skrzynki, kolejność
„zapisz → odśwież chmurę → potwierdź odbiór”, brak powtórnego zapisu tego samego wpisu.

Uruchomienie (z katalogu panel/):  python -B -m unittest testy.test_chmura
Bez sieci i bez Cloudflare — skrzynka, wdrożenie i zapis do sejfu są podstawione.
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

from bc import chmura as C  # noqa: E402
from bc import raporty, sejf, zapis  # noqa: E402
from bc.rdzen import BladHTTP  # noqa: E402


class TestChmura(unittest.TestCase):
    def setUp(self):
        self.kat = tempfile.mkdtemp(prefix="bc-chmura-")
        latka = mock.patch.object(C, "_plik_stanu", lambda: os.path.join(self.kat, "chmura.json"))
        latka.start()
        self.addCleanup(latka.stop)
        self.addCleanup(shutil.rmtree, self.kat, True)

    def test_kody_sa_osobiste_i_stale(self):
        k = C.kody()
        self.assertEqual(sorted(k), ["Karol", "Paweł"])
        self.assertRegex(k["Karol"], r"^karol-[a-z2-9]{10}$")
        self.assertRegex(k["Paweł"], r"^pawel-[a-z2-9]{10}$")
        self.assertEqual(C.kody(), k)                           # drugi raz te same
        self.assertNotEqual(C.kody(nowe=True), k)
        self.assertEqual(C.klucz_skrzynki(), C.klucz_skrzynki())
        self.assertGreaterEqual(len(C.klucz_skrzynki()), 30)

    def test_decyzja_ze_skrzynki_trafia_do_raportu_z_imieniem(self):
        wpis = {"id": "a", "kto": "Paweł", "typ": "decyzja", "cel": "r-20261202-192423-7cfd", "dane": {"wartosc": "do_poprawy", "komentarz": "za ciemno"}}
        with mock.patch.object(raporty, "raport", return_value={"status": "czeka"}), mock.patch.object(raporty, "zapisz_decyzje") as z:
            self.assertIn("do_poprawy", C.zastosuj(wpis))
        z.assert_called_once_with("r-20261202-192423-7cfd", "do_poprawy", "Paweł", "za ciemno")

    def test_decyzja_nie_nadpisuje_nowszej_ani_nieistniejacego_raportu(self):
        wpis = {"id": "a", "kto": "Karol", "typ": "decyzja", "cel": "r-20261202-192423-7cfd", "dane": {"wartosc": "zaakceptowane"}}
        with mock.patch.object(raporty, "raport", return_value={"status": "zaakceptowane"}), mock.patch.object(raporty, "zapisz_decyzje") as z:
            self.assertIn("pominięte", C.zastosuj(wpis))
        with mock.patch.object(raporty, "raport", return_value=None), mock.patch.object(raporty, "zapisz_decyzje") as z2:
            self.assertIn("pominięte", C.zastosuj(wpis))
        z.assert_not_called()
        z2.assert_not_called()

    def test_odpowiedz_ze_skrzynki_ma_znacznik_chmury(self):
        wpis = {"id": "b", "kto": "Paweł", "typ": "odpowiedz", "cel": "153", "dane": {"tekst": "Zgoda."}}
        with mock.patch.object(sejf, "plan", return_value={"wersje": {"pytania": "w1"}}), mock.patch.object(zapis, "odpowiedz") as o:
            C.zastosuj(wpis)
        o.assert_called_once_with(153, "Zgoda.", "w1", "Paweł", "kod osobisty w chmurze")

    def test_potwierdzenie_decyzji_ze_skrzynki_niesie_stan_widziany_w_chmurze(self):
        wobec = {"status": "zatwierdzona", "kto": "Karol Balucki", "data": "2026-12-01"}
        wpis = {"id": "c", "kto": "Paweł", "typ": "potwierdzenie", "cel": "D-218",
                "dane": {"odpowiedz": "zgoda", "uzasadnienie": "", "wobec": wobec}}
        with mock.patch.object(zapis, "potwierdz_decyzje") as p:
            self.assertIn("zgoda", C.zastosuj(wpis))
            self.assertIn("pominięte", C.zastosuj(dict(wpis, cel="../D-218")))
        p.assert_called_once()
        self.assertEqual(p.call_args[0], ("D-218", "zgoda", None, None, "Paweł", "kod osobisty w chmurze"))
        self.assertEqual(p.call_args[1], {"odcisk": sejf.odcisk_decyzji(
            "D-218", "zatwierdzona", {"zdecydowal": {"kto": "Karol Balucki", "data": "2026-12-01"}})})

    def test_nieaktualna_ze_skrzynki_tylko_dla_czekajacej_i_niezmienionej(self):
        wobec = {"status": "zatwierdzona", "kto": "Paweł", "data": "2026-11-27"}
        d = {"id": "D-163", "status": "zatwierdzona", "zdecydowal": {"kto": "Paweł", "data": "2026-11-27"}, "czeka_na": "Karol"}
        wpis = {"id": "d", "kto": "Karol", "typ": "status", "cel": "D-163", "dane": {"status": "nieaktualna", "wobec": wobec}}
        with mock.patch.object(sejf, "plan", return_value={"decyzje": [d], "wersje": {"decyzje": "w7"}}), \
                mock.patch.object(zapis, "zmien_status_decyzji") as z:
            self.assertIn("nieaktualna (Karol)", C.zastosuj(wpis))
            z.assert_called_once_with("D-163", "nieaktualna", None, "w7", "Karol", "kod osobisty w chmurze")
            z.reset_mock()
            self.assertIn("pominięte", C.zastosuj(dict(wpis, kto="Paweł")))                   # nie na niego czeka
            self.assertIn("pominięte", C.zastosuj(dict(wpis, dane={"status": "zatwierdzona", "wobec": wobec})))
            self.assertIn("pominięte", C.zastosuj(dict(wpis, dane={"status": "nieaktualna",
                                                                  "wobec": dict(wobec, data="2026-11-20")})))
            self.assertIn("pominięte", C.zastosuj(dict(wpis, cel="D-999")))                   # nie ma takiej decyzji
            z.assert_not_called()

    def test_obca_osoba_i_nieznany_rodzaj_sa_pomijane(self):
        self.assertIn("pominięte", C.zastosuj({"kto": "Ktoś", "typ": "decyzja", "cel": "x", "dane": {}}))
        self.assertIn("pominięte", C.zastosuj({"kto": "Karol", "typ": "inne", "cel": "x", "dane": {}}))

    def test_obieg_zapisuje_raz_i_potwierdza_dopiero_po_odswiezeniu(self):
        wpisy = [{"id": "w1", "kto": "Paweł", "typ": "decyzja", "cel": "r-1", "dane": {"wartosc": "zaakceptowane"}}]
        kolejnosc = []
        with mock.patch.object(C, "skrzynka", return_value=wpisy), \
                mock.patch.object(C, "zastosuj", side_effect=lambda w: kolejnosc.append("zapis") or "ok") as z, \
                mock.patch.object(C, "odswiez", side_effect=lambda: kolejnosc.append("odśwież") or "pliki") as o, \
                mock.patch.object(C, "potwierdz", side_effect=lambda ids: kolejnosc.append("potwierdź %s" % ids)) as pt, \
                mock.patch.object(C, "odcisk_danych", return_value="x"):
            self.assertEqual(C.obieg(), {"nowe": 1, "czeka": 1})
            self.assertEqual(kolejnosc, ["zapis", "odśwież", "potwierdź ['w1']"])
            self.assertEqual(C.obieg()["nowe"], 0)              # ten sam wpis drugi raz: bez ponownego zapisu
        self.assertEqual(z.call_count, 1)
        self.assertEqual(o.call_count, 2)
        self.assertEqual(pt.call_count, 2)

    def test_obieg_nie_potwierdza_gdy_odswiezenie_sie_nie_uda(self):
        wpisy = [{"id": "w2", "kto": "Karol", "typ": "decyzja", "cel": "r-2", "dane": {"wartosc": "zaakceptowane"}}]
        with mock.patch.object(C, "skrzynka", return_value=wpisy), mock.patch.object(C, "zastosuj", return_value="ok") as z, \
                mock.patch.object(C, "odswiez", side_effect=RuntimeError("brak sieci")), mock.patch.object(C, "potwierdz") as pt, \
                mock.patch.object(C, "odcisk_danych", return_value="x"):
            with self.assertRaises(RuntimeError):
                C.obieg()
            with self.assertRaises(RuntimeError):
                C.obieg()
        pt.assert_not_called()
        self.assertEqual(z.call_count, 1)                       # zapis w sejfie się nie dubluje

    def test_blad_zapisu_nie_zatrzymuje_skrzynki(self):
        wpisy = [{"id": "w3", "kto": "Paweł", "typ": "odpowiedz", "cel": "9999", "dane": {"tekst": "x"}}]
        with mock.patch.object(C, "skrzynka", return_value=wpisy), mock.patch.object(C, "zastosuj", side_effect=BladHTTP(404, "Nie ma pytania")), \
                mock.patch.object(C, "odswiez", return_value="pliki"), mock.patch.object(C, "potwierdz") as pt, mock.patch.object(C, "odcisk_danych", return_value="x"):
            self.assertEqual(C.obieg()["nowe"], 1)
        pt.assert_called_once_with(["w3"])

    def test_zeton_pokoju_jest_taki_jak_ciasteczko_w_chmurze(self):
        import hashlib
        kod = C.kody()["Paweł"]
        self.assertEqual(C.zeton_pokoju("Paweł"), "1." + hashlib.sha256(("bc-panel|wejscie|1|" + kod).encode("utf-8")).hexdigest())
        self.assertTrue(C.zeton_pokoju("Karol").startswith("0."))
        self.assertIsNone(C.zeton_pokoju("Ktoś"))
        self.assertNotIn(kod, C.zeton_pokoju("Paweł"))

    def test_pilnowanie_jest_wylaczone_bez_wdrozenia(self):
        with mock.patch("threading.Thread") as watek:
            C._watek = None
            C.uruchom_w_tle()
        watek.assert_not_called()


if __name__ == "__main__":
    unittest.main()
