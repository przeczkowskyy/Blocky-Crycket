# -*- coding: utf-8 -*-
"""Zakładka Marketing (bc/marketing.py, bc/postiz.py) bez sieci, bez ffmpeg i bez serwera:
kolejka klipów, budżet kredytów, termin, prawa decydenta, etykieta AI i ustawienia postów Postiz.
Katalog mediów: tymczasowy (BC_MARKETING), więc test nie dotyka prawdziwego %LOCALAPPDATA%\\BlockyCrycket\\marketing."""
import os
import shutil
import tempfile
import unittest
from unittest import mock

_TMP = tempfile.mkdtemp(prefix="bc_marketing_testy_")
os.environ["BC_MARKETING"] = _TMP

from bc import marketing, postiz  # noqa: E402
from bc.rdzen import BladHTTP  # noqa: E402


class _Z:
    """Atrapa Zadania: tylko pola, których używa moduł."""

    def __init__(self, lokalny=False, gd=False, dane=None, params=None):
        self.lokalny, self.game_director = lokalny, gd
        self.json, self.params, self.kto, self.query = dane or {}, params or {}, "Karol", {}

    def q(self, n, d=None):
        return self.query.get(n, d)


class TestMarketing(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(_TMP, ignore_errors=True)

    def test_nowy_klip_i_lista(self):
        k = marketing.nowy_klip({"tytul": "Brama", "scenariusz": {"uklad": "reakcja"}, "hashtagi": "roblox, #cats #roblox",
                                 "termin": "2026-12-03 18:00", "platformy": "tiktok", "postac": "krzykacz"})
        self.assertEqual(k["stan"], "montaz")
        self.assertEqual(k["hashtagi"], ["#roblox", "#cats"])
        self.assertEqual(k["platformy"], ["tiktok"])
        self.assertTrue(k["termin"].startswith("2026-12-03T18:00:00"))
        self.assertTrue(k["ai"])
        self.assertIn(k["id"], [x["id"] for x in marketing.lista()])
        self.assertEqual(marketing.tresc_posta(dict(k, opis="Boom #cats")), "Boom #cats\n\n#roblox")

    def test_etykieta_ai_nie_do_wylaczenia_przy_postaci(self):
        k = marketing.nowy_klip({"tytul": "X", "postac": "kot-mruczek"})
        k["stan"] = "do_akceptacji"
        marketing.zapisz(k)
        marketing._post_edycja(_Z(lokalny=True, dane={"ai": False}, params={"id": k["id"]}))
        self.assertTrue(marketing.skrot(marketing.czytaj(k["id"]))["ai"])

    def test_edycja_zachowuje_wyglad_napisow(self):
        k = marketing.nowy_klip({"tytul": "Z", "scenariusz": {"napisy": [{"od": 1, "do": 2, "tekst": "A", "kolor": "zolty", "y": 370}]}})
        k["stan"] = "do_akceptacji"
        marketing.zapisz(k)
        marketing._post_edycja(_Z(lokalny=True, params={"id": k["id"]},
                                  dane={"napisy": [{"od": 1.5, "do": 3, "tekst": "B"}, {"od": 4, "do": 5, "tekst": "C"}]}))
        napisy = marketing.czytaj(k["id"])["scenariusz"]["napisy"]
        self.assertEqual(napisy[0], {"od": 1.5, "do": 3.0, "tekst": "B", "kolor": "zolty", "y": 370})
        self.assertEqual(napisy[1], {"od": 4.0, "do": 5.0, "tekst": "C"})

    def test_podsumowanie(self):
        k = marketing.nowy_klip({"tytul": "Najnowszy do kafla", "postac": "x"})
        k["stan"] = "do_akceptacji"
        k["utworzono"] = "2099-01-01T00:00:00+01:00"          # inne testy tworzą klipy w tej samej sekundzie
        k["wyniki"] = {"tiktok": {"Views": 1200.0, "Likes": 5.0, "_kiedy": "x"}}
        marketing.zapisz(k)
        p = marketing.podsumowanie()
        self.assertGreaterEqual(p["czeka"], 1)
        self.assertEqual(p["najnowszy"]["tytul"], "Najnowszy do kafla")
        self.assertGreaterEqual(p["wyswietlenia"], 1200)
        self.assertEqual(set(p["budzet"]), {"wydane", "limit", "zostalo", "od"})
        self.assertIn("skonfigurowany", p["postiz"])
        marketing._zapamietaj_konta([{"id": "1", "typ": "tiktok", "wylaczone": False}])
        self.assertEqual(marketing.podsumowanie()["postiz"]["konta"], {"tiktok": True, "instagram": False})

    def test_reczne_wgrywanie(self):
        k = marketing.nowy_klip({"tytul": "Ręcznie", "postac": "x", "opis": "Wspólny", "opis_tiktok": "Krótki #cats",
                                 "hashtagi": "#roblox #cats", "scenariusz": {"hak": {"tekst": "Hej", "do": 2.6}}})
        self.assertEqual(marketing.opis_platformy(k, "tiktok"), "Krótki #cats\n\n#roblox")
        self.assertEqual(marketing.opis_platformy(k, "instagram"), "Wspólny\n\n#roblox #cats")
        kroki = " ".join(marketing.kroki_reczne(k, "tiktok"))
        self.assertIn("AI-generated", kroki)                  # klip z postacią AI: etykieta w krokach zawsze
        self.assertIn("Twoja marka", kroki)
        self.assertIn("etykietę AI", " ".join(marketing.kroki_reczne(k, "instagram")))
        k["stan"] = "do_akceptacji"
        marketing.zapisz(k)
        with self.assertRaises(BladHTTP):
            marketing.oznacz_opublikowany_recznie(k["id"], "tiktok", "https://example.com/x", "Karol")
        k2 = marketing.oznacz_opublikowany_recznie(k["id"], "tiktok", "https://www.tiktok.com/@a/video/1", "Karol")
        self.assertEqual(k2["stan"], "do_akceptacji")         # Instagram jeszcze nie wgrany
        k2 = marketing.oznacz_opublikowany_recznie(k["id"], "instagram", "", "Karol")
        self.assertEqual(k2["stan"], "opublikowany")
        k2 = marketing.zapisz_wyniki_recznie(k["id"], "tiktok", {"wyswietlenia": "1 250", "polubienia": 40}, "Karol")
        self.assertEqual(k2["wyniki"]["tiktok"]["Views"], 1250.0)
        self.assertEqual(marketing._pelny(k2)["wyniki_reczne"]["tiktok"], {"wyswietlenia": 1250.0, "polubienia": 40.0})
        with self.assertRaises(BladHTTP):
            marketing.zapisz_wyniki_recznie(k["id"], "tiktok", {}, "Karol")
        with self.assertRaises(BladHTTP) as e:
            marketing._post_recznie(_Z(dane={"platforma": "tiktok"}, params={"id": k["id"]}))
        self.assertEqual(e.exception.status, 403)

    def test_plan_od_pomyslu_do_filmu(self):
        k = marketing.nowy_klip({"tytul": "Day 3", "stan": "pomysl", "tor": "Seria", "komentarz": "Who next?",
                                 "opis_instagram": "Hej", "dzwiek_instagram": "Zostaw własny dźwięk"})
        self.assertEqual((k["stan"], k["montaz"]["stan"]), ("pomysl", "brak"))
        self.assertTrue(marketing.skrot(k)["w_planie"])
        k = marketing.ustaw_produkcje(k["id"], "Nagrywam scenę", "+2h", None)
        s = marketing.skrot(k)
        self.assertEqual((s["stan_opis"], s["produkcja"]["etap"]), ("w produkcji", "Nagrywam scenę"))
        self.assertTrue(s["produkcja"]["koniec"])
        film = os.path.join(_TMP, "zrodlo.mp4")
        with open(film, "wb") as f:
            f.write(b"film")
        with self.assertRaises(BladHTTP):
            marketing.podepnij_film(k["id"], film + ".brak")
        with mock.patch.object(marketing.rdzen, "uruchom", return_value=(0, "19.2\n", "")):
            k = marketing.podepnij_film(k["id"], film, miniatura=film, bez_muzyki=film)
        self.assertEqual((k["stan"], k["czas_s"]), ("do_akceptacji", 19.2))
        self.assertNotIn("produkcja", k)
        plan = marketing.plan_postu(k)
        self.assertIn("bez-muzyki", plan["bez_muzyki"])
        kroki = " ".join(plan["reczne"]["platformy"]["instagram"]["kroki"])
        self.assertIn("Zostaw własny dźwięk", kroki)
        self.assertIn("przypnij", kroki)
        with self.assertRaises(BladHTTP):                     # film już jest, więc produkcji nie wznawiamy
            marketing.ustaw_produkcje(k["id"], "x")

    def test_postep_z_powiazanej_pracy(self):
        k = marketing.nowy_klip({"tytul": "Z pracą", "stan": "pomysl"})
        k = marketing.ustaw_produkcje(k["id"], "stary etap", None, "film-day3")
        praca = {"etap": "Montaż", "koniec_szacowany": "2026-12-31T14:00:00+01:00", "numer": 3, "etapy": ["a", "b", "c", "d"], "stan": "w_toku"}
        with mock.patch.object(marketing.prace, "czytaj", return_value=praca):
            p = marketing.skrot(k)["produkcja"]
        self.assertEqual((p["etap"], p["numer"], p["etapow"]), ("Montaż", 3, 4))
        with mock.patch.object(marketing.prace, "czytaj", return_value=None):
            self.assertEqual(marketing.skrot(k)["produkcja"]["etap"], "stary etap")

    def test_harmonogram_pokazuje_ostatnie_dni_i_cofa_pomylke(self):
        k = marketing.nowy_klip({"tytul": "Stary", "termin": "2026-01-02 18:00"})
        k["stan"] = "do_akceptacji"
        marketing.zapisz(k)
        self.assertFalse(marketing._w_planie(k))
        k = marketing.oznacz_opublikowany_recznie(k["id"], "instagram", "", "Karol")
        self.assertTrue(marketing._w_planie(k))               # wrzucony przed chwilą
        self.assertEqual([p["platforma"] for p in marketing.skrot(k)["posty"]], ["instagram"])
        marketing.oznacz_opublikowany_recznie(k["id"], "tiktok", "", "Karol")
        marketing._post_recznie(_Z(lokalny=True, dane={"platforma": "instagram", "cofnij": True}, params={"id": k["id"]}))
        k = marketing.czytaj(k["id"])
        self.assertEqual((k["stan"], [p["platforma"] for p in k["postiz"]["posty"]]), ("do_akceptacji", ["tiktok"]))
        with self.assertRaises(BladHTTP):
            marketing.cofnij_opublikowanie(k["id"], "instagram")
        self.assertIn(k["id"], marketing._get_lista(_Z(lokalny=True))["plan"])

    def test_gosc_nie_zmienia(self):
        k = marketing.nowy_klip({"tytul": "Y"})
        for fn in (marketing._post_edycja, marketing._post_akceptuj, marketing._post_odrzuc, marketing._post_muzyka):
            with self.assertRaises(BladHTTP) as e:
                fn(_Z(dane={"opis": "x"}, params={"id": k["id"]}))
            self.assertEqual(e.exception.status, 403)
        with self.assertRaises(BladHTTP) as e:
            marketing._post_klucz(_Z(gd=True, dane={"klucz": "x" * 20}))
        self.assertEqual(e.exception.status, 403)            # klucz Postiz tylko przy komputerze z panelem

    def test_budzet_tygodnia(self):
        przed = marketing.budzet()["wydane"]
        b = marketing.dodaj_koszt(12, "reakcja")
        self.assertAlmostEqual(b["wydane"], przed + 12)
        self.assertEqual(b["limit"], 100)

    def test_zly_termin(self):
        with self.assertRaises(BladHTTP):
            marketing._termin("jutro wieczorem")

    def test_ustawienia_postiz(self):
        t = postiz.ustawienia_tiktok(True, "szkic", tytul="a" * 120)
        self.assertEqual(t["content_posting_method"], "UPLOAD")
        self.assertTrue(t["video_made_with_ai"])
        self.assertEqual(len(t["title"]), 90)
        self.assertEqual(postiz.ustawienia_tiktok(False, "auto")["content_posting_method"], "DIRECT_POST")
        ig = postiz.ustawienia_instagram("instagram-standalone", True, {"id": "a1"})
        self.assertEqual(ig, {"__type": "instagram-standalone", "post_type": "post", "made_with_ai": True})
        self.assertIn("audio", postiz.ustawienia_instagram("instagram", True, {"id": "a1"}))

    def test_konto_dla(self):
        konta = [{"id": "1", "typ": "instagram-standalone", "wylaczone": False},
                 {"id": "2", "typ": "tiktok", "wylaczone": True}, {"id": "3", "typ": "tiktok", "wylaczone": False}]
        self.assertEqual(postiz.konto_dla("tiktok", konta)["id"], "3")
        self.assertEqual(postiz.konto_dla("instagram", konta)["id"], "1")

    def test_sciezki_mediow(self):
        self.assertIsNone(marketing.w_mediach("../poza.txt"))
        self.assertTrue(marketing.w_mediach("gotowe/a.mp4").startswith(os.path.realpath(_TMP)))


if __name__ == "__main__":
    unittest.main()
