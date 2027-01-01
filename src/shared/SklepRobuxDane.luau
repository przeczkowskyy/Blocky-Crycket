--!strict
-- Oferta sklepu Robux — PRAWDZIWE produkty (Karol 18.12.2026, zadanie: „sklep Robux, tak aby faktycznie już można było
-- w nim kupić”; agent Karola). Wygląd okna z makiety 11 (D-260). W oknie są TYLKO rzeczy, które po zakupie naprawdę
-- działają w grze:
--   • AUTO PASS (Game Pass) — auto-walka w krainach (atrybut gracza AutoPass, src/server/AutoWalka; D-287, D-291);
--   • SKIP PASS (Game Pass) — przycisk SKIP w walkach w krainach (atrybut SkipPass, swiat/test_walki2/SerwerWalki2; D-291);
--   • trzy paczki Diamentów (Developer Products) — Diamenty (atrybut Gems) kupują tylko węzły drzewka (D-031).
-- Z atrap z makiety wypadły (bez działania w grze albo wbrew decyzjom): MEGA PACK (jajko za Robuxy — D-015, D-086),
-- 2X GOLD, 2X LUCK (płatna zmiana szans — D-283), PET STORAGE (STARTER PACK i VIP wróciły 19.12 jako prawdziwe
-- produkty — niżej, D-306). Paczek Rybek nie ma: Rybki kupują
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
-- Jedyne losowanie za Robuxy to jajko premium (Dane.Jajko, D-332); reszta oferty bez losowań (D-015).
--
-- Karol 19.12 (zadanie: D-306 — nowe produkty za Robuxy: „czasowe boosty tak, bez BIG BAG, mniej produktów”; D-307:
-- bez 2× Rybek): doszły
--   • STARTER PACK (Game Pass, 99, raz na konto) — broń Rare klasy gracza z każdą statystyką na B (kuźnia,
--     Workspace/Kuznia/Sygnaly/Sklep) + 150 Diamentów; przyznaje src/server/SklepRobux (flaga w pakiecie profilu);
--   • VIP (Game Pass, 249) — premia EXP z walk, 6. miejsce w zagrodzie petów, Diamenty raz na dzień UTC, napis [VIP]
--     przy nazwie (liczby niżej: Dane.VIP, Dane.PREMIE_XP);
--   • 2X EXP (Game Pass, 499) — EXP z walk ×2 na zawsze;
--   • 2X EXP 30 MIN (Developer Product, 79, do kupowania wiele razy) — +100% EXP z walk przez 30 minut GRY (czas
--     liczy się tylko w grze; reszta w profilu), każdy zakup dokłada 30 minut.
-- Premie EXP się dodają (ułamki doświadczenia z walki): 2X EXP +100%, boost +100%, VIP +20% → razem ×3,2
-- (Dane.PREMIE_XP; liczy src/server/SklepRobux → atrybut PremiaXPSklep, dolicza swiat/stan_gracza przy łupie).
-- Diamenty ze STARTER PACK i VIP tylko graczom, którym wolno je dać (PolicyService — jak paczki Diamentów); inni
-- dostają resztę, a karta pokazuje `opisBezDiamentow`.

--
-- Paweł 26.12.2026 (D-353: „usunąć 2x exp na czas z passów”, „ulepszenie VIP passa”, „zakładka potions”; potem wariant A
-- bez 2X Rybek, „usuń mikstury 30 min, dodaj miksturę na diamenty 15 min oraz 10% stat buff 15 min”):
--   • sekcja POTIONS: mikstury na 15 minut gry (Developer Products, do kupowania wiele razy): 2X EXP, +3 Diamenty za
--     każdą wygraną walkę i +10% do sześciu statystyk;
--   • VIP mocniejszy: +20% EXP, 50 Diamentów dziennie i codziennie darmowe 15 minut 2X EXP;
--   • 2X EXP 30 MIN wycofane z okna; paragon kupionego wcześniej dalej działa (Dane.WYCOFANE).
-- `losowanie = true`: Diamentów (także z mikstury) nie sprzedajemy graczom, którym PolicyService zabrania płatnych
-- losowań — te same zasady co paczki DIAMONDS; okno takiej pozycji nie pokazuje.
-- produkt = 0 → pozycji nie ma jeszcze w Roblox i okno jej nie pokazuje.

export type Pozycja = { id: string, nazwa: string, opis: string, ikona: string, cena: number, produkt: number,
	rodzaj: string, naklejka: string?, atrybut: string?, gemy: number?, boostS: number?, boost: string?, losowanie: boolean?,
	opisBezDiamentow: string?, jajek: number? }
export type Zestaw = Pozycja & { klasa: string, baner: string, banerPrawa: string, przedmioty: { string },
	oceny: string, silnyDo: number?, poziom: number, rozrzut: number }
export type Sekcja = { id: string, tytul: string, kolor: string, pozycje: { Pozycja } }

local Dane = {}

Dane.UNIWERSUM = 10776202722

-- Karol 19.12 (zadanie: D-306): korzyści nowych produktów (czyta serwer src/server/SklepRobux)
Dane.STARTER = { gemy = 150, rzadkosc = "rare", ocena = "B" } -- broń daje kuźnia (Sygnaly/Sklep "starter")
Dane.VIP = { gemyDziennie = 50, miejscZagrody = 1, boostDziennieS = 900 } -- dzień = dzień UTC (os.time() // 86400)
Dane.PREMIE_XP = { Exp2x = 1, Vip = 0.2, boost = 1 } -- ułamki EXP z walki; atrybut gracza / boost czasowy
-- D-353: rodzaje mikstur (pole `boost` pozycji): atrybut gracza z końcem działania w czasie serwera
-- (workspace:GetServerTimeNow()), `pole` = reszta sekund w pakiecie profilu, `napis` = plakietka w HUD
Dane.BOOSTY = {
	xp = { atrybut = "BoostXPDo", pole = "b", napis = "2X EXP", ikona = "ShopIconPotionExp", kolor = "A65BF0" },
	gemy = { atrybut = "BoostGemyDo", pole = "bg", napis = "2X DIAMONDS", ikona = "ShopIconPotionGems", kolor = "F0569E", mnoznik = 2 },
	staty = { atrybut = "BoostStatyDo", pole = "bs", napis = "+10% STATS", ikona = "ShopIconPotionStats", kolor = "F07A2E", procent = 0.1 },
}
Dane.BOOSTY_KOLEJNOSC = { "xp", "gemy", "staty" }
-- produkty, których już nie sprzedajemy, a paragon mógł jeszcze nie dojść (kupione tuż przed zmianą sklepu)
Dane.WYCOFANE = {
	{ id = "exp30", nazwa = "2X EXP 30 MIN", rodzaj = "produkt", produkt = 3748111936, cena = 79, boostS = 1800, boost = "xp" },
}

Dane.Sekcje = {
	{
		id = "Bundles", tytul = "BUNDLES", kolor = "Pomaranczowa",
		pozycje = {
			{ id = "starter", nazwa = "STARTER PACK", rodzaj = "pass", produkt = 2132109692, cena = 89, atrybut = "StarterPack",
				ikona = "ShopIconStarter", naklejka = "ONE TIME",
				opis = "Rare weapon for your class, all stats grade B, + 150 Diamonds. Once per account.",
				opisBezDiamentow = "Rare weapon for your class, all stats grade B. Once per account." },
		},
	},
	{
		id = "Passes", tytul = "GAME PASSES", kolor = "Fioletowa",
		pozycje = {
			{ id = "vip", nazwa = "VIP", rodzaj = "pass", produkt = 2129033695, cena = 229, atrybut = "Vip",
				ikona = "ShopIconVip",
				opis = "+20% EXP, 6th pet pen slot, VIP tag. Every day: 50 Diamonds and 15 min of 2X EXP.",
				opisBezDiamentow = "+20% EXP, 6th pet pen slot, VIP tag. Every day: 15 min of 2X EXP." },
			{ id = "exp2x", nazwa = "2X EXP", rodzaj = "pass", produkt = 2129925709, cena = 449, atrybut = "Exp2x",
				ikona = "ShopIconExp2x",
				opis = "Double EXP from every fight, forever. Adds up with VIP and potions." },
			{ id = "autopass", nazwa = "AUTO PASS", rodzaj = "pass", produkt = 2130740975, cena = 229, atrybut = "AutoPass",
				ikona = "HexAutoFight", naklejka = "POPULAR",
				-- Karol 19.12 (zadanie: opis po D-303 — auto-walka od pierwszej walki, bez 5 własnych wygranych)
				-- (krótko: na telefonie dłuższy opis nie mieścił się w karcie nawet w 8 px)
				opis = "Tap AUTO in a biome: your cat finds monsters and fights by itself. Guardians: by hand." },
			{ id = "skippass", nazwa = "SKIP PASS", rodzaj = "pass", produkt = 2128976976, cena = 359, atrybut = "SkipPass",
				ikona = "HexSkipFight",
				opis = "SKIP button in biome fights: see the result at once instead of watching the fight. Forever." },
		},
	},
	{
		id = "Potions", tytul = "POTIONS", kolor = "Rozowa",
		pozycje = {
			{ id = "exp15", nazwa = "2X EXP", rodzaj = "produkt", produkt = 3752745311, cena = 45, boostS = 900, boost = "xp",
				ikona = "ShopIconPotionExp", naklejka = "15 MIN",
				opis = "Double EXP from fights for 15 min of play time." },
			{ id = "gems15", nazwa = "2X DIAMONDS", rodzaj = "produkt", produkt = 3752745314, cena = 35, boostS = 900, boost = "gemy", losowanie = true,
				ikona = "ShopIconPotionGems", naklejka = "15 MIN",
				opis = "Double Diamonds from fights and level-ups for 15 min of play time." },
			{ id = "stats15", nazwa = "POWER UP", rodzaj = "produkt", produkt = 3752745316, cena = 27, boostS = 900, boost = "staty",
				ikona = "ShopIconPotionStats", naklejka = "15 MIN",
				opis = "+10% to all six stats for 15 min of play time." },
		},
	},
	{
		id = "Gems", tytul = "DIAMONDS", kolor = "Niebieska",
		pozycje = {
			{ id = "gems_s", nazwa = "HANDFUL", rodzaj = "produkt", produkt = 3747707587, cena = 45, gemy = 150,
				ikona = "ShopIconGemsS", opis = "150 Diamonds for your skill tree" },
			{ id = "gems_m", nazwa = "BAG", rodzaj = "produkt", produkt = 3747707591, cena = 179, gemy = 700,
				ikona = "ShopIconGemsM", opis = "700 Diamonds for your skill tree" },
			{ id = "gems_l", nazwa = "CHEST", rodzaj = "produkt", produkt = 3747707592, cena = 719, gemy = 3000,
				ikona = "ShopIconGemsL", opis = "3K Diamonds for your skill tree", naklejka = "BEST VALUE" },
		},
	},
} :: { Sekcja }

-- Jajko premium (D-332, D-336; Paweł 24.12.2026): losowanie za Robuxy z jawnymi szansami. Serwer losuje po zakupie
-- i sprzedaje tylko graczom, którym PolicyService na to pozwala; innym okno całej karty nie pokazuje. `szansa` (procent)
-- musi być równa wagom jajka w danych petów (swiat/pety_proba/ustawienia.json) — pilnuje tego test. produkt = 0 →
-- produktu nie ma w Roblox i zakup jest „COMING SOON”; tak samo, gdy produkt jest wyłączony ze sprzedaży (stan od
-- 24.12.2026, przełącza go tools/produkty_roblox.py po publikacji, za zgodą Pawła).
Dane.Jajko = {
	id = "jajko_premium", nazwa = "STARCANDY EGG", opis = "6 new pets that live only in this egg",
	ikona = "rbxassetid://137738028432429", tlo = "rbxassetid://103114199983877", tloPrawa = "rbxassetid://83660725745759",
	zakupy = {
		{ id = "jajko1", nazwa = "1 EGG", rodzaj = "produkt", produkt = 3751572501, cena = 89, jajek = 1, ikona = "", opis = "" },
		{ id = "jajko5", nazwa = "5 EGGS", rodzaj = "produkt", produkt = 3751572505, cena = 399, jajek = 5, naklejka = "-10%", ikona = "", opis = "" },
		{ id = "jajko10", nazwa = "10 EGGS", rodzaj = "produkt", produkt = 3751572513, cena = 719, jajek = 10, naklejka = "-19%", ikona = "", opis = "" },
	} :: { Pozycja },
	-- od najczęstszego; ikony: Shared.IkonyPetow[pet]
	pety = {
		{ pet = "gummy_cub", nazwa = "GUMMY CUB", rzadkosc = "rare", szansa = 36, stat = "Strength", premia = "+20% STR" },
		{ pet = "sprinkle_hedgehog", nazwa = "SPRINKLE HEDGEHOG", rzadkosc = "rare", szansa = 26, stat = "Luck", premia = "+20% LUCK" },
		{ pet = "lolli_chameleon", nazwa = "LOLLI CHAMELEON", rzadkosc = "epic", szansa = 20, stat = "Intelligence", premia = "+35% INT" },
		{ pet = "cupcake_crab", nazwa = "CUPCAKE CRAB", rzadkosc = "epic", szansa = 12, stat = "Armor", premia = "+35% ARM" },
		{ pet = "cosmic_axolotl", nazwa = "COSMIC AXOLOTL", rzadkosc = "legendary", szansa = 5, stat = "Dexterity", premia = "+50% DEX" },
		{ pet = "prism_pegasus", nazwa = "PRISM PEGASUS", rzadkosc = "unique", szansa = 1, premia = "+20% ALL STATS" },
	} :: { { pet: string, nazwa: string, rzadkosc: string, szansa: number, stat: string?, premia: string } },
}

-- Legendarne sety klas (D-333, D-336): stała zawartość, bez losowania, raz na konto (Game Pass); części można ulepszać
-- jak każdy przedmiot. Przedmioty i ich liczby: katalog (Shared.IndeksPrzedmioty), ikony: Shared.IkonyPrzedmiotow.
-- `oceny` = ocena każdej statystyki w chwili zakupu (swiat/kuznia/dane.py OCENA_SETU_SKLEPU), `poziom` = poziom, z
-- którego liczymy liczby części (swiat/postacie/sety_premium_sklep.py POZIOM), `silnyDo` (nieobowiązkowe) = poziom do
-- napisu „Strong until Lv N”; celowo puste: legendy Dżungli przebijają część setu już od ok. Lv 30, mediana wymiany to Lv 42.
-- `rozrzut` = rozrzut ciosu broni setu w kuźni (cios × 0,81…1,19; środek
-- widełek rozrzutBroni, jak broń ze STARTER PACK). Zgodność z kuźnią pilnuje swiat/kuznia/testy.
Dane.Sety = {
	{ id = "set_lionheart", nazwa = "LIONHEART", klasa = "Warrior", rodzaj = "pass", produkt = 2133114675, cena = 449, atrybut = "SetLionheart",
		oceny = "F", poziom = 17, rozrzut = 0.19,
		baner = "rbxassetid://111516525686926", banerPrawa = "rbxassetid://127020326926528",
		ikona = "rbxassetid://88256437774838", opis = "All 7 pieces for your Warrior",
		przedmioty = { "lionheart_bron", "lionheart_tarcza", "lionheart_helm", "lionheart_zbroja", "lionheart_rekawice", "lionheart_pas", "lionheart_buty" } },
	{ id = "set_kitsune", nazwa = "KITSUNE", klasa = "Scout", rodzaj = "pass", produkt = 2133078747, cena = 449, atrybut = "SetKitsune",
		oceny = "F", poziom = 17, rozrzut = 0.19,
		baner = "rbxassetid://74971289304213", banerPrawa = "rbxassetid://126564156552993",
		ikona = "rbxassetid://137827087345367", opis = "All 6 pieces for your Scout",
		przedmioty = { "kitsune_bron", "kitsune_helm", "kitsune_zbroja", "kitsune_rekawice", "kitsune_pas", "kitsune_buty" } },
	{ id = "set_prism", nazwa = "PRISM ARCHMAGE", klasa = "Mage", rodzaj = "pass", produkt = 2133376699, cena = 449, atrybut = "SetPrism",
		oceny = "F", poziom = 17, rozrzut = 0.19,
		baner = "rbxassetid://81652698585116", banerPrawa = "rbxassetid://129325928812162",
		ikona = "rbxassetid://125628737772308", opis = "All 6 pieces for your Mage",
		przedmioty = { "prism_bron", "prism_helm", "prism_zbroja", "prism_rekawice", "prism_pas", "prism_buty" } },
} :: { Zestaw }

-- Rasy za Robuxy (D-080; lista Pawła 24.12.2026, punkt 22): kupuje się je na ekranie wyboru rasy i w oknie sklepu.
-- Zakup to Game Pass (na zawsze, na konto); atrybut nadaje src/server/Przepustki, serwer wyboru (ClassSelect.server)
-- przyjmuje rasę tylko z atrybutem. produkt = 0 → karnetu jeszcze nie ma w Roblox i rasa jest „COMING SOON”
-- (cena 399 i premia +6%: D-334).
Dane.Rasy = {
	{ id = "demigod", nazwa = "DEMIGOD", rodzaj = "pass", produkt = 2130163890, cena = 359, atrybut = "RasaDemigod",
		ikona = "", opis = "Premium race, yours forever.",
		baner = "rbxassetid://122294525706248", banerLewa = "rbxassetid://135627720146667" },
} :: { any }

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
	for _, lista in { Dane.Jajko.zakupy, Dane.Sety, Dane.Rasy } :: { { any } } do
		for _, p in lista do
			if p.id == id then
				return p
			end
		end
	end
	return nil
end

return Dane
