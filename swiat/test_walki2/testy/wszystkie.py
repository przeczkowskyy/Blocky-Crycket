#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wszystkie testy walki bez Studio naraz, w częściach (ok. 1 min zamiast 5). Wypisuje jedną linię na część i błędy.

    python -B swiat/test_walki2/testy/wszystkie.py            # wszystko, 6 procesów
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
CZESCI = ["test_odtwarzacza.py Dzienniki", EF + "test_8_pociski_i_ozdoby_scenek TestEfektow.test_8b_pozegnanie_stanow"] + [EF + "test_7%s_scenki" % x for x in "abcd"] + [
    EF + "test_2_efekty_chwilowe_przy_kazdym_tempie TestEfektow.test_2b_rozblyski_zwyklego_ciosu",
    " TestEfektow.".join([EF[:-1].rsplit(" ", 1)[0]] + ["test_1_modul_i_rejestry", "test_3_ozdoby_statusow", "test_4_koszt_efektow_dzungli", "test_4b_dawne_efekty_bez_zmian",
                                                         "test_5_pominiecie_walki_nie_zostawia_niczego", "test_6_pula_iskier_nie_rosnie"]),
    "test_odtwarzacza.py Pokrycie Odpornosc Pomijanie TempoZapisane Skladnia", "test_aktorow.py",
    "test_dymkow.py Dymki.test_muchomornik_x1 Dymki.test_cierniowy_wilk_x4", "test_dymkow.py Dymki.test_cierniowy_wilk_x1 Dymki.test_muchomornik_x4",
    "test_przenikania.py LustroGry Miara Kamera.test_final_obrot_do_kamery"]
# najdłuższe części idą pierwsze; pomiar przenikania w kawałkach po co czwartym aktorze
CZESCI = ["BC_CZESC=%d/3 " % i + CZESCI[0] for i in (1, 2, 3)] + ["test_przenikania.py Kamera.test_bron_nie_zaslania_twarzy_z_przodu", CZESCI[-1]] \
    + ["BC_CZESC=%d/4 test_przenikania.py Klipy Skret" % i for i in (1, 2, 3, 4)] + CZESCI[1:-1]


def rob(c):
    t, s = time.time(), c.split()
    env = dict(os.environ, PYTHONIOENCODING="utf-8", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
    while "=" in s[0]:
        env.update([s.pop(0).split("=", 1)])
    r = subprocess.run([sys.executable, "-B", os.path.join(TU, s[0])] + s[1:], capture_output=True, env=env)
    o = (r.stdout + r.stderr).decode("utf-8", "replace")
    n = re.search(r"Ran (\d+) test", o)
    return c, r.returncode, time.time() - t, int(n.group(1)) if n else 0, o


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--naraz", type=int, default=6)
    a = ap.parse_args()
    t, zle, ile, byly = time.time(), 0, 0, set()
    with ThreadPoolExecutor(a.naraz) as e:
        for c, kod, s, n, o in e.map(rob, CZESCI):
            ile += n
            print("%-5s %3.0f s  %2d testów  %s" % ("ok" if kod == 0 and n else "ŹLE", s, n, c.replace("TestEfektow.", "")[:110]), flush=True)
            if kod or not n:
                zle += 1
                # pierwszy błąd: nazwa testu i końcówka śladu; ten sam w kilku częściach tylko raz
                i = min([o.find(x) for x in ("\nFAIL:", "\nERROR:") if x in o] or [max(0, len(o) - 1500)])
                blad = o[i:].split("\n======")[0].split("\n\nRan ")[0].strip().splitlines()
                if blad and blad[-1].startswith("-----"):
                    blad = blad[:-2]
                if tuple(blad[-1:]) not in byly:
                    byly.add(tuple(blad[-1:]))
                    print("\n".join(x[:300] for x in (blad if len(blad) < 14 else blad[:1] + ["  …"] + blad[-11:])))
    print("%s: %d testów, %.0f s" % ("BŁĘDY w %d częściach" % zle if zle else "wszystko dobrze", ile, time.time() - t))
    return 1 if zle else 0


if __name__ == "__main__":
    sys.exit(main())
