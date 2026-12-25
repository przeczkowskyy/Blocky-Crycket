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

## Co wyszło w symulacji (25.12.2026, 100 gier po 12 h)
| Co | Mediana | Cel |
|---|---|---|
| pierwszy gol | 1,3 min | 60–90 s |
| pierwsze buty / druga bramka | 1,9 / 2,3 min | do 3 min |
| pierwszy notatnik | 4,3 min | ok. 5 min |
| bramkarz pustyni | 21 min | 20–30 min |
| bramkarz candy | 2,2 h | 2–3 h |
| najdroższe buty | 8,8 h | ok. 10 h |

- Najlepiej wychodzi 40% czasu na treningu. Samo kopanie nigdy nie dochodzi do pustyni, samo bieganie dochodzi tam rzadko.
- Strzał od razu, bez nabijania szczęścia, daje ok. 28 razy mniej monet.
- To model z założeniami agenta. Prawdziwi gracze będą wolniejsi.

## Słabe miejsca
- **Po bramkarzu candy siła do niczego nie służy.** Potrzebna czwarta strefa albo odrodzenia → [[Pytania otwarte]] 3.
- **Po godzinie zakupy są coraz rzadsze** (w drugiej godzinie co ok. 14 min), bo przedmiotów jest za mało.
- **Trening leci sam,** więc zostawiona gra nabija siłę.
- Między trawą a pustynią ceny skaczą ok. 25 razy, bo tak skacze dochód.

Powtórzenie: `python -B Crycket11/narzedzia/balans/uruchom.py symulacja` (wymaga zmiennej `LUAU` ze ścieżką do `luau.exe`).
