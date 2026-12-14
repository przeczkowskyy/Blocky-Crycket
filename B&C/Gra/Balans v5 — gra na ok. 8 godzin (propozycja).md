---
status: propozycja
tags: [gra, balans, tempo, przedmioty, kuznia, pety, drzewko, monetyzacja, ekonomia]
źródło: "Zlecenie Karola z 10.12.2026 (czat): balans broni i rzadkości, czas gry ok. 8 godzin, bloki drzewka za Diamenty, dochód petów, wycena płatnych pakietów, ocena auto-walki. Liczby dobrał i policzył agent Karola 10.12.2026 — do zmiany po próbie z graczami."
---
# Balans v5 — gra na ok. 8 godzin (propozycja)

> [!info] Co to jest
> Propozycja liczb dla całej gry: tempo, poziomy, siła przedmiotów, rzadkości i oceny, kuźnia, drzewko za Diamenty, pety, płatne pakiety i auto-walka. **Nic tu nie jest decyzją.** Wszystko policzył model `swiat/przejscie_gry/balans_v5.py` (ten sam silnik walki co w grze, do tego kuźnia, oceny, pety, drzewko i pakiety); wyniki w `swiat/przejscie_gry/balans_v5.json`. Spis dzisiejszych liczb gry: `swiat/przejscie_gry/STAN_GRY_1012.md`. Pytania do ludzi: 206–209 w [[Pytania otwarte]] oraz dopiski pod pytaniami 127, 185 i 202.

## Stan wdrożenia — etap 1 w grze (10.12.2026 wieczór)
> [!info] Wdrożone na zlecenie Karola („gra na dobre 8 godzin”)
> Liczby dalej są propozycją. Powrót do poprzednich to kilka liczb w plikach (lista na końcu tego rozdziału).

- **Co weszło do gry:** wolniejszy awans, potwory Bagna na poziomach 10–25 i Dżungli 26–45, więcej doświadczenia z ich potworów, mocniejsza zagroda petów.
- **Długość w modelu liczonym na plikach gry** (`swiat/przejscie_gry/dlugosc_z_plikow.py`): ok. 6 h 10 min — Las ok. 1 h, Bagno ok. 2 h 05 min, Dżungla ok. 3 h 05 min; ok. 720 walk, z tego ok. 2 h 10 min w mieście. Przed zmianą ten sam model dawał 1 h 20 min. Gracz, który ogląda każdą walkę w zwykłym tempie i nic nie pomija, potrzebuje ok. dwa razy więcej.
- **Krzywa inna niż w rozdziale 2:** `14 × poziom^2,2` zamiast `35 × poziom^1,6`. Przy `35 × poziom^1,6` nowy gracz dostawał 3. poziom dopiero po 7,5 minuty, a 5. po 19 minutach (do tej pory: 3 i 7 minut). Przy `14 × poziom^2,2` 2. poziom jest po dwóch walkach, 3. po ok. 4 minutach, a wydłużają się dopiero dalsze poziomy. Żeby krainy trwały tyle, ile w propozycji, doświadczenie z potworów Bagna jest ×3, a Dżungli ×6 (było ×1 i ×1,25).
- **Bagno zaczyna się od poziomu 10, nie 11:** gracz wchodzi z Lasu na 10. poziomie i pierwsze potwory nie mogą być od razu silniejsze od niego.
- **Pety:** stawki zagrody ×2,5 (pospolity pet z Lasu 135 Rybek na godzinę, legendarny z Dżungli 4 050). Pełna zagroda z petów bieżącej krainy daje ok. 10% tego, co walki w Lesie, i ok. 30% w Bagnie i Dżungli (było 4% i 10–12%). Mnożniki jajek zostają (Bagno ×2,5, Dżungla ×4,5); wersja ×4 i ×8,5 z rozdziału 6 dawała przy tanich jajkach prawie połowę dochodu z walk, więc jej nie wdrożyłem.
- **Jajka:** Las 300 i Bagno 750 zostają — decyzja o stałej cenie jajka mówi, że pierwsze jajko ma wypadać po kilku minutach w krainie. Dżungla 1 700 z tej samej reguły (było 1 350, bo gracz wchodził tam na 18. poziomie, a teraz na ok. 25.). Ceny 1 500 i 4 000 z rozdziału 6 łamałyby tę regułę, więc czekają na decyzję (dopisek pod pytaniem 207).
- **Umiejętności przychodzą później:** drugie miejsce na umiejętność (5. poziom) po ok. 14 minutach zamiast po 7, trzecie (10. poziom) pod koniec Lasu, po ok. godzinie zamiast po 21 minutach. Progów nie ruszałem, bo potwory Lasu są strojone pod bohatera z tyloma umiejętnościami. Jeśli początek okaże się nudny, pierwszy ruch to drugie miejsce już na 3. poziomie.
- **Czego etap 1 nie zmienia:** siły bohatera i przedmiotów, kuźni, ocen, drzewka i sklepu (rozdziały 3–5 i 7).
- **Skutek uboczny:** w modelu graczowi zostaje ok. 124 tys. Rybek (z ok. 198 tys. zdobytych, w tym ok. 16 tys. z zagrody), bo wykucie kosztuje dalej 100 / 250 / 450. Dopóki nie wejdą nowe ceny kuźni i koło ocen (pliki Pawła, pytanie 208), Rybki w Bagnie i Dżungli nie mają na co iść.
- **Powrót:** `tools/walka/tempo.py` (`DOMYSLNE_A`, `DOMYSLNE_B`), `POZIOMY_STREF` i `POZIOM_STRAZNIKA` w `swiat/bagno_pas_gra/generuj_dane.py` i `swiat/dzungla_pas_gra/generuj_dane.py`, `MNOZNIK_DOSWIADCZENIA` w obu `przeciwnicy.py`, `stawki_s` i cena jajka Dżungli w `swiat/pety_proba/ustawienia.json`. Poprzednie wartości stoją w komentarzach obok.
- **Próby:** stan gracza 13 punktów bez błędów; Bagno 20 i Dżungla 24 bez błędów (strażnicy na 25. i 45. poziomie pokonani, bramy otwarte; po jednym pomiarze klatki bez oceny); jajko Dżungli 12 bez błędów (cena 1 700 w grze); zagroda 15 bez błędów, w tym Rybki +10 w 22 s przy oczekiwanych 4–12, a jeden stary krok (Z11) nie przechodzi. Pierwszy przebieg Bagna i Dżungli zatrzymał się na strażnikach przez poziom bohatera próby (punkt niżej).

### Poprawka do rozdziału 3 — ile naprawdę dają dzisiejsze przedmioty
Policzone z prawdziwych katalogów (pula kuźni, 279 przedmiotów, rzadkość Common, bez losowania). W nawiasach: ile to jest względem tego, co bohater dostaje z samego poziomu.

| Komplet | Broń | Pancerz | Statystyki |
|---|---|---|---|
| Las, poziom 10 | 3 (6%) | 5–9 (28–50%) | 18–24 (15–20%) |
| Bagno, poziom 11 | 4 (8%) | 10–12 (51–62%) | 24–37 (18–28%) |
| Dżungla, poziom 21 | 7 (8%) | 15–18 (43–52%) | 37–56 (16–24%) |

- **Zbroje Bagna i Dżungli (katalog Pawła) są dużo mocniejsze, niż zakładał model:** pancerz ok. 0,9 × poziom i statystyki ok. 2,2 × poziom, a model przyjmował 0,25 i 1,0. Pancerz z przedmiotów już dziś jest tam, gdzie chciała go propozycja.
- **Słaba jest tylko broń:** +1 do +10, gdy sam poziom daje 12 do 128.
- **Etap 2 (w grze od 11.12.2026, liczby robocze):** broń z katalogu Karola pięć razy mocniejsza, obrażenia z samego poziomu `8 + 2 × poziom`, pancerz z samego poziomu `3 + 0,75 × poziom`. Katalogi zbroi Pawła bez zmian. Punkty statystyk (5 do rozdania i 5 samo za poziom) zostają, bo to osobna decyzja. Tabela wyżej pokazuje stan sprzed tej zmiany; wynik i skutki w rozdziale „Etap 2 w grze”.
- **Uwaga o ulepszaniu (z czytania kodu, bez próby w grze):** serwer kuźni na `main` przyjmuje dalej mnożniki ×2–×16 z utratą przedmiotu, a okno wysyła już statystykę i ocenę F–SSS. To praca Pawła w toku; zapisuję tylko, że wydawanie Rybek na ulepszenia od niej zależy.

### Oceny z kuźni w rachunku (11.12.2026, po decyzji Pawła D-269)
Model długości gry czyta teraz oceny prosto z ustawień kuźni: mnożniki statystyk, mnożnik całych obrażeń broni, losowy rozrzut broni, szanse przy wykuciu, koło zaczynające od F i cenę rolki według krainy przedmiotu. Po 18 graczy na wariant (6 na klasę), mediana. To symulacja, nie pomiar na graczach.

| Wariant | Cała gra | Las | Bagno | Dżungla | Walki (przegrane) | Rolek koła | Rybki na koło | Rybek zostaje |
|---|---|---|---|---|---|---|---|---|
| Bez ocen (stan z 10.12) | 372 min | 61 | 125 | 185 | 717 (130) | 0 | 0 | 124 tys. |
| Oceny, gracz nie kręci kołem | 339 min | 51 | 112 | 171 | 670 (93) | 0 | 0 | 131 tys. |
| Oceny, koło do S (typowy gracz) | 368 min | 54 | 119 | 185 | 676 (103) | 280 | 12 tys. | 123 tys. |
| Oceny, koło do SSS | 400 min | 53 | 132 | 207 | 650 (80) | 1 324 | 69 tys. | 77 tys. |
| Etap 2 + oceny, koło do S | 366 min | 57 | 125 | 177 | 670 (110) | 392 | 16 tys. | 114 tys. |
| Etap 2 + oceny, koło do SSS | 420 min | 57 | 139 | 215 | 656 (88) | 1 662 | 99 tys. | 36 tys. |

- **Długość gry się nie zmienia:** typowy gracz kończy w 368 minut zamiast 372. Mocniejsza broń skraca walki (o ok. 9%, gdy gracz koła nie rusza), a kręcenie kołem dokłada czas w mieście. Poziomów potworów i krzywej doświadczenia nie trzeba stroić.
- **Ocena broni waży dziś około dziesięć razy więcej niż sama broń.** Na 40. poziomie obrażenia z samego poziomu to 168, a najlepsza broń Dżungli dokłada 9. Ocena SSS mnoży całość ×1,5.

| Broń u kota na 40. poziomie | Obrażenia broni dziś | Po etapie 2 |
|---|---|---|
| Las (poziom 10), Common, ocena SSS | 261 | 177 |
| Dżungla (poziom 28), Common, ocena F | 177 | 133 |
| Dżungla (poziom 28), Common, ocena C | 197 | 156 |
| Dżungla (poziom 28), Legendary, ocena F | 186 | 178 |
| Dżungla (poziom 28), Common, ocena SS | 258 | 237 |

- **Skutek: stara broń zostaje na całą grę.** Gdy gracz kręci do SSS, 13 z 18 kończy Bagno z bronią z Lasu, a 11 z 18 kończy Dżunglę z bronią z wcześniejszej krainy. Dochodzi cena: rolka broni z Lasu kosztuje 15 Rybek (do SSS średnio ok. 2,5 tys.), broni z Dżungli 75 (ok. 12,5 tys.), więc najtaniej jest podkręcić starą. Rzadkość broni prawie nie zmienia obrażeń: Legendary z oceną F bije słabiej niż Common z oceną C.
- **Etap 2 to naprawia:** przy kole do S każdy z 18 graczy kończy krainę z bronią z tej krainy, przy kole do SSS 14 z 18 kończy tak Dżunglę. Długość gry zostaje (366 minut).
- **Koło jako wydatek Rybek:** typowy gracz zostawia na nim 6% zarobku, łowca SSS 35% (ok. 1 300 rolek, czyli ponad godzinę kręcenia przy 3 sekundach na rolkę). Typowemu graczowi nadal zostaje ok. 120 tys. Rybek, więc droższe wykucie z pytania 208 jest dalej potrzebne.
- **Uproszczenia modelu:** przedmiot ma jedną ocenę na wszystkie statystyki (średnio wychodzi to samo), zbroja to trzy statystyki do przekręcenia, gracz kręci najpierw to, co najtańsze, i wykuwa broń od nowa, gdy ta zostaje ponad dwa poziomy w tyle.
- Narzędzie: `python -B swiat/przejscie_gry/dlugosc_z_plikow.py 6 --kolo S` (także `--kolo F`, `--kolo SSS`, `--bez-ocen`; wiersze „Etap 2” policzone 11.12 rano na przybliżonej premii broni, dokładne liczby w następnym rozdziale).

### Etap 2 w grze (11.12.2026)
Karol 11.12: „tak, leć dalej”. Kierunek zatwierdza decyzja o przedmiotach z 6.12 (mocniejszy wzrost z poziomem, D-242). Same liczby są robocze: całość cofa jeden mnożnik i dwa wzory.

- **Co się zmieniło:** bohater dostaje z samego poziomu połowę dawnego przyrostu broni i pancerza, resztę dają przedmioty. Postać wzorcowa, pod którą strojone są potwory, zostaje taka sama, więc potworów, krzywej doświadczenia i tabel balansu nie ruszałem.
- **Broń:** premie w katalogu ×5: pula krain +5 do +45, legendy +35 i +50, Unique +60, broń startowa +5. Tarcze bez zmian.
- **Broń to teraz ok. jedna trzecia ciosu** (było 5–6%):

| Kot ze zwykłą bronią swojej krainy, ocena F | Cios przed zmianą | Cios po zmianie | Bez broni po zmianie |
|---|---|---|---|
| 10. poziom (Las) | 51, w tym broń 3 | 43, w tym broń 15 | 28 |
| 20. poziom (Bagno) | 94, w tym broń 6 | 78, w tym broń 30 | 48 |
| 40. poziom (Dżungla) | 177, w tym broń 9 | 133, w tym broń 45 | 88 |

- **Kot z najsłabszą bronią bije o 10–25% słabiej niż przed zmianą, bez broni o połowę słabiej.** Ocena z kuźni mnoży cały cios (średnio ×1,11, S ×1,31), więc z oceną S kot wraca do dawnej siły.

| Wariant (18 graczy, mediana) | Cała gra | Las | Bagno | Dżungla | Walki (przegrane) | Rolek koła | Rybki na koło | Rybek zostaje |
|---|---|---|---|---|---|---|---|---|
| Przed etapem 2, koło do S | 363 min | 49 | 122 | 184 | 657 (94) | 333 | 15 tys. | 116 tys. |
| Etap 2, gracz nie kręci kołem | 365 min | 66 | 116 | 182 | 701 (106) | 0 | 0 | 132 tys. |
| Etap 2, koło do S (typowy gracz) | 376 min | 65 | 128 | 187 | 683 (104) | 440 | 18 tys. | 116 tys. |
| Etap 2, koło do SSS | 422 min | 59 | 145 | 223 | 670 (102) | 1 525 | 86 tys. | 45 tys. |

- **Długość gry:** 376 minut zamiast 363. Najbardziej wydłuża się Las (65 minut zamiast 49): początkujący gracz częściej wraca do kuźni i stacza więcej walk. W Bagnie przybywa przegranych (54 na 220 walk zamiast 40 na 214).
- **Nowa broń znów się opłaca:** przy kole do S każdy z 18 graczy kończy krainę z bronią z tej krainy (przed zmianą 4 kończyło Bagno z bronią z Lasu, a 3 Dżunglę z bronią z Bagna). Przy kole do SSS dalej 5 z 18 kończy Bagno z bronią z Lasu, a 4 Dżunglę z bronią z Bagna.
- **Stare wykute bronie zostają przy małych liczbach.** Egzemplarz pamięta wartości z chwili wykucia, więc kot z dawną bronią bije o ok. 40–45% słabiej niż przed zmianą, dopóki nie wykuje nowej. Przeliczenie starych egzemplarzy to kod kuźni Pawła (dopisek pod pytaniem 208).
- **Katalog kończy się na 30. poziomie przedmiotu, a Dżungla sięga 45.** W górnej połowie Dżungli gracz nie wykuje już mocniejszej zwykłej broni; siłę dają mu oceny i rzadkość. Model to uwzględnia (losuje poziomy przedmiotów z katalogu). Przesunięcie poziomów przedmiotów pod nowe zakresy krain dotyczy też zbroi Pawła, więc jest w tym samym dopisku.
- **Sprawdzone:** testy pakietów bez nowych błędów (walka 73, stan gracza 61, zapis 30, kuźnia 17, kowal 39, sklep 28, stroje 31, pety 56, Las, Bagno, Dżungla, bohater w świecie). Próby w Play: stan gracza 14 punktów bez błędów; kuźnia 13 z 13, w tym walka z wykutą bronią na 47. poziomie — cios 129,92, czyli (102 z poziomu + 10 z broni) × 1,16 za ocenę B; kowal: zestaw startowy daje na 1. poziomie cios 15 (10 z poziomu + 5 z broni), a trzy stare punkty tej próby nie przechodzą tak samo jak 6.12 (dawne okno i ulepszanie zastąpiła kuźnia). Dwie próby miały wpisany stary wzór obrażeń z poziomu — poprawione (kowal, sklep).
- **Powrót:** `MNOZNIK_BRONI` w `swiat/postacie/bronie_klas_sklep.py`, `bron_z_poziomu` i `pancerz_z_poziomu` w `tools/walka/wzorcowe.py`, potem generatory danych (stan gracza, kowal, kuźnia, okno Index).
- Narzędzie: `python -B swiat/przejscie_gry/dlugosc_z_plikow.py 6 --kolo S` (stan sprzed zmiany: `--przed-etapem2`).

### D-272 w grze (14.12.2026) — sprzęt zamiast poziomu
- **Skąd:** Paweł przeszedł grę bez wykucia ani jednego przedmiotu; symulacja na plikach: bez kuźni ok. 15 h (2 500 walk), z kuźnią 5,9 h. Karol (D-272): bez komunikatu i bez progu doświadczenia — sprzęt ma dawać dużo więcej niż poziom, przejście samym poziomem ok. 100 h.
- **Co w grze:** z samego poziomu połowa przyrostu (broń `8 + 1 × poziom`, pancerz `3 + 0,375 × poziom`, punkty statystyk 5 na poziom zamiast 10), a wpisy sprzętu (`kowal`, `kuznia`) — broń, pancerz, statystyki — × 2,5 przy złożeniu bohatera (`swiat/stan_gracza`: `modyfikatory.sprzet`, `LogikaStanu.sprzetZeSkala`). Postać wzorcowa i potwory bez zmian.
- **Symulacja** (`dlugosc_z_plikow.py`, czyta mnożnik z danych stanu): z kuźnią (koło do S) ok. 5,4 h; bez kuźni ok. 127 h (3 z 3 graczy kończy, ok. 19 tys. walk); warianty sprawdzone: poziom ×0,25–0,5 i sprzęt ×1,7–3,0 (poziom ×0,4 + sprzęt ×3: 5,7 h / 183 h).
- **Ryzyko:** gracz, który nie odkryje kuźni, utknie w Lesie (bez kuźni sam Las ok. 10 h) — ratuje go poradnik i wskazówki celu przy kowalu.

## Wynik w skrócie
- **Dziś gra kończy się po 72–93 minutach** (trzy krainy, gracz, który gra sprawnie). Karol chce „z dobre 8 godzin”.
- **Po zmianie główna ścieżka trwa 6 h 25 min – 6 h 50 min**: Las ok. 1 h 15 min, Bagno ok. 2 h 10 min, Dżungla ok. 3 h 15 min. Gracz w modelu nie błądzi i nie czyta opisów, więc prawdziwy gracz dojdzie do ok. 8 godzin (założenie: 15–30% wolniej; do sprawdzenia na testerach).
- **Jak:** 45 poziomów zamiast 30, trzy razy więcej doświadczenia na poziom, połowa siły bohatera z poziomu i połowa z przedmiotów (dziś przedmioty prawie nic nie znaczą), droższe wykuwanie w wyższych krainach.
- **Auto-walka nie jest za mocna, o ile nie pomija walk.** Sama skraca grę o 2–21%, razem z pomijaniem o 55% — tego połączenia nie dajemy.
- **Płatne pakiety:** dzisiejsze razem skracają grę o 27%. 2X GOLD nie skraca jej wcale, paczki Diamentów są nie w skali.

## 1. Tempo — ile trwa gra
Czas głównej ścieżki (od wejścia do pokonania Strażnika Dżungli), średnia z kilku przejść na klasę.

| Wariant | Wojownik | Zwiadowca | Mag | Las / Bagno / Dżungla (min) | Walk | Przegranych | Najdłużej bez awansu |
|---|---:|---:|---:|---|---:|---:|---:|
| Dziś | 89 min | 78 min | 72 min | 27–28 / 25–37 / 20–29 | 109–127 | 20–32% | 6–7 min |
| **v5 do wdrożenia** | **6,8 h** | **6,8 h** | **6,4 h** | 71–84 / 111–143 / 194–198 | ok. 815 | 17–24% | 14–16 min |
| v5 z poziomem przedmiotu równym poziomowi gracza | 6,2 h | 6,3 h | 5,9 h | 61–67 / 109–125 / 175–181 | ok. 770 | 17–23% | 13–14 min |
| v5 na 30 poziomach (dla porównania) | 7,7 h | 7,3 h | 7,0 h | 66–79 / 145–166 / 204–212 | ok. 970 | 19–22% | **28–30 min** |

- **Podział czasu:** ok. 63% walki, 37% miasto (kuźnia, oceny, jajka, zagroda, drzewko). To odpowiada temu, co Karol opisał: w krainie krócej, w mieście czas na ulepszanie.
- **Zdanie agenta o „2 godziny na krainę” (D-114): zgadzam się z poprawką.** Las krótszy (ok. 1 h 15 min), bo to pierwsza sesja i gracz musi szybko zobaczyć drugą krainę; Bagno ok. 2 h, Dżungla ok. 3 h. Razem wychodzi to samo. Zmienię zdanie, jeśli próba z prawdziwymi graczami pokaże, że dwugodzinny Las nie zwiększa odpływu w pierwszej sesji.
- **Dlaczego 45 poziomów, a nie 30:** przy 30 poziomach i ośmiu godzinach gracz czeka na awans nawet pół godziny. Przy 45 najdłuższa przerwa to kwadrans, a zwykle 7–9 minut.

## 2. Poziomy i doświadczenie
| Kraina | Poziomy gracza | Zagrody (poziomy potworów) | Strażnik |
|---|---|---|---:|
| Las | 1–10 | Slime 1–3, Muchomornik 3–5, Wilk 6–8, Troll 8–9 (bez zmian) | 10 |
| Bagno | 11–25 | pierwsza 11–15 (wdrożone: 10–15), druga 15–19, trzecia 19–23, rzadki 23–24 | 25 |
| Dżungla | 26–45 | pierwsza 26–32, druga 32–38, trzecia 38–43, rzadki 43–44 | 45 |

- **Doświadczenie na następny poziom:** `35 × poziom^1,6` (dziś `11,71 × poziom^1,6`). Wdrożone inaczej: `14 × poziom^2,2` — powód w rozdziale „Stan wdrożenia”.
- **Doświadczenie z walk:** Bagno ×1,3, Dżungla ×1,35 względem dzisiejszych wzorów potworów. Wdrożone przy nowej krzywej: Bagno ×3, Dżungla ×6.
- Siła potworów na danym poziomie zostaje jak dziś (wzory `[baza, na poziom]`). Rosną tylko poziomy w Bagnie i Dżungli.

## 3. Siła: poziom kontra przedmioty
**Dziś** cała siła rośnie z poziomem (broń `8 + 4 × poziom`, pancerz `3 + 1,5 × poziom`, 10 punktów statystyk za poziom), a przedmioty mają bazę 1–3, więc rzadkość i ocena nic nie zmieniają. To kłóci się z odpowiedzią Karola na pytanie 182 (bronie mają mieć przedział obrażeń i statystyki rosnące z poziomem postaci, a różnice między rzadkościami mają rosnąć).

**Propozycja: połowa z poziomu, połowa z przedmiotów.**

| Skąd siła | Dziś | v5 |
|---|---|---|
| Obrażenia z poziomu | 8 + 4 × poziom | 8 + 2 × poziom |
| Pancerz z poziomu | 3 + 1,5 × poziom | 3 + 0,75 × poziom |
| Punkty statystyk | 30 + 10 za poziom | 30 + 5 za poziom |
| Broń (wzorzec: Rare, ocena C, poziom = poziom gracza) | 1–3 | 2 × poziom przedmiotu |
| Pancerz z pięciu części razem | 1–3 na część | 0,75 × poziom przedmiotu |
| Statystyki z całego kompletu | pojedyncze punkty | 5 × poziom przedmiotu |

- Gracz w komplecie wzorcowych przedmiotów na swoim poziomie jest dokładnie tak silny jak dzisiejszy bohater, więc **potworów nie trzeba przeliczać**. Kto ma lepsze przedmioty, wygrywa z silniejszymi; kto zaniedba kuźnię, staje.
- **Samo zero punktów za poziom (wariant z pytania 202) nie działa:** gdy cały wzrost przeniosłem do przedmiotów, początek gry był nie do przejścia, bo gracz bez pełnego kompletu przegrywał z pierwszymi potworami. Stąd połowa.
- **Poziom przedmiotu** w wariancie do wdrożenia pochodzi z katalogu, a katalog jest przeliczony na poziomy 1–45 (po 10 progów na krainę). Przedmiot wykuty powyżej poziomu gracza czeka w plecaku.
- **Przedział obrażeń broni:** ±15% wokół wartości (rozrzut 0,85–1,15 już jest w kuźni) — na karcie jako „DMG 34–46”.

### Rzadkości i oceny
| Rzadkość | Dziś | v5 |
|---|---:|---:|
| Common | ×1 | ×1 |
| Rare | ×1,25 | ×1,25 |
| Epic | ×1,5 | ×1,55 |
| Legendary | ×2 | ×2 |
| Unique | ×2 | **×2,6** |

| Ocena | F | D | C | B | A | S | SS | SSS |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Dziś (pytanie 185) | ×1 | ×1,2 | ×1,4 | ×1,7 | ×2 | ×2,5 | ×3 | ×4 |
| v5 | ×1 | ×1,1 | ×1,2 | ×1,3 | ×1,45 | ×1,6 | ×1,8 | ×2 |

- **Unique ma być wyraźnie nad legendą** (Karol: „największy skok przy unikatach”); dziś obie mają ×2.
- **Oceny ściśnięte do ×2**, bo przy ×4 zwykły przedmiot z oceną SSS jest dwa razy mocniejszy od legendy z oceną F i rzadkość przestaje się liczyć. Po zmianie najlepszy przedmiot (Unique SSS) jest 5,2 raza mocniejszy od Common F — dużo, ale do opanowania w balansie Strażników.
- Mnożniki rzadkości i ocen są w `swiat/kuznia/ustawienia.json` (plik Pawła) — nie zmieniam ich sam.

## 4. Kuźnia i Rybki
Przez całą grę gracz zarabia ok. **200 tys. Rybek** i wydaje je tak:

| Na co | Udział | Uwagi |
|---|---:|---|
| Wykuwanie | 67% | ok. 170 wykuć: 115 Common, 31 Rare, 23 Epic, ok. 1 Legendary, Unique poza główną ścieżką |
| Podnoszenie ocen | 14% | typowy gracz dochodzi do oceny S na najważniejszych częściach |
| Jajka | 11% | po 4 na krainę |
| Miejsca w zagrodzie | 3% | |
| Zostaje | 4% | |

| Cena | Dziś (Las / Bagno / Dżungla) | v5 |
|---|---|---|
| Wykucie | 100 / 250 / 450 | 100 / 500 / 1 200 |
| Rolka oceny | 15 / 40 / 75 | 15 / 75 / 180 |
| Jajko | 300 / 750 / 1 350 | 300 / 1 500 / 4 000 |

- Ceny wykucia i rolek są w pliku Pawła — to propozycja dla niego (pytanie 208). Ceny jajek są w pakiecie petów Karola.
- **Legenda wypada raz na przejście** (z liczby wykuć i tabeli szczęścia). To dobry „wielki moment”, ale gracz bez szczęścia może jej nie zobaczyć — warto dodać gwarancję: pierwsza legenda najpóźniej po 60 wykuciach bez niej.

## 5. Drzewko za Diamenty — proponowane bloki
**Diamenty dziś:** gracz zdobywa ok. 520, a całe drzewko kosztuje ponad 6 tysięcy, więc kupi kilka węzłów i koniec. **Propozycja:** 10 na start, 10 za poziom, 100 za Strażnika, 15 za pierwszą wygraną w każdej zagrodzie — razem ok. 900 na przejście. Koszt poziomu węzła `(10 + 5 × głębokość) × (1 + 0,5 × (poziom − 1))` zamiast `(10 + 5 × głębokość) × poziom`. Darmowy gracz kupuje wtedy od jednej czwartej do jednej trzeciej drzewka — musi wybierać, a reszta jest powodem, żeby grać dalej albo kupić Diamenty.

Lista Pawła w `src/shared/SkillTreeData.luau` była podglądowa. Proponuję cztery gałęzie; każdy węzeł ma 5 poziomów, chyba że napisano inaczej.

| Gałąź | Węzeł (nazwa w grze) | Co daje na poziom | Głębokość |
|---|---|---|---:|
| POWER | Power I | wszystkie statystyki +2% | 1 |
| | Power II | wszystkie statystyki +3% | 2 |
| | Power III | wszystkie statystyki +3% | 3 |
| | Skill Slot (1 poziom, dwa razy) | drugie i trzecie miejsce na umiejętność klasy | 2 i 3 |
| FORTUNE | Gold I / Gold II | Rybki z walk +4% / +5% | 1 / 3 |
| | Exp I / Exp II | doświadczenie +4% / +5% | 1 / 3 |
| | Scavenger | składniki z walk +10% | 2 |
| | Forge Luck | +2 do szczęścia każdego wykucia | 2 |
| | Bargain | wykucie i rolki tańsze o 4% | 2 |
| | Treasure | cały łup +3% | 2 |
| TEMPO | Swift Paws | dojście do potwora i karta wyniku szybsze o 5% | 1 |
| | Auto-Fight (1 poziom) | seria 20 walk bez klikania, po pierwszym Strażniku | 2 |
| | Loot Magnet (1 poziom) | łup zbiera się sam, bez klikania karty | 2 |
| PETS | Fish Feast | dochód zagrody +10% | 2 |
| | Lucky Eggs | szansa na rzadszego peta +3% | 2 |
| | Bigger Pen (3 poziomy) | +1 miejsce w zagrodzie | 2 |
| | Long Nap (3 poziomy) | dochód zagrody poza grą: +2 godziny limitu | 3 |

- Czternaście węzłów policzonych w modelu (bez Skill Slot, Auto-Fight, Loot Magnet, Lucky Eggs, Bigger Pen, Long Nap) kosztuje razem 2 560 Diamentów; z resztą ok. 3 000 (plus dzisiejsze węzły petów).
- Dzisiejsze węzły petów Pawła, które już działają (Fast, Double, Triple, Bag), zostają — powyższe dochodzą do nich.
- Plik drzewka jest Pawła: to propozycja (pytanie 208), nie zmiana.

## 6. Pety i zagroda — dochód w czasie
Rybki na godzinę z jednego peta stojącego w zagrodzie:

| Rzadkość peta | Dziś: Las / Bagno / Dżungla | v5: Las / Bagno / Dżungla |
|---|---|---|
| Common | 54 / 135 / 243 | 135 / 540 / 1 148 |
| Uncommon | 90 / 225 / 405 | 225 / 900 / 1 913 |
| Rare | 144 / 360 / 648 | 360 / 1 440 / 3 060 |
| Epic | 234 / 585 / 1 053 | 585 / 2 340 / 4 973 |
| Legendary | 360 / 900 / 1 620 | 900 / 3 600 / 7 650 |

- **Dziś zagroda to drobne** (ok. 4% zarobku). W v5 daje graczowi, który kupuje 4 jajka na krainę, ok. 8% wszystkich Rybek; pełna zagroda z ośmiu petów Dżungli nawet jedną trzecią dochodu z walk (szacunek ze stawek, nie z modelu) — to nagroda dla tych, którzy w pety inwestują.
- **Jajko zwraca się po 1 h 15 min – 2 h** stania peta w zagrodzie.
- **Miejsca w zagrodzie:** 3 na start, potem 4, 5, 6, 7, 8 za 500 / 1 500 / 4 000 / 8 000 / 15 000 Rybek. Dziś jest 5 za darmo, bez ulepszania — tak ustalili Karol i Paweł 2.12 („najwyżej 5 petów”), więc tej zmiany nie wdrażam bez odpowiedzi (dopisek pod pytaniem 127). Na czas gry prawie nie wpływa.
- **Łączenie:** trzy takie same pety dają jednego z gwiazdką, który zarabia ×1,6; dwie gwiazdki ×2,4; trzy ×3,5. Daje sens kolejnym jajkom z tej samej krainy.
- **Dochód poza grą:** połowa stawki, najwyżej 4 godziny (węzeł Long Nap podnosi limit do 10). Dziś zagroda płaci tylko, gdy gracz jest w grze. Powód powrotu następnego dnia; czas liczy wyłącznie serwer.
- Łączenia i dochodu poza grą model jeszcze nie liczy — to nowe mechaniki, najpierw decyzja (pytanie 207).

## 7. Płatne pakiety — ile przyspieszają
Czas głównej ścieżki w v5 (wariant z poziomem przedmiotu równym poziomowi gracza), średnia z trzech klas; bez pakietu: 367 min. Różnice do ok. 5% to szum losowania.

| Pakiet | Cena | Czas gry | Zmiana | Werdykt |
|---|---:|---:|---:|---|
| 2X GOLD | 149 R$ | 392 min | +7% | nie przyspiesza: grę hamuje doświadczenie, nie Rybki; więcej Rybek to więcej czasu w mieście, a gracz i tak kończy ze 170 tys. niewydanych |
| 2X LUCK | 149 R$ | 370 min | +1% | lepsze przedmioty (prawie dwa razy częściej legenda), tempa nie zmienia — w porządku, sprzedaje emocje |
| VIP (+10% Rybek) | 299 R$ | 375 min | +2% | za słaby na swoją cenę |
| STARTER PACK | 99 R$ | 313 min | −15% | dobry: 500 Diamentów i broń Epic A na start |
| 500 Diamentów | 49 R$ | 322 min | −12% | za dużo za tę cenę: ponad połowa tego, co darmowy gracz zdobywa przez całą grę |
| 2 500 Diamentów | 199 R$ | 270 min | −26% | kupuje całe policzone drzewko |
| 12 000 Diamentów | 799 R$ | — | — | nie ma na co wydać: drzewko kosztuje ok. 3 000 |
| Dzisiejsze pakiety razem | | 269 min | −27% | |
| *Propozycja:* 2X EXP | 199 R$ | 219 min | −40% | najmocniejszy pojedynczy przyspieszacz — stąd wyższa cena |
| *Propozycja:* AUTO PASS | 249 R$ | 290 min | −21% | auto-walka bez limitu serii (rozdział 8) |
| Wszystko razem z propozycjami | | 146 min | −60% | sufit: kto kupi wszystko, gra 2,5 raza szybciej |

**Co proponuję zmienić w sklepie (plik Pawła, pytanie 208):**
- 2X GOLD → niech działa także na składniki z walk albo niech kosztuje 99 R$.
- VIP → +10% Rybek, +10% doświadczenia i jedno miejsce w zagrodzie; samo +10% Rybek nie jest warte 299 R$.
- Paczki Diamentów 150 / 700 / 3 000 zamiast 500 / 2 500 / 12 000 przy tych samych cenach.
- Dodać 2X EXP i AUTO PASS.
- Sufit przyspieszenia całości trzymać w okolicy 2,5 raza — płacący mija grę szybciej, ale jej nie przeskakuje.

## 8. Auto-walka — czy nie za mocna
Punkt odniesienia: zwykły gracz, który znane walki ogląda w tempie ×2 i połowę z nich pomija — 6,1 h.

| Jak gra | Czas | Zmiana |
|---|---:|---:|
| Ręcznie, niczego nie pomija | 7,6 h | +23% |
| Ręcznie, pomija każdą znaną walkę | 4,9 h | −20% |
| Auto-walka, walki w tempie ×2, bez pomijania | 6,0 h | −2% |
| Auto-walka tylko z potworami na swoim poziomie | 5,6 h | −8% |
| Auto-walka z krótszym dojściem i kartą wyniku | 4,8 h | −21% |
| **Auto-walka i pomijanie każdej walki** | **2,8 h** | **−55%** |

- **Werdykt: sama auto-walka nie jest za mocna.** Zamienia ok. 3,5 godziny klikania w oglądanie; miasto (ponad 2 godziny) i Strażnicy zostają ręczne. Pomijanie znanych walk gracz ma już dziś i daje ono więcej niż auto.
- **Za mocne jest połączenie auto i pomijania** (ponad dwa razy krócej, gra gra się sama). Ograniczenie auto-walki do słabszych potworów prawie nic tu nie zmienia (−52%).
- **Proponowane zasady:** w auto-walce nie ma pomijania; seria staje po przegranej, przy pełnym plecaku składników (np. 60) i nigdy nie wchodzi na Strażnika; pierwsze 5 wygranych z każdym gatunkiem ręcznie; doświadczenie maleje, gdy gracz jest 2 poziomy nad Strażnikiem krainy, którego jeszcze nie pokonał.
- **Skąd:** wersja podstawowa z drzewka po pierwszym Strażniku (seria 20 walk), płatna przepustka bez limitu serii.
- **Dla telefonu to ważne:** 800 walk klikanych ręcznie na małym ekranie to główny powód, żeby auto-walka w ogóle była.

## 9. Ryzyka i czego model nie wie
- **Mało treści na 8 godzin:** 15 gatunków potworów na ok. 800 walk, czyli ponad 50 walk z każdym. Samo wydłużenie liczb grozi nudą. Łagodzą to: mieszane zagrody, rzadkie odmiany, auto-walka, cele poboczne (kolekcja petów, komplety, oceny). To największe ryzyko całej propozycji.
- **Co piąta walka przegrana** (17–24%). Gracz w modelu celowo bierze potwory do 3 poziomów nad sobą. Kara za przegraną to dziś 5% Rybek — przy tylu przegranych warto ją zostawić niską.
- **Gracz w modelu jest sprawny:** nie błądzi, nie czyta, nie odchodzi od ekranu. Czas miasta to założenie (18 s na obieg walki, stałe czasy okien), nie pomiar.
- **Łączenie petów, dochód poza grą, gwarancja legendy, Skill Slot i Loot Magnet** nie są w modelu.
- **Sprawdzian:** trzy osoby spoza zespołu grają Las i początek Bagna; mierzymy czas do Strażnika Lasu (cel 60–85 min), liczbę przegranych i moment, w którym przestają grać.

## 10. Co wdraża agent Karola, a co czeka na Pawła
| Obszar | Plik | Czyj | Stan |
|---|---|---|---|
| Krzywa doświadczenia, 45 poziomów, punkty 10 → 5 | `swiat/stan_gracza`, `tools/walka` | Karol | do wdrożenia etapami z próbami |
| Poziomy zagród i doświadczenie w Bagnie i Dżungli | `swiat/bagno_pas_gra`, `swiat/dzungla_pas_gra` | Karol | do wdrożenia |
| Siła z poziomu (połowa) i liczby przedmiotów | `tools/walka/wzorcowe.py`, katalogi `swiat/postacie/*` | Karol | do wdrożenia |
| Stawki petów i ceny jajek | `swiat/pety_proba/ustawienia.json` | Karol | do wdrożenia |
| Miejsca w zagrodzie (3 → 8) | `swiat/pety_proba/ustawienia.json` | Karol | czeka: zmienia ustalenie z 2.12, pytanie 127 |
| Ceny wykucia i rolek, mnożniki rzadkości i ocen | `swiat/kuznia/ustawienia.json` | Paweł | propozycja, pytanie 208 |
| Bloki i koszt drzewka | `src/shared/SkillTreeData.luau` | Paweł | propozycja, pytanie 208 |
| Sklep Robux | `src/shared/SklepRobuxDane.luau` | Paweł | propozycja, pytanie 208 |
| Auto-walka, łączenie petów, dochód poza grą | nowe mechaniki | — | pytania 207 i 209 |

Kolejność wdrożenia u Karola: najpierw pety (osobny pakiet, mały zasięg), potem poziomy i doświadczenie, na końcu siła bohatera i przedmiotów — razem, bo jedno bez drugiego psuje walki.

## Powiązane
- [[Pytania otwarte]] — 206 (długość gry i 45 poziomów), 207 (łączenie petów i dochód poza grą), 208 (liczby po stronie Pawła), 209 (auto-walka); dopiski pod 127 (miejsca w zagrodzie), 185 (oceny), 202 (punkty za poziom); odpowiedź Karola na 182
- [[Rejestr decyzji]] — D-242 (widoczne rolki, wzrost z poziomem), D-200 i D-210 (ok. godziny na krainę — propozycje), D-076 (ok. 10 godzin gry)
- [[Kuźnia i enchanter — dane i balans (propozycja)]], [[Balans v4 — Pancerz, trening i Strażnicy (propozycja)]], [[Tempo gry — trening, klucze i bossowie (propozycja)]]
- [[Pety]], [[Drzewko umiejętności postaci]], [[Okno drzewka umiejętności]], [[Okno sklepu Robux (propozycja)]], [[Retencja i monetyzacja — co wolno i co działa]]
- [[00 Start]]
