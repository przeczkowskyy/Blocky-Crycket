-- SZKICE EFEKTÓW: jeden odtwarzacz dla wszystkich efektów z ReplicatedStorage.Efekty.
-- Kolumna po lewej wybiera efekt, rząd na dole tempo. Nowy efekt pojawia się sam, gdy jego moduł jest w folderze.
local RunService = game:GetService("RunService")
local Players = game:GetService("Players")
local Lighting = game:GetService("Lighting")

local lista = {}
for _, m in game:GetService("ReplicatedStorage"):WaitForChild("Efekty"):GetChildren() do
	local ok, modul = pcall(require, m) -- jeden zepsuty szkic nie może zabrać pozostałych
	if ok then
		table.insert(lista, { id = m.Name, modul = modul, studio = require(m:WaitForChild("Studio")) })
	else
		warn("Szkic " .. m.Name .. " nie wczytał się: " .. tostring(modul))
	end
end
table.sort(lista, function(a, b) return a.modul.KOLEJNOSC < b.modul.KOLEJNOSC end)

local kamera = workspace.CurrentCamera
kamera.CameraType = Enum.CameraType.Scriptable
if workspace:GetAttribute("Tempo") == nil then workspace:SetAttribute("Tempo", 1) end

---------------------------------------------------------------- przyciski
local ekran = Instance.new("ScreenGui")
ekran.Name, ekran.ResetOnSpawn = "Sterowanie", false
local WYBRANY, ZWYKLY = Color3.fromRGB(232, 74, 190), Color3.fromRGB(74, 44, 130)
local function rzad(nazwa, kolumna, wys, tekst)
	local r = Instance.new("Frame")
	r.Name = nazwa
	if kolumna then
		r.AnchorPoint, r.Position, r.Size = Vector2.new(0, 0.5), UDim2.new(0, 16, 0.5, 0), UDim2.new(0, 200, 0.8, 0)
	else
		r.AnchorPoint, r.Position, r.Size = Vector2.new(0.5, 1), UDim2.new(0.5, 0, 1, -12), UDim2.new(1, 0, 0, wys)
	end
	r.BackgroundTransparency = 1
	local u = Instance.new("UIListLayout")
	u.FillDirection = if kolumna then Enum.FillDirection.Vertical else Enum.FillDirection.Horizontal
	u.HorizontalAlignment = if kolumna then Enum.HorizontalAlignment.Left else Enum.HorizontalAlignment.Center
	u.VerticalAlignment, u.Padding = Enum.VerticalAlignment.Center, UDim.new(0, if kolumna then 5 else 8)
	u.SortOrder = Enum.SortOrder.LayoutOrder
	u.Parent = r
	r.Parent = ekran
	local przyciski = {}
	return function(id, napis, klik)
		local b = Instance.new("TextButton")
		b.Name, b.Text, b.AutomaticSize, b.Size = id, napis, Enum.AutomaticSize.X, UDim2.fromOffset(0, wys)
		b.BackgroundColor3, b.TextColor3 = ZWYKLY, Color3.fromRGB(255, 235, 252)
		b.Font, b.TextSize, b.LayoutOrder = Enum.Font.FredokaOne, tekst, #przyciski
		local p = Instance.new("UIPadding")
		p.PaddingLeft, p.PaddingRight, p.Parent = UDim.new(0, 16), UDim.new(0, 16), b
		local c = Instance.new("UICorner")
		c.CornerRadius, c.Parent = UDim.new(0, 12), b
		b.Activated:Connect(klik)
		b.Parent = r
		table.insert(przyciski, b)
	end, function(id)
		for _, b in przyciski do b.BackgroundColor3 = if b.Name == id then WYBRANY else ZWYKLY end
	end
end
local dodajEfekt, zaznaczEfekt = rzad("Efekty", true, 36, 16)
local dodajTempo, zaznaczTempo = rzad("Tempo", false, 34, 14)
for _, e in lista do
	dodajEfekt(e.id, e.modul.NAZWA, function() workspace:SetAttribute("Efekt", e.id) end)
end
for _, d in { { "1", "Normalnie", 1 }, { "0.25", "Wolno", 0.25 }, { "0.08", "Bardzo wolno", 0.08 }, { "0", "Pauza", 0 } } do
	dodajTempo(d[1], d[2], function() workspace:SetAttribute("Tempo", d[3]) end)
end
local function odswiezTempo()
	zaznaczTempo(string.format("%g", workspace:GetAttribute("Tempo")))
end
workspace:GetAttributeChangedSignal("Tempo"):Connect(odswiezTempo)
odswiezTempo()
ekran.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")

---------------------------------------------------------------- dźwięk
-- Wszystkie ścieżki leżą w jednym nagraniu (swiat/strzaly_dzwiek/arkusz.py, arkusz.json): tu jego numer i sekunda, w której zaczyna się ścieżka.
local NAGRANIA = {
	Kotki = "rbxassetid://98242704767304",
}
local SCIEZKI = {
	SonicFracture = { "Kotki", 0 }, NineLives = { "Kotki", 9.4 },
	InkbornDragon = { "Kotki", 20.2 }, ZeroHour = { "Kotki", 31.6 },
	PojedynekObrona = { "Kotki", 43.6 }, PojedynekGol = { "Kotki", 60.6 },
	FalaObrona = { "Kotki", 77.6 }, FalaGol = { "Kotki", 94.6 },
}
local SoundService = game:GetService("SoundService")
local wyjscie = Instance.new("AudioDeviceOutput")
wyjscie.Parent = SoundService
local glosy = {}
for nazwa, numer in NAGRANIA do
	if numer ~= "" then
		local glos, kabel = Instance.new("AudioPlayer"), Instance.new("Wire")
		glos.Name, glos.Asset = nazwa, numer
		kabel.SourceInstance, kabel.TargetInstance = glos, wyjscie
		glos.Parent, kabel.Parent = SoundService, glos
		glosy[nazwa] = glos
	end
end
local function ucisz()
	for _, glos in glosy do
		if glos.IsPlaying then glos:Stop() end
	end
end
local function slychac(id)
	local s = SCIEZKI[id]
	return s ~= nil and glosy[s[1]] ~= nil and glosy[s[1]].IsPlaying
end
local poprawka = 0
local function graj(id, chwila, tempo, skok)
	local s = SCIEZKI[id]
	local glos = s and glosy[s[1]]
	if not glos or tempo < 0.2 or not glos.IsReady then -- przy prawie zatrzymanym obrazie słychać by było sam pomruk
		ucisz()
		return
	end
	glos.PlaybackSpeed = tempo
	local ma, teraz = s[2] + chwila + 0.05 * tempo, os.clock() -- wyprzedzenie: tyle dźwięk czeka na odtworzenie
	if not glos.IsPlaying then
		glos.TimePosition = ma
		glos:Play()
	elseif skok or (math.abs(glos.TimePosition - ma) > 0.08 and teraz - poprawka > 0.5) then
		glos.TimePosition, poprawka = ma, teraz
	end
end

---------------------------------------------------------------- wybór efektu
local gotowe, aktywny, t, nr = {}, nil, 0, 0
local TRZYMAJ = 4 -- tyle zbudowanych efektów mieści się z zapasem w pamięci na siatki; przy sześciu najcięższych już jej brakuje
local kolejka = {} -- numery zbudowanych efektów, najdawniej oglądany pierwszy
local function zwolnij(id)
	local dom = gotowe[id].stan.dom
	gotowe[id] = nil
	table.remove(kolejka, table.find(kolejka, id))
	-- samo dom:Destroy() oddaje pamięć dopiero przy sprzątaniu; Destroy() na siatce oddaje ją od razu
	for _, m in dom:GetDescendants() do
		local siatka = m:IsA("MeshPart") and m.MeshContent.Object
		if siatka then siatka:Destroy() end
	end
	dom:Destroy()
end
local budowa = false -- naraz powstaje jeden efekt, także przy szybkim klikaniu
local function wybierz(id)
	local e = lista[1]
	for _, x in lista do if x.id == id then e = x end end
	if aktywny and aktywny.id == e.id then return end
	nr += 1
	local moj = nr
	zaznaczEfekt(e.id)
	if aktywny then aktywny.stan.dom.Parent = nil end
	ucisz()
	aktywny = nil
	while budowa do task.wait() end
	if moj ~= nr then return end -- w międzyczasie kliknięto inny
	-- budowa siatek trwa chwilę, więc ostatnio oglądane efekty tylko się chowają
	if not gotowe[e.id] then
		budowa = true
		while #kolejka >= TRZYMAJ do zwolnij(kolejka[1]) end
		local ok, stan = pcall(e.modul.nowy, nil)
		for proba = 1, 5 do -- brak pamięci na siatki: zwolnij resztę i poczekaj, aż zniknie też niedokończona budowa
			if ok then break end
			warn("Efekt " .. e.id .. " nie zbudował się, próba " .. proba .. ": " .. tostring(stan))
			while kolejka[1] do zwolnij(kolejka[1]) end
			task.wait(proba)
			ok, stan = pcall(e.modul.nowy, nil)
		end
		budowa = false
		assert(ok, stan)
		gotowe[e.id] = { id = e.id, modul = e.modul, stan = stan }
	else
		table.remove(kolejka, table.find(kolejka, e.id))
	end
	table.insert(kolejka, e.id)
	if moj ~= nr then return end
	e.studio(workspace, Lighting)
	local k = e.modul.KAMERA
	kamera.FieldOfView, kamera.CFrame = k[3], CFrame.lookAt(k[1], k[2])
	t = 0
	aktywny = gotowe[e.id]
	aktywny.stan:ustaw(0, kamera.CFrame)
	aktywny.stan.dom.Parent = workspace
	workspace:SetAttribute("Gotowy", e.id)
end
workspace:GetAttributeChangedSignal("Efekt"):Connect(function() wybierz(workspace:GetAttribute("Efekt")) end)
task.spawn(wybierz, workspace:GetAttribute("Efekt"))

RunService.PreRender:Connect(function(dt)
	ekran.Enabled = not workspace:GetAttribute("BezPrzyciskow")
	if not aktywny then return end
	local D = aktywny.modul.DLUGOSC
	local skok = workspace:GetAttribute("UstawCzas")
	if skok then
		t = skok
		workspace:SetAttribute("UstawCzas", nil)
	end
	local tempo = workspace:GetAttribute("Tempo")
	-- po długim przycięciu obraz dogania dźwięk, który grał dalej; zaraz po zbudowaniu efektu (cisza) nie wolno przeskoczyć początku
	local n = (t + math.min(dt, if slychac(aktywny.id) then 1 else 0.1) * tempo) % D
	aktywny.stan:pylDo(t, n, tempo)
	graj(aktywny.id, n, tempo, skok ~= nil or n < t)
	t = n
	aktywny.stan:ustaw(t, kamera.CFrame)
	workspace:SetAttribute("Czas", t)
end)
