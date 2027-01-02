# -*- coding: utf-8 -*-
"""Próba tools/marketing/komentarze.py na udawanym Instagramie i Roblox (bez internetu, bez prawdziwych nicków).

    python tools/marketing/test_komentarze.py
"""
import datetime as dt
import importlib
import json
import os
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

KLUCZ = "IGtestowy" + "x" * 60
KLUCZ_WSPOLNY = "EAAtestowy" + "z" * 90
KLUCZ_STRONY = "EAAstrona" + "s" * 90
KLUCZ_NOWEJ_STRONY = "EAAnowa" + "n" * 90
KLUCZ_BEZ_KONTA = "EAAbez" + "b" * 90
KONTA = {"kotek_77": "Kotek_77", "testkostka": "TestKostka", "lamacz99": "Lamacz99", "zrobiony5": "Zrobiony5", "burek": "Burek", "bro": "bro", "pls": "pls", "plssss": "plssss", "uhhh": "UHHH", "malykotek": "MalyKotek", "pijany": "Pijany", "cicha_mysz9": "Cicha_Mysz9", "wrong": "wrong", "nocny_kot3": "Nocny_Kot3", "osoba_s": "osoba_s", "k1234567890": "K1234567890", "remember": "remember", "about": "About", "mruczek": "Mruczek"}


def t(minut):
    return (dt.datetime.now(dt.timezone.utc) - dt.timedelta(minutes=minut)).strftime("%Y-%m-%dT%H:%M:%S+0000")


def k(i, tekst, kto, minut, odp=()):
    return {"id": "k%d" % i, "text": tekst, "timestamp": t(minut), "username": kto, "from": {"id": "id_" + kto},
            "replies": {"data": [dict(zip(("username", "text"), o if isinstance(o, tuple) else (o, "ok")), id="r%d%d" % (i, n), timestamp=t(minut - 1 - n / 60)) for n, o in enumerate(odp)]}}


FILMY = {
    "m1": [k(1, "Kotek_77 !! Im the colorful one", "osoba_a", 1200), k(2, "Plllls me lamacz99", "osoba_b", 1100, ["studio"]),
           k(3, "Day 2 of asking for Lamacz99", "osoba_b", 40)],
    "m2": [k(10, "Aww man im not there :[", "osoba_a", 50), k(11, "Can you add me my username TestKostka can I have a rpg", "osoba_c", 30),
           k(12, "Yo, do NieMaTakiego8 rq", "osoba_d", 20), k(13, "cool game bro", "osoba_e", 10), k(14, "where is mine??", "osoba_f", 9),
           k(15, "Burek", "osoba_g", 8), k(16, "my number is 600 700 800 call me", "osoba_h", 7), k(17, "ZROBIONY5 pls", "osoba_i", 6),
           k(18, "thanks for watching", "studio", 5, [("osoba_o", "@studio Cicha_Mysz9")]), k(19, "67", "osoba_j", 4),
           k(20, "Me plssss", "osoba_k", 3), k(21, "Can you do uhhh malykotek please?", "osoba_l", 3), k(22, "* Pijany\n" * 90, "osoba_m", 3),
           k(23, "Me K1234567890", "osoba_n", 3),
           k(24, "You got my shirt wrong", "osoba_p", 30, ["studio", ("osoba_p", "Btw game name?")]),
           k(27, "Do you remember me?", "osoba_u", 2), k(28, "whaat about mee?", "osoba_w", 2), k(29, "I think Mruczek would look so cool there", "osoba_x", 2),
           k(25, "Me @burek", "osoba_r", 2), k(26, "nice", "osoba_s", 2, [("osoba_t", "@osoba_s Nocny_Kot3 next pls")])] + [k(100 + n, "wow", "tlum%d" % n, 2000 + n) for n in range(60)],
}


WYSLANE, ODMOWA, ROBLOX_ZAJETY, PYTANIA = [], [], [], []


class Serwer(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _json(self, d, kod=200):
        b = json.dumps(d).encode()
        self.send_response(kod)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        u = urlparse(self.path)
        q = {a: b[0] for a, b in parse_qs(u.query).items()}
        wspolny = u.path.startswith("/fb/")
        if q.get("access_token") not in ((KLUCZ_WSPOLNY, KLUCZ_STRONY, KLUCZ_NOWEJ_STRONY, KLUCZ_BEZ_KONTA) if wspolny else (KLUCZ,)):
            return self._json({"error": {"message": "Invalid token " + q.get("access_token", ""), "code": 190}}, 400)
        cz = u.path.strip("/").split("/")[1:]
        if cz[-1] == "assigned_instagram_accounts" and q["access_token"] != KLUCZ_WSPOLNY:
            return self._json({"error": {"message": "nonexisting field", "code": 100}}, 400)
        if cz[-1] == "debug_token":
            cel = {"target_ids": ["1"]} if q["access_token"] == KLUCZ_NOWEJ_STRONY else {}
            return self._json({"data": {"granular_scopes": [{"scope": "pages_show_list", "target_ids": ["9"]}, dict(cel, scope="instagram_manage_comments")]}})
        if cz[-1] == "1":
            return self._json({"id": "1", "username": "studio"})
        if cz[-1] == "accounts" and q["access_token"] == KLUCZ_NOWEJ_STRONY:
            return self._json({"data": []})
        if cz[-1] == "accounts" and q["access_token"] == KLUCZ_BEZ_KONTA:
            return self._json({"data": [{"name": "Inna", "id": "8"}]})
        if cz[-1] == "accounts":
            return self._json({"data": [{"name": "Inna", "id": "8"}, {"name": "Studio", "id": "9", "instagram_business_account": {"id": "1", "username": "studio"}}]})
        if cz[-1] == "assigned_instagram_accounts":
            return self._json({"data": [{"id": "1", "username": "studio"}]})
        if cz[-1] == "me":
            return self._json({"data": [{"user_id": "1", "username": "studio", "media_count": 2}]})
        if cz[-1] == "media":
            return self._json({"data": [{"id": m, "caption": "Film " + m, "timestamp": t(3000), "comments_count": len(x)} for m, x in FILMY.items()]})
        if cz[-1] == "replies":
            kom = [x for f in FILMY.values() for x in f if x["id"] == cz[-2]]
            return self._json(kom[0]["replies"]) if kom else self._json({"error": {"message": "nie ma", "code": 100}}, 400)
        x = FILMY[cz[1]]
        od = int(q.get("after", 0))
        d = {"data": x[od:od + 50]}
        if od + 50 < len(x):
            d["paging"] = {"next": "http://127.0.0.1:%d%s?access_token=%s&after=%d" % (self.server.server_port, u.path, q["access_token"], od + 50)}
        self._json(d)

    def do_POST(self):
        d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path.endswith("/replies"):
            nr = self.path.split("/")[-2]
            if d.pop("access_token", "") != KLUCZ_NOWEJ_STRONY:
                return self._json({"error": {"message": "zły klucz", "code": 190}}, 400)
            if ODMOWA:
                return self._json({"error": {"message": "Action is blocked", "code": ODMOWA[0]}}, 400)
            WYSLANE.append((nr, d["message"]))
            kom = next(x for f in FILMY.values() for x in f if x["id"] == nr)
            kom["replies"]["data"].append({"id": "w%d" % len(WYSLANE), "username": "studio", "text": d["message"], "timestamp": t(0)})
            return self._json({"id": "w%d" % len(WYSLANE)})
        if ROBLOX_ZAJETY:
            return self._json({"errors": [{"message": "Too many requests"}]}, 429)
        PYTANIA.append(d["usernames"])
        self._json({"data": [{"requestedUsername": n, "name": KONTA[n.lower()]} for n in d["usernames"] if n.lower() in KONTA]})


def probuj_odpowiadac(m):
    kom = m.jedno_czytanie(z_komentarzami=True)[2]
    ma_isc = {"k17", "k10", "k3", "k11", "k15", "k22", "k23", "k18"}  # k21 za niepewny; k18: odpowiedź w wątku idzie pod główny komentarz
    p = m.plan(kom, {})
    assert {x["rodzic"] for x in p} == ma_isc, {x["rodzic"] for x in p} ^ ma_isc
    k15 = next(x for x in FILMY["m2"] if x["id"] == "k15")
    k11 = next(x for x in FILMY["m2"] if x["id"] == "k11")
    przerwy = []

    def czekaj(s):  # człowiek odpisuje w trakcie pracy narzędzia, a jeden komentarz znika
        przerwy.append(s)
        if len(przerwy) == 1:
            k15["replies"]["data"].append({"id": "cz", "username": "studio", "text": "hi", "timestamp": t(0)})
            FILMY["m2"].remove(k11)
    assert m.odpowiadaj(najwyzej=1, czekaj=czekaj).startswith("wysłano tyle") and len(WYSLANE) == 1 and not przerwy
    assert "ODPISZE SIĘ SAMO" not in open(m.WYNIK, encoding="utf-8-sig").read().split("KOGO JESZCZE")[1]
    assert m.odpowiadaj(najwyzej=99, czekaj=czekaj).startswith("nie ma więcej")
    assert {x[0] for x in WYSLANE} == ma_isc - {"k15", "k11"} and len(WYSLANE) == 6, WYSLANE
    assert all(120 <= s <= 210 for s in przerwy) and len(przerwy) == 5, przerwy
    assert WYSLANE[0][0] == "k17" and "Day 7" in WYSLANE[0][1], "najpierw osoby, które są w filmie"
    assert dict(WYSLANE)["k18"].startswith("@osoba_o ") and not any("@" in x for n, x in WYSLANE if n != "k18")
    assert all(a[1] != b[1] for a, b in zip(WYSLANE, WYSLANE[1:])), "dwa razy z rzędu ten sam tekst"
    assert "osoba_" not in open(m.WYSLANE, encoding="utf-8").read(), "nazwa konta z Instagrama w zapisie"
    assert m.odpowiadaj(najwyzej=9, czekaj=czekaj).startswith("nie ma więcej") and len(WYSLANE) == 6, "druga odpowiedź do tej samej osoby"
    FILMY["m2"] += [k(40, "Kotek_77 again pls", "osoba_a", 1), k(41, "Tajny_Kot8 pls", "osoba_y", 1), k(42, "Tajny_Kot9", "osoba_z", 1)]
    KONTA.update(tajny_kot8="Tajny_Kot8", tajny_kot9="Tajny_Kot9")
    ROBLOX_ZAJETY.append(1)

    def odetkaj(s):
        ROBLOX_ZAJETY.clear()
        ODMOWA.append(368)
    w = m.odpowiadaj(czekaj=odetkaj)  # Roblox chwilowo odmawia → próbuje dalej; Instagram odmawia → koniec
    assert w.startswith("STOP, Instagram odmówił") and len(WYSLANE) == 6, w
    ODMOWA.clear()
    open(m.STOP, "w").close()
    assert m.odpowiadaj(czekaj=czekaj).startswith("zatrzymane") and len(WYSLANE) == 6
    os.remove(m.STOP)
    assert m.odpowiadaj(najwyzej=99, czekaj=czekaj).startswith("nie ma więcej") and {x[0] for x in WYSLANE[6:]} == {"k41", "k42"}, "ta sama osoba dwa razy w ciągu doby"
    with open(m.RECZNE, "w", encoding="utf-8") as f:
        json.dump({"k12": "Can you check?", "k14": "Name?", "k17": "drugi raz"}, f)
    assert m.odpowiadaj(najwyzej=9, czekaj=czekaj).startswith("nie ma więcej") and WYSLANE[8:] == [("k12", "Can you check?"), ("k14", "Name?")], WYSLANE[8:]
    drugi = m.zamek(m.DZIALA)
    assert drugi and "już działa" in m.odpowiadaj(czekaj=czekaj)
    drugi.close()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    s = HTTPServer(("127.0.0.1", 0), Serwer)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    with tempfile.TemporaryDirectory() as d:
        adres = "http://127.0.0.1:%d" % s.server_port
        os.environ.update(BC_IG_ADRES=adres + "/ig", BC_FB_ADRES=adres + "/fb", BC_ROBLOX_ADRES=adres, BC_MARKETING=d)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        m = importlib.import_module("komentarze")
        os.makedirs(os.path.join(d, "seria_kot_nicki", "dzien7"))
        with open(os.path.join(d, "seria_kot_nicki", "dzien7", "osoby.json"), "w", encoding="utf-8") as f:
            json.dump([{"nick": "Zrobiony5"}], f)
        try:
            m.zapisz_klucz("IGzly" + "y" * 60)
            raise AssertionError("zły klucz przeszedł")
        except m.Blad as e:
            assert "yyyy" not in str(e), "klucz w komunikacie błędu"
        assert m.zapisz_klucz(" %s\n" % KLUCZ) == "studio"
        k1 = m.zbierz(m.wez_klucz())
        assert m.zapisz_klucz(KLUCZ_WSPOLNY) == "studio" and m.wez_klucz()["rodzaj"] == "wspolny"
        k2 = m.zbierz(m.wez_klucz())
        assert [x["id"] for x in k1[0]] == [x["id"] for x in k2[0]] and len(k2[0]) == 85, "oba rodzaje klucza czytają to samo"
        assert m.zapisz_klucz(KLUCZ_STRONY) == "studio" and len(m.zbierz(m.wez_klucz())[0]) == 85, "klucz przez stronę na Facebooku"
        assert m.zapisz_klucz(KLUCZ_NOWEJ_STRONY) == "studio" and len(m.zbierz(m.wez_klucz())[0]) == 85, "strona, której nie ma na liście"
        try:
            m.zapisz_klucz(KLUCZ_BEZ_KONTA)
            raise AssertionError("klucz bez Instagrama przeszedł")
        except m.Blad as e:
            assert "tylko: Inna" in str(e), e
        tekst, nowych = m.jedno_czytanie()
        print(tekst)
        stan = json.load(open(m.STAN, encoding="utf-8"))
        calosc = json.dumps(stan) + tekst
        assert "osoba_" not in calosc.replace("@osoba_s Nocny", "") and "id_osoba" not in calosc, "nazwa konta z Instagrama w zapisie"
        assert nowych == 85, nowych
        assert set(stan["nicki"]) == {"Kotek_77", "Lamacz99", "TestKostka", "Burek", "Mruczek", "Zrobiony5", "MalyKotek", "Pijany", "Cicha_Mysz9", "Nocny_Kot3", "K1234567890"}, set(stan["nicki"])

        def odp(fragment):
            return tekst.split("„" + fragment)[1].split("odpisz: ")[1].split("\n")[0]
        assert odp("Aww man") == m.ZNOWU and odp("Day 2 of asking") == m.ZNOWU
        assert odp("Can you add me") == m.NA_LISCIE and odp("Burek") == m.NA_LISCIE
        assert odp("Yo, do Nie") == m.BRAK_KONTA and odp("where is mine") == m.BEZ_NICKA
        assert odp("ZROBIONY5") == m.ZROBIONY % "7"
        assert odp("Me plssss") == m.BEZ_NICKA and odp("Can you do uhhh") == m.NA_LISCIE and odp("Me K1234567890") == m.NA_LISCIE
        assert odp("Btw game name?") == m.O_GRE and odp("Cicha_Mysz9") == m.NA_LISCIE and "You got my shirt" not in tekst
        assert odp("Me @burek") == m.CZY_NICK and "nick: Nocny_Kot3" in tekst
        assert "* Pijany" in tekst and tekst.count("Pijany") < 30, "długi komentarz ma być skrócony"
        for dzieki in ("@osoba_x tyyyyyyy", "yeeaahhh", "yeaaa", "Thxx", "yaaaaay ty", "TYSM!!!"):
            assert m.kandydaci(dzieki) == ([], []), "podziękowanie to nie nick: " + dzieki
        assert m.SAMO_MNIE.fullmatch("Plz me") and not m.SAMO_MNIE.fullmatch("Plz Burek")
        assert tekst.index("ZROBIONY5 pls") < tekst.index("Burek"), "najpierw osoby, które już są w filmie"
        assert "NAJPIERW TO\n- „my number" in tekst and "Plllls" not in tekst and "thanks for" not in tekst
        kol = tekst.split("KOGO JESZCZE")[1]
        assert kol.index("Kotek_77") < kol.index("Lamacz99") < kol.index("TestKostka") and "prosi 2 razy" in kol and "Zrobiony5" not in kol.split("=====")[0]
        PYTANIA.clear()
        assert m.jedno_czytanie()[1] == 0, "drugie czytanie widzi stare jako nowe"
        assert not PYTANIA, "drugi raz pyta Roblox o te same nicki"
        probuj_odpowiadac(m)
        # film w budowie: osób z jego listy nie uznajemy za zrobione, dopóki leży znacznik
        folder = os.path.join(m.NICKI, "dzien9")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "osoby.json"), "w", encoding="utf-8") as f:
            f.write('[{"nick": "Burek"}]')
        znacznik = os.path.join(folder, m.NIEWYDANY)
        open(znacznik, "w").close()
        assert "burek" not in m.zrobieni(), "film bez premiery liczy się jak wydany"
        os.remove(znacznik)
        assert m.zrobieni()["burek"] == "9"
    print("PRÓBA: wszystko dobrze")


if __name__ == "__main__":
    main()
