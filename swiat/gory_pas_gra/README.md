# Góry w grze — piąta kraina (potwory, walki, łup, Strażnik)

*Status: **propozycja** (23.12.2026, agent Pawła, na polecenie Pawła „no to wprowadźmy góry i ich elementy, żeby testerzy mieli do nich dostęp”).
W Studio od 23.12.2026, **nieopublikowane**. Liczby potworów, nagród i ceny są robocze.*

> **W skrócie.** Ten sam kod gry co Las, Bagno, Dżungla i Pustynia (`swiat/las_pas_gra`, `swiat/las_potwory`). Ten pakiet daje dane,
> przeciwników i aktorów. Kontener `Workspace/GoryPasGra` stoi na mapie `Workspace/GoryPas` (krótka mapa, 3415 części; tło `GoryPasTlo`,
> 416 części). Wejście: brama na końcu Pustyni, otwarta po pokonaniu Strażnika Klepsydry. Kto pokonał go wcześniej, ma Góry od razu,
> także w teleporcie. Poziomy 65–85, za Kamiennym Pasterzem brama Lodowca „wkrótce”.

## Pliki
| Co | Gdzie |
|---|---|
| mapa: pełna i krótka, tło | `swiat/gory_pas/` (`generuj.py`, `krotki/`, `tlo.py`), skracanie `swiat/biomy/przycinarka.py --tylko gory` |
| przeciwnicy dla silnika v3 i strojenie (BALANS) | `przeciwnicy.py` (`--ziaren 300`, `--przed`) |
| generator danych (strefy, poziomy, mgła, brama, aktorzy) | `generuj_dane.py` (`--sprawdz`) → `zrodla/*.luau`, `silnik/DaneWalkiGor.luau` |
| aktorzy z rigów `ReplicatedStorage/GoryPotwory` i efekty `EfektyGor` | `zrodla/PrzygotowanieAktorow.luau`, `zrodla/AktorzyGor.luau` |
| budowa w Studio | `zbuduj.py` (`--sucho`, `--skrypty`; `--publikacja` — wydanie, wpis w `tools/publikacja_bc.json`) |
| testy | `testy/test_gor.py` (bez Studio), `testy/proba_play.py <folder poza repo>` i `testy/proba_biegu.py <folder poza repo> --boki` (Play) |

**Kolejność po zmianie mapy:** `gory_pas/generuj.py` → `przycinarka.py --tylko gory` → `generuj_dane.py` → `zbuduj.py`. Przycinarka zmienia skrót
danych, więc odwrotna kolejność zostawia dane nieaktualne i `publikacja_bc.py --sprawdz` je odrzuci.

## Balans (typowy sprzęt, wygrane trzech klas wzorcowych na poziomie potwora)
| Potwór | Wygrane gracza |
|---|---|
| zwykłe Gór, gracz na poziomie 65 | 47–74% (zwykłe Pustyni na tym poziomie: 76–100%) |
| Bellhorn Ram, poziom 65 | 74% (ostatni zwykły potwór Pustyni: 76%) |
| Rimebeard Yeti (84), gracz na poziomie 65 | 7% (Sfinks z Pustyni: 43%) |
| Stone Shepherd (85), gracz na poziomie 65 / 85 | 3% / ok. 37% (Strażnik Pustyni na 65: 37%) |

## Gdzie jeszcze są Góry
Zapis i nagrody (`stan_gracza`), kuźnia ze składnikami i przedmiotami (`kuznia`), biżuteria, kowal, klucz i brama (`bramy_krain`), teleport
(`teleport_chmury`), przelot pierwszego wejścia (`cutscenka_biomu`), jajko (`jajka_candy/studio/ustaw_gory.luau`), questy i auto-walka
(`src/server`), Index, muzyka (`dzwiek_gra`), poradnik.

**Skrót dla testerów:** przycisk „Skrót testera: Góry (poziom 65)” w panelu admina (`swiat/panel_admina/README.md`).

## Czego jeszcze nie ma
- **Portrety potworów w walce:** pięć obrazków jest gotowych (`swiat/test_walki2/ikony/`), ale nie są wgrane do Roblox. Do tego czasu walka pokazuje
  obrazek zastępczy. Wgranie wymaga zgody i udostępnienia folderu: `python -B swiat/test_walki2/ikony_potworow.py wgraj`.
- **Klucz, kłódka i ogniwo Gór:** modeli jeszcze nie ma. Scenka bramy rysuje je z klocków, tak jak kłódkę Pustyni.
- **Umiejętności:** potwory używają ruchów i obrażeń, które silnik już zna. Powalenie przez owcę i nora świstaka są tylko w próbnych walkach (pytanie 268).
- **Lodowiec:** brama na końcu Gór jest zamknięta.
