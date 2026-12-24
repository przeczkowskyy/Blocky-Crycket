--!strict
--[[
	RaportZagrodyClient — okno „WELCOME BACK!” po zalogowaniu: ile Rybek zebrały pety w zagrodzie, gdy gracza nie było
	(Paweł 22.12.2026: „Raport zbiorów petów po zalogowaniu”; dochód poza grą: D-286).

	Rybki dolicza serwer przy wejściu (swiat/pety_proba, dochodPozaGra) — okno niczego nie wypłaca, tylko pokazuje.
	Raport przychodzi w atrybucie gracza „RaportZagrody” (tekst: znacznik|wypłata|przerwa s|limit h|1 = limit można
	podnieść|pet,rzadkość,gwiazdki,Rybki;…). Serwer ustawia go tylko po dłuższej przerwie (zagroda.offline.okno_od_s); po krótszej
	zostaje napis „While you were away…”. Okno otwiera się samo, gdy gracz ma wolny ekran: nie w poradniku, walce ani
	scence i nie przy innym oknie. Liczby skrótem (D-252).
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")

local Shared = RS:WaitForChild("Shared")
local Kit = require(Shared:WaitForChild("CandyKit")) :: any
local IkonyPetow = require(Shared:WaitForChild("IkonyPetow")) :: any
local Liczby = require(Shared:WaitForChild("Liczby")) :: any
local CandyOkno = require(Shared:WaitForChild("CandyOkno")) :: any
local Rama = require(script.Parent:WaitForChild("CandyRama")) :: any
local okG, Gwiazdki = pcall(require, script.Parent:WaitForChild("GwiazdkiPetow"))

local ATRYBUT = "RaportZagrody"
local SPOKOJ_S = 1.5 -- tyle ekran ma być wolny, zanim okno się otworzy
local RZADKOSC = { pospolity = "common", zwykly = "uncommon", rzadki = "rare", epicki = "epic", legendarny = "legendary", unikat = "unique" }
local SRODEK = Vector2.new(0.5, 0.5)

local player = Players.LocalPlayer
local pg = player:WaitForChild("PlayerGui")
local new, napis, tresc, plytka = Rama.new, Rama.napis, Rama.tresc, Rama.plytka

local gui = new("ScreenGui", { Name = "RaportZagrody", ResetOnSpawn = false, IgnoreGuiInset = true, Enabled = false,
	ZIndexBehavior = Enum.ZIndexBehavior.Sibling, DisplayOrder = 27 }, pg)
local r = Rama.zbuduj(gui, { tytul = "WELCOME BACK!" })
local W = r.wnetrze
local S = Kit.Okna.Sklep
local SZER = W.Size.X.Offset
local SX = SZER / 2

local podtytul = tresc(W, "", { Name = "Away", AnchorPoint = SRODEK, Position = UDim2.fromOffset(SX, 62), Size = UDim2.fromOffset(SZER - 80, 60), ZIndex = 4 }, 50)
local rzad = new("Frame", { Name = "Pets", AnchorPoint = SRODEK, Position = UDim2.fromOffset(SX, 250), Size = UDim2.fromOffset(SZER - 40, 290),
	BackgroundTransparency = 1, ZIndex = 3 }, W)
new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center,
	VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 36), SortOrder = Enum.SortOrder.LayoutOrder }, rzad)
local suma = new("Frame", { Name = "Total", AnchorPoint = SRODEK, Position = UDim2.fromOffset(SX, 462), Size = UDim2.fromOffset(700, 110),
	BackgroundTransparency = 1, ZIndex = 3 }, W)
new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center,
	VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 14), SortOrder = Enum.SortOrder.LayoutOrder }, suma)
local liczbaSumy = napis(suma, "", { Name = "Amount", Size = UDim2.fromOffset(0, 100), AutomaticSize = Enum.AutomaticSize.X, TextScaled = false,
	TextSize = 96, TextColor3 = Color3.fromRGB(255, 214, 64), LayoutOrder = 1, ZIndex = 4 }, 96, 6)
new("ImageLabel", { Name = "Fish", BackgroundTransparency = 1, Image = Kit.Menu.Rybka, ScaleType = Enum.ScaleType.Fit,
	Size = UDim2.fromOffset(120, 100), LayoutOrder = 2, ZIndex = 4 }, suma)
local rada = tresc(W, "", { Name = "Hint", AnchorPoint = SRODEK, Position = UDim2.fromOffset(SX, 552), Size = UDim2.fromOffset(SZER - 80, 46),
	TextColor3 = Rama.NIEB_TXT, ZIndex = 4 }, 40)
local guzik = plytka(W, S.Kup, { Name = "Nice", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -8), Size = UDim2.fromOffset(400, 112), ZIndex = 4 },
	nil, 112 / S.Kup[3], "ImageButton")
napis(guzik, "NICE!", { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(340, 56), ZIndex = 5 }, 50)
Rama.sprezyna(guzik)
guzik.Activated:Connect(function()
	r.zamknij()
end)

local function czas(sek: number): string
	local m = math.max(1, math.floor(sek / 60))
	if m >= 2880 then
		return string.format("%d days", m // 1440)
	elseif m >= 60 then
		return if m % 60 == 0 then string.format("%dh", m // 60) else string.format("%dh %dm", m // 60, m % 60)
	end
	return string.format("%dm", m)
end

local function rysuj(d: any)
	podtytul.Text = "Your pets caught fish for you while you were away (" .. czas(d.przerwa) .. ")"
	for _, c in rzad:GetChildren() do
		if c:IsA("GuiObject") then
			c:Destroy()
		end
	end
	for i, p in ipairs(d.pety) do
		local k = new("Frame", { Name = "Pet" .. i, Size = UDim2.fromOffset(210, 280), BackgroundTransparency = 1, LayoutOrder = i, ZIndex = 3 }, rzad)
		local kafel = new("Frame", { Name = "Tile", Size = UDim2.fromOffset(200, 200), Position = UDim2.fromOffset(5, 14), BackgroundTransparency = 1, ZIndex = 3 }, k)
		new("ImageLabel", { Name = "Frame", BackgroundTransparency = 1, Image = Kit.Ramka[RZADKOSC[p.rzadkosc] or "common"], Size = UDim2.fromScale(1, 1),
			ScaleType = Enum.ScaleType.Fit, ZIndex = 3 }, kafel)
		new("ImageLabel", { Name = "Icon", BackgroundTransparency = 1, Image = IkonyPetow[p.pet] or "", AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromScale(0.78, 0.78), ScaleType = Enum.ScaleType.Fit, ZIndex = 4 }, kafel)
		if okG and type(Gwiazdki) == "table" then
			(Gwiazdki :: any).kafel(kafel, p.gwiazdki)
		end
		napis(k, "+" .. Liczby.skrot(p.ile), { Name = "Fish", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 1), Size = UDim2.new(1, 0, 0, 60), ZIndex = 5 }, 50)
	end
	liczbaSumy.Text = "+" .. Liczby.skrot(d.ile)
	-- przerwa dłuższa niż limit: powiedz, czemu nie więcej i co z tym zrobić (węzeł SLEEPY PEN)
	rada.Text = if d.przerwa <= d.maks_h * 3600 then "Already added to your fish"
		elseif d.wiecej then string.format("Pets fish for up to %gh. Get SLEEPY PEN in SKILLS for more!", d.maks_h)
		else string.format("Pets fish for up to %gh", d.maks_h)
end

local function wolnyEkran(): boolean
	local hud = pg:FindFirstChild("HUD")
	if not (hud and hud:IsA("ScreenGui") and hud.Enabled) or player:GetAttribute("LoadingDone") ~= true
		or player:GetAttribute("PoradnikTrwa") == true or player:GetAttribute("BlokadaWalki") == true then
		return false
	end
	local kamera = workspace.CurrentCamera
	if not kamera or kamera.CameraType ~= Enum.CameraType.Custom then
		return false -- scenka albo przelot
	end
	for _, n in { "EquipmentPanel", "OknoPetow", "SkillTree" } do -- okna bez ramy CandyRama
		local g = pg:FindFirstChild(n)
		if g and g:IsA("ScreenGui") and g.Enabled then
			return false
		end
	end
	for _, g in ipairs(pg:GetChildren()) do
		if g:IsA("ScreenGui") and g ~= gui and g.Enabled and g:FindFirstChild("Backdrop") and g:FindFirstChild("Holder") then
			return false
		end
	end
	return true
end

local function czytaj(t: string): any
	local w = string.split(t, "|")
	local d = { ile = tonumber(w[2]), przerwa = tonumber(w[3]), maks_h = tonumber(w[4]), wiecej = w[5] == "1", pety = {} :: { any } }
	if not (d.ile and d.przerwa and d.maks_h and w[6]) or d.ile < 1 then
		return nil
	end
	for _, x in string.split(w[6], ";") do
		local p = string.split(x, ",")
		if tonumber(p[4]) then
			table.insert(d.pety, { pet = p[1], rzadkosc = p[2], gwiazdki = tonumber(p[3]) or 0, ile = tonumber(p[4]) })
		end
	end
	return d
end

local nr = 0
local function przyszedl()
	local t = player:GetAttribute(ATRYBUT)
	if type(t) ~= "string" then
		return
	end
	local d = czytaj(t)
	if not d then
		return
	end
	nr += 1
	local moj = nr
	rysuj(d)
	local od: number? = nil
	while nr == moj do
		if wolnyEkran() then
			od = od or os.clock()
			if os.clock() - (od :: number) >= SPOKOJ_S then
				r.zamknijPrzycisk.Size = if CandyOkno.telefon() then UDim2.fromOffset(112, 112) else UDim2.fromOffset(96, 96)
				r.otworz()
				return
			end
		else
			od = nil
		end
		task.wait(0.3)
	end
end
player:GetAttributeChangedSignal(ATRYBUT):Connect(przyszedl)
task.spawn(przyszedl)

-- przycisk HUD otwiera swoje okno: raport ustępuje
task.spawn(function()
	local e = RS:WaitForChild("HUDButtonPressed", 120)
	if e and e:IsA("BindableEvent") then
		e.Event:Connect(function()
			if r.otwarte() then
				r.zamknij()
			end
		end)
	end
end)
