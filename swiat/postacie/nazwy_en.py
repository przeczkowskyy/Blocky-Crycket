#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Angielskie nazwy przedmiotów, których katalogi nie miały pola `nazwa_en` (8.12.2026, Karol: punkt 2 listy przed
wydaniem — gra po angielsku pisała „Miecz ze Sztachety”, „Garnek po Zupie”).

Jedno źródło dla trzech katalogów: bronie_klas_sklep.json (60), bronie_unique_sklep.json (4) i zestawy_sklep.json (50 od D-285).
Generatory tych katalogów (bronie_klas_sklep.py, zestawy_sklep.py) wołają `dolacz()` w swojej funkcji `tekst()`,
więc nazwy przeżyją ponowne generowanie. Styl jak w zbrojach gładkich: przedmiot z domu albo podwórka zamieniony
w ekwipunek („Soup Pot Helmet”, „Battle Colander”), potwory i bossowie pod tymi samymi angielskimi nazwami co w ich
zestawach (Kłodokłap = Logjaw, Król Topieli = Drowned King, Łowca Ogników = Wisp Hunter, Pancernik Ruin = Ruin
Armadillo, Jaguar Cienia = Shadow Jaguar, Bulgotnik = Bubbler).

    python -B swiat/postacie/nazwy_en.py            # dopisuje brakujące `nazwa_en` w trzech katalogach (bez generowania)
    python -B swiat/postacie/nazwy_en.py --sprawdz  # kod 1, gdy jakiemuś przedmiotowi z tych katalogów brakuje nazwy
"""
import json
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
KATALOGI = ("bronie_klas_sklep.json", "bronie_unique_sklep.json", "zestawy_sklep.json")

NAZWY_EN = {
    # bronie Lasu — Mag, Zwiadowca, Wojownik
    "mag_rozdzka_z_patyka": "Stick Wand",
    "mag_kostur_z_miotly": "Broomstick Staff",
    "mag_walek_czarodziejski": "Magic Rolling Pin",
    "mag_rozdzka_ze_swieczki": "Candle Wand",
    "mag_kostur_ucznia": "Apprentice's Staff",
    "zwiad_proca_z_galezi": "Branch Slingshot",
    "zwiad_luk_z_wieszaka": "Coat Hanger Bow",
    "zwiad_noz_do_masla": "Butter Knife",
    "zwiad_sztylet_z_szyszki": "Pinecone Dagger",
    "zwiad_luk_tropiciela": "Tracker's Bow",
    "kot_rycerz_podworkowy_miecz": "Picket Fence Sword",
    "kot_rycerz_targowy_miecz": "Butcher Bob's Cleaver",
    "kot_rycerz_kuchenny_miecz": "Fireplace Poker",
    "kot_rycerz_mleczarz_miecz": "Rusty Cutlass",
    "kot_rycerz_giermek_miecz": "Squire's Sword",
    "kot_rycerz_kamien_na_kijku": "Rock on a Stick",
    # bronie Bagna
    "bagno_miecz_z_wiosla": "Oar Sword",
    "bagno_miecz_z_huby": "Fungus Sword",
    "bagno_komarza_szpada": "Mosquito Rapier",
    "bagno_zebata_szabla": "Logjaw's Toothy Saber",
    "bagno_proca_z_drewna": "Driftwood Slingshot",
    "bagno_trzcinowy_luk": "Reed Bow",
    "bagno_luk_wazki": "Dragonfly Bow",
    "bagno_luk_rechotka": "Croaker Bow",
    "bagno_wedka_czarodzieja": "Wizard's Fishing Rod",
    "bagno_kostur_zarodnikow": "Spore Staff",
    "bagno_kostur_swietlikow": "Firefly Net Staff",
    "bagno_kostur_bulgotnika": "Bubbler's Staff",
    # bronie Dżungli
    "dzungla_maczeta_turysty": "Tourist's Machete",
    "dzungla_ananasowy_miecz": "Pineapple Sword",
    "dzungla_pierzasta_szabla": "Feathered Saber",
    "dzungla_ostrze_slonca": "Sunstone Blade",
    "dzungla_luk_z_mapa": "Treasure Map Bow",
    "dzungla_bananowy_luk": "Banana Bow",
    "dzungla_teczowy_luk": "Rainbow Bow",
    "dzungla_luk_jaguara": "Jaguar Bow",
    "dzungla_kij_do_selfie": "Selfie Stick",
    "dzungla_kokosowa_laska": "Coconut Cane",
    "dzungla_papuzi_kostur": "Parrot Staff",
    "dzungla_kostur_slonca": "Golden Sun Staff",
    # bronie legend
    "legenda_arcydruid": "Ancient Toad Staff",
    "legenda_jaguar": "Shadow Jaguar Bow",
    "legenda_kaplan_zacmienia": "Eclipse Scepter",
    "legenda_krol_topieli": "Drowned King's Saber",
    "legenda_lowca_ognikow": "Wisp Hunter's Bow",
    "legenda_pancernik": "Ruin Armadillo Hammer",
    # tarcze
    "tarcza_pokrywka_garnka": "Pot Lid",
    "tarcza_wieko_beczki": "Barrel Lid",
    "tarcza_dno_banki": "Milk Churn Shield",
    "tarcza_szalka_wagi": "Scale Pan",
    "tarcza_giermka": "Squire's Shield",
    "tarcza_kolo_ratunkowe": "Life Ring",
    "tarcza_kapelusz_muchomora": "Toadstool Cap",
    "tarcza_packa_na_muchy": "Giant Fly Swatter",
    "tarcza_pancerz_klodoklapa": "Logjaw Shell Shield",
    "tarcza_muszla_przyplywu": "Tide Shell",
    "tarcza_parasol_plazowy": "Beach Umbrella",
    "tarcza_plaster_ananasa": "Pineapple Slice",
    "tarcza_kolo_sterowe": "Ship's Wheel",
    "tarcza_zwiniety_pancernik": "Curled Armadillo",
    # Unique
    "unique_arcykot": "Black Hole Staff",
    "unique_ninja": "New Moon Bow",
    "unique_smok": "Thunder Sword",
    "tarcza_skrzydlo_smoka": "Storm Dragon Wing",
    # Karol 21.12.2026 (D-319): trzy nowe Unique
    "unique_kapitan": "Goldfish Cutlass",
    "unique_kosmokot": "Crescent Bow",
    "unique_szef": "Master Ladle",
    "tarcza_ster_okretu": "Ship Helm Shield",
    # zestawy Lasu — Mag
    "mag_szpiczasty_lejek": "Pointy Funnel",
    "mag_szlafrok_w_gwiazdki": "Starry Bathrobe",
    "mag_rekawice_do_zmywania": "Dish Gloves",
    "mag_sznur_od_szlafroka": "Bathrobe Cord",
    "mag_kapcie_z_pomponem": "Pom-Pom Slippers",
    "mag_kapelusz_z_gazety": "Newspaper Hat",
    "mag_peleryna_z_obrusa": "Tablecloth Cape",
    "mag_mitenki_w_gwiazdki": "Starry Mittens",
    "mag_szarfa_w_gwiazdki": "Starry Scarf",
    "mag_sandaly_pielgrzyma": "Pilgrim Sandals",
    "mag_szlafmyca_medrca": "Sage's Nightcap",
    "mag_szata_z_zaslony": "Curtain Robe",
    "mag_rekawiczki_kuglarza": "Juggler Gloves",
    "mag_pas_z_fiolkami": "Vial Belt",
    "mag_pantofle_z_zawijasem": "Curly Slippers",
    "mag_turban_z_recznika": "Towel Turban",
    "mag_kamizelka_alchemika": "Alchemist Vest",
    "mag_rekawice_alchemika": "Alchemist Gloves",
    "mag_pas_alchemika": "Alchemist Belt",
    "mag_filcowe_buty": "Felt Boots",
    # zestawy Lasu — Zwiadowca
    "zwiad_kaptur_z_worka": "Potato Sack Hood",
    "zwiad_kurtka_z_kory": "Bark Jacket",
    "zwiad_rekawiczki_bez_palcow": "Fingerless Gloves",
    "zwiad_pasek_z_pnacza": "Vine Belt",
    "zwiad_trampki_wiewiorki": "Squirrel Sneakers",
    "zwiad_czapka_grzybiarza": "Mushroom Picker Hat",
    "zwiad_kamizelka_z_kieszeniami": "Pocket Vest",
    "zwiad_rekawice_zbieracza_jagod": "Berry Picker Gloves",
    "zwiad_pas_zbieracza": "Pouch Belt",
    "zwiad_lapcie_z_lyka": "Bast Shoes",
    "zwiad_opaska_z_lopianu": "Burdock Headband",
    "zwiad_kubrak_drwala": "Lumberjack Vest",
    "zwiad_opaski_lucznika": "Archer Bracers",
    "zwiad_pas_z_szyszkami": "Pinecone Belt",
    "zwiad_mokasyny_z_lisci": "Leaf Moccasins",
    "zwiad_kaptur_klusownika": "Poacher Hood",
    "zwiad_plaszcz_z_mchu": "Moss Cloak",
    "zwiad_rekawice_z_pajeczyny": "Cobweb Gloves",
    "zwiad_pas_klusownika": "Poacher Belt",
    "zwiad_buty_klusownika": "Poacher Boots",
    # 16.12.2026 (D-285): zestawy Rare Lasu Apprentice i Tracker — nazwy jak w src/shared/StrojeKota.luau (OPISY)
    "uczen_kapelusz": "Apprentice Hat",
    "uczen_szata": "Apprentice Robe",
    "uczen_rekawiczki": "Apprentice Gloves",
    "uczen_szarfa": "Spellbook Sash",
    "uczen_trzewiki": "Star Buckle Shoes",
    "tropiciel_kaptur": "Tracker Hood",
    "tropiciel_kaftan": "Tracker Jerkin",
    "tropiciel_karwasze": "Tracker Bracers",
    "tropiciel_pas": "Spyglass Belt",
    "tropiciel_buty": "Tracker Boots",
}


def dolacz(przedmioty):
    """Dopisuje `nazwa_en` zaraz po `nazwa` tam, gdzie go brak (istniejącej nazwy nie zmienia). Zwraca liczbę dopisanych."""
    ile = 0
    for i, p in enumerate(przedmioty):
        if p.get("nazwa_en") or p.get("id") not in NAZWY_EN:
            continue
        nowy = {}
        for k, v in p.items():
            nowy[k] = v
            if k == "nazwa":
                nowy["nazwa_en"] = NAZWY_EN[p["id"]]
        nowy.setdefault("nazwa_en", NAZWY_EN[p["id"]])
        przedmioty[i] = nowy
        ile += 1
    return ile


def main(argv):
    brak, dopisane = [], 0
    for plik in KATALOGI:
        sciezka = os.path.join(TU, plik)
        with open(sciezka, encoding="utf-8") as f:
            dane = json.load(f)
        if "--sprawdz" in argv:
            brak += [p["id"] for p in dane["przedmioty"] if not p.get("nazwa_en")]
            continue
        ile = dolacz(dane["przedmioty"])
        if ile:
            with open(sciezka, "w", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(dane, ensure_ascii=False, indent=1) + "\n")
        dopisane += ile
        print("%s: dopisano %d nazw" % (plik, ile))
    if "--sprawdz" in argv:
        print("Bez angielskiej nazwy: %d%s" % (len(brak), (" — " + ", ".join(brak[:10])) if brak else ""))
        return 1 if brak else 0
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
