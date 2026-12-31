---
status: propozycja
tags: [marketing, film, blender, serial, know-how, pipeline]
źródło: "Praca nad odcinkiem 1 serialu „The Gate Took My Dad” (24.12.2026); wygląd: Karol 24.12 — „Wolne jednak żeby szara graficzna nie była taka sama jak w grze. Musi być bardziej filowa, a animacje filowe i profesjonalne”; zapisywanie metody po każdym filmie: Karol 21.12"
---
# Filmy w Blenderze — jak je robimy

> [!info] W skrócie
> Zapis metody, którą powstał odcinek 1 serialu: te same koty co w grze, ale z futrem, ruchomą twarzą i światłem jak w kinie. Wszystko jest kodem w `swiat/serial_film/`, więc następny odcinek korzysta z gotowych aktorów, planów i narzędzi. Dla filmów, które mają pokazać prawdziwą grę, zostaje [[Filmy z Roblox Studio — jak je robimy]].

## Którą drogą robić film
| | Blender | Roblox Studio | Generator (Higgsfield) |
|---|---|---|---|
| Kiedy | serial, historia, emocje, twarz z bliska | zapowiedź gry, walka, ekwipunek, strona gry | szybka rolka, której nie zrobimy sami |
| Wygląd | filmowy, inny niż w grze | dokładnie nasza gra | ładny, ale losowy |
| Poprawka | dowolny szczegół, te same klatki | dowolny szczegół | nowe losowanie za kredyty |
| Koszt obrazu | 0 kredytów, 2–3 godziny karty | 0 kredytów | ok. 4 kredyty za sekundę |

## Kolejność, która się sprawdziła
1. **Dźwięk pierwszy.** Lektor, efekty i muzyka powstają przed obrazem. Chwile zdarzeń (`czasy1.py`) czyta dźwięk, obraz i napisy, więc pukanie, trzask i „Daddy?” trafiają co do klatki.
2. **Plansze postaci** w docelowym świetle, zanim ruszy pierwsze ujęcie.
3. **Klatki próbne** wszystkich ujęć (kilka sekund na ujęcie). Tu wychodzą złe kierunki patrzenia, zasłonięte twarze i za ciasne kadry.
4. **Podgląd ruchu całego filmu** w malutkiej rozdzielczości (ok. 6 minut), złożony z dźwiękiem i napisami. Tu wychodzi to, czego nie widać na pojedynczych klatkach.
5. **Pełny render**, a po nim `kontrola1.py`: brakujące i czarne klatki, skoki jasności, plansza każdego ujęcia do obejrzenia.
6. **Montaż:** kolor, poświata, napisy, tabliczki.

## Co robi wygląd „jak z kina”
- **Jedno ciepłe źródło na chłodnym tle.** Świeca, latarnia albo kominek kontra niebieska noc; za bramą turkus.
- **Światło z tyłu** rysuje futro i odcina postać od tła. Bez niego kot jest płaski i czerwony.
- **Małe światło okrągłe** daje w oku jeden żywy odblask.
- **Ruch z opóźnieniem:** szalik, ogon i uszy na sprężynach doganiają ciało; do tego mruganie i drobne ruchy gałek.
- **Płytka ostrość i powolny najazd.** Ostrość przechodzi tam, gdzie ma patrzeć widz (tort → oczy w ciemności).
- **Obróbka na końcu:** poświata, chłodne cienie, ciepłe światła, winieta, ziarno. Napisy kładziemy po obróbce.

## Haki, które warto powtarzać
- Tytuł-pytanie na ekranie od pierwszej klatki.
- Upływ lat w jednym ujęciu: licznik, rosnąca postać, zapałka na każdy rok.
- Rytm powtórzony przez coś niewidocznego: babcia puka trzy razy, a potem odpukuje „ktoś”.
- Cisza przed najważniejszym słowem.
- Znak rozpoznawczy na łapie zamiast twarzy: widz sam składa zagadkę.
- Usterka z gry (tabliczka LV. 99), po której piszą komentarze.

## Błędy tego odcinka i co z nich wynika
| Co się stało | Zasada |
|---|---|
| efekty dźwiękowe z drogiego modelu kosztowały 48 kredytów | nowe efekty tańszym modelem (0,1 kredytu), najpierw szukać w bibliotece `efekty/s1e1` |
| kot w łóżku bez uszu, a łapki jak kikuty | przy leżącej postaci osobno sprawdzić uszy, dłonie i zagłówek |
| pukająca łapa zasłonięta pyskiem | gest, który niesie historię, musi mieć czystą sylwetkę: łapa bliżej kamery i poniżej pyska |
| pierwsze klatki czarne | kamera weszła w belkę pod sufitem; po każdej zmianie kamery sprawdzić pierwszą i ostatnią klatkę |
| kropla przy obiektywie zasłoniła jedną klatkę | nic nie rysujemy bliżej niż metr od kamery |
| talerz sam zjeżdżał na bruk (Karol 24.12: „zbugowana i niedopracowana”) | rekwizyt rusza się tylko wtedy, gdy trzyma go łapa widoczna w kadrze; ruch prowadzi całe ciało, a nie sama dłoń |
| ogon przechodził przez zamknięte wrota, okulary przez deskę, kot siedział w beczce | wykrywacz `kolizje1.py` na każdym ujęciu przed renderem; po odsunięciu postaci sprawdzić, czy łapa nadal sięga celu |
| białe światło na pyszczku przy świecy | płomień ma być jasny, a światło z niego słabe |
| deszcz zagłuszał pierwsze zdanie | pod lektorem deszcz i grzmoty cichną; mierzymy odstęp głosu od tła |

## Obraz: lekcje z odcinka 2
| Co się stało | Zasada |
|---|---|
| dwie postacie jedna za drugą: broń w głowie, kamera musiała patrzeć z boku | rozmowę dwóch postaci ustawiać równolegle do bramy, z kamerą na wprost; obie twarze w trzech czwartych |
| podniesiona broń wchodziła w głowę | koty mają szerokie głowy: łapa z bronią obok głowy dopiero ponad metr od osi ciała albo wystawiona przed siebie (gotowe pozy `BRON_G`, `BRON_P`, `BRON_D` w `odcinek2.py`) |
| w świecącym slimie widać było białą kulę | lampa wewnątrz przezroczystego ciała ma być niewidoczna także dla promieni przechodzących (`visible_transmission`) |
| przy zgiętym łokciu futro babci przebijało przez rękaw | pod ubraniem nie ma włosa, a kończyna jest szczuplejsza; łokieć obejrzeć z bliska |
| duże kłęby dymu wyszły czarne | dym tylko drobny; zamiast kłębów lecące drobiny kurzu |
| światło na postaci zostawiało plamę we mgle | światło obrysowe przypisane tylko do postaci (`light_linking`) |
| w szparach przy łuku bramy prześwitywało niebo | za wrotami w planie ogólnym stoi czarna plansza |
| uśmiech był sztywnym łukiem na pyszczku: przy mówieniu buzia stała, a gwoździe babci wisiały na nim jak koraliki (Karol, 24.12) | buzia to jedna całość: wargi, wnętrze, język i kiełki. Uśmiech i mówienie działają naraz (`usmiech` w `rekwizyty2.py`, poza: `p["usmiech"]`, `p["usta"]`). Rekwizyt trzymany w ustach siedzi w kąciku, a postać mówi drugą stroną |
| słowo z „D” na początku było nieczytelne z ruchu ust | przed spółgłoską zwartą (D, B, P, M) usta się domykają, na samogłosce otwierają szeroko, po słowie wracają do uśmiechu |
| postać opuściła broń, a w następnym ujęciu znów ją trzymała w górze | obok siebie postawić ostatnią klatkę ujęcia i pierwszą następnego |

- **Klatki próbne w 0,7 sekundy:** 405×720 i 16 próbek. Całe 18 ujęć po kilka klatek to 3 minuty, więc kadry poprawia się rundami po kilkanaście naraz.
- **Podgląd ruchu całości** (270×480, 6 próbek) trwa 8–10 minut; wykrywacz przenikania dla wszystkich ujęć ok. 2 minut na procesorze.
- **Fałszywe alarmy wykrywacza:** otwarta skorupa (namiot, chusta, rant talerza) i łapa zaciśnięta na uchwycie. Każdy inny wynik trzeba obejrzeć.

## Szybki render i składanie: lekcje z odcinka 2
- **13 próbek zamiast 48 skraca klatkę z 8,9 do 2,7 sekundy.** Futro, kamień i oczy wyglądają tak samo. Różnicę widać tylko wewnątrz przezroczystych ciał: bąbelki w slimie się rozmywają. Zbliżenia slime'a renderować na 40 próbkach, resztę na 16–20.
- **Film składa się w trakcie renderu:** każde gotowe ujęcie od razu dostaje kolor, dźwięk i napisy (`montaz2.py --od … --do …`), a `sklej.sh` łączy kawałki klatka w klatkę. Cały film był gotowy półtorej minuty po ostatniej klatce.
- **Tablica wszystkich podpisów** przed sklejeniem: po jednej klatce z każdego podpisu. Podpisy w trzech miejscach zasłaniały oczy albo pysk, choć w planie wyglądały dobrze.
- **Tytuł okładki w środkowych 3:4 kadru**, bo tak przycina siatka profilu na Instagramie. Kadr przesuwa opcja `--dol` w `okladka2_kadr.py`.
- **Po przerwaniu zadania w Windows Blender działa dalej** i zajmuje kartę. Trzeba zatrzymać go osobno, po wierszu poleceń.
- **Dwa pliki:** wersja do wgrania ok. 70 MB i lekka na telefon ok. 25 MB. Oryginał w pełnej jakości zostaje poza repozytorium.

## Przygotowanie bez karty: lekcje z odcinka 3 (25.12.2026)
- **Zajęta karta nie zatrzymuje pracy.** Na samym procesorze (`BC_PROCESOR=1`, najniższy priorytet, dwa Blendery naraz) da się sprawdzić cały odcinek: przenikanie brył (10–70 s na ujęcie), małe klatki 216×384 (ok. 1 min na ujęcie) i podpisy na tych klatkach. Na kartę czeka tylko właściwy render.
- **Wykrywacz mówi teraz, co widać.** Przy każdej parze podaje, w ilu klatkach miejsce jest w kadrze i nie jest zasłonięte (`widać n/m`). Najpierw poprawiać widoczne. Z `--gdzie` podaje też punkt w scenie.
- **Bryła „wywinięta na lewą stronę”** (spódnica, chusta z profilu podanego z góry na dół) dawała fałszywe alarmy i ukrywała prawdziwe. Wykrywacz rozpoznaje ją po znaku objętości.
- **Łapa, która nie sięga, staje w pół drogi.** W ujęciu 2 miała zakryć Blocky'emu buzię, a zakryła oko. Zanim poprawi się punkt celu, sprawdzić zasięg: skręcić tułów barkiem do przodu i podsunąć postać.
- **W zbliżeniu policzyć położenie oczu w kadrze** na początku, w środku i na końcu ujęcia. Głowa rusza się, a jedno oko potrafi wyjść za krawędź tylko na sekundę.
- **Zero włosów na małej bryle wyłącza cały Blender bez komunikatu.** `film.py` pomija teraz taką bryłę.
- **Szarpnięcia wyłapuje test, nie oko.** `skoki1.py` porównuje ruch każdej części w jednej klatce z klatkami obok. Znalazł szalik, który przeskakiwał w 32. klatce pierwszego ujęcia, i łapę, która zasłaniała buzię w dwie klatki. Uderzenia i kłapnięcia też wypisuje, więc wynik trzeba przeczytać, a nie poprawiać wszystko.
- **Dwa ruchy łączyć wagą, nie warunkiem.** „Do tej chwili jedna krzywa, potem druga” daje skok. Płynne przejście z wagą od 0 do 1 daje jeden ruch.
- **Hak ma być widoczny, nie tylko zapisany w scenariuszu.** Blocky wiszący na szaliku był w pierwszym ujęciu cały schowany za głową kota. Teraz fruwa nad uchem jak latawiec. Przy każdym ujęciu zapytać: co tu jest żartem i czy widać to na miniaturze pierwszej klatki.
- **Pyłki i świetliki tylko za aktorem.** Jasna kropka między oczami wygląda jak trzecie oko i psuje najbardziej wzruszające ujęcie.
- **Kierunek patrzenia sprawdzić na klatce.** Gdy kamera stoi po drugiej stronie, znak kąta się odwraca: Blocky w dwóch ujęciach odwracał się od kota zamiast do niego.
- **Twarze i napisy liczy `oczy1.py`:** oko ucięte krawędzią kadru, zasłonięte bronią albo łapą, pyszczek pod napisem.
- **Jasność porównywać z poprzednim odcinkiem,** na klatkach po obróbce koloru (średnia i mediana środka kadru). Za ciemne ujęcia rozjaśniać światłem w scenie, a nie korekcją.
- **Koniec pracy też przećwiczyć na sucho.** Skrypt, który skleja film, puścić na ośmiu małych sztucznych kawałkach, zanim powstanie obraz. Próba wykryła, że trzy złącza powtarzałyby klatkę i pod koniec filmu obraz spóźniałby się o 0,125 s. `kontrola1.py --film` sprawdza to teraz na gotowym pliku.
- **Cały film w małych klatkach z dźwiękiem, zanim ruszy karta.** Co trzecia klatka na dwóch rdzeniach, ok. godziny na odcinek. Znalazł osiem błędów, których nie zgłosiły testy: druty babci kończyły się dokładnie na jej źrenicach, Blocky uciekał z kadru, Strażnik nie miał miejsca na czoło. Ten sam szkic Karol dostaje do oceny przed właściwym renderem.
- **Cienka deska oszukuje wykrywacz.** Głębokość przenikania nigdy nie przekracza połowy grubości deski, więc „kot przeleciał przez wrota” wyglądał jak drobne otarcie. `kolizje1.py` ma teraz osobny wiersz `NA WYLOT`: część ciała jest po obu stronach deski naraz.
- **Minę oglądać osobno, na większych klatkach.** W szarży na Strażnika kot wyglądał na sennego, choć ruch i kadr były dobre. Zacięta mina to obie powieki po trochu i mocny skos brwi, nie sama opuszczona górna powieka.
- **Przelot przez dziurę planować jak nurkowanie:** głowa w osi ciała, uszy i ogon po sobie, prosto aż przejdą stopy. Ogon podnosi się ostatni, a listek na głowie slime'a kładzie się na czas przejścia.
- **Zbroja z gry na filmowym kocie:** `swiat/serial_film/zbroja.py` bierze kształt i kolory siatek 1:1 z gry, daje im filmowe materiały i wycina futro pod blachą, więc nic nie przebija. Sprawdzone 25.12 na zestawach Wojownika przy wstrzymanym zwiastunie „One Hit”; przyda się w odcinkach, w których kot dostaje zbroję.

## Rozmowy i wstawki: lekcje z odcinka 4 (27.12.2026)
- **Najpierw rozstaw głów, potem gra.** Środki głów dwóch rozmawiających postaci: suma połówek szerokości i jeszcze 0,25. Głowa obrócona ku drugiej osobie wysuwa pyszczek o ok. 0,2, więc para, która stojąc mieści się obok siebie, przy pierwszym spojrzeniu wchodzi w siebie. Pięć ujęć trzeba było rozsuwać po fakcie.
- **Rozmowę kręcić znad ramienia, trzecią postać posadzić w prześwicie.** Troje obok siebie zasłania się nawzajem, a widz nie wie, na kogo patrzeć.
- **Rekwizyt nisko, gdy postać mówi.** Czubki drutów babci celowały w oczy. `dzierga(..., nisko=1)` trzyma robótkę na wysokości pasa, a w ujęciach, w których nic nie robi, `schowaj()` ją usuwa.
- **Złoto świeci tym, co się w nim odbija.** Medal „LV. 99” był ciemny mimo mocnej lampy. Pomogła duża jasna powierzchnia, niewidoczna dla kamery, ustawiona tam, gdzie trafia odbicie. Na wstawce schować też głowę postaci: zasłaniała światło, choć nie było jej w kadrze.
- **Kierunku ruchu nie liczyć ze znaku prędkości.** Gdy prędkość przechodzi przez zero, znak skacze i babcia obracała się o 180° w jednej klatce. Kierunek brać z miejsca na łuku.
- **Łokieć w dół, nie w stronę sąsiada** (`biegunP`). Rękaw babci przechodził przez głowę wnuka, choć jej łapa była dokładnie tam, gdzie trzeba.
- **Liczby nie mówią, kto na kogo patrzy.** Kontrola brył przeszła, a Crycket po „The MILKMAN?!” odwracał się od babci zamiast do niej. Po każdej poprawce kątów obejrzeć jedną klatkę.
- **Liczyć od razu w pełnej rozdzielczości.** Zmierzone 26.12: 1080×1920 przy 24 próbkach ok. 5,9 s na klatkę, 810×1440 przy 40 próbkach ok. 5,5 s. Czas ten sam, a futro bez powiększania wyraźnie ostrzejsze.
- **Karta dzielona między sesje:** `swiat/serial_film/kolejka.py` liczy brakujące klatki po 30 (ok. 4 minuty), między partiami robi krótką przerwę i czeka, gdy istnieje plik `.STOP` albo `%TEMP%\studio_play.flag` (próba Play w Studio; najwyżej 6 minut od ostatniego zapisu tego pliku, dłuższa próba dotyka go co parę minut). Flagę stawia się tylko do prób ze zrzutami albo pomiarem płynności: raz w godzinę render stał na niej 29 minut. Trzy inne sesje wchodziły między partie i nikt nie czekał godzinami.
- **Komentarz tylko na końcu całego wywołania.** Wstawiony w środek wiersza z argumentami ucina resztę argumentów, a skrypt i tak rusza, tylko z innym obrazem.
- **Futro czesać płynnie, nigdy skokiem.** Kierunek włosów na twarzy zmieniał się na jednej wysokości o 180°, więc w zbliżeniu babci między oczami był łysy przedziałek. Kierunek przechodzi teraz stopniowo od nosa do czoła (`np.interp`, nie `np.where`), a włosy brwi skracają się ku środkowi, żeby końce nie robiły gwiazdki. Zbliżenie twarzy sprawdzić w pełnej rozdzielczości przed pełnym renderem.
- **Mocne światło w kolorze wypala się na biało.** Fioletowe oko w dziurze bramy wyszło białe. Kolor wraca w montażu (`fiolet()` w `montaz4.py`): im jaśniejszy piksel, tym mocniej wraca barwa. Bez ponownego liczenia klatek.
- **Ciemne ujęcie oceniać w wielkości telefonu.** Brama nocą wyglądała dobrze na dużym ekranie, a na małym była czarna. Rozjaśnia się korektą w montażu, nie światłem w scenie.
- **Tabliczki z nazwą i poziomem nad głową, nie na wysokości oczu.** Oczy wilków to żart ujęcia, a napis je zasłaniał.
- **Miganie mierzyć przed oddaniem:** `tools/marketing/reklama_gra/blyski.py <film>` liczy błyski na sekundę według zasady telewizyjnej (najwyżej trzy).
- **Ślad z innego odcinka może wyglądać jak błąd.** Zaschnięty krem na rękawie babci (trop z odcinka 2) w zbliżeniu odcinka 4 wyglądał jak odblask. Zniknął bez liczenia od nowa: `zamaluj.py` bierze położenie z Blendera i wypełnia je tkaniną dookoła (182 klatki w półtorej minuty). Tylko duże zbliżenie policzone jeszcze raz.

## Scenariusze: lekcje z pisania całego sezonu (25.12.2026)
- **Czas liczy skrypt.** Liczba słów podzielona przez zmierzone tempo głosu plus pauzy: narrator 2,75 słowa na sekundę, Crycket 2,6, babcia i tata 2,3, Blocky 2,0, Strażnik 1,8. Kwestia, która nie mieści się w ujęciu, wychodzi od razu, a nie dopiero przy nagraniu.
- **Przy każdym odcinku tabela „pytania widza”.** Brak odpowiedzi oznacza dziurę w fabule.
- **Recenzent, który czyta jak widz.** Osobny agent znalazł 18 miejsc, w tym jedno, które burzyło cały sezon (czarnoksiężnik stał przy kołysce, więc musiałby wiedzieć o synu). Trwało to 33 minuty i ok. 250 tys. tokenów.
- **Po poprawkach przeczytać całość jeszcze raz:** zamiana kolejności ujęć psuje numery w opisach, a poprawka recenzenta też może mieć błąd (w odcinku 3 gasły muchomory, nie świetliki).
- **Do oceny człowiek dostaje PDF pod telefon:** skrót na pierwszej stronie, decyzja na drugiej, kwestie w kolorach postaci.
- **Tani wygląd wspomnień i rysunków:** `swiat/serial_film/tusz.py` zamienia nasze własne klatki w rysunki tuszem, ok. 1 s na rysunek, bez karty.

## Miecz, olbrzym i kroki: lekcje z odcinka 5 (28.12.2026, przed renderem)
- **Długi rekwizyt mierzyć względem głowy, nie łapy.** Miecz trzymany pionowo przy piersi wchodził w głowę i było widać sam czubek. Działa pionowo przed twarzą, z okiem po każdej stronie ostrza, a potem w bok.
- **Płaz ostrza liczyć z tego samego kąta co jego kierunek.** Płynne przejście między dwoma stałymi wektorami przeszło przez kierunek ostrza i miecz obrócił się o 180° w jednej klatce.
- **Klucze tylko po kolei w czasie.** Dwa zamienione miejscami dały szarpnięcie buzi. Wypisuje je `swiat/serial_film/porzadek1.py`, bez renderu.
- **Po zmianie pozy zmierzyć na nowo to, na czym ktoś stoi.** Leżący Strażnik zszedł o 0,3 niżej, a kot został w powietrzu nad jego piersią.
- **Olbrzym odchodzi krokami.** Stopa stoi, dopóki nie przyjdzie jej kolej, a dudnienie w dźwięku wypada w tych samych chwilach (`STAPNIECIA` w `czasy5.py`).
- **Pad albo kucnięcie: co najmniej sześć klatek.** Trzy wyglądają jak przeskok.
- **Duże światło blisko twarzy odbija się w oczach jak plama i zakrywa źrenicę.** Kot patrzy wtedy jak nieżywy. Takie światło nie działa na gałki (`bez_oczu`), a mały błysk przy źrenicy daje osobne światło tylko dla oczu (`blik_oczu`, obie funkcje w `odcinek5.py`).
- **Trawa musi sięgać pod sam obiektyw.** Przy kamerze nisko nad ziemią brzeg trawnika było widać na dole kadru jako ciemny pas.
- **Sześć osobnych klatek nie pokaże ruchu.** Obrót miecza wyszedł na jaw dopiero na ośmiu klatkach pod rząd. Przed renderem zawsze mały podgląd całości w ruchu.
- **Dym (`G.dym`) stoi w miejscu, nie idzie za rekwizytem.** Miecz odjechał w bok, a dym dalej unosił się tam, gdzie przed chwilą był, czyli z czubka głowy kota. Dym tylko przy rzeczach, które się nie ruszają.
- **Dwie siatki podłoża przenikają się pod trawą.** Mech ma rzadszą siatkę niż trawnik i wystaje spod niego kanciastymi, ciemnymi plamami. Z niskiej kamery wyglądają jak ziemia między źdźbłami, z góry jak dziury. Gdy kamera patrzy w dół: `O3.las3(…, zaglab=0.05)`.
- **Pierwsze gotowe klatki obejrzeć w dużym powiększeniu,** osobno górę i dół kadru. Dymu i plam nie było widać na podglądzie 270 × 480, wyszły dopiero w pełnej jakości.
- **Gdy postać mówi, widać jej usta.** Przy spuszczonej głowie zasłania je futro, a kowalowi zasłaniała je broda. Na czas kwestii głowa idzie w górę (`glowa` od ok. −6 wzwyż), postać dostaje prawdziwą buzię (`K2.usmiech(postać)`: wargi, język, kły), a broda nie rośnie przed wargami (maska w `futro`). Sprawdzać na klatce ze środka sylaby.
- **Puenta w kamerę.** „It's a plank.” zrobiło się śmieszne, gdy kot najpierw podniósł oczy prosto w obiektyw i dopiero wtedy powiedział zdanie.
- **Nie mieszać podglądu z gotowym obrazem.** Wersja do odsłuchu miała część ujęć z małego podglądu, a część gotowych. Karol od razu zauważył, że „niektóre klatki tracą jakość”, a przy ujęciu, które psuło się w połowie, nie dało się tego przypisać podglądowi. Do odsłuchu: albo cały film z podglądu z napisem „PODGLĄD” w rogu, albo tylko gotowe fragmenty.
- **Ostrość mierzyć, nie oceniać z kilku klatek.** `swiat/serial_film/ostrosc1.py` porównuje każdą klatkę z sąsiednimi, a gotowy film z jego klatkami PNG. Znajduje klatkę podglądową, rozmycie z szarpnięcia i szczegóły zjedzone przez kompresję.
- **Głowa unosi się raz na zdanie, nie przy każdej sylabie.** Skinienie o 4° na sylabę dawało w zbliżeniu babci skok o prawie 3° w jednej klatce, więc co kilka klatek twarz była rozmazana. Funkcja `zdanie` w `odcinek5.py` podnosi głowę płynnie na całą kwestię, a sylaby rusza tylko szczęka.
- **Kolorowe światło zjada kolor rekwizytu.** Czerwona włóczka w turkusowym lesie wyszła szara i w drobne prążki, jak wąż od odkurzacza. Pomógł osobny materiał (mniej meszku, lekkie świecenie w tym samym kolorze) i skręt liczony z długości nitki, ok. 15 na metr. Najważniejszy rekwizyt odcinka obejrzeć z bliska w każdym świetle, w którym się pojawia.

## Skala i zoom z kosmosu: lekcje z filmu o dwóch Ziemiach (28.12.2026)
- **Duże ma być naprawdę duże.** Pierwsza wersja miała planety jak z „Małego Księcia”, niewiele większe od kota. Karol: „Nie może być ten kot taki wielki. Zrobimy zooma do planety”. Teraz planeta jest ponad sto razy większa od kota, a między nimi stoi pośrednia skala: domek, drzewa, wioska.
- **Zoom w jednym ujęciu, wykładniczo.** Odległość kamery maleje o ten sam procent w każdej chwili (`lot` w `odcinekk2.py`), a cel przesuwa się razem z nią. Przy stałej prędkości początek stoi w miejscu, a koniec jest nie do obejrzenia.
- **Planeta z trzech poziomów szczegółów:** kratka klocków z daleka, wzgórze z drzewami w połowie drogi, trawa z włosów tylko na podwórku. Mgła na brzegu znika, gdy kamera się zbliża.
- **Druga planeta to ten sam model do góry nogami.** Wszystko, co na niej stoi, liczy się w jej własnym układzie (`do_tamtej`), więc kot na górze chodzi i trzyma rzeczy tak samo jak ten na dole.
- **Wysokie domki zderzają się przed kotami.** Drugi świat stoi trochę z boku, żeby domki się minęły, a spotkanie nosów wypada na brzegach obu podwórek.
- **Miejsca styku mierzyć, nie zgadywać.** Krótki skrypt podaje położenie obu nosów w wybranych klatkach. Trzy poprawki o kilka centymetrów i „nos w nos” naprawdę się styka.
- **Jasny film ma własną obróbkę koloru.** Poświata z serialu była liczona dla ciemnych scen i wypalała planety oraz ściany domku na biało. W `montazk2.py` świecą tylko miejsca naprawdę białe.
- **Napis nad twarzą planować w kadrze, nie w montażu.** Gdy kociak patrzył w górę, napis trafiał prosto w oczy. Pomógł szerszy kadr: mały kot pod wielkimi drzwiami i wolne miejsce nad nim.
- **Rekwizyt w łapie nie może ani przenikać, ani wisieć obok.** Wykrywacz pokazuje tylko to pierwsze. Po odsunięciu butelki o całą szerokość łapy wynik był czysty, a butelka wyglądała, jakby unosiła się w powietrzu. Działa łapa z boku i trochę z tyłu, z lekkim stykiem (do 0,15) i łokciem w dół.
- **Początek zoomu to miejsce, w którym spotykają się dwa ruchy.** Nasze podwórko jechało razem z kamerą także po starcie zoomu, więc obraz ruszał, stawał i ruszał drugi raz. Teraz podwórko płynnie wyhamowuje i zostaje w tyle (`zegar` w ujęciu 3).

## Film pod trend: lekcje z „They waved back” (28.12.2026)
- **Najpierw źródło, potem scenariusz.** Karol: „dalej nie znasz zakończenia Doomsday oraz nie przepatrzyłeś jak podobnie ludzie to robią”. Dwie wersje historii poszły do kosza, bo powstały z samej nazwy trendu. Kolejność na przyszłość: streszczenie filmu, z którego trend pochodzi, potem kilka najpopularniejszych wersji innych twórców obejrzanych klatka po klatce, dopiero wtedy własny pomysł.
- **Pierwsza klatka to wspólny obraz trendu.** Tutaj: drugi świat wisi do góry nogami tuż nad pierwszym, a między nimi ogień. Widz ma poznać trend, zanim przeczyta napis. Własna historia zaczyna się od drugiego ujęcia.
- **„Romantycznie” znaczyło „tragicznie”.** Zrobiłem z tego historię miłosną z laserem rysującym serce. Karol: „To aż przesada. Nie chodziło mi o romantyczne w sensie miłość, tylko romantycznie tragicznie”. Gdy słowo z opisu da się rozumieć na dwa sposoby, pytać jednym zdaniem przed budową. Symbole (serca, kwiatek) wypadły, a historię niesie jeden zwykły gest: on macha, żeby uciekali, oni myślą, że ich pozdrawia.
- **Pierwszy napis stawia pytanie, ostatni na nie odpowiada.** „Only one could survive” na początku, „His world survived. He still waves.” na końcu. Ten sam kadr w połowie i na końcu (macha szybko i z krzykiem, potem powoli i w ciszy) działa mocniej niż nowy obraz.
- **Film układać pod słowa i ciszę piosenki.** Czasy słów daje transkrypcja, a ciszę i uderzenia pomiar głośności. Refren wypada na odmachiwanie, pauza przed „goodbye” na pustą planetę, błysk na koniec słowa, kotły na ostatnie cięcie.
- **Dwa pliki dla człowieka:** do wrzucenia z samymi efektami (piosenkę dodaje się w aplikacji, wtedy film widać na stronie dźwięku) i do odsłuchu z piosenką. Rolkę z piosenką na Instagram wrzuca się z telefonu: okno „Nowa rolka” na komputerze nie ma wyboru muzyki (zrzut Karola, 28.12).
- **Koniec świata bez krwi i strachu:** mieszkańcy przytulają się i rozsypują na świecące klocki. Jeden łagodny błysk w całym filmie, żadnego migotania.
- **Lawa i żar w Blenderze: siła świecenia ok. 1, nie 3–5.** Krzywa obrazu AgX rozjaśnia mocną czerwień do łososiowego różu. Pomarańcz zostaje pomarańczem przy sile 0,7–1,2 i barwie ok. `FF5206`; jaśniejszy ma być tylko gorący brzeg. Niebieska otoczka planety dodana do lawy też daje róż: od strony ognia otoczka ma płonąć (`laser3.plonaca_atmosfera`), a światło na chmurach ma być o połowę słabsze.
- **Kolorowe klocki w kosmosie wyglądają jak konfetti.** Po wybuchu mają być zwęglone (barwa zgaszona do połowy, prawie bez nasycenia), świecić pomarańczowo i dopalać się po drodze. Dopiero wtedy zostaje pustka.
- **Ogień na horyzoncie to trzy tarcze światła,** nie jedna. Jedna dawała płaską, beżową plamę (`szew` i `u0` w `odcinekk3.py`).
- **Pyłki w powietrzu zasłaniają twarze.** Warunek `przed(kamera, koty)` usuwa te, które wypadają między obiektywem a postacią.
- **Rekwizyt po upadku ma się zatrzymać.** Kwiatek kręcił się dalej na trawie jak bączek.
- **Ujęcie o numerze 0 to w kodzie fałsz.** Montaż pominął pierwsze ujęcie i pokazał czerń, bo sprawdzał `if uj` zamiast `if uj is not None`.
- **Czarne odłamki w pełnej jakości to limit przezroczystości.** Cycles przepuszcza promień domyślnie przez 8 przezroczystych warstw, dalej rysuje czerń. Ukryte pęknięcia planety i znikające futro miały ich więcej, więc na ujęciu z laserem i na rozpadzie zostawały czarne kreski i trójkąty. Teraz `transparent_max_bounces` ma 96 we wszystkich ujęciach i 256 w rozpadzie (`main` w `odcinekk3.py`).
- **Przed pełnym renderem po jednej klatce z każdego ujęcia w pełnej jakości,** i patrzeć na tło tuż za łapami i głową. Chmura na brzegu planety wyglądała jak nóż w łapie lecącego kota, a w podglądzie nikt tego nie widział (usuwa ją `bez_chmur`).
- **Światło musi zgasnąć, żeby było widać pustkę.** Łuna po rozpadzie świeciła do końca ujęcia i zasłaniała pusty trawnik, czyli sens całej sceny. Teraz opada, gdy zniknie ostatni kot. Druga połowa winy była w montażu: poświata dodawana przy obróbce koloru wypalała tę łunę na biało, razem z laserem i iskrami. Siła poświaty jest teraz osobna dla ujęć (`POSWIATA` i `PRZYGAS` w `montazk3.py`), a każde jasne ujęcie porównuje się z surową klatką obok siebie.

## Lekcje z odcinka 6 (30.12.2026)
- **Rekwizyty z własnych klatek.** Rysunki taty to prawdziwe kadry odcinków 1–5 przepuszczone przez filtr tuszu. Wyglądają jak ręczna praca, a każdy pokazuje scenę, którą widz zna. Zero kredytów.
- **Oczami postaci.** Gdy bohater czyta kartkę, kamera staje w jego głowie, a w kadrze są tylko łapy. Widz czyta razem z nim i nie trzeba lektora.
- **Oko taty w drzwiach.** Coś, co widać dopiero za drugim razem, działa w tle, w ruchu i poza ostrością, gdy główna rzecz w kadrze (licznik dni) ciągnie wzrok gdzie indziej.
- **Kółko lunety robi montaż, nie scena.** Okrągła maska z miękkim brzegiem jest szybsza i ostrzejsza niż modelowany tubus przed obiektywem.
- **Wielkie wnętrze to jedna bryła z jednym obrazem.** Setki kartek na ścianie dzielą jeden materiał, więc scena liczy się tak szybko jak zwykły pokój.
- **Klatka w pełnej jakości z każdego trudnego ujęcia przed nocą.** Tym razem złapała rysunek przebijający przez napis YOU GOT SO BIG. W małym podglądzie wyglądało to jak odblask.
- **Prosta bryła w łapach czyta się inaczej, niż myślimy.** Supeł był gładką czerwoną kulą między łapami i dopiero w pełnym kadrze okazało się, że wygląda dziwnie. Rekwizyt w łapach: prawdziwy kształt (supeł z tej samej włóczki), na wysokości pasa albo piersi, i pytanie „co zobaczy ktoś, kto nie zna scenariusza?”.

## Dźwięk: lekcje z odcinka 2
- **Agent nie słyszy, więc sprawdza zrozumiałość transkrypcją.** Lokalny Whisper słucha najpierw każdego nagrania, a potem gotowego miksu. Wykrył „No” zamiast „Knock” i zdanie „A son?” utopione w pogłosie.
- **Transkrypcja nie wykryje urwanego słowa.** W odcinku 6 generator uciął babci „father” na pełnej głośności, a Whisper i tak je wpisał, więc film wyszedł z błędem, który usłyszał dopiero Karol. Dlatego po złożeniu dźwięku mierzymy koniec każdej kwestii (`urwane.py`), a generator prosimy o ciszę albo powtórzenie po ważnym zdaniu.
- **Jednosylabowe kwestie generować w kilku głosach** i brać tę, którą transkrypcja rozpoznaje. Pogłos dopiero po słowie, nie na nim.
- **Efekty z `seed_audio` kosztują 0,2 kredytu za sztukę**, kwestia głosu 0,23. Drogi model nie jest potrzebny.
- **Głos krewnego = ten sam aktor o innej wysokości** (tata: lektor obniżony do 0,90 nagrania źródłowego). Gra jest lepsza niż w głosie wymyślonym z opisu, a w następnym odcinku będzie taki sam.
- **Przed uderzeniem, które ma przestraszyć, muzyka robi się ciepła i cichnie.** Groza kończy się po trzecim puknięciu, wraca pozytywka, dopiero wtedy pada czwarte.
- **Do odsłuchu człowiek dostaje film z opisem ujęć** (`swiat/serial_film/odsluch2.py`), nie sam plik dźwiękowy.
- **Czasy słów przy krótkich kwestiach brać z głośności nagrania, nie z transkrypcji.** Whisper mylił się o 0,1–0,5 s i napis rozjeżdżał się z ustami (odcinek 5).
- **Wysokość głosu porównać z poprzednim odcinkiem.** „It's a plank.” wyszło dużo niżej niż zwykle u tego kota (148 zamiast 200–250 Hz); pomogła powtórka za ok. 0,2 kredytu.
- **Efekt pod kwestią ma się ściszyć.** „…That was gentle.” ginęło w trzasku pękającej skorupy. Trzask schodzi teraz o 8 dB, gdy ktoś mówi.

## Czas
- Pierwszy odcinek powstał w jeden dzień razem z aktorami, dwoma planami i narzędziami.
- Szacunek agenta na następny: ok. 3–4 godziny pracy i 2–3 godziny renderu, jeśli dojdzie jeden nowy plan i jedna nowa postać.

## Powiązane
- [[Serial — Dad Went to Get Milk (scenariusz, propozycja)]] · [[Filmy z Roblox Studio — jak je robimy]] · [[Formaty klipów]] · [[00 Marketing]]
