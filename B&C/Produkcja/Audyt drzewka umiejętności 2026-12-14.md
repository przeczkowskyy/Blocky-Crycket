---
status: propozycja
tags: [produkcja, drzewko, audyt]
---
# Audyt drzewka umiejętności 2026-12-14

Wynik playtestu #7.1 ([[Playtest 2026-12-13 — uwagi Pawła]]). Decyzje Pawła do pytań A–E: [[Rejestr decyzji]] D-276. Analiza drugiej sesji agenta Pawła; liczby i ścieżki według repo z 14.12.

Tylko analiza: kod, sejf i Studio nietknięte. Źródło prawdy: `src/shared/SkillTreeData.luau` (stan repo z 14.12).

## Najważniejsze
1. **Poziomy 2–5 umiejętności aktywnych nie robią nic.** Opis obiecuje np. „Power Slash damage: +10% per level”, a do walki idzie tylko id umiejętności, bez poziomu. Wojownik może wydać na te poziomy **1540 Diamentów** bez żadnego efektu, Zwiadowca i Mag po **910**. Przy 10 Diamentach za poziom (D-099) to ok. 150 awansów. Diamenty da się też kupić za Robuxy, więc to płatność za nic. To najpoważniejszy rozjazd.
2. **SHIELD BLOCK i WAR CRY to w silniku pasywki o stałej sile**, a drzewko sprzedaje je jak umiejętności z poziomami („+2% block per level”, „+5% damage boost per level”). W rzeczywistości: blok +4,2% i Pancerz +15,7% oraz zwykłe ciosy +10,8%, zawsze tyle samo.
3. **Statystyki: opis podaje procent, gra daje punkty.** Od D-267 (wariant b) premia to max(liczba rang, baza × procent). Przy bazie poniżej ok. 50 każdy poziom daje po prostu +1 punkt. Karta drzewka mówi „now +6%”, a okno ekwipunku pokazuje „+3”. ALL STATS („+1% all stats”) daje w praktyce +1 do każdej z sześciu statystyk na poziom, więc jest najmocniejszym węzłem zakładki.
4. **Złoto zamiast Rybek** (#7): GOLD I, GOLD II i TREASURE (nazwy, opisy, ikona monety i skrzyni ze złotem). Dodatkowo cała gra pisze „XP”, a drzewko „EXP”.
5. **Sześć heksów „SOON” w zakładce PETS nie ma odbiorcy.** Pytanie 144 zamknięto jako nieaktualne, ale heksy wciąż wiszą w oknie. Dla Pet Slot i Bigger Pen gra nie ma nawet mechaniki (jeden aktywny pet, zagroda na stałe 5 miejsc).
6. Ikony: wszystkie 46 id istnieje w `SkillTreeIcons.luau`, żadnej nie brakuje. Złoto pokazują HexGold (moneta) i HexTreasure (skrzynia ze złotem), a złote monety są też na HexFish.

## Tabela węzłów
Koszt = Diamenty: (10 + 5 × głębokość) × poziom; „L1 / razem” = pierwszy poziom / wszystkie poziomy. Węzły startowe kosztują 10.

| Węzeł | Stan | Co nie tak | Dowód (plik:linia) | Proponowana poprawka |
|---|---|---|---|---|
| Player_Root HERO (10) | OK | Opis „Unlocks the PLAYER tree”, a heks nazywa się HERO (drobiazg); ikona to głowa kota rasy (D-256) | SkillTreeData.luau:42,182; SkillTreeClient:930 | opcjonalnie „Unlocks the HERO tree” |
| Str1 STRENGTH I (15 / 225, +2%) | rozjazd | Opis „+2% Strength per level · now +X%”, a gra daje co najmniej +1 punkt na randze (D-267). Przy bazie 20 i 5/5: opis +10%, gra +5 STR (+25%) | SkillTreeData.luau:47,236-241; SkillTree.server.luau:123-134 | describe: „+2% STR per level (min. +1)”, a linia NOW z atrybutu `STP_Strength` („NOW +5 STR”) |
| Con1 CONSTITUTION I (15 / 225, +2%) | rozjazd | jak wyżej (CON 12, 3/5: opis +6%, gra +3) | :48; Pytania 211 | jak wyżej |
| Int1 INTELLIGENCE I (20 / 300, +2%) | rozjazd | jak wyżej | :49 | jak wyżej |
| Dex1 DEXTERITY I (20 / 300, +2%) | rozjazd | jak wyżej | :50 | jak wyżej |
| Arm1 ARMOR I (20 / 300, +2%) | rozjazd | jak wyżej; na heksie „ARMOR I”, choć D-252 wymaga skrótu ARM | :51; SkillTreeClient:91 (brak ARMOR w SKROTY) | jak wyżej + `ARMOR = "ARM"` w SKROTY |
| Luck1 LUCK I (20 / 300, +2%) | rozjazd | jak wyżej; Luck działa w walce (krytyk) | :52; Walka/Statystyki.luau:323 | jak wyżej |
| Str2 STRENGTH II (25 / 375, +3%) | rozjazd | jak wyżej (procent zaczyna przeważać od bazy ok. 34) | :53 | jak wyżej |
| Con2 CONSTITUTION II (25 / 375, +3%) | rozjazd | jak wyżej | :54 | jak wyżej |
| All ALL STATS (30 / 450, +1%) | rozjazd | „+1% all stats”, a gra daje +1 punkt każdej z 6 statystyk na randze (procent przeważa dopiero od bazy 100). Najmocniejszy węzeł, opis go zaniża | :55; SkillTree.server.luau:89-99,124-131 | opis „+1 to all stats per level”; balans do decyzji |
| Gold1 GOLD I (15 / 225, +3%) | rozjazd | Złoto zamiast Rybek (nazwa, opis „Gold from fights”, ikona monety). Premia działa: łup z walk ×(1 + %), zaokrąglany na walkę (Slime 20 Rybek × 3% = 0,6 → +1) | :61,145; SkillTree.server.luau:136-143; LogikaStanu.luau:481-486; SerwerStanu.server.luau:723-726 | nazwa i opis na Rybki (#7), ikona rybki (patrz niżej) |
| Gold2 GOLD II (20 / 300, +4%) | rozjazd | jak Gold1 | :64 | jak Gold1 |
| Exp1 EXP I (15 / 225, +3%) | rozjazd (drobny) | Działa, ale na poziomie 1 przeciw Slime'owi daje 0: 12 XP × 3% = 0,36 → 0. Gra wszędzie pisze „XP”, drzewko „EXP” | :62,146; DaneWalkiBagna.luau:575; LogikaStanu.luau:484 | „XP I”, „XP from fights”; ewentualnie zaokrąglać łup w górę, gdy premia > 0 (decyzja) |
| Exp2 EXP II (20 / 300, +4%) | rozjazd (drobny) | „EXP” zamiast „XP” | :65 | „XP II” |
| Loot TREASURE (20 / 300, +2%) | rozjazd | „Gold and EXP from fights”: Złoto zamiast Rybek. Skrzynia sugeruje łup przedmiotów, a węzeł robi to samo co Gold i Exp naraz (dubel). Ikona: skrzynia pełna złotych monet | :63; SkillTree.server.luau:136-137 | opis „Fish and XP from fights”; przeznaczenie do decyzji |
| Slot1 SKILL SLOT I (15) | OK | działa | SkillSloty.server.luau:67-68 | — |
| Slot2 SKILL SLOT II (25) | OK | działa (rodzic w warstwie klasy obsłużony) | SkillTreeData.luau:254-269 | — |
| Slot3 SKILL SLOT III (30) | OK | działa | — | — |
| Slash POWER SLASH (20 / 300) | nie działa (poz. 2–5) | Poziom 1 odblokowuje skill (działa). Poziomy 2–5 („+10% per level”, 280 Diamentów) nic nie dają: do walki idzie samo id | :79; SkillSloty.server.luau:47-59; SerwerStanu.server.luau:1057-1086 | do decyzji (A): max = 1 i zwrot Diamentów albo podpięcie poziomów w silniku |
| Block SHIELD BLOCK (20 / 300) | rozjazd + nie działa | W silniku pasywka `mur_tarczy`: blok +4,2% i Pancerz +15,7%, stała siła. Drzewko: „Shield block chance +2% per level”, 5 poziomów | :80; DaneStanu.luau:112; SkilleDane.luau:7 | opis „Passive: +4.2% block, +15.7% Armor”, max = 1 (jak inne pasywki) |
| Crush CRUSHING BLOW (20 / 300) | nie działa (poz. 2–5) | jak Slash | :81 | jak Slash |
| Stone STONE SKIN (25 / 375) | nie działa (poz. 2–5) | jak Slash (350 Diamentów na nic) | :82 | jak Slash |
| Cry WAR CRY (25 / 375) | rozjazd + nie działa | W silniku pasywka `furia` („Furia”): zwykłe ciosy +10,8%, stała siła. Drzewko: „War Cry damage boost +5% per level”. Nazwa „War Cry” sugeruje okrzyk, a to pasywka | :83; DaneStanu.luau:108; SkilleDane.luau:8 | opis „Passive: stronger basic hits (+10.8%)”, max = 1; nazwa do decyzji |
| Colossus COLOSSUS (25) | OK | „more life and damage all fight” = życie +4%, obrażenia +2% (bez liczb w opisie) | :84; DaneStanu.luau:109 | liczby w karcie z SkilleDane (niżej) |
| Render ARMOR RENDER (25) | OK | „strips 12% enemy Armor” = pancerz_wroga −0,12 | :85; DaneStanu.luau:116 | — |
| Rhythm BATTLE RHYTHM (30) | OK | „faster mana” = mana +10% i +15 na start | :86; :107 | — |
| Dive DIVE STRIKE (20 / 300) | nie działa (poz. 2–5) | jak Slash | :88 | jak Slash |
| Agility AGILITY (20) | OK | unik +7,1% | :89; :119 | — |
| Poison POISON ARROW (20 / 300) | nie działa (poz. 2–5) | jak Slash | :90 | jak Slash |
| Focus FOCUS (25 / 375) | nie działa (poz. 2–5) | jak Slash | :91 | jak Slash |
| Eye HUNTER'S EYE (25) | OK (słaby) | „more and stronger crits” = krytyk +0,7% i obrażenia krytyczne +2,5%, prawie niezauważalne | :92; :113 | balans (poza zakresem) |
| Rush ADRENALINE (25) | OK | jak Battle Rhythm | :93; :115 | — |
| Flurry FLURRY (25) | OK | zwykłe ciosy +13,4% | :94; :117 | — |
| Fireball FIREBALL (20 / 300) | nie działa (poz. 2–5) | jak Slash | :96 | jak Slash |
| Flow MANA FLOW (20) | OK | jak Battle Rhythm | :97; :114 | — |
| Ice ICE BOLT (20 / 300) | nie działa (poz. 2–5) | jak Slash | :98 | jak Slash |
| Barrier BARRIER (25 / 375) | nie działa (poz. 2–5) | jak Slash | :99 | jak Slash |
| Venom TOXIC STACKS (25) | OK | +4 stosy, trucizna +42,7% | :100; :110 | — |
| Focused FOCUSED MAGIC (25) | OK | moc umiejętności +2,5% | :101; :118 | — |
| Missile MAGIC MISSILE (25) | OK | zwykłe ataki +11,7%; nazwa brzmi jak czar aktywny | :102; :111 | — |
| Pets_Root PETS (10) | OK | — | :110 | — |
| Fast FAST HATCH (15 / 90, 3 poz.) | OK | −1 kliknięcie na poziom, 5 → 2. Opis nie mówi „per level” ani ile teraz | :115; JajkoKoroweClient.client.luau:682-686 | „-1 click per level (now 3 clicks)” |
| Double DOUBLE HATCH (15) | OK | 2 jajka na raz, gracz płaci za oba; jajka pękają po kolei | :116; JajkoKorowe.server.luau:103-105,255-260 | opis „Buy 2 eggs at once” (żeby nikt nie myślał, że drugie jest gratis) |
| Triple TRIPLE HATCH (20) | OK | 3 jajka (suma EggMulti = 2) | :117 | jak wyżej, „Buy 3 eggs at once” |
| Lucky LUCKY EGGS (SOON) | nie działa | Brak odbiorcy `ST_EggLuck`. Lepsze szanse kupowane walutą, którą da się kupić za Robuxy: pokazywane szanse muszą uwzględniać premię (płatny los) | :118; Pytania 144 | do decyzji (C) |
| Auto AUTO HATCH (SOON) | nie działa | brak mechaniki | :119 | do decyzji (C) |
| Bag1 PET BAG I (15 / 225, +10) | OK | Magazyn +10 na poziom (50 → 100). Opis „+10 pet storage” bez „per level”. Bazę 50 trzymają trzy kopie stałej | :125,154; JajkoKorowe.server.luau:206,246-252; OknoPetow.server.luau:116 | „+10 pet storage per level (now +20)” |
| Slot PET SLOT (SOON) | nie działa | Gra ma jednego aktywnego peta, więc mechaniki brak | :126; LogikaStanu.luau:348 | do decyzji (C) |
| Bag2 PET BAG II (20 / 300, +20) | OK | jak Bag1 (do 200) | :127 | jak Bag1 |
| House BIGGER PEN (SOON) | nie działa | Zagroda ma na stałe 5 miejsc („najwyżej 5 petów”); D-153 (propozycja) przewidywała ulepszenie u Jagody | :128; DanePetow.luau:1457-1465 | do decyzji (C) |
| Fish1 FISH FEAST (SOON) | nie działa | Dochód zagrody istnieje (Rybki/s), ale `ST_FishIncome` nikt nie czyta. Ikona: rybka ze złotymi monetami | :134; DanePetow.luau:336 | do decyzji (C): łatwe do podpięcia (D-275) |
| Cheap EGG DEAL (SOON) | nie działa | Cena jajka jest u Karola, `ST_EggDiscount` nikt nie czyta. Ikona z napisem „2%” jest wypalona w grafice (cena za poziom może się zmienić) | :135 | do decyzji (C) |

Odwołania do usuniętych rzeczy: w danych nie ma węzłów sklepu z bronią, sklepu magicznego ani kowala. Nieaktualny jest sejf: `B&C/UI/Okno drzewka umiejętności.md` (wiersz 18: Income „Złota, EXP i Diamentów”; wiersz 48: „Gold I–II … Treasure (Złoto…)”; wiersz 253: „Quest Gold, Gems, Offline”, czyli węzły, których już nie ma; wiersz 255: „4 pasywki”, a Wojownik ma 5) oraz `B&C/Gra/Drzewko umiejętności postaci.md` (wiersze 30-31 i 69: Złoto, Diamenty z łupu, Quest Gold i Offline).

## Do zrobienia od razu (tanie, bez decyzji)
1. Opisy statystyk zgodne z D-267: „+2% STR per level (min. +1)”, a linia NOW z atrybutu `STP_<stat>` („NOW +5 STR”); ALL STATS: „+1 to all stats per level”. Pliki: `SkillTreeData.describe`, `SkillTreeClient` (tooltip, wiersze 366-373).
2. `SKROTY` w kliencie uzupełnić o `ARMOR = "ARM"` (D-252).
3. „EXP” → „XP” w nazwach i opisach (EXP I/II, LABELS.Exp, opis Treasure), bo gra wszędzie pisze XP.
4. SHIELD BLOCK i WAR CRY: max = 1 i opis z prawdziwych liczb silnika („Passive: +4.2% block, +15.7% Armor”, „Passive: stronger basic hits +10.8%”). Uwaga: kto ma już poziomy 2–5, straci je przy wczytaniu (`czyste` przycina do max), więc razem z tym trzeba zrobić zwrot Diamentów z pkt A.
5. Karta pasywek i umiejętności: liczby z `src/shared/SkilleDane.luau` (np. „Max HP +4%, Damage +2%”) zamiast ogólników. Dane już są, korzysta z nich okno ekwipunku.
6. Jajka i magazyn: „per level” i stan obecny w opisach Fast Hatch i Pet Bag; Double/Triple jako „Buy 2/3 eggs at once”.
7. Sejf: poprawić cztery miejsca wymienione wyżej (Okno drzewka umiejętności, wiersze 18, 48, 253, 255; Drzewko umiejętności postaci, wiersze 30-31 i 69).
(Zmianę Złoto → Rybki w nazwach GOLD I/II i TREASURE wpisałem do decyzji B, bo nazwę wybiera Paweł. Sam opis „Gold from fights” → „Fish from fights” można zmienić od razu: to wprost D-146.)

## Wymagają decyzji Pawła
**A. Poziomy 2–5 umiejętności aktywnych nic nie dają — co robimy?**
- Dziś: 9 umiejętności × 4 poziomy, które pobierają Diamenty bez efektu (Wojownik 1540, Zwiadowca i Mag po 910).
- (a) max = 1 i zwrot wydanych Diamentów przy wczytaniu profilu: tanie, uczciwe, od ręki.
- (b) podpiąć poziom w silniku (mnożnik obrażeń, tarczy lub siły na poziom w `SkillLoadoutSilnik` i stanie gracza; od D-275 wolno): więcej pracy, ale drzewko zyskuje głębię.
- Szczegóły: zdanie agenta (D-114): najpierw (a), bo dziś gracz płaci za nic, w tym potencjalnie Diamentami z Robuxów; (b) jako osobne zadanie po balansie.

**B. Nazwy węzłów dochodu po zmianie na Rybki (#7)**
- (a) FISH I / FISH II + TREASURE z opisem „Fish and XP from fights”;
- (b) FISH LOOT I / II + BIG CATCH;
- Kolizja: w zakładce PETS jest już FISH FEAST (Rybki z zagrody), inna zakładka, ale podobna nazwa.

**C. Sześć heksów SOON w zakładce PETS (pytanie 144 zamknięte, heksy zostały)**
- (a) podpiąć łatwe od ręki (Fish Feast → dochód zagrody, Egg Deal → cena jajka), resztę schować;
- (b) schować wszystkie sześć do czasu mechaniki;
- (c) zostawić SOON.
- Szczegóły: Pet Slot i Bigger Pen nie mają mechaniki (jeden aktywny pet, zagroda 5). Lucky Eggs wymaga pokazywania szans z premią (płatny los). Zdanie agenta: (a).

**D. TREASURE: dubel Gold + Exp czy coś własnego?**
- (a) zostaje „Fish and XP from fights”;
- (b) szansa na przedmiot lub składnik z walki (pasuje do skrzyni i D-056 „szczęście do dropu”), ale wymaga kodu w łupie.

**E. ALL STATS jest najmocniejszym węzłem (+1 do sześciu statystyk na rangę)**
- (a) tak zostaje (D-267 działa zgodnie z literą);
- (b) dla ALL STATS minimum +1 tylko co 2–3 rangi albo wyższa cena.

## Ikony do wymiany (bez generowania teraz)
- **HexGold** (złota moneta, Gold I i II) → rybka. Bez generacji można użyć istniejącej ikony waluty z HUD `CandyMenuRybka` (`rbxassetid://140692028894580`): spójne z HUD.
- **HexTreasure** (skrzynia pełna złotych monet) → skrzynia z rybkami (nowa grafika, albo zależnie od D) skrzynia z łupem lub przedmiotami.
- **HexFish** (Fish Feast: rybka plus dwie złote monety) → rybka bez monet (niski priorytet, heks i tak SOON).
- Do rozważenia: **HexEggDeal** ma wypalone „2%”: zostaje, dopóki cena za poziom to 2%.
- Pozostałe ikony pasują do działania; wszystkie id istnieją (`src/shared/SkillTreeIcons.luau`). Statystyki biorą ikony ze wspólnego arkusza, a HERO głowę kota (D-256).


## Powiązane
- [[Okno drzewka umiejętności]]
- [[Drzewko umiejętności postaci]]
- [[00 Start]]
