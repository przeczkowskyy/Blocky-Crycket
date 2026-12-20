# Potwory Gór — szkice (Blender, bez Higgsfielda)

Status: **szkic do oceny**. Opis krainy: `B&C/Gra/Góry — plan krainy (propozycja).md` (§3). W grze i w Studio tego nie ma.

| Plik | Co |
|---|---|
| `podglad/straznik.jpg` | Kamienny Pasterz z trzech stron i w jednej skali z kotem oraz Strażnikiem Pustyni |
| `kamienny_pasterz.py` | model: `zbuduj()` zwraca `Stwor` (kości, zaczepy, bryły); bez klipów |
| `granit.py` | język rodziny Gór: paleta granitu, mchu, śniegu i brązu; `sopel`, `czapa`, `dzwon`; cegiełki `blok`, `pylon`, `rysa`, `belka`, `slepia`, `brwi` są wspólne z rodziną Pustyni |
| `render.py` | rendery i plansza; silnik wspólny z `swiat/pustynia_potwory/render.py` |

    python -B swiat/gory_potwory/render.py robocze            # trzy ujęcia do folderu tymczasowego
    python -B swiat/gory_potwory/render.py straznik           # plansza podglad/straznik.jpg

**Wersja 2 (20.12.2026):** Paweł odrzucił bryłę wersji 1 („wygląda jak przerobiony strażnik pustyni”), styl i atrybuty zostały. Nowa sylwetka to góra: szeroki dół, płaszcz w trzech piętrach, kaptur ze szczytem, chude ręce z latarnią i kosturem. Potwory Gór nie kopiują brył z Pustyni.

## Zasady rodziny Gór (wzór: `kamienny_pasterz.py`)
- **Bryła:** ciosane płyty granitu z fazą, jak w rodzinie Pustyni.
- **Kolor:** liliowy granit w trzech tonach, mech w trzech tonach, śnieg tylko jako czapy na wierzchu brył, stary brąz oszczędnie.
- **Świeci tylko lodowy błękit:** oczy, pęknięcia, latarnia, serce dzwonu.
- **Twarz:** ciężka brew i wąskie świecące oczy opadające do środka (`slepia` + `brwi`).
- **Jeden żywy akcent:** czerwony sznur.
- **Dzwon** jest znakiem krainy: każdy potwór Gór może mieć brąz albo dzwonek.

## Do zrobienia po akceptacji wzoru
Bellhorn Ram, Cragtooth Marmot, Windcairn, Rimebeard Yeti; potem klipy i droga do Studio jak w `swiat/pustynia_potwory/do_gry/`.
