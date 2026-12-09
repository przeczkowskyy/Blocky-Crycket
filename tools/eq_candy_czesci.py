#!/usr/bin/env python3
"""Części okna ekwipunku Candy Sky (makieta 02, D-255): sylwetki pustych slotów jako białe kształty z przezroczystością.

Źródła: arkusz okna z generacji (assets/makiety/candy-sky/kod/wejscie/okno_eq.png — hełm, zbroja, rękawice, buty, broń,
tarcza, naszyjnik, pas, pierścień) i gotowa makieta (02_ekwipunek.jpg — talizman). W grze sylwetka leży na pustym
kafelku (CandySlotEmpty) i dostaje kolor przez ImageColor3, więc jedna grafika pasuje do każdego tła.

    python tools/eq_candy_czesci.py            assets/processed/CandyEq/EqSylwetka<Slot>.png + _podglad.jpg + wpisy w manifeście
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/processed/CandyEq"
ARK = ROOT / "assets/makiety/candy-sky/kod/wejscie/okno_eq.png"   # 2752 × 1536
MAK = ROOT / "assets/makiety/candy-sky/02_ekwipunek.jpg"          # 1920 × 1080
K = 2752 / 2576  # współrzędne poniżej zmierzone na podglądzie 2576 px
# slot -> (źródło, x0, y0, x1, y1) całego kafelka
SLOTY = {
    "Helmet": (ARK, 183 * K, 312 * K, 333 * K, 462 * K), "Chest": (ARK, 183 * K, 486 * K, 333 * K, 636 * K),
    "Gloves": (ARK, 183 * K, 660 * K, 333 * K, 810 * K), "Boots": (ARK, 183 * K, 833 * K, 333 * K, 983 * K),
    "Weapon": (ARK, 356 * K, 833 * K, 505 * K, 983 * K), "OffHand": (ARK, 528 * K, 833 * K, 678 * K, 983 * K),
    "Amulet": (ARK, 899 * K, 312 * K, 1049 * K, 462 * K), "Belt": (ARK, 899 * K, 486 * K, 1049 * K, 636 * K),
    "Ring": (ARK, 899 * K, 660 * K, 1049 * K, 810 * K), "Trinket": (MAK, 705, 620, 803, 718),
}
BOK = 160


def sylwetka(zrodlo, x0, y0, x1, y1):
    im = Image.open(zrodlo).convert("RGB")
    w, h = x1 - x0, y1 - y0
    m = 0.15  # bez obwódki kafelka i jego cienia
    kaf = im.crop((round(x0 + w * m), round(y0 + h * m), round(x1 - w * m), round(y1 - h * m)))
    a = np.asarray(kaf).astype(np.float32)
    jasnosc = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    tlo = np.percentile(jasnosc, 75)        # wypełnienie kafelka (większość pikseli)
    ciemne = np.percentile(jasnosc, 3)      # sylwetka
    if tlo - ciemne < 8:
        raise SystemExit(f"brak sylwetki w {zrodlo.name} {x0:.0f},{y0:.0f}")
    alfa = np.clip((tlo - 4 - jasnosc) / max(1.0, (tlo - 4 - ciemne) * 0.55), 0, 1)
    obraz = Image.fromarray((alfa * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
    ramka = obraz.point(lambda v: 255 if v > 40 else 0).getbbox()
    obraz = obraz.crop(ramka)
    k = (BOK - 8) / max(obraz.size)
    obraz = obraz.resize((max(1, round(obraz.width * k)), max(1, round(obraz.height * k))), Image.LANCZOS)
    wynik = Image.new("RGBA", (BOK, BOK), (255, 255, 255, 0))
    biala = Image.new("RGBA", obraz.size, (255, 255, 255, 255))
    biala.putalpha(obraz)
    wynik.alpha_composite(biala, ((BOK - obraz.width) // 2, (BOK - obraz.height) // 2))
    return wynik


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    plansza = Image.new("RGB", (len(SLOTY) * (BOK + 12) + 12, BOK + 24), (196, 226, 247))
    for i, (slot, (zr, *r)) in enumerate(SLOTY.items()):
        s = sylwetka(zr, *r)
        s.save(OUT / f"EqSylwetka{slot}.png")
        barwna = Image.new("RGBA", s.size, (150, 186, 216, 255))
        barwna.putalpha(s.getchannel("A"))
        plansza.paste(barwna, (12 + i * (BOK + 12), 12), barwna)
        subprocess.run([sys.executable, "tools/manifest.py", "upsert", f"EqSylwetka{slot}", "category=icon",
                        "status=awaiting_approval", f"processed=assets/processed/CandyEq/EqSylwetka{slot}.png"],
                       cwd=ROOT, capture_output=True)
    plansza.save(OUT / "_podglad.jpg", quality=90)
    print("ok", OUT, len(SLOTY))


if __name__ == "__main__":
    main()
