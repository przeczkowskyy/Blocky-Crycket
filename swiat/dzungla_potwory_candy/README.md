# Potwory Dżungli w stylu Candy — szkic (D-294)

Status: propozycja, czeka na akceptację Pawła albo Karola (raport w panelu z 16.12.2026). Wdrożenie dopiero po akceptacji, tą samą drogą co Las (`swiat/las_potwory_candy/README.md`, „Eksport i wdrożenie do gry”).

## Co jest

Pięć modułów na kościach, zaczepach i klipach obecnych modeli z `swiat/postacie/` (bez zmian w tamtych plikach):

| Moduł | Potwór | Wysokość obecny → nowy | Trójkąty |
|---|---|---|---|
| `gebokwiat.py` | Gębokwiat — kwiat z paszczą, miękkie płatki, cebulka, nóżki z korzeni | 5,18 → 5,15 | 5048 |
| `zwijogon.py` | Zwijogon — kameleon, ogon w spirali jako rura w pasy, oczy na wieżyczkach | 3,51 → 3,35 | 5584 |
| `kokosowy_silacz.py` | Kokosowy Siłacz — małpa z kokosami, karwasze z liści, kwiat za uchem | 7,12 → 7,02 | 5870 |
| `pancernik_ruin.py` | Pancernik Ruin — obłe kamienne płyty, turkusowe szwy, ryty-spirale | 4,47 → 4,44 | 7580 |
| `waz_stu_lian.py` | Wąż Stu Lian (strażnik) — splecione pasma liany, ciosany łeb, świecące ślepia | 17,15 → 17,13 | 8586 |

Akcent na potwora: czerwone płatki (Gębokwiat), czerwona krawędź hełmu (Zwijogon), czerwony kwiat (Siłacz), turkusowe świecenie (Pancernik), czerwony kwiat-kaptur (Wąż).

## Jak odtworzyć

```
python -B swiat/dzungla_potwory_candy/render.py robocze <id> [<id> …]
python -B swiat/dzungla_potwory_candy/render.py plansza               # podglad/przed_po.jpg
```

Funkcje renderu są wspólne z Bagnem (`swiat/bagno_potwory_candy/render.py`).

## Do poprawy przed wdrożeniem

- Gębokwiat: liście-ręce chowają się za płatkami od przodu; przesunąć je do przodu.
- Zwijogon: liście-łuski na bokach sterczą jak kolce; położyć bliżej ciała.
- Wąż: ślepia nadal małe względem kaptura; ewentualnie większe.
