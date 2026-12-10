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
