# -*- coding: utf-8 -*-
"""Testy offline pakietu swiat/pustynia_pas_gra („Pustynia w grze”, czwarty biom, otwarta 18.12.2026 — D-302). Bez Studio.

    python -B swiat/pustynia_pas_gra/testy/test_pustyni.py        (unittest; kod 1 przy błędzie)

Wzór: swiat/dzungla_pas_gra/testy/test_dzungli.py, w skrócie (17.12.2026, agent Karola, zadanie „Pustynia”):
1. Dane: generator deterministyczny i aktualny; strefy i poziomy 45–65; aktorzy = przeciwnicy = szablony.
2. Otwarta brama (Karol 18.12, zadanie: otwarcie Pustyni, D-302; do 18.12 testy pilnowały zamknięcia — pytanie 244):
   pakiet JEST w tools/publikacja_bc.json (za Dżunglą, wpis = zbuduj.WPIS_WYDANIA), mapa nazywa się PustyniaPas
   (Dżungla zdejmuje „Desert coming soon”), zbuduj.py --publikacja --sucho przechodzi (źródła bez strażnika Studio).
3. Walka: wygrane klas wzorcowych w widełkach (zwykli 60–90%, Sfinks 30–60%, Strażnik 25–45%, rozstęp klas ≤ 20 pp).
4. Styki: haczyk PrzygotowanieAktorow we wspólnych skryptach potworów, PustyniaPasGra w stanie gracza i mostku walki,
   jajko Pustyni w scenkach jajka, ikony pięciu petów; zbuduj.py --sucho; kod Luau parsuje się; brak ścieżek lokalnych.
"""
import importlib.util
import json
import os
import re
import statistics
import subprocess
import sys
import tempfile
import unittest

TU = os.path.dirname(os.path.abspath(__file__))
PAKIET = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(PAKIET))
PAS = os.path.join(REPO, "swiat", "las_pas_gra")
sys.dont_write_bytecode = True
for _s in (PAKIET, PAS, os.path.join(REPO, "tools", "walka"), os.path.join(REPO, "swiat", "test_walki2")):
    if _s not in sys.path:
        sys.path.insert(0, _s)


def _modul(nazwa, sciezka):
    spec = importlib.util.spec_from_file_location(nazwa, sciezka)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


import sprawdz_luau_pasa  # noqa: E402

PRZ = _modul("przeciwnicy_pustyni_test", os.path.join(PAKIET, "przeciwnicy.py"))
GEN = _modul("generuj_dane_pustyni_test", os.path.join(PAKIET, "generuj_dane.py"))
LM = sprawdz_luau_pasa.luau_mini()
IDS = ["skarabeusz_kulacz", "piaskowir", "skorpion_cierniogon", "kamienny_sfinks", "straznik_klepsydry"]


def czytaj(*czesci):
    with open(os.path.join(*czesci), encoding="utf-8-sig") as f:
        return f.read().replace("\r\n", "\n")


def uruchom(*arg):
    r = subprocess.run([sys.executable, "-B", *arg], cwd=REPO, capture_output=True)
    return r.returncode, r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")


class TestDanych(unittest.TestCase):
    def test_1a_deterministyczny_i_aktualny(self):
        skrypt = os.path.join(PAKIET, "generuj_dane.py")
        kod, wyj = uruchom(skrypt, "--sprawdz")
        self.assertEqual(kod, 0, wyj[-1500:])
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            for d in (a, b):
                self.assertEqual(uruchom(skrypt, "--wyjscie", d)[0], 0)
            for n in ("DanePotworowPustyni.luau", "DanePustyni.luau", "DaneWalkiPustyni.luau", "AktorzyPustyni.luau"):
                t = czytaj(a, n)
                self.assertEqual(t, czytaj(b, n), n)

    def test_1b_strefy_i_poziomy(self):
        dane = czytaj(PAKIET, "zrodla", "DanePotworowPustyni.luau")
        for strefa in ("sr1", "sw1", "ts1", "t1"):
            self.assertIn('"%s"' % strefa, dane)
        poziomy = [int(x) for para in re.findall(r"poziomy = \{ (\d+), (\d+) \}", dane) for x in para]
        self.assertTrue(poziomy, "brak poziomów w danych")
        self.assertGreaterEqual(min(poziomy), 45)
        self.assertLessEqual(max(poziomy), 65)

    def test_1c_aktorzy_przeciwnicy_szablony(self):
        self.assertEqual(sorted(d["id"] for d in PRZ.przeciwnicy()), sorted(IDS))
        aktorzy = czytaj(PAKIET, "zrodla", "AktorzyPustyni.luau")
        zb = czytaj(PAKIET, "zbuduj.py")
        for i in IDS:
            with self.subTest(id=i):
                self.assertIn(i, aktorzy)
                self.assertIn('"%s"' % i, zb)
                self.assertTrue(os.path.isdir(os.path.join(REPO, "swiat", "pustynia_potwory")), "brak pakietu rigów")


class TestOtwartejBramy(unittest.TestCase):
    # Karol 18.12 (zadanie: otwarcie Pustyni, D-302): testy 2a–2c odwrócone — Pustynia otwarta dla graczy
    def test_2a_w_publikacji(self):
        pub = json.loads(czytaj(REPO, "tools", "publikacja_bc.json"))
        nazwy = [p["pakiet"] for p in pub["pakiety"]]
        self.assertIn("pustynia_pas_gra", nazwy, "Pustynia otwarta (D-302): pakiet musi iść do wydania")
        self.assertGreater(nazwy.index("pustynia_pas_gra"), nazwy.index("dzungla_pas_gra"))
        for wymagany in ("stan_gracza", "test_walki2", "areny_walki"):
            self.assertLess(nazwy.index(wymagany), nazwy.index("pustynia_pas_gra"), wymagany)
        wpis = pub["pakiety"][nazwy.index("pustynia_pas_gra")]
        zb = czytaj(PAKIET, "zbuduj.py")
        m = re.search(r"\nWPIS_WYDANIA = (\{.*?\n\})\n", zb, re.S)
        self.assertTrue(m, "brak WPIS_WYDANIA w zbuduj.py")
        oczekiwany = eval(m.group(1), {"KONTENER": "PustyniaPasGra"})  # noqa: S307 — stała z naszego pliku
        for klucz, wartosc in oczekiwany.items():   # w liście może być jeszcze „uwagi”
            self.assertEqual(wpis.get(klucz), wartosc, klucz)

    def test_2b_mapa_otwarta(self):
        gen = czytaj(PAKIET, "generuj_dane.py")
        self.assertIn('"kontener": "PustyniaPas"', gen)
        for plik in (("swiat", "pustynia_pas", "krotki", "znaczniki.json"), ("swiat", "pustynia_pas", "krotki", "czesci.json"),
                     ("swiat", "pustynia_pas", "krotki", "plan_pustyni.json"), ("swiat", "pustynia_pas", "kontekst.py"),
                     ("swiat", "pustynia_pas_gra", "zrodla", "DanePustyni.luau"),
                     ("swiat", "pustynia_pas_gra", "zrodla", "DanePotworowPustyni.luau"), ("swiat", "dzwiek_gra", "ustawienia.json")):
            with self.subTest(plik="/".join(plik)):
                t = czytaj(REPO, *plik)
                self.assertNotIn('PustyniaPasSzkic"', t)
                self.assertNotIn("PustyniaPasSzkic/", t)
        self.assertEqual(json.loads(czytaj(REPO, "swiat", "pustynia_pas", "krotki", "znaczniki.json"))["kontener"]["nazwa"],
                         "Workspace/PustyniaPas")
        self.assertIn('nazwa = "PustyniaPas"', czytaj(PAKIET, "zrodla", "DanePustyni.luau"))
        self.assertIn('mapa = "PustyniaPas"', czytaj(REPO, "swiat", "dzungla_pas_gra", "zrodla", "DaneDzungli.luau"))
        serwer_pasa = czytaj(PAS, "zrodla", "SerwerPasa.server.luau")
        self.assertIn("Wygenerowane", serwer_pasa)   # Dżungla otwiera bramę tylko przy mapie PustyniaPas z Wygenerowane

    def test_2d_podpis_otwartej_bramy(self):
        """Karol 25.12.2026 (zadanie: wielki przegląd): po Strażniku gracz nie może przeczytać „coming soon” o krainie,
        która jest już w grze. Dotyczy wszystkich pasów: następna kraina w liście wydania = podpis bez „coming soon”."""
        kontenery = {k for p in json.loads(czytaj(REPO, "tools", "publikacja_bc.json"))["pakiety"] for k in p["kontenery"]}
        sprawdzone = 0
        for plik in ("las_pas_gra/zrodla/DanePasa.luau", "bagno_pas_gra/zrodla/DaneBagna.luau",
                     "dzungla_pas_gra/zrodla/DaneDzungli.luau", "pustynia_pas_gra/zrodla/DanePustyni.luau",
                     "gory_pas_gra/zrodla/DaneGor.luau"):
            t = czytaj(REPO, "swiat", *plik.split("/"))
            podpis = re.search(r'podpisBramy = "([^"]+)"', t).group(1)
            mapa = re.search(r'nastepny = \{ mapa = "(\w+)"', t).group(1)
            if mapa + "Gra" in kontenery:
                sprawdzone += 1
                self.assertNotIn("coming soon", podpis.lower(), plik)
        self.assertGreaterEqual(sprawdzone, 4)

    def test_2c_publikacja_buduje(self):
        kod, wyj = uruchom(os.path.join(PAKIET, "zbuduj.py"), "--publikacja", "--sucho")
        self.assertEqual(kod, 0, wyj[-1500:])
        wiersze = [w for w in wyj.splitlines() if w.startswith("[wydanie]")]
        self.assertTrue(wiersze, wyj[-800:])
        self.assertTrue(all(w.endswith("— OK") for w in wiersze), wiersze)


class TestWalki(unittest.TestCase):
    def test_3a_wygrane_klas_w_widelkach(self):
        widelki = {"zwykly": (60, 90), "rzadki": (30, 60), "straznik": (25, 45)}
        ranga = {d["id"]: d["ranga"] for d in PRZ.przeciwnicy()}
        poziomy = {i: PRZ.POZIOMY_TABELI[i][-1:] for i in IDS}
        for pid, Lp, Lgr, w in PRZ.tabela(120, poziomy):
            lo, hi = widelki[ranga[pid]]
            with self.subTest(gatunek=pid, poziom=(Lp, Lgr)):
                self.assertTrue(lo <= statistics.mean(w.values()) <= hi, w)
                self.assertLessEqual(max(w.values()) - min(w.values()), 20, w)


class TestStykow(unittest.TestCase):
    def test_4a_haczyk_aktorow(self):
        z = os.path.join(REPO, "swiat", "las_potwory", "zrodla")
        self.assertIn('"PrzygotowanieAktorow"', czytaj(z, "SerwerPotworow.server.luau"))
        self.assertIn('"PrzygotowanieAktorow"', czytaj(z, "KlientPotworow.client.luau"))

    def test_4b_zrodla_lupu(self):
        self.assertIn("PustyniaPasGra", czytaj(REPO, "swiat", "stan_gracza", "dane.py"))
        self.assertIn("PustyniaPasGra", czytaj(REPO, "swiat", "test_walki2", "zrodla", "SerwerWalki2.server.luau"))

    def test_4c_jajko_i_ikony(self):
        self.assertIn('jajko_pustyni = "DESERT EGG"', czytaj(REPO, "src", "client", "JajkoKoroweClient.client.luau"))
        self.assertIn('jajko_pustyni = "Desert Egg"', czytaj(REPO, "src", "server", "JajkoKorowe.server.luau"))
        ikony = czytaj(REPO, "src", "shared", "IkonyPetow.luau")
        for p in ("kaktusik", "fenek", "wielbladek", "skarabeusz", "sfinksik"):
            self.assertRegex(ikony, r'\n\t%s = "rbxassetid://\d+"' % p)

    def test_4d_sucho(self):
        kod, wyj = uruchom(os.path.join(PAKIET, "zbuduj.py"), "--sucho")
        self.assertEqual(kod, 0, wyj[-2000:])
        self.assertIn("Workspace/PustyniaPasGra", wyj)
        self.assertIn("DaneWalkiPustyni.luau", wyj)

    def test_4e_luau_parsuje_sie(self):
        if LM is None:
            self.skipTest("brak luau_mini")
        for n in ("PrzygotowanieAktorow.luau", "AktorzyPustyni.luau", "DanePustyni.luau", "DanePotworowPustyni.luau"):
            with self.subTest(plik=n):
                LM.Parser(czytaj(PAKIET, "zrodla", n), n, LM.Interpreter()).program()
        kod, wyj = uruchom(os.path.join(TU, "proba_play.py"), "--sprawdz")
        self.assertEqual(kod, 0, wyj[-1500:])

    def test_4f_bez_sciezek_lokalnych(self):
        wzor = re.compile(r"[A-Za-z]:\\\\?Users|/Users/|/home/|AppData|@[a-z0-9-]+\.(?:com|pl)\b", re.I)
        for korzen, _, pliki in os.walk(PAKIET):
            if "__pycache__" in korzen:
                continue
            for nazwa in pliki:
                if nazwa.endswith((".py", ".luau", ".md", ".json")) and nazwa != "test_pustyni.py":
                    with self.subTest(plik=nazwa):
                        self.assertIsNone(wzor.search(czytaj(korzen, nazwa)))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    unittest.main(verbosity=2)
