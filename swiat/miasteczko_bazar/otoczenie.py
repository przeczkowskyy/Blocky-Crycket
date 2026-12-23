#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Otoczenie mapy (3.12.2026, sesja z przewodnikiem 2.12, „Do poprawy w grze” pkt 3: „z kilku miejsc widać pustkę
i »lewitującą« mapę … Ma nie być takiego miejsca nigdzie”). Jeden osobny kontener Studio `Workspace/OtoczenieMapy`
wokół całej mapy (miasteczko + Las, Bagno, Dżungla w linii pasa, oś Z −700):

    python -B swiat/miasteczko_bazar/otoczenie.py              # → swiat/miasteczko_bazar/otoczenie/czesci.json + tabela
    python -B swiat/miasteczko_bazar/otoczenie.py --sprawdz    # kontrola (kod 1): plik aktualny, omijanie, pierścień, budżet

Skąd dziury (pomiar promieniami w Studio 3.12.2026, kamera gracza do maksymalnego oddalenia 128 st): grunt tła
miasteczka i krain kończy się 600–700 st od osi (X 394…2780, Z −1360…50), a Baseplate jest przezroczysta — z kamery
uniesionej przy maksymalnym oddaleniu (ok. 78 st nad ziemią) promienie tuż pod horyzontem lecą w pustkę za krawędzią
gruntu; do tego wycięcie w ziemi tła miasteczka pod podglądami low poly (na południe od miasteczka) i koniec gruntu
za Dżunglą. Ten moduł dokłada dwie rzeczy, bez ruszania map:

  1. Ziemia — płyty gruntu do horyzontu (wierzch −1,0, czyli pod istniejącą ziemią tła o wierzchu 0,1, więc widać je
     tylko tam, gdzie wcześniej była pustka), w kolorach dalekiej ziemi sąsiedniego tła (bez szwu): miasto i Las,
     Bagno, Dżungla, piasek za końcem Dżungli. Omijają miasteczko i linię krain (|v| ≤ 115), gdzie są doły strumieni.
     Pod miasteczkiem i linią krain (wierzch −4, niżej niż najniższa widoczna część map) dwie płyty „Spód linii
     krain” — łapią widok przez szwy między płytami map.
  2. Góry — zamknięty pierścień (elipsa wokół całej mapy, 2000–3200 st od jej środka) z gór w stylu tła miasteczka:
     ostrosłupy na wspólnym cokole ze schodkowego wzgórza, przed nimi pas ciemnego lasu (za Dżunglą — wydmy).
     Grzbiet nigdzie nie schodzi poniżej H_MIN (kontrola liczy obwiednię wzdłuż elipsy), więc żaden promień spod
     horyzontu z kamery gracza (≤ ok. 95 st nad ziemią) nie wyleci w pustkę. Kolory gór jak tło krainy w danym
     odcinku X, zmieszane z barwą horyzontu MGLA (jak w dalekim mieście i dalekim tle krain).

Tanio, pod telefon: ok. 300 części (proste bryły, bez tekstur, bez kolizji, bez cienia, CanTouch wyłączony przez
studio_buduj). Modele dostają w Studio ModelStreamingMode = Persistent (otoczenie_studio.py) — stoją dalej niż promień
streamingu (1024), więc bez tego telefon by ich nie miał. Nic nie zachodzi na: miasteczko z jego tłem, krainy
z dalekim tłem, linię dalszych krain (rezerwacja Pustyni — tylko płyta gruntu pod nią, wierzch −1,0) ani cudze sceny
w Studio (OMIJAJ: makieta Teleportu, Wybór klasy, areny walki, TestWalki2, podglądy). Kamery przelotów krain
(wysokość 10–33 st nad pasem) i scen bram są w linii pasa — pierścień stoi ponad 1000 st dalej.
Status: propozycja (do oceny Karola).
"""
import argparse
import json
import math
import os
import random
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from swiat.biblioteka.scena import Scena, macierz_obrotu  # noqa: E402

WYJ = os.path.join(TU, "otoczenie", "czesci.json")
KORZEN = "Workspace/OtoczenieMapy"
ZIARNO = 31203
MGLA = "C3D6E8"                       # barwa horyzontu (jak dalekie_miasto.MGLA i swiat/biomy/dalekie_tlo.MGLA)
LIMIT = 420                           # budżet części całego kontenera

# --- ziemia
Y_WIERZCH, GRUBOSC = -1.0, 2.0        # 1,1 st pod ziemią tła (wierzch 0,1) — bez migotania także z daleka
ZIEMIA_X = (-1750.0, 5450.0)
ZIEMIA_Z = (-3050.0, 1650.0)          # pasy północny i południowy dzielone na rzędy ≤ 2048 st
# miasteczko (Teren X 864…1084, Z −810…−590) i linia krain z kulisami (X do końca ziemi grupy Koniec 2780, |v| ≤ 115;
# 3.12.2026: z 2810 → 2780 — pomiar „po” znalazł szparę X 2780…2810 za piaskiem Końca)
WYCIECIE = (860.0, 2780.0, -815.0, -585.0)
# pod linią krain i miasteczkiem (poniżej najniższej widocznej części map: −3,0 st, odczyt Studio 3.12.2026) i pod
# brzegami płyt otoczenia: łapie widok przez szwy między płytami (pomiar: promień biegnący dokładnie wzdłuż styku płyt
# Dżungli i Końca na X 2386 przechodził pod brzeg płyt otoczenia i wylatywał w pustkę)
Y_SPOD, SPOD_KOLOR, SPOD_ZAPAS = -4.0, "4F6B3A", 50.0   # zapas: pod brzegami wycięcia (styk z płytami otoczenia)
# kolumny X i kolory dalekiej ziemi sąsiedniego tła (ten sam kolor co ich zewnętrzne płyty — bez szwu); granice
# kolumn 4 st obok granic płyt tła (1706, 1964, 2386), żeby styk płyt tła nie leżał nad stykiem płyt otoczenia
KOLUMNY = (
    (-1750.0, 278.0, "91C286"),       # miasto (dalekie_miasto: mgla(TRAWA, 0.42)) i Las
    (278.0, 1710.0, "91C286"),
    (1710.0, 1968.0, "6E7F63"),       # Bagno (dalekie_tlo: dalsza ziemia)
    (1968.0, 2390.0, "57925F"),       # Dżungla
    (2390.0, 2780.0, "E8CE95"),       # Pustynia (do muru bramy Gór, X 2776)
    (2780.0, 3818.0, "D3E3F6"),       # Góry (23.12.2026): morze chmur, niżej niż grunt — kraina stoi nad urwiskiem
    (3818.0, 5450.0, "D3E3F6"),
)
X_CHMUR, Y_CHMUR = 2780.0, -7.6       # od tego X płyty są chmurami: wierzch 0,6 pod morzem chmur mapy (CHMURY_Y = −7)

# --- pierścień gór: elipsa wokół całej mapy
SRODEK = (1850.0, -700.0)
OS_A, OS_B = 3200.0, 2000.0           # półosie X, Z (zachód X −1350 = ok. 2200 st za miasteczkiem, wschód X 5050 — za
                                      # końcem rezerwacji Pustyni 4460; TestWalki2 ok. 700 st wewnątrz pierścienia)
CIECIWA = 320.0                       # długość odcinka pierścienia (st)
ZAKLADKA = 40.0                       # cokoły sąsiednich odcinków zachodzą na siebie
COKOL_H, COKOL_G = 80.0, 380.0        # wspólny cokół: wysokość (stała — góry stoją na jednym poziomie), głębokość
GORA_H = (100.0, 230.0)               # wysokość ostrosłupa nad cokołem
GORA_DL = 0.75                        # połowa długości podstawy góry = 0,75 cięciwy (sąsiednie góry zachodzą na siebie)
GORA_GL = 0.85                        # połowa głębokości podstawy góry = 0,85 połowy cokołu
H_MIN = 105.0                         # obwiednia grzbietu wzdłuż elipsy nigdzie niżej (kamera gracza ≤ ok. 95 st)
LAS_H, LAS_G, LAS_ODST = (20.0, 32.0), 70.0, 30.0   # pas lasu u stóp gór (od wewnętrznej strony)
F_COKOL, F_GORA, F_LAS = 0.46, 0.52, 0.34           # ile „powietrza” w kolorze (pierścień jest 3× dalej niż horyzont tła)

PALETY = (   # (do X, cokół, góry, las) — odcinki X jak dalekie tło krain
    (1706.0, "5E9E48", ("5E8F6A", "6E8FA0", "5A7F70"), ("2A5A2B", "30642C", "2F5732")),   # miasto i Las
    (1964.0, "667A50", ("6E8070", "7A8A90", "687A6A"), ("34402E", "3A4632", "3E5734")),   # Bagno
    (2386.0, "3F8F45", ("4F8F6A", "5A9A7A", "4A8070"), ("185E2A", "1E4F2C", "1F6A30")),   # Dżungla
    (2780.0, "D9A85E", ("C08A55", "D9A85E", "B5BDA3"), ("F2CC7E", "E8CE95", "E0BE78")),   # piasek / stoliwa (wydmy)
    (1e9, "8E9AD0", ("9AA2D8", "8C97CC", "A9B4E2"), ("DCE8F8", "C9D9F2", "E6EFFB")),      # Góry: szczyty i chmury u ich stóp
)

# --- czego nie wolno dotknąć (x0, x1, y0, y1, z0, z1): cudze sceny w Studio (odczyt 3.12.2026) + mapy z tłem
OMIJAJ = (
    ("MiasteczkoBazar z tłem", (394.0, 1706.0, -1.0, 115.0, -1295.0, 50.0)),
    ("dalekie tło krain", (1054.0, 2803.0, -7.0, 170.0, -1546.0, -4.0)),
    ("rezerwacja dalszych krain", (2360.0, 4460.0, -1.0, 200.0, -790.0, -610.0)),
    ("TestWalki2", (-134.0, 142.0, -1.0, 212.0, 132.0, 374.0)),
    ("ArenyWalki", (-3329.0, -2676.0, -13.0, 140.0, 678.0, 3720.0)),
    ("TeleportChmury/Makieta", (-6508.0, -3492.0, -1166.0, 1732.0, 3492.0, 6508.0)),
    ("WyborKlasy", (-93.0, 93.0, 339.0, 489.0, 3904.0, 4096.0)),
    ("WyborKlasyBaza", (-62.0, 62.0, -1.0, 66.0, 4939.0, 5061.0)),
    ("podglądy na południe od miasteczka", (740.0, 1050.0, -13.0, 62.0, -557.0, -341.0)),
)
# płyty ziemi przechodzą POD scenami stojącymi na przezroczystej Baseplate (wierzch −1,0) — ich nie sprawdzamy w pionie,
# tylko pierścień gór i las (wszystko nad ziemią)


def mgla(kolor, f):
    """Kolor zmieszany z barwą horyzontu (f = 0 bez zmian, 1 = sam kolor nieba)."""
    f = max(0.0, min(1.0, f))
    a = [int(kolor[i:i + 2], 16) for i in (0, 2, 4)]
    b = [int(MGLA[i:i + 2], 16) for i in (0, 2, 4)]
    return "%02X%02X%02X" % tuple(int(round(x + (y - x) * f)) for x, y in zip(a, b))


def wierzch(x0):
    """Wierzch płyty zaczynającej się na x0: grunt krain albo (od Gór) morze chmur."""
    return Y_CHMUR if x0 >= X_CHMUR - 1e-6 else Y_WIERZCH


def paleta(x):
    for do_x, cokol, gory, las in PALETY:
        if x < do_x:
            return cokol, gory, las
    return PALETY[-1][1:]


def elipsa(t):
    return SRODEK[0] + OS_A * math.cos(t), SRODEK[1] + OS_B * math.sin(t)


def odcinki():
    """Punkty podziału elipsy na odcinki o cięciwie ok. CIECIWA (równe długości łuku)."""
    n = 4000
    pkt = [elipsa(2 * math.pi * i / n) for i in range(n + 1)]
    dl = [0.0]
    for i in range(n):
        dl.append(dl[-1] + math.dist(pkt[i], pkt[i + 1]))
    k = max(8, int(round(dl[-1] / CIECIWA)))
    wyn, j = [], 0
    for i in range(k + 1):
        cel = dl[-1] * i / k
        while j < n and dl[j + 1] < cel:
            j += 1
        u = 0.0 if dl[j + 1] == dl[j] else (cel - dl[j]) / (dl[j + 1] - dl[j])
        wyn.append((pkt[j][0] + (pkt[j + 1][0] - pkt[j][0]) * u, pkt[j][1] + (pkt[j + 1][1] - pkt[j][1]) * u))
    return wyn, dl[-1]


def plyty():
    """Prostokąty ziemi (x0, x1, z0, z1, kolor): kolumny KOLUMNY × pasy N/S + środkowy rząd poza WYCIECIEM."""
    wx0, wx1, wz0, wz1 = WYCIECIE
    rzedy = []
    for z0, z1 in ((ZIEMIA_Z[0], wz0), (wz1, ZIEMIA_Z[1])):   # pasy północny i południowy, rzędy ≤ 2048 st
        k = int(math.ceil((z1 - z0) / 2048.0))
        rzedy += [(z0 + (z1 - z0) * j / k, z0 + (z1 - z0) * (j + 1) / k) for j in range(k)]
    wyn = []
    for x0, x1, kol in KOLUMNY:
        for z0, z1 in rzedy:
            wyn.append((x0, x1, z0, z1, kol))
        for a, b in ((x0, min(x1, wx0)), (max(x0, wx1), x1)):   # środkowy rząd: tylko poza wycięciem
            if b - a > 0.5:
                wyn.append((a, b, wz0, wz1, kol))
    return wyn


def buduj():
    """Scena + opis gór (do kontroli obwiedni). Zwraca (scena, gory, raport)."""
    rnd = random.Random(ZIARNO)
    s = Scena(KORZEN)
    gory = []            # (cx, cz, yaw_st, pol_dl, pol_gl, y0, h) — ostrosłupy i cokoły (h0 = cokół: pol_gl = połowa głęb.)
    raport = {}
    with s.cechy(kolizja=False, cien=False):
        with s.grupa("Ziemia"):
            for x0, x1, z0, z1, kol in plyty():
                s.blok("Daleka ziemia", ((x0 + x1) / 2.0, wierzch(x0) - GRUBOSC / 2.0, (z0 + z1) / 2.0),
                       (x1 - x0, GRUBOSC, z1 - z0), kol)
            wx0, wx1, wz0, wz1 = (WYCIECIE[0] - SPOD_ZAPAS, WYCIECIE[1], WYCIECIE[2] - SPOD_ZAPAS,
                                  WYCIECIE[3] + SPOD_ZAPAS)
            for j in range(2):
                x0 = wx0 + (wx1 - wx0) * j / 2.0
                x1 = wx0 + (wx1 - wx0) * (j + 1) / 2.0
                s.blok("Spód linii krain", ((x0 + x1) / 2.0, Y_SPOD - GRUBOSC / 2.0, (wz0 + wz1) / 2.0),
                       (x1 - x0, GRUBOSC, wz1 - wz0), SPOD_KOLOR)
        raport["Ziemia"] = len(s.czesci)
        pkt, obwod = odcinki()
        k = len(pkt) - 1
        na_model = 8
        for i in range(k):
            (ax, az), (bx, bz) = pkt[i], pkt[i + 1]
            cx, cz = (ax + bx) / 2.0, (az + bz) / 2.0
            dx, dz = bx - ax, bz - az
            cie = math.hypot(dx, dz)
            yaw = math.degrees(math.atan2(-dz / cie, dx / cie))       # lokalne +X wzdłuż cięciwy
            # do środka elipsy (pas lasu po wewnętrznej stronie)
            nx, nz = SRODEK[0] - cx, SRODEK[1] - cz
            nl = math.hypot(nx, nz)
            nx, nz = nx / nl, nz / nl
            # lokalne +Z = (sin yaw, cos yaw); znak w stronę środka
            lz = (math.sin(math.radians(yaw)), math.cos(math.radians(yaw)))
            do_srodka = 1.0 if lz[0] * nx + lz[1] * nz > 0 else -1.0
            cokol, kolory_gor, kolory_lasu = paleta(cx)
            strona = "Pn" if cz < SRODEK[1] else "Pd"
            with s.grupa("Gory/%s_%02d" % (strona, i // na_model + 1)):
                with s.uklad(pos=(cx, 0.0, cz), obrot=(0.0, yaw, 0.0)):
                    dl = cie + 2 * ZAKLADKA
                    ch = COKOL_H + 0.5 * (i % 2)                      # wierzchy sąsiednich cokołów nie w jednej płaszczyźnie
                    s.blok("Daleki cokół gór", (0.0, ch / 2.0, 0.0), (dl, ch, COKOL_G), mgla(cokol, F_COKOL))
                    gory.append((cx, cz, yaw, dl / 2.0, COKOL_G / 2.0, 0.0, ch, "blok"))
                    h = rnd.uniform(*GORA_H)
                    a = cie * GORA_DL
                    b = COKOL_G / 2.0 * GORA_GL
                    off = rnd.uniform(-0.08, 0.08) * cie
                    s.ostroslup("Daleka góra", (off, ch, 0.0), a, b, h,
                                mgla(rnd.choice(kolory_gor), F_GORA + rnd.uniform(-0.03, 0.03)))
                    gx = cx + off * math.cos(math.radians(yaw))
                    gz = cz - off * math.sin(math.radians(yaw))
                    gory.append((gx, gz, yaw, a, b, ch, h, "ostroslup"))
                    lh = rnd.uniform(*LAS_H)
                    v = do_srodka * (COKOL_G / 2.0 + LAS_ODST + LAS_G / 2.0)
                    s.blok("Daleki las u gór", (0.0, lh / 2.0, v), (dl * rnd.uniform(0.9, 1.0), lh, LAS_G),
                           mgla(rnd.choice(kolory_lasu), F_LAS + rnd.uniform(-0.03, 0.03)))
                    if any(zachodzi(aabb(s.czesci[-1]), box) for _, box in OMIJAJ):
                        s.czesci.pop()                                # las przy cudzej scenie — do kosza
                        raport["las_pominiety"] = raport.get("las_pominiety", 0) + 1
        raport["Gory"] = len(s.czesci) - raport["Ziemia"]
        raport["odcinki"] = k
        raport["obwod"] = round(obwod)
    return s, gory, raport


# ------------------------------------------------------------------------------------------------- kontrola
def aabb(c):
    R = macierz_obrotu(math.degrees(c[5]), math.degrees(c[6]), math.degrees(c[7]))
    pol = [(abs(R[i][0]) * c[8] + abs(R[i][1]) * c[9] + abs(R[i][2]) * c[10]) / 2.0 for i in range(3)]
    return (c[2] - pol[0], c[2] + pol[0], c[3] - pol[1], c[3] + pol[1], c[4] - pol[2], c[4] + pol[2])


def zachodzi(a, b, tol=0.0):
    return (a[0] < b[1] - tol and a[1] > b[0] + tol and a[2] < b[3] - tol and a[3] > b[2] + tol
            and a[4] < b[5] - tol and a[5] > b[4] + tol)


def wysokosc_w(gory, x, z):
    """Najwyższy wierzch brył pierścienia nad punktem (x, z): cokoły (pełne od ziemi) i ostrosłupy na cokołach."""
    h = 0.0
    for gx, gz, yaw, a, b, y0, hh, typ in gory:
        r = math.radians(yaw)
        dx, dz = x - gx, z - gz
        u = dx * math.cos(r) - dz * math.sin(r)           # wzdłuż lokalnego +X
        w = dx * math.sin(r) + dz * math.cos(r)           # wzdłuż lokalnego +Z
        if abs(u) > a or abs(w) > b:
            continue
        if typ == "blok":
            h = max(h, y0 + hh)
        else:
            h = max(h, y0 + hh * (1.0 - max(abs(u) / a, abs(w) / b)))
    return h


def kontrola(s, gory, raport):
    bledy = []
    d = s.json()
    n = len(d["czesci"])
    if n > LIMIT:
        bledy.append("budżet: %d części > %d" % (n, LIMIT))
    for c in d["czesci"]:
        if len(c) < 16 or c[15] != 3:
            bledy.append("część z kolizją albo cieniem: %s" % c[14])
            break
        if max(c[8], c[9], c[10]) > 2048:
            bledy.append("część większa niż 2048 st: %s" % c[14])
    plyty_ = [c for c in d["czesci"] if c[14] == "Daleka ziemia"]
    wx0, wx1, wz0, wz1 = WYCIECIE
    for c in plyty_:
        b = aabb(c)
        if abs(b[3] - wierzch(b[0])) > 1e-3:
            bledy.append("płyta ziemi z wierzchem %.2f (ma być %.2f)" % (b[3], wierzch(b[0])))
        if b[0] < wx1 - 0.01 and b[1] > wx0 + 0.01 and b[4] < wz1 - 0.01 and b[5] > wz0 + 0.01:
            bledy.append("płyta ziemi wchodzi w miasteczko albo linię krain: X %.0f…%.0f Z %.0f…%.0f" % (b[0], b[1], b[4], b[5]))
    # płyty pokrywają cały prostokąt ziemi poza wycięciem (bez szpar): suma pól
    pole = sum((c[8]) * (c[10]) for c in plyty_)
    cel = (ZIEMIA_X[1] - ZIEMIA_X[0]) * (ZIEMIA_Z[1] - ZIEMIA_Z[0]) - (wx1 - wx0) * (wz1 - wz0)
    if abs(pole - cel) > 1.0:
        bledy.append("płyty ziemi nie pokrywają prostokąta (pole %.0f, ma być %.0f)" % (pole, cel))
    for c in d["czesci"]:
        if c[14] in ("Daleka ziemia", "Spód linii krain"):
            continue
        b = aabb(c)
        for nazwa, box in OMIJAJ:
            if zachodzi(b, box):
                bledy.append("„%s” zachodzi na %s (X %.0f…%.0f Z %.0f…%.0f)" % (c[14], nazwa, b[0], b[1], b[4], b[5]))
        if b[0] < ZIEMIA_X[0] or b[1] > ZIEMIA_X[1] or b[4] < ZIEMIA_Z[0] or b[5] > ZIEMIA_Z[1]:
            bledy.append("„%s” poza płytami ziemi (stałby w powietrzu)" % c[14])
        if b[2] < -0.31:
            bledy.append("„%s” sięga pod ziemię (y %.2f)" % (c[14], b[2]))
    # obwiednia grzbietu wzdłuż elipsy: co 0,25° — nigdzie niżej niż H_MIN
    najnizej, gdzie = 1e9, None
    for i in range(1440):
        t = 2 * math.pi * i / 1440
        x, z = elipsa(t)
        h = wysokosc_w(gory, x, z)
        if h < najnizej:
            najnizej, gdzie = h, (x, z)
    raport["grzbiet_min"] = round(najnizej, 1)
    if najnizej < H_MIN:
        bledy.append("grzbiet za nisko: %.1f st w (%.0f, %.0f) < %.0f" % (najnizej, gdzie[0], gdzie[1], H_MIN))
    return bledy


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Otoczenie mapy: ziemia do horyzontu i pierścień gór")
    ap.add_argument("--sprawdz", action="store_true", help="kontrola bez zapisu (kod 1 = błąd albo plik nieaktualny)")
    a = ap.parse_args()
    s, gory, raport = buduj()
    bledy = kontrola(s, gory, raport)
    tekst = json.dumps(s.json(), ensure_ascii=False, separators=(",", ":")) + "\n"
    if a.sprawdz:
        try:
            with open(WYJ, encoding="utf-8") as f:
                if f.read() != tekst:
                    bledy.append("otoczenie/czesci.json nieaktualny — uruchom: python -B swiat/miasteczko_bazar/otoczenie.py")
        except FileNotFoundError:
            bledy.append("brak otoczenie/czesci.json")
    else:
        os.makedirs(os.path.dirname(WYJ), exist_ok=True)
        with open(WYJ, "w", encoding="utf-8", newline="\n") as f:
            f.write(tekst)
    st = s.statystyki()
    print("Otoczenie mapy: %d części (ziemia %d, góry z lasem %d; %d odcinków pierścienia, obwód %d st), "
          "grzbiet najniżej %.1f st (min %.0f), pas lasu pominięty przy cudzych scenach: %d"
          % (st["czesci"], raport["Ziemia"], raport["Gory"], raport["odcinki"], raport["obwod"], raport["grzbiet_min"], H_MIN,
             raport.get("las_pominiety", 0)))
    print("Zakres: X %.0f…%.0f, Y %.1f…%.1f, Z %.0f…%.0f" % (st["zakres"]["min"][0], st["zakres"]["max"][0],
                                                          st["zakres"]["min"][1], st["zakres"]["max"][1],
                                                          st["zakres"]["min"][2], st["zakres"]["max"][2]))
    for b in bledy:
        print("BŁĄD:", b)
    return 1 if bledy else 0


if __name__ == "__main__":
    sys.exit(main())
