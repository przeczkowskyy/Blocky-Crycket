# Film z prawdziwej rozgrywki (reklama w pionie i film na stronę gry)

Tak powstały 26.12.2026 reklama „OUT NOW — One Hit” (wersja 2: 38 s, 1080 × 1920) i film na stronę gry w Roblox (28,6 s, 1920 × 1080).
Scenariusz i opisy: `B&C/Marketing/Zwiastun premierowy — One Hit (scenariusz, propozycja).md`, metoda: `B&C/Marketing/Filmy z Roblox Studio — jak je robimy.md`.

Nagranie leci w trybie Play w zwykłym miejscu gry, ze znacznikiem próby z `tools/studio_mcp.py`: zapis gracza jest nietknięty,
miejsca nie zapisujemy i nie publikujemy, a wszystko dodane do sceny znika po Stop. Media, kawałki filmu i tabele barw leżą
poza repozytorium (`%LOCALAPPDATA%\BlockyCrycket\marketing\`: `nagrania\outnow`, `muzyka`, `robocze`).

## Nagranie (Studio wolne, tryb Edit, praca zgłoszona w `praca.py` z obszarem `studio:Nagrania`)
```
python tools/studio/dzwiek_studio.py studio_cicho       # wycisza samo Studio, nie komputer
python -B sceny.py zapamietaj                           # położenie okna, wraca przez „przywroc”
python -B sceny.py ustaw 480 -400 1607 2204 [spod]      # pion: widok 1088 × 1936, część okna jest poza ekranem; „spod” = pod innymi oknami
python -B sceny.py play Human Warrior                   # + interfejs walki w pionie i pomocnik (kamera, pasek czasu, dziennik)
python -B sceny.py przygotuj                            # samouczek i cutscenki oznaczone jako obejrzane
python -B sceny.py partia [ko praca lv12 …]             # wszystkie ujęcia reklamy jedno po drugim; błąd jednego nie przerywa reszty (kolejność od niskich poziomów)
python -B sceny.py partia awans8 awans12 awans999 walka61   # powtórka samego awansu (kilka miejsc do wyboru) albo samej walki
python -B podglad.py plany.jpg s_8:lesny_slime          # bez Studio: czy kot i potwór są w całości od startu do ciosu (start, bieg, cios)
python -B sceny.py zdjecie proba                        # jedna klatka do sprawdzenia kadru, zanim ruszy nagranie
python -B sceny.py koniec taniec.json '{"probki":[0.5,3.0],"v":0}'    # ostatnia scena: same stopklatki
python -B sceny.py walka las s1 proba s_8 2.0 - -4      # pojedyncza walka wybranym planem kamery
python -B sceny.py stop                                 # zawsze na końcu; potem „przywroc” i studio_glosno
```
Poziomo (zwykła kamera gracza, pełny ekran gry): `ustaw 60 30 2439 1348`, `play Human Warrior poziom`, potem
`python -B poziomo.py poziom:5 walka:s1:h_slime awans:6 stroj:troll bieg:s1`.

### Obraz reklamy wersji 2 (uwagi Karola z 26.12.2026)
- **Walki szeroko:** plany `s_…` pokazują kota i potwora w całości, kamera powoli najeżdża z boku. Po ciosie Strażnika kot odlatuje ok. 4,3 studa do tyłu,
  a po przegranej leży ok. 10 studów od środka walki, więc cel kamery ma na to zapas (`CEL_O`, `sledz`, osobny plan `wynik`). Bez pasków życia i wstęg z nazwami umiejętności
  (`opcje`: `paski`, `umiejetnosci`, `tabliczki`); liczby obrażeń i „CRITICAL!” zostają.
- **Awanse:** `awans_szeroko` sam wybiera kierunek ze słońcem na pyszczku i bez przeszkód, także bez płotów, których promień nie widzi (`CanQuery = false`); łapy wypadają przy 3/4 wysokości kadru.
- **Kuźnia:** `KUZNIA` w `sceny.py` — bez różowej chmury, promieni i krzyżyków, za to z prawdziwymi iskrami przy każdym uderzeniu (zdarzenie `mlot` w dzienniku).
- **Odsłona hełmu w kuźni:** przedmiot obrócony trzy czwarte do kamery, słabe światło ogólne i jedna lampa idąca za kamerą (`POKAZ`); mocniejsze światło robi z niego białą plamę.
- **Jajko:** `pilnujJajka` w pomocniku chowa na czas nagrania podwójny biały błysk, lecące połówki skorupy, słup światła, dwie trzecie konfetti i kolce z popisu peta. Zdarzenie `pekniecie` daje chwilę pęknięcia.
- **Jeden strój naraz:** ubieranie próbą omija okno ekwipunku, więc startowy garnek zostaje pod nowym hełmem. Czyści to `jedenStroj` (w samej grze tego błędu nie ma).
- **Ostatnia scena:** ruchy liczy `taniec.py` (z szybkim podglądem bez Studio), a odtwarza je pomocnik na modelach gry; nagranie idzie wolniej (0,45×), więc film ma więcej prawdziwych klatek.
- **Lista cięć** (`edl.py`) liczy chwile od zdarzeń z dziennika: nowe nagranie samo trafia ciosem w muzykę.
- **Kolejność ciosów losuje gra.** `powrot` powtarza walkę ze Strażnikiem, aż on uderzy pierwszy, a kot skończy jednym ciosem (`wybor` w `finał`; próba trwa ok. 40 s).
- **Najwyższy poziom to 1000.** Dalej awansu nie ma, więc `awans999` startuje od 990 i nagrywa cztery awanse; liczbę LV rysuje montaż.
- **Rozpad Strażnika:** bryły leżą na ziemi +2110 ms po zdarzeniu `dobicie` = false i ta chwila musi wypaść razem z hukiem; od +3128 ms gra pokazuje wstęgę „VICTORY!”.

## Montaż (sam procesor, 3 procesy: ok. 6 s liczenia na sekundę filmu)
```
python -B dzwiekt2.py                                   # ścieżka reklamy z planu (sciezka.py)
python -B montaz_gra.py out.mp4 [--tylko 4-9,12-13]     # lista cięć: edl.py, napisy: nakladki.py, chwile: czasyt2.py
python -B montaz_gra.py --klatka 20.6 a.png 14.8 b.png  # pojedyncze klatki
python -B strona.py dzwiek ; python -B strona.py obraz strona.mp4     # film na stronę gry
python -B odsniez.py awans_1 400 2100 --zapis           # kopia ujęcia bez dużych płatków śniegu przy kamerze
python -B arkusz_nagrania.py a.jpg 330 6 h_boss_3:6400:8300:300       # stykówka nagrania (ms od pierwszego zdarzenia)
python -B arkusz_filmu.py b.jpg out.mp4 196 10 0:18.5:0.5             # stykówka gotowego filmu
python -B migniecia.py out.mp4 216 384                  # błędne pojedyncze klatki
```

## Krótki film z gotowych nagrań
Zmienna `BC_EDL` wybiera listę cięć (domyślnie `edl`); każda lista ma własny folder kawałków w `robocze`. Pierwszy film: „What does 0.5% look like...” (13 s).
```
python -B beben.py r2_kuznia_5                          # raz: która rzadkość stoi w okienku bębna (z barw nagrania)
python -B klip_beben.py dzwiek ; python -B klip_beben.py dzwiek --muzyka    # dwie ścieżki: same efekty i z muzyką
BC_EDL=klip_beben python -B montaz_gra.py film.mp4      # ok. 100 s; drugą ścieżkę podmienia ffmpeg z -c:v copy
```

Drugi film: „LV 7 vs LV 999, same boss...” (11 s, `klip_poziomy.py`): dwa okna naraz. Górne okno to zwykłe ujęcie montażu, dolne czyta własne nagranie
w `nakladki()`; czasy obu nagrań są związane jednym wspólnym ciosem (`T["cios"]`), więc wystarczy przesunąć jedną liczbę, żeby zgrać je od nowa.
```
python -B klip_poziomy.py dzwiek ; python -B klip_poziomy.py dzwiek --muzyka
BC_EDL=klip_poziomy python -B montaz_gra.py film.mp4 --procesy 1      # ok. 3 min na jednym rdzeniu, obok renderu w Blenderze
```

Trzeci film: „What is inside this egg...” (8,5 s, `klip_jajko.py`): jedno nagranie wyklucia, a u góry pięć cieni petów z szansami z gry.
Kafle odpadają po kolei, zostaje 2% i jajko pęka. Cienie powstają z ikon petów z `assets/processed`, a szanse z `DanePetow.luau`.
```
python -B klip_jajko.py dzwiek ; python -B klip_jajko.py dzwiek --muzyka
BC_EDL=klip_jajko python -B montaz_gra.py film.mp4 --procesy 1        # ok. 3 min na jednym rdzeniu
```
Gra ma przy wykluciu dwa białe błyski na jedną klatkę. Cięcie musi wypadać **między** klatkami filmu (np. `peka + 0,3585`), inaczej jedna klatka
trafia w błysk; po każdym złożeniu puścić `migniecia.py`.

Czwarty film: „Pause to hatch your pet...” (13,3 s, `klip_pauza.py`): widz zatrzymuje film i ma swojego peta. Na taśmie jest dokładnie 100 petów
(50, 25, 15, 8 i 2) i każdy stoi osiem klatek, więc szansa na legendarnego jest prawdziwa. Pety pochodzą zawsze z jajka, które stoi pod taśmą, a w tle
lecą zwolnione przeloty przez krainę. Środek ekranu zostaje pusty, bo TikTok pokazuje tam znak pauzy.
```
python -B klip_pauza.py dzwiek ; python -B klip_pauza.py dzwiek --muzyka
BC_EDL=klip_pauza python -B montaz_gra.py film.mp4 --procesy 1
python -B blyski.py film.mp4                            # czy obraz nie miga groźnie (3 błyski na sekundę, 25% ekranu); kod 1 = za dużo
```
Szybka taśma nie miga, gdy tło kafli jest zawsze to samo, ramka zwycięzcy stoi w miejscu, a sąsiedzi są przygaszeni.

## Na czym łatwo się potknąć
- **Kolory.** Studio zapisuje obraz w BT.709 bez oznaczenia w pliku, a ffmpeg bez oznaczenia czyta go jak BT.601: rudy kot robi się
  oliwkowy, a trawa żółta. Odczyt wymusza `montaz_gra.BARWY`. Sprawdzian: wstążka „VICTORY!” ma w kodzie barwę 200, 132, 24.
- **Limit 30 s.** Narzędzie Studio zapisuje najwyżej 30 sekund, więc koniec długiej walki to osobne ujęcie.
- **Druga ścieżka obrazu.** Dłuższe nagranie bywa zapisane z miniaturą jako drugą ścieżką wideo, dlatego odczyt bierze zawsze `v:0`.
- **Nierówne klatki.** Nagranie ma średnio 30 klatek na sekundę w odstępach 16, 33 i 50 ms. `plynnosc.py` dolicza klatki pośrednie,
  ale przy szybkim ruchu twarze się rozmazują, dlatego `maks_ruch` (11 px) zostawia wtedy prawdziwą klatkę.
- **Pasek czasu** u dołu (24 pola, zegar gry w ms) wiąże każdą klatkę z dziennikiem zdarzeń; montaż go obcina (14 px).
- **Poza kadrem:** nazwa konta, przycisk ADM, tablice rekordów i krople z efektu krwawienia. Nazwy konta nie zapisujemy w plikach.
- **Film na stronę gry** ma pokazywać grę bez poprawek: bez korekty barw, lektora, muzyki ze słowami i haseł reklamowych; własne logo wolno
  ([zasady Roblox](https://create.roblox.com/docs/production/publishing/thumbnails)).
