#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tekstury krain bez szwów (sesja główna 29.11.2026, Paweł: „nie zrobił trawy jako jednej tekstury, tylko… posklejał
wokół siebie… albo je naprawić, jak się da”; Karol: „pogliczowane jest mocno”).

Tekstury Lp z Higgsfield (assets/processed/LowPolyTextures/) nie są kaflowalne: każdy obraz ma winietę i motywy
ucięte na brzegach, więc na dużych częściach (grunt, głazy, korony) widać siatkę kafli. Ten skrypt robi z każdego
obrazu wersję BEZ SZWU metodą „rozsypanych łatek” na torusie:

  1. tło = średni kolor środka obrazu + delikatny szum okresowy (liczony na torusie);
  2. kilkadziesiąt okrągłych łatek wyciętych ze ŚRODKA oryginału (bez winiety), każda z miękkim brzegiem, wyrównana
     jasnością do średniej i (dla wzorów bez kierunku) obrócona o 0/90/180/270°, wklejana w losowe miejsca z zawinięciem
     (płótno 3 × 3, wynik = środek), więc lewy brzeg pasuje do prawego, a górny do dolnego;
  3. wynik 1024 × 1024 PNG obok oryginału: Lp08_Trawa → LpS08_Trawa (S = bez szwu).

Kierunkowe (kora, deski, belki, trzcina, bambus) dostają łatki bez obrotu. Kamienne kocie łby (Lp06) robi
swiat/miasteczko_bazar/bruk_v2.py — łatki cięłyby kamienie.

    python -B swiat/biomy/tekstury_bez_szwu.py --lista                    # co i jak
    python -B swiat/biomy/tekstury_bez_szwu.py Lp08_Trawa Lp07_Ziemia      # wybrane
    python -B swiat/biomy/tekstury_bez_szwu.py --wszystkie                 # wszystkie z TEKSTURY
    python -B swiat/biomy/tekstury_bez_szwu.py Lp08_Trawa --plansza <plik> # podgląd: oryginał 2×2 obok nowej 2×2
"""
import argparse
import os

import numpy as np
from PIL import Image
from scipy import ndimage

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
KAT = os.path.join(REPO, "assets", "processed", "LowPolyTextures")
BOK = 1024

# nazwa: (obrót łatek, rozmiar łatki jako ułamek boku, liczba łatek)
TEKSTURY = {
    "Lp04_Mech": (True, 0.62, 16), "Lp05_Piasek": (True, 0.42, 60), "Lp07_Ziemia": (True, 0.40, 70),
    "Lp08_Trawa": (True, 0.40, 70), "Lp10_Liscie": (True, 0.62, 16), "Lp14_GlazMech": (True, 0.62, 16),
    "Lp13_Muchomor": (True, 0.62, 16), "Lp09_KoraSosny": (False, 0.40, 60), "Lp02_DrewnoGladkie": (False, 0.40, 60),
    "LpB01_BlotoBagna": (True, 0.42, 70), "LpB02_WodaBagna": (True, 0.42, 60), "LpB04_KamienBagna": (True, 0.42, 60),
    "LpB06_Grzybienie": (True, 0.62, 16), "LpB07_Torf": (True, 0.42, 70), "LpB09_LiscieMonstery": (True, 0.62, 16),
    "LpB13_GlinaCzerwona": (True, 0.42, 70), "LpB14_Piaskowiec": (True, 0.42, 60), "LpB16_KamienRzeczny": (True, 0.42, 60),
    "LpB12_Liany": (False, 0.45, 55), "LpB05_Trzcina": (False, 0.42, 55), "LpB08_KoraHuba": (False, 0.40, 60),
    "LpB15_KoraLiany": (False, 0.40, 60),
}


# kamyczki dorysowywane na wersji bez szwu (łatki ze środka gubią rzadkie kamienie oryginału): liczba, kolor, kontur
KAMYCZKI = {"Lp07_Ziemia": (24, (201, 160, 122), (91, 58, 38)), "Lp05_Piasek": (18, (214, 190, 150), (120, 92, 60)),
            "LpB13_GlinaCzerwona": (20, (210, 150, 120), (100, 50, 36))}


def nowa_nazwa(n):
    return n.replace("LpB", "LpSB", 1) if n.startswith("LpB") else n.replace("Lp", "LpS", 1)


def _szum_okresowy(rng, n, skala, amp):
    z = rng.standard_normal((n, n)).astype(np.float32)
    z = ndimage.gaussian_filter(z, skala, mode="wrap")
    z /= (np.abs(z).max() + 1e-6)
    return z * amp


def bez_szwu(nazwa, ziarno=7, bok=BOK):
    obrot, ulamek, ile = TEKSTURY[nazwa]
    rng = np.random.default_rng(ziarno + sum(map(ord, nazwa)))
    src = np.asarray(Image.open(os.path.join(KAT, nazwa + ".png")).convert("RGB").resize((bok, bok), Image.LANCZOS),
                     np.float32) / 255
    m0, m1 = int(bok * 0.18), int(bok * 0.82)              # środek bez winiety
    srodek = src[m0:m1, m0:m1]
    sredni = srodek.reshape(-1, 3).mean(0)
    # tło: średni kolor z szumem okresowym (jasność ±4%)
    tlo = np.ones((bok, bok, 3), np.float32) * sredni
    tlo *= (1 + _szum_okresowy(rng, bok, bok / 10, 0.04))[..., None]
    obraz = tlo
    P = int(bok * ulamek) // 2 * 2
    yy, xx = np.mgrid[0:P, 0:P].astype(np.float32)
    r = np.hypot(xx - P / 2 + 0.5, yy - P / 2 + 0.5) / (P / 2)
    for i in range(ile):
        # łatka z wnętrza oryginału (z zapasem tak, żeby cała łatka leżała w środkowym obszarze, gdy się da)
        lo, hi = m0, max(m0 + 1, m1 - P)
        sy, sx = rng.integers(lo, hi), rng.integers(lo, hi)
        lat = src[sy:sy + P, sx:sx + P]
        if lat.shape[:2] != (P, P):
            lat = np.asarray(Image.fromarray((src * 255).astype(np.uint8)).crop((sx, sy, sx + P, sy + P)), np.float32) / 255
        if obrot:
            lat = np.rot90(lat, rng.integers(0, 4))
        # wyrównanie jasności do średniej (70%), żeby łatki nie robiły plam
        lat = lat + (sredni - lat.reshape(-1, 3).mean(0)) * 0.7
        # miękki brzeg z lekko nieregularnym promieniem (bez idealnych kół)
        fala = 1 + 0.08 * np.sin(np.arctan2(yy - P / 2, xx - P / 2) * rng.integers(3, 7) + rng.uniform(0, 6.3))
        alfa = np.clip((1.0 * fala - r) / 0.35, 0, 1)[..., None]
        alfa = alfa * alfa * (3 - 2 * alfa)
        # wklejenie z zawinięciem indeksów (torus): to, co wystaje za prawy brzeg, wchodzi z lewej itd.
        cy, cx = rng.integers(0, bok), rng.integers(0, bok)
        wiersze = (np.arange(P) + cy - P // 2) % bok
        kolumny = (np.arange(P) + cx - P // 2) % bok
        siatka = np.ix_(wiersze, kolumny)
        obraz[siatka] = obraz[siatka] * (1 - alfa) + lat * alfa
    wynik = Image.fromarray((np.clip(obraz, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB")
    if nazwa in KAMYCZKI:
        wynik = _kamyczki(wynik, rng, *KAMYCZKI[nazwa])
    return wynik


def _kamyczki(im, rng, ile, jasny, ciemny):
    """Drobne kamyczki z ciemnym konturem (jak w oryginale), rysowane z zawinięciem (9 kopii przesuniętych o bok)."""
    from PIL import ImageDraw
    bok = im.size[0]
    d = ImageDraw.Draw(im)
    for _ in range(ile):
        x, y = rng.uniform(0, bok), rng.uniform(0, bok)
        rx = rng.uniform(0.016, 0.034) * bok
        ry = rx * rng.uniform(0.6, 0.85)
        for ox in (-bok, 0, bok):
            for oy in (-bok, 0, bok):
                bb = (x + ox - rx, y + oy - ry, x + ox + rx, y + oy + ry)
                d.ellipse(bb, fill=jasny, outline=ciemny, width=max(2, int(bok / 400)))
                d.ellipse((bb[0] + rx * 0.35, bb[1] + ry * 0.2, bb[0] + rx * 0.9, bb[1] + ry * 0.6),
                          fill=tuple(min(255, c + 22) for c in jasny))
    return im


def plansza(nazwa, nowa, plik, bok=256):
    a = Image.open(os.path.join(KAT, nazwa + ".png")).convert("RGB").resize((bok // 2, bok // 2))
    b = nowa.resize((bok // 2, bok // 2))
    p = Image.new("RGB", (bok * 2 + 8, bok), (30, 30, 30))
    for i, im in enumerate((a, b)):
        for y in range(2):
            for x in range(2):
                p.paste(im, (i * (bok + 8) + x * bok // 2, y * bok // 2))
    p.save(plik)


def main():
    ap = argparse.ArgumentParser(description="Tekstury krain bez szwów")
    ap.add_argument("nazwy", nargs="*")
    ap.add_argument("--wszystkie", action="store_true")
    ap.add_argument("--lista", action="store_true")
    ap.add_argument("--plansza")
    ap.add_argument("--wyj", default=KAT)
    a = ap.parse_args()
    if a.lista:
        for n, (o, u, k) in TEKSTURY.items():
            print("%-24s → %-24s obrót %s, łatka %.2f, łatek %d" % (n, nowa_nazwa(n), "tak" if o else "nie", u, k))
        return
    nazwy = list(TEKSTURY) if a.wszystkie else a.nazwy
    for n in nazwy:
        im = bez_szwu(n)
        cel = os.path.join(a.wyj, nowa_nazwa(n) + ".png")
        im.save(cel)
        print("zapisano", nowa_nazwa(n) + ".png")
        if a.plansza and len(nazwy) == 1:
            plansza(n, im, a.plansza)


if __name__ == "__main__":
    main()
