# -*- coding: utf-8 -*-
"""Przewodnik głosowy (bc/przewodnik.py): klucz z pliku .env, dostępność, adres rozmowy, limit, brak wycieku klucza.

Uruchomienie (z katalogu panel/):  python -B -m unittest testy.test_przewodnik

Bez sieci: adres rozmowy idzie przez atrapę albo podstawione wywołanie. Sprawdza też, że definicja agenta w
repozytorium zgadza się z ekranem (każde narzędzie agenta ma swoją funkcję w v2.js) i wymaga adresu z podpisem.
"""
import io
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
import urllib.error
from unittest import mock

sys.dont_write_bytecode = True
PANEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PANEL not in sys.path:
    sys.path.insert(0, PANEL)

from bc import przewodnik as P  # noqa: E402
from bc.rdzen import BladHTTP  # noqa: E402

KLUCZ = "sk_" + "ab12" * 12                                    # zmyślony, w kształcie prawdziwego


class TestPrzewodnik(unittest.TestCase):
    def setUp(self):
        self.kat = tempfile.mkdtemp(prefix="bc-przewodnik-")
        self.env = os.path.join(self.kat, "env")
        self.id = os.path.join(self.kat, "id.json")
        srodowisko = {k: v for k, v in os.environ.items() if k not in ("ELEVENLABS_API_KEY", "BC_PRZEWODNIK_ATRAPA")}
        srodowisko.update({"BC_PRZEWODNIK_ENV": self.env, "BC_PRZEWODNIK_ID": self.id, "BC_PRZEWODNIK_WLACZONY": "1"})
        for latka in (mock.patch.dict(os.environ, srodowisko, clear=True),
                      mock.patch.object(P, "_plik_licznika", lambda: os.path.join(self.kat, "licznik.json"))):
            latka.start()
            self.addCleanup(latka.stop)
        self.addCleanup(shutil.rmtree, self.kat, True)

    def _klucz(self, tresc):
        with io.open(self.env, "w", encoding="utf-8") as f:
            f.write(tresc)

    def _agent(self, agent="agent_1234567890abcdef"):
        with io.open(self.id, "w", encoding="utf-8") as f:
            json.dump({"agent_id": agent}, f)

    def test_klucz_z_pliku_w_roznych_zapisach(self):
        self.assertEqual(P.klucz(), "")                         # nie ma pliku
        for tresc in ("ELEVENLABS_API_KEY=%s\n", "INNE=1\nELEVENLABS_API_KEY = \"%s\"\r\n", "﻿export ELEVENLABS_API_KEY='%s'\n"):
            self._klucz(tresc % KLUCZ)
            self.assertEqual(P.klucz(), KLUCZ, tresc)
        self._klucz(KLUCZ + "\n")                               # goły klucz bez nazwy zmiennej się nie liczy
        self.assertEqual(P.klucz(), "")
        with mock.patch.dict(os.environ, {"ELEVENLABS_API_KEY": "sk_ze_srodowiska"}):
            self.assertEqual(P.klucz(), "sk_ze_srodowiska")

    def test_dostepnosc_mowi_czego_brakuje(self):
        s = P.stan()
        self.assertFalse(s["dostepny"])
        self.assertIn("klucza", s["powod"])
        self._klucz("ELEVENLABS_API_KEY=%s\n" % KLUCZ)
        self.assertIn("agent", P.stan()["powod"])
        self._agent("zły identyfikator ze spacją")
        self.assertFalse(P.stan()["dostepny"])
        self._agent()
        self.assertEqual(P.stan(), {"dostepny": True, "powod": ""})
        self.assertNotIn(KLUCZ, json.dumps(P.stan()))

    def test_domyslnie_wylaczony_i_nie_wola_uslugi(self):
        """D-253: bez włącznika w konfiguracji lokalnej przewodnik jest wyłączony, choć klucz i agent są."""
        self._klucz("ELEVENLABS_API_KEY=%s\n" % KLUCZ)
        self._agent()
        del os.environ["BC_PRZEWODNIK_WLACZONY"]
        with mock.patch.object(P.rdzen, "konfiguracja", return_value={"przewodnik": {"wlaczony": True}}):
            self.assertTrue(P.wlaczony())                       # konfiguracja lokalna właściciela klucza włącza
        with mock.patch.object(P.rdzen, "konfiguracja", return_value={"przewodnik": {"wlaczony": False}}), \
                mock.patch.object(P, "wolaj", side_effect=AssertionError("wyłączony przewodnik nie woła ElevenLabs")):
            s = P.stan()
            self.assertEqual((s["dostepny"], s.get("wylaczony")), (False, True))
            self.assertIn("D-253", s["powod"])
            with mock.patch.dict(os.environ, {"BC_PRZEWODNIK_ATRAPA": "1"}), self.assertRaises(BladHTTP) as k:
                P.adres_rozmowy("Karol")
            self.assertEqual(k.exception.status, 503)

    def test_wspolny_plik_nie_wlacza_przewodnika(self):
        """Włącznik jest zastrzeżony dla konfiguracji lokalnej: wspólny plik z repo nie wyda cudzych kredytów."""
        from bc import rdzen
        wspolna = rdzen._bezpieczna_wspolna({"przewodnik": {"wlaczony": True}})
        self.assertNotIn("wlaczony", wspolna.get("przewodnik", {}))
        self.assertIs(rdzen.DOMYSLNA["przewodnik"]["wlaczony"], False)

    def test_adres_rozmowy_wymaga_klucza_i_agenta(self):
        with self.assertRaises(BladHTTP) as k:
            P.adres_rozmowy("Karol")
        self.assertEqual(k.exception.status, 503)

    def test_adres_rozmowy_i_dzienny_limit(self):
        self._klucz("ELEVENLABS_API_KEY=%s\n" % KLUCZ)
        self._agent()
        with mock.patch.dict(os.environ, {"BC_PRZEWODNIK_ATRAPA": "1"}), mock.patch.object(P, "LIMIT_DZIENNY", 2):
            a, b = P.adres_rozmowy("Karol"), P.adres_rozmowy("Paweł")
            self.assertTrue(a["signed_url"].startswith("wss://"))
            self.assertEqual((a["nr"], b["nr"]), (1, 2))
            with self.assertRaises(BladHTTP) as k:
                P.adres_rozmowy("Karol")
            self.assertEqual(k.exception.status, 429)

    def test_adres_z_uslugi_i_zla_odpowiedz(self):
        self._klucz("ELEVENLABS_API_KEY=%s\n" % KLUCZ)
        self._agent("agent_abc12345")
        with mock.patch.object(P, "wolaj", return_value={"signed_url": "wss://api.elevenlabs.io/v1/convai/conversation?x=1"}) as w:
            self.assertEqual(P.adres_rozmowy("Karol")["signed_url"], "wss://api.elevenlabs.io/v1/convai/conversation?x=1")
            self.assertIn("agent_id=agent_abc12345", w.call_args[0][1])
        for zla in ({}, {"signed_url": "https://nie-ten-adres"}, {"signed_url": None}):
            with mock.patch.object(P, "wolaj", return_value=zla), self.assertRaises(BladHTTP) as k:
                P.adres_rozmowy("Karol")
            self.assertEqual(k.exception.status, 502)

    def test_blad_uslugi_nie_zdradza_klucza(self):
        self._klucz("ELEVENLABS_API_KEY=%s\n" % KLUCZ)
        tresc = io.BytesIO(('{"detail": "invalid key %s"}' % KLUCZ).encode("utf-8"))
        blad = urllib.error.HTTPError("https://api.elevenlabs.io/x", 401, "Unauthorized", {}, tresc)
        with mock.patch("urllib.request.urlopen", side_effect=blad), self.assertRaises(BladHTTP) as k:
            P.wolaj("GET", "/v1/user")
        self.assertEqual(k.exception.status, 502)
        self.assertNotIn(KLUCZ, str(k.exception))
        self.assertIn("<klucz>", str(k.exception))
        with mock.patch("urllib.request.urlopen", side_effect=urllib.error.URLError("brak sieci")), self.assertRaises(BladHTTP) as k:
            P.wolaj("GET", "/v1/user")
        self.assertEqual(k.exception.status, 502)

    def test_definicja_agenta_zgadza_sie_z_ekranem(self):
        with io.open(P.PLIK_DEFINICJI, encoding="utf-8") as f:
            d = json.load(f)
        agent = d["conversation_config"]["agent"]
        self.assertEqual(agent["language"], "pl")
        self.assertTrue(d["platform_settings"]["auth"]["enable_auth"], "agent musi wymagać adresu z podpisem")
        self.assertLessEqual(d["conversation_config"]["conversation"]["max_duration_seconds"], 7200)
        self.assertGreater(d["conversation_config"]["turn"]["silence_end_call_timeout"], 0, "zapomniana rozmowa ma się sama kończyć")
        with io.open(os.path.join(PANEL, "static", "v2", "v2.js"), encoding="utf-8") as f:
            ekran = f.read()
        blok = ekran[ekran.index("const NARZEDZIA = {"):ekran.index("window.bcNarzedziaPrzewodnika")]
        w_ekranie = set(re.findall(r"^  ([a-z_]+): \(", blok, flags=re.M))
        u_agenta = {t["name"] for t in agent["prompt"]["tools"] if t["type"] == "client"}
        self.assertEqual(u_agenta, w_ekranie)
        for t in agent["prompt"]["tools"]:
            if t["type"] == "client":
                self.assertTrue(t.get("expects_response"), t["name"])
        systemowe = {t["name"] for t in agent["prompt"]["tools"] if t["type"] == "system"}
        self.assertIn("skip_turn", systemowe, "przewodnik ma umieć milczeć, gdy ludzie rozmawiają między sobą")
        self.assertNotIn("built_in_tools", agent["prompt"], "usługa pomija wbudowane narzędzia podane poza listą tools")
        for zmienna in re.findall(r"\{\{([a-z_]+)\}\}", agent["first_message"] + agent["prompt"]["prompt"]):
            self.assertIn(zmienna, agent["dynamic_variables"]["dynamic_variable_placeholders"])
            self.assertIn(zmienna + ":", ekran, "ekran nie podaje zmiennej " + zmienna)
        self.assertNotRegex(json.dumps(d), r"sk_[0-9a-f]{20,}")


if __name__ == "__main__":
    unittest.main()
