---
status: propozycja
tags: [gra, przedmioty, kuznia, balans]
źródło: "D-283 (Karol 15.12.2026, zatwierdzona); reguła, liczby robocze i symulacja — agent Karola 15.12.2026; wariant A dla Unique i liczby robocze przyjął koordynator do wdrożenia, Karol ogląda planszę"
---
# Kuźnia — składnik wybiera przedmiot (D-283)

> [!info] Co to jest
> Wykonanie decyzji D-283 z [[Rejestr decyzji]]: składniki nie dają już szczęścia, **rzadkość losuje się ze stałych szans**, a **najlepszy składnik wsadu wskazuje przedmiot w puli swojej krainy**. Sama decyzja jest zatwierdzona (Karol 15.12). **Liczby w tej notatce są robocze** — dobrał je agent z symulacji i zmienimy je przy optymalizacji tempa (D-280). Źródło liczb dla kodu: `swiat/kuznia/ustawienia.json`. Zmienia część [[Kuźnia i enchanter — dane i balans (propozycja)]] (szczęście wsadu i tabela szans od szczęścia znikają).

## Opis

### Reguła
1. **Rzadkość ze stałych szans** — takie same przy każdym wsadzie, w każdej krainie. Podnieść je może tylko drzewko gracza (niżej). Ochrona zostaje jak była: pierwsze wykucie daje Rare, Epic wypada najpóźniej po 10 wykuciach bez Epica.
2. **Pozycja składnika w krainie (1–5):** trzy zwykłe gatunki w kolejności stref (od początku krainy), potem rzadki potwór (4), potem Strażnik (5). Generator danych sprawdza tę kolejność ze strefami potworów.
3. **Najlepszy składnik wsadu** = z najdalszej krainy, a w niej z najwyższą pozycją. Wyznacza krainę wykucia: token i koszt w Rybkach tej krainy, pulę tej krainy. Składnik z dalszej krainy oznacza pulę tamtej krainy.
4. **Drabina przedmiotów:** przedmioty puli krainy w grupie stopnia wylosowanej rzadkości (zwykłe / rzadkie / epickie / legendarne / Unique, jak w D-230; grupa rzadkich od D-285 — niżej), ułożone poziomem. Przedmioty tego samego poziomu i stopnia to jeden szczebel (przedmiot w szczeblu losowy). Pozycja składnika wybiera szczebel: pozycja 1 → pierwszy, pozycja 5 → ostatni, pośrednie po równo.
5. **Więcej sztuk = szansa na następny, lepszy przedmiot:** +4 % za każdą sztukę ponad 4, najwyżej 48 % (16 sztuk). Rzadkości to nie zmienia.
6. **Poziom gracza jako górna granica:** liczą się tylko szczeble z przedmiotami, które gracz może nosić (poziom przedmiotu ≤ poziom gracza). Gdy wsad wskazuje wyżej, wypada najlepszy przedmiot, który gracz założy.
7. **Unique:** mała stała szansa, widoczna w oknie jako „UNIQUE 0.5%”; sam przedmiot to niespodzianka „???”. **Wariant A** (wybór koordynatora do wdrożenia): limit poziomu obowiązuje też Unique — przełącznik `drabina.uniqueBezLimitu = false`.
8. **Słabe składniki nie są bezużyteczne:** liczą się do sztuk wsadu (szansa na lepszy przedmiot); drugie wyjście to sprzedaż za Rybki (D-277).
9. **Przepisy specjalne — nie teraz** (Karol: „o przepisach powiemy później”). W ustawieniach czeka pusta lista `przepisy.lista`; nic jej jeszcze nie czyta.

### Szanse (liczby robocze)
> **Od 22.12.2026 (D-323, Paweł):** baza to Common 64 / Rare 25 / Epic 8,5 / Legendary 2 / Unique 0,5% (D-309). Legendary podnoszą składniki z krainy wykucia (Strażnik +0,25 punktu za sztukę, rzadki +0,1, razem najwyżej +4) i heks LUCKY FORGE (+0,4 za poziom, najwyżej +2). Tabela niżej jest z 15.12.

| Rzadkość | Szansa |
|---|---|
| Common | 63,5 % |
| Rare | 25 % |
| Epic | 8,5 % |
| Legendary | 2,5 % |
| Unique | 0,5 % |

> **Od 23.12.2026 (D-327, Paweł):** szansa rośnie też z liczbą sztuk. Każda sztuka ponad 4 dodaje Rare +0,8, Epic +0,5 i Legendary +0,15 punktu, więc pełne 16 sztuk to Rare +9,6, Epic +6, Legendary +1,8. Zabiera to Common, Unique bez zmian. Litość z D-309 widać w oknie jako pasek „GUARANTEED LEGENDARY n / 108”. Liczby robocze.

**Drzewko gracza — od D-323 pisze go heks LUCKY FORGE (Legendary).** Atrybut gracza `DrzewkoKuzni_<rzadkość>` (punkty procentowe, najwyżej 10 na rzadkość) dodaje do szansy tej rzadkości i zabiera z Common.

### Przykład: broń Wojownika z Lasu
Drabina zwykłego stopnia ma od D-285 4 szczeble: Miecz ze Sztachety (poz. 1), Tasak Rzeźnika Bolka (3), Fireplace Poker (5), Rusty Cutlass (7). Kula slime'a (pozycja 1) wskazuje Miecz ze Sztachety; Serce gaju (Strażnik, pozycja 5) — Rusty Cutlass, ale gracz na 1. poziomie i tak dostaje Miecz ze Sztachety (limit poziomu). 12 sztuk wsadu daje 32 % na następny szczebel (Tasak Rzeźnika Bolka), o ile gracz go już założy. Miecz Giermka (poz. 10) jest od D-285 setem Rare — wypada przy rzucie Rare (niżej).

### Sety Rare i poziomy zbroi (D-285, wdrożone 16.12)
- **Jeden set Rare na klasę w każdej krainie** (lista w `swiat/postacie/rzadkie_sety.py`, generatory katalogów biorą ją stamtąd):
  - Las (poz. 10): Wojownik — Giermek, Mag — Uczeń (Apprentice), Zwiadowca — Tropiciel (Tracker);
  - Bagno (poz. 15) i Dżungla (poz. 25): najwyższy dotąd zwykły set każdej klasy (Bagno: Komarnik, Łowca Ważek, Świetlikarz; Dżungla: Pirat, Papuga, Wróżbita).
- **Rzut Rare** celuje najpierw w grupę rzadkich (`stopnie_wg_rzadkosci.rare = [rzadki], [zwykly], [epicki]`). Gdy klasa nie ma w krainie przedmiotu Rare w tym slocie albo gracz ma za niski poziom, rzut przechodzi na zwykłą drabinę (szczebel ze składnika jak przy Common), a egzemplarz i tak ma rzadkość Rare. Gdy brakuje i zwykłych, wybiera z epickich.
- **Rzut Epic i wyżej:** rzadkie są w jednej drabinie ze zwykłymi i epickimi (`[epicki, rzadki, zwykly]`), szczebel wybiera składnik.
- **Poziomy zbroi = poziom broni setu o tej samej nazwie:** Bagno 11 / 13 / 15, epickie 18; Dżungla 21 / 23 / 25, epickie 28. Dotąd trzy zbroje krainy miały ten sam poziom (jeden szczebel) — punkt 2 z „Do ustalenia”.
- **Uczeń i Tropiciel w puli kuźni** (pytanie 228 a): 10 zbroi weszło do katalogu kowala jako sety Rare z angielskimi nazwami; 21 przedmiotów startowych (pustych od 14.12, w tym Kamień na Kijku) Index ukrywa, póki gracz ich nie ma (`tylkoStart`).
- **Premie setów Rare** (robocze): Las +7 % / +4 %, Bagno +8 % / +5 %, Dżungla +9 % / +6 % (zwykłe +5–7 % / +3–5 %, epickie +10 % / +6 %). Druga statystyka pozostałych setów bez zmian.
- **Ramki:** okno kuźni i Index biorą rzadkość z pola `stopien` (`rzadki` → ramka Rare).
- **Statystyki:** baza przedmiotu nie zależy od poziomu, więc zwykłe sety 11 i 13 różnią się na razie tylko wymaganym poziomem. Set Rare jest mocniejszy przez rzadkość egzemplarza (×1,25). Stopnie statystyk według poziomu — do optymalizacji D-280.
- **Przy okazji (D-285):** koło ocen łagodniej do A — szanse awansu F 95 %, D 88 %, C 76 %, B 62 %, A 45 %, S 22 %, SS 12 % (było 90/80/65/50/35/22/12); sakwa biżuterii losuje krainę z wagami Las 1 / Bagno 2 / Dżungla 4 (było po równo).

### Okno kuźni (wdrożone 15.12)
Pod gniazdami: ikona i napis **„LIKELY: <przedmiot>”** (gdy szczebel ma kilka przedmiotów — „1 OF 3 LV 11 ITEMS”), pod nim zielone **„+X% BETTER: <następny>”** albo „MORE INGREDIENTS = BETTER ITEM” / „LEVEL UP FOR BETTER ITEMS” / „BEST ITEM OF THIS LAND”. Cztery pigułki ze stałymi szansami Common–Legendary i różowa **„UNIQUE 0.5%”**; plakietka składnika w LOOT pokazuje jego pozycję (I–V) w kolorze krainy; „?” pokazuje stałe szanse (Unique jako „???”) i regułę w trzech zdaniach. Podgląd liczy serwer (wywołanie `szanse` ze slotem, 0,35 s po zmianie wsadu).

**Poprawki 16.12 (noc, agent Karola):**
- Zakładka WEAPONS u Wojownika: okno losuje broń albo tarczę po równo, a podgląd pokazywał sam miecz. Teraz pokazuje oba przedmioty w dwóch wierszach „50% <miecz>” i „50% <tarcza>”, każdy z własną ramką. Gracz bez broni w ręku widzi tylko broń, bo dostaje broń (D-280). Wiersz „+X% BETTER” jest w tym trybie schowany, regułę tłumaczy „?”.
- Pigułki szans mają większe litery: 46 px projektu w pigułce 130 × 54. Na telefonie to co najmniej 14 pt (Galaxy A06 ma skalę okna ok. 0,31). „UNIQUE 0.5%” i licznik sztuk są w drugim rzędzie, FORGE i „?” przesunięte 6 px niżej.
- Poradnik, krok kuźni: strzałka „PRESS FORGE! IT'S FREE” wskazuje FORGE z lewej strony, poziomo (reguła `dymek: "lewo"`). Nad przyciskiem zasłaniała pigułki szans.
- Nazwy przedmiotów i składników po angielsku u źródła: karta wyniku kucia, EQ, sprzedaż i podgląd biorą `nazwa_en` z katalogów (składniki np. Slime Goo, Troll Moss, Grove Heart).

**Poprawki 16.12 wieczór ([[Rejestr decyzji|D-292]], agent Karola; w Studio, gry nie publikowaliśmy):**
- Bez podglądu przedmiotu. Karol: „Absolutnie nie pokazuj Likely itemu. Psujemy i spoilerujemy output”. Zniknęły ikona i napisy „LIKELY: …”, „1 OF 3 …”, „+X% BETTER”, „LEVEL UP FOR BETTER ITEMS” i „BEST ITEM OF THIS LAND”, także dwa wiersze 50/50 u Wojownika. Pod gniazdami został jeden napis o wsadzie: „PUT INGREDIENTS IN” / „ADD n MORE” / „READY TO FORGE!”. Okno nadal pyta serwer o szanse (`szanse`), ale bierze z odpowiedzi tylko pigułki.
- Pigułki szans w jednym wierszu. Pięć pigułek (Common, Rare, Epic, Legendary i różowa Unique) stoi rzędem na środku pod napisem. Same procenty, bez podpisu „UNIQUE”, napis 34 px projektu w pigułce 98 × 46. Licznik „n / 16 (min 4)” jest pod pigułkami.
- Strona UPGRADE nie mruga. Lista przedmiotów, wiersze statystyk i kafel na postumencie przerysowują się tylko wtedy, gdy coś się w nich zmieniło. „Wyskok” kafla gra tylko przy innym przedmiocie. Wcześniej przy każdym odświeżeniu, np. po przejściu z FORGE na UPGRADE, wszystko budowało się od nowa i kafel wyskakiwał ze skali 0,6.
- Próba Play 16.12 nie zrobiła zrzutu okna. Świeży gracz próby stoi na ekranie wyboru klasy i rasy, który kończy dopiero przycisk PLAY, a pod nim okna się nie otwierają. Stan okna sprawdziła próba: 5 pigułek w jednym rzędzie, bez „UNIQUE” i bez „LIKELY”.

**Poprawki 23.12 (D-327, agent Pawła; w Studio, nieopublikowane):**
- Pięć pigułek z procentami rośnie przy dokładaniu składników. Podwyższone liczby są żółto-zielone, pigułka podskakuje. Napis nad nimi: „PUT INGREDIENTS IN” → „READY! MORE = BETTER ODDS” → „LEGENDARY +1.8%!”.
- Pod procentami pasek postępu do pewnego Legendary, bez procentów. Licznik sztuk zszedł pod pasek.
- Próba w Play: `tools/studio/proba_szczescia_kuzni.py`.

## Symulacja
Narzędzie: `swiat/kuznia/symulacja_d283.py` (plansza: `swiat/kuznia/plansza_d283.py`, raport w panelu). Założenia: 3 krainy × 250 walk, łup 85 % zwykłe / 12 % rzadkie / 3 % Strażnik, poziom gracza Las 1→10, Bagno 10→25, Dżungla 26→45, 2000 przejść na wariant. Gracz kuje, gdy ma 4 sztuki i token; Rybki pominięte (to osobna optymalizacja D-280).

| Sposób wsadu | Wykuć na grę | 1. Epic (walka, mediana) | 1. Legendary (walka, mediana / 90 % graczy) | Legendary na grę | Rzut Unique choć raz / prawdziwy przedmiot Unique | Najwyższy szczebel (Bagno / Dżungla) |
|---|---|---|---|---|---|---|
| Cały zapas (8–16 szt.) | 186 | 26 | 92,5 / 302 | 4,6 | 62 % / 24 % | 16 % / 22 % |
| 1 najlepszy + 7 słabych | 205 | 23 | 83 / 268 | 5,2 | 65 % / 25 % | 19 % / 29 % |
| Zawsze 4 sztuki | 411 | 12 | 42 / 136 | 10,3 | 87 % / 44 % | 5 % / 8 % |

- **Porównanie:** dawny system szczęścia — ok. 383 walk do pierwszej Legendy; wariant (g) z pytania 224 — ok. 92. Robocze liczby trafiają w (g). Inne sprawdzone tabele: 68/22/7/2,5 → 89 walk; 60/25/11/3,5 → 71 walk.
- Pierwszy Rare na 1. wykuciu (ochrona), pierwszy Epic ok. 6. wykucia.
- **Rzut Legendary daje przedmiot legendarnego stopnia tylko w ok. 40 %**: Las nie ma legend, a legendy Bagna (poz. 20) i Dżungli (poz. 30) blokuje limit poziomu — wtedy wypada najlepszy dostępny szczebel niższej grupy.
- Najwyższy szczebel Lasu (poz. 10) praktycznie nieosiągalny: gracz ma 10. poziom dopiero na końcu Lasu.

**Po D-285 (16.12, ta sama symulacja):** tempo bez istotnej zmiany, zmieniły się drabiny — Las ma 4 zwykłe szczeble (najwyższy, poz. 7, trafia 6–9 % wykuć), Bagno i Dżungla po 2 zwykłe szczeble także w zbrojach (najwyższy 22–32 % przy pełnym wsadzie), a set poz. 10 / 15 / 25 wypada z rzutu Rare.

| Sposób wsadu | Wykuć na grę | 1. Epic | 1. Legendary (mediana / 90 %) | Legendary na grę | Unique: rzut / przedmiot | Najwyższy zwykły szczebel (Bagno / Dżungla) |
|---|---|---|---|---|---|---|
| Cały zapas (8–16 szt.) | 186 | 26 | 87 / 306 | 4,7 | 59 % / 23 % | 22 % / 28 % |
| 1 najlepszy + 7 słabych | 205 | 23 | 85 / 270 | 5,1 | 65 % / 25 % | 25 % / 32 % |
| Zawsze 4 sztuki | 411 | 12 | 44 / 141 | 10,2 | 87 % / 44 % | 6 % / 8 % |

## Do ustalenia
Decyzje dla ludzi (Karol, Paweł); punkty 1 i 2 to pytania 233 i 234 w [[Pytania otwarte]]:
1. **Najtańszy wsad wygrywa.** Skoro rzadkość nie zależy od wsadu, wsad 4 sztuk daje najwięcej Legendary na grę (10,3 wobec 4,6 przy całym zapasie). Hamulcem jest tylko cena w Rybkach za wykucie — do ustawienia przy optymalizacji D-280 (np. koszt rośnie wolniej niż liczba wykuć albo zniżka za pełny wsad).
2. ~~**Zbroje Bagna i Dżungli mają po 3 sety tego samego poziomu**, więc drabina zbroi to tam jeden szczebel i składnik zmienia coś dopiero przy Epic. Propozycja: różne poziomy setów (np. 11 / 15 / 19) albo set wskazany przez składnik.~~ Rozstrzygnięte w D-285 (Karol 16.12): poziom zbroi = poziom broni setu o tej samej nazwie; wdrożone 16.12.
3. Opcjonalnie **ochrona Legendary** (np. najpóźniej po N wykuciach), gdyby rozrzut (90 % graczy dopiero po ok. 300 walkach) okazał się za duży w próbach z graczami.
4. **Węzły drzewka** piszące `DrzewkoKuzni_<rzadkość>` — kiedy i ile.
5. Unique: wariant A (limit poziomu) wdrożony; wariant B (Unique bez limitu) to jedna zmiana przełącznika.
6. Ostateczne liczby — przy optymalizacji tempa (D-280, cel ok. 6 h na 3 krainy).

## Wdrożenie (15.12.2026)
- Kod: `swiat/kuznia/ustawienia.json`, `dane.py`, `logika_kuzni.py` + lustro `zrodla/LogikaKuzni.luau`, `zrodla/SerwerKuzni.server.luau`; okno Pawła `src/client/OknoKuzniClient.client.luau`, `src/shared/KuzniaDane.luau`, `src/client/KuzniaSerwer.luau`, `src/client/KuzniaAtrapa.luau` (komentarze „D-283, Karol 15.12”).
- Próby: testy kuźni 23/23, próba kuźni w Play 14/14 (z nowym K07d — składnik wybiera przedmiot), próba kowala 12 OK / 0 błędów, poradnik w Play od zera 15/15 (krok kuźni OK), zabezpieczenie i ponowne wejście 10/10 (`bron` wykuwa i zakłada broń); szczegóły w [[Dziennik zmian]].
- Przy okazji: próba kuźni K07 liczy teraz mnożnik sprzętu D-272 (×2,5 przy złożeniu) — bez tego padała od 14.12 niezależnie od D-283.

## Wdrożenie D-285 (16.12.2026, agent Karola)
- Źródło setów Rare: `swiat/postacie/rzadkie_sety.py`; generatory: `zbroje_gladkie_sklep.py` (poziomy zbroi z katalogu broni, sety Rare), `bronie_klas_sklep.py`, `pula_wojownika_stroje.py` (ikony 2D Pawła z `assets/processed/IkonyWojownikaLas/obrazy.json` mają pierwszeństwo — generator ich nie cofa), `zestawy_sklep.py` (Uczeń i Tropiciel), `premie_setow.py`, `nazwy_en.py`, `tools/indeks_dane.py` (`tylkoStart`).
- Kuźnia: `ustawienia.json` (grupy stopni, koło ocen), `dane.py`, `logika_kuzni.py` + `LogikaKuzni.luau`; okna Pawła `OknoKuzniClient` i `OknoIndeksuClient` (ramka Rare, komentarz „D-285, agent Karola 16.12, w porozumieniu”); biżuteria `swiat/bizuteria/ustawienia.json` (wagi 1/2/4).
- Próby: testy kuźni 23/23, kowala 39/39, biżuterii 27/27, strojów i sklepu bez nowych błędów (sklep: 4 błędy z pustym zestawem startowym były już przed zmianą); Play: kuźnia 14/14, stroje 5 OK / 0 błędów (135 przedmiotów, w tym 10 nowych), kowal 10 OK / 2 błędy — oba przez walkę w Studio, która w czasie próby odrzucała przeciwników (pole „rozrzut” z równoległej pracy nad walką), nie przez dane D-285.

## Powiązane
- [[Rejestr decyzji]] — D-283, D-280, D-230, D-214
- [[Kuźnia i enchanter — dane i balans (propozycja)]]
- [[Rzadkość przedmiotów — zwykłe, epickie, legendarne, sekretne (propozycja)]]
- [[Sety epickie, legendarne i Unique — Bagno i Dżungla (propozycja)]]
- [[Drzewko umiejętności postaci]]
- [[00 Start]]
