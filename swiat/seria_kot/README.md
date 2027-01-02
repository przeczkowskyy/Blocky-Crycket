# Seria „Day N of turning you into a cat”

Codzienny krótki film (pion 1080 × 1920, 15–25 s): gracz dostaje łapą w nos, znika w obłoku i wychodzi z niego kot w kolorach jego postaci. Pomysł, zasady i progi: `B&C/Marketing/Viral — co niesie filmy i nowa seria (propozycja).md` (D-362). Wszystko powstaje w Roblox Studio, bez kredytów; z zewnątrz jest tylko głos (dwa zdania, raz na zawsze).

## Gdzie co jest
- `awatary.luau` — szablony postaci graczy (tryb Edit): z listy w `wdroz.py` (darmowe rzeczy z katalogu Roblox) albo z nicka, który ktoś sam podał.
- `zrodla/Zmiana.luau` — awatar na scenie, kot w jego kolorach z jego włosami albo czapką, buzia („o”, język), obłok zamiany. Nowa postać = wpis w `Z.POSTACIE`.
- `zrodla/UjeciaKot.luau` — scenki. Ten sam układ co `Ujecia` zapowiedzi, więc nagrywa je ten sam skrypt. Skok z łapą na nosie liczy się sam (`miejscePstryku`), także dla innego wzrostu gracza.
- `zrodla/UjeciaKot2.luau` — film 2: „999 ping”, „robux beggar”, „emote spammer”. Zakończenie jest to samo co w filmie 1, więc `u06.mp4` kopiuje się z `ujecia\kot1\` do `ujecia\kot2\`.
- `zrodla/UjeciaWidz.luau` — scenki z widzami, którzy sami podali nick w komentarzu. Scenka 1: pizza ze swetra wyskakuje prawdziwa, a Crycket ją zjada. Nick stoi tylko w atrybucie szablonu awatara (`wdroz.py --nick <nick>=widz1`), a plan dnia z napisami leży poza repo (`%LOCALAPPDATA%\BlockyCrycket\marketing\seria_kot_nicki\`), żeby nicki nie trafiały do publicznej historii.
- `sprawdz_luau.py` — kontrola plików Luau bez Studio: domknięte bloki i nawiasy, nieznane nazwy.
- `efekty.py` — własne efekty dźwiękowe (obłok, wąchanie, przełknięcie, kroki, „szsz”, teleport, deszcz ryb, skrzypienie tabliczki), liczone w Pythonie. Liczba i czas ryb (`RYBY`) muszą się zgadzać z `U.p2` w `UjeciaKot2.luau`.
- `dni/dzienN.json` — plan dnia: tytuł, długości scenek, napisy, okładka i dźwięki z czasem liczonym od początku scenki.
- `montuj.py` — ścieżka dźwiękowa, napisy z kolorowymi emoji, twarde cięcia, okładka, arkusz klatek.
- Media poza repo: `%LOCALAPPDATA%\BlockyCrycket\marketing\` — `ujecia\kotN\`, `efekty\kot1\`, `lektor\kot1\`, `muzyka\kotN\`, `gotowe\kotN.mp4`.

## Polecenia
```
python -B swiat/seria_kot/efekty.py                                             # efekty (raz)
python -B swiat/seria_kot/wdroz.py --studio <id> --awatary [--nick <nick>]      # moduły i postacie do miejsca filmowego
python -B swiat/zapowiedz_film/nagraj.py 1 --studio <id> --modul UjeciaKot --stopklatki "1:0,1:0.72,1:1.3" --plansza kot_u1.jpg
FILM_MODUL=UjeciaKot python -B swiat/zapowiedz_film/kolizje.py <id> 0.08 6 "1:0.72"      # przenikanie brył (Play musi trwać)
FILM_MODUL=UjeciaKot python -B swiat/zapowiedz_film/migotanie.py <id> 0.02 40 "2:0.5"    # migotanie ścianek
python -B swiat/zapowiedz_film/nagraj.py 1-6 --studio <id> --modul UjeciaKot --skala 0.5 --rozbieg 6 --jakosc --wyj <marketing>/ujecia/kot1
python -B swiat/seria_kot/montuj.py swiat/seria_kot/dni/dzien1.json             # ścieżka, montaż, okładka, arkusz
python -B swiat/seria_kot/sprawdz_luau.py swiat/seria_kot/zrodla/*.luau         # kontrola plików bez Studio
```

## Następny dzień krok po kroku (ok. 1–1,5 h, bez kredytów)
1. **Żart:** jedna zamiana na scenkę i jeden powód, dla którego kot jest inny niż poprzednie („jego włosy jeszcze się wczytują”). Ostatnie zdanie to zawsze „Comment your username. You're next.”.
2. **Postacie:** wpis w `wdroz.py` (`--awatary`) albo `--nick <nick>`, gdy ktoś sam podał nick; wpis w `Z.POSTACIE` z kolorami i znakiem szczególnym (włosy, czapka, plecak).
3. **Scenki:** nowy `UjeciaKotN.luau` na wzór filmu 2 (`U.czasy`, `SWIATLO`, `GLEBIA`, jedna funkcja na scenkę); zakończenie kopiuje się z filmu 1.
4. **Kontrola obrazem:** stopklatki z `--postoj 2.5`, potem `kolizje.py`, `migotanie.py`, nagranie, arkusz z gotowego pliku co 0,25 s.
5. **Montaż:** `dni/dzienN.json` i `montuj.py`; opisy na TikToka i Instagram do folderu z filmem, klip do kolejki w panelu.

## Dużo osób w jednym filmie (od Day 3, 31.12.2026)
Karol: „Musimy na jednym filmiku zrobić więcej niż jedną osobę, około 10”. Osoby stoją w kolejce, rudy kot skacze im po głowach, każde lądowanie to obłok i nowy kot, na końcu wspólne zdjęcie na trybunie. Kolejny dzień to nowy prywatny plik z osobami i nowe zdanie „Day four…”.

- `zrodla/UjeciaDzien.luau` — scenki 1–2 to jeden ciągły przejazd (dzielony w 6,3 s, bo nagrywarka Studio zapisuje najwyżej 30 s), 3 to zdjęcie grupowe, 4 to samo zdjęcie na okładkę. Czasy lądowań `U.lad` muszą się zgadzać z `LAD` w `plan_dnia.py`. Własny żart kota to pole `gag`.
- `wdroz.py --osoby <plik.json>` — awatary z listy (kolejność, kolory kota, żart, rzeczy do usunięcia: broń, krew, cudze logo). Plik leży poza repo, w `seria_kot_nicki\dzienN\osoby.json`.
- `plan_dnia.py` — sam układa plan dnia: licznik „3 / 10”, dźwięk każdego lądowania, tytuł, okładkę.

```
python -B swiat/seria_kot/wdroz.py --studio <id> --osoby <prywatny>/osoby.json
python -B swiat/zapowiedz_film/nagraj.py 1-4 --studio <id> --modul UjeciaDzien --skala 0.5 --rozbieg 6 --jakosc --wyj <marketing>/ujecia/kotN
python -B swiat/seria_kot/plan_dnia.py --dzien N --osoby <prywatny>/osoby.json --folder kotN --lektor <wav> --koniec <wav> --wyj <prywatny>/plan.json
python -B swiat/seria_kot/montuj.py <prywatny>/plan.json
```

Od Day 4 (1.01.2027) koszulki kotów mają szczegóły, bo widz napisał „You got my shirt wrong”. Wszystko siedzi w opisie osoby (`kot` w prywatnym pliku):
- `detale` = paski i łatki na piersi `[x, y, szerokość, wysokość, kolor, obrót]` (układ widza, pierś 1,42 × 0,91), `nadruk` = napisy `[tekst, x, y, wysokość, kolor, obrót]`, `kaptur` = kolor kaptura. Napis prawdziwej marki zamieniamy na nasz („MEOW”), a nie zdejmujemy całej koszulki.
- `poprawka: true` przy pierwszej osobie: film zaczyna smutny kot z poprzedniego dnia w złej koszulce, Crycket spada mu na głowę i kot wychodzi w dobrej. Czasy lądowań zmieniają się wtedy same w obu plikach (11 lądowań, 20,1 s).
- **Wspólne zdjęcie wszystkich (Karol 1.01.2027: „w finalnym zestawieniu dawaj wszystkich 20 kotów na jednym ekranie”):** `wdroz.py … --dawni <osoby.json z wcześniejszych dni>` (można podać kilka razy) dokłada szablony `Awatar_w01…`, a scenka 3 sama ustawia tłum w siatkę i trwa 6 s. Do `plan_dnia.py` dodaj `--wszyscy <liczba kotów na zdjęciu>` i `--tempo-konca 1.13`. Liczba w głosie, napisie i na okładce musi się zgadzać z liczbą kotów w kadrze.
- Zakończenie lektora: liczba kotów, „Every one of you gets your own cat model” i prośba o nick. Bez wracania do reklamacji z początku filmu.
- Zminimalizowane okno Studio nie rysuje sceny (na stopklatce widać same imiona na ciemnym tle). Przywróć okno i powtórz ujęcie.
- `spada: true` = kot z górnego rzędu, który na końcu spada z trybuny; `spokojny: true` = nie macha w kolejce (gdy ręka sięga sąsiada).
- Nowe żarty (`gag`): `bluza`, `kapelusz`, `moda`, `skrzydla`, `myje`, `ciezka`, `drzemka`, `glodny` (ryba). Żart dobieramy do stroju albo nicka. `drzemka` najlepiej na koniec: kamera zostaje na śpiącym kocie.
- Duże czapki i gogle podnosimy polem `zmiany` nad oczy kota, inaczej zasłaniają pyszczek.

Czego pilnować:
- **Obejrzyj każde nagranie, zanim zmontujesz.** 31.12 Studio przestało rysować świat w połowie nagrywania: ostatnie ujęcie było czarne, a napisy zostały, więc licznik powtórzonych klatek nic nie zgłosił. Pomaga zatrzymanie i ponowne włączenie Play.
- Najpierw obejrzyj awatary: broń, krew, logo firm i zdjęcia prawdziwych osób zdejmuje pole `usun`.
- Nick, który wygląda jak imię i nazwisko, pomijamy i pytamy o inny.
- `blyski.py` przy szybkim skręcie kamery na tle jasnych drzew zgłasza błyski, choć jasność kadru stoi. Rozstrzyga średnia jasność ćwiartek kadru; w Day 3 wyszło najwyżej 2 na sekundę przy granicy 3.
- Dolna część kadru (od ok. 1550 px) jest pod opisem aplikacji: kot i nicki muszą być wyżej.

## Schody ze wszystkimi, czyli seria „100 miejsc” (od Day 5, 2.01.2027, D-379)
Na schodach ze stu miejscami śpią **tylko koty, na które Crycket już skoczył**. Kto podał nick i czeka na swoją kolej, ma tam karton z nickiem i wystającymi uszami (Karol 2.01: „nikt z tych osób nie zobaczy swojego kota z bliska jak na niego skoczę. Mogą poczuć się pominięci”). Z odcinka na odcinek kartony zamieniają się w koty. Kto wpisze w grze kod z filmu, tego kot obudzi się w następnym odcinku. Film ma cztery części: schody i odjazd kamery (scenka 5, 3,9 s; lektor podaje liczbę kotów po skoku, napisy: „find your name 👀”, potem „📦 = you're next”), zamiany nowych osób (scenki 1 i 2, 15,3 s przy jedenastu), zakończenie „Me. And my friend.” z padającym kolegą i kodem na niebie (scenka 3, 8,8 s).

```
python -B swiat/seria_kot/tlum.py <prywatny>/tlum_nicki.txt <prywatny> --ile 66      # lekkie koty z samych nicków → tlum.json i arkusz do obejrzenia
python -B swiat/seria_kot/wdroz.py --studio <id> --bez-bazy --osoby <prywatny>/osoby.json --dawni <prywatny>/tlum.json --dawni <poprzednie dni> …
python -B swiat/zapowiedz_film/nagraj.py 1-5 --studio <id> --bez-play --modul UjeciaDzien --skala 0.5 --rozbieg 6 --jakosc --wyj <marketing>/ujecia/kotN
python -B swiat/seria_kot/plan_dnia.py --dzien N --osoby <prywatny>/osoby.json --folder kotN --plac 32 --glosy lektor/kotN --kod "<KOD>" --wyj <prywatny>/plan.json
python -B swiat/seria_kot/montuj.py <prywatny>/plan.json
```

- **`tlum.py`** bierze z publicznego awatara kolor skóry (futro), kolory ubrania i jedną rzecz z głowy. Rzeczy z bronią, krwią albo maską odpadają po nazwie, a arkusz `tlum_arkusz.png` i tak trzeba obejrzeć. Lista nicków (`#` = pominięty) i wynik leżą poza repo.
- Kartony: osoba z kolejki ma w opisie kota pole `"czeka": true` (ustawia je `tlum.py`); po jej odcinku pole znika i na schodach stoi gotowy kot. `--plac` to liczba kotów bez kartonów, razem z dzisiejszymi. W rzędzie, w którym koty stoją obok kartonów, karton stoi na drugim kartonie, inaczej chowa się za czapkami i nick wisi nad pustym miejscem. Po nagraniu sprawdź na zbliżeniu, czy każdy nick ma swojego kota albo karton.
- Układ schodów to `U.s` (7 w rzędzie); schody włączają się same, gdy w miejscu jest szablon `Awatar_w61`. Powieki rysuje `powieki(k)` w układzie głowy, więc trzymają się przy każdym przechyle.
- **Kod z filmu to tylko napis** (`--kod`): lektor mówi „type this code”, więc inny kod wymaga samego montażu, ok. 1 min. Prawdziwego kodu nie wpisujemy do repo ani do sejfu.
- Gdy kolega pada (`U.Tf` i `UPADEK` muszą być równe), muzyka milknie na „Just me.” i wraca razem z zaproszeniem do gry.
- **Film w budowie ma w prywatnym folderze dnia plik `NIEWYDANY.txt`.** Bez niego `komentarze.py` zaczyna pisać widzom „You're in Day N”, zanim film wyjdzie. Plik usuwamy zaraz po publikacji na Instagramie.
- **Studio przestaje rysować świat, gdy uzbiera kilkanaście GB pamięci** (2.01: 16 GB po kilku wgraniach 98 kotów; na nagraniu zostały same nicki). Restart Play nie pomaga, trzeba zapisać plik i uruchomić Studio od nowa. Schody nagrywamy osobno: scenka 5 z `--skala 0.35`, scenka 3 z `--skala 0.42`, obie z `--rozbieg 3`.
- Okładka to klatka scenki 3: schody i oba koty mieszczą się w kadrze 3:4 siatki profilu.

## Czego pilnować (z filmów 1 i 2, noc 27/28.12.2026)
- `kier` mówi, gdzie patrzy Crycket, a `kierA`, gdzie patrzy awatar; to dwie różne liczby.
- **Światło po przeskoku kamery ustala się 2–3 s.** Jasność oceniaj tylko na stopklatce z `--postoj 2.5`; w nagraniu załatwia to `--rozbieg 6`.
- **Własne łapy i głowa:** `kolizje.py` pokazuje też wiersze `WŁASNA …` (łapa w głowie, pyszczku albo koszulce tego samego kota). Łapy pod brodą trzymaj w pozie `LAPY`, wyższe wchodzą w głowę.
- **Tytuł zajmuje górę kadru do 350 px**, napis pod nim jest na 1390 px. Dymki, tabliczki i głowy muszą się zmieścić pomiędzy; dymek pod tytułem oznacza za nisko ustawioną kamerę.
- Tabliczka i dymek są rysowane zawsze na wierzchu, także na obłoku: chowaj je na czas, gdy obłok zasłania postać.
- **Puenta potrzebuje co najmniej sekundy spokoju** po ostatnim słowie. Za krótka scenka wygląda na uciętą.
- Teleport, który kończy się tuż przy łapie Crycketa, wygląda jak cios. Zostaw odstęp albo zmień kolejność przeskoków.
- Gdy z obłoku wystaje ręka albo noga, przesuń obłok ku kamerze i schowaj ręce w pozie, zamiast powiększać obłok.
- Nagrania ze Studio mają pełny zakres barw (JPEG); `montuj.py` sam przelicza je na zakres telewizyjny bt.709, inaczej telefon pokazuje inne kolory.

- **Gotowy film z nową scenką w godzinę:** podmień jedną scenkę i skopiuj resztę `uNN.mp4` z gotowego dnia do nowego folderu `ujecia`; głos „Day N” zostaje.
- Gdy zrzuty nie wychodzą („brak zrzutu”), monitor śpi: obudź go, wysuń okno Studio na wierzch i nie pozwól ekranowi zasnąć do końca nagrania.
- Rzecz w łapie: `kolizje.py` nie mówi, którego kota dotyczy wiersz „Kot/Glowa”. Zanim przesuniesz przedmiot, zobacz na stopklatce, w czyją głowę wchodzi.

## Zasady przy nickach
Tylko nick Roblox, który ktoś sam podał w komentarzu. Bez nazwy konta z TikToka, zdjęcia i innych danych. Na prośbę usuwamy film. Nikogo nie ośmieszamy, wybór nie zależy od zakupów ani prezentów. „Twój kot stoi w grze” mówimy dopiero, gdy naprawdę tam stoi.
