#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Czapka Mikołaja dla mieszkańców miasteczka (D-335, Karol 24.12.2026) — gładki model zamiast krążków z klocków.

    python -B swiat/postacie/czapka_mikolaja.py            # model, mapa koloru i plansza (Blender, ok. 30 s)
    python -B swiat/postacie/czapka_mikolaja_roblox.py     # wgranie i wzór w ReplicatedStorage/SwietaCzapka

Wynik: swiat/postacie/wynik/czapka_mikolaja/ (czapka_mikolaja.glb, czapka_mikolaja_kolor.png, plansza.jpg).
"""
import os
import subprocess
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, REPO)
WYNIK = os.path.join(TU, "wynik", "czapka_mikolaja")


def main():
    from PIL import Image
    from swiat.biblioteka.podglad import blender_exe, zajmij_blender, zwolnij_blender
    os.makedirs(WYNIK, exist_ok=True)
    blokada = zajmij_blender()
    try:
        r = subprocess.run([blender_exe(), "-b", "--factory-startup", "--python-exit-code", "1", "--python",
                            os.path.join(TU, "czapka_mikolaja_blender.py"), "--", WYNIK],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    finally:
        zwolnij_blender(blokada)
    if r.returncode != 0:
        print(r.stdout[-1500:], r.stderr[-1500:])
        return 1
    print("\n".join(w for w in r.stdout.splitlines() if w.startswith("CZAPKA")))
    widoki = [os.path.join(WYNIK, "_widok%d.png" % i) for i in range(4)]
    obrazy = [Image.open(w).convert("RGB") for w in widoki]
    plansza = Image.new("RGB", (sum(o.width for o in obrazy), obrazy[0].height))
    x = 0
    for o in obrazy:
        plansza.paste(o, (x, 0))
        x += o.width
    plansza.save(os.path.join(WYNIK, "plansza.jpg"), quality=90)
    for w in widoki:
        os.remove(w)
    return 0


if __name__ == "__main__":
    sys.exit(main())
