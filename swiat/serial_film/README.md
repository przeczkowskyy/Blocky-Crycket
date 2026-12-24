# Serial „The Gate Took My Dad” — film animowany w Blenderze z kodu

Odcinek 1: 59,5 s, pion, 24 klatki/s, 16 ujęć. Modele, ruch, światło i kamera są w kodzie, więc każdą poprawkę da się powtórzyć co do klatki.
Scenariusz: `B&C/Marketing/Serial — Dad Went to Get Milk (scenariusz, propozycja).md`. Metoda i lekcje: `B&C/Marketing/Filmy w Blenderze — jak je robimy.md`.
Klatki, dźwięk i gotowy film leżą poza repozytorium: `%LOCALAPPDATA%\BlockyCrycket\marketing\` (`film/serial/`, `muzyka/s1e1/`, `lektor/s1e1/`, `efekty/s1e1/`).

## Kolejność pracy
```
python -B swiat/serial_film/dzwiek1.py                                   # 1. ścieżka dźwiękowa z planu (musi być pierwsza)
sh swiat/serial_film/proby.sh <katalog> "4:1,45,100" "9:75"              # 2. klatki próbne wybranych ujęć (sekundy)
ROZM=270x480 PROBKI=6 GEST=0.3 sh swiat/serial_film/render.sh <katalog>   # 3. podgląd ruchu całości (ok. 6 min)
sh swiat/serial_film/render.sh <katalog> [ujęcia…]                       # 4. pełny render (ok. 2–3 h na RTX 4060), dorabia brakujące klatki
python -B swiat/serial_film/kontrola1.py <katalog>                       # 5. braki, czarne klatki, skoki jasności, plansze do przejrzenia
python -B swiat/serial_film/montaz1.py <katalog> <film.mp4>              # 6. obróbka koloru, napisy, dźwięk
```
Jedno ujęcie od nowa: usuń folder `uNN` i puść `render.sh` z numerem ujęcia.

## Pliki
| Plik | Co robi |
|---|---|
| `blender.py` | uruchamia Blendera bez okna, we wspólnej kolejce karty graficznej |
| `film.py` | siatki, futro z włosów, materiały, krzywe ruchu, zapis klatek kluczowych |
| `kot.py` | Crycket, babcia, tata: ciało, futro, powieki, źrenice, brwi, szczęka, ogon, stroje; poza = słownik kątów |
| `gra.py` | aktor z bezwładnością (szalik, ogon, uszy), marsz bez ślizgania, dłoń do punktu, kamera, pył, dym, łapa zza bramy |
| `rezyser.py` | scena, kamera, światła, mgła, ustawienia renderu |
| `plan_brama.py`, `plan_pokoj.py` | dwa plany zdjęciowe: plac z bramą i dom babci |
| `czasy1.py`, `odcinek1_lata.py` | chwile zdarzeń wspólne dla obrazu, napisów i dźwięku |
| `odcinek1.py` | ujęcia (`u1`…`u17`; `u17` to druga część ujęcia 13) |
| `dzwiek1.py` | plan dźwięku → `tools/marketing/sciezka.py` |
| `czasy2.py`, `dzwiek2.py`, `odsluch2.py` | odcinek 2: chwile zdarzeń, ścieżka dźwiękowa i film do odsłuchu z opisem ujęć (obrazu jeszcze nie ma) |
| `czasy3.py`, `dzwiek3.py`, `odsluch3.py` | odcinek 3: to samo; obraz czeka na zgodę |
| `odsluch.py` | składanie filmu do odsłuchu, wspólne dla odcinków |
| `montaz1.py` | poświata, krzywa, chłodne cienie, winieta, ziarno, napisy zgrane ze słowami, tabliczki |
| `kontrola1.py`, `tablica.py`, `proby.sh`, `render.sh` | sprawdzanie i render |
| `kolizje1.py` | wykrywacz przenikania brył bez renderu (ok. 20 s na ujęcie): puścić przed pełnym renderem |
| `okladka1_kadr.py`, `okladka1.py` | osobny kadr na okładkę (Blender) i tytuł na nim (Python) |

## Pułapki
- Blender 5.0 ma `numpy`, ale nie ma `scipy`, `cv2` ani `PIL`. Obróbka idzie zwykłym Pythonem.
- `kier=0` patrzy w −Y (na widza), `kier=180` na bramę. `glowa` dodatnia = głowa w tył, ujemna = broda do piersi.
- Znak kwaternionu pilnuje `film.nagraj`; inaczej rozmycie ruchu przekręca obiekt o cały obrót.
- Klęcząca babcia i kłódka, ogon taty i zamknięte wrota, Crycket i beczka przenikały się, choć na małym podglądzie nie było tego widać. Najpierw `kolizje1.py`, potem render.
- Gdy odsuwasz postać od ściany, sprawdź, czy łapa nadal jej dosięga; skręt tułowia o 30° daje ok. 30 cm zasięgu.
- Testy na procesorze w trakcie renderu spowalniają kartę nawet o połowę. Robić je przed renderem.
- Kamera pod sufitem potrafi wejść w belkę: czarne klatki wyłapuje `kontrola1.py`.
