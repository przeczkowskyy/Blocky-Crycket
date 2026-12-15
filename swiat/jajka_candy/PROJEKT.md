---
status: propozycja
---
# Jajka petów w stylu Candy Sky — model i scenka wyklucia (podgląd z Blendera)

Zlecenie Pawła z 15.12.2026 (uwagi #8, #26, #27, #29, #32 z playtestu): „zrobisz jedno jajko z modelem i animacjami
oraz to, jak by wyglądało otwieranie 2x 3x, a potem po akceptacji resztę”; przebieg animacji według jego rozpiski
dziewięciu klatek, napisy „dopaminowe” oparte o to, jak działa nasza gra. **Propozycja — gra tego jeszcze nie używa.**

## Co tu jest

| Plik | Co |
|---|---|
| `tekstura_las.py` | tekstura leśnego jajka malowana skryptem według ikony 2D (`assets/processed/JajkaIkony2D/jajko_lesne.png`): korowe łuski, mech, turkusowy blask w szczelinach; maska blasku osobno |
| `scena.py` | Blender bez okna: model jajka (dół skorupy + 6 kawałków czubka, gniazdo z liści, grzybki, kryształki) i animacja wyklucia; układy `x1_common`, `x1_epic`, `x1_legendary`, `x2`, `x3` |
| `film.py` | nakładka 2D (napisy etapów, pasek 5 kliknięć, napis rzadkości, karta peta), film MP4 i plansza kadrów |
| `filmy/` | gotowe filmy i plansze do oceny |

    python -B swiat/jajka_candy/tekstura_las.py
    blender -b --factory-startup --python swiat/jajka_candy/scena.py -- x1_legendary swiat/jajka_candy/klatki/x1_legendary
    python swiat/jajka_candy/film.py x1_legendary

## Przebieg (jedno jajko; klatki przy 24 kl./s)

1. **Drży** (1–30) — lekkie drżenie, kreski ruchu, pasek `HATCHING… 1 / 5` z zachętą `TAP!`.
2. **Pęknięcia** (30–54) — szczeliny świecą mocniej, mocniejsze trzęsienie, drobiny skorupy; świat zaczyna przygasać.
3. **Mocny blask** (54–78) — promienie zza jajka, iskry, czubek zaczyna się rozchylać, w środku świecący rdzeń.
4. **Wyładowania** (78 – wybuch) — pioruny wokół skorupy; **energia zmienia barwę z turkusu na kolor rzadkości**
   (zapowiedź: `OOH! BLUE GLOW?!`, `WHOA! PURPLE GLOW?!`, `NO WAY! GOLD GLOW?!`). Im rzadszy pet, tym dłuższy etap.
5. **Wybuch** — błysk, smugi, fala po ziemi, kawałki czubka i odłamki lecą na boki, `BOOM!`, błysk całego ekranu.
6. **Kto to?** — w skorupie świecąca sylwetka peta w barwie rzadkości, `WHO IS IT?!`, kurz, pojedyncze wyładowania.
7. **Odsłona** — pet wyskakuje w kolorach, wirujące wstęgi energii, napis rzadkości i prawdziwa szansa (`1 IN 50! 2% CHANCE`).
8. **Triumf** — iskierki, `NEW PET!` i prawdziwe premie peta (`+20% STR`, `+5% FISH & XP`); od Epic słup światła i konfetti.
9. **Nowy pet** — dół skorupy się rozsypuje, pet siada na gnieździe, świat jaśnieje, karta peta; na końcu pet leci do gracza.

Przy ×2 i ×3 (premie z drzewka) jajka stoją obok siebie, etapy 1–4 idą razem, wybuchy po kolei — najrzadszy na końcu.

## Co przenosi się do gry, a co trzeba zbudować w Robloxie

- **1:1 z Blendera:** model (siatki, tekstura, maska blasku — wgranie po zgodzie Pawła) i ruch jajka, kawałków skorupy
  i peta (czasy i krzywe z `scena.py`: `stan_jaja`, `stan_peta`).
- **Do zbudowania narzędziami Robloxa według filmu:** światło, promienie, pioruny, fale, iskry, kurz, wstęgi, konfetti,
  przygaszenie świata (lokalne, tylko u gracza), napisy i karta (UI), ruch kamery.
- Pet w filmie to ikona 2D — w grze wyskakuje model 3D peta.
