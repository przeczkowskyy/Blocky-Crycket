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
4. **Drabina przedmiotów:** przedmioty puli krainy w grupie stopnia wylosowanej rzadkości (zwykłe / epickie / legendarne / Unique, jak w D-230), ułożone poziomem. Przedmioty tego samego poziomu i stopnia to jeden szczebel (przedmiot w szczeblu losowy). Pozycja składnika wybiera szczebel: pozycja 1 → pierwszy, pozycja 5 → ostatni, pośrednie po równo.
5. **Więcej sztuk = szansa na następny, lepszy przedmiot:** +4 % za każdą sztukę ponad 4, najwyżej 48 % (16 sztuk). Rzadkości to nie zmienia.
6. **Poziom gracza jako górna granica:** liczą się tylko szczeble z przedmiotami, które gracz może nosić (poziom przedmiotu ≤ poziom gracza). Gdy wsad wskazuje wyżej, wypada najlepszy przedmiot, który gracz założy.
7. **Unique:** mała stała szansa, widoczna w oknie jako „UNIQUE 0.5%”; sam przedmiot to niespodzianka „???”. **Wariant A** (wybór koordynatora do wdrożenia): limit poziomu obowiązuje też Unique — przełącznik `drabina.uniqueBezLimitu = false`.
8. **Słabe składniki nie są bezużyteczne:** liczą się do sztuk wsadu (szansa na lepszy przedmiot); drugie wyjście to sprzedaż za Rybki (D-277).
9. **Przepisy specjalne — nie teraz** (Karol: „o przepisach powiemy później”). W ustawieniach czeka pusta lista `przepisy.lista`; nic jej jeszcze nie czyta.

### Stałe szanse (liczby robocze)
| Rzadkość | Szansa |
|---|---|
| Common | 63,5 % |
| Rare | 25 % |
| Epic | 8,5 % |
| Legendary | 2,5 % |
| Unique | 0,5 % |

**Drzewko gracza — haczyk gotowy, węzłów brak.** Atrybut gracza `DrzewkoKuzni_<rzadkość>` (punkty procentowe, najwyżej 10 na rzadkość) dodaje do szansy tej rzadkości i zabiera z Common. Dziś w drzewku nie ma węzła, który by go pisał (jest tylko LUCKY FIND i statystyka LUCK), więc premia wynosi 0.

### Przykład: broń Wojownika z Lasu
Drabina zwykłego stopnia ma 5 szczebli: Miecz ze Sztachety (poz. 1) … Miecz Giermka (poz. 10). Kula slime'a (pozycja 1) wskazuje Miecz ze Sztachety; Serce gaju (Strażnik, pozycja 5) — Miecz Giermka, ale gracz na 1. poziomie i tak dostaje Miecz ze Sztachety (limit poziomu). 12 sztuk wsadu daje 32 % na następny szczebel (Tasak Rzeźnika Bolka), o ile gracz go już założy.

### Okno kuźni (wdrożone 15.12)
Pod gniazdami: ikona i napis **„LIKELY: <przedmiot>”** (gdy szczebel ma kilka przedmiotów — „1 OF 3 LV 11 ITEMS”), pod nim zielone **„+X% BETTER: <następny>”** albo „MORE INGREDIENTS = BETTER ITEM” / „LEVEL UP FOR BETTER ITEMS” / „BEST ITEM OF THIS LAND”. Cztery pigułki ze stałymi szansami Common–Legendary i różowa **„UNIQUE 0.5%”**; plakietka składnika w LOOT pokazuje jego pozycję (I–V) w kolorze krainy; „?” pokazuje stałe szanse (Unique jako „???”) i regułę w trzech zdaniach. Podgląd liczy serwer (wywołanie `szanse` ze slotem, 0,35 s po zmianie wsadu).

**Poprawki 16.12 (noc, agent Karola):**
- Zakładka WEAPONS u Wojownika: okno losuje broń albo tarczę po równo, a podgląd pokazywał sam miecz. Teraz pokazuje oba przedmioty w dwóch wierszach „50% <miecz>” i „50% <tarcza>”, każdy z własną ramką. Gracz bez broni w ręku widzi tylko broń, bo dostaje broń (D-280). Wiersz „+X% BETTER” jest w tym trybie schowany, regułę tłumaczy „?”.
- Pigułki szans mają większe litery: 46 px projektu w pigułce 130 × 54. Na telefonie to co najmniej 14 pt (Galaxy A06 ma skalę okna ok. 0,31). „UNIQUE 0.5%” i licznik sztuk są w drugim rzędzie, FORGE i „?” przesunięte 6 px niżej.
- Poradnik, krok kuźni: strzałka „PRESS FORGE! IT'S FREE” wskazuje FORGE z lewej strony, poziomo (reguła `dymek: "lewo"`). Nad przyciskiem zasłaniała pigułki szans.
- Nazwy przedmiotów i składników po angielsku u źródła: karta wyniku kucia, EQ, sprzedaż i podgląd biorą `nazwa_en` z katalogów (składniki np. Slime Goo, Troll Moss, Grove Heart).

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

## Do ustalenia
Decyzje dla ludzi (Karol, Paweł); punkty 1 i 2 to pytania 233 i 234 w [[Pytania otwarte]]:
1. **Najtańszy wsad wygrywa.** Skoro rzadkość nie zależy od wsadu, wsad 4 sztuk daje najwięcej Legendary na grę (10,3 wobec 4,6 przy całym zapasie). Hamulcem jest tylko cena w Rybkach za wykucie — do ustawienia przy optymalizacji D-280 (np. koszt rośnie wolniej niż liczba wykuć albo zniżka za pełny wsad).
2. **Zbroje Bagna i Dżungli mają po 3 sety tego samego poziomu**, więc drabina zbroi to tam jeden szczebel i składnik zmienia coś dopiero przy Epic. Propozycja: różne poziomy setów (np. 11 / 15 / 19) albo set wskazany przez składnik.
3. Opcjonalnie **ochrona Legendary** (np. najpóźniej po N wykuciach), gdyby rozrzut (90 % graczy dopiero po ok. 300 walkach) okazał się za duży w próbach z graczami.
4. **Węzły drzewka** piszące `DrzewkoKuzni_<rzadkość>` — kiedy i ile.
5. Unique: wariant A (limit poziomu) wdrożony; wariant B (Unique bez limitu) to jedna zmiana przełącznika.
6. Ostateczne liczby — przy optymalizacji tempa (D-280, cel ok. 6 h na 3 krainy).

## Wdrożenie (15.12.2026)
- Kod: `swiat/kuznia/ustawienia.json`, `dane.py`, `logika_kuzni.py` + lustro `zrodla/LogikaKuzni.luau`, `zrodla/SerwerKuzni.server.luau`; okno Pawła `src/client/OknoKuzniClient.client.luau`, `src/shared/KuzniaDane.luau`, `src/client/KuzniaSerwer.luau`, `src/client/KuzniaAtrapa.luau` (komentarze „D-283, Karol 15.12”).
- Próby: testy kuźni 23/23, próba kuźni w Play 14/14 (z nowym K07d — składnik wybiera przedmiot), próba kowala 12 OK / 0 błędów, poradnik w Play od zera 15/15 (krok kuźni OK), zabezpieczenie i ponowne wejście 10/10 (`bron` wykuwa i zakłada broń); szczegóły w [[Dziennik zmian]].
- Przy okazji: próba kuźni K07 liczy teraz mnożnik sprzętu D-272 (×2,5 przy złożeniu) — bez tego padała od 14.12 niezależnie od D-283.

## Powiązane
- [[Rejestr decyzji]] — D-283, D-280, D-230, D-214
- [[Kuźnia i enchanter — dane i balans (propozycja)]]
- [[Rzadkość przedmiotów — zwykłe, epickie, legendarne, sekretne (propozycja)]]
- [[Sety epickie, legendarne i Unique — Bagno i Dżungla (propozycja)]]
- [[Drzewko umiejętności postaci]]
- [[00 Start]]
