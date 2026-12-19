--!strict
-- Oferta sklepu Robux — PRAWDZIWE produkty (Karol 18.12.2026, zadanie: „sklep Robux, tak aby faktycznie już można było
-- w nim kupić”; agent Karola). Wygląd okna z makiety 11 (D-260). W oknie są TYLKO rzeczy, które po zakupie naprawdę
-- działają w grze:
--   • AUTO PASS (Game Pass) — auto-walka w krainach (atrybut gracza AutoPass, src/server/AutoWalka; D-287, D-291);
--   • SKIP PASS (Game Pass) — przycisk SKIP w walkach w krainach (atrybut SkipPass, swiat/test_walki2/SerwerWalki2; D-291);
--   • trzy paczki Diamentów (Developer Products) — Diamenty (atrybut Gems) kupują tylko węzły drzewka (D-031).
-- Z atrap z makiety wypadły (bez działania w grze albo wbrew decyzjom): STARTER PACK, MEGA PACK (jajko za Robuxy —
-- D-015, D-086), VIP, 2X GOLD, 2X LUCK (płatna zmiana szans — D-283), PET STORAGE. Paczek Rybek nie ma: Rybki kupują
-- jajka, kuźnię i koło, więc Rybki za Robuxy zrobiłyby z nich płatne losowania (PolicyService) — pytanie 236.
-- Ceny (D-305, Karol 19.12: „Tak na ceny, jeżeli spełniają kryterium optymalizacji”): AUTO PASS 249, SKIP PASS 399
-- (z 299 — najmocniejszy przyspieszacz, godzina oszczędzonej gry ma kosztować tyle co przy AUTO PASS), Diamenty
-- 150 / 700 / 3 000 za 49 / 199 / 799. Okno pokazuje cenę z Roblox (GetProductInfoAsync, ceny regionalne);
-- `cena` niżej to tylko zapas, gdy Roblox nie odpowie. Cenę zmienia się w Creator Hub, nie tutaj.
--
-- `produkt` = numer w Roblox (uniwersum 10776202722): Game Pass (`rodzaj = "pass"`) albo Developer Product
-- (`rodzaj = "produkt"`). Klient tylko prosi serwer o zakup podając `id` pozycji (src/server/SklepRobux) — numer,
-- cenę i to, co gracz dostaje, bierze serwer z tego modułu. Diamenty przyznaje jedyny ProcessReceipt w grze
-- (src/server/SklepRobux.server.luau), karnety — src/server/Przepustki.server.luau (pole `atrybut`).
-- Bez losowań za Robuxy (D-015).

export type Pozycja = { id: string, nazwa: string, opis: string, ikona: string, cena: number, produkt: number,
	rodzaj: string, naklejka: string?, atrybut: string?, gemy: number? }
export type Sekcja = { id: string, tytul: string, kolor: string, pozycje: { Pozycja } }

local Dane = {}

Dane.UNIWERSUM = 10776202722

Dane.Sekcje = {
	{
		id = "Passes", tytul = "GAME PASSES", kolor = "Fioletowa",
		pozycje = {
			{ id = "autopass", nazwa = "AUTO PASS", rodzaj = "pass", produkt = 2130740975, cena = 249, atrybut = "AutoPass",
				ikona = "HexAutoFight", naklejka = "POPULAR",
				-- Karol 19.12 (zadanie: opis po D-303 — auto-walka od pierwszej walki, bez 5 własnych wygranych)
				-- (krótko: na telefonie dłuższy opis nie mieścił się w karcie nawet w 8 px)
				opis = "Tap AUTO in a biome: your cat finds monsters and fights by itself. Guardians: by hand." },
			{ id = "skippass", nazwa = "SKIP PASS", rodzaj = "pass", produkt = 2128976976, cena = 399, atrybut = "SkipPass",
				ikona = "HexSkipFight",
				opis = "SKIP button in biome fights: see the result at once instead of watching the fight. Forever." },
		},
	},
	{
		id = "Gems", tytul = "DIAMONDS", kolor = "Niebieska",
		pozycje = {
			{ id = "gems_s", nazwa = "HANDFUL", rodzaj = "produkt", produkt = 3747707587, cena = 49, gemy = 150,
				ikona = "ShopIconGemsS", opis = "150 Diamonds for your skill tree" },
			{ id = "gems_m", nazwa = "BAG", rodzaj = "produkt", produkt = 3747707591, cena = 199, gemy = 700,
				ikona = "ShopIconGemsM", opis = "700 Diamonds for your skill tree" },
			{ id = "gems_l", nazwa = "CHEST", rodzaj = "produkt", produkt = 3747707592, cena = 799, gemy = 3000,
				ikona = "ShopIconGemsL", opis = "3K Diamonds for your skill tree", naklejka = "BEST VALUE" },
		},
	},
} :: { Sekcja }

-- dawna lista pozycji „wkrótce” (D-287 / D-291) — AUTO PASS i SKIP PASS są już w oknie; zostaje pusta dla zgodności
Dane.Wkrotce = {} :: { Pozycja }

-- pozycja po `id` (klient wysyła tylko to) albo nil
function Dane.pozycja(id: any): Pozycja?
	if type(id) ~= "string" then
		return nil
	end
	for _, s in Dane.Sekcje do
		for _, p in s.pozycje do
			if p.id == id then
				return p
			end
		end
	end
	return nil
end

return Dane
