#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kolejka do Play: czeka, aż Studio jest w Edit i nikt nie ma pracy „play-…”, rezerwuje, puszcza polecenie i zwalnia.

    python -B swiat/test_walki2/testy/kolejka_play.py --sesja las -- swiat/test_walki2/testy/film_umiejetnosci.py <folder> <wpisy…> --goraco

--sesja   krótka nazwa sesji: rezerwacja nazywa się play-<sesja> (tablica prac: panel/narzedzia/praca.py)
--limit   ile sekund najwyżej trwa polecenie (domyślnie 580); --czekaj: ile minut czekać na wolne Studio (domyślnie 25)
--studio  studio_id okna gry; potrzebne, gdy otwartych jest kilka okien Studio (samo polecenie dostaje je osobno)
Wpisy w jednym poleceniu dzielą jedno wejście do Play, więc lepiej nagrać kilka naraz niż wchodzić kilka razy.
Kod wyjścia: kod polecenia; 75 = Studio cały czas zajęte.
"""
import argparse
import json
import os
import random
import re
import subprocess
import sys
import time

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TU)))
PRACA = os.path.join(REPO, "panel", "narzedzia", "praca.py")
OSOBNO = {"creationflags": 0x08000000} if os.name == "nt" else {}


def wynik(*polecenie):
    r = subprocess.run([sys.executable, "-B", *polecenie], cwd=REPO, capture_output=True, env=dict(os.environ, PYTHONIOENCODING="utf-8"), **OSOBNO)
    return (r.stdout + r.stderr).decode("utf-8", "replace")


def wolne(id_pracy, studio=None):
    """Studio w Edit i żadnej innej pracy play-… w toku (praca po terminie dłużej niż 30 min nie blokuje)."""
    for w in wynik(PRACA, "lista").splitlines():
        if re.match(r"play-\S+\s+w toku", w) and not w.startswith(id_pracy + " "):
            po = re.search(r"po czasie o (?:(\d+) d )?(?:(\d+) h)?(?:\s*(\d+) min)?", w)
            if not po or int(po.group(1) or 0) * 1440 + int(po.group(2) or 0) * 60 + int(po.group(3) or 0) < 30:
                return False
    # dwa otwarte okna Studio (np. gra i plik szkiców): bez --studio odpowiedź to błąd, a kolejka czekałaby do końca limitu
    wskaz = ["--args", json.dumps({"studio_id": studio})] if studio else []
    return "Mode: Edit" in wynik(os.path.join("tools", "studio_mcp.py"), "call", "get_studio_state", *wskaz)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sesja", required=True)
    ap.add_argument("--limit", type=int, default=580)
    ap.add_argument("--czekaj", type=int, default=25)
    ap.add_argument("--studio", default=None, help="studio_id (wymagane, gdy otwartych jest kilka okien Studio)")
    ap.add_argument("polecenie", nargs=argparse.REMAINDER)
    a = ap.parse_args()
    pol = [x for i, x in enumerate(a.polecenie) if not (i == 0 and x == "--")]
    if not pol:
        ap.error("po „--” podaj skrypt Pythona z argumentami")
    id_pracy = "play-" + re.sub(r"[^a-z0-9-]", "-", a.sesja.lower())
    koniec = time.time() + a.czekaj * 60
    while time.time() < koniec:
        if wolne(id_pracy, a.studio):
            wynik(PRACA, "start", "--id", id_pracy, "--tytul", "Proba w Play", "--koniec", "+%dm" % (a.limit // 60 + 1), "--obszar", "studio:Play")
            try:
                time.sleep(2 + random.random() * 2)                   # dwie sesje naraz: ustępuje ta, która widzi drugą
                if wolne(id_pracy, a.studio):
                    print("START %s" % time.strftime("%H:%M:%S"), flush=True)
                    try:
                        kod = subprocess.run([sys.executable, "-B", *pol], cwd=REPO, timeout=a.limit).returncode
                    except subprocess.TimeoutExpired:
                        print("limit %d s — sprawdź, czy Studio wróciło do Edit" % a.limit)
                        kod = 1
                    print("KONIEC %s, kod %d" % (time.strftime("%H:%M:%S"), kod))
                    return kod
            finally:
                wynik(PRACA, "koniec", "--id", id_pracy)
        time.sleep(8 + random.random() * 5)
    print("Studio cały czas zajęte (%d min)" % a.czekaj)
    return 75


if __name__ == "__main__":
    sys.exit(main())
