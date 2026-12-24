# Dźwięki do strzałów z kotkiem (szkic, `propozycja`)

Efekty dźwiękowe do czterech strzałów (Sonic Fracture, Nine Lives, Inkborn Dragon, Zero Hour) i dwóch pojedynków z bramkarzem. Zlecił Paweł 24.12.2026.
**W Roblox:** sześć ścieżek (cztery strzały i oba zakończenia pierwszego pojedynku z `swiat/pojedynek_bramkarz/`) w jednym pliku, zasób `100879512869430` (zgoda Pawła 24.12.2026, moderacja w toku). Tylko do szkicu, nie do gry. Strzelec ma w nim słabszy akcent (`glos_strzelca_jp6`).
**Nowsza wersja, jeszcze niewgrana:** `assets/audio/arkusz/kotki_komplet.ogg`, osiem ścieżek. Ma mocniejszy japoński akcent strzelca (wybór Pawła 24.12.2026) i oba zakończenia drugiego pojedynku, Nine Lives kontra Tidal Claw (`swiat/pojedynek_fala/`). Drugi pojedynek jest w szkicu w Studio niemy, dopóki ten plik nie zostanie wgrany.
Starsze zasoby, już nieużywane: `136223659477602` (strzały z głosem), `78606464129902` (pojedynek), `134887974120675` (strzały bez głosu).

| Plik | Co to jest |
|---|---|
| `sciezki/<strzał>.ogg` | gotowa ścieżka strzału, długości jego pętli; gra w kółko razem z animacją |
| `dzwieki.json` | 108 nagrań z Higgsfield (85 z Mirelo SFX 2.0, 23 z Seed Audio 1.0): opis, prompt, numer zlecenia; `_b` i `_c` to powtórki, `_jp`…`_jp6` to próby akcentu (gra strzelec `_jp4` i bramkarz `_jp6`) |
| `kiedy.py` | kiedy co gra w czterech strzałach: chwila, głośność, obróbka |
| `kiedy_pojedynek.py` | to samo dla pojedynku; chwile czyta z `swiat/pojedynek_bramkarz/zdarzenia.json` |
| `kiedy_fala.py` | to samo dla drugiego pojedynku; chwile czyta z `swiat/pojedynek_fala/zdarzenia.json` |
| `miks.py` | obróbka i składanie ścieżek |
| `arkusz.py <nazwa>` | jeden plik do Roblox z kilku ścieżek w `assets/audio/arkusz/`: `kotki_komplet` (wszystkie osiem; tak wgrywać kolejne wersje). `strzaly_kotka_glos` i `pojedynek` to pliki już wgrane, nie przebudowywać; `arkusz.json` mówi, gdzie zaczyna się która |
| `film.py` | podkłada ścieżki pod nagrania szkiców (`podglad/`, lokalnie) |
| `pobierz.py` | pobiera oryginały do `oryginaly/` (lokalnie; adresy zawierają numer konta) |

Po zmianie w którymś `kiedy*.py`: `python swiat/strzaly_dzwiek/miks.py` (albo tylko zmienione ścieżki, np. `miks.py fala_obrona fala_gol`), potem `film.py`, `film.py pojedynek`, `film.py pojedynek2` i `arkusz.py kotki_komplet` z tego samego folderu.

## Zasady, które się sprawdziły
- **Czasy z kodu animacji**, nie na oko: U1 (kopnięcie), U2 (gol), kroki kotka przez jego tabelę `MAPA`, odbicia piłki z tych samych wzorów.
- **Telefon nie gra basu.** Generator daje uderzenia głównie poniżej 60 Hz. Opcja `cieplo` dorabia im składowe 100–1400 Hz, a `gora` podnosi resztę.
- **Cisza przed uderzeniem.** Ok. 0,08 s przed kopnięciem i golem trwające dźwięki spadają do 18%, więc uderzenie się wybija.
- **Wspak zamiast generowania.** Kurtyna światła i cofanie czasu to dźwięki puszczone od tyłu.
- **Ogon wchodzi w początek**, dzięki czemu pętla nie ma szwu.
- **Głosy zwierząt robi Seed Audio 1.0**, resztę Mirelo SFX 2.0. Z Mirelo ryk był szumem, a miauknięcie piskiem zabawki.
- **Odsłuch bez uszu:** film z dźwiękiem wysłany do analizy wideo w Higgsfield (tryb `deep`) z pytaniami o konkretne sekundy. Wyłapał sztuczne miauknięcie i za ostry ryk, których nie widać na wykresach. Ostateczna ocena należy do człowieka.
- **Głos:** wszystkie cztery nazwy w jednym nagraniu, więc mówi je ta sama postać (`glos_strzelca_jp4`). Nazwa pada, gdy wchodzi plansza, i kończy się przed kopnięciem; w tym czasie reszta dźwięków cichnie do 42%. W pojedynku LUCKY pada tuż przed kopnięciem, a FORTRESS tuż po nim (`glos_bramkarza_jp6`), więc kopnięcie nie zagłusza słów.
- **Akcent robi pisownia, nie opis:** prośba o „japońskiego aktora” dała 0/10. Nazwy w katakanie dały 8/10, ale kilka słów było niezrozumiałych. Jedno zmienione słowo („Sonikku Fracture”) było u strzelca za słabe: Paweł nie słyszał akcentu. Wybrał całą nazwę zapisaną łacinką: „Sonikku Frakchaa”, „Nain Laivzu”, „Inku-born Doragon”, „Zero Awaa”. U bramkarza wystarczyło „Lucky Fortoresu”, a w drugim pojedynku woła „Taidaru Kuroo”.
- **Głos zawsze sprawdzać osobno i bez podpowiedzi:** pierwsze nagranie bramkarza zamiast LUCKY FORTRESS miało zdanie po chińsku. Prosić analizę o wypisanie słów, nie podając, jakie mają być.
- **Woda z pierwszego nagrania brzmiała sztucznie** (rosnąca fala, deszcz, wrzenie, otrząsanie). Pomogły powtórki z opisem prawdziwej wody, bez słów o grze i stylu; w ścieżkach grają wersje `_b`.
- **Filmy z dźwiękiem MP3, nie AAC:** podgląd w VS Code nie gra AAC i film wydaje się niemy.
- **W Studio** dźwięk prowadzi czas animacji (`Pokaz.client.luau`, funkcja `graj`): zwolnienie obniża ton, pauza ucisza. Po zmianie ścieżek trzeba wgrać nowy plik (za zgodą) i wpisać nowy numer.

Głośność wszystkich ścieżek: ok. −15 LUFS, szczyt najwyżej −1 dB.
