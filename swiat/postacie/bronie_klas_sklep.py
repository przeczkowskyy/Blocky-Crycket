#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bronie Maga i Zwiadowcy (pula Lv 1–10, D-142 / D-167), miecze Wojownika (pula_wojownika.bronie_do_gry, D-207
etap 3, 2.12.2026) i bronie setów Bagna i Dżungli (bronie_setow.bronie_do_gry, 3.12.2026) jako PRZEDMIOTY GRY ->
bronie_klas_sklep.json.
Status: propozycja; LICZBY ROBOCZE (cena, wymagany poziom, statystyki) — do zmiany kalkulatorem balansu.

    python -B swiat/postacie/bronie_klas_sklep.py             # zapisuje bronie_klas_sklep.json
    python -B swiat/postacie/bronie_klas_sklep.py --sprawdz   # kod 1, gdy plik jest nieaktualny albo dane się nie zgadzają

Drugi katalog obok sklep_przedmioty.json (ten zostaje bez zmian: jego testy i symulacja przejścia liczą komplety
stopni, a pula idzie według poziomu). Wpis ma te same pola co katalog sklepu (umowa: sklep_przedmioty.json →
„umowa”), plus:
  - pula = "Lv 1-10"; akcesorium = nazwa modelu w ReplicatedStorage/BronieKlas (Accessory z bronie_klas_roblox.py);
  - ikona_roblox = obraz z ikony_broni.json (wgrany 27.11.2026); chwyt, lapa — z bronie_klas.py;
  - czesci = [] — broń nie ma brył przymierzalni; na postaci zakłada się akcesorium z BronieKlas;
  - rodzaj = rodzaj broni (D-222, swiat/postacie/kot_bronie.py: miecz, topor, mlot, dzida, sztylet, proca, luk,
    kostur) — według niego aktor walki gra ruch ataku (cięcie, rąbnięcie, pchnięcie, strzał z procy i łuku);
  - miecze Wojownika: ikona = render z Blendera (wynik/pula_wojownika_<zestaw>/ikony, w Roblox jeszcze nie wgrana:
    ikona_roblox = null — okna rysują kafelek z nazwą), kot = korekta chwytu kota z ekwipunek.json zestawu (dla
    przymierzalni, swiat/stroje_proba/dane.py; bronie Maga i Zwiadowcy mają ją w wynik/bronie_klas/ekwipunek.json).
  - bronie setów (3.12.2026, zlecenie Pawła 2.12 i Karola 3.12): stopień krainy (bagno nr 2, dzungla nr 3), pula
    „Bagno, Lv 11-20” / „Dżungla, Lv 21-30” (kowal: kilka broni w jednym stopniu, według poziomu — jak pula Lv 1–10,
    dzięki temu kuźnia ma je w puli swojej krainy), ikona_roblox = ikona z UI (ikony_zestawow.json z 29.11,
    epickie Bagna: bronie_setow_ikony.json), kot = korekta chwytu z wynik/bronie_<kraina>/ekwipunek.json, do tego
    rzadkosc (zwykly / epicki), set (nazwa setu z notatki — premii za komplet gra jeszcze nie liczy, zestaw = null)
    i kraina. Łuk Zwiadowcy jest bronią główną: slot Weapon, lewa łapa (jak łuki puli Lv 1–10).
Tarcze Wojownika (3.12.2026, tarcze_gra.py): slot OffHand, chwyt „tarcza” (lewa łapa kota, LeftGripAttachment), rodzaj „tarcza”
(nie ruch ataku), pula krainy i stopień krainy jak bronie setów; 9 tarcz krain (w tym dwie legendarne z efektami) w tym katalogu
— kuźnia bierze je z puli klasa × slot OffHand × kraina — i Skrzydło Smoka Burzy (Unique) w katalogu Unique. Łańcuch kontroli
„poziom, cena i moc rosną” liczony osobno dla slotu Weapon i OffHand.
Stopień: pula Lv 1–10 leży w stopniu leśnym (nr 1) — kowal i okna liczą stopnie (zakładanie po kupnie, zakładki), a
w jednym stopniu kolejność idzie według wymaganego poziomu.

Liczby robocze: prosta interpolacja po poziomie między bronią startową (Lv 1, Broń +0), leśną (Lv 7: Broń +2,
350 Rybek, Mag 500) i bagienną (Lv 15: Broń +4, 850 Rybek, Mag 1100) z katalogu sklepu; Mag dostaje Inteligencję
jak jego kostury, Zwiadowca Szczęście jak jego łuki; waga ulepszeń jak u broni klasy (Mag 1,75, Zwiadowca 1).
Czyta: bronie_klas.py (BRONIE, ZESTAWY), ikony_broni.json, sklep_przedmioty.json (stopnie, statystyki). Bez Blendera.
"""
import json
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

WYNIK = os.path.join(TU, "bronie_klas_sklep.json")
# bronie z efektami — Unique (i później legendy) z bronie_gladkie_unique.bronie_do_gry(), 3.12.2026: OSOBNY katalog,
# którego kowal i kuźnia nie czytają (Unique nie są sprzedawane, kuźnia ma szanse.unique.aktywne = false) — czyta go
# przymierzalnia (swiat/stroje_proba/dane.py), żeby broń dało się założyć i zobaczyć efekty
WYNIK_UNIQUE = os.path.join(TU, "bronie_unique_sklep.json")
IKONY = os.path.join(TU, "ikony_broni.json")
KATALOG_SKLEPU = os.path.join(TU, "sklep_przedmioty.json")
STOPIEN = "las"
KONTENER = "ReplicatedStorage/BronieKlas"

# LICZBY ROBOCZE: id -> (wymagany poziom, cena w Rybkach, baza +0, krok za ulepszenie)
LICZBY = {
    "mag_rozdzka_z_patyka": (1, 50, {"bron": 1}, {"bron": 1, "Intelligence": 1}),
    "mag_kostur_z_miotly": (3, 175, {"bron": 1, "Intelligence": 1}, {"bron": 1, "Intelligence": 1}),
    "mag_walek_czarodziejski": (5, 325, {"bron": 2, "Intelligence": 1}, {"bron": 1, "Intelligence": 1}),
    "mag_rozdzka_ze_swieczki": (7, 500, {"bron": 2, "Intelligence": 2}, {"bron": 1, "Intelligence": 1}),
    "mag_kostur_ucznia": (10, 725, {"bron": 3, "Intelligence": 3}, {"bron": 1, "Intelligence": 1}),
    "zwiad_proca_z_galezi": (1, 35, {"bron": 1}, {"bron": 1}),
    "zwiad_luk_z_wieszaka": (3, 125, {"bron": 1, "Luck": 1}, {"bron": 1}),
    "zwiad_noz_do_masla": (5, 225, {"bron": 2, "Luck": 1}, {"bron": 1}),
    "zwiad_sztylet_z_szyszki": (7, 350, {"bron": 2, "Luck": 2}, {"bron": 1}),
    "zwiad_luk_tropiciela": (10, 550, {"bron": 3, "Luck": 2}, {"bron": 1}),
    # Wojownik (2.12.2026): Siła jak u broni Wojownika; poziomy i ceny jak u Zwiadowcy, trochę drożej
    "kot_rycerz_podworkowy_miecz": (1, 40, {"bron": 1}, {"bron": 1}),
    "kot_rycerz_targowy_miecz": (3, 150, {"bron": 1, "Strength": 1}, {"bron": 1}),
    "kot_rycerz_kuchenny_miecz": (5, 275, {"bron": 2, "Strength": 1}, {"bron": 1}),
    "kot_rycerz_mleczarz_miecz": (7, 425, {"bron": 2, "Strength": 2}, {"bron": 1}),
    "kot_rycerz_giermek_miecz": (10, 650, {"bron": 3, "Strength": 2}, {"bron": 1}),
    # bronie setów Bagna (3.12.2026): sety 1–3 na Lv 11 / 13 / 15, epicki na Lv 18; ceny między pulą Lv 1–10
    # (Lv 10: 550–725) a dawnymi broniami Bagna (Lv 15: 850, Mag 1100); Broń +4…+6 jak dawne bronie krainy
    "bagno_miecz_z_wiosla": (11, 800, {"bron": 4, "Strength": 2}, {"bron": 1}),
    "bagno_miecz_z_huby": (13, 950, {"bron": 4, "Strength": 3}, {"bron": 1}),
    "bagno_komarza_szpada": (15, 1100, {"bron": 5, "Strength": 3}, {"bron": 1}),
    "bagno_zebata_szabla": (18, 1500, {"bron": 6, "Strength": 4}, {"bron": 1, "Strength": 1}),
    "bagno_proca_z_drewna": (11, 700, {"bron": 4, "Luck": 2}, {"bron": 1}),
    "bagno_trzcinowy_luk": (13, 850, {"bron": 4, "Luck": 3}, {"bron": 1}),
    "bagno_luk_wazki": (15, 1000, {"bron": 5, "Luck": 3}, {"bron": 1}),
    "bagno_luk_rechotka": (18, 1400, {"bron": 6, "Luck": 4}, {"bron": 1, "Luck": 1}),
    "bagno_wedka_czarodzieja": (11, 900, {"bron": 4, "Intelligence": 3}, {"bron": 1, "Intelligence": 1}),
    "bagno_kostur_zarodnikow": (13, 1100, {"bron": 4, "Intelligence": 4}, {"bron": 1, "Intelligence": 1}),
    "bagno_kostur_swietlikow": (15, 1300, {"bron": 5, "Intelligence": 4}, {"bron": 1, "Intelligence": 1}),
    "bagno_kostur_bulgotnika": (18, 1800, {"bron": 6, "Intelligence": 5}, {"bron": 1, "Intelligence": 1}),
    # bronie setów Dżungli (3.12.2026): sety 1–3 na Lv 21 / 23 / 25, epicki na Lv 28
    "dzungla_maczeta_turysty": (21, 1700, {"bron": 7, "Strength": 4}, {"bron": 1}),
    "dzungla_ananasowy_miecz": (23, 1900, {"bron": 7, "Strength": 5}, {"bron": 1}),
    "dzungla_pierzasta_szabla": (25, 2100, {"bron": 8, "Strength": 5}, {"bron": 1}),
    "dzungla_ostrze_slonca": (28, 2700, {"bron": 9, "Strength": 6}, {"bron": 1, "Strength": 1}),
    "dzungla_luk_z_mapa": (21, 1600, {"bron": 7, "Luck": 4}, {"bron": 1}),
    "dzungla_bananowy_luk": (23, 1800, {"bron": 7, "Luck": 5}, {"bron": 1}),
    "dzungla_teczowy_luk": (25, 2000, {"bron": 8, "Luck": 5}, {"bron": 1}),
    "dzungla_luk_jaguara": (28, 2600, {"bron": 9, "Luck": 6}, {"bron": 1, "Luck": 1}),
    "dzungla_kij_do_selfie": (21, 2000, {"bron": 7, "Intelligence": 5}, {"bron": 1, "Intelligence": 1}),
    "dzungla_kokosowa_laska": (23, 2250, {"bron": 7, "Intelligence": 6}, {"bron": 1, "Intelligence": 1}),
    "dzungla_papuzi_kostur": (25, 2500, {"bron": 8, "Intelligence": 6}, {"bron": 1, "Intelligence": 1}),
    "dzungla_kostur_slonca": (28, 3200, {"bron": 9, "Intelligence": 7}, {"bron": 1, "Intelligence": 1}),
}
WAGA = {"mag": 1.75, "zwiadowca": 1, "wojownik": 1}
# ETAP 2 balansu (11.12.2026, D-242 „przedmioty mają dawać dużo więcej z poziomem”): premia Broń każdej broni katalogu
# (pula, legendy, Unique, broń startowa) × MNOZNIK_BRONI, a obrażenia z samego poziomu gracza o połowę mniejsze
# (tools/walka/wzorcowe.bron_z_poziomu). Liczby w LICZBY i w plikach modeli zostają jak były — mnożenie jest tylko
# tutaj (_mocniejsza_bron), po wszystkich kontrolach łańcucha. Tarcze (blok) bez zmian.
MNOZNIK_BRONI = 5
LAPA = {"luk": "lewa"}
ZACZEP = {"prawa": "RightGripAttachment", "lewa": "LeftGripAttachment"}


class BladDanych(Exception):
    pass


def _json(sciezka):
    with open(sciezka, encoding="utf-8") as f:
        return json.load(f)


def _mocniejsza_bron(przedmioty):
    """Premia Broń (baza i krok) broni × MNOZNIK_BRONI — na kopiach słowników, źródła zostają nietknięte."""
    for p in przedmioty:
        if p["slot"] == "Weapon":
            for pole in ("baza", "krok"):
                p[pole] = {k: (v * MNOZNIK_BRONI if k == "bron" else v) for k, v in p[pole].items()}
    return przedmioty


def _bronie():
    """(id, nazwa, klasa, chwyt, plik ikony, zestaw) z bronie_klas.BRONIE, miecze Wojownika i bronie setów (plik
    ikony None), zestawy klas, {id miecza: (GLB, ekwipunek.json zestawu)} i {id broni setu: wpis bronie_setow}."""
    from swiat.postacie import bronie_klas as BK
    from swiat.postacie import bronie_setow as BS
    from swiat.postacie import pula_wojownika as PW
    miecze = PW.bronie_do_gry()
    sety = BS.bronie_do_gry()
    return (list(BK.BRONIE) + [(m[0], m[1], m[2], m[3], None, m[6]) for m in miecze]
            + [(s["id"], s["nazwa"], s["klasa"], s["chwyt"], None, False) for s in sety], dict(BK.ZESTAWY),
            {m[0]: (m[4], m[5]) for m in miecze}, {s["id"]: s for s in sety})


def _korekta_kota(pid, ekw):
    """Korekta chwytu kota (zaczep, pos, rot) przedmiotu z ekwipunek.json zestawu puli wojownika."""
    for e in _json(ekw)["przedmioty"]:
        if e["id"] == pid:
            c = e["czesci"][0]
            return {"zaczep": c["zaczep"], "pos": list(c["pos"]), "rot": list(c["rot"])}
    raise BladDanych("przedmiot %s: brak w %s" % (pid, os.path.relpath(ekw, REPO)))


def zbierz():
    from swiat.postacie import bronie_setow as BS
    from swiat.postacie import kot_bronie as KB
    bronie, zestawy, miecze, sety = _bronie()
    ikony_setow = BS.ikony_roblox()
    ikony = _json(IKONY)["ikony"]
    KS = _json(KATALOG_SKLEPU)
    nr = {s["id"]: s["nr"] for s in KS["stopnie"]}
    staty = {s[0] for s in KS["statystyki"]}
    if STOPIEN not in nr:
        raise BladDanych("stopień %s spoza katalogu sklepu" % STOPIEN)
    zajete = {p["id"] for p in KS["przedmioty"]}
    ids = [b[0] for b in bronie]
    # liczby broni setów, których modeli jeszcze nie ma (kolejna partia), czekają w LICZBY
    czekajace = {i for i in LICZBY if i.startswith(tuple(k + "_" for k in BS.KRAINY)) and i not in ids}
    if sorted(ids) != sorted(set(LICZBY) - czekajace):
        raise BladDanych("LICZBY ≠ bronie_klas.BRONIE: brak %s, nadmiar %s"
                         % (sorted(set(ids) - set(LICZBY)), sorted(set(LICZBY) - set(ids))))
    przedmioty = []
    for pid, nazwa, klasa, chwyt, plik_ikony, zestaw in bronie:
        if pid in zajete:
            raise BladDanych("przedmiot %s już jest w sklep_przedmioty.json" % pid)
        ik = ikony.get(plik_ikony)
        s = sety.get(pid)
        if s:
            ikona = "assets/processed/ZestawyIkony/%s.png" % s["ikona_klucz"]
            if not os.path.isfile(os.path.join(REPO, ikona)):
                raise BladDanych("broń setu %s: brak ikony z UI %s" % (pid, ikona))
            if s["ikona_klucz"] not in ikony_setow:
                raise BladDanych("broń setu %s: ikona %s nie jest wgrana do Roblox" % (pid, s["ikona_klucz"]))
            if not os.path.isfile(s["ekwipunek"]):
                raise BladDanych("broń setu %s: brak %s (przebuduj.py bronie_%s)" % (
                    pid, os.path.relpath(s["ekwipunek"], REPO), s["kraina"]))
        elif pid in miecze:
            glb, ekw = miecze[pid]
            ikona = os.path.relpath(os.path.join(os.path.dirname(ekw), "..", "ikony", pid + "_ikona.png"),
                                    REPO).replace(os.sep, "/")
            if not os.path.isfile(os.path.join(REPO, ikona)):
                raise BladDanych("miecz %s: brak ikony %s (przebuduj.py pula_wojownika_<zestaw>)" % (pid, ikona))
        elif not ik or not ik.get("obraz") or ik.get("model") != pid:
            raise BladDanych("przedmiot %s: brak wgranej ikony %s w ikony_broni.json" % (pid, plik_ikony))
        poziom, cena, baza, krok = LICZBY[pid]
        for k in list(baza) + list(krok):
            if k not in staty:
                raise BladDanych("przedmiot %s: nieznana statystyka %s" % (pid, k))
        lapa = LAPA.get(chwyt, "prawa")
        stopien = s["stopien"] if s else STOPIEN
        if stopien not in nr:
            raise BladDanych("przedmiot %s: stopień %s spoza katalogu sklepu" % (pid, stopien))
        if s:
            opis = "broń setu %s (%s, %s): model z ikony UI, pojedyncza (premia setu jeszcze nie w grze)" % (
                s["set"], BS.KRAINY[s["kraina"]]["nazwa"], "epicka" if s["rzadkosc"] == "epicki" else "zwykła")
        elif pid in miecze:
            opis = "miecz puli Lv 1-10 (D-207 etap 3): model z arkusza Pawła, pojedynczy"
        else:
            opis = "broń puli Lv 1-10 (D-142, D-167): model z ikony, %s" % ("przedmiot zestawu" if zestaw else
                                                                          "pojedyncza")
        wpis = {
            "id": pid, "nazwa": nazwa, "opis": opis,
            "klasa": klasa, "stopien": stopien, "nr_stopnia": nr[stopien], "slot": "Weapon", "sprzedawany": True,
            "cena": cena, "poziom": poziom, "podstawowy": False, "waga": WAGA[klasa], "baza": baza, "krok": krok,
            "kategoria": "Weapons", "cialo": "dowolne", "klasy": [klasa], "czesc_od": None, "ukrywa": [],
            "zestaw": zestawy[klasa] if zestaw else None, "czesci": [],
            "ikona": ikona if (pid in miecze or s) else "assets/processed/%s.png" % plik_ikony,
            "pula": s["pula"] if s else "Lv 1-10", "akcesorium": pid, "chwyt": chwyt, "lapa": lapa,
            "zaczep": ZACZEP[lapa],
            "ikona_roblox": (ikony_setow[s["ikona_klucz"]]["obraz"] if s else
                             None if pid in miecze else "rbxassetid://%s" % ik["obraz"]),
            "rodzaj": KB.rodzaj(pid, nazwa, chwyt, klasa),
        }
        if s and wpis["rodzaj"] != s["rodzaj"]:
            raise BladDanych("broń setu %s: rodzaj %s w kot_bronie.py, %s w modelu" % (pid, wpis["rodzaj"],
                                                                                      s["rodzaj"]))
        if pid in miecze:
            wpis["kot"] = _korekta_kota(pid, miecze[pid][1])
        if s:
            wpis["kot"] = _korekta_kota(pid, s["ekwipunek"])
            wpis.update({"rzadkosc": s["rzadkosc"], "set": s["set"], "kraina": s["kraina"]})
        przedmioty.append(wpis)
    przedmioty += legendy(nr, staty, {p["id"] for p in przedmioty} | zajete, KB)
    przedmioty += tarcze(nr, staty, {p["id"] for p in przedmioty} | zajete)
    przedmioty += startowe(nr, staty, {p["id"] for p in przedmioty} | zajete, KB)
    for klasa in WAGA:
        # legendy (3.12.2026) leżą na szczycie puli swojej krainy — mocniejsze od pierwszych broni następnej
        # krainy, więc poza łańcuchem; porównane osobno z epicką bronią swojej krainy (legendy()). Tarcze (OffHand)
        # mają własny łańcuch obok broni — poziom, cena i statystyki rosną w obrębie slotu
        for slot in ("Weapon", "OffHand"):
            wl = sorted((p for p in przedmioty if p["klasa"] == klasa and p["slot"] == slot
                         and p.get("rzadkosc") != "legendary" and not p.get("tylko_start")),
                        key=lambda p: p["poziom"])
            for a, b in zip(wl, wl[1:]):
                moc_a, moc_b = sum(a["baza"].values()), sum(b["baza"].values())
                if not (b["poziom"] > a["poziom"] and b["cena"] > a["cena"] and moc_b > moc_a):
                    raise BladDanych("klasa %s: %s → %s — poziom, cena i statystyki mają rosnąć" % (klasa, a["id"],
                                                                                                 b["id"]))
    _mocniejsza_bron(przedmioty)
    # D-285 (Karol 16.12.2026, pytanie 229 b): bronie i tarcze setów Rare (po jednym na klasę w krainie) — rzadkość
    # „rzadki” w katalogu; kuźnia daje je przy rzucie Rare, okna pokazują ramkę Rare (rzadkie_sety.py)
    from swiat.postacie import rzadkie_sety as RS
    znalezione = set()
    for p in przedmioty:
        if RS.rzadka_bron(p["id"]):
            if p.get("rzadkosc") not in (None, "zwykly"):
                raise BladDanych("%s: Rare tylko z broni zwykłej (rzadkie_sety.py)" % p["id"])
            p["rzadkosc"] = RS.RZADKOSC
            znalezione.add(p["id"])
    if znalezione != RS.BRONIE:
        raise BladDanych("rzadkie_sety.BRONIE: brak w katalogu %s" % sorted(RS.BRONIE - znalezione))
    return {"opis": "Bronie Maga, Zwiadowcy i Wojownika (pula Lv 1-10, bronie setów Bagna i Dżungli i ich legendy) "
                    "jako przedmioty gry — drugi katalog obok "
                    "sklep_przedmioty.json, te same pola wpisu. WYGENEROWANE przez swiat/postacie/bronie_klas_sklep.py "
                    "— nie edytować ręcznie. Status: propozycja, LICZBY ROBOCZE.",
            "status": "propozycja", "wersja": 1, "kontener": KONTENER, "przedmioty": przedmioty}


def legendy(nr, staty, zajete, KB):
    """Legendy krain (bronie z efektami, bronie_gladkie_unique.bronie_do_gry() z krainą) → wpisy zwykłego katalogu:
    stopień krainy, pula krainy, rzadkość legendary, sprzedawane jak epickie (kuźnia bierze pulę z katalogu kowala).
    Poziom, cena i statystyki wyżej niż epicka broń tej samej klasy i krainy."""
    from swiat.postacie import bronie_gladkie_unique as BGU
    from swiat.postacie import bronie_setow as BS
    epickie = {}
    for s in BS.bronie_do_gry():
        if s["rzadkosc"] == "epicki":
            epickie[(s["klasa"], s["kraina"])] = s["id"]
    wynik = []
    for e in BGU.bronie_do_gry():
        d, g = e["dane"], e["dane"]["gra"]
        if not g.get("kraina"):
            continue
        pid = d["id"]
        if pid in zajete:
            raise BladDanych("legenda %s już jest w katalogu" % pid)
        for k in list(g["baza"]) + list(g["krok"]):
            if k not in staty:
                raise BladDanych("legenda %s: nieznana statystyka %s" % (pid, k))
        ep = epickie.get((g["klasa"], g["kraina"]))
        if ep and ep in LICZBY:
            pz, cena, baza, _k = LICZBY[ep]
            if not (g["poziom"] > pz and g["cena"] > cena and sum(g["baza"].values()) > sum(baza.values())):
                raise BladDanych("legenda %s: poziom, cena i statystyki mają być wyżej niż epicka %s" % (pid, ep))
        if KB.rodzaj(pid, d["nazwa"], g["chwyt"], g["klasa"]) not in KB.RODZAJE and g["rodzaj"] not in KB.RODZAJE:
            raise BladDanych("legenda %s: nieznany rodzaj %s" % (pid, g["rodzaj"]))
        lapa = LAPA.get(g["chwyt"], "prawa")
        ikona = g.get("ikona_plik") or "swiat/postacie/wynik/bronie_gladkie/%s_ikona.png" % pid
        if not os.path.isfile(os.path.join(REPO, ikona)):
            raise BladDanych("legenda %s: brak ikony %s" % (pid, ikona))
        wynik.append({
            "id": pid, "nazwa": d["nazwa"],
            "opis": "broń legendarnego setu %s (%s): model z ikony arkusza, efekty według swiat/efekty_broni "
                    "(pojedyncza, premia setu jeszcze nie w grze)" % (d.get("set") or "", BS.KRAINY[g["kraina"]]["nazwa"]),
            "klasa": g["klasa"], "stopien": g["kraina"], "nr_stopnia": nr[g["kraina"]], "slot": "Weapon",
            "sprzedawany": True, "cena": g["cena"], "poziom": g["poziom"], "podstawowy": False, "waga": WAGA[g["klasa"]],
            "baza": g["baza"], "krok": g["krok"], "kategoria": "Weapons", "cialo": "dowolne", "klasy": [g["klasa"]],
            "czesc_od": None, "ukrywa": [], "zestaw": None, "czesci": [], "ikona": ikona, "pula": g["pula"],
            "akcesorium": pid, "chwyt": g["chwyt"], "lapa": lapa, "zaczep": ZACZEP[lapa],
            "ikona_roblox": g.get("ikona_roblox"), "rodzaj": g["rodzaj"], "kot": dict(g["kot"]),
            "rzadkosc": "legendary", "set": d.get("set"), "kraina": g["kraina"], "efekty": d["efekty"]})
    return wynik


def startowe(nr, staty, zajete, KB):
    """Broń tylko na start (D-240, Paweł 6.12.2026: Kamień na Kijku — bronie_gladkie_startowe.bronie_do_gry()) →
    wpis zwykłego katalogu ze znacznikiem tylko_start = true: jest w zestawie podstawowym klasy
    (swiat/kowal_proba/ustawienia.json), nie wypada z walk ani z kuźni (kowal_proba/dane.py, kuznia/dane.py pomijają
    znacznik) i stoi poza łańcuchem „poziom, cena i moc rosną” (obok pierwszej broni puli tego samego poziomu)."""
    from swiat.postacie import bronie_gladkie_startowe as BGS
    wynik = []
    for g in BGS.bronie_do_gry():
        pid = g["id"]
        if pid in zajete:
            raise BladDanych("broń startowa %s już jest w katalogu" % pid)
        for k in list(g["baza"]) + list(g["krok"]):
            if k not in staty:
                raise BladDanych("broń startowa %s: nieznana statystyka %s" % (pid, k))
        if g["stopien"] not in nr:
            raise BladDanych("broń startowa %s: stopień %s spoza katalogu sklepu" % (pid, g["stopien"]))
        if KB.rodzaj(pid, g["nazwa"], g["chwyt"], g["klasa"]) != g["rodzaj"]:
            raise BladDanych("broń startowa %s: rodzaj %s w modelu, inny w kot_bronie.py" % (pid, g["rodzaj"]))
        if not os.path.isfile(os.path.join(REPO, g["ikona"])):
            raise BladDanych("broń startowa %s: brak ikony %s" % (pid, g["ikona"]))
        lapa = LAPA.get(g["chwyt"], "prawa")
        wynik.append({
            "id": pid, "nazwa": g["nazwa"],
            "opis": "broń startowa klasy (D-240): model z ikony UI, tylko w zestawie podstawowym — nie wypada z walk "
                    "ani z kuźni",
            "klasa": g["klasa"], "stopien": g["stopien"], "nr_stopnia": nr[g["stopien"]], "slot": "Weapon",
            "sprzedawany": True, "cena": g["cena"], "poziom": g["poziom"], "podstawowy": False,
            "waga": WAGA[g["klasa"]], "baza": g["baza"], "krok": g["krok"], "kategoria": "Weapons", "cialo": "dowolne",
            "klasy": [g["klasa"]], "czesc_od": None, "ukrywa": [], "zestaw": None, "czesci": [], "ikona": g["ikona"],
            "pula": g["pula"], "akcesorium": pid, "chwyt": g["chwyt"], "lapa": lapa, "zaczep": ZACZEP[lapa],
            "ikona_roblox": g["ikona_roblox"], "rodzaj": g["rodzaj"], "kot": dict(g["kot"]), "tylko_start": True})
    return wynik


def _wpis_tarczy(t, nr, staty, stopien):
    """Wpis katalogu dla tarczy Wojownika (tarcze_gra.py): slot OffHand, lewa łapa kota, kot = korekta chwytu."""
    for k in list(t["baza"]) + list(t["krok"]):
        if k not in staty:
            raise BladDanych("tarcza %s: nieznana statystyka %s" % (t["id"], k))
    if not os.path.isfile(t["ikona_plik"] if os.path.isabs(t["ikona_plik"]) else os.path.join(REPO, t["ikona_plik"])):
        raise BladDanych("tarcza %s: brak ikony %s" % (t["id"], t["ikona_plik"]))
    sprzedawana = bool(t["kraina"])
    w = {
        "id": t["id"], "nazwa": t["nazwa"],
        "opis": "tarcza setu %s (%s): model z ikony UI, w lewej łapie kota; premia setu jeszcze nie w grze"
                % (t["zestaw"], t["rzadkosc_zrodlo"]),
        "klasa": t["klasa"], "stopien": stopien, "nr_stopnia": nr[stopien] if stopien else None, "slot": "OffHand",
        "sprzedawany": sprzedawana, "cena": t["cena"], "poziom": t["poziom"], "podstawowy": False, "waga": WAGA[t["klasa"]],
        "baza": t["baza"], "krok": t["krok"], "kategoria": "Weapons", "cialo": "dowolne", "klasy": [t["klasa"]],
        "czesc_od": None, "ukrywa": [], "zestaw": None, "czesci": [], "ikona": t["ikona_plik"], "pula": t["pula"],
        "akcesorium": t["id"], "chwyt": "tarcza", "lapa": "lewa", "zaczep": ZACZEP["lewa"],
        "ikona_roblox": t.get("ikona_roblox"), "rodzaj": "tarcza", "kot": dict(t["kot"]),
        "rzadkosc": t["rzadkosc"], "set": t["zestaw"], "kraina": t["kraina"]}
    if t["efekty"]:
        w["efekty"] = t["efekty"]["efekty"]
    return w


def _tarcze_z_ikonami():
    from swiat.postacie import bronie_efekty_ikony as BEI
    from swiat.postacie import tarcze_gra as TG
    ik = BEI.ikony_roblox()
    wynik = TG.tarcze_do_gry()
    for t in wynik:
        t["ikona_roblox"] = (ik.get(t["id"]) or {}).get("obraz")
    return wynik


def tarcze(nr, staty, zajete):
    """Tarcze Wojownika krain (bez Unique) → wpisy zwykłego katalogu: stopień krainy, pula krainy, sprzedawane (kuźnia
    bierze pulę z katalogu kowala: klasa × slot OffHand × kraina). Legendarne tarcze leżą poza łańcuchem, jak legendy broni
    — porównane z epicką tarczą swojej krainy."""
    wynik = []
    epickie = {}
    tarcze_ = [t for t in _tarcze_z_ikonami() if t["kraina"]]
    for t in tarcze_:
        if t["rzadkosc"] == "epicki":
            epickie[t["kraina"]] = t
    for t in tarcze_:
        if t["id"] in zajete:
            raise BladDanych("tarcza %s już jest w katalogu" % t["id"])
        ep = epickie.get(t["kraina"])
        if t["rzadkosc"] == "legendary" and ep and not (
                t["poziom"] > ep["poziom"] and t["cena"] > ep["cena"] and sum(t["baza"].values()) > sum(ep["baza"].values())):
            raise BladDanych("tarcza %s: poziom, cena i statystyki mają być wyżej niż epicka %s" % (t["id"], ep["id"]))
        wynik.append(_wpis_tarczy(t, nr, staty, t["kraina"]))
    return wynik


def zbierz_unique():
    """Katalog broni z efektami (te same pola wpisu co bronie_klas_sklep.json) — dane z <id>_efekty.json → „gra”."""
    from swiat.postacie import bronie_gladkie_unique as BGU
    KS = _json(KATALOG_SKLEPU)
    staty = {s[0] for s in KS["statystyki"]}
    zajete = {p["id"] for p in KS["przedmioty"]} | {p["id"] for p in wczytaj()["przedmioty"]}
    przedmioty = []
    for e in BGU.bronie_do_gry():
        d, g = e["dane"], e["dane"]["gra"]
        pid = d["id"]
        if g.get("kraina"):
            continue                      # legendy krain: zwykły katalog (legendy())
        if pid in zajete:
            raise BladDanych("broń %s już jest w katalogu kowala" % pid)
        for k in list(g["baza"]) + list(g["krok"]):
            if k not in staty:
                raise BladDanych("broń %s: nieznana statystyka %s" % (pid, k))
        if not g.get("kot"):
            raise BladDanych("broń %s: brak korekty chwytu kota w %s" % (pid, os.path.relpath(e["efekty"], REPO)))
        lapa = LAPA.get(g["chwyt"], "prawa")
        przedmioty.append({
            "id": pid, "nazwa": d["nazwa"],
            "opis": "broń %s (%s): model z ikony arkusza, efekty według swiat/efekty_broni (pojedyncza, premia setu "
                    "jeszcze nie w grze)" % (d.get("set") or "", d["rzadkosc"]),
            "klasa": g["klasa"], "stopien": None, "nr_stopnia": None, "slot": "Weapon", "sprzedawany": False,
            "cena": g.get("cena", 0), "poziom": g["poziom"], "podstawowy": False, "waga": WAGA[g["klasa"]],
            "baza": g["baza"], "krok": g["krok"], "kategoria": "Weapons", "cialo": "dowolne", "klasy": [g["klasa"]],
            "czesc_od": None, "ukrywa": [], "zestaw": None, "czesci": [],
            "ikona": os.path.relpath(os.path.join(BGU.WYNIK, pid + "_ikona.png"), REPO).replace(os.sep, "/"),
            "pula": g["pula"], "akcesorium": pid, "chwyt": g["chwyt"], "lapa": lapa, "zaczep": ZACZEP[lapa],
            "ikona_roblox": g.get("ikona_roblox"), "rodzaj": g["rodzaj"], "kot": dict(g["kot"]),
            "rzadkosc": d["rzadkosc"], "set": d.get("set"), "kraina": g.get("kraina"),
            "efekty": d["efekty"]})
    for t in _tarcze_z_ikonami():
        if t["kraina"]:
            continue                      # tarcze krain: zwykły katalog (tarcze())
        if t["id"] in zajete or any(p["id"] == t["id"] for p in przedmioty):
            raise BladDanych("tarcza %s już jest w katalogu" % t["id"])
        przedmioty.append(_wpis_tarczy(t, {}, staty, None))
    _mocniejsza_bron(przedmioty)
    return {"opis": "Bronie z efektami (Unique, później legendy) jako przedmioty gry — osobny katalog: kowal i kuźnia "
                    "go nie czytają (Unique: pula wspólna wszystkich krain, w kuźni wyłączona — szanse.unique.aktywne "
                    "= false), czyta przymierzalnia. WYGENEROWANE przez swiat/postacie/bronie_klas_sklep.py — nie "
                    "edytować ręcznie. Status: propozycja, LICZBY ROBOCZE.",
            "status": "propozycja", "wersja": 1, "kontener": KONTENER, "przedmioty": przedmioty}


def tekst(dane):
    if TU not in sys.path:
        sys.path.insert(0, TU)
    import nazwy_en                                         # angielskie nazwy przedmiotów (Karol 8.12.2026)
    nazwy_en.dolacz(dane["przedmioty"])
    return json.dumps(dane, ensure_ascii=False, indent=1) + "\n"


def wczytaj():
    """Zapisany katalog broni (kowal, przymierzalnia) — pusta lista, gdy pliku nie ma."""
    if not os.path.isfile(WYNIK):
        return {"przedmioty": []}
    return _json(WYNIK)


def main(argv):
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    try:
        dane = zbierz()
    except BladDanych as e:
        print("BŁĄD DANYCH: %s" % e)
        return 1
    t = tekst(dane)
    try:
        du = zbierz_unique()
    except BladDanych as e:
        print("BŁĄD DANYCH (Unique): %s" % e)
        return 1
    tu = tekst(du)
    if "--sprawdz" in argv:
        ok = os.path.isfile(WYNIK) and open(WYNIK, encoding="utf-8").read() == t
        oku = os.path.isfile(WYNIK_UNIQUE) and open(WYNIK_UNIQUE, encoding="utf-8").read() == tu
        print("bronie_klas_sklep.json: %s (%d broni)" % ("aktualny" if ok else "NIEAKTUALNY", len(dane["przedmioty"])))
        print("bronie_unique_sklep.json: %s (%d broni)" % ("aktualny" if oku else "NIEAKTUALNY", len(du["przedmioty"])))
        return 0 if ok and oku else 1
    with open(WYNIK, "w", encoding="utf-8", newline="\n") as f:
        f.write(t)
    with open(WYNIK_UNIQUE, "w", encoding="utf-8", newline="\n") as f:
        f.write(tu)
    print("zapisano swiat/postacie/bronie_klas_sklep.json (%d broni) i bronie_unique_sklep.json (%d)" % (
        len(dane["przedmioty"]), len(du["przedmioty"])))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
