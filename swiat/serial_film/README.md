# Serial „The Gate Took My Dad” — film animowany w Blenderze z kodu

Odcinek 1: 59,5 s, 16 ujęć. Odcinek 2: 69,2 s, 18 ujęć. Odcinek 3: 82 s, 20 ujęć. Odcinek 4: 82,4 s, 18 ujęć. Pion, 24 klatki/s. Modele, ruch, światło i kamera są w kodzie, więc każdą poprawkę da się powtórzyć co do klatki.
Scenariusz: `B&C/Marketing/Serial — Dad Went to Get Milk (scenariusz, propozycja).md`. Metoda i lekcje: `B&C/Marketing/Filmy w Blenderze — jak je robimy.md`.
Klatki, dźwięk i gotowy film leżą poza repozytorium: `%LOCALAPPDATA%\BlockyCrycket\marketing\` (`film/serial/`, `muzyka/s1e1/`, `lektor/s1e1/`, `efekty/s1e1/`).

## Kolejność pracy
```
python -B swiat/serial_film/dzwiek1.py                                   # 1. ścieżka dźwiękowa z planu (musi być pierwsza)
sh swiat/serial_film/proby.sh <katalog> "4:1,45,100" "9:75"              # 2. klatki próbne wybranych ujęć (sekundy)
ROZM=270x480 PROBKI=6 GEST=0.3 sh swiat/serial_film/render.sh <katalog>   # 3. podgląd ruchu całości (ok. 6 min)
sh swiat/serial_film/render.sh <katalog> [ujęcia…]                       # 4. pełny render (ok. 2–3 h na RTX 4060), dorabia brakujące klatki
ODC=4 python -B swiat/serial_film/kolejka.py <katalog> --probki 20 --ostre 36:15,17,18   #    albo: ten sam render małymi partiami, gdy kartą dzielą się inne sesje
python -B swiat/serial_film/kontrola1.py <katalog>                       # 5. braki, czarne klatki, skoki jasności, plansze do przejrzenia
python -B swiat/serial_film/montaz1.py <katalog> <film.mp4>              # 6. obróbka koloru, napisy, dźwięk
```
Odcinek 2: te same polecenia z `ODC=2` na początku (`proby.sh`, `render.sh`, `kolizje1.py`, `kontrola1.py`), a do tego `dzwiek2.py` i `montaz2.py`. Lista ujęć do `render.sh`: `1 2 … 12 19 13 … 18` (`u19` to druga część ujęcia 12).
Odcinek 3: tak samo z `ODC=3`. Kolejność ujęć: `1 … 13 23 14 15 24 16 17 25 26 18 27 28 19 29 20`; `u23`–`u29` to dalsze części ujęć 13, 15, 17, 17, 18, 18 i 19, a ich klatki trafiają do folderu ujęcia głównego. Próbki: zbliżenia slime'a (2, 4, 5, 25) 40, ujęcie 16 — 24, ujęcie 14 — 20, reszta 18.
Odcinek 4: tak samo z `ODC=4`. Kolejność ujęć jest w `odcinek4.KOLEJNOSC`: `1 21 2 3 4 29 5 6 7 22 23 8 9 10 24 11 12 28 13 25 26 14 27 15 16 17 18`; numery od 21 to dalsze części ujęć 1, 7, 7, 10, 13, 13, 14, 12 i 4. Dwie wersje ostatniej planszy: `montaz4.py … --gra` dokłada „CatCraftia · on Roblox” (tylko gdy gra jest publiczna).

Odcinek 6: tak samo z `ODC=6`. Kolejność ujęć w `odcinek6.KOLEJNOSC`; numery od 22 to dalsze części ujęć głównych.

Jedno ujęcie od nowa: usuń folder `uNN` i puść `render.sh` z numerem ujęcia.

## Pliki
| Plik | Co robi |
|---|---|
| `blender.py` | uruchamia Blendera bez okna, we wspólnej kolejce karty graficznej |
| `film.py` | siatki, futro z włosów, materiały, krzywe ruchu, zapis klatek kluczowych |
| `kot.py` | Crycket, babcia, tata: ciało, futro, powieki, źrenice, brwi, szczęka, ogon, stroje; poza = słownik kątów |
| `gra.py` | aktor z bezwładnością (szalik, ogon, uszy), marsz bez ślizgania, dłoń do punktu, kamera, pył, dym, łapa zza bramy |
| `rezyser.py` | scena, kamera, światła, mgła, ustawienia renderu |
| `plan_brama.py`, `plan_pokoj.py` | dwa plany zdjęciowe: plac z bramą i dom babci |
| `czasy1.py`, `odcinek1_lata.py` | chwile zdarzeń wspólne dla obrazu, napisów i dźwięku |
| `odcinek1.py` | ujęcia (`u1`…`u17`; `u17` to druga część ujęcia 13) |
| `dzwiek1.py` | plan dźwięku → `tools/marketing/sciezka.py` |
| `montaz1.py` | poświata, krzywa, chłodne cienie, winieta, ziarno, napisy zgrane ze słowami, tabliczki |
| `czasy2.py`, `dzwiek2.py`, `odcinek2.py`, `montaz2.py`, `okladka2_kadr.py` | to samo dla odcinka 2; napisy i korekcję barw bierze z `montaz1.py` |
| `rekwizyty2.py` | leśny slime (przeciskanie, mowa, poświata), pęknięta deska, gwoździe, młotek, Rock on a Stick, talerz z napisem, namiot z kołdry |
| `tusz.py` | surowa klatka filmu → rysunek tuszem na papierze: „rysunki taty” do odcinka 6 i wspomnienie w 9; bez karty, ok. 1 s na rysunek |
| `sklej.sh` | łączy kawałki filmu (`montazN.py … --od … --do …`) klatka w klatkę i dokłada całą ścieżkę dźwiękową; dzięki temu montaż idzie już w trakcie renderu |
| `odsluch.py`, `odsluch2.py`, `odsluch3.py`, `odsluch4.py` | film do odsłuchu: dźwięk i opis ujęcia na ekranie, zanim powstanie obraz; `odsluch.py` jest wspólny |
| `czasy3.py`, `dzwiek3.py`, `odcinek3.py`, `montaz3.py`, `okladka3_kadr.py` | odcinek 3: chwile zdarzeń, dźwięk, ujęcia, montaż i kadr okładki |
| `rekwizyty3.py` | Strażnik Gaju z brył, wygryzione wrota, świece, las za bramą, oko w dziurze, pranie babci, druty |
| `czasy4.py`, `dzwiek4.py`, `odcinek4.py`, `montaz4.py`, `okladka4_kadr.py` | odcinek 4; walka idzie na siatce 150 uderzeń na minutę (`TAKT`) |
| `rekwizyty4.py` | cierniowy wilk z gry jako aktor na czterech łapach (futro, ciernie, żywe oczy), włóczka, która rozwija się i zaciska (`wloczka_klatka`, `petla_klatka`), sweter na trzy głowy, okulary, skrzynia, zdjęcie |
| `proba_wilk.py`, `proba_rek4.py`, `zdjecie4.py` | plansze próbne wilka i rekwizytów oraz zdjęcie rodziców jako obraz |
| `czasyk1.py`, `dzwiekk1.py`, `odcinekk1.py`, `montazk1.py` | krótki film „NOT Mittens” (13 s w pętli, odpowiedź na komentarz): te same narzędzia z `ODC=k1`; dźwięk z gotowych już głosów i muzyki odcinka 2, dymek z komentarzem rysuje montaż |
| `czasyk2.py`, `planety.py`, `odcinekk2.py`, `montazk2.py`, `dzwiekk2.py` | krótki film „Two Earths” (20 s w pętli, trend z drugą Ziemią na niebie; odłożony 28.12 jako zbyt bliski serialowi), `ODC=k2`: wielkie planety z klocków, zoom z kosmosu na próg domu w jednym ujęciu (`lot`), druga planeta do góry nogami, struga mleka między światami, nowa kocia rodzina (palety `syjam`, `syjam_tata` w `kot.py`); w pliku są tylko efekty, piosenkę dodaje człowiek w aplikacji |
| `czasyk3.py`, `laser3.py`, `odcinekk3.py`, `montazk3.py`, `dzwiekk3.py` | krótki film „They waved back” (38 s, trend z dwoma światami, historia Karola bez happy endu), `ODC=k3`: dwa światy spadają na siebie i pęka między nimi ogień (`u0`, `odlamki`, `szew`, `plonaca_atmosfera`), działo z laserem, fala uderzeniowa i pęknięcia jak lawa (`maszyna`, `wiazka_klatka`, `fala`, `pekniecia`), dźwignia, która odłamuje się w łapach, kamera od podwórka przez kosmos do drugiego podwórka (`lot`), machanie (`macha`), peleryna liczona jako płótno (`Peleryna`), rozpad postaci na świecące klocki od stóp do głowy (`rozpad`, `klocki_z_kotow`), planeta z 2356 klocków, która się dopala (`planeta_klocki`, `klocki_w_proznie`), pierścień z jej resztek (`pierscien_klockow`); nowe palety w `kot.py`: `bohater`, `ona`, `czarny`, `bura`; jeden rozbłysk na cały kadr dokłada montaż (`biel`); `dzwiekk3.py --muzyka <plik> --od 117.9` składa wersję do odsłuchu z piosenką od podanej sekundy (utworu nie ma w repozytorium) |
| `czasy5.py`, `rekwizyty5.py`, `odcinek5.py`, `dzwiek5.py`, `odsluch5.py`, `montaz5.py`, `okladka5_kadr.py` | odcinek 5: kuźnia, kowal, bęben rzadkości, miecz z deski, włóczka jako lina, drzewo z drzwiczkami. Efekty liczy `dzwiek5.py` (bez kredytów), a brakujące głosy pomija i wypisuje, więc ścieżkę da się sprawdzać przed nagraniem |
| `czasy6.py`, `rysunki6.py`, `atlas6.py`, `rekwizyty6.py`, `odcinek6.py`, `dzwiek6.py`, `odsluch6.py`, `montaz6.py`, `okladka6_kadr.py` | odcinek 6: wnętrze pustego drzewa oklejone rysunkami. `rysunki6.py` robi z klatek odcinków 1–5 rysunki tuszem, `atlas6.py` składa je w jeden obraz, żeby setki kartek miały jeden materiał; montaż dokłada okrągłą maskę lunety i licznik DAY |
| `krotki5.py` | krótki film „3 wolves vs my grandma…” (16,6 s) z gotowych klatek odcinka 4: nowe cięcia na uderzeniach muzyki, tytuł przez cały film, tabliczki LV. 8 i LV. 99, własny miks; bez Blendera, ok. dwóch minut |
| `kolejka.py` | render partiami po kilkadziesiąt klatek w kolejności filmu: między partiami wchodzą inne sesje, plik `<katalog>.STOP` wstrzymuje, `%TEMP%\studio_play.flag` ustępuje próbie w Studio, a `--gdy-wolny 5` (z `--partia 12`) liczy tylko wtedy, gdy od 5 minut nikt nie ruszył myszy ani klawiatury, więc render można zostawić na dzień; każda partia czyta skrypt od nowa, więc dalsze ujęcia można poprawiać w trakcie; klatkę do powtórki wystarczy skasować |
| `spakuj.py` | po publikacji odcinka: klatki PNG → prawie bezstratne wideo, z porównaniem każdej klatki z oryginałem; `--usun` zwalnia miejsce (ok. 3–5 GB na odcinek), `--rozpakuj` odtwarza klatki do ponownego montażu |
| `ostrosc1.py` | ostrość każdej klatki wobec sąsiednich, a z `--film <gotowy.mp4>` każdej klatki filmu wobec jej PNG: znajduje klatkę podglądową w montażu, rozmycie z szarpnięcia i straty kompresji; ok. pół minuty na odcinek, bez Blendera |
| `urwane.py` | po złożeniu ścieżki: kwestie urwane w pół słowa i dźwięki, które kończą się przed swoim czasem |
| `kontrola1.py`, `tablica.py`, `proby.sh`, `render.sh` | sprawdzanie i render; `kontrola1.py --film <gotowy.mp4>` pilnuje, żeby po sklejeniu kawałków każde cięcie wypadało w swojej klatce |
| `kolizje1.py` | wykrywacz przenikania brył bez renderu (10–70 s na ujęcie): puścić przed pełnym renderem; `widać n/m` = w ilu klatkach miejsce jest w kadrze i niezasłonięte, `--kl 5,9` wybrane klatki, `--gdzie` punkt w scenie; `--wlasne` = łapy postaci kontra jej własny pyszczek, broda i druga łapa; wiersz `NA WYLOT` = część ciała przechodzi przez deskę na drugą stronę, do poprawki, jeśli widać ją w kadrze (szalik, sznur i woda są pomijane) |
| `skoki1.py` | wykrywacz szarpnięć bez renderu (3–25 s na ujęcie): skok części ciała, rekwizytu albo kamery w jednej klatce, ślizgająca się stopa, zamarła głowa, bryła pojawiająca się w kadrze |
| `porzadek1.py` | szuka kluczy animacji podanych nie po kolei w czasie (skok w jednej klatce), bez renderu; od odcinka 5 |
| `oczy1.py` | czy widać twarze, bez renderu (10–40 s na ujęcie): oko ucięte krawędzią, zasłonięte pyłkiem, bronią albo łapą, oczy i pyszczek pod napisem |
| `podglad1.py` | podgląd ruchu całego odcinka na samym procesorze, gdy karta jest zajęta: małe klatki co trzy i jedna tablica na ujęcie (od odcinka 2) |
| `zamaluj.py` | usuwa małą rzecz z gotowych klatek bez renderu: Blender podaje, gdzie leży obiekt, OpenCV wypełnia to miejsce tłem; najpierw `--probnie <plansza.jpg>` |
| `okladka1_kadr.py`, `okladka1.py` | osobny kadr na okładkę (Blender) i tytuł na nim (Python) |

## Pułapki
- Blender 5.0 ma `numpy`, ale nie ma `scipy`, `cv2` ani `PIL`. Obróbka idzie zwykłym Pythonem.
- `kier=0` patrzy w −Y (na widza), `kier=180` na bramę. `glowa` dodatnia = głowa w tył, ujemna = broda do piersi.
- Znak kwaternionu pilnuje `film.nagraj`; inaczej rozmycie ruchu przekręca obiekt o cały obrót.
- Klęcząca babcia i kłódka, ogon taty i zamknięte wrota, Crycket i beczka przenikały się, choć na małym podglądzie nie było tego widać. Najpierw `kolizje1.py`, potem render.
- Głowa wciśnięta w dziurę: sprawdź, czy przy mocniejszym napieraniu nic nie wychodzi po drugiej stronie desek (odcinek 3: powieka i brew). Napiera pyszczek, więc głowa ma się lekko zadzierać, a nie pochylać.
- Przelot przez dziurę: kot z zadartą głową i ogonem w górze nie mieści się pod deskami, a skręt tuż za dziurą ciągnie tył ciała przez deski obok. Nurek z głową w osi ciała, lekkie spłaszczenie postaci i lot prosto, aż przejdą stopy. Ogon wzdłuż nóg (`nasada=-104`) i podnosi się ostatni, listek slime'a na czas przejścia leży (odcinek 3, ujęcia 6, 16 i 24).
- Napis, który kończy się dokładnie na cięciu, zostaje na jedną klatkę następnego ujęcia (czas cięcia jest zaokrąglany do klatki). Kończ go co najmniej 0,02 s wcześniej.
- Sama opuszczona górna powieka to mina senna, nie bojowa. Zacięta: obie powieki po trochu i mocny skos brwi (`oczy=dict(zamk=0.24, dol=0.30, zrenica=0.075)`, `brwi=(-0.02, -0.02, 34)`). Brwi niżej niż −0.05 chowają się pod powieką (odcinek 3, ujęcia 3, 13 i 23).
- Czubek drutu, miecza ani patyka nie może w kadrze kończyć się na oku postaci, nawet gdy w scenie jest daleko przed nim (odcinek 3, druty babci). Testy tego nie złapią, widać to dopiero na tablicach.
- Gdy odsuwasz postać od ściany, sprawdź, czy łapa nadal jej dosięga; skręt tułowia o 30° daje ok. 30 cm zasięgu.
- Testy na procesorze w trakcie renderu spowalniają kartę nawet o połowę. Robić je przed renderem.
- Ile próbek: futro, kamień i drewno wychodzą czysto przy 20 (ok. 5 s na klatkę 1080×1920 na RTX 4060), a 36 potrzebuje tylko przezroczysty slime z bliska i pajęczyna włóczki przed twarzą. Zanim ruszy cała noc, policzyć jedną partię i sprawdzić sekundy na klatkę.
- Postać, która mówi puentę, musi mieć buzię w kadrze: `oczy1.py` zgłasza „ucięte krawędzią kadru”, a to zwykle znaczy brak żartu, nie szczegół (odcinek 4, „…Bonk?”: osobne zbliżenie `u29`).
- Karta zajęta przez inną pracę: `BC_PROCESOR=1` pozwala puścić wykrywacze i małe klatki próbne (216×384) na samym procesorze.
- Kolejność testów przed pełnym renderem: `kolizje1.py` (przenikanie; drugi raz z `--wlasne`), `skoki1.py` (szarpnięcia), `oczy1.py` (twarze i napisy), na końcu `podglad1.py` i oglądanie tablic.
- Bryła z profilu obrotowego podanego z góry na dół ma ściany odwrócone do środka; `kolizje1.py` rozpoznaje to po znaku objętości.
- Pusta lista włosów (mała bryła przy małej gęstości) wyłączała Blendera; `film.futro` pomija taką bryłę.
- Kamera pod sufitem potrafi wejść w belkę: czarne klatki wyłapuje `kontrola1.py`.
- Kierunek czesania futra na twarzy ma się zmieniać płynnie (`np.interp`), nie skokiem (`np.where`): na granicy powstaje łysy pasek, widoczny dopiero w zbliżeniu (odcinek 4, babcia). Tak samo brwi: włosy krótsze ku środkowi, inaczej koniec robi się gwiazdką.
- Mocne kolorowe światło wychodzi z kamery białe. Kolor przywraca montaż (`montaz4.fiolet`), bez liczenia klatek od nowa.
- Tabliczki `THORN WOLF · LV. 8` stoją nad głowami; na wysokości oczu zasłaniały to, na co widz ma patrzeć.
- `BC_NISKI=1` puszcza montaż z niższym priorytetem: można składać gotowe kawałki obok renderu.
- Ślad ważny w jednym odcinku (krem na rękawie babci w 2) w zbliżeniu innego wygląda jak błąd. Przed renderem obejrzeć każde zbliżenie w pełnej wielkości i zapytać, czy widz wie, na co patrzy.
- Odwrót zdjęcia, papier i białe futro w ciepłym świetle wypalają się w korekcie barw: ujęcie ma wtedy własny wpis w `KOREKTA` (odcinek 4, ujęcie 15).
- Widok oczami postaci (odcinek 6, `schowaj_glowe`, `z_bliska`): ukryć całe ciało poza łapami, wycelować kamerę wyżej i ustawić `clip_start` na 0,12. Inaczej obiektyw siedzi w głowie i w kadrze są czarne bryły.
- Głowa kota ma ponad metr szerokości, a domyślny `clip_start` to 1,0: kamera co najmniej 2 m od głowy.
- Kartka z dwiema stronami i mokrym tuszem: połysk brać z tej strony, na którą patrzy kamera. Brany zawsze z przodu przebijał kreskowaniem przez napis na odwrocie; widać to dopiero w pełnej wielkości.
- Bryła, która przez całe ujęcie nie rusza się ani o włos, potrafi zniknąć na jedną klatkę przy rozmyciu ruchu (klapka, odcinek 6). Pomaga stały, niewidoczny ruch rzędu 0,05°.
- Postać w środku jednej wielkiej bryły (pusty pień) daje w `kolizje1.py` fałszywe trafienia; takie wnętrza są wyjęte z listy (`pien6`, `rysunki6`).
- Palec albo broń przy pyszczku prowadzić z boku, nie z góry: z góry zasłania oko, czyli całą minę.
- Punkty rekwizytu przypiętego do kości (pętla w pasie, odcinek 6) czytać wprost z jego danych: `matrix_local` tuż po nadaniu rodzica jest jeszcze nieprzeliczone i daje punkt przy ziemi.
- Jazda kamery po jasnych kartkach przy lampie potrafi przekroczyć 3 zmiany na sekundę w `blyski.py`, choć nic nie miga. Pomaga ciemniejsza korekcja samego początku jazdy (`montaz6.py`, wpis 104), a rysunki robią się przy tym czytelniejsze.
- Generator głosu potrafi urwać ostatnie słowo na pełnej głośności, a rozpoznanie mowy i tak je „dosłyszy” (odcinek 6, „Just like his father”). Po `dzwiekN.py` zawsze `urwane.py`: mierzy koniec każdej kwestii i wyłapuje dźwięki krótsze niż ich czas w planie. W prośbie do generatora dać po ważnym zdaniu jeszcze ciszę albo powtórzenie zdania i wyciąć to, które wybrzmiewa.
- `oczy1.py` czeka na 2,5 GB wolnej pamięci i milczy; przy zapchanym komputerze podać `--ram 0.5`.
