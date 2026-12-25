#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Zamek na wspólne narzędzia (jedno okno Studio, jeden Blender naraz).

python -B Crycket11/narzedzia/zamek.py wez studio|blender <KTO>     # czeka do 40 s; kod 3 = dalej zajęte
python -B Crycket11/narzedzia/zamek.py oddaj studio|blender <KTO>
python -B Crycket11/narzedzia/zamek.py kto
Zamek starszy niż 6 minut uznaje się za porzucony. Ponowne „wez” tej samej osoby go odnawia.
"""
import json, os, sys, tempfile, time
DOM = os.path.join(tempfile.gettempdir(), "crycket11_zamki")
WAZNY = 360


def czytaj(co):
    try:
        with open(os.path.join(DOM, co), encoding="utf-8") as f:
            d = json.load(f)
        return d if time.time() - d["t"] < WAZNY else None
    except (OSError, ValueError, KeyError):
        return None


def wez(co, kto):
    p = os.path.join(DOM, co)
    d = czytaj(co)
    if d and d["kto"] != kto:
        return False
    if os.path.exists(p):
        try:
            os.remove(p)
        except OSError:
            return False
    try:
        fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except OSError:
        return False
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump({"kto": kto, "t": time.time()}, f)
    return True


def main():
    a = sys.argv[1:]
    os.makedirs(DOM, exist_ok=True)
    if a[:1] == ["kto"]:
        for co in ("studio", "blender"):
            d = czytaj(co)
            print(co + ":", d["kto"] + " (%d s)" % (time.time() - d["t"]) if d else "wolne")
    elif len(a) == 3 and a[0] == "wez" and a[1] in ("studio", "blender"):
        kon = time.time() + 40
        while not wez(a[1], a[2]):
            if time.time() > kon:
                d = czytaj(a[1])
                print("zajęte:", a[1], "przez", d["kto"] if d else "?")
                sys.exit(3)
            time.sleep(1.5)
        print("masz:", a[1])
    elif len(a) == 3 and a[0] == "oddaj":
        d = czytaj(a[1])
        if d and d["kto"] == a[2]:
            os.remove(os.path.join(DOM, a[1]))
        print("oddane:", a[1])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
