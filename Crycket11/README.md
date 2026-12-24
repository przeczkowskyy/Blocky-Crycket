# Crycket 11 — prototyp (zabawka do zagrania)

Pomysł Pawła z 24.12.2026. Rudy Crycket biega po cukierkowym boisku, prowadzi piłkę i ładuje skill. Naładowany skill gra **na tym samym boisku**: przy kotku, w locie piłki i w bramce. Z boków wjeżdżają ścięte plansze strzelca i bramkarza, a między nimi cały czas widać grę.

Status: szkic w Studio, nieopublikowany. Niczego nie zmienia w BLOCKY & CRYCKET.

## Jak zagrać
Otwórz `Crycket11/Crycket11.rbxl` w Studio i naciśnij Play.

| Co | Klawiatura | Pad | Dotyk |
|---|---|---|---|
| ruch | WASD | lewa gałka | gałka na ekranie |
| wybór strzału | cyfry | L1 / R1 | karty u góry |
| strzał (po naładowaniu) | E albo spacja | X / R2 | duży przycisk |
| pominięcie animacji | Q | B | SKIP |

Podejdź do piłki, prowadź ją, aż przycisk pokaże SHOOT!, i strzel. Bramkarz losuje jedną z trzech obron. Gol pada w ok. 6 na 10 strzałów (`SZANSA_GOLA` w `zrodla/wspolne/Skille.luau`).

## Z czego się składa
- `zrodla/klient/` — pętla gry, ruch, kamera, interfejs, dźwięk.
- `zrodla/wspolne/` — boisko, kotek w ruchu, lista skilli, składanie par.
- `zrodla/pojedynek/` — strzały (`Ataki/`), obrony (`Obrony/`) i wspólny silnik (`Wspolne/`). Zasady dla nowego skilla: [KONTRAKT.md](KONTRAKT.md).
- `odlozone/` — dawne osobne światy skilli, już nieużywane.
- `narzedzia/okno.py` — wgranie źródeł do otwartego okna, Play, zrzuty.
- `narzedzia/podglad/podglad_gry.py` — podgląd skilla na boisku bez Studio, z dowolnego miejsca strzału.

Plik `.rbxl` nie jest w repozytorium: `rojo build Crycket11 -o Crycket11/Crycket11.rbxl`.

## Czego brakuje
- Własnych dźwięków dla wszystkich par. Dziś gra to, co jest wgrane; Galaxy Yarn i Cardboard Titan nie mają własnych.
- Próby na telefonie i na padzie.
- Sprawdzenia japońskich napisów przez kogoś, kto zna język.
