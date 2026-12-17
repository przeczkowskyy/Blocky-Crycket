# Potwory Pustyni i Desert Egg — szkice (Blender, bez Higgsfielda)

Status: potwory przyjęte, jajko w wariancie **B** (D-293, Paweł 16.12.2026). Runda 2: Strażnik Klepsydry zbudowany od nowa, przyjęty przez Pawła jako wzór. Runda 3: pozostała czwórka przerobiona na ten wzór (do obejrzenia). Opis: `B&C/Gra/Pustynia — plan krainy (propozycja).md` (§3, §5). W grze i w Studio tego nie ma.

| Plik | Co |
|---|---|
| `podglad/przeciwnicy.jpg`, `porownanie.jpg`, `jajko.jpg` | plansze do oceny |
| `podglad/runda_3.jpg` | runda 3: cztery potwory przed i po, niżej cała piątka |
| `podglad/poprawki.jpg` | runda 2: skorpion i Strażnik Klepsydry przed i po, niżej dwaj strażnicy krain w jednej skali |
| `skarabeusz_kulacz.py`, `piaskowir.py`, `skorpion_cierniogon.py`, `kamienny_sfinks.py`, `straznik_klepsydry.py` | modele: `zbuduj()` zwraca `Stwor` (= `Postac` typu „stwor”: kości, zaczepy, bryły); bez klipów |
| `kamien.py` | język rodziny: paleta piaskowca, `belka`, `tafla`, `slepia` (wąskie oczy), `brwi`, `romb`; `blok`, `pylon`, `rysa` bierze od Strażnika |
| `ksztalty.py` | dodatkowe miękkie bryły (`miekki`, `toczony`, `rura`, `spirala`), ciosane płyty i wstęgi (`loft`, `warstwy`, `wstega`), oczy, punkty na elipsoidzie |
| `blender_gladkie.py` | dokłada te bryły i gładkie cieniowanie do `swiat/postacie/biblioteka/blender_postac.py` bez zmiany tamtego pliku; przyjmuje te same argumenty |
| `tekstury_jajka.py`, `jajko_blender.py`, `tekstury/` | dwa zdobienia jajka na bryle i z podziałem skorupy jajek Candy, gniazdo pustyni |
| `render.py`, `render_blender.py`, `plansze.py` | rendery i składanie plansz |

    python -B swiat/pustynia_potwory/tekstury_jajka.py
    python -B swiat/pustynia_potwory/render.py            # przeciwnicy i porównanie
    python -B swiat/pustynia_potwory/render.py runda3     # plansza rundy 3
    python -B swiat/pustynia_potwory/render.py kontrola   # kontrast z piaskiem przed i po
    python -B swiat/pustynia_potwory/render.py portrety   # 5 przezroczystych portretów do panelu walki (→ swiat/test_walki2/ikony/)
    JAJKO_IKONA=1 blender -b --factory-startup --python swiat/pustynia_potwory/jajko_blender.py -- <folder>   # ikona 2D jajka Pustyni (Index)
    python -B swiat/pustynia_potwory/render.py poprawki   # plansza rundy 2
    python -B swiat/pustynia_potwory/render.py jajko      # plansza jajka
    python -B swiat/pustynia_potwory/render.py robocze piaskowir   # szybki podgląd jednego

Po akceptacji: dopisać klipy (`p.klip(...)`) w modułach i skierować `podglad_postaci.py` / `przebuduj.py` na
`blender_gladkie.py` (zwykły `blender_postac.py` nie zna nowych brył). Eksport GLB/FBX tą drogą nie był jeszcze próbowany.

## W Studio (17.12.2026)

`python -B swiat/pustynia_potwory/do_gry/wdroz.py <krok> [id …]`, kolejno: `siatki` (Blender, siatka na kość) → `wgraj` → `wstaw` (`ReplicatedStorage/SiatkiPotworow`) → `szablon` (rig z Motor6D) → `klipy` → `pokaz`. Zmieniony klip: samo `klipy <id>`. Zmieniony model: od `siatki`. Cofnięcie: `usun`.

- Klipy: `klipy/<id>.py` — `dodaj(p)`, `CHWILE` (klatki trafienia), `KROK_STUDY` (studów na cykl chodu). Piaskowir i skorpion korzystają z narzędzi w pliku skarabeusza, sfinks z pliku strażnika.
- Podgląd klipu: `podglad_klipu.py`; filmy wszystkich klipów: `podglad/klipy_<id>.mp4`, w grze: `podglad/potwory_w_grze.mp4`.
- `PokazPotworow.client.luau` działa tylko w Studio; to nie jest walka. Sfinks w marszu i walce stoi na czterech łapach (`postawa`), a odpoczywa w siadzie (`siada` → `idle` → `wstaje`).
- **Próbne walki:** `wdroz.py walka` (po każdej zmianie modelu, klipów albo liczb). W Play podejdź do potwora i naciśnij E („Fight”). Prawdziwy silnik i odtwarzacz z `TestWalki2`, bohater wzorcowy na poziomie potwora, bez łupu i zapisu, scena w strefie potwora na mapie. Wspólne pliki walk bez zmian: skrypty `WalkaSerwer` i `WalkaKlient` dopisują aktorów dopiero w trakcie Play.
- Statystyki, umiejętności i zaczepy: tabela `POTWORY` w `do_gry/walka.py`; `python -B …/walka.py` drukuje wygrane trzech klas. Po zmianie kości albo zaczepów powtórz też `szablon <id>`, inaczej rig w Studio nie ma nowych punktów.
- **Arena (17.12):** próbne walki idą na arenie walk Pustyni „Dziedziniec Słonecznego Zegara” (`swiat/areny_walki`, klucz `pustynia`, `Workspace/ArenyWalki/Pustynia`); gdy jej nie ma, `WalkaKlient` stawia scenę w strefie potwora na mapie.
- **Efekty umiejętności (17.12):** `do_gry/EfektyPustyni.luau` dopisuje u klienta nowe nazwy do rejestrów `Efekty3D` (wspólny plik bez zmian), a pola `pocisk`/`wybuch`/`aura`/`wyglady` w `POTWORY[...]["um"]` je wybierają (pola czasu sceny zostają jak we wpisie ogólnym).
- **Runda 2 efektów (17.12, Paweł, D-298):** każda walka Pustyni idzie na arenie; Sand Quake to grube, spiczaste kolce piaskowca (dwa krzyżowe „daszki” z klinów, `kolec3d`) wyrastające sprężyście wokół celu; Sun Beam niesie zarys słońca (pierścień z 16 odcinków i 12 promyków jak u peta Little Sphinx) zamiast kuli; Stone Pounce Sfinksa zostawia krater z turkusowymi pęknięciami, Crystal Gaze wyrasta turkusowymi kryształami wokół łap; Molten Glass zostawia kałużę szkła. Zrzut kolców: `podglad/sand_quake_kolce.jpg`.
- **Porażka (17.12, Paweł: „Strażnik niech się rozsypuje, coś na Sfinksa”):** `EfektyPustyni.porazka` (wołane z `WalkaKlient`). Strażnik — gdy wypada łup (D-292, atrybut `BossRozpad`), kopie jego 22 brył drżą, świecące części gasną, bryły walą się w stos (od kamery), odbijają od ziemi i zapadają w kopczyk piasku sypiącego się z klepsydry (2,3 s). Sfinks — 0,9 s po upadku oczy rozbłyskują turkusem, ciało zapada się w wydmę ze strumieniem piasku, na szczycie zostaje turkusowy kryształek (3,4 s). Atrybut próby `OstatniaPorazkaPustyni`. Klatki: `podglad/porazka_straznik.jpg`, `porazka_sfinks.jpg`, film `podglad/porazki.mp4`. Słabe: kamera łupu stoi blisko kota, więc bryły Strażnika zajmują pół kadru, a panel wyniku zakrywa koniec rozpadu.
  - Strażnik: Sand Quake — pęknięcia ziemi ze złotą szczeliną i płyty piaskowca wyskakujące spod celu; Sun Beam — tarcza słońca nad koroną i promień do celu; Stone Skin — płyty piaskowca zlatują się na ciało i krążą (status).
  - Scarab: Rolling Boulder — odłamki piaskowca i piasek; Stone Skin jak u Strażnika.
  - Sandwhirl: Molten Glass — kula rozżarzonego szkła z kapiącym żarem, szklane odpryski; Sand Wall — wir piasku i piaskowa powłoka.
  - Scorpion: Cactus Sting — trzy kolce kaktusa i jad; Claw Slam — pazury na krzyż, fala i piasek.
  - Sphinx: Stone Pounce — turkusowa smuga, fala i piasek; Crystal Gaze — turkusowe promienie i krąg kryształu.
- Pomarańczowy Neon `FF7A0A` w świetle gry robi się żółty, więc w Studio idzie `FF5E00`.
- Słabe miejsca: przedramiona Strażnika wchodzą w boki przy przekręcaniu klepsydry; kula Sandwhirla zostaje w dłoni po rzucie (pocisk dorobi warstwa walki).

- Sfinks (17.12): przednia łapa to jeden filar bez łokcia, więc przy unoszeniu wsuwa się w bark; w połowie `siada` i `wstaje` ogon ociera się o lewe udo.

## Zasady rodziny Pustyni

Wzór: `straznik_klepsydry.py`. Nowy potwór tej krainy ma spełniać wszystkie punkty.

- **Bryła:** ciosane bloki z fazą, schodkowe płyty, rysy. Zagłębienia ciemnobrązowe (`cien`), nie czarne.
- **Kolor:** piaskowiec w 2–3 tonach, ciemny brąz, oszczędnie złoto i turkus. Mocno świeci tylko bursztyn; u Sfinksa turkus. Bez fioletu, różu i koralu.
- **Twarz:** ciężki łuk brwiowy i wąskie świecące oczy opadające do środka (`slepia` + `brwi`).
- **Własny akcent i sylwetka,** żeby nie zlewały się w brązowe bloki:
  - Scarab: prawie czarny żuk, turkusowy pas i złoty rant, jasna kula ruin;
  - Sandwhirl: jasne wstęgi piasku, rozdarty lej z rdzeniem, kamienna maska;
  - Scorpion: czerwonawy kamień, zielony ogon, przygaszony czerwony kwiat;
  - Sphinx: pasy złota i turkusu, turkusowe oczy i pęknięcia.
- **Hierarchia:** zwykłe do 5 tys. trójkątów i mało detali, Sfinks do 7 tys., Strażnik największy.
- **Pułapka:** ostre, cienkie końce (`wstega` z `koniec` poniżej 0,2, szpic w planie `warstwy`) dają w renderze czarne kolce obrysu. Stępić koniec.

## Runda 3 (16.12.2026)

| Potwór | Zmiana | Trójkąty przed → po | Wysokość przed → po | Kontrast z piaskiem przed → po |
|---|---|---|---|---|
| Scarab Roller | dwie schodkowe płyty jak amulet, żar w szczelinach, masywny róg, kula z odłamkami ruin | 6804 → 3096 | 3,79 → 4,16 (z rogiem) | 55 / 91% → 54 / 85% |
| Sandwhirl | lej z ostrych wstęg, świecący rdzeń, pierścień ruin, pęknięta maska, dwie oderwane dłonie | 6442 → 3738 | 6,80 → 7,17 (z okruchami nad maską) | 32 / 63% → 35 / 72% |
| Thorntail Scorpion | kamienne segmenty, kleszcze z zębami w gardzie, kaktus tylko w ogonie i szczelinach | 8150 → 3308 | 6,23 → 6,20 (z ogonem) | 42 / 95% → 49 / 86% |
| Sandstone Sphinx | ciosany posąg, starte pasy nakrycia, wąskie oczy, odłamane prawe ucho | 8510 → 4124 | 7,25 → 7,46 | 34 / 88% → 36 / 89% |
| Hourglass Guardian | tylko krótki nasyp zamiast sopli z piasku na prawym barku | 7052 → 6782 | 13,08 | 40 / 85% → 40 / 85% |

Kontrast bez obrysu: mediana ΔE na brzegu sylwetki / część brzegu z ΔE powyżej 25. Liczby z rundy 2 niżej pochodzą z innego ujęcia, więc nie porównuj ich wprost.

- Kości, hierarchia i nazwy zaczepów bez zmian. Przesunięte w skorpionie: stawy `KciukL/P` i zaczepy `PiescL/PAttachment`, bo szczypce są teraz uniesione.
- Wersje „przed” `render.py` czyta z historii gita (commit `722fdcca`, przedrostek `r2:`).
- Słabe strony: odłamki pierścienia Sandwhirla z przodu leżą blisko lewej dłoni; z boku jego wstęgi są cienkie. Kula Scaraba zasłania z przodu część żuka.
- Opis wyglądu w planie krainy (§3) jest jeszcze stary (cukierkowe kolory, duże oczy).
- Nie sprawdzono: ruchu i przenikania (brak klipów), eksportu FBX/GLB, importu do Studio, kolorów w świetle gry, widoku od tyłu.

## Runda 2 (16.12.2026)

| Potwór | Zmiana | Trójkąty przed → po | Wysokość | Kontrast z piaskiem przed → po |
|---|---|---|---|---|
| Thorntail Scorpion | tylko kolory: przygaszona zieleń kaktusa, kremowe kolce, jedyny żywy akcent to kwiat | 8150 → 8150 | 6,23 | 61 / 100% → 48 / 97% |
| Hourglass Guardian | cała bryła od nowa: kolos z ciosanego piaskowca, wąskie świecące oczy, klepsydra za żebrami, korona z obelisków | 10244 → 7052 | 12,15 → 13,08 | 42 / 90% → 38 / 78% |

Kontrast bez obrysu: mediana ΔE na brzegu sylwetki / część brzegu z ΔE powyżej 25.

- Wersje „przed” `render.py` czyta z historii gita (commit `be7de511`), więc planszę da się odtworzyć.
- Strażnik ma te same nazwy i hierarchię kości oraz zaczepy co wcześniej, ale **inne położenie stawów**. Klipów jeszcze nie było, więc nic się nie psuje.
- Sypiący się piasek przy klepsydrze jest częścią bryły. W grze lepiej zastąpić go cząsteczkami. Sople na barku usunęła runda 3.
- Nie sprawdzono: ruchu (brak klipów), przenikania przy zginaniu rąk, importu do Studio, kolorów w świetle gry.
