# -*- coding: utf-8 -*-
"""Testy pakietu „jajka i pety na próbę” — bez Studio, bez sieci.

    python -B swiat/pety_proba/testy/test_petow.py        (unittest; kod 1 przy błędzie)

1. Dane: zrodla/ aktualne; szanse każdego jajka i cena kalkulatora = tools/walka/progresja.py; każdy pet w puli
   jednego jajka; położenia = znaczniki map (las-pas, Bagno); obrót stanowiska = swiat/las_pas/punkty.py; teksty bez
   napisów dla twórców; paski podglądu tablic = szanse; skille: pet Bagna trochę lepszy od leśnego tej samej
   rzadkości, ale słabszy od leśnego o stopień rzadszego (leśny legendarny zostaje ważny).
2. Modele: dziesięć petów i dwa jajka budują się (bez błędów), mają klipy spoczynek / chod / radosc / wyklucie (jajka:
   spoczynek / trzesienie / pekniecie), są tanie w częściach, plansze i portrety z Blendera leżą w wynik/; stałe bryły
   inkubatorów (tablica; w Bagnie gniazdo na palach i latarenka).
3. Logika: 100 000 losowań na jajko daje szanse z danych; cena stała domyślnie (decyzja 17.11), rosnąca do maksimum
   i kalkulator jako przełącznik; licznik ceny osobny / wspólny (liczy się tylko przy rosnącej);
   Luau w luau_mini = lustro w Pythonie (przypadki wzorcowe, zepsuty przypadek wykryty, losowe wywołania).
4. Ekonomia: pętla gracza z ekonomia_jajek.py = symulacja_lasu.jeden_gracz; pierwsze jajko po 5–10 min lasu,
   pierwsze jajko Bagna po 5–10 min Bagna.
5. PRAWDZIWY SerwerPetow.server.luau + PRAWDZIWY SerwerStanu.server.luau w luau_mini (atrapa Roblox): zakup bez
   Złota odrzucony z kwotą braku, zakup prawdziwym E (podpowiedź) przy obu inkubatorach, podwójny zakup naraz,
   nieznane jajko, Złoto nigdy poniżej zera, stała cena każdego jajka (rosnąca i wspólny licznik po przełączeniu
   w danych), wybór peta
   (tylko posiadany i przy zagrodzie), odstawienie, „czekaj”, limit zdarzeń, brak StanGracza.
6. Styki: StanGracza (sygnał Pety, atrybuty, lista wydatków), bazar (OknoMiejsca, id zagrody), ukrycie (BlokadaWalki,
   TreningGra, Trwa chmur, ekrany), wiadomości klient–serwer w obie strony, pola danych używane przez klienta.
7. Kontrola Luau (z wykryciem zepsutego pliku), zbuduj.py --sucho, kod do Studio parsuje się, proba_play --sprawdz,
   brak ścieżek lokalnych.
8. Jajko premium za Robuxy (D-332): szanse, nazwy i premie = src/shared/SklepRobuxDane.luau (Dane.Jajko), losowanie bez
   wpływu litości i szczęścia, nie da się go kupić za Rybki.
"""
import json
import math
import os
import random
import re
import subprocess
import sys
import unittest

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
PAKIET = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(PAKIET))
STAN = os.path.join(REPO, "swiat", "stan_gracza")
for _s in (os.path.join(STAN, "testy"), STAN, os.path.join(REPO, "tools", "walka"), PAKIET, REPO):
    if _s not in sys.path:
        sys.path.insert(0, _s)
import dane_petow as DP  # noqa: E402
import logika_petow as LP  # noqa: E402
import sprawdz_luau_petow as SLP  # noqa: E402
import zbuduj as ZB  # noqa: E402
import progresja  # noqa: E402

LM = SLP.luau_mini()
D = DP.dane_z_przypadkami()
U = DP.ustawienia()
# D-332 (Paweł 24.12.2026): pety jajka premium za Robuxy są poza jajkami za Rybki; od wieczora 24.12 mają własne
# siatki z Blendera (pole siatki, pety_siatki.py) zamiast klocków — testy pul, cen i modeli dotyczą NORMALNE, a jajka premium pilnuje TestJajkaPremium (8)
NORMALNE = [p for p in U["pety"] if not p.get("premium")]
Z_MODELEM = [p for p in U["pety"] if not p.get("zastepczy_rig")]
Z_KLOCKOW = [p for p in Z_MODELEM if p.get("siatki") is not True]       # model z brył: kości i klipy także gładkich petów (D-341)
GLADKIE = [p for p in Z_MODELEM if p.get("siatki") == "v3"]
RZ_JAJEK = [r["id"] for r in U["rzadkosci"] if r["id"] != "unikat"]
ZR = os.path.join(PAKIET, "zrodla")
# Limit części jednego peta (test_2a). Do 29.11.2026: 45. Od 29.11.2026 150 — Karol na sesji głównej (18:59, pytanie 129,
# wariant a): „niechaj wgra wszystkie te pety, które zrobiłeś i przygotowałeś, bez problemu”; przebudowane pety Pawła
# mają 54–132 części (jaguarek 132), zapas na pety Lasu i Bagna z tych samych podglądów. Koszt: każdy gracz ma przy
# sobie jednego peta (widać go do 220 studów), w zagrodzie do 8 — przy 12 graczach to do ok. 2500 ruchomych części
# u jednego klienta. Tańsza droga, gdyby telefony nie dały rady: jedna siatka z Blendera na kość (8–12 MeshPartów
# na peta zamiast 50–130 klocków; FBX/GLB robi już przebuduj.py).
LIMIT_CZESCI_PETA = 150


def czytaj(*czesci):
    with open(os.path.join(*czesci), encoding="utf-8-sig") as f:
        return f.read().replace("\r\n", "\n")


def bez_komentarzy(tekst):
    return SLP.SL.rozbierz(tekst)[0]


SERWER = czytaj(ZR, "SerwerPetow.server.luau")
KLIENT = czytaj(ZR, "KlientPetow.client.luau")
LOGIKA = czytaj(ZR, "LogikaPetow.luau")
DANE_LUAU = czytaj(ZR, "DanePetow.luau")


def _modul_stanu(nazwa, plik):
    import importlib.util
    if nazwa in sys.modules:
        return sys.modules[nazwa]
    spec = importlib.util.spec_from_file_location(nazwa, os.path.join(STAN, plik))
    m = importlib.util.module_from_spec(spec)
    sys.modules[nazwa] = m
    spec.loader.exec_module(m)
    return m


# ============================================================================================== 1. dane
class TestDanych(unittest.TestCase):
    def test_1a_aktualne(self):
        zle, _, pliki = DP.aktualny()
        self.assertEqual(zle, [], "uruchom python -B swiat/pety_proba/dane_petow.py")
        self.assertEqual(len(pliki), 1 + len(U["pety"]))   # od 26.11.2026 bez rigów jajek

    def test_1b_szanse_i_cena_z_kalkulatora(self):
        rz = RZ_JAJEK
        w_pulach = []
        for j in D["jajka"]:
            oczek = list(progresja.ZALOZENIA["szanse_jajka"])
            if j.get("litosc"):  # D-309: baza legendarnego z ustawień, różnica do najczęstszej rzadkości (pospolity)
                oczek[0] = round(oczek[0] + oczek[-1] - U["litosc"]["baza"], 9)
                oczek[-1] = U["litosc"]["baza"]
            self.assertEqual([s["szansa"] for s in j["szanse"]], oczek, j["id"])
            self.assertAlmostEqual(sum(s["szansa"] for s in j["szanse"]), 1.0, places=12)
            # rzadkości w kolejności puli (pospolity … legendarny) — rzadszy pet = mniejsza szansa
            self.assertEqual([LP.pet(D, s["pet"])["rzadkosc"] for s in j["szanse"]], rz, j["id"])
            w_pulach += [s["pet"] for s in j["szanse"]]
        self.assertEqual(sorted(w_pulach), sorted(p["id"] for p in NORMALNE), "każdy pet w puli dokładnie jednego jajka")
        self.assertEqual(D["jajka"][0]["cena"]["kalkulator"], progresja.ZALOZENIA["ceny_jajek"][0])
        self.assertEqual([j["kraina"] for j in D["jajka"]], ["las", "bagno", "dzungla", "pustynia", "gory"])
        self.assertIn(D["licznik_ceny"]["tryb"], ("osobny", "wspolny"))
        for p in D["pety"]:
            if not p.get("premium"):
                self.assertEqual(LP.jajko_peta(D, p["id"])["id"], p["jajko"])

    def test_1d_wybieg_z_legowisk(self):
        """26.11.2026: pety chodzą luzem — prostokąt wybiegu z miejsc petów na mapie i marginesów; klient ma spacer
        i wyłącznik; od decyzji Pawła „legowiska znikają” pet nie wraca na swoje miejsce, tylko odpoczywa, gdzie stoi."""
        G, W = D["polozenia"], U["zagroda"]["wybieg"]
        wb = G["wybieg"]
        s, ox, oz = wb["srodek"], wb["os_x"], wb["os_z"]
        self.assertAlmostEqual(ox[0] * oz[0] + ox[2] * oz[2], 0.0, places=3)        # osie prostopadłe
        self.assertAlmostEqual(oz[0], G["zagroda_kier"][0], places=3)                # oś z = przód zagrody (ku bramce)
        ab = [((m[0] - s[0]) * ox[0] + (m[2] - s[2]) * ox[2], (m[0] - s[0]) * oz[0] + (m[2] - s[2]) * oz[2])
              for m in G["miejsca_petow"]]
        for a, b in ab:                                                             # każde legowisko w wybiegu
            self.assertLessEqual(abs(a), wb["pol_x"] + 0.01)
            self.assertLessEqual(abs(b), wb["pol_z"] + 0.01)
        # boki = rozpiętość legowisk + marginesy (z dokładnością zaokrąglenia znaczników)
        self.assertAlmostEqual(2 * wb["pol_x"], max(a for a, _ in ab) - min(a for a, _ in ab) + 2 * W["margines_bok"],
                               delta=0.02)
        self.assertAlmostEqual(2 * wb["pol_z"], max(b for _, b in ab) - min(b for _, b in ab) + W["margines_tyl"]
                               + W["margines_przod"], delta=0.02)
        # przód (bramka, miski) dalej od legowisk niż tył (koryto): większy margines z przodu
        self.assertAlmostEqual(max(b for _, b in ab), wb["pol_z"] - W["margines_przod"], delta=0.02)
        # w wybiegu mieści się tyle petów, ile jest miejsc: koła o średnicy odstępu nie zajmują więcej niż pół pola
        n = len(G["miejsca_petow"])
        self.assertLess(n * math.pi * (W["odstep"] / 2.0) ** 2, 0.5 * 4 * wb["pol_x"] * wb["pol_z"])
        self.assertLess(W["mijanie"], W["odstep"])
        for para in ("predkosc", "start_s", "postoj_s", "drzemka_s", "mijanie_s"):
            self.assertTrue(0 < W[para][0] <= W[para][1], para)
        self.assertTrue(0 <= W["drzemka_szansa"] <= 1)
        k = bez_komentarzy(KLIENT)
        for pole in set(re.findall(r"\bust\.(\w+)", k)) | set(re.findall(r"Wybieg\.ust\.(\w+)", k)):
            self.assertIn(pole, W, "wybieg.%s" % pole)
        for pole in set(re.findall(r"\bo\.(\w+)", k.split("local Wybieg = {", 1)[1].split("local function ustawPetyZagrody", 1)[0])):
            self.assertIn(pole, wb, "polozenia.wybieg.%s" % pole)
        self.assertIn("pcall(Wybieg.krok, dt, t)", k)
        self.assertIn("if Wybieg.czynny then", k)
        self.assertNotIn("cel = z.dom", k)                                          # bez powrotu na legowisko (26.11)
        # bez ustawień wybiegu dane nie mają prostokąta (klient zostawia pety na legowiskach)
        stare = U["zagroda"].pop("wybieg")
        try:
            self.assertNotIn("wybieg", DP.polozenia(U))
        finally:
            U["zagroda"]["wybieg"] = stare

    def test_1c_polozenia_ze_znacznikow(self):
        # 26.11.2026 (Karol): starych inkubatorów nie ma — jajka nie mają już stanowisk z map biomów (zakup przy
        # nowych jajkach ze scenką Pawła); położenia w danych ma tylko zagroda w bazarze
        for j in D["jajka"]:
            self.assertEqual(set(j), {"id", "nazwa", "kraina", "tytul", "pula", "cena", "atrybuty", "opis_miejsca",
                                      "kolor", "podloga_ceny", "szanse"} | ({"litosc"} if U.get("litosc") else set()),
                             j["id"])   # D-309: wpis ukrytej litości
        for ju in U["jajka"]:
            self.assertFalse({"model", "stanowisko", "folder", "punkt_e"} & set(ju), ju["id"])
        G = D["polozenia"]
        self.assertEqual(sorted(G), sorted(["zagroda_e", "zagroda_kier", "zagroda_tablica", "miejsca_petow",
                                            "zagroda_podpowiedz", "wybieg", "tablica_limitu"]))
        baz = json.loads(czytaj(REPO, "swiat", "miasteczko_bazar", "znaczniki.json"))["zagroda"]
        self.assertEqual(G["zagroda_e"], [round(v, 3) for v in baz["punkt_e"]["swiat"]])
        # 1.12.2026 (D-201): deska licznika petów ze znacznika zagroda_tablica_limitu (tylko odczyt mapy)
        tl = baz["tablica_limitu"]
        self.assertEqual(G["tablica_limitu"]["grupa"], tl["grupa"].split("/")[1:])
        self.assertEqual(G["tablica_limitu"]["czesc"], tl["czesc"])
        self.assertAlmostEqual(sum(v * v for v in G["tablica_limitu"]["normalna"]), 1.0, places=3)
        # 25.11.2026: tyle miejsc, ile znaczników zagroda_miejsce_N ma mapa (było 6, przebudowa miasta daje 8);
        # 3.12.2026 (rozmowa z przewodnikiem 2.12: „najwyżej 5 petów”): 5 znaczników = 5 miejsc zagrody
        self.assertEqual(len(G["miejsca_petow"]), len(baz["miejsca_petow"]))
        self.assertEqual(len(G["miejsca_petow"]), U["zagroda"]["poziomy"][-1]["miejsc"])
        self.assertEqual(len(G["miejsca_petow"]), 5)

    def test_1e_rozmiar_i_licznik_na_tablicy(self):
        """1.12.2026 (sesja 30.11, D-201): pety w świecie lekko większe jednym mnożnikiem (różnice skal gatunków
        zostają) i licznik „PETS n / limit” na desce zagrody (klient; liczba z PetyLiczba, limit = magazyn D-203)."""
        m = U["rozmiar_w_swiecie"]["mnoznik"]
        self.assertEqual(D["rozmiar_w_swiecie"], {"mnoznik": m})
        self.assertTrue(1.2 <= m <= 1.4, m)                                         # „lekko”: ok. +30%
        self.assertEqual([p["skala"] for p in D["pety"]], [p.get("skala", 1.0) for p in U["pety"]])
        k = bez_komentarzy(KLIENT)
        self.assertIn("* ROZMIAR", k.split("local function skalaPeta", 1)[1].split("end", 1)[0])
        for wzor in ("PP.w_tyl * ROZMIAR", "bok * ROZMIAR", "ust.odstep * ROZMIAR", "ust.mijanie * ROZMIAR"):
            self.assertIn(wzor, k)
        self.assertNotIn("(PP.unoszenie[petId] or 0))", k)                          # unoszenie też rośnie
        # wybieg mieści większe pety: koła o średnicy odstępu × mnożnik nie zajmują więcej niż pół pola
        wb, W = D["polozenia"]["wybieg"], U["zagroda"]["wybieg"]
        n = len(D["polozenia"]["miejsca_petow"])
        self.assertLess(n * math.pi * (W["odstep"] * m / 2.0) ** 2, 0.5 * 4 * wb["pol_x"] * wb["pol_z"])
        # 3.12.2026 (rozmowa z przewodnikiem 2.12: „najwyżej 5 petów (było 50)”): „PETS n / 5” = pety w zagrodzie /
        # miejsca zagrody (atrybuty gracza od serwera), nie wszystkie pety / magazyn
        TL = D["zagroda"]["tablica_limitu"]
        self.assertEqual((TL["atrybut_w_zagrodzie"], TL["atrybut_miejsc"]), ("PetyWZagrodzie", "MiejscaZagrody"))
        self.assertNotIn("atrybut_dodatku", TL)
        for pole in set(re.findall(r"\bTL\.(\w+)", k)):
            self.assertIn(pole, TL, "tablica_limitu.%s" % pole)
        self.assertIn("GetAttributeChangedSignal(Licznik.cfg.atrybut_w_zagrodzie)", k)
        self.assertNotIn("PET_STORAGE", k)
        sv = bez_komentarzy(czytaj(ZR, "SerwerPetow.server.luau"))
        self.assertIn("SetAttribute(TL.atrybut_w_zagrodzie, #z.stoja)", sv)
        self.assertIn("SetAttribute(TL.atrybut_miejsc, z.miejsc)", sv)
        self.assertIn('Instance.new("SurfaceGui")', k)
        self.assertEqual(D["teksty"]["tablica_limitu_liczby"] % (3, 5), "3 / 5")
        self.assertEqual(D["teksty"]["tablica_limitu_tytul"], "PETS")

    def test_1d_teksty_dla_gracza(self):
        tworcy = re.compile(r"D-0\d\d|Paweł|Karol|\btest|placeholder|atrybut|lorem|TODO", re.I)
        for k, t in U["teksty"].items():
            for x in (t if isinstance(t, list) else [t]):
                self.assertIsNone(tworcy.search(x), (k, x))
        for p in U["pety"]:
            self.assertIsNone(tworcy.search(p["nazwa"] + p["skill"]["nazwa"]), p["id"])
        self.assertEqual(U["zagroda"]["napis_proby"], "TEST")
        # 29.11.2026 (Karol): okno „YOUR PETS” i tablica zagrody schowane; zastępstwo to okno PETS z HUD
        self.assertIs(U["zagroda"]["pokaz_okno"], False)
        self.assertIs(U["zagroda"]["pokaz_tablice"], False)
        # 29.11.2026 (pytanie 120): napisy widoczne dla gracza po angielsku — bez polskich liter i polskich słów
        pl = re.compile(r"[ąćęłńóśźżĄĆĘŁŃÓŚŹŻ]|Rybk|Rybek|\bjajk|\bpet[óy]w?\b|\bzagrod", re.I)
        widoczne = [x for t in U["teksty"].values() for x in (t if isinstance(t, list) else [t])]
        widoczne += [U["zagroda"][k] for k in ("napis_tablicy", "napis_proby", "napis_e")]
        widoczne += [r["nazwa"] for r in U["rzadkosci"]] + list(U["statystyki"].values())
        widoczne += [z[k] for z in U["zywioly"].values() for k in ("nazwa", "opis")]
        widoczne += [p["nazwa"] for p in U["pety"]] + [p["skill"]["nazwa"] for p in U["pety"]]
        widoczne += [j[k] for j in U["jajka"] for k in ("nazwa", "tytul")]
        widoczne += [v["en"] for v in U["sprzedaz"]["teksty"].values()] + U["sprzedaz"]["formy_peta"]["en"]
        for x in widoczne:
            self.assertIsNone(pl.search(x), "polski napis dla gracza: %r" % x)
        self.assertEqual([r["nazwa"] for r in U["rzadkosci"]], ["Common", "Uncommon", "Rare", "Epic", "Legendary", "Unique"],
                         "te same nazwy rzadkości co Indeks Pawła")
        self.assertEqual([j["tytul"] for j in U["jajka"]], ["FOREST EGG", "SWAMP EGG", "JUNGLE EGG", "DESERT EGG", "PEAK EGG"],
                         "te same tytuły co tablice jajek Pawła")
        # nazwy własne petów — nie z innych gier (lista znanych nazw, których unikamy)
        obce = {"pikachu", "eevee", "bulbasaur", "chikorita", "vulpix", "dragonite", "huge cat", "dominus"}
        for p in U["pety"]:
            self.assertNotIn(p["nazwa"].lower(), obce)

    def test_1e_sprzedaz_nigdy_sie_nie_oplaca(self):
        # 26.11.2026 (Karol: „dodaj opcję sprzedawania petów”): cena kopii = podłoga ceny jajka × ułamek rzadkości;
        # kupno jajka i sprzedaż peta nie może się opłacić ani wyjść na zero w żadnym trybie ceny i przy żadnej liczbie
        # kupionych jajek (cena jajka nigdy nie spada poniżej podłogi)
        S = U["sprzedaz"]
        kolejnosc = RZ_JAJEK
        poprz = None
        for j in D["jajka"]:
            dol = j["podloga_ceny"]
            tryby = j["cena"].get("tryby") or [j["cena"]["tryb"]]
            self.assertEqual(dol, min(LP.cena(D, j, 0, tr) for tr in tryby), j["id"])
            ceny = [LP.cena_sprzedazy(D, pid) for pid in j["pula"]]
            self.assertEqual(ceny, sorted(ceny), "rzadszy pet droższy: %s" % ceny)
            self.assertTrue(all(isinstance(c, int) and c >= 1 for c in ceny), ceny)
            for tr in tryby:
                for n in range(0, 40):
                    cena = LP.cena(D, j, n, tr)
                    ocz = sum(s["szansa"] * LP.cena_sprzedazy(D, s["pet"]) for s in j["szanse"])
                    self.assertLess(ocz / cena, 1.0)
                    self.assertLessEqual(ocz / cena, S["maks_zwrot_oczekiwany"] + 1e-9, (j["id"], tr, n))
                    self.assertLess(max(ceny) / float(cena), 1.0, "nawet legendarny nie zwraca ceny jajka")
            # dalszy biom: droższe jajko, droższe pety tej samej rzadkości
            if poprz:
                self.assertTrue(all(a < b for a, b in zip(poprz, ceny)), (poprz, ceny))
            poprz = ceny
            for pid, c in zip(j["pula"], ceny):
                p = LP.pet(D, pid)
                self.assertEqual(c, max(1, int(math.floor(dol * S["ulamki_rzadkosci"][p["rzadkosc"]] + 1e-9))), pid)
        self.assertEqual(kolejnosc, ["pospolity", "zwykly", "rzadki", "epicki", "legendarny"])
        # generator odmawia ustawień, przy których sprzedaż by się opłacała
        import copy
        for zmiana in ({"legendarny": 1.0}, {"pospolity": 0.9, "zwykly": 0.9}):
            U2 = copy.deepcopy(U)
            U2["sprzedaz"]["ulamki_rzadkosci"].update(zmiana)
            with self.assertRaises(DP.BladDanych):
                DP.ceny_sprzedazy(U2, DP.szanse_i_cena(U2))
        U2 = copy.deepcopy(U)
        U2["sprzedaz"]["maks_zwrot_oczekiwany"] = 1.0
        with self.assertRaises(DP.BladDanych):
            DP.ceny_sprzedazy(U2, DP.szanse_i_cena(U2))
        # tryb „rosnaca” z niższym startem obniża podłogę — sprzedaż liczy się od niej
        U2 = copy.deepcopy(U)
        U2["jajka"][0]["cena"]["start"] = 100
        j2 = DP.szanse_i_cena(U2)[0]
        self.assertEqual(j2["podloga_ceny"], 100)
        self.assertEqual(DP.ceny_sprzedazy(U2, [j2])[0]["zoledziak"], 6)

    def test_1f_skille_d101_w_granicach_stanu_gracza(self):
        # D-101: różne premie i żywioły; pospolite i zwykłe tylko mała pasywka; każdy skill przechodzi
        # przez Sygnaly/Modyfikatory stanu gracza (czysty_modyfikator) bez odmowy
        DS = _modul_stanu("dane_stanu_test_petow", "dane.py")
        LS = _modul_stanu("logika_stanu", "logika_stanu.py")
        _, Ds = DS.dane_z_przypadkami()
        rodzaje = set()
        for p in D["pety"]:
            mod = LP.mod_peta(D, p["id"])
            czysty, powod = LS.czysty_modyfikator(Ds, mod)
            self.assertIsNotNone(czysty, (p["id"], powod, mod))
            wartosci = list((mod.get("procent") or {}).values()) + list((mod.get("lup") or {}).values())
            if p["rzadkosc"] in ("pospolity", "zwykly"):
                self.assertNotIn("pasywki", mod, p["id"])
                self.assertTrue(wartosci and max(wartosci) <= 0.05, (p["id"], mod))  # D-286: do 5 %
            else:
                # D-286: rzadki 20 % — pet z dwiema statystykami dzieli premię (Liściolis 10 % + 10 %)
                self.assertTrue("pasywki" in mod or sum((mod.get("procent") or {}).values()) >= 0.2 - 1e-9, (p["id"], mod))
            for n in mod.get("pasywki", []):
                self.assertIn(n, Ds["pasywki_silnika"], (p["id"], n))
            rodzaje |= {"lup_" + k for k in mod.get("lup", {})} | {"stat_" + k for k in mod.get("procent", {})}
            if p["skill"].get("zywiol"):
                rodzaje.add("zywiol_" + p["skill"]["zywiol"])
            # jedno krótkie zdanie (tablica, okno, napis po wykluciu)
            self.assertLessEqual(len(LP.opis_skilla(D, p)), 80, p["id"])
        self.assertTrue({"lup_zloto", "lup_doswiadczenie"} <= rodzaje, rodzaje)
        self.assertGreaterEqual(len([r for r in rodzaje if r.startswith("stat_")]), 5, rodzaje)
        self.assertGreaterEqual(len([r for r in rodzaje if r.startswith("zywiol_")]), 3, rodzaje)
        # każdy żywioł działa dla każdej klasy: zaklęcie broni (podpalenie / trucizna przy ciosie — każda klasa) albo
        # pasywka dla każdej klasy (stan gracza liczy tylko pasywki klasy gracza)
        for zid, z in D["zywioly"].items():
            klasy = {Ds["pasywki_silnika"][n]["klasa"] for n in z["pasywki"]}
            self.assertTrue(z.get("zaklecie") in Ds["zaklecia_silnika"] if z.get("zaklecie") else klasy == set(Ds["klasy"]),
                            (zid, klasy))
        self.assertIn(D["kontener"], Ds["wydatki"]["zrodla"])
        self.assertEqual(Ds["modyfikatory"]["zrodlo_pety"], U["stan_gracza"]["zrodlo_modyfikatora"])


# ============================================================================================== 2. modele
class TestModeli(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rigi = DP.rigi(U)
        cls.klocki = {p["id"]: DP.rig_klockow(p) for p in Z_KLOCKOW}

    def test_2a_klipy_i_czesci(self):
        for p in Z_KLOCKOW:
            R = self.rigi[p["id"]]
            # 29.11.2026 (Paweł: animacje rzadkich petów): epickie i legendarne mają też „popis” (bez pętli) — gra
            # puszcza go co kilka sekund w spoczynku razem z efektem rzadkości (efekty_rzadkosci w ustawieniach)
            rzadki = p["rzadkosc"] in ("epicki", "legendarny")
            # 15.12.2026 (pety lasu w stylu Candy Sky): niższe rzadkości z lasu mają „psotę” — gest bez efektów
            psotny = not rzadki     # od 15.12.2026 (Paweł) wszystkie pety niższych rzadkości mają psotę zamiast popisu
            self.assertEqual(set(R["klipy"]), {"spoczynek", "chod", "radosc", "wyklucie"} | ({"popis"} if rzadki else set())
                             | ({"psota"} if psotny else set()), p["id"])
            self.assertTrue(R["klipy"]["spoczynek"]["petla"] and R["klipy"]["chod"]["petla"])
            self.assertFalse(R["klipy"]["wyklucie"]["petla"] or R["klipy"]["radosc"]["petla"])
            if rzadki:
                self.assertFalse(R["klipy"]["popis"]["petla"], p["id"])
                motyw = U["efekty_rzadkosci"]["pety"][p["id"]]["motyw"]             # każdy rzadki pet ma własny efekt w module
                with open(os.path.join(ZR, "EfektyPetow.luau"), encoding="utf-8") as f:
                    self.assertIn("%s = %s" % (motyw, motyw), f.read().split("local MOTYWY = {")[1].split("}")[0], p["id"])
            self.assertLessEqual(len(R["czesci"]), LIMIT_CZESCI_PETA, "%s: za dużo części dla peta przy graczu" % p["id"])
            # 13 od 15.12.2026: powieki i latarenka / korona; lis 14: zad i tylne stopy, żeby z siadu biegł na 4 łapach
            self.assertLessEqual(len(R["kosci"]), 14 if p["id"] == "lisciolis" else 13, p["id"])
            self.assertIsNotNone(R["glowa"], p["id"])
            self.assertTrue(1.4 <= R["wysokosc"] <= 3.4, (p["id"], R["wysokosc"]))
        # 26.11.2026: rigów jajek z klocków nie ma (jajka mają scenkę Pawła) — tylko pety
        self.assertEqual(set(self.rigi), {p["id"] for p in Z_MODELEM})

    def test_2b_rozne_sylwetki_i_efektowniejsze_rzadsze(self):
        wymiary = []
        for j in D["jajka"]:
            neony = []
            for pid in j["pula"]:
                R = self.klocki[pid]
                xs = [abs(c[3]) + c[9] / 2 for c in R["czesci"]]
                zs = [c[5] for c in R["czesci"]]
                wymiary.append((round(R["wysokosc"], 1), round(2 * max(xs), 1), round(max(zs) - min(zs), 1)))
                neon = R["materialy"].index(["Neon", 0.0]) if ["Neon", 0.0] in R["materialy"] else -1
                neony.append(sum(1 for c in R["czesci"] if c[13] == neon and c[2] not in ("Blysk L", "Blysk P")))
            self.assertEqual(neony[:3], [0, 0, 0], "%s: pospolite, zwykłe i rzadkie bez świecenia (poza odblaskiem oczu)"
                             % j["id"])
            # epicki i legendarny świecą (Neon); legendarny od 17.11 tylko kryształy i klejnot — cały Neon poroża zlewał
            # się w grze w plamę; przy wykluciu oba dostają słup światła (KlientPetow, nr rzadkości ≥ 4)
            self.assertTrue(neony[3] >= 3 and neony[4] >= 3, (j["id"], neony))
        self.assertEqual(len(set(wymiary)), len(wymiary), wymiary)

    def test_2b2_gladkie_pety(self):
        """24.12.2026 (D-341, Paweł): pety krain mają gładkie siatki, a kości, klipy i wysokość z modelu z brył."""
        with open(os.path.join(PAKIET, "pety_v3_siatki.json"), encoding="utf-8") as f:
            siatki = json.load(f)
        with open(os.path.join(PAKIET, "pety_siatki_zasoby.json"), encoding="utf-8") as f:
            stan = json.load(f)
        self.assertEqual({p["id"] for p in GLADKIE}, set(siatki))
        for p in GLADKIE:
            R, K, S = self.rigi[p["id"]], self.klocki[p["id"]], siatki[p["id"]]
            self.assertEqual((R["siatki"], R["czesci"]), (p["id"], []))
            self.assertEqual({k: R[k] for k in ("kosci", "klipy", "glowa", "hrp", "wysokosc")},
                             {k: K[k] for k in ("kosci", "klipy", "glowa", "hrp", "wysokosc")}, p["id"])
            self.assertEqual({k[0] for k in R["kosci"]}, set(S["kosci"]), "siatka na każdą kość")
            self.assertTrue(3500 <= S["trojkaty"] <= 5600, (p["id"], S["trojkaty"]))
            wys = max(s["srodek"][1] + s["rozmiar"][1] / 2 for s in S["kosci"].values()) * p.get("skala", 1.0)
            self.assertLess(abs(wys - R["wysokosc"]), 0.16, (p["id"], wys, R["wysokosc"]))
            self.assertEqual(S["swieci"], p["rzadkosc"] in ("epicki", "legendarny"), "świecą tylko epickie i legendarne")
            self.assertTrue(stan[p["id"]]["wstawione"] and stan[p["id"]]["moderacja"] == "Approved", p["id"])

    def test_2c_plansze_i_portrety_z_blendera(self):
        modele = [(p["id"], p["id"]) for p in Z_KLOCKOW]
        for folder, mid in modele:
            for przyrostek in ("_plansza.jpg", "_bohater.jpg", "_ikona.png", ".glb", ".fbx"):
                sciezka = os.path.join(REPO, "swiat", "postacie", "wynik", folder, mid + przyrostek)
                self.assertTrue(os.path.isfile(sciezka), "brak %s — python -B swiat/postacie/przebuduj.py %s --bez-filmow"
                                % (os.path.relpath(sciezka, REPO), folder))

    def test_2d_bez_starych_inkubatorow(self):
        # 26.11.2026 (Karol: „usuń stare jajka … i zastąp je nowymi, w 100%”): pakiet nie buduje inkubatorów, nie ma
        # ich podpowiedzi E ani animacji u klienta; zakup tylko przez haczyk scenki jajka (src/server/JajkoKorowe)
        self.assertEqual(sorted(f for f in os.listdir(os.path.join(PAKIET, "zrodla", "rigi")) if f.endswith(".luau")),
                         sorted("Rig_%s.luau" % p["id"] for p in U["pety"]))
        self.assertEqual(ZB.FOLDERY, ["Moduly", "Moduly/Rigi", "Zdalne", "Sygnaly", "Zagroda"])
        self.assertIn(("RemoteFunction", "Zdalne/SprzedajPety"), ZB.INNE)
        cz = bez_komentarzy(ZB.CZESCI)
        self.assertNotIn("inkubator", cz.lower())
        self.assertNotIn("D.jajka", cz)
        s, k = bez_komentarzy(SERWER), bez_komentarzy(KLIENT)
        for zakazane in ("punkt_e", "przyInkubatorze", "D.inkubator", "polozenie.e"):
            self.assertNotIn(zakazane, s, zakazane)
        for zakazane in ("przygotujInkubator", "sekwencjaWyklucia", "D.inkubator", "polozenie", "PodstawaJajka",
                         "Rig.zbuduj(dj"):
            self.assertNotIn(zakazane, k, zakazane)
        self.assertFalse({"inkubator", "modele"} & set(D), "sekcje inkubatora w danych")
        self.assertEqual(set(D["wyklucie"]), {"_opis", "blokada_s"})
        # haczyk zakupu, z którego korzysta scenka Pawła, jest na miejscu (z opcją bezPokazu)
        scenka = czytaj(REPO, "src", "server", "JajkoKorowe.server.luau")
        self.assertTrue(re.search(r'haczyk:Invoke\("kup", gracz, st\.id, \{ bezPokazu = true', scenka),
                        "scenka jajka kupuje haczykiem serwera petów, bez pokazu")
        self.assertIn('polecenie == "kup"', s)
        self.assertIn("opcje.bezPokazu == true", s)


# ============================================================================================== 3. logika
class TestLogiki(unittest.TestCase):
    def test_3a_sto_tysiecy_losowan(self):
        for j in D["jajka"]:
            los = random.Random("1711-" + j["id"])
            n = 100000
            licz = {s["pet"]: 0 for s in j["szanse"]}
            for _ in range(n):
                licz[LP.losuj(D, j, los.random())] += 1
            for s in j["szanse"]:
                p = s["szansa"]
                sigma = (p * (1 - p) / n) ** 0.5
                self.assertLess(abs(licz[s["pet"]] / n - p), 4.5 * sigma, (j["id"], s, licz))
            self.assertGreater(licz[j["pula"][-1]], 0)
            self.assertEqual(set(licz), set(j["pula"]), "z jajka tylko pety jego puli")

    def test_3b_cena(self):
        # decyzja Karola 17.11: cena stała dla każdego jajka (domyślny tryb), rośnie tylko między biomami
        for j in D["jajka"]:
            c = j["cena"]
            self.assertEqual(c["tryb"], "stala", j["id"])
            self.assertEqual({LP.cena(D, j, n) for n in list(range(15)) + [-1, 2.5, None, "3"]}, {c["stala"]}, j["id"])
            # przełącznik „rosnaca” (w danych zostaje): od startu, nie maleje, do maks
            ceny = [LP.cena(D, j, n, "rosnaca") for n in range(15)]
            self.assertEqual(ceny[0], c["start"])
            self.assertEqual(ceny, sorted(ceny), "cena nie maleje")
            self.assertEqual(max(ceny), c["maks"])
            self.assertEqual(LP.cena(D, dict(j, cena=dict(c, tryb="rosnaca")), 2), c["start"] + 2 * c["krok"])
            for zle in (-1, 2.5, None, "3"):
                self.assertEqual(LP.cena(D, j, zle, "rosnaca"), c["start"])
        las, bagno = D["jajka"][:2]
        self.assertEqual((las["cena"]["stala"], bagno["cena"]["stala"]), (300, 750))
        self.assertLess(las["cena"]["stala"], las["cena"]["kalkulator"], "tańsza niż kalkulator (1000)")
        self.assertEqual(LP.cena(D, dict(las, cena=dict(las["cena"], tryb="kalkulator")), 3), las["cena"]["kalkulator"])
        self.assertGreater(bagno["cena"]["stala"], las["cena"]["stala"], "w Bagnie więcej Złota — droższe jajko")
        # napis ceny na tablicy i nad jajkiem
        self.assertEqual(LP.opis_ceny(D, las), "price: 300 fish")
        self.assertEqual(LP.opis_ceny(D, bagno), "price: 750 fish")
        self.assertEqual(LP.opis_ceny(D, las, "rosnaca"), "from 300 fish · rises with every egg")

    def test_3b2_licznik_osobny_i_wspolny(self):
        las, bagno = D["jajka"][:2]
        w = {las["id"]: 4, bagno["id"]: 1, "inny_cel": 9}
        self.assertEqual((LP.kupione(D, las, w, "osobny"), LP.kupione(D, bagno, w, "osobny")), (4, 1))
        self.assertEqual((LP.kupione(D, las, w, "wspolny"), LP.kupione(D, bagno, w, "wspolny")), (5, 5))
        self.assertEqual(LP.kupione(D, las, w), LP.kupione(D, las, w, D["licznik_ceny"]["tryb"]))
        for zle in (None, "x", {las["id"]: -2}, {las["id"]: 1.5}, {las["id"]: "3"}):
            self.assertEqual(LP.kupione(D, las, zle, "wspolny"), 0, zle)
        # przy cenie stałej (domyślnej) licznik nie zmienia ceny; przy rosnącej: osobny — jajka z lasu nie podnoszą
        # ceny jajka Bagna, wspólny — podnoszą
        for tryb in ("osobny", "wspolny"):
            self.assertEqual(LP.cena(D, bagno, LP.kupione(D, bagno, {las["id"]: 5}, tryb)), bagno["cena"]["stala"])
        self.assertEqual(LP.cena(D, bagno, LP.kupione(D, bagno, {las["id"]: 5}, "osobny"), "rosnaca"), bagno["cena"]["start"])
        self.assertGreater(LP.cena(D, bagno, LP.kupione(D, bagno, {las["id"]: 5}, "wspolny"), "rosnaca"),
                           bagno["cena"]["start"])

    def test_3c_decyzja_i_teksty(self):
        self.assertEqual(LP.decyzja(D, {"stan_gracza": False, "jajko": "jajko_lesne"})["powod"], "brak_stanu")
        self.assertEqual(LP.decyzja(D, {"stan_gracza": True, "jajko": "xx"})["powod"], "nieznane_jajko")
        self.assertEqual(LP.decyzja(D, {"stan_gracza": True, "jajko": "jajko_lesne", "zajety": True})["powod"],
                         "trwa_wyklucie")
        self.assertEqual(LP.tekst_braku(D, 120, 180, 300), "You need 120 fish more (you have 180, the egg costs 300)")
        self.assertEqual(LP.tekst_braku(D, 1, 299, 300), "You need 1 fish more (you have 299, the egg costs 300)")
        self.assertEqual(LP.tekst_braku_ulepszenia(D, 1, 999, 1000),
                         "You need 1 fish more (you have 999, the upgrade costs 1000)")
        self.assertEqual([LP.procent(x) for x in (0.5, 0.02, 0.005)], ["50%", "2%", "0.5%"])
        self.assertEqual(LP.opis_skilla(D, LP.pet(D, "zoledziak")), "+2% fish from fights")
        self.assertEqual(LP.opis_skilla(D, LP.pet(D, "lisciolis")), "+10% Dexterity and Luck")  # D-286
        self.assertEqual(LP.opis_skilla(D, LP.pet(D, "ognik")), "Fire: sets the enemy ablaze on hit (25%)")
        self.assertEqual(LP.opis_skilla(D, LP.pet(D, "wazeczka")), "Venom: poisons the enemy on hit (30%)")
        self.assertEqual(LP.opis_skilla(D, LP.pet(D, "jelonek_gaju")),
                         "Crystal: hits land harder, +50% Strength, +5% fish and XP from fights")  # D-286
        # waluta to Rybki (D-146, atrybut Gold), po angielsku „fish” (od 29.11.2026, jak HUD): jedna forma w każdym
        # przypadku i przy każdej liczbie — mechanizm odmiany (forma 1 / 2–4 / 5+) zostaje w danych
        oczek = {n: ("fish", "fish", "fish") for n in (0, 1, 2, 4, 5, 11, 12, 14, 21, 22, 25, 100, 101, 102, 112)}
        for n, (m, b, d) in oczek.items():
            self.assertEqual([LP.ile_rybek(D, n), LP.ile_rybek(D, n, "b"), LP.ile_rybek(D, n, "d")],
                             ["%d %s" % (n, m), "%d %s" % (n, b), "%d %s" % (n, d)], n)
        T = D["teksty"]
        self.assertEqual(T["ulepsz"] % (4, LP.ile_rybek(D, 1000, "b")), "More slots: 4 for 1000 fish")
        self.assertEqual([LP.opis_przychodu(D, s) for s in (0, 1 / 60.0, 0.05, 0.1, 0.04, 0.2, 22 / 60.0, 0.25)],
                         ["+0 fish/min", "+1 fish/min", "+3 fish/min", "+6 fish/min", "+2.4 fish/min",
                          "+12 fish/min", "+22 fish/min", "+15 fish/min"])
        teksty = [x for t in list(T.values()) + [v["pl"] for v in D["sprzedaz"]["teksty"].values()]
                  for x in (t if isinstance(t, list) else [t])]
        self.assertFalse([t for t in teksty if "Złot" in t or "złot" in t], "waluta to Rybki, nie Złoto")
        self.assertFalse([t for t in teksty if re.search(r"\b(gold|coins?)\b", t, re.I)], "waluta to fish, nie gold")
        self.assertEqual((LP.opis_skilla_krotki(D, LP.pet(D, "ognik")), LP.opis_skilla_krotki(D, LP.pet(D, "lisciolis"))),
                         ("Fire", "+10% Dexterity and Luck"))
        self.assertEqual(LP.mod_peta(D, "ognik"), {"pasywki": ["ognista_rozdzka"], "zaklecie": "podpalenie"})
        self.assertEqual(LP.mod_peta(D, "wazeczka"), {"pasywki": ["kumulowanie_trucizny"], "zaklecie": "trucizna"})
        self.assertEqual(LP.premia_peta(D, "lisciolis"), {"zloto": 0, "doswiadczenie": 0})
        self.assertIsNone(LP.mod_peta(D, "obcy"))
        self.assertEqual(LP.decyzja(D, {"stan_gracza": True, "jajko": "jajko_bagienne"})["ok"], True)
        self.assertEqual(LP.jajko_krainy(D, "bagno")["id"], "jajko_bagienne")
        self.assertEqual(LP.jajko_krainy(D, "dzungla")["id"], "jajko_dzungli")
        self.assertEqual(LP.jajko_krainy(D, "pustynia")["id"], "jajko_pustyni")      # 17.12.2026: jajko Pustyni w danych
        self.assertIsNone(LP.jajko_krainy(D, "kosmos"))

    def test_3j_rybki_na_sekunde_i_sprzedaz(self):
        # 26.11.2026: każdy pet ma swoje Rybki/s (ta sama liczba, którą płaci zagroda) i cenę kopii w wierszach okna
        self.assertEqual([LP.rybki_tekst(v) for v in (0.015, 0.04, 0.1, 0.1625, 0.25, 0.45, 1.25, 0, None)],
                         ["+0.015/s", "+0.04/s", "+0.1/s", "+0.16/s", "+0.25/s", "+0.45/s", "+1.3/s", "+0/s", "+0/s"])
        w = LP.wiersze_zagrody(D, {"zoledziak": 2, "ognik": 1}, "zoledziak", ["ognik"])
        self.assertEqual([(x["pet"], x["rybki_s"], x["rybki"], x["w_zagrodzie"], x["sprzedaz"]) for x in w],
                         [("zoledziak", LP.stawka(D, "zoledziak"), LP.rybki_tekst(LP.stawka(D, "zoledziak")), False, 18),
                          ("ognik", LP.stawka(D, "ognik"), LP.rybki_tekst(LP.stawka(D, "ognik")), True, 337)])
        # stawki z ustawień (10.12.2026, balans v5: × 2,5; mnożniki jajek bez zmian) — żołędziak pospolity z lasu, ognik
        # epicki z Bagna; generator danych zaokrągla stawkę do 4 miejsc (0,40625 → 0,4062)
        Z = U["zagroda"]
        self.assertAlmostEqual(LP.stawka(D, "zoledziak"), Z["stawki_s"]["pospolity"] * Z["mnozniki_jajek"]["jajko_lesne"], places=3)
        self.assertAlmostEqual(LP.stawka(D, "ognik"), Z["stawki_s"]["epicki"] * Z["mnozniki_jajek"]["jajko_bagienne"], places=3)
        self.assertFalse(LP.wiersze_zagrody(D, {"ognik": 1}, None)[0]["w_zagrodzie"], "bez listy stojących — False")
        # decyzja: pozycje po kolei, z kopiami, które zostały
        kop = {"zoledziak": 3, "ognik": 1, "jelonek_gaju": 1, "palkus": 2}
        d = LP.sprzedaz(D, kop, "zoledziak", ["ognik"], ["zoledziak", {"pet": "palkus", "ile": 2}, "ognik",
                                                         {"pet": "zoledziak", "ile": 2}, "obcy", {"pet": "palkus"}])
        self.assertEqual([(r["pet"], r["ok"], r["powod"]) for r in d["wyniki"]],
                         [("zoledziak", True, "ok"), ("palkus", True, "ok"), ("ognik", False, "w_zagrodzie"),
                          ("zoledziak", False, "aktywny"), ("obcy", False, "nieznany"), ("palkus", False, "zly_wpis")])
        self.assertEqual((d["ok"], d["sztuk"], d["suma"], d["pozycje"]), (True, 3, 18 + 2 * 45, {"zoledziak": 1, "palkus": 2}))
        # ostatni pet gracza zostaje (bez aktywnego i bez zagrody)
        d = LP.sprzedaz(D, {"ognik": 2}, None, [], [{"pet": "ognik", "ile": 2}])
        self.assertEqual((d["ok"], d["powod"]), (False, "ostatni"))
        self.assertEqual(LP.sprzedaz(D, {"ognik": 2}, None, [], ["ognik"])["suma"], 337)
        for zla in ([], "x", None, ["ognik"] * (D["sprzedaz"]["maks_pozycji"] + 1)):
            self.assertEqual(LP.sprzedaz(D, kop, None, [], zla)["powod"], "zla_lista")


class TestLitosci(unittest.TestCase):
    """D-309 (Karol 20.12.2026): ukryta litość na legendarnego peta — osobny licznik dla każdego jajka, szansa bazowa
    bez zmian (2%), litość tnie tylko skrajny pech (od 150. otwarcia, pewny przy 199.; poprawka liczb 20.12), licznik
    ukryty (gra pokazuje szanse bazowe)."""

    def test_3k_dane_i_szanse_bazowe_na_tablicy(self):
        L = U["litosc"]
        self.assertEqual(L["rzadkosc"], "legendarny")
        for j in D["jajka"]:
            Lj = LP.litosc(D, j)
            self.assertIsNotNone(Lj, j["id"])
            self.assertEqual(Lj, {"pet": j["pula"][-1], "od": L["od"], "krok": L["krok"], "maks": L["licznik_maks"]})
            self.assertEqual(LP.pet(D, Lj["pet"])["rzadkosc"], "legendarny")
            # tablica szans (okno jajka) = szanse bazowe, bez litości
            self.assertEqual([w["szansa"] for w in LP.wiersze_szans(D, j)], [LP.procent(s["szansa"]) for s in j["szanse"]])
            self.assertEqual(LP.wiersze_szans(D, j)[-1]["szansa"], LP.procent(L["baza"]))
        # litość ukryta: klient, okno jajka i scenka wyklucia nie znają licznika
        for plik in (KLIENT, czytaj(REPO, "src", "client", "JajkoKoroweClient.client.luau"),
                     czytaj(REPO, "src", "client", "WyklucieCandy.luau"), czytaj(REPO, "src", "server", "JajkoKorowe.server.luau"),
                     czytaj(REPO, "src", "server", "OknoPetow.server.luau")):
            self.assertNotIn("litosc", plik.lower().replace("ś", "s").replace("ć", "c"))
        # haczyk "stan" (czytają go okna) nie podaje licznika; haczyk "litosc" tylko w próbach (blok @proby)
        s = SERWER
        i = s.index('polecenie == "stan"')
        self.assertNotIn("litosc", s[i:s.index("warn(P", i)])
        j = s.index('polecenie == "litosc"')
        a = s.rfind("-- @proby", 0, j)
        self.assertGreater(a, 0)
        self.assertEqual(s.find("-- @/proby", a, j), -1)
        self.assertGreater(s.find("-- @/proby", j), j)

    def test_3l_szanse_po_litosci(self):
        for j in D["jajka"]:
            Lj = LP.litosc(D, j)
            baza = {s["pet"]: s["szansa"] for s in j["szanse"]}
            leg = j["pula"][-1]
            poprz = None
            for n in range(0, 260):
                sz = {s["pet"]: s["szansa"] for s in LP.szanse_z_litoscia(D, j, n)}
                self.assertAlmostEqual(sum(sz.values()), 1.0, places=9, msg=(j["id"], n))
                self.assertTrue(all(v >= -1e-12 for v in sz.values()), (j["id"], n, sz))
                if n < Lj["od"]:
                    self.assertEqual(sz, baza, n)
                else:
                    oczek = min(1.0, baza[leg] + Lj["krok"] * (n - Lj["od"] + 1))
                    self.assertAlmostEqual(sz[leg], oczek, places=9, msg=(j["id"], n))
                    # najpierw schodzi najczęstsza rzadkość (pospolity), dopiero gdy jej zabraknie — następne
                    # (pula idzie od najczęstszej: zmienione są tylko pierwsze, wszystkie poza ostatnią z nich — do zera)
                    inne = j["pula"][:-1]
                    zmienione = [p for p in inne if abs(sz[p] - baza[p]) > 1e-12]
                    self.assertEqual(zmienione, inne[:len(zmienione)], (j["id"], n, sz))
                    for p in zmienione[:-1]:
                        self.assertAlmostEqual(sz[p], 0.0, places=12, msg=(j["id"], n, p))
                if poprz is not None:
                    self.assertGreaterEqual(sz[leg], poprz - 1e-12)
                poprz = sz[leg]
            self.assertAlmostEqual(LP.szanse_z_litoscia(D, j, Lj["od"] + 10)[0]["szansa"],
                                   baza[j["pula"][0]] - 11 * Lj["krok"], places=9)
            self.assertEqual(LP.szanse_z_litoscia(D, j, 10 ** 6)[-1]["szansa"], 1.0)
            for zle in (-5, 2.5, "90", None, True, float("nan")):
                self.assertEqual(LP.szanse_z_litoscia(D, j, zle), j["szanse"], zle)
        bez = dict(D["jajka"][0])
        bez.pop("litosc")
        self.assertEqual(LP.szanse_z_litoscia(D, bez, 500), bez["szanse"])
        self.assertEqual(LP.licznik_po(D, bez, 7, "zoledziak"), 0)

    def test_3m_licznik_zeruje_legendarny_i_osobny_dla_jajka(self):
        las, bagno = D["jajka"][0], D["jajka"][1]
        self.assertEqual(LP.licznik_po(D, las, 0, "zoledziak"), 1)
        self.assertEqual(LP.licznik_po(D, las, 74, "swietlikowka"), 75)
        self.assertEqual(LP.licznik_po(D, las, 90, "jelonek_gaju"), 0, "legendarny zeruje licznik")
        self.assertEqual(LP.licznik_po(D, las, 90, "perlowa_wydra"), 91, "legendarny z innego jajka nie zeruje")
        self.assertEqual(LP.licznik_po(D, las, LP.litosc(D, las)["maks"], "zoledziak"), LP.litosc(D, las)["maks"])
        self.assertEqual(LP.licznik_po(D, las, "x", "zoledziak"), 1)
        # gracz otwiera na zmianę dwa jajka (także po trzy naraz — Triple Hatch to trzy osobne otwarcia): liczniki osobne
        los = random.Random(309)
        licz = {las["id"]: 0, bagno["id"]: 0}
        czekania = {las["id"]: [], bagno["id"]: []}
        od_ost = {las["id"]: 0, bagno["id"]: 0}
        for _ in range(60000):
            j = los.choice((las, bagno))
            for _ in range(los.choice((1, 3))):
                n = licz[j["id"]]
                pet = LP.losuj(D, j, los.random(), n)
                self.assertIn(pet, j["pula"])
                licz[j["id"]] = LP.licznik_po(D, j, n, pet)
                od_ost[j["id"]] += 1
                self.assertEqual(licz[j["id"]], 0 if pet == j["pula"][-1] else od_ost[j["id"]])
                if pet == j["pula"][-1]:
                    czekania[j["id"]].append(od_ost[j["id"]])
                    od_ost[j["id"]] = 0
        gwarancja = LP.litosc(D, las)["od"] + int(math.ceil((1 - las["szanse"][-1]["szansa"]) / LP.litosc(D, las)["krok"] - 1e-9))
        for jid, w in czekania.items():
            self.assertGreater(len(w), 1000, jid)
            self.assertLessEqual(max(w), gwarancja, jid)
            self.assertLess(abs(sum(w) / len(w) - 47.96), 2.5, jid)
        self.assertEqual(LP.czysta_litosc(D, {"jajko_lesne": 12, "jajko_bagienne": 0, "jajko_smoka": 4, "jajko_dzungli": -1,
                                              "jajko_pustyni": 2.5}), {"jajko_lesne": 12})
        self.assertEqual(LP.czysta_litosc(D, None), {})
        self.assertEqual(LP.czysta_litosc(D, {"jajko_lesne": 10 ** 9}), {"jajko_lesne": LP.litosc(D, las)["maks"]})

    def test_3n_rozklad_40_tysiecy_graczy(self):
        """D-309 z poprawką liczb 20.12: szansa bazowa legendarnego bez zmian (2% z progresja.py — szczęście na starcie,
        np. w pierwszych 4 jajkach biomu, zostaje), średnia najwyżej 5% krótsza, litość dopiero za 90. percentylem
        (90% graczy dostaje legendarnego jak dziś), pewny najpóźniej ok. 200. otwarcia; bez litości ogon jest dużo dłuższy."""
        import litosc_jajek as LJ
        dzis = 1.0 / progresja.ZALOZENIA["szanse_jajka"][-1]
        for nr, j in enumerate(D["jajka"]):
            self.assertEqual(j["szanse"][-1]["szansa"], progresja.ZALOZENIA["szanse_jajka"][-1], j["id"])
            srednia, p90, gwar = LJ.rozklad(D, j)
            p90_przed = LJ.rozklad(D, LJ.jajko_przed(j))[1]
            self.assertTrue(-0.05 <= srednia / dzis - 1 <= 0, (j["id"], srednia))
            self.assertGreater(LP.litosc(D, j)["od"], p90_przed)
            self.assertIsNotNone(gwar)
            self.assertLessEqual(gwar, 200)
            self.assertLessEqual(p90, p90_przed)
        los = random.Random(2012)
        j = D["jajka"][0]
        w = [LJ.czekanie(D, j, los) for _ in range(40000)]
        st = LJ.statystyki(w)
        self.assertLess(abs(st["srednia"] / dzis - 1), 0.06, st)
        self.assertLessEqual(st["maks"], LJ.rozklad(D, j)[2])
        przed = [LJ.czekanie(D, LJ.jajko_przed(j), los) for _ in range(40000)]
        self.assertGreater(max(przed), 2 * st["maks"])
        # rzadki łup zostaje tak samo rzadki: udział legendarnych w długiej serii ≈ 1 / średnia (dziś 2%)
        ud = LJ.udzialy(D, j, random.Random(7), 200000)
        self.assertLess(abs(ud[j["pula"][-1]] - 1.0 / LJ.rozklad(D, j)[0]), 0.002)
        self.assertLess(abs(ud[j["pula"][-1]] - progresja.ZALOZENIA["szanse_jajka"][-1]), 0.002)


def luau_logika():
    it = LM.Interpreter()
    rs = LM.Tabela()
    rs.set("IsStudio", lambda _s: True)
    game = LM.Tabela()
    game.set("GetService", lambda _s, _n: rs)
    it.globalne.z["game"] = game
    Dl = it.wykonaj(DANE_LUAU, "DanePetow.luau")[0]
    Ll = it.wykonaj(LOGIKA, "LogikaPetow.luau")[0]
    return it, Dl, Ll


@unittest.skipIf(LM is None, "brak tools/walka/luau_mini.py — Luau nie wykonany")
class TestZagrody(unittest.TestCase):
    """Zagroda petów (25.11.2026): stawki, miejsca, wybór — lustro w Pythonie (Luau: przypadki wzorcowe)."""

    def test_3g_stawki_rosna_z_rzadkoscia_i_biomem(self):
        Z = D["zagroda"]
        for j in D["jajka"]:
            st = [LP.stawka(D, x) for x in j["pula"]]
            self.assertEqual(st, sorted(st), j["id"])
            for x in j["pula"]:
                p = LP.pet(D, x)
                self.assertAlmostEqual(p["rybki_s"], Z["stawki_s"][p["rzadkosc"]] * Z["mnozniki_jajek"][j["id"]], 4)
        self.assertEqual([p["miejsc"] for p in Z["poziomy"]], [5])     # 3.12.2026: najwyżej 5 petów, bez ulepszania
        self.assertEqual(LP.stawka(D, "obcy"), 0)

    def test_3h_kto_stoi_w_zagrodzie(self):
        ids = [p["id"] for p in D["pety"] if not p.get("premium")]
        kopie = {x: 1 for x in ids}
        # D-332: pet Unique z jajka premium stoi przed legendarnymi (najwyższa rzadkość)
        self.assertEqual(LP.w_zagrodzie(D, dict(kopie, prism_pegasus=1), None, None, 2), ["prism_pegasus", "yeti_maluch"])
        # najrzadsze: legendarne trzech jajek, potem epickie; przy tej samej rzadkości wyższa stawka (dalszy biom)
        st = LP.w_zagrodzie(D, kopie, None, None, 8)
        self.assertEqual(st[:5], ["yeti_maluch", "sfinksik", "jaguarek", "perlowa_wydra", "jelonek_gaju"])   # 21.12: + Góry
        self.assertEqual(st[5:6], ["irbis"])
        # aktywny i pety na wyprawie nie stoją; kopie 0 = nieposiadany
        st = LP.w_zagrodzie(D, dict(kopie, perlowa_wydra=0), "jaguarek", None, 8, {"jelonek_gaju": True})
        self.assertNotIn("jaguarek", st)
        self.assertNotIn("perlowa_wydra", st)
        self.assertNotIn("jelonek_gaju", st)
        self.assertEqual(len(st), 8)
        # wybór ręczny w kolejności gracza, bez powtórzeń i obcych, najwyżej tyle, ile miejsc
        self.assertEqual(LP.w_zagrodzie(D, kopie, None, ["zoledziak", "zoledziak", "obcy", "palkus", "ognik"], 2),
                         ["zoledziak", "palkus"])
        self.assertEqual(LP.w_zagrodzie(D, kopie, None, [], 8), [])
        # tik: tylko całe Rybki, reszta czeka; długa przerwa nie daje zaległości
        self.assertEqual(LP.tik(D, 0, 0.3, 5), (1, 0.5))
        ile, r = LP.tik(D, 0.5, 0.3, 5)
        self.assertEqual((ile, round(r, 9)), (2, 0.0))
        self.assertEqual(LP.tik(D, 0, 1, 10 ** 6)[0], D["zagroda"]["tik_maks_s"])

    def test_3i_szesc_albo_osiem_znacznikow(self):
        """Mapa może mieć 5, 6 albo 8 znaczników zagroda_miejsce_N: dane biorą tyle, ile jest; logika miejsc (od 3.12.2026
        jeden poziom, 5) od mapy nie zależy, a klient stawia najwyżej tyle modeli, ile znaczników."""
        stary = DP._znaczniki
        for n in (5, 6, 8):
            def podmiana(sciezka, n=n):
                z = stary(sciezka)
                if "zagroda" in z:
                    m = z["zagroda"]["miejsca_petow"]
                    while len(m) < n:
                        m.append(dict(m[-1]))
                    z["zagroda"]["miejsca_petow"] = m[:n]
                return z
            DP._znaczniki = podmiana
            try:
                Dn = DP.podstawa()
            finally:
                DP._znaczniki = stary
            self.assertEqual(len(Dn["polozenia"]["miejsca_petow"]), n)
            self.assertEqual(LP.miejsca_zagrody(Dn, 4), 5)
        k = bez_komentarzy(KLIENT)
        self.assertIn("local miejsca = D.polozenia.miejsca_petow", k)
        self.assertIn("if i < #miejsca then", k)


class TestLuau(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.it, cls.Dl, cls.L = luau_logika()

    def wolaj(self, nazwa, *argi):
        return [LM.z_luau(x) for x in self.it.wywolaj(self.L.get(nazwa), [LM.do_luau(a) if not isinstance(a, LM.Tabela)
                                                                         else a for a in argi])]

    def test_3d_przypadki_wzorcowe(self):
        ok, n, bledy = self.it.wywolaj(self.L.get("sprawdzPrzypadki"), [self.Dl])
        self.assertTrue(ok, LM.z_luau(bledy))
        self.assertEqual(int(n), sum(len(v) for v in D["przypadki"].values()))
        it, Dl, Ll = luau_logika()
        Dl.get("przypadki").get("losuj").d[1.0].set("wynik", "jelonek_gaju")
        ok, _, bledy = it.wywolaj(Ll.get("sprawdzPrzypadki"), [Dl])
        self.assertFalse(ok)
        self.assertEqual(LM.z_luau(bledy), ["losuj #1"])

    def test_3e_losowanie_luau_jak_python(self):
        los = random.Random(3)
        for i, jp in enumerate(D["jajka"]):
            j = self.Dl.get("jajka").get(float(i + 1))
            for _ in range(2000):
                r = los.random()
                self.assertEqual(self.wolaj("losuj", self.Dl, j, r)[0], LP.losuj(D, jp, r), r)
            for n in range(15):
                for tryb in (None, "stala", "rosnaca"):
                    self.assertEqual(self.wolaj("cena", self.Dl, j, n, tryb)[0], LP.cena(D, jp, n, tryb), (n, tryb))
            for tryb in (None, "stala", "rosnaca"):
                self.assertEqual(self.wolaj("opisCeny", self.Dl, j, tryb)[0], LP.opis_ceny(D, jp, tryb), tryb)
            for _ in range(200):
                w = {x["id"]: los.choice([0, 1, 3, 8]) for x in D["jajka"] if los.random() < 0.7}
                for tryb in ("osobny", "wspolny"):
                    self.assertEqual(self.wolaj("kupione", self.Dl, j, w, tryb)[0], LP.kupione(D, jp, w, tryb), (w, tryb))

    def test_3o_litosc_luau_jak_python(self):
        """D-309: szanse po litości, losowanie z licznikiem, licznik po otwarciu i czyszczenie zapisu — Luau = Python."""
        los = random.Random(2012)
        for i, jp in enumerate(D["jajka"]):
            j = self.Dl.get("jajka").get(float(i + 1))
            od = LP.litosc(D, jp)["od"]
            for _ in range(600):
                n = los.choice([0, los.randint(0, od - 1), od - 1, od, los.randint(od, od + 60), 10 ** 6, -2, 3.5])
                r = los.random()
                self.assertEqual(self.wolaj("losuj", self.Dl, j, r, n)[0], LP.losuj(D, jp, r, n), (r, n))
                pet = LP.losuj(D, jp, r, n)
                self.assertEqual(self.wolaj("licznikPo", self.Dl, j, n, pet)[0], LP.licznik_po(D, jp, n, pet), (n, pet))
            for n in list(range(od - 2, od + 55)) + [None, "x"]:
                wl = self.wolaj("szanseZLitoscia", self.Dl, j, n)[0]
                wp = LP.szanse_z_litoscia(D, jp, n)
                self.assertEqual(len(wl), len(wp))
                for a, b in zip(wl, wp):
                    self.assertEqual(a["pet"], b["pet"])
                    self.assertAlmostEqual(a["szansa"], b["szansa"], places=12, msg=(jp["id"], n))
        ids = [j["id"] for j in D["jajka"]] + ["jajko_smoka", "x"]
        for _ in range(300):
            v = {k: los.choice([0, 1, 7, 80, 2.5, -1, "3", 10 ** 8]) for k in ids if los.random() < 0.6}
            self.assertEqual(self.wolaj("czystaLitosc", self.Dl, v)[0] or {}, LP.czysta_litosc(D, v), v)

    def test_3p_wezly_jajek_i_druzyny_luau_jak_python(self):
        """22.12.2026 (Karol): LUCKY EGGS, LUCKY NEST, TWIN YOLK, PET BOND, MERGE DEAL i zapis drużyny — Luau = Python;
        szanse zawsze sumują się do 1 i nigdy nie są gorsze dla rzadszych petów niż bez drzewka."""
        los = random.Random(2212)
        sz = (None, 0, 10, 25, 50, 75, 100, 400, -5, "50")
        for i, jp in enumerate(D["jajka"]):
            j = self.Dl.get("jajka").get(float(i + 1))
            od = LP.litosc(D, jp)["od"]
            for _ in range(250):
                n = los.choice([None, 0, los.randint(0, od - 1), od, od + 20, 10 ** 6])
                s, pewne, r = los.choice(sz), los.choice([None, True, False]), los.random()
                wl = self.wolaj("szanseJajka", self.Dl, j, n, s, pewne)[0]
                wp = LP.szanse_jajka(D, jp, n, s, pewne)
                self.assertEqual([a["pet"] for a in wl], [b["pet"] for b in wp])
                for a, b in zip(wl, wp):
                    self.assertAlmostEqual(a["szansa"], b["szansa"], places=12, msg=(jp["id"], n, s, pewne))
                self.assertAlmostEqual(sum(b["szansa"] for b in wp), 1.0, places=9)
                for b, baza in zip(wp, jp["szanse"]):
                    self.assertGreaterEqual(b["szansa"], -1e-12)
                    if LP.lepszy(D, b["pet"]) and n in (None, 0):
                        self.assertGreaterEqual(b["szansa"], baza["szansa"] - 1e-12)
                    elif pewne is True and not LP.lepszy(D, b["pet"]):
                        self.assertEqual(b["szansa"], 0)
                pid = self.wolaj("losuj", self.Dl, j, r, n, s, pewne)[0]
                self.assertEqual(pid, LP.losuj(D, jp, r, n, s, pewne), (r, n, s, pewne))
                if pewne is True:
                    self.assertTrue(LP.lepszy(D, pid))
        for g in (None, 0, 1, 3, 4, 5, 6, 7, 40, -1, 2.5, "3"):
            self.assertEqual(self.wolaj("czysteGniazdo", self.Dl, g)[0], LP.czyste_gniazdo(D, g))
            for poz in (None, 0, 1, 2, 3, 9, 1.5, "1"):
                self.assertEqual(self.wolaj("jajkoPewne", self.Dl, g, poz)[0], LP.jajko_pewne(D, g, poz), (g, poz))
                self.assertEqual(self.wolaj("gniazdoPo", self.Dl, g, poz)[0], LP.gniazdo_po(D, g, poz), (g, poz))
        # pewne jest dokładnie co N-te jajko
        for poz, co in enumerate(D["drzewko"]["gniazdo_co"], 1):
            g, pewne = 0, []
            for nr in range(1, 4 * co + 1):
                if LP.jajko_pewne(D, g, poz):
                    pewne.append(nr)
                g = LP.gniazdo_po(D, g, poz)
            self.assertEqual(pewne, [co, 2 * co, 3 * co, 4 * co])
        for _ in range(200):
            r, q = los.choice([los.random(), 0, None]), los.choice([None, 0, 4, 20, 100, -3, "20"])
            self.assertEqual(self.wolaj("blizniak", self.Dl, r, q)[0], LP.blizniak(D, r, q), (r, q))
        ids = [p["id"] for p in U["pety"]] + ["obcy", 7]
        for _ in range(100):
            v = [los.choice(ids) for _ in range(los.randint(0, 5))]
            wl = self.wolaj("czystaDruzyna", self.Dl, v)[0]
            self.assertEqual(wl if wl != {} else [], LP.czysta_druzyna(D, v), v)
            pid, q = los.choice(ids[:-2]), los.choice([None, 0, 5, 40, 1000, -10])
            wl, wp = self.wolaj("modPeta", self.Dl, pid, q)[0], LP.mod_peta(D, pid, q)
            for k in ("procent", "lup"):
                self.assertEqual(sorted((wl.get(k) or {})), sorted((wp.get(k) or {})))
                for a in wp.get(k) or {}:
                    self.assertAlmostEqual(wl[k][a], wp[k][a], places=12)
            self.assertEqual((wl.get("pasywki"), wl.get("zaklecie")), (wp.get("pasywki"), wp.get("zaklecie")))
            q = los.choice([None, 0, 8, 16, 40, 99, "8"])
            self.assertEqual(self.wolaj("polaczenie", self.Dl, {pid: 3}, {}, pid, q)[0],
                             LP.polaczenie(D, {pid: 3}, {}, pid, q), (pid, q))

    def test_3q_liczby_drzewka_te_same(self):
        """Liczby węzłów PETS w grze (src/shared/SkillTreeData.luau) i w danych petów są te same, a limity danych
        mieszczą pełne poziomy węzłów."""
        t = czytaj(REPO, "src", "shared", "SkillTreeData.luau")
        m = re.search(r"SkillTreeData\.EGG_NEST = \{([^}]*)\}", t)
        self.assertEqual([int(x) for x in m.group(1).split(",")], D["drzewko"]["gniazdo_co"])
        DR = D["drzewko"]
        for stat, maks in (("EggLuck", DR["szczescie_maks"]), ("EggTwin", DR["blizniak_maks"]), ("PetBond", DR["wiez_maks"]),
                           ("MergeDeal", DR["rabat_laczenia_maks"]), ("EggDiscount", DR["rabat_maks"]),
                           ("FishIncome", DR["premia_maks"])):
            self.assertIn('"ST_%s"' % stat, json.dumps(DR), stat)
            wezly = [w for w in re.findall(r"\{[^{}]*\}", t) if 'stat = "%s"' % stat in w]
            self.assertTrue(wezly, stat)
            suma = 0
            for w in wezly:
                na, poz = re.search(r"\bper = ([0-9.]+)", w), re.search(r"\bmax = ([0-9]+)", w)
                suma += float(na.group(1)) * int(poz.group(1))
            self.assertLessEqual(suma, maks, stat)

    def test_3f_zagroda_jak_python(self):
        los = random.Random(9)
        ids = [p["id"] for p in U["pety"]] + ["obcy"]
        for _ in range(200):
            kopie = {i: los.choice([0, 1, 2, 7]) for i in ids if los.random() < 0.6}
            akt = los.choice([None] + ids)
            wl = self.wolaj("wierszeZagrody", self.Dl, kopie, akt)[0]
            wp = LP.wiersze_zagrody(D, kopie, akt)
            self.assertEqual(wl if wl != {} else [], wp, (kopie, akt))


# ============================================================================================== 4. ekonomia
class TestEkonomii(unittest.TestCase):
    def test_4a_petla_jak_symulacja_lasu_i_pierwsze_jajko(self):
        import ekonomia_jajek as EJ
        import symulacja_lasu as SL
        DS = _modul_stanu("dane_stanu_test_petow", "dane.py")
        _, Ds = DS.dane_z_przypadkami()
        P = SL.przegrody()
        x0, przelot = SL.przybycie_i_przelot()

        class A:
            tempo = 1.0
        for k in Ds["klasy"]:
            a, b = random.Random("z-" + k), random.Random("z-" + k)
            for _ in range(3):
                os_czasu, wygrana = EJ.gracz(Ds, P, k, a, x0, przelot, po_strazniku=False, limit_min=SL.LIMIT_MIN)
                wzor = SL.jeden_gracz(Ds, P, k, b, A, x0, przelot)
                self.assertAlmostEqual(wygrana, wzor["czas"], places=6)
                self.assertEqual(len(os_czasu), wzor["walki"])
        pary = EJ.wszyscy_gracze(15, 2, z_wygrana=True)
        gracze = [o for o, _w in pary]
        c = U["jajka"][0]["cena"]
        stala = {"tryb": "stala", "cena": c["stala"]}
        T = EJ.tabela(gracze, [("s", stala),
                               ("p", {"tryb": "rosnaca", "start": c["start"], "krok": c["krok"], "maks": c["maks"]}),
                               ("k", {"tryb": "stala", "cena": c["kalkulator"]})])
        med = [m for m, _lo, _hi, _n in T["s"]]
        self.assertTrue(5.0 <= med[0] <= 10.0, "pierwsze jajko (cena stała): %.1f min (cel 5–10)" % med[0])
        rosn = [m for m, _lo, _hi, _n in T["p"]]
        self.assertGreater(rosn[2] - rosn[1], rosn[1] - rosn[0] - 1.0, "przełącznik „rosnaca”: kolejne nie częściej")
        self.assertGreater(T["k"][0][0], 10.0, "cena kalkulatora daje pierwsze jajko później niż 10 min")
        # do wygranej ze Strażnikiem Gaju gracz kupi kilka jajek po stałej cenie (premie petów poza symulacją)
        ile = sorted(EJ.jajek_do(o, stala, t) for o, t in pary if t is not None)
        # 10.12.2026 (balans v5): las trwa ok. godziny zamiast pół, więc gracz wydający całe Złoto na jajka kupiłby
        # ich ok. 30 (było: do 20); w grze większość Złota lasu idzie na kuźnię
        self.assertTrue(4 <= ile[len(ile) // 2] <= 45, ile)

    def test_4c_skille_w_walce(self):
        # D-101: liczby z silnika (skille_petow.py) — pospolite i zwykłe prawie nic nie zmieniają, legendarne wyraźnie
        # pomagają, ale bez peta strażnicy dalej są do pokonania (żaden pet nie jest obowiązkowy)
        import skille_petow as SK
        T, Ds = SK.czesc1(D, 120)
        baza = T["bez peta"]

        def zysk(nazwa, potwor):
            return sum(T[nazwa][(potwor, k, L)] - baza[(potwor, k, L)] for k in Ds["klasy"]
                       for L in (dict((x[0], x[1]) for x in SK.STRAZNICY)[potwor] - 1,
                                 dict((x[0], x[1]) for x in SK.STRAZNICY)[potwor])) / 6.0
        for p in D["pety"]:
            z = zysk(p["nazwa"], "straznik_lasu")
            if p["rzadkosc"] in ("pospolity", "zwykly"):
                self.assertLess(z, 4.0, (p["id"], z))
            if p["rzadkosc"] == "legendarny":
                self.assertGreater(z, 5.0, (p["id"], z))
        for k in Ds["klasy"]:
            self.assertGreater(baza[("straznik_lasu", k, 10)], 20.0, k)

    def test_4b_pierwsze_jajko_bagna(self):
        import ekonomia_jajek as EJ
        gracze, poziomy = EJ.wszyscy_gracze_bagna(12, 2)
        self.assertGreater(len(gracze), 30)
        self.assertTrue(9 <= sorted(poziomy)[len(poziomy) // 2] <= 13, "wejście do Bagna ok. 10.–12. poziomu")
        c = next(j for j in U["jajka"] if j["kraina"] == "bagno")["cena"]
        T = EJ.tabela(gracze, [("s", {"tryb": "stala", "cena": c["stala"]}),
                               ("p", {"tryb": "rosnaca", "start": c["start"], "krok": c["krok"], "maks": c["maks"]})])
        med = [m for m, _lo, _hi, _n in T["s"]]
        self.assertTrue(5.0 <= med[0] <= 10.0, "pierwsze jajko Bagna (cena stała): %.1f min Bagna (cel 5–10)" % med[0])
        rosn = [m for m, _lo, _hi, _n in T["p"]]
        self.assertGreater(rosn[2] - rosn[1], rosn[1] - rosn[0] - 1.5, "przełącznik „rosnaca”: kolejne nie częściej")


# ============================================================================================== 5. serwery offline
class _Wywolanie:
    """BindableFunction:Invoke w atrapie — woła OnInvoke drugiej strony (pierwszy wynik)."""

    def __init__(self, sw, inst):
        self.sw, self.inst = sw, inst

    def __call__(self, _s, *argi):
        fn = self.inst.t.get("OnInvoke")
        if fn is None:
            return None
        w = self.sw.wolaj(fn, *argi)
        return w[0] if w else None


# 3.12.2026: drabina miejsc zagrody sprzed rozmowy z przewodnikiem (2 → 4 → 6 → 8) — tylko do prób mechanizmu ulepszania
# i pełnej zagrody; w grze zagroda ma jeden poziom (5 miejsc, ustawienia.json → zagroda.poziomy)
OFF_ZWLOKA = 5   # D-286: SerwerPetow liczy dochód poza grą OFFLINE_ZWLOKA_S (4 s) po wczytaniu profilu
DRABINA_ZAGRODY = [{"miejsc": 2, "cena": 0}, {"miejsc": 4, "cena": 1000}, {"miejsc": 6, "cena": 3000},
                   {"miejsc": 8, "cena": 7500}]


@unittest.skipIf(LM is None, "brak tools/walka/luau_mini.py — Luau nie wykonany")
class TestSerweraOffline(unittest.TestCase):
    """Prawdziwy SerwerPetow i prawdziwy SerwerStanu w jednym interpreterze z atrapą Roblox."""

    def uruchom(self, stan_gracza=True, zloto=0, tryb=None, cena=None, poziomy=None):
        import atrapa_roblox as AR
        dane = DANE_LUAU
        if poziomy:  # 3.12.2026: zagroda ma jeden poziom (5 miejsc) — próby ulepszania i pełnej zagrody na drabinie
            stary = "poziomy = { %s }," % ", ".join("{ miejsc = %d, cena = %d }" % (p["miejsc"], p["cena"])
                                                     for p in D["zagroda"]["poziomy"])
            self.assertEqual(dane.count(stary), 1)
            dane = dane.replace(stary, "poziomy = { %s }," % ", ".join(
                "{ miejsc = %d, cena = %d }" % (p["miejsc"], p["cena"]) for p in poziomy))
        if tryb:   # przełącznik licznika ceny w danych (jak zmiana ustawienia.json → dane_petow.py)
            stary = 'licznik_ceny = { tryb = "%s" }' % D["licznik_ceny"]["tryb"]
            self.assertEqual(dane.count(stary), 1)
            dane = dane.replace(stary, 'licznik_ceny = { tryb = "%s" }' % tryb)
        if cena:   # przełącznik trybu ceny wszystkich jajek (przypadki wzorcowe podają tryb wprost — zgodność zostaje)
            stary = 'cena = { tryb = "stala",'
            self.assertEqual(dane.count(stary), len(D["jajka"]))
            dane = dane.replace(stary, 'cena = { tryb = "%s",' % cena)
        ZBS = _modul_stanu("zbuduj_stanu_test_petow", "zbuduj.py")
        sw = AR.Swiat()
        g = sw.it.globalne.z
        g["task"].set("wait", lambda *a: None)
        if g["table"].get("clone") is None:
            # 20.12.2026: SerwerPetow używa table.clone (D-306, VIP: dane zagrody z +1 miejscem), luau_mini go nie zna —
            # płytka kopia jak w Luau (bez tego żaden test prawdziwego serwera nie startował)
            def klon(t):
                k = LM.Tabela()
                k.d = dict(t.d)
                return k
            g["table"].set("clone", klon)
        rnd = random.Random(5)
        losy = LM.Tabela()

        def nowy(*_):
            t = LM.Tabela()
            t.set("NextNumber", lambda _s: rnd.random())
            return t
        losy.set("new", nowy)
        g["Random"] = losy
        self.usuniete = AR.Zdarzenie(sw)
        sw.workspace.t.set("ChildRemoved", self.usuniete.t)
        self.inne = {}
        if stan_gracza:
            k, inne = AR.kontener_stanu(sw, {"DaneStanu": czytaj(STAN, "zrodla", "DaneStanu.luau"),
                                             "LogikaStanu": czytaj(STAN, "zrodla", "LogikaStanu.luau")}, ZBS.INNE)
            for o in inne.values():
                if o.klasa == "BindableFunction":
                    o.t.set("Invoke", _Wywolanie(sw, o))
            shared = AR.Inst(sw, "Shared", "Folder", sw.replicated)
            sw.modul(shared, "ClassData", wartosc=LM.do_luau({"Classes": []}))
            self.inne = inne
            self.kstan = k
            self.gracz = sw.gracz("Gracz1", {"Level": 1, "XP": 0, "Gold": zloto, "Gems": 0})
            sw.it.wykonaj(czytaj(STAN, "zrodla", "SerwerStanu.server.luau"), "SerwerStanu.server.luau")
        else:
            self.gracz = sw.gracz("Gracz1", {"Gold": zloto})
        kp = AR.Inst(sw, "PetyProba", "Folder", sw.workspace)
        kp.ustaw("Wygenerowane", True)
        f = {n: AR.Inst(sw, n, "Folder", kp) for n in ("Moduly", "Zdalne", "Sygnaly", "Zagroda")}
        sw.modul(f["Moduly"], "DanePetow", dane)
        sw.modul(f["Moduly"], "LogikaPetow", LOGIKA)
        ev = AR.Inst(sw, "ZdarzeniaPetow", "RemoteEvent", f["Zdalne"])
        ev.na_serwer = AR.Zdarzenie(sw)
        ev.t.set("OnServerEvent", ev.na_serwer.t)
        ev.t.set("FireClient", lambda _s, gracz, *a: sw.do_klienta.append((gracz, [AR.py(x) for x in a])))
        self.ster = AR.Inst(sw, "SterowanieSerwera", "BindableFunction", f["Sygnaly"])
        self.rf = AR.Inst(sw, "SprzedajPety", "RemoteFunction", f["Zdalne"])   # 26.11.2026: sprzedaż petów
        self.prompty = {}
        for folder, nazwa in [("Zagroda", "E wybor")]:
            cz = AR.Inst(sw, nazwa, "BasePart", f[folder])
            pp = AR.Inst(sw, "Podpowiedz", "ProximityPrompt", cz)
            pp.t.set("Enabled", False)
            wyzw = AR.Zdarzenie(sw)
            pp.t.set("Triggered", wyzw.t)
            self.prompty[nazwa] = (pp, wyzw)
        skrypt = LM.Tabela()
        skrypt.set("Parent", kp.t)
        g["script"] = skrypt
        sw.it.wykonaj(SERWER, "SerwerPetow.server.luau")
        self.sw, self.kp, self.ev = sw, kp, ev
        return sw

    def atr(self, n):
        v = self.gracz.atrybuty.get(n)
        return int(v) if isinstance(v, float) and v == int(v) else v

    def od_serwera(self, polecenie):
        return [a for gr, a in self.sw.do_klienta if a and a[0] == polecenie]

    def e_jajka(self, nr=0):
        """Zakup tak, jak kupuje gracz od 26.11.2026: E przy jajku ze scenką Pawła → jego serwer (src/server/
        JajkoKorowe.server.luau, sam sprawdza zasięg) woła haczyk SterowanieSerwera("kup", gracz, id, { bezPokazu })."""
        return self.hak("kup", self.gracz.t, D["jajka"][nr]["id"], {"bezPokazu": True})

    def sprzedaj(self, lista):
        """Okno Pets → Zdalne/SprzedajPety (RemoteFunction) z listą petów."""
        w = self.sw.wolaj(self.rf.t.get("OnServerInvoke"), self.gracz.t, LM.do_luau(lista))
        return LM.z_luau(w[0]) if w else None

    def hak(self, *argi):
        w = self.sw.wolaj(self.ster.t.get("OnInvoke"), *[a if isinstance(a, LM.Tabela) else LM.do_luau(a) for a in argi])
        return LM.z_luau(w[0]) if w else None

    def postaw(self, x, z):
        import atrapa_roblox as AR
        postac = AR.Inst(self.sw, "Postac", "Model")
        hrp = AR.Inst(self.sw, "HumanoidRootPart", "BasePart", postac)
        hrp.t.set("Position", LM.do_luau({"X": x, "Y": 3, "Z": z}))
        self.gracz.t.set("Character", postac.t)

    def test_5a_start(self):
        self.uruchom()
        n = sum(len(v) for v in D["przypadki"].values())
        self.assertEqual(self.kp.atrybuty["SerwerPetowGotowy"], True)
        self.assertEqual(self.kp.atrybuty["ZgodnoscLogikiPetow"], "OK %d/%d" % (n, n))
        for j in D["jajka"]:
            self.assertEqual(self.atr(j["atrybuty"]["cena"]), j["cena"]["stala"], j["id"])
            self.assertEqual(self.atr(j["atrybuty"]["kupione"]), 0, j["id"])
        # zapasowe E otwiera okno „YOUR PETS”: bez MiasteczkoBazarGra włączone tylko, gdy okno nie jest schowane (29.11.2026)
        self.assertEqual(bool(self.prompty["E wybor"][0].t.get("Enabled")), D["zagroda"].get("pokaz_okno") is not False,
                         "bez MiasteczkoBazarGra — zapasowe E zależy od pokaz_okno")
        self.assertEqual(self.sw.ostrzezenia, [])

    def test_5p_zapis_postepu_czeka_na_wczytanie_profilu(self):
        # D-110 (19.11.2026): gracz wchodzi, StanGracza jeszcze wczytuje profil (StanGraczaWczytany = false — Pety
        # i Modyfikatory odmawiają); pety nie ustawiają skilla od razu, tylko gdy atrybut zmieni się na true
        self.uruchom()
        n0 = self.kp.atrybuty.get("LicznikModyfikatorow", 0)
        g2 = self.sw.gracz("Gracz2", {"Level": 1, "XP": 0, "Gold": 0, "Gems": 0, "StanGraczaWczytany": False})
        self.sw.dolaczyl.odpal(g2.t)
        self.assertEqual(self.kp.atrybuty.get("LicznikModyfikatorow", 0), n0, "w trakcie wczytywania nic nie wysłane")
        self.assertEqual(g2.atrybuty.get(D["jajka"][0]["atrybuty"]["cena"]), D["jajka"][0]["cena"]["stala"])
        g2.ustaw("StanGraczaWczytany", True)
        self.assertEqual(self.kp.atrybuty.get("LicznikModyfikatorow", 0), n0 + 1)
        self.assertEqual(self.kp.atrybuty.get("OstatniModyfikator"), "Gracz2:brak")
        self.assertEqual([o for o in self.sw.ostrzezenia if "Gracz2" in o or "Modyfikatory" in o], [])

    def test_5b_bez_zlota_odmowa_z_kwota(self):
        self.uruchom(zloto=120)
        self.e_jajka()
        odm = self.od_serwera("odmowa")
        self.assertEqual(odm, [["odmowa", "You need 180 fish more (you have 120, the egg costs 300)", "za_malo"]])
        self.assertEqual((self.atr("Gold"), self.atr("PetyLiczba"), self.atr("PetAktywny")), (120, 0, None))
        self.assertEqual(self.od_serwera("wyklucie"), [])
        # od razu można spróbować znowu (blokada zdjęta po odmowie)
        self.e_jajka()
        self.assertEqual(len(self.od_serwera("odmowa")), 2)

    def test_5s_litosc_na_prawdziwym_serwerze(self):
        """D-309: ukryty licznik litości w prawdziwym SerwerPetow + SerwerStanu — osobny dla każdego jajka, legendarny
        zeruje, odmowa (brak Rybek) nic nie zmienia, licznik w pakiecie zapisu (stary zapis bez pola = 0, inne pola
        pakietu zostają), wysoki licznik daje legendarnego przy losie, który bez litości daje pospolitego."""
        las, bagno = D["jajka"][0], D["jajka"][1]
        self.uruchom(zloto=las["cena"]["stala"] * 3 + bagno["cena"]["stala"] * 2 + 100)   # 3 leśne, 2 Bagna, reszta 100

        def pakiet():
            w = self.sw.wolaj(self.inne["DanePakietu"].t.get("OnInvoke"), "czytaj", self.gracz.t,
                              D["zagroda"]["pakiet_danych"])
            return LM.z_luau(w[0]) if w and w[0] is not None else None

        def kup(jajko, r):
            w = self.hak("kup", self.gracz.t, jajko["id"], r)
            self.hak("zwolnij", self.gracz.t)
            return w

        # stary zapis: pakiet z wyborem zagrody i gwiazdkami, bez pola litosc → licznik 0, pola zostają
        self.sw.wolaj(self.inne["DanePakietu"].t.get("OnInvoke"), "zapisz", self.gracz.t, D["zagroda"]["pakiet_danych"],
                      LM.do_luau({"zagroda": ["zoledziak"], "gwiazdki": {"zoledziak": 1}}))
        self.gracz.ustaw("StanGraczaWczytany", False)
        self.gracz.ustaw("StanGraczaWczytany", True)
        self.assertEqual(self.hak("litosc", self.gracz.t), {})
        self.assertEqual(kup(las, 0.1)["pet"], "zoledziak")
        self.assertEqual(kup(bagno, 0.1)["pet"], "palkus")
        self.assertEqual(kup(las, 0.6)["pet"], "mchowy_slimak")
        self.assertEqual(self.hak("litosc", self.gracz.t), {las["id"]: 2, bagno["id"]: 1})
        p = pakiet()
        self.assertEqual(p["litosc"], {las["id"]: 2, bagno["id"]: 1})
        self.assertEqual((p.get("zagroda"), p.get("gwiazdki")), (["zoledziak"], {"zoledziak": 1}), "inne pola pakietu zostały")
        # legendarny z lasu zeruje tylko licznik lasu
        self.assertEqual(kup(las, 0.999999)["pet"], "jelonek_gaju")
        self.assertEqual(self.hak("litosc", self.gracz.t), {bagno["id"]: 1})
        # po ponownym wczytaniu profilu licznik z pakietu
        self.gracz.ustaw("StanGraczaWczytany", False)
        self.gracz.ustaw("StanGraczaWczytany", True)
        self.assertEqual(self.hak("litosc", self.gracz.t), {bagno["id"]: 1})
        # litość działa: od + 30 otwarć bagna bez legendarnego — r = 0,4 daje legendarnego (bez litości: pospolity)
        dl = LP.litosc(D, bagno)["od"] + 30
        self.assertEqual(LP.losuj(D, bagno, 0.4), "palkus")
        self.assertEqual(LP.losuj(D, bagno, 0.4, dl), "perlowa_wydra")
        self.assertEqual(self.hak("litosc", self.gracz.t, {bagno["id"]: dl}), {bagno["id"]: dl})
        self.assertEqual(pakiet()["litosc"], {bagno["id"]: dl})
        self.assertEqual(kup(bagno, 0.4)["pet"], "perlowa_wydra")
        self.assertEqual(self.hak("litosc", self.gracz.t), {})
        self.assertNotIn("litosc", pakiet() or {})
        # odmowa (brak Rybek) nie rusza licznika
        self.hak("litosc", self.gracz.t, {las["id"]: 80})
        zl = self.atr("Gold")
        self.assertLess(zl, las["cena"]["stala"])
        w = kup(las, 0.1)
        self.assertEqual((w["ok"], w["powod"]), (False, "za_malo"))
        self.assertEqual(self.hak("litosc", self.gracz.t), {las["id"]: 80})
        # stan dla okien (haczyk "stan") nie zdradza licznika
        self.assertNotIn("litosc", self.hak("stan", self.gracz.t))
        self.assertEqual([x for x in self.sw.ostrzezenia if "zgodno" not in x], [])

    def test_5t_wezly_jajek_i_druzyny_na_prawdziwym_serwerze(self):
        """22.12.2026 (Karol): LUCKY EGGS, LUCKY NEST, TWIN YOLK, PET BOND, MERGE DEAL i zapis drużyny w prawdziwym
        SerwerPetow + SerwerStanu: szanse na karcie = szanse losowania, co 8. jajko pewne, licznik i drużyna w pakiecie
        zapisu, bliźniak za darmo i bez licznika ceny, mocniejsza premia od razu, tańsze łączenie."""
        DR, las = D["drzewko"], D["jajka"][0]
        c = las["cena"]["stala"]
        self.uruchom(zloto=c * 60)

        def pakiet():
            w = self.sw.wolaj(self.inne["DanePakietu"].t.get("OnInvoke"), "czytaj", self.gracz.t,
                              D["zagroda"]["pakiet_danych"])
            return (LM.z_luau(w[0]) if w and w[0] is not None else None) or {}

        def kup(r, **opcje):
            w = self.hak("kup", self.gracz.t, las["id"], dict(opcje, r=r, bezPokazu=True))
            self.hak("zwolnij", self.gracz.t)
            return w

        def karta():
            return self.hak("szanse", self.gracz.t, las["id"])

        # bez drzewka: szanse bazowe, bez gniazda, licznik gniazda stoi, bliźniaka nie ma
        k = karta()
        self.assertEqual([s["szansa"] for s in k["szanse"]], [s["szansa"] for s in las["szanse"]])
        self.assertEqual((k["szczescie"], k.get("gniazdo"), k["blizniak"]), (0, None, 0))
        self.assertIsNone(kup(0.1, blizniak=True).get("blizniak"))
        self.assertNotIn("gniazdo", pakiet())
        self.assertIsNone(self.hak("szanse", self.gracz.t, "jajko_smoka"))
        # LUCKY EGGS: los, który bez szczęścia daje pospolitego, ze szczęściem 100% daje lepszego; karta mówi to samo
        self.gracz.ustaw(DR["atrybut_szczescia"], 100)
        k = karta()
        for a, b in zip(k["szanse"], LP.szanse_jajka(D, las, None, 100)):
            self.assertAlmostEqual(a["szansa"], b["szansa"])
        self.assertEqual((LP.losuj(D, las, 0.45), kup(0.45)["pet"]), ("zoledziak", LP.losuj(D, las, 0.45, 0, 100)))
        self.assertNotEqual(LP.losuj(D, las, 0.45, 0, 100), "zoledziak")
        self.gracz.ustaw(DR["atrybut_szczescia"], None)
        # LUCKY NEST 1: siedem zwykłych jajek i ósme pewne (r = 0 daje Rare zamiast Common); licznik w zapisie
        self.gracz.ustaw(DR["atrybut_gniazda"], 1)
        co = DR["gniazdo_co"][0]
        for nr in range(1, co):
            self.assertEqual(karta()["gniazdo"], {"za": co - nr + 1, "co": co})
            self.assertEqual(kup(0.0)["pet"], "zoledziak", nr)
            self.assertEqual(pakiet()["gniazdo"], nr)
        k = karta()
        self.assertEqual(k["gniazdo"], {"za": 1, "co": co})
        self.assertEqual([s["szansa"] for s in k["szanse"]][:2], [0, 0])
        # po ponownym wczytaniu profilu licznik wraca z pakietu
        self.gracz.ustaw("StanGraczaWczytany", False)
        self.gracz.ustaw("StanGraczaWczytany", True)
        self.assertEqual(karta()["gniazdo"]["za"], 1)
        self.assertEqual(kup(0.0)["pet"], "lisciolis")
        self.assertNotIn("gniazdo", pakiet())
        self.assertEqual(karta()["gniazdo"]["za"], co)
        self.gracz.ustaw(DR["atrybut_gniazda"], None)
        # TWIN YOLK 50% (limit danych): z czterdziestu jajek trochę bliźniaków; za darmo, licznik ceny tylko za kupione
        self.gracz.ustaw(DR["atrybut_blizniaka"], DR["blizniak_maks"])
        zl, kupione0, pety0 = self.atr("Gold"), self.atr(las["atrybuty"]["kupione"]), self.atr("PetyLiczba")
        self.assertIsNone(kup(0.1).get("blizniak"), "bez zgody scenki (brak miejsca) nie ma bliźniaka")
        blizniakow = 0
        for _ in range(39):
            w = kup(0.1, blizniak=True)
            self.assertTrue(w["ok"], w)
            if w.get("blizniak"):
                blizniakow += 1
                self.assertGreaterEqual(w["blizniak"]["kopie"], 1)
        self.assertTrue(10 <= blizniakow <= 30, blizniakow)
        self.assertEqual(zl - self.atr("Gold"), 40 * c)
        self.assertEqual(self.atr(las["atrybuty"]["kupione"]) - kupione0, 40)
        kopie = self.hak("stan", self.gracz.t)["pety"]["kopie"]
        self.assertEqual(sum(kopie.values()), 1 + 1 + co + 40 + blizniakow)
        self.assertEqual(self.kp.atrybuty["LicznikBlizniakow"], blizniakow)
        self.assertGreaterEqual(self.atr("PetyLiczba"), pety0)
        # PET BOND: premia założonego peta mocniejsza od razu po zakupie węzła
        # (bez premii początkującego: +300% Zręczności samo sięga limitu sumy, więc premii peta nie byłoby widać)
        self.kstan.ustaw("SzczesciePoczatkujacego", False)
        self.assertTrue(self.hak("wybierz", self.gracz.t, "lisciolis", True)["ok"])

        def premia():
            return self.hak("stan", self.gracz.t)["modyfikatory"]["procent"]["Dexterity"]
        baza = premia()
        self.gracz.ustaw(DR["atrybut_wiezi"], 40)
        self.assertAlmostEqual(premia() - baza, LP.pet(D, "lisciolis")["skill"]["mod"]["procent"]["Dexterity"] * 0.4)
        # MERGE DEAL: cena łączenia po rabacie
        self.gracz.ustaw("Gold", 100000)
        self.gracz.ustaw(DR["atrybut_laczenia"], 40)
        cena = LP.cena_laczenia(D, "zoledziak", 1)
        self.assertTrue(self.hak("polacz", self.gracz.t, "zoledziak")["ok"])
        self.assertEqual(100000 - self.atr("Gold"), int(math.floor(cena * 0.6 + 0.5)))
        # drużyna z okna Pets: zapis, czyszczenie, powrót po wczytaniu profilu, inne pola pakietu zostają
        self.assertEqual(self.hak("druzyna", self.gracz.t), {"wczytany": True, "pety": {}})
        w = self.hak("druzyna", self.gracz.t, ["zoledziak", "obcy", "zoledziak", "mchowy_slimak", "swietlikowka"])
        self.assertEqual(w, {"wczytany": True, "pety": ["zoledziak", "mchowy_slimak"]})
        self.assertEqual((pakiet()["druzyna"], pakiet()["gwiazdki"]), (["zoledziak", "mchowy_slimak"], {"zoledziak": 1}))
        self.gracz.ustaw("StanGraczaWczytany", False)
        self.assertFalse(self.hak("druzyna", self.gracz.t)["wczytany"])
        self.gracz.ustaw("StanGraczaWczytany", True)
        self.assertEqual(self.hak("druzyna", self.gracz.t)["pety"], ["zoledziak", "mchowy_slimak"])
        self.assertEqual([x for x in self.sw.ostrzezenia if "zgodno" not in x], [])

    def test_5c0_cena_stala(self):
        # domyślnie (decyzja 17.11): każde jajko leśne za 300, cena nie rośnie z zakupami
        self.uruchom(zloto=700)
        c = U["jajka"][0]["cena"]["stala"]
        self.e_jajka()
        info = self.od_serwera("wyklucie")[-1][1]
        self.assertEqual((info["cena"], info["nastepna"]), (c, c))
        self.assertEqual(self.atr(D["jajka"][0]["atrybuty"]["cena"]), c)
        self.sw.krok(D["wyklucie"]["blokada_s"] + 0.1)
        self.e_jajka()
        self.assertEqual((self.atr("Gold"), self.atr(D["jajka"][0]["atrybuty"]["cena"])), (700 - 2 * c, c))
        self.sw.krok(D["wyklucie"]["blokada_s"] + 0.1)
        self.e_jajka()
        odm = self.od_serwera("odmowa")[-1]
        self.assertNotEqual(3 * c - 700, 1)
        self.assertEqual(odm[1:], ["You need %d fish more (you have %d, the egg costs %d)" % (3 * c - 700, 700 - 2 * c, c),
                                   "za_malo"])
        self.assertEqual((self.atr("PetyLiczba"), self.atr(D["jajka"][0]["atrybuty"]["kupione"])), (2, 2))
        self.assertEqual(self.sw.ostrzezenia, [])

    def test_5c1_zakup_ze_scenki_jajka(self):
        # 26.11.2026: jedyna droga zakupu — scenka jajka Pawła (haczyk z bezPokazu): wyklucie do klienta z bezPokazu,
        # jajko z id, blokada do „zwolnij”; haczyk bez opcji (próby) — bezPokazu = false
        self.uruchom(zloto=3000)
        las, bagno = D["jajka"][:2]
        w = self.e_jajka(1)
        self.assertTrue(w["ok"])
        info = self.od_serwera("wyklucie")[-1][1]
        self.assertEqual((info["jajko"], info["cena"], info["bezPokazu"]), (bagno["id"], bagno["cena"]["stala"], True))
        self.assertIn(info["pet"], bagno["pula"])
        self.assertEqual((self.atr(bagno["atrybuty"]["kupione"]), self.atr(las["atrybuty"]["kupione"])), (1, 0))
        self.assertEqual(self.e_jajka(0)["powod"], "trwa_wyklucie", "blokada między zakupami jednego gracza")
        self.assertTrue(self.hak("zwolnij", self.gracz.t))
        self.assertTrue(self.e_jajka(0)["ok"])
        self.hak("zwolnij", self.gracz.t)
        self.assertTrue(self.hak("kup", self.gracz.t, las["id"], 0.1)["ok"])
        self.assertFalse(self.od_serwera("wyklucie")[-1][1]["bezPokazu"])
        self.assertEqual(self.atr("Gold"), 3000 - bagno["cena"]["stala"] - 2 * las["cena"]["stala"])
        self.assertEqual(self.sw.ostrzezenia, [])

    def test_5q_sprzedaz_petow(self):
        # 26.11.2026: sprzedaż przez Zdalne/SprzedajPety — decyzja serwera, kopie i Rybki jednym wywołaniem StanGracza,
        # odpowiedź na każdą pozycję, limit czasu, pet za graczem i pety w zagrodzie chronione, zagroda bez sprzedanych
        self.uruchom(zloto=5000)
        for r in (0.1, 0.1, 0.1, 0.6, 0.995):       # Żołędziak ×3 (za graczem), Mchowy Ślimak, Jelonek Gaju
            self.assertTrue(self.hak("kup", self.gracz.t, "jajko_lesne", r)["ok"])
            self.hak("zwolnij", self.gracz.t)
        zl0 = self.atr("Gold")
        z = self.hak("zagroda", self.gracz.t)
        self.assertEqual(z["stan"]["stoja"], ["jelonek_gaju", "mchowy_slimak"])
        w = self.sprzedaj([{"pet": "zoledziak", "ile": 2}, "jelonek_gaju", "zoledziak", "smok", 5])
        self.assertEqual([(x["pet"], x["ok"], x["powod"]) for x in w["wyniki"]],
                         [("zoledziak", True, "ok"), ("jelonek_gaju", False, "w_zagrodzie"),
                          ("zoledziak", False, "aktywny"), ("smok", False, "nieznany"), ("", False, "zly_wpis")])
        self.assertEqual((w["ok"], w["sztuk"], w["suma"], w["zloto"]), (True, 2, 36, zl0 + 36))
        self.assertEqual((w["tekst"], w["tekst_pl"]), ("Sold 2 pets for 36 fish", "Sprzedano: 2 pety za 36 Rybek"))
        self.assertEqual(w["wyniki"][1]["tekst"], U["sprzedaz"]["teksty"]["w_zagrodzie"]["en"])
        self.assertEqual((self.atr("Gold"), self.atr("PetyLiczba"), self.atr("PetAktywny")), (zl0 + 36, 3, "zoledziak"))
        self.assertEqual(self.kp.atrybuty["LicznikSprzedazy"], 1)
        # za szybko: druga prośba w czasie odstep_s — odmowa bez zmian
        self.assertEqual(self.sprzedaj(["mchowy_slimak"])["powod"], "za_szybko")
        self.sw.krok(U["sprzedaz"]["odstep_s"] + 0.1)
        # Ślimak stoi w zagrodzie — po zdjęciu z zagrody (wybór ręczny) da się sprzedać, wybór bez niego
        self.assertTrue(self.hak("zagroda_zmien", self.gracz.t, "mchowy_slimak", False)["ok"])
        w = self.sprzedaj(["mchowy_slimak"])
        self.assertEqual((w["ok"], w["suma"]), (True, LP.cena_sprzedazy(D, "mchowy_slimak")))
        z = self.hak("zagroda", self.gracz.t)
        self.assertNotIn("mchowy_slimak", z["wybor"] or [])
        self.assertEqual(z["stan"]["stoja"], ["jelonek_gaju"])
        # złe listy (od klienta mogą przyjść śmieci) — odmowa całości
        self.sw.krok(U["sprzedaz"]["odstep_s"] + 0.1)
        self.assertEqual(self.sprzedaj([])["powod"], "zla_lista")
        self.sw.krok(U["sprzedaz"]["odstep_s"] + 0.1)
        self.assertEqual(self.sprzedaj("zoledziak")["powod"], "zla_lista")
        # haczyk (okno Pets przez serwer Pawła, próby): to samo, bezLimitu tylko w próbach
        st = self.hak("stan", self.gracz.t)
        self.assertEqual(sorted(st["zagroda"]["stoja"]), ["jelonek_gaju"])
        w = self.hak("sprzedaj", self.gracz.t, ["jelonek_gaju"], True)
        self.assertEqual((w["ok"], w["powod"]), (False, "w_zagrodzie"))
        self.assertEqual(self.atr("PetyLiczba"), 2)
        self.assertEqual(self.sw.ostrzezenia, [])

    def test_5c_kupno_e_podwojne_naraz_i_cena_rosnaca(self):
        self.uruchom(zloto=1200, cena="rosnaca")   # przełącznik „rosnaca” w danych
        c = U["jajka"][0]["cena"]
        self.e_jajka()
        self.e_jajka()  # drugi E w tej samej chwili (w trakcie wyklucia)
        wyk = self.od_serwera("wyklucie")
        self.assertEqual(len(wyk), 1)
        info = wyk[0][1]
        self.assertEqual((info["cena"], info["nastepna"], info["nowy"], info["kopie"], info["zloto"]),
                         (c["start"], c["start"] + c["krok"], True, 1, 1200 - c["start"]))
        self.assertEqual(self.od_serwera("odmowa")[0][2], "trwa_wyklucie")
        self.assertEqual((self.atr("Gold"), self.atr("PetyLiczba"), self.atr("PetAktywny")),
                         (1200 - c["start"], 1, info["pet"]))
        self.assertEqual(self.atr(D["jajka"][0]["atrybuty"]["cena"]), c["start"] + c["krok"])
        # po wykluciu: drugie jajko po nowej cenie, trzecie — za mało Złota
        self.sw.krok(D["wyklucie"]["blokada_s"] + 0.1)
        self.e_jajka()
        self.assertEqual(self.atr("Gold"), 1200 - 2 * c["start"] - c["krok"])
        self.sw.krok(D["wyklucie"]["blokada_s"] + 0.1)
        self.e_jajka()
        odm = self.od_serwera("odmowa")[-1]
        self.assertEqual(odm[2], "za_malo")
        self.assertIn("costs %d" % (c["start"] + 2 * c["krok"]), odm[1])
        self.assertEqual(self.atr("PetyLiczba"), 2)
        self.assertEqual(self.kp.atrybuty["LicznikZakupow"], 2)
        self.assertEqual(self.sw.ostrzezenia, [])

    def test_5d_nieznane_jajko_i_zloto_nigdy_ponizej_zera(self):
        self.uruchom(zloto=5000)
        self.assertEqual(self.hak("kup", self.gracz.t, "jajko_smoka")["powod"], "nieznane_jajko")
        self.assertEqual(self.hak("kup", self.gracz.t, 12345)["powod"], "nieznane_jajko")
        kupione = 0
        for _ in range(40):
            w = self.hak("kup", self.gracz.t, "jajko_lesne")
            self.hak("zwolnij", self.gracz.t)
            kupione += 1 if w["ok"] else 0
            self.assertGreaterEqual(self.atr("Gold"), 0)
        self.assertEqual(self.atr("PetyLiczba"), kupione)
        ceny = sum(LP.cena(D, D["jajka"][0], n) for n in range(kupione))
        self.assertEqual(self.atr("Gold"), 5000 - ceny)
        self.assertLess(5000 - ceny, LP.cena(D, D["jajka"][0], kupione), "kupował, dopóki starczało")

    def test_5e_wymuszony_los_wybor_odstawienie_czekaj(self):
        self.uruchom(zloto=5000)
        w = self.hak("kup", self.gracz.t, "jajko_lesne", 0.995)   # r = 0,995 → legendarny (ostatnie 2%)
        self.assertEqual((w["pet"], w["nowy"]), ("jelonek_gaju", True))
        self.hak("zwolnij", self.gracz.t)
        self.assertEqual(self.hak("kup", self.gracz.t, "jajko_lesne", 0.1)["pet"], "zoledziak")
        self.assertEqual(self.atr("PetAktywny"), "jelonek_gaju", "pierwszy pet idzie za graczem")
        # wybór: daleko od zagrody → odmowa; przy zagrodzie → zmiana; nieposiadany → odmowa
        e = D["polozenia"]["zagroda_e"]
        self.postaw(e[0] + 200, e[2])
        self.ev.na_serwer.odpal(self.gracz.t, "wybierz", "zoledziak")
        self.assertEqual(self.od_serwera("odmowa")[-1][2], "za_daleko")
        self.postaw(e[0] + 3, e[2] - 2)
        self.sw.krok(1)
        self.ev.na_serwer.odpal(self.gracz.t, "wybierz", "zoledziak")
        self.assertEqual(self.atr("PetAktywny"), "zoledziak")
        self.assertEqual(self.od_serwera("wybrany")[-1], ["wybrany", "zoledziak"])
        lista = self.od_serwera("lista")[-1][1]
        self.assertEqual([(x["pet"], x["kopie"], x["aktywny"]) for x in lista["wiersze"]],
                         [("zoledziak", 1, True), ("jelonek_gaju", 1, False)])
        self.sw.krok(1)
        self.ev.na_serwer.odpal(self.gracz.t, "wybierz", "lisciolis")
        self.assertEqual(self.od_serwera("odmowa")[-1][2], "nie_masz")
        self.sw.krok(1)
        self.ev.na_serwer.odpal(self.gracz.t, "wybierz", "x" * 300)
        self.assertEqual(self.atr("PetAktywny"), "zoledziak")
        self.sw.krok(1)
        self.ev.na_serwer.odpal(self.gracz.t, "odstaw")
        self.assertIsNone(self.atr("PetAktywny"))
        # „czekaj” (walka, przelot…) — atrybut dla innych klientów
        self.ev.na_serwer.odpal(self.gracz.t, "czekaj", True)
        self.assertTrue(self.atr(U["atrybuty_gracza"]["czeka"]))
        self.ev.na_serwer.odpal(self.gracz.t, "czekaj", "tak")
        self.assertIsNone(self.atr(U["atrybuty_gracza"]["czeka"]))
        # limit zdarzeń: dwie prośby o listę naraz → jedna odpowiedź
        przed = len(self.od_serwera("lista"))
        self.sw.krok(1)
        self.ev.na_serwer.odpal(self.gracz.t, "lista")
        self.ev.na_serwer.odpal(self.gracz.t, "lista")
        self.assertEqual(len(self.od_serwera("lista")) - przed, 1)
        self.ev.na_serwer.odpal(self.gracz.t, 42.0, 43.0)  # śmieci — pominięte
        self.assertEqual(self.sw.ostrzezenia, [])

    def test_5e2_jajko_bagna_cena_stala(self):
        self.uruchom(zloto=1500)
        las, bagno = D["jajka"][:2]
        cl, cb = las["cena"]["stala"], bagno["cena"]["stala"]
        for _ in range(2):                     # dwa jajka leśne: ceny obu jajek bez zmian
            self.e_jajka(0)
            self.sw.krok(D["wyklucie"]["blokada_s"] + 0.1)
        self.assertEqual((self.atr(las["atrybuty"]["cena"]), self.atr(bagno["atrybuty"]["cena"])), (cl, cb))
        self.e_jajka(1)                        # E przy inkubatorze Bagna
        info = self.od_serwera("wyklucie")[-1][1]
        self.assertEqual((info["jajko"], info["cena"], info["nastepna"]), (bagno["id"], cb, cb))
        self.assertIn(info["pet"], bagno["pula"])
        self.assertEqual(self.atr("Gold"), 1500 - 2 * cl - cb)
        self.assertEqual((self.atr(las["atrybuty"]["kupione"]), self.atr(bagno["atrybuty"]["kupione"])), (2, 1))
        self.assertEqual((self.atr(las["atrybuty"]["cena"]), self.atr(bagno["atrybuty"]["cena"])), (cl, cb))
        # drugie jajko Bagna: za mało Złota — odmowa z kwotą braku
        self.sw.krok(D["wyklucie"]["blokada_s"] + 0.1)
        self.assertEqual(self.hak("kup", self.gracz.t, bagno["id"], 0.995)["powod"], "za_malo")
        self.assertNotEqual(cb - self.atr("Gold"), 1)
        self.assertEqual(self.od_serwera("odmowa")[-1][1], "You need %d fish more (you have %d, the egg costs %d)" % (
            cb - self.atr("Gold"), self.atr("Gold"), cb))
        self.assertEqual(self.sw.ostrzezenia, [])

    def test_5e2b_jajko_bagna_licznik_osobny_przy_rosnacej(self):
        self.uruchom(zloto=2500, cena="rosnaca")
        las, bagno = D["jajka"][:2]
        cl, cb = las["cena"], bagno["cena"]
        for _ in range(2):                     # dwa jajka leśne: cena leśnego rośnie, Bagna — nie
            self.e_jajka(0)
            self.sw.krok(D["wyklucie"]["blokada_s"] + 0.1)
        self.assertEqual(self.atr(las["atrybuty"]["cena"]), cl["start"] + 2 * cl["krok"])
        self.assertEqual(self.atr(bagno["atrybuty"]["cena"]), cb["start"])
        self.e_jajka(1)
        info = self.od_serwera("wyklucie")[-1][1]
        self.assertEqual((info["jajko"], info["cena"], info["nastepna"]), (bagno["id"], cb["start"], cb["start"] + cb["krok"]))
        self.assertEqual(self.atr(las["atrybuty"]["cena"]), cl["start"] + 2 * cl["krok"], "Bagno nie podnosi ceny lasu")
        n = sum(len(v) for v in D["przypadki"].values())
        self.assertEqual(self.kp.atrybuty["ZgodnoscLogikiPetow"], "OK %d/%d" % (n, n), "przełącznik nie psuje zgodności")
        self.assertEqual(self.sw.ostrzezenia, [])

    def test_5e3_licznik_wspolny_po_przelaczeniu(self):
        self.uruchom(zloto=5000, tryb="wspolny", cena="rosnaca")
        las, bagno = D["jajka"][:2]
        cl, cb = las["cena"], bagno["cena"]
        self.e_jajka(0)
        self.assertEqual(self.atr(bagno["atrybuty"]["cena"]), cb["start"] + cb["krok"], "wspólny: las podnosi Bagno")
        self.sw.krok(D["wyklucie"]["blokada_s"] + 0.1)
        w = self.hak("kup", self.gracz.t, bagno["id"], 0.995)
        self.assertEqual((w["pet"], w["cena"]), ("perlowa_wydra", cb["start"] + cb["krok"]))
        self.assertEqual(self.atr(las["atrybuty"]["cena"]), cl["start"] + 2 * cl["krok"])
        self.assertEqual((self.atr(las["atrybuty"]["kupione"]), self.atr(bagno["atrybuty"]["kupione"])), (1, 1))
        self.assertEqual(self.atr("Gold"), 5000 - cl["start"] - cb["start"] - cb["krok"])
        self.assertEqual(self.sw.ostrzezenia, [])

    def test_5f_premia_peta_przy_lupie(self):
        self.uruchom(zloto=1000)
        self.hak("kup", self.gracz.t, "jajko_lesne", 0.95)  # r = 0,95 → epicka Świetlikówka (+5% doświadczenia; D-309: epicki 90,6–98,6%)
        self.assertEqual(self.atr("PetAktywny"), "swietlikowka")
        lup = {"zloto": 20, "doswiadczenie": 40, "tokeny_krainy": 0, "gemy": 0, "shard_ewolucji": 0, "kraina": "las"}
        fn = self.inne["PrzyznajLup"].t.get("OnInvoke")
        self.sw.wolaj(fn, self.gracz.t, LM.do_luau({"lup": lup, "wynik": "wygrana", "czas": 0, "zrodlo": "LasPasGra"}))
        self.sw.krok(10)
        premie = [a for _g, a in self.sw.do_klienta if a and a[0] == "premia"]
        self.assertEqual(premie, [["premia", 0, 2, "swietlikowka"]], "premia tylko ze skilla (Modyfikatory), bez podwójnej")

    def test_5i_modyfikatory_stanu_gracza(self):
        # D-101: skill aktywnego peta trafia do StanGracza/Sygnaly/Modyfikatory jako źródło "pety" (przy wejściu
        # gracza, po zakupie, wyborze, odstawieniu); złożenie = dokładnie modyfikator peta; premia do łupu tylko z niego
        self.uruchom(zloto=5000)
        # stan gracza (18.11): „szczęście początkującego” to osobne źródło do pierwszej wygranej — tu sprawdzamy tylko peta
        self.kstan.ustaw("SzczesciePoczatkujacego", False)
        zr = U["stan_gracza"]["zrodlo_modyfikatora"]
        st = self.hak("stan", self.gracz.t)["modyfikatory"]
        self.assertTrue(st["ok"])
        self.assertNotIn(zr, st.get("zrodla") or [], "bez peta — źródło zdjęte (i przejęte) już przy wejściu")
        self.assertEqual(self.kp.atrybuty["LicznikModyfikatorow"], 1)
        w = self.hak("kup", self.gracz.t, "jajko_bagienne", 0.95)  # r = 0,95 → epicki Ognik: podpalenie przy ciosie
        self.assertEqual(w["pet"], "ognik")
        m = self.hak("stan", self.gracz.t)["modyfikatory"]
        self.assertEqual(m["zrodla"], [zr])
        self.assertEqual((m["pasywki"], m["zaklecie"]), (LP.mod_peta(D, "ognik")["pasywki"], "podpalenie"))
        self.assertEqual((m["lup"]["zloto"], m["lup"]["doswiadczenie"]), (0, 0))
        # bohater walki (stan gracza) dostaje premie żywiołu klasy gracza
        self.hak("zwolnij", self.gracz.t)
        self.assertEqual(self.hak("kup", self.gracz.t, "jajko_lesne", 0.995)["pet"], "jelonek_gaju")
        e = D["polozenia"]["zagroda_e"]
        self.postaw(e[0] + 2, e[2] - 1)
        self.sw.krok(1)
        self.ev.na_serwer.odpal(self.gracz.t, "wybierz", "jelonek_gaju")
        m = self.hak("stan", self.gracz.t)["modyfikatory"]
        self.assertEqual((m["procent"], m["pasywki"]), ({"Strength": 0.5}, LP.mod_peta(D, "jelonek_gaju")["pasywki"]))  # D-286
        self.assertAlmostEqual(m["lup"]["zloto"], 0.05)
        self.sw.krok(1)
        self.ev.na_serwer.odpal(self.gracz.t, "odstaw")
        m = self.hak("stan", self.gracz.t)["modyfikatory"]
        self.assertNotIn(zr, m.get("zrodla") or [])
        self.assertEqual((m["lup"]["zloto"], m["lup"]["doswiadczenie"]), (0, 0))
        self.assertFalse(m["pasywki"])   # pusta tabela z Luau
        # łup po odstawieniu: bez premii (dawna premia z profilu już się nie liczy — źródło przejęte)
        lup = {"zloto": 100, "doswiadczenie": 40, "tokeny_krainy": 0, "gemy": 0, "shard_ewolucji": 0, "kraina": "las"}
        fn = self.inne["PrzyznajLup"].t.get("OnInvoke")
        self.sw.wolaj(fn, self.gracz.t, LM.do_luau({"lup": lup, "wynik": "wygrana", "czas": 0, "zrodlo": "LasPasGra"}))
        self.sw.krok(10)
        self.assertEqual([a for _g, a in self.sw.do_klienta if a and a[0] == "premia"], [])
        self.assertEqual(self.sw.ostrzezenia, [])

    def test_5g_bez_stanu_gracza(self):
        self.uruchom(stan_gracza=False, zloto=5000)
        self.e_jajka()
        odm = self.od_serwera("odmowa")
        self.assertEqual(odm, [["odmowa", U["teksty"]["brak_stanu"], "brak_stanu"]])
        self.assertEqual(self.atr("Gold"), 5000)
        self.ev.na_serwer.odpal(self.gracz.t, "lista")
        self.assertEqual(self.od_serwera("lista")[-1][1], {"brak": True, "tekst": U["teksty"]["brak_stanu"]})
        self.assertEqual(self.sw.ostrzezenia, [])

    # ------------------------------------------------------------------ zagroda: Rybki (25.11.2026)
    def kup_las(self, *losy):
        for r in losy:
            w = self.hak("kup", self.gracz.t, "jajko_lesne", r)
            self.assertTrue(w and w.get("ok"), w)
            self.hak("zwolnij", self.gracz.t)

    def zagroda(self):
        return self.hak("zagroda", self.gracz.t)

    def test_5j_zagroda_daje_rybki_aktywny_nie(self):
        """Pety stojące w zagrodzie dają Rybki co tik_s przez StanGracza Pety("przychod"); pet za graczem nie stoi
        w zagrodzie; dopisane tylko całe Rybki, ułamek czeka na następny raz."""
        Z = D["zagroda"]
        self.uruchom(zloto=5000)
        self.kup_las(0.0, 0.95, 0.99)            # Żołędziak (idzie za graczem), Świetlikówka, Jelonek Gaju
        self.assertEqual(self.atr("PetAktywny"), "zoledziak")
        st = self.zagroda()
        self.assertTrue(st["wczytany"])
        self.assertEqual((st["stan"]["poziom"], st["stan"]["miejsc"], st["stan"]["stoja"], st["stan"]["reczny"]),
                         (1, Z["poziomy"][0]["miejsc"], ["jelonek_gaju", "swietlikowka"], False))
        s = LP.stawka(D, "jelonek_gaju") + LP.stawka(D, "swietlikowka")
        self.assertAlmostEqual(st["stan"]["stawka_s"], s)
        zloto0 = self.atr("Gold")
        self.sw.krok(Z["tik_s"])                 # pierwszy tik: tylko punkt startu (bez zaległości)
        self.assertEqual(self.atr("Gold"), zloto0)
        self.sw.krok(Z["tik_s"] * 12)            # 60 s
        oczek = int(s * Z["tik_s"] * 12 + 1e-9)
        self.assertEqual(self.atr("Gold"), zloto0 + oczek)
        plusy = self.od_serwera("zagroda_plus")
        self.assertEqual(sum(a[1] for a in plusy), oczek)
        self.assertEqual(self.kstan.atrybuty.get("LicznikPrzychodow"), len(plusy))
        # aktywny pet zmienia się na Jelonka: Jelonek wychodzi z zagrody, wchodzi Żołędziak (wybór domyślny)
        self.assertTrue(self.hak("wybierz", self.gracz.t, "jelonek_gaju", True)["ok"])
        st = self.zagroda()["stan"]
        self.assertEqual(st["stoja"], ["swietlikowka", "zoledziak"])
        self.assertEqual(self.od_serwera("lista")[-1][1]["zagroda"]["stoja"], ["swietlikowka", "zoledziak"])
        # bez przychodu offline i bez zaległości po przerwie serwera: dt przycięte do tik_maks_s
        self.sw.zadania.clear()
        self.sw.krok(600)
        zl = self.atr("Gold")
        w = self.hak("nalicz", self.gracz.t)
        s2 = LP.stawka(D, "swietlikowka") + LP.stawka(D, "zoledziak")
        reszta = self.zagroda()["reszta"]
        self.assertEqual(self.atr("Gold") - zl, w or 0)
        self.assertLessEqual(self.atr("Gold") - zl, int(s2 * Z["tik_maks_s"] + 1))
        self.assertLess(reszta, 1)
        self.assertEqual(self.sw.ostrzezenia, [])

    def test_5r_drzewko_egg_deal_i_fish_feast(self):
        """D-276 C (14.12.2026): EGG DEAL z drzewka umiejętności (atrybut gracza ST_EggDiscount, %) od razu obniża cenę
        każdego jajka (atrybut ceny) i cenę przy zakupie; FISH FEAST (ST_FishIncome, %) podnosi Rybki/s zagrody,
        napis przychodu i naliczanie."""
        DR, Z = D["drzewko"], D["zagroda"]
        self.uruchom(zloto=5000)
        las = D["jajka"][0]
        c = las["cena"]["stala"]
        self.gracz.ustaw(DR["atrybut_rabatu"], 10)
        c10 = LP.cena_z_drzewkiem(D, c, 10)
        self.assertEqual(c10, int(c * 0.9 + 0.5))
        for j in D["jajka"]:
            self.assertEqual(self.atr(j["atrybuty"]["cena"]), LP.cena_z_drzewkiem(D, j["cena"]["stala"], 10), j["id"])
        zl = self.atr("Gold")
        self.assertTrue(self.e_jajka()["ok"])
        info = self.od_serwera("wyklucie")[-1][1]
        self.assertEqual((info["cena"], info["nastepna"]), (c10, c10))
        self.assertEqual(self.atr("Gold"), zl - c10)
        self.gracz.ustaw(DR["atrybut_rabatu"], None)
        self.assertEqual(self.atr(las["atrybuty"]["cena"]), c, "bez węzła cena wraca")
        # FISH FEAST: dwa pety w zagrodzie, +25% Rybek/s
        self.hak("zwolnij", self.gracz.t)
        self.kup_las(0.95, 0.99)
        s = self.zagroda()["stan"]["stawka_s"]
        self.assertGreater(s, 0)
        self.gracz.ustaw(DR["atrybut_premii_zagrody"], 25)
        st = self.zagroda()["stan"]
        self.assertAlmostEqual(st["stawka_s"], s * 1.25)
        self.assertEqual(st["opis"], LP.opis_przychodu(D, s * 1.25))
        zloto0 = self.atr("Gold")
        self.sw.krok(Z["tik_s"])
        self.sw.krok(Z["tik_s"] * 12)
        self.assertEqual(self.atr("Gold") - zloto0, int(s * 1.25 * Z["tik_s"] * 12 + 1e-9))
        self.assertEqual(self.sw.ostrzezenia, [])

    def test_5k_miejsca_ulepszenie_za_rybki(self):
        """Więcej miejsc u opiekunki: cena z poziomu, Rybki przez WydajZloto (licznik ulepszeń = poziom), za mało =
        odmowa z kwotą bez zmian, najwyższy poziom = odmowa; z daleka — odmowa; pety ponad miejsca nic nie dają."""
        Z = D["zagroda"]
        poz = DRABINA_ZAGRODY      # 3.12.2026: w grze jeden poziom (5) — mechanizm ulepszania na drabinie z 25.11
        self.uruchom(zloto=300 * 6, poziomy=poz)
        self.kup_las(0.0, 0.6, 0.8, 0.95, 0.99)  # pięć petów lasu, pierwszy za graczem → 4 chętne do zagrody
        self.assertEqual(self.atr("Gold"), 300)
        st = self.zagroda()["stan"]
        self.assertEqual(len(st["stoja"]), poz[0]["miejsc"], "pety ponad liczbę miejsc nie stoją")
        # z daleka: odmowa
        e = D["polozenia"]["zagroda_e"]
        self.postaw(e[0] + 200, e[2])
        self.ev.na_serwer.odpal(self.gracz.t, "ulepsz_zagrode")
        self.assertEqual(self.od_serwera("odmowa")[-1][2], "za_daleko")
        # za mało Rybek
        w = self.hak("ulepsz", self.gracz.t)
        self.assertEqual((w["ok"], w["powod"]), (False, "za_malo"))
        self.assertEqual(w["tekst"], LP.tekst_braku_ulepszenia(D, poz[1]["cena"] - 300, 300, poz[1]["cena"]))
        self.assertEqual(self.atr("Gold"), 300)
        # po kolei do najwyższego poziomu (prawdziwe zdarzenie od klienta przy zagrodzie)
        self.postaw(e[0] + 3, e[2] - 2)
        for i in range(1, len(poz)):
            self.gracz.ustaw("Gold", poz[i]["cena"] + 7)
            self.sw.krok(1)
            self.ev.na_serwer.odpal(self.gracz.t, "ulepsz_zagrode")
            self.assertEqual(self.atr("Gold"), 7, i)
            self.assertEqual(self.od_serwera("zagroda_ulepszona")[-1], ["zagroda_ulepszona", poz[i]["miejsc"]])
            st = self.zagroda()["stan"]
            self.assertEqual((st["poziom"], st["miejsc"]), (i + 1, poz[i]["miejsc"]))
        self.assertEqual(len(st["stoja"]), 4, "4 chętne pety, 8 miejsc — stoją wszystkie")
        self.assertNotIn("cena", st)
        self.gracz.ustaw("Gold", 10 ** 6)
        w = self.hak("ulepsz", self.gracz.t)
        self.assertEqual((w["ok"], w["powod"]), (False, "max"))
        self.assertEqual(self.atr("Gold"), 10 ** 6)
        stan = self.hak("stan", self.gracz.t)["pety"]
        self.assertEqual(stan["wydatki"][Z["cel_ulepszenia"]], len(poz) - 1)
        self.assertEqual(self.kp.atrybuty.get("LicznikUlepszen"), len(poz) - 1)
        self.assertEqual([x for x in self.sw.ostrzezenia if not re.search(r"zgodno\S* logiki: (poziom|miejsca)_zagrody", x)], [])  # drabina ≠ dane

    def test_5l_wybor_do_zagrody_i_zapis(self):
        """„Do zagrody” / „Z zagrody” (wybór ręczny w DanePakietu), pet za graczem nie wchodzi do zagrody, pełna zagroda,
        „Najrzadsze” wraca do wyboru domyślnego; po ponownym wczytaniu profilu wybór zostaje."""
        self.uruchom(zloto=300 * 4, poziomy=DRABINA_ZAGRODY)    # pełna zagroda przy 2 miejscach (drabina z 25.11)
        self.kup_las(0.0, 0.6, 0.8, 0.95)        # Żołędziak (za graczem), Ślimak, Liściolis, Świetlikówka
        self.assertEqual(self.zagroda()["stan"]["stoja"], ["swietlikowka", "lisciolis"])
        w = self.hak("zagroda_zmien", self.gracz.t, "lisciolis", False)
        self.assertEqual((w["ok"], w["powod"], w["wybor"]), (True, "ok", ["swietlikowka"]))
        w = self.hak("zagroda_zmien", self.gracz.t, "mchowy_slimak", True)
        self.assertEqual(w["wybor"], ["swietlikowka", "mchowy_slimak"])
        self.assertEqual(self.hak("zagroda_zmien", self.gracz.t, "lisciolis", True)["powod"], "pelna")
        self.assertEqual(self.hak("zagroda_zmien", self.gracz.t, "zoledziak", True)["powod"], "aktywny")
        self.assertEqual(self.hak("zagroda_zmien", self.gracz.t, "jelonek_gaju", True)["powod"], "nie_masz")
        st = self.zagroda()
        self.assertEqual((st["stan"]["stoja"], st["stan"]["reczny"]), (["swietlikowka", "mchowy_slimak"], True))
        dane = self.sw.wolaj(self.inne["DanePakietu"].t.get("OnInvoke"), "czytaj", self.gracz.t,
                             D["zagroda"]["pakiet_danych"])
        self.assertEqual(LM.z_luau(dane[0])["zagroda"], ["swietlikowka", "mchowy_slimak"])
        # zamiana miejscami: Ślimak idzie za graczem, Żołędziak staje na jego miejscu
        self.assertTrue(self.hak("wybierz", self.gracz.t, "mchowy_slimak", True)["ok"])
        self.assertEqual(self.zagroda()["stan"]["stoja"], ["swietlikowka", "zoledziak"])
        # ponowne wczytanie profilu (zapis postępu): wybór z DanePakietu
        self.gracz.ustaw("StanGraczaWczytany", False)
        self.gracz.ustaw("StanGraczaWczytany", True)
        self.assertEqual(self.zagroda()["wybor"], ["swietlikowka", "zoledziak"])
        # „Najrzadsze”
        self.assertEqual(self.hak("zagroda_auto", self.gracz.t), {"ok": True})
        st = self.zagroda()
        self.assertEqual((st["stan"]["stoja"], st["stan"]["reczny"]), (["swietlikowka", "lisciolis"], False))
        # w trakcie wczytywania profilu zagroda nic nie nalicza
        self.gracz.ustaw("StanGraczaWczytany", False)
        zl = self.atr("Gold")
        self.sw.krok(60)
        self.assertEqual(self.atr("Gold"), zl)
        self.assertEqual([x for x in self.sw.ostrzezenia if not re.search(r"zgodno\S* logiki: (poziom|miejsca)_zagrody", x)], [])  # drabina ≠ dane

    def test_5m_laczenie_w_gwiazdki(self):
        """D-286 (Karol 16.12, pytanie 207 a): trzy kopie → +1 gwiazdka gatunku (StanGracza zabiera dwie kopie), za mało
        kopii → odmowa bez zmian, gwiazdki w pakiecie zapisu, po sprzedaży wszystkich kopii gwiazdki znikają."""
        G = D["zagroda"]["gwiazdki"]
        self.uruchom(zloto=300 * 6)
        self.kup_las(0.0, 0.6, 0.6, 0.6)          # Żołędziak (za graczem) i trzy Ślimaki
        self.sw.krok(OFF_ZWLOKA)
        pety = lambda: self.hak("stan", self.gracz.t)["pety"]["kopie"]
        self.assertEqual(pety()["mchowy_slimak"], 3)
        zl = self.atr("Gold")
        w = self.hak("polacz", self.gracz.t, "mchowy_slimak")
        self.assertEqual((w["ok"], w["gwiazdki"], w["mnoznik"]), (True, 1, G["mnozniki"][0]), w)
        self.assertEqual(pety()["mchowy_slimak"], 3 - (G["kopii_na_krok"] - 1))
        self.assertEqual(self.atr("Gold"), zl - LP.cena_laczenia(D, "mchowy_slimak", 1), "D-292: łączenie kosztuje cenę gwiazdki")
        self.assertEqual(self.hak("stan", self.gracz.t)["gwiazdki"], {"mchowy_slimak": 1})
        dane = self.sw.wolaj(self.inne["DanePakietu"].t.get("OnInvoke"), "czytaj", self.gracz.t,
                             D["zagroda"]["pakiet_danych"])
        self.assertEqual(LM.z_luau(dane[0])["gwiazdki"], {"mchowy_slimak": 1})
        w = self.hak("polacz", self.gracz.t, "mchowy_slimak")
        self.assertEqual((w["ok"], w["powod"]), (False, "za_malo"))
        self.assertEqual(pety()["mchowy_slimak"], 1)
        self.assertEqual(self.hak("polacz", self.gracz.t, "jelonek_gaju")["powod"], "nie_masz")
        self.assertEqual(self.hak("polacz", self.gracz.t, "nie_ma_takiego")["powod"], "nie_masz")
        polaczone = self.od_serwera("polaczony")
        self.assertEqual(len(polaczone), 1)
        self.assertIn("\u2605", polaczone[0][3])
        self.assertEqual(self.kp.atrybuty.get("LicznikPolaczen"), 1)
        # gwiazdka mnoży Rybki ślimaka w zagrodzie
        st = self.zagroda()["stan"]
        self.assertIn("mchowy_slimak", st["stoja"])
        p = next(x for x in D["pety"] if x["id"] == "mchowy_slimak")
        self.assertAlmostEqual(st["stawka_s"], p["rybki_s"] * G["mnozniki"][0], places=9)
        # sprzedaż ostatniej kopii (ślimak w zagrodzie: najpierw z zagrody) — gwiazdki znikają
        self.hak("zagroda_zmien", self.gracz.t, "mchowy_slimak", False)
        w = self.hak("sprzedaj", self.gracz.t, [{"pet": "mchowy_slimak", "ile": 1}], True)
        self.assertTrue(w["ok"], w)
        self.assertEqual(self.hak("stan", self.gracz.t)["gwiazdki"], {})
        self.assertEqual([x for x in self.sw.ostrzezenia if "zgodno" not in x], [])

    def test_5n_dochod_poza_gra(self):
        """D-286 (Karol 16.12, pytanie 207 a): połowa stawki zagrody za czas poza grą, najwyżej 4 h (z SLEEPY PEN do
        10 h); czas tylko z zegara serwera; bez znacznika albo ze znacznikiem z przyszłości 0; raz na wejście."""
        O = D["zagroda"]["offline"]
        self.uruchom(zloto=300 * 3)
        self.kup_las(0.0, 0.6, 0.8)              # Żołędziak za graczem; Ślimak i Liściolis w zagrodzie
        self.sw.krok(OFF_ZWLOKA)
        s = self.hak("stan", self.gracz.t)
        self.assertTrue(s["offline"])
        self.assertIsInstance(s["widziany"], (int, float))
        self.assertEqual(self.od_serwera("offline"), [], "pierwsze wejście: bez znacznika nic")
        stawka = self.zagroda()["stan"]["stawka_s"]
        self.assertGreater(stawka, 0)
        def proba(przerwa, oczek_s):
            zl = self.atr("Gold")
            w = self.hak("offline", self.gracz.t, {"widziany": int(self.sw.czas) - przerwa})
            self.assertEqual(w["sek"], oczek_s, w)
            ile = int(oczek_s * stawka * O["ulamek"] + 1e-9)
            self.assertEqual(w["ile"], ile)
            self.assertEqual(self.atr("Gold") - zl, ile)
            return w
        proba(3600, 3600)
        # 22.12.2026 (raport po zalogowaniu): po przerwie od okno_od_s dane okna w atrybucie gracza, suma petów = wypłata
        rap = self.atr("RaportZagrody")
        _, ile, przerwa, limit, wiecej, pety = rap.split("|")
        pety = [p.split(",") for p in pety.split(";")]
        self.assertEqual((int(ile), int(przerwa), float(limit), wiecej),
                         (int(3600 * stawka * O["ulamek"] + 1e-9), 3600, O["maks_h"], "1"))
        self.assertEqual(sum(int(p[3]) for p in pety), int(ile))
        self.assertEqual({p[0] for p in pety}, set(self.zagroda()["stan"]["stoja"]))
        self.assertIs(self.od_serwera("offline")[-1][3], True)
        krotka = proba(O["okno_od_s"] - 1, O["okno_od_s"] - 1)    # krótsza przerwa: sam napis, raport się nie zmienia
        self.assertEqual(self.atr("RaportZagrody"), rap, krotka)
        self.assertIs(self.od_serwera("offline")[-1][3], False)
        proba(10 * 3600, O["maks_h"] * 3600)                      # limit 4 h
        proba(O["min_s"] - 1, 0)                                  # krótka przerwa: nic
        w = self.hak("offline", self.gracz.t, {"widziany": int(self.sw.czas) + 600})   # znacznik z przyszłości
        self.assertEqual((w["ile"], w["sek"]), (0, 0))
        self.gracz.ustaw(D["drzewko"]["atrybut_offline"], 6)      # SLEEPY PEN 3/3
        proba(20 * 3600, O["maks_h_drzewko"] * 3600)              # do 10 h
        self.assertEqual(self.od_serwera("offline")[0][1], int(3600 * stawka * O["ulamek"] + 1e-9))
        # znacznik obecności w pakiecie co zapis_co_s
        self.sw.krok(O["zapis_co_s"] + D["zagroda"]["tik_s"])
        dane = self.sw.wolaj(self.inne["DanePakietu"].t.get("OnInvoke"), "czytaj", self.gracz.t,
                             D["zagroda"]["pakiet_danych"])
        self.assertGreaterEqual(LM.z_luau(dane[0])["widziany"], int(self.sw.czas) - O["zapis_co_s"] - D["zagroda"]["tik_s"])
        # ponowne wczytanie profilu w tej samej sesji nie wypłaca drugi raz
        n = len(self.od_serwera("offline"))
        self.gracz.ustaw("StanGraczaWczytany", False)
        self.gracz.ustaw("StanGraczaWczytany", True)
        self.sw.krok(OFF_ZWLOKA)
        self.assertEqual(len(self.od_serwera("offline")), n)
        self.assertEqual([x for x in self.sw.ostrzezenia if "zgodno" not in x], [])

    def test_5k2_piec_miejsc_i_licznik_na_tablicy(self):
        """3.12.2026 (rozmowa z przewodnikiem 2.12: „zagroda: najwyżej 5 petów”): jeden poziom, 5 miejsc od początku,
        ulepszenia nie ma; serwer podaje licznik tablicy „PETS n / 5” atrybutami gracza."""
        Z, TL = D["zagroda"], D["zagroda"]["tablica_limitu"]
        self.uruchom(zloto=300 * 5)
        self.kup_las(0.0, 0.6, 0.8, 0.95, 0.99)  # pięć petów lasu, pierwszy za graczem → 4 w zagrodzie
        st = self.zagroda()["stan"]
        self.assertEqual((st["poziom"], st["miejsc"], st["miejsc_maks"], len(st["stoja"])), (1, 5, 5, 4))
        self.assertNotIn("cena", st)
        self.sw.krok(Z["tik_s"])
        self.assertEqual((self.atr(TL["atrybut_w_zagrodzie"]), self.atr(TL["atrybut_miejsc"])), (4, 5))
        w = self.hak("ulepsz", self.gracz.t)
        self.assertEqual((w["ok"], w["powod"]), (False, "max"))
        self.assertEqual(self.sw.ostrzezenia, [])

    def test_5m_bez_przychodu_w_stanie_gracza(self):
        """Starszy stan gracza (Pety bez "przychod"): zagroda nie daje Rybek, jedno ostrzeżenie, bez błędów."""
        self.uruchom(zloto=900)
        self.kup_las(0.0, 0.99)
        fn = self.inne["Pety"].t.get("OnInvoke")

        def stary(polecenie, *argi):
            if polecenie == "przychod":
                return LM.do_luau({"ok": False, "powod": "nieznane_polecenie"})
            return self.sw.wolaj(fn, polecenie, *argi)[0]
        self.inne["Pety"].t.set("OnInvoke", stary)
        zl = self.atr("Gold")
        self.sw.krok(120)
        self.assertEqual(self.atr("Gold"), zl)
        self.assertEqual(len([o for o in self.sw.ostrzezenia if "przychod" in o]), 1)

    def test_5h_wyjscie_gracza_i_bazar(self):
        import atrapa_roblox as AR
        self.uruchom(zloto=500)
        self.e_jajka()
        self.sw.wyszedl.odpal(self.gracz.t)
        b = AR.Inst(self.sw, "MiasteczkoBazarGra", "Folder", self.sw.workspace)
        self.assertFalse(self.prompty["E wybor"][0].t.get("Enabled"), "z bazarem E opiekunki — zapasowe wyłączone")
        b.usun()
        self.usuniete.odpal(b.t)
        self.assertEqual(bool(self.prompty["E wybor"][0].t.get("Enabled")), D["zagroda"].get("pokaz_okno") is not False)
        self.assertEqual(self.sw.ostrzezenia, [])


# ============================================================================================== 6. styki
class TestStykow(unittest.TestCase):
    def test_6a_stan_gracza(self):
        ZBS = _modul_stanu("zbuduj_stanu_test_petow", "zbuduj.py")
        DS = _modul_stanu("dane_stanu_test_petow", "dane.py")
        _, Ds = DS.dane_z_przypadkami()
        S = U["stan_gracza"]
        self.assertEqual(ZBS.KONTENER, S["kontener"])
        self.assertIn(("BindableFunction", "Sygnaly/" + S["sygnal_petow"]), ZBS.INNE)
        self.assertIn(("RemoteEvent", "Zdalne/" + S["zdarzenia"]), ZBS.INNE)
        self.assertEqual(Ds["pety"]["atrybut_aktywnego"], S["atrybut_aktywnego"])
        self.assertEqual(Ds["pety"]["atrybut_liczby"], S["atrybut_liczby"])
        self.assertEqual(Ds["atrybuty"]["zloto"], S["atrybut_zlota"])
        serwer_stanu = czytaj(STAN, "zrodla", "SerwerStanu.server.luau")
        self.assertIn('zdarzenia:FireClient(gracz, "premia", premiaZ, premiaXp, premiaPet)', serwer_stanu)
        self.assertIn('if polecenie ~= "premia" then', KLIENT)

    def test_6b_bazar_i_ukrycie(self):
        DB = json.loads(czytaj(REPO, "swiat", "miasteczko_bazar_gra", "miejsca.json"))
        self.assertIn(U["zagroda"]["id_okna"], [m["id"] for m in DB["miejsca"]])
        self.assertIn('zdarzenie_okien = "%s"' % U["zagroda"]["zdarzenie_okna"],
                      czytaj(REPO, "swiat", "miasteczko_bazar_gra", "zrodla", "DaneBazaru.luau"))
        self.assertEqual(DB["kontener"], U["zagroda"]["kontener_bazaru"])
        self.assertIn('okna:GetAttribute(id)', czytaj(REPO, "swiat", "miasteczko_bazar_gra", "zrodla",
                                                     "KlientBazaru.client.luau"))
        Uk = U["ukrycie"]
        self.assertIn('S.ATRYBUT_BLOKADY = "%s"' % Uk["atrybut_blokady"],
                      czytaj(REPO, "swiat", "las_potwory", "zrodla", "Stale.luau"))
        self.assertIn('gracz:SetAttribute("%s"' % Uk["atrybut_treningu"],
                      czytaj(REPO, "swiat", "trening_proba", "zrodla", "SerwerTreningu.server.luau"))
        self.assertIn('SetAttribute("%s"' % Uk["chmury_trwa"],
                      czytaj(REPO, "swiat", "teleport_chmury", "zrodla", "KlientTeleportu.client.luau"))
        self.assertIn('Name = "%s"' % Uk["ekran_walki"], czytaj(REPO, "swiat", "test_walki2", "zrodla", "InterfejsWalki2.luau"))
        self.assertTrue(os.path.isfile(os.path.join(REPO, "src", "gui", Uk["hud"] + ".model.json")))
        cialo = bez_komentarzy(KLIENT).split("local function ukryteLokalnie()", 1)[1].split("\nend\n", 1)[0]
        for wymog in ("U.hud", "U.ekran_walki", "U.ekran_klasy", "CameraType.Custom", "U.atrybut_treningu",
                      "U.atrybut_blokady", "U.chmury_trwa"):
            self.assertIn(wymog, cialo)

    def test_6c_wiadomosci_klient_serwer(self):
        s, k = bez_komentarzy(SERWER), bez_komentarzy(KLIENT)
        do_klienta = set(re.findall(r'zdarzenia:FireClient\(gracz, "(\w+)"', s))
        self.assertEqual(do_klienta, {"wyklucie", "odmowa", "lista", "wybrany", "okno", "zagroda_plus",
                                      "zagroda_ulepszona", "offline", "polaczony"})  # D-286: dochód poza grą, gwiazdki
        for p in do_klienta:
            self.assertIn('polecenie == "%s"' % p, k, p)
        do_serwera = set(re.findall(r'zdarzenia:FireServer\("(\w+)"', k))
        self.assertEqual(do_serwera, {"lista", "wybierz", "odstaw", "czekaj", "zagroda_dodaj", "zagroda_zdejmij",
                                      "zagroda_auto", "ulepsz_zagrode"})
        for p in do_serwera:
            self.assertIn('polecenie == "%s"' % p, s, p)
        # klient nie podaje ceny ani losu: FireServer najwyżej z id peta / tak-nie
        self.assertNotIn("NextNumber", k)
        self.assertNotIn("math.random", s)
        self.assertNotIn('SetAttribute("Gold"', s + k)

    def test_6d_pola_danych_klienta_istnieja(self):
        k = bez_komentarzy(KLIENT) + bez_komentarzy(SERWER)
        for przedr, slownik in (("T", "teksty"), ("PP", "pet_przy_graczu"), ("W", "wyklucie"), ("S", "stan_gracza"),
                                ("AG", "atrybuty_gracza"), ("U", "ukrycie")):
            for pole in set(re.findall(r"\b%s\.(\w+)" % przedr, k)):
                self.assertIn(pole, D[slownik], "%s.%s" % (przedr, pole))
        for sekcja in ("zagroda", "wyklucie", "limity", "polozenia", "licznik_ceny", "sprzedaz", "teksty"):
            for pole in set(re.findall(r"\bD\.%s\.(\w+)" % sekcja, k)):
                self.assertIn(pole, D[sekcja], "D.%s.%s" % (sekcja, pole))
        cz = bez_komentarzy(ZB.CZESCI)
        for przedr, slownik in (("G", "polozenia"), ("Z", "zagroda")):
            for pole in set(re.findall(r"\b%s\.(\w+)" % przedr, cz)):
                self.assertIn(pole, D[slownik], "%s.%s (zbuduj.py)" % (przedr, pole))
        # pola jajka (j. w klientcie i serwerze, J. i PJ. w budowie) — każde jajko ma te same
        for tekst, przedr in ((k, "j"), (cz, "J")):
            for pole in set(re.findall(r"\b%s\.(\w+)" % przedr, tekst)):
                for j in D["jajka"]:
                    self.assertIn(pole, j, "%s.%s" % (przedr, pole))
        for pole in set(re.findall(r"\b(?:atrybuty)\.(\w+)", k)):
            self.assertIn(pole, D["jajka"][0]["atrybuty"], "atrybuty.%s" % pole)


# ============================================================================================== 7. kontrola i budowa
class TestKontroli(unittest.TestCase):
    def test_7a_kontrola_luau(self):
        bledy, parser = SLP.sprawdz_pliki(SLP.pliki_pakietu(), wypisz=lambda *_: None)
        self.assertTrue(parser)
        self.assertEqual(bledy, [])
        self.assertEqual(len(SLP.pliki_pakietu()), 7 + len(U["pety"]))   # od 26.11.2026 bez rigów jajek, od 15.12 EfektyPetow i PopisWyklucia

    def test_7b_kontrola_wykrywa_bledy(self):
        zly = 'if not game:GetService("RunService"):IsStudio() then\n\treturn {}\nend\nlocal L = {}\nlocal x = workspace\nreturn L\n'
        self.assertTrue(any("czysta logika" in b for b in SLP.sprawdz_tekst(zly, "LogikaPetow.luau", LM)))
        zly2 = ('if not game:GetService("RunService"):IsStudio() then\n\treturn\nend\n'
                'local g = game:GetService("Players").LocalPlayer\ng:SetAttribute("Gold", 5)\n')
        self.assertTrue(SLP.sprawdz_tekst(zly2, "KlientPetow.client.luau", LM))
        zly3 = ('if not game:GetService("RunService"):IsStudio() then\n\treturn\nend\n'
                'local z = nil\nz:FireServer("kup", 300, 1)\n')
        self.assertTrue(any("więcej niż jednym" in b for b in SLP.sprawdz_tekst(zly3, "KlientPetow.client.luau", LM)))

    def test_7c_zbuduj_sucho_i_kod_do_studio(self):
        r = subprocess.run([sys.executable, "-B", os.path.join(PAKIET, "zbuduj.py"), "--sucho"], capture_output=True,
                           text=True, encoding="utf-8", timeout=300)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("sucho: OK", r.stdout)
        for nazwa, kod in ZB.wszystkie_kody().items():
            pelny = ZB.NAGLOWEK_MIEJSCA.replace("__MIEJSCE__", str(ZB.MIEJSCE)) + kod
            LM.Parser(pelny, nazwa, LM.Interpreter()).program()
            self.assertIsNone(re.search(r"__[A-Z_]+__", kod), nazwa)
            self.assertIn("PetyProba", kod)
        self.assertIn('f:SetAttribute("Wygenerowane", true)', ZB.kod_start(czas="x", skrot="x"))
        self.assertIn("ChangeHistoryService", ZB.kod_start())
        self.assertNotIn("Lighting", "".join(ZB.wszystkie_kody().values()))

    def test_7d_proby_w_play_parsuja_sie(self):
        for plik in ("proba_play.py", "proba_ludzka.py"):
            r = subprocess.run([sys.executable, "-B", os.path.join(TU, plik), "--sprawdz"], capture_output=True,
                               text=True, encoding="utf-8", timeout=120)
            self.assertEqual(r.returncode, 0, plik + ": " + r.stdout + r.stderr)

    def test_7e_bez_sciezek_lokalnych(self):
        for korzen, _, pliki in os.walk(PAKIET):
            if "__pycache__" in korzen:
                continue
            for p in pliki:
                if p.endswith((".py", ".luau", ".md", ".json")):
                    tekst = czytaj(korzen, p)
                    for z in ("C:" + "\\Users", "C:" + "/Users", "/" + "Users/", "App" + "Data", "One" + "Drive"):
                        self.assertNotIn(z, tekst, "%s/%s" % (os.path.basename(korzen), p))


# ============================================================================================== 8. jajko premium (D-332)
@unittest.skipIf(LM is None, "brak tools/walka/luau_mini.py — Luau nie wykonany")
class TestJajkaPremium(unittest.TestCase):
    """Jajko za Robuxy z jawnymi szansami: to, co okno pokazuje graczowi, musi być tym, co losuje serwer."""
    # rzadkość w danych petów → w oknie sklepu; statystyka → skrót na karcie (D-252)
    RZ = {"rzadki": "rare", "epicki": "epic", "legendarny": "legendary", "unikat": "unique"}
    SKROT = {"Strength": "STR", "Luck": "LUCK", "Intelligence": "INT", "Armor": "ARM", "Dexterity": "DEX", "Constitution": "CON"}

    @classmethod
    def setUpClass(cls):
        import luau_typy as LT
        cls.oferta = LT.modul_danych(os.path.join(REPO, "src", "shared", "SklepRobuxDane.luau"))["Jajko"]
        cls.jajko = D["jajkaPremium"][0]

    def test_8a_oferta_zgodna_z_losowaniem(self):
        self.assertEqual(len(D["jajkaPremium"]), 1)
        self.assertEqual((self.oferta["id"], self.oferta["nazwa"]), (self.jajko["id"], self.jajko["tytul"]))
        self.assertEqual([(x["pet"], x["szansa"]) for x in self.oferta["pety"]],
                         [(s["pet"], round(s["szansa"] * 100, 9)) for s in self.jajko["szanse"]],
                         "szanse w oknie = szanse serwera")
        self.assertEqual([x["szansa"] for x in self.oferta["pety"]], [36, 26, 20, 12, 5, 1], "D-332")
        self.assertEqual(sum(x["szansa"] for x in self.oferta["pety"]), 100)
        self.assertEqual([(z_["jajek"], z_["cena"], z_["rodzaj"]) for z_ in self.oferta["zakupy"]],
                         [(1, 99, "produkt"), (5, 449, "produkt"), (10, 799, "produkt")])
        ikony = czytaj(REPO, "src", "shared", "IkonyPetow.luau")
        for x in self.oferta["pety"]:
            p = LP.pet(D, x["pet"])
            self.assertEqual((x["nazwa"], x["rzadkosc"]), (p["nazwa"].upper(), self.RZ[p["rzadkosc"]]), x["pet"])
            procent = p["skill"]["mod"]["procent"]
            if "stat" in x:
                self.assertEqual(list(procent), [x["stat"]], x["pet"])
                self.assertEqual(x["premia"], "+%d%% %s" % (round(procent[x["stat"]] * 100), self.SKROT[x["stat"]]), x["pet"])
            else:
                self.assertEqual(set(procent), set(self.SKROT), x["pet"])
                self.assertEqual({x["premia"]}, {"+%d%% ALL STATS" % round(v * 100) for v in procent.values()}, x["pet"])
            self.assertRegex(ikony, r"%s = \"rbxassetid://\d+\"" % x["pet"])

    def test_8b_poza_jajkami_za_rybki(self):
        premium = {s["pet"] for s in self.jajko["szanse"]}
        self.assertEqual(premium, {p["id"] for p in U["pety"] if p.get("premium")})
        self.assertNotIn(self.jajko["id"], [j["id"] for j in D["jajka"]])
        for j in D["jajka"]:
            self.assertFalse(premium & set(j["pula"]), j["id"])
        self.assertFalse({"cena", "litosc", "atrybuty"} & set(self.jajko), "bez ceny w Rybkach i bez litości")
        self.assertIsNone(LP.jajko(D, self.jajko["id"]))
        # kopia peta premium sprzedaje się za 1 Rybkę: Robuxów nie da się zamienić na Rybki (D-307)
        self.assertEqual({LP.cena_sprzedazy(D, x) for x in premium}, {1})
        for x in premium:                       # rig (własny albo zastępczy) jest w pakiecie, więc pet stoi w grze bez błędu
            self.assertTrue(os.path.isfile(os.path.join(ZR, "rigi", "Rig_%s.luau" % x)), x)

    def test_8b2_pety_z_siatek(self):
        """24.12.2026 (zgoda Pawła na wgranie modeli): pety jajka mają rig z siatek Blendera z tymi samymi klipami."""
        with open(os.path.join(PAKIET, "pety_siatki_zasoby.json"), encoding="utf-8") as f:
            stan = json.load(f)
        rigi = DP.rigi(U)
        for p in U["pety"]:
            if not p.get("premium"):
                continue
            R = rigi[p["id"]]
            rzadki = p["rzadkosc"] in ("epicki", "legendarny", "unikat")
            self.assertEqual(set(R["klipy"]), {"spoczynek", "chod", "radosc", "wyklucie", "popis" if rzadki else "psota"}, p["id"])
            self.assertEqual({k for k, v in R["klipy"].items() if v["petla"]}, {"spoczynek", "chod"}, p["id"])
            self.assertEqual((R["siatki"], R["czesci"]), (p["id"], []))
            nazwy = [k[0] for k in R["kosci"]]
            self.assertTrue({"Tulow", "Glowa"} <= set(nazwy), "kości, których szukają efekty petów")
            self.assertEqual(len(set(nazwy)), len(nazwy))
            self.assertLessEqual(len(nazwy), 21, "%s: jedna siatka na kość" % p["id"])
            for i, k in enumerate(R["kosci"], 1):
                self.assertLess(k[1], i, "rodzic przed dzieckiem")
            for n, kl in R["klipy"].items():
                self.assertTrue(all(len(w) == 6 * len(kl["kosci"]) for w in kl["klatki"]), (p["id"], n))
            for n in ("spoczynek", "chod"):         # pętla bez skoku: pierwsza klatka = ostatnia
                w = R["klipy"][n]["klatki"]
                self.assertLess(max(abs(a - b) for a, b in zip(w[0], w[-1])), 0.02, (p["id"], n))
            self.assertTrue(1.4 <= R["wysokosc"] <= 3.4, (p["id"], R["wysokosc"]))
            self.assertTrue(stan[p["id"]]["wstawione"] and stan[p["id"]]["moderacja"] == "Approved", p["id"])

    def test_8c_rozklad_luau_i_python(self):
        """120 tys. losowań prawdziwej logiki Luau: częstości zgodne z jawnymi szansami i z lustrem w Pythonie."""
        import atrapa_roblox as AR
        sw = AR.Swiat()
        Dl = sw.it.wykonaj(DANE_LUAU, "DanePetow")[0]
        Ll = sw.it.wykonaj(LOGIKA, "LogikaPetow")[0]
        jl = sw.wolaj(Ll.get("jajkoPremium"), Dl, self.jajko["id"])[0]
        los, n, licz = random.Random(332), 120000, {}
        for _ in range(n // 1000):
            losy = [los.random() for _ in range(1000)]
            lu = LM.z_luau(sw.wolaj(Ll.get("losujPremium"), Dl, jl, LM.do_luau(losy))[0])
            self.assertEqual(lu, LP.losuj_premium(D, self.jajko, losy))
            for x in lu:
                licz[x] = licz.get(x, 0) + 1
        for s in self.jajko["szanse"]:
            sigma = (s["szansa"] * (1 - s["szansa"]) / n) ** 0.5
            self.assertLess(abs(licz[s["pet"]] / n - s["szansa"]), 4.5 * sigma, (s, licz))

    def _serwer(self, **k):
        s = TestSerweraOffline("uruchom")
        s.uruchom(**k)
        return s

    def test_8d_prawdziwy_serwer_petow(self):
        s = self._serwer(zloto=100000)
        # za Rybki się nie da: haczyk scenki jajek nie zna jajka premium i nic nie pobiera
        w = s.hak("kup", s.gracz.t, self.jajko["id"], {"bezPokazu": True})
        self.assertFalse(w.get("ok"), w)
        self.assertEqual((s.atr("Gold"), s.atr("PetyLiczba")), (100000, 0))
        # litość na maksimum i węzły drzewka (szczęście, gniazdo, bliźniak) nie ruszają jawnych szans ani liczby petów
        for j in D["jajka"]:
            s.hak("litosc", s.gracz.t, {j["id"]: 500})
        for a in ("ST_EggLuck", "ST_EggTwin", "ST_EggNest"):
            s.gracz.ustaw(a, 100)
        licz, n = {}, 60
        for _ in range(n):
            w = s.hak("premium_losuj", s.gracz.t, self.jajko["id"], 100)
            self.assertTrue(w["ok"])
            self.assertEqual(len(w["wyniki"]), 100)
            for x in w["wyniki"]:
                licz[x["pet"]] = licz.get(x["pet"], 0) + 1
        self.assertEqual(s.atr("PetyLiczba"), 0, "samo losowanie niczego nie daje")
        for sz in self.jajko["szanse"]:
            sigma = (sz["szansa"] * (1 - sz["szansa"]) / (n * 100)) ** 0.5
            self.assertLess(abs(licz.get(sz["pet"], 0) / (n * 100) - sz["szansa"]), 4.5 * sigma, licz)
        self.assertEqual(set(w["wyniki"][0]), {"pet", "nazwa", "rzadkosc", "rzadkoscNazwa", "kolor", "skill"})
        # przyznanie: nowy gatunek raz, kopie liczone, obcy pet wraca w reszcie
        w = s.hak("premium_daj", s.gracz.t, ["gummy_cub", "gummy_cub", "prism_pegasus", "zoledziak", "obcy"])
        self.assertEqual([(d["pet"], d["nowy"], d["kopie"]) for d in w["dane"]],
                         [("gummy_cub", True, 1), ("gummy_cub", False, 2), ("prism_pegasus", True, 1)])
        self.assertEqual(w["reszta"], ["zoledziak", "obcy"], "z zakupu tylko pety premium")
        self.assertEqual(s.atr("Gold"), 100000)
        for zle in (0, -1, 1.5, 101, "3", None):
            self.assertFalse(s.hak("premium_losuj", s.gracz.t, self.jajko["id"], zle)["ok"], zle)
        self.assertFalse(s.hak("premium_losuj", s.gracz.t, "jajko_lesne", 1)["ok"])


if __name__ == "__main__":
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    unittest.main()
