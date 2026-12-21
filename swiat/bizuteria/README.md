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
(`straznik_klepsydry`, kontener `PustyniaPasGra`) daje darmową sakwę. Koszt ulepszania ocen i cennik sprzedaży miały już wpis
Pustyni w `swiat/kuznia/ustawienia.json`.

**11 własnych sztuk Pustyni** (pole `kraina: "pustynia"` w `ustawienia.json`, ikony z arkusza
`assets/refs/przedmioty_pustynia/pustynia_bizuteria.jpg`, bez modeli 3D — D-250; wartości robocze do decyzji, pytanie 239):
naszyjniki `BizN12` Oasis Shell (C, INT), `BizN13` Amber Scarab (R, STR), `BizN14` Sphinx Eye (Legendary, DEX + INT, ⚙ krytyk
podpala), `BizN15` Nine-Lives Ankh (Unique, STR + INT + CON, ⚙ raz na walkę poniżej 20% życia leczy 25%); pierścienie `BizP12`
Lemonade Cap Ring (C, DEX), `BizP13` Oasis Drop Ring (R, INT), `BizP14` Caravan Signet (Epic, STR + LUCK); talizmany `BizT12`
Pocket Cactus (C, ARM), `BizT13` Camel Bell (C, LUCK), `BizT14` Sun Disc Charm (R, CON), `BizT15` Pocket Hourglass (Epic,
INT + ARM). Razem 4 / 3 / 2 / 1 / 1 jak jeden typ Dżungli; statystyki liczy kraina (baza 12, dodatkowa 8), więc na Pustyni
zyskują automatycznie wzór Dżungli przeskalowany.
- **Pula zależy od krainy:** `D.pule[kraina][rzadkość]`. Kolejność losu: rzadkość → kraina (waga) → sztuka z puli tej krainy.
  Pustynia losuje tylko swoje 11, Las / Bagno / Dżungla tylko wspólne 33 (kraina z własnymi sztukami nie bierze wspólnych).
  Te same liczby losu, więc szanse rzadkości i wyniki dla Lasu / Bagna / Dżungli bez zmian.
- **Stare egzemplarze:** wspólna sztuka z krainą Pustynia, zdobyta przed tą zmianą (od otwarcia Pustyni 17.12), zostaje
  ważna (`czyste` sprawdza tylko id i krainę); po zmianie nowe takie nie wypadają.
- **Sakwa Pustyni:** ikona `BizWorekPustynia` = sakwa Dżungli przebarwiona na piaskowe złoto (`tools/bizuteria_worek_pustynia.py`,
  bez generacji), poświata `tonKrainy.pustynia` w `StronaBizuterii`. Scena otwierania losuje model sakwy z trzech modeli
  (`MODELE_SAKWY` = Las / Bagno / Dżungla, niezależnie od krainy), więc **modelu 3D sakwy Pustyni jeszcze nie ma** — wymaga
  osobnego GLB z `swiat/bizuteria_scenka/sakwa.py` (przebarwienie palety) i wgrania zasobu.
- Ikony: `tools/bizuteria_ikony_pustynia.py` (cięcie po kształtach, łańcuszki przycięte nad zawieszką, Kapsel bez bazgrołów).
- **Góry (21.12.2026, Paweł: „wdróżmy nowe amulety do gry”, wariant „gotowe, zamknięte”):** piąta kraina `gory` w
  `ustawienia.json` z 11 własnymi sztukami (BizN16–N19, BizP15–P17, BizT16–T19), zamknięta atrybutem
  `PokonalStraznikaGor` („Coming soon”), którego dziś nic w grze nie nadaje — teleport nie ma jeszcze Gór. Okno pokazuje
  „Coming soon to add MOUNTAINS jewels”, a w katalogu 11 cieni z „?” (FOUND x / 55); ceny i pule czterech otwartych
  krain bez zmian. Liczby Gór robocze: cena 1350, baza 15, dodatkowa 10, waga 16, rolka ulepszenia 180
  (`swiat/kuznia/ustawienia.json`). Premie Sopla Yeti i Kociego Dzwoneczka (`spowolnienieKryt`, `odpornoscOgluszenie`)
  silnik walki jeszcze nie zna — zostają „(soon)”. Sakwa Gór: na razie ikona Pustyni (`WOREK.gory` w `dane.py`), poświata
  `tonKrainy.gory` (chłodny liliowy). Ikony: `tools/bizuteria_ikony_gory.py` (z arkusza `assets/refs/przedmioty_gory/
  gory_bizuteria.jpg`: tylko piksele wewnątrz obrysu, bez poświat i iskier; litery kompasu zamalowane), wgrane za
  „tak” Pawła 21.12. Przy otwarciu Gór: atrybut z teleportu (`odblokowanie.atrybut_gracza`), własna ikona sakwy, oba
  klucze premii w `MAPA_PREMII` i silniku.
- **Premie ⚙ w walce (21.12.2026):** `dane.py` tłumaczy `premia.silnik` z `ustawienia.json` na modyfikatory silnika
  (`MAPA_PREMII`: obrazenia → cios, kryt → krytyk, unik → unik, pelnaMana → mana_startowa 100, podpalenieKryt →
  podpalenie_kryt, leczeniePonizej → leczenie_prog, leczenie → leczenie) i zapisuje je w polu `premia.premie`;
  `L.mod` sumuje je z założonych sztuk i wysyła w polu `premie` modyfikatora StanuGracza. Premia z kluczem spoza mapy
  zostaje „(soon)” (bez pola `premie`). Kolejność wdrożenia: StanGracza → silnik (src i kopie w kontenerach krain) →
  Bizuteria — stary kontener z dawnymi danymi silnika odrzuci walkę gracza z taką premią („nieznany modyfikator”).
- Do zrobienia: model sakwy Pustyni.

## Pliki
| Plik | Co to |
|---|---|
| `ustawienia.json` | jedyne źródło liczb: sakwa, krainy (cena, wartości, waga, atrybut odblokowania), szanse, łączenie, 55 sztuk (33 wspólne + 11 Pustyni + 11 Gór, nazwy EN dla gracza), premie, Strażnicy |
| `dane.py` | generator `zrodla/DaneBizuterii.luau` (+ przypadki wzorcowe) i `src/shared/IkonyBizuterii.luau` (z manifestu; `--bez-ikon` pomija); oceny F–SSS bierze z `swiat/kuznia/ustawienia.json` |
| `logika_bizuterii.py` + `zrodla/LogikaBizuterii.luau` | czysta logika z lustrem (losowanie, gwarancja, łączenie, wartości, założenie, Modyfikatory) |
| `zrodla/SerwerBizuterii.server.luau` | `ReplicatedStorage/Bizuteria`, profil (pakiet `bizuteria`), Rybki, Modyfikatory, sakwy od Strażników |
| `zbuduj.py` | kontener `Workspace/Bizuteria` (`--sucho`, `--skrypty`, `--usun`, `--publikacja`) |
| `testy/test_bizuterii.py` | testy bez Studio (dane, reguły, lustro Python ↔ Luau w luau_mini, źródła, wydanie) |
| `testy/proba_play.py` | próba w Play B01–B12 (ze znacznikiem próby — prawdziwy zapis nietknięty); `--tylko-pustynia` = B01, B11–B12, B07 |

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
