---
status: kanon
tags: [ui]
źródło: "[[Dokumentacja projektu (oryginał)]] §4, §6"
implementacja: zbudowany w Roblox (ReplicatedFirst), 2026-11-11
---
# Ekran ładowania

- **Od 10.12.2026 (D-266, Paweł):** tło z kotami, kuźnią, stoiskiem enchantera, farmieniem, petami i krainami (makieta `assets/makiety/candy-sky/15_ekran_ladowania.jpg`), bez logo do czasu nazwy gry — opis niżej w sekcji „Wersja Candy Sky”. Poniższe trzy punkty to wersja z 11.11.
- **Scena:** przerysowani bohaterowie ([[Rycerz]] i [[Kot-Mag]]) biegnący na rozwidleniu dróg między **krzywą Karczmą**, **świecącym Lochem** i **Zamkiem na wzgórzu**.
- **Dół:** gruby, malarski pasek postępu stylizowany na pociągnięcie pędzla.
- **Logo:** z koroną i napisem „BLOCKY & CRYCKET”.

Według dokumentacji kompozycja ekranu jest już wypracowana.

## Propozycje
- ~~Minimalny czas wyświetlania ekranu~~ → wdrożone 2026-11-11 (zob. niżej), do akceptacji.
- Font `Arcade` w pasku nie ma wielkiego „Ó” (wyświetla „WSKAZóWKA”); do rozważenia inny pikselowy font.
- Tło generowane **bez paska postępu**, a pasek jako osobna warstwa nad nim.
- Losowe humorystyczne porady (gobliny, grzyby).

## Projekt w Figmie
- Komponent paska postępu (źródło prawdy wyglądu): [Figma node 2:2](https://www.figma.com/design/BbLd4jDnvxAmOWZN1hAZQJ?node-id=2-2)
- Cały kadr 2752×1536 (pozycja paska): [Figma node 2:75](https://www.figma.com/design/BbLd4jDnvxAmOWZN1hAZQJ?node-id=2-75)
- Key-art zawiera już logo z koroną, Karczmę z [[Karczmarz|Karczmarzem]], portal Lochu, Zamek, [[Rycerz|Rycerza]], [[Kot-Mag|Kota-Maga]], slime'a i psa.
- Pasek: kamienna rama z nitami, drewniany tor z deskami, cyjanowe wypełnienie z ukośnymi paskami, pikselowa iskra na końcu, złoto-ametystowe klejnoty po bokach, procent na środku, pod spodem pikselowa „WSKAZÓWKA”.

## Zachowanie paska i treści (propozycja, wdrożone 2026-11-11)
- **Od 25.12.2026 (Karol, wielki przegląd przed premierą): przed wejściem tylko pierwszy widok.** Zastępuje niżej opisane wczytywanie całego `ReplicatedStorage`.
  - **Na ekranie ładowania:** nowy gracz dostaje salę wyboru kota (GUI `ClassSelect`, modele `WyborKlasyModele`), wracający HUD i kota swojej rasy, każdy tekstury materiałów miasta. O tym, kto wchodzi, decyduje zapis gracza (atrybut `StanGraczaWczytany`). Ekran czeka, aż zapis się wczyta: zwykle 1–3 s, a po szybkim wyjściu i powrocie dłużej, bo zapis trzyma jeszcze poprzedni serwer (najdłużej 60 s). Po 4 s zamiast wskazówek stoi napis „Loading your save...”. Bez tego wracający gracz mógł zobaczyć wybór klasy i Diamenty „od zera”.
  - **W tle, po wejściu:** `src/client/DoczytywanieZasobow` wczytuje kota, zwierzaki z jajka krainy i rzeczy własnej klasy z krainy, w której gracz jest (lista: `Shared.ZasobyGracza`). Małe porcje; czeka, gdy Roblox ma długą kolejkę; na telefonie z zajętym ponad 1300 MB przestaje.
  - **Reszta:** pobiera się, gdy się pokaże.
  - **Czasy:** pasek co najmniej 3,5 s (`MIN_DURATION`), prawdziwe czekanie na grafiki najwyżej 15 s (`MAX_REAL`, po późnym zapisie jeszcze 6 s), a cały ekran najwyżej 90 s.
  - **Ikony okien (`PreloadUI`):** najpierw pierwszy widok, potem reszta okien, a tabele ikon dopiero po ekranie ładowania. Ekran podgrzewania leży w folderze w `PlayerGui`, bo sala wyboru i scenki losowania wyłączają wszystkie ekrany gracza, a na wyłączonym ekranie obrazek nigdy nie jest gotowy. Telefon z zajętym ponad 1300 MB pomija ikony na zapas (`ZasobyGracza.brakMiejsca`, wspólne z wczytywaniem modeli).
  - Klienta ekranu zmieniamy w `tools/studio/ekran_ladowania_klient.luau`, potem `python tools/wybor_candy_gui.py ladowanie`.
- Pasek napełnia się **co najmniej 4,5 s** (`MIN_DURATION`), nawet gdy wszystko jest już załadowane. Przy wolnym ładowaniu czeka na prawdziwy postęp.
- Postęp nie rośnie równo: kilka losowych „przystanków” z płynnym zwalnianiem. Na 100% pauza 0,6 s, potem fade-out.
- Tekst pod paskiem to `TextLabel` (`Tip` + cień `TipShadow`), nie obraz. Co 2,6 s (`TIP_INTERVAL`) zmienia się z płynnym przejściem: losowa kategoria i losowy wpis, bez powtórek, dopóki pula się nie wyczerpie.
- Kategorie: **WSKAZÓWKA** (tylko mechaniki z kanonu: [[Twierdza (Tycoon)]], [[Pety]], [[Karczma (Questy)]]), **PLOTKA Z KARCZMY** i **CIEKAWOSTKA** (humor: gobliny, grzyby, bohaterowie).
- Przed fade-outem `LoadingClient` ustawia atrybut gracza `LoadingDone = true`: to sygnał dla [[HUD]], że może się pojawić.
- Wszystkie teksty i ustawienia są na górze `LoadingClient` (źródło: `tools/studio/build_loading_screen.luau`).
- **Co wczytuje (9.12.2026, Karol: „to ważne”):** tylko obiekty z ReplicatedStorage, które mają coś do pobrania (siatki, obrazy, dźwięki, animacje, warianty materiałów, ubrania), paczkami po 50, i czeka na nie najwyżej 12 s (`MAX_REAL`); reszta dociąga się w tle. Wcześniej wczytywał wszystkie ok. 103 tys. obiektów paczkami po 25 i gra ładowała się minutami (koty ras `KotyRasSwiat` 72,7 tys., modele sali `WyborKlasyModele` 29,7 tys.). Próba w Play: 696 obiektów w 6,9 s, ekran zamknięty po 7,7 s. W konsoli wiersze `[Ladowanie]`. Przy przebudowie pod Candy Sky ten filtr zostaje.
- Usunięto wcześniejsze wskazówki o Arenie i „Sklepie z magią”, bo tych mechanik nie ma w kanonie.

## Wersja Candy Sky — nowe tło bez nazwy gry, makieta 8.12.2026, w grze od 10.12.2026 (D-266)
Polecenie Pawła z 8.12 (czat z agentem): ekran ładowania pod nowy styl, tło „pod koty, farmienie, forżowanie itemu” zamiast bloków i krykieta, na razie bez nazwy, tak żeby pokazywał mniej więcej wszystko, o czym jest gra. Raport `r-20261208-230117-f9ef`, pytanie 197, obraz `assets/makiety/candy-sky/15_ekran_ladowania.jpg`. Opis kanoniczny wyżej zostaje w mocy do decyzji.
- **Tło:** trzy koty klas (Wojownik, Zwiadowca, Mag) biegną ścieżką; po lewej kuźnia z kotem-kowalem, a za nią stoisko enchantera (od wersji 2); po prawej kot walczy ze slimami i grzybami, wypadają złote rybki; pety przy bohaterach, gniazdo z jajkami; w tle krainy na wyspach w chmurach i miasteczko. Plik: `assets/processed/EkranLadowania/KeyArtKoty.jpg` (wpis `KeyArtKoty` w rejestrze grafik, nie wgrane).
- **Wersja 2 (Paweł 8.12: „za tego standa z mieczami i tarczami koło kowala dać stoisko kota enchantera”), raport `r-20261208-230515-3b85`:** w miejscu stojaka stoi stoisko z gwiaździstym daszkiem — kot-enchanter z kosturem, miecz w kręgu run, księga i mikstury; mały stojak z trzema mieczami przed kuźnią został. Reszta obrazu bez zmian. Zdanie agenta: zgoda — stojak powtarzał kuźnię, a zaklinanie to osobny krok gry (D-214).
- **Logo:** u góry puste miejsce — gra nie ma jeszcze nazwy (D-148, pytanie 97).
- **Pasek i wskazówka:** granatowy tor z żółtym wypełnieniem, łapka na końcu, procent w środku; pod spodem ciemna pigułka ze wskazówką. Zachowanie paska i treści jak dziś.
- **Uwagi agenta (D-114):** (1) trójka bohaterów ma łagodniejsze, mniej klockowe głowy niż modele w grze (kowal i walczący kot są bardziej klockowe) — jeśli mają być bliżej modeli, potrzebna druga generacja; (2) obraz jest przesunięty o 56 px w górę, żeby pety nie chowały się pod paskiem — przy wdrożeniu lepiej wygenerować tło z zapasem na dole; (3) to samo tło nada się na ikonę i miniaturę gry, gdy będzie nazwa; (4) wskazówka na makiecie jest przykładowa.
- **Jak powstała:** dwie generacje w Higgsfield, po jednym wariancie (Nano Banana 2.1, 2K, 1,5 kredytu, zadania `8b35238b-fe79-4d37-8dff-904bdb3e30ed` i poprawka `83df06fb-16ac-47ab-a5fb-dceb3a59ae58`, razem 3 kredyty), pasek i napisy dołożone programem (`ladowanie_candy_makieta.py` w `scratchpad` sesji).

## Stan implementacji
- [x] 2026-12-25 (Karol: „Czemu się pokazuje, że gracz ma 1000 diamentów?”): ekran czeka na zapis gracza. Próba w Studio z zapisem opóźnionym o 9 s: żadnego wyboru klasy ani paska z Diamentami przed wczytaniem, potem od razu miasto. Jest w Studio, do gry wejdzie z następną wersją (po 2284)
- [x] 2026-12-26 (Karol z telefonu: „na brzegach ekran jest zdublowany”): tło, ostre kafle i dolny cień leżą w osobnym `ScreenGui` bez wcięć (`LoadingScreenTlo`, tworzy go `LoadingClient`), więc mają jedną skalę na całym ekranie. Przyczyna: Roblox na telefonie z wycięciem rozciąga pełnoekranowy obraz na cały ekran, ale jego dzieci zostawia w obszarze bezpiecznym. Zanim obraz się wczyta, ekran jest jednolicie błękitny, a nie przezroczysty. Próba na symulowanym iPhone 16 Pro, w Studio
- [x] 2026-12-25 (Karol: „jedna wielka grand optymalizacja”): przed wejściem tylko pierwszy widok gracza. Pomiar na tym samym komputerze: ekran ładowania 4,2 s zamiast 13,1 s, zamyka się przy 100% (przedtem przy 46%, a całość pobierała się 41,6 s). Do gry z wydaniem dla testerów; czas na telefonach pokaże pomiar `LoadingSeconds` ([[Telemetria gry]])
- [x] 2026-12-17 (Karol: „grafiki, ekrany wczytywania mają bardzo niską rozdzielczość… może upscaler w Higgsfield”): ostre tło z 6 kafli. Upscaler nic by nie dał — Roblox przy wgraniu zmniejsza każdy obraz do 1024 px (sprawdzone: `KeyArtKoty` 2752×1536 trzyma jako 1024×571, na iPhonie rozciągnięty ok. 2,2×). Oryginał pocięty 3×2 (`assets/processed/EkranLadowania/KeyArtKoty_K1..K6.jpg`, po 917–918×768, Roblox trzyma je w pełnym rozmiarze), bez kredytów. Kafle leżą w `Background.Kafle` na starym tle; klient dopasowuje ramkę jak ScaleType Crop, wczytuje je zaraz po samym ekranie (przed zasobami gry, czeka na nie najwyżej 3 s) i pokazuje dopiero, gdy są wszystkie — do tego czasu widać stare tło. Próby Play (iPhone 14 i pełne okno): kadr taki sam jak przed zmianą, kafle gotowe po 4–7 s z ok. 9 s ładowania w Studio (przed poprawką kolejności po 8 s), 0 nowych błędów
- [x] 2026-12-10 noc (Paweł): logo CATCRAFTIA z wstęgą FORGE • UPGRADE • FIGHT na górze ekranu (D-268, `assets/processed/LogoCatcraftia.png`); pasek wskazówek nie wychodzi już pod dolną krawędź ekranu (był 1% niżej, ucięta ramka — „pogliczowany”), napis TIP na środku plakietki. Test Play na zapisie próbnym: cały pasek na ekranie, logo widać po wczytaniu
- [x] 2026-12-10 (Paweł, D-266): ekran ładowania jak na makiecie 15 — tło `KeyArtKoty`, „LOADING...”, pasek z łapką i procentem, pasek wskazówki z plakietką TIP, miejsce na logo puste (nazwy gry jeszcze nie ma). Źródło: `tools/studio/build_loading_screen.luau` (generuje `python tools/wybor_candy_gui.py ladowanie`; klient: `tools/studio/ekran_ladowania_klient.luau`, ta sama logika postępu co wcześniej). Domyślny ekran Robloxa znika dopiero po wczytaniu grafik (w pierwszym teście przez chwilę było widać miasto z samymi napisami). Wskazówki po angielsku — propozycja agenta. Test Play 10.12: ok. 10 s do końca ładowania
- [x] Ilustracja tła (key-art gotowy w Figmie)
- [x] Logo (w key-arcie)
- [x] Tło wgrane do Roblox: `rbxassetid://129202798952612` (2026-11-11)
- [x] `ReplicatedFirst.LoadingScreen` (ScreenGui) + `ReplicatedFirst.LoadingClient` (LocalScript), zbudowane przez Roblox Studio MCP skryptem `tools/studio/build_loading_screen.luau` (2026-11-11)
- [x] Podgląd w Studio zgodny z Figmą (node 2:75); Play Solo bez błędów skryptu (2026-11-11)
- [x] Plik `.rbxl` zapisany w Studio: po ponownym otwarciu Studio obiekty w ReplicatedFirst były na miejscu (2026-11-11)
- [x] Krótkie wczytywanie: tylko obiekty z treścią, limit 12 s (2026-12-09, Karol; Play: 7,7 s zamiast minut)
- [ ] Test na prawdziwym serwerze / telefonie

> [!note] Uwaga techniczna
> ReplicatedFirst nie jest mapowany przez Rojo, więc te obiekty będą istnieć tylko w pliku `.rbxl`. Skrypt budujący warto trzymać też jako plik, żeby dało się go odtworzyć.
