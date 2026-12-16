# Potwory Lasu w stylu Candy — szkic

Pięć obecnych potworów Lasu przebudowanych pod styl potworów Pustyni. To **szkic do obejrzenia**, nie zamiennik: obecne modele w `swiat/postacie/` są nietknięte, nic nie trafiło do Studio. 0 kredytów, tylko Blender.

## Co jest

- `lesny_slime.py`, `muchomornik.py`, `cierniowy_wilk.py`, `lesny_troll.py`, `straznik_gaju.py` — modele (`zbuduj()`).
- `wspolne.py` — `z_oryginalu()` bierze z obecnego potwora kości, zaczepy i klipy bez zmian; wymieniana jest tylko bryła.
- `render.py`, `render_blender.py`, `plansze.py` — rendery, kontrola i plansze.
- `podglad/przed_po.jpg`, `podglad/rodzina.jpg`, `podglad/atak.jpg`.

| Potwór | Trójkąty przed | Trójkąty po | Wysokość przed → po | Kontrast z trawą przed → po |
|---|---|---|---|---|
| Forest Slime | 4396 | 5008 | 3,50 → 3,48 | 31 / 96% → 37 / 80% |
| Shroomling | 4272 | 4926 | 3,57 → 3,57 | 61 / 98% → 61 / 94% |
| Thorn Wolf | 4470 | 5002 | 4,29 → 4,40 | 65 / 96% → 79 / 86% |
| Forest Troll | 7778 | 7076 | 9,94 → 10,12 | 52 / 86% → 57 / 88% |
| Grove Guardian | 11168 | 9056 | 14,60 → 14,61 | 60 / 84% → 45 / 86% |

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

- Slime jest limonkowożółty, a obecny jest miętowozielony. To celowe: zielony zlewał się z trawą (ΔE 23).
- Slime: kiełek i listki częściej wchodzą w czubek ciała (`upadek`: listek 16 klatek, było 4).
- Shroomling: laska częściej wchodzi w prawe ramię (`wiwat` 31 klatek, było 11).
- Troll: w `idle` maczuga schodzi 0,08 studa pod ziemię.
- Strażnik: w `umiejetnosc` szczęka wchodzi w tors (46 klatek, było 23), w `upadek` lewe przedramię dotyka stopy.

## Czego nie sprawdzono

- Importu do Studio, eksportu FBX/GLB, kolorów w świetle gry i wydajności na telefonie.
- Klipów okiem poza klatkami ataku i mrugnięciem. Pozostałe sprawdzone tylko liczbowo, co druga klatka.
- Przenikania części na sąsiednich kościach (kontrola je pomija).
