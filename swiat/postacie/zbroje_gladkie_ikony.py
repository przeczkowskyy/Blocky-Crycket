#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""IKONY ZBROI GŁADKICH (3 Unique, 6 legend i zestawy zwykłe / epickie krain) — format ikon gry z arkuszy Pawła. Status: propozycja
(4.12.2026, prośba Pawła: „zbuduj mi te modele w grze wraz z ikonami”).

Źródło: pole „ikona” przedmiotu (prostokąt na arkuszu zestawu, swiat/postacie/zbroje_gladkie*.py). Format gry jak ikony
broni z efektami (bronie_efekty_ikony.py): 512 × 512 RGBA, tło usunięte, sylwetka wpisana w 88% kwadratu i wyśrodkowana.
Inaczej niż przy broni zostają wszystkie duże bryły wycinka (rękawice i buty to pary), a nie tylko największa.

    python -B swiat/postacie/zbroje_gladkie_ikony.py buduj     # PNG → assets/processed/ZbrojeIkony/<id>.png + plansza
    python -B swiat/postacie/zbroje_gladkie_ikony.py buduj bagno_   # tylko zestawy o tym początku id (własna plansza)
    python -B swiat/postacie/zbroje_gladkie_ikony.py pliki bagno_   # ścieżki PNG bez numeru w rejestrze (do wgrania)
    python -B swiat/postacie/zbroje_gladkie_ikony.py lista     # id → obraz Roblox (z rejestru)
    python -B swiat/postacie/zbroje_gladkie_ikony.py luau      # linie `id = "rbxassetid://…",` do IkonyPrzedmiotow

Wgranie do Roblox: tools/wgraj_obrazy.py wgraj --rejestr swiat/postacie/zbroje_gladkie_ikony.json … (zgoda w rejestrze).
"""
import json
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
FOLDER = os.path.join(REPO, "assets", "processed", "ZbrojeIkony")
REJESTR = os.path.join(TU, "zbroje_gladkie_ikony.json")
PLANSZA = os.path.join(TU, "wynik", "zbroje_gladkie", "_ikony_zbroi.jpg")
ZESTAWY = ("unique_smok", "unique_ninja", "unique_arcykot", "legenda_krol_topieli", "legenda_lowca_ognikow",
           "legenda_arcydruid", "legenda_pancernik", "legenda_jaguar", "legenda_kaplan_zacmienia")
# D-319 (Karol 21.12.2026): trzy nowe Unique — ikony ma rejestr sety_gory_ikony.json (nie stąd), do gry wchodzą dopiero
# z kompletem pięciu części w zbroje_gladkie_zasoby.json (zestawy_nowe_unique)
NOWE_UNIQUE = ("unique_kapitan", "unique_kosmokot", "unique_szef")
SERIE = ("bagno_", "dzungla_")          # zestawy zwykłe i epickie krain: wszystkie zarejestrowane o tym początku id


def zestawy(poczatek=""):
    from swiat.postacie import zbroje_gladkie as ZG
    ZG.opis_zestawu(ZESTAWY[0])          # dołącza moduły serii
    w = list(ZESTAWY) + [z for z in ZG.ZESTAWY if z.startswith(SERIE) and z not in ZESTAWY]
    return [z for z in w if z.startswith(poczatek)]


def zestawy_nowe_unique():
    """Nowe Unique (D-319): komplet trzech zestawów, gdy wszystkie ich części mają numer modelu w Roblox. Do tego czasu pusto,
    żeby do puli kuźni nie wszedł pojedynczy zestaw bez swojej broni (bronie_klas_sklep.py dokłada trzy bronie naraz)."""
    try:
        with open(os.path.join(TU, "zbroje_gladkie_zasoby.json"), encoding="utf-8") as f:
            zas = json.load(f)
    except FileNotFoundError:
        return []
    gotowe = [z for z in NOWE_UNIQUE if all((zas.get("%s_%s" % (z, r)) or {}).get("asset")
                                            for r in ("helm", "klata", "rekawice", "pas", "buty"))]
    return gotowe if len(gotowe) == len(NOWE_UNIQUE) else []


def przedmioty(poczatek=""):
    """[(id przedmiotu, ścieżka arkusza, prostokąt ikony, nazwa)] zestawów (wszystkich albo o danym początku id)."""
    from swiat.postacie import zbroje_gladkie as ZG
    w = []
    for zid in zestawy(poczatek):
        z = ZG.opis_zestawu(zid)
        for p in z["przedmioty"]:
            w.append((p["id"], os.path.join(ZG.PACZKA, z["arkusz"]), tuple(p["ikona"]), p.get("nazwa", p["id"])))
    return w


def usun_tlo(rgb):
    """RGBA z wycinka arkusza: tło = jasne, mało nasycone piksele połączone z brzegiem; zostają bryły o polu co
    najmniej 8% największej (para rękawic albo butów to dwie bryły; iskry i kropki wokół odpadają). Duże białe
    pola zamknięte w sylwetce (środek pasa) też są tłem."""
    import cv2
    import numpy as np
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV_FULL).astype(np.float32)
    S, V = hsv[..., 1] / 255.0, hsv[..., 2] / 255.0
    jasne = ((V > 0.80) & (S < 0.30)).astype(np.uint8)
    _n, lab = cv2.connectedComponents(jasne, connectivity=4)
    brzeg = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]).tolist()) - {0}
    tlo = np.isin(lab, list(brzeg)) & (jasne > 0)
    # białe pole zamknięte w sylwetce (środek pętli pasa, otwarta paszcza) to też tło arkusza: czysta biel o polu
    # ponad 1,2% wycinka (zęby i błyski są mniejsze)
    biale = ((V > 0.93) & (S < 0.08) & ~tlo).astype(np.uint8)
    nb, labb, statb, _cb = cv2.connectedComponentsWithStats(biale, connectivity=4)
    for i in range(1, nb):
        if statb[i, cv2.CC_STAT_AREA] > 0.012 * biale.size:
            tlo |= labb == i
    obiekt = (~tlo).astype(np.uint8)
    obiekt = cv2.morphologyEx(obiekt, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    n, lab, stat, _c = cv2.connectedComponentsWithStats(obiekt, connectivity=8)
    if n > 1:
        pola = stat[1:, cv2.CC_STAT_AREA]
        dobre = [i + 1 for i, p in enumerate(pola) if p >= 0.08 * pola.max()]
        obiekt = np.isin(lab, dobre).astype(np.uint8)
    a = cv2.GaussianBlur(obiekt.astype(np.float32), (3, 3), 0)
    return np.dstack([rgb, (a * 255).astype(np.uint8)])


def ikona512(arkusz, prostokat):
    import cv2
    import numpy as np
    from PIL import Image
    rgb = np.array(Image.open(arkusz).convert("RGB").crop(prostokat))
    rgb = cv2.resize(rgb, (rgb.shape[1] * 3, rgb.shape[0] * 3), interpolation=cv2.INTER_LANCZOS4)
    im = usun_tlo(rgb)
    ys, xs = np.nonzero(im[..., 3] > 128)
    im = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    k = 512 * 0.88 / max(im.shape[:2])
    im = cv2.resize(im, (max(1, int(im.shape[1] * k)), max(1, int(im.shape[0] * k))), interpolation=cv2.INTER_AREA)
    out = np.zeros((512, 512, 4), np.uint8)
    oy, ox = (512 - im.shape[0]) // 2, (512 - im.shape[1]) // 2
    out[oy:oy + im.shape[0], ox:ox + im.shape[1]] = im
    return out


def buduj(poczatek=""):
    from PIL import Image
    os.makedirs(FOLDER, exist_ok=True)
    prz = przedmioty(poczatek)
    plansza = PLANSZA if not poczatek else PLANSZA.replace(".jpg", "_" + poczatek.strip("_") + ".jpg")
    K = 150
    kol = 5
    pl = Image.new("RGB", (kol * K, ((len(prz) + kol - 1) // kol) * K), (58, 52, 70))
    for i, (id_, arkusz, pr, _nazwa) in enumerate(prz):
        im = Image.fromarray(ikona512(arkusz, pr))
        im.save(os.path.join(FOLDER, id_ + ".png"))
        m = im.resize((K - 10, K - 10), Image.LANCZOS)
        pl.paste(m, ((i % kol) * K + 5, (i // kol) * K + 5), m)
    pl.save(plansza, quality=88)
    print("ikony: %d → %s" % (len(prz), os.path.relpath(FOLDER, REPO)))
    print("plansza:", plansza)


def rejestr():
    if not os.path.isfile(REJESTR):
        return {}
    with open(REJESTR, encoding="utf-8") as f:
        return json.load(f).get("obrazy", {})


def main(argv):
    polecenie = argv[1] if len(argv) > 1 else ""
    poczatek = argv[2] if len(argv) > 2 else ""
    if polecenie == "buduj":
        buduj(poczatek)
    elif polecenie == "pliki":
        r = rejestr()
        for id_, _a, _p, _n in przedmioty(poczatek):
            if not (r.get(id_) or {}).get("obraz"):
                print(os.path.join(FOLDER, id_ + ".png"))
    elif polecenie in ("lista", "luau"):
        r = rejestr()
        for id_, _a, _p, nazwa in przedmioty(poczatek):
            nr = (r.get(id_) or {}).get("obraz")
            if polecenie == "lista":
                print("%-34s %s" % (id_, nr or "brak"))
            elif nr:
                print('\t%s = "rbxassetid://%s", -- %s' % (id_, nr, nazwa))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
