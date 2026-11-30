--!strict
-- Oferta sklepu Robux (D-202) — ATRAPY do obejrzenia okna (Paweł 30.11.2026). Nazwy, opisy i ceny są robocze;
-- co naprawdę sprzedajemy, ustala D-036 / D-086 (notatka B&C/UI/Okno sklepu Robux (propozycja).md).
-- `produkt = 0` = produkt jeszcze nie istnieje w Roblox: przycisk kupna pokazuje tylko napis handlarza.
-- Prawdziwy zakup wymaga serwera (ProcessReceipt / sprawdzanie Game Passów) — klient sam niczego nie sprzedaje.
-- Bez losowań za Robuxy (D-015).

export type Pozycja = { id: string, nazwa: string, opis: string, ikona: string, cena: number, produkt: number }
export type Sekcja = { id: string, zakladka: string, tytul: string, pozycje: { Pozycja } }

local Dane = {}

Dane.Sekcje = {
	{
		id = "Bundles", zakladka = "BUNDLES", tytul = "BUNDLES",
		pozycje = {
			{ id = "starter", nazwa = "STARTER PACK", opis = "Sword, potions, 500 Gems", ikona = "ShopIconStarter", cena = 149, produkt = 0 },
			{ id = "mega", nazwa = "MEGA PACK", opis = "Epic gear, pet egg, 2 500 Gems", ikona = "ShopIconMega", cena = 499, produkt = 0 },
		},
	},
	{
		id = "Passes", zakladka = "PASSES", tytul = "GAME PASSES",
		pozycje = {
			{ id = "vip", nazwa = "VIP", opis = "Crown, +20% Gold and EXP", ikona = "ShopIconVip", cena = 399, produkt = 0 },
			{ id = "gold2x", nazwa = "2X GOLD", opis = "Double Gold from fights", ikona = "ShopIconGold2x", cena = 249, produkt = 0 },
			{ id = "luck2x", nazwa = "2X LUCK", opis = "Double egg luck", ikona = "ShopIconLuck2x", cena = 299, produkt = 0 },
			{ id = "petbag", nazwa = "BIG PET BAG", opis = "+100 pet storage", ikona = "ShopIconPetBag", cena = 199, produkt = 0 },
		},
	},
	{
		id = "Gems", zakladka = "GEMS", tytul = "GEMS",
		pozycje = {
			{ id = "gems_s", nazwa = "HANDFUL", opis = "250 Gems", ikona = "ShopIconGemsS", cena = 49, produkt = 0 },
			{ id = "gems_m", nazwa = "SACK", opis = "1 500 Gems", ikona = "ShopIconGemsM", cena = 249, produkt = 0 },
			{ id = "gems_l", nazwa = "CHEST", opis = "8 000 Gems", ikona = "ShopIconGemsL", cena = 999, produkt = 0 },
		},
	},
} :: { Sekcja }

return Dane
