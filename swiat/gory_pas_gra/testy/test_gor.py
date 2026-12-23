# -*- coding: utf-8 -*-
"""Testy offline pakietu swiat/gory_pas_gra („Góry w grze”, piąty biom, 23.12.2026 — Paweł: „no to wprowadzmy gory”). Bez Studio.

    python -B swiat/gory_pas_gra/testy/test_gor.py        (unittest; kod 1 przy błędzie)

Wzór: swiat/pustynia_pas_gra/testy/test_pustyni.py:
1. Dane: generator deterministyczny i aktualny; strefy i poziomy 65–85; aktorzy = przeciwnicy = szablony.
2. Otwarta brama: pakiet jest w tools/publikacja_bc.json za Pustynią (wpis = zbuduj.WPIS_WYDANIA), mapa nazywa się
   GoryPas, Pustynia otwiera na nią bramę, zbuduj.py --publikacja --sucho przechodzi.
3. Walka: wygrane klas wzorcowych w widełkach (zwykli 60–90%, Yeti 30–60%, Strażnik 25–45%, rozstęp klas ≤ 20 pp).
4. Styki: źródła łupu, próg poziomu, questy, auto-walka, teleport, przelot, brama z kluczem, jajko; Luau parsuje się.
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

PRZ = _modul("przeciwnicy_gor_test", os.path.join(PAKIET, "przeciwnicy.py"))
GEN = _modul("generuj_dane_gor_test", os.path.join(PAKIET, "generuj_dane.py"))
LM = sprawdz_luau_pasa.luau_mini()
IDS = ["baran_dzwonnik", "swistak_skalnik", "orzel_wichroskrzydly", "yeti_szronobrody", "kamienny_pasterz"]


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
            for n in ("DanePotworowGor.luau", "DaneGor.luau", "DaneWalkiGor.luau", "AktorzyGor.luau"):
                t = czytaj(a, n)
                self.assertEqual(t, czytaj(b, n), n)

    def test_1b_strefy_i_poziomy(self):
        dane = czytaj(PAKIET, "zrodla", "DanePotworowGor.luau")
        for strefa in ("br1", "cm1", "wc1", "ry1"):
            self.assertIn('"%s"' % strefa, dane)
        poziomy = [int(x) for para in re.findall(r"poziomy = \{ (\d+), (\d+) \}", dane) for x in para]
        self.assertTrue(poziomy, "brak poziomów w danych")
        self.assertGreaterEqual(min(poziomy), 65)
        self.assertLessEqual(max(poziomy), 85)

    def test_1c_aktorzy_przeciwnicy_szablony(self):
        self.assertEqual(sorted(d["id"] for d in PRZ.przeciwnicy()), sorted(IDS))
        aktorzy = czytaj(PAKIET, "zrodla", "AktorzyGor.luau")
        zb = czytaj(PAKIET, "zbuduj.py")
        for i in IDS:
            with self.subTest(id=i):
                self.assertIn(i, aktorzy)
                self.assertIn('"%s"' % i, zb)
                self.assertTrue(os.path.isdir(os.path.join(REPO, "swiat", "gory_potwory")), "brak pakietu rigów")


class TestOtwartejBramy(unittest.TestCase):
    def test_2a_w_publikacji(self):
        pub = json.loads(czytaj(REPO, "tools", "publikacja_bc.json"))
        nazwy = [p["pakiet"] for p in pub["pakiety"]]
        self.assertIn("gory_pas_gra", nazwy)
        self.assertGreater(nazwy.index("gory_pas_gra"), nazwy.index("pustynia_pas_gra"))
        for wymagany in ("stan_gracza", "test_walki2", "areny_walki"):
            self.assertLess(nazwy.index(wymagany), nazwy.index("gory_pas_gra"), wymagany)
        wpis = pub["pakiety"][nazwy.index("gory_pas_gra")]
        zb = czytaj(PAKIET, "zbuduj.py")
        m = re.search(r"\nWPIS_WYDANIA = (\{.*?\n\})\n", zb, re.S)
        self.assertTrue(m, "brak WPIS_WYDANIA w zbuduj.py")
        oczekiwany = eval(m.group(1), {"KONTENER": "GoryPasGra"})  # noqa: S307 — stała z naszego pliku
        for klucz, wartosc in oczekiwany.items():   # w liście może być jeszcze „uwagi”
            self.assertEqual(wpis.get(klucz), wartosc, klucz)

    def test_2b_mapa_otwarta(self):
        self.assertEqual(json.loads(czytaj(REPO, "swiat", "gory_pas", "krotki", "znaczniki.json"))["kontener"]["nazwa"], "Workspace/GoryPas")
        self.assertIn('nazwa = "GoryPas"', czytaj(PAKIET, "zrodla", "DaneGor.luau"))
        self.assertIn('mapa = "GoryPas"', czytaj(REPO, "swiat", "pustynia_pas_gra", "zrodla", "DanePustyni.luau"))
        self.assertIn('mapa = "LodowiecPas"', czytaj(PAKIET, "zrodla", "DaneGor.luau"))
        for plik in (("swiat", "gory_pas", "krotki", "czesci.json"), ("swiat", "gory_pas_gra", "zrodla", "DanePotworowGor.luau")):
            self.assertNotIn("GoryPasSzkic", czytaj(REPO, *plik))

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
        self.assertIn("GoryPasGra", czytaj(REPO, "swiat", "stan_gracza", "dane.py"))
        self.assertIn("GoryPasGra", czytaj(REPO, "swiat", "test_walki2", "zrodla", "SerwerWalki2.server.luau"))

    def test_4c_styki_z_reszta_gry(self):
        self.assertIn('jajko_gor = "PEAK EGG"', czytaj(REPO, "src", "client", "JajkoKoroweClient.client.luau"))
        self.assertIn('jajko_gor = "Peak Egg"', czytaj(REPO, "src", "server", "JajkoKorowe.server.luau"))
        for plik in (("src", "server", "AutoWalka.server.luau"), ("src", "server", "Questy.server.luau"), ("swiat", "poradnik", "zrodla", "KlientPoradnika.client.luau"),
                     ("swiat", "las_potwory", "zrodla", "Stale.luau"), ("swiat", "areny_walki", "zrodla", "DaneAren.luau"), ("swiat", "bizuteria", "ustawienia.json"),
                     ("swiat", "kowal_proba", "ustawienia.json"), ("swiat", "teleport_chmury", "krainy.json"), ("swiat", "cutscenka_biomu", "ustawienia.json")):
            with self.subTest(plik="/".join(plik)):
                self.assertIn("GoryPasGra", czytaj(REPO, *plik))
        bramy = _modul("bramy_gor_test", os.path.join(REPO, "swiat", "bramy_krain", "dane.py")).USTAWIENIA["bramy"]
        b = next(x for x in bramy if x["id"] == "gory")
        self.assertEqual((b["gra"], b["atrybut"], b["przelot"]), ("PustyniaPasGra", "PokonalStraznikaPustyni", "gory"))
        self.assertIn("akcent_gory", czytaj(REPO, "swiat", "bramy_krain", "zrodla", "DaneBramKrain.luau"))

    def test_4d_sucho(self):
        kod, wyj = uruchom(os.path.join(PAKIET, "zbuduj.py"), "--sucho")
        self.assertEqual(kod, 0, wyj[-2000:])
        self.assertIn("Workspace/GoryPasGra", wyj)
        self.assertIn("DaneWalkiGor.luau", wyj)

    def test_4e_luau_parsuje_sie(self):
        if LM is None:
            self.skipTest("brak luau_mini")
        for n in ("PrzygotowanieAktorow.luau", "AktorzyGor.luau", "DaneGor.luau", "DanePotworowGor.luau"):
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
                if nazwa.endswith((".py", ".luau", ".md", ".json")) and nazwa != "test_gor.py":
                    with self.subTest(plik=nazwa):
                        self.assertIsNone(wzor.search(czytaj(korzen, nazwa)))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    unittest.main(verbosity=2)
