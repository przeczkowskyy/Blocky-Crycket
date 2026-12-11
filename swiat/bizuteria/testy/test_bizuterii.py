# -*- coding: utf-8 -*-
"""Testy biżuterii bez Studio: dane, reguły (szanse, gwarancja, łączenie, ceny), lustro Python ↔ Luau (luau_mini),
kontrola źródeł serwera (strażnik Studio, płatność przed zapisem, wydanie bez haczyków prób).

    python -B swiat/bizuteria/testy/test_bizuterii.py
"""
import os
import random
import re
import sys
import unittest

sys.dont_write_bytecode = True
TESTY = os.path.dirname(os.path.abspath(__file__))
PAKIET = os.path.dirname(TESTY)
REPO = os.path.dirname(os.path.dirname(PAKIET))
for _s in (PAKIET, os.path.join(REPO, "swiat", "stan_gracza", "testy"), os.path.join(REPO, "tools", "walka"),
           os.path.join(REPO, "tools")):
    if _s not in sys.path:
        sys.path.insert(0, _s)
import importlib.util  # noqa: E402

_spec = importlib.util.spec_from_file_location("dane_bizuterii", os.path.join(PAKIET, "dane.py"))
DANE = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(DANE)
import logika_bizuterii as L  # noqa: E402

try:
    import luau_mini as LM  # noqa: E402
    import atrapa_roblox as AR  # noqa: E402
except Exception:  # noqa: BLE001
    LM = None

D = DANE.podstawa()
ZRODLA = os.path.join(PAKIET, "zrodla")


def czytaj(n):
    with open(os.path.join(ZRODLA, n), encoding="utf-8") as f:
        return f.read()


class TestDanych(unittest.TestCase):
    def test_aktualne(self):
        t = DANE.tekst()[0]
        self.assertEqual(czytaj("DaneBizuterii.luau"), t, "uruchom python -B swiat/bizuteria/dane.py")

    def test_katalog(self):
        self.assertEqual(len(D["przedmioty"]), 33)
        for typ in ("Amulet", "Ring", "Trinket"):
            rz = [p["rzadkosc"] for p in D["przedmioty"].values() if p["typ"] == typ]
            self.assertEqual(sorted(rz), sorted(["common"] * 4 + ["rare"] * 3 + ["epic"] * 2 + ["legendary", "unique"]), typ)
        for p in D["przedmioty"].values():
            n = {"common": 1, "rare": 1, "epic": 2, "legendary": 2, "unique": 3}[p["rzadkosc"]]
            self.assertEqual(len(p["stat"]), n, p["id"])
            self.assertEqual(len(set(p["stat"])), n, p["id"])
            if p["rzadkosc"] in ("legendary", "unique"):
                self.assertIn("premia", p, p["id"])
            self.assertTrue(os.path.isfile(os.path.join(REPO, "assets", "processed", "Bizuteria", p["id"] + ".png")), p["id"])

    def test_ceny(self):
        self.assertEqual(L.koszt(D, "las", 1), 120)
        self.assertEqual(L.koszt(D, "las", 10), 1080)
        self.assertEqual(L.koszt(D, "dzungla", 2), 1100)


class TestRegul(unittest.TestCase):
    def test_szanse(self):
        r = random.Random(1)
        n = {k: 0 for k in D["rzadkosci"]["kolejnosc"]}
        for _ in range(200000):
            n[L.losujRzadkosc(D, r.random())] += 1
        for k, p in D["rzadkosci"]["szanse"].items():
            self.assertAlmostEqual(n[k] / 2000.0, p, delta=max(0.25, p * 0.05), msg=k)

    def test_gwarancja_x10(self):
        r = random.Random(2)
        for _ in range(3000):
            _d, w, _z = L.otworz(D, L.nowe(D), "las", 10, [r.random() for _ in range(50)], 0)
            self.assertTrue(any(x["rzadkosc"] in ("epic", "legendary", "unique") for x in w))

    def test_laczenie(self):
        d, w, z = L.otworz(D, L.nowe(D), "las", 10, [0.01] * 50, 0)
        e = L.egzemplarzId(d, "BizN01")
        self.assertEqual(e["plus"], 5)
        self.assertEqual(z, 3 * 60)  # trzy duplikaty po +5 = 3 × połowa ceny
        self.assertEqual(sum(1 for x in w if x["polaczono"]), 5)
        self.assertEqual(len({x["id"] for x in d["egzemplarze"]}), len(d["egzemplarze"]))

    def test_lepszy_zostaje(self):
        d, _w, _z = L.otworz(D, L.nowe(D), "las", 1, [0.01, 0.01, 0.0, 0.0, 0.0], 0)
        d, _w, _z = L.otworz(D, d, "dzungla", 1, [0.01, 0.01, 0.999, 0.0, 0.0], 0)
        e = L.egzemplarzId(d, "BizN01")
        self.assertEqual((e["kraina"], e["oceny"]["LUCK"], e["plus"]), ("dzungla", "SSS", 1))
        self.assertEqual(L.wartosci(D, e)[0]["wartosc"], 18)  # 9 × 1 × 2

    def test_mod(self):
        d, _w, _z = L.otworz(D, L.nowe(D), "dzungla", 1, [0.999, 0.99, 0.0, 0.0, 0.0], 0)  # Unique talizman
        e = d["egzemplarze"][0]
        self.assertEqual(e["id"], "BizT11")
        ok, d = L.zaloz(D, d, e["uid"])
        m = L.mod(D, d)
        self.assertEqual(m["lup"], {"zloto": 0.1, "doswiadczenie": 0.1})
        self.assertEqual(set(m["statystyki"]), {"Armor", "Constitution", "Luck"})
        for v in m["statystyki"].values():
            self.assertTrue(1 <= v <= 1000)

    def test_czyste(self):
        c = L.czyste(D, {"egzemplarze": [{"uid": "a", "id": "BizP01", "kraina": "bagno", "oceny": {"STR": "B"}, "plus": 2},
                                         {"uid": "a", "id": "BizP02", "kraina": "bagno"}, "zle"],
                         "zalozone": {"Ring": "a", "Amulet": "a"}, "darmowe": {"las": 999}})
        self.assertEqual(len(c["egzemplarze"]), 1)
        self.assertEqual(c["zalozone"], {"Ring": "a"})
        self.assertEqual(c["darmowe"]["las"], D["limity"]["darmoweMaks"])


@unittest.skipIf(LM is None, "brak luau_mini")
class TestLustra(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sw = AR.Swiat()
        cls.Dl = cls.sw.it.wykonaj(czytaj("DaneBizuterii.luau"), "DaneBizuterii.luau")[0]
        cls.Ll = cls.sw.it.wykonaj(czytaj("LogikaBizuterii.luau"), "LogikaBizuterii.luau")[0]

    def wolaj(self, f, *a):
        return [LM.z_luau(x) for x in self.sw.wolaj(self.Ll.get(f), self.Dl, *[LM.do_luau(x) for x in a])]

    def test_przypadki(self):
        ok, n, zle = self.wolaj("sprawdzPrzypadki")
        self.assertTrue(ok, zle)
        self.assertGreater(n, 30)

    def test_losowe_otwarcia(self):
        r = random.Random(7)
        dane = L.nowe(D)
        for i in range(60):
            k = r.choice(D["kolejnoscKrain"])
            ile = r.choice(D["otwarcia"]["ile"])
            losy = [r.random() for _ in range(5 * ile)]
            p = L.otworz(D, dane, k, ile, losy, i)
            l = self.wolaj("otworz", dane, k, ile, losy, i)
            self.assertTrue(rowne(list(p), l), (i, k, ile))
            dane = p[0]
        self.assertTrue(rowne(L.mod(D, dane), self.wolaj("mod", dane)[0]))


def rowne(a, b):
    if isinstance(a, dict) and isinstance(b, list) and not b:
        return not a
    if isinstance(b, dict) and isinstance(a, list) and not a:
        return not b
    if isinstance(a, dict) and isinstance(b, dict):
        return set(a) == set(b) and all(rowne(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(rowne(x, y) for x, y in zip(a, b))
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return abs(a - b) < 1e-9
    return a == b


class TestZrodel(unittest.TestCase):
    def test_skladnia_i_straznik(self):
        for n in sorted(os.listdir(ZRODLA)):
            if not n.endswith(".luau"):
                continue
            t = czytaj(n)
            if LM is not None:
                LM.Parser(t, n, LM.Interpreter()).program()
            self.assertNotIn("::", re.sub(r"--[^\n]*", "", t), n)
            if n.endswith(".server.luau"):
                self.assertTrue(t.split("]]", 1)[1].lstrip().startswith('if not game:GetService("RunService"):IsStudio() then'), n)

    def test_platnosc_przed_zapisem(self):
        s = czytaj("SerwerBizuterii.server.luau")
        f = s[s.index("local function otworz("):s.index("local function napisOk(")]
        self.assertLess(f.index("L.otworz("), f.index("S.wydaj"))
        self.assertLess(f.index("S.wydaj"), f.index("zapisz(gracz, st, nowe)"))
        self.assertNotIn("SetAttribute(S.atrybutZlota", s)
        self.assertNotRegex(s, r"FireAllClients|InvokeClient")

    def test_wydanie(self):
        import publikacja_bc as PUB
        z = PUB.wydanie([("x", "Script", "Server", czytaj("SerwerBizuterii.server.luau"), "SerwerBizuterii.server.luau")],
                        "bizuteria", True, tekst=3, nazwa=4)
        self.assertNotIn("IsStudio", z[0][3])
        self.assertNotIn("SterowanieSerwera", PUB.bez_komentarzy(z[0][3]))


if __name__ == "__main__":
    unittest.main(verbosity=1)
