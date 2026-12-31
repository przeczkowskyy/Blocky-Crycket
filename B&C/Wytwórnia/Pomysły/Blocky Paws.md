---
status: propozycja
typ: pomysł-gry
gra: Blocky Paws
etap: prototyp
zdanie: "Uliczny kot schodzi do kanałów, zbiera łup i włóczką przerabia zwykły miecz na legendę."
ocena_agenta: 
werdykt_agenta: 
ocena_karol: 
ocena_pawel: 
d1: 
d7: 
sesja_min: 
ccu: 
miejsce: https://www.roblox.com/games/113355812229244/BlockyPaws
tags: [wytwórnia, pomysł]
---
# Blocky Paws

**Zlecenie Karola (30.12.2026, czat):** „to jest nasza nowa gra (…), na którym będziemy tutaj pracować”. Grę zaczął Paweł. Rozwiązania opisane niżej to propozycja agenta, dopóki Karol albo Paweł w nie nie zagra i ich nie przyjmie.

## W skrócie
- **Co to jest:** gra akcji z łupem w stylu Path of Exile, z kotami i pikselami. Widok z góry, telefon i komputer.
- **Co już działa:** zaułek, lekcja na dachu, trzy krainy w mieście (kanały, złomowisko, muzeum), las Pawła z obozem i pięcioma losowymi mapami, czternastu bossów, granie w pojedynkę i do czterech osób, przedmioty, 36 unikatów, elitarne potwory, włóczki, drzewko, zapis postępu.
- **Gdzie jest:** miejsce w grupie studia, wersja 78 opublikowana 31.12.2026 o 13:30. Łączy wszystko, co Paweł miał w repo i w Studio do 13:28, z pracą agenta Karola. Gra jest prywatna. Pustynię widać tylko w Studio (`GOTOWA = false` w `Strefy.luau`).
- **Kod:** osobne repozytorium Pawła `przeczkowskyy/RobloxPOE`, folder `gra/`. Najnowszy kod leży na razie tylko u Karola: [[Blocky Paws — podział prac i log]].

## Jak się w to gra
1. Kot budzi się w zaułku z jednym mieczem. Stary kot **Grandpa Mog** opowiada, jak Król Szczurów ukradł Wielki Kłębek.
2. Gracz wybiera broń: miecz, łuk albo różdżkę. Mog zabiera kota na **dach z wielką plandeką**, a lekcja dopasowuje się do tej broni. Uczy też włóczki, księgi umiejętności i drzewka. Nie da się jej pominąć, można ją potem powtórzyć.
   Pierwsze przejście przez kanały jest dalszym ciągiem nauki: Mog prowadzi kota do Króla Szczurów.
3. Pod szyldem GO TO ADVENTURE otwiera się mapa. Do krain wozi **taksówka**, a pokój na mapie zapala się w całości, gdy kot do niego wejdzie.

| Poziom | Boss | Co jest obok głównej drogi |
|---|---|---|
| The Old Drain | Gnaw the Digger, wyskakuje spod ziemi | gniazda szczurów, skrzynie, zadanie |
| Flooded Halls | Big Gloop, wielki szlam | ukryte przejście z tajną skrzynią, lampa Finna |
| Rat King's Court | The Rat King, trzy fazy walki | łup za całą krainę |
| Rusty Acres (złomowisko) | Brutus, wielki pies | kontenery z szopami, ukryte przejście, złoty klucz Sparky'ego |
| The Crusher Line (złomowisko) | Don Racco, szop w garniturze | prasy, które miażdżą kota i potwory, czerwony guzik Bolta |
| The Magnet Yard (złomowisko) | Magnus, dźwig z elektromagnesem | drony, które szarpią kota do siebie, kluczyki Otisa |
| Hall of Arms (muzeum) | Sir Clanks, pusta zbroja | nawiedzone gabloty, latające miecze |
| Tomb Wing (muzeum) | Purramses, kocia mumia | sarkofagi, skarabeusze, promienie z posągów |
| Dino Hall (muzeum) | Bonezilla, szkielet T-Reksa | jaja, stado małych raptorów |

Krainy otwierają bossowie: Król Szczurów otwiera złomowisko, a Magnus muzeum (D-369). Kto otworzył muzeum Brutusem przed 31.12, ma je otwarte dalej.

## Drzewko na nowo (31.12.2026, polecenie Karola)
Karol: „zajmijmy się troszkę lepiej optymalizacją, również optymalizacją i czytelnością drzewka”. Układ i liczby Pawła zostały bez zmian, zmienił się wygląd i sposób rysowania.
- **Cały ekran.** Pod drzewkiem gra nie rysuje już świata.
- **Od razu widać, co jest moje:** droga kota jest złota, węzły do wzięcia są jasne, reszta przygaszona. Grupy mają kolor i podpis (HEALTH, SWORDS, FIRE).
- **Filtry na dole:** ATTACK, MAGIC, CRIT, SPEED, HEALTH, DEFENSE, MANA, ELEMENTS i LUCK podświetlają pasujące węzły.
- **Lekcja:** przy wyborze klasy trzy duże pola stoją na środku, a strzałka i karta się nie zasłaniają. Sprawdzone też na telefonie.

| Czas rysowania klatki | Przed | Po |
|---|---|---|
| Telefon, drzewko stoi | 7,1 ms | 0,7 ms |
| Telefon, przesuwanie | 10,7 ms | 1,5–1,9 ms |
| Telefon, pierwsze otwarcie | 207 ms | 36 ms |
| Komputer, drzewko stoi | 9,7 ms | 1,6 ms |
| Komputer, przesuwanie | 14,6 ms | 5 ms |
| Komputer, pierwsze otwarcie | 568 ms | 77 ms |

Pomiar na komputerze Karola; „telefon” to rozmiar ekranu telefonu, nie prawdziwe urządzenie. Stojące drzewko zmierzone także w Studio (0,7 i 1,6 ms), reszta tylko poza Studiem.

## Bossowie: nowe ataki (31.12.2026, polecenie Karola)
Paweł wcześniej przebudował pozostałych bossów w mieście oraz wszystkich w lesie i na pustyni: mają po 6–9 ataków i ich nie powtarzają. Stary stały schemat mieli jeszcze tylko dwaj ze złomowiska.
- **Don Racco:** łom, który wraca jak bumerang, odbijające się pokrywy, skoki z falą uderzeniową i rzędy spadających kostek złomu z jedną bezpieczną luką. 17,5 tys. życia.
- **Magnus:** wirujący magnes, który w drugiej fazie zmienia kierunek, a w trzeciej ma dwa ramiona; przyciąganie zakończone uderzeniem; rzucane wraki z odłamkami. 23 tys. życia.
- **Bossowie w mieście, ostatnia faza:** co trzeci atak następuje bez przerwy po poprzednim.
- **Bonezilla, druga postać:** toczenie zapowiada się 0,7 zamiast 0,5 sekundy. Średni bot przegrywał albo utykał w dwóch próbach z czterech, teraz wygrał trzy z trzech (91–133 s).
- **Trudność według bota:** Racco i Magnus zadają na sekundę ok. 25% więcej niż wcześniej (Racco po tym pomiarze jeszcze lekko osłabiony). Wszystkie próby botów z tymi dwoma kończyły się wygraną, a w przejściu gry słabszy kot zginął raz na Racco. Liczby to propozycja agenta.

## Las i pustynia: strefy Pawła (31.12.2026)
- **Jak się tam trafia:** po pokonaniu Bonezilli na mapie pojawia się druga zakładka, THE WILDWOOD. Bazą jest obóz.
- **Pięć map:** Sunny Plains, Soggypaw Swamp, The Oldwood, Glowcap Gully i Heartwood. Układ losuje się przy każdej wyprawie, a we wspólnej grze wszyscy dostają ten sam.
- **Inne nowości Pawła:** sekretne miejsca w 14 krainach, kraina odnawia się po 15 minutach, kolorowe tabliczki przedmiotów, złomowisko od nowa, teren za ścianami krain, nowa kamera, a w ustawieniach ekipy lista wszystkich bossów i broń próbna.

## Potwory i sale bossów (31.12.2026)
Karol 30.12.2026 ok. 23:45: „żeby potwory miały większe agro, ale różne per potwór” i „Boss roomy żeby się zamykało przejście za graczem” (D-372).
- **Każdy gatunek inaczej czuje kota.** Liczą się trzy rzeczy: z ilu klocków zauważa, na ile trzeba uciec, żeby odpuścił, i jak długo się namyśla.

| Potwór | Zauważa z | Odpuszcza po | Charakter |
|---|---|---|---|
| Szlam | 9 | 15 | prawie ślepy |
| Śpiąca mumia | 9 | 42 | wolno się budzi, ale nie odpuszcza |
| Osiłek | 11 | 26 | tępy i uparty |
| Szczur | 13 | 21 | zwykły przeciwnik |
| Szczur z procą | 17 | 20 | daleko widzi, nie chce mu się biegać |
| Pies stróżujący | 19 | 38 | słyszy z daleka i goni najdłużej na złomowisku |
| Kret spawacz | 10 | 24 | prawie ślepy, bo patrzy w płomień |
| Dron z magnesem | 21 | 25 | widzi z góry, ale szybko odpuszcza |
| Wrona, raptor | 22 | 30–36 | widzą najdalej |

- **Wykrzyknik i głos** pokazują, że potwór właśnie zauważył kota.
- **Przez ścianę nikt nikogo nie zauważy.** W pogoni potwory biegną drogą i omijają rogi; wcześniej wpadały na ściany.
- **Sala bossa zamyka się kratą**, gdy kot wejdzie na sześć kroków. Krata opada po wygranej. Działa we wszystkich dziewięciu salach.
- **We wspólnej grze** spóźniony kot przeciska się między prętami do środka, ale już nie wyjdzie.
- **Gdy wszyscy polegną**, boss wraca spać i leczy połowę ran, więc następna próba jest trochę łatwiejsza. To propozycja agenta.
- **Pokonanego bossa** można potem obejść szerokim łukiem, bez zamykania kraty.

## Trudność pod prawdziwy poziom kota (31.12.2026)
Propozycja agenta. Bot przeszedł całą grę od pustego startu i okazało się, że kot rośnie dużo szybciej niż potwory: na złomowisko wchodzi z ok. 30. poziomem, a krainy były ustawione pod 13.
- **Było:** od złomowiska bot nie tracił prawie nic, a ostatni boss padał w ok. 10 sekund.
- **Jest:** słabszy bot (gorsze rzeczy, co drugi punkt niewydany, bez uników i czarów) pije do 5 mikstur na krainę, bije bossów w 70–160 sekund i nie ginie. Dobrze ubrany bot ma wyraźnie łatwiej.
- **Bez zmian:** pierwszy poziom kanałów, doświadczenie, złoto i łupy.
- **Bossowie, życie w pojedynkę:** pierwsze liczby z nocy są nieaktualne, bo Paweł przebudował większość walk. Don Racco ma teraz 17,5 tys., a Magnus 23 tys.; pozostałe wartości są w kodzie (`Bestie`, `Zlom`, `Muzeum`, `Rex2`).
- Bot to nie człowiek, więc ostatnie słowo ma granie na żywo.

## Tryb próbny dla ekipy studia (31.12.2026)
Pomysł agenta, żeby Karol i Paweł mogli od razu ocenić każdą krainę.
- W ustawieniach jest przycisk „STUDIO TEAM: OPEN ALL LANDS”. Widzą go tylko właściciel i administratorzy grupy studia, zwykły gracz go nie zobaczy.
- Przycisk otwiera wszystkie krainy, daje 38. poziom, komplet dobrego sprzętu i punkty do wydania.
- Od kliknięcia do wyjścia z gry **nic się nie zapisuje**, więc po ponownym wejściu wraca zwykły postęp.

## Złomowisko: druga kraina (propozycja agenta)
Karol 30.12.2026: „możesz od razu próbować zaprojektować nowy biom na przykład”. Kształt krainy to pomysł agenta.
- **Dlaczego złomowisko:** w tym świecie koty walczą mieczami z muzeum wśród ludzkich samochodów. Tu widać, gdzie te samochody kończą.
- **Kiedy się otwiera:** po pokonaniu Króla Szczurów.
- **Mieszkańcy:** szop kradnie złoto i ucieka (dogoniony oddaje podwójnie), wrona spada z nieba na czerwone kółko, opona toczy się na kota, pies skacze, a kontener wypuszcza szopy, dopóki się go nie zniszczy.
- **Brutus:** skacze, szczeka falami i zrzuca złom z dźwigu. Z każdą fazą walki robi to częściej.
- **Rozmiar:** trzy poziomy. Drugi i trzeci doszły 31.12.2026, bo Karol prosił o więcej map, potworów i ciekawych bossów.
- **Nowi mieszkańcy:** nakręcana puszka podbiega i wybucha, także wśród swoich. Dron z magnesem przyciąga kota wiązką. Kret spawacz zamiata płomieniem.
- **Prasy:** uderzają co pięć sekund, jedna po drugiej. Ranią kota i miażdżą potwory, więc można je tam zwabić.
- **Don Racco:** chowa się w jednym z trzech kubłów i miesza je na oczach gracza. Dobry kubeł go oszałamia, w złym jest bomba.
- **Magnus:** przyciąga kota pod magnes i wali nim w ziemię, ściąga złom z całego placu, zrzuca auta. Gdy wpadnie na ścianę, stoi oszołomiony.

## Muzeum nocą: trzecia kraina (propozycja agenta)
Karol 30.12.2026: „Spróbuj stworzyć jakąś następną mapę. Wiele więcej mobów, wiele więcej bossów (…) jakieś takie małe cutscenki”.
- **Dlaczego muzeum:** stamtąd koty mają miecze, więc widać, skąd się wzięły.
- **Co jest w środku:** trzy sale, dwanaście nowych stworów i trzech bossów. Każda sala ma własne tło i grupy przeciwników.
- **Scenki:** wszyscy siedmiu bossów ma teraz wejście z podpisem i osobny moment końca walki.

## Granie razem: od jednego do czterech kotów
Karol 30.12.2026: „Wspólne granie na 2-4 osoby oczywiście będzie musiało być włączone (…) musi też być solo gaming (…) im więcej graczy, tym trudniejsze są moby” (D-370).
- **Jak się spotkać:** kto wejdzie do tej samej krainy, ten gra razem. Mapa i lista pod złotem pokazują, gdzie są pozostali.
- **Trudność:** za każdego kolejnego kota potwory mają o 75% więcej życia, bossowie o 110%, ciosy są mocniejsze o 15%, a zwykłych potworów jest o ok. 30% więcej. Liczby dobrałem na botach.
- **Łup i doświadczenie:** każdy ma swoje, nikt nikomu nic nie zabiera.
- **Kto jest kim:** mój kot jest zawsze rudy, a towarzysze dostają białe, szare i czarne futerko oraz własny kolor imienia.
- **W pojedynkę:** w ustawieniach jest „Play together: ON / SOLO”. Lekcja na dachu jest zawsze w pojedynkę.
- **Jak to działa:** potwory liczy komputer jednego z graczy. Gdy wyjdzie albo zamilknie, przejmuje je następny. Serwer tylko przekazuje wiadomości i pilnuje, co kto może wysłać.

## Ulepszanie: dwa rodzaje włóczki
- **Zwykła włóczka** podnosi rzadkość i daje losowe ulepszenie. Tak było u Pawła i tak zostaje.
- **Włóczka stylu** też podnosi rzadkość, ale z góry wiadomo, co da. Jest ich sześć: Ember (ogień), Frost (zimno), Storm (błyskawica), Lucky (szczęście), Swift (szybkość) i Iron (obrażenia albo pancerz).
- **Dwa ograniczenia:** najwyżej dwie włóczki stylu na przedmiot, a z potworów wypadają kilka razy rzadziej niż niebieska.
- **Dlaczego limit:** bez niego gracz odkładałby same pewne włóczki i losowe przestałyby cokolwiek znaczyć. Z limitem dwa miejsca się planuje, a trzy zostają na szczęście.

## Zmiany z 30.12.2026
- **Ekran:** na komputerze widać więcej mapy, a ikony są mniejsze. Telefon ma osobny układ przycisków.
- **Szybkość ataku** jest podstawową cechą każdej broni: sztylet bije szybko i lekko, młot wolno i mocno.
- **Sprzedawanie:** ok. 20% ceny ze sklepu, zaznaczanie całej rzadkości jednym kliknięciem, cofnięcie pomyłki.
- **Drzewko:** po najechaniu widać krótką scenkę, co robi dane pole. Strzałka „GOOD PICK” podpowiada, dokąd iść.
- **Zapis postępu** z ochroną przed graniem na dwóch serwerach naraz.
- **Strona gry:** nowa ikona, okładka i cztery miniatury, złożone z modeli z gry.

## Poprawki po graniu Karola (30.12.2026, wieczór)
- **Mapa:** pokoje zapalają się w całości, granice mają murki i gruz, przejścia są szersze, a beczki i skrzynie stoją pod ścianami i da się je rozbić.
- **Start:** mniej przedmiotów i włóczek, lekcja nie blokuje się na złej broni, Grandpa Mog zrobiony od nowa.
- **Czytelność:** nowe pismo, podpowiedzi do statystyk (np. czym jest DODGE), mapka nie wchodzi pod ekwipunek, nowy ekran startowy, menu ustawień z głośnością i powrotem do zaułka.
- **Świat:** większe i trudniejsze kanały, mocniejsi bossowie, osobna muzyka w każdej krainie, animacja taksówki i skoku do włazu, filmiki umiejętności zrobione od nowa.

## Co zmierzono
| Pomiar | Wynik |
|---|---|
| Czas jednej klatki w kanałach na komputerze Karola | 3,6 ms |
| Dodatkowa pamięć | ok. 90 MB |
| Gnaw, bot na 7. poziomie, startowy miecz, bez uników | 27 s, 2 mikstury |
| Big Gloop, bot na 14. poziomie | 39 s, bez mikstur |
| The Rat King, bot na 20. poziomie | 47 s, 4 mikstury |
| Brutus, bot na 14. poziomie, startowy miecz, punkty w drzewku, bez umiejętności | po 100 s zostało mu 41% życia; 7 mikstur, bez śmierci |
| Złomowisko w Studio na komputerze Karola | 60 klatek na sekundę |
| Walka z Bonezillą w Studio, jeden gracz | 8–10 ms na klatkę |
| Cztery koty naraz w dużej walce, próba poza grą | ok. 19 ms na klatkę u każdego |
| Kanały, bot na 1. poziomie, 150 s: ile potworów goni naraz | 2 przed zmianą zasięgu, 5 po zmianie; obrażeń o 14% więcej, bez śmierci |
| Złomowisko, minuta gry jednego i czterech botów | podobne obrażenia na kota (763 i średnio 683), ale czwórka czyści teren wolniej |
| Dane wysyłane przez gracza, który liczy potwory, przy czterech kotach | ok. 2,5 KB na sekundę |

Czasy Gnawa, Big Gloopa i Króla Szczurów pochodzą sprzed wzmocnienia bossów z wieczora 30.12.

Zestaw testów gry (18 prób, komputer i układ telefonu) przeszedł bez błędów po wieczornych poprawkach; po dodaniu złomowiska powtórzono 14 z nich, też bez błędów.

## Czego jeszcze nie wiadomo
- **Granie razem z prawdziwymi ludźmi.** Próby zrobiły boty i dwa klienty na jednym komputerze.
- **Prawdziwy telefon.** Gra rysuje każdy piksel sama, więc na słabym telefonie może być wolna. Sprawdzony jest tylko układ ekranu.
- **Zapis na serwerze Robloxa.** Testy przeszły na udawanym magazynie. Trzeba wejść do gry, coś zdobyć, wyjść i wrócić.
- **Oszukiwanie.** Walka i łup liczą się na urządzeniu gracza. Przed handlem albo rankingiem trzeba to przenieść na serwer.
- **Czy to bawi człowieka.** Trudność ustawiono na bocie.

## Ryzyko
- **Wierne POE już stoi puste:** „Path Of Pixels” miało 29.12 ok. 220 graczy przy 97% dobrych ocen ([[Kocie zaklęcia]]). Musi nas odróżniać coś więcej niż koty.
- **Drzewko ma 378 pól**, a kot kończy kanały z ok. 20 punktami. Dokładanie pól ma sens dopiero po drugiej krainie.

## Co dalej (💡 propozycja agenta, 31.12.2026, odpowiedź na pytanie Karola)
W kolejności, którą poleca agent:
1. **Zagrać we dwóch, jedna osoba na telefonie (ludzie, ok. 15 minut).** Boty nie powiedzą, czy gra bawi, czy telefon daje radę i czy postęp się zapisuje.
2. **Pierwsze 10 minut.** Tu nowy gracz zdecyduje, czy zostaje. Skrócić lekcję, dać pierwszy dobry przedmiot przed pierwszym bossem i zmierzyć, na którym kroku ludzie odpadają (zapis kroków lekcji już działa).
3. **Coś do roboty po ostatnim bossie.** Powtarzanie krain z losowym utrudnieniem i lepszym łupem, jak mapy w Path of Exile. Las Pawła już losuje układ, więc podstawa jest gotowa. W CatCraftii jeden gracz przeszedł całość w najwyżej cztery dni.
4. **Zarabianie, przed otwarciem gry.** Dziś w grze nie ma żadnych płatności. Najbezpieczniejsze są wygląd kota i dodatkowe miejsce w skrytce, bez kupowania siły. To decyzja Karola i Pawła.
5. **Walka i łup liczone na serwerze.** Konieczne dopiero przed handlem i rankingami.

**Czego agent teraz by nie robił:** kolejnych krain. Czternaście map działa, a pięć pustynnych Pawła czeka na dokończenie.

## Pomysły na dalej (💡 propozycje agenta)
1. ~~Kanały we dwoje do czterech.~~ Zrobione 30.12.2026.
2. **Włóczka widoczna na broni:** owinięta rękojeść w kolorze ognia albo lodu. Inni od razu widzą, co masz.
3. **Kot z kanałów wraca z trofeum:** korona Króla Szczurów stoi potem w zaułku.
4. **Powtarzanie kanałów z utrudnieniem**, na przykład „szczury wybuchają, ale łupu jest dwa razy więcej”.

## Zobacz też
- [[Kocie zaklęcia]] — wcześniejszy pomysł na grę w tym stylu, składanie zaklęć z klejnotów
- [[Coś w stylu POE]]
