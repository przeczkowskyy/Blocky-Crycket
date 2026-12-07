"""Panel w chmurze (Cloudflare) — strona po stronie komputera z panelem (D-223, D-217).

Co robi:
  * trzyma w danych lokalnych panelu (poza repozytorium) osobiste kody wejścia Karola i Pawła oraz klucz skrzynki,
  * buduje lekki eksport nowego ekranu i wdraża go razem z małym serwerem (`panel/chmura/`),
  * w działającym panelu co minutę odbiera skrzynkę z chmury: decyzje o raportach, odpowiedzi na pytania i (od 3.12)
    potwierdzenia decyzji z jednym podpisem zapisane
    przez adres w chmurze trafiają do sejfu i danych panelu z podpisem osoby, do której należał kod; stała
    synchronizacja panelu wypycha je potem na GitHub. Po zmianie danych odświeża też to, co widać w chmurze.
Pilnowanie działa tylko tam, gdzie wykonano `python panel/narzedzia/chmura.py wdroz` (znacznik w danych lokalnych),
więc kopie testowe panelu i panel na innym komputerze niczego nie wdrażają.
"""
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import threading
import time

from . import rdzen
from .rdzen import BladHTTP

KAT = os.path.join(rdzen.PANEL, "chmura")
PUBLICZNE = os.path.join(KAT, "publiczne")
ADRES_DOMYSLNY = "https://bc-panel.blocky-crycket.workers.dev"
BAZA = "bc-panel-skrzynka"
ZNACZNIK = "kod osobisty w chmurze"                            # dopisek przy podpisie w sejfie
OSOBY = (("Karol", "KOD_KAROL", "karol"), ("Paweł", "KOD_PAWEL", "pawel"))
ZNAKI_KODU = "abcdefghjkmnpqrstuvwxyz23456789"                 # bez znaków, które łatwo pomylić
OKRES_S = 60                                                   # co ile panel zagląda do skrzynki
ODSTEP_WDROZEN_S = 600                                         # zwykłe zmiany danych: odświeżenie chmury najwyżej co 10 min
ODSTEP_PO_DECYZJI_S = 45                                       # po decyzji z chmury: szybciej, żeby ekran i sejf się zgadzały
NPX = "npx.cmd" if os.name == "nt" else "npx"
_lock = threading.RLock()
_watek = None


# --------------------------------------------------------------------------- stan lokalny (poza repozytorium)
def _plik_stanu():
    return os.path.join(rdzen.RUNTIME, "chmura.json")


def stan_lokalny():
    d = rdzen.czytaj_json(_plik_stanu(), {}) or {}
    return d if isinstance(d, dict) else {}


def _zmien_stan(**zmiany):
    with _lock:
        d = stan_lokalny()
        d.update(zmiany)
        rdzen.zapisz_json(_plik_stanu(), d)
        return d


def kody(nowe=False):
    """{imię: kod} — losowane raz i potem stałe; `nowe=True` losuje od nowa (stare przestają działać po wdrożeniu)."""
    with _lock:
        d = stan_lokalny()
        k = d.get("kody") if isinstance(d.get("kody"), dict) else {}
        for imie, _, przedrostek in OSOBY:
            if nowe or not k.get(imie):
                k[imie] = przedrostek + "-" + "".join(secrets.choice(ZNAKI_KODU) for _ in range(10))
        _zmien_stan(kody=k)
        return dict(k)


def klucz_skrzynki():
    with _lock:
        d = stan_lokalny()
        if not d.get("skrzynka"):
            d = _zmien_stan(skrzynka=secrets.token_urlsafe(32))
        return d["skrzynka"]


def adres():
    return stan_lokalny().get("adres") or ADRES_DOMYSLNY


def _sekrety():
    from . import przewodnik
    return [x for x in list(kody().values()) + [klucz_skrzynki(), przewodnik.klucz()] if x]


def _bez_sekretow(tekst):
    for s in _sekrety():
        tekst = tekst.replace(s, "<ukryte>")
    return tekst


# --------------------------------------------------------------------------- wdrażanie
def wrangler(argumenty, wejscie=None, czas=600):
    """Uruchamia wranglera w folderze chmury; zwraca (kod wyjścia, wyjście bez sekretów)."""
    r = subprocess.run([NPX, "-y", "wrangler@latest"] + list(argumenty), cwd=KAT, input=wejscie, capture_output=True, timeout=czas,
                       creationflags=0x08000000 if os.name == "nt" else 0)
    return r.returncode, _bez_sekretow(re.sub(r"\x1b\[[0-9;]*m", "", (r.stdout + r.stderr).decode("utf-8", "replace")))


def przygotuj():
    """Buduje pliki do pokazania w chmurze (osobny proces, żeby nie obciążać wątków panelu)."""
    r = subprocess.run([sys.executable, "-B", os.path.join(rdzen.PANEL, "narzedzia", "eksport_v2.py"), "--do", PUBLICZNE, "--chmura"],
                       capture_output=True, timeout=1800, creationflags=0x08000000 if os.name == "nt" else 0)
    wyjscie = (r.stdout + r.stderr).decode("utf-8", "replace").strip()
    if r.returncode != 0:
        raise RuntimeError("Budowanie plików dla chmury się nie udało: " + wyjscie[-600:])
    return wyjscie.splitlines()[0] if wyjscie else "pliki gotowe"


def odcisk_danych():
    """Odcisk tego, co chmura pokazuje: zmienia się, gdy zmienią się dane panelu albo notatki produkcji."""
    h = hashlib.sha1()
    for kat in (rdzen.DANE, os.path.join(rdzen.REPO, "B&C", "Produkcja"), os.path.join(rdzen.REPO, "B&C", "Wytwórnia")):
        for korzen, katalogi, pliki in os.walk(kat):
            katalogi.sort()
            for nazwa in sorted(pliki):
                try:
                    st = os.stat(os.path.join(korzen, nazwa))
                except OSError:
                    continue
                h.update(("%s/%s|%d|%d\n" % (korzen, nazwa, st.st_mtime_ns, st.st_size)).encode("utf-8", "replace"))
    return h.hexdigest()


def odswiez():
    """Buduje pliki i wdraża je (bez ruszania sekretów). Zwraca opis; rzuca RuntimeError przy porażce."""
    odcisk = odcisk_danych()
    opis = przygotuj()
    kod, tekst = wrangler(["deploy"])
    if kod != 0:
        raise RuntimeError("Wdrożenie się nie udało: " + tekst[-600:])
    m = re.search(r"https://[a-z0-9.-]+\.workers\.dev", tekst)
    _zmien_stan(wdrozono=time.time(), odcisk=odcisk, **({"adres": m.group(0)} if m else {}))
    return opis


def wdroz():
    """Pełne wdrożenie: tabela skrzynki, pliki, serwer i sekrety. Włącza pilnowanie skrzynki na tym komputerze."""
    from . import przewodnik
    kod, tekst = wrangler(["whoami"], czas=180)
    if kod != 0 or "not authenticated" in tekst.lower():
        raise RuntimeError("Ten komputer nie jest zalogowany do Cloudflare. Uruchom raz: npx wrangler login.")
    if not przewodnik.klucz():
        raise RuntimeError("Brak klucza ElevenLabs w pliku .env — przewodnik w chmurze by nie działał.")
    kod, tekst = wrangler(["d1", "execute", BAZA, "--remote", "--yes", "--file", "schemat.sql"], czas=240)
    if kod != 0:
        raise RuntimeError("Nie udało się przygotować skrzynki w chmurze: " + tekst[-600:])
    opis = odswiez()
    sekrety = [(zmienna, kody()[imie]) for imie, zmienna, _ in OSOBY] + [("KLUCZ_SKRZYNKI", klucz_skrzynki()), ("ELEVENLABS_API_KEY", przewodnik.klucz())]
    for nazwa, wartosc in sekrety:
        k, t = wrangler(["secret", "put", nazwa], wejscie=(wartosc + "\n").encode("utf-8"), czas=180)
        if k != 0:
            raise RuntimeError("Nie udało się ustawić sekretu %s: %s" % (nazwa, t[-400:]))
    wrangler(["secret", "delete", "KOD_DOSTEPU"], wejscie=b"y\n", czas=120)   # dawny wspólny kod — już nieużywany
    _zmien_stan(pilnuj=True)
    return opis


# --------------------------------------------------------------------------- skrzynka
def _curl(sciezka, cialo=None):
    """Żądanie do panelu w chmurze z kluczem skrzynki. Przez curl (magazyn certyfikatów systemu); klucz idzie przez
    standardowe wejście, nie przez wiersz poleceń."""
    program = shutil.which("curl")
    if not program:
        raise RuntimeError("Brak programu curl")
    konfiguracja = 'url = "%s%s"\nheader = "X-BC-Skrzynka: %s"\nsilent\nmax-time = 30\nwrite-out = "\\n%%{http_code}"\n' % (adres(), sciezka, klucz_skrzynki())
    if cialo is not None:
        konfiguracja += 'request = "POST"\nheader = "Content-Type: application/json"\ndata = "%s"\n' % json.dumps(cialo).replace("\\", "\\\\").replace('"', '\\"')
    r = subprocess.run([program, "-K", "-"], input=konfiguracja.encode("utf-8"), capture_output=True, timeout=45,
                       creationflags=0x08000000 if os.name == "nt" else 0)
    tresc, _, status = r.stdout.decode("utf-8", "replace").rpartition("\n")
    if not status.isdigit() or int(status) != 200:
        raise RuntimeError("Panel w chmurze odpowiedział %s" % (status or "brakiem odpowiedzi"))
    return json.loads(tresc or "{}")


def skrzynka():
    return _curl("/api/chmura/skrzynka").get("wpisy") or []


def potwierdz(identyfikatory):
    if identyfikatory:
        _curl("/api/chmura/skrzynka/odebrano", {"ids": list(identyfikatory)[:200]})


def zastosuj(wpis):
    """Zapisuje jeden wpis ze skrzynki tak, jak zrobiłby to panel na komputerze; zwraca krótki opis wyniku."""
    from . import raporty, sejf, zapis
    kto, dane, cel = wpis.get("kto"), wpis.get("dane") or {}, str(wpis.get("cel") or "")
    if kto not in [o[0] for o in OSOBY]:
        return "pominięte: nieznana osoba"
    if wpis.get("typ") == "decyzja":
        r = raporty.raport(cel)
        if not r:
            return "pominięte: nie ma takiego raportu"
        if r.get("status") != "czeka":
            return "pominięte: raport ma już decyzję"
        raporty.zapisz_decyzje(cel, dane.get("wartosc"), kto, dane.get("komentarz") or None)
        return "decyzja %s (%s)" % (dane.get("wartosc"), kto)
    if wpis.get("typ") == "odpowiedz":
        zapis.odpowiedz(int(cel), dane.get("tekst"), (sejf.plan().get("wersje") or {}).get("pytania"), kto, ZNACZNIK)
        return "odpowiedź na pytanie %s (%s)" % (cel, kto)
    if wpis.get("typ") == "ustalenie":
        # ustalenie powiedziane na głos w rozmowie z przewodnikiem (D-246): nowa decyzja ✅ z podpisem osoby (D-248)
        w = zapis.dodaj_decyzje(dane.get("tytul"), dane.get("tresc"), dane.get("gra") or None,
                                (sejf.plan().get("wersje") or {}).get("decyzje"), kto, ZNACZNIK)
        return "ustalenie z rozmowy jako %s (%s)" % (w.get("id") or "nowa decyzja", kto)
    if wpis.get("typ") in ("potwierdzenie", "status"):
        # decyzja z jednym podpisem (D-043): odpowiedź drugiej osoby albo oznaczenie jako nieaktualnej. `wobec` to stan,
        # który osoba widziała w chmurze — inny niż w Rejestrze oznacza, że decyzja zmieniła się po drodze (nie zapisuję).
        if not re.match(r"^D-\d{1,4}$", cel):
            return "pominięte: zły identyfikator decyzji"
        wobec = dane.get("wobec") if isinstance(dane.get("wobec"), dict) else {}
        odcisk = sejf.odcisk_decyzji(cel, wobec.get("status"),
                                     {"zdecydowal": {"kto": wobec.get("kto"), "data": wobec.get("data")}})
        if wpis.get("typ") == "potwierdzenie":
            zapis.potwierdz_decyzje(cel, dane.get("odpowiedz"), dane.get("uzasadnienie") or None, None, kto, ZNACZNIK,
                                    odcisk=odcisk)
            return "potwierdzenie %s: %s (%s)" % (cel, dane.get("odpowiedz"), kto)
        if dane.get("status") != "nieaktualna":
            return "pominięte: w chmurze decyzję można tylko oznaczyć jako nieaktualną"
        plan = sejf.plan()
        d = next((x for x in plan.get("decyzje") or [] if x.get("id") == cel), None)
        if not d or sejf.kanoniczne(d.get("czeka_na")) != sejf.kanoniczne(kto) or \
                sejf.odcisk_decyzji(cel, d.get("status"), d) != odcisk:
            return "pominięte: decyzja zmieniła się albo nie czeka na tę osobę"
        zapis.zmien_status_decyzji(cel, "nieaktualna", None, (plan.get("wersje") or {}).get("decyzje"), kto, ZNACZNIK)
        return "decyzja %s oznaczona jako nieaktualna (%s)" % (cel, kto)
    return "pominięte: nieznany rodzaj wpisu"


def obieg():
    """Jedno zajrzenie do skrzynki: zapisz nowe wpisy, w razie zmian odśwież chmurę, potem potwierdź odbiór."""
    s = stan_lokalny()
    wpisy = skrzynka()
    zastosowane = list(s.get("zastosowane") or [])
    nowe = [w for w in wpisy if w.get("id") not in zastosowane]
    for w in nowe:
        try:
            wynik = zastosuj(w)
        except BladHTTP as e:
            wynik = "błąd: %s" % str(e)[:200]
        except (ValueError, TypeError, KeyError) as e:
            wynik = "błąd danych: %s" % e.__class__.__name__
        zastosowane.append(w.get("id"))
        rdzen.log("chmura: wpis ze skrzynki (%s, %s) — %s" % (w.get("typ"), w.get("kto"), wynik))
    if nowe:
        _zmien_stan(zastosowane=zastosowane[-500:])
    od_wdrozenia = time.time() - float(s.get("wdrozono") or 0)
    zmienione = odcisk_danych() != s.get("odcisk")
    if (wpisy and od_wdrozenia >= ODSTEP_PO_DECYZJI_S) or (zmienione and od_wdrozenia >= ODSTEP_WDROZEN_S):
        opis = odswiez()
        rdzen.log("chmura: odświeżona (%s)" % opis)
        potwierdz([w.get("id") for w in wpisy if w.get("id") in zastosowane])   # dopiero teraz: ekran w chmurze ma już nowe dane
    return {"nowe": len(nowe), "czeka": len(wpisy)}


def _petla():
    time.sleep(20)
    while True:
        try:
            if stan_lokalny().get("pilnuj") and os.environ.get("BC_CHMURA_WYL") != "1":
                obieg()
        except Exception as e:                                  # sieć, wrangler, cokolwiek — pętla ma żyć dalej
            rdzen.log("chmura: obieg się nie udał (%s: %s)" % (e.__class__.__name__, _bez_sekretow(str(e))[:200]))
        time.sleep(OKRES_S)


def uruchom_w_tle():
    global _watek
    if _watek is None and stan_lokalny().get("pilnuj") and os.environ.get("BC_CHMURA_WYL") != "1":
        _watek = threading.Thread(target=_petla, name="chmura", daemon=True)
        _watek.start()
        rdzen.log("chmura: pilnowanie skrzynki włączone (%s)" % adres())


def _t_stan(z):
    s = stan_lokalny()
    return {"wlaczona": bool(s.get("pilnuj")), "adres": adres() if s.get("pilnuj") else None, "wdrozono": s.get("wdrozono")}


def zeton_pokoju(imie):
    """Żeton, którym przeglądarka przy panelu na komputerze przedstawia się w chmurze — ten sam, który chmura wkłada
    do ciasteczka po wpisaniu osobistego kodu. None, gdy to nie Karol ani Paweł."""
    for i, (nazwa, _, _) in enumerate(OSOBY):
        if nazwa == imie:
            return "%d.%s" % (i, hashlib.sha256(("bc-panel|wejscie|%d|%s" % (i, kody()[nazwa])).encode("utf-8")).hexdigest())
    return None


def _t_pokoj(z):
    from . import sesje
    sesje._wymagaj_decydenta(z, "Wspólny pokój")
    if not stan_lokalny().get("pilnuj"):
        raise BladHTTP(404, "Panel w chmurze nie jest tu włączony", kod="brak_chmury")
    imie = (sesje._kto(z) or "").split(" ")[0]
    zeton = zeton_pokoju(imie)
    if not zeton:
        raise BladHTTP(403, "Wspólny pokój jest dla Karola i Pawła", kod="nie_ta_osoba")
    return {"adres": adres(), "zeton": zeton, "kto": imie}


def zarejestruj(app):
    app.dodaj("GET", "/api/chmura", _t_stan)
    app.dodaj("GET", "/api/chmura/pokoj", _t_pokoj)
