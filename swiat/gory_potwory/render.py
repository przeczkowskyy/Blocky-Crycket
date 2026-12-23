# -*- coding: utf-8 -*-
"""Rendery szkiców potworów Gór (Blender bez okna, bez płatnych usług).

    python -B swiat/gory_potwory/render.py robocze [id,id]     # dwa ujęcia każdego modelu → folder tymczasowy
    python -B swiat/gory_potwory/render.py straznik            # plansza: Kamienny Pasterz i skala z kotem oraz Strażnikiem Pustyni
    python -B swiat/gory_potwory/render.py potwory             # plansza: cztery potwory z przodu i z tyłu, niżej jedna skala
    python -B swiat/gory_potwory/render.py portrety            # portrety do paska walki → swiat/test_walki2/ikony/<id>.png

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

NOWE = ["kamienny_pasterz", "baran_dzwonnik", "swistak_skalnik", "kopczyk_wichrow", "yeti_szronobrody", "orzel_wichroskrzydly"]
POTWORY = (("baran_dzwonnik", "Bellhorn Ram", "Wojownik · Bell Meadows"), ("swistak_skalnik", "Cragtooth Marmot", "Zwiadowca · Whistle Burrows"),
           ("kopczyk_wichrow", "Windcairn", "Mag · Windy Pass"), ("yeti_szronobrody", "Rimebeard Yeti", "rzadki · Avalanche Ledge"))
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


def potwory():
    """Plansza do oceny: cztery potwory (przód i tył), niżej rząd w jednej skali z kotem i Pasterzem."""
    from PIL import Image, ImageDraw
    sys.path.insert(0, os.path.join(REPO, "swiat", "pustynia_potwory"))
    import plansze
    P, ids = "kamienny_pasterz", [n for n, _, _ in POTWORY]
    kier, W, H = ((0.55, 0.22, 1.0), (-0.6, 0.25, -1.0)), 385, 430
    uj = [{"t": "portret", "ids": [n], "plik": "g_%s_%d.png" % (n, i), "kier": k, "wym": [W, H]} for n in ids for i, k in enumerate(kier)]
    uj.append({"t": "rzad", "ids": ["kot_mag"] + ids + [P], "plik": "g_skala4.png", "wym": [1560, 560], "odstep": 3.0, "margines": 1.06})
    pr.blender({"modele": {n: model(n) for n in ["kot_mag", P] + ids}, "ujecia": uj})
    S = Image.new("RGB", (1600, 1750), plansze.TLO)
    d = ImageDraw.Draw(S)
    d.text((24, 10), "Góry — cztery potwory, szkic 1", font=plansze.f(40), fill=plansze.TUSZ)
    d.text((24, 66), "Budowane od zera z brył Gór: głazy, łupek, turnie, spirala, oczy w mroku. Góra: przód, dół: tył", font=plansze.f(23, False), fill=plansze.SZARY)
    for j, (n, nazwa, rola) in enumerate(POTWORY):
        x = 20 + 393 * j
        d.text((x + 4, 108), nazwa, font=plansze.f(26), fill=plansze.TUSZ)
        d.text((x + 4, 140), rola, font=plansze.f(19, False), fill=plansze.SZARY)
        for i in range(2):
            S.paste(Image.open(os.path.join(TMP, "g_%s_%d.png" % (n, i))).convert("RGB"), (x, 172 + (H + 6) * i))
    d.text((24, 1056), "Skala: gracz, cztery potwory, Strażnik Gór", font=plansze.f(26), fill=plansze.SZARY)
    podpisy = {"kot_mag": "Gracz (kot)", P: "Stone Shepherd"}
    podpisy.update({n: nazwa.replace(" ", "\n") for n, nazwa, _ in POTWORY})
    plansze.rzad(S, TMP, "g_skala4.png", 1098, podpisy, 21)
    os.makedirs(POD, exist_ok=True)
    S.save(os.path.join(POD, "potwory.jpg"), quality=90)
    print(os.path.join(POD, "potwory.jpg"))


def orzel():
    """Plansza do oceny: Galewing Eagle (zamiast Windcairna) — przód, bok, tył; niżej skala z kotem, Sandwhirlem i Pasterzem."""
    from PIL import Image, ImageDraw
    sys.path.insert(0, os.path.join(REPO, "swiat", "pustynia_potwory"))
    import plansze
    O, K, P = "orzel_wichroskrzydly", "piaskowir", "kamienny_pasterz"
    kier = ((0.5, 0.2, 1.0), (1.0, 0.12, 0.12), (-0.45, 0.2, -1.0))
    uj = [{"t": "portret", "ids": [O], "plik": "g_orzel_%d.png" % i, "kier": k, "wym": [520, 620]} for i, k in enumerate(kier)]
    uj.append({"t": "rzad", "ids": ["kot_mag", K, O, P], "plik": "g_skala_orzel.png", "wym": [1560, 800], "odstep": 2.2, "margines": 1.06})
    pr.blender({"modele": {n: model(n) for n in ("kot_mag", K, O, P)}, "ujecia": uj})
    S = Image.new("RGB", (1600, 1640), plansze.TLO)
    d = ImageDraw.Draw(S)
    d.text((24, 10), "Góry — Galewing Eagle (Orzeł Wichroskrzydły), szkic 1: zamiast Windcairna", font=plansze.f(38), fill=plansze.TUSZ)
    d.text((24, 70), "Mag z Windy Pass. Skrzydła z płyt łupka jak peleryna, lotki z soplami, łeb ze śniegu, chorągiewki przełęczy", font=plansze.f(23, False), fill=plansze.SZARY)
    for i in range(3):
        S.paste(Image.open(os.path.join(TMP, "g_orzel_%d.png" % i)).convert("RGB"), (20 + 527 * i, 112))
    d.text((24, 748), "Skala: gracz, Sandwhirl z Pustyni (dla porównania), Galewing Eagle, Strażnik Gór", font=plansze.f(26), fill=plansze.SZARY)
    plansze.rzad(S, TMP, "g_skala_orzel.png", 790, {"kot_mag": "Gracz (kot)", K: "Sandwhirl (Pustynia)", O: "Galewing Eagle", P: "Stone Shepherd"}, 26)
    os.makedirs(POD, exist_ok=True)
    S.save(os.path.join(POD, "orzel.jpg"), quality=90)
    print(os.path.join(POD, "orzel.jpg"))


def portrety():
    """Portrety pięciu przeciwników Gór w pasku walki (jak pustynia_potwory/render.py portrety): przezroczyste 512 px,
    wyższe postacie jako popiersia („gora” = jaka część wysokości od góry), obróbka do 256 px."""
    gora = {"kamienny_pasterz": 0.42, "yeti_szronobrody": 0.62, "orzel_wichroskrzydly": 0.6}
    ids = [n for n in NOWE if n != "kopczyk_wichrow"]
    pr.blender({"modele": {n: model(n) for n in ids}, "ujecia": [
        {"t": "portret", "ids": [n], "plik": "por_%s.png" % n, "kier": [0.3, 0.45, 1.0], "wym": [512, 512], "maska": True,
         "margines": 1.06, "gora": gora.get(n)} for n in ids]})
    sys.path.insert(0, os.path.join(REPO, "swiat", "test_walki2"))
    import ikony_potworow as ik
    for n in ids:
        ik.obrob_jedna(os.path.join(TMP, "por_%s.png" % n), os.path.join(ik.KATALOG, n + ".png"))
        print("  ikona", n)


if __name__ == "__main__":
    tryb = sys.argv[1] if len(sys.argv) > 1 else "robocze"
    if tryb == "straznik":
        straznik()
    elif tryb == "portrety":
        portrety()
    elif tryb == "potwory":
        potwory()
    elif tryb == "orzel":
        orzel()
    else:
        robocze(sys.argv[2].split(",") if len(sys.argv) > 2 else NOWE)
