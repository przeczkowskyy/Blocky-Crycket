# Dźwięki do strzałów z kotkiem (szkic, `propozycja`)

Efekty dźwiękowe do czterech strzałów (Sonic Fracture, Nine Lives, Inkborn Dragon, Zero Hour) i trzech pojedynków z bramkarzem. Zlecił Paweł 24.12.2026.
**W Roblox:** osiem ścieżek (cztery strzały z mocniejszym japońskim akcentem i oba zakończenia dwóch pojedynków) w jednym pliku, zasób `98242704767304` (zgoda Pawła 24.12.2026, moderacja w toku). Szkic gra z niego całe ścieżki, a Crycket 11 tymczasowo wycięte kawałki.
**Wgrane 25.12.2026:** `assets/audio/arkusz/crycket11_pojedynki.ogg` = 118194305715774, tory do gry Crycket 11 z okrzykami Galaxy Yarn i Cardboard Titan (opis niżej). Okno Crycket11 nie ma zgód Open Cloud, dopóki gra nie jest na Roblox, więc plik poszedł przez okno głównej gry: `python tools/roblox_upload_audio.py wgraj-studio <plik> --nazwa "…"`, a numer wpisuje się w `NAGRANIE` w `Dzwiek.luau`.
Starsze zasoby, już nieużywane: `100879512869430` (sześć ścieżek, słabszy akcent), `136223659477602` (strzały z głosem), `78606464129902` (pojedynek), `134887974120675` (strzały bez głosu).

| Plik | Co to jest |
|---|---|
| `sciezki/<strzał>.ogg` | gotowa ścieżka strzału, długości jego pętli; gra w kółko razem z animacją |
| `dzwieki.json` | 124 nagrań z Higgsfield (99 z Mirelo SFX 2.0, 25 z Seed Audio 1.0): opis, prompt, numer zlecenia; `_b` i `_c` to powtórki, `_jp`…`_jp6` to próby akcentu (gra strzelec `_jp4` i bramkarz `_jp6`) |
| `kiedy.py` | kiedy co gra w czterech strzałach: chwila, głośność, obróbka |
| `kiedy_pojedynek.py` | to samo dla pojedynku; chwile czyta z `swiat/pojedynek_bramkarz/zdarzenia.json` |
| `kiedy_fala.py` | to samo dla drugiego pojedynku; chwile czyta z `swiat/pojedynek_fala/zdarzenia.json` |
| `kiedy_klebek.py` | to samo dla trzeciego pojedynku; chwile czyta z `swiat/pojedynek_klebek/zdarzenia.json` |
| `miks.py` | obróbka i składanie ścieżek |
| `arkusz.py <nazwa>` | jeden plik do Roblox z kilku ścieżek w `assets/audio/arkusz/`: `kotki_komplet` (wszystkie dziesięć; tak wgrywać kolejne wersje). `strzaly_kotka_glos` i `pojedynek` to pliki już wgrane, nie przebudowywać; `arkusz.json` mówi, gdzie zaczyna się która |
| `gra.py` | tory do gry Crycket 11: osobno strzelec i osobno bramkarz, od razu w czasie gry; robi `crycket11_pojedynki.ogg` i `gra.json` |
| `test_gry.py <luau.exe>` | bez Studio: czy każda para strzał + obrona ma okrzyki, kopnięcie, lot, uderzenie i wynik, i czy nagranie pasuje do `Tempo.luau` |
| `wgraj_gre.py` | wgranie torów przez okno Crycket11 (tryb Edit) i wpisanie numeru do `Dzwiek.luau` |
| `film.py` | podkłada ścieżki pod nagrania szkiców (`podglad/`, lokalnie) |
| `pobierz.py` | pobiera oryginały do `oryginaly/` (lokalnie; adresy zawierają numer konta) |

Po zmianie w którymś `kiedy*.py`: `python swiat/strzaly_dzwiek/miks.py` (albo tylko zmienione ścieżki, np. `miks.py fala_obrona fala_gol`), potem `film.py`, `film.py pojedynek`, `film.py pojedynek2`, `film.py pojedynek3` i `arkusz.py kotki_komplet` z tego samego folderu.

## Crycket 11: dźwięk w grze
Gra skraca scenę nierówno (`Tempo.luau`), więc całej ścieżki szkicu nie da się w niej puścić. `gra.py` składa surowe nagrania od nowa na chwile gry: 9 torów (5 strzelców, 4 bramkarzy) razy dwa wyniki, plus dwa miauknięcia. Klient puszcza dwa tory naraz, raz, od początku do końca.
- **Kolejność:** `gra.py` (albo tylko zmienione, np. `gra.py klebek tytan`), `gra.py sprawdz`, `test_gry.py`, zgoda człowieka, `wgraj_gre.py`.
- **Po zmianie `Tempo.luau` albo `Czas.luau`** trzeba złożyć i wgrać nowy plik; `test_gry.py` kończy się wtedy błędem.
- **Nie przewijać grającego dźwięku.** Zmiana `TimePosition` w trakcie to 0,07–0,12 s ciszy (zmierzone w Play 25.12.2026). Stary kod robił to co 0,5 s, bo odtwarzacz rusza po ok. 0,12 s, a zakładał 0,05 s: 8–13 przewinięć na pojedynek, porwane słowa i lot. Start planować z wyprzedzeniem: `Play(SoundService:GetMixerTime() + 0,16)` trafia z błędem do 0,02 s.
- **Bez wgranego pliku** `Dzwiek.luau` gra kawałki z zasobu `98242704767304` (włóczka i karton bez okrzyku), a gdy i on się nie wczyta, dźwięki wbudowane w Roblox.

## Zasady, które się sprawdziły
- **Czasy z kodu animacji**, nie na oko: U1 (kopnięcie), U2 (gol), kroki kotka przez jego tabelę `MAPA`, odbicia piłki z tych samych wzorów.
- **Telefon nie gra basu.** Generator daje uderzenia głównie poniżej 60 Hz. Opcja `cieplo` dorabia im składowe 100–1400 Hz, a `gora` podnosi resztę.
- **Cisza przed uderzeniem.** Ok. 0,08 s przed kopnięciem i golem trwające dźwięki spadają do 18%, więc uderzenie się wybija.
- **Wspak zamiast generowania.** Kurtyna światła i cofanie czasu to dźwięki puszczone od tyłu.
- **Ogon wchodzi w początek**, dzięki czemu pętla nie ma szwu.
- **Głosy zwierząt robi Seed Audio 1.0**, resztę Mirelo SFX 2.0. Z Mirelo ryk był szumem, a miauknięcie piskiem zabawki.
- **Odsłuch bez uszu:** film z dźwiękiem wysłany do analizy wideo w Higgsfield (tryb `deep`) z pytaniami o konkretne sekundy. Wyłapał sztuczne miauknięcie i za ostry ryk, których nie widać na wykresach. Ostateczna ocena należy do człowieka.
- **Głos:** wszystkie cztery nazwy w jednym nagraniu, więc mówi je ta sama postać (`glos_strzelca_jp4`). Nazwa pada, gdy wchodzi plansza, i kończy się przed kopnięciem; w tym czasie reszta dźwięków cichnie do 42%. W pojedynku LUCKY pada tuż przed kopnięciem, a FORTRESS tuż po nim (`glos_bramkarza_jp6`), więc kopnięcie nie zagłusza słów.
- **Akcent robi pisownia, nie opis:** prośba o „japońskiego aktora” dała 0/10. Nazwy w katakanie dały 8/10, ale kilka słów było niezrozumiałych. Jedno zmienione słowo („Sonikku Fracture”) było u strzelca za słabe: Paweł nie słyszał akcentu. Wybrał całą nazwę zapisaną łacinką: „Sonikku Frakchaa”, „Nain Laivzu”, „Inku-born Doragon”, „Zero Awaa”. U bramkarza wystarczyło „Lucky Fortoresu”, a w drugim pojedynku woła „Taidaru Kuroo”. W trzecim: „Gyarakushii Yaan” i „Kaadoboodo Taitan”.
- **Głos zawsze sprawdzać osobno i bez podpowiedzi:** pierwsze nagranie bramkarza zamiast LUCKY FORTRESS miało zdanie po chińsku. Prosić analizę o wypisanie słów, nie podając, jakie mają być.
- **Woda z pierwszego nagrania brzmiała sztucznie** (rosnąca fala, deszcz, wrzenie, otrząsanie). Pomogły powtórki z opisem prawdziwej wody, bez słów o grze i stylu; w ścieżkach grają wersje `_b`.
- **Nitka to nie „magiczna nitka”.** Opis owijania dał kliknięcia, a zaciskania grzechotkę. Pomogły rzeczy, które istnieją: kołowrotek wędkarski i skrzypiąca lina okrętowa (`_b`).
- **Ściśnięte słowo zmienia sens:** „Yarn” przyspieszone o 24% i ucięte na końcu słychać jako „Young”. Lepiej zacząć okrzyk wcześniej niż go ściskać.
- **Filmy z dźwiękiem MP3, nie AAC:** podgląd w VS Code nie gra AAC i film wydaje się niemy.
- **W Studio** dźwięk prowadzi czas animacji (`Pokaz.client.luau`, funkcja `graj`): zwolnienie obniża ton, pauza ucisza. Po zmianie ścieżek trzeba wgrać nowy plik (za zgodą) i wpisać nowy numer.

Głośność wszystkich ścieżek: ok. −15 LUFS, szczyt najwyżej −1 dB.
