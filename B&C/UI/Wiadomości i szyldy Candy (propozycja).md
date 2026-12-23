---
status: propozycja
tags: [ui, wiadomości, miasteczko, candy-sky]
źródło: "polecenia Pawła 2026-12-23 (czat z Claude Code)"
---
# Wiadomości i szyldy Candy (propozycja)

## Po co
Paweł, 23.12: „sprawdzmy jeszcze ktore ekrany jakies popupy wiadomoosci nie maja ui zrobionego i je zrobmy” oraz „dodanie podpisow/banerow na domach widocznych swiecocych nad domkami danych miejsc”. Polecenia są Pawła, wygląd wymyślił agent i czeka na ocenę.

## Krótkie wiadomości
Wcześniej każdy pakiet rysował własny pasek, dymek albo szary prostokąt. Teraz jest jeden wygląd dla całej gry, moduł `src/client/CandyKomunikaty.luau`:

- **Pigułka** u góry ekranu: ikona, kolor według rodzaju, najwyżej trzy naraz (telefon: dwie). Ta sama wiadomość odświeża pigułkę, zamiast dokładać drugą.
- **Baner** na ważną chwilę: duży napis z promieniami i podpisem (klucz do bramy, Gem Lasu, otwarta droga).
- **Karta** znalezionego przedmiotu: ramka w kolorze rzadkości, dotknięcie zamyka.
- W walce i scenkach wiadomości czekają na powrót HUD.

| Rodzaj | Kolor | Kiedy |
|---|---|---|
| `info` | granatowy | zwykła wiadomość |
| `uwaga` | czerwony | czegoś nie można zrobić |
| `klodka` | niebieski | zamknięta kraina, brama, za niski poziom |
| `nagroda` | żółty | zakup, ukończony quest |
| `ryby`, `diamenty` | niebieski z ikoną | waluta |
| `pet` | zielony | pety i jajka |
| `przedmiot` | fioletowy | łup |
| `zapis` | pomarańczowy | zapis postępu |

**Podłączone:** stan gracza, potwory i pasy krain, pety, kowal, sekret Lasu, bazar, portal i mapa podróży, brama Lasu, AUTO, sklep Robux, questy, drzewko.

**Sytuacje, w których gracz dotąd nic nie widział:** ukończony quest, nieudany zakup w drzewku, zajęty potwór, odmowa podróży, odmowa bramy, inne odmowy AUTO, podziękowanie za zakup przy zamkniętym sklepie.

**Teksty:** okno kości Mistrza Gier miało kilka zdań po polsku, a kilka okien pokazywało wiadomości dla programisty. Wszystkie są teraz po angielsku i mówią graczowi, co zrobić.

## Szyldy nad domkami
`src/client/SzyldyMiastaClient.client.luau`: QUESTS, DICE, ENCHANT, FORGE, PETS, TRAVEL, FOREST, SHOP. Kolorowa pigułka z ikoną miejsca, poświata i prawdziwe światło, które barwi ścianę. Szyld rośnie trochę z odległością, więc widać go z placu, i chowa się za budynkami.

## Czego jeszcze nie ma (💡)
- Nazwa krainy przy każdym wejściu; dziś pokazuje się tylko za pierwszym razem.
- Własny ekran po śmierci albo spadnięciu z mapy.
- Tabliczki w świecie: „LOCKED”, „SWAMP — COMING SOON” i ranking serwera mają jeszcze stary wygląd.

## Powiązane
[[HUD]] · [[Okno sklepu Robux (propozycja)]] · [[Kuźnia — składnik wybiera przedmiot (D-283)]]
