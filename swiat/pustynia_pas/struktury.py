# -*- coding: utf-8 -*-
"""Struktury Pustyni według skilla `budowanie-map` (.claude/skills/budowanie-map/references/przepisy.md): klocki
pomocnicze (fazka, wspornik, lukier), Pastelowa Piramida schodkowa, Skalny Łuk z segmentów, pięć wariantów sylwetki
skał kulis (A mesa-stół, B butte-schodki, C hoodoo-grzyb, D mesa rozłupana, E skała z nawisem), znaki zagród i kępy.

Każda funkcja buduje w BIEŻĄCYM układzie wywołującego; pos = środek obrysu na ziemi. `ku` = +1, gdy pole gry leży po
stronie +Z (lewe kulisy, v < 0), −1 gdy po stronie −Z (prawe kulisy). `t` = perspektywa powietrzna (0 przód … 0,5 tło):
kolor zmieszany z ciepłą mgłą nieba — jaśniejszy i mniej nasycony ku tyłowi. `lekka=True` = wersja dla głębi i tła
(same sylwetki, bez lukru i rumoszu). Liczba części przy funkcji.
"""
import math
import os
import sys

_TU = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(os.path.dirname(_TU))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)

from swiat.pustynia_pas.kontekst import WLASNE_KOLORY, ton  # noqa: E402

MGLA = "FBEBD8"                      # ciepła mgła nieba (między pu_niebo_2 a pu_smietana)


def mgla(s, kolor, t):
    """Perspektywa powietrzna: kolor zmieszany z mgłą nieba w części t (0…1). Zapisany jako „własny” (jak `ton`)."""
    if t <= 1e-6:
        return kolor
    h = s.paleta.get(kolor, kolor)
    w = "%02X%02X%02X" % tuple(int(round(int(h[i:i + 2], 16) * (1.0 - t) + int(MGLA[i:i + 2], 16) * t)) for i in (0, 2, 4))
    WLASNE_KOLORY.add(w)
    return w


def _odc(s, rnd, kolor, t):
    return mgla(s, ton(s, kolor, rnd.choice((0.96, 1.0, 1.0, 1.0))), t)


# =========================================================================== klocki pomocnicze
def fazka_obwodu(s, w, d, y, h, t, kolor):
    """Skośny stopień na obwodzie prostokąta w×d (środek 0,0): pas szer. t przy krawędzi, skos opada NA ZEWNĄTRZ od
    y+h do y. 4 kliny + 4 kliny narożne (dach kopertowy). 8 części."""
    for ry, dl, odl in ((0, w, d / 2.0), (90, d, w / 2.0), (180, w, d / 2.0), (270, d, w / 2.0)):
        with s.uklad(obrot=(0, ry, 0)):
            s.klin("Fazka", (0, y + h / 2.0, odl - t / 2.0), (dl - 2 * t, h, t), kolor, rot=(0, 180, 0))
            s.naroznik("Fazka róg", (dl / 2.0 - t / 2.0, y + h / 2.0, odl - t / 2.0), (t, h, t), kolor, rot=(0, 90, 0))


def wspornik(s, x, y_pod, z_sciany, dl, h, wysieg, kolor):
    """Skos POD nawisem: płaska góra, pionowa ściana przy murze, skos w dół i na zewnątrz (+Z). 1 część."""
    s.klin("Wspornik", (x, y_pod - h / 2.0, z_sciany + wysieg / 2.0), (dl, h, wysieg), kolor, rot=(180, 0, 0))


def lukier(s, rnd, krawedz, y_spod, d=(0.7, 1.4), kolor="pu_smietana", sople=0.35):
    """Kapiący lukier pod krawędzią gzymsu / polewy: kula wpół zatopiona w spodzie w każdym punkcie `krawedz` [(x, z)],
    co któraś z soplem (walec + kula). 1–3 części na kroplę."""
    for x, z in krawedz:
        dd = rnd.uniform(*d)
        s.kula("Lukier kropla", (x, y_spod, z), dd, kolor)
        if rnd.random() < sople:
            dl = rnd.uniform(0.8, 1.8) * dd
            s.walec("Lukier sopel", (x, y_spod - dl / 2.0, z), dd * 0.32, dl, kolor, os="y")
            s.kula("Lukier sopel", (x, y_spod - dl, z), dd * 0.7, kolor)


# =========================================================================== 1. Pastelowa Piramida
PIRAMIDA_KOLORY = ("pu_koral", "pu_ochra_jasna", "pu_lila", "pu_sol_roz", "pu_turkus", "pu_ochra_jasna")   # sąsiednie ΔL* ≥ 5


def piramida_candy(s, rnd, bok=40.0, wys=31.0, kolory=PIRAMIDA_KOLORY, podest=0.5):
    """Piramida schodkowa Candy (front ze schodami = +Z), wysoka sylwetka-landmark: tyle stopni, ile kolorów (6),
    o malejącej wysokości (1,2…0,78), podest = `podest` × wysokość stopnia (0,5 → zarys ok. 63°, smukła jak świątynie
    Majów; 0,7 → klasyczne 55°), kremowe gzymsy z pralinkami na rogach, fazki na dwóch dolnych podestach, schody
    frontowe z klina z poprzeczkami stopni i balustradami, portal z dwóch słupków-cukierków u stóp schodów, na
    szczycie dwustopniowa świątynka (cokół, walec z wnęką, złoty daszek, JEDYNY Neon — różowa „wisienka”), lukier na
    froncie i dwa sznury proporczyków. Bez kolizji. Ok. 135 części. Zwraca (wysokość całości, bok szczytu, zasięg
    schodów w +Z)."""
    from swiat.pustynia_pas import miejsca
    wsp = (1.2, 1.1, 1.0, 0.92, 0.85, 0.78, 0.72)[:len(kolory)]
    n = len(wsp)
    hb = wys / sum(wsp)
    hs = [hb * k for k in wsp]
    ws, w = [], bok
    for h in hs:
        ws.append(w)
        w -= 2 * podest * h
    top = ws[-1]
    tops, y = [], 0.0
    with s.cechy(kolizja=False):
        for i, (w, h) in enumerate(zip(ws, hs)):
            s.blok("Piramida stopień", (0, y + h / 2.0 - (0.4 if i == 0 else 0.0), 0), (w, h + (0.8 if i == 0 else 0.06), w), kolory[i])
            y += h
            tops.append(y)
            with s.cechy(cien=False):
                s.blok("Piramida gzyms", (0, y - 0.25, 0), (w + 1.0, 0.6, w + 1.0), "pu_smietana")
        with s.cechy(cien=False):
            # fazki: miękki cokół następnego stopnia na dwóch dolnych podestach
            for i in (0, 1):
                tf = min(1.5, podest * hs[i] * 0.45)
                fazka_obwodu(s, ws[i + 1] + 2 * tf, ws[i + 1] + 2 * tf, tops[i] + 0.05, 1.3, tf, ton(s, kolory[i + 1], 0.95))
            # pralinki na rogach gzymsów: dwa dolne stopnie 4 rogi, wyższe tylko front
            for i, w in enumerate(ws):
                d = 1.9 - 0.16 * i
                for qx, qz in ((-1, 1), (1, 1)) + (((-1, -1), (1, -1)) if i < 2 else ()):
                    s.kula("Pralinka", (qx * (w / 2.0 + 0.1), tops[i] + 0.05 + d * 0.3, qz * (w / 2.0 + 0.1)), d,
                           ("pu_rozowy", "pu_turkus_jasny", "pu_zolty")[i % 3])
            # schody frontowe: klin od szczytu do ziemi, poprzeczki stopni, balustrady z pralinkami
            sw = bok * 0.2
            zt = top / 2.0 + 0.45
            m = min((wys - tops[i]) / (ws[i] / 2.0 - top / 2.0) for i in range(n - 1))
            hk = wys + 0.35
            dk = hk / m
            zf = zt + dk
            s.klin("Piramida schody", (0, hk / 2.0, zt + dk / 2.0), (sw, hk, dk), "pu_smietana", rot=(0, 180, 0))
            ns = 12
            for j in range(1, ns + 1):
                yj = hk * j / (ns + 1.0)
                s.blok("Piramida schodek", (0, yj + 0.05, zf - yj / m + 0.3), (sw - 0.4, 0.5, 1.15),
                       "pu_ochra_jasna" if j % 2 else "pu_koral_jasny")
            for q in (-1, 1):
                xb = q * (sw / 2.0 + 0.3)
                s.belka("Piramida balustrada", (xb, 0.7, zf + 0.3), (xb, hk + 0.6, zt), 0.8, "pu_ochra", "SmoothPlastic", szer=0.8)
                s.kula("Pralinka", (xb, 1.3, zf + 0.5), 1.7, "pu_rozowy")
                s.kula("Pralinka", (xb, hk + 1.0, zt), 1.3, "pu_rozowy")
            # portal u stóp schodów: dwa słupki-cukierki, nadproże z gzymsem, złote słońce
            zp = zf - 1.4
            for q in (-1, 1):
                xp = q * (sw / 2.0 + 1.7)
                s.walec("Portal słupek", (xp, 3.6, zp), 0.8, 7.6, "pu_kafel_krem", os="y")
                for yy in (2.0, 4.9):
                    s.walec("Portal pasek", (xp, yy, zp), 0.88, 0.8, "pu_rozowy", os="y")
                s.kula("Pralinka", (xp, 9.3, zp), 1.9, "pu_turkus_jasny")
            s.blok("Portal nadproże", (0, 7.7, zp), (sw + 5.2, 1.1, 1.5), "pu_koral")
            s.blok("Portal gzyms", (0, 8.45, zp), (sw + 6.0, 0.4, 2.1), "pu_smietana")
            s.walec("Portal słońce", (0, 9.6, zp), 1.15, 0.4, "pu_zloto", os="z")
            # świątynka na szczycie — „wisienka” widoczna z daleka: cokół, walec z wnęką, gzyms, złoty daszek, Neon
            ck = top * 0.74
            s.blok("Świątynka cokół", (0, wys + 0.95, 0), (ck, 1.9, ck), "pu_kafel_krem")
            s.blok("Świątynka gzyms", (0, wys + 2.05, 0), (ck + 0.8, 0.4, ck + 0.8), "pu_smietana")
            for qx, qz in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
                s.kula("Pralinka", (qx * ck / 2.0, wys + 2.6, qz * ck / 2.0), 1.3, "pu_rozowy" if qz > 0 else "pu_turkus_jasny")
            rt = top * 0.25
            y0 = wys + 2.2
            s.walec("Świątynka", (0, y0 + 2.5, 0), rt, 5.0, "pu_sol_roz", os="y", rot=(0, 25, 0))
            s.walec("Świątynka pas", (0, y0 + 3.9, 0), rt + 0.12, 0.7, "pu_turkus_jasny", os="y", rot=(0, 25, 0))
            s.blok("Świątynka wnęka", (0, y0 + 1.7, rt - 0.1), (1.7, 3.2, 0.4), "pu_jama")
            s.walec("Świątynka gzyms", (0, y0 + 5.25, 0), rt + 0.7, 0.5, "pu_smietana", os="y", rot=(0, 25, 0))
            s.ostroslup("Świątynka daszek", (0, y0 + 5.5, 0), rt * 1.05, rt * 1.05, 4.2, "pu_zloto")
            s.kula("Świątynka wisienka", (0, y0 + 10.3, 0), 2.0, "pu_rozowy", "Neon")
            # lukier pod gzymsami od frontu (poza pasem schodów)
            for i, ile in ((0, 4), (1, 3), (2, 3), (3, 2), (4, 2)):
                if i >= n - 1:
                    break
                w = ws[i]
                kr = []
                for j in range(ile):
                    q = -1 if j % 2 == 0 else 1
                    kr.append((q * rnd.uniform(sw / 2.0 + 1.6, w / 2.0 - 0.8), w / 2.0 + 0.5))
                lukier(s, rnd, kr, tops[i] - 0.55, d=(0.9, 1.5), sople=0.4)
            # dwa sznury proporczyków ze szczytu na rogi trzeciego stopnia
            for q in (-1, 1):
                miejsca.proporczyki(s, rnd, (q * 0.6, y0 + 5.0, rt), (q * (ws[2] / 2.0), tops[2] + 0.9, ws[2] / 2.0), 8, 1.4)
    return y0 + 11.3, top, zf + 0.6


# =========================================================================== 2. Skalny Łuk
def luk_skalny(s, rnd, uc, a=20.5, y_stopa=5.0, b=14.5, n=9, g0=3.6, g1=2.4, szer0=7.6, szer1=6.2,
               kolory=("pu_koral", "pu_ochra", "pu_koral_jasny"), front=-1.0, krople=6):
    """Półelipsa nad osią pasa (układ pasa: x = u, z = v): spód łuku v = −a·cos φ, y = y_stopa + b·sin φ. Grubość
    i szerokość maleją od stóp (g0, szer0) do zwornika (g1, szer1); segmenty wydłużone na stykach o g/2 · tg(Δφ/2)
    (bez szczelin); kolory symetrycznie od zwornika; na grzbiecie kremowa polewa (szersza o 0,4), od frontu (strona
    −u, skąd nadchodzi gracz) krople lukru. Bez kolizji. n + n + krople·(1–3) części. Zwraca y wierzchu zwornika."""
    pts = []
    for i in range(n + 1):
        f = math.pi * i / n
        g = g0 + (g1 - g0) * math.sin(f)
        pts.append((-a * math.cos(f), y_stopa + b * math.sin(f) + g / 2.0, g))
    kr = []
    with s.cechy(kolizja=False):
        for i, ((v1, y1, ga), (v2, y2, gb)) in enumerate(zip(pts, pts[1:])):
            g = (ga + gb) / 2.0
            dv, dy = v2 - v1, y2 - y1
            L = math.hypot(dv, dy)
            e = g * math.tan(math.pi / n / 2.0) / 2.0 + 0.1
            p1 = (uc, y1 - dy / L * e, v1 - dv / L * e)
            p2 = (uc, y2 + dy / L * e, v2 + dv / L * e)
            sz = szer0 + (szer1 - szer0) * math.sin(math.pi * (i + 0.5) / n)
            s.belka("Łuk segment", p1, p2, g, kolory[min(i, n - 1 - i) % len(kolory)], "SmoothPlastic", szer=sz)
            nv, ny = -dy / L, dv / L                             # normalna na zewnątrz (w górę)
            o = g / 2.0 + 0.12
            with s.cechy(cien=False):
                s.belka("Łuk polewa", (uc, p1[1] + ny * o, p1[2] + nv * o), (uc, p2[1] + ny * o, p2[2] + nv * o), 0.45, "pu_smietana",
                        "SmoothPlastic", szer=sz + 0.4)
            vm, ym = (v1 + v2) / 2.0, (y1 + y2) / 2.0
            kr.append((uc + front * (sz / 2.0 + 0.15), ym + ny * (g / 2.0 - 0.15), vm + nv * (g / 2.0 - 0.15)))
        with s.cechy(cien=False):
            wyb = [kr[i] for i in range(1, n - 1)]
            rnd.shuffle(wyb)
            for x, y, z in wyb[:krople]:
                dd = rnd.uniform(0.9, 1.4)
                s.kula("Lukier kropla", (x, y, z), dd, "pu_smietana")
                if rnd.random() < 0.45:
                    dl = rnd.uniform(0.9, 1.7) * dd
                    s.walec("Lukier sopel", (x, y - dl / 2.0, z), dd * 0.32, dl, "pu_smietana", os="y")
                    s.kula("Lukier sopel", (x, y - dl, z), dd * 0.7, "pu_smietana")
    return y_stopa + b + g1 + 0.35


def filar_luku(s, rnd, uc, vc, zn, warstwy, front=-1.0):
    """Filar łuku z warstw tortu (bloki), NIE w osi: każda warstwa przesunięta ku łukowi i obrócona, dwie górne dłuższe
    od dolnej (nawis od frontu) ze wspornikiem; kremowa czapa; u stóp rumosz (kula + dwa kanciaste odłamki).
    warstwy = [(szer_v, wys, kolor)]. Kolizja trzech dolnych warstw. len(warstwy) + 2 + 3 części. Zwraca wysokość."""
    y = 0.0
    n = len(warstwy)
    prz = 0.0
    for i, (w, h, kol) in enumerate(warstwy):
        gora = i >= n - 2
        dl = 9.0 - 0.35 * i + (1.5 if gora else 0.0)
        if i:
            prz += rnd.uniform(0.2, 0.4)
        v = vc - zn * prz
        with s.cechy(kolizja=i < 3):
            s.blok("Filar warstwa", (uc + (front * 0.45 if gora else 0.0), y + h / 2.0 - (0.4 if i == 0 else 0.0), v),
                   (dl, h + (0.8 if i == 0 else 0.06), w), kol, rot=(0, rnd.uniform(-5, 5), 0))
        if i == n - 2:
            with s.uklad(pos=(uc, 0.0, v), obrot=(0, -90.0 if front < 0 else 90.0, 0)), s.cechy(kolizja=False, cien=False):
                wspornik(s, 0.0, y, 4.3, w * 0.86, 1.3, 1.2, ton(s, warstwy[i - 1][2], 0.95))
        y += h
    with s.cechy(kolizja=False, cien=False):
        s.blok("Skała czapa", (uc + front * 0.45, y + 0.2, vc - zn * prz), (10.3 - 0.35 * n, 0.5, warstwy[-1][0] * 0.96), "pu_smietana",
               rot=(0, rnd.uniform(-5, 5), 0))
    with s.cechy(kolizja=False):
        s.kula("Rumosz", (uc + front * 5.6, 0.5, vc + zn * 2.2), 2.2, warstwy[0][2])
        s.blok("Rumosz", (uc + front * 6.4, 0.5, vc - zn * 0.6), (1.8, 1.4, 1.5), warstwy[1][2], rot=(12, rnd.uniform(0, 90), 8))
        s.blok("Rumosz", (uc - front * 5.7, 0.6, vc + zn * 1.0), (2.0, 1.6, 1.7), warstwy[2][2], rot=(-9, rnd.uniform(0, 90), 14))
    return y + 0.45


# =========================================================================== 3. skały kulis — 5 wariantów sylwetki
def mesa_stol(s, rnd, pos, dl, wys, kol, t=0.0, lekka=False, ku=1.0, krople=True):
    """A. Mesa-stół: szersza niż wysoka (dl ≥ 1,5 × wys). 2–3 nachodzące na siebie walce różnych promieni obok siebie
    (obrys „fasolka”), każdy z dwóch warstw (ściana + węższa górna) i kremowej polewy; mniejsze płaty niższe (uskok);
    od frontu 3 krople lukru. Długa oś wzdłuż pasa (±22°). 12 części (lekka 6, bez kropli 9)."""
    x, y, z = pos
    n = 2 if lekka else 3
    R = dl / (3.5 if n == 3 else 2.9)
    r2 = R * rnd.uniform(0.74, 0.84)
    plat = [(0.0, 0.0, R, 1.0), ((R + r2) * 0.62, rnd.uniform(-0.25, 0.25) * R, r2, rnd.uniform(0.8, 0.9))]
    if n == 3:
        r3 = R * rnd.uniform(0.55, 0.68)
        plat.append((-(R + r3) * 0.62, rnd.uniform(-0.3, 0.3) * R, r3, rnd.uniform(0.62, 0.74)))
    x0 = -(max(p[0] + p[2] for p in plat) + min(p[0] - p[2] for p in plat)) / 2.0
    q = rnd.choice((-1, 1))
    smiet = mgla(s, "pu_smietana", t * 0.6)
    with s.uklad(pos=(x, y, z), obrot=(0, rnd.uniform(-22, 22), 0)), s.cechy(kolizja=False, cien=not lekka):
        for i, (px, pz, r, fh) in enumerate(plat):
            px = (px + x0) * q
            h = wys * fh
            h1 = h * rnd.uniform(0.52, 0.6)
            s.walec("Mesa warstwa", (px, h1 / 2.0 - 0.4, pz), r, h1 + 0.8, _odc(s, rnd, kol[i % 2], t), os="y", rot=(0, rnd.uniform(8, 80), 0))
            dx, dz = rnd.uniform(-0.05, 0.05) * r, rnd.uniform(-0.05, 0.05) * r
            rt = r * rnd.uniform(0.84, 0.9)
            s.walec("Mesa warstwa", (px + dx, (h1 + h) / 2.0, pz + dz), rt, h - h1 + 0.1, _odc(s, rnd, kol[(i + 1) % 2], t), os="y",
                    rot=(0, rnd.uniform(8, 80), 0))
            with s.cechy(cien=False):
                s.walec("Mesa polewa", (px + dx, h + 0.25, pz + dz), rt * 1.06, 0.6, smiet, os="y", rot=(0, rnd.uniform(8, 80), 0))
                if krople and not lekka and i == 0:
                    for a in (-42, 6, 48):
                        aa = math.radians(a + rnd.uniform(-8, 8))
                        d = min(1.9, max(0.9, 0.2 * r))
                        s.kula("Mesa kropla", (px + dx + rt * 1.04 * math.sin(aa), h - 0.1 * d, pz + dz + ku * rt * 1.04 * math.cos(aa)), d, smiet)
    return wys, dl / 2.0


def butte_schodki(s, rnd, pos, r, wys, kol, t=0.0, lekka=False, ku=1.0, akcent="pu_smietana", ozdoba=True, kolizja=False):
    """B. Butte-schodki („ściana–półka–ściana”): stroma warstwa → kremowa półka szersza o 15 % → węższa warstwa →
    półka → czubek z polewą; co trzecia ma kanciastą podstawę (blok); u stóp od strony pola gry rumosz z trzech
    kanciastych odłamków; na szczycie kaktus-kulka albo wisienka. 9–10 części (lekka 4)."""
    x, y, z = pos
    polka = mgla(s, akcent, t * 0.6)
    war = ((1.0, 0.55), (0.66, 0.45)) if lekka else ((1.0, 0.5), (0.72, 0.3), (0.5, 0.2))
    yy, px, pz = 0.0, x, z
    with s.cechy(kolizja=False, cien=not lekka):
        for i, (fr, fh) in enumerate(war):
            h = wys * fh
            rr = r * fr
            k = _odc(s, rnd, kol[i % 2], t)
            with s.cechy(kolizja=kolizja and i == 0):
                if i == 0 and not lekka and rnd.random() < 0.34:
                    s.blok("Butte warstwa", (px, yy + h / 2.0 - 0.4, pz), (rr * 1.8, h + 0.8, rr * 1.7), k, rot=(0, rnd.uniform(10, 80), 0))
                else:
                    s.walec("Butte warstwa", (px, yy + h / 2.0 - (0.4 if i == 0 else 0.0), pz), rr, h + (0.8 if i == 0 else 0.1), k, os="y",
                            rot=(0, rnd.uniform(8, 80), 0))
            yy += h
            ostatnia = i == len(war) - 1
            if not lekka or ostatnia:
                with s.cechy(cien=False):
                    s.walec("Butte półka", (px, yy + 0.22, pz), rr * (1.12 if ostatnia else 1.15), 0.6, polka if not ostatnia else mgla(s, "pu_smietana", t * 0.6),
                            os="y", rot=(0, rnd.uniform(8, 80), 0))
            px += rnd.uniform(-0.07, 0.07) * r
            pz += rnd.uniform(-0.07, 0.07) * r
        if not lekka:
            for a in (-55, 0, 50):
                aa = math.radians(a + rnd.uniform(-14, 14))
                d = rnd.uniform(0.16, 0.26) * r + 0.6
                s.blok("Rumosz", (x + r * 1.16 * math.sin(aa), d * 0.3, z + ku * r * 1.16 * math.cos(aa)), (d * 1.2, d, d), _odc(s, rnd, kol[rnd.randint(0, 1)], t),
                       rot=(rnd.uniform(-14, 14), rnd.uniform(0, 90), rnd.uniform(-14, 14)))
            if ozdoba:
                with s.cechy(cien=False):
                    if rnd.random() < 0.5:
                        s.kula("Kaktus kula", (px, yy + 0.5 + 0.2 * r, pz), 0.5 * r, "pu_mieta")
                    else:
                        s.kula("Mesa wisienka", (px, yy + 0.5 + 0.14 * r, pz), 0.36 * r, "pu_rozowy")
    return yy + 0.6, r


def hoodoo(s, rnd, pos, r, wys, kol, t=0.0, czubek=True, kolizja=False, lekka=False):
    """C. Hoodoo-grzyb: smukły trzon z trzech przysadzistych walców zwężających się ku górze (lekko rozchwianych)
    i płaska czapa szersza od trzonu (×1,6), przesunięta 10 % w bok; na najwyższym wisienka. 4–5 części."""
    x, y, z = pos
    fr = (1.0, 0.86, 0.74)
    fh = (0.38, 0.3, 0.22)
    yy, px, pz = 0.0, x, z
    with s.cechy(kolizja=False, cien=not lekka):
        for i in range(3):
            h = wys * fh[i]
            with s.cechy(kolizja=kolizja and i == 0):
                s.walec("Hoodoo trzon", (px, yy + h / 2.0 - (0.4 if i == 0 else 0.0), pz), r * fr[i], h + (0.8 if i == 0 else 0.1),
                        _odc(s, rnd, kol[i % 2], t), os="y", rot=(0, rnd.uniform(8, 80), 0))
            yy += h
            px += rnd.uniform(-0.14, 0.14) * r
            pz += rnd.uniform(-0.14, 0.14) * r
        a = math.radians(rnd.uniform(0, 360))
        rc = r * fr[2] * rnd.uniform(1.5, 1.75)
        hc = wys * 0.1
        cx, cz = px + 0.2 * r * math.cos(a), pz + 0.2 * r * math.sin(a)
        s.walec("Hoodoo czapa", (cx, yy + hc / 2.0, cz), rc, hc + 0.1, mgla(s, ton(s, kol[1], 0.95), t), os="y", rot=(4, rnd.uniform(8, 80), 0))
        if czubek and not lekka:
            with s.cechy(cien=False):
                s.kula("Mesa wisienka", (cx, yy + hc + 0.3 * r, cz), 0.8 * r, rnd.choice(("pu_rozowy", "pu_mieta")))
    return wys, rc


def hoodoo_grupa(s, rnd, pos, r, wys, kol, t=0.0, n=3, ku=1.0, lekka=False):
    """Grupa 3 albo 5 hoodoo różnej wysokości (1 : 0,62 : 0,38 …) w trójkąt: najwyższy z tyłu, średni i mały bliżej
    pola gry. 13–23 części."""
    x, y, z = pos
    q = rnd.choice((-1, 1))
    uklad = [(0.0, -1.1, 1.0), (-2.5, 0.9, 0.62), (2.1, 1.7, 0.38), (3.9, -0.7, 0.74), (-4.4, -0.4, 0.48)][:n]
    for i, (dx, dz, f) in enumerate(uklad):
        hoodoo(s, rnd, (x + q * dx * r, y, z + ku * dz * r), r * (0.55 + 0.45 * f), wys * f * rnd.uniform(0.94, 1.06), kol, t, czubek=(i == 0), lekka=lekka)
    return wys, r * (2.8 if n == 3 else 4.8)


def mesa_rozlupana(s, rnd, pos, R, wys, kol, t=0.0, lekka=False, ku=1.0):
    """D. Mesa rozłupana: dwie kanciaste połowy (bloki obrócone w kontrze ±8°) ze szczeliną 1,6–2,8 st, jedna niższa
    o 20–30 %; ściany szczeliny pionowe (warstwy cofają się tylko na zewnątrz); kremowe czapy; w szczelinie kaktus.
    Szczelina biegnie w poprzek pasa — widać przez nią z pola gry. 10 części (lekka 6)."""
    x, y, z = pos
    w, d = R * 0.95, R * 1.7
    g = rnd.uniform(1.6, 2.8)
    nizsza = rnd.choice((-1, 1))
    smiet = mgla(s, "pu_smietana", t * 0.6)
    war = ((1.0, 0.6, 1.0), (0.84, 0.4, 0.9)) if lekka else ((1.0, 0.48, 1.0), (0.9, 0.32, 0.92), (0.78, 0.2, 0.84))
    with s.uklad(pos=(x, y, z), obrot=(0, rnd.uniform(-14, 14), 0)), s.cechy(kolizja=False, cien=not lekka):
        for q in (-1, 1):
            H = wys * (rnd.uniform(0.7, 0.8) if q == nizsza else 1.0)
            with s.uklad(obrot=(0, q * 8.0, 0)):
                yy = 0.0
                for i, (fw, fh, fd) in enumerate(war):
                    h = H * fh
                    s.blok("Mesa połowa", (q * (g / 2.0 + w * fw / 2.0), yy + h / 2.0 - (0.4 if i == 0 else 0.0), rnd.uniform(-0.04, 0.04) * d),
                           (w * fw, h + (0.8 if i == 0 else 0.08), d * fd), _odc(s, rnd, kol[(i + (q > 0)) % 2], t), rot=(0, rnd.uniform(-4, 4), 0))
                    yy += h
                with s.cechy(cien=False):
                    s.blok("Skała czapa", (q * (g / 2.0 + w * war[-1][0] / 2.0), yy + 0.2, 0.0), (w * war[-1][0] * 1.06, 0.5, d * war[-1][2] * 1.04), smiet)
        if not lekka:
            hk = wys * 0.22
            s.walec("Kaktus", (0.0, hk / 2.0, ku * d * 0.2), 0.42 * g, hk, "pu_mieta", os="y")
            s.kula("Kaktus kula", (0.0, hk, ku * d * 0.2), 0.95 * g, "pu_mieta_jasna")
    return wys, R * 1.2


def skala_nawis(s, rnd, pos, W, wys, kol, t=0.0, lekka=False, ku=1.0, kolizja=False, krople=True):
    """E. Skała z nawisem: trzy kanciaste warstwy (bloki), górna szersza i wysunięta 22 % szerokości w stronę pola gry,
    pod nią wspornik (klin), kremowa czapa i dwie krople lukru na krawędzi nawisu. 7 części (lekka / bez kropli 5)."""
    x, y, z = pos
    D_ = W * 0.85
    h1, h2, h3 = wys * 0.42, wys * 0.28, wys * 0.3
    smiet = mgla(s, "pu_smietana", t * 0.6)
    with s.uklad(pos=(x, y, z), obrot=(0, (0.0 if ku > 0 else 180.0) + rnd.uniform(-18, 18), 0)), s.cechy(kolizja=False, cien=not lekka):
        with s.cechy(kolizja=kolizja):
            s.blok("Skała warstwa", (0, h1 / 2.0 - 0.4, 0), (W, h1 + 0.8, D_), _odc(s, rnd, kol[0], t))
        z2 = 0.06 * W
        s.blok("Skała warstwa", (0.03 * W, h1 + h2 / 2.0, z2), (0.82 * W, h2 + 0.08, 0.8 * D_), _odc(s, rnd, kol[1], t), rot=(0, 7, 0))
        z3 = 0.22 * W
        s.blok("Skała warstwa", (-0.02 * W, h1 + h2 + h3 / 2.0, z3), (1.02 * W, h3, 0.86 * D_), _odc(s, rnd, kol[0], t), rot=(0, -5, 0))
        with s.cechy(cien=False):
            zs = z2 + 0.4 * D_ - 0.15
            wys_ = z3 + 0.43 * D_ - zs
            wspornik(s, 0.0, h1 + h2 + 0.02, zs, 0.78 * W, min(h2 * 0.8, 2.6), wys_, mgla(s, ton(s, kol[1], 0.94), t))
            s.blok("Skała czapa", (-0.02 * W, wys + 0.2, z3), (1.08 * W, 0.5, 0.9 * D_), smiet, rot=(0, -5, 0))
            if krople and not lekka:
                for q in (-1, 1):
                    d = rnd.uniform(0.9, 1.4)
                    s.kula("Mesa kropla", (q * rnd.uniform(0.18, 0.36) * W, wys - 0.05, z3 + 0.45 * D_ + 0.05), d, smiet)
    return wys, W * 0.75


# =========================================================================== 4. zagroda: pralinki, kępy, płotek, znak
def pralinka(s, rnd, pos, i, kolory, k=1.0):
    """Pralinka brzegu zagrody: na przemian kula (d 1,0–1,5 × k, wpół w podłożu) i płaski makaronik (walec). 1 część."""
    x, y, z = pos
    kol = kolory[i % len(kolory)]
    if i % 2 == 0:
        d = rnd.uniform(1.0, 1.5) * k
        s.kula("Pralinka", (x, y + d * 0.3, z), d, kol)
    else:
        r = rnd.uniform(0.55, 0.78) * k
        h = rnd.uniform(0.5, 0.75) * k
        s.walec("Pralinka", (x, y + h / 2.0 - 0.05, z), r, h, kol, os="y")


def kepa(s, rnd, pos, rodzaj):
    """Kępa przy zagrodzie (≤ 1,5 wys.): 3 źdźbła (najwyższe pośrodku) + 2 akcenty + kanciasty kamyk. rodzaj: „kulnica”
    (sucha trawa, różowe kwiatki), „wirowisko” (kryształki soli, białe kwiatki), „wawoz” (miętowa trawa, kaktus-kulka).
    6 części, bez kolizji i cienia."""
    x, y, z = pos
    a0 = rnd.uniform(0, 360)
    trawy = {"kulnica": ("pu_palma", "pu_ochra_jasna", "pu_palma_jasna"), "wirowisko": ("pu_sol_roz_ciemny", "pu_biel", "pu_lila_jasna"),
             "wawoz": ("pu_mieta", "pu_mieta_jasna", "pu_palma")}[rodzaj]
    with s.cechy(kolizja=False, cien=False):
        for i, (r, h) in enumerate(((0.0, 1.4), (0.42, 1.0), (0.4, 0.75))):
            a = math.radians(a0 + 150 * i)
            h *= rnd.uniform(0.9, 1.05)
            if rodzaj == "wirowisko":
                s.blok("Kryształek", (x + r * math.cos(a), y + h / 2.0 - 0.1, z + r * math.sin(a)), (0.38, h + 0.2, 0.38), trawy[i],
                       rot=(rnd.uniform(-12, 12), 45, rnd.uniform(-12, 12)))
            else:
                s.naroznik("Kępka trawy", (x + r * math.cos(a), y + h / 2.0, z + r * math.sin(a)), (0.4, h, 0.34), trawy[i],
                           rot=(rnd.uniform(-10, 10), rnd.uniform(0, 360), rnd.uniform(-10, 10)))
        kw = ("pu_biel", "pu_turkus_jasny") if rodzaj == "wirowisko" else ("pu_rozowy", "pu_zolty")
        for i in range(2):
            a = math.radians(a0 + 70 + 200 * i)
            if rodzaj == "wawoz" and i == 0:
                s.kula("Kaktus kula", (x + 0.85 * math.cos(a), y + 0.36, z + 0.85 * math.sin(a)), 1.0, "pu_mieta_jasna")
            else:
                s.kula("Kwiatek pustyni", (x + 0.7 * math.cos(a), y + 0.3, z + 0.7 * math.sin(a)), 0.5, kw[i])
        a = math.radians(a0 + 250)
        s.blok("Kamyk", (x + 0.9 * math.cos(a), y + 0.18, z + 0.9 * math.sin(a)), (0.7, 0.45, 0.55),
               {"kulnica": "pu_koral_jasny", "wirowisko": "pu_smietana", "wawoz": "pu_lila_jasna"}[rodzaj],
               rot=(rnd.uniform(-10, 10), rnd.uniform(0, 90), rnd.uniform(-10, 10)))
    return 1.5, 1.2


def kepa_wysoka(s, rnd, pos, rodzaj):
    """Wysoka kępa TUŻ ZA brzegiem zagrody (2,8–4,6 wys.; nigdy na placu walki): „kulnica” — trawa pampasowa (4 źdźbła,
    dwie kremowe kity, kula piasku), „wirowisko” — trzy kryształy soli z turkusowym klejnotem i bryłka soli, „wawoz” —
    mały kaktus kolumnowy z ramieniem, kwiatem i kulką. 6–7 części, bez kolizji i cienia. Zwraca (wysokość, promień)."""
    x, y, z = pos
    a0 = rnd.uniform(0, 360)
    with s.cechy(kolizja=False, cien=False):
        if rodzaj == "wirowisko":
            h0 = rnd.uniform(3.4, 4.4)
            s.blok("Kryształ soli", (x, y + h0 / 2.0 - 0.15, z), (0.95, h0 + 0.3, 0.95), "pu_sol_roz_ciemny", rot=(0, 45, 0))
            for i, (h, g, kol) in enumerate(((2.4, 0.75, "pu_biel"), (1.8, 0.62, "pu_lila_jasna"), (1.3, 0.55, "pu_sol_roz"))):
                a = math.radians(a0 + 120 * i)
                s.blok("Kryształ soli", (x + 0.85 * math.cos(a), y + h / 2.0 - 0.15, z + 0.85 * math.sin(a)), (g, h + 0.3, g), kol,
                       rot=(rnd.uniform(10, 20) * math.sin(a), 45, -rnd.uniform(10, 20) * math.cos(a)))
            s.blok("Kryształ czubek", (x, y + h0 + 0.32, z), (0.7, 0.7, 0.7), "pu_turkus_jasny", rot=(35, 45, 0))
            a = math.radians(a0 + 60)
            s.kula("Bryłka soli", (x + 1.3 * math.cos(a), y + 0.3, z + 1.3 * math.sin(a)), 1.0, "pu_biel")
            return h0 + 0.7, 1.5
        if rodzaj == "kulnica":
            hm = 0.0
            for i, kol in enumerate(("pu_palma", "pu_ochra_jasna", "pu_palma_jasna", "pu_ochra_jasna")):
                a = math.radians(a0 + 90 * i)
                h = rnd.uniform(2.6, 3.6) if i < 2 else rnd.uniform(1.6, 2.2)
                r = 0.0 if i == 0 else 0.5
                px, pz = x + r * math.cos(a), z + r * math.sin(a)
                s.naroznik("Kępka trawy", (px, y + h / 2.0, pz), (0.6, h, 0.5), kol,
                           rot=(rnd.uniform(-8, 8), rnd.uniform(0, 360), rnd.uniform(-8, 8)))
                if i < 2:
                    s.kula("Kita trawy", (px, y + h + 0.2, pz), 0.8, "pu_smietana")
                hm = max(hm, h)
            a = math.radians(a0 + 200)
            s.kula("Kula piasku", (x + 1.2 * math.cos(a), y + 0.35, z + 1.2 * math.sin(a)), 1.2, "pu_piasek_ciemny")
            return hm + 0.6, 1.5
        h0 = rnd.uniform(3.2, 4.2)
        s.walec("Kaktus", (x, y + h0 / 2.0, z), 0.6, h0, "pu_mieta", os="y")
        s.kula("Kaktus kula", (x, y + h0, z), 1.2, "pu_mieta")
        a = math.radians(a0)
        ax, az = x + 1.0 * math.cos(a), z + 1.0 * math.sin(a)
        hr = h0 * 0.55
        s.walec("Kaktus ramię", (ax, y + hr + 0.7, az), 0.42, 1.4, "pu_mieta_jasna", os="y")
        s.kula("Kaktus kula", (ax, y + hr + 1.4, az), 0.84, "pu_mieta_jasna")
        s.kula("Kaktus kula", ((x + ax) / 2.0, y + hr, (z + az) / 2.0), 0.9, "pu_mieta_jasna")
        s.kula("Kwiat kaktusa", (x, y + h0 + 0.65, z), 0.6, "pu_rozowy")
        a = math.radians(a0 + 160)
        s.kula("Kaktus kula", (x + 1.3 * math.cos(a), y + 0.4, z + 1.3 * math.sin(a)), 1.1, "pu_mieta_jasna")
        return h0 + 1.0, 1.5


def plotek(s, slupki, kolory=("pu_czerwien", "pu_biel")):
    """Płotek zagrody: słupki-cukierki (dwa walce w paski, wierzch 1,45) połączone sznurem (belka 0,15).
    slupki = [(x, z)] w kolejności. 2·n + (n − 1) części. Kolizję ma dolny walec."""
    for x, z in slupki:
        with s.cechy(kolizja=True):
            s.walec("Płotek słupek", (x, 0.45, z), 0.36, 0.9, kolory[0], os="y")
        with s.cechy(kolizja=False, cien=False):
            s.walec("Płotek słupek", (x, 1.17, z), 0.4, 0.56, kolory[1], os="y")
    with s.cechy(kolizja=False, cien=False):
        for (x1, z1), (x2, z2) in zip(slupki, slupki[1:]):
            s.belka("Płotek sznur", (x1, 1.0, z1), (x2, 1.0, z2), 0.15, "pu_karmel", "SmoothPlastic")


def znak_zagrody(s, rnd, pos, typ, rodzaj, ku=1.0):
    """Znak zagrody (5–9 wys.), stoi poza brzegiem, po stronie kulis — każda zagroda ma inny: typ 0 totem z makaroników,
    typ 1 chorągiew na pasiastym maszcie, typ 2 tarcza na słupie; godło zależy od krainy potwora (kula piasku
    skarabeusza / kryształ soli / kaktus-kulka). Przód (godło, tarcza) ku polu gry (`ku`). 7–8 części. Zwraca wysokość."""
    x, y, z = pos
    A, B = {"kulnica": ("pu_ochra", "pu_koral"), "wirowisko": ("pu_sol_roz_ciemny", "pu_lila_jasna"), "wawoz": ("pu_koral", "pu_mieta_jasna")}[rodzaj]

    def godlo(px, py, pz, k=1.0):
        with s.cechy(kolizja=False, cien=False):
            if rodzaj == "kulnica":
                s.kula("Znak godło", (px, py, pz), 1.5 * k, "pu_piasek_ciemny")
            elif rodzaj == "wirowisko":
                s.blok("Znak godło", (px, py, pz), (1.2 * k, 1.2 * k, 1.2 * k), "pu_turkus_jasny", rot=(35, 45, 0))
            else:
                s.kula("Znak godło", (px, py, pz), 1.4 * k, "pu_mieta")
                s.kula("Kwiat kaktusa", (px, py + 0.75 * k, pz), 0.5 * k, "pu_rozowy")

    with s.cechy(kolizja=True):
        s.walec("Znak cokół", (x, y + 0.45, z), 1.5, 0.9, "pu_kafel_krem", os="y", rot=(0, 20, 0))
    if typ == 0:
        yy = y + 0.9
        for i, (r, h) in enumerate(((1.15, 1.6), (1.0, 1.5), (0.85, 1.4))):
            with s.cechy(kolizja=(i == 0)):
                s.walec("Znak totem", (x, yy + h / 2.0, z), r, h, (A, B, A)[i], os="y")
            with s.cechy(kolizja=False, cien=False):
                s.walec("Znak totem krem", (x, yy + h + 0.1, z), r * 1.12, 0.3, "pu_smietana", os="y")
            yy += h + 0.2
        godlo(x, yy + 0.75, z)
        return yy + 1.6 - y
    if typ == 1:
        with s.cechy(kolizja=True):
            s.walec("Znak maszt", (x, y + 2.9, z), 0.3, 4.0, "pu_biel", os="y")
        with s.cechy(kolizja=False, cien=False):
            s.walec("Znak maszt", (x, y + 6.7, z), 0.3, 3.6, A, os="y")
            s.blok("Znak chorągiew", (x + 1.75, y + 6.9, z), (3.2, 2.4, 0.14), B)
            s.blok("Znak chorągiew pas", (x + 1.75, y + 6.9, z), (3.3, 0.7, 0.24), "pu_smietana")
            s.kula("Znak gałka", (x, y + 8.8, z), 0.9, "pu_zloto")
        godlo(x, y + 1.6, z + ku * 1.2, 0.7)
        return 9.2
    with s.cechy(kolizja=True):
        s.walec("Znak słup", (x, y + 2.9, z), 0.42, 4.0, A, os="y")
    with s.cechy(kolizja=False, cien=False):
        s.walec("Znak tarcza", (x, y + 6.2, z), 2.1, 0.4, "pu_smietana", os="z")
        s.walec("Znak tarcza", (x, y + 6.2, z + ku * 0.06), 1.6, 0.4, B, os="z")
        for q in (-1, 1):
            s.kula("Pralinka", (x + q * 1.9, y + 7.6, z), 0.9, "pu_rozowy")
    godlo(x, y + 6.2, z + ku * 0.5, 0.8)
    return 8.4
