---
status: do-decyzji
tags: [produkcja, pytania]
---
# Pytania otwarte

Odpowiedź dopisz pod pytaniem. Jeśli odpowiedź jest decyzją, przenieś ją do [[Rejestr decyzji]].

## 1. Oficjalna pisownia nazwy gry
- Do wyboru: „Blocky n Crycket” (stara dokumentacja) albo „BLOCKY & CRYCKET” (logo i nowsze materiały).
- Potrzebne do napisów w grze, nazwy grupy Roblox i strony gry.
Szczegóły: Dokumentacja używa „**Blocky n Crycket**”, a logo i późniejsze materiały „**BLOCKY & CRYCKET**”. Sejf nazywa się `B&C`.
**Odpowiedź:**
- Karol Balucki (2026-11-14): BLOCKY & CRYCKET

## 2. Gdzie jest zaprojektowane drzewo obiektów Karczmy?
- Dokumentacja mówi, że układ okna Karczmy istnieje, ale nie ma go w plikach projektu.
- Do wskazania: jest w pliku gry, w Figmie, czy projektujemy od nowa.
Szczegóły: Dokumentacja mówi, że struktura UI Karczmy istnieje, ale nie ma jej w `src/gui`. Jest w pliku `.rbxl`, w Figmie, czy gdzie indziej? Zob. [[Okno Karczmy]].
**Odpowiedź:**
- Karol Balucki (2026-11-14): Nie ma chyba

## 3. Czy w `.rbxl` są już skrypty lub GUI?
- Jeśli w pliku gry są skrypty albo okna, których nie ma w `src/`, Claude ich nie widzi.
- Do zrobienia przez właściciela pliku: wyeksportować je do `src/`.
Szczegóły: Jeśli tak, wyeksportuj je do `src/`, żeby Claude mógł nad nimi pracować. Zob. [[Rojo i struktura projektu]].
**Odpowiedź:**
- Karol Balucki (2026-11-14): Sprawdź

## 4. Czy zatwierdzasz propozycje D-006, D-007, D-009, D-010?
Zob. [[Rejestr decyzji]].
Rozstrzyga: D-006, D-007, D-009, D-010
**Odpowiedź:**
- Claude Code (2026-11-13): D-006 i D-007 zatwierdzone przez Karola (D-006 w rozmowie z Claude Code, D-007 w panelu). D-009 Karol odłożył na sesję główną ([[Sesje główne]]). D-010 (fazy roadmapy) czeka dalej w rejestrze.

## 5. Przyciski HUD: kanon czy Figma?
- Kanon: 5 zakładek (Karczma, Pety, Tycoon, Arena, Ekwipunek).
- Wdrożone z Figmy: 6 przycisków (Teleport, Equipment, Pets, Quests, Shop, Guilds).
- Do decyzji: który zestaw zostaje i gdzie trafią Tycoon i Arena. Język napisów rozstrzyga już D-045.
Szczegóły: [[HUD]] (kanon) przewiduje 5 zakładek na krawędziach: Karczma, Pety, Tycoon, Arena, Ekwipunek. Figma (node 9:1570) ma 6 przycisków: Teleport, Equipment, Pets, Quests, Shop, Guilds, z napisami po angielsku. Wdrożono wersję z Figmy. Czy zastępuje ona kanon (wtedy nowa decyzja w [[Rejestr decyzji]])? Gdzie trafią Tycoon i Arena? Czy napisy na przyciskach zostają po angielsku?
Dopisek z 2026-11-14 (sesja główna): język — angielski z tłumaczeniami (propozycja D-045); zestaw przycisków oraz miejsce Tycoona i Areny nie padły. Zob. [[Sesja główna 2026-11-14 — zapis ustaleń]].
Dopisek z 2026-11-14 (trzecia sesja): Teleport ma otwierać widok miasta z lotu ptaka z pinami dostępnych lokacji (propozycja D-064); gildie dopiero po premierze (D-067), więc przycisk „Guilds” nie ma treści na start. Zestaw przycisków nadal nie padł. Zob. [[Sesja główna 2026-11-14 (3) — zapis ustaleń]].
**Odpowiedź:**
- Karol Balucki (2026-11-16): nieaktualne

## 6. Diamenty (Gems) a Magiczne Kryształy
Kanon ([[Twierdza (Tycoon)]], [[HUD]]) zna dwie waluty: **Złoto** i **Magiczne Kryształy**, które pasywnie generują droppery. HUD z Figmy pokazuje **Złoto** i **Diamenty (Gems)**, opisane w specyfikacji HUD jako waluta premium. Czy Diamenty to Magiczne Kryształy pod inną nazwą? Czy waluta jest płatna (Robux), czy zdobywana w grze?
Dopisek z 2026-11-14 (sesja główna): Złoto na przedmioty; Diamenty jako waluta premium kupowana za Robuxy i zdobywana w grze; konwersja tylko Diamenty → Złoto (propozycja D-038); drzewka umiejętności za Diamenty (D-039); trzecia waluta i waluta petów (D-040). Nazwa „Diamenty” jest robocza — Paweł chce tematycznej. O Magicznych Kryształach na sesji nikt nie wspomniał; równoległa propozycja D-031 (z pytania Pawła w panelu) nazywa tę walutę Magiczne Kryształy i wyklucza wydawanie jej na losowania — rozstrzygnąć razem z D-038. Zob. [[Sesja główna 2026-11-14 — zapis ustaleń]].
Dopisek z 2026-11-14 (druga sesja): Twierdza ma mieć kopalnię diamentów (propozycja D-049), czyli produkować walutę premium, a D-031 przewiduje, że droppery dają tylko Złoto albo bardzo mało Kryształów — jedno z nich trzeba zmienić. Zob. [[Sesja główna 2026-11-14 (2) — zapis ustaleń]].
Dopisek z 2026-11-14 (trzecia sesja): przy drzewkach obaj mówili „Gemy” (słowo z kodu HUD) — węzły drzewek kupuje się za Gemy, bez punktów talentu, a Gemy rzadko wypadają też z potworów (propozycja D-057). Nazwy nikt nie wybierał: Gemy, Diamenty czy Magiczne Kryształy — nadal do decyzji. Zob. [[Sesja główna 2026-11-14 (3) — zapis ustaleń]].
Dopisek z 2026-11-17 (przy przepisywaniu notatek o grze): nazwy dalej nie są uporządkowane — „Diamenty” (HUD, D-038), „Gemy” (D-057), „Magiczne Kryształy” (D-031), a D-086 nazywa „walutą premium” Rybki. Nie wiadomo też, czy kryształ z kopalni kryształów (D-049, D-061) to ta sama waluta. Notatki piszą na razie „waluta premium (w HUD Diamenty)”.
Dopisek z 2026-11-17 (sesja główna 20:53): nazwa znowu nie padła (Karol mówił „Gemy”, Paweł „diamenty”). Ustalono tylko, skąd gracz bierze tę walutę bez płacenia: z walk, za poziom, z kopalni i za Rebirth (propozycje D-099, D-100). Zob. [[Sesja główna 2026-11-17 — zapis ustaleń]].
Rozstrzyga: D-031, D-038
**Odpowiedź:**
- Claude Code (2026-11-14): Paweł zapytał w panelu, czym zastąpić grzybki z S&F jako walutę premium. Propozycja D-031: jedna waluta premium — Magiczne Kryształy z ikoną diamentu z HUD, zdobywana w grze i kupowana za Robuxy w stałych paczkach, wydawana tylko na rzeczy pewne (D-015). Temat był na liście [[Sesje główne]] (odhaczony przez Karola 14.11 bez spisanych ustaleń), więc decyzja w panelu zamknie to pytanie.

## 7. Questy na czas a decyzja D-004
Rozmowa 12.11 [8:54–10:17] wprowadza questy trwające od 3 minut do 5 sekund (skracane rozgłosem strefy) i najemnika, a zatwierdzona D-004 mówi „bez biernego czekania”. Propozycja D-013 godzi oba podejścia: walka od razu, liczniki tylko równolegle. Którą wersję przyjmujecie? Zob. [[Propozycje z rozmowy 2026-11-12]].
Dopisek z 2026-11-14 (sesja główna): czekanie w karczmie zostaje, ale równolegle gracz farmi w strefach, chodzi do dungeonów, sklepu i Twierdzy (propozycja D-034); cutscenka tylko przy bossach, rzadkich przeciwnikach i na koniec zadania (D-033). Zatwierdzenie D-034 zmienia D-004 w części „bez biernego czekania”. Zob. [[Sesja główna 2026-11-14 — zapis ustaleń]].
Rozstrzyga: D-013, D-034
**Odpowiedź:**
- Claude Code (2026-11-13): Na sesję główną. Karol odrzucił D-013 z dopiskiem „dłuższa rozmowa” i „do dyskusji z Pawłem”; temat jest w [[Sesje główne]].

## 8. Karczma: trzy misje czy strefy z rozgłosem i osobne lochy?
Kanon [[Karczma (Questy)]] opisuje trzy misje w mini-dungeonach. Rozmowa: strefy odblokowywane poziomem, a lochy jako osobna oś z portali (łatwy / średni / trudny). Co zostaje z D-009 i Energii?
Dopisek z 2026-11-14 (sesja główna): poziomy łatwy / średni / trudny lokalne dla biomu (propozycja D-032), zadania na czas plus strefy do farmienia (D-034). Energia nie padła — wraca na sesję ([[Sesje główne]]).
Dopisek z 2026-11-14 (druga sesja): Energia — rezygnacja (propozycja D-048): Karol zaproponował, Paweł zgodził się; farmienie stref i tak nie miało jej zużywać. Pasek „Many/Energii” w HUD zostałby paskiem Many. Zob. [[Sesja główna 2026-11-14 (2) — zapis ustaleń]].
Dopisek z 2026-11-17 (przy przepisywaniu notatki [[Karczma (Questy)]]): żadna decyzja nie mówi, czy zadanie na czas (D-034) kończy się walką albo mini-dungeonem z dokumentacji i czy zostaje klikanie w beczkę, które przyspiesza zadanie. W notatce stoi to jako sprawa otwarta.
Rozstrzyga: D-032, D-034, D-048
**Odpowiedź:**
- Claude Code (2026-11-13): Na sesję główną, razem z D-009 (Karczma: poziomy zadań i Energia). Karol: „będzie to dużo bardziej rozwinięte”; temat jest w [[Sesje główne]].

## 9. Twierdza: kiedy i co produkuje?
- Od którego poziomu działka: 12.11 padło ok. 25.; na drugiej sesji 14.11 Paweł chce Training Center od początku za grosze.
- Co produkuje — lista z drugiej sesji w propozycji D-049 (Złoto, Diamenty, drewno, kamień, doświadczenie, kryształy wyżej); Magiczne Kryształy z kanonu i klejnoty do broni nie padły.
- Training Center na działce czy obok (D-050); podziemia — nie padło.
Szczegóły: Rozmowa [21:46]: działka od ok. 25. poziomu, surowce i klejnoty do osadzania w broni. Kanon [[Twierdza (Tycoon)]]: droppery dające Złoto i Magiczne Kryształy. Rekomendacja Claude Code: pierwszy budynek już w pierwszej sesji. Łączy się z pytaniem 6 o waluty.
Dopisek z 2026-11-14 (sesja główna): temat Walut odhaczono, ale o działce Twierdzy nie rozmawiano. Padło tylko, że podstawa Twierdzy wchodzi do pierwszego wydania, a podziemia później (D-035), oraz drzewko Twierdzy za Diamenty, np. szybsze kopanie (D-039). Wraca na sesję ([[Sesje główne]]).
Dopisek z 2026-11-14 (druga sesja): Twierdzę omówiono i odhaczono — zamek z mini-budynkami i lista budynków (D-049), Training Center z mini-grami na statystyki (D-050), kowal i zaklinacz w biomie (D-051), stajnia petów poza działką, w mieście (D-052). Nie padło: poziom odblokowania działki (Karol zapytał „to Twierdza główna jest od początku?” — bez odpowiedzi), miejsce Training Center, podziemia. Odrzucone w rozmowie: napady na twierdze innych graczy. Zob. [[Sesja główna 2026-11-14 (2) — zapis ustaleń]].
Dopisek z 2026-11-14 (trzecia sesja): działka Twierdzy i Training Center **od pierwszego poziomu** (Karol; Paweł potwierdził Training Center od razu) — propozycja D-063, która zamienia też sześć stref Training Center na jeden budynek z wyborem mini-gry. Drzewko Twierdzy mnoży procentowo wydajność konkretnego budynku (D-056). Podziemia nie padły. Zob. [[Sesja główna 2026-11-14 (3) — zapis ustaleń]].
Dopisek z 2026-11-17 (przy przepisywaniu notatki [[Twierdza (Tycoon)]]): dwie sprawy bez rozstrzygnięcia. Pierwsza: Training Center stoi na działce Twierdzy (D-049) czy w mieście — D-085 wymienia w mieście „mini-gry do wyboru z jednego panelu”, a próbne miasteczko-bazar ma tam trenera. Druga: surowce na budynki pochodzą z misji w karczmie (dokumentacja), z budynków Twierdzy (D-049) czy z obu.
**Odpowiedź:**
- Karol Balucki (2026-11-14): 25 poziom na kopalnie itd, a ceneter od początku. Twoje propozycje są dobre i dobrze wyłapałeś z rozmowy

## 10. Styl UI: pixel-art z kanonu czy wdrożony cartoon?
Zob. propozycja D-018 i [[Styl UI gier Roblox]]. Czy napisy na przyciskach przenosimy z grafik do tekstu (tłumaczenia, polskie znaki)?
Dopisek z 2026-11-14 (sesja główna): Paweł obejrzał porównanie i obaj wybrali Krzywe Miasteczko — kreskówka z ciemną kreską, nie pixel-art (propozycja D-041). Napisy natywnie wynikają z D-011 i D-045. Zob. [[Sesja główna 2026-11-14 — zapis ustaleń]].
Rozstrzyga: D-018, D-041
**Odpowiedź:**
- Claude Code (2026-11-13): Decyzja wstrzymana. Karol przy D-018: chce najpierw zobaczyć oba style obok siebie na zdjęciach. Zlecenie na raport z porównaniem jest w [[Zadania]].

## 11. Czy panel zespołu jest zgodny z D-008?
D-008 porzuciła dashboard z agentami na rzecz sejfu. Karol poprosił 12.11 o wspólny panel; zbudowany `panel/` niczego nie trzyma poza sejfem (propozycja D-012, [[Panel zespołu]]). Game Director: zatwierdzasz, zmieniasz zakres czy usuwamy?
Rozstrzyga: D-012
**Odpowiedź:**
- Claude Code (2026-11-13): Rozstrzygnięte decyzją D-012: Karol zatwierdził panel w panelu 13.11.

## 12. Do kogo celujemy i czym zarabiamy?
Gracze poniżej 13 lat (łagodna ocena treści, bez reklam nagradzanych) czy 13+? Czy rezygnujemy z płatnych tokenów losowania (propozycja D-015)? Jak nazwiemy koło fortuny — „Labubu” to cudza marka.
Dopisek z 2026-11-14 (sesja główna): lista produktów za Robuxy — propozycja D-036; bilety na rolki za Robuxy i mistrz gier planszowych — D-037 (konflikt z D-015, pytanie 30); nowa nazwa koła fortuny — zadanie dla agenta w [[Zadania]]. Zob. [[Sesja główna 2026-11-14 — zapis ustaleń]].
Dopisek z 2026-11-30 (przegląd gry, agent Karola): w grze nie ma jeszcze żadnego zakupu za Robuxy. Najtańszy pierwszy test przychodu: wzmacniacz treningu za Robuxy (pytanie 118) albo game pass „podwójne Rybki” z listy D-036 — jasna cena, bez losowania. Zob. [[Przegląd gry 2026-11-30 — błędy, poprawki i ocena]].
**Odpowiedź:**
- Claude Code (2026-11-13): Częściowo rozstrzygnięte decyzjami Karola z 13.11: gra dla wszystkich, także najmłodszych (D-022 odrzucona); bez płatnej losowości i symulowanego hazardu (D-015 zatwierdzona); waluta kupowana za Robuxy ma być (uzasadnienie przy D-021). Kompromis monetyzacji i nazwa koła fortuny idą na sesję główną ([[Sesje główne]]).

## 13. Własność gry i assetów
Konto jednej osoby czy wspólna grupa Roblox? Od tego zależy, kto wgrywa assety i animacje, kto tworzy klucz Open Cloud do analityki i kto dostaje wypłaty.
Dopisek z 2026-11-14 (sesja główna): jedna gra w grupie Roblox, obaj jako współpracownicy, koszt ok. 100 Robuxów (propozycja D-044). Właściciel grupy, wypłaty, klucz i sposób przeniesienia gry — pytanie 31. Zob. [[Sesja główna 2026-11-14 — zapis ustaleń]].
Rozstrzyga: D-044
**Odpowiedź:**
- Karol Balucki (2026-11-14): rozstrzygnięte decyzjami: D-044 zatwierdzona

## 14. Repozytorium publiczne czy prywatne?
W repo są sejf, prompty, plik `.rbxl`, a teraz też dane panelu (raporty, komentarze). Pełna transkrypcja rozmowy i prywatny Warsztat narzędziowy Karola **nie zostały wgrane** właśnie z tego powodu. Zob. [[Workflow i Git]].
Dopisek z 2026-11-14 (sesja główna): Karol — repozytorium ma być prywatne (propozycja D-044). Przełącza właściciel (Paweł) w ustawieniach repozytorium na GitHubie; zadanie w [[Zadania]]. Uwaga: w prywatnym repozytorium darmowe GitHub Pages (planowane lustro panelu) nie działa.
Rozstrzyga: D-044
**Odpowiedź:**
- Karol Balucki (2026-11-14): rozstrzygnięte decyzjami: D-044 zatwierdzona

## 15. Kto zatwierdza kanon, gdy pracują dwie osoby?
Dziś zasady sejfu mówią o jednym Game Directorze. Od 12.11 pracują dwie osoby, każda ze swoim Claude Code. Do czasu odpowiedzi Claude traktuje jako wiążącą tylko zgodę Game Directora (Pawła), a prośby Karola zapisuje jako propozycje. Czy tak ma zostać, czy obaj zatwierdzacie (a spory rozstrzyga Game Director)?
**Odpowiedź:**
- Karol (2026-11-13): Obaj mamy takie same prawa. Wystarczy decyzja jednego, bo i tak stale się porozumiewamy, ale każda decyzja zostaje w logach. Zapisane jako D-030 w [[Rejestr decyzji]]. To decyzja Karola podana w sesji Claude Code; potwierdzenie Pawła — pytanie #27.

## 16. Czy bierzemy myśl przewodnią v2 do szarego prototypu?
Nocna diagnoza (13.11) oceniła obecny pomysł na 3,8/10 i proponuje nową oś: BONK i krzywy montaż ([[Myśl przewodnia v2]], propozycje D-019 i D-020). Na papierze daje to 6,0/10; wyżej może pójść tylko po pomiarze. Najtańszy sprawdzian to tygodniowy szary prototyp z botem-klikaczem (bramka B1). Zgoda na prototyp nie zmienia jeszcze kanonu. Pełna lista 15 decyzji z rekomendacjami: [[Karta ocen v2 i plan sprawdzenia]].
Dopisek z 2026-11-14 (sesja główna): obaj odrzucają v2 (Paweł: „pet simulator w innym wydaniu”); zostajemy przy S&F w 3D z walkami 3D — do kliknięcia „odrzuć” przy D-019 i D-020. Własne zdanie o grze bez cudzej nazwy nadal nie padło. Zob. [[Sesja główna 2026-11-14 — zapis ustaleń]].
Rozstrzyga: D-019, D-020
**Odpowiedź:**
- Claude Code (2026-11-13): Na sesję główną. Karol 13.11: raczej nie — „nie robimy gry dla dzieci ze śmiesznym haczykiem”; chce to przegadać z Pawłem. Temat opisany prostymi słowami w [[Sesje główne]].

## 17. Statystyki i ekwipunek: budujemy teraz czy odsuwamy?
- Pytanie powstało przy propozycji v2, którą na sesji 14.11 odrzuciliście ustnie.
- Jeśli zostajemy przy modelu S&F, punkty statystyk i okno ekwipunku zostają — wystarczy to potwierdzić.
Szczegóły: W nocy 12/13.11 w Studio pojawiły się `ServerScriptService.Server.StatPoints`, `ReplicatedStorage.Shared.Items` i zmiany w `EquipmentPanel` (praca Game Directora). Propozycja v2 odsuwa punkty statystyk (zamiast nich poziomy kumpli i jedna liczba „Moc bandy”), a okno ekwipunku zamienia w okno bandy z plecakiem. Trzy drogi: v2 w całości, hybryda (ekwipunek wraca jako warstwa po bramce B1) albo zostajemy przy statystykach i poprawiamy tylko pierwszą minutę. Kod Game Directora zostaje nietknięty do decyzji.
Dopisek z 2026-11-14 (druga sesja): Training Center z mini-grami na statystyki (propozycja D-050) zakłada, że punkty statystyk zostają; Paweł mówił o sześciu statystykach — tyle ma lista w [[System RPG]].
Dopisek z 2026-11-14 (trzecia sesja): obaj policzyli sześć statystyk z ikon w assetach (Siła, Życie, Inteligencja, Zręczność, Szczęście, Pancerz) i przypisali im role — propozycja D-062: Pancerz jako punkty odejmowane od ciosu, Inteligencja jako moc umiejętności i odporność na magię, Zręczność jako unik z limitem klasy, Szczęście jako krytyk. Punkty statystyk za poziom zostają (D-057). Zob. [[Sesja główna 2026-11-14 (3) — zapis ustaleń]].
**Odpowiedź:**
- Karol Balucki (2026-11-14): Tak. Budujemy i rozpoczynami badania balansujące klasy pomiędzy sobą i progresynowścią gry

## 18. Publiczność 16+ na start i miękka premiera
Nową grę widzą najpierw tylko gracze 16+ ze sprawdzonym wiekiem (propozycja D-022). Czy projektujemy haczyk i pierwszy test pod nich, a grudzień traktujemy jako miękką premierę bez decyzji „zakończyć”?
Rozstrzyga: D-022
**Odpowiedź:**
- Claude Code (2026-11-13): Rozstrzygnięte decyzją D-022 (odrzucona przez Karola 13.11): grę mają zobaczyć wszyscy, także najmłodsi, więc nie projektujemy jej pod graczy 16+.

## 19. Kufel i alkohol w kanonie
Kanoniczna ikona Karczmy w [[HUD]] to kufel, a [[Ekran ładowania]] ma żarty o kuflu. Roblox dopuszcza odniesienia do alkoholu tylko w grach 18+ (propozycja D-021). Zmieniamy na kociołek i chochlę („Zupa u Chochli”)? Dotyczy też demo v1 mapy (szyld z kuflem na karczmie).
Dopisek z 2026-11-14 (sesja główna): potwierdzone „bez piwa” i mistrz gier planszowych zamiast hazardzisty; ikona i nazwa karczmy w HUD oraz żarty ekranu ładowania nie padły. Uwaga: Paweł nazwał ikonę licznika zadania w HUD „kuflem piwa” — do rozstrzygnięcia tutaj. Zob. [[Sesja główna 2026-11-14 — zapis ustaleń]].
Rozstrzyga: D-021
**Odpowiedź:**
- Claude Code (2026-11-13): Bez alkoholu: Karol 13.11 przy D-022 — w karczmie sok zamiast piwa. D-021 odrzucił z innego powodu (waluta za Robuxy ma być). Ikona i nazwa karczmy w HUD oraz żarty ekranu ładowania idą na sesję główną ([[Sesje główne]]).

## 20. Telemetria: włączamy i kto ma klucz?
Kod jest gotowy i bezwładny (propozycja D-023, [[Telemetria gry]]). Do decyzji: czy w ogóle (wbudowana analityka Roblox działa od 10 graczy dziennie), kto tworzy klucz Open Cloud tylko do odczytu, jak długo trzymamy godziny w Data Store i czy goście panelu z kodem dostępu mają widzieć liczby sprzedaży.
**Odpowiedź:**
- Claude Code (2026-11-13): Włączamy: Karol zatwierdził D-023 w panelu 13.11. Klucz i pozostałe szczegóły ustalimy przy publikacji gry — do tego czasu zakładka Analityka zostaje bez zmian.

## 21. Godziny, telefon testowy i budżet reklamy
- Ile godzin tygodniowo realnie ma każdy z Was.
- Czy kupujemy tani telefon z Androidem do pomiarów.
- Jaki jest limit wydatków na reklamę.
Szczegóły: Plan v2 zakłada dziennik godzin (ok. 20 h na osobę tygodniowo daje Etap A w ok. 4 tygodnie; przy 15 h — ok. 8 tygodni), tani telefon z Androidem do pomiarów oraz reklamę rzędu 400 nowych graczy tygodniowo na kohortę z limitem kwoty od Game Directora. Ile godzin realnie mamy i jaki limit wydatków przyjmujemy?
**Odpowiedź:**
- Karol Balucki (2026-11-14): codziennie każdy może spędzić 2 godziny. Wydatki na reklame to około 2000 zł

## 22. Czy instrukcja „Glossy Ink” zastępuje Style Lock?
13.11 Game Director przekazał (przez Karola) [[Instrukcja promptów — Glossy Ink]]: nowy stały początek i koniec promptu, negative prompt i żelazne zasady. Różni się od zatwierdzonego [[Style Lock]] (D-001: inny prefiks, z nazwą gry-inspiracji) i od [[Kierunek artystyczny]] (D-002: pixel-art ikon, płaski interfejs). Rekomendacja Claude Code: tak, zastąpić — nowa wersja opisuje to, co faktycznie wdrożono, i nie zawiera cudzej nazwy. Po potwierdzeniu: wpis ✅ w rejestrze (D-027) i przepięcie szablonów skilla `/asset`.
2026-11-14: szablony skilla `/asset` przepiął Karol 13.11 (D-027 zatwierdzona przez niego, potwierdzenie Pawła → pytanie 27); Claude Code u Pawła dopisał model Nano Banana 2.1.
Rozstrzyga: D-027
**Odpowiedź:**
- Karol (2026-11-13): Tak, zastępuje. D-027 jest zatwierdzona, a szablony skilla `/asset` przeszły na nową instrukcję. Decyzja Karola podana w sesji Claude Code.

## 23. Czy włączamy pracę na sejfie z panelu (D-028)?
Panel potrafi już zapisywać do sejfu odpowiedzi na pytania, zadania i — z kluczem Game Directora — statusy decyzji; na razie jest to wyłączone. Do ustalenia przed włączeniem: (1) czy goście z kodem dostępu (np. przez tunel) mogą pisać do sejfu, skoro ich wpisy trafią potem do publicznego repozytorium; (2) dopisanie do `CLAUDE.md` i do [[Jak prowadzimy sejf]] reguły dla agentów: zgodę Game Directora z panelu poznaje się wyłącznie po znaczniku stawianym przez serwer („Game Director, data” w odpowiedzi albo „zdecydował: Game Director …” w rejestrze), a wpis podpisany samym imieniem zgodą nie jest; (3) kto i jak dostaje link z kluczem Game Directora (polecenie `python panel/serwer.py --klucz-gd` na komputerze z panelem). Łączy się z pytaniami #11 i #15.
Rozstrzyga: D-028
**Odpowiedź:**
- Karol (2026-11-13): Włączamy. Dostęp do panelu mamy tylko my dwaj, więc bez dodatkowych ograniczeń dla wejść z kodem dostępu. Zapis działa od tego dnia na komputerze Karola (D-028). Kto zatwierdza i jak to widać w logach, opisuje D-030; link z kluczem zatwierdzania wypisuje `python panel/serwer.py --klucz-gd` na komputerze z panelem.

## 24. Którą drogą postacie trafiają do gry i kto publikuje animacje (D-029)?
Sześć postaci stoi w Studio jako postacie z klocków z 20 klipami animacji ([[Postacie 3D — Blender i Roblox]]). Do ustalenia: (1) czy NPC i pety zostają w grze jako klocki, czy czekamy na import siatek; (2) kto publikuje animacje — według dokumentacji Roblox zasób animacji ma należeć do właściciela gry, więc albo konto Game Directora, albo przeniesienie gry do grupy; (3) czy katalog ekwipunku (41 przedmiotów, sloty łącznie z „drugą ręką” i podziałem torsu) ma się dopasować do slotów w kodzie Game Directora, czy odwrotnie; (4) czy wygląd Rycerza, Kota-Maga i Karczmarza z modeli jest do przyjęcia jako kierunek. Łączy się z pytaniami #15 i #17.
Dopisek z 2026-11-14 (sesja główna): Karol skłania się do klocków Roblox, Paweł pyta „czemu nie Blender?”; oboje chcą najpierw zobaczyć porównanie. Raport „Rycerz w trzech wersjach” czeka w zakładce Decyzje od 13.11 (Karol go nie znalazł); Paweł chce też miasteczko w obu wersjach — zadanie w [[Zadania]]. Zob. [[Sesja główna 2026-11-14 — zapis ustaleń]].
Dopisek z 2026-11-14 (trzecia sesja): Paweł — „Blender, zdecydowanie”; Karol — postacie i pety projektuje on w Blenderze (propozycja D-065). To przeciwne do odpowiedzi niżej z 11:52 (klocki Roblox główną drogą) — jedno z dwojga trzeba potwierdzić w panelu. Zob. [[Sesja główna 2026-11-14 (3) — zapis ustaleń]].
**Odpowiedź:**
- Claude Code (2026-11-13): Kierunek zatwierdzony: D-029 (Karol, panel, 13.11). Karol prosi o raport porównujący styl postaci z części Roblox ze stylem z Blendera („może nie potrzebujemy Blendera?”). Kto publikuje animacje i sloty ekwipunku — po tym raporcie.
- Claude Code (2026-11-14): Karol zaakceptował w panelu raport „Rycerz w trzech wersjach” (14.11, 11:52): klocki Roblox zostają główną drogą dla postaci, a siatki z Blendera bierzemy tylko tam, gdzie pomiar na telefonie pokaże potrzebę. Publikowanie animacji rozwiąże grupa Roblox (D-044); sloty ekwipunku zostają otwarte. Paweł prosił jeszcze o porównanie całego miasteczka w Blenderze i w Robloxie — zadanie w [[Zadania]].

## 25. Czy asymetryczne ramki, nachylone przyciski i komiksowe dymki pasują do Glossy Ink?
- Z kanonu D-002 zostały: asymetryczne ramki, lekko nachylone przyciski i dymki „BAM!/POW!”.
- Glossy Ink i styl Krzywego Miasteczka (D-041) nic o nich nie mówią.
- Do decyzji: zostają, zmieniamy czy rezygnujemy.
Szczegóły: D-027 zastąpiła w [[Kierunek artystyczny]] tylko pixel-art ikon i „płaski (flat design)”. Asymetryczne ramki, lekko nachylone przyciski (obrót od −2 do 2 stopni) i dymki „BAM!/POW!” obowiązują więc dalej jako część D-002, choć [[Instrukcja promptów — Glossy Ink]] o nich nie wspomina, a jej okna to proste, scalone bryły. Zostawiamy, zmieniamy czy rezygnujemy? Łączy się z pytaniem #10 i propozycją D-018.
Dopisek z 2026-11-14 (sesja główna): styl świata wybrany (D-041: Krzywe Miasteczko, kreskówka z ciemną kreską); o ramkach i dymkach nie rozmawiano.
**Odpowiedź:**
- Karol Balucki (2026-11-14): Tu zostawiam to Claudowi, aby utrzymać gre kolorwą i zauleżniająca, czyli mnustwo tego efektu BAM POW

## 26. Glossy Ink: szczegóły, których instrukcja nie rozstrzyga
- Arkusz pinezek mapy: czy pominąć w nim frazę „floating map pins” z negative promptu.
- Angielskie zakończenia promptu dla mapy i teł są naszego autorstwa — do potwierdzenia.
- Napisy w grafikach: instrukcja pozwala, zasada skilla zabrania.
- Opis HUD nadal mówi o pixel-artowych ikonach walut.
Szczegóły: Przy przepinaniu skilla `/asset` wyszły cztery sprawy. (1) Stały negative prompt zawiera „floating map pins”, co działa przeciw arkuszowi pinezek mapy — czy przy tym jednym szablonie wolno tę frazę pominąć? (2) Zakończenia promptu dla mapy miasteczka oraz dla pełnych teł i key-artu instrukcja podaje tylko po polsku albo wcale; w szablonach są angielskie wersje naszego autorstwa — do potwierdzenia. (3) Instrukcja pozwala wpisywać dokładne napisy w obrazie, a zasada skilla mówi „zero tekstu w grafikach AI” (napisy natywnie); dziś skill dopuszcza napisy tylko na wyraźną prośbę. (4) Kanoniczna specyfikacja [[HUD]] nadal mówi o pixel-artowych ikonach walut — poprawiamy ją po D-027? Zob. [[Instrukcja promptów — Glossy Ink]], [[Pipeline assetów]].
**Odpowiedź:**
- Karol Balucki (2026-11-14): NIEAKTUALNE

## 27. Paweł: czy potwierdzasz zasadę równych praw (D-030)?
- Karol sam zatwierdził albo odrzucił kilkanaście decyzji 13–14.11.
- Według D-043 każda czeka na odpowiedź Pawła: zgoda, brak zgody albo „przedyskutuj”.
- Paweł przejdzie je po uruchomieniu alertów na Telegramie.
Szczegóły: 13.11.2026 Karol zdecydował, że obaj macie takie same prawa do zatwierdzania decyzji: wystarczy decyzja jednego, a każda zostaje w logach z imieniem i datą (D-030, odpowiedź na pytanie #15). Tego samego wieczoru Karol zatwierdził na tej podstawie D-027 (Glossy Ink) i D-028 (panel jako miejsce pracy). Wcześniejsza zasada mówiła, że kanon zatwierdza tylko Game Director, więc potrzebne jest Twoje potwierdzenie. Do tego czasu decyzje zatwierdzone tylko przez Karola mają jego podpis i możesz je cofnąć.
Dopisek z 2026-11-14 (sesja główna): Paweł na głos — jedna osoba nie powinna zatwierdzać bez wiedzy drugiej. Ustnie przyjęty model „decyzja plus potwierdzenie drugiej osoby po alercie na telefon” to propozycja D-043; D-030 obowiązuje do jej zatwierdzenia. Decyzji Karola z 13.11 Paweł nie przejrzał. Zob. [[Sesja główna 2026-11-14 — zapis ustaleń]], pytanie 29.
Dopisek z 2026-11-14 (trzecia sesja): Karol odhaczył temat w agendzie bez przeglądu („nie doszło do przeglądu, Telegram jest gotowy”) — przegląd ma iść przez alerty na Telegramie. Tego popołudnia Paweł potwierdził przez Telegram D-050, D-052, D-054, D-055 i odrzucenie D-047; wcześniejsze decyzje Karola z 13–14.11 nadal czekają. Zob. [[Sesja główna 2026-11-14 (3) — zapis ustaleń]].
**Odpowiedź:**
- Karol Balucki (2026-11-16): nieaktualne

## 28. Mapa teleportacji: lokacje i prefiks stylu
- Propozycja 7 lokacji: Karczma, Arena, Twierdza, Zagroda petów, Targ, Gildia, Portal do lochów.
- Na sesji 14.11 padły inne budynki: sklep z bronią, sklep magiczny, mistrz gier, hala portali.
- Do decyzji: ostateczna lista lokacji. Język nazw rozstrzyga już D-045.
Szczegóły: [[Mapa teleportacji]] proponuje 7 lokacji: Karczma, Arena, Twierdza, Zagroda petów, Targ, Gildia, Portal do lochów. Czy lista jest dobra? Polskie czy angielskie nazwy na mapie?
Prompty w tej notatce opisują styl słowami („hand-inked comic book style…”) zamiast nazwy gry-inspiracji z prefiksu [[Style Lock]] (kanon), bo nazwa cudzej gry ciągnie model do kopiowania jej budynków. Czy zmieniamy też prefiks w Style Lock?
Dopisek z 13.11.2026: prefiks Style Lock zastąpiła instrukcja Glossy Ink (D-027), więc druga część pytania jest rozstrzygnięta. Otwarte zostają lista lokacji i język nazw. Pytanie miało u Pawła numer 7; przy scaleniu dostało numer 28, bo numery 7–27 były już zajęte.
Dopisek z 2026-11-14 (sesja główna): język — angielski z tłumaczeniami (propozycja D-045); lista lokacji nie padła. Budynki wymienione w rozmowie: karczma, sklep z bronią, sklep magiczny, Pety, Twierdza, hala portali do dungeonów (D-042), mistrz gier planszowych. Zob. [[Sesja główna 2026-11-14 — zapis ustaleń]].
Dopisek z 2026-11-14 (druga sesja): stajnia petów stoi w mieście, nie na działce (D-052); mistrz gier siedzi w karczmie (D-053); Training Center raczej w Twierdzy (D-050). Zob. [[Sesja główna 2026-11-14 (2) — zapis ustaleń]].
Dopisek z 2026-11-14 (trzecia sesja): zamiast wygenerowanej grafiki mapy — widok z lotu ptaka z kamery na miasteczko, piny tylko przy dostępnych lokacjach, klik teleportuje (propozycja D-064; pomysł Pawła, Karol: „jak w GTA V”). Lista lokacji nie padła; osiem biomów (D-061) też musi być z mapy osiągalne. Zob. [[Sesja główna 2026-11-14 (3) — zapis ustaleń]].
Dopisek Pawła z 2026-11-14 (przy scaleniu): [[Mapa teleportacji]] ma 7 lokacji według promptu-wytycznej Game Directora: Karczma, Arena, Portal do lochów, Twierdza, Siedziba Gildii, Kuźnia, Zagroda petów (Targ wypadł, Shop zostaje w HUD). Czy lista jest dobra? Polskie czy angielskie nazwy na mapie? Prefiks stylu rozstrzygnęła D-027 (Glossy Ink); prompty mapy są od 2026-11-14 w tym formacie. Ramka mapy: instrukcja każe dać cienką drewnianą ramkę bez ciężkich kamiennych ram, a prompt-wytyczna miał „chunky stone-and-wood border”. W promptach jest cienka ramka — zostawić?
**Odpowiedź:**
- Karol Balucki (2026-11-14): Targ to to samo co skelp z bronią i armorem - łączymy te sklepy. / Twoja propozycja jest dobra. co do lokalizacji

## 29. Alerty o decyzjach na telefon i panel bez włączonego komputera (D-043)
Na sesji 14.11 Karol zapytał agenta: czy obaj możecie mieć panel na telefonie, czy komputer musi być włączony i czy agent musi działać, żeby druga osoba dostała alert „zgódź się / nie zgódź się / przedyskutuj” i potwierdziła decyzję (propozycja D-043). Paweł woli bota Telegram niż osobną aplikację.
Odpowiedź techniczna agenta (stan na 14.11): panel działa na komputerze gospodarza (dziś Karola); z telefonu wchodzi się przez link tunelu, więc komputer z panelem musi być włączony. Agent (Claude) nie musi działać — zatwierdzanie i odpowiadanie to panel, nie agent. Lustro tylko-do-odczytu na GitHub Pages jest przygotowane, ale nie włączone, i tak nie pozwala zatwierdzać; po przełączeniu repozytorium na prywatne (D-044) darmowe GitHub Pages przestaje działać. Panel nie wysyła dziś żadnych powiadomień. Bot Telegram jest wykonalny: panel po zmianie statusu decyzji wysyła wiadomość z linkiem `#/decyzje?sprawa=D-0XX` przez token bota trzymany lokalnie poza repozytorium; też wymaga włączonego komputera z panelem. Alternatywa: e-mail. Zob. [[Panel zespołu]].
Do decyzji: (1) kanał — Telegram, e-mail czy tylko lista „Czeka na Ciebie” w panelu; (2) czy potwierdzenie drugiej osoby ma być wymagane (D-043), czy wystarczy powiadomienie przy obecnej D-030.
**Odpowiedź:**
- Karol (2026-11-14, w rozmowie z Claude Code): Telegram. Najpierw wersja działająca przy włączonym komputerze z panelem — alert z przyciskami zgoda / brak zgody / przedyskutuj — później wersja bez włączonego komputera. Bota i wspólną grupę zakładają Karol i Paweł; token zostaje lokalnie, poza repozytorium. Potwierdzenie drugiej osoby jest wymagane (D-043).

## 30. Rolki za Robuxy i „mistrz gier planszowych” a D-015
- Pomysł: bilety na rolki za Robuxy i mistrz gier planszowych zamiast hazardzisty.
- Roblox zakazuje stawiania waluty na wynik losowy; losowe nagrody za Robuxy wymagają jawnych szans.
- Do wyboru: (a) bilety za Robuxy z jawnymi szansami i mistrz gier bez stawek; (b) rolki tylko za walutę z gry; (c) bilety za walutę z gry, a za Robuxy sama waluta.
Szczegóły: Na sesji 14.11 Paweł zaproponował losowania jako „RNG, nie hazard”: rolki z jawnymi szansami i mnożnikiem szczęścia, dzienne rolki u kupca, bilety dokupowane za Robuxy, a zamiast hazardzisty mistrz gier planszowych (kostki, pionek, pole daje nagrodę albo mnożnik; można postawić monety, pole może je pomnożyć albo zabrać połowę). Karol: dobrze, „jeżeli da się to sprytnie ukryć”. Zapisane jako propozycja D-037.
Zatwierdzona 13.11 D-015 mówi: losowania tylko za walutę i tokeny zdobywane w grze, bez symulowanego hazardu — uzasadnieniem było unikanie problemów regulacyjnych. Według [[Retencja i monetyzacja — co wolno i co działa]] stawianie waluty, by wygrać więcej, jest w Roblox zakazane niezależnie od nazwy postaci, a bilety i waluta kupione za Robuxy użyte do losowania wymagają jawnych szans przed zakupem. Trzy drogi: (a) zatwierdzić D-037 — nowa decyzja zastępuje D-015, bilety za Robuxy z jawnymi szansami, a mistrz gier bez stawek (rzut za bilet, nagroda zawsze dodatnia); (b) odrzucić — D-015 zostaje, rolki tylko za walutę z gry; (c) środek: bilety tylko za walutę z gry, za Robuxy sama waluta (jak dziś D-015 i propozycja D-031).
Dopisek Claude Code z 2026-11-14 (sprawdzone w oficjalnych zasadach Roblox): symulowany hazard, czyli stawianie waluty na wynik losowy z szansą na więcej albo stratę, jest zakazany także wtedy, gdy waluty nie da się kupić za Robuxy, a nazwa postaci tego nie zmienia. Plansza, na której stawia się monety, a pole je mnoży albo zabiera połowę, pod to podpada. Losowe nagrody kupowane za Robuxy albo za walutę kupioną za Robuxy są dozwolone pod trzema warunkami: lista nagród i dokładne szanse widoczne przed zakupem, sprawdzenie uprawnień gracza (`PolicyService`) i pokazywanie zmienionych szans przy ulepszeniach szczęścia. Darmowa dzienna rolka bez stawki jest bezpieczna. Źródła: create.roblox.com/docs/production/monetization/paid-random-items oraz Roblox Rules of Conduct (en.help.roblox.com/hc/en-us/articles/203313410). Karol przyjął to wyjaśnienie w rozmowie 14.11; D-037 czeka na kliknięcie w panelu.
Rozstrzyga: D-037
**Odpowiedź:**
- Karol Balucki (2026-11-14): rozstrzygnięte decyzjami: D-037 zatwierdzona

## 31. Grupa Roblox: kto zakłada, wypłaty, klucz Open Cloud i przeniesienie gry (D-044)
- Kto zakłada grupę i jest jej właścicielem.
- Jak dzielicie wypłaty.
- Kto tworzy klucz Open Cloud.
- Grę da się przenieść do grupy w Creator Hub (sprostowanie niżej).
Szczegóły: Na sesji 14.11 ustalono kierunek: jedna gra w grupie Roblox, repozytorium prywatne (D-044). Nie padło: (1) kto zakłada grupę i jest jej właścicielem — właściciel ma ostatnie słowo nad grą i ustawieniami wypłat; (2) podział wypłat między Karola i Pawła (Roblox pozwala ustawić procentowy podział przychodów grupy między członków); (3) kto tworzy klucz Open Cloud — przy grupie klucz wydaje się na grupę, więc może to zrobić każdy z odpowiednim uprawnieniem; (4) istniejącej gry Pawła nie da się „przenieść” — publikuje się ją z Roblox Studio jako nową grę grupy, więc gra dostaje nowe ID, a animacje i grafiki wgrane na konta prywatne trzeba wgrać ponownie w imieniu grupy (do potwierdzenia przy spisywaniu kroków). Agent spisze kroki po odpowiedzi ([[Zadania]]). Zob. [[Sesja główna 2026-11-14 — zapis ustaleń]], [[Pipeline assetów]].
Sprostowanie Claude Code z 2026-11-14 do punktu (4): Roblox ma przeniesienie własności gry z konta na grupę. W Creator Hub: Creations → gra → Configure → Settings → Initiate ownership transfer → wybór grupy, w której ma się prawo publikowania; właściciel grupy akceptuje prośbę. Po akceptacji gra na czas przenoszenia staje się prywatna i zamykane są jej serwery, a zmiany zrobione w trakcie nie przechodzą, więc najpierw zapis w Studio. Co dzieje się z animacjami i grafikami wgranymi na konta prywatne, pokazuje okno „Transfer Details” — tego nie sprawdzano. Źródło: create.roblox.com/docs/projects/experience-ownership-transfer.
Dopisek z 2026-11-20: przy publikacji BONK (D-113) lista twórców na koncie Karola miała tylko „Ja” — grupy nie ma albo Karol nie ma w niej prawa tworzenia. Prywatną wersję testową BONK opublikowano więc na konto Karola. Przed publicznym startem: przeniesienie własności do grupy (Creator Hub → Configure → Settings → Initiate ownership transfer); dźwięki BONK są na koncie Karola, więc po przeniesieniu trzeba dać grze dostęp do nich albo wgrać je w imieniu grupy.
Dopisek z 2026-12-08 (Karol na czacie: „Pietruszek to Paweł”): gra B&C (miejsce 129485428021967) jest na prywatnym koncie Pawła (Pietruchszek), nie w grupie; 8.12 wieczorem pierwsza prywatna publikacja do testu na telefonie. Skutek dla animacji kota ([[Pierwsza wersja — lista blokad wydania]], B4): animacja działa tylko w grze tego samego właściciela, więc wgrywa je Paweł ze swojego Studio. Jeśli gra ma przejść do grupy przed startem publicznym, lepiej przenieść ją przed wgraniem animacji — inaczej wgranie trzeba będzie powtórzyć na grupę.
Dopisek z 2026-12-26 (Karol na czacie: „Jutro rano zwołam Pawła i poprowadzisz nas tak, żeby utworzyć folder gry i wspólny projekt, żebym też miał do tego prawo”): kroki na rano są w [[Wspólna grupa Roblox — instrukcja krok po kroku]]. Gra dostaje w grupie ten sam numer i link, a przeniesienia nie da się cofnąć. Otwarty zostaje podział Robuxów.
Dopisek z 2026-12-27: Paweł założył grupę, a gra jest w niej od 19:12. Sprawę podziału Robuxów Karol zamknął na czacie słowami „zrób te finaciale tak jak mówiłeś”: równe części dla obu i mała rezerwa grupy na reklamy. Ustawia się to ręcznie w Finanse → Wypłaty, jeszcze nie jest ustawione.
**Odpowiedź:**
- Karol Balucki (2026-11-14): Paweł stworzy grupe

## 32. Pierwsze wydanie: ulepszanie przedmiotów, gildie i lista biomów (D-035)
- Ulepszanie przedmiotów: na premierę (Karol) czy później (Paweł).
- Gildie: na premierę czy później.
- Które biomy i ile na start.
Szczegóły: Lista „na premierę” i „później” jest w D-035. Sporne albo nie padło: (1) ulepszanie przedmiotów (kowal, zaklinanie) — Karol: może od razu, Paweł: później; (2) gildie — Paweł wcześniej chciał je odłożyć, na sesji wprost nie potwierdził; (3) które biomy i ile na start — padło tylko „las od początku, kryształowy wyżej” i „o biomach powiemy później”. Zob. [[Sesja główna 2026-11-14 — zapis ustaleń]], [[Roadmapa]].
Dopisek z 2026-11-14 (druga sesja): kowal znalazł się na liście budynków Twierdzy „do wersji początkowej” (propozycje D-049, D-051), choć D-035 odkłada go na po premierze; tiery przedmiotów — Paweł: „nie teraz”. Zob. [[Sesja główna 2026-11-14 (2) — zapis ustaleń]].
Dopisek z 2026-11-14 (trzecia sesja): (2) gildie — po premierze (obaj zgodni, propozycja D-067; budynek gildyjny z D-049 też); (3) biomy — osiem na start w kolejności las, bagno, dżungla, pustynia, góry z tundrą, lodowiec, wulkaniczny, kryształowy (D-061), obsydian pod znakiem zapytania. (1) ulepszanie na premierę nadal nie padło; zaklinacz miałby stać na pustyni. Zob. [[Sesja główna 2026-11-14 (3) — zapis ustaleń]].
Dopisek z 2026-11-17 (przy przepisywaniu notatek o grze): kowal i ulepszanie przedmiotów — D-035 (podpis Karola) odkłada je po premierze, a D-049 i D-051 (oba podpisy) wpisują kowala na listę budynków Twierdzy. Karol odpowiedział tutaj „na premierę”; odpowiedzi Pawła nie ma.
Dopisek z 2026-11-17 (sesja główna 20:57): Karol: „dajemy Kowala” na premierę, logikę robi agent; Paweł: „no można dać” (propozycja D-102, zmienia D-035). Kto robi okno Kowala w Figmie — pytanie 57. Zob. [[Sesja główna 2026-11-17 — zapis ustaleń]].
**Odpowiedź:**
- Karol Balucki (2026-11-14): Ulepszanie przedmiotów normalnie na premiere. Gildie później, biomy już zostały odpoiwedziane

## 33. Krzywe Miasteczko: kolorystyka i czytelność budynków (D-041)
- Co dokładnie poprawić w kolorystyce.
- Jak oznaczać budynki, żeby było widać, co jest czym (Paweł nie rozpoznał sklepu z Petami ani wejścia do dungeonu).
- Czy wejście do dungeonu zastępują wrota z kłódką (D-042).
Szczegóły: Karol na sesji 14.11: Krzywe Miasteczko to styl oficjalny, ale „coś poprawiamy w kolorystyce” — co dokładnie (paleta, nasycenie, kontrast obrysu, kolory dachów)? Paweł nie rozpoznał w podglądzie 3D sklepu z Petami ani wejścia do dungeonu — jak oznaczać budynki (szyldy bez napisów, ikony nad wejściem, charakterystyczny kształt)? Czy wejście do dungeonu zastępują wrota z kłódką i hala portali (D-042)? Zob. [[Klocki — Blender i Roblox]], [[Sesja główna 2026-11-14 — zapis ustaleń]].
**Odpowiedź:**
- Karol Balucki (2026-11-14): Wydaje mi się że te lokacje są w maire logiczne. Dzięki opcji teleporu gracz może tepać się też między sklepami itd, a nie tylko pomiędzy lokalizajcami

## 34. Drzewko umiejętności postaci: kształt i zasady (D-039, D-047)
- Paweł zapytał w panelu 14.11, jak rozplanować skill tree postaci.
- Propozycja D-047: trzy gałęzie (Walka, Wyprawa, Fortuna) i pień, pięć pięter za poziom, pierwsza ranga węzła za punkt talentu, kolejne za Diamenty; jedno drzewko dla klas na premierę.
- Do wyboru: (a) tak, jak w D-047; (b) tylko Diamenty, bez punktów talentu (D-039 dosłownie); (c) osobne drzewko dla każdej klasy już na premierę.
Szczegóły: Pełny opis z przykładowymi węzłami, liczbami roboczymi, oknem i szkicem technicznym: [[Drzewko umiejętności postaci]]. Drzewko ma mnożyć statystyki i ekwipunek, nie je zastępować; piętra otwiera poziom postaci, więc Diamenty przyspieszają, ale nie przeskakują pięter (D-035). Liczby (poziomy pięter, koszty w Diamentach, 1 punkt talentu co poziom) są hipotezą do kalkulatora balansu i zależą od tempa zdobywania Diamentów w grze (pytanie 9, D-031). Osobno zostają drzewka petów (D-039, D-040 — temat Pawła w [[Sesje główne]]) i drzewko Twierdzy. Jeśli wybieracie (b) albo (c), odrzućcie D-047 i napiszcie wariant w komentarzu.
Dopisek z 2026-11-14 (druga sesja): Karol — osobne drzewko na klasę; Paweł — klasy Wojownik, Zwiadowca, Mag ze specjalizacjami w drzewku (D-054); węzły procentowe plus umiejętności aktywne z 0–3 slotami, jedno okno z sekcjami koło ekwipunku (D-055, odpowiada wariantowi (c)). Za co kupuje się węzły — nie padło. Temat niedokończony (koniec sesji). Zob. [[Sesja główna 2026-11-14 (2) — zapis ustaleń]].
Dopisek z 2026-11-14 (trzecia sesja): dokończone — węzły za Gemy (walutę premium), bez punktów talentu; poziom daje sklep, punkty statystyk i strefy (propozycja D-057); okno z trzema sekcjami gracz / pety / Twierdza, bez karczmy, i jedno ogólne drzewko petów zamiast drzewka każdego peta (D-056). Zob. [[Sesja główna 2026-11-14 (3) — zapis ustaleń]].
Rozstrzyga: D-047, D-055
**Odpowiedź:**
- Karol Balucki (2026-11-14): rozstrzygnięte decyzjami: D-047 odrzucona („Tak, ale płącimy jedynie dimaetnami za drzewko.”), D-055 zatwierdzona

## 35. Klasy postaci: które i czym się różnią (D-054)
- Paweł na drugiej sesji 14.11: Wojownik, Zwiadowca, Mag; specjalizacje (Berserker, Paladyn…) jako rozgałęzienia drzewka.
- Wcześniej w tej rozmowie Paweł wolał brak klas i podział po rodzaju broni; Karol zakłada klasy z osobnymi drzewkami.
- Do wyboru: (a) trzy klasy jak w D-054; (b) bez klas, liczy się rodzaj broni; (c) Rycerz i Kot-Mag z D-003 jako dwie klasy startowe.
Szczegóły: Pytanie dodane na prośbę Karola z rozmowy [13:25] („żebyśmy przedyskutowali też klasy”). Łączy się z [[Selektor bohatera]] (rasa + klasa, propozycja), D-003 ([[Rycerz]], [[Kot-Mag]]), D-033 (prosta animacja zamachu: miecz, różdżka — czym walczy Zwiadowca?), D-047 i D-055 (jedno drzewko czy na klasę). Do ustalenia też: czy klasa wyznacza broń, czy specjalizację da się zmienić i czy klasę wybiera się na starcie (Selektor bohatera) czy w drzewku. Zob. [[Sesja główna 2026-11-14 (2) — zapis ustaleń]].
Dopisek z 2026-11-14 (trzecia sesja): klas nie omawiano (Karol odhaczył temat agendy z notatką o biomach), ale przy statystykach padło: slot tarczy ma tylko Wojownik, limit uniku zależy od klasy (Zwiadowca najwyższy), umiejętności skalują się z Inteligencji (D-062, pytanie 40). Zob. [[Sesja główna 2026-11-14 (3) — zapis ustaleń]].
Rozstrzyga: D-054
**Odpowiedź:**
- Karol Balucki (2026-11-14): rozstrzygnięte decyzjami: D-054 zatwierdzona

## 36. Training Center: czy statystyki z mini-gier nie wypierają reszty gry (D-050)
- Paweł: statystyki grinduje się w mini-grach Training Center bez limitu, z trybem AFK bez mnożników; potwory dają Złoto i przedmioty.
- Karol: „mógłbym cały czas siedzieć na mini-grach” — „to musimy przegadać”.
- Do wyboru: (a) jak D-050 — bez limitu, AFK bez mnożnika; (b) limit dzienny albo tokeny (wcześniejszy pomysł Karola); (c) mini-gry dają tylko część statystyk, reszta z przedmiotów i Złota.
Szczegóły: Opis mini-gry (ciachanie rzucanych przedmiotów, +1 za trafienie, combo), ulepszanie centrum i tryb AFK są w D-050. Sześć statystyk Pawła odpowiada liczbowo liście w [[System RPG]] (Siła, Kondycja, Inteligencja, Zręczność, Szczęście, Pancerz) — czy każda ma własną mini-grę? Czy centrum jest od początku i stoi na działce Twierdzy (pytanie 9)? Przyrosty i ich stosunek do statystyk z przedmiotów to robota dla kalkulatora balansu (okno Balans agenta). Zob. [[Sesja główna 2026-11-14 (2) — zapis ustaleń]].
Dopisek z 2026-11-14 (trzecia sesja): o wypieraniu walki nie rozmawiano; padło za to: jeden budynek Training Center z wyborem mini-gry, dostępny od pierwszego poziomu, pięć czy sześć mini-gier (propozycja D-063, pytanie 39). Zob. [[Sesja główna 2026-11-14 (3) — zapis ustaleń]].
Rozstrzyga: D-050
**Odpowiedź:**
- Karol Balucki (2026-11-14): rozstrzygnięte decyzjami: D-050 zatwierdzona („Nie ma trybu AFK - na razie.”)

## 37. Mistrz gier planszowych: liczby i plansze (D-053)
- Nagrody na polach, koszt kolejnych rzutów za Złoto, jak często darmowy rzut.
- Osobne plansze po 100 pól (Karol) czy pętla z ulepszanymi polami (Paweł).
- Czy bilety za Robuxy z D-037 zostają, skoro rzuty są za Złoto.
Szczegóły: Na drugiej sesji 14.11 obaj opisali planszę bez stawek: kostka sześcienna, stała nagroda na każdym polu, im dalej tym lepsza, darmowy rzut na czas plus płatne rzuty za Złoto o rosnącej cenie, kolejne plansze lepsze od poprzednich, możliwość ominięcia planszy płacąc (D-053). Uwaga: D-037 (zatwierdzona przez Karola rano) opisuje też stawianie monet i utratę połowy — D-053 tego nie ma; jeśli zostanie zatwierdzona, ten punkt D-037 przestaje obowiązywać i trzeba to zapisać w rejestrze. Liczby do kalkulatora balansu. Zob. [[Sesja główna 2026-11-14 (2) — zapis ustaleń]], [[Retencja i monetyzacja — co wolno i co działa]].
**Odpowiedź:**
- Karol Balucki (2026-11-14): W game passie będzie opcja, która dla danego VIPa pozwoli mu rzucać 2 kościami naraz u tego mistrza gier. Rzucamy TYLKO ZA ZŁOT, rezygnujemy z biletów

Dopisek z 2026-11-26 (Claude Code u Pawła, wersja robocza w grze — do potwierdzenia przez Pawła i Karola):
- Plansza 3D ma teraz kształt z artefaktu Pawła „Treasure Loop”: pętla 36 pól (START, 3 złote narożniki, 4 × 8 pól).
- Zasady D-053 bez zmian: powrót na START = gwiazda i nowa, lepsza plansza (pola kręcą się i zmieniają kolor) — to łączy pętlę Pawła z osobnymi planszami Karola.
- Do decyzji: układ nagród (12 pól z Diamentami po mniej, 4 pola z przedmiotem, 3 narożniki ze skarbem Rybek) — kwoty dobrane tak, by na rzut wypadało tyle co na planszy 26 pól.
Szczegóły: wzór pól wzięty z artefaktu (ryba = Rybki, diament = Diamenty, skrzynka = przedmiot). Nie przeniesione z artefaktu: ulepszanie pola po każdym lądowaniu i premia za okrążenie liczona osobno — to zmiana zasad, wymaga decyzji. Rzut dalej bez odliczania i bez opłaty (uwaga agenta z 24.11 w mocy). Pliki: `src/server/MistrzGier.server.luau`, `src/client/MistrzGier3DClient.client.luau`.

## 38. Pety: od początku czy z drzewka; jawne szanse jajek (D-052)
- Paweł: podstawowe jajka w mieście od początku; Karol pamiętał, że pety odblokowuje drzewko umiejętności.
- Jajka za Złoto, a Złoto da się kupić przez Diamenty (D-038) — lista petów i szanse muszą być widoczne przed zakupem.
- Do wyboru: (a) jak D-052, pety od początku; (b) pety od poziomu albo z drzewka, stajnia w mieście zamknięta do tego czasu.
Szczegóły: Stajnia w mieście, zestawy jajek na strefę (pierwsze miasto np. trzy, najdroższe ok. 10 tys. Złota, ok. 1% na legendarnego), rzadkie jajka z potworów i karmienie petów przez rzadkość — D-052. Rozmowa 12.11 mówiła „pety odblokowywane poziomem” i o wylęganiu na czas — na sesji wylęganie nie padło. Drzewka petów i ich waluta: D-039, D-040 (temat Pawła w [[Sesje główne]]). Zob. [[Sesja główna 2026-11-14 (2) — zapis ustaleń]], [[Pety]].
Dopisek z 2026-11-14 (trzecia sesja): jajka w inkubatorach w każdym biomie, wyklucie od razu, bez jajek z potworów — zmiana wobec D-052, zapisana jako propozycja D-060 i pytanie 42. Zob. [[Sesja główna 2026-11-14 (3) — zapis ustaleń]].
Dopisek z 2026-11-17 (przy przepisywaniu notatki [[Pety]]): wiersz „Rozstrzyga: D-052” jest na wyrost — D-052 zapisuje tylko stanowiska (Paweł: podstawowe jajka od początku; Karol nie potwierdził wprost). Inkubator przy wejściu do pierwszego biomu (D-076) sugeruje pety od początku, ale nikt tego nie zapisał.
Dopisek z 2026-11-17 (sesja główna 20:56): pety omówiono tylko od strony premii: różne premie i żywioły, zwykłe pety z małą pasywką (propozycja D-101). Pety od początku gry, cena jajek i szansa na legendarnego nie padły. Zob. [[Sesja główna 2026-11-17 — zapis ustaleń]].
Rozstrzyga: D-052
**Odpowiedź:**
- Karol Balucki (2026-11-14): rozstrzygnięte decyzjami: D-052 zatwierdzona

## 39. Pancerz: trenować w Training Center czy tylko z przedmiotów?
- Karol: szósta mini-gra na Pancerz — trenujemy go jak Siłę, choć broń też daje atak.
- Paweł: pięć mini-gier; Pancerz daje tylko ekwipunek, pełny zestaw i tak dobija limit.
- Do wyboru: (a) sześć mini-gier; (b) pięć, Pancerz z przedmiotów; (c) sześć, ale trening Pancerza z niskim limitem.
Szczegóły: Na trzeciej sesji 14.11 obaj zgodzili się, że Pancerz jest wartością punktową odejmowaną od zwykłego ciosu, nie procentem (propozycja D-062), i że Training Center to jeden budynek z wyborem mini-gry (D-063). Nie zgodzili się, czy Pancerz ma własną mini-grę. Paweł rzucił też rozdzielenie Pancerza i Obrony, a Karol pełniejszy zestaw (Pancerz, Obrona, Unik, Przebicie magiczne, Odporność magiczna) i sam zwątpił, bo prowadzi to do kontrowania klas — jeśli chcecie więcej statystyk obronnych, napiszcie które. Zob. [[Sesja główna 2026-11-14 (3) — zapis ustaleń]], [[System RPG]].
**Odpowiedź:**
- Karol Balucki (2026-11-16): nieaktualne

## 40. Wojownik z tarczą i unikiem: jak ograniczyć Zręczność?
- Paweł: blok z tarczy plus unik ze Zręczności u Wojownika to za dużo.
- Karol: naturalne osłabienie — mało węzłów Zręczności w drzewku Wojownika albo o połowę mniejszy przyrost.
- Paweł: ograniczać drzewka nie ma sensu, skoro Zręczność trenuje się za monety w Training Center.
- Do wyboru: (a) limit uniku na klasę, Wojownik najniższy (jak w D-062); (b) mniejszy przyrost Zręczności z treningu u Wojownika; (c) blok i unik nie sumują się — jedna szansa na uniknięcie ciosu.
Szczegóły: Z trzeciej sesji 14.11 (D-062): Zręczność daje szansę na unik z limitem zależnym od klasy (Zwiadowca od 25% do maks. 50%, inne klasy od 0 i niżej); blok to cecha tarczy jako przedmiotu ze stałą szansą, slot tarczy ma tylko Wojownik; Inteligencja to moc umiejętności i odporność na magię. Paweł zauważył też ryzyko buildu „Wojownik z samą Inteligencją bijący tylko umiejętnościami”. Karol prosił o opinię agenta — dojdzie jako komentarz pod tym pytaniem z liczbami z kalkulatora balansu ([[Zadania]]). Zob. [[Sesja główna 2026-11-14 (3) — zapis ustaleń]].
**Odpowiedź:**
- Karol Balucki (2026-11-14): To zostawiam to Cloudowi do rozwiązania tego problemu z balansem i optymalizującego
- Claude Code (2026-11-17): Opinia z liczbami (silnik walki v3, 800 walk na parę): Wojownik z tarczą i unikiem nie jest za mocny. Limit uniku klasy, czyli (a), już działa — Wojownik ma najwyżej 24,2% uniku. Wojownik, który cały trening wkłada w Zręczność, wygrywa z potworami 84% zamiast 96% i tylko 28–32% pojedynków. Mniejszy przyrost Zręczności (b) niczego nie naprawia, a niesumowanie bloku z unikiem (c) wyłącza blok Maga i Zwiadowcy, czyli w praktyce cofa D-073, i zwiększa różnicę klas z ok. 4 do ok. 6 pp. Rekomendacja: zostać przy (a); decyzja należy do Was. Tabele: `tools/walka/BALANS_1711.md`, część 5.

## 41. Ewolucja petów: wszystkie czy tylko lepsze; liczby (D-058)
- Karol: ewolucje dla wszystkich petów (piesek → Cerber), legendarne z legendarnymi ewolucjami.
- Paweł: raczej tylko lepsze pety, nie każdy pospolity.
- Liczby do ustalenia: maks. poziom peta (robocze 30), ile shardów peta i tokenów krainy na ewolucję, szansa na Shard Ewolucji ze strażnika biomu.
Szczegóły: Model z trzeciej sesji 14.11: jeden stały skill na typ peta; poziom z karmienia (D-052) otwiera ewolucje; ewolucja kosztuje shardy peta (skrapowanie kopii, 1:1), jeden Shard Ewolucji (rzadki drop ze strażnika biomu) i tokeny krainy (zabijanie potworów w krainie, mniej z walk petów) — propozycja D-058. Pety nie walczą obok gracza: dają pasywne premie i mają własne strefy walk, ok. 10 petów na biom (D-059). Liczby do kalkulatora balansu razem z tempem zdobywania tokenów. Zob. [[Sesja główna 2026-11-14 (3) — zapis ustaleń]], [[Pety]].
Dopisek z 2026-11-17 (kalkulator balansu, propozycja liczb): przy dzisiejszych 10% na Shard Ewolucji wychodzi średnio 14 prób strażnika (ok. 21 minut), a pechowe 10% graczy potrzebuje ponad 31; ochrona przed pechem po 20 wygranych obniża średnią do 12. Tokeny krainy: ok. 130 na godzinę, propozycja 60 / 180 / 450 na trzy ewolucje. Wąskim gardłem są kopie z jajek: komplet ewolucji legendarnego peta (2% w jajku) to ok. 550 jajek — propozycja: liczba kopii zależna od rzadkości. Tabele: `tools/walka/BALANS_1711.md`, część 3.
**Odpowiedź:**
- Karol Balucki (2026-11-14): Wszystkie pety jednak mogą ewolłować, tylko niektóre maja legendarne ewolucje

## 42. Jajka bez dropu z potworów i wyklucie od razu — zmiana D-052
- D-052 (oba podpisy) mówi: bardzo rzadko jajka wypadają też z potworów.
- Trzecia sesja: jajka tylko w inkubatorach w każdym biomie, za Złoto, wyklucie od razu z animacją 3–10 s (Paweł); Karol wolał rzadki drop i wyklucie na czas, ale „zdał się” na Pawła.
- Do decyzji: przyjąć D-060 teraz i sprawdzić w playteście przed premierą, czy dodać drop z potworów.
Szczegóły: Propozycja D-060 zastępuje w D-052 tylko punkt o jajkach z potworów; zestawy jajek na strefę, ceny, karmienie i jawne szanse zostają. „Stajnia w mieście” z D-052 staje się inkubatorami pierwszego biomu. Drzewko petów skraca animację wyklucia i pozwala otwierać kilka jajek naraz (D-056). Wylęgarnia na czas z rozmowy 12.11 jest nieaktualna. Zob. [[Sesja główna 2026-11-14 (3) — zapis ustaleń]], [[Pety]].
Rozstrzyga: D-060
**Odpowiedź:**
- Karol Balucki (2026-11-14): rozstrzygnięte decyzjami: D-060 zatwierdzona („Tak. Dodatkowe w bundlach też dajemy oferty na jajka”)

## 43. Jajka i skrzynki za Robuxy a D-031
- D-031 (zatwierdzona przez Karola): za walutę premium nigdy jajek ani kół; losowania tylko za Złoto i tokeny z gry.
- Trzecia sesja: paczki jajek za Robuxy z jawnymi szansami (np. 10 jajek, 10% na najlepszego peta), możliwa skrzynka; obaj uznali to za dopuszczalne.
- Do wyboru: (a) zatwierdzić D-066 — nowa decyzja zastępuje ten punkt D-031; (b) odrzucić — jajka tylko za Złoto, za Robuxy sama waluta.
Szczegóły: Zasady Roblox z pytania 30: losowe nagrody kupowane za Robuxy albo za walutę kupioną za Robuxy są dozwolone, jeśli lista nagród i dokładne szanse są widoczne przed zakupem, gra sprawdza uprawnienia gracza (`PolicyService`) i pokazuje zmienione szanse przy ulepszeniach szczęścia; stawianie waluty na wynik losowy jest zakazane. Ponieważ Złoto da się kupić przez Diamenty (D-038), już dzisiejsze jajka za Złoto podpadają pod te zasady (D-052). D-066 zbiera też resztę sklepu z sesji: waluta, lepsze przedmioty, game passy (podwójna waluta, podwójna moc treningu), darmowy pet. Zob. [[Sesja główna 2026-11-14 (3) — zapis ustaleń]], [[Retencja i monetyzacja — co wolno i co działa]].
Rozstrzyga: D-066
**Odpowiedź:**
- Karol Balucki (2026-11-15): rozstrzygnięte decyzjami: D-066 odrzucona („Za Robuxy waluta oraz bundle oraz Pass startowe”)

## 44. Rybki — trzecia waluta w HUD
14.11 Game Director kazał dodać do panelu gracza trzeci licznik z ikoną złotej rybki (pod Złotem i Diamentami; atrybut gracza `Fish`). Kanon zna dwie waluty (pytanie 6). Do czego służą Rybki: waluta z łowienia, karma dla petów czy coś innego? Jak się je zdobywa i na co wydaje?
Dopisek Claude Code z 2026-11-14 (przy scaleniu): na sesjach 14.11 trzecia waluta dostała rolę z D-040 — zdobywana graniem, wydawana na game passy. Nazwę proponuje D-046 („Chrupki”), a D-031 wymieniała „Złote Rybki” jako wariant. Rybki z HUD mogą być tą walutą — do potwierdzenia. Pytanie miało u Pawła numer 29; przy scaleniu dostało numer 44, bo numery 29–43 były już zajęte.
**Odpowiedź:**
- Karol Balucki (2026-11-15): Waluta premium skipy/bundle/passy bez wydawania robux

## 45. Drzewko: gałąź Timer w Twierdzy i premia do Diamentów
- Paweł (15.11) chce w Twierdzy gałęzi **Timer** (krótsza budowa) — D-056 jej nie wymienia.
- W gałęzi Player → **Income** jest też % do zdobywanych **Diamentów**, a Diamentami (Gemami) kupuje się węzły (D-057).
- Opcje: przyjąć obie · Timer tak, Diamenty bez premii · obie odłożyć.

Szczegóły: premia do Diamentów przyspiesza kupowanie kolejnych węzłów (pętla) i może zmienić balans z D-035. Układ okna: [[Okno drzewka umiejętności]].
**Odpowiedź:**
- Karol Balucki (2026-11-16): nieaktualne

## 46. Blok bez tarczy: ile zatrzymuje i kto go ma?
- Propozycja D-073: blok i unik ma każda klasa, a tarcza daje Wojownikowi większą szansę na blok.
- Paweł wolał blok tylko z tarczą i Maga bez uniku. Rzucił też: tarcza zatrzymuje cały cios, Zwiadowca np. połowę.
- Do wyboru: (a) blok zawsze zatrzymuje cały cios, klasy różnią się tylko szansą; (b) blok z tarczą cały, bez tarczy część (np. 50%); (c) liczby dobiera agent w balansie.

Szczegóły: Sesja główna 16.11, 20:05–20:07 ([[Sesja główna 2026-11-16 — zapis ustaleń]], temat 1). Zatwierdzona D-062 mówi, że blok to cecha tarczy, a slot tarczy ma tylko Wojownik. Karol w odpowiedzi na pytanie 40 zostawił balans Wojownika agentowi.
**Odpowiedź:**
- Karol Balucki (2026-11-16): a tarcza daje Wojownikowi większą szansę na blok,a blok po porstu zmniejsza otrzymany DMG

## 47. Półbóg za Robuxy: z lepszymi statystykami czy bez przewagi?
- Karol: rasa premium Półbóg za Robuxy, z lepszymi statystykami.
- Paweł: „pay to win”.
- Do wyboru: (a) za Robuxy, z lepszymi statystykami (D-080); (b) za Robuxy, ale tylko wygląd albo inna, nie mocniejsza cecha; (c) do zdobycia w grze, np. za Rybki.

Szczegóły: Sesja główna 16.11, 20:18–20:19 ([[Sesja główna 2026-11-16 — zapis ustaleń]], temat 6). Na tej samej sesji Karol odrzucił czwarty slot umiejętności za Robuxy jako „za bardzo pay-to-win” (D-088). Przy odrzuceniu D-080 wpiszcie w uzasadnieniu wariant (b) albo (c). Rasy: D-079.
Rozstrzyga: D-080
**Odpowiedź:**
- Karol Balucki (2026-11-16): rozstrzygnięte decyzjami: D-080 zatwierdzona („Tak. Moduluje Pawłek, a jak skończą mu się tokeny to ja.”)

## 48. Wskrzeszenie w walce: legendarna umiejętność czy wcale?
- Paweł: raz na walkę powrót ze 100% HP albo szansa na powrót z malejącym HP (50%, potem 25%…).
- Karol: za mocne, najwyżej jako umiejętność legendarna.
- Do wyboru: (a) nie ma wskrzeszenia; (b) legendarne, raz na walkę, z niskim HP (np. 25%); (c) wersja Pawła z malejącą szansą.

Szczegóły: Sesja główna 16.11, 20:31–20:32 ([[Sesja główna 2026-11-16 — zapis ustaleń]], temat 10). Zatwierdzona D-068 mówi, że walka trwa, aż życie jednej strony spadnie do zera. W [[Zadania]] czeka już węzeł drzewka „Jeszcze stoję” (ostatni dech) jako sprzeczny z D-068, więc oba rozstrzygnąć razem. Sloty umiejętności: D-088.
Rozstrzyga: D-094
**Odpowiedź:**
- Claude Code (2026-11-16, okno Balans w panelu, na polecenie Karola): Karol przyjął wariant (b) („Ok przyjmuję to”) — legendarna umiejętność w slocie, raz na walkę, powrót z 25% HP, zastępuje węzeł „Jeszcze stoję”. Zapisane jako propozycja D-094: czeka na podpis Karola w panelu i potwierdzenie Pawła.

## 49. Czyj agent robi zadania bez przydziału z sesji 16.11?
- Karol: gdy z rozmowy nie wynika, czyj Claude robi zadanie, agent ma zapytać (D-093).
- Bez przydziału: balans (mana, statusy, Pancerz, blok); modele ras z Półbogiem; przebudowa Krzywego Miasteczka z wnętrzami sklepów; okno zagrody petów i tablica ogłoszeń; pomijanie walk.
- Podział z D-093 podpowiada: modele i miasto (3D) — Karol, okna 2D — Paweł, kod walki — agent Karola, który zrobił silnik v2.
- Odpowiedz tutaj albo ustaw agenta przy zadaniu (Pytania → Plan → Zadania).

Szczegóły: Modele ras: Karol najpierw powiedział, że robi je Paweł w Blenderze (20:24), a minutę później duże modele i sceny przeszły na Karola. Zadania stoją w [[Zadania]] bez pola `agent:`. Źródło: [[Sesja główna 2026-11-16 — zapis ustaleń]], temat 5.
Dopisek z 2026-11-16 (Claude Code u Karola, 21:00): Karol polecił w rozmowie zacząć pracę po sesji. Agent Karola robi od 21:00 balans i zmiany silnika walki (praca „silnik-mana-balans”) oraz plan lasu jako pasa (praca „las-pas-plan”). Modele ras, miasto, okno zagrody petów z tablicą i pomijanie walk czekają na odpowiedź.
Dopisek z 2026-11-16 (Claude Code u Karola, 21:18, z rozmowy z Karolem): modele ras robi Paweł, a agent Karola po jego wypchnięciu poprawia modele, halę wyboru i faktury. Przejście teleportu przez chmury (D-075) robi agent Karola. Bez przydziału zostają: miasto, okno zagrody petów z tablicą i pomijanie walk.
**Odpowiedź:**
- Karol Balucki (2026-11-16): Te wszystkie rzeczy na mnie "Karol"

## 50. Trening: malejący zysk zamiast stałego +1 za trafienie?
- Bez zmian (D-050: +1 za trafienie, bez limitu) trening po 10 godzinach gry daje ok. 130% puli statystyk z poziomów, a siedzenie w jednej mini-grze (Kondycja) wystarcza.
- Propozycja: pasek treningu. Każde trafienie go napełnia, seria przyspiesza (×1 / ×1,25 / ×1,5 / ×2), a kolejny punkt tej samej statystyki wymaga coraz więcej trafień.
- Skutek: trening sześciu statystyk po kolei daje ok. dwa razy więcej niż jedna mini-gra; grindu dalej nic nie blokuje.
- Do wyboru: (a) przyjąć wzór; (b) zostać przy +1 za trafienie; (c) inny pomysł.

Szczegóły: Prośba Karola z D-074 („zbalansować przyrosty tak, żeby nie opłacało się nadużywać jednej mini-gry”). Wzór zmienia zapis „+1 za trafienie” z zatwierdzonej D-050, więc potrzebuje decyzji. Liczby i założenia: `tools/walka/BALANS_1711.md`, część 6; ten sam wzór jest roboczo w prototypie mini-gier (`swiat/trening_proba/`). Przy okazji: Kondycja i Inteligencja nie mają węzła w gałęzi Training Center drzewka Twierdzy.
Dopisek z 2026-11-17 (sesja główna 20:52): trening zostaje jednym z dwóch źródeł statystyk obok poziomu (propozycja D-097; Paweł: trening „na jak największy grind”). Tempo treningu Karol zostawił agentowi. Wzoru z paskiem treningu nie omawiano. Zob. [[Sesja główna 2026-11-17 — zapis ustaleń]].
**Odpowiedź:**
- Karol Balucki (2026-11-17): Odpowiedź (a), ale teraz myślimy również z Pawełem coś na temat AFK grindu w tego typu grach - co myślisz?

## 51. Gemy: skąd ma je brać gracz bez płacenia?
- Dziś łup z potworów daje ok. 7 Gemów w 10 godzin gry, a drzewka kosztują razem 20 650.
- Sloty umiejętności są w drzewku za 25 / 70 / 125 Gemów, więc gracz bez płacenia nie ma w 10 godzin żadnego slotu.
- Do wyboru: (a) Gemy za kamienie milowe, np. +10 za poziom i +100 za pierwszego strażnika biomu (ok. 135 na godzinę); (b) sloty umiejętności za poziom, nie za Gemy; (c) jedno i drugie; (d) zostawić.

Szczegóły: Liczby z kalkulatora (`tools/walka/BALANS_1711.md`, część 4), ceny węzłów z `src/shared/SkillTreeData.luau`. Dotyczy D-057 (węzły za Gemy) oraz D-055 i D-088 (sloty umiejętności). Cel roboczy: żeby gracz bez płacenia kupił w 10 godzin ćwierć drzewka gracza, potrzeba ok. 200 Gemów na godzinę; kamienie milowe z kopalnią diamentów od 25. poziomu dają ok. 200.
**Odpowiedź:**
- Claude Code (2026-11-17, z sesji głównej 20:53): Karol i Paweł: Gemy gracz dostaje za walki i za poziom (Karol), z kopalni w Twierdzy (Paweł) i za Rebirth od 100. poziomu (pomysł Pawła, Karol: „podoba mi się”) — propozycje D-099 i D-100; ile, liczy agent, a sloty umiejętności za poziom (wariant b) nie padły. Zapis agenta z rozmowy.

## 52. Co otwiera następny biom: strażnik, poziom czy oba?
- D-057 i D-061 (oba podpisy) oraz D-032 (podpis Karola): strefy i biomy otwiera poziom postaci.
- D-076 (oba podpisy, 16.11): następny biom otwiera pokonanie strażnika biomu.
- Do wyboru: (a) tylko strażnik; (b) strażnik i próg poziomu razem; (c) tylko poziom.

Szczegóły: Las-pas w Studio i plan Bagna przyjmują roboczo wariant (a) — brama otwiera się po Strażniku. Sprawa dotyczy też notatek [[System RPG]] (poziom i dostęp do stref) i [[Karczma (Questy)]] (poziomy trudności zadań liczone w biomie).
**Odpowiedź:**
- Karol Balucki (2026-11-17): Zabicie strażnioka - bossa danego regionu

## 53. Stan gracza: czy serwer Karola pisze poziom, złoto i statystyki?
- Przejście gry 17.11: łup z walk nie trafiał do gracza, klasa ze startu nie była klasą w walce, poziom i trening nic nie zmieniały.
- Zbudowane na próbę i wdrożone w Studio (`Workspace/StanGracza`): wygrana daje Złoto, doświadczenie i Gemy, poziom rośnie, walczysz swoją klasą na swoim poziomie, trening wzmacnia bohatera. Kod Pawła jest bez zmian; usunięcie kontenera przywraca stan sprzed zmiany.
- Skutek dla okien Pawła: atrybuty Level, XP, XPMax, Gold, Gems i sześć statystyk pisze teraz ten pakiet — startowe statystyki to 30 punktów według klasy zamiast testowych 130, a pasek doświadczenia ma zmienną długość.
- Do wyboru: (a) zostaje jako wspólny moduł stanu gracza; (b) Paweł przejmuje go i przenosi do `src/`; (c) wyłączamy do czasu decyzji.

Szczegóły: Pakiet `swiat/stan_gracza/` (status: propozycja), raport w panelu „Gra się spina: łup, awans, klasa i poziom w walce”. Przyjęte roboczo, do zmiany: krzywa doświadczenia 11,71 × poziom^1,6 (z kalkulatora tempa); +10 punktów statystyk na poziom rozdzielanych samoczynnie według rozkładu klasy z `ClassData` (pytanie 55); sloty umiejętności 1/2/3 od poziomów 1/5/10, inaczej niż w D-055 i D-088 (pytanie 51); Gemy z łupu dopisują się do testowych 1000; tablica próby walki nie daje nagród; bez zapisu między sesjami. Symulacja lasu na tych liczbach: przejście w ok. 27 minut, ok. 43 walki, ok. 8 przegranych, Strażnik pada zwykle na 11. poziomie. Zadanie „Moduł statystyk gracza” nie miało przydziału (pytanie 49). Do zgłoszenia Pawłowi: darmowy „+” w oknie ekwipunku wzmacnia teraz bohatera bez limitu, wybór klasy da się zmienić w każdej chwili (D-081 mówi o wyborze przy pierwszym wejściu), premie z drzewka dalej nie działają w walce, tokenów krain i shardów HUD nie pokazuje.
Dopisek z 2026-11-17 (sesja główna 20:54): o module stanu gracza nie rozmawiano, a z tego tematu agendy omówiono tylko przegraną (pytanie 54). Ustalenia z sesji zmieniają za to roboczy pakiet: za poziom 5 punktów do rozdania przez gracza zamiast +10 rozdzielanych samoczynnie, bez statystyk za Złoto (propozycja D-097), a po przegranej trochę mniej Złota (D-098). Zob. [[Sesja główna 2026-11-17 — zapis ustaleń]].
Dopisek z 2026-11-17 (czat Karola, ok. 21:20, w trakcie sesji głównej): na pytanie, czy spięcie stanu gracza zostaje jako wspólny moduł, Karol odpisał „Paweł potwierdza te zmiany”. Na sesji samo pytanie 53 nie padło ([[Sesja główna 2026-11-17 — zapis ustaleń]], temat 3), więc odpowiedź Pawła w panelu dalej się przyda.
**Odpowiedź:**
- Karol Balucki (2026-11-17): a

## 54. Co gracz traci po przegranej walce?
- Decyzji nie ma; D-076 mówi tylko, że ma się dać przegrać.
- Przyjęte roboczo: gracz nic nie traci i dostaje 20% doświadczenia. Przegrana ze Strażnikiem daje przez to więcej doświadczenia (ok. 90) niż wygrana ze slime'em (ok. 11).
- Do wyboru: (a) nic i 20% doświadczenia; (b) nic i bez doświadczenia; (c) kara w Złocie; (d) mniejszy procent doświadczenia.

Szczegóły: 20% liczy silnik walki (`src/server/Walka/Przeciwnicy.luau`); od 17.11 przyznaje je pakiet `swiat/stan_gracza/`. Rewanż jest dozwolony od razu. Zob. pytanie 53.
Dopisek z 2026-11-17 (po sesji głównej, propozycja D-098): agent policzył sześć wariantów kary i przygotował w pakiecie stanu gracza jeden — przegrany traci 5% posiadanego Złota, ale najwyżej tyle, ile daje wygrana ze zwykłym potworem tego poziomu; Gemów nie traci, dostaje 20% doświadczenia, bez kary czasowej. W lesie to ok. 6 Złota za przegraną (najwyżej 14) i ok. 46 Złota w całym lesie przy ośmiu przegranych; pierwsze jajko się nie przesuwa, a każdą przegraną odrabia jedna walka. To jedna liczba do zmiany (z wyłącznikiem); w Studio jeszcze niewdrożone.
**Odpowiedź:**
- Claude Code (2026-11-17, z sesji głównej 20:55): Karol i Paweł: przegrany traci trochę Złota (Gemów nie), nie dostaje nagrody, ale dostaje doświadczenie, a kary czasowej nie ma (Paweł: gracz musi móc grać; Karol: „masz rację”) — wariant (c), propozycja D-098; ile Złota (pewnie procent, Karol rzucił 5%) i ile doświadczenia, policzy agent. Zapis agenta z rozmowy.

## 55. Punkty statystyk: same z poziomu, do rozdania czy za Złoto?
- D-050 mówi o statystykach za Złoto, coraz drożej; D-057 o stałym przyroście co poziom i punktach do rozdania. Brakuje reguły, jak to się łączy.
- Przyjęte roboczo: +10 punktów na poziom, rozdzielanych samoczynnie według klasy. Przycisk „+” w oknie ekwipunku dodaje punkt za darmo i bez limitu, a od 17.11 te punkty wzmacniają bohatera w walce.
- Do wyboru: (a) część punktów sama, część do rozdania przez gracza; (b) wszystko samo, a „+” kosztuje Złoto; (c) wszystko do rozdania. Do tego: ile kosztuje „+”.

Szczegóły: Zob. pytania 17, 36 i 50 (trening jako trzecie źródło statystyk) oraz 53. Dopóki „+” jest darmowy, liczby balansu z walk w Studio nie są miarodajne, gdy ktoś go używa.
**Odpowiedź:**
- Claude Code (2026-11-17, z sesji głównej 20:52): Karol i Paweł: statystyki tylko z poziomu i z treningu, a Złoto wyłącznie na przedmioty; o 21:02 ustalili 5 punktów za poziom do rozdania przez gracza (wariant c; Karol: „ja dałbym 5”, Paweł: „dobra, możemy dać 5 i zobaczymy”) — propozycja D-097. Zapis agenta z rozmowy.

## 56. Rozkład statystyk klas: profil Pawła czy wzorcowy Karola?
- Paweł 17.11 opisał profile klas na ekranie wyboru: Wojownik STR, CON i ARMOR; Zwiadowca DEX i dużo LUCK (mniej CON i STR niż Wojownik); Mag dużo INT i LUCK, najmniej CON, STR i ARMOR.
- Te same liczby w `src/shared/ClassData.luau` rozdzielają startowe punkty w pakiecie Karola `swiat/stan_gracza`, więc zmieniają balans, nie tylko wygląd karty.
- Dziś w grze profil Pawła (sumy 100): Wojownik 25/27/6/9/9/24, Zwiadowca 15/19/9/26/21/10, Mag 9/14/32/13/25/7 (STR/CON/INT/DEX/LUCK/ARMOR). StanGracza ostrzega „inne niż wzorcowe”.
- Do wyboru: (a) profil Pawła wszędzie; (b) wzorcowy Karola w walce, profil Pawła tylko na karcie; (c) wspólnie ustalić nowe liczby.

Szczegóły: Wcześniejsze liczby (wzorcowe, z [[Walka v2 — silnik, klasy i umiejętności]]): Wojownik 26/30/12/8/10/14, Zwiadowca 27/27/10/14/13/9, Mag 24/22/24/10/10/10. Powiązane: pytanie 53. Zmienił Claude Code u Pawła 17.11 na jego polecenie (karta wyboru klasy).
Dopisek z 2026-11-17 (symulacja lasu, 200 graczy na klasę i profil; las po skróceniu D-096): z profilem Pawła wszystkie klasy są słabsze niż z wzorcowym — Wojownik wygrywa ze Strażnikiem Gaju w 20% walk zamiast w 37% i przechodzi las w 32,5 minuty zamiast 27,4; Zwiadowca na trollu 30% zamiast 43%; Mag w pierwszej zagrodzie 54% zamiast 68%. Przegranych w lesie jest 11–13 zamiast 8, a rozrzut między klasami rośnie (na trollu 13 punktów procentowych zamiast 4), co dotyka D-069. Do decyzji gra czyta profil Pawła, czyli to, co gracz widzi na karcie klasy. Jeśli zostaje wariant (a), balans potworów trzeba przeliczyć pod ten profil.
Dopisek z 2026-11-18 (po odpowiedzi Karola „b”): wariant (b) jest w grze od 18.11 ok. 00:46 jako ustawienie z wyłącznikiem w pakiecie stanu gracza — w walce rozkład wzorcowy, karta wyboru klasy i `src/shared/ClassData.luau` bez zmian. Symulacja lasu po D-096 (wzorcowy / profil z karty): Wojownik ze Strażnikiem Gaju za pierwszym razem 33–39% / 24–26%, las 27,5 / 32–33 min; Zwiadowca 34–39% / 33–35%, 28 / 30–31 min; Mag 36–37% / 24–29%, 25 / 29 min; przegranych 7–9 zamiast 10–13. To robocze ustalenie z jednym podpisem — czeka na potwierdzenie Pawła (D-043); powrót do profilu z karty to jedna wartość (`ROZKLADY_KLAS` albo atrybut kontenera `RozkladyKlas`).
**Odpowiedź:**
- Karol Balucki (2026-11-17): b

## 57. Kto robi okno Kowala w Figmie?
- Karol na sesji 17.11 poprosił Pawła o okno Kowala w Figmie (2D to obszar Pawła, D-093).
- Paweł: „można dać”, ale bez modelu, z którego korzysta Karol, nie zrobi nic fajnego.
- Karol: „te rzeczy mogą być też na mnie”.
- Do wyboru: (a) Paweł; (b) agent Karola; (c) agent Karola robi grafiki, Paweł okno i skrypty.

Szczegóły: Sesja główna 17.11, 20:57 ([[Sesja główna 2026-11-17 — zapis ustaleń]], temat 5). Kowal na premierę: propozycja D-102. Logikę Kowala robi agent Karola. Odpowiedz tutaj albo ustaw agenta przy zadaniu (Pytania → Plan → Zadania).
**Odpowiedź:**
- Karol Balucki (2026-11-17): Paweł

## 58. Czy obok 5 punktów do rozdania zostaje stały przyrost?
- D-097 daje 5 punktów za poziom do rozdania przez gracza; czy zostaje też stały przyrost co poziom (D-057), na sesji nie padło.
- Dziś w grze roboczo: 5 punktów rozdaje się samo według klasy i 5 rozdaje gracz.
- Przy samych 5 do rozdania las trwa w symulacji ok. 61 minut zamiast ok. 31, a Strażnik Gaju pada za pierwszym razem w 2% prób zamiast w 29%.
- Do wyboru: (a) zostaje 5 samo + 5 do rozdania; (b) tylko 5 do rozdania i agent osłabia potwory; (c) inne liczby.

Szczegóły: Jedna liczba w `swiat/stan_gracza/dane.py` (`PUNKTY_SAMO_NA_POZIOM`, 0 = sam wariant z D-097); tabela wariantów w `swiat/stan_gracza/README.md`. Potwory były strojone pod 10 punktów na poziom. Zob. D-097, D-057, pytanie 55.
**Odpowiedź:**
- Claude Code na polecenie Karola (2026-11-20): nieaktualne — szczegół B&C wstrzymany do decyzji o kierunku (Wytwórnia pomysłów, D-115; B&C na karcie 13/30). Robocze ustawienia z próby zostają w grze bez zmian; pytanie wraca, jeśli B&C zostanie wybrane do dalszej budowy.


## 59. Szczęście początkującego: premia do pierwszej wygranej?
- Po skróceniu pasa (D-096) nowy gracz przegrywał pierwszą walkę w ok. co czwartej próbie (73–79% wygranych zależnie od klasy).
- Roboczo w grze od 18.11: do pierwszej wygranej statystyki gracza w walce są mnożone ×1,75, bez żadnego napisu; potem premia znika. W symulacji daje to 96–99,6% wygranych z Leśnym Slime'em 1. poziomu.
- Do wyboru: (a) zostaje bez napisu; (b) zostaje, ale gracz widzi krótki napis; (c) wyłączyć i zamiast tego osłabić slime'y 1. poziomu.

Szczegóły: Jedna liczba (`SZCZESCIE_POCZATKUJACEGO` w `swiat/stan_gracza/dane.py`, 0 = wyłączone) albo atrybut kontenera `SzczesciePoczatkujacego`. Jeśli gracz trafi pierwszy na slime'a 2. poziomu, wygrywa w 73–88% prób. Premia nie dotyczy kolejnych walk, więc nie zmienia tempa lasu. Zob. pytanie 56 (profil klas).
Dopisek z 2026-11-18 (po regresji końcowej): przy ×1,75 pierwsza walka została w próbach dymnych przegrana 2 razy na 7 — gracz podchodzi do najbliższego slime'a, a ten bywa na 2. albo 3. poziomie (ze slime'em 3. poziomu było 58–72% wygranych). Mnożnik podniesiony do ×2,75: slime 1. i 2. poziomu 99–100%, 3. poziomu 95–96%. Nadużyć się tego praktycznie nie da: gracz bez wygranej pokona trolla w 2–4% prób, Strażnika Gaju w 0%. Dalej jedna liczba z wyłącznikiem; opcje (a)–(c) bez zmian.
**Odpowiedź:**
- Claude Code na polecenie Karola (2026-11-20): nieaktualne — szczegół B&C wstrzymany do decyzji o kierunku (Wytwórnia pomysłów, D-115; B&C na karcie 13/30). Robocze ustawienia z próby zostają w grze bez zmian; pytanie wraca, jeśli B&C zostanie wybrane do dalszej budowy.


## 60. Zapis postępu gracza: kiedy włączamy?
- Kod zapisu jest gotowy w pakiecie stanu gracza i domyślnie wyłączony; sprawdzony tylko bez Studio, na atrapie usługi danych.
- Zapisuje: poziom, doświadczenie, Złoto, Gemy, klasę, trening, punkty, pety, wydatki, pokonanych strażników, obejrzane przeloty i strój.
- Nie zapisuje drzewka umiejętności Pawła ani przedmiotów z okna ekwipunku — bez tego gracz po powrocie straciłby drzewko, za które zapłacił Gemami.
- Do wyboru: (a) włączyć po zmianach po stronie Pawła (lista niżej); (b) włączyć już teraz na próbę tylko w Studio; (c) zostawić wyłączony do czasu przeniesienia pakietu do `src/`.

Szczegóły: Włączenie wymaga dostępu Studio do usług danych (ustawienie gry, zmienia właściciel) i zmian w plikach Pawła: ekran wyboru klasy czeka na wczytanie profilu; klasa wybierana tylko raz (D-081); zakupy drzewka zapisywane razem z profilem; wartości testowe (1000 Gemów) usunięte. Nowy gracz przy włączonym zapisie zaczyna z 0 Złota i 0 Gemów. Dziś pakiet działa tylko w Studio, więc na serwerze gry zapisu sprawdzić się nie da. Pełny opis: `swiat/stan_gracza/README.md`, rozdział „Zapis postępu”. Zob. pytanie 53.
Dopisek z 2026-11-19: po decyzji D-106 (gra do przejścia od startu do bramy Pustyni) to pytanie blokuje grę na więcej niż jedno posiedzenie — bez zapisu poziom, Złoto i przedmioty znikają po wyjściu. Włączenie wymaga zgody jednej z osób i dostępu Studio do usług danych w ustawieniach gry (robi właściciel gry).
**Odpowiedź:**
- Karol (2026-11-19): Tak. Daj zapis postępu.
Rozstrzyga: D-110


## 61. Kowal: czy robocze zasady z próby zostają?
- Kowal na próbę stoi w Studio (D-102): łup przedmiotów z walk, rozbieranie zapasów na materiały, ulepszenia +1…+5.
- Przyjęte roboczo: kuźnia w bazarze (D-049 i D-051 mówią o Twierdzy); przedmioty tylko własnej klasy, szansa 10% / 30% / 50% (zwykły / rzadki / strażnik); nowy przedmiot zakłada się sam.
- Przyjęte roboczo: podstawowy zestaw liczy się jak dziś, a przedmioty i ulepszenia dodają ponad to (pełny zestaw +5: średnia szansa wygranej z ok. 52% na ok. 84%); Wojownik bez tarczy traci blok.
- Do wyboru: (a) zostaje jak w próbie; (b) zostaje, ale z innymi liczbami — jakimi; (c) przedmioty zastępują wzór poziomu (trzeba ulepszać, żeby nadążyć za potworami).

Szczegóły: Projekt i tabele: `swiat/kowal_proba/PROJEKT.md`; raport w panelu „Kowal w bazarze: rozbieranie i ulepszanie przedmiotów (D-102)”. Koszty: 150 / 300 / 450 / 650 / 900 Złota i 1 / 2 / 3 / 4 / 6 materiałów; w symulacji pierwsze ulepszenie po ok. 8 minutach lasu, las się nie skraca, Bagno skraca się o ok. 13%. Okno jest tymczasowe; docelowe robi Paweł (pytanie 57). Bez tierów przedmiotów (D-051: „nie teraz”).
Dopisek z 2026-11-18: przy działającym kowalu przymierzalnia strojów (D-071) pokazuje i zakłada tylko posiadane przedmioty, a „Dawnego wyglądu” nie ma — nieposiadane po prostu znikają z listy, bez wyjaśnienia. Do wyboru przy okazji: przymierzalnia pozwala przymierzyć wszystko na podglądzie, a do walki liczą się tylko posiadane; albo zostają tylko posiadane z napisem „Resztę przedmiotów zdobędziesz w walkach”.
**Odpowiedź:**
- Claude Code na polecenie Karola (2026-11-20): nieaktualne — szczegół B&C wstrzymany do decyzji o kierunku (Wytwórnia pomysłów, D-115; B&C na karcie 13/30). Robocze ustawienia z próby zostają w grze bez zmian; pytanie wraca, jeśli B&C zostanie wybrane do dalszej budowy.


## 62. Dżungla: czy potwory, nazwy i trudność z próby zostają?
- Dżungla stoi w Studio jako trzeci biom; jej potwory to propozycje agenta na podstawie zarysu biomów.
- Zmienione względem zarysu: „Zwijogon” zamiast „Liściołaza” (nazwa myliła się z petem Liściolis) i nowy rzadki potwór Pancernik Ruin.
- Strażnik Wąż Stu Lian jest tak trudny jak Strażnik Topieli: gracz na tym samym poziomie wygrywa w 17–26% walk.
- Do wyboru: (a) zostaje; (b) zostaje z innymi nazwami — jakimi; (c) strażnik łatwiejszy albo trudniejszy.

Szczegóły: Potwory i liczby: raport „Dżungla stoi w Studio: trzeci biom do przejścia”; modele: raport „Dżungla: pięć potworów z Blendera do oceny”. Poziomy potworów 17–23 z kalkulatora tempa. Zarys: `swiat/biomy/PLAN_BIOMOW.md` (propozycja). Karol 17.11 o Bagnie: „Strażnik Topieli musi być trudny” — tę samą miarę agent przyjął dla Dżungli.
Dopisek z 2026-11-18 (własne efekty umiejętności): do oceny doszły (1) napisy na banerach inne niż nazwy w silniku — „Usypiający pyłek”, „Plunięcie jadem”, „Ukąszenie”, „Kokosy z góry”, „Kamuflaż”; (2) kły Węża mało kontrastowe na jasnej posadzce areny; (3) płyty Pancernika szare jak on sam; (4) czy Wąż ma mieć własną ozdobę trucizny; (5) fala na ziemi przy kokosach; (6) dźwięki: pyłek gra „zarodniki”, jad „plusk galarety” — do odsłuchu. Raport: „Dżungla: własne efekty umiejętności potworów”.
**Odpowiedź:**
- Claude Code na polecenie Karola (2026-11-20): nieaktualne — szczegół B&C wstrzymany do decyzji o kierunku (Wytwórnia pomysłów, D-115; B&C na karcie 13/30). Robocze ustawienia z próby zostają w grze bez zmian; pytanie wraca, jeśli B&C zostanie wybrane do dalszej budowy.


## 63. Postać gracza w świecie: bohater klasy zamiast awatara?
- Dziś po świecie chodzi zwykły awatar Roblox, a bohater klasy (Wojownik, Zwiadowca, Mag) pojawia się tylko w walce.
- Karol 18.11 zlecił próbę: po wyborze klasy gracz chodzi po bazarze i biomach modelem swojego bohatera w założonym stroju.
- Do wyboru: (a) bohater klasy wszędzie; (b) awatar w świecie, bohater tylko w walce — jak dotąd; (c) gracz sam wybiera w ustawieniach.

Szczegóły: Próba powstaje w `swiat/bohater_swiat/` (kontener `Workspace/BohaterSwiat`) z wyłącznikiem, który przywraca awatar bez przebudowy. Za (a): gracz widzi w świecie strój i przedmioty z D-071, a rasy z D-079 mają sens także poza walką. Za (b): gracze Roblox są przywiązani do własnego awatara, a bohater z klocków to więcej części na ekranie telefonu. Wynik próby i zrzuty dojdą w raporcie w panelu.
Dopisek z 2026-11-18 (po próbie w Studio): bohater chodzi po świecie w stroju gracza u wszystkich trzech klas; raport w panelu „Bohater klasy chodzi po świecie zamiast awatara” ze zrzutami i modelami 3D. Wyłącznik bez przebudowy: atrybut `BohaterWSwiecie = false` na `Workspace/BohaterSwiat`. Na komputerze 60 klatek na sekundę także z dwunastoma bohaterami naraz; telefon niesprawdzony. Drugi wybór przy okazji: bieg liczony przez kod (jest dziś) czy ręcznie zrobiony klip biegu w modelach postaci.
Dopisek z 2026-11-18 (wieczór): bieg liczony przez kod został poprawiony — prostsze kolana, praca rąk, poły stroju i szata kota w ruchu, brak ślizgu stopy przy przeszkodzie. Paski klatek trzech klas są w raporcie „Bohater w świecie: nowy bieg trzech klas”. Wybór „bieg z kodu czy ręczny klip w modelach” zostaje otwarty.
Dopisek z 2026-11-26 (Claude Code u Pawła, podgląd — do zgody Karola):
- Paweł chce biegać po świecie kotem wybranej rasy (modele według jego rzutów), nie bohaterem klasy.
- Podgląd działa u Pawła obok pakietu Karola: bohater klasy jest u gracza chowany przez umowę `RuchBohatera "przezroczystosc"`, pliki Karola bez zmian.
- Do decyzji Karola: przenieść to do „Bohatera w świecie” (kot rasy jako ciało bohatera, ze strojem i biegiem z kodu) czy zostawić osobno.
- Paweł (26.11, wieczór): kota mają widzieć wszyscy gracze; bohater klasy to tylko podgląd klasy, nie postać w świecie. Dlatego podgląd w czasie gry wyłącza „Bohatera w świecie” wyłącznikiem Karola (`BohaterWSwiecie`), dopóki `KotyRasSwiat.Wlaczone` jest prawdą — czeka na zgodę Karola.
- Stroje i przedmioty na kocie: przedmioty sklepu są zbudowane na ciało ludzika, kot potrzebuje własnych wersji — nie zrobione, do ustalenia z Karolem.
- Dopisek 29.11 (agent Pawła): przykładowe stroje na kota są — moduł `src/shared/StrojeKota.luau`, zestawy Ucznia i Tropiciela, podgląd `Workspace/KotyZestawyPodglad` (propozycja D-183).
Szczegóły: wzory w `ReplicatedStorage.KotyRasSwiat`, skrypt `src/client/KotRasySwiatClient.client.luau`, wyłącznik — atrybut `Wlaczone` folderu. Ograniczenia podglądu: widzi go tylko sam gracz; tylko klipy spoczynku i chodu Kota-Maga (chód przyspieszany do tempa biegu); klipy rejestrowane sposobem działającym tylko w Studio — do prawdziwej gry trzeba wgrać animacje; strój i broń gracza nie są pokazywane na kocie.
**Odpowiedź:**
- Claude Code na polecenie Karola (2026-11-20): nieaktualne — szczegół B&C wstrzymany do decyzji o kierunku (Wytwórnia pomysłów, D-115; B&C na karcie 13/30). Robocze ustawienia z próby zostają w grze bez zmian; pytanie wraca, jeśli B&C zostanie wybrane do dalszej budowy.


## 64. Mini-gry w stylu walki: co zostaje, co zmienić?
- Karol 18.11 zlecił mini-gry „pod takimi kątami i w takich efektach jak walki”; próba stoi w Studio (`Workspace/TreningProba`).
- Całość do wyboru: (a) nowy wygląd zostaje; (b) wraca kamera z góry; (c) zostaje z poprawkami z listy niżej.
- Osobno do oceny: wielkość napisów na telefonie, kadr Siły i Run, kiedy sypie się konfetti.

Szczegóły: Kamera stoi nisko i z ukosa (kąt 44–51° zamiast 70°), dojeżdża w odliczaniu i robi zbliżenie na postać po rundzie; przy trafieniach wyskakują komiksowe napisy, po rundzie z punktem statystyki sypie się konfetti; ćwiczy bohater klasy (zależy od pytania 63). Zasady gier, przyrosty i dźwięki są bez zmian. Drobne wybory: (1) duże słowa — „SERIA 5!” zajmuje ok. ćwierci szerokości ekranu 667 × 375 — zmniejszyć na telefonie czy zostawić; (2) Siła: bohater stoi półprzezroczysty przed kamerą, a kule stref zostają w kadrze zbliżenia po rundzie — chować je jak miecz; (3) Runy: kadr zza ramienia przycina bohatera przy lewej krawędzi; (4) konfetti za punkt statystyki (dziś), po każdej ukończonej rundzie albo tylko po rundzie bez pudła; (5) słowa Siły „PAF!”, „ŁUP!”, „TRACH!”, „BAM!”, „POW!” zamiast pochwał; (6) postać obraca się do kamery po rundzie; (7) radość kota-Maga jest mało widoczna (klip z pakietu bohatera). Zrzuty i wynik próby: raport w panelu „Mini-gry Training Center w stylu walki: kamera, napisy, konfetti”; opis wyborów 14–17 w `swiat/trening_proba/PROJEKT.md`.
Dopisek z 2026-11-19: Karol zdecydował o otoczeniu (D-108) — mini-gry w sceneriach krain zamiast areny w murach; kamera, napisy i konfetti zostają do oceny jak wyżej.
**Odpowiedź:**
- Claude Code na polecenie Karola (2026-11-20): nieaktualne — szczegół B&C wstrzymany do decyzji o kierunku (Wytwórnia pomysłów, D-115; B&C na karcie 13/30). Robocze ustawienia z próby zostają w grze bez zmian; pytanie wraca, jeśli B&C zostanie wybrane do dalszej budowy.


## 65. Stare zadania z 12–17.11: zamknąć te dziewięć?
- Przy przeglądzie listy zadań dziewięć pozycji wygląda na nieaktualne, ale to nie agent o tym decyduje.
- Do wyboru: (a) zamknąć wszystkie; (b) zamknąć poza wskazanymi — wpisz numery z listy niżej.

Szczegóły: (1) obejrzeć walkę v2 i raport „Walka v2 na ekranie” z decyzją o obrysie postaci — walkę zastąpił silnik v3; (2) spisać błędy z 13.11 w `Workspace/TestWalki` — to stary prototyp; (3) mapa teleportacji jako grafika z ramką i pinami (Backlog) — działa teleport przez chmury (D-075, D-076); (4) porównanie Krzywego Miasteczka w Blenderze i w Roblox, prośba Pawła z 14.11 — decyzja o Blenderze zapadła (D-029); (5) obejrzeć demo `Workspace/DemoLesnaBaza` z 12.11; (6) Krzywe Miasteczko: kolorystyka i czytelność budynków (pytanie 33) — miasteczko jest dziś bazarem (D-084); (7) „odpowiedzieć na pytania 50 i 51” oraz „na pytanie 52” — pytania mają odpowiedzi, zostały tylko wybory z raportu „Kalkulator balansu” i dopiski pod pytaniami 6, 8, 9, 32 i 38; (8) Paweł: `git pull`, panel, imię w Ustawieniach, pytanie 27 — pytanie zdjęte 16.11, Paweł korzysta z panelu i Telegrama; (9) zadania dla agenta osoby (D-072) — decyzja zatwierdzona, nie wiadomo, czy część Pawła jest zrobiona.
**Odpowiedź:**
- Claude Code na polecenie Karola (2026-11-20): nieaktualne — Karol 20.11: większość starych spraw jest nieaktualna — dziewięć zadań z listy zamknięte jak w wariancie (a) (przeniesione do „Zrobione” jako zdjęte).


## 66. Nowa muzyka: które z pięciu utworów zostają?
- Karol 18.11 zlecił „zaprojektuj pozostałe muzyki”; powstało pięć utworów po 90 s: walka, walka ze Strażnikiem, mini-gry, drugi utwór Bagna, drugi utwór Dżungli.
- Do wyboru przy każdym: zostaje, do poprawki (napisz, co zmienić) albo odpada.
- Osobno: czy walka i mini-gry mają mieć własną muzykę zamiast przyciszonej muzyki krainy.

Szczegóły: Utwory są z tego samego generatora i w tej samej palecie instrumentów co pierwsza partia (ElevenLabs Music v2.5 przez Higgsfield, 65,4 kredytu, zostało 139,6). Nikt ich jeszcze nie słyszał — pliki poszły do Karola na telefon, gotowe wersje trafią do `assets/audio/muzyka/`. Do Roblox wejdą jako jeden plik z pięcioma utworami (gra odtwarza odcinki), żeby zużyć jedno wgranie zamiast pięciu: konto ma 10 wgrań audio na miesiąc, 6 zużytych, 2 pójdą na muzykę Bagna i Dżungli z pierwszej partii. Wgranie dopiero po odsłuchu i wyraźnej zgodzie. Kto wybiera: Karol (dźwięk i muzyka, D-093); Paweł może zgłosić uwagi.
Dopisek z 2026-11-18 (po obróbce i próbie w Studio): gotowe wersje są w `assets/audio/muzyka/` (pełne `.mp3` do odsłuchu, `_petla.ogg` do gry), a wspólny plik na jedno wgranie to `assets/audio/arkusz/muzyka_arkusz_b.ogg` (6 min 35 s). Gra już przełącza muzykę na walkę, Strażnika i mini-grę — w próbie z dźwiękiem zastępczym, bo nic z tej partii nie jest wgrane. Uwaga do odsłuchu: utwór mini-gier ma w pełnej wersji cichszy wstęp (ok. 7,5 s), którego w grze nie będzie. Raport w panelu: „Muzyka: Bagno i Dżungla wgrane, pięć nowych utworów, muzyka walki i mini-gier w grze”.
**Odpowiedź:**
- Claude Code na polecenie Karola (2026-11-20): nieaktualne — muzyka do B&C czeka razem z całą grą (D-115); limit wgrań audio w tym miesiącu prawie wykorzystany. Pliki zostają w `assets/audio/muzyka/`; wybór utworów wraca przy publikacji B&C.


## 67. Rasy: te same klocki co człowiek czy własne proporcje?
- Pilotaż (elf, ork) stoi na klockach Rycerza: każdy przedmiot człowieka pasuje od razu, klipy klas działają bez zmian.
- Rzuty Pawła są smuklejsze, ork masywniejszy, goblin mniejszy — same klocki tego nie oddają.
- Do wyboru: (a) te same klocki i skala całej postaci (ork 1,08, goblin 0,88) — tak jest teraz; (b) własne klocki ras — bliżej rzutów, ale każdy przedmiot trzeba dopasować do każdej rasy.

Szczegóły: To pytanie z sekcji „Do ustalenia” notatki [[Rasy — rzuty dla modelarza]], teraz z modelami do porównania: raport w panelu „Modele ras z rzutów Pawła: elf i ork do oceny (pilotaż)” (plansze „rzut i model”, modele 3D). Na rzutach tułów z rękami to ok. 0,45 wzrostu, w modelu 0,78 (pomiar przybliżony). Przy (a) rasę odróżniają skóra, twarz, uszy, włosy, rogi, kły, ogon, aureola i kolor spodenek, a wielkość to mnożnik całego modelu, więc ekwipunek rośnie razem z postacią. Przy (b) kontrakt z D-071 („przedmiot pasuje do typu ciała”) oznacza osobne dopasowanie 20 przedmiotów bohaterów do każdej rasy. Pozostałe cztery rasy powstają na razie według (a). Opis: `swiat/postacie/RASY.md`.
Dopisek z 2026-11-18: komplet sześciu ras stoi na tym założeniu — plansza zbiorcza obok człowieka w raporcie „Sześć ras z rzutów Pawła: komplet modeli do oceny”. Najdalej od rzutu jest goblin (na rysunku duża głowa i cienkie ręce) i ork (masywne ciało).
Dopisek z 2026-11-18 (Paweł w rozmowie z Claude Code, do potwierdzenia w panelu): „w momencie wybierania rasy (…) wyświetli się zamiast ludzika bazowego model, który zrobił Karol, zależnie od rasy, z bazowym ubraniem” — ekran wyboru pokazuje już figury z `Workspace/RasyProba` (dzisiejsze klocki i skale, wariant a).
**Odpowiedź:**
- Claude Code na polecenie Karola (2026-11-20): nieaktualne — szczegół B&C wstrzymany do decyzji o kierunku (Wytwórnia pomysłów, D-115; B&C na karcie 13/30). Robocze ustawienia z próby zostają w grze bez zmian; pytanie wraca, jeśli B&C zostanie wybrane do dalszej budowy.


## 68. Rasa a klasa Mag: Mag jest kotem
- Mag to kot z własnym ciałem; rasy są ciałem człowieka, więc szata i kapelusz Maga na nie nie pasują.
- D-079 mówi „po wyborze klasy ekran ras”, ale nie rozstrzyga, jak wygląda Mag-elf albo Mag-ork.
- Do wyboru: (a) Mag dowolnej rasy na ciele człowieka — potrzebne nowe przedmioty Maga dla człowieka, kot zostaje maskotką; (b) klasa Mag bez wyboru rasy (zawsze kot).

Szczegóły: Wyszło przy budowie modeli ras (D-104): przedmioty mają typ ciała (`czlowiek` albo `kot`, D-071) i założenie szaty kota na ciało człowieka kończy się błędem. Dotyczy też logiki ras, którą robi sesja Pawła (D-079), i ekranu wyboru (D-081). Opis: `swiat/postacie/RASY.md` pkt 9.
Dopisek z 2026-11-18 (Paweł w rozmowie z Claude Code, do potwierdzenia w panelu): „po wyborze ten model ma być na graczu (…) gracz wybierze demona i chodzi demonem; dziś są modele rycerza, łucznika i kotka, a chciałbym, żeby ten model był zamiast tego” — czyli rasa zamiast modelu klasy także u Maga (bliżej wariantu a: Mag na ciele rasy; brakuje przedmiotów i klipów Maga dla ciała człowieka).
**Odpowiedź:**
- Claude Code na polecenie Karola (2026-11-20): nieaktualne — szczegół B&C wstrzymany do decyzji o kierunku (Wytwórnia pomysłów, D-115; B&C na karcie 13/30). Robocze ustawienia z próby zostają w grze bez zmian; pytanie wraca, jeśli B&C zostanie wybrane do dalszej budowy.


## 69. Rasy: drobne wybory wyglądu
- Przy modelach ras wyszło kilka małych wyborów; pilotaż przyjął robocze odpowiedzi.
- Najważniejsze: co robi hełm z uszami, rogami i włosami; kolor spodenek orka; który rzut goblina.
- Można odpowiedzieć na wybrane punkty, reszta zostaje jak w pilotażu.

Szczegóły: (1) Hełm i kaptur dziś chowają włosy w całości, a uszy przechodzą przez ściankę — zostawić, chować też uszy czy robić hełmy z wycięciami na uszy i rogi; (2) spodenki orka: w zamówieniu rzutu brązowe, na rysunku wielokolorowe, model ma brązowe (zlewają się z butami); (3) goblin: pierwszy rzut czy „wariant 2” (większa głowa, cieńsze ręce) — w budowie jest pierwszy; (4) buty: rasy mają brązowe buty jako część ciała, goły Rycerz i Zwiadowca są boso — ujednolicić?; (5) rękawice bez palców mają dłoń w kolorze skóry człowieka, więc ork dostaje ludzkie dłonie — przedmioty mają brać kolor skóry rasy?; (6) spoczynek rasy na ekranie wyboru: klipy są skopiowane z Rycerza (ręka jak do miecza) — zrobić neutralny?; (7) demon: ikona wyboru ma spiczaste uszy, rzut ich nie ma — model będzie bez uszu; (8) Półbóg: czy aureola i świecące oczy zostają pod hełmem (wygląd zależy też od pytania 47). Opis i liczby: `swiat/postacie/RASY.md` pkt 8 i 9.
Dopisek z 2026-11-18 (po komplecie sześciu ras): doszły trzy punkty. (9) Rogi demona: połowa siedzi w hełmie i kapturze, wystają ok. 0,4 studa nad nie — te same trzy możliwości co przy uszach. (10) Ogon demona jest sztywny na biodrach; ruchomy ogon wymagałby własnych kości, a wtedy demon nie dzieli klipów z człowiekiem. (11) Uszy goblina wystają przez hełm najbardziej (ok. 0,7 studa), uszy orka są prawie całe schowane. Raport: „Sześć ras z rzutów Pawła: komplet modeli do oceny”.
**Odpowiedź:**
- Claude Code na polecenie Karola (2026-11-20): nieaktualne — szczegół B&C wstrzymany do decyzji o kierunku (Wytwórnia pomysłów, D-115; B&C na karcie 13/30). Robocze ustawienia z próby zostają w grze bez zmian; pytanie wraca, jeśli B&C zostanie wybrane do dalszej budowy.


## 70. Strażnicy Bagna i Dżungli: zdjąć im 30% życia?
- Symulacja przejścia gry: z samym bohaterem gracz wygrywa ze Strażnikiem Topieli i Wężem Stu Lian 12–28% walk i co siódmy–ósmy gracz odbija się od nich pięć razy lub więcej.
- Propozycja: obu Strażnikom −30% życia (ostrożniej −15%) i potworom Dżungli +25% doświadczenia; utyka wtedy 2–3% graczy, a gra skraca się tylko z 75 do 66 minut.
- Do wyboru: (a) −30% i +25%; (b) −15% i +25%; (c) bez zmian — Strażnicy mają być trudni, gracz ma sięgać po mini-gry, pety i przedmioty.

Szczegóły: Karol 17.11 ustalił na czacie, że Strażnik Topieli ma być trudny — dlatego to pytanie, a nie zmiana. Z mini-grami, petami i kowalem utyka dziś 0–4% graczy, więc trudność Strażników wymusza korzystanie z dodatków; bez dodatków boli (niecierpliwy gracz utyka w 21–42% przypadków). Osobna sprawa z tego samego rachunku: kara za przegraną zabiera graczowi, który nie wydaje, 27% zarobionego Złota (niecierpliwemu 42%) — do rozstrzygnięcia razem z propozycjami D-097–D-100. Liczby i założenia: `swiat/przejscie_gry/PRZEJSCIE_W_LICZBACH.md`; raport w panelu „Przejście gry w liczbach…”.
**Odpowiedź:**
- Karol (2026-11-19): Nie wiem czy 30% to nie za dużo. Gracz słusznie ma się pomęczyć. Może jakieś 15%?
Rozstrzyga: D-111 (życie −15%); doświadczenie z potworów Dżungli +25% zostaje otwarte
- Karol (2026-11-27, wybór w oknie pytania agenta; zapisał agent): „Tak, +25%” — doświadczenie z potworów Dżungli ×1,25 (D-165).


## 71. Paweł: makieta okna „Shop” a sklep zbrojmistrza
- W Studio stoi skrypt Pawła `ShopClient` z makietą okna „Shop”; przy zbrojowni otwierał się razem z tymczasowym oknem sklepu Karola.
- Sklep chowa dziś makietę u gracza przy zbrojowni (tylko w grze, niczego nie zmienia w miejscu); wyłącznik: atrybut `ChowajOknoShop = false` na `Workspace/SklepProba`.
- Do wyboru: (a) tak zostaje do czasu docelowego okna Pawła; (b) wyłączyć chowanie; (c) Paweł podpina swoje okno pod kupno i tymczasowe okno znika.

Szczegóły: Skryptu `ShopClient` nie ma w repozytorium ani w `src/` — jest tylko w miejscu gry, więc narzędzia go nie widzą; prośba do Pawła o dodanie go do repo razem z nowymi oknami (Kowal, Mag, sklepy). Umowa dla okna sklepu (pola przedmiotu, prośba `kup <id>`, odmowy) jest opisana w `swiat/sklep_proba/README.md` i `swiat/postacie/SKLEP_PRZEDMIOTY.md`. Kliknięcie w samą figurę zbrojmistrza otwiera dziś makietę Pawła, a E — okno sklepu. To pytanie do Pawła (jego okna, D-093).
**Odpowiedź:**
- Karol Balucki (2026-11-21): a

## 72. Przyciąć grę do jednego rdzenia: który wariant?
- Film twórcy hitu i nasza diagnoza z 13.11 mówią to samo: jedna prosta czynność, jedna liczba, moment do nagrania, telefon najpierw, szybko do prawdziwych graczy.
- (a) Szybki grinder: walka rozstrzyga się w 1–2 s w świecie, potwór odlatuje, pełna walka tylko przy Strażnikach; gracz widzi jedną liczbę „Moc”; karczma, Twierdza, drzewka, rasy, plansza, dungeony, arena i gildie zamrożone do czasu danych.
- (b) BONK: gracz sam uderza potwory w czasie rzeczywistym — więcej pracy, mocniejszy moment do nagrania. (c) Zostaje obecny kształt, tylko dopieszczamy.
- Osobno: kiedy pierwsza publiczna wersja testowa i czy wydajemy Robuxy na reklamę.

Szczegóły: Pełna analiza, tabela zasad i lista konfliktów z zatwierdzonymi decyzjami: [[Diagnoza 2026-11-19 — prostota i szansa na hit]]. Rekomendacja agenta: (a) jako najszybsza droga do graczy, (b) jeśli pomiar pokaże, że rdzeń jest za bierny. Zamrożenie nie kasuje kodu — systemy wracają, gdy gracze zostają (bramka z [[Ocena potencjału gry]]: powroty następnego dnia 15–20%). Przycięcie dotyka plików i decyzji Pawła (wybór klasy, drzewko, okna) — potrzebne zdanie obu osób. Przed jakimkolwiek wypuszczeniem i tak trzeba: sprawdzić grę na prawdziwym telefonie, przenieść ją z prób w Studio do prawdziwej gry i włączyć telemetrię (D-023).
Dopisek z 2026-11-19 (wieczór, po przeglądzie rynku): rekomendacja agenta zmienia się na (b) BONK z fizyką — trendy listopada to ragdoll i rzucanie (Hyper Realistic Ragdoll, Throw Food For Animals), jajka i pety oraz urocze zwierzęta (Cat Battles), a algorytm od czerwca nagradza powroty w oknie 28 dni i grę ze znajomymi. Proponowana decyzja biznesowa: jedna gra naraz, publiczna wersja testowa w ok. 3 tygodnie, progi z góry (co najmniej 30% powrotów następnego dnia → reklama ok. 35 tys. Robux i aktualizacje co tydzień; 15–30% → poprawki rdzenia; poniżej 15% → inny rdzeń z tych samych zasobów), bez klonu „Steal an Egg”. Szczegóły: rozdział „Rynek 19.11.2026 i decyzja biznesowa” w [[Diagnoza 2026-11-19 — prostota i szansa na hit]].
**Odpowiedź:**
- Karol (2026-11-19): Okej. Może to zrobimy. Podczas nocy na Opusie zrób tę grę w całości. To jest prosta gra, wedle twojego opisu. Zezwalam na wszystko w tej gestii oraz na korzystanie z Higgsfield.
Rozstrzyga: D-112

## 73. Ring Potworów jako druga gra: kiedy budujemy?
- Karol i Paweł 19.11: druga gra — jajka, potwory z Księgi, trening AFK, wspólny ring serwera, na którym kilka potworów bije się do ostatniego.
- Ocena agenta: mocny pomysł, w pokazaniu się i momencie do nagrania mocniejszy od BONK; używa najwięcej z tego, co mamy (silnik walki, modele potworów, jajka, areny).
- Do wyboru: (a) po pomiarze BONK jako druga próba; (b) zaraz po nocnej budowie BONK, równolegle; (c) Ring zamiast BONK.

Szczegóły: Opis, ocena wobec zasad z filmu i sześć poprawek agenta (przycisk dopingu w walce, rundy po ligach Mocy, nagroda dla każdego uczestnika, rytm rund, bez skojarzeń z walkami zwierząt i hazardem, Siła trenera bez utraty postępu): [[Ring Potworów — pomysł]]. Nocna budowa BONK tworzy wspólne klocki (jajka, pety, zapis, efekty, mapy), które Ring też wykorzysta.
**Odpowiedź:**
- Claude Code na polecenie Karola (2026-11-20): nieaktualne — zastąpione oceną w Wytwórni pomysłów (D-115): Ring Potworów jest pomysłem w lejku (`Wytwórnia/Pomysły/Ring Potworów`), a kolejność budowy ustala sesja według karty oceny i najtańszego testu (pytanie 75).


## 74. BONK: publikujemy jako osobną grę do pomiaru?
- BONK zbudowany w nocy 19/20.11: trzy krainy, pałki, pety, Strażnicy; próba w Studio 33/33, ikona i trzy miniatury gotowe.
- Publikacja to decyzja ludzi (D-112): nowe miejsce w grupie (D-044), kroki w `swiat/bonk/README.md`.
- Do wyboru: (a) publikujemy po próbie we dwóch; (b) najpierw poprawki po waszym graniu, potem publikacja; (c) nie publikujemy, wracamy do B&C.

Szczegóły: Cel pomiaru i progi z propozycji decyzji biznesowej (co najmniej 30% powrotów następnego dnia → reklama i aktualizacje co tydzień; 15–30% → poprawki rdzenia; poniżej 15% → inny rdzeń) w [[Diagnoza 2026-11-19 — prostota i szansa na hit]]. Opis gry i stan budowy: [[BONK — projekt prototypu]]. Raport w panelu ze zrzutami i planszą klatek demo.
**Odpowiedź:**
- Karol (2026-11-20): A — publikujemy po próbie we dwóch.
Rozstrzyga: D-113

## 75. Wytwórnia: który pomysł idzie do najtańszego testu?
- Na karcie oceny (agent, 20.11): Monster Evolution 26/30, Sleeping Giant Heist 25, Ring Potworów 23, Smash Tower 23, BONK naprawiony (Chain Reaction) 22, BONK dziś 19, B&C 13.
- Każdy pomysł ma w notatce najtańszy test na 2–3 dni; buduje się jeden naraz.
- Do wyboru: jeden z pomysłów do testu albo inny — oceńcie kartą w panelu (Wytwórnia).

Szczegóły: Notatki i oceny: [[00 Wytwórnia pomysłów]] (lejek, krytyka agenta, pre-mortem). Oceny agenta to szacunek, nie dane od graczy — spór rozstrzygnie test z ludźmi. Badanie rynku i zasady twórcy, którego ogląda Karol: [[Radar trendów]], [[Mózg — zasady hitu Roblox]].
Dopisek z 2026-11-20 (sesja główna 18:59): Karol i Paweł przedstawili po jednym nowym pomyśle — pet-arenę Karola i „Super Kitty Brawlers” Pawła (propozycja D-116: karty do lejka). Karol: oba trzeba jeszcze ocenić kartą i krytyką agenta; wyboru do najtańszego testu nie było. Zapis: [[Sesja główna 2026-11-20 — zapis ustaleń]].
**Odpowiedź:**
- Karol (2026-11-20): do budowy idzie Pet Arena (pomysł z sesji 20.11; agent 27/30, Karol 28/30).
Rozstrzyga: D-118



## 76. BONK: porzucić czy dokończyć próbę i pomiar?
- Karol na sesji 20.11 zaproponował porzucić BONK i budować nowe gry na jego zasobach, ale zastrzegł, że to nie jest ostateczna decyzja i czeka na opinię agenta.
- D-113 (podpis Karola) mówi co innego: próba we dwóch, publikacja jako osobna gra i pomiar powrotów.
- Do wyboru: (a) porzucamy, zasoby idą do nowych gier; (b) kończymy próbę i pomiar, potem decyzja według progów; (c) poprawiamy BONK (wariant Chain Reaction, 22/30) i traktujemy go jako jeden z testów obok nowych pomysłów.
Rozstrzyga: D-117

Szczegóły: Źródło: [[Sesja główna 2026-11-20 — zapis ustaleń]] (18:52 propozycja, 18:58 zastrzeżenie). Stan faktyczny: BONK ma prywatną wersję testową (D-113), w Wytwórni 19/30 z werdyktem „popraw” ([[BONK]]), a Karol po zagraniu napisał, że znudził mu się po paru minutach ([[Lekcje z prototypów]]). Uwaga agenta (D-114, nie z rozmowy): porzucenie bez pomiaru kłóci się z zasadą wytwórni „prawdziwi gracze rozstrzygają spory” ([[00 Wytwórnia pomysłów]]), a pomiar jest tani, bo gra już stoi; z drugiej strony czas jednej gry naraz jest ograniczony. Pełna opinia po krytycznym myśleniu jest zadaniem w [[Zadania]].
**Odpowiedź:**
- Karol (2026-11-20): (a) porzucamy BONK, zasoby i wiedza idą do Pet Areny — „to nie tak, że czas i tokeny były stracone”. Opinia agenta (zgodna): BONK nudzi nawet nas, naprawa i tak wymienia rdzeń, a pomiar słabej gry nie powie nic o rynku; prywatna wersja testowa zostaje.

## 77. Pet Arena: wystawić prywatną wersję testową dla Was dwóch?
- Prototyp stoi w Studio w pliku lokalnym (próba 28/28); żeby zagrać we dwóch i z telefonu, trzeba go opublikować jako prywatną grę, jak BONK 20.11.
- Do wyboru: (a) tak — agent publikuje prywatnie na koncie Karola i zaprasza Pawła; (b) najpierw Karol gra sam w Studio i mówi, co poprawić; (c) nie teraz.
- Publicznie nic nie idzie bez osobnej decyzji.

Szczegóły: Publikacja prywatna sprawdza też prawdziwy zapis postępu i telefon. Kroki są w `swiat/pet_arena/README.md`. Projekt i lista rzeczy do strojenia: [[Pet Arena — projekt prototypu]]; karta: [[Pet Arena]]. Przeniesienie do grupy przed startem publicznym — pytanie 31.
Dopisek z 2026-11-21: po notatce [[Nowa era Roblox 2026 — pięć zmian]] agent poleca (a) zaraz po przebudowie z 21.11 — okno trendu trwa tygodnie, a dopracowywanie gry, zanim zagra w nią ktoś spoza zespołu, to błąd, przed którym film ostrzega.
Dopisek z 2026-11-21 (po analizie trendu): okno jest krótkie — prywatny test z ludźmi spoza zespołu do ok. 28.11 (Roblox pozwala zaprosić do 10 testerów; najlepiej osoby 16+, bo tacy będą pierwszymi publicznymi graczami), publiczny test najpóźniej ok. 5.12. Szczegóły: [[Pet Arena — ocena wobec trendu 2026-11-21]].
**Odpowiedź:**
- Karol (2026-11-21): (a) tak — zgoda na prywatną wersję testową („zgadzam się na wszystko”); publicznie nic bez osobnej decyzji.

- Karol Balucki (2026-11-21): tak

## 78. Pet Arena: loch czy jaskrawa, zamknięta arena?
- Karol na sesji 21.11 myślał o lochu albo więzieniu, ale w grę będą grać też dzieci, a one wolą jaskrawe kolory; nie wybrał.
- Pewne jest tylko, że arena ma być zamkniętą przestrzenią.
- Do wyboru: (a) loch albo więzienie; (b) zamknięta arena w jaskrawych kolorach, np. stadion albo koloseum z zabawek; (c) agent pokazuje po jednym zrzucie obu wersji i wtedy wybór.

Szczegóły: [[Sesja główna 2026-11-21 — zapis ustaleń]] (18:28–18:29). Karol dodał, że liczy się tu z cudzym zdaniem — z zapisu nie wynika, czy mówił do agenta, czy do Pawła. Zdanie agenta (D-114): (b) — gra ma być dla każdej grupy wiekowej (D-022), a ciemna klatka z bijącymi się zwierzakami budzi skojarzenie z walkami zwierząt, którego mieliśmy unikać ([[Ring Potworów]]); zmienię zdanie, jeśli dzieci znajomych wybiorą ciemną wersję ze zrzutów. Od odpowiedzi zależy przebudowa sceny (propozycja D-119).
**Odpowiedź:**
- Claude Code u Karola (2026-11-25): nieaktualne — Pet Arena jest wstrzymana, wracamy do Blocky & Crycket (D-139, oba podpisy). Zdjęte z kolejki na polecenie Karola z 25.11 („wyczyść dashboard z pytań nieaktualnych”).

## 79. Pet Arena: czy Karol decyduje o niej sam?
- Karol 21.11, sam na sesji: agent może wykonywać jego polecenia o Pet Arenie bez wiedzy Pawła, bo to jego pomysł i projekt.
- D-043, ustalona przez obu 14.11, mówi: jedna osoba decyduje, druga potwierdza.
- Do wyboru: (a) wyjątek — przy Pet Arenie wystarcza podpis Karola; (b) bez zmian — Karol prowadzi grę, a Paweł potwierdza albo cofa jak dotąd.

Szczegóły: [[Sesja główna 2026-11-21 — zapis ustaleń]] (18:31). Pawła nie było na sesji; D-118 (budowa Pet Areny) dalej czeka na jego potwierdzenie, a 20.11 miał wątpliwość co do pomysłu. Dla pracy agenta oba warianty znaczą to samo: zlecenia Karola wykonuje od razu, na roboczych ustaleniach z jednym podpisem. Różnica jest tylko taka, czy Paweł może decyzję o Pet Arenie cofnąć. Zasadę podpisów zmieniają obaj, więc najlepiej, żeby odpowiedział tu Paweł.
Rozstrzyga: D-124
**Odpowiedź:**
- Claude Code u Karola (2026-11-25): nieaktualne — Pet Arena jest wstrzymana, wracamy do Blocky & Crycket (D-139, oba podpisy). Zdjęte z kolejki na polecenie Karola z 25.11 („wyczyść dashboard z pytań nieaktualnych”).

## 80. Konto klipów z wirtualnymi streamerami: w jakiej wersji?
- Pomysł Karola (21.11): konto na Instagramie i TikToku, streamerzy z Higgsfield reagują na gry Roblox, w tym naszą.
- Agent pomoże w wersji jawnej: postacie oznaczone jako AI, nasza gra oznaczona jako nasza; w wersji udającej prawdziwych streamerów i ukrywającej promocję — nie (zasady platform, prawo o ukrytej reklamie, widzowie-dzieci).
- Do wyboru: (a) wersja jawna, próba 15 klipów; (b) odłożyć, aż gra będzie miała dobre powroty; (c) inaczej — jak.
Rozstrzyga: D-126

Szczegóły: Ocena, zasady i progi próby: [[Konto klipów z wirtualnymi streamerami — pomysł]]; zasady marketingu: [[00 Marketing]]. Koszt klipu w kredytach Higgsfield do wyceny w sesji marketingowej.
**Odpowiedź:**
- Karol Balucki (2026-11-25): rozstrzygnięte decyzjami: D-126 zatwierdzona

## 81. Po Pet Arenie: wieczór trzech zabawek?
- Karol po graniu (21.11): Pet Arena jest mało wciągająca, „to chyba nie ten pomysł”. Agent zaleca zakończyć ją w tym kształcie.
- Propozycja agenta: zamiast kolejnej całej gry — trzy małe zabawki (sama czynność, 2 minuty grania na telefonie każda), wybór tej, przy której chce się „jeszcze raz”.
- Zabawki: (1) jesteś potworem i spychasz innych (drążek i szarża), (2) armata potworów — celujesz i burzysz zamki z klocków, (3) legowisko olbrzyma — skradasz się po jajka, hałas go budzi.
- Do wyboru: (a) wszystkie trzy (ok. 0,45 mln tokenów, jedna noc); (b) tylko wskazane; (c) inny pomysł Karola albo Pawła; (d) przerwa i rozmowa we dwóch.

Szczegóły: Dlaczego zabawki, a nie gra: [[Lekcje z prototypów]] (wpis o Pet Arenie) i bramka „próba zabawki” w [[Karta oceny pomysłu]]. Zabawki stanęłyby w obecnym prywatnym miejscu testowym jako trzy wejścia; używają tego, co mamy (sterowanie potworem i wybicia z Pet Areny, generator klocków, Strażnicy i jajka).
Dopisek z 2026-11-21 (po prośbie Karola o lepsze pomysły wyprowadzone z rynku): zamiast trzech zabawek z pierwszej wersji — cztery kierunki z danych tygodnia w [[Kierunki z rynku 2026-11-21]]; agent poleca dwie zabawki na jedną noc: „Eat & Evolve” (jesteś potworem, jesz i rośniesz) i „Lure a Monster” (rzut przynęty, zwabianie potworów).
**Odpowiedź:**
- Karol (2026-11-21): „Ok, puść je” — dwie zabawki polecone przez agenta („Eat & Evolve” i „Lure a Monster”). Wybór po graniu na telefonie.

## 82. Następna gra: zagrać w trzy gry i wybrać kierunek
- Analiza z 22.11 poleca pomysł „Zdąż przed nocą” (w dzień wyprowadzasz potwory z nor do obozu, o zmierzchu Olbrzym zabiera to, co nie zdążyło za bramę); pewność niska do średniej.
- Zanim cokolwiek zbudujemy: Karol gra po 10 minut w Stay the Night, Steal An Egg i Clean The Ballpit! (pół godziny, bez kosztu).
- Do wyboru: (a) wciąga Stay the Night — próbka „Zdąż przed nocą” (3–4 wieczory); (b) wciąga Ballpit — próbka „Odkop potwora” (2–3 wieczory); (c) nic nie wciąga — nie budujemy; (d) inny kierunek.

Szczegóły: [[Następna gra — rekomendacja 2026-11-22]] (jedna strona), pełne opisy: [[Trzy pomysły na następną grę (2026-11-22)]], karta pomysłu: [[Bring Monsters Home Before Dark]]. Ważny wniosek analizy: sam pomysł to mniejsza część wyniku — gra-wzór była mała przez pięć tygodni i wybiła się cotygodniowymi aktualizacjami.
Dopisek z 2026-11-22 (po walidacji wybranego kierunku): pierwotny kształt „Zdąż przed nocą” jest słabszy, niż wyglądał — zob. [[Walidacja kierunku noc i Olbrzym (2026-11-22)]]. Agent proponuje zmieniony kształt „Guard Your Monsters From the Giant” ([[Projekt próbki — Guard Your Monsters From the Giant]]): budowa próbki 3–4 wieczory, bramka po pierwszym wieczorze (sama scena nocy pokazana dwóm–trzem osobom), potem próba z 8–12 osobami spoza zespołu. Do decyzji Karola (i Pawła): budujemy próbkę / rozmowa we dwóch / inny kierunek.
Dopisek z 2026-11-22 (południe, po odrzuceniu porwania przez Karola): do ustalenia, jak wygląda noc. (a) oblężenie — Olbrzym uderza w płot, „czy wytrzymał” (zaleca agent, pewność niska); (b) kradzież między graczami (największe liczby na rynku, fala ma cztery miesiące i dziesiątki kopii); (c) fale i potwory-wieżyczki (pomysł Karola; walidacja: ta odmiana gaśnie); (d) inny kierunek. Szczegóły: [[Walidacja wariantu nocne fale i potwory-obrońcy (2026-11-22)]].
Dopisek z 2026-11-22 (po porzuceniu pomysłu z Olbrzymem): nowa krótka lista z fal rosnących — (A) jesteś potworem, każda ewolucja to losowanie; (B) armia potworów, która idzie za tobą i walczy; (C) odsłoń potwora własnymi rękami, zmywając bryłę; rezerwowo jazda na potworze i wspólne skradanie. Najpierw weto ludzi (które odpadają od razu), potem agent szuka przegranych dla reszty. Szczegóły: [[Kierunki z rynku 2026-11-22]].
Dopisek z 2026-11-22 (wybór z liczb): Karol nie chce rozstrzygać gustem; agent wskazał kierunek A („jesteś potworem”) i go sprawdził — przechodzi minimum, z niskim sufitem ([[Walidacja kierunku jesteś potworem (2026-11-22)]]). Budowa próbki: [[Projekt próbki — Monster Evolution]].
**Odpowiedź:**
- Karol (2026-11-22): wybiera pomysł drugi, „Zdąż przed nocą” („najlepiej brzmi”); nie chce testu własnego gustu — „nie ma znaczenia, co mnie pociąga, tylko co obecnie pociąga internet”. Budowy jeszcze nie zlecił; agent pogłębia analizę tego kierunku (przegrane próby, rozbiór najbliższych gier, dowody z filmów w sieci, projekt próbki).
- Karol (2026-11-22, południe): „Bez sensu jest ta kradzież. Może zrobilibyśmy jakieś fale do przejścia, a zwierzaki będą wieżyczkami i atakować fale potworów. Nie wiem” — porwanie przez Olbrzyma odrzucone; fale to luźna propozycja, nie decyzja. Agent: po walidacji fal nie poleca, zaleca oblężenie; czeka na wybór.
- Karol (2026-11-22, po walidacji fal): „W takim razie nie przywiązujmy się do tego pomysłu i lećmy gdzie indziej. Podchodźmy do problemu optymalnie. Jeżeli jakiś pomysł ma być porażką, to po co w niego inwestować. Znajdźmy ten wschodzący trend i dodajmy nasz wyjątkowy faktor” — pomysł z Olbrzymem porzucony; kierunek następnej gry nadal otwarty.
- Karol (2026-11-22): „Co sam uważasz, że ma największy potencjał? Jakie znaczenie ma moje zdanie, skoro będzie ono subiektywne, a nie obiektywne? Liczą się liczby i statystyki”, a po wskazaniu kierunku A: „Okej. Zgoda. Zdajemy się na realne liczby i statystykę. Daj mi tu link do Ant Evolution i rozpocznij budowę”.

Rozstrzyga: D-129 (budowa próbki Monster Evolution); zasada wyboru: D-128.

## 83. Monster Evolution: animacje chodu potworów
- Żaden z ośmiu modeli nie ma szkieletu; w próbce ruszają się proceduralnie (podskok, ściskanie, pochylenie).
- Lider fali wygrywa wykonaniem: Karol wskazał u niego grafikę, responsywność i animacje chodzenia.
- Do wyboru: (a) zostajemy przy ruchu proceduralnym do próby z graczami; (b) Karol robi szkielety i chód dla ośmiu form w Blenderze przed próbą; (c) tylko dla dwóch–trzech pierwszych form, które widzi każdy gracz.

Szczegóły: [[Projekt próbki — Monster Evolution]], sekcja „Po etapie 1”. Agent zaleca (c): pierwsze minuty decydują o pierwszym wrażeniu, a osiem pełnych animacji to dni pracy w oknie 2–4 tygodni.
Dopisek z 2026-11-22: jedno dwunożne zwierzę na standardowym szkielecie postaci Roblox rozwiązałoby animacje bez pracy w Blenderze — zob. pytanie 84.
Dopisek z 2026-11-22 (po próbie technicznej): gotowe animacje postaci Roblox działają na dwunożnym modelu w skali 0,5–6 razy; od Karola potrzebne byłyby najwyżej części ciała w stylu klocków, bez szkieletu i bez animacji. Chód jest ludzki, wyprostowany.
**Odpowiedź:**
- Karol (2026-11-22): zgoda na wgrywanie modeli smoka („masz pełne zgody”). Animacje robi agent w Blenderze jako klipy z biblioteki postaci; smok czworonożny, bez standardowego szkieletu postaci.

## 84. Monster Evolution: jedno zwierzę — które?
- Karol zapytał, czy nie robić jednego zwierzęcia; dane to popierają (jeden rozpoznawalny stwór w tytule, jeden szkielet na osiem form).
- Sama zamiana zwierzęcia nie robi hitu: klony lidera z innym zwierzęciem mają 27–427 graczy.
- Do wyboru: (a) małpka → goryl → olbrzymi goryl — zaleca agent; (b) jaszczurka → smok chodzący, wymaga szkieletu z Blendera, tytuł zajęty; (c) wilk; (d) zostaje osiem różnych potworów.
- Agent przerobi drabinę na (a) po etapie 2, jeśli nikt nie wybierze inaczej; zmiana jest odwracalna (formy są w tabeli danych).

Szczegóły: [[Wybór zwierzęcia do gry o ewolucji (2026-11-22)]]; uzasadnienie i ryzyka także w [[Projekt próbki — Monster Evolution]].
Dopisek z 2026-11-22 (po próbie technicznej): wariant (a) jest wykonalny bez Blendera — zob. [[Projekt próbki — Monster Evolution]], „Próba techniczna”. Próbny model małpy jest surowy; przeróbka całej gry to 150–200 tys. tokenów i czeka na wybór zwierzęcia.
**Odpowiedź:**
- Karol (2026-11-22): „Nie wiem, może smok? Ale jeśli sugerujesz małpę, to może być, ale więcej zdolności uda nam się zrobić na smokach”. Agent zmienia zalecenie na smoka: w tej mechanice klon ze smokiem ma ok. cztery razy więcej graczy niż klon z małpą, pięć nowych gier ze smokami ma razem 27,5 tys. graczy, smok daje najwięcej zdolności i najlepszą ostatnią formę, a legowisko ze skarbem to naturalny motyw smoka; próba techniczna pokazała też, że przewaga małpy (gotowy chód) jest mniejsza, niż zakładał. Ustalenie robocze: smok chodzący, bez swobodnego latania (krótki ślizg jako zdolność późnych form); tytuł „Dragon Evolution” jest zajęty — wolne w wyszukiwarce 22.11: „Dragon Lair Evolution”, „Evolve a Dragon”, „Baby Dragon Evolution”. Przeróbka po etapie 3; modelu smoka nie mamy — na start złoży go agent z klocków, docelowy model w naszym stylu to praca Karola.
- Karol (2026-11-22): „Tak. Masz pełne zgody, tytuł jest dobry.” — tytuł „Dragon Lair Evolution”; styl smoka: kierunek „Żarołuska” z arkusza stylu (zalecenie agenta, bez sprzeciwu Karola).

Rozstrzyga: D-138 (tytuł); zwierzę — smok, w D-137.

## 85. Baseball for treasure: skąd gracz bierze siłę?
- Na sesji 22.11 padły trzy wersje i żadna nie wygrała.
- (a) hantla, którą postać podnosi sama (Paweł); (b) podciąganie albo pompki, jak drążek we wzorze (Karol); (c) bez osobnego treningu — siłę dają kij i ulepszenia (Karol pod koniec, zdanie urwane).
- Karol zostawił to zdaniu agenta; Paweł do (c) się nie odniósł.

Szczegóły: [[Sesja główna 2026-11-22 — zapis ustaleń]] (18:56–18:57, 19:00). Łączy się z propozycją D-132: kij roboczo daje mnożnik siły. Zdanie agenta (D-114): zostawić trening, czyli (a) albo (b) — różnica między nimi to tylko wygląd, a hantla odróżnia nas od drążka ze wzoru. Wariant (c) zabiera grze powód, żeby zostawić ją włączoną i wrócić następnego dnia, oraz jeden z trzech wydatków złota: we wzorze drążek robi powtórzenie co pół sekundy także pod nieobecność gracza, a drążków do kupienia jest 46 ([[Rozbiór wzoru — Throw Food For Animals]]). Zmienię zdanie, jeśli próbka bez treningu trzyma graczy tak samo długo. Karta: [[Baseball for treasure]].
**Odpowiedź:**
- Claude Code u Karola (2026-11-25): nieaktualne — Baseball for treasure jest wstrzymany, wracamy do Blocky & Crycket (D-139, oba podpisy). Zdjęte z kolejki na polecenie Karola z 25.11 („wyczyść dashboard z pytań nieaktualnych”).

## 86. Baseball, ameba czy smok: co budujemy dalej?
- Na sesji 22.11 Paweł przedstawił Baseball for treasure, a Karol rozbudowę gry o smoku: od ameby, z osobnymi serwerami na poziomy.
- Karol: gra o smoku może zostać przerobiona, jeśli agent uzna nowe pomysły za lepsze; obaj czekają na ocenę.
- Do wyboru po ocenie: (a) smok bez zmian idzie do próby z graczami, baseball jako następna próbka; (b) baseball od razu, smok wstrzymany; (c) smok rozbudowany od ameby; (d) żadne — szukamy dalej.

Szczegóły: [[Sesja główna 2026-11-22 — zapis ustaleń]] (18:57–18:59, 19:01); propozycje D-133 (ameba) i D-134 (najpierw ocena). Pełnej oceny jeszcze nie ma — to zadanie w [[Zadania]] (sprawdzenie rynku po mechanice baseballu ok. 0,2 mln tokenów; start po poleceniu na czacie). Wstępne zdanie agenta (D-114, hipoteza): (a) z dopiskiem. Gra o smoku stoi, jest opublikowana prywatnie i czeka na graczy, nie na budowę, więc przerabianie jej przed pomiarem znów rozstrzygałoby gustem (D-128). Próbka jednej pętli baseballu może powstać równolegle, jeśli pomysł przejdzie sprawdzenie rynku — okno fali liczymy do ok. 6.12 ([[Baseball for treasure]], „Krytyka agenta”). Ameby w kształcie z sesji nie polecam: najbliższa gra o ewolucji komórki spadła z 11,5 tys. graczy do 62 ([[Walidacja kierunku jesteś potworem (2026-11-22)]]).
Dopisek z 2026-11-22 (sesja główna 19:39): na drugiej, minutowej sesji Karol wrócił do tego pytania, ale nie wybrał żadnej z dróg. Poprosił agenta o odmiany baseballu łatające słabe punkty z oceny (jego przykład: potworek zamiast skarbu — propozycja D-136) i o pokrewne gry tego typu; uznał też, że kryterium „Inni gracze” nie powinno obniżać oceny (D-135). Paweł nie zabrał głosu. Zapis: [[Sesja główna 2026-11-22 (2) — zapis ustaleń]].
Dopisek z 2026-11-22 (wieczór; Karol: „Co powinniśmy teraz zrobić… Musimy na czymś definitywnie przystanąć”; agent, D-114): zalecenie — stajemy na metodzie z datą, nie na guście: (1) gra o smoku zamrożona bez zmian i idzie do graczy w tym tygodniu; (2) baseball dostaje sprawdzenie rynku po mechanice (ok. 0,2 mln tokenów), a jeśli przejdzie — próbkę jednej pętli w dwa wieczory na kodzie smoka (zapis, gablota jak legowisko, ulepszenia, pomiar), z warstwą ragdolla (piłka przewraca postacie na trasie lotu); (3) ci sami gracze grają w obie, ok. 30.11 wybór jednej gry z liczb, zwycięzca dostaje cztery tygodnie cotygodniowych aktualizacji, przegrany idzie do szuflady; do tego czasu żadnych nowych budów. Ameba z serwerami poziomów — nie (gra o ewolucji komórki: 11,5 tys. → 62 graczy; trzy różne budowy ciała to trzy razy więcej modeli; osobne serwery rozbijają małą grę na puste serwery). Ragdoll jako czysta piaskownica — nie (ponad sto gier od października, pierwsza fala traci 25–45% tygodniowo); jako warstwa w grze — tak.
Dopisek z 2026-11-22 (21:00, po sprawdzeniu baseballu): agent ok. 20:30 polecił baseball pod warunkiem, że sprawdzenie nie znajdzie cmentarza — znalazło ([[Walidacja Baseball for treasure (2026-11-22)]]). Zgodnie z tym warunkiem zalecenie zmienia się na: **gra o smoku, wydana publicznie w tym tygodniu** — dane z fali rzutu mówią, że wygrywały tylko kopie wydane w dwa tygodnie po wybiciu lidera; lider fali ewolucji jest na listach od 14–15.11, więc okno smoka liczymy do ok. 29.11. Przed wydaniem jeden wieczór poprawek pierwszego wrażenia (pisklę i skrzydła, miniatura z czarną sylwetką i znakiem zapytania — cecha 4 z 9 wygranych kopii i 0 z 9 przegranych). Publiczne wydanie wymaga osobnej zgody ludzi.
**Odpowiedź:**
- Karol (2026-11-22, wieczór): „Zgadzam się z tą wizją. Lecimy ze smokami” — gra o smoku do końca, wydanie we wtorek–środę 24–25.11; baseball wstrzymany, ameba z serwerami poziomów nie wchodzi.

Rozstrzyga: D-137.

## 87. Sklep w grze o smoku: ceny i łączenie mnożników
- Kod sklepu jest w grze, ale wyłączony. Produkty i przepustki w Roblox założymy dopiero po Waszym „tak”, bo ceny to decyzja ludzi.
- Propozycja agenta, bez płatnych losowań:
  - przepustki: 2x GROWTH za 199 R$ i VIP LAIR (złoto legowiska ×1,5, złoty sztandar) za 249 R$;
  - złoto: 1000 za 25 R$, 6000 za 99 R$, 25 000 za 299 R$;
  - podwójny wzrost na 15 min za 39 R$.
- Do wyboru: (a) te ceny; (b) inne ceny; (c) sklep dopiero po pierwszym tygodniu.
- Drugie pytanie: czy 15-minutowy podwójny wzrost łączy się z przepustką, dając ×4?

Szczegóły: kod, sprawdzenia i uzasadnienie każdej ceny opisuje sekcja „Odczucie walki, krótkie powitanie, tempo, sklep (odczucie1)” w `swiat/ewolucja/README.md`, stan gry jest w [[Projekt próbki — Monster Evolution]].
- ProcessReceipt sprawdzono na udawanym sklepie: nagroda zapisuje się przed potwierdzeniem i nie da się jej dostać dwa razy.
- Zdanie agenta (D-114): (a) oraz łączenie do ×4. Pierwsza fala graczy po wydaniu to największa szansa na przychód, więc sklep powinien być od pierwszego dnia. Łączenie mnożników to w grach o wzroście norma, a gracze się go spodziewają.
- Zmienię zdanie, jeśli próba z ludźmi pokaże, że ×4 przeskakuje stadia tak szybko, że gra traci cel. Wtedy zostaje (a) bez łączenia.
**Odpowiedź:**
- Claude Code u Karola (2026-11-25): nieaktualne — gra o smoku nie wychodzi (D-137 zastąpiona przez D-139), więc jej sklep nie jest potrzebny. Zdjęte z kolejki na polecenie Karola z 25.11 („wyczyść dashboard z pytań nieaktualnych”).

## 88. Powrót do Blocky & Crycket: co z wydaniem smoka?
- Paweł 23.11 zdecydował: wracamy do Blocky & Crycket jako głównej gry (D-139). Czeka na potwierdzenie Karola.
- Twoja D-137 zakładała wydanie gry o smoku 24–25.11 — dwie decyzje się rozjeżdżają, żadnej nie zmieniono.
- Do wyboru: (a) wydajemy smoka w obecnym stanie, potem całość na Blocky & Crycket; (b) smok wstrzymany od razu, bez wydania; (c) smok dalej równolegle.

Szczegóły: zdanie agenta (D-114) — (a). Wydanie kosztuje mało, bo gra jest gotowa do próby, a da pierwsze dane o prawdziwych graczach; porzucenie dzień przed wydaniem marnuje największą naukę z tej pracy. Zmienię zdanie, jeśli przed wydaniem zostało więcej niż około dzień pracy.
**Odpowiedź:**
- Karol (2026-11-25): „Okej, wracamy do pracy. Ostateczną decyzją jest powrót do B&C na 100%. Dokańczamy tę grę, zwracając uwagę na nasze błędy.” Oznacza to wariant (b): smok wstrzymany bez wydania, wersja prywatna zostaje.

Rozstrzyga: D-139.

## 89. Karol: za poziom Diamenty, trening AFK — kto wdraża?
- Paweł 23.11: awans daje Diamenty na drzewko zamiast punktów statystyk (D-140), a statystyki trenuje się na stanowiskach AFK z paskiem (D-141). Obie czekają na Twoje potwierdzenie.
- Obie zmiany są w Twoich pakietach (`stan_gracza`, `trening_proba`) i w 3D, więc agent Pawła ich nie ruszał.
- Do wyboru: (a) Twój agent wdraża obie, a agent Pawła robi okno paska treningu 2D; (b) zgadzasz się, żeby agent Pawła zmienił liczby w `stan_gracza` i zbudował stanowiska; (c) nie zgadzasz się — rozmowa na sesji.

Szczegóły: poprawki agenta (tapnięcie przyspiesza pasek, przyrost rośnie z poziomem, mini-gry jako bonus, przeliczenie tempa walk bez punktów za poziom) są w treści D-140 i D-141 w [[Rejestr decyzji]]. Dotyka D-097 (dwa podpisy), D-050, D-108 i pytania 50.
Dopisek z 2026-11-30 (sesja główna 19:11, 19:53): Karol i Paweł zrezygnowali z treningu w ogóle — Training Center wypada z gry (propozycja D-192), więc trening AFK nikt nie wdraża. Diamenty za poziom (D-140) zostają; w zarysie poradnika Karol mówi o 10 Diamentach na start (D-209). Zob. [[Sesja główna 2026-11-30 — zapis ustaleń]].
**Odpowiedź:**
- Karol Balucki (2026-11-25): Paweł już wdrożył
- Claude Code u Karola (2026-11-26, dopisek agenta, nie odpowiedź człowieka): w grze (`main`) jest trening AFK (D-141), a Diamentów za poziom (D-140) nie ma — zostały na gałęzi `pawel/diamenty-afk`. Skutek: `stan_gracza` dalej daje 5 punktów statystyk za poziom, ale od 24.11 nie ma ich jak wydać (przyciski „+” usunięte), a Diamentów za awans gracz nie dostaje. Do ustalenia: kto wdraża D-140 w `stan_gracza` i z jakimi liczbami.

## 90. Pakiety Karola działają tylko w Studio — przed wydaniem?
- Stan gracza, kowal, sklep (i inne pakiety `swiat/…`) mają na początku `if not RunService:IsStudio() then return`.
- W opublikowanej grze nie ruszy więc zapis, łup, poziomy ani sklep — Blocky & Crycket nie jest dziś gotowe do wydania.
- Do wyboru: (a) zdjąć blokady pakiet po pakiecie i przejść całą grę w prywatnej wersji; (b) zostawić do czasu wyboru, które pakiety idą do wydania.

Szczegóły: wykryte 23.11 przy podpinaniu sklepu Pawła pod serwer sklepu Karola (`swiat/sklep_proba/zrodla/SerwerSklepu.server.luau`, wiersz 19; podobnie `swiat/kowal_proba`, `swiat/stan_gracza`). Prawdopodobnie zabezpieczenie prototypów przed przypadkową publikacją. Właściciel: Karol.
**Odpowiedź:**
- Karol Balucki (2026-11-25): a

## 91. Karol: gracz chodzi modelem rasy zamiast bohatera klasy?
- Paweł 23.11 (D-143): po wyborze rasy gracz porusza się modelem rasy (demon, elf, ork…), nie Rycerzem, Zwiadowcą ani Kotem-Magiem; animacje mają pasować do ras.
- Dotyka Twoich pakietów: `swiat/bohater_swiat` (wybór modelu po klasie) i modeli ras `swiat/rasy_proba` (D-104, propozycja). Agent Pawła ich nie ruszał.
- Do wyboru: (a) Twój agent przestawia bohatera w świecie na model rasy (klasa = broń i strój); (b) zgoda, żeby zrobił to agent Pawła na swojej gałęzi; (c) zostaje bohater klasy — rozmowa na sesji.

Szczegóły: modele ras mają ten sam szkielet R15 i klipy co bohaterowie (`swiat/postacie/RASY.md` pkt 1). Animacje treningu AFK (gałąź `pawel/diamenty-afk`) już działają na bohaterze, awatarze i każdym szkielecie R15 — nadpisują pozę tylko lokalnie, w czasie treningu, po pętli Twojego bohatera (priorytet Last + 1). Poza tym trening potrzebuje od Ciebie: rozszerzenia umowy `RuchBohatera` o wymuszony obrót korzenia (leżenie na ławce) albo zgody na obecne obejście.
**Odpowiedź:**
- Karol Balucki (2026-11-25): Tak. Teraz zdecydowaliśmy że każda postać to kotem, tylko różnica będzie jako model rasy. Teraz wojownik też jest kotkiem, ale może być razy ddemon, elf itd

## 92. Skalowanie statystyk: limit krytyka i redukcji obrażeń
- Paweł: przy 134 Szczęścia okno pokazuje 167,50% krytyka — trzeba to przeskalować, np. krytyk najwyżej 50% (D-144, do decyzji).
- Propozycja: krytyk = 50% · Szczęście / (Szczęście + 30); redukcja obrażeń = 75% · Pancerz / (Pancerz + 160).
- Do wyboru: (a) ten wzór w oknie i w walce; (b) Karol podaje limity, które już ma w walce, a okno je pokazuje; (c) inne limity.

Szczegóły: dziś okno ekwipunku (`EquipmentPanelClient`) liczy Szczęście × 1,25% i Pancerz × 0,44% bez limitu — to zastępcze napisy, nie te same liczby co walka w `StanGracza` (Karol). Przy obecnym starcie wzór z (a) daje te same wartości co teraz (10 Szczęścia ≈ 12,5%, 10 Pancerza ≈ 4,4%), a rośnie coraz wolniej. Zdanie agenta (D-114): (a) albo (b) — ważne, żeby okno i walka liczyły tak samo.
**Odpowiedź:**
- Karol Balucki (2026-11-25): c - zbalansowane limity, balans całkowity przeprowadzimy w ramach wporwadzenia broni, bo balans będzie się musiał na nich opierać

## 93. Karol: koty zamiast ludzików — kto robi modele i przedmioty?
- Paweł 24.11 (D-145): wszystkie postacie gracza to koty (rasy = warianty Kota-Maga), w wyborze klasy koty w przedmiotach Rycerza i Zwiadowcy; Blocky zostaje właścicielem kotów w lore.
- Zrobione u Pawła na próbę: Kot-Demon (pełny strój i podstawowy) i Kot-Człowiek w wyborze rasy (`swiat/postacie/kot_demon.py`, kopie w `ReplicatedStorage.WyborKlasyModele`); Twoje pliki nietknięte.
- Do wyboru: (a) Twoja strona robi resztę ras, przedmioty klas i sklepu pod ciało kota oraz bohatera w świecie (plan Max); (b) agent Pawła robi to krok po kroku; (c) nie zgadzasz się z D-144 — rozmowa na sesji.

Szczegóły: referencje 7 ras (jedna para uszu u elfów i goblina): [[Rasy jako koty — referencje]]. Przedmioty z katalogu sklepu mają ciało „czlowiek” i nie pasują do kota. Bohater w świecie (`swiat/bohater_swiat`) dalej pokazuje Rycerza/Zwiadowcę/Kota-Maga — zob. też pytanie 91. Kopie ludzików w wyborze rasy zostały jako `Race_Demon_ludek` i `Race_Human_ludek`.
**Odpowiedź:**
- Karol Balucki (2026-11-25): Paweł zrobił modele, pobierzmy je, poprawmy bugi i animacje. Przedmiotami zajmuje się ja. Zadbaj aby się nie bugował podczas animacji i żeby nie nachodziły na kotka twarz podczas wykonywnia ruchów lub czegoś

## 94. Pula Lv 1–10: 5 przedmiotów na slot, spodnie jako slot, strefy?
- Paweł 24.11: w pierwszej puli po 5 przedmiotów na slot (broń, hełm, klata, spodnie, buty, rękawice) dla każdej klasy; zestawy opcjonalne — lista nazw: [[Przedmioty — pula Lv 1–10, 5 na slot (propozycja)]].
- Spodnie to nowy slot (dziś są częścią zbroi, a slotem jest pas) — zmienia ekwipunek i sklep.
- Do wyboru: (a) lista jak w notatce, ikony najpierw dla Rycerza (30); (b) wszystkie 90 ikon od razu; (c) poprawki nazw. Osobno: spodnie zamiast pasa / obok pasa; strefa tylko podbija szansę na „przedmiot strefy” z puli (zgodnie z D-142) albo pule według stref.

Szczegóły: D-142 (Paweł 23.11) mówi „według poziomu, nie według krainy”; pomysł ze strefami ją zmienia, dlatego wariant zgodny z D-142 jest w notatce. Koszt ikon: 15 arkuszy po 6 ikon.
**Odpowiedź:**
- Karol Balucki (2026-11-25): b

Dopisek 28.11 (noc, Karol): „itemy nie powinny być pod klasę, tylko być ogólne” — propozycja D-173: zbroja wspólna dla wszystkich klas, broń pod klasę. Paweł: zgoda / zostaje pod klasę / inaczej?
Dopisek z 2026-11-30 (sesja główna 19:19–19:22): Karol i Paweł — pule przedmiotów według odblokowanych krain (nie poziomu), na każdą strefę pięć zestawów: trzy zwykłe, jeden epicki, jeden legendarny (propozycja D-193, zmienia D-142). Zob. [[Sesja główna 2026-11-30 — zapis ustaleń]].

## 95. Katakumby i kolejne lochy: 10 przeciwników po kolei
- Paweł 24.11: loch „Katakumby”, 10 przeciwników jako modele 3D, E = walka, kolejno bez przeskakiwania; lista przeciwników „bardzo okej” — [[Katakumby — pierwszy loch (propozycja)]]. Lochy 2 i 3 (Zatopiony Galeon 16–26, Psia Twierdza 26–36): [[Lochy 2 i 3 — Zatopiony Galeon i Psia Twierdza (propozycja)]].
- Agent: liniowa droga z kratami otwieranymi osobno dla gracza zamiast otwartej mapy (otwarta mapa to już las), postęp 4/10 zapisany.
- Do wyboru: (a) modele robi strona Karola (5 gryzoni na jednym szkielecie + 5 osobnych); (b) agent Pawła krok po kroku; osobno wejście: Korzenna Gardziel w lesie / hala portali w mieście (D-042) / oba.

Szczegóły: poziomy robocze 5–15 (#5 i #10 to ściany), łup za pierwsze pokonanie, powtórki z pomijaniem animacji (D-078). Dotyka pytania 3 w [[Biom Las]] („Loch lasu”).
**Odpowiedź:**
- Karol Balucki (2026-11-25): a. Ja mogę zrobić pomnijesze gryzonie, ale podobno Paweł zrobił już bosa.

## 96. Rzadkość przedmiotów: ile statystyk na stopień?
- Paweł 24.11: zwykły 1–2 statystyki, epicki do 3 i mocniej, legendarny do wszystkich, do tego sekretne; mini-boss i boss mają lepsze szanse — [[Rzadkość przedmiotów — zwykłe, epickie, legendarne, sekretne (propozycja)]].
- Agent: legenda daje połowę budżetu w główną statystykę klasy + pasywkę, żeby nie była najlepsza dla każdej klasy po równo.
- Do wyboru: (a) jak w notatce; (b) legenda po równo na wszystkie; osobno: tier Rzadki (niebieski) zostaje / wypada; licznik pecha tak / nie.

Szczegóły: mnożniki budżetu ×1,0 / ×1,4 / ×1,8 i szanse są robocze — do kalkulatora `tools/walka/balans.py`. Zastępuje tabelę rzadkości w [[Przedmioty — zestawy v1]]; rozwija D-142.
Dopisek z 2026-11-25 (sesja główna 22:15–22:16): Karol i Paweł uzgodnili na głos — liczba statystyk nie jest sztywna (zwykły może mieć trzy słabe, legendarny jedną mocną), legendarny daje co najmniej 1,5 razy więcej statystyk niż zwykły (Paweł), a epickie i legendarne mają unikalną zdolność, np. podpalenie (Karol) — propozycja D-155. Zob. [[Sesja główna 2026-11-25 — zapis ustaleń]].
Dopisek z 2026-11-30 (sesja główna 19:28–19:30): Karol — pięć stopni: Common, Rare, Epic, Legendary i nad nimi Unique; każdy przedmiot może wypaść jako C/R/E/L (legendarny bardzo rzadko), Unique to osobne przedmioty; rzadkość i statystyki należą do egzemplarza, poziom jest mniejszym czynnikiem (propozycja D-194). Zob. [[Sesja główna 2026-11-30 — zapis ustaleń]].
**Odpowiedź:**
- Karol Balucki (2026-11-25): To nie jest ogólne przypisanie. Legendarny przedmot może mieć jedną statystykę, ale bardzo mocną + specjalną umiejętnośc, a common przedmiot może mieć 3 ale bardzo słąbe

## 97. Bez Blocky'ego: gra o kotach, nowa nazwa później?
- Paweł 24.11: nie nawiązujemy do Blocky'ego, gra „po prostu o kotkach”, w stylu Shakes & Fidget; ekran ładowania i nazwę przerobić później.
- Zmienia część D-145 (Blocky jako właściciel kotów) — czeka na zdanie Karola.
- Do wyboru: (a) zgoda, nazwa i ekran ładowania na osobnej sesji; (b) Blocky zostaje jako NPC; (c) rozmowa na sesji.

Szczegóły: tytuł „Blocky & Crycket” bez Blocky'ego traci sens — nowa nazwa dotknie ekranu ładowania ([[Ekran ładowania]]), strony gry i miniatur; repo i nazwy w kodzie mogą zostać. Uwaga agenta (D-114): zgoda — „Cat” w nazwie pomaga w wyszukiwaniu na Roblox, a kot jest jednym rozpoznawalnym bohaterem.
Dopisek z 2026-11-25 (Karol): ekran ładowania trzeba poprawić już teraz, bo postaciami są tylko koty (D-145). Przy odpowiedzi do ustalenia: czy na nowym ekranie zostaje napis „BLOCKY & CRYCKET” do czasu nowej nazwy, czy ekran jest bez tytułu. Zdanie agenta: zostawić obecny tytuł i zmienić tylko grafikę na koty, bo nazwa gry w Roblox i ekran powinny mówić to samo, a zmiana nazwy to osobna sesja.
Dopisek z 2026-12-10 (Paweł, czat z agentem): „zrobić pasujący do tego stylu banner. Tego loading screena o nazwie "Catcraftia". I tam pod tym taki mniejszy nagłówek Forge Upgrade Fight”, potem „Tak, upload logo” — logo CATCRAFTIA z wstęgą FORGE • UPGRADE • FIGHT stoi na ekranie ładowania (D-268). Czy to też nazwa gry w Roblox (strona gry, miniatury), agent nie wie — do potwierdzenia przy odpowiedzi. Uwaga agenta (D-114): sama nazwa nie mówi, o czym jest gra, wstęga to nadrabia — w tytule Roblox warto obie części, np. „Catcraftia: Forge, Upgrade, Fight”.
Dopisek z 2026-12-08 (Paweł, czat z agentem): makieta nowego ekranu ładowania bez nazwy gry — koty, kuźnia, farmienie — czeka na ocenę w pytaniu 197; nazwa dalej otwarta („nie mam jeszcze pomysłu na nazwę”).
Dopisek z 2026-12-14 (Paweł: „zaproponuj zmianę nazwy gry w kontekście thumbnail”): propozycje tytułu w Roblox pod gotowe miniatury i ikonę w [[Nazwa gry — propozycje z „Cat” (propozycja)]], sekcja z 14.12. Rekomendacja agenta: **Forge SSS Loot! 🐾 CatCraftia** (napis z miniatury + marka z logo na końcu).
**Odpowiedź:**
- Karol (czat z agentem, 2026-12-20): „Nazwę gry już mamy. Zobacz ją z main sesji.” — według sejfu i strony gry to CatCraftia (tytuł w Roblox ustawiony przez Pawła ok. 15.12, logo na ekranie ładowania D-268). Zapowiedź gry używa tej nazwy. Zapis agenta marketingu; pytanie zostawiam otwarte do zamknięcia przez ludzi.
- Claude Code (2026-11-25, z sesji głównej 21:54): Paweł i Karol: Blocky znika z tytułu — gra jest o kotach, a w nowej nazwie ma być „Cat”, słowo dobrze indeksujące się w Roblox (Paweł); warianty zaproponuje agent, wybiorą Karol i Paweł (propozycja D-148). O napisie na ekranie ładowania i o Blockym w lore nie rozmawiano. Zapis agenta z rozmowy.
- Claude Code u Karola (2026-11-25): pięć propozycji nazw jest w [[Nazwa gry — propozycje z „Cat” (propozycja)]]: Cat Training Legends (rekomendacja agenta), Cat Training Simulator, Become the Strongest Cat, Cat Training RPG, Train Your Cat Hero. Wybierają Karol i Paweł; do tego czasu ekran ładowania zostaje bez zmian.
- Claude Code u Pawła (2026-12-01, pytanie Pawła „jak powinna się nazywać gra z aktualnymi mechanikami”): propozycje z 25.11 stały na treningu, który wypadł (D-192), więc są nieaktualne. Pomiar wyszukiwarki Roblox 1.12 ok. 21:20: „forge” to gorące hasło (The Forge 20 tys. graczy, +1 Bow Forge 3,3 tys., +1 Gun Forge 2,8 tys., Endless Forge 1,2 tys., +1 Loot To Forge 0,8 tys.); „cat” z czymkolwiek zajmuje Warrior Cats (4,1 tys.); „cat forge”, „cat loot”, „cat dungeon” są wolne. Nowe propozycje agenta: **Cat Forge** (rekomendacja; na Roblox np. „[⚔️ RPG] Cat Forge 🐾”), Forge Your Cat Hero (do testu A–B), Cat Loot Legends, Cat Heroes RPG. Warunek: „Forge” w nazwie tylko, jeśli kuźnia z losowaniem zostaje sercem gry (propozycja Pawła z 1.12, pytanie 145) i gracz wykuwa coś w pierwszych minutach; ikona nie może przypominać The Forge. Paweł dopytał o „RNG” i „+1” (pomiar 1.12 ok. 21:35): „RNG” należy do Sol's RNG (53,6 tys.), średnie gry mają 1–2,5 tys., a Forge RNG, Loot RNG i Weapons RNG istnieją z 0 graczy; „+1 … Forge” to świeży trend (+1 Bow Forge 3,3 tys., +1 Gun Forge 2,8 tys., +1 Sword Forge 1,2 tys., +1 Loot To Forge 0,8 tys.). Zdanie agenta: „+1” tylko z prawdziwą mechaniką +1 (inaczej wprowadza w błąd i obiecuje inny gatunek); „RNG” jako dopisek w nawiasie, nie rdzeń nazwy, np. „[🎲 RNG] Cat Forge 🐾”. Przykłady z RNG sprawdzone 1.12 (żadna gra z tymi słowami na górze wyników): Cat Forge RNG, Meow Forge, Cat Loot RNG, Cat Knight RNG, Cat Hero RNG, Meow RNG, Paw RNG, Purr RNG, Whisker RNG; ulubione agenta: „Cat Forge RNG” i „[🎲 RNG] Meow Forge”.

## 98. Karol: mistrz gier i leśne jajo — podpięcie u Ciebie
- Okno mistrza gier działa (D-053): nagrody wypłaca dziś testowe „przyznaj” Twojego stanu gracza, a płatny rzut odmawia, bo źródła „MistrzGier” nie ma w `DaneStanu.wydatki.zrodla`.
- Leśne jajo Pawła (model z jego projektu 3D, karta petów, scenka z klikaniem, pet wyłania się ze słupa światła) stoi w miasteczku obok Twojej zagrody i kupuje przez haczyk `SterowanieSerwera("kup")` Twoich petów.
- Do wyboru: (a) dopisujesz „MistrzGier” do wydatków i dajesz źródło nagród, a nowe jajo zastępuje model przy Twoim inkubatorze; (b) agent Pawła robi to na gałęzi, Ty oglądasz; (c) zostaje próbą.
- Trzy dylematy do jaja: gdzie ma stać na stałe; czy oddajesz budowę modeli petów poza Studio; czy opisy umiejętności mówią „Rybki” zamiast „Złoto” (D-146).

Szczegóły: pliki `src/server/MistrzGier.server.luau`, `src/server/JajkoKorowe.server.luau`, `src/client/JajkoKoroweClient.client.luau`, `tools/studio/jajo_lesne_ustaw.luau`; Twoich plików nikt nie zmieniał. Numer zmieniony z 95 na 98 (24.11 dwa pytania dostały numer 95).
Dopisek z 2026-11-24 (wieczór), dylematy szerzej: (1) miejsce — jajo stało za północną ścianą miasteczka (983, −652), gdzie gracz nie dojdzie; przeniesione na próbę na (955, −695), obok zagrody petów i stacji treningu Siły — czy tam zostaje, czy staje w lesie zamiast Twojego inkubatora. (2) Pet nad jajem i podobizny na karcie budują się Twoim `RigPetow.zbuduj`, a ten moduł poza Studio zwraca pustą tabelę — w wydanej grze byłyby same napisy (zob. pytanie 90). (3) Klient jaja podmienia w opisach „Złota” na „Rybek” tylko na wyświetlaniu; dane w `DanePetow` zostają Twoje. (4) Scenka u kupującego czeka na 5 kliknięć (bez kliknięcia idzie dalej sama po 7 s), inni gracze widzą wyklucie od razu — to odpowiedź Pawła na D-060 (wyklucie samo czy z klikaniem), do Twojego potwierdzenia.
Dopisek z 2026-11-25: mistrz gier ma planszę 3D na swoim stole zamiast płaskiego okna (prośba Pawła, wersja robocza „do poprawienia przez Karola”): E przenosi kamerę nad stół, kostka i pionek są modelami, plansza powstaje u gracza w czasie gry, a Twoja ozdobna plansza, pionki i kostka są u niego ukrywane. Opis: `src/client/MistrzGier3DClient.client.luau`.
**Odpowiedź:**
- Karol Balucki (2026-11-25): a


## 99. Karol: dolna siatka u kowala — zapasy do rozbiórki?
- Nowe okno kowala Pawła ma pod przedmiotami siatkę pustych slotów; Paweł pytał, do czego służą.
- Propozycja agenta: pokazywać tam zapasowe przedmioty (te, które Twoja kuźnia pozwala rozebrać na materiały), klik = rozbierz.
- Do wyboru: (a) tak, zapasy do rozbiórki; (b) siatka na materiały; (c) usunąć siatkę z okna.

Szczegóły: okno `src/client/OknoKowalaClient.client.luau` korzysta z Twojego zdalnego `KowalProba/Zdalne/Kuznia` („widok”, „ulepsz”, „rozbierz”) bez zmian u Ciebie; Paweł jeszcze nie wybrał.
Dopisek z 2026-11-25: nad górną siatką są dwie zakładki — ITEMS (przedmioty) i INGREDIENTS (składniki), o które prosiłeś. Twoja kuźnia zna dziś jeden składnik (materiały z rozbiórki), więc zakładka pokazuje jedno pole „Scrap”; gdy „widok” zacznie podawać kolejne, okno je pokaże.
Dopisek z 2026-11-30 (sesja główna 19:17, 19:56–19:57): Paweł — rozbiórki nie ma, zbędne przedmioty sprzedaje się za Rybki w oknie ekwipunku; Karol — przy epickich i wyższych pytać ponownie (propozycja D-197, zmienia D-152). Dolna siatka u kowala traci rolę „do rozbiórki”. Zob. [[Sesja główna 2026-11-30 — zapis ustaleń]].
**Odpowiedź:**
- Claude Code (2026-11-25, z sesji głównej 22:05): Karol (Paweł nie zaprzeczył): wariant (a) — dół to przedmioty do rozbiórki, góra to składniki z rozbiórki; do tego w kuźni ma być sklep składników za Rybki, a Paweł zrobi okno z zakładkami zamiast przerabiać całość (propozycja D-152). Zapis agenta z rozmowy.

## 100. Miasto: kreska jak w sali dziś czy czarna i grubsza?
- Karol 25.11 (D-147): miasto ma dostać kreskę i tekstury jak sala wyboru rasy; mówił o „widoczniejszych czarnych kreskach”.
- Paweł 24.11 zmiękczył salę: cienka brązowa kreska i tekstury w wersji 2 zamiast grubego czarnego tuszu.
- Do wyboru: (a) miasto jak sala dziś, czyli brązowa i cienka; (b) czarna i grubsza w mieście i w sali; (c) czarna tylko w mieście.

Szczegóły: [[Tekstury sali wyboru klasy]], sekcja „Wersja 2”. Zdanie agenta (D-114): (a). Celem jest jednolitość, a Paweł dopiero co wybrał miękką kreskę; wariant (b) cofa jego zmianę, więc wymaga jego zgody. Zmienię zdanie, jeśli na telefonie brązowa kreska na budynkach widzianych z daleka zniknie — wtedy grubsza kreska tylko na dużych bryłach.
**Odpowiedź:**
- Karol Balucki (2026-11-25): a

## 101. Lag przy otwieraniu sklepu i ekwipunku: kto poprawia?
- Karol 25.11: okna sklepu i ekwipunku czasem przycinają przy otwieraniu.
- Kod tych okien jest Pawła (`src/client`, `src/gui`), więc agent Karola nie zmienia go bez zgody.
- Do wyboru: (a) agent Karola mierzy i poprawia na osobnej gałęzi, Paweł ogląda przed scaleniem; (b) agent Karola tylko mierzy i opisuje, poprawia agent Pawła; (c) Paweł zgadza się na poprawki prosto na `main`.

Szczegóły: Paweł 24.11 już przyspieszył okna (grafiki wczytywane z góry, bez animacji wjazdu). Zdanie agenta: (a) — pomiar i poprawka w jednych rękach, a Paweł zachowuje kontrolę nad swoim kodem.
**Odpowiedź:**
- Karol Balucki (2026-11-25): ja


## 102. Karol: nowy układ HUD — przyciski po lewej, questy w szufladzie
- Paweł 25.11: sześć mniejszych przycisków po lewej w dwóch rzędach, Index zamiast Quests, questy w wysuwanym panelu po prawej.
- Stoi na próbę w Studio; kanon HUD (5 zakładek) i układ z Figmy czekają na decyzję.
- Do wyboru: (a) zostaje; (b) zostaje z poprawkami — jakimi; (c) wracamy do dwóch kolumn.
- Osobno: co pokazuje szuflada questów — zadania na czas z karczmy (D-034), zadania dzienne, jedno i drugie?

Szczegóły: opis w [[HUD]], sekcja „Układ z 2026-11-25”. W szufladzie są dziś trzy przykładowe wpisy bez logiki. Twoja tablica w karczmie woła dawny przycisk „Quests” — teraz otwiera szufladę. Przycisk Index nie ma jeszcze okna. Zastrzeżenie agenta: na telefonie lewy dół zajmuje joystick, więc rzędy stoją tam wyżej.
**Odpowiedź:**
- Karol Balucki (2026-11-25): a


## 103. Karol: pety — drugi slot, zdejmowanie i usuwanie
- Okno petów Pawła ma 4 sloty (2 otwarte), a Twój stan gracza zna jednego aktywnego peta.
- Dziś slot 2 jest tylko w oknie (bez premii, bez zapisu), peta ze slotu 1 nie da się zdjąć poza zagrodą, DELETE nie działa.
- Do wyboru: (a) dodajesz w stanie gracza kilka aktywnych petów, „odstaw” bez zasięgu i usuwanie kopii; (b) agent Pawła robi to na gałęzi, Ty oglądasz; (c) zostaje jeden pet, okno pokazuje jeden slot.
- Do ustalenia też: jak odblokowuje się sloty 3 i 4 i czy plecak petów ma limit.

Szczegóły: [[Okno petów (propozycja)]]; serwer okna `src/server/OknoPetow.server.luau` woła tylko Twój haczyk `SterowanieSerwera` („stan”, „wybierz” z pominięciem zasięgu). Premie kilku petów naraz zmieniają balans walki (dziś +20% Inteligencji od jednego epickiego).
Dopisek z 2026-11-25 (sesja główna 22:09–22:14): liczby slotów, zdejmowania poza zagrodą i usuwania kopii nie rozstrzygnięto. Padło za to: sklep petów znika, pety są pod przyciskiem Pet (propozycja D-154); pety w zagrodzie dają Rybki na sekundę, pet założony na gracza jest wyjęty z zagrody i daje statystyki oraz pasywki, a miejsc w zagrodzie jest 2 → 4 → 6 → 8 za ulepszenie u Jagody (propozycja D-153). Zob. [[Sesja główna 2026-11-25 — zapis ustaleń]].
Dopisek z 2026-11-29 (agent Pawła, polecenie Pawła „dwa pety, a tylko jeden za nami chodzi”): pet ze slotu 2 idzie już za graczem po drugiej stronie (atrybut gracza `PetAktywny2` z serwera okna, model w `KlientPetow`). To sam obraz — premia, zapis, zdejmowanie poza zagrodą i to, że ten pet może dalej stać w zagrodzie, zostają do Twojej decyzji.
**Odpowiedź:**
- Karol Balucki (2026-11-30): nieaktualne

## 104. Karol: przebudowa petów leśnego jajka według rysunków Pawła
- Paweł 25.11 dał arkusze obrotów pięciu petów leśnego jajka (`assets/refs/pety_las/`).
- Prosi, żeby Twój agent przebudował według nich modele petów.
- Do wyboru: (a) wszystkie pięć; (b) tylko te, gdzie rysunek wyraźnie różni się od modelu; (c) zostają obecne modele.

Szczegóły: [[Pety leśnego jajka — arkusze obrotów (propozycja)]] (różnice i brakujące widoki: ślimak bez tyłu, sówka bez boku). Rysunek to wzór wyglądu — kości, klipy i rozmiar zostają, jak wymaga gra.
**Odpowiedź:**
- Claude Code u Karola (2026-11-26): na noc przyjęty wariant (a) — wszystkie pięć petów przebudowane według arkuszy i wdrożone w Studio, do oceny w raporcie „Pety leśnego jajka przebudowane według arkuszy Pawła”. Decyzja Karola nadal potrzebna; stare modele są w historii repozytorium. Zapis agenta, nie odpowiedź Karola.

## 105. Karol: tablica w miasteczku jako tablica questów
- Paweł 25.11: tablica ogłoszeń ma dawać questy (dzienne i osiągnięcia) zamiast rankingu; wybrane questy lądują w szufladzie HUD.
- Działa na próbę; ranking i napis „Ranking” na E są wyłączane tylko u gracza w czasie gry — Twoje obiekty bez zmian.
- Do wyboru: (a) przełączasz tablicę w pakiecie bazaru (napis, E „Quests”, bez rankingu); (b) ranking zostaje na tablicy, questy idą gdzie indziej; (c) ranking przenosimy w inne miejsce.
- Osobno: zapis postępu w stanie gracza i jak pogodzić to z zadaniami na czas z karczmy (D-034).

Szczegóły: [[Tablica questów (propozycja)]]; serwer `src/server/Questy.server.luau` liczy postęp z atrybutów gracza i wypłaca przez Twoje „przyznaj”. Zastrzeżenie agenta: bez zapisu gracz traci postęp przy wyjściu — przed wydaniem trzeba to podpiąć.
**Odpowiedź:**
- Claude Code (2026-11-29, z sesji głównej 18:50): Karol i Paweł: „questboard będzie u karczmarza… gracz sobie podejdzie i się otworzy questboard” → wariant (b): E przy karczmarzu otwiera okno questów Pawła (to samo zdarzenie „tablica”), tablica na placu zostaje bez E jako ozdoba z rankingiem serwera — wdrożone w Studio 29.11. Zapis agenta z rozmowy.
- Zdanie agenta (D-114): tablicę zostawiłem zamiast ją usuwać, bo ranking w hubie to stały bodziec rywalizacji; napis „QUEST BOARD / PRESS E” na tablicy bez E myliłby graczy, dlatego jej część rankingu nazywa się teraz `Lico` i nadpisanie z `OknoQuestowClient` jej nie dotyczy (ten kod Paweł może usunąć).

## 106. Lochy w pierwszej wersji: tak czy dopiero w aktualizacji?
- Na sesji 25.11 obaj zgodzili się na pierwszą wersję bez Twierdzy i walk petów (propozycja D-149); o lochach nie było zgody.
- Karol najpierw „bez dungeonów”, potem przypomniał sobie, że chcieli je dać; Paweł: „możemy dać… nie”, chodziło mu tylko o Twierdzę i walki petów.
- Do wyboru: (a) Katakumby w pierwszej wersji; (b) lochy jako pierwsza aktualizacja po wydaniu; (c) inaczej — jak.

Szczegóły: [[Sesja główna 2026-11-25 — zapis ustaleń]] (21:57–21:58). Katakumby są częściowo zrobione po stronie Pawła (pytanie 95: boss gotowy; lista przeciwników w notatce Pawła, która jeszcze nie trafiła do repozytorium). Zdanie agenta (D-114): (b) — Paweł sam podał wzór gry, która dokładała treść aktualizacjami, żeby gracze wracali; loch jako pierwsza aktualizacja to gotowy „powód powrotu”, a pierwsza wersja ma być jak najkrótsza do wydania. Zmienię zdanie, jeśli przejście trzech biomów okaże się krótsze niż godzina.
**Odpowiedź:**
- Claude Code (2026-11-30, z sesji głównej 19:55): Karol: „lochy nie są na pierwszą wersję, nie utrudniajmy sobie życia”; Paweł: „zróbmy, żeby było playable, potem będziemy się przejmować update'ami” → wariant (b): lochy jako aktualizacja po wydaniu (propozycja D-210). Zapis agenta z rozmowy.

Rozstrzyga: D-210

## 107. Konto klipów: jawne (D-126) czy „losowy Instagramer” z sesji?
- Karol 25.11 zatwierdził w panelu D-126: konto klipów w wersji jawnej (postacie oznaczone jako AI, nasza gra oznaczona jako nasza).
- Na sesji 25.11 (22:08–22:09) opisał to inaczej: konto losowego Instagramera, który postuje klipy z Robloxa i „pod przykrywką”, pośrednio promuje naszą grę.
- Do wyboru: (a) zostaje wersja jawna z D-126 — agent robi klipy z gry i reakcje postaci z Higgsfield, oznaczone; (b) wersja z sesji — agent w niej nie pomoże; (c) rozmowa na sesji.
Gra: wspolne

Szczegóły: [[Sesja główna 2026-11-25 — zapis ustaleń]]; zasady i progi próby: [[Konto klipów z wirtualnymi streamerami — pomysł]], [[00 Marketing]]. Paweł na sesji zdania nie wyraził. Zdanie agenta (D-114): (a) — ukryta promocja własnej gry przez konto udające zwykłego gracza to ukryta reklama, a widzami będą dzieci; sam format (klipy z gry plus reakcje) działa też jawnie. Tego zdania nie zmienię; o kierunku decydują Karol i Paweł, ja mogę tylko odmówić wersji udawanej.
Dopisek z 2026-11-30 (sesja główna 19:50–19:51): Karol prowadzi marketing sam — konta na Instagramie i TikToku, automatyczne klipy z gry z wygenerowanym streamerem albo grupą reagujących pod spodem (propozycja D-213); Paweł: skoro Karol ma to opracowane, on się nie dubluje. Czy konto jest jawne (D-126) czy „pod przykrywką”, wprost nie padło — pytanie zostaje otwarte. Zob. [[Sesja główna 2026-11-30 — zapis ustaleń]].
**Odpowiedź:**
- Claude Code (2026-11-30, na polecenie Karola z sesji 20:14): nieaktualne — Karol na końcu sesji głównej: „resztę pytań uznaję za nieaktualne”; co padło w tej sprawie, jest w [[Sesja główna 2026-11-30 — zapis ustaleń]].

## 108. Brama BONK stoi w starym miasteczku B&C — co z nią?
- Od 20.11 brama gry BONK (D-112, propozycja; BONK wstrzymany przez D-139) stoi w miejscu Blocky & Crycket, 16 studów od płyty startu starego miasteczka. Kto wejdzie w jej zasięg (5 studów), ląduje w lesie BONK.
- 26.11 próba bazaru trafiła tam zamiast do nowego miasteczka. Tabliczkę „Nowe miasteczko (E)” agent odsunął, brama została.
- Do wyboru: (a) usunąć bramę i kontener BONK z miejsca B&C, a BONK budować tylko w osobnym miejscu; (b) zostawić, ale odsunąć bramę dalej od płyty startu; (c) zostawić jak jest do decyzji o BONK.
Gra: bc

Szczegóły: gracz zaczyna dziś w nowym miasteczku, a do starego trafia portalem, więc dotyczy to tylko tych, którzy tam wejdą. Zdanie agenta (D-114): (a) — w grze szykowanej do wydania nie powinno być wejścia do wstrzymanego prototypu; BONK ma budowę do osobnego miejsca (`--publikacja`). Kontener w Studio jest nasz (wygenerowany), ale jego usunięcie to decyzja człowieka. Opis znaleziska: [[Dziennik zmian]], wpis z 26.11.
**Odpowiedź:**
- Karol (2026-11-26, czat; zapisał agent): „nie ma tutaj portalu żadnego BONK… Usuwamy resztę rzeczy” — wariant (a): brama i cały kontener BONK usunięte z miejsca B&C, BONK buduje się tylko w osobnym miejscu.

Rozstrzyga: D-159.

## 109. Sala treningowa: kilku graczy przy jednym stanowisku
- Paweł 26.11 (Telegram): „jak to będzie działać w przypadku kilku graczy, czy nie będą się widzieć nawzajem?”
- Dziś: jedno stanowisko = jeden gracz. Drugi naciska E i nic się nie dzieje, bez komunikatu. Gracze widzą się nawzajem. Stanowisk jest sześć, po jednym na statystykę.
- Do wyboru: (a) kilku graczy trenuje na tym samym stanowisku, a każdy widzi tam tylko siebie; (b) jeden gracz na stanowisko, ale z napisem „zajęte” i limitem czasu; (c) więcej stanowisk na każdą statystykę (większa sala).
Gra: bc

Szczegóły: tak działa skrypt serwera treningu (`src/server/TreningAFK.server.luau`, kod Pawła): przy zajętym stanowisku serwer po cichu odrzuca drugiego gracza. Zdanie agenta (D-114): (a) — trening AFK ma zatrzymywać graczy na długo, więc jeden gracz może blokować np. Siłę godzinami, a kolejka do sześciu stanowisk przy kilkunastu graczach na serwerze byłaby powodem do wyjścia z gry; (a) nie wymaga przebudowy sali. Koszt (a): zdjęcie blokady w skrypcie serwera i ukrywanie u gracza innych trenujących na jego stanowisku (kto nie trenuje, widzi na stanowisku jednego gracza). Zmienię zdanie, jeśli widok kolegi trenującego obok jest dla Was ważniejszy niż brak kolejek — wtedy (c). Nic z tego nie jest zrobione; czeka na decyzję. Dotyczy D-158.
**Odpowiedź:**
- Claude Code (2026-11-30, z sesji głównej 19:11–19:16): Karol i Paweł zrezygnowali z treningu w ogóle — Training Center wypada z Blocky & Crycket i idzie „do szuflady na inną grę” (propozycja D-192), więc pytanie o kilku graczy przy stanowisku traci przedmiot. Zapis agenta z rozmowy.

Rozstrzyga: D-192

## 110. Stare inkubatory Bagna i Dżungli obok nowych jajek — schować?
- Od 26.11 w Bagnie i Dżungli stoją nowe jajka ze scenką otwierania. Stare inkubatory z klocków stoją 13–16 studów obok i dalej sprzedają to samo jajko własnym E.
- Strzałka celu „kup jajko” prowadzi do starego inkubatora, nie do nowego jajka.
- Do wyboru: (a) schować stary inkubator tam, gdzie stoi nowe jajko, i przepiąć strzałkę celu na nowe jajko; (b) zostawić oba; (c) przenieść nowe jajko na miejsce starego inkubatora.
Gra: bc

Szczegóły: zdanie agenta (D-114): (a) — dwa miejsca zakupu tego samego jajka obok siebie mylą gracza, a nowe jajko ma lepszą scenkę. Koszt (a): zmiana w pakiecie petów i we wskazówkach celu oraz przepięcie prób petów Bagna i Dżungli na nowe jajko (dziś kupują w starym inkubatorze). Leśne jajo Pawła stoi w miasteczku, a leśny inkubator przy wejściu do lasu — tego pytanie nie dotyczy. Miejsce inkubatora w biomie: D-076.
**Odpowiedź:**
- Karol (2026-11-26, czat; zapisał agent): „Usuń też tak samo stare jajka i zastąp je nowymi w 100%” — wariant (a), także w lesie: stare inkubatory usunięte, strzałka celu prowadzi do nowych jajek.

Rozstrzyga: D-160.

## 111. „Same koty” — czy ludzie i Zwiadowca zostają?
- D-145 („wszystkie postacie gracza to koty”) ma dwa podpisy: Pawła z 24.11 i Karola z 25.11.
- Karol 26.11 na czacie: „jeszcze nie eliminuj jednak postaci ludzi i zwiadowcy. Ostateczna decyzja na »same koty« jeszcze nie zapadła”.
- Dziś w świecie i w walce Wojownik i Zwiadowca to ludzie, kotem jest Mag; koty są na ekranie wyboru klasy i w modelach.
- Do wyboru: (a) D-145 zostaje — ludzie zamieniani na koty także w świecie i walce; (b) zostają i ludzie, i koty; (c) wracamy do ludzi, koty tylko jako Mag i pety.
Gra: bc

Szczegóły: do Waszej odpowiedzi agent niczego nie usuwa ani nie zamienia; status D-145 bez zmian (dopisek pod decyzją). Paweł 26.11 wieczorem pracował nad kotami ras i podglądem „kot wybranej rasy jako postać gracza”. Koszt zamiany w świecie i walce (kot-wojownik i kot-zwiadowca z własnymi ruchami): ok. 1–1,5 mln tokenów. Zdanie agenta (D-114): jedna rodzina postaci jest czytelniejsza dla gracza i miniatury niż mieszanka; o tym, która, powinna rozstrzygnąć próba z graczami, nie gust.
**Odpowiedź:**
- Karol (2026-11-28, na czacie; zapisał agent): „Ja osobiście byłem za tym, żeby zachować ludzkie klasy, a jedynie kot jest magiem. Wtedy nasza nazwa by została.” Paweł (lista z 28.11): w walce kot wybranej rasy. Do wspólnej decyzji agent nie zamienia ludzi na koty ani w świecie, ani w walce.
- Claude Code (2026-11-30, z sesji głównej 19:48): Paweł: koty i ludzie naraz „bez sensu, bo musisz robić dwa razy modele wszystkich itemów, musimy jedno wybrać”; Karol: „finalna decyzja, tylko koty, ludzi sobie zostawimy na inną grę… decyzja przepieczętowana” → wariant (a): D-145 w całości, Rycerz i Zwiadowca kotami także w świecie i w walce, ludzkie modele do szuflady (propozycja D-207). Zapis agenta z rozmowy.

Dopisek z 2026-11-29 (agent Karola, po zgłoszeniu Karola „w walce… nie pokazuje się skin, którym gram”): w walce Mag ma już wygląd kota rasy gracza ze świata (pakiet `swiat/test_walki2`, wygląd z wzorów ras Pawła). Rycerz i Zwiadowca w walce zostali ludźmi, bo w świecie skrypt Pawła pokazuje ich jako koty ras, a w walce mają ludzki szkielet — zgodnie z Twoim dopiskiem z 26.11 nic nie zamieniałem. Do wyboru: (a) w walce też koty ras (koci Rycerz i Zwiadowca, klipy na kocim szkielecie), (b) w świecie ludzie dla Rycerza i Zwiadowcy, (c) zostaje rozjazd do decyzji o kotach.

Rozstrzyga: D-207

## 112. Gdzie gracz zmienia strój po usunięciu przymierzalni?
- Przymierzalnia stała w starej wiosce i była jedynym wejściem do okna strojów; zniknęła razem z wioską (D-159).
- Stroje z walk i od kowala zakładają się dalej same; ręcznie przebrać się nie ma gdzie.
- Do wyboru: (a) zmianę stroju przejmuje okno ekwipunku Pawła; (b) stoisko w miasteczku, np. w zbrojowni; (c) bez ręcznej zmiany stroju w pierwszej wersji.
Gra: bc

Szczegóły: skrypty i dane strojów (`swiat/stroje_proba`) działają; przełącznik `stojak.w_grze` przywraca stoisko, ale stałoby w pustym miejscu po starej wiosce. Zdanie agenta (D-114): (a) — jedno okno do ubierania postaci, bez osobnego miejsca na mapie.
**Odpowiedź:**
- Claude Code (2026-11-30, z sesji głównej 19:47): Paweł: „przymierzalnia już jest w EQ — zmieniasz item i zmienia się na postaci jednocześnie”; Karol: „no to bez przymierzalni” → wariant (a): strój zmienia się w oknie ekwipunku (propozycja D-207). Zapis agenta z rozmowy.

Rozstrzyga: D-207

## 113. Sprzedaż petów i zarobek w oknie: liczby do potwierdzenia
- Cena sprzedaży kopii: 6 / 12 / 25 / 45 / 80% ceny jajka według rzadkości; średnio wraca ok. 15% (D-161).
- Zarobek na kafelku jest na sekundę (+0,015…+0,45/s), a okno zagrody liczy na minutę (+0,9…+27/min).
- Do wyboru: (a) procenty zostają, wszędzie „na minutę”; (b) wszędzie „na sekundę”; (c) inne procenty — jakie?
Gra: bc

Szczegóły: sprzedaż kopii zabiera materiał do ewolucji (D-058); chronione są tylko pet idący za graczem i pety w zagrodzie — kłódka „ulubiony” byłaby osobnym dodatkiem. Zdanie agenta (D-114): (a) — małe ułamki na sekundę źle się czyta, a jedna jednostka w całej grze jest ważniejsza niż to, która.
**Odpowiedź:**
- Claude Code (2026-11-30, z sesji głównej 19:37, 19:42): Paweł (Karol: „ok, jak uważasz”): petów się nie sprzedaje, tylko usuwa; zbędne trzymane w magazynie z limitem (np. 50) powiększanym w drzewku; zarobek pokazywany na sekundę, podpisem pod nazwą peta — procenty sprzedaży tracą przedmiot (propozycja D-203, zmienia D-161). Zapis agenta z rozmowy.

Rozstrzyga: D-203

## 114. Arena starych mini-gier Training Center — usunąć z mapy?
- Po D-141 i D-162 trening to stanowiska AFK; E u trenera nie otwiera już wyboru mini-gier.
- Arena mini-gier (`Workspace/TreningProba`, ok. 2,8 tys. części) stoi na mapie bez wejścia.
- Do wyboru: (a) usunąć z miejsca w Studio, źródła zostają w repo; (b) zostawić na później; (c) siódmy kafelek „mini-gry” w oknie trenera.
Gra: bc

Szczegóły: zdanie agenta (D-114): (a), zgodnie z kierunkiem Karola z 26.11 („pozbywać się starych rzeczy”); przed usunięciem trzeba sprawdzić, czy trening AFK nie korzysta z serwera mini-gier przy zapisie statystyk.
**Odpowiedź:**
- Karol (2026-11-26, czat; zapisał agent): „Usuń placeholdery już” — wariant (a): arena usunięta z miejsca w Studio. Trening AFK korzystał z jednego sygnału tego kontenera, więc sygnał został (bez części i bez skryptów); źródła mini-gier zostają w repo.

Rozstrzyga: D-162.

## 115. Trener: wybór ćwiczeń zamiast drzewka postaci?
- Robocze ustalenie z sesji 25.11 (D-150, propozycja): przy trenerze otwiera się drzewko postaci.
- Karol 26.11 (D-162): E u trenera otwiera wybór ćwiczenia i przenosi na stanowisko.
- Do wyboru: (a) trener to tylko ćwiczenia, drzewko pod przyciskiem w HUD; (b) okno trenera dostaje przycisk „Skill tree”; (c) inaczej.
Gra: bc

Szczegóły: w repo jest (a), bez zmian w drzewku. Zdanie agenta (D-114): (a) — jedno okno, jedna czynność.
Dopisek z 2026-11-27: Paweł na Telegramie (01:15) zaproponował trzecią drogę — u trenera wybór ćwiczeń i sklep ulepszeń treningu (D-164, wdrożone); o drzewku nie pisał.
**Odpowiedź:**
- Claude Code (2026-11-30, z sesji głównej 19:11, 19:40): Karol i Paweł zrezygnowali z treningu — Training Center i trener znikają z gry (propozycja D-192), a drzewko zostaje osobnym oknem pod HUD, które Paweł z agentem przebuduje na heksagonalne (propozycja D-204). Zapis agenta z rozmowy.

Rozstrzyga: D-192

## 116. Działki z własną zagrodą czy jedna wspólna zagroda?
- Paweł 27.11 (Telegram): „czy nie dobrze by było zrobić gdzieś działki graczy, żeby każdy tam miał swoją zagrodę… ale czy gracze nie chcą, żeby np. jak mają jakiegoś super epickiego peta, żeby inni mogli go widzieć?”
- Dziś jest jedna zagroda w miasteczku; przy kilku graczach można skryptem pokazać każdemu tylko jego pety.
- Do wyboru: (a) w becie zostaje wspólna zagroda, a innym graczom pokazuje się pet idący za graczem; (b) działki graczy z własną zagrodą już w becie; (c) zagroda wspólna, w której inni widzą najlepsze pety każdego gracza.
Gra: bc

Szczegóły: działka jest już zaplanowana (punkt E „działka” w bazarze: „Twoja działka za tą bramą — już wkrótce”), ale razem z Twierdzą odłożona poza pierwszą wersję (D-149). Zdanie agenta (D-114): (a) — chwalenie się epickim petem działa najlepiej, gdy pet chodzi za graczem po miasteczku; działki to duża praca na aktualizację.
**Odpowiedź:**
- Claude Code (2026-11-30, z sesji głównej 19:36–19:37): Karol (Paweł nie zaprzeczył): jedna wspólna zagroda, przeniesiona na miejsce Training Center i większa, z limitem petów gracza widocznym na płocie → wariant (a) w pierwszej wersji; o działkach nie rozmawiano (propozycja D-201). Zapis agenta z rozmowy.

Rozstrzyga: D-201

## 117. Trening AFK jest za szybki wobec walki — zwolnić?
- Jedno stanowisko daje ok. 750 punktów statystyki na godzinę (pełny pasek co 4,8 s, +1 za pasek — liczby robocze z D-141).
- Według kalkulatora walki (`swiat/trening_proba/ekonomia_sklepu_afk.py --walka`) ok. 1,6 min AFK wystarcza na Strażnika Topieli, a ok. 2,8 min na Węża Stu Lian; sklep z D-164 skraca to do 0,5–0,9 min.
- Do wyboru: (a) zwolnić podstawowe tempo (np. dłuższy pasek albo przyrost malejący z poziomem statystyki); (b) zostawić — trening ma być szybki, a trudność da się ustawić po stronie potworów; (c) inaczej.
Gra: bc

Szczegóły: dane w `src/shared/TreningAFKDane.luau` (pliki Pawła): `powtorzenNaPasek`, `czasPowtorzenia`, `przyrostNaPasek`, `przyrostCoPoziomow`. Zdanie agenta (D-114): (a) — gdy kilka minut AFK zastępuje godzinę walk, walka i łup tracą sens, a z nimi pętla gry; najtańszy test to ustawić tempo tak, żeby trening dawał np. połowę przyrostu co walka w tym samym czasie, i sprawdzić w kalkulatorze. Ceny sklepu dopiero po tej decyzji.
**Odpowiedź:**
- Karol (2026-11-27, wybór w oknie pytania agenta; zapisał agent): „A + B (zalecane)” — limit treningu (2 × poziom, powyżej ×0,1) razem z 10 punktami za poziom.

Rozstrzyga: D-165.

## 118. Sklep u trenera: wzmacniacz poza grą, waluta, podpowiedź nad matą
- Wzmacniacz ×2 na 10 min płynie dalej, gdy gracz wyjdzie z gry — czy ma się zatrzymywać?
- Wzmacniacz kosztuje Rybki (Diamenty idą na drzewko, D-140) — czy ma być za Diamenty albo za Robuxy (osobna decyzja)?
- Podpowiedź E stanowiska wisi 1,5 studa nad matą (zasięg 4,5 bez zmian, z podłogi ok. 4,3 studa zamiast 3,5) — czy Paweł to akceptuje?
Gra: bc

Szczegóły: dziś (D-164) wzmacniacz płynie poza grą, kosztuje 600 Rybek, podpowiedź wisi nad matą. Zdanie agenta (D-114): wzmacniacz za Robuxy to typowe źródło przychodu symulatorów — warto go dodać po ustaleniu tempa treningu (pytanie 117), z jasną ceną i bez losowania.
**Odpowiedź:**
- Claude Code (2026-11-29, z sesji głównej 18:50): Karol i Paweł: w trakcie treningu nie wyświetlać napisów „Train Intelligence / Train Strength” → podpowiedzi stanowisk są u trenującego gracza wyłączone do końca treningu; wzmocnienie pokazuje napis „X2” zamiast ikony piąstki — wdrożone w Studio 29.11. Wzmacniacz poza grą i waluta bez odpowiedzi. Zapis agenta z rozmowy.

## 119. Drzewko umiejętności nie działa w walce, ulepszenia u trenera za drogie — co z tym?
- Symulacja 27.11: gracz zbiera ok. 520 Diamentów na grę, ale premie drzewka nie wpływają na walkę (walka nie czyta atrybutów drzewka).
- Pełne ulepszenia u trenera (D-164) kosztują 87 600 Rybek — 3,7 razy więcej niż wszystkie Rybki z gry; gracz wydaje tam 300–1100.
- Zagroda daje ok. 2% Rybek z gry.
- Do wyboru: (a) podpiąć drzewko do walki, potanić ulepszenia (np. ÷4) i podnieść stawki zagrody ×3; (b) tylko drzewko; (c) zostawić do bety.
Gra: bc

Szczegóły: raport `swiat/przejscie_gry/BALANS_2711.md`. Drzewko to okno Pawła (D-150), walka i premie po stronie Karola. Zdanie agenta (D-114): (a) — drzewko, które nic nie daje, psuje zaufanie gracza do całego systemu Diamentów; to najważniejsza z trzech rzeczy.
Dopisek z 2026-11-30 (sesja główna 19:11, 19:40–19:43): trener i jego ulepszenia znikają razem z treningiem (propozycja D-192), więc część o cenach traci przedmiot; drzewko Paweł z agentem przebuduje na heksagonalne (propozycja D-204). Czy podpiąć premie drzewka do walki — wprost nie padło. Zob. [[Sesja główna 2026-11-30 — zapis ustaleń]].
**Odpowiedź:**
- Claude Code (2026-11-30, na polecenie Karola z sesji 20:14): nieaktualne — Karol na końcu sesji głównej: „resztę pytań uznaję za nieaktualne”; co padło w tej sprawie, jest w [[Sesja główna 2026-11-30 — zapis ustaleń]].

## 120. Napisy potworów i walki: angielski czy polski?
- Od 27.11 nad potworem jest „LV”, „RARE”, „BOSS” (po angielsku, jak HUD).
- Ekran walki dalej ma „POZ.”, „ZWYKŁY”, przycisk E „Walcz”, panel bohatera „BOHATER: WOJOWNIK · POZ. 1”.
- Do wyboru: (a) wszystko po angielsku (D-045); (b) wszystko po polsku; (c) zostawić.
Gra: bc

Szczegóły: D-045 mówi „angielski z tłumaczeniami”. Zdanie agenta (D-114): (a) — gra idzie do szerokiego rynku, a mieszanka języków wygląda na niedokończoną.
**Odpowiedź:**
- Karol (2026-11-28, na czacie po liście Pawła: „Duża przeróbka, lecimy”, wybory w oknach pytań agenta; zapisał agent): angielski — napisy walki, potworów i ekranu zwycięstwa po angielsku, jak HUD.

Rozstrzyga: D-045

## 121. Karol: nowa baza kota (większe uszy, szersze rondo) — do `kot_mag.py`?
- Paweł 25.11 kazał zbliżyć koty ras do referencji z Higgsfield: uszy są większe i wystają poza rondo, rondo szersze, oczy większe.
- Zrobione tylko w kopiach ras (pliki Pawła); Twój `kot_mag.py`, bohater w świecie i koty klas mają dawną bazę.
- Do wyboru: (a) przenosisz te zmiany do `kot_mag.py`, żeby wszystkie koty były spójne; (b) agent Pawła robi to na gałęzi, Ty oglądasz; (c) zostaje różnica.

Szczegóły: [[Rasy jako koty — referencje]], sekcja „Baza bliżej referencji”; funkcje `ulepsz_baze` i `szersze_rondo` w `swiat/postacie/kot_demon.py`. Większe uszy trzeba sprawdzić z hełmem Rycerza i w animacjach (Twoja uwaga z pytania 93 o nachodzeniu na twarz).
**Odpowiedź:**
- Claude Code (2026-11-30, na polecenie Karola z sesji 20:14): nieaktualne — Karol na końcu sesji głównej: „resztę pytań uznaję za nieaktualne”; co padło w tej sprawie, jest w [[Sesja główna 2026-11-30 — zapis ustaleń]].

## 122. Karol: miasteczko low poly Pawła zamiast kreski z D-147?
- Paweł 28.11 chce budynków w stylu low poly ze swoich referencji i nieco większego placu; wnętrza i NPC zostają.
- W Studio stoi podgląd: `Workspace/MiasteczkoLowPolyPodglad` (cztery domy, studnia, stragan), obok Twojego miasta, nic w nim nie zmienia.
- D-147 (Twój podpis) mówi: miasto w kresce sali wyboru rasy, tekstury i obrys.
- Do wyboru: (a) low poly wchodzi do generatora miasteczka; (b) zostaje D-147; (c) low poly z obrysem jak w D-147.
Gra: bc

Szczegóły: propozycja D-168, notatka [[Miasteczko — większy plac i Brama Leśna z kłódką (propozycja)]], źródło podglądu `tools/studio/miasteczko_lowpoly_podglad.luau`. Zdanie agenta (D-114): jedno miasto w generatorze, nie dwie wersje; który styl — to wybór Was obu, podgląd jest po to, żeby ocenić go w silniku.
Dopisek 28.11 (wieczór): podgląd ma już nasze tekstury i ciemny kontur (wersja 3), obok stoi makieta lasu w tym samym stylu (`Workspace/LasLowPolyPodglad`, D-171), a kot i pet Pawła mają lekki obrys (D-172). Paweł: „wygląda to bardzo dobrze”. Pytanie do Ciebie: czy Ci się podoba i czy przebudowujemy miasteczko i las pod ten wygląd?
**Odpowiedź:**
- Karol (2026-11-28, na czacie po liście Pawła: „Duża przeróbka, lecimy”, wybory w oknach pytań agenta; zapisał agent): tak — low poly z ciemnym konturem wchodzi do generatora miasteczka i krain (jedno miasto).

Rozstrzyga: D-168, D-171

## 123. Karol: ekran walki Pawła — przyjąć do Twojej wersji?
- Paweł 28.11 chce ekranu walki i zwycięstwa w naszej kresce: portret w ramce rasy, natywne paski życia, przyciski tempa, baner VICTORY, kafle nagród.
- Jest makieta i dziesięć elementów graficznych; nic nie jest wgrane ani podpięte, Twój ekran w `test_walki2` jest nietknięty.
- Do wyboru: (a) przyjmujesz i podpinasz grafiki w swoim ekranie; (b) agent Pawła buduje nakładkę, Ty oglądasz; (c) zostaje Twój ekran.
Gra: bc

Szczegóły: propozycja D-169; elementy w `assets/processed/WalkaUI/`, makieta `tools/walka_ui_makieta.py`. Język napisów zależy od pytania 120.
**Odpowiedź:**
- Karol (2026-11-28, na czacie po liście Pawła: „Duża przeróbka, lecimy”, wybory w oknach pytań agenta; zapisał agent): tak — ekran walki i zwycięstwa Pawła wchodzi do ekranu walki Karola (`swiat/test_walki2`), z elementami `WalkaUI`.

Rozstrzyga: D-169

## 124. Karol: brama z kłódką i przejście pieszo do lasu?
- Paweł chce: przy pierwszym wejściu kłódka na Bramie Leśnej, scenka z kluczem, potem brama otwarta na stałe.
- Do lasu pieszo przez bramę, bez teleportu — wymaga przysunięcia Twojego pasa lasu do muru.
- Do wyboru: (a) scenka z kluczem i przejście pieszo; (b) sama scenka, teleport zostaje; (c) bez zmian.
Gra: bc

Szczegóły: propozycja D-170, notatka [[Miasteczko — większy plac i Brama Leśna z kłódką (propozycja)]]; brama z kłódką stoi poglądowo na makiecie lasu. Zdanie agenta (D-114): scenka z kluczem to tani, zapamiętywany moment pierwszej minuty gry — warto; przejście pieszo zależy od kosztu ładowania lasu na telefonie, to trzeba zmierzyć.
**Odpowiedź:**
- Karol (2026-11-28, na czacie po liście Pawła: „Duża przeróbka, lecimy”, wybory w oknach pytań agenta; zapisał agent): tak — scenka z kluczem; teleport zostaje, przejście pieszo do lasu dodatkowo, po pomiarze kosztu ładowania lasu na telefonie.

Rozstrzyga: D-170

## 125. Balans 29.11: wariant A czy B?
- Dziś sprzęt prawie nic nie daje (cały sklep +12 pp ze Strażnikiem), Strażnicy Bagna i Dżungli za łatwi (83–84% za pierwszym razem), seria jednego potwora 18–19 walk.
- **A (zalecane):** bronie puli Broń +3…+12, 8 zestawów wspólnych dla klas (D-173), mocniejsi Strażnicy, „litość” (Strażnik słabnie po porażce gracza), mieszane zagrody — 79 min, Strażnik 56 / 69 / 64%, seria 8 walk, sklep +22 pp.
- **B:** sprzęt ×4–7 i mocniejsze zwykłe potwory Bagna i Dżungli — sklep +36 pp, ale gracz bez zakupów utyka u Topieli i Węża w 16–24%.
- Do wyboru: A, B, albo najpierw tylko tania część (bronie puli, Strażnicy, litość, mieszane zagrody).
Gra: bc

Szczegóły: raport `swiat/przejscie_gry/BALANS_2911.md` (symulator `symulacja_przejscia.py`, warianty `balans_2911.py`, testy 28/28). Liczone offline, gry nie zmieniono. Oba warianty wymagają rzeczy, których jeszcze nie ma: modeli 3D części zestawów, 4 mieczy Wojownika (puli) i zmiany w kowalu (dziś każdy przedmiot ma jedną klasę). Zdanie agenta (D-114): cel „każdy zakup wyraźnie przyspiesza grę” nie zadziała dla pojedynczych części (+1–2 pp); lepiej „każdy zakup widać” — przycisk „kup komplet” i w sklepie „szansa ze Strażnikiem 41% → 58%”. 60–90 min to dobra długość testu, ale miarą sukcesu jest powrót gracza następnego dnia. D-165–D-173 czekają na Pawła.
Dopisek 29.11 (Paweł w Claude Code, nie jest wyborem wariantu): „mogę poawkować 10 minut na salce z treningami i grę zespeedrunować, nawet itemy nie są mi potrzebne”. Propozycja agenta Pawła do tego pytania: [[Tempo gry — trening, klucze i bossowie (propozycja)]] — wariant A plus próg treningu przesuwany kluczem z bossa i trening aktywny zamiast AFK.
Dopisek 29.11 wieczorem (agent Pawła, po uwagach Pawła o balansie): policzone na silniku — sam trening do limitu z D-165 daje ze Strażnikiem Gaju 98–100% (bez treningu 45%), więc sprzęt z wariantów A i B nie ma czego dodać, dopóki Strażnik jest strojony pod gracza bez treningu. Propozycja D-185: [[Balans v4 — Pancerz, trening i Strażnicy (propozycja)]].
Dopisek z 2026-11-29 (sesja główna 19:02): Paweł chciał omówić balans na sesji („porozmawiajmy jeszcze o tym balansie chwilę”), Karol musiał wyjść i odłożył rozmowę („później pogadamy, jak wrócę”) — odpowiedzi nie ma; temat wrócił do agendy w [[Sesje główne]]. Zob. [[Sesja główna 2026-11-29 — zapis ustaleń]].
**Odpowiedź:**
- Karol Balucki (2026-11-30): nieaktualne

## 126. Silnik walki: Inteligencja Maga i Pancerz przedmiotów za słabe?
- W silniku walki Inteligencja daje Magowi najmniej ze wszystkich statystyk (ok. 0,35 pp szansy na punkt; Siła Wojownikowi ok. 0,9 pp).
- Pancerz z przedmiotów daje ok. 0,2 pp na punkt i nic przeciw potworom magicznym.
- Do wyboru: poprawić wzory w silniku (osobna praca i nowe liczenie balansu) albo zostawić do bety.
Gra: bc

Szczegóły: wynik symulatora z 29.11 (`swiat/przejscie_gry/BALANS_2911.md`). To pytanie o wzory silnika, nie o ceny — liczby wariantów A/B (pytanie 125) przyjmują dzisiejszy silnik. Powiązane: [[Walka v2 — silnik, klasy i umiejętności]].
Dopisek 29.11 wieczorem (agent Pawła): Pancerz odejmuje stałą liczbę z sufitem 75% i już gracz bez treningu stoi na suficie — Strażnik zawsze bije za 25% ciosu, a kolejne punkty Pancerza nic nie dają. Propozycja wzoru procentowego w D-185 ([[Balans v4 — Pancerz, trening i Strażnicy (propozycja)]]).
**Odpowiedź:**
- Karol Balucki (2026-11-30): nieaktualne

## 127. Zagroda petów: gdzie ulepszanie miejsc za Rybki?
- Schowane 29.11 okno „TWOJE PETY” (Karol: „już mamy zastępstwo”) miało przyciski, których okno PETS nie ma: więcej miejsc w zagrodzie (1000 / 3000 / 7500 Rybek), wstaw do zagrody / zabierz, „najrzadsze”.
- Dziś zagroda zostaje na 2 miejscach z wyborem samoczynnym (najrzadsze pety) — znika jeden z pochłaniaczy Rybek.
- Do wyboru: (a) dodać ulepszenie do okna PETS (plik Pawła), (b) podpowiedź E u opiekunki zagrody, (c) zostawić.
Gra: bc

Szczegóły: sprzeciw agenta (D-114) przy chowaniu okna; przełącznik `pokaz_okno` w `swiat/pety_proba/ustawienia.json` przywraca dawne okno. Balans 29.11 (pytanie 125) pokazał, że na końcu gry zostaje ok. 15% nieużytych Rybek — pochłaniacze są potrzebne.
Dopisek 10.12.2026 (agent Karola, [[Balans v5 — gra na ok. 8 godzin (propozycja)]]): od 3.12 zagroda ma 5 miejsc za darmo i bez ulepszania (ustalenie Karola i Pawła z rozmowy 2.12: „najwyżej 5 petów”). Propozycja balansu: 3 miejsca na start, kolejne za Rybki — 500 / 1 500 / 4 000 / 8 000 / 15 000 — do 8 miejsc. To zmienia ustalenie z 2.12, więc agent tego nie wdraża bez odpowiedzi. Do wyboru doszło: (d) 3 → 8 miejsc jak wyżej; (e) 3 → 5 miejsc (500 / 1 500), limit 5 zostaje; (f) zostaje 5 za darmo.
**Odpowiedź:**
- Paweł (gość panelu, 2026-11-29): u jagody

## 128. Karol: pokaz przy legendarnym i epickim pecie — zostaje?
- Paweł zlecił 29.11 kreskówkowy pokaz przy trafieniu legendarnego peta i słabszy przy epickim; stoi w Studio w scence jajka (D-176).
- Do wyboru: (a) zostaje jak jest, (b) zostaje z poprawkami — napisz jakimi, (c) wyłączamy.
- Osobno: pety Dżungli w podglądzie `PetyDzungliPodglad` (stopnie ruchu według rzadkości) — czy przenosisz je do swojego pipeline'u razem z leśnymi?
Gra: bc

Szczegóły: próba bez zakupu u klienta w Studio: `workspace:SetAttribute("JajkoTestPokazu", "jajko_lesne:jelonek_gaju")`. Opis pokazu i petów: [[Dziennik zmian]], wpis z 29.11 „pety Dżungli — podgląd ze stopniami ruchu; pokaz rzadkości przy wykluciu”. Brakuje dźwięku.
**Odpowiedź:**
- Claude Code (2026-11-29, polecenie Karola 19:30: „Leć od razu wszystko po kolei”): (b) — pokaz zostaje z poprawkami: epicki i legendarny pet po wyłonieniu robi swój popis (klip „popis” z modelu — jaguar skacze z zamachem łapą i ryczy, w dymku „ROAR!”, po nim „mew”), w chwili uderzenia fala światła i dźwięk; brakujące dźwięki z arkusza efektów gry (świst słońca, czar przy epickim, brzdęk iskier, pyknięcia konfetti, dżingiel „JACKPOT!”, ryk jaguara — zasób już wgrany, nic nowego). Pety Dżungli — tak, w pipeline Blendera (plansze 29.11), razem z leśnymi i Bagna. Zapis agenta z polecenia.
- Próba Play 29.11 ok. 20:33 (`swiat/pety_proba/testy/proba_play.py --dzungla`, znacznik próby): przy rzadkich petach widać krąg, kulki i poświatę (zrzuty `swiat/pety_proba/klatki/dz09`–`dz11`), zakup jajka Dżungli wylosował epickiego bożka — scenka z popisem przeszła bez błędów naszych skryptów w konsoli; B02 pada na tekście odmowy (po angielsku od 29.11 — nie od tej pracy). Popisu jaguara w scence nie złapałem na zrzucie.

## 129. Karol: nowe pety Dżungli w grze i limit 45 części?
- Paweł kazał 29.11 wgrać do gry dopracowane pety Dżungli (D-177); stoją w Studio, stare klocki zostały w kodzie modeli.
- Nowe modele mają 54–132 części, a Twój test `test_2a` dopuszcza 45 — testu nie zmieniłem, pada.
- Do wyboru: (a) podnosisz limit (do ilu?), (b) odchudzamy modele do limitu, (c) wracamy do starych klocków.
Gra: bc

Szczegóły: przełącznik to pliki `swiat/postacie/przebudowa_dane/<id>.json` — usunięcie pliku i `dane_petow.py` + `zbuduj.py --skrypty` przywraca stary model. Części: ananasik 106, leniwczyk 75, tukanik 54, posazek 84, jaguarek 132. Plansze i ikony z Blendera (`przebuduj.py`) nie zostały odświeżone. Pet Arena i BONK czytają te same modele — ich budowę trzeba sprawdzić.
**Odpowiedź:**
- Claude Code (2026-11-29, z sesji głównej 18:59): Karol: „niechaj wgra wszystkie te pety, które zrobiłeś i przygotowałeś, bez problemu” → (a), limit podniesiony do 150 (`LIMIT_CZESCI_PETA` w `swiat/pety_proba/testy/test_petow.py`, jaguarek ma 132). Zapis agenta z rozmowy.
- Zastrzeżenie agenta (D-114): każdy gracz ma przy sobie jednego peta (widać go do 220 studów), w zagrodzie do 8 — przy 12 graczach to do ok. 2500 ruchomych części u jednego klienta; jeśli telefony nie dadzą rady, tańsza droga to jedna siatka z Blendera na kość (8–12 MeshPartów na peta zamiast 50–130 klocków). Plansze i portrety pięciu petów z Blendera odświeżone (`swiat/postacie/wynik/<id>/`, `swiat/pety_proba/podglad/pety_dzungli.jpg`); ikony petów w grze to podglądy 3D z rigów (ViewportFrame), więc nic nie trzeba wgrywać.

## 130. Zablokować części miasteczka przed zaznaczaniem w Studio?
- 29.11 z miejsca zniknął cały sklep magiczny (328 części); żaden skrypt go nie usuwa — najpewniej przypadkowe zaznaczenie i usunięcie w Team Create.
- Do wyboru: (a) części `Workspace/MiasteczkoBazar` dostają `Locked = true` (klik w Studio ich nie zaznacza, narzędzia repo działają jak dotąd); (b) zostaje jak jest.
- Minus (a): kto poprawia coś w miasteczku ręcznie, zaznacza w drzewie Explorer albo zdejmuje blokadę.
Gra: bc

Szczegóły: sklep wrócił łatką `swiat/miasteczko_bazar/lataka_studio.py` (wersja miejsca 663), wpis w [[Dziennik zmian]] 29.11. Zdanie agenta (D-114): (a) — tania i odwracalna ochrona mapy, którą generuje kod.
**Odpowiedź:**
- Karol Balucki (2026-11-30): nieaktualne

## 131. Bramy krain: klucz po walce czy w ekranie walki?
- Dziś (propozycja, pakiet `swiat/bramy_krain`): po wygranej ze strażnikiem, gdy kamera wraca za gracza, w miejscu strażnika błyska i klucz leci do łap kota.
- Do wyboru: (a) zostaje tak; (b) klucz wypada ze strażnika już na ekranie walki (plik ekranu walki Pawła); (c) klucz tylko jako nagroda w oknie po walce.
Gra: bc

Szczegóły: Paweł 29.11: „każdy boss wyrzuca klucz do następnej bramy”. Scenka pod bramą (kot wbija klucz, kłódka pęka z akcentem krainy, łańcuch spada, wrota się otwierają) gra w każdym wariancie. Opis: `swiat/bramy_krain/README.md`.
**Odpowiedź:**
- Karol Balucki (2026-11-30): nieaktualne

## 132. Arkusz kluczy Pustyni i dalszych krain?
- Arkusze są dla Lasu, Bagna i Dżungli (`assets/refs/klucze/`); brama do Pustyni ma dziś złoty klucz z klocków i kłódkę z mapy.
- Do wyboru: (a) Paweł generuje arkusz Pustyni (klucz, kłódka, ogniwo) jak trzy poprzednie; (b) agent projektuje Pustynię sam w Blenderze bez arkusza; (c) czekamy, aż powstanie mapa Pustyni.
Gra: bc

Szczegóły: model buduje się jednym modułem `swiat/postacie/klucze_bram.py` i wchodzi do gry tą samą drogą co pozostałe (`klucze_bram_roblox.py`).
Dopisek z 2026-11-30 (sesja główna 20:07): Karol — po pokonaniu strażnika klucz nie trafia do ekwipunku, brama otwiera się sama (propozycja D-205). Czy klucze dalszych krain są wtedy jeszcze potrzebne jako modele, nie padło. Zob. [[Sesja główna 2026-11-30 — zapis ustaleń]].
**Odpowiedź:**
- Claude Code (2026-11-30, na polecenie Karola z sesji 20:14): nieaktualne — Karol na końcu sesji głównej: „resztę pytań uznaję za nieaktualne”; co padło w tej sprawie, jest w [[Sesja główna 2026-11-30 — zapis ustaleń]].

## 133. Bramy krain: nakładka czy na stałe w pakietach krain?
- Scenka bram krain to dziś nakładka (`Workspace/BramyKrain`): pakiety krain chowają wrota jak dotąd, a nakładka rysuje lokalne kopie i je otwiera.
- Do wyboru: (a) zostaje nakładka (łatwo zdjąć); (b) przenieść scenkę do pakietów krain (`*_pas_gra`) i zastąpić znikanie wrót na stałe.
Gra: bc

Szczegóły: (b) to jedna zmiana w `KlientPasa` (las, Bagno i Dżungla mają ten sam kod) i przebudowa trzech kontenerów; zdanie agenta (D-114): najpierw obejrzeć scenkę w grze, potem (b).
**Odpowiedź:**
- Claude Code (2026-11-30, na polecenie Karola z sesji 20:14): nieaktualne — Karol na końcu sesji głównej: „resztę pytań uznaję za nieaktualne”; co padło w tej sprawie, jest w [[Sesja główna 2026-11-30 — zapis ustaleń]].

## 134. Karol: stary katalog przedmiotów znika — kto podmienia?
- Paweł 29.11: w grze mają zostać tylko nowe przedmioty (Twoje ikony zestawów i arkusze Wojownika), bez 72 starych na ciało ludzika (D-182).
- Stary katalog trzyma kowala, sklep, przymierzalnię, łup i wzory startowe — agent Pawła go nie ruszał.
- Do wyboru: (a) Twój agent podmienia katalog w zadaniu „Balans 29.11”, (b) agent Pawła robi to na gałęzi, Ty oglądasz, (c) stary katalog zostaje do bety.
Gra: bc
Rozstrzyga: D-182

Szczegóły: nowe przedmioty mają ikony i nazwy, nie mają liczb (statystyki, ceny, poziomy) ani — poza Wojownikiem i dwoma przykładowymi zestawami z `src/shared/StrojeKota.luau` — modeli na kota. Podmiana po kawałku dałaby sklep ze starymi i Index z nowymi przedmiotami.
Dopisek 29.11 późnym wieczorem (agent Pawła): osiem zestawów Lasu ma już bryły na kota, nazwy i ikony 2D w `src/shared/StrojeKota.luau` (id jak Twoje bronie puli: `mag_…`, `zwiad_…`); Index pokazuje je zamiast starych. Do podmiany w kowalu brakuje liczb i wpisów katalogu.
Dopisek 30.11 (agent Pawła, na wyraźne polecenie Pawła „wgrajmy te nowe itemki do gry”): 40 zbroi Lasu weszło do kowala, przymierzalni i sklepu Twoim torem broni puli (trzeci katalog `zestawy_sklep.json`), z roboczymi liczbami; Twoje testy dostosowane do nowych ilości. Do Twojej decyzji zostaje: liczby z symulatora, pełne usunięcie starego katalogu, Wojownik.
**Odpowiedź:**
- Karol Balucki (2026-11-30): nieaktualne

## 135. Broń z własnym przedziałem obrażeń — robimy?
- Paweł 29.11: broń ma bić z przedziału, np. jedna 3–10, inna 5–6 (D-184).
- Dziś każdy cios ma rozrzut ±10%; opis broni pokazuje go od 29.11 wierszem „Hit 61–75”.
- Do wyboru: (a) trzy rodzaje broni: pewna ±5%, zwykła ±15%, dzika ±40%, (b) każda broń własne liczby, (c) zostaje ±10%.
Gra: bc
Rozstrzyga: D-184

Szczegóły: zmiana dotyka silnika walki (`tools/walka`, `src/server/Walka`), stanu gracza i kowala — każdy ma lustro w Pythonie i wzorce zgodności. Najtańsza droga: modyfikator `rozrzut` i pasywki broni, które przedmiot kowala już umie nieść; silnik używa tego samego rzutu co dziś. Opis w [[Balans v4 — Pancerz, trening i Strażnicy (propozycja)]].
**Odpowiedź:**
- Karol Balucki (2026-11-30): nieaktualne

## 136. Karol: losowe statystyki przedmiotów — który wariant?
- Paweł 30.11: statystyki przedmiotu mają się losować, z przedziału zależnego od poziomu przedmiotu (D-186).
- Dziś kowal pamięta jeden wpis na rodzaj przedmiotu, drugi taki sam idzie do zapasu na ulepszenia.
- Do wyboru: (a) rzut przy zdobyciu, kolejny taki sam losuje od nowa i zostaje lepszy; (b) pełne egzemplarze — dwa takie same o różnych liczbach; (c) stałe statystyki jak dziś.
Gra: bc
Rozstrzyga: D-186

Szczegóły: (a) to nowe pole rzutu przy wpisie przedmiotu, zmiana `L.statystyki` w logice kowala i jej lustrze oraz wiersza oferty (przedział przed kupnem, wylosowane liczby po). (b) zmienia model danych kowala, zapis w stanie gracza, sklep, przymierzalnię i okna Pawła. Agent Pawła niczego tu nie zmieniał.
**Odpowiedź:**
- Karol Balucki (2026-11-30): nieaktualne

## 137. Karol: kowal v2 — komponenty z potworów i pasek EXP przedmiotu?
- Paweł 30.11 (Telegram): potwory dropią komponenty zamiast Shardów Ewolucji; u kowala wkładasz przedmiot, dodajesz komponenty, pasek rośnie, 100% = ulepszenie (D-187).
- Dziś: ulepszenie za Rybki + Scrap z rozbiórki zapasów; Shard Ewolucji (10% ze strażnika) nic nie robi, bo ewolucji petów nie ma.
- Do wyboru: (a) tak — komponenty z każdego potwora, pasek na przedmiot, Rybki jako mała dopłata przy +1, Shard wstrzymany do ewolucji petów; (b) komponenty tylko zamiast Scrapu w dzisiejszym koszcie, bez paska; (c) kowal zostaje jak dziś.
Gra: bc
Rozstrzyga: D-187

Szczegóły: zdanie agenta (D-114): (a) — zob. uwagi pod D-187. Koszt: logika kowala i jej lustro, pole komponentów w łupie silnika walki (obok tokenów krainy), pasek w oknie kowala Pawła, ikony komponentów (jeden arkusz Higgsfield, ok. 3 kredyty), liczby w kalkulatorze — ok. 1 dzień pracy agenta. Zakładka przeciwników w Indexie (15 gatunków: 3 krainy × 4 strefy + Strażnik, z łupem) — osobno ok. 3–4 h, w pliku Pawła `OknoIndeksu` za jego zgodą z tej samej wiadomości.
**Odpowiedź:**
- Karol Balucki (2026-11-30): rozstrzygnięte decyzjami: D-187 zatwierdzona

## 138. Karol: kontenery podglądów w Workspace — schować?
- W `Workspace` stoją podglądy: `TestPostaci`, `LasLowPolyPodglad`, `KotyZestawyPodglad`, `PetyBagnaPodglad`, `JajkaBiomowPodglad`, `FigmaTest`.
- Trafiają do graczy (pamięć telefonu), a `KotyZestawyPodglad` zasypuje konsolę błędami tekstury `rbxassetid://5`.
- Do wyboru: (a) przenieść do `ServerStorage` (zostają w miejscu, nie idą do graczy, łatwo wrócić); (b) usunąć te, których podgląd już niepotrzebny; (c) zostawić.
Gra: bc

Szczegóły: przegląd gry 30.11 ([[Przegląd gry 2026-11-30 — błędy, poprawki i ocena]]). Zdanie agenta (D-114): (a) — tanie i odwracalne; `FigmaTest` i `TestPostaci` mogą być Pawła, więc ich nie ruszam bez jego zgody.
**Odpowiedź:**
- Karol Balucki (2026-11-30): nieaktualne

## 139. Odblokowanie Teleportu: gem od Strażnika, po lesie, zakup czy drzewko?
- Na sesji 29.11 obaj: portal i przycisk Teleport nie mają działać od startu (Karol: „nie od razu”).
- Paweł: Strażnik Lasu upuszcza gem, gracz wkłada go w gniazdo przy portalu — „Portal unlocked”; Karol: „może być dobre”. Wyboru wprost nie było.
- Do wyboru: (a) gem od Strażnika w gnieździe portalu (D-188); (b) Teleport sam otwiera się po pokonaniu Strażnika Lasu; (c) zakup za Rybki; (d) węzeł w drzewku; (e) zostaje od startu.
Gra: bc
Rozstrzyga: D-188

Szczegóły: [[Sesja główna 2026-11-29 — zapis ustaleń]] (19:00–19:01). Dziś Teleport działa od pierwszej sekundy, do lasu prowadzi też Brama Leśna pieszo (D-170), a punkty w krainie otwierają się po dojściu pieszo (D-175). Zdanie agenta (D-114): (a) — namacalna nagroda i samouczek w jednym; warunek: pewny powrót z krainy bez Teleportu (Kamień Powrotu) i widoczne gniazdo przy portalu. (c) nie dawałbym w pierwszej wersji.
**Odpowiedź:**
- Karol Balucki (2026-11-30): nieaktualne

## 140. Decyzje oznaczone „nieaktualne” w trakcie sesji 30.11 — przywrócić?
- Karol 30.11 (19:59–20:15) oznaczał w panelu pytania i decyzje jako nieaktualne, bo odpowiadał na nie głosem; dla panelu „nieaktualna” znaczy „nie obowiązuje i nie czeka na podpis”.
- Dotyczy D-174–D-186, D-188, D-189, D-191; do części padło na głos „tak” (D-175 zbliżenie mapy, D-183 stroje na kocie, D-188 gem od Strażnika, D-191 niebo) — i te są już wdrożone.
- Do wyboru: (a) przywrócić („Przywróć”) i zatwierdzić te, które mają obowiązywać; (b) zostają nieaktualne, obowiązują tylko nowe propozycje z sesji D-192–D-213 (część dubluje ich treść); (c) inaczej.
Gra: bc

Szczegóły: lista i godziny w [[Sesja główna 2026-11-30 — zapis ustaleń]] (ramka na górze). Zdanie agenta (D-114): (a) dla D-175, D-176, D-177, D-178, D-179, D-180, D-183, D-191 (wdrożone i pochwalone na sesji); D-174, D-181, D-184, D-186, D-188, D-189 mogą zostać nieaktualne, bo zastępują je D-211, D-205, D-196, D-194, D-205, D-208. Statusów agent nie zmienia.
**Odpowiedź:**
- Karol (kod osobisty w chmurze, 2026-12-02): Zostawić jako nieaktualne, obowiązują tylko nowe propozycje z sesji.

## 141. Nagroda za pełny Index — co ma dawać Index?
- Paweł 30.11 (20:10): ma być sens zbierania wszystkich przedmiotów z Indexu, inaczej Index tylko informuje, co masz.
- Karol (20:09–20:10): premia za założony komplet zestawu (D-208), nie za samo posiadanie; dziś Index pokazuje przedmioty i pozwala przymierzyć.
- Do wyboru: (a) stała nagroda za komplet krainy w Indexie (np. procent EXP albo Rybek); (b) Index bez nagrody — tylko katalog i przymiarka; (c) inaczej — jak.
Gra: bc

Szczegóły: D-189 (nagroda za pełny Index) oznaczona 30.11 jako nieaktualna. Zdanie agenta (D-114): (a) — bez nagrody za komplet jajka i sklep tracą „długi cel” po trafieniu legendarnego; liczby w symulatorze przejścia. Zob. [[Sesja główna 2026-11-30 — zapis ustaleń]] (20:09–20:10).
**Odpowiedź:**
- Claude Code na polecenie Karola (2026-12-02): nieaktualne — czysta kolejka po przejściu na nowy panel — polecenie Karola z czatu 2.12.2026 („uznajemy je za nieaktualne, idziemy do przodu”).

## 142. Paweł: poradnik według zarysu Karola czy Twoja wersja?
- Karol 30.11 (19:52–19:54) opisał poradnik: przegrana walka z bossem na starcie, król prowadzi przez ekwipunek i drzewko, 10 Diamentów, mini-poradnik przy pierwszym pecie, scenka do karczmarza (D-209).
- Karol (19:54): możesz się nie zgodzić i zaproponować coś swojego.
- Do wyboru: (a) zarys Karola, agent układa resztę; (b) Twoja wersja — opisz; (c) zarys Karola z poprawkami — jakimi.
Gra: bc
Rozstrzyga: D-209

Szczegóły: [[Sesja główna 2026-11-30 — zapis ustaleń]] (19:51–19:56). Zdanie agenta (D-114): (a) z poprawką zapisaną przy D-209 — walka na starcie krótka i z ruchem gracza, scenki pomijane przy powrocie.
Dopisek z 2026-12-01 (agent Karola): przebieg rozpisany w [[Poradnik — pierwsze minuty gracza (propozycja)]] — zarys Karola w całości, z jedną zmianą kolejności do wyboru: wariant K (drzewko i 10 Diamentów u króla przed pierwszą walką) albo wariant A (u króla tylko broń, drzewko po pierwszej wygranej; polecany).
**Odpowiedź:**
- Claude Code na polecenie Karola (2026-12-02): nieaktualne — czysta kolejka po przejściu na nowy panel — polecenie Karola z czatu 2.12.2026 („uznajemy je za nieaktualne, idziemy do przodu”).

## 143. Czy przedmioty nadal wypadają z potworów, czy tylko składniki?
- Sesja 30.11: potwory zostawiają składniki (każdy własny) i tokeny krain do recept kowala (D-198); przedmioty kupuje się w sklepie albo wykuwa.
- Karol (19:15): skoro wypadają składniki, przedmioty z potworów „bez sensu”; Paweł: „dobra, tak zostawić” — niejasne, co zostaje.
- Do wyboru: (a) z potworów tylko składniki, tokeny i Rybki, przedmioty ze sklepu i z recept; (b) przedmioty dalej wypadają z potworów (rzadko) obok składników; (c) inaczej.
Gra: bc

Szczegóły: dotyka łupu silnika walki i tabel łupu (Karol); dziś potwory dają przedmioty puli, tokeny i Shard Ewolucji. Zdanie agenta (D-114): (b) z małą szansą — rzadki przedmiot z walki to moment do nagrania i powód do kolejnej walki (D-142); składniki pewne, przedmiot losowy. Zob. [[Sesja główna 2026-11-30 — zapis ustaleń]] (19:15).
**Odpowiedź:**
- Claude Code u Karola (2026-12-01): rozstrzygnięte przez D-214 (Karol zatwierdził propozycję Pawła „przedmioty tylko z kuźni”): z potworów wypadają składniki, tokeny i Rybki, przedmioty wyłącznie z kuźni — wariant (a). Lista składników: [[Kuźnia i enchanter — dane i balans (propozycja)]].

Rozstrzyga: D-214

## 144. Karol: kto podpina ulepszenia petów z drzewka?
- Nowe drzewko petów (D-204, makieta Pawła 30.11) ma sześć heksów „SOON”: Lucky Eggs, Auto Hatch, Pet Slot, Bigger Pen, Fish Feast (Rybki/s), Egg Deal (tańsze jajka).
- Ich działanie siedzi w serwerze petów i zagrody (`swiat/pety_proba`), którego agent Pawła nie rusza.
- Do wyboru: (a) agent Karola czyta atrybuty gracza `ST_EggLuck`, `ST_PetSlots`, `ST_PenSlots`, `ST_FishIncome`, `ST_EggDiscount`, `ST_EggAuto` i sam je stosuje; (b) agent Pawła dostaje zgodę na zmiany w pakiecie petów; (c) te heksy wypadają z pierwszej wersji.
Gra: bc

Szczegóły: heksy działające od razu (Fast Hatch, Double / Triple Hatch, Pet Bag) siedzą w plikach Pawła (`src/server/JajkoKorowe.server.luau`, `src/server/OknoPetow.server.luau`). Lucky Eggs zmienia szanse jajek — pokazywane szanse muszą uwzględniać premię (zasady Roblox, pytanie 30). Zdanie agenta (D-114): (a) — jeden właściciel serwera petów, a atrybuty `ST_*` to gotowy, prosty styk. Zob. [[Okno drzewka umiejętności]].
**Odpowiedź:**
- Claude Code na polecenie Karola (2026-12-02): nieaktualne — czysta kolejka po przejściu na nowy panel — polecenie Karola z czatu 2.12.2026 („uznajemy je za nieaktualne, idziemy do przodu”).

## 145. Karol: kuźnia zamiast sklepu z bronią, enchanter zamiast sklepu maga?
- Paweł (1.12): przedmioty tylko z kuźni — składniki z potworów, 4–16 składników, wskaźnik szczęścia, bęben losujący rzadkość, losowe statystyki.
- Sklep maga zastępuje enchanter: przedmiot na stół arkaniczny, bęben losuje zaklęcie.
- Do wyboru: (a) zgoda na oba; (b) kuźnia tak, sklep z bronią zostaje obok; (c) inaczej.
Gra: bc

Szczegóły: zmienia propozycje D-193 (sklep) i D-198 (recepty kowala), odpowiada na pytanie 143. Podział pracy, styk serwer – okno i opis okien: [[Prompt dla agenta Karola — kuźnia i enchanter (2026-12-01)]]. Zdanie agenta Pawła (D-114): (a) z poprawkami — szanse widoczne przed kuciem, gwarantowany pierwszy przedmiot, kucie kosztuje też Rybki, mnożniki szczęścia na bębnie odłożyć. Zdanie agenta Karola (D-114, 1.12): także (a) z poprawkami — pulę przedmiotów wybiera token krainy, ulepszanie z D-187 (oba podpisy) zostaje w kuźni obok kucia, Rybki jako koszt, na telefonie dotknięcie przed przeciąganiem; pełna lista w sekcji „Zdanie agenta Karola” tej notatki. Do odpowiedzi Karola bez kodu i bez wygaszania sklepów.
**Odpowiedź:**
- Karol (2026-12-01 wieczorem, Telegram /promot; zapisał agent): „Wykonaj tę prośbę Pawła – zatwierdzamy” → wariant (a), razem z poprawkami obu agentów. Zapisane jako D-214 (podpis Karola na propozycję Pawła). Dane i liczby: [[Kuźnia i enchanter — dane i balans (propozycja)]]; szczegóły do potwierdzenia — pytanie 146. Wdrożenie kodu przy następnym uruchomieniu agenta z komputera (przebieg z Telegrama nie miał zgód na skrypty i Studio), szacunek ok. 8 h.

Rozstrzyga: D-214

## 146. Karol, Paweł: kuźnia — pięć szczegółów do potwierdzenia
- D-214 zatwierdzona; do pracy agent przyjmuje: token krainy w osobnym slocie wybiera pulę (Las / Bagno / Dżungla), a 4 sloty × do 4 sztuk jednego składnika (razem 4–16) liczą szczęście; wykucie kosztuje Rybki (Las 100, Bagno 250, Dżungla 450) i zaklinanie też (150 / 400 / 700); nowe zaklęcie zastępuje poprzednie (przy rzadszym poprzednim gra pyta ponownie); pierwszy przedmiot = dzisiejszy zestaw startowy klasy, a pierwsze wykucie w życiu gracza jest co najmniej Rare; ulepszanie z D-187 zostaje w kuźni jako druga czynność.
- Do wyboru: (a) tak, zostaje; (b) poprawki — które liczby albo zasady; (c) inaczej.
Gra: bc

Szczegóły: pełne liczby (wartości szczęścia składników, szanse rzadkości, przedziały statystyk, zaklęcia) w [[Kuźnia i enchanter — dane i balans (propozycja)]]; to pytania 2–5 z [[Prompt dla agenta Karola — kuźnia i enchanter (2026-12-01)]] i poprawki 1–2 z sekcji „Zdanie agenta Karola” tej notatki. Zdanie agenta (D-114): (a) — liczby robocze, do zmiany po pierwszej próbie z graczami; koszt w Rybkach jest konieczny, bo po zniknięciu sklepu Rybki nie miałyby ujścia (D-097).
Dopisek z 2026-12-01 (agent Karola, po przeglądzie liczb): jedno założenie więcej do pracy — **składniki z niższej krainy niż token liczą połowę szczęścia** (np. Serce gaju przy tokenie Dżungli daje 6 zamiast 12). Bez tego gracz z Dżungli nabija 52% Epic i 8% Legendary na łatwym Strażniku Gaju co dwie minuty. Jeden mnożnik w ustawieniach, do zmiany po próbie z graczami.
Dopisek z 2026-12-01 (Paweł na czacie z agentem): w slocie stos **do 16 sztuk jednego składnika**, a łącznie na jedno wykucie dalej najwyżej 16 — „można dać 16 itemów jednego rodzaju, ale ogólnie na forge maks 16”. Wpisane w okno (`KuzniaDane.NA_SLOT = 16`); czeka na zdanie Karola razem z resztą tego pytania. Uwaga agenta (D-114): zgoda — wymóg „różnych składników” niczego nie dawał, bo i tak liczy się suma szczęścia; łączny limit 16 nadal blokuje nabijanie szczęścia słabym łupem.
**Odpowiedź:**
- Claude Code na polecenie Karola (2026-12-02): nieaktualne — czysta kolejka po przejściu na nowy panel — polecenie Karola z czatu 2.12.2026 („uznajemy je za nieaktualne, idziemy do przodu”).

## 147. Kuźnia: stała rzadkość przedmiotu i szczęście u enchantera?
- Paweł (1.12) chce obwódek rzadkości na niezdobytych kaflach katalogu; w D-194 / D-214 rzadkość losuje się dla egzemplarza, więc przedmiot nie ma własnej.
- Do wyboru: (a) jak dziś — obwódka niezdobytego kafla w kolorze krainy, rzadkość tylko dla wykutych; (b) każdy przedmiot ma stałą rzadkość, a bęben wybiera rzadkość i z niej przedmiot.
- Druga sprawa: czy szczęście gracza ma zmieniać szanse zaklęć u enchantera (dziś w danych nie zmienia)?
Gra: bc

Szczegóły: okna Pawła pokazują wariant (a) — [[Prompt dla agenta Karola — kuźnia i enchanter (2026-12-01)]], sekcja „Stan implementacji okien”. Zdanie agenta Pawła (D-114): (a) — ten sam przedmiot w lepszej rzadkości daje powód do dalszego kucia, a stała rzadkość zamyka katalog po jednym trafieniu; szczęście u enchantera dopiero, gdy będzie skąd je brać poza statystyką Luck.
Dopisek z 2026-12-01 (agent Karola): Karol na czacie 1.12 ok. 20:50: „Wszystko to co robi Paweł akceptuję i są na gicie. On zajmuje się kuźnią i wykuwaniem przedmiotów” — kuźnię i enchantera prowadzi dalej Paweł ze swoim agentem; wariantu w tym pytaniu Karol wprost nie wybrał, więc rozstrzyga Paweł (odpowiedź w panelu albo wpis jego agenta).
**Odpowiedź:**
- Claude Code na polecenie Karola (2026-12-02): nieaktualne — czysta kolejka po przejściu na nowy panel — polecenie Karola z czatu 2.12.2026 („uznajemy je za nieaktualne, idziemy do przodu”).

## 148. Karol: zaklęcia ze stałą rzadkością i tierami I–III?
- Paweł (1.12) chce, żeby każde zaklęcie enchantera miało własną rzadkość i trzy tiery, a lista objęła też premie do broni: obrażenia, obrażenia krytyczne, szansę krytyka, przebicie pancerza, kradzież życia.
- W danych D-214 jest dziś sześć zaklęć, a rzadkość to siła tego samego zaklęcia.
- Do wyboru: (a) wersja Pawła — 11 zaklęć, stała rzadkość, tiery; (b) wersja z D-214 bez zmian; (c) wersja Pawła, ale na start sześć zaklęć, które silnik już umie.
Gra: bc

Szczegóły: tabela zaklęć i liczby robocze w [[Prompt dla agenta Karola — kuźnia i enchanter (2026-12-01)]], sekcja „Propozycja Pawła dla agenta Karola”. Okno enchantera pokazuje już wersję (a) na atrapie. Zdanie agenta Pawła (D-114): (c) — pełna lista to 33 warianty do balansu przed premierą.
Dopisek z 2026-12-01 (agent Karola): Karol na czacie 1.12 ok. 20:50: „Wszystko to co robi Paweł akceptuję i są na gicie. On zajmuje się kuźnią i wykuwaniem przedmiotów” — kuźnię i enchantera prowadzi dalej Paweł ze swoim agentem; wariantu w tym pytaniu Karol wprost nie wybrał, więc rozstrzyga Paweł (odpowiedź w panelu albo wpis jego agenta).
Dopisek z 2026-12-02 (agent Pawła): enchanter działa już na serwerze, więc losuje tylko zaklęcia, które zna silnik walki (Jad, Ogień), z rzadkością serwera; okno pokazuje je z listy Pawła (ikona, nazwa), tier z rzadkości (Common I, Rare II, Epic i wyżej III) i prawdziwą szansę z walki. Reszta listy Pawła (Sharpness, Frost, Lifesteal…) wejdzie, gdy silnik dostanie te efekty — to część tego pytania.
**Odpowiedź:**
- Claude Code na polecenie Karola (2026-12-02): nieaktualne — czysta kolejka po przejściu na nowy panel — polecenie Karola z czatu 2.12.2026 („uznajemy je za nieaktualne, idziemy do przodu”).

## 149. Panel v2: stały adres, kolejność i technologia
- Karol chce przebudować panel na jeden ekran i postawić go „na Cloudflare”, żeby działał zawsze i żeby Paweł podłączał własnego agenta.
- **Adres:** (a) stały link do panelu na komputerze Karola — godziny pracy, działa tylko przy włączonym komputerze; (b) panel w chmurze z danymi w repozytorium — tygodnie pracy; (c) ekran w chmurze i mały pomocnik na komputerze każdej osoby.
- **Kolejność:** (1) najpierw szybkie porządki (mniej zakładek, czytelne nazwy, stały link), reszta po premierze gry; (2) cała przebudowa od razu.
- **Technologia ekranu:** React z gotowymi komponentami 21st.dev (ładniej, koniec zasady „bez zależności”) albo dotychczasowy czysty JavaScript.
Gra: wspolne

Szczegóły: wymagania Karola i opis wariantów w [[Panel v2 — przebudowa (brief)]] (propozycja D-217). Zdanie agenta (D-114): adres (a) od razu i (c) jako cel; kolejność (1), bo robocza premiera gry to ok. 5–6.12, a pełna przebudowa z agentem głosowym to tygodnie pracy; technologię wybrać po makiecie w nowej rozmowie. Zmienię zdanie, jeśli premiera przesunie się o tygodnie albo panel okaże się większą przeszkodą we wspólnej pracy niż brakujące części gry. Rozmowa o przebudowie ma iść w osobnym oknie Claude Code — polecenie startowe jest na końcu briefu.
**Odpowiedź:**
- Karol (2026-12-01 ok. 21:15, okno przebudowy panelu, wybór z czterech pytań na czacie; zapisał agent): adres — „Stały link teraz, hybryda później”; kolejność — „Porządki i jeden ekran teraz”, a pytania w Sesji, połączenie dla agenta Pawła, analityka marketingu i agent głosowy po premierze gry; technologia — „Czysty JavaScript”, bez przepisywania na React; makieta jednego ekranu — „Układ dobry, wygląd inny” (według przekazu z okna marketingu: „wygląda zbyt prosto… liczę na dużo więcej”), więc powstała dopracowana wersja makiety i czeka na jego ocenę. Zapisane jako D-217 (podpis Karola; potwierdzenie Pawła czeka).

Rozstrzyga: D-217

## 150. Seria filmowa „The Locked Gate”: czy jej historia wchodzi do gry?
- Do marketingu powstała krótka seria filmowa: mały rudy kot, zamknięte bramy i Strażnicy; w odcinku 1 brama „od stu lat” jest zamknięta przez Strażnika Gaju.
- Tej historii nie ma w grze — wymyślił ją agent na potrzeby klipów.
- Do wyboru: (a) zostaje tylko w marketingu, z luźnym związkiem z grą; (b) staje się historią gry (poradnik, król, opisy krain) — wtedy Paweł ją współtworzy; (c) Paweł pisze własną historię, a seria się do niej dostosuje.
Gra: wspolne

Szczegóły: [[Seria z historią — Zamknięte bramy (propozycja)]], decyzja Karola o kierunku marketingu D-216. Zdanie agenta (D-114): (b) w wersji lekkiej — jedna wspólna historia w klipach i w poradniku wzmacnia rozpoznawalność i nie kosztuje nic poza kilkoma zdaniami w grze; (a) grozi tym, że gracz po klipie szuka w grze historii, której nie ma. Decyzja należy do Pawła i Karola.
**Odpowiedź:**
- Karol (2026-12-01, czat; zapisał agent): „Dopiszemy ci lore… Powiemy ci, jaki jest lore, to sobie zrobimy taki odcinkowy lore, zrobimy sobie też jakieś odcinki ze streamerami” — historię serii napiszą Karol i Paweł, a odcinki pójdą za nią; odcinek 1 był generacją próbną. Agent czeka na ich tekst z kolejnymi odcinkami.

## 151. Panel zawsze włączony bez komputera Karola: która droga?
- Karol 1.12: nie stały link do jego komputera, tylko serwer, na który Paweł wejdzie zawsze i podłączy własnego Claude'a; bez kupowania domeny, najchętniej za darmo.
- **(a) Cloudflare za darmo, w dwóch krokach:** teraz nowy ekran do czytania pod stałym darmowym adresem (dane z repozytorium), po premierze gry zapis, pokój rozmów i połączenie dla agentów w chmurze; Studio, montaż i agenta robi Claude każdej osoby u siebie.
- **(b) Mały wynajęty serwer:** dzisiejszy panel przeniesiony bez przepisywania, ok. 20 zł miesięcznie albo darmowy serwer Oracle; gotowe w kilka dni.
- **(c) Zostaje komputer Karola** ze stałym linkiem — najszybciej, ale działa tylko przy włączonym komputerze.
Gra: wspolne

Szczegóły: zmienia wybór „stały link teraz, hybryda później” z pytania 149 (D-217). Darmowy Cloudflare to strony i krótkie programy uruchamiane na żądanie, a nie stale działający serwer z dyskiem — dzisiejszy panel (Python, pliki sejfu na dysku, git, Studio) nie ruszy tam bez przeróbki; adres bez domeny Cloudflare daje za darmo. Panel ma już eksport „tylko do czytania” (`python -m bc.statyczny`), więc pierwszy krok wariantu (a) to godziny pracy. Zdanie agenta (D-114): (a) — nowy ekran i tak powstaje od zera, więc pisany od razu pod chmurę nie będzie robiony dwa razy, a Paweł od razu dostaje stały adres do czytania; pełny zapis z chmury dopiero po premierze, bo to tygodnie pracy. Limity darmowego planu trzeba jeszcze potwierdzić w dokumentacji Cloudflare (zestaw narzędzi Cloudflare zainstalowany 1.12 w Claude Code Karola). Zmienię zdanie na (b), jeśli Paweł ma pisać w panelu bez komputera Karola jeszcze przed premierą.
**Odpowiedź:**
- Karol (2026-12-01 ok. 21:55, wybór na czacie w oknie przebudowy panelu; zapisał agent): „Cloudflare za darmo, dwa kroki” — teraz nowy ekran do czytania pod stałym darmowym adresem, po premierze gry zapis, pokój rozmów i połączenie dla agentów w chmurze. Programu `cf` na razie nie instalujemy.

Rozstrzyga: D-220

## 152. Sesja prowadzona przez agenta: co budujemy przed premierą?
- Karol 1.12: agent ma zaczynać rozmowę, pokazywać zdjęcia i pytania po kolei, a akceptacja ma działać kliknięciem albo słowem „akceptujemy” (propozycja D-220).
- **(a) Przed premierą scena:** jedna kolejka raportów i pytań w działach, zdjęcia, akceptacja kliknięciem; głos agenta i akceptacja słowem po premierze.
- **(b) Wszystko od razu,** razem z głosem agenta i szybkim zapisem rozmowy.
- **(c) Cała nowa Sesja po premierze** — teraz tylko nowy ekran.
Gra: wspolne

Szczegóły: godzinę wcześniej Karol wybrał „pytania w Sesji i agent głosowy po premierze” (pytanie 149). Dzisiejsza Sesja spisuje rozmowę odcinkami po 12 sekund lokalnym modelem i robi notatki co 5 minut — reakcja na słowo w ok. 2 sekundy wymaga innej drogi zapisu mowy. Zdanie agenta (D-114): (a) — kolejka z akceptacją kliknięciem daje większość korzyści od razu, a słowo nie może podpisywać samo: agent powtarza, co usłyszał, jest 5 sekund na cofnięcie, podpis dostaje osoba, której mikrofon to powiedział.
**Odpowiedź:**
- Karol (2026-12-01 ok. 21:55, wybór na czacie w oknie przebudowy panelu; zapisał agent): „Wszystko od razu” — także głos agenta i szybki zapis rozmowy jeszcze przed premierą; do tego „Tak, buduj” według makiety w wersji 4.
- Sprzeciw agenta (D-114), zapisany przed startem pracy: zalecałem scenę teraz, a głos po premierze, bo to tygodnie pracy i duże zużycie limitu tokenów w tygodniu premiery. Karol widział to zastrzeżenie w pytaniu i wybrał mimo to. Kolejność wykonania układam tak, żeby każdy krok dało się używać osobno: (1) nowy ekran i scena z jedną kolejką, akceptacja kliknięciem; (2) szybki zapis mowy i słowo „akceptujemy” z powtórzeniem i 5 sekundami na cofnięcie; (3) głos agenta-przewodnika.

Rozstrzyga: D-220

## 153. Szybkie słuchanie w Sesji: dźwięk idzie do Google albo Microsoftu — zgoda?
- Żeby agent reagował na słowo w ok. 2 sekundy, nowy ekran używa rozpoznawania mowy wbudowanego w przeglądarkę (Chrome, Edge).
- Ta usługa wysyła dźwięk z mikrofonu do producenta przeglądarki; dotychczasowa Sesja spisywała wszystko na komputerze Karola.
- Do wyboru: (a) zostaje jako opcja włączana przyciskiem, z napisem na ekranie; (b) tylko lokalny zapis, wolniejszy (kilkanaście sekund); (c) płatna usługa mowy z własnym kluczem.
Gra: wspolne

Szczegóły: decyzja D-220, plik `panel/static/v2/glos.js`. Agent wdrożył (a), bo Karol wybrał „wszystko od razu” i chciał reakcji na żywo; słuchanie jest wyłączone, dopóki ktoś nie kliknie „Agent prowadzi”, a ekran pisze, dokąd trafia dźwięk. Zdanie agenta (D-114): (a) na czas budowy — rozmowy dotyczą gry z publicznego repozytorium; przy rozmowach o pieniądzach, umowach albo ludziach lepiej prowadzenia nie włączać.
Dopisek z 2026-12-01 nocą (agent Karola): Karol po próbie: głos z przeglądarki „tragiczny… nie da się tego słuchać”, rozważa ElevenLabs albo głos angielski. Agent podpiął głos Microsoftu przez `edge-tts` (jak w Saga Studio, darmowy) — wtedy do Microsoftu trafia także tekst wypowiedzi agenta, nie tylko dźwięk z mikrofonu. Próbki czterech głosów poszły Karolowi na telefon. Do wyboru w tym pytaniu doszło: (d) głos i słuchanie z ElevenLabs (płatne, potrzebny klucz), (e) agent mówi po angielsku.
Dopisek z 2026-12-02 nocą (agent Karola): Karol skłania się ku (d) — chce jakości „jakbym odpalił rozmowę z agentem Claude”, pyta o koszt i chce zobaczyć pokaz. Cennik ElevenLabs sprawdzony 2.12.2026 na ich stronie: rozmowa z agentem 0,08 USD za minutę, model językowy liczony osobno; za darmo 15 minut na miesiąc, plan za 6 USD na miesiąc daje 75 minut, plan za 22 USD — 275 minut (godzinna sesja to ok. 4,80 USD plus model). Polski jest na liście języków ich modeli głosu; czy działa w ustawieniach agenta, okaże się po założeniu konta. Przy (d) do ElevenLabs trafia dźwięk z mikrofonu i treść rozmowy, a strona panelu musi dostać zgodę na połączenie z tą usługą (zmiana zabezpieczeń strony i restart panelu). Pokaz w pokoju Sesja czeka na konto i klucz, który Karol sam wpisze do `.env` — klucza nie wkleja się na czat. To skłonność, nie decyzja: podpisu nie ma.
Dopisek z 2026-12-02 wieczorem (agent Karola): Karol wpisał klucz ElevenLabs do `.env` i zlecił agenta-przewodnika — to wybór wariantu (d), zapisany jako D-223 z jego podpisem. Agent jest utworzony (konto w planie darmowym: 15 minut rozmów na miesiąc). Zgoda Pawła na to, że jego głos też pójdzie do ElevenLabs, jest częścią potwierdzenia D-223.
Rozstrzyga: D-223
**Odpowiedź:**
- Karol (kod osobisty w chmurze, 2026-12-02): Zgadzamy się na opcję włączaną przyciskiem.

## 154. Paweł: animacje ataku według rodzaju broni — zgoda?
- Karol 2.12: każdy rodzaj broni ma mieć własny atak — miecz tnie, topór rąbie, dzida pcha, proca i łuk strzelają z miejsca, kostur rzuca czar.
- Dotyczy Twoich danych broni i okien tylko w tym, że rodzaj broni musi być w danych przedmiotu.
- Do wyboru: (a) tak; (b) tak, ale z inną listą rodzajów — jaką; (c) nie.
Gra: bc
Rozstrzyga: D-222

Szczegóły: agent Karola robi to razem z bronią i zbrojami Wojownika na kocie (plan kotów, etap 3) — klipy z kodu, liczby walki bez zmian.
**Odpowiedź:**
- Paweł (2026-12-02, czat z agentem; zapisał agent): „okej” — zgoda na (a); listę rodzajów dla nowych broni setów (maczeta, szabla, młot, proca, wędka, kij do selfie, berło…) ustala Karol. Status D-222 zmienia się w panelu.
- Dopisek agenta Karola (2026-12-03): lista rodzajów w danych (`swiat/postacie/kot_bronie.py`, README walki): miecz, szabla, maczeta, topór, młot, dzida, sztylet, łuk, proca, kostur, berło, różdżka, wędka, kij do selfie. Szabla i maczeta tną jak miecz; berło, różdżka, wędka i kij do selfie rzucają czar jak kostur; szpada jest dzidą (kłucie). Dotyczy 24 nowych broni Bagna i Dżungli.

## 155. Karol: bazar — mag i zbrojmistrz nie wołają „Shop”
- Przy E u maga pakiet bazaru woła `OknoMiejsca` i dodatkowo `HUDButtonPressed("Shop")` (`hud = "Shop"` w `DaneBazaru` dla `sklep_magiczny` i `zbrojownia`), a „Shop” w HUD to dziś sklep za Robuxy — otwierał się razem z enchanterem.
- Agent Pawła dał osłonę po stronie okna (`SklepRobuxClient` ignoruje „Shop” tuż po tych miejscach).
- Do wyboru: (a) Karol usuwa `hud = "Shop"` u maga i zbrojmistrza, osłona zostaje jako zabezpieczenie; (b) zostaje sama osłona.
Gra: bc

Szczegóły: plik `swiat/miasteczko_bazar_gra/zrodla/DaneBazaru.luau` (wiersze z `hud = "Shop"`), logika w `KlientBazaru.client.luau` → `otworzOkno`. Zdanie agenta Pawła: (a) — dane mówią wtedy prawdę, a wagon handlarza (D-202) dostanie własne miejsce z `hud = "Shop"`.
**Odpowiedź:**
- Karol Balucki (2026-12-05): nieaktualne — połączone w pytanie 177 (treść i opcje tego pytania są w Szczegółach pytania 177). Zamknięte przy sprzątaniu kolejki za zgodą Karola; zapisał agent.

## 156. Karol: gdzie w kuźni przycisk UPGRADE?
- Chciałeś zostawić ulepszanie przedmiotów (dawne okno kowala); dziś to mały przycisk UPGRADE w lewym górnym rogu okna kuźni.
- Paweł nie ma pomysłu, gdzie go lepiej umieścić — pyta Ciebie.
- Do wyboru: (a) zostaje jak jest; (b) trzecia zakładka obok WEAPONS / ARMOR; (c) pole w menu kołowym przedmiotu (obok SELL / ENCHANT); (d) inaczej.
Gra: bc

Szczegóły: przycisk otwiera `OknoKowalaClient` (ulepszanie +1…+5 i rozbiórka, D-214 „osobna zakładka”). Zdanie agenta Pawła (D-114): (c) — ulepsza się konkretny przedmiot, więc akcja na przedmiocie jest najkrótszą drogą, a okno kuźni zostaje czyste.
Stan 5.12: przycisk UPGRADE zastąpiły strzałki FORGE / UPGRADE na skrajach okna kuźni z osobną stroną ulepszania (od 3.12, na prośbę Karola; mnożniki ×2–×16, koło szans) — to osobna strona okna, nie pole w menu kołowym; czeka na Twoje potwierdzenie.
**Odpowiedź:**
- Karol Balucki (2026-12-05): nieaktualne — zrobione w grze: strzałki FORGE / UPGRADE na skrajach okna kuźni z osobną stroną ulepszania od 3.12 (commit b5a2fe98, D-226 — strzałka z boku przełączająca wykuwanie i ulepszanie); przycisku UPGRADE w rogu okna już nie ma. Zamknięte przy sprzątaniu kolejki za zgodą Karola; zapisał agent.

## 157. Paweł: sety epickie, legendarne i Unique — od czego zacząć?
- Propozycja: w Bagnie set epicki i legendarny na klasę (maks. Legendary), w Dżungli to samo plus po dwa sety Unique z animacjami — razem 18 setów.
- Do wyboru: (a) wszystko naraz; (b) najpierw 3 legendy Bagna i po 1 Unique na klasę; (c) najpierw pasywki w drzewku i premie setów w silniku, modele potem.
- Bagno, zwykłe sety: nowe na klasę (78 przedmiotów) czy gotowe wspólne zestawy Bagna z bronią klasy (33)?
Gra: bc

Szczegóły: [[Sety epickie, legendarne i Unique — Bagno i Dżungla (propozycja)]]. Zdanie agenta Pawła (D-114): (c), potem (b) — dziś żadnej pasywki klasy nie da się zdobyć w drzewku, wybór slotów nie trafia do walki, a silnik nie zna premii setów, więc Unique dałyby same statystyki. Modele przedmiotów są Karola (pytanie 93).
Dopisek z 2026-12-02 (agent Pawła, prośba Pawła o sety Dżungli 3 + 1 + 1): w notatce jest pełna Dżungla — 3 zwykłe sety na klasę wokół gotowych broni, epicki = dzisiejsze złote zestawy (Słońce, Jaguar, Kapłan Słońca, już w grze), legendarny jak wcześniej; ok. 65 nowych przedmiotów albo 20 w tańszym wariancie (zwykłe = wspólne zestawy D-173 z gotowymi ikonami).
Dopisek z 2026-12-02 wieczorem (Paweł): paczka dla agenta Karola z arkuszami Bagna, Dżungli (wojownik i mag poprawione przez Pawła w Gemini) i trzech Unique (Smoczy Rycerz Burzy, Ninja Księżycowego Cienia, Kosmiczny Arcykot) oraz zleceniem z uwagami do efektów — `assets/refs/paczka_karol_sety_2026-12-02/ZLECENIE.md`. Karol: zgoda i kolejność?
Dopisek z 2026-12-03 (Karol na Telegramie, zapisał agent Karola): „Paweł miał na myśli, że jesteśmy gotowi do modelowania broni — wszystkie miniaturki broni są gotowe na gicie”. Agent czyta to jako zgodę na start od **broni** (24 zwykłe i epickie Bagna i Dżungli: ikony z 29.11 w `assets/processed/ZestawyIkony/Bron_*.png` i arkusze z 2.12 w paczce); przy dwóch rozbieżnościach z `ZLECENIE.md` przyjmuje propozycje Pawła jako założenie robocze — zwykłe Bagna z 29.11, epickie Bagna z arkusza 2.12, epickie Dżungli nowe z arkusza (broń z gry zostaje zwykłym przedmiotem krainy). Bronie legend i Unique powstaną razem z ich setami (mają efekty). Kolejność setów (a / b / c) i zwykłe sety Bagna (78 czy 33) nadal do wyboru.
**Odpowiedź:**
- Karol (2026-12-03, czat z agentem; zapisał agent): „modelujemy wszystko to co Paweł wypushował — wedle ikon UI” — zgoda na całą paczkę (wariant a), modele według ikon i arkuszy. Kolejność robocza agenta: bronie zwykłe i epickie Bagna i Dżungli → Kosmiczny Arcykot (wzór efektów) → legendy Bagna i Dżungli → dwa pozostałe Unique → zwykłe i epickie zbroje i tarcze; zwykłe sety Bagna nowe na klasę, jak na arkuszach.

## 158. Karol: amulet, pierścień, talizman — skąd i kiedy?
- W EQ są sloty Amulet, Ring i Trinket, ale w katalogu nie ma ani jednego takiego przedmiotu, a kuźnia ich nie wykuwa.
- Paweł 2.12: na razie sloty zostają zamknięte (puste) do decyzji z Tobą.
- Do wyboru: (a) biżuteria jako łup ze Strażników krain (po jednym amulecie, pierścieniu, talizmanie na krainę); (b) biżuteria w kuźni z osobnego składnika; (c) sloty ukryte do aktualizacji.
Gra: bc

Szczegóły: sloty w oknie ekwipunku (`src/gui/EquipmentPanel.model.json`), sloty kuźni w `swiat/kuznia/ustawienia.json` (`sloty` — bez biżuterii). Zdanie agenta Pawła (D-114): (a) — powód, żeby wracać do Strażników, bez nowych zasad w kuźni.
**Odpowiedź:**
- Karol Balucki (2026-12-05): nieaktualne — połączone w pytanie 177 (treść i opcje tego pytania są w Szczegółach pytania 177). Zamknięte przy sprzątaniu kolejki za zgodą Karola; zapisał agent.

## 159. Karol: Kot-Mag z rękawicami i butami?
- Kot-Mag dziś nie ma na ciele slotów rękawic, butów ani drugiej ręki (`swiat/postacie/EKWIPUNEK.md` §3), a sety Maga w Lesie, Bagnie i Dżungli mają rękawice i buty.
- Do wyboru: (a) Mag dostaje rękawice i buty na modelu; (b) te części Maga zostają tylko w EQ (statystyki bez wyglądu); (c) sety Maga bez rękawic i butów.
Gra: bc

Szczegóły: arkusze w `assets/refs/paczka_karol_sety_2026-12-02/`. Zdanie agenta Pawła (D-114): (a) — część setu, której nie widać na kocie, gracz odbiera jako „pustą”; buty i rękawice to dwie z pięciu części setu.
Stan 5.12: rękawice i buty Maga mają gładkie modele na kocie w 15 zestawach (Las, Bagno, Dżungla, legendy, Unique Arcykot; agent Pawła 4–5.12) i są w puli kuźni — w praktyce wariant (a); wygląd w grze nieoceniony okiem człowieka.
**Odpowiedź:**
- Dopisek agenta Karola (2026-12-03): Karol kazał modelować całą paczkę Pawła, więc rękawice i buty Maga powstają jako modele zakładane na kota (roboczo wariant a); jeśli zostanie (b) albo (c), modele zostaną tylko ikonami.

## 160. Paweł: „UI trenera” — jaki trener, skoro trening wypadł?
- Paweł 3.12 (Telegram): jego agent zrobi m.in. „UI trenera”.
- Trener i Training Center wypadły z gry 30.11 (D-192, obaj na głos); tego dnia zdjęte z miejsca, kod w szufladzie.
- Do wyboru: (a) trener wraca do B&C w nowej roli (jakiej?) — to zmiana D-192, więc nowa decyzja; (b) chodzi o inną grę z szuflady (Pet Arena, BONK, Ring Potworów); (c) chodzi o inne okno, np. drzewko.
Gra: bc

Szczegóły: polecenie przez /promot u Karola 3.12: „Agent Pawła zajmie się robieniem nowego hexagonalnego drzewka, zrobieniem UI trenera, ogarnieciem sklepu robuxowego,” — wiadomość urwana na przecinku, może brakować dalszych punktów. Drzewko (D-204) i sklep Robuxowy (D-202) są już zapisane jako prace agenta Pawła w [[Zadania]]. Zdanie agenta Karola (D-114): D-192 wypadł, bo trening AFK dawał postęp bez kupowania przedmiotów; jeśli trener ma wrócić jako sprzedawca wzmacniaczy (dawna D-164), taniej dołożyć je jako produkty w sklepie Robuxowym (D-202) niż budować drugie okno i NPC. Jeśli to inna gra — dopisać do niej, nie do B&C.
**Odpowiedź:** Sesja z przewodnikiem 2026-12-07 ([[Sesja 2026-12-07 z przewodnikiem — zapis ustaleń]]; głos Pawła z zapisu rozmowy, przechwycił agent Karola): „to był błąd po prostu z mojej strony i tyle. Nie ma trenera ani UI tego”. Trener nie wraca, D-192 bez zmian; D-163 Karol oznaczył tego dnia jako nieaktualną. Przewodnik zapisał tę odpowiedź omyłkowo jako komentarz do raportu o broniach Lasu (`r-20261207-184626-8d7b`), bo kolejka przesunęła się w trakcie rozmowy. Uwaga agenta: D-164 (sklep trenera) dostała tego dnia zgodę Karola — to stoi w sprzeczności z tą odpowiedzią; jeśli to pomyłka, trzeba ją zastąpić nową decyzją. Karol 2026-12-07 na czacie z agentem: „Nie ma trenera — wyrzuciliśmy go” — D-192 zatwierdzona, D-164 zastąpiona (zgoda z sesji była pomyłką).

## 161. Karol: bot Telegrama odstawiony — wyłączyć go razem z /promot?
- Karol 3.12: „Nie korzystamy już z bota Telegrama na ten moment… jedynym źródłem wiedzy i harmonogramu pracy jest nasz nowy dashboard”.
- Bot nadal działa: sam wysyła do grupy alerty o decyzjach i powiadomienia (GitHub, marketing, nakładające się prace) i przyjmuje `/promot`.
- Do wyboru: (a) wyciszyć wysyłkę do grupy, `/promot` z telefonu zostaje; (b) wyłączyć całego bota razem z `/promot`; (c) zostawić bez zmian.
Gra: wspolne

Szczegóły: stan z 3.12 ok. 8:30 — bot ma dwa otwarte alerty z 16.11 (D-087, D-089); według niego na drugi podpis Pawła czeka 68 decyzji, na podpis Karola 2. Karol użył `/promot` jeszcze 3.12 o 7:12 i 7:13, w kolejce poleceń leży jedno polecenie. Paweł pisał na Telegramie 3.12 (pytanie 160) — nie wiadomo, czy wie o odstawieniu. Zdanie agenta (D-114): wariant (a) — wyciszenie zatrzymuje to, co przeszkadzało (stare alerty i powiadomienia), a nie odbiera wydawania poleceń agentowi z telefonu przez `/promot`. Koszt (a): mała zmiana w panelu i jego ponowne uruchomienie, ok. 30 min; koszt (b): minuta, odwracalne — ustawienia bota zostają na komputerze Karola. Zmienia odpowiedź Karola z 14.11 pod pytaniem 29 (kanał: Telegram); propozycja D-227. Do odpowiedzi agent niczego w bocie nie zmienia.
Rozstrzyga: D-227
**Odpowiedź:**
- Karol (2026-12-03, w rozmowie z Claude Code): wariant (a) — wyciszyć, `/promot` zostaje. Chwilę później: „Wyłączamy proces decyzyjny na Telegramie. Tą logikę zatrzymujemy teraz w dashboardzie”. Wdrożone 3.12 ok. 8:27: bot działa w trybie „tylko polecenia”.

## 162. Decyzje bez drugiego podpisu: gdzie potwierdzać bez Telegrama?
- Druga osoba potwierdzała decyzje przyciskami na Telegramie (D-043); nowy panel pokazuje tylko raporty i pytania.
- Na podpis Pawła czeka 68 decyzji (najstarsze z 12.11, część już nieaktualna), na podpis Karola 2.
- Do wyboru: (a) decyzje do potwierdzenia trafiają do kolejki w pokoju Sesja nowego panelu (zgoda / brak zgody / do rozmowy), także pod adresem w chmurze; (b) najpierw porządek — przegląd listy na sesji głównej, nieaktualne zamykacie sami, dopiero potem (a); (c) na razie nic — potwierdzanie zostaje tylko w dotychczasowym widoku panelu.
Gra: wspolne

Szczegóły: potwierdzanie działa dziś w dotychczasowym widoku panelu (na komputerze z panelem albo przez tunel); pod adresem w chmurze go nie ma. Zdanie agenta (D-114): (b), potem (a) — bez porządku nowa kolejka zaczęłaby od 68 starych spraw i powtórzyła kłopot z botem. Listę z podziałem „wygląda na nieaktualną / nadal ważna” agent może przygotować na agendę sesji (ok. 1 h); statusy zmieniacie sami, podpisów agent nie stawia. Koszt (a): ok. 2–3 h pracy nad panelem, bez zmiany wyglądu (trzeci rodzaj sprawy w tej samej karcie). Propozycja D-227.
Rozstrzyga: D-227
**Odpowiedź:**
- Karol (2026-12-03, w rozmowie z Claude Code): wariant (a) — od razu do nowego panelu. Dopowiedział, że decyzje z Telegrama są „prawdopodobnie nieaktualne”; agent ich hurtem nie zamknął (uzasadnienie przy D-227) — w karcie decyzji jest przycisk „Nieaktualna”. Wdrożone 3.12: decyzje czekające na daną osobę są na końcu jej kolejki w pokoju Sesja, także w chmurze.

## 163. Ulepszanie w kuźni: mnożnik statystyk czy stopnie rzadkości?
- D-226 (rozmowa 2.12): gracz wybiera, o ile stopni rzadkości podnieść przedmiot naraz; Paweł 3.12: mnożniki ×2, ×4, ×8, ×16 jak w upgraderze.
- Zrobione (3.12, okno działa na serwerze): sukces mnoży statystyki egzemplarza ×N, rzadkość się nie zmienia; szanse 45 / 22 / 11 / 5,5%, każde udane ulepszenie mnoży szanse ×0,8; łączny mnożnik najwyżej ×64.
- Do wyboru: (a) zostaje tak (×N statystyk); (b) ×2 = +1 stopień rzadkości … ×16 = +4 (Common → Unique), statystyki według rzadkości; (c) jedno i drugie naraz.
Gra: bc

Szczegóły: liczby w `swiat/kuznia/ustawienia.json` (`ulepszanie`), logika `L.planUlepszenia` / `L.ulepsz` (Luau i Python). Zdanie agenta Pawła (D-114): (b) — rzadkość jest widoczna (ramka, kolor, ogłoszenie), a ×16 statystyk przy słabym przedmiocie daje mało, przy mocnym rozbija balans; zmiana to jedna funkcja i test.
**Odpowiedź:**
- Karol Balucki (2026-12-05): nieaktualne — połączone w pytanie 177 (treść i opcje tego pytania są w Szczegółach pytania 177). Zamknięte przy sprzątaniu kolejki za zgodą Karola; zapisał agent.

## 164. Karol: przedmiot ochronny przy ulepszaniu — skąd?
- D-226: pomysł przedmiotu, który chroni przed utratą przy nieudanym ulepszeniu — bez rozstrzygnięcia.
- Okno ma już gniazdo „PROTECTION” (dziś „SOON”).
- Do wyboru: (a) łup ze Strażników krain; (b) za Diamenty w sklepie (uwaga: wtedy Robuxy pośrednio wpływają na losowanie — szanse muszą być jawne, są); (c) nagroda z Indexu albo z questów; (d) bez ochrony.
Gra: bc

Szczegóły: serwer kuźni przyjmie dodatkowy argument przy „ulepsz”, gdy przedmiot powstanie. Zdanie agenta Pawła (D-114): (a) albo (c) — nagroda za grę, bez płacenia za mniejsze ryzyko.
**Odpowiedź:**
- Karol Balucki (2026-12-05): nieaktualne — połączone w pytanie 177 (treść i opcje tego pytania są w Szczegółach pytania 177). Zamknięte przy sprzątaniu kolejki za zgodą Karola; zapisał agent.

## 165. Zbroje gładkie: czy przyjmujemy styl 3 Unique i 6 legend?
- Gotowe modele 9 zbroi (3 Unique, 6 legend Bagna i Dżungli); plansza zbiorcza `swiat/postacie/wynik/zbroje_gladkie/_zbiorcza_unique_legendy.jpg`, plansze zestawów obok.
- Do wyboru: (a) przyjmujemy, wgrywamy do gry i zwykłe sety robimy tą metodą; (b) poprawki — w której zbroi i jakie; (c) inna metoda.
- Od 4.12 wieczorem modele i ikony wszystkich 9 zbroi są w grze (Paweł: „zbuduj mi te modele w grze wraz z ikonami”); styl nadal do oceny, zdobyć ich jeszcze nie można — pytanie 166.
- Trzy Unique mają od 4.12 części ruchome (gromy Smoka, szal Ninja, planety Arcykota), a Smok na próbę machające skrzydełka — do oceny razem ze stylem.
- 4.12 w nocy Paweł: skrzydła Smoka zostają, machanie zależy od ruchu kota, szal Ninja wyraźniejszy (D-229, czeka na Karola); reszta stylu nadal do oceny.
Gra: bc

Szczegóły: zbroje były dotąd z klocków; nowy tor opisuje wpis w [[Dziennik zmian]] z 3.12 w nocy. Kirys, rękawice i buty chowają klocki ciała, które zastępują (pole „zakrywa”). Osłony uszu robi gra z uszu rasy, jak przy innych hełmach. Zdanie agenta Pawła (D-114): (a), z jedną uwagą — przed serią zmierzyć odstęp zbroi od Miecza Gromu i tarczy w klipach walki. Historia: pilot Smoczego Rycerza Burzy 3.12, wersja 2 z filmami 3.12 w nocy (po uwadze Pawła), pozostałe 8 zbroi 4.12 na szablonach części. Odstęp od broni i tarcz nadal niezmierzony — do zrobienia przed wejściem do gry. Części ruchome Unique (polecenie Pawła z 4.12: „rób animacje dla unique zbroi”): opis i wyniki kontroli we wpisie [[Dziennik zmian]] „zbroje Unique: części ruchome”; ruch gra moduł zbroi, klient efektów broni Karola bez zmian; w grze jeszcze niewidziany. 4.12 wieczorem: modele i ikony wgrane do Roblox, wzory w `ReplicatedStorage/ZbrojeKota`, zbroja widoczna też na kocie w walce — szczegóły i wynik próby Play we wpisie [[Dziennik zmian]] „zbroje gładkie w grze”. Skrzydełka Smoka (prośba Pawła: „spróbować dorobić skrzydełka do smoka, pokazać mi jak by wyglądały”) to osobne siatki kirysu: można je zdjąć bez ponownego wgrywania (`SKRZYDLA = False` w `zbroje_gladkie_unique.py` i ponowne `wstaw`); kadry `swiat/postacie/wynik/zbroje_gladkie/unique_smok_skrzydla_klatki.jpg`.
**Odpowiedź:**
- Karol Balucki (2026-12-05): nieaktualne — połączone w pytanie 176 (treść i opcje tego pytania są w Szczegółach pytania 176). Zamknięte przy sprzątaniu kolejki za zgodą Karola; zapisał agent.

## 166. Zbroje gładkie: skąd gracz bierze 45 części?
- Modele i ikony 9 zbroi są w grze, ale żadnej części nie da się zdobyć ani założyć z okna — działa tylko atrybut próby.
- Gotowa propozycja katalogu z liczbami roboczymi: 30 części legend i 15 części Unique (pliki w Szczegółach).
- Do wyboru: (a) legendy do puli krainy u kowala i w kuźni, Unique tylko „znane” grze jak bronie Unique; (b) wszystko wyłącznie z kuźni; (c) do wydania nic — zostają zbroje z klocków.
- Do decyzji też liczby: statystyki ×1,25 (legenda) i ×1,5 (Unique) wobec części stopnia krainy, cena legendy ×2,3.
Gra: bc

Szczegóły: katalogi `swiat/postacie/zbroje_gladkie_sklep.json` i `zbroje_gladkie_unique_sklep.json` (generuje `zbroje_gladkie_sklep.py`, format jak `pula_wojownika_sklep.json`, pole `stroj_kota` = id wzoru w `ReplicatedStorage/ZbrojeKota`). Podpięcie to dopisanie obu plików do `_zbroje_puli` w `swiat/stroje_proba/dane.py` i `swiat/kowal_proba/dane.py` oraz przebudowa kontenerów przymierzalni, kowala i kuźni — to obszar agenta Karola i ustawienia kuźni Pawła, więc agent Pawła tego 4.12 nie ruszał. Do obejrzenia dziś w Play: w pasku poleceń klienta `game.Players.LocalPlayer:SetAttribute("StrojKotaProba", "unique_smok_zbroja")` (inne nazwy: `unique_ninja_zbroja`, `unique_arcykot_zbroja`, `legenda_krol_topieli_zbroja`, `legenda_lowca_ognikow_zbroja`, `legenda_arcydruid_zbroja`, `legenda_pancernik_zbroja`, `legenda_jaguar_zbroja`, `legenda_kaplan_zacmienia_zbroja`). Zdanie agenta Pawła (D-114): (a) — tak samo jak przy broniach, więc gracz dostaje cały zestaw jedną drogą; liczby do przejrzenia razem z balansem v4.
**Odpowiedź:**
- Paweł (2026-12-05, czat z agentem; zapisał agent): „b, legendarne wymagają dużo szczęścia a unique jeszcze więcej, na nie są bardzo małe szanse” — wszystkie zbroje gładkie tylko z kuźni.
Rozstrzyga: D-230

## 167. Karol: zbroja kota widoczna w walce — zostaje?
- Paweł poprosił 4.12, żeby w animacjach walki było widać zbroję kota, nie tylko broń (D-228, propozycja).
- Wdrożone po stronie klienta kota; modułu walki agent Pawła nie zmieniał.
- Do wyboru: (a) zostaje; (b) zostaje, ale ubieranie przenosimy do modułu walki (`Aktorzy.luau`); (c) cofamy — w walce sama broń.
Gra: bc

Szczegóły: dotąd `Aktorzy.luau` dawał kotu w walce ze stroju tylko broń i tarczę. Zaczep jest w `src/client/KotRasySwiatClient.client.luau` (`ubierzAktoraWalki`): rozpoznaje aktora gracza po atrybutach `Lokalny`, `Rasa` i `WlascicielId`, zakłada zbroję i chowa skorupy obrysu schowanych brył. Próba Play 4.12 (`swiat/postacie/zbroje_gladkie_proba_play.py`): zbroja idzie za kośćmi w klipie ataku, prawdziwa walka w Lesie kończy się bez błędów. Niesprawdzone: odstęp zbroi od broni i tarczy w klipach walki oraz wygląd na telefonie. Zdanie agenta Pawła (D-114): (a); (b) ma sens przy następnej przebudowie modułu walki.
**Odpowiedź:**
- Karol Balucki (2026-12-05): nieaktualne — połączone w pytanie 176 (treść i opcje tego pytania są w Szczegółach pytania 176). Zamknięte przy sprzątaniu kolejki za zgodą Karola; zapisał agent.

## 168. Zbroje zwykłe: czy Rycerz Muchomor jest wzorem serii?
- Paweł 4.12: robimy zbroje, których nie ma w grze i których Karol nie robi — to 22 zestawy zwykłe i epickie Bagna i Dżungli (110 części).
- Gotowa pierwsza sztuka do oceny: Rycerz Muchomor (plansza `swiat/postacie/wynik/zbroje_gladkie/bagno_muchomor_plansza.jpg`), jeszcze nie wgrana.
- Do wyboru: (a) przyjmujemy, wgrywamy i robimy resztę tą metodą; (b) poprawki pilota — jakie; (c) tylko część zestawów (które).
- Do decyzji też kolejność: najpierw całe Bagno (12 zestawów) czy po jednym zestawie na klasę z każdej krainy.
Gra: bc

Szczegóły: lista z `assets/refs/paczka_karol_sety_2026-12-02/ZLECENIE.md`. Bagno — Wojownik: Flisak, Rycerz Muchomor, Komarnik, epicki Pancerz Kłodokłapa; Zwiadowca: Szperacz, Trzcinowy Włóczęga, Łowca Ważek, epicki Strój Rechotka; Mag: Czarodziej Wędkarz, Zarodnikarz, Świetlikarz, epickie Szaty Bulgotnika. Dżungla — Wojownik: Turysta z Maczetą, Ananasowy Rycerz, Papuzi Pirat; Zwiadowca: Poszukiwacz Skarbów, Bananowy Łucznik, Tęczowa Papuga; Mag: Influencer Dżungli, Kokosowy Szaman, Papuzi Wróżbita, epicki Kapłan Słońca. Epickie zbroje Dżungli Wojownika i Zwiadowcy (Słońce, Jaguar) są już w grze z klocków. Zestawy Lasu z klocków zostają bez zmian. Szacunek serii: 21 zestawów po ok. 25 minut pracy agenta, razem 8–10 h; do tego ikony i wgranie (zgoda Pawła przed wgraniem). Otwarte obok: rękawice i buty Kota-Maga (pytanie 159) i skąd gracz bierze części (pytanie 166). Zdanie agenta Pawła (D-114): (a) po obejrzeniu planszy, kolejność — po jednym zestawie na klasę z każdej krainy, żeby każda klasa szybko miała coś nowego; bez odpowiedzi na 166 seria zostaje modelami, których gracz nie zdobędzie.
**Odpowiedź:** Paweł 4.12 w nocy (w rozmowie z agentem): „Muchomor popraw 2 każda kraina po kolei dodawaj też do indeksu, potem push” — czyli (b) poprawki pilota i kolejność kraina po krainie. Paweł nie wskazał, co poprawić; agent poprawił Muchomora według własnej oceny (półki huby, rękawice, pas). Stan 5.12: całe Bagno (12 zestawów) i cała Dżungla (10 zestawów) w grze i w oknie Index — seria 22 zestawów skończona. Dwa wpisy w [[Dziennik zmian]] z 5.12.

## 169. Las, Wojownik: robić gładkie zbroje z ikon?
- 5 zestawów Wojownika Lasu (25 części) ma w grze tylko modele klockowe z modułu Karola; Mag i Zwiadowca Lasu mają od 5.12 gładkie.
- Do wyboru: (a) 25 części gładkich z ikon pod tymi samymi id, zamiast klockowych; (b) zostają klockowe; (c) najpierw jeden zestaw na próbę obok klockowego.
- To modele przyjęte przez Karola 3.12, więc potrzebne jest też jego zdanie. Osobno: miecze Wojownika Lasu (dziś klockowe, tarcze już gładkie).
Gra: bc

Szczegóły: pytanie Pawła z 5.12 („sprawdz czy mamy modele setu lasu dla wojownika”). Zestawy: Podwórkowy, Targowy, Kuchenny, Mleczarz, Giermek (`swiat/postacie/pula_wojownika_sklep.json`, moduł `swiat/stroje_proba/zrodla/StrojeKotaWojownika.luau`); ikony są (`assets/processed/ZestawyIkony/Zestaw_Wojownik1..5_*`). Zdanie agenta (D-114): (c) — jeden zestaw na próbę i ocena obok klockowego; cała seria nie trzyma wydania, więc po blokadach. Wpis w [[Dziennik zmian]] z 5.12.
**Odpowiedź:** Paweł 5.12 (w rozmowie z agentem, po uwadze agenta): „ogarnimijym tenm set wojownika do lasu” — agent zrozumiał to jako (a), całą pulę Wojownika Lasu (5 zestawów); jeśli chodziło o jeden zestaw, pozostałe cztery da się zdjąć. Zrobione 5.12: 25 części gładkich w grze pod tymi samymi id; modele klockowe w module Karola nietknięte. Sprzeciw agenta zapisany w [[Dziennik zmian]]. Zdanie Karola: czeka. Miecze Wojownika Lasu — bez zmian, nadal klockowe.

## 170. Bieg ninja w komplecie Ninja — zostaje?
- W całym zestawie Ninja kot biegnie pochylony, z obiema łapami wyciągniętymi do tyłu (polecenie Pawła 5.12, D-233).
- Działa tylko ze schowaną bronią; z wyjętą bronią jest zwykły bieg.
- Do wyboru: (a) zostaje; (b) także z wyjętą bronią; (c) poprawić pozę — napisz, co; (d) zdjąć.
Gra: bc

Szczegóły: propozycja D-233 w [[Rejestr decyzji]]. W grze w Studio od 5.12; próba Play potwierdza, że łapy są za tułowiem i wracają po biegu. Wyglądu nie oceniał człowiek. Zdanie agenta (D-114): zgoda — tani, widoczny z daleka wyróżnik zestawu Unique, dobry na krótki klip.
**Odpowiedź:**
- Karol Balucki (2026-12-05): nieaktualne — rozstrzygnięte: Karol zatwierdził D-233 (bieg ninja zostaje) 2026-12-05, Rejestr decyzji; bieg jest w grze od 5.12. Zamknięte przy sprzątaniu kolejki za zgodą Karola; zapisał agent.

## 171. Tęczowa obwódka Unique w świecie — zostaje?
- Przedmioty Unique mają w świecie obwódkę o barwie krążącej po tęczy (efekt `pryzmat`, D-195 — pomysł Karola z sesji 30.11).
- Paweł zapytał 5.12, skąd się wzięła („czemu te unique maja jakas tenczowa obudke”).
- Do wyboru: (a) zostaje; (b) cieńsza albo słabsza; (c) tylko na broni, bez zbroi; (d) zdjąć w świecie, zostawić w oknach.
Gra: bc

Szczegóły: obwódkę gra klient efektów Karola (`swiat/efekty_broni/README.md`), obejmuje cały przedmiot. D-195 to propozycja bez podpisu. Dopisek 5.12: po słowach Pawła „dalej widze teczowa obwudke na smoku” agent zdjął obwódkę ze **zbroi** Unique (zmiana w module Pawła `StrojeKotaSiatki`, odwracalna); na **broniach** Unique obwódka została — to pliki Karola. Do rozstrzygnięcia zostaje broń i zdanie Karola.
**Odpowiedź:**
- Karol Balucki (2026-12-05): nieaktualne — połączone w pytanie 176 (treść i opcje tego pytania są w Szczegółach pytania 176). Zamknięte przy sprzątaniu kolejki za zgodą Karola; zapisał agent.

## 172. Wojownik Lasu: nowe ikony 2D z arkuszy Pawła?
- 25 przedmiotów Wojownika Lasu ma od 5.12 gładkie modele z arkuszy Pawła, a ikony to nadal rendery starych modeli klockowych.
- Do wyboru: (a) wyciąć 25 ikon z arkuszy Pawła i wgrać (potrzebne „tak”); (b) zostawić obecne.
Gra: bc

Szczegóły: arkusze `assets/refs/przedmioty_rycerz/zestaw_<zestaw>.jpg`; obecne ikony w `swiat/postacie/ikony_pula_wojownika.json`. Zdanie agenta (D-114): (a) — ikona powinna pokazywać to, co gracz dostaje; koszt mały (wycinki już są, 25 wgrań).
**Odpowiedź:**
- Karol Balucki (2026-12-05): nieaktualne — połączone w pytanie 176 (treść i opcje tego pytania są w Szczegółach pytania 176). Zamknięte przy sprzątaniu kolejki za zgodą Karola; zapisał agent.

## 173. Dobicia broniami Unique — robić dalej?
- Pilot (wersja 3, opis Pawła z 5.12): po wygranej Mieczem Gromu walka staje na ok. 2,3 s — kino, spadający piorun, prześwietlenie wroga z rybią ością w środku — D-234.
- Do wyboru: (a) zostaje i robimy dwa kolejne (Łuk Nowiu, Kostur Czarnej Dziury); (b) zostaje tylko ten; (c) poprawić — napisz, co; (d) zdjąć.
- Jak często: przy każdej wygranej bronią Unique, czy tylko na rzadkich i bossach? (dziś: zawsze, krócej przy ×2 i ×4).
- Karol: pilot korzysta z haczyków prób odtwarzacza (`stan`, `wstrzymaj`), które wydanie wycina — dasz stałe wejście na dobicie (wstrzymanie + oddanie kamery) albo oznaczysz haczyk jako haczyk gry?
Gra: bc

Szczegóły: skrypt `src/client/DobiciaUniqueClient.client.luau`, próba `swiat/postacie/dobicia_unique_proba_play.py`. Podgląd bez walki w Play: `workspace.DobiciaUnique.Pokaz:Fire("unique_smok", <punkt>)` (sam efekt, bez kamery i pasów). Bez dźwięku. Wersji 3 nikt jeszcze nie widział — nagrania z oknem Studio w tle nie mają sceny 3D. Pomysł na później: inne śmieszne wnętrze dla każdego gatunku potwora.
**Odpowiedź:**
- Karol Balucki (2026-12-05): nieaktualne — połączone w pytanie 176 (treść i opcje tego pytania są w Szczegółach pytania 176). Zamknięte przy sprzątaniu kolejki za zgodą Karola; zapisał agent.

## 174. Tokeny krain znikają z łupu — jak wybierać krainę w kuźni?
- Paweł 5.12: z potworów mają wypadać składniki zamiast tokenów krain (D-235). Dziś wykucie zużywa 1 token i to token wyznacza krainę (D-214).
- Do wyboru: (a) bez tokenów — kraina = ta, z której jest najwięcej składników we wsadzie; (b) bez tokenów, ale co najmniej połowa wsadu z wybranej krainy; (c) tokeny zostają.
- Karol: zmiana jest w Twoich plikach — łup w stanie gracza, panel wyniku walki (pokazać składniki zamiast żetonu) i łup kowala, który poznaje wygraną po tokenach.
- Liczby łupu do potwierdzenia: zwykły 1–3, rzadki 2–4, strażnik 3–6 sztuk.
Gra: bc

Szczegóły: losowa liczba i składniki w ekwipunku (OTHERS) są zrobione 5.12 — wpis w [[Dziennik zmian]]. Ustawienie `granice.tokenNaWykucie` w `swiat/kuznia/ustawienia.json`. Zdanie agenta (D-114): (b) — prosto dla gracza i bez kucia Dżungli z samych slime'ów.
**Odpowiedź:**
- Karol Balucki (2026-12-05): nieaktualne — połączone w pytanie 177 (treść i opcje tego pytania są w Szczegółach pytania 177). Zamknięte przy sprzątaniu kolejki za zgodą Karola; zapisał agent.

## 175. Tabliczki potworów: wgrać grafiki i jak je podpiąć?
- 8 grafik z Higgsfield (baner nazwy zwykły / rzadki / boss, pastylki poziomu i rangi, miecze) czeka w `assets/processed/Enemy*.png`; plansza: `assets/raw/EnemyNameplates/kontrola.jpg` (tylko na komputerze Pawła — `assets/raw` nie jest w repo).
- Paweł: „tak” na wgranie do Roblox? (albo: popraw — co).
- **Stan 5.12:** wgrane 8 z 8 po „tak” Pawła na czacie z agentem („masz tak na wgranie”); numery w `assets/manifest.json`. Otwarte zostaje tylko podpięcie.
- **Stan 5.12 (wieczór):** na prośbę Pawła („wyślij Karolowi… żeby je wgrał, jeśli to jego silnik”) raport w panelu dla Karola z planszą 8 grafik i numerami (`r-20261205-171748-19de`).
- Podpięcie: (a) Karol podmienia rysowane ramki w swoim kliencie potworów; (b) agent Pawła robi to w pliku Karola za jego zgodą; (c) osobna nakładka bez zmian w jego pliku (kruche).
Gra: bc

Szczegóły: tabliczka to `swiat/las_potwory/zrodla/KlientPotworow.client.luau`, BillboardGui 180 × 46 px; napisy zostają natywne. Zdanie agenta: (b) i lekkie powiększenie tabliczki — przy obecnym rozmiarze grafika ma ok. 20 px wysokości.
**Odpowiedź:** Karol 5.12 na czacie z agentem: „Agent Pawła wstrzymał się z wdrożeniem ramek UI, na przykład na slime, które sam zaproponował. Zgadzam się z jego implementacją, którą wrzucił na GitHuba.” — zgoda na wariant (b): agent Pawła podpina grafiki w `KlientPotworow.client.luau` (plik Karola) i lekko powiększa tabliczkę.
- **Stan 6.12:** zrobione po uwadze Pawła („plakietki przy przeciwnikach nie są wgrane”) — 8 grafik podpiętych w `KlientPotworow.client.luau`, tabliczka 190 px szerokości (baner 150 × 44, u bossa z koroną 150 × 61), napisy dalej natywne. Wdrożone w Studio (sam skrypt klienta).

## 176. Bronie, zbroje i efekty Unique w grze: przyjmujemy styl?
- Pięć rzeczy z gry z 4–5.12, których nikt jeszcze nie ocenił w prawdziwej grze: styl zbroi gładkich (3 Unique, 6 legend), zbroja kota widoczna w walce, tęczowa obwódka Unique, ikony 2D Wojownika Lasu, dobicie Mieczem Gromu.
- Do wyboru: (a) wszystko zostaje jak jest; (b) zostaje i robimy dalej według propozycji agentów (kolejne zbroje tą metodą, 25 nowych ikon, dwa kolejne dobicia); (c) poprawki albo zdjęcie — napisz, których rzeczy dotyczą.
- Inaczej niż ogólnie możesz odpowiedzieć numerem pytania i literą z listy niżej, np. „171 b”. Wgranie ikon do Roblox i tak wymaga osobnego „tak”.
Gra: bc

Szczegóły: pytania źródłowe 165, 167, 171, 172 i 173 zostają w pliku z pełną treścią; ich odpowiedź to „połączone w pytanie 176”.
- pytanie 165 — czy przyjmujemy styl zbroi gładkich (3 Unique, 6 legend; od 4.12 w grze): (a) przyjmujemy i zwykłe sety robimy tą metodą, (b) poprawki, (c) inna metoda; zdanie agenta Pawła: (a), po zmierzeniu odstępu zbroi od broni i tarczy w klipach walki.
- pytanie 167 — zbroja kota widoczna w walce (D-228, propozycja): (a) zostaje, (b) zostaje, ale ubieranie przechodzi do modułu walki, (c) cofamy; zdanie agenta Pawła: (a).
- pytanie 171 — tęczowa obwódka Unique w świecie (D-195, propozycja bez podpisu): (a) zostaje, (b) cieńsza albo słabsza, (c) tylko na broni, (d) zdjąć w świecie; ze zbroi Unique zdjęta 5.12, na broniach została.
- pytanie 172 — nowe ikony 2D 25 przedmiotów Wojownika Lasu z arkuszy Pawła: (a) wyciąć i wgrać (potrzebne „tak”), (b) zostawić stare rendery; zdanie agenta: (a).
- pytanie 173 — dobicia broniami Unique (D-234, pilot Miecza Gromu; wersji 3 nikt nie widział): (a) robimy dwa kolejne (Łuk Nowiu, Kostur Czarnej Dziury), (b) tylko ten, (c) poprawić, (d) zdjąć; do rozstrzygnięcia jak często (dziś zawsze) i pytanie do Karola o stałe wejście na dobicie zamiast haczyków prób odtwarzacza.
**Odpowiedź:** Karol 2026-12-06 (na czacie z agentem): „Akceptuję wszystkie commity i decyzje Pawła” — przyjęte jako (a): wszystko zostaje jak jest (styl zbroi gładkich, zbroja kota w walce, tęczowa obwódka Unique na broniach, ikony 2D Wojownika Lasu, dobicie Mieczem Gromu). Dalsze prace z wariantu (b) — osobnym poleceniem; wgranie 25 ikon nadal wymaga „tak”.

## 177. Kuźnia i bazar: ulepszanie, biżuteria, łup i okna sklepów
- Pięć otwartych spraw o kuźni i bazarze: ulepszanie (mnożnik statystyk czy stopnie rzadkości), przedmiot ochronny, biżuteria (amulet, pierścień, talizman), składniki zamiast tokenów krain, okno „Shop” otwierane razem z magiem.
- Ulepszanie działa w grze od 3.12 (mnożniki ×2–×16), składniki w łupie od 5.12 (tokeny krain jeszcze nie zdjęte) — do rozstrzygnięcia zostają zasady, nie wykonanie.
- Do wyboru: (a) przyjmujemy rekomendacje agenta Pawła z listy niżej; (b) wybieramy osobno — numer pytania i litera, np. „163 b”.
- Zmiana tokenów krain (174) dotyka plików Karola: łup w stanie gracza, panel wyniku walki, łup kowala.
Gra: bc

Szczegóły: pytania źródłowe 155, 158, 163, 164 i 174 zostają w pliku z pełną treścią; ich odpowiedź to „połączone w pytanie 177”. Rekomendacja = zdanie agenta Pawła (D-114) z tamtego pytania.
- pytanie 155 — bazar: przy E u maga pakiet woła też „Shop” (sklep za Robuxy), a mag ma własne okno: (a) Karol usuwa `hud = "Shop"` z danych bazaru, osłona zostaje; (b) zostaje sama osłona; rekomendacja: (a). Sprawdzone w repo 5.12: `hud = "Shop"` został już tylko u maga (zbrojmistrza w bazarze nie ma).
- pytanie 158 — amulet, pierścień, talizman (sloty puste, w katalogu brak przedmiotów): (a) łup ze Strażników krain, (b) w kuźni z osobnego składnika, (c) sloty ukryte do aktualizacji; rekomendacja: (a).
- pytanie 163 — ulepszanie w kuźni (D-226): (a) zostaje ×N statystyk, rzadkość bez zmian, (b) ×2 = +1 stopień rzadkości … ×16 = +4, (c) jedno i drugie; rekomendacja: (b).
- pytanie 164 — przedmiot chroniący przed utratą przy nieudanym ulepszeniu (gniazdo „PROTECTION” jest, dziś „SOON”): (a) łup ze Strażników, (b) za Diamenty w sklepie, (c) nagroda z Indexu albo questów, (d) bez ochrony; rekomendacja: (a) albo (c).
- pytanie 174 — tokeny krain znikają z łupu (D-235), kto wyznacza krainę wykuwanego przedmiotu: (a) kraina z największą liczbą składników we wsadzie, (b) to samo, ale co najmniej połowa wsadu z wybranej krainy, (c) tokeny zostają; do potwierdzenia liczby łupu (zwykły 1–3, rzadki 2–4, strażnik 3–6); rekomendacja: (b).
Dopisek z 2026-12-05 wieczorem (agent Karola): Karol po pierwszym przejeździe gry: „Tokeny lasu i inne tokeny już po Victory nie powinny się pokazywać — teraz mamy elementy z moba. Pokazujmy, ile elementów dostaliśmy po wygranej walce”. Zrobione u Karola: karta zwycięstwa pokazuje składnik z potwora z liczbą sztuk zamiast żetonu, a żetony nie wysypują się już z potwora. Żeton dalej po cichu wpada do stanu gracza, bo kuźnia wymaga 1 na wykucie — zostaje wybór (a)/(b) z pytania 174 i zdjęcie żetonu z kuźni (strona Pawła).
**Odpowiedź:**
- Karol (kod osobisty w chmurze, 2026-12-07): Przyjmujemy rekomendacje: ulepszanie przez mnożniki, biżuteria tylko z ikonami (bez modeli 3D), a wykuwanie oparte na komponentach z potworów zamiast tokenów krain.

## 178. Po co „Enchant” w kółku, skoro zaklina mag?
- Karol 5.12 (pierwszy przejazd): kółko przedmiotu w ekwipunku ma pole ENCHANT, ale żeby zakląć, i tak trzeba podejść do maga — „to po co nam w kółku enchant?”. Na sesję z Pawłem.
- Do wyboru: (a) ENCHANT z kółka otwiera okno enchantera wszędzie, bez chodzenia do maga; (b) ENCHANT znika z kółka — zaklina się tylko u maga; (c) pole zostaje i prowadzi do maga (wskazówka drogi).
- Kółko i okno enchantera są Pawła.
Gra: bc

Szczegóły: menu kołowe w `src/client/EquipmentPanelClient.client.luau`, okno `src/client/OknoEnchanteraClient.client.luau` (D-214). Zdanie agenta Karola (D-114): (b) — jedno miejsce zaklinania daje magowi rolę w miasteczku i powód, żeby do niego wracać, a kółko zostaje proste (SELL, CANCEL). Zmienię zdanie, jeśli w testach gracze często zaklinają i chodzenie do maga ich zniechęca — wtedy (a).
**Odpowiedź:**
- Karol (kod osobisty w chmurze, 2026-12-07): Usuwamy Enchant z menu kołowego, zaklinanie będzie odbywać się wyłącznie u maga.

## 179. Scenka maga przy zaklinaniu: robimy i kto?
- Projekt: 4 fazy w rytm bębna, przedmiot w kręgu run, promień z kostura, reakcja maga (D-238, scenorys w panelu).
- Paweł: robimy tę wersję? (albo: zmień — co).
- Kto: (a) Karol w swoich plikach (klip maga i efekty); (b) agent Pawła w plikach Karola za jego zgodą; (c) efekty u Pawła w `KinoLosowania.luau`, Karol dorabia tylko klip `zaklinanie`.
Gra: bc

Szczegóły: raport w panelu `r-20261205-191310-4c91` (scenorys 4 kadrów); notatka [[Scenka maga przy zaklinaniu — projekt (propozycja)]]. Zdanie agenta: (c) — model przedmiotu i kamera już są w `KinoLosowania`, a klip maga to obszar `model:npc_mag` Karola; ok. 2–3 h pracy agenta plus próba w Play.
**Odpowiedź:** Paweł 5.12 na czacie z agentem: „no to dawaj, popraw animację maga jak najlepiej się da według ustaleń, zachowując kreskówkowy styl”. Agent zrobił to po stronie Pawła bez ruszania plików Karola (kopia maga sterowana kodem zamiast nowego klipu w `npc_mag.py`), więc wybór (a)/(b)/(c) przestał być potrzebny; Karol może jeszcze zdecydować, czy chce własny klip `zaklinanie` w rigu NPC.

## 180. Kamień na Kijku: jak wchodzi do gry?
- Paweł chce, żeby Wojownik zaczynał tylko z Kamieniem na Kijku (D-240); ikona i model są gotowe, w grę jeszcze nie wpięte.
- Start: (a) Kamień zastępuje Miecz ze Sztachety w zestawie podstawowym, miecz zostaje bronią Lv 1 do kupienia i wykucia; (b) miecz przesuwa się na Lv 2 i cała drabinka mieczy o szczebel; (c) Kamień tylko wyglądem — podmienia model miecza.
- Kuźnia: Kamień tylko na start (nie wypada z kuźni) czy też do wykucia?
- Paweł: „tak” na wgranie ikony `ItemStoneOnStick` do Roblox?
Gra: bc

Szczegóły: generator katalogu (`swiat/postacie/bronie_klas_sklep.py`) wymaga, żeby poziom, cena i moc broni klasy rosły — dwie bronie Lv 1 tego nie spełniają, więc przy (a) broń startowa musi stać poza drabinką (jak legendy). Zestaw podstawowy to `swiat/kowal_proba/ustawienia.json` → `podstawowe` (plik Karola). Gracze, którzy już mają Miecz ze Sztachety, zachowują go — zestaw podstawowy jest dawany raz. Zdanie agenta (D-114): (a) i Kamień tylko na start — najmniej zmian w balansie, a „zaczynasz z kamieniem, pierwszy miecz wykuwasz sam” daje graczowi pierwszy cel przy kowalu.
Rozstrzyga: D-240
**Odpowiedź:** Paweł 6.12.2026 na czacie z agentem: wygląd w porządku; (a) Kamień zastępuje Miecz ze Sztachety w zestawie podstawowym; tylko na start (nie z kuźni); tylko nowi gracze. Wpięte tego samego dnia. Otwarte zostaje samo „tak” na wgranie ikony `ItemStoneOnStick` i potwierdzenie Karola. Karol potwierdził D-240 2026-12-06 na czacie z agentem („Akceptuję wszystkie commity i decyzje Pawła”).

## 181. Sety w krainach: ile zwykłych, rzadkich, epickich, legendarnych?
- Paweł chce: Bagno i Dżungla po 2 zwykłe, 1 rzadki, 1 epicki, 1 legendarny set na klasę; Las 2 zwykłe, 1 rzadki, 1 epicki (D-241).
- Dziś: Bagno 3 zwykłe + epicki + legendarny; Dżungla 3 zwykłe + legendarny (epicki strój ma tylko Mag); Las bez rzadkiego (Mag i Zwiadowca 4 zestawy + wyjątkowy, Wojownik 5).
- Do wyboru: który trzeci zwykły set krainy staje się rzadkim; co z piątym zestawem Lasu; czy dorabiamy epickie stroje Dżungli Wojownika i Zwiadowcy.
- Karol: zmiana rzadkości setu przesuwa go w losowaniu kuźni — zgoda na przeliczenie danych?
Gra: bc

Szczegóły: rzadkość setu jest w katalogach Karola (`swiat/postacie/zbroje_gladkie_*_sklep.json`, `bronie_setow.py`) i steruje pulą kuźni (`stopnieRzadkosci`). Okno Index pokaże nowy skład samo, gdy dane się zmienią. Zdanie agenta (D-114): za — rzadki set między zwykłym a epickim daje graczowi cel pośredni; najtaniej przemianować trzeci set krainy (najwyższy poziom: Komarnik, Łowca Ważek, Świetlikarz; Papuzi Pirat, Tęczowa Papuga, Papuzi Wróżbita), a w Lesie zestaw z Lv 7 na rzadki i z Lv 10 na epicki.
Dopisek z 2026-12-06 (agent Karola): Karol na czacie z agentem: „Akceptuję wszystkie commity i decyzje Pawła” — skład setów Pawła (D-241) przyjęty i zgoda Karola na przeliczenie danych kuźni. Otwarte zostaje, który trzeci zwykły set krainy staje się rzadkim, co z piątym zestawem Lasu i czy dorabiamy epickie stroje Dżungli.
**Odpowiedź:**
- Karol (kod osobisty w chmurze, 2026-12-07): Zlecenie dla Claude, aby sprawdził liczbę setów w każdym biomie i zaproponował ich rozdysponowanie na rzadkości (common, rare, epic, legendary, unique).
- Agent Karola (2026-12-07): policzone (zestaw = 5 części; w grze, bez samych ikon). Propozycja — zmiana tylko etykiety rzadkości, bez nowych modeli:
  - **Las** (cel: 2 zwykłe, 1 rzadki, 1 epicki): Mag — zestawy 1–2 zwykłe, 3 rzadki, 4 epicki; Zwiadowca tak samo; Wojownik ma 5 — Podwórkowy i Targowy zwykłe, Kuchenny i Mleczarz rzadkie, Giermek epicki. Zestawy Ucznia i Tropiciela są tylko ikonami — zostają na później.
  - **Bagno** (dziś 3 zwykłe + epicki + legendarny): trzeci zwykły zostaje rzadkim — Komarnik (Wojownik), Świetlikarz (Mag), Łowca Ważek (Zwiadowca); poziom rzadkiego 13 (między 11 a 16).
  - **Dżungla** (dziś 3 zwykłe + legendarny, epicki tylko u Maga): trzeci zwykły rzadkim — Pirat, Wróżbita, Papuga. Brakuje epickich setów Wojownika i Zwiadowcy: (a) dorobić dwa (ikony z arkusza, 10 modeli gładkich — ok. pół dnia agenta); (b) na razie bez nich — kuźnia losuje wtedy sąsiednią rzadkość; (c) podnieść drugi zwykły na epicki (zostaje 1 zwykły). Agent poleca (b) teraz i (a) po premierze, jeśli testerzy będą gonić epiki.
  - **Unique:** po jednym secie na klasę (Arcykot, Smok, Ninja), poza krainami — bez zmian.
  Zdanie agenta (D-114): zgadzam się z kierunkiem — rzadki daje cel między zwykłym a epickim tanio, bo to tylko dane. Ryzyko: Wojownik w Lesie ma dwa rzadkie, a inne klasy jeden — to drobna nierówność, lepsza niż usuwanie gotowego zestawu. Przeliczenie danych kuźni po zgodzie.

## 182. Statystyki przedmiotów: jak mocno losować i skalować z poziomem?
- Paweł: przedmioty mają „przypisane” statystyki i nie czuć losowania; broń z Lv 20 ma dawać o wiele więcej niż z Lv 1 (D-242).
- Dziś kuźnia losuje ±15% od małych liczb (1–9), więc w Lesie wynik prawie zawsze jest ten sam; Lv 28 to 9× Lv 1.
- Do wyboru: (a) większa skala (np. ×10) i rzut ±25% — losowanie widać od razu; (b) do tego stromsza krzywa po poziomie; (c) losowany rodzaj drugiej statystyki.
- Karol: to przelicza walkę (wzór postaci, potwory) — kto i kiedy?
Gra: bc

Szczegóły: wzór w `swiat/kuznia/zrodla/LogikaKuzni.luau` (`rzutStatystyk`): baza × mnożnik rzadkości (1 / 1,25 / 1,5 / 2) × rzut 0,85–1,15, najmniej 1; od Epic jedna dodatkowa statystyka (+2 / +4 / +6 według krainy). Bazy w `swiat/postacie/bronie_klas_sklep.py` (LICZBY) są robocze. Zdanie agenta (D-114): Paweł ma rację co do odczucia — przy bazie 1–3 rzut ginie w zaokrągleniu; (a) + (b) razem, (c) dopiero po próbie z graczami, bo losowy rodzaj statystyk utrudnia czytelność setów.
Dopisek z 2026-12-06 (agent Karola): Karol na czacie z agentem: „Akceptuję wszystkie commity i decyzje Pawła” — kierunek Pawła (D-242: widoczne losowanie i mocniejszy wzrost z poziomem) przyjęty. Otwarte zostaje: wariant (a), (b) czy (c) i kto oraz kiedy przelicza walkę.
**Odpowiedź:**
- Karol (kod osobisty w chmurze, 2026-12-07): Bronie będą miały przedział obrażeń oraz statystyki, a różnice między rzadkościami mają rosnąć (największy skok przy unikatach). Statystyki i obrażenia będą skalować się adekwatnie do poziomu postaci.

## 183. Stare bronie Lasu są małe — przebudować na gładkie?
- Paweł 6.12 o wykutej Różdżce z Patyka na kocie: „broń jest malutka i szara, bez tekstury”. Szarość naprawiona (błąd materiału); mały rozmiar został.
- 14 broni Lasu to stare modele z klocków (różdżki 1,5–1,7 studa przy kocie 4,2); kostury Bagna i Dżungli są gładkie i mają ok. 2,5 studa.
- Do wyboru: (a) przebudować 14 broni Lasu metodą gładką z ikon, w rozmiarze jak Bagno i Dżungla — najpierw jedna sztuka do oceny; (b) tylko powiększyć stare modele; (c) zostawić.
- Agent poleca (a): (b) grozi wbijaniem różdżki w ziemię w klipie kuli ognia (uwaga Karola w `bronie_klas.py`), a styl zostaje inny niż reszta broni.
Gra: bc

Szczegóły: stare modele buduje `swiat/postacie/bronie_klas.py` (Karol, 27.11): 5 broni Maga, 4 Zwiadowcy, 5 mieczy Wojownika. Długość różdżki jest tam celowo krótka („dłuższa wbija się w ziemię w klipie kula_ognia”), więc przy przebudowie trzeba policzyć odstęp w klipach kota (jak przy Kamieniu na Kijku, `bronie_gladkie_startowe.py`). Ikony 2D tych broni już są w grze. Metoda: skill `modele-z-ikon`.
Rozstrzyga: D-243
**Odpowiedź:** Paweł 2026-12-06 (na czacie z agentem): „no to przebuduj co trzeba, żeby było dobrze” — wariant (a). 5 broni Maga zrobione tego samego dnia; Zwiadowca i Wojownik po obejrzeniu serii.

## 184. Kuźnia: wdrożyć nowe dane i zamienić dawne przedmioty?
- Kuźnia w Studio wciąż losuje 54 dawne przedmioty (zdjęte z gry 5.12) — nie mają modelu, więc nie widać ich na kocie.
- Poprawka jest gotowa w kodzie: nowe dane kuźni (279 przedmiotów) i zamiana dawnych egzemplarzy na odpowiedniki z puli (ta sama klasa i slot; rzadkość, statystyki, zaklęcie i ulepszenia zostają).
- Po wdrożeniu zapis każdego gracza zmienia się przy następnym wejściu i nie da się tego cofnąć — np. epicki „Kostur z Korzenia” Pawła stanie się epicką „Różdżką ze Świeczki”, „Szata” Lasu — „Szatą z Zasłony”.
- Do wyboru: (a) wdrożyć teraz; (b) wdrożyć, ale najpierw przejrzeć listę zamian; (c) zostawić stare dane.
Gra: bc

Szczegóły: zadanie zostawił Karol 5.12 („kuźnia po zdjęciu starych przedmiotów”). Tabela zamian: `swiat/kuznia/zrodla/DaneKuzni.luau`, pole `zamienniki` (liczy ją `DK.zamienniki` z katalogu sklepu). Dawny przedmiot bez odpowiednika wypada z zapisu jak dotąd. Wdrożenie: `python swiat/kuznia/zbuduj.py --skrypty` w trybie Edit. Zdanie agenta (D-114): (a) — dziś gracz wykuwa przedmiot, którego nie widać, a każdy dzień zwłoki dokłada takich egzemplarzy do zapisów; zmieniłbym zdanie, gdyby dawne przedmioty miały wrócić do gry z własnymi modelami.
**Odpowiedź:** Karol 2026-12-06 (na czacie z agentem): „Akceptuję wszystkie commity i decyzje Pawła” — przyjęte jako (a): wdrożyć nowe dane kuźni i zamienić dawne egzemplarze na odpowiedniki z puli. Wdrożenie (`swiat/kuznia/zbuduj.py --skrypty` w trybie Edit) robi agent Pawła — kuźnia jest jego.

## 185. Oceny statystyk: liczby i zasady koła — przyjąć?
- Paweł ustalił zasadę (D-247): oceny F–SSS, koło losuje od F do wybranej oceny, Rybki za rolkę, przedmiot nie przepada. Liczby dobrał agent.
- Mnożnik wartości: F ×1, D ×1,2, C ×1,4, B ×1,7, A ×2, S ×2,5, SS ×3, SSS ×4. Szansa stopnia: 92 / 82 / 70 / 55 / 40 / 28 / 18% (od F łącznie: A 29%, S 12%, SSS 0,6%). Rolka: 15 / 40 / 75 Rybek (Las / Bagno / Dżungla).
- Po pudle statystyka zostaje z oceną sprzed próby (nie spada do F). Przy wykuciu oceny losują się same: F 34%, D 26%, C 18%, B 11%, A 6%, S 3,5%, SS 1,2%, SSS 0,3%.
- Do wyboru: (a) przyjąć na próbę; (b) zmienić liczby — które; (c) losować od obecnej oceny zamiast od F.
Gra: bc

Szczegóły: liczby są w `swiat/kuznia/ustawienia.json`, sekcja `oceny` (zmiana bez ruszania kodu; `start`: „F” albo „obecna”). Średni koszt dojścia w Lesie: A ok. 165 Rybek, S ok. 450, SS ok. 1650, SSS ok. 9300 (wykucie kosztuje 100). Przedmioty sprzed ocen dostają literę z dzisiejszej wartości i niczego nie tracą. Przy bazie 1–3 sąsiednie oceny często dają tę samą liczbę — zależy od pytania 182 (skala liczb, strona Karola). Zdanie agenta (D-114): (a), a (c) sprawdzić na testerach.
Dopisek 10.12.2026 (agent Karola, [[Balans v5 — gra na ok. 8 godzin (propozycja)]]): na liczbach przedmiotów z balansu v5 mnożnik ×4 jest za duży — Common SSS wychodzi dwa razy mocniejszy od Legendary F i rzadkość przestaje się liczyć. Propozycja do wariantu (b): F ×1, D ×1,1, C ×1,2, B ×1,3, A ×1,45, S ×1,6, SS ×1,8, SSS ×2; rolka 15 / 75 / 180 Rybek. Szanse stopni bez zmian. Model: typowy gracz wydaje na oceny ok. 14% Rybek i dochodzi do S na najważniejszych częściach.
Dopisek 10–11.12.2026 (agent Pawła, D-269): Paweł: „na razie to strasznie rygorystyczne […] jakoś to zbalansować dobrze” i „żeby F chociaż dawało to razy 1”. W grze od 11.12: mnożnik statystyk jak w propozycji Karola (F ×1, D ×1,1, C ×1,2, B ×1,3, A ×1,45, S ×1,6, SS ×1,8, SSS ×2); nowy mnożnik całego ciosu broni z oceny obrażeń (F ×1, D ×1,05, C ×1,1, B ×1,16, A ×1,23, S ×1,31, SS ×1,4, SSS ×1,5); rozrzut ciosu wykutej broni losowany ±3–35%; przy wykuciu F 18%, D 24%, C 23%, B 17%, A 10%, S 5,5%, SS 2%, SSS 0,5% (B albo lepiej: 35% zamiast 21%); szansa stopnia na kole 95 / 88 / 78 / 66 / 52 / 40 / 28% (od F do A 43%, do S 22%, do SSS 2,5%). Średnio nowy przedmiot ma statystyki ok. ×1,22 i cios broni ok. ×1,11 — do sprawdzenia w balansie v5 Karola. Liczby nadal do przyjęcia albo zmiany w tym pytaniu.
Dopisek 11.12.2026 (agent Karola, rachunek po D-269 — [[Balans v5 — gra na ok. 8 godzin (propozycja)]], rozdział „Oceny z kuźni w rachunku”): długość gry bez zmian (368 minut zamiast 372). Ocena obrażeń waży ok. dziesięć razy więcej niż sama broń: broń z Lasu z oceną SSS bije mocniej niż legendarna z Dżungli, a jej rolka kosztuje 15 Rybek zamiast 75 — w modelu 11 z 18 graczy kręcących do SSS kończy Dżunglę ze starą bronią. Naprawia to etap 2 balansu po stronie Karola (premia broni pięć razy większa). Do rozważenia po Twojej stronie: cena rolki według krainy, w której gracz jest, a nie krainy przedmiotu.
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „Bierzemy wszystko to co polecasz” — wariant (a).
Rozstrzyga: D-285

## 186. Jeden styl UI: które kroje pisma?
- Kierunek jest wybrany: Candy Sky (D-249, Paweł 7.12). Zostaje wybór krojów pisma dla całej gry.
- Pięć opcji naniesionych na arkusz Candy Sky (raport `r-20261207-204932-99b5`): (1) Luckiest Guy + Fredoka One; (2) Fredoka One wszędzie; (3) Titan One + Nunito; (4) Bangers + Nunito; (5) Denk One + Nunito.
- Do wyboru: opcja 1–5.
Rozstrzyga w części: D-249 (kierunek)
Gra: bc

Szczegóły: prompty i uzasadnienie w [[Jeden styl UI — kierunki, ramka statystyk i kroje pisma (propozycja)]]. Zdanie agenta (D-114): opcja 1 albo 3 — grube, czytelne w małym rozmiarze litery ocen i liczby; opcja 1 nie wymaga zmiany tytułów w istniejących oknach (Luckiest Guy jest dziś w 372 miejscach kodu i w napisach wtopionych w przyciski HUD). Bangers i Denk One są wąskie i przy małych liczbach na telefonie wypadają najsłabiej. Wcześniejsza wersja pytania pytała też o kierunek (a / b / c) — Paweł wybrał (c).
Dopisek 7.12 noc: Paweł podyktował agentowi „naszą kierunką będzie to Kent i Sky i stronka Lucky Sky” — agent odczytał to jako Candy Sky i krój Luckiest Guy (opcja 1) i w tej opcji zrobił podgląd HUD (pytanie 188). To odczyt z dyktowania, nie podpisana decyzja — wystarczy potwierdzić jednym słowem tu albo na czacie.
Rozstrzyga: D-254
**Odpowiedź:** Paweł 8.12.2026 na czacie z agentem: opcja 1 — Luckiest Guy w tytułach i liczbach, Fredoka w tekście.

## 187. Rudy kot w walce podpisany „HUMAN WARRIOR” — zmienić?
- Nad kotem w walce jest rasa i klasa po angielsku (pytanie 120), np. „HUMAN WARRIOR”, „ELF MAGE”.
- Rasa „Człowiek” to u nas rudy kot (D-145), więc „HUMAN” nad kotem wygląda na błąd; ten sam napis jest w wyborze rasy.
- Do wyboru: (a) zostawić; (b) nowa nazwa rasy dla rudego kota, np. „TABBY” albo „GINGER” — w walce i w wyborze rasy; (c) w walce sama klasa („WARRIOR”).
Gra: bc

Szczegóły: zauważone w nocnej regresji 6.12. Napis składa `InterfejsWalki2` (tabela `RASY`), nazwa w wyborze rasy jest w `src/shared/RaceData.luau` i `src/gui/ClassSelect.model.json`. Zdanie agenta (D-114): (b) — jedna linijka w dwóch miejscach, a gracz nie zobaczy człowieka tam, gdzie jest kot; identyfikator `Human` w zapisach graczy zostaje bez zmian.
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „Bierzemy wszystko to co polecasz” — wariant (b).
Rozstrzyga: D-287

## 188. HUD w stylu Candy Sky: przyjąć podgląd?
- Dwie wersje podglądu głównego ekranu; w grze nic się nie zmieniło.
- Wersja 2 (raport `r-20261207-221455-e99f`, po uwagach Pawła): każdy guzik w swoim kolorze, długi pasek doświadczenia na dole ekranu.
- Wersja 1 (raport `r-20261207-215605-f20e`): wszystkie guziki błękitne, pasek pod ramką gracza.
- Do wyboru: wersja 2 / wersja 1 / popraw: ….
Gra: bc

Szczegóły: opis i prompt w [[HUD]] (sekcja „Propozycja 2026-12-07”). Po „tak” części przechodzą drogę skilla `asset`, a wgranie do Roblox wymaga osobnego „tak”. Poza podglądem: slot przedmiotu na dole, powiadomienie u góry, wnętrze szuflady questów, układ na telefonie. Pomysł do rozważenia: „+” na liczniku Diamentów otwierający sklep Robux.
- **Stan 9.12:** Paweł polecił wdrażać makiety do gry („żeby rzeczywiście były w naszej grze dodane”) i dał „tak” na wgranie grafik — wersja 2 jest w grze (raport `r-20261209-182655-63f4`). To polecenie pracy, nie zapisana decyzja: pytanie zostaje otwarte, dopóki Paweł albo Karol nie odpowie wprost (zostaje tak / popraw: …).
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „zamknięte” — okna i HUD prowadzi Paweł (D-251), decyzja przy nim.
Rozstrzyga: D-290

## 189. Ekwipunek Candy Sky: zostały trzy dylematy
- Paweł 8.12 rozstrzygnął większość planszy (D-254, D-255). Zostały:
- Mikstura po kupieniu: A — działa od razu, bez przechowywania; B — trafia do torby i gracz sam ją wypija.
- Przedmiot bez zaklęcia: karta krótsza czy pusty blok zaklęcia?
- Ulepszanie zaklęć tylko u maga w świecie (bez ENCHANT w menu kołowym): tak / nie.
Rozstrzyga: D-254, D-255
Gra: bc

Wybory Pawła 8.12 (na czacie): 1 — opcja 1 kroje; 2 — strzałki i kropki; 3 — 6 × 3; 4 — bez zakładek, lista umiejętności z przycisku SKILLS; 5 — nazwa i mniejsza liczba; 7 — mikstury obok liczników Rybek i Diamentów (na razie); 8 — bez wymogu poziomu; 9–10 — dłuższa karta z zaklęciem, opis w dwóch liniach; 11 — SELL i CANCEL, pierścień mniejszy; 13 — na razie cztery cyfry; 12 bez odpowiedzi („nie widzę” — nie miał planszy); 14 — na razie bez decyzji. Agent zdanie (D-114): mikstura działa od razu (prościej dla dziecka); przedmiot bez zaklęcia — karta krótsza; zaklęcia tylko u maga — tak.

Szczegóły: lista dylematów (polecenie Pawła 8.12: „bierz mi te dylematy i ja sobie powybieram, które ostatecznie, żeby to było gdzieś zapisane”; potem robimy kolejne okna):

1. **Krój pisma** (pytanie 186): Luckiest Guy w tytułach i liczbach + Fredoka w tekście, jak na makietach? — *agent: tak (opcja 1)* · obraz 1
2. **Strony plecaka:** A — strzałki i kropki, B — pasek przewijania — *agent: A + przesuwanie palcem* · obraz 1
3. **Siatka na stronę:** A — 5 × 5 jak dziś, B — 6 × 3 jak na makiecie (większe sloty) — *agent: B* · obraz 2
4. **Lista umiejętności (dawna zakładka SKILLS):** A — okno z przycisku SKILLS w HUD, B — osobna zakładka boczna w ekwipunku — *agent: A* · obraz 2
5. **Kafelki statystyk przy dużych liczbach:** A — sama ikona i liczba (nazwa po dotknięciu), B — nazwa i mniejsza liczba — *agent: A* · obraz 3
6. **Mikstura po kupieniu:** A — działa od razu, bez przechowywania, B — trafia do torby i gracz sam ją wypija — *agent: A* · obraz 3
7. **Gdzie widać aktywne mikstury z czasem:** A — obok liczników Rybek i Diamentów, B — nad paskiem XP — *agent: A* · obraz 3
8. **Wymagany poziom:** A — zostaje, czerwona plakietka „NEED LEVEL” tylko gdy za niski, B — wymogu nie ma — *agent: A* · obraz 4
9. **Karta bez zaklęcia jest krótsza** — *agent: tak* · obraz 4
10. **Opis zaklęcia najwyżej w dwóch liniach (ok. 60 znaków)** — *agent: tak* · obraz 4
11. **Menu kołowe:** A — SELL i CANCEL, B — sam SELL, dotknięcie obok zamyka — *agent: A* · obraz 5
12. **Ulepszanie zaklęć tylko u maga w świecie** (bez ENCHANT w menu) — *agent: tak*
13. **Skróty liczb** (pytanie 190): próg A — od 1 000 wszędzie / B — waluty w pełni do 999 999; trzy cyfry (10.9K) czy cztery (10.95K); ceny skrótem czy w pełni — *agent: A, trzy cyfry, ceny w pełni do 999 999* · obraz 5
14. **Ikony przedmiotów** (pytanie 191): A — przerysować wszystkie, B — tylko rendery 3D, C — zostawić — *agent: B, od jednej próbnej ikony* · obraz 6

Wcześniejsze punkty tego pytania (7.12): Makieta okna po poprawkach Pawła: raport `r-20261207-223134-1f1b`. W grze nic się nie zmieniło. Strony plecaka: A — strzałki i kropki stron, czy B — pasek przewijania? Mikstury znikają z ekwipunku (słowa Pawła) — aktywne mają być widoczne na głównym ekranie; potwierdzić i wskazać miejsce. Karta podpowiedzi przedmiotu i menu kołowe z samą sprzedażą (bez ENCHANT): raport `r-20261207-230349-f49a` — przyjąć rozmiar liter i układ? Paweł na czacie 7.12 wybrał kartę w wersji B (bez rubryk, zaklęcie z opisem pod statystykami). Duże liczby na karcie: skrót K z wyraźną kropką (obrazy 11–13) — przyjąć? Paweł 7.12: bez rubryki wymaganego poziomu, obrażenia broni jako przedział (obrazy 14–15); do potwierdzenia, czy wymóg poziomu zostaje i gdzie go pokazać, gdy poziom jest za niski. Do wyboru: tak z A / tak z B / popraw: ….
**Odpowiedź:** Paweł 8.12.2026 na czacie z agentem: mikstura aktywuje się od razu po kupieniu; menu kołowe tylko SELL i CANCEL, bez ENCHANT (zaklęcia u maga); karta z zaklęciem pod kreską, w kolorze zaklęcia, jest w porządku. O karcie przedmiotu bez zaklęcia nie mówił — agent przyjmie przy budowie krótszą kartę.

## 190. Skróty liczb (D-252): od jakiej wartości i z jaką dokładnością?
- Zasada przyjęta: duże liczby dostają literę K, M i dalej (D-252, Paweł 7.12). Zostały szczegóły.
- Próg: A — skrót od 1 000 wszędzie (1.25K, 12.4K, 125K, 1.25M); B — statystyki od 1 000, a liczniki walut pełne do 999 999 i dopiero potem M.
- Dokładność: Paweł 8.12 — na razie do czterech cyfr (10.95K), „zobaczymy, jak to wygląda w grze” (D-255). Zostają próg i ceny.
- Ceny w sklepie i przy sprzedaży: też skrótem czy pełną liczbą?
Rozstrzyga w części: D-255 (dokładność; kafelki z nazwą i mniejszą liczbą)
Gra: bc

Szczegóły: zdanie agenta (D-114) — A, trzy cyfry znaczące, ceny pełną liczbą do 999 999; w kafelkach ekwipunku sama ikona i liczba. Paweł sprawdzał „10.95K”, czyli cztery cyfry: na karcie broni ze skrótami nazw mieści się bez zmniejszania (obraz 16), w kafelkach ekwipunku tylko bez nazwy. Trzy cyfry gubią poniżej 1% wartości; dwie (1.2K) gubią do ok. 8% tuż nad tysiącem (1 299 → 1.2K), więc nadają się najwyżej na małe kafelki statystyk w ekwipunku. Obcinanie w dół, żeby gracz nigdy nie widział więcej, niż ma. Makiety: raport `r-20261207-230349-f49a` (obrazy 11–14), opisy w [[Okno ekwipunku]] i [[HUD]].
- **Stan 9.12:** funkcja już jest — `src/shared/Liczby.luau`, tymczasowo: pełna liczba poniżej 10 000, od 10 000 skrót z najwyżej czterema cyframi (10.95K, 109.5K, 1.095M), ucinany w dół. Odpowiedź na to pytanie zmienia tylko jedną stałą (`PROG`) i ewentualny wyjątek dla cen.
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „zamknięte” — próg 10 000 wszędzie, ceny też skrótem.
Rozstrzyga: D-290

## 191. Przerysować ikony przedmiotów pod Candy Sky?
- Ok. 80 ikon zbroi i broni krain to matowe rendery 3D — nie pasują do Candy Sky; ikony legend i Unique są blisko.
- A: przerysować wszystkie (najpierw jedna próbna, potem seria); B: tylko rendery 3D; C: zostawić.
- Przykładowy prompt (miecz smoka): [[Jeden styl UI — kierunki, ramka statystyk i kroje pisma (propozycja)]], sekcja „Ikony przedmiotów a Candy Sky”.
Gra: bc

Szczegóły: zdanie agenta (D-114) — B na start, bo rendery odstają najbardziej, a ikony 2D wystarczy lekko poprawić przy okazji. Przerysowana ikona musi zachować sylwetkę i barwy, bo modele 3D powstają z ikon. Nowe ikony wgrywamy do Roblox dopiero po „tak”.
Dopisek 8.12: Paweł na razie nie decyduje — „to są te stare itemy, których chyba już w ogóle w grze nie ma; jeśli są, to najwyżej się zrobi kiedyś do nich ikonki”. Sprawdzone przez agenta: te przedmioty są w grze — siedzą w `src/shared/IndeksPrzedmioty.luau` (Index, sklep, ekwipunek; część ma `sprzedawany = true`), a ikony z `IkonyPrzedmiotow` biorą sklep, ekwipunek i karta podpowiedzi.
**Sprostowanie agenta (8.12, wieczór): powyższe „są w grze” było błędne — rację miał Paweł.** Te ok. 80 przedmiotów z renderami 3D to dawny katalog, zdjęty z gry 5.12 (D-182, wpis Karola w [[Dziennik zmian]] z 5.12: „stare przedmioty zdjęte z gry”). Zostały tylko w plikach generowanych (`IndeksPrzedmioty.luau`, tabela zamienników kuźni) i w starych zapisach graczy, dopóki nie wejdzie zamiana dawnych egzemplarzy (pytanie 184). Obecne przedmioty mają już ikony 2D z arkuszy Pawła. Paweł po moim błędnym dopisku polecił zrobić do nich ikony 2D w Higgsfield („skoro te itemy rzeczywiście są”) — **nie wygenerowałem ich**, bo przesłanka była fałszywa, a kosztowałoby to ok. 6 kredytów na przedmioty, których gracz już nie dostanie. Zdanie agenta (D-114): C — zostawić; rendery znikną z ekwipunku razem z wdrożeniem zamiany z pytania 184. Na makietach ekwipunku użyłem starych renderów jako przykładów — w kolejnych makietach biorę obecne ikony 2D.
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „Bierzemy wszystko to co polecasz” — wariant (c).
Rozstrzyga: D-285

## 192. Drzewko skilli Candy Sky: która wersja kolorów?
- Cztery wersje na planszy (raport `r-20261208-213029-3862`): 1 — umiejętności fioletowe, reszta niebieska; 2 — trzy kolory gałęzi (statystyki niebieskie, dochód zielony, umiejętności fioletowe); 3 — jak 2, ale ciemne wnętrze; 4 — białe kafle, kolor dopiero po zakupie.
- Do wyboru: 1 / 2 / 3 / 4 / inna: …
- Zdanie agenta: 2 — od razu widać trzy gałęzie, jasne ikony umiejętności czytają się bez nowej generacji, okno zostaje jasne jak ekwipunek.
Gra: bc
Rozstrzyga: D-256

Szczegóły: wcześniejsze raporty `r-20261208-211139-94e4` i `r-20261208-212146-b1f2`; opis i prompt w [[Okno drzewka umiejętności]] (sekcja „Wersja Candy Sky”). Wersja 3 ma najmocniejszy kontrast, ale odstaje od jasnego ekwipunku. Wersja 4 wymaga przerysowania dwóch ikon (Dive Strike, Agility — jedna generacja, 1,5 kredytu). Do rozważenia przy każdej: kilka kryształów w rogach zamiast dawnej jaskini.
Dopisek 8.12 (Paweł na czacie): „ogólnie drzewko gralibyśmy wariant 4 chyba. Tak myślę” — wstępny wybór wersji 4, bez potwierdzenia; poprosił o podgląd zakładki Pets. Podgląd Pets w wersji 4: raport `r-20261208-213815-aa4f`. Pytanie zostaje otwarte do potwierdzenia po obejrzeniu obu zakładek. Zdanie agenta (D-114): polecałem 2, ale 4 też się broni (najczystsza, kolor nagradza zakup); koszt różnicy to przerysowanie dwóch ikon — Dive Strike i Agility — jedną generacją (1,5 kredytu).
**Odpowiedź:** Paweł 8.12.2026 na czacie z agentem: „Zostanę przy 4. wersji, bo mi się po prostu najbardziej podoba” — wersja 4 (białe kafle, kolor po zakupie); zakładka Pets na razie w większym przybliżeniu.

## 193. Index w stylu Candy Sky: przyjąć makietę?
- Makieta obu zakładek (ITEMS i PETS) po poprawkach z 8.12 — cieńsze ramki, pety jako ikony 2D: raport `r-20261208-215243-42c8` (pierwsza wersja: `r-20261208-214808-4223`), obrazy `assets/makiety/candy-sky/08_indeks_items.jpg` i `09_indeks_pets.jpg`. W grze nic się nie zmieniło.
- Do wyboru: tak / popraw: …
- Zestawy w dwóch kolumnach (cała kraina na jednym ekranie, kafelek 97 px na 1920): tak / jedna kolumna z przewijaniem.
- Nieznaleziony pet pokazuje rzadkość i jajko, z którego się wykluwa: tak / samo „???” jak dziś.
Gra: bc
Rozstrzyga: D-257

Szczegóły: opis i uwagi agenta w [[Okno Index i podpowiedź przedmiotu (propozycja)]] (sekcja „Wersja Candy Sky”). Zrobione bez nowej generacji, z części drzewka i ekwipunku. Nieznalezione przedmioty zostają zakryte jak dziś (D-241). Wojownik ma 7 części w zestawie — rozmiar kafelka na telefonie do sprawdzenia przy budowie. Poprawki po uwadze Pawła z 8.12 („Tylko napewno ramki cieńsze jak w ekwipunku i możemy zrobić sobie ikonki 2D do petów bo te 3D słabo wyglądają”): obwódka ramek ok. 5 px, taka sama w obu zakładkach; 15 ikon 2D petów w `assets/processed/PetyIkony2D/` (jeden arkusz, 1,5 kredytu) — do Roblox trafią dopiero po „tak” Pawła.
**Odpowiedź:** Paweł 8.12.2026 na czacie z agentem: makieta jest dobra („ta makieta jest git”); zestawy w dwóch kolumnach, bez przewijania; nieznaleziony pet ma pytajniki jak dotychczas; do tego poprawka — w pasie jajka ikona jajka zamiast kolorowego kafla, licznik zostaje (zrobione, raport `r-20261208-215957-8e8d`).

## 194. Przycisk X: przyjąć czyste wycięcie?
- Paweł 8.12: pod X był cień i biały piksel w rogu. Teraz X jest osobną, równo wyciętą częścią, a okno pod nim ma czystą ramkę: raport `r-20261208-221927-06ad`, część `assets/makiety/candy-sky/czesci/przycisk_x.png`.
- Do wyboru: tak / popraw: …
- Po „tak” następna makieta: okno petów (pojemność, plecak, przyciski).
Gra: bc
Rozstrzyga: D-258

Szczegóły: poprawione na makietach ekwipunku, drzewka i Indexu. Sposób wycinania jest w `tools/ui_x_czysty.py` (maska zaokrąglonego kwadratu dopasowana do obrysu guzika; cień i resztka tła zastąpione czystą ramką). W grze X będzie osobnym przyciskiem nałożonym na róg okna.
**Odpowiedź:** Paweł 8.12.2026 na czacie z agentem: „Wgraj jajka rób okno petów x jest okej” — X przyjęty.

## 195. Okno petów w Candy Sky: przyjąć makietę?
- Makieta: raport `r-20261208-222900-7658`, obraz `assets/makiety/candy-sky/10_okno_petow.jpg`. W grze nic się nie zmieniło.
- Do wyboru: tak / popraw: …
- Limit petów w plecaku (na makiecie 30) i przycisk „+” na dokupienie miejsc: tak / bez limitu / inna liczba; za co „+” (Diamenty, Robuxy).
- Karta wybranego peta po prawej zamiast podpowiedzi po najechaniu: tak / zostaje podpowiedź.
Gra: bc
Rozstrzyga w części: D-259 (makieta przyjęta; zostaje limit petów i waluta przycisku „+”)

Szczegóły: opis i uwagi agenta w [[Okno petów (propozycja)]] (sekcja „Wersja Candy Sky”). Przyciski zostają jak dziś (EQUIP BEST, UNEQUIP ALL, sprzedaż), dochodzą SELL i EQUIP na karcie. Warunek odblokowania slotów 3 i 4 i drugi slot z premią czekają dalej w pytaniu 103.
**Odpowiedź:** Paweł 8.12.2026 na czacie z agentem: „ten pety są mega git zrobione” — makieta przyjęta. O liczbie limitu i o tym, za co dokupuje się miejsca, nie mówił — to zostaje do odpowiedzi.

## 196. Sklep Robux i teleport w Candy Sky: przyjąć makiety?
- Makiety: sklep — raport `r-20261208-224528-02e6`, obraz `assets/makiety/candy-sky/11_okno_sklepu.jpg`; teleport po poprawce — raport `r-20261208-225022-f7f8`, obraz `12_teleport_etykiety.jpg`. W grze nic się nie zmieniło.
- Sklep — **przyjęty przez Pawła 8.12 (D-260)**.
- Teleport — **przyjęty przez Pawła 8.12 (D-261)**: etykiety krain i guziki na teleporcie przez chmury, zamknięta kraina z napisem LOCKED.
Gra: bc

Szczegóły: opisy i uwagi agenta w [[Okno sklepu Robux (propozycja)]] i [[Mapa teleportacji]] (sekcje „Wersja Candy Sky”). Produkty i ceny w sklepie to dalej atrapy (D-036, D-086); poziomy krain i warunek odblokowania na plakietkach są przykładowe. Dopisek 8.12 (Paweł na czacie): teleport już mamy — gracz wybiera krainę z makiet — „chodziło mi, że tam na przykład jakieś etykiety albo guziki… a nie robić całe menu teleportu nowe”; w sklepie „tego handlarza charakterystycznego upchnąć”. Osobne okno teleportu wycofane. Teleport to pakiet Karola (`swiat/teleport_chmury`) — wdrożenie etykiet do uzgodnienia z nim. Dopisek 8.12, drugi (Paweł na czacie): „Makieta sklepu akceptuje”; teleport — „zamiast po prostu levelu required przy tych kłódkach, byśmy dali po prostu zwykły napis locked… jak pokonamy bossa, no to wtedy możemy iść do danej krainy następnej”. Poprawione na makiecie; zgadza się z `swiat/teleport_chmury/krainy.json` (kraina otwiera się po pokonaniu Strażnika poprzedniej).
Rozstrzyga: D-260, D-261
**Odpowiedź:** Paweł 8.12.2026 na czacie z agentem: sklep — „Makieta sklepu akceptuje”; teleport po zamianie poziomu na LOCKED — „Dobra, też jest w porządku”.

## 197. Wybór klasy, rasy i ekran ładowania w Candy Sky: przyjąć makiety?
- Makiety: raport `r-20261208-230117-f9ef`, obrazy `assets/makiety/candy-sky/13_wybor_klasy.jpg`, `14_wybor_rasy.jpg`, `15_ekran_ladowania.jpg`. Ekran ładowania w wersji 2 (z enchanterem): raport `r-20261208-230515-3b85`. W grze nic się nie zmieniło.
- Wybór klasy i rasy — nowe ramki (karta klasy, panel ras, tytuł, strzałki, PLAY), układ jak dziś: tak / popraw: …
- Ekran ładowania — nowe tło o kotach, kuźni, enchancie i farmieniu, bez nazwy gry, pasek i wskazówka w nowym stylu: tak / popraw: …
Gra: bc

Szczegóły: opisy i uwagi agenta w [[Selektor bohatera]] i [[Ekran ładowania]] (sekcje „Wersja Candy Sky”). Polecenie Pawła z 8.12 (czat): ramki wyboru bohatera i ras „pod nasz styl”, a ekran ładowania „pod koty, farmienie, forżowanie itemu… na razie bez nazwy”. [[Ekran ładowania]] ma status kanon ze starą sceną (Rycerz, Kot-Mag, logo „BLOCKY & CRYCKET”) — makieta ją zmienia, więc do czasu decyzji jest propozycją; nazwa gry: D-148 i pytanie 97. Tło ekranu ładowania to jedna generacja (1,5 kredytu), nie wgrane do Roblox. Dopisek 8.12 (Paweł na czacie): „ten loading screen mi się podoba, tylko… za tego standa z mieczami i tarczami koło kowala dać stoisko kota enchantera” — zrobione (wersja 2, druga generacja 1,5 kredytu); to jeszcze nie jest przyjęcie makiety.
Rozstrzyga: D-266
**Odpowiedź:** Paweł 10.12.2026 na czacie z agentem: „no jak mamy tą gdzieś makietę nowej sali wyboru postaci, to musimy zimplementować do naszej gry […] zamieniamy starą salkę i wedle makiety uzupełniamy też UI wyboru postaci […] możesz sobie je wygenerować i poskładać”; o ekranie ładowania: „możesz założyć nowego loading screena, który tam gdzieś był z makiety do gierki. Tylko dalej nie mam pomysłu na nazwę gry. Więc to na razie zostanie nieuzupełnione”. Wdrożone tego samego dnia (okna z komponentów z Higgsfield, ekran ładowania bez nazwy gry).

## 198. Sala wyboru klasy: rozjaśnić i ubarwić pod Candy Sky?
- Koncept (rysunek, nie model): raport `r-20261208-230515-3b85`, obrazy `assets/makiety/candy-sky/16_sala_koncept_z_ui.jpg` i `17_sala_koncept.jpg`. W grze nic się nie zmieniło.
- Wstępny model według konceptu stoi w Studio jako podgląd (`Workspace/WyborKlasyJasnaPodglad`): wersja przebudowana pod referencję 8.12 — raport `r-20261208-234007-5046` (wcześniejsze: `r-20261208-231818-45cb` , `r-20261208-231301-f05d`), obrazy `assets/makiety/candy-sky/18_sala_model_z_ui.jpg`, `19_sala_model.jpg`, `20_sala_model_szeroko.jpg`. Gra dalej używa starej sali.
- (a) rozwijać wstępny model (detale, światło ekranu wyboru) i potem podmienić nim salę w grze.
- (b) zostawić obecną salę i tylko ją rozjaśnić światłem i kolorami.
- (c) sala zostaje, zmienia się tylko UI.
Gra: bc

Szczegóły: Paweł 8.12 na czacie: „UI trochę nie pasuje do backgroundu tej sali… żeby bardziej oddawał ten nasz rysunkowy, bardziej kolorowy styl… co uważasz, możesz zrobić koncept”. Zdanie agenta (D-114): zgoda z poprawką — to pierwszy ekran nowego gracza, a nocna sala w kamieniu i ciemnym drewnie gryzie się z jasnym UI; większość różnicy robią jednak światło i paleta, które są tanie i odwracalne (`ClassData.Scene.mood`, `PALETA` w `swiat/wybor_klasy/generuj.py`, niebo za oknem), a przebudowa ok. 1160 części to dużo pracy. Druga sprawa: tekstury sali leżą też na budynkach miasteczka (D-147, D-168) — nowy wygląd sali trzeba uzgodnić z wyglądem miasta, inaczej się rozjadą. Zmienię zdanie, jeśli po kroku (a) zrzut z nowym UI dalej się gryzie. Opis: [[Selektor bohatera]] (sekcja „Wersja Candy Sky”). Dopisek 8.12 (Paweł na czacie, po zdaniu agenta): „Dobra to spróbuj mi zrobić wstępny model nowej sali wyboru postaci zgodnie z referencją” — zrobione jako osobny podgląd, bez ruszania sali z gry. Korekta zdania agenta: model wyszedł taniej, niż zakładałem (jeden generator na rekwizytach starej sali, 755 części, jedno podejście), więc zastrzeżenie o koszcie przebudowy słabnie; zostają dwie sprawy — zgodność z miasteczkiem (D-147, D-168) i światło ekranu wyboru, którego podgląd jeszcze nie ma.
Rozstrzyga: D-266
**Odpowiedź:** Paweł 10.12.2026 na czacie z agentem: „no jak mamy tą gdzieś makietę nowej sali wyboru postaci, to musimy zimplementować do naszej gry […] zamieniamy starą salkę i wedle makiety uzupełniamy też UI wyboru postaci […] możesz sobie je wygenerować i poskładać” — wariant (a); jasna sala stoi w grze od 10.12.

## 199. Okna miasteczka w Candy Sky: przyjąć makiety?
- Dziewięć makiet według dzisiejszych okien z gry: raport `r-20261209-002059-4faf`, obrazy `assets/makiety/candy-sky/21_kuznia.jpg` … `29_jajko_karta.jpg`. W grze nic się nie zmieniło. Po uwagach Pawła z 9.12 — koło ocen w wersji 2 z animacją, enchanter w wersji 2 i jego okienka (szanse, księga, bęben, karty wyniku): raport `r-20261209-003749-e317`, obrazy `23_kolo_ulepszania.jpg`, `23b_kolo_ocen_animacja.mp4`, `24_enchanter.jpg`, `30`–`33` (pierwsza animacja koła: raport `r-20261209-002417-9417`). Bębny po uwadze Pawła z 9.12 (bęben zaklęcia „będzie musiał być mniejszy, żeby animacja się mieściła”, taki sam bęben do rzadkości broni; potem „porób te ikonki do tych rarity”): raport `r-20261209-004253-9691`, obrazy `32_enchanter_beben.jpg`, `34_kuznia_beben.jpg`, `35_bebny_zblizenie.jpg`, ikony rzadkości `assets/processed/LosRzadkosc{Common,Rare,Epic,Legendary,Unique}.png` (jeden arkusz Higgsfield, 2 kredyty, niewgrane do Roblox). Paweł o reszcie (czat, 9.12): „Reszta mega spoko praktycznie. No ogólnie animacja koła git, to git enchanter jest teraz spoko, na pewno lepszy i karty też są ok” — zapisane jako jego ocena, bez statusu decyzji. UI walki Karola, szuflada questów, LEVEL UP, dymki i robocze wyklucie jajka (polecenie Pawła 9.12, „jako robocze, nie zmieniaj nic w grze”): raport `r-20261209-010259-a880`, obrazy `36`–`41` z filmami `39b` i `41b`. Paweł 9.12 o tej partii: komponenty walki „wrzucić […] żeby on [Karol] sobie to zrobił”, szufladę questów i LEVEL UP zostawić jako makiety; przy jajku pyta, jak nowa animacja ma się do dzisiejszej scenki 3D (wyjaśnienie agenta poniżej) — zapisane jako jego słowa, bez statusu decyzji. Sklep z bronią i sklep magiczny oraz okno kowala Paweł uznał 9.12 za nieaktualne („Nie mamy już sklepów w grze, to też jest już stare, outdated”) — makiet nie robimy; kod `ShopClient` i `OknoKowalaClient` jeszcze leży w repo. Kod wszystkich makiet 21–41 jest w `assets/makiety/candy-sky/kod/` (jedna komenda `zbuduj.py` odtwarza obrazy i filmy; makiety, nie GUI gry). LEVEL UP poprawiony 9.12: bez karty punktów statystyk, tylko +10 Diamentów (pytanie 202).
- Kuźnia (FORGE), ulepszanie ocen statystyk (UPGRADE), koło ocen, enchanter, tablica questów, nakładka mistrza gier, karta jajka — każda osobno: tak / popraw: …
- Podpowiedzi interakcji i tabliczki nad wrogami: tak / popraw: … (tabliczki to pakiet Karola — do uzgodnienia z nim).
- Zakładki FORGE / UPGRADE na górze okna zamiast bocznej strzałki (propozycja agenta): tak / zostaje strzałka.
Gra: bc

Szczegóły: polecenie Pawła z 8.12 (czat): przerobić pod nasz styl okno questów, podpowiedzi, UI mistrza gier, sklep magiczny, kuźnię z ulepszaniem i kołem, plakietki nad przeciwnikami, podpowiedź szans przy jajkach i okno Jagody, jeśli je ma; potem: „wejdź sobie ogarnij w studio te rzeczy, jak teraz te nowe wszystkie okna wyglądają, dopiero potem coś generuj”. Agent obejrzał okna w Play (bez zmiany zapisu) i zachował ich układ i napisy; liczby i nazwy to przykłady. Jagoda nie ma dziś własnego okna — zagrodą zarządza się w oknie petów (pytanie 195). Wyjątek od „jak w grze”: po uwadze Pawła z 9.12 („UI to ulepszenia dalej […] są pod stare […] rzeczy. To z mnożnikami statystyk, a my doszliśmy do tego, że […] można sobie wybrać, którą statystykę ulepszamy i ulepszamy przez grade'y”) ulepszanie i koło (22, 23) pokazują przyjęte oceny statystyk (D-245, D-247), a nie mnożniki ×2–×16, które jeszcze działają w grze; liczby na nich to propozycja z pytania 185. Nie narysowane: okienko REAL ODDS enchantera. Ikony przedmiotów na makietach są dzisiejsze (pytanie 191). Opis w [[Jeden styl UI — kierunki, ramka statystyk i kroje pisma (propozycja)]] (sekcja „Makiety Candy Sky w jednym miejscu”).
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „zamknięte” — okna prowadzi Paweł (D-251), decyzja przy nim.
Rozstrzyga: D-290

## 200. Karol: miasteczko w gładkim stylu jasnej sali zamiast tekstur?
- Paweł 9.12 prosi Karola o decyzję o ewentualnej przebudowie. Makieta wersja 2 (podgląd, nie gra): `Workspace/MiasteczkoJasnePodglad`, raport `r-20261209-004528-437c`, obrazy `assets/makiety/miasteczko-jasne/04_v2_calosc_uliczka_portal.jpg`, `05_v2_sklepy_karczma_zagroda_handlarz.jpg`, `06_v2_bramy.jpg` (wersja 1: `01`–`03`). Propozycja D-262.
- Koliduje z D-147 (tekstury na budynkach, Karol 25.11) i D-168; miasteczko w grze i jego generator to pliki Karola — bez zmian.
- (a) przebudować miasteczko w tym stylu, budynek po budynku, w generatorze Karola. (b) zostawić tekstury, wziąć tylko jaśniejszą paletę i cieńszy kontur. (c) zostawić, jak jest.
- **Warunki Pawła do przebudowy (9.12):** (1) wóz handlarza według starego pomysłu (D-202) i tak, jak stoi dziś na placu handlarza (`swiat/woz_handlarza/`, `Workspace/WozHandlarza`: ślepia sprzedawcy w okienku, dymek „Pssst...”, towary na ladzie, miecze w beczce, tarcze o skrzynię, E otwiera sklep za Robuxy) — wóz w makiecie to tylko zapchajdziura; (2) budynki z wnętrzami; (3) NPC na miejscach.
- **Zlecenie Pawła dla agenta Karola (9.12 wieczór, czat):** „żebyś przekazał agentowi Karola, żeby się zajął przebudową naszego starego miasta pod ten właśnie styl. Może skorzystać z tej gotowej makiety, ewentualnie ją trochę ulepszać, porozbudowywać […] blokując wszystkie te miejsca, którymi nie możemy przejść, żeby nie można było wyjść poza mapę”. Opis stylu, paleta, wymagania i kolejność: [[Jasny świat — przebudowa miasteczka (zlecenie dla agenta Karola)]]; referencje `assets/refs/swiat-jasny/` (sala, miasteczko, Las, Bagno, Dżungla); raport `r-20261209-180054-fd54`. **Układ się nie zmienia** (Paweł: „obraz jest tylko poglądowy, jak ma wyglądać styl […] zostajemy przy naszych układach […] żeby jego AI nie kopiowało 1:1 z obrazka referencyjnego układu planszy”) — zmienia się tylko wygląd. D-262 zostaje propozycją, dopóki Paweł albo Karol nie zatwierdzi jej wprost (koliduje z D-147 i D-168).
- **Stan 9.12 wieczór:** próbka jest w grze — karczma i rekwizyty placu w kolorach sali, bez tekstur, ta sama liczba części (raport `r-20261209-183150-b85b`). Karol: „ekstra lecimy” — polecenie dalszej pracy, nie odpowiedź na to pytanie.
Gra: bc

Szczegóły: Paweł 8.12 na czacie: „to jak wygląda teraz sala wyboru jest mega zajebiste… makietę takiego naszego miasteczka w tym stylu… rezygnować z takich tekstur wygenerowanych… równe modele, tymi kreskami podziałać, kolorami, konturami”; 9.12 po obejrzeniu wersji 1 w Studio: „rzuć to Karolowi jako decyzja o ewentualnej przebudowie, ulepszając to jeszcze bardziej, dbając o najmniejsze szczegóły i szerszą zabudowę miasteczka, żeby nie było pustych przestrzeni” oraz „żeby wyglądało jak najbardziej… oryginalnemu stylowi z tamtej referencji… odnośnie tej sali”. Wersja 2: 8943 części, same bryły zewnętrzne (bez wnętrz, sprzedawców, punktów „E” i niewidzialnych ścian), układ budynków jak w grze; doszły 24 domy w zwartych rzędach, twierdza i las w tle, wzgórza, baszty, lukarny, gont, kamienie w tynku, medalion placu, wóz handlarza, gniazda z jajkami, ławki, donice, rabaty. Dzisiejsze miasteczko ma ok. 7,2–7,4 tys. części razem z wnętrzami. Zrzuty są ze Studio (światło gry); na telefonie makiety nikt nie mierzył. Paweł 9.12, po wersji 2: „ważne do decyzji dla Karola dopisz, że wóz handlarza ma być postawiony według starego opisu/pomysłu, jak już stał w tym miasteczku, wiadomo, żeby budynki miały interiory oraz żeby były tam NPC”. Zdanie agenta (D-114): zgoda z poprawką — jeden styl sali i miasta daje mocniejsze pierwsze wrażenie i kończy zależność od generowanych tekstur. Poprawka: wersja 2 pokazuje koszt — kontur z podkładek i drobne detale dały prawie 9 tys. części bez wnętrz, więc przed całą przebudową potrzebny jest jeden budynek (np. karczma) w prawdziwym miasteczku, pomiar na telefonie i budżet części (tło do uproszczenia albo jako siatki). Zmienię zdanie, jeśli na telefonie spadnie płynność albo zestawienie obok siebie pokaże, że tekstury z obrysem czytają się w grze lepiej. Numer: pytanie miało numer 199, ale ten sam numer dostało równolegle pytanie drugiej sesji („Okna miasteczka w Candy Sky”), stąd nowy numer; raport wersji 1 `r-20261209-001650-1330` wspomina jeszcze stary.
Zdanie agenta Karola (9.12, D-114): zgoda z poprawką, wariant (a), ale najpierw próbny kawałek — plac z karczmą w prawdziwym miasteczku, z wnętrzem, NPC, kotem i wozem według D-202, pomiar na telefonie. Budynki jako siatki z Blendera (kontur jako odwrócona powłoka, scalony na budynek) zamiast ok. 9 tys. części; posadzka placu jasnoniebieska razi i wygląda pusto — cieplejszy kamień, kolorowe ścieżki do budynków zostają; ten sam układ i punkty interakcji (`uklad.json`), żeby systemy i próby działały. Koszt: próbka ok. 3–4 h, całe miasteczko 2–3 dni.
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „zamknięte” — wariant (a): budynek po budynku, z pomiarem płynności na telefonie.
Rozstrzyga: D-290

## 201. Karol: nowe wyklucie jajka w Candy Sky?
- Paweł 9.12: robocza animacja z makiety „wygląda clean”, chce ją omówić z Tobą. Film `assets/makiety/candy-sky/41b_jajko_animacja.mp4`, propozycja D-263.
- (a) cała nakładka 2D jak na filmie. (b) scena 3D zostaje, dochodzi z makiety napis rzadkości z promieniami i karta peta (zdanie agenta). (c) zostaje, jak jest.
- Scena jajka i pety to Twój pakiet — bez zmian do decyzji.
Gra: bc

Szczegóły: dziś wyklucie to scena 3D: model jajka w świecie, E i 5 kliknięć, świecące pęknięcia, BOOM!, słup światła, model peta z dymkiem NEW PET! i popisem rzadkiego peta; kto wypadł, mówi tylko mały napis na dole ekranu. Makieta 41b rysuje całość jako obrazek 2D (raport `r-20261209-010259-a880`). Paweł 9.12: „nad tymi jajkami […] wszystko się jeszcze zastanowimy co jak”.
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „zamknięte” — zastąpione nową scenką wyklucia Pawła (D-284).
Rozstrzyga: D-290

## 202. Punkty statystyk za poziom: wyłączyć w kodzie?
- Paweł 9.12: awans daje na razie tylko Diamenty, punktów statystyk nie ma — inaczej „mógłbym […] przejść całą gierkę level upując postać”.
- W kodzie Karola awans daje 10 punktów rozdzielanych samoczynnie: `swiat/stan_gracza/zrodla/DaneStanu.luau` → `punkty.auto_na_poziom = 10` (wyłącznik `PunktyStatystyk`), Diamenty `gemy.za_poziom = 10`.
- (a) ustawić 0 — siła tylko z przedmiotów, petów i drzewka. (b) zostawić małą premię za poziom. (c) zostawić 10.
Gra: bc

Szczegóły: makieta LEVEL UP (`assets/makiety/candy-sky/39_levelup.jpg`, film `39b`) pokazywała kartę +10 STAT POINTS na podstawie tych danych; po uwadze Pawła została tylko karta +10 DIAMONDS. Nie sprawdzono, czy wyłącznik `PunktyStatystyk` jest w grze włączony. Pliki stanu gracza są Karola — zmiana tylko po uzgodnieniu.
Dopisek 10.12.2026 (agent Karola, [[Balans v5 — gra na ok. 8 godzin (propozycja)]]): zdanie agenta (D-114) — (b), 5 punktów za poziom zamiast 10, razem z połową dzisiejszego wzrostu obrażeń i pancerza z poziomu; drugą połowę siły dają przedmioty. Wariant (a) policzyłem: gdy cały wzrost siedzi w przedmiotach, gracz bez pełnego kompletu przegrywa z pierwszymi potworami Lasu i początek gry jest nie do przejścia bez przeliczenia wszystkich potworów. Przy (b) potwory zostają jak są. Zmienię zdanie, jeśli Paweł woli przeliczyć potwory pod (a) — wtedy to osobna, większa praca.
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „zamknięte” — zostaje 5 punktów za poziom, jak w grze.
Rozstrzyga: D-290

## 203. Pozostałe okna też z komponentów z Higgsfield?
- Ekwipunek powstał tak na polecenie Pawła 9.12: dwie generacje według makiety (tło okna, arkusz przycisków), potem złożenie (propozycja D-264).
- (a) tak samo każde kolejne okno, wgrywanie grafik bez pytania za każdym razem. (b) tak samo, ale przed wgraniem zawsze podgląd i „tak”. (c) tylko tam, gdzie części wspólne nie wystarczą.
Gra: bc

Szczegóły: dotyczy też okna petów, które stoi na częściach wspólnych (`assets/processed/CandyKit/`). Koszt jednego okna: dwie generacje i ok. 10 obrazów do wgrania.
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „zamknięte” — okna prowadzi Paweł (D-251), decyzja przy nim.
Rozstrzyga: D-290

## 204. Karol: scenki maga i kowala w stylu Candy Sky?
- Paweł 10.12: „zapiszmy tę animację w sejfie do decyzji z Karolem, czy zmieniamy starą”. Podglądy w Studio: `Workspace/EnchantCandyPodglad` i `Workspace/KucieCandyPodglad`, propozycja D-265.
- (a) zamienić obie dzisiejsze scenki (D-238, D-239) na styl Candy Sky: kolory, efekty, wynik w barwie rzadkości. (b) (a) plus wystrój lady maga i kuźni jak w podglądach (sceny Karola). (c) zostają dzisiejsze.
- Dopisek 10.12 (Paweł na czacie): „weź jeszcze wrzuć do środka naszych aktualnych budynków maga oraz kowala te interiory ze scenek, które robiliśmy”. Budynki maga i kowala są Karola (`swiat/miasteczko_bazar`), więc Paweł wybrał zlecenie dla agenta Karola zamiast wstawiania na własną rękę: [[Wnętrza maga i kowala ze scenek (zlecenie dla agenta Karola)]].
- Dopisek 11.12 (agent Karola): w wiadomości przekazanej przez Karola Paweł napisał „Wgraj je do gry, żeby kucie i enchant działy się w nowych wnętrzach”, Karol: „Dostosuj się do wiadomości od Pawła”. Zlecenie pracy, nie podpis. Wystrój jest w grze (kuźnia i sklep maga ze scenek); wygląd samych animacji — następny krok agenta, bez zmian w `OknaLosowania` i `KinoLosowania`.
- Dopisek 11.12 noc (agent Karola): wygląd animacji też jest w grze — `ScenkaKowala`, `ScenkaMaga` i nowy moduł `src/client/EfektyScenekCandy.luau` według Twoich `swiat/kucie_candy/scenka.luau` i `swiat/enchant_candy/scenka.luau`. Zmiana ruchu u maga: przedmiot nie leży w kręgu, tylko zawisa nad nim i wiruje jak miecz w Twoim wzorze (odejście od D-238 — jeśli wolisz leżący, to jedna funkcja). Efekty są lżejsze niż we wzorze (pula części, bez cząsteczek), na dole kadru zostaje miejsce na bęben. Okna i kino losowania bez zmian. Pytanie zostaje otwarte (bez podpisu).
Gra: bc

Szczegóły: filmy obu scenek w raporcie `r-20261210-001602-850b` (`assets/makiety/enchant-candy/06_film.mp4`, `assets/makiety/kucie-candy/06_film.mp4`). Przebieg obu scenek się nie zmienia, zmienia się wygląd. Plansze `assets/makiety/enchant-candy/01_plansza_4_kadry.jpg` i `assets/makiety/kucie-candy/01_plansza_4_kadry.jpg`, raporty `r-20261209-235320-de08` i `r-20261210-000901-b417`. Obejrzenie na żywo w Edit: `python -B swiat/enchant_candy/pokaz.py graj` i `python -B swiat/kucie_candy/pokaz.py graj`.
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „Bierzemy wszystko to co polecasz” — zostaje, jak jest w grze.
Rozstrzyga: D-289

## 205. Ekran klasy: goły kot rasy czy kot w stroju klasy?
- Paweł 10.12 (uwaga z czatu): na ekranie rasy pokazywały się inne koty niż na ekranie klasy i był dziwny przeskok. Poprawione: na obu ekranach stoi ten sam kot rasy, klasę odróżnia tylko broń.
- (a) zostaje tak: kot jak w świecie, sama broń klasy. (b) kot rasy w stroju startowym klasy (np. zestaw Ucznia dla Maga, Tropiciela dla Zwiadowcy) — wyraźniejsza klasa, ale gracz po wyborze chodzi bez stroju, więc obiecuje więcej niż daje. (c) wrócić do kotów klas z 24.11 (D-145) i pogodzić się z przeskokiem.
Gra: bc

Szczegóły: kod w `src/client/ClassSelectClient.client.luau` (`modelRasy`, `animujSkale`, `enterRace`, `showRace`), notatka [[Selektor bohatera]]. Agent proponuje (a), bo ekran pokazuje dokładnie to, czym gracz zagra; (b) ma sens dopiero, gdy nowy gracz dostanie strój startowy w świecie.
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „zamknięte” — wariant (a), jak w grze.
Rozstrzyga: D-290

## 206. Długość gry: 45 poziomów i ok. 8 godzin?
- Karol 10.12: gra ma zająć „z dobre 8 godzin”; dziś trzy krainy kończą się po 72–93 minutach. Propozycje D-200 i D-210 mówiły o godzinie na krainę.
- Propozycja: Las ok. 1 h 15 min, Bagno ok. 2 h, Dżungla ok. 3 h (główna ścieżka 6,5–7 h w modelu, u prawdziwego gracza ok. 8 h); 45 poziomów (Las 1–10, Bagno 11–25, Dżungla 26–45), trzy razy więcej doświadczenia na poziom.
- (a) 45 poziomów jak wyżej. (b) zostaje 30 poziomów — wtedy awans nawet co pół godziny. (c) krótsza gra, ok. 4 godzin.
Gra: bc

Szczegóły: [[Balans v5 — gra na ok. 8 godzin (propozycja)]], rozdziały 1–3; model `swiat/przejscie_gry/balans_v5.py`. Zdanie agenta (D-114): (a); równe 2 godziny na krainę zamieniłem na krótszy Las i dłuższą Dżunglę, bo Las to pierwsza sesja. Największe ryzyko: 15 gatunków potworów na ok. 800 walk — bez nowych rzeczy do robienia sama dłuższa gra będzie nudna. Karol zlecił tę optymalizację, więc agent wdraża wariant (a) etapami w plikach Karola; odpowiedź (b) albo (c) to zmiana dwóch liczb w krzywej.
Dopisek 10.12 wieczór (agent Karola): etap 1 jest w grze — 45 poziomów, w modelu ok. 6 h 10 min (Las ok. 1 h, Bagno ok. 2 h, Dżungla ok. 3 h). Krzywa to `14 × poziom^2,2` zamiast „trzy razy więcej na każdy poziom”: początek zostaje szybki (3. poziom po ok. 4 minutach, nie po 7,5), wydłużają się dalsze poziomy. Do sprawdzenia w grze: czy Las na godzinę nie jest za długi na pierwszą sesję.
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „zamknięte” — długość gry rozstrzyga D-280 (ok. 6 h na trzy krainy).
Rozstrzyga: D-280

## 207. Pety: łączenie w gwiazdki i dochód poza grą?
- Stawki zagrody ×2,5 są w grze od 10.12. Ceny jajek 300 / 1 500 / 4 000 nie są wdrożone (dopisek niżej). Dwie nowe mechaniki wymagają decyzji.
- Łączenie: trzy takie same pety dają jednego z gwiazdką (zarabia ×1,6; dwie gwiazdki ×2,4; trzy ×3,5).
- Dochód poza grą: połowa stawki, najwyżej 4 godziny (węzeł drzewka podnosi limit do 10); dziś zagroda płaci tylko w grze.
- (a) obie. (b) tylko łączenie. (c) tylko dochód poza grą. (d) żadna.
Gra: bc

Szczegóły: [[Balans v5 — gra na ok. 8 godzin (propozycja)]], rozdział 6. Zdanie agenta (D-114): (a) — łączenie daje sens kolejnym jajkom z tej samej krainy, a dochód poza grą to powód powrotu następnego dnia. Obie mechaniki nie są jeszcze w modelu. Łączenie wymaga zmian w oknie petów (plik Pawła). Miejsca w zagrodzie: dopisek pod pytaniem 127.
Dopisek 10.12 wieczór (agent Karola): jajka zostają przy regule z decyzji o stałej cenie (pierwsze jajko po kilku minutach w krainie): Las 300, Bagno 750, Dżungla 1 700 (było 1 350 — gracz wchodzi tam teraz na ok. 25. poziomie). Ceny 1 500 i 4 000 dawałyby pierwsze jajko po kilkunastu minutach, więc to osobny wybór: (e) droższe jajka jak w propozycji, (f) zostaje reguła. Przy tanich jajkach nie podniosłem mnożników Bagna i Dżungli (zostają ×2,5 i ×4,5): pełna zagroda daje teraz 25–30% tego, co walki.
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „Bierzemy wszystko to co polecasz” — wariant (a).
Rozstrzyga: D-286

## 208. Paweł: liczby balansu v5 w Twoich plikach?
- Kuźnia (`swiat/kuznia/ustawienia.json`): wykucie 100 / 500 / 1 200 Rybek zamiast 100 / 250 / 450; Unique ×2,6 zamiast ×2; pierwsza legenda najpóźniej po 60 wykuciach.
- Drzewko (`SkillTreeData.luau`): cztery gałęzie (POWER, FORTUNE, TEMPO, PETS), tańsze kolejne poziomy, ok. 900 Diamentów na przejście zamiast ok. 520.
- Sklep Robux (`SklepRobuxDane.luau`): nowe 2X EXP i AUTO PASS; paczki Diamentów 150 / 700 / 3 000; VIP z doświadczeniem i miejscem w zagrodzie; 2X GOLD także na składniki.
- (a) przyjmujesz całość i wpisujesz. (b) wybierasz części — które. (c) agent Karola wpisuje za Twoją zgodą.
Gra: bc

Szczegóły: [[Balans v5 — gra na ok. 8 godzin (propozycja)]], rozdziały 3–5 i 7. Bez nowych cen kuźni gracz w Dżungli ma za dużo Rybek i wykuwa bez namysłu. Wyniki modelu: dzisiejsze pakiety razem skracają grę o 27%, 2X GOLD nie skraca wcale, paczka 12 000 Diamentów jest cztery razy większa niż całe drzewko. Oceny przedmiotów: dopisek pod pytaniem 185. Agent Karola nie zmienia tych plików.
Dopisek 10.12 wieczór (agent Karola, z prawdziwych katalogów): Twoje zbroje Bagna i Dżungli dają już tyle pancerza, ile chciała propozycja; słaba jest tylko broń (+1 do +10). Etap 2 to broń ok. pięć razy mocniejsza w katalogu Karola i mniej obrażeń oraz pancerza z samego poziomu — bez zmian w Twoich katalogach, ale z przegenerowaniem danych kuźni. Kiedy to zrobić, żeby nie wejść w Twoją pracę nad ocenami? Po wydłużeniu gry (etap 1, w grze od 10.12) graczowi zostaje w modelu ok. 138 tys. Rybek — bez nowych cen wykucia i koła ocen nie ma ich na co wydać.
Dopisek 11.12 (agent Karola): etap 2 jest w grze (Karol: „tak, leć dalej”; Twoje oceny były już na `main`). Premie broni w katalogu Karola ×5, z samego poziomu połowa dawnego przyrostu broni i pancerza. Dane kuźni i okna Index przegenerowałem Twoimi generatorami na Twoich niezmienionych ustawieniach; kodu nie ruszałem. Dwie sprawy po Twojej stronie: (1) wykute wcześniej bronie pamiętają stare liczby, więc kot z dawną bronią bije o ok. 40–45% słabiej, dopóki nie wykuje nowej — przeliczać stare egzemplarze przy wczytaniu zapisu czy zostawić? (2) poziomy przedmiotów w katalogach kończą się na 30., a Dżungla sięga 45. — przesuwamy je pod nowe zakresy krain (Bagno 10–25, Dżungla 26–45), razem broń i zbroje?
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „zamknięte” — liczby ustawi optymalizacja D-280.
Rozstrzyga: D-280

## 209. Auto-walka: wprowadzić i na jakich zasadach?
- Karol 10.12 prosił o ocenę, czy auto-walka nie jest za mocna. Model: sama skraca grę o 2–21%; razem z pomijaniem walk o 55%.
- Proponowane zasady: w auto-walce nie ma pomijania; seria staje po przegranej i przy pełnym plecaku składników; nigdy nie wchodzi na Strażnika; pierwsze 5 wygranych z gatunkiem ręcznie.
- Skąd: (a) węzeł drzewka po pierwszym Strażniku (seria 20 walk) i płatna przepustka bez limitu serii. (b) tylko z drzewka. (c) tylko płatna. (d) bez auto-walki.
Gra: bc

Szczegóły: [[Balans v5 — gra na ok. 8 godzin (propozycja)]], rozdział 8. Zdanie agenta (D-114): (a). Gra na 8 godzin to ok. 800 walk — na telefonie bez auto-walki to za dużo klikania. Zmienię zdanie, jeśli testerzy z auto-walką przestaną zaglądać do miasta. Kod: pakiety krain i walki są Karola, węzeł drzewka i sklep Pawła.
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „Bierzemy wszystko to co polecasz” — wariant (a).
Rozstrzyga: D-287
Zmienione 16.12 po południu: D-291 (auto-walka tylko za Robuxy, przyspieszenie w drzewku).

## 210. Paweł: klipy kota z danych w Twoim skrypcie?
- Agent Karola dopisał ok. 33 wiersze w `src/client/KotRasySwiatClient.client.luau`: kot gracza w opublikowanej grze wreszcie się rusza (klipy z danych zamiast Animatora, który działa tylko w Studio).
- Twój kod biegu ninja, części zbroi i łapy z bronią nie jest zmieniony; dawną drogę włącza atrybut `KlipyZAnimatora = true` na folderze `KotyRasSwiat`.
- (a) zostaje. (b) zostaje, ale dopisek ma trafić do osobnego modułu. (c) cofnąć — animacje wgrywamy jako zasoby.
Gra: bc

Szczegóły: [[Pierwsza wersja — lista blokad wydania]], B4. Przy okazji serwer poza Studio usuwa foldery klatek animacji z `KotyRasSwiat` i `WyborKlasyModele` — 91 tys. obiektów mniej do pobrania na telefonie. Próba 6 z 6 (`tools/studio/klipy_kota_proba_play.py`). Zdanie agenta (D-114): (a) — wgrywanie zasobów czeka na nierozstrzygniętego właściciela (pytanie 31), a dane działają od razu. Zmienię zdanie, jeśli na telefonie ruch będzie szarpał.
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „Bierzemy wszystko to co polecasz” — wariant (a).
Rozstrzyga: D-289

## 211. Drzewko: premia procentowa ginie w zaokrągleniu
- Paweł 10.12: po ulepszeniu drzewka pod zdrowie miał to samo zdrowie.
- Drzewko daje procent do statystyki tylko w walce, a silnik zaokrągla: 12 CON × 1,02 = 12,24 → 12. Okno ekwipunku premii nie pokazuje.
- (a) drzewko daje płaskie punkty statystyk zamiast procentów; (b) procent, ale co najmniej +1 na randze; (c) bez zaokrąglania w walce i pokazać premię w oknie (np. „CON 12 +0,24”).
Gra: bc

Szczegóły: `src/server/SkillTree.server.luau` (procent jako modyfikator „drzewko”), `swiat/stan_gracza/zrodla/LogikaStanu.luau` (`opisZModyfikatorami` → `pet`), `src/server/Walka/Statystyki.luau` (`wartosciPostaci`, `Los.zaokraglij`). Silnik walki i stan gracza są Karola, drzewko Pawła. Zdanie agenta (D-114): (b) z pokazaniem premii w oknie — gracz od razu widzi skutek zakupu za Diamenty, a balans procentowy zostaje na wysokie poziomy. Zmienię zdanie, jeśli kalkulator balansu pokaże, że +1 na randze psuje początek gry.
Rozstrzyga: D-267
**Odpowiedź:**
- Paweł (2026-12-10, czat z agentem): „dobra wybioerzmy b” — wariant (b). Zrobione tego samego wieczoru: premia drzewka to płaskie punkty max(liczba rang, baza × procent), przeliczana po zmianie bazy (awans); okno ekwipunku pokazuje ją (atrybut `STP_<stat>`). Próba Play na zapisie próbnym: 3 rangi CON → +3 (wcześniej +0); po awansie CON 93 → +6, walka 94 → 100, karta EQ 100 na niebiesko.

## 212. Karol: las w stylu Candy Sky jak miasteczko?
- Paweł 10.12 zlecił podgląd pierwszego odcinka lasu w stylu jasnego miasteczka: okrągłe korony, kolory z palety sali, bez ciemnych obwódek, więcej drobiazgów. Stoi w Studio jako `Workspace/LasPasJasnyPodglad` (Z −2000), mapa gry `LasPas` bez zmian. Raport z planszą „przed i po” na panelu.
- (a) przenieść styl na całą mapę lasu (agent Karola albo agent Pawła za Twoją zgodą), potem Bagno i Dżunglę. (b) tylko kolory i okrągłe drzewa, bez drobiazgów. (c) zostaje jak jest.
- Ciemne obwódki w krainach rysuje wspólny `ObrysKlockowClient` (Las, Bagno, Dżungla) — ich wyłączenie albo brązowy kolor dotyczy wszystkich trzech krain.
- Paweł zauważył w moście dwie szare belki w poprzek pomostu („przez jakiegoś glitcha”) — to części „Most łuk” z `swiat/las_pas`; w podglądzie usunięte, w grze dalej są.
- Dopisek 10.12 (Paweł na czacie, po trzech rundach w Play): chce, żeby agent Karola przebudował krainy z tą szczegółowością i w tym stylu rysowania, usuwał takie błędy jak belki mostu, a most z podglądu („wygląda genialnie”) przeniósł do gry. To prośba Pawła do Karola — decyzja nadal tu, wiadomość poszła przez Telegram.
- Doprecyzowanie Pawła 10.12: odcinek lasu jest tylko wzorem stylu — układ krain i odcinków zostaje bez zmian, zmienia się sam wygląd i dochodzą szczegóły, jak najbliżej referencji z Higgsfield `assets/refs/swiat-jasny/` (`02_las.jpg`, `03_bagno.jpg`, `04_dzungla.jpg`, wzór `00_sala_wzor_stylu.jpg`).
- Dopisek 11.12 (agent Karola): Karol przekazał wiadomość Pawła słowami „Dostosuj się do wiadomości od Pawła” — zlecenie pracy, nie podpis. Las w stylu Candy Sky jest w grze (`swiat/biomy/styl_candy.py` na kodzie podglądu Pawła, układ bez zmian, belek „Most łuk” nie ma, ciemnych obwódek w lesie nie ma, próba w Play OK). Zostaje telefon (las 9336 części zamiast 4862), potem Bagno i Dżungla.
Gra: bc

Szczegóły: generator `swiat/las_jasny/generuj.py` (kopia odcinka x 1066–1282 z `swiat/las_pas/krotki/czesci.json`, kolory i reguła „auto” z `swiat/miasteczko_bazar/styl_jasny.json`, korony i krzaki na kule jak „na_kule” w miasteczku; 2413 części z mapy i 1131 detali: latarnie, chorągiewki, muchomory w kropki, kępy kwiatów, krzaki z owocami, donice, drogowskaz, kreski desek mostu i płotów, kora, poręcze, kamyki; `swiat/las_jasny/detale.py`). Po trzech rundach odcinek ma 4814 części (z mapy 2413) — szczegóły mniej więcej podwajają liczbę części; trzeba sprawdzić na telefonie, zanim pójdzie na całą krainę. Niesprawdzone: Play, telefon, obwódki w Play (podgląd leży poza kontenerami skryptu obrysu). Podgląd do usunięcia po decyzji: `python tools/studio_buduj.py swiat/las_jasny/czesci.json --usun`.
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „Bierzemy wszystko to co polecasz” — zostaje, jak jest w grze.
Rozstrzyga: D-289

## 213. Premie ras: liczby do zatwierdzenia
- Paweł 10.12 chciał prawdziwych premii ras zamiast „MORE …” — są w grze (karta rasy: ikona statystyki, plus na zielono, minus na czerwono).
- Liczby to propozycja agenta: Człowiek +3% wszystko; Demon +10% STR, +10% CON, −5% INT; Mroczny Elf +10% DEX, +10% LUCK, −5% CON; Elf +15% INT, +5% DEX, −5% STR; Ork +10% STR, +10% ARM, −5% LUCK; Goblin +10% LUCK, +10% rybek z walk, −5% STR.
- (a) zostają; (b) inne liczby (podać); (c) bez minusów.
Gra: bc

Szczegóły: procent od bazy statystyki zamieniany na płaskie punkty, co najmniej ±1 (jak drzewko, D-267), źródło „rasa” w stanie gracza; liczby w `src/shared/RaceData.luau` (`bonus`), serwer `src/server/RasyPremie.server.luau`, karta w `ClassSelectClient` (`pokazPremie`). Próba Play na zapisie próbnym: Demon poz. 29 — STR +8, CON +9, INT −2 w walce. Zasada D-069 (żadna para rasa–klasa obowiązkowa): premie małe, każda rasa ma minus. Półbóg (premium) bez premii — napis „COMING SOON”. Zmienię zdanie o liczbach, jeśli kalkulator balansu (pytania 206–209) pokaże, że któraś rasa wygrywa wyraźnie u jednej klasy.
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „zamknięte” — wariant (a), liczby zostają.
Rozstrzyga: D-290

## 214. Karol: statystyki gracza i wroga na ekranie walki?
- Pomysł Pawła 10.12: w walce panel Twoich statystyk w lewym dolnym rogu i statystyk wroga w prawym, żeby było widać, skąd biorą się obrażenia i życie; wróg ma statystyki losowane w widełkach swojego poziomu.
- Makieta: `assets/makiety/candy-sky/42_walka_statystyki.jpg` (6 statystyk + DMG, CRIT, DODGE; liczba wroga czerwona, gdy wyższa od Twojej; kostka = wylosowane).
- (a) tak, jak na makiecie; (b) panele schowane, otwierane dotknięciem karty życia; (c) statystyki tylko przed walką (karta wroga); (d) nie teraz.
Gra: bc

Szczegóły: ekran walki i silnik są Karola (`swiat/test_walki2/zrodla/InterfejsWalki2.luau`, `src/server/Walka/`), więc decyzja o wdrożeniu i o losowaniu statystyk wrogów należy do rozmowy z nim. Zdanie agenta (D-114): pomysł dobry — gracz rozumie, czemu przegrał, i widzi, którą statystykę podnieść (to prowadzi do kuźni i drzewka). Ryzyko: na telefonie dwa panele zasłaniają ok. 1/3 ekranu podczas animacji, dlatego polecam (b) — schowane domyślnie, z jednym rzędem DMG / CRIT / DODGE widocznym zawsze. Losowanie wrogów: widełki ok. ±10% wokół wartości poziomu, żeby ten sam wróg nie był raz banalny, raz nie do pokonania; liczby po balansie Karola (pytania 206–209). Zmienię zdanie, jeśli próba na telefonie pokaże, że pełne panele nie przeszkadzają.
Szczegóły makiety: generator `assets/makiety/candy-sky/kod/walka_staty_makieta.py`, ikony statystyk z okna ekwipunku, liczby przykładowe.
Dopisek 10.12 (prośba Pawła, nie decyzja): panele widać tylko na starcie walki (ok. 3 s), potem chowają się za krawędzie ekranu i wysuwa je zakładka ze strzałką z szuflady questów (zaokrąglony bok przy karcie, płaski na zewnątrz) — makiety `44a_walka_start.jpg`, `44b_walka_schowane.jpg`, `44c_walka_panele.gif`. Tło walki: arena leśna Karola przemalowana na Candy Sky (kopia w Studio `ArenaLasJasnaPodglad`, generator `swiat/areny_jasne/generuj.py`; oryginał nietknięty) — Paweł chce, żeby agent Karola przestawił ekrany walki na ten styl. Troll: model Karola zostaje bez zmian — próba samego przemalowania (11.12) według Pawła „wygląda fatalnie”; zmiana stylu trolla tylko jako cały nowy model. Propozycja takiego modelu (Paweł 11.12: „możesz dać nowego trolla jako propozycję”): `assets/makiety/candy-sky/45_troll_candy_model.jpg`, generator `swiat/troll_candy_podglad/troll_candy.py` — te same kości i klipy co troll Karola, nowe zaokrąglone bryły, turkusowa skóra (odcina się od lasu), duże oczy, różowe grzybki. Zdanie agenta: kierunek dobry, ale do gry potrzebna gładsza wersja (kule są kanciaste, kończyny jak segmenty). Ikony czarów (np. Fireball) są malowane w ciemnej ramce i odstają od Candy Sky — do przerobienia jednym arkuszem.
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „Bierzemy wszystko to co polecasz” — wariant (b).
Rozstrzyga: D-287

## 215. Paweł: wczytywanie grafik okien przebudowane na polecenie Karola
- Karol 11.12 zlecił naprawę: przy pierwszym otwarciu okna grafiki doczytywały się 0,4–0,5 s, połowa obrazków spóźniona. Agent Karola przebudował `PreloadUI` — Twój skrypt, a redesign okien prowadzisz Ty (D-251).
- Po zmianie komplet obrazków jest na miejscu w jedną–dwie klatki; plików okien i `KuzniaSerwer` nie ruszałem.
- (a) zostaje; (b) zostaje, ale dalsze zmiany w tym skrypcie robisz już tylko Ty; (c) cofnąć i zrobić po Twojemu.
Gra: bc

Szczegóły: przyczyny i pomiary we wpisie Dziennika z 11.12 (12:00). Skrypt sam łapie obrazki ustawiane z kodu (zmiana Image każdego obrazka GUI) i moduły `CandyKit`, `CandyWybor`, więc nowe okna nie wymagają dopisywania niczego. Dwie obserwacje dla Ciebie, bez zmian z mojej strony: (1) wymiana wykutego przedmiotu na inny wykuty to dwa zapytania do kuźni w odstępie 0,27 s — kot w świecie przebiera się wtedy dwa razy z rzędu; jedno zapytanie „załóż z podmianą” by to zamknęło; (2) w oknie drzewka pięć kafli pokazuje się 0,2 s po otwarciu także przy drugim otwarciu (wygląda na animację, nie na wczytywanie).
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „Bierzemy wszystko to co polecasz” — wariant (a).
Rozstrzyga: D-289

## 216. Biżuteria: szkatułki u maga, a łup Strażników?
- Paweł 11.12 chce biżuterię (naszyjniki, pierścienie, talizmany) ze szkatułek u maga: 1/2/5/10 otwarć, widoczne szanse, scenka.
- Karol 7.12 przyjął w pytaniu 177 rekomendację z pytania 158: biżuteria jako łup ze Strażników krain.
- (a) tylko szkatułki u maga; (b) szkatułki u maga, a Strażnicy dają darmową szkatułkę swojej krainy; (c) tylko łup ze Strażników.
Gra: bc

Szczegóły: cała propozycja (33 sztuki, liczby, łączenie duplikatów +1…+5 także dla broni, dwie wersje scenki) w [[Biżuteria — szkatułki, lista i łączenie duplikatów]]. Zdanie agenta (D-114): (b) — zostaje pomysł Pawła i powód Karola, żeby wracać do Strażników. Waluta szkatułek tylko Rybki; za Diamenty albo Robux to płatne losowanie (`PolicyService`, osobna decyzja). Zmienię zdanie, jeśli Strażnicy dostaną inny stały łup, który wystarczy jako powód powrotu.
**Odpowiedź:**
- Paweł (czat z agentem, 2026-12-11): przyjął całą propozycję z poprawkami agenta („dobra akcpetuje to tak jak tez powyzsze”) — (b); zapisał agent. Karol może się nie zgodzić.
- Paweł (czat z agentem, 2026-12-15): jedna sakwa zamiast sakiew krain, pula rośnie z odblokowanymi krainami — darmowa sakwa od Strażników to ta sama jedna sakwa; zapisał agent.
Rozstrzyga: D-271
Rozstrzyga: D-281

## 217. Sklep za Robuxy: co sprzedajemy i za ile?
- Paweł 13.12 (playtest): „wiarygodny sklep za Robuxy, zgodny z grą, zamiast aktualnych atrap — do uzgodnienia z Karolem”. Wygląd okna przyjęty (D-260), produkty i ceny to dalej atrapy (D-036, D-086).
- Do ustalenia: lista produktów (Rybki, Diamenty, gamepassy: x2 Rybek, auto-walka, sloty, VIP, kosmetyka) i ceny w Robuxach.
- (a) agent rozpisuje propozycję listy i cen pod obecną ekonomię, Wy wybieracie; (b) najpierw sami ustalacie listę na sesji; (c) nie teraz.
Gra: bc

Szczegóły: punkt #10 w [[Playtest 2026-12-13 — uwagi Pawła]]. Granice z [[Rejestr decyzji]]: waluta za Robuxy dozwolona (Karol 13.11 przy D-021), losowania tylko za walutę z gry; jajka i szkatułki za Robux albo Diamenty to płatne losowanie (`PolicyService`, widoczne szanse — pytania 43 i 216). Zdanie agenta (D-114): (a) — konkretna lista z cenami szybciej da się ocenić niż pusta rozmowa; nic nie wgrywamy do Roblox przed decyzją.
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „Bierzemy wszystko to co polecasz” — wariant (a).
Rozstrzyga: D-288

## 218. Karol: sekretny kamień i skrzynia za kamieniem powrotu?
- Pomysł Pawła 13.12 (playtest): za kamieniem powrotu mały kamień; kto go obejdzie, widzi „???”, przytrzymanie E przenosi do sekretnego miejsca ze skrzynią z sekretnym przedmiotem.
- Paweł chce ustalić z Karolem: gdzie to miejsce, jaki przedmiot, czy skrzynia jednorazowa na gracza.
- (a) tak, Karol buduje miejsce, przedmiot ustalacie razem; (b) tak, ale później; (c) nie.
Gra: bc

Szczegóły: punkt #3b w [[Playtest 2026-12-13 — uwagi Pawła]]. Kamień powrotu i mapy pasów są Karola. Zdanie agenta (D-114): dobry „sekret do odkrycia”, o którym gracze mówią sobie nawzajem — tani w budowie i dobry na klipy. Skrzynia jednorazowa na gracza (zapis w stanie gracza), przedmiot kosmetyczny albo unikatowy, ale nie silniejszy od łupu Strażnika, żeby nie psuć postępu. Zmienię zdanie, jeśli sekret ma dawać przewagę w walce.
**Odpowiedź:**
- Paweł (czat z agentem, 2026-12-15): „3b — możemy spróbować wdrożyć”. Agent Pawła robi próbę (D-275): miejsce, przedmiot i jednorazowość jak w zdaniu agenta, do obejrzenia przez Karola i Pawła przed uznaniem za gotowe; zapisał agent.
- Agent Pawła (2026-12-15): próba wdrożona — pakiet `swiat/sekret_lasu/`, polanka wysoko nad Lasem, nagroda Forest Spirit Totem (Rare, bez premii), skrzynia raz na gracza. Do oceny: przedmiot, miejsce polanki (z Lasu może być widoczna jako wyspa na niebie), przytrzymanie 1,5 s.

## 219. Koło ocen: łagodniejsze szanse?
- Paweł 13.12 (playtest): „zrobienie mniej ostrych procentów” w upgraderze (razem z opcją AUTO, punkt #16a).
- Dziś szanse awansu na stopień z D-270: F 90%, D 80%, C 65%, B 50%, A 35%, S 22%, SS 12%.
- (a) łagodniej o jeden stopień, np. A 45%, S 30%, SS 18%; (b) łagodniej tylko do A, wysokie zostają rzadkie; (c) zostaje.
Gra: bc

Szczegóły: punkt #16b w [[Playtest 2026-12-13 — uwagi Pawła]]. D-270 (Karol 11.12) przyjął te liczby jako propozycję do strojenia w zadaniu balansu Karola (`swiat/kuznia/ustawienia.json`, sekcja `oceny`). Zdanie agenta (D-114): (b) — oceny do A to codzienny postęp i nie powinny frustrować, SS i SSS mają zostać trofeum; przy AUTO (#16a) ostre szanse bolą mniej, bo gracz nie klika każdej rolki. Zmienię zdanie, jeśli kalkulator balansu pokaże, że A→S kosztuje więcej niż dzień grania.
- **Dopisek 14.12 — dla Karola przy optymalizacji (Paweł: „zostaw Karolowi przy optymalizacji”):** Paweł dopisał uwagę #35 — „droższe upgrady, ale więcej dają, żeby najmniej dawał za ulepszenie +1”. Symulacja agenta Pawła: dziś do S średnio 8,7 rzutu (ok. 3 walki w Lesie), część kliknięć pusta; główny powód „mało daje” to zaokrąglenie statystyki (w Lesie bazy 1–5, więc 3–4 z 5 stopni do S nie zmieniają liczby). Warianty: W2 — każde kliknięcie na pewno +1 stopień, 20% na +2, cena rosnąca z oceną (4, 4, 6, 6, 10, 16, 24 × dzisiejszy rzut) → ok. 8–10 walk do S, 4 kliknięcia zamiast 9; albo minimum +1 do liczby za każdy stopień (`LogikaKuzni.luau`, ryzyko: Common przegoni Rare). Liczby i warianty: punkty #35 i #16b w [[Playtest 2026-12-13 — uwagi Pawła]].
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „Bierzemy wszystko to co polecasz” — wariant (b).
Rozstrzyga: D-285

## 220. Karol: leśny troll odradza się długo — celowo?
- Paweł 13.12 (playtest): „długi respawn leśnego trolla, czy tak powinno być?”.
- (a) tak, celowo (elita); (b) skrócić — do ilu sekund?
Gra: bc

Szczegóły: punkt #11 w [[Playtest 2026-12-13 — uwagi Pawła]]. Pas Lasu i jego dane są Karola; agent sprawdzi czas odrodzenia w danych i porówna z innymi potworami, ale liczby nie zmieni bez odpowiedzi.
**Odpowiedź:**
- Karol (przez Pawła na czacie z agentem, 2026-12-15): „karol mówi, że tak ma być” — (a) celowo; zapisał agent.

## 221. Karol, Paweł: próg poziomu w krainie, żeby kuźnia była konieczna?
- Paweł 13.12 (przez Karola 14.12): przeszedł całą grę bez wykucia ani jednego przedmiotu, samymi walkami.
- Symulacja na plikach gry (14.12): bez kuźni ok. 15 h i 2 500 walk (koniec na 59. poziomie), z kuźnią 5,9 h i 680 walk — da się, tylko dłużej.
- (a) miękki próg: powyżej Las 12 / Bagno 26 / Dżungla 45 potwory dają 10% doświadczenia, z komunikatem „wykuj lepszy sprzęt”; (b) zostawić; (c) inne progi.
Gra: bc

Szczegóły: wariant (a) w symulacji — bez kuźni nikt nie kończy gry, gracz z kuźnią bez zmian (5,9 h, 12 z 12 kończy, nikt nie dochodzi do progu). Narzędzie: `python -B swiat/przejscie_gry/dlugosc_z_plikow.py 4 --bez-kuzni --sufit las=12,bagno=26,dzungla=45` (bez `--bez-kuzni` — gracz z kuźnią). Zdanie agenta (D-114): (a) — kuźnia to główna pętla (D-214), a grind zamiast niej daje 15 godzin bez nagrody i nudę („bez awansu” do 26 minut); próg musi iść z komunikatem, bo bez niego gracz poczuje ścianę bez wyjaśnienia. Zmienię zdanie, jeśli prawdziwi gracze w teście nie dochodzą do progu — wtedy (b). Wdrożenie (a): ok. 1–2 h agenta Karola (doświadczenie z łupu w pakietach krain, komunikat, próba w Play).
**Odpowiedź:**
- Karol (czat z agentem, 2026-12-14): „Szczerze mówiąc, nie chcę żadnego komunikatu wykuj lepszy sprzęt u Kowala. Chcę, żeby po prostu sprzęt dawał dużo większe statystyki niż po prostu to wynika z levela. Chcę, żeby gra była za trudna, jeżeli chce ktoś ją przejść samym levelem. W sensie, żeby nawet zajęła, nie wiem, po 100 godzin, żeby przejść ją samym levelem.” — zapisał agent Karola.
Rozstrzyga: D-272

## 222. Karol: teleport po Strażniku — zostawić klejnot w gnieździe?
- Paweł 13.12 (#13): „teleport nie działa po Grove Guardianie”. Próba 14.12: działa, gdy gracz włoży Forest Gem w gniazdo portalu w miasteczku (D-205, Twoja propozycja z 30.11).
- (a) zostawić klejnot i dodać wyraźniejszy komunikat przy zablokowanym TELEPORT; (b) teleport otwiera się sam po Strażniku.
Gra: bc

Szczegóły: `swiat/teleport_chmury/testy/proba_portalu.py` 8/8 (gem, baner „FOREST GEM! Bring it to the portal in town”, wskazówka do gniazda, „PORTAL UNLOCKED!”, teleport do Lasu). Paweł poszedł do Bagna pieszo i kroku nie zauważył — nowy gracz też może. Zdanie agenta: (a) z komunikatem przy kliknięciu TELEPORT („Put the Forest Gem in the portal in town”) i strzałką do gniazda po wyjściu z Lasu.
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „Bierzemy wszystko to co polecasz” — wariant (a).
Rozstrzyga: D-287

## 223. Karol, Paweł: czarnoksiężnik i porwana kotka króla — także w grze?
- Karol 14.12: odcinek 1 serii filmowej to porwanie kotki króla przez złego czarnoksiężnika-kocura i przegrana bohatera w jego sali tronowej (D-274). W grze tych postaci i tego miejsca nie ma.
- (a) film teraz, a w grze na razie jedno zdanie króla o porwanej kotce; pełny prolog później (poleca agent);
- (b) najpierw prolog w grze (czarnoksiężnik, sala tronowa), dopiero potem publikacja odcinka;
- (c) historia zostaje tylko w rolkach, gra jej nie opowiada.
Gra: bc

Szczegóły: [[Seria z historią — Zamknięte bramy (propozycja)]] (sekcja o nowej wersji odcinka 1), [[Poradnik — pierwsze minuty gracza (propozycja)]]. Król w grze jest człowiekiem — osobno do ustalenia, czy tak zostaje.
Karol 14.12.2026 na czacie z agentem: „Film teraz i na Main Sesji przy wprowadzaniu poradnika to będzie poruszane.” oraz „Król człowiek.” Film jest gotowy i czeka na akceptację w zakładce Marketing; część o grze zostaje otwarta do sesji głównej.
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „Bierzemy wszystko to co polecasz” — wariant (a).
Rozstrzyga: D-288

## 224. Karol: szczęście (LUCK) kuźni — który wariant przy optymalizacji?
- Paweł 14.12 (playtest #34): szanse są za trudne; decyzję zostawił Karolowi przy optymalizacji.
- Dziś pierwszy Legendary średnio po ok. 383 walkach (ok. 3 h gry); Epic szybko dzięki ochronie.
- (f) +5% za każdą sztukę ponad 4 we wsadzie + łagodniejsza tabela Legendary 1/3/6/10/15% → ok. 84 walki; (g) sama tabela → ok. 92 walki; (a) mnożnik krain ×1/×2/×4; (c) zostaje.
Gra: bc

Szczegóły: punkt #34 w [[Playtest 2026-12-13 — uwagi Pawła]] (symulacja agenta Pawła; mieszanka walk 85/12/3 zwykłe/rzadkie/Strażnik to założenie). Propozycja agenta: (f), najtańsza zmiana to (g) — jedna tabela w `swiat/kuznia/ustawienia.json`. Przy okazji do poprawy: okno kuźni (`src/shared/KuzniaDane.luau`) liczy LUCK bez połówki za składnik z niższej krainy, a serwer ją stosuje — gracz widzi wyższe szanse niż prawdziwe.
**Odpowiedź:** Karol 15.12 (czat z agentem): żaden wariant szczęścia — „nie chcę, żeby to laka dawał”; składnik wybiera przedmiot z puli krainy, szanse rzadkości stałe (zmienia je tylko drzewko). Rozstrzyga: D-283

## 225. Paweł: cennik sprzedaży przedmiotów — który wariant wdrożyć?
- Playtest #23: SELL w EQ dziś „SOON”; plecak kuźni (80) zapełnia się w ok. ¼ Dżungli i kuźnia odmawia.
- (B, rekomendacja) ok. 24% kosztu wykucia: Common z Lasu 15, Legendary z Dżungli 540 Rybek; (A) ok. 13%, jak pety; (C) ok. 38%.
- Biżuteria w pierwszej wersji: tak czy nie (agent: później)? Łup kowala: wyłączyć zamiast sprzedawać zapasy (agent: wyłączyć)?
Gra: bc

Szczegóły: [[Sprzedaż przedmiotów — cennik (propozycja)]] (model ekonomii drugiej sesji, 15.12: sprzedaż w każdym wariancie traci Rybki względem kucia; przez całą grę daje ok. 4 / 7 / 12% zarobku z walk). Najpierw kuźnia, potem ewentualnie biżuteria; potwierdzenie przy Epic i wyżej sprawdza serwer.
**Odpowiedź:** Paweł 15.12: „23 - B, dodaj odrazu tez mozliwosc sprzedazy bizuteri” + MULTI SELL w EQ. Rozstrzyga: D-277 (łup kowala — bez odpowiedzi).

## 226. Paweł: ile Diamentów z walk — który wariant?
- Playtest #21: dziś ok. 810 Diamentów za całą grę (prawie tylko poziomy i Strażnicy), drzewko kosztuje 6,9–7,6 tys., czyli 11%.
- (W2, rekomendacja) każda wygrana: 10% na 2 / 4 / 6 (Las / Bagno / Dżungla) i elity zawsze 5 / 8 / 12 → ok. 1 300 za grę, po grze ×2,8.
- (W1) tylko elity i ponowny Strażnik → ok. 1 040; (W3) jednorazowo za pierwszą wygraną z każdym gatunkiem → ok. 1 040.
Gra: bc

Szczegóły: [[Diamenty z walk — liczby (propozycja)]] (model `dlugosc_z_plikow.py`, mediany 6 przejść; porównanie ze sklepem: W2 dokłada za grę mniej więcej jedną paczkę 500 / 49 R$, darmowy gracz po grze ma 17% drzewka). Zdanie agenta (D-114): W2 — Paweł prosił o Diamenty z walk, a nie z rzadkich wydarzeń, a drop rosnący z krainą nie opłaca się farmić w Lesie. Zmienię zdanie, jeśli wielkości paczek w sklepie (pytanie 217) spadną tak, że 1 300 darmowych Diamentów będzie warte więcej niż jedna mała paczka. Pliki danych potworów i silnika są Karola (D-275 pozwala agentowi Pawła). Wdrożenie: ok. 1–1,5 h.
**Odpowiedź:** Paweł 15.12: „21 - W2”. Rozstrzyga: D-278

## 227. Paweł: zakładka SKILLS w drzewku — czy taki układ?
- Playtest #9: trzecia zakładka SKILLS w oknie drzewka — 3 sloty (zajęty, pusty, zamknięty z ceną), siatka umiejętności klasy, karta z liczbami (D-276), EQUIP / UPGRADE, przeciąganie.
- Niekupione umiejętności: (a, rekomendacja) widać je szare z napisem IN TREE; (b) tylko kupione.
- Plecak EQ: (a, rekomendacja) usunąć martwy kod pasa, bez skrótu; (b) trzy małe ikony założonych umiejętności, które otwierają zakładkę SKILLS.
Gra: bc

Szczegóły: [[Zakładka umiejętności w drzewku (propozycja)]], makieta `assets/makiety/candy-sky/46_zakladka_umiejetnosci.jpg`. Od 9.12 (przebudowa EQ, D-255) listy umiejętności nie ma w grze, więc gracz prawdopodobnie nie może zmienić wyboru, choć kupuje poziomy — dlatego agent proponuje zbudować to przed balansem Diamentów (pytanie 226). Budowa: ok. 3–4 h, tylko klient, bez nowych grafik i bez zmian serwera.
**Odpowiedź:** Paweł 15.12: buduj, z poprawkami ułożenia; zamknięty slot „SKILL TREE” zamiast ceny. Rozstrzyga: D-279

## 228. Paweł: przedmioty, których nie da się zdobyć — co z nimi?
- Od 14.12 start jest bez przedmiotów, więc 21 przedmiotów startowych (dawne zestawy Rycerza, Zwiadowcy i Maga, „Kamień na kijku” Wojownika) nie ma dziś skąd wziąć.
- Zestawy Lasu Apprentice (Mag) i Tracker (Zwiadowca), 10 części: Index pokazuje je jako RARE, ale nie ma ich w kuźni ani u kowala.
- (a, rekomendacja) dodać oba zestawy Lasu do kuźni jako Rare, startowe ukryć w Index; (b) wszystkie do kuźni; (c) usunąć z Index.
Gra: bc

Szczegóły: porównanie z 15.12 (uwaga #39 w [[Playtest 2026-12-13 — uwagi Pawła]]): 283 przedmioty kuźni, ramki zgodne z Index. Index ukrywa już przedmioty „tylko start”, których gracz nie zdobył. Zdanie agenta: przedmiot widoczny w kolekcji i niemożliwy do zdobycia psuje kolekcjonowanie — gracz szuka go bez końca.
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „Bierzemy wszystko to co polecasz” — wariant (a).
Rozstrzyga: D-285

## 229. Paweł: które przedmioty mają mieć rzadkość Rare (niebieska ramka)?
- W katalogach nie ma przedmiotów Rare: są zwykłe (199), epickie (27), legendarne (38) i Unique (19). Rare to dziś tylko wylosowana rzadkość wykutego egzemplarza (D-194).
- Od 15.12 wykuty przedmiot ma ramkę wyższej z rzadkości: swojej albo najlepszego egzemplarza — niebieską widać po wykuciu Rare.
- (a) bez zmian; (b, rekomendacja) Rare dostają zestawy Lasu Apprentice i Tracker (Index już nazywa je RARE, pytanie 228) i po jednym zestawie z Bagna i Dżungli; (c) Rare = najwyższy poziom zwykłych przedmiotów każdej krainy.
Gra: bc

Szczegóły: Paweł 15.12: „dalej rare itemy nie mają ramek”. Ramki kuźni i Index biorą rzadkość z pola `stopien` danych kuźni (`swiat/kuznia/dane.py`, katalogi `swiat/postacie/*_sklep.json`, pole `rzadkosc`). Zmiana (b) albo (c) to wpis w katalogach Karola i ponowne wygenerowanie danych kuźni; szanse rzutu (D-230) trzeba wtedy rozszerzyć o grupę Rare.
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „Bierzemy wszystko to co polecasz” — wariant (b).
Rozstrzyga: D-285

## 230. Paweł: większe premie petów do statystyk?
- Po poprawce z #28 premie petów działają, ale są ledwo widoczne: Common i Uncommon (+3%) to +1 punkt, czyli ok. +1–2% ciosu albo HP. Legendarny +20% STR daje ok. +7–11% ciosu.
- (a, rekomendacja) Common i Uncommon 5%, Rare 20%, Epic 35%, Legendary 50% (pet z dwiema statystykami dzieli to na dwie). Legenda +50% STR to ok. +18–29% ciosu.
- (b) wszystko ×3, także Common 10%. To zmienia D-101 („zwykłe pety tylko mała pasywka”).
- (c) bez zmian: pety są głównie dla Rybek z zagrody.
Gra: bc

Szczegóły: liczby z silnika walki (wojownik, rozkład klasy; „z bronią” = broń +25), rozpisane w [[Playtest 2026-12-13 — uwagi Pawła]] #28. Przyrost ciosu przy +X% STR na 10. poziomie: 3% → +1,8% (z bronią +1,1%), 10% → +5,5% (+3,4%), 20% → +10,9% (+6,8%), 25% → +14,5% (+9,1%), 40% → +21,8% (+13,6%), 50% → +29,1% (+18,1%). HP przy +X% CON: 3% → +1,3%, 15% → +6,6%, 30% → +14,4%, 50% → +23,6%. Działa tylko jeden aktywny pet, a kopie się nie sumują (łączenie w gwiazdki to pytanie 207). Granica jednego źródła w stanie gracza to 100%, więc wszystkie warianty się w niej mieszczą. Liczby są w `swiat/pety_proba/ustawienia.json` (`skill.mod.procent`) i w strażniku `MALA_PREMIA_MAKS = 0.03` w `dane_petow.py`; po zmianie trzeba przegenerować `DanePetow.luau` (`zbuduj.py`). Zdanie agenta (D-114): (a). Pogoń za legendą to haczyk na kupowanie jajek, a różnica 5% → 50% widać od razu na karcie STR. Zwykłe pety zostają małe, zgodnie z D-101. Zmienię zdanie, jeśli kalkulator przejścia pokaże, że legenda +50% skraca grę o więcej niż ok. 10%. Wtedy (a) z legendą 35%.
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „Bierzemy wszystko to co polecasz” — wariant (a).
Rozstrzyga: D-286

## 231. Paweł: jedna sakwa — nowsze krainy częściej w puli?
- D-281 działa: pula rośnie z krainami, a cena sakwy to cena najwyższej krainy (120 / 300 / 550).
- Kraina sztuki losuje się dziś po równo, więc po Dżungli gracz płaci 550 za średnią bazę 6 (dawna sakwa dżunglowa: 9). Cena rośnie 1,83 raza, wartość 1,33 raza.
- (a) wagi 1/2/4: najnowsza kraina najczęściej; (b) cena jako średnia cen puli; (c) zostaje po równo.
Gra: bc

Szczegóły: jedna liczba w `swiat/bizuteria/ustawienia.json` (`krainy.*.waga` albo sposób liczenia ceny). Zdanie agenta (D-114): (a) — gracz po nowej krainie ma czuć, że sakwa się poprawiła, a stare sztuki dalej wypadają. Zmienię zdanie, jeśli przy balansie D-280 sakwa okaże się za mocnym źródłem statystyk.
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „Bierzemy wszystko to co polecasz” — wariant (a).
Rozstrzyga: D-285

## 232. Paweł, Karol: Pustynia przed wydaniem czy jako Update 1?
- Plan czwartej krainy gotowy: [[Pustynia — plan krainy (propozycja)]] (strefy, 5 potworów z animacjami walki, łup, przedmioty, pety, struktury).
- Budowa to ok. 2–3 tygodnie pracy agentów (najwięcej: modele).
- (a) jako „Update 1: Desert” po wydaniu; (b) przed wydaniem; (c) najpierw tylko plan pasa i pilot jednego potwora.
Gra: bc

Szczegóły: Zdanie agenta (D-114): (a) — wydanie trzech krain (D-280, ok. 6 h) jest w przygotowaniu, a nowa kraina tuż po starcie to sprawdzony powód powrotu graczy; (c) można zacząć od razu, bo nic nie blokuje. Zmienię zdanie, jeśli testerzy przechodzą trzy krainy szybciej niż w 3 h — wtedy (b).
**Odpowiedź:**
- Paweł (czat z agentem, 2026-12-15): „testerzy przeszli 3 krainy w ok. 1,5 h bez pakietów za Robux, więc uważamy, że na starcie powinno być więcej krain … zróbmy szkic pasa pustyni” — kierunek (b): Pustynia w grze od startu, najpierw szkic pasa (offline, model Fable na prośbę Pawła). Warunek zmiany zdania agenta spełniony (< 3 h). Zapisał agent.
- Paweł (czat z agentem, 2026-12-16): „może spróbujmy zacząć w Studio budowę, najwyżej potem będziemy poprawiać” i „dawaj dalej, lecimy”. Mapa Pustyni stoi w Studio, zamknięta dla graczy. **Konflikt do rozstrzygnięcia:** D-106 (Karol, 19.11) mówi „Pustyni na razie nie budujemy”; potrzebny jest podpis pod nową decyzją, która ją zastąpi. Zapisał agent.

## 233. Karol, Paweł: kuźnia — najtańszy wsad daje najwięcej Legendary?
- Po D-283 rzadkość nie zależy od wsadu, więc wsad 4 sztuk daje najwięcej Legendary na grę (10,3 wobec 4,6 przy wsadzie z całego zapasu — symulacja).
- Hamulcem jest tylko cena wykucia w Rybkach (ta sama za 4 i za 16 sztuk).
- (a) zostawić i ustawić cenę przy optymalizacji D-280; (b) mocniejsza nagroda za pełny wsad (np. +6 % za sztukę zamiast +4 %); (c) zostaje jak jest.
Gra: bc

Szczegóły: [[Kuźnia — składnik wybiera przedmiot (D-283)]], symulacja `swiat/kuznia/symulacja_d283.py`. Zdanie agenta (D-114): (a) — cena w Rybkach i tak czeka na optymalizację D-280, a mały wsad szybciej zużywa słabe składniki. Zmienię zdanie, jeśli testerzy kują tylko po 4 sztuki i Legendary tracą wartość — wtedy (b).
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „Bierzemy wszystko to co polecasz” — wariant (a).
Rozstrzyga: D-285

## 234. Karol, Paweł: zbroje Bagna i Dżungli — różne poziomy setów?
- Trzy sety zbroi Bagna (i tak samo Dżungli) mają ten sam poziom, więc po D-283 składnik nie zmienia tam przedmiotu (set wypada losowo); różnica jest dopiero przy Epic.
- (a) różne poziomy setów w krainie (np. Bagno 11 / 15 / 19); (b) set wskazany przez składnik (każdy set przypisany do grupy potworów); (c) zostaje losowo.
Gra: bc

Szczegóły: [[Kuźnia — składnik wybiera przedmiot (D-283)]]. Dotyczy danych setów Pawła (katalogi zbroi, premie setów). Zdanie agenta (D-114): (a) — prosta zmiana danych, a gracz widzi postęp w krainie także w zbroi. Zmienię zdanie, jeśli sety mają różnić się stylem, a nie siłą — wtedy (b).
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „Bierzemy wszystko to co polecasz” — wariant (a) z poprawką: „w lesie też jest jeden set legendarny, epicki itd. Ilości setów legendarnych, epickich przez krainy się nie zmieniają. Możesz mieć legendarny przedmiot z lasu, ale nie będzie tak mocny jak na przykład legendarny z następnej krainy.”.
Rozstrzyga: D-285

## 235. Paweł: karty petów ×2 i ×3 na telefonie za drobne?
- Po wykluciu ×2 i ×3 karty petów mają na telefonie 8–11 pkt (Galaxy A06) i 10–13 pkt (iPhone 14). Za drobne są premia i pigułka „CHANCE”.
- Pojedyncza karta jest już na telefonie o 1/3 większa (14–19 pkt). Trzy karty w rzędzie nie mają miejsca, żeby urosnąć.
- (a) na telefonie przy ×2 i ×3 karta bez premii i bez „CHANCE”, tylko nazwa i rzadkość (premię widać w oknie petów); (b) karty po kolei, jedna duża na raz; (c) zostaje.
Gra: bc

Szczegóły: pomiar w Device Simulator, noc 16.12.2026 (`src/client/WyklucieCandy.luau` → `karta()`; zrzut w raporcie panelu „Telefon — noc”). Zdanie agenta (D-114): (a) — w tej chwili gracz patrzy na pety, a nazwa i rzadkość czytają się od razu; (b) wydłuża scenkę ×3 o kilka sekund przy każdym otwarciu. Zmienię zdanie, jeśli Paweł chce, żeby premia była widoczna od razu w scence — wtedy (b).
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „Bierzemy wszystko to co polecasz” — wariant (a).
Rozstrzyga: D-286

## 236. Karol, Paweł: sklep za Robuxy — który wariant cen?
- Propozycja: [[Sklep za Robuxy — lista i ceny (propozycja)]] — 7 karnetów i 3 paczki Diamentów, bez losowań za Robuxy (D-015); Rybek nie sprzedajemy.
- (a) ostrożny: bez 2X EXP i ULTIMATE, mniejsze paczki; (b) środkowy: STARTER 99, VIP 249, 2X EXP 299, AUTO PASS 249, 2X FISH 99, +2 PEN SLOTS 149, ULTIMATE 599, Diamenty 150 / 700 / 3 000 za 49 / 199 / 799 R$; (c) agresywny: wyższe ceny i paczka na całe drzewko.
- Wobec atrap w oknie wypadają 2X LUCK (kłóci się z D-283) i jajko w MEGA PACK (D-015, D-086).
Gra: bc

Szczegóły: D-288 (pytanie 217, wariant a). Zdanie agenta (D-114): (b), ale 2X EXP i ULTIMATE wystawić dopiero, gdy gra trzyma ok. 6 h (D-280) albo wejdzie Pustynia — dziś testerzy przechodzą trzy krainy w ok. 1,5 h, a z 2X EXP i auto-walką byłaby to niecała godzina. Zmienię zdanie, jeśli testerzy z 2X EXP dalej grają po przejściu (drzewko, pety, Index). Nie wdrażać wymiany Diamenty → Rybki z D-038, bo zamieniłaby jajka, kuźnię i koło w płatne losowania (PolicyService). Wykonanie po wyborze: pliki Pawła `SklepRobuxDane.luau` i `SklepRobuxClient`, produkty w Creator Dashboard, zakupy na serwerze.
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „To jest do optymalizacji. Ile realnie dają te pakiety użytkownikowi.” — wariant nie wybrany; najpierw policzyć, ile każdy produkt daje graczowi w grze (czas, Rybki, Diamenty, siła), w ramach optymalizacji D-280. Pomijanie walk za Robuxy (D-291) dochodzi do listy.
Dopisek agenta (2026-12-16): policzone w [[Sklep za Robuxy — lista i ceny (propozycja)]], sekcja „Ile realnie daje każdy produkt (16.12)”. W sam raz: AUTO PASS, STARTER, 700 Diamentów. Za mocne przy dzisiejszej długości gry: 2X EXP, SKIP PASS, ULTIMATE. Prawie bez wartości: produkty na Rybki (gracz kończy z dwiema trzecimi Rybek niewydanych) i VIP. Wariant nadal do wyboru.
Dopisek agenta (2026-12-18 wieczór, Karol: „Zaprojektuj i optymalizuj sklep roblox, tak aby faktycznie już można było w nim kupić fizycznie”): w sklepie zostało tylko to, co po zakupie naprawdę działa — AUTO PASS 249 R$, SKIP PASS 299 R$, Diamenty 150 / 700 / 3 000 za 49 / 199 / 799 R$. Wypadły atrapy bez działania w grze (STARTER, MEGA, VIP, 2X GOLD, 2X LUCK, PET STORAGE); Rybek dalej nie sprzedajemy. Ceny są robocze (agent, z wariantu b; SKIP PASS droższy, bo skraca grę mocniej niż AUTO PASS) i zmienia się je w Creator Hub bez kodu. Produkty w Roblox są od 18.12 na polecenie Karola, choć D-288 mówiło „nic nie wgrywamy przed wyborem”. Wariant nadal do wyboru — [[Sklep za Robuxy — lista i ceny (propozycja)]], sekcja „W grze od 18.12”.
Odpowiedź Karola (czat z agentem, 2026-12-19): „Tak na ceny, jeżeli spełniają kryterium optymalizacji.” Agent sprawdził warunek: AUTO PASS 249 i Diamenty 49 / 199 / 799 spełniają; SKIP PASS podniesiony z 299 do 399 R$, żeby godzina oszczędzonej gry kosztowała tyle co przy AUTO PASS.
Rozstrzyga: D-305

## 237. Karol, Paweł: auto-walka — co znaczy „pełny plecak”?
- D-287: seria auto-walki staje „przy pełnym plecaku składników”, a gra nie ma osobnej pojemności plecaka składników.
- (a) wdrożone roboczo: składnik gatunku doszedł do limitu kuźni (9 999) — seria omija ten gatunek, a bez celu staje;
- (b) nowa pojemność plecaka składników (np. 200 sztuk razem), opróżnia ją kuźnia albo sprzedaż; (c) niższy limit na gatunek (np. 99).
Gra: bc

Szczegóły: [[Auto-walka (D-287)]]. Zdanie agenta (D-114): (c) na start, (b) później — przy 9 999 seria praktycznie nigdy nie stanie z tego powodu, a pełny plecak to naturalny powód powrotu do miasta (kuźnia, sprzedaż). (c) to jedna liczba w ustawieniach kuźni, (b) wymaga okna i zasad. Zmienię zdanie, jeśli testerzy wolą długie serie bez powrotów.
**Odpowiedź:** Karol (czat z agentem, 2026-12-16): „Okej” — wariant (c), limit 99 sztuk jednego składnika.
Rozstrzyga: D-291

## 238. Paweł, Karol: poziomy przedmiotów Pustyni — 31–40 czy 46–60?
- Przedmioty krain idą co 10 poziomów: Bagno 11–20, Dżungla 21–30. Wg tego wzoru Pustynia ma 31 / 33 / 35 / 38 / 40.
- Plan krainy podał 46 / 50 / 55 / 60, czyli według poziomów potworów (45–65).
- (a) 31–40, dalej wzór katalogu; (b) 46–60, przedmioty równo z potworami — wtedy trzeba przeliczyć Bagno i Dżunglę.
Gra: bc

Szczegóły: [[Pustynia — sety, biżuteria i nowe Unique (propozycja)]]. Zdanie agenta (D-114): (a), bo kuźnia, premie setów i ceny liczą się dziś od tych poziomów, a w Dżungli przedmioty też są poniżej potworów (21–30 przy 26–45). Unique mają Lv 30 — przy (a) legenda Pustyni (Lv 40) ma wyższy poziom niż Unique; do sprawdzenia przy D-280. Zmienię zdanie, jeśli kalkulator pokaże, że gracz na 55 z przedmiotami Lv 40 nie wygrywa w Cactus Canyon.
**Odpowiedź:** Karol (czat z agentem, 2026-12-17 wieczór): „31–40” — wariant (a).
Rozstrzyga: D-299

## 239. Paweł: biżuteria Pustyni — własne 11 sztuk?
- Dziś 33 sztuki są wspólne dla krain, a kraina zmienia tylko liczby (D-281).
- (a) 11 nowych sztuk (4C / 3R / 2E / 1L / 1U), wypadają tylko przy rzucie Pustyni; (b) Pustynia jako czwarta kraina dla tych samych 33 sztuk; (c) 3 sztuki z planu krainy.
Gra: bc

Szczegóły: [[Pustynia — sety, biżuteria i nowe Unique (propozycja)]] (punkt 3). Zdanie agenta (D-114): (a) — tylko ikony, jeden arkusz, a nowa kolumna w kolekcji to cel na nową krainę. Zmiana w serwerze: pula sztuk zależy od krainy rzutu. Zmienię zdanie, jeśli łączenie do +5 okaże się już dziś za wolne — więcej sztuk je spowalnia.

## 240. Paweł, Karol: mniej modeli na krainę — rzadkość jako kolor?
- Dziś kraina to ok. 95 modeli (5 setów × 6 części × 3 klasy + tarcze), na 8 krain ok. 760 modeli i tyle samo ikon; Las, Bagno i Dżungla mają już ok. 265.
- (a) bez zmian (D-285); (b) na klasę 2 wyglądy: set krainy, który wypada jako Common / Rare / Epic w innym kolorze i z poświatą, plus własna legenda — 38 modeli na krainę; (c) jak (b), ale zwykła zbroja wspólna dla klas (D-173), broń pod klasę — 28 na krainę.
- Las, Bagno i Dżungla zostają, jak są; zmiana od Pustyni.
Gra: bc

Szczegóły: [[Pustynia — sety, biżuteria i nowe Unique (propozycja)]]. Zmienia zatwierdzoną D-285 (Karol 16.12: ta sama liczba setów epickich i legendarnych w każdej krainie) — potrzebna nowa decyzja. Zdanie agenta (D-114): (b). Rzadkość i tak należy do egzemplarza (D-194), a ten sam model w kolejnych odcieniach to sprawdzony wzór kolekcji na Roblox (Golden i Rainbow w Pet Simulator): Index dalej ma dużo pozycji, a modeli jest 2,5 razy mniej (5 krain: ok. 190 zamiast 475). Epic dostaje kolor akcentu i małą poświatę z kodu, bez nowego modelu. Koszt: raz system odcieni w Roblox (części akcentu w kolorze rzadkości) — ok. 1 dzień pracy agenta. Ryzyko: Epic mniej „wow” niż osobny set — sprawdzić na jednej krainie. (c) tnie jeszcze 10 modeli na krainę, ale klasy wyglądają tak samo; zmienię zdanie na (c), jeśli testerzy nie rozróżniają klas po zbroi, tylko po broni.
**Odpowiedź:** Paweł (czat z agentem, 2026-12-16): „no dobra, zostajemy przy starym” — wariant (a), D-285 bez zmian; arkusze ikon Pustyni według pełnego rozkładu.

## 241. Paweł: szkice potworów Pustyni i jajka — budować?
- Pięć potworów w stylu Candy: okrąglejsze, bardziej kolorowe i z większymi oczami niż stare.
- Potwory: (a) zostają takie; (b) bliżej starych: ścięte krawędzie, spokojniejsze kolory; (c) uwagi do wybranych.
- Jajko: A „Dune Layers” (wydmy, polewa, słońce) albo B „Pyramid Tiles” (piramidki z fugą).
Gra: bc

Szczegóły: plansze `swiat/pustynia_potwory/podglad/` (`przeciwnicy.jpg`, `porownanie.jpg`, `jajko.jpg`), 0 kredytów. Zdanie agenta (D-114): potwory (a) z odchudzeniem (6,4–10,2 tys. trójkątów wobec 3–5,5 tys. w Dżungli), bo krainy już przeszły na Candy Sky; do poprawy Sandwhirl (wygląda jak lody, nie wir). Jajko A, bo najszybciej mówi „pustynia”. Zmienię zdanie, jeśli obok starych potworów w grze różnica będzie razić — wtedy (b).
**Odpowiedź:** Paweł (czat z agentem, 2026-12-16): „jajo B, potwory w porządku” — potwory (a), jajko B.
Rozstrzyga: D-293

## 242. Paweł: wygląd pięciu petów Jaja Pustyni — przyjąć?
- Pięć petów z opisu planu Pustyni, w stylu petów Lasu, Bagna i Dżungli: Cactuskin, Fennec Pup, Camel Calf, Sun Scarab, Little Sphinx.
- (a) przyjąć i robić klipy, efekty oraz wgranie; (b) uwagi do wybranych petów.
Gra: bc

Szczegóły: plansza `swiat/pety_proba/klatki/candy_pustynia_modele.jpg`, notatka [[Pety Pustyni — wersja Candy Sky (propozycja)]], 0 kredytów. Zdanie agenta (D-114): (a). Najmocniejsze w grze będą wielbłądek z garbem-lodem i sfinksik; najsłabszy jest fenek, który obok lisa z Lasu może wyglądać podobnie. Jeśli tak będzie, dam mu jaśniejszy, prawie biały kolor i większe uszy.
Dopisek z 2026-12-16: Paweł wybrał dla sfinksika bryłę C „Classic” (leży, do chodu wstaje); pozostałe cztery pety czekają na odpowiedź.
**Odpowiedź:**

## 243. Paweł: potwory Lasu w stylu Pustyni — podmieniać?
- Pięć potworów Lasu narysowanych w stylu Pustyni (D-293); ten sam pomysł, wysokość i obecne animacje.
- (a) podmieniamy wszystkie, z poprawkami slime'a i Strażnika; (b) tylko Muchomornik, Wilk i Troll; (c) zostają obecne.
- Las prowadzi Karol, więc po wyborze Pawła idzie do niego prośba o podmianę.
Gra: bc

Szczegóły: plansze `swiat/las_potwory_candy/podglad/` (`przed_po.jpg`, `rodzina.jpg`, `atak.jpg`). Zdanie agenta (D-114): (a) — inaczej Pustynia będzie odstawać od trzech pierwszych krain, a to Las gracz widzi najpierw; podmiana jest tania, bo kości i klipy są te same. Poprawki: slime jest zbyt żółty, Strażnik mało się zmienił i blado wypada przy Strażniku Pustyni. Potem to samo czeka Bagno i Dżunglę (10 potworów). Zmienię zdanie, jeśli testerzy chwalą obecne potwory Lasu — wtedy (b). Niesprawdzone: eksport do Roblox, światło gry, telefon.
**Odpowiedź:** Paweł (czat z agentem, 2026-12-16): „wyślij poprawione pety lasu Karolowi, zleć jego agentowi, żeby poprawił tak samo pety reszty krain” — wariant (a), razem z Bagnem i Dżunglą.
Rozstrzyga: D-294
Dopisek: Karol (czat z agentem, 2026-12-16 ok. 22:05), po zrzutach walk z nowymi potworami w Studio: „Przywróć stare moby i ich wygląd. Stare były lepsze” — wariant (c); w Studio cofnięte, zapis w D-296, spór o styl Pustyni w pytaniu 244.

## 244. Karol, Paweł: Pustynia w innym stylu niż trzy pierwsze krainy?
- Karol 16.12 przywrócił stare potwory Lasu („stare były lepsze”, D-296), a potwory Pustyni Pawła są w nowym stylu (D-293, D-295).
- (a) każda kraina ma swój styl — Pustynia zostaje nowa; (b) Pustynia też w starym stylu; (c) wracamy do nowego stylu wszędzie, z poprawkami Karola.
- Do ustalenia między Karolem i Pawłem; do tego czasu nic się nie zmienia (Pustynia zamknięta dla graczy).
Gra: bc

Szczegóły: nowe potwory Lasu w walce: `swiat/las_potwory_candy/podglad/walka_play_slime.jpg`, `walka_play_straznik.jpg` (Grove Guardian w świetle areny wyszedł prawie czarny); plansze Bagna i Dżungli: `swiat/bagno_potwory_candy/podglad/przed_po.jpg`, `swiat/dzungla_potwory_candy/podglad/przed_po.jpg`. Zdanie agenta (D-114): najtańszy test to zrzut obok siebie — stary Strażnik Gaju i nowy Strażnik Klepsydry w tej samej walce; jeśli wyglądają jak z jednej gry, wystarczy (a). Zmienię zdanie, jeśli gracze albo testerzy wskażą nowe potwory jako ładniejsze.

**Dopisek 2026-12-17 wieczór:** Karol (czat z agentem): „Najpierw chcę zobaczyć” — dostał planszę piątki (`swiat/pustynia_potwory/podglad/runda_3.jpg`) i filmy walk; do jego odpowiedzi agent robi tylko części Pustyni niezależne od wyglądu, a kraina zostaje zamknięta dla graczy.

**Odpowiedź:** (a) — każda kraina ma swój styl, potwory Pustyni zostają w stylu Pawła (D-293, D-295); Pustynia otwarta dla graczy w porannej publikacji 18.12 (auto-akcept nocny wg D-301 — Karol sprawy nie rozpatrywał, do cofnięcia rano; Karol 17.12: „najpierw chcę zobaczyć”, agent zapowiedział na czacie przyjęcie stylu Pawła ok. 01:30 bez odpowiedzi).
Rozstrzyga: D-302

## 245. Karol, Paweł: pierwsza umiejętność klasy za darmo — zostawić?
- Od 17.12 każdy gracz ma od startu SKILL SLOT I i pierwszą umiejętność klasy (POWER SLASH / DIVE STRIKE / FIREBALL) w slocie 1; wcześniej kosztowały 15 + 20 Diamentów i poradnik ich nie kupował.
- (a) zostaje tak; (b) poradnik kupuje slot i umiejętność za dar Diamentów (gracz uczy się drzewka); (c) jak przed zmianą.
- Bez umiejętności postać wzorcowa nie wygrywa z trollem ani Strażnikiem Lasu (0% w kalkulatorze).
Gra: bc

Szczegóły: [[Drzewko umiejętności postaci]], sekcja „Sloty umiejętności”. Zdanie agenta (D-114): (a) albo (b) — obie dają umiejętność od pierwszej walki; (b) uczy drzewka, ale wydłuża poradnik o dwa kroki, a nowy gracz w pierwszych minutach odpada najłatwiej. (c) odpada: walki w Lesie są wtedy prawie nie do wygrania. Zmienię zdanie, jeśli dane z gry pokażą, że gracze sami kupują slot i umiejętność przed trollem.
**Odpowiedź:** Karol (czat z agentem, 2026-12-17): „b”.
Rozstrzyga: D-297

## 246. Karol, Paweł: napisy w oknach na telefonie — kto powiększa?
- Na małym telefonie (Samsung A06, 705 × 338) wiele napisów w oknach ma 4–8 px: w sklepie 13 z 36 (opisy kart, BEST VALUE, ONE TIME ok. 6 px), w ekwipunku 13 z 17 (statystyki, MULTI SELL), w drzewku ceny na heksach 4 px, w petach 3. Index jest czytelny.
- (a) agent Karola robi układ na telefon dla sklepu, ekwipunku i drzewka (litery co najmniej ok. 11 px, mniej kart w rzędzie, większe statystyki), w plikach Pawła z opisem; (b) Paweł w ramach swojego przeglądu UI (D-251); (c) zostaje.
Gra: bc

Szczegóły: pomiar agenta Karola 17.12 w Studio (Device Simulator, próba ze znacznikiem, bez zapisu gracza), zrzuty i liczby w raporcie panelu „UI na telefonie: pasek przycisków i miganie okien”. Przyczyna: okna są projektowane na ekran 1920 × 1080 i na telefonie zmniejszane w całości (współczynnik ok. 0,31), więc napis 20 px z makiety ma ok. 6 px. Tego samego dnia agent poprawił miganie okien przy otwieraniu i zmniejszył kolumnę przycisków HUD na telefonie (Karol: „UI na telefonie jest słabe lekko… wiele komponentów miga… bloki zakładek… za duże”). Zdanie agenta (D-114): (b), jeśli Paweł zrobi to w najbliższych dniach — to jego okna i jego redesign, a przeróbka trzech okien to kilka godzin; inaczej (a), bo większość graczy Roblox gra na telefonie i nieczytelny sklep kosztuje zakupy. Zmienię zdanie, jeśli na prawdziwym telefonie Karola napisy okażą się czytelne (symulator Studio bywa mniejszy niż prawdziwe urządzenie).

**Dopisek agenta 17.12 wieczór:** Karol zlecił „Popraw dużo bardziej czcionkę opisów — większe i lepsza, czytelniejsza czcionka do opisów” — zrobione na wspólnej karcie przedmiotu (EQ, kuźnia, sklep, umiejętności): opisy ok. 30% większe i ciemniejsze; krój opisów to osobne pytanie 248. Sklep, ekwipunek i drzewko (reszta tego pytania) bez zmian.

**Odpowiedź:** Karol (czat z agentem, 2026-12-17 wieczór): wybrał „Pustynia + zaległe okna Pawła” (Paweł na wakacjach; opis wyboru obejmował napisy na telefonie) — wariant (a): robi agent Karola, w plikach Pawła z opisem w kodzie.

## 247. Paweł: który klucz daje Strażnik Klepsydry?
- Jest model klucza Pustyni: słońce z klepsydrą Strażnika na główce, trzon z piaskowca (`klucz_pustynia`, 17.12).
- W danych bram klucz ma wygląd krainy, do której prowadzi: „DESERT KEY!” wypada ze Strażnika Dżungli i otwiera bramę na Pustynię.
- Do wyboru: (a) zostaje tak, a Strażnik Klepsydry kiedyś da klucz piątej krainy; (b) „DESERT KEY!” wypada ze Strażnika Klepsydry, a brama na Pustynię dostaje inny klucz.
Gra: bc

Szczegóły: model jest już w `ReplicatedStorage/KluczeBram` (zasób 106642610600186), więc scenka bramy Pustyni po Strażniku Dżungli używa go od razu zamiast klucza z klocków. Zdanie agenta (D-114): (a) — zgodne z trzema poprzednimi bramami, a klepsydra w główce i tak zapowiada bossa Pustyni. Zmienię zdanie, jeśli Paweł chce, żeby gracz zdobywał klucz w krainie, której klucz dotyczy.
**Odpowiedź:**

## 248. Karol, Paweł: opisy na kartach krojem BuilderSans zamiast Fredoki?
- Karol 17.12 zlecił „lepszą i czytelniejszą czcionkę do opisów”; na karcie przedmiotu opisy (set, zaklęcie, „Stats roll on every forge”, opis umiejętności, stopka) są teraz w BuilderSans Bold (krój interfejsu Robloxu), o ok. 30% większe i ciemniejsze.
- To odchodzi od D-254 (Paweł 8.12: zwykły tekst krojem Fredoka); tytuły, liczby i nazwy statystyk zostają w Luckiest Guy i Fredoce.
- (a) zostaje BuilderSans w opisach (nowa decyzja zastępuje D-254 w tej części; potem reszta okien); (b) wraca Fredoka, ale większa i ciemniejsza; (c) inny krój.
Gra: bc

Szczegóły: zmiana w `src/client/PodpowiedzPrzedmiotu.luau` (plik Pawła, na polecenie Karola, z opisem w kodzie): stała `FONT_OPIS` i rozmiary `OPIS` 17 / `OPIS_MALY` 15 (było 13–14 i 12 px projektu), ciemniejszy szary dopisków. Powrót do Fredoki = jedna stała. Plansza porównawcza (ta sama karta w BuilderSans i we Fredoce tej samej wielkości) w raporcie panelu z 17.12. Zdanie agenta (D-114): (a) — BuilderSans jest rysowany pod małe ekrany, a Fredoka One ma grube, okrągłe litery, które w małym rozmiarze zlewają się (e, a, s); styl Candy Sky niesie i tak Luckiest Guy w tytułach i liczbach. Zmienię zdanie, jeśli na planszy Fredoka w tej samej wielkości czyta się równie dobrze — wtedy (b), bez odchodzenia od D-254.

**Dopisek agenta 17.12, po próbie w Play:** plansza A/B (raport panelu z 17.12 wieczór) pokazuje, że w prawdziwej wielkości oba kroje czytają się podobnie — Fredoka jest grubsza, BuilderSans węższy, z wyraźniej rozróżnionymi literami. Najwięcej dały wielkość, ciemniejszy kolor i to, że karta na telefonie nie maleje już poniżej 90% (było 72%; opis ok. 15 px zamiast ok. 9). Warunek mojej zmiany zdania jest więc prawie spełniony: (b) jest równie dobrym wyborem, jeśli chcemy trzymać jeden krój zwykłego tekstu z D-254. W grze zostaje (a), bo o zmianę kroju prosił Karol.

**Dopisek 2026-12-18 01:40 (auto-akcept nocny wg D-301 — Karol sprawy nie rozpatrywał, do cofnięcia rano):** strona Karola — (a), BuilderSans zostaje w opisach (w grze bez zmian). Pytanie zostaje otwarte dla Pawła: (a) odchodzi od jego D-254, a D-301 nie dotyczy pytań do Pawła — decyzji w rejestrze brak.

## 249. Karol, Paweł: sloty umiejętności — tylko w drzewku czy też w EQ?
- Karol 11.12: „brakuje mi w moim equipmencie slotów na skille… umówiliśmy się, że skille też są zakładane”; D-279 (Paweł 15.12): umiejętności zakłada się w zakładce SKILLS drzewka.
- Od 17.12 (agent Karola, tymczasowo): nagłówek plecaka w EQ pokazuje 3 heksy slotów tylko do podglądu; dotknięcie otwiera drzewko na zakładce SKILLS.
- (a) zostaje tak — zakładanie w drzewku, podgląd w EQ; (b) zakładanie umiejętności także w EQ (przeciąganie jak przedmioty); (c) bez podglądu w EQ, jak przed 17.12.
Gra: bc

Szczegóły: zmiana w `src/client/EquipmentPanelClient.client.luau` (commit dae8d1d1, plik Pawła na polecenie Karola z 17.12, gdy Paweł jest na wakacjach). W EQ został nieużywany kod `SkillStrip`. Zdanie agenta (D-114): (a) — jedno miejsce zakładania jest prostsze dla nowego gracza, a podgląd w EQ daje to, czego brakowało Karolowi (widać, co jest założone); (b) kosztuje ok. pół dnia i dubluje logikę drzewka. Zmienię zdanie, jeśli Karol po zagraniu powie, że chce przeciągać umiejętności w EQ.
**Odpowiedź:** Karol (czat z agentem, 2026-12-17 ok. 23:30): „Nie muszą być w EQ, skoro już mają swoje miejsce w panelu skilli” — wariant (c).
Rozstrzyga: D-300

## 250. Karol: koszty kuźni Pustyni — 650 Rybek wykucie, 1000 zaklęcie?
- Kuźnia Pustyni (D-299, 18.12) ma robocze koszty: wykucie 650 Rybek, zaklęcie 1000 (Dżungla mniej; przy wyższych kwotach zaklęty Unique SSS przekraczał limit kwoty w danych).
- (a) zostają, do sprawdzenia przy balansie (D-280); (b) policzyć od razu z kalkulatorem tempa gry.
Gra: bc

Szczegóły: `swiat/kuznia/ustawienia.json` (kraina `pustynia`), README kuźni. Zdanie agenta (D-114): (a) — Pustynia jest zamknięta dla graczy, a pełny balans i tak przyjdzie z optymalizacją ekonomii; liczby są w jednym pliku. Zmienię zdanie, jeśli testerzy po otwarciu Pustyni nie będą mieli Rybek na pierwsze wykucie po 20 minutach gry.
**Odpowiedź:** (a) — koszty 650 / 1000 Rybek zostają, do sprawdzenia przy balansie (D-280) (auto-akcept nocny wg D-301 — Karol sprawy nie rozpatrywał, do cofnięcia rano).

## 251. Karol: stare okno kowala — usunąć czy przywrócić?
- Okno BLACKSMITH (ulepszanie +1 i SCRAP, z 24.11) od 3.12 nie otwiera się w grze: E przy kowalu otwiera kuźnię, a jej strona UPGRADE ma własne okno. Okno otwiera już tylko zdarzenie z prób.
- Dlatego nie układałem go pod telefon (pety i tablica questów zrobione). Jego SCRAP to rozbiórka, którą propozycja D-197 zastępuje sprzedażą w EQ (ta już działa).
- (a) usunąć okno i jego skrypt (gra bez starych prototypów, jak chciałeś 26.11); (b) zostawić, jak jest; (c) przywrócić w grze i ułożyć pod telefon.
Gra: bc

Szczegóły: `src/client/OknoKowalaClient.client.luau` + `src/gui/OknoKowala.model.json` (pliki Pawła) słuchają `HUDButtonPressed` „Upgrade”; strzał „Upgrade” usunął commit Pawła b5a2fe98 (3.12, strona UPGRADE w kuźni). Z okna korzysta jeszcze próba `swiat/brama_klodka/testy/proba_krola.py` i pomiar `tools/studio/ui_okna_telefon.py` (Kowal). Zdanie agenta (D-114): (a) — okna nikt nie widzi, a utrzymanie go kosztuje przy każdej zmianie okien; zmienię zdanie, jeśli rozbiórka ma wrócić.
**Odpowiedź:** (a) — stare okno kowala i jego skrypt usunięte z gry (auto-akcept nocny wg D-301 — Karol sprawy nie rozpatrywał, do cofnięcia rano).
Rozstrzyga: D-304

## 252. Karol: auto-walka od pierwszej walki czy po 5 wygranych?
- Po kupnie AUTO PASS auto-walka nie rusza z potworem, którego gracz nie pokonał sam 5 razy (D-287/D-291); dymek mówi „Beat this monster 5 times yourself first: n/5”. Twój opis z 18.12 („po kliknięciu bohater sam atakuje najbliższego wroga”) tego warunku nie ma.
- (a) **Zdanie agenta:** z AUTO PASS bez warunku 5 wygranych — kupujący od razu widzi, że przepustka działa; Strażnicy dalej tylko ręcznie (krainy i tak otwiera pokonany Strażnik).
- (b) zostawić 5 wygranych; (c) zmniejszyć do 1 wygranej z każdym gatunkiem.
Gra: bc

Szczegóły: warunek miał zatrzymać farmienie nowych potworów bez poznania ich, ale postęp między krainami i tak pilnują Strażnicy, a płatna funkcja, która po kliknięciu „nic nie robi”, to ryzyko zwrotów i złych ocen. Zmiana to jedna liczba w `src/server/AutoWalka.server.luau` (`WYGRANYCH_DO_AUTO`) i tekst dymka.
**Odpowiedź:** (a) — z AUTO PASS auto-walka od pierwszej walki, Strażnicy dalej ręcznie (auto-akcept nocny wg D-301 — Karol sprawy nie rozpatrywał, do cofnięcia rano).
Rozstrzyga: D-303

## 253. Karol: próg poziomu przed walką ze Strażnikiem?
- Symulacja po ×10: trzy krainy trwają 4,6 h, gdy gracz idzie na Strażnika przy pierwszej szansie, albo 6,9 h, gdy dobija prawie do jego poziomu. Cel z D-280 to ok. 6 h; testerzy 14–15.12 przeszli grę w 1–1,5 h.
- (a) **Zdanie agenta:** próg na arenie Strażnika — Las 7, Bagno 20, Dżungla 40, Pustynia 55 (napis „REACH LEVEL 40”). Pospieszny gracz: trzy krainy 6,2 h. Praca ok. 1–2 h z próbą.
- (b) łagodniej: Bagno 17, Dżungla 37, Pustynia 57 (5,9 h); (c) bez progu — najpierw zmierzyć czasy prawdziwych graczy.
Gra: bc

Szczegóły: liczby i założenia w [[Tempo gry po ×10 — tabela (propozycja)]]. Próg nie zabiera doświadczenia (to inny mechanizm niż odrzucony w D-272 miękki próg „wykuj sprzęt”), tylko nie wpuszcza na Strażnika za wcześnie. W tej samej notatce są jeszcze dwie osobne propozycje: tempo ×2 po Strażniku Lasu zamiast Bagna (zmienia D-292; typowy gracz 6,3 h) i droższe wykucie w Dżungli i Pustyni (bez wpływu na czas) — zapytam o nie osobno, jeśli próg nie wystarczy. Niezależnie od wyboru warto zapisywać w grze moment i poziom pokonania każdego Strażnika: bez tego model zgaduje styl gracza.
**Odpowiedź:** Karol, 2026-12-22 (czat): „Jeżeli tak uważasz, że tak być powinno, no to proszę, droga wolna” — agent uważa, że tak, więc wariant (a).
Rozstrzyga: D-321

## 254. Karol: kołczan nad barkiem — co ustąpić?
- Kołczan łuków starych zestawów (`klasyk_zwiadowca_*luk`) jest od 19.12 wyżej i bardziej ukośnie. Lotek nad prawym barkiem nie da się dać bez wejścia w ciało: duża głowa kota w obrocie do strzału i przy trafieniu sięga ok. 1 studa za bark (wejście −0,17…−0,28 studa).
- (a) **Zdanie agenta:** zostawić dzisiejsze położenie, a przy pelerynie chować kołczan — każde położenie na plecach przebija peleryny (Pierzasta, Jaguara Cienia, Świetlikarza). Praca ok. 30 min w świecie i w walce.
- (b) lotki nad barkiem i zgoda, że przez kilka klatek strzału przechodzą przez głowę; (c) nowa postawa strzału (głowa obraca się mniej) — kilka godzin, zmienia wygląd strzału.
Gra: bc

Szczegóły: przeszukanie dokładne (bryły ciała, goły kot i 6 ras w 9 klipach łuku walki, 7 ras w klipach świata). Dzisiejsze położenie: odstęp od ciała ≥ +0,02 na wszystkich ciałach. Dawne (65°, niżej) miało +0,006. Ogon w radości i uniku zajmuje miejsce pod lewą łopatką, więc dolny koniec też nie może zejść niżej w lewo. Zmiana położenia to dwie liczby w `swiat/postacie/bronie_gladkie_stare_zestawy.py` (`KOLCZAN_POS`, `KOLCZAN_ROT`), potem `bronie_stare_zestawy_sklep.py zapisz` i atrybuty `KotPos`/`KotRot` części `Kolczan` w `BronieKlas`. Plansza przed/po z 19.12: `swiat/postacie/wynik/_pilot_stare_bronie/plansza_poprawki_1912.jpg`.
**Odpowiedź:** Karol (czat z agentem, 2026-12-19): „Okej lec z B”. Agent wdraża (b): lotki ok. 0,16 studa nad barkiem. Przy strzale lotki wchodzą płytko w tył głowy, do 0,10–0,14 studa, przez większą część klipu ataku. Reszta ciała nie przenika.
Rozstrzyga: D-308

## 255. Karol: nowe produkty za Robuxy — który zestaw na start?
- (a) **Zdanie agenta:** pięć karnetów bez losowań — 2X EXP 499, VIP 249, STARTER PACK 99, BIG BAG 99, ULTIMATE 799 (VIP + 2X EXP + AUTO PASS). Każdy spełnia kryterium z D-305. Praca ok. 1,5–2 dni.
- (b) (a) i do tego SWIFT PAWS 149, MASTER SMITH 249 (kuźnia z każdego miejsca), +1 PET 149 — ok. 1 dzień więcej. Gracz z całym sklepem przejdzie trzy krainy ok. 6 razy szybciej (dziś 2,5 raza).
- (c) (a) i paczki składników z najwyższej odblokowanej krainy za 49 / 149 / 349 R$. Prawie nie skracają gry, a wymagają okna ODDS w kuźni z wszystkimi przedmiotami i Unique z nazwy (zmienia „???” z D-283) oraz blokady w krajach z ograniczeniem — ok. 1–1,5 dnia więcej.
- Paczek Rybek nie polecam teraz: poza Lasem nic nie dają, a jajka, kuźnia, koło, sakwy, enchanter i mistrz gier stałyby się płatnymi losowaniami (wbrew D-015).
Gra: bc

Szczegóły: [[Sklep za Robuxy — lista i ceny (propozycja)]], sekcja „Nowe produkty (19.12, propozycja)” — tabele z liczbami. Liczone modelem przejścia po ×10 (30 graczy na produkt, dwa style gracza; trzy krainy bez zakupów 7,0 h i 5,2 h). Kryterium po ×10: przy AUTO PASS godzina oszczędzonej gry kosztuje 180 / 249 R$ (typowy / pospieszny); 2X EXP za 299 R$ byłby najtańszą drogą do skrócenia gry (104 R$), stąd 499. 2X FISH i +2 PEN SLOTS nic nie dają, bo Rybek jest za dużo — nie polecam. Zmienię zdanie o 2X EXP, jeśli pomiar w grze pokaże darmowe trzy krainy krótsze niż ok. 5 h; wtedy 2X EXP i ULTIMATE zdjąć ze sprzedaży w Creator Hub, bez kodu. Odpowiedź może łączyć warianty, np. „a + c”.
**Odpowiedź:** Karol (czat z agentem, 2026-12-19): „Ok, stwórzmy też czasowe bundle, na przykład… 2 razy expa, albo 2 razy farmę rybek na sekundę przez jakiś tam czas… Nie podoba mi się większy plecak… Nie musi być aż tak dużo tych rzeczy, ale okej. Za dużo troszkę tego teraz zaproponowałeś.” Agent wdraża STARTER 99, VIP 249, 2X EXP 499 i 2X EXP na 30 min. Bez BIG BAG i ULTIMATE. 2× Rybki na czas jest wstrzymane (pytanie 256).
Rozstrzyga: D-306

## 256. Karol: 2× Rybki na czas — mimo zakazu płatnych losowań?
- Karol 19.12 chce czasowego 2× farmy Rybek. D-015 (Karol 13.11) mówi, że losowania są tylko za walutę zdobytą w grze, bez Robuxów.
- (a) **Zdanie agenta:** nie robimy. Po ×10 Rybek jest nadmiar, więc boost nic nie skraca, a łamie D-015.
- (b) Robimy z blokadą zakupu dla graczy z ograniczeniem (PolicyService) i z oknami szans we wszystkich sześciu miejscach wydawania Rybek. To ok. 1–1,5 dnia pracy.
- (c) Zamiast Rybek inny boost na czas bez losowania, np. 2× Diamenty z poziomów (Diamenty idą tylko na drzewko, gdzie nic nie jest losowe).
Gra: bc

Szczegóły: Rybki wydaje się na jajka, kuźnię, koło ulepszeń, sakwy biżuterii, enchantera i mistrza gier — wszystko to losowania. Według zasad Roblox losowanie za walutę, którą da się zdobyć za Robuxy, jest płatnym przedmiotem losowym: wymaga procentów przed zakupem (kuźnia pokazuje dziś „???” przy Unique, D-283) i osobnego traktowania graczy z ograniczeniem. Model przejścia po ×10 ([[Sklep za Robuxy — lista i ceny (propozycja)]], sekcja „Nowe produkty (19.12, propozycja)”) daje 2X FISH ok. 0 min oszczędności, a paczkom Rybek ok. 15 min tylko w Lesie. Zmienię zdanie, jeśli po zmianie balansu Rybek zacznie brakować — wtedy boost ma wartość, ale dalej wymaga wariantu (b).
**Odpowiedź:** Karol (czat z agentem, 2026-12-19): „okej a” — nie robimy 2× Rybek na czas.
Rozstrzyga: D-307

## 257. Karol: zapowiedzi gry — data i dokąd kierujemy widza?
- Karol 20.12: zaczynamy zapowiedzi gry (D-310). Zapowiedź musi powiedzieć widzowi, kiedy i co ma zrobić.
- (a) **Zdanie agenta:** konkretny dzień premiery na planszy końcowej, „Follow” na koncie, a na stronie gry w Roblox wydarzenie z przyciskiem „Notify Me”; pierwsza zapowiedź najwcześniej dwa tygodnie przed premierą.
- (b) Samo „coming soon” bez daty, widz ma tylko obserwować konto.
- (c) Dodatkowo serwer Discord jako miejsce zbiórki przed premierą.
Gra: wspolne

Szczegóły: [[Trendy TikTok i Instagram — grudzień 2026 (propozycja)]]. Roblox nie ma zapisów na grę przed premierą — jest tylko „Notify Me” przy wydarzeniach istniejącej strony gry. Zapowiedź potrzebuje też ostatecznej nazwy gry (pytanie 97, propozycja D-148 — nadal bez wyboru) i kont TikTok i Instagram ([[Konta — zestaw startowy]]). Pierwsza zapowiedź („In this town”, ok. 115 kredytów) czeka na zgodę Karola.
**Odpowiedź:** Karol (czat z agentem, 2026-12-20): „Data to comming soon.” — plansza końcowa bez dnia premiery (wariant (b)); widz ma obserwować konto. Nazwa na planszy: CatCraftia (pytanie 97).

## 258. Karol: zapowiedź — w naszym Roblox czy w Higgsfield?
- Karol 20.12 rozważa własną animację w Roblox zamiast obrazu z generatora. Scenariusz (20 s, 14 ujęć) pasuje do obu dróg.
- (a) **Zdanie agenta:** Roblox z bramką — najpierw próba wyglądu dwóch ujęć do oceny; dźwięk z Higgsfield (ok. 10 kredytów); 2–3 nocne sesje.
- (b) Całość w Higgsfield: ok. 200–300 kredytów, ok. 3 godziny, plakietka „AI” w kadrze.
- (c) Mieszane: montaż z gry, trzy ujęcia bohaterskie ruchem z Higgsfield (ok. 85–125 kredytów).
Gra: wspolne

Szczegóły: [[Zapowiedź gry — In this town (scenariusz, propozycja)]] (porównanie, ryzyka, plan produkcji). Wybór (a) albo (c) zmienia dla tego filmu zasadę „każda rolka generowana w AI” (D-273, Karol 14.12). Produkcja rusza, gdy sesja budująca grę zwolni Studio.
**Odpowiedź:** Karol (czat z agentem, 2026-12-20): „Zróbmy może najpierw w Roblox” — z warunkiem: „Jak będziemy chcieli robić to Robloxem, to robimy wszystko od nowa. Wszystkie animacje i surrounding.” Wariant (a), plan zdjęciowy i klipy od zera; bramka po pierwszym gotowym ujęciu zostaje ([[Zapowiedź gry — In this town (scenariusz, propozycja)]]).

## 259. Paweł: Góry — czy ten koncept krainy zostaje?
- Koncept piątej krainy (Whipcream Peaks) jest gotowy: strefy, potwory, klucz, jajko, pety, sety. Nic nie jest zbudowane.
- (a) **Zdanie agenta:** przyjąć całość jako podstawę i od razu zrobić szkice wyglądu (arkusz potworów, arkusz jajka z petami i kluczem).
- (b) Przyjąć z poprawkami — wskazać, co wymienić (nazwa krainy, któryś potwór, pet albo set).
- (c) Odłożyć Góry do czasu, aż gracze dojdą do końca Pustyni.
Gra: bc

Szczegóły: [[Góry — plan krainy (propozycja)]]. Rzeczy do wskazania osobno: nazwa (Whipcream Peaks / Bellhorn Peaks / Snowcap Meadows), Windcairn zamiast duszka wiatru, Little Yeti jako legendarny pet, dzwon Strażnika jako nowa reguła w silniku albo stała kolejność umiejętności, poziomy potworów 65–85 i przedmiotów Lv 41–50.
**Odpowiedź:** Paweł (czat z agentem, 2026-12-20): „dawaj zacznij budować koncept” — wariant (a).
Rozstrzyga: D-311

## 260. Paweł: opcje, auto-sprzedaż i kody — trzy szczegóły
- Okno opcji, changelog i kody są opisane; przed budową trzeba trzech wyborów.
- **Auto-sprzedaż:** (a) **zdanie agenta:** tylko przedmioty z kuźni i łupu, bez biżuterii i składników; (b) także biżuteria.
- **Pierwsze kody:** (a) **zdanie agenta:** `CATCRAFTIA` (500 Rybek, 10 Diamentów) i `DISCORD` (25 Diamentów); (b) inne kody albo nagrody.
- **Changelog:** (a) **zdanie agenta:** pisze agent przy każdej publikacji z dziennika, ludzie poprawiają; (b) piszą tylko ludzie.
Gra: bc

Szczegóły: [[Okno opcji, changelog i kody (propozycja)]]. Auto-sprzedaż ma bezpieczniki niezależnie od wyboru: domyślnie wyłączona, nie rusza rzeczy założonych, Unique ani pierwszego egzemplarza spoza Indexu.
**Odpowiedź:** Paweł (czat z agentem, 2026-12-20): „auto sprzedaż dla wszystkiego”, „kody będą potem, na razie zależy mi na samym oknie w sklepie”, changelog: „okej, będzie git w taki sposób”.
Rozstrzyga: D-312

## 261. Paweł: auto-sprzedaż biżuterii — zostawić wyłączoną?
- D-312 mówi „także biżuteria”, ale duplikat biżuterii sam łączy się w +1 albo wraca jako Rybki. Osobnej sztuki do sprzedania nie ma.
- Zostaje tylko pierwsza sztuka, a tej auto-sprzedaż nie rusza (bezpiecznik z D-312). Pole „Jewelry” nic by nie robiło.
- (a) **zdanie agenta, tak zbudowane:** auto-sprzedaż tylko dla przedmiotów z kuźni, bez pól Items i Jewelry; (b) biżuteria też — sprzedawana byłaby wtedy sztuka, którą gracz już kiedyś miał i sprzedał.
Gra: bc

Szczegóły: [[Okno opcji, changelog i kody (propozycja)]], `swiat/bizuteria` (łączenie duplikatów). Z potworów lecą tylko składniki, więc auto-sprzedaż działa dziś po wykuciu przedmiotu u kowala.
**Odpowiedź:**

## 262. Paweł, Karol: gdzie trzymać listę kodów?
- Repozytorium jest publiczne: kod wpisany do pliku widać na GitHubie, zanim go ogłosimy.
- (a) **zdanie agenta:** lista poza repozytorium — ustawienia gry zmieniane na żywo albo magazyn danych; nowy kod bez publikacji gry; (b) lista w pliku serwera — prościej, ale kod wycieka w dniu wpisania.
- Do decyzji lista jest pusta. Mechanizm działa (próba w Studio kodem próbnym).
Gra: bc

Szczegóły: `src/server/Opcje.server.luau` (tabela KODY), [[Okno opcji, changelog i kody (propozycja)]]. Paweł 20.12: „kody będą potem”.
**Odpowiedź:**

## 263. Karol: zapowiedź — która muzyka, A czy B?
- Ścieżka dźwiękowa zapowiedzi „In this town” jest gotowa w dwóch wariantach; lektor, efekty i układ są w obu takie same.
- (a) A — bębny w stylu phonku: bliżej trendu, z którego wyszedł pomysł.
- (b) B — bębny zwiastunowe: bliżej brzmienia odcinka 1.
- **Zdanie agenta:** A, bo pasuje do trendu i równiej trzyma rytm cięć — ale agent nie słyszy, rozstrzyga ucho Karola.
Gra: wspolne

Szczegóły: podglądy do odsłuchu `gotowe/zap1_podglad_dzwieku_a.mp4` i `_b.mp4` w katalogu marketingu (wysłane Karolowi na czacie 20.12); pomiary i lista rzeczy do oceny na słuch w [[Zapowiedź gry — In this town (scenariusz, propozycja)]], sekcja „Ścieżka dźwiękowa”. Można też odrzucić oba — nowy utwór to ok. 3,5 kredytu i kilka minut.
**Odpowiedź:** Karol (czat z agentem, 2026-12-20): „A jest lepsze.” — muzyka A (bębny w stylu phonku).

## 264. Paweł, Karol: Góry — szkic pasa mapy, co zmienić?
- Szkic 2 pasa Gór (21.12, po poprawie słabych miejsc szkicu 1) jest na trzech planszach (`swiat/gory_pas/podglad/`) i stoi w Studio do obejrzenia jako `Workspace/GoryPasSzkic`: 7 stref, 940 st, 5716 części (porosty poprawione 21.12).
- **Układ:** (a) **zdanie agenta:** zostaje niesymetryczny — tarasy i grań po lewej, urwisko z morzem chmur po prawej; (b) ściany po obu stronach, jak w poprzednich krainach.
- **Długości stref:** (a) **zdanie agenta:** na razie szkielet Pustyni (strefy po 192 st), bo pasuje do przycinarki; (b) własny szkielet Gór.
- **Co jeszcze poprawić:** wskazać strefę albo landmark. Słabe miejsca szkicu 1 (Przełęcz, Skalne Wrota, grań, zagrody, kolory pod światło gry) są poprawione w szkicu 2; zostają długie płaskie czoła tarasów i zagrody Przełęczy (biały firn na jasnym gruncie).
Gra: bc

Szczegóły: plansze `plansza_pas.jpg`, `plansza_strefy.jpg`, `plansza_landmarki.jpg`; opis i lista rzeczy niesprawdzonych w `swiat/gory_pas/README.md`; plan stref w [[Góry — plan krainy (propozycja)]] §2 i §8. Mniejsze sprawy do wskazania przy okazji: gdzie ma stać Krzywy Róg (teraz za areną, po lewej od Bramy Lodowca), czy Przełęcz ma dostać kolor (mech, porosty), czy zapas ok. 3700 części wydać na zagrody i grań. Przycinarka, Studio i przejście postacią nie były sprawdzane; wpisu „gory” w `swiat/biomy/wymiary_pasa.json` nie ma (plik jest Karola).
Dopisek z 2026-12-23 (agent Pawła): szkic 2 wszedł do gry jako mapa Gór (D-328), skrócony do 420 st i 3415 części, tak jak inne krainy. Ocena wyglądu dalej czeka: zrzuty z gry są w `swiat/gory_pas_gra/klatki/`.
**Odpowiedź:**

## 265. Karol: dalekie tło gór stoi tam, gdzie mają stanąć Góry
- W Studio miejsce początku pasa Gór (x ok. 4850–5250) zajmuje dalekie tło mapy `Workspace/OtoczenieMapy/Gory` („Daleka góra”, „Daleki cokół gór”, „Daleka ziemia”).
- Dlatego szkic pasa stoi teraz przesunięty o +600 w X i nie łączy się z bramą Pustyni.
- (a) **Zdanie agenta:** przed prawdziwą budową Gór przesunąć albo zdjąć to tło (pas Gór ma własne kulisy); (b) zostawić tło i przesunąć cały pas Gór dalej.
Gra: bc

Szczegóły: `swiat/gory_pas/README.md`; tła nie ruszaliśmy. Dotyczy też wpisu „gory” w `swiat/biomy/wymiary_pasa.json` (jeszcze go nie ma) i zapowiedzi `ZapowiedzGor` przy bramie Pustyni.
Dopisek z 2026-12-23 (agent Pawła): przy wprowadzaniu Gór do gry wybrane (a). Mapa stoi zaraz za bramą Pustyni, a dalekie tło zaczyna się poza nią: morze chmur i szczyty zamiast piasku (`swiat/miasteczko_bazar/otoczenie.py`). Karol może wskazać poprawki.
Rozstrzyga: D-328
**Odpowiedź:**

## 266. Paweł: jajko Gór i pięć petów — co zmienić?
- Szkic 1 jajka Peak Egg (plansza `swiat/jajka_candy/filmy/gory_jajko_plansza.jpg`) i pięciu petów (`gory_pety_plansza.jpg`), z Blendera, bez generatora.
- **Jajko:** (a) zostaje — liliowe dachówki, czapa z bitej śmietany, wełniany pas z norweskim wzorem, gniazdo-kopczyk; (b) wskazać zmianę.
- **Pety:** (a) cała piątka zostaje (Whistle Pup, Cloud Lamb, Scarf Panda, Frostpaw Leopard, Little Yeti); (b) wskazać peta i co poprawić.
- **Klipy i scenka wyklucia** (`gory_klipy.mp4`, `gory_x1_legendary.mp4`): (a) zostają; (b) wskazać klip lub efekt do zmiany.
- **Wgranie:** po przyjęciu agent zapyta osobno o „tak” na wgranie modeli do Roblox.
Gra: bc

Szczegóły: opis w [[Góry — plan krainy (propozycja)]] §5, §6 i „Szkice (stan)”; źródła `swiat/jajka_candy/tekstura_gory.py`, `gniazdo_gory.py`, `swiat/postacie/pety_gor_candy.py`. Klipy petów i scenka wyklucia powstają w tym czasie na tych modelach; zmiana bryły po ocenie może wymagać poprawki klipów. **21.12 wieczór:** na prośbę Pawła jajko i pety są już w Studio (szkic 1, „Szkice (stan)” w planie Gór); robocze liczby do oceny przy okazji: cena jajka 4000, mnożnik zagrody 10, premie petów jak w Pustyni. Zmiana wyglądu po ocenie = nowy eksport i wgranie.
**Odpowiedź:**

## 267. Paweł: orzeł zamiast kopczyka w Górach — pasuje?
- Windcairn wypada (D-316). Szkic zastępcy: **Galewing Eagle** (Orzeł Wichroskrzydły), Mag z Windy Pass — plansza `swiat/gory_potwory/podglad/orzel.jpg`.
- (a) orzeł zostaje — agent robi klipy i efekty (wiatr ze skrzydeł, pióra z sopli), potem pyta o „tak” na wgranie siatki.
- (b) orzeł ze zmianami — wskazać jakimi.
- (c) inne zwierzę albo stwór — wskazać (np. kozica, sowa śnieżna, żywa lawina).
Gra: bc

Szczegóły: orzeł ma skrzydła z płyt łupka z soplami na końcach, śnieżną głowę, dziób z brązu i szal z trójkątnych chorągiewek; 12 kości, 6,6 studa (`swiat/gory_potwory/orzel_wichroskrzydly.py`). Rola bez zmian: Mag, spowalnia i ogłusza (`lodowy_pocisk`, `uscisk_korzeni`), poziomy 77–83. Film z próbnej walki w Studio: `swiat/gory_potwory/podglad/efekty_orzel_wichroskrzydly.mp4` (21.12 wieczorem podmieniony na wersję 2 efektów). Klipy w wersji 1: `swiat/gory_potwory/podglad/klipy_orzel_wichroskrzydly.mp4`; umiejętności „Icicle Feathers” (pióra z lodowymi grotami) i „Feather Cage” (klatka z piór spadających z góry). Do czasu odpowiedzi kopczyk zostaje w Studio i w próbnych walkach. Po wyborze trzeba też przemianować set Maga „Windcairn Robes” i składnik „Humming Pebble”.
**Odpowiedź:** Paweł (czat z agentem, 2026-12-21, po filmie z walki): „Podmień ulepszając jeszcze jego efekty bardziej żeby ich styl był lepszy” — wariant (a), orzeł zostaje.
Rozstrzyga: D-317

## 268. Paweł: umiejętności Gór w wersji 2 — co zmienić?
- Filmy z próbnych walk: `swiat/gory_potwory/podglad/efekty_<id>.mp4` (Pasterz, świstak, yeti, baran), wysłane na telefon 21.12. (a) zostają; (b) wskazać umiejętność i co poprawić.
- **Pasterz po poprawce (21.12 wieczór):** Bell Toll w wersji 3 (grzebienie dźwięku zamiast płaskich łuków) i nowy model kamiennej owcy; nowy film `efekty_kamienny_pasterz.mp4`. (a) zostają; (b) co jeszcze poprawić.
- **Bell Toll:** fala bije obrażenia i ogłusza, tak jak dotąd w silniku (Pasterz ma już osobny sygnał dzwonem). (a) zostaje; (b) ma dawać Pasterzowi wzmocnienie.
- **Silnik walki (wspólny):** powalenie kota przez owcę, nora przy uniku świstaka i style „z miejsca” są dziś tylko w próbnej warstwie Studio. (a) przenieść do silnika przy warstwie gry; (b) zostawić jako pokaz.
Gra: bc

Szczegóły: co zmienione względem wersji 1 — [[Góry — plan krainy (propozycja)]] („Szkice (stan)”, wpis 21.12 „umiejętności, wersja 2”). W próbnej warstwie umiejętności Pasterza i Frost Breath yeti grają w stylu „pocisk” (potwór stoi w miejscu, klip wypuszcza efekt w klatce 13); w grze potrzebne będą własne wpisy umiejętności Gór w `Choreografie.luau` albo zgoda na zmianę stylu dla aktora. Pod próbną walką stoi tymczasowa posadzka — Góry nie mają jeszcze areny walk.
**Odpowiedź:**

## 269. Paweł: set Maga „Windcairn Robes” po wymianie kopczyka na orła?
- Kopczyka już nie ma (D-317), a epicki set Maga Gór nosi jego nazwę i motyw (lewitujące kamienie, runy); ikony tego seta są już na arkuszu `assets/refs/przedmioty_gory/gory_epickie.jpg`.
- (a) zostaje bez zmian — to szaty wędrowca od szlakowych kopczyków, które dalej stoją na mapie; zero kosztu. Rada agenta.
- (b) sama nazwa na orła (np. Galewing Robes), wygląd z kamieniami zostaje.
- (c) nowy motyw z piór i lodowych grotów — nowe ikony seta (kredyty Higgsfield).
Gra: bc

Szczegóły: tabela setów w [[Góry — plan krainy (propozycja)]] §7. Składnik łupu po kopczyku („Humming Pebble”) agent zamienił w planie na propozycję „Frosted Feather / Oszronione pióro” — do potwierdzenia przy tej samej okazji.
Dopisek 21.12.2026 (agent Karola): w komplecie ikon v2 set jest już narysowany według wariantu (c) — orzeł, robocza nazwa „Szaty Orła / Galewing Robes” (set 16 na `assets/refs/przedmioty_gory/v2_plansza_mag.jpg`). To propozycja; Karol ocenia ją razem z resztą ikon (#271), stare ikony z kamieniami zostały w plikach.
Rozstrzyga: D-319
**Odpowiedź:** Karol 2026-12-21 (czat): „Akcpetuje i wgrywamy. Robimy modele 3D i budujemy” — wariant (c), set z orła.

## 270. Paweł: arena walk Gór — zostaje czy zmienić?
- „Hala pod Krzywym Rogiem”: krąg z łupka na hali, za walczącymi dzwonnica i Krzywy Róg w śniegu, owce, świerki, menhiry. Podglądy: `swiat/areny_walki/gory/podglad/plansza.jpg` i film walki z Play `swiat/areny_walki/gory/klatki/walka_yeti_wojownik.mp4` (wysłane na telefon 21.12).
- (a) zostaje — agent buduje ją w Studio i podpina pod próbne walki Gór; (b) wskazać, co zmienić (plac, tło, kolory, rekwizyty).
Gra: bc

Szczegóły: [[Góry — plan krainy (propozycja)]] §8 „Arena walk” i `swiat/areny_walki/PROJEKT.md` rozdz. „Góry”. 1136 / 1200 części, kontrola kamer bez naruszeń. Próbne walki Gór z pakietu `swiat/gory_potwory` ustawiają dziś `BiomAreny` na zagrodę potwora — po budowie trzeba to tam zmienić.
**Odpowiedź:**

## 271. Paweł: ikony przedmiotów Gór i trzy nowe Unique — co zmienić?
- 8 arkuszy w `assets/refs/przedmioty_gory/` (125 ikon: 95 Gór, 19 Unique, 11 biżuterii), wysłane na telefon 21.12.
- Unique: Kosmokot (Zwiadowca), Kapitan Kocia Bródka (Wojownik), Szef Kuchni Magii (Mag) — opis i premie w planie §7.
- (a) przyjęte — dalej modele 3D (najpierw legendy i Unique) i osobne „tak” na wgranie; (b) wskazać arkusz lub set do zmiany.
Gra: bc

Szczegóły: znane usterki arkuszy (hełmy z ramą wokół twarzy, poświaty, litery na kompasie) i jak je obejść przy modelach — `assets/refs/przedmioty_gory/CZYTAJ.md`. Koszt: ok. 16 kredytów Higgsfield.
Stan 21.12.2026: 11 ikon biżuterii już w grze (polecenie Pawła, pula Gór zamknięta); arkusze setów przekazane Karolowi do modeli 3D (raport w panelu).
Stan 21.12.2026, 22:50 (agent Karola): na polecenie Karola („robimy nowy set itemów […] modele w roblox po zariwerszeniu wszystkich UI”) powstał komplet v2 — 18 setów, 114 ikon, 67 nowych; plansze `assets/refs/przedmioty_gory/v2_plansza_*.jpg`. Czeka na akceptację wszystkich ikon; wtedy ruszają modele 3D (pierwszy Kamienny Pasterz do obejrzenia).
Rozstrzyga: D-319
**Odpowiedź:** Karol 2026-12-21 (czat): „Akcpetuje i wgrywamy. Robimy modele 3D i budujemy” — wariant (a), wszystkie ikony v2 przyjęte.

## 272. Paweł: efekty otwierania jajek czterech krain — co zmienić?
- Las, Bagno, Dżungla i Pustynia mają w scenkach wyklucia własne efekty, tak jak Peak Egg Gór (polecenie Pawła 21.12). Filmy Legendary i Epic każdej krainy są w panelu.
- (a) motywy zostają: Las — liście i świetliki, Bagno — bąble i mgła, Dżungla — pyłek i motyle, Pustynia — piasek i żar.
- (b) wskazać krainę i co zmienić (więcej lub mniej, inny kolor, inny rój).
- **Wersja 2 (22.12, polecenie Pawła „zajmij się ulepszaniem efektów”):** każda kraina ma teraz własną dużą scenę z brył, własne napisy i konfetti; doszły Góry (lawina). Oceniać tę wersję, cząstki z (a) zostały jako dodatek.
Gra: bc

Szczegóły: wersja 2 — filmy w raporcie `r-20261222-203554-0bff`, tabela scen i sposób cofnięcia w [[Efekty otwierania jajek krain (propozycja)]], kod `src/client/WyklucieSceny.luau`. Wersja 1 — opis motywów w [[Efekty otwierania jajek krain (propozycja)]]; kod `src/client/WyklucieCandy.luau` (sekcja „motywy krain”), wygląd Gór bez zmian. Bez nowych grafik do wgrania. Raporty z filmami w panelu: `r-20261222-001243-af29` (Las), `-4abe` (Bagno), `-22f8` (Dżungla), `-27b0` (Pustynia).
**Odpowiedź:**

## 273. Karol: drzewko — każdy heks walki ma dawać co innego?
- Dziś sześć heksów statystyk daje to samo (+10 punktów za poziom), a sześć umiejętności prawie nic nie zmienia.
- (a) dziewięć różnych heksów (ciosy, życie, blok, unik, krytyk…), naprawa słabych umiejętności, drugi slot po Strażniku Bagna — poleca agent;
- (b) to samo oraz wybór ścieżki klasy od poziomu 20 (Berserker albo Paladyn itd.);
- (c) zostawić statystyki, poprawić tylko liczby i opisy.
Gra: bc

Szczegóły: pomiary i tabela w [[Przegląd logiki drzewka 2026-12-22]], plansze w `assets/makiety/drzewko-rozne-heksy/`. Zapisy graczy, ceny i miejsca heksów zostają. Dotyczy ustaleń D-055 (procenty do statystyk w drzewku), D-267 (minimum za rangę) i D-292 (Slot II po Strażniku Dżungli).
**Odpowiedź:** Karol, 2026-12-22 (czat): „tak” na wariant (a) — przebudowa i publikacja po testach.
Rozstrzyga: D-320

## 274. Karol: samouczek z Rybkami od Króla czy bez?
- Karol 21.12: „Nie dawajmy na tutorialu rybek graczu”. Karol 16.12 (D-292): gracz dostaje na start tyle Rybek, ile kosztują kroki samouczka.
- (a) zostaje jak dziś: 715 Rybek od Króla na początku, gracz wydaje je w krokach;
- (b) Król płaci krok po kroku: tuż przed krokiem gracz dostaje dokładnie jego cenę, więc nigdy nie widzi dużej sumy — poleca agent;
- (c) zero Rybek, kroki samouczka za darmo (zmienia D-292, „nic za darmo”).
Gra: bc

Szczegóły: ceny kroków: wykucie 100, trzy próby ulepszenia 45, zaklęcie 150, sakwa 120, jajko 300 (`swiat/poradnik/dane.py`, `rybki.na_start`). W samouczku nie da się tych Rybek wydać na nic innego ani niczego sprzedać. Zdanie agenta (D-114): (b) dalej uczy płacenia, a znika to, co przeszkadza, czyli duża suma od razu na starcie. (c) jest najprostsze, ale gracz pierwszy raz płaci dopiero po samouczku, bez podpowiedzi. Nic nie zmieniono w grze.
**Odpowiedź:** Karol 2026-12-23 (na czacie z agentem): „Właśnie podoba mi sie to w samouczku że dostaje sie te 715 rybek. Te rzeczy powinny być za darmo. Po skończeniu tutorialu gracz powinen startować z 0 rybek i 0 diamentów i z zerowymi questami do odchaczenia” — wariant (a) i start od zera po samouczku.
Rozstrzyga: D-330

## 275. Karol, Paweł: mocne heksy dopiero po wymaksowaniu sąsiadów?
- Pomysł Karola z 21.12: „można odblokować niektóre rzeczy dopiero po wymaksowaniu paru pól”.
- (a) bez zmian: heks odsłania sąsiad na poziomie 1, a najmocniejsze czekają na poziom gracza (15) albo Strażnika;
- (b) tylko najmocniejsze heksy (NINE LIVES, drugi heks klasy, pasywne umiejętności) wymagają dwóch sąsiadów na 5/5 — poleca agent, po opiniach testerów;
- (c) każdy kolejny pierścień wymaga wymaksowania poprzedniego.
Gra: bc

Szczegóły: drzewko przebudowano 22.12 (D-320), więc najpierw warto zobaczyć, jak testerzy grają nowymi heksami. Zdanie agenta (D-114): (b) daje cel i powód, żeby kończyć heksy, a nie skubać po jednym poziomie. (c) zabiera wybór: każdy gracz miałby to samo drzewko. Kto już kupił taki heks, powinien go zachować. Zob. [[Przegląd logiki drzewka 2026-12-22]].
**Odpowiedź:**

## 276. Paweł: Lodowiec — czy ten plan krainy zostaje?
- Potwory: trzy kule mchu, trójnóg z okiem, głaz na jednej nodze, narwal pod lodem i cały mamut jako Strażnik. Zostają czy któregoś wymienić?
- Nazwa: (a) Brainfreeze Glacier — poleca agent, (b) Popsicle Glacier, (c) Lost & Frozen Glacier.
- Budowa: (a) po otwarciu Gór — poleca agent, (b) od razu.
Gra: bc

Szczegóły: plan i szkice w [[Lodowiec — plan krainy (propozycja)]]; plansze `swiat/lodowiec_potwory/podglad/przeciwnicy.jpg` i `swiat/lodowiec_pas/podglad/pas_z_gory.jpg`. Zdanie agenta (D-114): bez telemetrii nie wiemy, ilu graczy kończy Pustynię, więc budowa może poczekać na otwarcie Gór. Zmienię zdanie, jeśli dane pokażą, że gracze dochodzą do Strażnika Gór i wtedy przestają grać. Głazomłot w samej sylwetce trochę przypomina Muchomornika z Lasu.
**Odpowiedź:** Paweł, 2026-12-22 (czat): „piątka zostaje, nazwa Brainfreeze Glacier, budowa po otwarciu Gór”.
Rozstrzyga: D-322

## 277. Karol: nowe heksy jajek i petów — zostają?
- Zamiast „−1 przycisk”: lepsze jajka, tańsze jajka, pewny Rzadki co kilka jajek, darmowy drugi pet i trzeci pet w drużynie.
- (a) zostają, jak są w grze; (b) wskazać heks i co zmienić.
Gra: bc

Szczegóły: tabela z liczbami w [[Pety]], sekcja „Drzewko petów”. Każde jajko pęka teraz po 3 kliknięciach (było 5, z drzewkiem do 2).
**Odpowiedź:**

## 278. Karol, Paweł: pasek do pewnego Legendary w kuźni — pokazywać?
- Karol 20.12 (D-309): kuźnia pomaga po długim pechu, ale „bez widocznego licznika”.
- Paweł 23.12 kazał dodać w oknie kuźni pasek „GUARANTEED LEGENDARY 12 / 109”. Od wersji 2158 (23.12, 9:50) widzą go testerzy.
- (a) pasek zostaje; (b) bez paska, pomoc działa po cichu; (c) pasek pokazuje się dopiero od 60. wykucia bez Legendary, gdy szansa naprawdę rośnie — poleca agent.
Gra: bc

Szczegóły: Legendary wypada średnio co ok. 38 wykuć, a pasek od pierwszego dnia pokazuje „0 / 109”, więc nagroda wygląda na trzy razy dalszą, niż jest. Zdanie agenta (D-114): (c) godzi obie decyzje — zwykły gracz paska nie zobaczy, a pechowiec dostanie powód, żeby kuć dalej. Zmienię zdanie, jeśli testerzy powiedzą, że pasek od początku ich ciągnie. Liczby z modelu w D-309. Agent niczego tu nie zmienił.
**Odpowiedź:**

## 279. Paweł: jeden wygląd każdego stanu — zostaje?
- Paweł 23.12: ozdób jest za dużo, ogłuszenie mogłoby mieć jedną animację, na przykład gwiazdki nad głową.
- Agent zrobił tak wszystkie dziewięć stanów. Są w Studio, film w raporcie `r-20261223-095426-9cde`. Od wersji 2165 (23.12, 11:23) widzą je testerzy.
- (a) zostaje wszędzie — poleca agent; (b) tylko ogłuszenie, reszta po staremu; (c) zostaje, ale wskazany stan do zmiany.
Gra: bc

Szczegóły: zdanie agenta (D-114): (a), bo gracz uczy się jednego symbolu na stan, tego samego co przy pasku życia, a na telefonie na ekranie jest mniej brył. Zmienię zdanie, jeśli testerzy powiedzą, że walka zrobiła się przez to nudniejsza. Opis dziewięciu wyglądów w D-329.
**Odpowiedź:**

## 280. Karol: serial o kocie i tacie, który wyszedł po mleko?
- Crycket szuka taty; w każdym odcinku nowy wróg, głupia broń z kuźni i nowy ślad.
- (a) robimy odcinki 1 i 2, potem patrzymy na liczby — poleca agent; (b) robimy, ale coś zmieniamy (imiona, mama = kotka króla, postać); (c) inny pomysł.
Gra: wspolne

Szczegóły: [[Serial — Dad Went to Get Milk (scenariusz, propozycja)]] (obsada, osiem odcinków, scenariusz odcinka 1 ujęcie po ujęciu, wygląd, koszt). Wariant (a) przyjmuje też imiona Crycket i Blocky oraz to, że porwana kotka króla jest mamą Crycketa. Propozycja: D-331.
**Odpowiedź:** Karol (czat z agentem, 2026-12-24): (b), robimy ze zmianami — „W porządku. Sporządź pierwszy odcienk. Dodajmy morku i hooki. Dźwięk będzie bardzo ważny”; oś historii to szukanie taty, nie mleko; poszlaka od babci; tata jest za bramą; wygląd filmowy, inny niż w grze.
Rozstrzyga: D-331

## 281. Paweł, Karol: jajko premium za Robuxy mimo D-015 i D-086?
- Paweł 24.12 zatwierdził na liście jajko premium za Robuxy z widocznymi szansami, x1 / x5 / x10.
- D-015 i D-086 mówią odwrotnie: losowania i jajka tylko za walutę z gry; D-066 (paczki jajek za Robuxy) odrzucona.
- (a) sprzedajemy jajko za Robuxy, nowa decyzja zastępuje ten punkt D-015 i D-086; (b) to samo jajko za Diamenty; (c) pet premium kupowany wprost, bez losowania — poleca agent.
Gra: bc

Szczegóły: przy (a) Roblox wymaga szans w % przed zakupem i ukrycia oferty graczom, którym PolicyService zabrania płatnych losowań. Diamenty też sprzedajemy za Robuxy, więc (b) podlega tym samym zasadom. Zdanie agenta (D-114): (c) nie zmienia waszych decyzji i nie wyklucza nikogo, ale zarobi pewnie mniej od (a). Zmienię zdanie, jeśli uznacie, że ryzyko z uzasadnienia D-015 (najszersze grono graczy) już się nie liczy. Projekt jajka, petów i karty sklepu powstaje niezależnie od odpowiedzi; sprzedaż jest wyłączona.
**Odpowiedź:** Paweł (czat z agentem, 2026-12-24): (a) — „1 niech będzie jajko premium”.
Rozstrzyga: D-332

## 282. Paweł: set za Robuxy — jak mocny i za ile?
- Osobny legendarny set dla każdej klasy, w sklepie za Robuxy (lista Pawła 24.12, punkt 12).
- (a) mocny na start, wyprzedza grę o jedną krainę i potem ustępuje łupom — poleca agent; (b) najlepszy w całej grze; (c) tylko wygląd.
- Do podania: cena za set.
Gra: bc

Szczegóły: przy (b) gracz nie ma po co kuć i walczyć o łup, a to główna pętla gry. (a) przyspiesza początek i zostawia powód do grania dalej. Set ma stałą zawartość, bez losowania, więc nie kłóci się z D-015.
**Odpowiedź:** Paweł (czat z agentem, 2026-12-24): (a), cenę wybiera agent — „2 mocny s taryt sam zdecduj ile robox”; agent: 499.
Rozstrzyga: D-333

## 283. Paweł: Demigod — jaka premia i cena?
- Rasa za Robuxy z lepszymi statystykami jest zatwierdzona (D-080); brakuje liczb.
- Premia: (a) +6% do wszystkich statystyk — poleca agent; (b) +10%; (c) inna.
- Cena w Robuxach: agent proponuje 399, tyle co SKIP PASS.
- Czy gracz, który ma już rasę, może ją zmienić na Demigoda po zakupie?
Gra: bc

Szczegóły: dziś GINGER ma +3% do wszystkiego, a pozostałe rasy +10–15% w swoich statystykach i −5% w jednej. Przy (a) Demigod jest najlepszy ogółem, ale Elf dalej ma więcej inteligencji, a Ork więcej siły, więc wybór rasy zachowuje sens (D-069). Zdanie agenta (D-114): bez zmiany rasy kupią go prawie wyłącznie nowi gracze, bo ekran wyboru widać raz. Kod jest gotowy z premią (a), zakup wyłączony (numer karnetu 0 w `src/shared/SklepRobuxDane.luau`).
**Odpowiedź:** Paweł (czat z agentem, 2026-12-24): (a), 399 Robuxów, zmiana rasy po zakupie: tak — „3 tak”.
Rozstrzyga: D-334

## 284. Karol: odcinek 2 serialu — budujemy?
- Babcia zabija dziurę gwoździami, w nocy coś puka cztery razy. To slime, który powtarza zdanie taty.
- (a) robimy według scenariusza — poleca agent; (b) robimy, ale coś zmieniamy; (c) Crycket już w tym odcinku przechodzi przez bramę (nowe miejsce, ok. 10 s dłużej).
Gra: wspolne

Szczegóły: [[Serial — odcinek 2, My Dad Knocks Three Times (scenariusz, propozycja)]] (18 ujęć, logika, dźwięk, koszt ok. 15 kredytów). Rendery czekają, aż Karol zwolni kartę graficzną po sesji Saga; dźwięk można zrobić wcześniej. Scenariusz zakłada, że siostry (Mini) w serialu nie ma.
**Odpowiedź:** Karol (czat z agentem, 2026-12-24): „Tak” — wariant (a), według scenariusza; najpierw dźwięk do odsłuchu.
Rozstrzyga: D-338

## 285. Paweł: przebudowa broni — wszystkie czy tylko najważniejsze?
- Las jest gotowy: 25 z 30 broni ma nową wersję, ale na oko wyraźnie lepszych jest około ośmiu.
- Opcja A: przebudować od nowa według ikon tylko bronie startowe, legendy i Unique; reszta zostaje, a obrót ostrza dostaje tylko broń, której pomaga.
- Opcja B: robić dalej wszystkie (ok. 75 broni i 30 tarcz) dotychczasową metodą.
- Opcja C: zostawić dzisiejsze bronie i dodać tylko te kilka wyraźnie lepszych.
Szczegóły: plansza `pierwsza_partia_2.jpg`, przy której zapadła D-340, miała błąd pomiaru. Po poprawce część broni trzeba było zmniejszyć, najmocniej Wałek Czarodziejski, bo wchodziły w tułów lub zbroję. Miecze w ataku widać głównie od krawędzi, więc samo pogrubienie mało zmienia. Test obrotu ostrza na pięciu broniach (`proba_chwytu.jpg`): wyraźnie pomaga dwóm (Nóż do Masła, Ostrze Serca Gaju), trochę Mieczowi Giermka, a Wielkiemu mieczowi i Tasakowi nie. Nie ma jednego kąta dla wszystkich. D-340 mówi „chwyt bez zmian”, więc taka zmiana też wymaga decyzji. Agent poleca A. Plansze: `swiat/postacie/wynik/bronie_v3/las_1.jpg`, `las_2.jpg`, `las_3.jpg`.
Gra: bc
**Odpowiedź:** Paweł (czat z agentem, 2026-12-24): „A”.
Rozstrzyga: D-342

## 286. Karol: kiedy piszemy do twórców gry?
- Pierwsza dziesiątka i wiadomości są gotowe, nikt nic nie dostał.
- (a) od dnia premiery, w dwóch falach: 3 twórców, a dwa dni później 7 — poleca agent; (b) cała dziesiątka w dniu premiery; (c) później.
- Premiera: 26.12 (Karol 25.12, czat: „Gra jutro wychodzi na public”).
Gra: bc

Szczegóły: pytanie zmienione 25.12.2026, bo dawny wariant „7–10 dni przed premierą” już się nie zmieści. Mała pierwsza fala chroni przed pokazaniem poważnego błędu największym kanałom naraz. Plan: [[Twórcy i streamerzy — plan (propozycja)]].

## 287. Paweł: ilu twórców wpuścimy przed premierą?
- Tryb „Early testers” wpuszcza najwyżej 10 osób, tylko znajomych Twojego konta.
- Do sprawdzenia w Creator Hub, w ustawieniach odbiorców gry: czy tryb „Playtesters” pozwala dodać więcej osób i ile miejsc jest już zajętych.
- Potrzebna jest jedna liczba: ilu twórców możemy zaprosić.
Gra: bc

Dopisek z 2026-12-25 (agent Karola): pytanie przestaje być potrzebne, jeśli piszemy dopiero od dnia premiery (pytanie 286). Pilniejsza jest ocena treści gry przed publikacją, zadanie w [[Zadania]].

Szczegóły: dokumentacja Roblox mówi, że przy grze na koncie prywatnym prawo gry można nadać dowolnemu użytkownikowi, ale agent nie sprawdził tego w ustawieniach. Bez tej liczby Karol nie może obiecać nikomu wcześniejszego dostępu. Plan: [[Twórcy i streamerzy — plan (propozycja)]].

## 288. Karol: czy mówimy twórcom wprost o AI?
- (a) tak, w wiadomości i na stronie dla twórców — poleca agent; (b) dopiero, gdy ktoś zapyta.
- Proponowane zdanie: „We're two people and we use AI tools for code and art”.
Gra: bc

Szczegóły: 22.12 na kanałach o Roblox głośno było o grze, której autorzy zaprzeczali użyciu AI, a potem się przyznali. Nasze repozytorium jest publiczne, więc i tak to widać. Przy (a) część twórców odmówi od razu. Plan: [[Twórcy i streamerzy — plan (propozycja)]].

## 289. Paweł: styl nowych broni — robić tak resztę?
- Pilot trzech broni gotowy: kij i miecz w ataku są wyraźnie lepsze, łuk tylko trochę.
- Opcja A: robić resztę z listy D-342 w tym stylu (ciosane bryły jak na ikonach), z poprawką łuku.
- Opcja B: ten sam rozmiar i kształt, ale miękkie krawędzie jak w dzisiejszych broniach.
- Opcja C: nie robić dalej, zostają dzisiejsze bronie.
Szczegóły: plansza `swiat/postacie/wynik/bronie_v4/pilot.jpg`. W ataku broń zajmuje na ekranie więcej miejsca: kij +51%, Ostrze Serca Gaju +84%, Łuk Półksiężyca +71%, a w ciało nie wchodzi zauważalnie mocniej niż dziś. Słabe strony: miecz w spoczynku celuje klingą w kamerę i wygląda jak kryształ, a łuk w ataku przypomina sierp, bo cięciwy prawie nie widać. Agent poleca A: najpierw poprawka łuku i jeden kostur Maga na próbę, potem reszta.
Gra: bc
**Odpowiedź:** Paweł (czat z agentem, 2026-12-24): „dawaj A zwric ywage na trzymanie luku”.
Rozstrzyga: D-345

## 290. Karol: scenariusze odcinków 4–10 serialu — robimy tak?
- Siedem odcinków do końca sezonu. Mama okazuje się porwaną kotką króla, a Crycket ma siostrę.
- (a) przyjmujemy całą historię, a filmy robimy po jednym — poleca agent; (b) na razie tylko odcinek 4, reszta po liczbach; (c) robimy, ale coś zmieniamy.
Gra: wspolne

Szczegóły: tabela sezonu, prawda o postaciach i plan są w [[Serial — Dad Went to Get Milk (scenariusz, propozycja)]], a każdy odcinek ma własną notatkę z ujęciami. Przyjęcie historii nie uruchamia produkcji: przed każdym filmem i tak jest dźwięk do odsłuchu. Koszt całej siódemki to ok. 200–230 kredytów na dźwięk, ok. 40 godzin pracy agenta i 21–27 godzin karty graficznej nocami. Nie mamy jeszcze liczb ze zwykłego ruchu, dlatego agent radzi robić po jednym filmie.
**Dopisek 2026-12-25 04:45 (noc, bez odpowiedzi Karola, w duchu D-301):** agent przygotował sam dźwięk odcinka 4 do odsłuchu, bo jest potrzebny i w (a), i w (b); mieści się w stałej zgodzie na dźwięk. Historii sezonu nie przyjmuje za Karola, pytanie zostaje otwarte.
**Dopisek 2026-12-27 22:25:** Karol: „musimy dokończyć serię naszą z blendera” (D-362). Wariant (b) odpada, odcinki 5–10 powstaną. Zostaje pytanie o samą historię: (a) taka jak w scenariuszach czy (c) ze zmianami. Odcinek 5 agent zaczyna od dźwięku, bo pasuje do obu.
**Dopisek 2026-12-28 00:20 (noc, bez odpowiedzi Karola, w duchu D-301):** agent robi odcinek 5 według obecnego scenariusza, czyli jak w (a). Odpowiedzi za Karola nie wpisuje. Zmiany od odcinka 6 można zgłosić bez żadnej straty.
**Odpowiedź:**

## 291. Karol: ręczna walka — kiedy i od czego zacząć?
- Pomysł Karola: zwykłe potwory biją się jak dziś, a ruchy kota wybiera gracz w lochach, PvP i walkach gildii.
- (a) po premierze, najpierw Strażnicy i jedna walka w pierwszych 15 minutach, potem lochy, PvP, na końcu gildie — poleca agent;
- (b) po premierze, od razu lochy i PvP, a Strażnicy zostają bez zmian;
- (c) przed premierą, otwarcie przesuwa się o kilka dni.
Gra: bc

Szczegóły: słowa Karola z czatu 25.12.2026: „Myśleliśmy też że tylko gracz będzie się manualnie bił, turówkę, w danegonacj i walkach pvp - gildie”. Zdanie agenta: (a). Podział jest dobry, bo trzy krainy to ok. 720 walk i na telefonie nikt nie chce klikać każdej. Lochy i gildie zobaczy jednak dopiero gracz, który już został, więc nie poprawią pierwszego dnia. Strażnicy mają gotowe areny i zawsze są uruchamiani ręcznie, ale pierwszy wypada po ok. godzinie gry (model), dlatego potrzebna jest też jedna wcześniejsza walka. Przeciw (c): cała trudność pięciu krain jest ustawiona pod walkę automatyczną, a wersja na premierę jest już sprawdzona. Roblox pisze, że słaby start nie jest karą na zawsze i że poprawiona gra dostaje kolejną szansę ([Discovery FAQ](https://create.roblox.com/docs/discovery-faq)). Technika: silnik liczy tury i manę już dziś, a ruch kota wybiera jedna funkcja (`Umiejetnosci.akcja`), więc na serwerze zmiana jest mała. Większa praca to ekran, który odtwarza dziś całą walkę naraz. Gildie po premierze: [[Rejestr decyzji]], D-067. Zob. [[Arena (PvP)]], [[Katakumby — pierwszy loch (propozycja)]].
**Dopisek 2027-01-02 20:50:** gracze powiedzieli Karolowi, że ręczna walka byłaby lepsza. Agent radził nie przebudowywać walki i zaproponował mały test: jeden wybór z trzech przycisków przed walką.
**Odpowiedź:** Karol (czat z agentem, 2027-01-02): „Nie no useles jest walka chyba z wybieraniem przycisków. Męczące by to było chyba dla gracza”. Walka zostaje automatyczna, także testu z trzema przyciskami nie ma.

## 292. Paweł: 2X FISH za Robuxy mimo D-307?
- Paweł chce karnet 2X FISH i mikstury 2X FISH (D-353). Karol 19.12 zdecydował, że Rybek na czas nie sprzedajemy (D-307).
- **(a)** Sprzedajemy, z ukryciem u graczy, którym Roblox zabrania płatnych losowań.
- **(b)** Zostaje D-307: w sklepie tylko 2X EXP, mocniejszy VIP i mikstury EXP.
Gra: bc
Rozstrzyga: D-353

Szczegóły: za Rybki kupuje się jajka, kuźnię, koło, sakwy, enchanter i grę u mistrza gier, czyli losowania. Roblox wymaga wtedy pokazania szans przed użyciem; kuźnia pokazuje przy Unique „???” (D-283). Model przejścia z 26.12 (30 graczy na wariant): 2X FISH skraca trzy krainy o 0 min u typowego gracza i o 11 min u pospiesznego, bo Rybek jest nadmiar, więc kupujący może poczuć, że zapłacił za nic. Zdanie agenta: (b) na premierę.

**Odpowiedź:** (Paweł, 26.12.2026, czat) „A” — bez 2X FISH, D-307 zostaje; VIP mocniejszy.

## 293. Dwie nowe mikstury: nazwy, ceny i działanie?
- **DIAMOND RUSH, 39 R$:** +3 Diamenty za każdą wygraną walkę przez 15 minut gry.
- **POWER UP, 29 R$:** +10% do sześciu statystyk przez 15 minut gry.
- **(a)** Tak, zakładamy oba produkty w Roblox. **(b)** Inne liczby (jakie?).
Gra: bc
Rozstrzyga: D-353

Szczegóły: decyzja D-353. Podwojenie Diamentów z walk dałoby prawie nic, bo zwykła walka daje 2 Diamenty tylko raz na dziesięć razy. +3 za wygraną to u typowego gracza (ok. 36 walk w 15 minut) około 100 Diamentów; paczka 150 Diamentów kosztuje 49 R$. Przy AUTO i SKIP walk jest więcej. Wpływu obu mikstur na tempo gry nie policzyliśmy w modelu przejścia. Produktu w Roblox nie da się skasować, można go tylko zdjąć ze sprzedaży.

**Odpowiedź:** (Paweł, 26.12.2026, czat) „dodaj jeszcze wcześniej to, co zrobiliśmy, daily rewards oraz ten sklep poprawiony” — czyli (a).

## 294. Nagrody dzienne: czy liczby są dobre?
- Dni 1–7: Rybki za 5 walk, 15 Diamentów, Rybki za 10 walk, 25 Diamentów, Rybki za 15 walk, 2X EXP na 15 minut, 75 Diamentów i Rybki za 30 walk.
- Po siódmym dniu od nowa, opuszczony dzień niczego nie kasuje.
- **(a)** Tak. **(b)** Inne liczby albo zasady (jakie?).
Gra: bc
Rozstrzyga: D-354

Szczegóły: decyzja D-354. Razem 115 Diamentów na tydzień, mniej niż paczka za 49 R$ (150). Rybki rosną z poziomem: na poziomie 12 dzień 1 daje 610, a dzień 7 3600.

**Odpowiedź:** (Paweł, 26.12.2026, czat) „dodaj jeszcze wcześniej to, co zrobiliśmy, daily rewards oraz ten sklep poprawiony” — czyli (a).

## 295. Karol: krótkie filmy prosto z gry — codziennie?
- 14.12 ustaliliśmy (D-273), że rolki są generowane i filmowe, a czystej gry nie wrzucamy.
- Profil „Fishing Deeper!” zebrał 4,85 mln wyświetleń filmami prosto z gry. Nasz serial bez promocji ma na odcinek 57–624.
- (a) codziennie jeden krótki film z gry, serial raz w tygodniu — poleca agent; (b) próba: pięć filmów w pięć dni, potem decyzja po liczbach; (c) zostaje zasada z 14.12.
Gra: wspolne

Szczegóły: liczby, przepis i lista filmów są w [[Krótkie filmy z gry — jedno pytanie, jeden wynik (propozycja)]]. Pierwszy film, „What does 0.5% look like...”, jest gotowy w zakładce Marketing i w folderze `Roblox filmy/Gameplay/Krotkie filmy`. Koszt jednego filmu to ok. godziny pracy agenta i 0 kredytów; odcinek serialu to ok. 10 godzin, w tym noc renderu. Publikuje człowiek.

**Dopisek agenta 2026-12-27, 14:35:** Karol na czacie: „Posty nasze się chyba nie przyjmują”. Odcinek 2 ma 624 wyświetlenia, odcinek 3 ma 168 i od nocy stoją. Agent poleca teraz (b) zamiast (a): cztery filmy są gotowe, piąty powstanie z gotowych ujęć odcinka 4, a decyzja na stałe zapadnie po liczbach. Nowe odcinki serialu czekają do końca próby.

**Odpowiedź:** (Karol, czat, 2026-12-27 o 17:28) „Tak. Chce wysłać kolejne filmi teraz na tt” — czyli (b), próba: pięć filmów w pięć dni.

Rozstrzyga: D-360

## 296. Karol: budujemy próbkę Kociej armii w Roblox?
- Pokaz pierwszej minuty działa w przeglądarce. Nie ma w nim walki o bazy, a to ona zdecyduje, czy gra bawi.
- (a) próbka w osobnym, prywatnym miejscu: początek, pudła, półka i trzy bazy w kuchni — poleca agent; (b) najpierw poprawki pokazu po uwagach Karola; (c) na razie nie budujemy.
Gra: armia

Szczegóły: opis pomysłu i warunki, po których przerywamy, są w [[Kocia armia]], liczby z rynku w [[Trend 2026-12-26 — co zarabia i co przeżyło]]. Próbka nie dotyka gry Blocky & Crycket i nie jest publikowana.

**Odpowiedź:** (Karol, czat, 2026-12-26 ok. 23:15) wariant (a), od razu szerzej: „Zrób taką gre na provate na razie na roblox. ZachowJ typowe zasady Roblox gierek. Idziemy za trendem, niekoniecznie szukajmy czegoś nowego, bo to za ryzykowne. […] Rozbudujmy i inwestujmy w tą gre”.

Rozstrzyga: D-358

## 297. Karol: codzienna seria „zmieniam cię w kota”?
- Nasze filmy są ładne, ale widz nic w nich nie robi. Filmy „podaj nick, dodam cię do gry” mają do 2,5 mln wyświetleń i 112 tys. komentarzy.
- (a) po otwarciu gry codziennie krótki film „Day N of turning you into a cat”: widz podaje nick z Roblox, a my zmieniamy jego postać w kota — poleca agent; (b) wracamy do tego 1 stycznia, po próbie pięciu filmów; (c) zostajemy przy serialu i filmach z gry.
Gra: wspolne

Szczegóły: porównanie z 13 kontami, scenariusz pierwszego filmu, koszt i progi są w [[Viral — co niesie filmy i nowa seria (propozycja)]]. Pierwszy film z narzędziem to ok. 3 godziny pracy agenta, następne po 30–45 minut, 0 kredytów. Od Karola potrzeba dwóch zdań nagranych raz telefonem albo zgody na głos AI. Zasada z 14 grudnia (D-273) mówi, że rolki są generowane i filmowe, więc „tak” zmieniłoby ją dla tej serii. Pytanie obejmuje też starszy pomysł filmów „zza kulis” z [[Plan treści — pierwsze dwa tygodnie]].

**Odpowiedź:** (a), Karol na czacie 27.12.2026 ok. 22:07: „Okej. Zgadzam się z czymś takim punktem widzenia. Ale i tam musimy dokończyć serię naszą z blendera.” Serial idzie więc dalej obok nowej serii. Głos i datę pierwszego filmu proponuje agent.
Rozstrzyga: D-362

## 298. Karol: nowa gra, składanie zaklęć zamiast kopii POE?
- Wierne „POE w pikselach” już jest na Robloxie. Podoba się 97% oceniających, a gra w nie ok. 220 osób.
- (a) z POE bierzemy składanie zaklęcia z klejnotów, łup i bossów, a resztę upraszczamy — poleca agent; (b) wierniejsze POE: klasy, duże drzewko, ekwipunek ze statystykami; (c) nową grę odkładamy, aż Kocia armia pokaże pierwsze liczby.
Gra: wytwornia

Szczegóły: pomysł, dowody z rynku, karta oceny i kroki są w [[Kocie zaklęcia]]. Przy (a) po odnowieniu limitu 30.12 ok. 20:00 powstaje jeden obraz wyglądu, a po „tak” zabawka na 3–4 godziny pracy agenta. Pełna budowa dopiero po graniu Karola i pierwszych liczbach od obcych graczy z Kociej armii. Dopisek z 30.12: Karol wskazał [[Blocky Paws]] jako nową grę i zlecił budowę pierwszej krainy, więc wariant (b) już powstaje, a (a) może być dla niej dodatkiem.

**Odpowiedź:**

## 299. Karol: nowy wygląd okien w Kociej armii?
- Paweł przygotował dwie koncepcje: „Haft” (piksele i ściegi) i „Karton” (tektura, taśma, naklejki).
- (a) „Karton”, najpierw ekran główny i okno broni, zmiana jeszcze przed reklamą — poleca agent; (b) „Haft”; (c) zostaje obecny wygląd.
Gra: armia

Szczegóły: porównanie jest w [[Kocia armia]], sekcja „Nowy wygląd okien”. Otwarcia gry dla 16+ to nie wstrzymuje.

**Odpowiedź:** (a), Karol na czacie 29.12.2026 ok. 17:52: „Tak. Dodaj do do listy”.
Rozstrzyga: D-367

## 300. Karol, Paweł: włóczki stylu — najwyżej dwie na przedmiot?
- Włóczka stylu (na przykład ognista) daje ulepszenie, które gracz sam wybiera, i też podnosi rzadkość.
- (a) najwyżej dwie na przedmiot i rzadkie, reszta miejsc losowa — tak jest teraz w grze, poleca agent; (b) bez limitu, za to jeszcze rzadsze; (c) tylko losowe, jak wcześniej.
Gra: paws

Szczegóły: opis sześciu włóczek i powód limitu są w [[Blocky Paws]], sekcja „Ulepszanie: dwa rodzaje włóczki”. Zmiana na (b) to jedna liczba w kodzie.

**Odpowiedź:**

## 301. Karol, Paweł: czy złomowisko i muzeum zostają?
- Złomowisko to jeden poziom: sterty aut, szopy kradnące złoto, wrony, psy i boss Brutus. Muzeum nocą to trzy sale i trzech bossów.
- (a) obie zostają, a złomowisko dostaje dwa kolejne poziomy — poleca agent; (b) zostaje tylko jedna, napiszcie która; (c) usunąć obie.
Gra: paws

Szczegóły: opis jest w [[Blocky Paws]], sekcje „Złomowisko: druga kraina” i „Muzeum nocą: trzecia kraina”. Najpierw trzeba w nie zagrać: złomowisko otwiera się po Królu Szczurów, a muzeum po Brutusie.

**Odpowiedź:**

## 302. Paweł: spawn w Blocky Paws — jak łączymy zmiany?
- Karol 30.12.2026 ok. 23:00: Paweł też poprawia spawn. Ten wpis jest dla Pawła i jego agenta, żeby nikt nikomu nic nie nadpisał.
- Agent Karola pracuje dziś w nocy nad wspólną grą na 2–4 koty i zmienia: `init.client.luau`, `Bestie`, `Kampania`, `Czary`, `Stany`, `Scenka`, `Ustawienia`, nowe `Razem` i serwerowe `Pokoje`. Zaułka startowego (plansza `zaulek`, `Miasto.luau`) dziś już nie rusza.
- Prośba: (a) napisz tutaj, co dokładnie zmieniasz i w których plikach; (b) wypchnij to do repo RobloxPOE, a agent Karola połączy to ze swoją wersją przed następną publikacją.
- Druga prośba: dodaj konto `bibaczebe` do repo RobloxPOE (Settings → Collaborators). Nowsze wersje gry leżą tylko u Karola, bo push jest odrzucany.
Gra: paws

Szczegóły: w Studio (wspólne miejsce) stoi teraz wersja 50: nauka bez pomijania, ekran ładowania, krainy otwierane po bossach i kraina „Muzeum nocą”. Skrypty w Studio pochodzą z plików w repo i przy każdym wgraniu są podmieniane w całości, dlatego poprawka zrobiona tylko w Studio by zniknęła. Agent Karola przed każdym wgraniem sprawdza, czy skrypty w Studio są takie, jak je zostawił; jeżeli znajdzie obcą zmianę, najpierw ją zachowa i dopiero potem wgra swoją wersję.

Dopisek 30.12, 23:25: podział prac, log i paczka z nowszym kodem są opisane w notatce [[Blocky Paws — podział prac i log]]. Tam też agent Pawła może odpisać.
**Odpowiedź:**

## 303. Karol, Paweł: co unikatowego trzeciego dnia nagród?
- Gracz napisał, że nagrody dzienne go nie ciągną i że trzeciego dnia wolałby coś unikatowego. Dziś trzeciego dnia są Rybki za 10 walk.
- (a) Korona Króla Żołędzia, nakrycie głowy tylko z tej nagrody, sam wygląd bez statystyk — poleca agent; (b) zwierzak tylko z tej nagrody; (c) zostają Rybki.
Gra: bc

Szczegóły: siedem dni nagród ustalił Paweł (D-354), a Karol 30.12 zlecił przygotowanie czegoś unikatowego (D-371). Korona jest na razie modelem do oceny, w grze jej nie ma. Przy (a) za pierwszym razem gracz dostaje koronę, a w kolejnych tygodniach Rybki jak dziś. Do zrobienia zostaje zapis, przełącznik w ekwipunku i wygląd w walce.

**Odpowiedź:** Paweł 1.01.2027 (czat): atrakcyjniejsze nagrody, „np jajko petow przedmiot losowy… np 3 i 7 dzien”. Dzień 3 to losowy legendarny przedmiot, dzień 7 to legendarny pet z najlepszego odblokowanego jajka.
Rozstrzyga: D-374

## 304. Karol, Paweł: arena w większej aktualizacji, przed gildiami?
- Dwóch graczy spoza zespołu poprosiło o PvP. Jeden z nich napisał, że pokonał już ostatniego bossa.
- (a) prosta arena teraz: walka z zapisanym kotem innego gracza, którym kieruje gra, i ranking — poleca agent; (b) PvP dopiero razem z gildiami, jak Karol napisał 30.12; (c) najpierw nowa kraina, bez PvP.
Gra: bc

Szczegóły: przy (a) przeciwnik nie musi być w grze, więc arena działa także przy kilku graczach. To usuwa powód czekania z 30.12 (za mało osób). Walka idzie sama, jak dziś z potworami, a ręczne sterowanie to osobne pytanie 291. Opis w [[Arena (PvP)]]. Zmienię zdanie, jeśli kolejni gracze po ostatnim bossie poproszą raczej o nowe krainy.

**Odpowiedź:** Paweł 1.01.2027 (czat): robimy teraz, ale jako wyzwanie gracza, który jest w grze (E), z tablicą honoru i rankingiem tygodnia. Karol 30.12 planował PvP dopiero z gildiami; jeśli się nie zgadza, proszę dopisać tutaj. Walka z zapisanym kotem nieobecnego gracza zostaje jako następny krok.
Rozstrzyga: D-373

## 305. Karol, Paweł: czy lekcję w Blocky Paws można pominąć?
- Karol 30.12.2026: lekcja ma być nie do pominięcia, bo kliknął coś przypadkiem i jej nie zobaczył. Paweł dodał potem z powrotem przyciski „SKIP THE LESSON” i „SKIP STORY”.
- (a) pominięcie zostaje, ale zawsze pyta drugi raz („SURE?”), a lekcję można powtórzyć u Moga — poleca agent
- (b) bez pomijania, jak chciał Karol
- (c) zostaje tak, jak zrobił Paweł
Gra: paws

Szczegóły: w wersji 78 działa wariant Pawła, agent niczego tu nie zmienił. Przycisk pod tabliczką lekcji już pyta drugi raz, ale ten sam przycisk w rozmowie z Mogiem pomija lekcję od razu. Wariant (a) usuwa przypadkowe kliknięcie, które było powodem uwagi Karola, i nie zatrzymuje osób, które grę już znają.
**Odpowiedź:**

## 306. Karol: nowa seria „100 miejsc” z kodem do gry?
- W grze jest 100 miejsc dla pierwszych graczy, dwa zajęte. Widz wpisuje kod z filmu, zajmuje miejsce i trafia do następnego odcinka.
- (a) robimy próbę pięciu odcinków, gdy w grze zadziała pierwszy kod — poleca agent
- (b) samo „Day N of getting 100 players”, bez miejsc i kodów: można zacząć od razu, ale widz nic nie dostaje
- (c) zostajemy przy serii z kotami i tylko dopisujemy do niej kod
Gra: wspolne

Szczegóły: scenariusze pierwszych odcinków, nagroda, zasady, koszt i progi są w [[Seria 100 miejsc — z filmu do gry (propozycja)]]. Wariant (a) wymaga odpowiedzi na pytanie o miejsce na listę kodów (262). Zmienię zdanie, jeśli pięć odcinków przyniesie mniej niż trzy nowe miejsca.
**Odpowiedź:** (a), połączone z zamienianiem graczy w koty. Karol na czacie 2.01.2027: „Leć z tą serią. Może połączymy ją z zamienianiem graczy w koty?”
Rozstrzyga: D-379

## 307. Karol, Paweł: nowy poradnik — film i pięć kroków?
- Gracze nie rozumieli poradnika ani przenoszenia między miejscami.
- (a) **zdanie agenta:** film 20 s po wyborze postaci, potem pięć rzeczy robionych samemu, kot biegnie za królem zamiast teleportu, reszta mechanik w krótkim przelocie przez miasto
- (b) sam film, bez poradnika
- (c) dzisiejsze 11 kroków, tylko film na początku i bieg zamiast teleportu
Gra: bc

Szczegóły: [[Poradnik v3 — film i prowadzenie za rękę (propozycja)]] — plan ujęć, kroki, pomiar i ryzyko.
**Odpowiedź:** (Karol, 2.01.2027, czat) „Rób filmik wdł planu. Chce go zobaczyć” — najpierw sam film; pięć kroków poradnika czeka, aż Karol go obejrzy.
(Karol, 2.01.2027, czat, po wersji 1) „Naaah. Intro musi być bardziej kinowe. I nawiązywać do filmu komikwosego którego mamy na insta. jednak w tej cut scence nie pokazuj walk i innych mechanik bo to będzie w tutorialu.” — wersja 1 odrzucona, powstaje wersja 2.
Stan (agent, 2.01.2027): wersja 2 gotowa i wysłana Karolowi na czat, czeka na ocenę. Dla graczy wyłączona.
Stan (agent, 2.01.2027, 22:04): pięć kroków z wariantu (a) gotowych w Studio na polecenie Karola („A co z tutorialem?”), zdjęcia wysłane na czat. Do graczy trafią dopiero po jego zgodzie.

## 308. Karol, Paweł: osobne polskie konto TikTok dla CatCraftii?
- Paweł chce 2.01 profil TikTok samej CatCraftii z filmem po polsku. Konta studia są ogólne i po angielsku (D-318).
- (a) osobne polskie konto CatCraftii, prowadzi Paweł, a konto studia zostaje po angielsku — poleca agent
- (b) bez nowego konta: film idzie na konto studia z angielskimi napisami
Gra: wspolne

Szczegóły: mieszanie języków na jednym koncie myli widzów, więc polskie filmy potrzebują własnego miejsca. Koszt (a) to drugie konto do prowadzenia. Teksty i scenariusz są w [[TikTok CatCraftia — profil i pierwszy film (propozycja)]]. Zmienię zdanie, jeśli po pięciu filmach polskie konto będzie miało mniej wyświetleń niż konto studia.
**Odpowiedź:**

## 309. Karol: ceny ulepszania według rzadkości — takie?
- W szkicu gry jedna rolka w Lesie kosztuje 15 Rybek przy zwykłej rzeczy, 30 przy Rare, 60 przy Epic, 120 przy Legendary i 180 przy Unique.
- (a) zostają — poleca agent
- (b) łagodniej: 15, 20, 30, 45 i 60
- (c) ostrzej: Unique za 300
Gra: bc

Szczegóły: w dalszych krainach ceny rosną tak samo, w Górach od 180 do 2160 Rybek. Rolka Unique to zarobek z ok. trzech walk. W poradniku nic się nie zmienia.
Rozstrzyga: D-382
**Odpowiedź:**
