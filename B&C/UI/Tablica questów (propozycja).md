---
status: propozycja
tags: [ui, questy]
implementacja: w Studio na próbę, 2026-11-25 (polecenie Pawła, czeka na Karola)
---
# Tablica questów (propozycja)

Paweł 25.11.2026: tablica ogłoszeń w miasteczku ma być **tablicą questów** zamiast rankingu serwera. Gracz podchodzi, wciska E i w oknie wybiera questy; wybrane trafiają same do wysuwanej szuflady po prawej stronie [[HUD]].

## Opis
- **Dwa rodzaje:** DAILY — questy dzienne (zerują się o północy UTC) i GOALS — osiągnięcia (jednorazowe).
- **Wiersz questa:** nazwa, postęp (np. „Roll the dice 1/5”), nagroda w Rybkach albo Diamentach, przycisk.
- **TRACK / UNTRACK** przypina quest do szuflady (najwyżej 3 naraz). Postęp liczy się zawsze, także bez przypięcia.
- **CLAIM** wypłaca nagrodę gotowego questa (przez stan gracza Karola); potem wiersz jest wyszarzony jako DONE.
- Na tablicy w świecie zamiast rankingu wisi napis „QUEST BOARD”, a podpowiedź E mówi „Quests”.

## Questy na start (liczby robocze — do kalkulatora balansu)
| Dzienne | Cel | Nagroda |
|---|---|---|
| Forest Patrol — wygraj walki | 5 | 200 Rybek |
| Egg Hunter — wykluj jajka | 3 | 300 Rybek |
| Lucky Roll — rzuć kostką u mistrza gier | 5 | 150 Rybek |
| Fish Market — zarób Rybki | 500 | 3 Diamenty |
| Student — kup ulepszenie w drzewku | 1 | 2 Diamenty |

| Osiągnięcia | Cel | Nagroda |
|---|---|---|
| Rising Star — poziom | 5 | 10 Diamentów |
| Local Hero — poziom | 10 | 25 Diamentów |
| Monster Slayer — wygraj walki | 25 | 500 Rybek |
| Pet Collector — wykluj jajka | 10 | 15 Diamentów |
| Board Master — ukończ planszę mistrza gier | 1 | 10 Diamentów |
| Fish Tycoon — zarób Rybki | 5000 | 20 Diamentów |

### Nowe questy z 15.12.2026 (D-280, polecenie Karola „więcej questów”; liczby robocze agenta)
Nagrody wszystkich questów są w jednej tabeli `NAGRODY` w `src/server/Questy.server.luau` z dopiskiem „do przeliczenia przy optymalizacji (D-280, wstrzymana)”. Agent dobrał je w skali dzisiejszych dziennych i łupu walk (walka w Lesie 20–70 Rybek, Strażnik 150; wykucie 100 / 250 / 450 Rybek; sakwa 120 / 300 / 550), bez liczenia ekonomii — to nie jest decyzja.

| Nowe dzienne | Cel | Nagroda |
|---|---|---|
| Hot Iron — wykuj przedmioty | 3 | 200 Rybek |
| Whetstone — udane ulepszenia oceny | 3 | 150 Rybek |
| Guardian Hunt — pokonaj Strażnika krainy | 1 | 3 Diamenty |

| Nowe osiągnięcia (w oknie po kolei z resztą) | Cel | Nagroda |
|---|---|---|
| First Forge — pierwsze wykucie | 1 | 100 Rybek |
| Best Friend — załóż peta (okno petów) | 1 | 100 Rybek |
| Merchant — sprzedaj przedmiot (kuźnia albo biżuteria) | 1 | 100 Rybek |
| Spellbound — zaklęcie u maga | 1 | 150 Rybek |
| Treasure Pouch — otwórz sakwę biżuterii | 1 | 150 Rybek |
| Sharp Edge / Fine Steel / Masterwork — ulepsz do oceny C / B / A (albo wyżej) | 1 | 150 Rybek / 5 / 10 Diamentów |
| Forest / Swamp / Jungle Guardian — pokonaj Strażnika (atrybut zapisu `PokonalStraznika…`) | 1 | 10 / 15 / 20 Diamentów |
| Swamp / Jungle Explorer — wejdź do Bagna / Dżungli (atrybut zapisu `WidzialPrzelot…`) | 1 | 300 / 500 Rybek |
| Master Smith — wykuj przedmioty | 25 | 5 Diamentów |
| Forest / Swamp / Jungle Hunter — wygraj walki w krainie | 50 | 500 / 1000 / 1500 Rybek |
| Pet Master — wykluj jajka | 30 | 20 Diamentów |

Źródła postępu: serwer kuźni (wykucie, zaklęcie, udane ulepszenie z oceną docelową, sprzedaż), serwer biżuterii (sakwy, sprzedaż), okno petów (założenie), wyniki walk krain (wygrana w krainie, wygrana ze Strażnikiem) — każde przez `ServerStorage.QuestPostep`. Osiągnięcia z atrybutów zapisu (Strażnik, wejście do krainy) gracz, który już to zrobił, dostaje od razu.

## Czego dziś nie ma (ograniczenia próby)
- **Brak zapisu:** postęp, wybór i odebrane nagrody żyją do wyjścia z gry (pamięć serwera). Zapis dojdzie ze stanem gracza Karola.
- **Postęp z obserwacji atrybutów gracza**, bez zmian w plikach Karola: „wygrane walki” to wzrost XP albo poziomu, „zarobione Rybki” to przyrost Rybek z dowolnego źródła, jajka liczy tylko leśne jajo Pawła (inkubatory Karola nie). Pierwsze 10 s po wejściu nie liczy się (wtedy wczytuje się profil).
- **Tablica w świecie:** ranking Karola jest wyłączany tylko u gracza w czasie gry (obiekty Karola w Studio bez zmian); docelowo powinien to przełączyć jego pakiet bazaru — [[Pytania otwarte]] 105.
- **Kanon mówi inaczej:** [[Karczma (Questy)]] i D-034 opisują zadania na czas brane w karczmie. Tablica ich nie zastępuje ani nie zmienia — to osobna propozycja; jak je pogodzić: pytanie 105.
- Okno po angielsku; teksty questów wpisane w skrypcie serwera.

## Stan implementacji
- [x] 2026-11-25: serwer `src/server/Questy.server.luau`, okno `src/gui/OknoQuestow.model.json` (`tools/okno_questow_build_gui.py`) i `src/client/OknoQuestowClient.client.luau`, szuflada `src/client/QuestyClient.client.luau` (koniec przykładowych wpisów). W Play sprawdzone: otwarcie z tablicy, obie karty, TRACK (dwa questy w szufladzie), CLAIM (+3 Diamenty), postęp po rzucie kostką.
- [x] 2026-11-25: grafika z jednej generacji (`assets/raw/OknoQuestow/arkusz_v1.png`, `tools/okno_questow_ui.py`): okno, wiersz, dwie karty kategorii, dwa przyciski, dwie ikony — 11 plików w `assets/processed/OknoQuestow/`.
- [x] 2026-11-25: grafika wgrana do Roblox po „tak” Pawła (11 obrazów, ID w `assets/manifest.json`) i podpięta w oknie — sprawdzone w Play.
- [ ] Arkusz w Figmie: ramka makiety założona na stronie „HUD Buttons” (węzeł 58:130), obrazki wgrane; wiersze 2–5 i zrzut kontrolny czekają — Figma zablokowała dalsze operacje (limit planu Starter).
- [x] 2026-12-15 (D-280, agent Karola w pliku Pawła, w porozumieniu): 3 nowe dzienne i 18 nowych osiągnięć (tabela wyżej), nagrody w jednej tabeli; okno ma przewijaną listę wierszy (8 dziennych, 24 cele; dawniej 6 stałych wierszy — siódmy quest by się nie pokazał), kolejność: do odebrania, w toku, odebrane. Próba Play `tools/proba_questow.py` 7/7: pierwsze wykucie (broń sama w ręku) → First Forge i Hot Iron 1/3; atrybuty Strażnika Lasu i wejścia do Bagna → osiągnięcia gotowe; wygrana ze Strażnikiem → Guardian Hunt, Forest Patrol 1/5, Forest Hunter 1/50; udane ulepszenie do B → Sharp Edge i Fine Steel (Masterwork nie); odebrane 5 nowych questów (+100 Rybek, +10, +3, +5 Diamentów, +300 Rybek — dokładnie nagroda); lista GOALS przewija się na dół (24 wiersze).
- [ ] Telefon.
- [x] 2026-12-16 wieczór (D-292, uwagi Karola z gry; agent Karola w plikach Pawła): bez pigułki „TRACKED n/3” i bez napisu „New quests in …” — kafle DAILY i GOALS wypełniają lewą kolumnę; **zadania dzienne bez TRACK** (serwer odmawia „Daily quests don't need tracking”, stare zapisy tracą śledzone dzienne) — w toku bez przycisku, potem CLAIM i DONE; większy opis (komputer do 32 px projektu zamiast 23, 5 wierszy na ekran; telefon do 18 pkt zamiast 15, 2,8 wiersza); opisy „Reach level 5 / 10”. **Przyczyna drobnych opisów:** na komputerze opis miał `TextWrapped = false` przy `TextScaled` — Roblox zbija wtedy tekst do najmniejszego rozmiaru (pomiar w Studio: 6 px bez zawijania, 28 px z zawijaniem); zawijanie jest teraz włączone. **Wykrzyknik:** czerwone „!” na kaflu karty z zadaniem do odebrania, na zakładce szuflady questów (zamiast kropki z liczbą) i nad karczmarzem w karczmie — atrybut gracza `Wykrzyknik_Questy`, rysuje wspólny `src/client/Wykrzykniki.client.luau` (ten sam mechanizm dla petów: `Wykrzyknik_Pety`). Play 16.12 (dwie próby, 11/12): nagrody, odmowa TRACK na dziennym, bez TRACKED i licznika doby, dzienne bez TRACK (tylko CLAIM), „!” na kaflu GOALS, na zakładce szuflady i nad karczmarzem, odbiór MERCHANT +25, konsola czysta; większy opis wdrożony po próbach (sprawdzony pomiarem w Studio, nie w Play).
- [x] 2026-12-16 wieczór (D-292, Karol: „od razu z bomby wchodząc i odbierając achievementy mamy 677 rybek??”): mniejsze nagrody wczesnych celów — FIRST FORGE 25 (było 100), BEST FRIEND 25 (100), MERCHANT 25 (100), SPELLBOUND 50 (150), TREASURE POUCH 30 (150), SHARP EDGE 40 (150): razem **195 Rybek zamiast 750**; MONSTER SLAYER 300 (500); dzienne FOREST PATROL 120 (200), WHETSTONE 60 (150), EGG HUNTER 200 (300). Rybki startowe ustawia osobno poradnik (D-292, „w poradniku nic za darmo”) — oba ustawienia razem decydują, ile gracz ma po pierwszych minutach.
- [x] 2026-12-26 (agent Karola, uwagi Karola z telefonu): wiersz to gładka płytka z jednym obrysem (dawna grafika rozpadała się na wysokich wierszach telefonu i przecinała medal), medal mieści się w wierszu, DONE to biała pigułka zabarwiona na szaro z większym ptaszkiem. W Studio
- [x] 2026-12-23 (D-330, Karol: „z zerowymi questami do odchaczenia”): w samouczku postęp questów się nie liczy, a CLAIM odpowiada „Finish the tutorial first!”; przypinanie celów działa. Opis FIRST FORGE brzmi teraz „Forge an item”, bo pierwsze wykucie z samouczka się nie liczy.

## Wersja Candy Sky (makieta 9.12.2026, propozycja — pytanie 199)
Makieta `assets/makiety/candy-sky/25_questy.jpg` (raport `r-20261209-002059-4faf`): układ i napisy jak w dzisiejszym oknie, nowa skórka — okno Candy Sky z żółtym banerem QUEST BOARD, duże kafle DAILY / GOALS po lewej, białe wiersze z paskiem postępu, nagrodą (Rybki, Diamenty) i przyciskiem w kolorze stanu (TRACK zielony, UNTRACK niebieski, CLAIM żółty, DONE szary). W grze nic się nie zmieniło.

## Powiązane
- [[HUD]] · [[Karczma (Questy)]] · [[Pytania otwarte]] · [[Dziennik zmian]]
