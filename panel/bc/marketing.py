# -*- coding: utf-8 -*-
"""Zakładka Marketing — studio marketingowe (plan z 1.12.2026, D-126, D-213): kolejka klipów na TikToka i Instagram,
montaż, akceptacja człowieka i publikacja przez Postiz.

Przepływ: sesja Claude Code (`/marketing`, subskrypcja) przygotowuje scenariusz i nagrania → `panel/narzedzia/
marketing.py dodaj` zakłada klip w kolejce i montuje go (`tools/marketing/montaz.py`) → tu Karol (albo Paweł z kluczem
zatwierdzania) ogląda klip, poprawia opis, muzykę, hak i napisy, „Zmontuj ponownie”, a „Akceptuję” wysyła plik do
Postiz i planuje post. Publikuje Postiz o zaplanowanej godzinie; agent sam niczego nie publikuje.

Gdzie co leży — wszystko POZA repozytorium (repo jest publiczne, a `panel/dane/` wypycha się samo):
    %LOCALAPPDATA%\\BlockyCrycket\\marketing\\          (zmienna BC_MARKETING nadpisuje)
        kolejka\\<id>.json    klip: stan, scenariusz montażu, opis, platformy, termin, wyniki
        gotowe\\<id>.mp4|jpg  zmontowany klip i miniatura
        nagrania\\  reakcje\\  obsada\\  muzyka\\  scenariusze\\
        koszty.json          wydatki kredytów Higgsfield (limit tygodnia z konfiguracji, domyślnie 100)
Klucz Postiz: konfiguracja lokalna (bc/postiz.py), wpisywany w zakładce tylko przy komputerze z panelem.

Harmonogram postów (od 30.12.2026): każdy post, także ten, którego film dopiero powstaje, jest klipem w kolejce — stany
„pomysl” (do zrobienia) i „produkcja” (robi się: `produkcja` = etap, szacowany koniec, id pracy z `narzedzia/praca.py`,
z której etap i koniec czytają się na żywo). Plan dopisuje `narzedzia/marketing.py plan`, widok układa go po dniach.

Prawa: oglądać może każdy z kodem dostępu; zmieniać, akceptować i wysyłać — decydent (klucz lokalny albo klucz
zatwierdzania), jak statusy decyzji. Etykieta AI (TikTok `video_made_with_ai`, Instagram `made_with_ai`) jest zawsze
włączona, gdy klip ma postać AI (pole `postac`) — tego nie da się wyłączyć (D-126).
"""
import datetime
import json
import os
import re
import shutil
import subprocess
import threading
import time
import urllib.parse

from . import postiz, prace, rdzen
from .rdzen import BladHTTP

PODKATALOGI = ("kolejka", "gotowe", "nagrania", "reakcje", "obsada", "muzyka", "scenariusze")
STANY = {
    "pomysl": "do zrobienia",
    "produkcja": "w produkcji",
    "montaz": "montuje się",
    "do_akceptacji": "czeka na akceptację",
    "do_poprawy": "do poprawy",
    "wysylanie": "wysyłam do Postiz",
    "zaplanowany": "zaplanowany",
    "opublikowany": "opublikowany",
    "odrzucony": "odrzucony",
    "blad": "błąd",
}
PLATFORMY = ("tiktok", "instagram")
ROZSZERZENIA_MUZYKI = (".mp3", ".wav", ".m4a", ".aac", ".ogg")
LIMIT_TYGODNIA_DOMYSLNY = 100
BRAK_PRAWA = ("Klipy zmienia i akceptuje Karol albo Paweł: przy komputerze z panelem albo w przeglądarce z kluczem "
              "zatwierdzania.")
_RX_ID = re.compile(r"^[a-z0-9][a-z0-9-]{5,80}$")
_blokada = threading.RLock()
_montowane = set()
_tlo = {"watek": None, "stop": threading.Event(), "ostatnie_statusy": 0.0, "powiadomione": set()}


# --------------------------------------------------------------------------- katalogi
def katalog():
    env = os.environ.get("BC_MARKETING")
    if env:
        return env
    return os.path.join(os.path.dirname(rdzen.RUNTIME), "marketing")


def przygotuj_katalogi():
    for p in PODKATALOGI:
        rdzen.upewnij_katalog(os.path.join(katalog(), p))
    return katalog()


def w_mediach(wzgl):
    """Ścieżka bezwzględna pliku z katalogu marketingu (bez wychodzenia poza niego) albo None."""
    return rdzen.w_katalogu(katalog(), wzgl) if wzgl else None


def _ustawienia():
    cfg = rdzen.konfiguracja().get("marketing") or {}
    try:
        limit = float(cfg.get("limit_kredytow_tydzien", LIMIT_TYGODNIA_DOMYSLNY))
    except (TypeError, ValueError):
        limit = LIMIT_TYGODNIA_DOMYSLNY
    return {"limit": limit, "telegram": cfg.get("telegram", True) is not False}


# --------------------------------------------------------------------------- klipy
def sprawdz_id(kid):
    kid = str(kid or "").strip().lower()
    if not _RX_ID.match(kid):
        raise BladHTTP(404, "Nie ma takiego klipu")
    return kid


def _plik(kid):
    return os.path.join(katalog(), "kolejka", kid + ".json")


def czytaj(kid):
    k = rdzen.czytaj_json(_plik(sprawdz_id(kid)))
    if not isinstance(k, dict):
        raise BladHTTP(404, "Nie ma takiego klipu")
    return k


def zapisz(k):
    k["zmieniono"] = rdzen.teraz()
    rdzen.zapisz_json(_plik(k["id"]), k)
    return k


def lista():
    kat = os.path.join(katalog(), "kolejka")
    out = []
    try:
        nazwy = [n for n in os.listdir(kat) if n.endswith(".json")]
    except OSError:
        return out
    for n in nazwy:
        k = rdzen.czytaj_json(os.path.join(kat, n))
        if isinstance(k, dict) and k.get("id"):
            out.append(k)
    out.sort(key=lambda k: (k.get("termin") or k.get("utworzono") or ""), reverse=True)
    return out


def _tekst(v, maks):
    return str(v or "").replace("\r", "").strip()[:maks]


def _hashtagi(v):
    if isinstance(v, str):
        v = v.replace(",", " ").split()
    out = []
    for h in v or []:
        h = re.sub(r"[^\w#]", "", str(h), flags=re.UNICODE)
        if not h:
            continue
        h = h if h.startswith("#") else "#" + h
        if h.lower() not in [x.lower() for x in out]:
            out.append(h[:40])
    return out[:12]


def _termin(v):
    """Tekst „2026-12-03 18:00” albo ISO → ISO lokalny ze strefą; pusty → None."""
    v = _tekst(v, 40)
    if not v:
        return None
    for wzor in ("%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M"):
        try:
            return datetime.datetime.strptime(v, wzor).astimezone().isoformat(timespec="seconds")
        except ValueError:
            continue
    try:
        d = datetime.datetime.fromisoformat(v.replace("Z", "+00:00"))
    except ValueError:
        raise BladHTTP(400, "Nie rozumiem terminu „%s” — użyj RRRR-MM-DD GG:MM" % v)
    return (d if d.tzinfo else d.astimezone()).isoformat(timespec="seconds")


def _platformy(v):
    if isinstance(v, str):
        v = [x.strip() for x in v.split(",")]
    if isinstance(v, dict):
        v = [k for k, w in v.items() if w]
    out = [p for p in PLATFORMY if p in (v or [])]
    return out or list(PLATFORMY)


def nowy_klip(dane, kto="Claude Code"):
    """Zakłada klip w kolejce (stan „montaz”, póki nie ma wideo). `dane`: tytul, scenariusz (dict), opis, hashtagi,
    termin, platformy, tiktok_tryb, tiktok_dzwiek, postac, koszt_kredytow, format, pomysl."""
    przygotuj_katalogi()
    kid = rdzen.nowe_id("klip").lower()
    scen = dane.get("scenariusz") if isinstance(dane.get("scenariusz"), dict) else {}
    k = {
        "id": kid,
        "tytul": _tekst(dane.get("tytul"), 120) or "Klip bez tytułu",
        "format": _tekst(dane.get("format"), 40) or (scen.get("uklad") or "reakcja"),
        "pomysl": _tekst(dane.get("pomysl"), 600),
        "stan": "montaz",
        "utworzono": rdzen.teraz(),
        "autor": _tekst(kto, 60),
        "scenariusz": scen,
        "wideo": None,
        "miniatura": None,
        "czas_s": None,
        "opis": _tekst(dane.get("opis"), 2000),
        "opis_tiktok": _tekst(dane.get("opis_tiktok"), 2000),
        "opis_instagram": _tekst(dane.get("opis_instagram"), 2000),
        "hashtagi": _hashtagi(dane.get("hashtagi")),
        "platformy": _platformy(dane.get("platformy")),
        "tiktok_tryb": "szkic" if dane.get("tiktok_tryb") == "szkic" else "auto",
        "tiktok_dzwiek": _tekst(dane.get("tiktok_dzwiek"), 200),
        "instagram_audio": None,
        "termin": _termin(dane.get("termin")),
        "postac": _tekst(dane.get("postac"), 60) or None,
        "ai": bool(dane.get("postac")) or bool(dane.get("ai")),
        "koszt_kredytow": float(dane.get("koszt_kredytow") or 0),
        "uwagi": [],
        "montaz": {"stan": "czeka", "kiedy": rdzen.teraz()},
        "postiz": None,
        "wyniki": {},
    }
    if dane.get("stan") in STANY_BEZ_FILMU:                    # wpis w harmonogramie: film jeszcze nie istnieje
        k["stan"], k["montaz"] = dane["stan"], {"stan": "brak"}
    ustaw_pola_planu(k, dane)
    return zapisz(k)


# --------------------------------------------------------------------------- harmonogram postów
STANY_BEZ_FILMU = ("pomysl", "produkcja")
POLA_PLANU = {"tor": 40, "komentarz": 300, "dzwiek_instagram": 300, "okladka": 120, "rada": 300, "czeka_na": 200}


def ustaw_pola_planu(k, dane):
    """Pola harmonogramu z `dane` (tylko podane; pusty tekst kasuje pole): seria, przypięty komentarz, dźwięk na
    Instagram, klatka okładki, wskazówka, na co czekamy."""
    for pole, maks in POLA_PLANU.items():
        if dane.get(pole) is not None:
            k[pole] = _tekst(dane[pole], maks)
    return k


def ustaw_produkcje(kid, etap=None, koniec=None, praca=None):
    """Film powstaje: etap słowami, szacowany koniec (jak w pracach: „16:40”, „+2h”, ISO) i id pracy z `praca.py`."""
    with _blokada:
        k = czytaj(kid)
        if k.get("stan") not in STANY_BEZ_FILMU:
            raise BladHTTP(409, "Ten klip ma już film (stan „%s”)." % STANY.get(k.get("stan"), k.get("stan")))
        p = dict(k.get("produkcja") or {})
        if etap is not None:
            p["etap"] = _tekst(etap, 140)
        if koniec is not None:
            p["koniec"] = prace.parsuj_koniec(koniec) if _tekst(koniec, 40) else None
        if praca is not None:
            p["praca"] = prace.sprawdz_id(praca) if _tekst(praca, 80) else None
        k["produkcja"] = p
        k["stan"] = "produkcja"
        return zapisz(k)


def podepnij_film(kid, plik, miniatura=None, bez_muzyki=None):
    """Gotowy film (dowolna ścieżka na tym komputerze) kopiuje do `gotowe/` i podpina pod wpis harmonogramu."""
    kid = sprawdz_id(kid)
    k = czytaj(kid)
    if k.get("stan") in ("wysylanie", "zaplanowany", "opublikowany"):
        raise BladHTTP(409, "Klip jest już wysłany albo opublikowany — filmu nie podmieniam.")
    for s in (plik, miniatura, bez_muzyki):
        if s and not os.path.isfile(s):
            raise BladHTTP(400, "Nie ma pliku: %s" % os.path.basename(s))
    gotowe = os.path.join(przygotuj_katalogi(), "gotowe")
    nowe = {}

    def kopiuj(zrodlo, pole, koncowka):
        nazwa = kid + koncowka + os.path.splitext(zrodlo)[1].lower()
        cel = os.path.join(gotowe, nazwa)
        shutil.copyfile(zrodlo, cel + ".nowy")                 # najpierw obok: przerwana kopia nie psuje starego filmu
        os.replace(cel + ".nowy", cel)
        nowe[pole] = "gotowe/" + nazwa

    kopiuj(plik, "wideo", "")
    if bez_muzyki:
        kopiuj(bez_muzyki, "wideo_bez_muzyki", "-bez-muzyki")
    if miniatura:
        kopiuj(miniatura, "miniatura", "")
    else:
        cel = os.path.join(gotowe, kid + ".jpg")
        kod, _, _ = rdzen.uruchom(["ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", plik, "-frames:v", "1", "-vf", "scale=540:-2", cel], timeout=60)
        if kod == 0:
            nowe["miniatura"] = "gotowe/%s.jpg" % kid
    kod, out, _ = rdzen.uruchom(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", plik], timeout=60)
    try:
        nowe["czas_s"] = round(float(out.strip()), 2) if kod == 0 else None
    except ValueError:
        nowe["czas_s"] = None
    with _blokada:
        k = czytaj(kid)
        k.update(nowe)
        k["montaz"] = {"stan": "gotowy", "kiedy": rdzen.teraz()}
        k.pop("produkcja", None)
        k["stan"] = "do_akceptacji"
        return zapisz(k)


def cofnij_opublikowanie(kid, platforma):
    """Pomyłkowe „Wrzucone”: zdejmuje ręczny znacznik publikacji na tej platformie."""
    with _blokada:
        k = czytaj(kid)
        pz = k.get("postiz") if isinstance(k.get("postiz"), dict) else {}
        zostaja = [p for p in pz.get("posty") or [] if not (p.get("platforma") == platforma and p.get("recznie"))]
        if len(zostaja) == len(pz.get("posty") or []):
            raise BladHTTP(409, "Ten post nie ma ręcznego znacznika publikacji.")
        pz["posty"] = zostaja
        k["postiz"] = pz
        if k.get("stan") == "opublikowany":
            k["stan"] = "do_akceptacji"
        return zapisz(k)


def _praca_na_zywo(k):
    """Etap i koniec produkcji: z powiązanej pracy (`praca.py etap …`), a bez niej z pól klipu."""
    p = dict(k.get("produkcja") or {})
    if not p:
        return None
    w = {"etap": p.get("etap"), "koniec": p.get("koniec"), "numer": None, "etapow": None, "stan": None}
    if p.get("praca"):
        try:
            pr = prace.czytaj(p["praca"])
        except BladHTTP:
            pr = None
        if pr:
            w.update(etap=pr.get("etap") or w["etap"], koniec=pr.get("koniec_szacowany") or w["koniec"],
                     numer=pr.get("numer"), etapow=len(pr.get("etapy") or []) or None, stan=pr.get("stan"))
    return w


def plan_postu(k):
    """Wszystko, czego człowiek potrzebuje w harmonogramie bez otwierania karty klipu."""
    bez = w_mediach(k.get("wideo_bez_muzyki"))
    d = {pole: k.get(pole) or "" for pole in POLA_PLANU}
    d.update(reczne=paczka_reczna(k), pomysl=k.get("pomysl") or "",
             okladka_plik=("/api/marketing/klip/%s/miniatura?pobierz=1" % k["id"]) if k.get("miniatura") else None,
             bez_muzyki=("/api/marketing/klip/%s/wideo?wersja=bez-muzyki&pobierz=1" % k["id"]) if bez and os.path.isfile(bez) else None)
    return d


def _ai(k):
    return bool(k.get("postac")) or bool(k.get("ai"))


def _uwaga(k, kto, tekst):
    tekst = _tekst(tekst, 1000)
    if tekst:
        k.setdefault("uwagi", []).append({"kto": _tekst(kto, 60), "kiedy": rdzen.teraz(), "tekst": tekst})


# --------------------------------------------------------------------------- montaż
def _montuj_teraz(kid):
    """Montaż w tym wątku (subprocess tools/marketing/montaz.py). Zwraca zaktualizowany klip."""
    with _blokada:
        k = czytaj(kid)
        scen = dict(k.get("scenariusz") or {})
        sciezka_scen = os.path.join(przygotuj_katalogi(), "scenariusze", kid + ".json")
        rdzen.zapisz_json(sciezka_scen, scen)
        k["montaz"] = {"stan": "w_toku", "kiedy": rdzen.teraz()}
        if k.get("stan") in ("do_akceptacji", "do_poprawy", "blad", "montaz"):
            k["stan"] = "montaz"
        zapisz(k)
    skrypt = os.path.join(rdzen.REPO, "tools", "marketing", "montaz.py")
    env = dict(os.environ, BC_MARKETING=katalog(), PYTHONIOENCODING="utf-8")
    kod, out, err = rdzen.uruchom([rdzen.python_exe(), "-B", skrypt, sciezka_scen, "--wyjscie", "gotowe/%s.mp4" % kid],
                                  timeout=900, env=env)
    with _blokada:
        k = czytaj(kid)
        if kod == 0:
            try:
                w = json.loads(out.strip().splitlines()[-1])
            except (ValueError, IndexError):
                w = {}
            k["wideo"] = "gotowe/%s.mp4" % kid
            k["miniatura"] = "gotowe/%s.jpg" % kid if w.get("miniatura") else None
            k["czas_s"] = w.get("czas")
            k["montaz"] = {"stan": "gotowy", "kiedy": rdzen.teraz()}
            if k.get("stan") == "montaz":
                k["stan"] = "do_akceptacji"
        else:
            komunikat = (err or out or "").strip().replace(katalog(), "<marketing>")[-800:]
            k["montaz"] = {"stan": "blad", "kiedy": rdzen.teraz(), "komunikat": komunikat or "kod %s" % kod}
            if k.get("stan") == "montaz":
                k["stan"] = "do_poprawy" if k.get("wideo") else "blad"
        return zapisz(k)


def montuj_w_tle(kid):
    kid = sprawdz_id(kid)
    with _blokada:
        if kid in _montowane:
            raise BladHTTP(409, "Ten klip już się montuje")
        _montowane.add(kid)

    def praca():
        try:
            _montuj_teraz(kid)
        except Exception as e:                                 # noqa: BLE001 — błąd montażu zapisujemy w klipie
            rdzen.log("marketing: montaż %s nie wyszedł: %r" % (kid, e))
        finally:
            with _blokada:
                _montowane.discard(kid)

    threading.Thread(target=praca, name="marketing-montaz-" + kid, daemon=True).start()


# --------------------------------------------------------------------------- koszty Higgsfield
def _plik_kosztow():
    return os.path.join(katalog(), "koszty.json")


def poczatek_tygodnia(teraz=None):
    t = (teraz or datetime.datetime.now()).astimezone()
    return (t - datetime.timedelta(days=t.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)


def budzet():
    wpisy = rdzen.czytaj_json(_plik_kosztow(), []) or []
    start = poczatek_tygodnia()
    w_tygodniu = []
    for w in wpisy:
        try:
            if datetime.datetime.fromisoformat(w.get("kiedy")) >= start:
                w_tygodniu.append(w)
        except (TypeError, ValueError):
            continue
    wydane = round(sum(float(w.get("kredyty") or 0) for w in w_tygodniu), 2)
    limit = _ustawienia()["limit"]
    return {"od": start.isoformat(timespec="seconds"), "wydane": wydane, "limit": limit,
            "zostalo": round(max(0.0, limit - wydane), 2), "wpisy": w_tygodniu[-30:]}


def dodaj_koszt(kredyty, co, klip=None, kto="Claude Code"):
    with _blokada:
        wpisy = rdzen.czytaj_json(_plik_kosztow(), []) or []
        wpisy.append({"kiedy": rdzen.teraz(), "kredyty": round(float(kredyty), 2), "co": _tekst(co, 200),
                      "klip": klip, "kto": _tekst(kto, 60)})
        rdzen.zapisz_json(_plik_kosztow(), wpisy[-2000:])
    return budzet()


# --------------------------------------------------------------------------- Postiz: wysyłka i statusy
def _utc(iso):
    d = datetime.datetime.fromisoformat(iso)
    d = d if d.tzinfo else d.astimezone()
    return d.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def tresc_posta(k):
    opis = _tekst(k.get("opis"), 2000)
    tagi = [h for h in k.get("hashtagi") or [] if h.lower() not in opis.lower()]
    return (opis + ("\n\n" + " ".join(tagi) if tagi else "")).strip()


def _wyslij(kid, kto):
    """Wgrywa klip do Postiz i planuje posty. Działa w osobnym wątku; wynik zapisuje w klipie."""
    try:
        k = czytaj(kid)
        plik = w_mediach(k.get("wideo"))
        if not plik or not os.path.isfile(plik):
            raise postiz.BladPostiz(0, "Brak zmontowanego pliku")
        konta = postiz.konta()
        posty = []
        for p in k.get("platformy") or []:
            konto = postiz.konto_dla(p, konta)
            if not konto:
                raise postiz.BladPostiz(0, "W Postiz nie ma podłączonego konta: %s" % p)
            if p == "tiktok":
                ust = postiz.ustawienia_tiktok(_ai(k), k.get("tiktok_tryb"), tytul=k.get("tytul_tiktok"))
            else:
                ust = postiz.ustawienia_instagram(konto.get("typ"), _ai(k), k.get("instagram_audio"))
            posty.append({"platforma": p, "konto": konto["id"], "ustawienia": ust})
        if not posty:
            raise postiz.BladPostiz(0, "Nie wybrano platformy")
        st = os.stat(plik)
        stary = (k.get("postiz") or {}).get("media")
        if stary and stary.get("rozmiar") == st.st_size and stary.get("mtime") == int(st.st_mtime):
            media = stary
        else:
            media = dict(postiz.wgraj(plik), rozmiar=st.st_size, mtime=int(st.st_mtime))
        minimum = datetime.datetime.now().astimezone() + datetime.timedelta(minutes=3)
        termin = k.get("termin")
        if not termin or datetime.datetime.fromisoformat(termin) < minimum:
            termin = (minimum + datetime.timedelta(minutes=2)).isoformat(timespec="seconds")
        wynik = postiz.utworz_post(tresc_posta(k), media, [{"konto": p["konto"], "ustawienia": p["ustawienia"]} for p in posty],
                                   _utc(termin))
        po_koncie = {str(w.get("integration")): w.get("postId") for w in wynik if isinstance(w, dict)}
        with _blokada:
            k = czytaj(kid)
            k["postiz"] = {"media": media, "wyslano": rdzen.teraz(), "kto": kto, "termin": termin,
                           "posty": [{"platforma": p["platforma"], "konto": p["konto"], "postId": po_koncie.get(p["konto"]),
                                      "stan": "QUEUE", "link": None, "blad": None} for p in posty]}
            k["termin"] = termin
            k["stan"] = "zaplanowany"
            k["tiktok_szkic_do_zrobienia"] = "tiktok" in k.get("platformy", []) and k.get("tiktok_tryb") == "szkic"
            zapisz(k)
        rdzen.log("marketing: klip %s zaplanowany w Postiz na %s (%s)" % (kid, termin, ", ".join(p["platforma"] for p in posty)))
    except Exception as e:                                     # noqa: BLE001 — błąd trafia do klipu i do interfejsu
        komunikat = getattr(e, "komunikat", None) or str(e)
        rdzen.log("marketing: wysyłka %s nie wyszła: %s" % (kid, komunikat))
        with _blokada:
            try:
                k = czytaj(kid)
                k["stan"] = "do_akceptacji"
                k["wysylka_blad"] = komunikat[:600]
                zapisz(k)
            except BladHTTP:
                pass


def odswiez_statusy():
    """Stany postów z Postiz (QUEUE / PUBLISHED / ERROR, link) i statystyki opublikowanych. Zwraca liczbę zmienionych."""
    if not postiz.skonfigurowany():
        return 0
    klipy = [k for k in lista() if k.get("stan") in ("zaplanowany", "opublikowany") and (k.get("postiz") or {}).get("posty")]
    if not klipy:
        return 0
    teraz = datetime.datetime.now(datetime.timezone.utc)
    najstarszy = min(datetime.datetime.fromisoformat(k["postiz"]["wyslano"]) for k in klipy)
    posty = {str(p.get("id")): p for p in postiz.lista_postow(
        (najstarszy - datetime.timedelta(days=2)).astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z"),
        (teraz + datetime.timedelta(days=60)).strftime("%Y-%m-%dT%H:%M:%S.000Z"))}
    zmienione = 0
    for k in klipy:
        with _blokada:
            k = czytaj(k["id"])
            stare = json.dumps(k.get("postiz"), sort_keys=True) + json.dumps(k.get("wyniki"), sort_keys=True)
            for p in k["postiz"]["posty"]:
                zp = posty.get(str(p.get("postId")))
                if zp:
                    p["stan"] = zp.get("state") or p.get("stan")
                    p["link"] = zp.get("releaseURL") or p.get("link")
                    p["blad"] = zp.get("error") or None
                if p.get("stan") == "PUBLISHED" and p.get("postId") and not p.get("recznie"):
                    ostatnio = (k.get("wyniki") or {}).get(p["platforma"], {}).get("_kiedy")
                    if not ostatnio or time.time() - datetime.datetime.fromisoformat(ostatnio).timestamp() > 6 * 3600:
                        try:
                            m = postiz.statystyki_posta(p["postId"], 30)
                            m["_kiedy"] = rdzen.teraz()
                            k.setdefault("wyniki", {})[p["platforma"]] = m
                        except postiz.BladPostiz as e:
                            rdzen.log("marketing: statystyki %s: %s" % (p["postId"], e.komunikat))
            stany = [p.get("stan") for p in k["postiz"]["posty"]]
            if stany and all(s == "PUBLISHED" for s in stany):
                k["stan"] = "opublikowany"
            elif any(s == "ERROR" for s in stany):
                k["stan"] = "blad"
            if json.dumps(k.get("postiz"), sort_keys=True) + json.dumps(k.get("wyniki"), sort_keys=True) != stare:
                zapisz(k)
                zmienione += 1
    return zmienione


def wycofaj(kid, kto):
    with _blokada:
        k = czytaj(kid)
        for p in (k.get("postiz") or {}).get("posty") or []:
            if p.get("postId") and p.get("stan") != "PUBLISHED":
                postiz.usun_post(p["postId"])
        k["postiz"] = dict(k.get("postiz") or {}, posty=[], wycofano=rdzen.teraz())
        k["stan"] = "do_akceptacji"
        _uwaga(k, kto, "Wycofane z harmonogramu Postiz.")
        return zapisz(k)


# --------------------------------------------------------------------------- ręczne wgrywanie (bez Postiz)
WYNIKI_POLA = {"wyswietlenia": "Views", "polubienia": "Likes", "komentarze": "Comments", "udostepnienia": "Shares",
               "zapisy": "Saves", "obserwujacy": "Follows"}


def opis_platformy(k, platforma):
    """Opis posta dla platformy: własny (`opis_tiktok` / `opis_instagram`), a gdy go nie ma — wspólny z hashtagami."""
    wlasny = _tekst(k.get("opis_" + platforma), 2000)
    if not wlasny:
        return tresc_posta(k)
    tagi = [h for h in k.get("hashtagi") or [] if h.lower() not in wlasny.lower()]
    return (wlasny + ("\n\n" + " ".join(tagi) if tagi else "")).strip()


def kroki_reczne(k, platforma):
    """Lista kroków do ręcznego wgrania klipu w aplikacji (TikTok albo Instagram) — w kolejności klikania."""
    scen = k.get("scenariusz") or {}
    hak_do = float(((scen.get("hak") or {}).get("do")) or 2.0)
    okladka = "ok. %.0f s (widać napis z haka)" % max(1.0, hak_do / 2) if (scen.get("hak") or {}).get("tekst") else "pierwsza mocna klatka"
    termin = k.get("termin")
    kiedy = ("Opublikuj o %s." % termin[11:16] + " (%s)" % termin[:10]) if termin else "Opublikuj w porze z planu (18:00 albo 23:00 czasu polskiego)."
    ai = _ai(k)
    if _tekst(k.get("okladka"), 120):
        okladka = _tekst(k.get("okladka"), 120)
    if platforma == "tiktok":
        kroki = ["Pobierz plik na telefon (przycisk „Pobierz plik”) i w TikToku wybierz + → Prześlij → ten plik.",
                 "Nie przycinaj i nie dodawaj filtrów — klip jest gotowy (1080 × 1920)."]
        if k.get("tiktok_tryb") == "szkic" and _tekst(k.get("tiktok_dzwiek"), 200):
            kroki.append("Dźwięk: dodaj „%s” i ustaw go ciszej niż dźwięk oryginalny." % _tekst(k.get("tiktok_dzwiek"), 200))
        else:
            kroki.append("Dźwięk: nie dodawaj — muzyka i głos są w pliku.")
        kroki += ["Wklej opis (przycisk „Kopiuj opis”).",
                  "Okładka: wybierz klatkę %s." % okladka]
        if ai:
            kroki.append("Więcej opcji → włącz „Treści wygenerowane przez AI” (AI-generated content). Obowiązkowe przy tym klipie.")
        kroki += ["Więcej opcji → „Ujawnij treść posta” → „Twoja marka” (promujemy własną grę).",
                  "Zostaw włączone komentarze, Duet i Stitch; widoczność: Wszyscy.",
                  kiedy]
        if _tekst(k.get("komentarz"), 300):
            kroki.append("Po publikacji dodaj komentarz (przycisk „Kopiuj komentarz”) i przypnij go.")
        kroki.append("Po publikacji skopiuj link do filmu i wklej go tutaj w polu „Link”.")
        return kroki
    kroki = ["Pobierz plik na telefon i w Instagramie wybierz + → Reel → ten plik.",
             "Nie przycinaj i nie dodawaj filtrów — klip jest gotowy (1080 × 1920)."]
    audio = k.get("instagram_audio") or {}
    if _tekst(k.get("dzwiek_instagram"), 300):
        kroki.append("Dźwięk: " + _tekst(k.get("dzwiek_instagram"), 300))
    elif audio.get("tytul"):
        kroki.append("Audio: dodaj „%s”%s i ustaw je ciszej niż dźwięk filmu." % (
            audio["tytul"], (" — " + audio["wykonawca"]) if audio.get("wykonawca") else ""))
    else:
        kroki.append("Audio: nie dodawaj — muzyka i głos są w pliku.")
    kroki += ["Wklej opis (przycisk „Kopiuj opis”).",
              "Okładka: wybierz klatkę %s; zaznacz też kadr okładki dla siatki profilu." % okladka]
    if ai:
        kroki.append("Ustawienia zaawansowane (albo „Więcej opcji”) → włącz etykietę AI („Dodaj etykietę AI”). Obowiązkowe przy tym klipie.")
    kroki += ["Zostaw włączone „Udostępnij też w aktualnościach”.",
              kiedy]
    if _tekst(k.get("komentarz"), 300):
        kroki.append("Po publikacji dodaj komentarz (przycisk „Kopiuj komentarz”) i przypnij go.")
    kroki += [
              "Po publikacji skopiuj link do rolki i wklej go tutaj w polu „Link”."]
    return kroki


def paczka_reczna(k):
    """Wszystko do ręcznego wgrania: opis i kroki dla każdej platformy klipu oraz adres pobrania pliku."""
    wid = w_mediach(k.get("wideo"))
    return {"pobierz": ("/api/marketing/klip/%s/wideo?pobierz=1" % k["id"]) if wid and os.path.isfile(wid) else None,
            "platformy": {p: {"opis": opis_platformy(k, p), "kroki": kroki_reczne(k, p)} for p in k.get("platformy") or []}}


def _wszystkie_wrzucone(k):
    posty = (k.get("postiz") or {}).get("posty") or []
    return all(any(p.get("platforma") == pl and p.get("stan") == "PUBLISHED" for p in posty) for pl in k.get("platformy") or [])


def oznacz_opublikowany_recznie(kid, platforma, link, kto, kiedy=None):
    """Człowiek wgrał klip sam: zapisuje link i — gdy wszystkie platformy klipu są wgrane — stan „opublikowany”.
    `kiedy` = prawdziwa data publikacji („RRRR-MM-DD GG:MM”), gdy znacznik powstaje później."""
    if platforma not in PLATFORMY:
        raise BladHTTP(400, "Nieznana platforma")
    link = _tekst(link, 400)
    if link and not re.match(r"^https://([\w-]+\.)*(tiktok\.com|instagram\.com)/", link):
        raise BladHTTP(400, "To nie wygląda na link do TikToka albo Instagrama.")
    with _blokada:
        k = czytaj(kid)
        if k.get("stan") in ("wysylanie", "zaplanowany"):
            raise BladHTTP(409, "Klip jest w harmonogramie Postiz — najpierw „Wycofaj”.")
        if platforma not in (k.get("platformy") or []):
            raise BladHTTP(400, "Ten klip nie jest przeznaczony na tę platformę.")
        pz = k.get("postiz") if isinstance(k.get("postiz"), dict) else {}
        posty = [p for p in pz.get("posty") or [] if p.get("platforma") != platforma]
        posty.append({"platforma": platforma, "konto": None, "postId": None, "stan": "PUBLISHED", "link": link or None,
                      "blad": None, "recznie": True, "kiedy": _termin(kiedy) or rdzen.teraz(), "kto": _tekst(kto, 60)})
        pz.update(posty=posty, wyslano=pz.get("wyslano") or rdzen.teraz(), kto=pz.get("kto") or _tekst(kto, 60))
        k["postiz"] = pz
        k.pop("wysylka_blad", None)
        if _wszystkie_wrzucone(k):
            k["stan"] = "opublikowany"
        return zapisz(k)


def zapisz_wyniki_recznie(kid, platforma, liczby, kto):
    """Liczby przepisane z aplikacji (bez Postiz): wyświetlenia, polubienia, komentarze, udostępnienia, zapisy, obserwujący."""
    if platforma not in PLATFORMY:
        raise BladHTTP(400, "Nieznana platforma")
    wynik = {}
    for pole, nazwa in WYNIKI_POLA.items():
        v = (liczby or {}).get(pole)
        if v in (None, ""):
            continue
        try:
            v = float(str(v).replace(" ", "").replace(",", "."))
        except ValueError:
            raise BladHTTP(400, "Pole „%s” ma być liczbą." % pole)
        if v < 0:
            raise BladHTTP(400, "Liczby nie mogą być ujemne.")
        wynik[nazwa] = v
    if not wynik:
        raise BladHTTP(400, "Wpisz co najmniej liczbę wyświetleń.")
    with _blokada:
        k = czytaj(kid)
        wynik.update(_kiedy=rdzen.teraz(), _recznie=True, _kto=_tekst(kto, 60))
        k.setdefault("wyniki", {})[platforma] = wynik
        return zapisz(k)


# --------------------------------------------------------------------------- podsumowanie (kafel na jednym ekranie)
_konta_pamiec = {"kiedy": None, "dane": None}                  # ostatnio widziane konta Postiz: {"tiktok": bool, "instagram": bool}


def _zapamietaj_konta(lista_kont):
    _konta_pamiec.update(kiedy=rdzen.teraz(), dane={p: bool(postiz.konto_dla(p, lista_kont)) for p in PLATFORMY})


def podsumowanie():
    """Zwięzły stan marketingu dla kafla: ile klipów czeka, najnowszy klip, budżet kredytów w tygodniu, Postiz.
    Bez zapytań do sieci — stan kont pochodzi z ostatniego sprawdzenia (pętla w tle co 10 min albo okno „Konta”)."""
    klipy = lista()
    liczby = {}
    for k in klipy:
        liczby[k.get("stan")] = liczby.get(k.get("stan"), 0) + 1
    najnowszy = max(klipy, key=lambda k: k.get("utworzono") or "", default=None)
    b = budzet()
    wyswietlenia = 0
    for k in klipy:
        for m in (k.get("wyniki") or {}).values():
            for nazwa, v in m.items():
                if isinstance(v, (int, float)) and re.search(r"views|impressions|plays", nazwa, re.I):
                    wyswietlenia += int(v)
    return {
        "czeka": liczby.get("do_akceptacji", 0),
        "do_poprawy": liczby.get("do_poprawy", 0),
        "zaplanowane": liczby.get("zaplanowany", 0) + liczby.get("wysylanie", 0),
        "opublikowane": liczby.get("opublikowany", 0),
        "bledy": liczby.get("blad", 0),
        "wyswietlenia": wyswietlenia,
        "najnowszy": ({kk: skrot(najnowszy).get(kk) for kk in ("id", "tytul", "stan", "stan_opis", "utworzono", "termin",
                                                                 "miniatura", "czas_s", "ai")} if najnowszy else None),
        "budzet": {"wydane": b["wydane"], "limit": b["limit"], "zostalo": b["zostalo"], "od": b["od"]},
        "postiz": {"skonfigurowany": postiz.skonfigurowany(), "konta": _konta_pamiec["dane"],
                   "sprawdzono": _konta_pamiec["kiedy"]},
    }


# --------------------------------------------------------------------------- tło: statusy i powiadomienia
def _petla():
    while not _tlo["stop"].wait(60):
        try:
            czeka = [k for k in lista() if k.get("stan") == "do_akceptacji"]
            nowe = [k for k in czeka if k["id"] not in _tlo["powiadomione"]]
            if nowe and _ustawienia()["telegram"]:
                try:
                    from . import telegram
                    telegram.wyslij_do_zespolu("Marketing: %d %s czeka na akceptację w panelu (zakładka Marketing): %s" % (
                        len(czeka), "klip" if len(czeka) == 1 else "klipy" if len(czeka) < 5 else "klipów",
                        "; ".join(k.get("tytul", "") for k in nowe[:5])))
                except Exception as e:                         # noqa: BLE001 — powiadomienie nie blokuje kolejki
                    rdzen.log("marketing: Telegram: %r" % e)
            _tlo["powiadomione"].update(k["id"] for k in czeka)
            if time.time() - _tlo["ostatnie_statusy"] > 600:
                _tlo["ostatnie_statusy"] = time.time()
                if postiz.skonfigurowany():
                    try:
                        _zapamietaj_konta(postiz.konta())
                    except postiz.BladPostiz as e:
                        rdzen.log("marketing: konta Postiz: %s" % e.komunikat)
                odswiez_statusy()
        except Exception as e:                                 # noqa: BLE001
            rdzen.log("marketing: pętla w tle: %r" % e)


def _napraw_przerwane():
    """Po restarcie panelu: wysyłka albo montaż przerwane w połowie (stan „wysylanie” / montaż „w_toku” sprzed
    ponad 20 min) wracają do kolejki z opisem, zamiast wisieć."""
    granica = time.time() - 20 * 60
    for k in lista():
        try:
            zmieniony = False
            if k.get("stan") == "wysylanie" and datetime.datetime.fromisoformat(k.get("zmieniono") or k["utworzono"]).timestamp() < granica:
                k["stan"], k["wysylka_blad"] = "do_akceptacji", "Wysyłka przerwana (restart panelu) — sprawdź w Postiz i zaakceptuj ponownie."
                zmieniony = True
            m = k.get("montaz") or {}
            if m.get("stan") == "w_toku" and datetime.datetime.fromisoformat(m.get("kiedy")).timestamp() < granica:
                k["montaz"] = {"stan": "blad", "kiedy": rdzen.teraz(), "komunikat": "Montaż przerwany — zmontuj ponownie."}
                if k.get("stan") == "montaz":
                    k["stan"] = "do_poprawy" if k.get("wideo") else "blad"
                zmieniony = True
            if zmieniony:
                zapisz(k)
        except (TypeError, ValueError, KeyError) as e:
            rdzen.log("marketing: naprawa klipu %s: %r" % (k.get("id"), e))


def uruchom_w_tle():
    if _tlo["watek"] and _tlo["watek"].is_alive():
        return
    _napraw_przerwane()
    _tlo["stop"].clear()
    _tlo["powiadomione"] = {k["id"] for k in lista() if k.get("stan") == "do_akceptacji"}   # bez starych przy starcie
    _tlo["watek"] = threading.Thread(target=_petla, name="marketing-tlo", daemon=True)
    _tlo["watek"].start()


def zatrzymaj_w_tle():
    _tlo["stop"].set()


# --------------------------------------------------------------------------- API
def _decydent(z):
    if not (getattr(z, "lokalny", False) or getattr(z, "game_director", False)):
        raise BladHTTP(403, BRAK_PRAWA, kod="brak_klucza_zatwierdzania")


def _wersja(sciezka):
    try:
        return int(os.path.getmtime(sciezka))
    except OSError:
        return None


def _w_planie(k, teraz=None):
    """Czy klip widać w harmonogramie: robi się, czeka na zrobienie albo na datę, ma termin z ostatnich 4 dni lub później, albo
    był opublikowany w ostatnich 4 dniach. Starsze zostają tylko w kolejce."""
    if k.get("stan") == "odrzucony":
        return False
    if k.get("stan") in STANY_BEZ_FILMU or (k.get("tor") and not k.get("termin") and k.get("stan") != "opublikowany"):
        return True                                            # gotowy na zapas: wpis z serią, jeszcze bez daty
    granica = (teraz or datetime.datetime.now().astimezone()) - datetime.timedelta(days=4)
    daty = [k.get("termin")] + [p.get("kiedy") for p in (k.get("postiz") or {}).get("posty") or []]
    for d in daty:
        try:
            if d and datetime.datetime.fromisoformat(d) >= granica:
                return True
        except (TypeError, ValueError):
            continue
    return False


def skrot(k):
    wid = w_mediach(k.get("wideo"))
    mini = w_mediach(k.get("miniatura"))
    v_wid, v_mini = _wersja(wid) if wid else None, _wersja(mini) if mini else None
    wyniki = {}
    for p, m in (k.get("wyniki") or {}).items():
        wyniki[p] = {kk: vv for kk, vv in m.items() if not kk.startswith("_")}
    return {
        "id": k["id"], "tytul": k.get("tytul"), "format": k.get("format"), "stan": k.get("stan"),
        "stan_opis": STANY.get(k.get("stan"), k.get("stan")), "utworzono": k.get("utworzono"), "termin": k.get("termin"),
        "platformy": k.get("platformy") or [], "tiktok_tryb": k.get("tiktok_tryb"), "postac": k.get("postac"),
        "ai": _ai(k), "czas_s": k.get("czas_s"),
        "wideo": ("/api/marketing/klip/%s/wideo?v=%s" % (k["id"], v_wid)) if v_wid else None,
        "miniatura": ("/api/marketing/klip/%s/miniatura?v=%s" % (k["id"], v_mini)) if v_mini else None,
        "montaz": k.get("montaz"), "uwagi": len(k.get("uwagi") or []), "wyniki": wyniki,
        "tiktok_szkic_do_zrobienia": bool(k.get("tiktok_szkic_do_zrobienia")),
        "wysylka_blad": k.get("wysylka_blad"),
        "linki": [p.get("link") for p in (k.get("postiz") or {}).get("posty") or [] if p.get("link")],
        "posty": [{kk: p.get(kk) for kk in ("platforma", "stan", "link", "blad", "recznie", "kiedy")}
                  for p in (k.get("postiz") or {}).get("posty") or []],
        "produkcja": _praca_na_zywo(k) if k.get("stan") == "produkcja" else None,
        "w_planie": _w_planie(k), "czeka": bool(k.get("czeka_na")),
    }


def _pelny(k):
    d = dict(skrot(k))
    d.update({kk: k.get(kk) for kk in ("pomysl", "opis", "hashtagi", "tiktok_dzwiek", "instagram_audio", "koszt_kredytow",
                                       "uwagi", "autor")})
    scen = k.get("scenariusz") or {}
    d["scenariusz"] = {kk: scen.get(kk) for kk in ("uklad", "hak", "napisy", "muzyka", "koncowka", "znak_ai")}
    d["tresc_posta"] = tresc_posta(k)
    d["opis_tiktok"], d["opis_instagram"] = k.get("opis_tiktok") or "", k.get("opis_instagram") or ""
    d["reczne"] = paczka_reczna(k)
    d["wyniki_reczne"] = {p: {pole: m.get(nazwa) for pole, nazwa in WYNIKI_POLA.items() if m.get(nazwa) is not None}
                          for p, m in (k.get("wyniki") or {}).items()}
    d.update({pole: k.get(pole) or "" for pole in POLA_PLANU})
    return d


def _get_lista(z):
    klipy = lista()
    licz = {}
    for k in klipy:
        licz[k.get("stan")] = licz.get(k.get("stan"), 0) + 1
    return {"klipy": [skrot(k) for k in klipy], "plan": {k["id"]: plan_postu(k) for k in klipy if _w_planie(k)}, "liczby": licz, "stany": STANY, "budzet": budzet(),
            "postiz": {"skonfigurowany": postiz.skonfigurowany()}, "katalog": katalog() if z.lokalny else None,
            "mozna_zmieniac": bool(z.lokalny or z.game_director), "lokalny": bool(z.lokalny)}


def _get_klip(z):
    return _pelny(czytaj(z.params["id"]))


def _plik_klipu(z, pole):
    from .http import Odp
    k = czytaj(z.params["id"])
    if pole == "wideo" and z.q("wersja") == "bez-muzyki":
        pole = "wideo_bez_muzyki"
    sciezka = w_mediach(k.get(pole))
    if not sciezka or not os.path.isfile(sciezka):
        raise BladHTTP(404, "Ten klip nie ma jeszcze pliku")
    odp = Odp.plik(sciezka, pamiec_s=3600 if z.q("v") else 0)
    if z.q("pobierz"):                                         # zapis na telefon / komputer pod czytelną nazwą
        nazwa = re.sub(r"[^A-Za-z0-9]+", "_", (k.get("tytul") or "klip").encode("ascii", "ignore").decode()).strip("_")[:60] or "klip"
        odp.naglowki["Content-Disposition"] = 'attachment; filename="%s%s"' % (nazwa, os.path.splitext(sciezka)[1])
    return odp


def _post_edycja(z):
    _decydent(z)
    d = z.json or {}
    with _blokada:
        k = czytaj(z.params["id"])
        if k.get("stan") in ("wysylanie", "zaplanowany", "opublikowany"):
            raise BladHTTP(409, "Klip jest już w Postiz — najpierw „Wycofaj”, potem zmieniaj.")
        if "tytul" in d:
            k["tytul"] = _tekst(d["tytul"], 120) or k.get("tytul")
        if "opis" in d:
            k["opis"] = _tekst(d["opis"], 2000)
        if "hashtagi" in d:
            k["hashtagi"] = _hashtagi(d["hashtagi"])
        for pole in ("opis_tiktok", "opis_instagram"):
            if pole in d:
                k[pole] = _tekst(d[pole], 2000)
        ustaw_pola_planu(k, d)
        if "termin" in d:
            k["termin"] = _termin(d["termin"])
        if "platformy" in d:
            k["platformy"] = _platformy(d["platformy"])
            if _wszystkie_wrzucone(k):                         # „tu nie wrzucamy” na ostatniej brakującej platformie
                k["stan"] = "opublikowany"
        if "tiktok_tryb" in d:
            k["tiktok_tryb"] = "szkic" if d["tiktok_tryb"] == "szkic" else "auto"
        if "tiktok_dzwiek" in d:
            k["tiktok_dzwiek"] = _tekst(d["tiktok_dzwiek"], 200)
        if "instagram_audio" in d:
            a = d["instagram_audio"]
            k["instagram_audio"] = ({"id": _tekst(a.get("id"), 80), "tytul": _tekst(a.get("tytul"), 200),
                                     "wykonawca": _tekst(a.get("wykonawca"), 200)} if isinstance(a, dict) and a.get("id") else None)
        if "ai" in d and not k.get("postac"):
            k["ai"] = bool(d["ai"])
        scen = k.setdefault("scenariusz", {})
        if "hak" in d:
            h = d["hak"] or {}
            scen["hak"] = {"tekst": _tekst(h.get("tekst"), 200), "do": float(h.get("do") or 2.5)} if _tekst(h.get("tekst"), 200) else None
        if "napisy" in d:
            stare_napisy = [x for x in scen.get("napisy") or [] if isinstance(x, dict)]
            napisy = []
            for i, n in enumerate(d["napisy"] or []):
                if isinstance(n, dict) and _tekst(n.get("tekst"), 120):
                    nowy = {"od": float(n.get("od") or 0), "do": float(n.get("do") or 0), "tekst": _tekst(n.get("tekst"), 120)}
                    # formularz zna tylko czas i tekst — kolor, położenie i rozmiar zostają z dotychczasowego napisu
                    wzor = stare_napisy[i] if i < len(stare_napisy) else {}
                    for pole in ("kolor", "y", "rozmiar", "szerokosc"):
                        if n.get(pole) is not None:
                            nowy[pole] = n[pole]
                        elif wzor.get(pole) is not None:
                            nowy[pole] = wzor[pole]
                    napisy.append(nowy)
            scen["napisy"] = napisy
        if "muzyka" in d:
            m = d["muzyka"]
            if isinstance(m, dict) and m.get("plik"):
                plik = "muzyka/" + os.path.basename(str(m["plik"]))
                if not w_mediach(plik) or not os.path.isfile(w_mediach(plik)):
                    raise BladHTTP(400, "Nie ma takiego utworu w bibliotece")
                poprzednia = scen.get("muzyka") if isinstance(scen.get("muzyka"), dict) else {}

                def _pole(nazwa, domyslnie):                   # z formularza, potem z dotychczasowej muzyki, potem domyślne
                    v = m.get(nazwa) if m.get(nazwa) is not None else poprzednia.get(nazwa)
                    return max(0.0, float(v if v is not None else domyslnie))

                scen["muzyka"] = {"plik": plik, "start": max(0.0, float(m.get("start") or 0)),
                                  "glosnosc": min(1.5, max(0.0, float(m.get("glosnosc") if m.get("glosnosc") is not None else 0.3))),
                                  "sciszanie": m.get("sciszanie", True) is not False,
                                  "wejscie": _pole("wejscie", 0.4), "wyjscie": _pole("wyjscie", 1.0)}
            else:
                scen.pop("muzyka", None)
        if d.get("uwaga"):
            _uwaga(k, z.kto, d["uwaga"])
        k.pop("wysylka_blad", None)
        zapisz(k)
    return _pelny(k)


def _post_przemontuj(z):
    _decydent(z)
    k = czytaj(z.params["id"])
    if k.get("stan") in ("wysylanie", "zaplanowany", "opublikowany"):
        raise BladHTTP(409, "Klip jest już w Postiz — najpierw „Wycofaj”.")
    montuj_w_tle(k["id"])
    return 202, {"ok": True}


def _post_akceptuj(z):
    _decydent(z)
    if not postiz.skonfigurowany():
        raise BladHTTP(400, "Brak klucza Postiz — wklej go w zakładce Marketing (przy komputerze z panelem).")
    with _blokada:
        k = czytaj(z.params["id"])
        if k.get("stan") not in ("do_akceptacji", "do_poprawy"):
            raise BladHTTP(409, "Ten klip jest w stanie „%s” — akceptuje się klipy czekające na akceptację." %
                           STANY.get(k.get("stan"), k.get("stan")))
        if (k.get("montaz") or {}).get("stan") != "gotowy" or not k.get("wideo"):
            raise BladHTTP(409, "Klip nie ma gotowego montażu.")
        if "tiktok" in (k.get("platformy") or []) and k.get("tiktok_tryb") == "szkic" and not _tekst(k.get("tiktok_dzwiek"), 200):
            raise BladHTTP(400, "Tryb szkicu TikToka: wpisz, jaki popularny dźwięk dodać w aplikacji.")
        k["stan"] = "wysylanie"
        k.pop("wysylka_blad", None)
        k["zaakceptowal"] = {"kto": _tekst(z.kto, 60), "kiedy": rdzen.teraz()}
        zapisz(k)
    threading.Thread(target=_wyslij, args=(k["id"], z.kto), name="marketing-wysylka", daemon=True).start()
    return 202, {"ok": True}


def _zmien_stan(z, stan, wymagana_uwaga=False):
    _decydent(z)
    d = z.json or {}
    with _blokada:
        k = czytaj(z.params["id"])
        if k.get("stan") in ("wysylanie", "zaplanowany", "opublikowany"):
            raise BladHTTP(409, "Klip jest już w Postiz — najpierw „Wycofaj”.")
        if wymagana_uwaga and not _tekst(d.get("uwaga"), 1000):
            raise BladHTTP(400, "Napisz, co poprawić.")
        _uwaga(k, z.kto, d.get("uwaga"))
        k["stan"] = stan
        return _pelny(zapisz(k))


def _post_do_poprawy(z):
    return _zmien_stan(z, "do_poprawy", wymagana_uwaga=True)


def _post_odrzuc(z):
    return _zmien_stan(z, "odrzucony")


def _post_przywroc(z):
    _decydent(z)
    with _blokada:
        k = czytaj(z.params["id"])
        if k.get("stan") != "odrzucony":
            raise BladHTTP(409, "Przywrócić można tylko odrzucony klip.")
        k["stan"] = "do_akceptacji" if k.get("wideo") else "pomysl" if (k.get("montaz") or {}).get("stan") == "brak" else "blad"
        return _pelny(zapisz(k))


def _post_wycofaj(z):
    _decydent(z)
    try:
        return _pelny(wycofaj(z.params["id"], z.kto))
    except postiz.BladPostiz as e:
        raise BladHTTP(502, e.komunikat)


def _post_szkic_gotowy(z):
    _decydent(z)
    with _blokada:
        k = czytaj(z.params["id"])
        k["tiktok_szkic_do_zrobienia"] = False
        _uwaga(k, z.kto, "TikTok: dźwięk i etykieta AI dodane w aplikacji, opublikowane.")
        return _pelny(zapisz(k))


def _post_recznie(z):
    _decydent(z)
    d = z.json or {}
    if d.get("cofnij"):
        return _pelny(cofnij_opublikowanie(z.params["id"], d.get("platforma")))
    return _pelny(oznacz_opublikowany_recznie(z.params["id"], d.get("platforma"), d.get("link"), z.kto))


def _post_wyniki(z):
    _decydent(z)
    d = z.json or {}
    return _pelny(zapisz_wyniki_recznie(z.params["id"], d.get("platforma"), d, z.kto))


def _post_odswiez(z):
    _decydent(z)
    try:
        n = odswiez_statusy()
    except postiz.BladPostiz as e:
        raise BladHTTP(502, e.komunikat)
    return {"zmienione": n}


# --- muzyka
def _opisy_muzyki():
    return rdzen.czytaj_json(os.path.join(katalog(), "muzyka", "_opisy.json"), {}) or {}


def _get_muzyka(z):
    kat = os.path.join(przygotuj_katalogi(), "muzyka")
    opisy = _opisy_muzyki()
    out = []
    for n in sorted(os.listdir(kat)):
        if os.path.splitext(n)[1].lower() in ROZSZERZENIA_MUZYKI:
            p = os.path.join(kat, n)
            o = opisy.get(n) or {}
            out.append({"nazwa": n, "rozmiar": os.path.getsize(p), "zrodlo": o.get("zrodlo"), "kto": o.get("kto"),
                        "kiedy": o.get("kiedy"), "adres": "/api/marketing/muzyka/plik/%s" % urllib.parse.quote(n)})
    return {"utwory": out}


def _post_muzyka(z):
    _decydent(z)
    typ = (z.naglowki.get("Content-Type") or "").split(";")[0].strip().lower()
    if not typ.startswith("audio/") and typ != "application/octet-stream":
        raise BladHTTP(415, "Wgraj plik dźwiękowy (MP3, WAV, M4A, AAC, OGG).")
    nazwa = os.path.basename(str(z.q("nazwa") or "")).strip()
    baza, ext = os.path.splitext(nazwa)
    if ext.lower() not in ROZSZERZENIA_MUZYKI:
        raise BladHTTP(400, "Dozwolone pliki: %s" % ", ".join(ROZSZERZENIA_MUZYKI))
    baza = re.sub(r"[^\w\-. ]", "_", baza, flags=re.UNICODE).strip(" .")[:80] or "utwor"
    if not z.cialo:
        raise BladHTTP(400, "Pusty plik")
    kat = os.path.join(przygotuj_katalogi(), "muzyka")
    nazwa = baza + ext.lower()
    n = 2
    while os.path.exists(os.path.join(kat, nazwa)):
        nazwa = "%s_%d%s" % (baza, n, ext.lower())
        n += 1
    rdzen.zapisz_bajty(os.path.join(kat, nazwa), z.cialo)
    with _blokada:
        opisy = _opisy_muzyki()
        opisy[nazwa] = {"zrodlo": _tekst(z.q("zrodlo"), 300), "kto": _tekst(z.kto, 60), "kiedy": rdzen.teraz()}
        rdzen.zapisz_json(os.path.join(kat, "_opisy.json"), opisy)
    return 201, {"nazwa": nazwa}


def _get_plik_muzyki(z):
    from .http import Odp
    nazwa = os.path.basename(z.params.get("nazwa") or "")
    if os.path.splitext(nazwa)[1].lower() not in ROZSZERZENIA_MUZYKI:
        raise BladHTTP(404, "Nie ma takiego utworu")
    return Odp.plik(w_mediach("muzyka/" + nazwa))


# --- Postiz: klucz, konta, audio Instagrama
def _post_klucz(z):
    if not z.lokalny:
        raise BladHTTP(403, "Klucz Postiz wpisuje się tylko przy komputerze z panelem.")
    klucz = _tekst((z.json or {}).get("klucz"), 400)
    if len(klucz) < 10:
        raise BladHTTP(400, "To nie wygląda na klucz API Postiz.")
    rdzen.zapisz_konfiguracje_lokalna({"postiz": {"klucz": klucz}})
    try:
        konta = postiz.konta()
    except postiz.BladPostiz as e:
        return {"zapisany": True, "dziala": False, "blad": e.komunikat}
    _zapamietaj_konta(konta)
    return {"zapisany": True, "dziala": True, "konta": konta}


def _get_konta(z):
    _decydent(z)
    if not postiz.skonfigurowany():
        return {"skonfigurowany": False, "konta": []}
    try:
        lst = postiz.konta()
    except postiz.BladPostiz as e:
        raise BladHTTP(502, e.komunikat)
    _zapamietaj_konta(lst)
    wybrane = {p: (postiz.konto_dla(p, lst) or {}).get("id") for p in PLATFORMY}
    return {"skonfigurowany": True, "konta": lst, "wybrane": wybrane}


def _get_audio_ig(z):
    _decydent(z)
    try:
        konto = postiz.konto_dla("instagram")
        if not konto:
            raise BladHTTP(400, "W Postiz nie ma podłączonego Instagrama.")
        if konto.get("typ") != "instagram":
            raise BladHTTP(400, "Audio Instagrama działa tylko dla konta połączonego z Facebookiem (typ „instagram”).")
        return {"utwory": postiz.szukaj_audio(konto["id"], z.q("q") or "", z.q("typ") or "music")}
    except postiz.BladPostiz as e:
        raise BladHTTP(502, e.komunikat)


def zarejestruj(app):
    app.dodaj("GET", "/api/marketing", _get_lista)
    app.dodaj("GET", "/api/marketing/podsumowanie", lambda z: podsumowanie())
    app.dodaj("GET", "/api/marketing/klip/<id>", _get_klip)
    app.dodaj("GET", "/api/marketing/klip/<id>/wideo", lambda z: _plik_klipu(z, "wideo"))
    app.dodaj("GET", "/api/marketing/klip/<id>/miniatura", lambda z: _plik_klipu(z, "miniatura"))
    app.dodaj("POST", "/api/marketing/klip/<id>", _post_edycja)
    app.dodaj("POST", "/api/marketing/klip/<id>/przemontuj", _post_przemontuj)
    app.dodaj("POST", "/api/marketing/klip/<id>/akceptuj", _post_akceptuj)
    app.dodaj("POST", "/api/marketing/klip/<id>/do-poprawy", _post_do_poprawy)
    app.dodaj("POST", "/api/marketing/klip/<id>/odrzuc", _post_odrzuc)
    app.dodaj("POST", "/api/marketing/klip/<id>/przywroc", _post_przywroc)
    app.dodaj("POST", "/api/marketing/klip/<id>/wycofaj", _post_wycofaj)
    app.dodaj("POST", "/api/marketing/klip/<id>/szkic-gotowy", _post_szkic_gotowy)
    app.dodaj("POST", "/api/marketing/klip/<id>/opublikowany-recznie", _post_recznie)
    app.dodaj("POST", "/api/marketing/klip/<id>/wyniki", _post_wyniki)
    app.dodaj("POST", "/api/marketing/odswiez", _post_odswiez)
    app.dodaj("GET", "/api/marketing/muzyka", _get_muzyka)
    app.dodaj("POST", "/api/marketing/muzyka", _post_muzyka)
    app.dodaj("GET", "/api/marketing/muzyka/plik/<nazwa>", _get_plik_muzyki)
    app.dodaj("POST", "/api/marketing/postiz-klucz", _post_klucz)
    app.dodaj("GET", "/api/marketing/konta", _get_konta)
    app.dodaj("GET", "/api/marketing/audio-ig", _get_audio_ig)


def zdrowie():
    klipy = lista()
    return {"ok": True, "klipy": len(klipy), "do_akceptacji": sum(1 for k in klipy if k.get("stan") == "do_akceptacji"),
            "postiz": postiz.skonfigurowany()}
