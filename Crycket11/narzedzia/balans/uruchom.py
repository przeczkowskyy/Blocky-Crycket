#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Uruchamia poza Studio prawdziwe moduły gry (Katalog, Wzory, serwer) razem ze skryptem próby.

LUAU=<ścieżka do luau.exe> python -B Crycket11/narzedzia/balans/uruchom.py symulacja [ile_ziaren = 60] [godziny = 24] [tempo]   # „tempo”: bez porównania stylów
LUAU=<ścieżka do luau.exe> python -B Crycket11/narzedzia/balans/uruchom.py testy
"""
import os, subprocess, sys, tempfile
TU = os.path.dirname(os.path.abspath(__file__))
ZR = os.path.join(os.path.dirname(os.path.dirname(TU)), "zrodla")
MODULY = [("Crycket", "wspolne", ("Katalog", "Liczby", "Wzory")), ("Serwer", "serwer", ("Stan", "Akcje", "Zapis", "Publiczne"))]


def main():
    if len(sys.argv) < 2 or not os.environ.get("LUAU"):
        sys.exit(__doc__)
    cz = [open(os.path.join(TU, "atrapy.luau"), encoding="utf-8").read()]
    for drzewo, folder, nazwy in MODULY:
        for n in nazwy:
            kod = open(os.path.join(ZR, folder, n + ".luau"), encoding="utf-8").read()
            cz.append('MODUL("%s", "%s", function(script)\n%s\nend)' % (drzewo, n, kod))
    cz.append("local ARG = { %s }" % ", ".join('"%s"' % a for a in sys.argv[2:]))
    cz.append(open(os.path.join(TU, sys.argv[1] + ".luau"), encoding="utf-8").read())
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "calosc.luau")
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(cz))
        r = subprocess.run([os.environ["LUAU"], "-O2", p], capture_output=True, text=True, encoding="utf-8", timeout=110)
    print(r.stdout + r.stderr)
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
