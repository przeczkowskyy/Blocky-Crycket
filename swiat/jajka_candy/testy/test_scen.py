# -*- coding: utf-8 -*-
"""Testy scen krain (src/client/WyklucieSceny.luau) bez Studia: prawdziwy kod liczony klatka po klatce.

    python -B swiat/jajka_candy/testy/test_scen.py                 # wszystkie krainy
    python -B swiat/jajka_candy/testy/test_scen.py las bagno       # wybrane (można puścić kilka naraz)

Sprawdza: brak błędów i NaN przy każdej rzadkości i przy ×3, budżet części, sprzątanie po scence, dorastanie z każdym
kliknięciem, widoczne jajko przed wybuchem, drabinę rzadkości, miejsce na napis u góry i odstęp jajek przy ×3.
Nie sprawdza: cząsteczek, wyglądu w Roblox ani płynności na telefonie — to dopiero próba w Play.
"""
import os
import sys
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
from swiat.jajka_candy import swiat_scen as ss  # noqa: E402

KRAINY = [a for a in sys.argv[1:] if a in ss.KRAINY] or list(ss.KRAINY)
NARAZ, RAZEM = 115, 175                                               # części jednej scenki: widocznych naraz, w puli
S = ss.S


def rogi(b):
    """Zasięg bryły [m]: (x0, x1, y0, y1, z0, z1)."""
    c, s = b[5], b[1]
    w = []
    for o in range(3):
        r = sum(abs(c[3 + 3 * o + k]) * s[k] / 2 for k in range(3))
        w += [(c[o] - r) / S, (c[o] + r) / S]
    return w


def przebieg(kraina, ranga, wiele=False):
    s = ss.Scena(kraina, ranga, wiele)
    w = {"klik": [], "zaslania": [], "szer": 0.0, "wys": 0.0}
    try:
        n = 0
        while s.t < s.koniec:
            s.klatka()
            if n < 5 and s.t >= ss.KLIKI[n] + 0.24:                    # przed ładowaniem (0,26 s po ostatnim kliknięciu)
                n += 1
                br = s.bryly()
                w["klik"].append(len(br))
                for b in br:
                    x0, x1, y0, y1, z0, z1 = rogi(b)
                    w["szer"] = max(w["szer"], -x0, x1)
                    # przed skorupą, w jej środku: nic poza pnączem (leży najwyżej 0,35 m nad skorupą)
                    if z1 < -1.4 and x0 < 0.6 and x1 > -0.6 and y1 > 1.0 and y0 < 2.6:
                        w["zaslania"].append(b)
            if abs(s.t - s.odslona - 1.3 * ss.TEMPO[ranga]) < 0.02:
                w["wys"] = max([w["wys"]] + [rogi(b)[3] for b in s.bryly() if b[0] != "Krag" and rogi(b)[4] > 1.2])
        w["zostalo"], w["naraz"], w["razem"] = len(s.bryly()), s.maks, len(s.czesci())
        w["ostrzezenia"] = list(s.ostrzezenia)
    finally:
        s.zamknij()
    return w


class TestScen(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w = {(k, r, m): przebieg(k, r, m) for k in KRAINY for r, m in ((0, False), (2, False), (3, False), (4, False), (1, True), (4, True))}

    def kazda(self, sprawdz):
        for k, w in self.w.items():
            with self.subTest(kraina=k[0], ranga=k[1], wiele=k[2]):
                sprawdz(w)

    def test_budzet_i_sprzatanie(self):
        def sprawdz(w):
            self.assertLessEqual(w["naraz"], NARAZ)
            self.assertLessEqual(w["razem"], RAZEM)
            self.assertEqual(w["zostalo"], 0, "po scence zostały bryły")
            self.assertEqual(w["ostrzezenia"], [])
        self.kazda(sprawdz)

    def test_kazde_klikniecie_cos_dodaje(self):
        def sprawdz(w):
            self.assertEqual(len(w["klik"]), 5)
            self.assertGreater(w["klik"][0], 0)
            for a, b in zip(w["klik"], w["klik"][1:]):
                self.assertGreater(b, a)
        self.kazda(sprawdz)

    def test_jajko_widac_przed_wybuchem(self):
        self.kazda(lambda w: self.assertEqual(w["zaslania"], []))

    def test_drabina_rzadkosci(self):
        for kr in KRAINY:
            with self.subTest(kraina=kr):
                h = [self.w[(kr, r, False)]["wys"] for r in (0, 2, 3, 4)]
                self.assertLess(h[1], h[3])
                self.assertLessEqual(h[1], h[2] + 0.05)
                self.assertLessEqual(h[2], h[3] + 0.05)
                self.assertGreater(h[3], 4.0, "tło Legendary ma być wyraźne")

    def test_tlo_pod_napisem(self):
        # napis rzadkości i szansa zajmują górę ekranu: od ok. 0,31 wysokości w dół zaczyna się wolne miejsce
        self.kazda(lambda w: self.assertLess(w["wys"], 7.4))

    def test_odstep_przy_trzech(self):
        for kr in KRAINY:
            for r in (1, 4):
                with self.subTest(kraina=kr, ranga=r):
                    self.assertLess(self.w[(kr, r, True)]["szer"], 2.95, "wchodzi na sąsiednie jajko (co 4,6 m, skorupa 1 m)")

    def test_mniej_klikniec(self):
        """Ulepszone kliknięcia: jedno albo trzy na jajko — scena i tak dorasta do końca."""
        for kr in KRAINY:
            for ile in (1, 3):
                with self.subTest(kraina=kr, klikniec=ile):
                    s = ss.Scena(kr, 3)
                    try:
                        for i in range(1, ile + 1):
                            s.wo("klik", s.S, i / ile, s.t)
                            for _ in range(20):
                                s.t += 1 / 30
                                s.cialo()
                                s.wo("krok", s.S, s.t, 1 / 30)
                        self.assertEqual(s.S.get("poziom"), 5)
                        s.wo("boom", s.S, s.t)
                        s.wo("odslona", s.S, s.t + 1)
                        self.assertGreater(len(s.bryly()), 5)
                    finally:
                        s.zamknij()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    unittest.main(argv=sys.argv[:1], verbosity=1)
