#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Drobne detale podglądu lasu Candy Sky (Paweł 10.12: „bardziej było widać, że na przykład ten most jest z drewna,
żeby jakieś takie bardziej paski porobić, tak jak robiliśmy w sali”). Kreski detalu jak w jasnej sali: kolor materiału
× ok. 0,75, grubość ok. 0,1 studa, leżą tuż nad ścianą części.

  - most: bez dwóch belek „Most łuk” (Paweł: „dwa szare paski […] przez jakiegoś glitcha”) i bez starych kresek
    wzdłuż mostu; deski w poprzek z kreskami, słupki i poręcze po obu stronach;
  - płoty: kreska słojów na każdej żerdzi, daszek na palu;
  - pnie bramy i drzew: pionowe kreski kory;
  - kamyki i kamienie brodu: okrągłe, w jasnoniebieskich kolorach kamienia z miasteczka;
  - ścieżka: obrzeże z drobnych okrągłych kamyków.
"""
import math
import random

KAMIENIE = ("A5C5E1", "8DB3D6", "B5C8DC", "A3B9D2")


# ---------------------------------------------------------------- układ części (CFrame.fromOrientation = Ry · Rx · Rz)
def macierz(rx, ry, rz):
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    Ry = ((cy, 0, sy), (0, 1, 0), (-sy, 0, cy))
    Rx = ((1, 0, 0), (0, cx, -sx), (0, sx, cx))
    Rz = ((cz, -sz, 0), (sz, cz, 0), (0, 0, 1))

    def mm(a, b):
        return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))
    return mm(mm(Ry, Rx), Rz)


def w_swiat(c, lokalnie):
    R = macierz(c[5], c[6], c[7])
    return tuple(c[2 + i] + sum(R[i][k] * lokalnie[k] for k in range(3)) for i in range(3))


def ciemniej(kol, k=0.75):
    return "%02X%02X%02X" % tuple(max(0, min(255, round(int(kol[i:i + 2], 16) * k))) for i in (0, 2, 4))


def nowa(c, lok, roz, kol, nazwa, gr, ks=0, cechy=3):
    x, y, z = w_swiat(c, lok)
    return [ks, gr, round(x, 3), round(y, 3), round(z, 3), c[5], c[6], c[7],
            round(roz[0], 3), round(roz[1], 3), round(roz[2], 3), kol, 0, 0.0, nazwa, cechy]


# ---------------------------------------------------------------- przejścia
def most(P):
    gr = P.grupa("Detale/Most")
    zostaja, poklady = [], []
    for c in P.czesci:
        n = c[14]
        if n in ("Most łuk", "Most słupek"):
            continue                                    # dwa „szare paski” w poprzek mostu
        if n == "Most pomost" and c[9] <= 0.15:
            continue                                    # stare kreski wzdłuż mostu (zastępują je deski w poprzek)
        if n == "Most pomost":
            poklady.append(c)
        zostaja.append(c)
    P.czesci[:] = zostaja
    nowe = []
    for c in poklady:
        sx, sy, sz = c[8], c[9], c[10]                 # lokalne X = szerokość mostu (w poprzek ścieżki)
        kreska = ciemniej(c[11], 0.72)
        n = max(2, round(sz / 0.95))
        for i in range(1, n):
            t = -sz / 2 + i * sz / n
            nowe.append(nowa(c, (0, sy / 2 + 0.02, t), (sx * 0.97, 0.06, 0.12), kreska, "Most deska kreska", gr))
        for s in (-1, 1):                               # brzegi desek: ciemniejsza listwa na krawędzi
            nowe.append(nowa(c, (s * (sx / 2 - 0.08), sy / 2 + 0.02, 0), (0.16, 0.07, sz * 0.98), kreska,
                             "Most listwa", gr))
    P.czesci.extend(nowe)
    if not poklady:
        return
    xs = [c[2] for c in poklady]
    z0 = poklady[0][4]
    x_a, x_b = min(xs) - 2.6, max(xs) + 2.6
    szer = max(c[8] for c in poklady) / 2 + 0.25
    for s in (-1, 1):
        z = z0 + s * szer
        for x in (x_a, (x_a + x_b) / 2, x_b):
            srodek = abs(x - (x_a + x_b) / 2) < 1
            gora = 3.2 if srodek else 2.4              # wysokość poręczy przy słupku
            dol = 1.4 if srodek else -0.4              # skrajne słupki wbite w ziemię / dno (nie wiszą nad brzegiem)
            P.dodaj(gr, 0, (x, (gora + 0.15 + dol) / 2, z), (0.5, gora + 0.15 - dol, 0.5), "B26B22", "Most słupek poręczy",
                    cechy=2)
            P.dodaj(gr, 1, (x, gora + 0.3, z), (0.62, 0.62, 0.62), "DB9336", "Most gałka")
        for (xa, xb, ya, yb) in ((x_a, (x_a + x_b) / 2, 2.4, 3.2), ((x_a + x_b) / 2, x_b, 3.2, 2.4)):
            dl = math.hypot(xb - xa, yb - ya)
            kat = math.atan2(yb - ya, xb - xa)
            P.dodaj(gr, 0, ((xa + xb) / 2, (ya + yb) / 2, z), (dl, 0.3, 0.3), "DB9336", "Most poręcz",
                    obr=(0.0, 0.0, kat))
            P.dodaj(gr, 0, ((xa + xb) / 2, (ya + yb) / 2 + 0.16, z), (dl, 0.06, 0.32), "B26B22", "Most poręcz kreska",
                    obr=(0.0, 0.0, kat))


def ploty(P):
    gr = P.grupa("Detale/Ploty")
    nowe = []
    for c in P.czesci:
        n = c[14]
        if n == "Płot żerdź" and c[0] == 0:
            dl = max(c[8], c[10])
            wzdluz_x = c[8] >= c[10]
            kreska = ciemniej(c[11], 0.72)
            for s in (-1, 1):                           # kreska słojów na obu bokach żerdzi
                if wzdluz_x:
                    lok, roz = (0, 0, s * (c[10] / 2 + 0.02)), (dl * 0.9, 0.08, 0.05)
                else:
                    lok, roz = (s * (c[8] / 2 + 0.02), 0, 0), (0.05, 0.08, dl * 0.9)
                nowe.append(nowa(c, lok, roz, kreska, "Płot słoje", gr))
        elif n == "Pal" and c[0] == 0:
            nowe.append(nowa(c, (0, c[9] / 2 + 0.1, 0), (c[8] * 1.35, 0.2, c[10] * 1.35), ciemniej(c[11], 0.7),
                             "Pal daszek", gr))
    P.czesci.extend(nowe)


def kora(P, z_sr):
    """Pionowe kreski kory na pniach bramy i drzew (bloki, ok. pionowe), po dwie na ścianach widocznych ze ścieżki."""
    gr = P.grupa("Detale/Kora")
    nowe = []
    for c in P.czesci:
        n = c[14]
        if c[0] != 0 or not (n.startswith("Pień") or n.startswith("Kulisa pień")) or "tusz" in n:
            continue
        if abs(c[5]) > 0.35 or abs(c[7]) > 0.35 or c[9] < 2.5 or c[9] < 0.8 * max(c[8], c[10]):
            continue                                    # tylko stojące, wyższe odcinki pni
        if abs(c[4] - z_sr) > 40:
            continue                                    # pnie daleko od ścieżki — kreski i tak niewidoczne
        kreska = ciemniej(c[11], 0.7)
        hx, hz = c[8] / 2, c[10] / 2
        for (lx, lz, oz) in ((-hx - 0.02, hz * 0.2, False), (hx * 0.25, hz + 0.02, True), (-hx * 0.3, -hz - 0.02, True)):
            roz = (0.12, c[9] * 0.62, 0.05) if oz else (0.05, c[9] * 0.62, 0.12)
            nowe.append(nowa(c, (lx, -c[9] * 0.08, lz), roz, kreska, "Kora kreska", gr))
    P.czesci.extend(nowe)


def kwiatki(P):
    """Kwiatki z mapy (płaskie klocki w trawie; jako kulki wyglądały jak kamyki): połowa wypada, reszta dostaje łodyżkę,
    płatki w kolorze z mapy i żółty albo biały środek — jak kwiatki zielska w miasteczku (kepki_trawy.kwiatek)."""
    rnd = random.Random(5)
    gr = P.grupa("Detale/Kwiatki")
    zostaja, nowe = [], []
    for c in P.czesci:
        if c[14] in ("Kwiatek", "Kwiat") and c[0] in (0, 1):
            if rnd.random() < 0.5:
                continue
            x, z, y0 = c[2], c[4], 0.0
            h = rnd.uniform(0.55, 0.9)
            kol = c[11]
            ry = rnd.uniform(0, math.pi / 2)
            nowe.append([0, gr, x, round(y0 + h / 2, 3), z, 0.0, 0.0, 0.0, 0.12, round(h, 3), 0.12, "4F9A3F", 0, 0.0,
                         "Łodyżka", 3])
            nowe.append([0, gr, x, round(y0 + h + 0.07, 3), z, 0.0, round(ry, 3), 0.0, 0.5, 0.22, 0.5, kol, 0, 0.0,
                         "Płatki", 3])
            nowe.append([0, gr, x, round(y0 + h + 0.22, 3), z, 0.0, round(ry + 0.4, 3), 0.0, 0.22, 0.12, 0.22,
                         "F7C93B" if kol.upper() != "F2C23C" else "FFFFFF", 0, 0.0, "Płatki środek", 3])
            continue
        zostaja.append(c)
    P.czesci[:] = zostaja + nowe


TRAWY = (("4F9A3F", "66AE50", "8ADB5A"), ("48893F", "6FCB4E", "95CC63"), ("3F8F45", "5DBA47", "8FD65C"))


def kepa_trawy(gr, x, z, rnd, wys=1.0, n=None):
    """Kępa trawy z 3–5 źdźbeł (kliny narożne, ostry czubek), najwyższe pośrodku, lekko pochylone; bez ciemnej
    podkładki (Paweł: bez ciemnych obwódek). Zwraca listę części."""
    pal = rnd.choice(TRAWY)
    n = n or rnd.randint(3, 5)
    wyn = []
    kat0 = rnd.uniform(0, 2 * math.pi)
    for i in range(n):
        if i == 0:
            px, pz, h = x, z, wys * rnd.uniform(0.95, 1.1)
        else:
            a = kat0 + 2 * math.pi * (i - 1) / max(1, n - 1) + rnd.uniform(-0.5, 0.5)
            r = rnd.uniform(0.12, 0.26)
            px, pz, h = x + r * math.cos(a), z + r * math.sin(a), wys * rnd.uniform(0.6, 0.85)
        sz = rnd.uniform(0.24, 0.32)
        kol = pal[2] if i == 0 else pal[i % 2]
        wyn.append([4, gr, round(px, 3), round(h / 2, 3), round(pz, 3), round(rnd.uniform(-0.22, 0.22), 3),
                    round(rnd.uniform(0, 2 * math.pi), 3), round(rnd.uniform(-0.22, 0.22), 3),
                    round(sz, 3), round(h, 3), round(sz * 0.85, 3), kol, 0, 0.0, "Kępka trawy", 3])
    return wyn


def trawa(P):
    """Kanciaste „kępki” z mapy (pojedyncze płaskie kliny) → kępy trawy w tych samych miejscach (ok. 70%); do tego
    kępy przy pniach, palach płotu, latarniach i słupkach — tam, gdzie trawa naturalnie odrasta."""
    rnd = random.Random(21)
    gr = P.grupa("Detale/Trawa")
    zostaja, nowe = [], []
    for c in P.czesci:
        if c[14] == "Kępka" and c[0] == 3:
            if rnd.random() < 0.7:
                nowe += kepa_trawy(gr, c[2], c[4], rnd, wys=rnd.uniform(0.8, 1.2))
            continue
        zostaja.append(c)
    przy = [c for c in zostaja if c[0] == 0 and (c[14] in ("Pal", "Pień bramy", "Latarnia słup", "Słupek chorągiewek",
                                                           "Drogowskaz słup") or c[14].startswith("Pień"))
            and c[3] - c[9] / 2 < 1.0]
    rnd.shuffle(przy)
    for c in przy[:28]:
        a = rnd.uniform(0, 2 * math.pi)
        r = max(c[8], c[10]) / 2 + 0.3
        nowe += kepa_trawy(gr, c[2] + r * math.cos(a), c[4] + r * math.sin(a), rnd, wys=rnd.uniform(0.7, 1.0))
    P.czesci[:] = zostaja + nowe


def drewno(P):
    """Kreski na drewnie: deski skrzyń (wierzch i boki), słoje na końcach polan i stosu drewna, kreska na deskach
    drogowskazu — kolor materiału × 0,72 jak kreski desek w sali."""
    gr = P.grupa("Detale/Drewno")
    nowe = []
    for c in P.czesci:
        n = c[14]
        if c[0] == 0 and n in ("Skrzynia", "Skrzynia wieko"):
            kreska = ciemniej(c[11], 0.72)
            wzdl_x = c[8] >= c[10]
            dl, szer = (c[8], c[10]) if wzdl_x else (c[10], c[8])
            k = max(2, round(szer / 0.7))
            for i in range(1, k):
                t = -szer / 2 + i * szer / k
                lok = (0, c[9] / 2 + 0.02, t) if wzdl_x else (t, c[9] / 2 + 0.02, 0)
                roz = (dl * 0.96, 0.05, 0.08) if wzdl_x else (0.08, 0.05, dl * 0.96)
                nowe.append(nowa(c, lok, roz, kreska, "Skrzynia deska", gr))
            if n == "Skrzynia":
                for sgn in (-1, 1):
                    lok = (0, 0, sgn * (c[10] / 2 + 0.02)) if wzdl_x else (sgn * (c[8] / 2 + 0.02), 0, 0)
                    roz = (dl * 0.96, 0.08, 0.05) if wzdl_x else (0.05, 0.08, dl * 0.96)
                    nowe.append(nowa(c, lok, roz, kreska, "Skrzynia deska", gr))
        elif c[0] == 2 and n in ("Polano", "Stos drewna"):
            d = min(c[9], c[10])
            for sgn in (-1, 1):                           # oś walca = lokalne X
                nowe.append(nowa(c, (sgn * (c[8] / 2 + 0.01), 0, 0), (0.04, d * 0.8, d * 0.8), "F2C470", "Słoje", gr, ks=2))
                nowe.append(nowa(c, (sgn * (c[8] / 2 + 0.03), 0, 0), (0.04, d * 0.42, d * 0.42), ciemniej(c[11], 0.8),
                                 "Słoje środek", gr, ks=2))
        elif c[0] == 0 and n.startswith("Drogowskaz deska"):
            nowe.append(nowa(c, (0, 0, -c[10] / 2 - 0.02), (c[8] * 0.85, 0.07, 0.04), ciemniej(c[11], 0.7), "Deska kreska", gr))
            nowe.append(nowa(c, (0, 0, c[10] / 2 + 0.02), (c[8] * 0.85, 0.07, 0.04), ciemniej(c[11], 0.7), "Deska kreska", gr))
    P.czesci.extend(nowe)


def kamyki(P):
    rnd = random.Random(7)
    for c in P.czesci:
        if c[14].startswith("Skała muru"):          # skały zamykające pas: jasny kamień jak mury miasteczka
            c[11] = "B5C8DC" if "wierzch" in c[14] else rnd.choice(("8DB3D6", "A5C5E1"))
            continue
        if c[14] == "Kamyk" and c[0] in (0, 3):
            c[14] = "Kamyk usuń"     # Paweł po dwóch Play: „usuń jeszcze trochę kamyczków, dużo ich jest na trawie”
        if c[14] in ("Kamyk", "Kamień brodu", "Kamień") and c[0] in (0, 3):
            sr = round((c[8] + c[10]) / 2 * 0.9, 3)
            c[0] = 1
            c[5] = c[6] = c[7] = 0.0
            c[8] = c[9] = c[10] = sr
            c[3] = round(c[3] - sr * 0.15, 3)            # trochę w ziemi, żeby kula nie wisiała
            c[11] = rnd.choice(KAMIENIE) if c[14] == "Kamień brodu" else rnd.choice(("D6D1C9", "C2BCB4", "B5C8DC"))
    P.czesci[:] = [c for c in P.czesci if c[14] != "Kamyk usuń"]


def obrzeze_sciezki(P, x0, x1, z_sr, pole):
    """Drobne kamyki wzdłuż obu brzegów ścieżki (co ok. 2,2 studa, z lekkim rozrzutem)."""
    gr = P.grupa("Detale/ObrzezeSciezki")
    rnd = random.Random(11)
    x = x0 + 8
    while x < x1 - 4:
        najb = min(P.sciezka, key=lambda s: abs(s[0] - x))
        zc, pol = najb[1], 4.0               # ścieżka ma 8 studów szerokości
        for s in (-1, 1):
            if rnd.random() < 0.45:
                continue
            z = zc + s * (pol + 0.55 + rnd.uniform(-0.15, 0.25))
            if abs(z - z_sr) > pole or not P.wolne_detal(x, z, 0.35):
                continue
            r = rnd.uniform(0.45, 0.75)
            P.dodaj(gr, 1, (x + rnd.uniform(-0.4, 0.4), r * 0.25, z), (r, r, r), rnd.choice(KAMIENIE), "Kamyk obrzeża")
        x += rnd.uniform(5.0, 7.5)                      # rzadziej (było co ok. 2,2 studa)


def wszystko(P, x0, x1, z_sr, pole):
    most(P)
    ploty(P)
    kora(P, z_sr)
    kwiatki(P)
    trawa(P)
    kamyki(P)
    # obrzeże ścieżki z kamyków wyłączone (Paweł: za dużo kamyczków na trawie)
