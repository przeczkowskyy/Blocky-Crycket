# Dźwięki do strzałów z kotkiem (szkic, `propozycja`)

Efekty dźwiękowe do czterech szkiców: Sonic Fracture, Nine Lives, Inkborn Dragon i Zero Hour. Zlecił Paweł 24.12.2026.
**Nic nie jest wgrane do Roblox** — na to potrzebna jest osobna zgoda („tak”) na konkretne pliki.

| Plik | Co to jest |
|---|---|
| `sciezki/<strzał>.ogg` | gotowa ścieżka strzału, długości jego pętli; gra w kółko razem z animacją |
| `dzwieki.json` | 59 dźwięków z Higgsfield (55 z Mirelo SFX 2.0, 4 z Seed Audio 1.0): opis, prompt, numer zlecenia; `_b` i `_c` to powtórki |
| `kiedy.py` | kiedy co gra: chwila, głośność, obróbka |
| `miks.py` | obróbka i składanie ścieżek |
| `film.py` | podkłada ścieżki pod nagrania szkiców (`podglad/`, lokalnie) |
| `pobierz.py` | pobiera oryginały do `oryginaly/` (lokalnie; adresy zawierają numer konta) |

Po zmianie w `kiedy.py`: `python swiat/strzaly_dzwiek/miks.py`, potem `python swiat/strzaly_dzwiek/film.py`.

## Zasady, które się sprawdziły
- **Czasy z kodu animacji**, nie na oko: U1 (kopnięcie), U2 (gol), kroki kotka przez jego tabelę `MAPA`, odbicia piłki z tych samych wzorów.
- **Telefon nie gra basu.** Generator daje uderzenia głównie poniżej 60 Hz. Opcja `cieplo` dorabia im składowe 100–1400 Hz, a `gora` podnosi resztę.
- **Cisza przed uderzeniem.** Ok. 0,08 s przed kopnięciem i golem trwające dźwięki spadają do 18%, więc uderzenie się wybija.
- **Wspak zamiast generowania.** Kurtyna światła i cofanie czasu to dźwięki puszczone od tyłu.
- **Ogon wchodzi w początek**, dzięki czemu pętla nie ma szwu.
- **Głosy zwierząt robi Seed Audio 1.0**, resztę Mirelo SFX 2.0. Z Mirelo ryk był szumem, a miauknięcie piskiem zabawki.
- **Odsłuch bez uszu:** film z dźwiękiem wysłany do analizy wideo w Higgsfield (tryb `deep`) z pytaniami o konkretne sekundy. Wyłapał sztuczne miauknięcie i za ostry ryk, których nie widać na wykresach. Ostateczna ocena należy do człowieka.

Głośność wszystkich ścieżek: ok. −15 LUFS, szczyt najwyżej −1 dB.
