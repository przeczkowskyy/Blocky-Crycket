#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generator danych pakietu „jajka i pety na próbę” (swiat/pety_proba) — moduły Luau dla serwera i klienta w Studio.

    python -B swiat/pety_proba/dane_petow.py               # zapisuje zrodla/DanePetow.luau i zrodla/rigi/*.luau
    python -B swiat/pety_proba/dane_petow.py --sprawdz     # kod 1, gdy któryś plik w zrodla/ jest nieaktualny

JEDNA PRAWDA (tylko odczyt cudzych plików, nic nie jest przepisane ręcznie):
  • ustawienia.json (ten pakiet) — pety, skille, rzadkości, jajka (każde jajko = wpis: pula, cena, atrybuty), sprzedaż,
    licznik ceny, teksty, czasy;
  • tools/walka/progresja.py — szanse jajek (ZALOZENIA["szanse_jajka"], te same dla każdego jajka) i cena z kalkulatora
    (ceny_jajek[0] — tylko jajko lasu; kalkulator nie ma jajek dalszych biomów); od 20.12.2026 (D-309) szansa
    bazowa legendarnego z ustawienia.json → litosc.baza (różnica do najczęstszej rzadkości), a jajko dostaje wpis
    ukrytej litości (litosc_jajka);
  • swiat/miasteczko_bazar/znaczniki.json — zagroda petów (punkt E, kierunek, sześć miejsc na pety);
  • swiat/postacie/<pet>.py — modele petów z klocków → rigi (roblox_klocki.rig, próbki liniowe co 2. klatkę).
26.11.2026: starych inkubatorów (jajko z klocków, tablica szans, punkt E na stanowisku mapy biomu) już nie ma — jajka
kupuje się tylko przy nowych jajkach ze scenką Pawła (src/server/JajkoKorowe.server.luau woła haczyk serwera petów),
więc generator nie czyta już znaczników stanowisk jajek ani modeli inkubatorów. Nowe: ceny sprzedaży petów (ustawienia
→ sprzedaz) ze sprawdzeniem, że kupno jajka i sprzedaż peta nigdy się nie opłaca.
Nazwa pliku inna niż „dane.py”, bo pakiet czyta też swiat/stan_gracza (tam jest dane.py).
"""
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
for _s in (REPO, TU, WALKA):
    if _s not in sys.path:
        sys.path.insert(0, _s)
import logika_petow as LP  # noqa: E402
import progresja  # noqa: E402

ZRODLA = os.path.join(TU, "zrodla")
RIGI = os.path.join(ZRODLA, "rigi")
PLIK_DANYCH = "DanePetow.luau"
POSTACIE = os.path.join(REPO, "swiat", "postacie")
TRYBY_LICZNIKA = ("osobny", "wspolny")
KOLEJNOSC_STATYSTYK = ["Strength", "Dexterity", "Intelligence", "Constitution", "Luck", "Armor"]
MALE_RZADKOSCI = ("pospolity", "zwykly")   # D-101: zwykłe pety tylko mała pasywka
MALA_PREMIA_MAKS = 0.05   # D-286 (Karol 16.12.2026): Common i Uncommon 5 % (było 3 %)


def sprawdz_skille(U):
    """Skille petów (D-101): jeden stały skill — żywioł (pasywki silnika) i/lub premie do statystyk i łupu; granice
    Sygnaly/Modyfikatory stanu gracza (procent 0..1, łup 0..0,5, do 6 pasywek); pospolite i zwykłe tylko mała premia."""
    import silnik  # noqa: E402  (tools/walka — tylko odczyt: pasywki, które silnik zna)
    znane = {n for n in list(silnik.PASYWNE) + list(silnik.PASYWKI_BRONI) if n != "wskrzeszenie"}
    if sorted(U["statystyki"]) != sorted(KOLEJNOSC_STATYSTYK):
        raise BladDanych("statystyki w ustawieniach ≠ sześć atrybutów gracza %s" % KOLEJNOSC_STATYSTYK)
    for zid, z in U["zywioly"].items():
        if len(z["pasywki"]) > 6 or any(n not in znane for n in z["pasywki"]):
            raise BladDanych("żywioł %s: pasywki spoza silnika albo więcej niż 6: %s" % (zid, z["pasywki"]))
        if z.get("zaklecie") is not None and z["zaklecie"] not in silnik.ZAKLECIA:
            raise BladDanych("żywioł %s: zaklęcie %r spoza silnika %s" % (zid, z["zaklecie"], sorted(silnik.ZAKLECIA)))
        if not z["pasywki"] and z.get("zaklecie") is None:
            raise BladDanych("żywioł %s nic nie daje" % zid)
    for p in U["pety"]:
        s = p["skill"]
        m = s.get("mod") or {}
        if not isinstance(s.get("nazwa"), str) or set(m) - {"procent", "lup"}:
            raise BladDanych("pet %s: skill bez nazwy albo nieznane pole modyfikatora %s" % (p["id"], sorted(m)))
        if s.get("zywiol") is not None and s["zywiol"] not in U["zywioly"]:
            raise BladDanych("pet %s: nieznany żywioł %s" % (p["id"], s["zywiol"]))
        wartosci = []
        for a, v in (m.get("procent") or {}).items():
            if a not in U["statystyki"] or not 0 < v <= 1:
                raise BladDanych("pet %s: zła premia %s = %s" % (p["id"], a, v))
            wartosci.append(v)
        for k, v in (m.get("lup") or {}).items():
            if k not in ("zloto", "doswiadczenie") or not 0 < v <= 0.5:
                raise BladDanych("pet %s: zła premia łupu %s = %s" % (p["id"], k, v))
            wartosci.append(v)
        if not wartosci and not s.get("zywiol"):
            raise BladDanych("pet %s: skill nic nie daje" % p["id"])
        if p["rzadkosc"] in MALE_RZADKOSCI and (s.get("zywiol") or max(wartosci) > MALA_PREMIA_MAKS + 1e-9):
            raise BladDanych("pet %s (%s): zwykły pet ma tylko małą premię (≤ %d%%, bez żywiołu) — D-101"
                             % (p["id"], p["rzadkosc"], round(100 * MALA_PREMIA_MAKS)))


class BladDanych(Exception):
    pass


def ustawienia():
    with open(os.path.join(TU, "ustawienia.json"), encoding="utf-8") as f:
        return json.load(f)


def _znaczniki(sciezka):
    with open(os.path.join(REPO, *sciezka.split("/")), encoding="utf-8") as f:
        return json.load(f)


def _r(v, n=3):
    return round(float(v), n)


def _wybieg(U, e0, kx, kz, miejsca):
    """Prostokąt wybiegu zagrody (26.11.2026: pety chodzą luzem): obrys miejsc petów (znaczniki mapy; legowisk od
    26.11 nie ma) w układzie zagrody (kx — w bok, kz — ku bramce) powiększony o marginesy z ustawień.
    → {"wybieg": {srodek, os_x, os_z, pol_x, pol_z}} w świecie Studio albo {} (brak ustawień wybiegu albo miejsc —
    pety stoją na miejscach jak dawniej)."""
    W = U["zagroda"].get("wybieg")
    if not W or not miejsca:
        return {}
    ab = [((p[0] - e0[0]) * kx[0] + (p[2] - e0[2]) * kx[2], (p[0] - e0[0]) * kz[0] + (p[2] - e0[2]) * kz[2])
          for p in miejsca]
    a0, a1 = min(a for a, _ in ab) - W["margines_bok"], max(a for a, _ in ab) + W["margines_bok"]
    b0, b1 = min(b for _, b in ab) - W["margines_tyl"], max(b for _, b in ab) + W["margines_przod"]
    sa, sb = (a0 + a1) / 2.0, (b0 + b1) / 2.0
    srodek = [e0[0] + sa * kx[0] + sb * kz[0], miejsca[0][1], e0[2] + sa * kx[2] + sb * kz[2]]
    return {"wybieg": {"srodek": [_r(v) for v in srodek], "os_x": [_r(v, 4) for v in kx],
                       "os_z": [_r(v, 4) for v in kz], "pol_x": _r((a1 - a0) / 2.0), "pol_z": _r((b1 - b0) / 2.0)}}


def polozenia(U):
    """Zagroda (bazar) w układzie świata Studio — z mapy, tylko odczyt."""
    zg = _znaczniki(U["zagroda"]["znaczniki"])["zagroda"]
    pz = zg["punkt_e"]
    kier = pz["kier"]
    n = math.hypot(kier[0], kier[2])
    kz = (kier[0] / n, 0.0, kier[2] / n)                    # przód zagrody (patrzy opiekunka)
    kx = (kz[2], 0.0, -kz[0])                               # „lewo” zagrody w tym samym układzie
    a, b = U["zagroda"]["tablica_od_e"]
    e0 = pz["swiat"]
    tablica = [e0[0] + a * kx[0] + b * kz[0], e0[1], e0[2] + a * kx[2] + b * kz[2]]
    # 1.12.2026 (D-201, propozycja): deska licznika petów przy przejściu (znacznik zagroda_tablica_limitu) — klient
    # szuka części `czesc` w grupie `grupa` (ścieżka w Workspace) i kładzie napis na ścianie zwróconej w `normalna`
    tl = zg.get("tablica_limitu")
    deska = {}
    if tl:
        grupa = tl["grupa"].split("/")
        if grupa[0] != "Workspace" or len(grupa) < 2:
            raise BladDanych("zagroda_tablica_limitu: grupa %r spoza Workspace" % tl["grupa"])
        deska = {"tablica_limitu": {"grupa": grupa[1:], "czesc": tl["czesc"], "normalna": [_r(v, 4) for v in tl["normalna"]],
                                    "swiat": [_r(v) for v in tl["swiat"]], "szer": tl["szer"], "wys": tl["wys"]}}
    return {
        "zagroda_e": [_r(v) for v in e0],
        "zagroda_kier": [_r(v, 4) for v in kz],
        "zagroda_tablica": [_r(v) for v in tablica],
        "miejsca_petow": [[_r(v) for v in x["swiat"]] for x in zg["miejsca_petow"]],
        "zagroda_podpowiedz": [_r(v) for v in pz["podpowiedz"]],
        **_wybieg(U, e0, kx, kz, [x["swiat"] for x in zg["miejsca_petow"]]),
        **deska,
    }


def szanse_i_cena(U):
    """Szanse jajek z kalkulatora (tools/walka/progresja.py) na pety z puli w kolejności rzadkości; każdy pet w puli
    dokładnie jednego jajka; cena kalkulatora sprawdzana tam, gdzie jajko ją ma (dziś tylko las)."""
    szanse = list(progresja.ZALOZENIA["szanse_jajka"])
    kalk = progresja.ZALOZENIA["ceny_jajek"][0]
    if abs(sum(szanse) - 1.0) > 1e-9:
        raise BladDanych("szanse jajka nie sumują się do 1: %s" % szanse)
    rz = [r["id"] for r in U["rzadkosci"]]
    pety = {p["id"]: p for p in U["pety"]}
    gdzie = {}
    jajka = []
    for j in U["jajka"]:
        if not re.match(r"^[A-Za-z0-9_]{1,24}$", j["id"]):
            raise BladDanych("jajko %s: id spoza liter, cyfr i „_”" % j["id"])
        if len(j["pula"]) != len(szanse):
            raise BladDanych("jajko %s: %d petów w puli, a kalkulator ma %d szans" % (j["id"], len(j["pula"]), len(szanse)))
        for i, pid in enumerate(j["pula"]):
            if pid not in pety:
                raise BladDanych("jajko %s: nieznany pet %s" % (j["id"], pid))
            if pety[pid].get("premium"):
                raise BladDanych("jajko %s: pet %s jest tylko w jajku premium (D-332)" % (j["id"], pid))
            if pid in gdzie:
                raise BladDanych("pet %s w dwóch jajkach (%s, %s)" % (pid, gdzie[pid], j["id"]))
            if pety[pid]["rzadkosc"] != rz[i]:
                raise BladDanych("jajko %s: %d. pet puli (%s) powinien być %s" % (j["id"], i + 1, pid, rz[i]))
            gdzie[pid] = j["id"]
        c = j["cena"]
        if c.get("kalkulator") is not None and c["kalkulator"] != kalk:
            raise BladDanych("jajko %s: cena kalkulatora %s ≠ progresja.py %s" % (j["id"], c["kalkulator"], kalk))
        # tryb ceny: "stala" (domyślny — decyzja Karola 17.11), "rosnaca" i "kalkulator" jako przełącznik
        potrzebne = {"stala": ("stala",), "rosnaca": ("start", "krok", "maks"), "kalkulator": ("kalkulator",)}
        if c["tryb"] not in potrzebne or any(c.get(k) is None for k in potrzebne[c["tryb"]]):
            raise BladDanych("jajko %s: tryb ceny %r bez wartości" % (j["id"], c["tryb"]))
        if any(not isinstance(c.get(k), int) or c[k] < 1 for k in ("stala", "start", "krok", "maks")):
            raise BladDanych("jajko %s: ceny (stala, start, krok, maks) muszą być liczbami całkowitymi ≥ 1" % j["id"])
        cena = {k: v for k, v in c.items() if k in ("tryb", "stala", "start", "krok", "maks", "kalkulator")
                and v is not None}
        if any(tr not in potrzebne or any(c.get(k) is None for k in potrzebne[tr]) for tr in c.get("tryby", [c["tryb"]])):
            raise BladDanych("jajko %s: tryb z „tryby” bez wartości" % j["id"])
        szanse_j, lit = litosc_jajka(U, j, szanse, rz)
        wpis = {"id": j["id"], "nazwa": j["nazwa"], "kraina": j["kraina"], "tytul": j["tytul"], "pula": j["pula"],
                "cena": cena, "atrybuty": j["atrybuty"], "opis_miejsca": j["opis_miejsca"],
                "kolor": j["kolor"],
                "podloga_ceny": podloga_ceny(j),
                "szanse": [{"pet": p, "szansa": s} for p, s in zip(j["pula"], szanse_j)]}
        if lit is not None:
            wpis["litosc"] = lit
        jajka.append(wpis)
    bez = sorted(p for p in set(pety) - set(gdzie) if not pety[p].get("premium"))
    if bez:
        raise BladDanych("pety bez jajka: %s" % ", ".join(bez))
    for nazwa in ("id", "kraina"):
        if len({j[nazwa] for j in jajka}) != len(jajka):
            raise BladDanych("jajka muszą mieć różne „%s”" % nazwa)
    return jajka


def jajka_premium(U):
    """Jajka za Robuxy (D-332, D-336; Paweł 24.12.2026) → [{id, nazwa, tytul, kolor, szanse: [{pet, szansa}]}]. Osobna
    lista poza D["jajka"]: bez ceny w Rybkach, litości i węzłów drzewka — zakup za Rybki nie zna tych jajek. Szanse w
    ustawieniach w procentach (suma 100, malejące); każdy pet z „premium”: true w dokładnie jednym takim jajku."""
    pety = {p["id"]: p for p in U["pety"]}
    gdzie, w = {}, []
    for j in U.get("jajka_premium") or []:
        if not re.match(r"^[A-Za-z0-9_]{1,24}$", j["id"]) or any(j["id"] == x["id"] for x in U["jajka"] + w):
            raise BladDanych("jajko premium %s: złe albo powtórzone id" % j["id"])
        pr = [s for _p, s in j["szanse"]]
        if any(isinstance(s, bool) or not isinstance(s, (int, float)) or s <= 0 for s in pr) or abs(sum(pr) - 100) > 1e-9 \
                or any(b > a for a, b in zip(pr, pr[1:])):
            raise BladDanych("jajko premium %s: szanse muszą być > 0, malejące i dawać razem 100" % j["id"])
        for pid, _s in j["szanse"]:
            if pid not in pety or not pety[pid].get("premium") or pid in gdzie:
                raise BladDanych("jajko premium %s: pet %s bez „premium” albo w dwóch jajkach" % (j["id"], pid))
            gdzie[pid] = j["id"]
        if not (isinstance(j["podloga_laczenia"], int) and j["podloga_laczenia"] > 0
                and isinstance(j["sprzedaz_kopii"], int) and j["sprzedaz_kopii"] >= 1):
            raise BladDanych("jajko premium %s: podloga_laczenia i sprzedaz_kopii muszą być całkowite ≥ 1" % j["id"])
        w.append({"id": j["id"], "nazwa": j["nazwa"], "tytul": j["tytul"], "kolor": j["kolor"],
                  "szanse": [{"pet": pid, "szansa": round(s / 100.0, 9)} for pid, s in j["szanse"]]})
    bez = sorted(p for p in pety if pety[p].get("premium") and p not in gdzie)
    if bez:
        raise BladDanych("pety premium bez jajka: %s" % ", ".join(bez))
    return w


def litosc_jajka(U, j, szanse, rz):
    """D-309 (Karol 20.12.2026): ukryta litość jajka `j` → (szanse bazowe, wpis litości albo None).
    Ustawienia: U["litosc"] (rzadkosc, baza, od, krok, licznik_maks), jajko może je nadpisać polem „litosc”
    ({baza?, od?, krok?}) albo litości nie mieć („litosc”: false). Szansa bazowa rzadkości litości = baza, różnica do
    szansy z progresja.py idzie do najczęstszej rzadkości (te szanse pokazuje gra). Wpis litości w danych: {pet, od,
    krok, maks} — LogikaPetow.szanseZLitoscia liczy z niego szanse po n otwarciach bez tego peta."""
    L = U.get("litosc")
    wlasne = j.get("litosc")
    if not L or wlasne is False:
        return list(szanse), None
    if wlasne is not None and not (isinstance(wlasne, dict) and set(wlasne) <= {"baza", "od", "krok"}):
        raise BladDanych("jajko %s: „litosc” to false albo {baza?, od?, krok?}" % j["id"])
    P = dict(L, **(wlasne or {}))
    if P.get("rzadkosc") not in rz:
        raise BladDanych("litosc.rzadkosc %r spoza rzadkości %s" % (P.get("rzadkosc"), rz))
    i = rz.index(P["rzadkosc"])
    baza, od, krok, maks = P.get("baza"), P.get("od"), P.get("krok"), P.get("licznik_maks")
    if not (isinstance(baza, (int, float)) and not isinstance(baza, bool) and 0 < baza <= szanse[i]):
        raise BladDanych("jajko %s: litość — baza %r musi być w (0, %s] (szansa z progresja.py)" % (j["id"], baza, szanse[i]))
    if not (isinstance(od, int) and not isinstance(od, bool) and 1 <= od <= 10000):
        raise BladDanych("jajko %s: litość — od %r musi być liczbą całkowitą 1…10000" % (j["id"], od))
    if not (isinstance(krok, (int, float)) and not isinstance(krok, bool) and 0 < krok <= 1):
        raise BladDanych("jajko %s: litość — krok %r musi być w (0, 1]" % (j["id"], krok))
    if not (isinstance(maks, int) and not isinstance(maks, bool) and od < maks <= 10 ** 7):
        raise BladDanych("litosc.licznik_maks %r musi być liczbą całkowitą > od (najwyżej 10 mln)" % maks)
    w = list(szanse)
    naj = max(range(len(w)), key=lambda k: (w[k] if k != i else -1, -k))
    w[naj] = round(w[naj] + (w[i] - baza), 9)
    w[i] = baza
    if abs(sum(w) - 1.0) > 1e-9:
        raise BladDanych("jajko %s: szanse po litości nie sumują się do 1: %s" % (j["id"], w))
    return w, {"pet": j["pula"][i], "od": od, "krok": krok, "maks": maks}


def podloga_ceny(j):
    """Najniższa cena, jaką jajko może mieć w KAŻDYM trybie z „cena.tryby” (stała, rosnąca — od startu, kalkulator):
    ceny jajka nigdy nie są niższe, więc zwrot sprzedaży liczony od tej liczby jest najgorszym przypadkiem."""
    c = j["cena"]
    tryby = c.get("tryby") or [c["tryb"]]
    return min(LP.cena(None, {"cena": c}, 0, tr) for tr in tryby)


def ceny_laczenia(U, jajka):
    """Cena łączenia w gwiazdki (D-292, Karol 16.12.2026: „Mergowanie petów powinno kosztować”; liczby robocze):
    Rybki za krok k (pet dostaje k-tą gwiazdkę) = max(z, round(podłoga ceny jajka × ulamki_rzadkosci[rzadkość] ×
    mnozniki_krokow[k] / z) × z), z = zaokraglenie. → {id peta: [cena ★1, cena ★2, …]} (po jednej na gwiazdkę)."""
    G = U["zagroda"]["gwiazdki"]
    C = G.get("ceny") or {}
    ul, mk, z = C.get("ulamki_rzadkosci"), C.get("mnozniki_krokow"), C.get("zaokraglenie")
    if not (isinstance(ul, dict) and sorted(ul) == sorted(r["id"] for r in U["rzadkosci"])
            and all(isinstance(v, (int, float)) and 0 < v <= 20 for v in ul.values())):
        raise BladDanych("zagroda.gwiazdki.ceny.ulamki_rzadkosci: jeden ułamek w (0, 20] na każdą rzadkość")
    if not (isinstance(mk, list) and len(mk) == G["maks"] and all(isinstance(m, (int, float)) and m > 0 for m in mk)
            and all(b >= a for a, b in zip(mk, mk[1:]))):
        raise BladDanych("zagroda.gwiazdki.ceny.mnozniki_krokow: po jednym (> 0, niemalejące) na gwiazdkę")
    if not (isinstance(z, int) and 1 <= z <= 1000):
        raise BladDanych("zagroda.gwiazdki.ceny.zaokraglenie: liczba całkowita 1…1000")
    if not (isinstance(C.get("cel"), str) and re.match(r"^[A-Za-z0-9_]{1,40}$", C["cel"])):
        raise BladDanych("zagroda.gwiazdki.ceny.cel: litery, cyfry, _ (cel wydatku StanGracza)")
    rz = {p["id"]: p["rzadkosc"] for p in U["pety"]}
    ceny = {}
    for j in jajka:
        dol = j["podloga_ceny"]
        for s in j["szanse"]:
            pid = s["pet"]
            ceny[pid] = [max(z, int(round(dol * ul[rz[pid]] * m / float(z))) * z) for m in mk]
    return ceny


def ceny_sprzedazy(U, jajka):
    """Sprzedaż petów (26.11.2026, propozycja): Rybki za kopię = max(1, floor(podłoga ceny jajka × ułamek rzadkości)).
    Sprawdza dla każdego jajka: oczekiwany zwrot (szanse × ceny) / podłoga ≤ maks_zwrot_oczekiwany i najdroższy pet /
    podłoga ≤ maks_zwrot_pojedynczy (oba < 1), a także, że w każdym trybie ceny i przy każdej liczbie kupionych jajek
    cena jest ≥ podłogi. → {id peta: cena}, {id jajka: (zwrot oczekiwany, zwrot najdroższego)}."""
    S = U["sprzedaz"]
    rz = {p["id"]: p["rzadkosc"] for p in U["pety"]}
    if not 0 < S["maks_zwrot_oczekiwany"] < 1 or not 0 < S["maks_zwrot_pojedynczy"] < 1:
        raise BladDanych("sprzedaz: maks_zwrot_* muszą być w (0, 1) — kupno jajka i sprzedaż peta nie może się opłacać")
    if sorted(S["ulamki_rzadkosci"]) != sorted(r["id"] for r in U["rzadkosci"]) or \
            any(not 0 < v < 1 for v in S["ulamki_rzadkosci"].values()):
        raise BladDanych("sprzedaz.ulamki_rzadkosci: jeden ułamek w (0, 1) na każdą rzadkość")
    for k in ("odstep_s", "maks_pozycji", "maks_kwoty"):
        if not (isinstance(S[k], (int, float)) and S[k] > 0):
            raise BladDanych("sprzedaz.%s musi być > 0" % k)
    ceny, zwroty = {}, {}
    for j in jajka:
        dol = j["podloga_ceny"]
        for tr in j["cena"].get("tryby") or [j["cena"]["tryb"]]:
            for n in range(0, 60):
                if LP.cena(None, j, n, tr) < dol:
                    raise BladDanych("jajko %s: cena w trybie %s po %d jajkach poniżej podłogi %d" % (j["id"], tr, n, dol))
        ocz, maks = 0.0, 0
        for s in j["szanse"]:
            c = max(1, int(math.floor(dol * S["ulamki_rzadkosci"][rz[s["pet"]]] + 1e-9)))
            ceny[s["pet"]] = c
            ocz += s["szansa"] * c
            maks = max(maks, c)
        zwroty[j["id"]] = (ocz / dol, maks / float(dol))
        if ocz / dol > S["maks_zwrot_oczekiwany"] or maks / float(dol) > S["maks_zwrot_pojedynczy"]:
            raise BladDanych("jajko %s: sprzedaż zwraca %.1f%% ceny (najdroższy pet %.1f%%) — ponad limit"
                             % (j["id"], 100 * ocz / dol, 100 * maks / float(dol)))
    return ceny, zwroty


# ------------------------------------------------------------------------------------------------ rigi z modeli
def _postac(model_id):
    from swiat.postacie.roblox_postac import postacie_z_modulu
    plik = os.path.join(POSTACIE, model_id + ".py")
    for nazwa in (model_id,):
        for p in postacie_z_modulu(plik):
            if p.id == nazwa:
                return p
    raise BladDanych("brak modelu %s w %s" % (model_id, plik))


def _postac_z_modulu(plik, model_id):
    from swiat.postacie.roblox_postac import postacie_z_modulu
    for p in postacie_z_modulu(os.path.join(POSTACIE, plik + ".py")):
        if p.id == model_id:
            return p
    raise BladDanych("brak modelu %s w %s.py" % (model_id, plik))


def rig_modelu(p, skala=1.0):
    """Postac → zwięzły rig dla Studio: kości, bryły, materiały, zaczep głowy, klipy co 2. klatkę (15 kl./s)."""
    from swiat.postacie.biblioteka.roblox_klocki import probki_liniowe, rig
    bledy, _uwagi = p.sprawdz()
    if bledy:
        raise BladDanych("%s: %s" % (p.id, "; ".join(bledy)))
    p.skala = float(skala)
    d = rig(p, probki_liniowe(p))
    kosci = [[k[0], k[1]] + [_r(v) for v in k[2:11]] for k in d["kosci"]]
    czesci = [[c[0], c[1], c[2]] + [_r(v) for v in c[3:6]] + [_r(v, 4) for v in c[6:9]] + [_r(v) for v in c[9:12]]
              + [c[12].upper(), c[13], c[15]] for c in d["czesci"]]
    klipy = {}
    for kl in d["klipy"]:
        krok = 2 if kl["dl"] % 2 == 0 else 1
        klatki = [[_r(v) for v in kl["klatki"][f]] for f in range(0, kl["dl"] + 1, krok)]
        klipy[kl["n"]] = {"fps": kl["fps"] / krok, "petla": kl["petla"], "kosci": kl["kosci"], "klatki": klatki}
    glowa = next(([z[1]] + [_r(v) for v in z[2:5]] for z in d["zaczepy"] if z[0] == "GlowaAttachment"), None)
    wys = max(c[4] + c[10] / 2 for c in d["czesci"])
    return {"id": p.id, "nazwa": p.nazwa, "skala": skala, "hrp": [_r(v) for v in d["hrp"]], "kosci": kosci,
            "czesci": czesci, "materialy": d["materialy"], "glowa": glowa, "klipy": klipy, "wysokosc": _r(wys),
            "uwagi": d["uwagi"]}


def ma_model(pid):
    return os.path.isfile(os.path.join(POSTACIE, pid + ".py"))


def zastepcze_rigi(U):
    """D-332: pet premium bez własnego modelu w swiat/postacie dostaje na razie rig istniejącego peta tej samej grupy
    rzadkości (pole zastepczy_rig) → {id peta: id peta z modelem}. Gdy pojawi się swiat/postacie/<id>.py, znika stąd."""
    pety = {p["id"]: p for p in U["pety"]}
    w = {}
    for p in U["pety"]:
        z = p.get("zastepczy_rig")
        if z is None or ma_model(p["id"]):
            continue
        if z not in pety or pety[z].get("zastepczy_rig") or not ma_model(z):
            raise BladDanych("pet %s: zastepczy_rig %s nie ma modelu" % (p["id"], z))
        w[p["id"]] = z
    return w


def rigi(U):
    """Rigi petów z modelem: z klocków albo (pole siatki, jajko premium) z siatek Blendera — pety_siatki.py.
    Pety z rigiem zastępczym dostają tylko moduł-odnośnik: luau_zastepczego_rigu."""
    from swiat.pety_proba.pety_siatki import rig_siatek
    zast = zastepcze_rigi(U)
    return {p["id"]: rig_gladki(p) if p.get("siatki") == "v3" else rig_siatek(p["id"], p.get("skala", 1.0)) if p.get("siatki")
            else rig_klockow(p) for p in U["pety"] if p["id"] not in zast}


def rig_klockow(p):
    """Rig peta z brył modelu swiat/postacie/<id>.py (kości, klipy, zaczep głowy; bryły w `czesci`)."""
    return rig_modelu(_postac_z_modulu(p["id"], p["id"]), p.get("skala", 1.0))


def rig_gladki(p):
    """Gładki pet krainy (D-341, "siatki": "v3"): kości, klipy, zaczep i wysokość z rigu z klocków, wygląd z siatek
    ReplicatedStorage/PetySiatki/<id>. Usunięcie pola `siatki` w ustawienia.json przywraca bryły."""
    return {k: v for k, v in dict(rig_klockow(p), czesci=[], materialy=[], siatki=p["id"]).items() if k != "uwagi"}


def nazwa_rigu(model_id, U=None):
    """Moduł rigu peta: Rig_<id> (rigów jajek z klocków od 26.11.2026 nie ma — jajka mają scenkę Pawła)."""
    return "Rig_" + model_id


# ------------------------------------------------------------------------------------------------ dane
def stawki_zagrody(U, jajko_peta):
    """Zagroda petów (25.11.2026, propozycja — LICZBY ROBOCZE): Rybki na sekundę każdego peta stojącego w zagrodzie =
    stawka rzadkości (zagroda.stawki_s) × mnożnik jajka biomu (zagroda.mnozniki_jajek; las 1, Bagno 2,5, Dżungla 4,5 —
    jak ceny jajek 300 / 750 / 1350); pole `rybki_s` w pecie w ustawieniach nadpisuje wzór. Sprawdza też poziomy zagrody
    (miejsca rosną, pierwszy poziom za darmo, ceny całkowite)."""
    Z = U["zagroda"]
    poz = Z["poziomy"]
    if not poz or poz[0]["cena"] != 0:
        raise BladDanych("zagroda.poziomy: pierwszy poziom musi być za darmo")
    for a, b in zip(poz, poz[1:]):
        if not (isinstance(b["miejsc"], int) and b["miejsc"] > a["miejsc"] and isinstance(b["cena"], int) and b["cena"] > 0):
            raise BladDanych("zagroda.poziomy: miejsca muszą rosnąć, ceny być całkowite > 0 (%s → %s)" % (a, b))
    if not 1 <= Z["tik_s"] <= Z["tik_maks_s"] <= 60:
        raise BladDanych("zagroda: 1 <= tik_s <= tik_maks_s <= 60")
    w = {}
    for p in U["pety"]:
        if "rybki_s" in p:
            v = p["rybki_s"]
        else:
            if p["rzadkosc"] not in Z["stawki_s"] or jajko_peta[p["id"]] not in Z["mnozniki_jajek"]:
                raise BladDanych("pet %s: brak stawki rzadkości albo mnożnika jajka w zagroda" % p["id"])
            v = Z["stawki_s"][p["rzadkosc"]] * Z["mnozniki_jajek"][jajko_peta[p["id"]]]
        v = round(float(v), 4)
        if not 0 <= v <= 10:
            raise BladDanych("pet %s: Rybki na sekundę %s poza 0..10" % (p["id"], v))
        w[p["id"]] = v
    return w


def rz_peta(U):
    return {p["id"]: p["rzadkosc"] for p in U["pety"]}


def podstawa():
    U = ustawienia()
    rz = {r["id"]: r for r in U["rzadkosci"]}
    for p in U["pety"]:
        if p["rzadkosc"] not in rz:
            raise BladDanych("pet %s: nieznana rzadkość %s" % (p["id"], p["rzadkosc"]))
        if not re.match(r"^[A-Za-z0-9_]{1,24}$", p["id"]):
            raise BladDanych("pet %s: id spoza liter, cyfr i „_”" % p["id"])
    sprawdz_skille(U)
    ER = U["efekty_rzadkosci"]          # 29.11.2026: efekty rzadkich petów (tylko epicki i legendarny)
    for pid, w in ER["pety"].items():
        if pid not in rz_peta(U) or rz_peta(U)[pid] not in ER:
            raise BladDanych("efekty_rzadkosci.pety.%s: nie ma takiego peta albo jego rzadkość nie ma efektu" % pid)
        if not 0 < w.get("uderzenie", 0.5) < 1:
            raise BladDanych("efekty_rzadkosci.pety.%s.uderzenie poza (0, 1)" % pid)
    RW = U.get("rozmiar_w_swiecie") or {"mnoznik": 1.0}     # 1.12.2026 (D-201): pety w świecie lekko większe
    if not (isinstance(RW.get("mnoznik"), (int, float)) and 0.5 <= RW["mnoznik"] <= 2.0):
        raise BladDanych("rozmiar_w_swiecie.mnoznik musi być liczbą w 0,5…2")
    TL = U["zagroda"].get("tablica_limitu")
    if TL and not (TL.get("atrybut_w_zagrodzie") and TL.get("atrybut_miejsc")):
        raise BladDanych("zagroda.tablica_limitu: atrybut_w_zagrodzie i atrybut_miejsc są wymagane (3.12.2026: PETS n / 5)")
    if U["zagroda"]["poziomy"][-1]["miejsc"] > 5:
        raise BladDanych("zagroda.poziomy: najwyżej 5 miejsc (rozmowa z przewodnikiem 2.12.2026: „najwyżej 5 petów”)")
    # 14.12.2026 (D-276 C): EGG DEAL i FISH FEAST z drzewka umiejętności (atrybuty ST_<stat> gracza)
    DR = U.get("drzewko") or {}
    for k in ("atrybut_rabatu", "atrybut_premii_zagrody"):
        if not (isinstance(DR.get(k), str) and DR[k]):
            raise BladDanych("drzewko.%s: brak nazwy atrybutu gracza" % k)
    if not (isinstance(DR.get("rabat_maks"), (int, float)) and 0 <= DR["rabat_maks"] < 100):
        raise BladDanych("drzewko.rabat_maks musi być liczbą w 0…99 (jajko nigdy za darmo)")
    if not (isinstance(DR.get("premia_maks"), (int, float)) and 0 <= DR["premia_maks"] <= 500):
        raise BladDanych("drzewko.premia_maks musi być liczbą w 0…500")
    # 16.12.2026 (D-286): łączenie w gwiazdki i dochód poza grą (węzeł drzewka SLEEPY PEN — atrybut_offline)
    G = U["zagroda"].get("gwiazdki") or {}
    mn = G.get("mnozniki")
    if not (isinstance(G.get("maks"), int) and 1 <= G["maks"] <= 5 and isinstance(G.get("kopii_na_krok"), int)
            and G["kopii_na_krok"] >= 2 and isinstance(mn, list) and len(mn) == G["maks"]
            and all(isinstance(m, (int, float)) and m >= 1 for m in mn) and all(b > a for a, b in zip(mn, mn[1:]))):
        raise BladDanych("zagroda.gwiazdki: maks 1…5, kopii_na_krok ≥ 2, mnozniki rosnące ≥ 1 — po jednym na gwiazdkę")
    O = U["zagroda"].get("offline") or {}
    if not (isinstance(O.get("ulamek"), (int, float)) and 0 < O["ulamek"] <= 1
            and isinstance(O.get("maks_h"), (int, float)) and isinstance(O.get("maks_h_drzewko"), (int, float))
            and 0 < O["maks_h"] <= O["maks_h_drzewko"] <= 24
            and isinstance(O.get("min_s"), int) and O["min_s"] >= 0
            and isinstance(O.get("zapis_co_s"), int) and 5 <= O["zapis_co_s"] <= 300
            and isinstance(O.get("kwota_naraz"), int) and O["kwota_naraz"] >= 1
            and isinstance(O.get("okno_od_s"), int) and O["okno_od_s"] >= O["min_s"]
            and isinstance(O.get("cel"), str) and re.match(r"^[A-Za-z0-9_]{1,40}$", O["cel"])):
        raise BladDanych("zagroda.offline: ulamek (0, 1], 0 < maks_h ≤ maks_h_drzewko ≤ 24, min_s ≥ 0, zapis_co_s 5…300, "
                         "kwota_naraz ≥ 1, okno_od_s ≥ min_s, cel (litery, cyfry, _)")
    if not (isinstance(DR.get("atrybut_offline"), str) and DR["atrybut_offline"]):
        raise BladDanych("drzewko.atrybut_offline: brak nazwy atrybutu gracza (węzeł SLEEPY PEN, D-286)")
    # 22.12.2026 (Karol): węzły jajek (LUCKY EGGS, LUCKY NEST, TWIN YOLK) i drużyny (PET BOND, MERGE DEAL)
    for k in ("atrybut_szczescia", "atrybut_gniazda", "atrybut_blizniaka", "atrybut_wiezi", "atrybut_laczenia"):
        if not (isinstance(DR.get(k), str) and DR[k]):
            raise BladDanych("drzewko.%s: brak nazwy atrybutu gracza" % k)
    for k, maks in (("szczescie_maks", 200), ("blizniak_maks", 100), ("wiez_maks", 200), ("rabat_laczenia_maks", 90)):
        if not (isinstance(DR.get(k), (int, float)) and 0 <= DR[k] <= maks):
            raise BladDanych("drzewko.%s musi być liczbą w 0…%d" % (k, maks))
    GN = DR.get("gniazdo_co")
    if not (isinstance(GN, list) and GN and all(isinstance(n, int) and n >= 2 for n in GN)
            and all(b < a for a, b in zip(GN, GN[1:]))):
        raise BladDanych("drzewko.gniazdo_co: malejące liczby całkowite ≥ 2, po jednej na poziom węzła LUCKY NEST")
    nry = {r["id"]: i for i, r in enumerate(U["rzadkosci"])}
    if DR.get("gniazdo_od") not in nry or nry[DR["gniazdo_od"]] < 1:
        raise BladDanych("drzewko.gniazdo_od: id rzadkości, od której w górę liczą się LUCKY EGGS i LUCKY NEST")
    if not (isinstance(U["limity"].get("pety_dodatkowe"), int) and 1 <= U["limity"]["pety_dodatkowe"] <= 4):
        raise BladDanych("limity.pety_dodatkowe: ile petów poza pierwszym mieści drużyna (1…4)")
    LC = U["licznik_ceny"]
    if LC["tryb"] not in TRYBY_LICZNIKA:
        raise BladDanych("licznik_ceny.tryb %r spoza %s" % (LC["tryb"], TRYBY_LICZNIKA))
    jajka = szanse_i_cena(U)
    premium = jajka_premium(U)          # D-332 (24.12.2026): jajko za Robuxy — poza listą jajek za Rybki
    zrodla_premium = {j["id"]: j for j in U.get("jajka_premium") or []}
    jajko_peta = {pid: j["id"] for j in jajka for pid in j["pula"]}
    jajko_peta.update({s["pet"]: j["id"] for j in premium for s in j["szanse"]})
    stawki = stawki_zagrody(U, jajko_peta)
    sprzedaz, _zwroty = ceny_sprzedazy(U, jajka)
    sprzedaz.update({s["pet"]: zrodla_premium[j["id"]]["sprzedaz_kopii"] for j in premium for s in j["szanse"]})
    # D-292 (16.12.2026): cena łączenia w Rybkach, po jednej na gwiazdkę
    laczenie = ceny_laczenia(U, jajka + [dict(j, podloga_ceny=zrodla_premium[j["id"]]["podloga_laczenia"])
                                         for j in premium])
    D = {
        "wersja": 2,
        "kontener": U["kontener"],
        "prefiks": U["prefiks"],
        "rzadkosci": U["rzadkosci"],
        "pety": [dict({k: v for k, v in p.items() if k not in ("zastepczy_rig", "siatki")}, jajko=jajko_peta[p["id"]],
                      rybki_s=stawki[p["id"]], sprzedaz=sprzedaz[p["id"]], cena_laczenia=laczenie[p["id"]])
                 for p in U["pety"]],
        "jajka": jajka,
        "jajkaPremium": premium,
        "licznik_ceny": {"tryb": LC["tryb"]},
        "zywioly": {k: {kk: z[kk] for kk in ("nazwa", "opis", "pasywki", "zaklecie") if kk in z}
                    for k, z in U["zywioly"].items()},
        "statystyki": U["statystyki"],
        "kolejnosc_statystyk": KOLEJNOSC_STATYSTYK,
        "rigi": {p["id"]: nazwa_rigu(p["id"], U) for p in U["pety"]},
        "zagroda": U["zagroda"],
        "sprzedaz": {k: v for k, v in U["sprzedaz"].items() if not k.startswith("_")},
        "wyklucie": U["wyklucie"],
        "pet_przy_graczu": U["pet_przy_graczu"],
        "rozmiar_w_swiecie": {"mnoznik": RW["mnoznik"]},
        "efekty_rzadkosci": {k: v for k, v in U["efekty_rzadkosci"].items() if not k.startswith("_")},
        "limity": U["limity"],
        "teksty": U["teksty"],
        "ukrycie": U["ukrycie"],
        "stan_gracza": U["stan_gracza"],
        "atrybuty_gracza": U["atrybuty_gracza"],
        "drzewko": {k: v for k, v in DR.items() if not k.startswith("_")},
        "polozenia": polozenia(U),
    }
    return D


def dane_z_przypadkami():
    D = podstawa()
    D["przypadki"] = LP.przypadki(D)
    bez = {k: v for k, v in D.items() if k != "skrot"}
    D["skrot"] = hashlib.sha1(json.dumps(bez, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:12]
    return D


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


def _luau(v, wciecie=1):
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
    return "{\n" + "".join(tab + c + ",\n" for c in czesci) + "\t" * (wciecie - 1) + "}"


def _bez_opisow(v):
    """Pola „_…” z ustawień to notatki dla ludzi — do modułu Luau nie idą (limit 200 000 znaków, 24.12.2026)."""
    if isinstance(v, dict):
        return {k: _bez_opisow(x) for k, x in v.items() if not (isinstance(k, str) and k.startswith("_"))}
    return [_bez_opisow(x) for x in v] if isinstance(v, (list, tuple)) else v


STRAZNIK = 'if not game:GetService("RunService"):IsStudio() then\n\treturn {}\nend\n\nreturn '


def luau_danych(D):
    naglowek = ("--[[\n\tDanePetow — WYGENEROWANE przez swiat/pety_proba/dane_petow.py z ustawienia.json, tools/walka/progresja.py,\n"
                "\tznaczników mapy bazaru (zagroda) i modeli petów swiat/postacie. NIE EDYTUJ RĘCZNIE: zmień źródło i uruchom\n"
                "\tpython -B swiat/pety_proba/dane_petow.py (testy i zbuduj.py --sucho pilnują aktualności). Status: propozycja.\n]]\n")
    return naglowek + STRAZNIK + _luau(_bez_opisow(D)) + "\n"


def luau_rigu(R):
    if R.get("siatki") and R.get("glowa"):
        return ("--[[\n\t%s — rig gładkiego peta (D-341): kości i klipy z modelu swiat/postacie (%s, skala %s), wygląd z siatek\n"
                "\tReplicatedStorage/PetySiatki/%s (swiat/pety_proba/pety_siatki.py). WYGENEROWANY przez swiat/pety_proba/dane_petow.py.\n"
                "\tUkład jak w rigach z klocków (przód −Z, początek = ziemia pod petem). NIE EDYTUJ RĘCZNIE.\n]]\n"
                % (nazwa_rigu(R["id"]), R["id"], _liczba(R["skala"]), R["id"]) + STRAZNIK + _luau(R) + "\n")
    if R.get("siatki"):
        return ("--[[\n\t%s — rig peta z siatek Blendera (swiat/postacie/wynik/%s/%s_rig.json, skala %s), WYGENEROWANY przez\n"
                "\tswiat/pety_proba/dane_petow.py. Siatki: ReplicatedStorage/PetySiatki/%s (swiat/pety_proba/pety_siatki.py).\n"
                "\tUkład jak w rigach z klocków (przód −Z, początek = ziemia pod petem). NIE EDYTUJ RĘCZNIE.\n]]\n"
                % (nazwa_rigu(R["id"]), R["id"], R["id"], _liczba(R["skala"]), R["id"]) + STRAZNIK + _luau(R) + "\n")
    naglowek = ("--[[\n\t%s — rig z klocków modelu swiat/postacie (%s, skala %s), WYGENEROWANY przez swiat/pety_proba/dane_petow.py.\n"
                "\tUkład rigu Roblox (przód −Z, początek = ziemia pod postacią). kosci: {nazwa, rodzic, staw xyz, środek xyz,\n"
                "\trozmiar xyz}; czesci: {kość, kształt, nazwa, poz xyz, obrót xyz (rad), rozmiar xyz, kolor, materiał, siatka};\n"
                "\tklipy: klatki co 1/fps s, w wierszu po 6 liczb na kość z listy kosci (przes xyz, obrót xyz). NIE EDYTUJ RĘCZNIE.\n]]\n"
                % (nazwa_rigu(R["id"]), R["id"], _liczba(R["skala"])))
    bez_uwag = {k: v for k, v in R.items() if k != "uwagi"}
    return naglowek + STRAZNIK + _luau(bez_uwag) + "\n"


def luau_zastepczego_rigu(pid, zast):
    """Moduł-odnośnik: pet premium bez własnego modelu używa rigu innego peta (te same klipy i bryły)."""
    return ("--[[\n\t%s — TYMCZASOWO rig peta „%s” (D-332: model 3D peta premium jeszcze nie jest w grze). WYGENEROWANY przez\n"
            "\tswiat/pety_proba/dane_petow.py; gdy pojawi się swiat/postacie/%s.py, generator zapisze tu własny rig.\n"
            "\tNIE EDYTUJ RĘCZNIE.\n]]\n" % (nazwa_rigu(pid), zast, pid)
            + STRAZNIK + 'require(script.Parent:WaitForChild("%s"))\n' % nazwa_rigu(zast))


def wszystkie_pliki():
    """{ścieżka względem zrodla/: tekst} — DanePetow.luau i rigi."""
    D = dane_z_przypadkami()
    U = ustawienia()
    w = {PLIK_DANYCH: luau_danych(D)}
    for mid, R in rigi(U).items():
        w["rigi/%s.luau" % nazwa_rigu(mid, U)] = luau_rigu(R)
    for pid, zast in zastepcze_rigi(U).items():
        w["rigi/%s.luau" % nazwa_rigu(pid, U)] = luau_zastepczego_rigu(pid, zast)
    return D, w


def zapisz():
    D, pliki = wszystkie_pliki()
    os.makedirs(RIGI, exist_ok=True)
    for wzgl, tekst in pliki.items():
        with open(os.path.join(ZRODLA, *wzgl.split("/")), "w", encoding="utf-8", newline="\n") as f:
            f.write(tekst)
    return D, pliki


def aktualny():
    D, pliki = wszystkie_pliki()
    nieaktualne = []
    for wzgl, tekst in pliki.items():
        sciezka = os.path.join(ZRODLA, *wzgl.split("/"))
        if not os.path.isfile(sciezka):
            nieaktualne.append(wzgl)
            continue
        with open(sciezka, encoding="utf-8") as f:
            if f.read() != tekst:
                nieaktualne.append(wzgl)
    return nieaktualne, D, pliki


def main(argv):
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    try:
        if "--sprawdz" in argv:
            zle, D, pliki = aktualny()
            print("DanePetow + %d rigów: %s (skrót %s, przypadków: %d)" % (
                len(pliki) - 1, "aktualne" if not zle else "NIEAKTUALNE: " + ", ".join(zle), D["skrot"],
                sum(len(v) for v in D["przypadki"].values())))
            return 0 if not zle else 1
        D, pliki = zapisz()
        for wzgl, tekst in sorted(pliki.items()):
            print("zapisano swiat/pety_proba/zrodla/%s (%d znaków)" % (wzgl, len(tekst)))
        print("skrót %s" % D["skrot"])
        return 0
    except BladDanych as e:
        print("BŁĄD DANYCH: %s" % e)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
