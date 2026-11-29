#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kreskówkowe niebo B&C (sesja główna 29.11.2026, Karol: „walić standardowe niebo Roblox i dodać jakieś ciekawsze,
na jakiś taki kreskówkowy styl”; Paweł: „taki kreskówkowy styl”).

Sześć ścian skyboxa liczonych z KIERUNKU patrzenia (dla każdego piksela ściany wektor z środka sześcianu), więc
ściany schodzą się bez szwów niezależnie od tego, która jest która — o ile przypisanie ścian do kierunków zgadza się
z Robloxem (MAPA niżej; sprawdzone zrzutami w Studio, patrz README).

Wygląd: nasycony błękit — jaśniejszy, prawie miętowy przy horyzoncie, głęboki w zenicie; duże puchate chmury
w dwóch tonach (biel u góry, chłodny lawendowy cień u dołu, płaski spód), cienka ciemniejsza krawędź jak kreska,
pas drobnych chmurek nisko nad horyzontem. Wynik deterministyczny (ziarno).

    python -B swiat/niebo/niebo_kreskowka.py                  # 6 × PNG 1024 do assets/processed/Niebo/
    python -B swiat/niebo/niebo_kreskowka.py --bok 256 --wyj <katalog>   # szybki podgląd
    python -B swiat/niebo/niebo_kreskowka.py --plansza <plik.png>         # rozłożony sześcian (krzyż) do obejrzenia
"""
import argparse
import math
import os

import numpy as np
from PIL import Image

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
WYJ = os.path.join(REPO, "assets", "processed", "Niebo")

# Kierunek piksela (u w prawo, v w górę obrazu, oba −1…1) dla ściany; świat Robloxa: Y w górę, kamera domyślnie
# patrzy w −Z, prawo = +X. Ściana „przód” = patrząc w −Z.
# UWAGA (sprawdzone zrzutami w Studio 29.11.2026): Roblox pokazuje SkyboxLf po stronie +X, a SkyboxRt po stronie −X —
# odwrotnie niż nazwy plików niżej. Wdrożenie: właściwości Sky według ROBLOX (Lf ← Niebo_Rt, Rt ← Niebo_Lf).
# Lighting.NieboKreskowka (29.11.2026); stare niebo Robloxa leży w ServerStorage.KopieLighting_2911.
ROBLOX = {"SkyboxFt": "Niebo_Ft", "SkyboxBk": "Niebo_Bk", "SkyboxLf": "Niebo_Rt", "SkyboxRt": "Niebo_Lf",
          "SkyboxUp": "Niebo_Up", "SkyboxDn": "Niebo_Dn"}
MAPA = {
    "Ft": lambda u, v: (u, v, -np.ones_like(u)),
    "Rt": lambda u, v: (np.ones_like(u), v, u),
    "Bk": lambda u, v: (-u, v, np.ones_like(u)),
    "Lf": lambda u, v: (-np.ones_like(u), v, -u),
    "Up": lambda u, v: (u, np.ones_like(u), v),
    "Dn": lambda u, v: (u, -np.ones_like(u), -v),
}

ZENIT = np.array([46, 132, 232], np.float32) / 255
SRODEK = np.array([92, 178, 246], np.float32) / 255
HORYZONT = np.array([196, 238, 255], np.float32) / 255
DOL = np.array([150, 205, 232], np.float32) / 255
BIEL = np.array([255, 255, 255], np.float32) / 255
CIEN = np.array([196, 206, 240], np.float32) / 255
KRESKA = np.array([140, 156, 214], np.float32) / 255


def _kierunki(bok, sciana):
    t = (np.arange(bok, dtype=np.float32) + 0.5) / bok * 2 - 1
    u, v = np.meshgrid(t, -t)          # wiersz 0 = góra obrazu → v = +1
    x, y, z = MAPA[sciana](u, v)
    n = np.sqrt(x * x + y * y + z * z)
    return np.stack([x / n, y / n, z / n], -1)


def _wektor(az, el):
    a, e = math.radians(az), math.radians(el)
    return np.array([math.cos(e) * math.sin(a), math.sin(e), -math.cos(e) * math.cos(a)], np.float32)


def chmury(ziarno=29):
    """Lista chmur: (lista kłębów (wektor, promień w radianach), wysokość spodu w stopniach)."""
    rng = np.random.default_rng(ziarno)
    wynik = []
    az = rng.uniform(0, 360)
    for i in range(9):                                    # duże kłębiaste chmury, rozłożone wokół
        az += rng.uniform(32, 48)
        el0 = rng.uniform(6, 16)
        szer = rng.uniform(24, 40)
        kleby = []
        for k in range(rng.integers(8, 13)):
            dx = rng.uniform(-szer / 2, szer / 2)
            r = rng.uniform(6.0, 11.0) * (1.0 - abs(dx) / szer * 0.9)
            el = el0 + r * rng.uniform(0.4, 1.35)
            kleby.append((_wektor(az + dx / max(math.cos(math.radians(el)), 0.3), el), math.radians(r)))
        wynik.append((kleby, el0))
    for i in range(16):                                   # drobne chmurki nisko nad horyzontem
        a = rng.uniform(0, 360)
        el0 = rng.uniform(2.5, 6.0)
        kleby = []
        for k in range(rng.integers(3, 5)):
            dx = rng.uniform(-5, 5)
            r = rng.uniform(1.6, 3.0)
            kleby.append((_wektor(a + dx, el0 + r * 0.6), math.radians(r)))
        wynik.append((kleby, el0))
    # bez wysokich obłoczków: płaski spód wysoko na niebie wychodził jak półksiężyc (próba 29.11) — zenit czysty
    return wynik


def _gladko(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def sciana(bok, nazwa, CH):
    d = _kierunki(bok, nazwa)
    el = np.degrees(np.arcsin(np.clip(d[..., 1], -1, 1)))
    piks = math.radians(90.0 / bok * 1.2)                 # ok. jeden piksel w radianach (antyaliasing)
    # tło: gradient po wysokości
    t1 = _gladko(el, 0, 18)[..., None]
    t2 = _gladko(el, 18, 80)[..., None]
    kolor = HORYZONT * (1 - t1) + SRODEK * t1
    kolor = kolor * (1 - t2) + ZENIT * t2
    pod = _gladko(-el, 0, 12)[..., None]
    kolor = kolor * (1 - pod) + DOL * pod
    # chmury: maska = suma kłębów (odległość kątowa < promień), płaski spód, cień u dołu, cienka kreska na krawędzi
    for kleby, el0 in CH:
        maska = np.zeros(d.shape[:2], np.float32)
        gora = np.full(d.shape[:2], -1e9, np.float32)     # wysokość „góry” kłębu nad pikselem — do cieniowania
        for c, r in kleby:
            kat = np.arccos(np.clip(d @ c, -1, 1))
            m = _gladko(r - kat, -piks, piks)
            maska = np.maximum(maska, m)
            gora = np.maximum(gora, np.where(kat < r, r - kat, -1e9))
        if maska.max() <= 0:
            continue
        spod = _gladko(el - el0, -0.25, 0.25)              # płaski spód chmury
        maska = maska * spod
        jasnosc = _gladko(el - el0, 2.2, 5.0)              # dół w cieniu, wyżej biel
        ch = CIEN * (1 - jasnosc[..., None]) + BIEL * jasnosc[..., None]
        # kreska: wąski pas tuż przy brzegu maski (różnica maski od jej „ściśniętej” wersji)
        rdzen = np.zeros_like(maska)
        for c, r in kleby:
            kat = np.arccos(np.clip(d @ c, -1, 1))
            rdzen = np.maximum(rdzen, _gladko(r - 2.2 * piks - kat, -piks, piks))
        rdzen = rdzen * _gladko(el - el0 - math.degrees(2.2 * piks), -0.25, 0.25)
        brzeg = np.clip(maska - rdzen, 0, 1)[..., None] * 0.55
        ch = ch * (1 - brzeg) + KRESKA * brzeg
        m = maska[..., None]
        kolor = kolor * (1 - m) + ch * m
    return Image.fromarray((np.clip(kolor, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB")


def plansza(obrazy, plik):
    """Krzyż: Up nad Ft; w rzędzie Lf Ft Rt Bk; Dn pod Ft — do obejrzenia ciągłości."""
    b = obrazy["Ft"].size[0]
    p = Image.new("RGB", (4 * b, 3 * b), (40, 40, 40))
    for n, (x, y) in {"Up": (1, 0), "Lf": (0, 1), "Ft": (1, 1), "Rt": (2, 1), "Bk": (3, 1), "Dn": (1, 2)}.items():
        p.paste(obrazy[n], (x * b, y * b))
    p.save(plik)


def main():
    ap = argparse.ArgumentParser(description="Kreskówkowe niebo B&C (6 ścian skyboxa)")
    ap.add_argument("--bok", type=int, default=1024)
    ap.add_argument("--wyj", default=WYJ)
    ap.add_argument("--ziarno", type=int, default=29)
    ap.add_argument("--plansza")
    a = ap.parse_args()
    CH = chmury(a.ziarno)
    os.makedirs(a.wyj, exist_ok=True)
    obrazy = {}
    for n in MAPA:
        obrazy[n] = sciana(a.bok, n, CH)
        obrazy[n].save(os.path.join(a.wyj, "Niebo_%s.png" % n))
        print("zapisano Niebo_%s.png" % n)
    if a.plansza:
        plansza(obrazy, a.plansza)
        print("plansza:", a.plansza)


if __name__ == "__main__":
    main()
