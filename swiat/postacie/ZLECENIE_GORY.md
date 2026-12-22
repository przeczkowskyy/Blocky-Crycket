# Zlecenie: modele 3D przedmiotów Gór i trzech Unique (D-319, Karol 21.12.2026)

Polecenie Karola: „Akcpetuje i wgrywamy. Robimy modele 3D i budujemy”. Ikony są przyjęte i wgrane; modele mają być **wierne ikonom**.
Ten plik to wspólny opis dla agentów. Przeczytaj go w całości, potem docstring `zbroje_gladkie.py` albo `bronie_gladkie.py` i jeden moduł-wzór.

## Wzory (co ma wyjść)
- `assets/refs/przedmioty_gory/sety/<id zestawu>.jpg` — czysty arkusz jednego setu: pola 900 × 900 px obok siebie w kolejności
  **hełm (0–900), klata (900–1800), rękawice (1800–2700), pas (2700–3600), buty (3600–4500), broń (4500–5400), tarcza (5400–6300)**.
  Pole `ikona` przedmiotu = ten prostokąt (albo `SZ.ikona(ARKUSZ, pole)`, które dociąga do rysunku). Ścieżka względem `ZG.PACZKA`: `../przedmioty_gory/sety/<id>.jpg`.
- `assets/refs/przedmioty_gory/v2_legendy_na_kocie.jpg` — jak legendy mają leżeć na kocie (proporcje, grubość, sylwetka; twarz kota jest inna niż w grze).
- Ikony bez tła 512 px: `assets/processed/ZbrojeIkony/<id>_<rzecz>.png`, `assets/processed/BronieEfektyIkony/<id>.png` i `tarcza_<klucz>.png`.
- Potwory, z których są sety (rendery): `swiat/gory_potwory/podglad/`.

## Poprzeczka jakości (wyżej niż Pustynia)
Karol chce zobaczyć, co potrafimy. Dotychczasowe zbroje bywają „wiaderkiem z naklejkami”. W Górach:
1. **Sylwetka z ikony czytelna z 10 m.** Hełm nie jest walcem z wieczkiem: skorupa jak kropla (`zbroje_gladkie_kaptury.Oslona`, `kaptur_miekki`, `czapka`, `zawoj`) albo prawdziwe bryły (płyty łupka, futro w kosmykach, rogi, szczyty gór na barkach). Zawsze oceniaj też tył i profil.
2. **Detal z ikony jako geometria, nie pasek koloru:** płyty zachodzące na siebie, śnieżna czapa z grubym, miękkim brzegiem, sople, sploty liny, dzwonki z sercem, kosmyki futra, szwy, klamry. Najważniejsze 4–6 detali każdej ikony musi być na modelu.
3. **Grubo, miękko, zaokrąglone krawędzie.** 3 tony na materiał (baza, połysk, cień) z ikony; bez szumu i bez pojedynczych poszarpanych trójkątów koloru (`bez_decymacji` przy pasach koloru).
4. **Proporcje jak na szkicu na kocie:** naramienniki i kołnierz wyraźnie wystają, broń gruba.
5. Budżet trójkątów na przedmiot: hełm do 6000, klata do 7000 (z naramiennikami), rękawice do 2400, pas do 2600, buty do 3000, broń i tarcza do 4500. Nie dobijaj do limitu, jeśli nie trzeba.

## Zasady kota (bez wyjątków)
Twarz odsłonięta; uszy kota w hełmie (pole `uszy` — osłony robi gra — albo uszy przechodzą przez kapelusz); rękawice tylko na dłoń (bez ludzkich palców); buty do kolana; przy pasie małe rzeczy z boku; zero liter, cyfr i run. Iskry, para, poświaty to efekty (zaczepy), nie geometria.
Kontrola (`kontrola`) musi być czysta jak w Pustyni: pokrycie ≥ 0 w 7 rasach, broń ≥ +0,05 studa od ciała w klipach klasy.
Świeci tylko to, co świeci na ikonie: osobna siatka `Swiec_*` (jeden kolor). Zwykłe i rzadkie — bez efektów. Epickie — mały akcent (puls). Legendy — `Efekt_*` i ewentualnie jedna część ruchoma (`ZG.ruch`), np. kołyszący się dzwon albo latarnia.

## Kto w jakim pliku (nie wchodź w cudze)
| Praca | Pliki |
|---|---|
| zbroje: legendy | `zbroje_gladkie_gory_legendy.py` — `gory_legenda_pasterz`, `gory_legenda_yeti`, `gory_legenda_burza` |
| zbroje: epiki | `zbroje_gladkie_gory_epickie.py` — `gory_epik_dzwonnik`, `gory_epik_skalnik`, `gory_epik_orzel` |
| zbroje: rzadkie | `zbroje_gladkie_gory_rzadkie.py` — `gory_rzadki_ratownik`, `gory_rzadki_wspinacz`, `gory_rzadki_zielarka` |
| zbroje: zwykłe Lv 41 | `zbroje_gladkie_gory_zwykle41.py` — `gory_zwykly_narciarz`, `gory_zwykly_deskarz`, `gory_zwykly_kakao` |
| zbroje: zwykłe Lv 43 | `zbroje_gladkie_gory_zwykle43.py` — `gory_zwykly_baca`, `gory_zwykly_jodlujacy`, `gory_zwykly_pogodynka` |
| Unique (zbroje) | `zbroje_gladkie_unique_gory.py` — `unique_kapitan`, `unique_kosmokot`, `unique_szef` |
| bronie i tarcze Wojownika | `bronie_gladkie_gory_wojownik.py` — id broni = id zestawu; tarcze: `mur_kopczykow`, `zwiniety_rog`, `lopata_lawinowa`, `krazek_sera`, `sanki_talerz` |
| łuki | `bronie_gladkie_gory_luki.py` |
| kostury | `bronie_gladkie_gory_kostury.py` |
| bronie Unique | `bronie_gladkie_unique_gory.py` (+ tarcza `ster_okretu`) |

Moduły zbroi są już zarejestrowane w `zbroje_gladkie._dolacz()` — wystarczy funkcja `zarejestruj(zg=None)` jak w `zbroje_gladkie_pustynia.py`.
**Nie zmieniaj:** `zbroje_gladkie.py`, `zbroje_gladkie_szablony.py`, `zbroje_gladkie_kaptury.py`, `zbroje_gladkie_blender.py`, `bronie_gladkie*.py` innych serii, `bronie_gladkie_blender.py`, `bronie_gladkie_unique_blender.py`. Nowe wspólne bryły trzymaj we własnym module. Jeśli wspólny plik ma błąd — opisz w raporcie.
Nazwy przedmiotów PL i EN: tabela w `B&C/Gra/Góry — plan krainy (propozycja).md` §7 (dla orła: „… Orła” / „Galewing …”); mają opisywać to, co widać na ikonie.

## Praca
- Budowa: `python -B swiat/postacie/zbroje_gladkie.py wszystko <id>`; bronie: własny `main` jak w `bronie_gladkie_pustynia.py`.
- **Przyjęty pilot (22.12.2026):** `gory_legenda_pasterz` — plansza `wynik/komplety/gory_legenda_pasterz.jpg`, kod w `zbroje_gladkie_gory_legendy.py` (gotowe bryły opisane w docstringu) i `bronie_gladkie_gory_wojownik.py`. Następne sety mają trzymać ten poziom.
- **Kot w komplecie:** `python -B swiat/postacie/kot_w_komplecie.py <id>` (ok. 10 s) — zbroja, broń i tarcza razem na kocie, chwyt taki jak w grze. Na tej planszy oceniaj całość.
- **Kontrola:** podczas strojenia `kontrola <id> --bez-klipow`, na koniec raz pełna `kontrola <id>` (ok. 4 min): pokrycie ≥ 0, spoczynek czysty, ruch ≤ 0,15, części ruchome ≤ 0,07.
- **Kolory pod światło gry (pomiar w Studio 22.12.2026):** żółty wychodzi zielonkawy (FFC93A → E2D855), a fiolet niebieski (6462BC → 6D7EDA). Złoto i żółty dawaj o ton cieplejsze (baza FFB036, cień D67C26), fiolet bardziej czerwony i jaśniejszy (6E5ABA zamiast 6462BC, najciemniejszy ton nie ciemniejszy niż 4E3A90), pomarańcz bardziej czerwony. Brązy, szarości, czerwień, błękit i biel bez zmian. Krem i kość szarzeją (F9E6C6 w cieniu → A3B7B5): dawaj baza FFD7A3, jasny FFF6E4, cień F6C48C, najciemniejszy E0A56E. Części świecących to nie dotyczy.
- **Dół klaty:** na wysokości 0,86–1,2 przekrój z wykładnikiem ok. 5; przy 3,4–3,6 z rogów wystaje pas skóry kota, a kontrola tego nie łapie.
- **Lekcje z pilota:** wysokie ozdoby barków na UpperTorso (z ok. −0,5), nie na ramieniu; hełm nie może zasłaniać barków z przodu; na klacie i pasie nie powtarzaj tej samej ozdoby.
- Patrz na plansze (`swiat/postacie/wynik/zbroje_gladkie/<id>_plansza.jpg`) oczami Karola: ikona obok modelu. Najwyżej 3 rundy poprawek na przedmiot. Każdy render czytaj raz.
- Komputer ma mało pamięci: jeden Blender naraz w twojej pracy; nie uruchamiaj Studio ani próby Play, nic nie wgrywaj.
- Nie rób commitów ani wpisów w sejfie — robi to główny agent. Nie zamykaj cudzych programów.
- Raport końcowy (krótko): ścieżki plansz, co jest gorsze od ikony i dlaczego, wyniki kontroli, trójkąty, nazwy PL/EN wszystkich przedmiotów.
