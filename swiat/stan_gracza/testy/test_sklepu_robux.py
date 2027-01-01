# -*- coding: utf-8 -*-
"""Testy zakupów za Robuxy (D-332 jajko premium, D-333 sety klas; Paweł 24.12.2026) — bez Studio, bez sieci.

    python -B swiat/stan_gracza/testy/test_sklepu_robux.py

PRAWDZIWE skrypty serwera w luau_mini na jednej atrapie Roblox: src/server/SklepRobux i Przepustki, SerwerStanu z
zapisem (atrapa DataStore wspólna dla kilku serwerów), SerwerPetow i SerwerKuzni. Sprawdzane: odpowiedź "stan" i odmowy
"kup" (PolicyService: zakaz, błąd), paragon jajka (jeden zapis, potem PurchaseGranted; powtórzony paragon; błąd zapisu;
padnięcie serwera; brak serwera petów; magazyn petów odmawia), części setu (raz na konto, pełny plecak, sprzedaż),
zdarzenia dla okna. TestMikstur (D-353): mikstury EXP, Diamentów i statystyk, dzienne korzyści VIP.
"""
import functools
import importlib.util
import os
import random
import sys
import unittest

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TU)))
for _s in (TU, os.path.join(REPO, "tools")):
    if _s not in sys.path:
        sys.path.insert(0, _s)
import test_stanu as T  # noqa: E402
import atrapa_roblox as AR  # noqa: E402
import luau_typy as LT  # noqa: E402

LM, D, ZB = T.LM, T.D, T.ZB
G = D["zapis"]
SKLEP = T.czytaj(REPO, "src", "server", "SklepRobux.server.luau")
PRZEPUSTKI = T.czytaj(REPO, "src", "server", "Przepustki.server.luau")
OFERTA = T.czytaj(REPO, "src", "shared", "SklepRobuxDane.luau")
DANE = LT.modul_danych(os.path.join(REPO, "src", "shared", "SklepRobuxDane.luau"))
PETY_ZR = os.path.join(REPO, "swiat", "pety_proba", "zrodla")
KUZNIA_ZR = os.path.join(REPO, "swiat", "kuznia", "zrodla")
SETY = {s["id"]: s for s in DANE["Sety"]}
SZANSE = {p["pet"] for p in DANE["Jajko"]["pety"]}
WLASCICIEL = {}


class TabelaInst(LM.Tabela):
    """Tabela instancji: przypisanie .Parent przepina ją między rodzicami (skrypty tworzą obiekty przez Instance.new)."""
    __slots__ = ()

    def set(self, k, v):
        if k != "Parent":
            LM.Tabela.set(self, k, v)
            return
        inst, stary = WLASCICIEL[id(self)], self.d.get("Parent")
        if stary is v:
            return
        if stary is not None:
            r = inst.swiat.instancje[id(stary)]
            if inst in r.dzieci:
                r.dzieci.remove(inst)
        LM.Tabela.set(self, k, v)
        if v is not None:
            r = inst.swiat.instancje[id(v)]
            if inst not in r.dzieci:
                r.dzieci.append(inst)
                r.dodane.odpal(self)


class Serwer:
    """Jeden serwer gry: stan gracza z zapisem, pety, kuźnia i sklep. polityka: True / False / "blad" (PolicyService)."""

    def __init__(self, magazyn, polityka=True, pety=True, kuznia=True, studio=True, produkty=None, posiada=()):
        sw = self.sw = AR.Swiat()
        self.polityka, self.pytan_polityki, self.posiada, self.okna, self.zakupy = polityka, 0, set(posiada), [], []
        self.petle = []
        self._globalne()
        magazyn.dodaj_do(sw)
        k, inne = AR.kontener_stanu(sw, {"DaneStanu": T.czytaj(T.ZR, "DaneStanu.luau"), "LogikaStanu": T.LOGIKA,
                                         "ZapisStanu": T.czytaj(T.ZR, "ZapisStanu.luau")}, ZB.INNE)
        k.ustaw(D["poczatek"]["atrybut_wylacznika"], False)
        k.ustaw(G["atrybut"], True)
        self.inne = inne
        for o in inne.values():
            self._sygnal(o)
        self.shared = AR.Inst(sw, "Shared", "Folder", sw.replicated)
        sw.modul(self.shared, "ClassData", wartosc=LM.do_luau({"Classes": [{"id": i, "stats": s} for i, s in T.klasy_pawla()]}))
        oferta = LT.wykonaj(sw.it, OFERTA, "SklepRobuxDane")[0]
        for (sekcja, i), numer in (produkty or {}).items():         # numery produktów jak po utworzeniu ich w Roblox
            if sekcja == "poz":                                      # pozycja z Dane.Sekcje po id
                next(p for s in oferta.get("Sekcje").d.values() for p in s.get("pozycje").d.values()
                     if p.get("id") == i).set("produkt", float(numer))
                continue
            lista_ = oferta.get("Jajko").get("zakupy") if sekcja == "jajko" else oferta.get("Sety")
            lista_.get(float(i)).set("produkt", float(numer))
        sw.modul(self.shared, "SklepRobuxDane", wartosc=oferta)
        sw.it.wykonaj(T.SERWER, "SerwerStanu.server.luau")
        if pety:
            self.start_petow()
        if kuznia:
            self.start_kuzni()
        sw.uslugi["RunService"].t.set("IsStudio", lambda _s: studio)
        serwerowe = AR.Inst(sw, "Server", "Folder")
        telemetria = LM.Tabela()
        telemetria.set("zakup", lambda _g, numer, *_a: self.zakupy.append(numer))
        sw.modul(serwerowe, "Telemetria", wartosc=telemetria)
        self._skrypt(serwerowe)
        self.petle = None
        tekst = SKLEP.replace("\r\n", "\n")
        pauza = "\t\ttask.wait(1)\n\t\tlicznik += 1\n"
        assert tekst.count(pauza) == 1
        spawn = sw.it.globalne.z["task"].get("spawn")
        self.petle = []
        sw.it.globalne.z["task"].set("spawn", lambda fn, *a: self.petle.append(fn))
        LT.wykonaj(sw.it, tekst.replace(pauza, "\t\tkrokPetli()\n\t\tlicznik += 1\n"), "SklepRobux.server.luau")
        assert len(self.petle) == 1, "jedna pętla sklepu"
        sw.it.globalne.z["task"].set("spawn", spawn)
        self.zdarzenia = self.sw.instancje[id(sw.replicated.dziecko("SklepRobuxZdarzenie"))]

    # -- atrapy, których nie ma w atrapa_roblox
    def _globalne(self):
        sw = self.sw
        g = sw.it.globalne.z

        def nowa(klasa):
            o = AR.Inst(sw, klasa, klasa)
            self._sygnal(o)
            return o.t
        inst = LM.Tabela()
        inst.set("new", nowa)
        g["Instance"] = inst

        def klon(t):
            k = LM.Tabela()
            k.d = dict(t.d)
            return k
        g["table"].set("clone", klon)

        def pakuj(*a):
            t = AR.lista(list(a))
            t.set("n", float(len(a)))
            return t
        g["table"].set("pack", pakuj)
        g["table"].set("unpack", lambda t, i=1.0, j=None: tuple(t.get(float(x)) for x in range(int(i), int(
            t.dlugosc() if j is None else j) + 1)))

        def sortuj(t, fn=None):
            n = int(t.dlugosc())
            el = [t.get(float(i + 1)) for i in range(n)]
            if fn is None:
                el.sort()
            else:
                el.sort(key=functools.cmp_to_key(
                    lambda a, b: -1 if LM.prawda(sw.wolaj(fn, a, b)[0]) else (1 if LM.prawda(sw.wolaj(fn, b, a)[0]) else 0)))
            for i, e in enumerate(el):
                t.set(float(i + 1), e)
        g["table"].set("sort", sortuj)
        if g.get("ipairs") is None:
            g["ipairs"] = lambda t: AR.lista([t.get(float(i + 1)) for i in range(int(t.dlugosc()))])
        rnd = random.Random(332)

        def losowe(*_a):
            t = LM.Tabela()
            t.set("NextNumber", lambda _s: rnd.random())
            t.set("NextInteger", lambda _s, a, b: float(rnd.randint(int(a), int(b))))
            return t
        lo = LM.Tabela()
        lo.set("new", losowe)
        g["Random"] = lo
        dec = {}
        for n in ("NotProcessedYet", "PurchaseGranted"):
            dec[n] = LM.Tabela()
            dec[n].set("Name", n)
        en, ppd = LM.Tabela(), LM.Tabela()
        for n, t in dec.items():
            ppd.set(n, t)
        en.set("ProductPurchaseDecision", ppd)
        g["Enum"] = en

        def krok_petli():
            self.zostalo -= 1
            if self.zostalo < 0:
                raise KoniecPetli()
            sw.krok(1.0)
        g["krokPetli"] = krok_petli
        sw.players.t.set("GetPlayerByUserId", lambda _s, uid: next(
            (p.t for p in sw.players.dzieci if p.t.get("UserId") == uid), None))
        for n in ("ServerStorage", "MarketplaceService", "PolicyService"):
            sw.uslugi[n] = AR.Inst(sw, n, n)
        ms = sw.uslugi["MarketplaceService"].t
        ms.set("PromptGamePassPurchase", lambda _s, gr, nr: self.okna.append(("pass", int(nr))))
        ms.set("PromptProductPurchase", lambda _s, gr, nr: self.okna.append(("produkt", int(nr))))
        ms.set("UserOwnsGamePassAsync", lambda _s, uid, nr: int(nr) in self.posiada)
        self.po_zakupie = AR.Zdarzenie(sw)
        ms.set("PromptGamePassPurchaseFinished", self.po_zakupie.t)
        self.ms = ms

        def polityka(_s, _gracz):
            self.pytan_polityki += 1
            p = self.polityka.pop(0) if isinstance(self.polityka, list) else self.polityka
            if p == "blad":
                raise LM.BladLuau("PolicyService: usługa niedostępna (atrapa)")
            return LM.do_luau({"ArePaidRandomItemsRestricted": not p})
        sw.uslugi["PolicyService"].t.set("GetPolicyInfoForPlayerAsync", polityka)
        for i in list(sw.instancje.values()):
            self._tabela(i)

    def _tabela(self, inst):
        WLASCICIEL[id(inst.t)] = inst
        inst.t.__class__ = TabelaInst

    def _kopia(self, v):
        """Invoke i FireClient przekazują kopie tabel (instancje zostają)."""
        if not isinstance(v, LM.Tabela) or id(v) in self.sw.instancje:
            return v
        k = LM.Tabela()
        for x, y in v.d.items():
            k.d[x] = self._kopia(y)
        return k

    def _sygnal(self, o):
        self._tabela(o)
        if o.klasa == "BindableFunction":
            def wolaj(_s, *a):
                fn = o.t.get("OnInvoke")
                assert fn is not None, "%s bez OnInvoke — w Roblox czekałby bez końca" % o.nazwa
                w = self.sw.wolaj(fn, *[self._kopia(x) for x in a])
                return self._kopia(w[0]) if w else None
            o.t.set("Invoke", wolaj)
        elif o.klasa == "RemoteEvent":
            if not hasattr(o, "na_serwer"):
                o.na_serwer = AR.Zdarzenie(self.sw)
                o.t.set("OnServerEvent", o.na_serwer.t)
            o.t.set("FireClient", lambda _s, gracz, *a: self.sw.do_klienta.append((o.nazwa, gracz, [AR.py(x) for x in a])))

    def _skrypt(self, rodzic):
        s = LM.Tabela()
        s.set("Parent", rodzic.t)
        self.sw.it.globalne.z["script"] = s

    def _pakiet(self, nazwa, folder_zr, moduly, inne):
        k = AR.Inst(self.sw, nazwa, "Folder", self.sw.workspace)
        k.ustaw("Wygenerowane", True)
        f = {n: AR.Inst(self.sw, n, "Folder", k) for n in ("Moduly", "Zdalne", "Sygnaly", "Zagroda")}
        for m in moduly:
            self.sw.modul(f["Moduly"], m, T.czytaj(folder_zr, m + ".luau"))
        for klasa, sciezka in inne:
            a, b = sciezka.split("/")
            self._sygnal(AR.Inst(self.sw, b, klasa, f[a]))
        self._skrypt(k)
        return k, f

    def start_petow(self):
        sw = self.sw
        k, f = self._pakiet("PetyProba", PETY_ZR, ["DanePetow", "LogikaPetow"], [
            ("RemoteEvent", "Zdalne/ZdarzeniaPetow"), ("BindableFunction", "Sygnaly/SterowanieSerwera"),
            ("RemoteFunction", "Zdalne/SprzedajPety")])
        cz = AR.Inst(sw, "E wybor", "BasePart", f["Zagroda"])
        pp = AR.Inst(sw, "Podpowiedz", "ProximityPrompt", cz)
        pp.t.set("Triggered", AR.Zdarzenie(sw).t)
        sw.workspace.t.set("ChildRemoved", AR.Zdarzenie(sw).t)
        czekaj = sw.it.globalne.z["task"].get("wait")
        sw.it.globalne.z["task"].set("wait", lambda *a: None)
        sw.it.wykonaj(T.czytaj(PETY_ZR, "SerwerPetow.server.luau"), "SerwerPetow.server.luau")
        sw.it.globalne.z["task"].set("wait", czekaj)
        self.pety = k
        return k

    def start_kuzni(self):
        sw = self.sw
        k, f = self._pakiet("Kuznia", KUZNIA_ZR, ["DaneKuzni", "LogikaKuzni"], [("BindableFunction", "Sygnaly/SterowanieSerwera")])
        for n in ("DaneKuzniPrzypadki", "DaneKuzniPrzypadki2"):     # przypadki wzorcowe sprawdza test_kuzni.py
            sw.modul(f["Moduly"], n, wartosc=LM.Tabela())
        spawn = sw.it.globalne.z["task"].get("spawn")
        sw.it.globalne.z["task"].set("spawn", lambda fn, *a: None)   # pętla modyfikatorów kuźni nie jest tu potrzebna
        sw.it.wykonaj(T.czytaj(KUZNIA_ZR, "SerwerKuzni.server.luau"), "SerwerKuzni.server.luau")
        sw.it.globalne.z["task"].set("spawn", spawn)
        self.kuznia = k
        return k

    # -- gracz i polecenia
    def dolacz(self, uid=101, klasa="Warrior", atrybuty=None):
        sw = self.sw
        g = sw.gracz("Gracz%d" % uid, dict({"Class": klasa} if klasa else {}, **(atrybuty or {})))
        self._tabela(g)
        g.t.set("UserId", float(uid))
        g.t.set("DisplayName", "Gracz%d" % uid)
        g.t.set("CharacterAdded", AR.Zdarzenie(sw).t)
        sw.dolaczyl.odpal(g.t)
        if klasa and g.atrybuty.get("Class") is None:
            g.ustaw("Class", klasa)
        sw.krok(6)
        return g

    def wyjdz(self, g):
        self.sw.wyszedl.odpal(g.t)
        g.t.set("Parent", None)

    def petla(self, sekund=1):
        self.zostalo = sekund
        try:
            self.sw.wolaj(self.petle[0])
        except KoniecPetli:
            pass

    def zdalna(self, g, *argi):
        self.sw.czas += 2
        rf = self.sw.replicated.dziecko("SklepRobuxZdalna")
        return LM.z_luau(self.sw.wolaj(rf.get("OnServerInvoke"), g.t, *argi)[0])

    def kuznia_zdalna(self, g, *argi):
        self.sw.krok(2)
        rf = self.sw.replicated.dziecko(dane_kuzni()["zdalne"]["kuznia"])
        return LM.z_luau(self.sw.wolaj(rf.get("OnServerInvoke"), g.t, *[LM.do_luau(a) for a in argi])[0])

    def paragon(self, g, numer, zakup="Z1"):
        info = LM.do_luau({"PlayerId": g.t.get("UserId"), "ProductId": numer, "PurchaseId": zakup, "CurrencySpent": 1})
        return self.sw.wolaj(self.ms.get("ProcessReceipt"), info)[0].get("Name")

    def sygnal(self, kontener, nazwa, *argi):
        k = self.sw.instancje[id(self.sw.workspace.dziecko(kontener))]
        f = self.sw.instancje[id(k.dziecko("Sygnaly"))].dziecko(nazwa)
        w = self.sw.wolaj(f.get("OnInvoke"), *[LM.do_luau(a) if isinstance(a, (dict, list)) else a for a in argi])
        return LM.z_luau(w[0]) if w else None

    def pakiet(self, g, nazwa="sklep_robux"):
        return self.sygnal("StanGracza", "DanePakietu", "czytaj", g.t, nazwa) or {}

    def kopie(self, g):
        w = self.sygnal("StanGracza", "Pety", "stan", g.t)
        return {k: int(v) for k, v in (w.get("kopie") or {}).items()} if w else None

    def od_sklepu(self):
        return [a for n, _g, a in self.sw.do_klienta if n == "SklepRobuxZdarzenie"]


class KoniecPetli(Exception):
    pass


_DANE_KUZNI = []


def dane_kuzni():
    """Dane kuźni (swiat/kuznia/dane.py) — osobna nazwa modułu, bo stan gracza ma własny dane.py."""
    if not _DANE_KUZNI:
        folder = os.path.join(REPO, "swiat", "kuznia")
        sys.path.append(folder)
        spec = importlib.util.spec_from_file_location("dane_kuzni_test_sklepu", os.path.join(folder, "dane.py"))
        modul = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modul)
        _DANE_KUZNI.append(modul.dane_z_przypadkami())
    return _DANE_KUZNI[0]


def klucz(uid=101):
    return G["klucz"] + str(uid)


def bez(lista_, *napisy):
    return [x for x in T.bez_ostrzezenia_rozkladow(lista_) if not any(n in x for n in napisy)]


@unittest.skipIf(LM is None, "brak tools/walka/luau_mini.py")
class TestJajkaZaRobuxy(unittest.TestCase):
    BEZ_PRODUKTU = {("jajko", 1): 0, ("jajko", 2): 0, ("jajko", 3): 0,    # od 24.12.2026 jajko i sety
                    ("set", 1): 0, ("set", 2): 0, ("set", 3): 0}                    # mają numery w Roblox
    PRODUKTY = {("jajko", 1): 9001, ("jajko", 2): 9005, ("jajko", 3): 9010}

    def test_s1_stan_i_odmowy(self):
        """"stan" → jajkoDozwolone; zakaz i błąd PolicyService = false, a "kup" odmawia z powodem region."""
        for polityka, wolno in ((True, True), (False, False), ("blad", False)):
            s = Serwer(AR.Magazyn(), polityka=polityka, pety=False, kuznia=False, produkty=self.PRODUKTY)
            g = s.dolacz()
            self.assertEqual(s.zdalna(g, "stan"), {"ok": True, "jajkoDozwolone": wolno}, polityka)
            for i in ("jajko1", "jajko5", "jajko10"):
                self.assertEqual(s.zdalna(g, "kup", i), {"ok": True} if wolno else {"ok": False, "powod": "region"}, (polityka, i))
            self.assertEqual(s.okna, [("produkt", 9001), ("produkt", 9005), ("produkt", 9010)] if wolno else [])
        # usługa odpowiada dopiero za trzecim razem — "stan" sam ponawia
        s = Serwer(AR.Magazyn(), polityka=["blad", "blad", True], pety=False, kuznia=False, produkty=self.BEZ_PRODUKTU)
        g = s.dolacz()
        self.assertEqual(s.zdalna(g, "stan"), {"ok": True, "jajkoDozwolone": True})
        # dopóki produkt = 0, zakupu nie ma (okno: COMING SOON); zbyt częste pytanie
        self.assertEqual(s.zdalna(g, "kup", "jajko1"), {"ok": False, "powod": "nieznana"})
        self.assertEqual(s.zdalna(g, "kup", "set_lionheart"), {"ok": False, "powod": "nieznana"})
        s.sw.czas -= 2
        self.assertEqual(s.zdalna(g, "stan")["ok"], True)
        s.sw.czas -= 2
        self.assertEqual(s.zdalna(g, "stan"), {"ok": False, "powod": "za_szybko"})

    def test_s2_paragon_x10_jeden_zapis(self):
        m = AR.Magazyn()
        s = Serwer(m, produkty=self.PRODUKTY, studio=False)
        g = s.dolacz()
        zapisy = len(m.wywolania)
        self.assertEqual(s.paragon(g, 9010, "ZAKUP-A"), "PurchaseGranted")
        self.assertEqual(len(m.wywolania), zapisy + 1, "x10 = jeden zapis profilu")
        kopie = s.kopie(g)
        self.assertEqual(sum(kopie.values()), 10)
        self.assertLessEqual(set(kopie), SZANSE)
        # w magazynie danych jest już wszystko: PurchaseId i pety, nic nie czeka
        prof = m.rekordy[klucz()]["profil"]
        self.assertEqual({k: int(v) for k, v in prof["pety"]["kopie"].items()}, kopie)
        pak = s.pakiet(g)
        self.assertIn("ZAKUP-A", pak["p"])
        self.assertNotIn("j", pak)
        # zdarzenia: wynik losowania, potem podziękowanie
        zd = s.od_sklepu()
        self.assertEqual([(z[0], z[1]) for z in zd], [("jajko", "jajko10"), ("przyznano", "jajko10")])
        self.assertEqual(zd[1][2], 10)
        wyniki = zd[0][2]
        self.assertEqual(len(wyniki), 10)
        self.assertEqual(set(wyniki[0]), {"pet", "nazwa", "rzadkosc", "rzadkoscNazwa", "kolor", "skill", "nowy"})
        self.assertEqual({p: sum(1 for w in wyniki if w["pet"] == p) for p in kopie}, kopie, "pokazane = dane")
        self.assertEqual(sorted(w["pet"] for w in wyniki if w["nowy"]), sorted(kopie), "NEW! raz na gatunek")
        self.assertEqual(s.zakupy, [9010])
        # ten sam paragon jeszcze raz: potwierdzony, bez losowania i bez zdarzeń
        self.assertEqual(s.paragon(g, 9010, "ZAKUP-A"), "PurchaseGranted")
        self.assertEqual((s.kopie(g), len(s.od_sklepu())), (kopie, 2))
        # drugi serwer (nowa sesja): pety są, powtórzony paragon nic nie dodaje
        s.wyjdz(g)
        b = Serwer(m, produkty=self.PRODUKTY, studio=False)
        g2 = b.dolacz()
        self.assertEqual(b.kopie(g2), kopie)
        self.assertEqual(b.paragon(g2, 9010, "ZAKUP-A"), "PurchaseGranted")
        self.assertEqual((b.kopie(g2), b.od_sklepu()), (kopie, []))
        # x1 i x5
        self.assertEqual(b.paragon(g2, 9001, "ZAKUP-B"), "PurchaseGranted")
        self.assertEqual(b.paragon(g2, 9005, "ZAKUP-C"), "PurchaseGranted")
        self.assertEqual(sum(b.kopie(g2).values()), 16)
        self.assertEqual([z[2] for z in b.od_sklepu() if z[0] == "przyznano"], [1, 5])
        self.assertEqual((bez(s.sw.ostrzezenia), bez(b.sw.ostrzezenia)), ([], []))

    def test_s3_blad_zapisu_i_padniecie_serwera(self):
        """Zapis nie wyszedł → paragon czeka i gracz nic nie widzi; ponowiony paragon nie losuje drugi raz."""
        m = AR.Magazyn()
        s = Serwer(m, produkty=self.PRODUKTY, studio=False)
        g = s.dolacz()
        m.bledy = 50
        self.assertEqual(s.paragon(g, 9005, "Z"), "NotProcessedYet")
        kopie = s.kopie(g)
        self.assertEqual((sum(kopie.values()), s.od_sklepu()), (5, []))
        m.bledy = 0
        s.sw.krok(60)
        self.assertEqual(s.paragon(g, 9005, "Z"), "PurchaseGranted")
        self.assertEqual(s.kopie(g), kopie, "bez drugiego losowania")
        self.assertEqual([z[0] for z in s.od_sklepu()], ["jajko", "przyznano"])
        self.assertEqual(len(s.od_sklepu()[0][2]), 5)
        # serwer padł przed udanym zapisem: w magazynie nie ma ani paragonu, ani petów — następny serwer losuje raz
        przed = {k: dict(v) for k, v in m.rekordy.items()}
        m.bledy = 50
        self.assertEqual(s.paragon(g, 9001, "Y"), "NotProcessedYet")
        self.assertEqual(sum(s.kopie(g).values()), 6)
        m.bledy = 0
        self.assertEqual(m.rekordy[klucz()]["profil"]["pety"], przed[klucz()]["profil"]["pety"])
        m.rekordy[klucz()].pop("sesja", None)                         # blokada sesji padniętego serwera wygasła
        b = Serwer(m, produkty=self.PRODUKTY, studio=False)
        g2 = b.dolacz()
        self.assertEqual(sum(b.kopie(g2).values()), 5)
        self.assertEqual(b.paragon(g2, 9001, "Y"), "PurchaseGranted")
        self.assertEqual(sum(b.kopie(g2).values()), 6)

    def test_s4_zakaz_i_brak_serwera_petow(self):
        for polityka in (False, "blad"):
            m = AR.Magazyn()
            s = Serwer(m, polityka=polityka, produkty=self.PRODUKTY, studio=False, kuznia=False)
            g = s.dolacz()
            self.assertEqual(s.paragon(g, 9001), "NotProcessedYet", polityka)
            self.assertEqual((s.kopie(g), s.pakiet(g), s.od_sklepu()), ({}, {}, []), polityka)
        # serwera petów nie ma: nic nie zapisane, paragon przejdzie później
        s = Serwer(AR.Magazyn(), pety=False, kuznia=False, produkty=self.PRODUKTY, studio=False)
        g = s.dolacz()
        self.assertEqual(s.paragon(g, 9001), "NotProcessedYet")
        self.assertEqual((s.pakiet(g), s.od_sklepu()), ({}, []))
        # gracza nie ma na serwerze, nieznany produkt, pusty numer zakupu
        s.wyjdz(g)
        self.assertEqual(s.paragon(g, 9001), "NotProcessedYet")
        g = s.dolacz(102)
        self.assertEqual(s.paragon(g, 777), "NotProcessedYet")
        self.assertEqual(s.paragon(g, 9001, ""), "NotProcessedYet")

    def test_s5_magazyn_petow_odmawia_zakup_nie_ginie(self):
        """Pełny magazyn petów (limit kopii w stanie gracza): zakup jest zapisany w polu j i dochodzi, gdy się da."""
        m = AR.Magazyn()
        s = Serwer(m, produkty=self.PRODUKTY, studio=False)
        g = s.dolacz()
        pety = self.sygnal_petow(s)
        prawdziwy = pety.t.get("OnInvoke")
        odmowa = {"czynna": True}

        def z_odmowa(polecenie, gracz, info=None):
            if polecenie == "dodaj" and odmowa["czynna"]:
                return LM.do_luau({"ok": False, "powod": "limit_petow"})
            w = s.sw.wolaj(prawdziwy, polecenie, gracz, info)
            return w[0] if w else None
        pety.t.set("OnInvoke", z_odmowa)
        self.assertEqual(s.paragon(g, 9005, "Z"), "PurchaseGranted")
        self.assertEqual((s.kopie(g), len(s.pakiet(g)["j"])), ({}, 5))
        czeka = sorted(s.pakiet(g)["j"])
        self.assertEqual(sorted(w["pet"] for w in s.od_sklepu()[0][2]), czeka, "gracz widzi, co wylosował")
        s.petla(31)
        self.assertEqual(sorted(s.pakiet(g)["j"]), czeka, "dalej odmowa — dalej czeka")
        # następna sesja: magazyn przyjmuje, pety dochodzą same przy wejściu, tylko raz
        s.wyjdz(g)
        b = Serwer(m, produkty=self.PRODUKTY, studio=False)
        g2 = b.dolacz()
        b.petla(3)
        self.assertEqual((sum(b.kopie(g2).values()), "j" in b.pakiet(g2)), (5, False))
        b.petla(61)
        self.assertEqual(sum(b.kopie(g2).values()), 5)
        self.assertEqual({k: int(v) for k, v in m.rekordy[klucz()]["profil"]["pety"]["kopie"].items()}, b.kopie(g2))

    @staticmethod
    def sygnal_petow(s):
        return s.inne["Pety"]

    def test_s6_duzo_petow_z_gry_nie_zatrzymuje_zakupu(self):
        """Limit 50 petów (D-203) jest dla jajek za Rybki; zakup za Robuxy przechodzi ponad nim."""
        s = Serwer(AR.Magazyn(), produkty=self.PRODUKTY, studio=False, kuznia=False)
        g = s.dolacz()
        for _ in range(60):
            self.assertTrue(s.sygnal("StanGracza", "Pety", "dodaj", g.t, {"pet": "zoledziak", "zrodlo": "PetyProba", "cel": "jajko_lesne"})["ok"])
        self.assertEqual(s.paragon(g, 9010, "Z"), "PurchaseGranted")
        self.assertEqual(sum(s.kopie(g).values()), 70)

    def test_s7_proba_w_studio_bez_produktu(self):
        """Dopóki produkt = 0: haczyk ProbaParagonu (tylko Studio) z ProductId = −(liczba jajek)."""
        s = Serwer(AR.Magazyn(), kuznia=False, produkty=self.BEZ_PRODUKTU)
        g = s.dolacz()
        f = s.sw.instancje[id(s.sw.uslugi["ServerStorage"].dziecko("SklepRobux"))].dziecko("ProbaParagonu")
        info = LM.do_luau({"PlayerId": 101, "ProductId": -5, "PurchaseId": "proba", "CurrencySpent": 0})
        self.assertEqual(s.sw.wolaj(f.get("OnInvoke"), info)[0], "PurchaseGranted")
        self.assertEqual(sum(s.kopie(g).values()), 5)
        # w wydaniu (IsStudio = false) takiego numeru nie ma
        s = Serwer(AR.Magazyn(), kuznia=False, studio=False, produkty=self.BEZ_PRODUKTU)
        g = s.dolacz()
        self.assertEqual(s.paragon(g, -5), "NotProcessedYet")
        self.assertIsNone(s.sw.uslugi["ServerStorage"].dziecko("SklepRobux"))


@unittest.skipIf(LM is None, "brak tools/walka/luau_mini.py")
class TestSetowZaRobuxy(unittest.TestCase):
    def czesci(self, s, g, sid):
        moje = {p for p in SETY[sid]["przedmioty"]}
        return [e for e in (s.pakiet(g, "kuznia").get("egzemplarze") or []) if e["id"] in moje]

    def test_s8_set_raz_na_konto(self):
        m = AR.Magazyn()
        s = Serwer(m, pety=False)
        g = s.dolacz()
        s.petla(2)
        self.assertEqual(self.czesci(s, g, "set_lionheart"), [])
        g.ustaw("SetLionheart", True)                                # atrybut nadaje Przepustki po zakupie karnetu
        s.petla(2)
        cz = self.czesci(s, g, "set_lionheart")
        self.assertEqual(sorted(e["id"] for e in cz), sorted(SETY["set_lionheart"]["przedmioty"]))
        self.assertEqual({o for e in cz for o in e["oceny"].values()}, {SETY["set_lionheart"]["oceny"]})
        self.assertEqual([e["rozrzut"] for e in cz if "rozrzut" in e], [SETY["set_lionheart"]["rozrzut"]])
        self.assertEqual(s.od_sklepu(), [["przyznano", "set_lionheart", 7]])
        self.assertEqual(s.pakiet(g)["z"], {"set_lionheart": True})
        prof = m.rekordy[klucz()]["profil"]
        self.assertIn("set_lionheart", str(prof), "zapis od razu po przyznaniu")
        s.petla(65)
        self.assertEqual((len(self.czesci(s, g, "set_lionheart")), len(s.od_sklepu())), (7, 1))
        # flaga z przepadła (np. zapis pakietu sklepu odrzucony): kuźnia i tak nic nie dubluje
        pak = s.pakiet(g)
        pak.pop("z")
        s.sygnal("StanGracza", "DanePakietu", "zapisz", g.t, "sklep_robux", pak)
        s.petla(31)
        self.assertEqual((len(self.czesci(s, g, "set_lionheart")), len(s.od_sklepu())), (7, 1))
        self.assertEqual(s.pakiet(g)["z"], {"set_lionheart": True})
        # nowa sesja z karnetem: bez drugiego setu i bez napisu
        s.wyjdz(g)
        b = Serwer(m, pety=False)
        g2 = b.dolacz()
        g2.ustaw("SetLionheart", True)
        b.petla(31)
        self.assertEqual((len(self.czesci(b, g2, "set_lionheart")), b.od_sklepu()), (7, []))
        # sprzedaż: 1 Rybka za część, set nie wraca — nawet po skasowaniu flagi
        rybki = g2.atrybuty.get("Gold") or 0
        w = b.kuznia_zdalna(g2, "sprzedaj", [e["uid"] for e in self.czesci(b, g2, "set_lionheart")], True)
        self.assertTrue(w.get("ok"), w)
        zostalo = len(self.czesci(b, g2, "set_lionheart"))
        self.assertLessEqual(zostalo, 1, "ostatniej broni klasy sprzedać się nie da")
        b.sw.krok(3)
        self.assertEqual((g2.atrybuty.get("Gold") or 0) - rybki, 7 - zostalo)
        pak = b.pakiet(g2)
        pak.pop("z", None)
        b.sygnal("StanGracza", "DanePakietu", "zapisz", g2.t, "sklep_robux", pak)
        b.petla(31)
        self.assertEqual(len(self.czesci(b, g2, "set_lionheart")), zostalo)

    def test_s9_pelny_plecak_i_inna_klasa(self):
        """Pełny plecak: tyle części, ile się mieści, jeden napis „zrób miejsce”, reszta sama po zwolnieniu miejsca. Set
        Wojownika kupiony Magiem też trafia do plecaka (założy go postać tej klasy)."""
        DK = dane_kuzni()
        pid, maks = DK["pule"]["mag"]["Weapon"]["las"][0], DK["egzemplarzeMaks"]
        egz = [{"uid": "K%d" % i, "id": pid, "rzadkosc": "common", "kraina": "las", "kiedy": 1, "statystyki": {"bron": 5},
                "oceny": {"bron": "F"}} for i in range(1, maks - 2)]                    # zostają 3 wolne miejsca
        m = AR.Magazyn()
        a = Serwer(m, pety=False, kuznia=False)                                         # profil z prawie pełnym plecakiem
        g = a.dolacz(klasa="Mage")
        self.assertEqual(a.sygnal("StanGracza", "DanePakietu", "zapisz", g.t, "kuznia",
                                  {"egzemplarze": egz, "nastepny": maks + 5}), {"ok": True})
        a.wyjdz(g)
        s = Serwer(m, pety=False)
        g = s.dolacz(klasa="Mage")
        g.ustaw("SetLionheart", True)
        s.petla(2)
        self.assertEqual(len(self.czesci(s, g, "set_lionheart")), 3)
        self.assertEqual(s.od_sklepu(), [["przyznano", "set_lionheart", 3], ["set_pelno", "set_lionheart", 4]])
        self.assertNotIn("z", s.pakiet(g), "set jeszcze niecały")
        s.petla(65)
        self.assertEqual((len(self.czesci(s, g, "set_lionheart")), len(s.od_sklepu())), (3, 2), "napis raz na sesję")
        w = s.kuznia_zdalna(g, "sprzedaj", ["K%d" % i for i in range(1, 11)], True)
        self.assertEqual(len(w["sprzedane"]), 10, w)
        s.petla(31)
        self.assertEqual(len(self.czesci(s, g, "set_lionheart")), 7)
        self.assertEqual(s.od_sklepu()[2:], [["przyznano", "set_lionheart", 4]])
        self.assertEqual(s.pakiet(g)["z"], {"set_lionheart": True})
        self.assertEqual(len({e["uid"] for e in self.czesci(s, g, "set_lionheart")}), 7)

    def test_s09b_set_innej_klasy_nie_do_kupienia(self):
        """Karol 26.12.2026: setu innej klasy nie da się kupić — serwer odmawia i nie otwiera okna zakupu."""
        s = Serwer(AR.Magazyn(), pety=False, produkty={("set", 1): 555, ("set", 2): 556})
        g = s.dolacz()
        for klasa, wynik in (("Mage", "klasa"), ("Scout", "klasa"), (None, "klasa"), ("Warrior", None)):
            g.ustaw("Class", klasa)
            s.petla(2)
            self.assertEqual(s.zdalna(g, "kup", "set_lionheart"), {"ok": False, "powod": wynik} if wynik else {"ok": True}, klasa)
        self.assertEqual(s.okna, [("pass", 555)])

    def test_s10_przepustki_daja_atrybut_setu(self):
        """Prawdziwy Przepustki: karnet setu (numer > 0) nadaje atrybut; „przyznano” wysyła dopiero SklepRobux."""
        s = Serwer(AR.Magazyn(), pety=False, produkty={("set", 1): 555, ("set", 2): 556}, posiada=(556,))
        LT.wykonaj(s.sw.it, PRZEPUSTKI, "Przepustki.server.luau")
        g = s.dolacz()
        self.assertEqual((g.atrybuty.get("SetKitsune"), g.atrybuty.get("SetLionheart")), (True, None), "karnet z konta")
        self.assertEqual(s.zdalna(g, "kup", "set_kitsune"), {"ok": False, "powod": "masz_juz"})
        self.assertEqual(s.zdalna(g, "kup", "set_lionheart"), {"ok": True})
        self.assertEqual(s.okna, [("pass", 555)])
        s.po_zakupie.odpal(g.t, 555.0, True)
        self.assertEqual(g.atrybuty.get("SetLionheart"), True)
        self.assertEqual(s.od_sklepu(), [], "części jeszcze nie ma w plecaku")
        s.petla(2)
        self.assertEqual(sorted(s.od_sklepu()), [["przyznano", "set_kitsune", 6], ["przyznano", "set_lionheart", 7]])


@unittest.skipIf(LM is None, "brak tools/walka/luau_mini.py")
class TestMikstur(unittest.TestCase):
    """D-353 (Paweł 26.12.2026): mikstury na 15 minut gry (EXP, Diamenty, statystyki), mocniejszy VIP."""
    NUMERY = {("poz", "exp15"): 7015, ("poz", "gems15"): 7115, ("poz", "stats15"): 7215}

    def serwer(self, m=None, **k):
        return Serwer(m or AR.Magazyn(), pety=False, kuznia=False, produkty=self.NUMERY, **k)

    def reszta(self, s, g, atrybut):
        k = g.atrybuty.get(atrybut)
        return 0 if k is None else k - LM.z_luau(s.sw.wolaj(s.sw.workspace.t.get("GetServerTimeNow"), s.sw.workspace.t)[0])

    def walka(self, s, g, wynik="wygrana", gemy=0):
        """przyrost Diamentów po jednej walce"""
        a = g.atrybuty.get("Gems") or 0
        lup = {"zloto": 100, "doswiadczenie": 0, "tokeny_krainy": 0, "gemy": gemy, "shard_ewolucji": 0, "kraina": "las"}
        w = s.sygnal("StanGracza", "PrzyznajLup", g.t, {"lup": lup, "wynik": wynik, "czas": 0.0, "zrodlo": "LasPasGra",
                                                        "gatunek": "lesny_slime", "poziom": 1})
        self.assertTrue(w and w.get("ok", True), w)
        s.sw.krok(D["publikacja"]["zapas_s"] + 0.5)
        return (g.atrybuty.get("Gems") or 0) - a

    def modyfikator(self, s, g):
        w = s.sygnal("StanGracza", "SterowanieSerwera", "stan", g.t)
        return "sklep_mikstura" in str(w["zrodlaModyfikatorow"]), w["modyfikatory"]["procent"].get("Strength", 0)

    def test_m1_oferta(self):
        poz = {p["id"]: (s["id"], p) for s in DANE["Sekcje"] for p in s["pozycje"]}
        self.assertEqual([s["id"] for s in DANE["Sekcje"]][-2:], ["Potions", "Gems"])
        self.assertEqual({i for i, (s, _p) in poz.items() if s == "Potions"}, {"exp15", "gems15", "stats15"})
        self.assertEqual({i for i, (s, _p) in poz.items() if s == "Passes"}, {"vip", "exp2x", "autopass", "skippass"})
        self.assertEqual({p["boost"] for _s, p in poz.values() if "boost" in p}, set(DANE["BOOSTY"]))
        self.assertEqual(sorted(DANE["BOOSTY_KOLEJNOSC"]), sorted(DANE["BOOSTY"]))
        for i in ("exp15", "gems15", "stats15"):
            p = poz[i][1]
            self.assertEqual(p["boostS"], 900)
            self.assertIn("15 min", p["opis"])
            self.assertEqual(p.get("losowanie", False), i == "gems15", i + ": Diamenty kupują losowania — zakaz PolicyService")
        self.assertEqual(DANE["BOOSTY"]["gemy"]["mnoznik"], 2)
        self.assertIn("Double Diamonds", poz["gems15"][1]["opis"])
        self.assertIn("+%d%%" % round(DANE["BOOSTY"]["staty"]["procent"] * 100), poz["stats15"][1]["opis"])
        # opisy VIP mówią to, co daje serwer
        for napis in ("opis", "opisBezDiamentow"):
            self.assertIn("+%d%% EXP" % round(DANE["PREMIE_XP"]["Vip"] * 100), poz["vip"][1][napis])
            self.assertIn("%d min of 2X EXP" % (DANE["VIP"]["boostDziennieS"] // 60), poz["vip"][1][napis])
        self.assertIn("%d Diamonds" % DANE["VIP"]["gemyDziennie"], poz["vip"][1]["opis"])
        self.assertNotIn("Diamond", poz["vip"][1]["opisBezDiamentow"])

    def test_m2_mikstury_naraz_i_zapis(self):
        m = AR.Magazyn()
        s = self.serwer(m)
        g = s.dolacz()
        s.petla(2)
        self.assertEqual(s.paragon(g, 7015, "A"), "PurchaseGranted")
        self.assertEqual(s.paragon(g, 7115, "B"), "PurchaseGranted")
        self.assertAlmostEqual(self.reszta(s, g, "BoostXPDo"), 900, delta=12)
        self.assertAlmostEqual(self.reszta(s, g, "BoostGemyDo"), 900, delta=12)
        self.assertEqual(s.paragon(g, 7015, "A"), "PurchaseGranted", "powtórzony paragon")
        self.assertLess(self.reszta(s, g, "BoostXPDo"), 901, "bez drugiego doliczenia")
        self.assertEqual(s.paragon(g, 7115, "C"), "PurchaseGranted")
        self.assertAlmostEqual(self.reszta(s, g, "BoostGemyDo"), 1800, delta=25)
        # wycofana mikstura 30 min: paragon sprzed zmiany sklepu nadal działa, w sklepie jej nie ma
        self.assertEqual(s.paragon(g, 3748111936, "D"), "PurchaseGranted")
        self.assertAlmostEqual(self.reszta(s, g, "BoostXPDo"), 2700, delta=35)
        self.assertFalse(s.zdalna(g, "kup", "exp30")["ok"])
        s.petla(2)
        self.assertEqual((g.atrybuty.get("PremiaXPSklep"), g.atrybuty.get("PremiaGemowSklep")), (1, 1))
        s.petla(65)
        rx, rg = self.reszta(s, g, "BoostXPDo"), self.reszta(s, g, "BoostGemyDo")
        s.wyjdz(g)
        b = self.serwer(m)                                            # czas liczy się tylko w grze
        g2 = b.dolacz()
        b.petla(2)
        self.assertAlmostEqual(self.reszta(b, g2, "BoostXPDo"), rx, delta=35)
        self.assertAlmostEqual(self.reszta(b, g2, "BoostGemyDo"), rg, delta=35)
        # Diamenty kończą się pierwsze, EXP trwa dalej, pole bg znika z profilu
        b.petla(int(self.reszta(b, g2, "BoostGemyDo")) + 8)
        self.assertEqual((g2.atrybuty.get("BoostGemyDo"), g2.atrybuty.get("PremiaGemowSklep"), g2.atrybuty.get("PremiaXPSklep")),
                         (None, None, 1))
        pak = b.pakiet(g2)
        self.assertNotIn("bg", pak)
        self.assertGreater(pak["b"], 0)

    def test_m3_diamenty_za_wygrana(self):
        s = self.serwer()
        g = s.dolacz()
        s.petla(2)
        self.assertEqual(self.walka(s, g), 0)
        s.paragon(g, 7115, "A")
        s.petla(2)
        self.assertEqual(self.walka(s, g), 0, "2X niczego nie dodaje do walki bez Diamentów")
        self.assertEqual(self.walka(s, g, gemy=2), 4, "2X Diamentów z łupu")
        przed, lv = g.atrybuty.get("Gems") or 0, g.atrybuty.get("Level") or 1
        g.ustaw("Level", lv + 1)
        self.assertEqual((g.atrybuty.get("Gems") or 0) - przed, 2 * D["gemy"]["za_poziom"], "2X także za poziom")
        self.assertEqual(self.walka(s, g, wynik="przegrana"), 0, "tylko wygrane walki")

    def test_m4_statystyki(self):
        s = self.serwer()
        g = s.dolacz()
        s.petla(2)
        self.assertEqual(self.modyfikator(s, g), (False, 0))
        s.paragon(g, 7215, "A")
        s.petla(3)
        self.assertEqual(self.modyfikator(s, g), (True, 0.1))
        s.petla(int(self.reszta(s, g, "BoostStatyDo")) + 5)
        self.assertEqual(self.modyfikator(s, g), (False, 0), "po 15 minutach premia znika")

    def test_m6_zakaz_losowan(self):
        for polityka in (False, "blad"):
            s = self.serwer(polityka=polityka)
            g = s.dolacz()
            self.assertEqual(s.zdalna(g, "kup", "gems15"), {"ok": False, "powod": "region"}, polityka)
            for i in ("exp15", "stats15"):
                self.assertEqual(s.zdalna(g, "kup", i), {"ok": True}, (polityka, i))
        s = self.serwer()
        g = s.dolacz()
        self.assertEqual(s.zdalna(g, "kup", "gems15"), {"ok": True})
        self.assertEqual(s.okna, [("produkt", 7115)])

    def test_m5_vip_raz_na_dzien(self):
        V = DANE["VIP"]
        for polityka in (True, False):
            m = AR.Magazyn()
            s = self.serwer(m, polityka=polityka)
            g = s.dolacz()
            gemy = g.atrybuty.get("Gems") or 0
            g.ustaw("Vip", True)
            s.petla(3)
            dostal = V["gemyDziennie"] if polityka else 0
            self.assertEqual((g.atrybuty.get("Gems") or 0) - gemy, dostal, polityka)
            self.assertAlmostEqual(self.reszta(s, g, "BoostXPDo"), V["boostDziennieS"], delta=5)
            self.assertAlmostEqual(g.atrybuty.get("PremiaXPSklep"), 1 + DANE["PREMIE_XP"]["Vip"])
            self.assertEqual([x[0] for x in s.od_sklepu()], ["vip_dzienne"])
            r = self.reszta(s, g, "BoostXPDo")
            s.petla(65)
            self.assertLess(self.reszta(s, g, "BoostXPDo"), r, "tego samego dnia drugiej mikstury nie ma")
            self.assertEqual(len(s.od_sklepu()), 1)
            s.wyjdz(g)
            b = self.serwer(m, polityka=polityka)                     # powrót tego samego dnia
            g2 = b.dolacz()
            g2.ustaw("Vip", True)
            b.petla(35)
            self.assertEqual(b.od_sklepu(), [], polityka)
            self.assertLess(self.reszta(b, g2, "BoostXPDo"), V["boostDziennieS"])


if __name__ == "__main__":
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    unittest.main()
