--!strict
-- Oferta sklepu Robux — ATRAPY (D-202, D-260). Nazwy, opisy, ceny i naklejki przepisane z przyjętej makiety
-- assets/makiety/candy-sky/11_okno_sklepu.jpg; co naprawdę sprzedajemy i za ile, ustala D-036 / D-086
-- (notatka B&C/UI/Okno sklepu Robux (propozycja).md) — produkty i ceny dalej są robocze.
-- `produkt = 0` = produkt jeszcze nie istnieje w Roblox: przycisk kupna pokazuje tylko napis handlarza.
-- Prawdziwy zakup wymaga serwera (ProcessReceipt / sprawdzanie Game Passów) — klient sam niczego nie sprzedaje.
-- Bez losowań za Robuxy (D-015).
-- Sekcje leżą na jednym ekranie (makieta 11): `kolor` = pigułka nagłówka sekcji (Pomaranczowa / Fioletowa / Niebieska).

export type Pozycja = { id: string, nazwa: string, opis: string, ikona: string, cena: number, produkt: number,
	naklejka: string?, atrybut: string? } -- atrybut: przepustka, która odblokowuje coś atrybutem gracza (D-291)
export type Sekcja = { id: string, tytul: string, kolor: string, pozycje: { Pozycja } }

local Dane = {}

Dane.Sekcje = {
	{
		id = "Bundles", tytul = "BUNDLES", kolor = "Pomaranczowa",
		pozycje = {
			{ id = "starter", nazwa = "STARTER PACK", opis = "Sword, potions and 500 Diamonds. One per player.",
				ikona = "ShopIconStarter", cena = 99, produkt = 0, naklejka = "ONE TIME" },
			{ id = "mega", nazwa = "MEGA PACK", opis = "Legendary egg, 5K Diamonds and a pile of gold.",
				ikona = "ShopIconMega", cena = 399, produkt = 0 },
		},
	},
	{
		id = "Passes", tytul = "GAME PASSES", kolor = "Fioletowa",
		pozycje = {
			{ id = "vip", nazwa = "VIP", opis = "VIP tag, daily gift, +10% gold.", ikona = "ShopIconVip", cena = 299, produkt = 0,
				naklejka = "POPULAR" },
			{ id = "gold2x", nazwa = "2X GOLD", opis = "Double gold from every fight.", ikona = "ShopIconGold2x", cena = 149, produkt = 0 },
			{ id = "luck2x", nazwa = "2X LUCK", opis = "Better eggs and loot.", ikona = "ShopIconLuck2x", cena = 149, produkt = 0 },
			{ id = "petbag", nazwa = "PET STORAGE", opis = "+30 pet slots.", ikona = "ShopIconPetBag", cena = 99, produkt = 0 },
		},
	},
	{
		id = "Gems", tytul = "DIAMONDS", kolor = "Niebieska",
		pozycje = {
			{ id = "gems_s", nazwa = "HANDFUL", opis = "500 Diamonds", ikona = "ShopIconGemsS", cena = 49, produkt = 0 },
			{ id = "gems_m", nazwa = "BAG", opis = "2.5K Diamonds", ikona = "ShopIconGemsM", cena = 199, produkt = 0 },
			{ id = "gems_l", nazwa = "CHEST", opis = "12K Diamonds", ikona = "ShopIconGemsL", cena = 799, produkt = 0,
				naklejka = "BEST VALUE" },
		},
	},
} :: { Sekcja }

-- D-287, agent Karola 16.12: pozycje gotowe w kodzie, ale jeszcze NIE w oknie sklepu — lista i ceny czekają na wybór
-- ludzi (D-288, pytanie 236). Po wyborze przenieść pozycję do sekcji wyżej (okno sklepu rysuje tylko Dane.Sekcje).
-- AUTO PASS: serię auto-walki bez limitu daje src/server/AutoWalka.server.luau — gdy `produkt` dostanie numer
-- Game Passa, serwer sam sprawdzi posiadanie (UserOwnsGamePassAsync) i zakup w grze; do tego czasu tylko próby.
-- Cena roboczo z wariantu (b) D-288.
-- D-291, agent Karola 16.12: auto-walka TYLKO z AUTO PASS (węzeł AUTO FIGHT w drzewku wypadł), a pomijanie walk
-- w krainach tylko z SKIP PASS. Atrybut gracza ustawia src/server/Przepustki.server.luau (pole `atrybut`).
-- Cena SKIP PASS roboczo — do wyboru listy i cen (D-288, pytanie 236).
Dane.Wkrotce = {
	{ id = "autopass", nazwa = "AUTO PASS", opis = "Auto-fight in a biome with no series limit.", ikona = "HexAutoFight",
		cena = 249, produkt = 0, atrybut = "AutoPass" },
	{ id = "skippass", nazwa = "SKIP PASS", opis = "Skip any biome fight and get the result at once.",
		ikona = "HexSkipFight", cena = 149, produkt = 0, atrybut = "SkipPass" },
} :: { Pozycja }

return Dane
