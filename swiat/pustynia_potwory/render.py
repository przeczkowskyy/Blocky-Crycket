# -*- coding: utf-8 -*-
"""Rendery szkiców potworów Pustyni i plansze do akceptacji.

    python -B swiat/pustynia_potwory/render.py [robocze|plansze|runda3|kontrola|poprawki|jajko|portrety]

`przed:<id>` = model sprzed drugiej rundy, `r2:<id>` = sprzed trzeciej; oba czytane z historii gita (commity PRZED i RUNDA2).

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


PRZED = "be7de511"                                             # wersje skorpiona i Strażnika Klepsydry przyjęte przed rundą 2
RUNDA2 = "722fdcca"                                            # cała piątka przed rundą 3
GAJ = ("straznik_gaju",)                                       # pokazywany w wersji Candy z swiat/las_potwory_candy


def przed(n, commit=PRZED):
    r = subprocess.run(["git", "-C", REPO, "show", "%s:swiat/pustynia_potwory/%s.py" % (commit, n)], capture_output=True, check=True)
    g = {"__name__": "przed_" + n}
    exec(compile(r.stdout.decode("utf-8"), n, "exec"), g)
    d = g["zbuduj"]().json()
    d["id"] = ("przed_" if commit == PRZED else "r2_") + n                                     # inne id: materiały w Blenderze nazywają się od id i palety
    return d


def model(n):
    if n.startswith("przed:"):
        return przed(n[6:])
    if n.startswith("r2:"):
        return przed(n[3:], RUNDA2)
    if n.startswith("las:"):
        from swiat.las_potwory_candy import render as las
        return las.model(n[4:])
    m = importlib.import_module(("swiat.pustynia_potwory." if n in NOWE else "swiat.las_potwory_candy." if n in GAJ else "swiat.postacie.") + n)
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
    if tryb == "portrety":
        # 18.12.2026 (zadanie: portrety potworów Pustyni w panelu walki): przezroczyste portrety 512 px z obrysem, wyższe postacie
        # jako popiersia (atrybut „gora” = jaka część wysokości od góry); obróbka do swiat/test_walki2/ikony/<id>.png
        gora = {"piaskowir": 0.62, "kamienny_sfinks": 0.6, "straznik_klepsydry": 0.42}
        blender({"modele": {n: model(n) for n in NOWE}, "ujecia": [
            {"t": "portret", "ids": [n], "plik": "por_%s.png" % n, "kier": [0.3, 0.45, 1.0], "wym": [512, 512], "maska": True,
             "margines": 1.06, "gora": gora.get(n)} for n in NOWE]})
        sys.path.insert(0, os.path.join(REPO, "swiat", "test_walki2"))
        import ikony_potworow as ik
        for n in NOWE:
            ik.obrob_jedna(os.path.join(TMP, "por_%s.png" % n), os.path.join(ik.KATALOG, n + ".png"))
            print("  ikona", n)
        return
    import plansze
    if tryb == "jajko":
        plansze.jajka(TMP)
    elif tryb == "kontrola":
        ids = sys.argv[2].split(",") if len(sys.argv) > 2 else NOWE
        ids = ["r2:" + n for n in ids] + ids
        blender({"modele": {n: model(n) for n in ids}, "ujecia": [], "kontrast": ids})
        plansze.kontrast(TMP, ids)
    elif tryb == "runda3":
        plansze.runda3(model, blender, TMP, NOWE)
    elif tryb == "poprawki":
        plansze.poprawki(model, blender, TMP)
    else:
        plansze.zrob(model, blender, TMP, NOWE)


if __name__ == "__main__":
    sys.path.insert(0, TU)
    main()
