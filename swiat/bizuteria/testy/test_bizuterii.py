# -*- coding: utf-8 -*-
"""Testy biżuterii bez Studio: dane, reguły (szanse, gwarancja, łączenie, ceny), lustro Python ↔ Luau (luau_mini),
kontrola źródeł serwera (strażnik Studio, płatność przed zapisem, wydanie bez haczyków prób).

    python -B swiat/bizuteria/testy/test_bizuterii.py
"""
import math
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
KR = D["kolejnoscKrain"]
LAS, LAS_BAGNO, WSZYSTKIE = KR[:1], KR[:2], list(KR)   # pule sakwy (D-281)
DO_PUSTYNI = KR[:KR.index("pustynia") + 1]   # 21.12.2026: krainy otwarte dziś w grze (Góry czekają zamknięte)


def czytaj(n):
    with open(os.path.join(ZRODLA, n), encoding="utf-8") as f:
        return f.read()


class TestDanych(unittest.TestCase):
    def test_aktualne(self):
        t = DANE.tekst()[0]
        self.assertEqual(czytaj("DaneBizuterii.luau"), t, "uruchom python -B swiat/bizuteria/dane.py")

    def test_katalog(self):
        # Karol 18.12 (zadanie: biżuteria Pustyni): 33 wspólne (3 × 11) + 11 własnych sztuk Pustyni = 44
        # 21.12.2026 (biżuteria Gór): + 11 własnych sztuk Gór = 55
        self.assertEqual(len(D["przedmioty"]), 55)
        wspolne = [p for p in D["przedmioty"].values() if "kraina" not in p]
        pustynia = [p for p in D["przedmioty"].values() if p.get("kraina") == "pustynia"]
        gory = [p for p in D["przedmioty"].values() if p.get("kraina") == "gory"]
        self.assertEqual((len(wspolne), len(pustynia), len(gory)), (33, 11, 11))
        for typ in ("Amulet", "Ring", "Trinket"):
            rz = [p["rzadkosc"] for p in wspolne if p["typ"] == typ]
            self.assertEqual(sorted(rz), sorted(["common"] * 4 + ["rare"] * 3 + ["epic"] * 2 + ["legendary", "unique"]), typ)
        # Pustynia: 4 naszyjniki, 3 pierścienie, 4 talizmany; rozkład 4 / 3 / 2 / 1 / 1 jak jeden typ Dżungli (D-250: tylko ikony)
        self.assertEqual({t: len([p for p in pustynia if p["typ"] == t]) for t in ("Amulet", "Ring", "Trinket")},
                         {"Amulet": 4, "Ring": 3, "Trinket": 4})
        for wl in (pustynia, gory):
            self.assertEqual({t: len([p for p in wl if p["typ"] == t]) for t in ("Amulet", "Ring", "Trinket")},
                             {"Amulet": 4, "Ring": 3, "Trinket": 4})
            self.assertEqual(sorted(p["rzadkosc"] for p in wl),
                             sorted(["common"] * 4 + ["rare"] * 3 + ["epic"] * 2 + ["legendary", "unique"]))
        self.assertEqual(len({p["nazwa"] for p in D["przedmioty"].values()}), 55, "nazwy EN muszą być różne")
        for p in D["przedmioty"].values():
            n = {"common": 1, "rare": 1, "epic": 2, "legendary": 2, "unique": 3}[p["rzadkosc"]]
            self.assertEqual(len(p["stat"]), n, p["id"])
            self.assertEqual(len(set(p["stat"])), n, p["id"])
            if p["rzadkosc"] in ("legendary", "unique"):
                self.assertIn("premia", p, p["id"])
            self.assertTrue(os.path.isfile(os.path.join(REPO, "assets", "processed", "Bizuteria", p["id"] + ".png")), p["id"])

    def test_ceny(self):
        self.assertEqual(L.koszt(D, LAS, 1), 120)
        self.assertEqual(L.koszt(D, LAS, 10), 1080)
        self.assertEqual(L.koszt(D, DO_PUSTYNI, 2), 1800)  # Karol 18.12: najwyższa kraina = Pustynia (900); wcześniej Dżungla 550 → 1100
        self.assertEqual(L.koszt(D, WSZYSTKIE, 2), 2700)   # 21.12.2026: z Górami (1350, robocze) — dopiero po ich otwarciu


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
            _d, w, _z = L.otworz(D, L.nowe(D), r.choice((LAS, LAS_BAGNO, WSZYSTKIE)), 10, [r.random() for _ in range(60)], 0)
            self.assertTrue(any(x["rzadkosc"] in ("epic", "legendary", "unique") for x in w))

    def test_laczenie(self):
        d, w, z = L.otworz(D, L.nowe(D), LAS, 10, [0.01] * 60, 0)
        e = L.egzemplarzId(d, "BizN01")
        self.assertEqual(e["plus"], 5)
        self.assertEqual(z, 3 * 60)  # trzy duplikaty po +5 = 3 × połowa ceny
        self.assertEqual(sum(1 for x in w if x["polaczono"]), 5)
        self.assertEqual(len({x["id"] for x in d["egzemplarze"]}), len(d["egzemplarze"]))

    def test_lepszy_zostaje(self):
        d, _w, _z = L.otworz(D, L.nowe(D), LAS, 1, [0.01, 0.01, 0.0, 0.0, 0.0, 0.5], 0)
        # Karol 18.12: los 0.999 w puli z Pustynią wybiera Pustynię (własne sztuki), więc duplikat wspólnej sztuki
        # sprawdzamy w puli trzech wspólnych krain (najwyższa = Dżungla)
        d, _w, _z = L.otworz(D, d, KR[:3], 1, [0.01, 0.01, 0.999, 0.0, 0.0, 0.999], 0)
        e = L.egzemplarzId(d, "BizN01")
        self.assertEqual((e["kraina"], e["oceny"]["LUCK"], e["plus"]), (KR[2], "SSS", 1))
        self.assertEqual(L.wartosci(D, e)[0]["wartosc"], D["krainy"][KR[2]]["baza"] * 2)  # 9 × 1 × 2

    def test_mod(self):
        d, _w, _z = L.otworz(D, L.nowe(D), KR[:3], 1, [0.999, 0.99, 0.0, 0.0, 0.0, 0.999], 0)  # Unique talizman (wspólne)
        e = d["egzemplarze"][0]
        self.assertEqual(e["id"], "BizT11")
        ok, d = L.zaloz(D, d, e["uid"])
        m = L.mod(D, d)
        self.assertEqual(m["lup"], {"zloto": 0.1, "doswiadczenie": 0.1})
        self.assertEqual(set(m["statystyki"]), {"Armor", "Constitution", "Luck"})
        for v in m["statystyki"].values():
            self.assertTrue(1 <= v <= 1000)

    def test_mod_pustynia(self):
        """Karol 18.12: Unique Pustyni (Ankh Dziewięciu Żyć) — statystyki z krainy Pustynia (baza 12, dodatkowa 8, ×2 Unique)."""
        d, w, _z = L.otworz(D, L.nowe(D), DO_PUSTYNI, 1, [0.999, 0.5, 0.0, 0.0, 0.0, 0.999], 0)
        e = d["egzemplarze"][0]
        self.assertEqual((e["id"], e["kraina"], w[0]["rzadkosc"]), ("BizN15", "pustynia", "unique"))
        ok, d = L.zaloz(D, d, e["uid"])
        m = L.mod(D, d)
        self.assertEqual(set(m["statystyki"]), {"Strength", "Intelligence", "Constitution"})
        self.assertNotIn("lup", m)   # premia Ankh to ⚙ (silnik walki), nie łup
        K = D["krainy"]["pustynia"]
        self.assertEqual([x["wartosc"] for x in L.wartosci(D, e)], [K["baza"] * 2, K["dodatkowa"] * 2, K["dodatkowa"] * 2])

    def test_premie_silnika_z_ustawien(self):
        """Karol 21.12 (zadanie: premie ⚙ biżuterii w walce): każda premia ⚙ (premia.silnik) ma modyfikatory silnika
        (premia.premie) w granicach silnika; pełna mana = mana_maks silnika."""
        import silnik as S
        gr = {m["id"]: (m["min"], m["max"]) for m in S.MODYFIKATORY}
        oczek = {"BizN10": {"cios": 0.08}, "BizN11": {"mana_startowa": S.STALE["mana_maks"]},
                 "BizP10": {"krytyk": 0.06}, "BizP11": {"krytyk": 0.08, "unik": 0.08},
                 "BizN14": {"podpalenie_kryt": 1}, "BizN15": {"leczenie_prog": 0.2, "leczenie": 0.25}}
        for pid, p in D["przedmioty"].items():
            pr = p.get("premia") or {}
            # 21.12.2026 (biżuteria Gór): premia ⚙ z kluczem, którego silnik jeszcze nie zna (spowolnienieKryt,
            # odpornoscOgluszenie) zostaje „soon” — bez pola premie, jak opisuje dane.premie_silnika
            if "silnik" in pr and set(pr["silnik"]) <= set(DANE.MAPA_PREMII):
                self.assertIn("premie", pr, pid)
                for k, v in pr["premie"].items():
                    self.assertTrue(gr[k][0] <= v <= gr[k][1], (pid, k, v))
            else:
                self.assertNotIn("premie", pr, pid)
        self.assertEqual({pid: D["przedmioty"][pid]["premia"]["premie"] for pid in oczek}, oczek)

    def test_premie_od_mod_do_walki(self):
        """Wpis biżuterii z premiami ⚙ → Modyfikatory stanu gracza (czysty_modyfikator, złożenie, opis bohatera) →
        silnik walki: pole premie opisu ma sumę premii; walka przechodzi i dziennik jest poprawny."""
        import silnik as S
        import dziennik as DZ
        sys.path.insert(0, os.path.join(REPO, "swiat", "stan_gracza"))
        _sp = importlib.util.spec_from_file_location("dane_stanu_biz", os.path.join(REPO, "swiat", "stan_gracza", "dane.py"))
        DS = importlib.util.module_from_spec(_sp)
        _sp.loader.exec_module(DS)
        import logika_stanu as LS
        Ds = DS.podstawa()
        d = L.nowe(D)
        for i, pid in enumerate(("BizN15", "BizP11", "BizT11")):
            P = D["przedmioty"][pid]
            d["egzemplarze"].append({"uid": "e%d" % i, "id": pid, "kraina": P.get("kraina", "las"), "plus": 0,
                                     "oceny": {s: D["oceny"]["kolejnosc"][0] for s in P["stat"]}, "kiedy": 0})
            d["zalozone"][P["typ"]] = "e%d" % i
        m = L.mod(D, d)
        self.assertEqual(m["premie"], {"leczenie_prog": 0.2, "leczenie": 0.25, "krytyk": 0.08, "unik": 0.08})
        self.assertEqual(m["lup"], {"zloto": 0.1, "doswiadczenie": 0.1})
        czysty, powod = LS.czysty_modyfikator(Ds, m)
        self.assertEqual(powod, "ok")
        z = LS.zloz_modyfikatory(Ds, [czysty])
        opis = LS.opis_z_modyfikatorami(Ds, LS.opis_bohatera(Ds, "wojownik", 20, LS.rozdziel(Ds, Ds["rozklady"]["wojownik"],
                                                                                              LS.pula(Ds, 20))), z)
        self.assertEqual(opis["premie"], m["premie"])
        leczenia = 0
        for ziarno in range(1, 60):
            w = S.symuluj(opis, {"potwor": "straznik_lasu", "poziom": 22}, ziarno)
            ok, blad = DZ.sprawdz(w)
            self.assertTrue(ok, blad)
            leczenia += sum(1 for e in w["dziennik"] if e["typ"] == "leczenie")
        self.assertGreater(leczenia, 0, "Ankh nie uleczył ani razu")
        # zdjęte premie ⚙: wpis bez pola premie
        d["zalozone"].pop("Amulet")
        d["zalozone"].pop("Ring")
        self.assertNotIn("premie", L.mod(D, d))

    def test_czyste(self):
        c = L.czyste(D, {"egzemplarze": [{"uid": "a", "id": "BizP01", "kraina": "bagno", "oceny": {"STR": "B"}, "plus": 2},
                                         {"uid": "a", "id": "BizP02", "kraina": "bagno"}, "zle"],
                         "zalozone": {"Ring": "a", "Amulet": "a"}, "darmowe": {"las": 999}})
        self.assertEqual(len(c["egzemplarze"]), 1)
        self.assertEqual(c["zalozone"], {"Ring": "a"})
        self.assertEqual(c["darmowe"], D["limity"]["darmoweMaks"])


# ------------------------------------------------------------------------------------------------ jedna sakwa (D-281)
class TestJednejSakwy(unittest.TestCase):
    A_BAGNO = D["krainy"][KR[1]]["atrybut"]
    A_DZUNGLA = D["krainy"][KR[2]]["atrybut"]

    def test_odblokowane_z_atrybutow(self):
        self.assertEqual((self.A_BAGNO, self.A_DZUNGLA), ("PokonalStraznikaLasu", "PokonalStraznikaBagna"))
        self.assertEqual(L.odblokowane(D, {}), ["las"])
        self.assertEqual(L.odblokowane(D, {self.A_BAGNO: True}), ["las", "bagno"])
        self.assertEqual(L.odblokowane(D, {self.A_BAGNO: True, self.A_DZUNGLA: True}), ["las", "bagno", "dzungla"])
        self.assertEqual(L.odblokowane(D, {self.A_BAGNO: 1, self.A_DZUNGLA: "true"}), ["las"])  # tylko true
        self.assertEqual(L.odblokowane(D, None), ["las"])

    def test_to_samo_zrodlo_co_teleport(self):
        """Atrybut odblokowania każdej krainy = odblokowanie.atrybut_gracza teleportu (jedno źródło prawdy)."""
        import json
        with open(os.path.join(REPO, "swiat", "teleport_chmury", "krainy.json"), encoding="utf-8") as f:
            tp = {k["id"]: k for k in json.load(f)["krainy"]}
        for k in KR:
            K, T = D["krainy"][k], tp[k]
            if T.get("od_poczatku"):
                self.assertNotIn("atrybut", K, k)
            elif "odblokowanie" not in T:
                # 21.12.2026: krainy jeszcze nie ma w grze (Góry) — pula zamknięta atrybutem, którego teleport nie daje
                dane_tp = {x.get("odblokowanie", {}).get("atrybut_gracza") for x in tp.values()}
                self.assertNotIn(K.get("atrybut"), dane_tp | {None}, k)
                self.assertEqual(K.get("warunek"), "Coming soon", k)
            else:
                self.assertEqual(K.get("atrybut"), T["odblokowanie"]["atrybut_gracza"], k)

    def test_cena_najwyzszej_krainy(self):
        ceny = {k: D["krainy"][k]["cena"] for k in KR}
        self.assertEqual([L.cenaSakwy(D, p) for p in (LAS, LAS_BAGNO, WSZYSTKIE)], [ceny["las"], ceny["bagno"], ceny[KR[-1]]])  # Karol 18.12: najwyższa kraina = Pustynia
        self.assertEqual(L.cenaSakwy(D, ["las", "dzungla"]), ceny["dzungla"])
        for p in (LAS, LAS_BAGNO, WSZYSTKIE):
            for ile in D["otwarcia"]["ile"]:
                self.assertEqual(L.koszt(D, p, ile), L.cenaSakwy(D, p) * D["otwarcia"]["placone"][str(ile)], (p, ile))
        self.assertEqual(L.koszt(D, LAS_BAGNO, 10), 9 * 300)

    def test_pula_rosnie_z_krainami(self):
        self.assertEqual([D["krainy"][k].get("waga", 1) for k in KR], [1, 2, 4, 8, 16])   # D-285 (pytanie 231 a); Karol 18.12: Pustynia 8; 21.12: Góry 16 (robocze)
        r = random.Random(281)
        for p in (LAS, LAS_BAGNO, WSZYSTKIE):
            n = {k: 0 for k in KR}
            for _ in range(300):
                _d, wy, _z = L.otworz(D, L.nowe(D), p, 10, [r.random() for _ in range(60)], 0)
                for x in wy:
                    n[x["kraina"]] += 1
                    self.assertIn(x["kraina"], p)
            suma = sum(D["krainy"][k].get("waga", 1) for k in p)
            for k in KR:
                if k in p:  # D-285: udział = waga / suma wag puli (1 / 2 / 4 — najnowsza najczęściej; 3000 sztuk, ±5 pp.)
                    self.assertAlmostEqual(n[k] / 3000.0, D["krainy"][k].get("waga", 1) / suma, delta=0.05, msg=(p, k))
                else:
                    self.assertEqual(n[k], 0, (p, k))

    def test_szanse_rzadkosci_bez_zmian(self):
        """Te same losy → te same rzadkości niezależnie od puli krain (D-281: szanse bez zmian); sztuki te same, o ile
        kraina sztuki jest wspólna (Karol 18.12: Pustynia losuje własne sztuki, więc tam sztuka inna, rzadkość ta sama)."""
        r = random.Random(2811)
        for _ in range(200):
            ile = r.choice(D["otwarcia"]["ile"])
            losy = [r.random() for _ in range(6 * ile)]
            a = L.otworz(D, L.nowe(D), LAS, ile, losy, 0)[1]
            b = L.otworz(D, L.nowe(D), WSZYSTKIE, ile, losy, 0)[1]
            self.assertEqual([x["rzadkosc"] for x in a], [x["rzadkosc"] for x in b])
            for i in range(ile):
                if b[i]["kraina"] not in ("pustynia", "gory"):
                    self.assertEqual(L.losujPrzedmiot(D, b[i]["rzadkosc"], losy[6 * i + 1], "las"), b[i]["id"])

    def test_pustynia_losuje_swoje_sztuki(self):
        """Karol 18.12 (zadanie: biżuteria Pustyni): sztuka Pustyni tylko z krainą Pustynia i odwrotnie (21.12: tak samo Góry)."""
        wlasne = {pid for pid, p in D["przedmioty"].items() if p.get("kraina") == "pustynia"}
        gory = {pid for pid, p in D["przedmioty"].items() if p.get("kraina") == "gory"}
        self.assertEqual((len(wlasne), len(gory)), (11, 11))
        r = random.Random(1218)
        widziane = set()
        for _ in range(2500):   # 21.12.2026: z Górami wspólne Unique wypadają rzadziej
            ile = r.choice(D["otwarcia"]["ile"])
            wy = L.otworz(D, L.nowe(D), WSZYSTKIE, ile, [r.random() for _ in range(6 * ile)], 0)[1]
            for x in wy:
                widziane.add(x["id"])
                self.assertEqual(x["id"] in wlasne, x["kraina"] == "pustynia", x)
                self.assertEqual(x["id"] in gory, x["kraina"] == "gory", x)
                self.assertEqual(D["przedmioty"][x["id"]]["rzadkosc"], x["rzadkosc"], x)
        self.assertEqual(len(widziane), 55, "każda z 55 sztuk wypada")
        for k in ("las", "bagno", "dzungla"):
            for rz, lista in D["pule"][k].items():
                self.assertTrue(lista and not (set(lista) & (wlasne | gory)), (k, rz))
        for rz, lista in D["pule"]["pustynia"].items():
            self.assertTrue(lista and set(lista) <= wlasne, rz)
        for rz, lista in D["pule"]["gory"].items():
            self.assertTrue(lista and set(lista) <= gory, rz)

    def test_zwrot_po_maks_z_ceny_sakwy(self):
        d = L.nowe(D)
        for _ in range(5):
            d = L.otworz(D, d, LAS, 1, [0.01, 0.01, 0.0, 0.0, 0.0, 0.0], 0)[0]
        self.assertEqual(L.egzemplarzId(d, "BizN01")["plus"], 4)
        d = L.otworz(D, d, LAS, 1, [0.01, 0.01, 0.0, 0.0, 0.0, 0.0], 0)[0]
        _d, _w, zw = L.otworz(D, d, WSZYSTKIE, 1, [0.01, 0.01, 0.0, 0.0, 0.0, 0.0], 0)  # duplikat leśny w puli 3 krain
        self.assertEqual(zw, D["krainy"][KR[-1]]["cena"] // 2)  # Karol 18.12: pula całych krain kończy się na Pustyni

    def test_darmowa_jedna_i_stary_zapis(self):
        d = L.nowe(D)
        self.assertEqual(d["darmowe"], 0)
        self.assertEqual(L.uzyjDarmowej(D, d), (False, "brak_darmowej"))
        d = L.dodajDarmowa(D, L.dodajDarmowa(D, d))
        self.assertEqual(d["darmowe"], 2)
        ok, d2 = L.uzyjDarmowej(D, d)
        self.assertEqual((ok, d2["darmowe"], d["darmowe"]), (True, 1, 2))
        maks = D["limity"]["darmoweMaks"]
        for _ in range(maks + 3):
            d = L.dodajDarmowa(D, d)
        self.assertEqual(d["darmowe"], maks)
        # stary zapis: sakwy krain { kraina: n } → suma (z limitem), reszta pól bez zmian
        stary = {"egzemplarze": [{"uid": "b1", "id": "BizN01", "kraina": "bagno", "oceny": {"LUCK": "A"}, "plus": 2}],
                 "zalozone": {"Amulet": "b1"}, "odkryte": {"BizN01": True}, "darmowe": {"las": 1, "bagno": 2, "dzungla": 1},
                 "otwarc": 7, "nastepny": 2}
        c = L.czyste(D, stary)
        self.assertEqual((c["darmowe"], c["otwarc"], c["nastepny"], c["zalozone"]), (4, 7, 2, {"Amulet": "b1"}))
        self.assertEqual(c["egzemplarze"][0]["kraina"], "bagno")
        self.assertEqual(L.czyste(D, {"darmowe": {"las": maks, "bagno": 5}})["darmowe"], maks)
        self.assertEqual(L.czyste(D, {"darmowe": 3})["darmowe"], 3)
        for zle in (-1, 1.5, "2", True, [1, 2], None):
            self.assertEqual(L.czyste(D, {"darmowe": zle})["darmowe"], 0, zle)
        # nowy zapis przechodzi przez czyste bez zmian
        self.assertEqual(L.czyste(D, c), c)

    def test_serwer_i_okno(self):
        s = czytaj("SerwerBizuterii.server.luau")
        self.assertIn("local function krainyGracza(gracz)", s)
        self.assertIn("gracz:GetAttribute(a) == true", s)
        self.assertIn("L.otworz(D, dane, pula, ile, losy, os.time())", s)
        self.assertIn("L.koszt(D, pula, ile)", s)
        self.assertIn("for i = 1, 6 * ile do", s)
        self.assertNotIn("D.krainy[a]", s)
        self.assertIn("L.dodajDarmowa(D, st.dane)", s)
        with open(os.path.join(REPO, "src", "client", "StronaBizuterii.luau"), encoding="utf-8") as f:
            okno = f.read()
        kod = re.sub(r"--[^\n]*", "", okno)
        self.assertIn('wolaj("otworz", ile)', kod)
        self.assertIn('wolaj("darmowa")', kod)
        self.assertNotIn("tabyKrain", kod)
        self.assertNotRegex(kod, r'"(FOREST|SWAMP|JUNGLE)"')  # nazwy krain z serwera, bez zakładek
        self.assertIn("Liczby.skrot(", kod)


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
            k = KR[:r.randint(1, len(KR))]
            ile = r.choice(D["otwarcia"]["ile"])
            losy = [r.random() for _ in range(6 * ile)]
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


# ------------------------------------------------------------------------------------------------ sprzedaż (D-277)
def _egz(pid, kraina, ocena="F", plus=0, uid="t1"):
    return {"uid": uid, "id": pid, "kraina": kraina, "plus": plus, "kiedy": 0,
            "oceny": {s: ocena for s in D["przedmioty"][pid]["stat"]}}


class TestSprzedazy(unittest.TestCase):
    SP = D["sprzedaz"]
    WZOR = {"common": "BizN01", "rare": "BizN05", "epic": "BizN08", "legendary": "BizN10", "unique": "BizN11"}

    def test_cennik_b(self):
        """Ceny przy ocenie F z notatki (sakwa 120 / 300 / 550) i skrajne (SSS, +5)."""
        tabela = {"las": [18, 30, 60, 144, 240], "bagno": [45, 75, 150, 360, 600], "dzungla": [82, 137, 275, 660, 1100]}
        for kr, ceny in tabela.items():
            for r, c in zip(D["rzadkosci"]["kolejnosc"], ceny):
                self.assertEqual(L.cenaSprzedazy(D, _egz(self.WZOR[r], kr)), c, (kr, r))
        self.assertEqual(L.cenaSprzedazy(D, _egz("BizN11", "dzungla", "SSS")), 1980)
        self.assertEqual(L.cenaSprzedazy(D, _egz("BizN11", "dzungla", "SSS", 5)), 2970)
        self.assertEqual(L.cenaSprzedazy(D, _egz("BizN01", "las", "F", 2)), math.floor(18 * 1.2))
        e = _egz("BizN08", "bagno")
        e["oceny"] = {"INT": "F", "LUCK": "SSS"}
        self.assertEqual(L.cenaSprzedazy(D, e), math.floor(300 * 0.5 * 1.4))
        # cała kolekcja (55 sztuk, Dżungla, SSS, +5) mieści się w limicie przychodu dwóch wywołań po maksNaRaz
        cala = sum(L.cenaSprzedazy(D, _egz(pid, "dzungla", "SSS", 5)) for pid in D["przedmioty"])
        self.assertLess(cala, 2 * self.SP["kwotaMaks"])
        self.assertEqual(self.SP["udzial"], {"common": 0.15, "rare": 0.25, "epic": 0.5, "legendary": 1.2, "unique": 2.0})

    def test_zwrot_mniejszy_niz_sakwa(self):
        """Średnio sprzedaż sztuki z sakwy oddaje mniej niż cena sakwy (każda kraina, każde otwarcie, gwarancja x10),
        a cała kolekcja z łączeniem duplikatów (+ zwroty po +5) — mniej niż wydane Rybki."""
        K = D["oceny"]["kolejnosc"]
        W = D["oceny"]["wagi"]
        em = sum(W[o] * self.SP["mnoznikOcen"][o] for o in K) / sum(W.values())
        sz = D["rzadkosci"]["szanse"]
        sr = sum(sz[r] / 100 * self.SP["udzial"][r] for r in D["rzadkosci"]["kolejnosc"]) * em
        self.assertLess(sr, 0.4)
        los = random.Random(2771)
        for n in range(1, len(KR) + 1):
            kr = KR[:n]                                      # D-281: pula sakwy po n odblokowanych krainach
            for ile in D["otwarcia"]["ile"]:
                wydane, wart = 0, 0
                for _ in range(300):
                    _d, wy, zw = L.otworz(D, L.nowe(D), kr, ile, [los.random() for _ in range(6 * ile)], 0)
                    wydane += L.koszt(D, kr, ile) - zw
                    wart += sum(L.cenaSprzedazy(D, dict(x, uid="x", plus=0, kiedy=0)) for x in wy)
                self.assertLess(wart, wydane, (kr, ile))
            d, wydane = L.nowe(D), 0
            for _ in range(150):                             # długa gra: łączenie duplikatów do +5 i zwroty
                ile = los.choice(D["otwarcia"]["ile"])
                d, _w, zw = L.otworz(D, d, kr, ile, [los.random() for _ in range(6 * ile)], 0)
                wydane += L.koszt(D, kr, ile) - zw
            wart = sum(L.cenaSprzedazy(D, e) for e in d["egzemplarze"])
            self.assertLess(wart, wydane * 0.5, kr)

    def test_blokady(self):
        dane = L.nowe(D)
        dane["egzemplarze"] = [_egz("BizN01", "las", uid="b1"), _egz("BizP01", "las", uid="b2"),
                               _egz("BizN08", "las", uid="b3"), _egz("BizT01", "las", "F", 1, uid="b4"),
                               _egz("BizT02", "las", "S", uid="b5"), _egz("BizP02", "bagno", "A", uid="b6")]
        dane["zalozone"] = {"Ring": "b2"}
        dane["odkryte"] = {"BizN01": True}
        dane["nastepny"] = 7
        w = L.sprzedaz(D, dane, ["b1", "b2", "b3", "b4", "b5", "zz", 4, "b6", "b1"], False)
        self.assertEqual(w["odmowy"], {"b2": "zalozony", "b3": "potwierdz", "b4": "potwierdz", "b5": "potwierdz",
                                       "zz": "nie_masz"})
        self.assertEqual(w["sprzedane"], ["b1", "b6"])
        self.assertEqual(w["suma"], 18 + math.floor(300 * 0.15 * 1.25))
        self.assertEqual([e["uid"] for e in w["dane"]["egzemplarze"]], ["b2", "b3", "b4", "b5"])
        self.assertEqual((w["dane"]["odkryte"], w["dane"]["nastepny"], w["dane"]["zalozone"]),
                         ({"BizN01": True}, 7, {"Ring": "b2"}))
        self.assertEqual(len(dane["egzemplarze"]), 6)
        w = L.sprzedaz(D, dane, ["b3", "b4", "b5"], True)
        self.assertEqual((w["sprzedane"], w["odmowy"]), (["b3", "b4", "b5"], {}))
        uidy = ["x%d" % i for i in range(self.SP["maksNaRaz"])] + ["b1"]
        self.assertEqual(L.sprzedaz(D, dane, uidy, True)["odmowy"]["b1"], "za_duzo")
        Dk = dict(D, sprzedaz=dict(self.SP, kwotaMaks=20))
        w = L.sprzedaz(Dk, dane, ["b1", "b6", "b5"], True)
        self.assertEqual((w["sprzedane"], w["odmowy"]["b6"]), (["b1"], "za_duzo"))
        self.assertEqual(L.sprzedaz(D, dane, "b1", True)["sprzedane"], [])
        # sprzedana sztuka może wrócić z sakwy jako nowy egzemplarz (plus 0, nowy uid)
        d2 = L.sprzedaz(D, dane, ["b1"], True)["dane"]
        d3, wy, _z = L.otworz(D, d2, LAS, 1, [0.01, 0.01, 0.0, 0.0, 0.0, 0.0], 0)
        self.assertEqual((wy[0]["id"], wy[0]["nowy"], wy[0]["uid"]), ("BizN01", True, "b7"))

    def test_serwer_i_stan(self):
        s = czytaj("SerwerBizuterii.server.luau")
        f = s[s.index("local function sprzedaj("):s.index("local AKCJE")]
        self.assertLess(f.index("L.sprzedaz("), f.index("zapisz(gracz, st, w.dane)"))
        self.assertLess(f.index("zapisz(gracz, st, w.dane)"), f.index('"przychod"'))
        self.assertLess(f.index('"przychod"'), f.index("zapisz(gracz, st, stare)"))
        self.assertIn("cena = L.cenaSprzedazy(D, e)", s)
        self.assertNotRegex(f, r"\b[abc]\.cena\b")
        with open(os.path.join(REPO, "swiat", "stan_gracza", "dane.py"), encoding="utf-8") as f_:
            stan = f_.read()
        przychody = re.search(r"^PAKIETY_PRZYCHODOW = (\[[^\]]*\])", stan, re.M).group(1)
        self.assertIn('"%s"' % D["stan"]["zrodloPrzychodu"], przychody)
        self.assertEqual(D["stan"]["zrodloPrzychodu"], D["kontener"])


@unittest.skipIf(LM is None, "brak luau_mini")
class TestLustraSprzedazy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sw = AR.Swiat()
        cls.Dl = cls.sw.it.wykonaj(czytaj("DaneBizuterii.luau"), "DaneBizuterii.luau")[0]
        cls.Ll = cls.sw.it.wykonaj(czytaj("LogikaBizuterii.luau"), "LogikaBizuterii.luau")[0]

    def wolaj(self, f, *a):
        return [LM.z_luau(x) for x in self.sw.wolaj(self.Ll.get(f), self.Dl, *[LM.do_luau(x) for x in a])]

    def test_losowo(self):
        r = random.Random(2772)
        pids = list(D["kolejnoscPrzedmiotow"])
        K = D["oceny"]["kolejnosc"]
        for i in range(80):
            dane = L.nowe(D)
            for j, pid in enumerate(r.sample(pids, r.randint(1, 7))):
                e = _egz(pid, r.choice(D["kolejnoscKrain"]), plus=r.choice([0, 0, 1, 5]), uid="b%d" % j)
                e["oceny"] = {s: r.choice(K) for s in e["oceny"]}
                dane["egzemplarze"].append(e)
                if r.random() < 0.3:
                    dane["zalozone"][D["przedmioty"][pid]["typ"]] = e["uid"]
            uidy = [r.choice(["b0", "b1", "b2", "b3", "b4", "b5", "b6", "b9", 3]) for _ in range(r.randint(0, 9))]
            if i % 10 == 0:
                uidy = ["x%d" % n for n in range(D["sprzedaz"]["maksNaRaz"] - 1)] + uidy
            pot = r.choice([True, False])
            self.assertTrue(rowne(L.sprzedaz(D, dane, uidy, pot), self.wolaj("sprzedaz", dane, uidy, pot)[0]), i)
            for e in dane["egzemplarze"]:
                self.assertEqual(L.cenaSprzedazy(D, e), self.wolaj("cenaSprzedazy", e)[0])
                self.assertEqual(L.potwierdzSprzedaz(D, e), self.wolaj("potwierdzSprzedaz", e)[0])



class TestUlepszania(unittest.TestCase):
    """D-292 (Karol 16.12.2026): ulepszanie ocen biżuterii na kole u maga — te same liczby co u kowala."""

    def setUp(self):
        self.dane = L.nowe(D)
        self.dane["egzemplarze"] = [{"uid": "u1", "id": "BizN01", "kraina": "las", "oceny": {"LUCK": "C"}, "plus": 2, "kiedy": 0}]

    def test_liczby_jak_u_kowala(self):
        import json
        with open(os.path.join(REPO, "swiat", "kuznia", "ustawienia.json"), encoding="utf-8") as f:
            OK = json.load(f)["oceny"]
        self.assertEqual(D["oceny"]["szansaAwansu"], OK["szansaAwansu"])
        self.assertEqual(D["oceny"]["start"], OK["start"])
        for k in KR:
            self.assertEqual(D["oceny"]["kosztRolki"][k], OK["kosztRolki"][k])
        self.assertEqual(D["oceny"]["mnoznikRolki"], OK["mnoznikRolki"])

    def test_rolka_drozsza_dla_rzadszych(self):
        """Karol 1.01.2027: „Im większe rarity w upgraderze tym droższe powinno być” — także u maga."""
        M = D["oceny"]["mnoznikRolki"]
        for pid, P in D["przedmioty"].items():
            for k in KR:
                self.assertEqual(L.kosztRolki(D, {"id": pid, "kraina": k}), D["oceny"]["kosztRolki"][k] * M[P["rzadkosc"]])
        self.assertEqual([M[r] for r in D["rzadkosci"]["kolejnosc"]], sorted(set(M.values())))

    def test_plan(self):
        ok, pl = L.planUlepszenia(D, self.dane, "u1", "LUCK", "A")
        self.assertTrue(ok)
        self.assertEqual(pl["kroki"], ["C", "B"])
        G = D["oceny"]
        self.assertAlmostEqual(pl["szansa"], round(G["szansaAwansu"]["C"] * G["szansaAwansu"]["B"], 4))
        self.assertEqual(pl["kosztMaks"], 2 * G["kosztRolki"]["las"])
        self.assertGreaterEqual(pl["potem"], pl["teraz"])  # małe statystyki: stopień bywa +0 (jak u kowala)
        for cel, powod in (("C", "ocena_nie_wyzsza"), ("Z", "zla_ocena")):
            self.assertEqual(L.planUlepszenia(D, self.dane, "u1", "LUCK", cel), (False, powod))
        self.assertEqual(L.planUlepszenia(D, self.dane, "u1", "STR", "A"), (False, "zla_statystyka"))
        self.assertEqual(L.planUlepszenia(D, self.dane, "u9", "LUCK", "A"), (False, "nie_masz"))

    def test_pudlo_bez_zmian_trafienie_zmienia_ocene(self):
        ok, pl = L.planUlepszenia(D, self.dane, "u1", "LUCK", "A")
        nowe, sukces, przebieg = L.ulepsz(D, self.dane, pl, [0.0, 0.999])
        self.assertFalse(sukces)
        self.assertEqual(len(przebieg), 2)
        self.assertEqual(nowe["egzemplarze"][0]["oceny"]["LUCK"], "C")
        nowe, sukces, przebieg = L.ulepsz(D, self.dane, pl, [0.0, 0.0])
        self.assertTrue(sukces)
        self.assertEqual(nowe["egzemplarze"][0]["oceny"]["LUCK"], "A")
        self.assertEqual(self.dane["egzemplarze"][0]["oceny"]["LUCK"], "C")  # wejście nietknięte
        self.assertEqual(L.ocenaZLosu(D, 0.0), D["oceny"]["kolejnosc"][0])

    def test_serwer_placi_przed_zapisem_i_przy_magu(self):
        s = czytaj("SerwerBizuterii.server.luau")
        f = s[s.index("local function ulepsz("):s.index("local AKCJE")]
        self.assertLess(f.index("L.ulepsz("), f.index("S.wydaj"))
        self.assertLess(f.index("S.wydaj"), f.index("zapisz(gracz, st, nowe)"))
        self.assertIn("S.celUlepszenia", f)
        a = s[s.index('if akcja == "ulepsz" then'):]
        self.assertLess(a.index("przyMagu(gracz)"), a.index("return ulepsz("))


if __name__ == "__main__":
    unittest.main(verbosity=1)
