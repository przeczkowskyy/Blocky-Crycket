# -*- coding: utf-8 -*-
"""Potwory Lasu z gry (model i klipy 1:1) jako pliki .blend, które potem wczytuje film.

    python -B swiat/film_patryk/potwory_blend.py <folder poza repo> lesny_troll lesny_slime

Powstaje <id>.blend (szkielet, siatki, tekstury, akcje) i <id>.json (nazwa akcji i jej długość dla każdego klipu).
"""
import glob
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if "--" not in sys.argv:
    sys.path.insert(0, REPO)
    from swiat.las_potwory_candy import render as R
    wy = os.path.abspath(sys.argv[1])
    os.makedirs(wy, exist_ok=True)
    pj = os.path.join(wy, "potwory.json")
    with open(pj, "w", encoding="utf-8") as f:
        json.dump({n: R.model(n) for n in sys.argv[2:]}, f)
    exe = sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender *\blender.exe"))[-1]
    r = subprocess.run([exe, "-b", "--factory-startup", "--python-exit-code", "1", "--python", __file__, "--", pj, wy], capture_output=True, timeout=300)
    t = (r.stdout + r.stderr).decode("utf-8", "replace")
    print("\n".join(x for x in t.splitlines() if x.startswith("P |")) if not r.returncode else t[-2500:])
    sys.exit(r.returncode)

sys.path.insert(0, os.path.join(REPO, "swiat", "pustynia_potwory"))
import blender_gladkie as bg  # noqa: E402
import bpy  # noqa: E402

bp = bg.bp
pj, wy = sys.argv[sys.argv.index("--") + 1:][:2]
for n, dane in json.load(open(pj, encoding="utf-8")).items():
    bp.nowa_scena(30)
    m = bp.zbuduj_postac(dane, os.path.join(wy, "tex_" + n))
    ob = [m["arm"]] + list(m["render"])
    for a in m["akcje"].values():
        a.use_fake_user = True
    bpy.ops.file.pack_all()
    bpy.data.libraries.write(os.path.join(wy, n + ".blend"), set(ob) | set(m["akcje"].values()), fake_user=True)
    kl = {k["n"]: k["dlugosc"] for k in dane["klipy"]}
    with open(os.path.join(wy, n + ".json"), "w", encoding="utf-8") as f:
        json.dump({"szkielet": m["arm"].name, "siatki": [o.name for o in m["render"]], "akcje": {k: a.name for k, a in m["akcje"].items()}, "dlugosc": kl}, f, indent=1)
    print("P |", n, len(ob), "obiektów", kl, [tuple(round(x, 2) for x in m["arm"].scale)], flush=True)
