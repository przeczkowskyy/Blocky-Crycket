---
status: propozycja
tags: [gra, przedmioty, zestawy, rzadkość, unique, biżuteria, pustynia]
źródło: "prośba Pawła w Claude Code 2026-12-16 („zaproponuj sety przedmiotów dla pustyni dla 3 klas z takim rozłożeniem jak dla poprzednich, biżuterię na ten biom i po jednym dodatkowym Unique dla każdej klasy”); nazwy, wygląd i liczby — agent"
---
# Pustynia — sety, biżuteria i nowe Unique (propozycja)

> [!info] W skrócie
> - **Rozkład jak w Bagnie i Dżungli** (D-193, D-285): na klasę **5 setów** — 2 zwykłe (Common), 1 Rare (najwyższy zwykły), 1 epicki, 1 legendarny. Set = hełm, klata, rękawice, pas, buty i broń; Wojownik ma do każdego setu tarczę.
> - **Biżuteria:** jak lista 33 sztuk (D-271), tylko w małej skali — **11 sztuk Pustyni** w proporcji 4 Common / 3 Rare / 2 Epic / 1 Legendary / 1 Unique, rozłożonych na naszyjniki, pierścienie i talizmany.
> - **Unique:** po jednym nowym na klasę, bez krainy (jak Smoczy Rycerz, Ninja i Arcykot) — pula rośnie z 3 do 6.
> - Wszystko to propozycja: nazwy, wygląd i liczby są robocze. Opiera się na [[Pustynia — plan krainy (propozycja)]] (punkt 4) i porządkuje go.

## 1. Skąd ten rozkład
- **„3 Common, 3 Rare, 2 Epic, Legendary, Unique” to nie sety, tylko biżuteria:** na każdy typ 4 Common, 3 Rare, 2 Epic, 1 Legendary i 1 Unique ([[Biżuteria — szkatułki, lista i łączenie duplikatów]]).
- **Sety na klasę w krainie:** 3 zwykłe + 1 epicki + 1 legendarny (D-193). Od D-285 najwyższy zwykły jest Rare. W katalogu wygląda to tak:

| Kraina | Common | Common | Rare | Epic | Legendary |
|---|---|---|---|---|---|
| Bagno | Lv 11 | Lv 13 | Lv 15 | Lv 18 | Lv 20 |
| Dżungla | Lv 21 | Lv 23 | Lv 25 | Lv 28 | Lv 30 |
| **Pustynia (propozycja)** | **Lv 31** | **Lv 33** | **Lv 35** | **Lv 38** | **Lv 40** |

- **Unique nie należą do krainy** (Paweł 2.12): mają własną pulę, ten sam poziom co obecne (Lv 30).
- **Premie za komplet** (`swiat/postacie/premie_setow.py`, główna / druga statystyka): Common 8% / 6% (Las 5/3, Bagno 6/4, Dżungla 7/5), Rare 10% / 7%, Epic 10% / 6%, Legendary 15% / 10%, Unique 25% / 15%. Uwaga: wg tego wzoru Rare Pustyni dogania epicki — do strojenia przy D-280.
- **Statystyki części:** reguła katalogu jak w Bagnie i Dżungli (stopień krainy × 1,15 dla epika, × 1,25 dla legendy). Brakuje stopnia Pustyni w `sklep_przedmioty.json` — dochodzi razem z serią.

## 2. Sety Pustyni
Zasady wyglądu jak zawsze (`swiat/postacie/EKWIPUNEK.md`): twarz odsłonięta, uszy kota w hełmie, rękawice tylko na dłoń, buty do kolana, broń z jednym chwytem. Zwykłe — z humorem (jak Flisak czy Turysta z Maczetą), epickie — z potworów krainy (jak Leśny Troll czy Kłodokłap), legendy — ze Strażnika i rzadkiego potwora. ✔ = nazwa już jest w planie krainy.

### Wojownik (główna STR)
| Set (PL / EN) | Rzadkość, Lv | Hełm | Klata | Rękawice | Pas | Buty | Broń | Tarcza |
|---|---|---|---|---|---|---|---|---|
| **Piaskownicowy Rycerz / Sandbox Knight** | Common 31 | Hełm z Wiaderka (łopatka jak pióropusz) | Napierśnik z Foremek (rybka, gwiazdka) | Rękawice Ogrodowe | Pas z Grabkami | Kalosze z Piaskiem | Miecz-Łopatka / Spade Sword | Sitko do Piasku ✔ |
| **Kaktusowy Zabijaka / Cactus Brawler** | Common 33 | Hełm z Doniczki z Kaktusikiem | Kirys z Opuncji (kolce jak białe kropki) | Rękawice Bokserskie z Kolcami | Pas z Kwiatkami Pustyni | Buty z Kaktusowych Kulek | Kaktusowa Maczuga ✔ | Plaster Opuncji / Prickly Pear Pad |
| **Strażnik Karawany / Caravan Guard** ✔ | Rare 35 | Turban-Hełm z Szalem | Kamizelka z Płytkami w Paski | Rękawice z Liny | Pas z Sakiewkami i Bukłakiem | Sandały z Cholewą | Szabla Karawany ✔ | Skorupa Żółwia Wydm ✔ |
| **Pancerz Skarabeusza / Scarab Plate** ✔ | Epic 38 | Hełm-Pancerzyk z Czułkami-Kulkami | Kirys z Połówek Pancerza (karmel, turkusowy połysk) | Rękawice z Łapek Żuka | Pas z Kulką Piasku | Buty z Odnóży | Kiścień z Kulą Piasku / Sandball Flail | Zwinięty Skarabeusz ✔ |
| **Strażnik Klepsydry / Hourglass Warden** | Legendary 40 | Hełm z Koroną Promieni | Kirys z Głazów-Makaroników z klepsydrą w piersi | Kamienne Rękawice-Kule | Pas z Klamrą-Zegarem Słonecznym | Buty-Kolumny | Młot Strażnika Klepsydry ✔ | Tarcza Zegara Słonecznego / Sundial Shield |

Legenda: w klepsydrze na piersi stale sypie się złoty piasek, a promienie korony powoli się obracają. Przy krytyku klepsydra przekręca się z błyskiem i dzwonkiem, a pełna mana wypuszcza z młota złotą falę piasku. Premia: +15% STR, +10% CON.

### Zwiadowca (główna DEX)
| Set (PL / EN) | Rzadkość, Lv | Hełm | Klata | Rękawice | Pas | Buty | Broń |
|---|---|---|---|---|---|---|---|
| **Puszczający Latawce / Kite Flyer** | Common 31 | Czapka z Latawcem za Uszami | Kurtka w Kolorowe Romby | Rękawiczki ze Sznurkiem | Pas ze Szpulą | Trampki ze Wstążkami | Łuk-Latawiec ✔ |
| **Zbieracz Daktyli / Date Picker** | Common 33 | Słomkowy Kapelusz z Daktylami | Kamizelka z Liści Palmy | Rękawice do Wspinania | Pas z Koszykiem Daktyli | Sandały z Łyka | Łuk z Palmy Daktylowej ✔ |
| **Biegacz Wydm / Dune Runner** ✔ | Rare 35 | Gogle na Czole i Chusta | Kurtka w Paski | Rękawice bez Palców | Pas z Kompasem i Manierką | Buty z Płozami do Piasku | Łuk Burzy Piaskowej ✔ |
| **Strój Cierniogona / Thorntail Garb** | Epic 38 | Kaptur z Ogonem z Kulek i Różowym Kwiatkiem | Kamizelka z Miętowo-Różowych Płytek | Rękawice-Szczypce | Pas z Kwiatkiem Trucizny | Buty z Kolcami | Łuk Cierniogona / Thorntail Bow |
| **Spojrzenie Sfinksa / Sphinx Gaze** | Legendary 40 | Kaptur z Kamienną Głową Sfinksa (kryształowe oko na czole) | Płaszcz z Piaskowca ze Świecącymi Pęknięciami | Karwasze z Hieroglifami | Pas z Kryształowym Okiem | Buty z Łapami Sfinksa | Łuk Spojrzenia Sfinksa ✔ |

Legenda: wokół głowy krążą hieroglify-kropki, kryształowe oczy mrugają turkusem, za kotem zostaje złoty pył. Przy krytyku oko na czole strzela turkusowym promieniem. Premia: +15% DEX, +10% LUCK.

### Mag (główna INT)
| Set (PL / EN) | Rzadkość, Lv | Hełm | Klata | Rękawice | Pas | Buty | Broń |
|---|---|---|---|---|---|---|---|
| **Plażowy Czarodziej / Sunbather Mage** | Common 31 | Kapelusz z Parasolką do Drinka | Szata w Leżakowe Paski | Rękawiczki z Kremem z Filtrem | Pas z Okularami i Kremem | Klapki z Ręcznikiem | Parasolka od Słońca ✔ |
| **Zaklinacz Węży / Snake Charmer** | Common 33 | Turban z Wężykiem | Kamizelka z Koralików | Rękawice z Bransoletami | Pas z Koszykiem i Fujarką | Pantofle z Zawiniętym Czubkiem | Laska Oazy ✔ (owinięta wężykiem) |
| **Astronom Pustyni / Star Astronomer** ✔ | Rare 35 | Spiczasta Czapka z Lunetą | Szata w Gwiazdy | Rękawice z Mapą Nieba | Pas z Astrolabium | Pantofle w Gwiazdki | Kostur z Klepsydrą ✔ |
| **Szaty Piaskowira / Sandwhirl Robes** | Epic 38 | Kapelusz-Wir z Czubkiem jak Bita Śmietana | Szata Wirująca jak Lody z Rożka | Rękawice z Pyłu | Pas ze Słoiczkiem Soli | Buty-Wir | Berło Wiru / Whirl Scepter |
| **Insygnia Kociego Faraona / Pharaoh Cat Regalia** ✔ | Legendary 40 | Nakrycie Faraona w Pasy (złoto i turkus, uszy przez otwory) | Szata ze Złotym Kołnierzem | Rękawice z Bransoletami Skarabeuszy | Pas ze Złotą Klamrą | Sandały Faraona | Berło Kociego Faraona ✔ (kocia głowa i tarcza słońca) |

Legenda: wokół kota krążą złote skarabeusze-iskry, kołnierz migocze. Przy pełnej manie wychodzą bandaże mumii i owijają przeciwnika. Premia: +15% INT, +10% DEX.

**Zmiany wobec planu krainy (punkt 4):** Klinga Zegara Słonecznego przechodzi do tarczy legendy (Sundial Shield). Zwinięty Skarabeusz staje się tarczą epika, bo pasuje do Pancerza Skarabeusza. Łuk Burzy Piaskowej trafia do Rare, a Berło Kociego Faraona do legendy (zamiast Berła Słońca w Zenicie, bo Kapłan Słońca w Dżungli to już motyw słońca). W zapasie zostają: Ostrze Fatamorgany, Pieczęć Słońca, Łuk Skarabeusza, Berło Słońca w Zenicie i Kostur Kociej Piramidy.

## 3. Biżuteria Pustyni (11 sztuk)
Proporcja jak w każdym typie z D-271. Statystyki są liczbowe, a procent mają tylko Legendary i Unique (⚙ = wymaga silnika walki). Motyw krainy to **upał i podpalenie**.

| Rzadkość | Nazwa (PL / EN) | Slot | Statystyki | Premia |
|---|---|---|---|---|
| Common | Muszelka z Oazy / Oasis Shell | Amulet | INT | — |
| Common | Pierścionek z Kapsla Lemoniady / Lemonade Cap Ring | Ring | DEX | — |
| Common | Kaktusik w Doniczce / Pocket Cactus | Trinket | ARM | — |
| Common | Dzwonek Wielbłąda / Camel Bell | Trinket | LUCK | — |
| Rare | Bursztynowy Skarabeusz / Amber Scarab ✔ | Amulet | STR | — |
| Rare | Pierścień Kropli Oazy / Oasis Drop Ring ✔ | Ring | INT | — |
| Rare | Talizman Tarczy Słońca / Sun Disc Charm ✔ | Trinket | CON | — |
| Epic | Sygnet Karawany / Caravan Signet | Ring | STR + LUCK | — |
| Epic | Kieszonkowa Klepsydra / Pocket Hourglass | Trinket | INT + ARM | — |
| Legendary | Oko Sfinksa / Sphinx Eye | Amulet | DEX + INT | ciosy krytyczne podpalają ⚙ |
| Unique | Ankh Dziewięciu Żyć / Nine-Lives Ankh (ankh z kocimi uszami) | Amulet | STR + INT + CON | raz na walkę, poniżej 20% życia, leczy 25% życia ⚙ |

- **Premie ⚙ działają w walce od 21.12.2026** (agent Karola, zadanie z listy): Oko Sfinksa — każdy krytyk (cios i umiejętność) podpala żywy cel; Ankh — raz na walkę, gdy życie spadnie poniżej 20%, wraca 25% maks. życia (zielone „+N” w walce). Symulacja agenta (sama premia, bohater na poziomie potwora): wygrane ze Strażnikiem Lasu 16% → Oko 25%, Ankh 28%. Liczby robocze; gdyby Ankh był za mocny — próg 15% albo leczenie 20%.

- **Skąd (propozycja, pytanie 239):** te sztuki wypadają z tej samej sakwy (D-281), ale tylko wtedy, gdy rzut wylosuje Pustynię. Waga Pustyni 8 (dalej wzór 1 / 2 / 4); baza 12 i dodatkowa 8, cena ok. 850 Rybek — liczby robocze.
- Jedenaście ikon to jeden arkusz Higgsfield, bez modeli 3D (D-250).

## 4. Nowe Unique — po jednym na klasę
Bez krainy, dla całej gry. Kolory nie dublują obecnych (fiolet Arcykota, błękit i złoto Smoka, srebro Ninja) ani motywów przyszłych krain (lód, wulkan, kryształ). Pięć części i broń, Wojownik ma też tarczę. Jak przy pierwszej trójce każdy ma cztery momenty do klipu.

| Klasa | Unique (PL / EN) | Wygląd (hełm · klata · broń) | Spoczynek / ruch | Krytyk | Pełna mana (finał) | Premia za komplet |
|---|---|---|---|---|---|---|
| Wojownik | **Samuraj Kwitnącej Wiśni / Sakura Samurai** (róż i biel) | kabuto z kocimi uszami i gałązką wiśni · biało-różowa zbroja z lakierowanych płytek, płatki na naramiennikach · **Katana Wiśniowego Wiatru**: różowa klinga, na której kwitną płatki; tarcza **Wachlarz Wiśni** (wielki papierowy wachlarz) | płatki opadają wokół kota, przy biegu za nim wiruje smuga płatków | cięcie zostawia na ekranie różową kreskę i wybuch płatków | kot znika, przez arenę przelatuje pięć różowych cięć i dopiero wtedy chowa katanę | +25% STR, +15% DEX; pełna mana — **Burza Płatków**: 5 × 45% ciosu, ostatnie cięcie ogłusza (wielokrotne trafienie jak u Klonów Cienia) |
| Zwiadowca | **Strzelec Feniksa / Phoenix Archer** (płomienny pomarańcz i złoto) | kaptur z piór ognia z grzebieniem · kurtka z płonących piór, za plecami złożone skrzydła ognia · **Łuk Feniksa**: łęczysko jak rozłożone skrzydła, strzały to płonące pióra | iskry i żar unoszą się wokół, skrzydła lekko falują jak płomień | strzała wybucha kulą ognia | skrzydła się rozkładają, kot wznosi się i spada na przeciwnika jako ognisty ptak | +25% DEX, +15% LUCK; każdy krytyk podpala; pełna mana — **Lot Feniksa**: 280% ciosu i Podpalenie z podwójnym stosem |
| Mag | **Wielki Kotdini / The Great Meowdini** (czerń, czerwień i złoto, z humorem) | cylinder z uszami i wystającym króliczkiem · frak z czerwoną podszewką i złotymi guzikami · **Laseczka Iluzjonisty**: czarna laska ze złotymi końcami, wokół krążą karty | wokół krążą karty, czasem z cylindra wyskakuje gołąb | trafienie rozsypuje się w talię kart | przeciwnik ląduje w magicznej skrzyni, przebijają ją miecze, skrzynia się otwiera i wylatują gołębie | +25% INT, +15% LUCK; raz na walkę 15% szansy, że cios przeciwnika trafi królika z cylindra (pudło) ⚙; pełna mana — **Wielki Numer**: 300% mocy i Ogłuszenie |

- Wybór agenta na pierwszy model: **Wielki Kotdini**. Jego finał jest śmieszny i działa jako klip, a mechanika opiera się na Ogłuszeniu, które silnik już zna. Feniks jest najprostszy w efektach: cząsteczki ognia i Podpalenie.
- Gotowe koncepty w zapasie (z [[Sety epickie, legendarne i Unique — Bagno i Dżungla (propozycja)]]): Mechaniczny Kot-Kolos, Strzelec Pryzmatu, Awatar Jadeitowego Bożka, Feniks Kolibrów i inne. Można je wziąć zamiast nowych.

## 5. Koszt i zdanie agenta (D-114)
- **Ile tego jest:** 15 setów to 90 przedmiotów i 5 tarcz, 3 Unique to 18 przedmiotów i 1 tarcza. Razem **ok. 114 modeli 3D z ikonami** (ok. 5–6 arkuszy Higgsfield) i 11 ikon biżuterii (1 arkusz).
- **Proponowana kolejność** (zgoda z rozkładem, poprawka co do kolejności):
  1. legendy i epiki Pustyni — to one dają powód do kucia;
  2. Rare;
  3. zwykłe sety;
  4. jeden Unique na próbę, potem reszta.
  Bez tego seria blokuje potwory Pustyni, a bez potworów nie da się zdobyć składników, więc przedmioty i tak nie wypadną.
- **Na co uważać:**
  - poziomy przedmiotów (pytanie 238);
  - konflikt z D-106 (pytanie 232);
  - Unique w kuźni są dziś wyłączone;
  - przedmioty są działką Karola (pytanie 93), a D-275 pozwala Pawłowi.
- **Zmienię zdanie, jeśli** Karol oceni, że szybciej będzie zrobić wszystkie zwykłe zbroje jedną serią (jeden arkusz na klasę), a dopiero potem legendy.

## Arkusze ikon (16.12.2026)
Paweł 16.12: „zostajemy przy starym” (pytanie 240, wariant a) i „przygotuj na podstawie opisów ikony 2D w Higgsfield, tak jak było dla lasu”. 7 arkuszy (125 ikon: 95 Pustyni, 19 Unique, 11 biżuterii), Nano Banana 2.1, jeden wariant, ok. 14 kredytów. Pliki, seedy i lista poprawek: `assets/refs/przedmioty_pustynia/CZYTAJ.md`. Nic nie jest wgrane do Roblox.

## Modele 3D legend (17.12.2026)
Zlecenie Pawła (`assets/refs/przedmioty_pustynia/ZLECENIE.md`), zgoda Karola 16.12. Modele gładkie z ikon arkusza `pustynia_legendy.jpg` (skill `modele-z-ikon`); ikon nie generowano od nowa.
- **Strażnik Klepsydry (Wojownik):** hełm bez nosala, kirys, rękawice, pas, buty, młot i tarcza Zegara Słonecznego. Plansza: `swiat/postacie/wynik/zbroje_gladkie/_zbiorcza_pustynia_legenda_klepsydra.jpg`.
- **Spojrzenie Sfinksa (Zwiadowca):** kaptur z głową sfinksa, płaszcz ze świecącymi pęknięciami, karwasze, pas z okiem, buty z łapami i łuk. Plansza: `…/_zbiorcza_pustynia_legenda_sfinks.jpg`.
- **Insygnia Kociego Faraona (Mag):** nakrycie w pasy z kocim emblematem, szata ze złotym kołnierzem, rękawice z bransoletami, pas z fartuchem, buty i berło ze słońcem. Plansza: `…/_zbiorcza_pustynia_legenda_faraon.jpg`. Na ikonie „sandały” wyglądają jak buty do kolana, więc model to buty.
- **Kontrola:** na 7 rasach w spoczynku bez kolizji; w ruchu najwyżej 0,23 studa przy hełmie (cecha wspólnego szablonu, tak samo w legendach Lasu). Bronie i tarcza nie wchodzą w ciało w klipach walki; łuk ma w spoczynku zapas tylko +0,003 studa.
- **Nie w grze:** nic nie jest w Studio ani w Roblox. Wdrożenie po odpowiedzi na pytanie 238 (poziomy przedmiotów).
- **Zostaje:** epiki (Skarabeusz, Cierniogon, Piaskowir), sety rzadkie i zwykłe, biżuteria i 3 nowe Unique.
- Kod: `swiat/postacie/zbroje_gladkie_pustynia.py`, `swiat/postacie/bronie_gladkie_pustynia.py`.

## Do ustalenia
- [[Pytania otwarte]] 238: poziomy przedmiotów Pustyni.
- [[Pytania otwarte]] 239: biżuteria tylko z Pustyni czy wspólna pula.
- [[Pytania otwarte]] 240: mniej modeli na krainę (rzadkość jako odcień). Przy wariancie (b) z tabel zostają na klasę Rare jako set krainy (wypada też jako Common i Epic) oraz legenda.
- Akceptacja nazw i wyglądu przez Pawła albo Karola, a potem arkusze ikon (jeden wariant, nano_banana_2_1).

## Powiązane
- [[Pustynia — plan krainy (propozycja)]] · [[Sety epickie, legendarne i Unique — Bagno i Dżungla (propozycja)]] · [[Sety epickie i legendarne Lasu oraz epickie Dżungli (propozycja)]]
- [[Biżuteria — szkatułki, lista i łączenie duplikatów]] · [[Rejestr decyzji]] (D-193, D-194, D-195, D-250, D-271, D-281, D-285)
