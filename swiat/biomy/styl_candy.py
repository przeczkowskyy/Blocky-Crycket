#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Styl Candy Sky krain na mapach gry (Paweł 10–11.12.2026; Karol 11.12: „Dostosuj się do wiadomości od Pawła”).

Paweł: „odcinek lasu z podglądu to tylko WZÓR STYLU. Układ wszystkich krain zostaje bez zmian […] Zmieniasz tylko kolory
i kształty i dokładasz szczegóły”; „Generator stylu ma działać na Twoich mapach (swiat/las_pas, bagno_pas, dzungla_pas)
i nie przesuwać żadnej części”.

Jak: przycinarka (swiat/biomy/przycinarka.py) robi krótką mapę gry, nakłada styl płaski (styl_lowpoly.py), a potem —
dla krain włączonych w styl_candy.json — ten moduł. Kod wyglądu jest jeden: podgląd Pawła swiat/las_jasny
(generuj.py: kolory z palety jasnego miasteczka, korony i krzaki z kul, latarnie, chorągiewki, grzyby, kwiaty, krzaki
z owocami; detale.py: most z poręczami, kreski desek, kory, kamieni, ścieżki, lampionów, kropki grzybów, kępki liści,
trawa z 3–5 źdźbeł). Ten moduł go wczytuje (bez zmian w plikach Pawła) i ustawia na całą krainę zamiast odcinka:
granice krainy, oś pasa, limity „na odcinek” razy długość krainy.

Zasady pasa: każda nowa część i każda część, której zmienił się kształt (klocek → kula), przechodzi przez `dozwolone`
(plac walki, otwarcia przejść, pętle potworów, przelot kamery — te same zasady co listwy stylu low poly). Nowa część,
która je łamie, wypada; przerobiona — wraca do dawnego kształtu (kolor zostaje nowy).

    python -B swiat/biomy/styl_candy.py        # raport: co dostaje która kraina; niczego nie zapisuje
"""
import collections
import copy
import importlib.util
import json
import math
import os
import random
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

PLIK = os.path.join(TU, "styl_candy.json")
WZOR = os.path.join(REPO, "swiat", "las_jasny")


def wczytaj(plik=PLIK):
    with open(plik, encoding="utf-8") as f:
        return json.load(f)


_MODULY = {}


def _wzor():
    """Moduły podglądu Pawła (generuj.py i detale.py z swiat/las_jasny) — wczytane raz, pod własnymi nazwami."""
    if not _MODULY:
        for nazwa in ("detale", "generuj"):
            spec = importlib.util.spec_from_file_location("las_jasny_" + nazwa, os.path.join(WZOR, nazwa + ".py"))
            m = importlib.util.module_from_spec(spec)
            if nazwa == "generuj":
                sys.modules.setdefault("detale", _MODULY["detale"])    # generuj.py robi „import detale”
            spec.loader.exec_module(m)
            _MODULY[nazwa] = m
    return _MODULY["generuj"], _MODULY["detale"]


class PlanKrainy:
    """To samo co Plan w swiat/las_jasny/generuj.py, ale na całej krainie mapy gry (bez przesunięcia podglądu)."""

    def __init__(self, cz, kontener, x0, x1, z_sr, pole):
        self.grupy, self.czesci = cz["grupy"], cz["czesci"]
        self.kontener, self.x0, self.x1, self.z_sr, self.pole = kontener, x0, x1, z_sr, pole
        self.zajete, self.sciezka = [], []
        for c in self.czesci:
            g = self.grupy[c[1]]
            if "/Sciezka" in g:
                if c[14] != "Koleina":      # koleiny leżą obok osi i myliły wybór miejsca latarni (24.12.2026)
                    self.sciezka.append((c[2], c[4], max(c[8], c[10]) / 2))
                continue
            if "/Teren" in g or c[3] - c[9] / 2 > 8 or c[13] >= 0.9:
                continue
            ry = abs(c[6]) % math.pi
            if ry < 0.05 or abs(ry - math.pi) < 0.05:
                hx, hz = c[8] / 2, c[10] / 2
            elif abs(ry - math.pi / 2) < 0.05:
                hx, hz = c[10] / 2, c[8] / 2
            else:
                hx = hz = max(c[8], c[10]) / 2
            self.zajete.append((c[2] - hx, c[4] - hz, c[2] + hx, c[4] + hz))

    def grupa(self, nazwa):
        g = "Workspace/%s/Candy/%s" % (self.kontener, nazwa)
        if g not in self.grupy:
            self.grupy.append(g)
        return self.grupy.index(g)

    def z_sciezki(self, x):
        return min(self.sciezka, key=lambda s: abs(s[0] - x))[1]

    def wolne(self, x, z, r, od_sciezki=3.0):
        if not (self.x0 + 4 < x < self.x1 - 3) or abs(z - self.z_sr) > self.pole:
            return False
        if abs(z - self.z_sciezki(x)) < od_sciezki + r:
            return False
        for (a, b, c, e) in self.zajete:
            if a - r < x < c + r and b - r < z < e + r:
                return False
        return True

    def wolne_detal(self, x, z, r):
        for (a, b, c, e) in self.zajete:
            if a - r < x < c + r and b - r < z < e + r:
                return False
        return True

    def zajmij(self, x, z, r):
        self.zajete.append((x - r, z - r, x + r, z + r))

    def dodaj(self, gr, ks, poz, roz, kol, nazwa, obr=(0.0, 0.0, 0.0), mat=0, cechy=3):
        self.czesci.append([ks, gr, round(poz[0], 3), round(poz[1], 3), round(poz[2], 3),
                            round(obr[0], 4), round(obr[1], 4), round(obr[2], 4),
                            round(roz[0], 3), round(roz[1], 3), round(roz[2], 3), kol, mat, 0.0, nazwa, cechy])


def _kolory_i_kule(cz, GJ):
    """Kolory z palety jasnego miasteczka i kule zamiast klocków koron i krzaków — jak generuj.zbuduj (bez przycinania
    do odcinka i bez przesunięcia podglądu). Położenie środka każdej części zostaje."""
    K = GJ.styl_jasny.wczytaj()
    A = K.get("auto", {})
    neon = cz["materialy"].index("Neon") if "Neon" in cz["materialy"] else -1
    nowe, dzielone = [], {}
    for c in cz["czesci"]:
        nazwa = c[14]
        if c[12] != neon:
            c[11] = GJ.kolor(c[11], K, A)
        if "tusz" in nazwa and c[0] == 0 and max(c[8], c[10]) > 1.5:
            c[11] = "A8702F"
        if c[0] == 0 and nazwa.startswith(GJ.WYSOKIE) and c[9] > 1.4 * max(c[8], c[10]):
            sr = round((c[8] + c[10]) / 2 * 1.15, 3)
            zrodlo = copy.deepcopy(c)
            for dy in (-c[9] / 4, c[9] / 4):
                k = list(c)
                dzielone[id(k)] = zrodlo
                k[0], k[3] = 1, round(c[3] + dy, 3)
                k[5] = k[6] = k[7] = 0.0
                k[8] = k[9] = k[10] = sr if dy < 0 else round(sr * 0.85, 3)
                nowe.append(k)
            continue
        if c[0] == 0 and nazwa.startswith(GJ.NA_KULE + GJ.WYSOKIE):
            sr = max((c[8] + c[10]) / 2, c[9]) * (0.95 if nazwa.startswith("Korona") else 1.05)
            c[0] = 1
            c[5] = c[6] = c[7] = 0.0
            c[8] = c[9] = c[10] = round(sr, 3)
        nowe.append(c)
    cz["czesci"][:] = nowe
    return dzielone                                      # id kuli z podziału → klocek, z którego powstała


def _odcien(hexkol, p):
    """Kolor z nowym odcieniem (p["odcien"] w stopniach), z najmniejszym nasyceniem i jasnością (HSV, 0–1) —
    kraina dostaje barwę z referencji, a cienie i rozjaśnienia w obrębie części zostają."""
    import colorsys
    r, g, b = (int(hexkol[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    h = float(p.get("odcien", h * 360.0)) / 360.0
    s = min(1.0, max(s, float(p.get("nasycenie_min", 0.0))))
    v = min(1.0, max(v, float(p.get("jasnosc_min", 0.0))))
    return "%02X%02X%02X" % tuple(int(round(x * 255)) for x in colorsys.hsv_to_rgb(h, s, v))


def _granice(cz, kontener):
    """Odcinek krainy: od początku do końca ścieżki (z zapasem), oś pasa z płyty gruntu."""
    G = cz["grupy"]
    xs = [c[2] for c in cz["czesci"] if "/Sciezka" in G[c[1]]]
    if not xs:
        xs = [c[2] for c in cz["czesci"]]
    return min(xs) - 8.0, max(xs) + 8.0


def _obiekty(nowe, grupy):
    """Nowe części → rekwizyty: części tej samej grupy rekwizytów (nie detali) bliżej niż 1,6 st w poziomie to jeden
    rekwizyt; chorągiewki — cały sznur (ten sam x). Detale na istniejących częściach są osobno, każda sama."""
    rodzic = list(range(len(nowe)))

    def f(i):
        while rodzic[i] != i:
            rodzic[i] = rodzic[rodzic[i]]
            i = rodzic[i]
        return i
    po_grupie = collections.defaultdict(list)
    for i, c in enumerate(nowe):
        g = grupy[c[1]]
        if "/Candy/" in g and "/Candy/Detale/" not in g:
            po_grupie[c[1]].append(i)
    for gi, idx in po_grupie.items():
        sznur = grupy[gi].endswith("/Choragiewki")
        for a_ in range(len(idx)):
            ca = nowe[idx[a_]]
            for b_ in range(a_ + 1, len(idx)):
                cb = nowe[idx[b_]]
                if sznur:
                    blisko = abs(ca[2] - cb[2]) < 0.3
                else:
                    blisko = math.hypot(ca[2] - cb[2], ca[4] - cb[4]) < 1.6
                if blisko:
                    rodzic[f(idx[a_])] = f(idx[b_])
    grup = collections.defaultdict(list)
    for i, c in enumerate(nowe):
        grup[f(i)].append(c)
    return list(grup.values())


def choragiewki_krainy(P, GJ, zle, ile, odstep=40.0):
    """Sznury chorągiewek w poprzek ścieżki (wygląd z GJ.choragiewki Pawła: sznurek, chorągiewki górną krawędzią przy
    sznurze, słupki od ziemi i gałki) tam, gdzie cały sznur przechodzi zasady pasa (nie nad placem walki, nie w otwarciu
    przejścia, nie w przelocie kamery), słupki na suchym gruncie, sznury co najmniej `odstep` st od siebie."""
    gr = P.grupa("Choragiewki")
    wody = [c for c in P.czesci if c[14] in ("Woda", "Brzeg wody", "Most pomost")]

    def w_wodzie(x, z):
        return any(abs(x - c[2]) < max(c[8], c[10]) / 2 + 1.0 and abs(z - c[4]) < max(c[8], c[10]) / 2 + 1.0
                   for c in wody)
    postawione, x = [], P.x0 + 12
    while x < P.x1 - 12 and len(postawione) < ile:
        if any(abs(x - p) < odstep for p in postawione):
            x += 3.0
            continue
        zc = P.z_sciezki(x)
        y = 7.5
        z0, z1 = zc - 9.0, zc + 9.0
        if any(w_wodzie(x, zp) or not P.wolne_detal(x, zp, 0.5) for zp in (z0, z1)):
            x += 3.0
            continue
        dl = z1 - z0
        n = int(dl / 1.6)
        czesci = [[0, gr, x, y, (z0 + z1) / 2, 0.0, 0.0, 0.0, 0.12, 0.12, dl, "8A5A2B", 0, 0.0, "Sznurek", 3]]
        for i in range(n):
            z = z0 + (i + 0.5) * dl / n
            czesci.append([3, gr, x, y - 0.5, round(z, 3), math.pi, 0.0, 0.0, 0.08, 0.9, 0.8,
                           GJ.KWIATY[i % len(GJ.KWIATY)], 0, 0.0, "Chorągiewka", 3])
        for zp in (z0, z1):
            czesci.append([0, gr, x, (y + 0.4 - 0.3) / 2, zp, 0.0, 0.0, 0.0, 0.5, y + 0.7, 0.5, "B26B22", 0, 0.0,
                           "Słupek chorągiewek", 2])
            czesci.append([1, gr, x, y + 0.45, zp, 0.0, 0.0, 0.0, 0.65, 0.65, 0.65, "DB9336", 0, 0.0, "Słupek gałka", 3])
        if any(zle(c, P.grupy[gr]) for c in czesci):
            x += 3.0
            continue
        for c in czesci:
            c[2:5] = [round(v, 3) for v in c[2:5]]
        P.czesci.extend(czesci)
        for zp in (z0, z1):
            P.zajmij(x, zp, 0.8)
        postawione.append(x)
        x += odstep
    return postawione


def zastosuj(cz, biom, S=None, naruszenia=None):
    """W miejscu: styl Candy Sky na krótkiej mapie krainy `biom`. naruszenia(wiersz, grupa) → lista złamanych zasad pasa
    (przycinarka: plac walki, otwarcia, pętle, przelot kamery). Zwraca raport albo None, gdy kraina go nie ma."""
    S = S or wczytaj()
    B = S["krainy"].get(biom)
    if not B or not B.get("wlaczony"):
        return None
    GJ, DJ = _wzor()
    przed = len(cz["czesci"])
    dawne = {id(c): copy.deepcopy(c) for c in cz["czesci"]}       # do sprawdzenia przerobionych kształtów
    kolejne = list(cz["czesci"])                                    # trzyma dawne wiersze (id bez powtórek)
    dzielone = _kolory_i_kule(cz, GJ)                               # wysokie korony kulis: klocek → dwie kule
    for p in S.get("poprawki_kolorow", []):                         # beżowe głazy, szare kamienie, woda, ruiny
        if p.get("krainy") and biom not in p["krainy"]:
            continue
        z = {k.upper() for k in p.get("z", [])}
        nazwy = set(p.get("nazwy", [])) | ({p["nazwa"]} if "nazwa" in p else set())
        for c in cz["czesci"]:
            if ((not nazwy or c[14] in nazwy) and (not z or c[11].upper() in z)
                    and "/Candy/" not in cz["grupy"][c[1]]):
                c[11] = p["kolor"] if "kolor" in p else _odcien(c[11], p)
    x0, x1 = _granice(cz, B["kontener"])
    z_sr, pole = float(B["z_sr"]), float(B["pole"])
    skala = (x1 - x0) / float(S["dlugosc_wzoru"])
    P = PlanKrainy(cz, B["kontener"], x0, x1, z_sr, pole)
    rnd = random.Random(1012)

    # globalne wartości odcinka w module Pawła → kraina (DZ = 0: mapa gry stoi na swoim miejscu)
    GJ.X0, GJ.X1, GJ.DZ, GJ.Z_SR, GJ.POLE = x0, x1, 0.0, z_sr, pole
    korytarz = B.get("korytarz")                                    # przejście pieszo z miasteczka (brama_klodka test 6b)

    def w_korytarzu(c):
        if not korytarz or (len(c) > 15 and int(c[15]) & 1):          # tylko części z kolizją
            return False
        from swiat.las_pas.zasady import aabb
        lo, hi = aabb(c)
        (x0k, x1k), (z0k, z1k) = korytarz["x"], korytarz["z"]
        return lo[0] < x1k and hi[0] > x0k and lo[2] < z1k and hi[2] > z0k and lo[1] < korytarz["y_max"] and hi[1] > 0.65

    def zle(c, g):
        if "/Candy/" in g and w_korytarzu(c):
            return True
        if not naruszenia:
            return False
        n = naruszenia(c, g)
        if n and "/Candy/Detale/Most" in g:                 # Paweł: most z poręczami po obu stronach — poręcze stoją
            n = [x for x in n if not x.startswith("otwarcie")]   # na brzegach pomostu, przejście 12 st zostaje
        return bool(n)
    stare_limity = dict(GJ.LIMITY)
    GJ.LIMITY = {k: max(1, round(v * skala)) for k, v in stare_limity.items()}
    try:
        DJ.most(P)
        DJ.ploty(P)
        DJ.kora(P, z_sr)
        DJ.kwiatki(P)
        if S.get("ulamek_kepek", 1.0) < 1.0:                        # przerzedzenie trawy (telefon)
            r2 = random.Random(22)
            P.czesci[:] = [c for c in P.czesci if not (c[14] == "Kępka" and c[0] == 3
                                                       and r2.random() > S["ulamek_kepek"])]
        DJ.trawa(P)
        DJ.kamyki(P)
        GJ.latarnie(P)
        if B.get("rekwizyty_wzoru"):
            GJ.donice(P)                                     # sznury Pawła (x 1158 i 1222) wiszą nad placami walki —
                                                             # zamiast nich choragiewki_krainy niżej
            GJ.drogowskaz(P)
        ile = GJ.rozsyp(P, rnd)
        ile["sznury"] = len(choragiewki_krainy(P, GJ, zle, max(1, round(2 * skala))))
        DJ.drewno(P)
        DJ.kamienie(P)
        DJ.woda(P)
        DJ.sciezka(P)
        DJ.lampiony(P)
        DJ.grzyby(P)
        DJ.liscie(P, z_sr)
        kepy = DJ.wiecej_trawy(P, z_sr, ile=max(1, round(S.get("trawa_na_odcinek", 48) * skala)))
    finally:
        GJ.LIMITY = stare_limity

    # zasady pasa: rekwizyt łamiący zasady wypada w całości (latarnia, grzyb, krzak, sznur chorągiewek), detal na
    # istniejącej części — sam; przerobiony kształt wraca do klocka (kolor zostaje nowy)
    wypadly, wrocily = collections.Counter(), 0
    if naruszenia:
        nowe = [c for c in P.czesci if id(c) not in dawne and id(c) not in dzielone]
        zle_nowe = {id(c) for c in nowe if zle(c, P.grupy[c[1]])}
        obiekty = _obiekty(nowe, P.grupy)
        do_usuniecia = set()
        for ob in obiekty:
            if any(id(c) in zle_nowe for c in ob):
                do_usuniecia.update(id(c) for c in ob)
        wynik, przywrocone = [], set()
        for c in P.czesci:
            g = P.grupy[c[1]]
            d = dawne.get(id(c))
            if id(c) in dzielone:                                   # kula z podziału: łamie zasady → dawny klocek
                if zle(c, g):
                    zr = dzielone[id(c)]
                    if id(zr) not in przywrocone:
                        przywrocone.add(id(zr))
                        wynik.append(zr)
                        wrocily += 1
                    continue
            elif d is None:
                if id(c) in do_usuniecia:
                    wypadly[c[14]] += 1
                    continue
            elif (c[0] != d[0] or c[8:11] != d[8:11]) and zle(c, g):
                kol = c[11]
                c[:] = d
                c[11] = kol
                wrocily += 1
            wynik.append(c)
        # Karol 16.12 (D-292): „Rzeczy lewitują w powietrzu po wejściu do krainy - drewa”. Klatka lampionu
        # (detale.lampiony: pręty i opaska, inna grupa niż latarnia) zostawała, gdy latarnia wypadła — wisiała bez słupa.
        hosty = [c for c in wynik if c[14] in ("Lampion", "Latarnia światło")]
        for c in [c for c in wynik if c[14] in ("Lampion pręt", "Lampion opaska") and id(c) not in dawne]:
            if not any(abs(h[2] - c[2]) < 1.6 and abs(h[4] - c[4]) < 1.6 and abs(h[3] - c[3]) < 0.6 for h in hosty):
                do_usuniecia.add(id(c))
                wypadly[c[14]] += 1
        P.czesci[:] = [c for c in wynik if not (c[14] in ("Lampion pręt", "Lampion opaska") and id(c) in do_usuniecia)]
    for c in P.czesci:                                 # najmniejszy rozmiar części w mapach krain 0,05 st (kontrola)
        if "/Candy/" in P.grupy[c[1]] and min(c[8:11]) < 0.05:
            c[8:11] = [max(0.05, v) for v in c[8:11]]
    nowe_grupy = collections.Counter(P.grupy[c[1]].split("/Candy/")[1] for c in P.czesci if "/Candy/" in P.grupy[c[1]])
    kule = sum(1 for c in P.czesci if c[0] == 1 and id(c) in dawne and dawne[id(c)][0] != 1)
    return {"przed": przed, "po": len(P.czesci), "odcinek": (round(x0), round(x1)), "skala": round(skala, 2),
            "rozsyp": ile, "kepy_trawy": kepy, "kule": kule, "grupy": dict(nowe_grupy.most_common()),
            "wypadly": dict(wypadly.most_common()), "wrocily": wrocily}


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    from swiat.biomy import przycinarka as PR
    _, _, raport = PR.wszystko()
    for r in raport:
        st = r.get("candy")
        if not st:
            print("%-8s bez stylu Candy Sky" % r["biom"])
            continue
        print("%-8s części %d → %d (+%d); odcinek X %d–%d (×%.2f wzoru); kule %d; rozsyp %s; kępy trawy %d"
              % (r["biom"], st["przed"], st["po"], st["po"] - st["przed"], st["odcinek"][0], st["odcinek"][1],
                 st["skala"], st["kule"], st["rozsyp"], st["kepy_trawy"]))
        print("         nowe grupy: %s" % ", ".join("%s %d" % kv for kv in st["grupy"].items()))
        print("         wypadły (zasady pasa): %s; kształty przywrócone: %d"
              % (", ".join("%s %d" % kv for kv in st["wypadly"].items()) or "nic", st["wrocily"]))


if __name__ == "__main__":
    main()
