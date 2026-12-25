# -*- coding: utf-8 -*-
"""Plan aren walki zależnych od biomu (D-095) — SAME DANE. Generator (generuj.py) zamienia je na części.

Układ SCENY walki (jak odtwarzacz): X w prawo na ekranie, Y w górę od płyty placu, Z ku kamerze planu ogólnego.
Kąty `kat` / `luki` w stopniach od osi +X ku +Z:  90° = strona widowni (za kamerą planu ogólnego), 270° = tło za
plecami walczących (najczęściej w kadrze), 0° = za przeciwnikiem, 180° = za graczem.

Warstwy (od placu na zewnątrz): plac (r 22, jak dzisiejszy podest) → obręcz (≤ 1 wys.) → bliskie rekwizyty (niskie,
poza torami kamer) → kulisy boczne (wyższe rzeczy tylko w klinach ±X, gdzie kamery nie latają) → ściana biomu → korony /
dachy → dalekie sylwety zamykające horyzont. Wysokie rzeczy generator sam odsuwa poza wolną przestrzeń kamer
(profil_kamer.json z kamery.py), a kontrola (sprawdz.py) sprawdza to na punktach każdej części.

Nowa arena (Dżungla i dalej, swiat/biomy/PLAN_BIOMOW.md): nowy wpis w ARENY — nazwa, model, biom, źródła walk (nazwy
kontenerów albo atrybut BiomAreny kontenera), położenie w świecie, ziarno, grunt, plac, obręcz, warstwy z rodzinami
z rekwizyty.RODZINY, sylwety, nastrój i detale. Nowa rodzina = funkcja w rekwizyty.py + wpis w generuj.RODZINY.
Status: propozycja (D-095 zapisuje decyzję „arena zmienia się z biomem”; wygląd do akceptacji Karola).
"""

R_PLAC = 22.0              # = Ustawienia.PROMIEN_PODESTU (plac walki i wolna przestrzeń aktorów jak dziś)
R_GRUNT = 240.0
BUDZET = 1200              # części na arenę (uzasadnienie: PROJEKT.md, rozdz. „Budżet”)
BUDZET_TWARDY = 1500
# przeciwnicy, z którymi liczono wolną przestrzeń kamer trzech aren z 17.11 (las, Bagno, plac) — zestaw zamrożony,
# żeby nowi potwory innych biomów (Dżungla: Wąż Stu Lian 18 wys.) nie zmieniali tych aren; arena z wpisem
# „przeciwnicy” ma własny profil (<arena>/profil_kamer.json)
PRZECIWNICY_17_11 = ["lesny_slime", "cierniowy_wilk", "muchomornik", "lesny_troll", "straznik_lasu",
                     "rechotek", "bulgotnik", "klodoklap", "ropucha_z_chatka", "straznik_topieli"]

ARENY = {
    # ------------------------------------------------------------------------------------------------ LAS
    # Słoneczna polana w starym lesie: jasny, ubity plac i nasłoneczniona trawa wokół, za nimi ciemniejsze wnętrze lasu
    # (postacie czytają się na ciemniejszym tle), olbrzymie pnie z koronami wysoko nad polaną (dziura nieba nad placem),
    # smugi światła między pniami, wielkie muchomory jako kulisy po bokach walczących.
    "las": {
        "nazwa": "Polana Pod Koronami",
        "model": "Las",
        "biom": "las",
        "zrodla": ["LasPotwory", "LasPasGra"],
        "O": (-3000.0, 0.0, 1000.0),
        "ziarno": 1711,
        "grunt": {"y": -0.6, "kolor": "runo_ciemne", "mat": "Grass",
                  "laty": [{"r": 54.0, "kolor": "runo", "mat": "Grass"}, {"r": 34.0, "kolor": "arena_slonce", "mat": "Grass"}],
                  "plamy": {"n": 10, "r": (62, 190), "rozmiar": (10, 24), "kolory": ["runo_boru", "lisc_ciemny"]}},
        "plac": {"styl": "ziemia", "kolory": ["arena_ziemia", "arena_ziemia_jasna", "tusz"], "material": "Sand"},
        "obrecz": {"rodzina": "kamien_obreczy", "r": 23.6, "n": 24, "k": (0.75, 1.1)},
        "warstwy": [
            {"grupa": "Bliskie", "rodzina": "wysepka_lasu", "luki": [(205, 335)], "r": (31, 50), "n": 6, "k": (0.9, 1.15),
             "min_odstep": 12.0, "dosun": True},
            {"grupa": "Bliskie", "rodzina": "wysepka_lasu", "luki": [(35, 145)], "r": (36, 78), "n": 4, "k": (0.9, 1.1),
             "min_odstep": 16.0},
            {"grupa": "Bliskie", "rodzina": "kepa_grzybow", "luki": [(225, 315)], "r": (44, 58), "n": 3, "k": (1.0, 1.2),
             "min_odstep": 14.0, "dosun": True},
            {"grupa": "Bliskie", "rodzina": "paproc", "luki": [(195, 345)], "r": (27, 40), "n": 10, "k": (1.0, 1.3)},
            {"grupa": "Bliskie", "rodzina": "mech_plat", "luki": [(0, 360)], "r": (26, 70), "n": 12, "k": (1.6, 3.2)},
            # ściana lasu: ciemniejsze krzaki przed pniami, dwa rzędy drzew coraz ciemniejsze ku głębi
            {"grupa": "Sciana", "rodzina": "krzak", "luki": [(0, 360)], "r": (60, 92), "n": 16, "k": (1.1, 1.6), "dosun": True},
            {"grupa": "Sciana", "rodzina": "drzewo_lasu", "warianty": ["dab", "okraglak", "sosna", "smukly", "swierk", "jarzebina"],
             "luki": [(0, 360)], "r": (66, 98), "n": 26, "k": (1.25, 1.75), "dosun": True, "min_odstep": 12.0, "cien": (0.74, 0.9)},
            {"grupa": "Sciana", "rodzina": "drzewo_lasu", "warianty": ["dab", "okraglak", "sosna", "swierk"],
             "luki": [(0, 360)], "r": (100, 124), "n": 16, "k": (1.6, 2.1), "dosun": True, "min_odstep": 16.0, "cien": (0.62, 0.76)},
            {"grupa": "Sciana", "rodzina": "drzewo_lasu", "warianty": ["grzyb"], "luki": [(215, 325)], "r": (62, 76), "n": 3,
             "k": (1.8, 2.3), "dosun": True, "min_odstep": 18.0},
        ],
        "punkty": [
            # kulisy boczne: tuż za walczącymi, na brzegach kadru planu ogólnego (kliny ±X są wolne od kamer)
            {"grupa": "Kulisy", "rodzina": "grzyb", "kat": 2, "r": 40, "k": 1.75, "ry": 200},
            {"grupa": "Kulisy", "rodzina": "grzyb", "kat": 352, "r": 46, "k": 1.25, "ry": 40},
            {"grupa": "Kulisy", "rodzina": "glaz", "kat": 10, "r": 29, "k": 0.85, "ry": 15},
            {"grupa": "Kulisy", "rodzina": "krzak", "kat": 357, "r": 26, "k": 1.2},
            {"grupa": "Kulisy", "rodzina": "grzyb", "kat": 178, "r": 40, "k": 1.9, "ry": 20},
            {"grupa": "Kulisy", "rodzina": "grzyb", "kat": 188, "r": 46, "k": 1.35, "ry": 110},
            {"grupa": "Kulisy", "rodzina": "glaz", "kat": 170, "r": 30, "k": 0.95, "ry": 200},
            {"grupa": "Kulisy", "rodzina": "krzak", "kat": 184, "r": 26, "k": 1.1},
            # olbrzymie pnie — znak polany; korony wychodzą nad polanę (wysoko, nad kamerami)
            {"grupa": "Olbrzymy", "rodzina": "olbrzym", "kat": 238, "r": 68, "k": 1.2, "ry": 20, "korona_ku": 58},
            {"grupa": "Olbrzymy", "rodzina": "olbrzym", "kat": 283, "r": 72, "k": 1.35, "ry": 75, "korona_ku": 103},
            {"grupa": "Olbrzymy", "rodzina": "olbrzym", "kat": 322, "r": 66, "k": 1.15, "ry": 140, "korona_ku": 142},
            {"grupa": "Olbrzymy", "rodzina": "olbrzym", "kat": 12, "r": 56, "k": 1.05, "ry": 200, "korona_ku": 192},
            {"grupa": "Olbrzymy", "rodzina": "olbrzym", "kat": 168, "r": 56, "k": 1.1, "ry": 300, "korona_ku": 348},
            {"grupa": "Olbrzymy", "rodzina": "olbrzym", "kat": 100, "r": 96, "k": 1.3, "ry": 10, "korona_ku": 280},
            {"grupa": "Swiatlo", "rodzina": "promien_swiatla", "kat": 232, "r": 64, "h": 36, "szer": 4.5, "ry": 10, "pochyl": 16},
            {"grupa": "Swiatlo", "rodzina": "promien_swiatla", "kat": 308, "r": 65, "h": 34, "szer": 3.2, "ry": 40, "pochyl": 18},
            {"grupa": "Swiatlo", "rodzina": "promien_swiatla", "kat": 214, "r": 66, "h": 38, "szer": 3.8, "ry": -20, "pochyl": 14},
        ],
        "korony_nad": {"y": (31.0, 40.0), "r_wew": 34.0, "r_zew": 104.0, "n": 20, "dl": (26, 40), "szer": (18, 28),
                       "kolory": [["lisc_ciemny", "lisc"], ["igla", "lisc_ciemny"], ["lisc_ciemny", "lisc_jasny"]]},
        "sylwety": [
            {"rodzina": "korona_daleka", "r": (132, 160), "krok_kata": 9.0, "k": (1.5, 2.0), "kolor": "sylweta_1"},
            {"rodzina": "korona_daleka", "r": (165, 195), "krok_kata": 11.0, "k": (1.8, 2.4), "kolor": "sylweta_2"},
            {"rodzina": "wzgorze", "r": (205, 224), "krok_kata": 14.0, "szer": (90, 130), "wys": (46, 64), "kolor": "arena_wzgorze_las"},
            {"rodzina": "korona_daleka", "r": (198, 220), "krok_kata": 15.0, "k": (2.3, 2.9), "kolor": "sylweta_3"},
            {"rodzina": "wal", "r": 232.0, "wys": 26.0, "kolor": "arena_mgla_las", "n": 24},
        ],
        "nastroj": {"Density": 0.34, "Offset": 0.18, "Haze": 1.3, "Glare": 0.0, "Color": "CFE3C9", "Decay": "86A889"},
        "detale": [
            {"typ": "liscie", "n": 14, "r": [26, 60], "y": [6, 26], "kolory": ["E8782A", "F2B83A", "A8D84E", "72BF3A"]},
            {"typ": "pylki", "punkty": "Swiatlo", "kolor": "FFE9A0", "tempo": 4},
        ],
    },
    # ------------------------------------------------------------------------------------------------ BAGNO
    # Wersja Candy Sky (24.12.2026, lista poprawek Pawła pkt 3): jasny pomost z kwiatem grzybienia w środku nad turkusową
    # wodą; na osi tła landmark — Chata-Latarnia z różowym dachem i wieżyczką z zieloną latarnią (symbol Topieli), do niej
    # prowadzi kładka; po bokach chatki na palach, kwiaty lotosu, trzciny i okrągłe korony drzew jak na mapie Bagna.
    "bagno": {
        "nazwa": "Pomost Nad Topielą",
        "model": "Bagno",
        "biom": "bagno",
        "zrodla": ["BagnoPasGra"],
        "O": (-3000.0, 0.0, 1800.0),
        "ziarno": 2711,
        # kolory mapy Bagna w Candy Sky (swiat/biomy/styl_candy.json) — te same klucze rodzin, jaśniejsze kolory
        "paleta": {
            "bagno_woda": "7ADFD4", "bagno_ton": "52C9C6", "bagno_rzesa": "95D84C", "bagno_deska": "D6A25C",
            "bagno_deska_ciemna": "A8743F", "bagno_trawa": "79CA51", "bagno_trawa_jasna": "8FDB62", "bagno_kora": "A8743F",
            "bagno_suche": "B98F5E", "bagno_trzcina": "8FD35A", "bagno_palka": "C27F2C", "bagno_broda": "86D8BA",
            "bagno_kwiat": "F58CC4", "bagno_mgla": "EFFAF4", "drewno": "E0AC62", "drewno_ciemne": "A8743F", "tusz": "8A5A28",
            "trzcina": "A6DE5C", "metal_ciemny": "8B9BAF", "kamien_cokol": "A9BDD6",
            "arena_mgla_bagno": "CDEEE6", "arena_wzgorze_bagno": "A4DACB", "bagno_sylweta_1": "62C6A4",
            "bagno_sylweta_2": "92D8C8", "bagno_sylweta_3": "BCE6E4",
        },
        "grunt": {"y": -1.8, "kolor": "bagno_ton", "mat": "SmoothPlastic", "woda": True,
                  "laty": [{"r": 46.0, "kolor": "bagno_woda", "mat": "SmoothPlastic"}],
                  "plamy": {"n": 12, "r": (50, 180), "rozmiar": (4, 11), "kolory": ["bagno_woda"]}},
        "plac": {"styl": "pomost", "kolory": ["bagno_deska", "bagno_deska_ciemna", "tusz"], "material": "SmoothPlastic",
                 "kwiat": True},
        "obrecz": {"rodzina": "pal_obreczy", "r": 22.9, "n": 16, "k": (0.9, 1.0), "przerwy": [(262, 278)]},
        "warstwy": [
            {"grupa": "Bliskie", "rodzina": "grzybien", "luki": [(0, 360)], "r": (26, 62), "n": 16, "k": (0.9, 1.6)},
            {"grupa": "Bliskie", "rodzina": "lotos", "luki": [(225, 258), (282, 315)], "r": (38, 60), "n": 4, "k": (1.0, 1.4),
             "dosun": True, "min_odstep": 9.0},
            {"grupa": "Bliskie", "rodzina": "lotos", "luki": [(30, 150)], "r": (32, 70), "n": 4, "k": (0.9, 1.3),
             "min_odstep": 12.0},
            {"grupa": "Bliskie", "rodzina": "kepa_z_trzcina", "luki": [(200, 245), (295, 340)], "r": (34, 56), "n": 4, "k": (0.9, 1.2),
             "dosun": True, "min_odstep": 12.0},
            {"grupa": "Bliskie", "rodzina": "kepa_z_trzcina", "luki": [(30, 150)], "r": (40, 84), "n": 4, "k": (0.9, 1.2),
             "min_odstep": 14.0},
            # ściana Bagna: trzcina i okrągłe korony; za chatą (245…295) przerwa, żeby sylwetka landmarku była czysta
            {"grupa": "Sciana", "rodzina": "kepa_trzciny", "luki": [(0, 245), (295, 360)], "r": (60, 94), "n": 7, "k": (1.0, 1.0),
             "dosun": True},
            {"grupa": "Sciana", "rodzina": "drzewo_candy", "luki": [(0, 242), (298, 360)], "r": (68, 100), "n": 16, "k": (0.95, 1.3),
             "dosun": True, "min_odstep": 14.0},
            {"grupa": "Sciana", "rodzina": "drzewo_candy", "luki": [(0, 246), (294, 360)], "r": (106, 128), "n": 9, "k": (1.2, 1.6),
             "dosun": True, "min_odstep": 17.0},
            {"grupa": "Sciana", "rodzina": "kepa", "luki": [(0, 360)], "r": (64, 120), "n": 8, "k": (4.0, 7.0), "dosun": True},
        ],
        "punkty": [
            # kulisy boczne (±X): okrągłe drzewa, trzcina i pale z latarniami tuż za walczącymi
            {"grupa": "Kulisy", "rodzina": "drzewo_candy", "kat": 3, "r": 40, "k": 0.8, "ry": 30},
            {"grupa": "Kulisy", "rodzina": "kepa_trzciny", "kat": 354, "r": 27},
            {"grupa": "Kulisy", "rodzina": "kepa_trzciny", "kat": 9, "r": 29},
            {"grupa": "Kulisy", "rodzina": "latarnia_pal", "kat": 0, "r": 25.5, "h": 6.0, "ry": 90},
            {"grupa": "Kulisy", "rodzina": "drzewo_candy", "kat": 177, "r": 40, "k": 0.85, "ry": 200},
            {"grupa": "Kulisy", "rodzina": "kepa_trzciny", "kat": 186, "r": 27},
            {"grupa": "Kulisy", "rodzina": "kepa_trzciny", "kat": 171, "r": 29},
            {"grupa": "Kulisy", "rodzina": "latarnia_pal", "kat": 180, "r": 25.5, "h": 6.0, "ry": 270},
            # kładka do Chaty-Latarni na osi tła, chatki po bokach, wieża, łódka
            {"grupa": "Chaty", "rodzina": "kladka", "kat": 270, "r_od": 22.0, "r_do": 72.0, "szer": 6.0},
            {"grupa": "Chaty", "rodzina": "chata_latarnia", "kat": 270, "r": 82, "k": 1.0, "ry": 0},
            {"grupa": "Chaty", "rodzina": "chata_na_palach", "kat": 236, "r": 70, "k": 0.9, "ry": 36, "h0": 4.6},
            {"grupa": "Chaty", "rodzina": "chata_na_palach", "kat": 306, "r": 72, "k": 0.85, "ry": -40, "h0": 5.0},
            {"grupa": "Chaty", "rodzina": "lodka", "kat": 252, "r": 27.5, "ry": 85},
            {"grupa": "Chaty", "rodzina": "latarnia_pal", "kat": 264, "r": 62, "h": 6.5, "ry": 0},
            {"grupa": "Chaty", "rodzina": "latarnia_pal", "kat": 276, "r": 62, "h": 6.5, "ry": 180},
            {"grupa": "Chaty", "rodzina": "chata_na_palach", "kat": 112, "r": 98, "k": 1.05, "ry": 180, "h0": 5.0},
            {"grupa": "Chaty", "rodzina": "wieza_obserwacyjna", "kat": 68, "r": 100, "k": 1.0, "ry": 15},
        ],
        "sylwety": [
            {"rodzina": "sylweta_candy", "r": (138, 165), "krok_kata": 12.0, "k": (1.3, 1.8), "kolor": "bagno_sylweta_1"},
            {"rodzina": "sylweta_candy", "r": (170, 200), "krok_kata": 13.0, "k": (1.6, 2.2), "kolor": "bagno_sylweta_2"},
            {"rodzina": "wzgorze", "r": (206, 224), "krok_kata": 15.0, "szer": (90, 130), "wys": (30, 46), "kolor": "arena_wzgorze_bagno"},
            {"rodzina": "sylweta_candy", "r": (200, 222), "krok_kata": 17.0, "k": (2.0, 2.6), "kolor": "bagno_sylweta_3"},
            {"rodzina": "wal", "r": 232.0, "wys": 44.0, "kolor": "arena_mgla_bagno", "n": 24},
        ],
        "mgla_platy": {"n": 5, "r": (60, 130), "dl": (20, 34), "szer": (10, 18), "y": -1.55, "alfa": 0.75},
        "nastroj": {"Density": 0.28, "Offset": 0.1, "Haze": 1.2, "Glare": 0.0, "Color": "D7F1EC", "Decay": "92D4D0"},
        "detale": [
            {"typ": "ogniki", "n": 9, "r": [30, 84], "y": [0.5, 6.0], "kolor": "C8E05A", "swiatla": 3},
            {"typ": "babelki", "n": 10, "r": [25, 70], "kolor": "D9FFF6"},
        ],
    },
    # ------------------------------------------------------------------------------------------------ PRÓBA
    # Plac ćwiczeń pod murem miasteczka: piaszczysty krąg z kredowym pierścieniem i niską barierką, manekiny, stojaki
    # z drewnianą bronią i tarcze łucznicze po bokach walczących, w tle trybuna, namioty, chorągwie z girlandą, za nimi
    # mur z bramą i dachy domków, na wzgórzu w dali twierdza. Od strony widowni łąka i drzewa.
    "proba": {
        "nazwa": "Plac Ćwiczeń Pod Murem",
        "model": "Proba",
        "biom": "proba",
        "zrodla": ["TestWalki2"],
        "O": (-3000.0, 0.0, 2600.0),
        "ziarno": 3711,
        "grunt": {"y": -0.5, "kolor": "trawa", "mat": "Grass",
                  "laty": [{"r": 31.0, "kolor": "arena_piasek_ciemny", "mat": "Sand"}],
                  "plamy": {"n": 10, "r": (50, 190), "rozmiar": (8, 18), "kolory": ["lisc", "lisc_jasny", "bruk"]}},
        "plac": {"styl": "piasek", "kolory": ["arena_piasek", "arena_kreda", "tusz"]},
        "obrecz": {"rodzina": "barierka", "r": 24.4, "n": 30, "k": (1.0, 1.0), "przerwy": [(80, 100), (262, 278)]},
        "warstwy": [
            {"grupa": "Bliskie", "rodzina": "bela_siana", "luki": [(205, 255), (285, 335)], "r": (31, 46), "n": 5, "k": (0.9, 1.1),
             "min_odstep": 6.0},
            {"grupa": "Bliskie", "rodzina": "kwiaty", "luki": [(30, 150)], "r": (30, 80), "n": 10, "k": (1.0, 1.0)},
            {"grupa": "Bliskie", "rodzina": "kanciak", "luki": [(190, 350)], "r": (30, 56), "n": 4, "k": (0.8, 1.1)},
            {"grupa": "Sciana", "rodzina": "manekin", "luki": [(215, 250), (290, 325)], "r": (60, 72), "n": 4, "k": (1.0, 1.15),
             "dosun": True, "twarza": True, "min_odstep": 7.0},
            {"grupa": "Sciana", "rodzina": "drzewo_miasta", "luki": [(15, 165)], "r": (70, 104), "n": 12, "k": (1.15, 1.5),
             "dosun": True, "min_odstep": 14.0},
            {"grupa": "Sciana", "rodzina": "drzewo_miasta", "luki": [(170, 200), (340, 10)], "r": (60, 84), "n": 4, "k": (1.1, 1.4),
             "dosun": True, "min_odstep": 14.0},
            {"grupa": "Miasto", "rodzina": "domek_tla", "luki": [(205, 335)], "r": (104, 124), "n": 10, "k": (1.0, 1.0), "dosun": True,
             "twarza": True, "min_odstep": 15.0},
            {"grupa": "Miasto", "rodzina": "domek_tla", "luki": [(30, 150)], "r": (108, 126), "n": 4, "k": (1.0, 1.0), "dosun": True,
             "twarza": True, "min_odstep": 20.0},
        ],
        "punkty": [
            # kulisy boczne (±X): manekiny, stojaki z bronią, tarcze łucznicze, bele
            {"grupa": "Kulisy", "rodzina": "manekin", "kat": 354, "r": 28.5, "k": 1.05},
            {"grupa": "Kulisy", "rodzina": "manekin", "kat": 8, "r": 30.5, "k": 1.0, "ry": 20},
            {"grupa": "Kulisy", "rodzina": "stojak_broni", "kat": 1, "r": 35.5},
            {"grupa": "Kulisy", "rodzina": "bela_siana_dwie", "kat": 351, "r": 39, "k": 1.05},
            {"grupa": "Kulisy", "rodzina": "tarcza_lucznicza", "kat": 176, "r": 30, "k": 1.05},
            {"grupa": "Kulisy", "rodzina": "manekin", "kat": 188, "r": 29, "k": 1.05, "ry": -15},
            {"grupa": "Kulisy", "rodzina": "stojak_broni", "kat": 181, "r": 36},
            {"grupa": "Kulisy", "rodzina": "bela_siana_dwie", "kat": 170, "r": 39, "k": 1.0},
            # tło: trybuna, namioty, chorągwie z girlandą przed bramą
            {"grupa": "Tlo", "rodzina": "trybuna", "kat": 236, "r": 64, "dl": 16.0},
            {"grupa": "Tlo", "rodzina": "namiot", "kat": 304, "r": 66},
            {"grupa": "Tlo", "rodzina": "namiot", "kat": 210, "r": 74, "kolory": ["dach_twierdza", "biel"]},
            {"grupa": "Tlo", "rodzina": "choragiew", "kat": 256, "r": 66, "wys": 15.0, "kolor": "dach_karczma", "ry": 0},
            {"grupa": "Tlo", "rodzina": "choragiew", "kat": 284, "r": 66, "wys": 15.0, "kolor": "dach_twierdza", "ry": 0},
            {"grupa": "Tlo", "rodzina": "choragiew", "kat": 4, "r": 44, "wys": 13.0, "kolor": "zloto", "ry": 90},
            {"grupa": "Tlo", "rodzina": "choragiew", "kat": 176, "r": 44, "wys": 13.0, "kolor": "dach_gildia", "ry": 90},
            {"grupa": "Tlo", "rodzina": "girlanda", "kat1": 256, "r1": 66, "kat2": 284, "r2": 66, "y": 13.6},
            # od strony widowni: jarmark przy placu (za wolną przestrzenią kamer)
            {"grupa": "Tlo", "rodzina": "stragan", "kat": 68, "r": 96, "towar": "chleby", "kolory": ["dach_stajnia", "biel"]},
            {"grupa": "Tlo", "rodzina": "stragan", "kat": 92, "r": 98, "towar": "jablka", "kolory": ["dach_karczma", "biel"]},
            {"grupa": "Tlo", "rodzina": "stragan", "kat": 116, "r": 96, "towar": "tkaniny", "kolory": ["dach_sklep", "biel"]},
            # mur miasteczka z bramą na osi tła i basztami
            {"grupa": "Mur", "rodzina": "mur_luk", "luk": (205, 335), "r": 96, "wys": 10.0, "brama": 270,
             "wieze": [208, 238, 302, 332]},
        ],
        "sylwety": [
            {"rodzina": "dach_daleki", "r": (136, 160), "krok_kata": 7.0, "k": (1.0, 1.5), "kolor": "arena_dach_daleki",
             "luki": [(195, 345)]},
            {"rodzina": "korona_daleka", "r": (140, 170), "krok_kata": 9.0, "k": (1.4, 1.9), "kolor": "sylweta_1", "luki": [(350, 190)]},
            {"rodzina": "korona_daleka", "r": (174, 198), "krok_kata": 11.0, "k": (1.6, 2.1), "kolor": "sylweta_2"},
            {"rodzina": "wzgorze", "r": (204, 224), "krok_kata": 14.0, "szer": (90, 130), "wys": (40, 58), "kolor": "arena_wzgorze_miasto"},
            {"rodzina": "zamek_daleki", "kat": 266, "r": 196, "k": 1.25, "y": 30.0},
            {"rodzina": "wal", "r": 232.0, "wys": 24.0, "kolor": "arena_mgla_miasto", "n": 24},
        ],
        "nastroj": {"Density": 0.27, "Offset": 0.24, "Haze": 1.1, "Glare": 0.25, "Color": "EADBC2", "Decay": "C9A27A"},
        "detale": [
            {"typ": "choragiewki", "grupa": "Tlo"},
            {"typ": "kurz", "r": [24, 40], "kolor": "E6C489"},
            {"typ": "ptaki", "n": 3, "r": [70, 120], "y": [44, 60]},
        ],
    },
    # ------------------------------------------------------------------------------------------------ DŻUNGLA
    # Kamienny dziedziniec zarośniętej świątyni: na osi tła schodkowa świątynia z kapliczką, obok wodospad z omszałej
    # skały, po bokach walczących posągi strażników oplecione lianami, olbrzymie liście i świecące kwiaty, wokół drzewa
    # dżungli z koronami-parasolami domykającymi niebo; w walce opadają płatki i krążą świetliki. Tło za walczącymi to
    # stonowany kamień świątyni (zielony potwór nie ginie na zielonym tle — ryzyko z PLAN_BIOMOW).
    "dzungla": {
        "nazwa": "Dziedziniec Zarośniętej Świątyni",
        "model": "Dzungla",
        "biom": "dzungla",
        "zrodla": ["DzunglaPasGra"],
        "O": (-3000.0, 0.0, 3400.0),
        "ziarno": 4711,
        # potwory Dżungli (ostateczne klucze 18.11, wymiary z swiat/test_walki2/dane; pas DzunglaPasGra wystawia tylko je)
        "przeciwnicy": ["zwijogon", "gebokwiat", "kokosowy_silacz", "pancernik_ruin", "waz_stu_lian"],
        "grunt": {"y": -0.6, "kolor": "dzungla_grunt", "mat": "Grass",
                  "laty": [{"r": 50.0, "kolor": "dzungla_grunt_jasny", "mat": "Grass"}, {"r": 31.0, "kolor": "dzungla_kamien_ciemny",
                                                                                         "mat": "Slate"}],
                  "plamy": {"n": 10, "r": (58, 190), "rozmiar": (8, 20), "kolory": ["dzungla_ziemia", "lisc_ciemny", "dzungla_grunt_jasny"]}},
        "plac": {"styl": "kamien", "kolory": ["dzungla_kamien", "dzungla_kamien_jasny", "dzungla_kamien_ciemny"]},
        "obrecz": {"rodzina": "kamien_obreczy", "r": 23.6, "n": 22, "k": (0.8, 1.15), "kolor": "dzungla_kamien", "przerwy": [(262, 278)]},
        "warstwy": [
            {"grupa": "Bliskie", "rodzina": "kwiat_swiecacy", "luki": [(200, 250), (290, 340)], "r": (28, 46), "n": 4, "k": (0.9, 1.2),
             "min_odstep": 7.0},
            {"grupa": "Bliskie", "rodzina": "lisc_parasol", "luki": [(200, 252), (288, 340)], "r": (34, 54), "n": 5, "k": (0.5, 0.65), "dosun": True,
             "min_odstep": 8.0},
            {"grupa": "Bliskie", "rodzina": "kolumna_zlamana", "luki": [(210, 250), (290, 330)], "r": (40, 56), "n": 3, "k": (0.9, 1.1),
             "dosun": True, "min_odstep": 12.0},
            {"grupa": "Bliskie", "rodzina": "kanciak_dzungli", "luki": [(190, 350)], "r": (28, 52), "n": 5, "k": (0.9, 1.3)},
            {"grupa": "Bliskie", "rodzina": "mech_plat", "luki": [(0, 360)], "r": (26, 70), "n": 6, "k": (1.6, 3.0)},
            {"grupa": "Bliskie", "rodzina": "kepa_parasoli", "luki": [(30, 150)], "r": (40, 86), "n": 4, "k": (0.8, 1.0), "min_odstep": 14.0},
            {"grupa": "Bliskie", "rodzina": "kwiat_swiecacy", "luki": [(30, 150)], "r": (32, 80), "n": 3, "k": (0.9, 1.1), "min_odstep": 10.0},
            {"grupa": "Bliskie", "rodzina": "krzew_dzungli", "luki": [(40, 140)], "r": (36, 84), "n": 2, "k": (0.9, 1.2), "min_odstep": 12.0,
             "kwiat": "dz_kwiat_czerwony"},
            # ściana dżungli z roślin mapy (swiat/dzungla_pas/rosliny.py): kępy liści-parasoli przed drzewami, drzewa-olbrzymy
            # i figowce z koronami-parasolami, palmy
            {"grupa": "Sciana", "rodzina": "kepa_parasoli", "luki": [(288, 252)], "r": (60, 92), "n": 10, "k": (1.1, 1.4), "dosun": True,
             "min_odstep": 9.0},
            {"grupa": "Sciana", "rodzina": "drzewo_dzungli", "luki": [(286, 254)], "r": (66, 100), "n": 14, "k": (1.0, 1.3), "dosun": True,
             "min_odstep": 13.0, "cien": (0.85, 1.0)},
            {"grupa": "Sciana", "rodzina": "figowiec", "luki": [(286, 254)], "r": (70, 100), "n": 4, "k": (1.1, 1.35), "dosun": True,
             "min_odstep": 14.0, "cien": (0.85, 1.0)},
            {"grupa": "Sciana", "rodzina": "palma", "luki": [(286, 254)], "r": (70, 104), "n": 5, "k": (1.1, 1.4), "dosun": True,
             "min_odstep": 12.0},
            {"grupa": "Sciana", "rodzina": "drzewo_dzungli", "luki": [(0, 360)], "r": (102, 126), "n": 10, "k": (1.25, 1.55), "dosun": True,
             "min_odstep": 16.0, "cien": (0.7, 0.85)},
        ],
        "punkty": [
            # kulisy boczne (±X): posągi strażników, olbrzymie liście, świecące kwiaty
            {"grupa": "Kulisy", "rodzina": "posag_dzungli", "kat": 0, "r": 30, "k": 1.0},
            {"grupa": "Kulisy", "rodzina": "posag_dzungli", "kat": 180, "r": 30, "k": 1.0},
            {"grupa": "Kulisy", "rodzina": "kepa_parasoli", "kat": 352, "r": 37, "k": 1.2},
            {"grupa": "Kulisy", "rodzina": "kepa_parasoli", "kat": 9, "r": 39, "k": 1.0},
            {"grupa": "Kulisy", "rodzina": "kepa_parasoli", "kat": 171, "r": 38, "k": 1.1},
            {"grupa": "Kulisy", "rodzina": "kepa_parasoli", "kat": 189, "r": 37, "k": 1.2},
            {"grupa": "Kulisy", "rodzina": "kwiat_swiecacy", "kat": 6, "r": 26, "k": 1.1},
            {"grupa": "Kulisy", "rodzina": "kwiat_swiecacy", "kat": 354, "r": 27, "k": 1.0},
            {"grupa": "Kulisy", "rodzina": "kwiat_swiecacy", "kat": 174, "r": 26, "k": 1.0},
            {"grupa": "Kulisy", "rodzina": "kwiat_swiecacy", "kat": 186, "r": 27, "k": 1.1},
            # tło: świątynia na osi, posągi przy schodach, wodospad z boku, stojąca kolumna
            {"grupa": "Swiatynia", "rodzina": "swiatynia", "kat": 270, "r": 96, "k": 1.2},
            {"grupa": "Swiatynia", "rodzina": "posag_dzungli", "kat": 259, "r": 74, "k": 0.85},
            {"grupa": "Swiatynia", "rodzina": "posag_dzungli", "kat": 281, "r": 74, "k": 0.85},
            {"grupa": "Wodospad", "rodzina": "wodospad", "kat": 318, "r": 90, "k": 1.0},
            {"grupa": "Swiatynia", "rodzina": "kolumna_stojaca", "kat": 226, "r": 66, "k": 1.1},
            {"grupa": "Swiatynia", "rodzina": "kolumna_stojaca", "kat": 236, "r": 72, "k": 1.0},
            # od strony widowni: ruina bramy dziedzińca na osi (za wolną przestrzenią kamer) — znak tła w ujęciu z drugiej
            # strony; po obejrzeniu podglądów zamiast dwóch samotnych kolumn, które ginęły w mgle
            {"grupa": "Swiatynia", "rodzina": "brama_ruin", "kat": 90, "r": 102, "k": 1.25},
        ],
        "korony_nad": {"y": (34.0, 44.0), "r_wew": 34.0, "r_zew": 106.0, "n": 20, "dl": (26, 40), "szer": (18, 28),
                       "kolory": [["dzungla_lisc", "dzungla_lisc_jasny"], ["lisc_ciemny", "dzungla_lisc"], ["igla", "dzungla_lisc"]]},
        "sylwety": [
            {"rodzina": "korona_daleka", "r": (132, 160), "krok_kata": 9.0, "k": (1.5, 2.0), "kolor": "dzungla_sylweta_1"},
            {"rodzina": "korona_daleka", "r": (165, 195), "krok_kata": 11.0, "k": (1.8, 2.4), "kolor": "dzungla_sylweta_2"},
            {"rodzina": "wzgorze", "r": (205, 224), "krok_kata": 14.0, "szer": (90, 130), "wys": (46, 66), "kolor": "arena_wzgorze_dzungla"},
            {"rodzina": "korona_daleka", "r": (198, 220), "krok_kata": 15.0, "k": (2.3, 2.9), "kolor": "dzungla_sylweta_3"},
            {"rodzina": "wal", "r": 232.0, "wys": 26.0, "kolor": "arena_mgla_dzungla", "n": 24},
        ],
        "nastroj": {"Density": 0.34, "Offset": 0.16, "Haze": 1.5, "Glare": 0.0, "Color": "8FC79A", "Decay": "4E8A5A"},
        "detale": [
            {"typ": "liscie", "n": 16, "r": [26, 60], "y": [6, 26], "kolory": ["FF8FB8", "FFD84A", "E5392B", "FFF6E0"]},
            {"typ": "ogniki", "n": 10, "r": [30, 80], "y": [1.0, 7.0], "kolor": "D8FF6A", "swiatla": 2},
            {"typ": "pylki", "punkty": "Wodospad", "kolor": "E8FBFF", "tempo": 6},
        ],
    },
    # ------------------------------------------------------------------------------------------------ PUSTYNIA
    # Dziedziniec słonecznego zegara przed Pastelową Piramidą (17.12.2026): plac z jasnego piaskowca z mozaiką tarczy
    # zegara słonecznego (jak posadzka Kręgu Klepsydry na mapie), obręcz z niskich bloków piaskowca; jasny trakt prowadzi
    # wzrok między posągami kotów-sfinksów i obeliskami do piramidy na osi tła; po bokach walczących obeliski z kryształami,
    # posągi kotów, palmy i kaktusy oazy; ściana z mes-tortów, wydm-bez i palm, od widowni Wielka Klepsydra i namioty
    # w paski; dalekie mesy, wydmy i piramidy w ciepłej mgle. Wszystko z rodzin mapy Pustyni (Candy Sky, paleta pu_).
    # Tło za walczącymi: najniższy stopień piramidy i posągi alei w lila w cieniu, mesy w różu i lila — inny ton niż
    # piaskowo-brązowe potwory. Walki: PustyniaWalka (próbne walki w Studio) i PustyniaPasGra (przyszły pakiet krainy).
    "pustynia": {
        "nazwa": "Dziedziniec Słonecznego Zegara",
        "model": "Pustynia",
        "biom": "pustynia",
        "zrodla": ["PustyniaPasGra", "PustyniaWalka"],
        "O": (-3000.0, 0.0, 4200.0),
        "ziarno": 5711,
        # potwory Pustyni (klucze swiat/pustynia_potwory; wymiary z rigów w kamery.ZAPASOWI, bo nie ma ich w test_walki2/dane)
        "przeciwnicy": ["skarabeusz_kulacz", "piaskowir", "skorpion_cierniogon", "kamienny_sfinks", "straznik_klepsydry"],
        "grunt": {"y": -0.5, "kolor": "pu_piasek_cien", "mat": "SmoothPlastic",
                  "laty": [{"r": 44.0, "kolor": "pu_piasek_ciemny", "mat": "SmoothPlastic"}],
                  "plamy": {"n": 12, "r": (54, 190), "rozmiar": (8, 22), "kolory": ["pu_piasek", "pu_rozowy_piasek", "pu_piasek_ciemny"]}},
        "plac": {"styl": "zegar", "kolory": ["pu_kafel_krem", "pu_herbatnik_jasny", "pu_ochra_ciemna"]},
        "obrecz": {"rodzina": "piaskowiec_obreczy", "r": 23.7, "n": 22, "k": (0.85, 1.05), "przerwy": [(262, 278)]},
        "warstwy": [
            # bliskie: niskie kaktusy, kryształy, głazy, dzbany i leżące kolumny w kępach (tło i widownia)
            {"grupa": "Bliskie", "rodzina": "kaktus_kulka", "luki": [(200, 250), (290, 340)], "r": (30, 50), "n": 4, "k": (0.8, 1.1),
             "min_odstep": 8.0},
            {"grupa": "Bliskie", "rodzina": "opuncja", "luki": [(205, 250), (290, 335)], "r": (34, 54), "n": 3, "k": (0.9, 1.1), "dosun": True,
             "min_odstep": 10.0},
            {"grupa": "Bliskie", "rodzina": "krysztal_pustyni", "luki": [(205, 248), (292, 335)], "r": (30, 48), "n": 3, "k": (0.8, 1.05),
             "min_odstep": 10.0},
            {"grupa": "Bliskie", "rodzina": "glaz_pustyni", "luki": [(190, 350)], "r": (32, 56), "n": 3, "k": (0.8, 1.1), "min_odstep": 10.0},
            {"grupa": "Bliskie", "rodzina": "kolumna_lezaca", "luki": [(210, 250), (290, 330)], "r": (40, 56), "n": 2, "k": (0.9, 1.1),
             "dosun": True, "min_odstep": 14.0},
            {"grupa": "Bliskie", "rodzina": "dzban", "luki": [(200, 250), (290, 340)], "r": (28, 44), "n": 3, "k": (0.9, 1.2)},
            {"grupa": "Bliskie", "rodzina": "krzaczek_pustyni", "luki": [(0, 360)], "r": (26, 62), "n": 5, "k": (0.9, 1.3)},
            {"grupa": "Bliskie", "rodzina": "kwiatki_pustyni", "luki": [(0, 360)], "r": (26, 66), "n": 6, "k": (0.9, 1.2)},
            {"grupa": "Bliskie", "rodzina": "kamyki_pustyni", "luki": [(0, 360)], "r": (25, 60), "n": 3, "k": (0.9, 1.3)},
            {"grupa": "Bliskie", "rodzina": "kaktus_kulka", "luki": [(30, 150)], "r": (40, 86), "n": 2, "k": (0.9, 1.2), "min_odstep": 12.0},
            {"grupa": "Bliskie", "rodzina": "opuncja", "luki": [(30, 150)], "r": (44, 88), "n": 2, "k": (1.0, 1.2), "dosun": True,
             "min_odstep": 14.0},
            # ściana Pustyni z rodzin mapy: wydmy-bezy przed skałami, mesy-torty i skały A–E (front ku placowi), palmy,
            # kaktusy kolumnowe; wolny łuk 250–290° — nic nie zasłania piramidy na osi tła
            {"grupa": "Sciana", "rodzina": "wydma_beza", "luki": [(292, 248)], "r": (62, 100), "n": 9, "k": (0.8, 1.25), "dosun": True,
             "min_odstep": 16.0},
            # skały za walczącymi (łuki tła 205–248° i 292–335°) w koralu i lila — bez ochry w tonie piaskowych potworów
            {"grupa": "Sciana", "rodzina": "skala_pustyni", "warianty": ["mesa", "butte", "hoodoo", "rozlupana", "nawis"],
             "luki": [(205, 248), (292, 335)], "r": (74, 108), "n": 5, "k": (0.9, 1.2), "dosun": True, "twarza": True, "min_odstep": 20.0,
             "kolory": ["pu_koral", "pu_lila", "pustynia_lila_cien"]},
            {"grupa": "Sciana", "rodzina": "skala_pustyni", "warianty": ["mesa", "butte", "hoodoo", "rozlupana", "nawis"],
             "luki": [(335, 205)], "r": (74, 108), "n": 6, "k": (0.9, 1.2), "dosun": True, "twarza": True, "min_odstep": 20.0},
            {"grupa": "Sciana", "rodzina": "palma_pustyni", "luki": [(290, 250)], "r": (62, 100), "n": 7, "k": (0.95, 1.25), "dosun": True,
             "min_odstep": 11.0},
            {"grupa": "Sciana", "rodzina": "kaktus_kolumnowy", "luki": [(290, 250)], "r": (58, 96), "n": 5, "k": (1.0, 1.3), "dosun": True,
             "min_odstep": 12.0},
            {"grupa": "Sciana", "rodzina": "skala_pustyni", "warianty": ["mesa", "butte", "rozlupana", "hoodoo"], "luki": [(0, 360)],
             "r": (114, 132), "n": 6, "k": (1.25, 1.6), "dosun": True, "twarza": True, "min_odstep": 26.0, "t": 0.3},
        ],
        "punkty": [
            # kulisy boczne (±X): obeliski z kryształami, posągi kotów-sfinksów, palmy i kaktusy oazy tuż za walczącymi
            {"grupa": "Krysztaly", "rodzina": "obelisk_pustyni", "kat": 4, "r": 30, "k": 1.0, "ry": 45},
            {"grupa": "Krysztaly", "rodzina": "obelisk_pustyni", "kat": 176, "r": 30, "k": 1.0, "ry": 45},
            {"grupa": "Kulisy", "rodzina": "posag_sfinksa", "kat": 352, "r": 38, "k": 0.95},
            {"grupa": "Kulisy", "rodzina": "posag_sfinksa", "kat": 188, "r": 38, "k": 0.95},
            {"grupa": "Kulisy", "rodzina": "palma_pustyni", "kat": 12, "r": 44, "k": 1.1, "ry": 200},
            {"grupa": "Kulisy", "rodzina": "palma_pustyni", "kat": 168, "r": 44, "k": 1.05, "ry": 330},
            {"grupa": "Kulisy", "rodzina": "kaktus_kolumnowy", "kat": 357, "r": 26.5, "k": 0.9, "ry": 20},
            {"grupa": "Kulisy", "rodzina": "kaktus_kolumnowy", "kat": 183, "r": 26.5, "k": 0.9, "ry": 160},
            {"grupa": "Kulisy", "rodzina": "opuncja", "kat": 9, "r": 27, "k": 1.0, "ry": 70},
            {"grupa": "Kulisy", "rodzina": "opuncja", "kat": 171, "r": 27, "k": 1.0, "ry": 110},
            {"grupa": "Krysztaly", "rodzina": "krysztal_pustyni", "kat": 356, "r": 33, "k": 1.1},
            {"grupa": "Krysztaly", "rodzina": "krysztal_pustyni", "kat": 184, "r": 33, "k": 1.1},
            # tło: trakt z placu do piramidy na osi, para obelisków i aleja posągów w lila w cieniu, kolumny
            {"grupa": "Piramida", "rodzina": "piramida_areny", "kat": 270, "r": 112, "k": 1.0},
            {"grupa": "Piramida", "rodzina": "trakt", "kat": 270, "r_od": 22.9, "r_do": 88.0, "szer": 6.0},
            {"grupa": "Krysztaly", "rodzina": "obelisk_pustyni", "kat": 262, "r": 62, "k": 1.0, "ry": 45},
            {"grupa": "Krysztaly", "rodzina": "obelisk_pustyni", "kat": 278, "r": 62, "k": 1.0, "ry": 45},
            {"grupa": "Piramida", "rodzina": "posag_sfinksa", "kat": 258, "r": 76, "k": 0.9, "kolor": "pu_lila"},
            {"grupa": "Piramida", "rodzina": "posag_sfinksa", "kat": 282, "r": 76, "k": 0.9, "kolor": "pu_lila"},
            {"grupa": "Piramida", "rodzina": "kolumna_pustyni", "kat": 250, "r": 66, "k": 1.1},
            {"grupa": "Piramida", "rodzina": "kolumna_pustyni", "kat": 290, "r": 66, "k": 1.0},
            # od strony widowni: Wielka Klepsydra na osi (znak tła w ujęciu z drugiej strony), namioty w paski, palmy
            {"grupa": "Klepsydra", "rodzina": "klepsydra_areny", "kat": 90, "r": 100, "k": 1.0},
            {"grupa": "Klepsydra", "rodzina": "namiot_pustyni", "kat": 72, "r": 96, "k": 1.0},
            {"grupa": "Klepsydra", "rodzina": "namiot_pustyni", "kat": 110, "r": 98, "k": 0.95, "kolory": ["pu_turkus", "pu_biel"]},
            {"grupa": "Klepsydra", "rodzina": "palma_pustyni", "kat": 82, "r": 88, "k": 1.1},
            {"grupa": "Klepsydra", "rodzina": "palma_pustyni", "kat": 99, "r": 86, "k": 1.0},
        ],
        "sylwety": [
            {"rodzina": "mesa_daleka", "r": (134, 160), "krok_kata": 16.0, "k": (0.9, 1.3), "kolor": "pustynia_sylweta_1"},
            {"rodzina": "wzgorze", "r": (168, 196), "krok_kata": 18.0, "szer": (70, 110), "wys": (18, 30), "kolor": "arena_wzgorze_pustynia"},
            {"rodzina": "piramida_daleka", "r": (186, 200), "krok_kata": 32.0, "k": (0.9, 1.2), "kolor": "pustynia_sylweta_2",
             "luki": [(200, 340)]},
            {"rodzina": "mesa_daleka", "r": (202, 222), "krok_kata": 20.0, "k": (1.3, 1.8), "kolor": "pustynia_sylweta_3"},
            # wał wyższy niż w innych arenach (34): bez drzew i koron najwyższa kamera (Strażnik, wys. 21) widzi nad nim niebo
            {"rodzina": "wal", "r": 232.0, "wys": 34.0, "kolor": "arena_mgla_pustynia", "n": 24},
        ],
        "nastroj": {"Density": 0.28, "Offset": 0.2, "Haze": 1.2, "Glare": 0.15, "Color": "F4DDBA", "Decay": "E3B07A"},
        "detale": [
            {"typ": "kurz", "r": [24, 40], "kolor": "F2D2A0"},
            {"typ": "pylki", "punkty": "Krysztaly", "kolor": "FFE07A", "tempo": 4},
            {"typ": "ogniki", "n": 6, "r": [30, 70], "y": [1.0, 6.0], "kolor": "7FE3D6", "swiatla": 1},
        ],
    },
    # Góry (21.12.2026, propozycja, zlecenie Pawła „arena gór, która będzie przy każdej walce w tej strefie”): hala pod
    # Krzywym Rogiem. Język mapy Gór (D-314): skała, nie budowla; bryły z swiat/gory_pas/bryly.py (tylko import).
    "gory": {
        "nazwa": "Hala pod Krzywym Rogiem",
        "model": "Gory",
        "biom": "gory",
        "zrodla": ["GoryPasGra", "GoryWalka"],
        "O": (-3000.0, 0.0, 5000.0),
        "ziarno": 6511,
        # potwory Gór (swiat/gory_potwory; wymiary z rigów w kamery.ZAPASOWI); orzeł = szkic zastępcy kopczyka (D-316)
        "przeciwnicy": ["baran_dzwonnik", "swistak_skalnik", "kopczyk_wichrow", "orzel_wichroskrzydly", "yeti_szronobrody",
                        "kamienny_pasterz"],
        "grunt": {"y": -0.5, "kolor": "go_laka_cien", "mat": "SmoothPlastic",
                  "laty": [{"r": 44.0, "kolor": "go_laka", "mat": "SmoothPlastic"}],
                  "plamy": {"n": 14, "r": (50, 190), "rozmiar": (8, 22), "kolory": ["go_laka_jasna", "go_murawa", "go_laka"]}},
        "plac": {"styl": "hala", "kolory": ["go_murawa_krag", "go_plyta_jasna", "go_skala_cien"]},
        "obrecz": {"rodzina": "kamien_obreczy", "r": 23.7, "n": 20, "k": (0.8, 1.0), "przerwy": [(262, 278)], "kolor": "go_skala_jasna"},
        "warstwy": [
            # bliskie: wrzos z szarotkami, kosodrzewina, głazy, kopczyki z chorągiewkami, kamienne owce i bele siana
            {"grupa": "Bliskie", "rodzina": "wrzos_gor", "luki": [(0, 360)], "r": (26, 64), "n": 9, "k": (0.9, 1.3)},
            {"grupa": "Bliskie", "rodzina": "kosowka_gor", "luki": [(195, 250), (290, 345)], "r": (30, 52), "n": 4, "k": (0.9, 1.2),
             "min_odstep": 8.0},
            {"grupa": "Bliskie", "rodzina": "glaz_gor", "luki": [(190, 350)], "r": (30, 56), "n": 4, "k": (0.8, 1.2), "min_odstep": 10.0},
            {"grupa": "Bliskie", "rodzina": "kopczyk_gor", "luki": [(205, 250), (290, 335)], "r": (32, 50), "n": 3, "k": (0.9, 1.1),
             "dosun": True, "min_odstep": 12.0},
            {"grupa": "Bliskie", "rodzina": "owca_gor", "luki": [(200, 250), (290, 340)], "r": (36, 56), "n": 3, "k": (0.8, 1.0),
             "dosun": True, "min_odstep": 9.0},
            {"grupa": "Bliskie", "rodzina": "bela_siana_gor", "luki": [(30, 150)], "r": (38, 80), "n": 3, "k": (0.9, 1.1)},
            {"grupa": "Bliskie", "rodzina": "kosowka_gor", "luki": [(30, 150)], "r": (40, 86), "n": 3, "k": (1.0, 1.3), "min_odstep": 12.0},
            {"grupa": "Bliskie", "rodzina": "glaz_gor", "luki": [(0, 360)], "r": (56, 90), "n": 4, "k": (1.0, 1.5), "min_odstep": 14.0},
            # ściana Gór: turnie z czapami śniegu (front ku placowi), świerki przed nimi, kosodrzewina u stóp; wolny łuk
            # 255–285° — nic nie zasłania dzwonnicy i Krzywego Rogu na osi tła
            {"grupa": "Sciana", "rodzina": "turnia_gor", "luki": [(195, 255), (285, 345)], "r": (82, 112), "n": 5, "k": (0.9, 1.2),
             "dosun": True, "twarza": True, "min_odstep": 20.0},
            {"grupa": "Sciana", "rodzina": "turnia_gor", "luki": [(345, 195)], "r": (86, 116), "n": 6, "k": (0.9, 1.25), "dosun": True,
             "twarza": True, "min_odstep": 20.0},
            {"grupa": "Sciana", "rodzina": "swierk_gor", "luki": [(285, 255)], "r": (60, 96), "n": 12, "k": (0.85, 1.25), "dosun": True,
             "min_odstep": 8.0},
            {"grupa": "Sciana", "rodzina": "glaz_gor", "luki": [(285, 255)], "r": (64, 100), "n": 6, "k": (1.6, 2.4), "dosun": True,
             "min_odstep": 12.0},
            {"grupa": "Sciana", "rodzina": "turnia_gor", "luki": [(0, 360)], "r": (124, 146), "n": 7, "k": (1.3, 1.7), "dosun": True,
             "twarza": True, "min_odstep": 26.0},
        ],
        "punkty": [
            # kulisy boczne (±X): menhiry z runami, świerki, słupy z dzwonkami, kopczyki tuż za walczącymi
            {"grupa": "Menhiry", "rodzina": "menhir_gor", "kat": 4, "r": 30, "k": 1.0},
            {"grupa": "Menhiry", "rodzina": "menhir_gor", "kat": 176, "r": 30, "k": 1.0},
            {"grupa": "Kulisy", "rodzina": "swierk_gor", "kat": 352, "r": 40, "k": 1.0},
            {"grupa": "Kulisy", "rodzina": "swierk_gor", "kat": 188, "r": 40, "k": 0.95},
            {"grupa": "Kulisy", "rodzina": "swierk_gor", "kat": 12, "r": 46, "k": 1.15},
            {"grupa": "Kulisy", "rodzina": "swierk_gor", "kat": 168, "r": 46, "k": 1.1},
            {"grupa": "Kulisy", "rodzina": "slup_dzwonka_gor", "kat": 357, "r": 26.5, "k": 0.9, "ry": 200},
            {"grupa": "Kulisy", "rodzina": "slup_dzwonka_gor", "kat": 183, "r": 26.5, "k": 0.9, "ry": 340},
            {"grupa": "Kulisy", "rodzina": "kopczyk_gor", "kat": 9, "r": 27, "k": 1.0},
            {"grupa": "Kulisy", "rodzina": "kopczyk_gor", "kat": 171, "r": 27, "k": 1.0},
            {"grupa": "Menhiry", "rodzina": "menhir_gor", "kat": 356, "r": 34, "k": 0.8},
            {"grupa": "Menhiry", "rodzina": "menhir_gor", "kat": 184, "r": 34, "k": 0.8},
            # tło: szlak z placu do dzwonnicy na osi, kopczyki przy szlaku, Krzywy Róg za dzwonnicą
            {"grupa": "Dzwonnica", "rodzina": "trakt", "kat": 270, "r_od": 22.9, "r_do": 64.0, "szer": 5.0,
             "kolor": "go_szlak", "obrzeze": "go_szlak_obrzeze", "kafel": "go_szlak_plyta"},
            {"grupa": "Dzwonnica", "rodzina": "dzwonnica_hali", "kat": 270, "r": 72, "k": 1.0},
            {"grupa": "Dzwonnica", "rodzina": "kopczyk_gor", "kat": 262, "r": 50, "k": 1.0},
            {"grupa": "Dzwonnica", "rodzina": "kopczyk_gor", "kat": 278, "r": 54, "k": 0.9},
            {"grupa": "Menhiry", "rodzina": "menhir_gor", "kat": 258, "r": 62, "k": 1.1},
            {"grupa": "Menhiry", "rodzina": "menhir_gor", "kat": 282, "r": 62, "k": 1.1},
            {"grupa": "Rog", "rodzina": "krzywy_rog", "kat": 270, "r": 150, "k": 1.0},
            # od strony widowni: szałas z czerwonym dachem na osi (znak tła w ujęciu z drugiej strony), owce, słup z dzwonkiem
            {"grupa": "Szalas", "rodzina": "szalas_gor", "kat": 90, "r": 96, "k": 1.4},
            {"grupa": "Szalas", "rodzina": "owca_gor", "kat": 78, "r": 84, "k": 1.0},
            {"grupa": "Szalas", "rodzina": "owca_gor", "kat": 104, "r": 86, "k": 0.9},
            {"grupa": "Szalas", "rodzina": "slup_dzwonka_gor", "kat": 98, "r": 74, "k": 1.1},
        ],
        "sylwety": [
            {"rodzina": "turnia_daleka", "r": (168, 192), "krok_kata": 20.0, "k": (1.0, 1.4), "kolor": "gory_sylweta_1"},
            {"rodzina": "wzgorze", "r": (172, 196), "krok_kata": 24.0, "szer": (70, 110), "wys": (16, 26), "kolor": "arena_wzgorze_gory"},
            {"rodzina": "turnia_daleka", "r": (206, 226), "krok_kata": 26.0, "k": (1.5, 2.1), "kolor": "gory_sylweta_2"},
            {"rodzina": "wal", "r": 240.0, "wys": 40.0, "kolor": "arena_mgla_gory", "n": 24},
        ],
        "nastroj": {"Density": 0.26, "Offset": 0.18, "Haze": 1.0, "Glare": 0.1, "Color": "DDEBFA", "Decay": "B7C4EC"},
        "detale": [
            {"typ": "pylki", "punkty": "Menhiry", "kolor": "FFFFFF", "tempo": 3},
            {"typ": "ogniki", "n": 4, "r": [30, 60], "y": [1.0, 5.0], "kolor": "9FE6FF", "swiatla": 1},
            {"typ": "ptaki", "n": 3, "r": [70, 120], "y": [44, 60]},
            {"typ": "choragiewki", "grupa": "Kulisy"},
        ],
    },
}

# źródło walki (nazwa kontenera) → arena; kontener może też mieć atrybut BiomAreny (np. "dzungla") — ma pierwszeństwo
import plan_candy  # noqa: E402 — Las i Dżungla w stylu Candy Sky (D-352)

plan_candy.nadpisz(ARENY)

ZRODLA = {zrodlo: klucz for klucz, a in ARENY.items() for zrodlo in a["zrodla"]}