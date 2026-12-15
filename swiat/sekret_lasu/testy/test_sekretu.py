# -*- coding: utf-8 -*-
"""Testy sekretu Lasu bez Studio (swiat/sekret_lasu). Uruchom:

    python -B swiat/sekret_lasu/testy/test_sekretu.py

1. dane: DaneSekretu.luau aktualny; przedmiot istnieje, nie lepszy niż Rare, bez premii, z wgraną ikoną;
2. kamyk: za głazem Kamienia Powrotu (od strony przeciwnej niż ścieżka), poza zasięgiem „???” z przodu kamienia,
   nie wchodzi w części mapy; punkt powrotu widzi „???”, a nie podpowiedź Kamienia Powrotu;
3. polanka: poza mgłą i ratunkiem trzech pasów, przybycie, skrzynia i kamień polanki na trawie, przybycie wolne;
4. flaga: przedrostek „Sekret” w zapisie stanu gracza (dane.py i wygenerowany DaneStanu.luau);
5. Luau: kontrola statyczna i parser luau_mini; LogikaSekretu wykonana w luau_mini (decyzje, ratunek);
6. skrzynia raz na gracza: przebieg serwera (flaga przed darem, zdjęta po odmowie, druga prośba „juz”), kolejność
   w źródle SerwerSekretu; 7. wydanie (bez haczyka prób) i kod budowy części parsuje się.
"""
import json
import math
import os
import re
import sys
import unittest

TU = os.path.dirname(os.path.abspath(__file__))
PAK = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(PAK))
sys.dont_write_bytecode = True
sys.path.insert(0, PAK)
import dane as DANE  # noqa: E402
import zbuduj as ZB  # noqa: E402

SLP = ZB.SLP
LM = SLP.luau_mini()
ZR = os.path.join(PAK, "zrodla")
D = DANE.dane()


def czytaj(*sciezka):
    with open(os.path.join(*sciezka), encoding="utf-8-sig") as f:
        return f.read().replace("\r\n", "\n")


def odl(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def prostokaty(plik):
    """{nazwa: (x1, x2, z1, z2, pas)} dla `ratunek` i `mgla` z wygenerowanego modułu pasa."""
    t = czytaj(REPO, plik)
    w = {}
    for nazwa in ("ratunek", "mgla"):
        i = t.index("\t%s = {" % nazwa)
        kawalek = t[i:i + 400]
        liczby = {k: float(v) for k, v in re.findall(r"\b(x1|x2|z1|z2|pas)\s*=\s*(-?[\d.]+)", kawalek)}
        w[nazwa] = (liczby["x1"], liczby["x2"], liczby["z1"], liczby["z2"], liczby.get("pas", 0.0))
    return w


def luau_modul(plik, it=None):
    it = it or LM.Interpreter()
    rs = LM.Tabela()
    rs.set("IsStudio", lambda _self: True)
    game = LM.Tabela()
    game.set("GetService", lambda _self, _n: rs)
    it.globalne.z["game"] = game
    return it, it.wykonaj(czytaj(ZR, plik), plik)[0]


def do_luau(a):
    if isinstance(a, (dict, list)):
        return LM.do_luau(a)
    if isinstance(a, (int, float)) and not isinstance(a, bool):
        return float(a)
    return a


class TestDanych(unittest.TestCase):
    def test_1a_aktualne(self):
        ok, _ = DANE.aktualny()
        self.assertTrue(ok, "uruchom python -B swiat/sekret_lasu/dane.py")

    def test_1b_przedmiot(self):
        U = json.loads(czytaj(REPO, "swiat", "bizuteria", "ustawienia.json"))
        p = next(x for x in U["przedmioty"] if x["id"] == D["przedmiot"]["id"])
        R = U["rzadkosci"]["kolejnosc"]
        self.assertLessEqual(R.index(p["rzadkosc"]), R.index("rare"), "sekret nie silniejszy od łupu Strażnika")
        self.assertNotIn("premia", p)
        # Strażnik Lasu daje darmową sakwę — z niej wypada też ta rzadkość (sekret nie jest jedynym źródłem lepszej)
        self.assertGreater(U["rzadkosci"]["szanse"][p["rzadkosc"]], 0)
        self.assertEqual(U["straznicy"]["gatunki"]["straznik_lasu"], "las")
        self.assertIn(D["przedmiot"]["kraina"], U["krainy"])
        ikony = czytaj(REPO, "src", "shared", "IkonyBizuterii.luau")
        self.assertRegex(ikony, r"\b%s = \"rbxassetid://\d+\"" % D["przedmiot"]["id"], "ikona sztuki już wgrana")

    def test_1c_teksty_ascii_i_nazwy(self):
        for k, v in D["teksty"].items():
            self.assertTrue(all(ord(c) < 128 for c in v), "tekst dla gracza po angielsku bez znaków spoza ASCII: " + k)
        nazwy = {D["kamyk"]["podpowiedz"], D["skrzynia"]["podpowiedz"], D["kamienPolanki"]["podpowiedz"]}
        self.assertEqual(len(nazwy), 3)


class TestKamyka(unittest.TestCase):
    def setUp(self):
        self.P = DANE.punkty()
        (gx, gy, gz), (sx, sy, sz) = DANE.glaz_powrotu()
        self.g, self.s = (gx, gy, gz), (sx, sy, sz)

    def test_2a_za_glazem(self):
        kx, ky, kz = self.P["kamyk"]
        gx, gy, gz = self.g
        # ścieżka pasa biegnie po z = −700, głaz stoi na południe od niej (z < −700) — kamyk jeszcze dalej
        self.assertLess(gz, -700)
        self.assertLess(kz, gz - self.s[2] / 2 - 2, "kamyk za tylną ścianą głazu")
        self.assertLess(abs(kx - gx), self.s[0] / 2 + 1, "kamyk na wysokości głazu (zasłonięty od ścieżki)")
        # niewidzialne ściany boczne pasa na |v| = 38 (z −738) — kamyk przed nimi
        self.assertGreater(kz, -736)

    def test_2b_z_przodu_nie_widac(self):
        u = self.P["uchwytKamyka"]
        zasieg = D["kamyk"]["zasieg"]
        gx, gy, gz = self.g
        # każdy punkt przed głazem (od ścieżki) — poza zasięgiem „???”
        for dx in (-6, -3, 0, 3, 6):
            for z in (gz + self.s[2] / 2 + 1.5, gz + 5, -710, -700):
                self.assertGreater(odl((gx + dx, 3, z), u), zasieg, "„???” widać z przodu głazu (%g, %g)" % (gx + dx, z))

    def test_2c_powrot_widzi_sekret_nie_kamien_powrotu(self):
        dp = czytaj(REPO, "swiat", "las_pas_gra", "zrodla", "DanePasa.luau")
        m = re.search(r"powrot = \{ punkt = \{ (-?[\d.]+), (-?[\d.]+), (-?[\d.]+) \}, zasieg = (\d+)", dp)
        kp = (float(m.group(1)), float(m.group(2)) + 2.5, float(m.group(3)))  # jak swiat/las_pas_gra/zbuduj.py
        zasieg_kp = float(m.group(4))
        cel = D["powrot"]["punkt"]
        self.assertGreater(odl(cel, kp), zasieg_kp, "po powrocie nie wyskakuje „Return to town”")
        self.assertLess(odl(cel, D["kamyk"]["punkt"]), D["kamyk"]["zasieg"], "po powrocie widać „???”")
        # z punktu za głazem (między głazem a kamykiem) „???” jest bliżej niż Kamień Powrotu (jedna podpowiedź na E)
        za = (self.g[0], 3, (self.g[2] - self.s[2] / 2 + self.P["kamyk"][2]) / 2)
        self.assertLess(odl(za, D["kamyk"]["punkt"]), odl(za, kp))

    def test_2d_bez_kolizji_z_mapa(self):
        m = json.loads(czytaj(DANE.MAPA))
        grupy = m["grupy"]
        pomin = ("Teren/Grunt", "Teren/Plamy", "Detale", "Sciezka", "Niewidzialne", "Teren/Tropy", "Polanki")
        kolizje = []
        for c in DANE.czesci_kamyka():
            if not c["kol"]:
                continue
            r1 = 0.5 * math.sqrt(sum(v * v for v in c["s"]))
            for x in m["czesci"]:
                g = grupy[x[1]]
                if any(p in g for p in pomin) or max(x[8:11]) > 12:
                    continue
                r2 = 0.5 * max(x[8:11])  # kulisy to głównie kule (krzaki, korony); bloki mapy przy kamyku — małe
                if odl(c["p"], x[2:5]) < r1 + r2 - 0.2:
                    kolizje.append("%s ↔ %s/%s" % (c["n"], g, x[14]))
        self.assertEqual(kolizje, [])


class TestPolanki(unittest.TestCase):
    def test_3a_poza_pasami(self):
        x, y, z = DANE.SRODEK
        r = DANE.PROMIEN
        for plik in ("swiat/las_pas_gra/zrodla/DanePasa.luau", "swiat/bagno_pas_gra/zrodla/DaneBagna.luau",
                     "swiat/dzungla_pas_gra/zrodla/DaneDzungli.luau"):
            for nazwa, (x1, x2, z1, z2, pas) in prostokaty(plik).items():
                margines = r + pas + 10
                poza = x < x1 - margines or x > x2 + margines or z < z1 - margines or z > z2 + margines
                self.assertTrue(poza, "polanka w prostokącie %s z %s" % (nazwa, plik))
        self.assertGreater(y, 200, "polanka wysoko w chmurach")

    def test_3b_punkty_na_trawie(self):
        x0, y0, z0 = DANE.SRODEK
        for nazwa, p in (("przybycie", D["cel"]["punkt"]), ("skrzynia", D["skrzynia"]["punkt"]),
                         ("kamień polanki", D["kamienPolanki"]["punkt"])):
            self.assertLess(math.hypot(p[0] - x0, p[2] - z0), DANE.PROMIEN - 3, nazwa)
            self.assertGreater(p[1], y0, nazwa)
        self.assertLess(abs(D["cel"]["punkt"][1] - (y0 + DANE.WYSOKOSC_POSTACI)), 0.01)

    def test_3c_przybycie_wolne(self):
        cel = D["cel"]["punkt"]
        stopy = (cel[0], cel[1] - 1.5, cel[2])
        for c in DANE.czesci_polanki():
            if not c["kol"] or c["n"] == "Trawa" or c["prz"] >= 1:
                continue
            r = 0.5 * math.sqrt(sum(v * v for v in c["s"])) if max(c["s"]) <= 12 else 0
            if r:
                self.assertGreater(odl(stopy, c["p"]), r + 1.2, "przybycie w części " + c["n"])

    def test_3d_ratunek_nie_na_trawie(self):
        P = D["polanka"]
        self.assertGreater(P["ponizej"], 20, "ratunek dopiero wyraźnie pod wyspą (spód ziemi ok. 20 st)")
        self.assertGreater(P["margines"], 10)


class TestFlagi(unittest.TestCase):
    def test_4a_przedrostek_zapisu(self):
        sys.path.insert(0, os.path.join(REPO, "swiat", "stan_gracza"))
        import importlib.util
        spec = importlib.util.spec_from_file_location("dane_stanu_sekret", DANE.STAN)
        ds = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ds)
        _, DS = ds.dane_z_przypadkami()
        pref = DS["zapis"]["atrybuty_prefiksy"]
        self.assertTrue(any(D["flaga"].startswith(p) for p in pref), "flaga skrzyni zapisywana w profilu")
        self.assertIn(DANE.PRZEDROSTEK_ZAPISU, pref)
        luau = czytaj(REPO, "swiat", "stan_gracza", "zrodla", "DaneStanu.luau")
        self.assertIn('"%s"' % DANE.PRZEDROSTEK_ZAPISU, luau, "DaneStanu.luau wygenerowany po zmianie przedrostków")
        # przedrostek nie łapie cudzych atrybutów (żaden inny kod gry nie ma atrybutów „Sekret…”)
        for katalog in ("src", "swiat"):
            for kor, _, pliki in os.walk(os.path.join(REPO, katalog)):
                if "sekret_lasu" in kor or "wynik" in kor:
                    continue
                for n in pliki:
                    if n.endswith(".luau"):
                        t = czytaj(kor, n)
                        self.assertIsNone(re.search(r'SetAttribute\("Sekret', t), os.path.join(kor, n))


@unittest.skipIf(LM is None, "brak tools/walka/luau_mini.py")
class TestLuau(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.it, cls.Dl = luau_modul("DaneSekretu.luau")
        cls.it, cls.L = luau_modul("LogikaSekretu.luau", cls.it)

    def wolaj(self, nazwa, *argi):
        w = self.it.wywolaj(self.L.get(nazwa), [do_luau(a) for a in argi])
        v = w[0] if w else None
        return LM.z_luau(v) if not isinstance(v, (str, bool, float, int, type(None))) else v

    def test_5a_kontrola_statyczna(self):
        pliki = [os.path.join(ZR, n) for n in sorted(os.listdir(ZR)) if n.endswith(".luau")]
        bledy, parser = SLP.sprawdz_pliki(pliki, wypisz=lambda *_: None)
        self.assertEqual(bledy, [])
        self.assertTrue(parser)

    def test_5b_identyfikatory_ascii(self):
        for n in os.listdir(ZR):
            if not n.endswith(".luau"):
                continue
            bez = SLP.SL.rozbierz(czytaj(ZR, n))[1]  # bez komentarzy i napisów
            obce = sorted({c for c in bez if ord(c) > 127})
            self.assertEqual(obce, [], n)

    def test_5c_dane_w_luau_rowne_pythonowi(self):
        self.assertEqual(LM.z_luau(self.Dl)["skrot"], D["skrot"])
        self.assertEqual(LM.z_luau(self.Dl)["flaga"], D["flaga"])

    def test_5d_decyzje(self):
        k = D["kamyk"]
        brzeg = k["zasieg"] + k["tolerancja"]
        przypadki = [
            ("decyzjaKamyka", {"zywy": True, "odleglosc": 3, "odOstatniego": 5}, "ok"),
            ("decyzjaKamyka", {"zywy": False, "odleglosc": 3}, "brak_postaci"),
            ("decyzjaKamyka", {"zywy": True, "odleglosc": brzeg + 0.1}, "za_daleko"),
            ("decyzjaKamyka", {"zywy": True, "odleglosc": brzeg}, "ok"),
            ("decyzjaKamyka", {"zywy": True, "odleglosc": 2, "blokada": True}, "blokada"),
            ("decyzjaKamyka", {"zywy": True, "odleglosc": 2, "odOstatniego": 0.3}, "za_szybko"),
            ("decyzjaKamyka", {"zywy": True}, "za_daleko"),
            ("decyzjaSkrzyni", {"zywy": True, "odleglosc": 4}, "ok"),
            ("decyzjaSkrzyni", {"zywy": True, "odleglosc": 4, "wczytany": True}, "ok"),
            ("decyzjaSkrzyni", {"zywy": True, "odleglosc": 4, "flaga": True}, "juz"),
            ("decyzjaSkrzyni", {"zywy": True, "odleglosc": 4, "wczytany": False}, "wczytywanie"),
            ("decyzjaSkrzyni", {"zywy": True, "odleglosc": 4, "trwa": True, "flaga": True}, "trwa"),
            ("decyzjaSkrzyni", {"zywy": True, "odleglosc": 40}, "za_daleko"),
            ("decyzjaSkrzyni", {"zywy": True, "odleglosc": 4, "odOstatniego": 0.2}, "za_szybko"),
            ("decyzjaPowrotu", {"zywy": True, "odleglosc": 4}, "ok"),
            ("decyzjaPowrotu", {"zywy": True, "odleglosc": 50}, "za_daleko"),
        ]
        for fn, s, oczekiwane in przypadki:
            self.assertEqual(self.wolaj(fn, D, s), oczekiwane, "%s %s" % (fn, s))

    def test_5e_ratunek(self):
        x, y, z = DANE.SRODEK
        self.assertFalse(self.wolaj("ratunek", D, [x, y + 3, z]))
        self.assertFalse(self.wolaj("ratunek", D, [x + 5, y - 10, z]), "pod trawą, ale jeszcze w ziemi wyspy")
        self.assertTrue(self.wolaj("ratunek", D, [x + 5, y - 60, z]))
        self.assertTrue(self.wolaj("ratunek", D, [x + DANE.PROMIEN + 20, y - 60, z]))
        self.assertFalse(self.wolaj("ratunek", D, [x + 200, y - 60, z]), "daleko od polanki — nie nasza sprawa")
        self.assertFalse(self.wolaj("ratunek", D, [1114, 3, -700]), "gracz w lesie")

    def test_5f_teksty_odmow(self):
        for powod, klucz in (("juz", "juz"), ("wczytywanie", "wczytywanie"), ("pelny_plecak", "pelny"),
                             ("brak_haczyka", "zamknieta"), ("blad", "zamknieta"), ("za_daleko", None), ("za_szybko", None)):
            self.assertEqual(self.wolaj("tekstOdmowy", powod), klucz, powod)
            if klucz:
                self.assertIn(klucz, D["teksty"])

    def test_6a_skrzynia_raz_na_gracza(self):
        """Przebieg serwera (kolejność jak w SerwerSekretu.naSkrzyni) na logice z Luau i atrapie biżuterii."""
        gracz = {"flaga": False, "trwa": False, "wczytany": True}
        dary = []

        def skrzynia(odpowiedz_bizuterii):
            s = {"zywy": True, "odleglosc": 3, "odOstatniego": 9, "wczytany": gracz["wczytany"], "flaga": gracz["flaga"],
                 "trwa": gracz["trwa"]}
            d = self.wolaj("decyzjaSkrzyni", D, s)
            if d != "ok":
                return d
            gracz["trwa"] = True
            gracz["flaga"] = True             # przed wywołaniem biżuterii
            dary.append(1)
            if not self.wolaj("flagaPoDarze", odpowiedz_bizuterii):
                gracz["flaga"] = False
                gracz["trwa"] = False
                return "odmowa"
            gracz["trwa"] = False
            return "ok"

        gracz["wczytany"] = False
        self.assertEqual(skrzynia({"ok": True}), "wczytywanie", "profil się wczytuje — flaga z zapisu jeszcze nie wróciła")
        gracz["wczytany"] = True
        self.assertEqual(skrzynia({"ok": False, "powod": "pelny_plecak"}), "odmowa")
        self.assertFalse(gracz["flaga"], "po odmowie biżuterii skrzynię można otworzyć później")
        self.assertEqual(skrzynia({"ok": True, "uid": "b7", "nowy": True}), "ok")
        self.assertTrue(gracz["flaga"])
        self.assertEqual(skrzynia({"ok": True}), "juz", "drugi raz nic")
        gracz["trwa"] = True
        self.assertEqual(skrzynia({"ok": True}), "trwa")
        self.assertEqual(len(dary), 2, "biżuteria wołana tylko przy udanych decyzjach")
        # nowa sesja: flaga wraca z profilu (test_zapisu.py w swiat/stan_gracza) → „juz”
        gracz.update({"flaga": True, "trwa": False})
        self.assertEqual(skrzynia({"ok": True}), "juz")


class TestSerwera(unittest.TestCase):
    def setUp(self):
        self.s = SLP.SL.rozbierz(czytaj(ZR, "SerwerSekretu.server.luau"))[0]  # bez komentarzy

    def test_6b_kolejnosc_flagi(self):
        s = self.s
        i_skrzynia = s.index("local function naSkrzyni")
        i_dec = s.index("L.decyzjaSkrzyni", i_skrzynia)
        i_flaga = s.index("gracz:SetAttribute(D.flaga, true)", i_skrzynia)
        i_dar = s.index("f:Invoke(D.dar.polecenie", i_skrzynia)
        i_zdejmij = s.index("gracz:SetAttribute(D.flaga, nil)", i_skrzynia)
        self.assertLess(i_dec, i_flaga)
        self.assertLess(i_flaga, i_dar, "flaga przed darem (brak podwójnego odbioru)")
        self.assertLess(i_dar, i_zdejmij, "flagę zdejmuje tylko odmowa po darze")
        self.assertIn("s.trwa = true", s[i_skrzynia:i_dar])
        # tylko serwer przenosi i nagradza: żadnego OnServerEvent ani RemoteFunction w kodzie gry sekretu
        for n in os.listdir(ZR):
            t = SLP.SL.rozbierz(czytaj(ZR, n))[0]
            self.assertNotIn("OnServerEvent", t, n)
            self.assertNotIn("OnServerInvoke", t, n)
        self.assertNotIn("PivotTo", SLP.SL.rozbierz(czytaj(ZR, "KlientSekretu.client.luau"))[0])
        self.assertNotIn("SetAttribute(D.flaga", SLP.SL.rozbierz(czytaj(ZR, "KlientSekretu.client.luau"))[0])

    def test_6d_haczyk_bizuterii(self):
        b = czytaj(REPO, "swiat", "bizuteria", "zrodla", "SerwerBizuterii.server.luau")
        wydanie = ZB.PUB.wydanie_zrodla(b, "SerwerBizuterii", ZB.PUB.haczyki_testowe("bizuteria"))[0]
        bk = SLP.SL.rozbierz(wydanie)[0]
        self.assertEqual(D["dar"]["kontener"], "Bizuteria")
        self.assertIn('dar.Name = "%s"' % D["dar"]["sygnal"], bk, "haczyk Dar zostaje w wydaniu biżuterii")
        self.assertIn('polecenie ~= "%s"' % D["dar"]["polecenie"], bk)
        i = bk.index("local function darSztuki")
        self.assertIn("pelny_plecak", bk[i:i + 2500])
        self.assertIn("zapisz(gracz, st, dane)", bk[i:i + 2500], "sztuka idzie do profilu przez DanePakietu")

    def test_6c_walidacja_odleglosci(self):
        for fn, punkt in (("naKamyku", "KAMYK"), ("naSkrzyni", "SKRZYNIA"), ("naPowrocie", "KAMIEN_POLANKI")):
            i = self.s.index("local function %s" % fn)
            self.assertIn("opisGracza(gracz, %s)" % punkt, self.s[i:i + 300], fn)


class TestWydania(unittest.TestCase):
    def test_7a_wydanie(self):
        zrodla = ZB.zrodla_pakietu()
        nowe = ZB.PUB.wydanie(zrodla, ZB.PAKIET, True)
        serwer = next(t for s, k, c, t, p in nowe if s == "SerwerSekretu")
        self.assertNotIn("SterowanieSekretu", serwer)
        self.assertNotIn("IsStudio", serwer)
        self.assertEqual(ZB.PUB.haczyki_testowe(ZB.PAKIET), ["Sygnaly/SterowanieSekretu"])
        self.assertIn(("BindableFunction", "Sygnaly/SterowanieSekretu"), ZB.INNE)

    @unittest.skipIf(LM is None, "brak luau_mini")
    def test_7b_kod_budowy_parsuje_sie(self):
        naglowek = ZB.ZB_LASU.NAGLOWEK_MIEJSCA.replace("__MIEJSCE__", "1")
        for nazwa, kod in (("czesci", ZB.czesci_kod(D)), ("start", ZB.START), ("sprawdz", ZB.SPRAWDZ),
                           ("koniec", ZB.KONIEC)):
            kod = (kod.replace("__USUN__", "false").replace("__GLAZ__", "0, 0, 0").replace("__SRODEK__", "0, 0, 0"))
            LM.Parser(naglowek + kod, nazwa, LM.Interpreter()).program()

    def test_7c_czesci(self):
        cz = DANE.czesci_kamyka() + DANE.czesci_polanki()
        nazwy = {(c["g"], c["n"]) for c in cz}
        for potrzebne in (("Kamyk", "Kamien"), ("Kamyk", "Znak"), ("Polanka/Skrzynia", "Skrzynia"),
                          ("Polanka/Skrzynia", "Wieko"), ("Polanka/Skrzynia", "Zamek klejnot"),
                          ("Polanka/KamienPowrotu", "Głaz")):
            self.assertIn(potrzebne, nazwy)
        self.assertEqual(len(nazwy), len(cz), "nazwy części w grupie unikalne (budowa szuka po nazwie)")
        for c in cz:
            self.assertIn(c["k"], ("Block", "Ball", "Cylinder"))
            self.assertIn(c["m"], ("SmoothPlastic", "Neon"))
            self.assertRegex(c["c"], r"^[0-9A-F]{6}$")
        self.assertLess(len(cz), 250, "mała polanka")


if __name__ == "__main__":
    unittest.main(verbosity=1)
