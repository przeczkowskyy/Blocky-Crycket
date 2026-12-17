---
status: propozycja
tags: [gra, swiat, biomy, pustynia]
---
# Pustynia — plan krainy (propozycja)

Plan czwartej krainy według zamówienia Pawła z 15.12.2026: „zaprojektuj kolejną krainę, pustynię — nic nie buduj, tylko opis strefy, przeciwnicy, jakie mają skille, animacje ataków, dodge'a, po prostu animacje walki, co dropią, nazwy przeciwników, nazwy przedmiotów oraz opis pasów krainy, jakie modele struktur, co i jak, jakie pasy potrzebuje — kompletny plan, wszystko w naszym stylu Candy”. Autor: agent Pawła.

**Nic tu nie jest ustalone ani zbudowane.** Nazwy, liczby i wygląd to robocze pomysły do oceny przez Pawła i Karola. Plan opiera się na:
- [[Biomy — zarys siedmiu kolejnych]] i `swiat/biomy/PLAN_BIOMOW.md` (rozdział „3. Pustynia — Piaski Pod Patelnią”);
- wzorze Bagna i Dżungli: `swiat/dzungla_pas/`, `swiat/dzungla_pas_gra/przeciwnicy.py`;
- decyzjach D-061, D-069, D-075, D-076, D-077, D-214, D-271, D-278 i D-281.

Nazwy w grze są po angielsku, a obok podaję polskie nazwy robocze.

> [!note] Zdanie agenta (D-114): zgadzam się, z jedną poprawką
> - **Dlaczego warto:** pustynia jest w kolejności D-061, a sam plan kosztuje mało i niczego nie blokuje.
> - **Poprawka:** budować ją jako **pierwszą aktualizację po wydaniu** („Update 1: Desert”), a nie przed nim. D-280 celuje w ok. 6 h na trzy krainy, a dziś trwa przygotowanie wydania. Nowa kraina tuż po starcie to sprawdzony powód powrotu graczy na Roblox. Wydanie odkładane o kolejne ~2 tygodnie pracy nie daje nic.
> - **Koszt budowy:** ok. 2–3 tygodnie pracy agentów. Lista prac jest w punkcie 9.
> - **Zmienię zdanie, jeśli** testerzy przejdą trzy krainy szybciej niż w 3 h. Wtedy pustynia jest potrzebna już w wydaniu, żeby gra nie była za krótka.

---

## 1. Tożsamość krainy

| | |
|---|---|
| **Nazwa w grze** | **Sunpan Dunes** (robocza polska nazwa z planu biomów: „Piaski Pod Patelnią”) |
| **Krótko** | słodka, słoneczna pustynia jak deser: wydmy jak beza, skały jak warstwowe torty, kaktusy z miętowych kulek, turkusowa oaza |
| **Kolejność** | po Dżungli (D-061). Brama do Pustyni stoi już w planie Dżungli na u 2814, a rezerwacja pasa to u 2820–3760 |
| **Poziomy (robocze)** | strefy 45 → 64, rzadki potwór 64, Strażnik 65. Dżungla kończy się na 45, a kolejne krainy rosną o ok. 19–20 poziomów |
| **Czas** | ok. 2 h dla gracza, który kuje (tempo D-280) |
| **Nacisk (czego uczy)** | **pancerz i upał**: przeciwnicy w twardych skorupach i ciosy podpalające. Opłaca się Kondycja i Inteligencja, a kuźnia daje broń z pasywkami (podpalenie, trucizna), które ranią obok pancerza |
| **Pierwsze wejście** | przelot kamery przez całą krainę (D-077), na końcu Strażnik Klepsydry przekręca klepsydrę i ryczy |

### Paleta Candy Sky
Zasady jak w Lesie, Bagnie i Dżungli: jasno, miękko, bez ciemnych obrysów, korony z kul, kępki trawy.
- **Piasek:** brzoskwiniowy FFE3B3, wydmy w cieniu morelowe F7C98B, droga jasnokremowa FFF1D6.
- **Skały:** warstwy jak tort — róż koralowy F2A08F, ochra pastelowa F5C26B, lila w cieniu C9B3E6.
- **Zieleń:** kaktusy miętowe 7FD8A6 z białymi kolcami-kropkami, palmy jasnozielone 9BE07A.
- **Akcenty:** turkus oazy i kafli 2EC4B6, czerwone i białe paski namiotów (jak cukierki), złoto słońca FFD24A.
- **Niebo i mgła (tylko u gracza w krainie):** ciepłe, jasne, daleki zasięg. FogColor F7E2B8, FogEnd ok. 600. Lekkie drżenie powietrza nad wydmami jako efekt kamery. Na telefonie wyłączone.
- **Uwaga na telefon:** jasny piasek oślepia. Grunt ma być o ton ciemniejszy niż niebo, a ścieżka wyraźnie jaśniejsza od piasku.

---

## 2. Układ pasa — strefy od wejścia do bramy

Ten sam wzór co Bagno i Dżungla (D-076):
- pas 72 studów szerokości, kulisy po 24, niewidzialna ściana na |v| = 38;
- długi projekt ok. 57 s biegu, który przycinarka skraca do krótkiej mapy gry ok. 25 s, z tymi samymi odcinkami co w Dżungli przesuniętymi o +940;
- przez całą krainę biegnie **Karawanowy Trakt** (Caravan Trail): jasna, ubita ścieżka z kamiennymi płytami w ruinach.

| # | Strefa (gra / robocza) | Co tam jest | Potwory | Poziomy |
|---|---|---|---|---|
| 0 | **Arrival Oasis** / Oaza Przybycia | punkt przybycia z teleportu, **Kamień Powrotu** z piaskowca, **inkubator z Desert Egg** na cokole z kafli, mała oaza: turkusowy staw, palmy z kulistych koron, namiot w pasy jak cukierek, karawana z wielbłądem-rekwizytem i skrzynkami owoców | — (strefa spokoju) | — |
| 1 | **Rolling Dunes** / Kulnica | łagodne wydmy jak beza, kule piasku różnej wielkości (zwykłe i jako przeszkody), ślady toczenia, kojce z niskich murków z cegieł jak herbatniki | **Scarab Roller** (Wojownik) | 45–51 |
| 2 | **Whirl Flats** / Wirowisko | płaska, jasna niecka solna z różowymi kryształami soli, małe wiry piasku (efekt) i kręgi na ziemi, suche krzaczki-kulki | **Sandwhirl** (Mag) | 51–57 |
| 3 | **Cactus Canyon** / Cierniowy Wąwóz | wąwóz ze ścianami jak warstwowy tort, kaktusy-giganty z kulek, łuk skalny nad Traktem jako brama strefy, wiszący mostek z lin | **Thorntail Scorpion** (Zwiadowca) | 57–63 |
| 4 | **Sphinx Ruins** / Leże Sfinksa | ruiny świątyni: kolumny, połamane posągi kotów, schody, mozaika słońca na posadzce | **Sandstone Sphinx** (rzadki) | 64 |
| 5 | **Hourglass Ring** / Krąg Klepsydry | okrągła arena z mozaiką tarczy zegara słonecznego, cztery obeliski z kryształami, w środku wielka klepsydra z sypiącym się złotym piaskiem | **Hourglass Guardian** (Strażnik) | 65 |
| 6 | **Gate to the Peaks** / Brama do Gór | łuk z piaskowca z zamkiem i kłódką Gór. Za nim zapowiedź następnej krainy: zaśnieżone szczyty jak lody | — | — |

**Sekret krainy** (jak #3b w Lesie, osobna praca po wydaniu): za wydmą w Kulnicy fatamorgana — migocząca oaza, która znika, gdy się do niej podejdzie. Kto okrąży ją od tyłu, znajduje „???” i ukrytą oazę ze skrzynią.

**Kulisy i dalekie tło:**
- wydmy-bezy coraz jaśniejsze ku horyzontowi, mesy jak torty warstwowe;
- pastelowa piramida schodkowa w oddali — główny punkt orientacyjny, widoczny z całej krainy;
- sterowiec-balon karawany wolno przesuwający się po niebie (ruch po stronie klienta, tani);
- w oazie ptaki, przy wąwozie latawce z kolorowej tkaniny.

---

## 3. Przeciwnicy

> **Stan 17.12.2026:** modele (wzór: Hourglass Guardian, D-295) i klipy stoją w Studio jako pokaz — `swiat/pustynia_potwory/do_gry/`. Opisy ruchów niżej powstały dla pierwszych, weselszych szkiców: rytm i umiejętności zostały, ale bez tańców i żartów. Klatki trafienia są w `swiat/pustynia_potwory/klipy/<id>.py` (`CHWILE`). Walk jeszcze nie ma.


*Wygląd według szkiców `swiat/pustynia_potwory/podglad/runda_3.jpg`. Opisy animacji niżej powstały dla wcześniejszych, zabawnych wersji; przed robieniem klipów trzeba je dopasować do groźniejszych modeli (D-295).*

Przepis jak w Bagnie i Dżungli: potwór z Lasu o podobnej roli razy mnożnik krainy k (robocze k ≈ 1,22), plus jedna cecha, której nie ma żaden wcześniejszy potwór.
- **Umiejętności** biorę tylko z tych, które silnik już zna (`tools/walka/dane_walki.json`): `ciecie`, `miazdzacy_cios`, `kamienna_skora`, `uderzenie_z_gory`, `zatruta_strzala`, `skupienie`, `kula_ognia`, `lodowy_pocisk`, `bariera`, `kwasny_plusk`, `rozszarpanie`, `chmura_zarodnikow`, `ogluszajace_uderzenie`, `uscisk_korzeni`.
- **Klasy (D-069):** trzy główne strefy to trzy różne klasy, więc nikt nie potrzebuje konkretnej klasy.
- **Klipy animacji:** każdy potwór ma ten sam zestaw co potwory Dżungli. Rytm 30 klatek/s. Ruchy są miękkie, z przesadą i sprężystością.
  - `idle` (pętla), `ruch` (pętla), `atak`;
  - `umiejetnosc` i ewentualnie druga umiejętność;
  - `trafienie`, `unik`, `upadek` (leży w ostatniej klatce), `wiwat` (pętla po zwycięstwie potwora).

### 3.1 Scarab Roller — Skarabeusz Kulacz (Wojownik, Rolling Dunes, 45–51)
- **Wygląd (D-295, szkic z 16.12.2026):** ciemny żuk z pancerzem z dwóch schodkowych płyt piaskowca, jak kamienny amulet: złoty rant, turkusowy pas, w szczelinach żar. Masywny róg, ciężkie brwi, wąskie bursztynowe oczy. Pcha kulę ze zbitego piaskowca z odłamkami ruin. Wysokość z rogiem ok. 4,2 studa.
- **Charakter:** uparty i twardy. Rzadko unika, ale trudno go zranić.
- **Baza:** Leśny Troll. **Umiejętności:** `miazdzacy_cios` (kula piasku tocząca się na gracza) i `kamienna_skora` (chowa się pod pancerz).
- **Modyfikatory:** `pancerz` +0,35, `zycie` −0,15, `unik` −0,03.
- **Cecha:** najwyższy pancerz wśród zwykłych potworów gry. Pasywki broni z kuźni (podpalenie, trucizna) idą obok pancerza, więc tu uczą się, po co jest kuźnia.
- **Animacje:**
  - `idle` (2,4 s): kołysze się na łapkach, czułki sprężynują, co chwilę poprawia kulę łapką.
  - `ruch` (1,0 s): drobi łapkami i pcha kulę, która się toczy (obrót kuli w klipie).
  - `atak` (0,9 s): staje na tylnych łapkach i uderza przednimi w dół. Trafienie w klatce 12.
  - `umiejetnosc` (miażdżący cios, 1,6 s):
    1. Odpycha się do tyłu.
    2. Popycha kulę piasku, która toczy się na cel i pęka w chmurkę piasku (efekt). Trafienie w klatce 26.
    3. Zbiera resztki z powrotem.
  - `kamienna_skora` (1,4 s): chowa łapki i głowę, pancerz się zamyka i błyska złotem (aurę robi odtwarzacz).
  - `trafienie` (0,6 s): podskakuje na grzbiecie jak bączek.
  - `unik` (0,9 s): przewraca się na bok i turla się 1,5 studa w lewo, potem wraca.
  - `upadek` (2 s): przewraca się na grzbiet i macha łapkami w powietrzu; kula toczy się sama dalej.
  - `wiwat` (2 s): stoi na kuli i balansuje.
- **Łup:**
  - składnik **Scarab Shell** (Skorupka skarabeusza, Common);
  - Rybki i XP według poziomu;
  - Diamenty przy 10% szans, 8 sztuk (D-278: Las 2, Dżungla 6).

### 3.2 Sandwhirl — Piaskowir (Mag, Whirl Flats, 51–57)
- **Wygląd (D-295, szkic z 16.12.2026):** wir z ostrych wstęg piasku ze świecącym rdzeniem i krążącym pierścieniem ruin. Nad nim pęknięta kamienna maska z wąskimi oczami i dwie oderwane kamienne dłonie, w jednej kula rozgrzanego szkła. Wysokość ok. 6 studów.
- **Charakter:** psotny czarodziej. Kruchy, ale ciężko go trafić czarami.
- **Baza:** Muchomornik. **Umiejętności:** `kula_ognia` (rozgrzane szkło, czyli kula piasku rozżarzona do pomarańczu) i `bariera` (ściana z piasku).
- **Modyfikatory:** `odpornosc` +0,35, `zycie` −0,3, `unik` +0,03.
- **Cecha:** pierwszy zwykły potwór, który **podpala** (upał), i jedyny z barierą. Ma wysoką odporność na magię, więc tu Magowi idzie trudniej, a Wojownikowi i Zwiadowcy łatwiej (to równoważy nacisk krainy, D-069).
- **Animacje:**
  - `idle` (2,0 s): ciągły wir. Czubek kołysze się jak płomyk, oczy mrugają na zmianę.
  - `ruch` (1,0 s): sunie bez nóg, przechylony w stronę ruchu. Zostawia za sobą smugę piasku (Trail).
  - `atak` (0,9 s): wyrzuca ręką z pyłu garść piasku. Trafienie w klatce 11.
  - `umiejetnosc` (kula ognia, 1,5 s): wir przyspiesza, piasek w środku robi się pomarańczowy, obie ręce formują kulę i rzucają ją łukiem. Trafienie w klatce 30, przy uderzeniu iskry.
  - `bariera` (1,3 s): rozkłada ręce i stawia przed sobą półprzezroczystą ścianę piasku w kształcie muszli (efekt).
  - `trafienie` (0,6 s): wir się rozsypuje do połowy i zaraz zbiera.
  - `unik` (0,8 s): rozpada się w obłoczek i pojawia się 1,5 studa obok.
  - `upadek` (2 s): wir zwalnia, opada w kopczyk piasku, z którego wystają tylko oczy, a potem mrugają i znikają.
  - `wiwat` (2 s): kręci się szybko jak bączek z rękami w górze.
- **Łup:**
  - składnik **Whirl Salt** (Kryształ soli wiru, Common);
  - Diamenty przy 10% szans, 8 sztuk.

### 3.3 Thorntail Scorpion — Skorpion Cierniogon (Zwiadowca, Cactus Canyon, 57–63)
- **Wygląd (D-295, szkic z 16.12.2026):** skorpion w segmentowym pancerzu z ciosanego kamienia, uniesione kleszcze z zębami, wąskie bursztynowe oczy. Ogon to kolczasty kaktus z kwiatem w przygaszonej czerwieni, jedyny żywy akcent. Wysokość bez ogona ok. 3 studów.
- **Charakter:** szybki zawadiaka. Często unika, truje kwiatkiem na ogonie i rani szczypcami.
- **Baza:** Cierniowy Wilk. **Umiejętności:** `zatruta_strzala` (ukłucie ogonem z kwiatka) i `ogluszajace_uderzenie` (szczypce jak boks).
- **Modyfikatory:** `unik` +0,07, `zycie` −0,4, `stosy_trucizny` +1.
- **Cecha:** trucizna i ogłuszenie razem w jednym potworze. Zwiadowca ma na nim unik, Wojownik pancerz, a Mag wysoką moc.
- **Animacje:**
  - `idle` (2,2 s): przebiera nóżkami, ogon kołysze się jak wahadło, szczypce kłapią.
  - `ruch` (0,9 s): szybki bieg na sześciu nóżkach, ogon podskakuje.
  - `atak` (0,8 s): szczypce na zmianę, lewe i prawe jak boksowanie. Trafienie w klatkach 8 i 16, każde po połowie obrażeń.
  - `umiejetnosc` (zatruta strzała, 1,4 s): ogon wygina się nad głową, kwiatek otwiera się, ogon uderza do przodu i tryska fioletowo-różowymi płatkami trucizny. Trafienie w klatce 24.
  - `ogluszajace_uderzenie` (1,5 s): staje na tylnych nóżkach, zbiera szczypce i uderza nimi razem w ziemię. Wokół celu krążą gwiazdki (efekt). Trafienie w klatce 27.
  - `trafienie` (0,6 s): odskakuje do tyłu i zasłania się szczypcami.
  - `unik` (0,7 s): zakopuje się w piasek (znika do połowy) i wynurza 1,5 studa obok. Najszybszy unik w krainie.
  - `upadek` (2 s): przewraca się na grzbiet, nóżki podkurczone, ogon opada, a kwiatek więdnie.
  - `wiwat` (2 s): taniec ze szczypcami w górze i obrotem.
- **Łup:**
  - składnik **Cactus Stinger** (Kolec kwiatogona, Common);
  - Diamenty przy 10% szans, 8 sztuk.

### 3.4 Sandstone Sphinx — Kamienny Sfinks (rzadki, Wojownik/Mag, Sphinx Ruins, 64)
- **Wygląd (D-295, szkic z 16.12.2026):** ciosany posąg siedzącego kota-sfinksa. Nakrycie głowy ze startych pasów złota i turkusu, odłamane prawe ucho, kły, ciężkie brwi, wąskie turkusowe oczy i świecące pęknięcia. Wysokość ok. 7 studów.
- **Charakter:** dostojny i powolny, a gdy się rozgrzeje, bije bardzo mocno.
- **Baza:** Leśny Troll (rzadki). **Umiejętności:** `uderzenie_z_gory` (skok i lądowanie łapami) i `skupienie` (patrzy przez kryształowe oczy).
- **Modyfikatory:** `zycie` +0,45, `cios` +0,15, `pancerz` +0,25, `krytyk` +0,05.
- **Cecha:**
  - Przed pierwszym ruchem „budzi się”: pierwszą turę stoi jako posąg.
  - Po `skupieniu` następny cios jest krytyczny.
  - Rzadki potwór pojawia się raz na kilka minut, jak rzadcy potwory innych krain.
- **Animacje:**
  - `idle` (3,0 s): siedzi jak posąg, oddycha bardzo powoli, ogon owija się wokół łap, a co kilka sekund mruga jedno kryształowe oko.
  - `przebudzenie` (2,0 s, tylko na start walki): z pęknięć sypie się piasek, przeciąga się jak kot i ziewa szeroko.
  - `ruch` (1,2 s): ciężki, kroczący chód kota z wysoko uniesionym ogonem.
  - `atak` (1,0 s): zamach łapą jak kot, który zrzuca coś ze stołu. Trafienie w klatce 13.
  - `umiejetnosc` (uderzenie z góry, 1,8 s): przyczaja się, kręci zadem, skacze wysoko i ląduje obiema łapami. Fala piasku (efekt). Trafienie w klatce 34.
  - `skupienie` (1,4 s): siada prosto, oczy rozbłyskują turkusem, a wokół głowy krążą hieroglify-kropki.
  - `trafienie` (0,7 s): odpryskuje kawałek kamienia (cząsteczki), kot syczy.
  - `unik` (0,9 s): koci odskok w bok z wygięciem grzbietu.
  - `upadek` (2,5 s): kładzie się, zwija w kłębek i znowu zastyga w posąg. Pęknięcia gasną.
  - `wiwat` (2 s): myje łapę językiem i siada dumnie.
- **Łup:**
  - składnik **Sphinx Whisker** (Wąs sfinksa, Rare);
  - większa szansa na przedmiot;
  - Diamenty zawsze, 16 sztuk.

### 3.5 Hourglass Guardian — Strażnik Klepsydry (Strażnik krainy, Hourglass Ring, 65)
- **Wygląd (D-295, szkic z 16.12.2026):** zgarbiony kolos z ciosanego piaskowca. Barki jak schodkowe piramidy, przedramiona jak pylony, masywne pięści, mała głowa z wąskimi bursztynowymi oczami i koroną z połamanych obelisków. Klepsydra świeci w otwartej piersi za kamiennymi żebrami. Wysokość ok. 13 studów.
- **Charakter:** opanowany olbrzym, który gra czasem. Dwie fazy zmieniają się, gdy klepsydra się przekręca.
- **Baza:** Strażnik Gaju. **Umiejętności:** `kamienna_skora`, `miazdzacy_cios` i `kula_ognia` („Słoneczny promień” z korony).
- **Modyfikatory:** `zycie` +0,15, `pancerz` +0,3, `odpornosc` +0,15.
- **Cecha — przekręcenie klepsydry:**
  - Co 4 tury golem przekręca klepsydrę w piersi.
  - **Faza „Piasek w górze”:** `kamienna_skora`, czyli twardy i powolny. Najlepszy moment na podpalenie i truciznę.
  - **Faza „Piasek w dole”:** `miazdzacy_cios` i `kula_ognia`, czyli mocne ciosy.
  - Gracz widzi, którą fazę ma golem, po kolorze klepsydry i może się przygotować.
  - Jeśli silnik nie umie zmieniać faz, pierwsza wersja to sama kolejność umiejętności w pętli (to silnik już umie).
- **Animacje:**
  - `idle` (3,0 s): ciężko oddycha, piasek w klepsydrze sypie się cały czas, a promienie korony powoli się kręcą.
  - `ruch` (1,4 s): ciężki krok z bujaniem na boki. Przy każdym kroku podskakuje drobny piasek.
  - `atak` (1,1 s): uderzenie płaską dłonią z boku jak pacnięcie. Trafienie w klatce 15.
  - `przekrecenie` (1,6 s): chwyta klepsydrę obiema rękami, przekręca ją z błyskiem i dźwiękiem dzwonka, a piasek zmienia kierunek.
  - `kamienna_skora` (1,4 s): chowa głowę w ramiona, głazy się zwierają, cały szarzeje i błyska złotem.
  - `miazdzacy_cios` (1,9 s): unosi obie ręce nad głowę i wbija je w ziemię. Pęka okrąg mozaiki, a fala piasku idzie do gracza. Trafienie w klatce 36.
  - `kula_ognia` / Słoneczny promień (1,7 s): korona rozbłyska, promienie zbiegają się w jeden złoty promień, który pada na gracza. Trafienie w klatce 31, gracz dostaje podpalenie.
  - `trafienie` (0,7 s): kamień odpryskuje, golem cofa się o pół kroku.
  - `unik`: brak, bo golem nie unika.
  - `upadek` (3 s): klepsydra pęka, złoty piasek wysypuje się wirem, golem rozpada się na kule-głazy, które toczą się po arenie. Korona spada i kręci się jak moneta.
  - `wiwat` (2,5 s): uderza pięściami w pierś, klepsydra dzwoni.
- **Okrzyk w przelocie kamery (D-077):** przekręca klepsydrę i ryczy, a piasek bucha z korony.
- **Łup:**
  - składnik **Hourglass Sand** (Złoty piasek klepsydry, Legendary — jak Serce Gaju po #40);
  - Diamenty zawsze, 16 sztuk;
  - darmowa sakwa biżuterii (D-281).
- **Pierwsza wygrana** (jak #25 z Forest Gem): przedmiot **Sun Gem** (Klejnot Słońca) z opisem „Activates the teleport gate.”. Gracz wkłada go w gniazdo portalu, co otwiera Góry. Kafel pojawia się w karcie wyniku tylko za pierwszym razem.

### 3.6 Sprawdzenie D-069 (żadna klasa nie jest wymagana)
| Strefa | Wojownik | Zwiadowca | Mag |
|---|---|---|---|
| Rolling Dunes (pancerz) | pasywki broni z kuźni, blok tarczą | pasywki, krytyk z Szczęścia | magia omija pancerz (łatwiej) |
| Whirl Flats (odporność na magię, podpalenie) | łatwiej | łatwiej | trudniej, więc INT i bariera |
| Cactus Canyon (unik, trucizna) | pancerz na truciznę | unik i krytyk | moc umiejętności |
| Sfinks i Strażnik | zbalansowane fazami | zbalansowane | zbalansowane |

Liczby przed budową sprawdzi kalkulator, tak jak przy Dżungli: `przeciwnicy.py` drukuje tabelę wygranych trzech klas z każdym gatunkiem. Rozstęp między klasami ma wynosić najwyżej ok. 10 punktów procentowych.

---

## 4. Przedmioty krainy (kuźnia, D-214)

> [!note] Pełne sety (5 na klasę), biżuteria Pustyni i nowe Unique: [[Pustynia — sety, biżuteria i nowe Unique (propozycja)]] (16.12.2026) — porządkuje nazwy z tego punktu.

Wzór Dżungli: na klasę trzy zwykłe bronie i jedna epicka, do tego tarcze Wojownika, legendy na szczycie puli i zbroje. Nazwy są w zabawnym tonie, jak „Kij do Selfie” czy „Maczeta Turysty” w Dżungli. Ikony 2D powstaną jednym arkuszem z Higgsfield (jeden wariant), a modele 3D metodą `modele-z-ikon`.

### Bronie
| Klasa | Zwykłe (poz. ok. 46 / 50 / 55) | Epicka (ok. 60) |
|---|---|---|
| Wojownik | **Caravan Saber** (Szabla Karawany) · **Cactus Club** (Kaktusowa Maczuga z kulek) · **Mirage Blade** (Ostrze Fatamorgany, półprzezroczyste i migoczące) | **Sundial Blade** (Klinga Zegara Słonecznego) |
| Zwiadowca | **Date Palm Bow** (Łuk z Palmy Daktylowej) · **Scarab Bow** (Łuk Skarabeusza, łęczysko z połówek pancerza) · **Kite Bow** (Łuk-Latawiec z kolorowych tkanin) | **Sandstorm Bow** (Łuk Burzy Piaskowej) |
| Mag | **Sun Parasol** (Parasolka od Słońca, żart jak „Kij do Selfie”) · **Oasis Wand** (Laska Oazy z turkusową kroplą) · **Hourglass Staff** (Kostur z Klepsydrą) | **Pharaoh Cat Scepter** (Berło Kociego Faraona) |

### Tarcze Wojownika
**Sand Sieve** (Sitko do Piasku, żart) · **Turtle Dune Shell** (Skorupa Żółwia Wydm) · **Sun Seal** (Pieczęć Słońca). Legendarna: **Curled Scarab** (Zwinięty Skarabeusz).

### Legendy (szczyt puli, po jednej na klasę)
- **Hourglass Guardian's Hammer** (Młot Strażnika Klepsydry): młot z małą klepsydrą w obuchu, z której sypie się świecący piasek.
- **Sphinx Gaze Bow** (Łuk Spojrzenia Sfinksa): łęczysko z piaskowca z kryształowymi oczami.
- **Zenith Sun Scepter** (Berło Słońca w Zenicie): kula-słońce z obracającymi się promieniami.
- Efekty jak u innych legend (`swiat/efekty_broni/README.md`): części `Swiec_`, orbity i iskry, w budżecie na telefon.

### Unique (zapas, osobna decyzja — dziś Unique w kuźni są wyłączone)
- **Cat Pyramid Staff** (Kostur Kociej Piramidy): mała pastelowa piramida, z której wychodzą kocie uszy, z tęczową obwódką (D-195).

### Zbroje (Candy, według zasad `swiat/postacie/EKWIPUNEK.md`)
Zasady: twarz kota zawsze odsłonięta, uszy w hełmie, rękawice tylko na dłoń, buty do kolana.
- **Wojownik:**
  - **Caravan Guard** (Strażnik Karawany): hełm z szalem i dziurami na uszy, kamizelka z płytkami, pas z sakiewkami;
  - **Scarab Plate** (Pancerz Skarabeusza): lśniące płyty karmel z turkusem.
- **Zwiadowca:**
  - **Dune Runner** (Biegacz Wydm): gogle na czole, szalik, lekka kurtka w paski;
  - **Mirage Cloak** (Płaszcz Fatamorgany): opalizująca peleryna.
- **Mag:**
  - **Star Astronomer** (Astronom Pustyni): szata w gwiazdy, astrolabium przy pasie;
  - **Pharaoh Cat Robes** (Szaty Kociego Faraona): nakrycie głowy w pasy, złoty kołnierz.
- Rzadkości jak w Dżungli: zwykłe, epickie, legendarne. Kompletne sety dają premie (pasywki setów).

### Składniki do kuźni
| Składnik (gra / robocza) | Z kogo | Ranga |
|---|---|---|
| Scarab Shell / Skorupka skarabeusza | Scarab Roller | Common |
| Whirl Salt / Kryształ soli wiru | Sandwhirl | Common |
| Cactus Stinger / Kolec kwiatogona | Thorntail Scorpion | Common |
| Sphinx Whisker / Wąs sfinksa | Sandstone Sphinx | Rare |
| Hourglass Sand / Złoty piasek klepsydry | Hourglass Guardian | Legendary |

### Biżuteria (D-281)
- Pustynia dochodzi jako **czwarta kraina w puli jednej sakwy**: odblokowuje się po Strażniku Dżungli, a ikona i poświata sakwy dostają wersję pustynną.
- Na później: 3 nowe sztuki pustynne, np. **Amber Scarab** (Skarabeusz w Bursztynie), **Sun Disc Charm** (Talizman Tarczy Słońca), **Oasis Drop Ring** (Pierścień Kropli Oazy). To osobna decyzja, bo dziś mamy 33 sztuki wspólne dla krain.

---

## 5. Pety — Desert Egg (inkubator w Oazie, D-059, D-060)
Pięć petów jak w Bagnie i Dżungli. Charaktery i popisy rzadkich petów są w stylu z notatki [[Pety Bagna i Dżungli — wersja Candy Sky (propozycja)]].

| Pet | Rzadkość | Charakter i ruch | Popis i efekt |
|---|---|---|---|
| **Cactuskin** (Kaktusik) | Common | mały kaktus w doniczce, który drepcze. Przytula się i robi „au”, bo kłuje | brak |
| **Fennec Pup** (Fenek) | Uncommon | lisek z ogromnymi uszami. Uszy kręcą się jak radary, kiedy coś usłyszy | brak |
| **Camel Calf** (Wielbłądek) | Rare | wielbłądek z garbem jak kulka lodów. Przeżuwa i pluje kwiatkiem | brak |
| **Sun Scarab** (Skarabeusz Słońca) | Epic | popis „Sunrise Roll”: toczy przed sobą małe słońce, które wschodzi nad nim | złote iskry, krąg światła na ziemi, fala |
| **Little Sphinx** (Sfinksik) | Legendary | popis „Riddle of the Sands”: siada jak posąg, oczy rozbłyskują, nad głową wirują hieroglify-kropki, potem „mew” | kręgi piasku na orbitach, świecące ślady łap, słup złotego światła, dwie fale |

---

## 6. Struktury i modele do zbudowania (lista dla generatora pasa)
Wszystko z klocków w stylu Candy Sky, w generatorze `swiat/pustynia_pas/` na wzór `swiat/dzungla_pas/`: `plan.py`, `teren.py`, `miejsca.py`, `kulisy.py`, `generuj.py`, `sprawdz.py`, `podglad.py`.

- **Teren:**
  - płyta piasku, wydmy z klinów i kul w kulisach;
  - Karawanowy Trakt i plamy jaśniejszego piasku;
  - niecka solna z różowymi kryształami, staw oazy bez kolizji;
  - ściany wąwozu z warstw jak tort, posadzka ruin i mozaika areny.
- **Rośliny** (`rosliny.py`):
  - kaktusy z kulek i kapsuł (3 rodziny: kolumnowy, kulka, opuncja z płaskich dysków);
  - palmy z kulistymi koronami;
  - suche krzaczki-kulki, kwiatki pustyni (różowe i żółte), trawa kępkami przy oazie.
- **Miejsca:**
  - Oaza Przybycia: inkubator na cokole z kafli, Kamień Powrotu z piaskowca, namiot w pasy, karawana z wielbłądem-rekwizytem i skrzynkami;
  - kojce z murków-herbatników;
  - łuk skalny nad Traktem, wiszący mostek;
  - ruiny świątyni: kolumny, połamane posągi kotów, schody;
  - Krąg Klepsydry: arena, cztery obeliski z kryształami, wielka klepsydra;
  - Brama do Gór: łuk, wrota, kłódka.
- **Kulisy:** mesy-torty, wydmy-bezy, pastelowa piramida schodkowa (punkt orientacyjny), latawce, niewidzialne ściany, dalekie tło (`swiat/biomy/dalekie_tlo.py`), balon karawany po stronie klienta.
- **Efekty (lekkie, budżet na telefon):** wiry piasku przy Sandwhirlach, sypiący się złoty piasek w klepsydrze, drżenie powietrza (efekt kamery, PC), iskry soli.
- **Budżet:** ok. 9 000 części w długim projekcie i ok. 5 200 w krótkiej mapie gry, czyli tyle co w Dżungli.
- **Postacie:** 5 modeli potworów w Blenderze (`swiat/postacie/<id>.py`, szkielet „stwor”, klipy jak wyżej), 5 petów, jajko Desert Egg w stylu Candy.
- **Gra:** `swiat/pustynia_pas_gra/` na wzór `dzungla_pas_gra`:
  - przeciwnicy ×k, poziomy stref, Diamenty 8/16/16;
  - pierwsza wygrana: Sun Gem;
  - wpis krainy w `swiat/teleport_chmury/krainy.json` z atrybutem `PokonalStraznikaPustyni` dla teleportu, D-281 i postępu;
  - brama u 3754.

---

## 7. Teksty w grze (angielski)
- **Baner krainy:** „SUNPAN DUNES”.
- **Bramy i podpowiedzi:**
  - wejście: „Defeat the Jungle Guardian to enter”;
  - brama do Gór: „Defeat the Hourglass Guardian to open”.
- **Strefy:** Arrival Oasis, Rolling Dunes, Whirl Flats, Cactus Canyon, Sphinx Ruins, Hourglass Ring.
- **Przedmiot pierwszej wygranej:** „Sun Gem — Activates the teleport gate.”

---

## 8. Do decyzji (przed budową)
- **Kiedy budować:** przed wydaniem albo jako „Update 1: Desert” po wydaniu. Polecam po wydaniu.
- **Nazwy:** „Sunpan Dunes” i nazwy potworów zostają czy do zmiany.
- **Sfinks:** rzadki potwór-kot zostaje (dobry na zrzuty) czy zamiast niego coś innego.
- **Strażnik:** dwie fazy klepsydry to nowa reguła w silniku walki (ok. 1 dzień pracy agenta Karola) albo pierwsza wersja na samej kolejności umiejętności.
- **Poziomy 45–65:** do potwierdzenia, gdy ruszy liczenie ekonomii z D-280.

---

## 9. Kolejność prac i koszt (szacunek)
1. **Plan pasa i podglądy offline** (generator, kontrola, rzut z góry), bez Studio: ok. 1 dzień. Najpierw akceptacja rzutu.
2. **Potwory:** jeden pilot do akceptacji (Scarab Roller z klipami), potem reszta i Strażnik: ok. 3–4 dni.
3. **Dane walki i kalkulator D-069:** ok. 1 dzień.
4. **Ikony** (jeden arkusz Higgsfield, ok. 30 ikon: bronie, tarcze, składniki, pety, Sun Gem) po akceptacji: ok. 1 dzień.
5. **Modele broni i zbroi z ikon** (`modele-z-ikon`): ok. 3–4 dni.
6. **Pety, jajko, scenka wyklucia** (wzór z bieżącej pracy nad jajkami Candy): ok. 2 dni.
7. **Budowa w Studio**, krótka mapa i próby Play (brama, teleport, Strażnik, Sun Gem): ok. 2 dni.

Razem ok. 2–3 tygodnie pracy agentów, z czego najwięcej zajmują modele. Pas Lasu, Bagna i Dżungli jest Karola, więc generator pasa robimy w porozumieniu z nim (D-275 pozwala Pawłowi, ale on zna przycinarkę).

## Powiązane
- [[Biomy — zarys siedmiu kolejnych]]
- [[Pety Bagna i Dżungli — wersja Candy Sky (propozycja)]]
- [[Sety epickie, legendarne i Unique — Bagno i Dżungla (propozycja)]]
- [[Walka — umiejętności, efekty i przeciwnicy (zestawienie)]]
- [[Rejestr decyzji]] (D-061, D-069, D-075, D-076, D-077, D-214, D-271, D-278, D-281)

## Warstwa gry (stan 17.12.2026)
*Agent Karola, zadanie „Paweł na wakacjach: Pustynia”. Status notatki zostaje `propozycja`; Pustynia zamknięta dla graczy do decyzji o wyglądzie potworów (pytanie 244).*
- **W Studio:** `Workspace/PustyniaPasGra` (pakiet `swiat/pustynia_pas_gra`) na mapie `PustyniaPasSzkic`: pięć gatunków na poziomach 45–65, walki na arenie Pustyni z rigami i efektami Pawła, łup w danych gracza, rozpad Strażnika po łupie, brama Szczytów „wkrótce”.
- **Dwa zamki:** nazwa mapy (Dżungla trzyma „Desert coming soon”) i brak wpisu w `tools/publikacja_bc.json`. Jak otworzyć: `swiat/pustynia_pas_gra/README.md`.
- **Balans (propozycja):** Sfinks z 8–15% na 34–46%, Strażnik z 15–22% na 33–36% wygranych klas wzorcowych; zwykłe potwory 64–84% jak w Dżungli. Tabela przed i po: README pakietu.
- **Jajko Pustyni:** ikony pięciu petów (wycinki z planszy renderów), napisy w scenkach, pet po wykluciu w rozmiarze ze świata. Kupna prawdziwym E próba nie potwierdziła (do sprawdzenia ręcznie).
- **Kuźnia Pustyni (17.12.2026):** 5 składników z łupu (tabela w §4, ikony to wycinki potworów w nowym stylu), kraina `pustynia` w kuźni (Lv 31–40); w puli trzy legendy Lv 40 — Hourglass Warden (Wojownik, z młotem i tarczą Sundial Shield), Sphinx Gaze (Zwiadowca, łuk), Cat Pharaoh (Mag, berło) — w Roblox z efektami `Swiec_`, w Indexie, premiach setów, przymierzalni i walce. Brakujące szczeble (zwykłe, rzadkie, epickie) kuźnia bierze na razie z Dżungli. Nazwy legend różnią się od listy w §4 (szkic) — do ujednolicenia przy kolejnych setach.
- **Braki:** przelot pierwszego wejścia, questy Karczmy, wpisy Indexu potworów, ikony potworów w panelu walki, zwykłe i epickie sety Pustyni, Pustynia w AutoWalce i teleporcie.

## Szkic pasa (stan)
*Stan na 16.12.2026, agent Pawła. Mapa stoi w Studio na polecenie Pawła („może spróbujmy zacząć w Studio budowę, najwyżej potem będziemy poprawiać”), bez potworów i bez wejścia dla graczy. Status notatki zostaje `propozycja`.*

**W Studio od 16.12.2026:**
- `Workspace/PustyniaPasSzkic` — krótka mapa (6 298 części, 25 s biegu), `Workspace/PustyniaPasTlo` — dalekie tło (418 części: mesy, piramidy, wydmy, góry ze śniegiem za bramą). Zdjęcie: `swiat/pustynia_pas/podglad/studio_16_12.jpg`.
- **Nazwa robocza kontenera jest celowa.** Serwer Dżungli na widok `PustyniaPas` usuwa ścianę „wkrótce” i wpuszcza graczy. Nazwa wraca do `PustyniaPas` razem z warstwą gry (`PustyniaPasGra`).
- **Kolory:** oświetlenie gry wybiela pastele, więc generator na końcu dosyca kolory (`kolor_pod_swiatlo`).
- Zapowiedź Pustyni z końca Dżungli i grupa `Koniec` jej tła są usunięte.

**Poprawki po spacerze Pawła (16.12.2026, wieczór):**
- **Whirl Flats = pole różowych kryształów** na jasnym różowym piasku. Błękitne panwie, kałuże, kule i pęknięcia z opisów niżej już nie istnieją.
- **Woda i mostki:** kanał za Oazą i bród przed kryształami mają prawdziwe koryto, nad nimi wypukłe mostki z poręczą (szczyt 2,1). Z wody wychodzi się bez skoku.
- **Oaza:** nowy wielbłąd z wozem, staw z 7 palmami, pasiasty namiot, zabudowane oba boki; resztki Dżungli za bramą usunięte.
- **Migotanie:** warstwy gruntu co 0,05; pilnuje tego `swiat/biomy/migotanie.py`.
- **Muzyka:** własny utwór (`muzyka_08_pustynia_petla`) wgrany i podpięty 16.12.2026, gra w Play.
- **Potwory i jajko:** styl pięciu potworów przyjęty, jajko w wariancie B (D-293, Paweł 16.12.2026), Strażnik Klepsydry od nowa i przyjęty, pozostałe cztery potwory do przerobienia na jego wzór (D-295); szkice w `swiat/pustynia_potwory/podglad/`, modeli w grze jeszcze nie ma.
- Zdjęcie z gry: `swiat/pustynia_pas/podglad/gra_16_12_poprawki.jpg`.

- **Co jest:** pakiet `swiat/pustynia_pas/` (plan, generator, kontrola, podglądy) zrobiony na wzór Dżungli-pasa. Układ to Dżungla przesunięta o 940 st (u 2814–3760), więc przycinarka Karola może go skrócić tak samo jak poprzednie krainy.
- **Liczby:** 10 369 części (Dżungla 9 305; szkic 9 348, po rundzie 1 poprawek 9 441), kontrola 0 błędów i 1 ostrzeżenie (wymiary potworów to szacunek, bo modeli jeszcze nie ma). Próba skrócenia w pamięci dała 5 313 części i 25 s biegu od przybycia do bramy.
- **Poprawki struktur (15.12.2026):** piramida schodkowa z gzymsami, schodami i świątynką oraz okno w kulisach, żeby było ją widać z Traktu; Skalny Łuk jako prawdziwy łuk z segmentów; kulisy w pięciu wariantach sylwetki zamiast jednakowych wież; zagrody walki ze schodkowym brzegiem, pralinkami, znakiem i płotkiem (place walki r 12 puste); ciemniejsza sól w Whirl Flats, na której widać Trakt; dopracowane Posągi Kotów i filary bramy. Przed i po: `swiat/pustynia_pas/podglad/przed_po.jpg`.
- **Poprawki, runda 2 (16.12.2026):** Whirl Flats ma błękitne panwie solne w zagrodach i różową skorupę między nimi (strefa przestała być jedną różową plamą), trzy miejsca z kryształami soli i kałużą solanki przy Trakcie; zagrody dostały krawężnik z pralinkami, wysokie kępy za brzegiem i większe znaki; piramida jest wysoka (44,5) i ma ramę w kulisach; pierwszy rząd kulis ma skały w wariantach; dopracowane Balon, Kaktus-Olbrzym i Klepsydra. Przed i po: `swiat/pustynia_pas/podglad/przed_po_2.jpg`.
- **Styl:** pierwsza kraina rysowana od razu w Candy Sky (pastele, kule i walce, gładki materiał), bez przeróbki po fakcie. Ściąga stylu dla następnych krain: `swiat/pustynia_pas/STYL_CANDY.md`.
- **Podglądy:** `swiat/pustynia_pas/podglad/plansza.jpg` (wszystko na jednej planszy), `gora_strefy.jpg` (rzut z góry ze strefami) i sześć ujęć. To rysunek z brył, nie wygląd z Roblox.
- **Potwory:** tylko miejsca (pętle, domy, plac Strażnika). Modeli, danych walki, ikon i petów ten szkic nie obejmuje.

Odstępstwa od opisu wyżej:
- **Wielka Klepsydra stoi z boku areny** (u 3728, v 27; wysokość 34), nie w jej środku, bo środek to plac walki Strażnika i musi być pusty. W środku jest płaska mozaika zegara słonecznego.
- **Piramida stoi bliżej niż w opisie** (lewe kulisy; bok 40, wysokość 44,5 ze świątynką — w pliku planu nadal zapisane 32 × 48), bo części pasa muszą się mieścić w 90 st od osi. Daleka, wielka piramida wymaga dalekiego tła, które robi Karol.
- **Kamień Powrotu i stanowisko jajka** mają wymiary i punkty E jak w poprzednich krainach, ale własny wygląd z piaskowca.
- **Zagrody mają kształt koniczyny**, nie fasolki: place walki wokół węzłów pętli pokrywają prawie całą zagrodę, więc brzeg i ozdoby stoją dopiero za nimi.
- **Whirl Flats ma błękitne panwie solne zamiast biało-różowej soli** z opisu wyżej: biała sól nie da kontrastu z kremowym Traktem. To propozycja do oceny, nie decyzja.
- **Słabe miejsca do oceny w Roblox:** środek zagród nadal jest płaski (plac walki musi być pusty), kryształy soli stoją w środku zagród Whirl Flats, części jest więcej niż własny cel 9 500.

Zostaje do zrobienia:
- wypchnąć wpis Pustyni w `swiat/biomy/wymiary_pasa.json`, odświeżyć mapę i dane Dżungli (czeka na koniec pracy Karola nad balansem walki, te same pliki),
- pięć potworów (modele, animacje, dane walki), warstwa gry, potem przedmioty i pety,
- pomiar na telefonie.

Szczegóły: `swiat/pustynia_pas/README.md`.
