# -*- coding: utf-8 -*-
"""Test motywów petów Lodowca bez Studia (parę sekund): python -B swiat/lodowiec_pety/testy/test_motywow.py

Uruchamia prawdziwy EfektyPetow.luau z dopisanymi motywami: spoczynek → popis → marsz, w trzech krokach czasu.
Nie sprawdza: wyglądu cząsteczek, telefonu, Play.
"""
import os
import sys
import unittest

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")                      # „≠” i polskie znaki w konsoli Windows
sys.stderr.reconfigure(encoding="utf-8")
TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(TU))))
from swiat.lodowiec_pety import swiat_peta as sp, zloz  # noqa: E402

LIMIT_CZESCI = {"maly_narwal": 45, "mamucik": 90}


class Motywy(unittest.TestCase):
    def test_wpis(self):
        w = zloz.wpis()
        self.assertEqual([p["rzadkosc"] for p in w["pety"]], ["pospolity", "zwykly", "rzadki", "epicki", "legendarny"])
        self.assertEqual(w["jajko"]["pula"], [p["id"] for p in w["pety"]])
        from swiat.postacie.pety_lodowca_candy import PETY
        for p in w["pety"]:
            self.assertEqual((PETY[p["id"]]["nazwa"], PETY[p["id"]]["rzadkosc"]), (p["nazwa"], p["rzadkosc"]))
            klipy = {k["n"] for k in sp.model(p["id"])["klipy"]}
            rzadki = p["rzadkosc"] in ("epicki", "legendarny")
            self.assertEqual(klipy, {"spoczynek", "chod", "radosc", "wyklucie", "popis" if rzadki else "psota"})
            self.assertEqual(rzadki, p["id"] in w["efekty"])
        zloz.wpisz_ustawienia()

    def test_motywy(self):
        for pid, w in zloz.wpis()["efekty"].items():
            for krok in (1, 2, 4):
                with self.subTest(pid=pid, krok=krok):
                    s = sp.SwiatPeta(pid)
                    try:
                        self.assertLessEqual(s.czesci, LIMIT_CZESCI[pid], "części w puli")
                        dl = next(k["dlugosc"] for k in s.d["klipy"] if k["n"] == "popis")
                        ud, t = w["uderzenie"] * dl, 0.0
                        for i in range(0, 60, krok):
                            t += krok / 30.0
                            s.klatka(t, "spoczynek", float(i % 60))
                        spokoj = s.bryly()[1]
                        self.assertEqual(s.czastki, 0)
                        szczyt = 0
                        for f in range(0, int(dl) + 1, krok):
                            t += krok / 30.0
                            s.klatka(t, "popis", float(f), ud)
                            szczyt = max(szczyt, s.bryly()[1])
                        self.assertGreater(szczyt, spokoj + 10, "popisu nie widać")
                        self.assertLessEqual(s.czastki, 100, "za dużo cząstek w popisie")
                        for i in range(0, 60, krok):
                            t += krok / 30.0
                            s.klatka(t, "spoczynek", float(i))
                        self.assertEqual(s.bryly()[1], spokoj, "po popisie coś zostało")
                        for i in range(0, 60, krok):
                            t += krok / 30.0
                            s.klatka(t, "chod", float(i % 24), None, True)
                        for i in range(0, 60, krok):
                            t += krok / 30.0
                            s.klatka(t, "spoczynek", float(i))
                        self.assertEqual(s.bryly()[1], spokoj, "po marszu coś zostało")
                        ciagle = sum(x.get("Rate") for x in s.emitery)
                        self.assertLessEqual(ciagle, 10, "za dużo stałych cząstek")
                        if krok == 1:
                            print("%-12s części w puli %d, stale %d, na szczycie %d, cząstek w popisie %d, stałych %.1f/s" % (pid, s.czesci, spokoj, szczyt, s.czastki, ciagle))
                    finally:
                        s.zamknij()


if __name__ == "__main__":
    unittest.main(verbosity=1)
