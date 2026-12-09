#!/usr/bin/env python3
"""Części Candy Sky do małych elementów (9.12.2026, polecenie Pawła: „podpowiedzi oraz mistrza gier oraz dograjmy
nowe przyciski w naszym stylu do ekranów teleportu jak na makiecie”). Referencje: makiety 12, 26, 27.

Wejście (assets/raw/, poza repozytorium):
  CandyMale/v1_1.png  arkusz 5504 × 3072 na jednolitym fioletowym tle, trzy rzędy:
    1: pigułki pomarańczowa, szara, granatowa, biała
    2: biały dymek, żółta strzałka w dół, żółty klawisz, niebieski okrągły guzik (pad), żółty okrągły guzik (dotyk)
    3: biały pierścień (postęp przytrzymania), kostka, żółte koło ze strzałką powrotu

Wynik: assets/processed/CandyMale/Male*.png i male.json (wymiary) + _podglad_czesci.jpg.

    python tools/male_candy_czesci.py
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
OUT = ROOT / "assets/processed/CandyMale"
RAW = ROOT / "assets/raw/CandyMale/v1_1.png"

# kolejność w rzędach (od lewej) -> (nazwa, wysokość albo szerokość wyniku)
RZEDY = [
    [("MalePigulkaPomaranczowa", "wys", 120), ("MalePigulkaSzara", "wys", 120), ("MalePigulkaGranatowa", "wys", 120),
     ("MalePigulkaBiala", "wys", 120)],
    [("MaleDymek", "wys", 160), ("MaleStrzalkaDol", "szer", 128), ("MaleKlawisz", "szer", 256),
     ("MaleGuzikNiebieski", "szer", 256), ("MaleGuzikZolty", "szer", 256)],
    [("MalePierscien", "szer", 256), ("MaleKostka", "szer", 256), ("MalePowrot", "szer", 256)],
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    a = np.asarray(Image.open(RAW).convert("RGBA")).astype(np.int16)
    tlo_kol = np.median(a[:40, :40, :3].reshape(-1, 3), axis=0)
    # tło: kolor bliski rogu — także zamknięte w środku pierścienia (fiolet nie występuje w żadnym elemencie)
    tlo = np.abs(a[..., :3] - tlo_kol).sum(axis=2) < 70
    tlo = ndimage.binary_dilation(tlo, iterations=3)          # zdejmuje fioletową otoczkę z antyaliasingu
    a[tlo, 3] = 0
    im = Image.fromarray(a.astype(np.uint8), "RGBA")
    boxy = kawalki(im, ~tlo, prog=60000)
    rzedy = {}
    for b in boxy:                                            # rzędy: środki ok. y 540, 1530, 2460
        rzedy.setdefault(int((b[1] + b[3]) / 2 // 1000), []).append(b)
    rzedy = [sorted(r, key=lambda b: b[0]) for _, r in sorted(rzedy.items())]
    assert [len(r) for r in rzedy] == [len(r) for r in RZEDY], [len(r) for r in rzedy]
    dane = {}
    for rz, opis in zip(rzedy, RZEDY):
        for b, (nazwa, tryb, ile) in zip(rz, opis):
            c = im.crop(b)
            if tryb == "wys":
                c = skaluj(c, ile * c.width / c.height, ile)
            else:
                c = skaluj(c, ile, ile * c.height / c.width)
            c.save(OUT / f"{nazwa}.png")
            dane[nazwa] = [c.width, c.height]
    (OUT / "male.json").write_text(json.dumps(dane, indent=1) + "\n", encoding="utf-8")
    for n in dane:
        subprocess.run([sys.executable, "tools/manifest.py", "upsert", n, "category=frame", "status=awaiting_approval",
                        f"processed=assets/processed/CandyMale/{n}.png"], cwd=ROOT, capture_output=True)
    ark = Image.new("RGBA", (1700, 520), (120, 60, 110, 255))
    x, y, rz = 20, 20, 0
    for n in dane:
        z = Image.open(OUT / f"{n}.png").convert("RGBA")
        z.thumbnail((380, 160), Image.LANCZOS)
        if x + z.width > 1680:
            x, y, rz = 20, y + rz + 20, 0
        ark.alpha_composite(z, (x, y))
        x += z.width + 20
        rz = max(rz, z.height)
    ark.convert("RGB").save(OUT / "_podglad_czesci.jpg", quality=90)
    print(json.dumps(dane))


if __name__ == "__main__":
    main()
