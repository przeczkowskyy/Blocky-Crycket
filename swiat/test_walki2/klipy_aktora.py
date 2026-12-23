#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Po zmianie ruchu potwora przelicza jego klipy do danych gry (Blender, bez Studia). Jedno polecenie dla każdej krainy.

    python -B swiat/test_walki2/klipy_aktora.py lesny_troll
    python -B swiat/test_walki2/klipy_aktora.py piaskowir

  Las, Bagno, Dżungla   model i klipy: swiat/postacie/<id>.py                    → swiat/test_walki2/dane/<id>.json
  Pustynia, Góry        klipy i CHWILE: swiat/<kraina>_potwory/klipy/<id>.py      → swiat/<kraina>_potwory/do_gry/dane/<id>.json
                        i wpisy walk krainy: swiat/<kraina>_pas_gra/generuj_dane.py (gdy pakiet jest)
Podgląd i testy czytają te pliki od razu. Do Studio wgrywa je dopiero wdroz_umiejetnosc.py --aktor <id> (Las, Bagno, Dżungla)
albo swiat/<kraina>_potwory/do_gry/wdroz.py klipy <id> i walka (Pustynia, Góry).
"""
import importlib
import os
import subprocess
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
for _s in (REPO, os.path.join(REPO, "tools"), os.path.join(REPO, "swiat", "postacie"), TU):
    if _s not in sys.path:
        sys.path.insert(0, _s)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ids = [x for x in sys.argv[1:] if not x.startswith("-")]
    if not ids:
        sys.exit(__doc__)
    t = time.time()
    kraina = {i: k for k in ("pustynia", "gory") for i in ids if os.path.isfile(os.path.join(REPO, "swiat", k + "_potwory", "klipy", i + ".py"))}
    zwykle = [i for i in ids if i not in kraina]
    brak = [i for i in zwykle if not os.path.isfile(os.path.join(REPO, "swiat", "postacie", i + ".py"))]
    if brak:
        sys.exit("nie znam potwora: " + ", ".join(brak))
    if zwykle:
        subprocess.run([sys.executable, "-B", os.path.join(TU, "aktorzy.py"), "--tylko", ",".join(zwykle)], check=True, cwd=REPO)
    for k in ("pustynia", "gory"):
        moje = [i for i in ids if kraina.get(i) == k]
        if not moje:
            continue
        importlib.import_module("swiat.%s_potwory.do_gry.wdroz" % k).licz_klipy(moje)
        gen = os.path.join(REPO, "swiat", k + "_pas_gra", "generuj_dane.py")
        if os.path.isfile(gen):
            subprocess.run([sys.executable, "-B", gen], check=True, cwd=REPO, stdout=subprocess.DEVNULL)
            print("  wpisy walk krainy: swiat/%s_pas_gra/zrodla (generuj_dane.py)" % k)
    print("gotowe w %.0f s — zobacz `git diff --stat`, potem podgląd: testy/podglad_umiejetnosci.py" % (time.time() - t))


if __name__ == "__main__":
    main()
