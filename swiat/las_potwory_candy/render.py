# -*- coding: utf-8 -*-
"""Rendery i plansze potworów Lasu w stylu Candy (Blender bez okna, 0 kredytów).

    python -B swiat/las_potwory_candy/render.py robocze [lesny_troll,muchomornik]   # szybki podgląd obok obecnego
    python -B swiat/las_potwory_candy/render.py plansze                             # trzy plansze do podglad/
    python -B swiat/las_potwory_candy/render.py skladaj                             # plansze z gotowych renderów
    python -B swiat/las_potwory_candy/render.py kontrola                            # przenikanie w klipach i kontrast z trawą

Rendery pośrednie idą do folderu tymczasowego (zmienna LAS_CANDY_TMP albo systemowy temp).
"""
import glob
import importlib
import json
import os
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, REPO)
TMP = os.environ.get("LAS_CANDY_TMP") or os.path.join(tempfile.gettempdir(), "las_potwory_candy")
LAS = ["lesny_slime", "muchomornik", "cierniowy_wilk", "lesny_troll", "straznik_gaju"]
SZCZYT = {"lesny_slime": 13, "muchomornik": 9, "cierniowy_wilk": 10, "lesny_troll": 16, "straznik_gaju": 17}   # klatka klipu „atak” na planszy
TRAFIENIE = {"lesny_slime": 13, "muchomornik": 12, "cierniowy_wilk": 13}          # wstawka z boku: klatka trafienia
MRUG = {}                                                      # klatka idle z zamkniętymi oczami (liczona z klucza kości Powieki)


def model(n):
    """„stary:<id>” = obecny potwór Lasu, <id> = nowa wersja, reszta = modele z render.py Pustyni."""
    stary = n.startswith("stary:")
    n = n.split(":")[-1]
    if n not in LAS:
        from swiat.pustynia_potwory import render as pustynia
        return pustynia.model(n)
    p = importlib.import_module(("swiat.postacie." if stary else "swiat.las_potwory_candy.") + n).zbuduj()
    b, u = p.sprawdz()
    if b:
        raise SystemExit("\n".join(b))
    for kl in p.klipy:
        if kl.nazwa == "idle" and ("Powieki", "przes") in kl.kanaly:
            k = kl.kanaly[("Powieki", "przes")]
            MRUG[n] = max(k, key=lambda f: sum(abs(v) for v in k[f][:3]))
    MRUG.setdefault(n, 0)
    if not stary:
        print("\n".join("   %s: %s" % (n, x) for x in u if "klip " not in x))
    return p.json()


def blender(zad):
    os.makedirs(TMP, exist_ok=True)
    pj = os.path.join(TMP, "zadanie.json")
    with open(pj, "w", encoding="utf-8") as f:
        json.dump(zad, f)
    exe = sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender *\blender.exe"))[-1]
    r = subprocess.run([exe, "-b", "--factory-startup", "--python-exit-code", "1", "--python", os.path.join(TU, "render_blender.py"), "--", pj, TMP],
                       capture_output=True, timeout=1500)
    t = (r.stdout + r.stderr).decode("utf-8", "replace")
    print("\n".join(x for x in t.splitlines() if x.startswith("R |")))
    if r.returncode:
        print(t[-3500:])
        raise SystemExit(1)


def main():
    tryb = sys.argv[1] if len(sys.argv) > 1 else "plansze"
    ids = sys.argv[2].split(",") if len(sys.argv) > 2 else LAS
    if tryb == "licz":
        blender({"modele": {k: model(k) for k in ids}, "ujecia": [], "ile": 60})
    elif tryb == "robocze":
        from PIL import Image
        mod, uj = {k: model(k) for n in ids for k in ("stary:" + n, n)}, []
        for n in ids:
            uj.append({"t": "rzad", "ids": ["stary:" + n, n], "plik": "rob_a_%s.png" % n, "wym": [760, 500], "obrot": -27})
            uj.append({"t": "rzad", "ids": [n], "plik": "rob_b_%s.png" % n, "wym": [420, 500], "obrot": 60})
            uj.append({"t": "portret", "ids": [n], "plik": "rob_c_%s.png" % n, "kier": [0.5, 0.2, 1.0], "wym": [420, 500], "klip": "atak", "klatki": SZCZYT})
            uj.append({"t": "portret", "ids": [n], "plik": "rob_d_%s.png" % n, "kier": [0.1, 0.2, 1.0], "wym": [420, 500], "klip": "idle", "klatki": MRUG})
        blender({"modele": mod, "ujecia": uj})
        S = Image.new("RGB", (2020, 500 * len(ids)))
        for i, n in enumerate(ids):
            for k, x in (("a", 0), ("b", 760), ("c", 1180), ("d", 1600)):
                S.paste(Image.open(os.path.join(TMP, "rob_%s_%s.png" % (k, n))).convert("RGB"), (x, 500 * i))
        S.save(os.path.join(TMP, "robocze.jpg"), quality=88)
        print(os.path.join(TMP, "robocze.jpg"))
    elif tryb == "kontrola":
        blender({"modele": {k: model(k) for n in ids for k in ("stary:" + n, n)}, "ujecia": [], "kontrola": ids, "kontrast": ids})
        from swiat.las_potwory_candy import plansze
        plansze.kontrast(TMP, ids)
    else:
        from swiat.las_potwory_candy import plansze
        plansze.zrob(model, None if tryb == "skladaj" else blender, TMP, LAS, SZCZYT, TRAFIENIE)


if __name__ == "__main__":
    main()
