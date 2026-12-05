# Wóz handlarza (sklep za Robuxy) — D-202

Drewniany wóz na placu handlarza w bazarze (Paweł 5.12.2026). W ciemnym okienku mrugają ślepia sprzedawcy, na ladzie leżą towary, w beczce stoją miecze, a tarcze są oparte o skrzynię. Przy podejściu pojawia się dymek „Pssst...”, a E przy ladzie otwiera okno sklepu za Robuxy.

| Plik | Co robi |
|---|---|
| `generuj.py` | Opisuje wóz kodem (biblioteka `swiat/biblioteka/scena.py`, styl miasteczka) i zapisuje `czesci.json` (162 części). |
| `czesci.json` | Jedno źródło dla Studio, Blendera i podglądu w panelu. |
| `src/client/WozHandlarzaClient.client.luau` | Ślepia (mruganie, źrenice śledzą gracza), dymek „Pssst...”, E → `HUDButtonPressed("Shop")`. |

## Wdrożenie
```
python swiat/woz_handlarza/generuj.py
python tools/studio_buduj.py swiat/woz_handlarza/czesci.json      # Workspace/WozHandlarza (atrybut Wygenerowane)
```
Klienta wdraża się jak inne skrypty z `src/client`: przez Rojo albo przez Studio MCP, gdy w Team Create nie działa `rojo serve`.

Podgląd w Blenderze:
`blender -b --factory-startup --python tools/blender/klocki.py -- --z-json <bezwzględna ścieżka>/czesci.json --render <folder> --ujecia <plik>`

## Styk z klientem
Klient szuka części po nazwach: `Oko L`, `Oko P`, `Źrenica L`, `Źrenica P` i `Lada wozu`. Zmiana tych nazw w generatorze wymaga zmiany w kliencie.

## Miejsce
Wóz stoi w punkcie `plac_handlarza` z `swiat/miasteczko_bazar/znaczniki.json` (wolne 14 × 10 st, środek 958,5; 0,36; −672,3). Front z okienkiem patrzy na uliczkę (−Z). Stragany „jabłka” i „klocki” stoją przy tylnej krawędzi placu. Kontener bazaru Karola (`MiasteczkoBazar`) nie jest ruszany.

## Do zrobienia
- Prawdziwy dźwięk szeptu „Pssst”. W bibliotece nie znalazł się żaden pasujący, więc na razie gra magiczne „dzyń”.
- Prawdziwe produkty i zakupy na serwerze (Developer Products / Game Passes); okno pokazuje dziś atrapy.
