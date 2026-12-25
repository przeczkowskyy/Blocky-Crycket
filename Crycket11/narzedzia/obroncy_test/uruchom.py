#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mierzy poza Studio, jak często obrońcy odbierają piłkę (prawdziwa logika z zrodla/klient/Obroncy.luau, droga i buty z Katalog.luau).

LUAU=<ścieżka do luau.exe> python -B Crycket11/narzedzia/obroncy_test/uruchom.py [ile_prób]
"""
import os, subprocess, sys, tempfile
sys.stdout.reconfigure(encoding="utf-8")
TU = os.path.dirname(os.path.abspath(__file__))
ZR = os.path.join(os.path.dirname(os.path.dirname(TU)), "zrodla")


def main():
    if not os.environ.get("LUAU"):
        sys.exit(__doc__)
    cz = ["local Color3 = { fromRGB = function() return 0 end, fromHex = function() return 0 end, new = function() return 0 end }"]  # Katalog trzyma barwy, tu niepotrzebne
    for nazwa, plik in (("O", ("klient", "Obroncy.luau")), ("K", ("wspolne", "Katalog.luau"))):
        with open(os.path.join(ZR, *plik), encoding="utf-8") as f:
            cz.append("local %s = (function()\n%s\nend)()" % (nazwa, "\n".join(l for l in f.read().split("\n") if not l.startswith("--!"))))
    cz.append("local ILE = %d" % int(sys.argv[1] if len(sys.argv) > 1 else 200))
    with open(os.path.join(TU, "gracz.luau"), encoding="utf-8") as f:
        cz.append(f.read())
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "calosc.luau")
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(cz))
        r = subprocess.run([os.environ["LUAU"], "-O2", p], capture_output=True, text=True, encoding="utf-8", timeout=110)
    print(r.stdout + r.stderr)
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
