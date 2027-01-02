---
status: propozycja
---
# Poradnik v3 — film i prowadzenie za rękę (Karol 2.01.2027)

Projekt: `B&C/Gra/Poradnik v3 — film i prowadzenie za rękę (propozycja).md` (pytanie 307). Kontener `Workspace/Poradnik`
(atrybut `Wygenerowane`), pakiet `poradnik` na liście wydania (`tools/publikacja_bc.json`). Wcześniejszy poradnik (v2,
11 kroków z teleportem) jest w historii gita.

**Po co ta wersja (Karol, po uwagach graczy):** „zamiast tutorialu cutscenka po wyborze postaci z krótkim lore i co masz
robić; tutorial jako filmik prowadzący gracza za rękę. Tutorial i to tepanie było niejasne dla ludzi. Tutorial powinien
zawierać więcej naszych mechanik z gry, ale też żeby nie był za długi bardzo”.

## Przebieg

| Krok (`dane.py` → `kroki`) | Pasek | Co robi gracz |
|---|---|---|
| `krol` | STEP 1/5 | staje 16 st przed królem; gdy 2,5 s nic nie robi, kot sam podchodzi; krótka scenka: klucz i brama |
| `slime` | STEP 1/5 | biegnie za królem do Lasu, pierwsza walka (najwyżej 45 s po wyborze postaci), +6 SLIME GOO |
| `kowal` | STEP 2/5 | biegnie za królem do kuźni, kuje pierwszą broń |
| `slime2` | STEP 3/5 | wraca do Lasu i bije slime'a nową bronią — ma poczuć różnicę |
| `jajko`, `zagroda` | STEP 4/5 | wykluwa peta z jajka i przeciąga go na EQUIPPED |
| `drzewko` | STEP 5/5 | odblokowuje miejsce na umiejętność i pierwszą umiejętność klasy |
| `koniec` | — | kamera ok. 10 s jedzie przez miasteczko (pięć budynków, po jednym zdaniu), król żegna gracza, baner |

Cel czasu: razem z filmem otwarcia (35 s, `src/client/FilmWstepu*`) najwyżej 4 minuty — pilnuje tego punkt P22 próby Play.

**Kto dostaje poradnik:** każdy nowy gracz. Nie dostaje go gracz z zapisem `koniec` albo `pominiety` (pakiet profilu
`poradnik`; „pominiety” mają tylko gracze, którzy w wersji 1365 nacisnęli SKIP) ani gracz z postępem bez wpisu poradnika
(poziom > 1 albo choć jedna wygrana, `weteran`). Ponowne wejście wraca do kroku z profilu, a król przychodzi po gracza.
Zapis z kroku v2, którego już nie ma, przechodzi na najbliższy krok v3 (`dawne`). Dary są w profilu (`dary`), więc się nie
powtarzają. Przy znaczniku próby (`ZapisProbaDo`) poradnik rusza tylko z `PoradnikWProbie = true` (w wydaniu zakazane).

## Bieg za królem (`zrodla/Prowadzenie.luau`, `bieg` w `dane.py`)

- Po kroku, gdy nie ma scenek ani okien, król rusza pierwszy, a kot biegnie za nim sam. Kamera jest za plecami, ekrany gry
  schowane, u góry i u dołu czarne pasy, na ekranie tylko król z jednym zdaniem i linijka celu.
- Trasa idzie osią Bramy Leśnej (`osie`), a gdy prosta jest zastawiona, liczy ją nawigacja Robloxa. Bieg do slime'a
  poprawia trasę, gdy slime odejdzie.
- Sterowanie wraca u celu. Gdy kot utknie (`utknal_s`) albo bieg trwa za długo (`maks_s`), gracz dostaje je od razu.
  Gracz, który odszedł daleko i stoi (`wroc_odl`, `wroc_s`), zobaczy króla jeszcze raz.
- Przycisk AUTO krainy sam się włącza co klatkę, dlatego jest na liście `pilnowane_ekrany`.
- W cudzej scenie (pękanie jajka, kucie, przelot) króla nie ma w kadrze.
- Przelot liczy kamerę ze stoiska budynku. Mistrz gier siedzi w karczmie za filarem, więc jego kadr ma własne
  przesunięcia (`oko_od`, `patrz_od` w `dane.py`). Zdjęcie przelotu rób przy przystanku, nie w chwili zmiany podpisu.
- Cel bez stoiska (jajko, `strona_odl` w `cele.jajko`): kot staje ok. 5 studów przed gniazdem po stronie, z której
  przybiegł, a król obok jajka. Stronę serwer pamięta na gracza, więc król nie przeskakuje w następnych krokach; gdy gracz
  jest dalej niż 12 studów (wrócił do gry w mieście), liczy ją od nowa.
- Kamerę trzyma bieg albo przelot tylko do chwili oddania (`Prowadzenie.kamera`). Zaraz potem strażnik w `KlientPoradnika`
  przez 0,4 s sprawdza, czy kadr nie stoi bez właściciela, i wtedy oddaje kamerę postaci (ślad: atrybut `StrazKamery`).
- Teleport został tylko na starcie (`skok.kroki = krol`), bo gracz pojawia się ok. 65 st od króla.

## Zasady kroków (jedna mechanika: `etapy`)

Każdy krok ma w danych: cel w świecie, jedyny dozwolony wydatek, dar, przygotowanie, warunek końca, radę i haczyk „potem”.
Strzałki w oknach to reguły `okna.wskazowki` (pierwsza pasująca wygrywa; otwarte okno bez reguły → strzałka na X).

- **Obowiązkowy (D-282):** bez SKIP TUTORIAL; zdarzenia `pomin` serwer nie przyjmuje.
- **Nic za darmo (D-292):** król daje raz na profil Rybki na kroki: wykucie 100 + jajko leśne 300 = **400**
  (`rybki.na_start`; zgodności z cenami pilnuje `test_4a2`). Do końca poradnika blokada w stanie gracza przepuszcza tylko
  wydatek bieżącego kroku, sprzedaż jest zamknięta, a odmowę widać w czerwonym dymku na dole ekranu.
- **Walki:** w krokach `slime` i `slime2` serwer potworów liczy 12 przebiegów tej samej walki i gra ten, który gracz wygrywa
  z co najmniej 60% życia: za pierwszym razem najbliższy 18 s, za drugim najkrótszy (`swiat/las_potwory`,
  `Stale.WALKI_PORADNIKA`). Statystyki, ciosy i łup bez zmian; poza poradnikiem jest jedno losowanie jak dawniej. Powód:
  szczęście początkującego kończy się z pierwszą bronią, więc druga walka bywała dłuższa od pierwszej. Przegrana nic nie
  zmienia, krok trwa dalej.
- **Pierwsza broń:** daje ją i zakłada sama kuźnia każdemu graczowi bez broni w ręku; poradnik pokazuje WEAPON EQUIPPED!
  dopiero po zamknięciu okna kuźni.
- **Pet (22.12.2026, uwaga Karola):** pet z jajka czeka w plecaku, a kursor pokazuje przeciągnięcie na EQUIPPED. Krok trwa,
  aż gracz go założy, najwyżej 45 s; potem robi to serwer.
- **Drzewko (D-297):** dar 35 Diamentów = SKILL SLOT I (15) + pierwsza umiejętność klasy (20). W poradniku serwer drzewka
  sprzedaje tylko te dwa węzły.
- **Po poradniku od zera (D-330):** Rybki i Diamenty na 0 (zostają kupione za Robuxy), questy bez postępu. Kod promocyjny
  wpisany w trakcie czeka w profilu i wypłaca się po poradniku.
- **Ciche zabezpieczenie (D-282):** krok dłuższy niż 330 s czasu w grze (walki 450 s) kończy serwer; kowal daje wtedy broń,
  jajko peta. Ślad: profil `samo`, atrybut gracza `PoradnikSamo`, liczniki kontenera `Samoczynnych` i `OstatnieSamo`.
- **Znaki w świecie (17.12.2026):** żółty „!” nad celem jak nad królem; slime ma migającą żółtą obwódkę i światło.
- **Strzałki (20.12.2026):** rysowane co klatkę tuż przed obrazem, z położenia przycisku w tej samej klatce.
- **Król przy portalu (D-292, `KrolPortalu.client.luau`):** działa też po poradniku — gracz z Forest Gem i zamkniętym
  portalem widzi króla przy gnieździe.

Styki z innymi pakietami: `swiat/brama_klodka` (w poradniku krótka scenka; potem oddaje króla atrybutem `KrolOddany`),
`swiat/cutscenka_biomu` (Las oznaczony jako obejrzany, bez przelotu w poradniku), `swiat/las_potwory` (walki, pokonany
slime schowany), kuźnia Pawła (`Kuznia/Sygnaly/Poradnik`: „stan”, „dar”, „bron”), `src/server/TelemetriaStart` (lejek).

## Pułapka prób: kamera i Studio MCP

`execute_luau` przywraca `CameraType` sprzed wywołania, jeśli zmienił się w jego trakcie. Dlatego próba naciska dymek E
przez `task.delay` (scenka rusza już po wywołaniu). Gracze bez narzędzia tego nie widzą.

## Od zera u Karola (tylko Studio)

Atrybut kontenera `PoradnikOdNowa = true` i konto z atrybutu `OdNowaDlaGracza` (ustawia `zbuduj.py`, numeru nie ma w repo):
każde Play tego konta zaczyna poradnik od początku. Przełącznik: `zbuduj.py --skrypty --od-nowa | --bez-od-nowa` (od
22.12.2026 wyłączone). Poza Studio nic nie znaczy.

## Pliki

| Plik | Co to jest |
|---|---|
| `dane.py` | wszystkie ustawienia i teksty → `zrodla/DanePoradnika.luau` (nie edytować ręcznie) |
| `logika_poradnika.py` | lustro `zrodla/LogikaPoradnika.luau` (kto dostaje poradnik, przejścia, profil, trasa biegu) |
| `zrodla/SerwerPoradnika.server.luau` | krok w profilu, dary, blokada wydatków, warunki końca, miejsce króla przy celu |
| `zrodla/KlientPoradnika.client.luau` | linijka celu, znaki, strzałki w oknach, król, wyskoki, pokaz peta, pożegnanie |
| `zrodla/Prowadzenie.luau` | bieg za królem, podejście do króla, przelot przez miasteczko, chowanie ekranów |
| `zrodla/KrolPortalu.client.luau` | król przy gnieździe portalu po pierwszym bossie |
| `zbuduj.py` | budowa w Studio: `--sucho`, `--skrypty`, `--od-nowa`, `--bez-od-nowa`, `--usun`, `--publikacja` |
| `testy/test_poradnika.py` | testy offline (dane, logika, źródła, styki, wydanie) |
| `testy/proba_play.py` | cały poradnik w Play jak nowy gracz, ze zrzutem każdego kroku i osią czasu |
| `testy/proba_telefon.py` | to samo na symulowanym telefonie i dotykiem, z kontrolą ekranu (napisy całe i czytelne) |
| `testy/proba_startu.py` | wybór postaci, podejście do króla, SKIP scenek (kuźnia, zaklinanie, sakwa) |
| `testy/proba_filmu.py` | film otwarcia przed poradnikiem (cały, SKIP, brak obrazów) |

```
python -B swiat/poradnik/dane.py
python -B swiat/poradnik/testy/test_poradnika.py
python -B swiat/poradnik/zbuduj.py --skrypty
python -B swiat/poradnik/testy/proba_play.py <folder poza repo> [--do <krok>] [--w] [--ponownie] [--samo] [--dawne]
python -B swiat/poradnik/testy/proba_telefon.py <folder poza repo> [--urzadzenie samsung_galaxy_a06]
```
