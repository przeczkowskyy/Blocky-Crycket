#!/usr/bin/env python3
"""Tnie arkusz tabliczek potworów (Higgsfield, 5.12.2026) na 8 osobnych grafik i obrabia je jak resztę assetów.

Arkusz: assets/raw/EnemyNameplates/v1_1.png — 3 banery nazwy (zwykły, rzadki, boss), 4 pastylki (poziom, poziom
groźny, RARE, BOSS) i skrzyżowane miecze, na białym tle, bez napisów (napisy pisze gra).
Wynik: assets/processed/<Nazwa>.png (przezroczyste tło) + wpisy w assets/manifest.json (status processed).

    python tools/tabliczki_potworow_assets.py
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ARKUSZ = ROOT / "assets/raw/EnemyNameplates/v1_1.png"
NAZWY = [["EnemyNameBannerNormal", "EnemyNameBannerRare", "EnemyNameBannerBoss"],
         ["EnemyLevelPillNormal", "EnemyLevelPillDanger", "EnemyRankPillRare", "EnemyRankPillBoss"],
         ["EnemyFightSwords"]]
OPIS = {"EnemyNameBannerNormal": "tabliczka potwora: baner nazwy, zwykły (niebieski)",
        "EnemyNameBannerRare": "tabliczka potwora: baner nazwy, rzadki (zielony z gwiazdką)",
        "EnemyNameBannerBoss": "tabliczka potwora: baner nazwy, boss (fioletowy z koroną)",
        "EnemyLevelPillNormal": "tabliczka potwora: pastylka poziomu (kremowa)",
        "EnemyLevelPillDanger": "tabliczka potwora: pastylka poziomu, groźny (czerwona)",
        "EnemyRankPillRare": "tabliczka potwora: znaczek RARE (żółty z gwiazdką)",
        "EnemyRankPillBoss": "tabliczka potwora: znaczek BOSS (fioletowy z koroną)",
        "EnemyFightSwords": "tabliczka potwora: skrzyżowane miecze (walka trwa)"}


def pasma(zajete, przerwa):
    """Odcinki [a, b) z True, rozdzielone co najmniej `przerwa` pustymi pozycjami."""
    wynik, start, pusto = [], None, 0
    for i, z in enumerate(zajete):
        if z:
            if start is None:
                start = i
            pusto = 0
        elif start is not None:
            pusto += 1
            if pusto >= przerwa:
                wynik.append((start, i - pusto + 1))
                start, pusto = None, 0
    if start is not None:
        wynik.append((start, len(zajete) - pusto))
    return wynik


def main():
    im = Image.open(ARKUSZ).convert("RGB")
    a = np.asarray(im)
    maska = a.min(axis=2) < 232
    wiersze = pasma(maska.sum(axis=1) > 3, 40)
    assert len(wiersze) == len(NAZWY), "rzędów %d zamiast %d" % (len(wiersze), len(NAZWY))
    for (y0, y1), nazwy in zip(wiersze, NAZWY):
        kolumny = pasma(maska[y0:y1].sum(axis=0) > 2, 12)
        assert len(kolumny) == len(nazwy), "w rzędzie %s sztuk %d zamiast %d" % (nazwy, len(kolumny), len(nazwy))
        for (x0, x1), nazwa in zip(kolumny, nazwy):
            sub = maska[y0:y1, x0:x1]
            yy = np.where(sub.any(axis=1))[0]
            m = 10
            pole = (max(x0 - m, 0), max(y0 + yy[0] - m, 0), min(x1 + m, im.width), min(y0 + yy[-1] + 1 + m, im.height))
            surowy = ARKUSZ.parent / (nazwa + ".png")
            im.crop(pole).save(surowy)
            wyj = ROOT / "assets/processed" / (nazwa + ".png")
            r = subprocess.run([sys.executable, str(ROOT / "tools/process_image.py"), str(surowy), str(wyj), "--category", "frame"],
                               capture_output=True, text=True, encoding="utf-8")
            if r.returncode != 0:
                print(nazwa, "BŁĄD obróbki:", (r.stdout + r.stderr)[-300:])
                return 1
            w = Image.open(wyj)
            subprocess.run([sys.executable, str(ROOT / "tools/manifest.py"), "upsert", nazwa, "category=frame", "status=processed",
                            "processed=assets/processed/%s.png" % nazwa, "raw=assets/raw/EnemyNameplates",
                            "notes=%s; arkusz nano_banana_2_1, 1 wariant, ref KeyArt; prompt w assets/raw/EnemyNameplates/prompt.txt"
                            % OPIS[nazwa]], capture_output=True, text=True, encoding="utf-8")
            print("%-24s %4d x %-4d %s" % (nazwa, w.width, w.height, w.mode))
    return 0


if __name__ == "__main__":
    sys.exit(main())
