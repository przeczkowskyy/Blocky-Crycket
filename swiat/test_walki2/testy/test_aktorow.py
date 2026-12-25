#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testy aktorów próby walki BEZ Studio (unittest): tabela aktorów kontra dane silnika, dane klipów, punkty, przenikanie broni.

    python -B swiat/test_walki2/testy/test_aktorow.py            # wszystkie testy
    python -B swiat/test_walki2/testy/test_aktorow.py -v

Pilnuje, żeby:
- każda klasa i każdy przeciwnik z tools/walka/dane_walki.json miał aktora, a każda jego umiejętność wpis w tabeli
  (klip albo jawne None = ruch proceduralny) — nowa umiejętność w danych bez wpisu = błąd, nie cicha dziura;
- każda akcja z AKCJE miała wpis, a blok — klip u klasy z tarczą;
- dane/<klucz>.json były kompletne: klatki 0…dl, szerokość wiersza = 6 × liczba kości, pętle domknięte, punkty;
- broń (miecz, tarcza, łuk, sztylet, kostur, maczuga, laska) nie wchodziła w głowę ani tułów w żadnej klatce
  KLIPÓW ZASTĘPCZYCH (przerobki.py); w klipach modeli z swiat/postacie/ to samo jest liczone i wypisywane
  (tych modeli ten prototyp nie zmienia — wynik idzie do raportu);
- (etap 8) Wojownik i Mag grali WŁASNE klipy modułów (bez klipów zastępczych), z chwilami z CHWILE modułów, każda
  chwila leżała ściśle wewnątrz swojego klipu; Wojownik miał dokładnie jedną tarczę (przedmiot modułu na lewej dłoni,
  D-071), a punkt Tarcza leżał na jej godle; punkt Bron/Pocisk Maga szedł za kryształem kostura w każdej klatce (także
  w upadku), a kapelusz i kostur siedziały na kościach HatPivot / StaffPivot i po upadku leżały na ziemi z dala od głowy
  i łapy; ręczna chwila uniku była klatką największego odskoku; klipy z „ruch_w_klipie” naprawdę przesuwały postać;
- (etap 9) cios wręcz Wojownika z bronią daleko z boku osi (miażdżący cios) był w „celowanie” z kątem 10–35°.
"""
import json
import math
import os
import sys
import unittest

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
KATALOG = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(KATALOG))
for _s in (KATALOG, REPO):
    if _s not in sys.path:
        sys.path.insert(0, _s)
import aktorzy as A  # noqa: E402
from geometria import Rig, punkt, punkty_probne, w_pudle  # noqa: E402

with open(os.path.join(REPO, "tools", "walka", "dane_walki.json"), encoding="utf-8") as _f:
    SILNIK = json.load(_f)

# broń: grupy akcesoriów (rig "grupy") albo kości z bryłami broni; ciało: kości, w które broń nie może wchodzić
BRON = {
    "wojownik": {"grupy": ["rycerz_miecz", "rycerz_tarcza"], "cialo": ["Head", "UpperTorso", "LowerTorso"]},
    "zwiadowca": {"grupy": ["zwiadowca_luk", "zwiadowca_sztylet"], "cialo": ["Head", "UpperTorso", "LowerTorso"]},
    "mag": {"grupy": ["kot_mag_kostur"], "cialo": ["Head", "UpperTorso", "LowerTorso"]},
    "lesny_troll": {"kosci": ["Maczuga"], "cialo": ["Glowa", "Tulow"]},
    "straznik_lasu": {"kosci": ["DlonL", "DlonP"], "cialo": ["Glowa"]},
    "muchomornik": {"kosci": ["Laska"], "cialo": ["Glowa", "Tulow"]},
}
MARGINES = 0.06       # studa: płytkie muśnięcie krawędzi bryły ciała nie liczy się jako przenikanie


def przenikanie(klucz, klip=None, krok=1):
    """Lista (klip, klatka, liczba punktów broni w ciele, kość ciała) dla aktora."""
    d = A.wczytaj(klucz)
    spec = BRON[klucz]
    r = Rig(d)
    indeks = r.indeks
    cialo = [(indeks[n], tuple(r.kosci[indeks[n] - 1][8:11])) for n in spec["cialo"] if n in indeks]
    grupy = [d["grupy"].index(g) for g in spec.get("grupy", []) if g in d["grupy"]]
    kosci_broni = {indeks[n] for n in spec.get("kosci", []) if n in indeks}
    bron = [c for c in d["czesci"] if c[14] in grupy or c[0] in kosci_broni]
    wynik = []
    for kl in d["klipy"]:
        if klip and kl["n"] != klip:
            continue
        for f in range(0, kl["dl"] + 1, krok):
            pozy = r.pozy(r.transformy(kl["n"], f))
            for i, rozmiar in cialo:
                ile = 0
                for c in bron:
                    for p in punkty_probne(r.czesc_cf(c, pozy), c[9:12]):
                        if w_pudle(p, pozy[i], rozmiar, MARGINES):
                            ile += 1
                if ile:
                    wynik.append((kl["n"], f, ile, r.kosci[i - 1][0]))
    return wynik


class TabelaKontraSilnik(unittest.TestCase):
    def test_kazda_klasa_i_przeciwnik_ma_aktora(self):
        for k in SILNIK["klasy"]:
            self.assertIn(k, A.PO_KLUCZU, "klasa %s bez aktora" % k)
            self.assertEqual(A.PO_KLUCZU[k]["rola"], "klasa")
        for p in SILNIK["przeciwnicy"]:
            self.assertIn(p["id"], A.PO_KLUCZU, "przeciwnik %s bez aktora" % p["id"])
            self.assertEqual(A.PO_KLUCZU[p["id"]]["rola"], "przeciwnik")

    def test_kazda_umiejetnosc_ma_wpis(self):
        for k, kl in SILNIK["klasy"].items():
            for u in kl["umiejetnosci"]:
                self.assertIn(u, A.PO_KLUCZU[k]["umiejetnosci"], "%s: umiejętność %s bez wpisu w tabeli aktorów" % (k, u))
        for p in SILNIK["przeciwnicy"]:
            for u in p["umiejetnosci"]:
                self.assertIn(u, A.PO_KLUCZU[p["id"]]["umiejetnosci"], "%s: umiejętność %s bez wpisu" % (p["id"], u))
        # i odwrotnie: tabela nie wymienia umiejętności, których silnik nie zna
        for w in A.AKTORZY:
            for u in w["umiejetnosci"]:
                self.assertIn(u, SILNIK["umiejetnosci"], "%s: nieznana umiejętność %s" % (w["klucz"], u))

    def test_kazda_akcja_ma_wpis_a_blok_klip_u_tarczy(self):
        for w in A.AKTORZY:
            for a in A.AKCJE:
                self.assertIn(a, w["klipy"], "%s: brak wpisu akcji %s" % (w["klucz"], a))
            for a in ("spoczynek", "atak", "trafienie", "upadek", "radosc"):
                self.assertTrue(w["klipy"][a], "%s: akcja %s musi mieć klip" % (w["klucz"], a))
        for k, kl in SILNIK["klasy"].items():
            if kl.get("tarcza"):
                self.assertTrue(A.PO_KLUCZU[k]["klipy"]["blok"], "%s nosi tarczę — blok musi mieć klip" % k)


class Dane(unittest.TestCase):
    def test_dane_kompletne(self):
        for w in A.AKTORZY:
            d = A.wczytaj(w["klucz"])
            nazwy = {k["n"]: k for k in d["klipy"]}
            for kl in list(w["klipy"].values()) + list(w["umiejetnosci"].values()):
                if kl:
                    self.assertIn(kl, nazwy, "%s: brak klipu %s" % (w["klucz"], kl))
            for k in d["klipy"]:
                self.assertEqual(len(k["klatki"]), k["dl"] + 1, "%s/%s: liczba klatek" % (w["klucz"], k["n"]))
                for wiersz in k["klatki"]:
                    self.assertEqual(len(wiersz), 6 * len(k["kosci"]))
                if k["petla"]:
                    a, b = k["klatki"][0], k["klatki"][-1]
                    roz = max(abs(x - y) for x, y in zip(a, b))
                    self.assertLess(roz, 0.02, "%s/%s: pętla nie domknięta (%.3f)" % (w["klucz"], k["n"], roz))
            self.assertEqual(sorted(p[0] for p in d["punkty"]), sorted(w["punkty"]))
            self.assertGreater(d["wymiary"]["wysokosc"], 1.0)
            self.assertLess(abs(d["wymiary"]["spod"]), 0.3, "%s: nie stoi na ziemi" % w["klucz"])

    def test_klipy_zastepcze_istnieja(self):
        for w in A.AKTORZY:
            nazwy = {k["n"] for k in A.wczytaj(w["klucz"])["klipy"]}
            for kl in w.get("zastepcze_klipy", []):
                self.assertIn(kl, nazwy)


class Bron(unittest.TestCase):
    def test_bron_nie_przechodzi_przez_glowe_ani_tulow_w_klipach_zastepczych(self):
        for klucz, spec in BRON.items():
            zast = set(A.PO_KLUCZU[klucz].get("zastepcze_klipy", []))
            for kl in sorted(zast):
                zle = przenikanie(klucz, kl)
                self.assertFalse(zle, "%s/%s: broń w ciele w klatkach %s" % (klucz, kl, zle[:6]))


def _punkt(r, d, nazwa, pozy):
    p = next(p for p in d["punkty"] if p[0] == nazwa)
    return punkt(pozy[p[1]], tuple(p[2:5]))


def _bryla(r, d, grupa, nazwa, pozy):
    gi = d["grupy"].index(grupa)
    c = next(c for c in d["czesci"] if c[14] == gi and c[2] == nazwa)
    return r.czesc_cf(c, pozy)[1]


class Bohaterowie(unittest.TestCase):
    """Etap 8: Wojownik i Mag na własnych klipach modułów rycerz.py / kot_mag.py."""

    def test_bez_klipow_zastepczych(self):
        for k in ("wojownik", "mag"):
            w = A.PO_KLUCZU[k]
            self.assertIsNone(w["przerobka"], "%s: szkice z przerobki.py nie są już potrzebne" % k)
            self.assertEqual(w["zastepcze_klipy"], [])

    def test_chwile_z_modulu_i_w_klipie(self):
        from swiat.postacie.roblox_postac import wczytaj_modul
        for k in ("wojownik", "mag"):
            w = A.PO_KLUCZU[k]
            d = A.wczytaj(k)
            dl = {c["n"]: c["dl"] / float(c["fps"]) for c in d["klipy"]}
            modul = wczytaj_modul(os.path.join(REPO, "swiat", "postacie", w["model"] + ".py"))
            for klip, klatka in modul.CHWILE.items():
                self.assertAlmostEqual(d["chwile"][klip], klatka / 30.0, places=3, msg="%s/%s: chwila ≠ CHWILE modułu" % (k, klip))
            # każdy klip ataku i umiejętności ma chwilę z modułu, a każda chwila leży w swoim klipie
            for klip in [w["klipy"]["atak"], w["klipy"]["krytyk"]] + list(w["umiejetnosci"].values()):
                self.assertIn(klip, modul.CHWILE, "%s/%s: brak chwili w CHWILE modułu" % (k, klip))
            for klip, s in d["chwile"].items():
                self.assertTrue(0 < s < dl[klip], "%s/%s: chwila %.3f nie leży wewnątrz klipu (%.3f s)" % (k, klip, s, dl[klip]))

    def test_chwila_uniku_w_najwiekszym_odskoku(self):
        # ręczna chwila „unik” (aktorzy.py) = klatka największego odskoku bioder w poziomie — odtwarzacz kładzie ją
        # w chwili trafienia; gdy moduł zmieni klip uniku, ta liczba ma się zmienić razem z nim
        for k in ("wojownik", "mag"):
            d = A.wczytaj(k)
            r = Rig(d)
            lt = r.indeks["LowerTorso"]
            spocz = r.pozy()[lt][1]
            kl = r.klipy["unik"]
            odl = [math.hypot(r.pozy(r.transformy("unik", f))[lt][1][0] - spocz[0],
                              r.pozy(r.transformy("unik", f))[lt][1][2] - spocz[2]) for f in range(kl["dl"] + 1)]
            szczyt = max(range(len(odl)), key=lambda f: odl[f])
            f = d["chwile"]["unik"] * kl["fps"]
            self.assertLessEqual(abs(f - szczyt), 1.01, "%s: chwila uniku kl. %.1f, największy odskok kl. %d" % (k, f, szczyt))
            self.assertGreater(odl[szczyt], 1.0, "%s: unik bez odskoku (%.2f studa)" % (k, odl[szczyt]))

    def test_kapelusz_i_kostur_maga_leza_na_ziemi_po_upadku(self):
        # ostatnia klatka upadku (odtwarzacz ją trzyma): kapelusz i kostur leżą na ziemi, z dala od łapy i głowy
        from geometria import narozniki
        d = A.wczytaj("mag")
        r = Rig(d)
        pozy = r.pozy(r.transformy("upadek", r.klipy["upadek"]["dl"]))
        for grupa, kosc, odstep in (("kot_mag_kapelusz", "Head", 1.0), ("kot_mag_kostur", "RightHand", 1.5)):
            gi = d["grupy"].index(grupa)
            rogi = [q for c in d["czesci"] if c[14] == gi for q in narozniki(r.czesc_cf(c, pozy), c[9:12])]
            spod = min(q[1] for q in rogi)
            sr = [sum(q[i] for q in rogi) / len(rogi) for i in range(3)]
            self.assertLess(abs(spod), 0.05, "%s po upadku nie leży na ziemi (spód %.2f)" % (grupa, spod))
            od_kosci = math.dist(sr, pozy[r.indeks[kosc]][1])
            self.assertGreater(od_kosci, odstep, "%s po upadku %.2f studa od %s — nie spadł" % (grupa, od_kosci, kosc))

    def test_jedna_tarcza_wojownika_i_punkt_na_godle(self):
        d = A.wczytaj("wojownik")
        r = Rig(d)
        self.assertEqual(d["grupy"].count("rycerz_tarcza"), 1, "D-071: dokładnie jedna tarcza")
        gi = d["grupy"].index("rycerz_tarcza")
        kosci = {d["kosci"][c[0] - 1][0] for c in d["czesci"] if c[14] == gi}
        self.assertEqual(kosci, {"LeftHand"}, "tarcza modułu siedzi na LeftGripAttachment (kość LeftHand)")
        self.assertNotIn("TarczaAttachment", [z[0] for z in d["zaczepy"]], "dawna tarcza prototypu wróciła")
        kl = next(c for c in d["klipy"] if c["n"] == "blok")
        for f in range(kl["dl"] + 1):
            pozy = r.pozy(r.transformy("blok", f))
            odl = math.dist(_punkt(r, d, "Tarcza", pozy), _bryla(r, d, "rycerz_tarcza", "Godlo", pozy))
            self.assertLess(odl, 0.1, "blok kl. %d: punkt Tarcza %.2f studa od godła tarczy" % (f, odl))
        # w chwili ciosu w tarczę godło jest przed Rycerzem (przód rigu = −Z), na wysokości tułowia
        pozy = r.pozy(r.transformy("blok", int(round(d["chwile"]["blok"] * 30))))
        q = _punkt(r, d, "Tarcza", pozy)
        self.assertGreater(-q[2], 1.0)
        self.assertTrue(1.5 < q[1] < 4.5, "tarcza na wysokości %.2f" % q[1])
        self.assertNotIn("rycerz_tarcza", A.wczytaj("mag")["grupy"])

    def test_krysztal_maga_idzie_za_kosturem_i_kosci_nosne(self):
        d = A.wczytaj("mag")
        r = Rig(d)
        kosci = [k[0] for k in d["kosci"]]
        for grupa, kosc in (("kot_mag_kapelusz", "HatPivot"), ("kot_mag_kostur", "StaffPivot")):
            gi = d["grupy"].index(grupa)
            self.assertEqual({kosci[c[0] - 1] for c in d["czesci"] if c[14] == gi}, {kosc},
                             "%s ma siedzieć na kości %s (spada w upadku)" % (grupa, kosc))
        for nazwa in ("Bron", "Pocisk"):
            p = next(p for p in d["punkty"] if p[0] == nazwa)
            self.assertEqual(kosci[p[1] - 1], "StaffPivot", "punkt %s Maga ma iść za kosturem" % nazwa)
        for kl in d["klipy"]:
            for f in range(0, kl["dl"] + 1, 2):
                pozy = r.pozy(r.transformy(kl["n"], f))
                odl = math.dist(_punkt(r, d, "Pocisk", pozy), _bryla(r, d, "kot_mag_kostur", "Krysztal gora", pozy))
                self.assertLess(odl, 0.35, "%s kl. %d: punkt Pocisk %.2f studa od kryształu" % (kl["n"], f, odl))

    def test_punkt_w_chwili_trafienia_przed_aktorem(self):
        # punkt broni (Wojownik) i wylot pocisku (Mag) w chwili trafienia / wypuszczenia: przed aktorem, nad ziemią
        for k, nazwa in (("wojownik", "Bron"), ("mag", "Pocisk")):
            w = A.PO_KLUCZU[k]
            d = A.wczytaj(k)
            r = Rig(d)
            for akcja, klip in list(w["umiejetnosci"].items()) + [("atak", w["klipy"]["atak"])]:
                if akcja in ("kamienna_skora", "bariera"):
                    continue                                     # na siebie: bez trafienia
                f = int(round(d["chwile"][klip] * 30))
                q = _punkt(r, d, nazwa, r.pozy(r.transformy(klip, f)))
                self.assertGreater(-q[2], 2.0, "%s/%s: punkt %s %.2f studa przed aktorem" % (k, klip, nazwa, -q[2]))
                self.assertTrue(1.0 < q[1] < 4.0, "%s/%s: punkt %s na wysokości %.2f" % (k, klip, nazwa, q[1]))

    def test_celowanie_ciosu_z_boku(self):
        # etap 9 (Studio): klinga miażdżącego ciosu spadała 1,4–3,3 studa w prawo od osi i mijała wąskie cele — klip
        # ciosu wręcz Wojownika z punktem Bron ponad 1,5 studa z boku w chwili trafienia musi być w „celowanie”, a kąt
        # obrotu (atan(bok / przód), liczy zbuduj.py) ma być rozsądny: 10–35°
        w = A.PO_KLUCZU["wojownik"]
        d = A.wczytaj("wojownik")
        r = Rig(d)
        for klip in [w["klipy"]["atak"], "ciecie", "miazdzacy_cios"]:
            f = int(round(d["chwile"][klip] * 30))
            q = _punkt(r, d, "Bron", r.pozy(r.transformy(klip, f)))
            kat = math.degrees(math.atan2(q[0], -q[2]))
            if klip in w.get("celowanie", []):
                self.assertTrue(10 < abs(kat) < 35, "%s: kąt celowania %.1f°" % (klip, kat))
            else:
                self.assertLess(abs(q[0]), 1.5, "%s: broń %.2f studa z boku osi, a klipu nie ma w „celowanie”" % (klip, q[0]))
        self.assertIn("miazdzacy_cios", w.get("celowanie", []))

    def test_ruch_w_klipie_naprawde_rusza_postac(self):
        # flaga „ruch_w_klipie” wyłącza ruch proceduralny odtwarzacza — klip musi więc sam przesuwać biodra
        for w in A.AKTORZY:
            if not w.get("ruch_w_klipie"):
                continue
            d = A.wczytaj(w["klucz"])
            r = Rig(d)
            lt = r.indeks["LowerTorso"]
            for klip in w["ruch_w_klipie"]:
                kl = r.klipy[klip]
                j = kl["kosci"].index(lt)
                maks = max(max(math.hypot(x[j * 6], x[j * 6 + 2]), abs(x[j * 6 + 1])) for x in kl["klatki"])
                self.assertGreater(maks, 0.1, "%s/%s: klip nie przesuwa postaci (%.2f studa)" % (w["klucz"], klip, maks))


class KotyKlasWGrze(unittest.TestCase):
    """D-207 (1.12.2026, etap 2): aktorzy GRY (aktorzy.AKTORZY_GRY — tabela, szablony i dane w Studio) to koty dla
    wszystkich trzech klas: szkielet Kota-Maga (te same kości, rodzice i stawy co dane/mag.json — na nim walka
    przenosi bryły rasy gracza), własne klipy umiejętności z kluczem w każdej klatce, punkty na broni; ludzcy aktorzy
    Rycerza i Zwiadowcy zostają w AKTORZY jako dane odniesienia innych pakietów."""
    KOT_BRON = {"wojownik": "kij_z_kamieniem_kot", "zwiadowca": "proca_kot", "mag": "kot_mag_kostur"}

    def test_klasy_gry_to_koty_na_szkielecie_maga(self):
        mag = A.wczytaj("mag")
        for k in SILNIK["klasy"]:
            w = A.PO_KLUCZU_GRY[k]
            d = A.wczytaj_wpis(w)
            self.assertIn(w["model"], ("kot_mag", "kot_wojownik", "kot_zwiadowca"), k)
            self.assertEqual([x[:3] for x in d["kosci"]], [x[:3] for x in mag["kosci"]], "%s: inny szkielet niż Kot-Mag" % k)
            self.assertIn("Tail", [x[0] for x in d["kosci"]])
            self.assertIn(self.KOT_BRON[k], d["grupy"], "%s: brak broni szablonu" % k)
        self.assertEqual([w["klucz"] for w in A.AKTORZY_GRY], [w["klucz"] for w in A.AKTORZY], "kolejność tabeli gry")

    def test_ludzcy_aktorzy_zostaja_poza_gra(self):
        for k, model in (("wojownik", "rycerz"), ("zwiadowca", "zwiadowca")):
            self.assertEqual(A.PO_KLUCZU[k]["model"], model)
            self.assertTrue(os.path.isfile(os.path.join(KATALOG, "dane", k + ".json")))
            self.assertNotEqual(A.PO_KLUCZU_GRY[k]["model"], model, "%s: ludzki aktor w grze" % k)

    def test_umiejetnosci_i_akcje_maja_klipy_kota(self):
        for k in ("wojownik", "zwiadowca"):
            w = A.PO_KLUCZU_GRY[k]
            d = A.wczytaj_wpis(w)
            nazwy = {x["n"]: x for x in d["klipy"]}
            self.assertTrue(d["zrodlo_probek"].startswith("kod"), "%s: próbki %s" % (k, d["zrodlo_probek"]))
            for u in SILNIK["klasy"][k]["umiejetnosci"]:
                self.assertTrue(w["umiejetnosci"].get(u), "%s: umiejętność %s bez klipu kota" % (k, u))
            for kl in list(w["klipy"].values()) + list(w["umiejetnosci"].values()) + w["ruch_w_klipie"]:
                if kl:
                    self.assertIn(kl, nazwy, "%s: brak klipu %s" % (k, kl))
            for a in A.AKCJE:
                self.assertIn(a, w["klipy"], "%s: akcja %s bez wpisu" % (k, a))
            self.assertNotIn("Tarcza", [p[0] for p in d["punkty"]], "%s: kot bez tarczy nie ma punktu Tarcza" % k)
            for klip, s in d["chwile"].items():
                kl = nazwy[klip]
                self.assertTrue(0 < s < kl["dl"] / float(kl["fps"]), "%s/%s: chwila %.3f poza klipem" % (k, klip, s))
            for kl in d["klipy"]:
                self.assertEqual(len(kl["klatki"]), kl["dl"] + 1, "%s/%s: klatki" % (k, kl["n"]))

    def test_punkt_bron_na_broni_w_kazdej_klatce(self):
        """Bron leży w bryłach broni (kamień kija, widełki procy) we wszystkich klatkach, także gdy broń wypada."""
        for k in ("wojownik", "zwiadowca"):
            d = A.wczytaj_wpis(A.PO_KLUCZU_GRY[k])
            r = Rig(d)
            g = d["grupy"].index(self.KOT_BRON[k])
            bron = [c for c in d["czesci"] if c[14] == g]
            pb = next(p for p in d["punkty"] if p[0] == "Bron")
            for kl in d["klipy"]:
                for f in range(0, kl["dl"] + 1, 3):
                    pozy = r.pozy(r.transformy(kl["n"], f))
                    p = punkt(pozy[pb[1]], tuple(pb[2:5]))
                    odl = min(math.dist(p, punkt(r.czesc_cf(c, pozy), (0, 0, 0))) for c in bron)
                    # proca: punkt w środku widełek, między ramionami (najbliższy środek bryły ok. 0,5 studa)
                    self.assertLess(odl, 0.45 if k == "wojownik" else 0.6,
                                    "%s/%s kl. %d: punkt Bron %.2f studa od broni" % (k, kl["n"], f, odl))

    def test_bron_kota_nie_wchodzi_w_glowe(self):
        """Broń kota (kij, proca) nie wchodzi w klocek głowy w żadnej klatce (kontrola na ciałach ras:
        python -B swiat/postacie/kot_wojownik.py --kontrola --rasy czlowiek,elf)."""
        for k in ("wojownik", "zwiadowca"):
            d = A.wczytaj_wpis(A.PO_KLUCZU_GRY[k])
            r = Rig(d)
            glowa = r.indeks["Head"]
            rozmiar = tuple(r.kosci[glowa - 1][8:11])
            g = d["grupy"].index(self.KOT_BRON[k])
            bron = [c for c in d["czesci"] if c[14] == g]
            zle = []
            # klipy łuku (D-222) gra kot z łukiem w lewej łapie, bez procy — łuk sprawdza test_klipy_luku
            luk = {v for a, v in (A.PO_KLUCZU_GRY[k].get("bronie") or {}).get("luk", {}).items() if a != "punkty"}
            for kl in d["klipy"]:
                if kl["n"] in luk:
                    continue
                for f in range(kl["dl"] + 1):
                    pozy = r.pozy(r.transformy(kl["n"], f))
                    if any(w_pudle(p, pozy[glowa], rozmiar, MARGINES) for c in bron
                           for p in punkty_probne(r.czesc_cf(c, pozy), c[9:12])):
                        zle.append((kl["n"], f))
            self.assertEqual(zle, [], "%s: broń w głowie: %s" % (k, zle[:8]))


class KlipyWedlugBroni(unittest.TestCase):
    """D-222 (2.12.2026): klipy ataku według rodzaju broni w łapie (swiat/postacie/kot_bronie.py)."""

    def test_tabela_rodzajow(self):
        from swiat.postacie import kot_bronie as KB
        self.assertEqual(KB.sprawdz(), [])
        for k in ("wojownik", "zwiadowca"):
            w = A.PO_KLUCZU_GRY[k]
            d = A.wczytaj_wpis(w)
            nazwy = {kl["n"] for kl in d["klipy"]}
            for rodzaj, r in w["bronie"].items():
                self.assertIn(rodzaj, KB.RODZAJE, "%s: nieznany rodzaj %s" % (k, rodzaj))
                for akcja, kl in r.items():
                    if akcja == "punkty":
                        for _p, cel in kl.items():
                            self.assertIn(cel, [p[0] for p in d["punkty"]], "%s/%s: brak punktu %s" % (k, rodzaj, cel))
                        continue
                    self.assertTrue(akcja in A.AKCJE or akcja in w["umiejetnosci"], "%s/%s: akcja %s" % (k, rodzaj, akcja))
                    self.assertIn(kl, nazwy, "%s/%s: brak klipu %s" % (k, rodzaj, kl))
                    if akcja in ("atak", "krytyk") or akcja in w["umiejetnosci"]:
                        self.assertIn(kl, d["chwile"], "%s/%s: klip %s bez chwili trafienia" % (k, rodzaj, kl))
        # każdy rodzaj broni, który kot klasy może dostać, ma ruch: startowa klasy i bronie puli tej klasy
        for b, r in KB.BRONIE.items():
            klasa = "wojownik" if b.startswith("kot_rycerz") or b in ("kij_z_kamieniem", "StarterClub") else \
                "zwiadowca" if b.startswith("zwiad_") or b in ("proca", "StarterSlingshot") else None
            if klasa and r not in ("miecz", "sztylet") and r != KB.STARTOWE[klasa]:
                self.assertIn(r, A.PO_KLUCZU_GRY[klasa]["bronie"], "%s (%s): brak klipów rodzaju %s" % (b, klasa, r))

    def test_rodzaje_bez_wlasnych_klipow(self):
        """3.12.2026 (pełna lista rodzajów broni strony Karola, pytanie 154): każdy rodzaj ma ruch (kot_bronie.RUCH);
        rodzaj bez własnych klipów dostaje w tabeli aktora wpis swojego ruchu (szabla = miecz, różdżka = kostur…);
        każda broń setów (bronie_setow.py) gra ruch, który aktor jej klasy zna (Mag — zawsze czar)."""
        from swiat.postacie import bronie_setow as BS
        from swiat.postacie import kot_bronie as KB
        # pod nazwą pakietu: zwykłe „import zbuduj” w jednym procesie z test_strojow.py brało zbuduj.py przymierzalni
        from swiat.test_walki2 import zbuduj as Z
        for r in KB.RODZAJE:
            self.assertIn(KB.ruch(r), KB.RODZAJE, r)
            self.assertEqual(KB.ruch(KB.ruch(r)), KB.ruch(r), r)
        for w in A.AKTORZY_KOTY:
            b = Z.bronie_aktora(w)
            for r in KB.RODZAJE:
                if KB.ruch(r) in (w.get("bronie") or {}):
                    self.assertEqual(b[r], w["bronie"][KB.ruch(r)], (w["klucz"], r))
        self.assertEqual(Z.rodzaje_broni()["strzelane"], {"proca": True, "luk": True})
        domyslne = {"wojownik": "miecz", "zwiadowca": "sztylet"}         # ruch domyślnego „atak” aktora klasy
        sety = BS.bronie_do_gry()
        self.assertTrue(sety)
        for s in sety:
            self.assertEqual(KB.rodzaj(s["id"], s["nazwa"], s["chwyt"], s["klasa"]), s["rodzaj"], s["id"])
            ruch = KB.ruch(s["rodzaj"])
            if s["klasa"] == "mag":
                self.assertEqual(ruch, "kostur", s["id"])
            else:
                self.assertTrue(ruch == domyslne[s["klasa"]] or ruch in A.PO_KLUCZU_GRY[s["klasa"]]["bronie"],
                                "%s: ruch %s bez klipów aktora %s" % (s["id"], ruch, s["klasa"]))

    def test_klipy_luku(self):
        """Łuk od kowala w lewej łapie (bez procy) nie wchodzi w ciało kota w spoczynku, chodzie i strzale; postawa
        łucznika v2 (3.12.2026): w chwili wypuszczenia łuk stoi (oś ≤ 30° od pionu), lico do celu."""
        from swiat.postacie import kot_walka as KW
        from swiat.postacie import kot_zwiadowca as KZ
        odn = KZ.odniesienie()
        cialo = tuple(n for n in KW.CIALO_BRONI if n not in ("LeftUpperArm", "LeftLowerArm", "LeftHand"))
        p = KW.z_lukiem(KW.na_rasie("czlowiek", "zwiadowca", odn))
        wynik = KW.kontrola(p, klipy_=["idle_luk", "chod_luk", "atak_luk", "strzal_luk"], cialo_broni=cialo,
                            margines=0.07)
        self.assertEqual({k: v for k, v in wynik.items() if v}, {})
        kl = {k.nazwa: k for k in odn.klipy}
        for nazwa in ("atak_luk", "strzal_luk"):
            os_, przod, _n = KW.os_luku(odn, kl[nazwa], KZ.CHWILE[nazwa])
            # postawa v3 (runda 2): łuk pochylony górą do celu (LUK_V3 alfa ok. 28°, odchylony na zewnątrz ok. 12°,
            # przy puszczeniu drga o 5° więcej) — oś ≤ 40° od pionu, lico do celu w ±40°
            self.assertGreater(os_[1], math.cos(math.radians(40)), "%s: łuk nie stoi %s" % (nazwa, os_))
            self.assertGreater(przod[2], math.cos(math.radians(40)), "%s: lico łuku nie do celu %s" % (nazwa, przod))

    def test_klipy_luku_w_danych_gry(self):
        """Dane gry (aktorzy.py wczytuje moduł kota osobno) mają te same klipy łuku co swiat.postacie.kot_zwiadowca.
        Do 22.12.2026 uderzenie_z_gory_luk i skupienie_luk szły do gry z lewą łapą bez łuku."""
        from swiat.postacie import kot_zwiadowca as KZ
        from swiat.postacie.roblox_postac import postacie_z_modulu
        modul = {k.nazwa: k for k in KZ.odniesienie().klipy}
        osobno = {k.nazwa: k for k in postacie_z_modulu(os.path.join(REPO, "swiat", "postacie",
                                                                 "kot_zwiadowca.py"))[0].klipy}
        for nazwa in KZ.WARIANTY_LUKU:
            a, b = modul[nazwa + "_luk"], osobno[nazwa + "_luk"]
            self.assertEqual(a.kanaly, b.kanaly, nazwa)

    def test_postawa_lucznika(self):
        """Postawa łucznika v2 (3.12.2026, Karol: „postawa strzały jest do zmiany… ręka, która trzyma łuk, jest
        zbugowana”): pięść na majdanie (środek chwytu łuku w łapce); w spoczynku i chodzie (od 25.12.2026 poza gotowości,
        łuk widać z kamery walki) kot stoi bokiem, łuk przed nim po stronie kamery na wysokości piersi; w naciągu
        kot stoi bokiem, łuk daleko przed piersią, prawa łapa na linii strzału za łukiem, strzała równoległa do celu
        (≤ 10°), cięciwa i strzała co najmniej +0,05 od ciała w naciągu; strzała startuje z łuku (PociskLuk)."""
        from swiat.postacie import bronie_gladkie as BG
        from swiat.postacie import chwyty as CH
        from swiat.postacie import kot_walka as KW
        from swiat.postacie import kot_zwiadowca as KZ
        from swiat.postacie import pula_wojownika as PW
        from swiat.test_walki2 import cieciwa as C
        import numpy as np
        KM = KW.KM
        # pięść na majdanie (runda 2: obejmuje tył majdanu — łuk najwyżej 0,1 od środka łapki)
        self.assertLessEqual(math.sqrt(sum(v * v for v in CH.KOREKTY_KOTA["luk"][1])), 0.1, "pięść nie na majdanie")
        odn = KZ.odniesienie()
        kl = {k.nazwa: k for k in odn.klipy}
        g = KW.chwyt_luku_w_dloni(odn)

        def stan(nazwa, f):
            W = KM._fk(odn, KM._poza_klatki(odn, kl[nazwa], f))
            R, t = W["LeftHand"]
            chwyt = tuple(t[i] + KM.razy_wektor(R, g)[i] for i in range(3))
            return chwyt, W
        for nazwa in ("idle_luk", "chod_luk"):
            for f in range(kl[nazwa].dlugosc + 1):
                c, W = stan(nazwa, f)
                self.assertLess(c[0], -0.5, "%s kl. %d: łuk nie po stronie kamery walki %s" % (nazwa, f, c))
                self.assertGreater(c[2], 0.9, "%s kl. %d: łuk nie przed kotem %s" % (nazwa, f, c))
                self.assertTrue(1.2 < c[1] < 1.9, "%s kl. %d: łuk nie na wysokości piersi %s" % (nazwa, f, c))
        p = KZ.odniesienie()
        p.zalozone = []
        p._bryly = None
        br = [b for b in KM._bryly(p) if b["zrodlo"] == "cialo" and not b["n"].startswith("Was")]
        cc = C.cieciwa_broni("bagno_luk_rechotka")
        zaczep, pos, ob = BG.korekta("bagno_luk_rechotka")
        Rs, ts = PW._rama_korekty(p, zaczep, pos, ob)

        def rama(W):
            R, t = W["LeftHand"]
            return R @ Rs, R @ ts + t
        T = np.linspace(0.03, 0.97, 24)[:, None]
        pam = {}
        k = C.KLATKI["atak_luk"]
        for f in range(0, k["puszcza"]):
            st = C.stan(p, rama, cc, "atak_luk", f, pam)
            if f < k["siega"]:
                continue
            W = C.KW_fk(p, kl["atak_luk"], f)
            c, _W = stan("atak_luk", f)
            self.assertLess(c[0], -0.4, "kl. %d: łuk nie przed piersią kota stojącego bokiem %s" % (f, c))
            self.assertGreater(c[2], 0.9, "kl. %d: łuk nie daleko ku celowi %s" % (f, c))
            nock, kier = st["strzala"]
            self.assertLess(math.degrees(math.acos(kier[2])), 10.0, "kl. %d: strzała nie równolegle do celu" % f)
            self.assertLess(nock[2], c[2] - 1.0, "kl. %d: łapa nie za łukiem na linii strzału" % f)
            pkt = np.vstack([st["gora"] + (st["naciag"] - st["gora"]) * T, st["dol"] + (st["naciag"] - st["dol"]) * T,
                             nock + kier[None, :] * np.linspace(0.05, 1.9, 24)[:, None]])
            # przy nocku (≤ 0,45) cięciwa i strzała wchodzą w łapkę na cięciwie tuż przy nadgarstku — bez jej
            # przedramienia (jak cieciwa.kontrola)
            blisko = np.linalg.norm(pkt - nock[None, :], axis=1) < 0.45
            for b in br:
                if b["kosc"] in ("RightHand", "LeftHand"):
                    continue
                Rk, tk = W[b["kosc"]]
                P_ = pkt[~blisko] if b["kosc"] == "RightLowerArm" else pkt
                od = float(PW._odleglosc(b, (P_ - tk) @ Rk).min())
                # przytrzymanie z drżeniem (kl. 13–17): łapa drga o ±2,5° — cięciwa ociera dolny brzeg głowy (+0,02)
                # przedramiona (oś strzały tuż za pięścią na łuku, łapka na cięciwie): oś ≥ 0,04 — powierzchnie mierzy
                # cieciwa.kontrola (kontrola.txt)
                self.assertGreater(od, 0.015 if b["kosc"] == "Head" else (0.04 if b["kosc"].endswith("LowerArm") else 0.05),
                                   "kl. %d: cięciwa albo strzała w %s (%.3f)" % (f, b["n"], od))
        # PociskLuk = środek chwytu łuku + 0,5 wzdłuż lica (dane w układzie rigu Roblox)
        w = A.PO_KLUCZU_GRY["zwiadowca"]
        self.assertEqual(w["punkty"]["PociskLuk"], A.punkt_luku())
        d = A.wczytaj_wpis(w)
        self.assertIn("PociskLuk", [p[0] for p in d["punkty"]])

    def test_jeden_chwyt_lukow(self):
        """D-345 (Paweł 24.12.2026: „zwrócić uwagę na trzymanie łuku”): każdy łuk gry ma ten sam chwyt modelu
        (chwyty.LUK_W_LAPIE) — katalogi, dane łuków puli, generatory i tabela walki; łuk stoi: spoczynek i chód ≤ 18° od
        pionu, naciąg ≤ 12°, cięciwa od strony kota."""
        import glob
        import zbuduj as Z
        from swiat.postacie import bronie_ikony_v4_luki_kostury as LK
        from swiat.postacie import chwyty as CH
        from swiat.postacie import kot_walka as KW
        from swiat.postacie import kot_zwiadowca as KZ
        from swiat.postacie import pula_wojownika as PW
        import numpy as np
        wzor = (CH.LUK_W_LAPIE[0], tuple(CH.LUK_W_LAPIE[1]), tuple(CH.LUK_W_LAPIE[2]))
        krotka = lambda k: (k["zaczep"], tuple(k["pos"]), tuple(k["rot"]))  # noqa: E731
        ile = 0
        for s in glob.glob(os.path.join(REPO, "swiat", "postacie", "bronie_*_sklep.json")):
            with open(s, encoding="utf-8") as f:
                for w in json.load(f)["przedmioty"]:
                    if w.get("rodzaj") == "luk" and w.get("kot"):
                        self.assertEqual(krotka(w["kot"]), wzor, "%s: %s" % (os.path.basename(s), w["id"]))
                        ile += 1
        with open(os.path.join(REPO, "swiat", "postacie", "wynik", "bronie_klas", "ekwipunek.json"), encoding="utf-8") as f:
            for w in json.load(f)["przedmioty"]:
                for c in w["czesci"]:
                    if c.get("chwyt") == "luk":
                        self.assertEqual(krotka(c), wzor, w["id"])
                        ile += 1
        self.assertGreaterEqual(ile, 29)
        self.assertEqual(krotka(dict(Z.CHWYT_WALKI["luk"], zaczep=wzor[0])), wzor)
        self.assertEqual(krotka(LK.CHWYT_LUKU), wzor)
        self.assertEqual(PW.KOREKTY_CHWYTU["luk"], wzor)
        odn = KZ.odniesienie()
        Rs, ts = PW._rama_korekty(odn, *wzor)
        kl = {k.nazwa: k for k in odn.klipy}
        for nazwa, klatki, prog in (("idle_luk", range(0, 61, 5), 18), ("chod_luk", range(21), 18),
                                    ("atak_luk", range(8, 18), 12), ("strzal_luk", range(11, 27), 12)):
            for f in klatki:
                W = KW.KM._fk(odn, KW.KM._poza_klatki(odn, kl[nazwa], f))
                R, t = (np.asarray(v) for v in W["LeftHand"])
                B, g = R @ np.asarray(Rs), R @ np.asarray(ts) + t
                self.assertLess(math.degrees(math.acos(min(1.0, B[1, 1]))), prog, "%s kl. %d: łuk nie stoi" % (nazwa, f))
                if prog == 18:
                    self.assertGreater(float(B[0, 2] * g[0] + B[2, 2] * g[2]), 0.0, "%s kl. %d: cięciwa nie od strony kota"
                                       % (nazwa, f))


class BlokTarcza(unittest.TestCase):
    """25.12.2026 (D-342, D-345): aktor z tarczą w łapie gra „blok_tarcza”, bez tarczy dalej „blok” (parada bronią)."""

    @staticmethod
    def _klip(wpis, akcja, tarcza):
        """Wybór klipu jak Aktor:maKlip (zrodla/Aktorzy.luau): z tarczą najpierw „tarcza”, potem zwykłe klipy."""
        return ((wpis.get("tarcza") or {}).get(akcja) if tarcza else None) or wpis["klipy"].get(akcja)

    def test_z_tarcza_blok_tarcza_bez_tarczy_blok(self):
        import re
        # zbuduj.py dopisuje do sys.path katalogi z innym „zbuduj” (przymierzalnia) — po teście ścieżki wracają
        self.addCleanup(sys.path.__setitem__, slice(None), list(sys.path))
        from swiat.test_walki2 import zbuduj as Z
        w = A.PO_KLUCZU_GRY["wojownik"]
        d = A.wczytaj_wpis(w)
        self.assertEqual(self._klip(w, "blok", True), "blok_tarcza")
        self.assertEqual(self._klip(w, "blok", False), "blok")
        for akcja in A.AKCJE:                          # tarcza zmienia tylko blok
            if akcja != "blok":
                self.assertEqual(self._klip(w, akcja, True), w["klipy"][akcja], akcja)
        kl = {k["n"]: k for k in d["klipy"]}
        self.assertEqual((kl["blok_tarcza"]["dl"], kl["blok_tarcza"]["fps"]), (kl["blok"]["dl"], kl["blok"]["fps"]))
        self.assertEqual(d["chwile"]["blok_tarcza"], d["chwile"]["blok"], "cios w tarczę w innej chwili niż w broń")
        self.assertIn("blok_tarcza", w["ruch_w_klipie"])
        self.assertEqual(kl["blok_tarcza"]["klatki"][0], kl["blok"]["klatki"][0], "początek w pozie spoczynku")
        # tabela gry i wybór w Aktorzy.luau: klipyTarczy tylko przy atrybucie TarczaKowala, przed klipem rodzaju broni
        moduly = dict(Z.moduly_danych()[0])
        self.assertIn("Moduly/DaneAktorow/wojownik/blok_tarcza", moduly)
        self.assertRegex(moduly["Moduly/TabelaAktorow"], r'klipyTarczy\W+blok\W+"blok_tarcza"')
        with open(os.path.join(KATALOG, "zrodla", "Aktorzy.luau"), encoding="utf-8") as f:
            luau = f.read()
        f_klip = re.search(r"function Aktor:maKlip.*?\nend\n", luau, re.S).group(0)
        self.assertLess(0, f_klip.index("klipyTarczy"))
        self.assertLess(f_klip.index('GetAttribute("TarczaKowala")'), f_klip.index("return Aktorzy.klip("))
        self.assertRegex(luau, r'if tarcza then\s+maTarcze = true\s+model:SetAttribute\("TarczaKowala", id\)')

    def test_tarcza_licem_do_przeciwnika_i_bez_skokow(self):
        """Każda tarcza z katalogów gry w klatkach 6–15 patrzy na przeciwnika (≤ 25°), a łapy nie ruszają się szybciej
        niż w dotychczasowym bloku. Wyjątek: tarcza Lionheart ma chwyt obrócony o 50° (tarcze_gra.POCHYLENIE_W_LAPIE,
        lew patrzy do przodu w spoczynku), więc w bloku stoi bokiem: ok. 60° (w dawnym „blok” 94°)."""
        import glob
        import numpy as np
        from swiat.postacie import kot_wojownik as W
        from swiat.postacie.biblioteka.postac import macierz_obrotu
        KM, p = W.KM, W.odniesienie()
        kl = {k.nazwa: k for k in p.klipy}
        poza = {n: [KM._fk(p, KM._poza_klatki(p, kl[n], f)) for f in range(kl[n].dlugosc + 1)] for n in ("blok", "blok_tarcza")}
        tarcze = []
        for s in glob.glob(os.path.join(REPO, "swiat", "postacie", "bronie_*_sklep.json")):
            with open(s, encoding="utf-8") as plik:
                tarcze += [w for w in json.load(plik)["przedmioty"] if w.get("slot") == "OffHand" and w.get("kot")]
        self.assertGreater(len(tarcze), 20)
        for w in tarcze:
            kot = w["kot"]
            lico = (np.array(macierz_obrotu(*p.zaczepy[kot["zaczep"]]["r"])) @ np.array(macierz_obrotu(*kot["rot"])))[:, 2]
            for f in range(6, 16):
                z = float((np.array(poza["blok_tarcza"][f]["LeftHand"][0]) @ lico)[2])
                prog = 62 if w["id"] == "lionheart_tarcza" else 25
                self.assertGreater(z, math.cos(math.radians(prog)), "%s kl. %d: lico %.0f° od przeciwnika"
                                   % (w["id"], f, math.degrees(math.acos(z))))
        ruch = {n: max(math.dist(a[k][1], b[k][1]) for a, b in zip(q, q[1:]) for k in ("LeftHand", "RightHand"))
                for n, q in poza.items()}
        self.assertLessEqual(ruch["blok_tarcza"], ruch["blok"])


class CieciwaLuku(unittest.TestCase):
    """Cięciwa łuku za łapą (3.12.2026): liczby gry (zrodla/CieciwaLuku.luau) = liczby planszy (cieciwa.py) = klatki
    klipów łuku Kota-Zwiadowcy; każdy łuk gry ma cięciwę poza siatką (końce na łęczysku, środek na wysokości chwytu)."""

    def test_liczby_gry_i_planszy(self):
        import re
        from swiat.test_walki2 import cieciwa as C
        from swiat.postacie import kot_zwiadowca as KZ
        with open(os.path.join(KATALOG, "zrodla", "CieciwaLuku.luau"), encoding="utf-8") as f:
            lu = f.read()
        for klip, k in C.KLATKI.items():
            m = re.search(r"%s = \{ siega = (\d+), naciag = (\d+), puszcza = (\d+) \}" % klip, lu)
            self.assertIsNotNone(m, klip)
            self.assertEqual(tuple(int(x) for x in m.groups()), (k["siega"], k["naciag"], k["puszcza"]), klip)
            self.assertEqual(KZ.CHWILE[klip], k["puszcza"], "%s: puszczenie ≠ chwila klipu" % klip)
        for nazwa in ("RAMPA", "TLUMIENIE", "OMEGA", "SCISK", "GLEBIA", "PRZESKOK", "PRZESKOK_MAX"):
            m = re.search(r"C\.%s = ([0-9.]+)" % nazwa, lu)
            self.assertIsNotNone(m, nazwa)
            self.assertAlmostEqual(float(m.group(1)), float(getattr(C, nazwa)), msg=nazwa)

    def test_drganie_po_puszczeniu(self):
        from swiat.test_walki2 import cieciwa as C
        self.assertAlmostEqual(C.drganie(0.0), 1.0)
        self.assertLess(C.drganie(2 / 30.0), -0.05)              # przeskok na drugą stronę po ok. 2 klatkach (ok. −8%)
        self.assertLess(abs(C.drganie(8 / 30.0)), 0.05)           # wygaszone w ok. 8 klatkach

    def test_cieciwy_lukow_gry(self):
        from swiat.test_walki2 import cieciwa as C
        from swiat.postacie import bronie_gladkie as BG
        from swiat.postacie import bronie_klas as BK
        luki = [i for i in BG.AKTORZY if BG.AKTORZY[i]["chwyt"] == "luk"] + [b[0] for b in BK.BRONIE if b[3] == "luk"]
        self.assertGreaterEqual(len(luki), 9)
        for i in luki:
            c = C.cieciwa_broni(i)
            self.assertIsNotNone(c, i)
            self.assertGreater(c["gora"][1], 0.5, i)
            self.assertLess(c["dol"][1], -0.5, i)
            self.assertLess(c["srodek"][2], -0.1, "%s: cięciwa nie za chwytem (−Z)" % i)
            self.assertAlmostEqual(c["srodek"][1], 0.0, places=3, msg=i)
            self.assertRegex(c["kolor"], r"^[0-9A-Fa-f]{6}$", i)


def raport_przenikania():
    """Wypisuje przenikanie broni we WSZYSTKICH klipach (także modeli z swiat/postacie/)."""
    print("Przenikanie broni w ciało (klatki z punktami broni w głowie/tułowiu):")
    for klucz in BRON:
        zast = set(A.PO_KLUCZU[klucz].get("zastepcze_klipy", []))
        zle = przenikanie(klucz)
        po_klipach = {}
        for kl, f, ile, kosc in zle:
            po_klipach.setdefault(kl, []).append((f, kosc, ile))
        if not po_klipach:
            print("  %-15s brak" % klucz)
        for kl, lista in sorted(po_klipach.items()):
            print("  %-15s %-16s %s %d klatek, np. %s" % (klucz, kl, "(zastępczy)" if kl in zast else "(model)   ",
                                                          len({f for f, _, _ in lista}), lista[:3]))


if __name__ == "__main__":
    if "--raport" in sys.argv:
        raport_przenikania()
        sys.exit(0)
    unittest.main()
