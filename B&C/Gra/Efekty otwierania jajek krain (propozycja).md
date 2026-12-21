---
status: propozycja
tags: [gra, pety, jajka, efekty]
---
# Efekty otwierania jajek krain

## Opis
Polecenie Pawła (21.12.2026, czat): każde jajko krainy ma mieć własne efekty otwierania, tak jak Peak Egg Gór. Wcześniej plany jajek Lasu, Bagna, Dżungli i Pustyni nie opisywały takich efektów. Opis miał tylko [[Góry — plan krainy (propozycja)]] §5. Motywy niżej zaproponował agent Pawła według haseł z polecenia. To nie jest kanon, czeka na ocenę ([[Pytania otwarte]] #272).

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
