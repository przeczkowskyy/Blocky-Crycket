---
status: kanon
tags: [gra, przedmioty, biżuteria, kuźnia, mag]
źródło: "Paweł na czacie z agentem 2026-12-11 (szkatułki albo woreczki u maga, 1/2/5/10 otwarć z szansami, 33 sztuki biżuterii, łączenie duplikatów +1…+5 także dla broni)"
---
# Biżuteria — szkatułki, lista i łączenie duplikatów

> [!info] W skrócie
> - **Skąd:** nowa zakładka w oknie maga. Z lewej lista biżuterii do zdobycia, w środku szkatułka (albo woreczek), przyciski **1 / 2 / 5 / 10** i tabela szans. Otwarcie odpala scenkę u maga: zamiast przedmiotu na stole pojawia się szkatułka (albo woreczek) i wylatuje z niej kula światła w kolorze rzadkości.
> - **Co:** 33 sztuki — po 11 naszyjników (slot Amulet), pierścieni (Ring) i talizmanów (Trinket): 4 Common, 3 Rare, 2 Epic, 1 Legendary, 1 Unique. Tylko ikony, bez modeli 3D ([[Rejestr decyzji|D-250]]).
> - **Statystyki liczbowo, nie procentowo.** Oceny F–SSS jak w kuźni, ulepszane tym samym kołem ([[Rejestr decyzji|D-247]], [[Rejestr decyzji|D-270]]). Procent mają tylko premie specjalne Legendary i Unique.
> - **Duplikaty się łączą:** ta sama sztuka daje +1 (do +5). Premia stoi w nawiasie obok statystyki, np. `STR 12 (+2)`, a w prawym górnym rogu kafelka jest `+2`. To samo dla broni z kuźni.
> - Stan: **zatwierdzone przez Pawła 11.12 ([[Rejestr decyzji|D-271]])**; Strażnicy dają darmową szkatułkę swojej krainy (poprawka agenta, [[Pytania otwarte]] 216).

## 1. Okno szkatułek (u maga)
- **Układ (Candy Sky):** lewa kolumna — siatka 33 ikon z ramką rzadkości (zdobyte w kolorze, niezdobyte jako sylwetka ze znakiem zapytania — działa jak Index); środek — duża szkatułka albo woreczek, pod nią przyciski `x1`, `x2`, `x5`, `x10` z ceną; pod spodem tabela szans.
- **Kraina szkatułki:** zakładki Las / Bagno / Dżungla jak w kuźni — wyższa kraina = droższa szkatułka i większe liczby na przedmiotach (ta sama zasada co w kuźni).
- **Cena (liczby robocze):** Las 120, Bagno 300, Dżungla 550 Rybek za sztukę; `x10` w cenie 9.
- **Szanse (pokazane w oknie):** Common 55%, Rare 30%, Epic 11%, Legendary 3,5%, Unique 0,5%. `x10` gwarantuje co najmniej jeden Epic.
- **Waluta:** propozycja — tylko Rybki. Jeśli kiedyś Diamenty albo Robux, to jest to płatny losowy przedmiot: obowiązkowe sprawdzenie `PolicyService` (kraje, w których płatne losowanie jest zakazane) i widoczne szanse.
- **Scenka — wybrana: woreczek (sakwa), Paweł 11.12.** Ta sama co u maga (D-238), zamiast przedmiotu sakwa. Porównywane wersje:
  - **Szkatułka:** kluczyk się przekręca, szkatułka kilka razy lekko podskakuje i trzęsie się, wieko odskakuje, bije światło i wylatuje kula w kolorze rzadkości.
  - **Woreczek:** sznurek się rozwiązuje, woreczek śmiesznie opada i flaczeje, wylatuje kula w kolorze rzadkości i światło.
  - Przy `x5` i `x10` po pierwszej pełnej scence reszta otwiera się szybko jedna po drugiej, a na końcu jest karta zbiorcza (jak przy jajkach petów).

## 2. Statystyki — liczbowo czy procentowo
**Wybór agenta: liczbowo** (Paweł zostawił decyzję agentowi: „możesz sobie decydować, jeśli chodzi o balans”).
- Wszystkie przedmioty w grze dają punkty (STR 12, ARM 5), a drzewko daje procent od bazy ([[Rejestr decyzji|D-267]]). Procent z biżuterii mnożyłby się z procentem z drzewka i z ocenami, więc późna gra wymknęłaby się z balansu.
- Liczby czyta się na karcie od razu i dają się porównać z bronią i zbroją.
- **Wartości (liczby robocze):** statystyka główna = baza krainy × mnożnik rzadkości × mnożnik oceny. Baza: Las 3, Bagno 6, Dżungla 9; rzadkość: Common ×1, Rare ×1,25, Epic ×1,5, Legendary i Unique ×2; ocena F ×1 … SSS ×2 (jak w kuźni). Statystyka dodatkowa (Epic i wyżej) jak w kuźni: Las 2, Bagno 4, Dżungla 6, przy Legendary i Unique ×2.
- **Premie specjalne w procentach** mają tylko Legendary i Unique — to one nadają biżuterii charakter. Część z nich wymaga wsparcia w silniku walki Karola (oznaczone ⚙).

## 3. Lista (33 sztuki)
Paweł 11.12 (poprawka): na każdy typ 4 Common, 3 Rare, 2 Epic, 1 Legendary i 1 Unique. Nazwy robocze po polsku, w humorze gry (kot, rybki, rupiecie na start, coraz bardziej „bohaterskie”). Statystyki rozłożone tak, żeby każda klasa znalazła coś w każdym typie.

### Naszyjniki (slot Amulet) — obrażenia i mana
| Rzadkość | Nazwa | Statystyki | Premia |
|---|---|---|---|
| Common | Obroża z Dzwoneczkiem | LUCK | — |
| Common | Sznurek z Kłębka | DEX | — |
| Common | Kieł Szczura na Rzemyku | STR | — |
| Common | Wisiorek z Rybiej Łuski | INT | — |
| Rare | Medalik z Kocimiętką | INT | — |
| Rare | Łańcuch Postrachu Psów | STR | — |
| Rare | Wisior Mruczącego Kamienia | CON | — |
| Epic | Amulet Księżycowej Sardynki | INT + LUCK | — |
| Epic | Kolia Królowej Strychu | DEX + STR | — |
| Legendary | Serce Wielkiego Tuńczyka | STR + CON | +8% obrażeń |
| Unique | Tęczowa Obroża Pierwszego Kota | INT + LUCK + STR | pasek many pełny na starcie walki ⚙ |

### Pierścienie (slot Ring) — cios krytyczny i unik
| Rzadkość | Nazwa | Statystyki | Premia |
|---|---|---|---|
| Common | Kółko od Puszki | STR | — |
| Common | Obrączka z Drutu | CON | — |
| Common | Pierścionek z Gumki | DEX | — |
| Common | Pierścionek z Cukierka | LUCK | — |
| Rare | Pierścień Zwinnej Łapki | DEX | — |
| Rare | Sygnet Złotej Rybki | LUCK | — |
| Rare | Obrączka Mędrca Mruczka | INT | — |
| Epic | Pierścień Kociego Oka | DEX + LUCK | — |
| Epic | Pierścień Iskry | INT + DEX | — |
| Legendary | Pazur Lwiego Serca | STR + DEX | +6% szansy na cios krytyczny ⚙ |
| Unique | Pierścień Kociej Fortuny | LUCK + DEX + INT | +8% krytyka i +8% uniku ⚙ |

### Talizmany (slot Trinket) — obrona, Rybki i doświadczenie
| Rzadkość | Nazwa | Statystyki | Premia |
|---|---|---|---|
| Common | Naparstek Babci | ARM | — |
| Common | Puszka Karmy | CON | — |
| Common | Kłębek Szczęścia | LUCK | — |
| Common | Piórko Mądrej Sowy | INT | — |
| Rare | Dzwonek Strażnika | ARM | — |
| Rare | Totem Leśnego Ducha | CON | — |
| Rare | Podkowa Rudego Kocura | LUCK | — |
| Epic | Bęben Bagiennego Szamana | CON + ARM | — |
| Epic | Kompas Łowcy Skarbów | LUCK + DEX | — |
| Legendary | Złota Puszka Tuńczyka | LUCK + CON | +10% Rybek z walk |
| Unique | Królewska Grzechotka | ARM + CON + LUCK | +10% Rybek i +10% doświadczenia z walk |

## 4. Łączenie duplikatów (+1 … +5)
- **Biżuteria — samo:** gdy ze szkatułki wypadnie sztuka, którą gracz już ma (ta sama nazwa), nie ląduje w plecaku. Zostaje lepszy egzemplarz (wyższe oceny), a drugi daje mu +1. Po +5 kolejny duplikat zamienia się w Rybki (połowa ceny szkatułki).
- **Broń z kuźni — przyciskiem:** wykuta broń ma losowe oceny i statystyki ([[Rejestr decyzji|D-269]]), więc gracz sam wybiera, którą zostawić: przycisk **MERGE** przy dwóch sztukach o tej samej nazwie i rzadkości. Propozycja: to samo dla zbroi.
- **Siła:** każdy poziom +10% bazowych statystyk przedmiotu (co najmniej +1 na statystykę), czyli +5 = +50%. Liczy się od wartości bez oceny, więc ulepszanie ocen i łączenie się nie mnożą.
- **Wygląd:** nazwa z przedrostkiem `+2 Kieł Szczura na Rzemyku`, premia w nawiasie przy każdej statystyce (`STR 12 (+2)`, bez sumowania w liczbie głównej), cyfra `+2` w prawym górnym rogu kafelka w EQ.

## Stan implementacji (11.12.2026, agent Pawła)
- [x] 33 ikony i 3 sakwy krain wgrane do Roblox (manifest, `src/shared/IkonyBizuterii.luau`).
- [x] **Pustynia (18.12.2026, Karol, wartości robocze, pytanie 239):** czwarta kraina puli (sakwa 900 Rybek, odblokowanie po Strażniku Dżungli) i 11 własnych sztuk Pustyni (4 / 3 / 2 / 1 / 1; ikony z arkusza Higgsfield, bez modeli 3D) — razem 44 sztuki w katalogu; Pustynia losuje tylko swoje 11, pozostałe krainy wspólne 33; ikona sakwy przebarwiona z Dżungli, model 3D sakwy Pustyni jeszcze nie. Szczegóły: `swiat/bizuteria/README.md`.
- [x] Model i animacja sakwy w Blenderze (`swiat/bizuteria_scenka/sakwa_blender.py`, klucze `wynik/sakwa_anim.json`).
- [x] Serwer `Workspace/Bizuteria` (losowanie, gwarancja Epic przy x10, łączenie +1…+5, Rybki, Modyfikatory walki, darmowa sakwa od Strażnika) — próba Play 7/7.
- [x] Zakładka **JEWELRY** w oknie maga (`src/client/StronaBizuterii.luau`): kolekcja 33 sztuk z filtrami, sakwy Forest / Swamp / Jungle, x1 / x2 / x5 / x10 z ceną, OPEN FREE, CHANCES i RULES, karta sztuki z egzemplarzami i EQUIP / UNEQUIP. Sprawdzone w Play (x10 = 1080 Rybek, darmowa = 0).
- [x] Scenka otwarcia w oknie (2D): sakwa spada, trzęsie się coraz mocniej, poświata przechodzi przez barwy rzadkości, wybuch, karta albo plansza YOU GOT. Na x5 i x10 sztuki pojawiają się po kolei na jednej planszy, bez osobnej scenki dla każdej sakwy.
- [x] Scenka 3D sakwy na ladzie maga (11.12.2026; Paweł: „Tak wgraj…”, „lekko animacje wypadania przedmiotu… specjalne efekty gdy legendarny unique i lekki efekt dla epika… dźwięki”). Modele 3 krain wgrane jako zasoby Model (`ReplicatedStorage/SakwyBizuterii`), ruch z Blendera w `src/client/SakwaRuch.luau`, scenka `src/client/ScenkaSakwy.luau` przez `KinoLosowania` (rodzaj `bizuteria`). Przedmiot wylatuje z otworu, kręci się i zawisa przed kamerą, potem karta. Epic: fioletowy słup światła, promienie, dzwoneczki. Legendary: dłuższe napięcie, złoty słup, fala po ladzie, deszcz iskier, mocny wstrząs, fanfara. Unique: tęcza na wszystkim, podwójna fala, chwila zwolnienia, chór i fanfara. Dźwięki: upadek, szelest, korek przy węźle, narastające napięcie, wybuch. Bez modelu albo lady okno gra dawną scenkę 2D. Sprawdzone w Play.
  - Ograniczenie: kości importu w Roblox nie wyginają siatki (próba w Play), więc sakwa gra jako bryła (ruch, obrót, zgniatanie); otwarcie szyjki zasłania błysk i dym.
- [x] Napięcie i napisy rzadkości w scenie sakwy (11.12.2026; Paweł: „ulepszmy jeszcze animację, żeby była bardziej dopaminująca, budująca napięcie, z jakimiś napisami legendary unique epic itp.; poszukaj w internecie animacji otwierania losowania”). Wzór: Starr Drop z Brawl Stars (stukanie podnosi rzadkość), skrzynki Overwatch (drżenie i barwa światła zdradzają rzadkość), porady z DevForum (wybuch „od środka”, inny przebieg dla legendy). `src/client/ScenkaSakwy.luau`, warstwa ekranu `SakwaEkran`:
  - napis **TAP!** pod sakwą; stuknięcie (klik, dotyk, spacja, przycisk A) podbija sakwę, iskry, wstrząs i najazd kamery, ton dźwięku rośnie; kto nie stuka, sakwa stuka sama co ok. 0,8 s (3 stuknięcia, legenda i Unique 4);
  - część stuknięć awansuje rzadkość: napis nad sakwą COMMON → RARE! → EPIC! → LEGENDARY! z błyskiem ekranu w barwie rzadkości. Napis nigdy nie pokazuje więcej, niż wypadło (wynik jest z serwera, scenka go tylko odsłania); Unique wychodzi dopiero przy wybuchu jako niespodzianka;
  - ciemne brzegi ekranu w czasie napięcia; przy wybuchu stop-klatka (od Epic), wielki napis rzadkości na środku (Unique w tęczy), gwiazdki z sakwy na ekran, konfetti od Legendary. Dawny napis z okna (`rzadkieTrafienie`) zastąpiony przez ten.
  - Sprawdzone w Play: Legendary (kliknięcia i same stuknięcia, wybuch po ok. 5,6 s), Unique (8,1 s do karty), Epic (6,2 s); konsola czysta.
- [x] Efekty samego dropu (11.12.2026; Paweł: „ulepsz jeszcze efekt samego dropienia, światło, te efekty obok, konfetti, poszukaj inspiracji”). Wzór „crescendo → pauza → echo” z poradnika o odsłanianiu nagród, promienie i poświata jak w zestawach efektów nagród, konfetti jak z armatek, z kawałkami obracającymi się w locie:
  - przy wybuchu: pozioma (od Epic też pionowa) smuga światła przez ekran, pierścienie fali na ekranie (1–3 według rzadkości);
  - konfetti z fizyką z dwóch armatek w dolnych rogach. Kawałki zwalniają, kołyszą się i obracają, część to wstążki i folia z błyskiem. Epic: lekkie salwy, Legendary: salwy i deszcz z góry, Unique: dwie salwy w tęczy i gęsty deszcz;
  - za przedmiotem: aureola i dwie warstwy promieni kręcące się w przeciwne strony (każda rzadkość, Common ledwo widoczne), światło przedmiotu najpierw mocno błyska, potem zostaje spokojna poświata. Wokół unoszą się gwiazdki (echo), a na przedmiocie zapalają się błyski. Zawis przed kartą wydłużony o 0,25–0,3 s.
- [x] Smuga światła i tło przedmiotu „bardziej epickie” (11.12.2026; Paweł: „ulepsz jeszcze efekt tej smugi światła oraz tego tła, na którym się pojawia przedmiot, żeby były bardziej epickie, ładniejsze”):
  - słup światła (od Rare) to teraz miękki snop z dwóch Beamów zwróconych do kamery: szeroka poświata w barwie rzadkości i jasny rdzeń, rozszerza się ku górze i zanika. Rośnie z uderzeniem, oddycha, potem zwęża się i gaśnie, a w środku lecą w górę iskry. Wcześniej był płaski walec z neonu;
  - smuga na ekranie przy wybuchu: miękka poświata i jasny rdzeń (poziomo, od Epic też pionowo i ukośna gwiazda), rozciąga się i gaśnie zwężając się;
  - tło przedmiotu: zamiast kolczastej gwiazdy miękkie, długie promienie światła (4–16, każdy innej długości, migoczą, powoli się obracają), miękka okrągła poświata z nałożonych kół, kręgi światła co ok. 0,5–0,9 s i gwiazdki krążące wokół przedmiotu od Epic. Unique ma to wszystko w tęczy.
- [x] Bez gwiazdek, przedmiot wyłania się z torby (12.12.2026; Paweł: „zrezygnujmy z tego takiego rozbłysku śmiesznego, gwiazdki źle to wygląda, i może ulepsz trochę pojawianie się przedmiotu, żeby jakby przedmiot wyłaniał się z torby, plus jakieś nowe efekty zamiast tego rozbłysku gwiazdy”):
  - wszystkie gwiazdki i kolczasty rozbłysk usunięte; zamiast nich miękka kula światła z otworu z białym rdzeniem, miękka fala-pierścień (w świecie i na ekranie), iskry jak żar (miękkie świecące kropki, Unique w tęczy), kulki światła krążące wokół przedmiotu. Tekstury wbudowane w Roblox (`explosion01_implosion`, `explosion01_shockwave`), bez nowych grafik;
  - przedmiot startuje w środku torby, po chwili samego światła z otworu powoli wysuwa się pionowo z otworu (torba zasłania jego dół), potem łukiem leci ku kamerze i zawisa. Kamera najpierw patrzy na otwór, potem przechodzi na przedmiot. Promienie i poświata za przedmiotem zapalają się dopiero nad torbą, przez przezroczystość, bez rośnięcia z punktu;
  - scenka trwa przez to ok. 0,5 s dłużej (Legendary do karty ok. 8,7 s, Unique 9,4 s).
- [x] Biżuteria w oknie EQ i statystyki „1:1 jak w przedmiotach” (13.12.2026; Paweł: „dodać, że te biżuterie też mają literki przed statystyką oraz ikonkę po liczbie 1:1 jak w przedmiotach, i żeby po zdobyciu trafiały do ekwipunku gracza w zakładkę z naszyjnikiem”, potem: „fajnie by było, jakbyśmy zrobili ten plusik za ikoną”):
  - każda zdobyta sztuka od razu leży w EQ w zakładce z naszyjnikiem (JEWELRY), w ramce swojej rzadkości, z `+N` łączenia w prawym górnym rogu kafelka; przeciągnięcie do slotu Amulet / Ring / Trinket zakłada ją na serwerze biżuterii (premie w walce), zdjęcie zdejmuje; EQUIP na karcie u maga przekłada ją w EQ. Moduł `src/client/BizuteriaEkwipunek.luau`, definicje w `EkwipunekStan` (`Stan.zBizuterii`);
  - wiersz statystyki wszędzie ten sam: plakietka oceny (F…SSS) → skrót (STR, DEX…) → liczba → ikonka statystyki → premia z łączenia na zielono w nawiasie, np. `B DEX 4 👢 (+1)`. Podpowiedź EQ, karta sztuki u maga, karta YOU GOT i plansza kilku sakiew;
  - odpowiedź na pytanie Pawła: łączenie **nie podnosi ocen**, to osobna premia w nawiasie (+10% wartości bazowej na poziom, co najmniej +1, liczone bez mnożnika oceny); oceny poprawia tylko koło ocen u kowala (niżej, jeszcze niezrobione dla biżuterii);
  - przy okazji: napis „PUT A WEAPON HERE” nie prześwituje już na stronie JEWELRY po ponownym otwarciu okna maga.
- [x] Ulepszanie ocen biżuterii u maga (16.12.2026, [[Rejestr decyzji|D-292]], agent Karola; Karol: „W upgraderze powinno też dać się upgradować pierścienie i ich statystyki. Ale to u maga powinien być ten upgrader — takie samo UI może być jak u kowala”). W Studio, gry nie publikowaliśmy.
  - okno maga ma trzecią zakładkę **UPGRADE** (ENCHANT | JEWELRY | UPGRADE). To ten sam moduł co strona UPGRADE kuźni (`src/client/OknoUlepszania.luau`): lista sztuk, wybór statystyki, koło ocen F–SSS, koszt w Rybkach i AUTO. Moduł `src/client/UlepszanieBizuterii.luau` dostarcza dane z `Bizuteria` i pokazuje wartości bez mnożnika sprzętu;
  - serwer liczy jak u kowala: te same szanse awansu (F 95 % … SS 12 %) i start od obecnej oceny. Koszt rolki zależy od krainy sztuki: Las 15, Bagno 40, Dżungla 75 Rybek (z ustawień kuźni). Od 2.01.2027 razy rzadkość: Rare ×2, Epic ×4, Legendary ×8, Unique ×12 (propozycja [[Rejestr decyzji|D-382]]; w Studio, próba Play 12 z 12). Akcje `ulepszenie` (plan) i `ulepsz` działają tylko przy magu. Opłata za wykonane rolki idzie przez `WydajZloto` przed zapisem. Trafienie zapisuje nową ocenę w danych biżuterii, pudło zostawia ocenę. Licznik questów „ocena_<cel>” jest wspólny z kowalem;
  - logika `L.planUlepszenia` / `L.ulepsz` ma lustro w Pythonie, przypadki wzorcowe (126) i testy (31 zielonych). Próba Play (`testy/proba_play.py`, kroki B08–B10): trafienie F→D zapisane, pudło C→B bez zmiany, Rybki −15 za rolkę;
  - zmiana zakładki u maga najpierw wczytuje dane nowej strony, dopiero potem podmienia widok (koniec migania pustej strony JEWELRY);
  - uwaga do balansu: przy małych statystykach Lasu ocena często nic nie dodaje (Bell Collar F…SSS = 3, 3, 4, 4, 4, 5, 5, 6, a CON 4 przy C i przy B), tak samo jak „DMG 20 > 20” w kuźni na zrzucie Karola. Wzór statystyk zostaje bez zmian — to do optymalizacji D-280.
- [ ] Łączenie broni MERGE.
- [ ] Premie ⚙ (obrażenia, krytyk, unik, pełna mana) — czekają na silnik walki Karola, w oknie z dopiskiem „soon”.

## 5. Kolejność po akceptacji
1. Ikony 33 sztuk w Higgsfield (`nano_banana_2_1`, trzy arkusze — po jednym na typ, 11 ikon, jeden wariant) i części okna w Candy Sky (jeden arkusz).
2. Modele szkatułki i woreczka oraz obie scenki w Blenderze (wzór ruchu z filmów referencyjnych z internetu, bez generowania), film porównawczy — Paweł wybiera jedną.
3. Serwer: katalog biżuterii, losowanie z szansami, łączenie duplikatów, sloty Amulet / Ring / Trinket w EQ i w kuźni (koło ocen), wdrożenie, próba w Play.
4. Łączenie broni (MERGE) w EQ i na karcie podpowiedzi.

## Krytyka agenta (D-114)
**Zgadzam się z poprawką.**
- Szkatułki z widocznymi szansami i łączenie duplikatów to sprawdzony haczyk powrotu (każdy rzut ma wartość, bo duplikat też coś daje), a Index biżuterii daje cel kolekcjonerski.
- **Poprawka 1:** Strażnicy krain (odpowiedź Karola na pytanie 177) niech dają darmową szkatułkę swojej krainy zamiast osobnego łupu — oba pomysły zostają, a gracz ma powód, żeby wracać do Strażników.
- **Poprawka 2:** tylko Rybki. Szkatułki za Diamenty albo Robux to płatne losowanie i wymagają `PolicyService` oraz osobnej decyzji o monetyzacji.
- **Ryzyko:** trzy premie oznaczone ⚙ wymaga zmian w silniku walki Karola; bez nich Legendary i Unique mają same statystyki. Zmienię zdanie o procentach, jeśli kalkulator balansu pokaże, że liczbowa biżuteria w Dżungli jest niewidoczna przy broni (wtedy procent tylko dla statystyki głównej).
