---
status: propozycja
tags: [technika, narzędzia, interfejs, panel]
źródło: "Karol 2026-12-01 (linki i prośba o podłączenie i zapisanie wiedzy); lista narzędzi odczytana z serwera 21st.dev 1.12.2026; skill przejrzany przed instalacją"
---
# Narzędzia do interfejsu — 21st.dev i UI UX Pro Max

> [!info] W skrócie
> Dwa narzędzia do budowy ładnych ekranów (panel, strony), dodane 1.12.2026 na prośbę Karola. **21st.dev** to katalog gotowych komponentów, motywów i szablonów (React), dostępny dla Claude'a przez połączenie MCP. **UI UX Pro Max** to skill z lokalną bazą stylów, palet, krojów pisma i zasad użyteczności. Oba są przeznaczone głównie do przebudowy panelu: [[Panel v2 — przebudowa (brief)]].

## 21st.dev
- **Co to:** społecznościowy katalog komponentów interfejsu w React + Tailwind (shadcn), motywów kolorystycznych i szablonów stron.
- **Połączenie:** serwer MCP `21st` (`https://21st.dev/api/mcp`) dodany do prywatnej konfiguracji Claude Code Karola dla tego projektu. Klucz leży tylko tam — **nie ma go w repozytorium ani w sejfie**. Narzędzia widać w nowych rozmowach Claude Code (po dodaniu trzeba zacząć nową rozmowę). Paweł dodaje u siebie własny klucz tym samym poleceniem z ustawień 21st.dev.
- **Co potrafi (odczytane z serwera 1.12):**
  - `search`, `search_picker` — wyszukiwanie komponentów, motywów i szablonów; wynik to nazwa, opis, podgląd, autor. Darmowe.
  - `get_inspiration` — wyszukanie z dopasowaniem do opisu naszego projektu (stos, kolory, ograniczenia). Darmowe.
  - `get_component` — pełny kod komponentu z przykładem użycia i poleceniem instalacji. **Płatne limitem:** w darmowym planie zużywa dzienną pulę pobrań.
  - `get_theme` — gotowy CSS motywu (zmienne kolorów dla trybu jasnego i ciemnego). Darmowe.
  - `search_logo` — logotypy marek w SVG (np. Discord, TikTok). Darmowe.
  - `get_usage` — ile pobrań zostało i czy konto ma generowanie AI.
  - Szkice AI (`get_generation`, `get_take`, `edit_take`, `get_notes`) — projekty ekranów generowane w 21st.dev, z których agent przenosi wygląd do naszego kodu.
  - **Wideo z klocków** (`video_list_blocks`, `video_create_project`, `video_apply_ops`, `video_snapshot`, `video_export`) — składanie krótkich animowanych filmów z gotowych bloków (napisy, plansze, przejścia). Do sprawdzenia w marketingu: animowane plansze i wstawki do klipów.
  - Zakładki, listy, zespoły i publikowanie własnych komponentów — na razie niepotrzebne.
- **Jak pracować:** najpierw `get_inspiration` albo `search` (darmowe), wybór 2–3 kandydatów z podglądem dla człowieka, dopiero potem `get_component` dla wybranego. Kod dopasowuje agent — nie wklejamy na ślepo.
- **Ograniczenie:** komponenty zakładają React, Tailwind i krok budowania. Dzisiejszy panel jest w czystym JavaScripcie bez budowania — przejście na React to osobna decyzja (brief panelu, punkt o technologii). Bez niej z 21st.dev bierzemy wzory wyglądu i motywy, a kod piszemy sami.

## UI UX Pro Max (skill `ui-ux-pro-max`)
- **Co to:** skill w `.claude/skills/ui-ux-pro-max/` z wyszukiwarką po lokalnej bazie: 80 stylów interfejsu, 194 palety dobrane do rodzaju produktu, 74 pary krojów pisma, 141 zasad użyteczności, ikony, typy wykresów, wskazówki dla 23 technologii. Działa lokalnie, bez sieci.
- **Jak używać:** skill włącza się sam przy pracy nad interfejsem. Wyszukiwarka: `python .claude/skills/ui-ux-pro-max/scripts/search.py "<opis produktu i słowa kluczowe>" --design-system` — zwraca propozycję całego systemu wyglądu (styl, kolory, kroje, układ, czego unikać). Są też wyszukiwania w jednej dziedzinie (`--domain`).
- **Źródło i licencja:** github.com/nextlevelbuilder/ui-ux-pro-max-skill, MIT; kopia bez testów, zapis w `.claude/skills/LICENCJE-OBCE.md`. Pozostałych sześciu skilli z tego repozytorium (banery, marka, slajdy…) nie instalowałem — do dociągnięcia w razie potrzeby.

## Zasady
- Klucze i dane kont tylko w prywatnej konfiguracji, nigdy w repozytorium.
- Ekran ma działać na telefonie i komputerze; zasady czytelności dla graczy opisuje skill `roblox-gui`, dla panelu — `ui-ux-pro-max`.
- Obcy kod z katalogu czytamy przed użyciem; licencję komponentu sprawdzamy przy pobraniu.

## Powiązane
- [[Panel v2 — przebudowa (brief)]] · [[Panel zespołu]] · [[Narzędzia]] · [[Skille Claude do Roblox]] · [[Studio marketingowe — plan]]
