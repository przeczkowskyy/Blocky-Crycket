# Potwory Pustyni i Desert Egg — szkice (Blender, bez Higgsfielda)

Status: potwory przyjęte, jajko w wariancie **B** (D-293, Paweł 16.12.2026). Potem na prośbę Pawła runda 2: spokojniejszy skorpion i Strażnik Klepsydry zbudowany od nowa (do obejrzenia). Opis: `B&C/Gra/Pustynia — plan krainy (propozycja).md` (§3, §5). W grze i w Studio tego nie ma.

| Plik | Co |
|---|---|
| `podglad/przeciwnicy.jpg`, `porownanie.jpg`, `jajko.jpg` | plansze do oceny |
| `podglad/poprawki.jpg` | runda 2: skorpion i Strażnik Klepsydry przed i po, niżej dwaj strażnicy krain w jednej skali |
| `skarabeusz_kulacz.py`, `piaskowir.py`, `skorpion_cierniogon.py`, `kamienny_sfinks.py`, `straznik_klepsydry.py` | modele: `zbuduj()` zwraca `Stwor` (= `Postac` typu „stwor”: kości, zaczepy, bryły); bez klipów |
| `ksztalty.py` | dodatkowe miękkie bryły (`miekki`, `toczony`, `rura`, `spirala`), oczy, punkty na elipsoidzie |
| `blender_gladkie.py` | dokłada te bryły i gładkie cieniowanie do `swiat/postacie/biblioteka/blender_postac.py` bez zmiany tamtego pliku; przyjmuje te same argumenty |
| `tekstury_jajka.py`, `jajko_blender.py`, `tekstury/` | dwa zdobienia jajka na bryle i z podziałem skorupy jajek Candy, gniazdo pustyni |
| `render.py`, `render_blender.py`, `plansze.py` | rendery i składanie plansz |

    python -B swiat/pustynia_potwory/tekstury_jajka.py
    python -B swiat/pustynia_potwory/render.py            # przeciwnicy i porównanie
    python -B swiat/pustynia_potwory/render.py poprawki   # plansza rundy 2
    python -B swiat/pustynia_potwory/render.py jajko      # plansza jajka
    python -B swiat/pustynia_potwory/render.py robocze piaskowir   # szybki podgląd jednego

Po akceptacji: dopisać klipy (`p.klip(...)`) w modułach i skierować `podglad_postaci.py` / `przebuduj.py` na
`blender_gladkie.py` (zwykły `blender_postac.py` nie zna nowych brył). Eksport GLB/FBX tą drogą nie był jeszcze próbowany.

## Runda 2 (16.12.2026)

| Potwór | Zmiana | Trójkąty przed → po | Wysokość | Kontrast z piaskiem przed → po |
|---|---|---|---|---|
| Thorntail Scorpion | tylko kolory: przygaszona zieleń kaktusa, kremowe kolce, jedyny żywy akcent to kwiat | 8150 → 8150 | 6,23 | 61 / 100% → 48 / 97% |
| Hourglass Guardian | cała bryła od nowa: kolos z ciosanego piaskowca, wąskie świecące oczy, klepsydra za żebrami, korona z obelisków | 10244 → 7052 | 12,15 → 13,08 | 42 / 90% → 38 / 78% |

Kontrast bez obrysu: mediana ΔE na brzegu sylwetki / część brzegu z ΔE powyżej 25.

- Wersje „przed” `render.py` czyta z historii gita (commit `be7de511`), więc planszę da się odtworzyć.
- Strażnik ma te same nazwy i hierarchię kości oraz zaczepy co wcześniej, ale **inne położenie stawów**. Klipów jeszcze nie było, więc nic się nie psuje.
- Sypiący się piasek jest częścią bryły i z bliska przypomina sople. W grze lepiej zastąpić go cząsteczkami.
- Nie sprawdzono: ruchu (brak klipów), przenikania przy zginaniu rąk, importu do Studio, kolorów w świetle gry.
