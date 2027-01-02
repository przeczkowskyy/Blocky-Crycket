#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Boczne zakładki plecaka w dwóch kolorach: żółta = wybrana, niebieska = pozostałe (jak w reszcie okien gry).

Karol 1.01.2027 (uwagi z gry): „Kolory zakładek”. Do 2.01.2027 każda zakładka miała stały kolor (broń żółta, pancerz
niebieski, biżuteria różowa, reszta szara), więc broń zawsze wyglądała na wybraną. Nic nie jest generowane: ikony
i płytki są wycięte z istniejących grafik `assets/processed/CandyEq/EqZakladka*.png` (płytka żółta z broni, niebieska
z pancerza; pod ikoną kolor wiersza uzupełniony z lewej i prawej strony).

    python -B tools/eq_zakladki_kolory.py [--podglad <plik.jpg>]
Zapisuje sześć brakujących wersji: EqZakladka<Kategoria><Zolta|Niebieska>.png (broń żółta i pancerz niebieski już są).
"""
import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
KAT = ROOT / "assets/processed/CandyEq"
KATEGORIE = ("Weapons", "Armor", "Jewelry", "Others")
GOTOWE = {("Weapons", "Zolta"): "EqZakladkaWeapons", ("Armor", "Niebieska"): "EqZakladkaArmor"}
CIEMNE = 62      # jasność obrysu ikony i płytki
BRZEG = 3        # px: miękki brzeg obrysu ikony


def wczytaj(k):
    return np.asarray(Image.open(KAT / f"EqZakladka{k}.png").convert("RGBA")).astype(np.float64)


def jasnosc(a):
    return a[..., :3] @ np.array([0.299, 0.587, 0.114])


def maska_ikony(a):
    """Wnętrze razem z obrysem: ciemne plamy, które nie są obrysem samej płytki, z wypełnionymi otworami."""
    ciemne = (jasnosc(a) < CIEMNE) & (a[..., 3] > 200)
    e, n = ndimage.label(ciemne, np.ones((3, 3)))
    h, w = ciemne.shape
    brzegowe = set(np.unique(np.concatenate([e[:12].ravel(), e[-12:].ravel(), e[:, -12:].ravel()]))) - {0}
    m = np.zeros_like(ciemne)
    for i in range(1, n + 1):
        if i not in brzegowe and (e == i).sum() > 40:
            m |= e == i
    m = ndimage.binary_fill_holes(m)
    e, n = ndimage.label(m, np.ones((3, 3)))
    najw = 1 + int(np.argmax([(e == i).sum() for i in range(1, n + 1)]))
    return e == najw


def plytka(k):
    """Płytka bez ikony: w każdym wierszu pod ikoną przejście koloru z lewej na prawą stronę."""
    a = wczytaj(k)
    m = ndimage.binary_dilation(maska_ikony(a), iterations=BRZEG + 2)
    w = a.copy()
    for y in np.where(m.any(axis=1))[0]:
        xs = np.where(m[y])[0]
        x0, x1 = xs.min(), xs.max()
        lewy, prawy = np.median(a[y, x0 - 6:x0, :3], axis=0), np.median(a[y, x1 + 1:x1 + 7, :3], axis=0)
        t = np.linspace(0, 1, x1 - x0 + 1)[:, None]
        w[y, x0:x1 + 1, :3] = lewy * (1 - t) + prawy * t
    gladkie = np.stack([ndimage.gaussian_filter(w[..., c], (5, 1.5)) for c in range(3)], axis=-1)
    waga = ndimage.gaussian_filter(m.astype(float), 1.2)[..., None]
    w[..., :3] = w[..., :3] * (1 - waga) + gladkie * waga
    return w


def ikona(k):
    """Kolor i krycie samej ikony; miękki brzeg obrysu liczony z tego, ile płytki prześwituje."""
    a, tlo = wczytaj(k), plytka(k)
    m = maska_ikony(a)
    krycie = m.astype(float)
    okolica = ndimage.binary_dilation(m, iterations=BRZEG) & ~m
    la, lt = jasnosc(a), jasnosc(tlo)
    krycie[okolica] = np.clip((lt[okolica] - la[okolica]) / np.maximum(lt[okolica] - 12, 1), 0, 1)
    kolor = a[..., :3].copy()
    kolor[okolica] = (12, 10, 14)
    return kolor, krycie


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--podglad")
    arg = ap.parse_args()
    plytki = {"Zolta": plytka("Weapons"), "Niebieska": plytka("Armor")}
    obrazy = {}
    for k in KATEGORIE:
        kolor, krycie = ikona(k)
        h, w = krycie.shape
        for barwa, p in plytki.items():
            nazwa = GOTOWE.get((k, barwa))
            if nazwa:
                obrazy[k, barwa] = Image.open(KAT / f"{nazwa}.png").convert("RGBA")
                continue
            tlo = Image.fromarray(np.clip(p, 0, 255).astype(np.uint8), "RGBA")
            # szerokości oryginałów różnią się o najwyżej 5 px; przycisk w oknie ma wymiar swojej kategorii
            tlo = np.asarray(tlo.resize((w, h), Image.LANCZOS)).astype(np.float64) if tlo.size != (w, h) else p.copy()
            tlo[..., :3] = tlo[..., :3] * (1 - krycie[..., None]) + kolor * krycie[..., None]
            im = Image.fromarray(np.clip(tlo, 0, 255).astype(np.uint8), "RGBA")
            nazwa = f"EqZakladka{k}{barwa}"
            im.save(KAT / f"{nazwa}.png")
            subprocess.run([sys.executable, "tools/manifest.py", "upsert", nazwa, "category=frame", "status=processed",
                            f"processed=assets/processed/CandyEq/{nazwa}.png", "raw=assets/processed/CandyEq",
                            "usage=boczna zakładka plecaka w oknie ekwipunku (żółta = wybrana, niebieska = pozostałe)",
                            "notes=złożona z istniejących grafik: tools/eq_zakladki_kolory.py, 2.01.2027"],
                           cwd=ROOT, capture_output=True, check=True)
            obrazy[k, barwa] = im
            print(nazwa, im.size)
    if arg.podglad:
        ark = Image.new("RGBA", (4 * 290, 2 * 245), (90, 78, 92, 255))
        for i, k in enumerate(KATEGORIE):
            for j, b in enumerate(("Zolta", "Niebieska")):
                ark.alpha_composite(obrazy[k, b], (10 + i * 290, 7 + j * 245))
        ark.convert("RGB").save(arg.podglad, quality=93)


if __name__ == "__main__":
    main()
