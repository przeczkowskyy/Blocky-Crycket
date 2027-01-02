# -*- coding: utf-8 -*-
"""Testy offline pakietu swiat/brama_klodka (bez Studio):  python -B swiat/brama_klodka/testy/test_brama.py

1. dane: generator deterministyczny i aktualny; czasy scenki rosnące i spójne;
2. logika w Pythonie: stary profil = zamknięta i bez klucza; klucz; otwarcie; zapis i odczyt z profilu (z atrapą
   Sygnaly/DanePakietu o regułach stanu gracza: tylko liczby, napisy, logiczne i tabele z nich);
3. LogikaBramy.luau w luau_mini (tools/walka/luau_mini.py, gdy jest): przypadki wzorcowe zgodne z lustrem, zepsuty
   przypadek wykryty;
4. źródła Luau: parsują się, strażnik Studio, bez zakazanych wywołań, bez położeń w kodzie, napisy po angielsku,
   grafika dymka ta sama co w JajkoKoroweClient;
5. model bramy w czesci.json: skrzydła jako osobne modele z częścią „Wrota” (kolizja), filary z kolizją, punkt E bez zmian.
"""
import copy
import importlib.util
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
PAKIET = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(PAKIET))
for _s in (REPO, os.path.join(REPO, "tools", "walka")):
    if _s not in sys.path:
        sys.path.insert(0, _s)
sys.path.insert(0, PAKIET)
import dane as DANE  # noqa: E402
import logika_bramy as LB  # noqa: E402

try:
    import luau_mini as LM  # noqa: E402
except Exception:  # plik innego agenta, nieśledzony w git — gdy go nie ma, testy Luau są pomijane
    LM = None

ZR = os.path.join(PAKIET, "zrodla")
D = DANE.dane_z_przypadkami()


def czytaj(*czesci):
    with open(os.path.join(*czesci), encoding="utf-8-sig") as f:
        return f.read().replace("\r\n", "\n")


def bez_komentarzy(t):
    t = re.sub(r"--\[=*\[.*?\]=*\]", "", t, flags=re.S)
    return re.sub(r"--[^\n]*", "", t)


# ====================================================================================== 1. dane
class TestDanych(unittest.TestCase):
    def test_1a_generator_deterministyczny_i_aktualny(self):
        skrypt = os.path.join(PAKIET, "dane.py")
        tresci = []
        with tempfile.TemporaryDirectory() as tmp:
            for nr in (1, 2):
                folder = os.path.join(tmp, str(nr))
                r = subprocess.run([sys.executable, "-B", skrypt, "--wyjscie", folder], capture_output=True)
                self.assertEqual(r.returncode, 0, r.stdout.decode("utf-8", "replace"))
                with open(os.path.join(folder, DANE.PLIK_LUAU), "rb") as f:
                    tresci.append(f.read())
        self.assertEqual(tresci[0], tresci[1])
        self.assertFalse(tresci[0].startswith(b"\xef\xbb\xbf"))
        self.assertNotIn(b"\r", tresci[0])
        r = subprocess.run([sys.executable, "-B", skrypt, "--sprawdz"], capture_output=True)
        self.assertEqual(r.returncode, 0, r.stdout.decode("utf-8", "replace"))

    def test_1b_czasy_scenki_w_kolejnosci(self):
        S = D["scena"]
        for k in ("dojazd", "dymek", "klucz_lot", "klucz_wsunieciu", "klucz_obrot", "lancuchy", "wrota", "najazd", "powrot"):
            self.assertLess(S[k][0], S[k][1], k)
        self.assertLessEqual(S["dojazd"][1], S["dymek"][0] + 0.01)         # dymek, gdy kamera już stoi przy bramie
        self.assertLess(S["dymek"][0], S["klucz_lot"][0])                  # najpierw dymek, potem klucz (kolejność z zadania)
        self.assertLessEqual(S["klucz_lot"][1], S["klucz_wsunieciu"][0])
        self.assertLessEqual(S["klucz_wsunieciu"][1], S["klucz_obrot"][0])
        self.assertLessEqual(S["klucz_obrot"][1], S["pekniecie"])          # kłódka pęka po przekręceniu klucza
        self.assertLessEqual(S["pekniecie"], S["lancuchy"][0])             # łańcuchy po pęknięciu kłódki
        self.assertLessEqual(S["lancuchy"][0], S["wrota"][0])              # wrota po łańcuchach
        self.assertLessEqual(S["wrota"][1], S["trzymanie_do"] + 0.01)
        self.assertEqual(S["powrot"][0], S["trzymanie_do"])                # powrót kamery po otwarciu wrót
        self.assertLess(S["powrot"][1], S["koniec"])
        self.assertLess(S["koniec"], 15.0)                                 # scenka krótka (nie trzyma gracza długo)
        self.assertGreater(S["kat_otwarcia"], 60.0)
        self.assertLess(S["kat_otwarcia"], 100.0)

    def test_1c_napisy_po_angielsku(self):
        for k, v in D["teksty"].items():
            self.assertRegex(v, r"^[A-Za-z0-9 !?.,'-]+$", k)
        self.assertEqual(D["teksty"]["dymek"], "OPEN!")

    def test_1d_dymek_ta_sama_grafika_co_przy_wykluciu(self):
        zrodlo = czytaj(REPO, "src", "client", "JajkoKoroweClient.client.luau")
        m = re.search(r'local DYMEK = "(rbxassetid://\d+)"', zrodlo)
        self.assertIsNotNone(m, "brak stałej DYMEK w JajkoKoroweClient")
        self.assertEqual(D["dymek"]["obraz"], m.group(1))


# ====================================================================================== 2. logika w Pythonie
class AtrapaProfilu:
    """Jak Sygnaly/DanePakietu: czytaj → kopia albo None, zapisz → kopia po sprawdzeniu reguł (tylko dane do zapisu)."""

    def __init__(self):
        self.pakiety = {}

    def czytaj(self, pakiet):
        return copy.deepcopy(self.pakiety.get(pakiet))

    def zapisz(self, pakiet, tabela):
        try:
            self.pakiety[pakiet] = zapisywalne(tabela)
        except ValueError as e:
            return {"ok": False, "powod": str(e)}
        return {"ok": True}


def zapisywalne(x, glebokosc=0):
    if isinstance(x, bool):
        return x
    if isinstance(x, (int, float)):
        if isinstance(x, float) and (math.isnan(x) or math.isinf(x)):
            raise ValueError("zla_liczba")
        return x
    if isinstance(x, str):
        return x
    if isinstance(x, dict):
        if glebokosc >= 8:
            raise ValueError("za_gleboko")
        return {k: zapisywalne(v, glebokosc + 1) for k, v in x.items()}
    raise ValueError("zly_typ")


class TestLogiki(unittest.TestCase):
    def test_2a_stary_profil_to_brama_zamknieta_i_klucz_jeszcze_nie_dany(self):
        self.assertEqual(LB.z_profilu(None), {"klucz": False, "otwarta": False})
        self.assertEqual(LB.z_profilu({}), {"klucz": False, "otwarta": False})
        self.assertEqual(LB.z_profilu("otwarta"), {"klucz": False, "otwarta": False})

    def test_2b_obieg_klucz_otwarcie_zapis(self):
        sklep = AtrapaProfilu()
        st = LB.z_profilu(sklep.czytaj(D["pakiet"]))                        # nowy gracz
        ctx = {"wczytany": True, "odleglosc": 12.0, "s_od_ostatniej": None}
        dac, powod = LB.klucz_od_krola(D, st, ctx)
        self.assertTrue(dac)
        st = LB.po_kluczu(st)
        self.assertTrue(sklep.zapisz(D["pakiet"], LB.do_profilu(D, st))["ok"])
        # drugi raz klucza nie dostanie
        self.assertEqual(LB.klucz_od_krola(D, st, ctx), (False, "juz_ma"))
        # wyjście i ponowne wejście: stan z profilu
        st = LB.z_profilu(sklep.czytaj(D["pakiet"]))
        self.assertEqual(st, {"klucz": True, "otwarta": False})
        ok, powod = LB.otworz(D, st, {"odleglosc": 6.0, "s_od_ostatniej": None})
        self.assertTrue(ok, powod)
        st = LB.po_otwarciu(st)
        self.assertTrue(sklep.zapisz(D["pakiet"], LB.do_profilu(D, st))["ok"])
        st = LB.z_profilu(sklep.czytaj(D["pakiet"]))                        # ponowne wejście
        self.assertEqual(st, {"klucz": True, "otwarta": True})
        self.assertEqual(LB.otworz(D, st, {"odleglosc": 6.0, "s_od_ostatniej": None}), (False, "juz_otwarta"))
        self.assertEqual(LB.klucz_od_krola(D, st, ctx), (False, "juz_ma"))

    def test_2c_wpis_przechodzi_regule_zapisu_stanu_gracza(self):
        # ten sam wpis sprawdzany regułami z swiat/stan_gracza (czyste_dane_pakietu), gdy da się je wczytać
        for _s in (os.path.join(REPO, "swiat", "test_walki_roblox"), os.path.join(REPO, "tools", "walka"), os.path.join(REPO, "tools")):
            if _s not in sys.path:
                sys.path.insert(0, _s)
        sg = os.path.join(REPO, "swiat", "stan_gracza")
        sys.path.insert(0, sg)
        try:
            spec = importlib.util.spec_from_file_location("sg_logika_brama", os.path.join(sg, "logika_stanu.py"))
            LS = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(LS)
            spec2 = importlib.util.spec_from_file_location("sg_dane_brama", os.path.join(sg, "dane.py"))
            DS = importlib.util.module_from_spec(spec2)
            spec2.loader.exec_module(DS)
            Ds = DS.aktualny()[1]
        except Exception as e:  # noqa: BLE001
            self.skipTest("nie da się wczytać pakietu stanu gracza: %s" % e)
        finally:
            sys.path.remove(sg)
        for st in ({"klucz": False, "otwarta": False}, {"klucz": True, "otwarta": False}, {"klucz": True, "otwarta": True}):
            wpis = LB.do_profilu(D, st)
            kopia, powod = LS.czyste_dane_pakietu(Ds, wpis)
            self.assertEqual(powod, "ok")
            self.assertEqual(kopia, wpis)
        self.assertRegex(D["pakiet"], r"^[a-z_]+$")

    def test_2d_odmowy_otwarcia(self):
        z = D["otwarcie"]["zasieg"]
        self.assertEqual(LB.otworz(D, LB.nowy_stan(), {"odleglosc": 3.0, "s_od_ostatniej": None}), (False, "brak_klucza"))
        kl = {"klucz": True, "otwarta": False}
        self.assertEqual(LB.otworz(D, kl, {"odleglosc": z + 5, "s_od_ostatniej": None}), (False, "za_daleko"))
        self.assertEqual(LB.otworz(D, kl, {"odleglosc": None, "s_od_ostatniej": None}), (False, "za_daleko"))
        self.assertEqual(LB.otworz(D, kl, {"odleglosc": 3.0, "s_od_ostatniej": 0.5}), (False, "zbyt_szybko"))
        self.assertGreater(z, D["otwarcie"]["zasieg_prompta"])              # serwer ma zapas ponad zasięg podpowiedzi

    def test_2e_klucz_od_krola_w_zasiegu_krola(self):
        """Klucz daje król (29.11): serwer musi przyjąć prośbę z każdego miejsca, z którego rusza scenka króla."""
        K, KR = D["klucz"], D["krol"]
        x, _, z = KR["miejsce"]
        najdalej = math.hypot(x, z) + KR["zasieg_startu"] + 2.0               # gracz po drugiej stronie króla + krok
        self.assertLessEqual(najdalej, K["zasieg"])
        self.assertEqual(LB.klucz_od_krola(D, LB.nowy_stan(), {"wczytany": True, "odleglosc": najdalej,
                                                               "s_od_ostatniej": None}), (True, "od_krola"))
        self.assertGreater(K["odstep_s"], 0.5)
        self.assertEqual(D["tryb_proby"]["atrybut"], "ScenkaZawsze")


# ====================================================================================== 3. Luau w luau_mini
@unittest.skipIf(LM is None, "brak tools/walka/luau_mini.py (interpreter nie jest w git) — Luau nie wykonany")
class TestLuau(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.it = LM.Interpreter()
        cls.L = cls.it.wykonaj(czytaj(ZR, "LogikaBramy.luau"), "LogikaBramy.luau")[0]

    def wolaj(self, nazwa, *argi):
        def konw(a):
            if isinstance(a, (dict, list)):
                return LM.do_luau(a)
            if isinstance(a, (int, float)) and not isinstance(a, bool):
                return float(a)
            return a
        return self.it.wywolaj(self.L.get(nazwa), [konw(a) for a in argi])

    def test_3a_przypadki_wzorcowe(self):
        ok, n, bledy = self.wolaj("sprawdzPrzypadki", D)
        self.assertTrue(ok, str(bledy))
        self.assertEqual(int(n), len(D["przypadki"]))
        self.assertGreaterEqual(len(D["przypadki"]), 30)

    def test_3b_zepsuty_przypadek_wykryty(self):
        Dz = copy.deepcopy(D)
        for p in Dz["przypadki"]:
            if p["f"] == "otworz":
                p["wynik"]["powod"] = "cos_innego"
                break
        ok, _, bledy = self.wolaj("sprawdzPrzypadki", Dz)
        self.assertFalse(ok)

    def test_3c_zProfilu_w_luau_jak_w_pythonie(self):
        for wpis in (None, {}, {"klucz": True}, {"otwarta": True}, {"klucz": 1, "otwarta": "tak"}, 5, "x"):
            w = self.wolaj("zProfilu", wpis)
            sam = LM.z_luau(w[0] if isinstance(w, list) else w)
            self.assertEqual(sam, LB.z_profilu(wpis), repr(wpis))


# ====================================================================================== 4. źródła Luau
class TestZrodel(unittest.TestCase):
    PLIKI = ("DaneBramy.luau", "LogikaBramy.luau", "ScenkaBramy.luau", "SerwerBramy.server.luau", "KlientBramy.client.luau",
             "KrolBramy.luau", "RigKrola.luau", "KotScenki.luau")

    def test_4a_pliki_parsuja_sie(self):
        if LM is None:
            self.skipTest("brak luau_mini")
        for plik in self.PLIKI:
            LM.Parser(czytaj(ZR, plik), plik, LM.Interpreter()).program()

    def test_4b_straznik_studio_i_brak_zakazanych_wywolan(self):
        for plik in ("SerwerBramy.server.luau", "KlientBramy.client.luau"):
            t = czytaj(ZR, plik)
            kod = bez_komentarzy(t)
            self.assertTrue(kod.lstrip().startswith('if not game:GetService("RunService"):IsStudio() then'), plik)
            self.assertIn("script.Parent:Destroy()", kod)
        for plik in self.PLIKI:
            kod = bez_komentarzy(czytaj(ZR, plik))
            for zakazane in ("loadstring", "getfenv", "setfenv", "InvokeClient", "Lighting", "PathfindingService", "DataStoreService"):
                self.assertNotIn(zakazane, kod, "%s: %s" % (plik, zakazane))
            self.assertNotRegex(kod, r"(?<![\w.:])(wait|spawn|delay)\(", plik)

    def test_4c_bez_polozen_w_kodzie(self):
        for plik in ("SerwerBramy.server.luau", "ScenkaBramy.luau", "LogikaBramy.luau"):
            kod = bez_komentarzy(czytaj(ZR, plik))
            kod = re.sub(r'"[^"\n]*"', '""', kod)
            for m in re.finditer(r"(?<![\w.])(\d+\.?\d*)(?![\w.])", kod):
                self.assertLess(float(m.group(1)), 1000.0, "%s: liczba %s (położenia są w modelu bramy, nie w kodzie)" % (plik, m.group(1)))

    def test_4d_serwer_nie_rusza_cudzych_instancji(self):
        kod = bez_komentarzy(czytaj(ZR, "SerwerBramy.server.luau"))
        self.assertEqual(re.findall(r"([\w.]+):Destroy\(\)", kod), ["script.Parent"])
        for m in re.finditer(r"(\w+):SetAttribute\(", kod):
            self.assertIn(m.group(1), ("kontener", "gracz"), m.group(0))
        self.assertNotIn(":Clone()", kod)
        self.assertIn("OnServerEvent", kod)
        # serwer pilnuje: klucz, odległość, odstęp (decyzja w LogikaBramy.otworz)
        self.assertIn("L.otworz(D, wpis.st", kod)
        self.assertIn("odleglosc", kod)

    def test_4e_klient_teleport_tylko_lokalnie_i_tylko_wlasciwosc_enabled(self):
        kod = bez_komentarzy(czytaj(ZR, "KlientBramy.client.luau"))
        a = kod.index("local function promptTeleportu")
        b = kod.index("local function ikonaKlucza")
        fragment = kod[a:b]
        self.assertEqual(set(re.findall(r"pp\.(\w+)\s*=[^=]", fragment)), {"Enabled"})
        self.assertNotIn("FireServer", fragment)           # nic nie idzie do serwera z tej części
        self.assertNotIn(":Destroy()", fragment)
        # Karol 2.01.2027 (uwagi graczy): po otwarciu bramy podpowiedź teleportu nie wraca — jedyne przywrócenie to gałąź
        # „brama zamknięta, gracz bez klucza” w odswiez()
        reszta = kod[b:]
        self.assertEqual(reszta.count("przywrocTeleport()"), 1)
        self.assertRegex(reszta, r"usunPrompt\(\)\s+przywrocTeleport\(\)")
        self.assertRegex(reszta, r"S\.ustawOtwarta\(b, true\)\s+wylaczTeleport\(\)")

    def test_4f_scenka_ma_wszystkie_kroki_z_zadania(self):
        kod = bez_komentarzy(czytaj(ZR, "ScenkaBramy.luau"))
        for kawalek in ("CameraType = Enum.CameraType.Scriptable", "zrobDymek", "zrobKlucz", "pekniecie", "Ogniwo", "ustawKat",
                        "stare.cf", "Lerp"):
            self.assertIn(kawalek, kod, kawalek)
        k = bez_komentarzy(czytaj(ZR, "KlientBramy.client.luau"))
        for kawalek in ("HoldDuration", "InputHoldBegin", "FireServer(\"otworz\")", "IkonaKlucza", "ustawOtwarta"):
            self.assertIn(kawalek, k, kawalek)


# ====================================================================================== 5. model bramy
class TestModelu(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(REPO, "swiat", "miasteczko_bazar", "czesci.json"), encoding="utf-8") as f:
            cls.C = json.load(f)
        with open(os.path.join(REPO, "swiat", "miasteczko_bazar", "znaczniki.json"), encoding="utf-8") as f:
            cls.Z = json.load(f)

    def czesci(self, grupa):
        g = "Workspace/MiasteczkoBazar/" + grupa
        return [c for c in self.C["czesci"] if self.C["grupy"][c[1]] == g]

    def kolizja(self, c):
        return not (int(c[15]) & 1) if len(c) > 15 else True

    def test_5a_skrzydla_to_osobne_modele_z_czescia_wrota(self):
        for nazwa in ("WrotaLewe", "WrotaPrawa"):
            cz = self.czesci("BramaLesna/" + nazwa)
            self.assertGreaterEqual(len(cz), 5, nazwa)
            glowne = [c for c in cz if c[14] == "Wrota"]
            self.assertEqual(len(glowne), 1, nazwa)
            self.assertTrue(self.kolizja(glowne[0]), "główne skrzydło ma mieć kolizję")
            self.assertEqual(sum(1 for c in cz if self.kolizja(c)), 1, "tylko część „Wrota” z kolizją")
            self.assertGreater(glowne[0][8], 6.0)                            # szerokość skrzydła wzdłuż X części
        # pierwsza część bramy leży w grupie głównej (inaczej Studio zrobiłoby z niej Folder)
        pierwsza = next(c for c in self.C["czesci"] if "BramaLesna" in self.C["grupy"][c[1]])
        self.assertEqual(self.C["grupy"][pierwsza[1]], "Workspace/MiasteczkoBazar/BramaLesna")

    def test_5b_filary_i_belka_z_kolizja_i_dach(self):
        glowne = self.czesci("BramaLesna")
        filary = [c for c in glowne if c[14] == "Cokół kamienny filar"]
        self.assertEqual(len(filary), 2)
        self.assertTrue(all(self.kolizja(c) for c in filary))
        self.assertTrue(any(c[14] == "Szachulec belka" for c in glowne))
        self.assertTrue(any(c[14].startswith("Dach połać") for c in glowne))
        self.assertTrue(any(c[11] == "2E2022" or c[14] == "Kontur tusz" for c in glowne))   # kontur z geometrii

    def test_5c_punkt_e_teleportu_bez_zmian(self):
        z = [x for x in self.Z.values() if isinstance(x, dict) and x.get("id") == "brama_lesna"]
        if not z:  # znaczniki mogą być listą
            z = [x for l in self.Z.values() if isinstance(l, list) for x in l if isinstance(x, dict) and x.get("id") == "brama_lesna"]
        self.assertTrue(z)
        self.assertEqual(z[0]["typ"], "las")
        self.assertEqual([round(v, 1) for v in z[0]["podpowiedz"]], [1057.3, 4.9, -700.0])
        self.assertEqual([round(v, 1) for v in z[0]["swiat"]], [1052.5, 0.5, -700.0])


# ====================================================================================== 6. przejście pieszo do Lasu
class TestPrzejscia(unittest.TestCase):
    """Przejście pieszo z miasteczka do Lasu (D-170, 29.11.2026) na plikach części obu map, które stoją w grze
    (miasteczko + krótki las): korytarz wolny, boki szczelne, podłoga ciągła, zamknięte wrota zamykają otwarcie."""
    OS_Z, X_WROT, X_POLANY = -700.0, 1058.5, 1114.0

    @classmethod
    def setUpClass(cls):
        from swiat.las_pas.zasady import aabb
        cls.bryly = []                                    # (nazwa, grupa, lo, hi, kolizja) w okolicy bramy
        for sciezka in (("miasteczko_bazar", "czesci.json"), ("las_pas", "krotki", "czesci.json")):
            with open(os.path.join(REPO, "swiat", *sciezka), encoding="utf-8") as f:
                d = json.load(f)
            for c in d["czesci"]:
                lo, hi = aabb(c)
                if hi[0] < 1040 or lo[0] > 1130 or hi[2] < -760 or lo[2] > -640:
                    continue
                kol = not (int(c[15]) & 1) if len(c) > 15 else True
                cls.bryly.append((c[14], d["grupy"][c[1]], lo, hi, kol))

    def pelne_w(self, x, y, z):
        return [b for b in self.bryly if b[4] and all(b[2][i] - 1e-6 <= p <= b[3][i] + 1e-6 for i, p in enumerate((x, y, z)))]

    def test_6a_ta_sama_szerokosc_w_obu_generatorach(self):
        from swiat.las_pas import kulisy
        from swiat.miasteczko_bazar import generuj as miasto
        from swiat.miasteczko_bazar.budynki import brama_lesna
        self.assertEqual(kulisy.PRZEJSCIE_POL, miasto.PRZEJSCIE_POL)
        self.assertLess(kulisy.PRZEJSCIE_POL, brama_lesna.X_ZAWIASU)       # korytarz w świetle bramy

    def test_6b_korytarz_wolny_od_wrot_do_polany(self):
        p = 6.5 - 0.3
        for nazwa, grupa, lo, hi, kol in self.bryly:
            if not kol or hi[1] <= 0.65:                                    # podłogi: grunt, bruk, próg, ścieżka
                continue
            if lo[0] < self.X_POLANY and hi[0] > self.X_WROT + 1.0 and lo[2] < self.OS_Z + p and hi[2] > self.OS_Z - p \
                    and lo[1] < 7.0:
                self.fail("w korytarzu stoi „%s” (%s) x %.1f…%.1f, z %.1f…%.1f" % (nazwa, grupa, lo[0], hi[0], lo[2], hi[2]))

    def test_6c_boki_korytarza_szczelne(self):
        for zn in (-1, 1):
            for i in range(66):                                             # od ściany miasteczka do ściany u −5
                x = 1062.6 + 0.5 * i
                for y in (1.0, 4.0, 9.0):
                    self.assertTrue(self.pelne_w(x, y, self.OS_Z + zn * 7.5), "szpara w boku korytarza x %.1f, strona %+d" % (x, zn))
            for i in range(56):                                             # ściana u −5 od korytarza do ściany boku pasa
                v = 6.6 + 0.5 * i
                self.assertTrue(self.pelne_w(1095.0, 4.0, self.OS_Z + zn * v), "szpara w ścianie u −5 przy |v| %.1f" % v)

    def test_6d_podloga_ciagla(self):
        for i in range(111):
            x = 1059.0 + 0.5 * i
            podl = [b for b in self.bryly if b[4] and b[2][0] <= x <= b[3][0] and b[2][2] <= self.OS_Z <= b[3][2]
                    and -0.3 <= b[3][1] <= 0.65]
            self.assertTrue(podl, "brak podłogi z kolizją na osi przy x %.1f" % x)

    def test_6e_zamkniete_wrota_zamykaja_otwarcie(self):
        for y in (1.5, 4.0, 8.0, 12.0):
            pokryte = sorted((b[2][2], b[3][2]) for b in self.bryly if b[4] and b[2][0] <= self.X_WROT <= b[3][0]
                             and b[2][1] <= y <= b[3][1] and "BramaLesna" in b[1])
            z, dziury = -708.0, []
            for a, b_ in pokryte:
                if a > z:
                    dziury.append((z, a))
                z = max(z, b_)
            if z < -692.0:
                dziury.append((z, -692.0))
            self.assertFalse([d for d in dziury if d[1] - d[0] >= 1.0], "szpara w zamkniętej bramie na wys. %.1f: %s" % (y, dziury))


if __name__ == "__main__":
    unittest.main(verbosity=1)
