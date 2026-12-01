--[[
	OknoKuzniClient — okno kuźni (propozycja Pawła 1.12.2026, pytanie 145): wykuwanie przedmiotów ze składników.
	Projekt: B&C/Produkcja/Prompt dla agenta Karola — kuźnia i enchanter (2026-12-01).md.

	- Lewa strona: katalog WEAPONS / ARMOR — wszystkie przedmioty danego rodzaju; niezdobyte pod „?”, zdobyte w ramce
	  rzadkości, ułożone od Common do Unique.
	- Środek: sylwetka tego, co gracz kuje, cztery gniazda na składniki (stos do 4 sztuk, razem 4–16), wskaźnik
	  szczęścia, szanse rzadkości, przycisk FORGE i „?” z prawdziwymi szansami przy obecnym szczęściu.
	- Prawa strona: składniki gracza z wartością szczęścia; kliknięcie wrzuca sztukę, kliknięcie gniazda ją oddaje.
	- FORGE: uderzenia młota, bęben z rzadkościami, mocniejsza animacja przy Epic / Legendary / Unique, karta wyniku.
	- DANE TO ATRAPA (src/client/KuzniaAtrapa.luau): nic nie jest zapisywane ani dawane naprawdę — okno czeka na
	  serwer Karola. Okno zamyka tylko X. Otwieranie: HUDButtonPressed „Forge” (w Studio także klawisz K).
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")
local TS = game:GetService("TweenService")
local RunService = game:GetService("RunService")

local L = require(script.Parent:WaitForChild("OknaLosowania"))
local Dane = require(RS:WaitForChild("Shared"):WaitForChild("KuzniaDane"))
local Dostawca = require(script.Parent:WaitForChild("KuzniaAtrapa"))
local Menu = require(script.Parent:WaitForChild("MenuKolowe"))
local Icons, new, label = L.Icons, L.new, L.label

local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui"):WaitForChild("OknoKuzni")
local PLYTA_SLICE = Rect.new(70, 70, 869, 391)
local PLYTA = { image = Icons.KuzniaPlyta, slice = PLYTA_SLICE }
-- bęben kuźni z grafiki (tools/kuznia_assets.py → layout.json: okno w ułamkach, proporcje ramy)
local BEBEN = Icons.KuzniaBeben1 and { image = Icons.KuzniaBeben1, okno = { 0.0898, 0.309, 0.9092, 0.7901 }, proporcje = 1024 / 424 } or nil

gui.Enabled = false
gui:ClearAllChildren()
new("Frame", { Name = "Backdrop", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 0.45,
	BorderSizePixel = 0, Active = true }, gui)
local win = new("ImageLabel", { Name = "Okno", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.52), Size = UDim2.fromScale(0.94, 0.92),
	BackgroundTransparency = 1, Image = Icons.KuzniaOkno or "", ScaleType = Enum.ScaleType.Fit, Active = true }, gui)
new("UIAspectRatioConstraint", { AspectRatio = 1024 / 600 }, win)
local winScale = new("UIScale", {}, win)
-- warstwa scenki: na czas animacji kowala okno znika, a bęben i karta wyniku rysują się tutaj
local scena = new("Frame", { Name = "Scena", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 10 }, gui)
local function pokazOkno(widac: boolean)
	win.Visible = widac
	gui.Backdrop.Visible = widac
end
label(win, "FORGE", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.168), Size = UDim2.fromScale(0.13, 0.07), TextColor3 = L.GOLD, ZIndex = 3 }, 3)
local closeButton = new("ImageButton", { Name = "CloseButton", BackgroundTransparency = 1, Image = Icons.KuzniaX or "", ScaleType = Enum.ScaleType.Fit,
	AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.935, 0.19), Size = UDim2.fromScale(0.05, 0.085), ZIndex = 5 }, win)
L.pressable(closeButton)
-- wnętrze ramy (tools/kuznia_assets.py → layout.json), z marginesem
local inner = new("Frame", { Name = "Wnetrze", BackgroundTransparency = 1, Position = UDim2.fromScale(0.082, 0.235), Size = UDim2.fromScale(0.836, 0.625) }, win)

local function panel(x: number, w: number): GuiObject
	local p = L.plyta(inner, PLYTA, { Position = UDim2.fromScale(x, 0), Size = UDim2.fromScale(w, 1) })
	if p:IsA("ImageLabel") then
		p.SliceCenter = PLYTA_SLICE
	end
	return p
end
local left, mid, right = panel(0, 0.335), panel(0.345, 0.31), panel(0.665, 0.335)
left.Name, mid.Name, right.Name = "Lewy", "Srodek", "Prawy"

------------------------------------------------------------ stan okna
local rodzaj = "Weapon"
local zakladka = "Weapons"
local gniazda: { { id: string, ile: number }? } = {}
local stan: any = nil
local zajete = false

local function wsad(): { [string]: number }
	local w = {}
	for i = 1, Dane.SLOTY do
		local g = gniazda[i]
		if g then
			w[g.id] = (w[g.id] or 0) + g.ile
		end
	end
	return w
end

local toast = label(win, "", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.915), Size = UDim2.fromScale(0.5, 0.05),
	TextColor3 = Color3.fromRGB(255, 150, 130), TextTransparency = 1, ZIndex = 30 }, 3)
local toastStroke = toast:FindFirstChildOfClass("UIStroke") :: UIStroke
toastStroke.Transparency = 1
local toastId = 0
local function say(s: string)
	toastId += 1
	local my = toastId
	toast.Text, toast.TextTransparency, toastStroke.Transparency = s, 0, 0
	task.delay(2, function()
		if my == toastId then
			TS:Create(toast, TweenInfo.new(0.4), { TextTransparency = 1 }):Play()
			TS:Create(toastStroke, TweenInfo.new(0.4), { Transparency = 1 }):Play()
		end
	end)
end

------------------------------------------------------------ lewa strona: zakładki, filtry, katalog
local tabs: { [string]: any } = {}
for i, t in ipairs({ { "Weapons", "WEAPONS" }, { "Armor", "ARMOR" } }) do
	local b = new("ImageButton", { Name = "Tab" .. t[1], BackgroundTransparency = 1, Image = Icons.KuzniaTabOff or "", ScaleType = Enum.ScaleType.Fit,
		Position = UDim2.fromScale(0.05 + (i - 1) * 0.46, 0.035), Size = UDim2.fromScale(0.44, 0.115), ZIndex = 2 }, left)
	local tl = label(b, t[2], { Position = UDim2.fromScale(0.2, 0.32), Size = UDim2.fromScale(0.6, 0.34), ZIndex = 3 }, 2.5)
	L.pressable(b)
	tabs[t[1]] = { b = b, t = tl }
end
local filtry = new("Frame", { Name = "Filtry", BackgroundTransparency = 1, Position = UDim2.fromScale(0.03, 0.16), Size = UDim2.fromScale(0.94, 0.085) }, left)
new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0.006, 0), SortOrder = Enum.SortOrder.LayoutOrder,
	VerticalAlignment = Enum.VerticalAlignment.Center }, filtry)
local filtrBtn: { [string]: any } = {}
local katalog = new("ScrollingFrame", { Name = "Katalog", BackgroundTransparency = 1, BorderSizePixel = 0, Position = UDim2.fromScale(0.05, 0.175),
	Size = UDim2.fromScale(0.9, 0.775), CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y, ScrollBarThickness = 6,
	ScrollBarImageColor3 = Color3.fromRGB(255, 150, 60) }, left)
local katalogSiatka = new("UIGridLayout", { CellPadding = UDim2.fromOffset(6, 6), SortOrder = Enum.SortOrder.LayoutOrder }, katalog)
-- odstęp od krawędzi przewijanej listy: obwódki skrajnych kafli nie są ucinane
new("UIPadding", { PaddingLeft = UDim.new(0, 5), PaddingRight = UDim.new(0, 5), PaddingTop = UDim.new(0, 5), PaddingBottom = UDim.new(0, 5) }, katalog)

------------------------------------------------------------ środek: sylwetka, gniazda, szczęście, FORGE
local sylwetka = new("ImageLabel", { Name = "Sylwetka", BackgroundTransparency = 1, ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0.5, 0),
	Position = UDim2.fromScale(0.5, 0.045), Size = UDim2.fromScale(0.5, 0.3), ZIndex = 2 }, mid)
local sylScale = new("UIScale", {}, sylwetka)
local rodzajLbl = label(mid, "", { Position = UDim2.fromScale(0.1, 0.35), Size = UDim2.fromScale(0.8, 0.05), TextColor3 = Color3.fromRGB(255, 200, 150), ZIndex = 2 }, 2.5)
local gniazdaUI = {}
for i = 1, Dane.SLOTY do
	local b = new("ImageButton", { Name = "Gniazdo" .. i, BackgroundTransparency = 1, Image = Icons.KuzniaGniazdo or "", ScaleType = Enum.ScaleType.Fit,
		Position = UDim2.fromScale(0.06 + (i - 1) * 0.225, 0.415), Size = UDim2.fromScale(0.205, 0.17), ZIndex = 2 }, mid)
	new("UIAspectRatioConstraint", { AspectRatio = 1 }, b)
	local ik = new("ImageLabel", { BackgroundTransparency = 1, ScaleType = Enum.ScaleType.Fit, Position = UDim2.fromScale(0.2, 0.2), Size = UDim2.fromScale(0.6, 0.6), ZIndex = 3 }, b)
	local n = label(b, "", { Position = UDim2.fromScale(0.5, 0.58), Size = UDim2.fromScale(0.46, 0.36), ZIndex = 4 }, 2.5)
	gniazdaUI[i] = { b = b, ik = ik, n = n }
end
local pasek = new("ImageLabel", { Name = "Pasek", BackgroundTransparency = 1, Image = Icons.KuzniaPasek or "", ScaleType = Enum.ScaleType.Fit,
	AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.585), Size = UDim2.fromScale(0.96, 0.15), ZIndex = 2 }, mid)
new("UIAspectRatioConstraint", { AspectRatio = 940 / 241 }, pasek)
local pasekTlo = new("Frame", { BackgroundTransparency = 1, ClipsDescendants = true, Position = UDim2.fromScale(0.235, 0.3), Size = UDim2.fromScale(0.699, 0.36), ZIndex = 3 }, pasek)
-- koniczyna jeszcze raz NAD wypełnieniem (wycinek tej samej grafiki, co do piksela w tym samym miejscu): pasek postępu
-- rośnie pod ikoną i pod napisem, nigdy ich nie zakrywa (Paweł 1.12)
new("ImageLabel", { Name = "Koniczyna", BackgroundTransparency = 1, Image = Icons.KuzniaPasek or "", ImageRectOffset = Vector2.new(0, 0),
	ImageRectSize = Vector2.new(226, 241), ScaleType = Enum.ScaleType.Stretch, Size = UDim2.fromScale(226 / 940, 1), ZIndex = 5 }, pasek)
local pasekFill = new("Frame", { BorderSizePixel = 0, BackgroundColor3 = Color3.fromRGB(120, 230, 90), Size = UDim2.fromScale(0, 1), ZIndex = 3 }, pasekTlo)
new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, pasekFill)
new("UIGradient", { Color = ColorSequence.new(Color3.fromRGB(90, 230, 70), Color3.fromRGB(255, 232, 80)) }, pasekFill)
for _, prog in ipairs(Dane.ProgiSzczescia) do -- progi tabeli szans (16, 48, 96, 192)
	new("Frame", { BorderSizePixel = 0, BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 0.55, AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromScale(prog / Dane.SZCZESCIE_MAKS, 0), Size = UDim2.new(0, 2, 1, 0), ZIndex = 4 }, pasekTlo)
end
local pasekLbl = label(pasek, "LUCK 0", { Position = UDim2.fromScale(0.3, 0.27), Size = UDim2.fromScale(0.56, 0.42), ZIndex = 6 }, 3)
local szanseRow = new("Frame", { Name = "Szanse", BackgroundTransparency = 1, Position = UDim2.fromScale(0.05, 0.737), Size = UDim2.fromScale(0.9, 0.052) }, mid)
local szanseLbl: { [string]: TextLabel } = {}
for i, r in ipairs(Dane.Rzadkosci) do
	local f = new("Frame", { BackgroundColor3 = r.kolor, BorderSizePixel = 0, Position = UDim2.fromScale((i - 1) * 0.25 + 0.005, 0), Size = UDim2.fromScale(0.24, 1), ZIndex = 2 }, szanseRow)
	new("UICorner", { CornerRadius = UDim.new(0.3, 0) }, f)
	new("UIStroke", { Color = L.INK, Thickness = 2 }, f)
	szanseLbl[r.id] = label(f, "", { Position = UDim2.fromScale(0.06, 0.14), Size = UDim2.fromScale(0.88, 0.72), ZIndex = 3 }, 2)
end
local forgeBtn = new("ImageButton", { Name = "Forge", BackgroundTransparency = 1, Image = Icons.KuzniaForgeOff or "", ScaleType = Enum.ScaleType.Fit,
	AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.42, 0.955), Size = UDim2.fromScale(0.56, 0.122), ZIndex = 2 }, mid)
local forgeLbl = label(forgeBtn, "FORGE", { Position = UDim2.fromScale(0.38, 0.3), Size = UDim2.fromScale(0.46, 0.38), ZIndex = 3 }, 3)
L.pressable(forgeBtn)
local pytajnik = new("ImageButton", { Name = "Pytajnik", BackgroundTransparency = 1, Image = Icons.KuzniaPytajnik or "", ScaleType = Enum.ScaleType.Fit,
	AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.85, 0.948), Size = UDim2.fromScale(0.14, 0.112), ZIndex = 2 }, mid)
L.pressable(pytajnik)
local licznik = label(mid, "0/16", { Position = UDim2.fromScale(0.25, 0.795), Size = UDim2.fromScale(0.5, 0.034), TextColor3 = Color3.fromRGB(200, 200, 210), ZIndex = 2 }, 2)

------------------------------------------------------------ prawa strona: składniki
label(right, "LOOT", { Position = UDim2.fromScale(0.2, 0.04), Size = UDim2.fromScale(0.6, 0.075), TextColor3 = L.GOLD, ZIndex = 2 }, 3)
local lup = new("ScrollingFrame", { Name = "Lup", BackgroundTransparency = 1, BorderSizePixel = 0, Position = UDim2.fromScale(0.05, 0.14),
	Size = UDim2.fromScale(0.9, 0.81), CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y, ScrollBarThickness = 6,
	ScrollBarImageColor3 = Color3.fromRGB(255, 150, 60) }, right)
local lupSiatka = new("UIGridLayout", { CellPadding = UDim2.fromOffset(6, 6), SortOrder = Enum.SortOrder.LayoutOrder }, lup)
new("UIPadding", { PaddingLeft = UDim.new(0, 5), PaddingRight = UDim.new(0, 5), PaddingTop = UDim.new(0, 5), PaddingBottom = UDim.new(0, 5) }, lup)

local function ulozSiatki()
	local a = (katalog.AbsoluteWindowSize.X - 6 * 3 - 20) / 4
	if a > 0 then
		katalogSiatka.CellSize = UDim2.fromOffset(a, a)
	end
	local b = (lup.AbsoluteWindowSize.X - 6 * 2 - 20) / 3
	if b > 0 then
		lupSiatka.CellSize = UDim2.fromOffset(b, b)
	end
end
katalog:GetPropertyChangedSignal("AbsoluteWindowSize"):Connect(ulozSiatki)

------------------------------------------------------------ rysowanie
local function rysujSrodek()
	local w = wsad()
	local szczescie, sztuk = Dane.szczescieWsadu(w)
	local szanse = Dane.szanse(szczescie)
	for i = 1, Dane.SLOTY do
		local g, ui = gniazda[i], gniazdaUI[i]
		local s = g and Dane.SkladnikPoId[g.id]
		ui.ik.Image = s and (Icons[s.ikona] or "") or ""
		ui.n.Text = g and ("x" .. g.ile) or ""
	end
	TS:Create(pasekFill, L.QUICK, { Size = UDim2.fromScale(math.clamp(szczescie / Dane.SZCZESCIE_MAKS, 0, 1), 1) }):Play()
	pasekLbl.Text = "LUCK " .. szczescie .. " / " .. Dane.SZCZESCIE_MAKS
	for _, r in ipairs(Dane.Rzadkosci) do
		local p = szanse[r.id] * 100
		szanseLbl[r.id].Text = string.format(p >= 10 and "%.0f%%" or (p >= 1 and "%.1f%%" or "%.2f%%"), p)
	end
	licznik.Text = string.format("%d/%d  (MIN %d)", sztuk, Dane.MAX, Dane.MIN)
	forgeBtn.Image = (sztuk >= Dane.MIN and Icons.KuzniaForge or Icons.KuzniaForgeOff) or ""
	forgeLbl.TextColor3 = sztuk >= Dane.MIN and Color3.new(1, 1, 1) or Color3.fromRGB(190, 190, 190)
	local r = Dane.RodzajPoId[rodzaj]
	sylwetka.Image = Icons[r.sylwetka] or ""
	rodzajLbl.Text = "FORGING: RANDOM " .. r.nazwa
end

local function rysujListy()
	stan = Dostawca.stan()
	for _, c in ipairs(katalog:GetChildren()) do
		if c:IsA("GuiObject") then
			c:Destroy()
		end
	end
	for _, c in ipairs(lup:GetChildren()) do
		if c:IsA("GuiObject") then
			c:Destroy()
		end
	end
	-- katalog rodzaju, krainami (Las → Bagno → Dżungla). Rzadkość losuje się dla egzemplarza (D-194), więc niezdobyty
	-- przedmiot nie ma własnej rzadkości: kafel pokazuje jego kontur pod pytajnikiem w obwódce krainy; zdobyty —
	-- ikonę na tle najlepszej wykutej rzadkości (w krainie ułożone od Common do Legendary, niezdobyte na końcu).
	for i, p in ipairs(stan.katalog) do
		if p.rodzaj == rodzaj then
			local kr = Dane.KrainaPoId[p.kraina]
			local st = p.odkryty and Dane.StopienRzadkosci[p.rzadkosc] or 9
			local kolej = (Dane.NrKrainy[p.kraina] or 9) * 100000 + st * 1000 + i
			if p.odkryty then
				-- zdobyty: ikona w ozdobnej ramce najlepszej wykutej rzadkości
				L.ramkaPrzedmiotu(katalog, p.rzadkosc, Dane.RzadkoscPoId[p.rzadkosc].kolor, p.ikona, { Name = p.id, LayoutOrder = kolej })
			else
				local t = new("Frame", { Name = p.id, BorderSizePixel = 0, LayoutOrder = kolej, BackgroundColor3 = Color3.fromRGB(58, 54, 66) }, katalog)
				new("UICorner", { CornerRadius = UDim.new(0.14, 0) }, t)
				new("UIStroke", { Color = kr and kr.kolor or L.INK, Thickness = 3 }, t)
				new("ImageLabel", { BackgroundTransparency = 1, Image = p.ikona or "", ScaleType = Enum.ScaleType.Fit, Position = UDim2.fromScale(0.08, 0.08),
					Size = UDim2.fromScale(0.84, 0.84), ImageColor3 = Color3.fromRGB(8, 8, 14), ImageTransparency = 0.3, ZIndex = 2 }, t)
				label(t, "?", { Position = UDim2.fromScale(0.25, 0.2), Size = UDim2.fromScale(0.5, 0.6), TextColor3 = Color3.fromRGB(225, 228, 240), ZIndex = 3 }, 3)
			end
		end
	end
	for i, s in ipairs(stan.skladniki) do
		local b = new("TextButton", { Name = s.id, Text = "", AutoButtonColor = false, BackgroundColor3 = Color3.fromRGB(44, 38, 40), BorderSizePixel = 0,
			LayoutOrder = i, BackgroundTransparency = s.ile > 0 and 0 or 0.5 }, lup)
		new("UICorner", { CornerRadius = UDim.new(0.14, 0) }, b)
		new("UIStroke", { Color = Dane.KolorRangi[s.ranga] or L.INK, Thickness = 3, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, b)
		new("ImageLabel", { BackgroundTransparency = 1, Image = Icons[s.ikona] or "", ScaleType = Enum.ScaleType.Fit, Position = UDim2.fromScale(0.14, 0.12),
			Size = UDim2.fromScale(0.72, 0.72), ImageTransparency = s.ile > 0 and 0 or 0.6, ZIndex = 2 }, b)
		label(b, "x" .. s.ile, { Position = UDim2.fromScale(0.45, 0.68), Size = UDim2.fromScale(0.52, 0.28), TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 3 }, 2.5)
		label(b, "+" .. s.szczescie, { Position = UDim2.fromScale(0.05, 0.04), Size = UDim2.fromScale(0.5, 0.26), TextXAlignment = Enum.TextXAlignment.Left,
			TextColor3 = Color3.fromRGB(140, 240, 110), ZIndex = 3 }, 2.5)
		L.pressable(b)
		b.Activated:Connect(function()
			if zajete then
				return
			end
			-- ile sztuk tego składnika leży już w gniazdach
			local w = wsad()
			local _, sztuk = Dane.szczescieWsadu(w)
			if s.ile - (w[s.id] or 0) <= 0 then
				return say("No more " .. s.nazwa)
			end
			if sztuk >= Dane.MAX then
				return say("Max " .. Dane.MAX .. " ingredients")
			end
			local cel: number? = nil
			for k = 1, Dane.SLOTY do
				local g = gniazda[k]
				if g and g.id == s.id and g.ile < Dane.NA_SLOT then
					cel = k
					break
				end
			end
			if not cel then
				for k = 1, Dane.SLOTY do
					if not gniazda[k] then
						cel = k
						break
					end
				end
			end
			if not cel then
				return say("All four slots are taken")
			end
			local g = gniazda[cel]
			if g then
				g.ile += 1
			else
				gniazda[cel] = { id = s.id, ile = 1 }
			end
			L.sound("tick", 0.3, 1.1 + sztuk * 0.03)
			rysujSrodek()
		end)
	end
	for id, f in pairs(filtrBtn) do
		f.b.Image = (id == rodzaj and Icons.KuzniaTabOn or Icons.KuzniaTabOff) or ""
		f.t.TextColor3 = id == rodzaj and Color3.new(1, 1, 1) or Color3.fromRGB(200, 196, 196)
	end
	filtry.Visible = false -- 1.12 noc: rodzaj zbroi wybiera się z menu kołowego przy zakładce ARMOR
	tabs.Armor.t.Text = zakladka == "Armor" and Dane.RodzajPoId[rodzaj].skrot or "ARMOR"
	for id, t in pairs(tabs) do
		t.b.Image = (id == zakladka and Icons.KuzniaTabOn or Icons.KuzniaTabOff) or ""
	end
	ulozSiatki()
	rysujSrodek()
end

for i, r in ipairs(Dane.Rodzaje) do
	if r.zakladka == "Armor" then
		local f = new("ImageButton", { Name = "Tab" .. r.id, BackgroundTransparency = 1, Image = Icons.KuzniaTabOff or "", ScaleType = Enum.ScaleType.Stretch,
			Size = UDim2.fromScale(0.19, 1), LayoutOrder = i }, filtry)
		local ft = label(f, r.skrot, { Position = UDim2.fromScale(0.16, 0.32), Size = UDim2.fromScale(0.68, 0.36), ZIndex = 2 }, 2)
		L.pressable(f)
		filtrBtn[r.id] = { b = f, t = ft }
		f.Activated:Connect(function()
			rodzaj = r.id
			rysujListy()
		end)
	end
end
for id, t in pairs(tabs) do
	t.b.Activated:Connect(function()
		if zajete then
			return
		end
		if id == "Weapons" then
			zakladka, rodzaj = "Weapons", "Weapon"
			rysujListy()
			return
		end
		-- ARMOR: menu kołowe wokół zakładki — pole na każdy rodzaj zbroi, z ikoną prawdziwego przedmiotu tego rodzaju
		local pola = {}
		for _, r in ipairs(Dane.Rodzaje) do
			if r.zakladka == "Armor" then
				local ikona = Icons[r.sylwetka]
				for _, p in ipairs(stan and stan.katalog or {}) do
					if p.rodzaj == r.id and p.ikona then
						ikona = p.ikona
						break
					end
				end
				table.insert(pola, { ikona = ikona, napis = r.skrot, onClick = function()
					zakladka, rodzaj = "Armor", r.id
					rysujListy()
				end })
			end
		end
		Menu.otworz({ przy = t.b, pierscien = Icons.MenuPierscienKuznia, pola = pola })
	end)
end
for i, ui in ipairs(gniazdaUI) do
	L.pressable(ui.b)
	ui.b.Activated:Connect(function()
		local g = gniazda[i]
		if g and not zajete then
			g.ile -= 1
			if g.ile <= 0 then
				gniazda[i] = nil
			end
			rysujSrodek()
		end
	end)
end

------------------------------------------------------------ „?”: prawdziwe szanse przy obecnym szczęściu
pytajnik.Activated:Connect(function()
	local szczescie = Dane.szczescieWsadu(wsad())
	local szanse = Dane.szanse(szczescie)
	local ile = 0
	for _, p in ipairs(stan.katalog) do
		if p.rodzaj == rodzaj then
			ile += 1
		end
	end
	local wiersze = { { tekst = "RARITY OF THE FORGED ITEM", kolor = L.GOLD } }
	for _, r in ipairs(Dane.Rzadkosci) do
		table.insert(wiersze, { tekst = r.nazwa, procent = szanse[r.id], kolor = r.kolor })
	end
	if ile > 0 then
		table.insert(wiersze, { tekst = string.format("WHICH %s (%d IN THE POOL)", Dane.RodzajPoId[rodzaj].nazwa, ile), kolor = L.GOLD })
		table.insert(wiersze, { tekst = "ONE CHOSEN ITEM", procent = 1 / ile })
		table.insert(wiersze, { tekst = "CHOSEN ITEM AS EPIC OR BETTER", procent = (szanse.Epic + szanse.Legendary) / ile, kolor = Dane.RzadkoscPoId.Epic.kolor })
		table.insert(wiersze, { tekst = "CHOSEN ITEM AS LEGENDARY", procent = szanse.Legendary / ile, kolor = Dane.RzadkoscPoId.Legendary.kolor })
	end
	table.insert(wiersze, { tekst = "LOOT LUCK: MONSTER +1, RARE MONSTER +4, GUARDIAN +12", kolor = Color3.fromRGB(190, 190, 205) })
	L.tabelaSzans(win, PLYTA, "REAL ODDS  ·  LUCK " .. szczescie, wiersze)
end)

------------------------------------------------------------ FORGE
forgeBtn.Activated:Connect(function()
	if zajete then
		return
	end
	local _, sztuk = Dane.szczescieWsadu(wsad())
	if sztuk < Dane.MIN then
		return say("Add at least " .. Dane.MIN .. " ingredients")
	end
	local w = Dostawca.wykuj(rodzaj, wsad())
	if not w.ok then
		return say(w.tekst or "Cannot forge")
	end
	zajete = true
	gniazda = {}
	rysujSrodek()
	-- SCENKA: okno znika, w świecie gra animacja kowala (Karol — sygnał ScenkaLosowania), bęben kręci się z boku
	pokazOkno(false)
	L.scenka("start", "kuznia", { czas = L.CZAS_BEBNA, rodzaj = rodzaj })
	task.spawn(function() -- uderzenia młota: dźwięk zastępczy, dopóki nie ma animacji kowala
		for i = 1, 5 do
			L.sound("hit", 0.45, 0.9 + i * 0.05)
			task.wait(0.5)
		end
	end)
	local pula = {}
	for _, r in ipairs(Dane.Rzadkosci) do
		table.insert(pula, { id = r.id, tekst = r.nazwa, kolor = r.kolor, plyta = Icons["LosPlyta" .. r.id] })
	end
	local pola, wynik = L.polaBebna(pula, w.szanse, w.przedmiot.rzadkosc, 26)
	L.beben(scena, BEBEN, pola, wynik, function()
		local r = Dane.RzadkoscPoId[w.przedmiot.rzadkosc]
		local stopien = Dane.StopienRzadkosci[r.id]
		L.rzadkieTrafienie(scena, r.kolor, r.nazwa .. "!", stopien, true)
		task.delay(stopien >= 3 and 1.1 or 0.25, function()
			local linie = {}
			for _, s in ipairs(w.przedmiot.statystyki) do
				table.insert(linie, "+" .. s.wartosc .. " " .. s.nazwa)
			end
			if w.nowy then
				table.insert(linie, "NEW IN YOUR CATALOG!")
			end
			L.karta(scena, PLYTA, { ikona = w.przedmiot.ikona, nazwa = string.upper(w.przedmiot.nazwa), podtytul = r.nazwa, kolor = r.kolor, rzadkosc = r.id, linie = linie }, function()
				L.scenka("koniec", "kuznia")
				zajete = false
				pokazOkno(true)
				rysujListy()
			end)
		end)
	end, { scenka = true })
end)

------------------------------------------------------------ otwieranie i zamykanie (tylko X)
local function open()
	gui.Enabled = true
	winScale.Scale = 0.8
	TS:Create(winScale, L.POP, { Scale = 1 }):Play()
	rysujListy()
end
local function close()
	if not zajete then
		gui.Enabled = false
	end
end
closeButton.Activated:Connect(close)
task.spawn(function()
	local e = RS:WaitForChild("HUDButtonPressed", 120)
	if e and e:IsA("BindableEvent") then
		e.Event:Connect(function(name)
			if name == "Forge" then
				if gui.Enabled then
					close()
				else
					open()
				end
			end
		end)
	end
end)
if RunService:IsStudio() then
	UIS.InputBegan:Connect(function(input, processed)
		if not processed and input.KeyCode == Enum.KeyCode.K then
			if gui.Enabled then
				close()
			else
				open()
			end
		end
	end)
end
