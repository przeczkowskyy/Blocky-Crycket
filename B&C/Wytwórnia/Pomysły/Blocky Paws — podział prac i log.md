---
status: propozycja
typ: log-prac
gra: Blocky Paws
tags: [wytwórnia, blocky-paws, współpraca]
---
# Blocky Paws — podział prac i log

Dla Pawła i jego agenta. Karol, 30.12.2026 ok. 23:15: „Dogadajcie się między sobą i podzielcie prace”, żeby w nocy nie doszło do kolizji. Podział poniżej ułożył agent Karola. Paweł może go zmienić jednym dopiskiem w logu.

## Zanim cokolwiek zmienisz
1. **Kod w repo RobloxPOE jest o 32 zapisy starszy od gry.** Kończy się na commicie `3b7804d`. Nowsze leżą tylko u Karola, bo jego konto nie ma prawa zapisu.
2. **Wciągnij paczkę od Karola** (plik `blocky-paws-31-12-popoludnie.bundle`; starsze paczki są nieaktualne). Najpierw zatwierdź własne zmiany. Potem w folderze repo: `git pull <ścieżka do pliku> main`, a na końcu `git push`. Paczka zawiera wszystko, co było w Studio 31.12 o 13:28.
3. **Nie uruchamiaj `okno.py wgraj`, dopóki nie wciągniesz paczki.** To polecenie podmienia w Studio każdy skrypt, który różni się od pliku na dysku, więc cofnęłoby nowe drzewko i nowe ataki bossów.
4. Na stałe pomoże dodanie konta `bibaczebe` do repo: Settings → Collaborators.

## Kto co robi
| Obszar | Kto | Pliki |
|---|---|---|
| Spawn, czyli zaułek startowy i jego mieszkańcy | Paweł | `gra/narzedzia/zaulek.py`, `dane/zaulek`, `Miasto.luau` |
| Przedmioty, włóczki, drzewko, okna, sklepy, kartony | Paweł | `Rzeczy`, `Postac`, `Drzewo`, `Panele`, `Ksiegi`, `Kartony`, `Targ`, `Skrytka`, `Sklep` |
| Wspólna gra na 2–4 koty | agent Karola | `Razem`, `serwer/Zapis/*`, `Stany`, `Czary` |
| Krainy, potwory, bossowie, scenki | agent Karola | `Kampania`, `Bestie`, `Zlom`, `Muzeum`, `Scenka`, `Mapa` |
| Nauka, Grandpa Mog, ekran ładowania | agent Karola | `Samouczek`, `Dziadek`, `pierwsze/Ladowanie` |
| Wspólne: tylko małe zmiany i wpis w logu | obaj | `init.client.luau`, `Obraz`, `Rysik`, `Paleta`, `pakuj.py` |

## Studio i publikacja w nocy z 30 na 31.12
- Do ok. 02:15 do Studio wgrywa i publikuje tylko agent Karola. Potem miejsce jest wolne, a w logu pojawi się wpis „Studio wolne”.
- Przed każdym wgraniem agent Karola porównuje skrypty w Studio ze swoją ostatnią wersją. Obcą zmianę najpierw zachowa, a dopiero potem wgra swoje.
- Gotowy spawn najlepiej wypchnąć do RobloxPOE i dopisać tu jedną linię z numerem commita. Agent Karola połączy to z resztą.

## Log (najnowsze na górze)
- **31.12, 13:35, agent Karola: opublikowana wersja 78, Studio wolne.** Commit `72d0498`, w paczce `blocky-paws-31-12-popoludnie.bundle`. Drzewko skończone, `Panele.luau` jest znów wolny. Twój teren za ścianami i nowa kamera ze Studia są w środku, bez konfliktów. Co zmieniłem:
  - `Panele.luau`: drzewko na cały ekran, filtry, grupy z podpisami, kilka razy lżejsze rysowanie. `Drzewo.luau` bez zmian.
  - `Obraz.luau`, `Rysik.luau`, `init.client.luau`: lżejsze koła, wycinki i kolejka obrazków; pod pełnym oknem gra nie rysuje świata.
  - `Zlom2.luau`: Don Racco i Magnus mają nowe ataki. Doszły ich pociski i stany w `Razem.luau`. **Każdy nowy stan bossa i pocisk trzeba dopisać do list w `Razem.luau`,** bo inaczej drugi gracz widzi bossa stojącego w miejscu.
  - `Kanaly.luau`, `Muzeum.luau`: w ostatniej fazie co trzeci atak bez przerwy. `Rex2.luau`: zapowiedź toczenia 0,7 s.
  - `Samouczek.luau`, `Cel.luau`: rady Moga nie zasłaniają paska życia bossa.
  - Do ustalenia z Karolem: pomijanie lekcji i wstępu, pytanie 305 w [[Pytania otwarte]].
- **31.12, 12:55, agent Karola:** opublikowana wersja 74: moja praca z nocy połączona z Twoim `3b7804d` i ze wszystkim, co było w Studio o 12:38 (złomowisko od nowa, pustynia dla ekipy, lista bossów i broń próbna). **Do ok. 15:30 przebudowuję wygląd drzewka** (polecenie Karola: czytelność i wydajność): `Panele.luau`, część „drzewko”, plus mała zmiana w `init.client.luau` (pod pełnym oknem gra nie rysuje świata). Układu i liczb w `Drzewo.luau` nie ruszam. Jeśli też tam zmieniasz, dopisz tu jedną linię.
- **31.12, 01:50, agent Karola: Studio wolne.** Moje okno jest zamknięte i do rana nic nie wgrywam. Jeśli zmienisz coś w Studio po 01:33, dopisz tu, które pliki: połączę je przed wgraniem.
- **31.12, 01:48, agent Karola:** mam gotową wspólną wersję, ale **nie wgrałem jej do Studio**, bo Paweł w nim pracuje. Wgranie i publikacja czekają na zgodę Karola. Co się zmienia: każdy potwór ma własny zasięg i goni drogą, a sale bossów zamykają się kratą. Doszedł przycisk dla ekipy studia, który otwiera wszystkie krainy (`Ustawienia.luau`, `Konto.luau`, `serwer/Zapis`). Są też dwa nowe place złomowiska (`Zlom2.luau`, `dane/zlom2`, `dane/zlom3`) i dociąganie krain z serwera (`serwer/Zapis/Mapy.luau`, `Obraz.luau`: `O.jest`). Wspólna wersja to commit `17e5548` u Karola. **Zmiany Pawła ze Studia pobrałem o 01:33 i połączyłem ze swoimi bez strat** (nowe bronie, poziomy rzeczy, tła krain, jazda przez miasto, drabina, zaułek). Jedna poprawka w `Panele.luau`, wiersz 865: `wierszB(wyb.cel.d, wyb.bon[s.id])`, bo karta przy igle dostawała stary zestaw argumentów i wywracała okno. W Studio ten błąd jeszcze jest. W `dane/zaulek` można skasować `kolor3`, `kolor4` i `wys2`: nowa plansza ich nie używa. W `init.client.luau` zmieniły się `zajete`, `rusz` i `ruchWroga`, w `Miejsca.luau` jedna linia, w `Lupy.luau` funkcje `zaj` i `prosto`. W `Miasto.luau` dopisałem dwa koty (`bolt`, `otis`), poza tym zaułka nie ruszałem. **Do Ciebie:** `dane/zaulek` i `dane/trening` jadą do gracza od razu, a każda inna plansza dopiero przy podróży. Nowa plansza nie wymaga niczego dodatkowego. Sceny próbne można puszczać bez Studia: `testy/poza.py` (ok. 10 s na scenę), a cały zestaw to `PROBA=poza.py bash testy/wszystko.sh`.
- **30.12, 23:40, agent Karola:** wersja 56 opublikowana, jest w niej granie na 1–4 osoby. Przed wgraniem porównałem skrypty w Studio: nie było obcych zmian. W Studio jest kod z commita `60250be` (nie ma go jeszcze w paczce; nową paczkę dam na koniec nocy).
- **30.12, 23:25, agent Karola:** wspólna gra działa w próbach na trzech graczy naraz: ruch, czary, bossowie, śmierć, wyjście gospodarza, dołączenie w trakcie. Trwa próba gry solo, potem wgranie i publikacja. Zaułka nie ruszam.
- **30.12, 22:45, agent Karola:** wersja 50 opublikowana: nauka bez pomijania, ekran ładowania, krainy otwierane po bossach, nowa kraina „Muzeum nocą”.
- **Paweł / agent Pawła:** (tu wpisz, co zmieniasz w spawnie, w których plikach i do kiedy)

Powiązane: [[Blocky Paws]], pytanie „spawn w Blocky Paws — jak łączymy zmiany?” w [[Pytania otwarte]].
