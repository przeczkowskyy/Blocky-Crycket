# -*- coding: utf-8 -*-
"""Ustalenia z rozmowy z przewodnikiem (D-246, 7.12.2026) i samoczynny zapis rozmów.

Uruchomienie (z katalogu panel/):  python -B -m unittest testy.test_ustalenia

Sprawdza: nowa decyzja ✅ na końcu Rejestru (przed stopką, numer = największy + 1, podpis osoby, ślad w Dzienniku),
odmowy (dubel, numer w tytule, brak imienia), wpis „ustalenie” ze skrzynki chmury oraz pobranie zapisów rozmów
z ElevenLabs do folderu lokalnego (bez sieci — podstawione wywołanie usługi).
"""
import io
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
from bc import przewodnik as P  # noqa: E402
from bc import sejf, zapis  # noqa: E402
from testy.test_zapis import DECYZJE, DZIS, Baza  # noqa: E402

NOWA = ["", "### D-006 Broń w świecie całkiem schowana",
        "✅ zatwierdzona · z rozmowy · %s · źródło: ustalone na głos w rozmowie z przewodnikiem panelu, "
        "zapisane przez przewodnika · zdecydował: Karol %s" % (DZIS, DZIS),
        "- **Co:** Broń nie jest widoczna przy chodzeniu po świecie; tarcza zostaje.",
        "- **Do sprawdzenia:** agent porówna ten wpis z zapisem rozmowy i dopisze szczegóły."]


class TestNowaDecyzja(Baza):
    def dodaj(self, tytul="Broń w świecie całkiem schowana", kto="Karol"):
        return zapis.dodaj_decyzje(tytul, "Broń nie jest widoczna przy chodzeniu po świecie; tarcza zostaje.", None,
                                   self.wersja("decyzje"), kto)

    def test_nowa_decyzja_na_koncu_przed_stopka(self):
        w = self.dodaj()
        self.assertTrue(w["ok"])
        self.assertEqual(w["id"], "D-006")
        oczek = DECYZJE.replace("Opis ostatniej.\n", "Opis ostatniej.\n" + "\n".join(NOWA) + "\n")
        self.assertPlik("decyzje", oczek)
        d = {x["id"]: x for x in sejf.plan()["decyzje"]}
        self.assertEqual(d["D-006"]["status"], "zatwierdzona")
        self.assertEqual(d["D-006"]["zdecydowal"]["kto"], "Karol")
        self.assertIsNone(d["D-006"].get("czeka_na"))                       # D-248: nic nie czeka na drugą osobę
        dziennik = self.bajty("dziennik").decode("utf-8")
        self.assertIn("nowa decyzja D-006 ✅ z rozmowy z przewodnikiem", dziennik)

    def test_odmowy(self):
        self.dodaj()
        e = self.assertBlad(409, self.dodaj, "broń w świecie CAŁKIEM schowana")      # to samo ustalenie drugi raz
        self.assertEqual(e.dodatkowe.get("kod"), "juz_zapisane")
        self.assertBlad(400, self.dodaj, "D-007 Coś z numerem")
        self.assertBlad(400, self.dodaj, "   ")
        self.assertBlad(400, zapis.dodaj_decyzje, "Tytuł", "", None, self.wersja("decyzje"), "Karol")
        self.assertBlad(400, self.dodaj, "Inny tytuł", zapis.DOMYSLNE_IMIE)
        self.assertBlad(409, zapis.dodaj_decyzje, "Inny tytuł", "Treść.", None, "zla-wersja", "Karol")


class TestNowaDecyzjaCRLF(TestNowaDecyzja):
    nl = "\r\n"


class TestUstalenieZeSkrzynki(unittest.TestCase):
    def test_ustalenie_idzie_do_rejestru_ze_znacznikiem_chmury(self):
        wpis = {"id": "u", "kto": "Paweł", "typ": "ustalenie", "cel": "",
                "dane": {"tytul": "Kuźnia u Pawła", "tresc": "Kuźnię prowadzi Paweł.", "gra": "bc"}}
        with mock.patch.object(sejf, "plan", return_value={"wersje": {"decyzje": "w1"}}), \
                mock.patch.object(zapis, "dodaj_decyzje", return_value={"ok": True, "id": "D-249"}) as d:
            self.assertIn("D-249 (Paweł)", C.zastosuj(wpis))
        d.assert_called_once_with("Kuźnia u Pawła", "Kuźnię prowadzi Paweł.", "bc", "w1", "Paweł", "kod osobisty w chmurze")
        self.assertIn("pominięte", C.zastosuj(dict(wpis, kto="Gość")))


class TestZapisRozmow(unittest.TestCase):
    def setUp(self):
        self.kat = tempfile.mkdtemp(prefix="bc-rozmowy-")
        self.addCleanup(shutil.rmtree, self.kat, True)
        for latka in (mock.patch.object(P, "katalog_rozmow", lambda: self.kat),
                      mock.patch.object(P, "agent_id", lambda: "agent_1234567890abcdef")):
            latka.start()
            self.addCleanup(latka.stop)

    def test_zapisuje_tylko_zakonczone_i_tylko_raz(self):
        lista = {"conversations": [
            {"conversation_id": "conv_abc123", "status": "done", "message_count": 3, "start_time_unix_secs": 1765130640,
             "call_duration_secs": 75},
            {"conversation_id": "conv_trwa01", "status": "in-progress", "message_count": 2, "start_time_unix_secs": 1765130700},
            {"conversation_id": "../zly", "status": "done", "message_count": 2, "start_time_unix_secs": 1765130700},
        ]}
        rozmowa = {"analysis": {"transcript_summary": "Krótko o broni."}, "transcript": [
            {"role": "agent", "time_in_call_secs": 0, "message": "Cześć!"},
            {"role": "user", "time_in_call_secs": 5, "message": "Ustalamy: broń schowana."},
            {"role": "agent", "time_in_call_secs": 7, "message": "",
             "tool_calls": [{"tool_name": "zapisz_ustalenie", "params_as_json": "{\"tytul\": \"Broń schowana\"}"}],
             "tool_results": [{"tool_name": "zapisz_ustalenie", "result_value": "Zaplanowane"}]}]}
        wywolania = []

        def wolaj(metoda, sciezka, cialo=None, czas=25):
            wywolania.append(sciezka)
            return lista if sciezka.startswith("/v1/convai/conversations?") else rozmowa

        with mock.patch.object(P, "wolaj", side_effect=wolaj):
            w = P.zapisz_rozmowy()
            self.assertEqual(len(w["nowe"]), 1)
            self.assertEqual(w["pliki"], 1)
            w2 = P.zapisz_rozmowy()                                      # drugi raz nic nowego
            self.assertEqual(w2["nowe"], [])
        self.assertEqual([s for s in wywolania if not s.startswith("/v1/convai/conversations?")],
                         ["/v1/convai/conversations/conv_abc123"])
        with io.open(os.path.join(self.kat, w["nowe"][0]), encoding="utf-8") as f:
            tekst = f.read()
        self.assertIn("**Człowiek:** Ustalamy: broń schowana.", tekst)
        self.assertIn("narzędzie zapisz_ustalenie", tekst)
        self.assertIn("Broń schowana", tekst)
        self.assertIn("Krótko o broni.", tekst)

    def test_watek_nie_startuje_w_testach(self):
        with mock.patch.dict(os.environ, {"BC_PRZEWODNIK_ATRAPA": "1"}), mock.patch.object(P, "_watek", None), \
                mock.patch.object(P.threading, "Thread") as t:
            P.uruchom_w_tle()
        t.assert_not_called()


if __name__ == "__main__":
    unittest.main()
