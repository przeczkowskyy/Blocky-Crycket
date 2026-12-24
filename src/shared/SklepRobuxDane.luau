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
--   • VIP (Game Pass, 249) — +10% EXP z walk, 6. miejsce w zagrodzie petów, 30 Diamentów raz na dzień UTC, napis [VIP]
--     przy nazwie;
--   • 2X EXP (Game Pass, 499) — EXP z walk ×2 na zawsze;
--   • 2X EXP 30 MIN (Developer Product, 79, do kupowania wiele razy) — +100% EXP z walk przez 30 minut GRY (czas
--     liczy się tylko w grze; reszta w profilu), każdy zakup dokłada 30 minut.
-- Premie EXP się dodają (ułamki doświadczenia z walki): 2X EXP +100%, boost +100%, VIP +10% → razem ×3,1
-- (Dane.PREMIE_XP; liczy src/server/SklepRobux → atrybut PremiaXPSklep, dolicza swiat/stan_gracza przy łupie).
-- Diamenty ze STARTER PACK i VIP tylko graczom, którym wolno je dać (PolicyService — jak paczki Diamentów); inni
-- dostają resztę, a karta pokazuje `opisBezDiamentow`.

export type Pozycja = { id: string, nazwa: string, opis: string, ikona: string, cena: number, produkt: number,
	rodzaj: string, naklejka: string?, atrybut: string?, gemy: number?, boostS: number?, opisBezDiamentow: string?, jajek: number? }
export type Zestaw = Pozycja & { klasa: string, baner: string, banerPrawa: string, przedmioty: { string },
	oceny: string, silnyDo: number?, poziom: number, rozrzut: number }
export type Sekcja = { id: string, tytul: string, kolor: string, pozycje: { Pozycja } }

local Dane = {}

Dane.UNIWERSUM = 10776202722

-- Karol 19.12 (zadanie: D-306): korzyści nowych produktów (czyta serwer src/server/SklepRobux)
Dane.STARTER = { gemy = 150, rzadkosc = "rare", ocena = "B" } -- broń daje kuźnia (Sygnaly/Sklep "starter")
Dane.VIP = { gemyDziennie = 30, miejscZagrody = 1 } -- dzień = dzień UTC (os.time() // 86400)
Dane.PREMIE_XP = { Exp2x = 1, Vip = 0.1, boost = 1 } -- ułamki EXP z walki; atrybut gracza / boost czasowy
Dane.BOOST_ATRYBUT = "BoostXPDo" -- atrybut gracza: koniec boostu w czasie serwera (workspace:GetServerTimeNow())

Dane.Sekcje = {
	{
		id = "Bundles", tytul = "BUNDLES", kolor = "Pomaranczowa",
		pozycje = {
			{ id = "starter", nazwa = "STARTER PACK", rodzaj = "pass", produkt = 2132109692, cena = 99, atrybut = "StarterPack",
				ikona = "ShopIconStarter", naklejka = "ONE TIME",
				opis = "Rare weapon for your class, all stats grade B, + 150 Diamonds. Once per account.",
				opisBezDiamentow = "Rare weapon for your class, all stats grade B. Once per account." },
			{ id = "exp30", nazwa = "2X EXP 30 MIN", rodzaj = "produkt", produkt = 3748111936, cena = 79, boostS = 1800,
				ikona = "ShopIconExp30",
				opis = "Double EXP from fights for 30 min of play time. Buy again to add 30 min." },
		},
	},
	{
		id = "Passes", tytul = "GAME PASSES", kolor = "Fioletowa",
		pozycje = {
			{ id = "vip", nazwa = "VIP", rodzaj = "pass", produkt = 2129033695, cena = 249, atrybut = "Vip",
				ikona = "ShopIconVip",
				opis = "+10% EXP, a 6th pet pen slot, 30 Diamonds every day and a VIP tag.",
				opisBezDiamentow = "+10% EXP, a 6th slot in your pet pen and a VIP tag by your name." },
			{ id = "exp2x", nazwa = "2X EXP", rodzaj = "pass", produkt = 2129925709, cena = 499, atrybut = "Exp2x",
				ikona = "ShopIconExp2x",
				opis = "Double EXP from every fight, forever. Adds up with VIP and 30 min boosts." },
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

-- Jajko premium (D-332, D-336; Paweł 24.12.2026): losowanie za Robuxy z jawnymi szansami. Serwer losuje po zakupie
-- i sprzedaje tylko graczom, którym PolicyService na to pozwala; innym okno całej karty nie pokazuje. `szansa` (procent)
-- musi być równa wagom jajka w danych petów (swiat/pety_proba/ustawienia.json) — pilnuje tego test. produkt = 0 →
-- produktu nie ma w Roblox i zakup jest „COMING SOON”; tak samo, gdy produkt jest wyłączony ze sprzedaży (stan od
-- 24.12.2026, przełącza go tools/produkty_roblox.py po publikacji, za zgodą Pawła).
Dane.Jajko = {
	id = "jajko_premium", nazwa = "STARCANDY EGG", opis = "6 new pets that live only in this egg",
	ikona = "rbxassetid://137738028432429", tlo = "rbxassetid://103114199983877", tloPrawa = "rbxassetid://83660725745759",
	zakupy = {
		{ id = "jajko1", nazwa = "1 EGG", rodzaj = "produkt", produkt = 3751572501, cena = 99, jajek = 1, ikona = "", opis = "" },
		{ id = "jajko5", nazwa = "5 EGGS", rodzaj = "produkt", produkt = 3751572505, cena = 449, jajek = 5, naklejka = "-9%", ikona = "", opis = "" },
		{ id = "jajko10", nazwa = "10 EGGS", rodzaj = "produkt", produkt = 3751572513, cena = 799, jajek = 10, naklejka = "-19%", ikona = "", opis = "" },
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
	{ id = "set_lionheart", nazwa = "LIONHEART", klasa = "Warrior", rodzaj = "pass", produkt = 2133114675, cena = 499, atrybut = "SetLionheart",
		oceny = "F", poziom = 17, rozrzut = 0.19,
		baner = "rbxassetid://111516525686926", banerPrawa = "rbxassetid://127020326926528",
		ikona = "rbxassetid://88256437774838", opis = "All 7 pieces for your Warrior",
		przedmioty = { "lionheart_bron", "lionheart_tarcza", "lionheart_helm", "lionheart_zbroja", "lionheart_rekawice", "lionheart_pas", "lionheart_buty" } },
	{ id = "set_kitsune", nazwa = "KITSUNE", klasa = "Scout", rodzaj = "pass", produkt = 2133078747, cena = 499, atrybut = "SetKitsune",
		oceny = "F", poziom = 17, rozrzut = 0.19,
		baner = "rbxassetid://74971289304213", banerPrawa = "rbxassetid://126564156552993",
		ikona = "rbxassetid://137827087345367", opis = "All 6 pieces for your Scout",
		przedmioty = { "kitsune_bron", "kitsune_helm", "kitsune_zbroja", "kitsune_rekawice", "kitsune_pas", "kitsune_buty" } },
	{ id = "set_prism", nazwa = "PRISM ARCHMAGE", klasa = "Mage", rodzaj = "pass", produkt = 2133376699, cena = 499, atrybut = "SetPrism",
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
	{ id = "demigod", nazwa = "DEMIGOD", rodzaj = "pass", produkt = 2130163890, cena = 399, atrybut = "RasaDemigod",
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
