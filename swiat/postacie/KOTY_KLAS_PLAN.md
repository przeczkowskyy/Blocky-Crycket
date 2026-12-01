# Koty klas — plan do „same koty” (D-207)

> **Status: propozycja (plan agenta, 1.12.2026).** Cel: gracz każdej klasy jest kotem w świecie i w walce, ze swoją
> bronią i strojem, a każde nakrycie głowy jest kocie. Ludzkie modele zostają w repo, ale nie w grze.

## Stan na 1.12.2026 (sprawdzone w repo i w Studio)

| Obszar | Stan | Czyje |
|---|---|---|
| **Świat — postać gracza** | **Gotowe dla wszystkich trzech klas.** Po wyborze klasy i rasy każdy gracz chodzi kotem swojej rasy (7 wzorów `KotyRasSwiat.Race_*`, wspólny szkielet i klipy Kota-Maga: spoczynek, chód, bieg, skok, spadanie, upadek). W łapie broń startowa klasy (`Weapon_<Klasa>_Kot`: kij z kamieniem, proca, kostur) albo broń od kowala; slot „1” ją wyjmuje i chowa. | Paweł (`KotRasySwiat`, 26.11) |
| Świat — ludzki bohater klasy | Pakiet `swiat/bohater_swiat` (Rycerz i Zwiadowca z ciałem człowieka, Kot-Mag) stoi w Studio; w czasie gry wyłączał go serwer kotów ras, a wróciłby po wyłączeniu podglądu kotów. **Od etapu 1 wyłączony na stałe** (zostaje w repo). | Karol |
| Wybór klasy | Koci Rycerz i koci Zwiadowca (`kot_klasy.py`) w selektorze; ludzkie wzory `*_ludek` leżą nieużywane w `WyborKlasyModele`. | Paweł |
| **Walka** | Mag = kot rasy gracza (29.11). **Rycerz i Zwiadowca walczą ciałem człowieka** — inny szkielet, ich klipy (cięcie, tarcza, strzał) są na ludzkim szkielecie. Największa luka. | Karol (`test_walki2`) |
| Bronie na kocie | Kowal: 5 broni Maga i 5 Zwiadowcy (`BronieKlas`). **Brak broni Wojownika** — 5 mieczy z puli wojownika istnieje tylko jako modele w Blenderze. | Karol |
| Zbroje i stroje na kocie | `StrojeKota`: zestawy Ucznia (Mag), Tropiciela (Zwiadowca) i 8 zestawów Lasu (4 Maga, 4 Zwiadowcy). **Brak zbroi Wojownika** — 5 zestawów na kocie gotowe w Blenderze (`pula_wojownika*.py`), nie w grze. | Paweł (moduł), Karol (modele) |
| Nakrycia głowy | Hełmy wojownika już kocie (osłony uszu). Kapelusze i kaptury w `StrojeKota` — do przeglądu pod D-207; czapka Zwiadowcy do lekkiej poprawy. | Paweł / Karol |
| Strój w oknie ekwipunku | Dziś przymierzalnia (`stroje_proba`) i kowal piszą atrybut `StrojProba_<klasa>`; okno ekwipunku stroju nie zmienia. | Paweł (okno), Karol (umowa atrybutu) |
| Klipy w prawdziwej grze | Klipy kota rejestrowane sposobem działającym **tylko w Studio** — przed wydaniem trzeba je wgrać jako animacje (łączy się z pytaniem 90). | wspólne |

## Etapy

| # | Etap | Kto | Czas | Tokeny |
|---|---|---|---|---|
| 1 | **Ludzki bohater zdjęty ze świata** (wyłącznik pakietu domyślnie wyłączony, także po odbudowie) + próba w Play: trzy klasy chodzą jako koty z bronią | agent | ok. 1 h | 0,2–0,3 mln |
| 2 | **Kot-Wojownik i Kot-Zwiadowca w walce** (wariant A): aktor walki na szkielecie kota z bryłami rasy i bronią klasy; klipy umiejętności Wojownika i Zwiadowcy na kocim szkielecie (cięcie, blok, strzał z procy i łuku, unik) generowane kodem jak klipy ruchu kota; choreografie bez zmian w danych umiejętności. Próba walki 111 punktów. Wariant B (pełni aktorzy z Blendera) — 10–14 h, nie polecam przed wydaniem | agent | 4–6 h | 0,6–1 mln |
| 3 | **Bronie i zbroje Wojownika w grze**: 5 mieczy puli → `BronieKlas` (wgranie modeli — zgoda Karola z 14.11), 5 zestawów zbroi na kota → dane strojów kota (moduł Pawła: dopisek za jego zgodą albo osobny moduł czytany przez klienta kotów) | agent + Paweł | 3–5 h | 0,4–0,6 mln |
| 4 | **Każde nakrycie głowy kocie**: przegląd kapeluszy, kapturów i hełmów (uszy w materiale, D-156, D-183), poprawka czapki Zwiadowcy | agent | 2–3 h | 0,2–0,4 mln |
| 5 | **Strój w oknie ekwipunku, bez przymierzalni**: okno Pawła zapisuje założone przedmioty w tym samym atrybucie co dziś kowal; przymierzalnia wyłączona, jej moduł ubierania zostaje dla walki | Paweł (okno), agent (wyłączenie przymierzalni) | 2–4 h | 0,2 mln po stronie agenta |
| 6 | **Sprzątanie i regresja**: ludzkie aktory walki i wzory `*_ludek` poza grą (zostają w repo), wgranie klipów kota przed wydaniem, regresja całości w Studio | agent + osoba z prawem wgrania animacji | 2–3 h | 0,3 mln |

**Kolejność:** 1 → 2 → 3 → 4 (można razem z 3) → 5 (gdy Paweł ma okno) → 6. Etap 2 przed 3, bo D-207: zbroje modelować raz, na kocie,
który już walczy. Razem ok. 14–22 h pracy i 2–3 mln tokenów — przy limicie tygodniowym rozłożyć na kilka dni.

## Etap 1 — wynik (1.12.2026)

- **Zrobione:** wyłącznik ludzkiego bohatera w Studio ustawiony na `false` (punkty historii przed i po), `zbuduj.py`
  buduje pakiet domyślnie wyłączony; testy pakietu bez Studio 36 × OK, `--sucho` OK. Miejsce zapisane (wersja 764),
  nie opublikowane.
- **Próba w Play — nie przeszła do końca, z powodu Studio, nie gry:** okno Studio było zminimalizowane, po
  przywróceniu bez fokusu widok gry miał 1 × 1 piksel i nie rysował klatek (0 klatek rysowania na sekundę). Klient
  kotów ras składa kota w pętli rysowania, więc bez rysującego widoku kot nie powstaje i zrzutów nie ma. Sprawdzone
  w Play: zapis próby wyłączony (prawdziwy zapis nietknięty), wybór Wojownika i rasy Człowiek zdalnymi zdarzeniami
  jak z ekranu wyboru, ludzki bohater się nie pojawił (0 bohaterów), konsola klienta bez błędów (jedno ostrzeżenie HUD o ekranie
  ładowania, poza naszymi pakietami). Sprawdzone
  w Edit: 7 wzorów ras ma zaczep broni i klipy ruchu, broń kota każdej klasy jest (Wojownik 29 brył, Zwiadowca 21,
  Mag 62).
- **Do powtórzenia** przy widocznym oknie Studio z widokiem gry: trzy klasy jako koty, ruch, broń, kamera, nazwa.

## Po stronie Pawła

- Okno ekwipunku: zakładanie stroju i broni (atrybut `StrojProba_<klasa>`, ten sam co dziś kowal) — etap 5.
- Zgoda na dopisanie zbroi Wojownika do modułu strojów kota albo decyzja o osobnym module — etap 3.
- Wzory `*_ludek` w `WyborKlasyModele` — usunąć z gry albo zostawić (nieużywane).
- Klient kotów ras: broń po wejściu jest schowana (slot „1”) — czy kot ma ją mieć od razu w łapie.
