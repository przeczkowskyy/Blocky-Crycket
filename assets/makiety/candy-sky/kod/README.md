# Kod makiet Candy Sky

Skrypty, które narysowały makiety z `assets/makiety/candy-sky/` (decyzja kierunku D-249). Rysują **obrazy** (Pillow + numpy) i filmy klatka po klatce (ffmpeg). **Nie są to okna Roblox i niczego nie przenoszą do gry ani do Studio.**

## Jedna komenda

```
python assets/makiety/candy-sky/kod/zbuduj.py                # makiety 21–41 do kod/wynik/ (poza gitem)
python assets/makiety/candy-sky/kod/zbuduj.py --do-repo      # i podmienia pliki 21_…–41b_… w assets/makiety/candy-sky/
python assets/makiety/candy-sky/kod/zbuduj.py --bez-filmow   # szybciej, bez animacji
```

Potrzebne: Python 3 z Pillow i numpy, `ffmpeg` na PATH. Grafiki z `assets/processed/`, kadry z gry z `panel/dane/raporty/`.

## Co jest czym

| Skrypt | Makiety |
|---|---|
| `okna2_candy_makieta.py` | 21 kuźnia, 22 ulepszanie ocen, 25 questy, 26 mistrz gier, 27 podpowiedzi, 28 tabliczki wrogów, 29 karta jajka (oraz stare wersje 23 i 24) |
| `ench_candy_makieta.py` | 24 enchanter (wersja 2), 30 szanse, 31 księga, 33 karty wyniku |
| `kolo_anim2.py` | 23 koło ocen i klatki filmu 23b |
| `bebny_candy_makieta.py` | 32, 34, 35 bębny na scenach maga i kowala |
| `walka_candy_makieta.py` | 36 ekran walki, 37 części walki, 38 szuflada questów |
| `okna3_candy_makieta.py` | 39 LEVEL UP (+ film 39b), 40 dymki, 41 wyklucie jajka (+ film 41b) |
| `walka_staty_makieta.py` | 42 ekran walki z panelami statystyk (na kadrze 36) |
| `zakladka_umiejetnosci_makieta.py` | 46 zakładka SKILLS w oknie drzewka (samodzielny: tylko pliki z `assets/processed/`, `python …/zakladka_umiejetnosci_makieta.py [wyjście.jpg]`) |

Wszystkie skrypty biorą te same argumenty: `<wejscie/arkusz_czesci.png> <wejscie/okno_eq.png> <wejscie/tlo_miasteczko.jpg> <repo> <katalog_wyjścia> [nazwy…]`. Wspólne funkcje (ramki, pigułki, guziki, kafle, napisy) są w łańcuchu: `_dz_glowa.py` → `indeks_candy_makieta.py` → `pety_candy_makieta.py` → `okna2_candy_makieta.py` → `ench_candy_makieta.py` → reszta (każdy skrypt wczytuje początek poprzedniego przez `exec`).

- `wejscie/` — arkusz części Candy Sky (z generacji Higgsfield), okno ekwipunku, zrzut miasteczka ze Studio.
- `fonty/` — Luckiest Guy (Apache 2.0) oraz Bangers, Denk One, Fredoka, Montserrat, Nunito, Titan One (SIL OFL) z Google Fonts.
- `pety_candy/pety_ikony/` — małe ikony (gwiazda, kłódka, ptaszek…).
- `archiwum/` — skrypty makiet 01–20 (HUD, ekwipunek, drzewko, karta przedmiotu, ekran ładowania, sklep Robux, wybór klasy, wycinanie ikon). Każdy ma w pierwszej linii swoje argumenty; potrzebują też własnych plików wejściowych, których tu nie ma, więc `zbuduj.py` ich nie uruchamia.

## Do gry

Przeniesienie do gry to osobna praca: zestaw części Candy Sky jako pliki PNG (z tego samego kodu), wgranie ich do Roblox (tylko po „tak” człowieka) i przebudowa każdego okna (jego builder GUI i skrypt klienta) z próbą w Play. Zadanie: `B&C/Produkcja/Zadania.md`, „Candy Sky do gry jedną komendą”.
