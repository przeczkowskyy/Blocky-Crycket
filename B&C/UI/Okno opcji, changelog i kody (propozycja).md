---
status: propozycja
tags: [ui, hud, opcje, changelog, kody]
zrodlo: Paweł, 2026-12-20
---
# Okno opcji, changelog i kody (propozycja)

Zamówienie Pawła z 20.12.2026: „dodać nowy przycisk… w prawym rogu przy statystykach. Przycisk opcji… dźwięki… autosell itemów po rarity, na przykład wszystko poniżej epika… nową kartę na changelogi… gracz, który wejdzie, musi ten changelog [zobaczyć] na ekranie… w okienku sklepu miejsce na kody, na przykład jakby się jakieś na Discordzie pojawiły, które będą dawać nagrody”.

**Zbudowane 20.12.2026** w Studio (tryb Edit, bez publikacji gry) po przyjęciu makiety (D-313). Co działa i czym różni się od opisu: rozdział „Jak jest zbudowane”. Liczby i nagrody są robocze.

> [!note] Zdanie agenta (D-114): zgadzam się
> - Wszystkie trzy rzeczy są tanie, a potrzebne przy każdej nowej krainie i przy marketingu. Kody to gotowy licznik skuteczności klipów (D-219).
> - **Jedna poprawka:** auto-sprzedaż domyślnie wyłączona i nigdy nie sprzedaje przedmiotu, którego gracz jeszcze nie ma w Indexie. Inaczej gracz traci nowe rzeczy, zanim je zobaczy.

## 1. Przycisk opcji w HUD
- Okrągły przycisk z zębatką w prawym górnym rogu, przy licznikach. Na telefonie w tym samym miejscu, nie mniejszy niż 44 px.
- Grafika z Higgsfield w stylu przycisków HUD (jeden arkusz razem z częściami okna). Wgranie do Roblox po „tak” Pawła.
- Czerwona kropka na przycisku, gdy jest nieprzeczytany changelog.

## 2. Okno OPTIONS — dwie zakładki
Rama jak pozostałe okna Candy Sky (`CandyRama`), części wygenerowane w Higgsfield, nie rysowane kodem.

**SETTINGS** (dźwięk i auto-sprzedaż na jednej stronie, jak na makiecie)
- Suwak **Music** i suwak **Sounds** (0–100%). Dziś głośność jest stała (`swiat/dzwiek_gra`, `DzwiekiUIClient`).
- Zapis w profilu gracza, więc ustawienia wracają po ponownym wejściu.
- Na później (nie w pierwszej wersji): mniej efektów na słabym telefonie, pomijanie scenek.

Sekcja AUTO-SELL:
- Przełącznik włącz / wyłącz. Domyślnie wyłączony.
- Wybór progu: **Sell everything below** Uncommon / Rare / Epic / Legendary.
- Dotyczy przedmiotów wykutych u kowala. Z potworów lecą tylko składniki, a duplikat biżuterii sam łączy się w +1 albo wraca jako Rybki, więc pola Items i Jewelry z makiety nie zostały zbudowane (pytanie 261 w [[Pytania otwarte]]). Sprzedaż idzie zaraz po karcie wyniku wykucia, po zwykłej cenie.
- Bezpieczniki:
  - nigdy rzeczy założone;
  - nigdy pierwszy egzemplarz przedmiotu, którego gracz nie ma w Indexie;
  - Unique nigdy;
  - nigdy przedmiot z oceną statystyki S, SS albo SSS ani z zaklęciem (dodane przy budowie).
- Po sprzedaży krótka informacja: „Auto-sold: Cactus Club +120” z ikoną Rybek.
- Składniki kuźni: poza auto-sprzedażą (robocze, D-312).

**CHANGELOG**
- Lista wpisów od najnowszego: tytuł, data, 3–6 punktów po angielsku.
- **Pokaz przy wejściu:** gdy gracz nie widział najnowszego wpisu, okno otwiera się samo na tej zakładce. Nie w trakcie poradnika, scenki ani walki — wtedy czeka.
- Wpisy leżą w jednym pliku `src/shared/Changelog.luau`. Dopisuje je agent przy każdej publikacji, na podstawie [[Dziennik zmian]]; ludzie mogą poprawić tekst.
- W profilu gracza zapisany numer ostatniego widzianego wpisu.

## 3. Kody w oknie sklepu
- W oknie [[Okno sklepu Robux (propozycja)]] różowy przycisk **CODES** na dolnej ramie. Otwiera kartę jak na makiecie: pole tekstowe i przycisk REDEEM. (Sekcja na dole listy się nie mieści: na komputerze trzy sekcje sklepu zajmują całe okno.)
- Odpowiedzi: „Code redeemed!” z listą nagród, „Invalid code”, „Already used”, „Code expired”.
- **Lista kodów tylko na serwerze** (nie trafia do gracza): kod, nagrody, data końca, opcjonalny limit użyć.
- Każdy kod raz na gracza (zapis w profilu). Najwyżej jedna próba na 2 sekundy.
- Wielkość liter bez znaczenia.
- Nagrody: Rybki, Diamenty, mikstura. Bez losowych nagród za pieniądze.
- Licznik użyć każdego kodu w telemetrii, do pomiaru klipów (D-219).
- Na start lista kodów jest pusta (D-312): budujemy sekcję i mechanizm, kody dojdą później.

## 4. Jak to zbuduję
1. Makieta: jeden arkusz Higgsfield — **gotowa 20.12.2026:** `assets/makiety/candy-sky/47_okno_opcji.jpg`. Przyjęta przez Pawła 20.12.2026 (D-313).
2. Części wycięte z arkusza, wgranie po „tak”.
3. Kod: `src/gui`, `src/client` (okno), `src/server` (ustawienia, auto-sprzedaż, kody), profil gracza.
4. Próby w Play: suwaki, auto-sprzedaż z bezpiecznikami, kody (dobry, zły, użyty, wygasły), changelog przy pierwszym i drugim wejściu, telefon.

Okno sklepu jest ostatnio zmieniane przez agenta Karola (D-306). D-275 pozwala Pawłowi je edytować; praca będzie zgłoszona w `praca.py`.

## Do ustalenia
- Rozstrzygnięte 20.12.2026: D-312 (pytanie 260), D-313 (makieta). Otwarte: pytanie 261 (biżuteria w auto-sprzedaży) i 262 (gdzie trzymać listę kodów).

## Stan implementacji
- [x] 2026-12-24 (Paweł: „źle przycięte guziki w opcjach”): guziki zakładek i AUTO-SELL w całości, sprawdzone na telefonie i komputerze
- [x] 2026-12-20: makieta (`47_okno_opcji.jpg`, Nano Banana 2.1, jeden wariant)
- [x] 2026-12-20: akceptacja makiety przez Pawła („akceptuję makiety, możesz budować w studio”, D-313)
- [x] 2026-12-20: przycisk z zębatką w HUD (prawy górny róg, czerwona kropka przy nowym wpisie)
- [x] 2026-12-20: SETTINGS — suwaki Music i Sounds z zapisem w profilu
- [x] 2026-12-20: AUTO-SELL z bezpiecznikami — dla przedmiotów z kuźni
- [x] 2026-12-20: CHANGELOG z pokazem przy wejściu
- [x] 2026-12-20: CODES w oknie sklepu (mechanizm działa, lista kodów pusta)
- [ ] Wykucie przedmiotu z włączoną auto-sprzedażą od początku do końca w oknie kuźni (sprawdzone osobno: decyzja i sprzedaż)
- [ ] Prawdziwy telefon (sprawdzone w symulatorze Galaxy A06)
- [ ] Auto-sprzedaż biżuterii — czeka na pytanie 261
- [ ] Lista kodów poza publicznym repozytorium — czeka na pytanie 262

## Jak jest zbudowane (20.12.2026)
- **Pliki:** `src/client/OknoOpcjiClient.client.luau` (przycisk i okno), `src/client/AutoSprzedaz.luau`, `src/server/Opcje.server.luau` (ustawienia, „widział”, kody), `src/shared/OpcjeDane.luau`, `src/shared/Changelog.luau`; dopiski w `src/client/SklepRobuxClient.client.luau` (CODES) i `src/client/OknoKuzniClient.client.luau` (auto-sprzedaż po karcie wyniku).
- **Grafika:** rama, zakładki, pigułki i panele to części wspólne Candy. Z makiety wycięty jeden arkusz małych ikon (zębatka, nutka, głośnik, bilet, gałka suwaka): `assets/processed/CandyOkna/OpcjeIkony.png`, narzędzie `tools/opcje_candy_czesci.py`, manifest `OpcjeIkony`.
- **Dźwięk:** dwie grupy głośności u gracza. Music steruje muzyką stref (`swiat/dzwiek_gra`), Sounds całą resztą. Nowy gracz ma 100% i 100%, czyli tak jak przed oknem.
- **Auto-sprzedaż:** ustawienie pamięta serwer, a sprzedaje okno kuźni zwykłym żądaniem sprzedaży. Wszystkie odmowy serwera kuźni zostają (założony, ostatnia broń klasy, ocena S+). Po sprzedaży napis w oknie kuźni: „AUTO-SOLD: NAZWA +N”.
- **Changelog:** nowy wpis dopisuje się na górze `src/shared/Changelog.luau` z nowym `id`. Okno otwiera się samo po wejściu, gdy HUD jest widoczny, nie trwa poradnik i nie ma innego otwartego okna. Nowy gracz (poziom 1) okna nie dostaje.
- **Kody:** jeden kod na gracza, jedna próba na 2 s, wielkość liter bez znaczenia. Nagrodę (Rybki, Diamenty) wypłaca stan gracza ze źródła „Kody” (dopisane w `swiat/stan_gracza/dane.py`). Lista kodów jest pusta; w Studio działa kod próbny PROBA.
- **Administratorzy:** zębatka staje na lewo od znaczka ADM.
- **Zapis:** profil gracza, pakiet „opcje” (`StanGracza/Sygnaly/DanePakietu`).

### Próby (20.12.2026, Play w Studio)
- Komputer: okno otworzyło się samo na liście zmian; po zamknięciu i ponownym wejściu już nie. Ustawienia wróciły z zapisu.
- Kliknięcia myszą: przełącznik ON, próg EPIC, suwak Music na 50% — serwer zapisał, głośność grupy muzyki 0,50.
- Serwer odrzucił: zły próg, nieznane pole, nieznany wpis, dodatkowe argumenty.
- Kody: „Invalid code”, „Wait a moment...” (za szybko), „Code expired”, „Code redeemed!” z +100 Rybek, drugi raz „Already used”.
- Auto-sprzedaż na przedmiotach z haczyka testowego kuźni: wyłączona — nic; nowy przedmiot — nic; Common poniżej progu — sprzedany (+16 Rybek); Epic przy progu Epic — nic; Unique — nic; Epic z oceną SS — nic.
- Telefon (symulator Galaxy A06): okno się mieści, przyciski co najmniej ok. 32 px, pole suwaka 44 px.
- Konsola bez nowych błędów.
- **21.12.2026, wykucie w oknie kuźni (mysz, Play):** pierwsza próba nic nie sprzedała — okno kuźni podaje rzadkość z wielkiej litery („Common”), a auto-sprzedaż porównywała małymi. Poprawka w `src/client/AutoSprzedaz.luau`. Druga próba: Common „Stick Wand” wykuty przy progu Legendary, po OK napis „AUTO-SOLD: STICK WAND +17”, plecak bez nowej sztuki. Bezpieczniki w formacie okna: ocena S, Legendary, Unique, nowy, z zaklęciem, założony, Rare przy progu Rare — nic; Epic przy progu Legendary — sprzedany z potwierdzeniem.

## Powiązane
- [[HUD]] · [[Okno sklepu Robux (propozycja)]] · [[Okno ekwipunku]] · [[Góry — plan krainy (propozycja)]]
- [[Rejestr decyzji]] (D-219, D-252, D-275, D-277)
