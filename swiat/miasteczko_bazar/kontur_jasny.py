#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kontur w stylu jasnej sali na gotowej scenie miasteczka (zlecenie Pawła 9.12.2026: „cienki, ciepły brąz 6B4220, nie
czerń; podkładka wystająca o 0,12 st we wnętrzach i 0,18 st na budynkach oglądanych z daleka; bez Highlightów”).

Działa po styl_jasny.zastosuj (generuj.py → main), na liście części w świecie, i tylko dopisuje części:
- płyty (połacie dachów, drzwi, cokoły, czapy — najmniejszy wymiar ≤ 1/4 średniego): podkładka w tym samym CFrame,
  w grubości o 0,04 cieńsza od płyty, w dwóch pozostałych wymiarach większa o 2·K → brązowy rant wokół płyty;
- bryły stojące (ściany parteru, piętra, lukarny, kominy, filary, mury — obrót tylko wokół pionu): cztery pionowe listwy
  na narożnikach (2K × wysokość × 2K, środek na krawędzi) → kreska K na obu ścianach przy rogu i na sylwetce.
Bez kolizji i bez cienia; ta sama grupa co część (rusza się razem z nią). Pomija postacie, punkty E, ruchome wrota,
okna, posadzki, zieleń i tło. Liczba części rośnie o ok. 10%.
"""
import math

TUSZ = "6B4220"
K_BUDYNEK, K_WNETRZE = 0.18, 0.12

POMIN_GRUPY = ("/Niewidzialne", "/Chmury", "/Tlo", "/Rekwizyty/Zielsko", "/Uliczka", "/Teren", "_Interakcja", "/Barman",
               "/MistrzGier", "/Mag", "/Opiekunka", "/Trener", "/Zbrojmistrz", "/Pety", "/Start", "Wrota", "/Blokada",
               "/Zapory", "/Candy")                # /Candy: rekwizyty scenek Pawła mają własny kontur (11.12.2026)
POMIN_NAZWY = ("Okno szyba", "Bruk", "Posadzka", "Wybieg", "Kwiaty ziemia", "Kontur", "Drzewo", "Iglak", "Krzak",
               "Pagórek", "Grunt", "Woda", "Dym", "Szczeblina", "Rama okna", "Strop", "Kłoda")
BRYLY = ("Piętro", "Ściana", "Lukarna", "Komin", "Cokół", "Kamień muru", "Filar", "Cembrowina", "Mur", "Stragan lada",
         "Lada", "Wieża")
BUDYNEK = ("Piętro", "Ściana parteru", "Lukarna", "Komin", "Dach", "Kalenica", "Cokół", "Kamień muru", "Mur", "Filar",
           "Wieża", "Gzyms")


def _R(rx, ry, rz):
    """Macierz obrotu części; kąty w czesci.json są w RADIANACH (10.12.2026: wcześniej liczone jak stopnie — listwy
    narożne, gont i deski obróconych brył stały do 0,5 st obok)."""
    x, y, z = rx, ry, rz
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return ((cy * cz + sy * sx * sz, -cy * sz + sy * sx * cz, sy * cx),
            (cx * sz, cx * cz, -sx),
            (-sy * cz + cy * sx * sz, sy * sz + cy * sx * cz, cy * cx))


def dodaj(czesci, grupy, materialy, kolor=TUSZ, granice=None):
    """W miejscu dopisuje kontur. granice = (x0, x1, z0, z1) w świecie: listwa, która by z nich wystawała, odpada.
    Zwraca (płyty, listwy)."""
    smooth = materialy.index("SmoothPlastic")
    neon = materialy.index("Neon") if "Neon" in materialy else -1
    nowe = []
    n_pl = n_li = 0
    for c in list(czesci):
        if c[0] != 0 or c[12] == neon or c[13] > 0 or c[11].upper() == kolor:
            continue
        g = grupy[c[1]]
        if any(x in g for x in POMIN_GRUPY) or c[14].startswith(POMIN_NAZWY):
            continue
        dims = c[8:11]
        o = sorted(range(3), key=lambda i: dims[i])
        cienki, sredni = dims[o[0]], dims[o[1]]
        K = K_BUDYNEK if (c[14].startswith(BUDYNEK) or "/Kulisy" in g) else K_WNETRZE
        if sredni >= 2.0 and cienki <= 0.25 * sredni and cienki >= 0.1:
            s = list(dims)
            for i in range(3):
                s[i] = dims[i] - 0.04 if i == o[0] else dims[i] + 2 * K
            nowe.append([0, c[1], c[2], c[3], c[4], c[5], c[6], c[7], s[0], s[1], s[2], kolor, smooth, 0.0,
                         c[14] + " kontur", 3])
            n_pl += 1
        elif c[14].startswith(BRYLY) and min(dims) >= 1.2 and abs(c[5]) < 0.02 and abs(c[7]) < 0.02:
            M = _R(c[5], c[6], c[7])
            for ux in (-1, 1):
                for uz in (-1, 1):
                    lx, lz = ux * dims[0] / 2.0, uz * dims[2] / 2.0
                    wx = M[0][0] * lx + M[0][2] * lz
                    wz = M[2][0] * lx + M[2][2] * lz
                    if granice and not (granice[0] + 1.5 * K < c[2] + wx < granice[1] - 1.5 * K and
                                        granice[2] + 1.5 * K < c[4] + wz < granice[3] - 1.5 * K):
                        continue
                    # wysokość o 0,02 mniejsza: wierzch i spód listwy nie leżą w płaszczyźnie wierzchu bryły (migotanie)
                    nowe.append([0, c[1], c[2] + wx, c[3], c[4] + wz, c[5], c[6], c[7], 2 * K, dims[1] - 0.02, 2 * K, kolor,
                                 smooth, 0.0, c[14] + " kontur", 3])
                    n_li += 1
    czesci.extend(nowe)
    return n_pl, n_li


def gont(czesci, grupy, materialy, odstep=1.25, grubosc=0.1, ciemniej=0.8):
    """Kreski gontu na połaciach dachów (nazwa „Dach połać…”, blok-płyta): cienkie listwy na wierzchu, równoległe do okapu,
    co `odstep` st wzdłuż spadku, kolor połaci × 0,8 (spec Pawła: „gont na dachach, kolor × 0,8, nigdy czarne”). W miejscu."""
    smooth = materialy.index("SmoothPlastic")
    nowe = []
    for c in list(czesci):
        if c[0] != 0 or not c[14].startswith("Dach połać") or c[14].endswith("kontur"):
            continue
        if any(x in grupy[c[1]] for x in POMIN_GRUPY):
            continue
        dims = c[8:11]
        M = _R(c[5], c[6], c[7])
        osie = [(M[0][i], M[1][i], M[2][i]) for i in range(3)]       # lokalne osie w świecie (kolumny)
        t = min(range(3), key=lambda i: dims[i])                    # grubość
        reszta = [i for i in range(3) if i != t]
        okap = min(reszta, key=lambda i: abs(osie[i][1]))           # oś pozioma = wzdłuż okapu
        spad = [i for i in reszta if i != okap][0]
        if dims[spad] < 2.5 or dims[t] > 0.25 * dims[spad]:
            continue
        gora = 1.0 if osie[t][1] >= 0 else -1.0                     # wierzch połaci
        kol = "%02X%02X%02X" % tuple(int(round(int(c[11][i:i + 2], 16) * ciemniej)) for i in (0, 2, 4))
        n = int(dims[spad] / odstep)
        for k in range(1, n):
            u = -dims[spad] / 2.0 + k * dims[spad] / n
            lok = [0.0, 0.0, 0.0]
            lok[t] = gora * (dims[t] / 2.0 + grubosc / 2.0 - 0.02)
            lok[spad] = u
            w = [sum(M[r][i] * lok[i] for i in range(3)) for r in range(3)]
            sz = [0.0, 0.0, 0.0]
            sz[t], sz[spad], sz[okap] = grubosc, grubosc, dims[okap] - 0.1
            nowe.append([0, c[1], c[2] + w[0], c[3] + w[1], c[4] + w[2], c[5], c[6], c[7], sz[0], sz[1], sz[2], kol,
                         smooth, 0.0, c[14] + " gont", 3])
    czesci.extend(nowe)
    return len(nowe)


# 10.12.2026: kreski desek i słoje (spec Pawła: „łączenia desek, słoje na długich belkach”, ok. 0,1 st, kolor × 0,8).
# nazwa → (ile kresek, kierunek: „pion” = kreski pionowe na płycie, „dlugo” = wzdłuż najdłuższej osi)
DESKI = {"Drzwi skrzydło": (2, "pion"), "Okiennica": (1, "pion"), "Stragan lada": (3, "pion"), "Lada": (3, "pion"),
         "Ławka siedzisko": (2, "dlugo"), "Ławka oparcie": (1, "dlugo"), "Tablica deska": (2, "dlugo")}


def deski(czesci, grupy, materialy, szer=0.1, ciemniej=0.8):
    """Kreski łączeń desek (drzwi, okiennice, lady) i słoje (ławki, belki szachulca): cienkie listwy przechodzące przez
    część na wylot w jej najcieńszej osi (wystają 0,02 st z obu lic), równo rozłożone w poprzek, kolor części × 0,8.
    Bez kolizji i cienia, ta sama grupa. W miejscu; zwraca liczbę dopisanych części."""
    smooth = materialy.index("SmoothPlastic")
    nowe = []
    for c in list(czesci):
        reg = DESKI.get(c[14])
        if c[0] != 0 or not reg or any(x in grupy[c[1]] for x in POMIN_GRUPY):
            continue
        ile, kier = reg
        dims = c[8:11]
        M = _R(c[5], c[6], c[7])
        osie = [(M[0][i], M[1][i], M[2][i]) for i in range(3)]
        t = min(range(3), key=lambda i: dims[i])
        reszta = [i for i in range(3) if i != t]
        if kier == "pion":
            wzdl = max(reszta, key=lambda i: abs(osie[i][1]))         # oś najbardziej pionowa
        else:
            wzdl = max(reszta, key=lambda i: dims[i])                  # najdłuższa
        w_poprz = [i for i in reszta if i != wzdl][0]
        if dims[w_poprz] < 0.5 or dims[wzdl] < 0.8:
            continue
        kol = "%02X%02X%02X" % tuple(int(round(int(c[11][i:i + 2], 16) * ciemniej)) for i in (0, 2, 4))
        for k in range(1, ile + 1):
            u = -dims[w_poprz] / 2.0 + k * dims[w_poprz] / (ile + 1)
            if kier == "dlugo" and ile == 1:
                u = dims[w_poprz] * 0.18                               # słój lekko poza środkiem
            lok = [0.0, 0.0, 0.0]
            lok[w_poprz] = u
            w = [sum(M[r][i] * lok[i] for i in range(3)) for r in range(3)]
            sz = [0.0, 0.0, 0.0]
            sz[t], sz[w_poprz], sz[wzdl] = dims[t] + 0.04, szer, dims[wzdl] - 0.12
            nowe.append([0, c[1], c[2] + w[0], c[3] + w[1], c[4] + w[2], c[5], c[6], c[7], sz[0], sz[1], sz[2], kol,
                         smooth, 0.0, c[14] + " deska", 3])
    czesci.extend(nowe)
    return len(nowe)
