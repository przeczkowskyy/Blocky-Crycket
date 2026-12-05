--[[
	SkillTreeClient — okno drzewka umiejętności w wersji heksagonalnej (D-204, Paweł 30.11.2026).
	Projekt: B&C/UI/Okno drzewka umiejętności.md; dane: ReplicatedStorage.Shared.SkillTreeData (heksy q, r).

	- Okno buduje ten skrypt (ScreenGui „SkillTree” z src/gui/SkillTree.model.json jest pustą powłoką): tło-jaskinia,
	  dwie zakładki PLAYER | PETS w jednej pigułce, licznik Diamentów, X.
	- Otwieranie: przycisk „Skills” w HUD (ReplicatedStorage.HUDButtonPressed) i ikonka drzewa w oknie ekwipunku
	  (na niej wykrzyknik „Alert” = gracza stać na jakieś ulepszenie).
	- Mapa: plaster heksów, przeciąganie myszką / palcem, kółko myszy albo szczypanie = zoom.
	  Stany heksa: kupiony w całości (niebieski, MAX), kupiony częściowo (ciecz do poziomu), dostępny (cena),
	  zakryty „?”, „SOON” (widać, nie da się kupić).
	- Zamykanie: tylko X (albo ponowne „Skills” w HUD) — kliknięcie tła ani mapy okna nie zamyka.
	- Podpowiedź: dymek przy heksie po najechaniu (na telefonie po dotknięciu) — bez paska na dole.
	- Ulepszenie: PRZYTRZYMANIE heksa. Diamenty lecą strumieniem do heksa, ciecz rośnie falującą powierzchnią
	  i chlapie przy każdym diamencie; po napełnieniu rozbłysk, fala i iskry, a przy pełnym heksie fajerwerki.
	  Puszczenie przed końcem spuszcza ciecz. Zakup: RemoteEvent SkillTreeBuy (serwer sprawdza wszystko).
	- Odblokowana umiejętność trafia do ekwipunku (zakładka SKILLS, skąd przeciąga się ją na pas) — okno mówi o tym
	  napisem po zakupie.
]]

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")
local TS = game:GetService("TweenService")
local RunService = game:GetService("RunService")
local HttpService = game:GetService("HttpService")
local SoundService = game:GetService("SoundService")
local Debris = game:GetService("Debris")

local Shared = RS:WaitForChild("Shared")
local Data = require(Shared:WaitForChild("SkillTreeData"))
local Icons = require(Shared:WaitForChild("SkillTreeIcons"))
local buyEvent = RS:WaitForChild("SkillTreeBuy")

local player = Players.LocalPlayer
local pg = player:WaitForChild("PlayerGui")
local gui = pg:WaitForChild("SkillTree")

------------------------------------------------------------ stałe
local DESIGN_W = 1500 -- szerokość pola mapy w jednostkach projektu; kafel = 10% szerokości okna
local HW = 150 -- szerokość kafla (px projektu)
local HH = HW * 472 / 512
local R = 0.4922 * HW -- promień heksa: środki sąsiadów co 1,5·R w poziomie i √3·R w pionie
local FACE_TOP, FACE_BOT, FACE_CY = 0.0381, 0.9036, 0.4708 -- górna ścianka kafla w ułamkach jego wysokości
local FACE_H = (FACE_BOT - FACE_TOP) * HH
local COLS = 15 -- słupki cieczy przy napełnianiu (fala)
local COL_W = HW / COLS
local HOLD_TIME = 0.95
local ZOOM_MIN, ZOOM_MAX = 0.55, 1.9

local INK = Color3.fromRGB(20, 14, 18)
local GOLD = Color3.fromRGB(255, 210, 63)
local GEM_BLUE = Color3.fromRGB(150, 240, 255)
local NO_MONEY = Color3.fromRGB(255, 120, 110)
local TILE = {
	own = Color3.fromRGB(72, 168, 255), root = Color3.fromRGB(255, 200, 60), open = Color3.fromRGB(86, 96, 138),
	hid = Color3.fromRGB(52, 56, 80), soon = Color3.fromRGB(96, 78, 128),
}
local FONT = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local QUICK = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local POP = TweenInfo.new(0.36, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
local SND = { tick = 106984966606682, charge = 94077390731779, boom = 94978851787238, shine = 130378474223829,
	fanfare = 9045751375 }

local currentTab = "Player"
local zoom = 1
local levels: { [string]: number } = {}
local shown: { [string]: boolean } = {}
local recs: { [string]: any } = {} -- id → { g, sc, glow, node, st, fill }
local hoverId: string? = nil

------------------------------------------------------------ pomocnicze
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
		TextXAlignment = Enum.TextXAlignment.Center, TextYAlignment = Enum.TextYAlignment.Center, Active = false }, nil)
	for k, v in pairs(props) do
		(t :: any)[k] = v
	end
	new("UIStroke", { Color = INK, Thickness = stroke or 2.5, LineJoinMode = Enum.LineJoinMode.Round }, t)
	t.Parent = parent
	return t
end

local function sound(name: string, volume: number, speed: number?): Sound
	local s = new("Sound", { SoundId = "rbxassetid://" .. SND[name], Volume = volume, PlaybackSpeed = speed or 1 }, SoundService)
	s:Play()
	Debris:AddItem(s, 6)
	return s
end

local function readLevels()
	local ok, t = pcall(HttpService.JSONDecode, HttpService, player:GetAttribute("SkillTree") or "{}")
	levels = (ok and type(t) == "table") and t or {}
end

local function gems(): number
	local g = player:GetAttribute("Gems")
	return typeof(g) == "number" and g or 0
end

local function lvl(id: string): number
	return levels[id] or 0
end

-- "own" kupiony · "open" dostępny · "soon" widoczny, niekupowalny · "hid" zakryty „?” · nil niewidoczny
local function stateOf(node): string?
	-- Paweł 5.12: gałąź umiejętności według klasy — węzły innej klasy niewidoczne
	if not Data.forClass(node, player:GetAttribute("Class")) then
		return nil
	end
	if lvl(node.id) >= 1 then
		return "own"
	end
	if Data.isAvailable(node, levels) then
		return node.soon and "soon" or "open"
	end
	local parent = node.parent and Data.Nodes[node.parent]
	if parent and lvl(parent.id) == 0 and Data.isAvailable(parent, levels) then
		return "hid"
	end
	return nil
end

local function canBuy(node): (boolean, number)
	local l = lvl(node.id)
	if node.soon or l >= node.max or not Data.isAvailable(node, levels)
		or not Data.forClass(node, player:GetAttribute("Class")) then
		return false, 0
	end
	local cost = Data.cost(node, l + 1)
	return gems() >= cost, cost
end

------------------------------------------------------------ okno
gui.Enabled = false
for _, c in ipairs(gui:GetChildren()) do
	c:Destroy() -- stara zawartość (okno z gałęziami) — okno buduje się poniżej
end

local backdrop = new("TextButton", { Name = "Backdrop", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(0, 0, 0),
	BackgroundTransparency = 0.45, Text = "", AutoButtonColor = false, BorderSizePixel = 0 }, gui)
backdrop:SetAttribute("BezDzwieku", true)

local outer = new("Frame", { Name = "Panel", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.535),
	Size = UDim2.fromScale(0.86, 0.84), BackgroundColor3 = INK, BorderSizePixel = 0, Active = true }, gui)
new("UIAspectRatioConstraint", { AspectRatio = 1.7 }, outer)
new("UICorner", { CornerRadius = UDim.new(0.055, 0) }, outer)
local panelScale = new("UIScale", {}, outer)
local rim = new("Frame", { Name = "Rim", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
	Size = UDim2.new(1, -10, 1, -10), BackgroundColor3 = Color3.fromRGB(232, 178, 62), BorderSizePixel = 0 }, outer)
new("UICorner", { CornerRadius = UDim.new(0.05, 0) }, rim)
local content = new("CanvasGroup", { Name = "Content", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
	Size = UDim2.new(1, -10, 1, -10), BackgroundColor3 = Color3.fromRGB(16, 20, 58), BorderSizePixel = 0 }, rim)
new("UICorner", { CornerRadius = UDim.new(0.045, 0) }, content)
local bgImage = new("ImageLabel", { Name = "Bg", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1,
	Image = Icons.SkillTreeBgHex or "", ScaleType = Enum.ScaleType.Crop }, content)
local map = new("Frame", { Name = "Map", Size = UDim2.fromOffset(0, 0), BackgroundTransparency = 1, ZIndex = 2 }, content)
map:SetAttribute("BezDzwieku", true) -- heksy mają własne dźwięki (DzwiekiUIClient ich nie dubluje)
local mapScale = new("UIScale", {}, map)
local nodesLayer = new("Frame", { Name = "Nodes", BackgroundTransparency = 1, Size = UDim2.fromOffset(0, 0), ZIndex = 1 }, map)
local fxLayer = new("Frame", { Name = "Fx", BackgroundTransparency = 1, Size = UDim2.fromOffset(0, 0), ZIndex = 2 }, map)

local hint = label(content, UIS.TouchEnabled and not UIS.MouseEnabled and "DRAG TO MOVE  ·  PINCH TO ZOOM" or "DRAG TO MOVE  ·  SCROLL TO ZOOM",
	{ Name = "Hint", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 0.975), Size = UDim2.fromScale(0.5, 0.03),
		TextScaled = true, TextColor3 = Color3.fromRGB(170, 180, 220), ZIndex = 5 }, 2)

-- zakładki: jedna podwójna pigułka, bez szpary
local tabsHolder = new("Frame", { Name = "Tabs", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0),
	Size = UDim2.fromScale(0.38, 0.088), BackgroundColor3 = INK, BorderSizePixel = 0, ZIndex = 6 }, outer)
new("UICorner", { CornerRadius = UDim.new(0.34, 0) }, tabsHolder)
local tabButtons: { [string]: any } = {}
for i, tab in ipairs(Data.Tabs) do
	local left = i == 1
	local b = new("TextButton", { Name = "Tab" .. tab.id, Text = "", AutoButtonColor = false, BorderSizePixel = 0,
		Position = left and UDim2.new(0, 6, 0, 6) or UDim2.new(0.5, 2, 0, 6), Size = UDim2.new(0.5, -8, 1, -12), ZIndex = 6 }, tabsHolder)
	new("UICorner", { CornerRadius = UDim.new(0.32, 0) }, b)
	-- kwadratowa połówka od środka pigułki: zakładki stykają się prostą krawędzią
	local sq = new("Frame", { Name = "Sq", BorderSizePixel = 0, Position = UDim2.fromScale(left and 0.5 or 0, 0),
		Size = UDim2.fromScale(0.5, 1), ZIndex = 6 }, b)
	local shine = new("Frame", { Name = "Shine", BorderSizePixel = 0, BackgroundColor3 = Color3.fromRGB(255, 226, 160),
		Position = UDim2.fromScale(0.08, 0.1), Size = UDim2.fromScale(0.84, 0.14), ZIndex = 7 }, b)
	new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, shine)
	local t = label(b, tab.title, { Name = "Label", Position = UDim2.fromScale(0.1, 0.2), Size = UDim2.fromScale(0.8, 0.68),
		TextScaled = true, ZIndex = 8 }, 3)
	tabButtons[tab.id] = { b = b, sq = sq, shine = shine, t = t }
end

-- licznik Diamentów
local gemBox = new("Frame", { Name = "Gems", Position = UDim2.fromScale(0.022, 0.035), Size = UDim2.fromScale(0.135, 0.068),
	BackgroundColor3 = Color3.fromRGB(14, 16, 40), BorderSizePixel = 0, ZIndex = 6 }, outer)
new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, gemBox)
new("UIStroke", { Color = INK, Thickness = 3 }, gemBox)
new("ImageLabel", { BackgroundTransparency = 1, Image = Icons.Gem, ScaleType = Enum.ScaleType.Fit,
	Position = UDim2.fromScale(0.06, 0.12), Size = UDim2.fromScale(0.24, 0.76), ZIndex = 7 }, gemBox)
local gemText = label(gemBox, "0", { Position = UDim2.fromScale(0.32, 0.16), Size = UDim2.fromScale(0.62, 0.72), TextScaled = true,
	TextColor3 = GEM_BLUE, ZIndex = 7 }, 2.5)

local closeButton = new("ImageButton", { Name = "CloseButton", AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(0.983, 0.03),
	Size = UDim2.fromScale(0.052, 0.088), BackgroundTransparency = 1, Image = Icons.EqClose or "", ScaleType = Enum.ScaleType.Fit,
	AutoButtonColor = false, ZIndex = 6 }, outer)
local closeScale = new("UIScale", {}, closeButton)

-- napis po odblokowaniu umiejętności / slotu
local toast = label(outer, "", { Name = "Toast", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.075),
	Size = UDim2.fromScale(0.6, 0.05), TextScaled = true, TextColor3 = GOLD, TextTransparency = 1, ZIndex = 9 }, 3)
local toastStroke = toast:FindFirstChildOfClass("UIStroke") :: UIStroke
toastStroke.Transparency = 1
local toastId = 0
local function showToast(s: string)
	toastId += 1
	local my = toastId
	toast.Text = s
	toast.TextTransparency, toastStroke.Transparency = 0, 0
	local sc = toast:FindFirstChildOfClass("UIScale") or new("UIScale", {}, toast)
	sc.Scale = 0.6
	TS:Create(sc, POP, { Scale = 1 }):Play()
	task.delay(3.6, function()
		if my == toastId then
			TS:Create(toast, TweenInfo.new(0.5), { TextTransparency = 1 }):Play()
			TS:Create(toastStroke, TweenInfo.new(0.5), { Transparency = 1 }):Play()
		end
	end)
end

------------------------------------------------------------ dymek podpowiedzi
local tip = new("ImageLabel", { Name = "Tooltip", BackgroundTransparency = 1, Image = Icons.HexDymek or "", Visible = false,
	Size = UDim2.fromScale(0.285, 0.27), ZIndex = 20, Active = false }, outer)
new("UIAspectRatioConstraint", { AspectRatio = 1024 / 575 }, tip)
local tipName = label(tip, "", { Position = UDim2.fromScale(0.12, 0.17), Size = UDim2.fromScale(0.58, 0.15), TextScaled = true,
	TextColor3 = GOLD, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 21 }, 2.5)
local tipLevel = label(tip, "", { Position = UDim2.fromScale(0.7, 0.18), Size = UDim2.fromScale(0.18, 0.13), TextScaled = true,
	TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 21 }, 2.5)
local tipDesc = label(tip, "", { Position = UDim2.fromScale(0.12, 0.35), Size = UDim2.fromScale(0.76, 0.12), TextScaled = true,
	TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 21 }, 2)
local tipNow = label(tip, "", { Position = UDim2.fromScale(0.12, 0.48), Size = UDim2.fromScale(0.76, 0.12), TextScaled = true,
	TextColor3 = GEM_BLUE, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 21 }, 2)
new("Frame", { BorderSizePixel = 0, BackgroundColor3 = Color3.fromRGB(70, 86, 150), Position = UDim2.fromScale(0.12, 0.645),
	Size = UDim2.fromScale(0.76, 0.012), ZIndex = 21 }, tip)
local tipGem = new("ImageLabel", { BackgroundTransparency = 1, Image = Icons.Gem, ScaleType = Enum.ScaleType.Fit,
	Position = UDim2.fromScale(0.12, 0.7), Size = UDim2.fromScale(0.08, 0.13), ZIndex = 21 }, tip)
local tipCost = label(tip, "", { Position = UDim2.fromScale(0.21, 0.7), Size = UDim2.fromScale(0.2, 0.13), TextScaled = true,
	TextColor3 = GEM_BLUE, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 21 }, 2.5)
local tipHint = label(tip, "", { Position = UDim2.fromScale(0.42, 0.71), Size = UDim2.fromScale(0.46, 0.11), TextScaled = true,
	TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 21 }, 2)

local dragMoved = false
local function placeTooltip()
	local rec = hoverId and recs[hoverId]
	if not rec or rec.st == "hid" or dragMoved or not gui.Enabled then
		tip.Visible = false
		return
	end
	local node = rec.node
	local l = lvl(node.id)
	local ok, cost = canBuy(node)
	tipName.Text = node.name
	tipLevel.Text = node.max > 1 and (l .. "/" .. node.max) or ""
	local parts = string.split(Data.describe(node, l), "  ·  ")
	tipDesc.Text = parts[1] or ""
	tipNow.Text = parts[2] and string.upper(parts[2]) or ""
	local maxed = l >= node.max
	tipGem.Visible = not maxed and not node.soon
	tipCost.Text = (maxed or node.soon) and "" or tostring(cost)
	tipCost.TextColor3 = ok and GEM_BLUE or NO_MONEY
	if node.soon then
		tipHint.Text, tipHint.TextColor3 = "COMING SOON", Color3.fromRGB(214, 170, 255)
	elseif maxed then
		tipHint.Text, tipHint.TextColor3 = node.depth == 0 and "UNLOCKED" or "MAX LEVEL", GOLD
	elseif ok then
		tipHint.Text, tipHint.TextColor3 = "HOLD TO UPGRADE", Color3.new(1, 1, 1)
	else
		tipHint.Text, tipHint.TextColor3 = "NOT ENOUGH GEMS", NO_MONEY
	end
	tip.Visible = true
	local a, s = rec.g.AbsolutePosition, rec.g.AbsoluteSize
	local o, os_ = outer.AbsolutePosition, outer.AbsoluteSize
	local tw = tip.AbsoluteSize
	local x = a.X + s.X * 0.9
	if x + tw.X > o.X + os_.X - 6 then
		x = a.X + s.X * 0.1 - tw.X -- brak miejsca po prawej: dymek po lewej stronie heksa
	end
	local y = math.clamp(a.Y + s.Y * 0.5 - tw.Y * 0.45, o.Y + 6, o.Y + os_.Y - tw.Y - 6)
	tip.Position = UDim2.fromOffset(x - o.X, y - o.Y)
end

------------------------------------------------------------ przeciąganie i zoom
local dragging, dragStart, mapStart = false, Vector2.zero, Vector2.zero
local lastDragEnd = 0
local bounds = { minX = 0, maxX = 0, minY = 0, maxY = 0 }
local cancelHold: (string?) -> ()

local function scaleNow(): number
	return content.AbsoluteSize.X / DESIGN_W * zoom
end

local function clampMap()
	local sc = scaleNow()
	local view = content.AbsoluteSize
	local m = 90 * sc
	local p = map.Position
	local x = math.clamp(p.X.Offset, m - bounds.maxX * sc, view.X - m - bounds.minX * sc)
	local y = math.clamp(p.Y.Offset, m - bounds.maxY * sc, view.Y - m - bounds.minY * sc)
	map.Position = UDim2.fromOffset(x, y)
end

local function centerMap()
	local view = content.AbsoluteSize
	local sc = scaleNow()
	-- środek widocznej części plastra na środku okna (lekko nad środkiem)
	map.Position = UDim2.fromOffset(view.X / 2 - (bounds.minX + bounds.maxX) / 2 * sc, view.Y * 0.5 - (bounds.minY + bounds.maxY) / 2 * sc)
end

local function applyScale()
	mapScale.Scale = scaleNow()
end

local function setZoom(z: number, around: Vector2)
	local old = scaleNow()
	zoom = math.clamp(z, ZOOM_MIN, ZOOM_MAX)
	local now = scaleNow()
	local c = around - content.AbsolutePosition
	local p = Vector2.new(map.Position.X.Offset, map.Position.Y.Offset)
	local q = c + (p - c) * (now / old)
	map.Position = UDim2.fromOffset(q.X, q.Y)
	applyScale()
	clampMap()
	placeTooltip()
end

local function inside(obj: GuiObject, pos: Vector2): boolean
	local a, s = obj.AbsolutePosition, obj.AbsoluteSize
	return pos.X >= a.X and pos.X <= a.X + s.X and pos.Y >= a.Y and pos.Y <= a.Y + s.Y
end

local function screenPos(input: InputObject): Vector2
	return Vector2.new(input.Position.X, input.Position.Y)
end

UIS.InputBegan:Connect(function(input)
	if not gui.Enabled then
		return
	end
	local t = input.UserInputType
	local p = screenPos(input)
	if (t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch) and inside(content, p) then
		dragging, dragMoved = true, false
		dragStart = p
		mapStart = Vector2.new(map.Position.X.Offset, map.Position.Y.Offset)
	end
end)

UIS.InputChanged:Connect(function(input)
	if not gui.Enabled then
		return
	end
	local t = input.UserInputType
	if dragging and (t == Enum.UserInputType.MouseMovement or t == Enum.UserInputType.Touch) then
		local d = screenPos(input) - dragStart
		if d.Magnitude > 8 and not dragMoved then
			dragMoved = true
			cancelHold(nil)
			placeTooltip()
		end
		if dragMoved then
			map.Position = UDim2.fromOffset(mapStart.X + d.X, mapStart.Y + d.Y)
			clampMap()
		end
	elseif t == Enum.UserInputType.MouseWheel and inside(content, screenPos(input)) then
		setZoom(zoom + (input.Position.Z > 0 and 0.12 or -0.12), screenPos(input))
	end
end)

UIS.InputEnded:Connect(function(input)
	local t = input.UserInputType
	if t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then
		cancelHold(nil) -- puszczenie poza heksem też przerywa napełnianie
		if dragging then
			dragging = false
			if dragMoved then
				lastDragEnd = os.clock()
				dragMoved = false
				placeTooltip()
			end
		end
	end
end)

local pinchStart = 1
UIS.TouchPinch:Connect(function(positions, scale, _velocity, state)
	if not gui.Enabled or #positions < 2 then
		return
	end
	if state == Enum.UserInputState.Begin then
		pinchStart = zoom
		cancelHold(nil)
	end
	setZoom(pinchStart * scale, (positions[1] + positions[2]) / 2)
end)

content:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
	applyScale()
	clampMap()
end)

------------------------------------------------------------ efekty (warstwa nad heksami, przeżywa przerysowanie)
local function fxImage(image: string, x: number, y: number, w: number, h: number, color: Color3?): ImageLabel
	return new("ImageLabel", { BackgroundTransparency = 1, Image = image, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(w, h), ImageColor3 = color or Color3.new(1, 1, 1), ZIndex = 3 }, fxLayer)
end

local function fade(o: GuiObject, time: number, goal: { [string]: any }, style: Enum.EasingStyle?)
	local tw = TS:Create(o, TweenInfo.new(time, style or Enum.EasingStyle.Quad, Enum.EasingDirection.Out), goal)
	tw.Completed:Connect(function()
		o:Destroy()
	end)
	tw:Play()
end

-- iskry i diamenty rozlatujące się z punktu (x, y) — z lekkim opadaniem
local SPARK_COLORS = { Color3.fromRGB(120, 225, 255), Color3.new(1, 1, 1), Color3.fromRGB(90, 170, 255), Color3.fromRGB(180, 140, 255) }
local function burst(x: number, y: number, count: number, reach: number)
	for i = 1, count do
		local a = (i / count) * math.pi * 2 + math.random() * 0.5
		local r = reach * (0.55 + math.random() * 0.6)
		local isGem = i % 3 == 0
		local size = isGem and math.random(16, 26) or math.random(14, 34)
		local o = fxImage(isGem and Icons.Gem or Icons.HexSpark, x, y, size, size * (isGem and 0.9 or 1),
			isGem and nil or SPARK_COLORS[math.random(1, #SPARK_COLORS)])
		o.Rotation = math.random(-40, 40)
		local time = 0.55 + math.random() * 0.35
		local mid = UDim2.fromOffset(x + math.cos(a) * r, y + math.sin(a) * r)
		local tw = TS:Create(o, TweenInfo.new(time * 0.55, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = mid })
		tw.Completed:Connect(function()
			fade(o, time * 0.6, { Position = mid + UDim2.fromOffset(math.cos(a) * r * 0.15, 26 + math.random() * 30), ImageTransparency = 1,
				Size = UDim2.fromOffset(size * 0.4, size * 0.4), Rotation = o.Rotation + 120 }, Enum.EasingStyle.Quad)
		end)
		tw:Play()
	end
end

local function ring(x: number, y: number, color: Color3, grow: number, time: number)
	local o = fxImage(Icons.HexGlow, x, y + HH * (0.5 - FACE_CY), HW * 1.2, HH * 1.2, color)
	o.ImageTransparency = 0.1
	fade(o, time, { Size = UDim2.fromOffset(HW * grow, HH * grow), ImageTransparency = 1 })
end

local function flash(x: number, y: number)
	local o = fxImage(Icons.HexFill, x, y + HH * (0.5 - FACE_CY), HW, HH)
	o.ImageTransparency = 0.05
	fade(o, 0.32, { Size = UDim2.fromOffset(HW * 1.22, HH * 1.22), ImageTransparency = 1 })
end

local function celebrate(node, maxed: boolean)
	local x, y = node.x * R, node.y * R
	flash(x, y)
	ring(x, y, Color3.fromRGB(150, 235, 255), 2.3, 0.5)
	burst(x, y, maxed and 22 or 12, maxed and 170 or 120)
	sound("shine", 0.5, maxed and 1 or 1.25)
	if maxed then
		-- pełny heks: fajerwerki — trzy kolejne wybuchy wokół heksa
		sound("boom", 0.35, 1.3)
		for i = 1, 3 do
			task.delay(0.16 * i, function()
				local a = math.random() * math.pi * 2
				local fx, fy = x + math.cos(a) * 110, y + math.sin(a) * 90 - 30
				ring(fx, fy, SPARK_COLORS[(i % #SPARK_COLORS) + 1], 1.5, 0.4)
				burst(fx, fy, 14, 95)
				sound("tick", 0.4, 0.7 + 0.15 * i)
			end)
		end
		task.delay(0.25, function()
			sound("fanfare", 0.3, 1.15)
		end)
	end
end

------------------------------------------------------------ ulepszenie przytrzymaniem
local pendingPulse: string? = nil
local holdDoneFor: string? = nil
local hold: any = nil

local function staticHeight(node): number
	local l = lvl(node.id)
	if node.depth == 0 or l >= node.max then
		return 0 -- pełny heks ma kolor kafla, bez cieczy
	end
	return l / node.max * FACE_H
end

local function shake(g: GuiObject)
	TS:Create(g, TweenInfo.new(0.05, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, 3, true), { Rotation = 7 }):Play()
end

local function removeLiquid(h)
	h.conn:Disconnect()
	if h.charge then
		h.charge:Stop()
		h.charge:Destroy()
	end
end

cancelHold = function(id: string?)
	local h = hold
	if not h or h.done or (id and h.id ~= id) then
		return
	end
	hold = nil
	removeLiquid(h)
	TS:Create(h.rec.sc, QUICK, { Scale = 1 }):Play()
	if h.rec.glow then
		TS:Create(h.rec.glow, QUICK, { ImageTransparency = h.glow0 }):Play()
	end
	-- ciecz opada do poziomu sprzed przytrzymania
	local target = h.base
	local t0, from = os.clock(), h.level
	local conn
	conn = RunService.RenderStepped:Connect(function()
		local u = math.clamp((os.clock() - t0) / 0.28, 0, 1)
		local lv = from + (target - from) * (1 - (1 - u) ^ 2)
		for i, col in ipairs(h.cols) do
			col.clip.Size = UDim2.fromOffset(COL_W + 1, math.max(0, lv + math.sin(os.clock() * 14 + i) * 3 * (1 - u)))
		end
		if u >= 1 then
			conn:Disconnect()
			h.liquid:Destroy()
			if h.rec.fill then
				h.rec.fill.Visible = true
			end
		end
	end)
end

local function flyGem(h)
	-- diament leci łukiem z okolicy heksa do powierzchni cieczy
	local node = h.rec.node
	local cx, cy = node.x * R, node.y * R
	local a = math.random() * math.pi * 2
	local r = 170 + math.random() * 90
	local sx, sy = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.8 - 30
	local ty = cy + (FACE_BOT - FACE_CY) * HH - h.level
	local size = math.random(18, 28)
	local o = fxImage(Icons.Gem, sx, sy, size, size * 0.9)
	o.Rotation = math.random(-60, 60)
	o.ImageTransparency = 1
	TS:Create(o, TweenInfo.new(0.1), { ImageTransparency = 0 }):Play()
	local time = 0.3 + math.random() * 0.12
	local tw = TS:Create(o, TweenInfo.new(time, Enum.EasingStyle.Back, Enum.EasingDirection.In),
		{ Position = UDim2.fromOffset(cx + math.random(-22, 22), ty), Size = UDim2.fromOffset(size * 0.5, size * 0.45),
			Rotation = o.Rotation + 200 })
	tw.Completed:Connect(function()
		o:Destroy()
		if hold ~= h then
			return
		end
		h.splash = math.min(h.splash + 0.6, 2.2)
		h.hits += 1
		sound("tick", 0.28, 0.9 + math.min(h.hits, 16) * 0.07)
		for _ = 1, 2 do -- kropelki wyskakujące z powierzchni
			local dx = math.random(-30, 30)
			local d = new("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(cx + dx, ty), BorderSizePixel = 0,
				Size = UDim2.fromOffset(7, 7), BackgroundColor3 = Color3.fromRGB(190, 245, 255), ZIndex = 3 }, fxLayer)
			new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, d)
			fade(d, 0.38, { Position = UDim2.fromOffset(cx + dx * 1.5, ty - 26 - math.random() * 22), BackgroundTransparency = 1,
				Size = UDim2.fromOffset(3, 3) })
		end
	end)
	tw:Play()
end

local function completeHold()
	local h = hold
	if not h then
		return
	end
	h.done = true
	removeLiquid(h)
	holdDoneFor = h.id
	pendingPulse = h.id
	local node = h.rec.node
	celebrate(node, lvl(node.id) + 1 >= node.max)
	buyEvent:FireServer(h.id)
	-- serwer odpowiada zmianą atrybutu SkillTree (przerysowanie). Gdyby odmówił — wracamy do stanu sprzed zakupu.
	task.delay(1.2, function()
		if hold == h then
			hold = nil
			h.liquid:Destroy()
			if h.rec.fill then
				h.rec.fill.Visible = true
			end
			TS:Create(h.rec.sc, QUICK, { Scale = 1 }):Play()
		end
	end)
end

local function startHold(id: string)
	cancelHold(nil)
	if hold then
		return -- poprzedni zakup jeszcze czeka na serwer
	end
	local rec = recs[id]
	local node = rec and rec.node
	if not rec or rec.st == "hid" or lvl(id) >= node.max then
		return
	end
	local ok = canBuy(node)
	if not ok then
		shake(rec.g)
		return
	end
	local base = staticHeight(node)
	local target = (lvl(id) + 1) / node.max * FACE_H
	if rec.fill then
		rec.fill.Visible = false
	end
	-- ciecz ze słupków: każdy przycina swój pasek obrazu heksa, wysokość faluje
	local liquid = new("Frame", { Name = "Liquid", BackgroundTransparency = 1, Size = UDim2.fromOffset(HW, HH), ZIndex = 3 }, rec.g)
	local cols = {}
	for i = 0, COLS - 1 do
		local clip = new("Frame", { BackgroundTransparency = 1, ClipsDescendants = true, AnchorPoint = Vector2.new(0, 1),
			Position = UDim2.fromOffset(i * COL_W, FACE_BOT * HH), Size = UDim2.fromOffset(COL_W + 1, base), ZIndex = 3 }, liquid)
		local img = new("ImageLabel", { BackgroundTransparency = 1, Image = Icons.HexFill, AnchorPoint = Vector2.new(0, 1),
			Position = UDim2.new(0, -i * COL_W, 1, (1 - FACE_BOT) * HH), Size = UDim2.fromOffset(HW, HH), ZIndex = 3 }, clip)
		new("UIGradient", { Rotation = 90, Color = ColorSequence.new(Color3.fromRGB(175, 242, 255), Color3.fromRGB(52, 150, 245)) }, img)
		-- jasna krawędź powierzchni: drugi pasek tego samego obrazu, 4 px od góry słupka
		local topClip = new("Frame", { BackgroundTransparency = 1, ClipsDescendants = true, Size = UDim2.new(1, 0, 0, 4), ZIndex = 4 }, clip)
		local topImg = new("ImageLabel", { BackgroundTransparency = 1, Image = Icons.HexFill, ImageColor3 = Color3.fromRGB(235, 253, 255),
			Size = UDim2.fromOffset(HW, HH), ZIndex = 4 }, topClip)
		cols[i + 1] = { clip = clip, topImg = topImg, x = -i * COL_W }
	end
	local h
	h = { id = id, rec = rec, cols = cols, liquid = liquid, base = base, level = base, splash = 0, hits = 0, t0 = os.clock(),
		nextGem = 0, glow0 = rec.glow and rec.glow.ImageTransparency or 1, charge = sound("charge", 0.22, 1.1) }
	h.conn = RunService.RenderStepped:Connect(function(dt)
		local now = os.clock()
		local p = math.clamp((now - h.t0) / HOLD_TIME, 0, 1)
		local eased = p * p * (3 - 2 * p)
		h.level = base + (target - base) * eased
		h.splash = math.max(0, h.splash - dt * 3)
		local amp = 2.2 + 2.6 * p + 4 * h.splash
		for i, col in ipairs(cols) do
			local hgt = math.max(0, h.level + amp * math.sin(now * 9 + i * 0.85) + amp * 0.5 * math.sin(now * 15 - i * 1.6))
			col.clip.Size = UDim2.fromOffset(COL_W + 1, hgt)
			col.topImg.Position = UDim2.fromOffset(col.x, -(FACE_BOT * HH - hgt))
		end
		rec.sc.Scale = 1.07 + 0.07 * p + math.sin(now * 46) * 0.012 * p
		if rec.glow then
			rec.glow.ImageTransparency = 0.45 - 0.4 * p + math.sin(now * 12) * 0.05
		end
		if now >= h.nextGem then
			h.nextGem = now + 0.085 - 0.04 * p
			flyGem(h)
		end
		if p >= 1 then
			completeHold()
		end
	end)
	hold = h
end

------------------------------------------------------------ rysowanie plastra
-- animate: "all" = wszystkie heksy wyskakują od środka (otwarcie, zmiana zakładki),
--          "new" = tylko heksy, których wcześniej nie było (po zakupie); nil = bez animacji
local function render(animate: string?, pulseId: string?)
	if hold then
		if hold.done then
			hold = nil -- zakup potwierdzony: ciecz znika razem ze starymi heksami
		else
			cancelHold(nil)
		end
	end
	nodesLayer:ClearAllChildren()
	recs = {}
	local order = Data.Order[currentTab]
	local states = {}
	bounds = { minX = 0, maxX = 0, minY = 0, maxY = 0 }
	for _, id in ipairs(order) do
		local node = Data.Nodes[id]
		local st = stateOf(node)
		states[id] = st
		if st then
			local x, y = node.x * R, node.y * R
			bounds.minX, bounds.maxX = math.min(bounds.minX, x), math.max(bounds.maxX, x)
			bounds.minY, bounds.maxY = math.min(bounds.minY, y), math.max(bounds.maxY, y)
		end
	end
	local nowShown = {}
	for _, id in ipairs(order) do
		local node = Data.Nodes[id]
		local st = states[id]
		if st then
			nowShown[id] = true
			local l = lvl(id)
			local isRoot = node.depth == 0
			local full = st == "own" and l >= node.max
			local g = new("Frame", { Name = id, AnchorPoint = Vector2.new(0.5, FACE_CY), Position = UDim2.fromOffset(node.x * R, node.y * R),
				Size = UDim2.fromOffset(HW, HH), BackgroundTransparency = 1, ZIndex = st == "hid" and 1 or 2 }, nil)
			local sc = new("UIScale", {}, g)
			local ok, cost = canBuy(node)
			local glow: ImageLabel? = nil
			if st ~= "hid" then
				glow = new("ImageLabel", { Name = "Glow", BackgroundTransparency = 1, Image = Icons.HexGlow, AnchorPoint = Vector2.new(0.5, 0.5),
					Position = UDim2.fromOffset(HW / 2, HH / 2), Size = UDim2.fromOffset(HW * 704 / 512, HH * 640 / 472),
					ImageColor3 = Color3.fromRGB(120, 220, 255), ImageTransparency = ok and 0.55 or 1, ZIndex = 1 }, g)
				if ok then -- dostępny i stać gracza: poświata oddycha
					TS:Create(glow, TweenInfo.new(0.9, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { ImageTransparency = 0.8 }):Play()
				end
			end
			local color = if st == "hid" then TILE.hid elseif st == "soon" then TILE.soon elseif isRoot and st == "own" then TILE.root
				elseif full then TILE.own else TILE.open
			new("ImageLabel", { Name = "Tile", BackgroundTransparency = 1, Image = Icons.HexTile, Size = UDim2.fromScale(1, 1),
				ImageColor3 = color, ImageTransparency = st == "hid" and 0.2 or 0, ZIndex = 2 }, g)
			local fill: Frame? = nil
			local sh = st == "own" and staticHeight(node) or 0
			if sh > 0 then
				fill = new("Frame", { Name = "Fill", BackgroundTransparency = 1, ClipsDescendants = true, AnchorPoint = Vector2.new(0, 1),
					Position = UDim2.fromOffset(0, FACE_BOT * HH), Size = UDim2.fromOffset(HW, sh), ZIndex = 3 }, g)
				local img = new("ImageLabel", { BackgroundTransparency = 1, Image = Icons.HexFill, AnchorPoint = Vector2.new(0, 1),
					Position = UDim2.new(0, 0, 1, (1 - FACE_BOT) * HH), Size = UDim2.fromOffset(HW, HH), ZIndex = 3 }, fill)
				new("UIGradient", { Rotation = 90, Color = ColorSequence.new(Color3.fromRGB(175, 242, 255), Color3.fromRGB(52, 150, 245)) }, img)
				local topClip = new("Frame", { BackgroundTransparency = 1, ClipsDescendants = true, Size = UDim2.new(1, 0, 0, 4), ZIndex = 4 }, fill)
				new("ImageLabel", { BackgroundTransparency = 1, Image = Icons.HexFill, ImageColor3 = Color3.fromRGB(235, 253, 255),
					Position = UDim2.fromOffset(0, -(FACE_BOT * HH - sh)), Size = UDim2.fromOffset(HW, HH), ZIndex = 4 }, topClip)
			end
			if st == "hid" then
				label(g, "?", { Position = UDim2.fromOffset(0, HH * (FACE_CY - 0.24)), Size = UDim2.fromOffset(HW, HH * 0.48), TextScaled = true,
					TextColor3 = Color3.fromRGB(176, 184, 214), ZIndex = 5 }, 3)
				sc.Scale = 0.86
			else
				new("ImageLabel", { Name = "Icon", BackgroundTransparency = 1, Image = Icons[node.icon] or "", ScaleType = Enum.ScaleType.Fit,
					AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(HW / 2, HH * FACE_CY - HW * 0.13),
					Size = UDim2.fromOffset(HW * 0.46, HW * 0.46), ImageTransparency = st == "soon" and 0.5 or 0, ZIndex = 5 }, g)
				local name = label(g, node.name, { Name = "NodeName", AnchorPoint = Vector2.new(0.5, 0.5),
					Position = UDim2.fromOffset(HW / 2, HH * FACE_CY + HW * 0.155), Size = UDim2.fromOffset(HW * 0.74, HW * 0.2),
					TextScaled = true, TextWrapped = true, ZIndex = 6 }, 2.5)
				new("UITextSizeConstraint", { MaxTextSize = 15, MinTextSize = 8 }, name)
				local y2 = HH * FACE_CY + HW * 0.32
				if st == "soon" then
					label(g, "SOON", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(HW / 2, y2), Size = UDim2.fromOffset(HW * 0.5, 16),
						TextSize = 14, TextColor3 = Color3.fromRGB(214, 170, 255), ZIndex = 6 })
				elseif full then
					label(g, isRoot and "OPEN" or "MAX", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(HW / 2, y2),
						Size = UDim2.fromOffset(HW * 0.5, 16), TextSize = 15, TextColor3 = Color3.fromRGB(255, 226, 96), ZIndex = 6 })
				else
					local row = new("Frame", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(HW / 2, y2),
						Size = UDim2.fromOffset(HW * 0.6, 17), ZIndex = 6 }, g)
					new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center,
						VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 4), SortOrder = Enum.SortOrder.LayoutOrder }, row)
					new("ImageLabel", { BackgroundTransparency = 1, Image = Icons.Gem, ScaleType = Enum.ScaleType.Fit,
						Size = UDim2.fromOffset(18, 16), LayoutOrder = 1, ZIndex = 6 }, row)
					label(row, tostring(cost), { Size = UDim2.fromOffset(0, 17), AutomaticSize = Enum.AutomaticSize.X, TextSize = 15,
						TextColor3 = ok and GEM_BLUE or NO_MONEY, LayoutOrder = 2, ZIndex = 6 })
					if st == "own" then
						label(g, l .. "/" .. node.max, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(HW * 0.8, HH * 0.14),
							Size = UDim2.fromOffset(44, 16), TextSize = 14, TextColor3 = Color3.fromRGB(255, 226, 96), ZIndex = 7 })
					end
				end
			end
			-- pole kliknięcia mniejsze od kafla: prostokąty sąsiednich heksów nie nachodzą na siebie
			local hit = new("TextButton", { Name = "Hit", Text = "", BackgroundTransparency = 1, AutoButtonColor = false,
				AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(HW / 2, HH * FACE_CY), Size = UDim2.fromOffset(HW * 0.72, HH * 0.78),
				ZIndex = 8 }, g)
			local rec = { g = g, sc = sc, glow = glow, node = node, st = st, fill = fill }
			recs[id] = rec
			hit.MouseEnter:Connect(function()
				hoverId = id
				g.ZIndex = 3
				if not (hold and hold.id == id) then
					TS:Create(sc, QUICK, { Scale = st == "hid" and 0.9 or 1.06 }):Play()
				end
				placeTooltip()
			end)
			hit.MouseLeave:Connect(function()
				if hoverId == id then
					hoverId = nil
				end
				g.ZIndex = st == "hid" and 1 or 2
				cancelHold(id)
				if not (hold and hold.id == id) then
					TS:Create(sc, QUICK, { Scale = st == "hid" and 0.86 or 1 }):Play()
				end
				placeTooltip()
			end)
			hit.MouseButton1Down:Connect(function()
				hoverId = id -- telefon: dotknięcie pokazuje dymek
				placeTooltip()
				if st == "hid" or st == "soon" then
					shake(g)
					return
				end
				startHold(id)
			end)
			hit.MouseButton1Up:Connect(function()
				cancelHold(id)
			end)
			g.Parent = nodesLayer

			if pulseId == id then
				sc.Scale = 1.3
				TS:Create(sc, POP, { Scale = 1 }):Play()
			elseif animate == "all" or (animate == "new" and not shown[id]) then
				local target = st == "hid" and 0.86 or 1
				sc.Scale = 0
				local delay = animate == "all" and node.depth * 0.07 or 0.12
				TS:Create(sc, TweenInfo.new(0.34, Enum.EasingStyle.Back, Enum.EasingDirection.Out, 0, false, delay), { Scale = target }):Play()
			end
		end
	end
	shown = nowShown
	gemText.Text = tostring(gems())
	clampMap()
	placeTooltip()
end

------------------------------------------------------------ wykrzyknik w ekwipunku
local alertIcon: ImageLabel? = nil
local alertTween: Tween? = nil
local function updateAlert()
	if not alertIcon then
		return
	end
	local any = false
	for _, node in pairs(Data.Nodes) do
		if not Data.HiddenTabs[node.tab] and canBuy(node) then
			any = true
			break
		end
	end
	if any and not alertIcon.Visible then
		alertIcon.Visible = true
		alertIcon.Rotation = -12
		alertTween = TS:Create(alertIcon, TweenInfo.new(0.5, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Rotation = 12 })
		alertTween:Play()
	elseif not any and alertIcon.Visible then
		alertIcon.Visible = false
		if alertTween then
			alertTween:Cancel()
			alertTween = nil
		end
	end
end

------------------------------------------------------------ zakładki, otwieranie, zamykanie
local function selectTab(tab: string)
	currentTab = tab
	hoverId = nil
	fxLayer:ClearAllChildren()
	for id, tb in pairs(tabButtons) do
		local active = id == tab
		local c = active and Color3.fromRGB(255, 176, 64) or Color3.fromRGB(58, 52, 92)
		tb.b.BackgroundColor3, tb.sq.BackgroundColor3 = c, c
		tb.shine.Visible = active
		tb.t.TextColor3 = active and Color3.new(1, 1, 1) or Color3.fromRGB(176, 172, 206)
	end
	zoom = (UIS.TouchEnabled and not UIS.MouseEnabled) and 1.5 or 1.2
	applyScale()
	shown = {}
	render("all")
	centerMap()
	clampMap()
end

for id, tb in pairs(tabButtons) do
	tb.b.Activated:Connect(function()
		if currentTab ~= id then
			selectTab(id)
		end
	end)
end

local closing = false
local function open()
	readLevels()
	closing = false
	gui.Enabled = true
	backdrop.BackgroundTransparency = 0.45
	panelScale.Scale = 1
	task.defer(selectTab, "Player")
end

local function close()
	if closing or not gui.Enabled then
		return
	end
	closing = true
	dragging = false
	cancelHold(nil)
	tip.Visible = false
	TS:Create(backdrop, TweenInfo.new(0.15), { BackgroundTransparency = 1 }):Play()
	local t = TS:Create(panelScale, TweenInfo.new(0.15, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = 0.85 })
	t.Completed:Connect(function()
		if closing then
			gui.Enabled = false
		end
	end)
	t:Play()
end

closeButton.MouseEnter:Connect(function()
	TS:Create(closeScale, QUICK, { Scale = 1.1 }):Play()
end)
closeButton.MouseLeave:Connect(function()
	TS:Create(closeScale, QUICK, { Scale = 1 }):Play()
end)
-- Paweł 30.11: okno zamyka TYLKO X (i ponowne SKILLS w HUD). Wcześniej zamykało je kliknięcie tła — a że mapa nie
-- zatrzymuje kliknięć, każde puszczenie myszy na plastrze trafiało w tło i okno znikało w trakcie przeciągania.
closeButton.Activated:Connect(close)

------------------------------------------------------------ zmiany stanu z serwera
local function refresh()
	local before = levels
	readLevels()
	updateAlert()
	-- odblokowana umiejętność albo slot: powiedz graczowi, gdzie ją znajdzie (ekwipunek → SKILLS → przeciągnij na pas)
	for id, l in pairs(levels) do
		local node = Data.Nodes[id]
		if node and node.branch == "Skills" and l >= 1 and (before[id] or 0) == 0 and gui.Enabled then
			showToast(node.stat == "SkillSlots" and "SKILL SLOT UNLOCKED!  OPEN EQUIPMENT > SKILLS"
				or ("NEW SKILL: " .. node.name .. "!  EQUIP IT IN EQUIPMENT > SKILLS"))
		end
	end
	if gui.Enabled then
		render("new", pendingPulse)
		pendingPulse = nil
	end
end
player:GetAttributeChangedSignal("SkillTree"):Connect(refresh)
player:GetAttributeChangedSignal("Class"):Connect(refresh) -- inna klasa = inne węzły gałęzi umiejętności
player:GetAttributeChangedSignal("Gems"):Connect(function()
	updateAlert()
	gemText.Text = tostring(gems())
	if gui.Enabled and not hold then
		render(nil) -- ceny zmieniają kolor (stać / nie stać)
	end
end)

------------------------------------------------------------ wejścia: HUD „Skills” i ikonka w ekwipunku
task.spawn(function()
	local e = RS:WaitForChild("HUDButtonPressed", 120)
	if e and e:IsA("BindableEvent") then
		e.Event:Connect(function(name)
			if name == "Skills" then
				if gui.Enabled and not closing then
					close()
				else
					open()
				end
			end
		end)
	end
end)

task.spawn(function()
	local eq = pg:WaitForChild("EquipmentPanel")
	local btn = eq:WaitForChild("Panel"):WaitForChild("Character"):WaitForChild("SkillTreeButton", 30)
	if not btn then
		return
	end
	alertIcon = btn:WaitForChild("Alert")
	local sc = btn:FindFirstChildWhichIsA("UIScale")
	btn.MouseEnter:Connect(function()
		if sc then
			TS:Create(sc, QUICK, { Scale = 1.06 }):Play()
		end
	end)
	btn.MouseLeave:Connect(function()
		if sc then
			TS:Create(sc, QUICK, { Scale = 1 }):Play()
		end
	end)
	btn.Activated:Connect(open)
	readLevels()
	updateAlert()
end)

------------------------------------------------------------ wczytanie grafik z góry
task.spawn(function()
	local holder = new("Folder", { Name = "Preload" }, nil)
	local list = { bgImage }
	for name, id in pairs(Icons) do
		if string.sub(name, 1, 3) == "Hex" or name == "Gem" then
			table.insert(list, new("ImageLabel", { Image = id }, holder))
		end
	end
	holder.Parent = gui
	pcall(function()
		game:GetService("ContentProvider"):PreloadAsync(list)
	end)
	holder:Destroy()
end)

readLevels()
