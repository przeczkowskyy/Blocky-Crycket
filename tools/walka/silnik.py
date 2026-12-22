#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Silnik walki v3 (zmiany po sesji glownej 16.11.2026) — doslowny port w Pythonie modulow Luau z src/server/Walka/.

    python -B tools/walka/silnik.py                      # jedna przykladowa walka (JSON)
    python -B tools/walka/silnik.py --ziarno 7 --klasa mag --wrog straznik_lasu --poziom 5

Port jest DOSLOWNY: ten sam generator liczb (Park-Miller), ta sama kolejnosc rzutow, te same wzory
i zaokraglenia, wiec dla tych samych danych i ziarna daje ten sam dziennik co Luau. Sekcje tego pliku
odpowiadaja modulom Luau (Los, Statystyki, Przeciwnicy, Umiejetnosci, Silnik) i maja te same nazwy funkcji.
Dane (klasy, umiejetnosci, pasywki, efekty, modyfikatory, przeciwnicy, stale) sa w dane_walki.json — jednym
zrodle dla obu jezykow. Opis zasad: tools/walka/ZMIANY_SESJA_1611.md.

Zasady, ktorych silnik pilnuje:
- walka trwa, az zycie jednej strony spadnie do zera; dlugosc wynika tylko ze statystyk i losowosci;
- zadnej minimalnej liczby tur, ostatniego dechu, ciosu rozstrzygajacego ani sciskania czasu;
- ten sam wzor dla gracza, postaci-przeciwnika i potwora (potwor ma klase i punkty statystyk jak postac);
- umiejetnosci aktywne odpalaja sie z MANY (pasek 0..mana_maks), a nie z odnowienia ani z losu;
- jedyny bezpiecznik to bardzo wysoki limit tur (stale.maks_tur), w praktyce nieosiagalny.
"""
import json
import math
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
SCIEZKA_DANYCH = os.path.join(TU, "dane_walki.json")

with open(SCIEZKA_DANYCH, encoding="utf-8") as _plik:
    DANE = json.load(_plik)

STALE = DANE["stale"]
# Karol 18.12 (zadanie: statystyki x10, D-280): punkty statystyk, bron i Pancerz gracza i potworow sa x SKALA; stale
# zycia i polowy zostaja w dawnych jednostkach i wzory mnoza je przez SKALA (lustro Statystyki.SKALA w Luau)
SKALA = STALE["skala_statystyk"]
KLASY = DANE["klasy"]
KLASY_POTWOROW = DANE["klasy_potworow"]
EFEKTY = DANE["efekty"]
ZAKLECIA = DANE["zaklecia"]
UMIEJETNOSCI = DANE["umiejetnosci"]
PASYWNE = DANE["pasywne"]
PASYWKI_BRONI = DANE["pasywki_broni"]
MODYFIKATORY = DANE["modyfikatory"]
MODYFIKATORY_PO_ID = {m["id"]: m for m in MODYFIKATORY}
STATYSTYKI = DANE["statystyki"]
PRZECIWNICY_LISTA = DANE["przeciwnicy"]
PRZECIWNICY = {p["id"]: p for p in PRZECIWNICY_LISTA}

WERSJA_DZIENNIKA = 3
NIESKONCZONOSC = float("inf")
# zamkniete listy pol wejscia (te same w Statystyki.luau i Przeciwnicy.luau)
POLA_POSTACI = ["nazwa", "klasa", "poziom", "statystyki", "bron", "pancerz_przedmiotow", "tarcza", "umiejetnosci",
                "pasywki", "pet", "premie", "poziomy_umiejetnosci"]
POLA_BRONI = ["obrazenia", "zaklecie", "pasywka", "rozrzut"]  # rozrzut: D-269, wlasny rozrzut wykutej broni
POLA_TARCZY = ["blok"]
# rozrzut (D-287, Karol 16.12.2026): statystyki potwora losowane w widelkach +-rozrzut wokol wartosci poziomu
POLA_PRZECIWNIKA = ["potwor", "poziom", "postac", "rozrzut"]


# ---------------------------------------------------------------- Los.luau
MODUL = 2147483647
ZIARNO_GRANICA = 2147483648  # 2^31: dozwolone ziarna to liczby calkowite 0 .. 2^31 - 1


def nowy_los(ziarno):
    stan = int(math.floor(abs(ziarno))) % MODUL
    if stan == 0:
        stan = 20261113

    def los():
        nonlocal stan
        stan = (stan * 48271) % MODUL
        return (stan - 1) / (MODUL - 1)

    for _ in range(8):
        los()
    return los


def zaokraglij(x):
    return int(math.floor(x + 0.5))


def premia(x, polowa):
    # rosnie od 0 do 1 coraz wolniej; przy x == polowa daje 0.5 — kazdy punkt cos daje, ale nic nie przekracza limitu
    return x / (x + polowa)


def miedzy(x, od, do):
    return min(do, max(od, x))


def blad(tekst):
    raise ValueError("Walka: " + tekst)


def liczba(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and v == v and v != NIESKONCZONOSC and v != -NIESKONCZONOSC


def calkowita(v):
    return liczba(v) and math.floor(v) == v


# ---------------------------------------------------------------- Statystyki.luau
def sprawdz_premie(premie, co, strona):
    # pasywki z drzewka i pet: procentowe premie do SZESCIU statystyk (D-055, D-059)
    if premie is None:
        return
    if not isinstance(premie, dict):
        blad("%s strony %s musza byc tabela" % (co, strona))
    for klucz, wartosc in premie.items():
        if klucz not in STATYSTYKI:
            blad("%s strony %s: nieznana statystyka %s" % (co, strona, klucz))
        if not liczba(wartosc) or wartosc < 0 or wartosc > STALE["premia_maks"]:
            blad("%s strony %s: zla wartosc dla %s" % (co, strona, klucz))


def sprawdz_modyfikatory(mod, strona):
    # premie z przedmiotow i wezlow drzewka (sumuje je serwer): zamknieta lista kluczy z granicami z danych
    if mod is None:
        return
    if not isinstance(mod, dict):
        blad("premie strony %s musza byc tabela" % strona)
    for klucz, wartosc in mod.items():
        spec = MODYFIKATORY_PO_ID.get(klucz) if isinstance(klucz, str) else None
        if spec is None:
            blad("premie strony %s: nieznany modyfikator %s" % (strona, klucz))
        if not liczba(wartosc) or wartosc < spec["min"] or wartosc > spec["max"]:
            blad("premie strony %s: zla wartosc dla %s" % (strona, klucz))


def sprawdz_klucze(t, dozwolone, co, strona):
    # zamknieta lista pol: literowka (np. "premia" zamiast "premie", "pasywki" w broni) nie moze przejsc po cichu —
    # bez tego postac walczylaby bez przedmiotow albo slotow i nikt by tego nie zauwazyl (kontrola 16/17.11)
    for klucz in t:
        if klucz not in dozwolone:
            blad("nieznane pole %s w %s strony %s" % (klucz, co, strona))


def sprawdz_postac(p, strona):
    if not isinstance(p, dict):
        blad("brak opisu postaci strony %s" % strona)
    sprawdz_klucze(p, POLA_POSTACI, "opisie postaci", strona)
    klasa = KLASY.get(p.get("klasa")) if isinstance(p.get("klasa"), str) else None
    if klasa is None:
        blad("nieznana klasa strony %s" % strona)
    poziom = p.get("poziom")
    if not calkowita(poziom) or poziom < 1 or poziom > STALE["poziom_maks"]:
        blad("zly poziom strony %s" % strona)
    st = p.get("statystyki")
    if not isinstance(st, dict):
        blad("brak statystyk strony %s" % strona)
    for nazwa in STATYSTYKI:
        v = st.get(nazwa)
        if not liczba(v) or v < 0 or v > STALE["statystyka_maks"]:
            blad("zla statystyka %s strony %s" % (nazwa, strona))
    for klucz in st:
        if klucz not in STATYSTYKI:
            blad("nieznana statystyka %s strony %s" % (klucz, strona))
    bron = p.get("bron")
    if not isinstance(bron, dict) or not liczba(bron.get("obrazenia")) or bron["obrazenia"] <= 0 \
            or bron["obrazenia"] > STALE["statystyka_maks"]:
        blad("bron strony %s musi miec dodatnie obrazenia" % strona)
    sprawdz_klucze(bron, POLA_BRONI, "broni", strona)
    zaklecie = bron.get("zaklecie")
    if zaklecie is not None and (not isinstance(zaklecie, str) or zaklecie not in ZAKLECIA):
        blad("nieznane zaklecie broni strony %s" % strona)
    rb = bron.get("rozrzut")
    if rb is not None and (not liczba(rb) or rb < 0 or rb > 0.5):
        blad("zly rozrzut broni strony %s" % strona)
    pb = bron.get("pasywka")
    if pb is not None:
        d = PASYWKI_BRONI.get(pb) if isinstance(pb, str) else None
        if d is None:
            blad("nieznana pasywka broni strony %s" % strona)
        if d["klasa"] != "" and d["klasa"] != p["klasa"]:
            blad("pasywka broni %s nie pasuje do klasy strony %s" % (pb, strona))
    pp = p.get("pancerz_przedmiotow")
    if pp is not None and (not liczba(pp) or pp < 0 or pp > STALE["statystyka_maks"]):
        blad("zly pancerz z przedmiotow strony %s" % strona)
    tarcza = p.get("tarcza")
    if tarcza is not None:
        if not klasa["tarcza"]:
            blad("klasa %s nie nosi tarczy (strona %s)" % (klasa["nazwa"], strona))
        if not isinstance(tarcza, dict) or not liczba(tarcza.get("blok")) or tarcza["blok"] < 0 \
                or tarcza["blok"] > STALE["blok_maks"]:
            blad("zla szansa bloku tarczy strony %s" % strona)
        sprawdz_klucze(tarcza, POLA_TARCZY, "tarczy", strona)
    um = p.get("umiejetnosci")
    if um is not None:
        if not isinstance(um, list):
            blad("umiejetnosci strony %s musza byc lista" % strona)
        if len(um) > STALE["maks_slotow"]:
            blad("strona %s ma %d umiejetnosci, a slotow jest najwyzej %d" % (strona, len(um), STALE["maks_slotow"]))
        for i in range(len(um)):
            # slot = umiejetnosc aktywna ALBO pasywna klasy (3 aktywne, 3 pasywne albo dowolna mieszanka)
            u = None
            if isinstance(um[i], str):
                u = UMIEJETNOSCI.get(um[i])
                if u is None:
                    u = PASYWNE.get(um[i])
            if u is None:
                blad("nieznana umiejetnosc strony %s" % strona)
            if u["klasa"] != "" and u["klasa"] != p["klasa"]:
                blad("umiejetnosc %s nie nalezy do klasy strony %s" % (um[i], strona))
            for j in range(i):
                if um[j] == um[i]:
                    blad("umiejetnosc %s dwa razy u strony %s" % (um[i], strona))
    # D-276 (Pawel 14.12.2026): poziomy umiejetnosci z drzewka { id: 1..poziom_umiejetnosci_maks } — tylko dla
    # umiejetnosci w slotach tej strony
    pu = p.get("poziomy_umiejetnosci")
    if pu is not None:
        if not isinstance(pu, dict):
            blad("poziomy umiejetnosci strony %s musza byc tabela" % strona)
        w_slotach = um or []
        for k, v in pu.items():
            if not isinstance(k, str) or k not in w_slotach:
                blad("poziom umiejetnosci spoza slotow strony %s" % strona)
            if not calkowita(v) or v < 1 or v > STALE["poziom_umiejetnosci_maks"]:
                blad("zly poziom umiejetnosci %s strony %s" % (k, strona))
    sprawdz_premie(p.get("pasywki"), "pasywki", strona)
    sprawdz_premie(p.get("pet"), "premie peta", strona)
    sprawdz_modyfikatory(p.get("premie"), strona)
    nazwa = p.get("nazwa")
    if nazwa is not None and not isinstance(nazwa, str):
        blad("nazwa strony %s musi byc napisem" % strona)


def zbierz_modyfikatory(zrodla):
    """Suma modyfikatorow z kolejnych zrodel (premie, pasywka broni, pasywki w slotach — w tej kolejnosci), liczona
    po LISCIE kluczy z danych (ta sama kolejnosc dodawania w obu portach), przycieta do granic z danych."""
    m = {}
    for spec in MODYFIKATORY:
        s = 0
        for z in zrodla:
            v = z.get(spec["id"])
            if v is not None:
                s = s + v
        m[spec["id"]] = miedzy(s, spec["min"], spec["max"])
    return m


def podziel_umiejetnosci(um):
    # sloty w kolejnosci: aktywne ida do rotacji many, pasywne daja stale modyfikatory
    # super-umiejetnosci (pole `super`, D-325) nie ida do rotacji many: raz na walke, gdy cel jest oslabiony (akcja)
    lista, aktywne, pasywne, supery = [], [], [], []
    for i in range(len(um)):
        lista.append(um[i])
        if um[i] in PASYWNE:
            pasywne.append(um[i])
        elif UMIEJETNOSCI[um[i]].get("super") is not None:
            supery.append(um[i])
        else:
            aktywne.append(um[i])
    return lista, aktywne, pasywne, supery


def czynnik_poziomu(poziomy, id_um):
    """D-276: kazdy poziom umiejetnosci powyzej 1 to +premia_poziomu_umiejetnosci jej sily (poziom 1 = sila bazowa)."""
    if not poziomy:
        return 1
    lv = poziomy.get(id_um)
    if lv is None or lv <= 1:
        return 1
    return 1 + STALE["premia_poziomu_umiejetnosci"] * (lv - 1)


def bojowe(klasa, poziom, e, obrazenia_broni, zaklecie, pancerz_przedmiotow, blok_tarczy, zrodla, um, poziomy=None):
    """Wspolny wzor dla gracza, postaci-przeciwnika i potwora: efektywne statystyki + przedmioty + modyfikatory
    -> wartosci bojowe. `zrodla` to lista tabel modyfikatorow (bez pasywek ze slotow — te dokladamy tu).
    `poziomy` (D-276): { id umiejetnosci: poziom } — pasywka w slocie ma modyfikatory x czynnik poziomu,
    aktywna moc x czynnik poziomu (moc_umiejetnosci)."""
    lista, aktywne, pasywne, supery = podziel_umiejetnosci(um)
    wszystkie = []
    for z in zrodla:
        wszystkie.append(z)
    for u in pasywne:
        f = czynnik_poziomu(poziomy, u)
        if f == 1:
            wszystkie.append(PASYWNE[u]["modyfikatory"])
        else:
            zr = PASYWNE[u]["modyfikatory"]
            wszystkie.append({spec["id"]: zr[spec["id"]] * f for spec in MODYFIKATORY if spec["id"] in zr})
    # D-320 (Karol 22.12.2026, drzewko): pasywka z polem `zaklecie` (Kumulowanie trucizny) sama zatruwa zwyklym ciosem;
    # bron bez zaklecia bierze je wprost, bron z innym zakleciem ma wtedy oba (zwykly_cios, ten sam rzut)
    zaklecie_slotu = ""
    for u in pasywne:
        z = PASYWNE[u].get("zaklecie") or ""
        if z != "" and zaklecie_slotu == "":
            zaklecie_slotu = z
    if zaklecie == "":
        zaklecie = zaklecie_slotu
    if zaklecie_slotu == zaklecie:
        zaklecie_slotu = ""
    moc_um = {}
    for u in aktywne:
        f = czynnik_poziomu(poziomy, u)
        if f != 1:
            moc_um[u] = f
        # D-320: umiejetnosc na siebie kupiona w drzewku (jest w `poziomy`) daje w slocie takze stale modyfikatory
        # `w_slocie` x czynnik poziomu; potwory i postac wzorcowa (bez poziomow z drzewka) ich nie maja
        zr = UMIEJETNOSCI[u].get("w_slocie")
        if zr and poziomy and poziomy.get(u) is not None:
            wszystkie.append({spec["id"]: zr[spec["id"]] * f for spec in MODYFIKATORY if spec["id"] in zr})
    for u in supery:
        f = czynnik_poziomu(poziomy, u)
        if f != 1:
            moc_um[u] = f
    m = zbierz_modyfikatory(wszystkie)
    # wskrzeszenie (legendarna pasywka, propozycja D-094) — TYLKO ze slotu: nie ma go wsrod modyfikatorow,
    # wiec nie da go ani pasywka broni, ani premia z przedmiotow czy drzewka
    wsk = 0
    for u in pasywne:
        wsk = max(wsk, PASYWNE[u]["wskrzeszenie"])
    polowa = (STALE["polowa_baza"] + STALE["polowa_na_poziom"] * poziom) * SKALA
    zycie = zaokraglij(klasa["mnoznik_zycia"] * ((STALE["zycie_baza"] + STALE["zycie_na_poziom"] * poziom) * SKALA
                                                 + STALE["zycie_za_kondycje"] * e["kondycja"]) * (1 + m["zycie"]))
    p_zr = premia(e["zrecznosc"], polowa)
    zysk = 1 + m["zysk_many"] + STALE["mana_premia_za_aktywna"] * max(0, len(aktywne) - 1)
    return {
        "zycie": max(1, zycie),
        "cios": klasa["mnoznik_ciosu"] * (obrazenia_broni + STALE["sila_za_punkt"] * e["sila"]) * (1 + m["cios"]),
        "cios_zwykly": max(0, 1 + m["cios_zwykly"]),
        "rodzaj_ciosu": klasa["rodzaj_ciosu"],
        "pancerz": klasa["mnoznik_pancerza"] * (STALE["pancerz_za_punkt"] * e["pancerz"] + pancerz_przedmiotow)
                   * (1 + m["pancerz"]),
        "odpornosc": klasa["mnoznik_odpornosci"] * STALE["odpornosc_za_inteligencje"] * e["inteligencja"]
                     * (1 + m["odpornosc"]),
        "unik": miedzy(klasa["unik_baza"] + (klasa["unik_limit"] - klasa["unik_baza"]) * p_zr + m["unik"],
                       0, STALE["unik_maks"]),
        "krytyk": miedzy(STALE["krytyk_baza"] + (STALE["krytyk_limit"] - STALE["krytyk_baza"])
                         * premia(e["szczescie"], polowa) + m["krytyk"], 0, STALE["krytyk_maks"]),
        "mnoznik_krytyka": max(1, klasa["mnoznik_krytyka"] + klasa["kryt_za_zrecznosc"] * p_zr + m["mnoznik_krytyka"]),
        "blok": miedzy(klasa["blok"] + blok_tarczy + m["blok"], 0, STALE["blok_maks"]),
        "moc": max(0, 1 + STALE["moc_maks"] * premia(e["inteligencja"], polowa) + m["moc"]),
        "umiejetnosci": lista,
        "aktywne": aktywne,
        "pasywne": pasywne,
        "supery": supery,
        "zaklecie": zaklecie,
        "zaklecie_slotu": zaklecie_slotu,
        "zysk_many": max(0, zysk),
        "koszt_many": m["koszt_many"],
        "mana_start": miedzy(zaokraglij(m["mana_startowa"]), 0, STALE["mana_maks"]),
        "wskrzeszenie": wsk,
        "moc_umiejetnosci": moc_um,
        "mod": m,
        "efektywne": e,
    }


def wartosci_postaci(p):
    """Szesc statystyk + przedmioty + pasywki + pet + premie -> wartosci bojowe (gracz i postac-przeciwnik)."""
    klasa = KLASY[p["klasa"]]
    poziom = p["poziom"]
    st = p["statystyki"]
    pasywki = p.get("pasywki") or {}
    pet = p.get("pet") or {}
    e = {}
    for nazwa in STATYSTYKI:
        # pasywki z drzewka i pet tylko mnoza statystyki (D-055, D-059)
        z_pasywka = st[nazwa] * (1 + pasywki.get(nazwa, 0))
        v = zaokraglij(z_pasywka * (1 + pet.get(nazwa, 0)))
        # playtest #28 (15.12.2026), jak D-267: dodatnia premia peta daje co najmniej +1 punkt, gdy statystyka > 0
        # Karol 18.12 (statystyki x10): „+1 punkt” to dawny punkt = +SKALA
        if pet.get(nazwa, 0) > 0 and st[nazwa] > 0:
            v = max(v, zaokraglij(z_pasywka) + SKALA)
        e[nazwa] = v
    bron = p["bron"]
    tarcza = p.get("tarcza")
    zrodla = []
    if p.get("premie") is not None:
        zrodla.append(p["premie"])
    if bron.get("pasywka") is not None:
        zrodla.append(PASYWKI_BRONI[bron["pasywka"]]["modyfikatory"])
    um = p.get("umiejetnosci") or []
    w = bojowe(klasa, poziom, e, bron["obrazenia"], bron.get("zaklecie") or "", p.get("pancerz_przedmiotow") or 0,
               tarcza["blok"] if tarcza is not None else 0, zrodla, um, p.get("poziomy_umiejetnosci"))
    w["nazwa"] = p.get("nazwa") or klasa["nazwa"]
    w["rodzaj"] = "postac"
    w["id"] = p["klasa"]
    w["ranga"] = "gracz"
    w["poziom"] = poziom
    if bron.get("rozrzut") is not None:  # D-269: cios broni x (1 - rozrzut ... 1 + rozrzut)
        w["rozrzut_min"] = 1 - bron["rozrzut"]
        w["rozrzut_zakres"] = 2 * bron["rozrzut"]
    return w


# ---------------------------------------------------------------- Przeciwnicy.luau
def skala(para, poziom):
    return para[0] + para[1] * (poziom - 1)


def klasa_potwora(d):
    # potwor ma klase gracza (zwiadowca, mag, wojownik) albo klase tylko dla potworow (np. straznik biomu)
    k = KLASY.get(d["klasa"])
    if k is None:
        k = KLASY_POTWOROW[d["klasa"]]
    return k


def wartosci_potwora(identyfikator, poziom, mnozniki=None):
    # mnozniki (D-287): {statystyka: mnoznik} z losuj_mnozniki albo None (statystyki dokladnie z poziomu)
    d = PRZECIWNICY[identyfikator]
    e = {}
    for nazwa in STATYSTYKI:
        v = skala(d["statystyki"][nazwa], poziom) * SKALA
        if mnozniki is not None:
            v = v * mnozniki[nazwa]
        e[nazwa] = max(0, zaokraglij(v))
    w = bojowe(klasa_potwora(d), poziom, e, skala(d["bron"], poziom) * SKALA, "",
               skala(d["pancerz_przedmiotow"], poziom) * SKALA, d["tarcza"], [d["modyfikatory"]], d["umiejetnosci"])
    w["nazwa"] = d["nazwa"]
    w["rodzaj"] = "potwor"
    w["id"] = d["id"]
    w["ranga"] = d["ranga"]
    w["poziom"] = poziom
    w["losowane"] = mnozniki is not None
    return w


# D-287 (Karol 16.12.2026, pytanie 214): szesc rzutow (kolejnosc STATYSTYKI) z generatora walki przed rzutem
# pierwszego ruchu; bez pola rozrzut nic sie nie losuje i walka jest jak dawniej
ROZRZUT_MAKS = 0.5


def losuj_mnozniki(rozrzut, los):
    m = {}
    for nazwa in STATYSTYKI:
        m[nazwa] = 1 - rozrzut + 2 * rozrzut * los()
    return m


def wartosci_przeciwnika(przeciwnik):
    if not isinstance(przeciwnik, dict):
        blad("brak opisu przeciwnika")
    sprawdz_klucze(przeciwnik, POLA_PRZECIWNIKA, "opisie przeciwnika", "wrog")
    potwor = przeciwnik.get("potwor")
    postac = przeciwnik.get("postac")
    if potwor is not None and postac is not None:
        blad("przeciwnik to potwor ALBO postac, nie oba")
    rozrzut = przeciwnik.get("rozrzut")
    if rozrzut is not None:
        if potwor is None:
            blad("rozrzut statystyk tylko dla potwora")
        if not liczba(rozrzut) or rozrzut < 0 or rozrzut > ROZRZUT_MAKS:
            blad("zly rozrzut statystyk przeciwnika")
    if potwor is not None:
        if not isinstance(potwor, str) or potwor not in PRZECIWNICY:
            blad("nieznany przeciwnik")
        poziom = przeciwnik.get("poziom")
        if not calkowita(poziom) or poziom < 1 or poziom > STALE["poziom_maks"]:
            blad("zly poziom przeciwnika")
        return wartosci_potwora(potwor, poziom)
    if postac is not None:
        sprawdz_postac(postac, "wrog")
        return wartosci_postaci(postac)
    blad("przeciwnik musi miec pole potwor albo postac")


def losuj_lup(strona, wygrana, los):
    # zawsze piec rzutow w tej samej kolejnosci, niezaleznie od wyniku (powtarzalnosc i zgodnosc portow)
    r_zloto, r_dosw, r_token, r_gemy, r_shard = los(), los(), los(), los(), los()
    lup = {"zloto": 0, "doswiadczenie": 0, "tokeny_krainy": 0, "gemy": 0, "shard_ewolucji": 0, "kraina": ""}
    if strona["rodzaj"] != "potwor":
        return lup  # Arena (PvP): nagrody poza zakresem silnika
    d = PRZECIWNICY[strona["id"]]
    L = d["lup"]
    poziom = strona["poziom"]
    lup["kraina"] = d["kraina"]
    dosw = skala(L["doswiadczenie"], poziom)
    if wygrana:
        lup["zloto"] = zaokraglij(skala(L["zloto"], poziom) * (0.8 + 0.4 * r_zloto))
        lup["doswiadczenie"] = zaokraglij(dosw * (0.9 + 0.2 * r_dosw))
        lup["tokeny_krainy"] = L["tokeny"] + (1 if r_token < L["szansa_tokenu"] else 0)
        # D-278 (W2): przy trafieniu tyle sztuk, ile podaje pole gemy (domyslnie 1)
        lup["gemy"] = L.get("gemy", 1) if r_gemy < L["szansa_gemow"] else 0
        # Shard Ewolucji wypada wylacznie ze straznika biomu (D-058); jajek z potworow nie ma wcale (D-060)
        if d["ranga"] == "straznik" and r_shard < L["szansa_sharda"]:
            lup["shard_ewolucji"] = 1
    else:
        lup["doswiadczenie"] = zaokraglij(dosw * STALE["udzial_doswiadczenia_przy_przegranej"])
    return lup


# ---------------------------------------------------------------- Umiejetnosci.luau (mana, ciosy, umiejetnosci, efekty)
def inna(strona):
    return "wrog" if strona == "gracz" else "gracz"


def ma_efekt(stan_strony, typ):
    for ef in stan_strony["efekty"]:
        if ef["typ"] == typ:
            return True
    return False


def wzmocnienie(stan_strony):
    m = 1
    for ef in stan_strony["efekty"]:
        if ef["typ"] == "wzmocnienie":
            m = m + ef["wartosc"]
    return m


def oslona(stan_strony):
    # tarcza z umiejetnosci (Kamienna skora, Bariera): ulamek obrazen, ktory PRZECHODZI (1 - redukcja)
    m = 1
    for ef in stan_strony["efekty"]:
        if ef["typ"] == "oslona":
            m = m * (1 - ef["wartosc"])
    return m


def pancerz_efektywny(walczacy, stan_strony):
    p = walczacy["pancerz"]
    for ef in stan_strony["efekty"]:
        if ef["typ"] == "zdarcie":
            p = p * (1 - ef["wartosc"])
    return p


def unik_efektywny(walczacy, stan_strony):
    u = walczacy["unik"]
    for ef in stan_strony["efekty"]:
        if ef["typ"] == "spowolnienie":
            u = u * (1 - ef["wartosc"])
    return u


def mnoznik_many(w, strona):
    m = w["strony"][strona]["zysk_many"]
    for ef in w["stan"][strona]["efekty"]:
        if ef["typ"] == "spowolnienie":
            m = m * (1 - ef["mana_kara"])
    return m


def dodaj_mane(w, strona, ile):
    s = w["stan"][strona]
    s["mana"] = min(STALE["mana_maks"], s["mana"] + ile)


def po_obronie(w, surowe, rodzaj, cel):
    # Pancerz (fizyczne) i odpornosc na magie (magiczne) to PUNKTY odejmowane od ciosu (D-062), ale obrona nigdy nie
    # zatrzymuje wiecej niz limit_redukcji surowego ciosu — zawsze przechodzi co najmniej (1 - limit) ciosu
    if rodzaj == "fizyczne":
        obrona = pancerz_efektywny(w["strony"][cel], w["stan"][cel])
    else:
        obrona = w["strony"][cel]["odpornosc"]
    return max(surowe * (1 - STALE["limit_redukcji"]), surowe - obrona)


def obrazenia_trafienia(w, cel, surowe, rodzaj, zablokowane):
    """Surowy cios -> (obrazenia, pochloniete): obrona, blok (czesc_przez_blok), tarcza procentowa celu.
    pochloniete = ile zatrzymala tarcza procentowa (do napisu „TARCZA −n”)."""
    wynik = po_obronie(w, surowe, rodzaj, cel)
    if zablokowane:
        if STALE["czesc_przez_blok"] <= 0:
            return 0, 0
        wynik = wynik * STALE["czesc_przez_blok"]
    obrazenia = max(1, zaokraglij(wynik * oslona(w["stan"][cel])))
    pochloniete = max(0, zaokraglij(wynik) - obrazenia)
    return obrazenia, pochloniete


def wskrzes(w, strona):
    """Wskrzeszenie (propozycja D-094): gdy zycie strony spadlo do zera, a ma w slocie wskrzeszenie, ktorego jeszcze
    nie uzyla — wraca z ulamkiem maks. zycia (bez losowania) i zdarzeniem "wskrzeszenie" zaraz po smiertelnym.
    Dziala raz na walke, takze po smiertelnym tyknieciu trucizny, podpalenia albo krwawienia."""
    s = w["stan"][strona]
    if s["hp"] <= 0 and s["wskrzeszenie"] > 0:
        s["hp"] = max(1, zaokraglij(w["strony"][strona]["zycie"] * s["wskrzeszenie"]))
        s["wskrzeszenie"] = 0
        zdarzenie(w, "wskrzeszenie", strona, strona, STALE["czasy"]["wskrzeszenie"], {"wartosc": s["hp"]})


def lecz(w, strona):
    """Karol 21.12 (zadanie: premie ⚙ bizuterii w walce): leczenie raz na walke (Ankh Dziewieciu Zyc, modyfikatory
    leczenie_prog i leczenie; stan "leczenie" = prog albo 0) — gdy ZYWA strona po obrazeniach (takze od tykniecia) ma
    mniej niz prog x maks. zycia, wraca jej leczenie x maks. zycia (do maks.), bez losowania; zdarzenie "leczenie"
    z wartosc = ile zycia wrocilo. Wola sie zaraz po wskrzes (kazde dziala raz, niezaleznie)."""
    s = w["stan"][strona]
    if (s.get("leczenie") or 0) > 0 and s["hp"] > 0:
        W = w["strony"][strona]
        if s["hp"] < W["zycie"] * s["leczenie"]:
            przed = s["hp"]
            s["hp"] = min(W["zycie"], s["hp"] + max(1, zaokraglij(W["zycie"] * W["mod"]["leczenie"])))
            s["leczenie"] = 0
            zdarzenie(w, "leczenie", strona, strona, STALE["czasy"]["leczenie"], {"wartosc": s["hp"] - przed})


def przyjmij(w, cel, obrazenia):
    # zycie schodzi o obrazenia; zywy cel laduje mane proporcjonalnie do utraconego ULAMKA maks. zycia
    s = w["stan"][cel]
    stracone = min(s["hp"], obrazenia)
    s["hp"] = s["hp"] - stracone
    if stracone > 0 and s["hp"] > 0:
        zycie = w["strony"][cel]["zycie"]
        dodaj_mane(w, cel, zaokraglij(STALE["mana_za_obrazenia"] * 100 * stracone / zycie * mnoznik_many(w, cel)))
    return stracone


def zdarzenie(w, typ, kto, cel, trwa, pola):
    z = {
        "typ": typ, "kto": kto, "cel": cel,
        "obrazenia": 0, "pochloniete": 0, "rodzaj": "", "umiejetnosc": "", "efekt": "",
        "krytyk": False, "wartosc": 0, "tury": 0, "stosy": 0,
        "t": w["czas"] / 100, "trwa": trwa / 100,
    }
    for k in ("obrazenia", "pochloniete", "rodzaj", "umiejetnosc", "efekt", "krytyk", "wartosc", "tury", "stosy"):
        if k in pola:
            z[k] = pola[k]
    z["hp_gracz"] = w["stan"]["gracz"]["hp"]
    z["hp_wrog"] = w["stan"]["wrog"]["hp"]
    z["mana_gracz"] = w["stan"]["gracz"]["mana"]
    z["mana_wrog"] = w["stan"]["wrog"]["mana"]
    w["czas"] = w["czas"] + trwa
    w["dziennik"].append(z)
    return z


def naloz_efekt(w, zrodlo, cel, id_efektu, moc, trafienie, limit_x=1):
    # limit_x (D-320): limit tarczy i wzmocnienia rosnie z poziomem umiejetnosci z drzewka (+5% na poziom, polowa
    # przyrostu mocy; tarcza 60% -> najwyzej 72% na poziomie 5) — bez tego STONE SKIN i
    # BARRIER dobijaly do limitu juz na poziomie 1 i kolejne poziomy nic nie dawaly (potwory: 1)
    E = EFEKTY[id_efektu]
    A = w["strony"][zrodlo]
    D = w["strony"][cel]
    s = w["stan"][cel]
    trwa = E["trwa"]
    if E["mod_trwania"] != "":
        trwa = trwa + zaokraglij(A["mod"][E["mod_trwania"]])
    stary = -1
    for i in range(len(s["efekty"])):
        if stary == -1 and s["efekty"][i]["id"] == id_efektu:
            stary = i
    nowy = {"id": id_efektu, "typ": E["typ"], "trwa": trwa, "od_tury": w["tura"], "wartosc": E["wartosc"],
            "tick": 0, "stosy": 1, "rodzaj": E["rodzaj"], "mana_kara": E["mana_kara"]}
    pokaz = 0
    if E["typ"] == "obrazenia_w_czasie":
        sila = 1
        if E["mod_sily"] != "":
            sila = sila + A["mod"][E["mod_sily"]]
        if E["sila"] == "cios":
            jeden = A["cios"] * E["udzial"] * moc * sila           # trucizna: od ciosu atakujacego
        elif E["sila"] == "zycie_celu":
            jeden = min(D["zycie"] * E["udzial"] * moc, A["cios"] * E["limit_ciosu"]) * sila  # podpalenie: od zycia celu
        else:
            jeden = trafienie * E["udzial"] * sila                 # krwawienie: od ciosu, ktory je nalozyl
        nowy["tick"] = max(1, zaokraglij(jeden))
        maks = E["stosy_maks"]
        if E["mod_stosow"] != "":
            maks = maks + math.floor(A["mod"][E["mod_stosow"]])
        if stary != -1:
            nowy["stosy"] = min(maks, s["efekty"][stary]["stosy"] + 1)
        pokaz = nowy["tick"] * nowy["stosy"]
    elif E["typ"] == "oslona" or E["typ"] == "wzmocnienie":
        nowy["wartosc"] = min(E["limit"] * limit_x, E["wartosc"] * moc)
        pokaz = zaokraglij(nowy["wartosc"] * 100)
    else:
        pokaz = zaokraglij(E["wartosc"] * 100)
    if stary != -1:
        s["efekty"][stary] = nowy  # ten sam efekt odswieza sile i czas (trucizna dodaje przy tym stos)
    else:
        s["efekty"].append(nowy)
    zdarzenie(w, "efekt_nalozony", zrodlo, cel, STALE["czasy"]["efekt_nalozony"],
              {"efekt": id_efektu, "wartosc": pokaz, "tury": trwa, "stosy": nowy["stosy"]})


def podpal_krytykiem(w, kto, cel, r_kryt, szansa_krytyka, obrazenia):
    """Karol 21.12 (zadanie: premie ⚙ bizuterii w walce): podpalenie przy krytyku (Oko Sfinksa, modyfikator
    podpalenie_kryt) BEZ nowego rzutu — krytyk padl, bo r_kryt < szansa_krytyka, wiec r_kryt < szansa_krytyka x
    podpalenie_kryt zachodzi z prawdopodobienstwem podpalenie_kryt (1 = kazdy krytyk)."""
    p = w["strony"][kto]["mod"].get("podpalenie_kryt") or 0
    if p > 0 and w["stan"][cel]["hp"] > 0 and r_kryt < szansa_krytyka * p:
        naloz_efekt(w, kto, cel, "podpalenie", 1, obrazenia)


def zwykly_cios(w, kto, cel):
    A = w["strony"][kto]
    D = w["strony"][cel]
    # zawsze piec rzutow w tej samej kolejnosci
    r_rozrzut, r_unik, r_blok, r_kryt, r_zakl = w["los"](), w["los"](), w["los"](), w["los"](), w["los"]()
    rozrzut = A.get("rozrzut_min", STALE["rozrzut_min"]) + A.get("rozrzut_zakres", STALE["rozrzut_zakres"]) * r_rozrzut
    if r_unik < unik_efektywny(D, w["stan"][cel]):
        typ = "unik"
    elif r_blok < D["blok"]:
        typ = "blok"
    elif r_kryt < A["krytyk"]:
        typ = "krytyk"
    else:
        typ = "cios"
    zysk = zaokraglij(STALE["mana_za_cios"] * mnoznik_many(w, kto))
    if typ == "unik":
        dodaj_mane(w, kto, zysk)
        zdarzenie(w, "unik", kto, cel, STALE["czasy"]["unik"], {"rodzaj": A["rodzaj_ciosu"]})
        return
    surowe = A["cios"] * A["cios_zwykly"] * rozrzut * wzmocnienie(w["stan"][kto])
    if typ == "krytyk":
        surowe = surowe * A["mnoznik_krytyka"]
    obrazenia, pochloniete = obrazenia_trafienia(w, cel, surowe, A["rodzaj_ciosu"], typ == "blok")
    przyjmij(w, cel, obrazenia)
    dodaj_mane(w, kto, zysk)
    zdarzenie(w, typ, kto, cel, STALE["czasy"][typ],
              {"obrazenia": obrazenia, "pochloniete": pochloniete, "rodzaj": A["rodzaj_ciosu"], "krytyk": typ == "krytyk"})
    wskrzes(w, cel)
    lecz(w, cel)  # Karol 21.12 (zadanie: premie ⚙ bizuterii w walce)
    nalozone = ""
    if w["stan"][cel]["hp"] > 0 and A["zaklecie"] != "" and typ != "blok":
        z = ZAKLECIA[A["zaklecie"]]
        if r_zakl < z["szansa"] + A["mod"]["szansa_zaklecia"]:
            naloz_efekt(w, kto, cel, z["efekt"], 1, obrazenia)
            nalozone = z["efekt"]
    # D-320: drugie zaklecie z pasywki w slocie — ten sam rzut czytany od drugiej strony (bez nowego losowania)
    if w["stan"][cel]["hp"] > 0 and A["zaklecie_slotu"] != "" and typ != "blok":
        z = ZAKLECIA[A["zaklecie_slotu"]]
        if r_zakl >= 1 - (z["szansa"] + A["mod"]["szansa_zaklecia"]):
            naloz_efekt(w, kto, cel, z["efekt"], 1, obrazenia)
            if z["efekt"] == "podpalenie":
                nalozone = z["efekt"]
    # Karol 21.12 (zadanie: premie ⚙ bizuterii w walce): krytyk podpala (podpalenie juz z zaklecia broni — bez drugiego)
    if typ == "krytyk" and nalozone != "podpalenie":
        podpal_krytykiem(w, kto, cel, r_kryt, A["krytyk"], obrazenia)


def uzyj_umiejetnosci(w, kto, cel, id_um, koszt):
    U = UMIEJETNOSCI[id_um]
    A = w["strony"][kto]
    # D-276: moc tej umiejetnosci = moc postaci x czynnik jej poziomu z drzewka (poziom 1 i potwory: x1)
    czynnik = (A.get("moc_umiejetnosci") or {}).get(id_um, 1)
    moc = A["moc"] * czynnik
    # zawsze cztery rzuty + jeden na kazdy efekt, w tej samej kolejnosci
    r_rozrzut, r_unik, r_blok, r_kryt = w["los"](), w["los"](), w["los"](), w["los"]()
    r_efekty = []
    for _ in U["efekty"]:
        r_efekty.append(w["los"]())
    if U["cel"] == "sam":
        zdarzenie(w, "umiejetnosc", kto, kto, U["czas"], {"umiejetnosc": id_um, "wartosc": koszt})
        for i in range(len(U["efekty"])):
            wpis = U["efekty"][i]
            if r_efekty[i] < wpis["szansa"]:
                naloz_efekt(w, kto, kto, wpis["efekt"], moc, 0, (1 + czynnik) / 2)
        return
    D = w["strony"][cel]
    # umiejetnosc na przeciwnika to atak jak kazdy inny: mozna jej uniknac i przyjac ja na blok
    if r_unik < unik_efektywny(D, w["stan"][cel]):
        zdarzenie(w, "unik", kto, cel, U["czas"], {"umiejetnosc": id_um, "rodzaj": U["rodzaj"], "wartosc": koszt})
        return
    zablokowana = r_blok < D["blok"]
    obrazenia, pochloniete, krytyk = 0, 0, False
    if U["mnoznik"] > 0:
        rozrzut = A.get("rozrzut_min", STALE["rozrzut_min"]) + A.get("rozrzut_zakres", STALE["rozrzut_zakres"]) * r_rozrzut
        surowe = A["cios"] * U["mnoznik"] * moc * rozrzut * wzmocnienie(w["stan"][kto])
        krytyk = not zablokowana and r_kryt < A["krytyk"] + U["premia_krytyka"]
        if krytyk:
            surowe = surowe * A["mnoznik_krytyka"]
        obrazenia, pochloniete = obrazenia_trafienia(w, cel, surowe, U["rodzaj"], zablokowana)
        przyjmij(w, cel, obrazenia)
    zdarzenie(w, "blok" if zablokowana else "umiejetnosc", kto, cel, U["czas"],
              {"umiejetnosc": id_um, "obrazenia": obrazenia, "pochloniete": pochloniete,
               "rodzaj": U["rodzaj"], "krytyk": krytyk, "wartosc": koszt})
    wskrzes(w, cel)
    lecz(w, cel)  # Karol 21.12 (zadanie: premie ⚙ bizuterii w walce)
    if w["stan"][cel]["hp"] > 0 and not zablokowana:
        nalozone = ""
        for i in range(len(U["efekty"])):
            wpis = U["efekty"][i]
            if r_efekty[i] < wpis["szansa"]:
                naloz_efekt(w, kto, cel, wpis["efekt"], moc, obrazenia)
                if wpis["efekt"] == "podpalenie":
                    nalozone = wpis["efekt"]
        # Karol 21.12 (zadanie: premie ⚙ bizuterii w walce): krytyczna umiejetnosc podpala (bez drugiego podpalenia)
        if krytyk and nalozone != "podpalenie":
            podpal_krytykiem(w, kto, cel, r_kryt, A["krytyk"] + U["premia_krytyka"], obrazenia)


def koszt_umiejetnosci(walczacy, id_um):
    return miedzy(zaokraglij(UMIEJETNOSCI[id_um]["koszt_many"] * (1 - walczacy["koszt_many"])), 1, STALE["mana_maks"])


def akcja(w, kto, cel):
    """MANA: strona ma pasek 0..mana_maks, ktory rosnie za kazdy wlasny zwykly cios (takze chybiony) i za utracone
    zycie. Na swojej turze: jesli mana >= koszt NASTEPNEJ aktywnej umiejetnosci w rotacji slotow — uzywa jej zamiast
    zwyklego ciosu i placi koszt; inaczej zwykly cios. Rotacja idzie po aktywnych w kolejnosci slotow i wraca na
    poczatek. Pasywne umiejetnosci nie biora udzialu w rotacji (daja stale modyfikatory).
    SUPER-UMIEJETNOSC (D-325): raz na walke, bez many — pierwsza wlasna akcja, gdy zycie celu jest <= `super` jego
    maksimum; dwie w slotach ida w kolejnych turach."""
    A = w["strony"][kto]
    s = w["stan"][kto]
    if s["nastepny_super"] < len(A["supery"]):
        id_um = A["supery"][s["nastepny_super"]]
        if w["stan"][cel]["hp"] <= UMIEJETNOSCI[id_um]["super"] * w["strony"][cel]["zycie"]:
            s["nastepny_super"] = s["nastepny_super"] + 1
            uzyj_umiejetnosci(w, kto, cel, id_um, 0)
            return
    n = len(A["aktywne"])
    if n > 0:
        id_um = A["aktywne"][s["nastepna"]]
        koszt = koszt_umiejetnosci(A, id_um)
        if s["mana"] >= koszt:
            s["mana"] = s["mana"] - koszt
            s["nastepna"] = (s["nastepna"] + 1) % n
            uzyj_umiejetnosci(w, kto, cel, id_um, koszt)
            return
    zwykly_cios(w, kto, cel)


def tykniecia(w, kto):
    # obrazenia w czasie (trucizna, podpalenie, krwawienie) na poczatku tury nosiciela; omijaja Pancerz, odpornosc
    # i tarcze procentowa, nie da sie ich uniknac ani zablokowac
    s = w["stan"][kto]
    for ef in s["efekty"]:
        if ef["typ"] == "obrazenia_w_czasie" and s["hp"] > 0:
            obr = ef["tick"] * ef["stosy"]
            przyjmij(w, kto, obr)
            zdarzenie(w, "efekt_tick", kto, kto, STALE["czasy"]["efekt_tick"],
                      {"efekt": ef["id"], "obrazenia": obr, "rodzaj": ef["rodzaj"], "stosy": ef["stosy"]})
            wskrzes(w, kto)
            lecz(w, kto)  # Karol 21.12 (zadanie: premie ⚙ bizuterii w walce)


def koniec_tury(w, kto):
    # efekt trwa N tur NOSICIELA: na koncu kazdej jego tury traci 1 (oprocz tury, w ktorej go nalozono)
    s = w["stan"][kto]
    zostaja = []
    for ef in s["efekty"]:
        if ef["od_tury"] != w["tura"]:
            ef["trwa"] = ef["trwa"] - 1
        if ef["trwa"] <= 0:
            zdarzenie(w, "efekt_koniec", kto, kto, STALE["czasy"]["efekt_koniec"], {"efekt": ef["id"]})
        else:
            zostaja.append(ef)
    s["efekty"] = zostaja


# ---------------------------------------------------------------- Silnik.luau
def nowy_stan(walczacy):
    # Karol 21.12 (zadanie: premie ⚙ bizuterii w walce): leczenie raz na walke gotowe (= prog zycia), gdy strona ma oba
    # modyfikatory leczenie_prog i leczenie (lustro Silnik.nowyStan)
    prog = walczacy["mod"].get("leczenie_prog") or 0
    ile = walczacy["mod"].get("leczenie") or 0
    return {"hp": walczacy["zycie"], "efekty": [], "mana": walczacy["mana_start"], "nastepna": 0,
            "nastepny_super": 0,
            "wskrzeszenie": walczacy["wskrzeszenie"], "leczenie": prog if prog > 0 and ile > 0 else 0}


def opis_strony(walczacy):
    # D-287 (Karol 16.12.2026, pytanie 214): panel statystyk w walce — szesc statystyk po premiach, widelki zwyklego
    # ciosu (bez obrony celu), szansa krytyka i uniku w procentach; losowane = potwor z rozrzutem statystyk
    e = walczacy["efektywne"]
    cios = walczacy["cios"] * walczacy["cios_zwykly"]
    rmin = walczacy.get("rozrzut_min", STALE["rozrzut_min"])
    rzak = walczacy.get("rozrzut_zakres", STALE["rozrzut_zakres"])
    return {"nazwa": walczacy["nazwa"], "rodzaj": walczacy["rodzaj"], "id": walczacy["id"], "ranga": walczacy["ranga"],
            "poziom": walczacy["poziom"], "zycie": walczacy["zycie"], "mana": walczacy["mana_start"],
            "mana_maks": STALE["mana_maks"],
            "statystyki": {nazwa: e[nazwa] for nazwa in STATYSTYKI},
            "cios_min": zaokraglij(cios * rmin), "cios_max": zaokraglij(cios * (rmin + rzak)),
            "krytyk": zaokraglij(walczacy["krytyk"] * 100), "unik": zaokraglij(walczacy["unik"] * 100),
            "losowane": walczacy.get("losowane") is True}


def symuluj(gracz, przeciwnik, ziarno):
    """symuluj(gracz, przeciwnik, ziarno) -> walka (dziennik v3). Gracz: opis postaci; przeciwnik:
    {"potwor": id, "poziom": n} albo {"postac": opis postaci} (Arena, test lustrzany)."""
    sprawdz_postac(gracz, "gracz")
    A = wartosci_postaci(gracz)
    B = wartosci_przeciwnika(przeciwnik)
    # tylko calkowite ziarno w [0, 2^31): powyzej 2^53 Luau (liczby double) i Python (dokladne int) licza
    # reszte z dzielenia inaczej i dalyby rozne walki — takie ziarno odrzucamy czytelnym bledem
    if not calkowita(ziarno) or ziarno < 0 or ziarno >= ZIARNO_GRANICA:
        blad("ziarno musi byc liczba calkowita od 0 do %d" % (ZIARNO_GRANICA - 1))
    los = nowy_los(ziarno)
    # D-287: potwor ze statystykami w widelkach — szesc rzutow przed rzutem pierwszego ruchu (bez pola: zero rzutow)
    if przeciwnik.get("potwor") is not None and przeciwnik.get("rozrzut") is not None and przeciwnik["rozrzut"] > 0:
        B = wartosci_potwora(przeciwnik["potwor"], przeciwnik["poziom"],
                             losuj_mnozniki(przeciwnik["rozrzut"], los))
    # pasywki „na starcie walki” dzialajace na przeciwnika: zdarcie czesci jego Pancerza na cala walke
    pa, pb = A["pancerz"], B["pancerz"]
    A["pancerz"] = pa * (1 + B["mod"]["pancerz_wroga"])
    B["pancerz"] = pb * (1 + A["mod"]["pancerz_wroga"])
    w = {
        "strony": {"gracz": A, "wrog": B},
        "stan": {"gracz": nowy_stan(A), "wrog": nowy_stan(B)},
        "dziennik": [],
        "czas": STALE["czas_wstepu"],
        "tura": 0,
        "los": los,
    }
    kolej = "gracz" if los() < STALE["szansa_pierwszego_ruchu"] else "wrog"
    zwyciezca = ""
    bezpiecznik = False
    while zwyciezca == "":
        if w["tura"] >= STALE["maks_tur"]:
            # TECHNICZNY bezpiecznik przeciw petli bez konca — w praktyce nieosiagalny (test na wielu ziarnach);
            # rozstrzyga wiekszy procent pozostalego zycia (mnozenie na krzyz, bez dzielenia), remis -> gracz
            bezpiecznik = True
            # float(): Luau mnozy liczby double — przy zyciu rzedu 10^8 iloczyn przekracza 2^53 i jest zaokraglany;
            # dokladne int Pythona mogloby wtedy dac inny znak porownania niz Luau (kontrola 16/17.11)
            if float(w["stan"]["gracz"]["hp"]) * B["zycie"] >= float(w["stan"]["wrog"]["hp"]) * A["zycie"]:
                zwyciezca = "gracz"
            else:
                zwyciezca = "wrog"
            break
        w["tura"] = w["tura"] + 1
        kto = kolej
        cel = inna(kto)
        tykniecia(w, kto)
        if w["stan"][kto]["hp"] <= 0:
            zwyciezca = cel
            break
        if ma_efekt(w["stan"][kto], "ogluszenie"):
            zdarzenie(w, "utrata_tury", kto, kto, STALE["czasy"]["utrata_tury"], {})
        else:
            akcja(w, kto, cel)
            if w["stan"][cel]["hp"] <= 0:
                zwyciezca = kto
                break
        koniec_tury(w, kto)
        kolej = cel
    wygrana = zwyciezca == "gracz"
    lup = losuj_lup(B, wygrana, los)
    czas = w["czas"] + STALE["czas_finalu"]
    return {
        "wersja": WERSJA_DZIENNIKA,
        "ziarno": ziarno,
        "strony": {"gracz": opis_strony(A), "wrog": opis_strony(B)},
        "dziennik": w["dziennik"],
        "wynik": "wygrana" if wygrana else "przegrana",
        "tury": w["tura"],
        "bezpiecznik": bezpiecznik,
        "lup": lup,
        "czesc_przez_blok": STALE["czesc_przez_blok"],
        "czas_wstepu": STALE["czas_wstepu"] / 100,
        "czas_finalu": STALE["czas_finalu"] / 100,
        "czas": czas / 100,
    }


def main():
    import argparse
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.path.insert(0, TU)
    import wzorcowe
    ap = argparse.ArgumentParser(description="Jedna walka silnika v3 (JSON)")
    ap.add_argument("--ziarno", type=int, default=1)
    ap.add_argument("--klasa", default="wojownik", choices=sorted(KLASY))
    ap.add_argument("--wrog", default="lesny_slime", help="id potwora albo klasa (walka postac na postac)")
    ap.add_argument("--poziom", type=int, default=5)
    a = ap.parse_args()
    gracz = wzorcowe.postac(a.klasa, a.poziom)
    if a.wrog in KLASY:
        przeciwnik = {"postac": wzorcowe.postac(a.wrog, a.poziom)}
    else:
        przeciwnik = {"potwor": a.wrog, "poziom": a.poziom}
    print(json.dumps(symuluj(gracz, przeciwnik, a.ziarno), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
