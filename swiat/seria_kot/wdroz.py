#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wdraża scenki serii „Day N of turning you into a cat” do osobnego miejsca filmowego w Studio (tego co zapowiedzi).

    python -B swiat/seria_kot/wdroz.py --studio <id> [--awatary] [--nick <nick>] [--zapisz]

1. moduły filmu zapowiedzi (swiat/zapowiedz_film/wdroz.py) — stąd kot, potwory, światło, brama i kamera;
2. moduły serii z `zrodla/` obok nich (ReplicatedStorage.FilmZapowiedz.Zmiana, .UjeciaKot);
3. `--awatary`: szablony awatarów z LISTA niżej (awatary.luau) w ReplicatedStorage.FilmAktorzy;
4. `--nick <nick>[=widz1]`: szablon awatara osoby, która sama podała swój nick Roblox w komentarzu (Awatar_nick_<nick>
   albo Awatar_widz1; nick trafia do atrybutu szablonu, żeby nie wpisywać go do publicznego repo).
5. `--osoby <plik.json>`: wiele osób naraz (film „10 osób”, moduł UjeciaDzien): lista {id, nick, uzytkownik, usun, tulow,
   kot: {kolory, gag, pomin, zmiany, tulow}}. Plik leży poza repo (nicki), szablony dostają nazwy Awatar_<id>.
   Zasady: tylko nick Roblox podany przez jego właściciela, na prośbę usuwamy, nikogo nie wyśmiewamy.
Miejsce filmowe to NIE jest wspólne miejsce gry (Team Create).
"""
import argparse
import json
import os
import subprocess
import sys
import urllib.request

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, os.path.join(REPO, "swiat", "zapowiedz_film"))
from wdroz import dlugi_napis, luau  # noqa: E402

# publiczne, darmowe rzeczy z katalogu Roblox (twórca: Roblox)
LISTA = [
    # „bacon”: darmowy strój startowy (Pal Hair, Blue and Black Motorcycle Shirt, Dark Green Jeans)
    {"id": "boczek", "glowa": "EAB892", "rece": "EAB892", "tulow": "EAB892", "nogi": "EAB892",
     "wlosy": "63690008", "czapka": "", "koszulka": 144076358, "spodnie": 144076760},
    # „noob”: żółta głowa i ręce, niebieski tułów, zielone nogi, bez ubrań
    {"id": "noob", "glowa": "F5CD30", "rece": "F5CD30", "tulow": "0D69AC", "nogi": "A4BD47",
     "wlosy": "", "czapka": "", "koszulka": 0, "spodnie": 0},
    # „gość” do scenki AFK: szara skóra, czapka z daszkiem
    {"id": "gosc", "glowa": "A3A2A5", "rece": "A3A2A5", "tulow": "2B2D33", "nogi": "3A4A66",
     "wlosy": "", "czapka": "607702162", "koszulka": 607785314, "spodnie": 398633812},
    # film 2: „999 ping” (Blonde Spiked Hair, Denim Jacket with White Hoodie, Ripped Skater Pants)
    {"id": "lag", "glowa": "F2C6A0", "rece": "F2C6A0", "tulow": "F2C6A0", "nogi": "F2C6A0",
     "wlosy": "376524487", "czapka": "", "koszulka": 398633584, "spodnie": 398635338},
    # „robux beggar” (Brown Charmer Hair, Green Jersey, Jean Shorts with White Shoes)
    {"id": "zebrak", "glowa": "D9A577", "rece": "D9A577", "tulow": "D9A577", "nogi": "D9A577",
     "wlosy": "376548738", "czapka": "", "koszulka": 382538059, "spodnie": 382537950},
    # „emote spammer” (Belle Of Belfast Long Red Hair, Pastel Starburst Top with Gray Jacket, Beautiful You Jeans)
    {"id": "tancerka", "glowa": "F5D3B8", "rece": "F5D3B8", "tulow": "F5D3B8", "nogi": "F5D3B8",
     "wlosy": "2956239660", "czapka": "", "koszulka": 398634295, "spodnie": 398634487},
]


def na_luau(w):
    if isinstance(w, dict):
        return "{" + ", ".join("%s = %s" % (k, na_luau(v)) for k, v in w.items()) + "}"
    if isinstance(w, list):
        return "{" + ", ".join(na_luau(v) for v in w) + "}"
    if isinstance(w, str):
        return json.dumps(w, ensure_ascii=False)
    return str(w)


def id_uzytkownika(nick):
    """Publiczny numer konta z publicznego nicka Roblox (users.roblox.com)."""
    r = urllib.request.Request("https://users.roblox.com/v1/usernames/users",
                               data=json.dumps({"usernames": [nick], "excludeBannedUsers": True}).encode(),
                               headers={"Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(r, timeout=20)).get("data") or []
    return int(d[0]["id"]) if d else 0


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--studio", required=True)
    ap.add_argument("--awatary", action="store_true")
    ap.add_argument("--nick", action="append", default=[])
    ap.add_argument("--osoby", help="plik JSON z osobami filmu (poza repo)")
    ap.add_argument("--dawni", action="append", default=[], help="plik z osobami z wcześniejszego dnia: ich koty stoją na wspólnym "
                    "zdjęciu (szablony Awatar_w01, …); kto jest też w --osoby, nie dubluje się")
    ap.add_argument("--bez-bazy", action="store_true", help="nie wdrażaj ponownie modułów filmu zapowiedzi")
    ap.add_argument("--zapisz", action="store_true")
    a = ap.parse_args()
    if not a.bez_bazy:
        r = subprocess.run([sys.executable, "-B", os.path.join(REPO, "swiat", "zapowiedz_film", "wdroz.py"),
                            "--studio", a.studio], cwd=REPO, capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
        print("baza:", (r.stdout or r.stderr).strip()[-300:])
        if r.returncode:
            return r.returncode
    czesci = ["local f = game.ReplicatedStorage.FilmZapowiedz",
              "local function m(n, s) local o = f:FindFirstChild(n); if o then o:Destroy() end; "
              "local x = Instance.new('ModuleScript'); x.Name = n; x.Source = s; x.Parent = f end"]
    nazwy = [n[:-5] for n in sorted(os.listdir(os.path.join(TU, "zrodla"))) if n.endswith(".luau")]
    for n in nazwy:
        with open(os.path.join(TU, "zrodla", n + ".luau"), encoding="utf-8") as f:
            czesci.append("m(%s, %s)" % (dlugi_napis(n), dlugi_napis(f.read())))
    czesci.append("return 'seria: %s'" % ", ".join(nazwy))
    kod, wyj = luau("\n".join(czesci), a.studio)
    print(wyj.strip()[-300:])
    if kod:
        return kod
    lista = list(LISTA) if a.awatary else []
    for wpis in a.nick:
        nick, _, id_postaci = wpis.partition("=")
        nr = id_uzytkownika(nick)
        if not nr:
            print("nick %s: nie ma takiego konta" % nick)
            continue
        lista.append({"id": id_postaci or "nick_" + "".join(c for c in nick if c.isalnum() or c == "_"), "uzytkownik": nr,
                      "nick": nick})
    if a.osoby:
        with open(a.osoby, encoding="utf-8") as f:
            for o in json.load(f):
                o = dict(o)
                o["uzytkownik"] = o.get("uzytkownik") or id_uzytkownika(o["nick"])
                if not o["uzytkownik"]:
                    print("osoba %s: nie ma takiego konta" % o["id"])
                    continue
                o["kot"] = json.dumps(o.get("kot") or {}, ensure_ascii=False)
                lista.append(o)
    nr = 0
    for plik in a.dawni:
        with open(plik, encoding="utf-8") as f:
            for o in json.load(f):
                if any(x.get("nick") == o["nick"] for x in lista):
                    continue
                nr += 1
                o = dict(o, id="w%02d" % nr)
                k = dict(o.get("kot") or {})
                for p in ("poprawka", "spada"):
                    k.pop(p, None)
                if k.get("gag") == "miecz":  # na wspólnym zdjęciu spada tylko kot z dzisiejszego filmu
                    k["gag"] = "kiwa"
                o["kot"] = json.dumps(k, ensure_ascii=False)
                lista.append(o)
    if lista:
        with open(os.path.join(TU, "awatary.luau"), encoding="utf-8") as f:
            # znacznik stoi też w opisie na górze pliku, więc podmieniam tylko ten w pętli
            kod, wyj = luau(f.read().replace("in __LISTA__ do", "in " + na_luau(lista) + " do", 1), a.studio, timeout=300)
        print(wyj.strip()[-6000:])
        if kod:
            return kod
    if a.zapisz:
        r = subprocess.run([sys.executable, "-B", os.path.join(REPO, "tools", "studio_mcp.py"), "call", "save_place",
                            "--args", json.dumps({"studio_id": a.studio})], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=120)
        print((r.stdout or r.stderr).strip()[-200:])
    return 0


if __name__ == "__main__":
    sys.exit(main())
