-- Wybór klasy po ekranie ładowania: klient wysyła id klasy, serwer sprawdza i ustawia atrybut gracza "Class".
-- Potem rasa: RemoteEvent ChooseRace → atrybut "Race" (D-079). HUD pokazuje się dopiero po wyborze rasy.
-- Klasę i rasę zapisuje StanGracza. Karol 30.12 (zadanie: krótszy start): wybór jest jednorazowy także na serwerze — wcześniej przerobiony
-- klient mógł w każdej chwili zmienić klasę i rasę za darmo. Wyjątek: kupiona rasa premium (sklep, „USE”).
-- W Studio zmiana jest wolna, bo próby Play zmieniają klasę w trakcie gry.
-- Projekt: B&C/UI/Selektor bohatera.md (propozycja). Klasy: D-054.

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local WOLNE_ZMIANY = game:GetService("RunService"):IsStudio()

local ClassData = require(RS:WaitForChild("Shared"):WaitForChild("ClassData"))

local ev = RS:FindFirstChild("ChooseClass")
if not ev then
	ev = Instance.new("RemoteEvent")
	ev.Name = "ChooseClass"
	ev.Parent = RS
end

local last: { [Player]: number } = {}

-- Karol 25.12.2026 (zadanie: najpierw zapis gracza): dopóki zapis się wczytuje (StanGraczaWczytany == false), wyboru nie
-- przyjmujemy — zapis i tak ustawi klasę i rasę wracającego gracza, a wybór sprzed wczytania pokazałby mu grę „od zera”
local function zapisWToku(player: Player): boolean
	return player:GetAttribute("StanGraczaWczytany") == false
end

ev.OnServerEvent:Connect(function(player: Player, id: unknown)
	if typeof(id) ~= "string" or not ClassData.byId(id) or zapisWToku(player) then
		return
	end
	local now = os.clock()
	if last[player] and now - last[player] < 0.5 then
		return
	end
	last[player] = now
	local klasa = player:GetAttribute("Class")
	if klasa ~= nil and klasa ~= "" and not WOLNE_ZMIANY then
		return
	end
	player:SetAttribute("Class", id)
end)

-- wybór rasy (D-079): po klasie; rasa premium (Półbóg, D-080) tylko z karnetem — atrybut nadaje serwer (Przepustki)
local RaceData = require(RS:WaitForChild("Shared"):WaitForChild("RaceData"))
local SklepDane = require(RS:WaitForChild("Shared"):WaitForChild("SklepRobuxDane")) :: any
local function maRase(player: Player, race: any): boolean
	if not race.premium then
		return true
	end
	local p = SklepDane.pozycja(race.przepustka)
	return p ~= nil and type(p.atrybut) == "string" and p.atrybut ~= "" and player:GetAttribute(p.atrybut) == true
end
local raceEv = RS:FindFirstChild("ChooseRace")
if not raceEv then
	raceEv = Instance.new("RemoteEvent")
	raceEv.Name = "ChooseRace"
	raceEv.Parent = RS
end
local lastRace: { [Player]: number } = {}
raceEv.OnServerEvent:Connect(function(player: Player, id: unknown)
	if typeof(id) ~= "string" or not player:GetAttribute("Class") or zapisWToku(player) then
		return
	end
	local race = RaceData.byId(id)
	if not race or not maRase(player, race) then
		return
	end
	local now = os.clock()
	if lastRace[player] and now - lastRace[player] < 0.5 then
		return
	end
	lastRace[player] = now
	local rasa = player:GetAttribute("Race")
	if rasa ~= nil and rasa ~= "" and not race.premium and not WOLNE_ZMIANY then
		return
	end
	player:SetAttribute("Race", id)
end)

Players.PlayerRemoving:Connect(function(p)
	lastRace[p] = nil
	last[p] = nil
end)
