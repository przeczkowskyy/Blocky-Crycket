# Crycket 11 — prototyp (zabawka do zagrania)

Pomysł Pawła z 24.12.2026. Rudy Crycket biega po cukierkowym boisku, prowadzi piłkę i ładuje skill. Naładowany skill gra **na tym samym boisku**: przy kotku, w locie piłki i w bramce. Z boków wjeżdżają ścięte plansze strzelca i bramkarza, a między nimi cały czas widać grę.

Status: szkic w Studio, nieopublikowany. Niczego nie zmienia w BLOCKY & CRYCKET.

## Jak zagrać
Otwórz `Crycket11/Crycket11.rbxl` w Studio i naciśnij Play. Kotek czeka w szatni. PLAY wyprowadza go przez bramę na boisko (można też wejść w bramę samemu).

| Co | Klawiatura | Pad | Dotyk |
|---|---|---|---|
| wyjście z szatni | Enter | A | PLAY |
| okno SKILLS (co jest założone) | Tab | Y | SKILLS |
| ruch | WASD | lewa gałka | gałka na ekranie |
| otwórz skille | E albo spacja | X | okrągły licznik mocy |
| strzał wybranym skillem | 1 / 2 / 3 | krzyżak: lewo / góra / prawo | ikona skilla |
| pominięcie animacji | Q | B | SKIP |
| powrót do szatni | H | Select | domek |

**Moc** rośnie od prowadzenia piłki (ok. 14 s biegu do pełna, wolniej w miejscu). Licznik ma trzy części. Każda pełna podnosi cyfrę nad kotkiem, zmienia aurę i strój i otwiera kolejne gniazdo:

| Poziom | Moc | Co wchodzi do gniazda | Szansa na gola |
|---|---|---|---|
| 1 | 33% | skille z 1 gwiazdką: Sonic Fracture, Galaxy Yarn | 45% |
| 2 | 67% | do 2 gwiazdek: także Nine Lives, Zero Hour | 60% |
| 3 | 100% | każdy, także Inkborn Dragon | 80% |

Szansa zależy od gwiazdek skilla, nie od gniazda. Strzał zużywa całą moc. Bramkarz losuje jedną z trzech obron. Progi, szanse i gwiazdki: `zrodla/wspolne/Skille.luau`.

## Z czego się składa
- `zrodla/klient/` — pętla gry, ruch, kamera, interfejs, aura, dźwięk. Trzy założone skille przygotowują się w tle, każdy ok. 3–7 s.
- `zrodla/wspolne/` — szatnia, boisko, kotek w ruchu, lista skilli, składanie par, numery grafik (`Grafiki.luau`).
- `zrodla/pojedynek/` — strzały (`Ataki/`), obrony (`Obrony/`) i wspólny silnik (`Wspolne/`). Zasady dla nowego skilla: [KONTRAKT.md](KONTRAKT.md).
- `odlozone/` — dawne osobne światy skilli, już nieużywane.
- `narzedzia/ui_tnij.py`, `ui_tnij2.py` — cięcie dwóch arkuszy UI na części (`assets/processed/Crycket11/`).
- `narzedzia/okno.py` — wgranie źródeł do otwartego okna, Play, zrzuty.
- `narzedzia/podglad/podglad_gry.py` — podgląd skilla na boisku bez Studio, z dowolnego miejsca strzału.

Plik `.rbxl` nie jest w repozytorium: `rojo build Crycket11 -o Crycket11/Crycket11.rbxl`.

## Czego brakuje
- Własnych dźwięków dla wszystkich par. Dziś gra to, co jest wgrane; Galaxy Yarn i Cardboard Titan nie mają własnych.
- Próby na prawdziwym telefonie (układ sprawdzony w symulatorze małego telefonu) i na padzie.
- Sprawdzenia japońskich napisów przez kogoś, kto zna język.
