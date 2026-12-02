--[[
	SklepRobuxClient — okno sklepu Robux (D-202, Paweł 30.11.2026): handlarz rozpościera płaszcz, podszewka płaszcza
	jest oknem. Projekt: B&C/UI/Okno sklepu Robux (propozycja).md; oferta: ReplicatedStorage.Shared.SklepRobuxDane.

	- Okno buduje ten skrypt (ScreenGui „SklepRobux” z src/gui/SklepRobux.model.json jest pustą powłoką).
	- Otwieranie: przycisk „Shop” w HUD (ReplicatedStorage.HUDButtonPressed); docelowo także E przy wagonie handlarza.
	- JEDNA przewijana lista z sekcjami; zakładki BUNDLES / PASSES / GEMS nie przełączają widoku, tylko przewijają
	  listę do swojej sekcji, a przy przewijaniu podświetla się zakładka sekcji, która jest na górze.
	- Zakup: oferta to na razie atrapy (produkt = 0) — przycisk pokazuje napis handlarza. Prawdziwy zakup dojdzie
	  razem z serwerem (ProcessReceipt); ten skrypt sam niczego nie sprzedaje.
]]

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")
local TS = game:GetService("TweenService")

local Shared = RS:WaitForChild("Shared")
local Dane = require(Shared:WaitForChild("SklepRobuxDane"))
local Icons = require(Shared:WaitForChild("SkillTreeIcons"))

local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui"):WaitForChild("SklepRobux")

local INK = Color3.fromRGB(20, 14, 18)
local GOLD = Color3.fromRGB(255, 226, 96)
local FONT = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local QUICK = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local POP = TweenInfo.new(0.34, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
-- podszewka płaszcza w ułamkach grafiki okna (tools/drzewko_sklep_assets.py → layout.json), z małym marginesem
local LX0, LY0, LX1, LY1 = 0.088, 0.14, 0.648, 0.868
local KOLUMNY = 3

local function new(class: string, props: { [string]: any }, parent: Instance?): any
	local o = Instance.new(class)
	for k, v in pairs(props) do
		(o :: any)[k] = v
	end
	o.Parent = parent
	return o
end

local function label(parent: Instance, s: string, props: { [string]: any }, stroke: number?): TextLabel
	local t = new("TextLabel", { BackgroundTransparency = 1, FontFace = FONT, Text = s, TextColor3 = Color3.new(1, 1, 1),
		TextScaled = true, Active = false }, nil)
	for k, v in pairs(props) do
		(t :: any)[k] = v
	end
	new("UIStroke", { Color = INK, Thickness = stroke or 2.5, LineJoinMode = Enum.LineJoinMode.Round }, t)
	t.Parent = parent
	return t
end

local function pressable(b: GuiButton)
	local sc = new("UIScale", {}, b)
	b.MouseEnter:Connect(function()
		TS:Create(sc, QUICK, { Scale = 1.05 }):Play()
	end)
	b.MouseLeave:Connect(function()
		TS:Create(sc, QUICK, { Scale = 1 }):Play()
	end)
	b.MouseButton1Down:Connect(function()
		TS:Create(sc, QUICK, { Scale = 0.95 }):Play()
	end)
	b.MouseButton1Up:Connect(function()
		TS:Create(sc, QUICK, { Scale = 1.05 }):Play()
	end)
end

------------------------------------------------------------ okno
gui.Enabled = false
gui:ClearAllChildren()

local backdrop = new("TextButton", { Name = "Backdrop", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(0, 0, 0),
	BackgroundTransparency = 0.45, Text = "", AutoButtonColor = false, BorderSizePixel = 0 }, gui)
backdrop:SetAttribute("BezDzwieku", true)

local win = new("ImageLabel", { Name = "Okno", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.53),
	Size = UDim2.fromScale(0.9, 0.88), BackgroundTransparency = 1, Image = Icons.SklepHandlarzOkno or "", ScaleType = Enum.ScaleType.Fit,
	Active = true }, gui)
new("UIAspectRatioConstraint", { AspectRatio = 1024 / 551 }, win)
local winScale = new("UIScale", {}, win)

local LW, LH = LX1 - LX0, LY1 - LY0
local lining = new("Frame", { Name = "Podszewka", BackgroundTransparency = 1, Position = UDim2.fromScale(LX0, LY0), Size = UDim2.fromScale(LW, LH) }, win)

-- szyld z napisem (napis jest w grafice — wyraźna prośba Pawła): wisi na górnej krawędzi płaszcza
local szyld = new("ImageLabel", { Name = "Szyld", BackgroundTransparency = 1, Image = Icons.SklepSzyld or "", ScaleType = Enum.ScaleType.Fit,
	AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, -0.04), Size = UDim2.fromScale(0.78, 0.3), ZIndex = 6 }, lining)
new("UIAspectRatioConstraint", { AspectRatio = 1024 / 207 }, szyld)

local closeButton = new("ImageButton", { Name = "CloseButton", BackgroundTransparency = 1, Image = Icons.SklepX or "", ScaleType = Enum.ScaleType.Fit,
	AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0.115), Size = UDim2.fromScale(0.075, 0.12), ZIndex = 6 }, lining)
pressable(closeButton)

-- zakładki kategorii
local tabsRow = new("Frame", { Name = "Tabs", BackgroundTransparency = 1, Position = UDim2.fromScale(0, 0.11), Size = UDim2.fromScale(0.86, 0.13) }, lining)
new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0.012, 0), SortOrder = Enum.SortOrder.LayoutOrder,
	VerticalAlignment = Enum.VerticalAlignment.Center }, tabsRow)
local tabs: { [string]: any } = {}

local list = new("ScrollingFrame", { Name = "Lista", BackgroundTransparency = 1, BorderSizePixel = 0, Position = UDim2.fromScale(0, 0.265),
	Size = UDim2.fromScale(1, 0.735), CanvasSize = UDim2.new(0, 0, 0, 0), AutomaticCanvasSize = Enum.AutomaticSize.Y,
	ScrollingDirection = Enum.ScrollingDirection.Y, ScrollBarThickness = 8, ScrollBarImageColor3 = Color3.fromRGB(255, 176, 64),
	VerticalScrollBarInset = Enum.ScrollBarInset.ScrollBar }, lining)
new("UIListLayout", { Padding = UDim.new(0, 8), SortOrder = Enum.SortOrder.LayoutOrder }, list)

-- napis handlarza po kliknięciu atrapy
local toast = label(win, "", { Name = "Toast", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.84, 0.1), Size = UDim2.fromScale(0.3, 0.09),
	TextColor3 = GOLD, TextTransparency = 1, TextWrapped = true, ZIndex = 9 }, 3)
local toastStroke = toast:FindFirstChildOfClass("UIStroke") :: UIStroke
toastStroke.Transparency = 1
local toastId = 0
local function say(s: string)
	toastId += 1
	local my = toastId
	toast.Text = s
	toast.TextTransparency, toastStroke.Transparency = 0, 0
	toast.Rotation = -6
	TS:Create(toast, POP, { Rotation = 4 }):Play()
	task.delay(2.2, function()
		if my == toastId then
			TS:Create(toast, TweenInfo.new(0.4), { TextTransparency = 1 }):Play()
			TS:Create(toastStroke, TweenInfo.new(0.4), { Transparency = 1 }):Play()
		end
	end)
end

local function kup(pozycja)
	if pozycja.produkt == 0 then
		say("PSSST... NOT YET. COME BACK SOON!")
		return
	end
	-- prawdziwy zakup: dopiero z serwerem (ProcessReceipt) — do tego czasu nic nie wywołujemy
	say("COMING SOON!")
end

------------------------------------------------------------ lista: wstęgi sekcji i karty-kieszenie
local headers: { { id: string, obj: GuiObject } } = {}
for si, sekcja in ipairs(Dane.Sekcje) do
	local head = new("Frame", { Name = "Naglowek" .. sekcja.id, BackgroundTransparency = 1, Size = UDim2.new(1, -14, 0, 0), LayoutOrder = si * 2 - 1 }, list)
	local ribbon = new("ImageLabel", { BackgroundTransparency = 1, Image = Icons.SklepNaglowek or "", ScaleType = Enum.ScaleType.Fit,
		Size = UDim2.fromScale(0.46, 1.25), Position = UDim2.fromScale(0, -0.12) }, head)
	new("UIAspectRatioConstraint", { AspectRatio = 1024 / 220 }, ribbon)
	label(ribbon, sekcja.tytul, { Position = UDim2.fromScale(0.16, 0.14), Size = UDim2.fromScale(0.68, 0.56), TextColor3 = GOLD, ZIndex = 2 }, 3)
	table.insert(headers, { id = sekcja.id, obj = head })

	local rows = math.ceil(#sekcja.pozycje / KOLUMNY)
	local grid = new("Frame", { Name = "Karty" .. sekcja.id, BackgroundTransparency = 1, Size = UDim2.new(1, -14, 0, 0), LayoutOrder = si * 2 }, list)
	grid:SetAttribute("Rzedy", rows)
	new("UIGridLayout", { CellSize = UDim2.new(1 / KOLUMNY, -8, 1 / rows, -8), CellPadding = UDim2.fromOffset(8, 8),
		SortOrder = Enum.SortOrder.LayoutOrder }, grid)
	for pi, p in ipairs(sekcja.pozycje) do
		local card = new("ImageLabel", { Name = p.id, BackgroundTransparency = 1, Image = Icons.SklepKarta or "", LayoutOrder = pi,
			ScaleType = Enum.ScaleType.Slice, SliceCenter = Rect.new(130, 200, 700, 400), SliceScale = 0.3 }, grid)
		new("ImageLabel", { BackgroundTransparency = 1, Image = Icons[p.ikona] or "", ScaleType = Enum.ScaleType.Fit,
			AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.06), Size = UDim2.fromScale(0.56, 0.46), ZIndex = 2 }, card)
		label(card, p.nazwa, { Position = UDim2.fromScale(0.08, 0.53), Size = UDim2.fromScale(0.84, 0.1), ZIndex = 2 }, 3)
		label(card, p.opis, { Position = UDim2.fromScale(0.1, 0.635), Size = UDim2.fromScale(0.8, 0.075), TextColor3 = Color3.fromRGB(232, 222, 255),
			ZIndex = 2 }, 1.5)
		local buy = new("ImageButton", { Name = "Kup", BackgroundTransparency = 1, Image = Icons.SklepKup or "", ScaleType = Enum.ScaleType.Fit,
			AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 0.955), Size = UDim2.fromScale(0.66, 0.225), ZIndex = 2 }, card)
		label(buy, "R$ " .. p.cena, { Position = UDim2.fromScale(0.12, 0.2), Size = UDim2.fromScale(0.76, 0.56), ZIndex = 3 }, 3)
		pressable(buy)
		buy.Activated:Connect(function()
			kup(p)
		end)
	end
end

-- wysokości wstęg i siatek liczone z szerokości listy: karta ma proporcje 0,92 (szer. / wys.)
local function ulozListe()
	local w = list.AbsoluteWindowSize.X - 6
	if w <= 0 then
		return
	end
	for _, c in ipairs(list:GetChildren()) do
		if c:IsA("Frame") then
			local rows = c:GetAttribute("Rzedy")
			c.Size = UDim2.fromOffset(w, if rows then w / (KOLUMNY * 0.92) * rows else w / 13.5)
		end
	end
end
list:GetPropertyChangedSignal("AbsoluteWindowSize"):Connect(ulozListe)
ulozListe()

------------------------------------------------------------ zakładki: przewijanie do sekcji i podświetlenie przy przewijaniu
local function setActive(id: string)
	for sid, t in pairs(tabs) do
		local on = sid == id
		t.b.Image = (on and Icons.SklepTabOn or Icons.SklepTabOff) or ""
		t.t.TextColor3 = on and Color3.new(1, 1, 1) or Color3.fromRGB(206, 196, 240)
	end
end

local scrollTween: Tween? = nil
for si, sekcja in ipairs(Dane.Sekcje) do
	local b = new("ImageButton", { Name = "Tab" .. sekcja.id, BackgroundTransparency = 1, Image = Icons.SklepTabOff or "", ScaleType = Enum.ScaleType.Fit,
		Size = UDim2.fromScale(0.3, 1), LayoutOrder = si }, tabsRow)
	new("UIAspectRatioConstraint", { AspectRatio = 733 / 280 }, b)
	local t = label(b, sekcja.zakladka, { Position = UDim2.fromScale(0.14, 0.24), Size = UDim2.fromScale(0.72, 0.5), ZIndex = 2 }, 3)
	pressable(b)
	tabs[sekcja.id] = { b = b, t = t }
	b.Activated:Connect(function()
		local head = headers[si].obj
		local y = head.AbsolutePosition.Y - list.AbsolutePosition.Y + list.CanvasPosition.Y
		local maxY = math.max(0, list.AbsoluteCanvasSize.Y - list.AbsoluteWindowSize.Y)
		if scrollTween then
			scrollTween:Cancel()
		end
		scrollTween = TS:Create(list, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
			{ CanvasPosition = Vector2.new(0, math.clamp(y - 4, 0, maxY)) })
		scrollTween:Play()
		setActive(sekcja.id)
	end)
end

list:GetPropertyChangedSignal("CanvasPosition"):Connect(function()
	if scrollTween and scrollTween.PlaybackState == Enum.PlaybackState.Playing then
		return -- przewijanie po kliknięciu zakładki: zakładka już podświetlona
	end
	local top = list.AbsolutePosition.Y + list.AbsoluteWindowSize.Y * 0.3
	local current = headers[1].id
	for _, h in ipairs(headers) do
		if h.obj.AbsolutePosition.Y <= top then
			current = h.id
		end
	end
	setActive(current)
end)

------------------------------------------------------------ otwieranie i zamykanie
local closing = false
local function open()
	closing = false
	gui.Enabled = true
	ulozListe()
	list.CanvasPosition = Vector2.zero
	setActive(Dane.Sekcje[1].id)
	backdrop.BackgroundTransparency = 1
	TS:Create(backdrop, TweenInfo.new(0.2), { BackgroundTransparency = 0.45 }):Play()
	-- płaszcz „rozpościera się”: okno wyskakuje od strony handlarza
	winScale.Scale = 0.7
	win.Position = UDim2.fromScale(0.56, 0.53)
	TS:Create(winScale, POP, { Scale = 1 }):Play()
	TS:Create(win, POP, { Position = UDim2.fromScale(0.5, 0.53) }):Play()
end

local function close()
	if closing or not gui.Enabled then
		return
	end
	closing = true
	TS:Create(backdrop, TweenInfo.new(0.15), { BackgroundTransparency = 1 }):Play()
	local t = TS:Create(winScale, TweenInfo.new(0.15, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = 0.8 })
	t.Completed:Connect(function()
		if closing then
			gui.Enabled = false
		end
	end)
	t:Play()
end

closeButton.Activated:Connect(close)
backdrop.Activated:Connect(close)
UIS.InputBegan:Connect(function(input, processed)
	if not processed and gui.Enabled and input.KeyCode == Enum.KeyCode.Escape then
		close()
	end
end)

-- Paweł 1.12: „przy wchodzeniu do enchantera nie ma się otwierać sklep za Robuxy”. Pakiet bazaru Karola przy E
-- w budynku woła najpierw ReplicatedStorage.OknoMiejsca(id), a zaraz potem HUDButtonPressed(„Shop”), bo w jego danych
-- mag i zbrojmistrz mają hud = "Shop" (z czasów, gdy „Shop” otwierał sklep za Rybki). Te miejsca mają już własne
-- okna (enchanter, sklep zbrojmistrza), więc „Shop” tuż po nich ignorujemy. Docelowo: usunąć hud = "Shop" w danych
-- bazaru (plik Karola) — wtedy ta osłona przestaje być potrzebna.
local MIEJSCA_Z_WLASNYM_OKNEM = { sklep_magiczny = true, enchanter = true, zbrojownia = true }
local ostatnieMiejsce = -math.huge
task.spawn(function()
	local okna = RS:WaitForChild("OknoMiejsca", 120)
	if okna and okna:IsA("BindableEvent") then
		okna.Event:Connect(function(id)
			if MIEJSCA_Z_WLASNYM_OKNEM[id] then
				ostatnieMiejsce = os.clock()
			end
		end)
	end
end)

task.spawn(function()
	local e = RS:WaitForChild("HUDButtonPressed", 120)
	if e and e:IsA("BindableEvent") then
		e.Event:Connect(function(name)
			if name == "Shop" and os.clock() - ostatnieMiejsce < 0.5 then
				return
			end
			if name == "Shop" then
				if gui.Enabled and not closing then
					close()
				else
					open()
				end
			end
		end)
	end
end)

-- wczytanie grafik okna z góry, żeby płaszcz nie pojawiał się kawałkami
task.spawn(function()
	local holder = new("Folder", { Name = "Preload" }, nil)
	local lista = {}
	for name, id in pairs(Icons) do
		if string.sub(name, 1, 5) == "Sklep" or string.sub(name, 1, 8) == "ShopIcon" then
			table.insert(lista, new("ImageLabel", { Image = id }, holder))
		end
	end
	holder.Parent = gui
	pcall(function()
		game:GetService("ContentProvider"):PreloadAsync(lista)
	end)
	holder:Destroy()
end)
