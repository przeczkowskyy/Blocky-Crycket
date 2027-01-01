#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generator zrodla/DaneStanu.luau — liczby i nazwy pakietu „stan gracza” dla serwera i klienta w Studio.

    python -B swiat/stan_gracza/dane.py               # zapisuje zrodla/DaneStanu.luau
    python -B swiat/stan_gracza/dane.py --sprawdz     # kod 1, gdy plik w zrodla/ jest nieaktualny

JEDNA PRAWDA LICZB (tylko odczyt, nic tu nie jest przepisane ręcznie z cudzych plików):
  • tools/walka/wzorcowe.py — pula punktów (30 + 10 na poziom), rozkłady klas, umiejętności i sloty (1/2/3 od poziomów
    1/5/10), broń i pancerz z przedmiotów (wzór od poziomu), tarcza Wojownika;
  • tools/walka/tempo.py — krzywa doświadczenia A × L^B (A = DOMYSLNE_A, B = 1,6: las ok. 30 min, propozycja);
  • src/server/Walka/Statystyki.luau — Statystyki.ATRYBUTY_GRACZA (atrybuty gracza Strength… → statystyki silnika).
Rozkłady klas są też w src/shared/ClassData.luau (Paweł, procent puli); serwer czyta je stamtąd, a testy pilnują, że
są równe wzorcowym. Przypadki wzorcowe liczy lustro logika_stanu.py.
"""
import hashlib
import inspect
import json
import os
import re
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
WALKA = os.path.join(REPO, "tools", "walka")
for _s in (TU, WALKA):
    if _s not in sys.path:
        sys.path.insert(0, _s)
import logika_stanu as LS  # noqa: E402
import tempo  # noqa: E402
import wzorcowe  # noqa: E402

PLIK_LUAU = "DaneStanu.luau"
ZRODLA = os.path.join(TU, "zrodla")
STATYSTYKI_LUAU = os.path.join(REPO, "src", "server", "Walka", "Statystyki.luau")

# atrybut gracza Class (src/server/ClassSelect.server.luau, ClassData.id) → klasa silnika walki
KLASY_GRACZA = {"Warrior": "wojownik", "Scout": "zwiadowca", "Mage": "mag"}

# atrybut gracza Race (src/server/ClassSelect.server.luau, RaceData.id; D-079) — agent Karola, 27.11.2026 (Karol: „Tak, zapisuj
# rasę”): rasy, które zapis przywraca. Czytane z src/shared/RaceData.luau (tylko odczyt), razem z rasą premium
# (dziś zablokowana na serwerze — do zapisu trafia tylko to, co serwer wyboru przyjął).
RACE_DATA_LUAU = os.path.join(REPO, "src", "shared", "RaceData.luau")

# JEDNO MIEJSCE: które pakiety mogą rozmawiać ze stanem gracza (nazwy kontenerów w Workspace). Jak dodać pakiet:
# dopisz nazwę jego kontenera tutaj, uruchom `python -B swiat/stan_gracza/dane.py` i testy, przebuduj StanGracza
# (`zbuduj.py --skrypty` wystarcza — DaneStanu to moduł). Nazwy niezbudowanych jeszcze kontenerów nic nie psują.
#  • BIOMY — kontenery z walkami biomu (kod SerwerPotworow): ich łup przyjmuje Sygnaly/PrzyznajLup i tylko w ich
#    walkach działa kara za przegraną (tablica próby TestWalki2 łupu nie wysyła);
#  • WYDATKI — kontenery, które mogą wydawać Złoto gracza (Sygnaly/WydajZloto, Pety "kup");
#  • PRZYCHODY — kontenery, które mogą DOPISAĆ Złoto (Rybki, D-146) poza walką (Sygnaly/Pety "przychod"; 25.11.2026:
#    zagroda petów — pety stojące w zagrodzie dają Rybki na sekundę, kwotę liczy serwer petów).
PAKIETY_BIOMOW = ["LasPotwory", "LasPasGra", "BagnoPasGra", "DzunglaPasGra", "PustyniaPasGra", "GoryPasGra"]   # 23.12.2026: Góry (swiat/gory_pas_gra); 18.11: Dżungla (trzeci biom); 17.12.2026: Pustynia (swiat/pustynia_pas_gra, za zamkniętą bramą do pytania 244)
PAKIETY_WYDATKOW = ["PetyProba", "KowalProba", "Kuznia", "MistrzGier", "Bizuteria"]   # 11.12.2026: sakwy z biżuterią u maga (D-271, swiat/bizuteria); 18.11: Kowal (D-102); 30.11.2026: bez sklepu trenera (TreningAFK — trening wypadł z gry); 1.12.2026: kuźnia (D-214, swiat/kuznia — wykucie za Rybki); 5.12.2026: płatne rzuty u mistrza gier (D-053, Karol: „jego gry nie powinny być darmowe”)
PAKIETY_PRZYCHODOW = ["PetyProba", "Kuznia", "Bizuteria"]   # 25.11: zagroda petów (Rybki/s); 15.12.2026: sprzedaż wykutych przedmiotów i biżuterii (D-277, Paweł — swiat/kuznia, swiat/bizuteria; Pety "przychod" po zapisie profilu bez sprzedanych sztuk)

# punkty statystyk za poziom (D-097 ✅ 17.11: „5 punktów do rozdania za poziom”). PUNKTY_SAMO_NA_POZIOM = ile
# punktów na poziom rozdziela się SAMO rozkładem klasy: 5 = wariant b (odstępstwo przyjęte roboczo dla balansu — suma
# 10 jak przy strojeniu potworów); 0 = czysty wariant a z D-097 (las ok. 61 zamiast 31 min — punkty_statystyk.py)
# 27.11.2026 (Karol, dźwignia A z swiat/przejscie_gry/BALANS_2711.md; zmienia D-140, czeka na Pawła): przyciski „+”
# zniknęły 24.11, więc punkty do rozdania były martwe — wszystkie 10 na poziom rozdziela się samo, do rozdania 0
# (licznik na dole ekranu się chowa). Powrót do stanu sprzed 27.11: 5 i 5.
PUNKTY_DO_ROZDANIA = 0
# 14.12.2026 (D-272, Karol): punkty z poziomu o połowę (10 → 5) — statystyki ma dawać sprzęt (mnożnik niżej), nie poziom;
# postać wzorcowa (tools/walka/wzorcowe.pula, pod nią strojone potwory) dalej liczy 10 na poziom
# Karol 18.12 (zadanie: statystyki ×10, D-280): punkty ×SKALA (wzorcowe.SKALA = stale.skala_statystyk silnika) — 5 dawnych
# punktów na poziom = 50; pula startowa (wzorcowe.PUNKTY_START) i wzór broni / pancerza z poziomu też są ×SKALA
SKALA = wzorcowe.SKALA
PUNKTY_SAMO_NA_POZIOM = 5 * SKALA
PULA_NA_POZIOM_GRACZA = 5 * SKALA
# D-272: wpisy źródeł sprzętu (kowal: przedmioty katalogu, kuźnia: wykute egzemplarze) mnożone przy złożeniu bohatera —
# broń, pancerz i statystyki ×MNOZNIK_SPRZETU (blok tarczy, mnożnik i rozrzut ciosu, procenty, łup — bez zmian)
MNOZNIK_SPRZETU = 2.5
ZRODLA_SPRZETU = ["kowal", "kuznia"]

# Gemy bez płacenia (D-099 ✅ 17.11; liczby „do zmiany”, tools/walka/REBIRTH_1711.md część 1): za każdy awans i za
# pierwsze pokonanie strażnika każdego biomu (gatunek zaczyna się od PREFIKS_STRAZNIKA); za co dziesiątą wygraną
# i z kopalni — jeszcze nie (README)
# zapis postępu między sesjami (18.11.2026; WŁĄCZONY 19.11.2026 decyzją D-110 Karola, czeka na potwierdzenie Pawła):
# False = wyłączony dla wszystkich; atrybut kontenera ZapisPostepu = false wyłącza go w jednym miejscu (README „Zapis
# postępu”). Próby gry w Play zaczynają od świeżego gracza bez zapisu (znacznik próby, tools/zapis_prob.py).
ZAPIS_WLACZONY = True

# „szczęście początkującego” (18.11.2026): dopóki gracz nie ma żadnej wygranej, jego sześć statystyk w walce ×(1 + tyle)
# (pole silnika pet przez źródło w Modyfikatory); 0 = wyłączone. 1,75 (×2,75) = najmniejszy mnożnik, przy którym
# każda klasa (rozkłady wzorcowe, 1. poziom) wygrywa ze slime'em 3. poziomu w ≥ 95% walk (96/96/95%; slime 1. i 2.
# poziomu 99–100%) — po D-096 w pierwszej zagrodzie chodzą slime'y 1.–3. poziomu (README, punkt 2b)
SZCZESCIE_POCZATKUJACEGO = 1.75
# Paweł 22.12.2026 (uwaga Karola: „na tutorialu miałem więcej HP”): premia obejmowała też Kondycję, więc po pierwszej broni
# życie spadało (Wojownik 3716 → ok. 2000). Teraz bez Kondycji: życie jest od początku takie, jakie zostaje. Szansę
# wygranej trzymają obrona, unik, krytyk i moc umiejętności (×4, limit premii); Siła bez zmian, żeby po pierwszej broni nie spadały
# też obrażenia. Slime 1. poziomu 100%, 2. poziomu 95–98%, 3. poziomu 80–85% (przedtem 94–97%;
# poradnik prowadzi do slime'a o najniższym poziomie).
SZCZESCIE_STATYSTYK = {"Strength": 1.75, "Constitution": 0, "Intelligence": 3, "Dexterity": 3, "Luck": 3, "Armor": 3}

GEMY_ZA_POZIOM = 10
GEMY_ZA_STRAZNIKA = 100
PREFIKS_STRAZNIKA = "straznik_"

# rozkłady statystyk klas (pytanie 56, odpowiedź Karola 17.11: „b” — czeka na potwierdzenie Pawła): "wzorcowe" =
# walka i punkty według tools/walka/wzorcowe.py, profil z src/shared/ClassData.luau tylko na karcie wyboru klasy;
# "classdata" = jak przed 18.11 (punkty według ClassData). Atrybut kontenera RozkladyKlas przełącza w Studio.
ROZKLADY_KLAS = "wzorcowe"

# kara za przegraną (propozycja D-098): ułamek posiadanego Złota; 0 = wyłączona. Liczby: kara_przegranej.py, README.
KARA_PROCENT = 0.05
ZWYKLY_POTWOR = "cierniowy_wilk"   # łup zwykłego potwora (limit kary); zwykłe potwory Bagna mają ten sam łup


def silnik_stala(nazwa):
    import silnik  # noqa: E402  (tools/walka — tylko odczyt)
    return silnik.STALE[nazwa]


def pasywki_silnika():
    """Pasywki, które silnik zna i które działają przez modyfikatory (pole premie opisu postaci): pasywne umiejętności
    klas (silnik.PASYWNE) i pasywki broni (silnik.PASYWKI_BRONI); bez tych bez modyfikatorów (Wskrzeszenie działa
    tylko ze slotu). → {nazwa: {klasa, modyfikatory, rodzaj}}"""
    import silnik  # noqa: E402
    w = {}
    for rodzaj, zrodlo in (("umiejetnosc", silnik.PASYWNE), ("bron", silnik.PASYWKI_BRONI)):
        for n in sorted(zrodlo):
            d = zrodlo[n]
            if d.get("modyfikatory"):
                w[n] = {"klasa": d["klasa"], "modyfikatory": dict(d["modyfikatory"]), "rodzaj": rodzaj}
    return w


def zaklecia_silnika():
    import silnik  # noqa: E402
    return sorted(silnik.ZAKLECIA)


def granice_modyfikatorow():
    import silnik  # noqa: E402
    return {m["id"]: [m["min"], m["max"]] for m in silnik.MODYFIKATORY}


def limit_lupu_zwyklego():
    """Złoto zwykłego potwora z silnika (tools/walka/silnik.py, PRZECIWNICY[…].lup.zloto = [baza, przyrost])."""
    import silnik  # noqa: E402  (tools/walka — tylko odczyt)
    para = silnik.PRZECIWNICY[ZWYKLY_POTWOR]["lup"]["zloto"]
    if len(para) != 2 or any(isinstance(x, bool) or not isinstance(x, int) or x < 0 for x in para):
        raise BladDanych("łup Złota %s w silniku nie jest parą liczb całkowitych: %s" % (ZWYKLY_POTWOR, para))
    return {"baza": para[0], "na_poziom": para[1]}


class BladDanych(Exception):
    pass


def atrybuty_gracza_silnika():
    """Statystyki.ATRYBUTY_GRACZA z src/server/Walka/Statystyki.luau → {statystyka silnika: atrybut gracza}."""
    with open(STATYSTYKI_LUAU, encoding="utf-8") as f:
        tekst = f.read()
    m = re.search(r"Statystyki\.ATRYBUTY_GRACZA = \{(.*?)\n\}", tekst, re.S)
    if not m:
        raise BladDanych("brak Statystyki.ATRYBUTY_GRACZA w %s" % STATYSTYKI_LUAU)
    pary = re.findall(r"(\w+) = \"(\w+)\"", m.group(1))
    w = {silnik: atr for atr, silnik in pary}
    if sorted(w) != sorted(wzorcowe.STATYSTYKI):
        raise BladDanych("ATRYBUTY_GRACZA nie pokrywa sześciu statystyk: %s" % w)
    return {s: w[s] for s in wzorcowe.STATYSTYKI}


def umiejetnosci_drzewka():
    """Klasa silnika -> id umiejętności aktywnych, które ma ta klasa (tools/walka/dane_walki.json, klasy.*.umiejetnosci)."""
    with open(os.path.join(REPO, "tools", "walka", "dane_walki.json"), encoding="utf-8") as f:
        klasy = json.load(f)["klasy"]
    return {k: list(klasy[k]["umiejetnosci"]) for k in wzorcowe.KLASY}


def rasy_gracza():
    """Identyfikatory ras z src/shared/RaceData.luau (Paweł, D-079) → lista w kolejności pliku."""
    with open(RACE_DATA_LUAU, encoding="utf-8") as f:
        ids = re.findall(r'\{ id = "(\w+)", name = ', f.read())
    if len(ids) < 2 or len(set(ids)) != len(ids):
        raise BladDanych("nie odczytałem ras z %s: %s" % (RACE_DATA_LUAU, ids))
    return ids


def progi_slotow():
    """wzorcowe.sloty(poziom) → lista progów { od, n } od najwyższego (sprawdzane do 200. poziomu)."""
    progi, poprzedni = [], None
    for L in range(1, 201):
        n = wzorcowe.sloty(L)
        if n != poprzedni:
            progi.append({"od": L, "n": n})
            poprzedni = n
    return list(reversed(progi))


def podstawa():
    """Dane bez przypadków i skrótu."""
    # broń i pancerz z samego poziomu: wzory liniowe od poziomu (baza = wartość dla 0, przyrost = różnica 1 − 0).
    # Etap 2 balansu (11.12.2026): gracz dostaje z poziomu wzorcowe.bron_z_poziomu / pancerz_z_poziomu (część postaci
    # wzorcowej); resztę dokładają założone przedmioty. Postać wzorcowa (wzorcowe.bron / pancerz_przedmiotow) zostaje
    # miarą dla potworów (gra jej nie czyta — testowy bohater prób bierze ją z modułu Wzorcowe).
    bron0, bron1 = wzorcowe.bron_z_poziomu(0), wzorcowe.bron_z_poziomu(1)
    panc0, panc1 = wzorcowe.pancerz_z_poziomu(0), wzorcowe.pancerz_z_poziomu(1)
    wb0, wb1 = wzorcowe.bron(0), wzorcowe.bron(1)
    wp0, wp1 = wzorcowe.pancerz_przedmiotow(0), wzorcowe.pancerz_przedmiotow(1)
    for L in (2, 7, 33):
        if (wzorcowe.bron_z_poziomu(L) != bron0 + (bron1 - bron0) * L
                or wzorcowe.pancerz_z_poziomu(L) != panc0 + (panc1 - panc0) * L
                or wzorcowe.bron(L) != wb0 + (wb1 - wb0) * L or wzorcowe.pancerz_przedmiotow(L) != wp0 + (wp1 - wp0) * L):
            raise BladDanych("wzorcowe: wzory broni / pancerza nie są liniowe — zmień dane.py")
        if wzorcowe.bron_z_poziomu(L) > wzorcowe.bron(L) or wzorcowe.pancerz_z_poziomu(L) > wzorcowe.pancerz_przedmiotow(L):
            raise BladDanych("wzorcowe: z samego poziomu wychodzi więcej niż u postaci wzorcowej")
    # tarcza: postać wzorcowa klasy ma pole tarcza
    tarcza = {k: True for k in wzorcowe.KLASY if "tarcza" in wzorcowe.postac(k, 1)}
    if inspect.signature(tempo.xp_do_nastepnego).parameters.keys() != {"L", "A", "B"}:
        raise BladDanych("tempo.xp_do_nastepnego ma inną sygnaturę — sprawdź krzywą")
    D = {
        "wersja": 1,
        "kontener": "StanGracza",
        "prefiks": "[StanGracza] ",
        # 2 (17.11.2026): pety i licznik wydatków w profilu (swiat/pety_proba); 3 (18.11.2026): dane pakietów
        # (Sygnaly/DanePakietu — pole pakiety; profil 2 dostaje puste pakiety)
        # 4 (18.11.2026, zapis postępu): idKlasy i atrybuty innych pakietów (przeloty, strażnicy biomów, strój);
        # 27.11.2026: pole idRasy (atrybut Race) bez zmiany wersji — pole nieobowiązkowe: profil bez niego = gracz bez rasy
        # (ekran wyboru jak dotąd), a starszy kod przy zapisie je pomija (nie odrzuca profilu)
        "wersja_profilu": 4,
        # Karol 18.12 (zadanie: statystyki ×10): skala statystyk silnika; pola profilu `wytrenowane` i `punkty.rozdane`
        # zostają w DAWNYCH punktach (zapis bez zmian) — serwer mnoży je przez skalę przy składaniu atrybutów
        "skala_statystyk": SKALA,
        "krzywa": {"a": tempo.DOMYSLNE_A, "b": tempo.DOMYSLNE_B},
        "pula": {"baza": wzorcowe.PUNKTY_START, "na_poziom": PULA_NA_POZIOM_GRACZA},
        "sloty": progi_slotow(),
        "wzor": {"bron_baza": bron0, "bron_na_poziom": bron1 - bron0, "pancerz_baza": panc0,
                 "pancerz_na_poziom": panc1 - panc0, "blok_tarczy": wzorcowe.BLOK_TARCZY},
        "statystyki": list(wzorcowe.STATYSTYKI),
        "klasy": list(wzorcowe.KLASY),
        "klasa_domyslna": wzorcowe.KLASY[0],
        "klasy_gracza": dict(KLASY_GRACZA),
        # 27.11.2026 (Karol: „Tak, zapisuj rasę”): rasy, które przywraca zapis (pole profilu idRasy → atrybut Race)
        "rasy_gracza": rasy_gracza(),
        "nazwy_klas": {k: wzorcowe.postac(k, 1)["nazwa"] for k in wzorcowe.KLASY},
        "rozklady": {k: dict(wzorcowe.ROZKLADY[k]) for k in wzorcowe.KLASY},
        "umiejetnosci": {k: list(wzorcowe.UMIEJETNOSCI[k]) for k in wzorcowe.KLASY},
        # 22.12.2026 (Karol, D-325): umiejętności, które gracz może założyć z drzewka — wszystkie aktywne klasy z danych
        # silnika (także czwarte umiejętności ścieżek i super-umiejętności); lista wyżej = domyślne bez drzewka
        "umiejetnosci_drzewka": umiejetnosci_drzewka(),
        "tarcza": tarcza,
        "atrybuty_statystyk": atrybuty_gracza_silnika(),
        # atrybuty gracza: pięć pierwszych ustawia dziś src/server/PlayerStatsDefaults (Paweł), Class — ClassSelect;
        # ShardyEwolucji i TokenyKrainy_<kraina> są tego pakietu (HUD ich jeszcze nie pokazuje)
        "atrybuty": {"klasa": "Class", "rasa": "Race", "poziom": "Level", "xp": "XP", "xp_max": "XPMax", "zloto": "Gold",
                     "gemy": "Gems", "shardy": "ShardyEwolucji", "tokeny_prefiks": "TokenyKrainy_"},
        "pola_lupu": ["zloto", "doswiadczenie", "tokeny_krainy", "gemy", "shard_ewolucji"],
        "limity": {
            "poziom_maks": 999,             # silnik przyjmuje do 1000
            "statystyka_maks": 9999 * SKALA,  # Karol 18.12 (statystyki ×10): dawniej 9999 jak MAX_VALUE w StatPoints
            "waluta_maks": 999999999999,
            "przyrost_maks": 100,           # jeden przyrost z Training Center
            "dlugosc_nazwy": 24,            # kraina w łupie
            "czas_walki_maks": 900,         # s — walka.czas od lasu
            "oczekujace_maks": 20,          # łupy czekające na pokazanie u jednego gracza
            "lup": {"zloto": 1000000, "doswiadczenie": 1000000, "tokeny_krainy": 100, "gemy": 1000, "shard_ewolucji": 10},
        },
        # łup przyznaje się od razu do profilu, a do atrybutów (HUD) — po walce: gdy klient zgłosi, że HUD znów widać
        # (koniec ekranu walki), albo najpóźniej po czasie walki + zapas_s; zgłoszenie klienta pokazuje tylko łupy
        # starsze niż min_s (żeby spóźnione zgłoszenie nie pokazało łupu kolejnej walki w jej trakcie)
        "publikacja": {"zapas_s": 6, "min_s": 1.5, "odstep_pokaz_s": 0.5},
        # kontenery z kodem potworów, których łup przyjmujemy (każdy nowy biom: dopisać jego kontener; 17.11.2026 Bagno)
        "zrodla": list(PAKIETY_BIOMOW),
        # nagrody spoza walki (30.11.2026, przegląd gry): questy i plansza Mistrza Gier płaciły haczykiem testowym
        # „przyznaj”, który udaje wygraną walkę (premia peta i Kowala, licznik walk, koniec szczęścia początkującego);
        # SterowanieSerwera("nagroda", gracz, lup, zrodlo) dopisuje Rybki, Gemy i XP bez tego — tylko z tych źródeł
        # 14.12.2026: + "Poradnik" (swiat/poradnik, prototyp u Karola) — jednorazowy dar Diamentów dokładnie na pierwszy
        # węzeł drzewka (drzewko Pawła płaci Gems wprost z atrybutu, bon stanu gracza go nie obejmuje)
        # 20.12.2026 (agent Pawła, D-312 i D-275): + "Kody" — nagrody za kody z okna sklepu (src/server/Opcje.server.luau;
        # lista kodów na razie pusta, w Studio kod próbny PROBA)
        # 26.12.2026 (agent Pawła, D-354): + "NagrodyDzienne" — nagroda za wejście każdego dnia (src/server/NagrodyDzienne)
        "nagrody": {"zrodla": ["Questy", "MistrzGier", "Poradnik", "Kody", "NagrodyDzienne", "Pojedynki"]},
        # wydawanie Złota (Sygnaly/WydajZloto i Sygnaly/Pety "kup", 17.11.2026): kto może wydawać (nazwy kontenerów
        # pakietów) i największa jedna kwota; licznik wydatków na cel (np. kupione jajka) jest w profilu
        "wydatki": {"zrodla": list(PAKIETY_WYDATKOW), "kwota_maks": 1000000},
        # bon poradnika (14.12.2026, swiat/poradnik — prototyp tylko u Karola): SterowanieSerwera("bon", gracz,
        # {zrodlo, cel, s}) — następny wydatek gracza z tego źródła na ten cel przechodzi z kwotą 0; bon żyje w pamięci
        # serwera najwyżej maks_s sekund (nie w profilu)
        "bony": {"maks_s": 3600},
        # blokada poradnika (Karol 16.12.2026, D-292: „W poradniku jednak nic nie powinno być za darmo… dawaj na start
        # graczowi odpowiednią liczbę rybek… nie pozwalajmy graczowi handlować ani nic przed przejściem poradnika”):
        # SterowanieSerwera("poradnik", gracz, { wolno = { { zrodlo, cel, maks? } } } | nil) — do końca poradnika gracz
        # wydaje Rybki tylko na akcję bieżącego kroku (pełna cena, bez bonu), nie sprzedaje (przychody ze źródeł
        # `sprzedaz` i sprzedaż petów odrzucone) i nie traci Rybek za przegraną; odmowa ustawia atrybut gracza
        # `atrybut_odmowy` = "<rodzaj>:<n>" (klient poradnika pokazuje dymek). Tylko w pamięci serwera.
        "poradnik": {"atrybut_odmowy": "PoradnikOdmowa", "sprzedaz": ["Kuznia", "Bizuteria"]},
        # przychody spoza walki (Sygnaly/Pety "przychod", 25.11.2026 — zagroda petów): kto może dopisać Złoto i
        # największa jedna kwota (naliczanie co kilka sekund — setki, nie tysiące); bez premii i bez licznika walk
        # 23.12.2026: 100 000 → 150 000 — 40 najdroższych przedmiotów Gór to 127 600 (swiat/kuznia, sprzedaz.kwotaMaks)
        "przychody": {"zrodla": list(PAKIETY_PRZYCHODOW), "kwota_maks": 150000},
        # pety w profilu (swiat/pety_proba): kopie każdego peta (kopia = shard peta, D-058), aktywny pet i jego premia
        # do łupu z walk (wartości premii przysyła pakiet petów — tu tylko granice); atrybuty gracza dla klientów
        "pety": {"rodzajow_maks": 100, "kopii_maks": 1000000, "premia_maks": 0.5,
                 "atrybut_aktywnego": "PetAktywny", "atrybut_liczby": "PetyLiczba"},
        # kara za przegraną (17.11.2026, realizacja propozycji D-098 — czeka na zatwierdzenie w panelu): `procent`
        # posiadanego Złota (0 = kara wyłączona; JEDNA liczba do zmiany), najwyżej łup zwykłego potwora na poziomie
        # przeciwnika (limit_lupu = łup Cierniowego Wilka z silnika, jak zwykłe potwory Bagna); tylko walki z kontenerów
        # `zrodla` (las-pas, stary las, Bagno — nie tablica próby, nie tryb testowy TestBohater, który łupu nie wysyła);
        # atrybut kontenera StanGracza `atrybut_wylacznika` = false wyłącza karę w czasie gry (próby, testy)
        "kara": {"procent": KARA_PROCENT, "limit_lupu": limit_lupu_zwyklego(), "zrodla": list(PAKIETY_BIOMOW),
                 "atrybut_wylacznika": "KaraPrzegranej", "komunikat": "Defeat: −%s, +%d XP",
                 "komunikat_bez_zlota": "Defeat: +%d XP", "czas_s": 3.5,
                 # waluta to Rybki (atrybut Gold, D-146); gra jest po angielsku (przegląd 30.11.2026): „1 fish”, „5 fish”
                 "formy_rybki": ["fish", "fish", "fish"]},
        # modyfikatory bohatera (18.11.2026, Sygnaly/Modyfikatory — pety D-101, Kowal D-102): granice jednego wpisu
        # źródła i złożenia; pasywki = nazwy z silnika z ich modyfikatorami (pole premie opisu postaci)
        # Karol 18.12 (statystyki ×10): granice statystyk, broni i pancerza jednego wpisu ×SKALA (dawniej 1000)
        "modyfikatory": {"zrodel_maks": 16, "statystyka_maks": 1000 * SKALA, "procent_maks": 1, "procent_suma_maks": 3,
                         "lup_maks_zrodla": 0.5, "lup_suma_maks": 1, "bron_maks": 1000 * SKALA,
                         "pancerz_maks": 1000 * SKALA,
                         "tarcza_maks": 0.5, "pasywek_maks": 6, "blok_maks": silnik_stala("blok_maks"),
                         # D-269 (Paweł 10.12.2026): kuźnia — ocena obrażeń broni mnoży cios, broń ma własny rozrzut
                         "mnoznik_broni_maks": 3, "rozrzut_broni_maks": 0.5,
                         "zrodlo_pety": "pety",
                         "sprzet": {"zrodla": list(ZRODLA_SPRZETU), "mnoznik": MNOZNIK_SPRZETU}},
        "pasywki_silnika": pasywki_silnika(),
        # zaklęcia broni, które zna silnik (silnik.ZAKLECIA; pole bron.zaklecie opisu postaci) — pole `zaklecie` wpisu
        "zaklecia_silnika": zaklecia_silnika(),
        "granice_modyfikatorow": granice_modyfikatorow(),
        # dane pakietów w profilu (Sygnaly/DanePakietu): tylko wartości dające się zapisać, z limitem rozmiaru
        # 30.11: strój Zwiadowcy (8 id) miał już 200 B; 5.12 (B3): 2000 → 8000 wartości — kuźnia Pawła (80 egzemplarzy
        # po ok. 20 wartości + odkryte z katalogu ok. 340) dochodziła do 2000, a odmowa zapisu przychodzi już po zapłacie
        "pakiety": {"wartosci_maks": 8000, "glebokosc_maks": 8, "napis_maks": 600, "pakietow_maks": 32},
        # punkty statystyk (18.11.2026, realizacja propozycji D-097 — czeka na zatwierdzenie): za poziom 5 do rozdania
        # przez gracza + 5 rozdawanych samo rozkładem klasy (suma jak dziś: pula.na_poziom = 10); „+” w oknie ekwipunku
        # (StatPoints Pawła — pliki nietknięte) zdejmuje punkt z puli, bez punktu zmiana jest cofana z komunikatem.
        # Atrybut kontenera `atrybut_wylacznika` = false: jak przed D-097 (10 samo, darmowy „+”).
        "punkty": {"na_poziom": PUNKTY_DO_ROZDANIA, "auto_na_poziom": PUNKTY_SAMO_NA_POZIOM,
                   "atrybut": "PunktyDoRozdania", "atrybut_wylacznika": "PunktyStatystyk",
                   "komunikat_brak": "No points left — level up to get more", "licznik": "Points to spend: %d"},
        "poczatek": {"procent": SZCZESCIE_POCZATKUJACEGO, "procenty": dict(SZCZESCIE_STATYSTYK), "zrodlo": "szczescie_poczatkujacego", "do_pierwszej_broni": True,
                     "atrybut_wylacznika": "SzczesciePoczatkujacego"},
        "gemy": {"za_poziom": GEMY_ZA_POZIOM, "za_straznika": GEMY_ZA_STRAZNIKA, "prefiks_straznika": PREFIKS_STRAZNIKA,
                 "komunikat_straznika": "+%d Gems for beating the Guardian for the first time!"},
        # zapis postępu między sesjami (18.11.2026; włączony 19.11.2026, D-110 — ZAPIS_WLACZONY; atrybut kontenera
        # `atrybut` = false wyłącza): DataStore z blokadą sesji (zapisywana w rekordzie), UpdateAsync z ponawianiem; README.
        # `proba` (19.11.2026): znacznik próby gry w Play — atrybut kontenera `atrybut_do` = os.time(), do którego trwa
        # (ustawia go tools/zapis_prob.py w trybie Edit tuż przed Play, zdejmuje po Stop; najwyżej `czas_s` naprzód, sam
        # wygasa). Przy znaczniku serwer NIE czyta i NIE pisze prawdziwego zapisu (gracz jak dawniej: świeży, w pamięci),
        # a z `atrybut_magazynu` = true pracuje na osobnym magazynie próby (magazyn + przyrostek_studio + `przyrostek`) —
        # tylko tam działa atrapa błędów usługi (`atrybut_bledow` = ile kolejnych wywołań ma paść)
        "zapis": {"wlaczony": ZAPIS_WLACZONY, "atrybut": "ZapisPostepu", "magazyn": "BC_StanGracza_v1",
                  "proba": {"atrybut_do": "ZapisProbaDo", "atrybut_magazynu": "ZapisProbaMagazyn",
                            "atrybut_bledow": "ZapisProbaBledy", "przyrostek": "_Proba", "czas_s": 900},
                  "przyrostek_studio": "_Studio", "klucz": "player_",
                  "pola": ["wersja", "klasa", "idKlasy", "idRasy", "poziom", "xp", "zloto", "gemy", "tokeny", "shardy",
                           "wytrenowane", "walki", "awanse", "pety", "wydatki", "pakiety", "punkty", "straznicy", "atrybuty"],
                  # Paweł 5.12: wybór umiejętności ze slotów (SkillLoadout i SkillLoadoutSilnik) zostaje między sesjami
                  # 15.12 (#3b, swiat/sekret_lasu): „Sekret…” — skrzynie sekretów raz na gracza (SekretSkrzyniaLasu)
                  "atrybuty_prefiksy": ["WidzialPrzelot", "PokonalStraznika", "StrojProba_", "SkillLoadout", "Sekret"],
                  "limity": {"wartosci_maks": 70000, "glebokosc_maks": 10, "napis_maks": 200, "bajty_maks": 3000000},
                  # 5.12 (B3): blokada cudzej sesji — krótsze kroki czekania (3 s × 15 ≈ 45 s; razem z ponowieniami
                  # wczytanie kończy się przed 90 s, po których bramy i teleport przestają czekać na profil);
                  # sesja bez odświeżenia przez blokada_s = martwa (żywy serwer odświeża ją co ≤ co_s + rozrzut_s)
                  "proby": 4, "proby_wyjscie": 6, "odstep_s": 1, "proby_blokady": 15, "czekaj_blokada_s": 3,
                  "blokada_s": 300, "co_s": 120, "rozrzut_s": 30, "zamkniecie_s": 25, "budzet_min": 2,
                  # 5.12 (B3): zapis po ważnej zmianie (Gemy, poziom, Gemy strażnika, dane pakietów z zakupami) —
                  # najwyżej jeden na gracza co pilny_s (DataStore: jeden zapis klucza na 6 s)
                  # (odstep_klucza_s: dwa zapisy gracza nie bliżej niż tyle — zwykły zapis tuż po pilnym przepada)
                  "pilny_s": 8, "odstep_klucza_s": 6.5, "pilne_atrybuty": ["Gems", "Level"],
                  # 22.12.2026 (Paweł: scena z królem nie ma się powtarzać): + brama_lesna (klucz od króla, otwarta brama),
                  # poradnik (krok) i TeleportChmury (gem w portalu) — wcześniej szły dopiero ze zwykłym zapisem co co_s
                  "pilne_pakiety": ["drzewko", "kuznia", "kowal", "brama_lesna", "poradnik", "TeleportChmury"],
                  # 5.12 (B3): atrybuty przywracane dopiero, gdy właściciel zmieni atrybut `czekaj_na` (albo po maks_s):
                  # SkillSloty Pawła czyści wybór slotów, póki drzewko (atrybut SkillTree) się nie wczytało
                  "atrybuty_po": [{"prefiks": "SkillLoadout", "czekaj_na": "SkillTree", "maks_s": 15}],
                  # 5.12 (B3): gdy zapisu nie da się wczytać (cudza świeża sesja, błąd usługi, zapis z nowszej wersji)
                  # albo inny serwer przejął sesję — gracz wychodzi z czytelnym komunikatem zamiast grać na pustym
                  # profilu bez zapisu. W Studio domyślnie nie (próby), atrybut kontenera `atrybut` = true/false wymusza.
                  "wyrzuc": {"zajety": True, "blad": True, "przyszly": True, "utracona_blokada": True, "w_studio": False,
                             "atrybut": "ZapisWyrzucaj"},
                  "teksty": {
                      "zajety": "Your save is still open on another server or device. Please rejoin in a minute.",
                      "blad": "We could not load your save (Roblox data service is busy). Please rejoin.",
                      "przyszly": "Your save comes from a newer version of the game. Please rejoin.",
                      "utracona_blokada": "You joined from another device or server, so this session was closed "
                                          "to keep your save safe.",
                      "czeka": "Loading your save...",
                      "bez_zapisu": "Your progress is NOT being saved right now. Please rejoin."},
                  # nowy gracz z włączonym zapisem: wartości startowe zamiast testowych z PlayerStatsDefaults (Paweł)
                  "start": {"gemy": 0, "zloto": 0},
                  # 5.12.2026 (Karol: panel admina, swiat/panel_admina — „nowa gra” i „przywróć poprzedni zapis”):
                  # kopie zapasowe profilu pod kluczem `klucz` + UserId w tym samym magazynie, lista od najnowszej,
                  # najwyżej `maks` i w granicach `limity` (najstarsze odpadają; jeden klucz ≤ 4 MB w DataStore);
                  # Sygnaly/ZapisAdmina czeka na wynik najwyżej `czekaj_s`
                  "kopie": {"klucz": "kopia_", "maks": 3, "czekaj_s": 30,
                            "limity": {"wartosci_maks": 250000, "glebokosc_maks": 12, "napis_maks": 200,
                                       "bajty_maks": 3500000}}},
        "rozklady_klas": {"tryb": ROZKLADY_KLAS, "atrybut": "RozkladyKlas", "tryby": ["wzorcowe", "classdata"]},
        "klasy_pawla": {"folder": "Shared", "modul": "ClassData", "czekaj_s": 10},
        # 30.11.2026: bez klucza „trening” (kontener TreningProba, sygnał PrzyrostStatystyki, atrybuty Wytrenowane… dla
        # limitu treningu AFK) — trening wypadł z gry; pole profilu „wytrenowane” zostaje do odczytu (zgodność zapisów)
        "hud": {"gui": "HUD", "czekaj_s": 60},
        "baner": {"gui": "StanGraczaBaner", "tekst": "LEVEL %d", "podpis": "LEVEL UP!", "podpis_wiele": "LEVEL UP x%d!",
                  "czas_s": 2.6, "opoznienie_po_hud_s": 0.5, "wysokosc": 0.24, "szer_px": 460, "wys_px": 130,
                  "kolor_tekstu": "FFD23F", "kolor_obrysu": "17121F", "kolor_podpisu": "FFFFFF", "kolejnosc": 30, "ustap_gui": "Awans"},
        "dzwiek": {"kontener": "DzwiekGra", "modul": "KatalogDzwiekow", "zdarzenie": "awans",
                   "wbudowany": "rbxasset://sounds/volume_slider.ogg", "nuty": [1, 1.26, 1.5, 2], "odstep_s": 0.11,
                   "glosnosc": 0.5},
    }
    return D


def przypadki(D):
    """Przypadki wzorcowe z lustra (LogikaStanu.sprawdzPrzypadki porównuje je w Studio). None → false."""
    def nil(v):
        return False if v is None else v
    P = {}
    P["xp"] = [{"poziom": L, "wynik": LS.xp_do_nastepnego(D, L)} for L in (1, 2, 3, 5, 10, 11, 20, 50, 100, 998, 999)]
    P["awans"] = []
    for poziom, xp, dodaj in ((1, 0, 0), (1, 0, 11), (1, 0, 12), (1, 5, 100), (2, 34, 1), (3, 10, 5000),
                              (998, 0, 10 ** 9), (999, 7, 50), (5, 153, 1)):
        p, x, i = LS.awans(D, poziom, xp, dodaj)
        P["awans"].append({"poziom": poziom, "xp": xp, "dodaj": dodaj, "wynik": [p, x, i]})
    P["rozdziel"] = []
    for k in D["klasy"]:
        for punkty in (0, 30, 40, 130, 1000, 2017):
            P["rozdziel"].append({"klasa": k, "punkty": punkty, "wynik": LS.rozdziel(D, D["rozklady"][k], punkty)})
    P["opis"] = []
    for k, L, extra in (("wojownik", 1, {}), ("mag", 5, {"inteligencja": 7}), ("zwiadowca", 10, {"sila": 3, "pancerz": 1})):
        st = LS.rozdziel(D, D["rozklady"][k], LS.pula(D, L))
        for s, v in extra.items():
            st[s] += v
        P["opis"].append({"klasa": k, "poziom": L, "st": st, "wynik": LS.opis_bohatera(D, k, L, st)})
    P["nowe"] = []
    cel1 = LS.rozdziel(D, D["rozklady"]["mag"], LS.pula(D, 1))
    cel2 = LS.rozdziel(D, D["rozklady"]["mag"], LS.pula(D, 2))
    celw = LS.rozdziel(D, D["rozklady"]["wojownik"], LS.pula(D, 2))
    wytr = {s: 0 for s in D["statystyki"]}
    wytr["sila"] = 4
    obecne = {"sila": 20, "kondycja": 16, "inteligencja": 18, "zrecznosc": 12, "szczescie": 7, "pancerz": 57}
    po = {s: cel1[s] + wytr[s] for s in D["statystyki"]}
    po_plus = dict(po)
    po_plus["szczescie"] += 2
    for obc, baza, cel in ((obecne, None, cel1), (po, cel1, cel2), (po_plus, cel1, cel2), (po_plus, cel2, celw)):
        P["nowe"].append({"obecne": obc, "baza": nil(baza), "cel": cel, "wytrenowane": wytr,
                          "wynik": LS.nowe_statystyki(D, obc, baza, cel, wytr)})
    P["lup"] = []
    dobry = {"zloto": 21, "doswiadczenie": 12, "tokeny_krainy": 1, "gemy": 0, "shard_ewolucji": 0, "kraina": "las"}
    zle = [dict(dobry, zloto=-1), dict(dobry, doswiadczenie=2.5), dict(dobry, gemy=1001), dict(dobry, kraina="la s"),
           dict(dobry, kraina="x" * 25), dict(dobry, tokeny_krainy="1"), dict(dobry, kraina="")]
    for lup in [dobry] + zle:
        w, powod = LS.czysty_lup(D, lup)
        P["lup"].append({"lup": lup, "wynik": nil(w), "powod": powod})
    P["przyrost"] = []
    for info in ({"statystyka": "sila", "atrybut": "Strength", "przyrost": 2}, {"atrybut": "Armor", "przyrost": 1},
                 {"statystyka": "zrecznosc", "przyrost": 3}, {"atrybut": "Mana", "przyrost": 1},
                 {"atrybut": "Luck", "przyrost": 0}, {"atrybut": "Luck", "przyrost": 1.5}, {"atrybut": "Luck", "przyrost": 101}):
        w, powod = LS.czysty_przyrost(D, info)
        P["przyrost"].append({"info": info, "wynik": nil(list(w) if w else None), "powod": powod})
    P["poziom_z"] = [{"v": v, "wynik": LS.poziom_z(D, v)} for v in (1, 0, -3, 2.7, 5, 999, 1000, 1e9)]
    P["statystyka_z"] = [{"v": v, "wynik": nil(LS.statystyka_z(D, v))} for v in (0, -2, 7.9, 57, 9999, 12000)]
    P["rozklad"] = []
    for stats in ([26, 30, 12, 8, 10, 14], [27, 27, 10, 14, 13, 9], [24, 22, 24, 10, 10, 10], [26, 30, 12, 8, 10],
                  [26, 30, 12, 8, 10, 15], [26, 30, 12, 8, -10, 34]):
        w, powod = LS.rozklad_z_class_data(D, stats)
        P["rozklad"].append({"stats": stats, "wynik": nil(w), "powod": powod})
    # wydatki i pety (17.11.2026, swiat/pety_proba)
    P["wydatek"] = []
    dobry_w = {"ile": 300, "zrodlo": D["wydatki"]["zrodla"][0], "cel": "jajko_lesne"}
    for info in (dobry_w, dict(dobry_w, zrodlo="KowalProba", cel="ulepszenie"), dict(dobry_w, zrodlo="KowalProba",
                                                                                      cel="zakup_przedmiotu"), dict(dobry_w, ile=0), dict(dobry_w, ile=-5), dict(dobry_w, ile=2.5),
                 dict(dobry_w, ile=D["wydatki"]["kwota_maks"] + 1), dict(dobry_w, ile="300"), dict(dobry_w, zrodlo="Haker"),
                 dict(dobry_w, cel=""), dict(dobry_w, cel="jajko lesne"), dict(dobry_w, cel="x" * 25)):
        w, powod = LS.czysty_wydatek(D, info)
        P["wydatek"].append({"info": info, "wynik": nil(w), "powod": powod})
    P["przychod"] = []
    dobry_p = {"ile": 3, "zrodlo": D["przychody"]["zrodla"][0], "cel": "zagroda"}
    for info in (dobry_p, dict(dobry_p, ile=1), dict(dobry_p, ile=0), dict(dobry_p, ile=-2), dict(dobry_p, ile=1.5),
                 dict(dobry_p, ile=D["przychody"]["kwota_maks"]), dict(dobry_p, ile=D["przychody"]["kwota_maks"] + 1),
                 dict(dobry_p, ile="3"), dict(dobry_p, zrodlo="KowalProba"), dict(dobry_p, zrodlo=None),
                 dict(dobry_p, cel="zagroda petow"), dict(dobry_p, cel=None), "x"):
        w, powod = LS.czysty_przychod(D, info)
        P["przychod"].append({"info": info, "wynik": nil(w), "powod": powod})
    # sprzedaż petów (26.11.2026, Pety "sprzedaj"): kopie i Rybki jednym wywołaniem
    P["sprzedaz"] = []
    dobry_s = {"pety": {"zoledziak": 2, "ognik": 1}, "ile": 373, "zrodlo": D["przychody"]["zrodla"][0],
               "cel": "sprzedaz_petow"}
    for info in (dobry_s, dict(dobry_s, pety={}), dict(dobry_s, pety={"zly pet": 1}), dict(dobry_s, pety={"ognik": 0}),
                 dict(dobry_s, pety={"ognik": 1.5}), dict(dobry_s, pety=["ognik"]), dict(dobry_s, ile=0),
                 dict(dobry_s, ile=D["przychody"]["kwota_maks"] + 1), dict(dobry_s, zrodlo="KowalProba"),
                 dict(dobry_s, cel="sprzedaz petow"), "x"):
        w, powod = LS.czysta_sprzedaz(D, info)
        P["sprzedaz"].append({"info": info, "wynik": nil(w), "powod": powod})
    # bon poradnika (14.12.2026, swiat/poradnik): jedna darmowa akcja
    P["bon"] = []
    dobry_b = {"zrodlo": "Kuznia", "cel": "wykucie", "s": 1200}
    for info in (dobry_b, dict(dobry_b, zrodlo="PetyProba", cel="jajko_lesne"), dict(dobry_b, zrodlo="Haker"),
                 dict(dobry_b, cel="wy kucie"), dict(dobry_b, s=0), dict(dobry_b, s=2.5), dict(dobry_b, s=D["bony"]["maks_s"] + 1),
                 dict(dobry_b, s="60"), {"zrodlo": "Kuznia", "cel": "zaklecie"}, "x",
                 dict(dobry_b, zrodlo="Bizuteria", cel="sakwa", maks=120), dict(dobry_b, maks=0), dict(dobry_b, maks=1.5)):
        w, powod = LS.czysty_bon(D, info)
        P["bon"].append({"info": info, "wynik": nil(w), "powod": powod})
    P["bon_pasuje"] = []
    bon = {"zrodlo": "Kuznia", "cel": "wykucie", "wazny_do": 1000}
    for b, w_, teraz in ((bon, {"zrodlo": "Kuznia", "cel": "wykucie", "ile": 50}, 999),
                         (bon, {"zrodlo": "Kuznia", "cel": "wykucie", "ile": 50}, 1000),
                         (bon, {"zrodlo": "Kuznia", "cel": "wykucie", "ile": 50}, 1001),
                         (bon, {"zrodlo": "Kuznia", "cel": "zaklecie", "ile": 50}, 10),
                         (bon, {"zrodlo": "PetyProba", "cel": "wykucie", "ile": 50}, 10),
                         (dict(bon, wazny_do="1000"), {"zrodlo": "Kuznia", "cel": "wykucie", "ile": 50}, 10),
                         (dict(bon, maks=120), {"zrodlo": "Kuznia", "cel": "wykucie", "ile": 120}, 10),
                         (dict(bon, maks=120), {"zrodlo": "Kuznia", "cel": "wykucie", "ile": 1080}, 10)):
        P["bon_pasuje"].append({"bon": b, "wydatek": w_, "teraz": teraz, "wynik": LS.bon_pasuje(b, w_, teraz)})
    P["wydaj"] = [{"zloto": z, "ile": i, "wynik": list(LS.wydaj(D, z, i))}
                  for z, i in ((500, 300), (300, 300), (299, 300), (0, 300), (-40, 10), (12.7, 12), (None, 5), ("9", 5))]
    P["premia"] = []
    for pr in ({"zloto": 0.05, "doswiadczenie": 0}, {"zloto": 0.2, "doswiadczenie": 0.2}, {"doswiadczenie": 0.08}, None,
               {"zloto": -0.1}, {"zloto": D["pety"]["premia_maks"] + 0.01}, {"zloto": "0.1"}, "x"):
        w, powod = LS.czysta_premia(D, pr)
        P["premia"].append({"premia": nil(pr), "wynik": nil(w), "powod": powod})
    P["premia_lupu"] = []
    for lz, lx, pz, px in ((21, 12, 0.05, 0), (9, 30, 0.05, 0.08), (10, 10, 0.05, 0.05), (0, 3, 0.2, 0.2),
                           (180, 95, 0.2, 0.2), (7, 4, 0, 0)):
        lup = dict(dobry, zloto=lz, doswiadczenie=lx)
        P["premia_lupu"].append({"lup": lup, "premia": {"zloto": pz, "doswiadczenie": px},
                                 "wynik": LS.premia_lupu(D, lup, {"zloto": pz, "doswiadczenie": px})})
    # kara za przegraną (17.11.2026, propozycja D-098): zero Złota, mało, dużo (limit), wyłącznik, złe dane
    P["kara"] = []
    for z, poziom, procent in ((0, 1, 0.05), (19, 1, 0.05), (20, 1, 0.05), (300, 3, 0.05), (299, 9, 0.1),
                               (100000, 1, 0.05), (100000, 11, 0.05), (2000, 8, 0.05), (500, 1, 0), (500, 1, None),
                               (500, 1, -0.1), (500, 1, 1.5), (None, 4, 0.05), (-30, 4, 0.05), (12.9, 2, 0.5),
                               (500, 0, 0.05), (500, 2.7, 0.05), (10 ** 6, 999, 0.05), (777, 5, "0.05")):
        P["kara"].append({"zloto": nil(z), "poziom": poziom, "procent": nil(procent),
                          "wynik": LS.kara_przegranej(D, z, poziom, procent)})
    # modyfikatory bohatera i dane pakietów (18.11.2026)
    P["mod"] = []
    for mod in ({"statystyki": {"Strength": 5, "Luck": -2}, "procent": {"Strength": 0.1}, "lup": {"zloto": 0.05},
                 "bron": 3, "pancerz": 2.5, "tarcza": 0.05, "pasywki": ["furia", "luk_wiatru", "furia"]},
                {}, {"lup": {"zloto": 0.6}}, {"statystyki": {"Mana": 1}}, {"statystyki": {"Strength": 1.5}},
                {"procent": {"Luck": -0.1}}, {"bron": 5000}, {"pasywki": ["wskrzeszenie"]}, {"pasywki": ["nie_ma"]},
                {"pasywki": ["a", "b", "c", "d", "e", "f", "g"]}, {"cos": 1}, {"statystyki": {"Armor": 0}},
                {"zaklecie": "podpalenie"}, {"zaklecie": "lod"}, {"zaklecie": 5},
                # Karol 21.12 (zadanie: premie ⚙ biżuterii w walce): surowe modyfikatory silnika (pole premie)
                {"premie": {"podpalenie_kryt": 1, "leczenie_prog": 0.2, "leczenie": 0.25, "mana_startowa": 100,
                            "cios": 0.08}, "statystyki": {"Dexterity": 12}},
                {"premie": {"nie_ma": 1}}, {"premie": {"leczenie_prog": 0.9}}, {"premie": 5}, {"premie": {"krytyk": 0}},
                {"premie": {"unik": "0.1"}}, {"premie": {"podpalenie_kryt": -0.5}}, {"premie": {"mana_startowa": 101}}):
        w, powod = LS.czysty_modyfikator(D, mod)
        P["mod"].append({"mod": mod, "wynik": nil(w), "powod": powod})
    m1 = LS.czysty_modyfikator(D, {"statystyki": {"Strength": 5}, "procent": {"Strength": 0.1, "Armor": 0.9},
                                   "lup": {"zloto": 0.3}, "bron": 4, "pasywki": ["furia", "seria"]})[0]
    m2 = LS.czysty_modyfikator(D, {"statystyki": {"Strength": 3, "Luck": 2}, "procent": {"Armor": 0.9},
                                   "lup": {"zloto": 0.5, "doswiadczenie": 0.1}, "pancerz": 6, "tarcza": 0.3,
                                   "pasywki": ["seria", "mur_tarczy", "kolos"]})[0]
    m3 = LS.czysty_modyfikator(D, {"procent": {"Armor": 1}, "tarcza": 0.4, "bron": -1000, "zaklecie": "trucizna"})[0]
    m4 = LS.czysty_modyfikator(D, {"zaklecie": "podpalenie", "lup": {"doswiadczenie": 0.05}})[0]
    # Karol 21.12 (zadanie: premie ⚙ biżuterii w walce): biżuteria z premiami silnika (Oko Sfinksa, Pierścień Kociej
    # Fortuny, Ankh) — suma z pasywkami (furia, seria) i przycięcie do granic silnika
    m5 = LS.czysty_modyfikator(D, {"premie": {"podpalenie_kryt": 1, "krytyk": 0.06}, "statystyki": {"Dexterity": 30}})[0]
    m6 = LS.czysty_modyfikator(D, {"premie": {"krytyk": 0.48, "unik": 0.08, "leczenie_prog": 0.2, "leczenie": 0.25},
                                   "pasywki": ["furia", "seria"]})[0]
    # D-272 (14.12.2026): mnożnik sprzętu dla wpisów kowala i kuźni
    P["sprzet"] = []
    for zrodlo, mod in (("kowal", {"bron": 5, "pancerz": 3, "tarcza": 0.02, "statystyki": {"Constitution": 2, "Strength": 1}}),
                        ("kuznia", {"bron": 3.7, "statystyki": {"Strength": 3}, "mnoznik_broni": 1.1, "rozrzut_broni": 0.03}),
                        ("kuznia", {"pancerz": 1.25, "procent": {"Luck": 0.1}, "pasywki": ["seria"]}),
                        ("rasa", {"statystyki": {"Dexterity": 1}}), ("pety", {"lup": {"zloto": 0.2}}),
                        ("szczescie_poczatkujacego", {"procent": {"Luck": 1.75}}), ("kowal", {}),
                        ("kowal", {"statystyki": {"Luck": -1}, "bron": -2})):
        P["sprzet"].append({"zrodlo": zrodlo, "mod": mod, "wynik": LS.sprzet_ze_skala(D, zrodlo, mod)})
    P["zloz"], P["opis_mod"] = [], []
    for lista in ([], [m1], [m1, m2], [m2, m1, m3], [m4, m3], [m3, m4], [m5], [m5, m6], [m6, m1, m5]):
        zl = LS.zloz_modyfikatory(D, lista)
        P["zloz"].append({"mody": lista, "wynik": zl})
        for k, L in (("wojownik", 1), ("zwiadowca", 5), ("mag", 10)):
            st = LS.rozdziel(D, D["rozklady"][k], LS.pula(D, L))
            opis = LS.opis_bohatera(D, k, L, st)
            P["opis_mod"].append({"opis": opis, "z": zl, "wynik": LS.opis_z_modyfikatorami(D, opis, zl)})
    P["dane_pakietu"] = []
    for v in ({"poziom": 3, "przedmioty": [{"id": "miecz", "plus": 2}, {"id": "tarcza", "plus": 0}], "ok": True},
              [1, 2, "trzy"], {}, "napis", 5, {"x": "y" * 201}, {"a": {"b": {"c": {"d": {"e": {"f": {"g": {"h": 1}}}}}}}},
              {"a": {"b": {"c": {"d": {"e": {"f": {"g": {"h": {"i": 1}}}}}}}}}, {"tak": True, "n": -3.5}):
        w, powod = LS.czyste_dane_pakietu(D, v)
        P["dane_pakietu"].append({"v": v, "wynik": nil(w), "powod": powod})
    # zapis postępu (18.11.2026): migracja, sprawdzanie profilu, kopia do zapisu
    stary1 = {"klasa": "mag", "poziom": 7, "xp": 12, "zloto": 340, "gemy": 5, "tokeny": {"las": 3}, "shardy": 0,
              "wytrenowane": {s: (2 if s == "sila" else 0) for s in D["statystyki"]}, "walki": {"wygrane": 9, "przegrane": 2},
              "awanse": 6, "baza": {"klasa": "mag"}}
    stary2 = dict(stary1, wersja=2, pety={"kopie": {"zoledziak": 1}, "aktywny": "zoledziak",
                                          "premia": {"zloto": 0.05, "doswiadczenie": 0}}, wydatki={"jajko_lesne": 1})
    stary3 = dict(stary2, wersja=3, pakiety={"kowal": {"plus": 2}})
    P["migruj"] = []
    for dane_ in (None, "x", 7, stary1, stary2, stary3, dict(stary3, wersja=99), dict(stary3, wersja="3"),
                  dict(stary3, wersja=4, punkty={"pula": 3, "rozdane": {s: 1 for s in D["statystyki"]}, "poziom": 7},
                       straznicy={"straznik_lasu": True}, idKlasy="Mage", atrybuty={"PokonalStraznikaLasu": True}),
                  dict(stary3, wersja=4, idKlasy="Scout", idRasy="Elf")):  # 27.11: rasa w zapisie
        w, powod = LS.migruj_profil(D, dane_)
        P["migruj"].append({"dane": nil(dane_), "wynik": nil(w), "powod": powod})
    dobry = LS.migruj_profil(D, stary3)[0]
    P["czysty_profil"] = []
    for prof in (dobry, dict(dobry, poziom=0), dict(dobry, poziom=2.5), dict(dobry, zloto=-1), dict(dobry, klasa="lucznik"),
                 dict(dobry, idKlasy="Rogue"), dict(dobry, xp="5"), dict(dobry, tokeny={"las": 1.5}),
                 dict(dobry, idRasy="Elf"), dict(dobry, idRasy="Robot"), dict(dobry, idRasy=5),  # 27.11: rasa
                 dict(dobry, atrybuty={"Haker": True}), dict(dobry, atrybuty={"StrojProba_mag": "a,b"}),
                 dict(dobry, straznicy={"straznik_lasu": 1}), dict(dobry, wersja=3),
                 dict(dobry, punkty={"pula": -1, "rozdane": {}, "poziom": 1}), dict(dobry, wytrenowane={"sila": 1}),
                 dict(dobry, pety={"kopie": {"a": 1}, "premia": {"zloto": 0.9}}), dict(dobry, pakiety={"k": {"x": "y" * 201}})):
        w, powod = LS.czysty_profil(D, prof)
        P["czysty_profil"].append({"p": prof, "wynik": nil(w), "powod": powod})
    P["do_zapisu"] = [{"p": prof, "wynik": LS.profil_do_zapisu(D, prof)}
                      for prof in (dict(dobry, oczekujace=[1], baza={"klasa": "mag"}), LS.nowy_profil(D),
                                   dict(dobry, idKlasy="Mage", idRasy="DarkElf"))]  # 27.11: rasa idzie do zapisu
    # Gemy za strażnika (18.11.2026, D-099)
    P["straznik"] = [{"gatunek": nil(g), "wynik": LS.czy_straznik(D, g)}
                     for g in ("straznik_lasu", "straznik_topieli", "lesny_slime", "straznik", "", None, 7, "xstraznik_lasu")]
    # punkty statystyk do rozdania (18.11.2026)
    P["pula_sama"] = [{"poziom": L, "wl": wl, "wynik": LS.pula_sama(D, L, wl)} for L in (1, 2, 5, 11, 999) for wl in (True, False)]
    P["zmiana"] = []
    for znana, nowa, pula in ((20, 21, 5), (20, 21, 0), (20, 25, 5), (20, 26, 5), (20, 19, 5), (20, 20, 0), (20, None, 3),
                              (None, 3, 5), (20, 22.7, 5), (20, 21, -1), (20, 21, None), (9999, 10000, 5)):
        P["zmiana"].append({"znana": nil(znana), "nowa": nil(nowa), "pula": nil(pula),
                            "wynik": list(LS.zmiana_statystyki(D, znana, nowa, pula))})
    return P


def dane_z_przypadkami():
    D = podstawa()
    D["przypadki"] = przypadki(D)
    bez = {k: v for k, v in D.items() if k != "skrot"}
    D["skrot"] = hashlib.sha1(json.dumps(bez, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:12]
    return None, D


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


def luau_tekst(D):
    naglowek = ("--[[\n\tDaneStanu — WYGENEROWANE przez swiat/stan_gracza/dane.py z tools/walka/wzorcowe.py, tools/walka/tempo.py\n"
                "\ti src/server/Walka/Statystyki.luau. NIE EDYTUJ RĘCZNIE: zmień źródło i uruchom\n"
                "\tpython -B swiat/stan_gracza/dane.py (testy i zbuduj.py --sucho pilnują aktualności).\n"
                "\tLiczby to propozycja (krzywa doświadczenia, pula, sloty) — lista „przyjęte, do zmiany” w README pakietu.\n]]\n")
    return (naglowek + 'if not game:GetService("RunService"):IsStudio() then\n\treturn {}\nend\n\nreturn '
            + _luau(D) + "\n")


def zapisz(folder):
    _, D = dane_z_przypadkami()
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, PLIK_LUAU), "w", encoding="utf-8", newline="\n") as f:
        f.write(luau_tekst(D))
    return D


def aktualny():
    _, D = dane_z_przypadkami()
    sciezka = os.path.join(ZRODLA, PLIK_LUAU)
    if not os.path.isfile(sciezka):
        return False, D
    with open(sciezka, encoding="utf-8") as f:
        return f.read() == luau_tekst(D), D


def main(argv):
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    try:
        if "--sprawdz" in argv:
            ok, D = aktualny()
            print("DaneStanu.luau: %s (skrót %s, przypadków: %d)" % ("aktualny" if ok else "NIEAKTUALNY", D["skrot"],
                                                                     sum(len(v) for v in D["przypadki"].values())))
            return 0 if ok else 1
        D = zapisz(ZRODLA)
        print("zapisano swiat/stan_gracza/zrodla/%s (skrót %s)" % (PLIK_LUAU, D["skrot"]))
        return 0
    except BladDanych as e:
        print("BŁĄD DANYCH: %s" % e)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
