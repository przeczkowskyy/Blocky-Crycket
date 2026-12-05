-- Drzewko umiejętności: zakup węzłów za Diamenty (atrybut gracza "Gems"), wyłącznie na serwerze.
-- Dane: ReplicatedStorage.Shared.SkillTreeData. Projekt: B&C/UI/Okno drzewka umiejętności.md.
--
-- Stan gracza: atrybut "SkillTree" (JSON {idWęzła = poziom}) — czyta go klient i SkillSloty.server.
-- Premie (30.11.2026, Paweł: „żeby ulepszenia drzewka miały odwzorowanie w statach”):
--   1. atrybuty "ST_<stat>" (suma z węzłów) — czytają je okno ekwipunku (statystyki), jajka i okno petów;
--   2. statystyki i łup w walce: Workspace/StanGracza/Sygnaly/Modyfikatory, źródło "drzewko"
--      (procent do sześciu statystyk, lup.zloto / lup.doswiadczenie) — bez zmian w plikach stanu gracza;
--   3. zapis: StanGracza/Sygnaly/DanePakietu, pakiet "drzewko" ({ poziomy = { id = poziom } }), po wczytaniu profilu.
-- Bez kontenera StanGracza (gołe miejsce) drzewko działa w pamięci sesji, jak dawniej.

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local HttpService = game:GetService("HttpService")

local Data = require(RS:WaitForChild("Shared"):WaitForChild("SkillTreeData"))

local buy = RS:FindFirstChild("SkillTreeBuy")
if not buy then
	buy = Instance.new("RemoteEvent")
	buy.Name = "SkillTreeBuy"
	buy.Parent = RS
end

local PAKIET, ZRODLO = "drzewko", "drzewko"
local COOLDOWN = 0.12
local BEZ_STANU_S = 15 -- tyle czekamy na kontener StanGracza (potem tylko pamięć sesji)
local BEZ_ZAPISU_S = 2 -- s bez atrybutu StanGraczaWczytany = stan gracza bez zapisu (próba w Studio)
local STATS = { "Strength", "Constitution", "Intelligence", "Dexterity", "Luck", "Armor" }
local PROCENT_MAKS, LUP_MAKS = 1, 0.5 -- granice jednego źródła w StanGracza (D.modyfikatory)

local last: { [Player]: number } = {}
local loaded: { [Player]: boolean } = {}
local opublikowane: { [Player]: { [string]: boolean } } = {}

local function levelsOf(player: Player): { [string]: number }
	local ok, t = pcall(HttpService.JSONDecode, HttpService, player:GetAttribute("SkillTree") or "{}")
	return (ok and type(t) == "table") and t or {}
end

------------------------------------------------------------ stan gracza Karola (haczyki)
local function sygnal(nazwa: string): BindableFunction?
	local k = workspace:FindFirstChild("StanGracza")
	if not k or k:GetAttribute("Wygenerowane") ~= true or k:GetAttribute("SerwerStanuGotowy") ~= true then
		return nil
	end
	local sy = k:FindFirstChild("Sygnaly")
	local f = sy and sy:FindFirstChild(nazwa)
	return if f and f:IsA("BindableFunction") then f else nil
end

local function wolaj(nazwa: string, ...: any): any
	local f = sygnal(nazwa)
	if not f then
		return nil
	end
	local args = table.pack(...)
	local ok, w = pcall(function()
		return f:Invoke(table.unpack(args, 1, args.n))
	end)
	if not ok then
		warn("[SkillTree] StanGracza/" .. nazwa .. ": " .. tostring(w))
		return nil
	end
	return w
end

------------------------------------------------------------ premie
-- suma premii z poziomów: { [stat] = wartość } (procenty albo sztuki — jak w danych węzła)
local function sumy(levels: { [string]: number }): { [string]: number }
	local sums: { [string]: number } = {}
	for id, lvl in pairs(levels) do
		local node = Data.Nodes[id]
		if node and node.stat and not (node :: any).soon and type(lvl) == "number" and lvl > 0 then
			sums[node.stat] = (sums[node.stat] or 0) + node.per * math.min(lvl, node.max)
		end
	end
	return sums
end

local function applyBonuses(player: Player, levels: { [string]: number })
	local sums = sumy(levels)
	local bylo = opublikowane[player] or {}
	local jest: { [string]: boolean } = {}
	for stat, v in pairs(sums) do
		player:SetAttribute("ST_" .. stat, v)
		jest[stat] = true
	end
	for stat in pairs(bylo) do
		if not jest[stat] then
			player:SetAttribute("ST_" .. stat, nil)
		end
	end
	opublikowane[player] = jest

	-- walka: procent do statystyk i premia do łupu jako źródło "drzewko" w stanie gracza
	local procent, lup = {}, {}
	local wszystkie = (sums.AllStats or 0) / 100
	for _, stat in ipairs(STATS) do
		local p = (sums[stat] or 0) / 100 + wszystkie
		if p > 0 then
			procent[stat] = math.min(p, PROCENT_MAKS)
		end
	end
	local zloto = ((sums.Gold or 0) + (sums.Loot or 0)) / 100
	local exp = ((sums.Exp or 0) + (sums.Loot or 0)) / 100
	if zloto > 0 then
		lup.zloto = math.min(zloto, LUP_MAKS)
	end
	if exp > 0 then
		lup.doswiadczenie = math.min(exp, LUP_MAKS)
	end
	local mod: { [string]: any } = {}
	if next(procent) then
		mod.procent = procent
	end
	if next(lup) then
		mod.lup = lup
	end
	local w = if next(mod) then wolaj("Modyfikatory", "ustaw", player, ZRODLO, mod) else wolaj("Modyfikatory", "usun", player, ZRODLO)
	if type(w) == "table" and w.ok == false then
		warn("[SkillTree] premie do walki odrzucone: " .. tostring(w.powod))
	end
end

------------------------------------------------------------ zapis i wczytanie (pakiet "drzewko" w profilu)
local function czyste(t: any): { [string]: number }
	local w: { [string]: number } = {}
	if type(t) == "table" then
		for id, lvl in pairs(t) do
			local node = type(id) == "string" and Data.Nodes[id] or nil
			if node and not (node :: any).soon and type(lvl) == "number" and lvl == lvl and lvl >= 1 then
				w[id] = math.min(math.floor(lvl), node.max)
			end
		end
	end
	return w
end

local function zapisz(player: Player, levels: { [string]: number })
	if not loaded[player] then
		return
	end
	local w = wolaj("DanePakietu", "zapisz", player, PAKIET, { poziomy = czyste(levels) })
	if type(w) == "table" and w.ok == false then
		warn("[SkillTree] zapis drzewka: " .. tostring(w.powod))
	end
end

-- Czekamy na StanGraczaWczytany == true (jak Questy.server): wcześniejsze „czytaj” oddałoby pusty profil, a pierwszy
-- zapis nadpisałby drzewko z DataStore.
local function czekajNaProfil(player: Player)
	local t0 = os.clock()
	local bezAtrybutuOd: number? = nil
	while player.Parent do
		if not sygnal("DanePakietu") then
			if os.clock() - t0 > BEZ_STANU_S then
				return
			end
		else
			local w = player:GetAttribute("StanGraczaWczytany")
			if w == true then
				return
			elseif w == nil then
				bezAtrybutuOd = bezAtrybutuOd or os.clock()
				if os.clock() - (bezAtrybutuOd :: number) >= BEZ_ZAPISU_S then
					return
				end
			else
				bezAtrybutuOd = nil
			end
		end
		task.wait(0.25)
	end
end

local function init(player: Player)
	if player:GetAttribute("SkillTree") == nil then
		player:SetAttribute("SkillTree", "{}")
	end
	czekajNaProfil(player)
	if not player.Parent then
		return
	end
	local zapisane = wolaj("DanePakietu", "czytaj", player, PAKIET)
	local levels = czyste(levelsOf(player))
	if type(zapisane) == "table" then
		for id, lvl in pairs(czyste(zapisane.poziomy)) do
			levels[id] = math.max(levels[id] or 0, lvl)
		end
	end
	player:SetAttribute("SkillTree", HttpService:JSONEncode(levels))
	loaded[player] = true
	applyBonuses(player, levels)
end

------------------------------------------------------------ zakup
buy.OnServerEvent:Connect(function(player: Player, id: unknown)
	if typeof(id) ~= "string" or #id > 64 then
		return
	end
	local now = os.clock()
	if last[player] and now - last[player] < COOLDOWN then
		return
	end
	last[player] = now
	if not loaded[player] then
		return -- profil jeszcze się wczytuje: zakup przed wczytaniem mógłby zostać nadpisany
	end

	local node = Data.Nodes[id]
	if not node or (node :: any).soon or Data.HiddenTabs[node.tab] then
		return -- nieznany węzeł, węzeł „wkrótce” albo wyłączona zakładka
	end
	if not Data.forClass(node, player:GetAttribute("Class")) then
		return -- węzeł innej klasy (Paweł 5.12: gałąź umiejętności według klasy)
	end
	local levels = levelsOf(player)
	local lvl = levels[id] or 0
	if lvl >= node.max or not Data.isAvailable(node, levels) then
		return
	end
	local cost = Data.cost(node, lvl + 1)
	local gems = player:GetAttribute("Gems")
	if typeof(gems) ~= "number" or gems < cost then
		return
	end
	player:SetAttribute("Gems", gems - cost)
	levels[id] = lvl + 1
	player:SetAttribute("SkillTree", HttpService:JSONEncode(levels))
	applyBonuses(player, levels)
	zapisz(player, levels)
end)

Players.PlayerAdded:Connect(function(p)
	task.spawn(init, p)
end)
for _, p in ipairs(Players:GetPlayers()) do
	task.spawn(init, p)
end
Players.PlayerRemoving:Connect(function(p)
	last[p] = nil
	loaded[p] = nil
	opublikowane[p] = nil
end)
