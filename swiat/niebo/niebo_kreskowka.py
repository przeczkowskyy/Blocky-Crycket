#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kreskówkowe niebo B&C (sesja główna 29.11.2026, Karol: „walić standardowe niebo Roblox i dodać jakieś ciekawsze,
na jakiś taki kreskówkowy styl”; Paweł: „taki kreskówkowy styl”).

Wersja 2 (sesja główna 30.11.2026, Paweł o wersji 1: „strasznie basic… zwykłe niebieskie, chmurki takie narysowane… żeby
te chmurki miały też jakieś kontury, może by ich więcej było”; Karol: „popraw też niebo, żeby było ładniejsze”):
wyraźny ciemny kontur chmur (granatowo-fioletowy, ok. 0,5° — kilka razy grubszy niż kreska wersji 1), ok. dwa razy więcej
chmur (47 zamiast 25: kilka olbrzymich nisko nad horyzontem, duże, średnie, kilka wysokich i drobne), cień pod każdym kłębem.

Sześć ścian skyboxa liczonych z KIERUNKU patrzenia (dla każdego piksela ściany wektor z środka sześcianu), więc
ściany schodzą się bez szwów niezależnie od tego, która jest która — o ile przypisanie ścian do kierunków zgadza się
z Robloxem (MAPA niżej; sprawdzone zrzutami w Studio, patrz README). Kontur i cień też są liczone w przestrzeni
kierunków (odległość kątowa od brzegu chmury), a nie na płaskim obrazie ściany — dlatego nie ma przerw na krawędziach ścian.

Wygląd: nasycony błękit — jaśniejszy, prawie miętowy przy horyzoncie, głęboki w zenicie; chmury z kłębów (koła na sferze)
z płaskim spodem, w dwóch tonach (biel u góry, chłodny lawendowy cień u dołu każdego kłębu), otoczone ciemnym konturem.
Chmury bliżej horyzontu rysowane najpierw, wyższe na nich — daje głębię. Wynik deterministyczny (ziarno).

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
CIEN = np.array([186, 196, 238], np.float32) / 255      # lawendowy cień u dołu kłębów
KONTUR = np.array([52, 46, 112], np.float32) / 255      # ciemny granatowo-fioletowy kontur

# Ustawienia chmur (stopnie kątowe na sferze). Grubość konturu rośnie z wielkością chmury: drobne ok. 0,45°, olbrzymie 0,7°
# (na ekranie przy polu widzenia 70° to ok. 6–10 pikseli — wersja 1 miała ok. 0,25° w połowie krycia).
KONTUR_MIN, KONTUR_PRZYROST, KONTUR_MAX = 0.42, 0.025, 0.70
# kategoria: (liczba, szerokość, wysokość, wysokość spodu nad horyzontem) — zakresy (od, do)
KATEGORIE = [
    ("olbrzymia", 3, (40, 58), (17, 26), (2.5, 6.0)),
    ("duża", 10, (22, 34), (10, 16), (6.0, 18.0)),
    ("średnia", 12, (14, 21), (6.0, 10.0), (15.0, 27.0)),
    ("wysoka", 4, (12, 18), (5.0, 8.0), (30.0, 44.0)),
    ("drobna", 18, (8, 13), (3.0, 5.0), (2.0, 11.0)),
]


def _kierunki(bok, sciana):
    t = (np.arange(bok, dtype=np.float32) + 0.5) / bok * 2 - 1
    u, v = np.meshgrid(t, -t)          # wiersz 0 = góra obrazu → v = +1
    x, y, z = MAPA[sciana](u, v)
    n = np.sqrt(x * x + y * y + z * z)
    return np.stack([x / n, y / n, z / n], -1)


def _wektor(az, el):
    a, e = math.radians(az), math.radians(el)
    return np.array([math.cos(e) * math.sin(a), math.sin(e), -math.cos(e) * math.cos(a)], np.float32)


def _kleby_chmury(rng, az, el0, szer, wys):
    """Kłęby jednej chmury: rząd niskich kłębów przy spodzie (płaska podstawa), pięć–sześć dużych kłębów wyżej (największe
    pośrodku) i kilka drobnych na „ramionach” — dla kalafiorowego, kreskówkowego brzegu."""
    pol = szer / 2

    def zwezenie(x):
        return max(math.cos(math.pi / 2 * min(abs(x) / pol, 1.0)), 0.0) ** 0.7

    kleby = []

    def dodaj(x, r, c):
        el = el0 + r * c
        kleby.append((_wektor(az + x / max(math.cos(math.radians(el)), 0.3), el), math.radians(r)))

    n_pod = int(round(szer / (0.5 * wys))) + 2
    for i in range(n_pod):                                   # podstawa
        x = -pol * 0.94 + (i + rng.uniform(-0.15, 0.15)) / max(n_pod - 1, 1) * pol * 1.88
        dodaj(x, wys * rng.uniform(0.2, 0.3) * (0.45 + 0.55 * zwezenie(x)) + 0.5, rng.uniform(0.4, 0.7))
    n_top = int(round(szer / (0.85 * wys))) + 2
    for i in range(n_top):                                   # kłęby górne
        x = -pol * 0.84 + (i + rng.uniform(0.15, 0.85)) / n_top * pol * 1.68
        dodaj(x, wys * rng.uniform(0.36, 0.52) * (0.3 + 0.7 * zwezenie(x)) + 0.6, rng.uniform(0.5, 0.85))
    for _ in range(2 + int(szer / 14)):                      # drobne kłęby na ramionach
        x = rng.uniform(-0.92, 0.92) * pol
        dodaj(x, wys * rng.uniform(0.1, 0.18) + 0.3, rng.uniform(1.6, 3.6) * (0.3 + 0.7 * zwezenie(x)) + 0.4)
    return kleby


def chmury(ziarno=29):
    """Lista chmur: słowniki {kleby: [(wektor, promień w radianach)], el0: spód w stopniach, wys: wysokość w stopniach}.
    Rozmieszczenie losowe z odrzucaniem zbyt bliskich środków (lekkie zachodzenie dozwolone). Posortowane od najniższych —
    rysowane w tej kolejności, więc wyższe leżą na niższych."""
    rng = np.random.default_rng(ziarno)
    umieszczone = []                                          # (środek wektor, szerokość)
    wynik = []
    for nazwa, ile, (s0, s1), (h0, h1), (e0, e1) in KATEGORIE:
        for _ in range(ile):
            najlepszy = None
            for _proba in range(300):
                az = rng.uniform(0, 360)
                szer = rng.uniform(s0, s1)
                wys = rng.uniform(h0, h1)
                el0 = rng.uniform(e0, e1)
                c = _wektor(az, el0 + wys * 0.4)
                # najmniejszy „zapas” odległości do już położonych: 1 = dokładnie styk połówek szerokości
                zapas = min([math.degrees(math.acos(float(np.clip(c @ c2, -1, 1)))) / (0.5 * (szer + s2) * 0.8)
                             for c2, s2 in umieszczone] or [9.0])
                if najlepszy is None or zapas > najlepszy[0]:
                    najlepszy = (zapas, az, szer, wys, el0, c)
                if zapas >= 1.1:
                    break
            _z, az, szer, wys, el0, c = najlepszy
            umieszczone.append((c, szer))
            kleby = _kleby_chmury(rng, az, el0, szer, wys)
            # faktyczna wysokość (czubek najwyższego kłębu nad spodem) — do grubości kreski i cienia
            czub = max(math.degrees(math.asin(float(np.clip(k[0][1], -1, 1)))) + math.degrees(k[1]) for k in kleby)
            h = max(czub - el0, 1.0)
            wynik.append({"kleby": kleby, "el0": el0, "wys": h, "nazwa": nazwa, "n": _normalna_spodu(az, el0)})
    wynik.sort(key=lambda ch: ch["el0"])
    return wynik


def _gladko(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _normalna_spodu(az, el0):
    """Spód chmury to płaszczyzna przez środek sześcianu, styczna do równoleżnika w środku chmury (koło wielkie). Koło wielkie
    na ekranie jest PROSTĄ (rzut perspektywiczny), więc spód wygląda jak płaski nawet przy szerokim polu widzenia; równoleżnik
    wyginałby się w uśmiech i pochylał chmury z boku ekranu. Zwraca wektor jednostkowy skierowany w górę."""
    p = _wektor(az, el0)
    t = np.array([math.cos(math.radians(az)), 0.0, math.sin(math.radians(az))], np.float32)    # kierunek „na wschód”
    n = np.cross(t, p)
    return (n / np.linalg.norm(n)).astype(np.float32)


def _smin(a, b, k):
    """Gładkie minimum (zaokrągla narożnik przecięcia kłębów ze spodem)."""
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def _sd(D, kleby, n, k):
    """Odległość kątowa (radiany, dodatnia w środku) od brzegu chmury dla kierunków D (N×3): suma kół ucięta płaskim spodem
    z zaokrąglonymi rogami (k). W środku to dolna granica głębokości (dość dobra), na zewnątrz — dokładna odległość od
    najbliższego koła albo spodu."""
    sd = np.full(D.shape[0], -1e3, np.float32)
    for c, r in kleby:
        sd = np.maximum(sd, r - np.arccos(np.clip(D @ c, -1, 1)))
    return _smin(sd, np.arcsin(np.clip(D @ n, -1, 1)), k)


def _w_dol(D, n, kat):
    """Kierunki D przesunięte o `kat` radianów w dół (w stronę przeciwną do normalnej spodu n)."""
    X = D - math.sin(kat) * n
    return (X / np.linalg.norm(X, axis=1, keepdims=True)).astype(np.float32)


def sciana(bok, nazwa, CH):
    d = _kierunki(bok, nazwa)
    el = np.degrees(np.arcsin(np.clip(d[..., 1], -1, 1)))
    # tło: gradient po wysokości
    t1 = _gladko(el, 0, 18)[..., None]
    t2 = _gladko(el, 16, 108)[..., None]               # bez płaskiego „plateau” w zenicie (był widoczny ciemny placek)
    kolor = HORYZONT * (1 - t1) + SRODEK * t1
    kolor = kolor * (1 - t2) + ZENIT * t2
    pod = _gladko(-el, 0, 12)[..., None]
    kolor = kolor * (1 - pod) + DOL * pod

    D = d.reshape(-1, 3)
    K = kolor.reshape(-1, 3)
    # rozmiar piksela w radianach (do antyaliasingu): ściana patrzona od środka — na rogach piksel jest mniejszy kątowo
    piks_wszystkie = (2.0 / bok) * np.max(np.abs(D), axis=1) ** 2 * 1.15
    for ch in CH:
        kleby, n, wys = ch["kleby"], ch["n"], ch["wys"]
        w = math.radians(min(KONTUR_MIN + KONTUR_PRZYROST * wys, KONTUR_MAX))     # grubość konturu (na zewnątrz brzegu)
        przes = math.radians(float(np.clip(0.26 * wys, 0.9, 3.4)))                # wysokość pasa cienia
        zaokr = math.radians(max(0.12 * wys, 0.7))                                # promień zaokrąglenia rogów spodu
        margines = w + 0.01
        # piksele w pobliżu chmury (tani test iloczynem skalarnym), reszta bez zmian
        bliskie = np.zeros(D.shape[0], bool)
        for c, r in kleby:
            bliskie |= (D @ c) > math.cos(min(r + margines, math.pi / 2))
        bliskie &= (D @ n) > -math.sin(margines)
        idx = np.nonzero(bliskie)[0]
        if idx.size == 0:
            continue
        Ds = D[idx]
        piks = piks_wszystkie[idx]
        sd = _sd(Ds, kleby, n, zaokr)
        wewn = _gladko(sd, -piks, piks)                                           # wypełnienie
        obrys = _gladko(sd, -w - piks, -w + piks)                                 # wypełnienie + kontur na zewnątrz
        # cień: piksel jest w cieniu, gdy punkt przesunięty w dół o `przes` leży poza chmurą (pas pod każdym kłębem i spodem)
        cien = 1.0 - _gladko(_sd(_w_dol(Ds, n, przes), kleby, n, zaokr), -2.2 * piks, 2.2 * piks)
        ch_kolor = BIEL * (1 - cien[:, None]) + CIEN * cien[:, None]
        k = K[idx]
        k = k * (1 - obrys[:, None]) + KONTUR * obrys[:, None]
        k = k * (1 - wewn[:, None]) + ch_kolor * wewn[:, None]
        K[idx] = k
    kolor = K.reshape(kolor.shape)
    return Image.fromarray((np.clip(kolor, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB")


def plansza(obrazy, plik):
    """Krzyż: Up nad Ft; w rzędzie Lf Ft Rt Bk; Dn pod Ft — do obejrzenia ciągłości."""
    b = obrazy["Ft"].size[0]
    p = Image.new("RGB", (4 * b, 3 * b), (40, 40, 40))
    for n, (x, y) in {"Up": (1, 0), "Lf": (0, 1), "Ft": (1, 1), "Rt": (2, 1), "Bk": (3, 1), "Dn": (1, 2)}.items():
        p.paste(obrazy[n], (x * b, y * b))
    if p.size[0] > 2048:                                   # plansza do oglądania i do repo — połowa rozmiaru wystarcza
        p = p.resize((2048, 1536), Image.LANCZOS)
    p.save(plik, optimize=True)


def main():
    ap = argparse.ArgumentParser(description="Kreskówkowe niebo B&C (6 ścian skyboxa)")
    ap.add_argument("--bok", type=int, default=1024)
    ap.add_argument("--wyj", default=WYJ)
    ap.add_argument("--ziarno", type=int, default=29)
    ap.add_argument("--plansza")
    a = ap.parse_args()
    CH = chmury(a.ziarno)
    print("chmur: %d (%s)" % (len(CH), ", ".join("%s %d" % (n, sum(1 for c in CH if c["nazwa"] == n))
                                                  for n, *_ in KATEGORIE)))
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
