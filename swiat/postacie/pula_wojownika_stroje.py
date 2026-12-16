#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ZBROJE I HEŁMY WOJOWNIKA NA KOTACH RAS W ŚWIECIE (D-207 etap 3, część 2) i KONTROLA KOCICH NAKRYĆ GŁOWY (etap 4).
Status: propozycja (plan swiat/postacie/KOTY_KLAS_PLAN.md), liczby i nazwy angielskie robocze.

Skąd bryły: pięć zestawów zbroi z pula_wojownika.py (hełm, zbroja, pas, rękawice, buty — modele z Blendera na
Kocie-Magu). Koty ras w świecie (koty_wg_rzutow.py, kot_demon.wg_rzutow — wzory ReplicatedStorage.KotyRasSwiat)
mają ten sam szkielet, ale grubsze ciało (koszulka, spodenki) i wyższą głowę (sześcian 1,7 × 1,5 × 1,5). Każdą bryłę
przenosimy więc z klocka kości Kota-Maga na klocek kości kota rasy: liniowo w każdej osi (najszerszy kot z 7 ras,
plus ZAPAS), bez zmiany obrotu. Tak samo jak w module strojów kota Pawła (src/shared/StrojeKota.luau):
  - bryły przypięte do kości kota (hełm — do Head, nie do HatPivot: w świecie hełm nie spada w upadku);
  - osłony uszu robi gra SAMA z prawdziwych uszu rasy (pole „uszy”: kopie brył ucha o 16% większe, w kolorze osłon
    z Blendera) — osłony z Blendera były na uszy Kota-Maga, a uszy elfa, goblina i mrocznego elfa są inne;
  - „ukrywa” — wzorce nazw brył głowy chowanych pod hełmem (włosy);
  - nowe pole „zakrywa” — kości, których bryły ciała rasy chowa powłoka (w Blenderze powłoka zdejmuje futro kości).
Wynik: blok danych między znacznikami w swiat/stroje_proba/zrodla/StrojeKotaWojownika.luau (wpisy w formacie
StrojeKota: c(kość, kształt, rozmiar, poz, kolor, obrót) + 7. pole materiału; walec o trzech wymiarach = eliptyczny).

Kontrola przenikania (bez Studio, numpy): ciało każdej z 7 ras w pozie spoczynku i w klipach ruchu w świecie (idle,
chod, bieg, skok, spadanie — co druga klatka) z założonym zestawem albo nakryciem głowy. Miara jak przy broni
(kot_walka.kontrola, próg 0,06 studa), ale dla stroju: widoczna bryła ciała „przebija” strój, gdy ma punkty i w środku
stroju, i poza nim — wynik = min(głębokość w środku, wysunięcie na zewnątrz). Ta sama kość (w tym uszy i włosy pod
nakryciem głowy): w spoczynku (bryły są przyspawane, więc ruch nic nie zmienia); inna kość (ramię w pachę zbroi, udo pod
spódnicą, ogon): w ruchu, jeśli przebicie rośnie o więcej niż próg ponad spoczynek.

    python -B swiat/postacie/pula_wojownika_stroje.py                 # zapisuje blok danych w module Luau
    python -B swiat/postacie/pula_wojownika_stroje.py --sprawdz       # moduł aktualny + przenikanie w spoczynku (kod 1)
    python -B swiat/postacie/pula_wojownika_stroje.py --przenikanie [--klipy] [--md] [zestaw|id ...]
                                                                      # tabela: 7 ras × zestawy Wojownika i nakrycia głowy
    python -B swiat/postacie/pula_wojownika_stroje.py --uszy          # ile osłon uszu widać nad nakryciem (%, 7 ras)
Ruch (--klipy) jest informacyjny: sztywne bryły na animowanym ciele zawsze gdzieś się muskają (ogon o rękawice, udo
o spódnicę w biegu) — miarą jest poziom zaakceptowanych zestawów Maga i Zwiadowcy (2.12: najwyżej 0,15–0,16 studa,
głównie ogon), a nie zero.
"""
import copy
import json
import math
import os
import re
import sys

import numpy as np

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if __package__ in (None, ""):
    sys.path.insert(0, REPO)
sys.dont_write_bytecode = True

from swiat.postacie import kot_demon as KD  # noqa: E402
from swiat.postacie import koty_wg_rzutow as KR  # noqa: E402
from swiat.postacie import pula_wojownika as PW  # noqa: E402
from swiat.postacie.biblioteka.postac import macierz_obrotu, mnoz  # noqa: E402
from swiat.postacie.ekwipunek import ubierz  # noqa: E402

KM = PW.KM
MODUL = os.path.join(REPO, "swiat", "stroje_proba", "zrodla", "StrojeKotaWojownika.luau")
MODUL_PAWLA = os.path.join(REPO, "src", "shared", "StrojeKota.luau")
POCZ = "-- @dane-wojownika"
KON = "-- @/dane-wojownika"
RZECZY = ("helm", "zbroja", "pas", "rekawice", "buty")
SLOT = {"helm": "Helmet", "zbroja": "Chest", "pas": "Belt", "rekawice": "Gloves", "buty": "Boots"}
# kolejność zestawów = poziom miecza zestawu u kowala (bronie_klas_sklep.py: Lv 1 / 3 / 5 / 7 / 10)
ZESTAWY = ("podworkowy", "targowy", "kuchenny", "mleczarz", "giermek")
RASY = tuple(KR.KOLEJNOSC) + ("demon",)
TAG = "§"
ZAPAS = 0.02            # dodatkowy luz stroju ponad najszerszego kota rasy (stud, na stronę)
PROG = 0.06             # próg przenikania (jak kot_walka.kontrola)
KROK = 0.07             # gęstość punktów brył ciała
KLIPY = ("idle", "chod", "bieg", "skok", "spadanie")
# cechy rasy, które StrojeKota celowo zostawia nad nakryciem („rogi i aureola zostają”) — liczone osobno, nie błąd
ZAMIERZONE = ("^Rog", "^Aureola")
KOSCI_STROJU = ("Head", "UpperTorso", "LowerTorso", "LeftUpperArm", "RightUpperArm", "LeftLowerArm", "RightLowerArm",
                "LeftHand", "RightHand", "LeftUpperLeg", "RightUpperLeg", "LeftLowerLeg", "RightLowerLeg", "LeftFoot",
                "RightFoot")
NOSNE = {"HatPivot": "Head", "StaffPivot": "RightHand"}
MATERIAL = {"metal": "Metal", "swiecacy": "Neon", "poswiata": "Glass"}
# włosy pod hełmem Wojownika: wszystkie pasma (hełm ma osłony policzków i kark — inaczej pasma elfów wychodzą bokiem)
WLOSY_HELMU = ("^Wlosy", "^Kucyk", "^Kok", "^Sznurek", "^Irokez", "^Grzywka", "^Kosmyk", "^Pasmo")
# nazwy w grze (EN, propozycja agenta — jak nazwy Lasu, pytanie 120) i nazwy zestawów
NAZWY_EN = {
    "podworkowy": ("Backyard", {"helm": "Soup Pot Helmet", "zbroja": "Washboard Breastplate", "pas": "Twine Belt",
                                "rekawice": "Holey Sock Gloves", "buty": "Grandpa's Wellies"}),
    "targowy": ("Market", {"helm": "Battle Colander", "zbroja": "Bottle Cap Mail", "pas": "Harness Belt",
                           "rekawice": "Gardening Gloves", "buty": "Horseshoe Clogs"}),
    "kuchenny": ("Kitchen", {"helm": "Bucket Helmet", "zbroja": "Frying Pan Breastplate", "pas": "Well Chain Belt",
                             "rekawice": "Chain Mittens", "buty": "Armored Slippers"}),
    "mleczarz": ("Milkman", {"helm": "Milk Churn Helmet", "zbroja": "Granny's Gambeson", "pas": "Pan Buckle Belt",
                             "rekawice": "Fencing Gloves", "buty": "Milkman Boots"}),
    "giermek": ("Squire", {"helm": "Squire Helmet", "zbroja": "Squire Cuirass", "pas": "Squire Belt",
                           "rekawice": "Squire Gloves", "buty": "Squire Boots"}),
}


# ------------------------------------------------------------------------------------------------ bryły z Blendera
def _ciemniej(hexa, f=0.8):
    return "".join("%02X" % int(round(int(hexa[i:i + 2], 16) * f)) for i in (0, 2, 4))


def bryly_kotmag(prz):
    """Bryły przedmiotu na Kocie-Magu: [{k, n, kosc, p (względem środka klocka kości), r, s, c, m}] + osłony uszu
    z Blendera (kolor) osobno. Hełm (akcesorium na HatAttachment z korektą kota) przeliczony na kość Head."""
    prz = copy.deepcopy(prz)
    for s in prz.segmenty:
        for c in s["akc"].czesci:
            c["n"] = TAG + c["n"]
    p = ubierz(PW.cialo(), [prz], korekty=PW.KOREKTY_CHWYTU)
    d = p.json()
    staw = {k["n"]: k["staw"] for k in d["kosci"]}
    zrodla = [c for c in d["czesci"] if c["n"].startswith(TAG)]
    for a in d["akcesoria"]:
        zrodla += [c for c in a["czesci"] if c["n"].startswith(TAG)]
    wynik, oslony = [], []
    for c in zrodla:
        kosc = NOSNE.get(c["kosc"], c["kosc"])
        sr = [staw[kosc][i] + p.kosci[kosc]["srodek"][i] for i in range(3)]
        b = {"k": c["k"], "n": c["n"][1:], "kosc": kosc, "p": [c["p"][i] - sr[i] for i in range(3)],
             "r": list(c["r"]), "s": list(c["s"]), "c": c["c"], "m": c["m"]}
        (oslony if b["n"].startswith("Oslona ucha") else wynik).append(b)
    return wynik, oslony


# ------------------------------------------------------------------------------------------------ klocki kości
def _naroza(b):
    R = macierz_obrotu(*b["r"])
    h = [v / 2.0 for v in b["s"]]
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                v = (sx * h[0], sy * h[1], sz * h[2])
                yield [b["p"][i] + sum(R[i][j] * v[j] for j in range(3)) for i in range(3)]


def _pudla_ciala(p):
    """{kość: (lo, hi)} brył ciała względem środka klocka kości; głowa — tylko sześcian „Glowa” (rysy, wąsy, uszy
    i włosy ocenia kontrola przenikania)."""
    d = p.json()
    staw = {k["n"]: k["staw"] for k in d["kosci"]}
    wynik = {}
    for c in d["czesci"]:
        k = c["kosc"]
        if k not in KOSCI_STROJU or (k == "Head" and c["n"] != "Glowa"):
            continue
        sr = [staw[k][i] + p.kosci[k]["srodek"][i] for i in range(3)]
        b = dict(c, p=[c["p"][i] - sr[i] for i in range(3)])
        lo, hi = wynik.setdefault(k, ([9.0] * 3, [-9.0] * 3))
        for q in _naroza(b):
            for i in range(3):
                lo[i], hi[i] = min(lo[i], q[i]), max(hi[i], q[i])
    return wynik


_PUDLA = None


def pudla():
    """{kość: (środek Kota-Maga, połowa Kota-Maga, środek ras, połowa ras + ZAPAS)} — przekształcenie klocków."""
    global _PUDLA
    if _PUDLA is None:
        km = _pudla_ciala(PW.cialo())
        rasy = {}
        for r in RASY:
            for k, (lo, hi) in _pudla_ciala(cialo_rasy(r)).items():
                a, b = rasy.setdefault(k, ([9.0] * 3, [-9.0] * 3))
                for i in range(3):
                    a[i], b[i] = min(a[i], lo[i]), max(b[i], hi[i])
        _PUDLA = {}
        for k in km:
            (l1, h1), (l2, h2) = km[k], rasy[k]
            _PUDLA[k] = ([(l1[i] + h1[i]) / 2 for i in range(3)], [(h1[i] - l1[i]) / 2 for i in range(3)],
                         [(l2[i] + h2[i]) / 2 for i in range(3)], [(h2[i] - l2[i]) / 2 + ZAPAS for i in range(3)])
    return _PUDLA


def dopasuj(b):
    """Bryła z klocka kości Kota-Maga na klocek kości kotów ras (liniowo w osiach kości, obrót bez zmian)."""
    cK, hK, cR, hR = pudla()[b["kosc"]]
    k = [hR[i] / hK[i] for i in range(3)]
    p = [cR[i] + (b["p"][i] - cK[i]) * k[i] for i in range(3)]
    R = macierz_obrotu(*b["r"])
    pion = None
    if b["kosc"] == "Head":
        # głowa rasy jest wyższa o 0,2 przy tym samym spodzie: to, co nad czubkiem głowy Kota-Maga (kopuła, garnek,
        # pióro), tylko idzie w górę — nie rozciąga się, żeby hełm nie urósł nad uszy; niżej (obręcz, policzki)
        # skala jak reszta klocka
        gora_k = cK[1] + hK[1]

        def f(y):
            return cR[1] + (y - cK[1]) * k[1] if y <= gora_k else cR[1] + hR[1] + (y - gora_k)
        y0, y1 = b["p"][1] - b["s"][1] / 2, b["p"][1] + b["s"][1] / 2
        if b["k"] in ("blok", "walec") and R[1][1] > 0.9999 and y0 < gora_k < y1:
            # bryła stojąca pionowo przez czubek głowy (pas hełmu od brzegu nad oczami w górę): dół rośnie z głową,
            # góra tylko się przesuwa — brzeg zostaje nad oczami, a pas dalej styka się z warstwami nad nim
            pion = (f(y0) + f(y1)) / 2, f(y1) - f(y0)
        elif b["p"][1] > gora_k:
            k[1] = 1.0
            p[1] = f(b["p"][1])
    s = [b["s"][j] * math.sqrt(sum((k[i] * R[i][j]) ** 2 for i in range(3))) for j in range(3)]
    if pion is not None:
        p[1], s[1] = pion
    return dict(b, p=p, s=s)


# ------------------------------------------------------------------------------------------------ przedmioty gry
_CIALA = {}


def cialo_rasy(rasa):
    if rasa not in _CIALA:
        _CIALA[rasa] = KD.wg_rzutow() if rasa == "demon" else KR.zbuduj_kota(rasa)
    return _CIALA[rasa]


def przedmioty_gry():
    """[(id, zestaw, rzecz, wpis)] — wpis: {nazwa, nazwa_pl, slot, zestaw, uszy, ukrywa, zakrywa, bryly (biblioteka,
    względem środka klocka kości)} — w kolejności zestawów (poziom) i rzeczy."""
    wynik = []
    for z in ZESTAWY:
        prz = {x.id.rsplit("_", 1)[1]: x for x in PW.przedmioty(z)}
        for r in RZECZY:
            x = prz[r]
            bryly, oslony = bryly_kotmag(x)
            wpis = {"nazwa": NAZWY_EN[z][1][r], "nazwa_pl": x.nazwa, "slot": SLOT[r], "zestaw": z,
                    "bryly": [dopasuj(b) for b in bryly], "uszy": None, "ukrywa": None,
                    "zakrywa": sorted({s["kosc"] for s in x.segmenty if s["kosc"] and s["zakrywa"]})}
            if r == "helm":
                kol = oslony[0]["c"] if oslony else bryly[0]["c"]
                wpis["uszy"] = {"kolor": kol, "srodek": _ciemniej(kol)}
                wpis["ukrywa"] = list(WLOSY_HELMU)
            wynik.append((x.id, z, r, wpis))
    return wynik


# ------------------------------------------------------------------------------------------------ katalog kowala
KATALOG = os.path.join(TU, "pula_wojownika_sklep.json")
IKONY = os.path.join(TU, "ikony_pula_wojownika.json")
IKONY_2D = os.path.join(REPO, "assets", "processed", "IkonyWojownikaLas", "obrazy.json")
KATALOG_SKLEPU = os.path.join(TU, "sklep_przedmioty.json")
POZIOM = {"podworkowy": 1, "targowy": 3, "kuchenny": 5, "mleczarz": 7, "giermek": 10}   # jak miecze zestawów
MNOZNIK_CENY = {1: 1.0, 3: 2.2, 5: 3.4, 7: 4.6, 10: 6.5}
CENA_SLOTU = {"Helmet": 60, "Chest": 90, "Gloves": 45, "Belt": 40, "Boots": 45}     # jak zestawy Lasu


def liczby(slot, n):
    """(baza +0, krok) — przepis slotu Wojownika z katalogu sklepu (rycerz_*: hełm Pancerz + Kondycja, zbroja Pancerz,
    pas Kondycja, rękawice Siła, buty Zręczność), n = numer zestawu 1…5 — jak zestawy_sklep.liczby."""
    pol = int(math.ceil(n / 2.0))
    return {
        "Helmet": ({"pancerz": pol, "Constitution": n}, {"Constitution": 1}),
        "Chest": ({"pancerz": n + 1}, {"pancerz": 3}),
        "Gloves": ({"Strength": n}, {"Strength": 1}),
        "Belt": ({"Constitution": n}, {"Constitution": 1}),
        "Boots": ({"Dexterity": n}, {"Dexterity": 1}),
    }[slot]


def _json(sciezka):
    with open(sciezka, encoding="utf-8") as f:
        return json.load(f)


def katalog():
    """Zbroje Wojownika jako przedmioty gry (czwarty katalog obok sklep_przedmioty, bronie_klas_sklep i zestawy_sklep —
    te same pola wpisu co zestawy_sklep.json). LICZBY ROBOCZE: poziom jak miecz zestawu (Lv 1/3/5/7/10), cena slotu
    zestawów Lasu × mnożnik poziomu, statystyki z przepisu slotu Wojownika. Ikona 2D (render z Blendera) wgrana do
    Roblox i zatwierdzona -> pole ikona_roblox (rejestr ikony_pula_wojownika.json)."""
    KS = _json(KATALOG_SKLEPU)
    nr = {x["id"]: x["nr"] for x in KS["stopnie"]}
    staty = {x[0] for x in KS["statystyki"]}
    ikony = _json(IKONY).get("ikony", {}) if os.path.isfile(IKONY) else {}
    # 14.12.2026 (Paweł, playtest #24): w grze są ikony 2D wycięte z jego arkuszy (rejestr obrazy.json, pole obraz) —
    # mają pierwszeństwo przed renderami z ikony_pula_wojownika.json (16.12: generator już ich nie cofa)
    ikony_2d = _json(IKONY_2D).get("obrazy", {}) if os.path.isfile(IKONY_2D) else {}
    from swiat.postacie import rzadkie_sety as RS
    przedmioty = []
    for pid, z, r, w in przedmioty_gry():
        n = ZESTAWY.index(z) + 1
        baza, krok = liczby(w["slot"], n)
        for k in list(baza) + list(krok):
            if k not in staty:
                raise ValueError("%s: nieznana statystyka %s" % (pid, k))
        ik = ikony.get(pid, {})
        wpis = {
            "id": pid, "nazwa": w["nazwa_pl"],
            "opis": "zbroja Wojownika puli Lv 1-10 (D-207 etap 3): zestaw %s z arkusza Pawła, bryły na kota "
                    "w swiat/stroje_proba/zrodla/StrojeKotaWojownika.luau" % z,
            "klasa": "wojownik", "stopien": "las", "nr_stopnia": nr["las"], "slot": w["slot"], "sprzedawany": True,
            "cena": int(5 * math.floor(CENA_SLOTU[w["slot"]] * MNOZNIK_CENY[POZIOM[z]] / 5.0 + 0.5)),
            "poziom": POZIOM[z], "podstawowy": False, "waga": 1, "baza": baza, "krok": krok, "kategoria": "Armor",
            "cialo": "kot", "klasy": ["wojownik"], "czesc_od": None, "ukrywa": [], "zestaw": z, "czesci": [],
            "ikona": "swiat/postacie/wynik/pula_wojownika_%s/ekwipunek/ikony/%s_ikona.png" % (z, pid),
            "pula": "Lv 1-10", "stroj_kota": pid, "nazwa_en": w["nazwa"],
        }
        if RS.rzadki_zestaw(z):
            wpis["rzadkosc"] = RS.RZADKOSC   # D-285 (Karol 16.12.2026): zestaw Giermka to Rare Wojownika w Lesie
        ik2 = ikony_2d.get(pid, {})
        if ik2.get("obraz") and ik2.get("moderacja") not in ("Rejected", "Declined"):   # w grze także „Reviewing” z 14.12
            wpis["ikona_roblox"] = "rbxassetid://%s" % ik2["obraz"]
        elif ik.get("obraz") and ik.get("moderacja") == "Approved":
            wpis["ikona_roblox"] = "rbxassetid://%s" % ik["obraz"]
        przedmioty.append(wpis)
    for slot in CENA_SLOTU:
        wl = sorted((x for x in przedmioty if x["slot"] == slot), key=lambda x: x["poziom"])
        for a, b in zip(wl, wl[1:]):
            if not (b["poziom"] > a["poziom"] and b["cena"] > a["cena"]
                    and sum(b["baza"].values()) > sum(a["baza"].values())):
                raise ValueError("%s -> %s: poziom, cena i statystyki mają rosnąć" % (a["id"], b["id"]))
    return {"opis": "Zbroje Wojownika (pula Lv 1-10, 5 zestawów z arkuszy Pawła) jako przedmioty gry — czwarty katalog "
                    "w formacie zestawy_sklep.json, czytany przez kowala i przymierzalnię. WYGENEROWANE przez "
                    "swiat/postacie/pula_wojownika_stroje.py — nie edytować ręcznie. Status: propozycja (D-207), "
                    "LICZBY ROBOCZE.",
            "status": "propozycja", "wersja": 1, "modul_strojow": "swiat/stroje_proba/zrodla/StrojeKotaWojownika.luau",
            "przedmioty": przedmioty}


def tekst_katalogu():
    return json.dumps(katalog(), ensure_ascii=False, indent=1) + "\n"


# ------------------------------------------------------------------------------------------------ zapis Luau
Y180 = ((-1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, -1.0))


def _katy_xyz(R):
    """R = Rx(a)·Ry(b)·Rz(c) (CFrame.Angles) -> (a, b, c) w stopniach."""
    sb = max(-1.0, min(1.0, R[0][2]))
    b = math.asin(sb)
    if abs(sb) < 0.99999:
        a = math.atan2(-R[1][2], R[2][2])
        c = math.atan2(-R[0][1], R[0][0])
    else:
        a = math.atan2(R[2][1], R[1][1])
        c = 0.0
    return [math.degrees(v) for v in (a, b, c)]


def _l(v, n=3):
    t = []
    for x in v:
        x = round(float(x), n)
        t.append("0" if x == 0 else ("%.*f" % (n, x)).rstrip("0").rstrip("."))
    return "{ " + ", ".join(t) + " }"


def spec_roblox(b):
    """Bryła biblioteki (względem środka klocka) -> (kość, kształt, rozmiar, poz, kolor, obrót, materiał) w układzie
    kości Roblox (przód −Z, prawa +X): położenie (−x, y, −z), obrót Y180·R (jak roblox_klocki.rig)."""
    R = mnoz(Y180, macierz_obrotu(*b["r"]))
    if b["k"] != "klin":                  # blok, walec i kula są symetryczne względem obrotu o 180° wokół własnej osi Y
        R = mnoz(R, Y180)
    sx, sy, sz = b["s"]
    if b["k"] == "walec":
        roz = [(sx + sz) / 2.0, sy] if abs(sx - sz) <= 0.06 * max(sx, sz) else [sx, sy, sz]
    elif b["k"] in ("blok", "klin", "kula"):
        roz = [sx, sy, sz]
    else:
        raise ValueError("%s: kształt %s spoza blok/klin/kula/walec" % (b["n"], b["k"]))
    o = _katy_xyz(R)
    return (b["kosc"], b["k"], roz, [-b["p"][0], b["p"][1], -b["p"][2]], b["c"],
            o if max(abs(v) for v in o) > 0.05 else None, MATERIAL.get(b["m"]))


def tekst_danych():
    w = [POCZ + " (WYGENEROWANE: swiat/postacie/pula_wojownika_stroje.py — nie edytować ręcznie)"]
    zestawy = {}
    for pid, z, r, wpis in przedmioty_gry():
        zestawy.setdefault(z, []).append(pid)
        pola = ['nazwa = "%s"' % wpis["nazwa"], 'nazwa_pl = "%s"' % wpis["nazwa_pl"], 'slot = "%s"' % wpis["slot"],
                'klasa = "wojownik"', 'zestaw = "%s"' % z]
        if wpis["uszy"]:
            pola.append('uszy = { kolor = "%s", srodek = "%s" }' % (wpis["uszy"]["kolor"], wpis["uszy"]["srodek"]))
        if wpis["ukrywa"]:
            pola.append("ukrywa = WLOSY_HELMU")
        if wpis["zakrywa"]:
            pola.append("zakrywa = { %s }" % ", ".join('"%s"' % k for k in wpis["zakrywa"]))
        w.append("P.%s = { %s, czesci = {" % (pid, ", ".join(pola)))
        for b in wpis["bryly"]:
            kosc, ks, roz, poz, kol, ob, mat = spec_roblox(b)
            arg = ['"%s"' % kosc, '"%s"' % ks, _l(roz), _l(poz), '"%s"' % kol]
            if ob or mat:
                arg.append(_l(ob, 2) if ob else "nil")
            if mat:
                arg.append('"%s"' % mat)
            w.append("\tc(%s), -- %s" % (", ".join(arg), b["n"]))
        w.append("} }")
    w.append("S.zestawyWojownika = {")
    for z in ZESTAWY:
        w.append('\t%s = { %s },' % (z, ", ".join('"%s"' % x for x in zestawy[z])))
    w.append("}")
    w.append("S.nazwyZestawow = { %s }" % ", ".join('%s = "%s"' % (z, NAZWY_EN[z][0]) for z in ZESTAWY))
    w.append(KON)
    return "\n".join(w)


def _czytaj(sciezka):
    with open(sciezka, encoding="utf-8") as f:
        return f.read()


def zapisz(sprawdz=False):
    """Blok danych modułu Luau i katalog kowala; sprawdz=True — tylko czy pliki są aktualne."""
    tekst = _czytaj(MODUL)
    i, j = tekst.index(POCZ), tekst.index(KON)
    nowy = tekst[:i] + tekst_danych() + tekst[j + len(KON):]
    kat = tekst_katalogu()
    stary_kat = _czytaj(KATALOG) if os.path.isfile(KATALOG) else ""
    if sprawdz:
        return nowy == tekst and kat == stary_kat
    for sciezka, t, stary in ((MODUL, nowy, tekst), (KATALOG, kat, stary_kat)):
        if t != stary:
            with open(sciezka, "w", encoding="utf-8", newline=chr(10)) as f:
                f.write(t)
    return True


# ------------------------------------------------------------------------------------------------ moduły Luau -> dane
def _luau_dane(sciezka, koniec):
    """Część danych modułu strojów (do znacznika `koniec`) wykonana interpreterem tools/walka/luau_mini.py."""
    sys.path.insert(0, os.path.join(REPO, "tools", "walka"))
    import luau_mini as L
    src = _czytaj(sciezka)
    src = src.replace("local function lacz(...)\n\tlocal w = {}\n\tfor _, lista in ipairs({ ... }) do",
                      "local function lacz(a1, a2, a3, a4, a5, a6)\n\tlocal w = {}\n\tfor _, lista in ipairs({ a1 or {}, "
                      "a2 or {}, a3 or {}, a4 or {}, a5 or {}, a6 or {} }) do")
    src = re.sub(r"^if not game:GetService\(\"RunService\"\):IsStudio\(\) then.*?^end\n", "", src, count=1,
                 flags=re.S | re.M)
    src = "local ipairs = pairs\n" + src[:src.index(koniec)] + "\nreturn S\n"
    return L.z_luau(L.Interpreter().wykonaj(src, os.path.basename(sciezka))[0])


def _kolor(k, K):
    return k if re.match(r"^[0-9A-Fa-f]{6}$", str(k)) else K.get(k, k)


def kolory_pawla():
    """Tabela K modułu StrojeKota (nazwy kolorów osłon uszu, np. „zielen”)."""
    tekst = _czytaj(MODUL_PAWLA)
    blok = tekst[tekst.index("local K = {"):]
    blok = blok[:blok.index("}")]
    return dict(re.findall(r'(\w+) = "([0-9A-Fa-f]{6})"', blok))


def nakrycia_glowy():
    """{id: wpis} — nakrycia głowy na kocie: moduł Pawła z poprawkami z naszego modułu (S.poprawki) i hełmy Wojownika
    (bryły w formacie StrojeKota, układ kości Roblox)."""
    pawel = _luau_dane(MODUL_PAWLA, 'local FOLDER = "StrojKota"')["przedmioty"]
    K = kolory_pawla()
    for d in pawel.values():
        if d.get("uszy"):
            d["uszy"] = {k: _kolor(v, K) for k, v in d["uszy"].items()}
    nasz = _luau_dane(MODUL, "-- @budowa")
    wynik = {}
    for pid, d in pawel.items():
        if d.get("slot") == "Helmet":
            wynik[pid] = dict(d, zrodlo="StrojeKota")
    for pid, w in (nasz.get("ukrywaDodatkowo") or {}).items():
        if pid in wynik:
            wynik[pid]["ukrywa"] = list(wynik[pid].get("ukrywa") or []) + list(w)
            wynik[pid]["zrodlo"] = "StrojeKota + ukrywaDodatkowo"
    for pid, d in (nasz.get("poprawki") or {}).items():
        wynik[pid] = dict(d, zrodlo="poprawka")
    return wynik, nasz


def _rot_xyz(o):
    a, b, c = (math.radians(v) for v in o)
    Rx = ((1, 0, 0), (0, math.cos(a), -math.sin(a)), (0, math.sin(a), math.cos(a)))
    Ry = ((math.cos(b), 0, math.sin(b)), (0, 1, 0), (-math.sin(b), 0, math.cos(b)))
    Rz = ((math.cos(c), -math.sin(c), 0), (math.sin(c), math.cos(c), 0), (0, 0, 1))
    return mnoz(mnoz(Rx, Ry), Rz)


def bryly_ze_spec(czesci):
    """Wpisy c(...) modułu (układ kości Roblox, „P:” = obie strony) -> bryły biblioteki względem środka klocka."""
    wynik = []
    for c in czesci:
        kosc = c["kosc"]
        strony = [(kosc, 1)]
        if kosc.startswith("P:"):
            strony = [("Head", 1), ("Head", -1)] if kosc == "P:Head" else \
                [("Right" + kosc[2:], 1), ("Left" + kosc[2:], -1)]
        for k, zn in strony:
            o = list(c.get("obrot") or [0, 0, 0])
            o = [o[0], o[1] * zn, o[2] * zn]
            R = mnoz(Y180, _rot_xyz(o))                       # z układu Roblox z powrotem do biblioteki
            r = list(c["rozmiar"])
            s = [r[0], r[1], r[0]] if c["ksztalt"] == "walec" and len(r) == 2 else r
            poz = c["poz"]
            wynik.append({"k": c["ksztalt"], "n": "c%02d%s" % (len(wynik) + 1, "L" if zn < 0 else ""), "kosc": k,
                          "R": R, "s": s, "p": [-poz[0] * zn, poz[1], -poz[2]], "c": c["kolor"],
                          "m": "metal" if c.get("mat") == "Metal" else "matowy"})
    return wynik


# ------------------------------------------------------------------------------------------------ podgląd w Blenderze
def postac_w_stroju(rasa, wpisy, id_, nazwa):
    """Kot rasy (biblioteka postaci) ubrany tak jak w grze: bryły stroju na kościach, osłony uszu = kopie uszu rasy
    ×1,16 w kolorze nakrycia (prawdziwe uszy i kępki schowane), włosy z „ukrywa” i bryły kości z „zakrywa”
    schowane. Do planszy w Blenderze (biblioteka/podglad_postaci.py) i do panelu."""
    from swiat.postacie.biblioteka.postac import katy_z_macierzy
    p = copy.deepcopy(cialo_rasy(rasa))
    p.id, p.nazwa = id_, nazwa
    uszy = next((w["uszy"] for w in wpisy if w.get("uszy")), None)
    ukrywa = [x for w in wpisy for x in (w.get("ukrywa") or ())]
    zakrywa = {x for w in wpisy for x in (w.get("zakrywa") or ())}
    nowe = []
    for ucho in ("LeftEar", "RightEar"):
        cz = [c for c in p.czesci if c["kosc"] == ucho and "kepka" not in c["n"].lower()]
        if not (uszy and cz):
            continue
        pk = [q for c in cz for q in _naroza(c)]
        sr = [(min(q[i] for q in pk) + max(q[i] for q in pk)) / 2 for i in range(3)]
        for c in cz:
            d = dict(c, n="Oslona " + c["n"], c=uszy["srodek"] if "srodek" in c["n"] else uszy["kolor"],
                     m="matowy", golas=False, s=[v * 1.16 for v in c["s"]],
                     p=tuple(sr[i] + (c["p"][i] - sr[i]) * 1.16 for i in range(3)))
            nowe.append(d)
    zostaja = []
    for c in p.czesci:
        k = c["kosc"]
        if k in zakrywa or (k == "Head" and _wzorzec(c["n"], ukrywa)) or (uszy and k in ("LeftEar", "RightEar")):
            continue
        zostaja.append(c)
    for w in wpisy:
        for b in w["bryly"]:
            sr = p.kosci[b["kosc"]]["srodek"]
            r = katy_z_macierzy(b["R"]) if "R" in b else b["r"]
            d = {"k": b["k"], "n": "Stroj " + b["n"], "kosc": b["kosc"], "s": tuple(b["s"]),
                 "p": tuple(b["p"][i] + sr[i] for i in range(3)), "r": tuple(r), "c": b["c"],
                 "m": b.get("m", "matowy"), "f": 0.02 if b["k"] == "blok" else 0.0}
            if b["k"] in ("walec", "kula"):            # w Roblox walec i kula są gładkie — gęsty podział w podglądzie
                d["seg"] = 24
                if b["k"] == "walec":
                    d["gora"] = 1.0
            nowe.append(d)
    p.czesci = zostaja + nowe
    p._bryly = None
    p._pkt = None
    return p


# ------------------------------------------------------------------------------------------------ geometria (numpy)
def _bryla_np(kosc, k, p_staw, R, s, n, gora=None, pg=None):
    return {"kosc": kosc, "k": k, "c": np.array(p_staw, float), "R": np.array(R, float), "h": np.array(s, float) / 2,
            "n": n, "g": gora, "pg": pg}


def _punkty(b, krok=KROK):
    """Punkty bryły (siatka w skrzynce, przycięta do kształtu) w układzie stawu kości."""
    h = b["h"]
    osie = [np.linspace(-h[i], h[i], max(2, int(math.ceil(2 * h[i] / krok))) + 1) for i in range(3)]
    X, Y, Z = np.meshgrid(*osie, indexing="ij")
    L = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    k = b["k"]
    if k == "kula":
        L = L[((L / np.maximum(h, 1e-6)) ** 2).sum(1) <= 1.0001]
    elif k == "walec":
        L = L[(L[:, 0] / max(h[0], 1e-6)) ** 2 + (L[:, 2] / max(h[2], 1e-6)) ** 2 <= 1.0001]
    elif k == "klin":
        L = L[(L[:, 1] + h[1]) <= (L[:, 2] + h[2]) / (2 * h[2]) * 2 * h[1] + 1e-6]
    elif k in ("ostroslup", "stozek") and b["g"] is not None:
        t = (L[:, 1] + h[1]) / (2 * h[1])
        L = L.copy()
        L[:, 0] = L[:, 0] * (1 - t * (1 - b["g"][0])) + b["pg"][0] * t
        L[:, 2] = L[:, 2] * (1 - t * (1 - b["g"][1])) + b["pg"][1] * t
    return L @ b["R"].T + b["c"]


def _glebokosc(b, Q):
    """Głębokość punktów Q (układ stawu kości bryły) w bryle stroju: > 0 w środku, < 0 poza (odległość ≈)."""
    d = (Q - b["c"]) @ b["R"]
    x, y, z = np.abs(d[:, 0]), d[:, 1], d[:, 2]
    hx, hy, hz = b["h"]
    gy = hy - np.abs(y)
    if b["k"] == "kula":
        r = np.sqrt((d[:, 0] / hx) ** 2 + (y / hy) ** 2 + (z / hz) ** 2)
        return (1 - r) * min(hx, hy, hz)
    if b["k"] == "walec":
        r = np.sqrt((d[:, 0] / hx) ** 2 + (z / hz) ** 2)
        return np.minimum((1 - r) * min(hx, hz), gy)
    g = np.minimum(np.minimum(hx - x, gy), hz - np.abs(z))
    if b["k"] == "klin":
        g = np.minimum(g, ((z + hz) / (2 * hz) * 2 * hy - (y + hy)) * (hz / math.hypot(hy, hz)))
    return g


def _swiat(W, kosc, Q):
    R, t = W[kosc]
    return Q @ np.array(R, float).T + np.array(t, float)


def _lokalnie(W, kosc, Q):
    R, t = W[kosc]
    return (Q - np.array(t, float)) @ np.array(R, float)


def _wzorzec(nazwa, wzorce):
    return any(re.match(w.replace("^", "^"), nazwa) for w in (wzorce or ()))


def scena(rasa, wpisy):
    """Kot rasy z założonymi wpisami (zestaw albo jedno nakrycie): (postać, bryły ciała widoczne, bryły stroju) —
    bryły w układzie stawu kości (numpy). Wpis: {bryly (biblioteka, względem środka klocka), uszy, ukrywa, zakrywa}."""
    p = cialo_rasy(rasa)
    d = p.json()
    staw = {k["n"]: k["staw"] for k in d["kosci"]}
    uszy = next((w["uszy"] for w in wpisy if w.get("uszy")), None)
    ukrywa = [x for w in wpisy for x in (w.get("ukrywa") or ())]
    zakrywa = {x for w in wpisy for x in (w.get("zakrywa") or ())}
    cialo, stroj = [], []
    for c in d["czesci"]:
        k = c["kosc"]
        if k in zakrywa or (k == "Head" and _wzorzec(c["n"], ukrywa)):
            continue
        st = staw[k]
        b = _bryla_np(k, c["k"], [c["p"][i] - st[i] for i in range(3)], macierz_obrotu(*c["r"]), c["s"], c["n"],
                      gora=None, pg=None)
        if c["k"] == "ostroslup":
            b["g"] = (c["gora"][0] / c["s"][0], c["gora"][1] / c["s"][2])
            b["pg"] = tuple(c.get("pg", (0.0, 0.0)))
        elif c["k"] == "stozek":
            b["g"] = (c["gora"], c["gora"])
            b["pg"] = (0.0, 0.0)
        if uszy and k in ("LeftEar", "RightEar"):
            if "kepka" in c["n"].lower():
                continue
            b["oslona"] = True
            stroj.append(("oslona", b))                       # osłona = kopia ucha (niżej powiększona)
            continue
        cialo.append(b)
    if uszy:                                                  # osłony uszu jak w grze: ×1,16 wokół środka ucha
        for ucho in ("LeftEar", "RightEar"):
            os_ = [b for t, b in stroj if t == "oslona" and b["kosc"] == ucho]
            if not os_:
                continue
            P = np.vstack([_punkty(b, 1.0) for b in os_])
            sr = (P.min(0) + P.max(0)) / 2
            for b in os_:
                b["c"] = sr + (b["c"] - sr) * 1.16
                b["h"] = b["h"] * 1.16
    stroj = [b for t, b in stroj]
    for w in wpisy:
        for b in w["bryly"]:
            sr = p.kosci[b["kosc"]]["srodek"]                 # bryły ciała i stroju — względem stawu kości
            R = b["R"] if "R" in b else macierz_obrotu(*b["r"])
            stroj.append(_bryla_np(b["kosc"], b["k"], [b["p"][i] + sr[i] for i in range(3)], R, b["s"], b["n"]))
    return p, cialo, stroj


def _glebokosc_unii(Qw, stroj_b, W):
    D = np.full(len(Qw), -9.0)
    for b in stroj_b:
        D = np.maximum(D, _glebokosc(b, _lokalnie(W, b["kosc"], Qw)))
    return D


def _przejscia(Qw, O, W, widoczne):
    """{(oś, znak): wynik} — ściany bryły stroju O, przez które bryła ciała (punkty Qw, świat) wychodzi na zewnątrz:
    punkty ciała w „rzucie” ściany (w granicach O w dwóch pozostałych osiach), za ścianą i WIDOCZNE (poza całym
    strojem). Wynik = min(najgłębszy punkt ciała w O, najdalej wysunięty widoczny punkt za ścianą)."""
    Lb = _lokalnie(W, O["kosc"], Qw)
    dO = _glebokosc(O, Lb)
    w = float(dO.max())
    if w <= 0:
        return {}
    L = (Lb - O["c"]) @ O["R"]
    h = O["h"]
    wyn = {}
    for a in range(3):
        b1, b2 = [i for i in range(3) if i != a]
        stopa = (np.abs(L[:, b1]) <= h[b1]) & (np.abs(L[:, b2]) <= h[b2]) & widoczne
        for zn in (1, -1):
            za = stopa & (zn * L[:, a] > h[a])
            if za.any():
                wyn[(a, zn)] = min(w, float((zn * L[za, a] - h[a]).max()))
    return wyn


def _ta_sama(bc, bs):
    """Bryła ciała i bryła stroju na „tej samej” kości (uszy należą do głowy)."""
    kc = "Head" if bc["kosc"] in ("LeftEar", "RightEar") else bc["kosc"]
    return kc == bs["kosc"]


def _rdzen(cialo):
    """{kość: bryła rdzenia} — przez które ściany stroju wchodzi ciało (głowa: sześcian „Glowa”, inne: największa)."""
    wyn = {}
    for b in cialo:
        k = b["kosc"]
        if k == "Head":
            if b["n"] == "Glowa":
                wyn[k] = b
            continue
        if k not in wyn or np.prod(b["h"]) > np.prod(wyn[k]["h"]):
            wyn[k] = b
    return wyn


def _blisko(Qw, O, W, zapas=0.05):
    R, t = W[O["kosc"]]
    c = np.array(R, float) @ O["c"] + np.array(t, float)
    r = float(np.linalg.norm(O["h"])) + zapas
    return bool((np.linalg.norm(Qw - c, axis=1) <= r).any())


def kontrola(rasa, wpisy, klipy=True, krok_klatek=3):
    """[(rodzaj, bryła ciała, bryła stroju, wynik)] — „spoczynek”: bryła ciała na tej samej kości co bryła stroju
    (uszy = głowa) wychodzi przez ścianę stroju inną niż „wejście” (ściany, przez które wchodzi rdzeń kości: głowa od
    dołu w kapelusz, tułów od tyłu w napierśnik); „ruch:<klip>:<klatka>”: bryła ciała innej kości (ramię, udo, ogon)
    wychodzi w ruchu przez ścianę, przez którą nie wychodziła w spoczynku. Wynik > PROG."""
    p, cialo, stroj = scena(rasa, wpisy)
    W0 = KM._fk(p, {})
    pkt = [_punkty(b) for b in cialo]
    rdzen = _rdzen(cialo)
    zle = []
    wejscia = {}                                          # id(O) -> ściany wejścia rdzenia
    swiat0 = [_swiat(W0, b["kosc"], Q) for b, Q in zip(cialo, pkt)]
    widoczne0 = [_glebokosc_unii(Qw, stroj, W0) <= 0 for Qw in swiat0]
    for b, Qw, wid in zip(cialo, swiat0, widoczne0):
        if rdzen.get(b["kosc"]) is not b:
            continue
        for O in stroj:
            if O["kosc"] == b["kosc"] and _blisko(Qw, O, W0):
                prz = _przejscia(Qw, O, W0, wid)
                if prz:                                   # opaska, rondo: rdzeń przechodzi na wylot (dwie ściany)
                    wejscia[id(O)] = set(prz)
    otwarte = {}                                          # (id(b), id(O)) -> ściany przejść w spoczynku
    for b, Qw, wid in zip(cialo, swiat0, widoczne0):
        for O in stroj:
            if not _blisko(Qw, O, W0):
                continue
            prz = _przejscia(Qw, O, W0, wid)
            if _ta_sama(b, O):
                for sc, x in prz.items():
                    if sc not in wejscia.get(id(O), ()) and x > PROG:
                        rodzaj = "zamierzone" if _wzorzec(b["n"], ZAMIERZONE) else "spoczynek"
                        zle.append((rodzaj, b["kosc"] + "/" + b["n"], O["n"], round(x, 3)))
            else:
                otwarte[(id(b), id(O))] = set(prz)
    if not klipy:
        return zle
    # ruch: osłony uszu to kopie uszu (głowa wchodzi w nie tak samo jak w uszy) — pomijane; przejście liczy się, gdy
    # strój pogarsza sprawę ponad gołe ciało: bryła ciała wychodzi przez nową ścianę stroju głębiej niż przez rdzeń
    # kości, do której strój jest przypięty (ramię w unik wchodzi w tułów także bez zbroi)
    for kl in p.klipy:
        if kl.nazwa not in KLIPY:
            continue
        for f in range(0, kl.dlugosc + 1, krok_klatek):
            W = KM._fk(p, KM._poza_klatki(p, kl, f))
            for b, Q in zip(cialo, pkt):
                inne = [O for O in stroj if not _ta_sama(b, O) and not O.get("oslona")]
                if not inne:
                    continue
                Qw = _swiat(W, b["kosc"], Q)
                bliskie = [O for O in inne if _blisko(Qw, O, W)]
                if not bliskie:
                    continue
                wid = _glebokosc_unii(Qw, stroj, W) <= 0
                golas = {}
                for O in bliskie:
                    nowe = [x for sc, x in _przejscia(Qw, O, W, wid).items()
                            if x > PROG and sc not in otwarte.get((id(b), id(O)), ())]
                    if not nowe:
                        continue
                    k = O["kosc"]
                    if k not in golas:
                        r = rdzen.get(k)
                        golas[k] = max(_przejscia(Qw, r, W, np.ones(len(Qw), bool)).values(), default=0.0)                             if r is not None and r is not b else 0.0
                    x = max(nowe)
                    if x > golas[k] + PROG:
                        zle.append(("ruch:%s:%d" % (kl.nazwa, f), b["kosc"] + "/" + b["n"], O["n"],
                                    round(x - golas[k], 3)))
    return zle


def _wpisy_kontroli(wybor=None):
    """[(nazwa, [wpisy])] — zestawy Wojownika (komplet 5 rzeczy) i każde nakrycie głowy osobno."""
    gra = przedmioty_gry()
    wynik = []
    for z in ZESTAWY:
        if wybor and z not in wybor:
            continue
        wynik.append(("Wojownik " + z, [dict(w, bryly=w["bryly"]) for pid, zz, r, w in gra if zz == z]))
    nakrycia, _ = nakrycia_glowy()
    for pid, d in sorted(nakrycia.items()):
        if wybor and pid not in wybor:
            continue
        wynik.append(("%s (%s)" % (pid, d["zrodlo"]), [{"bryly": bryly_ze_spec(d["czesci"]), "uszy": d.get("uszy"),
                                                         "ukrywa": d.get("ukrywa"), "zakrywa": d.get("zakrywa")}]))
    return wynik


def przenikanie(wybor=None, klipy=True, md=False, wypisz=True):
    """Tabela: każda rasa × każdy zestaw / nakrycie. Zwraca liczbę przypadków ponad próg."""
    zle_razem = 0
    wiersze = []
    for nazwa, wpisy in _wpisy_kontroli(wybor):
        wynik = {}
        for r in RASY:
            zle = kontrola(r, wpisy, klipy)
            zle_razem += sum(1 for x in zle if x[0] != "zamierzone")
            wynik[r] = zle
        if wypisz:
            komorki = []
            for r in RASY:
                z = [x for x in wynik[r] if x[0] != "zamierzone"]
                zam = len(wynik[r]) - len(z)
                komorki.append(("OK" if not z else "%d (%.2f)" % (len(z), max(x[3] for x in z))) +
                               ("+%dz" % zam if zam else ""))
            if md:
                print("| %s | %s |" % (nazwa, " | ".join(komorki)))
            else:
                print("%-44s %s" % (nazwa, "  ".join("%s:%s" % (r[:4], k) for r, k in zip(RASY, komorki))))
                for r in RASY:
                    najg = sorted(wynik[r], key=lambda x: -x[3])[:3]
                    for x in najg:
                        print("      %-12s %s" % (r, x))
        wiersze.append((nazwa, wynik))
    return zle_razem, wiersze


def uszy_widoczne(wypisz=True):
    """Ile objętości osłon uszu wystaje ponad nakrycie (%, każda rasa) — czy nakrycie jest „kocie” (sesja 30.11).
    Punkt odniesienia: kapelusze Maga i Zwiadowcy Pawła (43–66% u kota z uszami „kot”)."""
    gra = przedmioty_gry()
    nak, _ = nakrycia_glowy()
    pozycje = [(pid, w) for pid, z, r, w in gra if r == "helm"]
    pozycje += [(pid, {"bryly": bryly_ze_spec(d["czesci"]), "uszy": d.get("uszy"), "ukrywa": d.get("ukrywa")})
                for pid, d in sorted(nak.items()) if d.get("uszy")]
    wynik = {}
    for pid, w in pozycje:
        wiersz = {}
        for r in RASY:
            p, cialo, stroj = scena(r, [w])
            W0 = KM._fk(p, {})
            osl = [b for b in stroj if b.get("oslona")]
            inne = [b for b in stroj if not b.get("oslona")]
            Q = np.vstack([_swiat(W0, b["kosc"], _punkty(b, 0.05)) for b in osl])
            wiersz[r] = int(round(100 * float((_glebokosc_unii(Q, inne, W0) <= 0).mean())))
        wynik[pid] = wiersz
        if wypisz:
            print("%-34s %s" % (pid, "  ".join("%s:%3d%%" % (r[:4], v) for r, v in wiersz.items())))
    return wynik


def main(argv):
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    wybor = [a for a in argv if not a.startswith("--")] or None
    if "--uszy" in argv:
        uszy_widoczne()
        return 0
    if "--przenikanie" in argv:
        n, _ = przenikanie(wybor, klipy="--klipy" in argv, md="--md" in argv)
        print("ponad próg (%.2f studa): %d" % (PROG, n))
        return 1 if n else 0
    if "--sprawdz" in argv:
        ok = zapisz(sprawdz=True)
        print("StrojeKotaWojownika.luau i pula_wojownika_sklep.json: %s" % (
            "aktualne" if ok else "NIEAKTUALNE (uruchom bez --sprawdz)"))
        n, _ = przenikanie(wybor, klipy=False, wypisz=False)
        print("przenikanie: %d przypadków ponad próg %.2f" % (n, PROG))
        return 0 if ok and n == 0 else 1
    zapisz()
    gra = przedmioty_gry()
    print("zapisano blok danych w %s: %d przedmiotów, %d brył" % (
        os.path.relpath(MODUL, REPO), len(gra), sum(len(w["bryly"]) for _, _, _, w in gra)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
