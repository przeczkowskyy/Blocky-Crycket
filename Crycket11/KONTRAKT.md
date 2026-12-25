# Jak złożony jest pojedynek (umowa dla każdego strzału i każdej obrony)

Każdy strzał ma działać z każdą obroną i z obydwoma wynikami. `Skladanka.luau` bierze pliki z `Wspolne/`, dokłada `Ataki/<strzał>/`, potem `Obrony/<obrona>/` (plik o tej samej nazwie zastępuje wcześniejszy) i nazywa całość `…Gol` albo `…Obrona`.

| Strzał | folder | | Obrona | folder |
|---|---|---|---|---|
| Galaxy Yarn | `klebek` (wzór) | | Cardboard Titan | `tytan` (wzór) |
| Inkborn Dragon | `smok` | | Lucky Fortress | `twierdza` |
| Nine Lives | `zycia` | | Tidal Claw | `fala` |
| Sonic Fracture | `dzwiek` | | | |
| Zero Hour | `czas` | | | |
| Plain Kick (bez skilla) | `zwykly` | | Rookie Keeper (bez skilla) | `zwykla` |

## Folder strzału
- `Strzal.luau` — `nowy(dom, sc)`, `ustaw(t, r)`, `schowaj()`, `plansza(t, uk, kcf)`, `sila(t)`; funkcje modułu `pilka(t)`, `obrot(t)`, tabela `WSTRZASY`.
- `Kot.luau`, `DaneKota.luau` — strzelec: pozy, strój. Metody budowy i portretu muszą zostać takie jak w `klebek/Kot.luau`, bo korzysta z nich `Bramkarz.luau` i `Starcie.luau`. Po golu kot się cieszy, po obronie jest zawiedziony.
- `StylAtaku.luau` — barwy planszy, `moc` (siła na planszy i na karcie skilla; im więcej gwiazdek, tym większa), `godlo`, krople, błysk. Opcjonalnie `obrecz(nr)`, `drobina(ziarno)`.
- Wpis w `zrodla/wspolne/Skille.luau` (`jp`, `ikona`, `nastroj`, barwy pasów) i w `Katalog.luau` (rzadkość, siła, szczęście). `jp` to te same cztery znaki co `Z1`–`Z4` w `NapisyAtaku.luau`. Liczby na planszach podaje gra (`Skladanka.sily`), a `moc` służy tylko podglądowi.
- `NapisyAtaku.luau` — gotowe, nie ruszać.
- Własne siatki w plikach o niepowtarzalnych nazwach (np. `SiatkiStrzalu.luau`, `DaneSmoka.luau`).
- Duża rzecz przy bramce staje po stronie, którą zostawia obrona: pyta o `StylObrony.odjazd` (zegar Zero Hour: poniżej 0,5 po prawej, inaczej po lewej).
- Skill nie ma własnego świata: gra na boisku. Nastrój boiska na czas skilla (`noc` albo `papier`) wybiera pole `nastroj` w `Skille.luau`.
- Opcjonalnie `Strzal.NITKI = true`: Cardboard Titan zostawia wtedy resztki włóczki.

## Folder obrony
- `Obrona.luau` — te same metody co strzał; funkcje modułu `pilka(t, bramkarz)` (od `SM` do `WRACA`, tylko obrona), `lapy(t)`, `nadgarstki(t)`, `tulow(t)`, tabela `BRYLA` (wymiary bryły, wokół której strzał może coś owinąć), `WSTRZASY`.
  - `lapy(t)` → `{prawa, lewa}`: CFrame dwóch miejsc trzymających piłkę; `nadgarstki(t)` → lista `{cf, bok, dl}`: walce tuż za nimi; `tulow(t)` → CFrame środka bryły. Wszystko w świecie, z tego samego obliczenia, którym rysuje się obrona.
- `Bramkarz.luau`, `DaneBramkarza.luau` — bramkarz: pozy, strój.
- `StylObrony.luau` — jak u strzału, a do tego `PK` (środek piłki w siłowaniu, w układzie bramki) i `odjazd` (0–1, ile miejsca kamera robi obronie).
- `NapisyObrony.luau` — gotowe, nie ruszać.
- Opcjonalnie `Obrona.WODA = true`: strzał może zareagować na wodę (mokre duchy i para w Nine Lives).

## Zasady wspólne
- Czas (`Wspolne/Czas.luau`): kopnięcie `U1`, klaśnięcie bramkarza `KL`, uderzenie w obronę `KON`, plansze `S1`…`PEK`, wynik `KR`/`U2` (gol) albo `SM`/`LAP` (obrona), powrót piłki `WRACA`. Własne chwile trzymaj w swoim pliku. `Czas.GOL` mówi, który wynik.
- Od `U1` do `KON` piłkę prowadzi strzał i kończy w `U.PK`. W siłowaniu piłka jest w `U.PK` (wolno jej drżeć). Gol: od `KR` strzał prowadzi ją do `U.T` w `U2`, potem sam przyprowadza ją do nóg strzelca na `WRACA`. Obrona: od `SM` do `WRACA` prowadzi obrona.
- Strzał nie zakłada, co stoi w bramce: o obronę pyta tylko przez `lapy`, `nadgarstki`, `tulow`, `BRYLA`. Obrona nie zakłada, co leci: nie używa barw ani części konkretnego strzału (woda gasi ogień → woda łapie piłkę).
- **Skill gra tam, gdzie stoi gracz.** Moduły liczą w układzie sceny (`U.O`, `U.B0`, `U.PK`, `U.T`), a `Wspolne/Klocki.luau` przekłada to na boisko: przy strzelcu sztywno, przy bramce bez zmian, w drodze płynnie. Dlatego:
  - każdy zapis `x.m.CFrame = cf` i `lampa.CFrame = cf` to `= L.W(cf)`, a wierzchołki żywej siatki przechodzą przez `L.P(punkt)`; siatka, która jeździ ze swoją częścią (kłębek na piłce), tego nie potrzebuje,
  - `Wstega`, `Smuga`, `dysk` i `Siec` przekładają się same, więc dostają punkty sceny,
  - kierunek do kamery bierz tylko z `r.kcf`, `r.prawo`, `r.naKamere`, `r.przod`,
  - siatki z wierzchołkami w świecie potrzebują narożników co najmniej 100 (`L.naroza(em, 100)`).
- W starciu (5,3–10,35 s) boisko widać między planszami, więc `ustaw(t)` musi się siłować bez skoków. Metoda `plansza` nie jest już wołana.
- Kamerę prowadzi `Atak:ujecie(t)` we `Wspolne/init.luau`: za kotkiem, nad nim, potem z boku toru piłki.
- Żaden plik poza własnym folderem nie jest twój. Zmianę we `Wspolne/` zgłoś głównej sesji.
- Budowa: kawałki, nie jedna wielka siatka na raz; pamięć na siatki jest wspólna z grą.

## Podgląd bez Studio (ok. 7 s)
```
LUAU=<ścieżka do luau.exe> PYTHONUTF8=1 python -B Crycket11/narzedzia/podglad/podglad_gry.py klebek tytan Gol <folder poza repo> -7,13 1.8 2.9 3.4 4.2 5.0 7.6 11.6 12.6 --roz 640x296 --kol 3
```
`-7,13` to miejsce gracza na boisku. Sprawdź kilka: `16,4`, `0,28`, `20,-6`. Wystrój: `--strefa trawa|pustynia|candy`.

Sam ekran (HUD, sklepy, plecak) też da się narysować bez Studio; przykładowa scena: `narzedzia/podglad/ekran_scena.luau`, test przycisków: `ekran_test.luau`.
```
LUAU=<ścieżka do luau.exe> PYTHONUTF8=1 python -B Crycket11/narzedzia/podglad/podglad_ekranu.py <scena.luau> <folder poza repo>
```

## Tempo w grze
Scena trwa 15,7 s, a w grze ok. 8,7 s: `Wspolne/Tempo.luau` przelicza czas gry na czas sceny. Zwykły strzał kontra zwykły bramkarz ma własną krótką oś (`Czas.SZYBKO`, 4,4 s gol, 4,9 s obrona), bo oba pliki stylu mają `PROSTY = true`. Ten sam zbudowany skill gra wiele razy, więc `ustaw(t)` musi zależeć tylko od `t`, bez pamięci poprzednich klatek.

Siatki bierz z `L.siatka()`: u gracza mieści się naraz tylko 8 edytowalnych.
