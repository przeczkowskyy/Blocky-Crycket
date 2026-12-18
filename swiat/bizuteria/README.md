# Biżuteria z sakiew u maga (D-271)

Status: **serwer i zakładka JEWELRY u maga wdrożone w Studio 11.12.2026** (próba Play 7/7, okno sprawdzone w Play —
zrzuty w `testy/zrzuty/`). Klient: `src/client/StronaBizuterii.luau` (strona w `OknoEnchanteraClient`), ikony
`src/shared/IkonyBizuterii.luau` (generuje `dane.py` z manifestu). Scenka 3D sakwy na ladzie maga: `src/client/ScenkaSakwy.luau`
(ruch `SakwaRuch.luau`, modele `ReplicatedStorage/SakwyBizuterii` z `swiat/bizuteria_scenka/sakwa_roblox.py`), wpięta
w `KinoLosowania` jako rodzaj `bizuteria`; efekty rzadkości (Epic lekki, Legendary, Unique) i dźwięki — sprawdzone w Play.
**D-281 (Paweł 15.12.2026): jedna sakwa** zamiast sakiew krain — pula to sztuki odblokowanych krain (Las od początku,
Bagno po atrybucie gracza `PokonalStraznikaLasu`, Dżungla po `PokonalStraznikaBagna` — to samo źródło co teleport,
`swiat/teleport_chmury/krainy.json`), kraina sztuki losowana z puli (waga `krainy.<k>.waga`, dziś po równo), cena
sakwy = najwyższa cena odblokowanej krainy (robocze), darmowe sakwy od Strażników to jedna liczba (stary zapis
`{kraina: n}` sumuje `czyste`). W scenie otwierania model sakwy losowany z trzech.
Spec i lista 33 sztuk: `B&C/Gra/Biżuteria — szkatułki, lista i łączenie duplikatów.md`. Model i animacja sakwy:
`swiat/bizuteria_scenka/` (`sakwa_blender.py`, klucze ruchu `wynik/sakwa_anim.json`).

## Pustynia w biżuterii (18.12.2026, Karol — zadanie „braki Pustyni”)
Czwarta kraina puli (`krainy.kolejnosc`, `krainy.pustynia`): wartości **robocze** o krok wyżej niż Dżungla (baza 12, dodatkowa 8),
waga 8 (1 / 2 / 4 / 8), cena sakwy 900 Rybek, odblokowanie `PokonalStraznikaDzungli` jak teleport DESERT; Strażnik Klepsydry
(`straznik_klepsydry`, kontener `PustyniaPasGra`) daje darmową sakwę. Ikona sakwy Pustyni to na razie ikona sakwy Dżungli
(`WOREK` w `dane.py`). Istniejące 33 sztuki działają na Pustyni bez zmian (sztuka dostaje wartość z krainy). Koszt ulepszania
ocen i cennik sprzedaży miały już wpis Pustyni w `swiat/kuznia/ustawienia.json`. **Czego brakuje (nie zrobione):** 11 nowych sztuk
biżuterii Pustyni z arkusza `assets/refs/przedmioty_pustynia/pustynia_bizuteria.jpg` (tylko ikony, bez modeli — D-250): ikony
do `assets/manifest.json`, wpisy w `przedmioty` (id, EN/PL, typ, rzadkość, statystyki, premie legend i Unique), poprawione
liczby w teście katalogu (dziś 33 = 3 × 11) i w spec. `B&C/Gra/Biżuteria — …`; własna ikona i model sakwy Pustyni
(`Sakwy.pustynia`, `ReplicatedStorage/SakwyBizuterii`, `MODELE_SAKWY` i barwa poświaty `tonKrainy` w
`src/client/StronaBizuterii.luau`).

## Pliki
| Plik | Co to |
|---|---|
| `ustawienia.json` | jedyne źródło liczb: sakwa, krainy (cena, wartości, waga, atrybut odblokowania), szanse, łączenie, 33 sztuki (nazwy EN dla gracza), premie, Strażnicy |
| `dane.py` | generator `zrodla/DaneBizuterii.luau` (+ przypadki wzorcowe) i `src/shared/IkonyBizuterii.luau` (z manifestu; `--bez-ikon` pomija); oceny F–SSS bierze z `swiat/kuznia/ustawienia.json` |
| `logika_bizuterii.py` + `zrodla/LogikaBizuterii.luau` | czysta logika z lustrem (losowanie, gwarancja, łączenie, wartości, założenie, Modyfikatory) |
| `zrodla/SerwerBizuterii.server.luau` | `ReplicatedStorage/Bizuteria`, profil (pakiet `bizuteria`), Rybki, Modyfikatory, sakwy od Strażników |
| `zbuduj.py` | kontener `Workspace/Bizuteria` (`--sucho`, `--skrypty`, `--usun`, `--publikacja`) |
| `testy/test_bizuterii.py` | testy bez Studio (dane, reguły, lustro Python ↔ Luau w luau_mini, źródła, wydanie) |
| `testy/proba_play.py` | próba w Play B01–B07 (ze znacznikiem próby — prawdziwy zapis nietknięty) |

## Styk — `ReplicatedStorage/Bizuteria` (RemoteFunction)
| Wywołanie | Odpowiedź |
|---|---|
| `("stan")` | `{ ok, rybki, sakwa = { nazwa, cena, darmowe, najwyzsza, krainy = { {id, nazwa, odblokowana, warunek?} } }, ile, placone, gwarancja, szanse = { {rzadkosc, procent} }, katalog = { {id, nazwa, typ, rzadkosc, stat, premia, odkryty} }, egzemplarze = { {uid, id, nazwa, typ, rzadkosc, kraina, plus, statystyki = { {s, wartosc, plus, ocena} }, zalozony, premia, cena, potwierdz} }, zalozone, laczenie, sloty }` |
| `("otworz", ile)` | `{ ok, wyniki = { {uid?, id, nazwa, typ, rzadkosc, kraina, plus, nowy, polaczono, zwrot, statystyki, premia} }, koszt, zwrot, rybki, darmowe }` — tylko przy magu; pula i cena z atrybutów gracza |
| `("darmowa")` | jak wyżej, jedna darmowa sakwa (od Strażnika) |
| `("zaloz", uid)` / `("zdejmij", uid \| slot)` | `{ ok, zalozone }` |

Odmowa: `{ ok = false, powod, tekst }` — `za_daleko_mag`, `za_malo_rybek` (+ `brakuje`, `koszt`), `zle_argumenty`,
`zla_akcja`, `za_szybko`, `zajety`, `nieczynna`, `nie_masz`, `blad`. Statystyki egzemplarza nie są zapisywane — liczy
je logika z katalogu, krainy, ocen i plusa (zmiana balansu działa od razu na wszystkich).

## Zasady
- Rybki: `WydajZloto` (źródło `Bizuteria`, dopisane 11.12 w `swiat/stan_gracza/dane.py`) po losowaniu w pamięci, przed
  zapisem; odmowa płatności = nic się nie zmienia. Duplikat po +5 obniża cenę otwarcia o połowę ceny sakwy (D-281:
  ceny jednej sakwy przy tym otwarciu).
- Walka: wpis `Modyfikatory` źródła `bizuteria` — statystyki założonych sztuk (z plusem) i `lup` (Rybki, XP).
  Premie ⚙ (obrażenia, krytyk, unik, pełna mana) czekają na silnik walki Karola — okno pokazuje je jako „soon”.
- Do zrobienia: ulepszanie ocen biżuterii na kole kowala (dziś oceny losują się tylko przy otwarciu).

## Polecenia
```
python -B swiat/bizuteria/dane.py [--bez-ikon | --sprawdz]
python -B swiat/bizuteria/testy/test_bizuterii.py
python -B swiat/bizuteria/zbuduj.py [--sucho | --skrypty | --usun] [--studio <id>]
python -B swiat/bizuteria/testy/proba_play.py [--studio <id>]
```
