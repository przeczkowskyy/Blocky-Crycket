---
status: propozycja
---
# Jajka petów w stylu Candy Sky — model i scenka wyklucia (podgląd z Blendera)

Zlecenie Pawła z 15.12.2026 (uwagi #8, #26, #27, #29, #32 z playtestu): „zrobisz jedno jajko z modelem i animacjami
oraz to, jak by wyglądało otwieranie 2x 3x, a potem po akceptacji resztę”; przebieg animacji według jego rozpiski
dziewięciu klatek, napisy „dopaminowe” oparte o to, jak działa nasza gra. **Od 15.12.2026 stoi w Studio (gra niewydana) — opis niżej, „W grze”.**

Druga runda, wieczór 15.12 (Paweł: „dobra dawaj dalej rozwijajmy jajo”): jajka Bagna i Dżungli, pety 3D z gry zamiast
ikon, podskok jajka przy każdym kliknięciu, odjazd kamery przy odsłonie, krótsza scenka dla zwykłych petów.

## Co tu jest

| Plik | Co |
|---|---|
| `tekstura_las.py` | tekstura leśnego jajka według ikony 2D (`assets/processed/JajkaIkony2D/jajko_lesne.png`): korowe łuski, mech, turkusowy blask |
| `tekstury_biomow.py` | tekstury Bagna (granatowo-zielone łuski, limonkowe pęknięcia) i Dżungli (kamienne płytki ze złotą fugą, różowe pęknięcie) według ikon `jajko_bagienne.png`, `jajko_dzungli.png`; maski blasku osobno |
| `scena.py` | Blender bez okna: modele trzech jajek (dół skorupy + 6 kawałków czubka, gniazdo krainy) i animacja wyklucia; układy `<las, bagno, dzungla>_<x1_common … x1_legendary, x2, x3>` |
| `pety3d.py` | 15 petów z gry zbudowanych z tych samych danych co modele w Robloxie (`swiat/postacie/przebudowa_dane/`), z prostym ruchem głowy, skrzydeł i ogona |
| `film.py` | nakładka 2D (napisy etapów, pasek 5 kliknięć, napis rzadkości, karta peta), film MP4 i plansza kadrów |
| `filmy/` | gotowe filmy i plansze do oceny |

    python -B swiat/jajka_candy/tekstura_las.py
    python -B swiat/jajka_candy/tekstury_biomow.py
    blender -b --factory-startup --python swiat/jajka_candy/scena.py -- las_x1_legendary swiat/jajka_candy/klatki/las_x1_legendary
    python swiat/jajka_candy/film.py las_x1_legendary

## Przebieg (jedno jajko, Legendary; klatki przy 24 kl./s — zwyklejsze pety mają krótsze etapy, `TEMPO` w `scena.py`)

1. **Drży** (1–30) — lekkie drżenie, kreski ruchu, pasek `HATCHING… 1 / 5` z zachętą `TAP!`. Po każdym z 5 kliknięć jajko podskakuje, za każdym razem wyżej.
2. **Pęknięcia** (30–54) — szczeliny świecą mocniej, mocniejsze trzęsienie, drobiny skorupy; świat zaczyna przygasać.
3. **Mocny blask** (54–78) — promienie zza jajka, iskry, czubek zaczyna się rozchylać, w środku świecący rdzeń.
4. **Wyładowania** (78 – wybuch) — pioruny wokół skorupy; **energia zmienia barwę z koloru jajka
   (Las turkus, Bagno limonka, Dżungla róż) na kolor rzadkości**
   (zapowiedź: `OOH! BLUE GLOW?!`, `WHOA! PURPLE GLOW?!`, `NO WAY! GOLD GLOW?!`). Im rzadszy pet, tym dłuższy etap.
5. **Wybuch** — błysk, smugi, fala po ziemi, kawałki czubka i odłamki lecą na boki, `BOOM!`, błysk całego ekranu.
6. **Kto to?** — w skorupie świecąca sylwetka peta w barwie rzadkości, `WHO IS IT?!`, kurz, pojedyncze wyładowania.
7. **Odsłona** — pet wyskakuje w kolorach i robi pełny obrót, kamera odjeżdża, wirujące wstęgi energii, napis rzadkości i prawdziwa szansa (`1 IN 50! 2% CHANCE`).
8. **Triumf** — iskierki, `NEW PET!` i prawdziwe premie peta (`+20% STR`, `+5% FISH & XP`); od Epic słup światła i konfetti.
9. **Nowy pet** — dół skorupy się rozsypuje, pet siada na gnieździe, świat jaśnieje, karta peta; na końcu pet leci do gracza.

Przy ×2 i ×3 (premie z drzewka) jajka stoją obok siebie, etapy 1–4 idą razem, wybuchy po kolei — najrzadszy na końcu.

## Co przenosi się do gry, a co trzeba zbudować w Robloxie

- **1:1 z Blendera:** model (siatki, tekstura, maska blasku — wgranie po zgodzie Pawła) i ruch jajka, kawałków skorupy
  i peta (czasy i krzywe z `scena.py`: `stan_jaja`, `stan_peta`).
- **Do zbudowania narzędziami Robloxa według filmu:** światło, promienie, pioruny, fale, iskry, kurz, wstęgi, konfetti,
  przygaszenie świata (lokalne, tylko u gracza), napisy i karta (UI), ruch kamery.
- **W grze tempo etapów 1–4 nadaje gracz kliknięciami** — długości z filmu dotyczą odstępów, gdy klika bez przerwy.

## W grze (Studio, 15.12.2026)

- **Modele:** `eksport.py` (Blender → `modele/*.glb`) → `wdroz.py wgraj` (zasoby w `studio/zasoby.json`) → `wdroz.py wstaw`
  (`studio/ustaw.luau`): nowe jajko przejmuje miejsce, nazwę i atrybuty starego, stare trafia do `ServerStorage/JajkaPrzedCandy`.
- **Scenka:** `src/client/WyklucieCandy.luau`, wołana z `JajkoKoroweClient`, gdy model ma atrybut `Candy`.
- **Duże sceny krain (22.12.2026):** `src/client/WyklucieSceny.luau`, wołane ze scenki. Podgląd w Blenderze z tego samego kodu
  Luau: `python -B swiat/jajka_candy/podglad_scen.py arkusz las 4` (0 Common … 4 Legendary) albo `film`; testy po krainie:
  `python -B swiat/jajka_candy/testy/test_scen.py las`. Podgląd nie pokazuje cząstek, łuny ani światła mapy — barwy zatwierdzaj w Play.
- **×2 i ×3:** klony jajka i podestu z mapy tylko u klienta, wyskakują z ziemi i chowają się po scence.
- **Kolory:** napisy i karta zawsze w kolorze rzadkości (Common szary); kolor jajka tylko w światłach i iskrach.
- **Kadr:** przy wyskoku kamera się oddala, pet ląduje na ziemi przed podestem; ozdoby mapy (do 9 studów) między kamerą a jajkami znikają
  na czas scenki u kupującego.
- **Popis:** `PetyProba/Moduly/PopisWyklucia` (D-284); przy ×2 i ×3 efekty gra tylko najrzadszy pet, od Epic. Kliknięcia przyspieszają popis.
- **Jajko Gór (21.12.2026, szkic 1):** `eksport.py -- gory` (mocniejsze upraszczanie gniazda, by zmieścić się w 20 000 trójkątów
  na siatkę; spoczynek ok. 25 600), czapa śniegu to osobna siatka `Cap` — `WyklucieCandy` wozi ją z jajem i przy wybuchu
  wyrzuca w górę; wstawienie `wdroz.py wstaw --biom gory` (`studio/ustaw_gory.luau`, stanowisko szkicu Gór).
- **Próby (Play, same go włączają i wyłączają):**

      python -B swiat/jajka_candy/testy/proba_scenki.py <folder poza repo> [nazwa=jajko:pet,pet]   # filmy
      python -B swiat/jajka_candy/testy/proba_zakupu.py                                            # prawdziwe E ×1, ×2, ×3
