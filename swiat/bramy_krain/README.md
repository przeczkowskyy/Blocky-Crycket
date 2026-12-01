# Bramy krain — kłódki krain, otwarcie po strażniku z przelotem krainy (propozycja, 29.11 / 1.12.2026)

> **Status: propozycja, wariant odwracalny.** Polecenie Pawła z 29.11: animacje otwierania pozostałych bram (przejścia do
> kolejnych krain) w duchu Bramy Leśnej. **Od 1.12.2026 (Karol na sesji głównej 30.11): klucz nie trafia do gracza** —
> po pokonaniu strażnika krainy N brama do krainy N+1 otwiera się sama, a zaraz potem leci przelot kamery przez krainę
> N+1 (D-077, `swiat/cutscenka_biomu`), jako jedna sekwencja. Pakiety krain (`swiat/*_pas`, `swiat/*_pas_gra`) **nie są
> zmieniane**; usunięcie kontenera `Workspace/BramyKrain` przywraca dzisiejsze bramy (wrota znikają w 0,6 s po wygranej).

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
3. **Sekwencja** (`ScenkaKrainy.otwarcie`) rusza sama, gdy gracz jest w tej krainie i od 2,5 s nic się nie dzieje
   (kamera za graczem, bez walki, przelotu, chmur i blokady walki) — nie w trakcie walki ani innej scenki; po wygranej
   na arenie walki rusza po powrocie kamery do krainy. Kamera przecina na bramę bez względu na odległość gracza,
   kłódka drży (dymek „OPEN!”) i pęka z akcentem krainy, łańcuch spada, skrzydła otwierają się na zawiasach (86°),
   kamera najeżdża w przejście — i zaraz **przelot przez krainę za bramą**: `KotScenki.przelot` zostawia kamerę na tym
   ujęciu (atrybut kamery `PrzelotPoBramie`), prosi serwer cutscenki o przelot (`zamow`), serwer sprawdza prawo wejścia
   i „widział”, zapisuje „widział” (`WidzialPrzelot…`, pamięć serwera) i gra przelot; kamerę za gracza oddaje klient
   cutscenki. Przy wejściu do krainy przelot się już nie powtarza. Przez całą sekwencję tryb kinowy: czarne pasy, bez
   podpowiedzi E i drążka dotykowego, postać stoi; pomijanie jak w pakiecie cutscenki (przełącznik `Pomijanie`).
4. **Gracz poza krainą** po wygranej (np. teleport): sekwencja czeka na jego powrót do krainy bramy.
5. **Strażnik pokonany wcześniej** (atrybut przy wejściu albo postęp wczytany, gdy gracz jest poza krainą): wrota stoją
   otwarte (kopie na zawiasach), bez kłódki i bez sekwencji.

Klucza nie ma: strażnik niczego nie wyrzuca, kot niczego nie niesie, w ekwipunku nic nie przybywa. Haczyki prób:
`Sygnaly/SterowanieKlienta` — `"stan"`, `"sekwencja", id`, `"zamknij", id`.

## Pliki i polecenia

| Plik | Co to jest |
|---|---|
| `dane.py` → `zrodla/DaneBramKrain.luau` | bramy (kontener gry krainy, atrybut strażnika, modele, akcent, przelot), czasy, dźwięki (biblioteka Robloxa i arkusz efektów gry — nic nie jest wgrywane) |
| `zrodla/ScenkaKrainy.luau` | brama z mapy (skrzydła, zawiasy, kłódka, łańcuch), nakładka krainy, kopie skrzydeł, sekwencja otwarcia z przelotem |
| `zrodla/KlientBramKrain.client.luau` | stany bram u gracza, pętla (sekwencja po wygranej, gdy spokój i gracz w krainie), haczyki |
| `zrodla/SerwerBramKrain.server.luau` | tylko strażnik Studio (serwer niczego tu nie rozstrzyga) |
| `zbuduj.py` | kontener `Workspace/BramyKrain` (kopiuje też `ScenkaBramy` i `KotScenki` z `swiat/brama_klodka/zrodla`) |

```
python -B swiat/bramy_krain/dane.py
python -B swiat/bramy_krain/zbuduj.py --sucho
python -B swiat/bramy_krain/zbuduj.py            # Studio w trybie Edit
python -B swiat/brama_klodka/testy/proba_krola.py <folder poza repo> --bramy-krain   # próba w Play z filmem
```

## Próba w Play (1.12.2026)

`python -B swiat/brama_klodka/testy/proba_krola.py <folder poza repo> --kowal --bramy-krain [--brama bagno|dzungla|pustynia] [--bez-filmu]`
(ten sam Play co scenka króla): **15/15 OK** — KW1/KW2 E u kowala z boku (kamera oparta o słup, 1,3 st od głowy) i od
frontu; K01–K08 scenka króla, a w niej zaraz po pożegnaniu przelot Lasu (serwer: „widział” Las); B01 brama do Bagna
zamknięta z kłódką-żabą; B02 po „wygranej” (haczyk: atrybut `PokonalStraznikaLasu` jak z serwera pasa, gracz 45 st
przed bramą) sekwencja rusza sama po 2,7 s, bez klucza; B03 w tej samej sekwencji przelot Bagna (licznik przelotów +1);
B04 kamera Custom, E włączone, postać wolna, zapora i pasy zdjęte; B05 wejście do Bagna nie powtarza przelotu. Zrzutów
nie ma (okno Studio w tle nie rysuje obrazu gry). Nie sprawdzono: prawdziwej walki ze strażnikiem, bramy do Dżungli
w nowym przebiegu (stara próba z 29.11 przeszła), Pustyni (bez przelotu — kamera wraca od razu).

## Do decyzji (pytanie w `B&C/Produkcja/Pytania otwarte.md`)

- arkusz kłódek Pustyni (i dalszych krain) — bez niego brama Pustyni ma kłódkę z klocków;
- czy w pakietach krain zastąpić znikanie wrót tą sekwencją na stałe (dziś to nakładka, którą można zdjąć jednym kontenerem).
- (klucz od strażnika: wg ustalenia Karola z sesji 30.11 — propozycja D-205 — klucza nie ma, brama otwiera się sama
  po strażniku, razem z przelotem krainy; ten przebieg jest wdrożony od 1.12.2026.)
