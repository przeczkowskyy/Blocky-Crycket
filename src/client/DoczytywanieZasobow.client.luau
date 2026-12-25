--!strict
--[[
	DoczytywanieZasobow — wczytuje w tle modele, które gracz zaraz zobaczy (Karol 25.12.2026, wielki przegląd przed
	premierą; wybór zasobów: Shared.ZasobyGracza, ekran ładowania: tools/studio/build_loading_screen.luau).

	Kolejność: kot wybranej rasy → zwierzaki z jajka krainy → bronie i zbroje własnej klasy z tej krainy. Po przejściu
	do następnej krainy — to samo dla niej (strefę zna klient muzyki: Workspace/DzwiekGra, atrybut MuzykaStrefa).
	Reszta modeli wczytuje się dopiero, gdy się pokaże.

	Zasady, żeby nie przeszkadzać w grze:
	- rusza dopiero po ekranie ładowania, małymi porcjami, z przerwami;
	- gdy Roblox ma długą kolejkę pobierania, czeka: pierwszeństwo ma to, co gracz właśnie ogląda;
	- na telefonie z zapełnioną pamięcią przestaje (lepiej wczytać chwilę później niż wyrzucić grę z pamięci).

	Stan dla prób: atrybuty tego skryptu Grupy (nazwy przez przecinek), Obiektow, Przerwane.
]]

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local CP = game:GetService("ContentProvider")
local UIS = game:GetService("UserInputService")
local Stats = game:GetService("Stats")

local PORCJA = 12 -- obiektów naraz
local PRZERWA_S = 0.15 -- s między porcjami
local KOLEJKA_MAKS = 40 -- tyle pobrań Roblox ma w kolejce → czekamy
local CZEKAJ_KOLEJKA_S = 10 -- s: najdłużej na jedną porcję
local PAMIEC_TELEFONU_MB = 1300 -- od tylu MB zajętych przez grę telefon nie wczytuje na zapas
local CO_ILE_S = 3 -- s: jak często sprawdzamy rasę, klasę i krainę

local gracz = Players.LocalPlayer
local Z = require(RS:WaitForChild("Shared"):WaitForChild("ZasobyGracza"))

local t0 = os.clock()
while not gracz:GetAttribute("LoadingDone") and os.clock() - t0 < 60 do
	task.wait(0.25)
end

local telefon = UIS.TouchEnabled and not UIS.KeyboardEnabled
local function brakMiejsca(): boolean
	if not telefon then
		return false
	end
	local ok, mb = pcall(function()
		return Stats:GetTotalMemoryUsageMb()
	end)
	return ok and type(mb) == "number" and mb > PAMIEC_TELEFONU_MB
end

local zrobione: { [string]: boolean } = {}
local grupy: { string } = {}
local razem = 0
-- true = grupa wczytana (albo już była), false = przerwana z braku pamięci (spróbujemy później)
local function grupa(nazwa: string, korzenie: { Instance }): boolean
	if zrobione[nazwa] then
		return true
	end
	local lista = Z.zTrescia(korzenie)
	local start = os.clock()
	for i = 1, #lista, PORCJA do
		if brakMiejsca() then
			script:SetAttribute("Przerwane", nazwa)
			return false
		end
		local t = os.clock()
		while CP.RequestQueueSize > KOLEJKA_MAKS and os.clock() - t < CZEKAJ_KOLEJKA_S do
			task.wait(0.25)
		end
		local porcja: { Instance } = {}
		table.move(lista, i, math.min(i + PORCJA - 1, #lista), 1, porcja)
		pcall(function()
			CP:PreloadAsync(porcja)
		end)
		task.wait(PRZERWA_S)
	end
	zrobione[nazwa] = true
	razem += #lista
	table.insert(grupy, nazwa)
	script:SetAttribute("Grupy", table.concat(grupy, ", "))
	script:SetAttribute("Obiektow", razem)
	print(("[Doczytywanie] %s: %d obiektów w %.1f s"):format(nazwa, #lista, os.clock() - start))
	return true
end

local ostatniaKraina = Z.KRAINY[1]
local function kraina(): string
	local dz = workspace:FindFirstChild("DzwiekGra")
	local s = dz and dz:GetAttribute("MuzykaStrefa")
	if type(s) == "string" and table.find(Z.KRAINY, s) then
		ostatniaKraina = s
	end
	return ostatniaKraina
end

while gracz.Parent do
	local rasa, klasa = gracz:GetAttribute("Race"), gracz:GetAttribute("Class")
	if type(rasa) == "string" and type(klasa) == "string" then
		local k = kraina()
		local _ = grupa("kot " .. rasa, Z.kot(rasa))
			and grupa("zwierzaki " .. k, Z.pety(k))
			and grupa("rzeczy " .. klasa .. " " .. k, Z.przedmioty(klasa, k))
	end
	task.wait(CO_ILE_S)
end
