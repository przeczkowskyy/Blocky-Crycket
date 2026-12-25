# Potwory Bagna w naszym stylu — runda 2 (25.12.2026)

Status: **propozycja**, czeka na akceptację Pawła. W grze i w Studio nic się nie zmieniło. Runda 1 (16.12, D-294) została odrzucona (D-296); ta runda powstała na zlecenie Pawła z 25.12 na bazie tamtych szkiców.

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
