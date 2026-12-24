---
name: modele-z-ikon
description: Modele 3D przedmiotów kota (bronie, tarcze, zbroje) gładkie i wierne ikonom UI — metoda w Blenderze, chwyt sprawdzany w klipach walki, efekty legend i Unique, wdrożenie do Roblox, podział pracy między modele (Sonnet buduje, Opus sprawdza, Unique zawsze mocniejszy model) i oszczędzanie tokenów. Użyj ZAWSZE, gdy budujesz albo poprawiasz model przedmiotu, zbroi, tarczy lub broni według ikony albo arkusza, wdrażasz go do gry, ustawiasz chwyt w łapie albo planujesz taką serię dla agentów — także gdy ktoś mówi „modele z ikon”, „gładkie”, „zbroje 3D”, „przedmioty 3D”, „wedle ikon UI”.
---

# Modele 3D z ikon UI (BLOCKY & CRYCKET)

Metoda wypracowana 3.12.2026 przy 24 broniach Bagna i Dżungli, 6 legendach, 3 Unique i 10 tarczach. Wszystkie są w grze. Karol przyjął styl słowami: „te wszystkie modele są fantastyczne, good enough, lecimy dalej tym stylem”.

## Czego chcą ludzie (wymagania jakości)
- **Gładko i czysto, wiernie ikonie.** Model składany kodem z prostych brył został odrzucony dwa razy z rzędu (hełmy: „zbyt kwadratowe”, bronie: „nie są gładkie i clean”). Ikony są grube, kreskówkowe i miękkie, a model ma wyglądać tak samo.
- **Detal z ikony:** owijki, nity, zęby, pióra, słoje, kropki. Sylwetka ma być czytelna z kamery walki na telefonie.
- **Chwyt jak w dobrych grach.** Rękojeść przechodzi przez środek pięści, łuk stoi pionowo w lewej łapie z pięścią na majdanie, kostur trzymany w połowie wysokości z dołem przy stopie, tarcza siedzi na lewej łapie. Nic nie może wchodzić w ciało.
- **Na kocie** (`swiat/postacie/EKWIPUNEK.md`):
  - twarz zawsze odsłonięta;
  - uszy w hełmie albo w osłonach w kształcie uszu;
  - rękawice tylko na dłoń, buty do kolana;
  - przy pasie małe rzeczy z boku.
  - peleryna: szablon `Plaszcz` z `swiat/postacie/zbroje_gladkie_szablony.py` (fałdy, dwa segmenty z ruchem), nie płaska płyta;
  - pióra i liście: płaskie `lisc`, nie stożki (stożki wyglądają jak kolce); opaska, gogle, tiara: `obrecz`, nie pełna kopuła.
- **Iskry, dym, poświaty i płomienie z ikony to efekty, nie geometria.**

## Metoda (Blender, kodem)
Wzorzec: `swiat/postacie/bronie_gladkie.py`. Najpierw przeczytaj sekcję „JAK DODAĆ NOWĄ BROŃ” na górze, potem `bronie_gladkie_blender.py`.
- **Szablony rodzin:** `miecz()` (miecz, szabla, maczeta, szpada), `luk()`, `kostur()` (kostur, wędka, berło), proca, tarcza (`bronie_gladkie_tarcze.py`). Przy nowej sztuce ustawiasz tylko parametry i ozdoby z ikony.
- **Moduły serii:** `bronie_gladkie_bagno.py`, `_dzungla.py`, `_dzungla_mag.py`, `_legendy.py`, `_unique.py`, `_tarcze.py`, `_proce.py` (obie proce Zwiadowcy: gumka i koszyczek), `_startowe.py` (Kamień na Kijku), `_las_reszta.py` (9 broni Lasu Zwiadowcy i Wojownika; uwaga: ciało kota jest po stronie +X broni, więc szerokie części — klinga tasaka, hak, wygięcie szabli — dawaj po −X), `_las_mag.py` (5 broni Lasu Maga, części wpisane ręcznie z ikony — wzór na szybką sztukę bez analizy ikony). Wpisy trzymaj we własnym module i nie przerabiaj wspólnych funkcji. Jeśli musisz, rób to zgodnie wstecz.
- **Kształt z ikony:**
  - sylwetkę płaskich części (ostrza, łęczyska, płyty) bierz z konturu maski ikony;
  - linię środkową i grubość odczytuj wiersz po wierszu;
  - położenie ozdób bierz z plam koloru.
- **Części okrągłe** rób z profili (lathe, screw), z krzywych z grubością albo z metaballi. Nigdy z gołych prostopadłościanów.
- **Wykończenie:**
  - Bevel, Subdivision tam, gdzie forma jest miękka;
  - Shade Smooth i Weighted Normal, potem Decimate;
  - budżet 1,5–4 tys. trójkątów na część stałą;
  - proporcje grubsze niż „realistyczne”;
  - kolory jako czyste plamy w 2–3 tonach z ikony, bez szumu.
- **Plansza każdej sztuki:** ikona | przód | bok | 3/4 | kot w spoczynku | kot w ataku. Do tego jedna plansza zbiorcza serii.

## Chwyt i kontrola klatek
- Zaczepy i rodzaje chwytu są w `swiat/postacie/chwyty.py`. Rodzaje broni (ruch ataku według rodzaju, D-222) są w `kot_bronie.py`, w tabeli `RUCH`.
- Kontrolę odstępu przedmiotu od ciała licz klatka po klatce w prawdziwych klipach klasy: spoczynek, chód i atak, a przy tarczach i łukach także klipy wspólne. Klipy kotów są w `swiat/postacie/kot_walka.py`, `kot_wojownik.py`, `kot_zwiadowca.py` i `kot_mag.py`.
  - Margines co najmniej +0,05 studa, na gołym ciele i w stroju, razem z częściami krążącymi.
  - Gdy chwyt rodzajowy przenika, dobierz własne pochylenie przeszukaniem siatki pochyleń.
  - **Na końcu setu sprawdź broń i tarczę względem ZBROI:** `python -B swiat/postacie/bron_w_zbroi.py bron|tarcza <set>` (kilka sekund, bez Blendera). Z `--siatka` szuka lepszego ustawienia. Cel: najwyżej 0,12 w pojedynczych klatkach ciosu, 0 w spoczynku. Narzędzie bierze klipy, które gra naprawdę puszcza: młot i topór stoją w `idle`, miecz w `idle_miecz`, łuk w `idle_luk`.
  - Gdy żadne pochylenie nie pomaga, winna jest ozdoba zbroi: zmniejsz ją albo odsuń za plecy (szczyty Pasterza, 22.12).
  - Narzędzia mierzą klipy z Blendera, a gra bierze je z `swiat/test_walki2/dane/<aktor>.json`. Po zmianie klipu uruchom `swiat/test_walki2/aktorzy.py --tylko <aktor>`, `testy/test_aktorow.py` i `zbuduj.py --skrypty --z-danymi`; do 22.12 dwa klipy łuku różniły się od wersji z Blendera.
- **Łuk:** cięciwa nie jest w siatce. Dwa Beamy idą za prawą łapą przy naciągu (`swiat/test_walki2/zrodla/CieciwaLuku.luau`, `swiat/test_walki2/cieciwa.py`).
  - Nowy łuk to szablon `luk()` albo osobna siatka `Cieciwa` z punktami `Cieciwa_Gora`, `Cieciwa_Dol` i `Cieciwa_Srodek`.
  - Proca ma to samo z przedrostkiem `Guma_`.
    Koszyczek procy to osobna siatka `Guma_Kieszonka` w tym samym GLB (wdrożenie robi z niej MeshPart z `RuchEfektu`); plansza z gumką i koszyczkiem: `bronie_gladkie_proce.py`, plansza przed/po: komenda `przedpo`.
  - Postawa łucznika v3 jest w `kot_zwiadowca.py`.
- **Tarcza:** siedzi na łapie, pasy obejmują przedramię (Karol 18.12: „Tarcza powinna leżeć bliżej do ciała”). Chwyt w grze (przesunięcie i pochylenie w łapie, osobno dla dużych tarcz) jest w `swiat/postacie/tarcze_gra.py` (`PRZESUNIECIE`, `POCHYLENIE_W_LAPIE`, `kot_tarczy`), tarcza w świecie w `KotRasySwiatClient.dajTarcze`. Kontrola klatek walki i świata na 7 rasach: `python -B swiat/postacie/tarcze_chwyt.py kontrola --rasy --swiat`.
- **Zbroje Wojownika na kocie:** `swiat/postacie/pula_wojownika_stroje.py`, `pula_wojownika.py` oraz moduł `swiat/stroje_proba/zrodla/StrojeKotaWojownika.luau`.
  - Przenikanie ma wynosić 0 na 7 rasach.
  - Poziom detalu, który Karol przyjął: plansza `swiat/postacie/wynik/_pula_wojownika/d0312_helmy_przed_po.jpg`.

## Efekty legend i Unique
Wzór jest w `swiat/efekty_broni/README.md`. Klient to `KlientEfektowBroni.client.luau`.
- Części świecące to osobne siatki `Swiec_<nazwa>` (Neon, jeden kolor na część).
- Części krążące to `Orbita_*`; kręci nimi klient, nie szkielet.
- Zaczepy: `Efekt_Iskry`, `Efekt_Orbita`, `Efekt_Smuga0/1`, `Efekt_Luk*`.
- Atrybuty: `Rzadkosc`, `KolorEfektu`, `Efekty`. Do tego plik `<id>_efekty.json`.
- Unique nie ma tęczowej obwódki (D-344, Paweł 24.12.2026): wyróżniają go poświata, iskry i ruchome części.
- Budżet na telefon:
  - własna postać: do 40 cząsteczek/s;
  - inni gracze: połowa i bez światła;
  - niska jakość grafiki: same `Swiec_`.

## Gładkie zbroje i całe sety (od Gór, 22.12.2026)
- **Aktualne zlecenie-wzór dla agenta:** `swiat/postacie/ZLECENIE_GORY.md` (metoda, lista kontroli, lekcje z pilota). Przy nowej krainie skopiuj je i zmień listę setów.
- **Zbroja:** `python -B swiat/postacie/zbroje_gladkie.py {buduj|kontrola|plansza|ruchome|film} <set>`. W trakcie strojenia `kontrola --bez-klipow`, pełna (ok. 4 min) raz na końcu.
- **Cały kot z bronią na jednej planszy:** `python -B swiat/postacie/kot_w_komplecie.py <set>` (ok. 10 s). Na tym obrazie oceniaj set, zanim go wgrasz.
- **Głębia za darmo:** `cien_wierzcholkow.py` przyciemnia zagłębienia w kolorach wierzchołków. Włącza się przy wgrywaniu dla przedmiotów z listy `Z_CIENIEM`; nową krainę dopisz do tej listy.
- **Kraina jeszcze zamknięta:** `"otwarta": false` w `swiat/kuznia/ustawienia.json` trzyma jej przedmioty poza kuźnią, choć modele i dane są już w grze.
- **Kolory pod światło gry:** żółty wychodzi w Roblox zielonkawy, fiolet niebieski, a krem szary. Palety dawaj o ton cieplejsze; liczby są w `ZLECENIE_GORY.md`. Pierwszy set nowej krainy zawsze obejrzyj w Studio, zanim ruszy seria.
- **Podgląd w Studio bez Play:** po wstawieniu modelu tekstury dochodzą po kilku sekundach. Pierwszy zrzut bywa cały szary, zrób drugi.

## Wdrożenie do gry
1. Wgranie i wstawienie robi `swiat/postacie/bronie_klas_roblox.py` (wiele siatek, efekty, cięciwa i gumka). Numery zasobów trafiają do `bronie_klas_zasoby.json`, a akcesoria do `ReplicatedStorage/BronieKlas`. Modele wolno wgrywać bez pytania. Publikacji miejsca nie robisz.
2. Katalogi:
   - `bronie_klas_sklep.json` (krainy, legendy na szczycie puli);
   - `bronie_unique_sklep.json` (Unique: pula wspólna, w kuźni wyłączone ustawieniem Pawła);
   - `tarcze_gra.py`.
3. Przymierzalnia: `python swiat/stroje_proba/zbuduj.py --skrypty`. Kowal: `swiat/kowal_proba/dane.py`. Pilnuj limitu 200 000 znaków na skrypt danych.
4. Kuźnia: `DaneKuzni.luau` i `DaneKuzniPrzypadki.luau` (przypadki wzorcowe osobno, żeby zmieścić się w limicie znaków) generuje tylko `swiat/kuznia/dane.py` na ustawieniach Pawła. Przed generowaniem porównaj z origin/main.
5. Ikony: `swiat/postacie/bronie_efekty_ikony.py` (obróbka, wgranie, rejestr). Okna EQ, kuźni i sklepu biorą ikony z `Shared.Items` / `Shared.IkonyPrzedmiotow`. Linie do wklejenia wypisuje polecenie `bronie_efekty_ikony.py luau`.
6. Próba Play przez narzędzie próby ze znacznikiem: `swiat/test_walki2/testy/proba_broni_play.py --partia …`, `swiat/efekty_broni/testy/proba_play.py`.
   - **Studio ma włączony dostęp do zapisów graczy (DataStore).** Rób jedną sesję i nigdy nie zmieniaj zapisu gracza.
   - Gdy człowiek siedzi przy komputerze, nie wysuwaj okna Studio. Zrzuty wychodzą wtedy czarne, więc rób plansze z Blendera.

## Klaty zbroi (D-251, pilot 8.12.2026)
- Klata to **ubranie z warstw**, nie zamknięta bryła na tułowiu (stary `Kirys` dawał każdą klatę jako tę samą „beczkę” — Karol: „zła metoda”). Moduł `swiat/postacie/klaty_nowe.py`: płaty materiału z grubością na powierzchni tułowia (s wzdłuż obwodu, y, h), kontur z ikony (dekolt, rozcięcie, pachy, dół), paski, lamówki, klamry, płaskorzeźba, detale 3D; podmienia samą klatę w zestawach Pawła bez zmian w jego plikach. Przed nową klatą przeczytaj docstring („JAK DODAĆ NOWĄ KLATĘ”, „Liczby z pilota”: granice głowy i pasa, pułapki Decimate, miara ruchu).
- Komendy: `klaty_nowe.py buduj|klata|kontrola|plansza|zbiorcza <zestaw>`, wdrożenie `klaty_nowe.py wdroz plan|wgraj|wstaw <zestaw>` (podmienia tylko model klaty w `ReplicatedStorage/ZbrojeKota`). Pilot przyjęty przez Karola: plansza `swiat/postacie/wynik/klaty_nowe/_pilot_zbiorcza.jpg`.
- Koszt z pilota: jedna klata ok. 25–40 min i 150–250 tys. tokenów (jedna runda, jedna kontrola, jedna plansza).

## Podział pracy między modele i oszczędzanie tokenów
- **Najpierw jedna sztuka do akceptacji człowieka.** Dopiero potem seria. Karol chce zobaczyć pierwszą sztukę, zanim ruszy cała seria.
- **Sonnet buduje** na gotowych szablonach i przepisach, z najwyżej 2 rundami poprawek na sztukę. **Opus sprawdza** planszę zbiorczą klasy i wskazuje poprawki. Robi też nowe systemy (efekty, cięciwa) i pilota nowej metody.
- **Unique zawsze robi mocniejszy model** (Opus albo Fable), nigdy Sonnet. Słabsze sztuki poprawia się na końcu, w razie potrzeby Fablem.
- **Oszczędnie:**
  - każdy render czytaj raz;
  - porównuj na jednej planszy zbiorczej;
  - jeden film na serię;
  - krótki raport;
  - nie wznawiaj agentów z ogromnym kontekstem, tylko uruchom nowego z krótkim zadaniem.
- **Orientacyjnie (3.12):**
  - próba 3 broni na Opusie razem z budową narzędzia: ok. 1 mln tokenów i 3 h;
  - broń na szablonie: Opus 4–5 min, Sonnet ok. 8 min.
- **Do gry od razu** (Karol): to, nad czym pracujemy, wchodzi do gry bez czekania. Każdą wypchniętą sztukę pokaż człowiekowi z planszą i jednym zdaniem oceny.
- Pracę rejestruj w `panel/narzedzia/praca.py` z obszarami i `--stop-przy-kolizji`. Nie wchodź w pliki drugiej osoby.
