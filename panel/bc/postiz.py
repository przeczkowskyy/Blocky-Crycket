# -*- coding: utf-8 -*-
"""Klient publicznego API Postiz (https://docs.postiz.com/public-api) — sama biblioteka standardowa.

Używany przez zakładkę Marketing (bc/marketing.py) i przez CLI `panel/narzedzia/marketing.py`.

Klucz API leży WYŁĄCZNIE w konfiguracji lokalnej tego komputera (poza repozytorium):
    %LOCALAPPDATA%\\BlockyCrycket\\panel\\konfiguracja.lokalna.json → {"postiz": {"klucz": "...", "adres": "..."}}
(sekcja `postiz` jest na liście TYLKO_LOKALNE_SEKCJE w bc/rdzen.py — wspólny plik z repo nie może jej ustawić).
Nagłówek: `Authorization: <klucz>` bez „Bearer”. Adres domyślny: Postiz Cloud.

Co jest w API (stan dokumentacji z 1.12.2026):
- GET  /integrations                       podłączone konta: id, name, identifier (tiktok, instagram, instagram-standalone…),
                                           picture, disabled, profile
- POST /upload (multipart, pole `file`)    → {id, path, status}; wideo MP4 H.264/AAC
- POST /posts                              {type: draft|schedule|now, date (UTC ISO), shortLink, tags, posts: [...]}
- GET  /posts?startDate&endDate            {posts: [{id, publishDate, releaseURL, state QUEUE|PUBLISHED|ERROR|DRAFT, …}]}
- DELETE /posts/{id}                       usuwa post i całą jego grupę
- GET  /analytics/post/{postId}?date=30    lista metryk {label, total, data: [...]}
- POST /integration-trigger/{id}           {methodName: "audioSearch", data: {q, type}} → {output: [{id, title, artist, …}]}
Limit: ok. 30–100 tworzonych postów na godzinę (dokumentacja podaje dwie liczby).
"""
import json
import mimetypes
import os
import secrets
import urllib.error
import urllib.parse
import urllib.request

from . import rdzen

ADRES_DOMYSLNY = "https://api.postiz.com/public/v1"
CZAS_S = 60


class BladPostiz(Exception):
    def __init__(self, status, komunikat):
        super().__init__(komunikat)
        self.status = status
        self.komunikat = komunikat


def ustawienia():
    """{"klucz": str|None, "adres": str} z konfiguracji lokalnej."""
    cfg = (rdzen.konfiguracja().get("postiz") or {})
    klucz = str(cfg.get("klucz") or "").strip() or None
    adres = str(cfg.get("adres") or ADRES_DOMYSLNY).strip().rstrip("/")
    if not (adres.startswith("https://") or adres.startswith("http://127.0.0.1:")):   # http tylko dla atrapy w testach
        adres = ADRES_DOMYSLNY
    return {"klucz": klucz, "adres": adres}


def skonfigurowany():
    return bool(ustawienia()["klucz"])


def _zadanie(metoda, sciezka, dane=None, cialo=None, typ=None, czas=CZAS_S):
    u = ustawienia()
    if not u["klucz"]:
        raise BladPostiz(0, "Brak klucza Postiz — wklej go w zakładce Marketing (tylko na komputerze z panelem).")
    naglowki = {"Authorization": u["klucz"], "Accept": "application/json", "User-Agent": "bc-panel"}
    if dane is not None:
        cialo = json.dumps(dane).encode("utf-8")
        typ = "application/json"
    if typ:
        naglowki["Content-Type"] = typ
    req = urllib.request.Request(u["adres"] + sciezka, data=cialo, method=metoda, headers=naglowki)
    try:
        with urllib.request.urlopen(req, timeout=czas) as r:
            surowe = r.read()
    except urllib.error.HTTPError as e:
        tresc = e.read().decode("utf-8", "replace")[:600]
        try:
            j = json.loads(tresc)
            tresc = j.get("message") or j.get("error") or tresc
            if isinstance(tresc, list):
                tresc = "; ".join(str(x) for x in tresc)
        except ValueError:
            pass
        komunikaty = {401: "Postiz odrzucił klucz (401) — sprawdź klucz API.", 429: "Limit Postiz na godzinę (429) — spróbuj później."}
        raise BladPostiz(e.code, komunikaty.get(e.code) or ("Postiz %s: %s" % (e.code, tresc)))
    except (urllib.error.URLError, OSError) as e:
        raise BladPostiz(0, "Brak połączenia z Postiz: %s" % getattr(e, "reason", e))
    if not surowe:
        return None
    try:
        return json.loads(surowe.decode("utf-8"))
    except ValueError:
        raise BladPostiz(0, "Postiz zwrócił coś, co nie jest JSON-em")


# --------------------------------------------------------------------------- konta
def konta():
    """Lista podłączonych kont: [{id, nazwa, typ, profil, obraz, wylaczone}]."""
    out = []
    for k in _zadanie("GET", "/integrations") or []:
        if not isinstance(k, dict):
            continue
        out.append({"id": k.get("id"), "nazwa": k.get("name"), "typ": k.get("identifier") or k.get("providerIdentifier"),
                    "profil": k.get("profile"), "obraz": k.get("picture"), "wylaczone": bool(k.get("disabled"))})
    return out


def konto_dla(platforma, lista=None):
    """Konto Postiz dla „tiktok” albo „instagram”: najpierw wskazane w konfiguracji lokalnej (postiz.konta), potem
    pierwsze aktywne o pasującym typie. Zwraca słownik konta albo None."""
    wskazane = ((rdzen.konfiguracja().get("postiz") or {}).get("konta") or {}).get(platforma)
    lista = lista if lista is not None else konta()
    aktywne = [k for k in lista if not k["wylaczone"]]
    if wskazane:
        for k in aktywne:
            if k["id"] == wskazane:
                return k
    for k in aktywne:
        typ = str(k.get("typ") or "")
        if platforma == "tiktok" and typ == "tiktok":
            return k
        if platforma == "instagram" and typ in ("instagram", "instagram-standalone"):
            return k
    return None


# --------------------------------------------------------------------------- media i posty
def wgraj(plik):
    """Wysyła plik (multipart, pole `file`). Zwraca {"id", "path"}."""
    granica = "----bc" + secrets.token_hex(12)
    nazwa = os.path.basename(plik)
    typ = mimetypes.guess_type(nazwa)[0] or "application/octet-stream"
    with open(plik, "rb") as f:
        dane = f.read()
    cialo = b"".join([
        ("--%s\r\n" % granica).encode(),
        ('Content-Disposition: form-data; name="file"; filename="%s"\r\n' % nazwa.replace('"', "")).encode("utf-8"),
        ("Content-Type: %s\r\n\r\n" % typ).encode(),
        dane,
        ("\r\n--%s--\r\n" % granica).encode(),
    ])
    w = _zadanie("POST", "/upload", cialo=cialo, typ="multipart/form-data; boundary=" + granica, czas=600)
    if not isinstance(w, dict) or not w.get("id") or not w.get("path"):
        raise BladPostiz(0, "Postiz nie zwrócił adresu wgranego pliku")
    return {"id": w["id"], "path": w["path"]}


def ustawienia_tiktok(ai, tryb="auto", tytul=None, promocja=True):
    """Ustawienia posta TikTok. tryb „auto” = publikacja (DIRECT_POST), „szkic” = skrzynka w aplikacji TikTok (UPLOAD):
    wtedy TikTok bierze tylko tytuł, a dźwięk i etykietę AI zaznacza człowiek w aplikacji."""
    s = {"__type": "tiktok", "privacy_level": "PUBLIC_TO_EVERYONE", "duet": True, "stitch": True, "comment": True,
         "autoAddMusic": "no", "brand_content_toggle": False, "brand_organic_toggle": bool(promocja),
         "video_made_with_ai": bool(ai), "content_posting_method": "UPLOAD" if tryb == "szkic" else "DIRECT_POST"}
    if tytul:
        s["title"] = str(tytul)[:90]
    return s


def ustawienia_instagram(typ_konta, ai, audio=None):
    s = {"__type": typ_konta if typ_konta in ("instagram", "instagram-standalone") else "instagram",
         "post_type": "post", "made_with_ai": bool(ai)}
    if audio and s["__type"] == "instagram" and audio.get("id"):
        s["audio"] = {"id": str(audio["id"]), "audio_volume": int(audio.get("glosnosc_audio", 80)),
                      "video_volume": int(audio.get("glosnosc_wideo", 40))}
    return s


def utworz_post(tresc, media, posty, data_iso=None, typ="schedule"):
    """posty: [{"konto": id, "ustawienia": {...}}]. Zwraca listę {postId, integration}."""
    cialo = {"type": typ, "shortLink": False, "tags": [],
             "posts": [{"integration": {"id": p["konto"]},
                        "value": [{"content": tresc, "image": [{"id": media["id"], "path": media["path"]}]}],
                        "settings": p["ustawienia"]} for p in posty]}
    if typ == "schedule":
        cialo["date"] = data_iso
    w = _zadanie("POST", "/posts", dane=cialo)
    return w if isinstance(w, list) else []


def lista_postow(od_iso, do_iso):
    q = urllib.parse.urlencode({"startDate": od_iso, "endDate": do_iso})
    w = _zadanie("GET", "/posts?" + q) or {}
    return (w.get("posts") or []) if isinstance(w, dict) else []


def usun_post(post_id):
    try:
        return _zadanie("DELETE", "/posts/" + urllib.parse.quote(str(post_id), safe=""))
    except BladPostiz as e:
        if e.status == 404:                                    # już usunięty
            return None
        raise


def statystyki_posta(post_id, dni=30):
    w = _zadanie("GET", "/analytics/post/%s?date=%d" % (urllib.parse.quote(str(post_id), safe=""), int(dni))) or []
    out = {}
    for m in w if isinstance(w, list) else []:
        if isinstance(m, dict) and m.get("label"):
            try:
                out[str(m["label"])] = float(m.get("total") or 0)
            except (TypeError, ValueError):
                out[str(m["label"])] = m.get("total")
    return out


def szukaj_audio(konto_id, fraza="", typ="music"):
    """Licencjonowane audio Instagrama (tylko konto typu `instagram`, połączone z Facebookiem). Pusta fraza = popularne."""
    w = _zadanie("POST", "/integration-trigger/" + urllib.parse.quote(str(konto_id), safe=""),
                 dane={"methodName": "audioSearch", "data": {"q": str(fraza or ""), "type": typ}}) or {}
    out = []
    for a in (w.get("output") or []) if isinstance(w, dict) else []:
        if isinstance(a, dict) and a.get("id"):
            out.append({"id": str(a["id"]), "tytul": a.get("title"), "wykonawca": a.get("artist"),
                        "obraz": a.get("image"), "czas_ms": a.get("duration"), "podglad": a.get("previewUrl")})
    return out
