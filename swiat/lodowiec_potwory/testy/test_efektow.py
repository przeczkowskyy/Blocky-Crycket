# -*- coding: utf-8 -*-
"""Test efektów Lodowca bez Studia: prawdziwy EfektyLodowca.luau na prawdziwym silniku Efekty3D w małym świecie.

    python -B swiat/lodowiec_potwory/testy/test_efektow.py        # ok. pół minuty

Sprawdza koszt (najwyżej 100 brył naraz, twardo 130), sprzątanie (po umiejętności nic nie zostaje), unik celu,
trzy tempa walki (×1, ×2, ×4), aury stałe oraz to, że twarz celu odsłania się najpóźniej 0,45 s po trafieniu.
Nie sprawdza: wyglądu w Roblox, cząsteczek, telefonu — to po budowie w Studio (Play).
"""
import math
import os
import sys
import unittest

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")                      # „≠” i polskie znaki w konsoli Windows
sys.stderr.reconfigure(encoding="utf-8")
TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(TU))))
from swiat.lodowiec_potwory import podglad_efektu as pe, render as rr, swiat_luau as sl  # noqa: E402

CEL, TWARDO = 100, 130
MODELE = {}


def model(n):
    m = pe.UM[n][0]
    if m not in MODELE:
        MODELE[m] = rr.model(m)
    return MODELE[m]


class Efekty(unittest.TestCase):
    def koniec(self, s, n):
        for _ in range(90):
            s.krok(1 / 30.0)
        self.assertEqual(s.aktywne(), 0, n + ": efekt się nie kończy")
        self.assertEqual(len(s.widoczne()), 0, n + ": zostały widoczne bryły")
        s.wolaj("wyczysc")
        self.assertEqual(len(s.zywe()), 0, n + ": wyczysc() nie usuwa brył")

    def test_koszt_i_sprzatanie(self):
        for n in pe.UM:
            for tempo in (1, 2, 4):
                with self.subTest(n=n, tempo=tempo):
                    *_, szczyt, s = pe.zagraj(n, model(n), krok=tempo / 30.0)
                    try:
                        self.assertGreater(szczyt, 20, n + ": efektu nie widać")
                        self.assertLessEqual(szczyt, CEL if tempo == 1 else TWARDO, n)
                        self.koniec(s, n)
                    finally:
                        s.zamknij()

    def test_unik(self):
        for n, u in pe.UM.items():
            if u[5][0] == "aura":
                continue
            with self.subTest(n=n):
                *_, s = pe.zagraj(n, model(n), chybiony=True)
                try:
                    self.koniec(s, n)
                finally:
                    s.zamknij()

    def test_twarz_celu(self):
        """Odcinek oko kamery → głowa celu nie może iść przez kryte bryły dłużej niż 0,45 s po trafieniu."""
        for n, u in pe.UM.items():
            if u[5][0] == "aura":
                continue
            with self.subTest(n=n):
                _, bryly, _, _, s = pe.zagraj(n, model(n))
                s.zamknij()
                oko, _ = pe.kamera(n)
                gl = (0.0, 4.9, u[3] - 0.6)
                t0 = u[2] / 30.0 + (u[5][3] if u[5][0] == "pocisk" else 0)
                zle = 0
                for i, w in enumerate(bryly):
                    if i / 30.0 < t0 + 0.45:
                        continue
                    if any(self.zaslania(b, oko, gl) for b in w if b[3] < 0.5):
                        zle += 1
                self.assertLessEqual(zle, 4, "%s: twarz celu zasłonięta przez %d klatek" % (n, zle))

    @staticmethod
    def zaslania(b, a, c):
        r = max(b[1]) / 2.0 if b[0] == "Ball" else sorted(b[1])[1] / 2.0
        p = b[5][:3]
        d = [c[i] - a[i] for i in range(3)]
        q = sum(x * x for x in d)
        t = max(0.0, min(0.985, sum((p[i] - a[i]) * d[i] for i in range(3)) / q))
        return math.dist(p, [a[i] + d[i] * t for i in range(3)]) < r * 0.8

    def test_aury_stale(self):
        for n, mid in (("zorza", "zorzoskop"), ("skorupa", "glazomlot"), ("tafle", "mamut_mrozokiel")):
            with self.subTest(n=n):
                s = sl.Swiat()
                try:
                    w, sz, g = pe.WYM[mid]
                    A = s.aktor(sl.CF(), w, sz, g, lambda _n: sl.V3(0, w * 0.6, 0))
                    oz = s.I.wywolaj(s.M.get("WYGLADY").get(n), [s.fx, A])[0]
                    for i in range(60):
                        if i == 30 and oz.get("puls"):
                            s.I.wywolaj(oz.get("puls"), [oz])
                        s.krok(1 / 30.0)
                    ile = len(s.widoczne())
                    self.assertTrue(4 < ile <= 60, "%s: %d brył na stałe" % (n, ile))
                    s.I.wywolaj(oz.get("zniszcz"), [oz])
                    self.koniec(s, n)
                finally:
                    s.zamknij()


if __name__ == "__main__":
    unittest.main(verbosity=1)
