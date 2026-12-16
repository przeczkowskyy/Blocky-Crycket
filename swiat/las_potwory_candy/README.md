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

- Importu do Studio, eksportu FBX/GLB, kolorów w świetle gry i wydajności na telefonie.
- Klipów okiem poza klatkami ataku i mrugnięciem. Pozostałe sprawdzone tylko liczbowo, co druga klatka.
- Przenikania części na sąsiednich kościach (kontrola je pomija).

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
