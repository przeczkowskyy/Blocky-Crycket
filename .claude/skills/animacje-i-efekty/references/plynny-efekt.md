# Płynny, wielowarstwowy efekt — założenia Pawła i sposób budowy

Założenia: prompt i arkusz Pawła z 24.12.2026. Sposób budowy: szkic „Epicki Atak”, sprawdzony w Play (60 kl./s na komputerze Pawła, bez telefonu).
Wzory kodu: `swiat/atak_cukierkowy/zrodla/Atak/init.luau` i `swiat/atak_gromu/zrodla/Atak/init.luau` („Gniew Boga Gromu”). To szkice, nie części gry.

## Jak efekt ma się zachowywać
| Założenie z promptu | Co to znaczy w kodzie |
|---|---|
| Żyje w każdej klatce | Każdy element ma własny tor, tempo i czas startu. Nic nie stoi, także w spoczynku (kilka powolnych pyłków). |
| To animacja, nie pokaz slajdów | Kamera stoi. Rusza się efekt, a nie kadr. |
| Miękkie przyspieszanie i hamowanie | Położenie i prędkość są ciągłe. Nigdy liniowo, nigdy skokiem. |
| Organiczne tory | Łuki, spirale, orbity i opad po paraboli. Bez prostych linii od A do B, chyba że to smuga fali. |
| Różne prędkości i głębie | Małe rzeczy szybkie, duże wolniejsze. Część przed postacią, część za nią. |
| Ślady za ruchem | Miękka, zwężana smuga, tym mocniejsza, im szybciej leci obiekt. |
| Iskry rodzą się i gasną | Rozmiar i krycie zaczynają się i kończą na zerze. Starty rozrzucone w czasie. |
| Elementy reagują na siebie | Łuk porywa gwiazdki, fala wciąga je w punkt trafienia, wybuch je rozrzuca. |
| Fale energii rozchodzą się i znikają | Szybki start, długie hamowanie, zwężanie i zanik. |
| Żywe światło i bloom | Lampka i `BloomEffect` idą za energią efektu: rosną przy ładowaniu, szczyt przy trafieniu, potem gasną. |
| Pętla bez szwu | Koniec wygląda jak początek. Ruch w tle robi całkowitą liczbę okrążeń. |
| Jakość ruchu ponad liczbę cząstek | Najpierw popraw tor i tempo. Cząstki dokładaj na końcu. |

**Czego nie wolno:** drżenia, migotania, teleportowania, nagłych zmian miejsca, ruchu robota, nieruchomych cząstek, identycznych powtórzeń, widocznego początku pętli.

## Kolejność faz (arkusz: 12 klatek, 1,2 s)
Spoczynek → ładowanie (iskry, rosnąca aura, krąg) → skupienie w jednym punkcie → atak (jeden wielki kształt) → szczyt → fala do przodu → trafienie (błysk, promienie, krąg) → obłok → opadanie → spokój.

- Resztki mogą gasnąć dłużej niż sam atak. W szkicu atak trwa 1,2 s, a cała pętla 2,3 s.
- Fazy zachodzą na siebie. Następna rusza, zanim poprzednia zgaśnie, inaczej widać slajdy.
- „Cisza” 0,15 s przed szczytem (`SKILL.md`) to zwolnienie i skupienie, nie zatrzymanie: elementy dalej suną, tylko ciaśniej i ciszej.
- Ten sam obiekt przechodzi przez fazy. Nie znikaj gwiazdki z aury po to, żeby pokazać inną w wybuchu.

## Warstwy (od tyłu do przodu)
1. Tło ruchu: powolne pyłki.
2. Szeroka poświata, krycie 0,3–0,5.
3. **Kształt główny**, jeden na efekt (tu sierp): nasycony kolor, wąski biały rdzeń, zimna krawędź dla kontrastu.
4. Cienkie linie ruchu obok kształtu, każda z innym opóźnieniem.
5. Obiekty 3D ze śladami: cukierek, gwiazdki.
6. Iskry-smugi i miękkie światełka.
7. Kręgi na ziemi, fala uderzeniowa, obłok.
8. Światło i bloom.

Biały rdzeń trzymaj wąski: bloom sam go poszerzy i zje kolor.

## Jak to zbudować
**Efekt jako funkcja czasu.** Jedna funkcja `ustaw(t)` liczy wszystko od zera z `t`. Nie dodawaj przesunięć do poprzedniej klatki. Zyski: zwolnienie, pauza i podgląd dowolnej chwili działają od razu, a wynik nie zależy od FPS.

- **Losowość z numeru:** `los(i, k)` z sinusa zamiast `math.random`. Element zachowuje się tak samo w każdej klatce, ale inaczej niż sąsiad.
- **Krzywe:** `x³(x(6x−15)+10)` do wejść i wyjść, `1−(1−x)⁴` do rozszerzania, `1−exp(−k·x)` do hamowania iskier, przestrzelenie do wyrastania.
- **Ruch przez kilka kluczy:** krzywa Hermite'a ze średnią harmoniczną nachyleń. Prędkość jest ciągła i nic nie przestrzeliwuje.
- **Przejście między fazami:** policz oba tory i mieszaj je gładką wagą: `orbita:Lerp(łuk, w1):Lerp(rozrzut, w2)`. Start `w1` rozrzuć między elementami o kilka setnych sekundy.
- **Ślad:** `Beam` od położenia teraz do położenia 0,07 s temu, wygięty prędkościami na końcach. Iskra tak samo, z 0,03 s. Daje to naturalne rozmycie ruchu i działa w zwolnieniu, a `Trail` liczy czas rzeczywisty.
- **Wstęga po dowolnej krzywej:** łańcuch 6–12 `Beam` ze wspólnymi zaczepami. `CurveSize = długość pochodnej / (3·liczba odcinków)`.
- **Wielki sierp:** `EditableMesh` z kolorem i kryciem na wierzchołkach, materiał Neon. Pasma o różnych początkach dają włókna na ogonie. Do gry upiecz go do zwykłej siatki albo sprawdź uprawnienia `EditableMesh`.
- **Piorun:** łamana z szumem o trzech wielkościach załamań (co 4, 2 i 1 punkt). Równy zygzak wygląda jak piła. Kształt jest stały, z czasem tylko lekko faluje, czoło biegnie w ok. 0,1 s, a całość gaśnie płynnie: tak nie migocze. Oba końce zwęż, dołóż 1–2 cieńsze odnogi. Wszystkie pioruny to jedna siatka (`Klocki.Siec`).
- **Wir na niebie:** trzy nieruchome siatki ze spiralą zapisaną w kolorach wierzchołków, każda kręci się w innym tempie. Przechyl go spodem do kamery, inaczej widać kreskę.
- **Odbicia okruchów:** licz wzorem na kolejne loty po paraboli, bez fizyki.
- **`ParticleEmitter`** tylko do drobnego pyłu i mgiełki. `TimeScale` ustaw na tempo podglądu.

## Pułapki zmierzone w szkicu
- **`Beam` znika w Play, choć w Edit go widać.** `SetTextureOffset` ginie po wyłączeniu i ponownym włączeniu `Enabled`. Ustawiaj go przy każdym włączeniu.
- **Miękka wstęga bez wgrywania grafiki:** `explosion01_implosion_main.dds`, `TextureMode = Wrap`, `TextureLength = 1000`, `TextureSpeed = 0`, przesunięcie 0,5. Miękki krążek: ta sama grafika, `Stretch`, długość 1.
- **Kliny na łączeniach wstęgi:** daje je `FaceCamera = true`. Ustaw `false` i licz oś Y zaczepu jako `(kamera − punkt) × styczna`.
- **Krycie wierzchołków działa** dopiero przy `Transparency` części większej od zera (0,02).
- **Limit pamięci `EditableMesh` widać dopiero w Play** („reaching memory budget limits”); w Edit go nie ma. Siatkę nieruchomą zamień przez `CreateDataModelContentAsync` i zniszcz edytowalną, żywą skopiuj przez `CreateEditableMeshAsync` z `FixedSize = true` (numery wierzchołków i kolorów zostają). Wzór: `Klocki.czesc`, `Klocki.zywa`.
- **Usunięty efekt nadal trzyma pamięć na siatki.** `dom:Destroy()` oddaje ją dopiero przy sprzątaniu, więc ósmy efekt z rzędu się nie zbudował. Przy usuwaniu wywołaj `Destroy()` na `MeshPart.MeshContent.Object` każdej części. Odtwarzacz szkiców trzyma cztery ostatnie efekty; po dodaniu nowego przejdź w Play przez wszystkie po kolei.
- **Zamiana siatki gubi wierzchołki bez trójkątów**, więc przesuwa się jej środek. Naroża trzymające rozmiar podepnij niewidocznym trójkątem (`Klocki.naroza`).
- **Jedna siatka ma najwyżej 20 tys. trójkątów.** Wstęga zwrócona do kamery nie potrzebuje tylnej strony.
- **Kolejność w siatce** decyduje, co jest na wierzchu: najpierw wszystkie ciemne szczeliny, potem cały żar.
- **Podłoga ucina błysk** równą kreską. Przesuń krążek ku kamerze po promieniu wzroku i zmniejsz go w tej samej proporcji.
- **Bloom w Play jest mocniejszy niż w Edit.** Dobre wartości na ciemnym tle: `Intensity` 0,22–0,52, `Size` 24–36, `Threshold` 1,5. W dziennym świetle gry dobierz od nowa.
- **Bryły płaskie w Play:** przy słabszej jakości lampki nie cieniują. Obłok cieniuj kolorem kul (ciemny dół, jasna góra) i światłem kierunkowym od strony kamery.
- **Wolne liczenie:** te same klucze liczone setki razy na klatkę. Zapamiętaj stan kształtu dla danego `t` (10,8 → ok. 3,5 ms w Edit).

## Szkic poza grą
Gdy człowiek chce „tylko zobaczyć”, dołóż efekt do **jednego wspólnego pliku szkiców**: `swiat/atak_cukierkowy/EpickiAtak_szkic.rbxl`.
**Nie otwieraj nowych okien Studio** (Paweł, 24.12.2026): wszystkie szkice są w tym oknie, a efekt wybiera się przyciskiem.

1. Folder `swiat/<efekt>/zrodla/Atak` z `init.luau` i `Studio.luau`. Klocki do przejęcia: `swiat/atak_gromu/zrodla/Atak/Klocki.luau`.
2. Moduł daje `NAZWA` (napis na przycisku), `KOLEJNOSC`, `DLUGOSC`, `KAMERA`, `nowy(rodzic)`, `ustaw(t, kamera)`, `pylDo(t0, t1, tempo)`, a zbudowany efekt pole `dom`.
3. Wpis w `swiat/atak_cukierkowy/default.project.json` → `Efekty`. Przycisk pojawi się sam.
```
python -B tools/szkic_vfx.py wgraj                                      # Edit: wszystkie efekty do otwartego okna
python -B tools/szkic_vfx.py klatki <Efekt> <folder poza repo> 0.2 0.4  # Edit: arkusz klatek
python -B tools/szkic_vfx.py play <Efekt> <folder poza repo> 0.2 0.4    # działające Play: wierny obraz
python -B tools/szkic_vfx.py film <Efekt> <folder poza repo>            # działające Play: płynny film i pomiar szwu
```
- Skrypt szuka lokalnego pliku szkiców i pomija miejsca zapisane w chmurze. Po wgraniu zapisz plik w Studio.
- Okno jest jedno, a sesji bywa kilka: uzgodnij, kto teraz używa Play.
- Nagranie w Studio kończy się po ok. 30 s. Skrypt dobiera zwolnienie tak, żeby zmieściła się cała pętla, i nagrywa po rozbiegu, bo pył po zmianie tempa psuje szew.
- **Szew:** różnica klatek na szwie ma być jak w spokojnej części (Epicki Atak 0,2; Gniew Gromu 1,3 przy sąsiednich 0,8–0,9), a w szczycie ataku jest ok. 9–10.

## Stwór w efekcie (Lodowy Feniks, `swiat/atak_feniksa`)
- **Pióra to osobne części** z jednej siatki, ustawiane co klatkę (`BulkMoveTo`): ok. 270 piór i cała reszta to ok. 1,5 ms na klatkę. Pełne (`Transparency` 0) nie migoczą przy sortowaniu; zamiast blednąć rosną i maleją.
- **Machanie:** ta sama fala biegnie od barku do czubka z opóźnieniem 0,65 rad na staw, a pióra biorą kąt sprzed 0,09 s.
- **Ogon i smugi** licz z toru sprzed chwili (`rama(t − q)`), wtedy same układają się w łuk.
- **Obrót wzdłuż toru:** grzbiet liczony wprost ze stałego kierunku „w górę” odwraca stwora, gdy lot jest do niego równoległy (skok o 28 studów, niewidoczny na zdjęciach). Nieś go wzdłuż toru i zapisz w tablicy.
- **Skoki znajduj liczbą:** druga różnica położeń części co 1/60 s przez całą pętlę. Zdjęcia ich nie pokażą.
- **Tysiące drobin** to jedna siatka z okruchami, w ruchu tylko obrót i skala.
- **Kamera:** `pylDo` działa tylko w Play, więc tam moduł ustawia `CurrentCamera`.
- **Gładka podłoga** odbija lampę pionową kreską, widoczną dopiero na filmie. Dawaj `Plaster`.

## Broń, portal i rozdarcie (Abyssal Reaper, `swiat/atak_otchlani`)
- **Ślad cięcia licz z toru broni:** wiersze siatki to kąt ostrza teraz i w poprzednich chwilach. Na początku zamachu zwężaj go do zera, inaczej widać uciętą ściankę.
- **Kosa z portalu:** nieprzezroczysta broń rusza zza czarnej tafli i przechodzi przez nią, więc wyłania się sama. Wychodzi pod kątem ok. 50°; ostrzem prosto w kamerę widać tylko kreskę.
- **Płaską broń przechylaj płazem do kamery** przy zamachu i po cięciu. W samym cięciu leży w jego płaszczyźnie.
- **Ręka sięga do drzewca** najkrótszym obrotem (`CFrame.fromRotationBetweenVectors`). Oś dobierana warunkiem przeskakiwała o 180°.
- **Rozdarcie:** brzeg z szerokich zatok, średnich załamań i kilku długich kolców. Wnętrze ma własny, wygładzony brzeg i łagodną zmianę barwy; losowe kolumny dają prążki.
- **Płomienie i macki** to te same języki co pioruny (`Siec:piorun` z `profil` w `Klocki.luau`), tylko z falą biegnącą ku czubkowi.
- **Czerń widać dopiero na jaśniejszym tle** i z fioletowym brzegiem.

## Postać, piłka i film z przezroczystością (Prism Overdrive, `swiat/atak_pryzmatu`)
- **Przezroczysty film:** `szkic_vfx.py alfa <efekt> <wyniki> 0 <koniec> 60` robi każdą klatkę na czarnym i szarym tle, a krycie liczy z różnicy. Światło i szkło wychodzą półprzezroczyste, bez zielonych brzegów. Z klatek PNG ffmpeg składa ProRes 4444 i czystą wersję na `#00FF00`.
- **Warunek:** efekt bez `ParticleEmitter` (sama funkcja czasu), a tło w `Studio.luau` czyta atrybut `TloKolor`. Emiter dałby na obu tłach inne cząstki.
- **Zginanie kolana:** kierunek kolana to ćwierć obrotu od osi nogi w płaszczyźnie kroku. Stały kierunek „do przodu” przeskakuje, gdy noga idzie w górę.
- **Obiekt z dwoma czubkami** (kryształ) wybiera czubek raz, w chwili dokowania. Wybór w każdej klatce daje nagły obrót o 180°.
- **Kopnięcie ma być czytelne:** ręce z dala od nogi, błysk mniejszy od pryzmatu, a obręcze pękają w miejscu i nie lecą za piłką.
- **Jedna prawdziwa piłka:** pełna i nieprzezroczysta. Złudzenia są półprzezroczyste, mniejsze i mają własne tory.
- **Odłamki w kadrze:** lecące ku kamerze wypadają dołem. Miękki limit w układzie kamery (`wKadrze`) zatrzymuje je przed brzegiem.

## Wstawka z nazwą ataku (jak w anime, `Wstawka.luau` w `swiat/atak_pryzmatu`)
- **Nie wydłuża ataku** (Paweł, 24.12): leci równolegle z zamachem na skośnej planszy, tam gdzie akurat nic się nie dzieje. Zawodnik i pryzmat są cały czas widoczne.
- **Kończy ją kopnięcie:** plansza pęka w tej samej chwili co pryzmat i odsłania bramkę na lot piłki.
- **Znaki to siatki, nie `TextLabel`:** `napis.py` zamienia font (Reggae One, licencja OFL) na trójkąty. Trzy warstwy: lico, jasna i ciemna obwódka.
- **Układ kamery:** x i y w połowach wysokości kadru, każda warstwa na swojej odległości. Napisy dopasowują się do proporcji ekranu.
- **Bez maski:** linie pędu lecą wzdłuż brzegu planszy, więc nigdy go nie przecinają. Zbliżenie to druga kopia postaci, bez nóg i dłoni.
- **Biel liter przygaś** do ok. 0,78 i osłab bloom na czas napisów. W Edit wyglądały dobrze, a w Play poświata zjadała obwódkę.
- **Nagrywanie miesza w podglądzie:** `play`, `film` i `alfa` przejmują okno. Uprzedź człowieka, a po przerwaniu przywróć `Tempo` = 1 i skasuj `TloKolor`.

## Kotek z gry, pęknięte powietrze i kopuła (Sonic Fracture, `swiat/atak_dzwieku`)
- **Kotek 1:1 z gry:** `kot_dane.py` bierze bryły z `swiat/postacie/koty_wg_rzutow.py` i zapisuje je jako siatki na kościach (`DaneKota.luau`). Strój dokłada się w tym samym pliku. Do zbliżenia na planszy skopiuj gotowe siatki, nie buduj drugi raz.
- **Krótkie nogi:** kopnięcie robi biodro (podskok) i szeroko rozrzucone ręce. Ciało obróć ok. 35° ku kamerze, inaczej przy strzale widać tył głowy.
- **Stopa jednym kątem:** `CFrame:Lerp` przy obrocie bliskim 180° wybiera raz jedną, raz drugą stronę i stopa przeskakuje.
- **Pęknięte powietrze:** trzy pierścienie po 11 tafli o wspólnych, poszarpanych wierzchołkach. Każda ma jasny brzeg i słabe wypełnienie, rusza później im dalej od środka.
- **Kopuła:** półkula z tafli o różnym kryciu, a obrys to osobny krąg zawsze przodem do kamery. Bez niego brzeg ginie.
- **Odbicie w posadzce:** lustrzana kopia scenerii pod półprzezroczystą podłogą.
- **Tło ciemniejsze niż efekt:** na bladym fiolecie białe tafle i fale znikały.
- **Rozmiar siatki** wyznaczaj trójkątami o zerowym polu w narożnikach. Jeden długi trójkąt widać na nieprzezroczystej części jako czarną kreskę.

## Ogniste duchy, łapa i odcisk (Nine Lives, `swiat/atak_dziewieciu_zyc`)
- **Jeden bohater przez cały efekt:** dziewięć duchów krąży, wpada do piłki, leci jako ogony, składa się w odcisk i wraca do kota. Dzięki temu pętla zamyka się sama.
- **Kolejność przezroczystych części** zależy od środka części, nie od jej kształtu. Podłodze daj środek bardzo daleko za sceną, a płomieniom za łapą środek za nią (`Siec.nowa(polowa, prz)`). Inaczej zasłaniają to, co jest przed nimi.
- **W jednej siatce** o kolejności decyduje kolejność ścian. Gdy twarz ducha znika, odwróć kolejność trójkątów.
- **Ogony z samych `Beam` są blade.** Pełny kolor dają płomienne taśmy w siatce, a wstęgi zostają jako słaba poświata.
- **Długość ogona** ogranicz czasem od kopnięcia. Bez tego ogon sięga przed start i rysuje pajęczynę.
- **`LightEmission` warstwy** (`le`) 0,55–0,8 zamiast 1 zachowuje czerwień i pomarańcz na granatowym niebie.
- **Szalik z klocków:** stała długość ogniw i małe opóźnienie (0,012–0,040 s na ogniwo). Przy większym ogniwa odwracają się, gdy kot odskakuje do tyłu.
- **Strój jaśniejszy niż tło:** granat z arkusza ginął na nocnym niebie i kot wyglądał, jakby nie miał tułowia. Pomógł jaśniejszy niebieski.
- **Film zaczyna się teraz od t = 0** (`szkic_vfx.py film`), więc mierzony szew to prawdziwy szew pętli, a czas największej zmiany jest poprawny.

## Tusz, papierowy świat i smok (Inkborn Dragon, `swiat/atak_tuszu`)
- **Jasna scena:** czarny tusz widać tylko na jasnym tle. Poświaty dodające światło giną w bieli, więc dostają `LightEmission` ok. 0,25, a bloom ma wysoki próg (1,9).
- **Zmiana stylu świata:** każdy element scenerii ma dwie barwy, zwykłą i papierową. Dwa promienie (`Sceneria:ustaw(papier, kolor)`) rozlewają papier od piłki i oddają kolory od bramki.
- **Ciało jako wstęga pędzla:** jedna żywa siatka wzdłuż toru. Włosie i przetarcia robi krycie wierzchołków, a łuski to druga siatka bliżej kamery (`Cielsko.luau`).
- **Głowa smoka** to trzy stałe siatki z generatora (`smok_dane.py`). Grzywę i wąsy pokazuj dopiero, gdy głowa ma ok. 1/3 wielkości, bo wcześniej wyglądają jak splątane włosy wokół piłki.
- **Rozbryzg to nie jeż:** równe, proste promienie wyglądają jak kolce. Tusz daje plama z kroplami na końcach promieni, drobne krople wokół i mało długich strug, które skręcają się w haczyk i opadają.
- **Czerwień tylko jako akcent.** Duża czerwona plama w bramce czyta się jak krew.
- **Pieczęć z arkusza:** czerwony znak odrysowany z obrazka na trójkąty (`smok_dane.py pieczec`), bez wgrywania grafiki.
- **Długa nazwa na planszy:** `Wstawka.luau` zwęża nazwę i czytanie do szerokości planszy. We wcześniejszych szkicach tego nie ma.
- **Próba bez zatrzymywania Play:** `execute_luau` w `Edit` działa także w trakcie Play. Moduł w `ServerStorage` da się wtedy policzyć (błędy, czas klatki, skoki ruchu), ale zrzut z Edit wymaga zatrzymania Play.

## Zatrzymany czas, echa i cofanie (Zero Hour, `swiat/atak_czasu`)
- **Cofanie bez osobnej animacji:** piłka, siatka, włócznia, kawałki tarczy i iskry liczą się z czasu świata `tau(t)`, a nie z `t`. Po drugim kliknięciu `tau` maleje i wszystko samo wraca tą samą drogą. Kotek, plansza i kamera liczą się ze zwykłego `t`.
- **Łagodny koniec cofania:** piłka musi ruszać od zera (droga ~ x^1,25), a `tau` ma zwolnić przed chwilą kopnięcia. Inaczej wracająca piłka staje jak wryta.
- **Efekty jednorazowe** (drżenie, zgniot, gwiazda promieni) wyłącz przy cofaniu, bo odtworzone wstecz wyglądają jak błąd.
- **Smugi zmieniają stronę:** ogon piłki i ślady kawałków biorą znak od kierunku `tau`.
- **Pętla zamyka się sama:** po cofnięciu piłka jest tam, gdzie zaczynała. Liście i ptaki mają własną krzywą czasu, która kończy się w punkcie startu.
- **Zatrzymany świat:** dwie barwy każdego elementu i fala po posadzce, jak w Inkborn Dragon. Liście i ptaki pytają o barwę w swoim miejscu: `Sceneria:stan(p)`.
- **Echa postaci:** ten sam kod kotka z siatkami w złocie (Neon, krycie ok. 0,6), pozą z chwili kopnięcia i sztywnym przestawieniem całej pozy (`P:echo`). Rozstaw je z dala od siebie i od planszy, bo za głową kotka znikają.
- **Pękająca tarcza:** kawałki to gotowe siatki ze środkiem ciężkości w zerze, a ich położenie to wzór od sekund po pęknięciu (`Zegar.miejsce`). Rama rusza się mało, więc nadal czyta się jako zegar. Tył płyt ma inną barwę (mosiądz), dzięki czemu obrót widać.
- **Długi przedmiot w locie** (włócznia) prowadź bokiem do kamery i obróć płaską stroną do niej. Lot w głąb kadru skraca go do kropki.
- **Światło na jasnym niebie:** zamiast `Beam` użyj tarczy z siatki Neon z kryciem gasnącym ku brzegowi (`S.luna`). Zwykłe krycie widać też na jasnym tle.
- **Żywą siatkę dziel według czasu ruchu.** Zmiana jednego wierzchołka wysyła do karty graficznej całą siatkę. Łańcuszek zegarka, który rusza się zawsze, w jednej siatce ze wszystkimi smugami dawał ok. 40 ms na klatkę w szczycie, a po podziale na pięć siatek ok. 23 ms.
- **Lampa z dużym zasięgiem** odbija się na płaskich ścianach postaci: czarne oczy szarzeją. Skróć `Range`, żeby nie sięgała kotka.

## Pojedynek dwóch umiejętności (kotek bramkarz, `swiat/pojedynek_bramkarz`)
- **Jeden moduł, dwa zakończenia:** o wyniku decyduje nazwa modułu (`PojedynekObrona`, `PojedynekGol`), a oba przyciski w pokazie wskazują ten sam folder. Do chwili pęknięcia plansz wszystko liczy się tak samo, więc widz nie zna wyniku.
- **Jedna krzywa sił rządzi wszystkim:** z tabeli `SILA` biorą się cyfry, położenie krawędzi, drżenie i głowa smoka. Cyfry i plansze nie mogą się wtedy rozjechać.
- **Przepychanie nie może iść w jedną stronę.** Najpierw przeważa ten, kto na końcu przegra, potem jest remis i dopiero wtedy szybkie zepchnięcie. Krawędź rusza się zrywami, a między nimi stoi i drży.
- **Przegrywająca plansza wyjeżdża razem z napisami,** a zostaje na niej sama liczba. Zero trzymaj na ekranie co najmniej 0,3 s, zanim plansza pęknie.
- **Liczby:** zawsze jedna cyfra po przecinku i litera (`98.4K`), odświeżane 24 razy na sekundę. Przy szybszej zmianie zlewają się na telefonie.
- **Jeden znak, jedna siatka:** trzy warstwy litery (cień, obrys, wnętrze) sklejone w siatkę potrzebują prawdziwego odstępu w głąb, około 0,006 studa. Inaczej migoczą.
- **Gdy plansze zasłaniają cały kadr, scena pod nimi nie jest liczona** (`Starcie.zakryte`). To oszczędza najwięcej czasu, a skok smoka i łapy na nowe miejsca wypada wtedy, gdy ich nie widać.
- **Dwa kontrasty naraz:** tusz jest czarny, matowy i postrzępiony, a obrona złota, gładka i okrągła. Po samym kształcie widać, czyja to część ekranu.
- **Nazwa pada od razu przy starcie umiejętności** (prośba Pawła z 24.12.2026), na wąskim skośnym pasie z kopii tych samych siatek co w starciu (`Starcie:_zapowiedz`). Pas ląduje tam, gdzie nic się nie dzieje: strzelec u góry z lewej, bramkarz na dole z prawej. Czytelny co najmniej 1,4 s.
- **Szew sprawdzaj liczbowo:** porównaj położenia części w 15,98 i 0,01 s z różnicą sąsiednich klatek. Ogon i uszy kotka mają własny okres (9,4 s) i w innej długości pętli skaczą, dopóki nie przeskalujesz im czasu.
- **Obrona potrzebuje zbliżenia.** Bramkarz jest mały, więc kamera dojeżdża do niego na czas chwytu, a piłka zostaje przed rękawicami, nie za głową.

## Woda jak zabawka i druga para umiejętności (Tidal Claw, `swiat/pojedynek_fala`)
- **Nowy pojedynek z gotowych klocków:** plansze, bramka, kot i kamera zostały z pierwszego. Nowe były strój, moduł wody i oba zakończenia. Chwile w `Czas.luau` trzymaj te same, wtedy pasuje też układ dźwięku.
- **Gruba, błyszcząca woda** to nieprzezroczyste bryły z rysowanym światłem w wierzchołkach (ciemny spód, jasny brzeg, ostry biały odblask), a nie przezroczyste siatki. Nie migocze i nie zależy od kolejności rysowania.
- **Rozbryzg:** płaskie strugi wyglądały jak pióra, a cienkie rurki jak macki. Zadziałały kule i grube łzy z okrągłym końcem, które opadają łukiem.
- **Luźne krople muszą być jaśniejsze od fali,** inaczej giną na nocnym niebie.
- **Duży kształt znika w jednej klatce?** Para i krople muszą już być na miejscu ok. 0,2 s wcześniej, bo inaczej zostaje puste niebo.
- **Żart potrzebuje miejsca.** Dziewięć duchów na ogonach komety zlewało się w plamę. Na 0,4 s kometa zwalnia, a duchy rozchodzą się w wachlarz i rosną o połowę. Dopiero wtedy widać położone uszy.
- **Napis wyniku zasłania lewy górny róg,** więc to, co ma być widać po obronie, prowadź pod nim.
- **Bramkarz tyłem do kamery:** przy ruchu w bok wystarczy obrót ciała ok. 40° i głowa skręcona ku widzowi. Przy 65° widać tylko tył głowy.
- **Krótka łapa kota nie sięga nad głowę.** Uniesioną pięść odchyl w bok, od strony środka kadru, i lekko wydłuż.
- **Kopia siatki po zmianie rozmiaru** skaluje się drugi raz. Najpierw zrób kopie, potem ustaw `Size`.
- **Położone uszy to nadal dwa osobne trójkąty.** Zlane z czołem i z równymi strużkami wody pod brodą dawały meduzę w kapeluszu. Pomogły: okrągłe czoło między uszami, wnętrze ucha, wąsy i nierówne krople. Sylwetkę oglądaj w rozmiarze z filmu, nie tylko na zbliżeniu.

## Zanim efekt trafi do gry
- Szkic ma w szczycie ok. 170 włączonych `Beam`. To za dużo na telefon: zetnij do budżetu ze `SKILL.md`, zaczynając od iskier i podwójnych warstw.
- Sprawdź kolory na jasnej krainie. Ciemne tło szkicu schlebia każdemu efektowi.
- Dobierz efekt do drabiny rzadkości. Pełny zestaw warstw to poziom legendarny.

## Lista kontrolna
- [ ] Każdy element rusza się po swojemu, także w spoczynku.
- [ ] Fazy zachodzą na siebie, a obiekty przechodzą między nimi bez znikania.
- [ ] Wszystko rodzi się i gaśnie od zera i do zera.
- [ ] Jest jeden kształt, który pamięta się po obejrzeniu.
- [ ] Światło i bloom mają szczyt w tej samej chwili co trafienie.
- [ ] Obejrzane w Play klatka po klatce i w normalnym tempie.
- [ ] Szew pętli zmierzony.

## Dźwięk do efektu (`swiat/strzaly_dzwiek`)
- Chwile dźwięków bierz z kodu animacji (U1, U2, tabela `MAPA` kotka, wzór odbić piłki), nie z filmu. Nagranie wyprzedza czas animacji o 50–70 ms i trzeba to zmierzyć.
- Uderzeniom z generatora dorób składowe 100–1400 Hz, bo telefon nie gra basu. Tuż przed kopnięciem i golem ścisz wszystko, co gra.
- Cofanie czasu i narastanie to najprościej ten sam dźwięk puszczony wspak.
- Głosy zwierząt: Seed Audio 1.0. Uderzenia, szkło, ogień, tykanie: Mirelo SFX 2.0. Zasady i kolejność poleceń: `swiat/strzaly_dzwiek/README.md`.
