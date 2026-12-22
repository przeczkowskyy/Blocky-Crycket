# -*- coding: utf-8 -*-
"""Podgląd scen krain przy otwieraniu jajka (bez Studia i bez płatnych generacji).

    python -B swiat/jajka_candy/podglad_scen.py arkusz [kraina,kraina] [ranga 0–4]   # 12 chwil → <TMP>/scena_<kraina>_<ranga>.jpg
    python -B swiat/jajka_candy/podglad_scen.py film [kraina,…] [ranga]              # <TMP>/scena_<kraina>_<ranga>.mp4

Bryły liczy prawdziwy kod gry (swiat_scen.py). Nie widać cząsteczek, promieni, błysku, przygaszenia ani napisów.
"""
import importlib
import json
import os
import subprocess
import sys
from glob import glob

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, REPO)
from swiat.biblioteka.podglad import zajmij_blender, zwolnij_blender  # noqa: E402
from swiat.jajka_candy import swiat_scen as ss  # noqa: E402

TMP = os.environ.get("SCENY_TMP") or os.path.join(os.environ.get("TEMP", "."), "sceny_jajek")
PETY = {"las": ("zoledziak", "lisciolis", "swietlikowka", "jelonek_gaju"), "bagno": ("palkus", "wazeczka", "ognik", "perlowa_wydra"),
        "dzungla": ("ananasik", "tukanik", "posazek", "jaguarek"), "pustynia": ("skarabeusz",) * 3 + ("sfinksik",),
        "gory": ("swistaczek", "pandka", "irbis", "yeti_maluch"), "lodowiec": ("pingwin_slizgacz", "maly_mors", "maly_narwal", "mamucik")}
ZIEMIA = {"las": ("6FBF55", "B98A4E"), "bagno": ("5FB08A", "9C7A4C"), "dzungla": ("6DBB52", "B98A4E"), "pustynia": ("E8D2A2", "F4E6C6"),
          "gory": ("DCEBF7", "B9C7DC"), "lodowiec": ("BFE4F2", "9CCFE6")}
TLO = {"las": ("5FA84F", "8FD0A0", "9CD8F5"), "bagno": ("3F8F86", "6FC0B0", "A6E0E8"), "dzungla": ("3E9A5A", "7CCB8C", "9ADCF0"),
       "pustynia": ("E0B678", "F3D7A8", "A8DDF5"), "gory": ("A8C4E2", "CFE2F5", "8FC4F0"), "lodowiec": ("5E8EC0", "7FA8DC", "5C78C0")}


def pet(kraina, ranga):
    for n in (PETY[kraina][max(0, ranga - 1)], "jelonek_gaju"):
        try:
            return importlib.import_module("swiat.postacie." + n).zbuduj().json()
        except ImportError:
            print("  brak modelu", n)


def scena(kraina, ranga, tryb):
    s = ss.Scena(kraina, ranga)
    k, b, o = ss.KLIKI, s.boom, s.odslona
    chwile = [k[0] + .3, k[1] + .3, k[2] + .3, k[3] + .3, k[4] + .22, s.cisza - .05, b + .12, b + .3, b + .7, o + .45, o + 1.3, s.siedzi + .5]
    w, h = (480, 225) if tryb == "arkusz" else (768, 360)
    kl, n = [], 0
    while s.t < s.koniec:
        s.klatka()
        if tryb == "film" or (n < len(chwile) and s.t >= chwile[n]):
            n += 1
            kl.append({"bryly": s.bryly(), "poza": s.poza, "dno": s.dno, "pet": s.pet(), "stoi": s.t >= s.siedzi, "kamera": s.kamera(w, h), "t": s.t})
    s.zamknij()
    glb = os.path.join(TU, "modele", "jajko_candy_%s.glb" % ("gory" if kraina == "lodowiec" else kraina))
    return {"plik": "s_%s_%d_%%03d.jpg" % (kraina, ranga), "rozm": [w, h], "glb": glb, "pet": pet(kraina, ranga), "skala_peta": 0.62 if kraina == "lodowiec" else 0.8,
            "grunt": {"pustynia": -.33, "gory": -.18}.get(kraina, -.84), "ziemia": ZIEMIA[kraina][0], "podest": ZIEMIA[kraina][1], "tlo": TLO[kraina], "klatki": kl}


def main():
    from PIL import Image, ImageDraw
    sys.stdout.reconfigure(encoding="utf-8")
    tryb = sys.argv[1] if len(sys.argv) > 1 else "arkusz"
    kr = sys.argv[2].split(",") if len(sys.argv) > 2 else list(ss.KRAINY)
    ranga = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    os.makedirs(TMP, exist_ok=True)
    zad = {"wyj": TMP, "sceny": [scena(k, ranga, tryb) for k in kr]}
    pj = os.path.join(TMP, "zadanie_%s_%d.json" % ("_".join(kr), ranga))
    with open(pj, "w", encoding="utf-8") as f:
        json.dump(zad, f)
    exe = sorted(glob(r"C:\Program Files\Blender Foundation\Blender *\blender.exe"))[-1]
    blok = zajmij_blender()
    try:
        r = subprocess.run([exe, "-b", "--factory-startup", "--python-exit-code", "1", "--python", os.path.join(TU, "podglad_scen_blender.py"), "--", pj], capture_output=True, timeout=1500)
    finally:
        zwolnij_blender(blok)
    if r.returncode:
        raise SystemExit((r.stdout + r.stderr).decode("utf-8", "replace")[-3000:])
    for z in zad["sceny"]:
        pl = [os.path.join(TMP, z["plik"] % i) for i in range(len(z["klatki"]))]
        wy = os.path.join(TMP, "scena_" + z["plik"][2:-9])
        if tryb == "film":
            from swiat.lodowiec_potwory.podglad_klipu import zloz_film
            zloz_film(pl, [""] * len(pl), wy + ".mp4", crf=25)
            continue
        w, h = z["rozm"]
        A = Image.new("RGB", (w * 3, h * 4))
        for i, p in enumerate(pl):
            A.paste(Image.open(p), (w * (i % 3), h * (i // 3)))
            ImageDraw.Draw(A).text((w * (i % 3) + 6, h * (i // 3) + 4), "%.1f s" % z["klatki"][i]["t"], fill=(255, 255, 255), stroke_width=2, stroke_fill=(30, 26, 60))
        A.save(wy + ".jpg", quality=86)
        print(wy + ".jpg")


if __name__ == "__main__":
    main()
