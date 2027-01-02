# -*- coding: utf-8 -*-
"""Potwory Lasu w pozach z klipów na przezroczystym tle.  python -B swiat/miniatury_strony/potwory.py <folder wyjścia> <id:klip:klatka:kx,ky,kz> …"""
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
    wy, zad = os.path.abspath(sys.argv[1]), [a.split(":") for a in sys.argv[2:]]
    pj = os.path.join(wy, "potwory.json")
    with open(pj, "w", encoding="utf-8") as f:
        json.dump({"modele": {n: R.model(n) for n in {z[0] for z in zad}}, "ujecia": zad}, f)
    exe = sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender *\blender.exe"))[-1]
    r = subprocess.run([exe, "-b", "--factory-startup", "--python-exit-code", "1", "--python", __file__, "--", pj, wy], capture_output=True, timeout=170)
    t = (r.stdout + r.stderr).decode("utf-8", "replace")
    print("\n".join(x for x in t.splitlines() if x.startswith("P |")) if not r.returncode else t[-2500:])
    sys.exit(r.returncode)

sys.path.insert(0, os.path.join(REPO, "swiat", "pustynia_potwory"))
import blender_gladkie as bg  # noqa: E402

bp = bg.bp
pj, wy = sys.argv[sys.argv.index("--") + 1:][:2]
d = json.load(open(pj, encoding="utf-8"))
for n, klip, kl, kier in d["ujecia"]:
    sc = bp.nowa_scena(30)
    m = bp.zbuduj_postac(d["modele"][n], os.path.join(wy, "tex"))
    bp.przygotuj_render(sc, 24)
    sc.view_settings.exposure = 0.35
    bp.ustaw_akcje(m["arm"], m["akcje"][klip])
    sc.frame_set(int(kl))
    bp.kamera(sc, tuple(float(x) for x in kier.split(",")), bp.punkty(m["render"]), False, margines=1.06, ogniskowa=bp.OGNISKOWA)
    bp.renderuj(sc, os.path.join(wy, "p_%s_%s%s.png" % (n, klip, kl)), 1300, przezroczyste=True, fmt="PNG")
    print("P |", n, klip, kl, {k["n"]: k["dlugosc"] for k in d["modele"][n]["klipy"]}, flush=True)
