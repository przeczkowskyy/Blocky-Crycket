# Zapowiedź „In this town” — film z Roblox Studio

Pierwsza zapowiedź CatCraftii (pion 1080 × 1920, 14 ujęć) zrobiona w całości w Roblox Studio. Wersja 1 miała 20 s; **wersja 2 z 21.12.2026 ma 33,5 s** (wolniejsze animacje, nowy głos lektora, poprawione przenikanie brył). Scenariusz i ustalenia: `B&C/Marketing/Zapowiedź gry — In this town (scenariusz, propozycja).md`.

## Gdzie co jest
- **Miejsce z planem zdjęciowym:** osobny plik lokalny `%LOCALAPPDATA%\BlockyCrycket\marketing\film\zapowiedz1.rbxlx` (nie gra w Team Create — tu wolno zmieniać `Lighting`). Modele z gry (bronie, zbroje kota, potwory z klipami, jajko, klucz) są w nim skopiowane narzędziem `tools/marketing/modele_z_gry.py` (`RS.FilmAktorzy`, `RS.FilmRekwizyty`, `RS.ZbrojeKota`).
- **Kod ujęć:** `zrodla/` — `Film.luau` (zegar, kamera, znacznik synchronizacji), `Aktorzy.luau`, `Plany.luau` (plac, brama, kuźnia, polana), `Ujecia.luau` (14 ujęć, każde buduje swoich aktorów od zera).
- **Media:** `%LOCALAPPDATA%\BlockyCrycket\marketing\` — `ujecia\zap1\uNN.mp4` (ujęcia), `muzyka\zap1_sciezka_a.wav` (ścieżka A), `scenariusze\zap1_final.json` (montaż), `gotowe\zapowiedz1_in_this_town.mp4`. Wersja 2: `ujecia\zap2\`, `lektor\zap2\`, `efekty\zap2\`, `muzyka\zap2_sciezka.wav`, `scenariusze\zap2_final.json`, `gotowe\zapowiedz1_v2.mp4`.

## Polecenia
```
python -B swiat/zapowiedz_film/wdroz.py --studio <id> [--plany] [--potwory] [--zapisz]   # moduły do Studio
python -B swiat/zapowiedz_film/nagraj.py 9 --studio <id> --stopklatki "9:0.25,10:0.7"     # plansza stopklatek (pion)
python -B swiat/zapowiedz_film/nagraj.py 1-14 --studio <id> --skala 0.5                   # nagranie wszystkich ujęć
python -B swiat/zapowiedz_film/montuj.py                                                   # montaż + plansza z logo
# wersja 2 (z katalogu marketingu): nagranie z rozbiegiem światła i wymuszoną jakością, potem montaż
python -B swiat/zapowiedz_film/nagraj.py 1-14 --studio <id> --skala 0.5 --rozbieg 6 --jakosc --wyj <marketing>/ujecia/zap2
python -B swiat/zapowiedz_film/montuj.py --scenariusz scenariusze/zap2_final.json --wyjscie gotowe/zapowiedz1_v2.mp4 --start-planszy 29.5 --logo-po 0.1 --logo-y 170 --cien-srodek 430 --cien-zasieg 560
# na dzień premiery: jak wersja 2, ale --scenariusz scenariusze/zap4_premiera.json (plansza „OUT NOW”) i --wyjscie gotowe/zapowiedz1_premiera.mp4
# kontrola przenikania brył (Play musi trwać)
python -B swiat/zapowiedz_film/kolizje.py <id> 0.08 6 "5:1.0,5:1.5,6:1.5"                  # najgłębsze pary brył w stopklatkach
python -B swiat/zapowiedz_film/migotanie.py <id> 0.02 40 "2:0.5,3:0.6,12:3.0"            # migotanie ścianek zwróconych do kamery
python -B swiat/zapowiedz_film/kadr_pomocniczy.py <id> wyj.jpg "6:1.5:59,404,4803:61.5,400.5,4800.5:55"  # stopklatka z własnej kamery
python swiat/zapowiedz_film/plansza_filmu.py gotowe/zapowiedz1_v2.mp4 plansza 6 "0.3,1.2,2.2"   # klatki z gotowego pliku
```
- `--stopklatki "n:t[:wariant],…"` składa kilkanaście klatek w jeden obraz `plansza.jpg` — tak sprawdzamy kadry tanio. Z `--przed "<luau>"` (zmienna `WARIANT`) jedna plansza porównuje kilka ustawień kamery albo pozy (`U.kam9`, `U.kam10`, `U.poza9`, `U.kot9`…).
- **Inne filmy na tych samych narzędziach:** `--modul <Nazwa>` w `nagraj.py` i zmienna `FILM_MODUL=<Nazwa>` w `kolizje.py`, `migotanie.py` i `kadr_pomocniczy.py` biorą scenki z innego modułu w `RS.FilmZapowiedz` (układ jak `Ujecia`: `czasy`, `zrob`, `graj`, `stopklatka`). Wspólne pomocniki są w `U.pomoc`. Pierwszy taki film: `swiat/seria_kot/`. `--plansza <plik>` nadaje planszy stopklatek własną nazwę. `--postoj <s>` czeka przed zrzutem, aż ustali się światło (jasność oceniaj przy 2,5–3 s).
- Kamera jest obrócona o −90°, nagranie idzie w zwolnieniu (`--skala 0.5`); `skladaj.py` obraca klatki do pionu i wyrównuje czas po znaczniku w rogu (magenta przed startem, zielony od t = 0).
- Pozy trudne do trafienia (klucz w kłódce, cios kamieniem w ostrze) dobieramy przeszukaniem kątów w Luau z kinematyką liczoną z Motor6D, a nie zrzutami na próbę.

## Pułapki
- `SurfaceGui` i `CanvasGroup` nie renderują się w tym ustawieniu — tabliczki i liczby obrażeń to ramki w `ScreenGui` z `Rotation = -90`.
- Zmiany w trybie Edit nie docierają do trwającego Play: zatrzymaj, wdróż, uruchom.
- Po zamknięciu i otwarciu miejsca Studio dostaje nowy identyfikator (`python tools/studio_mcp.py studios`).

## Przenikanie brył (wersja 2, po uwadze Karola z 21.12.2026)
- Postać stoi na **prawdziwym podłożu**: `grunt` / `gruntStop` / `gruntRuchu` w `Ujecia.luau` puszczają promień w dół z pominięciem planu filmu i aktorów. Próg bramy należy do planu, więc jest liczony osobno — każdą nową „podłogę” w planie trzeba tam dopisać, inaczej buty w nią wejdą.
- Kot po `kot()` ma podparcie (`podeprzyj`): po każdej pozie korzeń podnosi się tak, żeby nogi, tułów i ogon nie wchodziły w podłoże. Na czas pomiarów wiszenia wyłącza się je przez `k.podpora = false`.
- Rzeczy trzymane przez śpiących (młot, szczypce, kostur) opiera `oprzyjGrupe`; kłódka i ogniwa mają miejsca spoczynku z `klodkaLezy` i `celeOgniw` (poza kotem, poza pasem wejścia, na prawdziwym bruku).
- Po każdej zmianie pozy albo ustawienia: `kolizje.py` na kilku chwilach ujęcia, potem stopklatki. Pudełka siatek są większe niż ich kształt — wynik 0,1–0,3 przy hełmie, rękawicy albo napierśniku potwierdzaj obrazem. Wiersze `WŁASNA …` to łapa kota w jego własnej głowie, pyszczku albo koszulce (od 28.12.2026); przy filmach z włosami i czapkami podnieś limit wierszy do 60–120, bo pary włosów zapychają listę.
- Zmiana pozy jednego aktora potrafi zepsuć inne ujęcie (głowa śpiącego kowala trafiła w kota kującego przy kowadle) — po poprawce sprawdzaj wszystkie ujęcia z tym aktorem.

## Wersja 3 (21.12.2026): cios mieczem klipem z gry
- Karol o wersji 2: kot „uderza moby złą ręką”. Miecz był w prawej łapie, ale własny zamach kończył się ostrzem pionowo przed piersią, a ku potworowi szła pusta lewa łapa. Od wersji 3 ujęcia 7 i 11 grają **klipem ataku z gry** (`src/shared/KlipyKota/atak.luau`; `wdroz.py` wdraża go bez zmian jako moduł `KlipAtakKota`).
- W `zrodla/Ujecia.luau`: `atakGry(klatka)` — poza klipu (klatka 9 = trafienie), `klatkaAtaku(t, tc)` — tempo filmu (nastawa `U.cios`), `zasiegCiosu(kot, bron)` — gdzie w klatce trafienia jest czubek broni, `stanowiskoCiosu(cel, kierunek, zasieg)` — gdzie postawić kota, żeby czubek spadł nad punktem `cel`. Nastawy: `U.kot7`, `U.slime7`, `U.liczba7`, `U.cios11`, `U.pet11`.
- `zrodla/Aktorzy.luau`: poza może zawierać gotowe obroty `CFrame` obok kątów; `Aktorzy.mieszCF` miesza pozę z kątów z klatką klipu, `Aktorzy.zlozCF` dokłada warstwę (np. ogon).
- Kot stoi pyszczkiem ku kamerze, więc w ujęciu 7 i w cięciach 1 i 3 ujęcia 11 ostrze nakłada się na potwora w kadrze, a w przestrzeni potwór jest głębiej — po zmianie kamery sprawdź stopklatką, czy ostrze nadal trafia w potwora na ekranie.
- Media wersji 3: `scenariusze\zap3_final.json`, `scenariusze\zap3_sciezka.json`, `muzyka\zap3_sciezka.wav`, `lektor\zap3\`, `gotowe\zapowiedz1_v3.mp4`; ujęcia nadal w `ujecia\zap2\` (u07 i u11 nagrane od nowa, poprzednie w `ujecia\zap2_przed_ciosem\`). Napis otwarcia bez liczby bram: „EVERY GATE. LOCKED.”.
- Lektor wersji 3 (z nagrań źródłowych `lektor\zap1\`): `asetrate=44100*1.30,aresample=48000,atempo=1.0615,loudnorm=I=-16:TP=-1.5:LRA=11`.

## Wersja 3b (21.12.2026): migotanie ścianek (buty króla)
- Karol o wersji 3: „Buty króla lekko zbugowane”. W ujęciu 2 śpiący król pokazuje kamerze spody butów, a podeszwa i stopa mają w rigu z gry spód w jednej płaszczyźnie — karta rysowała raz jedną, raz drugą bryłę (z-fighting). W grze tego nie widać, bo postać stoi na ziemi.
- `zrodla/Aktorzy.luau`: `Aktorzy.odmigotaj(model)` — w każdej parze brył tej samej kości (ten sam rodzic), które mają ścianki w jednej płaszczyźnie, zwrócone w tę samą stronę i różny kolor albo materiał, mniejsza bryła rośnie o 0,016 studa na tej osi. Wołane w `Aktorzy.nowy` i przy klonowaniu potworów w `Ujecia.luau`; rigi gry zostają bez zmian. Naprawiło też szelkę i okucia butów kowala, ucho króla i zęby Strażnika.
- `migotanie.py <id> <pole> <ile wierszy> "n:t,…"` (Play musi trwać): wiersz `KAMERA` = para ścianek zwrócona do kamery ujęcia, w kadrze i niezasłonięta inną bryłą. Po każdej zmianie aktorów albo planu wynik ma być pusty we wszystkich 14 ujęciach. Sprawdza zwykłe bryły (nie siatki) sceny i planu do 60 studów od kamery; ścianki przykryte inną bryłą (np. okucie nadproża wystające o 0,005) pomija.
- W planie (`Plany.luau`) nowe bryły stawiaj tak, żeby widoczne ścianki różnych kolorów nie leżały w jednej płaszczyźnie — odsuń o co najmniej 0,02.
- Media wersji 3b: `gotowe\zapowiedz1_v3b.mp4` (scenariusz bez zmian: `scenariusze\zap3_final.json`); ujęcia 2, 3, 5, 9 i 12 nagrane od nowa, poprzednie w `ujecia\zap2_przed_butami\`.
- Cała metoda (od scenariusza po oddanie) jest spisana w sejfie: `B&C/Marketing/Filmy z Roblox Studio — jak je robimy.md`.
