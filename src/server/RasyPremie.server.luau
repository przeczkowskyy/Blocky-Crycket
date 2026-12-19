--!strict
-- Premie ras w walce (Paweł 10.12: „faktyczne czy tam procenty, czy liczby, czego ta dana rasa daje […] żeby to miało
-- odzwierciedlenie w grze”). Liczby: RaceData.Races[].bonus (PROPOZYCJA agenta do balansu, D-069).
-- Źródło "rasa" w stanie gracza (Workspace/StanGracza/Sygnaly/Modyfikatory):
--   • statystyki: procent od bazy statystyki gracza zamieniony na płaskie punkty, co najmniej ±1 (jak drzewko,
--     pytanie 211 wariant b — procent silnika ginął w zaokrągleniu); zmiana bazy (poziom) przelicza premię;
--   • Gold: premia do rybek z walk (lup.zloto, ułamek).
-- Atrybut gracza RP_<stat> = punkty premii rasy (dla okien, które chcą je pokazać).
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")

local RaceData = require(RS:WaitForChild("Shared"):WaitForChild("RaceData"))

local ZRODLO = "rasa"
local STATS = { "Strength", "Constitution", "Intelligence", "Dexterity", "Luck", "Armor" }
local LUP_MAKS = 0.5 -- granica jednego źródła w stanie gracza (D.modyfikatory.lup_maks_zrodla)
-- Karol 18.12 (zadanie: statystyki ×10): skala statystyk silnika (Walka/Dane, stale.skala_statystyk) — „co najmniej ±1”
-- to dawny punkt, więc ±SKALA (balans bez zmian)
local SKALA = ((require(script.Parent:WaitForChild("Walka"):WaitForChild("Dane")) :: any).stale.skala_statystyk or 1) :: number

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
		warn("[RasyPremie] StanGracza/" .. nazwa .. ": " .. tostring(w))
		return nil
	end
	return w
end

local function zastosuj(player: Player)
	if not player.Parent then
		return
	end
	local id = player:GetAttribute("Race")
	local rasa = if typeof(id) == "string" then RaceData.byId(id) else nil
	local b = rasa and rasa.bonus
	local stat: { [string]: number } = {}
	for _, s in ipairs(STATS) do
		local p = b and b[s]
		local punkty: number? = nil
		if p and p ~= 0 then
			local baza = player:GetAttribute(s)
			local z = if typeof(baza) == "number" then math.floor(math.abs(baza) * math.abs(p) / 100 + 0.5) else 0
			punkty = math.max(SKALA, z) * (if p > 0 then 1 else -1) -- Karol 18.12 (statystyki ×10)
			stat[s] = punkty
		end
		player:SetAttribute("RP_" .. s, punkty)
	end
	local mod: { [string]: any } = {}
	if next(stat) then
		mod.statystyki = stat
	end
	if b and b.Gold and b.Gold > 0 then
		mod.lup = { zloto = math.min(b.Gold / 100, LUP_MAKS) }
	end
	local w = if next(mod) then wolaj("Modyfikatory", "ustaw", player, ZRODLO, mod) else wolaj("Modyfikatory", "usun", player, ZRODLO)
	if type(w) == "table" and w.ok == false then
		warn("[RasyPremie] premie rasy odrzucone: " .. tostring(w.powod))
	end
end

-- przeliczenie z opóźnieniem: seria zmian (awans podnosi kilka statystyk naraz) daje jedno wywołanie
local czeka: { [Player]: boolean } = {}
local function przelicz(player: Player)
	if czeka[player] then
		return
	end
	czeka[player] = true
	task.delay(0.3, function()
		czeka[player] = nil
		zastosuj(player)
	end)
end

local function sledz(player: Player)
	for _, a in ipairs({ "Race", "StanGraczaWczytany", table.unpack(STATS) }) do
		player:GetAttributeChangedSignal(a):Connect(function()
			przelicz(player)
		end)
	end
	przelicz(player)
end

Players.PlayerAdded:Connect(sledz)
for _, p in ipairs(Players:GetPlayers()) do
	sledz(p)
end
Players.PlayerRemoving:Connect(function(p)
	czeka[p] = nil
end)

-- stan gracza może wstać po tym skrypcie: wtedy przelicz wszystkich, gdy będzie gotowy
task.spawn(function()
	local k = workspace:WaitForChild("StanGracza", 30)
	if k and k:GetAttribute("SerwerStanuGotowy") ~= true then
		k:GetAttributeChangedSignal("SerwerStanuGotowy"):Wait()
	end
	for _, p in ipairs(Players:GetPlayers()) do
		przelicz(p)
	end
end)
