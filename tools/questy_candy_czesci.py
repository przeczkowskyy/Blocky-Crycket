#!/usr/bin/env python3
"""Części Candy Sky do tablicy questów (10.12.2026, polecenie Pawła: „musimy jeszcze zrobić tę kartę questów
u karczmarza, bo dalej widzę starą, więc możesz wygenerować nową kartę i ją podmienić”). Referencja: makieta 25.

Wejście (assets/raw/, poza repozytorium):
  CandyQuesty/v1_1.png  arkusz 5504 × 3072 (Higgsfield, Nano Banana 2.1) na jednolitym fioletowym tle:
    biała karta wiersza, jasnoniebieski panel lewej kolumny, medalion ze słońcem, słońce, puchar,
    trzy paski (granatowy tor, zielone i żółte wypełnienie), pigułki szara (DONE) i niebieska (UNTRACK)

Części rozpoznaje po położeniu (środek najbliższy oczekiwanemu), nie po rzędach — panel jest wysoki.
Wynik: assets/processed/CandyQuesty/Quest*.png, questy.json (wymiary) i _podglad_czesci.jpg.

    python tools/questy_candy_czesci.py
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eq_candy_okno import skaluj  # noqa: E402
from indeks_sklep_candy_czesci import kawalki  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/processed/CandyQuesty"
RAW = ROOT / "assets/raw/CandyQuesty/v1_1.png"

# nazwa -> (oczekiwany środek w podglądzie 1600 × 900, tryb, wymiar wyniku)
CZESCI = {
    "QuestWiersz": ((630, 168), "szer", 1200),
    "QuestPanel": ((1372, 310), "szer", 330),
    "QuestMedal": ((283, 438), "szer", 256),
    "QuestSlonce": ((612, 440), "szer", 256),
    "QuestPuchar": ((925, 440), "szer", 256),
    "QuestPasekTor": ((312, 633), "wys", 60),
    "QuestPasekZielony": ((800, 633), "wys", 60),
    "QuestPasekZolty": ((1288, 633), "wys", 60),
    "QuestPigulkaSzara": ((428, 780), "wys", 120),
    "QuestPigulkaNiebieska": ((1172, 780), "wys", 120),
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    a = np.asarray(Image.open(RAW).convert("RGBA")).astype(np.int16)
    sx, sy = a.shape[1] / 1600, a.shape[0] / 900
    tlo_kol = np.median(a[:40, :40, :3].reshape(-1, 3), axis=0)
    tlo = np.abs(a[..., :3] - tlo_kol).sum(axis=2) < 70
    tlo = ndimage.binary_dilation(tlo, iterations=3)          # zdejmuje fioletową otoczkę z antyaliasingu
    a[tlo, 3] = 0
    im = Image.fromarray(a.astype(np.uint8), "RGBA")
    boxy = kawalki(im, ~tlo, prog=60000)
    assert len(boxy) == len(CZESCI), len(boxy)
    dane, wolne = {}, list(boxy)
    for nazwa, ((cx, cy), tryb, ile) in CZESCI.items():
        b = min(wolne, key=lambda b: ((b[0] + b[2]) / 2 - cx * sx) ** 2 + ((b[1] + b[3]) / 2 - cy * sy) ** 2)
        wolne.remove(b)
        c = im.crop(b)
        if tryb == "wys":
            c = skaluj(c, ile * c.width / c.height, ile)
        else:
            c = skaluj(c, ile, ile * c.height / c.width)
        c.save(OUT / f"{nazwa}.png")
        dane[nazwa] = [c.width, c.height]
    (OUT / "questy.json").write_text(json.dumps(dane, indent=1) + "\n", encoding="utf-8")
    for n in dane:
        subprocess.run([sys.executable, "tools/manifest.py", "upsert", n, "category=frame", "status=awaiting_approval",
                        f"processed=assets/processed/CandyQuesty/{n}.png"], cwd=ROOT, capture_output=True)
    ark = Image.new("RGBA", (1700, 620), (120, 60, 110, 255))
    x, y, rz = 20, 20, 0
    for n in dane:
        z = Image.open(OUT / f"{n}.png").convert("RGBA")
        z.thumbnail((800, 200), Image.LANCZOS)
        if x + z.width > 1680:
            x, y, rz = 20, y + rz + 20, 0
        ark.alpha_composite(z, (x, y))
        x += z.width + 20
        rz = max(rz, z.height)
    ark.convert("RGB").save(OUT / "_podglad_czesci.jpg", quality=90)
    print(json.dumps(dane))


if __name__ == "__main__":
    main()
