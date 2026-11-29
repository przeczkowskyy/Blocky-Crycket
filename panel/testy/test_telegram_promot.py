# -*- coding: utf-8 -*-
"""Komenda /promot na Telegramie (29.11.2026): polecenia dla agenta osoby tego komputera, kolejka uwag od innych,
odpowiedź agenta na telefon (bc/telegram.py + bc/promoty.py, konsola narzedzia/promoty.py).

Uruchomienie (z katalogu panel/):  python -B -m unittest testy.test_telegram_promot
Bez sieci i bez prawdziwego Claude: API Telegrama to atrapa (testy/atrapa_telegrama.py), agent.uruchom_polecenie
i agent.stan_watku są podmienione, właściciel komputera (promoty.wlasciciel) i konfiguracja — też. Token zmyślony.
"""
import contextlib
import importlib.util
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

sys.dont_write_bytecode = True
PANEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PANEL not in sys.path:
    sys.path.insert(0, PANEL)

from testy.atrapa_telegrama import AtrapaTelegrama, wiadomosc  # noqa: E402
from bc import agent, promoty, rdzen, telegram  # noqa: E402
from bc.rdzen import BladHTTP  # noqa: E402
from testy.test_zapis import _zadanie  # noqa: E402

TOKEN = "654321:TEST-zmyslony-token-promot-abc"
GRUPA = -1002
KAROL, PAWEL, OBCY = 111, 222, 333
USTAWIENIA = {"token": TOKEN, "bot": "karola_test_bot", "osoby": {str(KAROL): "Karol", str(PAWEL): "Paweł"},
              "grupy": {str(GRUPA): "B&C zespół"}}


class Baza(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.atrapa = AtrapaTelegrama(TOKEN).start()

    @classmethod
    def tearDownClass(cls):
        cls.atrapa.stop()

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="bc_test_promot_")
        self.logi = []
        self.wlasc = "Karol"
        self.cfg = {"wlaczony": True, "od_innych": "kolejka"}
        self.uruchomione = []
        self.stany = {}
        self.zajety = False
        stary_cfg = rdzen.konfiguracja

        def uruchom(tekst, kto, tytul=None, watek=None, tryb="praca", katalogi=None, zestaw=None, zdalnie=None):
            if self.zajety:
                raise BladHTTP(409, "Agent pracuje już w 2 wątkach naraz. Spróbuj za chwilę.")
            wid = "w-%d" % (len(self.uruchomione) + 1)
            self.uruchomione.append({"tekst": tekst, "kto": kto, "tytul": tytul, "tryb": tryb, "zdalnie": zdalnie,
                                     "watek": wid, "zestaw": zestaw})
            self.stany[wid] = {"trwa": True, "ostatnia_odpowiedz": None, "blad": None}
            return {"watek": wid, "nr": 1, "od": 1, "tryb": tryb}

        self.latki = [
            mock.patch.object(telegram, "_plik_ustawien", lambda: os.path.join(self.tmp, "telegram.json")),
            mock.patch.object(telegram, "_plik_stanu", lambda: os.path.join(self.tmp, "telegram_stan.json")),
            mock.patch.object(promoty, "plik", lambda: os.path.join(self.tmp, "promoty.json")),
            mock.patch.object(promoty, "wlasciciel", lambda: self.wlasc),
            mock.patch.object(rdzen, "log", lambda *a: self.logi.append(" ".join(str(x) for x in a))),
            mock.patch.object(rdzen, "konfiguracja", lambda: dict(stary_cfg(), telegram_agent=dict(self.cfg))),
            mock.patch.object(agent, "uruchom_polecenie", uruchom),
            mock.patch.object(agent, "stan_watku", lambda wid: self.stany.get(wid)),
        ]
        for l in self.latki:
            l.start()
        self.ustaw(USTAWIENIA)
        self.atrapa.wyczysc()
        self.atrapa.awaria.clear()
        with self.atrapa.cond:
            self.atrapa.nastepna_wiadomosc = 700
        self.bot = telegram.Bot(api=self.atrapa.adres, synchronicznie=True)

    def tearDown(self):
        for l in reversed(self.latki):
            l.stop()
        telegram._ust_pamiec.update(stan=None, dane=None)
        shutil.rmtree(self.tmp, ignore_errors=True)
        for linia in self.logi:                                # token i treść poleceń nigdy w logu
            self.assertNotIn(TOKEN, linia)
            self.assertNotIn(TOKEN.split(":")[1], linia)
            self.assertNotIn("TAJNE", linia)

    def ustaw(self, dane):
        with open(os.path.join(self.tmp, "telegram.json"), "w", encoding="utf-8") as f:
            json.dump(dane, f, ensure_ascii=False)
        telegram._ust_pamiec.update(stan=None, dane=None)

    def napisz(self, tekst, od=KAROL, czat=GRUPA, nr=50, prywatna=False):
        self.bot.przetworz(wiadomosc(czat, od, tekst, prywatna=prywatna, nr=nr), telegram.ustawienia())

    def wyslane(self):
        return self.atrapa.zadania("sendMessage")

    def teksty(self):
        return [p["text"] for p in self.wyslane()]

    def skoncz(self, wid, odp=None, blad=None):
        self.stany[wid] = {"trwa": False, "ostatnia_odpowiedz": odp, "blad": blad}


class TestWlasciciel(Baza):
    def test_wlasciciel_uruchamia_i_dostaje_odpowiedz(self):
        self.napisz("/promot Karol zrób TAJNE porządki\ndruga linia", nr=51)
        self.assertEqual(len(self.uruchomione), 1)
        u = self.uruchomione[0]
        self.assertEqual((u["kto"], u["tryb"], u["zdalnie"], u["zestaw"]), ("Karol", "praca", True, None))
        self.assertTrue(u["tytul"].startswith("Telegram: zrób TAJNE porządki"))
        self.assertIn("zrób TAJNE porządki\ndruga linia", u["tekst"])
        self.assertIn("Polecenie z Telegrama", u["tekst"])
        self.assertIn("pójdzie na telefon", u["tekst"])
        self.assertIn("bez ścieżek z komputera", u["tekst"])
        w = self.wyslane()[-1]
        self.assertEqual((w["chat_id"], w["reply_to_message_id"]), (GRUPA, 51))
        self.assertNotIn("parse_mode", w)
        self.assertIn("Przyjąłem polecenie — agent Karola pracuje", w["text"])
        self.assertEqual(len(promoty.przebiegi()), 1)
        self.assertEqual(self.bot.sprawdz_przebiegi(), 0)       # agent jeszcze pracuje
        self.assertEqual(len(self.wyslane()), 1)
        self.skoncz("w-1", odp="## Gotowe\n\n- **Zrobione** w C:\\Users\\jan\\OneDrive\\x\\plik.md\n- `kod` i "
                               "/Users/pawel/Desktop/a.txt")
        self.assertEqual(self.bot.sprawdz_przebiegi(), 1)
        w = self.wyslane()[-1]
        self.assertEqual((w["chat_id"], w["reply_to_message_id"]), (GRUPA, 51))
        self.assertTrue(w["text"].startswith("Agent Karola:\n\nGotowe"), w["text"])
        for zle in ("jan", "/Users/pawel", "**", "##", "`"):
            self.assertNotIn(zle, w["text"])
        self.assertIn("Zrobione w ~\\OneDrive", w["text"])
        self.assertEqual(promoty.przebiegi(), [])
        self.assertEqual(self.bot.sprawdz_przebiegi(), 0)       # wysłane raz

    def test_alias_adresat_wielkosc_liter_i_linie(self):
        self.napisz("/prompt karol jeden")
        self.napisz("/promot@karola_test_bot KAROL: dwa")
        self.napisz("/PROMOT\nKarol\ntrzy\ncztery")
        self.assertEqual([u["tytul"] for u in self.uruchomione],
                         ["Telegram: jeden", "Telegram: dwa", "Telegram: trzy cztery"])
        self.assertIn("trzy\ncztery", self.uruchomione[2]["tekst"])

    def test_dluga_odpowiedz_ucieta(self):
        self.napisz("/promot Karol napisz dużo")
        self.skoncz("w-1", odp="słowo " * 3000)
        self.bot.sprawdz_przebiegi()
        t = self.teksty()[-1]
        self.assertLessEqual(len(t), promoty.MAX_ODPOWIEDZ)
        self.assertIn("odpowiedź ucięta — całość w panelu", t)
        self.assertIn("Telegram: napisz dużo", t)

    def test_blad_limit_i_wątek_zniknal(self):
        self.napisz("/promot Karol a")
        self.napisz("/promot Karol b")
        self.skoncz("w-1", blad="Wyczerpany limit subskrypcji Claude. Spróbuj później.\n\nstderr C:\\Users\\jan\\x")
        self.stany.pop("w-2")
        self.assertEqual(self.bot.sprawdz_przebiegi(), 2)
        t1, t2 = self.teksty()[-2:]
        self.assertEqual(t1, "Agent Karola nie skończył: Wyczerpany limit subskrypcji Claude. Spróbuj później.")
        self.assertIn("wątek zniknął", t2)

    def test_blad_sieci_przy_odpowiedzi_ponawia(self):
        self.napisz("/promot Karol a")
        self.skoncz("w-1", odp="OK")
        self.atrapa.awaria["sendMessage"] = "500"
        self.assertEqual(self.bot.sprawdz_przebiegi(), 0)
        self.assertEqual(promoty.przebiegi()[0]["proby"], 1)
        self.atrapa.awaria.clear()
        self.assertEqual(self.bot.sprawdz_przebiegi(), 1)
        self.assertEqual(self.teksty()[-1], "Agent Karola:\n\nOK")
        self.assertEqual(promoty.przebiegi(), [])

    def test_zajety_agent_dopisuje_do_kolejki(self):
        self.zajety = True
        self.napisz("/promot Karol zrób to później")
        self.assertIn("jest teraz zajęty", self.teksty()[-1])
        self.assertIn("nr 1", self.teksty()[-1])
        self.assertEqual([w["tekst"] for w in promoty.kolejka()], ["zrób to później"])
        self.napisz("/uruchom 1")                              # dalej zajęty — uwaga zostaje
        self.assertIn("Uwaga zostaje w kolejce", self.teksty()[-1])
        self.assertEqual(len(promoty.kolejka()), 1)
        self.zajety = False
        self.napisz("/uruchom 1")
        self.assertEqual(len(self.uruchomione), 1)
        self.assertEqual(promoty.kolejka(), [])

    def test_pusta_tresc_i_pomoc(self):
        self.napisz("/promot")
        self.assertIn("/promot Imię treść", self.teksty()[-1])
        self.napisz("/promot Karol")
        self.assertIn("/promot Imię treść", self.teksty()[-1])
        self.napisz("/promot Zenek coś")
        self.assertIn("Nie znam osoby „Zenek”", self.teksty()[-1])
        n = len(self.wyslane())
        self.napisz("/promot", od=PAWEL)                       # w grupie pomoc da bot Pawła
        self.assertEqual(len(self.wyslane()), n)
        self.napisz("/pomoc")
        for k in ("/promot Imię treść", "/kolejka", "/uruchom N", "/usun N"):
            self.assertIn(k, self.teksty()[-1])
        self.assertEqual(self.uruchomione, [])

    def test_za_dlugie(self):
        self.napisz("/promot Karol " + "x" * (promoty.max_tresc() + 1))
        self.assertIn("za długie", self.teksty()[-1])
        self.assertEqual(self.uruchomione, [])


class TestDwaBoty(Baza):
    def test_cudze_imie_w_grupie_cisza_prywatnie_informacja(self):
        self.napisz("/promot Pawel zrób coś")                  # bot Karola, polecenie dla agenta Pawła
        self.napisz("/promot paweł zrób coś", od=PAWEL)
        self.assertEqual(self.wyslane(), [])
        self.napisz("/promot Paweł zrób coś", czat=KAROL, prywatna=True)
        self.assertIn("Ten bot obsługuje agenta Karola", self.teksty()[-1])
        self.assertIn("bot Pawła", self.teksty()[-1])
        self.assertEqual(self.uruchomione, [])
        self.assertEqual(promoty.kolejka(), [])

    def test_bot_pawla_obsluguje_pawla(self):
        self.wlasc = "Paweł"
        self.ustaw(dict(USTAWIENIA, bot="pawla_test_bot"))
        self.napisz("/promot Karol x")
        self.assertEqual(self.wyslane(), [])
        self.napisz("/promot Pawel sprawdź mapę", od=PAWEL)
        self.assertEqual(self.uruchomione[0]["kto"], "Paweł")
        self.assertIn("agent Pawła pracuje", self.teksty()[-1])

    def test_komenda_do_innego_bota_cisza(self):
        self.napisz("/promot@pawla_test_bot Karol x")
        self.napisz("/kolejka@pawla_test_bot")
        self.assertEqual(self.wyslane(), [])
        self.ustaw(dict(USTAWIENIA, bot=""))                   # bot nie zna swojej nazwy (atrapa nie ma getMe)
        self.napisz("/promot@ktorykolwiek_bot Karol x")
        self.assertEqual(self.wyslane(), [])
        self.assertEqual(self.uruchomione, [])
        self.napisz("/promot Karol bez adresata")
        self.assertEqual(len(self.uruchomione), 1)

    def test_nazwa_z_getme(self):
        self.ustaw(dict(USTAWIENIA, bot=""))
        with mock.patch.object(self.bot, "_wywolaj", lambda metoda, pola, **kw: {"username": "karola_test_bot"}):
            self.bot._poznaj_nazwe(telegram.ustawienia())
        self.assertEqual(self.bot.nazwa_bota(), "karola_test_bot")
        self.napisz("/promot@karola_test_bot Karol x")
        self.assertEqual(len(self.uruchomione), 1)
        self.napisz("/promot@pawla_test_bot Karol x")
        self.assertEqual(len(self.uruchomione), 1)

    def test_nieznany_nadawca(self):
        self.napisz("/promot Karol x", od=OBCY)
        self.assertIn("Nie znam Cię", self.teksty()[-1])
        n = len(self.wyslane())
        self.napisz("/promot Karol x", od=OBCY, czat=OBCY, prywatna=True)   # rozmowa prywatna spoza listy: nic
        self.napisz("/kolejka", od=OBCY)                       # grupa: komenda kolejki obcego — cisza
        self.assertEqual(len(self.wyslane()), n)
        self.assertEqual(self.uruchomione, [])

    def test_nieznany_wlasciciel_komputera(self):
        self.wlasc = None
        self.napisz("/promot Karol x")                         # grupa: może odpowiedzieć drugi bot — cisza
        self.assertEqual(self.wyslane(), [])
        self.napisz("/promot Karol x", czat=KAROL, prywatna=True)
        self.assertIn("git config bc.osoba", self.teksty()[-1])
        self.assertEqual(self.uruchomione, [])


class TestOdInnych(Baza):
    def test_wylaczone(self):
        self.cfg["wlaczony"] = False
        self.napisz("/promot Karol x")
        self.assertIn("Agent Karola nie przyjmuje poleceń z Telegrama", self.teksty()[-1])
        self.assertIn("telegram_agent.wlaczony", self.teksty()[-1])
        self.napisz("/promot Karol x", od=PAWEL)
        self.assertIn("nie przyjmuje", self.teksty()[-1])
        self.assertEqual(self.uruchomione, [])
        self.assertEqual(promoty.kolejka(), [])

    def test_inny_w_grupie_do_kolejki_ze_wzmianka(self):
        self.napisz("/promot Karol popraw TAJNE przyciski\nw menu", od=PAWEL, nr=61)
        self.assertEqual(self.uruchomione, [])
        k = promoty.kolejka()
        self.assertEqual(len(k), 1)
        self.assertEqual((k[0]["kto"], k[0]["dla"], k[0]["tekst"], k[0]["czat"], k[0]["wiadomosc"], k[0]["prywatna"]),
                         ("Paweł", "Karol", "popraw TAJNE przyciski\nw menu", GRUPA, 61, False))
        w = self.wyslane()[-1]
        self.assertEqual((w["chat_id"], w["reply_to_message_id"], w["parse_mode"]), (GRUPA, 61, "HTML"))
        self.assertIn("Zapisałem uwagę od Pawła dla agenta Karola (nr 1 w kolejce).", w["text"])
        self.assertIn('<a href="tg://user?id=%d">Karol</a>' % KAROL, w["text"])
        self.assertIn("/uruchom 1", w["text"])
        self.assertEqual(len(self.wyslane()), 1)

    def test_inny_prywatnie_powiadamia_wlasciciela(self):
        self.napisz("/promot Karol uwaga z rozmowy", od=PAWEL, czat=PAWEL, prywatna=True)
        do_pawla, do_karola = self.wyslane()[-2:]
        self.assertEqual(do_pawla["chat_id"], PAWEL)
        self.assertIn("Zapisałem uwagę od Pawła dla agenta Karola", do_pawla["text"])
        self.assertEqual(do_karola["chat_id"], KAROL)
        self.assertIn("Paweł zostawił uwagę dla Twojego agenta (nr 1 w kolejce): „uwaga z rozmowy”", do_karola["text"])
        # właściciel bez numeru w ustawieniach bota → powiadomienie idzie do grupy zespołu
        self.ustaw(dict(USTAWIENIA, osoby={str(PAWEL): "Paweł"}))
        self.napisz("/promot Karol druga", od=PAWEL, czat=PAWEL, prywatna=True)
        self.assertEqual(self.wyslane()[-1]["chat_id"], GRUPA)
        self.assertIn("(nr 2 w kolejce)", self.teksty()[-1])

    def test_od_innych_uruchom_i_odrzuc(self):
        self.cfg["od_innych"] = "uruchom"
        self.napisz("/promot Karol zrób od razu", od=PAWEL)
        self.assertEqual(self.uruchomione[0]["kto"], "Paweł")
        self.assertIn("To polecenie od: Paweł", self.uruchomione[0]["tekst"])
        self.assertIn("Przyjąłem uwagę od Pawła — agent Karola pracuje", self.teksty()[-1])
        self.cfg["od_innych"] = "odrzuc"
        self.napisz("/promot Karol jeszcze raz", od=PAWEL)
        self.assertIn("nie przyjmuje poleceń od innych osób", self.teksty()[-1])
        self.assertEqual(len(self.uruchomione), 1)
        self.assertEqual(promoty.kolejka(), [])


class TestKolejka(Baza):
    def test_kolejka_uruchom_usun(self):
        for t in ("pierwsza uwaga", "druga uwaga\nz linią", "trzecia"):
            self.napisz("/promot Karol " + t, od=PAWEL)
        self.napisz("/kolejka")
        t = self.teksty()[-1]
        self.assertTrue(t.startswith("Uwagi dla agenta Karola: 3"), t)
        self.assertIn("1. Paweł, ", t)
        self.assertIn(": druga uwaga z linią", t)
        self.assertIn("3. Paweł", t)
        n = len(self.wyslane())
        self.napisz("/kolejka", od=PAWEL)                      # grupa: kolejka nie jego agenta — cisza
        self.napisz("/uruchom 1", od=PAWEL)
        self.assertEqual(len(self.wyslane()), n)
        self.napisz("/kolejka", od=PAWEL, czat=PAWEL, prywatna=True)
        self.assertIn("Ten bot obsługuje agenta Karola", self.teksty()[-1])
        self.napisz("/uruchom 2", nr=90)
        self.assertEqual(len(self.uruchomione), 1)
        u = self.uruchomione[0]
        self.assertEqual(u["kto"], "Karol")
        self.assertIn("To uwaga od: Paweł", u["tekst"])
        self.assertIn("druga uwaga\nz linią", u["tekst"])
        self.assertIn("Przyjąłem uwagę od Pawła", self.teksty()[-1])
        self.assertEqual([w["tekst"] for w in promoty.kolejka()], ["pierwsza uwaga", "trzecia"])
        self.napisz("/usun 1")
        self.assertIn("Usunąłem uwagę nr 1 (od Pawła): „pierwsza uwaga”", self.teksty()[-1])
        self.assertEqual([w["tekst"] for w in promoty.kolejka()], ["trzecia"])
        self.napisz("/usun 9")
        self.assertIn("Nie ma uwagi nr 9", self.teksty()[-1])
        self.napisz("/uruchom")
        self.assertIn("Podaj numer uwagi", self.teksty()[-1])
        self.skoncz("w-1", odp="Zrobione.")
        self.bot.sprawdz_przebiegi()
        self.assertEqual(self.wyslane()[-1]["reply_to_message_id"], 90)
        self.napisz("/usun 1")
        self.napisz("/kolejka")
        self.assertEqual(self.teksty()[-1], "Kolejka uwag dla agenta Karola jest pusta.")

    def test_pelna_kolejka(self):
        with mock.patch.object(promoty, "MAX_KOLEJKA", 2):
            for i in range(3):
                self.napisz("/promot Karol uwaga %d" % i, od=PAWEL)
        self.assertIn("jest pełna", self.teksty()[-1])
        self.assertEqual(len(promoty.kolejka()), 2)

    def test_konsola(self):
        self.napisz("/promot Karol pierwsza TAJNE uwaga", od=PAWEL)
        self.napisz("/promot Karol druga\nlinia 2 " + TOKEN, od=PAWEL, czat=PAWEL, prywatna=True)
        spec = importlib.util.spec_from_file_location("konsola_promoty", os.path.join(PANEL, "narzedzia", "promoty.py"))
        konsola = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(konsola)

        def uruchom(*argv):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                try:
                    kod = konsola.main(list(argv))
                except SystemExit as e:
                    kod = e.code
            return kod, out.getvalue()

        kod, t = uruchom("lista")
        self.assertEqual(kod, 0)
        self.assertIn("Uwagi z Telegrama dla agenta Karola: 2", t)
        self.assertIn("1. Paweł · ", t)
        self.assertIn("· grupa · pierwsza TAJNE uwaga", t)
        self.assertIn("· prywatnie · druga linia 2 ***", t)
        kod, t = uruchom("pokaz", "2")
        self.assertEqual(kod, 0)
        self.assertIn("druga\nlinia 2 ***", t)
        kod, t = uruchom("usun", "1")
        self.assertIn("Usunięto uwagę nr 1", t)
        self.assertEqual(len(promoty.kolejka()), 1)
        kod, t = uruchom("stan")
        self.assertIn("Polecenia z Telegrama (telegram_agent.wlaczony): włączone", t)
        self.assertIn("W kolejce: 1", t)
        self.assertEqual(uruchom("pokaz", "7")[0], 1)
        self.assertNotEqual(uruchom("cos")[0], 0)
        caly = "".join(uruchom(*a)[1] for a in (("lista",), ("pokaz", "1"), ("stan",)))
        for zle in (TOKEN, str(GRUPA), str(PAWEL), str(KAROL)):
            self.assertNotIn(zle, caly)


class TestKonfiguracjaIMaskowanie(unittest.TestCase):
    def test_sekcja_tylko_lokalna(self):
        cfg = rdzen._bezpieczna_wspolna({"telegram_agent": {"wlaczony": True, "od_innych": "uruchom"}})
        self.assertEqual(cfg.get("telegram_agent"), {})
        tmp = tempfile.mkdtemp(prefix="bc_test_promot_cfg_")
        try:
            wspolna, lokalna = os.path.join(tmp, "konfiguracja.json"), os.path.join(tmp, "lokalna.json")
            with open(wspolna, "w", encoding="utf-8") as f:
                json.dump({"telegram_agent": {"wlaczony": True, "od_innych": "uruchom"}}, f)
            with mock.patch.object(rdzen, "PLIK_KONFIGURACJI", wspolna), \
                    mock.patch.object(rdzen, "PLIK_KONFIGURACJI_LOKALNEJ", lokalna):
                rdzen._cfg_cache.update(mtime=None, dane=None)
                self.assertEqual(promoty.ustawienia(), {"wlaczony": False, "od_innych": "kolejka"})
                promoty.zapisz_ustawienia(wlaczony=True, od_innych="odrzuc")
                self.assertEqual(promoty.ustawienia(), {"wlaczony": True, "od_innych": "odrzuc"})
                with open(lokalna, encoding="utf-8") as f:
                    self.assertEqual(json.load(f), {"telegram_agent": {"wlaczony": True, "od_innych": "odrzuc"}})
                with open(lokalna, "w", encoding="utf-8") as f:
                    json.dump({"telegram_agent": {"wlaczony": "tak", "od_innych": "cokolwiek"}}, f)
                rdzen._cfg_cache.update(mtime=None, dane=None)
                self.assertEqual(promoty.ustawienia(), {"wlaczony": False, "od_innych": "kolejka"})
        finally:
            rdzen._cfg_cache.update(mtime=None, dane=None)
            shutil.rmtree(tmp, ignore_errors=True)

    def test_trasa_tylko_lokalnie(self):
        tmp = tempfile.mkdtemp(prefix="bc_test_promot_trasa_")
        try:
            with mock.patch.object(rdzen, "PLIK_KONFIGURACJI_LOKALNEJ", os.path.join(tmp, "lokalna.json")), \
                    mock.patch.object(promoty, "wlasciciel", lambda: "Karol"), \
                    mock.patch.object(promoty, "plik", lambda: os.path.join(tmp, "promoty.json")), \
                    mock.patch.object(rdzen, "log", lambda *a: None):
                rdzen._cfg_cache.update(mtime=None, dane=None)
                for z in (_zadanie({}, kto="Paweł"), _zadanie({"wlaczony": True}, kto="Paweł", gd=True)):
                    with self.assertRaises(BladHTTP) as e:
                        telegram._t_agent(z)
                    self.assertEqual(e.exception.status, 403)
                z = _zadanie({"wlaczony": True}, lokalny=True, kto="Karol")
                s = telegram._t_agent(z)
                self.assertEqual((s["wlaczony"], s["od_innych"], s["ja"], s["kolejka"]), (True, "kolejka", "Karol", 0))
                for zle in ({}, {"wlaczony": "tak"}, {"od_innych": "zawsze"}):
                    with self.assertRaises(BladHTTP) as e:
                        telegram._t_agent(_zadanie(zle, lokalny=True, kto="Karol"))
                    self.assertEqual(e.exception.status, 400)
                s = telegram._t_agent(_zadanie({"od_innych": "uruchom"}, lokalny=True, kto="Karol"))
                self.assertEqual((s["wlaczony"], s["od_innych"]), (True, "uruchom"))
        finally:
            rdzen._cfg_cache.update(mtime=None, dane=None)
            shutil.rmtree(tmp, ignore_errors=True)

    def test_maskowanie_sciezek(self):
        przyklady = {
            "C:\\Users\\jan\\OneDrive\\plik.md": "~\\OneDrive\\plik.md",
            "c:/users/Ktos/x": "~/x",
            "/Users/pawel/Desktop/a.txt": "~/Desktop/a.txt",
            "/home/ola/repo/b.py": "~/repo/b.py",
            "D:\\\\Users\\\\ktos\\\\c.json": "~\\\\c.json",
            "zwykły tekst /tmp/x i src/home/y": "zwykły tekst /tmp/x i src/home/y",
        }
        for wej, wyj in przyklady.items():
            self.assertEqual(promoty.maskuj_sciezki(wej), wyj, wej)
        self.assertNotIn("Users", promoty.maskuj_sciezki("C:/Users/Ktos/z"))
        repo = os.path.join(rdzen.REPO, "panel", "bc", "x.py")
        self.assertEqual(promoty.maskuj_sciezki("plik " + repo), "plik repo" + os.sep + os.path.join("panel", "bc", "x.py"))
        t = promoty.na_telefon("token 123456789:" + "A" * 30 + " i C:\\Users\\jan\\a")
        self.assertEqual(t, "token *** i ~\\a")

    def test_kolejka_poza_repozytorium(self):
        p = os.path.normcase(os.path.abspath(promoty.plik()))
        self.assertTrue(p.startswith(os.path.normcase(os.path.abspath(rdzen.RUNTIME))))
        self.assertFalse(p.startswith(os.path.normcase(os.path.abspath(rdzen.REPO)) + os.sep))

    def test_podziel_i_osoba(self):
        self.assertEqual(promoty.podziel(" Karol  zrób\n to "), ("Karol", "zrób\n to"))
        self.assertEqual(promoty.podziel("Karol"), ("Karol", ""))
        self.assertEqual(promoty.podziel(""), ("", ""))
        for s, o in (("pawel", "Paweł"), ("PAWEŁ:", "Paweł"), ("Karol,", "Karol"), ("Zenek", None), ("", None)):
            self.assertEqual(promoty.osoba_z_tekstu(s), o, s)


if __name__ == "__main__":
    unittest.main()
