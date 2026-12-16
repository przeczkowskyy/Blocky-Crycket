# Potwory Pustyni i Desert Egg — szkice (Blender, bez Higgsfielda)

Status: potwory przyjęte, jajko w wariancie **B** (D-293, Paweł 16.12.2026). Opis: `B&C/Gra/Pustynia — plan krainy (propozycja).md` (§3, §5). W grze i w Studio tego nie ma.

| Plik | Co |
|---|---|
| `podglad/przeciwnicy.jpg`, `porownanie.jpg`, `jajko.jpg` | plansze do oceny |
| `skarabeusz_kulacz.py`, `piaskowir.py`, `skorpion_cierniogon.py`, `kamienny_sfinks.py`, `straznik_klepsydry.py` | modele: `zbuduj()` zwraca `Stwor` (= `Postac` typu „stwor”: kości, zaczepy, bryły); bez klipów |
| `ksztalty.py` | dodatkowe miękkie bryły (`miekki`, `toczony`, `rura`, `spirala`), oczy, punkty na elipsoidzie |
| `blender_gladkie.py` | dokłada te bryły i gładkie cieniowanie do `swiat/postacie/biblioteka/blender_postac.py` bez zmiany tamtego pliku; przyjmuje te same argumenty |
| `tekstury_jajka.py`, `jajko_blender.py`, `tekstury/` | dwa zdobienia jajka na bryle i z podziałem skorupy jajek Candy, gniazdo pustyni |
| `render.py`, `render_blender.py`, `plansze.py` | rendery i składanie plansz |

    python -B swiat/pustynia_potwory/tekstury_jajka.py
    python -B swiat/pustynia_potwory/render.py            # trzy plansze
    python -B swiat/pustynia_potwory/render.py robocze piaskowir   # szybki podgląd jednego

Po akceptacji: dopisać klipy (`p.klip(...)`) w modułach i skierować `podglad_postaci.py` / `przebuduj.py` na
`blender_gladkie.py` (zwykły `blender_postac.py` nie zna nowych brył). Eksport GLB/FBX tą drogą nie był jeszcze próbowany.
