# Trening AFK — w szufladzie

Odłożone 30.11.2026 na inną grę (sesja główna Karola i Pawła 30.11.2026: „rezygnujemy z treningu”,
„zostaje w szufladzie na inną grę”). W Blocky & Crycket statystyki pochodzą teraz z przedmiotów, drzewka i petów.

Ten folder **nie jest mapowany przez Rojo** (`default.project.json` mapuje tylko `src/`), więc nic stąd nie trafia
do gry. Pliki przeniesione `git mv` z dawnych miejsc — historia zmian zostaje w gicie:

| plik | dawne miejsce | co robił |
|---|---|---|
| `TreningAFK.server.luau` | `src/server/` (ServerScriptService.Server) | serwer stanowisk AFK: maty, rekwizyty, pasek, przyrost statystyk, sklep trenera (pakiet profilu `TreningAFK`) |
| `TreningAFKClient.client.luau` | `src/client/` (StarterPlayerScripts.Client) | okno trenera, panel treningu, kamera i pozy postaci na stanowisku |
| `TreningAFKDane.luau` | `src/shared/` (ReplicatedStorage.Shared) | dane stanowisk, kolory, tempo, limit treningu, ceny sklepu trenera |

Mini-gry Training Center (sześć gier na próbę) leżą dalej w `swiat/trening_proba/` — też odłożone (patrz README tam).

Żeby użyć w innej grze: skopiować pliki do `src/` tamtej gry, dodać kontener stanowisk (dawniej plac treningowy
w `swiat/miasteczko_bazar/budynki/training_center.py`, usunięty z miasteczka 30.11.2026 — jest w historii gita)
i podpiąć przyrost statystyk do stanu gracza.
