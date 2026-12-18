# Bramy krain — kłódki krain, scenka z kluczem od strażnika i przelot krainy (propozycja, 29.11 / 3.12.2026)

> **Status: propozycja, wariant odwracalny.** Polecenie Pawła z 29.11: animacje otwierania pozostałych bram (przejścia do
> kolejnych krain) w duchu Bramy Leśnej. **Od 3.12.2026 (rozmowa Karola i Pawła z przewodnikiem 2.12, „Do poprawy
> w grze” p. 4):** po pokonaniu strażnika krainy N rusza jedna płynna scenka na wzór sceny z królem — ze strażnika
> wypada klucz, kot gracza go podnosi, idzie do bramy do krainy N+1, otwiera ją kluczem i od razu leci przelot kamery
> przez krainę N+1 (D-077, `swiat/cutscenka_biomu`). **Klucz nie trafia do gracza** (sesja główna 30.11) — jest tylko
> w scenie. Pakiety krain (`swiat/*_pas`, `swiat/*_pas_gra`) **nie są zmieniane**; usunięcie kontenera
> `Workspace/BramyKrain` przywraca dzisiejsze bramy (wrota znikają w 0,6 s po wygranej).

## Które bramy

| Brama (mapa, grupa) | Otwiera ją | Kłódka, łańcuch (Blender, `swiat/postacie/klucze_bram.py`) | Akcent przy pęknięciu kłódki | Przelot po otwarciu |
|---|---|---|---|---|
| do Bagna (`LasPas`, `BramaBagna/Wrota`) | Strażnik Gaju (`PokonalStraznikaLasu`) | kłódka-żaba, zardzewiałe ogniwa ze szlamem | „RIBBIT!”, zielone iskry, plusk | Bagno |
| do Dżungli (`BagnoPas`, `BramaDzungli/Wrota`) | Strażnik Topieli (`PokonalStraznikaBagna`) | kamienna kłódka z wężem, złote ogniwa | „HISSS!”, złote iskry | Dżungla |
| do Pustyni (`DzunglaPas`, `BramaPustyni/Wrota`) | Wąż Stu Lian (`PokonalStraznikaDzungli`) | **arkusza Pustyni jeszcze nie ma** — kłódka i łańcuch z mapy | „WHOOSH!”, piaskowe iskry | brak (Pustyni nie ma w pakiecie cutscenki — kamera wraca od razu) |

Dalsze wrota (za Pustynią) dopisuje się jednym wierszem w `dane.py` → `bramy` (z `przelot` = id krainy w pakiecie
cutscenki), gdy powstanie mapa i pakiet gry krainy (mapa z grupą `<Brama…>/Wrota` jak dziś).

## Jak to działa (od 1.12.2026)

1. **Brama zamknięta** (strażnik niepokonany): oryginalna żółta kłódka i łańcuch mapy są u gracza schowane
   (`LocalTransparencyModifier`), w ich miejscu kłódka i ogniwa krainy z Blendera.
2. **Sygnał:** wygraną rozstrzyga serwer pasa krainy — ustawia atrybut gracza strażnika. Gdy atrybut zmieni się w tej
   sesji, a gracz jest w krainie bramy (prostokąt `DanePasa.wejscie`): KlientPasa jak dotąd chowa wrota i zdejmuje
   kolizję, a ten pakiet stawia w ich miejscu lokalne kopie skrzydeł z kłódką i niewidzialną zaporę (stan `czeka`).
3. **Scenka** (`ScenkaKrainy.otwarcie`) rusza sama, gdy gracz jest w tej krainie i od 2,5 s nic się nie dzieje
   (kamera za graczem, bez walki, przelotu, chmur i blokady walki) — nie w trakcie walki ani innej scenki; po wygranej
   na arenie walki rusza po powrocie kamery do krainy. Etapy (atrybut kontenera `BramaKrainyEtap`, czasy w
   `BramaKrainyCzasy`), jeden ciąg bez cięć na czarno:
   - `klucz` — kamera płynnie odjeżdża nad kota i miejsce walki; z miejsca strażnika (`DanePasa.straznik.poz`, najwyżej
     30 st od kota) błysk, klucz krainy wyskakuje, leci łukiem i ląduje kilka studów przed kotem (odbicie, iskry,
     „A KEY!”);
   - `podnosi` — kot podchodzi do klucza i go podnosi (klip „lapie”, dymek „SWAMP KEY!” / „JUNGLE KEY!” / „DESERT KEY!”);
   - `marsz` — kot idzie z kluczem do bramy szybkim krokiem (prędkość 22), kamera za nim; po 2,8 s marszu (gracz daleko
     od bramy) cięcie z boku na kłódkę, kot już pod nią — jak w scenie króla;
   - `skok`, `wisi`, `obrot` — skok, wbicie klucza w kłódkę, przekręcenie (dymek „OPEN!”);
   - `pekniecie` — kłódka pęka z akcentem krainy, kot spada, łańcuch i klucz opadają;
   - `wrota` — skrzydła otwierają się na zawiasach (86°), kamera najeżdża w przejście;
   - `przelot` — `KotScenki.przelot` zostawia kamerę na tym ujęciu (atrybut kamery `PrzelotPoBramie`), prosi serwer
     cutscenki o przelot (`zamow`), serwer sprawdza prawo wejścia i „widział”, zapisuje „widział” (`WidzialPrzelot…`)
     i gra przelot; kamerę za gracza oddaje klient cutscenki (od 18.12.2026 także Pustynia); przy wejściu do krainy przelot
     się już nie powtarza;
   - `koniec` — kamera Custom, sterowanie, GUI, E i drążek wracają, prędkość chodu jak przed scenką.
   Przez całą scenkę tryb kinowy: czarne pasy, bez podpowiedzi E i drążka dotykowego, postacią prowadzi scenka;
   pomijanie przelotu jak w pakiecie cutscenki (przełącznik `Pomijanie`). Kod klucza (wyrzut, odbicie, podniesienie,
   lot do łapy, wbicie, przekręcenie) odzyskany z wersji z 29.11 (git `dc00ed67^`).
4. **Gracz poza krainą** po wygranej (np. teleport): sekwencja czeka na jego powrót do krainy bramy.
5. **Strażnik pokonany wcześniej** (atrybut przy wejściu albo postęp wczytany, gdy gracz jest poza krainą): wrota stoją
   otwarte (kopie na zawiasach), bez kłódki i bez sekwencji.

Klucz jest tylko w scenie: lokalny model u gracza, serwer o nim nie wie, w ekwipunku nic nie przybywa; po scenie znika
razem z kłódką i łańcuchem. Haczyki prób: `Sygnaly/SterowanieKlienta` — `"stan"`, `"sekwencja", id`, `"zamknij", id`.

## Pliki i polecenia

| Plik | Co to jest |
|---|---|
| `dane.py` → `zrodla/DaneBramKrain.luau` | bramy (kontener gry krainy, atrybut strażnika, modele klucza, kłódki i ogniw, akcent, przelot), czasy scenki, dźwięki (biblioteka Robloxa i arkusz efektów gry — nic nie jest wgrywane) |
| `zrodla/ScenkaKrainy.luau` | brama z mapy (skrzydła, zawiasy, kłódka, łańcuch), nakładka krainy, kopie skrzydeł, scenka z kluczem i przelotem |
| `zrodla/KlientBramKrain.client.luau` | stany bram u gracza, pętla (sekwencja po wygranej, gdy spokój i gracz w krainie), haczyki |
| `zrodla/SerwerBramKrain.server.luau` | tylko strażnik Studio (serwer niczego tu nie rozstrzyga) |
| `zbuduj.py` | kontener `Workspace/BramyKrain` (kopiuje też `ScenkaBramy` i `KotScenki` z `swiat/brama_klodka/zrodla`) |

```
python -B swiat/bramy_krain/dane.py
python -B swiat/bramy_krain/zbuduj.py --sucho
python -B swiat/bramy_krain/zbuduj.py            # Studio w trybie Edit
python -B swiat/brama_klodka/testy/proba_krola.py <folder poza repo> --bramy-krain   # próba w Play z filmem
```

## Próba w Play (3.12.2026)

`python -B swiat/brama_klodka/testy/proba_krola.py <folder poza repo> --bramy-krain [--brama bagno|dzungla|pustynia] [--bez-filmu | --film-tylko-bramy] [--kowal]`
(ten sam Play co scenka króla; gracz 45 st przed przedbramiem, za miejscem strażnika; haczyk: atrybut strażnika jak
z serwera pasa): B01 brama zamknięta z kłódką krainy; B02 scenka rusza sama po ok. 2,6 s, etapy po kolei (`klucz` →
`podnosi` → `marsz` → `skok` → `wisi` → `obrot` → `pekniecie` → `wrota` → `przelot` → `koniec`, atrybut
`BramaKrainyCzasy`), klucz widać w scenie; B03 w tej samej scenie przelot krainy za bramą (licznik +1, „widział”; od 18.12.2026 także Pustynia); B04 kamera Custom, E włączone, Animate, prędkość chodu jak przed scenką,
zapora, pasy i klucz zdjęte, brama otwarta; B05 wejście do krainy za bramą nie powtarza przelotu; B06 konsola bez
błędów bram krain.

Wynik 3.12.2026: **Bagno 14/14** (K01–K08 scenka króla i B01–B06; scenka: klucz 0,0 s → podnosi 3,2 → marsz 5,1 →
skok 6,1 → obrot 7,0 → pękniecie 7,7 → wrota 8,9 → przelot 11,2 → koniec 24,9 s; na drodze do bramy stał strażnik,
więc marsz 1 s i cięcie pod kłódkę); **Dżungla 14/14** (przelot Dżungli w tej samej scenie, koniec po 25,9 s);
**Pustynia 14/14** (do 18.12.2026 bez przelotu — kamera wracała 0,7 s po otwarciu, koniec po 13,0 s; klucz z klocków; od 18.12 z przelotem, patrz niżej). Przelot po
bramie zaczyna się bez czarnej zasłony (dolot kamery przez bramę, `swiat/cutscenka_biomu`). Film z próby i GIF są poza
repo (raport w panelu). Uwaga z próby: w trybie próby strażnik stoi (nie jest naprawdę pokonany), więc w kadrze widać go całego;
po prawdziwej walce scenka zaczyna się dopiero po powrocie kamery do krainy.

## Poprawki po filmie z próby (3.12.2026, uwagi Karola)

- **Pokonany strażnik leży.** `zrodla/ZwlokStraznika.luau`: lokalny klon szablonu strażnika (`ReplicatedStorage/<Stale_NAZWA_SZABLONOW>/<gatunek z DanePasa.straznik>`)
  pada klipem „upadek” z prototypu walki (ten sam co na finale walki; Strażnik Gaju i Topieli kładą się na plecy, ok. 4–5 studów
  wysokości), przyciemnia się i zostaje na ziemi do cięcia pod kłódkę (etap `skok`); klucz wyskakuje ze środka leżącego ciała.
  Bez klipu (brak prototypu): przewrócenie bryły na plecy z odbiciem. W próbie żywy widok strażnika jest na czas scenki schowany
  (lokalnie) i wraca po niej; po prawdziwej walce widoku już nie ma. Czas upadku: `scena.upadek_straznika_s` (1,6 s).
  **18.12 (Karol: „korpus bossa powinien się rozpaść, żeby kot przez niego nie przenikał”):** zaraz po wyskoku klucza
  `zwlok:rozpad(czas)` rozsypuje ciało na klocki — części tracą złącza, rozlatują się z obrotem i grawitacją, lądują na gruncie,
  gasną (`LocalTransparencyModifier`) i znikają po `scena.rozpad_straznika_s` (domyślnie 1,1 s); do tego obłok piaskowych iskier.
  Kot idzie pod bramę po pustym placu. Atrybut kontrolny `BramaKrainyZwlok` (np. „rozpadl sie, wysokość 0.9 z 16.8”).
- **Kot nie zapada się przy skoku do kłódki (18.12).** `b.ziemia` to spód desek bramy, nie grunt; etap `skok` bierze grunt
  promieniem w dół spod kota i trzyma biodra co najmniej `grunt + HipHeight + pół HumanoidRootPart` (wybicie, łuk skoku, zawis,
  zejście i obrót). Spadające ogniwa i klucz lądują na tym samym gruncie. Atrybut kontrolny `BramaKrainyGrunt`.
- **Czarne paski.** Dwie przyczyny: (1) części „Szczelina” (tusz, 0,1 × 8,6 × 0,25) pośrodku skrzydeł mapy, w zbliżeniu ucięte listwami
  wyglądały jak czarne paski — nakładka chowa je u klienta, a kopie skrzydeł sceny ich nie mają (mapy pasów bez zmian);
  (2) pasy kinowe sceny znikały na ok. 1,7 s przy przelocie (`KlientCutscenki` chował `BramaKino` razem z HUD-em) — teraz zostają
  (`swiat/cutscenka_biomu`). Pasy kinowe w scence są celowe i znikają po niej.
- Próba: `proba_krola.py --bramy-krain --bez-okna` (B01 pasy schowane, B07 strażnik leży, B08 pasy bez przerwy); testy: `testy/test_bramy_krain.py`.
  Próba 3.12 przy oknie Studio w tle (nie rysuje, przelot przerywany limitem czasu): B01, B02, B05, B07 OK; B03, B04, B06, B08 — patrz dziennik.

## Do decyzji (pytanie w `B&C/Produkcja/Pytania otwarte.md`)

- arkusz kłódek Pustyni (i dalszych krain) — bez niego brama Pustyni ma kłódkę z klocków;
- czy w pakietach krain zastąpić znikanie wrót tą sekwencją na stałe (dziś to nakładka, którą można zdjąć jednym kontenerem).
- (klucz od strażnika: wg ustalenia Karola z sesji 30.11 — propozycja D-205 — klucza nie ma, brama otwiera się sama
  po strażniku, razem z przelotem krainy; ten przebieg jest wdrożony od 1.12.2026.)

## Telefon: cząsteczki (16.12.2026, noc)

Iskry scenki (`ScenkaKrainy.iskry`: klucz wypada ze strażnika, ląduje, łapa, dziurka, otwarcie) i blask klucza w locie
(`blaskKlucza`, 22 na s) na małym ekranie: mniej i mniejsze według `Kot.skalaCzastek()` z `KotScenki`
(`swiat/brama_klodka/README.md`, „Telefon: cząsteczki i reset próby”); od 600 pkt krótszego boku (tablet, komputer) bez
zmian. Przy starszej kopii `KotScenki` bez tych funkcji mnożnik 1.
