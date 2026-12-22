---
status: propozycja
tags: [gra, pety, jajka, efekty]
---
# Efekty otwierania jajek krain

## Opis
Polecenie Pawła (21.12.2026, czat): każde jajko krainy ma mieć własne efekty otwierania, tak jak Peak Egg Gór. Wcześniej plany jajek Lasu, Bagna, Dżungli i Pustyni nie opisywały takich efektów. Opis miał tylko [[Góry — plan krainy (propozycja)]] §5. Motywy niżej zaproponował agent Pawła według haseł z polecenia. To nie jest kanon, czeka na ocenę ([[Pytania otwarte]] #272).

## Wersja 2 — sceny krain z brył (22.12.2026)
Polecenie Pawła (22.12, czat): „zajmij się ulepszaniem efektów otwierania jaj dla każdego biomu”. Na filmach pierwszej wersji od czwartego kliknięcia wszystkie krainy wyglądały prawie tak samo: złoty filtr, żółta kula, te same napisy i drobne cząstki. Teraz każda kraina opowiada swoją historię dużymi bryłami, a cząstki pierwszej wersji (niżej) zostają jako dodatek.

| Kraina | Pięć kliknięć | Przed wybuchem | Wybuch | Tło za petem |
|---|---|---|---|---|
| **Las** — las się budzi | pędy z latarenkami i grzyby rosną coraz wyżej wokół jajka | pędy pochylają się do jajka | „WHOOSH!”, wielkie liście | kwitnące różowe drzewo ze świecącymi owocami |
| **Bagno** — bagno połyka jajko | kałuża szlamu i coraz większe bąble | jeden wielki bąbel połyka całe jajko | „SPLASH!”, korona szlamu | lilia rozchyla płatki, przy Legendary wielki wachlarz |
| **Dżungla** — dżungla oplata jajko | pnącze wspina się po skorupie, z każdym kliknięciem nowy kwiat | kwiaty drżą, za jajkiem wielkie liście | „KA-BLOOM!”, płatki | olbrzymi kwiat jak aureola |
| **Pustynia** — piasek oddaje skarb | z piasku wyjeżdżają obeliski, na końcu brama ze słońcem | wir piasku | „KABOOM!”, brama zapada się w piasek | słońce wschodzi nad niebiesko-złotą piramidą |
| **Góry** — lawina | kryształy lodu i zaspy | zaspy puchną, kryształy pochylają się | „AVALANCHE!”, śnieżne kule toczą się na boki | ośnieżone szczyty z flagą |
| **Lodowiec** (tylko w kodzie, kraina czeka na budowę) — lód pęka | igloo z bloków, rząd po rzędzie | bloki drżą | „SHATTER!”, bryły lodu | zorza |

- **Drabina rzadkości:** Common i Uncommon mają tylko drobiazgi wokół gniazda (kwiatki, klejnoty, kryształy; w Bagnie mała lilia). Rare ma małe tło, Epic średnie, Legendary największe. Owoce, słońce, flaga i środki kwiatów świecą kolorem rzadkości.
- **Napisy:** każda kraina ma własne hasła trzech pierwszych etapów i własne słowo wybuchu. Konfetti od Epic jest w barwach krainy. Przy kliknięciu i przy wyrastaniu tła słychać dźwięk krainy (istniejące dźwięki).
- **×2 i ×3:** sceny są węższe i mniejsze, tło mają tylko Epic i Legendary (w Bagnie każdy pet dostaje małą lilię).
- **Poprawione cząstki pierwszej wersji:** motyle mają zaokrąglone skrzydła, są większe i zachowują własne kolory, smugi piasku nie są już białe, bąbelków nad jajkiem jest mniej, za to większe.
- **Złota chwila bez szarości:** od czwartego kliknięcia świat jest tylko lekko przyciemniony, za to barwy są mocniejsze (wcześniej filtr robił szarą mgłę). Łuna i promienie świecą zza tła, a nie przed nim.
- **Kadr z kartą peta:** gdy pet staje na ziemi, kwiat Dżungli zniża się za niego, a drzewo Lasu ma niskie gałęzie po bokach karty.
- **Budżet:** do ok. 100 brył naraz na jedno jajko, po scence nie zostaje nic. Bez nowych grafik do wgrania.
- **Kod:** `src/client/WyklucieSceny.luau` (sceny, hasła, konfetti, dźwięki), wołane z `WyklucieCandy.luau`. Błąd w scenie wyłącza tylko scenę, a wyklucie idzie dalej.
- **Podgląd bez Studia:** `python -B swiat/jajka_candy/podglad_scen.py arkusz las 4`; testy: `python -B swiat/jajka_candy/testy/test_scen.py`.
- **Jak cofnąć:** usunąć krainę z `KRAINY` w `WyklucieSceny.luau` — zostają same cząstki pierwszej wersji.

## Wersja 1 — cząstki (21.12.2026)
**Przebieg jest ten sam we wszystkich krainach** (wzór: śnieg Gór), a skill `animacje-i-efekty` wyznacza rytm i drabinę rzadkości:
1. Każde kliknięcie daje osyp z czubka jaja i mały obłok.
2. Od drugiego etapu na skorupie pojawia się nalot.
3. W trzecim etapie z czubka wydobywa się para, coś unosi się z gniazda, a wokół skorupy zaczyna krążyć rój.
4. Gdy jajko zdradza rzadkość, rój gęstnieje i bierze barwę rzadkości. Przed wybuchem się zacieśnia.
5. Przy wybuchu rój się rozlatuje i odzywa się dźwięk krainy.
6. Od Epic nad petem pojawia się opad w barwie rzadkości.

Bez kolczastych gwiazdek. Używamy tylko miękkich kulek światła, liści, bąbli i dymu.

| Kraina | Klik i nalot | Para i gniazdo | Rój wokół skorupy | Wybuch | Opad od Epic |
|---|---|---|---|---|---|
| **Góry** (bez zmian) | śnieg z czapy, szron | zimna para, śnieg z gniazda | zamieć płatków ze smugami | śnieg, mały dzwonek | płatki śniegu |
| **Las** — „las się budzi” | liście z czubka, świetlisty mech | świetliki wzlatują, liście z gniazda | 12 mrugających świetlików ze smugami | liście i świetliki, „czar” | świetliste kulki i zielone liście |
| **Bagno** — „bagno bulgocze” | pękające bąbelki, bąble nabrzmiewają na skorupie | mgła z czubka, mgła pełznie z gniazda | 10 półprzezroczystych bąbli wznosi się po spirali i rośnie | plusk szlamu i chmura bąbli, „plusk” | bąble wznoszą się z ziemi |
| **Dżungla** — „dżungla kwitnie” | złoty pyłek, kwiatki na skorupie | pyłek wzlatuje, liście z gniazda | 8 motyli trzepoczących skrzydłami | płatki, pyłek i liście, „brzdęk” | pyłek i zielone liście |
| **Pustynia** — „piasek i żar” | sypiący się piasek, żar na skorupie | iskry żaru, piasek z gniazda | piaskowy wir: lejek wąski u dołu | piasek i iskry, „świst” | złoty piasek |

- **Kraina** wynika z atrybutu `Biom` modelu jajka. Bez niego decyduje `JajkoId`, a jajko leśne (korowe) nie ma żadnego z nich.
- **Grafiki:** tylko wbudowane i już wgrane (liść `KuzniaSklLisc`, pierścień `KuzniaPierscien` jako bąbel), więc nic nowego nie trzeba wgrywać. Dźwięki pochodzą z arkusza efektów gry.
- **Kod:** `src/client/WyklucieCandy.luau`, sekcja „motywy krain” (`MOTYWY.las`, `.bagno`, `.dzungla`, `.pustynia`, `.gory`) i wspólne funkcje `krokMotywu`, `motywKlik`, `motywEtap`, `motywBoom`, `motywOpad`. Liczby Gór są te same co przed zmianą.
- **Jak cofnąć:** usunąć wpis krainy z `MOTYWY`. Scenka tej krainy wróci wtedy do wersji bez motywu, a reszta się nie zmieni.

## Do ustalenia
- Ocena wyglądu z filmów (Legendary i Epic każdej krainy): [[Pytania otwarte]] #272.
- Rozmiar cząstek ocenia się dopiero w Play (skill `animacje-i-efekty`), a na telefonie efekty nie były jeszcze oglądane.

## Powiązane
- [[Pety]], [[Góry — plan krainy (propozycja)]], [[Pety Bagna i Dżungli — wersja Candy Sky (propozycja)]], [[Pety Pustyni — wersja Candy Sky (propozycja)]]
- [[00 Start]]
