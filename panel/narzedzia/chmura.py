#!/usr/bin/env python
"""Panel w chmurze (Cloudflare): podgląd nowego ekranu pod stałym adresem, także gdy komputer z panelem jest wyłączony.

    python panel/narzedzia/chmura.py przygotuj      # buduje pliki do pokazania (panel/chmura/publiczne, poza gitem)
    python panel/narzedzia/chmura.py lokalnie       # zapisuje ustawienia do próby na własnym komputerze (zmyślone sekrety)
    python panel/narzedzia/chmura.py wdroz          # przygotuj + wdrożenie + sekrety (wymaga `npx wrangler login`)
    python panel/narzedzia/chmura.py kod            # pokazuje kod dostępu dla zespołu (tylko w tym oknie)
    python panel/narzedzia/chmura.py kod --nowy     # losuje nowy kod; potem trzeba `wdroz`

Kod dostępu leży w danych lokalnych panelu (poza repozytorium). Klucz ElevenLabs idzie z pliku .env prosto do sekretu
Cloudflare — narzędzie nie wypisuje ani klucza, ani kodu (kod tylko na polecenie „kod”).
"""
import argparse
import io
import os
import secrets
import shutil
import subprocess
import sys

PANEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PANEL)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bc import przewodnik as P, rdzen  # noqa: E402
import eksport_v2  # noqa: E402

CHMURA = os.path.join(PANEL, "chmura")
PUBLICZNE = os.path.join(CHMURA, "publiczne")
PLIK_KODU = os.path.join(rdzen.RUNTIME, "chmura.json")
NPX = "npx.cmd" if os.name == "nt" else "npx"


def kod_dostepu(nowy=False):
    d = rdzen.czytaj_json(PLIK_KODU, {}) or {}
    if nowy or not d.get("kod"):
        d["kod"] = secrets.token_urlsafe(10)
        rdzen.zapisz_json(PLIK_KODU, d)
    return d["kod"]


def wrangler(argumenty, wejscie=None, czas=600):
    """Uruchamia wranglera w folderze chmury; zwraca (kod wyjścia, wyjście bez sekretów)."""
    r = subprocess.run([NPX, "-y", "wrangler@latest"] + argumenty, cwd=CHMURA, input=wejscie, capture_output=True, timeout=czas,
                       creationflags=0x08000000 if os.name == "nt" else 0)
    tekst = (r.stdout + r.stderr).decode("utf-8", "replace")
    for sekret in (P.klucz(), (rdzen.czytaj_json(PLIK_KODU, {}) or {}).get("kod")):
        if sekret:
            tekst = tekst.replace(sekret, "<ukryte>")
    return r.returncode, tekst


def cmd_przygotuj(a):
    w = eksport_v2.eksportuj(PUBLICZNE, chmura=True)
    print("Pliki do pokazania: %d, %.1f MB, zrzutów raportów: %d" % (w["pliki"], w["bajty"] / 1048576.0, w["zrzuty"]))
    return w


def cmd_lokalnie(a):
    with io.open(os.path.join(CHMURA, ".dev.vars"), "w", encoding="utf-8", newline="\n") as f:
        f.write("KOD_DOSTEPU=proba-lokalna\nELEVENLABS_API_KEY=sk_atrapa_do_proby_lokalnej\n")
    print("Zapisano ustawienia próby lokalnej (zmyślone sekrety). Start: npx wrangler dev --port 8799 w folderze panel/chmura; kod: proba-lokalna")


def cmd_kod(a):
    print("Kod dostępu do panelu w chmurze:", kod_dostepu(a.nowy))
    if a.nowy:
        print("Nowy kod zacznie działać po poleceniu „wdroz”.")


def cmd_wdroz(a):
    kod, tekst = wrangler(["whoami"], czas=180)
    if kod != 0 or "not authenticated" in tekst.lower():
        sys.exit("Ten komputer nie jest zalogowany do Cloudflare. Uruchom raz: npx wrangler login (jedno kliknięcie w przeglądarce), potem ponów.")
    if not P.klucz():
        sys.exit("Brak klucza ElevenLabs w pliku .env — przewodnik w chmurze by nie działał.")
    cmd_przygotuj(a)
    kod, tekst = wrangler(["deploy"])
    print(tekst[-1500:])
    if kod != 0:
        sys.exit("Wdrożenie się nie udało.")
    for nazwa, wartosc in (("KOD_DOSTEPU", kod_dostepu()), ("ELEVENLABS_API_KEY", P.klucz())):
        k, t = wrangler(["secret", "put", nazwa], wejscie=(wartosc + "\n").encode("utf-8"), czas=180)
        if k != 0:
            sys.exit("Nie udało się ustawić sekretu %s:\n%s" % (nazwa, t[-600:]))
        print("Sekret ustawiony:", nazwa)
    print("Gotowe. Kod dostępu dla zespołu pokaże polecenie: python panel/narzedzia/chmura.py kod")


def main():
    ap = argparse.ArgumentParser(description="Panel w chmurze (Cloudflare)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("przygotuj").set_defaults(f=cmd_przygotuj)
    sub.add_parser("lokalnie").set_defaults(f=cmd_lokalnie)
    sub.add_parser("wdroz").set_defaults(f=cmd_wdroz)
    k = sub.add_parser("kod")
    k.add_argument("--nowy", action="store_true")
    k.set_defaults(f=cmd_kod)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
