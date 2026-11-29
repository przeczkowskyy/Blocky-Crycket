# -*- coding: utf-8 -*-
"""Wspólne klocki bazaru: skorupa sklepu z wnętrzem, lada, półki, markiza, lampa, girlanda, punkty E i rejestr znaczników.

Zasady stylu bez zmian (D-041): przykazania z swiat/krzywe_miasteczko/PROJEKT.md rozdz. 1, kolory tylko z paleta.py,
elementy powtarzalne z zestaw.py (import, nie kopia). Nowe jest tylko to, czego stare miasteczko nie miało: WNĘTRZA
(D-084 — do sklepu się wchodzi, E na sprzedawcy otwiera okno 2D).

Skorupa sklepu (układ budynku: środek obrysu na ziemi, front z wejściem ku +Z, y = 0 = poziom bruku uliczki):
- parter H0 = 15 (ściany pionowe od ziemi do stropu — przykazanie 3), ściany 1,2, posadzka na 0,2;
- front od strony uliczki to SZEROKI OTWÓR (14–16 × 13) między wąskimi filarami — kamera gracza stoi wtedy za plecami
  postaci w otworze albo pod markizą na uliczce, a nie za ścianą (Roblox przysuwa kamerę, gdy coś ją zasłania);
- strop na 14,7 (płaski, z belkami), nad nim pełne, przechylone piętro z nawisem i dach-czapa (zestaw.dach_czapa) —
  krzywizna jest NAD wnętrzem, więc w środku nic nie wisi nisko;
- sprzedawca stoi za ladą przy tylnej ścianie, twarzą do wejścia; gracz staje przed ladą (punkt E) — kamera 12,5 za
  nim wypada w otworze wejścia.
"""
import math
import os
import sys

_TU = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(os.path.dirname(_TU))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)

from swiat.biblioteka.scena import razy_wektor  # noqa: E402
from swiat.krzywe_miasteczko import zestaw  # noqa: E402
from swiat.krzywe_miasteczko.paleta import cien  # noqa: E402

Y_PODLOGI = 0.2           # wierzch posadzki sklepu nad poziomem bruku
H_LADY = 3.0              # wierzch lady nad posadzką (dłonie sprzedawcy ×0,85 leżą na ladzie)
# 29.11.2026 (sesja główna Karola i Pawła: budynki „strasznie nisko”, mają urosnąć i być masywniejsze): dwa piętra nad
# parterem zamiast jednego i dachy wyższe o 40% — parter, wnętrza, NPC i punkty E bez zmian
PIETRA = 2
WZROST_DACHU = 1.4

# --------------------------------------------------------------------------- rejestr znaczników (świat Studio)
ZNACZNIKI = []
# dodatkowe bloki do znaczniki.json spoza listy „wszystkie” (np. miejsca stanowisk treningu AFK w sali Training Center)
DODATKI = {}


def swiat(s, p):
    """Punkt z bieżącego układu lokalnego sceny → świat (ten sam rachunek co Scena.dodaj)."""
    R, t, k = s._stos[-1]
    q = razy_wektor(R, p)
    return [round(t[i] + k * q[i], 3) for i in range(3)]


def kierunek(s, d):
    R, _, _ = s._stos[-1]
    q = razy_wektor(R, d)
    n = math.sqrt(sum(v * v for v in q)) or 1.0
    return [round(v / n, 4) for v in q]


def znacznik(s, typ, id_, pos, **pola):
    """Zapisz znacznik: typ (start, sklep, portal, dzialka, zagroda, tablica, training_center, las, lochy, …),
    id i punkt w bieżącym układzie; reszta pól (np. kier=(x,y,z) w układzie lokalnym) trafia do znaczniki.json."""
    z = {"typ": typ, "id": id_, "swiat": swiat(s, pos)}
    for k, v in pola.items():
        if k in ("kier", "normalna") and v is not None:
            z[k] = kierunek(s, v)
        elif k in ("punkt", "podpowiedz", "stoisko") and v is not None:
            z[k] = swiat(s, v)
        else:
            z[k] = v
    ZNACZNIKI.append(z)
    return z


def punkt_e(s, grupa, id_, stoisko, podpowiedz, **pola):
    """Dwa niewidzialne zaczepy w podgrupie `<grupa>/_Interakcja` (bez kolizji i cienia):
    „Punkt E <id>” — płytka 2 × 0,2 × 2 na posadzce tam, gdzie staje gracz (stoisko = (x, z) albo (x, y, z));
    „Podpowiedź E <id>” — kostka 1 × 1 × 1 na wysokości piersi sprzedawcy (tu skrypt wstawia ProximityPrompt).
    Rejestruje znacznik typu pola["typ"] (domyślnie „sklep”)."""
    st = (stoisko[0], Y_PODLOGI, stoisko[1]) if len(stoisko) == 2 else stoisko
    with s.grupa(grupa + "/_Interakcja"), s.cechy(kolizja=False, cien=False):
        s.blok("Punkt E " + id_, (st[0], st[1] + 0.1, st[2]), (2.0, 0.2, 2.0), "biel", alfa=1.0)
        s.blok("Podpowiedź E " + id_, podpowiedz, (1.0, 1.0, 1.0), "biel", alfa=1.0)
    typ = pola.pop("typ", "sklep")
    if "model" in pola:
        pola["model"] = s.korzen + "/" + pola["model"]          # pełna ścieżka Modelu sprzedawcy w Studio
    return znacznik(s, typ, id_, st, stoisko=st, podpowiedz=podpowiedz, grupa_zaczepu=s.korzen + "/" + grupa + "/_Interakcja",
                    czesc_stoiska="Punkt E " + id_, czesc_podpowiedzi="Podpowiedź E " + id_, **pola)


# --------------------------------------------------------------------------- skorupa sklepu
def skorupa(s, rnd, W, D, sciana, dach, H0=15.0, T=1.2, otwor=14.0, otwor_x=0.0, H_otw=13.0,
            posadzka=("drewno_jasne", "WoodPlanks"), hp=7.0, nawis=(2.4, 0.6, 1.0, 0.8), rz_p=5.0, ry_p=4.0,
            dach_h=10.0, rz_d=-9.0, okap=2.4, okap_bok=1.4, podzial=0.62, markiza=None, okna_pietra=("prostokat", "okragle"),
            swiatlo="neon_okno", okna_boczne=(1, 1), szczyt=True, kalenica=None, komin=None, duet="rycerz",
            na_pietrze=None, na_dachu=None, otwarty_bok=None, lukarny=None, pietra=None, wzrost_dachu=None):
    """Pusty w środku budynek-sklep w stylu low poly (D-168, 28.11.2026; wcześniej „krzywy” — przechyły rz_p, ry_p,
    rz_d, podzial, kalenica, duet, okna_pietra i swiatlo zostają w podpisie dla zgodności modułów, ale nie są używane:
    bryły stoją prosto). Wnętrze, otwór, strop i wszystkie części z kolizją mają TE SAME wymiary co dotąd (wnętrza, NPC,
    punkty E i kamera bez zmian). Z zewnątrz: kamienny cokół 2,4, parter z tynku z łatami cegieł, słupy narożne
    i futryna z gładkiego ciemnego drewna, piętro wysunięte o nawis (front, tył, lewy, prawy) z muru pruskiego z oknami
    i skrzynkami kwiatów, gruby dach w kolorze kodu z wiatrownicami, lukarnami i ceglanym kominem.
    Zwraca {"wn": (x0, x1, z0, z1), "otwor": (xa, xb, H_otw), "H0", "front", "W1", "D1", "top", "dach": info}.
    otwarty_bok = (sx, z0, z1): bok sx (−1 lewy, 1 prawy) ma przejście od z0 do z1 na wysokość H_otw — ściana i cokół
    tylko poza nim, nad przejściem podciąg (do dobudowanej sali, np. Training Center 25.11.2026); domyślnie pełne boki.
    pietra / wzrost_dachu (29.11.2026, sesja główna Karola i Pawła: „te budynki wszystkie, żeby urosły, były większe,
    masywniejsze, przykrywały większy obszar… strasznie nisko te budynki”): liczba pięter nad parterem (domyślnie
    PIETRA = 2; drugie wysunięte znów nad pierwsze — front +0,6, tył +1,0 st, boki bez zmian, bo sąsiedzi w rzędzie stoją
    tuż obok) i mnożnik wysokości dachu (domyślnie WZROST_DACHU). Parter, wnętrze, strop i punkty E bez zmian."""
    from swiat.miasteczko_bazar import styl
    xa, xb = otwor_x - otwor / 2.0, otwor_x + otwor / 2.0
    zf, zb = D / 2.0, -D / 2.0
    nazwa = s._grupy[-1]
    znacznik(s, "wejscie", "wejscie_" + nazwa, (otwor_x, 0.0, zf), kier=(0, 0, 1), szer=round(otwor - 0.2, 2),
             wys=round(H_otw - 0.1 - Y_PODLOGI, 2), budynek=nazwa,
             opis="światło wejścia (szerokość × wysokość nad posadzką) — jedno wejście do budynku")
    xl, xr = -W / 2.0, W / 2.0
    tynk = sciana
    CK = 2.4                                                   # wysokość kamiennego cokołu
    # --- posadzka, ściany (kolizja) — wymiary jak dotąd
    s.blok("Posadzka", (0, (Y_PODLOGI - 0.15) / 2.0, 0), (W - 0.2, Y_PODLOGI + 0.15, D - 0.2), posadzka[0], posadzka[1])
    s.blok("Próg", (otwor_x, 0.125, zf - T / 2.0), (otwor - 0.2, 0.35, T + 0.3), styl.KAMIEN_C, "Cobblestone")

    def odcinki_boku(sx, a, b):
        if not otwarty_bok or otwarty_bok[0] != sx:
            return [(a, b)]
        return [(p, q) for p, q in ((a, max(a, otwarty_bok[1])), (min(b, otwarty_bok[2]), b)) if q - p > 0.05]

    s.blok("Ściana tył", (0, H0 / 2.0, zb + T / 2.0), (W - 2 * T, H0, T), tynk)
    for sx in (-1, 1):
        for a, b in odcinki_boku(sx, -D / 2.0, D / 2.0):
            s.blok("Ściana bok", (sx * (W / 2.0 - T / 2.0), H0 / 2.0, (a + b) / 2.0), (T, H0, b - a), tynk)
    if otwarty_bok:
        sx, a, b = otwarty_bok
        s.blok("Ściana podciąg", (sx * (W / 2.0 - T / 2.0), (H_otw + H0) / 2.0, (a + b) / 2.0), (T, H0 - H_otw, b - a), tynk)
    filary = []
    for a, b in ((xl + T, xa), (xb, xr - T)):
        if b - a > 0.05:
            s.blok("Ściana filar", ((a + b) / 2.0, H0 / 2.0, zf - T / 2.0), (b - a, H0, T), tynk)
            filary.append((a, b))
    s.blok("Ściana nadproże", (otwor_x, (H_otw + H0) / 2.0, zf - T / 2.0), (otwor, H0 - H_otw, T), tynk)
    s.blok("Strop", (0, H0 - 0.25, 0), (W - 2 * T, 0.5, D - 2 * T), "drewno_jasne", "Wood")
    # --- kamienny cokół na zewnątrz (bez kolizji, 0,25 przed ścianą — jak dawny cokół)
    styl.cokol(s, W + 0.5, (0, 0, zb), gl=0.5, wys=CK)
    for sx in (-1, 1):
        for a, b in odcinki_boku(sx, -D / 2.0 - 0.25, D / 2.0 + 0.25):
            styl.cokol(s, b - a, (sx * W / 2.0, 0, (a + b) / 2.0), gl=0.5, wys=CK, ry=90)
    for a, b in filary:
        ca, cb = (a - 0.6, b - 0.15) if b <= xa + 1e-6 else (a + 0.15, b + 0.6)
        styl.cokol(s, cb - ca, ((ca + cb) / 2.0, 0, zf), gl=0.5, wys=CK)
    with s.cechy(kolizja=False):
        for z in (-D / 4.0, D / 4.0):
            s.blok("Belka stropu", (0, H0 - 0.85, z), (W - 2 * T, 0.7, 0.8), "drewno_ciemne", "Wood")
        for sx in (-1, 1):                                     # słupy narożne z gładkiego ciemnego drewna
            for sz in (-1, 1):
                s.blok("Szachulec słup", (sx * (W / 2.0 - 0.3), (CK + H0) / 2.0, sz * (D / 2.0 - 0.3)), (1.0, H0 - CK, 1.0),
                       styl.DREWNO_CIEMNE)
        # futryna otworu Z KOLIZJĄ (kamera Poppercam zatrzymuje się tylko na częściach z kolizją — próba 17.11.2026)
        with s.cechy(kolizja=True):
            for x in (xa - 0.35, xb + 0.35):
                s.blok("Futryna", (x, (Y_PODLOGI + H_otw) / 2.0, zf - T / 2.0), (0.9, H_otw - Y_PODLOGI, T + 0.7), styl.DREWNO_CIEMNE)
            s.blok("Futryna", (otwor_x, H_otw + 0.35, zf - T / 2.0), (otwor + 1.8, 0.9, T + 0.7), styl.DREWNO_CIEMNE)
        for sx in (-1, 1):                                     # zastrzały w górnych rogach otworu (łuk)
            s.blok("Szachulec zastrzał", (otwor_x + sx * (otwor / 2.0 - 0.9), H_otw - 0.6, zf + 0.15), (0.6, 2.6, 0.5),
                   styl.DREWNO_CIEMNE, rot=(0, 0, sx * -42))
    # okna na filarach przy otworze (gdy filar ma ≥ 4,4 st) — ze skrzynką kwiatów
    for i, (a, b) in enumerate(filary):
        if b - a >= 4.4:
            styl.okno(s, ((a + b) / 2.0, H_otw * 0.55, zf), min(2.8, b - a - 1.6), 3.2, skrzynka=True, k=i)
    # --- okna w bocznych ścianach + poświata od środka
    for sx, n in ((-1, okna_boczne[0]), (1, okna_boczne[1])):
        for i in range(n):
            z = (-D * 0.12 if n == 1 else (-D * 0.25 + i * D * 0.32)) + rnd.uniform(-0.8, 0.8)
            if otwarty_bok and otwarty_bok[0] == sx and otwarty_bok[1] - 2.0 <= z <= otwarty_bok[2] + 2.0:
                continue
            with s.uklad(pos=(sx * W / 2.0, 0, z), obrot=(0, 90 * sx, 0)):
                styl.okno(s, (0, 7.5, 0), 3.0, 3.6, skrzynka=True, okiennice=(styl.OKIENNICE if i == 0 and sx < 0 else None), k=i + 1)
            with s.uklad(pos=(sx * (W / 2.0 - T), 0, z), obrot=(0, -90 * sx, 0)):   # etap 2: okno od środka
                styl.okno(s, (0, 7.5, 0), 3.0, 3.6)
    # --- wnętrze w nowym stylu (28.11.2026): dywan za progiem i półka z garnkami nad głową na lewej ścianie (bez kolizji)
    styl.dywan(s, (otwor_x, Y_PODLOGI, zf - T - 3.2), min(otwor - 3.0, 9.0), 5.0, kolor=dach)
    if not (otwarty_bok and otwarty_bok[0] == -1):
        with s.uklad(pos=(xl + T, 10.4, zf - T - 4.5), obrot=(0, 90, 0)):
            styl.polka_scienna(s, (0, 0, 0), 5.0, k=len(s.czesci) % 5)
    # --- markiza nad wejściem (spód ≥ 12,4: kamera i głowa przechodzą pod nią)
    if markiza:
        markiza_pasy(s, (otwor_x, H_otw + 1.15, zf + 0.25), otwor + 2.0, 3.2, markiza)
    # --- piętro wysunięte o nawis (front, tył, lewy, prawy), prosto, z muru pruskiego
    nf, nb, nl, nr = nawis
    W1, D1 = W + nl + nr, D + nf + nb
    x1, z1 = (nr - nl) / 2.0, (nf - nb) / 2.0
    wynik = {"wn": (xl + T, xr - T, zb + T, zf - T), "otwor": (xa, xb, H_otw), "H0": H0, "front": zf, "W1": W1, "D1": D1}
    styl.belki_nawisu(s, W1 - 1.0, zf + 0.3, H0)
    n_pieter = PIETRA if pietra is None else max(1, int(pietra))
    H = dach_h * (WZROST_DACHU if wzrost_dachu is None else wzrost_dachu) if dach_h > 0 else 0.0
    with s.uklad(pos=(x1, H0, z1)):
        styl.pietro(s, W1, D1, hp, tynk, okna_bok=True, k=len(s.czesci) % 4)
        if na_pietrze:
            na_pietrze(s, {"W1": W1, "D1": D1, "hp": hp})
        # kolejne piętra (29.11.2026): każde wysunięte nad poprzednie z przodu i z tyłu (mur pruski, okna, belki stropu)
        y, Wn, Dn, zn = hp, W1, D1, 0.0
        for i in range(1, n_pieter):
            hp2 = max(5.5, round(hp * 0.92, 2))
            Dn2 = Dn + 0.6 + 1.0
            zn2 = zn + (0.6 - 1.0) / 2.0
            styl.belki_nawisu(s, Wn - 1.0, zn + Dn / 2.0 + 0.2, y)
            with s.uklad(pos=(0, y, zn2)):
                styl.pietro(s, Wn, Dn2, hp2, tynk, okna_bok=True, k=(len(s.czesci) + i) % 4)
            y, Dn, zn = y + hp2, Dn2, zn2
        with s.uklad(pos=(0, y, zn)):
            info = None
            if H > 0:
                n_luk = lukarny if lukarny is not None else (2 if Wn >= 22 else 1)
                info = styl.dach(s, Wn, Dn, H, dach, okap=min(okap, 2.0), okap_bok=okap_bok, szczyt=tynk, lukarny=n_luk,
                                 komin=komin if komin else (1 if Wn >= 20 else None), kolizja=False)
                wynik["dach"] = info
            if na_dachu:
                na_dachu(s, {"W1": Wn, "D1": Dn, "dach_h": H, "okap": okap, "podzial": 0.5,
                             "info": info or {"z_kalenicy": 0.0, "wys": 0.0, "kat": 0.0}})
            wynik["swiat_dachu"] = swiat(s, (0, 0, 0))
    wynik["top"] = H0 + y + H
    wynik["pietra"] = n_pieter
    return wynik


# --------------------------------------------------------------------------- elementy wnętrz i fasad
def markiza_pasy(s, pos, szer, wysiegnik, kolory, kat=22.0, n=None):
    """Markiza w pasy nad wejściem: pos = środek górnej krawędzi przy ścianie (+Z na zewnątrz), wysięgnik ku +Z, opada
    o `kat`°. kolory = (kolor kodu, "biel"). Bez kolizji. Części: n + 3 (n pasów, rant, 2 wsporniki)."""
    n = n or max(5, int(round(szer / 2.2)) | 1)
    pas = szer / n
    with s.uklad(pos=pos, obrot=(kat, 0, 0)), s.cechy(kolizja=False):
        for i in range(n):
            x = -szer / 2.0 + pas * (i + 0.5)
            s.blok("Markiza", (x, 0.05 * (i % 2), wysiegnik / 2.0), (pas + 0.02, 0.35, wysiegnik), kolory[i % 2], "Fabric")
        with s.cechy(cien=False):
            s.blok("Markiza ząbki", (0, -0.45, wysiegnik - 0.15), (szer - 0.3, 0.8, 0.3), kolory[0], "Fabric")
        s.blok("Markiza rant", (0, -0.25, wysiegnik / 2.0), (szer + 0.5, 0.25, wysiegnik + 0.5), "tusz")
    with s.cechy(kolizja=False, cien=False):
        for sx in (-1, 1):
            s.belka("Markiza wspornik", (pos[0] + sx * (szer / 2.0 - 0.6), pos[1] - 1.4, pos[2]),
                    (pos[0] + sx * (szer / 2.0 - 0.6), pos[1] - wysiegnik * math.sin(math.radians(kat)) - 0.2,
                     pos[2] + wysiegnik * math.cos(math.radians(kat)) - 0.3), 0.3, "tusz", "SmoothPlastic", 0.3)


def lada(s, pos, dl, kolor="drewno_jasne", blat="drewno", akcent=None, gl=2.4, ry=0.0):
    """Lada sklepowa: korpus dl × H_LADY × gl (WoodPlanks, z kolizją) na posadzce, blat wysunięty, listwy i obrys tuszem,
    pas w kolorze kodu. pos = środek podstawy (y = posadzka). Części: 6."""
    with s.uklad(pos=pos, obrot=(0, ry, 0)):
        s.blok("Lada", (0, H_LADY / 2.0, 0), (dl, H_LADY - 0.2, gl), kolor, "WoodPlanks")
        with s.cechy(kolizja=False):
            s.blok("Lada blat", (0, H_LADY - 0.05, 0.1), (dl + 0.6, 0.4, gl + 0.5), blat, "Wood")
            s.blok("Lada rant", (0, H_LADY - 0.3, 0.1), (dl + 0.8, 0.25, gl + 0.7), "tusz")
            s.blok("Lada cokół", (0, 0.3, 0.05), (dl + 0.2, 0.6, gl + 0.2), "tusz")
            if akcent:
                s.blok("Lada pas", (0, 1.6, gl / 2.0 + 0.05), (dl - 1.2, 0.8, 0.2), akcent)
            for x in (-dl / 2.0 + 1.2, dl / 2.0 - 1.2):
                s.blok("Lada listwa", (x, 1.4, gl / 2.0 + 0.06), (0.5, 2.0, 0.2), cien(s, kolor, 0.8))


def polka(s, pos, dl, ry=0.0, kolor="drewno", wsporniki="tusz"):
    """Półka ścienna: deska dl × 0,4 × 1,4 i dwa wsporniki; pos = środek deski przy ścianie (+Z od ściany). Części: 3."""
    with s.uklad(pos=pos, obrot=(0, ry, 0)), s.cechy(kolizja=False):
        s.blok("Półka", (0, 0, 0.7), (dl, 0.4, 1.4), kolor, "Wood")
        with s.cechy(cien=False):
            for x in (-dl / 2.0 + 0.8, dl / 2.0 - 0.8):
                s.blok("Półka wspornik", (x, -0.55, 0.45), (0.3, 0.8, 0.8), wsporniki)


def lampa(s, pos, swiatlo="neon_okno", lancuch=2.0):
    """Lampa wisząca ze stropu: łańcuszek, daszek-romb tuszem, świecąca kostka Neon. pos = punkt zawieszenia. Części: 4."""
    x, y, z = pos
    with s.cechy(kolizja=False):
        s.blok("Lampa łańcuch", (x, y - lancuch / 2.0, z), (0.25, lancuch, 0.25), "tusz")
        s.blok("Lampa daszek", (x, y - lancuch - 0.2, z), (1.8, 0.45, 1.8), "tusz", rot=(0, 45, 0))
        with s.cechy(cien=False):
            s.blok("Lampa światło", (x, y - lancuch - 1.15, z), (1.2, 1.5, 1.2), swiatlo,
                   "Neon" if swiatlo.startswith("neon_") else "SmoothPlastic")
        s.blok("Lampa spód", (x, y - lancuch - 2.05, z), (1.4, 0.35, 1.4), "tusz", rot=(0, 45, 0))


def girlanda(s, a, b, kolory, ugiecie=1.6, n=9):
    """Girlanda chorągiewek nad uliczką od punktu a do b (świat lokalny bazaru): sznurek z 4 odcinków ugiętych w łuk
    i n trójkątnych chorągiewek z klinów (Fabric). Bez kolizji i cienia. Części: 4 + n."""
    def p(t):
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - ugiecie * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t)
    kier = math.degrees(math.atan2(b[0] - a[0], b[2] - a[2]))
    with s.cechy(kolizja=False, cien=False):
        for i in range(4):
            s.belka("Girlanda sznurek", p(i / 4.0), p((i + 1) / 4.0), 0.2, "drewno_ciemne", "SmoothPlastic", 0.2)
        for i in range(n):
            t = (i + 0.5) / n
            x, y, z = p(t)
            s.klin("Girlanda chorągiewka", (x, y - 1.0, z), (0.25, 1.9, 1.6), kolory[i % len(kolory)], "Fabric",
                   rot=(180, kier + 90, 0))


def szyld_na_pietrze(s, p, x, rysuj, skala=1.0, ry=20.0, rz=-8.0, wysun=2.0, y=None, rx=-6.0):
    """Szyld-rekwizyt przed frontem piętra (wywołanie w układzie piętra, p = słownik z na_pietrze): krótki wysięgnik
    z dwóch belek tuszem od lica do górnej krawędzi szyldu i sam szyld rysowany funkcją rysuj(s) w płaszczyźnie XY
    (front +Z), obrócony o ry ku placowi i pochylony o rz w bok (przykazanie 7). Bez kolizji."""
    D1, hp = p["D1"], p["hp"]
    yc = hp * 0.42 if y is None else y
    zc = D1 / 2.0 + wysun
    with s.cechy(kolizja=False):
        for dx in (-1.6, 1.6):
            s.belka("Wysięgnik", (x + dx, yc + 2.6, D1 / 2.0 - 0.2), (x + dx * 0.8, yc + 2.2, zc), 0.6, "tusz", "SmoothPlastic", 0.6)
        with s.uklad(pos=(x, yc, zc), obrot=(rx, ry, rz), skala=skala):
            rysuj(s)


def wysiegnik(s, p0, dl, kolor="tusz", grub=0.9):
    """Wysięgnik szyldu: belka od punktu mocowania p0 ku +Z o długości dl, zastrzał pod spodem i złota gałka na końcu.
    Bez kolizji. Zwraca punkt końca (x, y, z). Części: 3."""
    x, y, z = p0
    b = (x, y, z + dl)
    with s.cechy(kolizja=False):
        s.belka("Wysięgnik", p0, b, grub, kolor, "SmoothPlastic", grub)
        s.belka("Wysięgnik zastrzał", (x, y - 3.0, z + 0.2), (x, y - 0.2, z + dl * 0.6), grub * 0.7, kolor, "SmoothPlastic",
                grub * 0.7)
        s.blok("Wysięgnik gałka", (x, y, z + dl + 0.3), (1.3, 1.3, 1.3), "zloto", rot=(45, 0, 45))
    return b


def scianka(s, pos, dl, wys=10.0, ry=0.0, kolor="kamien_cieply", gl=1.6):
    if gl == 1.6:                                              # 28.11.2026: łączniki w stylu low poly (styl.scianka)
        from swiat.miasteczko_bazar import styl
        return styl.scianka(s, pos, dl, wys=wys, ry=ry)
    """Ścianka-łącznik między budynkami (zamyka szczelinę, w którą nie zmieściłby się gracz): korpus z kolizją, cokół,
    czapa tuszem. pos = środek podstawy. Części: 3."""
    with s.uklad(pos=pos, obrot=(0, ry, 0)):
        s.blok("Ścianka", (0, wys / 2.0, 0), (dl, wys, gl), kolor)
        with s.cechy(kolizja=False):
            s.blok("Ścianka cokół", (0, 0.6, 0), (dl + 0.3, 1.2, gl + 0.4), "kamien_cokol", "Cobblestone")
            s.blok("Ścianka czapa", (0, wys + 0.25, 0), (dl + 0.5, 0.5, gl + 0.5), "tusz")
