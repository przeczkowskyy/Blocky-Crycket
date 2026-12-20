-- Drzewko umiejętności: zakup węzłów za Diamenty (atrybut gracza "Gems"), wyłącznie na serwerze.
-- Dane: ReplicatedStorage.Shared.SkillTreeData. Projekt: B&C/UI/Okno drzewka umiejętności.md.
--
-- Stan gracza: atrybut "SkillTree" (JSON {idWęzła = poziom}) — czyta go klient i SkillSloty.server.
-- Premie (30.11.2026, Paweł: „żeby ulepszenia drzewka miały odwzorowanie w statach”):
--   1. atrybuty "ST_<stat>" (suma z węzłów) — czytają je okno ekwipunku (statystyki), jajka i okno petów;
--   2. statystyki i łup w walce: Workspace/StanGracza/Sygnaly/Modyfikatory, źródło "drzewko"
--      (procent do sześciu statystyk, lup.zloto / lup.doswiadczenie) — bez zmian w plikach stanu gracza;
--   3. zapis: StanGracza/Sygnaly/DanePakietu, pakiet "drzewko" ({ poziomy = { id = poziom } }), po wczytaniu profilu;
--   4. LUCKY FIND (D-276 D): atrybut gracza "DrzewkoZnalezisko" = suma statu "Find" w procentach (np. 6) albo nil —
--      czyta go łup walki w kuźni (szansa na dodatkowy składnik albo przedmiot po wygranej).
--   EGG DEAL i FISH FEAST (D-276 C) działają przez atrybuty ST_EggDiscount i ST_FishIncome w pakiecie petów
--   (swiat/pety_proba, SerwerPetow).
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
-- Karol 18.12 (zadanie: statystyki ×10): skala statystyk silnika (Walka/Dane, stale.skala_statystyk) — minimum
-- „liczba rang” z D-267 to dawne punkty, więc w walce rangi × SKALA (balans bez zmian)
local SKALA = ((require(script.Parent:WaitForChild("Walka"):WaitForChild("Dane")) :: any).stale.skala_statystyk or 1) :: number
-- Karol 20.12 (zadanie: drzewko per klasa): opis węzła w oknie mówi „at least +STAT_SCALE” — ma się zgadzać z silnikiem
if (Data :: any).STAT_SCALE ~= SKALA then
	warn("[SkillTree] SkillTreeData.STAT_SCALE (" .. tostring((Data :: any).STAT_SCALE) .. ") różny od skali silnika ("
		.. tostring(SKALA) .. ") — opis minimum premii w oknie drzewka kłamie")
end
local ATR_ZNALEZISKO = "DrzewkoZnalezisko" -- LUCKY FIND (D-276 D): % szansy na dodatkowy łup po wygranej walce
local ATR_PORADNIKA = "PoradnikTrwa" -- Karol 17.12 (D-297): poradnik trwa (swiat/poradnik, atrybuty.trwa)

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
-- Karol 20.12 (zadanie: drzewko per klasa): węzły Stats liczą się do statystyki klasy gracza (Data.statFor, CLASS_STATS)
local function sumy(levels: { [string]: number }, klasa: any): { [string]: number }
	local sums: { [string]: number } = {}
	for id, lvl in pairs(levels) do
		local node = Data.Nodes[id]
		if node and node.stat and not (node :: any).soon and type(lvl) == "number" and lvl > 0 then
			local stat = Data.statFor(node, klasa) :: string
			sums[stat] = (sums[stat] or 0) + node.per * math.min(lvl, node.max)
		end
	end
	return sums
end

-- liczba kupionych rang na statystykę (węzły statystyki + „wszystkie statystyki”) — dolna granica premii (wariant b)
local function rangiStatystyk(levels: { [string]: number }, klasa: any): { [string]: number }
	local r: { [string]: number } = {}
	local wszystkie = 0
	for id, lvl in pairs(levels) do
		local node = Data.Nodes[id]
		if node and node.stat and not (node :: any).soon and type(lvl) == "number" and lvl > 0 then
			local n = math.min(math.floor(lvl), node.max)
			local stat = Data.statFor(node, klasa) :: string -- Karol 20.12 (zadanie: drzewko per klasa)
			if stat == "AllStats" then
				wszystkie += n
			else
				r[stat] = (r[stat] or 0) + n
			end
		end
	end
	for _, stat in ipairs(STATS) do
		if wszystkie > 0 then
			r[stat] = (r[stat] or 0) + wszystkie
		end
	end
	return r
end

local function applyBonuses(player: Player, levels: { [string]: number })
	local klasa = player:GetAttribute("Class") -- Karol 20.12 (zadanie: drzewko per klasa): Mag INT, Zwiadowca DEX
	local sums = sumy(levels, klasa)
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
	-- LUCKY FIND (D-276 D): suma w procentach dla łupu walki (kuźnia); 0 = brak atrybutu
	local znalezisko = sums.Find or 0
	player:SetAttribute(ATR_ZNALEZISKO, if znalezisko > 0 then znalezisko else nil)

	-- walka: premia do statystyk i do łupu jako źródło "drzewko" w stanie gracza.
	-- Paweł 10.12 (pytanie 211, wariant b): procent ginął w zaokrągleniu silnika (12 CON × 1,02 = 12,24 → 12), więc
	-- drzewko liczy premię samo i wysyła ją jako płaskie punkty: max(liczba rang, zaokrąglone baza × procent).
	-- Baza = atrybut statystyki gracza (stan gracza, bez modyfikatorów); zmiana bazy przelicza premię.
	local procent, lup = {}, {}
	local wszystkie = (sums.AllStats or 0) / 100
	local rangi = rangiStatystyk(levels, klasa)
	for _, stat in ipairs(STATS) do
		local p = math.min((sums[stat] or 0) / 100 + wszystkie, PROCENT_MAKS)
		if p > 0 then
			local baza = player:GetAttribute(stat)
			local zProcentu = if typeof(baza) == "number" then math.floor(baza * p + 0.5) else 0
			procent[stat] = math.max((rangi[stat] or 0) * SKALA, zProcentu) -- Karol 18.12 (statystyki ×10)
		end
		-- okno ekwipunku pokazuje tę samą premię co walka (atrybut STP_<stat> = płaskie punkty z drzewka)
		player:SetAttribute("STP_" .. stat, procent[stat])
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
		mod.statystyki = procent -- płaskie punkty (wariant b), nie procent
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
	-- Karol 16.12 (D-292): korzenie drzewka gracza i petów otwarte od startu, za darmo (także w starych zapisach)
	for _, id in ipairs((Data :: any).ROOTS or {}) do
		if Data.Nodes[id] then
			levels[id] = math.max(levels[id] or 0, 1)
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
	if not node or (node :: any).soon or (node :: any).hidden or Data.HiddenTabs[node.tab] then
		return -- nieznany węzeł, węzeł „wkrótce”, węzeł schowany z okna (D-276 C) albo wyłączona zakładka
	end
	if not Data.forClass(node, player:GetAttribute("Class")) then
		return -- węzeł innej klasy (Paweł 5.12: gałąź umiejętności według klasy)
	end
	local levels = levelsOf(player)
	local lvl = levels[id] or 0
	if lvl >= node.max or not Data.isAvailable(node, levels) then
		return
	end
	if not Data.reqMet(node, player) then
		return -- D-287 / D-292: dodatkowy warunek węzła (pokonany Strażnik krainy albo poziom gracza)
	end
	-- Karol 17.12 (D-297): w trakcie poradnika (atrybut PoradnikTrwa) tylko węzły kroku „drzewko” — SKILL SLOT I i pierwsza
	-- umiejętność klasy; dar Diamentów równa się ich cenie, więc inny zakup zostawiłby gracza bez umiejętności
	if player:GetAttribute(ATR_PORADNIKA) == true and id ~= Data.TUTORIAL_NODE
		and id ~= ((Data :: any).FIRST_CLASS_SKILL or {})[player:GetAttribute("Class")] then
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

-- wariant b (10.12): premia zależy od bazy statystyki — zmiana bazy (poziom, punkty) przelicza premię (z opóźnieniem,
-- żeby seria zmian po awansie dała jedno przeliczenie)
local przeliczanie: { [Player]: boolean } = {}
local function sledzBaze(p: Player)
	-- Karol 20.12 (zadanie: drzewko per klasa): jedno przeliczenie dla zmiany bazy statystyk i zmiany klasy (niżej)
	local function przelicz()
		if not loaded[p] or przeliczanie[p] then
			return
		end
		przeliczanie[p] = true
		task.delay(0.3, function()
			przeliczanie[p] = nil
			if loaded[p] and p.Parent then
				applyBonuses(p, czyste(levelsOf(p)))
			end
		end)
	end
	for _, stat in ipairs(STATS) do
		p:GetAttributeChangedSignal(stat):Connect(przelicz)
	end
	-- Karol 20.12 (zadanie: drzewko per klasa): węzły Stats dają statystykę klasy (Mag INT, Zwiadowca DEX), więc klasa
	-- ustawiona po wczytaniu drzewka (wybór klasy, profil, nowa gra) przelicza premie — kupione węzły idą za klasą
	p:GetAttributeChangedSignal("Class"):Connect(przelicz)
end

-- Karol 17.12 (D-297, zastrzeżenie agenta): gracz, który poradnik skończył (albo go nie dostał: weteran D-280) zanim
-- poradnik zaczął uczyć SKILL SLOT I i umiejętności, a nie ma SKILL SLOT I, dostaje raz za darmo slot i pierwszą umiejętność
-- klasy (zapis w profilu, więc drugi raz już nie). Woła to serwer poradnika: ServerStorage/SkillTreeSerwer:Invoke(
-- "start_umiejetnosci", gracz) → { ok, dano = { id… } } albo { ok = false, powod }.
local ServerStorage = game:GetService("ServerStorage")
local sterowanie = ServerStorage:FindFirstChild("SkillTreeSerwer") :: BindableFunction?
if not sterowanie then
	local f = Instance.new("BindableFunction")
	f.Name = "SkillTreeSerwer"
	f.Parent = ServerStorage
	sterowanie = f
end
local function startUmiejetnosci(player: Player): any
	local t0 = os.clock()
	while player.Parent and not (loaded[player] and type(player:GetAttribute("Class")) == "string") do
		if os.clock() - t0 > 60 then
			return { ok = false, powod = "bez_klasy_albo_drzewka" }
		end
		task.wait(0.5)
	end
	if not player.Parent then
		return { ok = false, powod = "wyszedl" }
	end
	local levels = levelsOf(player)
	if (levels[Data.TUTORIAL_NODE] or 0) >= 1 then
		return { ok = true, dano = {} } -- slot już jest (kupiony albo dany wcześniej)
	end
	local dano = {}
	for _, id in { Data.TUTORIAL_NODE, ((Data :: any).FIRST_CLASS_SKILL or {})[player:GetAttribute("Class")] } do
		if id and Data.Nodes[id] and (levels[id] or 0) < 1 then
			levels[id] = 1
			table.insert(dano, id)
		end
	end
	player:SetAttribute("SkillTree", HttpService:JSONEncode(levels))
	applyBonuses(player, levels)
	zapisz(player, levels)
	return { ok = true, dano = dano }
end
(sterowanie :: BindableFunction).OnInvoke = function(polecenie: any, player: any): any
	if polecenie == "start_umiejetnosci" and typeof(player) == "Instance" and player:IsA("Player") then
		return startUmiejetnosci(player)
	end
	return { ok = false, powod = "nieznane_polecenie" }
end

Players.PlayerAdded:Connect(function(p)
	sledzBaze(p)
	task.spawn(init, p)
end)
for _, p in ipairs(Players:GetPlayers()) do
	sledzBaze(p)
	task.spawn(init, p)
end
Players.PlayerRemoving:Connect(function(p)
	last[p] = nil
	loaded[p] = nil
	opublikowane[p] = nil
end)
