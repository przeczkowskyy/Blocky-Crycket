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


# ---------------------------------------------------------------- reszta obiektów (Paweł 10.12: „na reszcie obiektów,
# nie tylko drewnie, porysować szczególiki i dodać trochę więcej kęp trawy”)
def jasniej(kol, k=1.15):
    return "%02X%02X%02X" % tuple(min(255, round(int(kol[i:i + 2], 16) * k + 18)) for i in (0, 2, 4))


def _swiat(gr, poz, ry, roz, kol, nazwa, ks=0, cechy=3):
    return [ks, gr, round(poz[0], 3), round(poz[1], 3), round(poz[2], 3), 0.0, round(ry, 3), 0.0,
            round(roz[0], 3), round(roz[1], 3), round(roz[2], 3), kol, 0, 0.0, nazwa, cechy]


def _wierzch(c, u, v, nad=0.02):
    """Punkt na górnej ścianie części: blok → lokalne +Y, walec z rz≈90° → lokalne +X (oś walca pionowo)."""
    if c[0] == 2:
        return w_swiat(c, (c[8] / 2 + nad, u, v))
    return w_swiat(c, (u, c[9] / 2 + nad, v))


def kamienie(P):
    """Skały muru i głaz: poziome warstwy i pionowe pęknięcia na ścianach; płyty kamienne: fugi (blok) albo pierścień
    (krąg); okrągłe kamienie: jasny połysk u góry — jak kamień w miasteczku."""
    gr = P.grupa("Detale/Kamienie")
    rnd = random.Random(31)
    nowe = []
    for c in P.czesci:
        n = c[14]
        if c[0] == 0 and n in ("Skała muru", "Głaz"):
            sx, sy, sz = c[8], c[9], c[10]
            gr_l = 0.3 if sy > 10 else 0.16
            kreska = ciemniej(c[11], 0.82)
            for h in (-0.28, 0.12):
                for s in (-1, 1):
                    nowe.append(nowa(c, (rnd.uniform(-0.1, 0.1) * sx, h * sy, s * (sz / 2 + 0.03)),
                                     (sx * rnd.uniform(0.45, 0.7), gr_l, 0.08), kreska, "Kamień warstwa", gr))
                    nowe.append(nowa(c, (s * (sx / 2 + 0.03), h * sy, rnd.uniform(-0.1, 0.1) * sz),
                                     (0.08, gr_l, sz * rnd.uniform(0.45, 0.7)), kreska, "Kamień warstwa", gr))
            for s in (-1, 1):                               # pionowe pęknięcia
                nowe.append(nowa(c, (rnd.uniform(-0.3, 0.3) * sx, -0.05 * sy, s * (sz / 2 + 0.04)),
                                 (gr_l * 0.9, sy * 0.3, 0.08), kreska, "Kamień pęknięcie", gr))
            if n == "Głaz":
                nowe.append(nowa(c, (sx * 0.1, sy / 2 + 0.03, 0), (sx * 0.5, 0.06, 0.16), kreska, "Kamień pęknięcie", gr))
        elif n == "Płyta kamienna" and c[0] == 0:
            kreska = ciemniej(c[11], 0.8)
            for t in (-1 / 6, 1 / 6):                       # fugi: płyta 3 × 3
                nowe.append(nowa(c, (0, c[9] / 2 + 0.02, t * c[10] * 2), (c[8] * 0.96, 0.05, 0.14), kreska, "Fuga", gr))
                nowe.append(nowa(c, (t * c[8] * 2, c[9] / 2 + 0.02, 0), (0.14, 0.05, c[10] * 0.96), kreska, "Fuga", gr))
        elif n == "Płyta kamienna" and c[0] == 2:
            d = c[9]
            nowe.append(nowa(c, (c[8] / 2 + 0.02, 0, 0), (0.04, d * 0.66, d * 0.66), ciemniej(c[11], 0.8), "Płyta pierścień",
                             gr, ks=2))
            nowe.append(nowa(c, (c[8] / 2 + 0.04, 0, 0), (0.04, d * 0.6, d * 0.6), c[11], "Płyta środek", gr, ks=2))
        elif c[0] == 1 and n in ("Kamień", "Kamień brodu"):
            d = c[8]
            nowe.append(_swiat(gr, (c[2] - d * 0.12, c[3] + d * 0.3, c[4] + d * 0.1), 0, (d * 0.36,) * 3,
                               jasniej(c[11], 1.08), "Kamień połysk", ks=1))
    P.czesci.extend(nowe)


REFLEKSY = False


def woda(P):
    """Jasne refleksy na wodzie: jedna para krótkich kresek na kawałek strumienia; bliki wody z mapy jasnoniebieskie."""
    gr = P.grupa("Detale/Woda")
    rnd = random.Random(41)
    nowe = []
    for c in P.czesci:
        if c[14] == "Blik" and "/Woda" in P.grupy[c[1]]:
            c[14] = "Żwir usuń"                         # bliki wody z mapy też (Paweł: refleksy na wodzie dziwne)
            continue
        if c[14] == "Żwir" and "/Woda" in P.grupy[c[1]]:
            c[14] = "Żwir usuń"                         # beżowe płaskie prostokąty w strumieniu (wyglądały jak deski)
            continue
        if c[14] != "Woda" or c[0] not in (0, 2):
            continue
        if not REFLEKSY:
            continue                                    # Paweł po Play 10.12: refleksy na wodzie wyglądały dziwnie
        r = (c[9] if c[0] == 2 else min(c[8], c[10])) * 0.3
        for _ in range(1):
            p = _wierzch(c, rnd.uniform(-r, r), rnd.uniform(-r, r))
            dl = rnd.uniform(1.2, 2.4)
            nowe.append(_swiat(gr, p, c[6] + rnd.uniform(-0.4, 0.4), (dl, 0.04, 0.2), "E8F8FF", "Woda refleks"))
            nowe.append(_swiat(gr, (p[0] + 0.5, p[1], p[2] + 0.45), c[6] + rnd.uniform(-0.4, 0.4), (dl * 0.45, 0.04, 0.16),
                               "CFEFFF", "Woda refleks"))
    P.czesci[:] = [c for c in P.czesci if c[14] != "Żwir usuń"] + nowe


def sciezka(P):
    """Ścieżka: krótkie ciemniejsze rysy i jaśniejsze plamki ubitej ziemi (płaskie, bez kamyków — Paweł: za dużo kamyczków)."""
    gr = P.grupa("Detale/Sciezka")
    rnd = random.Random(51)
    nowe = []
    for c in P.czesci:
        if c[14] != "Ścieżka" or c[0] not in (0, 2):
            continue
        if c[0] == 2:
            ru = rv = c[9] / 2 * 0.6
        else:
            ru, rv = c[8] / 2 * 0.7, c[10] / 2 * 0.8
        for k in range(3):
            p = _wierzch(c, rnd.uniform(-ru, ru), rnd.uniform(-rv, rv), nad=0.01)
            if k < 2:
                nowe.append(_swiat(gr, p, rnd.uniform(0, math.pi), (rnd.uniform(0.8, 1.4), 0.04, 0.13),
                                   ciemniej(c[11], 0.84), "Ścieżka rysa"))
            else:
                nowe.append(_swiat(gr, p, rnd.uniform(0, math.pi), (rnd.uniform(0.6, 0.9), 0.04, rnd.uniform(0.35, 0.5)),
                                   jasniej(c[11], 1.0), "Ścieżka plamka"))
    P.czesci.extend(nowe)


def lampiony(P):
    """Lampiony i latarnie: ciemne narożne pręty i opaska w połowie — jak lampy w miasteczku."""
    gr = P.grupa("Detale/Lampiony")
    nowe = []
    for c in P.czesci:
        n = c[14]
        if c[0] != 0 or n not in ("Lampion", "Latarnia światło"):
            continue
        sx, sy, sz = c[8], c[9], c[10]
        kol = "B26B22" if n == "Latarnia światło" else ciemniej(c[11], 0.62)
        for a in (-1, 1):
            for b in (-1, 1):
                nowe.append(nowa(c, (a * sx / 2, 0, b * sz / 2), (0.13, sy * 1.02, 0.13), kol, "Lampion pręt", gr))
        nowe.append(nowa(c, (0, 0, 0), (sx + 0.06, 0.1, sz + 0.06), kol, "Lampion opaska", gr))
    P.czesci.extend(nowe)


def grzyby(P):
    """Kropki na kapeluszach grzybów z mapy (walce z osią w górę): białe na czerwonych, ciemniejsze na jasnych."""
    gr = P.grupa("Detale/Grzyby")
    rnd = random.Random(61)
    nowe = []
    for c in P.czesci:
        n = c[14]
        if c[0] != 2 or n not in ("Kapelusz", "Grzybek kapelusz", "Chatka kapelusz") or not (1.2 < abs(c[7]) < 1.95):
            continue
        d = c[9]
        jasny = sum(int(c[11][i:i + 2], 16) for i in (0, 2, 4)) > 560
        if jasny and n == "Grzybek kapelusz":           # Paweł: „grzybki szare, bez żadnej tekstury” → kolory Candy Sky
            c[11] = rnd.choice(("FF8FC0", "FFB43C", "F2564A", "B48CFF"))
            jasny = False
        kol = "F2A65A" if jasny else "FFF6E8"
        ile = 3 if d < 2 else 6
        a0 = rnd.uniform(0, 2 * math.pi)
        for k in range(ile):
            a = a0 + 2 * math.pi * k / ile
            r = d / 2 * (0.62 if k % 2 == 0 else 0.78)
            nowe.append(nowa(c, (c[8] / 2, r * math.cos(a), r * math.sin(a)), (d * (0.16 if d < 2 else 0.11),) * 3, kol,
                             "Kapelusz kropka", gr, ks=1))
    P.czesci.extend(nowe)


def liscie(P, z_sr):
    """Bujniejsze korony, krzaki i żywopłoty: jaśniejsze kulki liści na powierzchni (od strony ścieżki i od góry),
    garby na prostych żywopłotach z mapy."""
    gr = P.grupa("Detale/Liscie")
    rnd = random.Random(71)
    nowe = []
    for c in P.czesci:
        n = c[14]
        if c[0] == 1 and n in ("Korona spód", "Korona boczna", "Krzak okrągły", "Żywopłot") and abs(c[4] - z_sr) < 48:
            d = c[8]
            do_sc = 1 if c[4] < z_sr else -1                 # kierunek do ścieżki (z)
            ile = 2 if n.startswith("Korona") else (2 if n == "Krzak okrągły" else 1)
            for k in range(ile):
                if n == "Żywopłot":
                    kier = (-0.8, 0.45, rnd.uniform(-0.3, 0.3))   # od strony gracza (żywopłot zamyka odcinek na +X)
                else:
                    kier = (rnd.uniform(-0.6, 0.6), rnd.uniform(0.25, 0.6), do_sc * rnd.uniform(0.5, 0.9))
                dl = math.sqrt(sum(v * v for v in kier))
                kier = tuple(v / dl for v in kier)
                r = d / 2 * 0.86
                p = (c[2] + kier[0] * r, c[3] + kier[1] * r, c[4] + kier[2] * r)
                nowe.append(_swiat(gr, p, 0, (d * rnd.uniform(0.3, 0.38),) * 3, jasniej(c[11], 1.06), "Liście kępka", ks=1))
        elif c[0] == 0 and n == "Żywopłot":
            dl = max(c[8], c[10])
            wzdl_x = c[8] >= c[10]
            szer = min(c[8], c[10])
            k = max(2, round(dl / 1.2))
            for i in range(k):
                t = -dl / 2 + (i + 0.5) * dl / k
                lok = (t, c[9] / 2, 0) if wzdl_x else (0, c[9] / 2, t)
                x, y, z = w_swiat(c, lok)
                s = szer * rnd.uniform(0.85, 1.05)
                nowe.append(_swiat(gr, (x, y, z), 0, (s, s * 0.8, s), c[11] if i % 2 else jasniej(c[11], 1.04),
                                   "Żywopłot garb", ks=1))
    P.czesci.extend(nowe)


def wiecej_trawy(P, z_sr, ile=48):
    """Dodatkowe kępy trawy na otwartej trawie (po 1–3 obok siebie), poza ścieżką, wodą i przeszkodami;
    do tego kępy u stóp skał i głazu."""
    gr = P.grupa("Detale/Trawa")
    rnd = random.Random(81)
    wody = []
    for c in P.czesci:
        if c[14] == "Woda":
            r = max(c[8], c[9], c[10]) / 2 + 1.2
            wody.append((c[2] - r, c[4] - r, c[2] + r, c[4] + r))

    def w_wodzie(x, z):
        return any(a < x < b2 and b < z < e for (a, b, b2, e) in wody)
    nowe = []
    postawione, proby = 0, 0
    while postawione < ile and proby < 5000:
        proby += 1
        x = rnd.uniform(min(s[0] for s in P.sciezka), max(s[0] for s in P.sciezka))
        z = z_sr + rnd.uniform(-26, 26)
        if w_wodzie(x, z) or not P.wolne(x, z, 0.5, od_sciezki=4.4):
            continue
        for j in range(rnd.choice((1, 2, 2, 3))):
            px, pz = (x, z) if j == 0 else (x + rnd.uniform(-0.9, 0.9), z + rnd.uniform(-0.9, 0.9))
            nowe += kepa_trawy(gr, px, pz, rnd, wys=rnd.uniform(0.7, 1.15))
        P.zajmij(x, z, 0.8)
        postawione += 1
    for c in P.czesci:                                      # u stóp skał muru i głazu
        if c[0] == 0 and c[14] in ("Skała muru", "Głaz"):
            r = min(c[8], c[10]) / 2 + 0.2
            for _ in range(2):
                a = rnd.uniform(-1.2, 1.2) + (math.pi / 2 if c[4] < z_sr else -math.pi / 2)
                px, pz = c[2] + r * math.cos(a), c[4] + r * math.sin(a)
                if not w_wodzie(px, pz):
                    nowe += kepa_trawy(gr, px, pz, rnd, wys=rnd.uniform(0.8, 1.2))
    P.czesci.extend(nowe)
    return postawione


def reszta(P, z_sr):
    kamienie(P)
    woda(P)
    sciezka(P)
    lampiony(P)
    grzyby(P)
    liscie(P, z_sr)
    return wiecej_trawy(P, z_sr)
