#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dalekie tło Gór (osobny kontener Workspace/GoryPasTlo): morze chmur ze szczytami po prawej, wielkie szczyty za granią
po lewej, grań na styku z Pustynią i lodowe szczyty za Bramą Lodowca.

    python -B swiat/gory_pas/tlo.py              # → tlo.json, tlo_znaczniki.json
    python -B swiat/gory_pas/tlo.py --sprawdz    # kod 1: pliki nieaktualne albo coś wchodzi w pas krainy
    python -B tools/studio_buduj.py swiat/gory_pas/tlo.json --paczka 300
    python -B swiat/biom_las/studio_atrybuty.py --znaczniki swiat/gory_pas/tlo_znaczniki.json

Płaszczyznę chmur do horyzontu daje swiat/miasteczko_bazar/otoczenie.py (kolumna „Góry”, wierzch −7,6). Tu są tylko
kłęby i szczyty. Bez kolizji i cieni; im dalej, tym bliżej barwy powietrza. Wymiary X z krotki/czesci.json.
"""
import json
import os
import random
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from swiat.biblioteka.scena import KULA, Scena  # noqa: E402
from swiat.biomy.dalekie_tlo import aabb  # noqa: E402
from swiat.gory_pas import bryly, swiatlo  # noqa: E402
from swiat.gory_pas.kontekst import CHMURY_Y, PALETA  # noqa: E402

KORZEN = "Workspace/GoryPasTlo"
OS_Z = -700.0
V_WOLNE = 92.0                   # części krótkiej mapy sięgają |v| 86
LIMIT = 620
POWIETRZE = "D6E4F7"             # do tego koloru zmierza wszystko, co daleko
Y_CHMUR = -7.6


def mgla(s, kolor, t):
    h = s.paleta.get(kolor, kolor)
    a, b = [int(h[i:i + 2], 16) for i in (0, 2, 4)], [int(POWIETRZE[i:i + 2], 16) for i in (0, 2, 4)]
    return "%02X%02X%02X" % tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b))


def szczyt(s, rnd, x, z, szer, wys, t, lod=False, snieg=0.42):
    """Turnia ze śnieżną czapą: 8 klinów. t = ile powietrza w kolorze."""
    if lod:
        kol = tuple(mgla(s, k, t) for k in ("go_lod", "go_lod_ciemny", "go_lod_ciemny", "go_lod"))
    else:
        kol = tuple(mgla(s, k, t) for k in ("go_skala_jasna", "go_skala", "go_skala_cien", "go_skala"))
    bryly.turnia(s, rnd, x, z, Y_CHMUR - 4.0, szer, szer * rnd.uniform(0.75, 1.0), wys, czubek=(rnd.uniform(-0.45, 0.45), rnd.uniform(-0.3, 0.3)),
                 kolory=kol, snieg=snieg, ry=rnd.uniform(-30, 30), nazwa="Daleki szczyt", snieg_kolor=mgla(s, "go_snieg", t * 0.3))


def klab(s, rnd, x, z, d, t):
    """Kłąb chmur: duża kula i mniejsza obok, obie w połowie zanurzone."""
    k = mgla(s, "go_chmura", t)
    s.kula("Daleki kłąb", (x, Y_CHMUR - d * 0.18, z), d, k)
    s.kula("Daleki kłąb", (x + d * rnd.choice((-0.55, 0.55)), Y_CHMUR - d * 0.16, z + rnd.uniform(-0.2, 0.2) * d), d * 0.62, k)


def buduj(ziarno=231223):
    with open(os.path.join(TU, "krotki", "czesci.json"), encoding="utf-8") as f:
        d = json.load(f)
    plyty = [aabb(c) for c in d["czesci"] if c[14] == "Płyta"]
    x0, x1 = min(b[0] for b in plyty), max(b[1] for b in plyty)
    rnd = random.Random(ziarno)
    s = Scena(KORZEN, paleta=PALETA)
    with s.cechy(kolizja=False, cien=False):
        # prawa strona (za urwiskiem): trzy rzędy szczytów wyrastających z chmur, przerwy na oddech
        for nazwa, v0, v1, krok, szer, wys, t in (("Blisko", 118, 175, 84, (34, 48), (30, 52), 0.12), ("Dalej", 240, 340, 118, (70, 104), (78, 120), 0.34),
                                                  ("Horyzont", 460, 600, 176, (150, 210), (125, 175), 0.58)):
            x, i = x0 + 40.0, 0
            while x < x1 + 120.0:
                with s.grupa("Pd/%s_%02d" % (nazwa, int(x - x0) // 160)):
                    if nazwa != "Blisko" or i % 3 != 2:
                        szczyt(s, rnd, x, OS_Z + rnd.uniform(v0, v1), rnd.uniform(*szer), rnd.uniform(*wys), t)
                x += krok * rnd.uniform(0.85, 1.2)
                i += 1
        for v0, v1, krok, sr, t in ((104, 132, 30, (18, 28), 0.0), (165, 240, 52, (34, 52), 0.1), (330, 450, 110, (70, 105), 0.25)):
            x = x0 + 34.0 + sr[1] * 0.9
            while x < x1 + 60.0:
                with s.grupa("Pd/Chmury_%02d" % (int(x - x0) // 160)):
                    klab(s, rnd, x, OS_Z + rnd.uniform(v0, v1), rnd.uniform(*sr), t)
                x += krok * rnd.uniform(0.8, 1.25)
        # lewa strona: za granią krainy tylko wielkie szczyty (niższych i tak nie widać)
        for nazwa, v0, v1, krok, szer, wys, t in (("Dalej", 190, 260, 116, (110, 150), (130, 170), 0.3), ("Horyzont", 400, 520, 190, (190, 250), (190, 240), 0.55)):
            x = x0 + 60.0
            while x < x1 + 90.0:
                with s.grupa("Pn/%s_%02d" % (nazwa, int(x - x0) // 160)):
                    szczyt(s, rnd, x, OS_Z - rnd.uniform(v0, v1), rnd.uniform(*szer), rnd.uniform(*wys), t)
                x += krok * rnd.uniform(0.85, 1.15)
        # styk z Pustynią: grań zasłania brzeg piasku nad chmurami
        for zn, strona in ((1, "Pd"), (-1, "Pn")):
            v = 138.0
            while v < 640.0:
                r = 0.09 * v + 24.0
                with s.grupa("%s/Styk" % strona):
                    szczyt(s, rnd, x0 + 14.0 + r * 0.55, OS_Z + zn * v, r * 2.0, r * rnd.uniform(1.0, 1.5), min(0.5, 0.05 + v / 1200.0))
                v += r * 1.15
        # za Bramą Lodowca: lodowe szczyty — cel na końcu Szlaku
        with s.grupa("Lodowiec"):
            for v, dx, szer, wys in ((-78, 96, 84, 72), (4, 150, 120, 118), (82, 92, 78, 62), (-190, 150, 120, 110), (186, 170, 130, 104)):
                szczyt(s, rnd, x1 + dx, OS_Z + v, szer, wys, 0.16, lod=True, snieg=0.3)
            for v in (-120, -46, 40, 118):
                klab(s, rnd, x1 + 48 + rnd.uniform(0, 14), OS_Z + v, rnd.uniform(26, 36), 0.05)
    swiatlo.pod_swiatlo_gry(s)
    return s, x0, x1


def kontrola(s, x0, x1):
    bledy = []
    for c in s.czesci:
        b = aabb(c)
        if c[0] == KULA:                                  # aabb liczy skrzynkę; kula jest mniejsza
            r = c[8] / 2.0
            b = (c[2] - r, c[2] + r, c[3] - r, c[3] + r, c[4] - r, c[4] + r)
        if b[0] < x1 + 4.0 and b[4] < OS_Z + V_WOLNE - 6.0 and b[5] > OS_Z - V_WOLNE + 6.0:
            bledy.append("w pasie krainy: %s X %.0f Z %.0f" % (c[14], c[2], c[4]))
        # szczyt na styku może stać stopą na piasku (góra na skraju pustyni), chmura nie
        if b[0] < x0 - (80.0 if c[14].startswith("Daleki szczyt") else 0.0):
            bledy.append("wchodzi na piasek Pustyni: %s X %.0f (od %.0f)" % (c[14], c[2], b[0]))
    if len(s.czesci) > LIMIT:
        bledy.append("części %d > %d" % (len(s.czesci), LIMIT))
    return bledy


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    s, x0, x1 = buduj()
    grupy = sorted(g[len(KORZEN) + 1:] for g in s.grupy if g.count("/") >= 2)
    zn = {"kontener": KORZEN, "grupy_stale_wczytane": {"grupy": []}, "grupy_niski_detal": {"grupy": grupy}}
    pliki = {os.path.join(TU, "tlo_znaczniki.json"): json.dumps(zn, ensure_ascii=False, indent=1) + "\n",
             os.path.join(TU, "tlo.json"): json.dumps(s.json(), ensure_ascii=False, separators=(",", ":")) + "\n"}
    bledy = kontrola(s, x0, x1)
    for p, t in pliki.items():
        if "--sprawdz" in sys.argv:
            if not os.path.exists(p) or open(p, encoding="utf-8").read() != t:
                bledy.append("nieaktualny: " + os.path.basename(p))
        else:
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(t)
    print("TŁO GÓR: %d części, %d grup, X %.0f…%.0f, chmury na y %.1f (morze chmur mapy: %.1f)" % (len(s.czesci), len(grupy), x0, x1, Y_CHMUR, CHMURY_Y))
    for b in bledy:
        print("BŁĄD:", b)
    return 1 if bledy else 0


if __name__ == "__main__":
    sys.exit(main())
