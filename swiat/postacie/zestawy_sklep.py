#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Zbroje zestawów Lasu (pula Lv 1–10: 4 zestawy Maga, 4 Zwiadowcy) jako PRZEDMIOTY GRY -> zestawy_sklep.json.
Status: propozycja (D-182); LICZBY ROBOCZE (cena, wymagany poziom, statystyki) — do zmiany kalkulatorem balansu.

    python -B swiat/postacie/zestawy_sklep.py             # zapisuje zestawy_sklep.json
    python -B swiat/postacie/zestawy_sklep.py --sprawdz   # kod 1, gdy plik jest nieaktualny albo dane się nie zgadzają

Paweł 29.11.2026: „weźmy, wgrajmy te nowe itemki do gry” (po „żeby tych starych itemów w ogóle nie było, tylko same
te nowe”). Trzeci katalog obok sklep_przedmioty.json i bronie_klas_sklep.json — ten sam tor, którym 27.11 weszły bronie
puli (wzór: bronie_klas_sklep.py), te same pola wpisu, plus:
  - pula = "Lv 1-10" — kilka przedmiotów jednego slotu w stopniu leśnym, kolejność według wymaganego poziomu;
  - stroj_kota = id brył na kota w src/shared/StrojeKota.luau (ten sam id co przedmiot); czesci = [] — bez brył
    przymierzalni na ciało ludzika;
  - ikona_roblox = ikona 2D z arkusza (ikony_zestawow.json, wgrane 28.11 przez Karola) — w oknach ikony 2D, nie rendery.

Liczby robocze: przepis slotu z katalogu sklepu (SKLEP_PRZEDMIOTY.md, „Statystyki”) rozłożony na cztery zestawy —
zestaw n wymaga poziomu 1 / 3 / 6 / 9 i daje n punktów statystyki slotu (hełm: Pancerz ⌈n/2⌉ + n, zbroja: Pancerz n + 1).
Cena: cena slotu × mnożnik zestawu (1 / 2,2 / 3,8 / 5,6), zaokrąglona do 5 Rybek. Bez Blendera.
"""
import json
import math
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
WYNIK = os.path.join(TU, "zestawy_sklep.json")
IKONY = os.path.join(TU, "ikony_zestawow.json")
KATALOG_SKLEPU = os.path.join(TU, "sklep_przedmioty.json")
KATALOG_BRONI = os.path.join(TU, "bronie_klas_sklep.json")
STOPIEN = "las"
MODUL_STROJOW = "src/shared/StrojeKota.luau"

SLOTY = [("Helm", "Helmet"), ("Klata", "Chest"), ("Rekawice", "Gloves"), ("Pas", "Belt"), ("Buty", "Boots")]
# (klucz zestawu w StrojeKota, klasa, prefiks ikon, id pięciu części w kolejności SLOTY)
ZESTAWY = [
    ("mag1", "mag", "Zestaw_Mag1", ["mag_szpiczasty_lejek", "mag_szlafrok_w_gwiazdki", "mag_rekawice_do_zmywania",
                                    "mag_sznur_od_szlafroka", "mag_kapcie_z_pomponem"]),
    ("mag2", "mag", "Zestaw_Mag2", ["mag_kapelusz_z_gazety", "mag_peleryna_z_obrusa", "mag_mitenki_w_gwiazdki",
                                    "mag_szarfa_w_gwiazdki", "mag_sandaly_pielgrzyma"]),
    ("mag3", "mag", "Zestaw_Mag3", ["mag_szlafmyca_medrca", "mag_szata_z_zaslony", "mag_rekawiczki_kuglarza",
                                    "mag_pas_z_fiolkami", "mag_pantofle_z_zawijasem"]),
    ("mag4", "mag", "Zestaw_Mag4", ["mag_turban_z_recznika", "mag_kamizelka_alchemika", "mag_rekawice_alchemika",
                                    "mag_pas_alchemika", "mag_filcowe_buty"]),
    ("zwiad1", "zwiadowca", "Zestaw_Zwiadowca1", ["zwiad_kaptur_z_worka", "zwiad_kurtka_z_kory", "zwiad_rekawiczki_bez_palcow",
                                                  "zwiad_pasek_z_pnacza", "zwiad_trampki_wiewiorki"]),
    ("zwiad2", "zwiadowca", "Zestaw_Zwiadowca2", ["zwiad_czapka_grzybiarza", "zwiad_kamizelka_z_kieszeniami",
                                                  "zwiad_rekawice_zbieracza_jagod", "zwiad_pas_zbieracza", "zwiad_lapcie_z_lyka"]),
    ("zwiad3", "zwiadowca", "Zestaw_Zwiadowca3", ["zwiad_opaska_z_lopianu", "zwiad_kubrak_drwala", "zwiad_opaski_lucznika",
                                                  "zwiad_pas_z_szyszkami", "zwiad_mokasyny_z_lisci"]),
    ("zwiad4", "zwiadowca", "Zestaw_Zwiadowca4", ["zwiad_kaptur_klusownika", "zwiad_plaszcz_z_mchu", "zwiad_rekawice_z_pajeczyny",
                                                  "zwiad_pas_klusownika", "zwiad_buty_klusownika"]),
]
# D-285 (Karol 16.12.2026, pytanie 228 a): zestawy Lasu Apprentice (Mag) i Tracker (Zwiadowca) jako przedmioty gry
# w stopniu Rare (rzadkie_sety.py) — piąty zestaw klasy, Lv 10 jak broń zestawu; bryły na kota w StrojeKota.luau
# (tabela, nie dodaj(...)); dawniej poza pulą („wyjątkowe”), więc nie było ich w kuźni ani u kowala
ZESTAWY += [
    ("uczen", "mag", "Zestaw_Uczen", ["uczen_kapelusz", "uczen_szata", "uczen_rekawiczki", "uczen_szarfa",
                                      "uczen_trzewiki"]),
    ("tropiciel", "zwiadowca", "Zestaw_Tropiciel", ["tropiciel_kaptur", "tropiciel_kaftan", "tropiciel_karwasze",
                                                    "tropiciel_pas", "tropiciel_buty"]),
]
NUMER = {"uczen": 5, "tropiciel": 5}   # numer zestawu w przepisie statystyk (piąty: Lv 10)
POZIOMY = [1, 3, 6, 9, 10]             # wymagany poziom zestawu 1…5
MNOZNIK_CENY = [1, 2.2, 3.8, 5.6, 7.4]
CENA_SLOTU = {"Helmet": 60, "Chest": 90, "Gloves": 45, "Belt": 40, "Boots": 45}


def liczby(klasa, slot, n):
    """(baza +0, krok za ulepszenie) — przepis slotu z katalogu sklepu, n = numer zestawu 1…4."""
    pol = int(math.ceil(n / 2.0))
    if klasa == "mag":
        return {
            "Helmet": ({"Constitution": pol, "Intelligence": n}, {"Constitution": 1, "Intelligence": 1}),
            "Chest": ({"pancerz": n + 1, "Constitution": pol}, {"pancerz": 3, "Constitution": 1}),
            "Gloves": ({"Intelligence": n}, {"Intelligence": 1}),
            "Belt": ({"Constitution": n}, {"Constitution": 1}),
            "Boots": ({"Dexterity": n}, {"Dexterity": 1}),
        }[slot]
    return {
        "Helmet": ({"pancerz": pol, "Dexterity": n}, {"Luck": 1}),
        "Chest": ({"pancerz": n + 1}, {"pancerz": 3}),
        "Gloves": ({"Strength": n}, {"Strength": 1}),
        "Belt": ({"Constitution": n}, {"Constitution": 1}),
        "Boots": ({"Dexterity": n}, {"Dexterity": 1}),
    }[slot]


class BladDanych(Exception):
    pass


def _json(sciezka):
    with open(sciezka, encoding="utf-8") as f:
        return json.load(f)


def zbierz():
    ikony = _json(IKONY)["ikony"]
    KS = _json(KATALOG_SKLEPU)
    nr = {s["id"]: s["nr"] for s in KS["stopnie"]}
    staty = {s[0] for s in KS["statystyki"]}
    zajete = {p["id"] for p in KS["przedmioty"]}
    if os.path.isfile(KATALOG_BRONI):
        zajete |= {p["id"] for p in _json(KATALOG_BRONI)["przedmioty"]}
    modul = open(os.path.join(os.path.dirname(os.path.dirname(TU)), *MODUL_STROJOW.split("/")), encoding="utf-8").read()
    przedmioty = []
    if TU not in sys.path:
        sys.path.insert(0, TU)
    from rzadkie_sety import RZADKOSC, rzadki_zestaw
    for klucz, klasa, prefiks, ids in ZESTAWY:
        n = NUMER.get(klucz) or int(klucz[-1])
        if len(ids) != len(SLOTY):
            raise BladDanych("zestaw %s: %d części zamiast %d" % (klucz, len(ids), len(SLOTY)))
        for (ikona_slot, slot), pid in zip(SLOTY, ids):
            if pid in zajete:
                raise BladDanych("przedmiot %s już jest w innym katalogu" % pid)
            zajete.add(pid)
            ik = ikony.get("%s_%s" % (prefiks, ikona_slot))
            if not ik or not ik.get("obraz") or ik.get("moderacja") != "Approved":
                raise BladDanych("przedmiot %s: brak wgranej, zatwierdzonej ikony %s_%s" % (pid, prefiks, ikona_slot))
            if ('dodaj("%s"' % pid) not in modul and ("\n\t%s = { nazwa = " % pid) not in modul:
                raise BladDanych("przedmiot %s: brak brył na kota w %s" % (pid, MODUL_STROJOW))
            baza, krok = liczby(klasa, slot, n)
            for k in list(baza) + list(krok):
                if k not in staty:
                    raise BladDanych("przedmiot %s: nieznana statystyka %s" % (pid, k))
            cena = int(5 * math.floor(CENA_SLOTU[slot] * MNOZNIK_CENY[n - 1] / 5.0 + 0.5))
            przedmioty.append({
                "id": pid, "nazwa": ik["nazwa"],
                "opis": ("zbroja puli Lv 1-10 (D-142, D-182): zestaw %s, bryły na kota z %s" % (klucz, MODUL_STROJOW)
                         + (" — zestaw Rare (D-285)" if rzadki_zestaw(klucz) else "")),
                "klasa": klasa, "stopien": STOPIEN, "nr_stopnia": nr[STOPIEN], "slot": slot, "sprzedawany": True,
                "cena": cena, "poziom": POZIOMY[n - 1], "podstawowy": False, "waga": 1, "baza": baza, "krok": krok,
                "kategoria": "Armor", "cialo": "kot", "klasy": [klasa], "czesc_od": None, "ukrywa": [],
                "zestaw": klucz, "czesci": [],
                "ikona": "assets/processed/ZestawyIkony/%s_%s.png" % (prefiks, ikona_slot),
                "pula": "Lv 1-10", "stroj_kota": pid,
                "ikona_roblox": "rbxassetid://%s" % ik["obraz"],
            })
            if rzadki_zestaw(klucz):
                przedmioty[-1]["rzadkosc"] = RZADKOSC
    for klasa in ("mag", "zwiadowca"):
        for _, slot in SLOTY:
            wl = sorted((p for p in przedmioty if p["klasa"] == klasa and p["slot"] == slot), key=lambda p: p["poziom"])
            if len(wl) != 5:
                raise BladDanych("klasa %s, slot %s: %d przedmiotów zamiast 5" % (klasa, slot, len(wl)))
            for a, b in zip(wl, wl[1:]):
                if not (b["poziom"] > a["poziom"] and b["cena"] > a["cena"]
                        and sum(b["baza"].values()) > sum(a["baza"].values())):
                    raise BladDanych("klasa %s: %s → %s — poziom, cena i statystyki mają rosnąć" % (klasa, a["id"], b["id"]))
    return {"opis": "Zbroje zestawów Lasu (pula Lv 1-10) jako przedmioty gry — trzeci katalog obok sklep_przedmioty.json "
                    "i bronie_klas_sklep.json, te same pola wpisu. WYGENEROWANE przez swiat/postacie/zestawy_sklep.py "
                    "— nie edytować ręcznie. Status: propozycja (D-182), LICZBY ROBOCZE.",
            "status": "propozycja", "wersja": 1, "modul_strojow": MODUL_STROJOW, "przedmioty": przedmioty}


def tekst(dane):
    if TU not in sys.path:
        sys.path.insert(0, TU)
    import nazwy_en                                         # angielskie nazwy przedmiotów (Karol 8.12.2026)
    nazwy_en.dolacz(dane["przedmioty"])
    return json.dumps(dane, ensure_ascii=False, indent=1) + "\n"


def wczytaj():
    """Zapisany katalog zbroi puli (kowal, przymierzalnia) — pusta lista, gdy pliku nie ma."""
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
    if "--sprawdz" in argv:
        ok = os.path.isfile(WYNIK) and open(WYNIK, encoding="utf-8").read() == t
        print("zestawy_sklep.json: %s (%d przedmiotów)" % ("aktualny" if ok else "NIEAKTUALNY", len(dane["przedmioty"])))
        return 0 if ok else 1
    with open(WYNIK, "w", encoding="utf-8", newline="\n") as f:
        f.write(t)
    print("zapisano swiat/postacie/zestawy_sklep.json (%d przedmiotów)" % len(dane["przedmioty"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
