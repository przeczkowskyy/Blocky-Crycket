---
status: kanon
tags: [ui]
źródło: "[[Dokumentacja projektu (oryginał)]] §4"
implementacja: wersja z Figmy (panel gracza + 6 przycisków) w Roblox, 2026-11-11
---
# HUD (główny ekran)

| Obszar | Elementy |
|---|---|
| **Lewa góra** | okrągły awatar bohatera, Level, ukośne paski: HP (czerwony), Mana/Energia (niebieski), postęp EXP |
| **Prawa góra** | liczniki Złota i Magicznych Kryształów z pixel-artowymi ikonami |
| **Krawędzie boczne** | nachylone, komiksowe zakładki: Karczma (kufel), Pety (jajko), Tycoon (zamek), Arena (miecze), Ekwipunek (plecak) |
| **Dół** | hotbar umiejętności i wielki przycisk akcji/ataku |

## Wersja z Figmy (wdrożona 2026-11-11, układ przycisków czeka na decyzję)
> [!warning] Konflikt z kanonem
> Kanon (tabela wyżej) przewiduje 5 zakładek: Karczma, Pety, Tycoon, Arena, Ekwipunek. Figma ma 6 przycisków: **Teleport, Equipment, Pets** (lewa) i **Quests, Shop, Guilds** (prawa), z angielskimi napisami. Wdrożono wersję z Figmy na polecenie Game Directora; kanon bez zmian do decyzji. Zob. [[Pytania otwarte]].

- Figma: layout [node 9:1571](https://www.figma.com/design/BbLd4jDnvxAmOWZN1hAZQJ?node-id=9-1571), panel gracza [14:145](https://www.figma.com/design/BbLd4jDnvxAmOWZN1hAZQJ?node-id=14-145), przyciski [9:1570](https://www.figma.com/design/BbLd4jDnvxAmOWZN1hAZQJ?node-id=9-1570).
- **Panel gracza (lewa góra):** ramka portretu (`rbxassetid://128244393062229`) z paskiem XP i poziomem; Złoto (`…139011825868727`), Diamenty (`…130974323293639`) i **Rybki** (trzeci wiersz pod Diamentami, dodany na polecenie Game Directora 2026-11-14; atrybut `Fish`, licznik `#FFA53D`; rola waluty → [[Pytania otwarte]] #44). Liczby z separatorem tysięcy („125 430”), animowane.
- **Przyciski:** 150 px @1080p (Figma: 128; powiększone na prośbę Game Directora 2026-11-11), odstęp 21, 40 px od boku, dół 160 px od dołu jak w Figmie. Limity: min 66 px, max 175 px. Telefon: kolumny wyśrodkowane na 55% wysokości.
- **Wejście:** HUD ukryty do końca [[Ekran ładowania|ekranu ładowania]] (atrybut gracza `LoadingDone`), potem panel zjeżdża z góry, przyciski wjeżdżają z boków.
- **Dane (tymczasowo):** atrybuty gracza `Level, XP, XPMax, Gold, Gems, Fish` ustawiane przez `PlayerStatsDefaults` (placeholder do czasu DataStore).
- **Kliknięcia:** `ReplicatedStorage.HUDButtonPressed` (BindableEvent na kliencie) z nazwą przycisku. Okien (Shop, Pets…) jeszcze nie ma.
- Pliki: `src/gui/HUD.model.json`, `src/client/HUDClient.client.luau`, `src/server/PlayerStatsDefaults.server.luau`.

## Układ z 2026-11-25 (polecenie Pawła, czeka na Karola)
> [!warning] Propozycja w grze
> Wdrożone na próbę w Studio; układ z Figmy (dwie kolumny) i tabela kanonu wyżej zostają bez zmian do decyzji — [[Pytania otwarte]] 102.

- **Pięć podłużnych przycisków jeden pod drugim** (Paweł 25–26.11, zamiast dwóch rzędów po 3): Teleport, Equipment, Pets, Index, Shop — ikona po lewej, napis po prawej. Kolumna zaczyna się pod panelem gracza, środek na wysokości strzałki szuflady questów; przycisk ok. 89 × 272 px przy 1080p. Na telefonie ta sama kolumna, od 17.12.2026 niższa: 48% wysokości HUD zamiast 62% (Karol: „bloki zakładek… są trochę za duże, przez co niewygodnie się chodzi”) — kończy się ok. 2/3 wysokości ekranu, nad miejscem, gdzie kciuk zaczyna ruch drążkiem.
- **Gildie wyłączone na razie** (Paweł 25.11): `GuildsSlot` zostaje w modelu, ukryty.
- **Grafiki:** przyciski z jednej generacji Higgsfield (wzór: stare kwadratowe ikony) — `HudWide<Nazwa>`, `tools/hud_podluzne_ui.py`; napisy jako obrazki w stylu z Figmy (Luckiest Guy, żółty gradient, gruby czarny obrys, brązowy cień od dołu; EQUIPMENT biały) — `HudLabel<Nazwa>`, `tools/hud_napisy_figma.py`, edytowalne źródło w pliku Figmy „Blocky & Crycket — napisy przycisków HUD” na drugim koncie Pawła. Zapas: napisy wycięte ze starych ikon (`assets/processed/HudPodluzne/wyciete_ze_starych/`, `tools/hud_podluzne_napisy.py`).
- **Index zamiast Quests:** otwiera okno kolekcji — [[Okno Index i podpowiedź przedmiotu (propozycja)]] (od 26.11).
- **Questy w szufladzie po prawej:** zakładka ze strzałką wysuwa panel zza krawędzi ekranu i chowa go. Treść to na razie trzy przykładowe wpisy bez postępu i nagród; docelowo miejsce na zadania na czas z [[Karczma (Questy)|karczmy]] (D-034: licznik zadania w HUD).
- **Pets** otwiera [[Okno petów (propozycja)]].
- Pliki: `tools/hud_pety_build_gui.py` (przerabia `src/gui/HUD.model.json`), `src/client/HUDClient.client.luau`, `src/client/QuestyClient.client.luau`. Kolumna nazywa się nadal `LeftColumn`, bo wskazówki Karola szukają `HUD/LeftColumn/TeleportSlot/Teleport`.

## Stan implementacji
- [x] 2026-12-20 17:30 (agent Karola, uwaga testerów przekazana przez Karola: „Powinno być więcej kropek alertów, na przykład jak gracz ma dużo niewykorzystanych diamentów -> zakładka Skille, albo do mergowania, albo coś. Albo jak ma questy do zabrania i ma puste”): **więcej czerwonych „!” na przyciskach HUD** (wspólny mechanizm `src/client/Wykrzykniki.client.luau`, atrybuty `Wykrzyknik_*`).
  - **Skills:** nowy `Wykrzyknik_Skills`, gdy Diamentów starcza na heks, który serwer drzewka teraz by sprzedał (klasa, rodzic, poziom, warunek Strażnika lub poziomu). Liczony przy zmianie atrybutów, nie co klatkę.
  - **Questy:** `Wykrzyknik_Questy` pali się też przy pustej szufladzie (nic nie jest śledzone), gdy w GOALS jest cel do wzięcia; ten sam „!” nad karczmarzem (`src/client/OknoQuestowClient.client.luau`).
  - **Łączenie petów:** „!” na Pets był już od D-292 (serwer `OknoPetow`, sprawdza koszt łączenia), bez zmian.
  - W trakcie poradnika „!” na Skills i „do wzięcia” są wyłączone, bo poradnik sam tam prowadzi.
  - Sprawdzone w Play: przy 0 Diamentów brak znaku, przy zapasie znak jest, w trakcie poradnika znika; konsola bez błędów.
- [x] 2026-12-19 12:25 (agent Karola, uwagi Karola z gry na telefonie): **szuflada questów przy krawędzi ekranu** — tło otwartej szuflady sięga samej krawędzi (HUD bez przycinania do bezpiecznego obszaru), treść zostaje w bezpiecznym obszarze; zamknięta chowa się cała, a zakładka (×1,15, 33 × 36 px na Galaxy A06) stoi przy krawędzi bezpiecznego obszaru, bo w poziomie na jej wysokości wypada wycięcie aparatu. **Okno czatu Robloxa na telefonie na środku u góry** (domyślnie otwierało się na panelu gracza i ikonach). Grafiki walki, poradnika, bram i potworów (102) wczytywane z góry na ekranie ładowania (`Shared.GrafikiDoWczytania` z `tools/grafiki_do_wczytania.py`, `PreloadUI`).
- [x] 2026-12-19 (agent Karola, polecenie Karola: „Musimy poprawić czcionki i ich wielkość na telefonie”): **na telefonie kolumna przycisków to siatka 3 × 2 okrągłych ikon z napisem pod każdą** (ikony `CandyHudIcon*` wycięte z grafik przycisków, 13% wysokości ekranu = 47 px na Galaxy A06; napisy krojem Fredoka 12 px, „EQUIP” zamiast „EQUIPMENT”). Pomiar (`tools/studio/ui_okna_telefon.py --tylko HUD`): przyciski 71 × 20 px z napisami 6–10 px → ikony 47 px z napisami 12 px. Panel gracza ×1,3, pasek XP ×1,25 z wyższym napisem, szuflada questów ×1,35. Na komputerze bez zmian. Zakładka szuflady questów ma 29 × 31 px (pod progiem 32 px) — do poprawy przy następnej okazji.
- [x] 2026-12-17 (agent Karola, polecenie Karola): **kolumna przycisków na telefonie o ok. 1/4 mniejsza** (`COLUMN_H_MOBILE` 0.62 → 0.48 w `HUDClient`). Drążek Robloxa łapie dotyk w lewych 40% ekranu poniżej jego górnej 1/3, a przycisk pod kciukiem przejmuje dotyk. Telefon rozpoznawany też po `PreferredInput = Touch`. Atrybut `TelefonProba` na HUD (ustawiany w Play przez próbę) włącza układ telefonu w symulatorze Studio, który zgłasza klawiaturę. Przy okazji: okna Candy, sklep i drzewko nie migają już przy otwarciu (`CandyRama`, `SkillTreeClient`, `PreloadUI`). Szczegóły w [[Okno sklepu Robux (propozycja)]] i w raporcie panelu „UI na telefonie: pasek przycisków i miganie okien”. Napisy w oknach na telefonie: pytanie 246.
- [x] 2026-12-09 (Paweł): **HUD w stylu Candy Sky jest w grze** (D-249, makiety `01` i `38`) — po „tak” Pawła wgrane 19 obrazów (12 części `CandyHud…`, 7 głów ras `CandyPortrait…`), model z `tools/hud_candy_build_gui.py`, `HUDClient` i `QuestyClient` przerobione (stary układ dalej działa, gdy w HUD nie ma `XPPanel`), wdrożone przez `deploy_gui.py` w Edit, sprawdzone w Play: liczniki ze skrótem (49.58K), głowa rasy w ramce, poziom i „168 / 1090 XP” na pasku u dołu, szuflada z paskami postępu i plakietką READY. Raport `r-20261209-182655-63f4`. Znaczek klasy przy portrecie zniknął (nie ma go na makiecie). Plakietki mikstur (D-255) i układ na telefonie — jeszcze nie.
- [x] 2026-11-26 (Paweł): pięć podłużnych przycisków w jednej kolumnie, bez gildii, napisy w stylu z Figmy — wgrane (10 obrazów po „tak” Pawła), wdrożone w Studio, sprawdzone w Play na komputerze (napisy wczytane, Teleport otwiera mapę krain, kliknięcia Equipment/Pets/Index/Shop dochodzą). Nie sprawdzone: telefon.
- [x] 2026-11-25 (Paweł): szuflada questów pokazuje questy wybrane na tablicy — [[Tablica questów (propozycja)]]; pusta mówi, gdzie je wziąć.
- [x] 2026-11-25 (Paweł): przyciski w dwóch rzędach po lewej, Index zamiast Quests, szuflada questów po prawej, okno petów pod przyciskiem Pets — sprawdzone w Play (opis wyżej).
- [x] 2026-11-24 (Paweł): HUD od razu na miejscu (bez wlatywania przycisków), okna bez wjazdu, wczytywanie i podgrzewanie grafik przy starcie (`PreloadUI`); licznik Rybek usunięty (D-146), ikona Złota → rybka po wgraniu `GoldFish`.
- [x] 2026-12-11 (agent Karola, polecenie Karola): wstępne wczytywanie grafik (`PreloadUI`) obejmuje teraz wszystkie okna i części Candy Sky ustawiane z kodu; okna i HUD idą przed tabelami ikon, partiami po 120 sztuk. Pomiar: przy pierwszym otwarciu okna komplet obrazków w jedną–dwie klatki (było 0,4–0,5 s). Stan dla prób: atrybuty skryptu `Podgrzane`, `Maruderzy`, `Partie`, `Kolejka`, `Pracuje`. Pytanie 215 do Pawła.
- [x] 2026-11-24 (Paweł): ramki portretu z kotami (`RaceFrame<Id>_v2`): ta sama złota ramka i tor paska co do piksela, nowy portret kota (`tools/raceportraits_koty.py`); wgrane, pasek w Play na miejscu.
- [x] 2026-11-23: ramka portretu z portretem rasy gracza (`RaceFrame<Rasa>`, Shared.RacePortraitUI podmienia FrameArt; bez rasy pusta PlayerFrame).
- [x] ScreenGui `HUD` (`src/gui/HUD.model.json`), zgodny z Figmą 9:1571 (2026-11-11)
- [x] Logika HUD: `src/client/HUDClient.client.luau` (2026-11-11)
- [x] Ikony walut: moneta i diament z Figmy (2026-11-11)
- [x] Wiersz Rybek: Figma (komponent Player Panel 14:145, ikona 30:114), `HUD.model.json`, `HUDClient`, `PlayerStatsDefaults`, miejsce z chmury przez MCP; test Play OK (2026-11-14)
- [x] Ikona Rybki w Roblox: `rbxassetid://92474194471064` (upload po „tak” Game Directora, 2026-11-14; test Play: wczytana)
- [x] Test Play Solo: ukryty podczas ładowania, animacje wejścia, zmiany XP/Złota/Poziomu/Diamentów z serwera, kliknięcia w Output (2026-11-11)
- [x] Test na telefonie (Device Simulator, 17.12.2026): przyciski vs drążek — kolumna zmniejszona (wyżej); skok i panel bez kolizji
- [ ] Hover na przyciskach sprawdzony ręcznie myszą
- [ ] Moduł statystyk gracza / DataStore jako prawdziwe źródło danych ([[Zadania]])
- [ ] Paski HP i Many/Energii (kanon, brak w Figmie)
- [ ] Portret bohatera w `PortraitSlot` (ViewportFrame)
- [ ] Okna po kliknięciu przycisków

Propozycja techniczna: skalowanie przez Scale z `UIAspectRatioConstraint` (telefony), elementy co najmniej 5% od krawędzi, animacje pasków przez `TweenService`.

Zob. [[Kierunek artystyczny]], [[System RPG]].
- [x] 2026-11-17 (Paweł): znaczek klasy na dolnym rogu portretu, nad paskiem poziomu (w pierwszej wersji zasłaniał początek paska XP).
- [x] 2026-11-17 (Paweł): paski Złota, Diamentów i Rybek z półprzezroczystym ciemnym tłem (60% krycia, jak karta wyboru klasy) — ikony, liczby i złota ramka z cienkim tuszem zostają; znaczek klasy (emblemat z ekranu wyboru klasy) przy liczbie poziomu.

## Propozycja 2026-12-07: HUD w stylu Candy Sky (w grze od 2026-12-09, polecenie Pawła)
> [!warning] Propozycja
> Sam obraz poglądowy na polecenie Pawła („daj mi na razie podgląd, jak by to mogło wyglądać przed implementacją”). Kierunek Candy Sky to D-249; ten układ HUD czeka na odpowiedź — [[Pytania otwarte]] 188, raport `r-20261207-215605-f20e`.

- **Polecenie Pawła (7.12, dyktowane):** przebudować „frontowe, pierwsze UI” pod Candy Sky — podłużne guziki, nowa ikona Rybek i jej tło z arkusza Candy Sky, ikona Diamentów w takiej samej ramce, nowa ramka z ikoną gracza i nowy pasek („pasek z akcją” — agent odczytał to jako pasek doświadczenia). Najpierw HUD, potem [[Okno ekwipunku]].
- **Na podglądzie:** błękitna ramka portretu (portret wstawia kod, jak dziś), pod nią pasek doświadczenia z poziomem na żółtym znaczku, obok dwie pigułki walut (Rybki, Diamenty), sześć błękitnych podłużnych guzików z ikoną w białym kółku (Teleport, Equipment, Skills, Pets, Index, Shop), zakładka szuflady questów po prawej. Napisy krojem Luckiest Guy jako tekst, nie obrazek.
- **Jak powstał:** jedna generacja Higgsfield (arkusz części bez napisów, wzór stylu: arkusz Candy Sky i key-art), części wycięte i ułożone programem na zrzucie z gry — `scratchpad` sesji, nic w `assets/`. Przy wdrożeniu części przejdą zwykłą drogę skilla `asset` (obróbka, „tak” przed wgraniem).
- **Poza podglądem:** slot przedmiotu na dole ekranu, powiadomienie u góry i wnętrze szuflady questów; układ na telefonie.
- **Uwagi agenta (D-114):** dziś każdy guzik ma własny kolor, na podglądzie wszystkie są błękitne — spójniej, ale trudniej je odróżnić jednym spojrzeniem; do rozważenia kolorowe kółko ikony. Pomysł 💡: mały „+” na liczniku Diamentów otwierający [[Okno sklepu Robux (propozycja)]].
- **Wersja 2 (7.12 noc, uwagi Pawła: „żeby każdy przycisk miał dedykowany dla niego kolor” i pasek doświadczenia „dłuższy… na dół ekranu”):** raport `r-20261207-221455-e99f`. Guziki w kolorach dobranych do ikon — Teleport fioletowy, Equipment pomarańczowy, Skills żółty, Pets zielony, Index czerwony, Shop błękitny; kształt, obwódka i białe kółko ikony wspólne. Pasek doświadczenia długi, na dole ekranu pośrodku, z poziomem na żółtym znaczku. **Bez slota z bronią** — Paweł 7.12: „zrezygnowaliśmy ze slota z bronią, więc usuń go”; na podglądzie go nie ma, w grze jeszcze jest (do zdjęcia przy wdrożeniu HUD). Lewy górny róg to tylko ramka gracza i dwa liczniki. Zrobione programem z tego samego arkusza (przebarwienie błękitu, rozciągnięcie środka paska), bez nowej generacji. Do sprawdzenia przy wdrożeniu: dół ekranu na telefonie (drążek i skok).
- **Aktywne mikstury (D-255, Paweł 8.12.2026, na razie):** okrągłe plakietki z czasem obok liczników Rybek i Diamentów (makieta: raport `r-20261208-205251-3f5e`, obraz 3); mikstury znikają z ekwipunku. Kroje pisma: Luckiest Guy + Fredoka (D-254).
- **Decyzja D-252 (Paweł 7.12.2026): duże liczby zawsze ze skrótem literowym (K, M i dalej).** Progi i dokładność — pytanie 190 w [[Pytania otwarte]]; poniższy punkt to wcześniejsza propozycja szczegółów.
- **Duże liczby w licznikach (pytanie Pawła 7.12, propozycja agenta 💡):** dziś HUD pokazuje pełną liczbę z odstępem tysięcy („125 430”, `HUDClient`), bez skrótów. Propozycja: pełna liczba do 999 999, od miliona skrót z trzema cyframi znaczącymi — 1.25M, 12.5M, 125M, potem B, T; jedna wspólna funkcja w `Shared` dla wszystkich okien; tekst w pigułce dodatkowo sam się zmniejsza; pełna liczba po dotknięciu licznika i zawsze w cenach sklepu; przy skrócie mały wyskakujący „+15” przy liczniku, żeby drobny zysk był widoczny. Nie wdrożone.

- **Wdrażanie, etap 1 (9.12.2026, polecenie Pawła: „zająć się pomału implementacją naszego UI”):** gotowy builder `tools/hud_candy_build_gui.py` — składa w `src/gui/HUD.model.json` panel gracza (ramka portretu z głową rasy, liczniki Rybek i Diamentów), pasek doświadczenia na dole ekranu (`XPPanel`: poziom na żółtym znaczku i napis „340 / 500 XP”), sześć kolorowych guzików z napisem jako tekst i szufladę questów z makiety `38` (paski postępu, plakietka READY, czerwona kropka na zakładce). Nazwy, których szukają skrypty, zostają (`LeftColumn/TeleportSlot/Teleport`, `QuestDrawer/Tab`, `Quest1`–`3`). Polecenie `podglad` rysuje obraz kontrolny z plików na dysku (`assets/processed/CandyHud/_podglad_hud.jpg`, komputer i telefon); zapis modelu jest zablokowany, dopóki części nie są w Roblox. **W grze od 9.12.2026** (po „tak” Pawła na wgranie; szczegóły w „Stan implementacji”). Plakietki mikstur (D-255) i slot przedmiotu na dole — poza etapem 1.
- **Wspólny zapis liczb (D-252):** `src/shared/Liczby.luau` — `Liczby.skrot(32027)` daje „32.02K” (ucina, nie zaokrągla w górę; najwyżej cztery cyfry; K, M, B, T). Próg 10 000 jest tymczasowy, do odpowiedzi na pytanie 190. Jeszcze nieużywany w grze — wejdzie razem z nowym HUD.

Prompt arkusza części (według [[Instrukcja promptów — Glossy Ink]]; obrazy wzorcowe: arkusz Candy Sky i `assets/refs/KeyArt_ref.jpg`):

```text
2D game UI asset, strictly matching the exact hand-drawn cartoon comic style of the "Blocky & Crycket" reference art. Art Style: "Glossy Ink" aesthetic with thick 4px black comic ink outlines, vibrant painterly cel-shading, subtle pop-art halftone dots in dark corners, and crisp curved glossy white specular highlights along top-left inner edges. Typography: Chunky, slightly tilted 3D extruded blocky cartoon font with thick black outlines and dark bottom shadows (matching the "BLOCKY & CRYCKET" logo). Layout (HUD parts sheet in the "CANDY SKY" skin, exactly the same skin as the reference UI style sheet: bright sky-blue glossy jelly bodies with very round bubbly corners, a thin white inner rim, clean white and pale-blue insides, sunny yellow accents, cheerful, light and candy-like). Ten separate parts with wide clear white space between them, nothing touching, nothing overlapping. No text, no letters, no numbers anywhere; every label area stays empty. Only UI elements on the sheet: no characters, no scenery, pure white #FFFFFF background. LEFT SIDE: a tidy vertical column of six wide horizontal menu buttons of exactly identical size and shape, each a sky-blue glossy jelly capsule about three times wider than tall with a thin white inner rim; on the left end of each button sits a round white medallion holding one colourful icon, and the right two thirds of the button is an empty flat sky-blue area. The six icons from top to bottom: a swirling purple-pink magic portal; a brown leather backpack; a glowing yellow lightning bolt; a cream egg with green spots; an open red book with a yellow bookmark; a red-and-white striped market stall awning. CENTER: one player frame, a large rounded-square portrait frame made of sky-blue glossy jelly with a thin white inner rim, its inside a completely EMPTY flat pale-blue rounded square; directly below it and attached to it a wide horizontal experience bar, a rounded capsule with an empty dark navy track, and a small round sunny-yellow empty badge on the left end of the bar. RIGHT SIDE, upper part: two currency counter pills one above the other, both exactly like the counter pill with the gold fish on the reference sheet: a long horizontal rounded capsule with a white inside and a sky-blue jelly rim, an icon on its left end and the rest of the capsule empty; the upper pill carries the same chubby golden-orange fish icon as on the reference sheet, the lower pill carries a sparkling cyan-blue faceted diamond. RIGHT SIDE, lower part: one small quest drawer tab, a short sky-blue jelly tab rounded on its left side and cut flat on its right side, holding a sunny-yellow chevron arrow pointing left. All icons, elements, and 3D texts are strictly contained inside the borders with nothing sticking out. Clean flat 2D mobile game UI asset, isolated on a solid flat white background, no external drop shadows.

Negative Prompt: realistic 3D, photorealism, plastic texture, blurry, external drop shadow, elements sticking out of frame, broken borders, cropped text, dark gloomy teal palette, square text brackets "[+]", stat progress bars, character inside portrait frame, floating map pins.
```
