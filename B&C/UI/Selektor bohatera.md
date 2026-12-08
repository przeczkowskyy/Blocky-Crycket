---
status: propozycja
tags: [ui, klasy, wybór]
źródło: "polecenie Pawła 2026-11-16 (ekran wyboru klasy po ekranie ładowania; zrzut z innej gry tylko jako wzór układu); klasy z D-054"
---
# Selektor bohatera (wybór klasy)

> [!info] W skrócie
> Po [[Ekran ładowania|ekranie ładowania]] gracz widzi ekran wyboru klasy: trzy modele 3D na podeście w ułożeniu kołowym, strzałkami przełącza między nimi, po lewej karta statystyk klasy, na dole PLAY. Dopiero po wyborze pokazuje się [[HUD]]. Klasy według D-054: **Wojownik, Zwiadowca, Mag**. To **propozycja układu** (polecenie Pawła 16.11).

## Opis
- **Scena 3D (Paweł, 16.11):** sala karczmy-zamku z klocków, a na środku okrągły kamienny podest ze złotą obwódką. Źródło: `swiat/wybor_klasy/generuj.py` → `czesci.json` + `efekty.json` (jak mapy Karola, [[Klocki — Blender i Roblox]]). W Studio: kontener `Workspace/WyborKlasy` (400 studów nad mapą, 4000 na południe; grupy trwałe przy streamingu).
- **Sala, wersja 2 (Paweł, 16.11 wieczorem: „wzbogać kreskę, dopracuj całość”, referencje wnętrza karczmy):** sala jest obrócona o 22° względem kamery, więc widać ją „w narożnik” — tylna ściana ucieka w lewo, prawa jest odsłonięta. Tylna ściana: wnęka z kamiennym łukiem i beczkami, potrójne okno z nocnym niebem i księżycem, chorągwie, pochodnie. Prawa ściana: kominek z gzymsem, tarczą i skrzyżowanymi mieczami, regał (eliksiry, słoje, kufle, chleb, ser, księgi, girlanda liści) i lada ze stołkami pod dwiema latarniami. Do tego niższy strop z więźbą, dwa żyrandole, dywan, a na pierwszym planie stół ze świecą. Zgodnie z zasadą zespołu bez liter i bez skojarzeń z alkoholem (beczki z jabłkami, eliksiry zamiast butelek). Około 1160 części.
- **Kreska:** mury z kamieni na ciemnej fudze, szersze podkładki tuszu pod belkami, tusz pod blatami, gzymsem i półkami, pęknięcia płyt podłogi, a do tego obrys sylwetki (Highlight) dla 17 grup sali i dla trzech bohaterów.
- **Światło i nastrój:** 18 świateł z `efekty.json` (model `Workspace/WyborKlasy/Efekty`): ognie z migotaniem, reflektor na bohaterów, chłodna kontra z okna, snop światła z pyłkami nad podestem. Na czas ekranu gracz ma **tylko u siebie** nocne światło (ciemne, fioletowe otoczenie, lekko obniżona ekspozycja, delikatna poświata) — wartości w `ClassData.Scene.mood`; po PLAY wraca oświetlenie miejsca. Oświetlenia miejsca (`Lighting`) w Studio nie zmieniano. Scena rozgrzewa światła już pod ekranem ładowania, żeby nie „zapalały się” na oczach gracza.
- **Ruch:** elementy 2D wjeżdżają po kolei (tabliczka z góry, karta z lewej, przyciski wyskakują), wybrany bohater lekko podskakuje przy zmianie klasy, kamera odrobinę podąża za myszką (`ClassData.Scene.parallax`).
- **Blender:** `python -B swiat/wybor_klasy/render.py --bohaterowie <eksport GLB> --wyj <folder>` — sala z tego samego pliku i trzej bohaterowie (GLB z narzędzia Karola, z bronią na zaczepach, poza z klipu idle) na kole; render z kamery gracza.
- **Modele 3D** na kole na podeście (kopie w `ReplicatedStorage/WyborKlasyModele`): Wojownik = „Rycerz Blocky” (z klocków), Zwiadowca = „Zwiadowca (import FBX)”, Mag = „Kot-Mag Crycket” (z klocków), wszystkie z `Workspace/TestPostaci` Karola (nieruszane). Wybrany z przodu, pozostali z tyłu: Zwiadowca po lewej, Mag po prawej.
- **Strzałki** (i klawisze ←→/A-D) obracają koło; strzałka w prawo przywołuje postać z prawej. Bez emblematów po prawej (Paweł, 16.11).
- **Warstwa 2D:** tabliczka z tytułem, karta statystyk po lewej (emblemat, nazwa, podtytuł, 6 pasków natywnych w proporcjach z [[Walka v2 — silnik, klasy i umiejętności]]), strzałki przy podeście, PLAY na dole.
- **Na czas wyboru widać tylko ten ekran** (Paweł, 16.11): inne okna gry, elementy Robloxa (czat, lista graczy, plecak, pasek u góry) i podpowiedzi „E” (ProximityPrompt, np. portal „Leć do lasu” przy spawnie) są schowane i wracają po PLAY.
- **PLAY** (albo Enter): serwer ustawia atrybut gracza `Class`, kamera wraca do postaci, HUD pokazuje się dopiero wtedy.
- Napisy natywnie, po angielsku.

## Grafiki
- Wygenerowane 16.11 w Higgsfield (Nano Banana 2.1, Glossy Ink, po 1 wariancie): arkusz 8 elementów (strzałki, PLAY, tabliczka, karta statystyk, 3 emblematy) i tło 2D. Tło 2D zastąpiła sala 3D (kafelki `CsBg1–4` odrzucone). Cięcie: `tools/classselect_assets.py`, GUI: `tools/classselect_build_gui.py`.
- Makieta: Figma, strona z HUD, ramka „ClassSelect” (node 35:115).

- **Tekstury sali (16.11):** paczka 16 tekstur Glossy Ink dla Karola — [[Tekstury sali wyboru klasy]].

- **Wybór rasy (Paweł 17.11, D-079):** po PLAY na wyborze klasy ta sama sala przechodzi w wybór rasy: znikają strzałki i pozostali bohaterowie, na podeście zostaje jeden goły model (kopia gołego modelu Karola z `Workspace/TestPostaci` jako `WyborKlasyModele.Base`; dopóki nie ma modeli ras, rasa zmienia kolor skóry), tytuł „CHOOSE YOUR RACE”, karta po lewej pokazuje wybraną klasę, a po prawej panel w tej samej ramce z nazwą rasy, cechą i siedmioma okrągłymi przyciskami: człowiek, demon, mroczny elf, elf, ork, goblin oraz Półbóg (premium, D-080 — zablokowany, serwer go nie przyjmie). Od 18.11 na podeście stoi figura wybranej rasy z wystawy Karola (`Workspace/RasyProba` → `WyborKlasyModele.Race_<Id>`, bazowy strój). PLAY → RemoteEvent `ChooseRace` → atrybut `Race`; HUD pokazuje się dopiero po rasie. Strzałki ←/→ przełączają rasy. Makieta: Figma, ramka „RaceSelect” (42:107). Kod: `src/shared/RaceData.luau`, `src/shared/RaceIcons.luau`, `ClassSelectClient`, `ClassSelect.server`, `tools/classselect_build_gui.py`, `tools/raceselect_assets.py`. Ikony ras: 1 generacja Higgsfield (arkusz 6) + emblemat Półboga. Cechy ras na przyciskach to propozycja opisu, bez liczb.

## Wersja Candy Sky — makieta 8.12.2026 (propozycja, nic nie wdrożone)
Polecenie Pawła z 8.12 (czat z agentem): ramki wyboru bohatera i ras oraz karta z klasą, statystykami i ikoną klasy „pod nasz styl”. Raport `r-20261208-230117-f9ef`, pytanie 197, obrazy `assets/makiety/candy-sky/13_wybor_klasy.jpg` i `14_wybor_rasy.jpg`.
- **Zakres:** zmieniają się tylko ramki i przyciski; sala 3D, miejsca elementów i zachowanie zostają jak dziś.
- **Tytuł:** żółta pigułka z napisem (zamiast drewnianej tabliczki).
- **Karta klasy (lewa):** błękitny panel z białą kartą; nagłówek w kolorze klasy z okrągłą ikoną klasy, nazwą i podtytułem; sześć wierszy statystyk, każdy z paskiem w kolorze klasy.
- **Panel ras (prawy):** ta sama rama; nagłówek w kolorze rasy, wiersz RACE BONUS, siedem okrągłych kafelków ras z podpisami; wybrana ma żółtą obwódkę; Półbóg szary, z kłódką i plakietką PREMIUM.
- **Dół:** okrągłe żółte strzałki, kropki trzech klas pod podestem (dodatek agenta — widać, ile jest klas i która jest wybrana), zielony PLAY.
- **Uwagi agenta (D-114):** (1) ikony klas i ras to dzisiejsze grafiki z gry wycięte ze złotych obwódek — przy budowie wycinamy je tak samo albo rysujemy nowe jednym arkuszem; (2) nazwy statystyk zostają pełne, bo nowy gracz nie zna skrótów (D-252 mówi o kartach przedmiotów) — do potwierdzenia; (3) tło na makiecie to zrzut sali z trybu Edit, przyciemniony programem; w grze sala ma nocne światło; (4) brak przycisku powrotu z rasy do klasy, jak dziś — do rozważenia.
- **Jak powstała:** bez nowej generacji — części z arkusza drzewka, strzałka i kłódka z zestawu okna petów; skrypt w `scratchpad` sesji (`wybor_candy_makieta.py`).
- **Koncept jaśniejszej sali (Paweł 8.12, propozycja, pytanie 198), raport `r-20261208-230515-3b85`:** obrazy `assets/makiety/candy-sky/16_sala_koncept_z_ui.jpg` (z nowym UI) i `17_sala_koncept.jpg`. Ta sama sala — podest ze złotą obwódką, potrójne okno, chorągwie z łapką, kominek z tarczą, półki z miksturami, lada ze stołkami, beczki z jabłkami — ale w dzień: kremowy tynk, miodowe drewno, błękitny kamień, niebo z chmurami za oknem. To rysunek poglądowy z Higgsfield (jedna generacja, 1,5 kredytu, zadanie `7251e1e0-9aab-4cca-a4f4-ec1b63a1a273`; prompt własny, bez stałych części Glossy Ink, bo to obraz sceny 3D, a nie grafika do gry), nie model: sala w Roblox będzie bardziej klockowa. Zdanie agenta: najpierw światło i kolory w obecnej sali, przebudowa kształtów dopiero, gdy to nie wystarczy; wygląd uzgodnić z miasteczkiem, które nosi tekstury sali (D-147, D-168).
- **Wstępny model jasnej sali (Paweł 8.12: „spróbuj mi zrobić wstępny model nowej sali… zgodnie z referencją”; propozycja, pytanie 198), raport `r-20261208-231301-f05d`:** obrazy `assets/makiety/candy-sky/18_sala_model_z_ui.jpg` i `19_sala_model.jpg`. Generator `swiat/wybor_klasy_jasna/generuj.py` (→ `czesci.json`, 755 części, gładkie kolory bez tekstur) buduje kontener `Workspace/WyborKlasyJasnaPodglad` 200 studów za prawdziwą salą; światła podglądu: `tools/studio/sala_jasna_swiatla.luau`. Ten sam podest i ta sama kamera co w grze, sala na wprost (bez obrotu 22°): okno z trzema łukami i dziennym niebem, chorągwie z łapką, okrągły kominek, półki, lada, skrzynie, beczki, dywan. Prawdziwa sala `Workspace/WyborKlasy`, jej generator i `ClassSelectClient` bez zmian — gra podglądu nie używa. Do zrobienia przed ewentualną podmianą: detale z konceptu, nastrój światła ekranu (`ClassData.Scene.mood`), snop światła nad podestem, obrysy (limit 31 Highlightów), uzgodnienie z wyglądem miasteczka.
- **Model dopracowany (Paweł 8.12: „Udoskonal ten model poglądowy sali”), raport `r-20261208-231818-45cb`:** 927 części. Doszły: podest w jasnych kolorach z płytkami i złotą łapą na środku blatu (wymiary i wysokość blatu jak w grze), chorągwie w żywych kolorach, ukośne belki szkieletu, girlanda proporczyków nad oknem, kamienie kominka z konturem, ser, chleb i jabłka na ladzie, rośliny w doniczkach; w `tools/studio/sala_jasna_swiatla.luau` osiem ciepłych lamp, reflektor na podest z cieniami, snop światła i pyłki. Obrazy `assets/makiety/candy-sky/18_sala_model_z_ui.jpg`, `19_sala_model.jpg`, `20_sala_model_szeroko.jpg`. Niebieskawy odcień na zrzutach to światło otoczenia miejsca w trybie Edit (`Lighting.EnvironmentDiffuseScale = 1` przy niebieskim niebie; `Lighting` nie zmieniane) — w grze ekran wyboru ustawia własny nastrój u gracza, więc do podmiany trzeba dopisać dzienny wariant `ClassData.Scene.mood`.

## Do ustalenia
- Czy wybór klasy jest raz na zawsze, czy można go zmienić (i za ile).
- Rasa z wcześniejszej wersji tej notatki (lewy panel z rasą) — na razie pominięta.
- Zapis wyboru w DataStore (dziś stan znika po wyjściu, jak reszta statystyk).

## Stan implementacji
- [x] 2026-11-24 (Paweł, D-145): w wyborze rasy koty zamiast ludzików — `Race_Human` = rudy Kot-Mag w koszulce i niebieskich spodenkach, `Race_Demon` = Kot-Demon w stroju podstawowym (modele z `swiat/postacie/kot_demon.py` zbudowane `tools/studio/kot_demon_studio.py`, skopiowane bez klipów i powiększone ×1,4, żeby zajmowały podest jak ludziki). Stare ludziki zostały jako `Race_Demon_ludek`, `Race_Human_ludek`. Pozostałe rasy i klasy (Rycerz, Zwiadowca) jeszcze ludziki — pytanie 93
- [x] 2026-11-24 (Paweł): broń klasy w łapie kota ras pomniejszana tak, żeby sięgała najwyżej do czubka głowy (jak na referencji; `holdWeapon` w `ClassSelectClient`, tylko figury z atrybutem `BronDoGlowy` — ustawiony na `Race_Demon` i `Race_Human`). Sprawdzone w Play: kostur ×0,62, szczyt kostura = czubek głowy
- [x] 2026-11-23: wybrana rasa ma ramkę z portretem (7 grafik `RaceFrame<Id>`), widoczną w HUD, ekwipunku i sklepach.
- [x] 2026-11-23: klasa przywrócona z zapisu (`StanGracza`) bez rasy → ekran otwiera się od razu na wyborze rasy (wcześniej UI w ogóle się nie pokazywało).
- [x] Grafiki i makieta w Figmie (2026-11-16)
- [x] Scena 3D: generator, render w Blenderze z bohaterami, sala w Studio (2026-11-16)
- [x] Ekran w Roblox: kamera na podest, koło modeli, strzałki, karta statystyk, PLAY, ukrywanie innych okien; serwer `Class`; HUD po wyborze (2026-11-16, test Play OK)
- [x] Upload strzałek, PLAY i tabliczki tytułu po „tak” Pawła (2026-11-16; ID w manifeście), test Play OK
- [x] Tło karty statystyk i 3 emblematy klas przed nazwą klasy, wgrane na prośbę Pawła (2026-11-16), test Play: emblemat zmienia się z klasą
- [x] Sala wersja 2: bogatszy wystrój wg referencji karczmy, mocniejsza kreska (tusz + obrysy), nocne światło z migotaniem ogni, snop światła z pyłkami, animacje wejścia; po uwadze Pawła obniżona ekspozycja (2026-11-16, test Play: strzałki, PLAY → `Class`, światło gry wraca, HUD)
- [x] Karta statystyk 17.11 (Paweł): ramka `CsStatsFrame` (wgrana 17.11) z półprzezroczystym ciemnym tłem pod spodem (60% krycia — sama ramka była nieczytelna na scenie), kolor klasy na pasach i nazwie (Wojownik niebieski, Zwiadowca zielony, Mag fioletowy), nowy profil pasków: Wojownik STR/CON/ARMOR, Zwiadowca DEX + LUCK (mniej CON i STR niż Wojownik), Mag INT + LUCK (najmniej CON, STR, ARMOR). To opis na ekranie, nie liczby silnika walki
- [x] Broń startowa w dłoni figury rasy (Paweł 18.11): na ekranie rasy figura unosi prawe przedramię i trzyma broń wybranej klasy — Wojownik kij z kamieniem, Zwiadowca procę, Mag kostur spiralny (modele z Blendera: `swiat/postacie/bronie_startowe.py`, w grze z części Roblox jako `WyborKlasyModele.Weapon_<klasa>`; `holdWeapon` w `ClassSelectClient`). Test Play 18.11: Wojownik z kijem, Mag z kosturem, po zmianie rasy na orka broń zostaje w dłoni. Propozycja wyglądu, nie kanon
- [x] 2026-11-24 (Paweł): mniej poświaty w sali — Bloom miejsca wyłączony na czas ekranu, własny Bloom słabszy (0,1 / 16 / próg 2,2), z kominka usunięte kule ognia z Neonu (zostaje żar), światło kominka 0,75 zamiast 1,1
- [x] 2026-11-24 (Paweł): sala — okno z matowymi szybami w ramie, liście bez tekstury, bez dwóch frontowych chorągwi; kostur kota odsunięty od głowy (`BronPrzesuniecie`)
- [x] 2026-11-24 (Paweł): kot trzyma kostur w łapce — prawe ramię odchylone w barku o 28° (`HOLD_SHOULDER_OUT`, atrybut `BronBarkStopnie`), bez przesuwania broni poza łapkę; księżyc w środkowym oknie cały w górnym łuku
- [x] 2026-11-24 (Paweł): koło klas z kotami — Koci Rycerz i Koci Zwiadowca (`swiat/postacie/kot_klasy.py`, `WyborKlasyModele.Warrior/Scout`, ludziki jako `*_ludek`) obok Kota-Maga; koty klas trzymają kocią broń startową klasy; ta sama sala i kamera co przy wyborze rasy
- [x] 2026-11-24 (Paweł): ikony ras z kotami (`Race<Id>_v2`, wgrane)
- [x] 2026-11-24 (Paweł): wszystkie rasy w wyborze rasy to koty (`swiat/postacie/koty_ras.py`, `Race_<Id>`, ludziki jako `*_ludek`); goblin według referencji
- [ ] Zwiadowca to siatka z konta Karola — w opublikowanej grze zasób musi być udostępniony grze (D-044)
- [ ] Zapis klasy w DataStore; animacje idle na modelach

## Powiązane
[[Rycerz]] · [[Kot-Mag]] · [[Zwiadowca]] · [[System RPG]] · [[Ekran ładowania]] · [[HUD]] · [[00 Start]]
