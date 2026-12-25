# Potwory Dżungli w naszym stylu — runda 2 (25.12.2026)

Status: wszystkie pięć potworów podmienione w Studio (D-347, Paweł 25.12.2026). Podmiana: `swiat/las_potwory_candy/wdroz_neon.py wstaw`, potem `swiat/test_walki2/zbuduj.py --tylko-aktorzy`. Runda 1 (16.12, D-294) została odrzucona (D-296); ta runda powstała na zlecenie Pawła z 25.12 na bazie tamtych szkiców.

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


## Runda 3 (25.12.2026): groźniejsze wersje (status: propozycja, czeka na Pawła)

Paweł: groźniej i bardziej epicko, bez dodawania rzeczy. Przerobione od nowa: Ruin Armadillo, Coconut Brute, Hundred-Vine Serpent. **Gębokwiat i Zwijogon bez zmian od v2.** Plansza: `podglad/porownanie_v3.jpg` (v2 zostaje). Opis i liczby w tej sekcji zastępują wcześniejsze dla tych trzech.

| Potwór | Trójkąty | Wysokość (teraz → nowa) | Szerokość (teraz → nowa) |
|---|---|---|---|
| Ruin Armadillo | 5698 | 4,47 → 4,61 | 3,69 → 4,31 |
| Coconut Brute | 3068 | 7,12 → 7,22 | 6,44 → 7,18 |
| Hundred-Vine Serpent | 4584 | 17,15 → 17,16 | 10,97 → 11,02 |

Kości, zaczepy, klipy i wagi: identyczne z obecnymi.

Pozostałe przenikania (kontrola co 2 klatki):
- Armadillo: nasady przednich łap chowają się w pancerzu; w umiejętności róg nosa schodzi pod ziemię 0,23, w upadku bok 0,32.
- Brute: szersze bary stykają się z przedramionami w umiejętności, radości i upadku.
- Serpent: płatki kaptura wchodzą w szyję (z zewnątrz niewidoczne).


## Runda 4 (25.12.2026): Brute przerobiony, kolory całej trójki (status: propozycja, czeka na Pawła)

Plansza: `podglad/porownanie_v4.jpg` (TERAZ / POPRZEDNIO v3 / NOWY, pod spodem atak). Gębokwiat i Zwijogon bez zmian.

- **Coconut Brute:** bez spiczastych trójkątów; grube tępe płaty futra, kopuła czaszki, płaski pysk i dwa kły, szerokie liście, jaśniejsze kokosy widoczne pod palcami. Futro od 25.12 (16:25) w brązach starego modelu, na polecenie Pawła; wcześniej w v4 było niebieskofioletowe. Paleta na górze pliku.
- **Serpent i Armadillo:** kształt jak w v3, tylko jaśniejsze barwy (Serpent żywo zielony z jasnym brzuchem, Armadillo jaśniejsze płyty).

| Potwór | Trójkąty | Wysokość (teraz → nowa) | Szerokość (teraz → nowa) |
|---|---|---|---|
| Coconut Brute | 3836 | 7,12 → 7,01 | 6,44 → 6,64 |

Kości, zaczepy, klipy i wagi: identyczne z obecnymi.
