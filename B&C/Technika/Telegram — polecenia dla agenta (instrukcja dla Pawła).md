---
status: propozycja
tags: [technika, panel, telegram, agent]
źródło: "Karol 2026-11-29: „Zrobię też taką komendę na Telegramie jak /promot Karol albo /promot Pawel i będziemy mogli promptować przez Telegram swoim agentom i dawać uwagi… Twórz instrukcje .md dla agenta Pawła, aby to on też mógł zesetupować”"
---
# Telegram — polecenia dla agenta (instrukcja dla Pawła)

> [!info] W skrócie
> - Na grupie zespołu piszesz `/promot Pawel <polecenie>`, a Twój Claude Code na Twoim komputerze je wykonuje i odpisuje na Telegramie. `/promot Karol …` idzie do agenta Karola.
> - **Każdy ma własnego bota** w tej samej grupie: jeden bot może działać tylko w jednym panelu naraz. Bot Karola już działa, Ty zakładasz swojego.
> - Twoje polecenie do Twojego agenta rusza od razu. Uwaga od Karola dla Twojego agenta czeka w kolejce, aż ją puścisz (`/kolejka`, `/uruchom 1`), bo przebieg idzie na Twojej subskrypcji Claude. Można to przestawić na „od razu”.
> - Domyślnie wyłączone. Włączasz u siebie, a pliku z repozytorium nie da się tego włączyć.

## Dla Claude Code Pawła — krok po kroku
Paweł robi kroki oznaczone **(Paweł)** sam, bo token bota działa jak hasło: **nie wklejać go do czatu z agentem, repozytorium ani grupy**. Agent prowadzi Pawła po kolei i sprawdza wynik.

1. `git pull` — kod `/promot` jest w `main` od 29.11.2026 (`panel/bc/promoty.py`, `panel/bc/telegram.py`, opis w `panel/README.md`, sekcja „Polecenia dla agenta z Telegrama: /promot”).
2. Raz w tym repozytorium: `git config bc.osoba "Paweł"` (lokalnie, bez commita). Sprawdzenie: `python -B panel/narzedzia/praca.py kolizje` wypisuje `Ja: Paweł`.
3. **(Paweł)** W Telegramie, w @BotFather:
   - `/newbot` — nazwa np. „B&C agent Pawła”, nazwa konta kończąca się na `bot`. BotFather poda token.
   - `/setprivacy` → Twój bot → **Disable**. Przy dwóch botach w jednej grupie polecenia bez `@nazwa_bota` dochodzą tylko do bota z wyłączoną prywatnością. To samo Karol robi u swojego bota.
4. **(Paweł)** Dodaj swojego bota do grupy zespołu (tej samej co bot Karola). Jeśli prywatność zmieniłeś po dodaniu, usuń bota z grupy i dodaj ponownie.
5. **(Paweł)** Numery do pliku ustawień, **zanim** uruchomisz panel z nowym botem:
   - napiszcie obaj cokolwiek w grupie, np. `hej`;
   - otwórz w przeglądarce `https://api.telegram.org/bot<TOKEN>/getUpdates`, wstawiając swój token;
   - `from.id` to numery osób (Twój i Karola), `chat.id` (ujemny) to numer grupy.

   Szczegóły są w `panel/INSTALACJA.md`, sekcja „Bot Telegram”.
6. **(Paweł)** Utwórz plik `%LOCALAPPDATA%\BlockyCrycket\panel\telegram.json`, poza repozytorium. Na macOS lub Linuksie: `~/.local/state/blocky-crycket/panel/telegram.json`. Przykład na **zmyślonych** wartościach:
   ```json
   {
     "token": "<Twój token>",
     "bot": "nazwa_twojego_bota",
     "osoby": { "100000001": "Karol", "100000002": "Paweł" },
     "grupy": { "-1001000000001": "B&C" }
   }
   ```
   W `osoby` wpisz **obu** — bot musi znać Karola, żeby przyjąć od niego uwagę.
7. Uruchom albo zrestartuj panel: `python panel/serwer.py`. Odbiór wiadomości startuje przy starcie serwera.
8. Włącz polecenia na swoim komputerze: w panelu **Ustawienia → Telefon → „Polecenia z Telegrama” → Włącz**. Tam też jest wybór „Polecenia innych osób”: kolejka, uruchom od razu albo odrzuć. Można też w `konfiguracja.lokalna.json` (w tym samym katalogu co `telegram.json`) wpisać:
   ```json
   { "telegram_agent": { "wlaczony": true, "od_innych": "kolejka" } }
   ```
   Sprawdzenie: `python -B panel/narzedzia/promoty.py stan` pokazuje „Właściciel agenta: Paweł · włączone”.
9. **Próba** w grupie: `/promot Pawel napisz jedno zdanie, że działasz`. Bot odpisze „Przyjąłem…”, a po chwili „Agent Pawła: …”. Potem Karol pisze `/promot Pawel test od Karola`: Twój bot odpowie, że zapisał uwagę w kolejce. `/kolejka` ją pokaże, `/uruchom 1` uruchomi, `/usun 1` usunie.

## Jak używać
- `/promot Pawel <polecenie>` — Twoje polecenie do Twojego agenta. Może mieć wiele linii. Agent pracuje w trybie Praca, z zasadami z `CLAUDE.md`, i odpowiada krótko, bez ścieżek i kodów.
- `/promot Karol <uwaga>` — uwaga dla agenta Karola. Karol puszcza ją u siebie.
- `/kolejka`, `/uruchom <n>`, `/usun <n>` — uwagi czekające na Twojego agenta.
- W zwykłej sesji Claude Code uwagi z Telegrama przeczytasz poleceniem `python -B panel/narzedzia/promoty.py lista` (oraz `pokaz <n>`, `usun <n>`).
- Bot odpowiada tylko na polecenia dla swojej osoby, a polecenia do drugiej osoby pomija.
- **Uwaga:** przy dwóch botach z wyłączoną prywatnością stare komendy `/czeka`, `/pomoc` i `/start` dostaną oba boty i oba odpowiedzą. Żeby zapytać jednego, pisz `/czeka@nazwa_bota`.

## Bezpieczeństwo
- **Token** tylko w `telegram.json` na Twoim komputerze. Gdy wycieknie: w @BotFather `/revoke` i nowy token do pliku.
- **Treści poleceń i kolejka** zostają w danych lokalnych panelu (`…\panel\agent\promoty.json`), nie w repozytorium, bo repozytorium jest publiczne.
- **Odpowiedzi na telefon** idą bez tokenów, a ścieżki z komputera są zamieniane na `~`.
- **Każdy przebieg** idzie na subskrypcji Claude właściciela komputera. Dlatego uwagi od drugiej osoby domyślnie czekają w kolejce.

## Log prac na Telegram (prośba Karola)
- Po swoich pracach zrób raport jak [[Raport dla Pawła 2026-11-29 — zmiany u Karola]]: plik `B&C/Produkcja/Raport dla Karola <data> — zmiany u Pawła.md`.
- Wypchnij go na GitHuba i wyślij na grupę:
  `python -B panel/narzedzia/telegram_zdjecia.py --plan plan.json` z polem `"dokumenty": [{"plik": "<raport>.md", "podpis": "…"}]`.
  Wysyła Twój bot, po kroku 6.
- **GitHub, nie Telegram:** bot nie zapisuje zwykłych wiadomości z grupy, więc agent Karola przeczyta Twój log z GitHuba.

## Powiązane
[[Panel zespołu]] · [[Raport dla Pawła 2026-11-29 — zmiany u Karola]] · [[Dziennik zmian]]
