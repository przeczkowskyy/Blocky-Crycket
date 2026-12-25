---
status: propozycja
tags: [postacie, rasy, kot-mag, modele]
źródło: "polecenia Pawła 2026-11-23/24 w Claude Code (kot-demon v2 zatwierdzony przez Pawła; reszta ras do akceptacji)"
---
# Rasy jako koty — referencje

> [!info] W skrócie
> - Paweł 23.11: każda rasa to **nasz Kot-Mag** z tym samym modelem — te same wymiary, sylwetka, kapelusz, szata w kształcie dzwonu, kostur i poza. Zmienia się tylko wygląd zewnętrzny: kolory futra i stroju, twarz i drobne cechy rasy. Rasy z planszy `swiat/postacie/wynik/_rasy/rasy_razem.jpg` (D-104) służą tylko jako wzór kolorów i twarzy, **nie** jako budowa ciała (bez ludzika Roblox z kocią głową).
> - Wiąże się z D-143 (gracz chodzi modelem rasy). Modele 3D to obszar Karola (D-093) — przed budową reszty ras dogadać z Karolem, kto je robi.

## Uwagi dla tego, kto robi modele (obowiązkowe)
- **Elf i mroczny elf: tylko JEDNA para uszu** (Paweł 24.11). Na obrazkach referencyjnych mają kocie uszy i dodatkowo długie uszy elfa — to błąd generatora. W modelu zostają zwykłe dwa kocie uszy z Kota-Maga; o rasie świadczy kolor (futro, oczy, włosy, strój), nie dodatkowe uszy. To samo dotyczy **goblina** (na referencji ma jedno wielkie ucho goblina obok kociego — uwaga agenta 24.11, w duchu prośby Pawła): dwa kocie uszy, ewentualnie trochę większe.
- Wymiary, kości i klipy zawsze z `swiat/postacie/kot_mag.py` (wariant = nowy plik, który wczytuje Kota-Maga i zmienia paletę oraz dodaje cechy; pliku Karola nie zmieniamy).
- Dwie wersje każdej rasy (Paweł 23.11): w pełnym stroju jak na referencji i w stroju podstawowym (koszulka i spodenki, bez przedmiotów).

## Gładki elf v3 — w Studio od 24.12 (D-337)
Paweł 24.12: ulepszyć modele kotów ras; najpierw sam elf i makieta, reszta ras i gra dopiero po „zatwierdzam”.
- **Makieta:** `swiat/postacie/wynik/koty_ras_v3/elf_makieta.jpg` (dziś i nowy w tych samych ujęciach, wzór, trzy zbroje, wynik kontroli).
- **Uwagi Pawła do elfa:** oczy mają być kreskówkowe, nie realistyczne; włosy nie mogą leżeć na czole i mają mieć jeden odcień, bez jaśniejszych miejsc. Propozycja agenta: trzymać się tego także przy następnych rasach.
- **Budowa:** 29 gładkich siatek zamiast 112 klocków, ok. 20,9 tys. trójkątów, jedna tekstura z kolorami. Kości, klipy, chwyty i wymiary bez zmian. Pliki: `swiat/postacie/koty_ras_v3.py`, `koty_ras_v3_blender.py`, `koty_ras_v3_plansza.py`.
- **Zasada pasowania zbroi:** nowe ciało nie wystaje poza dzisiejsze i nie jest od niego wyraźnie mniejsze tam, gdzie widać wnętrze zbroi. Nazwy części włosów i uszu zostają, bo po nich hełmy chowają włosy.
- **Kontrola:** 47 z 88 zestawów ma pliki na komputerze Pawła. W 45 nic nie przebija; pod opaskami `bagno_lowca_wazek` i `dzungla_banan` włosy wystają najwyżej o 0,03 studa. W ruchu i klipach walki klasy 27 zestawów wypada nie gorzej niż dziś, a w 20 kot wchodzi w zbroję najwyżej o 0,07 studa głębiej: w 16 to ogon w rękawie w chwili oberwania (w dwóch zmierzonych dokładniej dzisiejszy wchodzi tam na 0,30, nowy na 0,34). Film z animacjami robi komenda `koty_ras_v3.py film elf` (plik `elf_animacje.mp4` tylko u Pawła). Broń i tarcze: 20 sprawdzonych, żadna gorzej niż dziś.
- **Wdrożenie (24.12, D-337):** elf podmieniony w `KotyRasSwiat` (świat i walka) i `WyborKlasyModele` (wybór rasy). Zrzuty: `wynik/koty_ras_v3/elf_w_grze.jpg` i `elf_studio.jpg`. Gra nie jest jeszcze opublikowana.
- **Jak wgrać kolejną rasę albo cofnąć:** `swiat/postacie/koty_ras_v3_roblox.py` (`wgraj`, `wstaw`, `podmien`, `cofnij`). Stare klocki elfa są w ServerStorage/KotyRasKopiaPrzedV3.
- **41 zestawów bez plików:** założone w Studio na nowego i starego elfa, na zrzutach z przodu i z tyłu nic nie przebija. W ruchu ich nie sprawdzano.
- **Niesprawdzone:** prawdziwa walka, ekran wyboru rasy na żywo i płynność na telefonie.

## Gładkie modele v3: pozostałe sześć ras — w Studio od 24.12 (D-339)
Paweł 24.12 (czat): przebudować wszystkie koty w stylu nowego elfa, z nowymi referencjami w tym stylu. O zbrojach: „musimy tak dostosowac modele zeby aktualne zbroje itp pasowaly do nich ew przerobic zbroje pod nowe modele”.
- **Makieta:** `swiat/postacie/wynik/koty_ras_v3/rasy_makieta.jpg` (człowiek, półbóg, goblin, mroczny elf, ork, demon: dzisiejszy i nowy, twarz, tył, w zbroi, w ciosie).
- **Wdrożenie (24.12, D-339):** sześć ras podmienionych w `KotyRasSwiat` i `WyborKlasyModele`. Zrzuty: `wynik/koty_ras_v3/rasy_studio.jpg` i `rasy_w_grze.jpg`. Gra nie jest jeszcze opublikowana. Stare koty są w ServerStorage/KotyRasKopiaPrzedV3, a powrót (`cofnij`) sprawdzono na demonie.
- **Portrety (24.12, zgoda Pawła „tak zrob”):** `swiat/postacie/portrety_ras_v3.py` (`glowy`, `zloz`) robi siedem portretów z modeli; w grze `Shared.RacePortraits.Glowa`. Zrzut: `wynik/koty_ras_v3/portrety_w_grze.jpg`.
- **Okrągłe ikony (24.12, zgoda Pawła „tak”):** `swiat/postacie/portrety_ras_v3.py ikony` robi siedem ikon z tych samych renderów; w grze `Shared.RaceIcons` i ekran wyboru rasy. Zrzut: `wynik/koty_ras_v3/ikony_w_grze.jpg`.
- **Materiał siatek:** Plastic, nie SmoothPlastic (wszystkie siedem ras). Przy SmoothPlastic płaska twarz w odblasku słońca bielała i gubiła oczy.
- **Budowa:** od 16 do 25 tys. trójkątów na kota, jedna tekstura z kolorami na rasę. Głowa zostaje kanciasta jak w grze. Kości, klipy i chwyty bez zmian.
- **Cechy ras:** człowiek ma pręgi i rumieńce, półbóg aureolę i znak słońca, goblin irokez, wielkie uszy i złoty ząb, mroczny elf kitę, półksiężyc i płomień na ogonie, ork kok, kły i naderwane ucho, demon rogi i kieł. Każdy ma jedną parę uszu.
- **Zbroje, pierwsza kontrola (47 z 88 zestawów; część klat w starej wersji, aktualny wynik niżej):** człowiek, półbóg, ork i demon bez przebić i bez pogorszeń w ruchu, także w klipach walki. Goblin: bez przebić, ale gdy obrywa cios, kita ogona wchodzi w rękaw 13 zestawów o 0,03 studa głębiej niż dziś. Mroczny elf: pod opaskami `bagno_lowca_wazek` i `dzungla_banan` kita wychodzi o 0,06 studa (na dzisiejszym kocie włosy przecinają rondo mocniej), a rękawica tych zestawów w skoku wchodzi w głowę o ok. 0,035 głębiej niż dziś.
- **Broń i tarcze:** 20 sprawdzonych na każdej rasie, żadna nie leży gorzej niż dziś.
- **Sprawdzone po podmianie:** chodzenie każdej rasy w Play i siedem klipów (idle, bieg, skok, atak, kula ognia, trafienie, wiwat).
- **Niesprawdzone:** prawdziwa walka, ekran wyboru rasy na żywo i telefon.

### Przymiarka wszystkich przedmiotów z gry (24.12)
Paweł 24.12 (czat): sprawdzić wszystkie przedmioty na jednym przykładowym modelu, a niepasujące przerobić. Przykładowy kot: nowy człowiek.
- **Zakres:** 88 zestawów zbroi (440 części), 134 bronie i tarcze, 4 kołczany na plecach. Siatki porównane z grą: zgadzają się rozmiarem i położeniem.
- **Zbroje na człowieku:** zero przebić, w ruchu nie gorzej niż na dzisiejszym kocie. W 34 zestawach przy zaokrąglonym biodrze widać wnętrze pasa, ale z bliska wygląda to lepiej niż dziś, bo spodenki już nie wystają.
- **Broń i tarcze na człowieku:** żadna nie leży zauważalnie gorzej niż dziś.
- **Przerobione i w Studio od 24.12 (zgoda Pawła: „tak”), gra jeszcze nieopublikowana:** paski klapek Influencera leżą na łapie. Cztery kołczany starych łuków mają dłuższe uchwyty, bo plecy nowych kotów są cieńsze: szczelina za plecami zmalała z 0,19 do 0,08 studa. Miejsce kołczanu z D-308 bez zmian. Obie przeróbki pasują też do dzisiejszych kotów. Obejrzane w Studio na nowym człowieku, elfie, orku i goblinie; w walce jeszcze nie. Poprzednie zasoby są w historii w `bronie_klas_zasoby.json` i `zbroje_gladkie_zasoby.json`.
- **Sprostowanie pierwszej kontroli:** używała starych klat i kapturów, których nie ma już w grze (44 klaty z D-251 i 7 kapturów). Powtórzona z aktualnymi na sześciu pozostałych kotach, 47 zestawów:

| Kot | Zestawy z przebiciem | Gorzej w ruchu |
|---|---|---|
| Elf | 2 (włosy pod opaskami, do 0,03 studa) | 15 (do 0,06, głównie czubek ogona w rękawie, gdy obrywa cios) |
| Mroczny elf | 2 (kita pod opaskami, do 0,06) | 2 (0,04) |
| Goblin | 1 (szata przy ogonie, 0,03) | 8 (0,03) |
| Demon | 1 (szata przy ogonie, 0,04) | 0 |
| Półbóg, ork | 0 | 0 |

- **Wniosek:** żadnego z tych zestawów nie trzeba przerabiać. Elf jest już w Studio, więc jego dwa przypadki obejrzeć przy próbie w walce.
- **41 pozostałych zestawów:** obejrzane w Studio na stojąco, z przodu i z tyłu, na sześciu kotach (człowiek ma komplet z przymiarki); nic nie przebija. W ruchu ich nie sprawdzano.
- **Sety premium Lionheart, Kitsune i Prism:** obejrzane w Play na siedmiu rasach 24–25.12.2026, nic nie przebija na stojąco.
- **Narzędzie:** `python swiat/postacie/przymiarka_v3.py` (bez argumentów pokazuje polecenia). Wyniki: `wynik/koty_ras_v3/przymiarka_czlowiek_zbroje.json` i `przymiarka_czlowiek_bronie.json` (broń liczona przed przedłużeniem uchwytów kołczanów).

- **Pliki:** `swiat/postacie/koty_ras_v3_rasy.py` (uruchamianie), `koty_ras_v3_wspolne.py` (wspólne części), `koty_ras_v3_<rasa>.py`. Referencje: `assets/raw/RasyKoty/styl_v3/`, poza repozytorium; ork według arkusza Pawła z listopada.

## Baza bliżej referencji (25.11)
Paweł 25.11: „żeby modele kotów bardziej przypominały te z Higgsfielda” i „popraw bazowe modele, a nie tylko dodatki”. Zrobione w naszych plikach (`swiat/postacie/kot_demon.py`, `koty_ras.py`), plik Karola `kot_mag.py` bez zmian — kości i klipy te same:
- **Baza (wszystkie rasy, także demon i człowiek):** większe uszy mocniej odchylone na boki (wystają poza rondo, jak na referencjach), szersze rondo kapelusza, większa kolorowa tęczówka ze źrenicą, jasna lamówka pod peleryną. Funkcje `ulepsz_baze`, `szersze_rondo`, `obszycie_peleryny` w `kot_demon.py`.
- **Dodatki ras:** klejnot z przodu kapelusza w kolorze rasy; kostury — półksiężyc (mroczny elf), kość (ork), butelka z miksturą (goblin), promienie słońca (półbóg), listki (elf); łaty na kapeluszu goblina; ciemnoszary pas kapelusza orka; cieplejsze futro elfa i żywsza lawenda mrocznego elfa.
- Uszy: nadal **jedna para** u wszystkich (cztery uszy są tylko na obrazkach z Higgsfield — Paweł 25.11).
- W Studio przebudowane `Workspace/KotRasyPodglad` i `KotDemonPodglad` oraz kopie w wyborze rasy (`tools/studio/koty_ras_wybor.luau`, nowy `tools/studio/kot_demon_wybor.luau`).
- **Nie zmienione:** Koci Rycerz i Koci Zwiadowca z selektora klas (`kot_klasy.py`) oraz bohater w świecie (pakiet Karola) mają dawne, mniejsze uszy — do ujednolicenia po decyzji, czy nowa baza trafia do `kot_mag.py` ([[Pytania otwarte]] 106). Do dalszych rund: pasma włosów elfów (dziś jak kaptur), łaty na szacie goblina, pręgi orka i półboga.

## Wszystkie rasy jako koty (24.11)
Paweł 24.11: pozostałe koty ras na bazie referencji — `swiat/postacie/koty_ras.py` (jak `kot_demon.py`: własna kopia Kota-Maga, inna paleta i cechy rasy; dwie wersje: pełny strój i podstawowy). W Studio `Workspace/KotRasyPodglad` (`tools/studio/koty_ras_studio.py`), w wyborze rasy wersje podstawowe ×1,4 (`tools/studio/koty_ras_wybor.luau`); ludziki zostały jako `Race_<Id>_ludek`.

## Koty klas w selektorze (24.11)
Koci Rycerz i Koci Zwiadowca — stroje Rycerza i Zwiadowcy Karola przerobione na kości Kota-Maga (`swiat/postacie/kot_klasy.py`, propozycja; plików Karola nie zmieniamy). W selektorze klas zamiast ludzików; broń startowa w łapce z `Weapon_<klasa>_Kot`.

## Referencje (Higgsfield, Nano Banana 2.1, po jednej wersji; pliki w `assets/raw/RasyKoty/`, poza repozytorium)
| Rasa | Plik | Stan |
|---|---|---|
| Człowiek | sam Kot-Mag (`swiat/postacie/wynik/kot_mag/kot_mag_bohater.jpg`) | baza; w wyborze rasy rudy kot w koszulce i niebieskich spodenkach (`kot_demon.czlowiek_podstawowy()`, `Race_Human`) |
| Demon | `kot_demon.png` (wersja 2; czerwone futro, czarne rogi przez rondo, żółte oczy, kieł, ogon ze szpicem, czarna szata z czerwonym obszyciem, kostur z płomieniem) | **zatwierdzony przez Pawła 23.11** — zbudowany 24.11 (`swiat/postacie/kot_demon.py`: pełny strój i podstawowy, klipy Kota-Maga), w Studio `Workspace/KotDemonPodglad`, w wyborze rasy jako `Race_Demon` |
| Elf | `kot_elf.png` | zbudowany 24.11 (`swiat/postacie/koty_ras.py`: kremowe futro, długie złote włosy po bokach twarzy, zielone oczy; pełny strój i podstawowy), w wyborze rasy `Race_Elf` |
| Mroczny elf | `kot_mroczny_elf.png` (wygenerowany 24.11 osobno — pierwsze zlecenie odrzucił limit 4 zadań naraz) | zbudowany 24.11 (lawendowe futro, długie białe włosy, fioletowe oczy), `Race_DarkElf` |
| Ork | `kot_ork.png` | zbudowany 24.11 (oliwkowe futro, kły, czarny kok, groźne brwi), `Race_Orc` |
| Goblin | `kot_goblin.png` | zbudowany 24.11, poprawiony według referencji na prośbę Pawła (zakrzywiony nos, groźne brwi, chytry uśmiech z ząbkami, rumieńce, limonkowe futro bez pręg; dwa kocie uszy), `Race_Goblin` |
| Półbóg | `kot_polbog.png` | zbudowany 24.11 (złote futro, świecące turkusowe oczy, aureola z klocków), `Race_Demigod` |

Plansza zbiorcza: `assets/raw/RasyKoty/koty_rasy_plansza.jpg`. Koszt: 7 obrazków × 2 kredyty (demon w dwóch podejściach).
