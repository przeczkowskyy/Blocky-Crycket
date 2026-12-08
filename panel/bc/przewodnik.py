"""Przewodnik głosowy panelu — agent ElevenLabs, który prowadzi ludzi po nowym ekranie (D-223).

Rozmowa toczy się wprost między przeglądarką a ElevenLabs. Serwer panelu robi tylko dwie rzeczy:
  * mówi ekranowi, czy przewodnik jest dostępny (jest klucz i jest utworzony agent),
  * wydaje jednorazowy adres rozmowy (signed URL) — do tego potrzebny jest klucz, a klucz nie może trafić
    do przeglądarki ani do repozytorium.
Klucz: zmienna ELEVENLABS_API_KEY w środowisku albo w pliku `.env` w głównym folderze repozytorium (plik jest
poza gitem). Definicja agenta (polecenie, narzędzia, głos) leży w `panel/przewodnik/agent.json`, a identyfikator
utworzonego agenta w `panel/przewodnik/id.json` — identyfikator nie jest sekretem, bo agent wymaga adresu z podpisem.
Agenta tworzy i aktualizuje `panel/narzedzia/przewodnik.py`.

Od 8.12.2026 przewodnik jest wyłączony (D-253): minuta rozmowy kosztowała ok. 600 kredytów ElevenLabs, a jedna
sesja 7.12 (23 min) zjadła prawie połowę miesięcznego planu Starter. Kod zostaje uśpiony. Włącza go tylko
konfiguracja lokalna właściciela klucza (`{"przewodnik": {"wlaczony": true}}` w konfiguracja.lokalna.json), bo
rozmowa wydaje jego kredyty — wspólny plik z repozytorium go nie włączy. Bez przewodnika ekran wraca do trybu
bez niego: sprawy w Sesji załatwia się kliknięciem.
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


POWOD_WYLACZONY = "przewodnik głosowy jest wyłączony (za drogi w ElevenLabs, D-253) — sprawy w Sesji załatwiacie kliknięciem"


def wlaczony():
    """Czy przewodnik jest włączony na tym komputerze — domyślnie nie (D-253). Zmienna BC_PRZEWODNIK_WLACZONY=1
    służy testom; na co dzień tylko konfiguracja lokalna (klucz zastrzeżony w rdzen.TYLKO_LOKALNE_SEKCJE)."""
    if os.environ.get("BC_PRZEWODNIK_WLACZONY") == "1":
        return True
    p = rdzen.konfiguracja().get("przewodnik")
    return isinstance(p, dict) and p.get("wlaczony") is True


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
    if not wlaczony():                                         # przed odczytem planu: wyłączony nie woła ElevenLabs
        return {"dostepny": False, "powod": POWOD_WYLACZONY, "wylaczony": True}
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


# --------------------------------------------------------------------------- zapis rozmów (D-246, 7.12.2026)
# Po rozmowie z przewodnikiem panel sam pobiera jej zapis z ElevenLabs do danych lokalnych (RUNTIME, poza
# repozytorium), żeby agent mógł porównać to, co padło na głos, z tym, co przewodnik zapisał. 7.12 przewodnik zgubił
# trzy ustalenia, a zapis trzeba było pobierać ręcznie.
CO_ILE_ZAPISY_S = 900                                          # co 15 minut
_watek = None


def katalog_rozmow():
    return os.path.join(rdzen.RUNTIME, "przewodnik", "rozmowy")


def _krotko(v, n=300):
    v = re.sub(r"\s+", " ", str(v or "")).strip()
    return v if len(v) <= n else v[:n - 1] + "…"


def tekst_rozmowy(c, d):
    """Markdown z jednej rozmowy: streszczenie usługi, wypowiedzi i wywołania narzędzi z parametrami."""
    start = c.get("start_time_unix_secs") or 0
    wiersze = ["# Rozmowa z przewodnikiem — %s" % datetime.datetime.fromtimestamp(start).strftime("%Y-%m-%d %H:%M"),
               "", "Czas trwania: %d min %02d s. Zapis z ElevenLabs; prywatny — nie kopiować do repozytorium."
               % divmod(int(c.get("call_duration_secs") or 0), 60), ""]
    streszczenie = ((d.get("analysis") or {}).get("transcript_summary") or "").strip()
    if streszczenie:
        wiersze += ["**Streszczenie usługi:** " + streszczenie, ""]
    for w in d.get("transcript") or []:
        sek = int(w.get("time_in_call_secs") or 0)
        kto = "Przewodnik" if w.get("role") == "agent" else "Człowiek"
        tekst = (w.get("message") or "").strip()
        if tekst:
            wiersze.append("- `%02d:%02d` **%s:** %s" % (sek // 60, sek % 60, kto, tekst))
        for n in w.get("tool_calls") or []:
            wiersze.append("- `%02d:%02d` _narzędzie %s %s_" % (sek // 60, sek % 60, n.get("tool_name") or "?",
                                                              _krotko(n.get("params_as_json"))))
        for n in w.get("tool_results") or []:
            wiersze.append("- `%02d:%02d` _wynik %s: %s_" % (sek // 60, sek % 60, n.get("tool_name") or "?",
                                                           _krotko(n.get("result_value"), 200)))
    return "\n".join(wiersze) + "\n"


def zapisz_rozmowy(ile=30):
    """Pobiera zakończone rozmowy, których jeszcze nie ma w folderze. Zwraca {"w_usludze", "nowe", "pliki", "folder"}."""
    kat = katalog_rozmow()
    os.makedirs(kat, exist_ok=True)
    lista = wolaj("GET", "/v1/convai/conversations?agent_id=%s&page_size=%d"
                  % (urllib.parse.quote(agent_id()), int(ile))).get("conversations") or []
    nowe = []
    for c in lista:
        cid, start = str(c.get("conversation_id") or ""), c.get("start_time_unix_secs") or 0
        if not re.fullmatch(r"[A-Za-z0-9_\-]{6,80}", cid) or c.get("status") != "done" or not c.get("message_count"):
            continue
        plik = os.path.join(kat, "%s-%s.md" % (datetime.datetime.fromtimestamp(start).strftime("%Y-%m-%d_%H%M"), cid))
        if os.path.exists(plik):
            continue
        d = wolaj("GET", "/v1/convai/conversations/" + cid)
        with io.open(plik, "w", encoding="utf-8", newline="\n") as f:
            f.write(tekst_rozmowy(c, d if isinstance(d, dict) else {}))
        nowe.append(os.path.basename(plik))
    return {"w_usludze": len(lista), "nowe": nowe, "folder": kat,
            "pliki": len([n for n in os.listdir(kat) if n.endswith(".md")])}


def _petla_zapisow():
    time.sleep(60)
    while True:
        try:
            if wlaczony() and klucz() and agent_id():         # wyłączony: nowych rozmów nie ma, nie pytamy usługi
                w = zapisz_rozmowy()
                if w["nowe"]:
                    rdzen.log("przewodnik: zapis %d nowych rozmów pobrany do danych lokalnych (do porównania z sejfem)"
                              % len(w["nowe"]))
        except Exception as e:                                  # noqa: BLE001 — sieć, limit usługi: pętla żyje dalej
            rdzen.log("przewodnik: pobieranie zapisów rozmów się nie udało (%s)" % e.__class__.__name__)
        time.sleep(CO_ILE_ZAPISY_S)


def uruchom_w_tle():
    global _watek
    if _watek is None and os.environ.get("BC_PRZEWODNIK_ATRAPA") != "1" and os.environ.get("BC_PRZEWODNIK_ZAPISY") != "0":
        _watek = threading.Thread(target=_petla_zapisow, name="przewodnik-zapisy", daemon=True)
        _watek.start()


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
