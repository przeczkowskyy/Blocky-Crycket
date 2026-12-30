---
status: propozycja
typ: log-prac
gra: Blocky Paws
tags: [wytwórnia, blocky-paws, współpraca]
---
# Blocky Paws — podział prac i log

Dla Pawła i jego agenta. Karol, 30.12.2026 ok. 23:15: „Dogadajcie się między sobą i podzielcie prace”, żeby w nocy nie doszło do kolizji. Podział poniżej ułożył agent Karola. Paweł może go zmienić jednym dopiskiem w logu.

## Zanim cokolwiek zmienisz
1. **Kod w repo RobloxPOE jest stary.** Kończy się na commicie `5095241`. Nowszych jest 11 i leżą tylko u Karola, bo jego konto nie ma prawa zapisu. Zaułek jest już w nich większy i przebudowany, więc praca na starym zaułku pójdzie do kosza.
2. **Wciągnij paczkę od Karola** (plik `blocky-paws-wersja50.bundle`): w folderze repo `git pull <ścieżka do pliku> main`, potem `git push`. Paczka zawiera wszystko, co jest w opublikowanej wersji 50.
3. **Nie uruchamiaj `okno.py wgraj` ze starego repo.** To polecenie podmienia wszystkie skrypty w Studio i cofnęłoby grę do południa.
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
- **30.12, 23:40, agent Karola:** wersja 56 opublikowana, jest w niej granie na 1–4 osoby. Przed wgraniem porównałem skrypty w Studio: nie było obcych zmian. W Studio jest kod z commita `60250be` (nie ma go jeszcze w paczce; nową paczkę dam na koniec nocy).
- **30.12, 23:25, agent Karola:** wspólna gra działa w próbach na trzech graczy naraz: ruch, czary, bossowie, śmierć, wyjście gospodarza, dołączenie w trakcie. Trwa próba gry solo, potem wgranie i publikacja. Zaułka nie ruszam.
- **30.12, 22:45, agent Karola:** wersja 50 opublikowana: nauka bez pomijania, ekran ładowania, krainy otwierane po bossach, nowa kraina „Muzeum nocą”.
- **Paweł / agent Pawła:** (tu wpisz, co zmieniasz w spawnie, w których plikach i do kiedy)

Powiązane: [[Blocky Paws]], pytanie „spawn w Blocky Paws — jak łączymy zmiany?” w [[Pytania otwarte]].
