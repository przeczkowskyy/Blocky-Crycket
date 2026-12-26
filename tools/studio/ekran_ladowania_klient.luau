local RF = game:GetService("ReplicatedFirst")
local Players = game:GetService("Players")
local CP = game:GetService("ContentProvider")
local TS = game:GetService("TweenService")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

-- === USTAWIENIA ===
local MIN_DURATION = 3.5  -- s: pasek napełnia się co najmniej tyle (nawet gdy wszystko jest już załadowane)
local TIP_INTERVAL = 3.2  -- s: co ile zmienia się tekst pod paskiem
local HOLD_AT_100 = 0.6   -- s: pauza na 100% przed wygaszeniem
local MAX_REAL = 15       -- s: najdłużej czekamy na prawdziwe wczytywanie; co nie zdążyło, dociąga się w tle w grze
local CZEKAJ_NA_PROFIL = 60 -- s: najdłużej czekamy na zapis gracza (od niego zależy, co zobaczy najpierw). Zwykle 1–3 s;
-- dłużej, gdy zapis trzyma jeszcze poprzedni serwer (szybkie wyjście i wejście: serwer próbuje do 45 s, potem prosi
-- o ponowne wejście). Karol 25.12.2026: bez tego wracający gracz widział wybór klasy i licznik „od zera”.
local NAPIS_ZAPISU_S = 4  -- s: po tylu sekundach czekania zamiast wskazówek stoi napis o wczytywaniu zapisu
local NAPIS_ZAPISU = "Loading your save..."
local NAJDLUZEJ = 90      -- s: ekran nigdy nie stoi dłużej
local BEZ_PROFILU_S = 2   -- s: brak atrybutu StanGraczaWczytany po tylu sekundach = gra bez zapisu
-- 25.12.2026 (Karol, wielki przegląd przed premierą): przed wejściem wczytujemy tylko PIERWSZY WIDOK tego gracza —
-- nowy: sala wyboru kota (GUI ClassSelect, RS.WyborKlasyModele), wracający: HUD i kot jego rasy. Wcześniej szło całe
-- ReplicatedStorage (ponad 2400 różnych siatek i tekstur, w tym zbroje wszystkich klas i krain): do 38 s, ekran
-- zamykał się w połowie, a reszta zapychała łącze i pamięć telefonu już w grze. Rzeczy na później wczytuje po wejściu
-- src/client/DoczytywanieZasobow (własna klasa, obecna kraina), pozostałe dociąga Roblox, gdy się pokażą.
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
	"Unique items glow and sparkle",
}

local gui = RF:WaitForChild("LoadingScreen"):Clone()
-- Karol 26.12.2026 (zadanie: uwagi z telefonu, „na brzegach ekran jest zdublowany”): na telefonie z wycięciem Roblox sam
-- rozciąga pełnoekranowy obraz (SafeAreaCompatibility.FullscreenExtension) na cały ekran, ale jego dzieci (ostre kafle)
-- zostawia w obszarze bezpiecznym — po bokach widać było to samo tło w innej skali. Tło, kafle i dolny cień leżą teraz
-- w osobnym ScreenGui bez wcięć i mają jedną skalę; logo i pasek zostają w obszarze bezpiecznym.
local guiTlo = Instance.new("ScreenGui")
guiTlo.Name = "LoadingScreenTlo"
guiTlo.ResetOnSpawn = false
guiTlo.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
guiTlo.ScreenInsets = Enum.ScreenInsets.None
guiTlo.SafeAreaCompatibility = Enum.SafeAreaCompatibility.None
guiTlo.ClipToDeviceSafeArea = false
guiTlo.DisplayOrder = gui.DisplayOrder - 1
gui.SafeAreaCompatibility = Enum.SafeAreaCompatibility.None
for _, nazwa in { "Background", "BottomShade" } do
	local o = gui:FindFirstChild(nazwa)
	if o then o.Parent = guiTlo end
end
guiTlo.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
gui.Parent = guiTlo.Parent

-- Karol 17.12 (zadanie: grafiki w niskiej rozdzielczości): ostre tło z 6 kafli (oryginał 2752×1536; Roblox tnie
-- każdy obraz do 1024 px). Ramka kafli pokrywa ekran jak ScaleType Crop; kafle pokazują się dopiero, gdy wczytają
-- się wszystkie — do tego czasu widać stare tło 1024 px pod spodem.
local tlo = guiTlo:FindFirstChild("Background")
local kafle = tlo and tlo:FindFirstChild("Kafle")
if tlo then -- Karol 26.12: zanim obraz się wczyta, ekran jest jednolity (błękit tła), a nie przezroczysty
	tlo.BackgroundColor3, tlo.BackgroundTransparency = Color3.fromRGB(140, 196, 214), 0
end
if kafle then
	local function okryj()
		local s = tlo.AbsoluteSize
		if s.X <= 0 or s.Y <= 0 then return end
		local k = math.max(s.X / 2752, s.Y / 1536)
		kafle.Size = UDim2.fromOffset(math.ceil(2752 * k), math.ceil(1536 * k))
	end
	okryj()
	tlo:GetPropertyChangedSignal("AbsoluteSize"):Connect(okryj)
	task.spawn(function()
		local t0 = os.clock()
		while kafle.Parent and os.clock() - t0 < 20 do
			local gotowe = true
			for _, d in kafle:GetChildren() do
				if d:IsA("ImageLabel") and not d.IsLoaded then gotowe = false break end
			end
			if gotowe then
				for _, d in kafle:GetChildren() do
					if d:IsA("ImageLabel") then TS:Create(d, TweenInfo.new(0.25), { ImageTransparency = 0 }):Play() end
				end
				gui:SetAttribute("KafleMs", math.floor((os.clock() - t0) * 1000))
				return
			end
			task.wait(0.05)
		end
	end)
end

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

local czekaZapis = false -- true: zamiast wskazówek stoi NAPIS_ZAPISU
showTip(nextTip(), true)
task.spawn(function()
	while gui.Parent do
		task.wait(TIP_INTERVAL)
		if gui.Parent and not (czekaZapis and tip.Text == NAPIS_ZAPISU) then
			showTip(if czekaZapis then NAPIS_ZAPISU else nextTip())
		end
	end
end)

setProgress(0)
-- najpierw tło i części ekranu; domyślny ekran Robloxa znika dopiero potem (inaczej przez chwilę widać miasto z
-- samymi napisami — test Play 10.12)
-- (Karol 17.12) bez kafli ostrego tła: dociągają się w tle i nie opóźniają zejścia domyślnego ekranu
local czesci = {}
for _, g in { guiTlo, gui } do
	for _, d in g:GetDescendants() do
		if (d:IsA("ImageLabel") or d:IsA("ImageButton")) and not (kafle and d:IsDescendantOf(kafle)) then
			table.insert(czesci, d)
		end
	end
end
pcall(function() CP:PreloadAsync(czesci) end)
RF:RemoveDefaultLoadingScreen()
-- kafle zaraz po ekranie, przed zasobami gry (próba 17.12: w kolejce za ok. 1000 zasobami wczytały się po 8 s z 9)
local kafleWczytane = kafle == nil
if kafle then
	task.spawn(function()
		pcall(function() CP:PreloadAsync(kafle:GetChildren()) end)
		kafleWczytane = true
	end)
end

-- === Prawdziwe ładowanie: pierwszy widok gracza ===
local real = 0
local tProfil: number? = nil -- chwila, w której wiadomo, kto wchodzi (nowy czy wracający)
local tStart = os.clock()
task.spawn(function()
	if not game:IsLoaded() then game.Loaded:Wait() end
	local tk = os.clock()
	while not kafleWczytane and os.clock() - tk < 3 do task.wait(0.05) end -- (Karol 17.12) najpierw ostre tło
	-- nowy czy wracający? Serwer ustawia StanGraczaWczytany: false = zapis się wczytuje, true = gotowy, brak = bez zapisu
	local ja = Players.LocalPlayer
	local tp = os.clock()
	while os.clock() - tp < CZEKAJ_NA_PROFIL do
		local w = ja:GetAttribute("StanGraczaWczytany")
		if w == true or (w == nil and os.clock() - tp > BEZ_PROFILU_S) then break end
		czekaZapis = w == false and os.clock() - tp > NAPIS_ZAPISU_S
		task.wait(0.05)
	end
	czekaZapis = false
	tProfil = os.clock()
	local rasa = ja:GetAttribute("Race")
	local nowy = not (ja:GetAttribute("Class") and rasa)
	local korzenie = {}
	local function korzen(rodzic, nazwa)
		local o = rodzic and rodzic:FindFirstChild(nazwa)
		if o then table.insert(korzenie, o) end
	end
	local SG = game:GetService("StarterGui")
	table.insert(korzenie, game:GetService("MaterialService")) -- deski, bruk i cegła miasta (36 tekstur)
	if nowy then
		korzen(SG, "ClassSelect")
		korzen(RS, "WyborKlasyModele")
	else
		korzen(SG, "HUD")
		korzen(RS:FindFirstChild("KotyRasSwiat"), "Race_" .. tostring(rasa))
	end
	local assets = {}
	for _, k in korzenie do
		for _, d in k:GetDescendants() do
			if Z_TRESCIA[d.ClassName] then table.insert(assets, d) end
		end
	end
	local profil, gotowych, tw = os.clock() - tStart, 0, os.clock()
	if #assets > 0 then
		-- jedna lista: Roblox pobiera wiele plików naraz, a pasek liczy każdy gotowy plik
		pcall(function()
			CP:PreloadAsync(assets, function()
				gotowych += 1
				real = math.min(gotowych / #assets, 0.99)
			end)
		end)
	end
	real = 1
	print(("[Ladowanie] pierwszy widok (%s): %d obiektów w %.1f s, zapis gracza po %.1f s"):format(
		if nowy then "nowy gracz" else "powrót", #assets, os.clock() - tw, profil))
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
	-- limit MAX_REAL dopiero, gdy wiadomo, kto wchodzi (a po późnym zapisie jeszcze 6 s na pierwszy widok)
	local teraz = os.clock()
	local po = teraz - t0 > NAJDLUZEJ or (tProfil ~= nil and teraz > math.max(t0 + MAX_REAL, tProfil + 6))
	local gotowe = if po then 1 else real
	local target = math.min(gotowe, fake((os.clock() - t0) / MIN_DURATION))
	shown += (target - shown) * math.min(1, dt * 10)
	if target >= 1 and shown > 0.995 then shown = 1 end
	setProgress(shown)
end
task.wait(HOLD_AT_100)
Players.LocalPlayer:SetAttribute("LoadingDone", true) -- sygnał dla HUDClient
print(("[Ladowanie] ekran zamknięty po %.1f s (wczytane %d%%)"):format(os.clock() - tStart, math.floor(real * 100)))

for _, g in { guiTlo, gui } do
	local cg = Instance.new("CanvasGroup")
	cg.Size, cg.BackgroundTransparency = UDim2.fromScale(1, 1), 1
	cg.Parent = g
	for _, c in ipairs(g:GetChildren()) do if c ~= cg then c.Parent = cg end end
	TS:Create(cg, TweenInfo.new(0.6), { GroupTransparency = 1 }):Play()
end
task.wait(0.65)
gui:Destroy()
guiTlo:Destroy()
