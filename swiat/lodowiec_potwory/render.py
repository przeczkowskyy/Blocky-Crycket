# -*- coding: utf-8 -*-
"""Szkice przeciwników Lodowca (Blender bez okna, bez płatnych usług). PROPOZYCJA — to nie są modele do gry.

    python -B swiat/lodowiec_potwory/render.py robocze [id,id]   # dwa ujęcia → folder tymczasowy
    python -B swiat/lodowiec_potwory/render.py plansza [id,id]   # podglad/*.jpg (z id: nowe rendery tylko tych potworów)
    python -B swiat/lodowiec_potwory/render.py zloz              # same plansze z gotowych renderów
"""
import glob
import importlib
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path[:0] = [REPO, os.path.join(REPO, "swiat", "pustynia_potwory")]
TMP = os.environ.get("LODOWIEC_TMP") or os.path.join(os.environ.get("TEMP", "."), "lodowiec_potwory")
os.environ["PUSTYNIA_TMP"] = TMP
from swiat.biblioteka.podglad import zajmij_blender, zwolnij_blender  # noqa: E402
from swiat.pustynia_potwory import render as pr  # noqa: E402

POTWORY = (("omszala_zgraja", "Mossball Pack", "Omszała Zgraja", "Zwiadowca · Mossball Flats · 85–91"),
           ("zorzoskop", "Auroscope", "Zorzoskop", "Mag · Aurora Station · 91–97"),
           ("glazomlot", "Slabhammer", "Głazomłot", "Wojownik · Table Rows · 97–103"),
           ("narwal_wiertlorog", "Drillhorn Narwhal", "Narwal Wiertłoróg", "rzadki · Cherry Falls · 104"),
           ("mamut_mrozokiel", "Frosttusk Mammoth", "Mamut Mrozokieł", "Strażnik · Mammoth's Rest · 105"))
IDS = [x[0] for x in POTWORY]


def model(n):
    if n.split(":")[0] not in IDS:
        return pr.model(n)
    baza, _, poza = n.partition(":")
    m = importlib.import_module("swiat.lodowiec_potwory." + baza)
    p = m.zbuduj(poza) if poza else m.zbuduj()
    b, u = p.sprawdz()
    for x in b + u:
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
    blok = zajmij_blender()
    try:
        r = subprocess.run([exe, "-b", "--factory-startup", "--python-exit-code", "1", "--python", os.path.join(TU, "render_blender.py"), "--", pj, TMP],
                           capture_output=True, timeout=1500)
    finally:
        zwolnij_blender(blok)
    w = (r.stdout + r.stderr).decode("utf-8", "replace")
    print("\n".join(x for x in w.splitlines() if x.startswith("R |")))
    if r.returncode:
        raise SystemExit(w[-3500:])


def robocze(ids):
    from PIL import Image
    kier = ((0.55, 0.22, 1.0), (-0.8, 0.25, 0.35))
    blender({"modele": {n: model(n) for n in ids}, "ujecia": [{"t": "portret", "ids": [n], "plik": "rob_%d_%d.png" % (j, i), "kier": k, "wym": [620, 620]}
             for j, n in enumerate(ids) for i, k in enumerate(kier)]})
    S = Image.new("RGB", (620 * len(ids), 1240))
    for j in range(len(ids)):
        for i in range(2):
            S.paste(Image.open(os.path.join(TMP, "rob_%d_%d.png" % (j, i))).convert("RGB"), (620 * j, 620 * i))
    S.save(os.path.join(TMP, "robocze.jpg"), quality=88)
    print(os.path.join(TMP, "robocze.jpg"))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    tryb = sys.argv[1] if len(sys.argv) > 1 else "robocze"
    if tryb in ("plansza", "zloz"):                                # zloz = same plansze z gotowych renderów
        from swiat.lodowiec_potwory import plansze as pl
        pl.zrob(model, blender, TMP, POTWORY, sys.argv[2].split(",") if len(sys.argv) > 2 else None, tryb == "zloz")
    else:
        robocze(sys.argv[2].split(",") if len(sys.argv) > 2 else IDS)
