#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testy offline pakietu swiat/niebo (bez Studio).

    python -B swiat/niebo/testy/test_nieba.py

1. Generator: 34 chmury, kontur 0,25–0,30° przy kryciu 70% (rozmowa z przewodnikiem 2.12: „obrys jest za gruby”),
   wynik deterministyczny, ściany boczne schodzą się bez szwów (kolumny brzegowe sąsiednich ścian zgodne);
   od 5.12 wszystkie 12 krawędzi sześcianu złożonego TAK JAK W ROBLOXIE (STYKI_ROBLOX) — także ściana górna,
   której obrót o 90° ciął chmury nad głową — na obrazie kierunków i na prawdziwych chmurach.
2. Skrypt klienta: kontrola Luau przechodzi (strażnik Studio, przypisania tylko do SkyboxOrientation / OnInvoke),
   zepsute warianty wykryte; wersja do wydania bez strażnika i bez haczyka testowego, dalej obraca niebo.
3. Kod wysyłany do Studio parsuje się (luau_mini); pakiet jest w tools/publikacja_bc.json z kontenerem NieboRuch.
4. Ściany z rejestru według przypisania ROBLOX (Lf ← Niebo_Rt, Rt ← Niebo_Lf), same numery obrazów.
5. Bez ścieżek lokalnych w plikach pakietu.
"""
import glob
import json
import os
import re
import sys
import unittest

import numpy as np

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
PAKIET = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(PAKIET))
sys.path.insert(0, PAKIET)
import niebo_kreskowka as N  # noqa: E402
import zbuduj as ZB  # noqa: E402

LM = ZB._parser()
KLIENT = os.path.join(PAKIET, "zrodla", "KlientNieba.client.luau")


def klient():
    return ZB.wczytaj(KLIENT)


class Generator(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.CH = N.chmury(29)

    def test_liczba_i_kontur(self):
        self.assertEqual(len(self.CH), 34)
        w = [c["w"] for c in self.CH]
        self.assertGreaterEqual(min(w), 0.25 - 1e-9)
        self.assertLessEqual(max(w), 0.30 + 1e-9)
        self.assertAlmostEqual(N.KONTUR_KRYCIE, 0.70)
        self.assertTrue(np.all(N.KONTUR > 0.1), "kontur ciemny, ale nie czarny")

    def test_deterministyczny(self):
        a, b = N.chmury(29), N.chmury(29)
        for x, y in zip(a, b):
            self.assertTrue(np.allclose(x["c"], y["c"]))
            self.assertEqual(x["kleby"], y["kleby"])

    def test_plaszczyzna_chmury(self):
        for c in self.CH:
            self.assertAlmostEqual(float(np.linalg.norm(c["b"])), 1.0, places=5)
            self.assertAlmostEqual(float(c["t"] @ c["b"]), 0.0, places=5)
            self.assertAlmostEqual(float(c["c"] @ c["b"]), 0.0, places=5)
            self.assertAlmostEqual(float(c["t"][1]), 0.0, places=6)      # spód poziomy
            self.assertGreater(float(c["b"][1]), 0.0)                    # „góra” chmury w górę

    def test_bez_szwow(self):
        bok = 96
        S = {n: np.asarray(N.sciana(bok, n, self.CH), np.float32) for n in ("Ft", "Rt", "Bk", "Lf")}
        # prawy brzeg ściany = lewy brzeg następnej (ten sam kierunek na krawędzi sześcianu)
        for a, b in (("Ft", "Rt"), ("Rt", "Bk"), ("Bk", "Lf"), ("Lf", "Ft")):
            roznica = float(np.mean(np.abs(S[a][:, -1] - S[b][:, 0])))
            self.assertLess(roznica, 6.0, "%s→%s: średnia różnica %.1f" % (a, b, roznica))

    def test_styki_jak_w_robloksie(self):
        """5.12 (Karol: „jak patrzę do góry, chmury są lekko przecięte”): sześcian złożony tak jak w Robloxie
        (STYKI_ROBLOX, zmierzone na domyślnym niebie Robloxa) — obraz kierunków (kolor = kierunek) zgadza się na
        wszystkich 12 krawędziach; obrócona ściana górna, zamienione boki albo odbita ściana są wykrywane."""
        kier = {n: N._kierunki(64, n) * 127.5 + 127.5 for n in N.MAPA}
        for opis, styk, _w in N.styki(kier):
            self.assertLess(styk, 3.0, opis)
        for nazwa, zle in (("Up obrócona o 90° (stan sprzed 5.12)", dict(kier, Up=np.rot90(kier["Up"], -1))),
                           ("Dn obrócona o 90°", dict(kier, Dn=np.rot90(kier["Dn"], 1))),
                           ("Lf i Rt zamienione", dict(kier, Lf=kier["Rt"], Rt=kier["Lf"])),
                           ("Ft odbita", dict(kier, Ft=kier["Ft"][:, ::-1]))):
            self.assertGreater(max(s for _o, s, _w in N.styki(zle)), 40.0, nazwa)

    def test_chmury_ciagle_na_krawedziach(self):
        """Prawdziwe ściany z chmurami: skok koloru na każdym styku ścian nie większy niż skok między sąsiednimi
        wierszami tej samej ściany (przecięta chmura daje skok 6–13 razy większy)."""
        S = {n: np.asarray(N.sciana(128, n, self.CH), np.float32) for n in N.MAPA}

        def przeciete(obrazy):
            return [(o, s, w) for o, s, w in N.styki(obrazy) if s > 1.5 * w + 1.0]

        self.assertEqual(przeciete(S), [])
        zle = przeciete(dict(S, Up=np.rot90(S["Up"], -1)))           # ściana górna jak przed 5.12
        self.assertGreaterEqual(len(zle), 3, "test musi wykrywać chmury przecięte na krawędzi ściany górnej")

    def test_chmury_nad_horyzontem(self):
        for c in self.CH:
            self.assertGreaterEqual(c["el0"], 1.0)
            self.assertLess(c["el0"] + c["H"], 60.0)


class Klient(unittest.TestCase):
    def test_kontrola_ok(self):
        self.assertEqual(ZB.sprawdz_luau(klient(), "KlientNieba", LM), [])

    def test_zepsute_wykryte(self):
        t = klient()
        bez_straznika = t.replace('if not game:GetService("RunService"):IsStudio() then\n\treturn\nend\n', "", 1)
        self.assertTrue(ZB.sprawdz_luau(bez_straznika, "x", LM))
        inna_wlasciwosc = t.replace("klatki += 1", "klatki += 1\n\tLighting.Brightness = 2", 1)
        self.assertTrue(any("Brightness" in b for b in ZB.sprawdz_luau(inna_wlasciwosc, "x", LM)))
        siec = t.replace("klatki += 1", "klatki += 1\n\tkontener.Zdarzenie:FireServer()", 1)
        self.assertTrue(ZB.sprawdz_luau(siec, "x", LM))

    def test_wydanie(self):
        tekst, opis = ZB.PUB.wydanie_zrodla(klient(), "KlientNieba", ZB.PUB.haczyki_testowe("niebo"))
        self.assertEqual(opis["straznik"], 1)
        self.assertEqual(opis["bloki"], 2)
        kod = ZB.PUB.bez_komentarzy(tekst)
        self.assertNotIn("IsStudio", kod)
        self.assertNotIn("SterowanieKlienta", kod)
        self.assertNotIn("sterowanie", kod)
        self.assertIn("SkyboxOrientation", kod)
        self.assertIn("Heartbeat", kod)
        if LM is not None:
            LM.Parser(tekst, "wydanie", LM.Interpreter()).program()

    def test_predkosc_domyslna_zgodna(self):
        m = re.search(r"DOMYSLNA_PREDKOSC = ([\d.]+)", klient())
        self.assertIsNotNone(m)
        self.assertAlmostEqual(float(m.group(1)), ZB.ATRYBUTY["StopniNaSekunde"])
        self.assertIn('"%s"' % ZB.NAZWA_NIEBA, klient())


class Studio(unittest.TestCase):
    def test_kod_parsuje_sie(self):
        if LM is None:
            self.skipTest("brak luau_mini")
        for nazwa, kod in ZB.wszystkie_kody().items():
            LM.Parser(ZB.NAGLOWEK_MIEJSCA.replace("__MIEJSCE__", "1") + kod, nazwa, LM.Interpreter()).program()

    def test_publikacja_json(self):
        wpis = ZB.PUB.wpis("niebo")
        self.assertEqual(wpis["kontenery"], [ZB.KONTENER])
        self.assertEqual(wpis["haczyki_testowe"], ["Sygnaly/SterowanieKlienta"])
        self.assertIn(("BindableFunction", "Sygnaly/SterowanieKlienta"), ZB.INNE)

    def test_sciany_wg_roblox(self):
        with open(ZB.REJESTR, encoding="utf-8") as f:
            rej = json.load(f)["obrazy"]
        nowe, _bledy = ZB.sciany_z_rejestru()
        self.assertEqual(set(nowe), {"SkyboxFt", "SkyboxBk", "SkyboxLf", "SkyboxRt", "SkyboxUp", "SkyboxDn"})
        self.assertEqual(nowe["SkyboxLf"], "rbxassetid://%s" % rej["Niebo_Rt"]["obraz"])
        self.assertEqual(nowe["SkyboxRt"], "rbxassetid://%s" % rej["Niebo_Lf"]["obraz"])
        for v in nowe.values():
            self.assertRegex(v, r"^rbxassetid://\d+$")
        kod = ZB.kod_scian(nowe)
        self.assertIn("ChangeHistoryService", kod)
        self.assertNotRegex(kod, r"\b(Brightness|ClockTime|Ambient|FogEnd|Atmosphere)\b")


class Pliki(unittest.TestCase):
    def test_bez_sciezek_lokalnych(self):
        wzor = re.compile(r"[A-Za-z]:[\\/]+Users[\\/]|/home/\w+|AppData[\\/]")
        for p in glob.glob(os.path.join(PAKIET, "**", "*"), recursive=True):
            if os.path.isfile(p) and os.path.splitext(p)[1] in (".py", ".luau", ".json", ".md"):
                with open(p, encoding="utf-8") as f:
                    self.assertIsNone(wzor.search(f.read()), os.path.relpath(p, REPO))


if __name__ == "__main__":
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    unittest.main(verbosity=1)
