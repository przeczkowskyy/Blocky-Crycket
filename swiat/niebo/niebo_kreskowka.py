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

Sześć ścian skyboxa liczonych z KIERUNKU patrzenia (dla każdego piksela ściany wektor ze środka sześcianu), więc
ściany schodzą się bez szwów — o ile przypisanie ścian do kierunków zgadza się z Robloxem (MAPA i ROBLOX niżej;
sprawdzone zrzutami w Studio 29.11). Kontur i cień liczone w płaszczyźnie każdej chmury, nie na płaskim obrazie
ściany — dlatego nie ma przerw na krawędziach ścian. Wynik deterministyczny (ziarno).

    python -B swiat/niebo/niebo_kreskowka.py                  # 6 × PNG 1024 do assets/processed/Niebo/
    python -B swiat/niebo/niebo_kreskowka.py --bok 256 --wyj <katalog>   # szybki podgląd
    python -B swiat/niebo/niebo_kreskowka.py --plansza <plik.png>         # rozłożony sześcian (krzyż) do obejrzenia
    python -B swiat/niebo/niebo_kreskowka.py --widok <plik.png>           # cztery widoki „oczami gracza” (pole 70°)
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
    """Krzyż: Up nad Ft; w rzędzie Lf Ft Rt Bk; Dn pod Ft — do obejrzenia ciągłości."""
    b = obrazy["Ft"].size[0]
    p = Image.new("RGB", (4 * b, 3 * b), (40, 40, 40))
    for n, (x, y) in {"Up": (1, 0), "Lf": (0, 1), "Ft": (1, 1), "Rt": (2, 1), "Bk": (3, 1), "Dn": (1, 2)}.items():
        p.paste(obrazy[n], (x * b, y * b))
    if p.size[0] > 2048:                                   # plansza do oglądania i do repo — połowa rozmiaru wystarcza
        p = p.resize((2048, 1536), Image.LANCZOS)
    p.save(plik, optimize=True)


def plansza_widokow(CH, plik, szer=960, wys=540):
    p = Image.new("RGB", (2 * szer, 2 * wys))
    for i, az in enumerate((0, 90, 180, 270)):
        p.paste(widok(CH, az, szer=szer, wys=wys), ((i % 2) * szer, (i // 2) * wys))
    p.save(plik, optimize=True)


def main():
    ap = argparse.ArgumentParser(description="Kreskówkowe niebo B&C (6 ścian skyboxa)")
    ap.add_argument("--bok", type=int, default=1024)
    ap.add_argument("--wyj", default=WYJ)
    ap.add_argument("--ziarno", type=int, default=29)
    ap.add_argument("--plansza")
    ap.add_argument("--widok", help="plik PNG: cztery widoki z kamery gracza (bez zapisu ścian, gdy podany sam)")
    ap.add_argument("--bez-scian", action="store_true", help="tylko --widok, bez liczenia sześciu ścian")
    a = ap.parse_args()
    CH = chmury(a.ziarno)
    print("chmur: %d (%s)" % (len(CH), ", ".join("%s %d" % (n, sum(1 for c in CH if c["nazwa"] == n))
                                                  for n, *_ in KATEGORIE)))
    print("kontur: %.2f–%.2f°, krycie %d%%" % (min(c["w"] for c in CH), max(c["w"] for c in CH), KONTUR_KRYCIE * 100))
    if a.widok:
        plansza_widokow(CH, a.widok)
        print("widoki:", a.widok)
    if a.bez_scian:
        return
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
