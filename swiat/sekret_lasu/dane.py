# -*- coding: utf-8 -*-
"""Sekret Lasu (playtest Pawła 13.12, #3b; pytanie 218 — Paweł 15.12: „możemy spróbować wdrożyć”). Status: propozycja.

Generator zrodla/DaneSekretu.luau i lista części (kamyk za Kamieniem Powrotu, polanka w chmurach) dla zbuduj.py.

    python -B swiat/sekret_lasu/dane.py            # zapisuje zrodla/DaneSekretu.luau
    python -B swiat/sekret_lasu/dane.py --sprawdz  # kod 1, gdy plik jest nieaktualny
    python -B swiat/sekret_lasu/dane.py --plan     # tabela punktów i liczba części

Położenie kamyka liczymy z mapy krótkiego pasa (swiat/las_pas/krotki/czesci.json, grupa Punkty/KamienPowrotu, część
„Głaz”): kamyk stoi ZA głazem, czyli po stronie odwrotnej niż ścieżka pasa (oś pasa z = −700, głaz na z ≈ −722 →
kamyk na z ≈ −729, między głazem a krzakami kulis). Kto stoi przed Kamieniem Powrotu, nie widzi podpowiedzi „???”:
zasięg 7 st (bez RequiresLineOfSight — za kamykiem niewidzialna ściana pasa zasłaniała kamerę), a podpowiedź Kamienia Powrotu (zasięg 10 st) jest tam bliżej.

Polanka stoi wysoko nad ziemią (y 400) i z boku pasa (z −340): poza prostokątem mgły lasu (z −760…−640, pas 120 st),
poza prostokątem ratunku pasa (z −900…−500) i poza polem gry. Styl Candy Sky jak mapy krain (swiat/biomy/styl_candy.json:
trawa 5FBE49 / 8BDF3B, kamień A9BDD6 / C4D6EA, ścieżka F0D092, neon 6CFF3A, krem FFF3D1, tusz 2E2022).
"""
import hashlib
import json
import math
import os
import re
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
ZRODLA = os.path.join(TU, "zrodla")
PLIK_LUAU = "DaneSekretu.luau"
MAPA = os.path.join(REPO, "swiat", "las_pas", "krotki", "czesci.json")
BIZUTERIA = os.path.join(REPO, "swiat", "bizuteria", "ustawienia.json")
STAN = os.path.join(REPO, "swiat", "stan_gracza", "dane.py")

KONTENER = "SekretLasu"
FLAGA = "SekretSkrzyniaLasu"          # atrybut gracza; przedrostek „Sekret” zapisuje swiat/stan_gracza (atrybuty_prefiksy)
PRZEDROSTEK_ZAPISU = "Sekret"
# Sekretny przedmiot: istniejąca sztuka biżuterii z ikoną już wgraną (src/shared/IkonyBizuterii.luau) — „Forest Spirit
# Totem” (Totem Leśnego Ducha), Rare, CON. Nie silniejszy od łupu Strażnika Lasu: Strażnik daje darmową sakwę, z której
# wypada każda rzadkość (Common 55%, Rare 30%, Epic 11%, Legendary 3,5%, Unique 0,5%) — Rare to środek tej puli.
PRZEDMIOT = "BizT06"
KRAINA_PRZEDMIOTU = "las"
RZADKOSC_MAKS = "rare"

# polanka: środek trawy (wierzch trawy na y = SRODEK[1])
SRODEK = (1180.0, 400.0, -340.0)
PROMIEN = 21.0
WYSOKOSC_POSTACI = 3.2                # jak DanePasa.przybycie.wysokosc


class BladDanych(Exception):
    pass


def _json(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def k2(x):
    return round(float(x), 2)


def glaz_powrotu():
    """Część „Głaz” Kamienia Powrotu z mapy krótkiego pasa: (środek, rozmiar)."""
    m = _json(MAPA)
    grupy = m["grupy"]
    for c in m["czesci"]:
        if grupy[c[1]].endswith("Punkty/KamienPowrotu") and c[14] == "Głaz":
            return (c[2], c[3], c[4]), (c[8], c[9], c[10])
    raise BladDanych("brak części „Głaz” w grupie Punkty/KamienPowrotu (%s)" % os.path.relpath(MAPA, REPO))


def przedmiot():
    U = _json(BIZUTERIA)
    for p in U["przedmioty"]:
        if p["id"] == PRZEDMIOT:
            R = U["rzadkosci"]["kolejnosc"]
            if R.index(p["rzadkosc"]) > R.index(RZADKOSC_MAKS):
                raise BladDanych("%s ma rzadkość %s — sekret nie może być lepszy niż %s" % (PRZEDMIOT, p["rzadkosc"], RZADKOSC_MAKS))
            if "premia" in p:
                raise BladDanych("%s ma premię — sekret ma dawać zwykłą sztukę" % PRZEDMIOT)
            if KRAINA_PRZEDMIOTU not in U["krainy"]:
                raise BladDanych("brak krainy %s w biżuterii" % KRAINA_PRZEDMIOTU)
            return {"id": p["id"], "nazwa": p["nazwa"], "rzadkosc": p["rzadkosc"], "typ": U["typy"][p["typ"]]["nazwa"],
                    "kraina": KRAINA_PRZEDMIOTU}
    raise BladDanych("brak sztuki %s w swiat/bizuterii/ustawienia.json" % PRZEDMIOT)


def punkty():
    (gx, gy, gz), (sx, sy, sz) = glaz_powrotu()
    # kamyk: za głazem (−z, z dala od ścieżki), lekko w prawo; spód na ziemi (wierzch Płyty y = 0)
    kamyk = (k2(gx + 1.0), 0.6, k2(gz - sz / 2 - 4.4))
    sx_, sz_ = SRODEK[0], SRODEK[2]
    y = SRODEK[1]
    return {
        "glaz": [k2(gx), k2(gy), k2(gz)],
        "kamyk": list(kamyk),
        # punkt podpowiedzi „???” (Attachment nad kamykiem)
        "uchwytKamyka": [kamyk[0], 1.9, kamyk[2]],
        # powrót z polanki: obok głazu, po wschodniej stronie (tu „???” widać, podpowiedź Kamienia Powrotu — nie)
        "powrot": {"punkt": [k2(gx + 5.4), WYSOKOSC_POSTACI, k2(gz - 4.2)], "patrz": [k2(gx + 12), WYSOKOSC_POSTACI, k2(gz + 14)]},
        "cel": {"punkt": [sx_, k2(y + WYSOKOSC_POSTACI), sz_ + 15], "patrz": [sx_, k2(y + WYSOKOSC_POSTACI), sz_ - 11]},
        "skrzynia": [sx_, k2(y + 1.6), sz_ - 11],
        "uchwytSkrzyni": [sx_, k2(y + 2.2), sz_ - 9.2],
        "kamienPolanki": [sx_ + 10, k2(y + 1.5), sz_ + 9],
        "uchwytPolanki": [sx_ + 10, k2(y + 3.4), sz_ + 9],
    }


def dane():
    P = punkty()
    D = {
        "wersja": 1,
        "skrot": "",
        "kontener": KONTENER,
        "prefiks": "[SekretLasu] ",
        "flaga": FLAGA,
        "atrybutWczytania": "StanGraczaWczytany",
        "atrybutBlokady": "BlokadaWalki",
        "odstepS": 1.0,
        "przedmiot": przedmiot(),
        "dar": {"kontener": "Bizuteria", "sygnal": "Dar", "polecenie": "sztuka", "zrodlo": "sekret_lasu"},
        "kamyk": {"punkt": P["uchwytKamyka"], "zasieg": 7, "tolerancja": 4, "trzymaj": 1.5,
                  "tekst": "???", "obiekt": "", "podpowiedz": "PodpowiedzKamyka"},
        "skrzynia": {"punkt": P["uchwytSkrzyni"], "zasieg": 8, "tolerancja": 4, "trzymaj": 1,
                     "tekst": "Open", "obiekt": "Secret Chest", "podpowiedz": "PodpowiedzSkrzyni", "wieko": "Wieko"},
        "kamienPolanki": {"punkt": P["uchwytPolanki"], "zasieg": 8, "tolerancja": 4, "trzymaj": 0.5,
                          "tekst": "Back to the forest", "obiekt": "Return Stone", "podpowiedz": "PodpowiedzPowrotu"},
        "cel": P["cel"],
        "powrot": P["powrot"],
        "polanka": {"srodek": list(SRODEK), "promien": PROMIEN, "margines": 40, "ponizej": 30, "co": 0.5},
        "teksty": {
            "przybycie": "A secret place! Something is waiting here...",
            "przybycie_puste": "The secret glade. You already opened its chest.",
            "powrot": "Back in the forest.",
            "juz": "You already opened this chest.",
            "wczytywanie": "Your save is still loading. Try again in a moment.",
            "blokada": "Not now!",
            "zamknieta": "The chest is stuck. Try again later.",
            "pelny": "Your jewelry box is full. Sell something and come back.",
            "nagroda_tytul": "SECRET FOUND!",
            "nagroda_podpis": "Equip it in your Jewelry (EQ)",
        },
    }
    tekst = json.dumps(D, sort_keys=True, ensure_ascii=False)
    D["skrot"] = hashlib.sha1(tekst.encode("utf-8")).hexdigest()[:12]
    return D


# ------------------------------------------------------------------------------------------------- części (budowa)
KOLOR = {
    "trawa": "5FBE49", "trawa_jasna": "8BDF3B", "trawa_ciemna": "76BE31", "ziemia": "C98B6B", "ziemia_ciemna": "A86B55",
    "ziemia_spod": "8E5A4A", "kamien": "A9BDD6", "kamien_jasny": "C4D6EA", "sciezka": "F0D092", "neon": "6CFF3A",
    "fiolet": "B78CFF", "krem": "FFF3D1", "tusz": "2E2022", "pien": "A0663A", "korona": "7ED957", "korona_jasna": "9BE86A",
    "korona_ciemna": "5FBE49", "czerwien": "FF5A6E", "roz": "FF8FC8", "zolty": "FFD24A", "zloto": "FFC93D",
    "drewno": "B0703C", "drewno_jasne": "C9854A", "lampion": "FFE9A8",
}


def _c(n, ksztalt, p, s, kolor, r=(0, 0, 0), m="SmoothPlastic", kol=True, prz=0.0, g="Polanka"):
    return {"n": n, "k": ksztalt, "p": [k2(v) for v in p], "s": [k2(v) for v in s], "r": [k2(v) for v in r],
            "c": KOLOR.get(kolor, kolor), "m": m, "kol": kol, "prz": prz, "g": g}


def _dysk(n, srodek, d, h, kolor, **kw):
    """Walec pionowy (oś walca Roblox = X, więc obrót 90° wokół Z)."""
    return _c(n, "Cylinder", srodek, (h, d, d), kolor, r=(0, 0, 90), **kw)


def czesci_kamyka():
    P = punkty()
    x, y, z = P["kamyk"]
    g = "Kamyk"
    return [
        _c("Kamien", "Block", (x, y, z), (1.9, 1.2, 1.6), "kamien", r=(0, 18, -6), g=g),
        _c("Kamien wierzch", "Block", (x + 0.05, y + 0.66, z), (1.5, 0.3, 1.25), "kamien_jasny", r=(0, 18, -6), g=g),
        _c("Mech", "Block", (x - 0.2, y + 0.84, z + 0.1), (0.9, 0.12, 0.7), "trawa_jasna", r=(0, 30, 0), kol=False, g=g),
        # mały fioletowy znak od strony, z której gracz podchodzi zza głazu (−z) — od ścieżki go nie widać
        _c("Znak", "Block", (x, y + 0.1, z - 0.83), (0.42, 0.42, 0.08), "fiolet", r=(0, 0, 45), m="Neon", kol=False, g=g),
        _c("Cien", "Cylinder", (x, 0.03, z), (0.06, 2.6, 2.6), "tusz", r=(0, 0, 90), kol=False, prz=0.55, g=g),
    ]


def _drzewo(n, x, z, y0, h, korona):
    w = [_dysk(n + " cień", (x, y0 + 0.04, z), korona * 0.9, 0.08, "tusz", kol=False, prz=0.5),
         _c(n + " pień", "Cylinder", (x, y0 + h / 2, z), (h, 1.3, 1.3), "pien", r=(0, 0, 90)),
         _c(n + " korona", "Ball", (x, y0 + h + korona * 0.25, z), (korona,) * 3, "korona"),
         _c(n + " korona boczna", "Ball", (x + korona * 0.35, y0 + h - korona * 0.05, z + 0.4), (korona * 0.7,) * 3, "korona_ciemna"),
         _c(n + " korona wierzch", "Ball", (x - korona * 0.15, y0 + h + korona * 0.6, z - 0.3), (korona * 0.55,) * 3, "korona_jasna")]
    return w


def _grzyb(n, x, z, y0, wys, kap):
    w = [_c(n + " trzon", "Cylinder", (x, y0 + wys / 2, z), (wys, kap * 0.32, kap * 0.32), "krem", r=(0, 0, 90)),
         _c(n + " kapelusz", "Ball", (x, y0 + wys + kap * 0.1, z), (kap,) * 3, "czerwien")]
    for i, (dx, dz, dy) in enumerate(((0.28, 0.1, 0.3), (-0.25, 0.2, 0.32), (0.0, -0.33, 0.28), (0.05, 0.05, 0.47))):
        w.append(_c(n + " kropka %d" % (i + 1), "Ball", (x + dx * kap, y0 + wys + kap * 0.1 + dy * kap, z + dz * kap),
                    (kap * 0.16,) * 3, "krem", kol=False))
    return w


def _kwiatek(n, x, z, y0, kolor):
    return [_c(n + " łodyżka", "Block", (x, y0 + 0.45, z), (0.12, 0.9, 0.12), "trawa_ciemna", kol=False),
            _dysk(n + " płatki", (x, y0 + 0.95, z), 0.9, 0.12, kolor, kol=False),
            _dysk(n + " środek", (x, y0 + 1.02, z), 0.35, 0.1, "zolty", kol=False)]


def _lampion(n, x, z, y0):
    return [_c(n + " pręt", "Cylinder", (x, y0 + 2.2, z), (4.4, 0.3, 0.3), "drewno", r=(0, 0, 90)),
            _c(n + " klosz", "Ball", (x, y0 + 4.7, z), (1.1, 1.1, 1.1), "lampion", m="Neon", kol=False),
            _c(n + " opaska", "Cylinder", (x, y0 + 4.2, z), (0.2, 0.7, 0.7), "tusz", r=(0, 0, 90), kol=False)]


def czesci_polanki():
    x0, y0, z0 = SRODEK
    w = []
    # wyspa: trawa z tuszowym brzegiem, pod spodem ziemia warstwami (coraz węższa) i wiszące kamienie
    w.append(_dysk("Trawa", (x0, y0 - 1, z0), PROMIEN * 2, 2, "trawa"))
    w.append(_dysk("Trawa brzeg", (x0, y0 - 1.35, z0), PROMIEN * 2 + 1.2, 1.5, "tusz", kol=False))
    for i, (d, h, kolor) in enumerate(((PROMIEN * 2 - 2, 4, "ziemia"), (PROMIEN * 2 - 12, 5, "ziemia_ciemna"),
                                       (PROMIEN * 2 - 22, 5, "ziemia"), (PROMIEN * 2 - 31, 4, "ziemia_spod"))):
        gora = y0 - 2 - sum((4, 5, 5, 4)[:i])
        w.append(_dysk("Ziemia %d" % (i + 1), (x0, gora - h / 2, z0), d, h, kolor, kol=False))
    for i, (dx, dz, r) in enumerate(((13, 9, 3.2), (-16, -4, 2.8), (3, -17, 2.4), (-7, 15, 2.2))):
        w.append(_c("Kamień wiszący %d" % (i + 1), "Ball", (x0 + dx, y0 - 5.6 - r / 2, z0 + dz), (r,) * 3, "kamien", kol=False))
    w.append(_c("Kryształ spodu", "Block", (x0, y0 - 21, z0), (2.2, 2.2, 2.2), "neon", r=(45, 0, 45), m="Neon", kol=False))
    # plamy jaśniejszej trawy (płaskie, bez kolizji)
    for i, (dx, dz, d) in enumerate(((-8, 4, 9), (7, -4, 7), (-3, -9, 6), (10, 8, 5))):
        w.append(_dysk("Plama trawy %d" % (i + 1), (x0 + dx, y0 + 0.03, z0 + dz), d, 0.06, "trawa_jasna", kol=False))
    # ścieżka z płaskich kamieni: od przybycia (+z) do skrzyni (−z)
    for i, dz in enumerate((14, 10, 6, 2, -2, -6)):
        dx = 0.8 * math.sin(i * 1.3)
        w.append(_dysk("Ścieżka %d" % (i + 1), (x0 + dx, y0 + 0.08, z0 + dz), 3.0, 0.16, "sciezka", kol=False))
    # skrzynia na kamiennym podeście (przód skrzyni na +z — w stronę przybycia)
    sx, sz = x0, z0 - 11
    w.append(_dysk("Podest", (sx, y0 + 0.2, sz), 9, 0.4, "kamien_jasny"))
    w.append(_dysk("Podest brzeg", (sx, y0 + 0.12, sz), 9.8, 0.24, "tusz", kol=False))
    g = "Polanka/Skrzynia"
    w.append(_c("Skrzynia", "Block", (sx, y0 + 1.6, sz), (4.2, 2.4, 3.0), "drewno", g=g))
    w.append(_c("Skrzynia tusz", "Block", (sx, y0 + 1.6, sz - 0.08), (4.45, 2.6, 3.0), "tusz", kol=False, g=g))
    w.append(_c("Wieko", "Block", (sx, y0 + 3.4, sz), (4.4, 1.2, 3.2), "drewno_jasne", g=g))
    for i, dx in enumerate((-1.3, 1.3)):
        w.append(_c("Okucie %d" % (i + 1), "Block", (sx + dx, y0 + 1.6, sz), (0.35, 2.5, 3.12), "zloto", kol=False, g=g))
    w.append(_c("Zamek", "Block", (sx, y0 + 2.75, sz + 1.62), (0.8, 0.9, 0.2), "zloto", kol=False, g=g))
    w.append(_c("Zamek klejnot", "Block", (sx, y0 + 2.75, sz + 1.74), (0.34, 0.34, 0.08), "neon", r=(0, 0, 45), m="Neon", kol=False, g=g))
    # kryształy wokół skrzyni
    for i, (dx, dz, h) in enumerate(((-4.2, -1.5, 2.6), (-3.5, -2.8, 1.6), (4.0, -1.8, 2.2), (3.4, -3.0, 1.4))):
        w.append(_c("Kryształ %d" % (i + 1), "Block", (sx + dx, y0 + h / 2 + 0.3, sz + dz), (0.8, h, 0.8), "fiolet",
                    r=(0, 45, 12 if dx > 0 else -12), m="Neon", kol=False))
    # Kamień Powrotu polanki (wygląd jak w lesie: głaz, wierzch, mech, zielony romb od strony gracza)
    kx, kz = x0 + 10, z0 + 9
    g = "Polanka/KamienPowrotu"
    w.append(_c("Głaz", "Block", (kx, y0 + 1.2, kz), (3.6, 2.6, 3.0), "kamien", r=(0, -20, 0), g=g))
    w.append(_c("Głaz wierzch", "Block", (kx, y0 + 2.65, kz), (3.1, 0.5, 2.6), "kamien_jasny", r=(0, -20, 0), g=g))
    w.append(_c("Mech", "Block", (kx - 0.3, y0 + 2.95, kz), (1.8, 0.2, 1.5), "trawa_jasna", r=(0, 15, 0), kol=False, g=g))
    w.append(_c("Romb", "Block", (kx - 1.75, y0 + 1.5, kz + 0.4), (0.1, 1.0, 1.0), "neon", r=(45, -20, 0), m="Neon", kol=False, g=g))
    # drzewa, grzyby, kwiatki, lampiony
    for i, (dx, dz, h, k) in enumerate(((-13, -8, 6, 7), (14, -6, 5, 6), (-12, 9, 5, 5.5), (6, -16, 4.5, 5))):
        w += _drzewo("Drzewo %d" % (i + 1), x0 + dx, z0 + dz, y0, h, k)
    for i, (dx, dz, wys, kap) in enumerate(((-6, 3, 1.4, 2.2), (-7.3, 4.6, 0.9, 1.5), (8, 2, 1.2, 1.9), (4.6, 14, 0.9, 1.4))):
        w += _grzyb("Grzyb %d" % (i + 1), x0 + dx, z0 + dz, y0, wys, kap)
    for i, (dx, dz, kolor) in enumerate(((-3, 7, "roz"), (3.5, 5, "krem"), (-9, -2, "roz"), (11, 3, "zolty"),
                                         (-2.5, -15, "krem"), (9.5, -10, "roz"), (-15, 1, "krem"), (15, 0, "roz"))):
        w += _kwiatek("Kwiatek %d" % (i + 1), x0 + dx, z0 + dz, y0, kolor)
    for i, (dx, dz) in enumerate(((-3.5, -6.5), (3.5, -6.5))):
        w += _lampion("Lampion %d" % (i + 1), x0 + dx, z0 + dz, y0)
    # niewidzialny płotek dookoła (przed spadnięciem; ratunek i tak przenosi na polankę)
    n = 16
    for i in range(n):
        a = 2 * math.pi * i / n
        w.append(_c("Płotek %d" % (i + 1), "Block", (x0 + (PROMIEN + 0.3) * math.cos(a), y0 + 4, z0 + (PROMIEN + 0.3) * math.sin(a)),
                    (1, 8, 2 * (PROMIEN + 0.3) * math.tan(math.pi / n) + 0.4), "krem",
                    r=(0, -math.degrees(a), 0), prz=1.0, g="Polanka/Plotek"))
    return w


# ------------------------------------------------------------------------------------------------- Luau
_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _luau(v, wciecie=1):
    if v is None:
        return "nil"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return ("%d" % v) if float(v) == int(v) else repr(float(v))
    if isinstance(v, str):
        return json.dumps(v, ensure_ascii=False)
    tab = "\t" * wciecie
    if isinstance(v, (list, tuple)):
        czesci = [_luau(x, wciecie + 1) for x in v]
    else:
        czesci = ["%s = %s" % (k if _IDENT.match(k) else "[%s]" % json.dumps(k), _luau(x, wciecie + 1))
                  for k, x in v.items()]
    jedna = "{ " + ", ".join(czesci) + " }" if czesci else "{}"
    if len(jedna) <= 110:
        return jedna
    return "{\n" + "".join(tab + c + ",\n" for c in czesci) + "\t" * (wciecie - 1) + "}"


def luau_tekst(D):
    return ("--[[\n\tDaneSekretu — WYGENEROWANE przez swiat/sekret_lasu/dane.py (mapa swiat/las_pas/krotki/czesci.json,\n"
            "\tswiat/bizuteria/ustawienia.json). NIE EDYTUJ RĘCZNIE: zmień dane.py i uruchom python -B swiat/sekret_lasu/dane.py.\n]]\n"
            'if not game:GetService("RunService"):IsStudio() then\n\treturn {}\nend\n\nreturn ' + _luau(D) + "\n")


def aktualny():
    D = dane()
    p = os.path.join(ZRODLA, PLIK_LUAU)
    if not os.path.isfile(p):
        return False, D
    with open(p, encoding="utf-8") as f:
        return f.read() == luau_tekst(D), D


def main(argv):
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    try:
        if "--sprawdz" in argv:
            ok, D = aktualny()
            print("DaneSekretu.luau: %s (skrót %s)" % ("aktualny" if ok else "NIEAKTUALNY", D["skrot"]))
            return 0 if ok else 1
        if "--plan" in argv:
            P = punkty()
            for k, v in P.items():
                print("  %-14s %s" % (k, v))
            print("  części: kamyk %d, polanka %d" % (len(czesci_kamyka()), len(czesci_polanki())))
            return 0
        D = dane()
        os.makedirs(ZRODLA, exist_ok=True)
        with open(os.path.join(ZRODLA, PLIK_LUAU), "w", encoding="utf-8", newline="\n") as f:
            f.write(luau_tekst(D))
        print("zapisano swiat/sekret_lasu/zrodla/%s (skrót %s)" % (PLIK_LUAU, D["skrot"]))
        return 0
    except BladDanych as e:
        print("BŁĄD DANYCH: %s" % e)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
