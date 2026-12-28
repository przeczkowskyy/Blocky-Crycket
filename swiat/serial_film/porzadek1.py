# -*- coding: utf-8 -*-
"""Szuka kluczy animacji podanych nie po kolei w czasie, bez renderu (3–25 s na ujęcie). Taki klucz daje skok w jednej klatce.

    ODC=5 blender -b --factory-startup -t 1 --python swiat/serial_film/porzadek1.py -- <ujęcie>
Buduje ujęcie i podgląda każde wywołanie klucze(t, (chwila, wartość), …): wypisuje plik, wiersz i chwile, gdy następna jest wcześniejsza od poprzedniej.
Jedno ujęcie na jedno uruchomienie Blendera: materiały z poprzedniej sceny znikają razem z nią.
"""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = sys.argv[sys.argv.index("--") + 1:]
sys.argv = sys.argv[:sys.argv.index("--")] + ["--", A[0], "x", "--gest", "0.01"]
o = importlib.import_module("odcinek" + os.environ.get("ODC", "5"))
import film  # noqa: E402

oryg, zle = film.klucze, {}


def klucze(t, *k):
    if any(b[0] < a[0] - 1e-6 for a, b in zip(k, k[1:])):
        f = sys._getframe(1)
        zle.setdefault((os.path.basename(f.f_code.co_filename), f.f_lineno), [round(q[0], 2) for q in k])
    return oryg(t, *k)


for m in list(sys.modules.values()):                                      # każdy moduł ma własną nazwę `klucze`
    if getattr(m, "klucze", None) is oryg:
        m.klucze = klucze
nr = int(A[0])
nazwa, od, N = o.zakres(nr)[:3]
o.R.nowa_scena()
getattr(o, "u%d" % nr)(N, od)
print("PORZADEK ujęcie %d „%s”: %s" % (nr, nazwa, "%d miejsc nie po kolei" % len(zle) if zle else "klucze po kolei"))
for (p, w), k in sorted(zle.items()):
    print("   %s:%d  %s" % (p, w, k))
