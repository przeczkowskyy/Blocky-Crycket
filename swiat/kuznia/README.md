# Kuźnia i enchanter — wykuwanie przedmiotów ze składników, zaklęcia (D-214)

Status: **plan, nic nie wdrożone** (1.12.2026 wieczorem). D-214 zatwierdzona przez Karola 1.12.2026 na propozycję Pawła
(`B&C/Produkcja/Prompt dla agenta Karola — kuźnia i enchanter (2026-12-01).md`). Liczby i uzasadnienie:
`B&C/Gra/Kuźnia i enchanter — dane i balans (propozycja).md`. Jedyne źródło liczb dla kodu: `ustawienia.json`.

## Co ma robić pakiet (strona Karola)
1. **Składniki w łupie** — każdy gatunek zostawia własny składnik (15 gatunków, `ustawienia.json → skladniki`):
   zwykły 1 szt. (+1 z szansą 50%), rzadki 2, strażnik 3; wartość szczęścia 1 / 4 / 12. Zapis w profilu
   (`StanGracza/Sygnaly/DanePakietu`, pakiet `kuznia`). Dawny łup przedmiotów z walk (10 / 30 / 50%) — wyłączony.
2. **Wykuwanie** — token krainy w slocie bazy wybiera pulę (klasa × slot × kraina z katalogu kowala), 4 sloty × do 4 szt.
   składników liczą szczęście L (4–192); tabela L → szanse rzadkości, ochrona (pierwsze wykucie ≥ Rare, po 10 bez epika
   ≥ Epic), statystyki egzemplarza (mnożnik rzadkości × rzut 0,85–1,15, dodatkowa statystyka od Epic), koszt w Rybkach
   (`WydajZloto`, źródło `Kuznia`), egzemplarz z `uid`, odkrycie w katalogu. Serwer rozstrzyga **przed** bębnem.
3. **Enchanter** — jeden egzemplarz, koszt w Rybkach, bęben zaklęć (Jad i Ogień od razu; Mróz, Krwawienie, Piorun,
   Światło po pracy w silniku), rzadkość = szansa zadziałania; nowe zastępuje stare; do walki przez `Modyfikatory`
   (`bron.zaklecie`) z założonej broni.
4. **Scenki** — zdarzenie `Scenka` do klientów w pobliżu: kowal klip `kucie` (istnieje), mag klip z różdżką (do zrobienia).
5. **Wygaszenie sklepów** — E zbrojmistrza bez sklepu (dymek), `swiat/sklep_proba --usun`, sklep magiczny →
   `OknoMiejsca("enchanter")`.
6. **Ulepszanie (D-187)** zostaje w kuźni jako druga czynność (pospolite składniki → pasek doświadczenia przedmiotu) —
   po wykuwaniu.

Okna (kuźni, enchantera) i grafiki robi agent Pawła; styk serwer – okno w notatce danych.

## Planowane pliki (jak w `swiat/kowal_proba`)
| Plik | Co to |
|---|---|
| `ustawienia.json` | liczby i teksty (jest) |
| `dane.py` | generator `zrodla/DaneKuzni.luau` z ustawień i katalogu kowala; `--sprawdz` zgodności gatunków z danymi potworów |
| `logika_kuzni.py` + `zrodla/LogikaKuzni.luau` | czysta logika (pula, szanse, rzut, ochrona) z lustrem i przypadkami wzorcowymi |
| `zrodla/SerwerKuzni.server.luau`, `zrodla/SerwerEnchantera.server.luau` | zdalne funkcje, płatność, egzemplarze, Modyfikatory, scenki |
| `zbuduj.py` | budowa w Studio (`--sucho`, `--skrypty`, `--usun`) |
| `testy/test_kuzni.py`, `testy/proba_play.py` | testy bez Studio i próba w Play |

Szacunek całości: ok. 8 h pracy agenta (tabela w notatce danych). Przed startem: `python panel/narzedzia/praca.py start --id kuznia-enchanter --obszar swiat/kuznia --obszar swiat/kowal_proba --obszar swiat/sklep_proba --obszar studio:KowalProba`.
