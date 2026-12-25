-- Łączy graczy ze stanem: tworzy ReplicatedStorage.Siec, wczytuje i zapisuje postęp, przyjmuje prośby i wysyła zmiany.
-- Zasady gry są w Akcje.luau, tu nic się nie liczy.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local HttpService = game:GetService("HttpService")
local DataStoreService = game:GetService("DataStoreService")
local RS = game:GetService("ReplicatedStorage")
local K = require(RS:WaitForChild("Crycket"):WaitForChild("Katalog"))
local Stan = require(script.Parent:WaitForChild("Stan"))
local Akcje = require(script.Parent:WaitForChild("Akcje"))
local Zapis = require(script.Parent:WaitForChild("Zapis"))
local Publiczne = require(script.Parent:WaitForChild("Publiczne"))
local Siec = {}
local OKRES = 0.5 -- co tyle sekund idą zmiany do klientów

local folder = Instance.new("Folder")
folder.Name = "Siec"
local function nowe(klasa, nazwa)
	local x = Instance.new(klasa)
	x.Name, x.Parent = nazwa, folder
	return x
end
local zdAkcja, zdKop, zdStan = nowe("RemoteFunction", "Akcja"), nowe("RemoteEvent", "Kop"), nowe("RemoteEvent", "Stan")
local publiczne = Publiczne.nowe(nowe("RemoteEvent", "Publiczne"), nowe("UnreliableRemoteEvent", "Poz"))

local gracze = {} -- [Player] = g; wpis pojawia się dopiero po wczytaniu postępu
local zagrody = {} -- [nr] = Player
local zapis

---------------------------------------------------------------- wysyłanie
local function wyslij(gracz, g)
	local zmiany = Stan.zmienione(g)
	if not zmiany then return end
	zdStan:FireClient(gracz, zmiany)
	publiczne:stan(gracz, g.stan, zmiany)
end

local function wykonaj(gracz, ...)
	local g = gracze[gracz]
	if not g then return false, "Loading" end
	local ok, a, b = xpcall(Akcje.wykonaj, function(e) return debug.traceback(tostring(e)) end, g, os.clock(), ...)
	if not ok then
		warn("Akcja gracza " .. gracz.Name .. ": " .. a)
		a, b = false, "Something went wrong"
	end
	if a then wyslij(gracz, g) end -- wynik akcji gracz widzi od razu, nie czeka na OKRES
	return a, b
end

---------------------------------------------------------------- wejście i wyjście
local function otworzSklep() -- DataStore albo nil, gdy go tu nie ma
	if game.GameId == 0 then return nil end -- plik z dysku
	local studio = RunService:IsStudio()
	local ok, sklep = pcall(DataStoreService.GetDataStore, DataStoreService, if studio then "Crycket11_Studio" else "Crycket11")
	if not ok then return nil end
	if studio and not pcall(sklep.GetAsync, sklep, "proba") then return nil end -- Studio bez dostępu do zapisu
	return sklep
end

local function wejdz(gracz)
	local nr = 0
	for i = 1, K.GRACZE do
		if not zagrody[i] then
			nr = i
			zagrody[i] = gracz
			break
		end
	end
	local co, dane = zapis:wczytaj(gracz.UserId, function() return gracz.Parent == Players end)
	if co ~= "ok" then
		if gracz.Parent == Players then
			gracz:Kick(if co == "zajete" then "Your save is still open on another server. Please rejoin in a few minutes." else "We could not load your save. Please rejoin.")
		end
		return
	end
	if gracz.Parent ~= Players then
		zapis:oddaj(gracz.UserId)
		return
	end
	local g = Stan.wczytaj(dane, Random.new())
	-- panel admina: w Studio każdy, w opublikowanej grze tylko jej właściciel; klient dostaje samą informację, że wolno mu pokazać panel
	g.proby = RunService:IsStudio() or (game.CreatorType == Enum.CreatorType.User and game.CreatorId > 0 and gracz.UserId == game.CreatorId)
	g.stan.admin = g.proby or nil
	g.stan.nrZagrody = nr
	g.zapisano = os.clock()
	gracze[gracz] = g
	zdStan:FireClient(gracz, g.stan)
	publiczne:stan(gracz, g.stan, nil)
	publiczne:przywitaj(gracz)
end

local function wyjdz(gracz)
	local g = gracze[gracz]
	gracze[gracz] = nil
	for nr, x in zagrody do if x == gracz then zagrody[nr] = nil end end
	publiczne:wyszedl(gracz)
	if g then zapis:zapisz(gracz.UserId, function() return Stan.doZapisu(g) end, true) end
end

local function zapiszTeraz(gracz, g)
	g.zapisano = os.clock()
	local w = zapis:zapisz(gracz.UserId, function() return Stan.doZapisu(g) end, false)
	if w == "stracona" and gracze[gracz] == g then -- inny serwer przejął gracza: ten nie może już nic zapisać
		gracze[gracz] = nil
		gracz:Kick("You joined from another place.")
	end
end

function Siec.start()
	folder.Parent = RS
	local sklep = otworzSklep()
	workspace:SetAttribute("ZapisDziala", sklep ~= nil)
	zapis = Zapis.nowy({ sklep = sklep, id = HttpService:GenerateGUID(false) })

	zdAkcja.OnServerInvoke = wykonaj
	zdKop.OnServerEvent:Connect(function(gracz)
		local g = gracze[gracz]
		if g then Akcje.kop(g, os.clock()) end
	end)
	publiczne.poz.OnServerEvent:Connect(function(gracz, ...)
		if gracze[gracz] then publiczne:przyjmijPoz(gracz, ...) end
	end)

	Players.PlayerAdded:Connect(wejdz)
	Players.PlayerRemoving:Connect(wyjdz)
	for _, gracz in Players:GetPlayers() do task.spawn(wejdz, gracz) end

	local doStanu, doPoz = 0, 0
	RunService.Heartbeat:Connect(function(dt)
		for _, g in gracze do Stan.plyn(g, dt) end
		doStanu += dt
		doPoz += dt
		if doPoz >= 0.1 then
			doPoz = 0
			publiczne:wyslijPoz(Players:GetPlayers())
		end
		if doStanu >= OKRES then
			doStanu = 0
			for gracz, g in gracze do
				wyslij(gracz, g)
				if os.clock() - g.zapisano > Zapis.OKRES then task.spawn(zapiszTeraz, gracz, g) end
			end
			publiczne:wyslij()
		end
	end)

	game:BindToClose(function() -- serwer gaśnie: wszyscy naraz, najwyżej 25 s
		local zostalo = 0
		for gracz in table.clone(gracze) do
			zostalo += 1
			task.spawn(function()
				wyjdz(gracz)
				zostalo -= 1
			end)
		end
		local koniec = os.clock() + 25
		while (zostalo > 0 or next(zapis.zajety) ~= nil) and os.clock() < koniec do task.wait(0.1) end
	end)
end
return Siec
