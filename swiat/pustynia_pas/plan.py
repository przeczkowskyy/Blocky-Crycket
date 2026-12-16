#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Plan Pustyni („Sunpan Dunes”) jako odcinka wąskiego pasa — SZKIC, PROPOZYCJA, nic tu nie jest kanonem.

    python -B swiat/pustynia_pas/plan.py        # → swiat/pustynia_pas/plan_pustyni.json + tabela czasów i potworów

Format jak plan Dżungli (swiat/dzungla_pas/plan_dzungli.json), Bagna i lasu: pas, swiat, przegrody, przejscia, miejsca,
strefy, straznik, przelot_kamery, punkty_przybycia, czas. Brama na końcu to `brama_gor`, brama za plecami
przybywającego to `brama_dzungli` (brama do Pustyni Dżungli-pasa).

UKŁAD = UKŁAD DŻUNGLI PRZESUNIĘTY O +940 st WZDŁUŻ PASA (czyli Bagna o +1880). Każda liczba u poniżej jest zapisana
jako „liczba Bagna + D” (D = 1880) — tak samo jak w swiat/dzungla_pas/plan.py (tam D = 940), więc oba pliki czyta się
obok siebie. Przycinarka (swiat/biomy/przycinarka.py, D-096) może zostawić z projektu Pustyni te same odcinki co z
Dżungli, przesunięte o +940. Kontrola (sprawdz.py) porównuje plan z planem Dżungli co do studa.
Położenie: ta sama oś i szerokość co las-pas, Bagno i Dżungla (świat = (1100 + u; y; −700 + v), bez obrotu). Pustynia
zaczyna się za bramą do Pustyni z planu Dżungli (u 2814) i kończy na u 3760 (rezerwacja „kolejne_biomy”); punkt
przybycia u 2834 — też z planu Dżungli (punkty_przybycia → pustynia).
Treść: B&C/Gra/Pustynia — plan krainy (propozycja).md (strefy, potwory, poziomy 45–65, paleta Candy Sky).
"""
import json
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from swiat.biom_las.pas.sprawdz_plan import obwod  # noqa: E402
from swiat.dzungla_pas.plan import petla_kojca, petla_leza  # noqa: E402

PLAN_DZUNGLI = os.path.join(REPO, "swiat", "dzungla_pas", "plan_dzungli.json")
PLIK = os.path.join(TU, "plan_pustyni.json")
D = 1880                                  # przesunięcie względem Bagna wzdłuż pasa (st)
D_DZUNGLI = 940                           # przesunięcie względem Dżungli
STATUS_POZIOMOW = ("propozycja: `poziomy` = 45–65 rosnąco przez przegrody (B&C/Gra/Pustynia — plan krainy (propozycja).md; "
                   "gra i tak nadpisuje poziomy swoimi), `poziomy_rowny` = tempo równe z swiat/biomy/PLAN_BIOMOW.md "
                   "(Pustynia 35–44)")


def wczytaj_dzungle(plik=PLAN_DZUNGLI):
    with open(plik, encoding="utf-8") as f:
        return json.load(f)


# --------------------------------------------------------------------------- potwory Pustyni (modeli JESZCZE NIE MA)
# wymiary: z planu krainy (rozdz. 3) — do poprawienia, gdy powstaną modele i dane aktorów
POTWORY = {
    "Scarab Roller": {
        "klasa": "Wojownik", "ranga": "zwykły", "przegroda": "kulnica", "wys": 3.5, "dl": 4.0, "model": "scarab_roller",
        "nazwa_robocza": "Skarabeusz Kulacz",
        "ksztalt": "okrągły żuk w lśniącym pancerzu z dwóch połówek jak skorupka cukierka, czułki z kulkami, pcha kulę piasku "
                   "wielkości siebie z wbitymi kwiatkami",
        "kolor": "karmel z turkusowym połyskiem, kula piasku FFE3B3, kwiatki różowe i żółte",
        "walka": "uparty i twardy: najwyższy pancerz wśród zwykłych potworów; `miazdzacy_cios` (tocząca się kula) i "
                 "`kamienna_skora`; rzadko unika",
        "dom": "nora w piasku pod ścianą ze stosem kul piasku",
        "predkosc": 6, "odrodzenie_s": 12,
    },
    "Sandwhirl": {
        "klasa": "Mag", "ranga": "zwykły", "przegroda": "wirowisko", "wys": 6.0, "szer": 3.4, "model": "sandwhirl",
        "nazwa_robocza": "Piaskowir",
        "ksztalt": "wirujący słup jasnego piasku jak lody z rożka: szerszy u góry, czubek jak bita śmietana, duże wesołe "
                   "oczy, ręce z pyłu, w środku krążą kryształki soli",
        "kolor": "piasek FFE3B3 / FFF1D6, kryształki różowe i turkusowe",
        "walka": "psotny czarodziej: `kula_ognia` (rozgrzane szkło, podpala) i `bariera`; wysoka odporność na magię, kruchy",
        "dom": "płaski krąg wiru na solnej niecce z kryształkami soli",
        "predkosc": 7, "odrodzenie_s": 15,
    },
    "Thorntail Scorpion": {
        "klasa": "Zwiadowca", "ranga": "zwykły", "przegroda": "wawoz", "wys": 3.0, "dl": 6.5, "model": "thorntail_scorpion",
        "nazwa_robocza": "Skorpion Cierniogon",
        "ksztalt": "pulchny skorpion, ogon to łańcuszek kulek jak kaktus z różowym kwiatkiem na końcu, szczypce jak rękawice "
                   "bokserskie, sześć nóżek",
        "kolor": "mięta 7FD8A6 i róż, kwiatek FF8FC0",
        "walka": "szybki zawadiaka: często unika, `zatruta_strzala` (kwiatek na ogonie) i `ogluszajace_uderzenie` (szczypce)",
        "dom": "nora pod płaską skałą-plackiem z kaktusem-kulką",
        "predkosc": 9, "odrodzenie_s": 18,
    },
    "Sandstone Sphinx": {
        "klasa": "Wojownik", "ranga": "rzadki", "przegroda": "ruiny", "wys": 7.0, "dl": 6.0, "model": "sandstone_sphinx",
        "nazwa_robocza": "Kamienny Sfinks",
        "ksztalt": "posąg siedzącego kota-sfinksa z piaskowca, nakrycie głowy w pasy jak cukierek, oczy z jarzących się "
                   "kryształów, świecące pęknięcia",
        "kolor": "piaskowiec miodowy F5C26B, pasy złoto FFD24A i turkus 2EC4B6",
        "walka": "dostojny i powolny: pierwszą turę stoi jako posąg, `uderzenie_z_gory` i `skupienie` (następny cios krytyczny)",
        "dom": "Kapliczka Sfinksa pod lewą ścianą (cokół, na którym siedzi jako posąg)",
        "predkosc": 4, "odrodzenie_s": 150,
    },
    "Hourglass Guardian": {
        "klasa": "strażnik (dwie fazy klepsydry: twarda skóra / mocne ciosy)", "ranga": "strażnik", "przegroda": "krag",
        "wys": 11.0, "szer": 8.0, "model": "hourglass_guardian", "nazwa_robocza": "Strażnik Klepsydry",
        "ksztalt": "okrągły golem z kulistych głazów jak makaroniki, w piersi wielka klepsydra ze złotym piaskiem w "
                   "turkusowej oprawie, słoneczna korona z promieni, dłonie płaskie jak łopatki",
        "kolor": "ochra F5C26B, koral F2A08F, lila C9B3E6, złoto FFD24A, turkus 2EC4B6",
        "walka": "co 4 tury przekręca klepsydrę: „piasek w górze” — `kamienna_skora`; „piasek w dole” — `miazdzacy_cios` "
                 "i `kula_ognia` (Słoneczny promień)",
        "dom": "Krąg Klepsydry: tarcza zegara słonecznego z czterema obeliskami",
        "predkosc": 0, "odrodzenie_s": 120,
    },
}


def zbuduj(plan_dzungli=None):
    J = plan_dzungli or wczytaj_dzungle()
    rez = {b["id"]: b for b in J["kolejne_biomy"]}
    pu_rez, go_rez = rez["pustynia"], rez["gory"]
    przyb_j = {p["id"]: p for p in J["punkty_przybycia"]}["pustynia"]
    brama_j = {m["id"]: m for m in J["miejsca"]}["brama_pustyni"]
    u0 = float(brama_j["u"])                           # 2814 — brama Dżungli = początek Pustyni
    u1 = float(pu_rez["u_do"])                         # 3760 — koniec rezerwacji Pustyni
    sw = J["swiat"]

    przegrody = [
        {"id": "wejscie", "nazwa": "Arrival Oasis", "nazwa_robocza": "Oaza Przybycia", "u_od": 940 + D, "u_do": 1004 + D,
         "kolor": "8EE0D2",
         "opis": "przybycie teleportem i z Dżungli przez bramę; tarcza przybycia z kafli, inkubator z Desert Egg na cokole z "
                 "kafli, Kamień Powrotu z piaskowca, mała oaza z turkusowym stawem i palmami, namiot w pasy, karawana "
                 "z wielbłądem-rekwizytem i skrzynkami owoców; strefa spokoju; tu startuje przelot",
         "pod": [], "strefy": []},
        {"id": "kulnica", "nazwa": "Rolling Dunes", "nazwa_robocza": "Kulnica", "u_od": 1016 + D, "u_do": 1208 + D,
         "kolor": "FFD79A",
         "opis": "łagodne wydmy-bezy pod ścianami, kule piasku różnej wielkości, ślady toczenia, trzy kojce z niskich murków "
                 "z cegieł jak herbatniki; Scarab Rollery",
         "pod": [{"id": "pierwsze_kule", "nazwa": "First Rollers", "u_od": 1016 + D, "u_do": 1080 + D},
                 {"id": "wielka_kula", "nazwa": "Big Ball Bend", "u_od": 1080 + D, "u_do": 1144 + D},
                 {"id": "balonowa_wydma", "nazwa": "Balloon Dune", "u_od": 1144 + D, "u_do": 1208 + D}],
         "strefy": ["sr1", "sr2", "sr3"]},
        {"id": "wirowisko", "nazwa": "Whirl Flats", "nazwa_robocza": "Wirowisko", "u_od": 1228 + D, "u_do": 1420 + D,
         "kolor": "FBD3DC",
         "opis": "płaska jasna niecka solna z różowymi kryształami soli, kręgi wirów na ziemi, suche krzaczki-kulki; niskie "
                 "rzędy kryształków 0,8 dzielą trzy kojce (przerwa 24 na środku); Sandwhirle",
         "pod": [{"id": "rozowa_sol", "nazwa": "Pink Salt", "u_od": 1228 + D, "u_do": 1292 + D},
                 {"id": "krysztalowe_kregi", "nazwa": "Crystal Rings", "u_od": 1292 + D, "u_do": 1356 + D},
                 {"id": "oko_wiru", "nazwa": "Whirl Eye", "u_od": 1356 + D, "u_do": 1420 + D}],
         "strefy": ["sw1", "sw2", "sw3"]},
        {"id": "wawoz", "nazwa": "Cactus Canyon", "nazwa_robocza": "Cierniowy Wąwóz", "u_od": 1436 + D, "u_do": 1628 + D,
         "kolor": "F2B8A0",
         "opis": "wąwóz ze ścianami jak warstwowy tort w kulisach, kaktusy-giganty z kulek pod ścianami, wiszący mostek z lin "
                 "nad wąwozem, latawce; Thorntail Scorpiony (szybkie, mniej naraz)",
         "pod": [{"id": "wrota_wawozu", "nazwa": "Canyon Mouth", "u_od": 1436 + D, "u_do": 1500 + D},
                 {"id": "kaktusowy_zakret", "nazwa": "Cactus Bend", "u_od": 1500 + D, "u_do": 1564 + D},
                 {"id": "pod_olbrzymem", "nazwa": "Giant's Shade", "u_od": 1564 + D, "u_do": 1628 + D}],
         "strefy": ["ts1", "ts2", "ts3"]},
        {"id": "ruiny", "nazwa": "Sphinx Ruins", "nazwa_robocza": "Leże Sfinksa", "u_od": 1644 + D, "u_do": 1744 + D,
         "kolor": "F5D58E",
         "opis": "ruiny świątyni: posadzka z mozaiką słońca, kolumny, połamane posągi kotów, Kapliczka Sfinksa pod lewą "
                 "ścianą; jeden Sandstone Sphinx (rzadki)",
         "pod": [], "strefy": ["t1"]},
        {"id": "krag", "nazwa": "Hourglass Ring", "nazwa_robocza": "Krąg Klepsydry", "u_od": 1760 + D, "u_do": 1880 + D,
         "kolor": "D9C6F0",
         "opis": "okrągła arena z mozaiką tarczy zegara słonecznego, cztery obeliski z kryształami, Wielka Klepsydra ze "
                 "złotym piaskiem z boku osi; Hourglass Guardian; za nim brama do Gór",
         "pod": [], "strefy": ["straznik"]},
    ]
    przejscia = [
        {"id": "kanal_oazy", "nazwa": "Oasis Canal", "nazwa_robocza": "Kanał Oazy", "miedzy": ["wejscie", "kulnica"],
         "u_od": 1004 + D, "u_do": 1016 + D, "otwarcie": [-36, 36], "wys_w_otwarciu": 4.8, "wys_reszty": 0, "blokuje": False,
         "woda": [1006 + D, 1014 + D], "kladka": [-6, 6],
         "opis": "płytki turkusowy kanał oazy w poprzek pasa (woda bez kolizji, przejdzie się wszędzie) z brzegami z kafli, "
                 "kładka z desek 12 szer. na osi"},
        {"id": "solny_brod", "nazwa": "Salt Ford", "nazwa_robocza": "Solny Bród", "miedzy": ["kulnica", "wirowisko"],
         "u_od": 1208 + D, "u_do": 1228 + D, "otwarcie": [-36, 36], "wys_w_otwarciu": 4.8, "wys_reszty": 0, "blokuje": False,
         "woda": [1211 + D, 1225 + D], "kladka": [-6, 6],
         "opis": "szersza różowa solanka (bez kolizji) z białą skorupą soli na brzegach, kryształy soli w kulisach; mostek "
                 "z płyt piaskowca 12 z murkiem do 1,4"},
        {"id": "skalny_luk", "nazwa": "Rock Arch", "nazwa_robocza": "Skalny Łuk", "miedzy": ["wirowisko", "wawoz"],
         "u_od": 1420 + D, "u_do": 1436 + D, "otwarcie": [-16, 16], "wys_w_otwarciu": 0, "wys_reszty": 6, "blokuje": False,
         "opis": "ściany wąwozu jak warstwowy tort od obu ścian zwężają przejście do 32; nad Traktem łuk skalny (przęsło "
                 "wyżej niż 12) — brama strefy"},
        {"id": "schody_swiatyni", "nazwa": "Temple Steps", "nazwa_robocza": "Schody Świątyni", "miedzy": ["wawoz", "ruiny"],
         "u_od": 1628 + D, "u_do": 1644 + D, "otwarcie": [-14, 14], "wys_w_otwarciu": 0.4, "wys_reszty": 9, "blokuje": False,
         "opis": "mur świątyni z bloków piaskowca 6–9 wys. od ścian, po murze pną się stopnie; przejście 28 z niskim progiem "
                 "(0,4) i stelami z kocim znakiem (ostrzeżenie)"},
        {"id": "brama_kotow", "nazwa": "Cat Gate", "nazwa_robocza": "Brama Kotów", "miedzy": ["ruiny", "krag"],
         "u_od": 1744 + D, "u_do": 1760 + D, "otwarcie": [-14, 14], "wys_w_otwarciu": 0, "wys_reszty": 1.2, "blokuje": False,
         "posagi": [[1752 + D, -16], [1752 + D, 16]],
         "opis": "dwa posągi siedzących kotów (13) z kryształowymi oczami po bokach osi, reszta to niskie murki ≤ 1,2; "
                 "widać Krąg"},
    ]
    miejsca = [
        {"id": "przybycie", "nazwa": "Przybycie (teleport i wejście z Dżungli)", "u": przyb_j["u"], "v": przyb_j["v"], "y": 0,
         "patrz": list(przyb_j["patrz"]), "opis": "punkt przybycia „pustynia” z planu Dżungli; twarzą wzdłuż pasa"},
        {"id": "jajko", "nazwa": "Stanowisko jajka (inkubator Pustyni, Desert Egg)", "u": 972 + D, "v": 22, "y": 0, "r": 6,
         "e": True,
         "opis": "to samo stanowisko co w lesie, Bagnie i Dżungli (podest 12 × 12 z punktem E) na cokole z kafli — "
                 "Desert Egg zrobi agent petów (D-059, D-060)"},
        {"id": "kamien_powrotu", "nazwa": "Kamień Powrotu", "u": 948 + D, "v": -24, "y": 0, "r": 3, "e": True,
         "opis": "E → miasteczko (jak w lesie, Bagnie i Dżungli), tu z piaskowca"},
        {"id": "brama_dzungli", "nazwa": "Brama do Pustyni (Dżungla-pas)", "u": u0, "v": 0, "y": 0,
         "otwarcie": list(brama_j["otwarcie"]), "e": False,
         "opis": "mur ruin Dżungli za plecami przybywającego (Workspace/DzunglaPas/BramaPustyni) — Pustynia go nie buduje"},
        {"id": "brama_gor", "nazwa": "Gate to the Peaks", "nazwa_robocza": "Brama do Gór", "u": u1 - 6, "v": 0, "y": 0,
         "otwarcie": [-8, 8], "e": False,
         "opis": "mur z piaskowca przez cały pas, łuk z wrotami 16 szer., zamek i kłódka Gór; zamknięte dla gracza, póki nie "
                 "pokona Hourglass Guardiana"},
        {"id": "odrodzenie", "nazwa": "Odrodzenie po przegranej", "u": przyb_j["u"], "v": 0, "y": 0,
         "opis": "jak w lesie, Bagnie i Dżungli: na razie walka wraca gracza w miejsce startu walki"},
    ]
    zn = [
        {"id": "balon_karawany", "nazwa": "Caravan Balloon", "nazwa_robocza": "Balon Karawany", "u": 1144 + D, "v": 30, "r": 6,
         "wys": 25,
         "opis": "balon karawany na uwięzi: kosz i skrzynki na ziemi, liny, czasza w pasy jak cukierek na wys. 13–25 — widać "
                 "go z wejścia"},
        {"id": "iglica_soli", "nazwa": "Salt Spire", "nazwa_robocza": "Iglica Soli", "u": 1356 + D, "v": 32, "r": 5, "wys": 21,
         "korona": {"r": 8, "od": 13},
         "opis": "kępa olbrzymich różowych kryształów soli (do 21) z turkusowymi czubkami, jarzące się odłamki"},
        {"id": "kaktus_olbrzym", "nazwa": "Giant Cactus", "nazwa_robocza": "Kaktus-Olbrzym", "u": 1564 + D, "v": 30, "r": 7,
         "wys": 25,
         "opis": "kaktus-gigant z miętowych kul i walców z koroną różowych kwiatów w prawych kulisach wąwozu"},
        {"id": "kapliczka_sfinksa", "nazwa": "Sphinx Shrine", "nazwa_robocza": "Kapliczka Sfinksa", "u": 1724 + D, "v": -30,
         "r": 7, "wys": 17,
         "opis": "kapliczka z piaskowca z kocimi uszami na szczycie, ciemne wejście z jarzącym się znakiem słońca, cokół — "
                 "dom Sandstone Sphinxa"},
        {"id": "kot_lewy", "nazwa": "Posąg Kota (lewy)", "u": 1752 + D, "v": -16, "r": 2.5, "wys": 13},
        {"id": "kot_prawy", "nazwa": "Posąg Kota (prawy)", "u": 1752 + D, "v": 16, "r": 2.5, "wys": 13},
        {"id": "wielka_klepsydra", "nazwa": "Great Hourglass", "nazwa_robocza": "Wielka Klepsydra", "u": 1848 + D, "v": 27,
         "r": 9, "wys": 34,
         "opis": "olbrzymia klepsydra na schodkowym cokole (ok. 34): dwie bańki w turkusowej oprawie, złoty sypiący się "
                 "piasek — cel widoczny wzdłuż całej Pustyni; stoi z boku osi (środek areny to plac walki Strażnika)"},
    ]
    # --- strefy: (id, przegroda, pod, potwór, środek u, poziomy z planu krainy, poziomy równe, naraz, max)
    S = [
        ("sr1", "kulnica", "pierwsze_kule", "Scarab Roller", 1048 + D, [45, 47], [35, 36], 4, 5),
        ("sr2", "kulnica", "wielka_kula", "Scarab Roller", 1112 + D, [47, 49], [36, 37], 4, 5),
        ("sr3", "kulnica", "balonowa_wydma", "Scarab Roller", 1176 + D, [49, 51], [37, 38], 4, 5),
        ("sw1", "wirowisko", "rozowa_sol", "Sandwhirl", 1260 + D, [51, 53], [38, 39], 4, 5),
        ("sw2", "wirowisko", "krysztalowe_kregi", "Sandwhirl", 1324 + D, [53, 55], [39, 40], 4, 5),
        ("sw3", "wirowisko", "oko_wiru", "Sandwhirl", 1388 + D, [55, 57], [40, 41], 4, 5),
        ("ts1", "wawoz", "wrota_wawozu", "Thorntail Scorpion", 1468 + D, [57, 59], [41, 42], 3, 4),
        ("ts2", "wawoz", "kaktusowy_zakret", "Thorntail Scorpion", 1532 + D, [59, 61], [42, 43], 3, 4),
        ("ts3", "wawoz", "pod_olbrzymem", "Thorntail Scorpion", 1596 + D, [61, 63], [43, 43], 3, 4),
    ]
    zach = {"Scarab Roller": "pcha kulę piasku po pętli, przystaje i poprawia ją łapką; odwraca się do gracza w promieniu 18",
            "Sandwhirl": "sunie po solnej niecce przechylony w stronę ruchu, zostawia smugę piasku, przystaje i wiruje",
            "Thorntail Scorpion": "biega szybko po wąwozie, przystaje i kłapie szczypcami, kołysze ogonem"}
    strefy = []
    for sid, pb, pod, pot, cu, poz, poz_r, naraz, mx in S:
        tr = petla_kojca(float(cu))
        strefy.append({
            "id": sid, "podbiom": pb, "pod": pod, "potwor": pot, "klasa": POTWORY[pot]["klasa"], "wariant": None,
            "model": POTWORY[pot]["model"],
            "poziomy": poz, "poziomy_rowny": poz_r, "poziomy_status": STATUS_POZIOMOW, "naraz": naraz, "max": mx,
            "srodek": [float(cu), 0.0], "r": 28, "y": 0, "pole": [cu - 28, cu + 28, -34, 34],
            "dom": {"opis": POTWORY[pot]["dom"], "pts": [[cu - 6.0, -34.0], [cu + 6.0, 34.0]]},
            "trasa": tr, "liczba_wezlow": len(tr), "odrodzenie_s": POTWORY[pot]["odrodzenie_s"],
            "zachowanie": zach[pot], "grupa": None, "obwod": round(obwod(tr + [tr[0]]), 1),
            "pojemnosc": int(obwod(tr + [tr[0]]) // 25)})
    tr = petla_leza(1694.0 + D)
    strefy.append({
        "id": "t1", "podbiom": "ruiny", "pod": None, "potwor": "Sandstone Sphinx", "klasa": POTWORY["Sandstone Sphinx"]["klasa"],
        "wariant": None, "model": POTWORY["Sandstone Sphinx"]["model"], "poziomy": [64, 64], "poziomy_rowny": [43, 43],
        "poziomy_status": STATUS_POZIOMOW, "naraz": 1, "max": 1,
        "srodek": [1694.0 + D, 0.0], "r": 29, "y": 0, "pole": [1648 + D, 1740 + D, -34, 34],
        "dom": {"opis": POTWORY["Sandstone Sphinx"]["dom"], "pts": [[1700.0 + D, -34.0]]}, "trasa": tr, "liczba_wezlow": len(tr),
        "odrodzenie_s": 150, "zachowanie": "siedzi jak posąg na cokole, co jakiś czas przeciąga się i obchodzi ruiny ciężkim "
                                           "kocim krokiem; przy graczu w promieniu 25 mruga kryształowym okiem",
        "grupa": None, "obwod": round(obwod(tr + [tr[0]]), 1), "pojemnosc": int(obwod(tr + [tr[0]]) // 25),
        "odrodzenie_stale": True, "uwaga": "rzadki: jeden naraz, stałe odrodzenie (jak Leśny Troll, Ropucha, Pancernik)"})

    g = POTWORY["Hourglass Guardian"]
    straznik = {
        "potwor": "Hourglass Guardian", "klasa": g["klasa"], "model": g["model"],
        "poziom": 65, "poziom_rowny": 44, "poziomy_status": STATUS_POZIOMOW, "miejsce": [1814 + D, 0], "y": 0.3,
        "yaw_swiat": 1.5708, "patrzy": "w stronę wejścia (−u, czyli −X świata)",
        "arena": {"srodek": [1820 + D, 0], "r": 26,
                  "opis": "okrągła posadzka r 27 (wierzch 0,3) z mozaiką tarczy zegara słonecznego, cztery obeliski z "
                          "kryształami na r 26, Wielka Klepsydra w (3728; 27), z boku osi"},
        "odrodzenie_s": 120, "odrodzenie_stale": True,
        "tryb": "do decyzji: wspólny dla serwera albo osobny dla gracza (jak w Bagnie i Dżungli)",
        "ryk": {"klip": "ryk", "dl_s": 2.0, "zrodlo": "model jeszcze nie istnieje — w przelocie przekręca klepsydrę i ryczy (2,0 s)"},
        "otwiera": "brama_gor (osobno dla gracza)"}

    # przelot: punkty Dżungli przesunięte o +940 (ten sam wzór: 13,4 s, zatrzymanie od 10,5 s, ryk 2,0 s od 10,7 s);
    # Strażnik ma 11 st (Wąż 17,3), więc końcówka patrzy na wys. 7
    kam = [
        {"t": 0.0, "poz": [946 + D, 0, 26], "patrz": [1010 + D, 0, 4], "pokazuje": "start nad plecami gracza, przed bramą Dżungli"},
        {"t": 1.2, "poz": [992 + D, 12, 28], "patrz": [1090 + D, 0, 2], "pokazuje": "Oaza Przybycia: inkubator, staw, Kanał Oazy"},
        {"t": 2.7, "poz": [1100 + D, -16, 25], "patrz": [1170 + D, 0, 2], "pokazuje": "Rolling Dunes i Balon Karawany"},
        {"t": 4.3, "poz": [1240 + D, 10, 25], "patrz": [1320 + D, 0, 3], "pokazuje": "Solny Bród i Whirl Flats z Iglicą Soli"},
        {"t": 6.1, "poz": [1410 + D, -12, 23], "patrz": [1500 + D, 0, 3], "pokazuje": "Skalny Łuk i Cactus Canyon"},
        {"t": 8.1, "poz": [1600 + D, 10, 21], "patrz": [1694 + D, -6, 6], "pokazuje": "Schody Świątyni i Sphinx Ruins"},
        {"t": 9.6, "poz": [1740 + D, 0, 14], "patrz": [1814 + D, 0, 8], "pokazuje": "Brama Kotów, kamera zniża się"},
        {"t": 10.5, "poz": [1786 + D, 0, 11], "patrz": [1814 + D, 0, 7], "pokazuje": "Hourglass Guardian w kadrze — zatrzymanie"},
        {"t": 13.4, "poz": [1786 + D, 0, 11], "patrz": [1814 + D, 0, 7], "pokazuje": "Strażnik przekręca klepsydrę i ryczy, potem cięcie do gracza"},
    ]
    przelot = {"kiedy": "pierwsze wejście gracza do Pustyni (D-077); flaga na gracza; przy kolejnych wejściach brak",
               "czas_s": 13.4, "punkty": kam, "ryk_od_s": 10.7, "zatrzymanie_od_s": 10.5,
               "potem": "zaciemnienie 0,5 s i powrót kamery za plecy gracza w punkcie przybycia",
               "ruch": "krzywa Catmull-Rom jak w lesie (swiat/biom_las/pas/sprawdz_plan.krzywa_kamery)",
               "streaming": "przed startem serwer prosi o wczytanie okolic u = %d, %d, %d, %d" % (1110 + D, 1390 + D, 1640 + D,
                                                                                                 1814 + D)}
    pp_j = {p["id"]: p for p in J["punkty_przybycia"]}
    punkty_przybycia = [
        dict(pp_j["miasteczko"]),
        {"id": "pustynia", "nazwa": "Pustynia — Arrival Oasis", "u": przyb_j["u"], "v": przyb_j["v"], "y": 0,
         "patrz": list(przyb_j["patrz"]), "kamera_opada_z_wys": 60, "od_poczatku": False,
         "odblokowanie": "po pokonaniu Węża Stu Lian (jak w planie Dżungli)"},
        {"id": "pustynia_arena", "nazwa": "Pustynia — przed Kręgiem Klepsydry (opcja)", "u": 1752 + D, "v": 0, "y": 0,
         "patrz": [1814 + D, 0], "kamera_opada_z_wys": 60, "od_poczatku": False,
         "odblokowanie": "po pierwszym dojściu do Kręgu — wybór do decyzji"},
        {"id": "gory", "nazwa": "Góry — przybycie", "u": go_rez["przybycie_u"], "v": 0, "y": 0,
         "patrz": [go_rez["przybycie_u"] + 46, 0], "kamera_opada_z_wys": 60, "od_poczatku": False,
         "odblokowanie": "po pokonaniu Hourglass Guardiana"},
    ]
    zal_j = J["czas"]["zalozenia"]
    czas = {
        "cel_min": 120, "pasmo_min": [90, 150], "cel_rowny_min": 120,
        "status": "propozycja: ok. 2 h dla gracza, który kuje (plan krainy, tempo D-280); liczba walk to szacunek do "
                  "przeliczenia w kalkulatorze ekonomii",
        "zalozenia": {
            "walka_s": {"Scarab Roller": 24, "Sandwhirl": 20, "Thorntail Scorpion": 22, "Sandstone Sphinx": 32,
                        "Hourglass Guardian": 40},
            "walka_s_zrodlo": "SZACUNEK: potwory Pustyni nie mają jeszcze modeli ani danych walki; wzięte z Dżungli (Zwijogon "
                              "19, Gębokwiat 18, Kokosowy Siłacz 23, Pancernik 28, Wąż 34) z poprawką na pancerz i fazy",
            "narzut_walki_s": zal_j["narzut_walki_s"], "dojscie_s": zal_j["dojscie_s"],
            "pominieta_walka_s": zal_j["pominieta_walka_s"], "przelot_s": 13.4, "jajko_s": zal_j["jajko_s"],
            "trening_i_decyzje_s": 1200, "trening_opis": "jak w Dżungli (600 s na 60 min), przeskalowane do 120 min"},
        "walki_plan": {"kulnica": 62, "wirowisko": 64, "wawoz": 62, "ruiny": 6, "arena": 8},
        "walki_plan_rowny": {"kulnica": 62, "wirowisko": 64, "wawoz": 62, "ruiny": 6, "arena": 8},
        "walki_zrodlo": "SZACUNEK z czasu 2 h (plan krainy) — do przeliczenia, gdy ruszy liczenie ekonomii z D-280",
    }
    gat = {"kulnica": "Scarab Roller", "wirowisko": "Sandwhirl", "wawoz": "Thorntail Scorpion", "ruiny": "Sandstone Sphinx",
           "arena": "Hourglass Guardian"}
    plan = {
        "opis": "Pustynia („Sunpan Dunes”) jako odcinek wąskiego pasa — SZKIC, PROPOZYCJA (15.12.2026), bez budowy w Studio. "
                "Wzór: Dżungla-pas (swiat/dzungla_pas/plan_dzungli.json) przesunięta o +940 st wzdłuż pasa (D-075, D-076, "
                "D-077, D-096). Układ pasa jak w lesie: u wzdłuż (ciągnie się od początku lasu), v w poprzek (v > 0 po "
                "prawej ręce idącego do bramy), y w górę. Generuje swiat/pustynia_pas/plan.py. Treść: B&C/Gra/Pustynia — "
                "plan krainy (propozycja).md.",
        "wersja": 1, "status": "propozycja", "nazwa_robocza": "Sunpan Dunes (Piaski Pod Patelnią)",
        "bieg": dict(J["bieg"]),
        "pas": {"szerokosc": J["pas"]["szerokosc"], "szerokosc_s": J["pas"]["szerokosc_s"], "kulisy": J["pas"]["kulisy"],
                "kulisy_opis": "pas 24 st z każdej strony: wydmy-bezy, mesy-torty z warstw, kaktusy z miętowych kulek, palmy "
                               "z kulistymi koronami przy oazie, ściany wąwozu jak tort; kolizja tylko na pierwszym rzędzie; "
                               "niewidzialna ściana na |v| = 38; w dalekim tle pastelowa piramida schodkowa",
                "u_od": u0, "u_do": u1, "przesuniecie_wzgledem_bagna_u": D, "przesuniecie_wzgledem_dzungli_u": D_DZUNGLI,
                "u_tyl_opis": "u 2814: mur bramy do Pustyni Dżungli za plecami przybywającego (część Dżungli-pasa)",
                "y": 0, "teren": "płasko (y = 0); woda i solanka to tafle bez kolizji 0,2 nad gruntem (brodzi się), Trakt "
                                 "i mostki ≤ 0,45",
                "sciezka": {"szer": 8, "pts": [[960 + D, 0], [1900 + D, 0]],
                            "opis": "Karawanowy Trakt (Caravan Trail): jasnokremowa ubita ścieżka (wierzch 0,36–0,4) po osi "
                                    "pasa z obrzeżem z kamyków i koleinami wozów, w ruinach i w Kręgu z kamiennych płyt"}},
        "swiat": {"X0": sw["X0"], "Z0": sw["Z0"], "obrot_y": 0, "wzor": sw["wzor"], "kontener": "Workspace/PustyniaPasSzkic",
                  "slonce": sw["slonce"], "miasteczko": sw["miasteczko"], "zajete_inne": sw["zajete_inne"],
                  "polowa_szerokosci_z_tlem": sw["polowa_szerokosci_z_tlem"],
                  "sasiad_dzungla": "Workspace/DzunglaPas: części do u 2846 (kulisy, tło, płyta, Dróżka do u 2842, mur bramy "
                                    "u 2812–2817); grupa ZapowiedzPustyni (u 2816–2846, niewidzialna ściana u 2845) do "
                                    "usunięcia przed budową Pustyni"},
        "przegrody": przegrody, "przejscia": przejscia, "miejsca": miejsca,
        "strefy_spokoju": [{"id": "wejscie", "u": [936 + D, 1004 + D], "v": [-36, 36], "opis": "cała Oaza Przybycia"},
                           {"id": "przedbramie", "u": [1848 + D, 1880 + D], "v": [-36, 36],
                            "opis": "za Kręgiem Klepsydry, przed bramą do Gór"}],
        "punkty_orientacyjne": zn,
        "tlo_punkty": [{"id": "piramida", "nazwa": "Pastel Pyramid", "nazwa_robocza": "Pastelowa Piramida", "u": 1462 + D,
                        "v": -62, "wys": 48, "bok": 32,
                        "opis": "pastelowa piramida schodkowa w głębi lewych kulis — główny punkt orientacyjny krainy; stoi "
                                "w odcinku, który przycinarka zostawia (pierwszy kojec wąwozu); mieści się w |v| ≤ 90 "
                                "(dalej części pasa stać nie mogą), dlatego ma bok 32 i wys. 48, a nie 70"}],
        "zasady": dict(J["zasady"], predkosc={k: v["predkosc"] for k, v in POTWORY.items() if v["predkosc"]}),
        "rozmiary": {k: {kk: v[kk] for kk in ("wys", "szer", "dl") if kk in v} for k, v in POTWORY.items()},
        "rozmiary_zrodlo": "plan krainy (rozdz. 3) — SZACUNEK; modeli i danych aktorów jeszcze nie ma",
        "potwory_opis": POTWORY,
        "nacisk": "pancerz i upał: przeciwnicy w twardych skorupach i ciosy podpalające — opłaca się Kondycja i Inteligencja, "
                  "a kuźnia daje broń z pasywkami (podpalenie, trucizna), które ranią obok pancerza (D-069: Sandwhirl ma "
                  "wysoką odporność na magię, więc Mag nie ma tu samych łatwych walk)",
        "strefy": strefy, "straznik": straznik, "przelot_kamery": przelot, "punkty_przybycia": punkty_przybycia,
        "czas": czas, "gatunek_przegrody": gat,
        "teksty": {"baner": "SUNPAN DUNES", "wejscie": "Defeat the Jungle Guardian to enter",
                   "brama": "Defeat the Hourglass Guardian to open"},
        "budzet_czesci": {"cel": 9000, "limit": 12000, "porownanie": "Dżungla-pas 9305, Bagno-pas 9017, las-pas 8601"},
        "kolejne_biomy": [b for b in J["kolejne_biomy"] if b["id"] != "pustynia"],
    }
    return plan


# =========================================================================== liczby (czasy biegu)
def czasy_biegu(p):
    v = p["bieg"]["walkspeed"]
    m = {x["id"]: x for x in p["miejsca"]}
    u0, u1 = m["przybycie"]["u"], m["brama_gor"]["u"]
    wiersze = [(q["nazwa"], q["u_od"], q["u_do"], max(q["u_od"], u0) - u0, (q["u_do"] - q["u_od"]) / v)
               for q in sorted(p["przegrody"], key=lambda q: q["u_od"])]
    srodki = sorted([st["srodek"][0] for st in p["strefy"]] + [p["straznik"]["miejsce"][0]])
    return (u1 - u0) / v, [(n, a, b, d / v, t) for n, a, b, d, t in wiersze], [(b - a) / v for a, b in zip(srodki, srodki[1:])]


def zapisz(p, plik=PLIK):
    with open(plik, "w", encoding="utf-8", newline="\n") as f:
        json.dump(p, f, ensure_ascii=False, indent=1)
        f.write("\n")


def l1(x):
    return ("%.1f" % x).replace(".", ",")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = zbuduj()
    zapisz(p)
    t, wiersze, miedzy = czasy_biegu(p)
    m = {x["id"]: x for x in p["miejsca"]}
    print("PUSTYNIA — plan (szkic, propozycja) → swiat/pustynia_pas/plan_pustyni.json")
    print("bieg od przybycia (u %g) do bramy do Gór (u %g): %s s" % (m["przybycie"]["u"], m["brama_gor"]["u"], l1(t)))
    for n, a, b, od, przez in wiersze:
        print("  %-16s u %4d–%4d  od przybycia %5s s, przez %4s s" % (n, a, b, l1(od), l1(przez)))
    print("  między sąsiednimi miejscami walki: %s–%s s" % (l1(min(miedzy)), l1(max(miedzy))))
    for st in p["strefy"]:
        print("  %-3s %-18s %-9s poz. %s / równe %s · naraz %d, max %d · pętla %s st (pojemność %d)" % (
            st["id"], st["potwor"], st["klasa"], st["poziomy"], st["poziomy_rowny"], st["naraz"], st["max"], l1(st["obwod"]),
            st["pojemnosc"]))
    s_ = p["straznik"]
    print("  Strażnik: %s, poziom %d / %d, w (%g; %g)" % (s_["potwor"], s_["poziom"], s_["poziom_rowny"], *s_["miejsce"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
