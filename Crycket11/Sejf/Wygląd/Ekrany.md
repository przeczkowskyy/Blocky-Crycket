---
status: propozycja
tags: [wygląd, ui]
---
# Ekrany

Układ rysuje agent, elementy wymienił Paweł.

| Ekran | Elementy | Stan |
|---|---|---|
| **Plac** | monety bez tła i przycisk plecaka po lewej, siła w lewym dolnym rogu, sloty na dole (tylko zajęte), nad nimi pasek poziomu | działa w Studio |
| **Sklep** (3) | cztery karty na stronę, przewijanie, cena, BUY / EQUIP | działa w Studio |
| **Ekwipunek** | zakładki: skille, notatniki, buty, bramki, zwierzaki; wszystko w kafelkach; w zwierzakach zakup miejsca w zagrodzie | działa w Studio |
| **Boisko** | wskaźnik szczęścia u góry, przycisk strzału, wymagana siła nad bramkarzem | działa w Studio |
| **Notatnik** | baner skilla: znaki u góry, pod nimi angielska nazwa, na końcu „1 in N” | działa w Studio |
| **Kapsuła** | rosnące „1 in N”, nazwa, wariant, wielkość, monety na sekundę | działa w Studio |

Wszystko ma działać na telefonie, klawiaturze i padzie. Sprawdzone: klawiatura, a w symulatorze dwa telefony i iPad (25.12.2026). Niesprawdzone: prawdziwy telefon i pad.

- Pasek pokazuje tylko zajęte sloty; na telefonie najwyżej sześć, reszta jest w plecaku.
- Na dole zawsze jedno zdanie, co teraz zrobić, a na placu strzałka nad celem.
- Na telefonie siła kopnięcia stoi pod monetami, plecak obok nich u góry, a Home pod plecakiem, z dala od gałki.
- „SKILL LUCK ×2” i „×1.8 FAST” (tempo z butów) stoją po prawej stronie wskaźnika szczęścia.
- Siła bramkarza to sama ikona, liczba i nazwa, przyklejone nad nim. Poza ekranem znika.
- W zwierzakach: ile jest w zagrodzie, BEST PETS i „+1 SLOT” z ceną.

## Panel admina (polecenie Pawła, 25.12.2026)
- **Otwieranie:** klawisz P albo przycisk ADMIN pod monetami, na placu i na boisku.
- **Kto go widzi:** w Studio każdy, w opublikowanej grze tylko jej właściciel. Pilnuje tego serwer (`g.proby` w `serwer/Siec.luau`).
- **Góra:** PAW COINS i KICK POWER (dodaj albo wyzeruj), ALL SKILLS, ALL BOOTS, ALL GOALS, PEN 20 SLOTS, RESET ALL.
- **Dół:** skill, bramkarz, wynik, zwierzak z wielkością i wariantem. PLAY SHOT i PLAY CAPSULE tylko pokazują animację, bez nagród. READ NOTEBOOK, GIVE SKILL i GIVE PET dają rzecz naprawdę.
- **R** powtarza ostatnią animację.
- **Kod:** `klient/Interfejs/Admin.luau` (okno), `Pokazy` w `klient/init.client.luau` (animacje), akcja `proba` w `serwer/Akcje.luau`.
