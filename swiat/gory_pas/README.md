# Góry-pas — szkic 1 (Whipcream Peaks)

**Stan: szkic do oceny Pawła, nie gotowa mapa.** Nic nie stoi w Roblox Studio. Źródło układu: `B&C/Gra/Góry — plan krainy (propozycja).md`
§1, §2, §8 (plan ma status „propozycja”; budujemy według niego na mocy D-311). Język brył i paleta: `swiat/gory_potwory/README.md`,
`swiat/gory_potwory/granit.py` (D-314, D-315). Z pasa Pustyni wzięta jest tylko technika i wymiary (pole gry 72 st, kulisy po 24 st,
ściana na |v| = 38, szkielet przycinarki), kompozycja i bryły są własne.

## Jak uruchomić

```
python -B swiat/gory_pas/generuj.py                # plan_gor.json + czesci.json + znaczniki.json i raport kontroli
python -B swiat/gory_pas/generuj.py --wyj <plik>   # części do innego pliku (próby poza repo)
python -B swiat/gory_pas/podglad.py                # plansze z Blendera → podglad/*.jpg (ok. 3–5 min, wspólna kolejka Blendera)
python -B swiat/gory_pas/podglad.py --robocze --tylko oczy_krag,land_rog   # klatki próbne 640 px do %TEMP%/gory_pas_robocze
```

Generator jest deterministyczny (ziarno 21). Stan szkicu 1: **5228 części** (bloki 2673, kliny 1643, walce 347, kule 565; Neon 57,
bez półprzezroczystych; 46% z kolizją) przy celu ok. 9000 i limicie 12 000 — jest zapas na dopracowanie. Pliki:

| Plik | Co robi |
|---|---|
| `plan.py` → `plan_gor.json` | jedyne źródło układu: strefy, przejścia, zagrody (pętle potworów), arena Strażnika, landmarki, oś Szlaku, szkielet przycinarki |
| `kontekst.py` | paleta (granit z `gory_potwory` + kolory gruntu, drewna, flag), stałe pasa, wysokości tarasów, pomocnik „czy miejsce wolne” |
| `bryly.py` | własny język brył: głaz, turnia (krzywy szczyt z nierówną czapą), ława skalna z warstwami łupka, kopczyk, świerk, kosodrzewina, szałas, dzwon, menhir z runą, murek, sopel, kamienna owca |
| `teren.py` | płyty gruntu, łaty, Szlak Dzwonków, potok z kładką, szczelina z mostem linowym, urwisko i morze chmur |
| `miejsca.py` | Obóz, zagrody, landmarki stref, przejścia, Krąg Pasterza, Brama Lodowca |
| `kulisy.py` | lewa ściana z trzech tarasów, grań turni, wodospad, prawa strona (barierka, szczyty w chmurach, ściana przełęczy), Krzywy Róg, kolejka, niewidzialne ściany, drobiazgi |
| `generuj.py` | składa wszystko, sprawdza reguły pasa, zapisuje `czesci.json` i `znaczniki.json` |
| `podglad.py` | ujęcia i plansze; sylwetki skali (gracz, potwory, rama Strażnika) dokładane tylko do renderu |

Kontener w części: `Workspace/GoryPasSzkic` (celowo nie `GoryPas`, żeby serwer Pustyni nie otworzył bramy do szkicu).

## Układ

Współrzędne jak w pozostałych pasach: u wzdłuż, v w poprzek (v > 0 = prawa ręka idącego), świat = (1100 + u; y; −700 + v).
Wejście (brama z Pustyni) u = 3754, przybycie u = 3774, Brama Lodowca u = 4694; części od u 3756 do 4726. Niżej `o` = u − 3754.

Kompozycja jest niesymetryczna: **lewa strona to trzy tarasy rosnące w górę aż do grani turni i Krzywego Rogu, prawa to urwisko
z barierką, morze chmur i szczyty wystające z chmur**. Tylko Przełęcz Wiatrów ma ścianę po obu stronach (z dwoma oknami na chmury).
Zagrody leżą po jednej stronie Szlaku na zmianę, wysokie rzeczy po przeciwnej.

| o | Strefa | Landmark | Grunt |
|---|---|---|---|
| 2–70 | 0 · Base Camp | stacja kolejki linowej z czerwonym dachem (prawa strona) | łąka, ubity plac |
| 82–274 | 1 · Bell Meadows — 3 zagrody Bellhorn Ram | Drzewo Dzwonków (słup z dzwonami i chorągiewkami na tle nieba, prawo) | jasna łąka |
| 294–486 | 2 · Whistle Burrows — 3 zagrody Cragtooth Marmot | Zębata Skała z kryształowymi siekaczami (lewo) | blada murawa z piargiem |
| 502–694 | 3 · Windy Pass — 3 zagrody Windcairn | Wodospad Welon — trzy kaskady w lewej ścianie | łupek, zaspy pod ścianą |
| 710–810 | 4 · Avalanche Ledge — 1 zagroda Rimebeard Yeti | Jaskinia Sopli pod nawisem śniegu (lewo) | śnieg |
| 826–914 | 5 · Shepherd's Ring — arena Strażnika, r 26 | krąg 10 menhirów, Wielki Dzwon na wieży, nad wszystkim Krzywy Róg (ok. 110 st) | miętowa murawa, posadzka z łupka |
| 914–972 | 6 · Gate to the Glacier | łuk i wrota z lodu, za nimi język lodowca | lód |

Przejścia: Furtka Hali (o 70–82), potok z kładką z bali (274–294), Skalne Wrota (486–502), szczelina z mostem linowym (694–710),
Brama Kopczyków (810–826).

## Reguły sprawdzane przez generator

- zakres: wszystko w u 3756…4726, |v| ≤ 90, y ≥ −30;
- plac walki: w promieniu 12 st od węzłów pętli potworów nic wyższego niż 1,6 st;
- Szlak: pas 7,5 st wolny na wysokości 0,6–7 st; sznury i liny nad Szlakiem nie niżej niż 12 st;
- budżet: cel ok. 9000 części, twardy limit 12 000, Neon ≤ 300; do tego `Scena.sprawdz()` (duplikaty, migotanie).

Znane ostrzeżenia, zostawione świadomie:
- `plac_walki`: „Kolejka lina” — kontrola liczy prostopadłościan obejmujący ukośną linę; sama lina mija najbliższy węzeł o ponad 14 st
  i wisi tam ok. 15 st nad ziemią;
- migotanie „Wodospad ↔ Niewidzialna ściana” — druga bryła jest niewidzialna.

## Co jest szkicem, a czego nie sprawdzono

- **Przycinarka nie była uruchamiana.** Landmarki i zagrody stoją w odcinkach `zostaw` (szkielet Pustyni przesunięty o 940), a Szlak
  na brzegach cięć leży na osi, ale wpisu „gory” w `swiat/biomy/wymiary_pasa.json` nie ma — propozycja wpisu jest w `plan_gor.json`
  → `przycinarka_propozycja_wpisu`. Bez wpisu pasa nie da się skrócić ani zbudować wspólnymi narzędziami.
- Nie było budowy w Studio, przejścia postacią, testu na telefonie ani pomiaru wydajności. Kolory dobrane wprost, bez przeliczenia pod
  światło gry (`kolor_pod_swiatlo`); rendery są z Blendera (EEVEE), nie ze Studio.
- Nie ma `sprawdz.py` w stylu Pustyni (wchodzenie postaci na progi, szczeliny w kolizji), dalekiego tła (`tlo.py`), kulis od strony
  wejścia ani trasy przelotu kamery.
- Pustynia ma u swojej bramy zapowiedź Gór (`ZapowiedzGor`) — przed budową obu pasów obok siebie trzeba ją zdjąć albo uzgodnić.
- Uproszczenia wobec planu krainy: kolejka stoi (wagonik nieruchomy), nie ma orłów, tęczy nad wodospadem, ukrytej groty, efektów
  śniegu i wiatru, dźwięku dzwonów ani Jajka Szczytów (jest tylko podest gniazda w Obozie); zagrody to płaskie pola z niskim obrzeżem.
- Sylwetki skali z plansz (grupa `_Skala`) nie są częścią `czesci.json`.
