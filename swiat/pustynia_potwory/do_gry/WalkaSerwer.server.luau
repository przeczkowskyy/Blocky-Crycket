--[[
	WalkaSerwer — próbne walki z potworami Pustyni (tylko Studio; swiat/pustynia_potwory/do_gry/walka.py).

	Prawdziwy silnik: kopia Workspace/TestWalki2/Moduly/Walka z dopisanymi przeciwnikami Pustyni. Bohater wzorcowy na
	poziomie potwora, bez łupu, bez zapisu i bez ruszania danych gracza. Kontener Workspace/PustyniaWalka powstaje dopiero
	w Play. Próby: atrybut kontenera ZiarnoTestowe (liczba) ustala walkę.
]]
if not game:GetService("RunService"):IsStudio() then
	return
end
local Players = game:GetService("Players")
local baza = script.Parent
local D = require(baza:WaitForChild("DaneWalki")) :: any
local test = workspace:WaitForChild("TestWalki2", 60)
local moduly = test and test:WaitForChild("Moduly", 30)
if not moduly then
	return
end

local kontener = Instance.new("Folder")
kontener.Name = "PustyniaWalka"
local zdalne = Instance.new("Folder")
zdalne.Name = "Zdalne"
zdalne.Parent = kontener
local zdalna = Instance.new("RemoteFunction")
zdalna.Name = "RozpocznijWalke2"
zdalna.Parent = zdalne

local kopia = moduly:WaitForChild("Walka"):Clone()
kopia.Name = "WalkaPustyni"
kopia.Parent = game:GetService("ServerStorage")
local Dane = require(kopia.Dane) :: any
for _, p in D.przeciwnicy do
	table.insert(Dane.przeciwnicy, p)
end
local Silnik = require(kopia.Silnik) :: any
local Wzorcowe = require(moduly:WaitForChild("Wzorcowe")) :: any

local KLASY = {}
for _, k in Wzorcowe.KLASY do
	KLASY[k] = true
end
local los = Random.new()
local ostatnia: { [Player]: number } = {}

zdalna.OnServerInvoke = function(gracz: Player, wybor: any)
	local teraz = os.clock()
	if ostatnia[gracz] and teraz - ostatnia[gracz] < 1 then
		return { ok = false, powod = "za_szybko", ponowZa = 1 }
	end
	ostatnia[gracz] = teraz
	local klasa = type(wybor) == "table" and wybor.klasa
	local id = type(wybor) == "table" and wybor.przeciwnik
	local poziom = type(id) == "string" and D.poziomy[id]
	if type(klasa) ~= "string" or not KLASY[klasa] or not poziom then
		return { ok = false, powod = "zly_wybor" }
	end
	local z = kontener:GetAttribute("ZiarnoTestowe")
	local ziarno = if type(z) == "number" and z >= 1 then math.floor(z) else los:NextInteger(1, 2147483646)
	local ok, walka = pcall(Silnik.symuluj, Wzorcowe.postac(klasa, poziom), { potwor = id, poziom = poziom }, ziarno)
	if not ok then
		warn("[PustyniaWalka] silnik: " .. tostring(walka))
		return { ok = false, powod = "blad_silnika" }
	end
	-- szablon bohatera stoi w galerii TestWalki2, ok. 2700 studów stąd: klient musi go dostać, zanim ruszy scena
	local wzor = test.Aktorzy:FindFirstChild(klasa)
	if wzor then
		pcall(function()
			gracz:RequestStreamAroundAsync(wzor:GetPivot().Position, 5)
		end)
	end
	for k, v in walka.lup do -- próba: nic nie wypada, więc karta wyniku nie obiecuje nagród
		if type(v) == "number" then
			walka.lup[k] = 0
		end
	end
	return { ok = true, walka = walka, nastepnaOd = 0, pomijanie = true }
end
Players.PlayerRemoving:Connect(function(g)
	ostatnia[g] = nil
end)
kontener.Parent = workspace
