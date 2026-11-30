#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Styl „kreskówka low poly” krain Las, Bagno i Dżungla (D-171, Karol podpisał 28.11.2026: „Duża przeróbka, lecimy”).

Metoda (oszczędna — Karol 28.11: „Czemu te rzeczy kosztują aż tyle. Optymalizuj to”): NIE przebudowujemy układu ani brył,
tylko nakładamy styl na gotowe krótkie mapy gry (swiat/<kraina>_pas/krotki/czesci.json), które robi przycinarka
(swiat/biomy/przycinarka.py woła `zastosuj` tuż przed zapisem pliku — ponowne zbudowanie daje ten sam wynik):

  1. KOLOR — ciemny tusz generatora (1D1916) → tusz low poly 2E2022 (jak w miasteczku, D-168).
  2. TEKSTURY — tekstury Lp z Higgsfield (assets/processed/LowPolyTextures/obrazy.json, wgrane i zatwierdzone 28.11)
     jako materiały własne (MaterialVariant, folder MaterialService/BC_<Kraina>Pas tworzy tools/studio_buduj.py z bloku
     „tekstury” w czesci.json), dobierane po NAZWIE części — te same reguły i funkcje co w miasteczku
     (swiat/miasteczko_bazar/tekstury.py: kolor części mnoży obraz, „rozjasnij” zbliża kolor do bieli, żeby obraz
     się nie przyciemniał). Drobne części (poniżej min_wym) zostają gładkie — tekstura i tak by ich nie pokazała.
  3. KONTUR — ciemne listwy tuszu z geometrii (bez Highlight: limit 31 w silniku), tylko na dużych sylwetkach
     (pnie, głazy, menhiry, bramy, pomosty, ruiny): dwie listwy na krawędziach, które z pasa tworzą obrys
     (pion: skrajne w osi X; leżące bryły: górna i dolna), cztery — gdy tryb „pion4”. Limit: limit_proc % liczby części
     krainy (ok. 15%); gdy kandydatów jest więcej, zostają najbliżsi ścieżki. Listwy: bez kolizji i bez cienia,
     w grupie swojej bryły (więc streaming i znaczniki bez zmian), nazwa „Kontur”.

Reguły: swiat/biomy/styl_lowpoly.json. Polecenia:
    python -B swiat/biomy/styl_lowpoly.py      # raport: co dostaje która kraina (części przed/po, tekstury, kontur); niczego nie zapisuje
Wynik deterministyczny; zmienia WYŁĄCZNIE plik krótkiej mapy (znaczniki i plan bez zmian).

Tryb (pole „tryb” w styl_lowpoly.json, od 30.11.2026 „plaski”): sam kolor na każdej bryle — materiał SmoothPlastic
(poza Neon/Glass/ForceField), kolory bez rozjaśnienia, bez tekstur Lp i bez listew Kontur; obrys rysuje u gracza
cienka ramka w ścianach klocków (src/client/ObrysKlockowClient.client.luau). Tryb „tekstury” = styl z 28–29.11 (wyżej).
"""
import json
import math
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from swiat.biblioteka.scena import macierz_obrotu, razy_wektor  # noqa: E402
from swiat.miasteczko_bazar import tekstury as T  # noqa: E402

PLIK = os.path.join(TU, "styl_lowpoly.json")
KSZTALT_BLOK, KSZTALT_WALEC = 0, 2


def wczytaj(plik=PLIK):
    with open(plik, encoding="utf-8") as f:
        return json.load(f)


# =========================================================================== reguły dla funkcji miasteczka
def _R(S, B):
    """Słownik w formacie, którego oczekują funkcje tekstury.py miasteczka (kreska, przypisz, rozjasnij, blok_tekstur)."""
    pomin = dict(S["pomin"])
    pomin["grupy"] = list(pomin.get("grupy", [])) + list(B.get("pomin_grupy", []))
    pomin["nazwy"] = list(pomin.get("nazwy", [])) + list(B.get("pomin_nazwy", []))
    return {"kreska": {"kolor": S["tusz"], "grubosc": 1.0}, "pomin": pomin,
            "warianty": S["warianty"], "reguly": B["reguly"], "materialy": B["materialy"],
            "prefiks_wariantow": B["prefiks"], "kontener_wariantow": B["kontener"]}


# =========================================================================== kontur z geometrii
def _wymiar(c):
    return max(c[8:11])


def _kandydat(c, rg, w_baza):
    """Listwy konturu jednej bryły jako lista wierszy czesci.json (bez indeksu materiału — dopisuje wołający)."""
    ks = c[0]
    if ks not in (KSZTALT_BLOK, KSZTALT_WALEC):
        return []
    s = list(c[8:11])
    M = macierz_obrotu(math.degrees(c[5]), math.degrees(c[6]), math.degrees(c[7]))
    pos = (c[2], c[3], c[4])
    e = 0.05                                             # listwa wystaje poza bryłę o 5 setnych studa
    tryb = rg.get("tryb", "pion2")
    if ks == KSZTALT_WALEC:
        a = 0                                            # oś walca = lokalne X
        r = min(s[1], s[2]) / 2.0
        w = rg.get("w") or max(0.16, min(0.34, 0.16 * 2 * r))
        os_swiat = razy_wektor(M, (1, 0, 0))
        poziom = (1, 0, 0) if abs(os_swiat[1]) > 0.7 else (0, 1, 0)       # kierunek ekranu prostopadły do osi
        dot = sum(poziom[i] * os_swiat[i] for i in range(3))
        d = tuple(poziom[i] - dot * os_swiat[i] for i in range(3))
        dl = math.sqrt(sum(x * x for x in d)) or 1.0
        d = tuple(x / dl for x in d)
        wynik = []
        for znak in (1, -1):
            off = (r - w / 2.0 + e) * znak
            p = tuple(pos[i] + d[i] * off for i in range(3))
            wynik.append((p, [s[0] + 0.04, w, w]))
        return wynik
    a = max(range(3), key=lambda i: s[i])               # oś długa bryły
    b1, b2 = [i for i in range(3) if i != a]
    w = rg.get("w") or max(0.16, min(0.34, 0.14 * min(s[b1], s[b2])))
    w = min(w, s[b1], s[b2])
    os_swiat = razy_wektor(M, tuple(1 if i == a else 0 for i in range(3)))
    pionowa = abs(os_swiat[1]) > 0.7
    narozniki = []
    for k1 in (1, -1):
        for k2 in (1, -1):
            loc = [0.0, 0.0, 0.0]
            loc[b1] = k1 * (s[b1] / 2.0 - w / 2.0 + e)
            loc[b2] = k2 * (s[b2] / 2.0 - w / 2.0 + e)
            of = razy_wektor(M, tuple(loc))
            narozniki.append(tuple(pos[i] + of[i] for i in range(3)))
    if tryb == "pion4":
        wybrane = narozniki
    elif tryb == "gora2":                                # leżące deski: dwie górne krawędzie wzdłuż osi długiej
        wybrane = sorted(narozniki, key=lambda p: -p[1])[:2]
    else:                                                # pion2: krawędzie tworzące obrys widziany z pasa (pas biegnie po X)
        os_ekr = 0 if pionowa else 1
        wybrane = [min(narozniki, key=lambda p: p[os_ekr]), max(narozniki, key=lambda p: p[os_ekr])]
    rozm = [0.0, 0.0, 0.0]
    rozm[a], rozm[b1], rozm[b2] = s[a] + 0.04, w, w
    return [(p, list(rozm)) for p in wybrane]


def kontur(cz, B, S, dozwolone=None):
    """Dopisuje listwy konturu na końcu listy części. Zwraca słownik liczb.
    dozwolone(wiersz, grupa) → bool: zasady pasa (plac walki, otwarcia przejść, pętle, przelot kamery) — listwa, która by je
    złamała, nie powstaje (bryła zostaje bez konturu)."""
    K = B["kontur"]
    czesci, grupy, materialy = cz["czesci"], cz["grupy"], cz["materialy"]
    n0 = len(czesci)
    limit = int(n0 * K["limit_proc"] / 100.0)
    z0 = K.get("srodek_z", -700.0)
    im = materialy.index("SmoothPlastic")
    kolor = S["tusz"]
    kandydaci = []
    for i, c in enumerate(czesci):
        if c[13] >= 0.99 or len(c) < 15:
            continue
        nazwa = c[14]
        cz_g = T.czlony(grupy[c[1]])
        for rg in K["reguly"]:
            if not any(T.pasuje(p, nazwa) for p in rg["nazwa"]):
                continue
            if "grupa" in rg and not any(g in cz_g for g in rg["grupa"]):
                continue
            if "kolor" in rg and c[11].upper() not in [k.upper() for k in rg["kolor"]]:
                continue
            if "min_wym" in rg and _wymiar(c) < rg["min_wym"]:
                continue
            if "max_odl" in rg and abs(c[4] - z0) > rg["max_odl"]:
                continue
            kandydaci.append((rg.get("prio", 5), abs(c[4] - z0), i, rg))
            break
    kandydaci.sort(key=lambda t: (t[0], t[1], t[2]))
    nowe, po_regulach, odrzucone = [], {}, 0
    for prio, odl, i, rg in kandydaci:
        c = czesci[i]
        listwy = _kandydat(c, rg, K.get("w", 0.0))
        if not listwy or len(nowe) + len(listwy) > limit:
            continue
        wiersze = [[KSZTALT_BLOK, c[1], round(p[0], 3), round(p[1], 3), round(p[2], 3), c[5], c[6], c[7],
                    round(rozm[0], 3), round(rozm[1], 3), round(rozm[2], 3), kolor, im, 0.0, "Kontur", 3]
                   for p, rozm in listwy]
        if dozwolone and not all(dozwolone(w, grupy[c[1]]) for w in wiersze):
            odrzucone += 1
            continue
        nowe.extend(wiersze)
        po_regulach[rg["nazwa"][0]] = po_regulach.get(rg["nazwa"][0], 0) + len(listwy)
    czesci.extend(nowe)
    return {"kandydatow": len(kandydaci), "listew": len(nowe), "limit": limit, "wg_regul": po_regulach,
            "odrzucone_zasadami": odrzucone}


# =========================================================================== tryb płaski (30.11.2026)
def _plaski(cz, S, rap):
    """Sam kolor na każdej bryle: materiał SmoothPlastic (poza Neon/Glass/ForceField), kolory bez rozjaśnienia,
    bez tekstur i bez listew Kontur. Obrys rysuje u gracza ramka w ścianach (ObrysKlockowClient)."""
    zostaw = set(S["pomin"].get("materialy", []))
    stare = cz["materialy"]
    nowe = []
    mapa = {}
    for i, m in enumerate(stare):
        m2 = m if m in zostaw else "SmoothPlastic"
        if m2 not in nowe:
            nowe.append(m2)
        mapa[i] = nowe.index(m2)
    zmienione = 0
    for c in cz["czesci"]:
        if stare[c[12]] != "SmoothPlastic" and stare[c[12]] not in zostaw:
            zmienione += 1
        c[12] = mapa[c[12]]
    cz["materialy"] = nowe
    cz.pop("tekstury", None)
    rap.update({"tryb": "plaski", "kontur": {"listew": 0, "kandydatow": 0, "limit": 0, "wg_regul": {}, "odrzucone_zasadami": 0},
                "rozjasnione": 0, "tekstury": 0, "materialow": 0, "brak_obrazu": [], "po": len(cz["czesci"]),
                "wg_wariantu": {}, "plaskie": zmienione})
    return rap


# =========================================================================== całość
def zastosuj(cz, biom, S=None, dozwolone=None):
    """Styl low poly na krótkiej mapie biomu `biom` (las / bagno / dzungla); `cz` zmieniane w miejscu. Zwraca raport."""
    S = wczytaj() if S is None else S
    B = S["biomy"][biom]
    R = _R(S, B)
    czesci, grupy, materialy = cz["czesci"], cz["grupy"], cz["materialy"]
    n_przed = len(czesci)
    n_tusz, _ = T.kreska(czesci, grupy, R)                # 1D1916 → 2E2022 (bez zmiany grubości)
    rap = {"biom": biom, "przed": n_przed, "tusz": n_tusz}
    if S.get("tryb") == "plaski":
        return _plaski(cz, S, rap)
    rap["kontur"] = kontur(cz, B, S, dozwolone)
    przyp = T.przypisz(czesci, grupy, materialy, R)
    mn = S.get("min_wym", 1.5)
    for i, c in enumerate(czesci):                        # drobiazgi zostają gładkie
        if przyp[i] and _wymiar(c) < mn and not (R["warianty"][przyp[i]].get("male")):
            przyp[i] = None
    rap["rozjasnione"] = T.rozjasnij(czesci, przyp, R)
    blok, brak = T.blok_tekstur(R, przyp, man={})
    cz["tekstury"] = blok
    rap["tekstury"] = sum(1 for x in blok["czesci"] if x)
    rap["materialow"] = len(blok["definicje"])
    rap["brak_obrazu"] = brak
    rap["po"] = len(czesci)
    rap["wg_wariantu"] = {}
    for w in przyp:
        if w:
            rap["wg_wariantu"][w] = rap["wg_wariantu"].get(w, 0) + 1
    return rap


def main():
    """Raport: czyste krótkie mapy z przycinarki (bez stylu) → styl → liczby. Niczego nie zapisuje."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    from swiat.biomy import przycinarka as PR
    S = wczytaj()
    _, pliki, _ = PR.wszystko(styl=False)
    # (raport nie sprawdza zasad pasa — robi to przycinarka przy zapisie; liczby mogą się różnić o odrzucone listwy)
    pliki = {os.path.normpath(k): v for k, v in pliki.items()}
    for biom in S["biomy"]:
        cz = json.loads(pliki[os.path.normpath(os.path.join(REPO, "swiat", biom + "_pas", "krotki", "czesci.json"))])
        r = zastosuj(cz, biom, S)
        print("%-8s części %d → %d (+%d, %.1f%%) · kontur: %d listew z %d kandydatów (limit %d) · tekstury: %d części, %d materiałów"
              % (biom, r["przed"], r["po"], r["po"] - r["przed"], 100.0 * (r["po"] - r["przed"]) / r["przed"],
                 r["kontur"]["listew"], r["kontur"]["kandydatow"], r["kontur"]["limit"], r["tekstury"], r["materialow"]))
        print("   wg wariantu:", ", ".join("%s %d" % kv for kv in sorted(r["wg_wariantu"].items(), key=lambda kv: -kv[1])))
        print("   wg reguł konturu:", ", ".join("%s %d" % kv for kv in sorted(r["kontur"]["wg_regul"].items(), key=lambda kv: -kv[1])))
        if r["brak_obrazu"]:
            print("   BRAK obrazu (gładkie):", r["brak_obrazu"])
        # największe części, które zostały gładkie (do dopisania reguł)
        przyp = set(i for i, x in enumerate((cz.get("tekstury") or {}).get("czesci", [])) if x)
        gladkie = {}
        for i, c in enumerate(cz["czesci"]):
            if i in przyp or c[14] == "Kontur" or c[13] >= 0.99:
                continue
            wol = c[8] * c[9] * c[10]
            k = (c[14], cz["materialy"][c[12]])
            gladkie[k] = gladkie.get(k, 0.0) + wol
        print("   gładkie wg objętości:", "; ".join("%s[%s] %.0f" % (k[0], k[1][:5], v) for k, v in sorted(gladkie.items(), key=lambda kv: -kv[1])[:22]))


if __name__ == "__main__":
    main()
