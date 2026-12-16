---
status: propozycja
tags: [gra, przedmioty, zestawy, rzadkość, unique]
źródło: "prośba Pawła w Claude Code 2026-12-02 („po jakimś epickim secie legendarnym oraz unique… zaczynając od krainy bagien, bagna mają maks tylko legendarny, i po dwa mega dowalone, może z animacjami, unique sety dla każdej klasy”); nazwy, efekty i liczby — agent"
---
# Sety epickie, legendarne i Unique — Bagno i Dżungla (propozycja)

> [!info] W skrócie
> - Paweł 2.12: na krainę **set epicki i set legendarny**; w Bagnie pełne pięć setów na klasę (3 zwykłe na wzór Lasu, epicki, legendarny o „mega epickim” wyglądzie) dla każdej klasy (jak w [[Rejestr decyzji#D-193 Przedmioty: sklep z puli odblokowanych krain, pięć zestawów na strefę|D-193]]); **Bagno kończy się na Legendary**, a od Dżungli dochodzą **po dwa sety Unique na klasę** — „mega dowalone”, z animacjami (D-195).
> - Razem: 15 setów w Bagnie, 15 w Dżungli (od 2.12 pięć na klasę), 3 Unique na start (jeden na klasę) + 6 pomysłów w zapasie. Wszystko poniżej to propozycja: nazwy, efekty i liczby są robocze.
> - Efekty zbudowane w miarę możliwości z tego, co silnik walki już zna ([[Walka — umiejętności, efekty i przeciwnicy (zestawienie)]]); nowe mechaniki oznaczone **(nowe)**.

## Co już mamy (2.12.2026)
**W grze** (pula kuźni `swiat/kuznia/zrodla/DaneKuzni.luau`):
| Kraina | Mag | Zwiadowca | Wojownik |
|---|---|---|---|
| Las | **5 zestawów**: Domowy Czarodziej (Szlafrok w Gwiazdki…), Piknikowy Mag (Peleryna z Obrusa…), Nocny Mędrzec (Szata z Zasłony…), Alchemik, Zielarz + 6 broni (Różdżka z Patyka … Kostur Ucznia) | **5 zestawów**: Włóczęga (Kurtka z Kory…), Grzybiarz, Drwal, Kłusownik, Tropiciel z Futrem + 6 broni i Łuk Gaju | 1 zestaw: Leśny Strażnik |
| Bagno | 1: Szaman Topieli | 1: Wężowa Łuska | 1: Topielec |
| Dżungla | 1: Kapłan Słońca | 1: Jaguar | 1: Słońce |

**Gotowe ikony, wgrane do Roblox 29.11, ale jeszcze nie w puli kuźni** (`swiat/postacie/ikony_zestawow.json`, pole `uzycie_gry: false`):
- Bagno: 4 zestawy zbroi wspólnej dla klas (propozycja D-173) — Wędkarz (Ceratowy Płaszcz…), Muchomor (Wiklinowa Kamizelka…), Moskitiera (Kamizelka z Packą…), Skorupa (Napierśnik z Grzybieni…); bronie po 4 na klasę (Miecz z Wiosła, Szabla Węgorza; Trzcinowy Łuk, Ościany Łuk; Wędka Czarodzieja, Kostur Topieli…).
- Dżungla: 4 zestawy wspólne — Turysta (Koszula w Ananasy…), Kokos, Papuga, Strażnik Świątyni; bronie po 4 na klasę (Maczeta Turysty, Ananasowy Miecz; Bananowy Łuk, Tęczowy Łuk; Kij do Selfie, Papuzi Kostur…).
- Wyjątkowe: zbroja Ucznia (Mag) i Tropiciela (Zwiadowca) — są jako stroje kota (`src/shared/StrojeKota.luau`), ale nie w kuźni; Kartonowy Bohater (wspólny) — tylko ikony.
- Wojownik nie ma w Lesie broni z puli Lv 1–10 ani nowych zestawów; arkusze „Podwórkowego Rycerza” to tylko poglądy.

Wniosek: zwykłe zestawy Bagna i Dżungli są zaprojektowane (4 + 1 na krainę ≈ „trzy zwykłe” z D-193 z zapasem). Sety niżej to brakujące piętro: epicki, legendarny i Unique.

## Zasady (propozycja)
- ~~**Las ma tylko zwykłe sety**~~ (zmienione 16.12 przez D-285 Karola: każda kraina ma set epicki i legendarny na klasę — [[Sety epickie i legendarne Lasu oraz epickie Dżungli (propozycja)]]) (Paweł 2.12: „Las nie ma mieć tych setów, tak ustaliliśmy”) — epickie i legendarne od Bagna, Unique bez krainy. Sety Wojownika do Lasu są w `assets/refs/przedmioty_rycerz/` (Podwórkowy, Targowy, Kuchenny, Mleczarz, Giermek — pula Lv 1–10) razem z tarczami (`tarcze_zestawow.png`), ale jeszcze nie w katalogu gry.
- **Rzadkość setu = minimalna rzadkość egzemplarza.** Część setu epickiego wypada co najmniej jako Epic, legendarnego jako Legendary. Godzi to D-193 (sety epickie i legendarne) z D-194 (rzadkość należy do egzemplarza; zwykłe przedmioty krainy wypadają jako C/R/E/L).
- **Progi premii: 2 i 4 części** z broni, hełmu, klaty i pasa — te sloty mają wszystkie trzy klasy (Kot-Mag nie ma dziś rękawic, butów ani drugiej ręki). Pozostałe części dają tylko statystyki.
- **Unique to 3 części: broń, hełm, klata** (D-194: osobne przedmioty). Premia przy 3 częściach, w tym **animacja**: wejście do walki, własny cios przy pełnej manie i aura widoczna w miasteczku dla innych graczy. Same części bez kompletu działają jak mocne legendy.
- **Skąd:** z kuźni (D-214) z tokenem krainy. Unique tylko przy szczęściu L ≥ 96 (czyli ze składnikiem strażnika), np. 1% — tak jak przewiduje [[Kuźnia i enchanter — dane i balans (propozycja)]]. Pojawienie się Unique na bębnie ma pryzmatyczną animację (D-195).

## Bagno (maks. Legendary) — pięć setów na klasę
Paweł 2.12 (druga prośba): sety Bagna dla każdej klasy na wzór pozostałych (Las: cztery śmieszne zestawy z domu i podwórka + jeden wyjątkowy) i po jednym „mega epicko wyglądającym” legendarnym na klasę. Układ według D-193: **3 zwykłe + 1 epicki + 1 legendarny**. Sloty jak w nowych zestawach Lasu: hełm, klata, rękawice, pas, buty i broń (tarcze wojownika osobno, jak w [[Zadania]]).

- **Broń zwykłych i epickich jest już gotowa:** każda klasa ma 4 bronie Bagna z ikonami wgranymi 29.11 (`swiat/postacie/ikony_zestawow.json`), a każda broń pasuje motywem do jednego ze wspólnych zestawów (Wędkarz, Muchomor, Moskitiera, Skorupa). Sety niżej są zbudowane wokół tych broni — nowa broń tylko w legendach.
- **Zasady wyglądu (Karol 29.11):** twarz zawsze odsłonięta (siatki, welony i kaptury za twarzą, nie przed nią), uszy kota w hełmie albo w osłonach w kształcie uszu (D-156), rękawice tylko na dłoń, buty do kolana, przy pasie małe rzeczy z boku, broń z jednym chwytem.

### Wojownik
| Set | Hełm | Klata | Rękawice | Pas | Buty | Broń |
|---|---|---|---|---|---|---|
| Flisak | Słomkowy Kapelusz Flisaka (z korkiem na sznurku) | Kamizelka Ratunkowa z Korków | Rękawice z Dętki | Pas z Liny Cumowniczej | Kalosze z Kotwiczką | Miecz z Wiosła ✔ |
| Rycerz Muchomor | Hełm z Kapelusza Muchomora (niska kopuła w kropki) | Kirys z Huby | Rękawice z Kory | Pas z Koszyczkiem Kurek | Buty z Purchawkami | Miecz z Huby ✔ |
| Komarnik | Hełm z Moskitierą (siatka z tyłu i po bokach) | Napierśnik z Packą na Muchy | Rękawice z Siatki | Pas ze Słoikiem Świetlików | Buty z Ważkami | Komarza Szpada ✔ |
| **Epicki: Pancerz Kłodokłapa** | Hełm z Czaszki Kłodokłapa (zęby wokół czoła) | Zbroja z Kory i Łusek | Rękawice-Paszcze | Pas z Zębów | Buty z Pazurami | Szabla Węgorza ✔ |
| **Legendarny: Król Topieli** | Korona-Hełm z Płetwą (turkusowa płetwa grzbietowa zamiast pióropusza, osłony uszu jak płetwy, perła na czole) | Zbroja Przypływu (ciemny brąz, turkusowe łuski, naramienniki z małży z perłami) | Rękawice z Perłowych Łusek | Pas z Klamrą-Muszlą | Nagolenniki Przypływu | **Ostrze Przypływu** — nowe: tasak z ciemnego brązu, po klindze płynie woda, w głowicy świecąca perła |

Legenda wygląda „wow”, bo **się rusza**: woda stale spływa po krawędziach zbroi i klingi, wokół unoszą się krople, perły pulsują turkusem; przy krytyku spod nóg tryska fontanna. Premie: 2 części — Życie +6%; 4 części — raz na walkę, poniżej 30% życia, darmowa Kamienna skóra („Perła się zamyka”, **nowe: wyzwalacz**).

### Zwiadowca
| Set | Hełm | Klata | Rękawice | Pas | Buty | Broń |
|---|---|---|---|---|---|---|
| Szperacz | Kaptur z Sieci Rybackiej (sieć opada na kark) | Kurtka z Worka Jutowego | Rękawice Wędkarskie bez Palców | Pas z Pływakami | Kalosze z Dziurą | Proca z Wyrzuconego Drewna ✔ |
| Trzcinowy Włóczęga | Kapelusz z Trzciny | Kamizelka z Pałki Wodnej | Rękawice z Sitowia | Pas z Pałek | Łapcie z Sitowia | Trzcinowy Łuk ✔ |
| Łowca Ważek | Gogle Ważki (na czole) | Kurtka ze Skrzydełkami | Rękawice Łapacza | Pas z Siateczką | Buty Skoczka | Łuk Ważki ✔ |
| **Epicki: Strój Rechotka** | Żabi Kaptur z Oczkami | Kamizelka z Liści Grzybieni | Płetwiaste Rękawice z Przyssawkami | Pas z Muszelek | Płetwiaste Buty | Ościany Łuk ✔ |
| **Legendarny: Łowca Błędnych Ogników** | Kaptur Cienia Mokradeł (czarno-zielony, z wyciętymi uszami, oczy świecą turkusem spod daszka — twarz widać) | Płaszcz z Mgły (brzeg płaszcza rozpływa się w mgłę) | Karwasze z Czarnego Dębu | Pas z Latarenką Ognika | Buty z Mchu i Srebra | **Łuk Błędnych Ogników** — nowe: łuk z czarnego dębu bagiennego, zamiast cięciwy nić światła, strzały to turkusowe ogniki |

Animacja: trzy ogniki krążą wokół kota, strzał zostawia świetlistą smugę, a płaszcz stale dymi mgłą. Premie: 2 części — Krytyk +2%; 4 części — każdy krytyk nakłada Truciznę (**nowe: wyzwalacz**).

### Mag
| Set | Hełm | Klata | Rękawice | Pas | Buty | Broń |
|---|---|---|---|---|---|---|
| Czarodziej Wędkarz | Kapelusz z Przynętami | Kamizelka Wędkarska w Gwiazdki | Rękawice z Haczykami | Pas z Pudełkiem Haczyków | Kalosze w Gwiazdki | Wędka Czarodzieja ✔ |
| Zarodnikarz | Kapelusz Kania (szeroki grzyb) | Szata z Mchu | Rękawiczki z Grzybni | Pas z Fiolkami Zarodników | Pantofle z Purchawek | Kostur Zarodników ✔ |
| Świetlikarz | Szlafmyca z Latarenką | Peleryna Nocnego Łowcy | Mitenki z Siatki | Pas ze Słoikiem Świetlików | Filcowe Buty z Dzwoneczkiem | Kostur z Siatką na Świetliki ✔ |
| **Epicki: Szaty Bulgotnika** | Kapelusz z Bąblami | Szata w Bąble | Rękawice Bulgotnika | Pas z Bulgoczącym Słojem | Buty z Błota | Kostur Topieli ✔ |
| **Legendarny: Arcydruid Pradawnej Ropuchy** | Wielki Mszysty Kapelusz (świecące grzybki i świetliki na rondzie) | Szata Żywego Mchu (mech rośnie i faluje, złote runy) | Rękawice z Korzeni | Pas ze Złotą Ropuszką | Trzewiki z Kory | **Kostur Pradawnej Ropuchy** — nowe: sękaty kostur, na szczycie złota ropucha trzymająca zieloną kulę |

Animacja: świetliki krążą wokół kapelusza, kula w łapach ropuchy pulsuje, a przy pełnej manie ropucha **rechocze** i wypuszcza zieloną falę (humor zostaje, wygląd jest bohaterski). Premie: 2 części — Moc +5%; 4 części — przy pełnej manie fala spowalnia przeciwnika (Spowolnienie).

### Arkusze referencyjne Bagna (2.12.2026)
Paweł 2.12: 4 generacje Higgsfield w 2K (po 1,5 kredytu, razem 6): po jednym arkuszu zwykłych i epickich setów na klasę (bez broni — są z 29.11) i jeden arkusz trzech legend. Pliki: `assets/refs/przedmioty_bagno/` (opis i lista poprawek w `CZYTAJ.md`). Do poprawy: siatka przed twarzą w hełmie Komarnika, zamknięta przyłbica Króla Topieli i rękawice legend sięgające przedramienia.

### Uwaga agenta (D-114)
- **Koszt:** 15 setów × 6 = 90 przedmiotów, z czego 12 broni już ma ikony → **78 nowych ikon i modeli**. Tańszy wariant: jako zwykłe wziąć gotowe **wspólne zestawy Bagna** (20 ikon wgranych 29.11, propozycja D-173) z bronią klasy, a nowe robić tylko epickie i legendarne (3 × 2 × 5 zbroi + 3 bronie = 33 przedmioty). Wybór w pytaniu 157.
- Komarnik i Szperacz: siatki przy hełmach muszą wisieć z tyłu i po bokach — przegląd 29.11 odrzucił „Net Veil Hat” za welon przed twarzą.

## Dżungla — pięć setów na klasę (propozycja 2.12.2026)
Paweł 2.12 („zaproponuj sety dla dżungli: 3 zwykłe, 1 epik, 1 legendarka”) — układ D-193 jak w Bagnie. ✔ = ikona już wgrana (29.11, `swiat/postacie/ikony_zestawow.json`) albo model już w grze (pula kuźni). Zasady wyglądu jak w Bagnie: twarz odsłonięta, uszy kota w hełmie, rękawice tylko na dłoń, buty do kolana.
- **Zwykłe:** wokół trzech gotowych broni Dżungli każdej klasy (motywy wspólnych zestawów D-173: Turysta, Kokos/Ananas, Papuga), z humorem jak w Lesie i Bagnie.
- **Epicki = dzisiejsze złote zestawy Dżungli** (Słońce, Jaguar, Kapłan Słońca) — modele są już w grze, dochodzi czwarta broń z ikoną; Magowi brakuje tylko rękawic i butów.
- **Legendarny** jak w tej notatce wcześniej; u Zwiadowcy i Maga legenda jest „mroczną wersją” epika (Złoty Jaguar → Jaguar Cienia, Kapłan Słońca → Kapłan Zaćmienia) — czytelny cel: „ulepsz złoty set do legendy”.
- **Premie:** progi 2 i 4 części; zwykłe i epickie tylko z tego, co silnik już zna (procent statystyk, unik, krytyk, blok, moc, łup) — premie setów wymagają jednak pracy w silniku (uwagi niżej).

### Wojownik
| Set | Hełm | Klata | Rękawice | Pas | Buty | Broń | Premia 2 / 4 części |
|---|---|---|---|---|---|---|---|
| Turysta z Maczetą | Kask Korkowy z Wiatraczkiem | Koszula w Ananasy pod Kamizelką | Rękawice Rowerowe | Saszetka na Biodro | Sandały ze Skarpetami | Maczeta Turysty ✔ | Życie +3% / łup Rybek +5% |
| Ananasowy Rycerz | Hełm z Ananasa (liście jak pióropusz) | Zbroja z Łusek Ananasa | Rękawice z Liści | Pas z Plastrami Ananasa | Buty z Łupin | Ananasowy Miecz ✔ | Pancerz +6% / Cios +3% |
| Papuzi Pirat | Kapelusz Pirata z Papugą na Rondzie | Kamizelka w Pióra | Rękawice z Piór | Pas z Kompasem | Buty z Klamrami | Pierzasta Szabla ✔ | Krytyk +1% / Zysk many +8% |
| **Epicki: Strażnik Słońca** | Hełm Słońca z Pióropuszem ✔ | Złota Zbroja Słońca ✔ | Rękawice z Jadeitem ✔ | Pas z Jadeitowym Dyskiem ✔ | Złote Buty z Jadeitem ✔ | Ostrze Słonecznego Kamienia ✔ | Pancerz +10% / Blok +3% |
| **Legendarny: Zbroja Pancernika Ruin** | Hełm z Płyt Ruin (runy świecą, osłony uszu z kamienia) | Pancerz Ruin (płyty jak u pancernika) | Kamienne Rękawice | Pas z Runicznym Kamieniem | Buty-Kolumny | Topór Zwalonej Świątyni (nowe) | Blok +4% / udany blok oddaje 30% obrażeń **(nowe: odbicie)** |

### Zwiadowca
| Set | Hełm | Klata | Rękawice | Pas | Buty | Broń | Premia 2 / 4 części |
|---|---|---|---|---|---|---|---|
| Poszukiwacz Skarbów | Kapelusz z Lupą przy Rondzie | Kamizelka z Kieszeniami na Mapy | Rękawice bez Palców | Pas z Kompasem i Latarką | Buty Trekkingowe | Łuk z Mapą Skarbów ✔ | Szczęście +4% / łup Rybek +5% |
| Bananowy Łucznik | Opaska z Liścia Banana | Kurtka z Liści Bananowca | Rękawice ze Skórki Banana | Pas z Kiścią Bananów | Łapcie z Łyka | Bananowy Łuk ✔ | Zręczność +4% / Unik +1% |
| Tęczowa Papuga | Czapka z Grzebieniem Papugi (uszy kota przez otwory) | Pierzasta Peleryna ✔ | Pierzaste Rękawice ✔ | Pas z Piórami ✔ | Buty z Pazurkami ✔ | Tęczowy Łuk ✔ | Krytyk +1% / mnożnik krytyka +4% |
| **Epicki: Złoty Jaguar** | Pióropusz Jaguara ✔ | Kirys ze Złotym Pektorałem ✔ | Rękawice z Jadeitową Bransoletą ✔ | Pas Jaguara ✔ | Złote Buty Jaguara ✔ | Łuk Jaguara ✔ | Unik +2% / Krytyk +2% |
| **Legendarny: Pióra Jaguara Cienia** | Maska Cienia tylko na czoło (twarz odsłonięta) | Płaszcz w Czarno-Złote Cętki | Pazury Cienia (na dłoń) | Pas z Kłami | Ciche Buty Łowcy | Łuk Cienia (nowe) | Krytyk +2%, mnożnik krytyka +5% / przez 2 pierwsze tury Unik +25% **(nowe)** |

### Mag
| Set | Hełm | Klata | Rękawice | Pas | Buty | Broń | Premia 2 / 4 części |
|---|---|---|---|---|---|---|---|
| Influencer Dżungli | Panama z Okularami na Czole | Hawajska Koszula w Gwiazdki | Rękawiczki do Ekranu | Pas z Powerbankiem | Klapki w Gwiazdki | Kij do Selfie ✔ | Moc +3% / łup Rybek +5% |
| Kokosowy Szaman | Czapka z Połówki Kokosa | Szata z Włókna Kokosa | Rękawice z Łupin | Pas z Kokosowymi Miseczkami | Sandały z Kory | Kokosowa Laska ✔ | Inteligencja +4% / Zysk many +8% |
| Papuzi Wróżbita | Turban z Piórami Papugi | Pierzasta Szata | Rękawice z Kolorowych Piór | Pas z Dzwoneczkami | Pantofle z Piórami | Papuzi Kostur ✔ | Moc +4% / Trwanie podpalenia +1 |
| **Epicki: Kapłan Słońca** | Tiara Słońca ✔ | Szata Kapłana Słońca ✔ | Rękawice ze Złotymi Pierścieniami (nowe) | Szarfa z Jadeitem ✔ | Sandały z Jadeitem (nowe) | Kostur Złotego Słońca ✔ | Moc +5% / Kula ognia +10% |
| **Legendarny: Insygnia Kapłana Zaćmienia** | Korona Czarnego Słońca | Szata Zaćmienia (złoto na czerni) | Rękawice z Obsydianu | Pas z Czarnym Dyskiem | Trzewiki Cienia | Berło Zaćmienia (nowe) | Trwanie podpalenia +2 / Kula ognia +25%, podpalenie od niej kumuluje się ×2 **(nowe: stosy)** |

Animacje legend (moment do klipu): Pancernik — runy na płytach rozbłyskują przy bloku, a kot na chwilę zwija się w kamienną kulę; Jaguar Cienia — kot zostawia smugę cienia przy uniku, cętki świecą złotem przy krytyku; Kapłan Zaćmienia — nad kotem przesuwa się czarna tarcza zaćmienia, przy Kuli ognia z korony wylatują złote promienie.

**Koszt:** zwykłe 3 × 3 × 5 = 45 nowych zbroi (9 broni gotowych; Tęczowa Papuga ma 4 ikony wspólne ✔), epickie 2 nowe (rękawice i buty Maga), legendy 3 × 6 = 18 — razem ok. 65 nowych przedmiotów. **Tańszy wariant:** zwykłe = gotowe wspólne zestawy D-173 (Turysta, Kokos, Papuga — 15 ikon ✔, ta sama zbroja dla każdej klasy) z bronią klasy → nowych tylko 20 (legendy i dwie części Maga).

**Poprzednia wersja epików** (z potworów Dżungli — zostaje do wyboru): Wojownik — Skorupa Kokosowego Siłacza (hełm z połówki kokosa, maczuga z palmy; Cios +5% / pierwszy cios walki ×2 **(nowe)**), Zwiadowca — Strój Zwijogona (ogon-lina przy pasie; Zysk many +10% / 15% szansy na drugi strzał **(nowe)**), Mag — Szata Gębokwiatu (kwiat z zębami jako kołnierz; Moc +4% / 10% obrażeń magicznych wraca jako życie **(nowe)**). Zdanie agenta (D-114): epiki ze złotych zestawów, bo są już w grze (0 nowych modeli), a potworne epiki dają więcej nowych mechanik do silnika — lepiej jako przyszła aktualizacja.

### Unique — jeden na klasę, „mega dowalony” (propozycja 2.12.2026)
Paweł 2.12: „po 1 Unique secie dla każdej klasy — mega dowalony, mega epicki, unikatowy w swoim rodzaju, z dowalonymi animacjami, glow itp.”. Zasady z tej notatki: **3 części (hełm, klata, broń)**, premia przy 3 częściach, pryzmatyczna ramka (D-195), z kuźni od szczęścia 96 (ok. 1%). Każdy Unique ma **cztery momenty do klipu**: spoczynek (stała aura), ruch, krytyk, pełna mana (wielki finał) — plus słup światła w miasteczku przy założeniu, widoczny dla innych graczy.

| Klasa | Unique | Hełm | Klata | Broń |
|---|---|---|---|---|
| Wojownik | **Awatar Jadeitowego Bożka** | korona-hełm w kształcie głowy jaguara-bożka z jadeitu, oczy bożka płoną złotym ogniem; twarz kota w otwartej paszczy | zbroja z polerowanego jadeitu ze złotymi żyłkami, które pulsują światłem; na plecach obraca się złoty dysk słońca-kalendarza | **Młot-Totem Bożka** — obuch z głową bożka, wokół obucha krążą trzy jadeitowe odłamki |
| Zwiadowca | **Feniks Kolibrów** | kaptur z opalizujących piór kolibra z grzebieniem z ognistych piór, tęczowy połysk na krawędziach | za plecami złożone **skrzydła z czystego światła** (półprzezroczyste, tęczowe), lekko trzepoczą | **Łuk Zorzy** — kryształowy łuk, cięciwa z wiązki światła; strzały w locie zamieniają się w kolibry z tęczową smugą |
| Mag | **Kosmiczny Arcykot** | kapelusz, którego materiał to **żywa galaktyka**; wokół ronda krążą trzy małe planety, uszy przez otwory | szata-okno w kosmos: płyną gwiazdy i mgławice, złote konstelacje układają się w kształt kota | **Kostur Czarnej Dziury** — na szczycie wiruje miniaturowa galaktyka z czarną dziurą, która wciąga drobinki światła |

**Animacje i świecenie**
| Unique | Spoczynek | Ruch | Krytyk | Pełna mana (finał) |
|---|---|---|---|---|
| Awatar Jadeitowego Bożka | odłamki jadeitu krążą wokół kota, żyłki pulsują zielono-złotym blaskiem w rytmie oddechu, dysk na plecach powoli się obraca | zielone, świecące ślady łap na ziemi | odłamki spadają razem z młotem, złoty rozbłysk i wstrząs kamery | za kotem wyrasta półprzezroczysty olbrzymi jadeitowy bożek i uderza pięścią w ziemię: fala światła, kamienie w powietrze |
| Feniks Kolibrów | dwa–trzy świetliste kolibry krążą wokół głowy, skrzydła światła lekko trzepoczą | tęczowa smuga za kotem | koliber wybucha tęczową gwiazdą | skrzydła rozkładają się na całą szerokość, kot unosi się i wypuszcza deszcz ośmiu kolibrów |
| Kosmiczny Arcykot | planety krążą, gwiazdy płyną po szacie, kostur wciąga światło | za kotem zostaje gwiezdny pył | konstelacja kota „ożywa” na szacie i skacze na przeciwnika | niebo areny ciemnieje, z góry spada meteor: fioletowy rozbłysk, wstrząs; pokonany przeciwnik rozsypuje się w gwiezdny pył |

**Premia przy 3 częściach** (liczby robocze; pogrubione = nowa mechanika silnika)
- Awatar Jadeitowego Bożka: na starcie walki Kamienna skóra na 2 tury; pełna mana zamienia umiejętność w **Pięść Bożka** — 300% ciosu + Ogłuszenie.
- Feniks Kolibrów: Unik +8%, **każdy unik daje 20 many**; pełna mana — **Deszcz Kolibrów**: 6 trafień po 40% ciosu.
- Kosmiczny Arcykot: Moc +15%; pełna mana — **Meteor**: Kula ognia ×3 z Podpaleniem.

**Jak to zrobić w Roblox** (praca nad modelem i ruchem — Karol, D-207): cząsteczki (`ParticleEmitter`: iskry, pióra, gwiazdy, pył), smugi (`Trail`, `Beam`), poświata (`PointLight` + materiał Neon), obrys (`Highlight` przy finale), orbity odłamków, kolibrów i planet na `Attachment` obracanych w kliencie, „żywa” tekstura szaty i kapelusza przez przesuwanie tekstury albo animację klatkową. Ogłoszenie na serwerze przy wykuciu: „<gracz> FORGED A UNIQUE!” z pryzmatycznym bębnem (D-195) — moment do nagrania.

**Uwaga agenta (D-114) — zgoda, z trzema warunkami:**
- **Wydajność na telefonie:** aura najwyżej ok. 40 cząstek na sekundę na postać; u innych graczy wersja uproszczona, a dynamiczne światło tylko u właściciela. Bez tego trzech graczy z Unique w miasteczku przytnie słabszy telefon.
- **Premie setów silnik dopiero musi poznać** (patrz uwagi niżej) — bez tego Unique jest „tylko ładny”. Kolejność: silnik premii setów → jeden Unique na próbę → reszta.
- **Na start jeden Unique, nie trzy:** proponuję Kosmicznego Arcykota (najbardziej „klipowy”: galaktyka w ubraniu i meteor), a po nim pomiar, czy gracze wracają po kuźnię. Zmienię zdanie, jeśli Karol oceni, że model jadeitowego bożka jest tańszy od animowanej tekstury galaktyki.

### Unique bez krainy — nowe koncepty Wojownika i Zwiadowcy (Paweł 2.12.2026)
Paweł 2.12: „Unique nie muszą pasować do krainy, mają być unikatowe” i „daj inne koncepty Unique dla wojownika i zwiadowcy, żeby nie pasowały do żadnej krainy”. Kosmiczny Arcykot (Mag) zostaje; **Awatar Jadeitowego Bożka i Feniks Kolibrów przechodzą do zapasu** (nawiązywały do dżungli). Po dwa koncepty na klasę, pierwszy — rekomendacja agenta. Kolory trzech Unique się nie dublują: Mag fiolet kosmosu, Wojownik błękit i złoto błyskawic, Zwiadowca srebro księżyca.

| Klasa | Unique | Wygląd (hełm · klata · broń) | Spoczynek / ruch | Krytyk | Pełna mana (finał) | Premia przy 3 częściach |
|---|---|---|---|---|---|---|
| Wojownik ★ | **Smoczy Rycerz Burzy** | hełm-głowa smoka z rogami z błyskawic (twarz w paszczy) · ciemnostalowa zbroja z pęknięciami, w których płynie błękitny prąd, łuski smoka na naramiennikach · **Miecz Gromu**: szeroka klinga, po której biegają łuki elektryczne | iskry przeskakują między płytami zbroi, nad głową mała burzowa chmurka; za kotem zostają tlące się ślady | piorun uderza z nieba w przeciwnika, biały rozbłysk | smok z błyskawic owija się wokół kota i spada na przeciwnika, ekran na chwilę bieleje, grzmot | każdy krytyk razi piorunem za 50% ciosu **(nowe: dodatkowe trafienie)**; pełna mana — **Smok Burzy**: 250% ciosu + Ogłuszenie |
| Wojownik | **Mechaniczny Kot-Kolos** (humor) | hełm z mosiądzu z wizjerem-lunetą i uszami-kominkami · zbroja z kół zębatych, które się obracają, z zaworami pary · **Zębaty Młot Parowy** z manometrem | koła zębate kręcą się, z kominków na uszach bucha para; przy chodzie stuk tłoków | z młota wybucha kłąb pary i lecą śrubki | pięść zbroi odpala jak rakieta i wraca na sprężynie | na starcie Bariera 25% życia; pełna mana — **Rakietowa Pięść**: 280% ciosu + Zdarty pancerz |
| Zwiadowca ★ | **Ninja Księżycowego Cienia** | kaptur z sierpem księżyca na czole (twarz odsłonięta) · srebrno-granatowy strój z szalem, który faluje jak dym · **Łuk Nowiu**: łuk w kształcie sierpa księżyca, strzały ze srebrnego światła | srebrny pył księżyca opada wokół kota, za nim przy biegu zostają przezroczyste „odbicia” | strzała rozpada się w krąg srebrnych odłamków | z cienia kota wychodzą trzy klony i strzelają naraz, po czym znikają w dymie | Unik +10%, **po uniku następny strzał zawsze krytyczny**; pełna mana — **Klony Cienia**: 3 × 50% ciosu **(nowe)** |
| Zwiadowca | **Strzelec Pryzmatu** (pasuje do pryzmatycznej ramki Unique, D-195) | kryształowy kaptur, który rozszczepia światło na tęczę · zbroja z kryształowych płytek · **Łuk Pryzmatu** z kryształu | po krawędziach przesuwa się tęczowy połysk, za kotem tęczowe refleksy na ziemi | strzał rozszczepia się na trzy tęczowe promienie | jeden gruby promień tęczy przez całą arenę | Krytyk +5%, strzał rozszczepia się na 3 × 40% **(nowe)**; pełna mana — **Promień Pryzmatu**: 400% ciosu, ignoruje połowę Pancerza **(nowe)** |

**Skąd Unique (propozycja do rozstrzygnięcia):** skoro wygląd nie należy do krainy, Unique mają własną pulę, wspólną dla wszystkich krain — każde wykucie ze szczęściem L ≥ 96 ma ok. 1% szansy na Unique klasy gracza, niezależnie od tokenu krainy. To cel na całą grę, a nie „nagroda Dżungli”.

### Unique — wcześniejsze pomysły (po dwa na klasę, zapas)
| Klasa | Unique | Co robi przy 3 częściach | Animacja (moment do klipu) |
|---|---|---|---|
| Wojownik | **Gniew Południa** — złoty młot ze słońcem, hełm-korona z promieni | pełna mana: zamiast umiejętności skok i uderzenie za 300% + Podpalenie | niebo na chwilę ciemnieje, za kotem wschodzi tarcza słońca, złota fala przy uderzeniu |
| Wojownik | **Tytan z Puszki Sardynek** — zbroja-mech z puszek, miecz-otwieracz | na starcie walki Bariera równa 40% życia | gdy Bariera pęka, puszka otwiera się kluczykiem i wylatują sardynki |
| Zwiadowca | **Łuk Stu Lian** — łuk z żywej liany, kaptur z łuski | każdy strzał nakłada Truciznę; co 5. strzał liany wiążą przeciwnika na 1 turę (Ogłuszenie) | strzała w locie zamienia się w węża |
| Zwiadowca | **Bumerang Złotej Ryby** — złota ryba zamiast broni | zwykły atak trafia 2 × 60% (tam i z powrotem) **(nowe)** | ryba wraca do łapy, przy krytyku wokół spada deszcz rybek |
| Mag | **Kostur Wiecznej Kocimiętki** | raz na walkę przeciwnik traci turę („upojony”); mag leczy 10% życia | zielona chmura, przeciwnik zaczyna tańczyć |
| Mag | **Kula Dziewięciu Żyć** | 9 ładunków: każdy cios za ponad 15% życia zjada ładunek i obrażenia spadają o połowę **(nowe)** | dziewięć duchów kotów krąży wokół maga; trafiony duch leci w przeciwnika |

### Arkusze referencyjne Dżungli (2.12.2026)
Paweł 2.12 („wygeneruj z takimi założeniami jak ostatnio”): 4 generacje 2K (ok. 6 kredytów) — po arkuszu zwykłych setów na klasę (u Maga także brakujące rękawice i sandały epickiego Kapłana Słońca) i arkusz trzech legend. Pliki i lista poprawek: `assets/refs/przedmioty_dzungla/` (`CZYTAJ.md`).

## Tarcze Wojownika do nowych setów (propozycja 2.12.2026)
Paweł 2.12: „musimy zrobić jeszcze koncepty tarcz wojownika do każdego stworzonego wcześniej setu”. Slot drugiej ręki ma tylko Wojownik (D-062); tarcze Lasu są już (`assets/refs/przedmioty_rycerz/tarcze_zestawow.png`). Tarcza na przedramieniu, jeden uchwyt, rozmiar pod małego kota.

| Kraina | Set | Tarcza |
|---|---|---|
| Bagno | Flisak | **Koło Ratunkowe** — czerwono-białe koło z korka z owiniętą liną cumowniczą |
| Bagno | Rycerz Muchomor | **Kapelusz Muchomora** — czerwona okrągła tarcza w białe kropki, od spodu blaszki grzyba |
| Bagno | Komarnik | **Wielka Packa na Muchy** — prostokątna siatka na drewnianej ramie, przyklejony komar |
| Bagno | epicki Pancerz Kłodokłapa | **Tarcza z Pancerza Kłodokłapa** — łuska z kory, brzeg z zębów, oko węgorza na środku |
| Bagno | legendarny Król Topieli | **Muszla Przypływu** — wielka małża z perłą na środku, woda spływa po brzegu (efekt: kropie i turkusowy blask) |
| Dżungla | Turysta z Maczetą | **Parasol Plażowy** — rozłożony, w pasy, z frędzlami |
| Dżungla | Ananasowy Rycerz | **Plaster Ananasa** — okrągła żółta tarcza z dziurą w środku i skórką na brzegu |
| Dżungla | Papuzi Pirat | **Koło Sterowe** — drewniane koło sterowe statku z mosiężnymi okuciami |
| Dżungla | epicki Strażnik Słońca | **Tarcza Słońca** ✔ (już w grze) |
| Dżungla | legendarny Pancernik Ruin | **Zwinięty Pancernik** — tarcza z płyt ruin jak zwinięty pancernik, świecące runy (efekt: runy rozbłyskują przy bloku) |
| Unique | Smoczy Rycerz Burzy | **Skrzydło Smoka Burzy** — złożone smocze skrzydło z ciemnej stali, między żebrami przeskakują błyskawice (efekt: iskry) |

Ninja i Arcykot tarcz nie mają (nie Wojownik). Arkusz (Paweł, Gemini, 2.12): `assets/refs/paczka_karol_sety_2026-12-02/tarcze_nowych_setow.jpg`.

## Uwagi agenta (D-114)
- **Koszt:** epickie, legendarne i Unique Bagna i Dżungli (18 setów) to ok. 100 modeli 3D, a zwykłe sety Bagna — osobny koszt w sekcji Bagna (Karol, pytanie 93: przedmioty są jego) i ok. 20 nowych efektów w silniku walki (Luau i lustro w Pythonie). Tańszy start: najpierw **3 sety legendarne Bagna i po 1 Unique na klasę**, sprawdzić, czy gracze ich szukają, dopiero potem reszta.
- **Premie setów nie istnieją dziś w silniku** (`src/server/Walka/Statystyki.luau` zna tylko pasywkę broni). Bez tego sety dają same statystyki — praca silnika idzie przed modelami.
- **Pasywki z drzewka są ważniejsze** niż Unique: dziś w grze nie da się zdobyć żadnej z 13 pasywek klas, a sloty umiejętności nie trafiają do walki (opis niżej). Unique, które zmieniają walkę, mają sens dopiero, gdy walka czyta wybór gracza.
- **Wskrzeszenie (D-094) celowo pominięte** w setach — D-094 mówi „legendarna pasywka w slocie, nie pasywka broni”; Tytan dostał Barierę zamiast powrotu z 25% życia.
- **Limity z D-144** (krytyk, redukcja obrażeń) obowiązują też Unique; liczby sprawdzi kalkulator (`tools/walka/balans.py`).

## Stan pasywek w drzewku (2.12.2026)
- Zasada (D-055, D-088): umiejętności, także pasywne, daje drzewko; trzy sloty przyjmują dowolną mieszankę.
- Kod: gałąź „Skills” w `src/shared/SkillTreeData.luau` ma 3 węzły slotów i 5 umiejętności (Power Slash, Shield Block, Crushing Blow, Stone Skin, War Cry) — **wspólne dla wszystkich klas i bez żadnej pasywki**. 13 pasywek klas (Kolos, Furia, Oko łowcy…) jest tylko w silniku (`src/server/Walka/Dane.luau`).
- Wybór slotów (`SkillLoadout`) zapisuje `src/server/SkillSloty.server.luau`, ale silnik walki go jeszcze nie czyta i wybór nie zapisuje się między sesjami.

## Powiązane
- [[Rejestr decyzji]] (D-055, D-088, D-094, D-155, D-193, D-194, D-195, D-214) · [[Pytania otwarte]] (157)
- [[Kuźnia i enchanter — dane i balans (propozycja)]] · [[Rzadkość przedmiotów — zwykłe, epickie, legendarne, sekretne (propozycja)]] · [[Przedmioty — zestawy v1]] · [[Drzewko umiejętności postaci]] · [[Walka — umiejętności, efekty i przeciwnicy (zestawienie)]] · [[Biomy — zarys siedmiu kolejnych]]
