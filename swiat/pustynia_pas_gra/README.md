# Pustynia w grze — czwarty biom (potwory, walki na arenie, łup, brama za przełącznikiem)

*Status: **propozycja** (17.12.2026, agent Karola, zadanie „Paweł na wakacjach: Pustynia”). Pustynia jest
**ZAMKNIĘTA dla graczy** do decyzji Karola o wyglądzie potworów (pytanie 244). Pakiety `swiat/pustynia_*` są Pawła,
tę warstwę gry prowadzi od 17.12 agent Karola. Modele potworów bez zmian.*

> **W skrócie.** Ten sam kod gry co las, Bagno i Dżungla (`swiat/las_pas_gra`, `swiat/las_potwory`); ten pakiet daje
> dane, konfigurację i aktorów. Kontener `Workspace/PustyniaPasGra` stoi na mapie Pawła `Workspace/PustyniaPasSzkic`.
> Pięć gatunków (Scarab Roller, Sandwhirl, Thorntail Scorpion, rzadki Sandstone Sphinx, Hourglass Guardian), poziomy 45–65,
> XP ×11 (ok. 495 zwykłych walk jak w Dżungli), walki na arenie `ArenyWalki/Pustynia` z rigami i efektami Pawła.

## Pliki
| Co | Gdzie |
|---|---|
| przeciwnicy dla silnika v3 + strojenie (BALANS) | `przeciwnicy.py` (`--ziaren 300`, `--przed`) |
| generator danych (strefy, poziomy, mgła, brama, aktorzy) | `generuj_dane.py` (`--sprawdz`) → `zrodla/*.luau`, `silnik/DaneWalkiPustyni.luau` |
| aktorzy z rigów `ReplicatedStorage/PustyniaPotwory`, efekty `EfektyPustyni`, rozpad bossów | `zrodla/PrzygotowanieAktorow.luau` (haczyk wspólnych `SerwerPotworow`/`KlientPotworow`; inne biomy go nie mają) |
| budowa w Studio | `zbuduj.py` (`--sucho`; `--publikacja` odmawia, póki Pustynia zamknięta) |
| testy | `testy/test_pustyni.py` (offline), `testy/proba_play.py <folder poza repo>` (Play, jedna sesja) |

## Dwa zamki
1. Mapa nazywa się `PustyniaPasSzkic`, więc Dżungla trzyma „Desert coming soon” (szuka `Workspace/PustyniaPas`
   z `Wygenerowane`).
2. Pakietu nie ma w `tools/publikacja_bc.json`: w wersji do wydania zostaje strażnik Studio, a kontener sam się usuwa.

## Jak otworzyć Pustynię (po decyzji Karola)
1. Mapa Pawła: `swiat/pustynia_pas/kontekst.py` `KONTENER = "Workspace/PustyniaPas"`, przebudować znaczniki
   (`krotki/`) i mapę w Studio (albo w Studio zmienić nazwę `PustyniaPasSzkic` → `PustyniaPas`, `Wygenerowane = true`).
   Ta sama nazwa: `swiat/dzwiek_gra/ustawienia.json`, `swiat/jajka_candy/studio/ustaw_pustynia.luau` (komentarz).
2. Tu: `zbuduj.py` `MAPA = "PustyniaPas"`, `python -B generuj_dane.py`, testy, `python -B zbuduj.py`.
3. `tools/publikacja_bc.json` → `pakiety`: dopisać `WPIS_WYDANIA` z `zbuduj.py`; w `zbuduj.py` zdjąć odmowę `--publikacja`;
   `test_pustyni.py` test 2a/2b/2c odwrócić.
Dżungli nie trzeba ruszać: po pojawieniu się mapy sama zdejmuje „coming soon”. W próbie robi to „przełącznik” (punkt P02).

## Balans (300 ziaren, klasy wzorcowe W / Z / M na poziomie potwora)
| gatunek (poziom) | przed | po |
|---|---|---|
| Scarab Roller (45) | 66 / 74 / 90% | 72 / 77 / 84% |
| Sandwhirl (51) | 59 / 59 / 50% | 73 / 71 / 64% |
| Thorntail Scorpion (57) | 69 / 69 / 65% | bez zmian |
| Sandstone Sphinx (64; gracz 65) | 8 / 15 / 12% (9 / 15 / 13%) | 41 / 34 / 46% (44 / 36 / 49%) |
| Hourglass Guardian (65; gracz 66) | 17 / 22 / 15% (21 / 25 / 16%) | 34 / 33 / 34% (36 / 36 / 36%) |

Dżungla dziś: zwykłe 64–84%, Pancernik Ruin 30 / 42 / 52%, Wąż Stu Lian 22 / 20 / 18% (D-111: 34 / 40 / 34%).

## Braki (poza tą pracą)
Przelot pierwszego wejścia, questy Karczmy, zwykłe i epickie sety Pustyni (kuźnia Pustyni i trzy legendy są od 17.12 —
`swiat/kuznia/README.md`), Pustynia w `AutoWalka`, `teleport_chmury`, `cutscenka_biomu`, `poradnik`, `bizuteria`.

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
