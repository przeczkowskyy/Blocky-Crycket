# Potwory Dżungli w naszym stylu — runda 2 (25.12.2026)

Status: **propozycja**, czeka na akceptację Pawła. W grze i w Studio nic się nie zmieniło. Runda 1 (16.12, D-294) została odrzucona (D-296); ta runda powstała na zlecenie Pawła z 25.12 na bazie tamtych szkiców.

Plansza: `podglad/porownanie_v2.jpg` („TERAZ” obok „NOWY”, ta sama kamera, skala i światło; pod spodem atak). `podglad/przed_po.jpg` to stara plansza rundy 1.

| Potwór | Wysokość teraz → nowy | Trójkąty (budżet) | Co się zmieniło |
|---|---|---|---|
| Snapbloom · Gębokwiat | 5,18 → 5,15 | 5108 (6000) | liście-ręce przed płatkami i większe, duże oczy, soczyste kolory |
| Curltail · Zwijogon | 3,51 → 3,50 | 5632 (6000) | turkusowa zieleń, płaskie cętki zamiast sterczących łusek, obły grzebień, wielkie oczy |
| Coconut Brute · Kokosowy Siłacz | 7,12 → 7,32 | 5512 (6000) | karmelowe futro, większy łeb i oczy, naramiennik z kokosa z hibiskusem |
| Ruin Armadillo · Pancernik Ruin | 4,47 → 4,44 | 7388 (7500) | lawendowo-błękitny kamień, świecące ryty, większa głowa i oczy |
| Hundred-Vine Serpent · Wąż Stu Lian | 17,15 → 17,13 | 8586 (9000) | jaskrawa liana, różowo-czerwony kaptur, większy łeb i ślepia |

Kości, zaczepy, klipy i wagi skóry są identyczne z `swiat/postacie/` (kontrola: `python -B swiat/bagno_potwory_candy/karty.py kontrola dzungla`).

## Uwagi przed wdrożeniem
- Gębokwiat jest szerszy (3,55 → 4,63) przez liście.
- Kokosowy Siłacz: kokos w pięści zachodzi na przedramię (schowane w dłoni).
- Pancernik w umiejętności i Wąż w upadku schodzą głową lekko pod ziemię (0,22 i 0,47; teraz 0 i 0,23).
- Zaczepy zostały w dawnych miejscach, więc efekty przy głowie trzeba sprawdzić w Play.

## Jak odtworzyć
    python -B swiat/bagno_potwory_candy/karty.py robocze dzungla <id,id>
    python -B swiat/bagno_potwory_candy/karty.py plansza dzungla
