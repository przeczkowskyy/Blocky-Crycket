# -*- coding: utf-8 -*-
"""Rendery szkiców potworów Pustyni i plansze do akceptacji.

    python -B swiat/pustynia_potwory/render.py [robocze|plansze]

Rendery pośrednie idą do folderu tymczasowego, gotowe plansze do `podglad/`. Blender bez okna, bez płatnych usług.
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
TMP = os.environ.get("PUSTYNIA_TMP") or os.path.join(tempfile.gettempdir(), "pustynia_potwory")
NOWE = ["skarabeusz_kulacz", "piaskowir", "skorpion_cierniogon", "kamienny_sfinks", "straznik_klepsydry"]
STARE = {"slime": "lesny_slime", "troll": "lesny_troll", "muchomornik": "muchomornik", "bulgotnik": "bulgotnik",
         "gebokwiat": "gebokwiat", "pancernik": "pancernik_ruin", "silacz": "kokosowy_silacz", "gaj": "straznik_gaju", "kot": "kot_mag"}


def model(n):
    m = importlib.import_module(("swiat.pustynia_potwory." if n in NOWE else "swiat.postacie.") + n)
    p = m.zbuduj()
    if isinstance(p, (list, tuple)):                              # moduł z rekwizytami: sama postać
        p = next(x for x in p if x.id == n)
    b, u = p.sprawdz()
    for x in b + (u if n in NOWE else []):
        print("  ", x)
    if b:
        raise SystemExit("błędy modelu " + n)
    return p.json()


def blender(zad):
    os.makedirs(TMP, exist_ok=True)
    pj = os.path.join(TMP, "zadanie.json")
    with open(pj, "w", encoding="utf-8") as f:
        json.dump(zad, f)
    exe = sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender *\blender.exe"))[-1]
    r = subprocess.run([exe, "-b", "--factory-startup", "--python-exit-code", "1", "--python", os.path.join(TU, "render_blender.py"), "--", pj, TMP],
                       capture_output=True, timeout=1500)
    w = (r.stdout + r.stderr).decode("utf-8", "replace")
    print("\n".join(x for x in w.splitlines() if x.startswith("R |")))
    if r.returncode:
        print(w[-3500:])
        raise SystemExit(1)


def main():
    tryb = sys.argv[1] if len(sys.argv) > 1 else "plansze"
    if tryb == "robocze":
        ids = sys.argv[2].split(",") if len(sys.argv) > 2 else NOWE
        blender({"modele": {n: model(n) for n in ids}, "ujecia": [{"t": "portret", "ids": [n], "plik": "rob_%s_%d.png" % (n, i), "kier": k, "wym": [560, 560]}
                 for n in ids for i, k in enumerate(((0.5, 0.2, 1.0), (-0.75, 0.25, 0.7)))]})
        from PIL import Image
        S = Image.new("RGB", (560 * len(ids), 1120))
        for i, n in enumerate(ids):
            for j in (0, 1):
                S.paste(Image.open(os.path.join(TMP, "rob_%s_%d.png" % (n, j))).convert("RGB"), (560 * i, 560 * j))
        S.save(os.path.join(TMP, "robocze.jpg"), quality=88)
        print(os.path.join(TMP, "robocze.jpg"))
        return
    import plansze
    plansze.zrob(model, blender, TMP, NOWE)


if __name__ == "__main__":
    sys.path.insert(0, TU)
    main()
