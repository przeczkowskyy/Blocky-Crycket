# Film z prawdziwej rozgrywki (reklama w pionie i film na stronę gry)

Tak powstały 26.12.2026 reklama „OUT NOW — One Hit” (37 s, 1080 × 1920) i film na stronę gry w Roblox (28,6 s, 1920 × 1080).
Scenariusz i opisy: `B&C/Marketing/Zwiastun premierowy — One Hit (scenariusz, propozycja).md`, metoda: `B&C/Marketing/Filmy z Roblox Studio — jak je robimy.md`.

Nagranie leci w trybie Play w zwykłym miejscu gry, ze znacznikiem próby z `tools/studio_mcp.py`: zapis gracza jest nietknięty,
miejsca nie zapisujemy i nie publikujemy, a wszystko dodane do sceny znika po Stop. Media, kawałki filmu i tabele barw leżą
poza repozytorium (`%LOCALAPPDATA%\BlockyCrycket\marketing\`: `nagrania\outnow`, `muzyka`, `robocze`).

## Nagranie (Studio wolne, tryb Edit, praca zgłoszona w `praca.py` z obszarem `studio:Nagrania`)
```
python tools/studio/dzwiek_studio.py studio_cicho       # wycisza samo Studio, nie komputer
python -B sceny.py zapamietaj                           # położenie okna, wraca przez „przywroc”
python -B sceny.py ustaw 480 -400 1607 2204             # pion: widok 1088 × 1936, część okna jest poza ekranem
python -B sceny.py play Human Warrior                   # + interfejs walki w pionie i pomocnik (kamera, pasek czasu, dziennik)
python -B sceny.py przygotuj                            # samouczek i cutscenki oznaczone jako obejrzane
python -B sceny.py seria 12 podworkowy s1 las_a         # poziom, strój, strefa, plan kamery: awans i walka
python -B sceny.py walka las straznik ko ko3            # przegrana ze Strażnikiem
python -B sceny.py final | gruz | brama bagno | przelot gory | kuznia | jajko
python -B sceny.py stop                                 # zawsze na końcu; potem „przywroc” i studio_glosno
```
Poziomo (zwykła kamera gracza, pełny ekran gry): `ustaw 60 30 2439 1348`, `play Human Warrior poziom`, potem
`python -B poziomo.py poziom:5 walka:s1:h_slime awans:6 stroj:troll bieg:s1`.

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

## Na czym łatwo się potknąć
- **Kolory.** Studio zapisuje obraz w BT.709 bez oznaczenia w pliku, a ffmpeg bez oznaczenia czyta go jak BT.601: rudy kot robi się
  oliwkowy, a trawa żółta. Odczyt wymusza `montaz_gra.BARWY`. Sprawdzian: wstążka „VICTORY!” ma w kodzie barwę 200, 132, 24.
- **Limit 30 s.** Narzędzie Studio zapisuje najwyżej 30 sekund, więc koniec długiej walki to osobne ujęcie.
- **Nierówne klatki.** Nagranie ma średnio 30 klatek na sekundę w odstępach 16, 33 i 50 ms. `plynnosc.py` dolicza klatki pośrednie,
  ale przy szybkim ruchu twarze się rozmazują, dlatego `maks_ruch` (11 px) zostawia wtedy prawdziwą klatkę.
- **Pasek czasu** u dołu (24 pola, zegar gry w ms) wiąże każdą klatkę z dziennikiem zdarzeń; montaż go obcina (14 px).
- **Poza kadrem:** nazwa konta, przycisk ADM, tablice rekordów i krople z efektu krwawienia. Nazwy konta nie zapisujemy w plikach.
- **Film na stronę gry** ma pokazywać grę bez poprawek: bez korekty barw, lektora, muzyki ze słowami i haseł reklamowych; własne logo wolno
  ([zasady Roblox](https://create.roblox.com/docs/production/publishing/thumbnails)).
