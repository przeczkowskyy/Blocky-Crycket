# Pustynia w grze — czwarty biom (potwory, walki na arenie, łup, brama po Strażniku Dżungli)

*Status: **propozycja** (17.12.2026, agent Karola, zadanie „Paweł na wakacjach: Pustynia”). Od 18.12.2026 Pustynia
jest **OTWARTA dla graczy** (D-302, auto-akcept nocny wg D-301: potwory zostają w stylu Pawła; do 18.12 zamknięta —
pytanie 244). Pakiety `swiat/pustynia_*` są Pawła, tę warstwę gry prowadzi od 17.12 agent Karola. Modele potworów bez zmian.*

> **W skrócie.** Ten sam kod gry co las, Bagno i Dżungla (`swiat/las_pas_gra`, `swiat/las_potwory`); ten pakiet daje
> dane, konfigurację i aktorów. Kontener `Workspace/PustyniaPasGra` stoi na mapie Pawła `Workspace/PustyniaPas` (do 18.12 `PustyniaPasSzkic`).
> Pięć gatunków (Scarab Roller, Sandwhirl, Thorntail Scorpion, rzadki Sandstone Sphinx, Hourglass Guardian), poziomy 45–65,
> XP ×11 (ok. 495 zwykłych walk jak w Dżungli), walki na arenie `ArenyWalki/Pustynia` z rigami i efektami Pawła.

## Pliki
| Co | Gdzie |
|---|---|
| przeciwnicy dla silnika v3 + strojenie (BALANS) | `przeciwnicy.py` (`--ziaren 300`, `--przed`) |
| generator danych (strefy, poziomy, mgła, brama, aktorzy) | `generuj_dane.py` (`--sprawdz`) → `zrodla/*.luau`, `silnik/DaneWalkiPustyni.luau` |
| aktorzy z rigów `ReplicatedStorage/PustyniaPotwory`, efekty `EfektyPustyni`, rozpad bossów | `zrodla/PrzygotowanieAktorow.luau` (haczyk wspólnych `SerwerPotworow`/`KlientPotworow`; inne biomy go nie mają) |
| budowa w Studio | `zbuduj.py` (`--sucho`; `--publikacja` — wydanie, wpis w `tools/publikacja_bc.json`) |
| testy | `testy/test_pustyni.py` (offline), `testy/proba_play.py <folder poza repo>` (Play, jedna sesja) |

## Otwarcie Pustyni (18.12.2026, D-302 — agent Karola)
D-302 (auto-akcept nocny wg D-301): potwory zostają w stylu Pawła, Pustynia otwarta dla graczy w porannej publikacji.
Do 18.12 trzymały ją dwa zamki (nazwa mapy `PustyniaPasSzkic` i brak pakietu w `tools/publikacja_bc.json`). Zrobione:
1. **Mapa:** `PustyniaPasSzkic` → `PustyniaPas` — w plikach (`swiat/pustynia_pas/kontekst.py` `KONTENER`, grupy
   w `czesci.json`, `znaczniki.json`, `plan_pustyni.json`, także `krotki/`; tekstowa zamiana nazwy, bez przebudowy) i
   w Studio (sama nazwa kontenera, `Wygenerowane = true` było; atrybut `Otwarta`). Ta sama nazwa:
   `swiat/dzwiek_gra/ustawienia.json` (+ `KatalogDzwiekow.luau`, wdrożone `--skrypty`) i komentarz
   `swiat/jajka_candy/studio/ustaw_pustynia.luau`. Dżungla od startu Play zdejmuje „Desert coming soon” sama.
2. **Ten pakiet:** `zbuduj.py` `MAPA = "PustyniaPas"`, `--publikacja` buduje (odmawia tylko bez wpisu w liście),
   `generuj_dane.py` → nowe `DanePustyni.luau` i `DanePotworowPustyni.luau`, testy 2a–2c odwrócone, `zbuduj.py --skrypty`.
3. **Wydanie:** `tools/publikacja_bc.json` → `pakiety`: `pustynia_pas_gra` za `dzungla_pas_gra` (wpis = `WPIS_WYDANIA`).
4. **Teleport:** płytka DESERT odblokowana po Strażniku Dżungli (`PokonalStraznikaDzungli`), przybycie uchwytem
   `PrzeniesDoPustyni`, punkty krainy (D-175) — `swiat/teleport_chmury/README.md`, rozdz. „Pustynia w teleporcie”.
5. **AutoWalka:** `src/server/AutoWalka.server.luau` — `PustyniaPasGra` w `KRAINY` (reszta ogólna: `KlientPotworow`).

Droga wydania (`tools/publikacja_bc.py --wydanie`): mapa `PustyniaPas` i tło `PustyniaPasTlo` to same części (bez
strażnika); rigi, klipy i `EfektyPustyni` w `ReplicatedStorage/PustyniaPotwory` to moduły bez strażnika (zostają), a trzy
skrypty próbne Pawła (`PokazPotworow`, `WalkaSerwer`, `WalkaKlient`) mają strażnik Studio i poza Studio nic nie robią
(celowo: walki daje ten pakiet); arena `ArenyWalki/Pustynia` (model, pakiet `areny_walki`), jajko w
`JajkaBiomowPodglad` (zostaje w Workspace) i `ReplicatedStorage/KluczeBram` — bez skryptów, wydanie ich nie rusza.

Sprawdzone 18.12.2026: `testy/test_pustyni.py` 13/13, `zbuduj.py --sucho --publikacja` OK (20 źródeł bez strażnika),
`teleport_chmury/zbuduj.py --sucho` OK (punkty i figurki bez kolizji). Próba Play bez przełącznika **18/18 OK**
(P00–P10: mapa, Dżungla bez „coming soon” od startu, cofanie bez Strażnika Dżungli, Teleport DESERT zamknięta → otwarta,
walki 4 gatunków, łup, Strażnik Klepsydry, jajko 5000→2300, Index, teleport z miasteczka → Start Pustyni x 2374;
0 błędów Pustyni w konsoli). Krótka druga sesja po poprawce `src/client/TeleportEtykietyClient` (nakładka TELEPORT
od 16.12 nie powstawała: „Text is not a valid member of ImageLabel … Podpowiedz”): nakładka jest, 0 błędów, lądowanie
x 2374. Zrzuty: `klatki/06_brama_pustyni_otwarta.jpg`, `07_teleport_desert.jpg`, `08_teleport_punkty_pustyni.jpg`.

## Balans (300 ziaren, klasy wzorcowe W / Z / M na poziomie potwora)
| gatunek (poziom) | przed | po |
|---|---|---|
| Scarab Roller (45) | 66 / 74 / 90% | 72 / 77 / 84% |
| Sandwhirl (51) | 59 / 59 / 50% | 73 / 71 / 64% |
| Thorntail Scorpion (57) | 69 / 69 / 65% | bez zmian |
| Sandstone Sphinx (64; gracz 65) | 8 / 15 / 12% (9 / 15 / 13%) | 41 / 34 / 46% (44 / 36 / 49%) |
| Hourglass Guardian (65; gracz 66) | 17 / 22 / 15% (21 / 25 / 16%) | 34 / 33 / 34% (36 / 36 / 36%) |

Dżungla dziś: zwykłe 64–84%, Pancernik Ruin 30 / 42 / 52%, Wąż Stu Lian 22 / 20 / 18% (D-111: 34 / 40 / 34%).

## Braki (stan 18.12.2026 po otwarciu i po zadaniu „braki Pustyni”)
Domknięte 18.12.2026 (agent Karola, zadanie „Pustynia — braki Pawła”, wszystko wdrożone do Studio):
- **przelot kamery pierwszego wejścia** — Pustynia jest czwartym biomem `swiat/cutscenka_biomu` (trasa 354 st, 8,2 s, plansza DESERT,
  podpisy Rolling Dunes / Whirl Flats / Cactus Canyon / Sphinx Ruins, zbliżenie na Hourglass Guardian z rykiem); zamawia go też scena
  bramy Dżungli (`bramy_krain` ma `przelot: pustynia`). Próba `testy/proba_play.py` punkt **P11** (zrzuty `klatki/09_przelot_wydmy.jpg`,
  `10_przelot_straznik.jpg`): fazy brak → uspokaja → pyta → trwa → brak, lot 8,2 s, ryk, kamera Custom, `WidzialPrzelotPustyni`;
  do P10 wszystkie biomy są w próbie oznaczone „widziane”, żeby przelot nie blokował walk;
- quest **DESERT EXPLORER** (`atr:WidzialPrzelotPustyni`, 700 rybek) w `src/server/Questy.server.luau`; walki i Strażnik Pustyni
  liczą się do questów od 18.12 (DESERT GUARDIAN, DESERT HUNTER);
- miniatura płytki DESERT w teleporcie (`swiat/teleport_chmury/miniatury.py`, 190 części, zrzut `klatki/07_teleport_desert.jpg`);
- `swiat/poradnik` (Pustynia na liście kontenerów przelotu), `swiat/bizuteria` (czwarta kraina puli, wartości robocze) i żetony kowala
  (`swiat/kowal_proba` `kontenery_walk` + `PustyniaPasGra`; kowal działa w grze i losuje łup przedmiotów z walk).
Zostaje:
- 11 nowych sztuk biżuterii Pustyni (arkusz `pustynia_bizuteria.jpg`, tylko ikony) i ikona/model sakwy Pustyni — lista w `swiat/bizuteria/README.md`;
- zwykłe sety Pustyni (w toku, osobna praca);
- brama do Gór „coming soon” — tak ma być (Gór nie ma).

## Uzupełnienia z 18.12.2026 (agent Karola, zadanie „Pustynia — braki Pawła”)
- **Jajko Pustyni (błąd P07 z 17.12):** to nie był błąd gry. Jajko stoi za bramą Dżungli (bez `PokonalStraznikaDzungli` gracz jest
  cofany do x 2344), a otwarcie bramy uruchamia scenkę klucza, która trzyma postać i kamerę — E w jej trakcie nic nie robi.
  Po scence (stan `otwarta`, kamera Custom) E kupuje jajko: Gold 5000→2300 (−2700), `PetyKupioneJajkaPustyni` 0→1, zdarzenie
  „wyklucie”, 0 błędów konsoli. Próba ma teraz `--tylko-jajko` (P07 + P09 + P08 po otwarciu bramy Dżungli, bez walk, ok. 1,5 min)
  i diagnozę stanowiska jajka (`P07_diag`: podpowiedź, odległość, pozycja gracza).
- **Portrety potworów w panelu walki:** pięć przezroczystych portretów 512 px (render Blendera z obrysem, popiersia dla
  Piaskowira, Sfinksa i Strażnika) — `python -B swiat/pustynia_potwory/render.py portrety` → `swiat/test_walki2/ikony/<klucz>.png`
  → `ikony_potworow.py wgraj` (rejestr `swiat/test_walki2/ikony_potworow.json`, moduł `IkonyPotworow`, 20 wpisów). Wgrane 18.12,
  moderacja „Approved”.
- **Index (P09):** zakładka DESERT w ITEMS (piaskowa zakładka `IdxKrainaPiaskowa`, zestaw Hourglass Warden klasy gracza) i wiersz
  jajka Pustyni w PETS (ikona jajka z Blendera `JajkoIkonaPustyni`, pięć petów z ikonami; przy czterech krainach lista się
  przewija). Obrazy wgrane przez `tools/wgraj_obrazy.py` (rejestr `swiat/pustynia_pas_gra/rejestr_obrazow.json`).
