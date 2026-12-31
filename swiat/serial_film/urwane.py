#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Szuka w ścieżce odcinka kwestii urwanych w pół słowa i dźwięków, które kończą się przed swoim czasem.

    ODC=6 python -B swiat/serial_film/urwane.py [--wolno c07]        # czyta <marketing>/scenariusze/s1e6_sciezka.json (robi go dzwiek6.py)

Powstał 31.12.2026: generator uciął babci ostatnie słowo odcinka 6 na pełnej głośności, a wiatr skończył się sekundę przed ujęciem. Rozpoznanie
mowy tego nie wyłapuje (domyśla się słowa z początku), pomiar tak. Kod 1 = coś jest do sprawdzenia; --wolno: kwestie urwane celowo.
"""
import json
import os
import subprocess
import sys

import numpy as np

M = os.path.join(os.environ["LOCALAPPDATA"], "BlockyCrycket", "marketing")
SR, H = 48000, 480                                                                          # ramka 10 ms


def wczytaj(plik):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(M, *plik.split("/")), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32)


def koniec_db(x):
    """Głośność 50–90 ms przed końcem względem najgłośniejszej ramki: sam zanik montażowy trwa krócej, więc urwane słowo jest tu wciąż głośne."""
    n = len(x) // H
    e = 20 * np.log10(np.sqrt((x[len(x) - n * H:].reshape(n, H) ** 2).mean(1)) + 1e-7)
    return float(e[-9:-5].mean() - e.max())


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    A = sys.argv[1:]
    wolno = set(A[A.index("--wolno") + 1].split(",")) if "--wolno" in A else {"c07"}
    with open(os.path.join(M, "scenariusze", "s1e%s_sciezka.json" % os.environ.get("ODC", "6")), encoding="utf-8") as f:
        P = json.load(f)
    zle, dl = 0, {}
    for s in P["sciezki"]:
        x = dl.setdefault(s["plik"], None)
        if x is None:
            x = dl[s["plik"]] = wczytaj(s["plik"])
        nazwa = os.path.splitext(os.path.basename(s["plik"]))[0]
        if s["grupa"] == "lektor":
            k = koniec_db(x)
            zly = k > -14
            print("%-10s start %6.2f  koniec %6.2f  przed końcem %4.0f dB  %s" % (nazwa, s["start"], s["start"] + len(x) / SR, k, "" if not zly else "celowo" if nazwa in wolno else "URWANE?"))
            zle += zly and nazwa not in wolno
        elif "czas" in s and s["czas"] > len(x) / SR - s.get("od", 0) + 0.05:
            st = s["start"][0] if isinstance(s["start"], list) else s["start"]
            print("%-10s start %6.2f  ZA KRÓTKI: ma trwać %.2f s, dźwięku jest %.2f s" % (nazwa, st, s["czas"], len(x) / SR - s.get("od", 0)))
            zle += 1
    print("do sprawdzenia: %d" % zle)
    return 1 if zle else 0


if __name__ == "__main__":
    sys.exit(main())
