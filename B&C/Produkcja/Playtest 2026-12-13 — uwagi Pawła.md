---
status: propozycja
tags: [produkcja, playtest, uwagi]
gra: bc
źródło: "Paweł 2026-12-13, czat z agentem podczas gry od zera w Studio (Play ze znacznikiem próby — świeży gracz, prawdziwy zapis nietknięty): „zbieraj moje uwagi, które będę tutaj pisał podczas gameplayu”, na koniec: „zapisz mi postęp gry i pytania, żebym mógł do nich jutro wrócić; na razie nic nie rób z tych uwag, zajmiemy się tym jutro”"
---
# Playtest 2026-12-13 — uwagi Pawła

> [!info] Dla kogo i jak czytać
> Dla Pawła (powrót jutro) i Karola. 19 uwag z gry od zera (13.12) i dopiski z 14.12 (od #20), w kolejności zgłaszania, z planem agenta. **Nic z tej listy nie jest jeszcze zrobione** — Paweł: „na razie nic nie rób z tych uwag, zajmiemy się tym jutro”. Postęp samej rozgrywki nie został zapisany: próba szła na świeżym graczu bez zapisu (D-110), więc jutro gra znowu startuje od zera. Zrzuty Pawła były tylko w czacie, opisy niżej je zastępują.

## Uwagi

### Postać i ekwipunek
- [ ] **1. Czerwone piksele w łapce.** Goblin-zwiadowca (może też inne rasy) ma w łapce coś czerwonego, czego nie powinno tam być. Plan: sprawdzić rasy × klasy, skąd ta część (broń, akcesorium rasy, resztka modelu).
- [ ] **6. Hełm znikąd.** Po kilku walkach goblin dostał szary hełm z żółtymi oczami (i chyba strój na tułowiu), a w EQ go nie ma. Wygląd postaci rozjeżdża się ze stanem EQ. Plan: sprawdzić przymierzalnię kowala, łup i automatyczne zakładanie po walce; możliwe wspólne źródło z #1.
- [ ] **14a. Karta statystyk w EQ.** Liczby STR, CON, INT, DEX, LUCK, ARM źle ułożone (dosunięte do prawej, przy obwódce), wszystkie w jednym kolorze zamiast turkusu.
- [ ] **14b. Podpowiedź siły.** Pokazuje średni przedział obrażeń (za ile gracz uderza).
- [ ] **19. Podpowiedzi statystyk z walki.** *(14.12 agent Karola: od D-272 stan gracza mnoży wpisy `kowal` i `kuznia` × `D.modyfikatory.sprzet.mnoznik` (2,5) przy złożeniu bohatera — podpowiedzi i karta przedmiotu muszą to uwzględnić, patrz zadanie w [[Zadania]].)* Po najechaniu na statystykę w karcie bohatera: prawdziwe HP w walce (CON), szansa na krytyk i unik w % (DEX, LUCK), % blokowanych obrażeń (ARM), przedział obrażeń (STR, razem z 14b). Liczby z tego samego wzoru co serwer walki (podgląd bohatera), nie z przybliżenia.
- [ ] **23. Sprzedaż przedmiotów z menu kołowego w EQ** (Paweł 14.12: „zrobienie możliwości sprzedawania przedmiotów tym menu kołowym, na razie jest coming soon”). Dziś prawy przycisk na przedmiocie daje SELL z podpisem SOON (`EquipmentPanelClient`, D-197: sprzedaż wymaga serwera). Plan: sprzedaż za Rybki przez serwer (kuźnia dla wykutych egzemplarzy, serwer biżuterii dla biżuterii, kowal dla jego przedmiotów), cena zależna od rzadkości, krainy i ocen, potwierdzenie przy Epic i wyżej, bez sprzedaży założonych i broni startowej. Ceny do pokazania przed wdrożeniem (żeby sprzedaż nie stała się lepszym źródłem Rybek niż walka).
- [ ] **24. Sloty EQ pokazują zrzuty modeli zamiast ikon** (Paweł 14.12: „czemu tutaj przedmioty nie mają ikon, tylko są modele”). Na zrzucie hełm, zbroja i pas w slotach mają wyrenderowany model 3D (szary, płaski) zamiast ikony w stylu Candy jak broń i biżuteria. Plan: sprawdzić, skąd te przedmioty przychodzą (kowal, kuźnia, łup po walce — możliwy związek z #6) i czy mają ikonę 2D w `Shared.IkonyPrzedmiotow` / `Shared.Items`; brakujące ikony dorobić jednym arkuszem albo podpiąć istniejące.
- [ ] **30. Nowa postać startuje „goła”, tylko z bronią startową** (Paweł 14.12: „postać powinna być goła na początku, tylko broń początkowa”). Świeży gracz ma mieć puste sloty stroju (hełm, zbroja, pas, buty, rękawice itd.) — w EQ i na modelu — a założoną tylko broń startową swojej klasy. Plan: sprawdzić, co dziś dostaje nowy zapis (stan startowy EQ, stroje klasy w przymierzalni, domyślny wygląd rasy) i usunąć startowe części stroju; zapis istniejących graczy bez zmian. Prawdopodobnie to samo źródło co #6 i #24 (części stroju, których nie ma w EQ) — robić razem.

### Kuźnia i kowal
- [ ] **14c. Plakietki ocen na karcie YOU GOT po wykuciu.** Ten sam wiersz co biżuteria (plakietka, skrót, liczba, ikonka).
- [ ] **15. Menu kołowe kuźni w stylu Candy Sky** (HELMS / CHESTS / GLOVES / BOOTS / BELTS — dziś ciemne, kamienno-lawowe). Z komponentów z Higgsfield, jeden arkusz, jeden wariant, pokazany przed wgraniem.
- [ ] **16a. Upgrader (koło ocen): opcja AUTO** — kręci samo do oceny wybranej przez gracza; z przyciskiem STOP i zatrzymaniem, gdy kończą się Rybki albo materiały.
- [ ] **16b. Łagodniejsze szanse koła ocen.** → [[Pytania otwarte]] #219.
- [ ] **17. Kowal: 5 wykuć dało ten sam przedmiot.** Sprawdzić pulę losowania dla klasy i poziomu, czy losowanie nie jest stałe, i policzyć, czy to pech, czy błąd.
- [ ] **31. Cena w Rybkach na przyciskach kowala i maga** (Paweł 14.12: „u kowala nie pokazuje rybek oraz u maga tak samo, ile trzeba za wykucie, enchant”). Gracz nie widzi, ile kosztuje wykucie u kowala ani zaklęcie (ENCHANT) u maga. Plan: na przycisku akcji (i przy ×1 / ×5 / ×10, jeśli są) cena z ikonką Rybki z HUD i liczbą przez `Liczby.skrot`; cena czerwona albo przycisk wyszarzony, gdy Rybek brakuje; liczby brane z serwera (ta sama tabela, z której serwer pobiera opłatę), nie wpisane na sztywno. Sprawdzić też koło ocen i sakwy biżuterii, czy pokazują koszt tak samo.

### Biżuteria u maga (strona agenta Pawła)
- [ ] **18. Nagłówek kolekcji** (COLLECTION + filtry ALL / NECK / RING / TRINKET) źle docięty: kafelki wchodzą pod filtry i są ucięte od góry.
- [ ] **18.1. Całe okno JEWELRY do przejścia:** licznik „1” na zakładce FOREST wystaje i jest ucięty, naklejka EPIC+ wychodzi poza panel i nachodzi na ×10, napisy w RULES ściśnięte i różnej wielkości, pasek przewijania na kafelkach, zakładki ENCHANT / JEWELRY przyklejone do ramki. Sprawdzić na telefonie i PC.
- [ ] **20. Źle wycięte grafiki** (Paweł 14.12: „niektóre rzeczy są źle wycięte, np. ikonki biżuterii czy worek w menu jewelry”). Plan: przejrzeć 33 ikony biżuterii i 3 sakwy krain (wycięcie tła, obwódka, przycięte krawędzie, zapas wokół) w `assets/processed/` i w grze; złe sztuki wyciąć na nowo z oryginałów (bez nowych generacji, jeśli oryginał jest dobry) i wgrać po Twoim „tak”. Przy okazji sprawdzić resztę grafik z tej serii Candy (przyciski, ramki) pod kątem tego samego błędu.

### Drzewko umiejętności
- [ ] **7. Gold I / Gold II i Treasure** mówią o złocie, a w grze są Rybki — nowe nazwy, opisy i ikony (arkusz Higgsfield, pokazany przed wgraniem).
- [ ] **7.1. Audyt całego drzewka** względem stanu gry: nazwy, opisy, ikony, czy premia działa, odwołania do rzeczy, których już nie ma, liczby w opisach kontra w kodzie. Wynik: lista rozjazdów z propozycją poprawki.
- [ ] **7.2. Wypełnienie heksów** (pasek postępu, np. STR I, CON I, Poison Arrow 1/5) ma zaczynać się od samej dolnej krawędzi kafelka — dziś kończy się nad nią.
- [ ] **9. Zakładka zakładania umiejętności w oknie drzewka** — odblokowane umiejętności zakładane według dotychczasowych zasad drzewka (sloty odblokowywane w drzewku). Dziś lista umiejętności siedzi tymczasowo w plecaku EQ. Plan: przeczytać zasady w sejfie, pokazać układ przed budową.

### Świat i walka (teren Karola)
- [x] **3a. Napis „TOWN (E)” nad kamieniem powrotu** — usunąć; zostaje podpowiedź „RETURN STONE / Return to town”. — 14.12 agent Karola: usunięty w `swiat/las_pas_gra/zbuduj.py` (Las, Bagno, Dżungla), wdrożony w Studio.
- [ ] **3b. Sekretny kamień** za kamieniem powrotu: po obejściu „???”, przytrzymanie E → sekretne miejsce ze skrzynią z sekretnym przedmiotem. → [[Pytania otwarte]] #218.
- [ ] **11. Długi respawn leśnego trolla** — celowo? → [[Pytania otwarte]] #220.
- [x] **12. Scenka otwierania bramy Lasu** — postać blokuje się o ścianę. Scenka to świeża robota Karola (13.12, próba 16/16) — poprawka w porozumieniu z nim. — 14.12 agent Karola (Karol wie): w korytarzu od wrót do polany stała latarnia z wyglądu Candy (11.12) — rekwizyty Candy z kolizją mają teraz zakaz w korytarzu (`styl_candy.json` → `korytarz`, test bramy 6b); kot, który utknie na przeszkodzie w biegu pod kłódkę, przebiega przez nią (kolizja zdjęta tylko u gracza i tylko na czas biegu). Próba bramy 16/16.
- [ ] **13. Teleport nie działa po pokonaniu Grove Guardiana** mimo przejścia do nowej krainy. **Wysoki priorytet** (blokuje postęp). Sprawdzić flagę pokonania i odczyt w teleporcie; wykluczyć wpływ trybu próby bez zapisu. — 14.12 agent Karola: to nie błąd kodu — po Strażniku gracz dostaje Forest Gem i musi włożyć go w gniazdo portalu w miasteczku (D-205); próba `proba_portalu.py` 8/8 (gem, baner, wskazówka, gniazdo, PORTAL UNLOCKED!, teleport do Lasu). Krok łatwo przeoczyć — decyzja w [[Pytania otwarte]] #222.
- [ ] **25. Kryształ Strażnika Lasu jako prawdziwy przedmiot** (Paweł 14.12: „dodaj jeszcze faktyczną ikonę oraz model kryształu, który dropi ze strażnika lasu, oraz opis, co daje: »służy do odpalenia bramy teleportu«, i daj, że jak go pokonamy, to wyświetla się w liście dropów po walce z nim, ale tylko za 1 razem”). Plan: ikona Candy i model 3D kryształu; opis (po angielsku w grze, np. „Activates the teleport gate”); kryształ w liście nagród po walce z Grove Guardianem tylko przy pierwszym zwycięstwie (flaga w stanie gracza, przy kolejnych walkach nie wypada). Związane z #13 (teleport po pokonaniu Strażnika nie działa) — kryształ ma być widocznym znakiem, że brama jest odblokowana. Mapa ma już punkt `Workspace/LasPas/Punkty/FilarKrysztal`. Pas Lasu i łup Strażnika są Karola — w porozumieniu z nim.
- [ ] **22. Ekran walki: źle ułożone plakietki na górze** (Paweł 14.12, zrzut z porażki z Grove Guardianem). Plakietki LV 6 / BOSS / LV 10 siedzą na górnej krawędzi pasków z imionami i zasłaniają litery („GOBLIN WARRIOR”, „GROVE GUARDIAN”); przy okazji napis DEFEAT zakrywa paski życia i znak VS. Ekran walki jest Karola (`swiat/test_walki2/zrodla/InterfejsWalki2.luau`) — poprawka w porozumieniu z nim.

### Okna i grafiki
- [ ] **2. Karta podpowiedzi przy jajkach z petami** — dalej stara, do wygenerowania na nowo.
- [ ] **4. Przyciski ×1 / ×2 / ×4** (prędkość) — przez środek każdego idzie pionowy pasek (źle pocięty obrazek).
- [ ] **5a. Okno nagród po walce:** stara ikonka rybki → nowa z HUD.
- [ ] **5b. Okno nagród po walce:** ikonka EXP i dropu z potwora krzywo w kafelku.
- [ ] **8. Modele jaj** do przerysowania pod styl Candy Sky (dziś realistyczna kora z żyłkami). W repo leży niezapisany folder `swiat/jajko_dzungli_candy/` — przed pracą sprawdzić, czyj, żeby nie dublować.
- [ ] **8a (obserwacja agenta).** Napisy przy jajku po polsku („JAJKO KOROWE”, „KUP JAJKO”), a reszta podpowiedzi po angielsku.
- [ ] **26. Scenka wyklucia peta w stylu Candy** (Paweł 14.12: „poprawienie tych efektów oraz podpowiedzi, którą widzisz pod jajkiem, na nasz styl”; zrzut: Cattail, COMMON, „AGAIN!”). Do poprawy: kolczasty komiksowy wybuch „AGAIN!” (ten sam typ gwiazdy, który Paweł odrzucił w scenie sakwy 12.12), napis rzadkości COMMON wchodzi na jajko, a podpowiedź pod jajkiem („Pet copy: Cattail (Common) — +3% Strength”) to zwykły ciemny pasek w domyślnej czcionce. Plan: efekty jak w scenie sakwy (miękkie światło, fala, iskry jak żar, napis rzadkości w barwie i z awansem), podpowiedź jako karta Candy (ramka rzadkości, nazwa peta, premia z ikonką statystyki jak w EQ, czy to nowy pet, czy kopia). Przed pracą sprawdzić, czyja jest scenka jajek (serwer `PetyProba`), żeby nie wejść w cudzą robotę.
- [ ] **27. Efekty trafienia rzadkich petów** (Paweł 14.12: „tak samo efekty trafiania rzadkich petów ulepszyć trzeba na nasz styl, dopracować bardziej”). Plan: stopniowanie jak w scenie sakwy — Rare lekko, Epic słup światła i dzwonki, Legendary dłuższe napięcie, złoty słup, fala i fanfara, Unique tęcza i chwila zwolnienia; napis rzadkości z awansem, konfetti od Epic. Bez kolczastych gwiazdek. Robione razem z #26 (ta sama scenka jajek).
- [ ] **28. Premie petów mają naprawdę działać** (Paweł 14.12: „żeby bonusy petów rzeczywiście działały, dawały coś”). Plan: sprawdzić łańcuch od założonego peta do walki (serwer `PetyProba` → Modyfikatory → serwer walki i podgląd bohatera): czy np. „+3% Strength” zmienia STR w karcie bohatera i obrażenia w walce, czy kopie i ulepszenia się sumują, czy premie nie giną w zaokrągleniu (por. pytanie 211 — drzewko). Jeśli działają, ale są za małe, żeby je poczuć — propozycja większych liczb do decyzji. Wynik pokazać liczbami: statystyki bez peta i z petem.
- [ ] **29. Podwójne i potrójne otwieranie jajka z drzewka widać w scenie** (Paweł 14.12: „jak mamy w drzewku podwójne otwieranie jajka oraz potrójne, żeby się pokazywały rzeczywiście tyle modeli i animacja działała na każdym”). Plan: przy x2 / x3 w scenie pojawiają się 2 albo 3 jajka obok siebie, każde pęka i wykluwa swojego peta z własną animacją i efektem swojej rzadkości (najrzadszy na końcu albo w środku, z największym efektem), na końcu jedna karta z wszystkimi wynikami. Sprawdzić też, czy serwer naprawdę daje 2–3 pety (czy premia z drzewka działa — por. #7.1, #28). Robione razem z #26 i #27.
- [ ] **32. Cała scenka jajek pod nasz styl** (Paweł 14.12: „popraw ogólnie efekty dropienia, animacje jajek pod nasz styl”). Ogólny przegląd całej sekwencji, nie tylko wyklucia: pojawienie się jajka po kupnie, kołysanie i pękanie (rytm i napięcie jak w scenie sakwy), skorupki i dym, wyskok peta, jego przelot do gracza albo do listy petów oraz efekty przy zdobyciu (drop). Wszystko w miękkim stylu Candy Sky (światło, fala, iskry jak żar, bez kolczastych komiksowych gwiazd), stopniowane rzadkością. Jedna wspólna praca z #26, #27 i #29 — najpierw krótki film obecnej scenki z rozpisaniem, co zmieniamy, potem przebudowa i film „po”.

### Sklep i ekonomia
- [ ] **10. Prawdziwy sklep za Robuxy** zamiast atrap, zgodny z grą. Duża rzecz — nic nie budujemy przed decyzją. → [[Pytania otwarte]] #217.
- [ ] **21. Diamenty także z walk** (Paweł 14.12: „powinno się ich może dostawać trochę z walk też, bo sam level bardzo długo schodzi, robienie drzewka”). Dziś Diamenty przychodzą głównie z poziomów, więc drzewko rośnie za wolno. Plan: sprawdzić, skąd dziś są Diamenty i ile kosztuje drzewko, policzyć tempo kalkulatorem balansu i zaproponować mały, rzadki drop z walk (np. tylko Strażnicy i elity albo mała szansa z każdej walki). Uwaga: Diamenty to waluta premium (D-031: droppery dają „bardzo mało Kryształów”) i są sprzedawane za Robuxy (#10), więc liczby muszą nie podcinać sklepu — do decyzji z liczbami przed wdrożeniem.

## Kolejność na jutro (propozycja agenta)
1. Błędy blokujące: #13 (teleport), #28 (premie petów), #6, #1, #24 i #30 (wygląd postaci kontra EQ, ikony w slotach, goła postać na start), #17 (kowal).
2. Szybkie poprawki okien: #3a, #4, #5, #14a, #18, #18.1, #20, #22, #31, #7.2, #8a.
3. Podpowiedzi z prawdziwymi liczbami: #14b, #19, #14c.
4. Większe: #7 + #7.1 (drzewko), #16a, #23, #25 (razem z #13), #9, #15, #2, #8, #26 + #27 + #29 + #32 (cała scenka jajek).
5. Po decyzjach: #3b, #10, #11, #12, #16b, #21 (liczby Diamentów z walk).

## Powiązane
- [[Zadania]] · [[Pytania otwarte]] · [[Biżuteria — szkatułki, lista i łączenie duplikatów]] · [[Przegląd gry 2026-11-30 — błędy, poprawki i ocena]]
