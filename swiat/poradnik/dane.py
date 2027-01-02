#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dane pakietu „Poradnik v3” (film i prowadzenie za rękę, Karol 2.01.2027) → zrodla/DanePoradnika.luau (wygenerowany,
nie edytować).

    python -B swiat/poradnik/dane.py              # zapisuje zrodla/DanePoradnika.luau
    python -B swiat/poradnik/dane.py --sprawdz    # kod 1, gdy plik jest nieaktualny (nic nie zapisuje)
    python -B swiat/poradnik/dane.py --wyjscie DIR   # zapis do innego folderu (testy determinizmu)

Tu leży wszystko: kroki i przejścia, teksty dla gracza (po angielsku, krótkie — telefon), nazwy instancji innych
pakietów (tylko do odczytu), bony na darmowe akcje, wygląd. Położenia celów NIE są wpisane ręcznie: serwer bierze je
z instancji w Workspace, a miejsca, gdzie staje gracz i kierunek frontu budynku (dla króla obok celu), czyta ten skrypt
ze znaczników miasteczka (swiat/miasteczko_bazar/znaczniki.json). Numeru konta Karola tu nie ma — ustawia go zbuduj.py
w Studio w atrybucie kontenera (tylko „od nowa” w Studio; od 15.12.2026, D-280, poradnik dostaje każdy nowy gracz).
Do danych dopisywane są przypadki wzorcowe logiki (logika_poradnika.przypadki).
"""
import argparse
import hashlib
import json
import os
import re
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if not sys.path or sys.path[0] != TU:  # własny folder pierwszy (w repo jest kilka dane.py i zbuduj.py)
    sys.path.insert(0, TU)
import logika_poradnika as LP  # noqa: E402

ZRODLA = os.path.join(TU, "zrodla")
PLIK_LUAU = "DanePoradnika.luau"
ZNACZNIKI = os.path.join(REPO, "swiat", "miasteczko_bazar", "znaczniki.json")
MANIFEST = os.path.join(REPO, "assets", "manifest.json")  # numery obrazów (kursor pokazu) z rejestru assetów

USTAWIENIA = {
    "wersja": 4,                               # 2.01.2027: v3 (pięć kroków, druga walka); profil bez zmian od 15.12.2026
    "kontener": "Poradnik",
    "prefiks": "[Poradnik] ",
    # Sygnaly/DanePakietu → profil.pakiety.poradnik = {v, krok, koniec, pominiety, dary, sek, samo}; „pominiety” zostaje
    # tylko dla graczy, którzy w wersji 1365 nacisnęli SKIP TUTORIAL (D-282: poradnik obowiązkowy, przycisku już nie ma)
    "pakiet": "poradnik",
    # Poradnik v3 (Karol 2.01.2027, po uwagach graczy: „zamiast tutorialu cutscenka po wyborze postaci z krótkim lore i co
    # masz robić; tutorial jako filmik prowadzący gracza za rękę. Tutorial i to tepanie było niejasne dla ludzi. Tutorial
    # powinien zawierać więcej naszych mechanik z gry, ale też żeby nie był za długi bardzo”). Film po wyborze postaci
    # opowiada historię (src/client/FilmWstepu*), a poradnik ma pięć kroków za królem: walka ze slime'em → kucie broni →
    # druga walka tą bronią (gracz ma poczuć różnicę) → jajko i założenie peta → pierwsza umiejętność. Ulepszanie, zaklęcia,
    # biżuteria, questy i mistrz gier wypadły z łańcucha: pokazuje je krótki przelot przez miasteczko na końcu („przelot”),
    # a każdą objaśnia jedno zdanie przy pierwszej wizycie („wizyty”). Wcześniejszy łańcuch (v2, 13 kroków): historia gita
    "kroki": ["krol", "slime", "kowal", "slime2", "jajko", "zagroda", "drzewko", "koniec", "gotowe"],
    # numer kroku na pasku (STEP n/5): dojście do króla i slime to jeden krok, tak samo jajko i założenie peta
    "numery": {"krol": 1, "slime": 1, "kowal": 2, "slime2": 3, "jajko": 4, "zagroda": 4, "drzewko": 5},
    "widoczne": 5,
    # zapisy graczy w połowie poradnika v2: krok, którego już nie ma → najbliższy krok v3
    "dawne": {"ulepszenie": "slime2", "mag": "jajko", "bizuteria": "jajko", "karczmarz": "koniec", "mistrz": "koniec"},
    "przejscia": {
        "krol": {"brama_otwarta": "slime"},
        "slime": {"wygrana": "kowal"},
        "kowal": {"wykucie": "slime2"},
        "slime2": {"wygrana": "jajko"},
        "jajko": {"wyklucie": "zagroda"},
        "zagroda": {"plansza": "drzewko"},
        "drzewko": {"drzewko": "koniec"},
        "koniec": {"pozegnanie": "gotowe"},
    },
    # JEDNA mechanika kroku (serwer i klient czytają to samo): cel w świecie (klucz z „cele” albo brak), jedyny
    # dozwolony wydatek kroku (D-292, Karol 16.12.2026: „W poradniku jednak nic nie powinno być za darmo” — pełna cena,
    # Rybki ze startu, blokada w swiat/stan_gracza), dar, przygotowanie (nazwany haczyk), warunek końca, rada po kroku
    "etapy": {
        "krol": {"cel": None, "koniec": {"rodzaj": "atrybut_gracza", "atrybut": "BramaOtwarta", "zdarzenie": "brama_otwarta"}},
        "slime": {"cel": None, "koniec": {"rodzaj": "walka", "zdarzenie": "wygrana"}, "po": "skladniki"},
        # „potem” = nazwany haczyk po końcu kroku: pierwsze wykucie daje broń klasy (Karol: „pierwszą broń tylko”) —
        # od 15.12.2026 (D-280) robi to sama kuźnia dla każdego gracza bez broni w ręku (slot broni, broń założona);
        # poradnik pokazuje tylko wyskok „WEAPON EQUIPPED!”
        "kowal": {"cel": "kowal", "wydatek": {"zrodlo": "Kuznia", "cel": "wykucie"}, "przygotuj": "skladniki",
                  "koniec": {"rodzaj": "atrybut_kontenera", "kontener": "Kuznia", "atrybut": "OstatnieWykucie",
                             "zdarzenie": "wykucie"}, "potem": "pierwsza_bron"},
        # druga walka nową bronią (v3): kot bije o 59–70% mocniej niż łapą; z 12 przebiegów serwer gra najkrótszy
        # wygrany, średnio ok. 10 s zamiast ok. 18 s (swiat/las_potwory, Stale.WALKI_PORADNIKA)
        # (symulacja z 2.01.2027: każda klasa wygrywa co najmniej 98%). Przegrana nic nie zmienia — krok trwa dalej
        "slime2": {"cel": None, "koniec": {"rodzaj": "walka", "zdarzenie": "wygrana"}},
        "jajko": {"cel": "jajko", "wydatek": {"zrodlo": "PetyProba", "cel": "jajko_lesne"},
                  "koniec": {"rodzaj": "atrybut_gracza_rosnie", "atrybut": "PetyLiczba", "zdarzenie": "wyklucie"}},
        # Karol 17.12.2026 („Tutorial przy zwierzakach dalej zbugowany. Po prostu pokaż, jak się zakłada, i tyle. Zrób
        # w oknie UI petów ruch muszką”): bez planszy 3 kart — strzałka na PETS, a w oknie petów kursor przeciąga peta
        # na EQUIPPED (D.pokaz). Bez znaku w świecie i bez biegu (swiat = False): król zostaje przy jajku.
        # Zdarzenie końca zostaje „plansza” (nazwa zdarzenia klienta w logice i serwerze, nie wygląd)
        "zagroda": {"cel": "jajko", "swiat": False, "pokaz": True, "koniec": {"rodzaj": "klient", "zdarzenie": "plansza"},
                    # Paweł 22.12.2026 (uwaga Karola): peta zakłada gracz; kto go nie założy, dostaje go po kroku
                    "potem": "zaloz_peta"},
        # drzewko Pawła płaci Diamentami wprost z atrybutu Gems — jednorazowy dar króla na węzły poradnika (dar, nie
        # „za darmo”: król mówi „Here are Diamonds”). D-297 (Karol 17.12, odpowiedź „b” na pytanie 245): gracz kupuje
        # SKILL SLOT I, a potem pierwszą umiejętność swojej klasy („klasa” = SkillTreeData.FIRST_CLASS_SKILL[Class]);
        # krok kończy się, gdy ma oba węzły (do 17.12: dowolna zmiana SkillTree po zakupie STRENGTH I)
        "drzewko": {"cel": "jajko", "swiat": False, "dar": "gemy_wezla",
                    "koniec": {"rodzaj": "atrybut_gracza_wezly", "atrybut": "SkillTree", "wezly": ["Player_Slot1", "klasa"],
                               "zdarzenie": "drzewko"},
                    "rada": "drzewko"},
        # pożegnanie: najpierw przelot przez miasteczko (D.przelot, tylko klient), potem król żegna gracza i baner
        "koniec": {"cel": "jajko", "swiat": False, "koniec": {"rodzaj": "klient", "zdarzenie": "pozegnanie"}},
    },
    # przeniesienie (Karol 14.12: teleport do celów; 2.01.2027: „to tepanie było niejasne dla ludzi”) zostaje tylko na samym
    # początku — „kroki”: gracz po wyborze klasy stoi daleko od króla bramy, więc klient ściemnia ekran, a serwer stawia
    # kota krol_przed studów przed królem (16 st przy zasięgu scenki 11: gracz widzi króla i sam do niego podchodzi,
    # zasada z D-292). Położenie króla przysyła klient; serwer przyjmuje je tylko blisko bramy (krol_od_bramy). Do
    # następnych celów kot biegnie za królem (blok „bieg”). auto_s: gracz stoi bez ruchu tyle sekund → kot sam podchodzi
    "skok": {"kroki": ["krol"], "min_odl": 9.0, "krol_min": 25.0, "krol_obrot": False, "krol_od_bramy": 45.0,
             "krol_przed": 16.0, "ciemno_s": 0.22, "jasno_s": 0.4, "czekaj_s": 5.0, "strumien_s": 3.0, "zapas_y": 0.1,
             "pierscienie": [2.5, 5.0, 7.5], "auto_s": 2.5, "auto_odl": 7.5},
    # bieg za królem (v3, tylko u klienta — moduł Prowadzenie): po kroku król biegnie do następnego celu, a kot biegnie za nim
    # z kamerą za plecami; sterowanie wraca u celu. Trasa: odcinki osi Bramy Leśnej („osie”, w studach od markera: między
    # filarami i przez bramę z pni, potem przez furtkę płotu na polanie), poza nimi prosto do celu. Król rusza pierwszy:
    # kot czeka, aż król będzie o rusza_st bliżej celu (najwyżej rusza_s); króla stojącego za kotem trasa prowadzi bokiem
    # (krol_mija). Cel, który chodzi (slime), zmienia trasę co przelicz_s, gdy odszedł o przelicz_st. Gdy kot utknie na
    # utknal_s albo
    # bieg trwa dłużej niż maks_s, gracz od razu dostaje sterowanie, a król idzie dalej i czeka u celu z „!”.
    # wroc_*: gracz stoi dalej niż wroc_odl od celu i nie rusza się wroc_s sekund → król wraca i prowadzi jeszcze raz
    "bieg": {"predkosc": 25.0, "min_odl": 10.0, "osie": [[-9.0, 55.0], [82.0, 90.0]], "punkt_przed": 7.0, "odswiez_s": 0.12,
             "krol_przed": 7.5, "krol_bok": 2.6, "krol_maks": 36.0, "krok_st": 9.6, "slime_odl": 6.5, "cel_odl": 3.0,
             "rusza_st": 3.0, "rusza_s": 1.1, "krol_mija": 3.6, "przelicz_s": 0.4, "przelicz_st": 3.0,
             "slime_krol": [5.0, 6.0],  # król przy slime'ie: o tyle bliżej kota i o tyle w bok (studa)
             # skos: u celu kamera staje o tyle stopni z boku kota, po stronie przeciwnej do króla — slime i jajko
             # nie chowają się za kotem. przod: kadr patrzy na punkt trasy tyle studów przed kotem; obrot: najwyżej tyle
             # radianów na sekundę (zwrot o 180 stopni to ok. 0,7 s, bez szarpnięcia)
             "kamera": {"tyl": 13.5, "gora": 6.4, "bok": 1.5, "przed": 9.0, "pole": 76.0, "wejscie_s": 0.6, "wyjscie_s": 0.6,
                        "przod": 16.0, "obrot": 4.6,
                        "skos": {"slime": 34.0, "slime2": 34.0, "jajko": 24.0}},
             "utknal_s": 0.9, "maks_s": 14.0, "wroc_odl": 45.0, "wroc_s": 5.0},
    # ekrany, które ich skrypt sam włącza z powrotem (AUTO w krainie) — w biegu i przelocie też schowane
    "pilnowane_ekrany": ["AutoWalka"],
    # przelot przez miasteczko na początku kroku „koniec” (v3, tylko u klienta — moduł Prowadzenie): kamera jedzie ulicą i przy
    # każdym budynku jedno zdanie. Miejsca bierze dane.py ze znaczników miasteczka („znacznik”), tu są tylko teksty
    "przelot": {"krok": "koniec", "kadr_s": 2.1, "odl": 19.0, "gora": 7.0, "patrz_gora": 5.5, "patrz_w_glab": 4.0, "pole": 62.0,
                "ciemno_s": 0.3, "jasno_s": 0.35,
                "kadry": [
                    {"znacznik": "kuznia", "nazwa": "BLACKSMITH", "napis": "Come back to forge and upgrade items!"},
                    {"znacznik": "sklep_magiczny", "nazwa": "WIZARD", "napis": "Enchants weapons and opens jewelry!"},
                    {"znacznik": "portal_krain", "nazwa": "PORTAL", "napis": "Beat a boss to open the next land!"},
                    # mistrz gier siedzi w karczmie za filarem — z ulicy widać było samo okno, więc ten kadr ma własne miejsce
                    # kamery i punkt, na który patrzy (przesunięcia od stoiska); pozostałe liczą się z odl, gora i patrz_*
                    {"znacznik": "mistrz_gier", "nazwa": "GAME MASTER", "napis": "Roll the dice and win prizes!",
                     "oko_od": [-7.1, 6.7, 8.9], "patrz_od": [-1.5, 2.7, -7.6]},
                    {"znacznik": "karczma", "nazwa": "INNKEEPER", "napis": "Take quests and claim rewards!"},
                ]},
    # atrybuty: kontenera (konto, od nowa, zezwolenie próby) i gracza (trwa, krok — dla wskazówek celu i prób)
    # „konto” (od 15.12.2026, D-280): tylko dla „od nowa” w Studio — konto Karola, przy którym każde Play zaczyna poradnik
    # od zera; poradnik dostaje każdy nowy gracz. „stare_konto”: atrybut prototypu (bramka konta), budowa go zdejmuje
    "atrybuty": {"konto": "OdNowaDlaGracza", "stare_konto": "TylkoDlaGracza", "od_nowa": "PoradnikOdNowa",
                 "w_probie": "PoradnikWProbie",
                 "trwa": "PoradnikTrwa", "krok": "PoradnikKrok", "brama_od_nowa": "BramaOdNowa",
                 "zgodnosc": "ZgodnoscLogiki", "gotowy": "SerwerPoradnikaGotowy", "klient": "KlientPoradnikaGotowy"},
    "stan_gracza": {"kontener": "StanGracza", "dane": "DanePakietu", "sterowanie": "SterowanieSerwera",
                    "wczytany": "StanGraczaWczytany", "proba_do": "ZapisProbaDo", "czekaj_s": 6.0, "maks_s": 90.0,
                    "zrodlo_daru": "Poradnik", "zloto": "Gold"},
    "brama": {"kontener": "BramaKlodka", "klucz": "BramaKlucz", "otwarta": "BramaOtwarta", "gotowa": "BramaGotowa",
              "krol": "BramaKrol", "kino": "BramaKino", "punkt": "MiasteczkoBazarGra/Punkty/E brama_lesna",
              # po krótkiej scence bramy król zostaje: atrybut kontenera z jego miejscem (CFrame), dalej prowadzi go poradnik
              "oddany": "KrolOddany"},
    "walka": {"kontener": "LasPasGra", "sygnal": "WynikWalki", "stan": "Stan", "gatunek": "lesny_slime",
              "wygrana": "wygrana", "ekran": "TestWalki2Cutscenka", "pozycja": "Pozycja", "poziom": "Poziom",
              "atr_gatunku": "Gatunek", "straznik": "Straznik", "widoki": "Widoki",
              # potwór, którego gracz właśnie pokonał, jest dla niego schowany (swiat/las_potwory, Stale.ATRYBUT_POKONANY +
              # numer gracza = czas powrotu) — druga walka nie może prowadzić do niewidocznego
              "pokonany": "Pokonany_", "pokonany_zapas_s": 8.0, "przeskok_st": 25.0},
    # kuźnia (plik Pawła, D-280 15.12.2026): Sygnaly/Poradnik — "stan" i "dar" (składnik pierwszej krainy do ile_skladnika
    # i token, raz; tylko gracz z PoradnikTrwa) zamiast haczyków testowych daj_skladniki / daj_tokeny / wykuj_ziarno / zaloz
    "kuznia": {"kontener": "Kuznia", "sygnal": "Poradnik", "skladnik": "kula_slime", "ile_skladnika": 6,
               "kraina": "las", "ikona": "KuzniaSklKulaSlime", "dolozenie_po_s": 1.5},
    # kto NIE dostaje poradnika (D-280): gracz bez wpisu poradnika w profilu, który ma już postęp — poziom > poziom_maks
    # albo wygranych > wygrane_maks (Karol 15.12: „gracze z postępem nie dostają poradnika”)
    "weteran": {"poziom_maks": 1, "wygrane_maks": 0, "atrybut_poziomu": "Level"},
    # haczyki tylko do prób (w wydaniu usunięte: tools/publikacja_bc.json → haczyki_testowe); tylko dla zbuduj.py —
    # do DanePoradnika.luau nie trafiają (nazwy stoją w źródłach w blokach -- @proby, które wydanie wycina)
    "proby": {"serwer": "SterowanieProby", "klient": "SterowanieProbyKlienta"},
    # Karol 16.12 (D-292): korzenie drzewka otwarte od startu. D-297 (Karol 17.12): dar Diamentów = SKILL SLOT I (15) +
    # pierwsza umiejętność klasy (20) = TUTORIAL_COST 35; TUTORIAL_NODE i FIRST_CLASS_SKILL („klasowe”) w SkillTreeData;
    # serwer drzewka (src/server/SkillTree.server.luau) w trakcie poradnika sprzedaje tylko te dwa węzły
    "drzewko": {"dane": "SkillTreeData", "koszt": "TUTORIAL_COST", "wezel_startowy": "Player_Slot1",
                "klasowe": "FIRST_CLASS_SKILL", "sterowanie": "SkillTreeSerwer", "start": "start_umiejetnosci"},
    # Rybki na start poradnika (D-292, Karol 16.12.2026: „Po prostu dawaj na start graczowi odpowiednią liczbę rybek.
    # Tylko żeby się zabezpieczyć przed tym, że gracz wyda to przed poradnikiem, to nie pozwalajmy graczowi handlować
    # ani nic przed przejściem poradnika”): suma cen akcji kroków w pierwszej krainie (ceny z ustawień pakietów —
    # test_poradnika sprawdza zgodność): wykucie 100, jajko leśne 300 (v3, 2.01.2027; w v2 było 715 z ulepszeniem,
    # zaklęciem i sakwą). Dar raz na profil (dary.rybki), po rozmowie z królem (koniec kroku „krol”); do końca poradnika
    # blokada stanu gracza (wydatki tylko na krok, bez sprzedaży, bez kary)
    "rybki": {"na_start": {"kowal": 100, "jajko": 300}, "po_kroku": "krol"},
    # D-330 (Karol 23.12.2026: „Po skończeniu tutorialu gracz powinen startować z 0 rybek i 0 diamentów i z zerowymi questami
    # do odchaczenia”): koniec poradnika zeruje Rybki i Diamenty (stan gracza, polecenie „polecenie”). Zostają Diamenty
    # za Robuxy: pole `kupione` pakietu sklepu (src/server/SklepRobux). „flaga” w darach profilu mają tylko poradniki
    # zaczęte od tej wersji — kto był w połowie wcześniejszego, niczego nie traci
    "po_poradniku": {"polecenie": "po_poradniku", "flaga": "od_zera", "sklep": "sklep_robux", "kupione": "r",
                     "dawne": ["g", "s", "v"]},
    # D-282 (Karol 15.12.2026: „Poradnik jest obowiązowy, nie da się go pominąć. Gracz swoje pierwsze przedmioty, misje
    # i pety właśnie na nim zdobywa.”) — ciche zabezpieczenie (uwaga agenta w D-282): krok, który przez limit_s sekund
    # czasu w grze się nie kończy (limity: osobno dla kroków dłuższych), kończy serwer — gracz dostaje to, co dałby krok
    # (nazwana akcja z „akcje”), a poradnik idzie dalej. Bez przycisku i bez napisu dla gracza. Czas kroku liczy serwer
    # (do profilu co zapis_s — ponowne wejście nie zeruje licznika); który krok skończył się sam: profil „samo” i atrybut
    # gracza „atrybut” (pomiar lejka). Akcje: kowal → broń klasy w ręku (kuźnia, Sygnaly/Poradnik "bron"; „czekaj”, gdy
    # kuźnia akurat kuje — najwyżej czekaj_s dłużej), jajko → pet z jajka kroku (PetyProba "kup", od D-292 za Rybki ze
    # startu). Pozostałe kroki tylko przechodzą dalej: składniki po slime'ie i Diamenty drzewka daje samo wejście w krok
    "samo": {"limit_s": 330, "limity": {"slime": 450, "slime2": 450}, "zapis_s": 30, "czekaj_s": 60, "atrybut": "PoradnikSamo",
             "akcje": {"kowal": "bron", "jajko": "jajko"}, "kuznia": "bron"},
    "pety": {"kontener": "PetyProba", "sygnal": "SterowanieSerwera", "kup": "kup", "wybierz": "wybierz"},
    # cele: instancja w Workspace (serwer czyta jej położenie) + znacznik miasteczka (gdzie staje gracz, front)
    # i miejsce króla obok celu: bok (w prawo od frontu, ujemne = w lewo) i przod (w stronę ulicy), w studach.
    # Przy slime'ie miejsce króla liczy klient („bieg”.slime_krol)
    "cele": {
        "kowal": {"sciezka": "KowalProba/Kuznia/E", "znacznik": "kuznia", "krol_bok": 6.0, "krol_przod": 4.5},
        "jajko": {"sciezka": "JajkoKorowePodglad/Jajko korowe", "od": "MiasteczkoBazarGra/Punkty/E brama_lesna",
                  # wszystko liczone od strony, z której gracz przychodzi („od” tylko, gdy jej nie znamy): kot staje ok. 5,5
                  # studa przed gniazdem i nie biegnie przez nie, król z boku jajka, po swojej stronie trasy (próba na
                  # telefonie 2.01: kot od slime'ów przebiegał przez gniazdo, a jajko albo korona zasłaniały kota).
                  # strona_odl: dalej niż tyle studów od celu stronę liczymy od nowa, bliżej zostaje zapamiętana
                  "krol_odl": 0.0, "krol_bok": 7.0, "skok_odl": 2.5, "strona_odl": 12.0},
    },
    "krol": {"skala": 1.12, "mowi_z": 30.0, "wita_z": 16.0, "widac_z": 400.0},
    # król przy gnieździe gemu (D-292, Karol 16.12.2026: „Po zabiciu pierwszego bossa powinien się znów król pojawić
    # i wskazać miejsce graczowi gdzie wsadzić kryształ do teleportu”): każdy gracz z gemem (atrybut z danych portalu
    # swiat/teleport_chmury, Dane.portal.atrybut_gemu) i zamkniętym portalem widzi króla obok gniazda — bok/przod w studach
    # względem frontu gniazda (kier_gniazda), z wykrzyknikiem i dymkiem; po włożeniu gemu chwali gracza i znika w iskrach.
    # Tylko u tego klienta (osobny skrypt KrolPortalu — działa też po końcu poradnika)
    # dymek odmowy u gracza (D-292): atrybut gracza ze stanu gracza (swiat/stan_gracza dane.py → poradnik.atrybut_odmowy),
    # teksty w teksty.odmowa[rodzaj]; kolor tła i ile sekund widać; dol = odstęp dymka od dołu ekranu w px
    # (16.12 noc: u góry zasłaniał tytuł otwartego okna, np. FORGE — teraz na dole, nad dolną ramką okna)
    "odmowa": {"atrybut": "PoradnikOdmowa", "kolor": "E2453C", "s": 2.6, "dol": 22},
    # krok zagrody (Karol 17.12.2026: „pokaż, jak się zakłada, i tyle… ruch muszką”): w otwartym oknie petów kursor
    # chwyta pierwszego peta z plecaka (z) i przeciąga go na wolne miejsce EQUIPPED (do % numer miejsca; miejsce 1, gdy
    # za graczem nie idzie żaden pet, inaczej 2), z podpisem nad pasem. Krok kończy się po_zalozeniu_s po założeniu peta
    # (atrybuty pet / pet2 z pakietu petów), najwyżej maks_s; gdy pet już idzie za graczem — po `razy` pętlach (22.12.2026).
    # Kursor: rysunek Candy Sky (assets/processed/Poradnik/KursorPoradnika.png), grot w punkcie `grot` obrazu
    "pokaz": {"okno": "OknoPetow", "z": "Panel/Backpack/List/Pet01", "do": "Panel/EquippedStrip/Slot%d",
              "pet": "PetAktywny", "pet2": "PetAktywny2", "napis": "DRAG A PET HERE",
              "kursor": "KursorPoradnika", "grot": [0.19, 0.105], "kursor_px": 76,
              "petla_s": 2.6, "razy": 2, "po_zalozeniu_s": 1.2, "maks_s": 45.0},
    "krol_portalu": {"kontener": "TeleportChmury", "dane": "Dane", "bok": 6.5, "przod": 2.0, "widac_z": 260.0,
                     "mowi_z": 45.0, "wita_z": 14.0, "pozegnanie_s": 3.6,
                     "teksty": {"czeka": "Put the Forest Gem here!", "gotowe": "The portal is open. Well done, hero!"}},
    "teksty": {
        "cel": {
            "krol": "Talk to the King", "krol_klucz": "Unlock the Forest Gate", "slime": "Defeat a Forest Slime",
            "kowal": "Forge your first weapon", "slime2": "Try your new weapon!", "jajko": "Hatch your first egg",
            "zagroda": "Equip your pet", "drzewko": "Unlock your first skill", "koniec": "Say goodbye to the King",
        },
        # znak nad celem w świecie (Karol 17.12.2026: „Wywal tą strzałkę. Wystarczy żółty wykrzyknik”): żółty „!” jak nad
        # królem bramy, bez strzałki i bez podpisu; „bez” — kroki bez znaku (król bramy ma własny „!”), „obrys” — kroki,
        # w których cel dostaje migającą żółtą obwódkę zamiast znaku („W poradniku zabicia 1st slima dodaj temu slimowi
        # po prostu żółtą migającą obwódkę zamiast takiej strzałki”)
        "znak": "!", "znak_bez": ["krol"], "znak_obrys": ["slime", "slime2"],
        "krok": "STEP %d/%d",
        "krol_mowi": {
            "slime": "There's a slime. Press FIGHT!",
            "kowal": "Forge your first weapon here!",
            "slime2": "Hit it again. Feel the difference!",
            "jajko": "Hatch this egg. A friend for the road!",
            "zagroda": "Let me show you how to equip a pet!",
            "drzewko": "Here are Diamonds. Unlock a skill slot, then a skill!",
            "koniec": "You're ready, hero. Please, save my cat!",
        },
        # dymek króla w biegu (blok „bieg”)
        "krol_prowadzi": {
            "slime": "Follow me, into the Forest!",
            "kowal": "To the Blacksmith. Follow me!",
            "slime2": "Back to the Forest. Try it out!",
            "jajko": "Now come and see this egg!",
        },
        "nagroda_tytul": "+%d SLIME GOO",
        "nagroda_opis": "Take it to the Blacksmith!",
        "rybki_tytul": "+%d FISH",
        "rybki_opis": "A gift from the King for your first items!",
        # dymek przy odrzuconym wydatku albo sprzedaży w poradniku (stan gracza, atrybut PoradnikOdmowa)
        "odmowa": {"wydatek": "Finish the tutorial first!", "sprzedaz": "You can sell after the tutorial!"},
        "rady": {
            "drzewko": {"tytul": "SKILL UNLOCKED!", "tekst": "It is in your skill slot. Level up for more Diamonds!"},
            "pierwsza_bron": {"tytul": "WEAPON EQUIPPED!", "tekst": "Your first weapon. Now you hit harder!"},
        },
        # bez SKIP TUTORIAL (D-282, Karol 15.12: poradnik obowiązkowy — przycisk i okno potwierdzenia usunięte)
        "zamknij": "CLOSE", "koniec": "TUTORIAL COMPLETE!",
        # D-330 (Karol 23.12.2026): po poradniku 0 Rybek i 0 Diamentów — baner mówi, co dalej
        "koniec_opis": "Now earn your own fish!",
    },
    # okna Pawła — TYLKO odczyt (nazwy instancji i napisy z jego plików src/client, src/gui). Wskazówki w oknach:
    # dla każdego kroku lista reguł, pierwsza pasująca wygrywa. Reguła: okno (ScreenGui; "" = żadne okno otwarte),
    # strona / nie_strona (część okna na ekranie albo nie), warunek (nazwany: licznik_kuzni, rodzaj_nie_bron,
    # tekst_widoczny), szukaj: nazwa | tekst (+ nie_w: przodek do pominięcia) | sciezka | pierwszy_w | koncowka (+ dziecko)
    # | hud (przycisk HUD), dymek: "lewo" — strzałka z lewej strony
    # przycisku (poziomo), podpis obok niej albo pod nią (Karol 16.12.2026, noc: nad FORGE zasłaniała pigułki szans
    # kuźni). Otwarte okno bez pasującej reguły → strzałka na jego X (CLOSE).
    "okna": {
        "lista": ["OknoKuzni", "OknoEnchantera", "OknoPetow", "SkillTree", "OknoQuestow", "MistrzGier3D"],
        # rodzaj_kuzni: od D-283 (15.12) okno pisze „FORGING: WEAPON” zamiast „FORGING: RANDOM WEAPON” (Karol 16.12, noc)
        # X okna: CandyRama ma CloseButton, plansza mistrza gier — LeaveButton
        "holder": "Holder", "zamknij": ["CloseButton", "LeaveButton"], "hud": "HUD",
        # karta wyniku kuźni i maga (src/client/OknaLosowania.karta): okno schowane, karta na jego warstwie, zamyka ją OK
        "warstwa_karty": "Scena", "guzik_karty": "Ok",
        "licznik_kuzni": "^(%d+) / %d+", "minimum_kuzni": 4, "rodzaj_kuzni": "FORGING: ", "rodzaj_broni": "WEAPON",
        "wskazowki": {
            "kowal": [
                {"okno": "OknoKuzni", "strona": "StronaUlepszania", "szukaj": {"tekst": "FORGE", "nie_w": "Strony"}, "napis": "OPEN FORGE"},
                {"okno": "OknoKuzni", "strona": "StronaKuzni", "warunek": "rodzaj_nie_bron", "szukaj": {"tekst": "WEAPONS"}, "napis": "PICK WEAPONS"},
                {"okno": "OknoKuzni", "strona": "StronaKuzni", "warunek": "licznik_kuzni", "szukaj": {"sciezka": "Lup/kula_slime"}, "napis": "TAP SLIME GOO"},
                {"okno": "OknoKuzni", "strona": "StronaKuzni", "szukaj": {"nazwa": "Forge"}, "napis": "PRESS FORGE!",
                 "dymek": "lewo"},
            ],
            "zagroda": [
                # Karol 17.12.2026: w oknie petów bez strzałek — prowadzi kursor (D.pokaz); poza oknem strzałka na PETS
                {"okno": "", "szukaj": {"hud": "Pets"}, "napis": "OPEN PETS"},
            ],
            # D-297 (Karol 17.12): najpierw SKILL SLOT I, potem pierwsza umiejętność klasy gracza (węzeł z
            # SkillTreeData.FIRST_CLASS_SKILL — osobno dla każdej klasy)
            "drzewko": [
                {"okno": "SkillTree", "warunek": "wezel_nie_kupiony", "wezel": "Player_Slot1",
                 "szukaj": {"wezel": "Player_Slot1", "dziecko": "Hit"}, "napis": "HOLD TO UNLOCK A SLOT"},
                {"okno": "SkillTree", "warunek": "wezel_nie_kupiony", "wezel": "klasa",
                 "szukaj": {"wezel": "klasa", "dziecko": "Hit"}, "napis": "HOLD TO UNLOCK A SKILL"},
                # D-292: okno na innej zakładce; Karol 22.12 (ścieżki klas): sloty i umiejętności leżą w zakładce CLASS
                {"okno": "SkillTree", "szukaj": {"nazwa": "TabClass"}, "napis": "OPEN YOUR CLASS"},
                {"okno": "", "szukaj": {"hud": "Skills"}, "napis": "OPEN SKILLS"},
            ],
        },
    },
    "ui": {
        "czcionka": "rbxasset://fonts/families/LuckiestGuy.json",
        "czcionka_tresci": "rbxasset://fonts/families/FredokaOne.json",
        "kolejnosc": 60, "tusz": "140E12", "granat": "1A2C58", "zolty": "FFD640", "zielony": "3AA848", "bialy": "FFFFFF",
        "pasek_y": 10, "pasek_wys": 54, "pasek_tekst": 26, "pasek_maks": 620, "telefon_wys": 500, "telefon_skala": 0.78,
        # czarne pasy na czas biegu za królem: część wysokości ekranu (jak w kinie kuźni) i czas wysunięcia
        "pasy": 0.085, "pasy_s": 0.4,
        "strzalka_px": 74, "strzalka_ruch": 12, "brzeg_px": 70, "znacznik_nad": 6.5,
        "znacznik_ruch": 0.9, "napis_wys": 40, "znacznik_zasieg": 5000,
        # żółty „!” nad celem (jak nad królem bramy: LuckiestGuy, gruby atramentowy obrys, pulsuje) i migająca obwódka
        # celu walki (Highlight na widoku potwora; obrys_okres_s = pełne mrugnięcie)
        "znak_px": 78, "znak_obrys_px": 4, "znak_tetno": 1.2, "obrys_okres_s": 0.9,
        # Karol 18.12 („Slime w tutorialu do pokonania za mało się świeci i uwidacznia”): wypełnienie w szczycie 55% (było
        # 18%: obrys_wypelnienie 0.82), obwódka najwyżej w 30% przezroczysta (było 85%), żółte światło przy slime'ie
        "obrys_wypelnienie": 0.45, "obrys_linia": 0.3, "obrys_swiatlo": 3, "obrys_swiatlo_zasieg": 14,
    },
    "czasy": {"odswiez_s": 0.2, "nagroda_s": 3.2, "rada_s": 4.0, "pozegnanie_s": 4.2,
              "odstep_zdarzen_s": 0.5, "petla_serwera_s": 1.0},
}


def luau_napis(s):
    return '"' + (s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")) + '"'


_SLOWA = {"and", "or", "not", "end", "nil", "do", "if", "in", "for", "then", "else", "local", "function", "repeat", "until",
          "while", "return", "break", "true", "false", "elseif", "continue", "type", "export"}


def luau_wartosc(v, wc=0):
    tab = "\t" * (wc + 1)
    kon = "\t" * wc
    if v is None:
        return "nil"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return repr(v)
    if isinstance(v, str):
        return luau_napis(v)
    if isinstance(v, (list, tuple)):
        if all(isinstance(x, (int, float, str, bool)) for x in v):
            return "{ " + ", ".join(luau_wartosc(x) for x in v) + " }"
        return "{\n" + "".join(tab + luau_wartosc(x, wc + 1) + ",\n" for x in v) + kon + "}"
    if isinstance(v, dict):
        pozycje = []
        for k, x in v.items():
            klucz = k if re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", k) and k not in _SLOWA else "[%s]" % luau_napis(k)
            pozycje.append(tab + "%s = %s,\n" % (klucz, luau_wartosc(x, wc + 1)))
        return "{\n" + "".join(pozycje) + kon + "}"
    raise TypeError(type(v))


def znaczniki():
    """Gdzie staje gracz (stoisko) i front budynku (kier) dla celów ze znacznikiem — ze znaczników miasteczka."""
    with open(ZNACZNIKI, encoding="utf-8") as f:
        Z = json.load(f)
    wpisy = {"kuznia": Z["kuznia"], "portal_krain": Z["portal_krain"][0]}
    for s in Z["sklepy"]:
        wpisy[s["id"]] = s
    wynik = {k: {"stoisko": [round(float(x), 3) for x in w["stoisko"]], "kier": [round(float(x), 4) for x in w["kier"]]}
             for k, w in wpisy.items() if k in ("kuznia", "portal_krain", "sklep_magiczny", "karczma", "mistrz_gier")}
    return wynik


def obraz_z_manifestu(klucz):
    """rbxassetid obrazu z assets/manifest.json (pole roblox_image) — błąd, gdy obrazu nie ma w Roblox."""
    with open(MANIFEST, encoding="utf-8") as f:
        m = json.load(f)
    a = m.get("assets", m).get(klucz) or {}
    if not a.get("roblox_image"):
        raise SystemExit("brak roblox_image dla %s w assets/manifest.json" % klucz)
    return "rbxassetid://" + str(a["roblox_image"])


def dane_z_przypadkami():
    D = json.loads(json.dumps(USTAWIENIA))
    D.pop("proby")  # nazwy haczyków prób tylko w blokach -- @proby źródeł (wydanie sprawdza, że ich nie ma w kodzie)
    Z = znaczniki()
    for c in D["cele"].values():
        if c.get("znacznik"):
            c.update(Z[c["znacznik"]])
    for k in D["przelot"]["kadry"]:
        k.update(Z[k.pop("znacznik")])
    D["pokaz"]["kursor"] = obraz_z_manifestu(D["pokaz"]["kursor"])
    D["przypadki"] = LP.przypadki(D)
    return D


def tresc_luau():
    D = dane_z_przypadkami()
    skrot = hashlib.sha256(luau_wartosc(D).encode("utf-8")).hexdigest()[:12]
    D["skrot"] = skrot
    naglowek = ("-- WYGENEROWANY przez swiat/poradnik/dane.py — nie edytować ręcznie (skrót %s).\n"
                "-- Ustawienia poradnika v3 (film i prowadzenie za rękę, Karol 2.01.2027) + przypadki wzorcowe logiki.\n" % skrot)
    return D, naglowek + "return " + luau_wartosc(D) + "\n"


def zapisz(folder=ZRODLA):
    _, tekst = tresc_luau()
    os.makedirs(folder, exist_ok=True)
    sciezka = os.path.join(folder, PLIK_LUAU)
    with open(sciezka, "w", encoding="utf-8", newline="\n") as f:
        f.write(tekst)
    return sciezka


def aktualny():
    """(zgodny, D) — czy zrodla/DanePoradnika.luau jest zgodny z tym, co dałby generator."""
    D, tekst = tresc_luau()
    try:
        with open(os.path.join(ZRODLA, PLIK_LUAU), encoding="utf-8-sig", newline="") as f:
            istnieje = f.read().replace("\r\n", "\n")
    except OSError:
        istnieje = None
    return istnieje == tekst, D


def main():
    for st in (sys.stdout, sys.stderr):
        if hasattr(st, "reconfigure"):
            st.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--sprawdz", action="store_true")
    ap.add_argument("--wyjscie", default=None)
    a = ap.parse_args()
    if a.sprawdz:
        ok, D = aktualny()
        print("DanePoradnika.luau %s (skrót %s, przypadków %d)" % ("aktualny" if ok else "NIEAKTUALNY", D["skrot"],
                                                                 len(D["przypadki"])))
        sys.exit(0 if ok else 1)
    sciezka = zapisz(a.wyjscie or ZRODLA)
    print("zapisano", os.path.relpath(sciezka, REPO).replace("\\", "/"))


if __name__ == "__main__":
    main()
