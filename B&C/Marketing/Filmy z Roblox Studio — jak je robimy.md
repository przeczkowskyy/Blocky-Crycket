---
status: propozycja
tags: [marketing, film, roblox, studio, know-how, pipeline]
źródło: "Karol 21.12.2026 na czacie: „Reklama wspaniała. Proszę zapisz know how w obsydjanie jak to robimy aby to nigdy nie uciekło”; zapis metody z pracy nad zapowiedzią „In this town” (20–21.12.2026, wersje 1–3b), uwagi Karola cytowane dosłownie"
---
# Filmy z Roblox Studio — jak je robimy

> [!info] W skrócie
> Zapis całej metody, którą powstała zapowiedź „In this town” (33,5 s, pion, 14 ujęć) — od decyzji „Roblox czy generator” po plik na telefonie Karola. Film jest w całości nagrany w Roblox Studio z modeli gry, a ruch postaci, kamera i efekty są kodem, więc każdą poprawkę da się powtórzyć co do klatki. Notatka jest po to, żeby następny film (kolejna zapowiedź, zwiastun, film na stronę gry) zacząć od tego miejsca, a nie od zera. Polecenia i pułapki techniczne ma też `swiat/zapowiedz_film/README.md`; historia tego jednego filmu: [[Zapowiedź gry — In this town (scenariusz, propozycja)]].

## Kiedy film w Roblox, a kiedy z generatora
- **Roblox Studio** dla filmów-wizytówek: zapowiedź, zwiastun, film na stronę gry. Widz widzi dokładnie tę grę, którą dostanie, rytm jest pod kontrolą co do klatki, a obraz nie potrzebuje plakietki „AI”. Plan zdjęciowy i narzędzia zostają na kolejne filmy.
- **Nagranie prawdziwej rozgrywki**, gdy widz ma zobaczyć samą grę: reklama na premierę i film na stronę gry. Metoda jest osobna, zob. „Druga metoda” niżej. Karol 25.12.2026: „Reklama out now musi chyba być z faktycznej gry, a nie z takiego filmiku”.
- **Generator (Higgsfield)** dla szybkich rolek i odcinków z historią ([[Seria z historią — Zamknięte bramy (propozycja)]]): mocniejsza gra postaci, ale losowy wynik, poprawki za kredyty i obowiązkowa etykieta AI.
- Koszt pierwszego filmu w Roblox był duży (jedna noc i dzień poprawek, zob. „Czas i koszt”), bo powstawały narzędzia. Kolejny film korzysta z gotowego planu, aktorów i narzędzi.

## Zanim ruszy obraz
1. **Scenariusz w tabeli**: czas, obraz, lektor, napis. Lektor mówi co innego niż napis. Hak w pierwszej sekundzie, jedna puenta, jedno wezwanie na końcu.
2. **Logika.** Karol do pierwszego scenariusza (20.12): „Król śpi, ale podrzuca klucz? Wszyacy śpią, a nagle coś się wykuwa?”. Każde ujęcie sprawdzamy z regułą filmu (tu: śpiący nie budzą się do końca), zanim cokolwiek powstanie.
3. **Fakty z gry.** Nazwy, poziomy, liczby obrażeń, tabliczki i przedmioty bierzemy z sejfu i danych gry. Bez liczb, które się zmienią — Karol (21.12): „nie mówmy że 4 bramy, bo jest i będzie ich więcej - nie podawaj liczbt”. Dotyczy napisów i lektora.
4. **Dźwięk przed obrazem.** Ścieżka (lektor, muzyka, efekty) powstaje pierwsza i idzie do odsłuchu człowieka, bo cięcia obrazu ustawiamy pod uderzenia muzyki. Agent nie słyszy dźwięku: mierzy długość, głośność i trafienie w siatkę, a o brzmieniu decyduje Karol.
5. **Bramka po pierwszym ujęciu.** Jedno ujęcie w całości i ocena człowieka, zanim powstanie reszta.

## Miejsce filmowe i modele z gry
- Film powstaje w **osobnym pliku miejsca** (`%LOCALAPPDATA%\BlockyCrycket\marketing\film\zapowiedz1.rbxlx`), nie we wspólnym miejscu gry. Tu wolno zmieniać światło, nic nie trafia do graczy i nie ma kolizji z sesją budującą grę.
- **Wszystko 1:1 z gry.** Karol w nocy 21.12: „Bronie, moby i jajako nie są takie same jak w grze!” oraz „Czemu zbroja i miecz są inne niż z gry? To dą tylko makiety?”. Nie budujemy podobnych modeli — kopiujemy prawdziwe: `tools/marketing/modele_z_gry.py` zrzuca instancje z otwartego miejsca gry (tylko do odczytu) i wczytuje je do miejsca filmu (`ReplicatedStorage.FilmAktorzy`, `FilmRekwizyty`, `ZbrojeKota`). Kot powstaje tym samym narzędziem co w grze (`swiat/zapowiedz_film/aktor_kot.py`).
- **Plan zdjęciowy od nowa, z klocków i kolorów gry**, ustawiony pod pionowy kadr (trzy plany głębi, wysoka brama). Mapy gry są ułożone pod kamerę gracza i w pionie wyglądają pusto.

## Jak zbudowany jest kod filmu
Źródła leżą w `swiat/zapowiedz_film/zrodla/`, a `wdroz.py` wgrywa je do miejsca jako moduły `ReplicatedStorage.FilmZapowiedz`.
| Moduł | Co robi |
|---|---|
| `Film.luau` | jeden zegar filmu (z nastawą zwolnienia), kamera z kluczami, znacznik synchronizacji w rogu ekranu |
| `Aktorzy.luau` | klony postaci, pozy na stawach, mieszanie póz i klipów, usuwanie migotania ścianek |
| `Plany.luau` | plany zdjęciowe (plac z bramą, tron, kuźnia, polana) budowane kodem |
| `Ujecia.luau` | wszystkie ujęcia; każde buduje swoich aktorów od zera i ma funkcję „ustaw film w chwili t” |
- **Każde ujęcie jest funkcją czasu.** Dzięki temu można ustawić dowolną chwilę (stopklatkę), obejrzeć ją i zmierzyć, bez odtwarzania filmu.
- **Nastawy na wierzchu.** Pozycje kamer, miejsca postaci i tempo ciosów to małe tabele (`U.kam2`, `U.kot7`, `U.cios`), które można podmienić jednym wierszem przed stopklatką i porównać kilka wariantów na jednej planszy.

## Animacje
- **Poza** to tabela kątów stawów albo gotowych obrotów; **klip** to pozy w czasie z wygładzeniem. Tempo trzyma zegar filmu, nie silnik animacji.
- **Czynność, którą gra już ma, gramy klipem z gry.** Karol o wersji 2: „TYLKO KOTEK UDERZA MOBY ZŁĄ RĘKĄ”. Miecz był w prawej łapie, ale własny zamach agenta kończył się ostrzem przed piersią, a ku potworowi szła pusta lewa łapa. Od wersji 3 cios to klip ataku z gry (`src/shared/KlipyKota/atak.luau`, wdrażany bez zmian), rozciągnięty w czasie: wolny zamach, szybkie cięcie, spokojny powrót.
- **Trudne trafienia liczymy, nie zgadujemy.** Klucz w dziurce kłódki, czubek miecza na potworze, młot na ostrzu: położenie końcówki liczy kinematyka ze stawów, a postać staje tam, gdzie wynik wypada w celu (`zasiegCiosu`, `stanowiskoCiosu`).
- **Tempo.** Karol o wersji 1: „Animacje idą dużo za szybko, niepotrzebny pośpiech”, „Wszystko idzie za szybko”. Ta sama historia ma 33,5 s zamiast 20 s. Krótkie żarty 1,1–1,2 s, czynność 2 s, ujęcia z grą postaci 3–4 s.
- **Postać stoi na prawdziwym podłożu** (promień w dół), a rzeczy trzymane i odkładane mają wyliczone miejsca spoczynku.

## Kadr pionowy
- Kamera jest obrócona o 90° wokół osi patrzenia, więc poziome okno Studio daje pion prawie w pełnej rozdzielczości (nagranie 2544 × 1104, wycinek 1052 × 1870 skalowany do 1080 × 1920) zamiast powiększania wąskiego paska ze środka.
- Pion jest wąski: w głębi mieści się mniej więcej ćwierć odległości w każdą stronę. Akcję „obok siebie” (kot i potwór) filmujemy ukosem.
- Wolno użyć złudzenia głębi (ostrze nakłada się na potwora w kadrze, a w przestrzeni potwór stoi dalej), ale po każdej zmianie kamery trzeba to sprawdzić stopklatką.
- Napisy ok. ¾ wysokości kadru, żeby nie zasłaniały pyszczka; tabliczki i liczby obrażeń jak w grze.

## Tani podgląd: stopklatki i plansze
- `nagraj.py … --stopklatki "ujęcie:czas[:wariant],…"` składa kilkanaście klatek w jeden obraz. To podstawowe narzędzie pracy: jedna plansza kosztuje kilkanaście sekund, nagranie ujęcia ponad minutę.
- `kadr_pomocniczy.py` robi stopklatkę z własnej kamery (z góry, z boku), gdy trzeba zobaczyć, co naprawdę dzieje się w przestrzeni.
- `plansza_filmu.py` wycina klatki z gotowego pliku — ostatnia kontrola przed wysłaniem.

## Kontrola przed pokazaniem
Żadna wersja nie idzie do człowieka, dopóki nie przejdzie całej listy. Każdy punkt wziął się z uwagi Karola.
1. **Przenikanie brył** — „Niekótre klatki kolidują. Na przykład twarz maga przenika przez stół.” (21.12). `kolizje.py` wypisuje najgłębsze pary brył w podanych chwilach; zostają tylko zamierzone styki (łapa na kluczu, miecz w potworze).
2. **Migotanie ścianek** — „Buty króla lekko zbugowane.” (21.12). Dwie bryły ze ściankami w jednej płaszczyźnie rysują się na zmianę; w grze tego nie widać, a kamera filmu patrzyła prosto na podeszwy śpiącego króla. `migotanie.py` wypisuje takie pary zwrócone do kamery (wiersz `KAMERA`); `Aktorzy.odmigotaj` usuwa je u każdego aktora i potwora przy tworzeniu. Wynik ma być pusty we wszystkich ujęciach.
3. **Właściwa łapa i przedmiot w dłoni** — stopklatka chwili trafienia w każdej walce.
4. **Logika i fakty** — śpiący śpią, brak liczb, nazwy i poziomy z gry.
5. **Krawędzie kadru** — postać, liczba obrażeń i napis nie są ucięte.
6. **Cały film, nie tylko poprawione ujęcie** — zmiana pozy jednego aktora potrafi zepsuć inne ujęcie z nim.
7. **Plansza z gotowego pliku** i pomiar: 1080 × 1920, 30 klatek na sekundę, długość, dźwięk obecny.

## Nagranie
- `nagraj.py <ujęcia> --skala 0.5 --rozbieg 6 --jakosc`: film gra w zwolnieniu ×0,5, a `skladaj.py` wybiera klatki według zegara i znacznika w rogu (magenta przed startem, zielony od zera). To usuwa szarpanie; narzędzie Studio daje ok. 30 klatek na sekundę i najwyżej 30 s nagrania. Miarą jest wiersz „powtórzonych 0”.
- `--rozbieg` daje światłu i cieniom czas na ustalenie przed startem zegara; `--jakosc` wymusza najwyższą jakość grafiki (wraca do domyślnej przy każdym starcie Play).
- Okno Studio musi być na wierzchu. W trakcie nagrania nie puszczamy montażu ani innych ciężkich zadań.
- Po poprawce nagrywamy tylko ujęcia, których dotyczy; poprzednie pliki zostają w osobnym folderze (`ujecia/zap2_przed_…`).

## Dźwięk i lektor
- `tools/marketing/sciezka.py` składa ścieżkę z planu co do klatki: kwestie lektora w wyznaczonych chwilach, muzyka wyrównana do siatki uderzeń (cięcia co 0,5 s), cisza na puentę, osobne ścieżki do poprawek. Głośność −14 LUFS, lektor 10–15 dB ponad muzyką.
- Lektor to stały głos serii („Arthur”) z generatora; ciosy to prawdziwe dźwięki gry. Cudzych piosenek nie wmontowujemy.
- **Głos pod trend.** Karol o wersji 1: głos „nie jest taki sam jak to bywa w popularnych rolach na tiktoku (wysoki pitch, przyspieszony lekko)”; o wersji 2: „Szybcej żeby mówił troche (moze byc kosztem pitcha)”. Przepis wersji 3 z nagrań źródłowych: wysokość ×1,30, tempo razem ok. 1,38 (`asetrate=44100*1.30,aresample=48000,atempo=1.0615,loudnorm=I=-16:TP=-1.5:LRA=11`). Do wyboru człowieka zawsze dwie–trzy próbki w jednym pliku.
- Zmiana tempa lektora nie przesuwa początków kwestii — plan ścieżki trzyma czasy.

## Montaż i wersje pliku
- `montuj.py` skleja ujęcia, kładzie napisy czcionką gry, ścieżkę i planszę końcową z logo. Scenariusz montażu to plik JSON w katalogu marketingu.
- Każda wersja ma własny plik (`zapowiedz1_v2.mp4`, `_v3.mp4`, `_v3b.mp4`); poprzednich nie nadpisujemy.
- Dwie kopie do oddania: na telefon (ok. 15 MB) i do raportu w panelu (720 × 1280, do 8 MB).

## Oddanie
- Film idzie do Karola plikiem na telefon, a w [[Panel zespołu|panelu]] powstaje raport z filmem i planszą klatek.
- **Wersja do publikacji** trafia do folderu filmów Karola `OneDrive\Dokumenty\Roblox filmy\` (Karol 21.12.2026): podfoldery `Lore` (seria z historią), `Reklamy` (zapowiedzi, zwiastuny), `Gameplay` i `Serial` (każdy odcinek w osobnym folderze, Karol 26.12.2026); obok filmu okładka (`… - okladka.jpg`) i plik opisów (`… - opisy.txt`: opis na TikToka, opis na Instagram z hakiem w pierwszej linijce, pierwszy komentarz, kroki publikacji, etykieta AI, pora). `Konto\` ma awatar i dane profilu. Folder jest w OneDrive, więc Karol ma go od razu na telefonie.
- W kolejce zakładki Marketing film zostaje pod jednym wpisem; nowa wersja podmienia plik, a opis dostaje dopisek, co się zmieniło.
- Akceptuje i publikuje człowiek. Pochwała na czacie nie jest akceptacją w kolejce.
- Obraz jest w całości naszą grą; etykieta AI w kolejce jest włączona z powodu lektora z generatora i człowiek może ją zdjąć.

## Pułapki
- Zmiany wgrane w trybie edycji nie docierają do trwającego Play: zatrzymać, wdrożyć, uruchomić.
- Po zamknięciu i otwarciu miejsca Studio ma nowy identyfikator.
- `SurfaceGui` i `CanvasGroup` nie rysują się przy obróconej kamerze — tabliczki i liczby to ramki ekranowe obrócone o 90°.
- Pudełka siatek są większe niż ich kształt: wynik wykrywacza przenikania 0,1–0,3 przy hełmie albo rękawicy potwierdzamy obrazem.
- Wykrywacz migotania patrzy tylko na zwykłe bryły; siatek nie sprawdza.
- Duże wycinanie z `Ujecia.luau` tylko skryptem, który sprawdza, że wycinany fragment występuje dokładnie raz.
- `ffmpeg` na tym komputerze nie rysuje tekstu (`drawtext`) — plansze klatek robi `plansza_filmu.py`.

## Czas i koszt (zapowiedź „In this town”)
| Etap | Kiedy | Kredyty Higgsfield |
|---|---|---|
| ścieżka dźwiękowa (dwa warianty muzyki) | 20.12.2026 | ok. 25 |
| wersja 1: plan, aktorzy, 14 ujęć, narzędzia | noc 20/21.12 | 0 |
| wersja 2: tempo, animacje od nowa, przenikanie brył, nowy głos | 21.12 do ok. 12:50 | 4,9 |
| wersja 3: cios klipem z gry, napis, szybszy lektor | 21.12 do ok. 14:00 | 0 |
| wersja 3b: migotanie ścianek, pięć ujęć od nowa | 21.12 do ok. 15:10 | 0 |
Tokenów nie mierzyliśmy; szacunek sprzed pracy to 4–7 mln na film robiony od zera. Poprawka jednego–dwóch ujęć z nagraniem, montażem i raportem to ok. godziny.

## Druga metoda: film z prawdziwej rozgrywki (26.12.2026)
Tak powstały reklama „One Hit” i film na stronę gry ([[Zwiastun premierowy — One Hit (scenariusz, propozycja)]]). Nic nie jest odtworzone: kamera patrzy na prawdziwe walki, kuźnię, jajko i bramy w trybie Play. Polecenia: `tools/marketing/reklama_gra/README.md`.
1. **Nagranie.** Zwykłe miejsce gry w trybie Play ze znacznikiem próby, bez zapisywania i publikowania. Poziom, zbroję i wynik losowania ustawiają narzędzia prób gry. W walce działa własna kamera, a na zbliżeniach walka na chwilę staje.
2. **Pion bez obracania kamery.** Okno Studio rozciągamy poza ekran (1607 × 2204), wtedy widok gry ma 1088 × 1936. Nagrywa się cały, także pod zaciemnieniem monitora.
3. **Zegar w kadrze.** Pasek 24 pól u dołu zapisuje czas gry w milisekundach, a dziennik mówi, w której milisekundzie padł cios. Dzięki temu montaż stawia cios dokładnie na uderzeniu muzyki, a pasek obcina.
4. **Płynność.** Nagranie ma ok. 30 nierównych klatek na sekundę. Brakujące klatki do 60 dolicza program. Przy szybkim ruchu twarzy zostaje prawdziwa klatka, bo doliczona się rozmazuje.
5. **Kolory.** Studio zapisuje obraz w standardzie BT.709, ale nie oznacza tego w pliku. Domyślny odczyt robi z rudego kota oliwkowego. Sprawdzian: barwa wstążki „VICTORY!” ma się zgadzać z kodem gry.
6. **Sprzątanie kadru.** Duże płatki śniegu przy kamerze usuwa skrypt. Nazwa konta, przycisk ADM i krople z efektu krwawienia zostają poza kadrem.
7. **Dwa filmy z jednych nagrań.** Reklama w pionie ma lektora, napisy i korektę barw. Film na stronę gry jest poziomy, ze zwykłą kamerą gracza, bez poprawek obrazu i bez lektora, bo takie są zasady Roblox.
8. **Uczciwy opis.** Przegrana na 7. poziomie trwała ok. 40 sekund, a w reklamie widać tylko jej koniec, więc opisy nie mówią „jednym ciosem”. Przed napisaniem opisu sprawdzić w dzienniku nagrania, co się naprawdę stało.
### Jak ma wyglądać kadr (uwagi Karola do pierwszej wersji, 26.12.2026)
- **Walki szeroko.** Kot i potwór są w całości od początku ujęcia do ciosu, a kamera powoli podjeżdża. Zbliżenia zza pleców kota odpadły: „za bardzo przybliżone, niepodobne do gry”. Filmowy ruch kamery zostaje.
- **Bez okienek gry w walce:** żadnych pasków statystyk ani wstęg z nazwami umiejętności. Liczby obrażeń zostają.
- **Kot nigdy nie jest ucięty**, także przy awansie.
- **Losowanie i jajko bez śmieci.** W kadrze zostaje sam przedmiot albo pet i jeden duży napis; chmury, promienie i krzyżyki z gry wyłączamy. Unikat wybieramy taki, który ładnie wygląda w tej scenie.
- **Bez ryków potworów.** Głos Crycketa zostaje, bo łączy reklamę z serialem.
- **Koniec zaprasza.** Crycket nie stoi, tylko tańczy, macha i woła do gry.
- **Zostaje to, co się podobało:** boss pokonany jednym ciosem i kwestia „That… was NOT gentle.”
- **Kadr ustawiamy bez Studio.** `podglad.py` pokazuje na modelach z gry początek, bieg i cios oraz mówi, kto wychodzi poza kadr. Dopiero gotowe plany idą do nagrania.
- **Zapas na odrzut.** Po ciosie Strażnika kot leci ok. 4 studów do tyłu, a pokonany leży ok. 10 studów od środka walki. Kamera musi to objąć, inaczej kot wypada z kadru.
- **Jeden strój naraz.** Ubieranie kota skryptem omija okno ekwipunku, więc pod smoczym hełmem i rękawicami zostają startowe: garnek i czerwone łapawice. W grze tego nie ma. Po każdej zmianie stroju oglądamy z bliska głowę i łapy.
- **Płoty nie zatrzymują promienia,** którym szukamy wolnego widoku na kota. Sprawdzamy je osobno, inaczej zasłaniają nogi.
- **Jeden błysk przy jajku.** Gra daje dwa białe błyski pod rząd i na filmie wygląda to jak usterka, więc drugi wycinamy w montażu.
- **Dźwięk upadku na klatce upadku.** Chwilę, w której coś ląduje, odczytujemy z klatek nagrania i dopiero do niej ustawiamy huk. W drugiej wersji reklamy Strażnik leżał już pół sekundy przed hukiem.
- **Wynik walki losuje gra,** więc ujęcie „on bije pierwszy, kot kończy jednym ciosem” trzeba powtarzać, aż wypadnie. Robi to skrypt.

- **Czas (26.12):** 48 ujęć w ok. 50 minut, montaż i poprawki obu filmów ok. 35 minut. Skrypty powstały wcześniej, w nocy; ich czasu nie zmierzyliśmy.
- **Kontrola:** stykówka co pół sekundy z gotowego pliku, szukanie pojedynczych błędnych klatek (`migniecia.py`), głośność i długość.

### Trzecia metoda: krótki film z gotowych nagrań (26.12.2026)
- **Po co:** jedno pytanie na ekranie, losowanie od pierwszej klatki, wynik na końcu, pętla. Bez nowych nagrań powstaje w ok. godzinę i kosztuje 0 kredytów. Przepis i lista filmów: [[Krótkie filmy z gry — jedno pytanie, jeden wynik (propozycja)]].
- **Układ:** tytuł zwykłą czcionką na rozmytym pasku u góry, okno z grą pośrodku, dół wolny na opis TikToka. Ma wyglądać jak nagranie gracza, nie jak reklama.
- **Narzędzie:** ten sam montaż co reklama z gry, z osobną listą cięć (`BC_EDL=klip_beben`). Drabinka rzadkości zapala się równo z bębnem kuźni, bo skrypt odczytuje kolor okienka z nagrania.
- **Prawda na ekranie:** szanse są z kodu gry. Gdy wynik był ustawiony na potrzeby nagrania, tytuł pyta („What does 0.5% look like...”), a nie chwali się szczęściem.
- **Dwa pliki:** z naszą muzyką (gotowy do wrzucenia) i bez muzyki (gdy Karol dodaje dźwięk w aplikacji).

### Czwarta metoda: seria krótkich scenek z tym samym początkiem i końcem (28.12.2026)
- **Po co:** codzienny film „Day N of turning you into a cat”. Miejsce filmowe, postacie, obłok zamiany i zakończenie są gotowe, zmieniają się tylko trzy żarty. Następny film to ok. 1–1,5 godziny i 0 kredytów. Przepis: `swiat/seria_kot/README.md`.
- **Układ kadru:** tytuł przez cały film w górnych 350 px, napis żartu na wysokości ok. 1390 px, dół i prawy brzeg wolne na przyciski TikToka. Twarz, dymek i tabliczka muszą się zmieścić pomiędzy.
- **Puenta ma sekundę spokoju** po ostatnim słowie. Scenka ucięta zaraz po żarcie wygląda na błąd.
- **Światło po przeskoku kamery ustala się 2–3 s.** Jasność oceniamy dopiero po tym czasie, inaczej poprawia się coś, co nie jest zepsute.
- **Łapy w pozie „ojej” pod brodą, nie przy policzkach.** Wyżej wchodzą w głowę; wykrywacz przenikania pokazuje to teraz sam (wiersze „WŁASNA”).
- **Barwy:** nagrania ze Studio mają pełny zakres jak zdjęcie i telefon pokazałby je inaczej niż komputer; montaż przelicza je na zakres filmowy.

## Nowy film — ściąga
1. Scenariusz w tabeli → kontrola logiki i faktów → akceptacja człowieka.
2. Ścieżka dźwiękowa (`sciezka.py`) → odsłuch człowieka.
3. Otworzyć miejsce filmowe, skopiować brakujące modele z gry (`modele_z_gry.py`), dobudować plan (`Plany.luau`, `wdroz.py --plany`).
4. Ujęcia w `Ujecia.luau`: najpierw jedno w całości i ocena, potem reszta. Czynności z gry — klipami z gry.
5. Plansze stopklatek każdego ujęcia; nastawy kamery i póz dobierane wariantami.
6. `kolizje.py` i `migotanie.py` po wszystkich ujęciach, potem lista „Kontrola przed pokazaniem”.
7. Nagranie (`nagraj.py`), montaż (`montuj.py`), kopie na telefon i do panelu, plansza z gotowego pliku.
8. Plik do człowieka, raport w panelu, wpis w kolejce Marketing, zapis w sejfie, zapisanie miejsca filmowego.

## Gdzie co leży
- Kod i narzędzia filmu: `swiat/zapowiedz_film/` (README z poleceniami); film z prawdziwej rozgrywki: `tools/marketing/reklama_gra/`; narzędzia wspólne: `tools/marketing/` (`montaz.py`, `sciezka.py`, `modele_z_gry.py`).
- Media poza repozytorium: `%LOCALAPPDATA%\BlockyCrycket\marketing\` — `film` (miejsce), `ujecia`, `lektor`, `efekty`, `muzyka`, `scenariusze`, `gotowe`, `kolejka`.
- Zasady marketingu i formaty: [[00 Marketing]], [[Formaty klipów]], [[Studio marketingowe — plan]]; trendy: [[Trendy TikTok i Instagram — grudzień 2026 (propozycja)]].

## Powiązane
- [[Zapowiedź gry — In this town (scenariusz, propozycja)]] · [[Zwiastun premierowy — One Hit (scenariusz, propozycja)]] · [[00 Marketing]] · [[Postacie 3D — Blender i Roblox]] · [[Panel zespołu]] · [[Dziennik zmian]]
