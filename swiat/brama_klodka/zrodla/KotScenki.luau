--[[
	KotScenki — kot gracza w scenkach bram (ModuleScript; używają go KrolBramy i scenki bram krain).
	Kot to model kota ras Pawła (Workspace/KotyRasSwiatLokalne/<gracz>, KotRasySwiatClient) albo — bez niego — awatar.
	Ruch łap: klipy jako KeyframeSequence na stawach awatara R15 (rejestrowane w KeyframeSequenceProvider — działa
	w Studio, jak klipy kotów ras). Kot ras przepisuje pozę stawów awatara, gdy skrypt Animate postaci jest wyłączony
	(gałąź „skrypt przejął awatara” w KotRasySwiatClient; dawniej używał jej też trening AFK, który wypadł z gry
	30.11.2026) — bez kota widać zwykły awatar.

		Kot.kotGracza() → model kota (albo nil), prawa łapa (BasePart), głowa
		Kot.ruch(kontener) → r; r:graj(nazwa, przejscie), r:oddaj() (Animate wraca); klipy: lapie, skok, wisi, machanie
		Kot.W_PIESCI — klucz w pięści względem części łapy (główka wzdłuż −Z, lico wzdłuż −Y)
		Kot.kino() → k; Kot.kinoKoniec(k) — tryb kinowy: dwa czarne pasy u góry i u dołu ekranu (jak przy otwieraniu
		jajka, Paweł 29.11: „taki tryb kinowy… dwa paski czarne”); nazwa GUI zaczyna się od „Brama”, więc schowajGui go nie chowa
		Kot.przelotDostepny(kraina), Kot.przelot(kraina) → przelot kamery przez krainę za bramą jako ciąg dalszy scenki
		bramy (1.12.2026, Karol 30.11: otwarcie i przelot to jedna sekwencja; przelot gra pakiet swiat/cutscenka_biomu)
]]
local Players = game:GetService("Players")
local KSP = game:GetService("KeyframeSequenceProvider")
local CAS = game:GetService("ContextActionService")
local TweenService = game:GetService("TweenService")

local Kot = {}
local gracz = Players.LocalPlayer
Kot.W_PIESCI = CFrame.new(0, -0.05, 0) * CFrame.Angles(-math.pi / 2, 0, 0)
Kot.PASEK = 0.09 -- wysokość jednego pasa (ułamek ekranu) — ta sama co w scence jajka (JajkoKoroweClient)

------------------------------------------------------------------ tryb kinowy: czarne pasy
-- na czas scenek kinowych bez podpowiedzi E i bez sterowania dotykiem (przegląd 30.11.2026: E przy bramie przenosiło
-- gracza do Lasu w środku scenki króla, a drążek na telefonie ruszał postać); licznik, bo scenki bywają zagnieżdżone
-- (król → brama), a stan sprzed pierwszej wraca dopiero po ostatniej
local ProximityPromptService = game:GetService("ProximityPromptService")
local GuiService = game:GetService("GuiService")
local otwarteKina = 0
local przedKinem: { podpowiedzi: boolean, dotyk: boolean }? = nil
local function zablokuj()
	otwarteKina += 1
	if otwarteKina == 1 then
		przedKinem = { podpowiedzi = ProximityPromptService.Enabled, dotyk = GuiService.TouchControlsEnabled }
		ProximityPromptService.Enabled = false
		GuiService.TouchControlsEnabled = false
	end
end
local function zwolnij()
	otwarteKina = math.max(0, otwarteKina - 1)
	if otwarteKina == 0 and przedKinem then
		ProximityPromptService.Enabled = przedKinem.podpowiedzi
		GuiService.TouchControlsEnabled = przedKinem.dotyk
		przedKinem = nil
	end
end

function Kot.kino()
	local pg = gracz and gracz:FindFirstChildOfClass("PlayerGui")
	if not pg then
		return nil
	end
	local stary = pg:FindFirstChild("BramaKino")
	if stary then
		stary:Destroy()
	end
	local gui = Instance.new("ScreenGui")
	gui.Name = "BramaKino"
	gui.IgnoreGuiInset = true
	gui.DisplayOrder = 45
	gui.ResetOnSpawn = false
	local pasy = {}
	for _, gora in { true, false } do
		local f = Instance.new("Frame")
		f.Name = if gora then "Gora" else "Dol"
		f.BackgroundColor3 = Color3.new(0, 0, 0)
		f.BorderSizePixel = 0
		f.AnchorPoint = Vector2.new(0, if gora then 0 else 1)
		f.Position = UDim2.fromScale(0, if gora then 0 else 1)
		f.Size = UDim2.fromScale(1, 0)
		f.ZIndex = 3
		f.Parent = gui
		table.insert(pasy, f)
		TweenService:Create(f, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
			{ Size = UDim2.fromScale(1, Kot.PASEK) }):Play()
	end
	gui.Parent = pg
	local k = { gui = gui, pasy = pasy, aktywne = true }
	zablokuj()
	gui.Destroying:Connect(function() -- zapas: pasy usunięte bez kinoKoniec (nowa scenka, błąd)
		if k.aktywne then
			k.aktywne = false
			zwolnij()
		end
	end)
	return k
end

function Kot.kinoKoniec(k)
	if k and k.aktywne then
		k.aktywne = false
		zwolnij()
	end
	if not (k and k.gui and k.gui.Parent) then
		return
	end
	local ost = nil
	for _, f in k.pasy do
		ost = TweenService:Create(f, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Size = UDim2.fromScale(1, 0) })
		ost:Play()
	end
	task.delay(0.32, function()
		if k.gui then
			k.gui:Destroy()
		end
	end)
end

------------------------------------------------------------------ kot gracza: model kota ras (Paweł) albo awatar
function Kot.kotGracza()
	local char = gracz.Character
	local lok = workspace:FindFirstChild("KotyRasSwiatLokalne")
	local kot = lok and lok:FindFirstChild(gracz.Name)
	local lapa = kot and kot:FindFirstChild("RightHand")
	local glowa = kot and kot:FindFirstChild("Head")
	if not (lapa and lapa:IsA("BasePart")) then
		lapa = char and char:FindFirstChild("RightHand")
		glowa = char and char:FindFirstChild("Head")
	end
	return kot, lapa, glowa
end

-- klipy łap: KeyframeSequence na stawach awatara R15 (nazwy części), kąty w stopniach; y — przesunięcie bioder
local KOSCI = {
	{ "LowerTorso", "HumanoidRootPart" }, { "UpperTorso", "LowerTorso" }, { "Head", "UpperTorso" },
	{ "RightUpperArm", "UpperTorso" }, { "RightLowerArm", "RightUpperArm" }, { "RightHand", "RightLowerArm" },
	{ "LeftUpperArm", "UpperTorso" }, { "LeftLowerArm", "LeftUpperArm" }, { "LeftHand", "LeftLowerArm" },
	{ "RightUpperLeg", "LowerTorso" }, { "RightLowerLeg", "RightUpperLeg" }, { "RightFoot", "RightLowerLeg" },
	{ "LeftUpperLeg", "LowerTorso" }, { "LeftLowerLeg", "LeftUpperLeg" }, { "LeftFoot", "LeftLowerLeg" },
}

local function sekwencja(nazwa, klatki, petla)
	local ks = Instance.new("KeyframeSequence")
	ks.Name = nazwa
	ks.Loop = petla == true
	ks.Priority = Enum.AnimationPriority.Action4
	for _, kl in klatki do
		local kf = Instance.new("Keyframe")
		kf.Time = kl[1]
		local pozy = { HumanoidRootPart = Instance.new("Pose") }
		pozy.HumanoidRootPart.Name = "HumanoidRootPart"
		pozy.HumanoidRootPart.Weight = 0
		pozy.HumanoidRootPart.Parent = kf
		for _, para in KOSCI do
			local p = Instance.new("Pose")
			p.Name = para[1]
			local w = kl[2][para[1]]
			if w then
				p.CFrame = CFrame.new(0, w[4] or 0, 0) * CFrame.Angles(math.rad(w[1]), math.rad(w[2]), math.rad(w[3]))
			end
			p.Weight = 1
			p.EasingStyle = Enum.PoseEasingStyle.Cubic
			p.EasingDirection = Enum.PoseEasingDirection.InOut
			p.Parent = pozy[para[2]]
			pozy[para[1]] = p
		end
		kf.Parent = ks
	end
	return ks
end

-- R15 (przód −Z): rx > 0 unosi rękę albo nogę do przodu, rz > 0 odchyla prawą rękę na zewnątrz (lewą: rz < 0);
-- tułów: rx > 0 odchyla w tył; głowa: rx > 0 w górę
local KLIPY_KOTA = {
	lapie = { -- łapanie oburącz, przyciągnięcie, „mam go!” z kluczem w górze
		{ 0, {} },
		{ 0.22, { RightUpperArm = { 125, 0, 22 }, LeftUpperArm = { 125, 0, -22 }, RightLowerArm = { 15, 0, 0 },
			LeftLowerArm = { 15, 0, 0 }, UpperTorso = { 8, 0, 0 }, Head = { 14, 0, 0 } } },
		{ 0.5, { RightUpperArm = { 92, 0, -18 }, LeftUpperArm = { 92, 0, 18 }, RightLowerArm = { 62, 0, 0 },
			LeftLowerArm = { 62, 0, 0 }, UpperTorso = { -6, 0, 0 }, Head = { -4, 0, 0 }, LowerTorso = { 0, 0, 0, -0.14 },
			RightUpperLeg = { 24, 0, 0 }, LeftUpperLeg = { 24, 0, 0 }, RightLowerLeg = { -38, 0, 0 }, LeftLowerLeg = { -38, 0, 0 },
			RightFoot = { 14, 0, 0 }, LeftFoot = { 14, 0, 0 } } },
		{ 0.78, { RightUpperArm = { 168, 0, 12 }, RightLowerArm = { 8, 0, 0 }, LeftUpperArm = { 24, 0, -28 },
			LeftLowerArm = { 80, 0, 0 }, UpperTorso = { 4, -12, 0 }, Head = { 10, -12, 0 }, LowerTorso = { 0, 0, 0, 0.06 } } },
		{ 1.2, { RightUpperArm = { 160, 0, 8 }, RightLowerArm = { 14, 0, 0 }, LeftUpperArm = { 20, 0, -26 },
			LeftLowerArm = { 84, 0, 0 }, UpperTorso = { 2, -8, 0 }, Head = { 6, -8, 0 } } },
		{ 1.45, { RightUpperArm = { 62, 0, 0 }, RightLowerArm = { 48, 0, 0 } } },
	},
	skok = { -- przysiad, wyskok z łapami w górze, wbicie klucza
		{ 0, { RightUpperArm = { 62, 0, 0 }, RightLowerArm = { 48, 0, 0 } } },
		{ 0.2, { LowerTorso = { 0, 0, 0, -0.22 }, UpperTorso = { -16, 0, 0 }, RightUpperLeg = { 42, 0, 0 },
			LeftUpperLeg = { 42, 0, 0 }, RightLowerLeg = { -64, 0, 0 }, LeftLowerLeg = { -64, 0, 0 }, RightFoot = { 22, 0, 0 },
			LeftFoot = { 22, 0, 0 }, RightUpperArm = { -28, 0, 8 }, LeftUpperArm = { -28, 0, -8 }, RightLowerArm = { 20, 0, 0 } } },
		{ 0.36, { RightUpperArm = { 172, 0, 0 }, LeftUpperArm = { 160, 0, -10 }, UpperTorso = { 6, 0, 0 },
			RightUpperLeg = { -12, 0, 0 }, LeftUpperLeg = { -12, 0, 0 }, RightFoot = { -20, 0, 0 }, LeftFoot = { -20, 0, 0 } } },
		{ 0.6, { RightUpperArm = { 165, 0, 0 }, LeftUpperArm = { 165, 0, 0 }, RightUpperLeg = { 58, 0, 6 },
			LeftUpperLeg = { 58, 0, -6 }, RightLowerLeg = { -84, 0, 0 }, LeftLowerLeg = { -84, 0, 0 }, Head = { 12, 0, 0 } } },
	},
	wisi = { -- wisi na kluczu: łapy w górze, nogi dyndają i kopią na zmianę
		{ 0, { RightUpperArm = { 174, 0, 2 }, LeftUpperArm = { 174, 0, -2 }, Head = { 16, 0, 0 }, UpperTorso = { 4, 0, 0 },
			RightUpperLeg = { 24, 0, 6 }, LeftUpperLeg = { -14, 0, -6 }, RightLowerLeg = { -30, 0, 0 }, LeftLowerLeg = { -10, 0, 0 } } },
		{ 0.22, { RightUpperArm = { 174, 0, 2 }, LeftUpperArm = { 174, 0, -2 }, Head = { 16, 8, 0 }, UpperTorso = { 4, 10, 0 },
			RightUpperLeg = { -14, 0, 6 }, LeftUpperLeg = { 26, 0, -6 }, RightLowerLeg = { -10, 0, 0 }, LeftLowerLeg = { -34, 0, 0 } } },
		{ 0.44, { RightUpperArm = { 174, 0, 2 }, LeftUpperArm = { 174, 0, -2 }, Head = { 16, 0, 0 }, UpperTorso = { 4, 0, 0 },
			RightUpperLeg = { 24, 0, 6 }, LeftUpperLeg = { -14, 0, -6 }, RightLowerLeg = { -30, 0, 0 }, LeftLowerLeg = { -10, 0, 0 } } },
	},
	machanie = { -- kot macha królowi na pożegnanie
		{ 0, {} },
		{ 0.2, { RightUpperArm = { 20, 0, 150 }, RightLowerArm = { 0, 0, 10 }, Head = { 6, 0, 0 } } },
		{ 0.4, { RightUpperArm = { 20, 0, 150 }, RightLowerArm = { 0, 0, -25 } } },
		{ 0.6, { RightUpperArm = { 20, 0, 150 }, RightLowerArm = { 0, 0, 20 } } },
		{ 0.8, { RightUpperArm = { 20, 0, 150 }, RightLowerArm = { 0, 0, -25 } } },
		{ 1.1, {} },
	},
}

local Ruch = {}
Ruch.__index = Ruch

-- rejestracja klipów trwa (próba 29.11: ok. 3,5 s za cztery klipy) — raz na sesję i zawczasu, przy wczytaniu modułu
local idKlipow = {}
local rejestracja = false
function Kot.przygotuj()
	if rejestracja then
		while rejestracja == "trwa" do
			task.wait()
		end
		return
	end
	rejestracja = "trwa"
	for nazwa, klatki in KLIPY_KOTA do
		local ok, id = pcall(function()
			return KSP:RegisterKeyframeSequence(sekwencja("BramaKot_" .. nazwa, klatki, nazwa == "wisi"))
		end)
		if ok then
			idKlipow[nazwa] = id
		end
	end
	rejestracja = "gotowe"
end
task.spawn(Kot.przygotuj)

function Kot.ruch(kontener)
	local char = gracz.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local animator = hum and hum:FindFirstChildOfClass("Animator")
	local self = setmetatable({ char = char, hum = hum, animator = animator, tory = {}, kontener = kontener }, Ruch)
	if not animator then
		return self
	end
	-- wczytanie śladów w tle (próba 29.11: wczytanie przed scenką opóźniało jej start o ok. 3 s); pierwszy klip kota
	-- jest potrzebny dopiero przy łapaniu klucza
	task.spawn(function()
		Kot.przygotuj()
		for nazwa in KLIPY_KOTA do
			local id = idKlipow[nazwa]
			if id then
				local a = Instance.new("Animation")
				a.AnimationId = id
				local ok2, t = pcall(function()
					return animator:LoadAnimation(a)
				end)
				if ok2 then
					self.tory[nazwa] = t
				end
			end
		end
	end)
	return self
end

-- przejęcie pozy: skrypt Animate wyłączony (kot ras przepisuje wtedy stawy awatara), inne ślady zatrzymane
function Ruch:przejmij()
	local animate = self.char and self.char:FindFirstChild("Animate")
	if animate and animate:IsA("LocalScript") and not animate.Disabled then
		animate.Disabled = true
		self.wylaczyl = animate
	end
	if self.animator then
		for _, t in self.animator:GetPlayingAnimationTracks() do
			local nasz = false
			for _, m in self.tory do
				nasz = nasz or m == t
			end
			if not nasz then
				t:Stop(0.1)
			end
		end
	end
end

function Ruch:graj(nazwa, przejscie)
	local t = self.tory[nazwa]
	for n, inny in self.tory do
		if n ~= nazwa and inny.IsPlaying then
			inny:Stop(przejscie or 0.12)
		end
	end
	if t then
		self:przejmij()
		t:Play(przejscie or 0.12)
		if self.kontener then
			self.kontener:SetAttribute("KrolKotKlip", nazwa)
		end
	end
	return t
end

function Ruch:oddaj()
	for _, t in self.tory do
		if t.IsPlaying then
			t:Stop(0.2)
		end
	end
	if self.wylaczyl and self.wylaczyl.Parent then
		self.wylaczyl.Disabled = false
	end
	self.wylaczyl = nil
end

-- sterowanie postacią na czas scenki: PlayerModule (gdy jest — w tej grze w PlayerScripts go nie ma: próba 29.11,
-- WaitForChild czekał 3 s na nic) albo pochłanianie klawiszy ruchu i skoku (ContextActionService, wysoki priorytet)
local KLAWISZE = { Enum.KeyCode.W, Enum.KeyCode.A, Enum.KeyCode.S, Enum.KeyCode.D, Enum.KeyCode.Up, Enum.KeyCode.Down,
	Enum.KeyCode.Left, Enum.KeyCode.Right, Enum.KeyCode.Space, Enum.KeyCode.Thumbstick1, Enum.KeyCode.ButtonA,
	Enum.PlayerActions.CharacterForward, Enum.PlayerActions.CharacterBackward, Enum.PlayerActions.CharacterLeft,
	Enum.PlayerActions.CharacterRight, Enum.PlayerActions.CharacterJump }
function Kot.sterowanie(wlacz)
	local ps = gracz and gracz:FindFirstChild("PlayerScripts")
	local pm = ps and ps:FindFirstChild("PlayerModule", true)
	if pm and pm:IsA("ModuleScript") then
		pcall(function()
			local c = require(pm):GetControls()
			if wlacz then
				c:Enable()
			else
				c:Disable()
			end
		end)
	end
	pcall(function()
		if wlacz then
			CAS:UnbindAction("BramaScenkaBlokada")
		else
			CAS:BindActionAtPriority("BramaScenkaBlokada", function()
				return Enum.ContextActionResult.Sink
			end, false, Enum.ContextActionPriority.High.Value + 100, table.unpack(KLAWISZE))
		end
	end)
end

-- GUI gracza na czas scenki: włączone ScreenGui (poza dymkami scenek) wyłączone, potem przywrócone tak, jak były
function Kot.schowajGui()
	local pg = gracz and gracz:FindFirstChildOfClass("PlayerGui")
	local lista = {}
	if not pg then
		return lista
	end
	for _, g in pg:GetChildren() do
		if g:IsA("ScreenGui") and g.Enabled and not string.find(g.Name, "Brama", 1, true) then
			g.Enabled = false
			table.insert(lista, g)
		end
	end
	return lista
end

function Kot.pokazGui(lista)
	for _, g in lista or {} do
		if g.Parent then
			g.Enabled = true
		end
	end
end

------------------------------------------------------------------ przelot przez krainę zaraz po otwarciu bramy
-- Karol, sesja główna 30.11.2026: otwarcie bramy i przelot kamery przez krainę za nią (D-077, pakiet
-- swiat/cutscenka_biomu, Workspace/CutscenkaBiomu) to JEDNA sekwencja. Scenka bramy nie oddaje kamery graczowi:
-- zostawia ją na ostatnim ujęciu (atrybut kamery PrzelotPoBramie = id krainy — klient cutscenki przyjmuje wtedy kamerę
-- Scriptable zamiast odmówić) i prosi serwer cutscenki o przelot („zamow”). Serwer sprawdza prawo wejścia i „widział”,
-- zapisuje „widział” (przy wejściu do krainy przelot się nie powtórzy) i gra przelot jak przy pierwszym wejściu; po nim
-- kamerę za plecy gracza oddaje klient cutscenki. Pasy kinowe, E i drążek zostają wyłączone przez całą sekwencję
-- (zwalnia je scenka bramy po powrocie). Pomijanie bez zmian: decyduje przełącznik pakietu cutscenki.
Kot.PRZEKAZANIE = "PrzelotPoBramie"

local function cutscenka()
	local c = workspace:FindFirstChild("CutscenkaBiomu")
	local z = c and c:FindFirstChild("Zdalne")
	z = z and z:FindFirstChild("ZdarzeniaCutscenki")
	if c and z and z:IsA("RemoteEvent") then
		return c, z
	end
	return nil, nil
end

-- czy przelot tej krainy może zagrać od razu (pakiet stoi, przejął krainę, klient gotowy, nic innego nie trwa)
function Kot.przelotDostepny(kraina): boolean
	local c = cutscenka()
	return type(kraina) == "string" and c ~= nil and c:GetAttribute("Przejmuje_" .. kraina) == true
		and c:GetAttribute("KlientGotowy") == true and c:GetAttribute("KlientTrwa") ~= true
end

-- przelot krainy jako ciąg dalszy scenki bramy (kamera Scriptable na ostatnim ujęciu, Heartbeat scenki odłączony).
-- true = przelot zagrał i kamera jest już za graczem (Custom); false = przelotu nie ma (brak pakietu, już obejrzany,
-- odmowa serwera albo klienta) — wtedy kamerę oddaje scenka bramy jak dotąd.
function Kot.przelot(kraina): boolean
	if not Kot.przelotDostepny(kraina) then
		return false
	end
	local c, z = cutscenka()
	local kam = workspace.CurrentCamera
	local odp: boolean? = nil
	local pol = z.OnClientEvent:Connect(function(polecenie, a, b)
		if polecenie == "zamowienie" and a == kraina then
			odp = b == true
		end
	end)
	kam:SetAttribute(Kot.PRZEKAZANIE, kraina)
	local ok, zagral = pcall(function()
		z:FireServer("zamow", kraina)
		local t0 = os.clock()
		while odp == nil and os.clock() - t0 < 3 do
			task.wait()
		end
		if odp ~= true then
			return false
		end
		-- klient cutscenki przejmuje kamerę (zasłona) po uspokojeniu serwera (0,5 s) i pytaniu
		t0 = os.clock()
		while c.Parent and c:GetAttribute("KlientTrwa") ~= true and os.clock() - t0 < 6 do
			task.wait()
		end
		if c:GetAttribute("KlientTrwa") ~= true then
			return false
		end
		t0 = os.clock()
		while c.Parent and c:GetAttribute("KlientTrwa") == true and os.clock() - t0 < 90 do
			task.wait(0.1)
		end
		return true
	end)
	pol:Disconnect()
	kam:SetAttribute(Kot.PRZEKAZANIE, nil)
	if not ok then
		warn("[KotScenki] przelot " .. tostring(kraina) .. ": " .. tostring(zagral))
	end
	-- kamera już u gracza tylko wtedy, gdy klient cutscenki ją oddał (Custom) — inaczej oddaje scenka bramy
	return ok and zagral == true and workspace.CurrentCamera.CameraType == Enum.CameraType.Custom
end

return Kot
