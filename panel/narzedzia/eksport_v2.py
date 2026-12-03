# -*- coding: utf-8 -*-
"""Lekki eksport nowego ekranu panelu (Panel v2) — strona tylko do czytania, gotowa do wystawienia pod stałym adresem.

    python panel/narzedzia/eksport_v2.py --do <folder>

Pełne lustro (`python panel/serwer.py --eksport`) waży kilkaset MB, bo zawiera zakładkę Assety i zrzuty wszystkich
raportów. Ten eksport zostawia tylko to, czego potrzebuje nowy ekran (static/v2): stronę, jej styl i czcionki, dane
ośmiu tras i po jednym zrzucie raportów, które czekają na decyzję albo są najnowsze. Marketingu tu nie ma — dane klipów
leżą poza repozytorium.

Działa tak: robi zwykły eksport do katalogu tymczasowego (ten sam kod dba o to, żeby do lustra nie trafiło nic
prywatnego), a potem kopiuje z niego wybrane pliki. Strona główna folderu to nowy ekran; łącza do dotychczasowego
panelu są w nim ukryte (znacznik `window.BC_BEZ_STAREGO` w `tryb.js`).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
PANEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PANEL not in sys.path:
    sys.path.insert(0, PANEL)

from bc.statyczny import enc, klucz  # noqa: E402

HARMONOGRAM = "B&C/Produkcja/Harmonogram.md"
TRASY = ["/api/sejf/plan", "/api/raporty", "/api/prace", "/api/wytwornia", "/api/obecnosc", "/api/ja", "/api/konfiguracja",
         "/api/sejf/notatka?sciezka=" + enc(HARMONOGRAM)]
PLIKI_STRONY = ["v2.html", "tryb.js", os.path.join("wspolne", "api.js"), os.path.join("wspolne", "rozmowa.js")]
ILE_NAJNOWSZYCH = 8


def _kopiuj(zrodlo, cel):
    os.makedirs(os.path.dirname(cel), exist_ok=True)
    shutil.copyfile(zrodlo, cel)


def eksportuj(folder, pelne=None, chmura=False):
    """Zapisuje lekki eksport w `folder`. `pelne` = gotowe pełne lustro (do testów); bez niego powstaje tymczasowe.
    `chmura` = wersja dla panelu w chmurze: ekran pyta mały serwer o przewodnika głosowego (znacznik `window.BC_CHMURA`)."""
    tmp = None
    if pelne is None:
        tmp = tempfile.mkdtemp(prefix="bc_lustro_")
        r = subprocess.run([sys.executable, "-B", os.path.join(PANEL, "serwer.py"), "--eksport", tmp],
                           capture_output=True, timeout=1800, creationflags=0x08000000 if os.name == "nt" else 0)
        if r.returncode != 0:
            shutil.rmtree(tmp, ignore_errors=True)
            raise RuntimeError("Pełny eksport się nie udał:\n" + (r.stdout + r.stderr).decode("utf-8", "replace")[-2000:])
        pelne = tmp
    try:
        if os.path.isdir(folder):
            shutil.rmtree(folder)
        os.makedirs(folder)
        braki = []
        for p in PLIKI_STRONY:
            _kopiuj(os.path.join(pelne, p), os.path.join(folder, p))
        _kopiuj(os.path.join(pelne, "v2.html"), os.path.join(folder, "index.html"))     # strona główna = nowy ekran
        shutil.copytree(os.path.join(pelne, "v2"), os.path.join(folder, "v2"))
        with open(os.path.join(folder, "tryb.js"), "a", encoding="utf-8", newline="\n") as f:
            f.write("window.BC_BEZ_STAREGO = true;\n" + ("window.BC_CHMURA = true;\n" if chmura else ""))
        for t in TRASY:
            nazwa = klucz(t) + ".json"
            zrodlo = os.path.join(pelne, "dane", nazwa)
            if os.path.isfile(zrodlo):
                _kopiuj(zrodlo, os.path.join(folder, "dane", nazwa))
            else:
                braki.append(t)
        zrzuty = 0
        sciezka_raportow = os.path.join(folder, "dane", klucz("/api/raporty") + ".json")
        if os.path.isfile(sciezka_raportow):
            with open(sciezka_raportow, encoding="utf-8") as f:
                raporty = (json.load(f) or {}).get("raporty") or []
            raporty.sort(key=lambda r: r.get("czas") or "", reverse=True)
            for i, r in enumerate(raporty):
                czeka = r.get("status") == "czeka"
                if not (czeka or i < ILE_NAJNOWSZYCH):
                    continue
                # sprawa czekająca na decyzję: wszystkie zrzuty i filmy (ekran pokazuje je w karcie); pozostałe: pierwszy zrzut
                nazwy = list(r.get("zrzuty") or []) + list(r.get("filmy") or []) if czeka else list(r.get("zrzuty") or [])[:1]
                for nazwa in nazwy:
                    wzgl = os.path.join("api", "raporty", enc(r["id"]), "plik", enc(nazwa))
                    if os.path.isfile(os.path.join(pelne, wzgl)):
                        _kopiuj(os.path.join(pelne, wzgl), os.path.join(folder, wzgl))
                        zrzuty += 1
        pliki, bajty = 0, 0
        for korzen, _, nazwy in os.walk(folder):
            for n in nazwy:
                pliki += 1
                bajty += os.path.getsize(os.path.join(korzen, n))
        return {"folder": folder, "pliki": pliki, "bajty": bajty, "zrzuty": zrzuty, "braki": braki}
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description="Lekki eksport nowego ekranu panelu (tylko do czytania).")
    ap.add_argument("--do", required=True, help="folder wyjściowy (poza repozytorium albo ignorowany przez git)")
    ap.add_argument("--chmura", action="store_true", help="wersja dla panelu w chmurze (z przewodnikiem głosowym)")
    a = ap.parse_args()
    w = eksportuj(os.path.abspath(a.do), chmura=a.chmura)
    print("Lekki eksport: %d plików, %.1f MB, zrzutów raportów: %d -> %s" % (w["pliki"], w["bajty"] / 1048576.0, w["zrzuty"], w["folder"]))
    if w["braki"]:
        print("Brak danych tras (pokoje pokażą stan pusty): " + ", ".join(w["braki"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
