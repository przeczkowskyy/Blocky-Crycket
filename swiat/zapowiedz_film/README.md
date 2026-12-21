# Zapowiedź „In this town” — film z Roblox Studio

Pierwsza zapowiedź CatCraftii (20 s, pion 1080 × 1920, 14 ujęć) zrobiona w całości w Roblox Studio. Scenariusz i ustalenia: `B&C/Marketing/Zapowiedź gry — In this town (scenariusz, propozycja).md`.

## Gdzie co jest
- **Miejsce z planem zdjęciowym:** osobny plik lokalny `%LOCALAPPDATA%\BlockyCrycket\marketing\film\zapowiedz1.rbxlx` (nie gra w Team Create — tu wolno zmieniać `Lighting`). Modele z gry (bronie, zbroje kota, potwory z klipami, jajko, klucz) są w nim skopiowane narzędziem `tools/marketing/modele_z_gry.py` (`RS.FilmAktorzy`, `RS.FilmRekwizyty`, `RS.ZbrojeKota`).
- **Kod ujęć:** `zrodla/` — `Film.luau` (zegar, kamera, znacznik synchronizacji), `Aktorzy.luau`, `Plany.luau` (plac, brama, kuźnia, polana), `Ujecia.luau` (14 ujęć, każde buduje swoich aktorów od zera).
- **Media:** `%LOCALAPPDATA%\BlockyCrycket\marketing\` — `ujecia\zap1\uNN.mp4` (ujęcia), `muzyka\zap1_sciezka_a.wav` (ścieżka A), `scenariusze\zap1_final.json` (montaż), `gotowe\zapowiedz1_in_this_town.mp4`.

## Polecenia
```
python -B swiat/zapowiedz_film/wdroz.py --studio <id> [--plany] [--potwory] [--zapisz]   # moduły do Studio
python -B swiat/zapowiedz_film/nagraj.py 9 --studio <id> --stopklatki "9:0.25,10:0.7"     # plansza stopklatek (pion)
python -B swiat/zapowiedz_film/nagraj.py 1-14 --studio <id> --skala 0.5                   # nagranie wszystkich ujęć
python -B swiat/zapowiedz_film/montuj.py                                                   # montaż + plansza z logo
```
- `--stopklatki "n:t[:wariant],…"` składa kilkanaście klatek w jeden obraz `plansza.jpg` — tak sprawdzamy kadry tanio. Z `--przed "<luau>"` (zmienna `WARIANT`) jedna plansza porównuje kilka ustawień kamery albo pozy (`U.kam9`, `U.kam10`, `U.poza9`, `U.kot9`…).
- Kamera jest obrócona o −90°, nagranie idzie w zwolnieniu (`--skala 0.5`); `skladaj.py` obraca klatki do pionu i wyrównuje czas po znaczniku w rogu (magenta przed startem, zielony od t = 0).
- Pozy trudne do trafienia (klucz w kłódce, cios kamieniem w ostrze) dobieramy przeszukaniem kątów w Luau z kinematyką liczoną z Motor6D, a nie zrzutami na próbę.

## Pułapki
- `SurfaceGui` i `CanvasGroup` nie renderują się w tym ustawieniu — tabliczki i liczby obrażeń to ramki w `ScreenGui` z `Rotation = -90`.
- Zmiany w trybie Edit nie docierają do trwającego Play: zatrzymaj, wdróż, uruchom.
- Po zamknięciu i otwarciu miejsca Studio dostaje nowy identyfikator (`python tools/studio_mcp.py studios`).
