# -*- coding: utf-8 -*-
"""Testy pakietu „stan gracza” — bez Studio, bez sieci.

    python -B swiat/stan_gracza/testy/test_stanu.py        (unittest; kod 1 przy błędzie)

1. Dane: zrodla/DaneStanu.luau aktualny; liczby równe źródłom (tools/walka/wzorcowe.py, tempo.py, Statystyki.luau).
2. Klasy Pawła: src/shared/ClassData.luau (tylko odczyt) — id klas = klucze mapy, paski statystyk = rozkłady wzorcowe.
3. Lustro w Pythonie = tools/walka: krzywa (tempo.xp_do_nastepnego), rozdziel i opis bohatera (wzorcowe.postac z
   dodatkowymi punktami).
4. Luau w luau_mini = lustro: przypadki wzorcowe OK (zepsute wykryte), losowe wywołania wszystkich funkcji.
5. Silnik: opis bohatera z Luau przechodzi walidację silnika Luau (luau_mini) i daje ten sam wynik co silnik w
   Pythonie z postacią wzorcową.
6. Styk z innymi pakietami: nazwy Sygnaly w zbuduj.py = stałe w Stale.luau lasu, wywołania w SerwerPotworow i
   KlientPotworow, nazwy atrybutów Pawła, sygnał treningu, wiadomości klient–serwer, próby w Play z TestBohater.
7. Kontrola Luau pakietu (z wykryciem zepsutego pliku), zbuduj.py --sucho, brak ścieżek lokalnych.
8. PRAWDZIWY SerwerStanu.server.luau w luau_mini z atrapą Roblox (testy/atrapa_roblox.py): start, klasa, łup po walce,
   awans, „+” Pawła zostaje, "pokaz" od klienta, Gemy z drzewka, przegrana, zły łup, trening, wyłącznik statystyk.
9. PRAWDZIWY KlientStanu.client.luau w atrapie: "pokaz" przy włączeniu HUD, baner dopiero przy widocznym HUD.
"""
import json
import os
import random
import re
import subprocess
import sys
import unittest

TU = os.path.dirname(os.path.abspath(__file__))
PAKIET = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(PAKIET))
WALKA = os.path.join(REPO, "tools", "walka")
for _s in (PAKIET, WALKA):
    if _s not in sys.path:
        sys.path.insert(0, _s)
import dane as DANE  # noqa: E402
import logika_stanu as LS  # noqa: E402
import sprawdz_luau_stanu as SLS  # noqa: E402
import zbuduj as ZB  # noqa: E402
import silnik  # noqa: E402
import tempo  # noqa: E402
import wzorcowe  # noqa: E402

LM = SLS.luau_mini()
_, D = DANE.dane_z_przypadkami()
# doświadczenie potrzebne na 2., 3. i 4. poziom — testy biorą je z krzywej, żeby zmiana tempa gry ich nie psuła
XP1, XP2, XP3 = (LS.xp_do_nastepnego(D, L) for L in (1, 2, 3))


def czytaj(*czesci):
    with open(os.path.join(*czesci), encoding="utf-8-sig") as f:
        return f.read().replace("\r\n", "\n")


def bez_komentarzy(tekst):
    return SLS.SL.rozbierz(tekst)[0]


ZR = os.path.join(PAKIET, "zrodla")
SERWER = czytaj(ZR, "SerwerStanu.server.luau")
KLIENT = czytaj(ZR, "KlientStanu.client.luau")
LOGIKA = czytaj(ZR, "LogikaStanu.luau")
STALE_LASU = czytaj(REPO, "swiat", "las_potwory", "zrodla", "Stale.luau")
SERWER_LASU = czytaj(REPO, "swiat", "las_potwory", "zrodla", "SerwerPotworow.server.luau")
KLIENT_LASU = czytaj(REPO, "swiat", "las_potwory", "zrodla", "KlientPotworow.client.luau")


def klasy_pawla():
    """src/shared/ClassData.luau (Paweł, tylko odczyt) → [(id, [sześć liczb])] w kolejności z pliku."""
    cd = czytaj(REPO, "src", "shared", "ClassData.luau")
    return [(i, [int(x) for x in s.split(",")]) for i, s in re.findall(r'\{ id = "(\w+)".*?stats = \{ ([\d, ]+) \}', cd, re.S)]


# 17.11.2026 (commit Pawła bf5c933): profile klas w ClassData różne od wzorcowych — pytanie 56 czeka na ludzi. Serwer
# czyta ClassData (to, co gracz widzi na karcie klasy), więc scenariusze liczą oczekiwane statystyki z AKTUALNEGO
# ClassData; równość z wzorcem nie jest warunkiem (różnicę wypisuje test 2a, a serwer ostrzega — to nie błąd)
ROZKLADY_CD = {D["klasy_gracza"][i]: LS.rozklad_z_class_data(D, s)[0] for i, s in klasy_pawla()}
ROZNE_OD_WZORCA = [D["klasy_gracza"][i] for i, _s in klasy_pawla()
                   if ROZKLADY_CD[D["klasy_gracza"][i]] != wzorcowe.ROZKLADY[D["klasy_gracza"][i]]]
OSTRZEZENIE_ROZKLADOW = "rozkłady z ClassData różne od wzorcowych"


# 18.11.2026 (pytanie 56, odpowiedź Karola „b”): tryb rozkładów z danych — "wzorcowe" (walka według wzorca, ClassData
# tylko na karcie) albo "classdata"; scenariusze serwera liczą oczekiwania z rozkładów wybranego trybu (ROZKLADY_GRY)
# (zmienna środowiska STAN_ROZKLADY=classdata albo =wzorcowe: cała paczka scenariuszy w drugim trybie)
TRYB = os.environ.get("STAN_ROZKLADY") or D["rozklady_klas"]["tryb"]


def rozklady_trybu(tryb):
    return ROZKLADY_CD if tryb == "classdata" else {k: dict(D["rozklady"][k]) for k in D["klasy"]}


ROZKLADY_GRY = rozklady_trybu(TRYB)


def rozklady_z(n=3, tryb=None):
    """Atrybut RozkladyZ, jaki serwer stanu wpisze przy tym ClassData i trybie rozkładów."""
    if (tryb or TRYB) == "wzorcowe":
        if ROZNE_OD_WZORCA:
            return "wzorcowe (tools/walka); karta klasy pokazuje profil ClassData — inny dla: " + ", ".join(ROZNE_OD_WZORCA)
        return "wzorcowe (tools/walka)"
    if ROZNE_OD_WZORCA:
        return "ClassData (%d klas; INNE NIŻ WZORCOWE: %s)" % (n, ", ".join(ROZNE_OD_WZORCA))
    return "ClassData (%d klas)" % n


def bez_ostrzezenia_rozkladow(ostrzezenia):
    return [o for o in ostrzezenia if OSTRZEZENIE_ROZKLADOW not in o]


# ============================================================================================== 1. dane
class TestDanych(unittest.TestCase):
    def test_1a_plik_aktualny(self):
        ok, _ = DANE.aktualny()
        self.assertTrue(ok, "uruchom python -B swiat/stan_gracza/dane.py")

    def test_1b_liczby_ze_zrodel(self):
        self.assertEqual(D["krzywa"], {"a": tempo.DOMYSLNE_A, "b": tempo.DOMYSLNE_B})
        self.assertEqual(D["pula"], {"baza": wzorcowe.PUNKTY_START, "na_poziom": DANE.PULA_NA_POZIOM_GRACZA})  # D-272: gracz 5 na poziom
        self.assertEqual(D["rozklady"], wzorcowe.ROZKLADY)
        self.assertEqual(D["umiejetnosci"], wzorcowe.UMIEJETNOSCI)
        self.assertEqual(D["statystyki"], wzorcowe.STATYSTYKI)
        self.assertEqual(D["wzor"]["blok_tarczy"], wzorcowe.BLOK_TARCZY)
        for L in range(1, 201):
            self.assertEqual(LS.sloty(D, L), wzorcowe.sloty(L), L)
        walka = json.loads(czytaj(WALKA, "dane_walki.json"))
        self.assertEqual(D["statystyki"], walka["statystyki"])
        # Statystyki.ATRYBUTY_GRACZA w silniku (src/server/Walka) — ta sama mapa
        stat = czytaj(REPO, "src", "server", "Walka", "Statystyki.luau")
        blok = stat.split("Statystyki.ATRYBUTY_GRACZA = {", 1)[1].split("}", 1)[0]
        self.assertEqual({a: s for a, s in re.findall(r'(\w+) = "(\w+)"', blok)},
                         {a: s for s, a in D["atrybuty_statystyk"].items()})

    def test_1c_atrybuty_pawla_istnieja(self):
        domyslne = czytaj(REPO, "src", "server", "PlayerStatsDefaults.server.luau")
        for klucz in ("poziom", "xp", "xp_max", "zloto", "gemy"):
            self.assertRegex(domyslne, r"\b%s = " % D["atrybuty"][klucz], klucz)
        for s, a in D["atrybuty_statystyk"].items():
            self.assertRegex(domyslne, r"\b%s = \d+" % a, s)
        self.assertIn('player:SetAttribute("%s", id)' % D["atrybuty"]["klasa"],
                      czytaj(REPO, "src", "server", "ClassSelect.server.luau"))
        # PlayerStatsDefaults ustawia tylko brakujące atrybuty — nie nadpisze tego, co wpisze SerwerStanu
        self.assertIn("if player:GetAttribute(key) == nil then", domyslne)
        # StatPoints Pawła: do 23.11.2026 darmowy „+” dopisywał do tych samych atrybutów (limit MAX_VALUE = nasz
        # statystyka_maks). Od 33a7dbf (24.11, D-140) zdarzenie AddStatPoint zostaje, ale serwer nic nie zapisuje —
        # sprawdzamy, że to dalej prawda (drugi pisarz statystyk wróciłby tylko razem z limitem jak nasz).
        punkty = czytaj(REPO, "src", "server", "StatPoints.server.luau")
        self.assertIn('Name = "AddStatPoint"', punkty)
        if "SetAttribute" in punkty:
            self.assertIn("local MAX_VALUE = %d" % D["limity"]["statystyka_maks"], punkty)

    def test_1d_hud_pawla(self):
        # ScreenGui HUD (Rojo: nazwa z pliku src/gui/HUD.model.json); HUDClient słucha zmian atrybutów, które piszemy
        self.assertTrue(os.path.isfile(os.path.join(REPO, "src", "gui", D["hud"]["gui"] + ".model.json")))
        hud = czytaj(REPO, "src", "client", "HUDClient.client.luau")
        self.assertIn('WaitForChild("%s")' % D["hud"]["gui"], hud)
        for a in ("xp", "xp_max", "poziom", "zloto", "gemy"):
            self.assertIn('GetAttributeChangedSignal("%s")' % D["atrybuty"][a], hud, a)


# ============================================================================================== 2. klasy Pawła
class TestKlasPawla(unittest.TestCase):
    def test_2a_classdata_przyjmowany_przez_serwer(self):
        # warunki przy KAŻDYM profilu: trzy klasy z mapy, sześć liczb całkowitych ≥ 0, suma 100, rozkład przyjęty
        # i pula rozdana bez zgubionego punktu; różnica od wzorca to informacja (pytanie 56), nie błąd
        klasy = klasy_pawla()
        self.assertEqual(sorted(k for k, _ in klasy), sorted(D["klasy_gracza"]))
        for idk, liczby in klasy:
            self.assertEqual(len(liczby), len(D["statystyki"]), idk)
            self.assertTrue(all(x >= 0 for x in liczby), idk)
            self.assertEqual(sum(liczby), 100, idk)
            r, powod = LS.rozklad_z_class_data(D, liczby)
            self.assertEqual(powod, "ok", idk)
            for L in (1, 2, 5, 10, 11, 50, 999):
                st = LS.rozdziel(D, r, LS.pula(D, L))
                self.assertEqual(sum(st.values()), LS.pula(D, L), (idk, L))
                self.assertTrue(all(v >= 0 for v in st.values()), (idk, L))
            poprzednie = None
            for L in range(1, 201):  # awans nigdy nie zabiera punktu żadnej statystyce
                st = LS.rozdziel(D, r, LS.pula(D, L))
                if poprzednie:
                    self.assertTrue(all(st[s] >= poprzednie[s] for s in D["statystyki"]), (idk, L))
                poprzednie = st
            k = D["klasy_gracza"][idk]
            if r != wzorcowe.ROZKLADY[k]:
                print("\n  informacja (pytanie 56): %s — ClassData %s, wzorzec %s" % (
                    idk, liczby, [round(wzorcowe.ROZKLADY[k][s] * 100) for s in D["statystyki"]]))


# ============================================================================================== 3. lustro = tools/walka
class TestLustra(unittest.TestCase):
    def test_3a_krzywa(self):
        for L in range(1, 1000):
            self.assertEqual(LS.xp_do_nastepnego(D, L), tempo.xp_do_nastepnego(L, tempo.DOMYSLNE_A, tempo.DOMYSLNE_B), L)

    def test_3b_rozdziel_i_monotonia(self):
        for k in D["klasy"]:
            poprzednie = None
            for punkty in range(0, 3001):
                st = LS.rozdziel(D, D["rozklady"][k], punkty)
                self.assertEqual(st, wzorcowe.rozdziel(wzorcowe.ROZKLADY[k], punkty), (k, punkty))
                if poprzednie and punkty % 10 == 0:
                    # awans (+10 punktów) nigdy nie zabiera punktu żadnej statystyce
                    for s in D["statystyki"]:
                        self.assertGreaterEqual(st[s], poprzednie[s], (k, punkty, s))
                if punkty % 10 == 0:
                    poprzednie = st

    def test_3c_opis_jak_wzorcowa(self):
        los = random.Random(7)
        for k in D["klasy"]:
            for L in list(range(1, 31)) + [50, 120, 999]:
                dodatkowe = {s: los.randint(0, 30) for s in D["statystyki"]}
                st = LS.rozdziel(D, D["rozklady"][k], LS.pula(D, L))
                for s, v in dodatkowe.items():
                    st[s] += v
                # etap 2 balansu (11.12.2026): gracz ma z samego poziomu część broni i pancerza postaci wzorcowej
                # (wzorcowe.bron_z_poziomu / pancerz_z_poziomu), resztę dokładają przedmioty — poza tym opis ten sam
                # D-272 (14.12.2026): gracz ma z poziomu własną pulę punktów (5 na poziom; postać wzorcowa 10)
                wz = wzorcowe.postac(k, L, dodatkowe=dodatkowe, punkty=LS.pula(D, L))
                wz["bron"]["obrazenia"] = wzorcowe.bron_z_poziomu(L)
                wz["pancerz_przedmiotow"] = wzorcowe.pancerz_z_poziomu(L)
                self.assertEqual(LS.opis_bohatera(D, k, L, st), wz, (k, L))
                self.assertLessEqual(wz["bron"]["obrazenia"], wzorcowe.bron(L), (k, L))
                self.assertLessEqual(wz["pancerz_przedmiotow"], wzorcowe.pancerz_przedmiotow(L), (k, L))
                # przedmioty wzorcowe (różnica do postaci wzorcowej) jako modyfikator dają dokładnie postać wzorcową
                mod = {"bron": wzorcowe.bron(L) - wzorcowe.bron_z_poziomu(L),
                       "pancerz": wzorcowe.pancerz_przedmiotow(L) - wzorcowe.pancerz_z_poziomu(L)}
                if L <= 120:
                    zl = LS.zloz_modyfikatory(D, [LS.czysty_modyfikator(D, mod)[0]])
                    pelny = LS.opis_z_modyfikatorami(D, LS.opis_bohatera(D, k, L, st), zl)
                    self.assertEqual(pelny["bron"]["obrazenia"], wzorcowe.bron(L), (k, L))
                    self.assertEqual(pelny["pancerz_przedmiotow"], wzorcowe.pancerz_przedmiotow(L), (k, L))

    def test_3d_awans(self):
        self.assertEqual(LS.awans(D, 1, 0, XP1 - 1), (1, XP1 - 1, 0))
        self.assertEqual(LS.awans(D, 1, 0, XP1), (2, 0, 1))
        p, x, i = LS.awans(D, 1, 0, XP1 + XP2 + XP3 + 5)
        self.assertEqual((p, x, i), (4, 5, 3))
        self.assertEqual(LS.awans(D, 999, 0, 10 ** 9)[0], 999)
        self.assertEqual(LS.awans(D, "x", -5, -3), (1, 0, 0))

    def test_3e_nowe_statystyki_zachowuja_cudze(self):
        cel1 = LS.rozdziel(D, D["rozklady"]["mag"], 30)
        cel2 = LS.rozdziel(D, D["rozklady"]["mag"], 40)
        wytr = {s: 0 for s in D["statystyki"]}
        wytr["sila"] = 5
        pierwsze = LS.nowe_statystyki(D, {"sila": 20, "kondycja": 16, "inteligencja": 18, "zrecznosc": 12, "szczescie": 7,
                                          "pancerz": 57}, None, cel1, wytr)
        self.assertEqual(pierwsze, {s: cel1[s] + wytr[s] for s in D["statystyki"]})
        z_plusem = dict(pierwsze)
        z_plusem["szczescie"] += 3  # darmowy „+” Pawła
        po_awansie = LS.nowe_statystyki(D, z_plusem, cel1, cel2, wytr)
        for s in D["statystyki"]:
            self.assertEqual(po_awansie[s], z_plusem[s] + cel2[s] - cel1[s], s)


# ============================================================================================== 4. Luau w luau_mini
def luau_modul():
    it = LM.Interpreter()
    rs = LM.Tabela()
    rs.set("IsStudio", lambda _self: True)
    game = LM.Tabela()
    game.set("GetService", lambda _self, _n: rs)
    it.globalne.z["game"] = game
    Dl = it.wykonaj(czytaj(ZR, "DaneStanu.luau"), "DaneStanu.luau")[0]
    Ll = it.wykonaj(LOGIKA, "LogikaStanu.luau")[0]
    return it, Dl, Ll


def norm(v):
    if isinstance(v, dict):
        return {k: norm(x) for k, x in v.items() if x is not None} if v else "pusty"
    if isinstance(v, (list, tuple)):
        return [norm(x) for x in v] if v else "pusty"
    if isinstance(v, bool) or v is None or isinstance(v, str):
        return v
    return round(float(v), 9)


@unittest.skipIf(LM is None, "brak tools/walka/luau_mini.py — Luau nie wykonany")
class TestLuau(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.it, cls.Dl, cls.L = luau_modul()

    def wolaj(self, nazwa, *argi):
        return [LM.z_luau(x) for x in self.it.wywolaj(self.L.get(nazwa), [LM.do_luau(a) if not isinstance(a, LM.Tabela)
                                                                         else a for a in argi])]

    def test_4a_przypadki_wzorcowe(self):
        ok, n, bledy = self.it.wywolaj(self.L.get("sprawdzPrzypadki"), [self.Dl])
        self.assertTrue(ok, LM.z_luau(bledy))
        self.assertEqual(int(n), sum(len(v) for v in D["przypadki"].values()))

    def test_4b_zepsuty_przypadek_wykryty(self):
        it, Dl, Ll = luau_modul()
        Dl.get("przypadki").get("xp").d[1.0].set("wynik", 13.0)
        Dl.get("przypadki").get("awans").d[3.0].set("wynik", LM.do_luau([2, 1, 1]))
        ok, n, bledy = it.wywolaj(Ll.get("sprawdzPrzypadki"), [Dl])
        self.assertFalse(ok)
        self.assertEqual(LM.z_luau(bledy), ["xp #1", "awans #3"])

    def test_4c_losowe_wywolania_jak_lustro(self):
        los = random.Random(17)
        for _ in range(300):
            L = los.randint(1, 1000)
            self.assertEqual(self.wolaj("xpDoNastepnego", self.Dl, L)[0], LS.xp_do_nastepnego(D, L))
            p, x, d = los.randint(1, 999), los.randint(0, 5000), los.choice([0, 1, 50, 12345, 10 ** 7])
            self.assertEqual(self.wolaj("awans", self.Dl, p, x, d), list(LS.awans(D, p, x, d)))
            k = los.choice(D["klasy"])
            punkty = los.randint(0, 3000)
            self.assertEqual(self.wolaj("rozdziel", self.Dl, self.Dl.get("rozklady").get(k), punkty)[0],
                             LS.rozdziel(D, D["rozklady"][k], punkty))
            st = {s: los.randint(0, 500) for s in D["statystyki"]}
            poz = los.randint(1, 999)
            self.assertEqual(norm(self.wolaj("opisBohatera", self.Dl, k, poz, st)[0]), norm(LS.opis_bohatera(D, k, poz, st)))
            v = los.choice([None, -4, 0, 0.5, 3, 7.9, 999, 1000, 12000, "7", True])
            self.assertEqual(self.wolaj("poziomZ", self.Dl, v)[0], LS.poziom_z(D, v))
            self.assertEqual((self.wolaj("statystykaZ", self.Dl, v) or [None])[0], LS.statystyka_z(D, v))
            idk = los.choice(["Warrior", "Scout", "Mage", "Rogue", None, 3])
            self.assertEqual(self.wolaj("klasaSilnika", self.Dl, idk), list(LS.klasa_silnika(D, idk)))
            obecne = {s: los.choice([los.randint(0, 80), None]) for s in D["statystyki"]}
            baza = los.choice([None, LS.rozdziel(D, D["rozklady"][k], LS.pula(D, poz))])
            cel = LS.rozdziel(D, D["rozklady"][k], LS.pula(D, min(poz + 1, 999)))
            wytr = {s: los.randint(0, 9) for s in D["statystyki"]}
            argi = [self.Dl, LM.do_luau({s: v for s, v in obecne.items() if v is not None}),
                    LM.do_luau(baza) if baza else None, LM.do_luau(cel), LM.do_luau(wytr)]
            self.assertEqual(LM.z_luau(self.it.wywolaj(self.L.get("noweStatystyki"), argi)[0]),
                             LS.nowe_statystyki(D, obecne, baza, cel, wytr))

    def test_4d_lup_i_przyrost_jak_lustro(self):
        los = random.Random(23)
        pola = D["pola_lupu"]
        for _ in range(300):
            lup = {p: los.choice([0, 1, 7, 99, 100, 101, -1, 2.5, 10 ** 6, 10 ** 6 + 1]) for p in pola if los.random() < 0.9}
            lup["kraina"] = los.choice(["las", "", "bagno_2", "la s", "x" * 25, "Las"])
            w, powod = LS.czysty_lup(D, lup)
            wl = self.wolaj("czystyLup", self.Dl, lup)
            self.assertEqual((wl[0] if wl and wl[0] != {} else None, wl[1] if len(wl) > 1 else None),
                             (w, powod), lup)
            info = {"atrybut": los.choice(["Strength", "Armor", "Luck", "Mana", None]),
                    "statystyka": los.choice(["sila", "pancerz", "x", None]),
                    "przyrost": los.choice([0, 1, 2, 1.5, 100, 101, -1, None])}
            info = {k: v for k, v in info.items() if v is not None}
            w, powod = LS.czysty_przyrost(D, info)
            wl = self.wolaj("czystyPrzyrost", self.Dl, info)
            self.assertEqual((wl[0] if wl[0] is not None else None, wl[1]), (list(w) if w else None, powod), info)

    def test_4f_wydatki_i_premie_jak_lustro(self):
        los = random.Random(29)
        for _ in range(300):
            info = {"ile": los.choice([1, 300, 2.5, 0, -1, 10 ** 6, 10 ** 6 + 1, "5", None]),
                    "zrodlo": los.choice(["PetyProba", "Haker", None, 7]),
                    "cel": los.choice(["jajko_lesne", "", "a b", "x" * 25, None])}
            info = {k: v for k, v in info.items() if v is not None}
            w, powod = LS.czysty_wydatek(D, info)
            wl = self.wolaj("czystyWydatek", self.Dl, info)
            self.assertEqual((wl[0] if wl[0] is not None else None, wl[1]), (w, powod), info)
            z = los.choice([0, 1, 299, 300, 301, 12.5, -7, 10 ** 13])
            ile = los.choice([1, 300, 1000])
            self.assertEqual(self.wolaj("wydaj", self.Dl, z, ile), list(LS.wydaj(D, z, ile)), (z, ile))
            zn, brak = LS.wydaj(D, z, ile)
            self.assertGreaterEqual(zn, 0, "Złoto nigdy poniżej zera")
            self.assertTrue(brak == 0 or zn == LS.wydaj(D, z, 0)[0], "za mało Złota — bez zmiany")
            bon = {"zrodlo": los.choice(["Kuznia", "PetyProba", "Haker", None]), "cel": los.choice(["wykucie", "a b", None]),
                   "s": los.choice([1, 60, 3600, 3601, 0, 2.5, "9", None])}
            bon = {k: v for k, v in bon.items() if v is not None}
            w, powod = LS.czysty_bon(D, bon)
            wl = self.wolaj("czystyBon", self.Dl, bon)
            self.assertEqual((wl[0] if wl[0] is not None else None, wl[1]), (w, powod), bon)
            b = {"zrodlo": "Kuznia", "cel": los.choice(["wykucie", "zaklecie"]), "wazny_do": los.choice([100, 200, "1"])}
            wy = {"zrodlo": los.choice(["Kuznia", "PetyProba"]), "cel": "wykucie", "ile": 5}
            teraz = los.choice([99, 100, 101, 250])
            self.assertEqual(self.wolaj("bonPasuje", b, wy, teraz)[0], LS.bon_pasuje(b, wy, teraz), (b, wy, teraz))
            pr = {"zloto": los.choice([0, 0.05, 0.2, 0.5, 0.51, -0.1, "x"]), "doswiadczenie": los.choice([0, 0.08, 0.5])}
            w, powod = LS.czysta_premia(D, pr)
            wl = self.wolaj("czystaPremia", self.Dl, pr)
            self.assertEqual((norm(wl[0]) if wl[0] is not None else None, wl[1]), (norm(w) if w else None, powod), pr)
            if w:
                lup = {"zloto": los.randint(0, 500), "doswiadczenie": los.randint(0, 500)}
                self.assertEqual(self.wolaj("premiaLupu", self.Dl, lup, w)[0], LS.premia_lupu(D, lup, w))

    def test_4h_modyfikatory_i_dane_pakietow_jak_lustro(self):
        # Sygnaly/Modyfikatory i DanePakietu (18.11.2026): Luau = lustro na losowych danych
        los = random.Random(37)
        atr = list(D["atrybuty_statystyk"].values()) + ["Mana"]
        nazwy = sorted(D["pasywki_silnika"]) + ["wskrzeszenie", "nie_ma"]
        czyste = []
        for _ in range(250):
            mod = {}
            if los.random() < 0.6:
                mod["statystyki"] = {los.choice(atr): los.choice([1, 5, -3, 0, 1000, 1001, 2.5]) for _ in range(2)}
            if los.random() < 0.5:
                mod["procent"] = {los.choice(atr): los.choice([0.1, 0.5, 1, 1.2, -0.1, 0])}
            if los.random() < 0.5:
                mod["lup"] = {los.choice(["zloto", "doswiadczenie", "gemy"]): los.choice([0.05, 0.5, 0.6, -0.1])}
            for pole in ("bron", "pancerz", "tarcza"):
                if los.random() < 0.3:
                    mod[pole] = los.choice([1, 3.5, -2, 0.1, 999, 1001, -0.6, "1"])
            if los.random() < 0.4:
                mod["pasywki"] = [los.choice(nazwy) for _ in range(los.randint(0, 7))]
            if los.random() < 0.3:
                mod["zaklecie"] = los.choice(["podpalenie", "trucizna", "lod", 3])
            if los.random() < 0.05:
                mod["cos"] = 1
            w, powod = LS.czysty_modyfikator(D, mod)
            wl = self.wolaj("czystyModyfikator", self.Dl, mod)
            self.assertEqual((norm(wl[0]) if wl[0] is not None else None, wl[1]), (norm(w) if w is not None else None,
                                                                                   powod), mod)
            if w is not None:
                czyste.append(w)
        for _ in range(60):
            lista = [los.choice(czyste) for _ in range(los.randint(0, 4))]
            zl = LS.zloz_modyfikatory(D, lista)
            zll = self.it.wywolaj(self.L.get("zlozModyfikatory"), [self.Dl, LM.do_luau(lista) if lista else LM.Tabela()])[0]
            self.assertEqual(norm(LM.z_luau(zll)), norm(zl))
            k = los.choice(D["klasy"])
            L = los.choice([1, 5, 10, 40])
            opis = LS.opis_bohatera(D, k, L, LS.rozdziel(D, D["rozklady"][k], LS.pula(D, L)))
            wl = self.it.wywolaj(self.L.get("opisZModyfikatorami"), [self.Dl, LM.do_luau(opis), zll])[0]
            wp = LS.opis_z_modyfikatorami(D, opis, zl)
            self.assertEqual(norm(LM.z_luau(wl)), norm(wp))
            silnik.sprawdz_postac(wp, "gracz")  # silnik przyjmuje opis z modyfikatorami
        self.assertEqual(LS.opis_z_modyfikatorami(D, opis, LS.zloz_modyfikatory(D, [])), opis, "bez modyfikatorów bez zmian")
        for v in ({"a": 1, "b": [1, 2, {"c": "x"}]}, {"x": "ż" * 101}, {"x": "y" * 200}, list(range(D["pakiety"]["wartosci_maks"])), {}, [True],
                  {"a": [[[[[[[[1]]]]]]]]}):
            w, powod = LS.czyste_dane_pakietu(D, v)
            wl = self.wolaj("czysteDanePakietu", self.Dl, v)
            self.assertEqual((norm(wl[0]) if wl[0] is not None else None, wl[1]),
                             (norm(w) if w is not None else None, powod), str(v)[:60])
        self.assertEqual(LS.czyste_dane_pakietu(D, list(range(D["pakiety"]["wartosci_maks"])))[1], "za_duzo")
        n = D["pakiety"]["napis_maks"] // 2 + 1  # „ż” = 2 bajty: o bajt ponad limit (30.11.2026: 600 B)
        self.assertEqual(LS.czyste_dane_pakietu(D, {"x": "ż" * n})[1], "za_dlugi_napis", "limit w bajtach (jak # w Luau)")

    def test_4g_kara_przegranej_jak_lustro(self):
        # propozycja D-098: Luau = lustro na losowych danych; nigdy ujemna, nigdy więcej niż Złoto, procent i limit
        los = random.Random(31)
        for _ in range(400):
            z = los.choice([0, 1, 19, 20, 21, 299, 300, 450, 1999, 10 ** 5, 10 ** 13, 12.9, -7, None, "300", True])
            poziom = los.choice([1, 2, 5, 10, 11, 25, 999, 1000, 0, -3, 2.7, None])
            procent = los.choice([0.05, 0.02, 0.1, 0, -0.05, 1, 1.5, 0.333, None, "0.05", True])
            k = LS.kara_przegranej(D, z, poziom, procent)
            self.assertEqual(self.wolaj("karaPrzegranej", self.Dl, z, poziom, procent)[0], k, (z, poziom, procent))
            zz = LS.wydaj(D, z, 0)[0]
            self.assertTrue(0 <= k <= zz, (z, poziom, procent))
            self.assertLessEqual(k, LS.lup_zwyklego(D, poziom))
            if isinstance(procent, float) and 0 < procent <= 1:
                self.assertLessEqual(k, zz * procent + 1e-9)
            self.assertEqual(self.wolaj("lupZwyklego", self.Dl, poziom)[0], LS.lup_zwyklego(D, poziom))
        # limit = łup Cierniowego Wilka z silnika (średnia: baza + przyrost × (L − 1))
        para = silnik.PRZECIWNICY[DANE.ZWYKLY_POTWOR]["lup"]["zloto"]
        for L in (1, 4, 11):
            self.assertEqual(LS.lup_zwyklego(D, L), para[0] + para[1] * (L - 1))

    def test_4e_suma_lupow_i_profil(self):
        lupy = [{"zloto": 21, "doswiadczenie": 12, "tokeny_krainy": 1, "gemy": 0, "shard_ewolucji": 0, "kraina": "las"},
                {"zloto": 5, "doswiadczenie": 2, "tokeny_krainy": 2, "gemy": 1, "shard_ewolucji": 1, "kraina": "bagno"},
                {"zloto": 0, "doswiadczenie": 3, "tokeny_krainy": 0, "gemy": 0, "shard_ewolucji": 0, "kraina": ""}]
        self.assertEqual(self.wolaj("sumaLupow", self.Dl, lupy)[0], LS.suma_lupow(D, lupy))
        pl = self.wolaj("nowyProfil", self.Dl)[0]
        pp = LS.nowy_profil(D)
        pp = {k: v for k, v in pp.items() if v is not None}
        self.assertEqual(norm(pl), norm(pp))
        self.assertEqual(pl["wersja"], D["wersja_profilu"])


# ============================================================================================== 5. silnik walki
@unittest.skipIf(LM is None, "brak tools/walka/luau_mini.py — Luau nie wykonany")
class TestSilnika(unittest.TestCase):
    def test_5a_opis_z_luau_w_silniku_luau_i_pythona(self):
        it, Dl, Ll = luau_modul()
        for nazwa in ("Dane", "Los", "Statystyki", "Przeciwnicy", "Umiejetnosci", "Silnik"):
            it.laduj(nazwa, czytaj(REPO, "src", "server", "Walka", nazwa + ".luau"))
        S = it.wymagaj("Silnik")
        los = random.Random(5)
        przypadki = [("wojownik", 1, "lesny_slime", 1), ("mag", 4, "muchomornik", 4), ("zwiadowca", 7, "cierniowy_wilk", 7),
                     ("wojownik", 10, "straznik_lasu", 10), ("mag", 9, "lesny_troll", 9)]
        for klasa, L, potwor, pz in przypadki:
            dodatkowe = {s: los.randint(0, 12) for s in D["statystyki"]}
            st = LS.rozdziel(D, D["rozklady"][klasa], LS.pula(D, L))
            for s, v in dodatkowe.items():
                st[s] += v
            opis = it.wywolaj(Ll.get("opisBohatera"), [Dl, klasa, float(L), LM.do_luau(st)])[0]
            for ziarno in (1, 99):
                wl = LM.z_luau(it.wywolaj(S.get("symuluj"), [opis, LM.do_luau({"potwor": potwor, "poziom": pz}),
                                                             float(ziarno)])[0])
                # ten sam bohater po stronie Pythona: lustro opisu (od etapu 2 to nie jest już postać wzorcowa)
                wp = silnik.symuluj(LS.opis_bohatera(D, klasa, L, st), {"potwor": potwor, "poziom": pz}, ziarno)
                self.assertEqual((wl["wynik"], wl["tury"], round(wl["czas"], 6), wl["lup"]),
                                 (wp["wynik"], wp["tury"], round(wp["czas"], 6), wp["lup"]), (klasa, L, potwor, ziarno))


# ============================================================================================== 6. styk z innymi pakietami
class TestStyku(unittest.TestCase):
    def stala(self, nazwa):
        m = re.search(r'^S\.%s = "(\w+)"' % nazwa, STALE_LASU, re.M)
        self.assertIsNotNone(m, "brak S.%s w Stale.luau lasu" % nazwa)
        return m.group(1)

    def test_6a_nazwy_sygnalow(self):
        self.assertEqual(self.stala("KONTENER_STANU"), D["kontener"])
        self.assertEqual(ZB.KONTENER, D["kontener"])
        for stala in ("SYGNAL_BOHATERA", "SYGNAL_LUPU"):
            self.assertIn(("BindableFunction", "Sygnaly/" + self.stala(stala)), ZB.INNE)
        self.assertEqual(self.stala("ATRYBUT_KLASY_GRACZA"), D["atrybuty"]["klasa"])
        self.assertEqual(self.stala("ATRYBUT_POZIOMU_GRACZA"), D["atrybuty"]["poziom"])
        mapa = re.search(r"^S\.KLASY_GRACZA = \{([^}]*)\}", STALE_LASU, re.M).group(1)
        self.assertEqual(dict(re.findall(r'(\w+) = "(\w+)"', mapa)), D["klasy_gracza"])
        # serwer stanu czeka na te same nazwy, które buduje zbuduj.py
        for klasa, sciezka in ZB.INNE:
            self.assertIn('WaitForChild("%s")' % sciezka.split("/")[1], SERWER, sciezka)

    def test_6b_las_wola_stan(self):
        kod = bez_komentarzy(SERWER_LASU)
        cialo = kod.split("zdalna.OnServerInvoke = function", 1)[1].split("\nend\n", 1)[0]
        self.assertIn("local zeStanu = bohaterZeStanu(gracz)", cialo)
        self.assertIn("local bohater = zeStanu or Wzorcowe.postac(klasa, poziomBohatera)", cialo)
        i_zajety, i_lup = cialo.find("dodajWalke(p, {"), cialo.find("nagrodaZaWalke(gracz, p, walka)")
        self.assertTrue(0 < i_zajety < i_lup, "łup dopiero po przyjęciu walki")
        self.assertIn("if zeStanu then\n\t\tnagrodaZaWalke(gracz, p, walka)", cialo)
        # 30.11.2026: warunek trybu testowego i kontenera stanu przeniesiony do stanJest() (wołanej przez sygnalStanu)
        pomocnicze = kod.split("local function stanJest", 1)[1].split("zdalna.OnServerInvoke", 1)[0]
        for k in ("Stale.ATRYBUT_TESTU_BOHATERA) == true", "Stale.KONTENER_STANU", '"Wygenerowane"', "pcall(",
                  "Stale.SYGNAL_BOHATERA", "Stale.SYGNAL_LUPU", "zrodlo = kontener.Name", "lup = walka.lup",
                  "czas = walka.czas", "wynik = walka.wynik"):
            self.assertIn(k, pomocnicze, k)
        # każdy kontener z kodem potworów (stary las, las-pas, Bagno — KONTENER w ich zbuduj.py) jest na liście
        # przyjmowanych źródeł łupu; nowy biom bez wpisu w dane.py dostałby odmowę „zle_zrodlo”
        # (każdy pakiet swiat/*_pas_gra jest brany sam — nowy biom bez wpisu w dane.py PAKIETY_BIOMOW oblewa test)
        kontenery = set()
        pakiety = ["las_potwory"] + sorted(n for n in os.listdir(os.path.join(REPO, "swiat")) if n.endswith("_pas_gra"))
        for pakiet in pakiety:
            if os.path.isfile(os.path.join(REPO, "swiat", pakiet, "zbuduj.py")):
                kontenery.add(re.search(r'^KONTENER = "(\w+)"', czytaj(REPO, "swiat", pakiet, "zbuduj.py"), re.M).group(1))
        self.assertTrue({"LasPotwory", "LasPasGra", "BagnoPasGra"} <= kontenery)
        self.assertTrue(kontenery <= set(D["zrodla"]), kontenery - set(D["zrodla"]))
        self.assertEqual(D["zrodla"], DANE.PAKIETY_BIOMOW)
        self.assertEqual(D["kara"]["zrodla"], DANE.PAKIETY_BIOMOW, "kara za przegraną w tych samych biomach")
        self.assertEqual(D["wydatki"]["zrodla"], DANE.PAKIETY_WYDATKOW)
        self.assertIn("DzunglaPasGra", D["zrodla"])
        self.assertIn("KowalProba", D["wydatki"]["zrodla"])

    def test_6c_klient_lasu(self):
        kod = bez_komentarzy(KLIENT_LASU)
        # 16.12.2026: od auto-walki (D-287) wybór niesie jeszcze pole auto
        self.assertIn("{ klasa = bohater.klasa, przeciwnik = id, poziom = bohater.poziom", kod)
        cialo = kod.split("local function zacznijWalke", 1)[1].split("\nend\n", 1)[0]
        self.assertLess(cialo.find("zsynchronizujBohatera()"), cialo.find("task.spawn(Odtwarzacz.uruchom"))
        for k in ("Stale.KLASY_GRACZA[id]", "Stale.ATRYBUT_KLASY_GRACZA", "Stale.ATRYBUT_POZIOMU_GRACZA",
                  "Stale.ATRYBUT_TESTU_BOHATERA", "Your hero: %s · LV %d"):
            self.assertIn(k, kod, k)
        for zakazane in ("InvokeServer", "FireServer", "RemoteEvent", "RemoteFunction"):
            self.assertNotIn(zakazane, kod)

    def test_6d_bez_treningu(self):
        # 30.11.2026 (sesja główna): trening wypadł z gry — serwer nie słucha TreningProba i nie wystawia atrybutów
        # Wytrenowane… (limit treningu AFK); pole profilu „wytrenowane” zostaje do odczytu (zgodność zapisów)
        kod = bez_komentarzy(SERWER)
        for zakazane in ("TreningProba", "PrzyrostStatystyki", "D.trening", "LicznikTreningu", "TreningPodlaczony"):
            self.assertNotIn(zakazane, kod, zakazane)
        self.assertNotIn("trening", D)
        self.assertNotIn("TreningAFK", D["wydatki"]["zrodla"])
        self.assertIn("wytrenowane", D["zapis"]["pola"])

    def test_6e_wiadomosci_klient_serwer(self):
        do_klienta = set(re.findall(r'zdarzenia:FireClient\(gracz, "(\w+)"', bez_komentarzy(SERWER)))
        do_serwera = set(re.findall(r'zdarzenia:FireServer\("(\w+)"\)', bez_komentarzy(KLIENT)))
        # "premia" (17.11.2026) czyta klient pakietu petów; KlientStanu obsługuje "awans" i "przegrana" (kara, D-098)
        # "zapis" (5.12.2026, B3): komunikat zapisu postępu (czekanie na profil, gra bez zapisu) — tekst od serwera
        self.assertEqual(do_klienta, {"awans", "premia", "przegrana", "brak_punktow", "gemy_straznika", "zapis"})
        self.assertEqual(do_serwera, {"pokaz"})
        self.assertIn('polecenie ~= "awans"', KLIENT)
        self.assertIn('polecenie ~= "przegrana"', KLIENT)
        self.assertIn('polecenie ~= "brak_punktow"', KLIENT)
        self.assertIn('polecenie ~= "zapis"', KLIENT)
        self.assertIn('polecenie ~= "pokaz"', SERWER)
        # klient nie wysyła liczb: FireServer tylko z jednym napisem
        self.assertEqual(re.findall(r"zdarzenia:FireServer\(([^)]*)\)", bez_komentarzy(KLIENT)), ['"pokaz"', '"pokaz"'])
        self.assertIn("D.publikacja.odstep_pokaz_s", SERWER)

    def test_6f_proby_play_wlaczaja_tryb_testowy(self):
        for sciezka in (("las_potwory", "testy", "proba_play.py"), ("las_potwory", "testy", "kontrola_play.py"),
                        ("las_pas_gra", "testy", "proba_play.py"), ("las_pas_gra", "testy", "proba_dodatkowa.py")):
            tekst = czytaj(REPO, "swiat", *sciezka)
            self.assertIn('SetAttribute("%s", true)' % self.stala("ATRYBUT_TESTU_BOHATERA"), tekst, "/".join(sciezka))
            # tuż po starcie Play (zanim próba ustawi bohatera haczykiem "bohater" i zacznie walki)
            i_play = tekst.find('"is_start": True')
            i_test = tekst.find('SetAttribute("TestBohater", true)')
            self.assertTrue(0 < i_play < i_test < i_play + 2500, sciezka)

    def test_6h_kara_tylko_w_walkach_biomow(self):
        # kara za przegraną (D-098): las-pas, stary las, Bagno; tablica próby (TestWalki2) łupu nie wysyła, a w trybie
        # testowym TestBohater serwer potworów nie woła PrzyznajLup (sygnalStanu → nil)
        self.assertTrue({"LasPotwory", "LasPasGra", "BagnoPasGra"} <= set(D["kara"]["zrodla"]))
        self.assertTrue(set(D["kara"]["zrodla"]) <= set(D["zrodla"]))
        self.assertNotIn("TestWalki2", D["zrodla"])
        cialo = SERWER_LASU[SERWER_LASU.index("local function stanJest"):SERWER_LASU.index("local function bohaterZeStanu")]
        self.assertIn("if kontener:GetAttribute(Stale.ATRYBUT_TESTU_BOHATERA) == true then", cialo)
        self.assertIn("if not stanJest() then\n\t\treturn nil", cialo)
        nagroda = SERWER_LASU[SERWER_LASU.index("local function nagrodaZaWalke"):]
        self.assertIn("sygnalStanu(Stale.SYGNAL_LUPU)", nagroda[:200])
        self.assertIn("wynik = walka.wynik", nagroda[:600])
        self.assertIn("poziom = p.poziom", nagroda[:600])
        for sciezka in (("src", "server", "Walka", "Silnik.luau"), ("swiat", "test_walki2", "zrodla", "SerwerWalki2.server.luau")):
            p = os.path.join(REPO, *sciezka)
            if os.path.isfile(p):
                self.assertNotIn("PrzyznajLup", czytaj(p), "/".join(sciezka))
        self.assertIn("ATRYBUTY_TESTOWE", czytaj(PAKIET, "zbuduj.py"))
        self.assertIn(D["kara"]["atrybut_wylacznika"], ZB.ATRYBUTY_TESTOWE)

    def test_6g_paweł_nietkniety(self):
        # pakiet nie zapisuje do plików Pawła i nie wysyła jego zdarzeń
        for kod in (SERWER, KLIENT):
            for z in ("AddStatPoint", "ChooseClass", "SkillTreeBuy"):
                self.assertNotIn(z, bez_komentarzy(kod))
        # jedyny zapis atrybutu Class: przywrócenie wybranej klasy z zapisu postępu (zastosujProfil, 18.11.2026)
        kod = bez_komentarzy(SERWER)
        self.assertEqual(kod.count("SetAttribute(A.klasa"), 1)
        cialo = kod[kod.index("local function zastosujProfil"):kod.index("local function czekajNaOdlozone")]
        self.assertIn("gracz:SetAttribute(A.klasa, p.idKlasy)", cialo)


# ============================================================================================== 8. SerwerStanu offline
@unittest.skipIf(LM is None, "brak tools/walka/luau_mini.py — Luau nie wykonany")
class TestSerweraOffline(unittest.TestCase):
    """Prawdziwy SerwerStanu.server.luau w luau_mini z atrapą Roblox (testy/atrapa_roblox.py). Gracz zaczyna z
    wartościami testowymi PlayerStatsDefaults (Paweł), jakby jego skrypt zadziałał pierwszy."""

    PAWEL = {"Level": 1, "XP": 0, "XPMax": 100, "Gold": 0, "Gems": 1000, "Fish": 0, "Strength": 20, "Constitution": 16,
             "Intelligence": 18, "Dexterity": 12, "Luck": 7, "Armor": 57}
    # doświadczenie = dokładnie tyle, ile trzeba na 2. poziom (liczby z krzywej, nie wpisane na sztywno)
    LUP = {"zloto": 21, "doswiadczenie": XP1, "tokeny_krainy": 1, "gemy": 0, "shard_ewolucji": 0, "kraina": "las"}

    def uruchom(self, statystyki_klasy=True, procent_kary=None, poczatek=False, rozklady=None, kopii_maks=None):
        if TU not in sys.path:
            sys.path.insert(0, TU)
        import atrapa_roblox as AR  # noqa: E402
        sw = AR.Swiat()
        dane = czytaj(ZR, "DaneStanu.luau")
        if procent_kary is not None:  # inna liczba w danych (np. 0 = kara wyłączona w DaneStanu)
            wzor = "procent = %s," % repr(D["kara"]["procent"])
            self.assertIn(wzor, dane)
            dane = dane.replace(wzor, "procent = %s," % procent_kary, 1)
        if kopii_maks is not None:  # mniejszy limit kopii peta, żeby test doszedł do granicy (w grze 1 000 000)
            wzor = "kopii_maks = %d," % D["pety"]["kopii_maks"]
            self.assertIn(wzor, dane)
            dane = dane.replace(wzor, "kopii_maks = %d," % kopii_maks, 1)
        k, inne = AR.kontener_stanu(sw, {"DaneStanu": dane, "LogikaStanu": LOGIKA}, ZB.INNE)
        k.ustaw("StatystykiKlasy", statystyki_klasy)
        if rozklady is None and TRYB != D["rozklady_klas"]["tryb"]:
            rozklady = TRYB
        if rozklady is not None:
            k.ustaw(D["rozklady_klas"]["atrybut"], rozklady)
        # „szczęście początkującego” zmienia opis bohatera do pierwszej wygranej — scenariusze bez niego, chyba że o nim
        if not poczatek:
            k.ustaw(D["poczatek"]["atrybut_wylacznika"], False)
        klasy = [{"id": i, "stats": s} for i, s in klasy_pawla()]
        shared = AR.Inst(sw, "Shared", "Folder", sw.replicated)
        sw.modul(shared, "ClassData", wartosc=LM.do_luau({"Classes": klasy}))
        g = sw.gracz("Gracz1", self.PAWEL)
        sw.it.wykonaj(SERWER, "SerwerStanu.server.luau")
        self.sw, self.k, self.inne, self.g = sw, k, inne, g
        return sw

    def atr(self, n):
        v = self.g.atrybuty.get(n)
        return int(v) if isinstance(v, float) and v == int(v) else v

    def ostrzezenia(self):
        """Ostrzeżenia serwera bez prawdziwego ostrzeżenia o ClassData różnym od wzorca (pytanie 56)."""
        return bez_ostrzezenia_rozkladow(self.sw.ostrzezenia)

    def staty(self):
        return {s: self.atr(a) for s, a in D["atrybuty_statystyk"].items()}

    def wywolaj(self, sygnal, *argi):
        fn = self.inne[sygnal].t.get("OnInvoke")
        self.assertIsNotNone(fn, sygnal + ".OnInvoke nie ustawione")
        w = self.sw.wolaj(fn, *[LM.do_luau(a) if isinstance(a, (dict, list)) else a for a in argi])
        return LM.z_luau(w[0]) if w else None

    def lup(self, czas=20.0, zrodlo="LasPasGra", wynik="wygrana", poziom=1, **zmiany):
        return self.wywolaj("PrzyznajLup", self.g.t, {"lup": dict(self.LUP, **zmiany), "wynik": wynik, "czas": czas,
                                                       "zrodlo": zrodlo, "gatunek": "lesny_slime", "poziom": poziom})

    def przegrana(self, poziom=1, xp=2, zrodlo="LasPasGra"):
        """Przegrana z łupem jak z silnika (bez Złota i tokenów, 20% doświadczenia), pokazana od razu."""
        w = self.lup(czas=0.0, zrodlo=zrodlo, wynik="przegrana", poziom=poziom, zloto=0, tokeny_krainy=0, doswiadczenie=xp)
        self.sw.krok(D["publikacja"]["zapas_s"] + 0.5)
        return w

    def komunikaty_przegranej(self):
        return [x[1] for x in self.sw.do_klienta if x[1][0] == "przegrana"]

    def test_8k_kara_za_przegrana(self):
        # propozycja D-098: procent posiadanego Złota (w dół), najwyżej łup zwykłego potwora poziomu przeciwnika
        p = D["kara"]["procent"]
        self.assertGreater(p, 0, "kara włączona w danych")
        self.uruchom()
        self.assertEqual(self.k.atrybuty["LicznikKar"], 0)
        # z zerem Złota: nic nie znika, doświadczenie zostaje, komunikat bez Złota
        self.assertEqual(self.przegrana(xp=2), {"ok": True})
        self.assertEqual((self.atr("Gold"), self.atr("XP")), (0, 2))
        self.assertEqual(self.komunikaty_przegranej()[-1], ["przegrana", 0, 2])
        # mało Złota: ułamek w dół
        self.g.ustaw("Gold", 30)
        self.przegrana(xp=3)
        kara = int(30 * p)
        self.assertEqual(self.atr("Gold"), 30 - kara)
        self.assertEqual(self.komunikaty_przegranej()[-1], ["przegrana", kara, 3])
        # dużo Złota: najwyżej łup zwykłego potwora na poziomie przeciwnika
        for poziom in (1, 7):
            self.g.ustaw("Gold", 100000)
            self.przegrana(poziom=poziom)
            limit = LS.lup_zwyklego(D, poziom)
            self.assertLess(limit, 100000 * p)
            self.assertEqual(self.atr("Gold"), 100000 - limit, poziom)
        # stary las i Bagno też; wygrana — bez kary i bez komunikatu
        for zrodlo in ("LasPotwory", "BagnoPasGra"):
            self.g.ustaw("Gold", 200)
            self.przegrana(zrodlo=zrodlo)
            self.assertEqual(self.atr("Gold"), 200 - int(200 * p), zrodlo)
        n = len(self.komunikaty_przegranej())
        self.g.ustaw("Gold", 200)
        self.lup(czas=0.0)
        self.sw.krok(D["publikacja"]["zapas_s"] + 0.5)
        self.assertEqual(self.atr("Gold"), 221)
        self.assertEqual(len(self.komunikaty_przegranej()), n)
        # łup i przegrana w jednej paczce: najpierw łup, potem kara od Złota po łupie
        self.g.ustaw("Gold", 100)
        self.lup(czas=0.0, zloto=100)
        self.lup(czas=0.0, wynik="przegrana", zloto=0, tokeny_krainy=0, doswiadczenie=1)
        self.sw.krok(D["publikacja"]["zapas_s"] + 0.5)
        self.assertEqual(self.atr("Gold"), 200 - int(200 * p))
        self.assertEqual(self.k.atrybuty["LicznikKar"], 7)
        stan = self.wywolaj("SterowanieSerwera", "stan", self.g.t)
        self.assertEqual((stan["wersja"], stan["procentKary"]), (D["wersja_profilu"], p), "profil bez zmian (wersja 2)")
        self.assertEqual(self.ostrzezenia(), [])

    def test_8l_kara_wylacznik(self):
        # atrybut kontenera false = wyłączona (jak dawniej: bez kary i bez komunikatu); liczba = inny ułamek
        self.uruchom()
        self.k.ustaw(D["kara"]["atrybut_wylacznika"], False)
        self.g.ustaw("Gold", 500)
        self.przegrana(xp=4)
        self.assertEqual((self.atr("Gold"), self.atr("XP")), (500, 4))
        self.assertEqual(self.komunikaty_przegranej(), [])
        self.k.ustaw(D["kara"]["atrybut_wylacznika"], 0.1)
        self.przegrana(poziom=7)  # 10% z 500 = 50 (limit na poziomie 7: łup zwykłego potwora > 50)
        self.assertEqual(self.atr("Gold"), 450)
        # ułamek ustalony przy przyjęciu walki — wyłączenie po walce, przed pokazaniem, już jej nie zmienia
        self.k.ustaw(D["kara"]["atrybut_wylacznika"], None)
        self.lup(czas=30.0, wynik="przegrana", zloto=0, tokeny_krainy=0, doswiadczenie=1)
        self.k.ustaw(D["kara"]["atrybut_wylacznika"], False)
        self.sw.krok(40)
        self.assertEqual(self.atr("Gold"), 450 - int(450 * D["kara"]["procent"]))
        # źródło spoza listy kary (np. przyszły biom bez kary) — bez kary
        self.k.ustaw(D["kara"]["atrybut_wylacznika"], None)
        self.assertEqual(self.lup(zrodlo="Haker", wynik="przegrana"), {"ok": False, "powod": "zle_zrodlo"})
        # D.kara.procent = 0 w danych — kara wyłączona
        self.uruchom(procent_kary=0)
        self.g.ustaw("Gold", 500)
        self.przegrana()
        self.assertEqual(self.atr("Gold"), 500)
        self.assertEqual(self.komunikaty_przegranej(), [])
        self.assertEqual(self.wywolaj("SterowanieSerwera", "stan", self.g.t)["procentKary"], 0)
        self.assertEqual(self.ostrzezenia(), [])

    def test_8a_start(self):
        self.uruchom()
        n = sum(len(v) for v in D["przypadki"].values())
        self.assertEqual(self.k.atrybuty["SerwerStanuGotowy"], True)
        self.assertEqual(self.k.atrybuty["ZgodnoscLogikiStanu"], "OK %d/%d" % (n, n))
        self.assertEqual(self.k.atrybuty["RozkladyZ"], rozklady_z())
        self.assertEqual(self.ostrzezenia(), [])
        self.assertEqual(any(OSTRZEZENIE_ROZKLADOW in o for o in self.sw.ostrzezenia),
                         bool(ROZNE_OD_WZORCA) and TRYB == "classdata", "„balans!” tylko w trybie classdata")
        # XPMax z krzywej (nie 100 Pawła); bez klasy — rozkład klasy domyślnej (z ClassData) zamiast wartości testowych
        self.assertEqual(self.atr("XPMax"), LS.xp_do_nastepnego(D, 1))
        self.assertEqual(self.staty(), LS.rozdziel(D, ROZKLADY_GRY["wojownik"], D["pula"]["baza"]))
        self.assertEqual(self.atr("Gems"), 1000)

    def test_8b_klasa_lup_awans_i_plus_pawla(self):
        self.uruchom()
        self.g.ustaw("Class", "Mage")
        self.assertEqual(self.staty(), LS.rozdziel(D, ROZKLADY_GRY["mag"], D["pula"]["baza"]))
        self.assertEqual(self.atr("PunktyDoRozdania"), 0)
        # „+” w oknie ekwipunku (StatPoints Pawła) bez punktów — cofnięty, komunikat (D-097)
        self.g.ustaw("Luck", self.atr("Luck") + 1)
        self.assertEqual(self.staty(), LS.rozdziel(D, ROZKLADY_GRY["mag"], D["pula"]["baza"]))
        self.assertIn(["brak_punktow"], [x[1] for x in self.sw.do_klienta])
        opis = self.wywolaj("Bohater", self.g.t)
        self.assertEqual(norm(opis), norm(LS.opis_bohatera(D, "mag", 1, self.staty())))
        self.assertEqual(self.lup(czas=20.0), {"ok": True})
        self.assertEqual((self.atr("Gold"), self.atr("XP"), self.atr("Level")), (0, 0, 1), "łup widać dopiero po walce")
        self.sw.krok(20 + D["publikacja"]["zapas_s"] + 0.5)
        self.assertEqual((self.atr("Gold"), self.atr("XP"), self.atr("Level"), self.atr("XPMax")),
                         (21, 0, 2, LS.xp_do_nastepnego(D, 2)))
        self.assertEqual(self.atr("TokenyKrainy_las"), 1)
        self.assertEqual(self.sw.do_klienta[-1][1], ["awans", 2, 1])
        # awans: 5 samo (rozkład klasy) + 5 do rozdania; „+” zdejmuje punkt i zostaje przy kolejnym awansie
        oczek = LS.rozdziel(D, ROZKLADY_GRY["mag"], LS.pula_sama(D, 2))
        self.assertEqual(self.staty(), oczek)
        self.assertEqual(self.atr("PunktyDoRozdania"), D["punkty"]["na_poziom"])
        # 27.11.2026: przy 0 punktach do rozdania (dźwignia A, BALANS_2711.md) „+” jest cofany — przyjęty tylko z punktem
        plus = 1 if D["punkty"]["na_poziom"] > 0 else 0
        self.g.ustaw("Luck", self.atr("Luck") + 1)
        oczek["szczescie"] += plus
        self.assertEqual(self.staty(), oczek, "„+” z punktem przyjęty, bez punktu cofnięty")
        self.assertEqual(self.atr("PunktyDoRozdania"), D["punkty"]["na_poziom"] - plus)
        self.g.ustaw("Level", 3)
        oczek3 = LS.rozdziel(D, ROZKLADY_GRY["mag"], LS.pula_sama(D, 3))
        oczek3["szczescie"] += plus
        self.assertEqual(self.staty(), oczek3, "awans dopisał różnicę, rozdany punkt został")
        self.assertEqual(self.atr("PunktyDoRozdania"), 2 * D["punkty"]["na_poziom"] - plus)

    def test_8c_pokaz_od_klienta_i_gemy_drzewka(self):
        self.uruchom()
        ev = self.inne["ZdarzeniaStanu"]
        self.assertEqual(self.lup(czas=40.0, gemy=1, zloto=5, doswiadczenie=3), {"ok": True})
        self.sw.krok(0.5)
        ev.na_serwer.odpal(self.g.t, "pokaz")  # za wcześnie (< min_s) — nic
        self.assertEqual(self.atr("Gold"), 0)
        self.g.ustaw("Gems", 990)  # drzewko Pawła odjęło 10 Gemów w tym czasie
        self.sw.krok(D["publikacja"]["min_s"] + D["publikacja"]["odstep_pokaz_s"])
        ev.na_serwer.odpal(self.g.t, "pokaz")
        self.assertEqual((self.atr("Gold"), self.atr("Gems"), self.atr("XP")), (5, 991, 3))
        ev.na_serwer.odpal(self.g.t, 12345.0)  # obce polecenie — pominięte
        self.sw.krok(60)
        self.assertEqual((self.atr("Gold"), self.atr("Gems")), (5, 991), "łup pokazany tylko raz")

    def test_8c2_szybkie_pominiecie_lup_od_razu(self):
        """D-107: walka pominięta zaraz po starcie — "pokaz" przychodzi, zanim łup ma min_s. Łup pokazuje się sam,
        gdy dojrzeje (najwyżej min_s po przyjęciu), bez następnego "pokaz" i bez czekania na czas walki + zapas;
        łup następnej walki (przyjęty po zgłoszeniu) dalej czeka na swój koniec."""
        self.uruchom()
        ev = self.inne["ZdarzeniaStanu"]
        min_s = D["publikacja"]["min_s"]
        self.assertEqual(self.lup(czas=40.0, zloto=5, doswiadczenie=3), {"ok": True})
        self.sw.krok(0.4)
        ev.na_serwer.odpal(self.g.t, "pokaz")          # pominięcie 0,4 s po starcie walki
        self.assertEqual(self.atr("Gold"), 0)
        self.sw.krok(0.3)
        self.assertEqual(self.lup(czas=40.0, zloto=7, doswiadczenie=1), {"ok": True})   # następna walka już trwa
        self.sw.krok(min_s - 0.7 - 0.05)
        self.assertEqual(self.atr("Gold"), 0, "przed min_s jeszcze nic")
        self.sw.krok(0.2)
        self.assertEqual((self.atr("Gold"), self.atr("XP")), (5, 3), "łup pominiętej walki najwyżej min_s po przyjęciu")
        self.sw.krok(min_s + 5)
        self.assertEqual(self.atr("Gold"), 5, "łup następnej walki nie pokazał się w jej trakcie")
        self.sw.krok(40 + D["publikacja"]["zapas_s"])
        self.assertEqual((self.atr("Gold"), self.atr("XP")), (12, 4))

    def test_8d_przegrana_i_kilka_awansow(self):
        self.uruchom()
        self.lup(czas=0.0, wynik="przegrana", zloto=0, tokeny_krainy=0, doswiadczenie=2)
        self.lup(czas=0.0, doswiadczenie=XP1 + XP2 + XP3)
        self.sw.krok(D["publikacja"]["zapas_s"] + 0.5)
        self.assertEqual((self.atr("Level"), self.atr("XP")), (4, 2))
        self.assertEqual(sum(x[1][2] for x in self.sw.do_klienta if x[1][0] == "awans"), 3)
        stan = self.wywolaj("SterowanieSerwera", "stan", self.g.t)
        self.assertEqual(stan["walki"], {"wygrane": 1, "przegrane": 1})
        self.assertEqual(stan["wersja"], D["wersja_profilu"])
        self.assertEqual(stan["poziom"], 4)

    def test_8e_zly_lup_odrzucony(self):
        self.uruchom()
        self.assertEqual(self.lup(zrodlo="Haker"), {"ok": False, "powod": "zle_zrodlo"})
        self.assertEqual(self.lup(zloto=-5), {"ok": False, "powod": "zle_zloto"})
        self.assertEqual(self.lup(doswiadczenie=2.5), {"ok": False, "powod": "zle_doswiadczenie"})
        self.assertEqual(self.wywolaj("PrzyznajLup", "nie-gracz", {"lup": self.LUP, "zrodlo": "LasPasGra"}),
                         {"ok": False, "powod": "zly_gracz"})
        self.sw.krok(100)
        self.assertEqual((self.atr("Gold"), self.atr("XP")), (0, 0))

    def test_8g_wylacznik_statystyk(self):
        self.uruchom(statystyki_klasy=False)
        self.assertEqual(self.staty()["sila"], 20, "wyłączone: zostają wartości testowe Pawła")
        self.g.ustaw("Class", "Scout")
        self.g.ustaw("Level", 3)
        self.assertEqual(self.staty(), {"sila": 20, "kondycja": 16, "inteligencja": 18, "zrecznosc": 12, "szczescie": 7,
                                        "pancerz": 57})
        opis = self.wywolaj("Bohater", self.g.t)
        self.assertEqual((opis["klasa"], opis["poziom"], opis["statystyki"]["pancerz"]), ("zwiadowca", 3, 57))
        # włączenie w czasie gry: od razu rozkład klasy (30.11.2026: bez treningu — sam cel)
        self.k.ustaw("StatystykiKlasy", True)
        cel = LS.rozdziel(D, ROZKLADY_GRY["zwiadowca"], LS.pula_sama(D, 3))
        self.assertEqual(self.atr("Armor"), cel["pancerz"])
        self.assertEqual(self.atr("PunktyDoRozdania"), 0, "punkty za poziomy z czasu wyłączenia nie dochodzą")

    def test_8q_stara_pula_bez_punktow_do_rozdania(self):
        # 27.11.2026 (dźwignia A): profil ze starą pulą do rozdania (np. 45 z czasów 5 na poziom) — przy na_poziom = 0
        # pula znika przy najbliższym przeliczeniu punktów, licznik 0; statystyki z puli rozdzielanej samo
        if D["punkty"]["na_poziom"] != 0:
            self.skipTest("punkty do rozdania włączone w danych")
        self.uruchom()
        self.g.ustaw("Class", "Warrior")
        stan = self.wywolaj("SterowanieSerwera", "stan", self.g.t)
        self.assertIn("punkty", stan)
        self.g.ustaw("Level", 4)
        self.assertEqual(self.atr("PunktyDoRozdania"), 0)
        self.assertEqual(self.staty(), LS.rozdziel(D, ROZKLADY_GRY["wojownik"], LS.pula_sama(D, 4)))
        self.assertEqual(LS.pula_sama(D, 4) - LS.pula_sama(D, 3), D["punkty"]["auto_na_poziom"])

    def test_8p_punkty_do_rozdania(self):
        # D-097: 5 do rozdania za poziom; „+” z punktem przyjęty, bez punktu i spadek cofnięte
        self.uruchom()
        self.g.ustaw("Class", "Warrior")
        n = D["punkty"]["na_poziom"]
        self.g.ustaw("Level", 4)
        self.assertEqual(self.atr("PunktyDoRozdania"), 3 * n)
        baza = self.staty()
        for _ in range(3 * n):
            self.g.ustaw("Intelligence", self.atr("Intelligence") + 1)
        self.assertEqual(self.atr("Intelligence"), baza["inteligencja"] + 3 * n)
        self.assertEqual(self.atr("PunktyDoRozdania"), 0)
        przed = len([x for x in self.sw.do_klienta if x[1] == ["brak_punktow"]])
        self.g.ustaw("Strength", self.atr("Strength") + 1)
        self.assertEqual(self.atr("Strength"), baza["sila"], "bez punktu — cofnięte")
        self.g.ustaw("Strength", self.atr("Strength") - 3)
        self.assertEqual(self.atr("Strength"), baza["sila"], "spadek — cofnięty")
        self.g.ustaw("Strength", "x")
        self.assertEqual(self.atr("Strength"), baza["sila"])
        self.assertEqual(len([x for x in self.sw.do_klienta if x[1] == ["brak_punktow"]]), przed + 1)
        # dwa punkty naraz przy jednym w puli — cofnięte w całości
        self.g.ustaw("Level", 5)
        self.g.ustaw("Luck", self.atr("Luck") + n + 1)
        self.assertEqual(self.atr("PunktyDoRozdania"), n)
        stan = self.wywolaj("SterowanieSerwera", "stan", self.g.t)
        self.assertEqual(stan["punkty"]["rozdane"]["inteligencja"], 3 * n)
        self.assertEqual((stan["punkty"]["pula"], stan["punkty"]["poziom"]), (n, 5))
        # bohater walki ma rozdane punkty
        opis = self.wywolaj("Bohater", self.g.t)
        self.assertEqual(opis["statystyki"]["inteligencja"], self.atr("Intelligence"))
        # wyłącznik: „+” za darmo, pula samo rozdzielana 10 na poziom, licznik schowany
        self.k.ustaw(D["punkty"]["atrybut_wylacznika"], False)
        self.assertIsNone(self.atr("PunktyDoRozdania"))
        przed_plus = self.atr("Luck")
        self.g.ustaw("Luck", przed_plus + 1)
        self.assertEqual(self.atr("Luck"), przed_plus + 1)
        self.g.ustaw("Level", 6)
        self.assertIsNone(self.atr("PunktyDoRozdania"))
        # ponowne włączenie: obecne wartości przyjęte, pula samo rozdzielana znów 5 na poziom, punkty od poziomu 6
        self.k.ustaw(D["punkty"]["atrybut_wylacznika"], None)
        self.assertEqual(self.atr("PunktyDoRozdania"), n)
        self.assertEqual(self.k.atrybuty["LicznikCofnietychPunktow"], 4)
        self.assertEqual(self.ostrzezenia(), [])

    def wydaj(self, ile, zrodlo="PetyProba", cel="jajko_lesne"):
        return self.wywolaj("WydajZloto", self.g.t, {"ile": ile, "zrodlo": zrodlo, "cel": cel})

    def test_8i_wydawanie_zlota(self):
        self.uruchom()
        self.g.ustaw("Gold", 500)
        self.assertEqual(self.wydaj(300), {"ok": True, "zloto": 200, "ile": 300, "licznik": 1})
        self.assertEqual(self.atr("Gold"), 200)
        # za mało: odmowa z brakującą kwotą, Złoto bez zmiany
        self.assertEqual(self.wydaj(300), {"ok": False, "powod": "za_malo", "brakuje": 100, "zloto": 200, "ile": 300})
        self.assertEqual(self.atr("Gold"), 200)
        # złe wywołania: nic nie znika
        self.assertEqual(self.wydaj(300, zrodlo="Haker")["powod"], "zle_zrodlo")
        for zla in (0, -50, 2.5, "100"):
            self.assertEqual(self.wydaj(zla)["powod"], "zla_kwota", zla)
        self.assertEqual(self.wydaj(10, cel="jajko lesne")["powod"], "zly_cel")
        self.assertEqual(self.wywolaj("WydajZloto", "nie-gracz", {"ile": 1, "zrodlo": "PetyProba", "cel": "x"})["powod"],
                         "zly_gracz")
        self.assertEqual(self.atr("Gold"), 200)
        # dwa wydatki „naraz” (jeden po drugim w tej samej klatce) — drugi już nie ma z czego
        self.assertTrue(self.wydaj(150)["ok"])
        self.assertEqual(self.wydaj(150)["powod"], "za_malo")
        self.assertEqual(self.atr("Gold"), 50)
        # łup czekający na pokazanie (> min_s po walce) wchodzi do Złota przed wydatkiem
        self.lup(czas=40.0, zloto=300)
        self.sw.krok(D["publikacja"]["min_s"] + 0.1)
        self.assertEqual(self.wydaj(300), {"ok": True, "zloto": 50, "ile": 300, "licznik": 3})
        self.assertEqual(self.k.atrybuty["LicznikWydatkow"], 3)
        # Kowal (18.11.2026, D-102): drugi pakiet z prawem wydawania, cele „ulepszenie” i „zakup_przedmiotu”
        self.assertEqual(self.wydaj(20, zrodlo="KowalProba", cel="ulepszenie"), {"ok": True, "zloto": 30, "ile": 20, "licznik": 1})
        self.assertEqual(self.wydaj(30, zrodlo="KowalProba", cel="zakup_przedmiotu")["zloto"], 0)
        self.assertEqual(self.wydaj(1, zrodlo="KowalProba", cel="ulepszenie")["powod"], "za_malo")
        self.assertEqual(self.k.atrybuty["LicznikWydatkow"], 5)
        self.assertEqual(self.ostrzezenia(), [])

    def test_8i2_bon_poradnika(self):
        """14.12.2026 (swiat/poradnik, prototyp u Karola): bon na jedną akcję — wydatek z tego źródła na ten cel za 0,
        drugi już płatny; bon innego celu nie działa; przeterminowany nie obniża kwoty; Pety "kup" też korzysta."""
        self.uruchom()
        self.g.ustaw("Gold", 0)
        bon = lambda **z: self.wywolaj("SterowanieSerwera", "bon", self.g.t, dict({"zrodlo": "Kuznia", "cel": "wykucie", "s": 60}, **z))
        self.assertEqual(bon(), {"ok": True, "bony": 1})
        self.assertEqual(bon(zrodlo="Haker")["powod"], "zle_zrodlo")
        self.assertEqual(bon(s=0)["powod"], "zly_czas")
        # inny cel tego samego źródła — płatny (za mało Rybek), bon zostaje
        self.assertEqual(self.wydaj(80, zrodlo="Kuznia", cel="zaklecie")["powod"], "za_malo")
        self.assertEqual(self.wydaj(50, zrodlo="Kuznia", cel="wykucie"), {"ok": True, "zloto": 0, "ile": 0, "licznik": 1})
        self.assertEqual(self.k.atrybuty["LicznikBonow"], 1)
        self.assertEqual(self.wydaj(50, zrodlo="Kuznia", cel="wykucie")["powod"], "za_malo")      # drugi raz już płatny
        # przeterminowany: znika, kwota bez zmian
        self.assertTrue(bon(s=5)["ok"])
        self.sw.krok(6)
        self.assertEqual(self.wydaj(50, zrodlo="Kuznia", cel="wykucie")["powod"], "za_malo")
        self.assertEqual(self.wydaj(50, zrodlo="Kuznia", cel="wykucie")["powod"], "za_malo")
        # jajko przez Pety "kup" (to samo wydajZloto)
        self.assertTrue(bon(zrodlo="PetyProba", cel="jajko_lesne")["ok"])
        w = self.pety("kup", {"ile": 300, "zrodlo": "PetyProba", "cel": "jajko_lesne", "pet": "zoledziak",
                              "premia": {"zloto": 0.05, "doswiadczenie": 0}})
        self.assertTrue(w["ok"], w)
        self.assertEqual((w["ile"], w["zloto"]), (0, 0))
        # nil zdejmuje bony; bon dla „pierwszego gracza” zamiast podanego — odmowa
        self.assertTrue(bon()["ok"])
        self.assertEqual(self.wywolaj("SterowanieSerwera", "bon", self.g.t, None), {"ok": True, "bony": 0})
        self.assertEqual(self.wydaj(50, zrodlo="Kuznia", cel="wykucie")["powod"], "za_malo")
        self.assertEqual(self.wywolaj("SterowanieSerwera", "bon", "nie-gracz", {"zrodlo": "Kuznia", "cel": "wykucie", "s": 9})["powod"],
                         "zly_gracz")
        # maks: bon na jedną sakwę nie pokrywa dziesięciu (wydatek za 1200 płatny, bon znika), a jedną tak
        self.g.ustaw("Gold", 0)
        self.assertTrue(bon(zrodlo="Bizuteria", cel="sakwa", maks=120)["ok"])
        self.assertEqual(self.wydaj(1200, zrodlo="Bizuteria", cel="sakwa")["powod"], "za_malo")
        self.assertTrue(bon(zrodlo="Bizuteria", cel="sakwa", maks=120)["ok"])
        self.assertEqual(self.wydaj(120, zrodlo="Bizuteria", cel="sakwa")["ile"], 0)
        # dar poradnika: nagroda ze źródła „Poradnik” (Diamenty na pierwszy węzeł drzewka)
        gemy = self.atr("Gems") or 0
        lup = {"zloto": 0, "doswiadczenie": 0, "tokeny_krainy": 0, "gemy": 10, "shard_ewolucji": 0, "kraina": ""}
        self.assertTrue(self.wywolaj("SterowanieSerwera", "nagroda", self.g.t, lup, "Poradnik")["ok"])
        self.assertEqual(self.atr("Gems"), gemy + 10)
        self.assertEqual(self.ostrzezenia(), [])

    def test_8i3_blokada_poradnika(self):
        """16.12.2026 (D-292, Karol: „nic za darmo… nie pozwalajmy graczowi handlować ani nic przed przejściem
        poradnika”): blokada — Rybki tylko na wydatek kroku (pełna cena, maks), bez sprzedaży, bez kary; nil zdejmuje."""
        self.uruchom()
        self.g.ustaw("Gold", 1000)
        blok = lambda b: self.wywolaj("SterowanieSerwera", "poradnik", self.g.t, b)
        self.assertEqual(blok({"wolno": [{"zrodlo": "Kuznia", "cel": "wykucie"}]}), {"ok": True, "blokada": True})
        self.assertEqual(blok({"wolno": [{"zrodlo": "Haker", "cel": "x"}]})["powod"], "zly_wydatek")
        self.assertEqual(blok({"wolno": [{"zrodlo": "Kuznia", "cel": "x", "maks": -1}]})["powod"], "zly_maks")
        self.assertEqual(self.wywolaj("SterowanieSerwera", "poradnik", "nie-gracz", {"wolno": []})["powod"], "zly_gracz")
        # zła blokada nie zdjęła poprzedniej: wykucie płatne w pełni, zaklęcie odrzucone z atrybutem odmowy
        self.assertEqual(self.wydaj(100, zrodlo="Kuznia", cel="wykucie")["zloto"], 900)
        self.assertEqual(self.wydaj(150, zrodlo="Kuznia", cel="zaklecie")["powod"], "poradnik")
        self.assertTrue(str(self.atr("PoradnikOdmowa")).startswith("wydatek:"))
        self.assertEqual(self.atr("Gold"), 900)
        # maks: jedna sakwa tak, dziesięć nie
        self.assertTrue(blok({"wolno": [{"zrodlo": "Bizuteria", "cel": "sakwa", "maks": 120}]})["ok"])
        self.assertEqual(self.wydaj(1080, zrodlo="Bizuteria", cel="sakwa")["powod"], "poradnik")
        self.assertEqual(self.wydaj(120, zrodlo="Bizuteria", cel="sakwa")["zloto"], 780)
        # krok bez wydatku: nic nie przechodzi, także jajko przez Pety "kup"
        self.assertTrue(blok({"wolno": []})["ok"])
        w = self.pety("kup", {"ile": 300, "zrodlo": "PetyProba", "cel": "jajko_lesne", "pet": "zoledziak",
                              "premia": {"zloto": 0.05, "doswiadczenie": 0}})
        self.assertEqual(w["powod"], "poradnik")
        # sprzedaż (przychód kuźni) odrzucona, zagroda petów płaci dalej
        self.assertEqual(self.pety("przychod", {"ile": 40, "zrodlo": "Kuznia", "cel": "sprzedaz"})["powod"], "poradnik")
        self.assertTrue(str(self.atr("PoradnikOdmowa")).startswith("sprzedaz:"))
        self.assertTrue(self.pety("przychod", {"ile": 5, "zrodlo": "PetyProba", "cel": "zagroda"})["ok"])
        self.assertEqual(self.atr("Gold"), 785)
        # Paweł 22.12.2026 (uwaga Karola): pet z jajka kupionego w poradniku czeka w plecaku — zakłada go gracz
        self.assertTrue(blok({"wolno": [{"zrodlo": "PetyProba", "cel": "jajko_lesne"}]})["ok"])
        w = self.pety("kup", {"ile": 300, "zrodlo": "PetyProba", "cel": "jajko_lesne", "pet": "zoledziak",
                              "premia": {"zloto": 0.05, "doswiadczenie": 0}})
        self.assertTrue(w["ok"], w)
        self.assertEqual((self.atr("PetyLiczba"), self.atr("PetAktywny")), (1, None))
        self.g.ustaw("Gold", 785)
        # po poradniku: nil zdejmuje blokadę
        self.assertEqual(blok(None), {"ok": True, "blokada": False})
        self.assertEqual(self.wydaj(150, zrodlo="Kuznia", cel="zaklecie")["zloto"], 635)
        self.assertEqual(self.ostrzezenia(), [])

    def pety(self, polecenie, info=None):
        return self.wywolaj("Pety", polecenie, self.g.t, info)

    def test_8j_pety_kup_aktywny_premia_przy_lupie(self):
        self.uruchom()
        self.assertEqual((self.atr("PetyLiczba"), self.atr("PetAktywny")), (0, None))
        self.g.ustaw("Gold", 1000)
        kup = {"ile": 300, "zrodlo": "PetyProba", "cel": "jajko_lesne", "pet": "zoledziak",
               "premia": {"zloto": 0.2, "doswiadczenie": 0}}
        w = self.pety("kup", kup)
        self.assertEqual((w["ok"], w["nowy"], w["kopie"], w["aktywny"], w["zloto"], w["licznik"]),
                         (True, True, 1, "zoledziak", 700, 1))
        self.assertEqual((self.atr("PetyLiczba"), self.atr("PetAktywny")), (1, "zoledziak"))
        w = self.pety("kup", dict(kup, pet="lisciolis", premia={"zloto": 0.12}))
        self.assertEqual((w["nowy"], w["aktywny"], w["zloto"]), (True, "zoledziak", 400), "pierwszy pet zostaje aktywny")
        w = self.pety("kup", kup)
        self.assertEqual((w["nowy"], w["kopie"], w["zloto"]), (False, 2, 100))
        # za mało Złota: bez peta i bez zmiany Złota
        w = self.pety("kup", kup)
        self.assertEqual((w["ok"], w["powod"], w["brakuje"]), (False, "za_malo", 200))
        st = self.pety("stan")
        self.assertEqual((st["kopie"], st["aktywny"], st["wydatki"], st["zloto"]),
                         ({"zoledziak": 2, "lisciolis": 1}, "zoledziak", {"jajko_lesne": 3}, 100))
        # złe zakupy
        self.assertEqual(self.pety("kup", dict(kup, pet="zly pet"))["powod"], "zly_pet")
        self.assertEqual(self.pety("kup", dict(kup, premia={"zloto": 0.9}))["powod"], "zla_premia")
        self.assertEqual(self.pety("kup", dict(kup, ile=0))["powod"], "zla_kwota")
        self.assertEqual(self.pety("cos", {})["powod"], "nieznane_polecenie")
        self.assertEqual(self.atr("Gold"), 100)
        # premia aktywnego peta przy łupie: +20% Złota (21 → +4), komunikat "premia" przy pokazaniu
        self.assertEqual(self.lup(czas=0.0), {"ok": True})
        self.sw.krok(D["publikacja"]["zapas_s"] + 0.5)
        self.assertEqual(self.atr("Gold"), 100 + 21 + 4)
        self.assertIn(["premia", 4, 0, "zoledziak"], [x[1] for x in self.sw.do_klienta])
        # zmiana aktywnego: tylko posiadany pet; odstawienie zeruje premię
        self.assertEqual(self.pety("aktywny", {"pet": "jelonek_gaju", "premia": {"zloto": 0.2}})["powod"], "nie_masz")
        self.assertEqual(self.pety("aktywny", {"pet": "lisciolis", "premia": {"zloto": 0.12}}),
                         {"ok": True, "aktywny": "lisciolis"})
        self.assertEqual(self.atr("PetAktywny"), "lisciolis")
        self.assertEqual(self.pety("aktywny", {"odstaw": True}), {"ok": True})
        self.assertEqual((self.atr("PetAktywny"), self.atr("PetyLiczba")), (None, 3))
        przed = len(self.sw.do_klienta)
        self.lup(czas=0.0)
        self.sw.krok(D["publikacja"]["zapas_s"] + 0.5)
        self.assertEqual(self.atr("Gold"), 125 + 21, "bez peta — bez premii")
        self.assertFalse(any(x[1][0] == "premia" for x in self.sw.do_klienta[przed:]))
        self.assertEqual(self.wywolaj("SterowanieSerwera", "stan", self.g.t)["wersja"], D["wersja_profilu"])
        self.assertEqual(self.ostrzezenia(), [])

    def mody(self, polecenie, zrodlo=None, mod=None):
        return self.wywolaj("Modyfikatory", polecenie, self.g.t, zrodlo, mod)

    def test_8j4_nagroda_questu_bez_premii_i_walki(self):
        """30.11.2026 (przegląd gry): SterowanieSerwera("nagroda", gracz, lup, zrodlo) — quest albo plansza: Rybki, Gemy i
        XP bez premii z modyfikatorów i bez licznika walk (dawne „przyznaj” udawało wygraną walkę); obce źródło — odmowa."""
        self.uruchom()
        self.g.ustaw("Gold", 50)
        self.assertEqual(self.wywolaj("Modyfikatory", "ustaw", self.g.t, "pety", {"lup": {"zloto": 0.5}})["ok"], True)
        lup = {"zloto": 200, "gemy": 3, "doswiadczenie": 0, "tokeny_krainy": 0, "kraina": ""}
        w = self.wywolaj("SterowanieSerwera", "nagroda", self.g.t, lup, "Questy")
        self.assertTrue(w["ok"], w)
        self.assertEqual(self.atr("Gold"), 250, "bez premii +50% (to nie łup z walki)")
        st = self.wywolaj("SterowanieSerwera", "stan", self.g.t)
        self.assertEqual((st["walki"]["wygrane"], st["walki"]["przegrane"]), (0, 0), "nagroda to nie walka")
        self.assertEqual(self.wywolaj("SterowanieSerwera", "nagroda", self.g.t, lup, "LasPasGra")["powod"], "zle_zrodlo")
        self.assertEqual(self.wywolaj("SterowanieSerwera", "nagroda", self.g.t, lup, None)["powod"], "zle_zrodlo")
        self.assertEqual(self.atr("Gold"), 250)
        self.assertEqual(self.ostrzezenia(), [])

    def test_8j2_przychod_zagrody(self):
        """25.11.2026: Pety("przychod") — Rybki (atrybut Gold) spoza walki od zarejestrowanego źródła (zagroda petów):
        dopisane od razu, do profilu, bez premii z modyfikatorów, bez licznika walk; złe dane = odmowa bez zmian."""
        self.uruchom()
        self.g.ustaw("Gold", 50)
        self.assertEqual(self.wywolaj("Modyfikatory", "ustaw", self.g.t, "pety", {"lup": {"zloto": 0.5}})["ok"], True)
        dobry = {"ile": 7, "zrodlo": "PetyProba", "cel": "zagroda"}
        w = self.pety("przychod", dobry)
        self.assertEqual((w["ok"], w["zloto"], w["ile"]), (True, 57, 7))
        self.assertEqual(self.atr("Gold"), 57, "bez premii +50% z modyfikatora (to nie łup z walki)")
        st = self.wywolaj("SterowanieSerwera", "stan", self.g.t)
        self.assertEqual((st["zloto"], st["walki"]["wygrane"], st["walki"]["przegrane"]), (57, 0, 0))
        self.assertEqual(self.k.atrybuty.get("LicznikPrzychodow"), 1)
        for zle, powod in ((dict(dobry, ile=0), "zla_kwota"), (dict(dobry, ile=2.5), "zla_kwota"),
                           (dict(dobry, ile=D["przychody"]["kwota_maks"] + 1), "zla_kwota"),
                           (dict(dobry, zrodlo="KowalProba"), "zle_zrodlo"), (dict(dobry, cel="zle cel"), "zly_cel")):
            self.assertEqual(self.pety("przychod", zle)["powod"], powod, zle)
        self.assertEqual(self.atr("Gold"), 57)
        # górna granica waluty jak przy łupie
        self.g.ustaw("Gold", D["limity"]["waluta_maks"] - 3)
        self.assertEqual(self.pety("przychod", dobry)["zloto"], D["limity"]["waluta_maks"])

    def test_8j3_sprzedaz_petow(self):
        """26.11.2026: Pety("sprzedaj") — kopie zabrane i Rybki dopisane jednym wywołaniem; za mało kopii albo ostatnia
        kopia peta za graczem = odmowa bez żadnej zmiany; pet bez kopii znika z profilu; złe dane = odmowa."""
        self.uruchom()
        self.g.ustaw("Gold", 1000)
        kup = {"ile": 100, "zrodlo": "PetyProba", "cel": "jajko_lesne", "pet": "zoledziak", "premia": {"zloto": 0.02}}
        for pet in ("zoledziak", "zoledziak", "zoledziak", "lisciolis"):
            self.assertTrue(self.pety("kup", dict(kup, pet=pet))["ok"])
        self.assertEqual((self.atr("Gold"), self.atr("PetyLiczba"), self.atr("PetAktywny")), (600, 4, "zoledziak"))
        sprz = {"pety": {"zoledziak": 2, "lisciolis": 1}, "ile": 111, "zrodlo": "PetyProba", "cel": "sprzedaz_petow"}
        w = self.pety("sprzedaj", sprz)
        self.assertEqual((w["ok"], w["zloto"], w["ile"], w["kopie"]), (True, 711, 111, {"zoledziak": 1}))
        self.assertEqual((self.atr("Gold"), self.atr("PetyLiczba"), self.atr("PetAktywny")), (711, 1, "zoledziak"))
        self.assertEqual(self.k.atrybuty.get("LicznikSprzedazy"), 1)
        # ostatnia kopia aktywnego peta, za mało kopii, pet spoza profilu — bez zmian
        for zle, powod in (({"zoledziak": 1}, "aktywny"), ({"zoledziak": 2}, "nie_masz"), ({"lisciolis": 1}, "nie_masz")):
            w = self.pety("sprzedaj", dict(sprz, pety=zle, ile=5))
            self.assertEqual((w["ok"], w["powod"]), (False, powod), zle)
        self.assertEqual((self.atr("Gold"), self.atr("PetyLiczba")), (711, 1))
        # złe dane
        for zle, powod in ((dict(sprz, pety={}), "zle_pety"), (dict(sprz, pety={"zoledziak": 0}), "zle_pety"),
                           (dict(sprz, ile=0), "zla_kwota"), (dict(sprz, zrodlo="KowalProba"), "zle_zrodlo"),
                           (dict(sprz, cel="zly cel"), "zly_cel")):
            self.assertEqual(self.pety("sprzedaj", zle)["powod"], powod, zle)
        st = self.pety("stan")
        self.assertEqual((st["kopie"], st["zloto"]), ({"zoledziak": 1}, 711))
        self.assertEqual(self.ostrzezenia(), [])

    def test_8j4_darmowa_kopia_peta(self):
        """22.12.2026 (TWIN YOLK): Pety("dodaj") — kopia bez wydatku i bez licznika ceny jajka, pet za graczem bez zmian,
        limity jak przy zakupie, złe dane = odmowa."""
        maks = 12
        self.uruchom(kopii_maks=maks)
        self.g.ustaw("Gold", 1000)
        kup = {"ile": 100, "zrodlo": "PetyProba", "cel": "jajko_lesne", "pet": "zoledziak", "premia": {"zloto": 0.02}}
        self.assertTrue(self.pety("kup", kup)["ok"])
        dodaj = {"pet": "lisciolis", "zrodlo": "PetyProba", "cel": "jajko_lesne"}
        w = self.pety("dodaj", dodaj)
        self.assertEqual((w["ok"], w["pet"], w["nowy"], w["kopie"], w["aktywny"]), (True, "lisciolis", True, 1, "zoledziak"))
        w = self.pety("dodaj", dodaj)
        self.assertEqual((w["ok"], w["nowy"], w["kopie"]), (True, False, 2))
        st = self.pety("stan")
        self.assertEqual((st["kopie"], st["zloto"], st["wydatki"]),
                         ({"zoledziak": 1, "lisciolis": 2}, 900, {"jajko_lesne": 1}))
        self.assertEqual((self.atr("PetyLiczba"), self.atr("PetAktywny")), (3, "zoledziak"))
        for zle in (dict(dodaj, pet="zly pet"), dict(dodaj, pet=5), {"pet": "lisciolis"}):
            self.assertEqual(self.pety("dodaj", zle)["ok"], False, zle)
        for _ in range(maks - 2):
            self.assertTrue(self.pety("dodaj", dodaj)["ok"])
        self.assertEqual(self.pety("dodaj", dodaj)["powod"], "limit_petow")
        self.assertEqual(self.pety("stan")["kopie"]["lisciolis"], maks)
        self.assertEqual(self.ostrzezenia(), [])

    def test_8l_umiejetnosci_z_drzewka(self):
        """D-325 (22.12.2026): serwer stanu przepuszcza do walki KAŻDĄ umiejętność, którą da się założyć z drzewka — także
        czwarte umiejętności ścieżek i super; cudza klasa odpada. (Wpadka: lista miała tylko trzy pierwsze na klasę.)"""
        self.uruchom()
        with open(os.path.join(REPO, "src", "shared", "SkilleDane.luau"), encoding="utf-8") as f:
            drzewko = set(re.findall(r'walka = "([a-z_]+)", rodzaj = "(?:ACTIVE|ULTIMATE)"', f.read()))
        self.assertEqual({u for l in D["umiejetnosci_drzewka"].values() for u in l}, drzewko)
        self.assertEqual(len(drzewko), 21)
        for klasa_gracza, klasa in (("Warrior", "wojownik"), ("Scout", "zwiadowca"), ("Mage", "mag")):
            self.g.ustaw("Class", klasa_gracza)
            for u in sorted(drzewko):
                self.g.ustaw("SkillLoadoutSilnik", json.dumps([u]))
                opis = self.wywolaj("Bohater", self.g.t)
                oczek = [u] if u in D["umiejetnosci_drzewka"][klasa] else []
                self.assertEqual(norm(opis.get("umiejetnosci") or []), norm(oczek), (klasa, u))
                if oczek:
                    silnik.sprawdz_postac(opis, "gracz")
        self.assertEqual(self.ostrzezenia(), [])

    def test_8m_modyfikatory(self):
        # Sygnaly/Modyfikatory (18.11.2026): jeden wpis na źródło, złożenie w bohaterze walki i w premii do łupu
        self.uruchom()
        self.g.ustaw("Class", "Warrior")
        bez = self.wywolaj("Bohater", self.g.t)
        self.assertNotIn("pet", bez)
        self.assertNotIn("premie", bez)
        kowal = {"statystyki": {"Strength": 4}, "bron": 6, "pancerz": 3, "tarcza": 0.05, "pasywki": ["furia", "seria"]}
        self.assertEqual(self.mody("ustaw", "kowal", kowal), {"ok": True})
        pety = {"procent": {"Strength": 0.1}, "lup": {"zloto": 0.2}}
        self.assertEqual(self.mody("ustaw", "pety", pety), {"ok": True})
        opis = self.wywolaj("Bohater", self.g.t)
        # D-272 (14.12.2026): wpis kowala (sprzęt) idzie do złożenia × mnożnik sprzętu — Siła 4 → 10, broń 6 → 15
        kowal_x = LS.sprzet_ze_skala(D, "kowal", LS.czysty_modyfikator(D, kowal)[0])
        oczek = LS.opis_z_modyfikatorami(D, bez, LS.zloz_modyfikatory(D, [kowal_x, LS.czysty_modyfikator(D, pety)[0]]))
        self.assertEqual(norm(opis), norm(oczek))
        self.assertEqual(opis["statystyki"]["sila"], bez["statystyki"]["sila"] + kowal_x["statystyki"]["Strength"])
        self.assertEqual(kowal_x["statystyki"]["Strength"], 10)
        self.assertEqual(opis["pet"], {"sila": 0.1})
        self.assertEqual(opis["premie"], {"cios_zwykly": 0.13}, "Seria to pasywka Zwiadowcy — Wojownik jej nie dostaje")
        silnik.sprawdz_postac(opis, "gracz")
        cz = self.mody("czytaj")
        self.assertEqual((cz["ok"], cz["zrodla"], cz["bron"], cz["lup"]["zloto"]), (True, ["kowal", "pety"], 15, 0.2))  # D-272: broń kowala 6 × 2,5
        # kolejne ustaw zastępuje wpis źródła; złe wpisy odrzucone z powodem, stary wpis zostaje
        self.assertEqual(self.mody("ustaw", "kowal", {"bron": 2}), {"ok": True})
        self.assertEqual(self.mody("czytaj")["bron"], 5)  # D-272: 2 × 2,5
        for zly, powod in (({"pasywki": ["wskrzeszenie"]}, "nieznana_pasywka"), ({"statystyki": {"Mana": 1}}, "zla_statystyka"),
                           ({"lup": {"zloto": 0.9}}, "zly_lup"), ({"bron": "5"}, "zle_bron"), ({"x": 1}, "nieznane_pole"),
                           ("mod", "zly_mod")):
            self.assertEqual(self.mody("ustaw", "kowal", zly), {"ok": False, "powod": powod}, zly)
        self.assertEqual(self.mody("ustaw", "kowal", {"zaklecie": "lod"}), {"ok": False, "powod": "nieznane_zaklecie"})
        self.assertEqual(self.mody("ustaw", "zle zrodlo", {}), {"ok": False, "powod": "zle_zrodlo"})
        self.assertEqual(self.wywolaj("Modyfikatory", "ustaw", "nie-gracz", "kowal", {}), {"ok": False, "powod": "zly_gracz"})
        self.assertEqual(self.mody("czytaj")["bron"], 5)  # D-272: 2 × 2,5
        # premia do łupu = złożenie (pety 0,2 + kowal 0,1); komunikat "premia" tylko z części petów
        self.mody("ustaw", "kowal", {"lup": {"zloto": 0.1}})
        self.g.ustaw("Gold", 0)
        self.lup(czas=0.0, zloto=100)
        self.sw.krok(D["publikacja"]["zapas_s"] + 0.5)
        self.assertEqual(self.atr("Gold"), 130)
        self.assertIn(["premia", 20, 0, None], [x[1] for x in self.sw.do_klienta])
        # zaklęcie broni (pety D-101: żywioły): kilka źródeł — wygrywa pierwsze według nazwy źródła („kowal” < „pety”)
        self.assertEqual(self.mody("ustaw", "pety", dict(pety, zaklecie="trucizna")), {"ok": True})
        self.assertEqual(self.wywolaj("Bohater", self.g.t)["bron"]["zaklecie"], "trucizna")
        self.assertEqual(self.mody("ustaw", "kowal", {"lup": {"zloto": 0.1}, "zaklecie": "podpalenie"}), {"ok": True})
        opis_z = self.wywolaj("Bohater", self.g.t)
        self.assertEqual((opis_z["bron"]["zaklecie"], self.mody("czytaj")["zaklecie"]), ("podpalenie", "podpalenie"))
        silnik.sprawdz_postac(opis_z, "gracz")
        # silnik naprawdę podpala (25% przy ciosie gracza) — w kilku walkach jest choć jedno podpalenie od gracza
        podpalenia = sum(1 for ziarno in range(1, 11)
                         for e in silnik.symuluj(opis_z, {"potwor": "lesny_slime", "poziom": 1}, ziarno)["dziennik"]
                         if e.get("efekt") == "podpalenie" and e.get("kto") == "gracz")
        self.assertGreater(podpalenia, 0)
        self.mody("ustaw", "kowal", {"lup": {"zloto": 0.1}})
        self.mody("ustaw", "pety", pety)
        # usuń: źródło znika ze złożenia
        self.assertEqual(self.mody("usun", "kowal"), {"ok": True, "bylo": True})
        self.assertEqual(self.mody("usun", "kowal"), {"ok": True, "bylo": False})
        self.assertEqual(self.mody("czytaj")["zrodla"], ["pety"])
        # limit źródeł
        for i in range(D["modyfikatory"]["zrodel_maks"] - 1):
            self.assertEqual(self.mody("ustaw", "z%d" % i, {}), {"ok": True})
        self.assertEqual(self.mody("ustaw", "jeszcze", {}), {"ok": False, "powod": "za_duzo_zrodel"})
        self.assertEqual(self.ostrzezenia(), [])

    def test_8n_dawna_premia_peta_do_przejecia(self):
        # zgodność wstecz: premia z Pety("kup"/"aktywny") liczy się jako źródło "pety", dopóki pakiet petów nie zawoła
        # Modyfikatory dla "pety" — wtedy liczy się tylko jego wpis (bez podwójnej premii)
        self.uruchom()
        self.g.ustaw("Gold", 300)
        self.wywolaj("Pety", "kup", self.g.t, {"ile": 300, "zrodlo": "PetyProba", "cel": "jajko_lesne", "pet": "zoledziak",
                                               "premia": {"zloto": 0.2, "doswiadczenie": 0}})
        cz = self.mody("czytaj")
        self.assertEqual((cz["zrodla"], cz["lup"]["zloto"]), (["pety"], 0.2))
        self.lup(czas=0.0, zloto=100)
        self.sw.krok(D["publikacja"]["zapas_s"] + 0.5)
        self.assertEqual(self.atr("Gold"), 120)
        self.assertIn(["premia", 20, 0, "zoledziak"], [x[1] for x in self.sw.do_klienta])
        self.assertEqual(self.mody("ustaw", "pety", {"lup": {"zloto": 0.05}, "procent": {"Luck": 0.1}}), {"ok": True})
        cz = self.mody("czytaj")
        self.assertEqual((cz["zrodla"], cz["lup"]["zloto"], cz["procent"]), (["pety"], 0.05, {"Luck": 0.1}))
        self.mody("usun", "pety")
        self.assertEqual(self.mody("czytaj")["lup"]["zloto"], 0, "przejęte — dawna premia już nie wraca")
        self.assertEqual(self.ostrzezenia(), [])

    def pakiet(self, polecenie, pakiet="kowal", tabela=None):
        return self.wywolaj("DanePakietu", polecenie, self.g.t, pakiet, tabela)

    def test_8o_dane_pakietu(self):
        # Sygnaly/DanePakietu (18.11.2026): profil.pakiety[pakiet], kopia przy zapisie i odczycie, limity
        self.uruchom()
        self.assertIsNone(self.pakiet("czytaj"))
        dane = {"przedmioty": [{"id": "miecz", "plus": 2}], "zloto_wydane": 150, "ok": True}
        self.assertEqual(self.pakiet("zapisz", tabela=dane), {"ok": True})
        self.assertEqual(self.pakiet("czytaj"), dane)
        stan = self.wywolaj("SterowanieSerwera", "stan", self.g.t)
        self.assertEqual((stan["wersja"], stan["pakiety"]["kowal"]), (D["wersja_profilu"], dane))
        self.assertEqual(D["wersja_profilu"], 4)
        for zla, powod in (({"x": "y" * (D["pakiety"]["napis_maks"] + 1)}, "za_dlugi_napis"), ("napis", "zly_typ"),
                           (list(range(D["pakiety"]["wartosci_maks"])), "za_duzo")):
            self.assertEqual(self.pakiet("zapisz", tabela=zla), {"ok": False, "powod": powod})
        self.assertEqual(self.pakiet("czytaj"), dane, "zły zapis niczego nie zmienia")
        self.assertEqual(self.pakiet("zapisz", pakiet="zly pakiet", tabela={}), {"ok": False, "powod": "zly_pakiet"})
        self.assertIsNone(self.pakiet("czytaj", pakiet="zly pakiet"))
        self.assertEqual(self.pakiet("zapisz", tabela=None), {"ok": True})
        self.assertIsNone(self.pakiet("czytaj"))
        for i in range(D["pakiety"]["pakietow_maks"]):
            self.assertEqual(self.pakiet("zapisz", pakiet="p%d" % i, tabela={"i": i}), {"ok": True})
        self.assertEqual(self.pakiet("zapisz", pakiet="nowy", tabela={}), {"ok": False, "powod": "za_duzo_pakietow"})
        self.assertEqual(self.pakiet("zapisz", pakiet="p3", tabela={"i": 33}), {"ok": True}, "istniejący wolno nadpisać")
        self.assertEqual(self.ostrzezenia(), [])

    def test_8q_gemy_za_poziom_i_straznika(self):
        # D-099: +Gemy za każdy awans i za pierwsze pokonanie strażnika każdego biomu (raz na gatunek)
        self.uruchom()
        g0 = self.atr("Gems")
        self.g.ustaw("Level", 4)
        self.assertEqual(self.atr("Gems"), g0 + 3 * D["gemy"]["za_poziom"])
        self.g.ustaw("Level", 2)  # spadek (tester) niczego nie zabiera i nie daje
        self.g.ustaw("Level", 4)
        self.assertEqual(self.atr("Gems"), g0 + 3 * D["gemy"]["za_poziom"])
        g1 = self.atr("Gems")

        def walka(gatunek, wynik="wygrana", zrodlo="LasPasGra"):
            w = self.wywolaj("PrzyznajLup", self.g.t, {"lup": dict(self.LUP, doswiadczenie=0), "wynik": wynik, "czas": 0,
                                                       "zrodlo": zrodlo, "gatunek": gatunek, "poziom": 10})
            self.sw.krok(D["publikacja"]["zapas_s"] + 0.5)
            return w
        walka("straznik_lasu", wynik="przegrana")
        self.assertEqual(self.atr("Gems"), g1, "przegrana ze strażnikiem — bez Gemów")
        walka("straznik_lasu")
        self.assertEqual(self.atr("Gems"), g1 + D["gemy"]["za_straznika"])
        self.assertIn(["gemy_straznika", D["gemy"]["za_straznika"]], [x[1] for x in self.sw.do_klienta])
        walka("straznik_lasu")
        self.assertEqual(self.atr("Gems"), g1 + D["gemy"]["za_straznika"], "drugi raz ten sam strażnik — bez Gemów")
        walka("straznik_topieli", zrodlo="BagnoPasGra")
        self.assertEqual(self.atr("Gems"), g1 + 2 * D["gemy"]["za_straznika"])
        walka("lesny_slime")
        self.assertEqual(self.atr("Gems"), g1 + 2 * D["gemy"]["za_straznika"])
        stan = self.wywolaj("SterowanieSerwera", "stan", self.g.t)
        self.assertEqual(stan["straznicy"], {"straznik_lasu": True, "straznik_topieli": True})
        self.assertEqual(self.k.atrybuty["LicznikGemowStraznika"], 2)
        self.assertEqual(self.ostrzezenia(), [])

    def test_8r_szczescie_poczatkujacego(self):
        # do pierwszej wygranej sześć statystyk ×(1 + procent) przez źródło w Modyfikatory; po wygranej znika
        self.uruchom(poczatek=True)
        self.g.ustaw("Class", "Mage")
        self.assertGreater(D["poczatek"]["procent"], 0)
        # 22.12.2026 (uwaga Karola): premia osobno na statystykę, bez Kondycji — życie nie spada po pierwszej broni
        pr = {s: D["poczatek"]["procenty"][D["atrybuty_statystyk"][s]] for s in D["statystyki"]}
        self.assertEqual(pr["kondycja"], 0)
        premie = {s: v for s, v in pr.items() if v}
        opis = self.wywolaj("Bohater", self.g.t)
        self.assertEqual(opis["pet"], premie)
        zycie = silnik.wartosci_postaci(opis)["zycie"]
        self.assertIn(D["poczatek"]["zrodlo"], self.mody("czytaj")["zrodla"])
        silnik.sprawdz_postac(opis, "gracz")
        # przegrana nie zdejmuje wzmocnienia
        self.lup(czas=0.0, wynik="przegrana", zloto=0, tokeny_krainy=0, doswiadczenie=2)
        self.assertIn("pet", self.wywolaj("Bohater", self.g.t))
        # pierwsza wygrana bez broni — wzmocnienie zostaje (15.12.2026, pusty start: do pierwszej broni)
        self.lup(czas=0.0)
        self.assertIn("pet", self.wywolaj("Bohater", self.g.t))
        # broń ze źródła sprzętu (kowal) po wygranej — koniec
        self.assertEqual(self.mody("ustaw", "kowal", {"bron": 2}), {"ok": True})
        opis2 = self.wywolaj("Bohater", self.g.t)
        self.assertNotIn("pet", opis2)
        self.assertGreaterEqual(silnik.wartosci_postaci(opis2)["zycie"], zycie)
        self.assertNotIn(D["poczatek"]["zrodlo"], self.mody("czytaj")["zrodla"])
        # razem z petem: procenty się sumują (pet z Modyfikatory + początek)
        self.uruchom(poczatek=True)
        self.mody("ustaw", "pety", {"procent": {"Luck": 0.1}})
        self.assertEqual(self.wywolaj("Bohater", self.g.t)["pet"]["szczescie"], min(pr["szczescie"] + 0.1, 3))  # limit premii silnika
        # wyłącznik w czasie gry
        self.k.ustaw(D["poczatek"]["atrybut_wylacznika"], False)
        self.assertEqual(self.wywolaj("Bohater", self.g.t)["pet"], {"szczescie": 0.1})
        self.assertEqual(self.ostrzezenia(), [])
        # skuteczność (1. poziom, 600 walk, ziarna stałe): każda klasa wygrywa ze slime'em 1.–3. poziomu (po D-096
        # w pierwszej zagrodzie) w ≥ 95% walk przy rozkładach wzorcowych — 93% z zapasem na rozrzut; przy profilu
        # z ClassData (tryb „classdata”) 3. poziom daje Magowi tylko ok. 79%, więc tam sprawdzamy slime'a 1. poziomu
        # Od etapu 2 balansu (11.12.2026) sam poziom to nie cały bohater: nowy gracz ma broń z podstawowego zestawu
        # klasy (swiat/kowal_proba/ustawienia.json → podstawowe), więc liczymy go z jej premią Broń.
        with open(os.path.join(REPO, "swiat", "kowal_proba", "ustawienia.json"), encoding="utf-8") as f:
            podstawowe = json.load(f)["podstawowe"]
        with open(os.path.join(REPO, "swiat", "postacie", "bronie_klas_sklep.json"), encoding="utf-8") as f:
            bronie = {x["id"]: x for x in json.load(f)["przedmioty"] if x["slot"] == "Weapon"}
        los = random.Random(41)
        poziom_slime = 2 if TRYB == "wzorcowe" else 1   # gołe łapy: slime 3. poziomu 89–95% (swiat/poradnik/README.md)
        for k in D["klasy"]:
            st = LS.rozdziel(D, ROZKLADY_GRY[k], D["pula"]["baza"])
            o = LS.opis_bohatera(D, k, 1, st)
            # 15.12.2026: pusty zestaw startowy (Karol 14.12) — nowy gracz walczy gołymi łapami
            startowa = [bronie[i] for i in podstawowe[k] if i in bronie]
            self.assertEqual(startowa, [], "klasa %s: pusty zestaw startowy" % k)
            o["pet"] = premie
            wyg = sum(silnik.symuluj(o, {"potwor": "lesny_slime", "poziom": poziom_slime}, los.randrange(1, 2 ** 31 - 1))
                      ["wynik"] == "wygrana" for _ in range(600))
            self.assertGreaterEqual(wyg / 600, 0.93, k)

    def test_8s_tryby_rozkladow_klas(self):
        # pytanie 56: oba tryby od startu i przełączenie w czasie gry (rozdane punkty zostają)
        for tryb in ("wzorcowe", "classdata"):
            self.uruchom(rozklady=tryb)
            R = rozklady_trybu(tryb)
            self.assertEqual(self.k.atrybuty["RozkladyZ"], rozklady_z(tryb=tryb), tryb)
            self.assertEqual(any(OSTRZEZENIE_ROZKLADOW in o for o in self.sw.ostrzezenia),
                             bool(ROZNE_OD_WZORCA) and tryb == "classdata", tryb)
            self.g.ustaw("Class", "Mage")
            self.assertEqual(self.staty(), LS.rozdziel(D, R["mag"], D["pula"]["baza"]), tryb)
            opis = self.wywolaj("Bohater", self.g.t)
            self.assertEqual(norm(opis), norm(LS.opis_bohatera(D, "mag", 1, LS.rozdziel(D, R["mag"], D["pula"]["baza"]))), tryb)
        # przełączenie w czasie gry: classdata → wzorcowe, z rozdanym punktem (30.11.2026: bez treningu)
        self.uruchom(rozklady="classdata")
        self.g.ustaw("Class", "Mage")
        self.g.ustaw("Level", 2)
        self.g.ustaw("Luck", self.atr("Luck") + 1)
        self.k.ustaw(D["rozklady_klas"]["atrybut"], "wzorcowe")
        oczek = LS.rozdziel(D, D["rozklady"]["mag"], LS.pula_sama(D, 2))
        oczek["szczescie"] += 1 if D["punkty"]["na_poziom"] > 0 else 0   # bez punktów do rozdania „+” cofnięty
        self.assertEqual(self.staty(), oczek)
        self.assertEqual(self.k.atrybuty["RozkladyZ"], rozklady_z(tryb="wzorcowe"))
        self.assertEqual(self.ostrzezenia(), [])

    def test_8h_wyjscie_gracza(self):
        self.uruchom()
        self.assertIsNone(self.k.atrybuty.get("TreningPodlaczony"))
        self.lup(czas=10.0)
        self.sw.wyszedl.odpal(self.g.t)
        self.g.t.set("Parent", None)
        self.sw.krok(60)  # zadanie pokazu po wyjściu gracza nie wybucha
        self.assertEqual(self.ostrzezenia(), [])


# ============================================================================================== 9. KlientStanu offline
@unittest.skipIf(LM is None, "brak tools/walka/luau_mini.py — Luau nie wykonany")
class TestKlientaOffline(unittest.TestCase):
    """Prawdziwy KlientStanu.client.luau w luau_mini z atrapą: HUD Pawła (Enabled), zdalne zdarzenie, Instance.new.
    Sprawdza: "pokaz" przy każdym włączeniu HUD, baner „POZIOM N” dopiero, gdy HUD widać, i jeden baner na kilka
    awansów. Wygląd banera ocenia się w Studio (część B)."""

    def uruchom(self, z_hudem=True, hud_wlaczony=False):
        if TU not in sys.path:
            sys.path.insert(0, TU)
        import atrapa_roblox as AR  # noqa: E402
        sw = AR.Swiat()
        k, inne = AR.kontener_stanu(sw, {"DaneStanu": czytaj(ZR, "DaneStanu.luau"), "LogikaStanu": LOGIKA}, ZB.INNE)
        ev = inne["ZdarzeniaStanu"]
        self.wyslane = []
        ev.t.set("FireServer", lambda _s, *a: self.wyslane.append([AR.py(x) for x in a]))
        self.do_klienta = AR.Zdarzenie(sw)
        ev.t.set("OnClientEvent", self.do_klienta.t)
        gracz = sw.gracz("Gracz1", {})
        self.gr = gracz
        pg = AR.Inst(sw, "PlayerGui", "PlayerGui", gracz)
        self.hud = None
        if z_hudem:
            self.hud = AR.Inst(sw, "HUD", "ScreenGui", pg)
            self.hud_wl = AR.Zdarzenie(sw)
            self.hud.t.set("Enabled", hud_wlaczony)
            self.hud.t.set("GetPropertyChangedSignal", lambda _s, n: self.hud_wl.t)
        sw.players.t.set("LocalPlayer", gracz.t)
        self.nowe = []

        def nowa(klasa):
            o = AR.Inst(sw, klasa, klasa)
            for m in ("Play", "Stop"):
                o.t.set(m, lambda _s: None)
            self.nowe.append(o)
            return o.t
        g = sw.it.globalne.z
        g["Instance"] = LM.do_luau({})
        g["Instance"].set("new", nowa)
        tween = LM.Tabela()
        tw = LM.Tabela()
        tw.set("Play", lambda _s: None)
        zak = LM.Tabela()
        zak.set("Wait", lambda _s: None)
        tw.set("Completed", zak)
        tween.set("Create", lambda _s, *a: tw)
        uslugi = {"TweenService": tween, "SoundService": AR.Inst(sw, "SoundService", "SoundService").t}
        stary = g["game"].get("GetService")
        g["game"].set("GetService", lambda s, n: uslugi[n] if n in uslugi else stary(s, n))
        dowolne = lambda *a: LM.Tabela()  # noqa: E731
        for nazwa, pola in (("UDim2", ("fromScale", "fromOffset", "new")), ("Vector2", ("new",)), ("Color3", ("fromHex",)),
                            ("NumberRange", ("new",)), ("TweenInfo", ("new",))):
            t = LM.Tabela()
            for p in pola:
                t.set(p, dowolne)
            g[nazwa] = t
        enum = LM.Tabela()
        for nazwa, wart in (("EasingStyle", ("Back", "Quad")), ("EasingDirection", ("Out", "In")),
                            ("Font", ("LuckiestGuy", "GothamBold")), ("AutomaticSize", ("X",)), ("ApplyStrokeMode", ("Border",))):
            t = LM.Tabela()
            for w in wart:
                t.set(w, nazwa + "." + w)
            enum.set(nazwa, t)
        g["Enum"] = enum
        skrypt = LM.Tabela()
        skrypt.set("Parent", k.t)
        g["script"] = skrypt
        sw.it.wykonaj(KLIENT, "KlientStanu.client.luau")
        self.sw, self.pg = sw, pg
        return sw

    def banery(self):
        return [o for o in self.nowe if o.klasa == "ScreenGui" and o.t.get("Name") == D["baner"]["gui"]]

    def napisy(self):
        return [o.t.get("Text") for o in self.nowe if o.klasa == "TextLabel"]

    def wlacz_hud(self, wl):
        self.hud.t.set("Enabled", wl)
        self.hud_wl.odpal()

    def test_9a_pokaz_przy_wlaczeniu_hud(self):
        self.uruchom(hud_wlaczony=False)
        self.assertEqual(self.wyslane, [], "HUD wyłączony (ładowanie, wybór klasy, walka) — bez zgłoszenia")
        self.wlacz_hud(True)
        self.assertEqual(self.wyslane, [["pokaz"]])
        self.wlacz_hud(False)
        self.wlacz_hud(True)
        self.assertEqual(self.wyslane, [["pokaz"], ["pokaz"]])

    def test_9b_baner_czeka_na_hud(self):
        self.uruchom(hud_wlaczony=False)
        self.do_klienta.odpal("awans", 3.0, 1.0)
        self.do_klienta.odpal("awans", 4.0, 1.0)  # dwa awanse w czasie walki → jeden baner
        self.do_klienta.odpal("oszust", 99.0, 1.0)
        self.sw.krok(5)
        self.assertEqual(self.banery(), [], "HUD schowany — baner czeka")
        self.wlacz_hud(True)
        self.sw.krok(D["baner"]["opoznienie_po_hud_s"] + 0.1)
        b = self.banery()
        self.assertEqual(len(b), 1)
        self.assertIs(b[0].t.get("Parent"), self.pg.t)
        self.assertIn(D["baner"]["tekst"] % 4, self.napisy())
        self.assertIn(D["baner"]["podpis_wiele"] % 2, self.napisy())
        self.sw.krok(10)
        self.assertEqual(len(self.banery()), 1, "drugiego banera nie ma")
        self.assertEqual(self.sw.ostrzezenia, [])
        self.assertTrue(any(o.klasa == "Sound" for o in self.nowe), "dźwięk awansu (wbudowany — bez katalogu)")

    def komunikaty(self):
        return [o for o in self.nowe if o.klasa == "ScreenGui" and o.t.get("Name") == "StanGraczaKomunikat"]

    def test_9d_komunikat_przegranej(self):
        # propozycja D-098: „Przegrana: −N Rybek, +M doświadczenia” dopiero przy widocznym HUD; bez Rybek — sam XP
        self.uruchom(hud_wlaczony=False)
        self.do_klienta.odpal("przegrana", 12.0, 7.0)
        self.do_klienta.odpal("przegrana", "x", 7.0)  # złe dane — pominięte
        self.sw.krok(2)
        self.assertEqual(self.komunikaty(), [], "HUD schowany (ekran walki) — komunikat czeka")
        self.wlacz_hud(True)
        self.sw.krok(D["baner"]["opoznienie_po_hud_s"] + 0.1)
        self.assertEqual(len(self.komunikaty()), 1)
        tekst = "Defeat: −12 fish, +7 XP"  # gra po angielsku (przegląd 30.11.2026)
        self.assertIn("  %s  " % tekst, self.napisy())
        self.do_klienta.odpal("przegrana", 0.0, 3.0)
        self.assertIn("  %s  " % (D["kara"]["komunikat_bez_zlota"] % 3), self.napisy())
        self.assertEqual(len(self.komunikaty()), 2)
        # waluta to Rybki (D-146): odmiana przy liczbie w napisie klienta (0 = napis bez Rybek, wyżej)
        formy = {n: "fish" for n in (1, 2, 4, 5, 11, 12, 14, 21, 22, 25, 100, 101, 102, 112)}
        for n, slowo in formy.items():
            self.do_klienta.odpal("przegrana", float(n), 7.0)
            self.assertIn("  Defeat: −%d %s, +7 XP  " % (n, slowo), self.napisy(), n)
            self.assertEqual(LS.ile_rybek(D, n), "%d %s" % (n, slowo), "lustro w Pythonie (próba w Play)")
        self.assertEqual(len(self.komunikaty()), 2 + len(formy))
        self.assertFalse([t for t in self.napisy() if "Złot" in t], "waluta to Rybki, nie Złoto")
        self.assertEqual(self.banery(), [], "przegrana bez awansu — bez banera")
        self.assertEqual(self.sw.ostrzezenia, [])

    def test_9e_licznik_punktow_i_brak_punktow(self):
        # D-097: tymczasowy licznik „Punkty do rozdania: N” (atrybut gracza od serwera) i komunikat przy „+” bez punktu
        self.uruchom(hud_wlaczony=True)
        self.assertEqual([o for o in self.nowe if o.klasa == "ScreenGui" and o.t.get("Name") == "StanGraczaPunkty"], [],
                         "bez punktów — bez licznika")
        ustaw = self.gr.ustaw
        ustaw(D["punkty"]["atrybut"], 5.0)
        napisy = [o for o in self.nowe if o.klasa == "TextLabel" and "Points to spend" in str(o.t.get("Text"))]
        self.assertEqual(len(napisy), 1)
        self.assertEqual(napisy[0].t.get("Text"), "  %s  " % (D["punkty"]["licznik"] % 5))
        self.assertTrue(napisy[0].t.get("Visible"))
        ustaw(D["punkty"]["atrybut"], 0.0)
        self.assertFalse(napisy[0].t.get("Visible"))
        self.do_klienta.odpal("brak_punktow")
        self.assertIn("  %s  " % D["punkty"]["komunikat_brak"], self.napisy())
        self.assertEqual(self.sw.ostrzezenia, [])

    def test_9c_bez_hud(self):
        self.uruchom(z_hudem=False)
        self.assertEqual(self.wyslane, [["pokaz"]])
        self.do_klienta.odpal("awans", 2.0, 1.0)
        self.assertEqual(len(self.banery()), 1)
        self.assertTrue(any("brak PlayerGui.HUD" in o for o in self.sw.ostrzezenia))


# ============================================================================================== 7. kontrola, budowa, prywatność
class TestKontroli(unittest.TestCase):
    def test_7a_kontrola_luau(self):
        bledy, parser = SLS.sprawdz_pliki(SLS.pliki_pakietu(), wypisz=lambda *_: None)
        self.assertTrue(parser)
        self.assertEqual(bledy, [])
        self.assertEqual(len(SLS.pliki_pakietu()), 5)

    def test_7f_funkcje_przed_uzyciem(self):
        # luau_mini widzi lokalne funkcje zdefiniowane PÓŹNIEJ w pliku, a prawdziwy Luau nie (to globalna nil) —
        # 18.11.2026 tak padło dopisz() w przyznajPunkty w Studio; każda `local function` przed pierwszym użyciem
        for plik in ("SerwerStanu.server.luau", "KlientStanu.client.luau", "LogikaStanu.luau"):
            linie = bez_komentarzy(czytaj(ZR, plik)).split("\n")
            definicje = {}
            for i, l in enumerate(linie):
                m = re.match(r"\s*local function (\w+)", l)
                if m and m.group(1) not in definicje:
                    definicje[m.group(1)] = i
            for nazwa, d in definicje.items():
                for i in range(d):
                    self.assertIsNone(re.search(r"(?<![\w.:\"])%s\s*\(" % re.escape(nazwa), linie[i]),
                                      "%s: %s użyte w linii %d przed definicją (linia %d)" % (plik, nazwa, i + 1, d + 1))

    def test_7b_kontrola_wykrywa_bledy(self):
        zly = 'if not game:GetService("RunService"):IsStudio() then\n\treturn {}\nend\nlocal L = {}\nlocal x = workspace\nreturn L\n'
        self.assertTrue(any("czysta logika" in b for b in SLS.sprawdz_tekst(zly, "LogikaStanu.luau", LM)))
        zly2 = 'local a = 1\nif a then\n'
        self.assertTrue(SLS.sprawdz_tekst(zly2, "SerwerStanu.server.luau", LM))
        zly3 = ('if not game:GetService("RunService"):IsStudio() then\n\treturn\nend\n'
                'workspace.Cos:SetAttribute("X", 1)\n')
        self.assertTrue(any("SetAttribute" in b for b in SLS.sprawdz_tekst(zly3, "SerwerStanu.server.luau", LM)))

    def test_7c_zbuduj_sucho(self):
        r = subprocess.run([sys.executable, "-B", os.path.join(PAKIET, "zbuduj.py"), "--sucho"], capture_output=True,
                           text=True, encoding="utf-8", timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("sucho: OK", r.stdout)
        for kod in ZB.wszystkie_kody().values():
            self.assertIn("StanGracza", kod)
        self.assertIn('f:SetAttribute("Wygenerowane", true)', ZB.kod_start(czas="x", skrot="x"))

    def test_7e_proba_play_parsuje_sie(self):
        r = subprocess.run([sys.executable, "-B", os.path.join(TU, "proba_play.py"), "--sprawdz"], capture_output=True,
                           text=True, encoding="utf-8", timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        # skrypty liczb (kara za przegraną, pytanie 56) przynajmniej się kompilują; uruchamia się je ręcznie
        import py_compile
        import tempfile
        for plik in ("kara_przegranej.py", "porownaj_profile.py", "symulacja_lasu.py"):
            py_compile.compile(os.path.join(PAKIET, plik), doraise=True,
                               cfile=os.path.join(tempfile.gettempdir(), "stan_" + plik + "c"))

    def test_7d_bez_sciezek_lokalnych(self):
        for korzen, _, pliki in os.walk(PAKIET):
            if "__pycache__" in korzen:
                continue
            for p in pliki:
                if p.endswith((".py", ".luau", ".md", ".json")):
                    tekst = czytaj(korzen, p)
                    # wzorce składane z kawałków, żeby ten test sam ich nie zawierał
                    for z in ("C:" + "\\Users", "C:" + "/Users", "/" + "Users/", "App" + "Data", "One" + "Drive"):
                        self.assertNotIn(z, tekst, "%s/%s" % (os.path.basename(korzen), p))


if __name__ == "__main__":
    unittest.main()
