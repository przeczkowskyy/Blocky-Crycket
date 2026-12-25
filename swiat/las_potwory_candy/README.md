# Potwory Lasu w stylu Candy — szkic

Pięć obecnych potworów Lasu przebudowanych pod styl potworów Pustyni. Styl przyjęty przez Pawła 16.12.2026, potem runda 2 (slime, Strażnik, Shroomling). To nadal **szkic**, nie zamiennik: obecne modele w `swiat/postacie/` są nietknięte, nic nie trafiło do Studio. 0 kredytów, tylko Blender.

## Co jest

- `lesny_slime.py`, `muchomornik.py`, `cierniowy_wilk.py`, `lesny_troll.py`, `straznik_gaju.py` — modele (`zbuduj()`).
- `wspolne.py` — `z_oryginalu()` bierze z obecnego potwora kości, zaczepy i klipy bez zmian; wymieniana jest tylko bryła.
- `render.py`, `render_blender.py`, `plansze.py` — rendery, kontrola i plansze.
- `podglad/przed_po.jpg`, `podglad/rodzina.jpg`, `podglad/atak.jpg`.

| Potwór | Trójkąty przed | Trójkąty po | Wysokość przed → po | Kontrast z trawą przed → po |
|---|---|---|---|---|
| Forest Slime | 4396 | 4912 | 3,50 → 3,48 | 31 / 96% → 30 / 76% |
| Shroomling | 4272 | 5022 | 3,57 → 3,57 | 61 / 98% → 61 / 94% |
| Thorn Wolf | 4470 | 5002 | 4,29 → 4,40 | 65 / 96% → 79 / 86% |
| Forest Troll | 7778 | 7076 | 9,94 → 10,12 | 52 / 86% → 57 / 88% |
| Grove Guardian | 11168 | 9056 | 14,60 → 14,61 | 60 / 84% → 55 / 86% |

Kontrast liczony bez obrysu: mediana ΔE na brzegu sylwetki / część brzegu z ΔE powyżej 25.

## Jak odtworzyć

Z głównego folderu repo (potrzebny Blender, ten sam co dla `swiat/pustynia_potwory/`):

```
python -B swiat/las_potwory_candy/render.py plansze     # trzy plansze
python -B swiat/las_potwory_candy/render.py kontrola    # przenikanie w klipach i kontrast
python -B swiat/las_potwory_candy/render.py licz        # trójkąty
```

Pliki pośrednie idą do folderu tymczasowego (można wskazać zmienną `LAS_CANDY_TMP`).

## Znane słabości

- Slime: ciało jest jednolicie zielone jak w obecnym modelu; od trawy odcinają je ciemna stopka, jasna czapa i obrys. Bez obrysu kontrast jest jak w obecnym (30 wobec 31), ale wyraźny brzeg krótszy (76% wobec 96%).
- Slime: przy zaciśniętych oczach zniknęły cienkie kreski z ukrytych oczu, została podwójna krawędź obrysu pod samym znakiem `> <` (tylko render).
- Slime: kiełek i listki częściej wchodzą w czubek ciała (`upadek`: listek 16 klatek, było 4).
- Shroomling: w zamachu mruży oczy, bo tak każe klip; grzywka z mchu zasłania schowane powieki. Laska częściej wchodzi w prawe ramię (`wiwat` 31 klatek, było 11).
- Troll: w `idle` maczuga schodzi 0,08 studa pod ziemię.
- Strażnik: w `upadek` lewe przedramię dotyka stopy (13 klatek, było 0). Szczęka nie wchodzi już w tors częściej niż w oryginale.

## Czego nie sprawdzono

- Kolorów w świetle gry i wydajności na telefonie.
- Klipów okiem poza klatkami ataku i mrugnięciem. Pozostałe sprawdzone tylko liczbowo, co druga klatka.
- Przenikania części na sąsiednich kościach (kontrola je pomija).

## Eksport i wdrożenie do gry (D-294, 16.12.2026)

**Eksport** (sprawdzony dla wszystkich pięciu): `python -B swiat/las_potwory_candy/eksport.py <modul>` woła `podglad_postaci.py` z gładkim skryptem Pawła (`swiat/pustynia_potwory/blender_gladkie.py`, bez zmian w jego plikach). Wynik trafia do `swiat/postacie/wynik/candy_<id>/`: FBX, GLB i `.blend` (poza gitem) oraz `porownanie.json` (kości, zaczepy i klipy porównane z obecnym modelem; u wszystkich pięciu zgodne).

**Droga do gry.** Walki i pasy biorą szablony `Workspace/TestWalki2/Aktorzy/<klucz>` (kości jako niewidoczne części, Motor6D, klipy przez `Transform`). Konwerter na bryły (`roblox_klocki`) nie przyjmuje gładkich kształtów, więc potwór wchodzi jako siatki:

1. `python -B swiat/las_potwory_candy/wdroz.py kawalki <modul>` — eksport, kontrola zgodności i Blender w tle (`kawalki_blender.py`). Dzieli model w pozie spoczynku na jedną siatkę na kość, a skórę (galaretę slime'a) zostawia osobno. Wynik: `candy_<id>/<id>_candy_kawalki.glb|json`.
2. `wdroz.py wgraj <modul> --studio <id>` — wgranie GLB jako Model przez Open Cloud (stan w `zasoby.json`, zapisywany przed wysłaniem), czekanie na moderację i zgoda na użycie w grze.
3. `wdroz.py wstaw <modul> --studio <id>` — wstawia model do `ReplicatedStorage/SiatkiPotworow`, mierzy części i dopasowuje dwa układy (Blender → stawy szablonu, Blender → wstawione części; dowolny obrót, bo Studio wstawia model obrócony wokół pionu o przypadkowy kąt, u slime'a 5,8°). Przerywa przy błędzie położeń albo wymiarów powyżej 0,02 studa lub braku części. Buduje wpis biblioteki: każda siatka ma atrybuty `Kosc` i `Rel` (położenie względem kości), skóra `Skora` i `SkoraY`. Z importu zostaje tylko mapa koloru jako `TextureID` (bez `SurfaceAppearance` z szorstkością i metalem: lżej na telefonie i matowo jak reszta gry).
4. `wdroz.py szablon <modul> --studio <id>` — przebudowa szablonu przez `swiat/test_walki2/zbuduj.py --tylko-aktorzy <klucz>`. `budowa/szablon.luau` bierze siatki z biblioteki, gdy wpis istnieje, a bez niego buduje bryły jak dotąd.
5. `wdroz.py cofnij <modul> --studio <id>` — usuwa wpis biblioteki i przebudowuje szablon z brył.

Kolejność: najpierw Forest Slime i próba walki w Play (`swiat/test_walki2/testy/proba_play.py`), dopiero potem pozostałe cztery.

**Stan 16.12.2026:** Forest Slime wdrożony i sprawdzony w dwóch walkach w Play (mag, poziom 10): tekstury, miny (oczy zamknięte, uśmiech), trafienie, blok i upadek działają. W trybie Edit szablon stoi w pozie spoczynku, więc widać naraz wszystkie warianty oczu i ust; klipy chowają je dopiero w grze. Błąd konsoli „Failed to upload TexturePack… Asset 5” pojawia się w Play niezależnie od potworów (w `TestWalki2` i `ReplicatedStorage` nie ma żadnego `SurfaceAppearance`).

**Pułapka (25.12.2026):** ten eksport daje w grze modele prawie czarne. Paleta 32 × 32 px miesza się z daleka (UV nie stoi w środku komórki), a świecenia nie są siatkami Neon. Nowe potwory eksportuj drogą `swiat/pustynia_potwory/do_gry/eksport_blender.py` (jak Pustynia i Góry).

## Jak przerobić kolejną krainę

Na przykładzie Bagna i Dżungli. Nowy folder `swiat/<kraina>_potwory_candy/`, obecne pliki w `swiat/postacie/` tylko do czytania.

**Kroki**

1. Przeczytaj obecny moduł potwora: kości, klipy i **części sterowane przesunięciem** (powieki, miny, świecące żyłki, rzeczy schowane w tułowiu). Spisz, o ile klip je przesuwa.
2. Zacznij od `p = z_oryginalu(O, "Nazwa", PALETA)` z `wspolne.py`. Kości, zaczepy, klipy i wagi skóry przechodzą bez zmian; nigdy nie ruszaj stawów.
3. Kładź nowe bryły na kościach. `p.model("Kosc")` = współrzędne modelu (0 = ziemia), `p.na("Kosc")` = względem stawu. Każda bryła zostaje na tej samej kości co w oryginale.
4. Skopiuj `render.py`, `render_blender.py` i `plansze.py`, zmień listę `LAS`, `SZCZYT`, `TRAFIENIE`, `OPIS` oraz kolor podłoża `TRAWA` (w świetle renderu wychodzi jaśniejszy niż zapis; dobierz go do mapy krainy).
5. `robocze <id>` (obecny obok nowego, bok, szczyt ataku, mrugnięcie) → poprawki → `licz` → `kontrola` → `plansze`.

**Bryły** (z `swiat/pustynia_potwory/ksztalty.py`): `miekki` = poduszka (`kw` 0,2 okrągła, 0,6 głaz), `toczony` = bryła obrotowa, `rura` = kończyny, pnącza, rysy, `blok` i `ostroslup` = ciosany kamień. Tanie dodatki we `wspolne.py`: `tarcza`, `oczy`, `slepia`, `lisc`, `kolec`, `kepa_mchu`, `grzyb`.

**Zasady stylu**

- Ta sama sylwetka, rekwizyty, główne kolory i wysokość (różnica do ok. 0,2 studa). Gracz ma poznać potwora od razu.
- Zwykłe potwory: duże oczy z białkiem i brwi. Bestie i strażnicy: wąskie świecące ślepia, ciężki łuk brwiowy, bez uroku.
- Mało dużych, obłych brył zamiast wielu drobnych. Dwa lub trzy kolory i jeden żywy akcent.
- Strażnik każdej krainy ma inną sylwetkę, nie tylko inne kolory.

**Budżety trójkątów:** zwykły potwór ok. 5 tys., duży 7 tys., strażnik 9 tys. Najdrożej wychodzą oczy z kul, rury o wielu ścianach i powtarzane drobiazgi.

**Sprawdzanie**

- Przenikanie: `kontrola` porównuje nowy model z obecnym w każdym klipie, co drugą klatkę. Wynik `46/23` = 46 klatek w nowym, 23 w obecnym. Pomija sąsiednie kości i ruchome części twarzy (`SCHOWANE`; dopisz tam nazwy z nowej krainy). Gdy para wychodzi źle, zbuduj warianty bez kolejnych brył, żeby znaleźć winną.
- Kontrast: ta sama komenda mierzy brzeg sylwetki **bez obrysu**. Celuj w medianę ΔE co najmniej 30 i nie niżej niż obecny model. Liczba nie zastąpi oka: ciemny brzeg podniósł wynik slime'a, a zepsuł wygląd, więc został cofnięty.

**Pułapki**

- Miny chowane o 0,1 w głąb: cały stos oka musi mieć mniej niż ok. 0,05 nad licem, bo obrys renderu (0,035) przebija jako cienkie kreski.
- Powieki schowane na czole widać, gdy czapka się odchyla; zasłoń je grzywką albo brwią.
- Dwie prawie pokrywające się miękkie bryły dają poszarpaną granicę. Różnica głębokości ma być wyraźna, a podział (`segm`) taki sam.
- Materiał świecący (`poswiata`, `swiecacy`) wychodzi dużo jaśniejszy niż zapis koloru.
- Dwa modele o tym samym `id` w jednej scenie mieszają kolory. Dla wersji „przed” zmień `id`.
- `&` w ścieżce repo: zawsze cudzysłów.
- Model w skali innej niż 1 (np. Ropucha z Chatką, `skala` 2,9): `toczony` wychodzi za głęboki, bo spłaszczenie zapisane w kluczu `pg` jest drugi raz mnożone przez skalę modelu (biblioteka Pawła, `ksztalty.py`). Obejście w `swiat/bagno_potwory_candy/ropucha_z_chatka.py`: po zbudowaniu podzielić `pg` części toczonych przez `p.skala`.
- `miekki`: małe `kw` = okrągła bryła, duże = prawie skrzynka. Ściany chatki i płyty pancerza mają `kw` 0,55–0,9.
