--!strict
-- Rasy postaci (ReplicatedStorage.Shared.RaceData) — wspólne dla serwera i klienta.
-- D-079 (zatwierdzona przez Karola i Pawła 16.11): po wyborze klasy gracz wybiera jedną z sześciu ras.
-- Półbóg (D-080) to rasa premium za Robuxy: pole `przepustka` = id pozycji w SklepRobuxDane.Rasy. Bez karnetu serwer jej
-- nie przyjmie; dopóki karnet nie ma numeru w Roblox, karta pokazuje „COMING SOON” (D-334).
-- Ekran wyboru rasy jest w tej samej sali co wybór klasy (ClassSelectClient, Paweł 17.11).
-- Premie ras (Paweł 10.12: „faktyczne procenty czy liczby […] żeby to miało odzwierciedlenie w grze”): pole `bonus`,
-- liczy je src/server/RasyPremie.server.luau (źródło "rasa" w stanie gracza). Procent od bazy statystyki zamieniany
-- na płaskie punkty (jak drzewko, pytanie 211 wariant b); `gold` = premia do rybek z walk. LICZBY TO PROPOZYCJA
-- AGENTA do balansu (D-069: żadna para rasa–klasa nie może być obowiązkowa) — zmiana tutaj zmienia grę i kartę rasy.
-- Ikony: ReplicatedStorage.Shared.RaceIcons (tools/raceselect_assets.py). Projekt: B&C/UI/Selektor bohatera.md.

local RaceData = {}

export type Race = {
	id: string,
	name: string, -- napis na ekranie (po angielsku, jak reszta UI)
	icon: string, -- nazwa grafiki w Shared.RaceIcons
	color: Color3, -- kolor rasy: napis i podświetlenie przycisku
	skin: Color3, -- kolor skóry na modelu-zastępcy, dopóki nie ma modeli ras (D-079)
	trait: string, -- opis na karcie, gdy rasa nie ma premii (Półbóg); inaczej karta pokazuje RaceData.opis(r)
	bonus: { [string]: number }?, -- premia w procentach: Strength…Armor (statystyki) i Gold (rybki z walk)
	premium: boolean?, -- rasa za Robuxy (D-080)
	przepustka: string?, -- id karnetu tej rasy (SklepRobuxDane.Rasy)
	model: string, -- figura rasy z wystawy Karola (Workspace/RasyProba/<model>, D-104) → WyborKlasyModele.Race_<id>
}

RaceData.Races = {
	-- 16.12.2026 (D-287, agent Karola, pytanie 187): rasa „Człowiek” to rudy kot (D-145) — napis GINGER; id „Human” w zapisach bez zmian
	{ id = "Human", name = "GINGER", icon = "RaceHuman", color = Color3.fromRGB(110, 190, 255),
		skin = Color3.fromRGB(255, 204, 160), trait = "BALANCED IN EVERYTHING", model = "czlowiek",
		bonus = { Strength = 3, Constitution = 3, Intelligence = 3, Dexterity = 3, Luck = 3, Armor = 3 } },
	{ id = "Demon", name = "DEMON", icon = "RaceDemon", color = Color3.fromRGB(255, 92, 80),
		skin = Color3.fromRGB(200, 52, 48), trait = "MORE HEALTH & STRENGTH", model = "demon",
		bonus = { Constitution = 10, Strength = 10, Intelligence = -5 } },
	{ id = "DarkElf", name = "DARK ELF", icon = "RaceDarkElf", color = Color3.fromRGB(196, 140, 255),
		skin = Color3.fromRGB(150, 138, 178), trait = "MORE DEXTERITY & LUCK", model = "mroczny_elf",
		bonus = { Dexterity = 10, Luck = 10, Constitution = -5 } },
	{ id = "Elf", name = "ELF", icon = "RaceElf", color = Color3.fromRGB(120, 230, 140),
		skin = Color3.fromRGB(255, 222, 190), trait = "MORE INTELLIGENCE", model = "elf",
		bonus = { Intelligence = 15, Dexterity = 5, Strength = -5 } },
	{ id = "Orc", name = "ORC", icon = "RaceOrc", color = Color3.fromRGB(170, 200, 90),
		skin = Color3.fromRGB(122, 156, 74), trait = "MORE STRENGTH & ARMOR", model = "ork",
		bonus = { Strength = 10, Armor = 10, Luck = -5 } },
	{ id = "Goblin", name = "GOBLIN", icon = "RaceGoblin", color = Color3.fromRGB(255, 170, 60),
		skin = Color3.fromRGB(176, 206, 70), trait = "MORE LUCK & GOLD", model = "goblin",
		bonus = { Luck = 10, Gold = 10, Strength = -5 } },
	{ id = "Demigod", name = "DEMIGOD", icon = "RaceDemigod", color = Color3.fromRGB(255, 214, 90),
		skin = Color3.fromRGB(240, 196, 110), trait = "PREMIUM RACE — COMING SOON", premium = true, model = "polbog",
		przepustka = "demigod",
		-- D-334 (Paweł 24.12.2026): dwa razy tyle co GINGER, bez kary; inne rasy mają +10…15% w swoich statystykach
		bonus = { Strength = 6, Constitution = 6, Intelligence = 6, Dexterity = 6, Luck = 6, Armor = 6 } },
} :: { Race }

-- kolejność i skróty jak na kartach przedmiotów (D-252)
RaceData.Kolejnosc = { "Strength", "Constitution", "Intelligence", "Dexterity", "Luck", "Armor", "Gold" }
RaceData.Skroty = { Strength = "STR", Constitution = "CON", Intelligence = "INT", Dexterity = "DEX", Luck = "LUCK",
	Armor = "ARM", Gold = "GOLD" }

-- napis na karcie rasy: „+10% STR  +10% CON  -5% INT”; sześć równych premii → „+3% ALL STATS”
function RaceData.opis(r: Race): string
	local b = r.bonus
	if not b then
		return r.trait
	end
	local wszystkie = b.Strength
	for i = 1, 6 do
		if b[RaceData.Kolejnosc[i]] ~= wszystkie then
			wszystkie = nil
			break
		end
	end
	if wszystkie and not b.Gold then
		return string.format("+%d%% ALL STATS", wszystkie)
	end
	local plus, minus = {}, {}
	for _, k in ipairs(RaceData.Kolejnosc) do
		local v = b[k]
		if v and v > 0 then
			table.insert(plus, string.format("+%d%% %s", v, RaceData.Skroty[k]))
		elseif v and v < 0 then
			table.insert(minus, string.format("-%d%% %s", -v, RaceData.Skroty[k]))
		end
	end
	for _, m in ipairs(minus) do
		table.insert(plus, m)
	end
	return table.concat(plus, "  ")
end

function RaceData.byId(id: string): Race?
	for _, r in ipairs(RaceData.Races) do
		if r.id == id then
			return r
		end
	end
	return nil
end

return RaceData
