# Dźwięki do strzałów z kotkiem (szkic, `propozycja`)

Efekty dźwiękowe do czterech szkiców: Sonic Fracture, Nine Lives, Inkborn Dragon i Zero Hour. Zlecił Paweł 24.12.2026.
**W Roblox:** pierwsza wersja, jeszcze bez głosu: zasób `134887974120675` (zgoda Pawła 24.12.2026, moderacja w toku). Gra tylko w szkicu, nie w grze.
**Wersja z głosem** (kotek krzyczy nazwę strzału) jest gotowa w plikach i filmach; do Roblox jeszcze nie wgrana.

| Plik | Co to jest |
|---|---|
| `sciezki/<strzał>.ogg` | gotowa ścieżka strzału, długości jego pętli; gra w kółko razem z animacją |
| `dzwieki.json` | 61 nagrań z Higgsfield (55 z Mirelo SFX 2.0, 6 z Seed Audio 1.0): opis, prompt, numer zlecenia; `_b` i `_c` to powtórki |
| `kiedy.py` | kiedy co gra: chwila, głośność, obróbka |
| `miks.py` | obróbka i składanie ścieżek |
| `arkusz.py` | jeden plik do Roblox: `assets/audio/arkusz/strzaly_kotka_glos.ogg`, a `arkusz.json` mówi, gdzie zaczyna się która ścieżka |
| `film.py` | podkłada ścieżki pod nagrania szkiców (`podglad/`, lokalnie) |
| `pobierz.py` | pobiera oryginały do `oryginaly/` (lokalnie; adresy zawierają numer konta) |

Po zmianie w `kiedy.py`: `python swiat/strzaly_dzwiek/miks.py`, potem `film.py` i `arkusz.py` z tego samego folderu.

## Zasady, które się sprawdziły
- **Czasy z kodu animacji**, nie na oko: U1 (kopnięcie), U2 (gol), kroki kotka przez jego tabelę `MAPA`, odbicia piłki z tych samych wzorów.
- **Telefon nie gra basu.** Generator daje uderzenia głównie poniżej 60 Hz. Opcja `cieplo` dorabia im składowe 100–1400 Hz, a `gora` podnosi resztę.
- **Cisza przed uderzeniem.** Ok. 0,08 s przed kopnięciem i golem trwające dźwięki spadają do 18%, więc uderzenie się wybija.
- **Wspak zamiast generowania.** Kurtyna światła i cofanie czasu to dźwięki puszczone od tyłu.
- **Ogon wchodzi w początek**, dzięki czemu pętla nie ma szwu.
- **Głosy zwierząt robi Seed Audio 1.0**, resztę Mirelo SFX 2.0. Z Mirelo ryk był szumem, a miauknięcie piskiem zabawki.
- **Odsłuch bez uszu:** film z dźwiękiem wysłany do analizy wideo w Higgsfield (tryb `deep`) z pytaniami o konkretne sekundy. Wyłapał sztuczne miauknięcie i za ostry ryk, których nie widać na wykresach. Ostateczna ocena należy do człowieka.
- **Głos:** wszystkie cztery nazwy w jednym nagraniu, więc mówi je ta sama postać (`glos_strzelca`). Nazwa pada, gdy wchodzi plansza, i kończy się przed kopnięciem; w tym czasie reszta dźwięków cichnie do 42%. `glos_bramkarza` (LUCKY FORTRESS) czeka na pojedynek.
- **Filmy z dźwiękiem MP3, nie AAC:** podgląd w VS Code nie gra AAC i film wydaje się niemy.
- **W Studio** dźwięk prowadzi czas animacji (`Pokaz.client.luau`, funkcja `graj`): zwolnienie obniża ton, pauza ucisza. Po zmianie ścieżek trzeba wgrać nowy plik (za zgodą) i wpisać nowy numer.

Głośność wszystkich ścieżek: ok. −15 LUFS, szczyt najwyżej −1 dB.
