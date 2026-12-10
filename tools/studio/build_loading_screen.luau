--[[
	BLOCKY & CRYCKET — ekran ładowania w stylu Candy Sky (makieta assets/makiety/candy-sky/15_ekran_ladowania.jpg,
	Paweł 10.12.2026: „założyć nowego loading screena […] z makiety”; nazwy gry jeszcze nie ma — miejsce na logo puste).
	WYGENEROWANE przez: python tools/wybor_candy_gui.py ladowanie  (GUI z drzewa w tym narzędziu, klient z
	tools/studio/ekran_ladowania_klient.luau) — nie edytuj ręcznie. Uruchom w Studio (Edit):
		python tools/studio_mcp.py luau tools/studio/build_loading_screen.luau
	Tworzy TYLKO ReplicatedFirst.LoadingScreen (szablon ScreenGui) i ReplicatedFirst.LoadingClient (LocalScript).
	ReplicatedFirst nie jest mapowany przez Rojo. Notatka: B&C/UI/Ekran ładowania.md
]]
local CHS = game:GetService("ChangeHistoryService")
local RF = game:GetService("ReplicatedFirst")
CHS:SetWaypoint("Ekran ladowania: przed")
for _, n in ipairs({ "LoadingScreen", "LoadingClient" }) do
	local o = RF:FindFirstChild(n)
	if o then o:Destroy() end
end
local o1 = Instance.new("ScreenGui")
o1.Name = "LoadingScreen"
o1.Enabled = true
o1.ResetOnSpawn = false
o1.IgnoreGuiInset = true
o1.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
o1.DisplayOrder = 100
local o2 = Instance.new("ImageLabel")
o2.Name = "Background"
o2.Position = UDim2.new(0.0, 0, 0.0, 0)
o2.Size = UDim2.new(1.0, 0, 1.0, 0)
o2.BorderSizePixel = 0
o2.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o2.BackgroundTransparency = 1
o2.ZIndex = 1
o2.Image = "rbxassetid://114606283590758"
o2.ScaleType = Enum.ScaleType.Crop
o2.Parent = o1
local o3 = Instance.new("Frame")
o3.Name = "BottomShade"
o3.Position = UDim2.new(0.0, 0, 0.7963, 0)
o3.Size = UDim2.new(1.0, 0, 0.2037, 0)
o3.BorderSizePixel = 0
o3.BackgroundColor3 = Color3.new(0.0431, 0.0627, 0.1882)
o3.BackgroundTransparency = 0.35
o3.ZIndex = 2
local o4 = Instance.new("UIGradient")
o4.Name = "UIGradient"
o4.Rotation = 90
o4.Transparency = NumberSequence.new({NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(1, 0)})
o4.Parent = o3
o3.Parent = o1
local o5 = Instance.new("Frame")
o5.Name = "ProgressBar"
o5.Position = UDim2.new(0.5, 0, 1.01111, 0)
o5.Size = UDim2.new(0.6125, 0, 0.16667, 0)
o5.BorderSizePixel = 0
o5.AnchorPoint = Vector2.new(0.5, 1)
o5.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o5.BackgroundTransparency = 1
o5.ZIndex = 3
local o6 = Instance.new("UIAspectRatioConstraint")
o6.Name = "UIAspectRatioConstraint"
o6.AspectRatio = 6.5333
o6.AspectType = Enum.AspectType.FitWithinMaxSize
o6.Parent = o5
local o7 = Instance.new("TextLabel")
o7.Name = "Loading"
o7.Position = UDim2.new(0.0085, 0, 0.02222, 0)
o7.Size = UDim2.new(0.22109, 0, 0.18889, 0)
o7.BorderSizePixel = 0
o7.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o7.BackgroundTransparency = 1
o7.Text = "LOADING..."
o7.TextScaled = true
o7.TextColor3 = Color3.new(1.0, 1.0, 1.0)
o7.TextXAlignment = Enum.TextXAlignment.Center
o7.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local o8 = Instance.new("UIStroke")
o8.Name = "UIStroke"
o8.Color = Color3.new(0.102, 0.1059, 0.2275)
o8.Thickness = 3
o8.LineJoinMode = Enum.LineJoinMode.Round
o8:SetAttribute("BaseThickness", 3)
o8.Parent = o7
o7.Parent = o5
local o9 = Instance.new("Frame")
o9.Name = "Track"
o9.Position = UDim2.new(0.0, 0, 0.24444, 0)
o9.Size = UDim2.new(1.0, 0, 0.34444, 0)
o9.BorderSizePixel = 0
o9.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o9.BackgroundTransparency = 1
o9:SetAttribute("KapL", 0.02596)
o9:SetAttribute("KapP", 0.02596)
local o10 = Instance.new("ImageLabel")
o10.Name = "L"
o10.Position = UDim2.new(0.0, 0, 0.0, 0)
o10.Size = UDim2.new(0.02596, 1, 1.0, 0)
o10.BorderSizePixel = 0
o10.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o10.BackgroundTransparency = 1
o10.Image = "rbxassetid://111339441852480"
o10.ScaleType = Enum.ScaleType.Stretch
o10.ImageRectOffset = Vector2.new(0, 0)
o10.ImageRectSize = Vector2.new(97, 197)
o10.Parent = o9
local o11 = Instance.new("ImageLabel")
o11.Name = "M"
o11.Position = UDim2.new(0.02596, 0, 0.0, 0)
o11.Size = UDim2.new(0.94808, 1, 1.0, 0)
o11.BorderSizePixel = 0
o11.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o11.BackgroundTransparency = 1
o11.Image = "rbxassetid://111339441852480"
o11.ScaleType = Enum.ScaleType.Stretch
o11.ImageRectOffset = Vector2.new(97, 0)
o11.ImageRectSize = Vector2.new(830, 197)
o11.Parent = o9
local o12 = Instance.new("ImageLabel")
o12.Name = "R"
o12.Position = UDim2.new(0.97404, 0, 0.0, 0)
o12.Size = UDim2.new(0.02596, 0, 1.0, 0)
o12.BorderSizePixel = 0
o12.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o12.BackgroundTransparency = 1
o12.Image = "rbxassetid://111339441852480"
o12.ScaleType = Enum.ScaleType.Stretch
o12.ImageRectOffset = Vector2.new(927, 0)
o12.ImageRectSize = Vector2.new(97, 197)
o12.Parent = o9
local o13 = Instance.new("Frame")
o13.Name = "Fill"
o13.Position = UDim2.new(0.00685, 0, 0.13, 0)
o13.Size = UDim2.new(0.63123, 0, 0.74, 0)
o13.BorderSizePixel = 0
o13.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o13.BackgroundTransparency = 1
o13:SetAttribute("KapL", 0.01958)
o13:SetAttribute("KapP", 0.0)
o13:SetAttribute("Pelna", 0.98629)
local o14 = Instance.new("ImageLabel")
o14.Name = "L"
o14.Position = UDim2.new(0.0, 0, 0.0, 0)
o14.Size = UDim2.new(0.0306, 1, 1.0, 0)
o14.BorderSizePixel = 0
o14.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o14.BackgroundTransparency = 1
o14.Image = "rbxassetid://125038876276051"
o14.ScaleType = Enum.ScaleType.Stretch
o14.ImageRectOffset = Vector2.new(0, 0)
o14.ImageRectSize = Vector2.new(101, 204)
o14.Parent = o13
local o15 = Instance.new("ImageLabel")
o15.Name = "M"
o15.Position = UDim2.new(0.0306, 0, 0.0, 0)
o15.Size = UDim2.new(0.9694, 0, 1.0, 0)
o15.BorderSizePixel = 0
o15.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o15.BackgroundTransparency = 1
o15.Image = "rbxassetid://125038876276051"
o15.ScaleType = Enum.ScaleType.Stretch
o15.ImageRectOffset = Vector2.new(101, 0)
o15.ImageRectSize = Vector2.new(923, 204)
o15.Parent = o13
o13.Parent = o9
o9.Parent = o5
local o16 = Instance.new("ImageLabel")
o16.Name = "Knob"
o16.Position = UDim2.new(0.63808, 0, 0.41667, 0)
o16.Size = UDim2.new(0.06959, 0, 0.45467, 0)
o16.BorderSizePixel = 0
o16.AnchorPoint = Vector2.new(0.5, 0.5)
o16.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o16.BackgroundTransparency = 1
o16.Image = "rbxassetid://78060377191019"
o16.ScaleType = Enum.ScaleType.Stretch
o16.Parent = o5
local o17 = Instance.new("TextLabel")
o17.Name = "Percent"
o17.Position = UDim2.new(0.43197, 0, 0.30644, 0)
o17.Size = UDim2.new(0.13605, 0, 0.22044, 0)
o17.BorderSizePixel = 0
o17.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o17.BackgroundTransparency = 1
o17.Text = "64%"
o17.TextScaled = true
o17.TextColor3 = Color3.new(1.0, 1.0, 1.0)
o17.TextXAlignment = Enum.TextXAlignment.Center
o17.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local o18 = Instance.new("UIStroke")
o18.Name = "UIStroke"
o18.Color = Color3.new(0.102, 0.1059, 0.2275)
o18.Thickness = 3
o18.LineJoinMode = Enum.LineJoinMode.Round
o18:SetAttribute("BaseThickness", 3)
o18.Parent = o17
o17.Parent = o5
local o19 = Instance.new("Frame")
o19.Name = "TipBar"
o19.Position = UDim2.new(0.11735, 0, 0.66667, 0)
o19.Size = UDim2.new(0.76531, 0, 0.25556, 0)
o19.BorderSizePixel = 0
o19.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o19.BackgroundTransparency = 1
o19:SetAttribute("KapL", 0.07705)
o19:SetAttribute("KapP", 0.02517)
local o20 = Instance.new("ImageLabel")
o20.Name = "L"
o20.Position = UDim2.new(0.0, 0, 0.0, 0)
o20.Size = UDim2.new(0.07705, 1, 1.0, 0)
o20.BorderSizePixel = 0
o20.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o20.BackgroundTransparency = 1
o20.Image = "rbxassetid://106698880426546"
o20.ScaleType = Enum.ScaleType.Stretch
o20.ImageRectOffset = Vector2.new(0, 0)
o20.ImageRectSize = Vector2.new(300, 199)
o20.Parent = o19
local o21 = Instance.new("ImageLabel")
o21.Name = "M"
o21.Position = UDim2.new(0.07705, 0, 0.0, 0)
o21.Size = UDim2.new(0.89778, 1, 1.0, 0)
o21.BorderSizePixel = 0
o21.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o21.BackgroundTransparency = 1
o21.Image = "rbxassetid://106698880426546"
o21.ScaleType = Enum.ScaleType.Stretch
o21.ImageRectOffset = Vector2.new(300, 0)
o21.ImageRectSize = Vector2.new(626, 199)
o21.Parent = o19
local o22 = Instance.new("ImageLabel")
o22.Name = "R"
o22.Position = UDim2.new(0.97483, 0, 0.0, 0)
o22.Size = UDim2.new(0.02517, 0, 1.0, 0)
o22.BorderSizePixel = 0
o22.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o22.BackgroundTransparency = 1
o22.Image = "rbxassetid://106698880426546"
o22.ScaleType = Enum.ScaleType.Stretch
o22.ImageRectOffset = Vector2.new(926, 0)
o22.ImageRectSize = Vector2.new(98, 199)
o22.Parent = o19
local o23 = Instance.new("TextLabel")
o23.Name = "TipTag"
o23.Position = UDim2.new(0.01333, 0, 0.17391, 0)
o23.Size = UDim2.new(0.05333, 0, 0.65217, 0)
o23.BorderSizePixel = 0
o23.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o23.BackgroundTransparency = 1
o23.Text = "TIP"
o23.TextScaled = true
o23.TextColor3 = Color3.new(0.1176, 0.1451, 0.3451)
o23.TextXAlignment = Enum.TextXAlignment.Center
o23.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
o23.Parent = o19
local o24 = Instance.new("TextLabel")
o24.Name = "Tip"
o24.Position = UDim2.new(0.1, 0, 0.19565, 0)
o24.Size = UDim2.new(0.86667, 0, 0.6087, 0)
o24.BorderSizePixel = 0
o24.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o24.BackgroundTransparency = 1
o24.Text = "Pets in your team give bonuses in every fight"
o24.TextScaled = true
o24.TextColor3 = Color3.new(1.0, 1.0, 1.0)
o24.TextXAlignment = Enum.TextXAlignment.Center
o24.FontFace = Font.new("rbxasset://fonts/families/FredokaOne.json")
o24.Parent = o19
o19.Parent = o5
o5.Parent = o1
o1.Parent = RF
local client = Instance.new("LocalScript")
client.Name = "LoadingClient"
client.Source = [==[
local RF = game:GetService("ReplicatedFirst")
local Players = game:GetService("Players")
local CP = game:GetService("ContentProvider")
local TS = game:GetService("TweenService")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

-- === USTAWIENIA ===
local MIN_DURATION = 4.5  -- s: pasek napełnia się co najmniej tyle (nawet gdy wszystko jest już załadowane)
local TIP_INTERVAL = 3.2  -- s: co ile zmienia się tekst pod paskiem
local HOLD_AT_100 = 0.6   -- s: pauza na 100% przed wygaszeniem
local MAX_REAL = 12       -- s: najdłużej czekamy na prawdziwe wczytywanie; co nie zdążyło, dociąga się w tle w grze
-- 9.12.2026 (Karol: „to ważne”): wczytujemy tylko obiekty z treścią do pobrania. Zwykłe klocki modeli (ok. 100 tys.
-- w ReplicatedStorage: koty ras, modele sali wyboru) nie mają czego pobierać, a paczki po 25 z nich robiły minuty.
local Z_TRESCIA = {
	MeshPart = true, SpecialMesh = true, Decal = true, Texture = true, SurfaceAppearance = true,
	ImageLabel = true, ImageButton = true, Sound = true, Animation = true, MaterialVariant = true,
	Shirt = true, Pants = true, ShirtGraphic = true,
}

-- Wskazówki pod paskiem (makieta 15: „TIP” + jedno zdanie po angielsku, jak reszta UI). Propozycja treści agenta
-- (10.12.2026) według dzisiejszych systemów gry — do zmiany bez przebudowy GUI. Losowo, bez powtórek do wyczerpania puli.
local TIPS = {
	"Pets in your team give bonuses in every fight",
	"Forge new weapons at the blacksmith",
	"The enchanter can add a spell to your weapon",
	"Every class has its own starting weapon",
	"Hatch eggs to find rare pets",
	"Upgrade your stats grade by grade",
	"Explore new islands as you level up",
	"Unique items glow with a rainbow outline",
}

local gui = RF:WaitForChild("LoadingScreen"):Clone()
gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")

local bar = gui.ProgressBar
local track = bar.Track
local fill = track.Fill
local knob, pct, tip = bar.Knob, bar.Percent, bar.TipBar.Tip
local PELNA = fill:GetAttribute("Pelna") or 1
local KAP = fill:GetAttribute("KapL") or 0.03
local X0 = fill.Position.X.Scale -- lewy brzeg wypełnienia w ułamku toru
local knobY = knob.Position.Y

-- obrysy napisów rosną z ekranem (projekt: 1920 px szerokości)
local function rescale()
	local k = gui.AbsoluteSize.X / 1920
	for _, d in ipairs(gui:GetDescendants()) do
		if d:IsA("UIStroke") then d.Thickness = (d:GetAttribute("BaseThickness") or 1) * k end
	end
end
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(rescale)
rescale()

-- wypełnienie z dwóch kawałków (lewy koniec + środek; prawy koniec chowa łapka)
local function setProgress(p)
	p = math.clamp(p, 0, 1)
	local q = math.max(p, KAP * 1.6)
	fill.Size = UDim2.fromScale(PELNA * q, fill.Size.Y.Scale)
	local l = KAP / q
	fill.L.Size = UDim2.new(l, 1, 1, 0)
	fill.M.Position = UDim2.fromScale(l, 0)
	fill.M.Size = UDim2.fromScale(1 - l, 1)
	-- łapka na końcu wypełnienia (ułamki toru → ułamki paska)
	local tx = track.Position.X.Scale + (X0 + PELNA * q) * track.Size.X.Scale
	knob.Position = UDim2.new(tx, 0, knobY.Scale, knobY.Offset)
	pct.Text = math.floor(p * 100 + 0.5) .. "%"
end

-- === Wskazówki ===
local pool = {}
local last
local function nextTip()
	if #pool == 0 then
		for _, t in ipairs(TIPS) do table.insert(pool, t) end
	end
	local i = math.random(#pool)
	if pool[i] == last and #pool > 1 then i = i % #pool + 1 end
	last = table.remove(pool, i)
	return last
end

local fadeInfo = TweenInfo.new(0.25)
local function showTip(text, instant)
	if not instant then
		TS:Create(tip, fadeInfo, { TextTransparency = 1 }):Play()
		task.wait(0.25)
	end
	tip.Text = text
	TS:Create(tip, fadeInfo, { TextTransparency = 0 }):Play()
end

showTip(nextTip(), true)
task.spawn(function()
	while gui.Parent do
		task.wait(TIP_INTERVAL)
		if gui.Parent then showTip(nextTip()) end
	end
end)

setProgress(0)
-- najpierw tło i części ekranu; domyślny ekran Robloxa znika dopiero potem (inaczej przez chwilę widać miasto z
-- samymi napisami — test Play 10.12)
pcall(function() CP:PreloadAsync({ gui }) end)
RF:RemoveDefaultLoadingScreen()

-- === Prawdziwe ładowanie (w tle) ===
local real = 0
local tStart = os.clock()
task.spawn(function()
	if not game:IsLoaded() then game.Loaded:Wait() end
	local assets = {}
	for _, d in RS:GetDescendants() do
		if Z_TRESCIA[d.ClassName] then table.insert(assets, d) end
	end
	local total, BATCH = math.max(#assets, 1), 50
	for s = 1, #assets, BATCH do
		CP:PreloadAsync(table.move(assets, s, math.min(s + BATCH - 1, #assets), 1, {}))
		real = math.min(s + BATCH - 1, #assets) / total
	end
	real = 1
	print(("[Ladowanie] treści wczytane: %d obiektów w %.1f s"):format(#assets, os.clock() - tStart))
end)

-- === Krzywa "udawanego" postępu: kilka losowych przystanków, płynne zwalnianie między nimi ===
local curve = { { 0, 0 } }
local STEPS = 5
for i = 1, STEPS - 1 do
	local t = i / STEPS + (math.random() - 0.5) * 0.1
	local v = math.clamp(i / STEPS + (math.random() - 0.5) * 0.25, curve[#curve][2] + 0.03, 0.95)
	table.insert(curve, { t, v })
end
table.insert(curve, { 1, 1 })
local function fake(x)
	if x >= 1 then return 1 end
	for i = 2, #curve do
		local a, b = curve[i - 1], curve[i]
		if x <= b[1] then
			local u = (x - a[1]) / (b[1] - a[1])
			u = u * u * (3 - 2 * u) -- smoothstep: przyspiesza i zwalnia przy każdym przystanku
			return a[2] + (b[2] - a[2]) * u
		end
	end
	return 1
end

local t0, shown = os.clock(), 0
while shown < 1 do
	local dt = RunService.RenderStepped:Wait()
	local gotowe = if os.clock() - t0 > MAX_REAL then 1 else real
	local target = math.min(gotowe, fake((os.clock() - t0) / MIN_DURATION))
	shown += (target - shown) * math.min(1, dt * 10)
	if target >= 1 and shown > 0.995 then shown = 1 end
	setProgress(shown)
end
task.wait(HOLD_AT_100)
Players.LocalPlayer:SetAttribute("LoadingDone", true) -- sygnał dla HUDClient
print(("[Ladowanie] ekran zamknięty po %.1f s (wczytane %d%%)"):format(os.clock() - tStart, math.floor(real * 100)))

local cg = Instance.new("CanvasGroup")
cg.Size, cg.BackgroundTransparency = UDim2.fromScale(1, 1), 1
cg.Parent = gui
for _, c in ipairs(gui:GetChildren()) do if c ~= cg then c.Parent = cg end end
TS:Create(cg, TweenInfo.new(0.6), { GroupTransparency = 1 }):Play()
task.wait(0.65)
gui:Destroy()
]==]
client.Parent = RF
CHS:SetWaypoint("Ekran ladowania: po")
return "OK: ReplicatedFirst.LoadingScreen + LoadingClient (Candy Sky)"
