# -*- coding: utf-8 -*-
"""Rendery i plansza „obecny obok nowego” potworów Bagna w stylu Candy (D-294; Blender bez okna, 0 kredytów).

    python -B swiat/bagno_potwory_candy/render.py robocze bulgotnik      # obecny i nowy obok siebie, dwa ujęcia + atak
    python -B swiat/bagno_potwory_candy/render.py plansza                # podglad/przed_po.jpg dla gotowych modeli

Silnik renderu to `swiat/las_potwory_candy/render_blender.py` (to samo światło i trawa co plansze Lasu).
Inna kraina: `plansza(pakiet, kolejnosc, opisy, tytul, cel)` z własnym pakietem modułów.
"""
import importlib
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, REPO)
from swiat.las_potwory_candy import render as LR  # noqa: E402

BAGNO = ["bulgotnik", "rechotek", "klodoklap", "ropucha_z_chatka", "straznik_topieli"]
OPIS = {"bulgotnik": "Bubbler · Bulgotnik", "rechotek": "Croaklet · Rechotek", "klodoklap": "Logsnap · Kłodokłap",
        "ropucha_z_chatka": "Hut Toad · Ropucha z Chatką", "straznik_topieli": "Mire Guardian · Strażnik Topieli"}


def model_z(pakiet):
    def model(n):
        stary = n.startswith("stary:")
        n = n.split(":")[-1]
        p = importlib.import_module(("swiat.postacie." if stary else pakiet + ".") + n).zbuduj()
        b, u = p.sprawdz()
        if b:
            raise SystemExit("\n".join(b))
        if not stary:
            print("\n".join("   %s: %s" % (n, x) for x in u if "klip " not in x))
        return p.json()
    return model


def gotowe(pakiet, kolejnosc):
    return [n for n in kolejnosc if os.path.isfile(os.path.join(REPO, *pakiet.split("."), n + ".py"))]


def plansza(pakiet, kolejnosc, opisy, tytul, cel):
    from PIL import Image, ImageDraw, ImageFont
    ids = gotowe(pakiet, kolejnosc)
    model = model_z(pakiet)
    W = max(900, 520 * len(ids))
    uj = [{"t": "rzad", "ids": ["stary:" + n for n in ids], "plik": "bp_stare.png", "wym": [W, 620], "obrot": -27, "odstep": 0.9},
          {"t": "rzad", "ids": ids, "plik": "bp_nowe.png", "wym": [W, 620], "obrot": -27, "odstep": 0.9}]
    for n in ids:
        uj.append({"t": "portret", "ids": [n], "plik": "bp_at_%s.png" % n, "kier": [0.62, 0.22, 1.0], "wym": [500, 500], "klip": "atak",
                   "klatki": {n: 12}, "margines": 1.12})
    LR.blender({"modele": {k: model(k) for n in ids for k in ("stary:" + n, n)}, "ujecia": uj})
    f = lambda r: ImageFont.truetype("arialbd.ttf", r)  # noqa: E731
    S = Image.new("RGB", (W, 90 + 620 * 2 + 90 + 520), "#F4F1EA")
    d = ImageDraw.Draw(S)
    d.text((24, 20), tytul, font=f(40), fill="#2A2230")
    for i, (plik, et) in enumerate((("bp_stare.png", "OBECNE (w grze)"), ("bp_nowe.png", "NOWE (szkic, Blender, 0 kredytów)"))):
        y = 90 + 620 * i
        S.paste(Image.open(os.path.join(LR.TMP, plik)).convert("RGB"), (0, y))
        d.rounded_rectangle((16, y + 14, 16 + 16 * len(et) + 30, y + 62), 18, fill="#2A2230")
        d.text((32, y + 20), et, font=f(28), fill="#FFFFFF")
    y = 90 + 620 * 2 + 10
    d.text((24, y + 20), "Nowe w ataku (klatka 12):", font=f(30), fill="#2A2230")
    for i, n in enumerate(ids):
        S.paste(Image.open(os.path.join(LR.TMP, "bp_at_%s.png" % n)).convert("RGB").resize((500, 500)), (10 + 520 * i, y + 70))
        d.text((20 + 520 * i, y + 76), opisy[n], font=f(24), fill="#2A2230")
    S = S.crop((0, 0, W, y + 70 + 510))
    os.makedirs(os.path.dirname(cel), exist_ok=True)
    S.save(cel, quality=86)
    print(cel)
    return cel


def main():
    tryb = sys.argv[1] if len(sys.argv) > 1 else "plansza"
    if tryb == "robocze":
        robocze("swiat.bagno_potwory_candy", sys.argv[2].split(","))
    else:
        plansza("swiat.bagno_potwory_candy", BAGNO, OPIS, "Bagno — potwory obecne i nowe (D-294, do akceptacji)",
                os.path.join(TU, "podglad", "przed_po.jpg"))


def robocze(pakiet, ids):
    if True:
        from PIL import Image
        model = model_z(pakiet)
        uj = []
        for n in ids:
            uj.append({"t": "rzad", "ids": ["stary:" + n, n], "plik": "rob_a_%s.png" % n, "wym": [760, 500], "obrot": -27})
            uj.append({"t": "rzad", "ids": [n], "plik": "rob_b_%s.png" % n, "wym": [420, 500], "obrot": 150})
            uj.append({"t": "portret", "ids": [n], "plik": "rob_c_%s.png" % n, "kier": [0.5, 0.2, 1.0], "wym": [420, 500], "klip": "atak", "klatki": {n: 12}})
        LR.blender({"modele": {k: model(k) for n in ids for k in ("stary:" + n, n)}, "ujecia": uj})
        S = Image.new("RGB", (1600, 500 * len(ids)))
        for i, n in enumerate(ids):
            for k, x in (("a", 0), ("b", 760), ("c", 1180)):
                S.paste(Image.open(os.path.join(LR.TMP, "rob_%s_%s.png" % (k, n))).convert("RGB"), (x, 500 * i))
        out = os.path.join(LR.TMP, "robocze_candy.jpg")
        S.save(out, quality=88)
        print(out)


if __name__ == "__main__":
    main()
