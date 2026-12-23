#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wszystkie testy walki bez Studio naraz, w częściach (ok. 2 min zamiast 5). Wypisuje jedną linię na część i błędy.

    python -B swiat/test_walki2/testy/wszystkie.py            # wszystko, 4 procesy
    python -B swiat/test_walki2/testy/wszystkie.py --naraz 2  # gdy inne sesje też liczą
Cudzy niedokończony plik scenki oblewa testy? BC_SCENKI_POMIN=ScenkaX python -B … (scenki.py).
"""
import argparse
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

TU = os.path.dirname(os.path.abspath(__file__))
EF = "test_efektow.py TestEfektow."
CZESCI = ["test_odtwarzacza.py Dzienniki", EF + "test_8_pociski_i_ozdoby_scenek"] + [EF + "test_7%s_scenki" % x for x in "abcd"] + [
    EF + "test_2_efekty_chwilowe_przy_kazdym_tempie",
    " TestEfektow.".join([EF[:-1].rsplit(" ", 1)[0]] + ["test_1_modul_i_rejestry", "test_3_ozdoby_statusow", "test_4_koszt_efektow_dzungli", "test_4b_dawne_efekty_bez_zmian",
                                                         "test_5_pominiecie_walki_nie_zostawia_niczego", "test_6_pula_iskier_nie_rosnie"]),
    "test_odtwarzacza.py Pokrycie Odpornosc Pomijanie TempoZapisane Skladnia", "test_aktorow.py", "test_przenikania.py"]


def rob(c):
    t = time.time()
    r = subprocess.run([sys.executable, "-B", os.path.join(TU, c.split()[0])] + c.split()[1:], capture_output=True, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    o = (r.stdout + r.stderr).decode("utf-8", "replace")
    n = re.search(r"Ran (\d+) test", o)
    return c, r.returncode, time.time() - t, int(n.group(1)) if n else 0, o


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--naraz", type=int, default=4)
    a = ap.parse_args()
    t, zle, ile = time.time(), 0, 0
    with ThreadPoolExecutor(a.naraz) as e:
        for c, kod, s, n, o in e.map(rob, CZESCI):
            ile += n
            print("%-5s %3.0f s  %2d testów  %s" % ("ok" if kod == 0 and n else "ŹLE", s, n, c.replace("TestEfektow.", "")[:110]), flush=True)
            if kod or not n:
                zle += 1
                i = min([o.find(x) for x in ("\nFAIL:", "\nERROR:") if x in o] or [max(0, len(o) - 1500)])
                print(o[i:i + 3000])
    print("%s: %d testów, %.0f s" % ("BŁĘDY w %d częściach" % zle if zle else "wszystko dobrze", ile, time.time() - t))
    return 1 if zle else 0


if __name__ == "__main__":
    sys.exit(main())
