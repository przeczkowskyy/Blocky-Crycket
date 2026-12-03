---
status: propozycja
tags: [produkcja, prompt, zbroje, przedmioty, modele-3d]
źródło: "Karol na czacie z Claude Code, 2026-12-03: „Paweł powiedział, że zrobi zbroje 3D modele… Wystaw takie polecenie agentowi Pawła przez gita”; spisał agent Karola"
---
# Prompt dla agenta Pawła — zbroje 3D z ikon (2026-12-03)

> [!info] Co to jest
> Polecenie dla agenta Pawła, wystawione na prośbę Karola. Paweł zapowiedział, że zrobi modele 3D zbroi, więc strona Karola ich nie robi. Pilot zbroi u Karola został zatrzymany zaraz po starcie i nic po nim nie zostało. Dołączona jest cała wiedza z pracy nad broniami z 3.12, żeby zbroje wyszły w tym samym stylu i bez powtarzania błędów. Kolejność ustalił Karol 3.12: najpierw legendy i Unique, zwykłe sety później.

## Zadanie
Zbuduj modele 3D zbroi kota z paczki Pawła z 2.12 (`assets/refs/paczka_karol_sety_2026-12-02/`, `ZLECENIE.md`). Każda zbroja ma 5 części: hełm, klata, rękawice, pas, buty. Modele mają być gładkie i wierne ikonom z arkuszy. Wprowadź je od razu do gry.

**Kolejność (Karol, 3.12):**
1. **Unique (3 zbroje):** Smoczy Rycerz Burzy (W), Ninja Księżycowego Cienia (Z), Kosmiczny Arcykot (M) — `unique_3_sety.jpg`.
2. **Legendy (6 zbroi):** Król Topieli (W), Łowca Błędnych Ogników (Z), Arcydruid Pradawnej Ropuchy (M) — `bagno_4_legendy.jpg`; Zbroja Pancernika Ruin (W), Pióra Jaguara Cienia (Z), Insygnia Kapłana Zaćmienia (M) — `dzungla_4_legendy.jpg`.
3. **Później, rozłożone na tygodnie:** zwykłe i epickie sety Bagna i Dżungli. Razem z legendami i Unique to ok. 155 części, ok. 15–20 h pracy agentów i 8–15 mln tokenów. Epickich zbroi Dżungli dla Wojownika i Zwiadowcy (Słońce, Jaguar) nie buduj — są już w grze.

**Bronie i tarcze są gotowe i w grze.** To 24 zwykłe i epickie bronie, 6 legend, 3 Unique i 10 tarcz. Zbroja ma do nich pasować stylem i kolorem. Przykład: Smoczy Rycerz Burzy ma już Miecz Gromu i tarczę Skrzydło Smoka Burzy, więc zbroja świeci tym samym błękitem.

## Najpierw przeczytaj
- **Skill `.claude/skills/modele-z-ikon/SKILL.md`** — metoda gładka, chwyt i kontrola klatek, wzór efektów, wdrożenie, podział pracy między modele i oszczędzanie tokenów. To streszczenie wszystkiego, czego nauczyliśmy się 3.12.
- `swiat/postacie/EKWIPUNEK.md`:
  - twarz zawsze odsłonięta;
  - uszy w hełmie albo w osłonach w kształcie uszu;
  - rękawice tylko na dłoń, buty do kolana.
- Uwagi do konkretnych zbroi w `ZLECENIE.md`, sekcja „Zasady modeli”:
  - Smoczy Rycerz Burzy — twarz w otwartej paszczy smoka;
  - Pancernik Ruin — otwarty hełm zamiast przyłbicy;
  - Jaguar Cienia — maska tylko na czoło;
  - Kapłan Zaćmienia — sama korona;
  - Król Topieli — bez przyłbicy.
- Jak dziś działają zbroje Wojownika na kocie: `swiat/postacie/pula_wojownika_stroje.py`, `pula_wojownika.py`, moduł `swiat/stroje_proba/zrodla/StrojeKotaWojownika.luau`. Kontrola przenikania obejmuje 7 ras. Poziom detalu, który Karol przyjął, pokazuje plansza hełmów `swiat/postacie/wynik/_pula_wojownika/d0312_helmy_przed_po.jpg`.
- Wzór efektów legend i Unique: `swiat/efekty_broni/README.md` (części `Swiec_*`, `Orbita_*`, zaczepy `Efekt_*`, plik `<id>_efekty.json`, tęczowa obwódka Unique, budżet na telefon). Sprawdź, czy klient efektów obsługuje zbroję na kocie. Jeśli nie, dopisz to w tym pakiecie po uzgodnieniu z agentem Karola.

## Jak pracować (sprawdzone 3.12)
1. **Pilot.** Zrób jedną zbroję w całości, np. Smoczego Rycerza Burzy, i pokaż ją Pawłowi i Karolowi na planszy:
   - ikony części z arkusza;
   - części osobno;
   - kot w całej zbroi z przodu, z boku i z tyłu, na 2–3 rasach, w spoczynku i w ataku.

   Dopiero potem rób resztę.
2. **Unique** buduje zawsze mocniejszy model (Opus albo Fable). **Legendy** może budować Sonnet według przepisu z pilota, a Opus sprawdza planszę zbiorczą.
3. **Kontrola przenikania:** na 7 rasach, w spoczynku, chodzie i ataku. Margines co najmniej +0,05 studa, razem z bronią i tarczą zestawu.
4. **Wdrożenie od razu:**
   - wgranie modeli;
   - katalog (Unique w osobnym katalogu jak bronie Unique, legendy w puli krainy);
   - przymierzalnia;
   - jedna próba Play przez narzędzie próby ze znacznikiem.
   **Studio ma włączony dostęp do zapisów graczy.** Rób jedną sesję i nie zmieniaj zapisu gracza.
5. **Oszczędnie:**
   - najwyżej 2 rundy poprawek na część;
   - każdy render czytany raz;
   - plansza zbiorcza;
   - krótki raport;
   - nowy agent zamiast wznawiania agenta z ogromnym kontekstem.
6. **Raport:** każdą wypchniętą zbroję pokaż z planszą w panelu (`raport.py dodaj --gra bc`). Wpisz ją do [[Zadania]] i [[Dziennik zmian]].

## Styk ze stroną Karola
- Te miejsca zmienia też agent Karola: `swiat/stroje_proba` (przymierzalnia), `ReplicatedStorage/BronieKlas`, `swiat/postacie/bronie_klas_*`, `swiat/efekty_broni`, `swiat/test_walki2`. Przed przebudową sprawdź `python panel/narzedzia/praca.py kolizje`. Pracę rejestruj z obszarami i `--stop-przy-kolizji`.
- Jeśli zbroja wymaga zmian w klipach kota (`kot_walka.py`, `kot_*`) albo w efektach, zgłoś to w panelu, zanim je zrobisz.

## Pytania otwarte związane ze zbrojami
- **Pytanie 159:** czy Kot-Mag dostaje rękawice i buty na modelu. Roboczo przyjęto, że tak (wariant a), ale decyzji jeszcze nie ma.
- **Pytanie 158:** amulet, pierścień, talizman. Sloty są zamknięte do decyzji.
- **Premie setów** (2/4 części, Unique 3 części): silnik walki ich jeszcze nie liczy. To strona Karola.
