#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dalekie tło Pustyni (osobny kontener Workspace/PustyniaPasTlo) — żeby obok pasa nie było pustki.

    python -B swiat/pustynia_pas/tlo.py              # → tlo.json, tlo_znaczniki.json
    python -B swiat/pustynia_pas/tlo.py --sprawdz    # kod 1: pliki nieaktualne albo coś wchodzi w pas krainy
    python -B tools/studio_buduj.py swiat/pustynia_pas/tlo.json --paczka 300
    python -B swiat/biom_las/studio_atrybuty.py --znaczniki swiat/pustynia_pas/tlo_znaczniki.json

Ten sam pomysł co swiat/biomy/dalekie_tlo.py (Las, Bagno, Dżungla; właściciel: Karol), ale w stylu i palecie Pustyni.
Warstwy po obu stronach osi pasa (v = odległość od osi, świat Z = −700 + v):
  ziemia 84–660 → wydmy i butte 94–165 → wielkie mesy i piramidy 180–350 → łagodne wydmy horyzontu 400–620;
  za bramą do Gór (X za końcem krótkiej mapy) pastelowe góry ze śniegiem — zapowiedź następnej krainy.
Bez kolizji i cieni; kolory przechodzą przez generuj.kolor_pod_swiatlo (jak mapa). Wymiary X z krotki/czesci.json.
"""
import json
import math
import os
import random
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from swiat.biblioteka.scena import Scena  # noqa: E402
from swiat.biomy.dalekie_tlo import aabb  # noqa: E402
from swiat.pustynia_pas import generuj  # noqa: E402
from swiat.pustynia_pas.kontekst import PALETA  # noqa: E402
from swiat.pustynia_pas.struktury import mgla  # noqa: E402

KORZEN = "Workspace/PustyniaPasTlo"
OS_Z = -700.0
X0 = 2386.0                      # koniec tła Dżungli (DzunglaPasTlo)
V_PLYTY, V_WOLNE, V_MAX = 84.0, 90.5, 660.0
LIMIT = 700
# kolory warstw skał wg stref krótkiej mapy (X do…): Rolling Dunes, Whirl Flats, Cactus Canyon, Ruiny, Krąg i brama
STREFY = ((2484.0, ("pu_ochra", "pu_koral")), (2572.0, ("pu_lila", "pu_koral_jasny")), (2652.0, ("pu_koral", "pu_ochra")),
          (2716.0, ("pu_ochra_jasna", "pu_koral")), (9e9, ("pu_lila", "pu_ochra_jasna")))


def kolory(x):
    return next(k for gr, k in STREFY if x < gr)


def warstwy(s, rnd, x, z, r, wys, kol, t, n=3, kanciasta=False):
    """Daleka mesa albo butte: n warstw węższych ku górze, polewa na szczycie. n + 1 części."""
    y, ry = -1.0, rnd.uniform(0, 90)
    for i in range(n):
        f = 1.0 - 0.2 * i
        h = (wys + 1.0) * ((0.46, 0.31, 0.23) if n == 3 else (0.6, 0.4))[i]
        k = mgla(s, kol[i % 2], t)
        if kanciasta:
            s.blok("Daleka mesa", (x, y + h / 2.0, z), (2 * r * f, h, 1.5 * r * f), k, rot=(0, ry + 7 * i, 0))
        else:
            s.walec("Daleka mesa", (x, y + h / 2.0, z), r * f, h, k, os="y", rot=(0, ry, 0))
        y += h
    f = 1.0 - 0.2 * (n - 1)
    if kanciasta:
        s.blok("Daleka polewa", (x, y + 0.6, z), (2.1 * r * f, 1.6, 1.6 * r * f), mgla(s, "pu_smietana", t * 0.5), rot=(0, ry + 7 * (n - 1), 0))
    else:
        s.walec("Daleka polewa", (x, y + 0.6, z), r * f * 1.06, 1.6, mgla(s, "pu_smietana", t * 0.5), os="y", rot=(0, ry, 0))


def wydma(s, rnd, x, z, r, wys, t):
    """Wydma-beza: trzy płaskie krążki."""
    y = -0.5
    for i, (fr, fh) in enumerate(((1.0, 0.45), (0.7, 0.32), (0.4, 0.23))):
        h = wys * fh
        s.walec("Daleka wydma", (x + i * 0.05 * r, y + h / 2.0, z), r * fr, h,
                mgla(s, ("pu_piasek_cien", "pu_piasek", "pu_piasek_jasny")[i], t), os="y", rot=(0, rnd.uniform(0, 80), 0))
        y += h


def piramida(s, x, z, a, wys, t):
    """Schodkowa piramida na horyzoncie: 5 stopni w kolorach torcika i złoty czubek. 6 części + czubek z 4 klinów."""
    y = -1.0
    for i, k in enumerate(("pu_koral", "pu_ochra", "pu_lila", "pu_turkus_jasny", "pu_ochra_jasna")):
        h = wys / 6.0
        s.blok("Daleka piramida", (x, y + h / 2.0, z), (a * (1 - 0.17 * i), h, a * (1 - 0.17 * i)), mgla(s, k, t))
        y += h
    s.ostroslup("Daleki czubek", (x, y, z), a * 0.12, a * 0.12, wys / 6.0, mgla(s, "pu_zloto", t * 0.5))


def gora(s, rnd, x, z, a, wys, t):
    """Pastelowa góra ze śniegiem: ostrosłup i śnieżny czubek. 8 części."""
    with s.uklad(pos=(x, -1.0, z), obrot=(0, rnd.uniform(-25, 25), 0)):
        s.ostroslup("Daleka góra", (0, 0, 0), a / 2.0, a / 2.0, wys, mgla(s, rnd.choice(("pu_gora", "pu_gora_lila")), t))
        s.ostroslup("Daleki śnieg", (0, wys * 0.62, 0), a * 0.2, a * 0.2, wys * 0.4, mgla(s, "pu_snieg", t * 0.3))


X1_TLA = 2806.0
X_GOR = 2780.0                   # od tego X stoją Góry (Workspace/GoryPas, GoryPasTlo) i morze chmur zamiast piasku


def buduj(ziarno=161201):
    with open(os.path.join(TU, "krotki", "czesci.json"), encoding="utf-8") as f:
        d = json.load(f)
    # do 23.12.2026: koniec Płyty z krotki/. Od otwarcia Gór płyta Pustyni kończy się na murze bramy (x 2776), a tło ma
    # zostać takie jak było — stąd stała. „Gory” i pas ziemi za bramą zniknęły, bo stoi tam prawdziwa mapa (Workspace/GoryPas)
    x1 = max(X1_TLA, max(aabb(c)[1] for c in d["czesci"] if c[14] == "Płyta"))
    xk = X_GOR
    rnd = random.Random(ziarno)
    s = Scena(KORZEN, PALETA)
    with s.cechy(kolizja=False, cien=False):
        with s.grupa("Ziemia"):
            for zn in (-1, 1):
                for va, vb, k, t in ((V_PLYTY, 220.0, "pu_piasek_cien", 0.1), (220.0, V_MAX, "pu_piasek_cien", 0.35)):
                    s.blok("Daleka ziemia", ((X0 + xk) / 2.0, -0.1, OS_Z + zn * (va + vb) / 2.0), (xk - X0, 0.2, vb - va), mgla(s, k, t))
        for zn, strona in ((-1, "Pn"), (1, "Pd")):
            z = lambda v: OS_Z + zn * v                                                        # noqa: E731
            x, i = X0 + 20.0, 0
            while x < x1 - 6.0:                                                            # blisko: dwa rzędy
                with s.grupa("%s/Blisko_%02d" % (strona, (x - X0) // 110)):
                    if i % 3 == 1:
                        r = rnd.uniform(12.0, 17.0)
                        wydma(s, rnd, x, z(V_WOLNE + r + rnd.uniform(0, 4)), r, rnd.uniform(6, 10), 0.08)
                    else:
                        r = rnd.uniform(8.0, 12.5)
                        warstwy(s, rnd, x, z(V_WOLNE + 1.45 * r + rnd.uniform(0, 8)), r, rnd.uniform(20, 38), kolory(x), 0.1,
                                n=3 if i % 2 else 2, kanciasta=i % 4 == 2)
                    r = rnd.uniform(12.0, 18.0)
                    warstwy(s, rnd, x + rnd.uniform(4, 14), z(rnd.uniform(140, 160)), r, rnd.uniform(34, 54), kolory(x), 0.18,
                            kanciasta=i % 3 == 0)
                x += rnd.uniform(25.0, 31.0)
                i += 1
            x, i = X0 + 48.0, 0
            while x < x1 + 20.0:                                                           # dalej: wielkie mesy i piramidy
                with s.grupa("%s/Dalej_%02d" % (strona, (x - X0) // 150)):
                    if i % 4 == (1 if zn < 0 else 3):
                        a = rnd.uniform(88, 108)
                        piramida(s, x, z(rnd.uniform(285, 315)), a, a * 0.82, 0.3)
                    else:
                        warstwy(s, rnd, x, z(rnd.uniform(200, 235)), rnd.uniform(22, 30), rnd.uniform(48, 72), kolory(x), 0.3,
                                kanciasta=i % 3 == 1)
                        warstwy(s, rnd, x + 34, z(rnd.uniform(290, 345)), rnd.uniform(26, 36), rnd.uniform(62, 92), kolory(x + 34), 0.42)
                x += rnd.uniform(56.0, 68.0)
                i += 1
            with s.grupa(strona + "/Horyzont"):
                x = X0 + 98.0
                while x < x1 + 40.0:
                    wydma(s, rnd, x, z(rnd.uniform(470, 560)), rnd.uniform(70, 96), rnd.uniform(38, 60), 0.5)
                    x += rnd.uniform(105.0, 125.0)
    s.czesci[:] = [c for c in s.czesci if c[2] <= X_GOR + 8.0]                                 # mesy i wydmy za bramą stałyby w chmurach
    generuj.pod_swiatlo_gry(s)
    return s, x1


def kontrola(s, x1):
    bledy = []
    for c in s.czesci:
        if c[14] == "Daleka ziemia":
            continue
        b = aabb(c)
        if c[0] == generuj.WALEC:                        # stojący walec: promień, nie narożniki obróconej skrzynki
            b = (c[2] - c[9] / 2.0, c[2] + c[9] / 2.0, b[2], b[3], c[4] - c[9] / 2.0, c[4] + c[9] / 2.0)
        if b[0] < x1 and b[4] < OS_Z + V_WOLNE - 0.5 and b[5] > OS_Z - V_WOLNE + 0.5:
            bledy.append("w pasie krainy: %s X %.0f Z %.0f" % (c[14], c[2], c[4]))
        if b[0] < X0 - 0.1:
            bledy.append("wchodzi w tło Dżungli: %s X %.0f" % (c[14], c[2]))
    if len(s.czesci) > LIMIT:
        bledy.append("części %d > %d" % (len(s.czesci), LIMIT))
    return bledy


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    s, x1 = buduj()
    grupy = sorted(g[len(KORZEN) + 1:] for g in s.grupy if g.count("/") >= 2 and not g.endswith("/Ziemia"))
    grupy = [g for g in grupy if "/" in g or g == "Gory"]
    zn = {"kontener": KORZEN, "grupy_stale_wczytane": {"grupy": []}, "grupy_niski_detal": {"grupy": grupy}}
    pliki = {os.path.join(TU, "tlo_znaczniki.json"): json.dumps(zn, ensure_ascii=False, indent=1) + "\n",
             os.path.join(TU, "tlo.json"): json.dumps(s.json(), ensure_ascii=False, separators=(",", ":")) + "\n"}
    bledy = kontrola(s, x1)
    if "--sprawdz" in sys.argv:
        for p, t in pliki.items():
            if not os.path.exists(p) or open(p, encoding="utf-8").read() != t:
                bledy.append("nieaktualny: " + os.path.basename(p))
    else:
        for p, t in pliki.items():
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(t)
    print("TŁO PUSTYNI: %d części, %d grup, X %.0f…%.0f" % (len(s.czesci), len(grupy), X0, X_GOR))
    for b in bledy:
        print("BŁĄD:", b)
    return 1 if bledy else 0


if __name__ == "__main__":
    sys.exit(main())
