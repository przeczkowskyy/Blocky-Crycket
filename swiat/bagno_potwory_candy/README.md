# Potwory Bagna w stylu Candy — szkic (D-294)

Status: propozycja, czeka na akceptację Pawła albo Karola (raport w panelu z 16.12.2026). Wdrożenie dopiero po akceptacji, tą samą drogą co Las (`swiat/las_potwory_candy/README.md`, „Eksport i wdrożenie do gry”).

## Co jest

Pięć modułów na kościach, zaczepach i klipach obecnych modeli z `swiat/postacie/` (bez zmian w tamtych plikach):

| Moduł | Potwór | Wysokość obecny → nowy | Trójkąty |
|---|---|---|---|
| `bulgotnik.py` | Bulgotnik — kopiec błota z bąblem-głową, laska z ognikiem | 4,25 → 4,26 | 4946 |
| `rechotek.py` | Rechotek — ropucha z pasem na grzbiecie, oczy na kopułkach | 2,87 → 2,90 | 4902 |
| `klodoklap.py` | Kłodokłap — kłoda z paszczą, mech, grzybek, świecące ślepia | 3,29 → 3,39 | 5436 |
| `ropucha_z_chatka.py` | Ropucha z Chatką — chatka z oknami, kominem i dymem | 12,68 → 12,77 | 7442 |
| `straznik_topieli.py` | Strażnik Topieli — ciosane bryły, ciężka brew, latarnia, wiosło | 15,54 → 15,53 | 10518 |

Strażnik jest ok. 1,5 tys. trójkątów ponad budżet 9 tys. — do przycięcia przed wdrożeniem (np. mniej pasm brody i wodorostów).

## Jak odtworzyć

```
python -B swiat/bagno_potwory_candy/render.py robocze <id> [<id> …]   # obecny obok nowego, 4 ujęcia
python -B swiat/bagno_potwory_candy/render.py plansza                 # podglad/przed_po.jpg
```

Render korzysta z Blendera i skryptów `swiat/las_potwory_candy/` (jeden Blender naraz).
