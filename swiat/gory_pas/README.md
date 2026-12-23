# Góry-pas — szkic 2 (Whipcream Peaks)

**Stan: szkic do oceny Pawła, nie gotowa mapa.** Źródło układu: `B&C/Gra/Góry — plan krainy (propozycja).md` §1, §2, §8 (plan ma
status „propozycja”; budujemy według niego na mocy D-311). Język brył i paleta: `swiat/gory_potwory/README.md`,
`swiat/gory_potwory/granit.py` (D-314, D-315). Z pasa Pustyni wzięta jest tylko technika i wymiary (pole gry 72 st, kulisy po 24 st,
ściana na |v| = 38, szkielet przycinarki), kompozycja i bryły są własne.

**Od 23.12.2026 mapa jest w grze (D-328, polecenie Pawła), jeszcze nieopublikowana.** W Studio stoi krótka wersja `Workspace/GoryPas`
(`krotki/`, 420 st, 3415 części) zaraz za bramą Pustyni i dalekie tło `Workspace/GoryPasTlo` (`tlo.py`, 416 części). Dalekie tło całej mapy
(`swiat/miasteczko_bazar/otoczenie.py`) zaczyna się od Gór morzem chmur. Szkicu `GoryPasSzkic` już nie ma. Ocena wyglądu: pytanie 264.
Walki, nagrody i testy: `swiat/gory_pas_gra/README.md`.

Po zmianie mapy: `generuj.py` → `python -B swiat/biomy/przycinarka.py --tylko gory` → `python -B swiat/gory_pas_gra/generuj_dane.py`.

## Jak uruchomić

```
python -B swiat/gory_pas/generuj.py                # plan_gor.json + czesci.json + znaczniki.json i raport kontroli
python -B swiat/gory_pas/generuj.py --wyj <plik>   # części do innego pliku (próby poza repo)
python -B swiat/gory_pas/generuj.py --bez-swiatla --wyj <plik>   # kolory projektu, bez dosycenia pod światło gry
python -B swiat/gory_pas/podglad.py                # plansze z Blendera → podglad/*.jpg (ok. 6 min, wspólna kolejka Blendera)
python -B swiat/gory_pas/podglad.py --robocze --tylko oczy_krag,land_rog   # klatki próbne 640 px do %TEMP%/gory_pas_robocze
python -B swiat/gory_pas/podglad.py --robocze --kolory-gry                # to samo z czesci.json (kolory dosycone)
```

Generator jest deterministyczny (ziarno 21). Stan szkicu 2: **5716 części** (bloki 3083, kliny 1618, walce 467, kule 548; Neon 57,
bez półprzezroczystych; 46% z kolizją) przy celu ok. 9000 i limicie 12 000. Pliki:

| Plik | Co robi |
|---|---|
| `plan.py` → `plan_gor.json` | jedyne źródło układu: strefy, przejścia, zagrody (pętle potworów), arena Strażnika, landmarki, oś Szlaku, szkielet przycinarki |
| `kontekst.py` | paleta projektu (granit z `gory_potwory` + kolory gruntu, podłóg zagród, drewna, flag), stałe pasa, wysokości tarasów, pomocnik „czy miejsce wolne” |
| `swiatlo.py` | kolory pod światło gry: `kolor_pod_swiatlo` (własna kopia metody z Pustyni) — ostatni krok generatora |
| `bryly.py` | własny język brył: głaz, turnia, ława skalna z warstwami łupka, kopczyk, świerk, kosodrzewina, szałas, dzwon, słup z dzwonkiem, menhir z runą, murek, sopel, kamienna owca |
| `teren.py` | płyty gruntu, łaty, smugi nawianego śniegu, Szlak Dzwonków, potok z kładką, szczelina z mostem linowym, urwisko i morze chmur |
| `miejsca.py` | Obóz, zagrody ze znakami, landmarki stref, przejścia (Skalne Wrota z płyt łupka), Krąg Pasterza, Brama Lodowca |
| `kulisy.py` | lewa ściana z trzech tarasów, grań (grupy szczytów, dwa plany), wodospad, prawa strona, Krzywy Róg, kolejka, słupy Szlaku, niewidzialne ściany, drobiazgi |
| `generuj.py` | składa wszystko, dosyca kolory, sprawdza reguły pasa, zapisuje `czesci.json` i `znaczniki.json` |
| `podglad.py` | ujęcia i plansze; sylwetki skali (gracz, potwory, rama Strażnika) dokładane tylko do renderu |

Kontener w części: `Workspace/GoryPas` (do 23.12.2026 szkic nazywał się `GoryPasSzkic`, żeby serwer Pustyni nie otworzył bramy za wcześnie).

## Kolory: projekt a gra

Oświetlenie miejsca w Studio rozjaśnia pastele (szkic 1: łąka prawie miętowa, ubity plac kremowy). Dlatego `generuj.py` na końcu
puszcza `swiatlo.pod_swiatlo_gry`: nasycenie w górę, jasność w dół, odcień bez zmian, Neon i biel prawie nietknięte. Mediana
nasycenia części rośnie z 0,26 do 0,44, mediana jasności spada z 0,81 do 0,72 (przyjęte krainy: ok. 0,6 i 0,75 — Góry mają dużo
śniegu i bladego granitu, więc nasycenie jest niższe).

- `czesci.json` w repozytorium ma **kolory do gry** (dosycone). W Blenderze wyglądają za ciemno — to zamierzone.
- Plansze w `podglad/` pokazują **kolory projektu** (`--bez-swiatla`), bo Blender nie ma światła gry.
- Stałe dosycenia są te same co w Pustyni. **Nie były sprawdzone dla Gór w Studio** — po przebudowie trzeba porównać zrzut
  i w razie czego zmienić `SWIATLO_NASYCENIE` / `SWIATLO_JASNOSC` w `swiatlo.py`.

## Układ

Współrzędne jak w pozostałych pasach: u wzdłuż, v w poprzek (v > 0 = prawa ręka idącego), świat = (1100 + u; y; −700 + v).
Wejście (brama z Pustyni) u = 3754, przybycie u = 3774, Brama Lodowca u = 4694; części od u 3756 do 4726. Niżej `o` = u − 3754.

Kompozycja jest niesymetryczna: **lewa strona to trzy tarasy rosnące w górę aż do grani i Krzywego Rogu, prawa to urwisko
z barierką, morze chmur i szczyty wystające z chmur**. Tylko Przełęcz Wiatrów ma ścianę po obu stronach (z dwoma oknami na chmury).
Zagrody leżą po jednej stronie Szlaku na zmianę, wysokie rzeczy po przeciwnej. Układ, długości stref, miejsce Krzywego Rogu
i pozycje landmarków są takie jak w szkicu 1 (czekają na odpowiedź ludzi, pytanie #264).

| o | Strefa | Landmark | Grunt | Podłoga zagrody (kontrast z potworem) |
|---|---|---|---|---|
| 2–70 | 0 · Base Camp | stacja kolejki linowej z czerwonym dachem (prawo) | łąka, ubity plac | — |
| 82–274 | 1 · Bell Meadows — 3 zagrody Bellhorn Ram | Drzewo Dzwonków (prawo) | jasna łąka | beżowy wydeptany wybieg z sianem; paliki z dzwonkiem |
| 294–486 | 2 · Whistle Burrows — 3 zagrody Cragtooth Marmot | Zębata Skała z kryształowymi siekaczami (lewo) | blada murawa z piargiem | soczysta darń z kopcami ziemi; kopczyki z chorągiewką |
| 502–694 | 3 · Windy Pass — 3 zagrody Windcairn | Wodospad Welon — trzy kaskady w lewej ścianie | jasny chłodny łupek, smugi śniegu | biały firn z ciemnym obrzeżem; ośnieżone kopczyki |
| 710–810 | 4 · Avalanche Ledge — 1 zagroda Rimebeard Yeti | Jaskinia Sopli pod nawisem śniegu (lewo) | śnieg | niebieski lód z pęknięciami; tyczki lawinowe |
| 826–914 | 5 · Shepherd's Ring — arena Strażnika, r 26 | krąg 10 menhirów, Wielki Dzwon na wieży, Krzywy Róg (ok. 110 st) | miętowa murawa | jasna posadzka z ciemnym obrzeżem, 12 promieniami i spiralą |
| 914–972 | 6 · Gate to the Glacier | łuk i wrota z lodu, za nimi język lodowca | lód | — |

Przejścia: Furtka Hali (o 70–82), potok z kładką z bali (274–294), Skalne Wrota (486–502), szczelina z mostem linowym (694–710),
Brama Kopczyków (810–826).

## Co zmienił szkic 2

1. **Kolory pod światło gry** — `swiatlo.py`, opis wyżej.
2. **Wietrzna Przełęcz** — grunt jaśniejszy i chłodniejszy, czoło ścian po obu stronach ciemniejsze; mech i kosodrzewina przy
   stawie wodospadu, 46 smug nawianego śniegu w jednym kierunku. Porosty na czołach to nieliczne kępki po 3–6 małych kawałków
   (0,5–1,4 st, wtopione w skałę na 0,1 st) w stonowanej ochrze, rdzy i szarozieleni (`bryly.porost`; po dosyceniu pod światło gry
   B38D43, 9A5D3B, 7D9868). Pierwsza wersja — duże płaskie prostokąty — wyglądała w grze jak jaskrawe naklejki; poprawka 21.12
   po obejrzeniu w Studio. Porosty mają własne losowanie (`kulisy._los_porostow`), więc zmiana ich liczby nie przestawia reszty mapy.
3. **Skalne Wrota** — zamiast dwóch turni: po pięć (lewo) i cztery (prawo) wielkie płyty łupka oparte o siebie i pochylone ku
   przejściu, nad Szlakiem zaklinowany głaz z czapą śniegu, bez porostów (spód ok. 13 st). Prześwit przy gruncie ok. 20 st, na wysokości głowy ok. 17 st
   (w szkicu 1 było 30) — `plan.py` ma to wpisane.
4. **Grań** — `kulisy.gran`: 14 grup po 2–4 szczyty, 14 przełączek, 4 szczyty dominujące (po jednym na Halę, Nory, Przełęcz
   i Półkę; w Kręgu dominuje Krzywy Róg), 12 bledszych szczytów drugiego planu za przełączkami.
5. **Zagrody** — obrzeże i podłoga w dwóch tonach, cztery znaki 3–4 st na obrzeżu każdej zagrody (34 łącznie), wszystkie dalej niż
   13,6 st od węzłów pętli; łaty gruntu nie wchodzą już na zagrody.
6. **Kontrast z potworami** — tabela wyżej; posadzka areny jest jasna, a śnieg wokół niej usunięty, żeby było widać obrys.
7. **Szlak Dzwonków** — 20 słupów z dzwonkiem (wysokość 6,4 st, większy dzwon, chorągiewka) co 28–36 st; dwie przerwy po 64 st
   wypadają na Skalnych Wrotach i moście linowym, jedna 60 st na kładce. Nad Szlakiem nic nie wisi niżej niż 12 st.
8. **Oś Szlaku** — punkty kontrolne trafiają w środki zagród (452, 537, 660).

## Reguły sprawdzane przez generator

- zakres: wszystko w u 3756…4726, |v| ≤ 90, y ≥ −30;
- plac walki: w promieniu 12 st od węzłów pętli potworów nic wyższego niż 1,6 st;
- Szlak: pas 7,5 st wolny na wysokości 0,6–7 st; sznury i liny nad Szlakiem nie niżej niż 12 st;
- budżet: cel ok. 9000 części, twardy limit 12 000, Neon ≤ 300; do tego `Scena.sprawdz()` (duplikaty, migotanie).

Wynik szkicu 2: zakres 0, Szlak 0, sznury 0, plac walki 1, biblioteka 2. Znane ostrzeżenia, zostawione świadomie:
- `plac_walki`: „Kolejka lina” — kontrola liczy prostopadłościan obejmujący ukośną linę; sama lina mija najbliższy węzeł o ponad 14 st
  i wisi tam ok. 15 st nad ziemią;
- migotanie „Wodospad” i „Wodospad smuga” ↔ „Niewidzialna ściana” — druga bryła jest niewidzialna.

## Co jest szkicem, a czego nie sprawdzono

- **Szkic 2 nie był budowany w Studio.** Dosycenie kolorów, czytelność zagród i słupów z kamery gracza, przejście przez Skalne Wrota
  i kolizje płyt są sprawdzone tylko na renderach z Blendera i regułach generatora.
- **Przycinarka nie była uruchamiana.** Landmarki i zagrody stoją w odcinkach `zostaw` (szkielet Pustyni przesunięty o 940), a Szlak
  na brzegach cięć leży na osi, ale wpisu „gory” w `swiat/biomy/wymiary_pasa.json` nie ma — propozycja wpisu jest w `plan_gor.json`
  → `przycinarka_propozycja_wpisu`. Bez wpisu pasa nie da się skrócić ani zbudować wspólnymi narzędziami.
- Nie było testu na telefonie ani pomiaru wydajności.
- Nie ma `sprawdz.py` w stylu Pustyni (wchodzenie postaci na progi, szczeliny w kolizji), własnego dalekiego tła (`tlo.py`), kulis od
  strony wejścia ani trasy przelotu kamery.
- Pustynia ma u swojej bramy zapowiedź Gór (`ZapowiedzGor`) — przed budową obu pasów obok siebie trzeba ją zdjąć albo uzgodnić.
- Uproszczenia wobec planu krainy: kolejka stoi (wagonik nieruchomy), nie ma orłów, tęczy nad wodospadem, ukrytej groty, efektów
  śniegu i wiatru, dźwięku dzwonów ani Jajka Szczytów (jest tylko podest gniazda w Obozie).
- Sylwetki skali z plansz (grupa `_Skala`) nie są częścią `czesci.json`.
