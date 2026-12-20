# -*- coding: utf-8 -*-
"""Rendery szkiców potworów Gór (Blender bez okna, bez płatnych usług).

    python -B swiat/gory_potwory/render.py robocze [id,id]     # dwa ujęcia każdego modelu → folder tymczasowy
    python -B swiat/gory_potwory/render.py straznik            # plansza: Kamienny Pasterz i skala z kotem oraz Strażnikiem Pustyni

Silnik renderu jest wspólny z `swiat/pustynia_potwory/render.py` (te same bryły i cieniowanie).
"""
import importlib
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, REPO)
os.environ.setdefault("PUSTYNIA_TMP", os.path.join(os.environ.get("TEMP", "."), "gory_potwory"))

from swiat.pustynia_potwory import render as pr  # noqa: E402

NOWE = ["kamienny_pasterz"]
POD = os.path.join(TU, "podglad")
TMP = pr.TMP


def model(n):
    if n not in NOWE:
        return pr.model(n)
    p = importlib.import_module("swiat.gory_potwory." + n).zbuduj()
    b, u = p.sprawdz()
    for x in b + u:
        print("  ", x)
    if b:
        raise SystemExit("błędy modelu " + n)
    return p.json()


def robocze(ids):
    from PIL import Image
    kier = ((0.5, 0.2, 1.0), (-0.75, 0.25, 0.7), (0.0, 0.1, -1.0))
    pr.blender({"modele": {n: model(n) for n in ids}, "ujecia": [{"t": "portret", "ids": [n], "plik": "rob_%s_%d.png" % (n, i), "kier": k, "wym": [640, 720]}
                for n in ids for i, k in enumerate(kier)]})
    S = Image.new("RGB", (640 * len(kier), 720 * len(ids)))
    for j, n in enumerate(ids):
        for i in range(len(kier)):
            S.paste(Image.open(os.path.join(TMP, "rob_%s_%d.png" % (n, i))).convert("RGB"), (640 * i, 720 * j))
    wynik = os.path.join(TMP, "robocze.jpg")
    S.save(wynik, quality=88)
    print(wynik)


def straznik():
    """Plansza do oceny: trzy ujęcia Pasterza (przód, bok, tył), niżej rząd w jednej skali (kot, Strażnik Pustyni, Pasterz)."""
    from PIL import Image, ImageDraw
    sys.path.insert(0, os.path.join(REPO, "swiat", "pustynia_potwory"))
    import plansze
    P, K = "kamienny_pasterz", "straznik_klepsydry"
    kier = ((0.5, 0.2, 1.0), (1.0, 0.12, 0.12), (-0.45, 0.2, -1.0))
    uj = [{"t": "portret", "ids": [P], "plik": "g_pasterz_%d.png" % i, "kier": k, "wym": [520, 620]} for i, k in enumerate(kier)]
    uj.append({"t": "rzad", "ids": ["kot_mag", K, P], "plik": "g_skala.png", "wym": [1560, 800], "odstep": 1.8, "margines": 1.06})
    pr.blender({"modele": {n: model(n) for n in ("kot_mag", K, P)}, "ujecia": uj})
    S = Image.new("RGB", (1600, 1640), plansze.TLO)
    d = ImageDraw.Draw(S)
    d.text((24, 10), "Góry — Stone Shepherd (Kamienny Pasterz), szkic 3: własny styl", font=plansze.f(40), fill=plansze.TUSZ)
    d.text((24, 70), "Zgarbiony starzec z górą na plecach. Głazy, łupek i mech zamiast płyt Pustyni; twarz w mroku kaptura", font=plansze.f(24, False), fill=plansze.SZARY)
    for i in range(3):
        S.paste(Image.open(os.path.join(TMP, "g_pasterz_%d.png" % i)).convert("RGB"), (20 + 527 * i, 112))
    d.text((24, 748), "Skala: gracz, Strażnik Pustyni, Strażnik Gór", font=plansze.f(26), fill=plansze.SZARY)
    plansze.rzad(S, TMP, "g_skala.png", 790, {"kot_mag": "Gracz (kot)", K: "Hourglass Guardian", P: "Stone Shepherd"}, 28)
    os.makedirs(POD, exist_ok=True)
    S.save(os.path.join(POD, "straznik.jpg"), quality=90)
    print(os.path.join(POD, "straznik.jpg"))


if __name__ == "__main__":
    tryb = sys.argv[1] if len(sys.argv) > 1 else "robocze"
    if tryb == "straznik":
        straznik()
    else:
        robocze(sys.argv[2].split(",") if len(sys.argv) > 2 else NOWE)
