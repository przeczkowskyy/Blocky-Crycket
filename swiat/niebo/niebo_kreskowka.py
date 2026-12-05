#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kreskówkowe niebo B&C (sesja główna 29.11.2026, Karol: „walić standardowe niebo Roblox i dodać jakieś ciekawsze,
na jakiś taki kreskówkowy styl”; Paweł: „taki kreskówkowy styl”).

Wersja 2 (sesja 30.11.2026): wyraźny ciemny kontur ok. 0,42–0,70° i 47 chmur w dwóch tonach z płaskim spodem.
Wersja 3 (rozmowa z przewodnikiem 2.12.2026: „chmury mają się ruszać i lepiej wyglądać; obrys jest za gruby. Sama większa
liczba chmur nie wystarczyła”):
  • kontur cieńszy, bliżej wersji 1: 0,25–0,30° (zależnie od wielkości chmury), granatowy, krycie 70% — na niebie wychodzi
    ciemnoniebieski, nie czarny;
  • kształt: każda chmura rysowana jak płaski rysunek zwrócony do gracza (rzut gnomoniczny wokół jej środka), więc spód
    jest prostą poziomą kreską z każdego kierunku patrzenia, a wysokie chmury nie wyginają się w „bumerangi”; obrys
    to kopuła: korpus (kapsuła) + 3–6 kłębów na górze, największy blisko środka, drobne kłęby na ramionach;
  • miękki cień: każdy kłąb ciemnieje łagodnie ku dołowi (światło z góry, lekko z lewej), spód chmury ma łagodny
    lawendowy pas zamiast twardej dwutonowej plamy, a tam, gdzie kłąb zachodzi na niższy, jest cienka jasna kreska
    wewnętrzna (krycie 40%) — kłęby widać jako osobne;
  • mniej chmur (34 zamiast 47), lżej rozstawione — ruch daje obrót nieba (swiat/niebo/zbuduj.py → Workspace/NieboRuch,
    Sky.SkyboxOrientation), więc nie trzeba zapychać horyzontu.

Poprawka 5.12.2026 (Karol: „jak patrzę do góry, chmury są lekko przecięte w niektórych miejscach”): ściana górna
(i dolna) była ułożona inaczej niż czyta ją Roblox — Roblox kładzie SkyboxUp obrócony o 90° w lewo, a SkyboxDn o 90°
w prawo względem dawnego rzutu. Tło zależy tylko od wysokości, więc obrót było widać wyłącznie na chmurach, które
wchodzą na ścianę górną (wysokie chmury, ok. 35–49° nad horyzontem): ucięte prosto na krawędzi ściany i kawałki
chmur w złym miejscu nad głową. Układ ścian ustalony z domyślnego nieba Robloxa (sky512_*.tex z instalacji Studio:
krawędzie sąsiednich ścian zgadzają się co do piksela tylko w tym układzie) i zapisany w STYKI_ROBLOX; test
test_styki_jak_w_robloksie sprawdza wszystkie 12 krawędzi sześcianu, a --do-gory pokazuje niebo złożone tak jak w grze.

Sześć ścian skyboxa liczonych z KIERUNKU patrzenia (dla każdego piksela ściany wektor ze środka sześcianu), więc
ściany schodzą się bez szwów — o ile przypisanie ścian do kierunków zgadza się z Robloxem (MAPA, ROBLOX i STYKI_ROBLOX
niżej). Kontur i cień liczone w płaszczyźnie każdej chmury, nie na płaskim obrazie ściany — dlatego nie ma przerw na
krawędziach ścian. Wynik deterministyczny (ziarno).

    python -B swiat/niebo/niebo_kreskowka.py                  # 6 × PNG 1024 do assets/processed/Niebo/
    python -B swiat/niebo/niebo_kreskowka.py --bok 256 --wyj <katalog>   # szybki podgląd
    python -B swiat/niebo/niebo_kreskowka.py --plansza <plik.png>         # rozłożony sześcian (krzyż) do obejrzenia
    python -B swiat/niebo/niebo_kreskowka.py --widok <plik.png>           # cztery widoki „oczami gracza” (pole 70°)
    python -B swiat/niebo/niebo_kreskowka.py --do-gory <plik.png> [--z-plikow <katalog>]
        # widok w górę (62° i 78°, cztery kierunki) i panorama górnej półkuli złożone z PLIKÓW ścian tak, jak składa
        # je Roblox, z krawędziami ścian zaznaczonymi czerwoną kreską; --z-plikow: inny katalog ścian (np. stare)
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
# Up i Dn w układzie Robloxa (5.12.2026): prawa krawędź Niebo_Up styka się z górą Niebo_Ft (prawy górny róg Up = prawy
# górny róg Ft), dolna — z górą Niebo_Lf; prawa krawędź Niebo_Dn z dołem Niebo_Ft. Do 5.12 było (u, 1, v) i (u, −1, −v)
# — obraz górny obrócony o 90° względem tego, co pokazuje Roblox (przecięte chmury nad głową).
MAPA = {
    "Ft": lambda u, v: (u, v, -np.ones_like(u)),
    "Rt": lambda u, v: (np.ones_like(u), v, u),
    "Bk": lambda u, v: (-u, v, np.ones_like(u)),
    "Lf": lambda u, v: (-np.ones_like(u), v, -u),
    "Up": lambda u, v: (v, np.ones_like(u), -u),
    "Dn": lambda u, v: (-v, -np.ones_like(u), -u),
}
# Styki ścian tak, jak czyta je Roblox (właściwości Sky.Skybox*), zmierzone na domyślnym niebie Robloxa (sky512_*.tex,
# 5.12.2026: na każdym z 12 styków średnia różnica 0,3–1,0 na 255, na złych dopasowaniach 5–18):
# (ściana A, krawędź A, ściana B, krawędź B, A czytana od końca). Krawędzie: T/B — wiersz górny/dolny od lewej,
# L/R — kolumna lewa/prawa od góry.
STYKI_ROBLOX = [
    ("Ft", "R", "Lf", "L", False), ("Lf", "R", "Bk", "L", False),
    ("Bk", "R", "Rt", "L", False), ("Rt", "R", "Ft", "L", False),
    ("Up", "T", "Lf", "T", True), ("Up", "B", "Rt", "T", False),
    ("Up", "L", "Bk", "T", False), ("Up", "R", "Ft", "T", True),
    ("Dn", "T", "Rt", "B", False), ("Dn", "B", "Lf", "B", True),
    ("Dn", "L", "Bk", "B", True), ("Dn", "R", "Ft", "B", False),
]

ZENIT = np.array([46, 132, 232], np.float32) / 255
SRODEK = np.array([92, 178, 246], np.float32) / 255
HORYZONT = np.array([196, 238, 255], np.float32) / 255
DOL = np.array([150, 205, 232], np.float32) / 255
BIEL = np.array([255, 255, 255], np.float32) / 255
CIEN = np.array([200, 208, 242], np.float32) / 255      # łagodny lawendowy cień (wersja 2: 186,196,238 — twardszy)
KRESKA = np.array([150, 160, 214], np.float32) / 255    # kreska wewnętrzna między kłębami
KONTUR = np.array([46, 56, 124], np.float32) / 255      # granatowy kontur (wersja 2: 52,46,112 kryjący w 100%)

# Kontur (stopnie kątowe): drobne chmury 0,25°, olbrzymie 0,30°; krycie 70% (wersja 1: 0,25° przy 55%; wersja 2: 0,42–0,70°
# przy 100%). Na ekranie telefonu przy polu widzenia 70° to ok. 3–4 piksele.
KONTUR_MIN, KONTUR_MAX, KONTUR_KRYCIE = 0.25, 0.30, 0.70
KRESKA_GRUBOSC, KRESKA_KRYCIE = 0.12, 0.40
# kategoria: (liczba, szerokość, wysokość, wysokość spodu nad horyzontem) — zakresy (od, do), stopnie
KATEGORIE = [
    ("olbrzymia", 3, (40, 54), (15, 21), (1.5, 4.5)),
    ("duża", 8, (22, 32), (9.0, 13.5), (5.0, 15.0)),
    ("średnia", 9, (14, 20), (6.0, 9.0), (12.0, 25.0)),
    ("wysoka", 4, (11, 16), (4.5, 7.0), (28.0, 42.0)),
    ("drobna", 10, (7, 11), (3.0, 4.5), (2.0, 12.0)),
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


def _gladko(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _smin(a, b, k):
    """Gładkie minimum (zaokrągla narożnik przecięcia obrysu ze spodem)."""
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * 0.25


# ------------------------------------------------------------------ kształt chmury (płaski rysunek, stopnie płaszczyzny)

def _ksztalt(rng, W, H):
    """Kłęby chmury w jej płaszczyźnie: x w prawo od środka, y w górę od spodu (stopnie). Zwraca (korpus, kłęby):
    korpus = (x0, x1, y, r) — pozioma kapsuła; kłęby = [(x, y, r)] w kolejności rysowania (później = na wierzchu).
    Górny obrys to kopuła z wierzchołkiem lekko obok środka; kłęby leżą na niej, więc między nimi są „doliny”."""
    pol = W / 2
    szczyt = rng.uniform(-0.18, 0.18) * pol
    ostrosc = rng.uniform(1.7, 2.4)

    def gora(x):
        s = (x - szczyt) / (pol + abs(szczyt))
        return H * max(1 - abs(s) ** ostrosc, 0.0) ** 0.55

    r_k = min(0.3 * H, 0.2 * W)
    korpus = (-pol + r_k * 1.1, pol - r_k * 1.1, r_k * 0.75, r_k)       # niski korpus: wierzch ok. 0,5 H (zakryty kłębami)
    kleby = []
    # końce: kłąb przy każdym brzegu (zaokrągla boki), wyższy niż korpus
    for zn in (-1, 1):
        r = H * rng.uniform(0.3, 0.37)
        kleby.append((zn * (pol - r), r * rng.uniform(0.8, 1.0), r))
    # górne kłęby na kopule: im bliżej szczytu, tym większe
    n = int(np.clip(round(W / H * 1.45), 3, 7))
    xs = np.linspace(-pol * 0.68, pol * 0.68, n) + rng.uniform(-0.07, 0.07, n) * pol
    gorne = []
    for x in xs:
        blisko = 1 - min(abs(x - szczyt) / pol, 1.0)
        r = H * (0.26 + 0.24 * blisko) * rng.uniform(0.9, 1.1)
        r = min(r, gora(x) * 0.62)
        gorne.append((float(x), gora(x) - r, r))
    gorne.sort(key=lambda k: k[2])                 # największy (przy szczycie) rysowany ostatni — leży na wierzchu
    # drobne kłęby na ramionach (łamią symetrię)
    drobne = []
    for _ in range(1 + int(W / 18)):
        x = rng.uniform(-0.85, 0.85) * pol
        r = H * rng.uniform(0.13, 0.2)
        drobne.append((float(x), gora(x) - r * rng.uniform(0.7, 1.0), r))
    return korpus, kleby + drobne + gorne


def chmury(ziarno=29):
    """Lista chmur: słowniki {c, t, b: wektory płaszczyzny (środek, prawo, góra), W, H, korpus, kleby, R: promień kąta
    obejmującego (rad), w: grubość konturu (°), el0, nazwa}. Rozmieszczenie losowe z odrzucaniem zbyt bliskich środków.
    Posortowane od najniższych — rysowane w tej kolejności, więc wyższe (bliższe graczowi) leżą na niższych."""
    rng = np.random.default_rng(ziarno)
    umieszczone = []                                          # (środek wektor, szerokość)
    wynik = []
    for nazwa, ile, (s0, s1), (h0, h1), (e0, e1) in KATEGORIE:
        start = rng.uniform(0, 360)
        for i in range(ile):
            najlepszy = None
            for _proba in range(300):
                # azymut: najpierw w „swoim” wycinku (równo dookoła), później dowolnie
                az = (start + (i + rng.uniform(0.1, 0.9)) * 360 / ile) % 360 if _proba < 60 else rng.uniform(0, 360)
                szer = rng.uniform(s0, s1)
                wys = rng.uniform(h0, h1)
                el0 = rng.uniform(e0, e1)
                c = _wektor(az, el0 + wys * 0.5)
                zapas = min([math.degrees(math.acos(float(np.clip(c @ c2, -1, 1)))) / (0.5 * (szer + s2) * 0.85)
                             for c2, s2 in umieszczone] or [9.0])
                if najlepszy is None or zapas > najlepszy[0]:
                    najlepszy = (zapas, az, szer, wys, el0, c)
                if zapas >= 1.05:
                    break
            _z, az, szer, wys, el0, c = najlepszy
            umieszczone.append((c, szer))
            korpus, kleby = _ksztalt(rng, szer, wys)
            a = math.radians(az)
            t = np.array([math.cos(a), 0.0, math.sin(a)], np.float32)
            b = np.cross(t, c)                                # w górę (prostopadle do c i t)
            b = (b / np.linalg.norm(b)).astype(np.float32)
            if b[1] < 0:
                b = -b
            zasieg = max(math.hypot(szer / 2 + 1.0, wys / 2 + 1.0) * 1.08, 2.0)
            w = KONTUR_MIN + (KONTUR_MAX - KONTUR_MIN) * float(np.clip((wys - 3.0) / 18.0, 0, 1))
            wynik.append({"c": c, "t": t, "b": b, "W": szer, "H": wys, "korpus": korpus, "kleby": kleby,
                          "R": math.radians(min(zasieg, 60.0)), "w": w, "el0": el0, "nazwa": nazwa})
    wynik.sort(key=lambda ch: ch["el0"])
    return wynik


# ------------------------------------------------------------------ rysowanie

def _odl_kapsuly(X, Y, x0, x1, y, r):
    dx = X - np.clip(X, x0, x1)
    return r - np.sqrt(dx * dx + (Y - y) ** 2)


def _chmura(K, D, piks, ch):
    """Nakłada chmurę `ch` na kolory K (N×3) dla kierunków D (N×3); piks = rozmiar piksela (rad) dla każdego kierunku."""
    c = ch["c"]
    dc = D @ c
    idx = np.nonzero(dc > math.cos(ch["R"]))[0]
    if idx.size == 0:
        return
    Ds, dcs = D[idx], dc[idx]
    st = 180.0 / math.pi
    P = Ds / dcs[:, None]
    X = (P @ ch["t"]) * st                                    # stopnie płaszczyzny chmury
    Y = (P @ ch["b"]) * st + ch["H"] / 2                      # od spodu
    pk = piks[idx] * st / (dcs * dcs)                         # piksel w stopniach płaszczyzny
    W, H, w = ch["W"], ch["H"], ch["w"]

    x0, x1, yk, rk = ch["korpus"]
    sd = _odl_kapsuly(X, Y, x0, x1, yk, rk)
    odl = []                                                  # (odległość od środka, r) dla każdego kłębu
    for (kx, ky, kr) in ch["kleby"]:
        d = np.sqrt((X - kx) ** 2 + (Y - ky) ** 2)
        odl.append(d)
        sd = np.maximum(sd, kr - d)
    sd_gora = sd                                              # obrys bez spodu (głębokość kresek wewnętrznych)
    sd = _smin(sd, Y, max(0.12 * H, 0.6))                     # płaski spód z zaokrąglonymi rogami
    wypelnienie = _gladko(sd, -pk, pk)
    obrys = _gladko(sd, -w - pk, -w + pk) * KONTUR_KRYCIE
    if not np.any(obrys > 0):
        return

    # cień: właściciel piksela = ostatni rysowany kłąb, który go zawiera; cień rośnie łagodnie ku dołowi kłębu
    cien_kleb = _gladko(-(Y - yk) / rk, 0.0, 1.1)                                   # korpus: jak kłąb, ku dołowi
    for d, (kx, ky, kr) in zip(odl, ch["kleby"]):
        wewn = d < kr
        tt = ((Y - ky) * 0.85 - (X - kx) * 0.3) / kr                                    # światło z góry, lekko z lewej
        cien_kleb = np.where(wewn, _gladko(-tt, 0.0, 1.1), cien_kleb)
    pas = _gladko(-Y, -0.34 * H, -0.03 * H)                                             # łagodny pas przy spodzie
    cien = np.clip(np.maximum(0.45 * cien_kleb, 0.9 * pas), 0, 1)

    # kreski wewnętrzne: brzeg kłębu nieprzykryty późniejszymi kłębami, w dolnej części kłębu, z dala od konturu
    kreska = np.zeros_like(X)
    przykryte = np.zeros_like(X)
    for d, (kx, ky, kr) in reversed(list(zip(odl, ch["kleby"]))):
        pierscien = 1.0 - _gladko(np.abs(d - kr), KRESKA_GRUBOSC * 0.5, KRESKA_GRUBOSC * 0.5 + pk)
        dolna = _gladko(-(Y - ky) / kr, -0.35, 0.15)
        kreska = np.maximum(kreska, pierscien * dolna * (1 - przykryte))
        przykryte = np.maximum(przykryte, _gladko(kr - d, -pk, pk))
    # krótkie łuki od „dolin” obrysu do środka: przy konturze pełne, głębiej znikają (nie rysujemy całych kół)
    kreska *= _gladko(sd, w * 1.2, w * 3.0) * (1 - _gladko(sd_gora, 0.05 * H, 0.14 * H)) * KRESKA_KRYCIE

    kol = BIEL * (1 - cien[:, None]) + CIEN * cien[:, None]
    kol = kol * (1 - kreska[:, None]) + KRESKA * kreska[:, None]
    k = K[idx]
    k = k * (1 - obrys[:, None]) + KONTUR * obrys[:, None]
    k = k * (1 - wypelnienie[:, None]) + kol * wypelnienie[:, None]
    K[idx] = k


def _tlo(D):
    el = np.degrees(np.arcsin(np.clip(D[:, 1], -1, 1)))
    t1 = _gladko(el, 0, 18)[:, None]
    t2 = _gladko(el, 16, 108)[:, None]                 # bez płaskiego „plateau” w zenicie
    kolor = HORYZONT * (1 - t1) + SRODEK * t1
    kolor = kolor * (1 - t2) + ZENIT * t2
    pod = _gladko(-el, 0, 12)[:, None]
    return (kolor * (1 - pod) + DOL * pod).astype(np.float32)


def koloruj(D, piks, CH):
    K = _tlo(D)
    for ch in CH:
        _chmura(K, D, piks, ch)
    return K


def _obraz(K, ksztalt):
    return Image.fromarray((np.clip(K.reshape(ksztalt + (3,)), 0, 1) * 255 + 0.5).astype(np.uint8), "RGB")


def sciana(bok, nazwa, CH):
    D = _kierunki(bok, nazwa).reshape(-1, 3)
    # rozmiar piksela w radianach (antyaliasing): ściana patrzona od środka — na rogach piksel jest mniejszy kątowo
    piks = (2.0 / bok) * np.max(np.abs(D), axis=1) ** 2 * 1.15
    return _obraz(koloruj(D, piks, CH), (bok, bok))


def widok(CH, az, pochylenie=12.0, pole=70.0, szer=960, wys=540):
    """Widok z kamery gracza (pole widzenia pionowe `pole`, kamera obrócona o `az`, uniesiona o `pochylenie`)."""
    f = _wektor(az, pochylenie)
    a = math.radians(az)
    prawo = np.array([math.cos(a), 0.0, math.sin(a)], np.float32)
    gora = np.cross(prawo, f)
    gora = gora / np.linalg.norm(gora)
    if gora[1] < 0:
        gora = -gora
    th = math.tan(math.radians(pole) / 2)
    xs = ((np.arange(szer) + 0.5) / szer * 2 - 1) * th * szer / wys
    ys = (1 - (np.arange(wys) + 0.5) / wys * 2) * th
    U, V = np.meshgrid(xs, ys)
    D = f[None, :] + U.reshape(-1, 1) * prawo[None, :] + V.reshape(-1, 1) * gora[None, :]
    D = (D / np.linalg.norm(D, axis=1, keepdims=True)).astype(np.float32)
    piks = (2 * th / wys) * (D @ f) ** 2
    return _obraz(koloruj(D, piks, CH), (wys, szer))


def plansza(obrazy, plik):
    """Krzyż: Up nad Ft; w rzędzie Lf Ft Rt Bk; Dn pod Ft — do obejrzenia ciągłości. Up i Dn obrócone tylko na planszy
    (w pliku leżą w układzie Robloxa), żeby ich krawędź stykała się z Ft."""
    b = obrazy["Ft"].size[0]
    p = Image.new("RGB", (4 * b, 3 * b), (40, 40, 40))
    obrot = {"Up": Image.ROTATE_270, "Dn": Image.ROTATE_90}
    for n, (x, y) in {"Up": (1, 0), "Lf": (0, 1), "Ft": (1, 1), "Rt": (2, 1), "Bk": (3, 1), "Dn": (1, 2)}.items():
        p.paste(obrazy[n].transpose(obrot[n]) if n in obrot else obrazy[n], (x * b, y * b))
    if p.size[0] > 2048:                                   # plansza do oglądania i do repo — połowa rozmiaru wystarcza
        p = p.resize((2048, 1536), Image.LANCZOS)
    p.save(plik, optimize=True)


def plansza_widokow(CH, plik, szer=960, wys=540):
    p = Image.new("RGB", (2 * szer, 2 * wys))
    for i, az in enumerate((0, 90, 180, 270)):
        p.paste(widok(CH, az, szer=szer, wys=wys), ((i % 2) * szer, (i // 2) * wys))
    p.save(plik, optimize=True)


# ------------------------------------------------------------------ niebo złożone z plików ścian tak jak w Robloxie

def _krawedz(a, k, glebiej=0):
    """Krawędź k obrazu a (glebiej=1: sąsiedni wiersz / kolumna do środka ściany)."""
    return {"T": a[glebiej], "B": a[-1 - glebiej], "L": a[:, glebiej], "R": a[:, -1 - glebiej]}[k]


def styki(obrazy):
    """Różnice na 12 krawędziach sześcianu złożonego jak w Robloxie (STYKI_ROBLOX). obrazy: {nazwa ściany generatora
    („Ft”, „Rt”…): tablica H×W×3 w skali 0–255}. Zwraca [(opis, skok na styku, skok wewnątrz ścian)]: średnia różnica
    między krawędziami dwóch ścian i — do porównania — średnia różnica między krawędzią a sąsiednim wierszem tej samej
    ściany (też jeden piksel). Na dobrym styku oba skoki są podobne w każdej rozdzielczości; na przeciętej chmurze
    skok na styku jest wielokrotnie większy."""
    plik = {wl[len("Skybox"):]: n[len("Niebo_"):] for wl, n in ROBLOX.items()}       # właściwość Sky → ściana
    wynik = []
    for a, ka, b, kb, odwr in STYKI_ROBLOX:
        A, B = np.asarray(obrazy[plik[a]], np.float32), np.asarray(obrazy[plik[b]], np.float32)
        x, y = _krawedz(A, ka), _krawedz(B, kb)
        styk = np.abs((x[::-1] if odwr else x) - y).max(axis=-1)
        wewn = 0.5 * (np.abs(x - _krawedz(A, ka, 1)).max(axis=-1) + np.abs(y - _krawedz(B, kb, 1)).max(axis=-1))
        wynik.append(("Skybox%s.%s–Skybox%s.%s" % (a, ka, b, kb), float(styk.mean()), float(wewn.mean())))
    return wynik


def _odwrotne_mapy():
    """Dla każdej ściany macierz M⁻¹: kierunek d → s·(u, v, 1) (MAPA jest liniowa w u, v)."""
    wynik = {}
    for n, f in MAPA.items():
        z, o = np.zeros(1, np.float32), np.ones(1, np.float32)
        p = [np.array([float(c[0]) for c in f(uu, vv)]) for uu, vv in ((o, z), (z, o), (z, z))]
        wynik[n] = np.linalg.inv(np.stack([p[0] - p[2], p[1] - p[2], p[2]], 1))
    return wynik


def probkuj(obrazy, D):
    """Kolor nieba w kierunkach D (N×3) z plików ścian (tablice H×W×3) i numer ściany każdego kierunku."""
    K = np.zeros((len(D), 3), np.float32)
    sc = np.full(len(D), -1)
    for i, (n, minv) in enumerate(_odwrotne_mapy().items()):
        q = D @ minv.T
        dodatnie = q[:, 2] > 1e-6
        mian = np.where(dodatnie, q[:, 2], 1.0)
        u, v = q[:, 0] / mian, q[:, 1] / mian
        idx = np.nonzero(dodatnie & (np.abs(u) <= 1.0001) & (np.abs(v) <= 1.0001) & (sc < 0))[0]
        if idx.size == 0:
            continue
        im = obrazy[n]
        bok = im.shape[0]
        x = np.clip((u[idx] + 1) / 2 * bok - 0.5, 0, bok - 1)
        y = np.clip((1 - v[idx]) / 2 * bok - 0.5, 0, bok - 1)
        x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
        x1, y1 = np.minimum(x0 + 1, bok - 1), np.minimum(y0 + 1, bok - 1)
        fx, fy = (x - x0)[:, None], (y - y0)[:, None]
        K[idx] = ((im[y0, x0] * (1 - fx) + im[y0, x1] * fx) * (1 - fy) + (im[y1, x0] * (1 - fx) + im[y1, x1] * fx) * fy)
        sc[idx] = i
    return K, sc


def _obraz_z_plikow(obrazy, D, ksztalt, krawedzie=True):
    K, sc = probkuj(obrazy, D)
    K, sc = K.reshape(ksztalt + (3,)), sc.reshape(ksztalt)
    if krawedzie:                                       # przerywana czerwona kreska na krawędzi ściany sześcianu
        kr = np.zeros(ksztalt, bool)
        kr[:-1] |= sc[:-1] != sc[1:]
        kr[:, :-1] |= sc[:, :-1] != sc[:, 1:]
        yy, xx = np.nonzero(kr)
        m = ((xx + yy) // 6) % 2 == 0
        K[yy[m], xx[m]] = K[yy[m], xx[m]] * 0.45 + np.array([255, 40, 40], np.float32) * 0.55
    return Image.fromarray(np.clip(K + 0.5, 0, 255).astype(np.uint8), "RGB")


def _kamera(az, el, pole, szer, wys):
    f = _wektor(az, el)
    a = math.radians(az)
    prawo = np.array([math.cos(a), 0.0, math.sin(a)], np.float32)
    gora = np.cross(prawo, f)
    gora = gora / np.linalg.norm(gora)
    th = math.tan(math.radians(pole) / 2)
    xs = ((np.arange(szer) + 0.5) / szer * 2 - 1) * th * szer / wys
    ys = (1 - (np.arange(wys) + 0.5) / wys * 2) * th
    U, V = np.meshgrid(xs, ys)
    D = f[None, :] + U.reshape(-1, 1) * prawo[None, :] + V.reshape(-1, 1) * gora[None, :]
    return (D / np.linalg.norm(D, axis=1, keepdims=True)).astype(np.float32)


def plansza_do_gory(obrazy, szer=480, wys=360, krawedzie=True):
    """Widok w górę z plików ścian, złożony jak w Robloxie: rząd 62° i rząd 78° nad horyzontem w czterech kierunkach
    (pole 70°), pod spodem panorama górnej półkuli (góra = zenit, dół = horyzont)."""
    pw = 4 * szer * 2 // 8
    p = Image.new("RGB", (4 * szer, 2 * wys + pw), (30, 30, 30))
    for i, az in enumerate((0, 90, 180, 270)):
        for j, el in enumerate((62, 78)):
            p.paste(_obraz_z_plikow(obrazy, _kamera(az, el, 70.0, szer, wys), (wys, szer), krawedzie),
                    (i * szer, j * wys))
    az = np.radians((np.arange(4 * szer) + 0.5) / (4 * szer) * 360)
    el = np.radians(90 - (np.arange(pw) + 0.5) / pw * 90)
    A, E = np.meshgrid(az, el)
    D = np.stack([np.cos(E) * np.sin(A), np.sin(E), -np.cos(E) * np.cos(A)], -1).reshape(-1, 3).astype(np.float32)
    p.paste(_obraz_z_plikow(obrazy, D, (pw, 4 * szer), krawedzie), (0, 2 * wys))
    return p


def wczytaj_sciany(katalog):
    return {n: np.asarray(Image.open(os.path.join(katalog, "Niebo_%s.png" % n)).convert("RGB"), np.float32)
            for n in MAPA}


def main():
    ap = argparse.ArgumentParser(description="Kreskówkowe niebo B&C (6 ścian skyboxa)")
    ap.add_argument("--bok", type=int, default=1024)
    ap.add_argument("--wyj", default=WYJ)
    ap.add_argument("--ziarno", type=int, default=29)
    ap.add_argument("--plansza")
    ap.add_argument("--widok", help="plik PNG: cztery widoki z kamery gracza (bez zapisu ścian, gdy podany sam)")
    ap.add_argument("--bez-scian", action="store_true", help="tylko --widok / --do-gory, bez liczenia sześciu ścian")
    ap.add_argument("--do-gory", help="plik PNG: widok w górę i panorama z plików ścian (złożone jak w Robloxie)")
    ap.add_argument("--z-plikow", help="katalog ścian do --do-gory (domyślnie --wyj)")
    a = ap.parse_args()
    CH = chmury(a.ziarno)
    print("chmur: %d (%s)" % (len(CH), ", ".join("%s %d" % (n, sum(1 for c in CH if c["nazwa"] == n))
                                                  for n, *_ in KATEGORIE)))
    print("kontur: %.2f–%.2f°, krycie %d%%" % (min(c["w"] for c in CH), max(c["w"] for c in CH), KONTUR_KRYCIE * 100))
    if a.widok:
        plansza_widokow(CH, a.widok)
        print("widoki:", a.widok)
    if not a.bez_scian:
        os.makedirs(a.wyj, exist_ok=True)
        obrazy = {}
        for n in MAPA:
            obrazy[n] = sciana(a.bok, n, CH)
            obrazy[n].save(os.path.join(a.wyj, "Niebo_%s.png" % n))
            print("zapisano Niebo_%s.png" % n)
        wynik = styki({n: np.asarray(o, np.float32) for n, o in obrazy.items()})
        print("styki jak w Robloxie: największy skok na styku %.2f/255 (%s), wewnątrz ścian do %.2f"
              % (max(r[1] for r in wynik), max((r[1], r[0]) for r in wynik)[1], max(r[2] for r in wynik)))
        if a.plansza:
            plansza(obrazy, a.plansza)
            print("plansza:", a.plansza)
    if a.do_gory:
        plansza_do_gory(wczytaj_sciany(a.z_plikow or a.wyj)).save(a.do_gory, optimize=True)
        print("do góry:", a.do_gory)


if __name__ == "__main__":
    main()
