# Bramy krain — kłódki krain, klucz od strażnika, scenka otwarcia (propozycja, 29.11.2026)

> **Status: propozycja, wariant odwracalny.** Polecenie Pawła z 29.11: animacje otwierania pozostałych bram (przejścia do
> kolejnych krain) w duchu Bramy Leśnej — kinowa kamera, klucz z bossa („każdy boss wyrzuca klucz do następnej bramy”),
> dymki, dźwięki, akcent krainy. Pakiety krain (`swiat/*_pas`, `swiat/*_pas_gra`) **nie są zmieniane**; usunięcie
> kontenera `Workspace/BramyKrain` przywraca dzisiejsze bramy (wrota znikają w 0,6 s po wygranej ze strażnikiem).

## Które bramy

| Brama (mapa, grupa) | Otwiera ją | Klucz, kłódka, łańcuch (Blender, `swiat/postacie/klucze_bram.py`) | Akcent przy pęknięciu kłódki |
|---|---|---|---|
| do Bagna (`LasPas`, `BramaBagna/Wrota`) | Strażnik Gaju (`PokonalStraznikaLasu`) | liść lilii z latarenką, kłódka-żaba, zardzewiałe ogniwa ze szlamem | „RIBBIT!”, zielone iskry, plusk |
| do Dżungli (`BagnoPas`, `BramaDzungli/Wrota`) | Strażnik Topieli (`PokonalStraznikaBagna`) | złota głowa bożka, kamienna kłódka z wężem, złote ogniwa z zygzakiem | „HISSS!”, złote iskry |
| do Pustyni (`DzunglaPas`, `BramaPustyni/Wrota`) | Wąż Stu Lian (`PokonalStraznikaDzungli`) | **arkusza Pustyni jeszcze nie ma** — złoty klucz z klocków, kłódka i łańcuch z mapy | „WHOOSH!”, piaskowe iskry |

Klucz do bramy daje strażnik krainy PRZED bramą (las: Strażnik Gaju → klucz Bagna). Dalsze wrota (za Pustynią) dopisuje
się jednym wierszem w `dane.py` → `bramy`, gdy powstanie mapa i pakiet gry krainy (mapa z grupą `<Brama…>/Wrota` jak dziś).

## Jak to działa (wszystko u klienta)

1. **Brama zamknięta** (strażnik niepokonany): oryginalna żółta kłódka i łańcuch mapy są u gracza schowane
   (`LocalTransparencyModifier`), w ich miejscu kłódka i ogniwa krainy z Blendera.
2. **Wygrana ze strażnikiem w tej sesji**: KlientPasa jak dotąd chowa wrota i zdejmuje kolizję; ten pakiet stawia w ich
   miejscu lokalne kopie skrzydeł z kłódką i niewidzialną zaporę (przejście dalej zamknięte, aż do scenki).
3. **Strażnik „wyrzuca” klucz** — gdy kamera znów jest za graczem (koniec walki) przez 2,5 s: błysk w miejscu strażnika
   (`DanePasa.straznik.poz`), klucz wyskakuje i leci łukiem do łap kota („SWAMP KEY!”), kot niesie go w łapie.
4. **Scenka przy bramie** — gdy kot z kluczem podejdzie pod bramę (14 st od przedbramia): kot biegnie pod kłódkę, skacze,
   wbija klucz i wisi na nim, klucz się przekręca („OPEN!”), kłódka pęka z akcentem krainy, kłódka, klucz i łańcuch
   spadają, kopie skrzydeł otwierają się na zawiasach (86°), kamera najeżdża w przejście i wraca za gracza.
5. **Strażnik pokonany wcześniej** (atrybut przy wejściu): wrota stoją otwarte (kopie na zawiasach), bez kłódki.

„Raz” wynika z atrybutu strażnika zapisanego w profilu przez pakiety krain: scenka gra tylko w sesji, w której strażnik
padł. Haczyki prób: `Sygnaly/SterowanieKlienta` — `"stan"`, `"klucz", id`, `"scenka", id`, `"zamknij", id`.

## Pliki i polecenia

| Plik | Co to jest |
|---|---|
| `dane.py` → `zrodla/DaneBramKrain.luau` | bramy (kontener gry krainy, atrybut strażnika, modele, akcent), czasy, dźwięki (biblioteka Robloxa i arkusz efektów gry — nic nie jest wgrywane) |
| `zrodla/ScenkaKrainy.luau` | brama z mapy (skrzydła, zawiasy, kłódka, łańcuch), nakładka krainy, kopie skrzydeł, wyrzut klucza, scenka |
| `zrodla/KlientBramKrain.client.luau` | stany bram u gracza, pętla (wyrzut klucza po walce, scenka pod bramą), haczyki |
| `zrodla/SerwerBramKrain.server.luau` | tylko strażnik Studio (serwer niczego tu nie rozstrzyga) |
| `zbuduj.py` | kontener `Workspace/BramyKrain` (kopiuje też `ScenkaBramy` i `KotScenki` z `swiat/brama_klodka/zrodla`) |

```
python -B swiat/bramy_krain/dane.py
python -B swiat/bramy_krain/zbuduj.py --sucho
python -B swiat/bramy_krain/zbuduj.py            # Studio w trybie Edit
python -B swiat/brama_klodka/testy/proba_krola.py <folder poza repo> --bramy-krain   # próba w Play z filmem
```

## Próba w Play (29.11.2026)

`python -B swiat/brama_klodka/testy/proba_krola.py <folder poza repo> --bramy-krain [--brama bagno|dzungla|pustynia]` (ten sam Play co scenka króla): **brama do Bagna** B01–B04 OK (kłódka-żaba, wyrzut klucza, scenka do końca, oba skrzydła otwarte, zapora zdjęta); **brama do Dżungli** — kłódka z wężem, wyrzut klucza, scenka do końca („HISSS!”, skrzydła otwarte). Brama do Pustyni: wykryta i zamknięta z kłódką z klocków, scenki nie próbowano. Do prób dalszych krain próba ustawia też atrybuty wcześniejszych strażników (serwer pasa cofa gracza bez nich).

## Do decyzji (pytanie w `B&C/Produkcja/Pytania otwarte.md`)

- czy klucz ma wypadać ze strażnika już w walce (ekran walki Pawła) zamiast błysku w miejscu strażnika po walce;
- arkusz kluczy Pustyni (i dalszych krain) — bez niego brama Pustyni ma złoty klucz z klocków;
- czy w pakietach krain zastąpić znikanie wrót tą scenką na stałe (dziś to nakładka, którą można zdjąć jednym kontenerem).
