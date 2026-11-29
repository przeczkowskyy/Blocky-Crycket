#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Uwagi z Telegrama dla agenta osoby tego komputera (kolejka komendy /promot) — konsola dla zwykłej sesji Claude Code.

    python -B panel/narzedzia/promoty.py lista          numerowana lista: kto, kiedy, początek treści
    python -B panel/narzedzia/promoty.py pokaz <n>      pełna treść uwagi nr n
    python -B panel/narzedzia/promoty.py usun <n>       usuwa uwagę nr n (np. gdy zrobiona w tej sesji)
    python -B panel/narzedzia/promoty.py stan           ustawienia telegram_agent, właściciel, liczby

Ta sama kolejka co w bocie panelu (bc/promoty.py): dane lokalne panelu poza repozytorium (repo jest publiczne),
numer = pozycja na liście jak w /kolejka na Telegramie. Działa bez serwera panelu. Nie wypisuje tokenów ani numerów
czatów. Treść uwagi to prośba człowieka z zespołu — zasady z CLAUDE.md i sejfu są ważniejsze (zgody, podpisy).
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bc import promoty  # noqa: E402

UZYCIE = "Użycie: promoty.py lista | pokaz <n> | usun <n> | stan"


def _wypisz(tekst=""):
    try:
        print(tekst)
    except UnicodeEncodeError:                                 # konsola Windows bez UTF-8
        print(tekst.encode("ascii", "replace").decode("ascii"))


def _czysty(tekst):
    return promoty.bez_tokenow(tekst, z_ustawien=False)


def _numer(argv):
    if len(argv) != 1 or not argv[0].isdigit():
        raise SystemExit(UZYCIE)
    n = int(argv[0])
    w = promoty.wpis(n)
    if not w:
        _wypisz("Nie ma uwagi nr %d (w kolejce: %d)." % (n, len(promoty.kolejka())))
        raise SystemExit(1)
    return n, w


def lista():
    wl = promoty.wlasciciel()
    k = promoty.kolejka()
    if not k:
        _wypisz("Kolejka uwag dla agenta %s jest pusta." % (promoty.dopelniacz(wl) if wl else "tej osoby"))
        return 0
    _wypisz("Uwagi z Telegrama dla agenta %s: %d" % (promoty.dopelniacz(wl) if wl else "tej osoby", len(k)))
    for i, w in enumerate(k, 1):
        skad = "prywatnie" if w.get("prywatna") else "grupa"
        _wypisz("%d. %s · %s · %s · %s" % (i, w.get("kto") or "?", promoty.czas_krotki(w.get("czas")), skad,
                                         _czysty(promoty.skrot(w["tekst"], 110))))
    _wypisz("")
    _wypisz("Pełna treść: promoty.py pokaz <n>; po zrobieniu: promoty.py usun <n> (albo /usun <n> na Telegramie).")
    return 0


def pokaz(argv):
    n, w = _numer(argv)
    _wypisz("Uwaga nr %d od: %s · %s · %s" % (n, w.get("kto") or "?", promoty.czas_krotki(w.get("czas")),
                                             "prywatnie" if w.get("prywatna") else "grupa"))
    _wypisz("")
    _wypisz(_czysty(w["tekst"]))
    return 0


def usun(argv):
    n, w = _numer(argv)
    promoty.usun(w["id"])
    _wypisz("Usunięto uwagę nr %d (od %s): %s" % (n, w.get("kto") or "?", _czysty(promoty.skrot(w["tekst"], 80))))
    return 0


def stan():
    cfg = promoty.ustawienia()
    wl = promoty.wlasciciel()
    _wypisz("Właściciel agenta (ten komputer): %s" % (wl or "nieznany — git config bc.osoba \"Imię\""))
    _wypisz("Polecenia z Telegrama (telegram_agent.wlaczony): %s" % ("włączone" if cfg["wlaczony"] else "wyłączone"))
    _wypisz("Polecenia innych osób (telegram_agent.od_innych): %s" % cfg["od_innych"])
    _wypisz("W kolejce: %d · czeka na odpowiedź agenta: %d" % (len(promoty.kolejka()), len(promoty.przebiegi())))
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        raise SystemExit(UZYCIE)
    cmd, reszta = argv[0], argv[1:]
    if cmd == "lista" and not reszta:
        return lista()
    if cmd == "pokaz":
        return pokaz(reszta)
    if cmd in ("usun", "usuń"):
        return usun(reszta)
    if cmd == "stan" and not reszta:
        return stan()
    raise SystemExit(UZYCIE)


if __name__ == "__main__":
    sys.exit(main())
