# Góry — arkusze ikon setów, biżuterii i trzech nowych Unique (21.12.2026)

Status: **propozycja**. Opis setów: `B&C/Gra/Góry — plan krainy (propozycja).md` §7.
Polecenie: Paweł 21.12.2026 — „koncepty przedmiotów ilościowo jak było wcześniej, dodając jeden unique”, a potem „zróbmy jeszcze unique dla wojownika i maga”.

Generator: Higgsfield, model `nano_banana_2_1`, 2K, jeden wariant na arkusz, 8 arkuszy po ok. 2 kredyty — razem **ok. 16 kredytów**.
Prompt jak przy Pustyni (`assets/refs/przedmioty_pustynia/CZYTAJ.md`): stały początek i koniec Glossy Ink + środek „ikony pod model kota” + opis rzędów; paleta Gór (bita śmietana, liliowa skała, hala, wrzos, czerwone dachy, wzory norweskie, brąz dzwonów).
Referencje: te same wgrane pliki co przy Pustyni (key-art i arkusz legend Bagna; biżuteria — key-art i naszyjniki).
Pełne PNG: `assets/raw/GorySety2112/` (poza gitem). JPG tutaj w pełnej rozdzielczości (pola ikon liczyć w px tych plików).

| Plik | Seed | Zadanie Higgsfield | Zawartość (kolumny: hełm, klata, rękawice, pas, buty, broń[, tarcza]) |
|---|---|---|---|
| `gory_wojownik.jpg` | 4501 | 2ee93bb3 | 3 × 7: Ski Rookie (C), Highland Herder (C), Summit Rescuer (R) — z tarczami (sanki-talerz, krążek sera, łopata lawinowa) |
| `gory_zwiadowca.jpg` | 4502 | fe05cee2 | 3 × 6: Snowboarder (C), Alpine Yodeler (C), Cliff Climber (R) |
| `gory_mag.jpg` | 4503 | a3cce953 | 3 × 6: Hot Cocoa Wizard (C), Weather Wizard (C), Alpine Herbalist (R) |
| `gory_epickie.jpg` | 4504 | cd029dfa | 7 + 6 + 6: Bellhorn Plate (z tarczą Zwinięty Róg), Cragtooth Garb, Windcairn Robes |
| `gory_legendy.jpg` | 4505 | e3bf3e1b | 7 + 6 + 6: Stone Shepherd (z tarczą Mur Kopczyków), Rimebeard Stalker, Stormcrown Oracle |
| `unique_kosmokot.jpg` | 4506 | f89b72be | 6: Cosmo Ranger / Kosmokot (Zwiadowca) — hełm, kombinezon z plecakiem odrzutowym, rękawice, pas z planetą, księżycowe buty, Łuk Półksiężyca |
| `unique_kapitan_szef.jpg` | 4508 | d40d2f72 | 7 + 6: Captain Whiskerbeard / Kapitan Kocia Bródka (Wojownik, z tarczą-sterem), Master Chef Mage / Szef Kuchni Magii (Mag, kostur-chochla) |
| `gory_bizuteria.jpg` | 4507 | 1f039ca5 | 4 naszyjniki (Szyszka, Szarotka, Sopel Yeti, Złoty Koci Dzwoneczek), 3 pierścienie (z Włóczki, Karabińczyk, Sygnet z Rogu), 4 talizmany (Otoczak, Termos, Dzwonek Stada, Kompas) |

Razem **125 ikon** (95 Gór, 19 Unique, 11 biżuterii) — tyle samo co przy Pustyni.

**Do poprawy przed modelem albo ikoną** (zasady z `swiat/postacie/EKWIPUNEK.md`):
- Zbroja Dzwonnika — hełm z osłoną nosa jak przyłbica; przy modelu twarz otwarta.
- Pogodynka — kapelusz wyszedł jak hełm z otworem na twarz; przy modelu miękki kapelusz z wiatrowskazem. Rękawica pojedyncza (Pogodynka, Deskarz) — model i tak robi parę.
- Kapitan i Szef — kapelusz i czapka kucharska wyszły z ramą jak hełm wokół twarzy; przy modelu twarz otwarta bez ramy. W rzędzie 1 buty stoją pod pasem (kolumny przesunięte) — przy wycinaniu brać po położeniu.
- Kosmokot — w bańce hełmu granatowe wnętrze wygląda jak szyba; przy modelu przód hełmu otwarty, bez szyby.
- Poświaty i iskry wokół przedmiotów (kostur z szarotką, łuk Kosmokota, płomyk na czapce Szefa, zupa w chochli, berło-piorunochron, rękawice z iskrami, Sopel Yeti, Koci Dzwoneczek) — przy wycinaniu ikon usunąć; w grze to cząsteczki.
- Kompas — litery N, E, S, W na tarczy; przy obróbce wymazać (zero tekstu w grafikach).
- Baca z Hal — zamiast kierpców wyszły futrzane buty z rzemieniami (wyglądają dobrze, nazwa do zmiany na „Futrzaki z Rzemieniami”).
- Kamienny Pasterz — kaptur bez naramienników-szczytów (jeden mały szczyt na czubku); przy modelu dodać naramienniki z klaty.

Upload do Roblox dopiero po akceptacji i wyraźnym „tak” (skill `asset`, krok 5b).

---

## Wersja 2 — komplet do akceptacji (agent Karola, 21.12.2026)
Polecenie Karola (czat, 21.12): „robimy nowy set itemów […] Robimy UI w higgfiled jak zwykle i modele w roblox po zariwerszeniu wszystkich UI”. **Modele 3D i wgranie ikon dopiero po akceptacji wszystkich ikon.** Status: propozycja.

**Do oglądania:** `v2_plansza_wojownik.jpg`, `v2_plansza_zwiadowca.jpg`, `v2_plansza_mag.jpg` (18 setów, 114 ikon; wiersz = numer setu, kolumna = litera części, np. „5B”) i `v2_legendy_na_kocie.jpg` (szkic, jak trzy legendy leżą na kocie; twarz jak z key-artu, nie z modelu w grze).

**Skład kompletu** (który przedmiot z którego arkusza): `komplet_v2.json`. Z wersji 1 zostało 47 ikon, nowych jest 67. Wersja 1 legend, epików, Pogodynki i Wspinacza jest nieaktualna.
- **Legendy od nowa** — każda ma motyw potwora: Pasterz (mur z łupka, szczyty na barkach, spirala, dzwony, latarnia), Łowca Yeti (futro, rogi, lodowe płyty), Wyrocznia (korona-szczyt na chmurze, pioruny).
- **Epiki od nowa** — baran (wełna z głazów, rogi, dzwon), świstak (lodowe zęby, łupkowe dachówki, gwizdek), **orzeł zamiast kopczyka** (pytanie #269, wariant c; robocza nazwa „Szaty Orła / Galewing Robes”).
- **Pogodynka i Wspinacz od nowa** — bez hełmu z ramą, bez ludzkich dłoni i bez liter na wiatrowskazie.
- **Pojedyncze poprawki:** kapelusz Bacy i Jodłującego, ciupaga, kask i rękawice Ratownika, rękawice Deskarza, Jodłującego i Zielarki, kostur z szarotką, pas z kakao, nakrycia i rękawice Kapitana, Szefa i Kosmokota, chochla, Łuk Półksiężyca (bez poświaty i strzały).

| Arkusz | Seed | Zadanie Higgsfield |
|---|---|---|
| `v2/legenda_pasterz.jpg` | 4601 | 69d808fe |
| `v2/legenda_yeti.jpg` | 4602 | 00793f18 |
| `v2/legenda_burza.jpg` | 4603 | 619bd4b1 |
| `v2/epik_dzwonnik.jpg` | 4604 | a30dd6f1 |
| `v2/epik_skalnik.jpg` | 4605 | 9038a4c6 |
| `v2/epik_orzel.jpg` | 4606 | 84adcfb3 |
| `v2/pogodynka.jpg` | 4607 | 0d6b6ab4 |
| `v2/wspinacz.jpg` | 4608 | 8d55f19d |
| `v2/poprawki.jpg` | 4609 | f19b09ea |
| `v2/poprawki2.jpg` | 4611 | 99ebafc5 |
| `v2/poprawki3.jpg` | 4613 | 3ec1a4a6 |
| `v2/poprawki4.jpg` | 4615 | a82e4a49 |

Arkusze `poprawki2` i `legenda_pasterz` / `epik_dzwonnik` / `epik_skalnik` mają też sztuki, których nie używamy — zawsze patrz na `komplet_v2.json`.

**Narzędzia (działają dla każdej krainy):**
- `python -B tools/arkusze_higgsfield.py assets/refs/przedmioty_gory/prompty_v2.json --tylko <id>` — generuje arkusze (prompty w pliku JSON). Wadliwą sztukę trzeba zamalować na białym w pliku wzoru, inaczej model kopiuje ją z wadą.
- `python -B tools/arkusze_wytnij.py assets/refs/przedmioty_gory/komplet_v2.json` — tnie na ikony 512 px z przezroczystym tłem (poświaty poza konturem i prześwity usuwa samo). Czyta PNG 4K z `assets/raw/GorySetyV2/` (poza gitem, komputer Karola); na innym komputerze zmień w JSON `plik` na `assets/refs/przedmioty_gory/v2/<id>.jpg`.
- `python -B tools/plansza_setow.py <komplet.json> <folder>` — plansze do akceptacji.

Koszt: 39 kredytów (12 arkuszy ikon i szkic na kocie, 4K po 3 kredyty) i dodatkowo 13,5 kredytu stracone na pierwszej próbie, w której system ucinał prompt na znaku „&” (naprawione w narzędziu).
