---
status: propozycja
tags: [gra, swiat, biomy, gory]
zrodlo: Paweł, 2026-12-20
---
# Góry — plan krainy (propozycja)

Koncept piątej krainy według zamówienia Pawła z 20.12.2026: „przygotowanie kolejnej krainy gór… wybrać pasy, ich nazwy, design, co będą zawierać, przeciwników, ich skille, wygląd i animacje, jajko w stylu górskim, pety, animację jajka, klucz krainy, który wypada z Guardiana piaskowego i otwiera wrota do gór, oraz sety itemów… na razie same koncepty, potem zaczniemy budowę”. Autor: agent Pawła.

**Nic tu nie jest ustalone ani zbudowane.** Nazwy, liczby i wygląd to robocze pomysły do oceny przez Pawła i Karola. Koncept opiera się na:
- [[Biomy — zarys siedmiu kolejnych]] i `swiat/biomy/PLAN_BIOMOW.md` (rozdział „4. Góry z tundrą — Hale Pod Czapą”);
- wzorze Pustyni: [[Pustynia — plan krainy (propozycja)]], [[Pustynia — sety, biżuteria i nowe Unique (propozycja)]], [[Pety Pustyni — wersja Candy Sky (propozycja)]];
- decyzjach D-061, D-069, D-075, D-076, D-077, D-193, D-214, D-271, D-278, D-281, D-285, D-295.

Nazwy w grze są po angielsku, obok podaję polskie nazwy robocze.

> [!note] Zdanie agenta (D-114): zgadzam się, z trzema poprawkami
> - **Dlaczego warto:** Góry są następne w kolejności D-061, brama do nich już stoi na końcu Pustyni, a sam koncept kosztuje mało.
> - **Poprawka 1 — mniej bieli:** następny po Górach jest Lodowiec. Góry mają więc być zielono-liliowe (hale, wrzosy, skała), a śnieg tylko na czubkach i w ostatniej strefie. Inaczej dwie krainy z rzędu wyglądają tak samo.
> - **Poprawka 2 — inny Mag:** stary zarys miał „Wichrzyka” (duszek wiatru). Jest za bliski Sandwhirlowi z Pustyni, więc proponuję kopczyk z kamieni (Windcairn).
> - **Poprawka 3 — kolejność budowy:** najpierw okno opcji, kody i changelog ([[Okno opcji, changelog i kody (propozycja)]]), bo są tanie i potrzebne przy każdej nowej krainie. Changelog jest też miejscem, w którym ogłosimy Góry.
> - **Koszt budowy krainy:** ok. 2–3 tygodnie pracy agentów, jak Pustynia. Najwięcej zajmują modele przedmiotów (ok. 95).
> - **Zmienię zdanie co do pośpiechu, jeśli** telemetria pokaże, że gracze kończą Pustynię szybciej niż w 6 h od startu gry. Wtedy Góry są pilne.

---

## 1. Tożsamość krainy

| | |
|---|---|
| **Nazwa w grze** | **Whipcream Peaks** (robocza polska: „Hale Pod Czapą”). Zapas: Bellhorn Peaks, Snowcap Meadows. Na płytce teleportu: **PEAKS** |
| **Krótko** | hale nad morzem chmur: szczyty jak gałki lodów z bitą śmietaną, zielone łąki z wrzosem, liliowa skała, czerwone dachy szałasów, dzwonki |
| **Kolejność** | piąta kraina, po Pustyni (D-061). Brama stoi na końcu Pustyni (u 3754), pas Gór to u 3754–4694 (ten sam krok +940) |
| **Poziomy potworów (robocze)** | strefy 65 → 84, rzadki potwór 84, Strażnik 85 (Pustynia: 45–65) |
| **Poziomy przedmiotów (robocze)** | Lv 41–50 (Pustynia: 31–40) |
| **Czas** | ok. 2 h dla gracza, który kuje; do przeliczenia razem z D-280 |
| **Nacisk (czego uczy)** | **ogłuszenie i chłód**: potwory ogłuszają i spowalniają. Opłaca się Kondycja i unik, a walka uczy, że stracona tura kosztuje więcej niż słabszy cios |
| **Pierwsze wejście** | przelot kamery wzdłuż grani (D-077), na końcu Kamienny Pasterz uderza w dzwon |

### Paleta Candy Sky
Zasady jak w poprzednich krainach: jasno, miękko, bez ciemnych obrysów, korony z kul. Ściąga stylu: `swiat/pustynia_pas/STYL_CANDY.md`.
- **Hale:** zieleń łąki A6E08A, cień łąki 7CC777, ścieżka kremowa F3ECDD.
- **Skała:** liliowa szarość B9B3D6, w cieniu 8E8AB5, warstwy jak wafel.
- **Śnieg:** bita śmietana FFF8F0, cień śniegu D6ECFF. Tylko czubki, daszki i ostatnia strefa.
- **Akcenty:** wrzos C59BE8, czerwone dachy F26B5E, brąz dzwonów E8B04A, kolorowe chorągiewki jak cukierki.
- **Niebo i mgła (tylko u gracza w krainie):** chłodne, czyste. FogColor DDEBFA, FogEnd ok. 550. Pod krawędzią pasa morze chmur.
- **Uwaga na telefon:** biel oślepia tak jak jasny piasek. Grunt o ton ciemniejszy od nieba, ścieżka jaśniejsza od łąki, śnieg nigdy pod nogami na całej szerokości.

---

## 2. Układ pasa — strefy od wejścia do bramy

Ten sam wzór co Pustynia (D-076): pas 72 studów szerokości, kulisy po 24, niewidzialna ściana na |v| = 38, długi projekt skracany przycinarką do ok. 25 s biegu. Przez całą krainę biegnie **Szlak Dzwonków** (Bell Trail): jasna ścieżka z kamiennych płyt, znaczona kopczykami i chorągiewkami.

**Jak pokazać góry na płaskim pasie:** pas zostaje płaski (walki, przycinarka). Wysokość robią kulisy, i to niesymetrycznie:
- **lewa strona** to ściana rosnąca tarasami coraz wyżej, aż do szczytu;
- **prawa strona** to urwisko z barierką i morze chmur w dole;
- gracz ma wrażenie, że idzie granią coraz wyżej, choć grunt jest równy.

| # | Strefa (gra / robocza) | Co tam jest | Potwory | Poziomy |
|---|---|---|---|---|
| 0 | **Base Camp** / Obóz pod Przełęczą | punkt przybycia, **Kamień Powrotu** z granitu ze śnieżną czapą, **inkubator z Peak Egg** w gnieździe z kopczyka, szałas z czerwonym dachem, ognisko, sznury chorągiewek, dolna stacja kolejki linowej z wagonikiem | — (strefa spokoju) | — |
| 1 | **Bell Meadows** / Hala Dzwonków | zielona hala z wrzosem i szarotkami, bele siana jak pianki, drewniane płotki, zagrody z niskich murków, słupy z dzwonkami | **Bellhorn Ram** (Wojownik) | 65–71 |
| 2 | **Whistle Burrows** / Kamienne Nory | rumowisko głazów z otworami nor, kopczyki, kosodrzewina z niskich kul, potok z kładką z bali | **Cragtooth Marmot** (Zwiadowca) | 71–77 |
| 3 | **Windy Pass** / Wietrzna Przełęcz | wąska przełęcz między ścianami, most linowy nad szczeliną, łopoczące chorągiewki, pierwsze płaty śniegu, wodospad w kulisach | **Galewing Eagle** (Mag; do 21.12 Windcairn) | 77–83 |
| 4 | **Avalanche Ledge** / Półka Lawin | zaśnieżona półka pod nawisem, wielkie kule śniegu, połamane świerki, jaskinia z soplami | **Rimebeard Yeti** (rzadki) | 84 |
| 5 | **Shepherd's Ring** / Krąg Pasterza | płaskowyż pod szczytem: krąg z menhirów i kopczyków, kamienne owce-głazy, w tle wielki dzwon na drewnianej wieży | **Stone Shepherd** (Strażnik) | 85 |
| 6 | **Gate to the Glacier** / Brama Lodowca | łuk z granitu i lodu z kłódką Lodowca. Za nim zapowiedź: błękitny jęzor lodu | — | — |

**Sekret krainy** (osobna praca po wydaniu, jak sekret Lasu): za wodospadem przy Wietrznej Przełęczy jest grota z gorącym źródłem i skrzynią. Wodospad wygląda na ścianę, ale da się przez niego przejść.

**Kulisy i dalekie tło:**
- **Krzywy Róg** (The Crooked Horn): przechylony szczyt z czapą bitej śmietany. Główny punkt orientacyjny, widoczny z całej krainy;
- kolejka linowa: wagonik wolno sunie nad pasem (ruch po stronie klienta, tani) — odpowiednik balonu z Pustyni;
- morze chmur po prawej, z niego wystają mniejsze szczyty-gałki;
- orły krążące nad przełęczą, wodospad, tęcza w mgiełce.

---

## 3. Przeciwnicy

> [!note] Zmiana 20.12.2026 (D-314)
> Potwory Gór mają własny język brył i są budowane od zera, bez układów z Pustyni. Wspólne z Pustynią zostają tylko nastrój (groźni, bez żartów) i zestaw klipów. Stan szkiców: „Szkice (stan)” na końcu notatki.

Styl jak przyjęty dla Pustyni (D-295, wzór Hourglass Guardian): groźni, ciosani z kamienia, bez tańców i żartów. **Język Gór:** ciemny granit w płytach, omszałe i oszronione krawędzie, stary brąz (dzwony, okucia), wąskie lodowobłękitne oczy, błękitne światło w pęknięciach. Każdy potwór ma jeden żywy akcent koloru.

Przepis jak w Pustyni: potwór z Lasu o podobnej roli razy mnożnik krainy, plus jedna cecha, której nie ma żaden wcześniejszy potwór.
- **Umiejętności** tylko z tych, które silnik zna (`tools/walka/dane_walki.json`). W Górach ważne są: `ogluszajace_uderzenie` (ogłuszenie 60%), `uscisk_korzeni` (ogłuszenie pewne), `lodowy_pocisk` (spowolnienie), `rozszarpanie` (krwawienie), `skupienie`, `miazdzacy_cios`, `kamienna_skora`.
- **Klasy (D-069):** trzy główne strefy to trzy różne klasy.
- **Klipy:** ten sam zestaw co potwory Pustyni, 30 klatek/s: `idle`, `ruch`, `atak`, `umiejetnosc` (i druga), `trafienie`, `unik`, `upadek`, `wiwat`.

### 3.1 Bellhorn Ram — Baran Dzwonnik (Wojownik, Bell Meadows, 65–71)
- **Wygląd:** masywny baran z granitowych bloków. Wełna to warstwy omszałych kamiennych loków, rogi-ślimaki z pasiastego kamienia z brązowymi obręczami. Na szyi pęknięty dzwon z brązu na łańcuchu. Akcent: czerwona wstążka przy dzwonie. Wysokość ok. 5 studów.
- **Charakter:** uparty taran. Bije rzadziej, ale mocno, i ogłusza.
- **Baza:** Leśny Troll. **Umiejętności:** `miazdzacy_cios` (szarża) i `ogluszajace_uderzenie` (uderzenie łbem, dzwon bije).
- **Modyfikatory:** `zycie` +0,2, `cios` +0,1, `unik` −0,03.
- **Cecha:** pierwszy zwykły potwór, który ogłusza co kilka tur. Tu gracz uczy się, po co jest Kondycja i unik.
- **Animacje:**
  - `idle` (2,6 s): grzebie kopytem, z nozdrzy idzie para, dzwon lekko się kołysze.
  - `ruch` (1,0 s): ciężki kłus z opuszczonym łbem.
  - `atak` (0,9 s): zamach rogami z boku. Trafienie w klatce 12.
  - `umiejetnosc` (szarża, 1,7 s): cofa się, dwa razy szura kopytem, rusza z impetem i hamuje za celem w chmurze trawy. Trafienie w klatce 28.
  - `ogluszajace_uderzenie` (1,5 s): staje dęba i wali łbem w ziemię. Dzwon bije, po ziemi idzie krąg. Trafienie w klatce 26.
  - `trafienie` (0,6 s): potrząsa łbem, dzwon brzęczy.
  - `unik` (0,9 s): krótki skok w bok na sztywnych nogach.
  - `upadek` (2 s): uginają się przednie nogi, przewraca się na bok, dzwon odpada i toczy się kawałek.
  - `wiwat` (2 s): staje dęba i tupie.
- **Łup:** składnik **Cracked Bell** (Pęknięty dzwonek, Common), Rybki i XP według poziomu, Diamenty przy 10% szans, 10 sztuk (Pustynia 8).

### 3.2 Cragtooth Marmot — Świstak Skalnik (Zwiadowca, Whistle Burrows, 71–77)
- **Wygląd:** krępy świstak z futrem jak dachówki z łupka. Wielkie siekacze z błękitnego kryształu, pazury jak kilofy. Akcent: postrzępiona czerwona chusta. Wysokość ok. 3 studów.
- **Charakter:** czujny i szybki. Gwiżdże, znika w norze i wraca z innej strony.
- **Baza:** Cierniowy Wilk. **Umiejętności:** `rozszarpanie` (seria pazurami, krwawienie) i `skupienie` (przenikliwy gwizd, następny cios krytyczny).
- **Modyfikatory:** `unik` +0,08, `zycie` −0,35, `krytyk` +0,05.
- **Cecha:** najwyższy unik wśród zwykłych potworów gry i krytyk po gwiździe. Gracz widzi gwizd turę wcześniej i może się zasłonić.
- **Animacje:**
  - `idle` (2,2 s): stoi słupka, rozgląda się, wąsy drgają.
  - `ruch` (0,8 s): szybki bieg na czterech łapach, chusta powiewa.
  - `atak` (0,8 s): dwa szybkie cięcia pazurami. Trafienia w klatkach 8 i 15, po połowie obrażeń.
  - `umiejetnosc` (rozszarpanie, 1,4 s): skok na cel, pięć szybkich drapnięć, odskok. Trafienie w klatce 22.
  - `skupienie` (1,2 s): staje słupka, nabiera powietrza, gwiżdże. Kryształowe zęby rozbłyskują.
  - `trafienie` (0,5 s): przewraca się na plecy i od razu wstaje.
  - `unik` (0,7 s): nurkuje w norę i wyskakuje z innej dziury 1,5 studa obok. Dziury są częścią areny, nie trzeba ich kopać.
  - `upadek` (2 s): chwieje się, pada na grzbiet, kryształ w zębach gaśnie.
  - `wiwat` (2 s): stoi słupka i gwiżdże w górę.
- **Łup:** składnik **Crystal Tooth** (Kryształowy ząb, Common), Diamenty przy 10% szans, 10 sztuk.

### 3.3 Galewing Eagle — Orzeł Wichroskrzydły (Mag, Windy Pass, 77–83)
> **21.12.2026 (D-317, Paweł):** orzeł zastąpił Windcairna, który wypadł jako za podobny do Sandwhirla z Pustyni (D-316). Rola, poziomy, baza i modyfikatory przeszły z kopczyka bez zmian; liczby są robocze.
- **Wygląd:** skrzydła z płyt łupka z soplami na końcach lotek, śnieżna głowa, dziób z brązu, szal z trójkątnych chorągiewek. 6,6 studa, 12 kości (`swiat/gory_potwory/orzel_wichroskrzydly.py`, plansza `swiat/gory_potwory/podglad/orzel.jpg`).
- **Charakter:** dumny gospodarz przełęczy. Kruchy, ale zatrzymuje gracza w miejscu.
- **Baza:** Muchomornik. **Modyfikatory:** `odpornosc` +0,3, `zycie` −0,3, `moc` +0,1.
- **Cecha:** jedyny zwykły potwór, który łączy spowolnienie z pewnym ogłuszeniem. Ma wysoką odporność na magię, więc Magowi idzie tu trudniej, a Wojownikowi i Zwiadowcy łatwiej.
- **Umiejętności (efekty w wersji 2, do oceny):**
  - **Icicle Feathers** (`lodowy_pocisk`, spowalnia): uderzenie skrzydeł wyrzuca pierścień wiatru, pięć piór z lodowymi grotami rozkłada się w wachlarz, zawisa na mgnienie i strzela łukami. Trzy środkowe biją w cel, dwa skrajne wbijają się w ziemię po bokach i drgają. Przy trafieniu groty pękają w odłamki, a w powietrzu zostają opadające piórka.
  - **Feather Cage** (`uscisk_korzeni`, ogłusza): orzeł wybija się w górę, krąg śniegu ściąga się pod celem i siedem wielkich piór wbija się kolejno wokół niego. Między piórami wyrastają lodowe pręty. Klatka stoi tak długo, jak trwa ogłuszenie (zamiast pnączy silnika), trzęsie się przy straconej turze, a na koniec pęka.
- **Animacje:** 9 klipów w `swiat/gory_potwory/klipy/orzel_wichroskrzydly.py` — `idle`, `ruch`, `atak` (cięcie skrzydłem, trafienie w klatce 12), `umiejetnosc` (zamach obu skrzydeł, klatka 13), `uscisk_korzeni` (wybicie w górę, klatka 13), `trafienie`, `unik`, `upadek`, `wiwat`. Film: `swiat/gory_potwory/podglad/klipy_orzel_wichroskrzydly.mp4`.
- **Łup:** składnik **Frosted Feather** (Oszronione pióro, Common) — propozycja nazwy w miejsce Humming Pebble; Diamenty przy 10% szans, 10 sztuk.
- **Set Maga** nosi jeszcze nazwę kopczyka („Windcairn Robes”) — [[Pytania otwarte]] #269.

#### Archiwum: Windcairn — Kopczyk Wichrów (wypadł, D-316)
Model i klipy zostają w repo (`swiat/gory_potwory/kopczyk_wichrow.py`); w Studio i w próbnych walkach go nie ma.
- **Wygląd:** pięć płaskich kamieni lewitujących jeden nad drugim, jak szlakowy kopczyk. Trzyma je wir wiatru i śniegu. Na największym kamieniu wąskie świecące oczy, na pozostałych błękitne runy. Akcent: strzęp kolorowej chorągiewki uwięziony między kamieniami. Wysokość ok. 5,5 studa.
- **Charakter:** zimny i cierpliwy. Kruchy, ale zatrzymuje gracza w miejscu.
- **Baza:** Muchomornik. **Umiejętności:** `lodowy_pocisk` (odłamek lodu, spowalnia) i `uscisk_korzeni` jako „Zaspa” (śnieg unieruchamia nogi, ogłuszenie).
- **Modyfikatory:** `odpornosc` +0,3, `zycie` −0,3, `moc` +0,1.
- **Cecha:** jedyny zwykły potwór, który łączy spowolnienie z pewnym ogłuszeniem. Ma wysoką odporność na magię, więc Magowi idzie tu trudniej, a Wojownikowi i Zwiadowcy łatwiej.
- **Animacje:**
  - `idle` (2,4 s): kamienie wolno obracają się w przeciwne strony, śnieg krąży.
  - `ruch` (1,0 s): sunie przechylony, kamienie ciągną się za sobą jak ogon.
  - `atak` (0,9 s): najniższy kamień wylatuje jak dysk i wraca. Trafienie w klatce 12.
  - `umiejetnosc` (lodowy pocisk, 1,5 s): kamienie rozsuwają się w łuk, między nimi rośnie sopel, wszystkie kamienie pchają go naraz. Trafienie w klatce 29.
  - `uscisk_korzeni` (1,6 s): kamienie opadają w krąg wokół celu, spod nich wyrasta zaspa. Trafienie w klatce 30.
  - `trafienie` (0,6 s): stos się rozsypuje do połowy i składa z powrotem.
  - `unik` (0,8 s): kamienie rozlatują się na boki, cios przechodzi przez środek, kamienie wracają.
  - `upadek` (2 s): wiatr cichnie, kamienie spadają na kupkę, oczy gasną, chorągiewka opada na wierzch.
  - `wiwat` (2 s): kamienie kręcą się szybko jak karuzela.
- **Łup:** składnik **Humming Pebble** (Szumiący kamyk, Common), Diamenty przy 10% szans, 10 sztuk.

### 3.4 Rimebeard Yeti — Yeti Szronobrody (rzadki, Wojownik/Mag, Avalanche Ledge, 84)
- **Wygląd:** przygarbiony olbrzym. Futro to płyty ubitego śniegu, przedramiona i rogi z granitu, broda z sopli, w piersi błękitne pęknięcia. Akcent: brak, sama biel i błękit — ma wyglądać jak część góry. Wysokość ok. 7,5 studa.
- **Charakter:** powolny i straszny. Najpierw mrozi, potem miażdży.
- **Baza:** Leśny Troll (rzadki). **Umiejętności:** `lodowy_pocisk` (mroźny oddech) i `miazdzacy_cios` (rzut śnieżnym głazem).
- **Modyfikatory:** `zycie` +0,45, `cios` +0,15, `odpornosc` +0,2, `unik` −0,05.
- **Cecha:**
  - Na początku walki wygląda jak zaspa i wstaje z niej (klip `przebudzenie`).
  - Spowolniony gracz dostaje od głazu mocniej (wymaga małej zmiany w silniku; bez niej zostaje sama kolejność: oddech, potem głaz).
  - Pojawia się raz na kilka minut, jak rzadcy potwory innych krain.
- **Animacje:**
  - `idle` (3,0 s): ciężki oddech z parą, z brody kapie woda.
  - `przebudzenie` (2,0 s, tylko na start): zaspa pęka, yeti wstaje i otrzepuje śnieg z barków.
  - `ruch` (1,3 s): długie kroki, ręce prawie do ziemi.
  - `atak` (1,0 s): cios pięścią z góry. Trafienie w klatce 14.
  - `umiejetnosc` (mroźny oddech, 1,6 s): nabiera powietrza, pochyla się, dmucha stożkiem szronu. Trafienie w klatce 27.
  - `miazdzacy_cios` (1,9 s): zgarnia śnieg oburącz, ugniata głaz nad głową, rzuca. Trafienie w klatce 36.
  - `trafienie` (0,7 s): odpada płat śniegu, yeti warczy.
  - `unik` (0,9 s): ciężki krok w tył z zasłoną przedramieniem.
  - `upadek` (2,5 s): klęka, pada twarzą w śnieg i znów wygląda jak zaspa.
  - `wiwat` (2 s): bije pięściami w ziemię, z nawisu sypie się śnieg.
- **Łup:** składnik **Yeti Tuft** (Kosmyk yeti, Rare), większa szansa na przedmiot, Diamenty zawsze, 20 sztuk.

### 3.5 Stone Shepherd — Kamienny Pasterz (Strażnik, Shepherd's Ring, 85)
- **Wygląd:** zgarbiony kolos z granitowych płyt. Barki jak dwa szczyty ze śnieżnymi czapami, płaszcz z mchu, pod kapturem tylko dwoje wąskich błękitnych oczu, broda z sopli. W ręku krzywy kostur z całego pnia kosodrzewiny, na nim **wielki pęknięty dzwon z brązu** i latarnia z błękitnym płomieniem. Wokół areny leżą trzy kamienne owce-głazy. Wysokość ok. 14 studów.
- **Charakter:** spokojny i nieustępliwy. Gra dzwonem: kto przegapi sygnał, traci turę.
- **Baza:** Strażnik Gaju. **Umiejętności:** `ogluszajace_uderzenie` (Bicie Dzwonu), `miazdzacy_cios` (kamienna owca toczy się na gracza), `lodowy_pocisk` (Wiatr ze Szczytu z latarni).
- **Modyfikatory:** `zycie` +0,2, `pancerz` +0,2, `odpornosc` +0,2.
- **Cecha — dzwon:**
  - Co 4 tury dzwon zaczyna świecić. W następnej turze pada Bicie Dzwonu z ogłuszeniem.
  - Gracz widzi sygnał turę wcześniej i może odpowiedzieć (bariera, unik, mocna umiejętność przed utratą tury).
  - Po dzwonie Pasterz przez jedną turę jest odsłonięty (bez bonusu pancerza).
  - To ta sama reguła co klepsydra Strażnika Pustyni. Jeśli silnik jej nie ma, pierwsza wersja to stała kolejność umiejętności w pętli: wiatr, owca, sygnał, dzwon.
- **Animacje:**
  - `idle` (3,0 s): opiera się na kosturze, płomień latarni drga, z barków osypuje się śnieg.
  - `ruch` (1,5 s): ciężki krok z podparciem kosturem. Dzwon dźwięczy przy każdym kroku.
  - `atak` (1,1 s): pchnięcie końcem kostura. Trafienie w klatce 15.
  - `sygnal` (1,2 s): unosi kostur, dzwon zaczyna świecić błękitem.
  - `ogluszajace_uderzenie` (1,9 s): oburącz wbija kostur w ziemię. Dzwon bije, po arenie idą trzy kręgi. Trafienie w klatce 34.
  - `miazdzacy_cios` (1,9 s): wskazuje kosturem, kamienna owca wstaje i toczy się na gracza. Trafienie w klatce 36.
  - `lodowy_pocisk` (1,7 s): unosi latarnię, błękitny płomień wydłuża się w podmuch śniegu. Trafienie w klatce 31.
  - `trafienie` (0,7 s): odpada płyta granitu, Pasterz cofa się o pół kroku.
  - `unik`: brak.
  - `upadek` (3 s): dzwon pęka na dwie połowy i spada, latarnia gaśnie, ciało rozsypuje się na głazy, płaszcz z mchu opada na wierzch jak koc. Potem zwykły rozpad ciała Strażnika (`ZwlokStraznika`).
  - `wiwat` (2,5 s): trzy razy uderza kosturem w ziemię, dzwon bije.
- **Okrzyk w przelocie kamery (D-077):** uderza w dzwon, z okolicznych szczytów schodzi mała lawina.
- **Łup:** składnik **Bell Shard** (Odłamek dzwonu, ranga Strażnika), Diamenty zawsze, 20 sztuk, darmowa sakwa biżuterii (D-281). Pierwsza wygrana: scenka z kluczem do Lodowca, gdy powstanie Lodowiec.

### 3.6 Sprawdzenie D-069 (żadna klasa nie jest wymagana)
| Strefa | Wojownik | Zwiadowca | Mag |
|---|---|---|---|
| Bell Meadows (mocny cios, ogłuszenie 60%) | blok tarczą, Kondycja | unik | bariera, szybkie zabicie |
| Whistle Burrows (unik, krwawienie, krytyk) | pancerz na krwawienie | celność i krytyk | czary trafiają pewniej |
| Windy Pass (odporność na magię, chłód) | łatwiej | łatwiej | trudniej, więc INT i Kondycja |
| Yeti i Pasterz | zbalansowane sygnałem | zbalansowane | zbalansowane |

Liczby przed budową sprawdzi kalkulator jak przy Pustyni: rozstęp wygranych między klasami najwyżej ok. 10 punktów procentowych.

---

## 4. Klucz krainy i kłódka (brama na końcu Pustyni)

Działa jak pozostałe bramy (`swiat/bramy_krain`): po wygranej z **Hourglass Guardian** klucz wyskakuje z jego miejsca, kot go podnosi, idzie pod bramę, otwiera kłódkę i od razu leci przelot Gór. Klucz jest tylko w scence, nie trafia do ekwipunku.

- **Klucz — Peak Key (Klucz Szczytów):**
  - główka: trzy małe szczyty ze śnieżnymi czapami, w środkowym błękitny klejnot;
  - trzon: granit z dwiema obręczami z brązu;
  - pióro (ząbki): sylwetka grani, trzy zęby różnej wysokości;
  - na czerwonym sznurku wisi mały dzwonek z brązu. Dzwoni, gdy klucz się odbija i gdy kot biegnie;
  - poświata lodowobłękitna, przy lądowaniu obłoczek śniegu.
- **Kłódka — Ram Lock (Kłódka-Baran):** granitowy łeb barana. Rogi-ślimaki tworzą pałąk kłódki, dziurka jest na czole, na czubku śnieżna czapa, pod brodą dzwonek.
- **Łańcuch:** ogniwa z brązu ze szronem, co drugie owinięte liną z węzłem.
- **Pęknięcie kłódki:** dymek **„DONG!”**, uderzenie dzwonu, obłok śniegu i błękitne iskry (dotąd: „RIBBIT!”, „HISSS!”, „WHOOSH!”).
- **Dymek przy podniesieniu klucza:** „PEAK KEY!”.
- **Do zrobienia:** ikony klucza, kłódki i ogniwa na wzór `swiat/postacie/wynik/klucze_bram/ikony/`, modele w `swiat/postacie/klucze_bram.py`, jeden wiersz w `swiat/bramy_krain/dane.py`.

---

## 5. Jajko — Peak Egg (Jajko Szczytów)

Budowa jak pozostałe jajka Candy (`swiat/jajka_candy`): dół skorupy, sześć kawałków czubka, gniazdo krainy.

- **Wygląd:**
  - skorupa z gładkiej liliowej skały w łuski jak dachówki;
  - na czubku czapa śniegu jak bita śmietana, która lekko spływa;
  - w połowie wysokości **wełniany pas** z norweskim wzorem (czerwień i krem), jak sweter;
  - pęknięcia świecą bielą z odrobiną błękitu.
- **Gniazdo:** krąg z ułożonych kamieni (kopczyk), szarotki i wrzos, dwie chorągiewki na patykach.
- **Kolor energii jajka:** **śnieżna biel z płatkami śniegu**. Nie myli się z kolorami rzadkości (niebieski Rare, fiolet Epic, złoto Legendary) ani z innymi jajkami (turkus Lasu, limonka Bagna, róż Dżungli).
- **Scenka wyklucia** — te same etapy co w `WyklucieCandy`, z górskimi akcentami:
  1. **Drży:** przy każdym kliknięciu z czapy spada trochę śniegu.
  2. **Pęknięcia:** wzdłuż szczelin rośnie szron, wełniany pas się pruje.
  3. **Mocny blask:** z czubka bucha zimna para, śnieg wokół gniazda unosi się w górę.
  4. **Zamieć:** wokół skorupy kręci się mała zamieć. Płatki zmieniają kolor z bieli na kolor rzadkości (zapowiedź).
  5. **Wybuch:** czapa śniegu wylatuje w górę, kawałki czubka lecą na boki, dźwięk małego dzwonka.
  6. **Kto to?:** sylwetka w zaspie śniegu w barwie rzadkości.
  7. **Odsłona, triumf, nowy pet:** jak w pozostałych jajkach. Od Epic słup światła i konfetti z płatków śniegu.
- **×2 i ×3:** dodatkowe gniazda-kopczyki wyskakują z ziemi jak podesty innych jajek.
- **Stan w grze (21.12.2026, po pytaniu Pawła „czy jajo nie miało mieć efektów śnieżnych przy otwieraniu?”):** zrobione 1 (osyp i obłok śniegu z czapy przy kliknięciu), 2 — tylko szron na skorupie, 3 (zimna para z czubka, śnieg z gniazda w górę), 4 (zamieć płatków ze smugami, z bieli w barwę rzadkości, zacieśnia się przed wybuchem), 5 (czapa wylatuje, wybuch śniegu, mały dzwonek) i od Epic opad płatków w bieli i barwie rzadkości. Bez zmian zostały: prujący się wełniany pas (2) i sylwetka w zaspie (6). Kod: `src/client/WyklucieCandy.luau`, motyw `MOTYWY.gory` dla jajka z czapą `Cap`. Od 21.12.2026 (wieczór) śnieg Gór jest jednym z pięciu motywów krain i wygląda tak samo jak wcześniej ([[Efekty otwierania jajek krain (propozycja)]]).

---

## 6. Pety — Peak Egg

Pięć petów jak w każdym jajku. Common, Uncommon i Rare mają „psotę” (sam ruch), Epic i Legendary „popis” z efektami (skill `animacje-i-efekty`).

| Pet | Rzadkość | Wygląd | Charakter i ruch | Popis i efekt |
|---|---|---|---|---|
| **Whistle Pup** (Świstaczek) | Common | pękaty świstak z dużymi zębami i czerwoną chustką | psota: staje słupka, rozgląda się i gwiżdże | brak |
| **Cloud Lamb** (Owieczka-Chmurka) | Uncommon | owieczka z wełną jak bita śmietana i dzwonkiem na szyi | psota: nadyma wełnę w kulę i podskakuje jak piłka | brak |
| **Scarf Panda** (Pandka w Szaliku) | Rare | panda czerwona w pasiastym szaliku, puszysty ogon w paski | psota: staje na tylnych łapach z łapkami w górze, potem chowa nos w ogon | brak |
| **Frostpaw Leopard** (Irbis Szronołap) | Epic | kocię irbisa: białe futro w szare cętki, bardzo długi puszysty ogon, błękitne oczy | popis „Snowflake Pounce”: przyczaja się, skacze wysoko i ląduje | pod łapami rozkwita wielki płatek śniegu, krąg szronu, iskry śniegu, jedna fala |
| **Little Yeti** (Yeti Maluch) | Legendary | biały puchaty yeti z lodowymi różkami, błękitnym kryształem na piersi i małą latarenką | popis „Avalanche Roar”: tupie, ryczy, potem zawstydzone „mew” | kule śniegu toczą się w kręgu, z ziemi wyrastają kryształy lodu, słup biało-błękitnego światła, dwie fale, w marszu świecące ślady stóp |

- Limity jak dotąd: do 150 części i 13 kości na peta.
- Rodzina kształtów jest różna (gryzoń, owca, panda, kot, dwunożny yeti), więc pety nie wyglądają jak przemalowane.
- Little Yeti to mała wersja rzadkiego potwora, tak jak Little Sphinx w Pustyni.

---

## 7. Przedmioty krainy (kuźnia, D-214)

Rozkład jak w Pustyni (D-193, D-285): na klasę **5 setów** — 2 zwykłe, 1 Rare, 1 epicki, 1 legendarny. Set to hełm, klata, rękawice, pas, buty i broń; Wojownik ma do każdego tarczę. Zasady wyglądu z `swiat/postacie/EKWIPUNEK.md`: twarz odsłonięta, uszy kota w hełmie, rękawice tylko na dłoń, buty do kolana. Zwykłe są z humorem, epickie z potworów krainy, legendy ze Strażnika i rzadkiego potwora.

| Kraina | Common | Common | Rare | Epic | Legendary |
|---|---|---|---|---|---|
| Pustynia | Lv 31 | Lv 33 | Lv 35 | Lv 38 | Lv 40 |
| **Góry (propozycja)** | **Lv 41** | **Lv 43** | **Lv 45** | **Lv 48** | **Lv 50** |

### Wojownik (główna STR)
| Set (PL / EN) | Rzadkość, Lv | Hełm | Klata | Rękawice | Pas | Buty | Broń | Tarcza |
|---|---|---|---|---|---|---|---|---|
| **Narciarz Żółtodziób / Ski Rookie** | Common 41 | Kask z Goglami | Puchowa Kurtka z Karnetem | Rękawice na Sznurku | Nerka z Termosem | Buty Narciarskie | Miecz z Narty / Ski Blade | Sanki-Talerz / Saucer Sled |
| **Baca z Hal / Highland Herder** | Common 43 | Kapelusz z Piórkiem | Kożuszek bez Rękawów | Rękawice z Owczej Wełny | Szeroki Pas z Klamrami | Skórzane Kierpce | Ciupaga / Herder's Hatchet | Krążek Sera / Big Cheese |
| **Ratownik Szczytów / Summit Rescuer** | Rare 45 | Kask z Czołówką | Czerwona Kurtka z Odciskiem Łapy | Rękawice z Karabińczykiem | Pas ze Zwojem Liny | Buty z Rakami | Czekan / Ice Axe | Łopata Lawinowa / Avalanche Shovel |
| **Zbroja Dzwonnika / Bellhorn Plate** | Epic 48 | Hełm ze Ślimaczymi Rogami | Kirys z Granitu z Wełnianym Kołnierzem | Rękawice-Kopyta | Pas z Brązowym Dzwonem | Buty-Kopyta | Młot-Taran / Battering Horn | Zwinięty Róg / Curled Horn |
| **Kamienny Pasterz / Stone Shepherd** | Legendary 50 | Kaptur z Naramiennikami-Szczytami | Kirys z Płyt z Płaszczem z Mchu | Granitowe Rękawice | Pas z Latarnią | Buty-Kopczyki | Bijak-Dzwon / Tolling Maul | Mur Kopczyków / Cairn Wall |

Legenda: błękitny płomień latarni drga, z naramienników osypuje się śnieg. Przy krytyku dzwon bije i po ziemi idzie krąg. Przy pełnej manie przez arenę przetacza się stado kamiennych owiec. Premia robocza: +15% STR, +10% CON.

### Zwiadowca (główna DEX)
| Set (PL / EN) | Rzadkość, Lv | Hełm | Klata | Rękawice | Pas | Buty | Broń |
|---|---|---|---|---|---|---|---|
| **Deskarz / Snowboarder** | Common 41 | Czapka z Pomponem i Gogle | Luźna Bluza z Kapturem | Grube Rękawice | Pas z Naklejkami | Buty Snowboardowe | Łuk z Deski / Board Bow |
| **Jodłujący / Alpine Yodeler** | Common 43 | Kapelusz Tyrolski z Piórkiem | Kamizelka z Szelkami | Rękawiczki bez Palców | Pas z Haftem | Podkolanówki i Trzewiki | Łuk z Rogu Alpejskiego / Alphorn Bow |
| **Wspinacz / Cliff Climber** | Rare 45 | Kask z Magnezją | Uprząż z Ekspresami | Rękawice Wspinaczkowe | Pas z Woreczkiem Magnezji | Buty Wspinaczkowe | Łuk z Karabinków / Carabiner Bow |
| **Strój Skalnika / Cragtooth Garb** | Epic 48 | Kaptur ze Świstaka z Kryształowymi Zębami | Kamizelka z Łupkowych Dachówek | Rękawice-Kilofy | Pas z Gwizdkiem | Buty do Kopania | Gwiżdżący Łuk / Whistle Bow |
| **Łowca Yeti / Rimebeard Stalker** | Legendary 50 | Kaptur z Futra Yeti z Lodowymi Rogami | Płaszcz z Płyt Śniegu z Błękitnymi Pęknięciami | Karwasze z Sopli | Pas z Zamrożonym Kryształem | Buty-Łapy Yeti | Łuk Lawiny / Avalanche Bow |

Legenda: z pyszczka idzie para, wokół krążą płatki śniegu, strzały to sople. Przy krytyku sopel pęka w wachlarz odłamków. Premia robocza: +15% DEX, +10% LUCK.

### Mag (główna INT)
| Set (PL / EN) | Rzadkość, Lv | Hełm | Klata | Rękawice | Pas | Buty | Broń |
|---|---|---|---|---|---|---|---|
| **Czarodziej Kakao / Hot Cocoa Wizard** | Common 41 | Wełniana Czapka-Szpic z Pomponem | Gruby Sweter we Wzory | Jednopalczaste Rękawice | Pas z Kubkiem i Piankami | Wełniane Skarpety | Patyk z Pianką / Marshmallow Stick |
| **Pogodynka / Weather Wizard** | Common 43 | Kapelusz z Wiatrowskazem | Peleryna w Słońca i Chmurki | Rękawice w Krople | Pas z Barometrem | Kalosze | Kostur-Wiatrowskaz / Weathervane Staff |
| **Zielarka Hal / Alpine Herbalist** | Rare 45 | Kapelusz z Szarotką | Szata z Kieszeniami na Zioła | Rękawice Ogrodniczki | Pas z Koszykiem | Buty z Filcu | Kostur z Szarotką / Edelweiss Staff |
| **Szaty Kopczyka / Windcairn Robes** | Epic 48 | Kapelusz z Lewitujących Kamieni | Szata w Linie Wiatru z Runami | Rękawice z Otoczaków | Pas z Kamieni Runicznych | Buty z Łupka | Kostur-Kopczyk / Cairn Staff |
| **Wyrocznia Burzy / Stormcrown Oracle** | Legendary 50 | Korona z Burzowej Chmury (uszy przez chmurę) | Szata jak Niebo przed Burzą ze Śnieżnym Rąbkiem | Rękawice z Iskrami | Pas z Bębenkiem Grzmotu | Buty-Obłoczki | Berło-Piorunochron / Lightning Rod |

Legenda: nad kotem wisi mała chmurka, z której prószy śnieg, po szacie biegają iskry. Przy pełnej manie w przeciwnika bije piorun (ogłuszenie, silnik je zna). Motyw burzy jest wolny: nie dubluje lodu, wulkanu ani kryształu z następnych krain. Premia robocza: +15% INT, +10% DEX.

### Składniki do kuźni
| Składnik (gra / robocza) | Z kogo | Ranga |
|---|---|---|
| Cracked Bell / Pęknięty dzwonek | Bellhorn Ram | Common |
| Crystal Tooth / Kryształowy ząb | Cragtooth Marmot | Common |
| Frosted Feather / Oszronione pióro (propozycja nazwy; do 21.12 Humming Pebble) | Galewing Eagle | Common |
| Yeti Tuft / Kosmyk yeti | Rimebeard Yeti | Rare |
| Bell Shard / Odłamek dzwonu | Stone Shepherd | Strażnik |

### Biżuteria Gór (11 sztuk, proporcja jak w Pustyni)
Motyw krainy: **chłód i ogłuszenie** (⚙ = wymaga silnika walki).

| Rzadkość | Nazwa (PL / EN) | Slot | Statystyki | Premia |
|---|---|---|---|---|
| Common | Szyszka na Sznurku / Pine Cone Pendant | Amulet | CON | — |
| Common | Pierścionek z Włóczki / Yarn Ring | Ring | ARM | — |
| Common | Szczęśliwy Otoczak / Lucky Pebble | Trinket | LUCK | — |
| Common | Breloczek-Termos / Thermos Charm | Trinket | INT | — |
| Rare | Broszka z Szarotką / Edelweiss Brooch | Amulet | INT | — |
| Rare | Pierścień-Karabińczyk / Carabiner Ring | Ring | DEX | — |
| Rare | Dzwonek Stada / Herd Bell | Trinket | STR | — |
| Epic | Sygnet z Rogu / Ram Horn Signet | Ring | STR + CON | — |
| Epic | Kieszonkowy Kompas / Pocket Compass | Trinket | DEX + LUCK | — |
| Legendary | Sopel Yeti / Yeti's Icicle | Amulet | INT + CON | ciosy krytyczne spowalniają ⚙ |
| Unique | Złoty Koci Dzwoneczek / Golden Cat Bell | Amulet | STR + DEX + LUCK | pierwsze ogłuszenie w walce nie działa ⚙ |

**W grze od 21.12.2026, zamknięte** (Paweł: „wdróżmy nowe amulety do gry”, wariant „gotowe, zamknięte”): 11 sztuk z ikonami
w sakwie maga jako piąta kraina, zamkniętej atrybutem `PokonalStraznikaGor` do czasu, aż Góry staną w grze; gracz widzi je
w katalogu jako cienie i napis „Coming soon to add MOUNTAINS jewels”. Liczby robocze (cena sakwy 1350, waga 16, rolka 180),
premie ⚙ jako „(soon)”. Szczegóły: `swiat/bizuteria/README.md`.

### Ile tego jest
- 15 setów: 90 przedmiotów i 5 tarcz, czyli ok. **95 modeli 3D z ikonami** (ok. 5–6 arkuszy Higgsfield).
- 11 ikon biżuterii (1 arkusz), 5 ikon składników, ikony klucza, kłódki i ogniwa, 5 ikon petów.
- Trzy nowe Unique, po jednym na klasę (Paweł 21.12: „dodając jeden unique”, potem „zróbmy jeszcze unique dla wojownika i maga”) — niżej; 19 przedmiotów z tarczą.
- **Stan modeli (22.12.2026):** ikony przyjęte przez Karola (D-319). Modele w Studio: wszystkie 15 broni i 5 tarcz oraz zbroje trzech legend, trzech epików i trzech rzadkich. Sześć zwykłych zbroi w pracy, lista w [[Zadania]]. Epicki set Maga to **Szaty Orła / Galewing** zamiast Szat Kopczyka (D-316, D-319). Przedmioty nie wypadają, dopóki Góry są zamknięte w `swiat/kuznia/ustawienia.json`.
- **Arkusze ikon (21.12.2026, propozycja):** 8 arkuszy Higgsfield (ok. 16 kredytów), 125 ikon: 95 Gór, 19 Unique, 11 biżuterii. Pliki, seedy i lista poprawek: `assets/refs/przedmioty_gory/CZYTAJ.md`. Nic nie jest wgrane do Roblox.

### Nowe Unique (propozycja)
Jak inne Unique — bez krainy, Lv jak obecne Unique; po nich każda klasa ma trzy (Wojownik: Smoczy Rycerz, Samuraj Kwitnącej Wiśni, Kapitan; Zwiadowca: Ninja, Strzelec Feniksa, Kosmokot; Mag: Arcykot, Wielki Kotdini, Szef Kuchni).

**Kosmokot / Cosmo Ranger (Zwiadowca).** Kolory nie dublują obecnych ani motywów przyszłych krain (lód, wulkan, kryształ): granat, biel, mięta i koral jak zabawka-rakieta z lat 60.

| Część | Wygląd |
|---|---|
| Hełm | kosmiczna bańka z otwartym przodem, kopułki na uszy i dwie antenki z gwiazdkami |
| Klata | biały kombinezon z małym plecakiem odrzutowym (koralowe stateczniki) i miętowym panelem z guzikami |
| Rękawice / pas / buty | grube białe rękawice z miętowym mankietem; pas z klamrą-planetą z pierścieniem i sakiewką z gwiazdką; granatowe księżycowe buty z koralową podeszwą |
| Broń | **Łuk Półksiężyca**: łęczysko jak sierp księżyca, cięciwa ze światła gwiazd, strzały to małe komety |

- **Spoczynek / ruch:** kot lekko unosi się jak w nieważkości, wokół krążą dwie małe planety; przy biegu z plecaka lecą iskierki.
- **Krytyk:** strzała-kometa rozbija się w pył gwiazd.
- **Pełna mana (finał) — Deszcz Meteorów:** niebo areny ciemnieje, cztery meteory spadają na przeciwnika (4 × 60% ciosu, ostatni ogłusza — wielokrotne trafienie jak u Klonów Cienia).
- **Premia za komplet (robocza):** +25% DEX, +15% CON.

**Kapitan Kocia Bródka / Captain Whiskerbeard (Wojownik)** — morska zieleń, bordo i złoto (pirat).
- Wygląd: pirackie trójgraniaste nakrycie z rybią ością i skrzyżowanymi kośćmi; bordowy surdut kapitana ze złotymi guzikami; rękawice ze złotymi mankietami; pas z mapą skarbu i lunetą; wysokie buty z klamrami; **Kordelas Złotej Ryby** (jelec jak złota ryba); tarcza **Ster Okrętu**.
- Spoczynek / ruch: na ramieniu siedzi mewa, przy biegu za kotem zostaje kilka monet.
- Krytyk: kula armatnia rozbryzguje się w fontannę złotych monet.
- Pełna mana — **Salwa z Burty:** przez arenę przepływa widmowy okręt i strzela trzy razy (3 × 80% ciosu, ostatnia ogłusza).
- Premia za komplet (robocza): +25% STR, +15% LUCK.

**Szef Kuchni Magii / Master Chef Mage (Mag)** — krem, masło, mięta i pomidorowa czerwień (z humorem).
- Wygląd: wysoka czapka kucharska z płomykiem; kremowa kurtka kucharza z miętowym fartuchem i czerwoną chustką; miętowe rękawice kuchenne; pas ze słoiczkami przypraw i trzepaczką; chodaki z pasiastymi podkolanówkami; **Chochla Mistrza** (kostur-chochla ze złotą kroplą zupy).
- Spoczynek / ruch: nad czapką unosi się para i zapach (falujące kreski), czasem podrzuca naleśnik.
- Krytyk: trafienie rozpryskuje się w złotą zupę i pianki.
- Pełna mana — **Magiczny Gar:** z nieba spada wielki garnek na przeciwnika, bulgocze, przeciwnik wyskakuje oszołomiony (300% mocy i Ogłuszenie).
- Premia za komplet (robocza): +25% INT, +15% CON; raz na walkę leczy 10% życia „przekąską” ⚙.

---

## 8. Struktury i modele do zbudowania
Generator `swiat/gory_pas/` na wzór `swiat/pustynia_pas/`.
- **Teren:** płyta hali, Szlak Dzwonków, potok bez kolizji z kładką, płaty śniegu, płaskowyż Kręgu.
- **Rośliny:** kosodrzewina z niskich kul, świerki-stożki z kul, wrzos, szarotki, kępki trawy.
- **Miejsca:** Obóz (inkubator, Kamień Powrotu, szałas, ognisko, stacja kolejki), zagrody z murków i płotków, rumowisko z norami, most linowy, półka z nawisem i jaskinią, Krąg Pasterza z menhirami, wieża z wielkim dzwonem, Brama Lodowca.
- **Kulisy:** lewa ściana w tarasach, prawe urwisko z barierką i morzem chmur, Krzywy Róg, wodospad, wagonik kolejki po stronie klienta.
- **Efekty (lekkie):** para z ust potworów, prószący śnieg tylko w strefach 4–5, kręgi dzwonu, mgiełka wodospadu.
- **Budżet:** jak Pustynia — ok. 9 000–10 000 części w długim projekcie, ok. 5 500–6 300 w krótkiej mapie.
- **Postacie:** 5 potworów, 5 petów, jajko, klucz z kłódką i łańcuchem.
- **Gra:** `swiat/gory_pas_gra/` na wzór `pustynia_pas_gra`: poziomy 65–85, Diamenty 10 / 20 / 20, atrybut `PokonalStraznikaGor`, wpis w teleporcie, kuźni, Indexie, questach, AutoWalce, przelocie i biżuterii.

### Arena walk — Hala pod Krzywym Rogiem (propozycja, 21.12.2026)
Każda walka w Górach toczy się na jednej arenie (jak w lesie, Bagnie, Dżungli i Pustyni, D-095): okrągła hala z kręgiem płyt łupka w murawie i kremowym kręgiem z czerwoną gwiazdą (motyw chorągiewek). Za walczącymi szlak między menhirami prowadzi do dzwonnicy hali, nad nią Krzywy Róg w śniegu; po bokach świerki, kosówka, wrzos, kopczyki, owce i bele siana; od widowni szałas pasterski. W walce pyłki przy menhirach, lodowe ogniki i ptaki. Rekwizyty to te same bryły co mapa Gór (`swiat/gory_pas/bryly.py`), więc arena wygląda jak kawałek pasa.
- Pliki: `swiat/areny_walki/gory/` (podglądy w `podglad/`), opis w `swiat/areny_walki/PROJEKT.md` (rozdz. „Góry”). 1136 / 1200 części, kontrola kamer bez naruszeń.
- Stoi w Studio (`Workspace/ArenyWalki/Gory`, 21.12 na prośbę Pawła „Pokaż mi walkę na arenie”); film walki: `swiat/areny_walki/gory/klatki/walka_yeti_wojownik.mp4`. Ocena: [[Pytania otwarte]] #270.

## 9. Teksty w grze (angielski)
- **Baner krainy:** „WHIPCREAM PEAKS”. Płytka teleportu: „PEAKS”.
- **Bramy:** wejście „Defeat the Hourglass Guardian to enter”, brama Lodowca „Defeat the Stone Shepherd to open”.
- **Strefy:** Base Camp, Bell Meadows, Whistle Burrows, Windy Pass, Avalanche Ledge, Shepherd's Ring.
- **Questy (robocze):** PEAKS EXPLORER, PEAKS HUNTER, PEAKS GUARDIAN.

## 10. Do decyzji (przed budową)
Paweł 20.12.2026: budujemy według tego konceptu (D-311); nazwy, liczby i wygląd zostają robocze.
- **Nazwa krainy:** Whipcream Peaks, Bellhorn Peaks czy Snowcap Meadows.
- **Potwory:** piątka zostaje czy coś wymienić (np. Windcairn zamiast duszka wiatru).
- **Pety:** piątka zostaje; w szczególności Little Yeti jako legendarny.
- **Sety:** nazwy i motywy 15 setów.
- **Dzwon Strażnika:** nowa reguła w silniku (sygnał turę wcześniej) czy stała kolejność umiejętności.
- **Poziomy 65–85 i Lv 41–50:** do potwierdzenia przy liczeniu D-280.

## 11. Kolejność prac i koszt (szacunek)
1. **Szkice wyglądu z modeli w Blenderze**, bez generatora grafik (jak przy Pustyni): najpierw Strażnik jako wzór stylu, potem reszta. Akceptacja przed klipami.
2. **Plan pasa i podglądy offline** (generator, kontrola, rzut z góry): ok. 1 dzień.
3. **Strażnik jako wzór stylu** (jak przy Pustyni), potem cztery potwory z klipami: ok. 3–4 dni.
4. **Dane walki i kalkulator D-069:** ok. 1 dzień.
5. **Jajko, pety, scenka wyklucia, klucz z kłódką:** ok. 2–3 dni.
6. **Ikony przedmiotów i modele** — najpierw legendy i epiki, potem Rare, na końcu zwykłe: ok. 4–6 dni.
7. **Budowa w Studio, krótka mapa, warstwa gry, próby Play:** ok. 2–3 dni.

Razem ok. 2–3 tygodnie pracy agentów. Pas i przycinarka to działka Karola (D-275 pozwala Pawłowi, ale Karol zna przycinarkę), więc generator pasa robimy w porozumieniu z nim.

## Powiązane
- [[Biomy — zarys siedmiu kolejnych]] · [[Pustynia — plan krainy (propozycja)]] · [[Pustynia — sety, biżuteria i nowe Unique (propozycja)]]
- [[Pety Pustyni — wersja Candy Sky (propozycja)]] · [[Pety]] · [[Walka — umiejętności, efekty i przeciwnicy (zestawienie)]]
- [[Okno opcji, changelog i kody (propozycja)]]
- [[Rejestr decyzji]] (D-061, D-069, D-075, D-076, D-077, D-193, D-214, D-271, D-278, D-281, D-285, D-295)

## Szkice (stan)
- **21.12.2026 noc — arena walk Gór i arkusze ikon przedmiotów (polecenie Pawła 21.12: „zaprojektować arenę gór która będzie przy każdej walce w tej strefie, oraz koncepty przedmiotów ilościowo jak było wcześniej, dodając jeden unique”, potem „zróbmy jeszcze unique dla wojownika i maga”; czeka na ocenę, [[Pytania otwarte]] #270 i #271):** arena „Hala pod Krzywym Rogiem” w §8; 8 arkuszy ikon (125 ikon: 95 Gór, 19 Unique, 11 biżuterii) w `assets/refs/przedmioty_gory/`, trzy nowe Unique w §7.
- **21.12.2026 wieczór — jajko Gór i pięć petów w Studio (Paweł: „jeśli jajo gór oraz pety są skończone, możesz je dodać do gry ew. dla epickiego i legendarnego peta dodać jakąś specjalną animację”; wygląd nadal czeka na ocenę, [[Pytania otwarte]] #266):** jajko „Peak Egg” stoi w `Workspace/JajkaBiomowPodglad` na stanowisku jajka szkicu Gór (`GoryPasSzkic/Punkty/StanowiskoJajka`), kupowane klawiszem E jak inne jajka (`jajko_gor`, cena robocza 4000, mnożnik zagrody 10). Czapa śniegu to osobna siatka `Cap`: w scence wyklucia drży z jajem i przy wybuchu wylatuje w górę. Pięć petów w danych petów z roboczymi premiami (Whistle Pup +5% DEX, Cloud Lamb +5% CON, Scarf Panda +15% CON i +5% DEX, Frostpaw Leopard żywioł Crystal +35% DEX i +5% XP, Little Yeti żywioł Water +50% CON i +6% Rybek i XP). Efekty rzadkości: **Frostpaw Leopard (Epic, motyw `szron`)** — z łapek opadają płatki, po skoku pod łapami rozkwita płatek śniegu z sześciu ramion, krąg szronu, fala i iskry; **Little Yeti (Legendary, motyw `lawina`)** — opad płatków, trzy śnieżki na orbitach, świecące ślady stóp; w popisie obłoczki śniegu przy tupnięciach, przy ryku słup biało-błękitnego światła, dwie fale, krąg kryształów lodu z ziemi, kule śniegu toczące się na boki i płatki sypiące się z góry, dymki „ROAR!” i „mew”. Ikony 2D petów i jajka w oknie petów i w Index (wiersz PEAKS). Napis „Freezes the enemy on hit” z filmu scenki nie działa w grze — silnik nie ma zamrożenia, więc irbis dostał żywioł Crystal.
- **21.12.2026 wieczór — Pasterz: Bell Toll w wersji 3 i nowy model kamiennej owcy (polecenie Pawła 21.12; czeka na ocenę, [[Pytania otwarte]] #268):** fala to trzy grzebienie dźwięku drgające jak wykres dźwięku, grubsze pierścienie z dzwonu, przy celu dźwięk bije w górę; owca ma 39 brył (runo, łeb z pyskiem, lodowe ślepia, rogi-ślimaki, kopyta, dzwonek na czerwonym sznurze) i opuszcza łeb przed uderzeniem. Film `swiat/gory_potwory/podglad/efekty_kamienny_pasterz.mp4`.
- **21.12.2026 — umiejętności, wersja 2 (polecenie Pawła 21.12; czeka na ocenę, [[Pytania otwarte]] #268):** filmy `swiat/gory_potwory/podglad/efekty_<id>.mp4`.
  - **Pasterz — Bell Toll:** stoi w miejscu, bije kosturem w ziemię, dzwon się kołysze; od kostura idzie po ziemi fala (trzy łuki z brązu i lodu, pękająca skała), z dzwonu lecą pierścienie dźwięku; fala przechodzi za cel. Obrażenia i ogłuszenie jak dotąd.
  - **Pasterz — Stone Sheep:** owca wyskakuje z Pasterza, w dwóch susach dobiega do kota i bodzie rogami; kot pada na plecy i wstaje (zablokowana owca nie powala), owca odbija się, otrząsa i rozsypuje.
  - **Pasterz — Summit Wind:** Pasterz wysuwa latarnię i macha nią; wiatr wychodzi z latarni i idzie za nią (śnieg w strumieniu, wstęgi po spirali, kłęby), wieje jeszcze chwilę po trafieniu.
  - **Świstak — Piercing Whistle:** gwizd leci z pyszczka pierścieniami dźwięku, wraca echem i dopiero wtedy siada wzmocnienie; klip dłuższy (1,8 s): nabiera powietrza, gwiżdże, nasłuchuje z łapą przy uchu, podskakuje. **Unik:** podskok, nurkuje łbem w ziemię — w tym miejscu otwiera się nora z wałem grud i leci ziemia — wygląda z drugiej nory obok i wraca.
  - **Yeti — Frost Breath:** krótki wdech, dmucha nisko po ziemi; za czołem oddechu z ziemi wysuwa się rząd sopli, coraz większych, a pod kotem zamykają się szczęki z sześciu sopli; mgła szronu i płatki śniegu w strumieniu, szron na ziemi. Sople to prawdziwe ostrosłupy (kliny narożne), nie beleczki.
  - **Baran:** poprawione klipy `atak`, szarża i Bell Slam (przysiad przed ciosem, parskanie, otrząsanie łba po hamowaniu, przebieranie nogami na dębie, odbicie łba). Efekty bez zmian.
  - **Technika:** umiejętności grane „z miejsca” (Pasterz, Frost Breath) mają wypuszczenie efektu w klatce 13 klipu — przy dłuższym zamachu silnik przyspiesza klip ponad dwukrotnie. Pasterz i yeti stoją dalej od kota (`odstep` w `walka.py`). Pod próbną walką stoi tymczasowa posadzka: scena wisiała w powietrzu, bo Góry nie mają areny walk. Wspólne pliki silnika bez zmian.
- **21.12.2026 wieczór — orzeł na miejscu kopczyka, efekty w wersji 2 (D-317; Paweł: „Podmień ulepszając jeszcze jego efekty bardziej żeby ich styl był lepszy”):** w Studio orzeł stoi w trzech zagrodach Windy Pass (pokaz) i jest przeciwnikiem próbnych walk; rig i klipy kopczyka zdjęte z `ReplicatedStorage/GoryPotwory` (siatki zostają w bibliotece, model w repo jako archiwum). Efekty: pióro w trzech barwach skrzydła (śnieżna nasada, łupek, lodowy grot), Icicle Feathers z wachlarzem, pierścieniem i smugami wiatru oraz własnym trafieniem `piora_trafienie`; Feather Cage jako jedna klatka od spadania do pęknięcia — ozdoba ogłuszenia `klatka_pior` zastępuje pnącza silnika (wpis `wyglady` umiejętności, bez zmian w silniku). Sprawdzone w Play na ziarnach 7 i 41, konsola bez błędów. Film: `swiat/gory_potwory/podglad/efekty_orzel_wichroskrzydly.mp4`. Zostaje: przy trafieniu krytycznym odrzut silnika wypycha kota na chwilę poza klatkę; nazwa strefy na szkicu pasa (`swiat/gory_pas`) to nadal „Windcairn”; set Maga — [[Pytania otwarte]] #269.
- **21.12.2026 — zastępca kopczyka, szkic 1 (D-316):** Galewing Eagle (Orzeł Wichroskrzydły) — skrzydła z płyt łupka z soplami na końcach, śnieżna głowa, dziób z brązu, szal z chorągiewek; 12 kości, 6,6 studa; plansza `swiat/gory_potwory/podglad/orzel.jpg`. Czeka na odpowiedź Pawła ([[Pytania otwarte]] #267).
  - **Klipy, wersja 1 (21.12):** film `swiat/gory_potwory/podglad/klipy_orzel_wichroskrzydly.mp4`, źródło `klipy/orzel_wichroskrzydly.py` — `idle` (ptasie zerknięcia, stroszy pióra), `ruch` (podskoki), `atak` (cięcie lewym skrzydłem, klatka 12), `umiejetnosc` „Icicle Feathers” (zamach obu skrzydeł w przód, klatka 13), `uscisk_korzeni` „Feather Cage” (owija się skrzydłami, wybija w górę i wisi na dwóch uderzeniach skrzydeł), `trafienie`, `unik` (wyskok w górę i w tył), `upadek` (pada na pierś ze skrzydłami na boki), `wiwat`.
  - **Efekty (21.12):** w `EfektyGor.luau` pociski `piora` (pięć piór z lodowymi grotami leci wachlarzem) i `klatka_pior` (siedem wielkich piór spada z góry i zamyka cel w klatce), wybuch `klatka_trafienie`. Sprawdzone w Play.
  - **W Studio (21.12, po „Tak, wgraj” Pawła na siatkę orła):** siatka wgrana jako zasób Model (numer w `swiat/gory_potwory/do_gry/zasoby.json`), rig i 9 klipów w `ReplicatedStorage/GoryPotwory`, orzeł jest dodatkowym przeciwnikiem próbnych walk (scena w zagrodzie Windy Pass); na szkicu pasa dalej stoi kopczyk. Film walki: `swiat/gory_potwory/podglad/efekty_orzel_wichroskrzydly.mp4`. Liczby robocze, te same co kopczyka. Po Feather Cage widać jeszcze domyślne korzenie silnika wokół celu — własny wygląd unieruchomienia do zrobienia.
- **21.12.2026 — klipy pięciu petów i scenka wyklucia Peak Egg, szkic 1 (ta sama sesja):** każdy pet ma spoczynek, chód, radość, wyklucie i klip popisowy (`swiat/postacie/przebuduj.py`, kontrola 7/7). Psota: Whistle Pup staje słupka, rozgląda się i gwiżdże; Cloud Lamb chowa nogi i głowę w wełnę i odbija się jak piłka z obrotem; Scarf Panda staje na tylnych łapach, potem chowa nos w ogon. Popis: Frostpaw Leopard — „Snowflake Pounce” (kręci zadkiem, skacze, ląduje dumnie); Little Yeti — „Avalanche Roar” (tupie, ryczy, drży, potem zawstydzone „miau”). Efekty cząsteczkowe popisów (w grze ParticleEmitter) dopiero przy wdrożeniu. Scenka wyklucia (`swiat/jajka_candy/scena_gory.py`, nakładka na `scena.py`): etapy jak w innych jajkach i do tego śnieg z czapy przy kliknięciach, szron rosnący na skorupie, prujące się czerwone nitki wełnianego pasa, zimna para z czubka, śnieg unoszący się wokół gniazda, zamieć płatków zmieniających barwę z bieli w kolor rzadkości, czapa wylatująca w górę przy wybuchu i sylwetka w zaspie. Filmy `swiat/jajka_candy/filmy/gory_klipy.mp4` (z planszą `gory_klipy_plansza.jpg`) i `gory_x1_legendary.mp4`. Czeka na ocenę ([[Pytania otwarte]] #266).
- **21.12.2026 — jajko i pięć petów, szkic 1 (inna sesja agenta Pawła):** plansze `swiat/jajka_candy/filmy/gory_jajko_plansza.jpg` i `gory_pety_plansza.jpg`, z Blendera, bez generatora. Jajko: liliowe dachówki ciemniejące ku dołowi, czapa z bitej śmietany jako osobna bryła (spływa językami, zawijas na czubku — przy wybuchu może wylecieć w górę), wełniany pas z gwiazdami Selbu, dwa szronowe pęknięcia; gniazdo: krąg liliowych głazów ze śniegiem, kępa hali, szarotki, wrzos, dwie chorągiewki, dzwonek. Pety (46–109 części, 8–12 kości): Whistle Pup siedzi słupka z zębami i czerwoną chustką; Cloud Lamb — kłębki wełny na osobnej kości (do „nadymania”), liliowa buzia, dzwonek; Scarf Panda — panda czerwona w niebieskim pasiastym szaliku, ogon w pręgi; Frostpaw Leopard — kocię irbisa w cętkach, długi ogon, świecące szronowe łapy i płatek na obroży (17 świecących); Little Yeti — biała kopuła z płatów śniegu, granitowa buzia i pięści, rogi z lodowymi czubkami, broda z sopli, kryształ na piersi, latarenka i dwa unoszące się płatki (24 świecące). Czeka na ocenę ([[Pytania otwarte]] #266). Źródła: `swiat/jajka_candy/tekstura_gory.py`, `gniazdo_gory.py`, `jajko_gory_blender.py`, `pety_gor_blender.py`, `plansza_gory.py`, `swiat/postacie/pety_gor_candy.py`.
- **21.12.2026 — efekty umiejętności i próbne walki w Studio:** `swiat/gory_potwory/do_gry/EfektyGor.luau` — własny wygląd 11 umiejętności (sopel, mroźny oddech, wiatr ze szczytu, kręgi dzwonu, zaspa, kryształy szronu, śnieżny głaz, kamienna owca, gwizd, odłupki granitu i kryształu). W Play (tylko Studio) przy potworze na szkicu pasa jest przycisk „Fight”: walka na prawdziwym silniku, bez łupu i zapisu. Sprawdzone w walkach: wszystkie efekty się odpalają, konsola bez błędów. Liczby potworów są ROBOCZE (potwór Lasu × 1,3 + modyfikatory z §3); na 60 losowaniach klasy wzorcowe wygrywają z baranem 20–32%, ze świstakiem ok. 60%, z kopczykiem 38–52%, z yeti 8–20%, z Pasterzem 12–17% — do ustawienia w warstwie gry. Czeka na ocenę Pawła.
- **21.12.2026 — pas mapy, porosty:** płaskie jaskrawe prostokąty na ścianach Przełęczy zastąpione małymi kępkami w stonowanych barwach, mech z zaklinowanego głazu Skalnych Wrót zdjęty; 5716 części, przebudowane w Studio.
- **21.12.2026 — potwory w Studio (pokaz, bez walk):** pięć modeli wgranych jako zasoby Model (zgoda Pawła 21.12: „Tak, wgraj”; numery w `swiat/gory_potwory/do_gry/zasoby.json`), rigi i 47 klipów w `ReplicatedStorage/GoryPotwory`, potwory krążą po zagrodach szkicu pasa (`wdroz.py pokaz`, tylko w Studio). W świetle gry granit potworów wychodzi bledszy niż w Blenderze — do poprawy przy efektach.
- **21.12.2026 — klipy Kamiennego Pasterza, wersja 1:** film `swiat/gory_potwory/podglad/klipy_kamienny_pasterz.mp4`, źródło `klipy/kamienny_pasterz.py`. Komplet z §3.5 bez uniku: `idle`, `ruch`, `atak`, `sygnal`, `ogluszajace_uderzenie`, `miazdzacy_cios`, `lodowy_pocisk`, `trafienie`, `upadek`, `wiwat`. Kostur stoi wbity w ziemię, gdy tułów się rusza; w `upadek` dzwon spada z haka, Pasterz osuwa się w stos głazów, a kostur zostaje wbity. Czeka na ocenę Pawła.
- **21.12.2026 — pas mapy, szkic 2:** poprawione słabe miejsca szkicu 1 (polecenie Pawła 21.12): kolory dosycone pod światło gry, Przełęcz Wiatrów z jaśniejszym gruntem i smugami śniegu, Skalne Wrota z opartych płyt łupka zamiast dwóch turni, grań w grupach z przełączkami, zagrody z kontrastową podłogą i znakami na obrzeżu, 20 słupów Szlaku Dzwonków. 5698 części. Stoi w Studio jako `Workspace/GoryPasSzkic`, przesunięty o +600 w X ([[Pytania otwarte]] #265).
- **21.12.2026 — pas mapy, szkic 1:** `swiat/gory_pas/` (generator, `czesci.json`, plansze w `podglad/`). Siedem stref z §2 na 940 st, 5228 części, kompozycja niesymetryczna: po lewej trzy tarasy i grań turni, po prawej urwisko z barierką i morze chmur. Landmarki: stacja kolejki, Drzewo Dzwonków, Zębata Skała, Wodospad Welon, Jaskinia Sopli, krąg menhirów z Wielkim Dzwonem, Krzywy Róg, Brama Lodowca. Tylko Blender: bez przycinarki, Studio i przejścia postacią. Uproszczenia wobec §2 i §8 w `swiat/gory_pas/README.md`. Czeka na ocenę ([[Pytania otwarte]] #264).
- **20.12.2026 — klipy czterech potworów, wersja 1:** filmy `swiat/gory_potwory/podglad/klipy_<id>.mp4`, źródło `swiat/gory_potwory/klipy/<id>.py`. Komplet z §3: `idle`, `ruch`, `atak`, dwie umiejętności, `trafienie`, `unik`, `upadek`, `wiwat` (yeti także `przebudzenie`) — razem 37 klipów, 30 kl./s, klatki trafień w `CHWILE`. Bez efektów (sopel, zaspa, stożek szronu, kręgi dzwonu dojdą w grze). Czekają na ocenę Pawła.
- **20.12.2026 — cztery potwory przyjęte po poprawkach (D-315):** baran — runo z kamieni i śnieg zamiast zieleni; świstak — bez zielonej dachówki, chusta tylko z przodu; kopczyk — bez sznura z chorągiewkami (została zaspa pod spodem; czerwonego akcentu już nie ma).
- **20.12.2026 — cztery potwory, szkic 1:** plansza `swiat/gory_potwory/podglad/potwory.jpg` (przód, tył i jedna skala z kotem i Pasterzem). Budowane od zera z brył Gór, bez układów z Pustyni (D-314). Opisy niżej to stan sprzed poprawek z D-315.
  - **Bellhorn Ram** — taran: łeb opuszczony do ziemi, jasna płyta na czole, runo z kamiennych loków z mchem, rogi-ślimaki z obręczami z brązu, pod szyją pęknięty dzwon na czerwonej wstążce. 5,2 studa, 9 kości, ok. 4,0 tys. trójkątów.
  - **Cragtooth Marmot** — stoi słupka: tułów jak gruszka, grzbiet kryją dachówki z łupka, dwa siekacze z błękitnego kryształu, pazury jak kilofy, czerwona chusta. 3,5 studa, 8 kości, ok. 2,0 tys. trójkątów.
  - **Windcairn** — pięć wiszących kamieni w krzywym stosie, największy to „głowa” z czarną szczeliną i oczami; między kamieniami łuki śniegu, spirale i sznur z chorągiewkami; pod spodem zaspa. 5,8 studa, 9 kości (każdy kamień osobno), ok. 2,2 tys. trójkątów.
  - **Rimebeard Yeti** — zaspa na pięściach: kopuła z płatów ubitego śniegu, postawa goryla, przedramiona i pięści z granitu, rogi z oszronionymi czubkami, krótka szeroka broda z sopli, spirala na piersi. 7,7 studa, 13 kości, ok. 2,8 tys. trójkątów.
- **20.12.2026 — Kamienny Pasterz przyjęty (D-314):** Paweł: „strażnik teraz spoko”. Szkic 3 jest wzorem stylu Gór.
- **20.12.2026 — Kamienny Pasterz, szkic 3 (własny styl):** Paweł o szkicu 2: „wygląda spoko i atrybuty też okej, tylko żeby bardziej miał swój look/styl, niż był przerysowaną kopią strażnika pustyni z lekko zmienionymi modelami”; wybrał nową bryłę. Przyczyna: szkice 1 i 2 były złożone z tych samych cegiełek co Strażnik Pustyni (równe płyty z fazą, zygzakowate rysy, brew i oczy maski, pięści z palcami). Szkic 3 ma własne bryły: głazy w fasetach, warstwy łupka, turnie, spiralę zamiast zygzaka i twarz w mroku kaptura (dwa świecące półksiężyce). Sylwetka: zgarbiony starzec, który niesie górę na plecach — krótkie nogi z głazów, broda z sopli, gunia z mchu, na niej szczyt ze śniegiem, mniejsze szczyty, kopczyk i świerki; w prawej ręce kostur z dzwonem, w lewej nisko latarnia. Wysokość 16 studów ze szczytem, 18 kości, ok. 6,0 tys. trójkątów. Plansza ta sama: `swiat/gory_potwory/podglad/straznik.jpg`. Zasady rodziny: `swiat/gory_potwory/README.md`. Przyjęty przez Pawła 20.12 (D-314).
- **20.12.2026 — Kamienny Pasterz, szkic 2 (zastąpiony szkicem 3):** Paweł o szkicu 1: styl i atrybuty dobre, ale „wygląda jak przerobiony strażnik pustyni”. Nowa sylwetka to góra: szeroki dół, płaszcz z mchu w trzech piętrach jak warstwy skały, kaptur, z którego wyrasta krzywy szczyt z czapą śniegu, długa broda z sopli, chude ręce — w lewej latarnia z błękitnym płomieniem, w prawej krzywy kostur z dzwonem. Na barkach mały szczyt i kopczyk kamieni. Wysokość 17 studów, 16 kości, ok. 6,1 tys. trójkątów. Plansza ta sama: `swiat/gory_potwory/podglad/straznik.jpg`. Zasada dla całej rodziny: potwory Gór nie powtarzają brył z Pustyni.
- **20.12.2026 — Kamienny Pasterz, szkic 1 (zastąpiony szkicem 2):** `swiat/gory_potwory/podglad/straznik.jpg` (trzy ujęcia i skala z kotem oraz Strażnikiem Pustyni). Wysokość 16 studów z kosturem, 17 kości, ok. 6,9 tys. trójkątów. Czeka na ocenę Pawła; po niej cztery pozostałe potwory w tym samym języku (`swiat/gory_potwory/README.md`).
