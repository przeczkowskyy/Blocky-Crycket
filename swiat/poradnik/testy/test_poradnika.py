# -*- coding: utf-8 -*-
"""Testy offline pakietu swiat/poradnik (bez Studio):  python -B swiat/poradnik/testy/test_poradnika.py

1. dane: generator deterministyczny i aktualny; kroki, przejścia i etapy spójne; napisy po angielsku i krótkie;
2. logika: LogikaPoradnika.luau w luau_mini zgodna z lustrem (przypadki wzorcowe, zepsuty przypadek wykryty, losowe
   wywołania); przebieg wszystkich kroków po kolei;
3. źródła Luau: parsują się, strażnik Studio, bez zakazanych wywołań, bez liczb świata i numerów kont, cudze instancje
   tylko czytane (SetAttribute tylko na kontenerze i graczu), Luau budowy zwraca tylko „konto ustawione: tak/nie”;
4. styki z innymi pakietami (tylko odczyt plików): wydatki kroków = źródła i cele wydatków kuźni, jajek i biżuterii
   (D-292: blokada „poradnik” w stanie gracza, Rybki na start = ceny z ustawień pakietów); dar ze źródła
   „Poradnik” w stanie gracza; atrybuty bramy i wskazówek; nazwy instancji i napisy okien Pawła, przyciski HUD;
5. wydanie (od 15.12.2026, D-280): pakiet na liście wydania (tools/publikacja_bc.json) z haczykami prób, zbuduj.py
   --sucho i --sucho --publikacja przechodzą, w wersji do wydania bez numeru konta; kuźnia daje wydawalny sygnał
   Poradnik (stan, dar, bron), a poradnik nie woła jej haczyków testowych;
6. D-282 (Karol 15.12.2026, poradnik obowiązkowy): bez SKIP TUTORIAL (klient bez przycisku i bez "pomin", serwer nie
   przyjmuje pominięcia od klienta, w wersji do wydania nie ma ani haczyków prób, ani „pomin”); ciche zabezpieczenie —
   limity kroków, akcje (broń klasy z kuźni, pet z jajka) przez wydawalne sygnały innych pakietów, przebieg „wszystkie
   kroki same” w lustrze; plansza petów przy oknie liczona obok panelu okna;
7. poradnik v3 (Karol 2.01.2027, prowadzenie za rękę): numery kroków, zapisy z połowy v2, trasa biegu, dane biegu i przelotu,
   król przekazany przez bramę, krótka scenka i przelot Lasu w poradniku, lejek wejścia zna każdy krok.
"""
import copy
import json
import os
import random
import re
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
PAKIET = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(PAKIET))
for _s in (os.path.join(REPO, "tools", "walka"), PAKIET):
    if _s not in sys.path:
        sys.path.insert(0, _s)
import dane as DANE  # noqa: E402
import logika_poradnika as LP  # noqa: E402
import zbuduj as ZB  # noqa: E402

try:
    import luau_mini as LM  # noqa: E402
except Exception:  # noqa: BLE001
    LM = None

ZR = os.path.join(PAKIET, "zrodla")
D = DANE.dane_z_przypadkami()
SERWER, KLIENT, PROWADZENIE = "SerwerPoradnika.server.luau", "KlientPoradnika.client.luau", "Prowadzenie.luau"


def czytaj(*czesci):
    with open(os.path.join(*czesci), encoding="utf-8-sig") as f:
        return f.read().replace("\r\n", "\n")


def bez_komentarzy(t):
    t = re.sub(r"--\[=*\[.*?\]=*\]", "", t, flags=re.S)
    return re.sub(r"--[^\n]*", "", t)


def bez_napisow(t):
    return re.sub(r'"(?:[^"\\\n]|\\.)*"', '""', t)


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
        self.assertNotIn(b"\r", tresci[0])
        r = subprocess.run([sys.executable, "-B", skrypt, "--sprawdz"], capture_output=True)
        self.assertEqual(r.returncode, 0, r.stdout.decode("utf-8", "replace"))

    def test_1b_kroki_przejscia_i_etapy_spojne(self):
        kroki = D["kroki"]
        self.assertEqual(kroki[0], "krol")
        self.assertEqual(kroki[-2:], ["koniec", "gotowe"])
        # v3: numer na pasku rośnie co najwyżej o 1, a każdy krok przed pożegnaniem ma numer 1…widoczne
        nry = [D["numery"][k] for k in kroki[:-2]]
        self.assertEqual(nry[0], 1)
        self.assertEqual(nry[-1], D["widoczne"])
        self.assertTrue(all(b - a in (0, 1) for a, b in zip(nry, nry[1:])), nry)
        # zapisy graczy z połowy v2: stary krok, którego już nie ma → krok, który jest
        for stary, nowy in D["dawne"].items():
            self.assertNotIn(stary, kroki)
            self.assertIn(nowy, kroki)
            self.assertEqual(LP.z_profilu(D, {"v": 3, "krok": stary, "sek": 200})["krok"], nowy)
        # przejścia prowadzą krok po kroku przez całą listę (bez skoków wstecz)
        for i, k in enumerate(kroki[:-1]):
            self.assertIn(k, D["przejscia"], k)
            for z, n in D["przejscia"][k].items():
                self.assertEqual(n, kroki[i + 1], "%s --%s--> %s" % (k, z, n))
            self.assertIn(k, D["etapy"], k)
            e = D["etapy"][k]
            self.assertIn(e["koniec"]["zdarzenie"], D["przejscia"][k], k)
            self.assertIn(e["koniec"]["rodzaj"], ("atrybut_gracza", "atrybut_gracza_rosnie", "atrybut_gracza_zmiana",
                                                  "atrybut_gracza_wezly", "atrybut_kontenera", "walka", "pakiet",
                                                  "klient"), k)
            if e.get("cel"):
                self.assertIn(e["cel"], D["cele"], k)
        for k in D["okna"]["wskazowki"]:
            self.assertIn(k, kroki)
        # v3: druga walka zaraz po wykuciu (gracz ma poczuć nową broń), pet zakładany zaraz po jajku, drzewko po petach
        for a, b in (("kowal", "slime2"), ("jajko", "zagroda"), ("zagroda", "drzewko")):
            self.assertEqual(kroki.index(b), kroki.index(a) + 1)

    def test_1c_napisy_po_angielsku_i_krotkie(self):
        T = D["teksty"]
        wszystkie = []

        def zbierz(v):
            if isinstance(v, str):
                wszystkie.append(v)
            elif isinstance(v, dict):
                for x in v.values():
                    zbierz(x)
            elif isinstance(v, list):
                for x in v:
                    zbierz(x)
        zbierz(T)
        for reg in D["okna"]["wskazowki"].values():
            for r in reg:
                wszystkie.append(r["napis"])
        for kadr in D["przelot"]["kadry"]:
            wszystkie += [kadr["nazwa"], kadr["napis"]]
            self.assertLessEqual(len(kadr["napis"]), 42, "podpis budynku na telefonie: " + kadr["napis"])
        for s in wszystkie:
            self.assertRegex(s, r"^[A-Za-z0-9 !?.,'%/+-]+$", s)
            self.assertLessEqual(len(s), 72, s)
        for k in D["kroki"][:-2]:
            self.assertIn(k, T["cel"])
            self.assertLessEqual(len(T["cel"][k]), 26, "linijka celu na telefonie: " + T["cel"][k])

    def test_1d_polozenia_z_znacznikow_nie_recznie(self):
        for k, c in D["cele"].items():
            if c.get("znacznik"):
                self.assertIn("stoisko", c, k)
                self.assertIn("kier", c, k)
        for kadr in D["przelot"]["kadry"]:
            self.assertEqual(len(kadr["stoisko"]), 3, kadr["nazwa"])
            self.assertEqual(len(kadr["kier"]), 3, kadr["nazwa"])
        dane_py = bez_komentarzy(czytaj(PAKIET, "dane.py").replace("#", "--"))
        ust = bez_napisow(dane_py.split("USTAWIENIA = {", 1)[1].split("\n}\n", 1)[0])
        m = re.search(r"\b(9\d\d|1\d\d\d)\.\d", ust)  # współrzędne miasteczka i lasu (X 900–1999)
        self.assertIsNone(m, "liczba świata w USTAWIENIA: %s" % (m.group(0) if m else ""))


# ====================================================================================== 2. logika
@unittest.skipIf(LM is None, "brak tools/walka/luau_mini.py — Luau nie wykonany")
class TestLuau(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.it = LM.Interpreter()
        cls.L = cls.it.wykonaj(czytaj(ZR, "LogikaPoradnika.luau"), "LogikaPoradnika.luau")[0]
        cls.Dl = cls.it.wykonaj(czytaj(ZR, DANE.PLIK_LUAU), DANE.PLIK_LUAU)[0]

    def wolaj(self, nazwa, *argi):
        return self.it.wywolaj(self.L.get(nazwa), [LM.do_luau(a) if isinstance(a, (dict, list)) else
                                                    (float(a) if isinstance(a, (int, float)) and not isinstance(a, bool) else a)
                                                    for a in argi])

    def test_2a_przypadki_wzorcowe(self):
        ok, n, bledy = self.it.wywolaj(self.L.get("sprawdzPrzypadki"), [self.Dl])
        self.assertTrue(ok, LM.z_luau(bledy))
        self.assertEqual(int(n), len(D["przypadki"]))
        self.assertGreaterEqual(len(D["przypadki"]), 60)

    def test_2b_zepsuty_przypadek_wykryty(self):
        Dz = copy.deepcopy(D)
        Dz["przypadki"][0]["w"] = [True, "inne"]
        ok, _, bledy = self.wolaj("sprawdzPrzypadki", Dz)
        self.assertFalse(ok)

    def test_2c_losowe_wywolania_jak_lustro(self):
        los = random.Random(14)
        for _ in range(200):
            krok = los.choice(D["kroki"] + ["x", None])
            zd = los.choice(["wygrana", "wykucie", "wyklucie", "brama_otwarta", "pominiety", "plansza", "drzewko", "pozegnanie", None])
            w = self.wolaj("nastepny", D, krok, zd)
            self.assertEqual(w[0] if w else None, LP.nastepny(D, krok, zd), (krok, zd))
            war = {"sukces": los.choice([":ok:", None]), "ponow": los.choice([":pudlo:", None])}
            war = {k: v for k, v in war.items() if v}
            napis = los.choice(["Karol:a:ok:b", "Karol:a:pudlo:b", "Karolina:ok:", "Karol", None, "Karol:"])
            w = self.wolaj("koniecZAtrybutu", war, napis, "Karol")
            self.assertEqual(w[0] if w else None, LP.koniec_z_atrybutu(war, napis, "Karol"), (war, napis))

    def test_2d_caly_przebieg_po_kolei(self):
        st = LP.z_profilu(D, None)
        kroki = [st["krok"]]
        while st["krok"] != "gotowe":
            e = D["etapy"][st["krok"]]
            st["krok"] = LP.nastepny(D, st["krok"], e["koniec"]["zdarzenie"])
            kroki.append(st["krok"])
        self.assertEqual(kroki, D["kroki"])
        # zdarzenie nie w porę nic nie zmienia (np. wykucie przed wygraną ze slime'em)
        self.assertEqual(LP.nastepny(D, "slime", "wykucie"), "slime")
        self.assertEqual(LP.z_profilu(D, {"krok": "mag", "koniec": True}),
                         {"krok": "gotowe", "koniec": True, "pominiety": False, "dary": {}, "sek": 0, "samo": {}})
        # profil „pominiety” (SKIP z wersji 1365 — D-282: przycisku już nie ma): koniec i pominiety, dary zostają;
        # z profilu po pominięciu — krok „gotowe”, a poradnik nie wraca
        po = LP.pomin(D, {"krok": "jajko", "koniec": False, "pominiety": False, "dary": {"skladniki": True}})
        self.assertEqual(po, {"krok": "gotowe", "koniec": True, "pominiety": True, "dary": {"skladniki": True}, "sek": 0,
                              "samo": {}})
        self.assertEqual(LP.z_profilu(D, LP.do_profilu(D, po))["krok"], "gotowe")
        self.assertEqual(LP.czy_uruchomic(D, {"studio": False, "teraz": 1000, "nowy": False, "pominiety": True}),
                         [False, "pominiety"])
        # kto dostaje poradnik (D-280): nowy gracz tak, gracz z postępem bez wpisu nie, gracz w trakcie poradnika tak
        baza = {"studio": False, "teraz": 1000, "nowy": True, "poziom": 1, "wygrane": 0}
        self.assertEqual(LP.czy_uruchomic(D, baza), [True, "ok"])
        self.assertEqual(LP.czy_uruchomic(D, dict(baza, poziom=3)), [False, "weteran"])
        self.assertEqual(LP.czy_uruchomic(D, dict(baza, wygrane=2)), [False, "weteran"])
        self.assertEqual(LP.czy_uruchomic(D, dict(baza, nowy=False, poziom=3, wygrane=5)), [True, "ok"])
        self.assertEqual(LP.czy_uruchomic(D, dict(baza, pominiety=True)), [False, "pominiety"])
        self.assertEqual(LP.czy_uruchomic(D, dict(baza, proba_do=2000)), [False, "proba_gry"])
        # „od nowa” tylko w Studio i tylko dla konta z atrybutu
        self.assertEqual(LP.czy_uruchomic(D, dict(baza, koniec=True, od_nowa=True, user_id=5, dla=5)), [False, "ukonczony"])
        self.assertEqual(LP.czy_uruchomic(D, dict(baza, koniec=True, od_nowa=True, studio=True, user_id=5, dla=5)),
                         [True, "od_nowa"])


    def test_2f_trasa_biegu_za_krolem(self):
        """v3: kot biegnie osią Bramy Leśnej (między filarami, przez bramę z pni i furtkę płotu), a poza nią prosto;
        lustro = Luau."""
        B = D["bieg"]
        os_ = [100.0, -50.0]  # marker bramy w układzie próby
        konce = sorted(os_[0] + x for o in B["osie"] for x in o)
        self.assertEqual(konce, [os_[0] + x for o in B["osie"] for x in o], "odcinki osi rosnąco i rozłącznie")
        x1, x2 = konce[0], konce[-1]
        los = random.Random(33)
        for _ in range(150):
            a = [los.uniform(0, 300), los.uniform(-120, 20)]
            b = [los.uniform(0, 300), los.uniform(-120, 20)]
            p = LP.trasa_biegu(B, los.choice([os_, os_, os_, False]), a, b)
            self.assertEqual(p[-1], b)
            self.assertLessEqual(len(p), 2 * len(B["osie"]) + 1)
            # punkty osi idą po kolei w stronę celu i nie wychodzą poza start i cel
            s = 1 if b[0] >= a[0] else -1
            xs = [q[0] * s for q in p[:-1]]
            self.assertEqual(xs, sorted(xs))
            self.assertTrue(all(a[0] * s - 1e-9 <= x <= b[0] * s + 1e-9 for x in xs), (a, b, p))
            w = self.wolaj("trasaBiegu", B, os_, a, b)
            p = LP.trasa_biegu(B, os_, a, b)
            self.assertEqual([[round(x, 6) for x in q] for q in LM.z_luau(w[0])], [[round(x, 6) for x in q] for q in p])
        for _ in range(60):
            # z miasteczka do Lasu i z powrotem: cały odcinek przy bramie na osi
            a = [los.uniform(x1 - 60, x1 - 1), los.uniform(-90, -10)]
            b = [los.uniform(x2 + 1, x2 + 90), los.uniform(-90, -10)]
            for skad, dokad in ((a, b), (b, a)):
                p = LP.trasa_biegu(B, os_, skad, dokad)
                self.assertEqual([q[1] for q in p[:-1]], [os_[1]] * len(konce), p)
                self.assertEqual(sorted(q[0] for q in p[:-1]), konce, p)
                w = self.wolaj("trasaBiegu", B, os_, skad, dokad)
                lua = LM.z_luau(w[0])
                self.assertEqual([[round(x, 6) for x in q] for q in lua], [[round(x, 6) for x in q] for q in p])
        # obie strony po tej samej stronie bramy → prosto
        self.assertEqual(LP.trasa_biegu(B, os_, [10.0, 0.0], [60.0, -80.0]), [[60.0, -80.0]])
        self.assertEqual(LP.trasa_biegu(B, os_, [x2 + 30, 0.0], [x2 + 5, -80.0]), [[x2 + 5, -80.0]])

    def test_2e_zabezpieczenie_kazdy_krok_konczy_sie_sam(self):
        """D-282: gracz, który nic nie robi, i tak przechodzi cały poradnik (każdy krok ma limit, czas zapisany
        w profilu przeżywa ponowne wejście, nowy krok liczy od zera)."""
        S = D["samo"]
        st = LP.z_profilu(D, None)
        kroki, czas = [st["krok"]], 0
        while st["krok"] != "gotowe":
            lim = LP.limit_kroku(D, st["krok"])
            self.assertGreater(lim, 0, st["krok"])
            self.assertFalse(LP.czy_samo(D, st["krok"], lim - 1))
            self.assertTrue(LP.czy_samo(D, st["krok"], lim))
            # ponowne wejście w połowie limitu: czas z profilu zostaje
            st["sek"] = lim / 2
            st = LP.z_profilu(D, LP.do_profilu(D, st))
            self.assertEqual(st["sek"], int(lim / 2))
            czas += lim
            st["samo"][st["krok"]] = True
            st["krok"] = LP.nastepny(D, st["krok"], D["etapy"][st["krok"]]["koniec"]["zdarzenie"])
            st["sek"] = 0
            kroki.append(st["krok"])
        self.assertEqual(kroki, D["kroki"])
        self.assertEqual(set(st["samo"]), set(D["kroki"][:-1]))
        self.assertLessEqual(czas, 75 * 60, "najdłuższy możliwy poradnik")
        self.assertEqual(LP.limit_kroku(D, "gotowe"), 0)
        self.assertFalse(LP.czy_samo(D, "gotowe", 10 ** 6))
        # limit ok. 5–6 min (dłuższy dla walki), akcje tylko dla kroków z darem i tylko znane
        self.assertTrue(300 <= S["limit_s"] <= 360, S["limit_s"])
        for k, v in S["limity"].items():
            self.assertIn(k, D["przejscia"])
            self.assertGreaterEqual(v, S["limit_s"])
        self.assertEqual(S["akcje"], {"kowal": "bron", "jajko": "jajko"})
        self.assertLess(S["zapis_s"], S["limit_s"] / 4)
        # Luau: to samo co lustro dla losowych czasów
        los = random.Random(282)
        for _ in range(120):
            krok = los.choice(D["kroki"] + ["x", None])
            sek = los.choice([0, 1, S["limit_s"] - 1, S["limit_s"], 449, 450, 10 ** 6, -5, None, "x"])
            w = self.wolaj("czySamo", D, krok, sek)
            self.assertEqual(bool(w[0]) if w else False, LP.czy_samo(D, krok, sek), (krok, sek))


# ====================================================================================== 3. źródła
class TestZrodel(unittest.TestCase):
    PLIKI = ("DanePoradnika.luau", "LogikaPoradnika.luau", SERWER, KLIENT, PROWADZENIE)

    def test_3a_parsuja_sie(self):
        if LM is None:
            self.skipTest("brak luau_mini")
        for plik in self.PLIKI:
            LM.Parser(czytaj(ZR, plik), plik, LM.Interpreter()).program()
        for nazwa, kod in ZB.wszystkie_kody(D).items():
            LM.Parser(ZB.NAGLOWEK + kod, nazwa, LM.Interpreter()).program()

    def test_3b_straznik_i_zakazane(self):
        for plik in (SERWER, KLIENT):
            kod = bez_komentarzy(czytaj(ZR, plik)).lstrip()
            self.assertTrue(kod.startswith('if not game:GetService("RunService"):IsStudio() then'), plik)
        self.assertIn("script.Parent:Destroy()", bez_komentarzy(czytaj(ZR, SERWER)))
        for plik in self.PLIKI:
            kod = bez_komentarzy(czytaj(ZR, plik))
            for z in ("loadstring", "getfenv", "setfenv", "InvokeClient", "Lighting", "DataStoreService",
                      "MarketplaceService", "TeleportService", "HttpService:Get", "PostAsync"):
                self.assertNotIn(z, kod, "%s: %s" % (plik, z))
            self.assertNotRegex(kod, r"(?<![\w.:])(wait|spawn|delay)\(", plik)

    def test_3c_bez_liczb_swiata_i_numerow_kont(self):
        for plik in (SERWER, KLIENT, PROWADZENIE, "LogikaPoradnika.luau"):
            kod = bez_napisow(bez_komentarzy(czytaj(ZR, plik)))
            for m in re.finditer(r"(?<![\w.])(\d+\.?\d*)(?![\w.])", kod):
                self.assertLess(float(m.group(1)), 1000.0, "%s: liczba %s" % (plik, m.group(1)))
        for nazwa in os.listdir(ZR) + ["dane.py", "zbuduj.py", "logika_poradnika.py"]:
            sciezka = os.path.join(ZR, nazwa) if os.path.isfile(os.path.join(ZR, nazwa)) else os.path.join(PAKIET, nazwa)
            if nazwa.startswith("DanePoradnika"):
                continue  # dane mają skrót (hex) i przypadki z małymi liczbami
            tekst = czytaj(sciezka).replace(str(ZB.MIEJSCE), "")  # numer miejsca gry jest jawny (jak w innych pakietach)
            m = re.search(r"(?<![\w.])\d{7,}(?![\w.])", tekst)
            self.assertIsNone(m, "długa liczba (numer konta?) w " + nazwa)

    def test_3d_cudze_instancje_tylko_czytane(self):
        s = bez_komentarzy(czytaj(ZR, SERWER))
        self.assertEqual(set(re.findall(r"([\w.]+):Destroy\(\)", s)), {"script.Parent"})
        for m in re.finditer(r"([\w.]+):SetAttribute\(", s):
            self.assertIn(m.group(1), ("kontener", "gracz"), m.group(0))
        k = bez_komentarzy(czytaj(ZR, KLIENT))
        for m in re.finditer(r"([\w.]+):SetAttribute\(", k):
            self.assertEqual(m.group(1), "kontener", m.group(0))
        self.assertNotIn("FireAllClients", s)
        # klient nie zmienia cudzych przycisków (strzałki i ramki są jego własne)
        self.assertNotRegex(k, r"\bb\.(Visible|Position|Size|Text|Image)\s*=[^=]")
        for z in set(re.findall(r'FireServer\("(\w+)"', k)):
            self.assertIn(z, ("gotowy", "plansza", "pozegnanie", "skok"), z)

    def test_3h_prowadzenie_oddaje_sterowanie_i_kamere(self):
        """v3: moduł biegu działa tylko u gracza, niczego nie wysyła, a sterowanie, kamerę i prędkość oddaje w każdym wyjściu."""
        p = bez_komentarzy(czytaj(ZR, PROWADZENIE))
        k = bez_komentarzy(czytaj(ZR, KLIENT))
        for z in ("FireServer", "InvokeServer", "SetAttribute", "Teleport", "PivotTo"):
            self.assertNotIn(z, p, z)
        for f in set(re.findall(r"Prowadzenie\.(\w+)\(", k)) | {"bieg", "przelot", "podejdz", "samKrol"}:
            self.assertIn("function M.%s(" % f, p, f)
            self.assertRegex(k, r"Prowadzenie\.%s\b" % f, f)
        bieg = p.split("function M.bieg(", 1)[1].split("\nend\n", 1)[0]
        self.assertEqual(bieg.count("M.zajmij()"), 1)
        po = bieg[bieg.index("stan.koniec = true"):]
        for z in ("oddaj()", "kamera.utnij()", "kamera.koniec()", "hum.WalkSpeed = predkosc"):
            self.assertIn(z, po, z)
        przelot = p.split("function M.przelot(", 1)[1].split("\nend\n", 1)[0]
        po = przelot[przelot.index("if not ok then"):]
        for z in ("oddaj()", "UnbindFromRenderStep", "pokazEkrany()", "Enum.CameraType.Custom", "o.zaslon(1"):
            self.assertIn(z, po, z)
        ekrany = p.split("function M.schowajEkrany(", 1)[1].split("\nend\n", 1)[0]
        self.assertIn("g.Enabled = true", ekrany)
        # ekran, który jego skrypt sam włącza (AUTO), zostaje schowany do końca biegu, a potem nikt go już nie pilnuje
        self.assertIn(":Disconnect()", ekrany.split("return function()", 1)[1])
        for z in ("}, D.pilnowane_ekrany)", "if k.model.Parent ~= gdzie then", "k.model:Destroy()"):
            self.assertIn(z, k, z)
        klienci = "".join(czytaj(REPO, "src", "client", n) for n in os.listdir(os.path.join(REPO, "src", "client")) if n.endswith(".luau"))
        for n in D["pilnowane_ekrany"]:
            self.assertRegex(klienci, r'\.Name = "%s"|Name = "%s"' % (n, n), n)
        # bieg w kliencie: ekrany gry i pasy wracają zawsze po biegu (także po błędzie), a HUD dopiero po walce albo scence
        pr = k.split("local function prowadz()", 1)[1].split("\nend\n", 1)[0]
        po = pr[pr.index("pcall(Prowadzenie.bieg, o)"):]
        for z in ("wysunPasy(false)", "pokazEkrany()", "while ekran(W.ekran)", "prowadzi = nil"):
            self.assertIn(z, po, z)
        # karta wyniku (NEW!, OK) liczy się jak otwarte okno — król czeka, aż gracz ją zamknie; nazwy z okna kuźni
        self.assertIn("or kartaWyniku(g)", k)
        kuznia = czytaj(REPO, "src", "client", "OknoKuzniClient.client.luau")
        karta = czytaj(REPO, "src", "client", "OknaLosowania.luau")
        self.assertIn('local scena = new("Frame", { Name = "%s"' % D["okna"]["warstwa_karty"], kuznia)
        self.assertIn('M.zielonyGuzik(card, "OK", { Name = "%s"' % D["okna"]["guzik_karty"], karta)
        # bieg nie rusza w scence, przy oknie ani w walce; w walce i przy wyborze klasy od razu się kończy
        self.assertIn("if biegCzeka and spokoj() then prowadz else pilnujPostoju", k)
        for z in ("ekran(W.ekran) ~= nil", 'ekran("ClassSelect") ~= nil', "FindFirstChild(D.brama.kino) ~= nil"):
            self.assertIn(z, k.split("przerwij = function()", 2)[2].split("end,", 1)[0], z)

    def test_3f_bez_skip_tutorial(self):
        """D-282: przycisku SKIP i okna potwierdzenia nie ma, klient nie wysyła "pomin", serwer go nie przyjmuje;
        stan „pominiety” robi tylko haczyk prób (blok -- @proby, w wydaniu wycięty)."""
        k = bez_komentarzy(czytaj(ZR, KLIENT))
        for z in ("pominGuzik", "pominTlo", "PominOkno", "SKIP", '"pomin"', "T.pomin", "U.pomin", "okno_pomin"):
            self.assertNotIn(z, k, z)
        T, U = D["teksty"], D["ui"]
        for klucz in list(T) + list(U):
            self.assertFalse(klucz.startswith("pomin"), klucz)
        self.assertNotIn("SKIP", json.dumps(T, ensure_ascii=False).upper())
        s = bez_komentarzy(czytaj(ZR, SERWER))
        zdarzenia = s.split("zdarzenia.OnServerEvent:Connect", 1)[1].split("\nend)", 1)[0]
        self.assertNotIn("pomin", zdarzenia)
        # w wersji do wydania (wycięte bloki prób) nie ma ani haczyków prób, ani pominięcia
        PUB = ZB.PUB
        for plik in (SERWER, KLIENT):
            tekst, _ = PUB.wydanie_zrodla(czytaj(ZR, plik), plik, PUB.haczyki_testowe("poradnik"), skladnia=False)
            kod = bez_komentarzy(tekst)
            self.assertNotIn("SterowanieProby", kod, plik)
            self.assertNotIn("IsStudio() then", kod, plik)  # strażnik Studio zdjęty
            self.assertNotIn('"czas"', kod, plik)
            self.assertNotIn("pomin", kod.replace("pominiety", "").replace("pominięty", ""), plik)

    def test_3g_zabezpieczenie_w_serwerze(self):
        s = bez_komentarzy(czytaj(ZR, SERWER))
        for akcja in set(D["samo"]["akcje"].values()):
            self.assertIn("function SAMO.%s(" % akcja, s, akcja)
        self.assertIn("L.czySamo(D, w.st.krok, w.st.sek)", s)
        self.assertIn("w.st.sek = 0", s.split("local function ustawKrok", 1)[1].split("\nend\n", 1)[0])
        # dar najwyżej raz: flaga w profilu zapisana przed wywołaniem cudzego sygnału
        for akcja, flaga in (("jajko", "jajko"),):
            cialo = s.split("function SAMO.%s(" % akcja, 1)[1].split("\nend\n", 1)[0]
            self.assertLess(cialo.index("w.st.dary.%s = true" % flaga), cialo.index("wolaj(f"), akcja)
        # Karol 17.12.2026: zagroda bez planszy kart — kursor w oknie petów (D.pokaz), znak „!” zamiast strzałki nad
        # celem, obwódka celu walki (Highlight); bez planszy w danych i w kliencie
        k = bez_komentarzy(czytaj(ZR, KLIENT))
        self.assertNotIn("plansza", json.dumps(D["teksty"]))
        self.assertNotIn("plansza_auto", D)
        self.assertNotIn("ulozPlansze", k)
        self.assertNotIn("stronaPlanszy", k)
        self.assertTrue(D["etapy"]["zagroda"].get("pokaz"))
        self.assertIs(D["etapy"]["zagroda"].get("swiat"), False)
        # Paweł 22.12.2026 (uwaga Karola): peta zakłada gracz; kto nie zdążył, dostaje go po kroku od serwera
        self.assertEqual(D["etapy"]["zagroda"]["potem"], "zaloz_peta")
        self.assertIn("function PO.zaloz_peta(", s)
        self.assertGreaterEqual(D["pokaz"]["maks_s"], 30)
        self.assertEqual(D["etapy"]["zagroda"]["koniec"]["zdarzenie"], "plansza")
        self.assertIn('zdarzenia:FireServer("plansza")', k)
        self.assertIn('Highlight', k)
        # v3: obwódkę dostaje cel każdej walki poradnika
        self.assertEqual(D["teksty"]["znak_obrys"], [x for x in D["kroki"][:-1] if D["etapy"][x]["koniec"]["rodzaj"] == "walka"])
        self.assertIn("krol", D["teksty"]["znak_bez"])
        self.assertEqual(D["teksty"]["znak"], "!")
        self.assertNotIn("Strzalka", k.split("local znacznik = ", 1)[1].split("local function iskry", 1)[0])
        self.assertRegex(D["pokaz"]["kursor"], r"^rbxassetid://\d+$")
        self.assertEqual(D["okna"]["wskazowki"]["zagroda"], [{"okno": "", "szukaj": {"hud": "Pets"}, "napis": "OPEN PETS"}])


# ====================================================================================== 4. styki z innymi pakietami

    def test_3e_budowa_nie_wypisuje_numeru_konta(self):
        kod = ZB.wszystkie_kody(D)["start"]
        self.assertIn("StudioService", kod)
        self.assertIn('"tak"', kod)
        zwroty = [w for w in kod.split("\n") if w.strip().startswith("return")]
        for w in zwroty:
            self.assertNotIn("konto ..", w)
            self.assertNotIn("GetUserId", w)


class TestStykow(unittest.TestCase):
    def test_4a_wydatki_krokow_to_wydatki_innych_pakietow(self):
        stan = czytaj(REPO, "swiat", "stan_gracza", "zrodla", "DaneStanu.luau")
        kuz = czytaj(REPO, "swiat", "kuznia", "zrodla", "DaneKuzni.luau")
        pety = czytaj(REPO, "swiat", "pety_proba", "zrodla", "SerwerPetow.server.luau")
        for k, e in D["etapy"].items():
            self.assertNotIn("bon", e, k)  # D-292: nic za darmo
            b = e.get("wydatek")
            if not b:
                continue
            self.assertIn('"%s"' % b["zrodlo"], stan, k)
        self.assertIn('celWykucia = "wykucie"', kuz)
        self.assertIn("zrodlo = D.kontener, cel = j.id", pety)
        self.assertIn('"Poradnik"', stan)  # dar Diamentów: źródło nagród stanu gracza
        ss = czytaj(REPO, "swiat", "stan_gracza", "zrodla", "SerwerStanu.server.luau")
        self.assertIn('polecenie == "poradnik"', ss)
        serw = bez_komentarzy(czytaj(ZR, SERWER))
        self.assertIn('"poradnik", gracz, { wolno = wolno }', serw)
        self.assertIn('"poradnik", gracz, nil', serw)
        self.assertNotIn('"bon"', serw)
        # dymek odmowy: ten sam atrybut gracza w stanie gracza i w poradniku
        dst = czytaj(REPO, "swiat", "stan_gracza", "zrodla", "DaneStanu.luau")
        self.assertIn('atrybut_odmowy = "%s"' % D["odmowa"]["atrybut"], dst)
        for rodzaj in ("wydatek", "sprzedaz"):
            self.assertIn(rodzaj, D["teksty"]["odmowa"])

    def test_4a2_rybki_na_start_to_ceny_krokow(self):
        # D-292 (Karol 16.12: „Gracz dostaje na start tyle Rybek, ile wymagają kroki poradnika”) — ceny pierwszej krainy
        kuz = json.loads(czytaj(REPO, "swiat", "kuznia", "ustawienia.json"))
        pet = json.loads(czytaj(REPO, "swiat", "pety_proba", "ustawienia.json"))
        R = D["rybki"]
        N = R["na_start"]
        self.assertEqual(N["kowal"], kuz["koszty"]["wykucie"]["las"])
        self.assertEqual(set(N), {k for k, e in D["etapy"].items() if e.get("wydatek")}, "Rybki tylko na kroki poradnika")
        jajko = [j for j in pet["jajka"] if j["id"] == D["etapy"]["jajko"]["wydatek"]["cel"]][0]
        self.assertEqual(jajko["cena"]["tryb"], "stala")
        self.assertEqual(N["jajko"], jajko["cena"]["stala"])
        # każdy krok z wydatkiem ma swoją pozycję w Rybkach na start
        for k, e in D["etapy"].items():
            if e.get("wydatek"):
                self.assertIn(k, N, k)
        self.assertEqual(R["po_kroku"], D["kroki"][0])
        serw = bez_komentarzy(czytaj(ZR, SERWER))
        self.assertIn("w.st.dary.rybki", serw)
        self.assertIn('"nagroda", { rybki = suma }', serw)
        kl = czytaj(ZR, KLIENT)
        self.assertIn("T.rybki_tytul", kl)
        for t in ("za_darmo", "dalej", "rozumiem"):
            self.assertNotIn(t, D["teksty"], t)
        tekst = json.dumps(D["teksty"]) + json.dumps(D["okna"])
        self.assertNotIn("FREE", tekst.upper().replace("FREEZ", ""))

    def test_4a3_po_poradniku_od_zera(self):
        # D-330 (Karol 23.12.2026): po poradniku 0 Rybek, 0 Diamentów i żadnego questa do odebrania
        Z = D["po_poradniku"]
        serw = bez_komentarzy(czytaj(ZR, SERWER))
        self.assertIn('polecenie == "%s"' % Z["polecenie"], czytaj(REPO, "swiat", "stan_gracza", "zrodla", "SerwerStanu.server.luau"))
        koniec = serw[serw.index("if w.st.koniec then"):]
        self.assertLess(koniec.index("wyzerujWaluty(gracz, w)"), koniec.index("gracz:SetAttribute(A.trwa, false)"),
                        "zerowanie przed końcem poradnika")
        # tylko nowy gracz: poradnik w toku ze starszej wersji i prawdziwy zapis konta w Studio bez zerowania
        self.assertIn("if wpis == nil and (not odZera or", serw)
        # Diamenty za Robuxy: ten sam pakiet i pole co w sklepie, doliczane przy każdym z trzech źródeł
        sk = czytaj(REPO, "src", "server", "SklepRobux.server.luau")
        self.assertIn('local PAKIET = "%s"' % Z["sklep"], sk)
        self.assertIn("pakiet.%s = (tonumber(pakiet.%s) or 0) + ile" % (Z["kupione"], Z["kupione"]), sk)
        self.assertEqual(sk.count("doliczKupione(") - 1, sk.count("dodajGemy(") - 1, "każde dane Diamenty są policzone")
        # questy: w poradniku bez postępu i bez odbierania, więc wskazówka nie prowadzi na CLAIM
        q = czytaj(REPO, "src", "server", "Questy.server.luau")
        self.assertIn('gracz:GetAttribute("%s") == true' % D["atrybuty"]["trwa"], q)
        self.assertIn("or wPoradniku(gracz) then", q)
        self.assertIn("elseif wPoradniku(gracz) then", q)

    def test_4b_atrybuty_kontenerow_i_sygnaly(self):
        kuz = czytaj(REPO, "swiat", "kuznia", "zrodla", "SerwerKuzni.server.luau")
        for e in D["etapy"].values():
            k = e["koniec"]
            if k["rodzaj"] == "atrybut_kontenera":
                self.assertEqual(k["kontener"], "Kuznia")
                self.assertIn('SetAttribute("%s", string.format("%%s:' % k["atrybut"], kuz, k["atrybut"])
        # D-280: wydawalny sygnał kuźni (plik Pawła) zamiast haczyków testowych
        self.assertIn('sygnalPoradnika.Name = "%s"' % D["kuznia"]["sygnal"], kuz)
        for pol in ('polecenie == "stan"', 'polecenie == "dar"', 'polecenie == "%s"' % D["samo"]["kuznia"]):
            self.assertIn(pol, kuz[kuz.index("sygnalPoradnika.OnInvoke"):], pol)
        # D-282: broń dla poradnika tylko z PoradnikTrwa, nic przy broni w ręku, wykucie tą samą drogą co okno
        bron = kuz.split("local function bronDlaPoradnika", 1)[1].split("\nend\n", 1)[0]
        for kawalek in ("GetAttribute(ATR_PORADNIKA) ~= true", "bezBroniWReku(gracz, st)", "juz = true",
                        "zalozSamo(gracz, st, e.uid)", "pcall(wykuj, gracz, st, kraina, SLOT_BRONI, wsad, nil)", "zwolnij(gracz, st)"):
            self.assertIn(kawalek, bron, kawalek)
        # pety: wydawalny haczyk gry (nie testowy) z tymi poleceniami
        P = json.loads(czytaj(REPO, "tools", "publikacja_bc.json"))
        wpisy = {p["pakiet"]: p for p in P["pakiety"]}
        self.assertIn("Sygnaly/%s" % D["pety"]["sygnal"], wpisy["pety_proba"]["haczyki_gry"])
        self.assertNotIn("Sygnaly/%s" % D["pety"]["sygnal"], wpisy["pety_proba"]["haczyki_testowe"])
        pety = czytaj(REPO, "swiat", "pety_proba", "zrodla", "SerwerPetow.server.luau")
        self.assertIn('if polecenie == "%s" then' % D["pety"]["kup"], pety)
        self.assertIn('"%s"' % D["etapy"]["jajko"]["wydatek"]["cel"], czytaj(REPO, "swiat", "pety_proba", "zrodla", "DanePetow.luau")
                      if os.path.exists(os.path.join(REPO, "swiat", "pety_proba", "zrodla", "DanePetow.luau")) else pety)
        self.assertIn('local ATR_PORADNIKA = "%s"' % D["atrybuty"]["trwa"], kuz)
        self.assertIn("pierwszaBron and D.przedmioty[e.id].slot == SLOT_BRONI", kuz)
        serw = bez_komentarzy(czytaj(ZR, SERWER))
        for h in ("daj_skladniki", "daj_tokeny", "wykuj_ziarno", '"zaloz"'):
            self.assertNotIn(h, serw, h)
        brama = czytaj(REPO, "swiat", "brama_klodka", "dane.py")
        self.assertIn('"atrybut_gracza": "%s"' % D["atrybuty"]["brama_od_nowa"], brama)
        wsk = json.loads(czytaj(REPO, "swiat", "wskazowki_gry", "ustawienia.json"))
        self.assertEqual(wsk["zrodla"]["atrybut_poradnika"], D["atrybuty"]["trwa"])
        drz = czytaj(REPO, "src", "shared", "SkillTreeData.luau")
        self.assertIn("SkillTreeData.%s = " % D["drzewko"]["koszt"], drz)
        self.assertIn('"%s"' % D["drzewko"]["wezel_startowy"], drz)
        # D-297 (Karol 17.12): krok drzewka = SKILL SLOT I + pierwsza umiejętność klasy; serwer drzewka sprzedaje w
        # poradniku tylko te węzły i daje je raz starym graczom (haczyk ServerStorage/<sterowanie> "<start>")
        Dd = D["drzewko"]
        self.assertIn("SkillTreeData.%s = {" % Dd["klasowe"], drz)
        self.assertIn('SkillTreeData.TUTORIAL_NODE = "%s"' % Dd["wezel_startowy"], drz)
        for klasa, wezel in (("Warrior", "Player_Slash"), ("Scout", "Player_Dive"), ("Mage", "Player_Fireball")):
            self.assertIn('%s = "%s"' % (klasa, wezel), drz, klasa)
        kd = D["etapy"]["drzewko"]["koniec"]
        self.assertEqual(kd["rodzaj"], "atrybut_gracza_wezly")
        self.assertEqual(kd["wezly"], [Dd["wezel_startowy"], "klasa"])
        sdrz = czytaj(REPO, "src", "server", "SkillTree.server.luau")
        self.assertIn('local ATR_PORADNIKA = "%s"' % D["atrybuty"]["trwa"], sdrz)
        self.assertIn('"%s"' % Dd["sterowanie"], sdrz)
        self.assertIn('polecenie == "%s"' % Dd["start"], sdrz)
        self.assertIn("FIRST_CLASS_SKILL", czytaj(REPO, "src", "server", "SkillSloty.server.luau"))
        reg = D["okna"]["wskazowki"]["drzewko"]
        self.assertEqual([r.get("wezel") for r in reg[:2]], [Dd["wezel_startowy"], "klasa"])
        for r in reg[:2]:
            self.assertEqual(r["warunek"], "wezel_nie_kupiony")
            self.assertEqual(r["szukaj"]["wezel"], r["wezel"])
        kl = czytaj(ZR, "KlientPoradnika.client.luau")
        self.assertIn('R.warunek == "wezel_nie_kupiony"', kl)
        self.assertIn("elseif S.wezel then", kl)
        # druga runda 14.12: pierwsza broń (haczyki kuźni), łup kowala wstrzymany na czas poradnika
        self.assertIn('D.kuznia.sygnal', serw)
        kow = json.loads(czytaj(REPO, "swiat", "kowal_proba", "ustawienia.json"))
        self.assertEqual(kow["lup"]["wstrzymanie_atrybut"], D["atrybuty"]["trwa"])
        self.assertEqual({k: v for k, v in kow["podstawowe"].items() if not k.startswith("_")},
                         {"wojownik": [], "zwiadowca": [], "mag": []}, "start bez przedmiotów (Karol 14.12)")

    def test_4d_brama_oddaje_krola_a_las_nie_przerywa_biegu(self):
        """v3: w poradniku scenka bramy jest krótka i zostawia króla poradnikowi, przelot Lasu liczy się jako obejrzany,
        a lejek wejścia (Creator Hub) zna każdy krok."""
        br = json.loads(subprocess.run([sys.executable, "-B", "-c",
                                        "import sys, json; sys.path.insert(0, sys.argv[1]); import dane; print(json.dumps(dane.USTAWIENIA))",
                                        os.path.join(REPO, "swiat", "brama_klodka")], capture_output=True).stdout)
        self.assertEqual(br["poradnik"], {"trwa": D["atrybuty"]["trwa"], "oddany": D["brama"]["oddany"]})
        sc = br["scena"]
        self.assertGreaterEqual(sc["kontynuacja"]["koniec_krotka"], max(sc["wrota"][1], sc["znikanie"][1]),
                                "krótka scenka kończy się z otwartymi wrotami i bez szczątków na ziemi")
        kb = bez_komentarzy(czytaj(REPO, "swiat", "brama_klodka", "zrodla", "KlientBramy.client.luau"))
        kb = kb.split("local function scenkaKrola()", 1)[1]
        self.assertLess(kb.index("kontener:SetAttribute(D.poradnik.oddany, stan.krol.cf)"), kb.index("KR.usun(stan.krol)\n\t\tstan.krol = nil"),
                        "nowy król staje, zanim zniknie stary")
        k = bez_komentarzy(czytaj(ZR, KLIENT))
        self.assertIn("GetAttributeChangedSignal(D.brama.oddany)", k)
        cs = bez_komentarzy(czytaj(REPO, "swiat", "cutscenka_biomu", "zrodla", "SerwerCutscenki.server.luau"))
        self.assertIn('if gracz:GetAttribute("%s") == true then' % D["atrybuty"]["trwa"], cs)
        tel = bez_komentarzy(czytaj(REPO, "src", "server", "TelemetriaStart.server.luau"))
        mapa = dict(re.findall(r"(\w+) = (\d+)", tel.split("local PO_SAMOUCZKU", 1)[1].split("}", 2)[1]))
        self.assertEqual(set(mapa), set(D["kroki"][1:]), "lejek zna dokładnie kroki poradnika po królu")
        nry = [int(mapa[x]) for x in D["kroki"][1:]]
        self.assertEqual(nry, sorted(set(nry)))
        # pokonany potwór jest przez chwilę schowany — poradnik czyta ten sam atrybut co pakiet potworów
        self.assertIn('S.ATRYBUT_POKONANY = "%s"' % D["walka"]["pokonany"], czytaj(REPO, "swiat", "las_potwory", "zrodla", "Stale.luau"))

    def test_4e_walki_poradnika_maja_dobry_przebieg(self):
        """v3: w krokach z walką serwer potworów wybiera jeden z kilku przebiegów (Stale.WALKI_PORADNIKA): pierwsza walka
        spokojna, druga krótsza; poza tymi krokami, ze Strażnikiem i w AUTO — jeden rzut."""
        st = czytaj(REPO, "swiat", "las_potwory", "zrodla", "Stale.luau")
        blok = st.split("S.WALKI_PORADNIKA = {", 1)[1].split("\n}", 1)[0]
        walki = {k: (int(n), float(c), float(z)) for k, n, c, z in
                 re.findall(r"(\w+) = \{ proby = (\d+), czas = ([\d.]+), zycie = ([\d.]+) \}", blok)}
        self.assertEqual(set(walki), {k for k, e in D["etapy"].items() if e.get("koniec", {}).get("rodzaj") == "walka"}, "każda walka poradnika i nic więcej")
        self.assertLess(walki["slime2"][1], walki["slime"][1], "druga walka krótsza")
        for k, (n, _c, z) in walki.items():
            self.assertTrue(2 <= n <= 20 and 0.3 <= z <= 0.9, k)
        self.assertIn('S.ATRYBUT_PORADNIKA = "%s"' % D["atrybuty"]["trwa"], st)
        self.assertIn('S.ATRYBUT_KROKU_PORADNIKA = "%s"' % D["atrybuty"]["krok"], st)
        sp = bez_komentarzy(czytaj(REPO, "swiat", "las_potwory", "zrodla", "SerwerPotworow.server.luau"))
        plan = sp.split("local function planPoradnika(", 1)[1].split("\nend\n", 1)[0]
        self.assertIn("if auto or p.strefa.d.straznik == true or gracz:GetAttribute(Stale.ATRYBUT_PORADNIKA) ~= true then", plan)
        self.assertIn("for _ = 1, if plan then plan.proby else 1 do", sp)
        self.assertEqual(sp.count("Silnik.symuluj("), 1, "jedno miejsce liczenia walki")

    def test_4c_okna_pawla_maja_te_nazwy_i_napisy(self):
        src = {n: czytaj(REPO, "src", "client", n) for n in ("OknoKuzniClient.client.luau", "OknoUlepszania.luau",
                                                             "OknoEnchanteraClient.client.luau", "StronaBizuterii.luau",
                                                             "OknoPetowClient.client.luau", "SkillTreeClient.client.luau",
                                                             "CandyRama.luau", "OknoQuestowClient.client.luau",
                                                             "MistrzGier3DClient.client.luau")}
        wszystko = "\n".join(src.values()) + czytaj(REPO, "src", "gui", "OknoPetow.model.json") + czytaj(REPO, "src", "gui", "HUD.model.json")
        for reg in D["okna"]["wskazowki"].values():
            for r in reg:
                S = r["szukaj"]
                for pole in ("nazwa", "pierwszy_w", "dziecko", "hud"):
                    if S.get(pole):
                        m = re.match(r"^([A-Za-z]+)(\d+)$", S[pole])
                        # nazwy składane w kodzie: "X" .. ile (sakwy x1…x10)
                        wzor = r'"%s"|"%s" \.\. ' % (re.escape(S[pole]), re.escape(m.group(1))) if m else r'"%s"' % re.escape(S[pole])
                        self.assertRegex(wszystko, wzor, "%s: %s" % (pole, S[pole]))
                if S.get("tekst"):
                    self.assertIn('"%s"' % S["tekst"], wszystko, S["tekst"])
                if S.get("sciezka"):
                    for cz in S["sciezka"].split("/"):
                        if cz != D["kuznia"]["skladnik"]:
                            self.assertIn('"%s"' % cz, wszystko, cz)
                for pole in ("strona", "nie_strona"):
                    if r.get(pole):
                        self.assertIn('"%s"' % r[pole], wszystko, r[pole])
                if r.get("tekst"):
                    # napis z liczbami bywa składany w kodzie (string.format("TRACKED %d/%d", …))
                    wz = re.sub(r"\d+", "%d", r["tekst"])
                    self.assertTrue('"%s"' % r["tekst"] in wszystko or '"%s"' % wz in wszystko, r["tekst"])
        O = D["okna"]
        self.assertIn('"%s"' % O["holder"], wszystko)
        for n in O["zamknij"]:
            self.assertIn('"%s"' % n, wszystko, n)
        # okna z listy: ScreenGui o tej nazwie (Rojo src/gui albo nazwa nadana w kodzie klienta)
        for n in O["lista"]:
            self.assertTrue(os.path.exists(os.path.join(REPO, "src", "gui", n + ".model.json")) or '"%s"' % n in wszystko, n)
        self.assertIn('string.format("%d / %d  (min %d)"', src["OknoKuzniClient.client.luau"])
        self.assertIn('"%s" .. rd.nazwa' % O["rodzaj_kuzni"], src["OknoKuzniClient.client.luau"])
        self.assertIn('nazwa = "%s"' % O["rodzaj_broni"], czytaj(REPO, "src", "shared", "KuzniaDane.luau"))


# ====================================================================================== 5. wydanie
class TestWydania(unittest.TestCase):
    def test_5a_na_liscie_wydania(self):
        P = json.loads(czytaj(REPO, "tools", "publikacja_bc.json"))
        wpis = [p for p in P["pakiety"] if p["pakiet"] == "poradnik"]
        self.assertEqual(len(wpis), 1)
        self.assertNotIn("poradnik", P["poza_wydaniem"])
        pr = DANE.USTAWIENIA["proby"]
        self.assertEqual(sorted(wpis[0]["haczyki_testowe"]), sorted("Sygnaly/" + n for n in pr.values()))
        self.assertEqual(wpis[0]["zakazane_w_wydaniu"], {D["atrybuty"]["w_probie"]: True})
        self.assertNotIn("proby", D)  # nazwy haczyków prób nie trafiają do modułu danych

    def test_5b_zbuduj_sucho_i_publikacja(self):
        for argi in (["--sucho"], ["--sucho", "--publikacja"]):
            r = subprocess.run([sys.executable, "-B", os.path.join(PAKIET, "zbuduj.py")] + argi, capture_output=True)
            wyj = r.stdout.decode("utf-8", "replace")
            self.assertEqual(r.returncode, 0, wyj[-800:])
        self.assertIn("[wydanie] poradnik", wyj)
        self.assertTrue(wyj.strip().splitlines()[-1].startswith("sucho: OK"))
        kody = ZB.wszystkie_kody(D)
        self.assertNotIn("GetUserId", kody["atrybuty_wydanie"])
        self.assertIn('SetAttribute("%s", nil)' % D["atrybuty"]["konto"], kody["atrybuty_wydanie"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
