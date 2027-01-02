#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Komentarze z Instagrama: czyta je sam, wyłapuje nicki z Roblox i podpowiada odpowiedzi.

    python tools/marketing/komentarze.py klucz            # jednorazowo: wklej klucz (nie pokazuje się na ekranie)
    python tools/marketing/komentarze.py czytaj           # jedno czytanie, wynik na ekran i do pliku
    python tools/marketing/komentarze.py czytaj --co 10   # powtarza co 10 minut, aż do Ctrl+C
    python tools/marketing/komentarze.py odpowiadaj --probnie   # pokazuje, co by wysłało, i niczego nie wysyła
    python tools/marketing/komentarze.py odpowiadaj       # czyta co 10 minut i samo odpisuje „jesteś na liście”

Działa przez oficjalne API Instagrama, z kluczem z „Unified login” (nowe aplikacje w Meta, potrzebne darmowe portfolio
firmy), z „Facebook login” (strona na Facebooku połączona z Instagramem) albo ze starszego „Instagram login”; rodzaj klucza rozpoznaje samo.

Co robi samo, a co człowiek:
- „czytaj” tylko czyta
- „odpowiadaj” (zgoda Karola, 1.01.2027) wysyła z naszego konta dwa rodzaje odpowiedzi: „jesteś na liście” i „jesteś w Day N”,
  tylko do osób, które same podały istniejący nick z Roblox. Jedna odpowiedź na osobę na dobę, kilka wersji tekstu, przerwy
  po 2–3,5 minuty, najwyżej 120 na dobę; przy pierwszym sprzeciwie Instagrama przestaje
- inne odpowiedzi (pytania, pomyłki w nickach) wychodzą dopiero wtedy, gdy ktoś je przejrzał i wpisał do reczne.json
  ({numer komentarza: tekst}); możliwych danych osobowych narzędzie nie rusza, a usuwa tylko człowiek
- stop: plik STOP.txt w folderze danych, czyli „Komentarze - zatrzymaj odpowiedzi.cmd” w folderze z filmami

Prywatność (repo jest publiczne, a wśród widzów są dzieci):
- klucz, stan i komentarze leżą poza repo: %LOCALAPPDATA%\\BlockyCrycket\\marketing\\instagram\\
- nazwy kont z Instagrama nie są nigdzie zapisywane; osoba to skrót z solą, potrzebny tylko po to, żeby połączyć
  „nie ma mnie tam” z nickiem, który ta sama osoba podała pod innym filmem
- zapisujemy wyłącznie nick z Roblox, który ktoś sam podał, i to, kiedy o niego poprosił
"""
import argparse
import concurrent.futures
import datetime as dt
import getpass
import glob
import hashlib
import json
import os
import random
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
WYSLANE = os.path.join(FOLDER, "wyslane.json")
RECZNE = os.path.join(FOLDER, "reczne.json")
STOP = os.path.join(FOLDER, "STOP.txt")
DZIALA = os.path.join(FOLDER, "odpowiada.txt")
NICKI = os.path.join(DANE, "seria_kot_nicki")
NA_DOBE = 120
PRZERWA = tuple(float(x) for x in os.environ.get("BC_IG_PRZERWA", "120,210").split(","))  # sekundy między odpowiedziami

NA_LISCIE = "You're on the list! 🐱"
ZNOWU = "We see you! You're on the list 🐱"
WERSJE = {NA_LISCIE: [NA_LISCIE, "Got it, you're on the list 🐱", "Added you to the list! 🐱", "Your username is on the list now 🐱", "Yep, you're on the list! 🐱"],
          ZNOWU: [ZNOWU, "Not forgotten, you're on the list 🐱", "You're already on the list, promise 🐱", "Yes! You're on the list 🐱"]}
ZROBIONY = "You're in Day %s 🐱 Look closely!"
WERSJE_ZROBIONY = [ZROBIONY, "Look closely, you're in Day %s 🐱", "Your cat is in Day %s 🐱 Did you spot it?", "You made it into Day %s 🐱 Look closely!"]
BRAK_KONTA = "I can't find that username on Roblox 😭 Can you check the spelling?"
O_GRE = "It's CatCraftia on Roblox 🐱 (16+ for now)"
CZY_NICK = "Is that your Roblox username? 🐱"
BEZ_NICKA = "What's your Roblox username? 🐱"

# zwykłe słowa, które też bywają kontami w Roblox
SLOWA = set("""the and you your for are was not this that with have has had but can could would will just like love make made
me my mine pls please plz yo bro bruh sis hey hello hii hi omg lol lmao wow cool nice cute good great best same real day days
add do turn into cat cats next one now when where wheres what whats who how why yes no ok okay user username name is its im
i'm am in on of to at be so too add ask asking game roblox blox insta tiktok video film part rq rn fr ong ngl tbh him her his
she he they them we us our there here man dude guy guys girl boy someone everyone anyone more again still wait want need get
got give head hair shirt evil larry first second third real fake uh um hm ah aw haha all any yay finally thanks thank watching video amazing awesome
beautiful funny perfect followed follow next also then much very really cute lovely part hope never always picked pick wrong right find found btw head guess favorite
about remember know think say said tell see look come back time people thing things only other over after before because way well even most every
going gonna wanna gotta please guys ever since until while who whose which maybe literally actually already account display actual sister brother friend
ty tysm thx thnx thankyou yeah yea yeh yep yup yaay woo woah woohoo hehe hihi lets heck goat goated plss
bestie waiting wait tomorrow today tonight yesterday soon later minute minutes hour hours week weeks month asked told comment commented reply answer
chance happy sad hope miss missed wish sorry welcome color colour black white red blue green pink purple orange brown grey gray""".split())


def _zwin(s):
    """„Plsssss” i „meeee” to dalej „pls” i „me”."""
    return re.sub(r"(.)\1+", r"\1", s.lower())


ZWINIETE = {_zwin(s) for s in SLOWA}
WSKAZUJE = {"user", "username", "name", "me", "do", "add", "for", "is", "im", "turn", "make", "try"}
TOKEN = re.compile(r"(?<![A-Za-z0-9_@.#/])@?([A-Za-z0-9_]{3,20})(?![A-Za-z0-9_])")
DANE_OSOBOWE = re.compile(r"(?<!\w)(\+?\d[\d \-]{8,}\d)|([\w.+-]+@[\w-]+\.\w{2,})|\b(years? old|my school|my address|i live (in|at)|my phone|my number)\b", re.I)
PYTA_O_GRE = re.compile(r"(?i)((what|which|whats|what's|wich).{0,12}\bgame\b|\bgame.{0,6}(name|called|link)|name of (the|this) game|link (to|of) (the|this) game)")
SAMO_MNIE = re.compile(r"(?i)\W*((pl+e*a*[sz]+e*|yo|ok)\W+)*me+(\W+(pl+e*a*[sz]+e*|too|next))*\W*")
SZUKA = re.compile(r"(not there|where('?s| is)? (mine|me|am i)|where am i|you forgot|forgot me|me next|can i be|do me|add me|remember me|about me+\b|make me|turn me|pls me|im not|i'm not)", re.I)


class Blad(Exception):
    kod = None  # numer błędu z Meta, gdy serwer go podał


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
        kod = None
        try:
            b = json.loads(e.read().decode("utf-8", "replace")).get("error", {})
            kod = b.get("code", 0)
            tekst = "%s (kod %s)" % (b.get("message", "bez opisu"), b.get("code", "?"))
        except (ValueError, AttributeError):
            tekst = "bez opisu"
        blad = Blad("serwer odpowiedział %d: %s" % (e.code, re.sub(r"(IG|EA)[A-Za-z0-9_-]{20,}", "<klucz>", tekst)))
        if adres.startswith(tuple(ADRESY.values())):  # błąd z Roblox nie jest odmową Instagrama
            blad.kod = kod if kod is not None else e.code
        raise blad from None
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise Blad("brak połączenia (%s)" % type(e).__name__) from None


def _ig(k, sciezka, **pola):
    pola["access_token"] = k["klucz"]
    return _pobierz("%s/%s?%s" % (ADRESY[k["rodzaj"]], sciezka, urllib.parse.urlencode(pola)))


def _wyslij(k, sciezka, **pola):
    return _pobierz("%s/%s" % (ADRESY[k["rodzaj"]], sciezka), dict(pola, access_token=k["klucz"]))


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


def zamek(plik):
    """Jedno narzędzie naraz. Zwraca uchwyt albo None, gdy działa drugie; system zwalnia zamek nawet po zabiciu procesu."""
    os.makedirs(os.path.dirname(plik), exist_ok=True)
    f = open(plik, "a+")
    try:
        if os.name == "nt":
            import msvcrt
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        f.close()
        return None
    return f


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
        if konta:
            return konta
        # nowsze strony nie trafiają na listę „accounts”; wtedy numery kont z Instagrama są w opisie samego klucza
        zakresy = _ig(k, WERSJA + "/debug_token", input_token=k["klucz"]).get("data", {}).get("granular_scopes", [])
        for nr in [i for z in zakresy if z.get("scope") == "instagram_manage_comments" for i in z.get("target_ids", [])]:
            konta.append((str(nr), _ig(k, WERSJA + "/" + str(nr), fields="username").get("username", "?")))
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
    obce = {m.group(1).lower() for m in slowa if not m.group(0).startswith("@") and _zwin(m.group(1)) not in ZWINIETE}
    for i, m in enumerate(slowa):
        s = m.group(1)
        if m.group(0).startswith("@"):  # to może być znajomy z Instagrama, więc najpierw pytamy
            continue
        if s.isdigit() or s.startswith("_") or s.endswith("_") or s.count("_") > 1:
            continue
        if re.search(r"\d|_", s) or re.search(r"[a-z][A-Z]", s):
            if not re.fullmatch(r"(?i)(day|part|lv|lvl|level|top|ep)\d+", s):
                pewne.append(s)
            continue
        poprz = re.findall(r"[A-Za-z']+", tekst[:m.start()])
        if _zwin(s) in ZWINIETE or len(s) < 4:
            continue
        if len(obce) == 1 or (poprz and poprz[-1].lower() in WSKAZUJE):
            mozliwe.append(s)
    return pewne, mozliwe


def konta_roblox(nicki, pamiec):
    """Nick małymi literami → prawdziwa pisownia, gdy konto istnieje. Roblox nie lubi częstych pytań, więc pamiętamy:
    istniejące konta na stałe, nieistniejące przez dobę (ktoś mógł właśnie założyć konto)."""
    wczoraj = (_teraz() - dt.timedelta(hours=24)).isoformat()
    wynik = {n.lower(): pamiec[n.lower()][0] for n in nicki if n.lower() in pamiec and pamiec[n.lower()][0]}
    nicki = sorted({n.lower() for n in nicki if n.lower() not in pamiec or (not pamiec[n.lower()][0] and pamiec[n.lower()][1] < wczoraj)})
    for i in range(0, len(nicki), 50):
        d = _pobierz(ROBLOX + "/v1/usernames/users", {"usernames": nicki[i:i + 50], "excludeBannedUsers": True})
        sa = {x["requestedUsername"].lower(): x["name"] for x in d.get("data", [])}
        wynik.update(sa)
        for n in nicki[i:i + 50]:
            pamiec[n] = [sa.get(n, ""), _teraz().isoformat()]
    return wynik


NIEWYDANY = "NIEWYDANY.txt"  # taki plik w folderze dnia = film jeszcze nie jest opublikowany


def zrobieni():
    """Nick małymi literami → numer dnia serii, z prywatnych list osób."""
    w = {}
    for p in glob.glob(os.path.join(NICKI, "dzien*", "osoby.json")):
        if os.path.exists(os.path.join(os.path.dirname(p), NIEWYDANY)):
            continue  # film jest w budowie: nikomu nie piszemy „You're in Day N”, dopóki nie wyjdzie
        dzien = re.search(r"dzien(\d+)", p).group(1)
        for o in re.findall(r'"nick"\s*:\s*"([^"]+)"', open(p, encoding="utf-8").read()):
            w[o.lower()] = dzien
    w.update({k.lower(): str(v) for k, v in _czytaj(os.path.join(NICKI, "zrobieni_recznie.json"), {}).items()})
    return w


# ------------------------------------------------------------------ czytanie

def zbierz(klucz, filmow=30):
    nasz = klucz["nazwa"].lower()
    kom, filmy, czytac = [], [], []
    for m in _strony(klucz, "%s/%s/media" % (WERSJA, klucz["konto"]), najwyzej=1, fields="id,caption,timestamp,permalink,comments_count", limit=filmow):
        podpis = (m.get("caption") or "bez podpisu").split("\n")[0][:60]
        filmy.append({"podpis": podpis, "ile": m.get("comments_count", 0)})
        if not m.get("comments_count"):
            continue
        czytac.append((m["id"], podpis, m.get("permalink", "")))

    def film(co):
        nr, podpis, link = co
        w = []
        for k in _strony(klucz, "%s/%s/comments" % (WERSJA, nr), limit=50,
                         fields="id,text,timestamp,username,from,replies{id,text,username,timestamp,from}"):
            watek = [k] + sorted((k.get("replies") or {}).get("data", []), key=lambda r: r.get("timestamp", ""))
            kto = [(x.get("username") or (x.get("from") or {}).get("username") or "").lower() for x in watek]
            for i, x in enumerate(watek):  # odpowiedzi w wątku też czytamy: ludzie podają nicki pod naszym komentarzem
                if kto[i] == nasz and nasz:
                    continue
                w.append({"id": x["id"], "film": podpis, "link": link, "tekst": re.sub(r"(?i)^(@%s\s*)+" % re.escape(nasz), "", (x.get("text") or "").strip()),
                          "kiedy": x.get("timestamp") or k["timestamp"], "odpowiedziane": nasz in kto[i + 1:], "w_watku": i > 0,
                          "rodzic": k["id"], "konto": kto[i],  # tylko w pamięci, do wysłania odpowiedzi
                          "osoba": str(kto[i] or (x.get("from") or {}).get("id") or x["id"])})
        return w

    with concurrent.futures.ThreadPoolExecutor(6) as p:
        for w in p.map(film, czytac):
            kom += w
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
    konta = konta_roblox([n for k in kom for n in k["pewne"] + k["mozliwe"]], stan.setdefault("konta", {})) if kom else {}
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
        if PYTA_O_GRE.search(k["tekst"]) and not k["nick"]:
            k["odp"] = O_GRE
        elif k["nick"]:
            d = gotowe.get(k["nick"].lower())
            k["odp"] = ZROBIONY % d if d else (ZNOWU if len(nicki[k["nick"]]["prosby"]) > 1 else NA_LISCIE)
        elif (SZUKA.search(k["tekst"]) or SAMO_MNIE.fullmatch(k["tekst"])) and znany:
            d = gotowe.get(znany.lower())
            k["odp"] = ZROBIONY % d if d else ZNOWU
        elif k["pewne"] or (k["mozliwe"] and (SZUKA.search(k["tekst"]) or "username" in k["tekst"].lower())):
            k["odp"] = BRAK_KONTA
        elif not k["w_watku"] and re.search(r"(^|\s)@[A-Za-z0-9_]{3,20}(?![\w.])", k["tekst"]):
            k["odp"] = CZY_NICK
        elif SZUKA.search(k["tekst"]) or SAMO_MNIE.fullmatch(k["tekst"]):
            k["odp"] = BEZ_NICKA
        else:
            k["odp"] = ""
        slow = len(set(re.findall(r"\w+", k["tekst"].lower())))
        pewny = k["nick"] in {konta.get(n.lower()) for n in k["pewne"]} or slow <= 3 or "username" in k["tekst"].lower()
        k["samo"] = bool(_wersje(k["odp"]) and not k["uwaga"] and "@" not in k["tekst"] and (pewny if k["nick"] else znany))
    stan["widziane"] = sorted(widziane | {k["id"] for k in kom})
    return kom, gotowe


def _wersje(odp):
    """Wersje tekstu odpowiedzi, którą narzędzie może wysłać samo; pusta lista = zostaje człowiekowi."""
    dzien = re.fullmatch(re.escape(ZROBIONY).replace("%s", r"(\d+)"), odp)
    return [w % dzien.group(1) for w in WERSJE_ZROBIONY] if dzien else WERSJE.get(odp, [])


def _temu(s):
    m = int((_teraz() - _czas(s)).total_seconds() // 60)
    return "%d min temu" % m if m < 60 else "%d godz. temu" % (m // 60) if m < 2880 else "%d dni temu" % (m // 1440)


def _skrot(s, ile=110):
    s = " ".join(s.split())
    return s if len(s) <= ile else s[:ile].rstrip() + "…"


def _po_jednym(kom):
    """Jedna odpowiedź na osobę: zostaje jej najnowszy komentarz. `kom` od najnowszego."""
    byly, w = {}, []
    for k in kom:
        kto = (k["znany"] or k["osoba"]).lower()
        if kto in byly:
            byly[kto]["razem"] += 1
            continue
        byly[kto] = k
        k["razem"] = 1
        w.append(k)
    return w


def raport(kom, gotowe, stan, filmy):
    l = ["KOMENTARZE Z INSTAGRAMA — stan %s" % dt.datetime.now().strftime("%d.%m.%Y, %H:%M"), ""]
    czekaja = [k for k in kom if not k["odpowiedziane"]]
    l.append("Filmów: %d · komentarzy: %d · nowych: %d · bez naszej odpowiedzi: %d"
             % (len(filmy), len(kom), sum(k["nowy"] for k in kom), len(czekaja)))
    pilne = [k for k in czekaja if k["uwaga"]]
    if pilne:
        l += ["", "=" * 60, "NAJPIERW TO"]
        l += ["- „%s” (%s, %s)\n  %s" % (_skrot(k["tekst"]), k["film"], _temu(k["kiedy"]), k["uwaga"]) for k in pilne]
    z = _po_jednym([k for k in reversed(czekaja) if k["odp"] and not k["uwaga"]])
    z.sort(key=lambda k: (k["odp"] != O_GRE, not k["odp"].startswith(ZROBIONY[:12])))  # pytania o grę, potem ci, którzy są już w filmie
    sam = [k for k in z if k["samo"]] if os.path.exists(WYSLANE) and not os.path.exists(STOP) else []
    z = [k for k in z if k not in sam]
    l += ["", "=" * 60, "DO ODPOWIEDZI (%d osób, jedna odpowiedź na osobę; najpierw pytania o grę i ci, którzy są już w filmie)" % len(z)]
    for k in z:
        l += ["", "%s „%s”" % ("[NOWY]" if k["nowy"] else "[ ]", _skrot(k["tekst"])),
              "  pod: %s%s · %s%s" % (k["film"], " (w odpowiedziach)" if k["w_watku"] else "", _temu(k["kiedy"]), (" · nick: " + k["znany"] if k["znany"] else "") + (" · komentarzy: %d" % k["razem"] if k["razem"] > 1 else "")),
              "  odpisz: %s" % k["odp"]]
    if not z:
        l.append("nic")
    if sam:
        l += ["", "=" * 60, "ODPISZE SIĘ SAMO, nic nie rób (%d)" % len(sam), ", ".join(k["znany"] for k in sam)]
    kol = sorted((v["od"], n, len(v["prosby"])) for n, v in stan["nicki"].items() if n.lower() not in gotowe)
    l += ["", "=" * 60, "KOGO JESZCZE NIE ZROBILIŚMY (%d, w kolejności próśb)" % len(kol)]
    l += ["%d. %s · od %s%s" % (i + 1, n, _czas(od).astimezone().strftime("%d.%m %H:%M"), " · prosi %d razy" % ile if ile > 1 else "")
          for i, (od, n, ile) in enumerate(kol)]
    r = [k for k in reversed(czekaja) if not k["odp"] and not k["uwaga"]]
    l += ["", "=" * 60, "POZOSTAŁE, bez podpowiedzi (%d)" % len(r)]
    l += ["- „%s” (%s, %s)" % (_skrot(k["tekst"]), k["film"], _temu(k["kiedy"])) for k in r]
    return "\n".join(l) + "\n"


def jedno_czytanie(filmow=30, z_komentarzami=False):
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
    nowych = sum(k["nowy"] for k in kom)
    return (t, nowych, kom) if z_komentarzami else (t, nowych)


# ------------------------------------------------------------------ odpowiadanie

def plan(kom, wyslane):
    """Komentarze, na które można teraz odpisać samemu: najpierw osoby z filmów, potem teksty przejrzane, potem kolejka od
    najnowszych; najwyżej jeden na osobę na dobę."""
    reczne = _czytaj(RECZNE, {})
    gotowe = [dict(k, tekst_reczny=reczne[k["id"]]) for k in kom if k["id"] in reczne and k["id"] not in wyslane and not k["odpowiedziane"]]
    doba = (_teraz() - dt.timedelta(hours=20)).isoformat()
    byly = {w["osoba"] for w in wyslane.values() if w["kiedy"] > doba}
    byly |= {k["osoba"] for k in gotowe}
    z = [k for k in _po_jednym([k for k in reversed(kom) if not k["odpowiedziane"] and k["odp"]])
         if k["samo"] and k["id"] not in wyslane and k["osoba"] not in byly]
    return [k for k in z if k["odp"] not in WERSJE] + gotowe + [k for k in z if k["odp"] in WERSJE]


def _juz_odpisane(klucz, k):
    """Świeże spojrzenie tuż przed wysłaniem: może człowiek odpisał przed chwilą."""
    odp = _ig(klucz, "%s/%s/replies" % (WERSJA, k["rodzic"]), fields="username,timestamp,from", limit=50).get("data", [])
    return any((o.get("username") or (o.get("from") or {}).get("username") or "").lower() == klucz["nazwa"].lower()
               and o.get("timestamp", "") >= k["kiedy"] for o in odp)


def odpisz(klucz, k, wyslane):
    """Wysyła jedną odpowiedź. Zwraca jej treść albo None, gdy już nie trzeba."""
    zapis = {"kiedy": _teraz().isoformat(), "osoba": k["osoba"]}
    try:
        if _juz_odpisane(klucz, k):
            wyslane[k["id"]] = dict(zapis, co="pominięte, już odpisane")
            return None
        ostatnie = [w.get("co") for w in list(wyslane.values())[-2:]]
        tresc = k.get("tekst_reczny") or random.choice([t for t in _wersje(k["odp"]) if t not in ostatnie])
        if k["w_watku"]:  # Instagram przyjmuje odpowiedzi tylko pod głównym komentarzem, więc wskazujemy osobę
            tresc = "@%s %s" % (k["konto"], tresc)
        nr = _wyslij(klucz, "%s/%s/replies" % (WERSJA, k["rodzic"]), message=tresc).get("id")
    except Blad as e:
        if e.kod == 100:  # komentarz usunięty albo ukryty: pomijamy tylko jego
            wyslane[k["id"]] = dict(zapis, co="pominięte, nie ma komentarza")
            return None
        raise
    wyslane[k["id"]] = dict(zapis, co=tresc.split(" ", 1)[1] if k["w_watku"] else tresc, odpowiedz=nr)
    return wyslane[k["id"]]["co"]


def odpowiadaj(co=10, najwyzej=None, czekaj=time.sleep):
    """Pętla: co `co` minut czyta, a między czytaniami odpisuje po jednej osobie. Zwraca powód zakończenia."""
    zamkniete = zamek(DZIALA)
    if not zamkniete:
        return "odpowiadanie już działa w innym oknie"
    def mow(t):
        print("%s %s" % (dt.datetime.now().strftime("%H:%M"), t), flush=True)
    razem, czytane, kom, bledow = 0, 0.0, [], 0
    try:
        while True:
            if os.path.exists(STOP):
                return "zatrzymane plikiem STOP.txt; wysłano %d" % razem
            wyslane = _czytaj(WYSLANE, {})
            if not os.path.exists(WYSLANE):
                _zapisz(WYSLANE, wyslane)
            try:
                if time.time() - czytane >= co * 60:
                    _, nowych, kom = jedno_czytanie(z_komentarzami=True)
                    czytane = time.time()
                    mow("nowych: %d · czeka na odpowiedź od narzędzia: %d" % (nowych, len(plan(kom, wyslane))))
                doba = (_teraz() - dt.timedelta(hours=24)).isoformat()
                kolej = plan(kom, wyslane) if sum(w["kiedy"] > doba and "odpowiedz" in w for w in wyslane.values()) < NA_DOBE else []
                if kolej:
                    tresc = odpisz(wez_klucz(), kolej[0], wyslane)
                    _zapisz(WYSLANE, wyslane)
                    if tresc:
                        razem += 1
                        mow("wysłane (%d): %s → %s" % (razem, kolej[0]["znany"] or "bez nicku", tresc))
                        if najwyzej and razem >= najwyzej:
                            return "wysłano tyle, ile było trzeba: %d" % razem
                    else:
                        continue
                elif najwyzej:
                    return "nie ma więcej komu odpisać; wysłano %d" % razem
                bledow = 0
            except Blad as e:
                bledow += 1
                if e.kod is not None and e.kod not in (1, 2):  # 1 i 2 to chwilowe kłopoty po stronie Meta
                    return "STOP, Instagram odmówił: %s. Wysłano %d" % (e, razem)
                if bledow >= 20:
                    return "STOP, za dużo błędów z rzędu: %s. Wysłano %d" % (e, razem)
                mow("%s, próbuję dalej" % e)
            czekaj(random.uniform(*PRZERWA))
    finally:
        zamkniete.close()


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
    o = sub.add_parser("odpowiadaj", help="czytaj i samo odpisuj osobom z kolejki i z filmów")
    o.add_argument("--probnie", action="store_true", help="tylko pokaż, komu i co by wysłało")
    o.add_argument("--najwyzej", type=int, metavar="N", help="wyślij najwyżej tyle i skończ")
    a = ap.parse_args()
    try:
        if a.polecenie == "klucz":
            print("Wklej klucz z Meta (Ctrl+V albo prawy przycisk myszy) i naciśnij Enter. Nic się nie pokaże, tak ma być.")
            print("Działa. Konto: %s. Klucz zapisany tylko na tym komputerze." % zapisz_klucz(getpass.getpass("Klucz: "), a.konto))
            return 0
        if a.polecenie == "odpowiadaj":
            if a.probnie:
                p = plan(jedno_czytanie(z_komentarzami=True)[2], _czytaj(WYSLANE, {}))
                for k in p:
                    print("%s%s ← „%s” → %s" % ("[w wątku] " if k["w_watku"] else "", k["znany"], _skrot(k["tekst"], 80), k.get("tekst_reczny") or k["odp"]))
                print("Razem: %d. Nic nie wysłano." % len(p))
                return 0
            powod = odpowiadaj(najwyzej=a.najwyzej)
            print(powod, flush=True)
            return 1 if powod.startswith("STOP") else 0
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
