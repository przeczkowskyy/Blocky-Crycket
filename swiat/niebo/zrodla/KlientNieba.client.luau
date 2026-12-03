--[[
	KlientNieba — chmury w ruchu: powolny obrót kreskówkowego nieba (Script, RunContext = Client, w kontenerze
	Workspace/NieboRuch, budowa: swiat/niebo/zbuduj.py).
	Rozmowa Karola i Pawła z przewodnikiem 2.12.2026: „chmury mają się ruszać i lepiej wyglądać”.

	Skybox (Lighting.NieboKreskowka, ściany z swiat/niebo/niebo_kreskowka.py) obraca się wokół pionu przez
	Sky.SkyboxOrientation (Y; X i Z = 0) — horyzont zostaje poziomy, chmury płyną po niebie. Żadnych części, serwera ani
	sieci: jedna właściwość nieba u tego gracza. Dokumentacja Robloxa: obrót skyboxa to „low-cost feature which works
	seamlessly across all platforms and visual quality levels”; słońce i księżyc się nie obracają, chmury Terrain też nie.

	Kąt startowy z czasu serwera (workspace:GetServerTimeNow), więc gracze widzą to samo niebo; dalej kąt rośnie
	o prędkość × czas klatki. Prędkość: atrybut kontenera StopniNaSekunde (budowa ustawia 0,6° na sekundę — pełny obrót
	w 10 minut; zmiana atrybutu w Studio działa od razu). Nazwa nieba: atrybut kontenera NazwaNieba.
	Zmienia tylko SkyboxOrientation tego jednego nieba i atrybut KlientNiebaGotowy własnego kontenera.
	Haczyk testowy: Sygnaly/SterowanieKlienta ("stan" | "predkosc", liczba | "zeruj").
]]
if not game:GetService("RunService"):IsStudio() then
	return
end

local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")

local kontener = script.Parent
-- @proby: haczyk testowy, w wydaniu wycięty (tools/publikacja_bc.py)
local sterowanie = kontener:WaitForChild("Sygnaly"):WaitForChild("SterowanieKlienta")
-- @/proby

local DOMYSLNA_PREDKOSC = 0.6 -- stopnie na sekundę
local NAJWIEKSZA_PREDKOSC = 30
local PELNY_OBROT = 360
local NAZWA_NIEBA = kontener:GetAttribute("NazwaNieba")
if type(NAZWA_NIEBA) ~= "string" or NAZWA_NIEBA == "" then
	NAZWA_NIEBA = "NieboKreskowka"
end

local function predkoscZAtrybutu()
	local v = kontener:GetAttribute("StopniNaSekunde")
	if type(v) ~= "number" or v ~= v then
		return DOMYSLNA_PREDKOSC
	end
	return math.clamp(v, -NAJWIEKSZA_PREDKOSC, NAJWIEKSZA_PREDKOSC)
end

local predkosc = predkoscZAtrybutu()
local wymuszona = nil -- tylko haczyk testowy
local kat = (workspace:GetServerTimeNow() * predkosc) % PELNY_OBROT
local niebo = nil
local klatki = 0

kontener:GetAttributeChangedSignal("StopniNaSekunde"):Connect(function()
	predkosc = predkoscZAtrybutu()
end)

local function znajdzNiebo()
	local n = Lighting:FindFirstChild(NAZWA_NIEBA)
	if n and n:IsA("Sky") then
		return n
	end
	return nil
end

RunService.Heartbeat:Connect(function(dt)
	if niebo == nil or niebo.Parent ~= Lighting then
		niebo = znajdzNiebo()
		if niebo == nil then
			return
		end
	end
	kat = (kat + (wymuszona or predkosc) * dt) % PELNY_OBROT
	niebo.SkyboxOrientation = Vector3.new(0, kat, 0)
	klatki += 1
end)

-- @proby: haczyk testowy, w wydaniu wycięty (tools/publikacja_bc.py)
sterowanie.OnInvoke = function(polecenie, a)
	if polecenie == "stan" then
		local o = niebo and niebo.SkyboxOrientation
		return {
			niebo = niebo and niebo:GetFullName() or nil,
			kat = kat,
			orientacja = o and { o.X, o.Y, o.Z } or nil,
			predkosc = wymuszona or predkosc,
			klatki = klatki,
		}
	elseif polecenie == "predkosc" and type(a) == "number" then
		wymuszona = math.clamp(a, -NAJWIEKSZA_PREDKOSC, NAJWIEKSZA_PREDKOSC)
	elseif polecenie == "zeruj" then
		wymuszona = nil
	else
		return false
	end
	return true
end
-- @/proby

kontener:SetAttribute("KlientNiebaGotowy", true)
