# -*- coding: utf-8 -*-
"""Polecenia dla agenta osoby z Telegrama: /promot <osoba> <treść> (29.11.2026, prośba Karola).

Każda osoba ma WŁASNEGO bota (własny token w swoich danych lokalnych) w tej samej grupie zespołu, a panel na jej
komputerze obsługuje tylko polecenia do agenta SWOJEJ osoby — właściciela (zadania_agenta.ja(): `git config bc.osoba`
albo `user.name`, dopasowane do zespołu). Rozmowę z Telegramem prowadzi bc/telegram.py; ten moduł trzyma resztę:

- ustawienia `telegram_agent` — WYŁĄCZNIE z konfiguracji lokalnej (rdzen.TYLKO_LOKALNE_SEKCJE; wspólny plik
  z repozytorium nie może ich włączyć, bo polecenia wydają tokeny właściciela):
      {"telegram_agent": {"wlaczony": false, "od_innych": "kolejka" | "uruchom" | "odrzuc"}}
- kolejkę uwag od innych osób i przebiegi, na których odpowiedź czeka Telegram — dane lokalne panelu, poza
  repozytorium (repo jest publiczne): RUNTIME/agent/promoty.json
      {"kolejka":   [{id, kto, dla, czas, tekst, czat, wiadomosc, prywatna}],
       "przebiegi": [{watek, czat, wiadomosc, kto, tytul, start, proby}]}
- polecenie dla agenta (skąd przyszło, że odpowiedź idzie na telefon) i oczyszczenie odpowiedzi przed wysyłką:
  bez tokenów, bez bezwzględnych ścieżek użytkownika (C:\\Users\\<ktoś>\\…, /Users/<ktoś>/…, /home/<ktoś>/… → ~),
  zwykły tekst, najwyżej MAX_ODPOWIEDZ znaków.
Konsola dla zwykłej sesji Claude Code: narzedzia/promoty.py (lista / pokaz / usun — ta sama kolejka).
"""
import os
import re
import secrets
import threading

from . import rdzen, sejf

OD_INNYCH = ("kolejka", "uruchom", "odrzuc")
MAX_KOLEJKA = 50
MAX_PRZEBIEGI = 20
MAX_PROB_WYSYLKI = 60                                          # odpowiedź agenta: tyle prób przy błędzie sieci
MAX_ODPOWIEDZ = 3500                                           # znaków odpowiedzi agenta na Telegramie
MAX_TYTUL = 60
NAGLOWEK_ZAPAS = 1500                                          # miejsce na wstęp polecenia w limicie agenta

_lock = threading.RLock()
_DOPELNIACZ = {"karol": "Karola", "pawel": "Pawła"}


# --------------------------------------------------------------------------- ustawienia i właściciel
def ustawienia():
    """{wlaczony, od_innych} z konfiguracji (klucze tylko lokalne). Domyślnie wyłączone, inni → kolejka."""
    d = rdzen.konfiguracja().get("telegram_agent")
    d = d if isinstance(d, dict) else {}
    od = d.get("od_innych")
    return {"wlaczony": d.get("wlaczony") is True, "od_innych": od if od in OD_INNYCH else "kolejka"}


def zapisz_ustawienia(wlaczony=None, od_innych=None):
    zmiany = {}
    if wlaczony is not None:
        zmiany["wlaczony"] = bool(wlaczony)
    if od_innych is not None:
        if od_innych not in OD_INNYCH:
            raise ValueError("od_innych")
        zmiany["od_innych"] = od_innych
    if zmiany:
        rdzen.zapisz_konfiguracje_lokalna({"telegram_agent": zmiany})
    return ustawienia()


def wlasciciel():
    """Imię osoby tego komputera z zespołu (czyj agent i czyje tokeny) albo None."""
    try:
        from . import zadania_agenta
        return zadania_agenta.ja()[0]
    except Exception:
        return None


def ta_sama_osoba(a, b):
    return bool(a and b and sejf.kanoniczne(a) == sejf.kanoniczne(b))


def dopelniacz(imie):
    """„Karol” → „Karola”, „Paweł” → „Pawła” (agent Karola, uwaga od Pawła); inne imiona bez zmian."""
    return _DOPELNIACZ.get(sejf.kanoniczne(imie), str(imie or "?"))


def osoba_z_tekstu(slowo):
    """Pierwsze słowo po /promot → imię z zespołu („pawel”, „PAWEŁ:” → „Paweł”) albo None."""
    slowo = str(slowo or "").strip().strip(":,;.!").lstrip("@")
    return sejf.osoba_zespolu(slowo) if slowo else None


def podziel(reszta):
    """Tekst po komendzie → (pierwsze słowo, reszta z zachowaniem linii)."""
    m = re.match(r"^\s*(\S+)(?:[ \t]*\n|\s+|$)(.*)$", str(reszta or ""), re.S)
    if not m:
        return "", ""
    return m.group(1), m.group(2).strip()


def max_tresc():
    from . import agent
    return agent.MAX_TEKST - NAGLOWEK_ZAPAS


# --------------------------------------------------------------------------- tekst na telefon
_RX_WINDOWS = re.compile(r"(?i)\b[a-z]:(?:\\\\|\\|/)+users(?:\\\\|\\|/)+[^\\/\s\"'<>|:*?]+")
_RX_UNIX = re.compile(r"(?<![\w/\\.~-])/(?:Users|home)/[^/\s\"'<>|:]+")


def maskuj_sciezki(tekst):
    """Bezwzględne ścieżki z katalogu użytkownika → ~ (Windows, macOS, Linux), repozytorium → „repo”."""
    t = str(tekst or "")
    for repo in {rdzen.REPO, rdzen.REPO.replace("\\", "/"), rdzen.REPO.replace("\\", "\\\\")}:
        if repo and len(repo) > 3:
            t = re.sub(re.escape(repo), "repo", t, flags=re.IGNORECASE)
    t = _RX_WINDOWS.sub("~", t)
    return _RX_UNIX.sub("~", t)


def bez_tokenow(tekst, z_ustawien=True):
    """Bez tokenu bota (dokładnie ten z ustawień, gdy `z_ustawien`) i bez niczego, co wygląda na token Telegrama."""
    from . import telegram
    return telegram._bez_tokenu(tekst, telegram.ustawienia().get("token") if z_ustawien else None)


def na_telefon(tekst, limit=MAX_ODPOWIEDZ, dopisek_uciecia=None):
    """Tekst do wysłania na Telegram: bez tokenów i ścieżek z komputera, najwyżej `limit` znaków."""
    t = maskuj_sciezki(bez_tokenow(tekst)).strip()
    if len(t) > limit:
        dop = dopisek_uciecia or "… (ucięte)"
        t = t[:max(0, limit - len(dop) - 2)].rstrip() + "\n\n" + dop
    return t


def zwykly_tekst(md):
    """Odpowiedź agenta (Markdown) → zwykły tekst czytelny na telefonie."""
    linie = []
    for linia in str(md or "").replace("\r\n", "\n").split("\n"):
        if re.match(r"^\s*```", linia):
            continue
        linia = re.sub(r"^\s{0,3}#{1,6}\s+", "", linia)
        linia = re.sub(r"\*\*(.+?)\*\*|__(.+?)__", lambda m: m.group(1) or m.group(2), linia)
        linia = linia.replace("`", "")
        linie.append(linia)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(linie)).strip()


def tytul(tresc):
    t = " ".join(str(tresc or "").split())
    t = t if len(t) <= MAX_TYTUL else t[:MAX_TYTUL - 1].rsplit(" ", 1)[0].rstrip(" ,;:·—-") + "…"
    return "Telegram: " + (t or "polecenie")


def skrot(tresc, n=80):
    t = " ".join(str(tresc or "").split())
    return t if len(t) <= n else t[:n - 1].rsplit(" ", 1)[0] + "…"


def czas_krotki(czas):
    """„2026-11-29T14:05:00+01:00” → „29.11 14:05”."""
    m = re.match(r"^\d{4}-(\d{2})-(\d{2})T(\d{2}:\d{2})", str(czas or ""))
    return "%s.%s %s" % (m.group(2), m.group(1), m.group(3)) if m else "?"


def polecenie_dla_agenta(tresc, kto, wlasc, od=None, z_kolejki=False):
    """Treść polecenia dla agenta właściciela: skąd przyszło i jak odpowiadać (odpowiedź idzie na telefon)."""
    if od and not ta_sama_osoba(od, wlasc):
        if z_kolejki:
            skad = ("To uwaga od: %s, zapisana w kolejce przez Telegram; uruchomił ją %s (właściciel agenta)."
                    % (od, kto))
        else:
            skad = ("To polecenie od: %s — %s pozwolił w ustawieniach lokalnych uruchamiać polecenia innych osób "
                    "z Telegrama." % (od, wlasc))
    else:
        skad = "Polecenie napisał %s (właściciel agenta) na Telegramie." % kto
    return (
        "[Polecenie z Telegrama, komenda /promot — agent osoby: %s, na jej koncie Claude, na jej komputerze.]\n"
        "%s\n"
        "Zasady z CLAUDE.md i sejfu obowiązują jak zawsze (zgody na wgrywanie, publikację i push, podpisy decyzji).\n"
        "Twoja ostatnia odpowiedź pójdzie na telefon (Telegram, zwykły tekst, najwyżej ok. 3000 znaków; w grupie "
        "zespołu widzą ją obie osoby): odpowiedz krótko, po polsku, bez ścieżek z komputera, bez tokenów, haseł, "
        "kodów dostępu i linków z kodami.\n\n"
        "Treść polecenia:\n%s" % (wlasc, skad, tresc))


# --------------------------------------------------------------------------- dane lokalne (kolejka, przebiegi)
def plik():
    return os.path.join(rdzen.RUNTIME, "agent", "promoty.json")


def _czytaj():
    d = rdzen.czytaj_json(plik(), {}) or {}
    d = d if isinstance(d, dict) else {}
    kol = d.get("kolejka") if isinstance(d.get("kolejka"), list) else []
    prz = d.get("przebiegi") if isinstance(d.get("przebiegi"), list) else []
    d["kolejka"] = [w for w in kol if isinstance(w, dict) and isinstance(w.get("tekst"), str) and w.get("id")]
    d["przebiegi"] = [p for p in prz if isinstance(p, dict) and isinstance(p.get("watek"), str)]
    return d


def _zmien(fn):
    with _lock:
        d = _czytaj()
        wynik = fn(d)
        rdzen.zapisz_json(plik(), d)
        return wynik


class PelnaKolejka(Exception):
    pass


def kolejka():
    """Uwagi czekające na agenta w kolejności dopisania, najstarsze pierwsze (numer na liście = pozycja + 1)."""
    with _lock:
        return list(_czytaj()["kolejka"])


def wpis(n):
    """Uwaga nr n (od 1) albo None."""
    lista = kolejka()
    return lista[n - 1] if isinstance(n, int) and 1 <= n <= len(lista) else None


def dodaj(kto, dla, tekst, czat=None, wiadomosc=None, prywatna=False):
    """Nowa uwaga w kolejce → (numer na liście, wpis). PelnaKolejka, gdy jest MAX_KOLEJKA uwag."""
    nowy = {"id": "u" + secrets.token_hex(5), "kto": kto, "dla": dla, "czas": rdzen.teraz(), "tekst": str(tekst),
            "czat": czat, "wiadomosc": wiadomosc, "prywatna": bool(prywatna)}

    def fn(d):
        if len(d["kolejka"]) >= MAX_KOLEJKA:
            raise PelnaKolejka()
        d["kolejka"].append(nowy)
    _zmien(fn)
    nr = next((i for i, w in enumerate(kolejka(), 1) if w["id"] == nowy["id"]), len(kolejka()))
    return nr, nowy


def usun(ident):
    """Usuwa uwagę o danym id → usunięty wpis albo None."""
    def fn(d):
        w = next((x for x in d["kolejka"] if x.get("id") == ident), None)
        d["kolejka"] = [x for x in d["kolejka"] if x.get("id") != ident]
        return w
    return _zmien(fn)


def przebiegi():
    with _lock:
        return list(_czytaj()["przebiegi"])


def dodaj_przebieg(watek, czat, wiadomosc, kto, tytul_watku):
    def fn(d):
        d["przebiegi"] = ([p for p in d["przebiegi"] if p.get("watek") != watek] +
                          [{"watek": watek, "czat": czat, "wiadomosc": wiadomosc, "kto": kto, "tytul": tytul_watku,
                            "start": rdzen.teraz(), "proby": 0}])[-MAX_PRZEBIEGI:]
    _zmien(fn)


def usun_przebieg(watek):
    _zmien(lambda d: d.__setitem__("przebiegi", [p for p in d["przebiegi"] if p.get("watek") != watek]))


def nieudana_wysylka(watek):
    """+1 próba wysłania odpowiedzi → liczba prób."""
    def fn(d):
        for p in d["przebiegi"]:
            if p.get("watek") == watek:
                p["proby"] = int(p.get("proby") or 0) + 1
                return p["proby"]
        return MAX_PROB_WYSYLKI
    return _zmien(fn)


def wynik_przebiegu(stan, wlasc, tytul_watku=None):
    """Tekst na Telegram po zakończonym przebiegu (stan z agent.stan_watku albo None)."""
    kogo = dopelniacz(wlasc)
    if not stan:
        return "Agent %s: wątek zniknął (usunięty albo panel zamknięty w trakcie) — odpowiedzi nie ma." % kogo
    odp = zwykly_tekst(stan.get("ostatnia_odpowiedz") or "")
    blad = str(stan.get("blad") or "").strip().split("\n")[0].strip()
    if odp:
        dop = "(odpowiedź ucięta — całość w panelu: zakładka Agent, wątek „%s”)" % (tytul_watku or "Telegram")
        tekst = "Agent %s:\n\n%s" % (kogo, odp)
        if blad:
            tekst += "\n\n(Uwaga: %s)" % blad
        return na_telefon(tekst, dopisek_uciecia=dop)
    if blad:
        return na_telefon("Agent %s nie skończył: %s" % (kogo, blad), limit=600)
    return ("Agent %s skończył bez odpowiedzi (może panel został zamknięty w trakcie). Sprawdź wątek w panelu, "
            "zakładka Agent." % kogo)
