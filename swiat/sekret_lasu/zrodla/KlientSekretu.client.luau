--[[
	KlientSekretu — sekret Lasu po stronie gracza (swiat/sekret_lasu). Status: propozycja.
	Tylko wygląd: krótkie komunikaty (kremowa plakietka z tuszowym obrysem jak napisy pasa), karta nagrody „SECRET
	FOUND!” z ikoną sztuki (ReplicatedStorage/Shared/IkonyBizuterii — ikona już wgrana) i u gracza, który otworzył już
	skrzynię: uchylone wieko i wyłączona podpowiedź skrzyni (lokalnie; o wszystkim i tak decyduje SerwerSekretu).
]]
if not game:GetService("RunService"):IsStudio() then
	return
end

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local gracz = Players.LocalPlayer
local kontener = script.Parent
local D = require(kontener:WaitForChild("Moduly"):WaitForChild("DaneSekretu"))
local zdarzenia = kontener:WaitForChild("Zdalne"):WaitForChild("ZdarzeniaSekretu")

local KREM, TUSZ = Color3.fromHex("FFF3D1"), Color3.fromHex("17121F")
local ZIELEN = Color3.fromHex("52D273")
local KOLORY_RZADKOSCI = {
	common = Color3.fromHex("9AA3B5"),
	rare = Color3.fromHex("4DA6FF"),
	epic = Color3.fromHex("B05CFF"),
	legendary = Color3.fromHex("FFB020"),
	unique = Color3.fromHex("FF4D6D"),
}
local NAZWY_RZADKOSCI = { common = "Common", rare = "Rare", epic = "Epic", legendary = "Legendary", unique = "Unique" }

local okIkon, Ikony = pcall(function()
	local shared = RS:WaitForChild("Shared", 10)
	return require(shared:WaitForChild("IkonyBizuterii", 10))
end)
if not okIkon or type(Ikony) ~= "table" then
	Ikony = {}
end

------------------------------------------------------------------ GUI
local gui = Instance.new("ScreenGui")
gui.Name = "SekretLasuGui"
gui.ResetOnSpawn = false
gui.DisplayOrder = 20
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
gui.Parent = gracz:WaitForChild("PlayerGui")

local function obrys(rodzic, grubosc)
	local s = Instance.new("UIStroke")
	s.Color = TUSZ
	s.Thickness = grubosc
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Parent = rodzic
	return s
end

local function napis(rodzic, tekst, kolor, obrysTekstu)
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.Font = Enum.Font.Bangers
	t.TextScaled = true
	t.Text = tekst
	t.TextColor3 = kolor
	t.Parent = rodzic
	if obrysTekstu then
		local s = Instance.new("UIStroke")
		s.Color = TUSZ
		s.Thickness = 2
		s.Parent = t
	end
	return t
end

-- plakietka: u góry ekranu, szerokość względna (telefon) z granicą na komputerze
local plakietka = Instance.new("Frame")
plakietka.Name = "Komunikat"
plakietka.AnchorPoint = Vector2.new(0.5, 0)
plakietka.Position = UDim2.fromScale(0.5, 0.14)
plakietka.Size = UDim2.fromScale(0.6, 0.075)
plakietka.BackgroundColor3 = KREM
plakietka.Visible = false
plakietka.Parent = gui
do
	local r = Instance.new("UICorner")
	r.CornerRadius = UDim.new(0.3, 0)
	r.Parent = plakietka
	obrys(plakietka, 3)
	local g = Instance.new("UISizeConstraint")
	g.MaxSize = Vector2.new(560, 64)
	g.MinSize = Vector2.new(220, 40)
	g.Parent = plakietka
	local p = Instance.new("UIPadding")
	p.PaddingLeft = UDim.new(0.04, 0)
	p.PaddingRight = UDim.new(0.04, 0)
	p.PaddingTop = UDim.new(0.12, 0)
	p.PaddingBottom = UDim.new(0.12, 0)
	p.Parent = plakietka
end
local plakietkaTekst = napis(plakietka, "", TUSZ, false)
plakietkaTekst.Size = UDim2.fromScale(1, 1)

-- Paweł 23.12.2026: krótkie wiadomości mają jeden wygląd w całej grze (moduł CandyKomunikaty Pawła, PlayerScripts/Client);
-- bez niego zostaje dawny napis tego pakietu
local kom
do
	local modul = nil
	kom = function()
		if modul == nil then
			local ps = gracz:FindFirstChild("PlayerScripts")
			local f = ps and ps:FindFirstChild("Client")
			local m = f and f:FindFirstChild("CandyKomunikaty")
			if m then
				local ok, w = pcall(require, m)
				modul = if ok and type(w) == "table" then w else false
			end
		end
		return modul or nil
	end
end

local licznikPlakietki = 0
local function pokazKomunikat(tekst, sekundy)
	local kc = kom()
	if kc then
		kc.pokaz(tostring(tekst), { czas = sekundy or 3, klucz = "sekret" })
		return
	end
	licznikPlakietki += 1
	local moj = licznikPlakietki
	plakietkaTekst.Text = tostring(tekst)
	plakietka.Visible = true
	task.delay(sekundy or 3, function()
		if licznikPlakietki == moj then
			plakietka.Visible = false
		end
	end)
end

-- karta nagrody: na środku, kwadratowa, skaluje się z ekranem
local karta = Instance.new("TextButton")
karta.Name = "Nagroda"
karta.AutoButtonColor = false
karta.Text = ""
karta.AnchorPoint = Vector2.new(0.5, 0.5)
karta.Position = UDim2.fromScale(0.5, 0.5)
karta.Size = UDim2.fromScale(0.42, 0.55)
karta.BackgroundColor3 = KREM
karta.Visible = false
karta.Parent = gui
local skalaKarty = Instance.new("UIScale")
skalaKarty.Parent = karta
do
	local r = Instance.new("UICorner")
	r.CornerRadius = UDim.new(0.08, 0)
	r.Parent = karta
	obrys(karta, 4)
	local a = Instance.new("UIAspectRatioConstraint")
	a.AspectRatio = 0.9
	a.Parent = karta
	local g = Instance.new("UISizeConstraint")
	g.MaxSize = Vector2.new(360, 400)
	g.Parent = karta
end
local kartaTytul = napis(karta, D.teksty.nagroda_tytul, ZIELEN, true)
kartaTytul.Position = UDim2.fromScale(0.06, 0.04)
kartaTytul.Size = UDim2.fromScale(0.88, 0.16)
local tloIkony = Instance.new("Frame")
tloIkony.AnchorPoint = Vector2.new(0.5, 0)
tloIkony.Position = UDim2.fromScale(0.5, 0.22)
tloIkony.Size = UDim2.fromScale(0.44, 0.44)
tloIkony.BackgroundColor3 = Color3.fromHex("FFFFFF")
tloIkony.Parent = karta
do
	local r = Instance.new("UICorner")
	r.CornerRadius = UDim.new(0.18, 0)
	r.Parent = tloIkony
	local a = Instance.new("UIAspectRatioConstraint")
	a.AspectRatio = 1
	a.Parent = tloIkony
end
local obrysIkony = obrys(tloIkony, 4)
local ikona = Instance.new("ImageLabel")
ikona.BackgroundTransparency = 1
ikona.AnchorPoint = Vector2.new(0.5, 0.5)
ikona.Position = UDim2.fromScale(0.5, 0.5)
ikona.Size = UDim2.fromScale(0.86, 0.86)
ikona.ScaleType = Enum.ScaleType.Fit
ikona.Parent = tloIkony
local kartaNazwa = napis(karta, "", TUSZ, false)
kartaNazwa.Position = UDim2.fromScale(0.06, 0.69)
kartaNazwa.Size = UDim2.fromScale(0.88, 0.11)
local kartaRzadkosc = napis(karta, "", KREM, true)
kartaRzadkosc.Position = UDim2.fromScale(0.06, 0.8)
kartaRzadkosc.Size = UDim2.fromScale(0.88, 0.08)
local kartaPodpis = napis(karta, D.teksty.nagroda_podpis, TUSZ, false)
kartaPodpis.Position = UDim2.fromScale(0.06, 0.89)
kartaPodpis.Size = UDim2.fromScale(0.88, 0.07)
kartaPodpis.TextTransparency = 0.25

local licznikKarty = 0
local function zamknijKarte()
	licznikKarty += 1
	karta.Visible = false
	local kc = kom()
	if kc then
		kc.zamknijKarte()
	end
end
karta.Activated:Connect(zamknijKarte)

local function pokazNagrode(n)
	if type(n) ~= "table" then
		return
	end
	licznikKarty += 1
	local moj = licznikKarty
	local kolor = KOLORY_RZADKOSCI[n.rzadkosc] or KOLORY_RZADKOSCI.rare
	local przedmioty = Ikony.Przedmioty
	ikona.Image = if type(przedmioty) == "table" and type(przedmioty[n.id]) == "string" then przedmioty[n.id] else ""
	obrysIkony.Color = kolor
	local plus = tonumber(n.plus) or 0
	kartaNazwa.Text = tostring(n.nazwa or "") .. (if plus > 0 then " +" .. plus else "")
	kartaRzadkosc.Text = (NAZWY_RZADKOSCI[n.rzadkosc] or "Rare") .. " " .. tostring(n.typ or "")
	kartaRzadkosc.TextColor3 = kolor
	local kc = kom()
	if kc then
		kc.karta({ tytul = D.teksty.nagroda_tytul, nazwa = kartaNazwa.Text, ikona = ikona.Image, rzadkosc = n.rzadkosc, podpis = kartaRzadkosc.Text })
		return
	end
	skalaKarty.Scale = 0.6
	karta.Visible = true
	TweenService:Create(skalaKarty, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	task.delay(6, function()
		if licznikKarty == moj then
			karta.Visible = false
		end
	end)
end

------------------------------------------------------------------ skrzynia otwarta u tego gracza (lokalnie)
local KAT_WIEKA = math.rad(-75)
local function odswiezSkrzynie()
	local otwarta = gracz:GetAttribute(D.flaga) == true
	local pp = kontener:FindFirstChild(D.skrzynia.podpowiedz, true)
	if pp and pp:IsA("ProximityPrompt") and kontener:GetAttribute("Gotowy") == true then
		pp.Enabled = not otwarta
	end
	local wieko = kontener:FindFirstChild(D.skrzynia.wieko, true)
	if wieko and wieko:IsA("BasePart") then
		local zamkniete = wieko:GetAttribute("ZamknieteCF")
		if typeof(zamkniete) ~= "CFrame" then
			zamkniete = wieko.CFrame
			wieko:SetAttribute("ZamknieteCF", zamkniete)
		end
		local cel = zamkniete
		if otwarta then
			-- zawias na tylnej górnej krawędzi skrzyni (przód skrzyni patrzy w +Z)
			local zawias = zamkniete * CFrame.new(0, -wieko.Size.Y / 2, -wieko.Size.Z / 2)
			cel = zawias * CFrame.Angles(KAT_WIEKA, 0, 0) * CFrame.new(0, wieko.Size.Y / 2, wieko.Size.Z / 2)
		end
		if (wieko.Position - cel.Position).Magnitude > 0.01 then
			wieko.CFrame = cel
		end
	end
end

gracz:GetAttributeChangedSignal(D.flaga):Connect(odswiezSkrzynie)
kontener:GetAttributeChangedSignal("Gotowy"):Connect(odswiezSkrzynie)
task.spawn(function()
	-- streaming: części polanki mogą zniknąć i wrócić jako nowe instancje — co sekundę poprawiamy stan
	while kontener.Parent do
		odswiezSkrzynie()
		task.wait(1)
	end
end)

------------------------------------------------------------------ zdarzenia serwera
zdarzenia.OnClientEvent:Connect(function(rodzaj, a)
	if rodzaj == "komunikat" then
		pokazKomunikat(a, 3)
	elseif rodzaj == "przybycie" then
		pokazKomunikat(if a == true then D.teksty.przybycie_puste else D.teksty.przybycie, 3.5)
	elseif rodzaj == "powrot" then
		zamknijKarte()
		pokazKomunikat(D.teksty.powrot, 2.5)
	elseif rodzaj == "nagroda" then
		plakietka.Visible = false
		pokazNagrode(a)
		odswiezSkrzynie()
	end
end)
