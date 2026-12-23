#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Plan Gór-pasa (SZKIC 2, PROPOZYCJA) → plan_gor.json.

Treść według `B&C/Gra/Góry — plan krainy (propozycja).md` (§2 i §8, D-311). Szkielet wzdłuż pasa = Pustynia + 940
(Dżungla + 1880), żeby `swiat/biomy/przycinarka.py` mogła ciąć Góry tymi samymi odcinkami co poprzednie krainy.
Wszystko, co różni Góry od Pustyni (kompozycja, zagrody po jednej stronie Szlaku, kulisy niesymetryczne), jest tutaj
i w generatorze — z Pustyni pochodzą tylko wymiary pasa i podział na odcinki.

    python -B swiat/gory_pas/plan.py        # zapisuje plan_gor.json
"""
import json
import math
import os

TU = os.path.dirname(os.path.abspath(__file__))
U0 = 3754.0                 # brama do Gór na końcu Pustyni (wejście do krainy)
BRAMA_U = U0 + 940.0        # brama do Lodowca
PRZYBYCIE_U = U0 + 20.0
X0, Z0 = 1100.0, -700.0     # świat Studio = (X0 + u; y; Z0 + v), jak wszystkie pasy
KONTENER = "Workspace/GoryPas"   # od 23.12.2026 mapa gry (Paweł: „wprowadźmy góry”); serwer Pustyni otwiera bramę, gdy ta mapa stoi

# strefy: (id, nazwa w grze, nazwa robocza, o_od, o_do, kolor na planszy) — o = u − U0
STREFY = [
    ("oboz", "Base Camp", "Obóz pod Przełęczą", 2, 70, "F2C46B"),
    ("hala", "Bell Meadows", "Hala Dzwonków", 82, 274, "8ED16E"),
    ("nory", "Whistle Burrows", "Kamienne Nory", 294, 486, "B3ADD0"),
    ("przelecz", "Windy Pass", "Wietrzna Przełęcz", 502, 694, "8FA0D8"),
    ("polka", "Avalanche Ledge", "Półka Lawin", 710, 810, "CFE3F8"),
    ("krag", "Shepherd's Ring", "Krąg Pasterza", 826, 914, "8B86B5"),
    ("brama", "Gate to the Glacier", "Brama Lodowca", 914, 972, "6CCBFF"),
]
PRZEJSCIA = [
    ("furtka_hali", "Meadow Gate", "Furtka Hali", 70, 82, [-6.5, 6.5], False,
     "murek z kamieni przez pas i dwa słupy z dzwonkami; nad Szlakiem sznur chorągiewek (wyżej niż 12)"),
    ("potok", "Log Bridge", "Potok z kładką z bali", 274, 294, [-36, 36], False,
     "potok w prawdziwym korycie (dno −0,85 z kolizją, lustro −0,30): wypływa spod lewej ściany, spada z urwiska "
     "w morze chmur; wypukła kładka z bali 11 szer. w osi"),
    ("skalne_wrota", "Stone Jaws", "Skalne Wrota", 486, 502, [-6, 6], False,
     "wachlarze pochylonych płyt łupka zwężają pas do ok. 17–20 st, nad Szlakiem zaklinowany głaz (spód 13 st) — wejście na przełęcz"),
    ("szczelina", "Rope Bridge", "Szczelina z mostem linowym", 694, 710, [-5, 5], True,
     "szczelina 10 st w poprzek pasa (dno w chmurach), most linowy 10 szer. w osi; brzegi szczeliny zamknięte "
     "głazami i niewidzialną ścianą — przejście tylko mostem"),
    ("brama_kopczykow", "Cairn Gate", "Brama Kopczyków", 810, 826, [-13, 13], False,
     "dwa olbrzymie kopczyki po bokach Szlaku, między nimi sznur chorągiewek — próg areny Strażnika"),
]
# do jakiej wysokości coś może stać w otwarciu przejścia (kładka i most mają poręcze), reszta otwarć jest pusta
WYS_W_OTWARCIU = {"potok": 4.8, "szczelina": 4.8}
# zagrody: (id, strefa, potwór, klasa, poziomy, o środka, v środka, półoś u, półoś v)
ZAGRODY = [
    ("br1", "hala", "Bellhorn Ram", "Wojownik", [65, 67], 114, -11.5, 20, 12.5),
    ("br2", "hala", "Bellhorn Ram", "Wojownik", [67, 69], 178, 11.5, 20, 12.5),
    ("br3", "hala", "Bellhorn Ram", "Wojownik", [69, 71], 242, -11.5, 20, 12.5),
    ("cm1", "nory", "Cragtooth Marmot", "Zwiadowca", [71, 73], 326, 11.5, 20, 12.5),
    ("cm2", "nory", "Cragtooth Marmot", "Zwiadowca", [73, 75], 390, -11.5, 20, 12.5),
    ("cm3", "nory", "Cragtooth Marmot", "Zwiadowca", [75, 77], 452, 11.5, 18, 12.5),
    ("wc1", "przelecz", "Galewing Eagle", "Mag", [77, 79], 537, 11.5, 18, 12.5),
    ("wc2", "przelecz", "Galewing Eagle", "Mag", [79, 81], 598, -11.5, 20, 12.5),
    ("wc3", "przelecz", "Galewing Eagle", "Mag", [81, 83], 660, 11.5, 18, 12.5),
    ("ry1", "polka", "Rimebeard Yeti", "Wojownik/Mag (rzadki)", [84, 84], 760, -8, 22, 12),
]
ROZMIARY = {"Bellhorn Ram": {"wys": 5.2, "dl": 8.0}, "Cragtooth Marmot": {"wys": 3.5, "dl": 3.0},
            "Galewing Eagle": {"wys": 6.6, "szer": 8.0, "dl": 5.2}, "Rimebeard Yeti": {"wys": 7.7, "szer": 10.7},
            "Stone Shepherd": {"wys": 16.0, "szer": 17.0}}
PREDKOSC = {"Bellhorn Ram": 6, "Cragtooth Marmot": 8, "Galewing Eagle": 7, "Rimebeard Yeti": 4}
ZACHOWANIE = {"hala": "skubie trawę po pętli, dzwoni i odwraca się do gracza w promieniu 18",
              "nory": "biega od nory do nory, staje słupka i gwiżdże",
              "przelecz": "przelatuje nisko po pętli, ląduje i stroszy skrzydła",
              "polka": "powoli obchodzi półkę, zostawia ślady w śniegu"}
# przelot kamery (D-077): ten sam wzór co w Dżungli i Pustyni (13,4 s, zatrzymanie od 10,5 s, ryk 2,0 s od 10,7 s);
# Kamienny Pasterz ma 16 st, więc na końcu kamera stoi dalej i wyżej. Punkt: (t, o, v, wys., patrz o, v, wys., co widać)
PRZELOT = [
    (0.0, 12, 0, 27, 76, 0, 5, "start nad plecami gracza, za bramą Pustyni"),
    (1.2, 58, 10, 29, 156, 0, 3, "Base Camp: gniazdo jajka, stacja kolejki, Furtka Hali"),
    (2.7, 132, -12, 27, 296, 2, 3, "Bell Meadows i Drzewo Dzwonków na tle nieba"),
    (4.3, 306, 10, 27, 386, 0, 4, "potok z kładką i Whistle Burrows z Zębatą Skałą"),
    (6.1, 476, -8, 27, 566, 0, 4, "Skalne Wrota i Windy Pass"),
    (8.1, 666, 8, 24, 760, -6, 7, "most linowy i Avalanche Ledge z Jaskinią Sopli"),
    (9.6, 804, 0, 9, 880, 0, 10, "kamera nurkuje pod chorągiewki Bramy Kopczyków"),
    (10.5, 838, 0, 9, 880, 0, 9, "Stone Shepherd w kadrze, nad nim Krzywy Róg — zatrzymanie"),
    (13.4, 838, 0, 9, 880, 0, 9, "Strażnik uderza laską i ryczy, potem cięcie do gracza"),
]
STRAZNIK = {"potwor": "Stone Shepherd", "poziom": 85, "o_miejsca": 880, "o_areny": 886, "r": 26}
# punkty orientacyjne: (id, nazwa, robocza, o, v, wys, opis)
LANDMARKI = [
    ("kolejka", "Cable Car", "Dolna stacja kolejki", 42, 27, 11, "stacja z czerwonym kołem i wagonikiem; lina idzie ukosem nad pasem na lewe tarasy"),
    ("drzewo_dzwonkow", "Bell Tree", "Drzewo Dzwonków", 124, 26, 17, "maszt z poprzeczkami i dzwonami z brązu, od czubka sznury chorągiewek; stoi na tle nieba po stronie urwiska"),
    ("zebata_skala", "Cragtooth Rock", "Zębata Skała", 332, -29, 15, "głazowisko z nawisem i dwoma kryształowymi „siekaczami” — skała wygląda jak pysk świstaka"),
    ("wodospad", "Veil Falls", "Wodospad Welon", 540, -42, 36, "wodospad w wyrwie lewej ściany przełęczy, staw u stóp (miejsce na sekret krainy)"),
    ("jaskinia", "Icicle Cave", "Jaskinia Sopli", 760, -40, 15, "paszcza jaskini z soplami pod nawisem śniegu — leże Yeti"),
    ("dzwonnica", "Great Bell", "Wielki Dzwon", 902, -45, 34, "drewniana wieża z wielkim dzwonem z brązu nad areną Strażnika"),
    ("krzywy_rog", "The Crooked Horn", "Krzywy Róg", 932, -72, 112, "szczyt wygięty jak róg barana, z obręczami łupka i czapą bitej śmietany; stoi za areną, po lewej od Bramy Lodowca — cel całej krainy"),
    ("brama_lodowca", "Gate to the Glacier", "Brama Lodowca", 940, 0, 22, "łuk z granitu i lodu, za nim błękitny jęzor lodu"),
]
# oś Szlaku Dzwonków: punkty kontrolne (o, v); między nimi gładko. W osi (v = 0) przy przejściach i na brzegach cięć.
OS_SZLAKU = [(0, 0), (51, 0), (64, 0), (84, 0), (100, 4), (114, 6.5), (130, 4), (146, 0), (162, -4), (178, -6.5), (196, -4),
             (212, 0), (226, 4), (242, 6.5), (256, 3), (266, 0), (304, 0), (314, -4), (326, -6.5), (340, -4), (354, 0),
             (374, 4), (390, 6.5), (406, 4), (420, 0), (436, -4), (452, -6.5), (468, -3), (482, 0), (506, 0), (521, -4),
             (537, -6.5), (553, -4), (566, 0), (582, 4), (598, 6.5), (614, 4), (630, 0), (645, -4), (660, -6.5), (676, -3),
             (688, 0), (716, 0), (736, 5), (760, 7.5), (784, 5), (806, 0), (972, 0)]
ZOSTAW = [[0, 51], [64, 146], [270, 354], [486, 566], [694, 828], [854, 922], [928, 972]]   # jak Pustynia (o = u − wejście)


def os_szlaku(u):
    o = u - U0
    P = OS_SZLAKU
    if o <= P[0][0]:
        return P[0][1]
    for (a, va), (b, vb) in zip(P, P[1:]):
        if a <= o <= b:
            t = (o - a) / float(b - a)
            return va + (vb - va) * (1 - math.cos(math.pi * t)) / 2.0
    return P[-1][1]


def petla(oc, vc, a, b, n=8):
    return [[round(U0 + oc + a * math.cos(2 * math.pi * i / n), 1), round(vc + b * math.sin(2 * math.pi * i / n), 1)] for i in range(n)]


def zbuduj():
    przegrody = [{"id": i, "nazwa": n, "nazwa_robocza": r, "u_od": U0 + a, "u_do": U0 + b, "kolor": k,
                  "strefy": [z[0] for z in ZAGRODY if z[1] == i]} for i, n, r, a, b, k in STREFY]
    przejscia = [{"id": i, "nazwa": n, "nazwa_robocza": r, "miedzy": [przegrody[k]["id"], przegrody[k + 1]["id"]], "u_od": U0 + a, "u_do": U0 + b, "otwarcie": otw,
                  "wys_w_otwarciu": WYS_W_OTWARCIU.get(i, 0), "blokuje": blok, "opis": op}
                 for k, (i, n, r, a, b, otw, blok, op) in enumerate(PRZEJSCIA)]
    strefy = []
    for i, strefa, potwor, klasa, poz, oc, vc, a, b in ZAGRODY:
        strona = -1 if vc < 0 else 1
        strefy.append({"id": i, "podbiom": strefa, "potwor": potwor, "klasa": klasa, "poziomy": poz,
                       "poziomy_status": "robocze 65–85 z planu krainy; gra i tak nadpisuje poziomy swoimi",
                       "srodek": [U0 + oc, vc], "polosie": [a, b], "r": max(a, b) + 6, "y": 0, "wariant": None, "grupa": None,
                       "pole": [U0 + oc - 28, U0 + oc + 28, -34, 34], "zachowanie": ZACHOWANIE[strefa],
                       "trasa": petla(oc, vc, a, b), "liczba_wezlow": 8,
                       "dom": {"opis": "po stronie ściany / urwiska, poza pętlą", "pts": [[U0 + oc - 8, strona * 31.0], [U0 + oc + 10, strona * 31.5]]},
                       "naraz": 1 if i == "ry1" else 4, "max": 1 if i == "ry1" else 5, "odrodzenie_s": 300 if i == "ry1" else 12,
                       "odrodzenie_stale": i == "ry1"})
    return {
        "opis": "Góry („Whipcream Peaks”) jako odcinek wąskiego pasa — SZKIC 2, PROPOZYCJA (21.12.2026), bez budowy w Studio. "
                "Szkielet wzdłuż pasa = Pustynia + 940; kompozycja własna: lewa strona rośnie tarasami do Krzywego Rogu, "
                "prawa to urwisko z barierką i morzem chmur, zagrody leżą na przemian po jednej stronie Szlaku Dzwonków.",
        "wersja": 2, "status": "propozycja", "nazwa_robocza": "Whipcream Peaks (Hale Pod Czapą)",
        "zrodlo": "B&C/Gra/Góry — plan krainy (propozycja).md §2, §8; D-311, D-314, D-315",
        "pas": {"szerokosc": 72, "kulisy": 24, "niewidzialna_sciana_v": 38, "u_od": U0, "u_do": BRAMA_U + 6, "y": 0,
                "przesuniecie_wzgledem_pustyni_u": 940, "zakres_czesci_u": [U0 + 2, U0 + 972], "zakres_czesci_v": [-90, 90],
                "teren": "płasko (y = 0); wyjątki: koryto potoku (dno −0,85) i szczelina pod mostem linowym; za prawą krawędzią "
                         "urwisko do y −18 i morze chmur na y ok. −12 (głębiej niż −4 z kontroli poprzednich pasów — do decyzji)",
                "sciezka": "Szlak Dzwonków (Bell Trail): płyty kamienne 7,5 szer., kopczyki i chorągiewki co ok. 32 st"},
        "swiat": {"X0": X0, "Z0": Z0, "obrot_y": 0, "wzor": "świat = (X0 + u; y; Z0 + v)", "kontener": KONTENER,
                  "sasiad_pustynia": "przed budową usunąć Workspace/PustyniaPas/ZapowiedzGor (u 3756–3786) i koniec dalekiego tła Pustyni"},
        "przegrody": przegrody, "przejscia": przejscia,
        "miejsca": [
            {"id": "przybycie", "nazwa": "Przybycie (teleport i wejście z Pustyni)", "u": PRZYBYCIE_U, "v": 0, "y": 0, "patrz": [U0 + 66, 0]},
            {"id": "jajko", "nazwa": "Stanowisko jajka (Peak Egg) — gniazdo z kopczyka", "u": U0 + 38, "v": -21, "y": 0, "r": 6, "e": True},
            {"id": "kamien_powrotu", "nazwa": "Kamień Powrotu", "u": U0 + 14, "v": 22, "y": 0, "r": 3, "e": True},
            {"id": "brama_pustyni", "nazwa": "Brama do Gór (Pustynia-pas)", "u": U0, "v": 0, "otwarcie": [-8, 8],
             "opis": "mur Pustyni za plecami przybywającego — Góry go nie budują"},
            {"id": "brama_lodowca", "nazwa": "Gate to the Glacier", "u": BRAMA_U, "v": 0, "otwarcie": [-7, 7]},
        ],
        "strefy_spokoju": [{"id": "oboz", "u": [U0 + 2, U0 + 70], "v": [-36, 36], "opis": "cały Obóz pod Przełęczą"},
                           {"id": "przedbramie", "u": [U0 + 914, U0 + 946], "v": [-36, 36], "opis": "za Kręgiem Pasterza, przed Bramą Lodowca"}],
        "punkty_orientacyjne": [{"id": i, "nazwa": n, "nazwa_robocza": r, "u": U0 + o, "v": v, "wys": w, "opis": op}
                                for i, n, r, o, v, w, op in LANDMARKI],
        "strefy": strefy,
        "straznik": {"potwor": "Stone Shepherd", "poziom": STRAZNIK["poziom"], "miejsce": [U0 + STRAZNIK["o_miejsca"], 0], "y": 0.3,
                     "yaw_swiat": 1.5708, "patrzy": "w stronę wejścia (−u, czyli −X świata)", "odrodzenie_s": 120, "odrodzenie_stale": True,
                     "ryk": {"klip": "wiwat", "dl_s": 2.5, "zrodlo": "swiat/gory_potwory/klipy/kamienny_pasterz.py: klip „wiwat” (Pasterz nie ma klipu „ryk”)"}, "arena": {"srodek": [U0 + STRAZNIK["o_areny"], 0], "r": STRAZNIK["r"],
                     "opis": "jasna posadzka (kontrast ze Strażnikiem) z ciemnym obrzeżem z łupka (wierzch 0,3), dwunastoma promieniami i spiralą, krąg dziesięciu menhirów na r 30, "
                             "trzy kamienne owce, Wielki Dzwon na wieży po lewej, nad wszystkim Krzywy Róg"},
                     "otwiera": "brama_lodowca (osobno dla gracza)"},
        "rozmiary": ROZMIARY, "rozmiary_zrodlo": "szkice modeli swiat/gory_potwory (20.12.2026)",
        "przelot_kamery": {
            "kiedy": "pierwsze wejście gracza do Gór (D-077); flaga na gracza; przy kolejnych wejściach brak",
            "czas_s": PRZELOT[-1][0], "ryk_od_s": 10.7, "zatrzymanie_od_s": 10.5,
            "punkty": [{"t": t, "poz": [U0 + o, v, h], "patrz": [U0 + po, pv, ph], "pokazuje": co} for t, o, v, h, po, pv, ph, co in PRZELOT],
            "potem": "zaciemnienie 0,5 s i powrót kamery za plecy gracza w punkcie przybycia",
            "ruch": "krzywa Catmull-Rom jak w lesie (swiat/biom_las/pas/sprawdz_plan.krzywa_kamery)",
            "streaming": "przed startem serwer prosi o wczytanie okolic u = %d, %d, %d, %d" % (U0 + 176, U0 + 456, U0 + 706, U0 + 880)},
        "punkty_przybycia": [
            {"id": "miasteczko", "nazwa": "Krzywe Miasteczko", "swiat_xz": [-63.6, -771.5], "opis": "jak w poprzednich krainach", "od_poczatku": True},
            {"id": "gory", "nazwa": "Góry — Base Camp", "u": PRZYBYCIE_U, "v": 0, "y": 0, "patrz": [U0 + 66, 0], "kamera_opada_z_wys": 60,
             "od_poczatku": False, "odblokowanie": "po pokonaniu Hourglass Guardiana"},
            {"id": "gory_arena", "nazwa": "Góry — przed Kręgiem Pasterza (opcja)", "u": U0 + 818, "v": 0, "y": 0, "patrz": [U0 + 880, 0], "kamera_opada_z_wys": 60,
             "od_poczatku": False, "odblokowanie": "po pierwszym dojściu do Kręgu"},
            {"id": "lodowiec", "nazwa": "Lodowiec — przybycie", "u": BRAMA_U + 20, "v": 0, "y": 0, "patrz": [BRAMA_U + 66, 0], "kamera_opada_z_wys": 60,
             "od_poczatku": False, "odblokowanie": "po pokonaniu Stone Shepherda"}],
        "kolejne_biomy": [{"id": i, "nazwa": n, "u_od": BRAMA_U + 6 + 940 * k, "u_do": BRAMA_U + 946 + 940 * k,
                           "swiat_x": [X0 + BRAMA_U + 6 + 940 * k, X0 + BRAMA_U + 946 + 940 * k], "przybycie_u": BRAMA_U + 20 + 940 * k,
                           "status": "rezerwacja miejsca; długość robocza jak las"}
                          for k, (i, n) in enumerate([("lodowiec", "Lodowiec"), ("wulkan", "Wulkaniczny"), ("krysztal", "Kryształowy")])],
        "zasady": {"walke_zaczyna": "gracz: podpowiedź E w promieniu 8 (na telefonie przycisk); potwór nigdy nie atakuje sam",
                   "smycz": 10, "odstep_min": 20, "blokada_domu": 12, "dom_od_wezlow": [9, 20],
                   "skracanie": "czas = baza / (1 + 0,15 × (gracze w strefie − 1)), najmniej 10 s",
                   "skalowanie": "naraz to liczba przy ok. 8 graczach; mniej graczy → mniej (najmniej połowa), więcej → do max",
                   "predkosc": PREDKOSC,
                   "plac_walki_r": 6.5,   # walka toczy się na arenie (ArenyWalki/Gory), wokół węzła musi być wolno tylko na przejście potwora
                    "plac_walki_wys_max": 1.6, "sciezka_wolna_y": [0.6, 7.0], "sznury_nad_szlakiem_min_y": 12.0},
        "os_szlaku": [[U0 + o, v] for o, v in OS_SZLAKU],
        "przycinarka_propozycja_wpisu": {
            "uwaga": "wpisane 23.12.2026 do swiat/biomy/wymiary_pasa.json",
            "id": "gory", "plan": "swiat/gory_pas/plan_gor.json", "czesci": "swiat/gory_pas/czesci.json",
            "znaczniki": "swiat/gory_pas/znaczniki.json", "wyj": "swiat/gory_pas/krotki", "plik_planu": "plan_gor.json",
            "kotwica_u": PRZYBYCIE_U, "po_biomie": "pustynia", "wejscie_u": U0, "brama_u": BRAMA_U,
            "zostaw": [[U0 + a, U0 + b] for a, b in ZOSTAW], "pomin_grupy": [], "styl_wlasny": True,
            "wstegi": ["Szlak", "Szlak obrzeże", "Szlak płyty"],
            "strefy": {"br1": ["br1", "br2", "br3"], "cm1": ["cm1", "cm2", "cm3"], "wc1": ["wc1", "wc2", "wc3"], "ry1": ["ry1"]}},
        "teksty": {"baner": "WHIPCREAM PEAKS", "wejscie": "Defeat the Hourglass Guardian to enter", "brama": "Defeat the Stone Shepherd to open"},
        "budzet_czesci": {"cel": 9000, "limit": 12000},
    }


def zapisz(P=None, plik=None):
    P = P or zbuduj()
    with open(plik or os.path.join(TU, "plan_gor.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(P, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return P


if __name__ == "__main__":
    zapisz()
    print("zapisano plan_gor.json")
