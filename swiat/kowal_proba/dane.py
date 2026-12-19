#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generator danych kowala na próbę (swiat/kowal_proba) — z ustawienia.json, katalogów przedmiotów puli
(swiat/postacie/bronie_klas_sklep.json, zestawy_sklep.json, pula_wojownika_sklep.json), wzoru postaci
(tools/walka/wzorcowe.py, dane_walki.json), mapy bazaru (swiat/miasteczko_bazar: uklad.json, czesci.json, znaczniki.json)
i modelu kowala (swiat/postacie/kowal.py).

    python -B swiat/kowal_proba/dane.py            # zapisuje zrodla/DaneKowala.luau, zrodla/RigKowal.luau, kuznia/czesci.json
    python -B swiat/kowal_proba/dane.py --sprawdz  # tylko sprawdza, czy pliki są aktualne (kod 1, gdy nie)

Przedmioty (5.12.2026, Karol: „finalnie wyczyścić z gry stare bronie”): tylko przedmioty puli na kota — bronie i tarcze
puli krain (Las, Bagno, Dżungla, legendy), zbroje zestawów Lasu Maga i Zwiadowcy, zbroje Wojownika Lasu. Dawny stopień
startowy (18 przedmiotów ludzkich bohaterów z przedmioty.json) i przedmioty stopni D-106 (swiat/postacie/
sklep_przedmioty.json) NIE trafiają już do gry — z katalogu sklepu zostają tylko nazwy i numery stopni, a jego dawne
przedmioty służą wyłącznie do tabeli zamienników (`zamienniki`: stary id → najbliższy aktualny przedmiot tej samej
klasy i slotu albo false), którą LogikaKowala.czyste przepisuje stare zapisy graczy.
Podstawowy zestaw klasy (raz na klasę, za darmo) = ustawienia.podstawowe (przedmioty puli Lv 1); lista startowa klasy
(łup z walk, okno kowala) = przedmioty puli Lasu do poziomu ustawienia.start.poziom_maks; klasy[k].wszystkie = wszystkie
przedmioty klasy po stopniach i slotach. Rzadkość przedmiotu (ramka w oknach Pawła) = pole „rzadkosc” katalogu
(zwykly/rzadki/epicki/legendary/unique → Common/Rare/Epic/Legendary/Unique; brak = Common).

Co sprawdza (błąd = BladDanych, nic nie jest zapisywane): podstawowy zestaw każdej klasy z bronią i zbroją (Wojownik —
także z tarczą, bo blok tarczy ze wzoru należy do tarczy); znane statystyki i liczby; koszty ulepszeń rosną; żaden
dawny przedmiot nie wraca do danych; zamiennik ma tę samą klasę i slot; kuźnia stoi w wolnym miejscu bazaru (obrys bez
cudzych części od bruku do wysokości dachu, poza środkowym pasem uliczki, punkt E dalej niż `odstep_e` od cudzych
punktów E).
"""
import collections
import hashlib
import json
import math
import os
import re
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
WALKA = os.path.join(REPO, "tools", "walka")
for _s in (TU, REPO, WALKA):
    if _s not in sys.path:
        sys.path.insert(0, _s)
import logika_kowala as LK  # noqa: E402
import wzorcowe  # noqa: E402

ZRODLA = os.path.join(TU, "zrodla")
PLIK_DANYCH = "DaneKowala.luau"
PLIK_RIGU = "RigKowal.luau"
PLIK_KUZNI = os.path.join(TU, "kuznia", "czesci.json")
KATALOG_SKLEPU = os.path.join(REPO, "swiat", "postacie", "sklep_przedmioty.json")
# 27.11.2026 (UI broni, D-167): bronie Maga i Zwiadowcy z puli Lv 1–10 — drugi katalog w tym samym formacie, doklejany
# do przedmiotów katalogu sklepu (swiat/postacie/bronie_klas_sklep.py; liczby robocze); kilka broni w jednym stopniu
KATALOG_BRONI = os.path.join(REPO, "swiat", "postacie", "bronie_klas_sklep.json")
# 29.11.2026 (Paweł: „wgrajmy te nowe itemki do gry”, D-182; agent Pawła): zbroje zestawów Lasu z puli Lv 1–10 — trzeci
# katalog w tym samym formacie (swiat/postacie/zestawy_sklep.py; liczby robocze), doklejany tak samo jak bronie puli
KATALOG_ZESTAWOW = os.path.join(REPO, "swiat", "postacie", "zestawy_sklep.json")
# 2.12.2026 (D-207 etap 3, agent Karola): zbroje Wojownika z puli Lv 1–10 (5 zestawów z arkuszy Pawła, bryły na kota
# w swiat/stroje_proba/zrodla/StrojeKotaWojownika.luau) — czwarty katalog w tym samym formacie, doklejany tak samo
KATALOG_ZBROI_WOJOWNIKA = os.path.join(REPO, "swiat", "postacie", "pula_wojownika_sklep.json")
STOPIEN_STARTOWY = "start"
BAZAR = os.path.join(REPO, "swiat", "miasteczko_bazar")
KOLEJNOSC_SLOTOW = ["Weapon", "OffHand", "Chest", "Helmet", "Gloves", "Boots", "Belt"]
# rzadkość z katalogu → nazwa ramki w oknach Pawła (Shared.SkillTreeIcons: LosRamka<Rzadkość>, D-195)
RZADKOSC_OKNA = {None: "Common", "": "Common", "zwykly": "Common", "common": "Common", "rzadki": "Rare",
                 "rare": "Rare", "epicki": "Epic", "epic": "Epic", "legendary": "Legendary",
                 "legendarny": "Legendary", "unique": "Unique"}


class BladDanych(Exception):
    pass


def ustawienia():
    with open(os.path.join(TU, "ustawienia.json"), encoding="utf-8") as f:
        return json.load(f)


def katalog_sklepu():
    """Stopnie z katalogu sklepu (nazwy i numery) + przedmioty puli (KATALOG_BRONI, KATALOG_ZESTAWOW,
    KATALOG_ZBROI_WOJOWNIKA). Dawne przedmioty katalogu sklepu (D-106 i stopień startowy) są w KS["dawne"]."""
    with open(KATALOG_SKLEPU, encoding="utf-8") as f:
        KS = json.load(f)
    KS["dawne"] = list(KS["przedmioty"])
    KS["przedmioty"] = []
    for katalog_puli in (KATALOG_BRONI, KATALOG_ZESTAWOW, KATALOG_ZBROI_WOJOWNIKA):
        if os.path.isfile(katalog_puli):
            with open(katalog_puli, encoding="utf-8") as f:
                KS["przedmioty"] = list(KS["przedmioty"]) + list(json.load(f)["przedmioty"])
    return KS


def _json(sciezka):
    with open(sciezka, encoding="utf-8") as f:
        return json.load(f)


def klasy_z_tarcza():
    d = _json(os.path.join(WALKA, "dane_walki.json"))
    return {k: bool(v.get("tarcza")) for k, v in d["klasy"].items()}


# ------------------------------------------------------------------------------------------------ przedmioty
def _sprawdz_liczby(pid, u, klasa, slot, staty, tarcze):
    """Wspólna kontrola wpisu statystyk (dzisiejsze z ustawień i nowe z katalogu sklepu)."""
    for pole in ("baza", "krok"):
        for k, v in u[pole].items():
            if k not in staty:
                raise BladDanych("przedmiot %s: nieznana statystyka %s" % (pid, k))
            if k == "tarcza":
                if not tarcze.get(klasa) or slot != "OffHand":
                    raise BladDanych("przedmiot %s: tarcza tylko w drugiej ręce klasy z tarczą" % pid)
                if not (0 <= v <= 0.1):
                    raise BladDanych("przedmiot %s: tarcza 0..0,1" % pid)
            elif not isinstance(v, int) or isinstance(v, bool) or v < 0:
                raise BladDanych("przedmiot %s: %s.%s liczba całkowita ≥ 0" % (pid, pole, k))
    if not u["krok"]:
        raise BladDanych("przedmiot %s: ulepszenie bez przyrostu" % pid)
    waga = u["waga"]
    if not (isinstance(waga, (int, float)) and 0.5 <= waga <= 3):
        raise BladDanych("przedmiot %s: waga 0,5..3" % pid)


# Karol 18.12 (zadanie: statystyki ×10, D-280): katalogi przedmiotów (swiat/postacie/*_sklep.json) zostają w DAWNYCH
# punktach; dane gry mnożą je tu przez skalę statystyk silnika (wzorcowe.SKALA = stale.skala_statystyk) — broń,
# pancerz i statystyki; tarcza (ułamek bloku) bez zmian. Kuźnia bierze pulę z tej funkcji (swiat/kuznia/dane.py).
SKALA = wzorcowe.SKALA


def skaluj_staty(t):
    """{statystyka: liczba z katalogu} → to samo × SKALA (bez tarczy — ułamek bloku)."""
    return {k: (v if k == "tarcza" else v * SKALA) for k, v in t.items()}


def _wpis(G, staty, pid, nazwa, slot, klasa, u, sklep):
    """Wpis przedmiotu w danych: liczby kowala (u: podstawowy, waga, baza, krok) + pola sklepu z katalogu.
    Karol 18.12 (statystyki ×10): baza i krok × SKALA (skaluj_staty)."""
    waga = u["waga"]
    zl = [int(G["zaokraglenie_zlota"] * math.floor(x * waga / G["zaokraglenie_zlota"] + 0.5)) for x in G["zloto"]]
    mat = [int(math.floor(x * waga + 0.5)) for x in G["materialy"]]
    return {"id": pid, "nazwa": nazwa, "slot": slot, "klasa": klasa,
            "podstawowy": bool(u["podstawowy"]), "waga": waga,
            "baza": skaluj_staty({k: u["baza"][k] for k in staty if k in u["baza"]}),
            "krok": skaluj_staty({k: u["krok"][k] for k in staty if k in u["krok"]}),
            "koszt": {"zloto": zl, "materialy": mat},
            "cena": sklep["cena"], "poziom": sklep["poziom"], "stopien": sklep["stopien"],
            "nrStopnia": sklep["nr_stopnia"], "rzadkosc": rzadkosc_okna(pid, sklep.get("rzadkosc")),
            **({"pula": sklep["pula"]} if sklep.get("pula") else {}),
            # D-240 (6.12.2026): broń tylko na start — poza łupem z walk, zamiennikami dawnych zapisów i pulą kuźni
            **({"tylkoStart": True} if sklep.get("tylko_start") else {})}


def rzadkosc_okna(pid, r):
    if r not in RZADKOSC_OKNA:
        raise BladDanych("przedmiot %s: nieznana rzadkość %r" % (pid, r))
    return RZADKOSC_OKNA[r]


def katalog():
    """Zgodność z kuźnią Pawła (swiat/kuznia/dane.py woła DK.przedmioty(UK, DK.katalog(), DK.katalog_sklepu())):
    dawny katalog bohaterów nie trafia już do gry — zwraca pusty."""
    return {"przedmioty": []}


def przedmioty(U, KS, KS_nowy=None, angielskie=False):
    """Wołane też w dawnej postaci przedmioty(U, katalog, KS) — wtedy liczy się trzeci argument.
    angielskie=True (8.12.2026, Karol: gra po angielsku): nazwa = nazwa_en z katalogu (swiat/postacie/nazwy_en.py).
    Kuźnia Pawła woła bez tego znacznika i dostaje polskie nazwy, dopóki sama go nie poda (jej dane się nie zmieniają).
    Przedmioty puli z katalogów KS (bronie i tarcze krain, zbroje Lasu) → (przedmioty, części zbroi, klasy).
    Ceny, wymagane poziomy, stopnie, statystyki i rzadkość pochodzą z katalogów; podstawowy zestaw klasy
    z ustawienia.podstawowe, lista startowa (łup, okno kowala) — przedmioty stopnia leśnego do ustawienia.start."""
    if KS_nowy is not None:
        KS = KS_nowy
    sloty = U["sloty"]
    staty = [s[0] for s in U["statystyki"]]
    tarcze = klasy_z_tarcza()
    klasy = list(U["nazwy_klas"])
    G = U["ulepszenie"]
    maks = G["maks"]
    if len(G["zloto"]) != maks or len(G["materialy"]) != maks:
        raise BladDanych("ulepszenie: %d kosztów Złota i materiałów (maks)" % maks)
    for nazwa in ("zloto", "materialy"):
        t = G[nazwa]
        if any((not isinstance(x, int)) or x < 1 for x in t) or any(t[i] > t[i + 1] for i in range(maks - 1)):
            raise BladDanych("ulepszenie.%s: liczby całkowite ≥ 1, nie malejące" % nazwa)
    sklep = {p["id"]: p for p in KS["przedmioty"]}
    if len(sklep) != len(KS["przedmioty"]):
        raise BladDanych("katalog sklepu: powtórzone id")
    dawne = {p["id"] for p in KS["dawne"]}
    if dawne & set(sklep):
        raise BladDanych("dawny przedmiot w katalogu puli: %s" % sorted(dawne & set(sklep)))
    nr_stopni = {s["id"]: s["nr"] for s in KS["stopnie"]}
    podst = U["podstawowe"]
    wszystkie_podst = {i for k in klasy for i in podst.get(k, [])}

    wynik, czesci = {}, {}
    for s in KS["przedmioty"]:
        pid = s["id"]
        if not s.get("sprzedawany"):
            cal = s.get("czesc_od")
            if cal not in sklep or not sklep[cal].get("sprzedawany"):
                raise BladDanych("część %s: całość %s spoza katalogu sklepu" % (pid, cal))
            czesci[pid] = cal
            continue
        klasa = s["klasa"]
        if klasa not in klasy or s["slot"] not in sloty:
            raise BladDanych("przedmiot %s: klasa %s albo slot %s spoza ustawień" % (pid, klasa, s["slot"]))
        if nr_stopni.get(s["stopien"]) != s["nr_stopnia"]:
            raise BladDanych("przedmiot %s: stopień %s ≠ numer %s" % (pid, s["stopien"], s["nr_stopnia"]))
        for pole in ("cena", "poziom"):
            v = s[pole]
            if isinstance(v, bool) or not isinstance(v, int) or v < 1:
                raise BladDanych("przedmiot %s: %s w katalogu = %r" % (pid, pole, v))
        _sprawdz_liczby(pid, s, klasa, s["slot"], staty, tarcze)
        u = dict(s, podstawowy=pid in wszystkie_podst)
        nazwa = (s.get("nazwa_en") or s["nazwa"]) if angielskie else s["nazwa"]
        wynik[pid] = _wpis(G, staty, pid, nazwa, s["slot"], klasa, u, s)
    for cz, cal in czesci.items():
        if cal not in wynik or wynik[cal]["slot"] != "Chest":
            raise BladDanych("część %s: całość %s nie jest zbroją z danych" % (cz, cal))
    start = U["start"]
    kl = {}
    for k in klasy:
        # w stopniu i slocie według wymaganego poziomu (kilka przedmiotów puli w jednym stopniu — wyżej = później)
        wszystkie = sorted((i for i, P in wynik.items() if P["klasa"] == k),
                           key=lambda i: (wynik[i]["nrStopnia"], KOLEJNOSC_SLOTOW.index(wynik[i]["slot"]),
                                          wynik[i]["poziom"], i))
        # lista startowa: przedmioty stopnia leśnego do poziomu start.poziom_maks — z niej losuje łup i ona ustawia
        # okno kowala (dawniej stopień startowy ludzkich bohaterów)
        ids = [i for i in wszystkie if wynik[i]["stopien"] == start["stopien"] and wynik[i]["poziom"] <= start["poziom_maks"]
               and wynik[i]["rzadkosc"] == "Common" and not wynik[i].get("tylkoStart")]
        if not ids:
            raise BladDanych("klasa %s: pusta lista startowa (łup)" % k)
        lista_podst = list(podst.get(k) or [])
        for i in lista_podst:
            if i not in wynik or wynik[i]["klasa"] != k:
                raise BladDanych("podstawowe.%s: %s spoza przedmiotów klasy" % (k, i))
        sl = [wynik[i]["slot"] for i in lista_podst]
        # 14.12.2026 (Paweł, playtest #30: „postać powinna być goła na początku, tylko broń początkowa”); tego samego dnia
        # Karol: „nie chcemy, żeby żaden gracz nie miał żadnego przedmiotu na sam początek… pierwszy item po pierwszym
        # forge'u” — zestaw PUSTY: pierwszy przedmiot daje kuźnia
        if sl:
            raise BladDanych("klasa %s: podstawowy zestaw ma być pusty (start bez przedmiotów, Karol 14.12.2026)" % k)
        for i in wszystkie:
            wynik[i]["startowy"] = i in ids
        kl[k] = {"przedmioty": ids, "podstawowe": [i for i in wszystkie if i in lista_podst],
                 "tarcza": bool(tarcze.get(k)), "wszystkie": wszystkie}
    for k in podst:
        if k not in klasy and not k.startswith("_"):
            raise BladDanych("podstawowe: nieznana klasa %s" % k)
    return wynik, czesci, kl


def zamienniki(P, KS):
    """Dawne przedmioty (katalog sklepu D-106 i stopień startowy) → najbliższy aktualny przedmiot tej samej klasy
    i slotu: zwykły (Common), o największym wymaganym poziomie nie wyższym niż dawny (gdy takiego nie ma — o
    najniższym); false = brak odpowiednika (np. druga ręka Zwiadowcy) — serwer pomija go z wpisem w logu."""
    w = {}
    for s in KS["dawne"]:
        if not s.get("sprzedawany"):
            continue
        kand = [i for i, X in P.items() if X["klasa"] == s["klasa"] and X["slot"] == s["slot"]
                and X["rzadkosc"] == "Common" and not X.get("tylkoStart")]
        if not kand:
            w[s["id"]] = False
            continue
        nizej = [i for i in kand if P[i]["poziom"] <= s["poziom"]]
        if nizej:
            w[s["id"]] = max(nizej, key=lambda i: (P[i]["poziom"], P[i]["nrStopnia"], i))
        else:
            w[s["id"]] = min(kand, key=lambda i: (P[i]["poziom"], P[i]["nrStopnia"], i))
    for stary, nowy in w.items():
        if stary in P:
            raise BladDanych("dawny przedmiot %s wraca do danych" % stary)
        if nowy and (P[nowy]["klasa"], P[nowy]["slot"]) != next((s["klasa"], s["slot"]) for s in KS["dawne"]
                                                                if s["id"] == stary):
            raise BladDanych("zamiennik %s → %s: inna klasa albo slot" % (stary, nowy))
    return w


# ------------------------------------------------------------------------------------------------ kuźnia w bazarze
def _obrot_y(ry, v):
    r = math.radians(ry)
    return (math.cos(r) * v[0] + math.sin(r) * v[2], v[1], -math.sin(r) * v[0] + math.cos(r) * v[2])


def _swiat(kz, lokalny):
    p = _obrot_y(kz["ry"], lokalny)
    return [round(kz["srodek_swiat"][i] + p[i], 3) for i in range(3)]


def polozenie_kuzni(U):
    """Środek kuźni w świecie, punkt E, miejsce kowala; sprawdzenie miejsca w bazarze."""
    kz = dict(U["kuznia"])
    uk = _json(os.path.join(BAZAR, "uklad.json"))
    X0, Z0 = uk["swiat"]["X0"], uk["swiat"]["Z0"]
    bx, bz = kz["srodek_bazar"]
    kz["srodek_swiat"] = [X0 + bx, kz["y_podlogi"], Z0 + bz]
    from kuznia import PODLOGA
    # 1.12.2026: wysokość punktu E z ustawień (dawniej 1,2 — przy nogach, poza ekranem, gdy kamera oparta o słup)
    e = _swiat(kz, (kz["punkt_e"][0], kz.get("wysokosc_e", 1.2), kz["punkt_e"][1]))
    kowal = _swiat(kz, (kz["kowal"][0], PODLOGA, kz["kowal"][1]))
    return kz, e, kowal, (X0, Z0)


def _czesci_kuzni_mapy(kz):
    """30.11.2026: części kuźni z mapy bazaru (czesci.json, grupa kz["grupa_mapy"] i jej podgrupy) → lista wierszy."""
    d = _json(os.path.join(BAZAR, "czesci.json"))
    g = kz.get("grupa_mapy", "Kuznia")
    ok = {i for i, n in enumerate(d["grupy"]) if n.split("/")[2:3] == [g]}
    w = [c for c in d["czesci"] if c[1] in ok]
    if not w:
        raise BladDanych("w czesci.json bazaru nie ma kuźni (grupa %s) — najpierw python -B swiat/miasteczko_bazar/generuj.py" % g)
    return w


def _zakres_mapy(kz):
    """Zakres (min, max) części kuźni mapy w świecie — jak Scena.statystyki()["zakres"]."""
    from swiat.biblioteka.scena import macierz_obrotu
    mn, mx = [1e9] * 3, [-1e9] * 3
    for c in _czesci_kuzni_mapy(kz):
        R = macierz_obrotu(math.degrees(c[5]), math.degrees(c[6]), math.degrees(c[7]))
        pol = [(abs(R[i][0]) * c[8] + abs(R[i][1]) * c[9] + abs(R[i][2]) * c[10]) / 2.0 for i in range(3)]
        for i in range(3):
            mn[i] = min(mn[i], c[2 + i] - pol[i])
            mx[i] = max(mx[i], c[2 + i] + pol[i])
    return {"min": [round(v, 3) for v in mn], "max": [round(v, 3) for v in mx]}


def sprawdz_miejsce(U, kz, e, X0Z0, scena):
    """Obrys kuźni (z częściami obróconymi) bez cudzych części bazaru, poza pasem uliczki, punkt E z odstępem.
    30.11.2026: przy kz["model"] == "mapa" kuźnię stawia mapa bazaru — zakres z jej części, bez kontroli wysokości
    i cudzych części (to są części tej kuźni); odstęp E i pas uliczki jak dotąd."""
    from swiat.biblioteka.scena import macierz_obrotu
    X0, Z0 = X0Z0
    mapa = kz.get("model") == "mapa"
    st = _zakres_mapy(kz) if mapa else scena.statystyki()["zakres"]
    mn, mx = st["min"], st["max"]
    uw = []
    if not mapa and mx[1] > kz["y_podlogi"] + kz["wysokosc_maks"]:
        uw.append("kuźnia za wysoka (%.1f > %.1f — girlandy bazaru)" % (mx[1], kz["y_podlogi"] + kz["wysokosc_maks"]))
    if min(abs(mn[2] - Z0), abs(mx[2] - Z0)) < kz["pas_uliczki"] or (mn[2] - Z0) * (mx[2] - Z0) < 0:
        uw.append("kuźnia w środkowym pasie uliczki (|z| < %.0f)" % kz["pas_uliczki"])
    d = _json(os.path.join(BAZAR, "czesci.json"))
    kolizje = []
    for c in ([] if mapa else d["czesci"]):
        ks, g, x, y, z, rx, ry, rz, sx, sy, sz = c[:11]
        R = macierz_obrotu(math.degrees(rx), math.degrees(ry), math.degrees(rz))
        pol = [(abs(R[i][0]) * sx + abs(R[i][1]) * sy + abs(R[i][2]) * sz) / 2.0 for i in range(3)]
        if y + pol[1] <= kz["y_podlogi"] + 0.4 or y - pol[1] >= mx[1]:
            continue                                  # bruk, kody na bruku i to, co wyżej niż dach kuźni
        if "Niewidzialna" in c[14]:
            continue
        if x + pol[0] > mn[0] and x - pol[0] < mx[0] and z + pol[2] > mn[2] and z - pol[2] < mx[2]:
            kolizje.append("%s (%s)" % (c[14], d["grupy"][g].split("/")[-1]))
    if kolizje:
        uw.append("w obrysie kuźni stoją części bazaru: " + ", ".join(sorted(set(kolizje))[:8]))
    zn = _json(os.path.join(BAZAR, "znaczniki.json"))
    for sciezka in kz["inne_e"]:
        a, b = sciezka.split("/")
        w = zn[a]
        w = next(x for x in w if x.get("id") == b) if isinstance(w, list) else w[b]
        p = w.get("podpowiedz") or w["swiat"]
        odl = math.hypot(p[0] - e[0], p[2] - e[2])
        if odl < kz["odstep_e"]:
            uw.append("punkt E kowala %.1f st od %s (< %.0f)" % (odl, sciezka, kz["odstep_e"]))
    if uw:
        raise BladDanych("miejsce kuźni: " + "; ".join(uw))
    return {"zakres": st, "odstepy": {s: round(math.hypot(_e(zn, s)[0] - e[0], _e(zn, s)[2] - e[2]), 1)
                                      for s in kz["inne_e"]}}


def _e(zn, sciezka):
    a, b = sciezka.split("/")
    w = zn[a]
    w = next(x for x in w if x.get("id") == b) if isinstance(w, list) else w[b]
    return w.get("podpowiedz") or w["swiat"]


def scena_kuzni(U):
    """Scena części kuźni tego pakietu. 30.11.2026: przy kz["model"] == "mapa" kuźnię z klocków stawia mapa bazaru —
    tu zostają tylko niewidzialne zaczepy efektów (nazwy z kz["zaczepy_z_mapy"]: żar → światło i ogień, sztaba → iskry,
    szyld → napis) w miejscach części mapy o tych nazwach, o włos grubsze (napis nie miga na licu deski)."""
    import kuznia
    kz, e, kowal, x0z0 = polozenie_kuzni(U)
    if kz.get("model") != "mapa":
        s = kuznia.scena(kz["srodek_swiat"], kz["ry"], "Workspace/" + U["kontener"])
        return s, kz, e, kowal, x0z0
    from swiat.biblioteka.scena import Scena
    s = Scena("Workspace/" + U["kontener"], paleta=kuznia.KOLORY)
    nazwy = set(kz.get("zaczepy_z_mapy", ()))
    with s.grupa("Kuznia/Zaczepy"), s.cechy(kolizja=False, cien=False):
        for c in _czesci_kuzni_mapy(kz):
            if c[14] in nazwy:
                s.blok(c[14], (c[2], c[3], c[4]), (c[8] + 0.04, c[9] + 0.04, c[10] + 0.04), c[11], alfa=1.0,
                       rot=tuple(math.degrees(v) for v in c[5:8]))
    return s, kz, e, kowal, x0z0


# ------------------------------------------------------------------------------------------------ rig kowala
def _r(v, n=3):
    x = round(float(v), n)
    return 0 if x == 0 else x


def rig_kowala(U):
    """Model swiat/postacie/kowal.py → zwięzły rig dla Studio (ten sam układ co rigi petów: RigKowala.luau)."""
    from swiat.postacie.biblioteka.roblox_klocki import probki_liniowe, rig
    from swiat.postacie.roblox_postac import postacie_z_modulu
    M = U["kowal"]
    p = next((x for x in postacie_z_modulu(os.path.join(REPO, "swiat", "postacie", M["modul"] + ".py"))
              if x.id == M["id"]), None)
    if p is None:
        raise BladDanych("brak modelu %s w swiat/postacie/%s.py" % (M["id"], M["modul"]))
    bledy, _uwagi = p.sprawdz()
    if bledy:
        raise BladDanych("model kowala: " + "; ".join(bledy))
    p.skala = float(M["skala"])
    d = rig(p, probki_liniowe(p))
    kosci = [[k[0], k[1]] + [_r(v) for v in k[2:11]] for k in d["kosci"]]
    czesci = [[c[0], c[1], c[2]] + [_r(v) for v in c[3:6]] + [_r(v, 4) for v in c[6:9]] + [_r(v) for v in c[9:12]]
              + [c[12].upper(), c[13], c[15]] for c in d["czesci"]]
    klipy = {}
    for kl in d["klipy"]:
        krok = 2 if kl["dl"] % 2 == 0 else 1
        klatki = [[_r(v) for v in kl["klatki"][f]] for f in range(0, kl["dl"] + 1, krok)]
        klipy[kl["n"]] = {"fps": kl["fps"] / krok, "petla": kl["petla"], "kosci": kl["kosci"], "klatki": klatki}
    for nazwa in (M["klip"], M["klip_radosci"]):
        if nazwa not in klipy:
            raise BladDanych("model kowala bez klipu %s" % nazwa)
    wys = max(c[4] + c[10] / 2 for c in d["czesci"])
    return {"id": p.id, "nazwa": p.nazwa, "skala": M["skala"], "hrp": [_r(v) for v in d["hrp"]], "kosci": kosci,
            "czesci": czesci, "materialy": d["materialy"], "klipy": klipy, "wysokosc": _r(wys)}


# ------------------------------------------------------------------------------------------------ dane całe
def podstawa():
    U = ustawienia()
    KS = katalog_sklepu()
    P, czesci, klasy = przedmioty(U, KS, angielskie=True)
    s, kz, e, kowal, x0z0 = scena_kuzni(U)
    miejsce = sprawdz_miejsce(U, kz, e, x0z0, s)
    from kuznia import PODLOGA
    D = {
        "wersja": 1, "status": U["status"], "kontener": U["kontener"], "prefiks": U["prefiks"],
        "klasyGracza": U["klasy_gracza"], "klasaDomyslna": U["klasa_domyslna"], "nazwyKlas": U["nazwy_klas"],
        "stan": {"kontener": U["stan"]["kontener"], "modyfikatory": U["stan"]["modyfikatory"],
                 "danePakietu": U["stan"]["dane_pakietu"], "wydaj": U["stan"]["wydaj"], "bohater": U["stan"]["bohater"],
                 "zrodloModyfikatorow": U["stan"]["zrodlo_modyfikatorow"], "pakiet": U["stan"]["pakiet"],
                 "zrodloWydatku": U["stan"]["zrodlo_wydatku"], "celWydatku": U["stan"]["cel_wydatku"],
                 "atrybutZlota": U["stan"]["atrybut_zlota"], "atrybutKlasy": U["stan"]["atrybut_klasy"],
                 "coIleS": U["stan"]["co_ile_s"]},
        "przymierzalnia": dict(U["przymierzalnia"]),
        "atrybuty": dict(U["atrybuty_gracza"]),
        "wersjaDanych": U["wersja_danych"],
        "ulepszenie": {"maks": U["ulepszenie"]["maks"]},
        "rozbiorka": dict(U["rozbiorka"]),
        "lup": {"atrybut": U["lup"]["atrybut_tokenow"], "progi": dict(U["lup"]["progi"]),
                "szansa": dict(U["lup"]["szansa"]), "ochrona": U["lup"]["ochrona"],
                "wlaczony": U["lup"].get("wlaczony", True) is not False,
                # D-235 (10.12.2026): wygrana z sygnału wyniku walki zamiast z przyrostu tokenów krain
                "kontenery": list(U["lup"].get("kontenery_walk") or []), "sygnal": U["lup"].get("sygnal") or "WynikWalki",
                "atrybutPokazu": U["lup"].get("atrybut_pokazu") or "XP",
                # 14.12.2026 (start bez przedmiotów): atrybut gracza, który wstrzymuje łup z walk (poradnik — pierwszy
                # przedmiot z kuźni); "" = bez wstrzymania
                "wstrzymanie": U["lup"].get("wstrzymanie_atrybut") or ""},
        "statystyki": [{"id": a, "nazwa": b} for a, b in U["statystyki"]],
        "nazwyStatystyk": {a: b for a, b in U["statystyki"]},
        "sloty": dict(U["sloty"]),
        "klasy": klasy,
        "kolejnosc": [i for k in U["nazwy_klas"] for i in klasy[k]["wszystkie"]],
        "przedmioty": P,
        "czesci": czesci,
        "czescCalosci": {cal: cz for cz, cal in czesci.items()},
        # 5.12.2026: stare id z zapisów graczy (dawne przedmioty) → aktualny przedmiot albo false (LogikaKowala.czyste)
        "zamienniki": zamienniki(P, KS),
        "stopnie": [{"id": s["id"], "nr": s["nr"], "nazwa": s["nazwa"]} for s in KS["stopnie"]],
        "sklep": {"sygnal": U["sklep"]["sygnal"], "celWydatku": U["sklep"]["cel_wydatku"],
                  "atrybutPoziomu": U["sklep"]["atrybut_poziomu"], "atrybutStacNa": U["sklep"]["atrybut_stac_na"]},
        "blokTarczy": wzorcowe.BLOK_TARCZY,
        "kuznia": {"srodek": kz["srodek_swiat"], "ry": kz["ry"], "e": e, "kowal": kowal,
                   "kowalRy": (kz["ry"] + 180) % 360, "podloga": PODLOGA, "zasieg": kz["zasieg"],
                   "zapasSerwera": kz["zapas_serwera"], "zasiegOkna": kz["zasieg_okna"],
                   "zakres": miejsce["zakres"], "odstepyE": miejsce["odstepy"]},
        "kowal": {"rig": "RigKowal", "klip": U["kowal"]["klip"], "klipRadosci": U["kowal"]["klip_radosci"]},
        "limit": U["limit_zapytan_s"],
        "ui": U["ui"],
        "teksty": U["teksty"],
    }
    return D, s


# ------------------------------------------------------------------------------------------------ przypadki wzorcowe
NIL = "<nil>"


def _nil(v):
    return NIL if v is None else v


def copy_dane(dane):
    return json.loads(json.dumps(dane))


def przypadki(D):
    """Wejścia i wyniki liczone lustrem (logika_kowala.py) — Luau sprawdza je w Studio (LogikaKowala.sprawdzPrzypadki)."""
    P = {"czyste": [], "zamiany": [], "mod": [], "koszt": [], "rozbierz": [], "plan": [], "lup": [], "stroj": [],
         "ranga": [], "widok": [], "opis": [], "odmiana": [], "mozna": [], "kup": [], "oferta": [], "zaloz": []}
    # 5.12.2026: dawne id (rycerz_miecz, kot_mag_kostur, zwiadowca_luk bez zamiennika) w zapisach graczy
    for v in (None, "zle", {"przedmioty": {"rycerz_miecz": {"poziom": 3, "zapas": 1}, "nieznany": {"poziom": 1}},
                            "materialy": 7.5, "bezLupu": 2, "klasy": {"wojownik": True, "obcy": True}},
              {"przedmioty": {"kot_mag_kostur": {"poziom": 99, "zapas": -1}}, "materialy": -3},
              {"przedmioty": {"rycerz_miecz": {"poziom": 2, "zapas": 3}, "kot_rycerz_podworkowy_miecz": {"poziom": 4,
                              "zapas": 1}, "rycerz_las_miecz": {"poziom": 1, "zapas": 0}, "zwiadowca_luk": {"poziom": 5},
                              "rycerz_bagno_zbroja": {"poziom": 6, "zapas": 2}}, "materialy": 12,
               "klasy": {"wojownik": True}}):
        P["czyste"].append({"v": _nil(v), "wynik": LK.czyste(D, v)})
        P["zamiany"].append({"v": _nil(v), "wynik": LK.zamiany(D, v)})
    for k in D["klasy"]:
        pusta = LK.nowe(D)
        dane, _ = LK.podstawowe(D, pusta, k)
        pelna = LK.nowe(D)
        for i, pid in enumerate(D["klasy"][k]["przedmioty"]):
            pelna["przedmioty"][pid] = {"poziom": (i * 3) % (D["ulepszenie"]["maks"] + 1), "zapas": i % 2}
        pelna["materialy"] = 5
        for dn, napis in ((dane, None), (pelna, None), (pelna, ""), (pelna, D["klasy"][k]["przedmioty"][0])):
            zal = LK.zalozone(D, k, dn, napis)
            P["mod"].append({"klasa": k, "dane": dn, "napis": _nil(napis), "zalozone": zal,
                             "wynik": LK.mod(D, k, dn, zal)})
        for pid in D["klasy"][k]["przedmioty"]:
            for poz in (0, 4, D["ulepszenie"]["maks"]):
                P["koszt"].append({"id": pid, "poziom": poz, "wynik": _nil(LK.koszt(D, pid, poz))})
        for pid in (D["klasy"][k]["przedmioty"][0], D["klasy"][k]["przedmioty"][-1], "nieznany"):
            ok, w, zysk = LK.rozbierz(D, pelna, k, pid)
            P["rozbierz"].append({"klasa": k, "dane": pelna, "id": pid, "ok": ok, "wynik": w, "zysk": zysk})
            ok, w, ile = LK.plan_ulepszenia(D, pelna, k, pid)
            P["plan"].append({"klasa": k, "dane": pelna, "id": pid, "ok": ok, "wynik": w, "ile": ile})
        for rg, l1, l2 in (("zwykly", 0.05, 0.0), ("zwykly", 0.5, 0.7), ("straznik", 0.4, 0.99), ("rzadki", 0.9, 0.3)):
            w, wyn = LK.lup(D, dane, k, rg, l1, l2)
            P["lup"].append({"klasa": k, "dane": dane, "ranga": rg, "l1": l1, "l2": l2, "wynik": w, "lup": _nil(wyn)})
        ochr = dict(dane, bezLupu=D["lup"]["ochrona"] - 1)
        w, wyn = LK.lup(D, ochr, k, "zwykly", 0.99, 0.5)
        P["lup"].append({"klasa": k, "dane": ochr, "ranga": "zwykly", "l1": 0.99, "l2": 0.5, "wynik": w, "lup": _nil(wyn)})
        ids = D["klasy"][k]["przedmioty"]
        czesc = next((c for c, cal in D["czesci"].items() if D["przedmioty"][cal]["klasa"] == k), None)
        stare = [x for x, z in D["zamienniki"].items() if z and D["przedmioty"][z]["klasa"] == k][:3]
        for napis in (None, "", ",".join(ids), ids[0] + "," + ids[-1], ",".join(ids + ([czesc] if czesc else [])),
                      ",".join(stare), ",".join(stare + [ids[0], "nieznany"])):
            P["stroj"].append({"klasa": k, "dane": dane, "napis": _nil(napis),
                               "wynik": _nil(LK.stroj_do_ustawienia(D, k, dane, napis))})
        for zl in (0, 149, 150, 10000):
            for dn in (dane, pelna):
                P["mozna"].append({"klasa": k, "dane": dn, "zloto": zl, "wynik": LK.mozna_ulepszyc(D, k, dn, zl),
                                   "suma": LK.suma_poziomow(dn)})
        P["widok"].append({"klasa": k, "dane": pelna, "zalozone": LK.zalozone(D, k, pelna, None), "zloto": 150,
                           "bohater": "Broń 12", "wynik": LK.widok(D, pelna, k, LK.zalozone(D, k, pelna, None), 150,
                                                                  "Broń 12")})
    # sklep (D-106): dane graczy raz na klasę (sklepDane), przypadki wskazują je numerem — moduł danych ma limit znaków
    P["sklepDane"] = {}
    for k in D["klasy"]:
        dane, _ = LK.podstawowe(D, LK.nowe(D), k)
        wsz = D["klasy"][k]["wszystkie"]
        nowe_ids = [i for i in wsz if D["przedmioty"][i]["nrStopnia"] > 0]
        inna = next(i for i in D["kolejnosc"] if D["przedmioty"][i]["klasa"] != k and D["przedmioty"][i]["nrStopnia"] > 0)
        czesc = next((c for c, cal in D["czesci"].items() if D["przedmioty"][cal]["klasa"] == k), None)
        kupione = copy_dane(dane)
        for i in nowe_ids[::3]:
            kupione["przedmioty"][i] = {"poziom": 2, "zapas": 0}
        P["sklepDane"][k] = [dane, kupione]
        for pid in [nowe_ids[0], nowe_ids[-1], wsz[0], inna, "nieznany", 7] + ([czesc] if czesc else []):
            for nr, dn in enumerate((dane, kupione)):
                for poziom, zloto in ((1, 0), (30, 99), (30, 100000)):
                    ok, w, info = LK.kup(D, dn, k, poziom, zloto, pid)
                    P["kup"].append({"klasa": k, "nr": nr + 1, "poziom": poziom, "zloto": zloto, "id": pid, "ok": ok,
                                     "powod": "" if ok else w, "ile": info["cena"] if ok else info,
                                     "czesc": (info.get("czesc") or "") if ok else ""})
        for nr, dn in enumerate((dane, kupione)):
            # 3.12.2026 (legendy w katalogu): moduł danych ma limit 200 000 znaków — dla danych startowych napis
            # „wszystkie przedmioty” daje te same założone co nil (sprawdzone), więc ten przypadek jest pomijany
            for napis in ((None,) if nr == 0 else (None, ",".join(dn["przedmioty"]))):
                zal = LK.zalozone(D, k, dn, napis)
                for poziom, zloto in ((6, 400), (30, 100000)):
                    of = LK.oferta(D, dn, k, poziom, zloto, zal)
                    P["oferta"].append({"klasa": k, "nr": nr + 1, "poziom": poziom, "zloto": zloto, "napis": _nil(napis),
                                        "zalozone": LK.na_napis(zal), "skrot": LK.skrot_oferty(of),
                                        "stac": LK.stac_na(D, dn, k, poziom, zloto)})
                for pid in (nowe_ids[0], nowe_ids[-1], wsz[1]):
                    P["zaloz"].append({"klasa": k, "nr": nr + 1, "napis": _nil(napis), "id": pid,
                                       "czy": LK.czy_zalozyc(D, zal, pid),
                                       "stroj": LK.stroj_z_przedmiotem(D, napis, pid)})
    k = "mag"                                            # jedna pełna oferta (wszystkie pola wiersza)
    dn = P["sklepDane"][k][1]
    P["ofertaPelna"] = [{"klasa": k, "nr": 2, "poziom": 12, "zloto": 600,
                         "wynik": LK.oferta(D, dn, k, 12, 600, LK.zalozone(D, k, dn, None))}]
    for r in (0, 1, 2, 3, 4, 5, 6, 7, -1, 1.5):
        P["ranga"].append({"r": r, "wynik": _nil(LK.ranga(D, r))})
    for o in ({"bron": {"obrazenia": 30.4}, "pancerz_przedmiotow": 13.5, "tarcza": {"blok": 0.2828}},
              {"bron": {"obrazenia": 12}}, "zle"):
        P["opis"].append({"opis": o, "wynik": LK.opis_bohatera(D, o)})
    for n in (0, 1, 2, 4, 5, 11, 12, 14, 21, 22, 25, 100, 101, 102, 104, 112):
        P["odmiana"].append({"n": n, "mianownik": LK.ile_materialow(D, n), "dopelniacz": LK.ile_materialow_dop(D, n),
                             "rybki": LK.ile_rybek(D, n), "rybkiDop": LK.ile_rybek_dop(D, n)})
    return P


def dane_z_przypadkami():
    D, s = podstawa()
    D["przypadki"] = przypadki(D)
    bez = {k: v for k, v in D.items() if k != "skrot"}
    D["skrot"] = hashlib.sha1(json.dumps(bez, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:12]
    return D, s


# ------------------------------------------------------------------------------------------------ zapis Luau
_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_SLOWA = {"and", "break", "do", "else", "elseif", "end", "false", "for", "function", "if", "in", "local", "nil", "not",
          "or", "repeat", "return", "then", "true", "until", "while", "continue", "export", "type"}


def _napis(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def _liczba(x):
    if isinstance(x, bool):
        return "true" if x else "false"
    if isinstance(x, int):
        return str(x)
    r = repr(float(x))
    return r[:-2] if r.endswith(".0") else r


def _klucz(k):
    if isinstance(k, int):
        return "[%d]" % k
    return k if (_IDENT.match(k) and k not in _SLOWA) else "[%s]" % _napis(k)


class _Ref:
    """Odwołanie do lokalnej zmiennej modułu (wspólne tabele — mniej znaków w module danych)."""
    def __init__(self, nazwa):
        self.nazwa = nazwa


def _luau(v, wciecie=1):
    if isinstance(v, _Ref):
        return v.nazwa
    if v is None:
        return "nil"
    if isinstance(v, (bool, int, float)):
        return _liczba(v)
    if isinstance(v, str):
        return _napis(v)
    tab = "\t" * wciecie
    if isinstance(v, (list, tuple)):
        czesci = [_luau(x, wciecie + 1) for x in v]
    elif isinstance(v, dict):
        czesci = ["%s = %s" % (_klucz(k), _luau(x, wciecie + 1)) for k, x in v.items() if x is not None]
    else:
        raise TypeError(repr(v))
    jedna = "{ " + ", ".join(czesci) + " }" if czesci else "{}"
    if len(jedna) <= 110 and "\n" not in jedna:
        return jedna
    # 2.12.2026: wcięcia tylko dla dwóch pierwszych poziomów — zbroje Wojownika (D-207) przesunęły moduł ponad limit
    # Source 200 000 znaków; głębsze poziomy bez tabulatorów (ta sama tabela Luau, tekst o ok. 30 tys. znaków krótszy)
    if wciecie > 2:
        return "{" + chr(10) + "".join(c + "," + chr(10) for c in czesci) + "}"
    return "{\n" + "".join(tab + c + ",\n" for c in czesci) + "\t" * (wciecie - 1) + "}"


STRAZNIK = 'if not game:GetService("RunService"):IsStudio() then\n\treturn {}\nend\n\nreturn '


def luau_danych(D):
    naglowek = ("--[[\n\tDaneKowala — WYGENEROWANE przez swiat/kowal_proba/dane.py z ustawienia.json, katalogu przedmiotów\n"
                "\t(swiat/postacie/przedmioty.json), wzoru postaci (tools/walka) i mapy bazaru. NIE EDYTUJ RĘCZNIE: zmień źródło\n"
                "\ti uruchom python -B swiat/kowal_proba/dane.py (testy i zbuduj.py --sucho pilnują aktualności). Status: propozycja.\n]]\n")
    # 3.12.2026 (tarcze Wojownika w katalogu): moduł danych ma limit 200 000 znaków, a tabela „koszt” jest ta sama dla
    # wszystkich przedmiotów o jednej wadze — leży raz w lokalnej zmiennej, przedmioty ją tylko wskazują (logika tylko czyta)
    wspolne, kopia, przedmioty_ = collections.OrderedDict(), dict(D), collections.OrderedDict()
    for pid, p in D["przedmioty"].items():
        k = json.dumps(p["koszt"], sort_keys=True)
        if k not in wspolne:
            wspolne[k] = ("KOSZT%d" % (len(wspolne) + 1), p["koszt"])
        q = dict(p)
        q["koszt"] = _Ref(wspolne[k][0])
        przedmioty_[pid] = q
    kopia["przedmioty"] = przedmioty_
    lokalne = "".join("local %s = %s\n" % (n, _luau(v)) for n, v in wspolne.values())
    return naglowek + STRAZNIK.replace("\n\nreturn ", "\n\n" + lokalne + "return ") + _luau(kopia) + "\n"


def luau_rigu(R):
    naglowek = ("--[[\n\tRigKowal — rig z klocków modelu swiat/postacie/%s.py (skala %s), WYGENEROWANY przez swiat/kowal_proba/dane.py.\n"
                "\tUkład rigu Roblox (przód −Z, początek = ziemia pod postacią). kosci: {nazwa, rodzic, staw xyz, środek xyz,\n"
                "\trozmiar xyz}; czesci: {kość, kształt, nazwa, poz xyz, obrót xyz (rad), rozmiar xyz, kolor, materiał, siatka};\n"
                "\tklipy: klatki co 1/fps s, w wierszu po 6 liczb na kość z listy kosci (przes xyz, obrót xyz). NIE EDYTUJ RĘCZNIE.\n]]\n"
                % (R["id"], _liczba(R["skala"])))
    return naglowek + STRAZNIK + _luau(R) + "\n"


def tekst_kuzni(s):
    return json.dumps(s.json(), ensure_ascii=False, separators=(",", ":")) + "\n"


def wszystkie_pliki():
    D, s = dane_z_przypadkami()
    U = ustawienia()
    return D, {os.path.join(ZRODLA, PLIK_DANYCH): luau_danych(D), os.path.join(ZRODLA, PLIK_RIGU): luau_rigu(rig_kowala(U)),
               PLIK_KUZNI: tekst_kuzni(s)}


def zapisz():
    D, pliki = wszystkie_pliki()
    for sciezka, tekst in pliki.items():
        os.makedirs(os.path.dirname(sciezka), exist_ok=True)
        with open(sciezka, "w", encoding="utf-8", newline="\n") as f:
            f.write(tekst)
    return D, pliki


def aktualny():
    D, pliki = wszystkie_pliki()
    zle = []
    for sciezka, tekst in pliki.items():
        if not os.path.isfile(sciezka):
            zle.append(os.path.relpath(sciezka, TU))
            continue
        with open(sciezka, encoding="utf-8") as f:
            if f.read() != tekst:
                zle.append(os.path.relpath(sciezka, TU).replace("\\", "/"))
    return zle, D, pliki


def main(argv):
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    try:
        if "--sprawdz" in argv:
            zle, D, _p = aktualny()
            print("dane kowala: %s (skrót %s)" % ("aktualne" if not zle else "NIEAKTUALNE: " + ", ".join(zle), D["skrot"]))
            return 1 if zle else 0
        D, pliki = zapisz()
    except BladDanych as e:
        print("BŁĄD DANYCH:", e)
        return 2
    kz = D["kuznia"]
    print("zapisano: %s (skrót %s)" % (", ".join(os.path.relpath(p, REPO).replace("\\", "/") for p in pliki), D["skrot"]))
    print("  przedmiotów %d (%s), części zbroi %d, blok tarczy ze wzoru %.4f"
          % (len(D["przedmioty"]), ", ".join("%s %d z łupu + %d do kupienia" % (
              k, len(v["przedmioty"]), len(v["wszystkie"]) - len(v["przedmioty"])) for k, v in D["klasy"].items()),
             len(D["czesci"]), D["blokTarczy"]))
    print("  kuźnia: środek %s, E %s, kowal %s (ry %d°), zakres %s; odstępy E: %s"
          % (kz["srodek"], kz["e"], kz["kowal"], kz["kowalRy"], kz["zakres"], kz["odstepyE"]))
    print("  przypadków wzorcowych: %d" % sum(len(v) for v in D["przypadki"].values()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
