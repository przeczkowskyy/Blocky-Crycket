#!/usr/bin/env python
"""Panel w chmurze (Cloudflare): nowy ekran pod stałym adresem, także gdy komputer z panelem jest wyłączony.

    python panel/narzedzia/chmura.py wdroz          # pliki + serwer + sekrety (wymaga `npx wrangler login`)
    python panel/narzedzia/chmura.py odswiez        # same pliki i serwer (szybciej, bez sekretów)
    python panel/narzedzia/chmura.py kody           # pokazuje osobiste kody wejścia Karola i Pawła (stałe)
    python panel/narzedzia/chmura.py kody --nowe    # losuje nowe kody; potem trzeba `wdroz`
    python panel/narzedzia/chmura.py skrzynka       # co czeka w skrzynce w chmurze (bez zapisywania)
    python panel/narzedzia/chmura.py obieg          # jedno odebranie skrzynki ręcznie (zwykle robi to panel co minutę)
    python panel/narzedzia/chmura.py lokalnie       # zmyślone sekrety do próby `npx wrangler dev --port 8799`

Kody i klucz skrzynki leżą w danych lokalnych panelu (poza repozytorium). Klucz ElevenLabs idzie z pliku .env prosto
do sekretu Cloudflare. Logika jest w `panel/bc/chmura.py`.
"""
import argparse
import io
import os
import sys

PANEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PANEL)
from bc import chmura as C  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description="Panel w chmurze (Cloudflare)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for nazwa in ("wdroz", "odswiez", "skrzynka", "obieg", "lokalnie"):
        sub.add_parser(nazwa)
    k = sub.add_parser("kody")
    k.add_argument("--nowe", action="store_true")
    a = ap.parse_args()
    try:
        if a.cmd == "wdroz":
            print(C.wdroz())
            print("Wdrożone:", C.adres())
            print("Kody wejścia pokaże polecenie: python panel/narzedzia/chmura.py kody")
        elif a.cmd == "odswiez":
            print(C.odswiez())
            print("Odświeżone:", C.adres())
        elif a.cmd == "kody":
            for imie, kod in C.kody(a.nowe).items():
                print("%s: %s" % (imie, kod))
            if a.nowe:
                print("Nowe kody zaczną działać po poleceniu „wdroz”.")
        elif a.cmd == "skrzynka":
            wpisy = C.skrzynka()
            print("W skrzynce czeka wpisów:", len(wpisy))
            for w in wpisy:
                print(" ", w.get("czas"), w.get("kto"), w.get("typ"), w.get("cel"))
        elif a.cmd == "obieg":
            print(C.obieg())
        elif a.cmd == "lokalnie":
            with io.open(os.path.join(C.KAT, ".dev.vars"), "w", encoding="utf-8", newline="\n") as f:
                f.write("KOD_KAROL=karol-proba\nKOD_PAWEL=pawel-proba\nKLUCZ_SKRZYNKI=skrzynka-proba\nELEVENLABS_API_KEY=sk_atrapa_do_proby_lokalnej\n")
            print("Zapisano zmyślone sekrety próby lokalnej. Start w folderze panel/chmura: npx wrangler d1 execute bc-panel-skrzynka --local --file schemat.sql, "
                  "potem npx wrangler dev --port 8799; kody: karol-proba, pawel-proba")
    except RuntimeError as e:
        sys.exit("Błąd: " + str(e))


if __name__ == "__main__":
    main()
