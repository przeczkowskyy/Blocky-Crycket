# Przepisy Roblox (H = wysokość postaci w studach)

Wartości sprawdzone na petach lasu (`EfektyPetow.luau`). Rozmiary zapisuj w ułamkach H, wtedy efekt pasuje do każdego peta.

| Element | Ustawienia |
|---|---|
| Zbieranie | emiter na kuli 2,1 H; `Shape Sphere`, `ShapeStyle Surface`, `ShapeInOut Inward`; prędkość 2,1–2,5 H; życie 0,36–0,44 s; `VelocityParallel`, `Squash −1`; `:Emit()` 34/s (epic) lub 60/s (legenda), coraz gęściej |
| Błysk | `Attachment` w środku; 1 cząstka; 0,28 s; rozmiar 0,4 → 1,5 → 0,9 H; przezroczystość od 0,2; emisja 1 |
| Fala | płytka z `Decal` (KuzniaPierscien); średnica 0,5 → 2,9 H (epic) lub 3,9 H (legenda); 0,55–0,65 s; `1-(1-x)^4`, znikanie `x^3` |
| Łuna | płytka z miękką kulą `explosion01_implosion_main.dds`; 1,9–2,4 H; przezroczystość 0,25–0,42; puls ±5% |
| Rój / iskry | 18–26 sztuk; prędkość 2,2–5 H; `Drag` 4,5–5 (szybki start, hamowanie); rozmiar 0,22 → 0,16 → 0 H |
| Liście | 14 sztuk; prędkość 1,8–3 H; `Drag` 2,6; opad −1,5 H; obrót ±220°/s; rozmiar 0,12 H |
| Słup | dwa `Beam` (szeroki kolor + wąski jasny); wysokość 3,2 H; szerokość w 0,1 s do pełnej, potem do zera w 0,75 s |
| Kryształy | 2 × `CornerWedge` (duży i mały odłamek); wyrastanie 0,24 s z przestrzeleniem; opóźnienia po 0,018 s; chowanie 0,4 s |
| Kwiat | 2 spłaszczone elipsoidy na krzyż + środek Neon; pula 12; w marszu co 0,24 s, żyje 1,5 s |
| Wstęga | `Trail`; szerokość 0,07–0,09 H; 0,5 s; `FaceCamera`; `WidthScale` 1 → 0; dwa kolory |
| Płomyki | `VelocityParallel` + `Squash −0,7`, przyspieszenie w górę 1,3 H; 14 sztuk w popisie |
| Krąg run | 6 krzyżyków z 2 bloków Neon; wstają 1,3 s przed uderzeniem, po nim rozjeżdżają się 0,98 → 1,73 H w 0,55 s |
| Korona wody | 12 elipsoid po paraboli `4·h·x·(1−x)`, 0,95 s; długość rośnie z prędkością, na szczycie jest kroplą |
| Bańki | grafika pierścienia zamiast kuli, emisja 0,55 (przy 0,1 wychodzą szare) |
| Kręgi ryku | 3 pionowe płytki z pierścieniem co 0,13 s; 0,25 → 1,4 H, lecą 1,35 H przed siebie; naklejka też od spodu, żeby było widać zza pleców |
| Kępy liści | 8 × 3 elipsoidy; fala od przodu do tyłu (opóźnienie do 0,22 s) |
| Ślad w marszu | kwiat, krąg na wodzie albo łapa; co 0,22–0,26 s, żyje 1–1,5 s |
| Płomień latarenki | jasność = suma dwóch sinusoid o niewspółmiernych częstościach (7,3 i 12,1), nie losowanie |

## ParticleEmitter — co warto pamiętać
- Przezroczystość wygaszaj na **początku i końcu** życia, inaczej cząstki „wskakują”.
- `LightInfluence = 0` uniezależnia od oświetlenia. `Brightness` działa tylko przy `LightInfluence < 1`.
- `Drag` = czas do utraty połowy prędkości liczony wykładniczo: duży start i duży drag dają wybuch.
- Duże, nakładające się przezroczyste cząstki kosztują najwięcej (wypełnianie ekranu), liczba małych mniej.
- `Shape` działa tylko, gdy rodzicem jest część.
- `LockedToPart = true`, gdy efekt ma jechać z postacią. Ślad w świecie: `false`.
- `TimeScale = 0` służy do zatrzymania przy zrzucie, ale krótkie cząstki zdążą zgasnąć — lepiej zrzut na żywo.

## Sprężyna (uszy, ogon, kamera)
`v += (-k*(x-cel) - d*v)*krok; x += v*krok` — niedotłumiona, gdy `d² < 4k`. Podążanie: `pos:Lerp(cel, 1 - exp(-szybkosc*dt))`, dzięki czemu nie zależy od FPS.

## Znaki obrotów w klipach (układ danych: przód +Z, lewa +X)
X+ = skłon w przód, dla nogi X− = w przód. Z+ dla kończyn L = na zewnątrz, dla P odwrotnie.
