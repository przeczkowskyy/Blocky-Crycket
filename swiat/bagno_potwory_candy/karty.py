# -*- coding: utf-8 -*-
"""Runda 2 (25.12.2026): arkusze robocze i plansze „TERAZ / NOWY” (Blender w tle, 0 kredytów).

    python -B swiat/bagno_potwory_candy/karty.py robocze <bagno|dzungla> <id,id>   # przód, bok, tył, atak, chód, ciemna arena
    python -B swiat/bagno_potwory_candy/karty.py plansza <bagno|dzungla> <v3_json>  # podglad/porownanie_v4.jpg
    python -B swiat/bagno_potwory_candy/karty.py kontrola <bagno|dzungla>          # kości, zaczepy, klipy, trójkąty, wysokości
"""
import importlib
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, REPO)
from swiat.las_potwory_candy import render as LR  # noqa: E402

KRAINY = {
    "bagno": [("bulgotnik", "Bubbler"), ("rechotek", "Croaklet"), ("klodoklap", "Logsnap"),
              ("ropucha_z_chatka", "Hut Toad"), ("straznik_topieli", "Mire Guardian")],
    "dzungla": [("gebokwiat", "Snapbloom"), ("zwijogon", "Curltail"), ("kokosowy_silacz", "Coconut Brute"),
                ("pancernik_ruin", "Ruin Armadillo"), ("waz_stu_lian", "Hundred-Vine Serpent")]}


RUNDA3 = {"bagno": ["bulgotnik", "klodoklap", "ropucha_z_chatka", "straznik_topieli"],
          "dzungla": ["pancernik_ruin", "kokosowy_silacz", "waz_stu_lian"]}


RUNDA4 = {"bagno": ["bulgotnik", "klodoklap", "ropucha_z_chatka", "straznik_topieli"],
          "dzungla": ["kokosowy_silacz", "waz_stu_lian", "pancernik_ruin"]}


def postac(kraina, n, stary):
    p = importlib.import_module(("swiat.postacie." if stary else "swiat.%s_potwory_candy." % kraina) + n).zbuduj()
    b, _ = p.sprawdz()
    if b:
        raise SystemExit("\n".join(b))
    return p


def modele(kraina, ids, stare=True):
    out = {}
    for n in ids:
        if stare:
            out["stary:" + n] = postac(kraina, n, True).json()
        out[n] = postac(kraina, n, False).json()
    return out


def blender(zad):
    os.makedirs(LR.TMP, exist_ok=True)
    pj = os.path.join(LR.TMP, "zadanie.json")
    with open(pj, "w", encoding="utf-8") as f:
        json.dump(zad, f)
    import glob
    exe = sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender *\blender.exe"))[-1]
    r = subprocess.run([exe, "-b", "--factory-startup", "--python-exit-code", "1", "--python", os.path.join(TU, "render_blender.py"), "--", pj, LR.TMP],
                       capture_output=True, timeout=1500)
    t = (r.stdout + r.stderr).decode("utf-8", "replace")
    print("\n".join(x[:200] for x in t.splitlines() if x.startswith("R |")))
    if r.returncode:
        print(t[-3500:])
        raise SystemExit(1)


def klip(m, *nazwy):
    wszystkie = [k["n"] for k in m["klipy"]]
    for n in nazwy:
        if n in wszystkie:
            return n
    return wszystkie[0]


def obraz(nazwa):
    from PIL import Image
    return Image.open(os.path.join(LR.TMP, nazwa)).convert("RGB")


def robocze(kraina, ids, ciemne=True):
    from PIL import Image
    M = modele(kraina, ids, stare=False)
    W = 460
    uj = []
    for n in ids:
        for k, kier in (("a", [0.55, 0.22, 1.0]), ("b", [1.0, 0.15, 0.05]), ("c", [-0.5, 0.35, -1.0])):
            uj.append({"t": "portret", "ids": [n], "plik": "r_%s_%s.png" % (k, n), "kier": kier, "wym": [W, W], "margines": 1.1})
        uj.append({"t": "portret", "ids": [n], "plik": "r_d_%s.png" % n, "kier": [0.55, 0.22, 1.0], "wym": [W, W], "klip": klip(M[n], "atak"), "klatki": {n: 12}})
        uj.append({"t": "portret", "ids": [n], "plik": "r_e_%s.png" % n, "kier": [0.8, 0.2, 0.7], "wym": [W, W], "klip": klip(M[n], "chod", "walk", "bieg", "idle"), "klatki": {n: 7}})
    blender({"modele": M, "ujecia": uj})
    if ciemne:
        blender({"modele": M, "swiatlo": 0.45, "ujecia": [dict(u, plik=u["plik"].replace("r_a_", "r_f_")) for u in uj if u["plik"].startswith("r_a_")]})
    S = Image.new("RGB", (W * 6, W * len(ids)))
    for i, n in enumerate(ids):
        for j, k in enumerate("abcdef" if ciemne else "abcde"):
            S.paste(obraz("r_%s_%s.png" % (k, n)), (W * j, W * i))
    cel = os.path.join(LR.TMP, "robocze_v2.jpg")
    S.save(cel, quality=86)
    print(cel)


def plansza(kraina, v3_dir):
    """Plansza rundy 4: TERAZ / POPRZEDNIO (v3) / NOWY i atak; v3_dir ma JSON-y modeli v3 zapisane przed zmianami."""
    from PIL import Image, ImageDraw, ImageFont
    ids = RUNDA4[kraina]
    M = modele(kraina, ids)
    for n in ids:
        M["v3:" + n] = json.load(open(os.path.join(v3_dir, n + ".json"), encoding="utf-8"))
        M["v3:" + n]["id"] += "_v3"          # inaczej tekstury palety v3 i nowego mają tę samą nazwę i się mieszają
    W, H = 1180, 1000
    uj = []
    for n in ids:
        # ta sama kamera, skala i światło: skalę wyznacza nowy model, pozostałe renderowane z nią
        uj.append({"t": "rzad", "ids": [n], "plik": "p_n_%s.png" % n, "wym": [W, H], "obrot": -30, "margines": 1.14, "kier": [0, 0.2, 1]})
        for k, pref in (("stary:", "s"), ("v3:", "v")):
            uj.append({"t": "rzad", "ids": [k + n], "plik": "p_%s_%s.png" % (pref, n), "wym": [W, H], "obrot": -30, "kier": [0, 0.2, 1], "skala_z": "p_n_%s.png" % n})
        uj.append({"t": "portret", "ids": [n], "plik": "p_at_%s.png" % n, "kier": [0.62, 0.22, 1.0], "wym": [W, 820], "klip": klip(M[n], "atak"),
                   "klatki": {n: 12}, "margines": 1.1})
    blender({"modele": M, "ujecia": uj})
    f = lambda r: ImageFont.truetype("arialbd.ttf", r)  # noqa: E731
    blok = 150 + H + 820
    S = Image.new("RGB", (3 * W + 60, blok * len(ids) + 20), "#FFF6E3")
    d = ImageDraw.Draw(S)

    def etykieta(x, y, t, tlo, r=56):
        w = d.textlength(t, font=f(r))
        d.rounded_rectangle((x, y, x + w + 48, y + r + 32), 26, fill=tlo)
        d.text((x + 24, y + 12), t, font=f(r), fill="#FFFFFF")

    for i, (n, nazwa) in enumerate((n, dict(KRAINY[kraina])[n]) for n in ids):
        y = 20 + blok * i
        d.text((30, y + 26), nazwa, font=f(96), fill="#2D1B3D")
        for j, (pref, t, tlo) in enumerate((("s", "TERAZ", "#6B6272"), ("v", "POPRZEDNIO (v3)", "#7A5CC0"), ("n", "NOWY", "#E8417A"))):
            x = 10 + j * (W + 20)
            S.paste(obraz("p_%s_%s.png" % (pref, n)), (x, y + 140))
            etykieta(x + 20, y + 160, t, tlo)
        S.paste(obraz("p_at_%s.png" % n), ((S.width - W) // 2, y + 150 + H))
        etykieta((S.width - W) // 2 + 20, y + 170 + H, "NOWY — ATAK", "#E8417A", 48)
    cel = os.path.join(REPO, "swiat", "%s_potwory_candy" % kraina, "podglad", "porownanie_v4.jpg")
    S.save(cel, quality=86)
    print(cel, S.size)


def kontrola(kraina):
    ids = [n for n, _ in KRAINY[kraina]]
    for n in ids:
        a, b = postac(kraina, n, True).json(), postac(kraina, n, False).json()
        zg = {k: a[k] == b[k] for k in ("kosci", "zaczepy", "klipy")}
        zg["skora"] = a.get("skora") == b.get("skora")
        print(n, zg)
    blender({"modele": modele(kraina, ids), "ujecia": [], "ile": 0})


if __name__ == "__main__":
    tryb, kraina = sys.argv[1], sys.argv[2]
    if tryb == "robocze":
        robocze(kraina, sys.argv[3].split(","))
    elif tryb == "plansza":
        plansza(kraina, sys.argv[3])
    else:
        kontrola(kraina)
