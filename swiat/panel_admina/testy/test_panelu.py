# -*- coding: utf-8 -*-
"""Testy panelu admina bez Studio (swiat/panel_admina, 5.12.2026).

    python -B swiat/panel_admina/testy/test_panelu.py

PRAWDZIWY moduł zrodla/LogikaPanelu.luau w interpreterze tools/walka/luau_mini.py: kto jest adminem (lista, właściciel,
Studio), katalog przymierzalni z czterech źródeł (bronie i tarcze, zbroje gładkie, zbroje Wojownika, StrojeKota) bez
powtórzeń i w stałej kolejności, filtry, przymiarka (jeden przedmiot na slot, drugie dotknięcie zdejmuje, limit),
napis atrybutu. Do tego: budowa --sucho i --publikacja, atrybut przymiarki zgodny z klientem kotów i spoza zapisu,
haczyk zapisu w pakiecie stanu gracza, wpis w tools/publikacja_bc.json.
"""
import functools
import json
import os
import re
import subprocess
import sys
import unittest

TU = os.path.dirname(os.path.abspath(__file__))
PAKIET = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(PAKIET))
sys.path.insert(0, os.path.join(REPO, "tools", "walka"))
try:
    import luau_mini as LM  # noqa: E402
except ImportError:  # pragma: no cover
    LM = None

with open(os.path.join(PAKIET, "ustawienia.json"), encoding="utf-8") as _f:
    U = json.load(_f)


def czytaj(*sciezka):
    with open(os.path.join(*sciezka), encoding="utf-8-sig") as f:
        return f.read().replace("\r\n", "\n")


def logika():
    it = LM.Interpreter()
    tabela = it.globalne.z["table"]

    def sortuj(t, cmp=None):
        n = int(t.dlugosc())
        el = [t.get(float(i)) for i in range(1, n + 1)]
        if cmp is None:
            el.sort()
        else:
            def k(a, b):
                if LM.prawda(it.wywolaj(cmp, [a, b])[0]):
                    return -1
                if LM.prawda(it.wywolaj(cmp, [b, a])[0]):
                    return 1
                return 0
            el.sort(key=functools.cmp_to_key(k))
        for i, v in enumerate(el, 1):
            t.set(float(i), v)
    tabela.set("sort", sortuj)  # luau_mini nie ma table.sort (Roblox ma)
    L = it.wykonaj(czytaj(PAKIET, "zrodla", "LogikaPanelu.luau"), "LogikaPanelu")[0]

    def wolaj(nazwa, *argi):
        w = it.wywolaj(L.get(nazwa), [LM.do_luau(a) if isinstance(a, (dict, list)) else a for a in argi])
        return LM.z_luau(w[0], pusta_jako_lista=True) if w else None
    return wolaj


ZRODLA = {
    "bronie": [
        {"id": "mag_rozdzka_z_patyka", "a": {"Nazwa": "Różdżka z Patyka", "Klasa": "mag", "Chwyt": "rozdzka",
                                             "Ikona": "rbxassetid://1"}},
        {"id": "tarcza_skrzydlo_smoka", "a": {"Nazwa": "Skrzydło Smoka Burzy", "Klasa": "wojownik", "Chwyt": "tarcza",
                                              "Slot": "OffHand", "Rzadkosc": "unique", "Kraina": "", "Ikona": "rbxassetid://2"}},
        {"id": "unique_smok", "a": {"Nazwa": "Miecz Gromu", "Klasa": "wojownik", "Chwyt": "miecz", "Rzadkosc": "unique",
                                    "Kraina": ""}},
        {"id": "zly id!", "a": {"Nazwa": "x"}},
    ],
    "zbroje": [
        {"id": "bagno_klodoklap_klata", "a": {"NazwaPL": "Zbroja z Kory i Łusek", "Nazwa": "Bark and Scale Armor",
                                              "Slot": "Chest", "Klasa": "wojownik", "Zestaw": "bagno_klodoklap",
                                              "Rzadkosc": "epicki"}},
        {"id": "las_woj1_helm", "a": {"Nazwa": "Leaf Helm", "Slot": "Helmet", "Klasa": "wojownik", "Zestaw": "las_woj1"}},
        {"id": "pomocniczy", "a": {"Nazwa": "bez slotu"}},
        {"id": "mag_rozdzka_z_patyka", "a": {"Nazwa": "duplikat", "Slot": "Chest"}},
    ],
    "indeks": [
        {"id": "mag_rozdzka_z_patyka", "nazwa": "Rozdzka", "klasy": ["Mage"], "slot": "Weapon", "stopien": "las"},
        {"id": "las_woj1_helm", "nazwa": "Hełm Liścia", "klasy": ["Warrior"], "slot": "Helmet", "stopien": "las"},
        {"id": "uczen_kapelusz", "nazwa": "Kapelusz Ucznia", "klasy": ["Mage"], "slot": "Helmet", "stopien": "start"},
    ],
    "ikony": {"bagno_klodoklap_klata": "rbxassetid://3", "kot_rycerz_podworkowy_helm": "rbxassetid://4"},
    "wojownik": {"kot_rycerz_podworkowy_helm": {"nazwa": "Soup Pot Helmet", "nazwa_pl": "Garnek po Zupie",
                                                "slot": "Helmet", "klasa": "wojownik"}},
    "stroje": {"uczen_kapelusz": {"nazwa": "Apprentice Hat", "slot": "Helmet", "klasa": "mag", "ikona": "rbxassetid://5"},
               "las_woj1_helm": {"nazwa": "duplikat", "slot": "Helmet"},
               "zestaw_bez_slotu": {"nazwa": "x"}},
}


@unittest.skipIf(LM is None, "brak tools/walka/luau_mini.py")
class TestLogiki(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.L = staticmethod(logika())

    def test_admin(self):
        L = self.L
        self.assertTrue(L("czyAdmin", 77.0, "5,77", 0.0, False))
        self.assertTrue(L("czyAdmin", 77.0, [77.0], 0.0, False))
        self.assertTrue(L("czyAdmin", 9.0, "", 9.0, False), "właściciel miejsca")
        self.assertTrue(L("czyAdmin", 1.0, "", 0.0, True), "w Studio każdy (WszyscyWStudio)")
        self.assertFalse(L("czyAdmin", 1.0, "5,77", 9.0, False))
        self.assertFalse(L("czyAdmin", 1.0, None, 0.0, False))
        self.assertFalse(L("czyAdmin", "77", "77", 0.0, False), "UserId tylko liczbą")
        self.assertFalse(L("czyAdmin", 0.0, "", 0.0, False), "miejsce grupy bez listy: nikt (rangę sprawdza serwer)")

    def test_id_i_napis(self):
        L = self.L
        self.assertTrue(L("idOk", "unique_smok"))
        for zle in ("", "a b", "a,b", "x" * 65, "ą", 5.0, None):
            self.assertFalse(L("idOk", zle), zle)
        self.assertEqual(L("lista", "a,b,,a,zły,c_1"), ["a", "b", "c_1"])
        self.assertEqual(L("lista", None), [])
        self.assertEqual(L("napis", ["a", "b"]), "a,b")
        self.assertEqual((L("klasa", "Warrior"), L("klasa", "mag"), L("klasa", "x")), ("wojownik", "mag", ""))
        self.assertEqual((L("rzadkosc", "common"), L("rzadkosc", "Epic"), L("rzadkosc", None), L("rzadkosc", "legendary")),
                         ("zwykly", "epicki", "zwykly", "legendarny"))
        self.assertEqual((L("krainaZZestawu", "bagno_flisak"), L("krainaZZestawu", "unique_smok"), L("krainaZZestawu", None)),
                         ("bagno", "", ""))

    def test_katalog(self):
        k = self.L("katalog", ZRODLA)
        ids = [w["id"] for w in k]
        self.assertEqual(len(ids), len(set(ids)), "bez powtórzeń")
        self.assertEqual(ids, ["mag_rozdzka_z_patyka", "unique_smok", "tarcza_skrzydlo_smoka", "uczen_kapelusz",
                               "kot_rycerz_podworkowy_helm", "las_woj1_helm", "bagno_klodoklap_klata"],
                         "kolejność: slot, kraina, rzadkość, klasa, id")
        po = {w["id"]: w for w in k}
        self.assertEqual(po["mag_rozdzka_z_patyka"], {"id": "mag_rozdzka_z_patyka", "nazwa": "Różdżka z Patyka",
                                                      "klasa": "mag", "kraina": "las", "slot": "Weapon",
                                                      "rzadkosc": "zwykly", "ikona": "rbxassetid://1", "zrodlo": "bron"})
        self.assertEqual((po["tarcza_skrzydlo_smoka"]["slot"], po["tarcza_skrzydlo_smoka"]["rzadkosc"]), ("OffHand", "unique"))
        z = po["bagno_klodoklap_klata"]
        self.assertEqual((z["nazwa"], z["kraina"], z["rzadkosc"], z["ikona"], z["zrodlo"]),
                         ("Zbroja z Kory i Łusek", "bagno", "epicki", "rbxassetid://3", "zbroja"))
        self.assertEqual((po["las_woj1_helm"]["zrodlo"], po["las_woj1_helm"]["kraina"]), ("zbroja", "las"),
                         "zbroja gładka przed StrojeKota (jak u kota)")
        w = po["kot_rycerz_podworkowy_helm"]
        self.assertEqual((w["nazwa"], w["kraina"], w["zrodlo"], w["ikona"]), ("Garnek po Zupie", "las", "wojownik", "rbxassetid://4"))
        s = po["uczen_kapelusz"]
        self.assertEqual((s["kraina"], s["klasa"], s["ikona"], s["zrodlo"]), ("start", "mag", "rbxassetid://5", "stroj"))
        self.assertEqual(po["unique_smok"]["ikona"], "", "bez ikony: pusty napis (kafelek z nazwą)")
        self.assertEqual(self.L("katalog", {}), [])

    def test_filtry(self):
        k = self.L("katalog", ZRODLA)
        F = lambda **f: [w["id"] for w in self.L("filtruj", k, dict({"klasa": "", "kraina": "", "slot": "", "rzadkosc": ""}, **f))]
        self.assertEqual(len(F()), len(k))
        self.assertEqual(F(klasa="mag"), ["mag_rozdzka_z_patyka", "uczen_kapelusz"])
        self.assertEqual(F(slot="Helmet", kraina="las"), ["kot_rycerz_podworkowy_helm", "las_woj1_helm"])
        self.assertEqual(F(rzadkosc="unique"), ["unique_smok", "tarcza_skrzydlo_smoka"])
        self.assertEqual(F(kraina="inne"), ["unique_smok", "tarcza_skrzydlo_smoka"], "„inne” = bez krainy")

    def test_przymiarka(self):
        L = self.L
        k = L("katalog", ZRODLA)
        po = {w["id"]: w for w in k}
        a = L("przymierz", [], po, "unique_smok", 12.0)
        self.assertEqual(a, ["unique_smok"])
        a = L("przymierz", a, po, "tarcza_skrzydlo_smoka", 12.0)
        a = L("przymierz", a, po, "las_woj1_helm", 12.0)
        self.assertEqual(a, ["unique_smok", "tarcza_skrzydlo_smoka", "las_woj1_helm"])
        a = L("przymierz", a, po, "mag_rozdzka_z_patyka", 12.0)
        self.assertEqual(a, ["tarcza_skrzydlo_smoka", "las_woj1_helm", "mag_rozdzka_z_patyka"], "broń zastępuje broń")
        a = L("przymierz", a, po, "uczen_kapelusz", 12.0)
        self.assertEqual(a, ["tarcza_skrzydlo_smoka", "mag_rozdzka_z_patyka", "uczen_kapelusz"], "hełm zastępuje hełm")
        a = L("przymierz", a, po, "uczen_kapelusz", 12.0)
        self.assertEqual(a, ["tarcza_skrzydlo_smoka", "mag_rozdzka_z_patyka"], "drugie dotknięcie zdejmuje")
        self.assertEqual(L("przymierz", a, po, "nieznany", 12.0), a)
        self.assertEqual(L("przymierz", ["obcy", "unique_smok"], po, "las_woj1_helm", 12.0), ["unique_smok", "las_woj1_helm"],
                         "id spoza katalogu wypada")
        self.assertEqual(L("przymierz", ["unique_smok"], po, "las_woj1_helm", 1.0), ["unique_smok"], "limit")


class TestPakietu(unittest.TestCase):
    def test_atrybut_przymiarki_u_kota_i_poza_zapisem(self):
        a = U["atrybut_przymiarki"]
        kot = czytaj(REPO, "src", "client", "KotRasySwiatClient.client.luau")
        self.assertIn('GetAttribute("%s")' % a, kot, "klient kotów czyta przymiarkę")
        dane = czytaj(REPO, "swiat", "stan_gracza", "zrodla", "DaneStanu.luau")
        m = re.search(r"atrybuty_prefiksy = \{([^}]*)\}", dane)
        przedrostki = re.findall(r'"([^"]+)"', m.group(1))
        self.assertTrue(przedrostki)
        self.assertFalse(any(a.startswith(p) for p in przedrostki), "przymiarka nie może trafić do zapisu")

    def test_haczyk_zapisu_w_stanie_gracza(self):
        zb = czytaj(REPO, "swiat", "stan_gracza", "zbuduj.py")
        self.assertIn('("BindableFunction", "Sygnaly/ZapisAdmina")', zb)
        serwer = czytaj(PAKIET, "zrodla", "SerwerPanelu.server.luau")
        for p in ('"kopie"', "zapisAdmina(akcja, gracz)"):
            self.assertIn(p, serwer)
        stan = czytaj(REPO, "swiat", "stan_gracza", "zrodla", "SerwerStanu.server.luau")
        for p in ('"nowa_gra"', '"przywroc"', '"kopie"', 'WaitForChild("ZapisAdmina")'):  # od wersji z WaitForChild
            self.assertIn(p, stan)

    def test_skrot_testera(self):
        """23.12.2026: liczby skrótu w ustawieniach, kopia zapisu przed zmianą, sprzęt z kuźni, akcja tylko dla admina."""
        t = U["tester_gor"]
        with open(os.path.join(REPO, "swiat", "gory_pas_gra", "generuj_dane.py"), encoding="utf-8") as f:
            od = int(re.search(r'"br1": \[(\d+)', f.read()).group(1))
        self.assertEqual(t["poziom"], od, "poziom testera = wejście w Góry")
        self.assertIn("PokonalStraznikaPustyni", t["straznicy"])
        self.assertNotIn("PokonalStraznikaGor", t["straznicy"])
        serwer = czytaj(PAKIET, "zrodla", "SerwerPanelu.server.luau")
        self.assertRegex(serwer, r"local ZAPISOWE = \{[^}]*tester_gor = true")
        stan = czytaj(REPO, "swiat", "stan_gracza", "zrodla", "SerwerStanu.server.luau")
        i = stan.index("local function tester(")
        cialo = stan[i:stan.index("local function zapisAdmina(")]
        self.assertLess(cialo.index("zapis.odloz("), cialo.index("SetAttribute(A.poziom"), "najpierw kopia, potem zmiana")

    def test_serwer_decyduje(self):
        serwer = czytaj(PAKIET, "zrodla", "SerwerPanelu.server.luau")
        i = serwer.index("zdalne.OnServerInvoke")
        cialo = serwer[i:]
        self.assertLess(cialo.index("jestAdminem(gracz)"), cialo.index("pcall(obsluz"), "uprawnienia przed akcją")
        self.assertLess(cialo.index("LIMIT"), cialo.index("jestAdminem(gracz)"), "limit przed wszystkim")
        klient = czytaj(PAKIET, "zrodla", "KlientPanelu.client.luau")
        self.assertNotIn("UserId", klient, "klient nie sprawdza uprawnień sam")
        self.assertNotIn("SetAttribute(\"%s\"" % U["atrybut_przymiarki"], klient, "przymiarkę ustawia tylko serwer")

    def test_publikacja_i_budowa(self):
        with open(os.path.join(REPO, "tools", "publikacja_bc.json"), encoding="utf-8") as f:
            pub = json.load(f)
        wpis = next(p for p in pub["pakiety"] if p["pakiet"] == "panel_admina")
        self.assertEqual(wpis["kontenery"], [U["kontener"]])
        self.assertEqual(wpis["haczyki_testowe"], ["Sygnaly/SterowanieKlienta"])
        for argi in (["--sucho"], ["--sucho", "--publikacja"]):
            r = subprocess.run([sys.executable, "-B", os.path.join(PAKIET, "zbuduj.py")] + argi, capture_output=True,
                               text=True, encoding="utf-8", timeout=300)
            self.assertEqual(r.returncode, 0, r.stdout[-2000:] + r.stderr[-2000:])
            self.assertIn("sucho: OK", r.stdout)
            if "--publikacja" in argi:
                self.assertIn("[wydanie] panel_admina", r.stdout)
                self.assertIn("— OK", r.stdout)

    def test_kod_studio_parsuje_sie(self):
        if LM is None:
            self.skipTest("brak luau_mini")
        sys.path.insert(0, PAKIET)
        import zbuduj as ZB  # noqa: E402
        for nazwa, kod in ZB.wszystkie_kody().items():
            LM.Parser(kod, nazwa, LM.Interpreter()).program()
        # admini tylko jako liczby (UserId), bez nazw kont i adresów e-mail
        self.assertTrue(all(isinstance(x, int) for x in U["admini"]), "admini = same UserId")
        self.assertNotIn("@", json.dumps(U), "bez adresów e-mail w ustawieniach")


if __name__ == "__main__":
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    unittest.main()
