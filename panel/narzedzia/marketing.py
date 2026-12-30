#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Studio marketingowe z terminala — kolejka klipów zakładki Marketing (bc/marketing.py). Działa bez serwera panelu.

    python panel/narzedzia/marketing.py katalog                     # ścieżka katalogu mediów (tworzy podkatalogi)
    python panel/narzedzia/marketing.py dodaj --tytul "Brama pęka" --scenariusz scen.json \\
        --opis "He was NOT ready…" --hashtagi "#roblox #robloxgame" --termin "2026-12-03 18:00" \\
        [--platformy tiktok,instagram] [--tiktok-tryb auto|szkic --tiktok-dzwiek "nazwa dźwięku"] \\
        [--postac mila] [--koszt 12] [--pomysl "dlaczego ten klip"] [--bez-montazu]
    python panel/narzedzia/marketing.py lista [--json]
    python panel/narzedzia/marketing.py pokaz <id>
    python panel/narzedzia/marketing.py montuj <id>                 # ponowny montaż (np. po zmianie scenariusza)
    python panel/narzedzia/marketing.py koszt --kredyty 12 --co "reakcja: szok" [--klip <id>]   # kod 3 = ponad limit
    python panel/narzedzia/marketing.py budzet
    python panel/narzedzia/marketing.py plan --tytul "Day 3" --tor "Zmieniam cię w kota" --termin "2026-12-31 17:00" \\
        [--czeka-na "nicki"] [--dzwiek-instagram "…"] [--komentarz "…"]   # nowy wpis w harmonogramie postów
    python panel/narzedzia/marketing.py plan <id> --etap "Nagrywam scenę" --koniec 16:40 [--praca <id z praca.py>]
    python panel/narzedzia/marketing.py plan <id> --plik film.mp4 --miniatura okladka.jpg [--bez-muzyki film2.mp4]
    python panel/narzedzia/marketing.py opublikowany <id> --platforma tiktok --link … [--kiedy "2026-12-29 16:54"]
    python panel/narzedzia/marketing.py konta                       # konta podłączone w Postiz
    python panel/narzedzia/marketing.py statusy                     # stany postów i statystyki z Postiz

Klip po montażu ma stan „czeka na akceptację” — publikuje człowiek kliknięciem „Akceptuję” w zakładce Marketing.
Ścieżki w scenariuszu: względne od katalogu marketingu (poza repozytorium). Opis do `tools/marketing/montaz.py`.
"""
import argparse
import contextlib
import json
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bc import marketing, postiz, rdzen  # noqa: E402
from bc.rdzen import BladHTTP  # noqa: E402

_log_oryginalny = rdzen.log


def _log_na_stderr(*czesci):
    with contextlib.redirect_stdout(sys.stderr):
        _log_oryginalny(*czesci)


rdzen.log = _log_na_stderr


def _wypisz(t=""):
    print(t, flush=True)


def _linia(k):
    wyniki = ""
    for p, m in (k.get("wyniki") or {}).items():
        wid = next((v for kk, v in m.items() if kk.lower() in ("views", "impressions", "plays", "video views")), None)
        if wid is not None:
            wyniki += " %s:%s" % (p, int(wid) if isinstance(wid, float) else wid)
    return "%-34s %-20s %-17s %s%s" % (k["id"], marketing.STANY.get(k.get("stan"), k.get("stan")),
                                       (k.get("termin") or "")[:16].replace("T", " "), k.get("tytul", ""), wyniki)


def _plan(a):
    """Zakłada albo zmienia wpis harmonogramu; `--etap/--koniec/--praca` = produkcja, `--plik` = film gotowy."""
    dane = {pole: getattr(a, pole) for pole in marketing.POLA_PLANU}
    if a.id is None:
        if not a.tytul:
            raise BladHTTP(400, "Nowy wpis wymaga --tytul")
        k = marketing.nowy_klip(dict(dane, tytul=a.tytul, stan="pomysl", platformy=a.platformy, pomysl=a.pomysl,
                                     termin=None if a.termin == "brak" else a.termin, format="plan",
                                     opis_tiktok=a.opis_tiktok, opis_instagram=a.opis_instagram, ai=a.ai == "tak"))
    else:
        k = marketing.czytaj(a.id)
        marketing.ustaw_pola_planu(k, dane)
        for pole, maks in (("tytul", 120), ("pomysl", 600), ("opis_tiktok", 2000), ("opis_instagram", 2000)):
            if getattr(a, pole) is not None:
                k[pole] = marketing._tekst(getattr(a, pole), maks)
        if a.termin is not None:
            k["termin"] = None if a.termin == "brak" else marketing._termin(a.termin)
        if a.platformy is not None:
            k["platformy"] = marketing._platformy(a.platformy)
        if a.ai is not None and not k.get("postac"):
            k["ai"] = a.ai == "tak"
        k = marketing.zapisz(k)
    if a.etap is not None or a.koniec is not None or a.praca is not None:
        k = marketing.ustaw_produkcje(k["id"], a.etap, a.koniec, a.praca)
    if a.plik:
        k = marketing.podepnij_film(k["id"], a.plik, a.miniatura, a.bez_muzyki)
    return k


def main():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Kolejka klipów studia marketingowego (zakładka Marketing).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("katalog")
    d = sub.add_parser("dodaj")
    d.add_argument("--tytul", required=True)
    d.add_argument("--scenariusz", required=True, help="plik JSON scenariusza montażu")
    d.add_argument("--opis", default="")
    d.add_argument("--opis-tiktok", default="", help="osobny opis na TikToka (krótki, słowo kluczowe na początku)")
    d.add_argument("--opis-instagram", default="", help="osobny opis na Instagram (hak w pierwszych 125 znakach)")
    d.add_argument("--hashtagi", default="")
    d.add_argument("--termin", default=None, help="RRRR-MM-DD GG:MM (czas lokalny)")
    d.add_argument("--platformy", default="tiktok,instagram")
    d.add_argument("--tiktok-tryb", choices=("auto", "szkic"), default="auto")
    d.add_argument("--tiktok-dzwiek", default="")
    d.add_argument("--postac", default=None, help="id postaci AI (wtedy etykieta AI jest zawsze włączona)")
    d.add_argument("--ai", action="store_true", help="etykieta AI także bez postaci")
    d.add_argument("--koszt", type=float, default=0.0, help="kredyty Higgsfield wydane na ten klip (zapis w budżecie)")
    d.add_argument("--pomysl", default="")
    d.add_argument("--format", default="")
    d.add_argument("--bez-montazu", action="store_true")
    li = sub.add_parser("lista")
    li.add_argument("--json", action="store_true")
    po = sub.add_parser("pokaz")
    po.add_argument("id")
    mo = sub.add_parser("montuj")
    mo.add_argument("id")
    ko = sub.add_parser("koszt")
    ko.add_argument("--kredyty", type=float, required=True)
    ko.add_argument("--co", required=True)
    ko.add_argument("--klip", default=None)
    sub.add_parser("budzet")
    pa = sub.add_parser("paczka", help="paczka do ręcznego wgrania: plik, opisy i kroki w jednym folderze")
    pa.add_argument("id")
    wy = sub.add_parser("wyniki", help="wpisz liczby z aplikacji (bez Postiz)")
    wy.add_argument("id")
    wy.add_argument("--platforma", required=True, choices=marketing.PLATFORMY)
    for pole in marketing.WYNIKI_POLA:
        wy.add_argument("--" + pole, type=float, default=None)
    op = sub.add_parser("opublikowany", help="oznacz klip jako wgrany ręcznie")
    op.add_argument("id")
    op.add_argument("--platforma", required=True, choices=marketing.PLATFORMY)
    op.add_argument("--link", default="")
    op.add_argument("--kiedy", default=None, help="prawdziwa data publikacji RRRR-MM-DD GG:MM (domyślnie teraz)")
    pl = sub.add_parser("plan", help="wpis w harmonogramie postów: bez id = nowy, z id = zmiana (zakładka Marketing)")
    pl.add_argument("id", nargs="?", default=None)
    pl.add_argument("--tytul", default=None)
    pl.add_argument("--tor", default=None, help="seria, np. „Zmieniam cię w kota”")
    pl.add_argument("--termin", default=None, help="RRRR-MM-DD GG:MM; „brak” kasuje termin")
    pl.add_argument("--platformy", default=None)
    pl.add_argument("--pomysl", default=None, help="jedno zdanie: co widać w filmie i dlaczego teraz")
    pl.add_argument("--opis-tiktok", default=None)
    pl.add_argument("--opis-instagram", default=None)
    pl.add_argument("--komentarz", default=None, help="komentarz do przypięcia pod postem")
    pl.add_argument("--dzwiek-instagram", default=None, help="co zrobić z dźwiękiem na Instagramie")
    pl.add_argument("--okladka", default=None, help="klatka okładki, np. „3,2 s (kot z pizzą)”")
    pl.add_argument("--rada", default=None, help="wskazówka przy poście")
    pl.add_argument("--czeka-na", default=None, help="na co czekamy (np. „nicki do 23:00”); pusty tekst kasuje")
    pl.add_argument("--etap", default=None, help="film powstaje: co się teraz robi")
    pl.add_argument("--koniec", default=None, help="szacowany koniec produkcji: 16:40, +2h, 2026-12-31T14:00")
    pl.add_argument("--praca", default=None, help="id pracy z praca.py — etap i koniec czytają się z niej na żywo")
    pl.add_argument("--plik", default=None, help="gotowy film; kopiuje się do folderu marketingu i zamyka produkcję")
    pl.add_argument("--miniatura", default=None)
    pl.add_argument("--bez-muzyki", default=None, help="druga wersja filmu, bez muzyki w pliku")
    pl.add_argument("--ai", choices=("tak", "nie"), default=None, help="etykieta AI platformy")
    sub.add_parser("konta")
    sub.add_parser("statusy")
    a = ap.parse_args()

    try:
        if a.cmd == "katalog":
            _wypisz(marketing.przygotuj_katalogi())
        elif a.cmd == "dodaj":
            sciezka = a.scenariusz if os.path.isabs(a.scenariusz) else (
                a.scenariusz if os.path.exists(a.scenariusz) else os.path.join(marketing.katalog(), a.scenariusz))
            with open(sciezka, encoding="utf-8-sig") as f:
                scen = json.load(f)
            k = marketing.nowy_klip({"tytul": a.tytul, "scenariusz": scen, "opis": a.opis, "hashtagi": a.hashtagi,
                                     "opis_tiktok": a.opis_tiktok, "opis_instagram": a.opis_instagram,
                                     "termin": a.termin, "platformy": a.platformy, "tiktok_tryb": a.tiktok_tryb,
                                     "tiktok_dzwiek": a.tiktok_dzwiek, "postac": a.postac, "ai": a.ai,
                                     "koszt_kredytow": a.koszt, "pomysl": a.pomysl, "format": a.format})
            if a.koszt:
                b = marketing.dodaj_koszt(a.koszt, "klip: " + a.tytul, k["id"])
                _wypisz("budżet tygodnia: %.1f / %.0f kr." % (b["wydane"], b["limit"]))
            if not a.bez_montazu:
                k = marketing._montuj_teraz(k["id"])
                m = k.get("montaz") or {}
                if m.get("stan") != "gotowy":
                    _wypisz("MONTAŻ NIE WYSZEDŁ: %s" % m.get("komunikat"))
                    _wypisz(k["id"])
                    return 2
            _wypisz(_linia(k))
            if k.get("wideo"):
                _wypisz(marketing.w_mediach(k["wideo"]))
        elif a.cmd == "plan":
            _wypisz(_linia(_plan(a)))
        elif a.cmd == "lista":
            klipy = marketing.lista()
            if a.json:
                _wypisz(json.dumps([marketing.skrot(k) for k in klipy], ensure_ascii=False, indent=1))
            else:
                for k in klipy:
                    _wypisz(_linia(k))
                if not klipy:
                    _wypisz("(kolejka pusta)")
        elif a.cmd == "pokaz":
            k = marketing.czytaj(a.id)
            _wypisz(json.dumps(marketing._pelny(k), ensure_ascii=False, indent=1))
        elif a.cmd == "montuj":
            k = marketing._montuj_teraz(marketing.sprawdz_id(a.id))
            _wypisz(_linia(k))
            if (k.get("montaz") or {}).get("stan") != "gotowy":
                _wypisz("MONTAŻ NIE WYSZEDŁ: %s" % (k.get("montaz") or {}).get("komunikat"))
                return 2
        elif a.cmd == "koszt":
            b = marketing.dodaj_koszt(a.kredyty, a.co, a.klip)
            _wypisz("budżet tygodnia: %.1f / %.0f kr. (zostało %.1f)" % (b["wydane"], b["limit"], b["zostalo"]))
            if b["wydane"] > b["limit"]:
                _wypisz("PONAD LIMIT — dalsze obrazy i wideo tylko po zgodzie Karola")
                return 3
        elif a.cmd == "paczka":
            import shutil
            k = marketing.czytaj(a.id)
            pk = marketing.paczka_reczna(k)
            zr = marketing.w_mediach(k.get("wideo"))
            if not zr or not os.path.isfile(zr):
                _wypisz("BŁĄD: klip nie ma zmontowanego pliku")
                return 2
            nazwa = "".join(ch if ch.isalnum() else "_" for ch in (k.get("tytul") or "klip").encode("ascii", "ignore").decode()).strip("_")[:50] or "klip"
            kat = os.path.join(marketing.katalog(), "do_wgrania", "%s_%s" % (k["id"][5:13], nazwa))
            os.makedirs(kat, exist_ok=True)
            shutil.copyfile(zr, os.path.join(kat, nazwa + os.path.splitext(zr)[1]))
            for p, dane in pk["platformy"].items():
                with open(os.path.join(kat, "opis_%s.txt" % p), "w", encoding="utf-8") as f:
                    f.write(dane["opis"] + "\n")
                with open(os.path.join(kat, "kroki_%s.txt" % p), "w", encoding="utf-8") as f:
                    f.write("\n".join("%d. %s" % (i + 1, kr) for i, kr in enumerate(dane["kroki"])) + "\n")
            _wypisz(kat)
        elif a.cmd == "wyniki":
            liczby = {pole: getattr(a, pole) for pole in marketing.WYNIKI_POLA if getattr(a, pole) is not None}
            k = marketing.zapisz_wyniki_recznie(a.id, a.platforma, liczby, "Claude Code")
            _wypisz(_linia(k))
        elif a.cmd == "opublikowany":
            k = marketing.oznacz_opublikowany_recznie(a.id, a.platforma, a.link, "Claude Code", a.kiedy)
            _wypisz(_linia(k))
        elif a.cmd == "budzet":
            b = marketing.budzet()
            _wypisz("tydzień od %s: wydane %.1f z %.0f kr., zostało %.1f" % (b["od"][:10], b["wydane"], b["limit"], b["zostalo"]))
            for w in b["wpisy"]:
                _wypisz("  %s  %6.1f  %s" % (w["kiedy"][:16].replace("T", " "), w["kredyty"], w["co"]))
        elif a.cmd == "konta":
            for k in postiz.konta():
                _wypisz("%-28s %-22s %s%s" % (k["id"], k["typ"], k["nazwa"], " (wyłączone)" if k["wylaczone"] else ""))
        elif a.cmd == "statusy":
            _wypisz("zmienione klipy: %d" % marketing.odswiez_statusy())
            for k in marketing.lista():
                if k.get("stan") in ("zaplanowany", "opublikowany", "blad"):
                    _wypisz(_linia(k))
    except BladHTTP as e:
        _wypisz("BŁĄD: %s" % e.komunikat)
        return 1
    except postiz.BladPostiz as e:
        _wypisz("BŁĄD Postiz: %s" % e.komunikat)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
