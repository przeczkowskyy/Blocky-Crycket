# Potwory Bagna w naszym stylu — runda 2 (25.12.2026)

Status: w Studio podmienione Logsnap, Hut Toad i Croaklet (D-347, Paweł 25.12.2026). Bubbler i Mire Guardian zostają starzy, ich makiety są tylko propozycją. Podmiana: `swiat/las_potwory_candy/wdroz_neon.py wstaw`, potem `swiat/test_walki2/zbuduj.py --tylko-aktorzy`. Runda 1 (16.12, D-294) została odrzucona (D-296); ta runda powstała na zlecenie Pawła z 25.12 na bazie tamtych szkiców.

Plansza: `podglad/porownanie_v2.jpg` („TERAZ” obok „NOWY”, ta sama kamera, skala i światło; pod spodem atak). `podglad/przed_po.jpg` to stara plansza rundy 1.

| Potwór | Wysokość teraz → nowy | Trójkąty (budżet) | Co się zmieniło |
|---|---|---|---|
| Bubbler · Bulgotnik | 4,25 → 4,33 | 5186 (6000) | karmelowe błoto, turkusowa bańka-głowa i większe oczy, limonkowy ognik, różowa lilia |
| Croaklet · Rechotek | 2,87 → 2,94 | 5238 (6000) | limonkowa zieleń, wielkie oczy, rumieńce, lilia na grzbiecie |
| Logsnap · Kłodokłap | 3,29 → 3,29 | 5788 (6000) | miodowe drewno, soczysty mech, duże ślepia, słoje i sęki, turkusowe grzybki |
| Hut Toad · Ropucha z Chatką | 12,68 → 12,77 | 7448 (7500) | jadeitowa ropucha, pełne oczy z kremowymi brwiami, chatka z czerwonym dachem w groszki, okienko w szczycie, kwiaty |
| Mire Guardian · Strażnik Topieli | 15,54 → 15,53 | 8724 (9000) | ciepłe drewno, turkusowe pięści i stopy, większa latarnia i ślepia, sęki-kolce na barkach, łeb wysunięty |

Kości, zaczepy, klipy i wagi skóry są identyczne z `swiat/postacie/` (kontrola: `karty.py kontrola bagno`). Zmienione są tylko bryły i kolory.

## Uwagi przed wdrożeniem
- Strażnik jest szerszy (10,86 → 12,4) przez kolce na barkach; w umiejętności pięść schodzi pod ziemię do 0,75 (teraz 0,56).
- Bulgotnik: większa bańka miejscami wchodzi w kij i w kopiec (w renderach niewidoczne albo ledwo widoczne).
- Zaczepy zostały w dawnych miejscach, więc efekty przy głowie trzeba sprawdzić w Play.

## Jak odtworzyć
    python -B swiat/bagno_potwory_candy/karty.py robocze bagno <id,id>   # przód, bok, tył, atak, chód, ciemna arena
    python -B swiat/bagno_potwory_candy/karty.py plansza bagno           # podglad/porownanie_v2.jpg
    python -B swiat/bagno_potwory_candy/karty.py kontrola bagno          # kości, zaczepy, klipy, trójkąty, wysokości

`cukier.py` — powiększanie głów, oczu i pięści bez ruszania kości; `render_blender.py` — renderer Lasu z przygaszanym światłem. Wdrożenie po akceptacji jak w `swiat/las_potwory_candy/README.md` („Eksport i wdrożenie do gry”).


## Runda 3 (25.12.2026): groźniejsze wersje (status: propozycja, czeka na Pawła)

Paweł: groźniej i bardziej epicko, bez dodawania rzeczy. Przerobione od nowa: Bubbler, Logsnap, Hut Toad, Mire Guardian. **Rechotek bez zmian od v2.** Plansza: `podglad/porownanie_v3.jpg` (v2 zostaje). Opis i liczby w tej sekcji zastępują wcześniejsze dla tych czterech.

Wspólne klocki groźby (kolce-kły, wąskie ślepia, brew w V, żarzące się pęknięcia): `groza.py`.

| Potwór | Trójkąty | Wysokość (teraz → nowa) | Szerokość (teraz → nowa) |
|---|---|---|---|
| Bubbler | 1840 | 4,25 → 4,36 | 2,99 → 3,42 |
| Logsnap | 4322 | 3,29 → 3,40 | 4,30 → 4,44 |
| Hut Toad | 4550 | 12,68 → 12,82 | 12,10 → 12,09 |
| Mire Guardian | 5362 | 15,54 → 15,95 | 10,86 → 12,74 |

Kości, zaczepy, klipy i wagi: identyczne z obecnymi.

Pozostałe drobne przenikania (kontrola co 2 klatki):
- Guardian: łódź na łbie wchodzi tyłem w garb w chodzie, a w umiejętności i ryku zahacza o ręce; glony brody częściej niż dziś stykają się z latarnią.
- Bubbler: kostur dotyka kopca w kilku klatkach umiejętności i radości; w upadku schodzi pod ziemię 0,8 (dziś 0,54). `OgnikAttachment` został w starym miejscu, a kula ognika jest o ok. 0,2–0,3 obok niego (do poprawienia przy podmianie).


## Runda 4 (25.12.2026): mniej kolców, jaśniejsze barwy (status: propozycja, czeka na Pawła)

Plansza: `podglad/porownanie_v4.jpg` (TERAZ / POPRZEDNIO v3 / NOWY, pod spodem atak). Liczby z tej sekcji zastępują wcześniejsze. Rechotek bez zmian.

- **Bubbler:** bez kolców na głowie i garbie, zamiast ostrych sopli okrągłe zacieki; większe oczy ze źrenicą, luźniejsza brew, psotny uśmiech z trzema zębami. Ognik dokładnie w `OgnikAttachment`.
- **Logsnap:** bez szpikulców na korze, nogach i ogonie; trzy tępe ułamane konary.
- **Hut Toad:** cztery duże tępe guzy, bez kolców na pysku, powiekach i dachu, mniej zębów.
- **Mire Guardian:** barwy bagienne (oliwkowobrązowa kora, mech, butelkowa zieleń, turkus, limonkowe świecenia), tępe omszałe konary zamiast kolców na barkach, łódź wyżej — nie wchodzi w garb w chodzie.
- **Wszystkie:** duże powierzchnie jaśniejsze (żeby w grze nie wychodziły czarne). Świecenia mają materiał `swiecacy` (przy eksporcie Neon).

| Potwór | Trójkąty | Wysokość (teraz → nowa) | Szerokość (teraz → nowa) |
|---|---|---|---|
| Bubbler | 2778 | 4,25 → 4,33 | 2,99 → 3,42 |
| Logsnap | 4014 | 3,29 → 3,40 | 4,30 → 4,44 |
| Hut Toad | 3730 | 12,68 → 12,82 | 12,10 → 11,92 |
| Mire Guardian | 5390 | 15,54 → 15,72 | 10,86 → 11,93 |

Uwaga do renderów: kilka wariantów jednego potwora w jednej scenie Blendera musi mieć różne `id`, inaczej ich tekstury palet się nadpisują.
