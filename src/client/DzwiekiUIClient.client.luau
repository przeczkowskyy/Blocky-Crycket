--!strict
--[[
	DzwiekiUIClient — krótki dźwięk przy każdym kliknięciu przycisku w interfejsie (sesja główna 29.11.2026, Karol:
	„żeby po kliknięciach był jakiś taki dźwięk… jak się przechodzi zakładki do zakładki”).

	Jeden skrypt dla wszystkich okien (także okien Pawła), bez zmian w ich kodzie: słucha przycisków (GuiButton)
	w PlayerGui i gra „pyk” z biblioteki Robloxa (ten sam zasób co w scence jajka Pawła — bez wgrywania audio).
	Przycisk może wyłączyć dźwięk atrybutem BezDzwieku = true (sam albo na dowolnym przodku), a podmienić go
	atrybutem Dzwiek = "zakladka" | "zamknij" | "klik". Zakładki rozpoznaje po nazwie (Tab/Zakladka) albo atrybucie.
	Odstęp między dźwiękami najmniej 0,06 s (szybkie klikanie nie robi „karabinu”).
]]
local Players = game:GetService("Players")
local SoundService = game:GetService("SoundService")

local gracz = Players.LocalPlayer
local playerGui = gracz:WaitForChild("PlayerGui")

local PYK = "rbxassetid://106984966606682"
local RODZAJE: { [string]: { predkosc: number, glosnosc: number } } = {
	klik = { predkosc = 1.25, glosnosc = 0.32 },
	zakladka = { predkosc = 1.05, glosnosc = 0.3 },
	zamknij = { predkosc = 0.85, glosnosc = 0.28 },
}
local ODSTEP = 0.06

local grupa = Instance.new("SoundGroup")
grupa.Name = "DzwiekiUI"
grupa.Volume = 1
grupa.Parent = SoundService

local dzwieki: { [string]: Sound } = {}
for nazwa, r in RODZAJE do
	local s = Instance.new("Sound")
	s.Name = "UI_" .. nazwa
	s.SoundId = PYK
	s.Volume = r.glosnosc
	s.PlaybackSpeed = r.predkosc
	s.SoundGroup = grupa
	s.Parent = grupa
	dzwieki[nazwa] = s
end

local ostatni = 0

local function wyciszony(o: Instance): boolean
	local x: Instance? = o
	while x and x ~= playerGui do
		if x:GetAttribute("BezDzwieku") == true then
			return true
		end
		x = x.Parent
	end
	return false
end

local function rodzaj(b: GuiButton): string
	local a = b:GetAttribute("Dzwiek")
	if type(a) == "string" and RODZAJE[a] then
		return a
	end
	local n = string.lower(b.Name)
	if string.find(n, "close") or string.find(n, "zamknij") or n == "x" then
		return "zamknij"
	end
	if string.find(n, "tab") or string.find(n, "zakladk") then
		return "zakladka"
	end
	return "klik"
end

local function graj(b: GuiButton)
	local t = os.clock()
	if t - ostatni < ODSTEP or wyciszony(b) then
		return
	end
	ostatni = t
	local s = dzwieki[rodzaj(b)]
	if s then
		SoundService:PlayLocalSound(s)
	end
end

local podpiete: { [GuiButton]: boolean } = setmetatable({}, { __mode = "k" }) :: any

local function podepnij(o: Instance)
	if o:IsA("GuiButton") and not podpiete[o] then
		podpiete[o] = true
		o.Activated:Connect(function()
			graj(o)
		end)
	end
end

for _, o in playerGui:GetDescendants() do
	podepnij(o)
end
playerGui.DescendantAdded:Connect(podepnij)
