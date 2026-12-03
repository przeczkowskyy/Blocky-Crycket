# Efekty broni legendarnych i Unique — wzór (propozycja, 3.12.2026)

Zlecenie Pawła z 2.12.2026 (`assets/refs/paczka_karol_sety_2026-12-02/ZLECENIE.md`, sekcja „Świecenie i animacje”):
jeden powtarzalny wzór efektów w modelu, a nie efekty „na sztywno”. Wzór ustalony na pierwszej broni — **Kostur
Czarnej Dziury** (Kosmiczny Arcykot, Unique), model w `swiat/postacie/bronie_gladkie_unique.py`. Według tego samego
wzoru powstają legendy Bagna i Dżungli oraz pozostałe dwa Unique.

Status: **propozycja**. Stan 3.12.2026 (Karol: „mogą od razu wchodzić do gry”): w `ReplicatedStorage/BronieKlas`
są 3 Unique (Kostur Czarnej Dziury, Miecz Gromu, Łuk Nowiu) i 6 legend Bagna i Dżungli
(`swiat/postacie/bronie_gladkie_legendy.py`); pakiet zbudowany w Studio (Workspace/EfektyBroni). Łuki z efektami
mają cięciwę z pracy „cieciwa-luku” (dwa Beam między zaczepami `Cieciwa_*`; sztywna siatka `Cieciwa` z GLB jest przy
wstawianiu usuwana).

## 1. Co broń niesie w modelu (GLB)

Jeden plik GLB, kilka siatek. Nazwa siatki = nazwa części w Roblox:

| Siatka | Co to jest | W Roblox |
|---|---|---|
| `<id>` (np. `unique_arcykot`) | bryła główna: kształt z ikony, paleta 2–3 tonów na materiał | `Handle` (MeshPart z teksturą palety) |
| `Swiec_<nazwa>` | część świecąca, **jednego koloru** | MeshPart, `Material = Neon`, `Color` = kolor neonu |
| `Orbita_<n>` | mała część krążąca (planeta, ognik, odłamek) | MeshPart z teksturą palety, krąży wokół `Efekt_Orbita` |
| część z `"wir"` w JSON | część obracana w miejscu (galaktyka) | obraca się wokół osi `Efekt_Orbita` |

Plik `swiat/postacie/wynik/bronie_gladkie/<id>_efekty.json` uzupełnia GLB:
- `zaczepy` — `Efekt_Iskry`, `Efekt_Orbita`, `Efekt_Smuga0`, `Efekt_Smuga1`: położenie i obrót w układzie broni
  (studa, punkt chwytu = (0, 0, 0), oś broni +Y, przód +Z, obrót w kolejności Robloxa Y·X·Z). Oś Y zaczepu
  `Efekt_Orbita` to oś orbity i wiru.
- `czesci` — dla każdej części: `neon` (kolor), `puls` (siła pulsu 0–1), `migotanie`, `wir` (stopnie na sekundę),
  `orbita` (mnożnik prędkości), `promien` orbity.
- `rzadkosc`, `kolor_efektu`, `kolor_efektu2`, `efekty` (lista słów, niżej), `orbita.predkosc`, `promien_efektu`.

Iskry, dym, poświaty i kropki narysowane wokół broni na arkuszu to **efekty, nie geometria**. Budżet trójkątów:
część stała (bryła i części `Swiec_`) 1,5–4 tys.; części krążące osobno, po kilkaset trójkątów.

## 2. Jak to trafia do akcesorium w Roblox (krok `wstaw` przy wdrożeniu)

Gra (przymierzalnia `Ubieranie.luau`, walka `Aktorzy.luau`, świat `KotRasySwiatClient`) **klonuje sam `Handle`**
akcesorium z `ReplicatedStorage/BronieKlas`. Dlatego wszystko, czego potrzebują efekty, siedzi **w `Handle`**:

1. Import GLB daje Model z kilkoma MeshPart w położeniach z Blendera. Bryła główna zostaje jako `Handle`. Pozostałe
   części idą do `Handle` jako dzieci: bez kolizji, `Massless`, `CanTouch` i `CanQuery` wyłączone.
2. Każda część dostaje **`Weld` o nazwie `RuchEfektu` w sobie samej** (`Part0 = Handle`, `Part1 = część`, `C0` =
   położenie po imporcie). Spaw leży w części, a nie bezpośrednio w `Handle`, bo `Aktorzy.luau` przy klonowaniu
   usuwa spawy, które są dziećmi uchwytu.
3. `Swiec_*`: `Material = Neon`, `Color` = `neon` z JSON, atrybuty `Puls` i `Migotanie`. Części krążące mają
   atrybut `Orbita` (mnożnik; przy `kepler: true` jest to (r_min / r)^1,5). Części z wirem mają atrybut `Wir`.
4. Zaczepy `Efekt_*` to `Attachment` w `Handle`. Przeliczenie z JSON jest takie samo jak dla zaczepu chwytu
   (`bronie_klas_roblox.uchwyt`): odjęty środek skrzynki siatki i obrót importu. Przy imporcie z obrotem Y180 dane
   przechodzą na pozycję (−x, y, −z) i kąty (−rx, ry, −rz).
5. Na `Handle` trafiają atrybuty: `Rzadkosc`, `KolorEfektu` (Color3), `KolorEfektu2` (Color3), `Efekty`,
   `OrbitaPredkosc`, `PromienEfektu`, a także tag **`EfektyBroni`** (CollectionService). Atrybuty i tag kopiują się
   razem z klonem. Te same atrybuty dostaje też `Accessory` (dla okien UI).
6. Robi to `swiat/postacie/bronie_klas_roblox.py` (od 3.12.2026): bronie z `bronie_gladkie_unique.bronie_do_gry()`
   mają bryłę główną wybieraną po nazwie (`POMIAR`), resztę siatek, spawy, Neon, zaczepy i atrybuty składa `USTAW`
   (dane z `efekty_uchwytu()`). Obrót importera (Y180) jest mierzony na broniach asymetrycznych; gdy wgrywana jest
   sama prawie symetryczna broń, narzędzie bierze obrót z poprzedniego pomiaru i sprawdza, że pasuje.

## 2a. Jak dodać kolejną broń z efektami (legendy, pozostałe Unique) — bez zmian w narzędziach

1. Model: GLB `swiat/postacie/wynik/bronie_gladkie/<id>.glb` z siatkami nazwanymi jak w tabeli z punktu 1 (bryła
   główna = `<id>`), np. moduł z funkcją jak `arcykot()` / `smok()` / `ninja()` i Blender
   `bronie_gladkie_unique_blender.py` (pole `"siatka"` w części, `"siatki": {nazwa: {budzet, neon}}`).
2. Dane: `wynik/bronie_gladkie/<id>_efekty.json` w formacie z punktu 1 plus sekcja **`gra`** (legendy jej nie mają
   — moduł legend przebudowuje swoje pliki — więc ich dane gry są w `bronie_gladkie_unique.GRA_LEGEND`, a chwyt
   kota z `legendy_wdrozenie.json`): `w_grze` (true, gdy
   broń ma iść do gry), `klasa`, `chwyt` (miecz / drzewce / luk …), `rodzaj`, `poziom`, `cena`, `baza`, `krok`,
   `pula`, `kraina` (Unique: null), `glowna` (nazwa bryły głównej), `kot` (korekta chwytu kota: zaczep, pos, rot —
   z `bronie_gladkie.korekta()`), opcjonalnie `ikona_roblox`.
3. Wdrożenie (te same polecenia dla każdej broni):

        python -B swiat/postacie/bronie_klas_roblox.py wgraj --tylko <id>
        python -B swiat/postacie/bronie_klas_roblox.py wstaw --tylko <id>
        python -B swiat/postacie/bronie_klas_sklep.py            # katalog bronie_unique_sklep.json
        python -B swiat/stroje_proba/dane.py                      # przymierzalnia (stopień „pula”)
        python -B swiat/stroje_proba/zbuduj.py --skrypty
        python -B swiat/efekty_broni/testy/proba_play.py --bronie <id,id,…> --walki <id,…>

   Unique (`kraina: null`) idą do `bronie_unique_sklep.json`, który czyta tylko przymierzalnia — kowal i kuźnia go
   nie czytają (Unique nie są sprzedawane, w kuźni `szanse.unique.aktywne = false`). Legendy (z krainą) idą do
   zwykłego `bronie_klas_sklep.json` jako `legendary` na szczycie puli krainy (Bagno Lv 20, Dżungla Lv 30, wyżej niż
   epickie) — stąd kowal (`swiat/kowal_proba/dane.py`) i pula kuźni (`swiat/kuznia/dane.py` → `DaneKuzni.luau`;
   kuźnię w Studio przebudowuje Paweł).
4. Cięciwa łuku jako osobny obiekt (Łuk Nowiu): siatka `Cieciwa` (prosta, w spoczynku), zaczepy `Cieciwa_Gora`,
   `Cieciwa_Dol`, `Cieciwa_Srodek` w `zaczepy` i sekcja `cieciwa` (końce, środek, promień) — w grze zastąpią ją dwa
   odcinki z środkiem odciąganym łapą (praca „cieciwa-luku”).

**Podgląd w Play bez kowala:** Unique nie ma w katalogu kowala, więc serwer kowala zdejmuje ją ze stroju przy każdej
zmianie atrybutu. Do obejrzenia efektów w świecie i walce: klasa postaci zgodna z bronią, potem w konsoli KLIENTA
(Studio, Play) `game.Players.LocalPlayer:SetAttribute("StrojProba_mag", "unique_arcykot")` — atrybut zostaje
u klienta, a świat (KotRasySwiatClient) i walka (Ubieranie) czytają go u klienta.

## 3. Klient efektów — `zrodla/KlientEfektowBroni.client.luau`

Workspace/EfektyBroni zawiera skrypt `KlientEfektowBroni` (Script, `RunContext = Client`). Skrypt szuka uchwytów
z tagiem `EfektyBroni` w Workspace (także w `WorldModel` podglądów) i tworzy efekty **lokalnie**. Nic nie idzie
przez sieć.

| Słowo w `Efekty` | Moment | Co robi klient |
|---|---|---|
| `puls` (części `Swiec_`) | zawsze | kolor neonu pulsuje (rozjaśnienie i ściemnienie); `Migotanie` daje szybsze migotanie gwiazd |
| `orbita`, `wir` | spoczynek | obraca `C0` spawów `RuchEfektu` wokół osi Y `Efekt_Orbita` |
| `aura` | spoczynek | iskry wokół `Efekt_Iskry` (10 cząsteczek/s) |
| `wciaganie` | spoczynek | niewidoczny dysk w płaszczyźnie zaczepu: drobinki światła płyną do środka (14/s) |
| `pyl` | ruch i zamach | gwiezdny pył z `Efekt_Smuga1`: 6/s, gdy postać idzie; 16/s przy zamachu |
| `smuga` | atak | `Trail` między `Efekt_Smuga0` a `Efekt_Smuga1`, włączany przy zamachu |
| `krytyk` | krytyk | wybuch 24 cząsteczek z `Efekt_Orbita` |
| `swiatlo` | zawsze | `PointLight` bez cienia, tylko na własnej broni |
| `pryzmat` | zawsze (Unique) | tęczowa obwódka `Highlight` (D-195) o barwie krążącej po tęczy |
| `luki` | zawsze | migające łuki elektryczne (`Beam`) między parami zaczepów `Efekt_Luk0–1`, `Efekt_Luk2–3`… (Miecz Gromu) |
| `opad` | spoczynek | aura opada w dół (srebrny pył księżyca — Łuk Nowiu) |

Broń schowana (`Transparency` 1 — w świecie `BronWyjeta = false`) albo ukryta z postacią: efekty gasną. Czyja broń,
klient sprawdza co 0,5 s (atrybut `WlascicielId` bywa ustawiany po wstawieniu modelu).

Zamach klient wykrywa sam: czubek (`Efekt_Smuga1`) porusza się względem postaci szybciej niż `ProgZamachu`
(6 studów/s). Gra może też dać sygnał wprost, zwiększając licznik atrybutu uchwytu:
- `EfektAtak` włącza smugę na 0,35 s,
- `EfektKrytyk` wywołuje wybuch.

**Czyja broń:** pełna wersja trafia na broń w postaci lokalnego gracza, w `ViewportFrame` (podgląd w UI) albo
w modelu z atrybutem `WlascicielId` równym `UserId` gracza. Każda inna broń dostaje wersję uproszczoną.

## 4. Budżet na telefon

- Własna broń w spoczynku: aura 10 i wciąganie 14, razem **24 cząsteczki/s**. Gdy postać idzie, dochodzi pył 6/s
  (razem 30). Przy zamachu pył rośnie do 16/s, a smuga to `Trail` bez cząsteczek (razem **do 40/s**). Wybuch
  krytyka to jednorazowe 24 cząsteczki.
- Broń innych graczy: **połowa cząsteczek, bez `PointLight`**. Obwódka `Highlight` świeci tylko na własnej broni
  i na najwyżej 4 najbliższych kamerze (`MaksObwodekInnych`). Roblox pozwala na 31 obiektów `Highlight` naraz.
- Bez dynamicznego cienia (`PointLight.Shadows = false`, dysk efektu `CastShadow = false`).
- **Niska jakość grafiki (poziom 1–3):** zostają same części `Swiec_` (Neon i puls koloru). Klient wyłącza
  cząsteczki, smugę, światło, obwódkę i ruch planet; planety stoją na swoich miejscach.
- Broń dalej niż 120 studów od kamery (`Zasieg`): cząsteczki i ruch stoją, puls zostaje.

## 5. Styk z walką, światem i przymierzalnią (podpięty 3.12.2026)

- Walka (`swiat/test_walki2/zrodla/OdtwarzaczWalki2.luau`, dwa małe wstawki): aktor gracza dostaje
  `WlascicielId` (pełne efekty), a przy trafieniu krytycznym licznik `EfektKrytyk` na uchwycie broni napastnika
  (wybuch). Smugę zamachu klient wykrywa sam z ruchu czubka. `Aktorzy.luau` i `Choreografie.luau` nie są ruszane
  (klonowany `Handle` niesie tag, atrybuty, części i zaczepy).
- Świat (`src/client/KotRasySwiatClient.client.luau`, plik dozwolony): kot gracza ma `WlascicielId`, a części
  efektu ze spawem `RuchEfektu` nie dostają drugiego spawu do łapy (inaczej planety by stały).
- **Pełna mana (finał)**, np. meteor Arcykota, to klip kota z efektem walki w `Efekty3D.luau`. Jest to osobna praca,
  poza tym wzorem.
- Przymierzalnia (`Ubieranie.luau`) klonuje `Handle` razem z dziećmi, więc efekty działają bez zmian.
  W `ViewportFrame` bez `WorldModel` spawy się nie liczą, a `Highlight` się nie rysuje (ograniczenie Robloxa).

## 6. Legendy i Unique — słowa efektów (plan według tabel ZLECENIE)

| Broń | Swiec_ | Krążące / wir | Efekty |
|---|---|---|---|
| Kostur Czarnej Dziury (Arcykot, U) ✔ | Ramiona (fiolet), Pierscien (złoto), Gwiazdy | 3 planety; wir galaktyki | aura, wciaganie, orbita, wir, puls, smuga, pyl, krytyk, pryzmat, swiatlo |
| Miecz Gromu (Smoczy Rycerz Burzy, U) — model ✔ | Krysztal, Piorun (błękit) | — | aura, luki, puls, smuga, krytyk, pryzmat, swiatlo |
| Łuk Nowiu (Ninja Księżycowego Cienia, U) — model ✔ | Sierpy, Grzbiet (srebro); osobna `Cieciwa` | — | aura, opad, puls, smuga, krytyk, pryzmat, swiatlo |
| Szabla Króla Topieli (L) ✔ | Perly, Woda (turkus) | — | aura, puls, smuga, krytyk |
| Łuk Łowcy Błędnych Ogników (L) ✔ | — | 3 ogniki (Neon, puls) | orbita, smuga, aura |
| Kostur Pradawnej Ropuchy (Arcydruid, L) ✔ | Kula (zieleń) | 3 świetliki | orbita, puls, aura |
| Kamienny Młot Pancernika Ruin (L) ✔ | Runy (cyjan) | — | puls, krytyk |
| Łuk Jaguara Cienia (L) ✔ | Cetki (złoto) | — | puls, smuga, krytyk |
| Berło Zaćmienia (Kapłan Zaćmienia, L) ✔ | Korona | — | aura, puls, krytyk |

## 7. Budowa

    python -B swiat/efekty_broni/zbuduj.py --sucho      # kontrola Luau i plan, bez Studio
    python -B swiat/efekty_broni/zbuduj.py              # Workspace/EfektyBroni (Studio, tryb Edit)
    python -B swiat/efekty_broni/zbuduj.py --publikacja # wersja do wydania

Pakiet jest wpisany w `tools/publikacja_bc.json`, haczyk testowy to `Sygnaly/SterowanieKlienta`.

Model i film efektów:

    python -B swiat/postacie/bronie_gladkie_unique.py wszystko   # GLB, kontrola chwytu (z obiegiem planet), plansza
    python -B swiat/postacie/bronie_gladkie_unique.py film       # film z bloomem (MP4)
