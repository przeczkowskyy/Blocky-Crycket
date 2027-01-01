#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Komentarze z Instagrama: czyta je sam, wyłapuje nicki z Roblox i podpowiada odpowiedzi.

    python tools/marketing/komentarze.py klucz            # jednorazowo: wklej klucz (nie pokazuje się na ekranie)
    python tools/marketing/komentarze.py czytaj           # jedno czytanie, wynik na ekran i do pliku
    python tools/marketing/komentarze.py czytaj --co 10   # powtarza co 10 minut, aż do Ctrl+C

Działa przez oficjalne API Instagrama, z kluczem z „Unified login” (nowe aplikacje w Meta, potrzebne darmowe portfolio
firmy), z „Facebook login” (strona na Facebooku połączona z Instagramem) albo ze starszego „Instagram login”; rodzaj klucza rozpoznaje samo. Tylko czyta: niczego nie publikuje, nie lubi
i nie usuwa. Odpowiada i usuwa człowiek.

Prywatność (repo jest publiczne, a wśród widzów są dzieci):
- klucz, stan i komentarze leżą poza repo: %LOCALAPPDATA%\\BlockyCrycket\\marketing\\instagram\\
- nazwy kont z Instagrama nie są nigdzie zapisywane; osoba to skrót z solą, potrzebny tylko po to, żeby połączyć
  „nie ma mnie tam” z nickiem, który ta sama osoba podała pod innym filmem
- zapisujemy wyłącznie nick z Roblox, który ktoś sam podał, i to, kiedy o niego poprosił
"""
import argparse
import datetime as dt
import getpass
import glob
import hashlib
import json
import os
import re
import secrets
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ADRESY = {"instagram": os.environ.get("BC_IG_ADRES", "https://graph.instagram.com"),
          "wspolny": os.environ.get("BC_FB_ADRES", "https://graph.facebook.com")}
ROBLOX = os.environ.get("BC_ROBLOX_ADRES", "https://users.roblox.com")
WERSJA = "v27.0"
DANE = os.environ.get("BC_MARKETING") or os.path.join(os.environ.get("LOCALAPPDATA", "."), "BlockyCrycket", "marketing")
FOLDER = os.path.join(DANE, "instagram")
KLUCZ = os.path.join(FOLDER, "klucz.json")
STAN = os.path.join(FOLDER, "stan.json")
WYNIK = os.path.join(FOLDER, "KOMENTARZE - do odpowiedzi.txt")
NICKI = os.path.join(DANE, "seria_kot_nicki")

NA_LISCIE = "You're on the list! 🐱"
ZNOWU = "We see you! You're on the list 🐱"
ZROBIONY = "You're in Day %s 🐱 Look closely!"
BRAK_KONTA = "I can't find that username on Roblox 😭 Can you check the spelling?"
BEZ_NICKA = "What's your Roblox username? 🐱"

# zwykłe słowa, które też bywają kontami w Roblox
SLOWA = set("""the and you your for are was not this that with have has had but can could would will just like love make made
me my mine pls please plz yo bro bruh sis hey hello hii hi omg lol lmao wow cool nice cute good great best same real day days
add do turn into cat cats next one now when where wheres what whats who how why yes no ok okay user username name is its im
i'm am in on of to at be so too add ask asking game roblox blox insta tiktok video film part rq rn fr ong ngl tbh him her his
she he they them we us our there here man dude guy guys girl boy someone everyone anyone more again still wait want need get
got give head hair shirt evil larry first second third real fake""".split())
WSKAZUJE = {"user", "username", "name", "me", "do", "add", "for", "is", "im", "turn", "make", "try"}
TOKEN = re.compile(r"(?<![A-Za-z0-9_@.#/])@?([A-Za-z0-9_]{3,20})(?![A-Za-z0-9_])")
DANE_OSOBOWE = re.compile(r"(\+?\d[\d \-]{8,}\d)|([\w.+-]+@[\w-]+\.\w{2,})|\b(years? old|my school|my address|i live (in|at)|my phone|my number)\b", re.I)
SZUKA = re.compile(r"(not there|where('?s| is)? (mine|me|am i)|where am i|you forgot|forgot me|me next|can i be|do me|add me|make me|turn me|pls me|im not|i'm not)", re.I)


class Blad(Exception):
    pass


def _pobierz(adres, dane=None):
    """Zwraca JSON. Komunikat błędu nigdy nie zawiera adresu, bo w adresie jest klucz."""
    zad = urllib.request.Request(adres, headers={"User-Agent": "komentarze/1", "Accept": "application/json"})
    if dane is not None:
        zad.data = json.dumps(dane).encode()
        zad.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(zad, timeout=30) as o:
            return json.loads(o.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            b = json.loads(e.read().decode("utf-8", "replace")).get("error", {})
            tekst = "%s (kod %s)" % (b.get("message", "bez opisu"), b.get("code", "?"))
        except (ValueError, AttributeError):
            tekst = "bez opisu"
        raise Blad("serwer odpowiedział %d: %s" % (e.code, re.sub(r"(IG|EA)[A-Za-z0-9_-]{20,}", "<klucz>", tekst))) from None
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise Blad("brak połączenia (%s)" % type(e).__name__) from None


def _ig(k, sciezka, **pola):
    pola["access_token"] = k["klucz"]
    return _pobierz("%s/%s?%s" % (ADRESY[k["rodzaj"]], sciezka, urllib.parse.urlencode(pola)))


def _strony(k, sciezka, najwyzej=40, **pola):
    d = _ig(k, sciezka, **pola)
    while True:
        yield from d.get("data", [])
        dalej = (d.get("paging") or {}).get("next")
        najwyzej -= 1
        if not dalej or najwyzej <= 0 or not dalej.startswith(ADRESY[k["rodzaj"]] + "/"):
            return
        d = _pobierz(dalej)


def _czytaj(plik, domyslnie):
    try:
        with open(plik, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return domyslnie


def _zapisz(plik, dane):
    os.makedirs(os.path.dirname(plik), exist_ok=True)
    with open(plik + ".tmp", "w", encoding="utf-8") as f:
        json.dump(dane, f, ensure_ascii=False, indent=1)
    os.replace(plik + ".tmp", plik)


def _teraz():
    return dt.datetime.now(dt.timezone.utc)


def _czas(s):
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%S%z")


# ------------------------------------------------------------------ klucz

def zapisz_klucz(klucz, konto=None):
    """Sprawdza klucz na koncie i zapisuje go poza repo. Zwraca nazwę konta."""
    klucz = klucz.strip().strip('"').strip()
    if len(klucz) < 30 or re.search(r"\s", klucz):
        raise Blad("to nie wygląda na klucz: jest za krótki albo ma spacje w środku")
    bledy = []
    for rodzaj in (["instagram", "wspolny"] if klucz.startswith("IG") else ["wspolny", "instagram"]):
        k = {"klucz": klucz, "rodzaj": rodzaj, "od": _teraz().isoformat()}
        try:
            konta = _konta(k)
        except Blad as e:
            bledy.append(str(e))
            continue
        if konto:
            konta = [x for x in konta if x[1].lower() == konto.lower()]
        if not konta:
            raise Blad("klucz działa, ale nie ma dostępu do żadnego konta na Instagramie")
        if len(konta) > 1:
            raise Blad("klucz ma kilka kont: %s; dodaj --konto <nazwa>" % ", ".join(x[1] for x in konta))
        k["konto"], k["nazwa"] = konta[0]
        _zapisz(KLUCZ, k)
        return k["nazwa"]
    raise Blad("klucz nie działa. " + " / ".join(bledy))


def _konta(k):
    if k["rodzaj"] == "wspolny":
        try:
            konta = [(x["id"], x.get("username", "?")) for x in _ig(k, WERSJA + "/me/assigned_instagram_accounts", fields="id,username").get("data", [])]
        except Blad:
            konta = []
        if konta:
            return konta
        # klucz z „Facebook login”: konto na Instagramie jest podpięte do strony na Facebooku
        strony = _ig(k, WERSJA + "/me/accounts", fields="name,instagram_business_account{id,username}", limit=100).get("data", [])
        konta = [(x["instagram_business_account"]["id"], x["instagram_business_account"].get("username", "?")) for x in strony if x.get("instagram_business_account")]
        if strony and not konta:
            raise Blad("klucz widzi na Facebooku tylko: %s, a do żadnej z tych stron nie jest podłączony profesjonalny profil na Instagramie; "
                       "przy wydawaniu klucza trzeba zaznaczyć stronę połączoną z Instagramem" % ", ".join(x.get("name", "?") for x in strony))
        return konta
    d = _ig(k, WERSJA + "/me", fields="user_id,username")
    d = d["data"][0] if isinstance(d.get("data"), list) and d["data"] else d
    return [(str(d["user_id"]), d.get("username", "?"))] if d.get("user_id") else []


def wez_klucz():
    k = _czytaj(KLUCZ, None)
    if not k:
        raise Blad("nie ma klucza; uruchom: python tools/marketing/komentarze.py klucz")
    wiek = _teraz() - dt.datetime.fromisoformat(k["od"])
    if k["rodzaj"] == "instagram" and wiek > dt.timedelta(days=20):  # ten klucz żyje 60 dni i daje się odnowić
        try:
            k.update(klucz=_ig(k, "refresh_access_token", grant_type="ig_refresh_token")["access_token"], od=_teraz().isoformat())
            _zapisz(KLUCZ, k)
            return k
        except (Blad, KeyError):
            pass
    if wiek > dt.timedelta(days=50):
        print("UWAGA: klucz ma %d dni. Jeśli ustawiono mu 60 dni, trzeba niedługo wkleić nowy." % wiek.days)
    return k


# ------------------------------------------------------------------ nicki

def kandydaci(tekst):
    """Słowa, które mogą być nickiem: (pewne, możliwe)."""
    pewne, mozliwe = [], []
    slowa = list(TOKEN.finditer(tekst))
    for i, m in enumerate(slowa):
        s = m.group(1)
        if s.isdigit() or s.startswith("_") or s.endswith("_") or s.count("_") > 1:
            continue
        if re.search(r"\d|_", s) or re.search(r"[a-z][A-Z]", s):
            if not re.fullmatch(r"(?i)(day|part|lv|lvl|level|top|ep)\d+", s):
                pewne.append(s)
            continue
        poprz = re.findall(r"[A-Za-z']+", tekst[:m.start()])
        if s.lower() in SLOWA or len(s) < 4:
            continue
        if len(slowa) == 1 or (poprz and poprz[-1].lower() in WSKAZUJE):
            mozliwe.append(s)
    return pewne, mozliwe


def konta_roblox(nicki):
    """Nick małymi literami → prawdziwa pisownia, gdy konto istnieje."""
    wynik, nicki = {}, sorted(set(nicki), key=str.lower)
    for i in range(0, len(nicki), 50):
        d = _pobierz(ROBLOX + "/v1/usernames/users", {"usernames": nicki[i:i + 50], "excludeBannedUsers": True})
        for x in d.get("data", []):
            wynik[x["requestedUsername"].lower()] = x["name"]
    return wynik


def zrobieni():
    """Nick małymi literami → numer dnia serii, z prywatnych list osób."""
    w = {}
    for p in glob.glob(os.path.join(NICKI, "dzien*", "osoby.json")):
        dzien = re.search(r"dzien(\d+)", p).group(1)
        for o in re.findall(r'"nick"\s*:\s*"([^"]+)"', open(p, encoding="utf-8").read()):
            w[o.lower()] = dzien
    w.update({k.lower(): str(v) for k, v in _czytaj(os.path.join(NICKI, "zrobieni_recznie.json"), {}).items()})
    return w


# ------------------------------------------------------------------ czytanie

def zbierz(klucz, filmow=30):
    nasz = klucz["nazwa"].lower()
    kom = []
    filmy = []
    for m in _strony(klucz, "%s/%s/media" % (WERSJA, klucz["konto"]), najwyzej=1, fields="id,caption,timestamp,permalink,comments_count", limit=filmow):
        podpis = (m.get("caption") or "bez podpisu").split("\n")[0][:60]
        filmy.append({"podpis": podpis, "ile": m.get("comments_count", 0)})
        if not m.get("comments_count"):
            continue
        for k in _strony(klucz, "%s/%s/comments" % (WERSJA, m["id"]), limit=50,
                         fields="id,text,timestamp,username,from,replies{id,username,timestamp}"):
            autor = (k.get("username") or (k.get("from") or {}).get("username") or "").lower()
            if autor and autor == nasz:
                continue
            odp = [(r.get("username") or "").lower() for r in (k.get("replies") or {}).get("data", [])]
            kom.append({"id": k["id"], "film": podpis, "link": m.get("permalink", ""), "tekst": (k.get("text") or "").strip(),
                        "kiedy": k["timestamp"], "odpowiedziane": nasz in odp,
                        "osoba": str((k.get("from") or {}).get("id") or autor or k["id"])})
    return kom, filmy


def opracuj(kom, stan):
    """Dopisuje nicki do stanu i zwraca komentarze z podpowiedziami, od najstarszego."""
    sol = stan.setdefault("sol", secrets.token_hex(16))
    osoby, nicki = stan.setdefault("osoby", {}), stan.setdefault("nicki", {})
    stan.setdefault("widziane", [])
    widziane = set(stan["widziane"])
    gotowe = zrobieni()
    kom = sorted(kom, key=lambda k: k["kiedy"])
    for k in kom:
        k["pewne"], k["mozliwe"] = kandydaci(k["tekst"])
        k["osoba"] = hashlib.sha256((sol + k["osoba"]).encode()).hexdigest()[:16]
        k["nowy"] = k["id"] not in widziane
    konta = konta_roblox([n for k in kom for n in k["pewne"] + k["mozliwe"]]) if kom else {}
    for k in kom:
        k["nick"] = next((konta[n.lower()] for n in k["pewne"] + k["mozliwe"] if n.lower() in konta), None)
        if k["nick"]:
            osoby[k["osoba"]] = k["nick"]
            n = nicki.setdefault(k["nick"], {"od": k["kiedy"], "film": k["film"], "prosby": []})
            n["od"] = min(n["od"], k["kiedy"])
            if k["id"] not in n["prosby"]:
                n["prosby"].append(k["id"])
    for k in kom:
        znany = k["nick"] or osoby.get(k["osoba"])
        k["znany"] = znany
        k["uwaga"] = "SPRAWDŹ: może zawierać dane osobowe; jeśli tak, usuń komentarz" if DANE_OSOBOWE.search(k["tekst"]) else ""
        if k["nick"]:
            d = gotowe.get(k["nick"].lower())
            k["odp"] = ZROBIONY % d if d else (ZNOWU if len(nicki[k["nick"]]["prosby"]) > 1 else NA_LISCIE)
        elif SZUKA.search(k["tekst"]) and znany:
            d = gotowe.get(znany.lower())
            k["odp"] = ZROBIONY % d if d else ZNOWU
        elif k["pewne"] or (k["mozliwe"] and (SZUKA.search(k["tekst"]) or "username" in k["tekst"].lower())):
            k["odp"] = BRAK_KONTA
        elif SZUKA.search(k["tekst"]):
            k["odp"] = BEZ_NICKA
        else:
            k["odp"] = ""
    stan["widziane"] = sorted(widziane | {k["id"] for k in kom})
    return kom, gotowe


def _temu(s):
    m = int((_teraz() - _czas(s)).total_seconds() // 60)
    return "%d min temu" % m if m < 60 else "%d godz. temu" % (m // 60) if m < 2880 else "%d dni temu" % (m // 1440)


def raport(kom, gotowe, stan, filmy):
    l = ["KOMENTARZE Z INSTAGRAMA — stan %s" % dt.datetime.now().strftime("%d.%m.%Y, %H:%M"), ""]
    czekaja = [k for k in kom if not k["odpowiedziane"]]
    l.append("Filmów: %d · komentarzy: %d · nowych: %d · bez naszej odpowiedzi: %d"
             % (len(filmy), len(kom), sum(k["nowy"] for k in kom), len(czekaja)))
    pilne = [k for k in czekaja if k["uwaga"]]
    if pilne:
        l += ["", "=" * 60, "NAJPIERW TO"]
        l += ["- „%s” (%s, %s)\n  %s" % (k["tekst"], k["film"], _temu(k["kiedy"]), k["uwaga"]) for k in pilne]
    l += ["", "=" * 60, "DO ODPOWIEDZI (od najnowszego)"]
    z = [k for k in reversed(czekaja) if k["odp"] and not k["uwaga"]]
    for k in z:
        l += ["", "%s „%s”" % ("[NOWY]" if k["nowy"] else "[ ]", k["tekst"]),
              "  pod: %s · %s%s" % (k["film"], _temu(k["kiedy"]), " · nick: " + k["znany"] if k["znany"] else ""),
              "  odpisz: %s" % k["odp"]]
    if not z:
        l.append("nic")
    kol = sorted((v["od"], n, len(v["prosby"])) for n, v in stan["nicki"].items() if n.lower() not in gotowe)
    l += ["", "=" * 60, "KOGO JESZCZE NIE ZROBILIŚMY (%d, w kolejności próśb)" % len(kol)]
    l += ["%d. %s · od %s%s" % (i + 1, n, _czas(od).astimezone().strftime("%d.%m %H:%M"), " · prosi %d razy" % ile if ile > 1 else "")
          for i, (od, n, ile) in enumerate(kol)]
    r = [k for k in reversed(czekaja) if not k["odp"] and not k["uwaga"]]
    l += ["", "=" * 60, "POZOSTAŁE, bez podpowiedzi (%d)" % len(r)]
    l += ["- „%s” (%s, %s)" % (k["tekst"], k["film"], _temu(k["kiedy"])) for k in r]
    return "\n".join(l) + "\n"


def jedno_czytanie(filmow=30):
    klucz = wez_klucz()
    stan = _czytaj(STAN, {})
    kom, filmy = zbierz(klucz, filmow)
    kom, gotowe = opracuj(kom, stan)
    t = raport(kom, gotowe, stan, filmy)
    _zapisz(STAN, stan)
    with open(WYNIK, "w", encoding="utf-8-sig", newline="\r\n") as f:
        f.write(t)
    ile = sum(f["ile"] for f in filmy)
    if ile and not kom:
        t += ("\nUWAGA: Instagram podaje %d komentarzy, ale nie oddał żadnego. Sprawdź, czy klucz ma uprawnienie "
              "instagram_manage_comments, a potem tryb aplikacji w Meta.\n" % ile)
    return t, sum(k["nowy"] for k in kom)


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="polecenie", required=True)
    w = sub.add_parser("klucz", help="zapisz klucz dostępu (wpisywany bez pokazywania)")
    w.add_argument("--konto", help="nazwa konta, gdy klucz ma ich kilka")
    c = sub.add_parser("czytaj", help="przeczytaj komentarze pod ostatnimi filmami")
    c.add_argument("--filmow", type=int, default=30)
    c.add_argument("--co", type=int, metavar="MINUT", help="powtarzaj co tyle minut (najmniej 5)")
    a = ap.parse_args()
    try:
        if a.polecenie == "klucz":
            print("Wklej klucz z Meta (Ctrl+V albo prawy przycisk myszy) i naciśnij Enter. Nic się nie pokaże, tak ma być.")
            print("Działa. Konto: %s. Klucz zapisany tylko na tym komputerze." % zapisz_klucz(getpass.getpass("Klucz: "), a.konto))
            return 0
        while True:
            try:
                t, nowych = jedno_czytanie(a.filmow)
            except Blad as e:
                if not a.co:
                    raise
                print("%s %s, próbuję dalej" % (dt.datetime.now().strftime("%H:%M"), e), flush=True)
                time.sleep(max(5, a.co) * 60)
                continue
            print(t if not a.co else "%s nowych: %d" % (dt.datetime.now().strftime("%H:%M"), nowych), flush=True)
            if not a.co:
                return 0
            time.sleep(max(5, a.co) * 60)
    except Blad as e:
        print("BŁĄD: %s" % e)
        return 1
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    sys.exit(main())
