---
status: kanon
tags: [gra, mechanika, postacie]
źródło: "[[Dokumentacja projektu (oryginał)]] §2–3"
---
# Pety

> [!info] W skrócie
> - Pety wykluwają się z **jajek**. Jajka stoją w **inkubatorach w każdym biomie**, kupuje się je **wyłącznie za Złoto**, a pet wykluwa się od razu po krótkiej animacji (D-060, D-086).
> - Pety chodzą za graczem i dają mu **pasywne premie do statystyk**, ale **nie walczą** w jego walce. Mają własne strefy walk petów (D-059).
> - Każdy typ peta ma **jedną stałą umiejętność** i poziom zdobywany karmieniem. Poziom otwiera **ewolucje** za shardy peta, Shard Ewolucji i tokeny krainy (D-052, D-058).
> - W każdym biomie jest ok. **10 petów**. Jedno jajko daje jednego peta, losowanego z jawnymi szansami (D-059).
> - Pety mają **jedno wspólne drzewko** (D-056) i **nie mają własnej waluty** (Karol przy odrzuceniu D-046).

## Z dokumentacji (kanon)
- Pety wykluwają się z jaj, jak w Pet Simulator.
- Towarzyszą postaci w świecie 3D.
- Modyfikują statystyki.
- Mogą chodzić na pasywne ekspedycje.

### Główne pety (styl voxel, D-003)
| Pet | Wygląd |
|---|---|
| Pies | brązowy, kanciasty |
| Slime | świecący, niebieski (cyjanowy), w kształcie kostki |
| Smok | mały, czerwony, kanciasty |

## Jajka i wyklucie
- Jajka stoją w inkubatorach w wyznaczonym miejscu każdego biomu (D-060). W biomie inkubator stoi przy wejściu, zaraz za teleportem (D-076).
- Gracz podchodzi, płaci Złotem, klika kilka razy i po animacji rozbijania (bazowo 3–10 sekund) od razu dostaje peta (D-060). Drzewko petów skraca tę animację (D-056).
- Jajka nie wypadają z potworów i nie wykluwają się na czas (D-060).
- Karol wolał rzadkie jajka z potworów i wyklucie po 10–15 minutach, ale powiedział: „zdam się na ciebie, na razie zostajemy przy twoim”. Test z graczami przed premierą rozstrzygnie, czy dodać jajka z potworów (D-060).
- Każda strefa ma własny zestaw jajek, a lepsze pety są w dalszych biomach (D-052).
- Najdroższe jajko kosztuje ok. 10 tys. Złota i daje ok. 1% szansy na legendarnego peta (D-052).
- Z jednego jajka wykluwa się jeden pet, losowany z puli jajka z jawnymi szansami (D-059).
- Jajka kupuje się **wyłącznie za Złoto** (D-086). Ten zapis z 16.11 (oba podpisy) zastępuje dopisek Karola przy D-060 z 14.11 o ofertach jajek w paczkach.
- Złoto da się kupić w paczkach za Robuxy i dostać z wymiany Diamentów. Dlatego jajka podpadają pod zasady Roblox dla płatnych przedmiotów losowych: lista petów i szanse muszą być widoczne przed zakupem (D-052, D-086).

## Co pet daje graczowi
- Pety chodzą za bohaterem i dają mu bazowe, pasywne premie do statystyk (D-059).
- Nie biorą udziału w walce gracza. W walce liczonej na serwerze pet jest tylko mnożnikiem statystyk gracza (D-059).
- Peta można odstawić do zagrody w Krzywym Miasteczku. Do tego jest okno petów w HUD (D-085), a w zestawie przycisków HUD jest przycisk Pets (D-092). W zagrodzie pety chodzą luzem po wybiegu, bez legowisk (D-157, Paweł i Karol 26.11.2026).
- Drzewko petów zwiększa liczbę petów, które naraz chodzą z graczem (D-056).

### Premie, gwiazdki i dochód poza grą (D-286, Karol 16.12.2026 — wdrożone 16.12)
- **Premia do statystyk według rzadkości** (pytanie 230 a): Common i Uncommon 5 %, Rare 20 %, Epic 35 %, Legendary 50 %. Pet z dwiema statystykami dzieli premię na dwie (np. Fox Cunning: +10 % DEX i +10 % LUCK). Zasada D-101 zostaje: zwykłe pety dają tylko małą premię. Pety z samym łupem albo samym żywiołem bez zmian.
- **Łączenie w gwiazdki** (pytanie 207 a): trzy kopie tego samego peta → jeden z gwiazdką (zabiera dwie kopie, jedna zostaje). Najwyżej trzy gwiazdki; każda następna znów potrzebuje trzech kopii. Gwiazdki ma cały gatunek, a nie pojedyncza kopia; znikają, gdy gracz sprzeda ostatnią kopię.
  - Gwiazdki mnożą **tylko Rybki z zagrody**: ×1,6, ×2,4, ×3,5.
  - Premia do statystyk się nie zmienia. Wybór agenta: D-286 podniosło premie osobno, a mnożenie ich przez gwiazdki dałoby legendzie 175 %.
  - Przycisk MERGE na karcie w oknie petów: dwa dotknięcia, serwer sprawdza kopie.
- **Dochód poza grą** (pytanie 207 a): połowa stawki zagrody (z gwiazdkami i FISH FEAST), najwyżej 4 godziny.
  - Węzeł drzewka **SLEEPY PEN** (Pets → Income, za FISH FEAST, 3 poziomy po +2 h) podnosi limit do 10 godzin.
  - Czas liczy wyłącznie zegar serwera: znacznik zapisuje się co 30 s i przy wyjściu, a brak znacznika albo znacznik z przyszłości daje zero.
  - Przy wejściu gracz widzi napis „While you were away: +X Fish” (liczby skrótem K, M).
- **Karty ×2 i ×3 na telefonie** (pytanie 235 a): tylko nazwa i rzadkość, większymi literami; premia jest w oknie petów.
- Liczby robocze: `swiat/pety_proba/ustawienia.json` (`zagroda.gwiazdki`, `zagroda.offline`), logika: `LogikaPetow.luau` (`polaczenie`, `offline`), serwer: `SerwerPetow.server.luau`.

## Umiejętność, poziom i karmienie
- Każdy typ peta ma jedną stałą umiejętność, np. piesek — ugryzienie, a legendarny pet — wzmocnienie obrażeń na kilka tur (D-058).
- Umiejętności się nie losuje, nie ma puli umiejętności na rzadkość i nie przenosi się ich między petami (D-058).
- Umiejętność peta działa w walkach petów. Gracza pet wzmacnia tylko pasywnie (D-058, D-059).
- Pet ma poziom, roboczo najwyżej 30 (D-058).
- Poziom rośnie z karmienia: słabszym petem karmi się lepszego i przekazuje mu część doświadczenia. Nie 1:1 — przelicza się to przez rzadkość zjedzonego peta (D-052).
- Jedzenie daje też pokonany pet w walkach petów (D-059).

## Ewolucja
- Poziom otwiera ewolucje: pet zmienia wygląd, a jego umiejętność się wzmacnia. Karol: piesek na maksymalnej ewolucji staje się Cerberem (D-058).
- Koszt ewolucji (D-058):
  - **shardy tego peta** — z rozbiórki kopii (skrapowania); jedna kopia daje jeden shard;
  - **Shard Ewolucji** — jeden na ewolucję, rzadko wypada ze strażnika biomu;
  - **tokeny krainy**, z której pet pochodzi — za ręczne zabijanie potworów w tej krainie, mniej z walk petów.
- Dzięki temu kopie z jajek się nie marnują (D-058).
- Czy ewoluują wszystkie pety: Karol odpowiedział, że wszystkie mogą ewoluować, a tylko niektóre mają legendarne ewolucje. Paweł wolał ewolucje tylko dla lepszych petów. W rejestrze nie ma o tym decyzji (pytanie 41).

## Walki petów
- Pety walczą tylko między sobą, w osobnych strefach z przeciwnikami-petami. Wejście jest koło portali do dungeonów albo w wydzielonym miejscu biomu (D-059).
- Pokonany pet daje jedzenie, tokeny krainy i doświadczenie peta (D-059).

## Waluta petów
- Pety nie mają własnej waluty. Karol: „Pety nie mają swojej waluty, tylko shardy”, zdobywane „podczas scrapowania lub manualnego zabijania potworów” (uzasadnienie przy odrzuceniu D-046).
- Ewolucję opłaca się shardami i tokenami krainy (D-058). To zmienia „osobną walutę petów” z D-040 (podpis Karola).

## Drzewko petów
- Jedno wspólne drzewko dla wszystkich petów, w oknie drzewek obok drzewka gracza i Twierdzy (D-056).
- Daje szybsze wyklucie, większe szczęście do jajek, otwieranie kilku jajek naraz, więcej petów przy graczu i +% do statystyk wszystkich petów (D-056).
- Węzły kupuje się za walutę premium (D-057).
- Osobnego drzewka dla każdego peta nie będzie. Paweł: „to by było strasznie dużo” (D-056 zastąpiła ten punkt D-039).

## Modele i premiera
- Postacie i pety projektuje Karol w Blenderze (D-065).
- Na premierę są pety, wierzchowców nie ma (D-035, podpis Karola, czeka na potwierdzenie Pawła).

## Zmieniło się
- „Stajnia w mieście” z D-052: jajka są w inkubatorach biomów (D-060), a w mieście jest zagroda, do której odstawia się pety (D-085).
- 26.11.2026 (D-160 i D-161 — decyzje Karola, czekają na Pawła): stare inkubatory z klocków zniknęły, jajko kupuje się przy nowym jajku ze scenką otwierania (leśne stoi w miasteczku przy zagrodzie); pety można sprzedawać, a okno petów pokazuje zarobek każdego peta na sekundę.
- Bardzo rzadkie jajka z potworów z D-052: na razie ich nie ma, sprawdzi to test z graczami (D-060 zastąpiła ten punkt D-052).
- Drzewko każdego peta z D-039: jest jedno drzewko petów (D-056).
- Osobna waluta petów („petcoiny” z D-040, nazwa „Łapki” z D-046): nie ma jej; są shardy i tokeny krainy (D-058, D-046 odrzucona).
- Wylęgarnia z wykluwaniem na czas z rozmowy 12.11: wyklucie jest od razu (D-060).
- Pety walczące u boku gracza: dają tylko pasywne premie (D-059).

## Propozycje czekające na decyzję
- [[Plan playtestu przed premierą]] (propozycja z 17.11) opisuje, jak sprawdzić, czy dodać jajka z potworów.
- Kalkulator balansu z 17.11 proponuje liczby ewolucji, w tym liczbę kopii zależną od rzadkości (`tools/walka/BALANS_1711.md`, część 3).
- Gałęzie drzewka petów w [[Okno drzewka umiejętności]] (Pet Stats, Eggs, Luck, Capacity) to propozycja układu Pawła z 15.11.

## Otwarte pytania
- **Ewolucje:** wszystkie pety czy tylko lepsze; najwyższy poziom, liczba shardów i tokenów, szansa na Shard Ewolucji (pytanie 41).
- **Od kiedy jajka:** Paweł chciał podstawowych jajek od początku; Karol pamiętał odblokowanie petów w drzewku i nie potwierdził wprost (D-052). Pytanie 38 zamknięto decyzją D-052, która tego nie rozstrzyga.
- **Ile jajek w biomie:** w rozmowach padły trzy podstawowe jajka (D-052) albo dwa jajka po 5–6 petów (D-059).
- **Rzadkości** poszczególnych petów (premie według rzadkości rozstrzyga D-286 — wyżej).
- **Ekspedycje z dokumentacji:** czas i nagrody. Zasadę aktywnej rozgrywki zmieniła D-034: czekanie zostaje, jeśli gracz w tym czasie gra.

## Powiązane
- Gra: [[System RPG]] · [[Drzewko umiejętności postaci]] · [[Twierdza (Tycoon)]] · [[Biom Las]] · [[Biomy — zarys siedmiu kolejnych]] · [[Koncepcja i Core Loop]]
- UI: [[Okno drzewka umiejętności]] · [[HUD]]
- Technika: [[Postacie 3D — Blender i Roblox]]
- Zasady: [[Retencja i monetyzacja — co wolno i co działa]]
- Produkcja: [[Plan playtestu przed premierą]] · [[Rejestr decyzji]] · [[Pytania otwarte]] · [[Sesja główna 2026-11-14 (2) — zapis ustaleń]] · [[Sesja główna 2026-11-14 (3) — zapis ustaleń]] · [[Rozmowa 2026-11-12 — zapis ustaleń]]
- Źródło: [[Dokumentacja projektu (oryginał)]]
