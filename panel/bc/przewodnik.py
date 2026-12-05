"""Przewodnik głosowy panelu — agent ElevenLabs, który prowadzi ludzi po nowym ekranie (D-223).

Rozmowa toczy się wprost między przeglądarką a ElevenLabs. Serwer panelu robi tylko dwie rzeczy:
  * mówi ekranowi, czy przewodnik jest dostępny (jest klucz i jest utworzony agent),
  * wydaje jednorazowy adres rozmowy (signed URL) — do tego potrzebny jest klucz, a klucz nie może trafić
    do przeglądarki ani do repozytorium.
Klucz: zmienna ELEVENLABS_API_KEY w środowisku albo w pliku `.env` w głównym folderze repozytorium (plik jest
poza gitem). Definicja agenta (polecenie, narzędzia, głos) leży w `panel/przewodnik/agent.json`, a identyfikator
utworzonego agenta w `panel/przewodnik/id.json` — identyfikator nie jest sekretem, bo agent wymaga adresu z podpisem.
Agenta tworzy i aktualizuje `panel/narzedzia/przewodnik.py`.
"""
import datetime
import io
import json
import os
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

from . import rdzen
from .rdzen import BladHTTP

API = "https://api.elevenlabs.io"
KAT = os.path.join(rdzen.PANEL, "przewodnik")
PLIK_DEFINICJI = os.path.join(KAT, "agent.json")
PLIK_ID = os.path.join(KAT, "id.json")
LIMIT_DZIENNY = 40                                             # rozmów na dobę z tego panelu (bezpiecznik kosztów)
_lock = threading.RLock()


def _plik_env():
    return os.environ.get("BC_PRZEWODNIK_ENV") or os.path.join(rdzen.REPO, ".env")


def klucz():
    """Klucz ElevenLabs albo "" — nigdy nie trafia do odpowiedzi, dziennika ani komunikatu błędu."""
    v = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if v:
        return v
    try:
        with io.open(_plik_env(), encoding="utf-8-sig") as f:
            for wiersz in f:
                m = re.match(r"^\s*(?:export\s+)?ELEVENLABS_API_KEY\s*=\s*(.*?)\s*$", wiersz)
                if m:
                    return m.group(1).strip("\"'")
    except OSError:
        pass
    return ""


def agent_id():
    d = rdzen.czytaj_json(os.environ.get("BC_PRZEWODNIK_ID") or PLIK_ID, {}) or {}
    v = d.get("agent_id") if isinstance(d, dict) else None
    return v if isinstance(v, str) and re.fullmatch(r"[A-Za-z0-9_\-]{8,80}", v) else ""


_LIMIT = {"t": 0.0, "v": None}
CZAS_LIMITU = 600                                              # s — jak długo pamiętamy odczyt planu konta


def limit_planu():
    """Powód po polsku, gdy plan konta ElevenLabs nie ma już kredytów i nie dopłaca za nadwyżkę; inaczej None.
    Odczyt pamiętany 10 minut; gdy usługa nie odpowiada, nie blokujemy przewodnika (None).
    Bez tego ekran pokazywał przewodnika jako dostępnego, a rozmowa po wyczerpaniu darmowego planu milczała (2–5.12)."""
    if os.environ.get("BC_PRZEWODNIK_ATRAPA") == "1":
        return None
    with _lock:
        if time.time() - _LIMIT["t"] < CZAS_LIMITU:
            return _LIMIT["v"]
    v = None
    try:
        d = wolaj("GET", "/v1/user/subscription", czas=8)
        if isinstance(d, dict):
            uzyte, limit = d.get("character_count"), d.get("character_limit")
            if (isinstance(uzyte, (int, float)) and isinstance(limit, (int, float)) and limit > 0
                    and uzyte >= limit and not d.get("can_extend_character_limit")):
                reset = d.get("next_character_count_reset_unix")
                kiedy = datetime.datetime.fromtimestamp(reset).strftime("%d.%m.%Y") if isinstance(reset, (int, float)) else "?"
                v = ("wyczerpany limit planu ElevenLabs (%s) — odnowi się %s albo po zmianie planu na płatny"
                     % (d.get("tier") or "?", kiedy))
    except Exception:                                          # noqa: BLE001 — brak odczytu nie wyłącza przewodnika
        v = None
    with _lock:
        _LIMIT.update(t=time.time(), v=v)
    return v


def stan():
    k, a = klucz(), agent_id()
    powod = "" if (k and a) else ("brak klucza ElevenLabs w pliku .env" if not k else "agent nie jest jeszcze utworzony")
    if k and a:
        p = limit_planu()
        if p:
            return {"dostepny": False, "powod": p, "limit": True}
    return {"dostepny": bool(k and a), "powod": powod}


def wolaj(metoda, sciezka, cialo=None, czas=25):
    """Jedno wywołanie API ElevenLabs. Błędy bez klucza i bez nagłówków w treści."""
    k = klucz()
    if not k:
        raise BladHTTP(503, "Brak klucza ElevenLabs (ELEVENLABS_API_KEY w pliku .env)", kod="przewodnik_bez_klucza")
    dane = json.dumps(cialo).encode("utf-8") if cialo is not None else None
    naglowki = {"xi-api-key": k, "Accept": "application/json"}
    if dane is not None:
        naglowki["Content-Type"] = "application/json"
    z = urllib.request.Request(API + sciezka, data=dane, method=metoda, headers=naglowki)
    try:
        with urllib.request.urlopen(z, timeout=czas) as o:
            tresc = o.read().decode("utf-8", "replace")
            return json.loads(tresc) if tresc.strip() else {}
    except urllib.error.HTTPError as e:
        tresc = e.read().decode("utf-8", "replace")[:600].replace(k, "<klucz>")
        raise BladHTTP(502, "ElevenLabs odpowiedział błędem %s: %s" % (e.code, tresc), kod="przewodnik_blad_uslugi")
    except (urllib.error.URLError, OSError, ValueError) as e:
        raise BladHTTP(502, "Nie udało się połączyć z ElevenLabs (%s)" % e.__class__.__name__, kod="przewodnik_brak_sieci")


def _plik_licznika():
    return os.path.join(rdzen.RUNTIME, "przewodnik.json")


def _zalicz_rozmowe():
    dzis = datetime.date.today().isoformat()
    with _lock:
        d = rdzen.czytaj_json(_plik_licznika(), {}) or {}
        ile = d.get("ile", 0) if d.get("dzien") == dzis else 0
        if ile >= LIMIT_DZIENNY:
            raise BladHTTP(429, "Dzienny limit rozmów z przewodnikiem (%d) jest wyczerpany" % LIMIT_DZIENNY, kod="przewodnik_limit")
        rdzen.zapisz_json(_plik_licznika(), {"dzien": dzis, "ile": ile + 1})
        return ile + 1


def adres_rozmowy(kto):
    """Jednorazowy adres rozmowy z agentem. Każde wydanie liczy się do dziennego limitu."""
    s = stan()
    if not s["dostepny"]:
        raise BladHTTP(503, "Przewodnik głosowy nie jest dostępny: " + s["powod"], kod="przewodnik_niedostepny")
    nr = _zalicz_rozmowe()
    if os.environ.get("BC_PRZEWODNIK_ATRAPA") == "1":          # testy: bez sieci
        return {"signed_url": "wss://atrapa.invalid/rozmowa?nr=%d" % nr, "nr": nr}
    d = wolaj("GET", "/v1/convai/conversation/get-signed-url?agent_id=" + urllib.parse.quote(agent_id()))
    adres = d.get("signed_url") if isinstance(d, dict) else None
    if not isinstance(adres, str) or not adres.startswith("wss://"):
        raise BladHTTP(502, "ElevenLabs nie zwrócił adresu rozmowy", kod="przewodnik_blad_uslugi")
    rdzen.log("przewodnik: rozmowa %d dziś, zaczyna %s" % (nr, kto or "?"))
    return {"signed_url": adres, "nr": nr}


def _t_stan(z):
    return stan()


def _t_rozmowa(z):
    from . import sesje
    sesje._wymagaj_decydenta(z, "Rozmowę z przewodnikiem")   # rozmowa kosztuje i może planować zapisy — nie dla gościa
    if z.json not in (None, {}):
        raise BladHTTP(400, "Ta trasa nie przyjmuje danych")
    return adres_rozmowy(sesje._kto(z))


def zarejestruj(app):
    app.dodaj("GET", "/api/przewodnik", _t_stan)
    app.dodaj("POST", "/api/przewodnik/rozmowa", _t_rozmowa)


def _reset_do_testow():
    try:
        os.remove(_plik_licznika())
    except OSError:
        pass
