# -*- coding: utf-8 -*-
"""Testy offline pakietu swiat/bramy_krain (bez Studio):  python -B swiat/bramy_krain/testy/test_bramy_krain.py

Poprawki 3.12.2026 (uwagi Karola po filmie ze scenki bramy krainy):
1. pokonany strażnik leży w scence — moduł ZwlokStraznika jest w budowie pakietu, scenka go woła (klip „upadek” albo
   przewrócenie bryły), czas upadku jest w danych, zwłoki znikają przy cięciu pod kłódkę i w zapasie po scence;
2. czarne paski „Szczelina” skrzydeł bramy nie są kopiowane do skrzydeł sceny, a oryginały chowa nakładka;
3. pasy kinowe scenki bramy (BramaKino) nie znikają na czas przelotu — cutscenka nie chowa ich z HUD-em.
"""
import importlib.util
import os
import sys
import unittest

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
PAKIET = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(PAKIET))
ZR = os.path.join(PAKIET, "zrodla")
sys.path.insert(0, os.path.join(REPO, "tools", "walka"))
try:
    import luau_mini as LM  # noqa: E402
except Exception:  # noqa: BLE001 — plik poza testowanym pakietem; bez niego parsowanie jest pomijane
    LM = None


def czytaj(*czesci):
    with open(os.path.join(*czesci), encoding="utf-8-sig") as f:
        return f.read().replace("\r\n", "\n")


def modul(nazwa, sciezka):
    spec = importlib.util.spec_from_file_location(nazwa, sciezka)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class TestZwlokStraznika(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.zwlok = czytaj(ZR, "ZwlokStraznika.luau")
        cls.scenka = czytaj(ZR, "ScenkaKrainy.luau")
        cls.klient = czytaj(ZR, "KlientBramKrain.client.luau")

    def test_dane_maja_czas_upadku_i_sa_aktualne(self):
        dane = modul("dane_bramy_krain", os.path.join(PAKIET, "dane.py"))
        sc = dane.USTAWIENIA["scena"]
        self.assertGreater(sc["upadek_straznika_s"], 0.5)
        self.assertLess(sc["upadek_straznika_s"], 3.0)
        self.assertEqual(czytaj(ZR, dane.PLIK), dane.tresc())
        self.assertIn("upadek_straznika_s", czytaj(ZR, dane.PLIK))

    def test_modul_w_budowie_pakietu(self):
        zb = czytaj(PAKIET, "zbuduj.py")
        self.assertIn('("ZwlokStraznika.luau", "ModuleScript", "Moduly/ZwlokStraznika", None)', zb)

    def test_zrodla_parsuja_sie(self):
        if LM is None:
            self.skipTest("brak tools/walka/luau_mini.py")
        for nazwa in ("ZwlokStraznika.luau", "ScenkaKrainy.luau", "KlientBramKrain.client.luau"):
            LM.Parser(czytaj(ZR, nazwa), nazwa, LM.Interpreter()).program()

    def test_zwlok_klip_upadek_i_zapas_bryly(self):
        # klip z prototypu walki (jak KlientPotworow) i przewrócenie bryły, gdy klipu nie ma
        for fraza in ("klipy.upadek", "Stale_NAZWA_SZABLONOW", "Stale_NAZWA_PROTOTYPU", "TabelaAktorow", "DaneAktorow",
                      'self.tryb = "bryla"', "fromAxisAngle", "CanCollide, d.CanQuery, d.CanTouch = false, false, false"):
            self.assertIn(fraza, self.zwlok)
        # bez zapisu i sieci, bez cudzych kontenerów: tylko lokalny klon
        for zakazane in ("DataStore", "HttpService", "FireServer", "InvokeServer"):
            self.assertNotIn(zakazane, self.zwlok)

    def test_scenka_uzywa_zwlokow_i_sprzata(self):
        self.assertIn('require(Moduly:WaitForChild("ZwlokStraznika"))', self.scenka)
        self.assertIn("Zwlok.nowy(b, o.folder", self.scenka)
        self.assertIn("zwlok:pad(SC.upadek_straznika_s)", self.scenka)
        # klucz wypada z leżącego ciała, nie ze stojącego punktu
        self.assertIn("zrodloKlucza = zwlok:srodek()", self.scenka)
        # zwłoki znikają przy cięciu pod kłódkę (etap skok), a w zapasie po scence i w SK.zdejmij
        i_skok = self.scenka.index('etap("skok")')
        self.assertLess(i_skok, self.scenka.index("sprzatnijZwloki() --", i_skok) + 1)
        self.assertGreaterEqual(self.scenka.count("sprzatnijZwloki()"), 2)
        self.assertIn("o.zwlok:usun()", self.scenka)
        # żywy widok strażnika (próba) wraca po scence
        self.assertIn("o.zywy()", self.scenka)

    def test_czarne_paski_szczelina(self):
        self.assertIn('d.Name == "Szczelina"', self.scenka)
        self.assertIn("table.insert(szczeliny, d)", self.scenka)
        self.assertIn("for _, p in b.szczeliny do\n\t\tschowaj(o, p)", self.scenka)
        # brama otwarta: oryginały zostają schowane (wrota chowa KlientPasa)
        self.assertIn("SK.zdejmij(w.o, true)", self.klient)
        self.assertIn("function SK.zdejmij(o, zostawSchowane)", self.scenka)

    def test_haczyki_prob(self):
        # haczyki testowe tylko w bloku @proby (wycinanym w wydaniu)
        i0 = self.klient.index("-- @proby: haczyk testowy, w wydaniu wycięty (tools/publikacja_bc.py)\n-- ile czarnych")
        for fraza in ("szczelinyWidoczne", "zwlokJest", "BramaKrainyZwlok"):
            self.assertGreater(self.klient.index(fraza), i0)


class TestPasyKinowePrzelot(unittest.TestCase):
    def test_cutscenka_nie_chowa_pasow_bramy(self):
        kc = czytaj(REPO, "swiat", "cutscenka_biomu", "zrodla", "KlientCutscenki.client.luau")
        linia = [l for l in kc.splitlines() if l.startswith("local POMIJANE_GUI")][0]
        self.assertIn("BramaKino = true", linia)
        # nazwa GUI pasów w KotScenki zgadza się z listą pomijanych
        kot = czytaj(REPO, "swiat", "brama_klodka", "zrodla", "KotScenki.luau")
        self.assertIn('nowyEkran("BramaKino", 45, Enum.ScreenInsets.None)', kot)
        # 15.12.2026: napisy scenek w osobnym GUI (obszar bezpieczny) — też nie znikają z HUD-em
        self.assertIn("BramaKinoNapisy = true", linia)
        self.assertIn('nowyEkran("BramaKinoNapisy", 46, Enum.ScreenInsets.DeviceSafeInsets)', kot)


if __name__ == "__main__":
    unittest.main(verbosity=1)
