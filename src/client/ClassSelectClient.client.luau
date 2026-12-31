--[[
	ClassSelectClient — ekran wyboru klasy po ekranie ładowania (ScreenGui „ClassSelect”, src/gui/ClassSelect.model.json).
	Projekt: B&C/UI/Selektor bohatera.md (propozycja). Dane: ReplicatedStorage.Shared.ClassData.
	Od 10.12.2026 wygląd Candy Sky (makiety 13 i 14, części Shared.CandyWybor) i jasna sala (swiat/wybor_klasy_jasna).

	- Kamera stoi w sali Workspace/WyborKlasy (swiat/wybor_klasy_jasna) i patrzy na podest.
	- Trzy modele (kopie z ReplicatedStorage.WyborKlasyModele, tylko u tego gracza) stoją na kole na podeście;
	  strzałki / klawisze ←→ (A/D) obracają koło o jedną klasę, wybrana stoi z przodu.
	- Karta statystyk po lewej pokazuje wybraną klasę. PLAY (albo Enter) → serwer ustawia atrybut "Class",
	  ekran znika, kamera wraca do gracza, HUD się pokazuje.
	- Po PLAY ten sam ekran przechodzi w WYBÓR RASY (D-079, Paweł 17.11): znikają strzałki i pozostali bohaterowie,
	  na podeście zostaje jeden goły model, tytuł „CHOOSE YOUR RACE”, karta po lewej pokazuje wybraną klasę, a po prawej
	  panel z siedmioma okrągłymi przyciskami ras (Półbóg — premium, zablokowany). PLAY → serwer ustawia atrybut "Race".
	- Nastrój: na czas ekranu gracz ma u siebie nocne światło sali (ClassData.Scene.mood), ognie migoczą, bohaterowie
	  mają komiksowy obrys, kamera lekko podąża za myszką. Po PLAY wszystko wraca do ustawień miejsca.
]]

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")
local TS = game:GetService("TweenService")
local RunService = game:GetService("RunService")
local Lighting = game:GetService("Lighting")

local ClassData = require(RS:WaitForChild("Shared"):WaitForChild("ClassData"))
local Icons = require(RS:WaitForChild("Shared"):WaitForChild("ClassSelectIcons"))
local chooseEvent = RS:WaitForChild("ChooseClass")
local RaceData = require(RS:WaitForChild("Shared"):WaitForChild("RaceData"))
local Czesci = require(RS:WaitForChild("Shared"):WaitForChild("CandyWybor")) :: { [string]: string }
local okIcons, RaceIcons = pcall(function()
	return require(RS:WaitForChild("Shared"):WaitForChild("RaceIcons"))
end)

local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui"):WaitForChild("ClassSelect")
local card = gui:WaitForChild("StatsCard")
local vignette = gui:WaitForChild("Vignette")
local SC = ClassData.Scene
local CLASSES = ClassData.Classes
local N = #CLASSES
local QUICK = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local POP = TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
local LOADING_TIMEOUT = 25

-- Karol 19.12 (zadanie: wybór klasy i rasy na telefonie): osobny układ telefonu — sekcja „układ na telefon” niżej
local TextService = game:GetService("TextService")
local OknoTelefon = require(script.Parent:WaitForChild("OknoTelefon")) :: any
local T = OknoTelefon.nowy()
local NAPIS_TEL, NAPIS_TEL_MIN = 13, 12 -- napisy na telefonie w px ekranu (≥ 11 px)
local WYS_KARTY_TEL = 0.9 -- najwyższe karty na telefonie (część ekranu; w modelu 0,614)
local KARTA_TEL = 1 -- ile razy karty są na telefonie większe niż w modelu (obrysy w kartach rosną razem z nimi)

------------------------------------------------------------ części Candy Sky (10.12.2026, makiety 13 i 14; GUI: tools/wybor_candy_gui.py)
-- Paski, nagłówki i kafle są złożone z kawałków ImageRect L / M / R (src/gui/ClassSelect.model.json).
local NAGLOWEK_KLASY = { Warrior = "WybNaglowekNiebieski", Scout = "WybNaglowekZielony", Mage = "WybNaglowekFioletowy" }
local NAGLOWEK_RASY = { Human = "WybNaglowekNiebieski", Demon = "WybNaglowekCzerwony", DarkElf = "WybNaglowekFioletowy",
	Elf = "WybNaglowekZielony", Demigod = "WybNaglowekSzary" } -- pozostałe: biały nagłówek w kolorze rasy
local ZOLTY = Color3.fromRGB(255, 216, 74)
-- części wczytane od razu: pierwszy obrót koła albo zmiana rasy nie pokazują pustego nagłówka
task.spawn(function()
	local lista = {}
	for _, id in pairs(Czesci) do
		table.insert(lista, id)
	end
	pcall(function()
		game:GetService("ContentProvider"):PreloadAsync(lista)
	end)
end)
local function kawalki(f: Instance, img: string?, kolor: Color3?)
	for _, k in ipairs(f:GetChildren()) do
		if k:IsA("ImageLabel") and (k.Name == "L" or k.Name == "M" or k.Name == "R") then
			if img then
				k.Image = img
			end
			k.ImageColor3 = kolor or Color3.new(1, 1, 1)
		end
	end
end
-- wypełnienie paska (p = 0..1 pełnej długości): końce zostają w skali wysokości, środek się rozciąga
local function ustawPasek(fill: Frame, p: number)
	local pelna, kl, kp = fill:GetAttribute("Pelna") or 1, fill:GetAttribute("KapL") or 0, fill:GetAttribute("KapP") or 0
	local q = math.max(p, (kl + kp) * 1.05)
	fill.Size = UDim2.new(pelna * q, 0, fill.Size.Y.Scale, 0)
	local l, r = kl / q, kp / q
	local L, M, Rr = fill:FindFirstChild("L") :: GuiObject?, fill:FindFirstChild("M") :: GuiObject?, fill:FindFirstChild("R") :: GuiObject?
	if L then
		L.Size = UDim2.new(l, 1, 1, 0)
	end
	if M then
		M.Position = UDim2.fromScale(l, 0)
		M.Size = UDim2.new(1 - l - r, Rr and 1 or 0, 1, 0)
	end
	if Rr then
		Rr.Position = UDim2.fromScale(1 - r, 0)
		Rr.Size = UDim2.fromScale(r, 1)
	end
end
-- obrysy napisów rosną z ekranem (projekt 1920 px)
local function obrysy()
	local k = gui.AbsoluteSize.X / 1920
	local panelRas = gui:FindFirstChild("RacePanel")
	for _, d in ipairs(gui:GetDescendants()) do
		if d:IsA("UIStroke") then
			-- Karol 19.12 (zadanie: wybór klasy i rasy na telefonie): w powiększonych kartach obrys rośnie z kartą
			local w = if KARTA_TEL ~= 1 and (d:IsDescendantOf(card) or (panelRas and d:IsDescendantOf(panelRas))) then KARTA_TEL else 1
			d.Thickness = (d:GetAttribute("BaseThickness") or 1) * k * w
		end
	end
end
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(obrysy)
obrysy()

------------------------------------------------------------ klasa już wybrana?
-- Scenę (kamera, modele, nocne światło) skrypt ustawia od razu, jeszcze POD ekranem ładowania — światła sali zdążą się
-- rozjaśnić, zanim gracz ją zobaczy. Sam ekran pokazuje się dopiero po sygnale "LoadingDone".
-- Klasę może przywrócić zapis (StanGracza Karola wczytuje atrybut "Class"), a rasy zapis nie zna — wtedy ekran
-- otwiera się od razu na wyborze rasy, z zapisaną klasą. Bez tego HUD czeka na "Race" w nieskończoność (Paweł 23.11).
local maEkranRas = RS:WaitForChild("ChooseRace", 10) ~= nil -- zdarzenie tworzy serwer w trakcie gry
-- Karol 25.12.2026 (zadanie: najpierw zapis gracza): czekamy, aż serwer wczyta zapis (StanGraczaWczytany: false = w toku,
-- true = gotowy, brak = gra bez zapisu). Bez tego wracający gracz z wolnym zapisem (np. wyjście i wejście od razu: zapis
-- trzyma jeszcze poprzedni serwer, do 45 s) dostawał wybór klasy jak nowy. Ekran ładowania czeka tak samo.
do
	local tz = os.clock()
	while os.clock() - tz < 60 do
		local w = player:GetAttribute("StanGraczaWczytany")
		if w == true or (w == nil and os.clock() - tz > 2) then
			break
		end
		task.wait(0.05)
	end
end
if player:GetAttribute("Class") and (player:GetAttribute("Race") or not maEkranRas) then
	return -- klasa (i rasa) już wybrane (np. po odrodzeniu skryptu)
end
local tylkoRasa = player:GetAttribute("Class") ~= nil

local modelsFolder = RS:WaitForChild("WyborKlasyModele", 20)
if not modelsFolder then
	warn("[ClassSelect] brak ReplicatedStorage.WyborKlasyModele — wybieram klasę domyślną")
	chooseEvent:FireServer(CLASSES[1].id)
	return
end

------------------------------------------------------------ sala daleko od gracza: przy streamingu trzeba ją wczytać
if workspace.StreamingEnabled then
	pcall(function()
		player:RequestStreamAroundAsync(SC.center, 10)
	end)
	local tw = os.clock()
	while not workspace:FindFirstChild("WyborKlasy") and os.clock() - tw < 10 do
		task.wait(0.1)
	end
end

------------------------------------------------------------ nastrój sali (tylko u gracza, do PLAY)
local MOOD = SC.mood
local savedLighting: { [any]: any } = {}
local moodEffects: { Instance } = {}
local function applyMood()
	if not MOOD then
		return
	end
	for _, k in ipairs({ "Ambient", "OutdoorAmbient", "EnvironmentDiffuseScale", "EnvironmentSpecularScale", "ExposureCompensation" }) do
		savedLighting[k] = (Lighting :: any)[k]
	end
	-- pola nil = bez zmian (jasna sala od 10.12 zostawia oświetlenie miejsca)
	if MOOD.ambient then
		Lighting.Ambient = MOOD.ambient
		Lighting.OutdoorAmbient = MOOD.ambient
	end
	if MOOD.envDiffuse then
		Lighting.EnvironmentDiffuseScale = MOOD.envDiffuse
	end
	if MOOD.envSpecular then
		Lighting.EnvironmentSpecularScale = MOOD.envSpecular
	end
	Lighting.ExposureCompensation = savedLighting.ExposureCompensation + (MOOD.exposure or 0)
	for _, a in ipairs(Lighting:GetChildren()) do
		if a:IsA("Atmosphere") then -- mgła miejsca zszarzałaby głąb sali
			savedLighting[a] = a.Density
			a.Density = 0
		elseif a:IsA("BloomEffect") and MOOD.hidePlaceBloom and a.Enabled then
			-- Bloom miejsca rozlewał poświatę wokół ognia, świec i latarni (Paweł 24.11) — wyłączony do PLAY
			savedLighting[a] = true
			a.Enabled = false
		end
	end
	local cc = Instance.new("ColorCorrectionEffect")
	cc.Name = "ClassSelectKolor"
	cc.TintColor, cc.Contrast, cc.Saturation = MOOD.tint, MOOD.contrast, MOOD.saturation
	cc.Parent = Lighting
	local bloom = Instance.new("BloomEffect")
	bloom.Name = "ClassSelectBlask"
	bloom.Intensity, bloom.Size, bloom.Threshold = MOOD.bloomIntensity, MOOD.bloomSize, MOOD.bloomThreshold
	bloom.Parent = Lighting
	moodEffects = { cc, bloom }
end
local function restoreMood()
	for k, v in pairs(savedLighting) do
		if typeof(k) == "string" then
			(Lighting :: any)[k] = v
		elseif k.Parent then
			if k:IsA("BloomEffect") then
				k.Enabled = v
			else
				k.Density = v
			end
		end
	end
	for _, e in ipairs(moodEffects) do
		e:Destroy()
	end
end

-- ognie w sali migoczą: światła z atrybutem "Migot" (Workspace/WyborKlasy/Efekty, tools/studio/deploy_classselect.py)
type Flicker = { light: Light, base: number, amp: number, seed: number }
local flicker: { Flicker } = {}
do
	local sala = workspace:FindFirstChild("WyborKlasy")
	local efekty = sala and sala:FindFirstChild("Efekty")
	if efekty then
		for _, d in ipairs(efekty:GetDescendants()) do
			local amp = d:IsA("Light") and d:GetAttribute("Migot")
			if amp then
				table.insert(flicker, { light = d :: Light, base = (d :: Light).Brightness, amp = amp, seed = #flicker * 7.31 })
			end
		end
	end
end

------------------------------------------------------------ na czas wyboru: tylko ten ekran (polecenie Pawła 16.11)
-- inne ScreenGui gracza są wyłączane i trzymane wyłączone (także te, które ktoś włączy w trakcie), elementy Robloxa
-- (czat, lista graczy, plecak, pasek u góry) schowane; po PLAY wszystko wraca
local StarterGui = game:GetService("StarterGui")
local pg = player:WaitForChild("PlayerGui")
local hidden: { [ScreenGui]: boolean } = {}
local watchers = {}
local function hideGui(g: Instance)
	if not g:IsA("ScreenGui") or g == gui then
		return
	end
	if g.Enabled then
		hidden[g] = true
		g.Enabled = false
	end
	table.insert(watchers, g:GetPropertyChangedSignal("Enabled"):Connect(function()
		if g.Enabled then
			hidden[g] = true
			g.Enabled = false
		end
	end))
end
local function setCore(on: boolean)
	pcall(function()
		StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.All, on)
		-- Paweł 26.12: Tab otwiera ekwipunek (HUDClient), więc przy klawiaturze lista graczy Robloxa zostaje ukryta
		if on and UIS.KeyboardEnabled then
			StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.PlayerList, false)
		end
	end)
	pcall(function()
		StarterGui:SetCore("TopbarEnabled", on)
	end)
end
-- podpowiedzi „E” (ProximityPrompt) przy postaci gracza — np. portal obok spawnu — też chowamy do PLAY
local PPS = game:GetService("ProximityPromptService")
local promptsWereEnabled = PPS.Enabled
local function hideOthers()
	promptsWereEnabled = PPS.Enabled
	PPS.Enabled = false
	for _, g in ipairs(pg:GetChildren()) do
		hideGui(g)
	end
	table.insert(watchers, pg.ChildAdded:Connect(hideGui))
	setCore(false)
end
local function restoreOthers()
	PPS.Enabled = promptsWereEnabled
	for _, c in ipairs(watchers) do
		c:Disconnect()
	end
	for g in pairs(hidden) do
		if g.Parent then
			g.Enabled = true
		end
	end
	setCore(true)
end

------------------------------------------------------------ modele na kole
local stage = Instance.new("Folder")
stage.Name = "WyborKlasyLokalne"
stage.Parent = workspace

type Hero = { model: Model, base: CFrame, frontYaw: number, offsetY: number, angle: number }
local heroes: { Hero } = {}

local function yawOf(v: Vector3): number
	return math.atan2(v.X, v.Z)
end

local function makeHero(src: Model, angle: number): Hero
	local m = src:Clone()
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("BasePart") then
			d.Anchored = true
			d.CanCollide = false
		elseif d:IsA("Script") or d:IsA("LocalScript") then
			d:Destroy()
		end
	end
	m.Parent = stage
	local hl = Instance.new("Highlight") -- komiksowy obrys sylwetki, jak rekwizyty sali
	hl.Name = "ObrysKomiksowy"
	hl.FillTransparency = 1
	hl.OutlineColor = Color3.fromRGB(24, 20, 18)
	hl.OutlineTransparency = 0
	hl.DepthMode = Enum.HighlightDepthMode.Occluded
	hl.Adornee = m
	hl.Parent = m
	local pivot = m:GetPivot()
	local cf, size = m:GetBoundingBox()
	local hrp = m:FindFirstChild("HumanoidRootPart", true)
	local front = (hrp and hrp:IsA("BasePart") and hrp.CFrame.LookVector) or pivot.LookVector
	-- atrybut na modelu może odwrócić przód (gdy import ma przód na plecach)
	if m:GetAttribute("FrontFlip") then
		front = -front
	end
	return {
		model = m,
		base = pivot - pivot.Position,
		frontYaw = yawOf(Vector3.new(front.X, 0, front.Z)),
		offsetY = pivot.Position.Y - (cf.Position.Y - size.Y / 2),
		angle = angle,
	}
end

-- Paweł 10.12: „inne kotki się pokazują… dziwnie ten przeskok wychodzi” — na obu ekranach stoi ten sam kot rasy
-- (WyborKlasyModele.Race_<id>, ten sam co w świecie), klasę na ekranie klasy odróżnia broń w łapce. Dawne koty klas
-- (c.model: Warrior / Scout / Mage) zostają tylko na wypadek braku modelu rasy.
local startRace = 1
for i, r in ipairs(RaceData.Races) do
	if r.id == player:GetAttribute("Race") then
		startRace = i
	end
end
local function modelRasy(i: number): Model?
	local m = modelsFolder:FindFirstChild("Race_" .. RaceData.Races[i].id)
	return if m and m:IsA("Model") then m else nil
end

local classHeroes: { [number]: { h: Hero, id: string } } = {}
local heroOfClass: { [number]: Hero } = {}
for i, c in ipairs(CLASSES) do
	local src = modelRasy(startRace) or modelsFolder:FindFirstChild(c.model)
	if src and src:IsA("Model") then
		-- 2. klasa (Zwiadowca) po lewej, 3. (Mag) po prawej
		local h = makeHero(src, -(i - 1) * 2 * math.pi / N)
		h.model:SetAttribute("RasaPokazu", if modelRasy(startRace) then RaceData.Races[startRace].id else nil)
		heroOfClass[i] = h
		table.insert(heroes, h)
		-- koty klas (Paweł 24.11, D-145: Koci Rycerz i Koci Zwiadowca, atrybut BronDoGlowy) — broń startowa klasy
		-- w łapce, dokładana niżej, gdy holdWeapon jest już zdefiniowane
		if src:GetAttribute("BronDoGlowy") then
			table.insert(classHeroes, { h = h, id = c.id })
		end
	end
end

local raceHero: Hero? = nil -- kot na podeście na ekranie rasy
local rot, rotTarget, index = 0, 0, 1
local hopAt = -10 -- chwila ostatniej zmiany klasy: wybrany bohater lekko podskakuje
local mode = "class" -- "class" → "race" (ekran wyboru rasy w tej samej sali)
-- Karol 30.12 (zadanie: krótszy start): mode "razem" = klasa i rasa na jednym ekranie z gotowym kotem (Wojownik, Człowiek), jedno PLAY.
-- Dawna droga class → race zostaje dla gracza z zapisaną klasą bez rasy i gdy brakuje panelu ras.
local function place(dt: number?)
	rot += (rotTarget - rot) * math.clamp((dt or 1) * 9, 0, 1)
	local now = os.clock()
	for _, h in ipairs(heroes) do
		local a = h.angle - rot
		a = math.atan2(math.sin(a), math.cos(a)) -- do zakresu ±180° (inaczej po obrocie koła postać staje tyłem)
		local wybrany = if mode == "race" then h == raceHero else h == heroOfClass[index]
		local hop = wybrany and math.sin(math.clamp((now - hopAt) / 0.34, 0, 1) * math.pi) * 0.45 or 0
		local pos = SC.center + Vector3.new(SC.ringRadius * math.sin(a), h.offsetY + hop, SC.ringRadius * math.cos(a))
		local front = math.abs(math.atan2(math.sin(a), math.cos(a))) < 0.3
		local sway = front and math.sin(now * 1.6) * 0.1 or 0
		-- przód modelu patrzy w stronę kamery (+Z), boczni lekko ku środkowi
		local wantYaw = a * SC.sideTurn + sway
		local delta = wantYaw - h.frontYaw
		h.model:PivotTo(CFrame.new(pos) * CFrame.Angles(0, delta, 0) * h.base)
	end
end

------------------------------------------------------------ karta statystyk
local function showClass(animate: boolean)
	local c = CLASSES[index]
	card.ClassTitle.Text = c.name
	card.Subtitle.Text = c.subtitle
	-- kolor klasy: nagłówek karty i paski (Wojownik niebieski, Zwiadowca zielony, Mag fioletowy — Paweł 17.11)
	kawalki(card.Header, Czesci[NAGLOWEK_KLASY[c.id] or "WybNaglowekNiebieski"])
	local emb = card:FindFirstChild("EmblemClip")
	local portret = emb and emb:FindFirstChild("Portrait", true)
	if portret then
		(portret :: ImageLabel).Image = Icons[c.emblem] or ""
	end
	local kolorPaska = c.color[2]:Lerp(c.color[1], 0.35)
	for s = 1, 6 do
		local fill = card["Bar" .. s].Fill :: Frame
		kawalki(fill, nil, kolorPaska)
		local cel = math.clamp(c.stats[s] / ClassData.BAR_FULL, 0, 1)
		local stary = fill:GetAttribute("Postep") or cel
		fill:SetAttribute("Postep", cel)
		if animate then
			local v = Instance.new("NumberValue")
			v.Value = stary
			v.Changed:Connect(function(x)
				ustawPasek(fill, x)
			end)
			local tw = TS:Create(v, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Value = cel })
			tw.Completed:Connect(function()
				v:Destroy()
			end)
			tw:Play()
		else
			ustawPasek(fill, cel)
		end
	end
	local kropki = gui:FindFirstChild("Dots")
	if kropki then
		for i = 1, N do
			local d = kropki:FindFirstChild("Dot" .. i) :: ImageLabel?
			if d then
				d.Image = Czesci[i == index and "WybKropka" or "WybKropkaPusta"]
			end
		end
	end
	if animate then
		local sc = card:FindFirstChildWhichIsA("UIScale")
		if sc then
			sc.Scale = 0.96
			TS:Create(sc, POP, { Scale = 1 }):Play()
		end
	end
end

-- klasa z zapisu: podest obraca się tak, żeby jej kot stał z przodu (kąt kota klasy i to -(i - 1) * 2π / N).
-- Bez tego gracz z zapisaną klasą, ale bez rasy, widział kota z boku podestu (Paweł 24.12)
local function obrocDoKlasy()
	local d = -(index - 1) * 2 * math.pi / N - rot
	rotTarget = rot + math.atan2(math.sin(d), math.cos(d)) -- krótszą drogą
end

-- dir = +1 (strzałka w prawo): na przód wychodzi postać stojąca po prawej
local function step(dir: number)
	index = (index - 1 - dir) % N + 1
	rotTarget += dir * 2 * math.pi / N
	hopAt = os.clock() + 0.12
	showClass(true)
end

------------------------------------------------------------ przyciski
local function bounce(btn: GuiButton, onClick: () -> ())
	local sc = btn:FindFirstChildWhichIsA("UIScale")
	btn.MouseEnter:Connect(function()
		if sc then
			TS:Create(sc, QUICK, { Scale = 1.08 }):Play()
		end
	end)
	btn.MouseLeave:Connect(function()
		if sc then
			TS:Create(sc, QUICK, { Scale = 1 }):Play()
		end
	end)
	btn.MouseButton1Down:Connect(function()
		if sc then
			TS:Create(sc, QUICK, { Scale = 0.92 }):Play()
		end
	end)
	btn.Activated:Connect(function()
		if sc then
			TS:Create(sc, POP, { Scale = 1 }):Play()
		end
		onClick()
	end)
end

local cam = workspace.CurrentCamera
local oldFov = cam.FieldOfView
local renderConn
local finished = false

local raceIndex = startRace
local chooseRace = RS:WaitForChild("ChooseRace", 10) :: RemoteEvent
local function finish(bezWyboru: boolean?) -- bezWyboru: klasa i rasa przyszły z zapisu, nic nie wysyłamy
	if finished then
		return
	end
	finished = true
	if bezWyboru then
		-- (nic)
	elseif mode == "razem" then
		chooseEvent:FireServer(CLASSES[index].id) -- serwer dostaje zdarzenia w tej kolejności: rasa wymaga klasy
		chooseRace:FireServer(RaceData.Races[raceIndex].id)
	elseif mode == "race" then
		local race = RaceData.Races[raceIndex]
		chooseRace:FireServer(race.id)
	else
		chooseEvent:FireServer(CLASSES[index].id)
	end
	-- krótkie zaciemnienie, powrót kamery do gracza, sprzątanie
	vignette.BackgroundTransparency = 1
	local t = TS:Create(vignette, TweenInfo.new(0.25), { BackgroundTransparency = 0 })
	t:Play()
	t.Completed:Wait()
	if renderConn then
		renderConn:Disconnect()
	end
	stage:Destroy()
	restoreMood()
	for _, f in ipairs(flicker) do
		f.light.Brightness = f.base
	end
	cam.FieldOfView = oldFov
	cam.CameraType = Enum.CameraType.Custom
	local char = player.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if hum then
		cam.CameraSubject = hum
	end
	gui.Enabled = false
	restoreOthers()
	-- odsłonięcie świata: winieta jest częścią tego ekranu, więc krótki czarny ekran robi osobna warstwa
	local fade = Instance.new("ScreenGui")
	fade.Name = "ClassSelectFade"
	fade.IgnoreGuiInset, fade.DisplayOrder = true, 100
	local f = Instance.new("Frame")
	f.Size = UDim2.fromScale(1, 1)
	f.BackgroundColor3 = Color3.new(0, 0, 0)
	f.BorderSizePixel = 0
	f.Parent = fade
	fade.Parent = pg
	TS:Create(f, TweenInfo.new(0.4), { BackgroundTransparency = 1 }):Play()
	task.delay(0.45, function()
		fade:Destroy()
	end)
end

------------------------------------------------------------ ekran wyboru rasy (ta sama sala, D-079)
local racePanel = gui:FindFirstChild("RacePanel")
if racePanel and chooseRace and maEkranRas and not tylkoRasa then
	mode = "razem"
end
local function rasyWidac(): boolean
	return mode == "race" or mode == "razem"
end
local skinParts: { BasePart } = {}

local function pickSkin(m: Model)
	-- skóra = kolor największej WIDOCZNEJ bryły przy kości głowy (kości rigu Karola są niewidzialne); potem wszystkie
	-- widoczne bryły w tym kolorze. Dopóki nie ma modeli ras, rasa zmienia kolor skóry (D-079)
	local head = m:FindFirstChild("Head", true)
	if not (head and head:IsA("BasePart")) then
		return
	end
	local best, bestVol = nil, 0
	for _, d in ipairs(m:GetDescendants()) do
		local o = d:IsA("BasePart") and head.CFrame:PointToObjectSpace(d.Position) or nil
		local h = head.Size / 2
		if o and d ~= head and (d :: BasePart).Transparency < 1
			and math.abs(o.X) < h.X and math.abs(o.Y) < h.Y and math.abs(o.Z) < h.Z then -- środek bryły w klocku głowy
			local v = d.Size.X * d.Size.Y * d.Size.Z
			if v > bestVol then
				best, bestVol = d, v
			end
		end
	end
	if not best then
		return
	end
	local ref = best.Color
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("BasePart") and d.Transparency < 1 then
			local c = d.Color
			if math.abs(c.R - ref.R) + math.abs(c.G - ref.G) + math.abs(c.B - ref.B) < 0.12 then
				table.insert(skinParts, d)
			end
		end
	end
end

-- broń startowa klasy w prawej dłoni figury rasy (Paweł 18.11): model WyborKlasyModele.Weapon_<id klasy> (Handle +
-- części, układ RightGripAttachment; budowa: tools/studio/deploy_classselect.py z swiat/postacie/bronie_startowe.py).
-- Figura stoi zakotwiczona, więc „pozę trzymania” robimy wprost: przedramię (wszystko pod łokciem) obracamy do przodu
-- wokół stawu łokcia, a broń stawiamy na zaczepie dłoni — wtedy stoi pionowo przed postacią.
local HOLD_ELBOW = math.rad(80)
-- koty ras (Paweł 24.11): ramię odchylone w bok w barku, żeby kostur stał w łapce obok wielkiej głowy, a nie w niej
local HOLD_SHOULDER_OUT = math.rad(28)

-- części poniżej stawu (Part1 i wszystko do niego przyczepione dalej w łańcuchu) — bez samego stawu
local function partsBelow(m: Model, joint: Motor6D): { [BasePart]: boolean }
	local moving: { [BasePart]: boolean } = { [joint.Part1 :: BasePart] = true }
	local grew = true
	while grew do
		grew = false
		for _, d in ipairs(m:GetDescendants()) do
			if d:IsA("JointInstance") or d:IsA("WeldConstraint") then
				local a, b = (d :: any).Part0, (d :: any).Part1
				if a and b and d ~= joint then
					if moving[a] and not moving[b] then
						moving[b] = true
						grew = true
					elseif moving[b] and not moving[a] and d:IsA("WeldConstraint") then
						moving[a] = true
						grew = true
					end
				end
			end
		end
	end
	return moving
end

local function swing(moving: { [BasePart]: boolean }, joint: Motor6D, axis: Vector3, angle: number)
	local pivot = ((joint.Part0 :: BasePart).CFrame * joint.C0).Position
	local turn = CFrame.new(pivot) * CFrame.fromAxisAngle(axis, angle) * CFrame.new(-pivot)
	for part in pairs(moving) do
		part.CFrame = turn * part.CFrame
	end
end

local function holdWeapon(h: Hero, classId: string?)
	local m = h.model
	local id = classId or CLASSES[index].id
	local w = modelsFolder:FindFirstChild("Weapon_" .. id)
	local kot = m:GetAttribute("BronDoGlowy") == true
	-- koty ras (D-145): kocia wersja broni (krótsza i grubsza, tools/studio/bronie_kot.py), gdy jest
	if kot then
		w = modelsFolder:FindFirstChild("Weapon_" .. id .. "_Kot") or w
	end
	local elbow = m:FindFirstChild("RightElbow", true)
	local shoulder = m:FindFirstChild("RightShoulder", true)
	local root = m:FindFirstChild("HumanoidRootPart")
	local uklad = if root and root:IsA("BasePart") then root.CFrame else m:GetPivot()
	if elbow and elbow:IsA("Motor6D") and elbow.Part0 and elbow.Part1 then
		-- zbiory części liczymy, zanim cokolwiek ruszymy
		local belowElbow = partsBelow(m, elbow)
		local belowShoulder = if kot and shoulder and shoulder:IsA("Motor6D") and shoulder.Part0 and shoulder.Part1
			then partsBelow(m, shoulder)
			else nil
		-- figura jest zakotwiczona: stawy i spawy wyłączamy, inaczej przesunięcie jednej części ciągnie całe ciało
		for _, d in ipairs(m:GetDescendants()) do
			if d:IsA("JointInstance") or d:IsA("WeldConstraint") then
				(d :: any).Enabled = false
			end
		end
		if belowShoulder then
			-- kąt ujemny wokół osi „przód” = łapka w prawo figury, na zewnątrz
			local out = m:GetAttribute("BronBarkStopnie")
			local deg = if typeof(out) == "number" then math.rad(out) else HOLD_SHOULDER_OUT
			swing(belowShoulder, shoulder :: Motor6D, uklad.LookVector, -deg)
		end
		-- przedramię do przodu wokół łokcia (oś „w prawo” figury)
		swing(belowElbow, elbow, uklad.RightVector, HOLD_ELBOW)
	end
	-- zaczep dłoni: RightGripAttachment, a gdy figura go nie ma (wystawa ras) — ten sam układ co u bohaterów Karola:
	-- środek części RightHand, obrót −90° w osi X
	local grip = m:FindFirstChild("RightGripAttachment", true)
	local hand = m:FindFirstChild("RightHand", true)
	local gripCF: CFrame? = nil
	if grip and grip:IsA("Attachment") then
		gripCF = grip.WorldCFrame
	elseif hand and hand:IsA("BasePart") then
		gripCF = hand.CFrame * CFrame.Angles(-math.pi / 2, 0, 0)
	end
	if not (w and w:IsA("Model") and gripCF) then
		return
	end
	local c = w:Clone()
	for _, d in ipairs(c:GetDescendants()) do
		if d:IsA("BasePart") then
			d.Anchored = true
			d.CanCollide = false
		end
	end
	c:PivotTo(gripCF :: CFrame)
	-- koty ras (Paweł 24.11, D-145): broń z modeli dla ludzików jest za długa — pomniejszamy ją tak, żeby szczyt broni
	-- sięgał najwyżej do czubka głowy kota (jak na referencji). Tylko figury z atrybutem BronDoGlowy.
	if kot then
		local head = m:FindFirstChild("Head", true)
		if head and head:IsA("BasePart") then
			local szczytGlowy = head.Position.Y + head.Size.Y / 2
			local wcf, ws = c:GetBoundingBox()
			local szczytBroni = wcf.Position.Y + ws.Y / 2
			local chwytY = (gripCF :: CFrame).Position.Y
			if szczytBroni > szczytGlowy and szczytBroni - chwytY > 0.01 then
				local k = math.clamp((szczytGlowy - chwytY) / (szczytBroni - chwytY), 0.3, 1)
				c:ScaleTo(c:GetScale() * k)
				c:PivotTo(gripCF :: CFrame)
			end
		end
		-- opcjonalna poprawka położenia w układzie figury (prawo, góra, przód) w studach: atrybut BronPrzesuniecie (Vector3);
		-- domyślnie brak — broń siedzi na zaczepie łapki, a od głowy odsuwa ją odchylone ramię (HOLD_SHOULDER_OUT)
		local przes = m:GetAttribute("BronPrzesuniecie")
		if typeof(przes) == "Vector3" then
			c:PivotTo(c:GetPivot() + uklad.RightVector * przes.X + uklad.UpVector * przes.Y + uklad.LookVector * przes.Z)
		end
	end
	c.Parent = m
end

-- strój klasy na kocie — TYLKO POGLĄDOWO w tym menu, gracz go nie dostaje (Paweł 10.12: „żeby kotki nie miały tylko
-- broni do danej klasy, tylko też strój […] poglądowo”). Gładkie zbroje legendarne z ReplicatedStorage.ZbrojeKota
-- (Paweł 10.12: leśne „wyglądają mega fatalnie” — zamiast nich legendy), zakłada je Shared.StrojeKotaSiatki (ten sam
-- moduł co kot w świecie); części są przyspawane do kości, więc idą za figurą. Koty sali są większe od kotów świata
-- (WyborKlasyModele w skali 1,4) — skalę zbroi liczymy jak klient walki: tułów figury / tułów wzoru KotyRasSwiat.
-- Paweł 10.12 (później): własne stroje pokazowe sali w jej barwach (swiat/postacie/zbroje_gladkie_sala.py, arkusz
-- assets/refs/stroje_pokazowe_sali_v1.jpg) — tylko tutaj, poza sklepem i kuźnią; legendy zostają jako zapas, gdy
-- wzorów sali nie ma jeszcze w ReplicatedStorage.ZbrojeKota.
local STROJ_POKAZU = {
	Warrior = { "sala_wojownik_zbroja", "legenda_krol_topieli_zbroja" },
	Scout = { "sala_zwiadowca_zbroja", "legenda_jaguar_zbroja" },
	Mage = { "sala_mag_zbroja", "legenda_kaplan_zacmienia_zbroja" },
}
local function skalaZbroi(m: Model): number
	local swiat = RS:FindFirstChild("KotyRasSwiat")
	local rasa = string.match(m.Name, "^Race_(.+)$") or "Human"
	local wz = swiat and (swiat:FindFirstChild("Race_" .. rasa) or swiat:FindFirstChild("Race_Human"))
	local a, b = m:FindFirstChild("UpperTorso", true), wz and wz:FindFirstChild("UpperTorso", true)
	if a and b and a:IsA("BasePart") and b:IsA("BasePart") and b.Size.Y > 0 then
		return a.Size.Y / b.Size.Y
	end
	return m:GetScale()
end
local strojeSiatki: any = nil
do
	local ms = RS:WaitForChild("Shared"):FindFirstChild("StrojeKotaSiatki")
	if ms and ms:IsA("ModuleScript") then
		local ok, w = pcall(require, ms)
		if ok and type(w) == "table" then
			strojeSiatki = w
		end
	end
end
local function ubierzPokaz(h: Hero, classId: string?)
	local zestaw = STROJ_POKAZU[classId or CLASSES[index].id]
	local ids = nil
	if strojeSiatki and zestaw then
		for _, nazwa in ipairs(zestaw) do
			ids = strojeSiatki.zestaw(nazwa)
			if ids then
				break
			end
		end
	end
	if not ids then
		return
	end
	local sk = skalaZbroi(h.model)
	for _, id in ipairs(ids) do
		local ok, blad = pcall(strojeSiatki.zaloz, h.model, id, sk)
		if not ok then
			warn("[ClassSelect] strój pokazu: " .. tostring(blad))
		end
	end
end

for _, ch in ipairs(classHeroes) do
	ubierzPokaz(ch.h, ch.id)
	holdWeapon(ch.h, ch.id)
end

-- płynna zmiana skali kota (stopy zostają na podeście: offsetY rośnie razem ze skalą); sprezyna = lekkie przeskalowanie
local function animujSkale(h: Hero, s0: number, s1: number, czas: number, sprezyna: boolean, gotowe: (() -> ())?)
	local m = h.model
	local baza = m:GetScale()
	local oy = h.offsetY
	task.spawn(function()
		local t0 = os.clock()
		while m.Parent do
			local k = math.clamp((os.clock() - t0) / czas, 0, 1)
			local e = if sprezyna
				then 1 + 2.2 * (k - 1) ^ 3 + 1.2 * (k - 1) ^ 2 -- jak Back Out
				else k * k * (3 - 2 * k)
			local s = math.max(s0 + (s1 - s0) * e, 0.01)
			m:ScaleTo(baza * s)
			h.offsetY = oy * s
			if k >= 1 then
				break
			end
			RunService.RenderStepped:Wait()
		end
		if gotowe then
			gotowe()
		end
	end)
end

-- premie rasy na karcie (Paweł 10.12): ikona statystyki (te same co w oknie ekwipunku) + procent; plus zielony,
-- minus czerwony, z ciemnym obrysem, żeby było je dobrze widać na jasnym kaflu. Rasa bez premii (Półbóg) → napis.
local IKONY_STAT = "rbxassetid://129908412953196" -- arkusz 4×2 po 128 px, jak Card_<stat>.Icon w EquipmentPanel
local KRATKA_STAT: { [string]: Vector2 } = {
	Strength = Vector2.new(0, 0), Constitution = Vector2.new(128, 0), Intelligence = Vector2.new(256, 0),
	Dexterity = Vector2.new(384, 0), Luck = Vector2.new(0, 128), Armor = Vector2.new(128, 128),
}
local IKONA_RYBKI = "rbxassetid://140692028894580" -- rybka (waluta, D-146) dla premii Gold
local PLUS, MINUS, INK = Color3.fromRGB(88, 226, 96), Color3.fromRGB(255, 84, 84), Color3.fromRGB(26, 27, 58)

local function napisPremii(rodzic: Instance, nazwa: string, tekst: string, kolor: Color3, proporcja: number, kol: number)
	local t = Instance.new("TextLabel")
	t.Name = nazwa
	t.LayoutOrder = kol
	t.BackgroundTransparency = 1
	t.Size = UDim2.fromScale(1, 1)
	t.Text = tekst
	t.TextScaled = true
	t.TextColor3 = kolor
	t.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
	t.TextXAlignment = Enum.TextXAlignment.Left
	if T.aktywny then
		-- Karol 19.12 (zadanie: wybór klasy i rasy na telefonie): stały rozmiar (TextScaled w polu 1,95 × wysokość ścinał
		-- „+10%” do ok. 9 px), szerokość z napisu
		t.TextScaled = false
		t.TextSize = NAPIS_TEL
		t.AutomaticSize = Enum.AutomaticSize.X
		t.Size = UDim2.fromScale(0, 1)
	else
		local a = Instance.new("UIAspectRatioConstraint")
		a.AspectRatio = proporcja
		a.DominantAxis = Enum.DominantAxis.Height
		a.Parent = t
	end
	local o = Instance.new("UIStroke")
	o.Color = INK
	o.LineJoinMode = Enum.LineJoinMode.Round
	o:SetAttribute("BaseThickness", 2.2)
	o.Thickness = 2.2 * gui.AbsoluteSize.X / 1920 * KARTA_TEL
	o.Parent = t
	t.Parent = rodzic
end

-- rasa premium (Półbóg, D-080; Paweł 24.12.2026): karnet z SklepRobuxDane.Rasy kupowany na tym ekranie
local SklepDane = require(RS:WaitForChild("Shared"):WaitForChild("SklepRobuxDane")) :: any
local function karnetRasy(r: any): any
	return if r.premium then SklepDane.pozycja(r.przepustka) else nil
end
local function maRase(r: any): boolean
	if not r.premium then
		return true
	end
	local p = karnetRasy(r)
	return p ~= nil and player:GetAttribute(p.atrybut) == true
end
-- karnet ma numer w Roblox i jest tam w sprzedaży (Paweł 24.12.2026: numery są, sprzedaż włącza się dopiero z publikacją);
-- odpowiedź Roblox przychodzi po chwili, do tego czasu „COMING SOON”
local wSprzedazy: { [string]: boolean } = {}
local function naSprzedaz(r: any): boolean
	local p = karnetRasy(r)
	return p ~= nil and type(p.produkt) == "number" and p.produkt > 0 and wSprzedazy[p.id] == true
end

local function pokazPremie(r: any)
	local trait = racePanel.RaceTrait :: TextLabel
	local rzad = racePanel:FindFirstChild("BonusRow")
	if rzad then
		rzad:Destroy()
	end
	local b = if maRase(r) or naSprzedaz(r) then r.bonus else nil -- nie do kupienia: sam opis „COMING SOON”
	if T.aktywny then
		-- Karol 19.12 (zadanie: wybór klasy i rasy na telefonie): rasa bez premii (Półbóg) — opis w dwóch liniach na całym
		-- kaflu, bez nagłówka RACE BONUS (w jednej linii 12 px „PREMIUM RACE — COMING SOON” nie mieści się w kaflu)
		T:ustaw(racePanel:FindFirstChild("BonusLabel"), { Visible = b ~= nil })
		if not b then
			T:ustaw(trait, { TextScaled = false, TextSize = NAPIS_TEL_MIN, TextWrapped = true,
				Position = UDim2.fromScale(0.148, 0.24), Size = UDim2.fromScale(0.71, 0.088) })
		end
	end
	if not b then
		trait.Visible = true
		trait.Text = r.trait
		return
	end
	trait.Visible = false
	local f = Instance.new("Frame")
	f.Name = "BonusRow"
	f.BackgroundTransparency = 1
	-- rząd większy od napisu (316×27 px projektu): 330×33 px, w wolnym miejscu kafla pod „RACE BONUS”
	local px, py = trait.Size.X.Scale / 316, trait.Size.Y.Scale / 27
	f.AnchorPoint = trait.AnchorPoint
	f.Position = UDim2.fromScale(trait.Position.X.Scale - 6 * px, trait.Position.Y.Scale - 4 * py)
	f.Size = UDim2.fromScale(330 * px, 33 * py)
	if T.aktywny then
		-- Karol 19.12 (zadanie: wybór klasy i rasy na telefonie): rząd pod nagłówkiem RACE BONUS, ok. 15 px wysokości
		f.AnchorPoint = Vector2.zero
		f.Position = UDim2.fromScale(0.1345, 0.284)
		f.Size = UDim2.fromScale(0.74, 0.048)
	end
	f.ZIndex = trait.ZIndex
	local l = Instance.new("UIListLayout")
	l.FillDirection = Enum.FillDirection.Horizontal
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	l.SortOrder = Enum.SortOrder.LayoutOrder
	l.Padding = UDim.new(0.015, 0)
	l.Parent = f
	local opis = RaceData.opis(r)
	if string.find(opis, "ALL STATS", 1, true) then
		napisPremii(f, "Wszystkie", opis, PLUS, 9, 1) -- człowiek: „+3% ALL STATS”
	else
		local kol = 0
		for _, znak in ipairs({ 1, -1 }) do -- najpierw plusy, potem minusy
			for _, k in ipairs(RaceData.Kolejnosc) do
				local v = b[k]
				if v and v * znak > 0 then
					kol += 1
					local ik = Instance.new("ImageLabel")
					ik.Name = "Ikona" .. k
					ik.LayoutOrder = kol * 2 - 1
					ik.BackgroundTransparency = 1
					ik.Size = UDim2.fromScale(1, 1)
					if KRATKA_STAT[k] then
						ik.Image = IKONY_STAT
						ik.ImageRectOffset = KRATKA_STAT[k]
						ik.ImageRectSize = Vector2.new(128, 128)
					else
						ik.Image = IKONA_RYBKI
					end
					local a = Instance.new("UIAspectRatioConstraint")
					a.DominantAxis = Enum.DominantAxis.Height
					a.Parent = ik
					ik.Parent = f
					napisPremii(f, "Procent" .. k, string.format("%s%d%%", if v > 0 then "+" else "-", math.abs(v)),
						if v > 0 then PLUS else MINUS, 1.95, kol * 2)
				end
			end
		end
	end
	f.Parent = racePanel
end

-- Karol 30.12 (zadanie: krótszy start): na wspólnym ekranie zmiana rasy podmienia wszystkie trzy koty (strój i broń klasy zostają).
-- Kot z przodu od razu, boczne po jednym na klatkę; następna zmiana przerywa poprzednią.
local zmianaRasy = 0
local function kotyRasy(animate: boolean)
	zmianaRasy += 1
	local ta = zmianaRasy
	local wzor, id = modelRasy(raceIndex), RaceData.Races[raceIndex].id
	if not wzor then
		return
	end
	local function podmien(i: number, skok: boolean)
		local stary = heroOfClass[i]
		if stary and stary.model:GetAttribute("RasaPokazu") == id then
			return
		end
		local nowy = makeHero(wzor :: Model, if stary then stary.angle else -(i - 1) * 2 * math.pi / N)
		nowy.model:SetAttribute("RasaPokazu", id)
		ubierzPokaz(nowy, CLASSES[i].id)
		holdWeapon(nowy, CLASSES[i].id)
		if stary then
			stary.model:Destroy()
			local k = table.find(heroes, stary)
			if k then
				table.remove(heroes, k)
			end
		end
		heroOfClass[i] = nowy
		table.insert(heroes, nowy)
		place(0) -- bez ruszania obrotu koła
		if skok then
			animujSkale(nowy, 0.8, 1, 0.24, true)
		end
	end
	podmien(index, animate)
	task.spawn(function()
		for i = 1, N do
			task.wait()
			if ta ~= zmianaRasy or finished or mode ~= "razem" then
				return
			end
			podmien(i, false)
		end
	end)
end

-- portrety ras w kaflach; kafle wyskakują po kolei
local function kafleRas(opoznienie: number)
	for i, r in ipairs(RaceData.Races) do
		local b = racePanel:FindFirstChild("Race" .. r.id)
		if b then
			local portret = b:FindFirstChild("Portrait", true)
			if portret and okIcons and RaceIcons[r.icon] then
				(portret :: ImageLabel).Image = RaceIcons[r.icon]
			end
			local sc = b:FindFirstChildWhichIsA("UIScale")
			if sc then
				sc.Scale = 0
				TS:Create(sc, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out, 0, false, opoznienie + 0.05 * i),
					{ Scale = 1 }):Play()
			end
		end
	end
end

local function showRace(animate: boolean)
	local r = RaceData.Races[raceIndex]
	if not racePanel then
		return
	end
	racePanel.RaceName.Text = r.name
	pokazPremie(r) -- prawdziwe premie rasy (liczy je RasyPremie.server)
	local grajL = gui.PlayButton:FindFirstChild("Label") :: TextLabel?
	if grajL then
		grajL.Text = if maRase(r) or not naSprzedaz(r) then "PLAY" else "BUY"
	end
	for _, rr in ipairs(RaceData.Races) do -- kłódka rasy premium znika po zakupie także, gdy wybrana jest inna rasa
		local kafel = rr.premium and racePanel:FindFirstChild("Race" .. rr.id)
		local klodka = kafel and kafel:FindFirstChild("Lock")
		if klodka then
			(klodka :: ImageLabel).Visible = not maRase(rr)
		end
		local kolko = kafel and kafel:FindFirstChild("Clip") -- portret jest w układzie przyciemniony, dopóki rasy nie ma
		if kolko and kolko:IsA("CanvasGroup") and maRase(rr) then
			kolko.GroupColor3 = Color3.new(1, 1, 1)
		end
	end
	local nag = if r.premium and maRase(r) then nil else NAGLOWEK_RASY[r.id] -- kupiona rasa premium: nagłówek w jej kolorze
	kawalki(racePanel.Header, Czesci[nag or "WybNaglowekBialy"], (not nag) and r.color or nil)
	for _, rr in ipairs(RaceData.Races) do
		local b = racePanel:FindFirstChild("Race" .. rr.id)
		local podpis = b and b:FindFirstChild("NameLabel") :: TextLabel?
		if podpis then
			podpis.TextColor3 = if rr.id == r.id then ZOLTY else Color3.new(1, 1, 1)
		end
	end
	local btn = racePanel:FindFirstChild("Race" .. r.id)
	if btn then
		local ring = racePanel.SelectedRing
		local goal = { Position = btn.Position }
		if animate then
			TS:Create(ring, QUICK, goal):Play()
		else
			ring.Position = btn.Position
		end
	end
	-- model rasy z wystawy Karola (WyborKlasyModele.Race_<id>) w miejscu poprzedniego kota, z bronią wybranej klasy;
	-- bez niego: goły model w kolorze skóry rasy
	local raceModel = modelRasy(raceIndex)
	if mode == "razem" then
		kotyRasy(animate)
	elseif raceModel then
		local stary = raceHero
		-- kot w stroju pokazu (z ekranu klasy) też jest podmieniany na świeżą figurę: strój mówi o klasie, a ekran
		-- rasy pokazuje samą rasę (Paweł 10.12: „żeby nie było widać tych kostiumów […] są tylko poglądowo dla klasy”)
		local wStroju = stary ~= nil and stary.model:FindFirstChild("StrojKota") ~= nil
		if wStroju or not (stary and stary.model:GetAttribute("RasaPokazu") == r.id) then
			local nowy = makeHero(raceModel, if stary then stary.angle else 0)
			nowy.model:SetAttribute("RasaPokazu", r.id)
			holdWeapon(nowy)
			if stary then
				stary.model:Destroy()
				local k = table.find(heroes, stary)
				if k then
					table.remove(heroes, k)
				end
			end
			table.clear(skinParts)
			raceHero = nowy
			table.insert(heroes, nowy)
			place()
			if animate then
				animujSkale(nowy, 0.8, 1, 0.24, true)
			end
		end
	else
		for _, p in ipairs(skinParts) do
			if animate then
				TS:Create(p, TweenInfo.new(0.25), { Color = r.skin }):Play()
			else
				p.Color = r.skin
			end
		end
	end
	if animate then
		hopAt = os.clock()
		local sc = racePanel.RaceName:FindFirstChildOfClass("UIScale")
		if not sc then
			sc = Instance.new("UIScale")
			sc.Parent = racePanel.RaceName
		end
		sc.Scale = 1.15
		TS:Create(sc, POP, { Scale = 1 }):Play()
	end
end

local function stepRace(dir: number)
	raceIndex = (raceIndex - 1 + dir) % #RaceData.Races + 1
	showRace(true)
end

local function enterRace()
	if (mode ~= "class" and mode ~= "razem") or finished then
		return
	end
	local panelWidac = mode == "razem" -- klasa przyszła z zapisu w trakcie wspólnego ekranu: panel ras już stoi
	chooseEvent:FireServer(CLASSES[index].id)
	if not racePanel or not chooseRace then
		finish() -- brak panelu ras w GUI: zachowanie jak dawniej
		return
	end
	mode = "race"
	-- znikają strzałki i bohaterowie klas; na podeście jeden goły model (z kopii WyborKlasyModele.Base)
	local kropki = gui:FindFirstChild("Dots")
	if kropki then
		kropki.Visible = false
	end
	for _, name in ipairs({ "ArrowLeft", "ArrowRight" }) do
		local b = gui:FindFirstChild(name)
		local sc = b and b:FindFirstChildWhichIsA("UIScale")
		if sc then
			TS:Create(sc, TweenInfo.new(0.2, Enum.EasingStyle.Back, Enum.EasingDirection.In), { Scale = 0 }):Play()
		end
		task.delay(0.22, function()
			if b then
				b.Visible = false
			end
		end)
	end
	-- Paweł 10.12: kot z przodu (wybrana klasa) zostaje na podeście bez przeskoku, boczni maleją i znikają
	for _, h in ipairs(heroes) do
		h.angle -= rot -- ten sam układ, licznik obrotu od zera (pozycje się nie zmieniają)
	end
	rotTarget -= rot
	rot = 0
	local front = heroOfClass[index]
	for _, h in ipairs(table.clone(heroes)) do
		if h ~= front then
			animujSkale(h, 1, 0.02, 0.22, false, function()
				h.model:Destroy()
				local k = table.find(heroes, h)
				if k then
					table.remove(heroes, k)
				end
			end)
		end
	end
	raceHero = front
	if not front then
		-- brak kota klasy: goły model (dawne zachowanie)
		local src = modelsFolder:FindFirstChild("Base") or modelsFolder:FindFirstChild(CLASSES[index].model)
		if src and src:IsA("Model") then
			raceHero = makeHero(src, 0)
			holdWeapon(raceHero :: Hero)
			table.insert(heroes, raceHero :: Hero)
		end
	end
	if raceHero and not modelRasy(raceIndex) then
		pickSkin((raceHero :: Hero).model)
	end
	local title = gui.TitlePlank:FindFirstChild("Title")
	if title then
		title.Text = "CHOOSE YOUR RACE"
	end
	-- panel ras wjeżdża z prawej
	if not panelWidac then
		local home = racePanel.Position
		racePanel.Position = home + UDim2.fromScale(0.4, 0)
		racePanel.Visible = true
		TS:Create(racePanel, TweenInfo.new(0.5, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = home }):Play()
		kafleRas(0.2)
	end
	hopAt = os.clock()
	showRace(false)
end

local function confirmRace()
	local r = RaceData.Races[raceIndex]
	if not maRase(r) and naSprzedaz(r) then
		-- okno zakupu otwiera serwer (SklepRobux.server); po zakupie Przepustki nadają atrybut i karta się odświeża
		local zdalna = RS:FindFirstChild("SklepRobuxZdalna")
		if zdalna and zdalna:IsA("RemoteFunction") then
			task.spawn(function()
				pcall(function()
					zdalna:InvokeServer("kup", r.przepustka)
				end)
			end)
		end
		return
	end
	if not maRase(r) then
		-- Półbóg bez karnetu w Roblox: jeszcze nie do kupienia; krótkie potrząśnięcie panelu
		TS:Create(racePanel, TweenInfo.new(0.05, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, 3, true), { Rotation = 3 }):Play()
		return
	end
	finish()
end

if racePanel then
	for _, r in ipairs(RaceData.Races) do
		local p = karnetRasy(r)
		if p and type(p.produkt) == "number" and p.produkt > 0 then
			task.spawn(function()
				local MS = game:GetService("MarketplaceService") :: any
				for _ = 1, 3 do
					local ok, info = pcall(MS.GetProductInfoAsync, MS, p.produkt, Enum.InfoType.GamePass)
					if ok and type(info) == "table" then
						wSprzedazy[p.id] = info.IsForSale == true
						if rasyWidac() and not finished then
							showRace(false)
						end
						return
					end
					task.wait(3)
				end
			end)
		end
		if p then
			player:GetAttributeChangedSignal(p.atrybut):Connect(function()
				if rasyWidac() and not finished then
					showRace(false)
				end
			end)
		end
	end
	for i, r in ipairs(RaceData.Races) do
		local b = racePanel:FindFirstChild("Race" .. r.id)
		if b and b:IsA("GuiButton") then
			bounce(b, function()
				if rasyWidac() and raceIndex ~= i then
					raceIndex = i
					showRace(true)
				end
			end)
		end
	end
end

bounce(gui:WaitForChild("ArrowLeft"), function()
	step(-1)
end)
bounce(gui:WaitForChild("ArrowRight"), function()
	step(1)
end)
bounce(gui:WaitForChild("PlayButton"), function()
	if mode == "class" then
		enterRace()
	else
		confirmRace()
	end
end)

UIS.InputBegan:Connect(function(input, processed)
	if processed or finished or not gui.Enabled then
		return
	end
	local k = input.KeyCode
	local left = k == Enum.KeyCode.Left or k == Enum.KeyCode.A
	local right = k == Enum.KeyCode.Right or k == Enum.KeyCode.D
	if left or right then
		if mode == "race" then
			stepRace(right and 1 or -1)
		else
			step(right and 1 or -1)
		end
	elseif mode == "razem" and (k == Enum.KeyCode.Up or k == Enum.KeyCode.W or k == Enum.KeyCode.Down or k == Enum.KeyCode.S) then
		stepRace(if k == Enum.KeyCode.Up or k == Enum.KeyCode.W then -1 else 1)
	elseif k == Enum.KeyCode.Return or k == Enum.KeyCode.KeypadEnter then
		if mode == "class" then
			enterRace()
		else
			confirmRace()
		end
	end
end)

------------------------------------------------------------ układ na telefon
-- Karol 19.12 (zadanie: wybór klasy i rasy na telefonie). Ekran jest w skali ekranu (nie w pikselach projektu jak okna
-- Candy), więc na Galaxy A06 (pole 705 × 338 px) karty miały 140 × 208 px: nazwy statystyk 6 px, „RACE BONUS”
-- i PREMIUM 5 px, przyciski ras 31 px. Na telefonie (OknoTelefon.telefon()) obie karty mają do 90% wysokości ekranu
-- (A06 ok. 203 × 302 px) i stoją przy krawędziach — środek z kotami na kole zostaje odkryty; napisy mają stały rozmiar
-- 12–13 px (≥ 11 px ekranu), zmniejszany do 12, gdy się nie mieści; nazwa statystyki w wyższym polu nad paskiem
-- (paski bez zmian); kolumny ras szerzej (nazwy pod portretami się nie stykają), plakietka PREMIUM większa.
-- Na komputerze wszystko wraca do wartości z modelu (T:przywroc).

-- czcionka napisu do pomiaru szerokości (napisy ekranu: Fredoka One albo Luckiest Guy)
local function czcionkaNapisu(t: any): Enum.Font
	return if string.find(tostring(t.FontFace.Family), "Fredoka") then Enum.Font.FredokaOne else Enum.Font.LuckiestGuy
end

-- dopasowanie po prawdziwej szerokości pola: OknoTelefon liczy w pikselach projektu 1920 × 1080 (okna Candy), a ten
-- ekran jest w skali ekranu; UIScale przodków jest odliczany (przyciski ras wjeżdżają od skali 0, karta pulsuje)
function T:dopasuj(t: Instance?)
	local c = t and self._napisy[t]
	if not (c and t and self.aktywny) then
		return
	end
	local l = t :: any
	local s, p = 1, t :: Instance?
	while p and p ~= gui do
		local u = p:FindFirstChildOfClass("UIScale")
		if u then
			s *= u.Scale
		end
		p = p.Parent
	end
	if s < 0.05 or l.AbsoluteSize.X < 1 then
		return
	end
	local w = l.AbsoluteSize.X / s * 0.95 - 1
	local r = c.px
	local f = czcionkaNapisu(l)
	while r > c.min do
		if TextService:GetTextSize(l.Text, r, f, Vector2.new(1e5, 1e5)).X <= w then
			break
		end
		r -= 1
	end
	l.TextSize = r
	-- Karol 19.12 (zadanie: czytelne napisy na telefonie): OknoTelefon celuje teraz o 15% wyżej, a to dopasowanie
	-- liczy tylko szerokość — docisk według prawdziwego TextFits pilnuje też wysokości pola
	local n = 0
	while l.TextFits == false and l.TextSize > c.min and n < 40 do
		l.TextSize -= 1
		n += 1
	end
end

local podpietyRozmiar: { [Instance]: boolean } = {}
local function napisTel(t: Instance?, px: number, props: { [string]: any })
	if not (t and t:IsA("TextLabel")) then
		return
	end
	T:napis(t, px, NAPIS_TEL_MIN, props)
	if not podpietyRozmiar[t] then
		podpietyRozmiar[t] = true
		t:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
			T:dopasuj(t)
		end)
	end
end

-- wysokość kart na telefonie (część ekranu): do 90%, ale karta klasy kończy się 8 px przed lewą strzałką koła
-- (iPhone 14: przy 90% zachodziła na strzałkę)
local wysModelu = card.Size.Y.Scale
local function wysokoscKartTel(): number
	local v = gui.AbsoluteSize
	if v.X < 2 or v.Y < 2 then
		v = cam.ViewportSize
	end
	local wys = WYS_KARTY_TEL
	local strzalka = gui:FindFirstChild("ArrowLeft")
	local proporcja = card:FindFirstChildOfClass("UIAspectRatioConstraint")
	if strzalka and strzalka:IsA("GuiObject") and proporcja and v.X > 2 and v.Y > 2 then
		local bokStrzalki = math.min(strzalka.Size.X.Scale * v.X, strzalka.Size.Y.Scale * v.Y)
		local lewa = strzalka.Position.X.Scale * v.X - bokStrzalki / 2
		wys = math.clamp((lewa - 10 - 8) / proporcja.AspectRatio / v.Y, wysModelu, WYS_KARTY_TEL)
	end
	return wys
end
local function rozmiarKartTel()
	if not T.aktywny then
		return
	end
	local wys = wysokoscKartTel()
	KARTA_TEL = wys / wysModelu
	-- UIAspectRatioConstraint kart trzyma proporcje, więc o rozmiarze decyduje wysokość
	T:ustaw(card, { Size = UDim2.fromScale(1, wys) })
	if racePanel then
		T:ustaw(racePanel, { Size = UDim2.fromScale(1, wys) })
	end
end

local function ukladTelefonu()
	T:przywroc()
	KARTA_TEL = 1
	if OknoTelefon.telefon() then
		T.aktywny = true
		-- karty przy krawędziach, w połowie wysokości ekranu (rozmiar: rozmiarKartTel, także po zmianie ekranu)
		T:ustaw(card, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 10, 0.5, 0) })
		rozmiarKartTel()
		napisTel(card:FindFirstChild("Subtitle"), NAPIS_TEL, { Position = UDim2.fromScale(0.296, 0.152), Size = UDim2.fromScale(0.61, 0.05) })
		for s = 1, 6 do
			local l = card:FindFirstChild("Label" .. s)
			if l and l:IsA("GuiObject") then
				-- kafel ma 0,0995 karty: nazwa 0,046 od góry kafla, pasek (bez zmian) 0,0528 od góry kafla
				napisTel(l, NAPIS_TEL, {
					Position = UDim2.fromScale(l.Position.X.Scale, l.Position.Y.Scale - 0.008),
					Size = UDim2.fromScale(l.Size.X.Scale, 0.046),
				})
			end
		end
		if racePanel then
			T:ustaw(racePanel, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -10, 0.5, 0) })
			napisTel(racePanel:FindFirstChild("RaceSub"), NAPIS_TEL, { Position = UDim2.fromScale(0.0897, 0.152), Size = UDim2.fromScale(0.8206, 0.05) })
			napisTel(racePanel:FindFirstChild("BonusLabel"), NAPIS_TEL_MIN, { Position = UDim2.fromScale(0.148, 0.238), Size = UDim2.fromScale(0.6726, 0.044) })
			for _, r in ipairs(RaceData.Races) do
				local b = racePanel:FindFirstChild("Race" .. r.id)
				if b and b:IsA("GuiObject") then
					-- kolumny 0,18 / 0,5 / 0,82 zamiast 0,20 / 0,5 / 0,79: odstęp ok. 65 px na nazwy 13 px pod portretami
					local x = b.Position.X.Scale
					T:ustaw(b, { Position = UDim2.fromScale(if x < 0.4 then 0.18 elseif x > 0.6 then 0.82 else 0.5, b.Position.Y.Scale) })
					napisTel(b:FindFirstChild("NameLabel"), NAPIS_TEL, { Position = UDim2.fromScale(-0.2, 1.03), Size = UDim2.fromScale(1.4, 0.3) })
					local plak = b:FindFirstChild("PremiumBadge")
					if plak then
						T:ustaw(plak, { Position = UDim2.fromScale(-0.25, 0.92), Size = UDim2.fromScale(1.5, 0.5) })
						napisTel(plak:FindFirstChild("Text"), NAPIS_TEL_MIN, { Position = UDim2.fromScale(0.07, 0.19), Size = UDim2.fromScale(0.86, 0.62) })
					end
				end
			end
		end
	end
	if racePanel and rasyWidac() then
		-- pierścień na wybranym przycisku i rząd premii w układzie tego ekranu
		local btn = racePanel:FindFirstChild("Race" .. RaceData.Races[raceIndex].id)
		if btn and btn:IsA("GuiObject") then
			racePanel.SelectedRing.Position = btn.Position
		end
		pokazPremie(RaceData.Races[raceIndex])
	end
	obrysy()
end
ukladTelefonu()
-- zmiana ekranu w trakcie (np. symulator telefonu w Studio włączony albo wyłączony): cały układ tylko przy zmianie
-- rodzaju ekranu, a przy innej wielkości ekranu sam rozmiar kart (pozycje kart animują wejście, więc zostają)
cam:GetPropertyChangedSignal("ViewportSize"):Connect(function()
	if OknoTelefon.telefon() ~= (T.aktywny == true) and not finished then
		ukladTelefonu()
	end
end)
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
	if T.aktywny and not finished then
		rozmiarKartTel()
		obrysy()
	end
end)

------------------------------------------------------------ start
if tylkoRasa then
	for i, c in ipairs(CLASSES) do
		if c.id == player:GetAttribute("Class") then
			index = i
		end
	end
	obrocDoKlasy()
	rot = rotTarget -- jeszcze pod ekranem ładowania: od razu na miejscu
end
cam.CameraType = Enum.CameraType.Scriptable
cam.CFrame = CFrame.lookAt(SC.camPos, SC.camLook)
cam.Focus = CFrame.new(SC.center)
cam.FieldOfView = SC.fov
applyMood()
place()
showClass(false)
if mode == "razem" then
	local tytul = gui.TitlePlank:FindFirstChild("Title")
	if tytul then
		tytul.Text = "CHOOSE YOUR HERO"
	end
	racePanel.Visible = true
	showRace(false)
end
-- po CameraModule (priorytet Camera + 1): kamera i punkt skupienia na podeście — Roblox rysuje detale i światła
-- wokół Camera.Focus, więc bez tego sala daleko od postaci się nie pokazuje
local FOCUS = CFrame.new(SC.center)
local BASE = CFrame.lookAt(SC.camPos, SC.camLook)
local PARALLAX = SC.parallax or 0
local par = Vector2.zero
RunService:BindToRenderStep("ClassSelectCam", Enum.RenderPriority.Camera.Value + 1, function(dt)
	local now = os.clock()
	-- kamera: stałe ujęcie + lekkie odsunięcie za myszką i powolne kołysanie (widać głębię sali)
	local want = Vector2.zero
	if PARALLAX > 0 and UIS.MouseEnabled then
		local m, vp = UIS:GetMouseLocation(), cam.ViewportSize
		if vp.X > 0 and vp.Y > 0 then
			want = Vector2.new(math.clamp(m.X / vp.X - 0.5, -0.5, 0.5), math.clamp(m.Y / vp.Y - 0.5, -0.5, 0.5)) * 2
		end
	end
	par = par:Lerp(want, math.clamp(dt * 3, 0, 1))
	local off = BASE.RightVector * (par.X * PARALLAX + math.sin(now * 0.35) * 0.1)
		+ BASE.UpVector * (-par.Y * PARALLAX * 0.5 + math.sin(now * 0.27) * 0.05)
	cam.CameraType = Enum.CameraType.Scriptable
	cam.CFrame = CFrame.lookAt(SC.camPos + off, SC.camLook)
	cam.Focus = FOCUS
	for _, f in ipairs(flicker) do
		local n = math.noise(now * 6, f.seed) + 0.5 * math.noise(now * 17, f.seed + 3.1)
		f.light.Brightness = f.base * (1 + f.amp * n * 1.5)
	end
	place(dt)
end)
renderConn = { Disconnect = function()
	RunService:UnbindFromRenderStep("ClassSelectCam")
end }

------------------------------------------------------------ pokaż ekran po ekranie ładowania
local t0 = os.clock()
while not player:GetAttribute("LoadingDone") and os.clock() - t0 < LOADING_TIMEOUT do
	task.wait(0.1)
end
hideOthers()
vignette.BackgroundTransparency = 0
gui.Enabled = true
TS:Create(vignette, TweenInfo.new(0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, 0, false, 0.35), { BackgroundTransparency = 1 }):Play()

-- wejście elementów: tabliczka z góry, karta z lewej, przyciski wyskakują po kolei
do
	local BACK = Enum.EasingStyle.Back
	local plank = gui:FindFirstChild("TitlePlank")
	if plank and plank:IsA("GuiObject") then
		local home = plank.Position
		plank.Position = home - UDim2.fromScale(0, 0.4)
		TS:Create(plank, TweenInfo.new(0.6, BACK, Enum.EasingDirection.Out, 0, false, 0.15), { Position = home }):Play()
	end
	local homeCard = card.Position
	card.Position = homeCard - UDim2.fromScale(0.4, 0)
	TS:Create(card, TweenInfo.new(0.55, BACK, Enum.EasingDirection.Out, 0, false, 0.25), { Position = homeCard }):Play()
	if mode == "razem" then -- wspólny ekran: panel ras wjeżdża z prawej razem z kartą klasy
		local homeRas = racePanel.Position
		racePanel.Position = homeRas + UDim2.fromScale(0.4, 0)
		TS:Create(racePanel, TweenInfo.new(0.55, BACK, Enum.EasingDirection.Out, 0, false, 0.25), { Position = homeRas }):Play()
		kafleRas(0.45)
	end
	-- Karol 30.12 (zadanie: krótszy start): napis PLAY lekko pulsuje — widać, że to wystarczy nacisnąć
	local napisPlay = gui.PlayButton:FindFirstChild("Label")
	if napisPlay and napisPlay:IsA("GuiObject") and not napisPlay:FindFirstChildOfClass("UIScale") then
		local sk = Instance.new("UIScale")
		sk.Parent = napisPlay
		TS:Create(sk, TweenInfo.new(0.7, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true, 1.2), { Scale = 1.1 }):Play()
	end
	for i, name in ipairs({ "ArrowLeft", "ArrowRight", "PlayButton" }) do
		local b = gui:FindFirstChild(name)
		local sc = b and b:FindFirstChildWhichIsA("UIScale")
		if sc then
			sc.Scale = 0
			TS:Create(sc, TweenInfo.new(0.4, BACK, Enum.EasingDirection.Out, 0, false, 0.4 + 0.08 * i), { Scale = 1 }):Play()
		end
	end
end

-- klasa z zapisu: od razu wybór rasy (także gdy zapis ustawi klasę chwilę po starcie tego skryptu)
local function naRase()
	if (mode ~= "class" and mode ~= "razem") or finished or not maEkranRas then
		return
	end
	if player:GetAttribute("Race") then
		finish(true) -- zapis przywrócił i klasę, i rasę: ekran wyboru niepotrzebny
		return
	end
	for i, c in ipairs(CLASSES) do
		if c.id == player:GetAttribute("Class") then
			index = i
		end
	end
	obrocDoKlasy()
	showClass(false)
	enterRace()
end
-- klasa mogła przyjść z zapisu w trakcie ekranu ładowania (przed podłączeniem nasłuchu niżej)
if tylkoRasa or player:GetAttribute("Class") then
	task.wait(0.6)
	naRase()
end
player:GetAttributeChangedSignal("Class"):Connect(function()
	if player:GetAttribute("Class") then
		naRase()
	end
end)
