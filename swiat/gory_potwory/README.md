# Potwory Gór — szkice (Blender, bez Higgsfielda)

Status: **Kamienny Pasterz przyjęty jako wzór stylu (D-314, Paweł 20.12.2026); cztery potwory — szkic do oceny**. Opis krainy: `B&C/Gra/Góry — plan krainy (propozycja).md` (§3). W grze i w Studio tego nie ma.

| Plik | Co |
|---|---|
| `podglad/straznik.jpg` | Kamienny Pasterz: przód, bok, tył i jedna skala z kotem oraz Strażnikiem Pustyni |
| `podglad/potwory.jpg` | Cztery potwory: przód, tył i jedna skala z kotem oraz Pasterzem |
| `baran_dzwonnik.py`, `swistak_skalnik.py`, `kopczyk_wichrow.py`, `yeti_szronobrody.py` | Bellhorn Ram, Cragtooth Marmot, Windcairn, Rimebeard Yeti: `zbuduj()` zwraca `Stwor`; bez klipów |
| `kamienny_pasterz.py` | model: `zbuduj()` zwraca `Stwor` (18 kości, zaczepy, bryły); bez klipów |
| `granit.py` | własny język brył rodziny Gór: `glaz`, `turnia`, `lupek`, `dachowka`, `podmuch`, `sopel`, `runa`, `slepia`, `czapa`, `dzwon` i paleta |
| `render.py` | rendery i plansza; silnik wspólny z `swiat/pustynia_potwory/render.py` |

    python -B swiat/gory_potwory/render.py robocze            # trzy ujęcia do folderu tymczasowego
    python -B swiat/gory_potwory/render.py straznik           # plansza podglad/straznik.jpg
    python -B swiat/gory_potwory/render.py potwory            # plansza podglad/potwory.jpg

**Wersja 3 (20.12.2026):** Paweł o szkicu 2: wygląd i atrybuty w porządku, ale Pasterz ma mieć „swój look/styl”, a nie być „przerysowaną kopią strażnika pustyni z lekko zmienionymi modelami”; wybrał nową bryłę. Przyczyna podobieństwa: wersje 1 i 2 składały się z cegiełek Pustyni (`blok`, `pylon`, `rysa`, `slepia`, `brwi`). Wersja 3 ich nie używa.

## Zasady rodziny Gór (wzór: `kamienny_pasterz.py`, D-314)
Pustynia to **budowla**: równe ciosane płyty z fazą, symetria, zygzakowate rysy, twarz-maska z ciężką brwią, pięści z palcami. Góry to **skała**:
- **Głazy w fasetach** (`glaz`): każdy inny, bez prostych kątów. Dłoń to jeden głaz z kciukiem, stopa to płaski kamień bez palców.
- **Warstwy łupka** (`lupek`): płyty o nierównym obrysie ułożone jedna na drugiej albo jak dachówki (brzuch, kaptur).
- **Turnie** (`turnia`): poszarpany szczyt z krzywym czubkiem i nierówną linią śniegu.
- **Asymetria:** lewa i prawa strona różnią się kształtem głazów; sylwetka jest zgarbiona albo przechylona.
- **Twarz w mroku:** czarna wnęka i dwa świecące półksiężyce (`slepia`), bez brwi i bez rzeźbionej maski.
- **Znak krainy: spirala** (`runa`, znak wiatru i rogu) zamiast zygzaka. Świeci tylko lodowy błękit: oczy, spirale, latarnia, serce dzwonu.
- **Sople sześciokątne** (`sopel`), mech jako miękkie kępy jak runo, śnieg tylko jako czapy na wierzchu.
- **Kolor:** liliowy granit w trzech tonach, mech w trzech tonach, stary brąz oszczędnie; jeden żywy akcent — czerwony sznur.
- **Dzwon** jest znakiem krainy: każdy potwór Gór może mieć brąz albo dzwonek.
- **Każdy potwór od zera (D-314):** własna bryła i układ ciała; nie przerabiać modeli ani układów potworów Pustyni i nie importować brył z `swiat/pustynia_potwory/` poza klasą `Stwor`, geometrią elipsoidy (`na_el`) i silnikiem renderu.
- **Oczy bez wnęki:** na łbie z ciemnego głazu powieka ma kolor łba i jest płytka (`slepia(..., powieka="bazalt", pow_gl=0.2)`).

## Do zrobienia
Ocena czterech potworów przez Pawła i poprawki; potem klipy i droga do Studio (osobny pakiet `do_gry/`, pisany dla Gór).
