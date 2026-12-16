--!strict
--[[
	GwiazdkiPetow — gwiazdki łączenia i przycisk MERGE w oknie petów (D-286, Karol 16.12.2026, pytanie 207 a).

	Osobny moduł agenta Karola, żeby nie przebudowywać okna Pawła: src/client/OknoPetowClient.client.luau woła tylko
	trzy funkcje. Dane przychodzą z src/server/OknoPetow.server.luau — wiersz peta ma gwiazdki (0..3) i
	polacz = { moze, potrzeba, maks }; o wszystkim decyduje serwer petów (Workspace/PetyProba), klient prosi tylko id.

	  M.prosba(polacz, powiedz)  — raz przy starcie: polacz(pet) woła serwer, powiedz(tekst) pisze komunikat okna
	  M.kafel(kafel, n)          — rząd n gwiazdek nad kafelkiem peta (obraz Kit.Kuznia.Gwiazdka); 0 chowa
	  M.karta(owned, p)          — przycisk MERGE w wierszu OWNED karty (zielony: można; szary „2/3”: brakuje kopii;
	                               ukryty przy maksimum gwiazdek); dwa kliknięcia — pierwsze pyta „SURE?”

	Łączenie: trzy kopie tego samego peta → +1 gwiazdka gatunku (zabiera dwie kopie), najwyżej trzy. Gwiazdki mnożą
	Rybki z zagrody (×1.6, ×2.4, ×3.5); premie do statystyk się nie zmieniają.
]]
local RS = game:GetService("ReplicatedStorage")

local Kit = require(RS:WaitForChild("Shared"):WaitForChild("CandyKit")) :: any

local M = {}

-- gwiazdka z kuźni (złota, 128×124); bez niej ikona gwiazdy z HUD — moduł nie może wywrócić okna Pawła
local function obrazGwiazdki(): string
	local k = Kit.Kuznia
	local g = if type(k) == "table" then k.Gwiazdka else nil
	if type(g) == "table" and type(g[1]) == "string" then
		return g[1]
	end
	local i = Kit.Ikona
	return if type(i) == "table" and type(i.Gwiazda) == "string" then i.Gwiazda else ""
end
local GWIAZDKA = obrazGwiazdki()
local POTWIERDZENIE_S = 3
local ZIELONY = Color3.fromHex("3FBF4A")
local SZARY = Color3.fromHex("A9B6C4")
local OBRYS = Color3.fromHex("100E14")
local LITERY = Font.new("rbxasset://fonts/families/LuckiestGuy.json")

local polaczFn: ((string) -> ())? = nil
local powiedzFn: ((string) -> ())? = nil
local biezacy: any = nil -- pet pokazany teraz na karcie (wiersz z serwera)
local potwierdzenie = { pet = "", do_ = 0 }

function M.prosba(polacz: (string) -> (), powiedz: (string) -> ())
	polaczFn = polacz
	powiedzFn = powiedz
end

------------------------------------------------------------------ gwiazdki nad kafelkiem
function M.kafel(kafel: Instance, n: any)
	local ile = if type(n) == "number" then math.clamp(math.floor(n), 0, 5) else 0
	local rzad = kafel:FindFirstChild("Gwiazdki") :: Frame?
	if ile == 0 then
		if rzad then
			rzad.Visible = false
		end
		return
	end
	if not rzad then
		local f = Instance.new("Frame")
		f.Name = "Gwiazdki"
		f.BackgroundTransparency = 1
		f.AnchorPoint = Vector2.new(0.5, 0.5)
		f.Position = UDim2.fromScale(0.5, 0.04)
		f.Size = UDim2.fromScale(0.95, 0.26)
		f.ZIndex = 9
		local l = Instance.new("UIListLayout")
		l.FillDirection = Enum.FillDirection.Horizontal
		l.HorizontalAlignment = Enum.HorizontalAlignment.Center
		l.VerticalAlignment = Enum.VerticalAlignment.Center
		l.SortOrder = Enum.SortOrder.Name
		l.Padding = UDim.new(-0.03, 0)
		l.Parent = f
		f.Parent = kafel
		rzad = f
	end
	local r = rzad :: Frame
	r.Visible = true
	for i = 1, 5 do
		local nazwa = "G" .. i
		local g = r:FindFirstChild(nazwa) :: ImageLabel?
		if i <= ile and not g then
			local im = Instance.new("ImageLabel")
			im.Name = nazwa
			im.BackgroundTransparency = 1
			im.Image = GWIAZDKA
			im.ScaleType = Enum.ScaleType.Fit
			im.SizeConstraint = Enum.SizeConstraint.RelativeYY
			im.Size = UDim2.fromScale(1, 1)
			im.ZIndex = 9
			im.Parent = r
			g = im
		end
		if g then
			g.Visible = i <= ile
		end
	end
end

------------------------------------------------------------------ przycisk MERGE na karcie
local function napisPrzycisku(b: TextButton)
	local p = biezacy
	local pol = p and p.polacz
	if not pol then
		return
	end
	if pol.moze then
		b.Text = if potwierdzenie.pet == p.pet and os.clock() < potwierdzenie.do_ then "SURE?" else "MERGE"
		b.BackgroundColor3 = ZIELONY
	else
		b.Text = string.format("%d/%d", math.min(p.kopie or 0, pol.potrzeba or 3), pol.potrzeba or 3)
		b.BackgroundColor3 = SZARY
	end
end

local function kliknij(b: TextButton)
	local p = biezacy
	local pol = p and p.polacz
	if not (p and pol) then
		return
	end
	if not pol.moze then
		if powiedzFn then
			powiedzFn(string.format("Merge needs %d copies of the same pet", pol.potrzeba or 3))
		end
		return
	end
	if potwierdzenie.pet == p.pet and os.clock() < potwierdzenie.do_ then
		potwierdzenie.do_ = 0
		if polaczFn then
			polaczFn(p.pet)
		end
		return
	end
	potwierdzenie.pet = p.pet
	potwierdzenie.do_ = os.clock() + POTWIERDZENIE_S
	napisPrzycisku(b)
	if powiedzFn then
		powiedzFn(string.format("Merge %d copies into one star pet? Tap again", pol.potrzeba or 3))
	end
	task.delay(POTWIERDZENIE_S + 0.05, function()
		if b.Parent then
			napisPrzycisku(b)
		end
	end)
end

local function przycisk(owned: Frame): TextButton
	local b = owned:FindFirstChild("MergeButton") :: TextButton?
	if b then
		return b
	end
	local nb = Instance.new("TextButton")
	nb.Name = "MergeButton"
	nb.AutoButtonColor = false
	nb.AnchorPoint = Vector2.new(1, 0.5)
	nb.Position = UDim2.fromScale(0.975, 0.5)
	nb.Size = UDim2.fromScale(0.36, 0.78)
	nb.BackgroundColor3 = ZIELONY
	nb.BorderSizePixel = 0
	nb.FontFace = LITERY
	nb.Text = "MERGE"
	nb.TextColor3 = Color3.new(1, 1, 1)
	nb.TextScaled = true
	nb.ZIndex = 6
	local r = Instance.new("UICorner")
	r.CornerRadius = UDim.new(0.5, 0)
	r.Parent = nb
	local ramka = Instance.new("UIStroke")
	ramka.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	ramka.Color = OBRYS
	ramka.Thickness = 2.5
	ramka.Parent = nb
	local obrys = Instance.new("UIStroke")
	obrys.ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual
	obrys.Color = OBRYS
	obrys.Thickness = 2
	obrys.Parent = nb
	local rozmiar = Instance.new("UITextSizeConstraint")
	rozmiar.MaxTextSize = 24
	rozmiar.MinTextSize = 8
	rozmiar.Parent = nb
	local odstep = Instance.new("UIPadding")
	odstep.PaddingTop = UDim.new(0.16, 0)
	odstep.PaddingBottom = UDim.new(0.12, 0)
	odstep.PaddingLeft = UDim.new(0.08, 0)
	odstep.PaddingRight = UDim.new(0.08, 0)
	odstep.Parent = nb
	local skala = Instance.new("UIScale")
	skala.Parent = nb
	nb.Activated:Connect(function()
		skala.Scale = 0.93
		game:GetService("TweenService"):Create(skala, TweenInfo.new(0.16, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
			{ Scale = 1 }):Play()
		kliknij(nb)
	end)
	nb.Parent = owned
	return nb
end

-- napisy OWNED: miejsce na przycisk po prawej (szerokość z pliku GUI Pawła zapamiętana przy pierwszym razie)
local function zwez(owned: Frame, waskie: boolean)
	for _, nazwa in { "Label", "Text" } do
		local t = owned:FindFirstChild(nazwa) :: TextLabel?
		if t then
			local pelna = t:GetAttribute("PelnaSzerokosc")
			if type(pelna) ~= "number" then
				pelna = t.Size.X.Scale
				t:SetAttribute("PelnaSzerokosc", pelna)
			end
			t.Size = UDim2.fromScale(if waskie then 0.56 else pelna :: number, t.Size.Y.Scale)
		end
	end
end

function M.karta(owned: Frame, p: any)
	biezacy = p
	local pol = p and p.polacz
	local b = owned:FindFirstChild("MergeButton") :: TextButton?
	if not pol or pol.maks then
		if b then
			b.Visible = false
		end
		zwez(owned, false)
		return
	end
	local nb = przycisk(owned)
	nb.Visible = true
	zwez(owned, true)
	napisPrzycisku(nb)
end

return M
