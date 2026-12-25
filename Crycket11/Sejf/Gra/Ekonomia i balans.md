---
status: propozycja
tags: [gra, balans]
---
# Ekonomia i balans

Jedyne źródło liczb: `Crycket11/zrodla/wspolne/Katalog.luau`. Tu jest cel i wynik, a nie kopia tabel.

## Cel tempa
| Kiedy | Co |
|---|---|
| 60–90 s | pierwszy gol i zwierzak |
| do 3 min | pierwsze buty i druga bramka |
| ok. 5 min | pierwszy notatnik |
| 20–30 min | pokonany bramkarz pustyni |
| 2–3 h | pokonany bramkarz candy |
| ok. 10 h | najdroższe rzeczy |

- Zawsze jest coś do kupienia w ciągu 2–4 minut grania.
- Najlepiej wychodzi się na mieszaniu treningu i boiska. Samo stanie i kopanie nie może wygrywać.
- Późniejsza strefa zawsze daje więcej niż wcześniejsza.

## Co wyszło w symulacji (25.12.2026, po poprawkach; 100 gier po 24 h)
| Co | Mediana | Cel |
|---|---|---|
| pierwszy gol | 1,3 min | 60–90 s |
| pierwsze buty / druga bramka | 2,0 / 2,4 min | do 3 min |
| bramkarz pustyni | 22 min | 20–30 min |
| bramkarz candy | 2,6 h | 2–3 h |
| najdroższe buty | 9,0 h | ok. 10 h |
| ostatnie, dwudzieste miejsce w zagrodzie | 19,3 h | — |

- To model z założeniami agenta. Prawdziwi gracze będą wolniejsi.
- Samo kopanie nigdy nie dochodzi do pustyni, samo bieganie dochodzi tam rzadko.

## Szybkość i szczęście
Szybszy kotek ładuje szczęście więcej niż proporcjonalnie (`K.PED`). Ile sekund czystego biegu do pełnego wskaźnika:

| Buty | Tempo | Trawa | Pustynia | Candy |
|---|---|---|---|---|
| bez | ×1 | 13 s | 22 s | 37 s |
| piąte | ×1,8 | 7 s | 12 s | 20 s |
| dziewiąte | ×2,9 | 4 s | 8 s | 12 s |
| ostatnie | ×4,4 | 3 s | 5 s | 8 s |

Na candy bez butów obrońcy prawie nigdy nie dają dobiec do pełna.

## Miejsca w zagrodzie
Od 5 do 20, po jednym za monety. Szóste wypada ok. 6. minuty, dziesiąte ok. 15. minuty, piętnaste ok. 2 h, dwudzieste ok. 19 h.

## Słabe miejsca
- **Po bramkarzu candy siła do niczego nie służy.** Potrzebna czwarta strefa albo odrodzenia → [[Pytania otwarte]] 3.
- **Po kilku godzinach zakupy są rzadkie:** między 5. a 10. godziną co 1–2 h, bo przedmiotów jest za mało.
- **Trening leci sam,** więc zostawiona gra nabija siłę.
- Między trawą a pustynią ceny skaczą ok. 25 razy, bo tak skacze dochód.

Powtórzenie: `python -B Crycket11/narzedzia/balans/uruchom.py symulacja` (wymaga zmiennej `LUAU` ze ścieżką do `luau.exe`).
