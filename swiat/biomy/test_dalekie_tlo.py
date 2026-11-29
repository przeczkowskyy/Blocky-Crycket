# -*- coding: utf-8 -*-
"""Testy dalekiego tła krain — bez Studio:  python -B swiat/biomy/test_dalekie_tlo.py

1. pliki swiat/biomy/dalekie_tlo/*.json aktualne, kontrola modułu bez błędów, wynik deterministyczny;
2. budżet części na krainę (telefon) i cechy: bez kolizji, bez cienia, SmoothPlastic, nieprzezroczyste;
3. każdy plik = jeden własny kontener <Kraina>PasTlo (nie kontener krainy), modele w grupach Strona/Warstwa;
4. ziemia bez dziur: po bokach każdej krainy (|v| 84–660) każdy punkt ma pod sobą płytę — tła albo miasteczka;
5. linia dalszych krain (rezerwacja Pustyni…): tylko płyta ziemi grupy Koniec, w wysokości niewidzialnej podłogi.
"""
import json
import os
import sys
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, REPO)
from swiat.biomy import dalekie_tlo as DT  # noqa: E402

WYNIK, KRAINY = DT.wszystko()


class TestDalekiegoTla(unittest.TestCase):
    def test_1_pliki_aktualne_i_kontrola(self):
        self.assertEqual(DT.kontrola(WYNIK, KRAINY), [])
        drugi, _ = DT.wszystko()
        for kid in WYNIK:
            self.assertEqual(DT.tekst(WYNIK[kid][0]), DT.tekst(drugi[kid][0]), "niedeterministyczny wynik: " + kid)

    def test_2_budzet_i_cechy(self):
        for kid, (d, _, _) in WYNIK.items():
            n = len(d["czesci"])
            self.assertLessEqual(n, DT.LIMIT, kid)
            self.assertGreaterEqual(n, 300, "za mało tła: " + kid)
            for c in d["czesci"]:
                self.assertEqual(c[15], 3, "kolizja albo cień: %s %s" % (kid, c[14]))
                self.assertEqual(d["materialy"][c[12]], "SmoothPlastic")
                self.assertEqual(c[13], 0.0)

    def test_3_kontenery(self):
        nazwy = set()
        for K in DT.KRAINY:
            d = WYNIK[K["id"]][0]
            korzenie = {g.split("/")[1] for g in d["grupy"]}
            self.assertEqual(korzenie, {K["kontener"]})
            self.assertNotIn(K["kontener"], ("LasPas", "BagnoPas", "DzunglaPas"))
            nazwy.add(K["kontener"])
            for g in d["grupy"]:
                czlon = g.split("/")[2]
                self.assertIn(czlon, ("Ziemia", "Pn", "Pd", "Koniec"), g)
        self.assertEqual(len(nazwy), 3)

    def test_4_ziemia_bez_dziur(self):
        _, _, ziemia_jest = DT.kontekst()
        plyty = list(ziemia_jest)
        for d, _, _ in WYNIK.values():
            for c in d["czesci"]:
                if c[14] == "Daleka ziemia":
                    b = DT.aabb(c)
                    plyty.append((b[0], b[1], b[4], b[5]))
        x0 = min(k[0] for k in KRAINY.values())
        x1 = DT.KONIEC_X
        dziury = []
        x = x0 + 0.5
        while x < x1:
            for zn in (-1, 1):
                v = DT.V_PLYTY + 0.5
                while v < DT.V_MAX:
                    z = DT.z_od_v(zn, v)
                    if not any(p[0] - 0.01 <= x <= p[1] + 0.01 and p[2] - 0.01 <= z <= p[3] + 0.01 for p in plyty):
                        dziury.append((round(x), round(z)))
                    v += 7.0
            x += 7.0
        self.assertEqual(dziury[:10], [], "dziury w ziemi pod tłem (%d punktów)" % len(dziury))

    def test_5_rezerwacja(self):
        rez = DT.rezerwacja(KRAINY)
        for kid, (d, _, _) in WYNIK.items():
            for c in d["czesci"]:
                if DT.zachodzi(DT.aabb(c), rez):
                    g = d["grupy"][c[1]]
                    self.assertEqual(kid, "dzungla")
                    self.assertIn("/Koniec/", g)
                    self.assertEqual(c[14], "Daleka ziemia")
                    self.assertLessEqual(c[3] + c[9] / 2.0, 0.001)


if __name__ == "__main__":
    unittest.main(verbosity=2)
