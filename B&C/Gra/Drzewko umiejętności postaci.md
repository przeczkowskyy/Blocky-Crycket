---
status: propozycja
tags: [gra, mechanika, progresja, drzewko, monetyzacja]
źródło: "pytanie Pawła w panelu 2026-11-14 („jak rozplanować skill tree postaci”); decyzje D-035, D-038, D-039, D-040; [[Shakes & Fidget — rozbiór mechanik]]"
---
# Drzewko umiejętności postaci

> [!info] W skrócie
> - Jedno okno drzewek ma **trzy sekcje: gracz, pety i Twierdza**. Sekcji karczmy nie ma (D-056).
> - Drzewko gracza jest **osobne dla każdej klasy**, a w nim gracz wybiera specjalizację (D-054, D-055).
> - Węzły dają **stałe premie procentowe** i **umiejętności** do walki. Odblokowują też **trzy sloty**, w które gracz wkłada dowolne umiejętności, aktywne albo pasywne (D-055, D-088).
> - Węzły kupuje się **wyłącznie za walutę premium** (w HUD „Diamenty”, w rozmowach „Gemy”), **bez punktów talentu** (D-057).
> - Dawny projekt z trzema gałęziami (Walka, Wyprawa, Fortuna), piętrami i punktami talentu jest **odrzucony** (D-047).

## Po co drzewko
- Drzewko daje procenty, a poziom daje punkty statystyk. Karol: „procenty to drzewko, punkty to statystyki” (D-057).
- Poziom postaci daje coś innego niż drzewko: dostęp do lepszych przedmiotów w sklepie, stały przyrost statystyk, punkty statystyk do rozdania i dostęp do stref (D-057).
- Paweł: walutę premium wydaje się głównie na drzewka. Drzewko postaci daje m.in. bonus do doświadczenia i większe szczęście do losowań (D-039, podpis Karola, czeka na potwierdzenie Pawła).
- Prędkości ruchu w drzewku nie ma — Karol uznał ją za nieistotną (D-039, podpis Karola, czeka na potwierdzenie Pawła).

## Okno i trzy sekcje
- Jeden przycisk przy bohaterze, koło zakładki ekwipunku, otwiera okno ze wszystkimi drzewkami (D-055).
- Sekcje to gracz, pety i Twierdza. Paweł uznał sekcję karczmy za niepotrzebną, a Karol się zgodził (D-056).
- Układ okna — ikona drzewa w ramce portretu, zakładki Player, Fortress i Pets, przesuwana mapa węzłów — to propozycja Pawła z 15.11: [[Okno drzewka umiejętności]].

## Sekcja gracza
- Każda klasa ma własne drzewko: Wojownik, Zwiadowca i Mag (D-055).
- W pewnym miejscu drzewka gracz wybiera specjalizację, np. Wojownik → Berserker albo Paladyn, Mag → mroczny czarownik (D-054). Od 22.12 to **ścieżki klas** (D-324), sekcja „Ścieżki klas” niżej.
- **Heksy walki od 22.12 (D-320, zdecydował Karol 2026-12-22):** każdy z dziewięciu heksów walki robi co innego, a trzy są inne u każdej klasy. Tabela niżej w sekcji „Heksy walki”.
- Węzły dają stałe premie procentowe: do siły, kondycji i życia, do szczęścia (także do zdarzeń losowych, łupu z przedmiotami i zadań) oraz zniżki w sklepach, np. −2% (D-055, D-056).
- Węzły dają też pasywny dochód Złota i doświadczenia (D-056).
- Premia procentowa do Diamentów w tej sekcji działa tylko na Diamenty z zabitych potworów, czyli na łup (D-087, podpis Karola, czeka na potwierdzenie Pawła). W zapisie sesji pada potem „nie” Pawła bez jasnego kontekstu (D-087).
- Węzły dają umiejętności do walki, np. cięcie Wojownika za 200% obrażeń, uderzenie z góry z szansą na krytyk albo cios, który spowalnia i zdziera pancerz. Gracz dobiera je pod swój zestaw statystyk, czyli build (D-055).
- Dochodzą nowe węzły pod manę, czyli pod częstsze odpalanie umiejętności w walce (D-089, podpis Karola, czeka na potwierdzenie Pawła).

## Heksy walki (D-320, w grze od 22.12)
Liczby robocze, za jeden poziom; każdy heks ma 5 poziomów.

| Heks | Co daje | Od kiedy |
|---|---|---|
| BIG PAWS (Wojownik, Zwiadowca) | zwykłe ciosy +3% | od startu |
| SPELL POWER (Mag, w miejscu BIG PAWS) | obrażenia umiejętności +3% | od startu |
| BIG HEART | życie +2% | od startu |
| IRON GUARD (Wojownik) | szansa na blok +1,2% | od startu |
| DEADLY AIM (Zwiadowca) | obrażenia krytyka +5% | od startu |
| MANA SPARK (Mag) | mana na start walki +5 | od startu |
| QUICK FEET | unik +1% | od startu |
| THICK FUR | Pancerz +5% | od startu |
| LUCKY CLAW | szansa na krytyk +1,5% | od startu |
| ARMOR BREAK (Wojownik) | Pancerz wroga −3% | poziom 15 |
| QUICK DRAW (Zwiadowca) | mana na start walki +8 | poziom 15 |
| CHEAP SPELLS (Mag) | koszt many umiejętności −2% | poziom 15 |
| NINE LIVES | raz na walkę, poniżej 35% życia: leczy 2% życia | poziom 15 |
| ALL STATS | wszystkie statystyki +1%, co najmniej +10 | poziom 30 |

- Po zmianie klasy kupione poziomy idą za klasą (Mag z SPELL POWER 3/5 jako Wojownik ma BIG PAWS 3/5).
- Całe drzewko walki na maksa daje w symulatorze 26–28 punktów procentowych wygranych, podobnie u każdej klasy. Liczy to `python -B tools/walka/drzewko_sila.py`.

## Ścieżki klas (D-324)
> [!info] W Studio od 23.12.2026, razem ze zmianami w tabeli bramek i w drzewku petów. Testerzy dostaną to z następną publikacją.

**Zdecydował Karol 22.12.2026:** każda klasa ma ścieżki do wyboru, każda z innymi umiejętnościami. Ścieżkę wolno zmienić, ale „w oba musi gracz inwestować”. Wszystkie heksy widać od razu, z większymi odstępami i strzałkami. Gra ma na start 6 krain. Nazwy, liczby i ceny niżej to **propozycja agenta**.

| Klasa | Ścieżka | Umiejętności do slotów | Działa zawsze (na maksa) |
|---|---|---|---|
| Wojownik | **BERSERKER** — mocne ciosy | CRUSHING BLOW, WAR CRY, ARMOR RENDER | obrażenia +12%, mana z ciosów +12,5% |
| Wojownik | **PALADIN** — tarcza i leczenie | STONE SKIN, SHIELD BLOCK, COLOSSUS | życie +4%, umiejętności tańsze o 7,5%, raz na walkę leczy 10% życia |
| Zwiadowca | **ASSASSIN** — krytyki | FOCUS, HUNTER'S EYE, FLURRY | obrażenia +14%, Pancerz wroga −25%, krytyk +3% |
| Zwiadowca | **RANGER** — trucizna i unik | POISON ARROW, AGILITY, ADRENALINE | życie +4%, mana z ciosów +10%, mocniejsza trucizna, umiejętności +20% |
| Mag | **WARLOCK** — klątwa i ogień | TOXIC STACKS, MAGIC MISSILE, FOCUSED MAGIC | obrażenia +24,5%, każdy krytyk podpala, krytyk +5% |
| Mag | **ARCHMAGE** — mana i zaklęcia | ICE BOLT, BARRIER, MANA FLOW | życie +4%, mana z ciosów +15%, umiejętności +20% i tańsze o 5% |

**Jak to działa:**
- Przed ścieżkami gracz ma wspólne heksy klasy: sloty i pierwszą umiejętność.
- Pierwsza otwarta ścieżka jest od razu aktywna. Drugą można otworzyć w każdej chwili, za osobne Diamenty.
- **Premie stałe działają tylko z aktywnej ścieżki.** Przełącza je guzik USE THIS PATH, za darmo i bez limitu.
- **Umiejętności z obu ścieżek** wolno mieszać w slotach.
- Otwieranie za Strażników: ścieżka i pierwsza umiejętność po Lesie, druga po Bagnie (razem ze SKILL SLOT II), trzecia po Dżungli, SKILL SLOT III po Pustyni.
- Cała ścieżka kosztuje 865–1465 Diamentów, bo umiejętności z poziomami są droższe od pasywek.
- Stary zapis: heksy, które zmieniły miejsce na ścieżkę, wracają do gracza w Diamentach, a on sam wybiera ścieżkę.
- Obie ścieżki klasy są podobnie mocne (`python -B tools/walka/sciezki_sila.py`). Najsłabsza jest WARLOCK: ok. +5 punktów procentowych wygranych, pozostałe +9 do +14.

## Czy umiejętności starczy na 6 krain
Karol 22.12: „Musimy to obliczyć czy na długość naszej gry, tyle skilli to nie za mało”. Liczy to `python -B tools/walka/drzewko_dlugosc.py`.
- **Długość:** typowy gracz ma 6 krain na ok. 15 godzin.
- **Diamenty:** bez płacenia zbiera ok. 4000. Całe drzewko jednej klasy kosztuje ok. 14 500, więc starcza na nieco ponad jedną czwartą — trzeba wybierać.
- **Przed zmianą** gracz mógł mieć wszystkie umiejętności ścieżki po ok. 4 godzinach, a Góry i Lodowiec nie miały w drzewku nic nowego. Stąd 13 nowych heksów (niżej).
- **Teraz, gdy gracz zbiera na super-umiejętność**, coś nowego jest w każdej krainie:

| Kraina | Co nowego (Wojownik, najpierw Berserker) |
|---|---|
| Las | slot I, POWER SLASH, BATTLE RHYTHM |
| Bagno | ścieżka, CRUSHING BLOW |
| Dżungla | WAR CRY, tempo x2, slot II, BERSERK MODE, druga ścieżka |
| Pustynia | ARMOR RENDER, tempo x3 i x4, trzeci pet |
| Góry | WILD CLAWS, super SKY BLADE, slot III |
| Lodowiec | moc końcowa drugiej ścieżki, super SUN HAMMER |

- **Kto zawsze kupuje najtańszy poziom**, nie uzbiera na super-umiejętność do końca Lodowca. Jeśli testerzy będą tak grać, trzeba dać podpowiedź celu albo obniżyć cenę.

### 13 nowych heksów (D-325, w Studio od 23.12)
Budowę zatwierdził Karol 22.12.2026. Nazwy, liczby i ceny są robocze.
- **6 × czwarta umiejętność ścieżki**, po Strażniku Pustyni — do grania w Górach.
- **6 × super-umiejętność ścieżki**, od poziomu 70: raz na walkę, sama się odpala, gdy przeciwnik spadnie poniżej połowy życia. Nie kosztuje many.
- **1 × OBIE ŚCIEŻKI NARAZ**, po Strażniku Gór: premie stałe z obu ścieżek działają razem. To cel na Lodowiec i nagroda za inwestowanie w obie.
- Ceny robocze: czwarta umiejętność 50 za poziom × numer poziomu (5 poziomów, razem 750), super-umiejętność 100 / 200 / 300, TWO PATHS 300.
- Sześć scenek ciosu robi agent Karola w osobnym pliku, na bibliotece efektów walki agenta Pawła.

## Sloty umiejętności
- Na starcie gracz nie ma slotów. Drzewko odblokowuje kolejne, najwyżej trzy (D-055, D-088).
- **Pierwszy slot i umiejętność w poradniku (D-297, zdecydował Karol 17.12.2026, odpowiedź „b” na pytanie 245):** w kroku drzewka gracz kupuje SKILL SLOT I (15 Diamentów), a potem pierwszą umiejętność swojej klasy (20): Wojownik POWER SLASH, Zwiadowca DIVE STRIKE, Mag FIREBALL. Dar króla to 35 Diamentów, dokładnie cena obu węzłów; strzałki prowadzą do węzłów klasy gracza, a w trakcie poradnika serwer drzewka sprzedaje tylko te dwa węzły. Kupiona umiejętność sama trafia do slotu 1, gdy wszystkie sloty są puste (także po opróżnieniu slotów). Darmowe przyznawanie z 17.12 rano cofnięte. Starzy gracze (poradnik skończony przed zmianą, weterani bez poradnika) bez SKILL SLOT I dostają raz za darmo slot i umiejętność klasy przy wejściu do gry (zastrzeżenie agenta w D-297). Powód: od D-292 (pkt 20) pusta lista umiejętności to walka bez umiejętności — kalkulator, 400 walk: troll LV9 0% bez umiejętności, 46–54% z pierwszą; Strażnik Gaju LV10 0% bez, 11–17% z pierwszą. Kod: `SkillTreeData.TUTORIAL_NODE`, `TUTORIAL_COST`, `FIRST_CLASS_SKILL`; `src/server/SkillTree.server.luau` (zakupy w poradniku, haczyk `SkillTreeSerwer` dla starych graczy), `src/server/SkillSloty.server.luau` (slot 1), `swiat/poradnik` (krok drzewka).
- W każdy slot gracz wkłada dowolną umiejętność, aktywną albo pasywną — np. trzy pasywki albo trzy aktywne (D-088).
- Przykłady Pawła: raz na walkę „Kolos”, czyli +50% maksymalnego HP i obrażeń na początku walki, albo +20% Pancerza (D-088).
- Czwartego slotu za Robuxy nie ma. Karol: „za pay-to-win” (D-088).
- Każda umiejętność ma w opisie koszt many. Karol dopuszcza trzy paski many, po jednym na umiejętność (uzasadnienie Karola przy D-088).
- Bronie epickie i legendarne mają własne pasywki (D-088).
- W którym miejscu drzewka leżą sloty, nie ustalono (D-088).

## Sekcja petów
- Jedno wspólne drzewko dla wszystkich petów (D-056).
- Daje szybsze wyklucie, większe szczęście do jajek, otwieranie kilku jajek naraz, więcej petów przy graczu i +% do statystyk wszystkich petów (D-056).
- Od 22.12 nowy układ: jajka, drużyna, zagroda (D-324). Lista heksów i liczby w [[Pety]], sekcja „Drzewko petów”.

## Sekcja Twierdzy
- Daje procent wydajności konkretnego budynku (kopalnie, drwal, kamieniołom), większe przyrosty z Training Center i więcej generowanego doświadczenia. Budynek daje bazę, a drzewko ją mnoży (D-056).
- Gałąź Timer skraca budowę i przyspiesza ulepszanie budynków (D-087, podpis Karola, czeka na potwierdzenie Pawła).
- Dochód z kopalni diamentów wzmacnia tylko ta sekcja, żeby premie się nie mnożyły (D-087, podpis Karola, czeka na potwierdzenie Pawła).
- Karol: „tu będzie musiała wejść matematyka”, żeby mnożnik z drzewka razy ulepszenie budynku nie rozbił balansu (D-056).
- Szczegóły w [[Twierdza (Tycoon)]].

## Za co kupuje się węzły
- Wyłącznie za walutę premium (D-057). Ostatecznej nazwy waluty nikt jeszcze nie wybrał (pytanie 6).
- Bez punktów talentu. Karol przy odrzuceniu D-047: „płacimy jedynie Diamentami za drzewko”; Paweł na sesji: „bez skill pointów” (D-047, D-057).
- Walutę premium gracz zdobywa też w grze — rzadko wypada z potworów (D-057).
- Skutek: drzewko jest w całości ujściem waluty premium. Tempo zdobywania jej w grze decyduje, czy gracz bez płacenia ma do drzewka dostęp (D-057).
- Gry nie da się „zmaksować” w dwa dni (D-035, podpis Karola, czeka na potwierdzenie Pawła). Karol o przewadze za pieniądze: „trochę pay-to-win, ale nie za bardzo” (D-036).

## Szczęście a zasady Roblox
- Jajka za Złoto podpadają pod zasady Roblox dla płatnych przedmiotów losowych, bo Złoto da się kupić za Robuxy (D-052, D-086).
- Węzły szczęścia zmieniają szanse w jajkach. Według zasad Roblox, które Karol przyjął przy pytaniu 30, szanse pokazywane przed zakupem muszą uwzględniać taką premię.

## Stan w grze
- Okno drzewek działa w grze od 15.11 (praca Claude Code u Pawła): trzy zakładki, 70 węzłów z roboczymi cenami w `src/shared/SkillTreeData.luau` i zakup za Diamenty na serwerze.
- Od 30.11.2026 premie działają: procenty statystyk i premia do Złota / EXP z walk trafiają do bohatera walki, okno ekwipunku pokazuje statystykę z premią, a postęp zapisuje się w profilu. Bez odbiorcy zostają Quest Gold, Gems, Offline i poziomy umiejętności. Lista kontrolna jest w [[Okno drzewka umiejętności]].
- Drzewko kończy Paweł (D-087, D-093).

## Drzewko na 12 krain (D-292)
Karol 16.12 (uwagi z gry, D-292): przyspieszenie walk za mocne na start, drugi i trzeci slot za wcześnie, „+10 miejsc na pety” za wcześnie, drzewko ma cieszyć do końca gry na 12 krainach. W grze (agent Karola, 16.12) są bramki tylko na 4 istniejące krainy; krainy 5–12 poniżej to **plan, propozycja**.

**Ile Diamentów zbiera gracz bez płacenia (liczby robocze):**
- Poziomy: 10 za każdy poziom, czyli ok. 100 na krainę (ok. 10 poziomów na krainę).
- Pierwsze pokonanie Strażnika: 100.
- Osiągnięcia (questy): Las ok. 45, Bagno ok. 70, Dżungla ok. 40.
- Questy dzienne: 3 + 2 + 3 dziennie; Mistrz Gier ok. 2 na losowanie (ok. 20 na krainę); prezent poradnika 35 (SKILL SLOT I i pierwsza umiejętność klasy, D-297).
- Razem ok. 250–300 na krainę: ok. 800 po 3 krainach, ok. 1050 po 4, ok. 3000–3500 po 12.
- Dla porównania: zakładka PLAYER jednej klasy kosztuje dziś ok. 6000 (statystyki ok. 2850, dochód ok. 1350, umiejętności ok. 1800), zakładka PETS ok. 1300. Pełne drzewko starcza więc na całą grę i jeszcze dłużej.

**Bramki w grze od 16.12 (`REQUIRES` i `PRICE` w `src/shared/SkillTreeData.luau`, serwer odrzuca zakup bez warunku):**

| Węzeł | Warunek | Cena za poziom |
|---|---|---|
| HERO, PETS (korzenie) | otwarte od startu, za darmo, także w starych zapisach | 0 |
| SKILL SLOT I + pierwsza umiejętność klasy (krok poradnika, D-297) | — | 15 + 20 = prezent poradnika 35 |
| BATTLE SPEED x2 | pokonany Strażnik Bagna | 60 |
| BATTLE SPEED x3 | pokonany Strażnik Dżungli | 120 |
| BATTLE SPEED x4 | poziom 40 | 200 |
| SKILL SLOT II | pokonany Strażnik Bagna (D-320; do 22.12 Strażnik Dżungli) | 150 |
| SKILL SLOT III | pokonany Strażnik Pustyni (do 22.12 poziom 60) | 300 |
| ARMOR BREAK / QUICK DRAW / CHEAP SPELLS i NINE LIVES (dawniej STR II, CON II) | poziom 15 | bez zmian |
| LUCKY FORGE (D-323: +0,4 punktu Legendary w kuźni za poziom, 5 poziomów) | poziom 10 | 25, 50, 75, 100, 125 |
| LUCKY FIND | poziom 20 | bez zmian |
| ALL STATS | poziom 30 | bez zmian |
| THIRD PET (trzeci pet w drużynie, od 22.12) | pokonany Strażnik Dżungli | 150 |
| PET BAG (+10 miejsc, 5 poziomów) | poziom 40 (do 22.12: 25 i 50) | 40 |

- Węzeł z niespełnionym warunkiem pokazuje w oknie zamiast ceny czerwony napis warunku (SWAMP BOSS, JUNGLE BOSS, LV 40…), a podpowiedź pełną treść (BEAT THE SWAMP GUARDIAN…).
- Stare zapisy: kupione wcześniej węzły zostają (bez zwrotu Diamentów); bramki działają tylko przy nowych zakupach. Przełącznik tempa i blokada sesji czytają tempo z kupionych węzłów, więc gracz, który już kupił x4, zachowuje je.
- Tempo x4 ma bramkę poziomu. SKILL SLOT III od 22.12 otwiera Strażnik Pustyni (atrybut już jest).

**Plan na krainy 5–12 (propozycja, nie w grze):**
- Kraina 5 (Pustynia, ok. poziom 40): x4, gdy powstanie atrybut Strażnika Pustyni — zamienić na niego bramkę poziomu.
- Krainy 5–6 (Góry, Lodowiec): nowe umiejętności ścieżek — „13 nowych heksów” wyżej.
- Krainy 5–8: nowy pierścień walki (po D-320 z nowymi, różnymi efektami zamiast STR III, CON III) i ALL STATS II (cena ok. 2× pierścienia II), PET BAG II (poziom 50).
- Krainy 7–12: schowane węzły petów (PET SLOT, BIGGER PEN, LUCKY EGGS, AUTO HATCH) wracają, gdy dostaną mechanikę — każdy za Strażnika kolejnej krainy, po ok. 150–300.
- Zasada: co krainę 1–2 nowe węzły za Strażnika, tak żeby dochód ok. 250–300 Diamentów na krainę zawsze miał na co pójść.

Szczegóły: jeden slot przez trzy krainy był za długo, więc od 22.12 Slot II jest za Strażnika Bagna (D-320); x2 zostaje w tym samym miejscu. Kalkulator balansu `balans_v5.py` nie liczy jeszcze bramek.

## Zmieniło się
- **Odrzucony projekt (D-047, oba podpisy):** trzy gałęzie Walka, Wyprawa i Fortuna ze wspólnym pniem, pięć pięter otwieranych poziomem, trzy rangi każdego węzła, punkt talentu za każdy poziom, przestawianie drzewka za Złoto, zakładka TALENTS w oknie ekwipunku i jedno drzewko dla wszystkich klas. Gałęzie i piętra przepadają razem z D-047, chyba że wrócą osobną propozycją (D-057).
- Drzewko każdego peta (D-039): jest jedno drzewko petów (D-056).
- Cztery sekcje okna, z karczmą (D-055): są trzy sekcje. D-056 zastąpiła ten punkt D-055.
- Sloty tylko na umiejętności aktywne (D-055): teraz aktywne albo pasywne. D-088 zastąpiła ten punkt D-055.
- Pytanie, czy trzecia waluta kupuje węzły, odpada: węzły kupuje się tylko za walutę premium (D-057), a trzecią walutą są Rybki (D-086). Nazwa „Chrupki” odpadła razem z D-046.
- Węzeł „Jeszcze stoję” (1 HP raz na walkę) przeczył D-068 i zniknął razem z D-047. Propozycja D-094 przenosi wskrzeszenie do umiejętności w slocie.

## Propozycje czekające na decyzję
- **D-094 💡 Wskrzeszenie:** legendarna umiejętność pasywna w slocie, raz na walkę, powrót z 25% HP; nie może być węzłem drzewka ani pasywką broni. Czeka na podpis Karola w panelu i potwierdzenie Pawła (pytanie 48).
- Układ okna z przesuwaną mapą węzłów i węzłem startowym za Diamenty: [[Okno drzewka umiejętności]] (propozycja Pawła z 15.11).
- Kalkulator balansu z 17.11 liczy, ile waluty premium zbiera gracz bez płacenia i ile kosztują drzewka (`tools/walka/BALANS_1711.md`, część 4) — to liczby robocze.

## Otwarte pytania
- **Waluta premium dla gracza bez płacenia:** skąd ma ją brać i czy sloty umiejętności mają być za poziom, a nie za walutę (pytanie 51).
- **Nazwa waluty premium** (pytanie 6).
- **Pełna lista węzłów na klasę** i liczby — do kalkulatora balansu ([[Zadania]]).
- ~~Gdzie w drzewku leżą sloty i wybór specjalizacji~~ — rozstrzygnięte 22.12 (D-324): zakładka CLASS.
- **Wskrzeszenie** (pytanie 48, D-094).

## Powiązane
- Gra: [[System RPG]] · [[Pety]] · [[Twierdza (Tycoon)]] · [[Walka v2 — silnik, klasy i umiejętności]]
- UI: [[Okno drzewka umiejętności]] · [[Okno ekwipunku]] · [[Selektor bohatera]] · [[HUD]]
- Postacie: [[Rycerz]] · [[Kot-Mag]] · [[Zwiadowca]]
- Zasady i badania: [[Retencja i monetyzacja — co wolno i co działa]] · [[Shakes & Fidget — rozbiór mechanik]]
- Produkcja: [[Rejestr decyzji]] · [[Pytania otwarte]] · [[Sesja główna 2026-11-14 (2) — zapis ustaleń]] · [[Sesja główna 2026-11-14 (3) — zapis ustaleń]] · [[Sesja główna 2026-11-16 — zapis ustaleń]] · [[00 Start]]
