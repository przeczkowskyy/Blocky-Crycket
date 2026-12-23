#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Opisy arkuszy VFX: osiem elementów każdej umiejętności (D-326). Z nich powstają polecenia do generatora obrazów,
a potem sesje budują z nich efekt w grze (co znaczy który element: CZYTAJ.md).

    python -B assets/refs/vfx_umiejetnosci/arkusze.py                 # lista: plik, aktor, umiejętność, główny kształt
    python -B assets/refs/vfx_umiejetnosci/arkusze.py las_trunk_slam  # pełne polecenie jednego arkusza
    python -B assets/refs/vfx_umiejetnosci/arkusze.py --przeglad      # plansze zbiorcze przeglad_*.jpg
    python -B assets/refs/vfx_umiejetnosci/arkusze.py --json <plik> <media.json> [klucz…]   # paczki b1, b2… po 12 do generatora

Klucz = nazwa pliku JPG. Pola: aktor i um (jak w silniku), zdj (zdjęcie potwora z media.json), kto i bierz (co z niego
wziąć), nazwa, opis, e (osiem elementów rzędami, od lewej), barwy, nie (gdy zakazy mają być inne niż zwykle).
Kolejność elementów: 1–2 kształt, który gracz ma zapamiętać (bywa, że 2 to drugi stan), 3 lot albo zamach,
4 zbieranie albo wypuszczenie, 5 chwila trafienia, 6 drobiazgi, 7 stan na postaci (albo żart po ciosie), 8 ślad na ziemi.
Umiejętności na siebie: 3 zbieranie, 4 zatrzask, 5 ozdoba, która zostaje, 7 reakcja na cios.
"""
import importlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True

WSTEP = """Make a new VFX reference sheet for a Roblox game. It must look like the next page of the same set as Image 1.

IMAGE 1 is the finished sheet for another monster, a slime. Copy only its art style and its layout. Style: chunky stylized low-poly 3D objects with large, clearly visible flat facets, soft painted colour shifts from facet to facet, bright highlight on the upper left, purple shadow on the lower right, a thin clean outline in a darker tone of the object's own colour, solid opaque saturated colours. Layout: plain flat light grey background (#D9D9D9), exactly 8 separate objects in a grid of 4 columns and 2 rows, one object centred in each cell, filling about 75% of the cell width, wide empty space between the objects, no ground shadows. Do not copy any object from Image 1.
"""
POTWOR = """
IMAGE 2 shows the monster this new sheet is for, {kto}. Take from it only {bierz}. Do not draw the monster itself.
"""
GRACZ = """
The new sheet is for the hero of the game, a small brave cat {dla}. Do not draw the cat.
"""
SRODEK = """
The attack is called {nazwa}: {opis}

Every object is built from a few big simple solid shapes (boxes, wedges, balls, cylinders, cones), so it can be rebuilt from toy blocks. Chunky and readable from far away, no tiny details. Where an object has an EMPTY MIDDLE, only the grey background is visible there, because the hero will stand in that place.

The 8 objects in reading order.

Top row:
1. {0}
2. {1}
3. {2}
4. {3}

Bottom row:
5. {4}
6. {5}
7. {6}
8. {7}

Colours: {barwy}.

{nie}"""
NIE = "No characters, no faces, no eyes, no text, no letters, no numbers, no arrow symbols, no frames, no grid lines, no realistic smoke or fog, no blurry glow, no spiky star shapes, no skulls."

A = {}
for _m in ("las_bagno", "dzungla", "pustynia", "gory", "gracz"):
    try:
        A.update(importlib.import_module("opisy_" + _m).A)
    except ModuleNotFoundError:
        pass


def polecenie(k):
    a = A[k]
    t = WSTEP
    t += (POTWOR if a.get("zdj") else GRACZ).format(**a)
    return t + SRODEK.format(*a["e"], nazwa=a["nazwa"], opis=a["opis"], barwy=a["barwy"], nie=a.get("nie", NIE))


# potwór -> nazwa na planszach zbiorczych
NAZWY = dict(lesny_slime="Leśny Slime", cierniowy_wilk="Cierniowy Wilk", muchomornik="Muchomornik", lesny_troll="Leśny Troll", straznik_lasu="Strażnik Gaju", rechotek="Rechotek",
             bulgotnik="Bulgotnik", klodoklap="Kłodokłap", ropucha_z_chatka="Ropucha z Chatką", straznik_topieli="Strażnik Topieli", zwijogon="Zwijogon", gebokwiat="Gębokwiat",
             kokosowy_silacz="Kokosowy Siłacz", pancernik_ruin="Pancernik Ruin", waz_stu_lian="Wąż Stu Lian", skarabeusz_kulacz="Skarabeusz", piaskowir="Piaskowir",
             skorpion_cierniogon="Skorpion Cierniogon", kamienny_sfinks="Kamienny Sfinks", straznik_klepsydry="Strażnik Klepsydry", baran_dzwonnik="Baran Dzwonnik",
             swistak_skalnik="Świstak Skalnik", orzel_wichroskrzydly="Orzeł Wichroskrzydły", yeti_szronobrody="Yeti Szronobrody", kamienny_pasterz="Kamienny Pasterz",
             wojownik="Wojownik", zwiadowca="Zwiadowca", mag="Mag")
STARE = [("slime_acid_splash", "Acid Splash", "lesny_slime"), ("wilk_thorn_maul", "Thorn Maul", "cierniowy_wilk"), ("muchomor_spore_cloud", "Spore Cloud", "muchomornik")]


def przeglad():
    """Plansze zbiorcze przeglad_<nr>_<kraina>.jpg: trzy arkusze w rzędzie z podpisem."""
    from PIL import Image, ImageDraw, ImageFont
    kat = os.path.dirname(os.path.abspath(__file__))
    f = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 26)
    for nr, (naz, prz) in enumerate((("las_bagno", ("las_", "bagno_")), ("dzungla", ("dzungla_",)), ("pustynia", ("pustynia_",)), ("gory", ("gory_",)), ("gracz", ("gracz_",))), 1):
        el = (STARE if nr == 1 else []) + [(k, a["nazwa"].title(), a["aktor"]) for k, a in A.items() if k.startswith(prz)]
        w, h, pod = 620, 346, 44
        o = Image.new("RGB", (3 * w + 40, -(-len(el) // 3) * (h + pod + 10) + 10), (42, 40, 54))
        d = ImageDraw.Draw(o)
        for i, (k, n, kto) in enumerate(el):
            x, y = 10 + i % 3 * (w + 10), 10 + i // 3 * (h + pod + 10)
            o.paste(Image.open(os.path.join(kat, k + ".jpg")).convert("RGB").resize((w, h), Image.LANCZOS), (x, y))
            d.text((x + 8, y + h + 5), "%s · %s" % (n.replace("'S", "'s"), NAZWY[kto]), font=f, fill=(255, 244, 214))
        p = os.path.join(kat, "przeglad_%d_%s.jpg" % (nr, naz))
        o.save(p, quality=86, optimize=True, progressive=True)
        print(os.path.basename(p), len(el), "arkuszy,", os.path.getsize(p) // 1024, "KB")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ar = sys.argv[1:]
    for k, a in A.items():
        assert len(a["e"]) == 8, k
    if ar == ["--przeglad"]:
        przeglad()
    elif ar[:1] == ["--json"]:
        media, klucze = json.load(open(ar[2], encoding="utf-8")), ar[3:] or list(A)
        w = [{"index": i, "params": {"model": "nano_banana_2_1", "aspect_ratio": "16:9", "resolution": "2k", "thinking_level": "high", "seed": 2212, "count": 1, "use_case": "illustration",
                                     "medias": [{"value": media[x], "role": "image_references"} for x in ("styl", A[k].get("zdj")) if x], "prompt": polecenie(k)}} for i, k in enumerate(klucze)]
        json.dump(dict({"b%d" % (i // 12 + 1): w[i:i + 12] for i in range(0, len(w), 12)}, keys=klucze), open(ar[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(ar[1], len(w), "arkuszy, najdłuższe polecenie", max(len(x["params"]["prompt"]) for x in w), "znaków")
    elif ar:
        print(polecenie(ar[0]))
    else:
        for k, a in A.items():
            print("%-26s %-18s %-22s %s" % (k, a["aktor"], a["um"], a["e"][0].split(":")[0]))


if __name__ == "__main__":
    main()
