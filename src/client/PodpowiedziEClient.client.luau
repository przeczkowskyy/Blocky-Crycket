--!strict
-- Własne okienka podpowiedzi interakcji („E · Zagraj”) zamiast bazowych okienek ProximityPrompt Robloxa
-- (Paweł 28.11: „okna interakcji pod nasz kreskowy styl, z lekką ciemną obwódką, popodmieniać z tych bazowych”).
--
-- Jak to działa: każdy ProximityPrompt w Workspace dostaje u gracza styl Custom (zmiana tylko lokalna, na czas gry —
-- skrypty i części Karola, które tworzą podpowiedzi, nie są zmieniane), a ProximityPromptService.PromptShown /
-- PromptHidden rysuje naszą tabliczkę. Działanie podpowiedzi (klawisz, zasięg, przytrzymanie, Triggered) zostaje
-- silnikowe; dotyk i mysz obsługuje przycisk na tabliczce (InputHoldBegin / InputHoldEnd).
-- Wygląd (Candy Sky, makieta 27, Paweł 9.12): biała tabliczka, nazwa obiektu na niebieskiej pigułce, żółty klawisz,
-- kółka pada i dotyku, zielony pierścień przytrzymania — części z Higgsfield (Shared.CandyKit.Male, src/client/CandyMale).
-- Wyłączenie: atrybut gracza PodpowiedziWlasne = false przywraca bazowe okienka Robloxa.
local Players = game:GetService("Players")
local PPS = game:GetService("ProximityPromptService")
local UIS = game:GetService("UserInputService")
local TS = game:GetService("TweenService")
local RS = game:GetService("ReplicatedStorage")

local player = Players.LocalPlayer
local C = require(script.Parent:WaitForChild("CandyMale")) :: any
local Kit = require(RS:WaitForChild("Shared"):WaitForChild("CandyKit")) :: any
local TUSZ = Color3.fromRGB(46, 32, 34)
local GRANAT = Color3.fromHex("1A2C58")
local ZIELEN = Color3.fromRGB(88, 204, 72)

local NAZWY_KLAWISZY: { [Enum.KeyCode]: string } = {
	[Enum.KeyCode.ButtonX] = "X", [Enum.KeyCode.ButtonY] = "Y", [Enum.KeyCode.ButtonA] = "A", [Enum.KeyCode.ButtonB] = "B",
	[Enum.KeyCode.Return] = "↵", [Enum.KeyCode.Space] = "␣",
}

-- Paweł 29.11: okienka były za duże („połowę modelu NPC zasłania”) — wszystkie wymiary w pikselach mnoży K.
-- Na dotyk większe (przegląd 30.11.2026: tabliczka miała ok. 37 px wysokości, zalecane minimum to ok. 44 px).
-- Paweł 6.12: „trochę zmniejsz” — ok. 15% mniej (było 0,62 / 0,82); na dotyk tabliczka dalej ok. 44 px.
local K_ZWYKLE, K_DOTYK = 0.53, 0.74
local K = K_ZWYKLE
local function px(n: number): number
	return math.floor(n * K + 0.5)
end

local function wlaczone(): boolean
	return player:GetAttribute("PodpowiedziWlasne") ~= false
end

-- Pierścień przytrzymania (makieta 27, „HOLD (progress ring)”): biały pierścień z arkusza barwiony na zielono,
-- odsłaniany zgodnie z ruchem wskazówek zegara — dwie połówki przycinane ramką, w każdej gradient z ostrą granicą.
local function pierscienPostepu(rodzic: Instance): (number) -> ()
	local pole = C.obraz(rodzic, "Pierscien", { Name = "Postep", AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1.3, 1.3), ImageTransparency = 1, ZIndex = 3 })
	local polowki = {}
	for i, x in ipairs({ 0.5, 0 }) do
		local klip = Instance.new("Frame")
		klip.BackgroundTransparency, klip.ClipsDescendants = 1, true
		klip.Position, klip.Size = UDim2.fromScale(x, 0), UDim2.fromScale(0.5, 1)
		klip.ZIndex = 3
		klip.Parent = pole
		local r = Instance.new("ImageLabel")
		r.BackgroundTransparency, r.Image, r.ImageColor3 = 1, Kit.Male.Pierscien[1], ZIELEN
		r.Position, r.Size = UDim2.fromScale(if i == 1 then -1 else 0, 0), UDim2.fromScale(2, 1)
		r.ZIndex = 3
		local g = Instance.new("UIGradient")
		g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.5, 0),
			NumberSequenceKeypoint.new(0.501, 1), NumberSequenceKeypoint.new(1, 1) })
		g.Parent = r
		r.Parent = klip
		polowki[i] = { r = r, g = g }
	end
	return function(p: number)
		p = math.clamp(p, 0, 1)
		polowki[1].g.Rotation = math.min(p, 0.5) * 360
		polowki[1].r.Visible = p > 0
		polowki[2].g.Rotation = 180 + math.max(p - 0.5, 0) * 360
		polowki[2].r.Visible = p > 0.5
	end
end

type Okno = { gui: BillboardGui, skala: UIScale, polaczenia: { RBXScriptConnection } }
local okna: { [ProximityPrompt]: Okno } = {}

-- Wygląd według makiety 27 (Candy Sky): niebieska pigułka z nazwą obiektu nad białą tabliczką akcji; klawiatura —
-- żółty klawisz z literą, pad — niebieskie kółko z literą, dotyk — żółte kółko z łapką; przytrzymanie — zielony
-- pierścień wokół klawisza. Działanie (klawisz, zasięg, przytrzymanie, Triggered) zostaje silnikowe.
local function zbuduj(prompt: ProximityPrompt, wejscie: Enum.ProximityPromptInputType): Okno
	K = if wejscie == Enum.ProximityPromptInputType.Touch then K_DOTYK else K_ZWYKLE
	local maObiekt = prompt.ObjectText ~= ""
	local gui = Instance.new("BillboardGui")
	gui.Name = "PodpowiedzE"
	gui.AlwaysOnTop, gui.LightInfluence, gui.ResetOnSpawn = true, 0, false
	gui.Size = UDim2.fromOffset(px(300), px(if maObiekt then 116 else 84))
	gui.SizeOffset = Vector2.new(prompt.UIOffset.X / 300, 0.5 + prompt.UIOffset.Y / 116)
	gui.Adornee = prompt.Parent
	gui.Active = true
	local skala = Instance.new("UIScale")
	skala.Scale = 0.6
	skala.Parent = gui

	-- tabliczka akcji: biała pigułka, cała jest przyciskiem (dotyk i mysz)
	local tab = C.pigulka(gui, "Biala", { Name = "Tabliczka", AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.fromScale(0.5, 1), Size = UDim2.new(1, -px(36), 0, px(82)) }, "ImageButton")
	-- pigułka z nazwą obiektu (nad akcją, lekko na nią nachodzi)
	if maObiekt then
		local plak = C.pigulka(gui, "Niebieska", { Name = "Nazwa", AnchorPoint = Vector2.new(0.5, 0),
			Position = UDim2.fromScale(0.5, 0), Size = UDim2.new(0.64, 0, 0, px(42)), ZIndex = 2 })
		local l = C.napis(plak, string.upper(prompt.ObjectText), { AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.46), Size = UDim2.fromScale(0.84, 0.6), ZIndex = 2 }, px(24), math.max(1, px(2.5)))
		l.TextColor3 = Color3.new(1, 1, 1)
	end
	local klawisz: GuiObject
	local kod = if wejscie == Enum.ProximityPromptInputType.Gamepad then prompt.GamepadKeyCode else prompt.KeyboardKeyCode
	local tekst = NAZWY_KLAWISZY[kod] or UIS:GetStringForKeyCode(kod)
	if tekst == "" then
		tekst = kod.Name
	end
	local rozmiarKl = UDim2.fromOffset(px(62), px(62))
	if wejscie == Enum.ProximityPromptInputType.Touch then
		klawisz = C.obraz(tab, "GuzikZolty", { Size = rozmiarKl })
		local lapa = Instance.new("ImageLabel")
		lapa.BackgroundTransparency, lapa.Image, lapa.ScaleType = 1, Kit.Ikona.Lapa, Enum.ScaleType.Fit
		lapa.AnchorPoint, lapa.Position, lapa.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.46), UDim2.fromScale(0.6, 0.6)
		lapa.Parent = klawisz
	elseif wejscie == Enum.ProximityPromptInputType.Gamepad then
		klawisz = C.obraz(tab, "GuzikNiebieski", { Size = rozmiarKl })
		local l = C.napis(klawisz, tekst, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.45),
			Size = UDim2.fromScale(0.62, 0.62) }, px(42), math.max(1, px(3)))
		l.TextColor3 = Color3.new(1, 1, 1)
	else
		klawisz = C.obraz(tab, "Klawisz", { Size = rozmiarKl })
		local l = C.napis(klawisz, tekst, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.45),
			Size = UDim2.fromScale(0.6, 0.6) }, px(42), 0)
		l.TextColor3 = GRANAT
	end
	klawisz.AnchorPoint, klawisz.Position = Vector2.new(0, 0.5), UDim2.new(0, px(11), 0.5, 0)
	local akcja = C.napis(tab, string.upper(if prompt.ActionText ~= "" then prompt.ActionText else "Interact"),
		{ AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, px(84), 0.5, 0), Size = UDim2.new(1, -px(100), 0.6, 0),
			TextXAlignment = Enum.TextXAlignment.Left }, px(42), 0)
	akcja.TextColor3 = GRANAT

	-- pierścień przytrzymania (tylko gdy podpowiedź wymaga przytrzymania)
	local postep: ((number) -> ())? = nil
	local postepWartosc = Instance.new("NumberValue")
	if prompt.HoldDuration > 0 then
		postep = pierscienPostepu(klawisz)
		postep(0)
		postepWartosc.Changed:Connect(function(v)
			(postep :: any)(v)
		end)
	end

	local okno: Okno = { gui = gui, skala = skala, polaczenia = {} }
	local function dodaj(c: RBXScriptConnection)
		table.insert(okno.polaczenia, c)
	end
	dodaj(tab.InputBegan:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.Touch or input.UserInputType == Enum.UserInputType.MouseButton1 then
			prompt:InputHoldBegin()
		end
	end))
	dodaj(tab.InputEnded:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.Touch or input.UserInputType == Enum.UserInputType.MouseButton1 then
			prompt:InputHoldEnd()
		end
	end))
	dodaj(prompt.PromptButtonHoldBegan:Connect(function()
		TS:Create(skala, TweenInfo.new(0.08), { Scale = 0.94 }):Play()
		if postep then
			postepWartosc.Value = 0
			TS:Create(postepWartosc, TweenInfo.new(prompt.HoldDuration, Enum.EasingStyle.Linear), { Value = 1 }):Play()
		end
	end))
	dodaj(prompt.PromptButtonHoldEnded:Connect(function()
		TS:Create(skala, TweenInfo.new(0.18, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
		if postep then
			TS:Create(postepWartosc, TweenInfo.new(0.12), { Value = 0 }):Play()
		end
	end))
	gui.Parent = player:WaitForChild("PlayerGui")
	TS:Create(skala, TweenInfo.new(0.2, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	return okno
end

local function zamknij(prompt: ProximityPrompt)
	local okno = okna[prompt]
	if not okno then
		return
	end
	okna[prompt] = nil
	for _, c in ipairs(okno.polaczenia) do
		c:Disconnect()
	end
	local t = TS:Create(okno.skala, TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = 0.5 })
	t:Play()
	task.delay(0.12, function()
		okno.gui:Destroy()
	end)
end

PPS.PromptShown:Connect(function(prompt, wejscie)
	if prompt.Style ~= Enum.ProximityPromptStyle.Custom or not wlaczone() then
		return
	end
	zamknij(prompt)
	okna[prompt] = zbuduj(prompt, wejscie)
end)
PPS.PromptHidden:Connect(zamknij)

-- Paweł 29.11: przy scence wykluwania jajka podpowiedź „Buy egg” zasłaniała pół ekranu. Na czas każdej scenki
-- kinowej (kamera skryptowa: wyklucie jajka, otwieranie bramy, plansza mistrza gier) nasze okienka są schowane.
task.spawn(function()
	while true do
		local kino = workspace.CurrentCamera.CameraType == Enum.CameraType.Scriptable
		for _, okno in pairs(okna) do
			if okno.gui.Enabled == kino then
				okno.gui.Enabled = not kino
			end
		end
		task.wait(0.1)
	end
end)

-- każda podpowiedź w Workspace dostaje u gracza styl Custom (także te, które powstaną później)
local function przejmij(d: Instance)
	if d:IsA("ProximityPrompt") then
		if wlaczone() then
			if d.Style == Enum.ProximityPromptStyle.Default then
				d:SetAttribute("PodpowiedzBazowa", true)
				d.Style = Enum.ProximityPromptStyle.Custom
			end
		elseif d:GetAttribute("PodpowiedzBazowa") then
			d.Style = Enum.ProximityPromptStyle.Default
		end
	end
end
for _, d in ipairs(workspace:GetDescendants()) do
	przejmij(d)
end
workspace.DescendantAdded:Connect(przejmij)
player:GetAttributeChangedSignal("PodpowiedziWlasne"):Connect(function()
	for _, d in ipairs(workspace:GetDescendants()) do
		przejmij(d)
	end
end)

-- Tabliczki imion NPC (Paweł 28.11: „okienka z nazwami NPC — tylko napisy, bez tych przezroczystych ramek”).
-- Tabliczki tworzy skrypt NPC Karola (Workspace/NpcLokalni/<Npc>/Tabliczka/Nazwa); tu, tylko u gracza, znika ciemna
-- półprzezroczysta ramka, a napisy dostają ciemny obrys, żeby były czytelne na każdym tle. Skrypt Karola bez zmian.
local function bezRamki(gui: Instance)
	if not gui:IsA("BillboardGui") or gui.Name ~= "Nazwa" or not wlaczone() then
		return
	end
	for _, d in ipairs(gui:GetDescendants()) do
		if d:IsA("Frame") then
			d.BackgroundTransparency = 1
			for _, s in ipairs(d:GetChildren()) do
				if s:IsA("UIStroke") then
					s.Enabled = false
				end
			end
		elseif d:IsA("TextLabel") and not d:FindFirstChild("ObrysNapisu") then
			local s = Instance.new("UIStroke")
			s.Name = "ObrysNapisu"
			s.Thickness, s.Color = 2, TUSZ
			s.ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual
			s.Parent = d
		end
	end
end
local function pilnujNpc(folder: Instance)
	for _, d in ipairs(folder:GetDescendants()) do
		bezRamki(d)
	end
	folder.DescendantAdded:Connect(function(d)
		task.defer(function()
			bezRamki(d)
			local g = d:FindFirstAncestor("Nazwa")
			if g then
				bezRamki(g)
			end
		end)
	end)
end
local npc = workspace:FindFirstChild("NpcLokalni")
if npc then
	pilnujNpc(npc)
else
	workspace.ChildAdded:Connect(function(c)
		if c.Name == "NpcLokalni" then
			pilnujNpc(c)
		end
	end)
end
