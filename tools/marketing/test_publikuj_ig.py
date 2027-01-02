# -*- coding: utf-8 -*-
"""Próba tools/marketing/publikuj_ig.py na udawanym Instagramie (bez internetu, niczego nie publikuje).

    python tools/marketing/test_publikuj_ig.py
"""
import datetime as dt
import importlib
import json
import os
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

KLUCZ = "EAAtestowy" + "z" * 90
S = {"kontenery": {}, "filmy": [{"caption": "Wrzucony ręcznie 🐱\n\nopis", "permalink": "https://www.instagram.com/reel/RECZNY/"}], "komentarze": [], "odrzuc": set(), "zgub": False}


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
        assert parse_qs(u.query)["access_token"][0] == KLUCZ
        nr = u.path.split("/")[-1]
        if nr == "media":
            return self._json({"data": S["filmy"][::-1]})
        if nr.startswith("m"):
            return self._json({"permalink": "https://www.instagram.com/reel/%s/" % nr})
        k = S["kontenery"][nr]
        k["pytan"] += 1
        self._json({"status_code": k["stan"] if k["pytan"] > 1 else "IN_PROGRESS", "status": "opis"})

    def do_POST(self):
        cialo = self.rfile.read(int(self.headers["Content-Length"]))
        cz = self.path.strip("/").split("/")
        d = json.loads(cialo)
        assert d.pop("access_token") == KLUCZ
        if cz[-1] == "media":
            nr = "c%d" % len(S["kontenery"])
            S["kontenery"][nr] = dict(d, pytan=0, stan="ERROR" if d["caption"].split()[0] in S["odrzuc"] else "FINISHED")
            return self._json({"id": nr})
        if cz[-1] == "media_publish":
            k = S["kontenery"][d["creation_id"]]
            k["stan"] = "PUBLISHED"
            nr = "m%d" % len(S["filmy"])
            S["filmy"].append({"caption": k["caption"], "permalink": "https://www.instagram.com/reel/%s/" % nr, "kiedy": time.time(), "ai": k.get("is_ai_generated"), "okladka": k["cover_url"], "film": k["video_url"]})
            if S["zgub"]:
                S["zgub"] = False
                return self._json({"error": {"message": "chwilowy błąd", "code": 2}}, 500)
            return self._json({"id": nr})
        S["komentarze"].append((cz[-2], d["message"]))
        self._json({"id": "k"})


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    s = HTTPServer(("127.0.0.1", 0), Serwer)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    with tempfile.TemporaryDirectory() as d:
        adres = "http://127.0.0.1:%d" % s.server_port
        os.environ.update(BC_IG_ADRES=adres + "/ig", BC_FB_ADRES=adres + "/fb", BC_MARKETING=d)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        m = importlib.import_module("publikuj_ig")
        m.ig._zapisz(m.ig.KLUCZ, {"klucz": KLUCZ, "rodzaj": "wspolny", "od": m.ig._teraz().isoformat(), "konto": "1", "nazwa": "studio"})
        os.makedirs(os.path.join(d, "kolejka"))
        os.makedirs(os.path.join(d, "gotowe"))
        teraz, panel, przerwy = time.time(), [], []

        def klip(nr, za, opis, **pola):
            i = "klip-%s" % nr
            for k in (".mp4", ".jpg"):
                open(os.path.join(d, "gotowe", i + k), "wb").write(b"x" * 1000)
            m.ig._zapisz(os.path.join(d, "kolejka", i + ".json"), dict({
                "id": i, "tytul": "Film " + nr, "platformy": ["tiktok", "instagram"], "wideo": "gotowe/%s.mp4" % i, "miniatura": "gotowe/%s.jpg" % i, "ai": True,
                "opis_instagram": opis, "termin": dt.datetime.fromtimestamp(teraz + za, dt.timezone.utc).isoformat(), "komentarz": "Pytanie " + nr}, **pola))
            return i
        m.wystaw = lambda plik: "https://pliki/" + os.path.basename(plik)
        m.wpisz_do_panelu = lambda k, link: panel.append((k["id"], link)) or True
        m.czekaj = lambda s: przerwy.append(s) or time.sleep(min(s, 0.05))
        a, b = klip("a", 2, "Pierwszy\n\nopis #x"), klip("b", 3600, "Drugi", ai=False)
        klip("bezzgody", -100, "Nie wolno")
        r, w = klip("reczny", -50, "wrzucony ręcznie 🐱\n\ninny dalszy opis"), klip("byl", -60, "Był", postiz={"posty": [{"platforma": "instagram", "stan": "PUBLISHED"}]})
        z, p = klip("zly", -40, "Zepsuty opis"), klip("pusty", -30, "")
        S["odrzuc"].add("Zepsuty")
        m.ig._zapisz(m.STAN, {"zgoda": [b, a, r, w, z, p]})
        assert m.dziala(raz=True) == "na teraz nie ma nic"
        assert [f["caption"] for f in S["filmy"][1:]] == ["Pierwszy\n\nopis #x"], S["filmy"]
        assert teraz + 2 <= S["filmy"][1]["kiedy"] < teraz + 12, "wyszedł nie o czasie"
        assert S["filmy"][1]["ai"] is True and S["filmy"][1]["okladka"].endswith("klip-a.jpg") and S["filmy"][1]["film"].endswith("klip-a.mp4") and S["komentarze"] == [("m1", "Pytanie a")]
        stan = m.ig._czytaj(m.STAN, {})
        assert panel == [(r, "https://www.instagram.com/reel/RECZNY/"), (a, "https://www.instagram.com/reel/m1/")] and stan["bledy"] == {z: 3}, (panel, stan)
        assert m.dziala(raz=True) == "na teraz nie ma nic" and len(S["filmy"]) == 2, "drugi raz ten sam film"
        # komputer był wyłączony: zaległe filmy wychodzą z przerwą, a nie razem; części odcinka mogą iść gęściej
        c, e = klip("c", -7200, "Część 1"), klip("e", -6300, "Część 2")
        stan.update(zgoda=[c, e], ostatni=None, bledy={})
        assert m.nastepny(stan, teraz)[0]["id"] == c
        stan.update(ostatni={"kiedy": teraz, "termin": teraz - 7200}, wyszly={c: {}})
        assert m.nastepny(stan, teraz + 200) == (None, None) and abs(m.nastepny(stan, teraz + 700)[1] - teraz - 900) < 1
        stan.update(ostatni={"kiedy": teraz, "termin": teraz - 99999})
        assert m.nastepny(stan, teraz + 2000) == (None, None) and m.nastepny(stan, teraz + 2500)[0]["id"] == e
        # odpowiedź serwera ginie po publikacji: film uznany za wydany, bez drugiej próby
        S["zgub"] = True
        m.ig._zapisz(m.STAN, {"zgoda": [c]})
        m.dziala(raz=True)
        assert len(S["filmy"]) == 3 and panel[-1] == (c, "https://www.instagram.com/reel/m2/"), panel
        # „stop” człowieka, gdy film jest już wgrany i czeka na godzinę: nie wychodzi, a zmiana zgód nie ginie przy zapisie
        zwykle = m.czekaj
        for jak in ("zgoda", "termin"):
            g, h = klip("g" + jak, 0, "Cofnięty " + jak), klip("h" + jak, 90000, "Jutro")
            m.ig._zapisz(m.STAN, {"zgoda": [g, h]})
            film, stary, ile = m.klipy()[g], m.ig._czytaj(m.STAN, {}), len(S["filmy"])

            def cofnij(s, jak=jak, h=h):
                if jak == "zgoda":
                    m.ig._zapisz(m.STAN, {"zgoda": [h]})
                else:
                    klip("gtermin", 0, "Cofnięty termin", termin=None)
                time.sleep(0.05)
            m.czekaj = cofnij
            m.zrob(film, time.time() + 1, stary)
            m.czekaj = zwykle
            assert len(S["filmy"]) == ile and panel[-1][0] == c, "wyszedł mimo cofnięcia: " + jak
        m.zapisz({"zgoda": [c, e], "bledy": {"x": 1}})
        assert m.ig._czytaj(m.STAN, {}) == {"zgoda": ["klip-gtermin", "klip-htermin"], "bledy": {"x": 1}}, "zapis cofnął zmianę zgód"
        open(m.STOP, "w").close()
        assert m.dziala().startswith("zatrzymane")
        zam = m.ig.zamek(m.ZAMEK)
        assert zam and "już działa" in m.dziala()
        zam.close()
    print("PRÓBA: wszystko dobrze")


if __name__ == "__main__":
    main()
