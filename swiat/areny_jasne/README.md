# Areny walki Las i Dżungla w stylu Candy Sky — makieta

Status: **propozycja** (zlecenie Pawła z 25.12.2026). W Studio nic nie zmieniono.
Plansza TERAZ / NOWA: `podglad/porownanie_v1.jpg`.

| Arena | Części (limit 1200) | Kamery i plac | Horyzont |
|---|---|---|---|
| Las | 1185 | 0 naruszeń | domknięty (≥ 2,0°) |
| Dżungla | 1183 | 0 naruszeń | domknięty (≥ 2,0°) |

## Pliki

- `candy.py` — generator: nakładka na `../areny_walki` (tylko import).
- `las/`, `dzungla/` — `czesci.json`, `znaczniki.json`, `nastroj.json` (Atmosphere i detale), `kontrola.json`, `podglad/`.
- `zrodla/DaneAren.luau` — dane wszystkich sześciu aren (cztery pozostałe bez zmian).
- `bagno/` — porzucona próba (Bagno jest już Candy Sky i zostaje bez zmian); nie wdrażać.
- `czesci.json`, `generuj.py` — starsza próba samej leśnej areny z 10.12, bez związku z tą makietą.

```
python -B swiat/areny_jasne/candy.py
python -B swiat/areny_jasne/candy.py sprawdz [las|dzungla]
python -B swiat/areny_jasne/candy.py podglad [las|dzungla]    # jeden Blender naraz
python -B swiat/areny_jasne/candy.py plansza
```

## Wdrożenie po akceptacji

1. Przenieść `las/` i `dzungla/` (`czesci.json`, `znaczniki.json`) oraz `zrodla/DaneAren.luau` do `../areny_walki`.
2. Przenieść też nadpisania z `candy.py` do `plan.py` i `generuj.py`, inaczej następne uruchomienie
   `areny_walki/generuj.py` przywróci stare areny.
3. Uruchomić `sprawdz.py` i `testy/test_aren.py`, potem `zbuduj.py --tylko las,dzungla` i `zbuduj.py --moduly`.
4. W Play sprawdzić mgłę, jasność posadzek i detale (w Lesie pyłki są teraz przy grupie `Muchomory`).

## Słabsze miejsca

- Kapelusze wielkich muchomorów widać jako schodki z krążków.
- Jasność tła za postaciami: Las 36–42 %, Dżungla 30–43 % bardzo jasnych punktów (próg uwagi 12 %; Pustynia ma 33–37 %).
- Dżungla: zielone potwory na zielonym tle i zielone liście w posadzce — sprawdzić na prawdziwych modelach.
- Podgląd to Blender: bez świateł, Neonu i mgły Roblox.
