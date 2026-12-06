--!strict
-- Własne okienka podpowiedzi interakcji („E · Zagraj”) zamiast bazowych okienek ProximityPrompt Robloxa
-- (Paweł 28.11: „okna interakcji pod nasz kreskowy styl, z lekką ciemną obwódką, popodmieniać z tych bazowych”).
--
-- Jak to działa: każdy ProximityPrompt w Workspace dostaje u gracza styl Custom (zmiana tylko lokalna, na czas gry —
-- skrypty i części Karola, które tworzą podpowiedzi, nie są zmieniane), a ProximityPromptService.PromptShown /
-- PromptHidden rysuje naszą tabliczkę. Działanie podpowiedzi (klawisz, zasięg, przytrzymanie, Triggered) zostaje
-- silnikowe; dotyk i mysz obsługuje przycisk na tabliczce (InputHoldBegin / InputHoldEnd).
-- Wygląd: kremowa tabliczka z ciemną obwódką, żółty klawisz z literą, nazwa obiektu na ciemnej plakietce nad akcją.
-- Grafiki z Higgsfield (zestaw PodpowiedzE, wgrane 28.11 za zgodą Pawła) — tabela OBRAZY; gdy pole jest puste,
-- element rysuje się ramką. Tabliczka i plakietka to kapsułki z trzech kawałków (końce się nie rozciągają).
-- Wyłączenie: atrybut gracza PodpowiedziWlasne = false przywraca bazowe okienka Robloxa.
local Players = game:GetService("Players")
local PPS = game:GetService("ProximityPromptService")
local UIS = game:GetService("UserInputService")
local TS = game:GetService("TweenService")

local player = Players.LocalPlayer
local FONT = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local TUSZ = Color3.fromRGB(46, 32, 34)
local KREM = Color3.fromRGB(252, 236, 200)
local ZLOTO = Color3.fromRGB(255, 204, 64)
local DREWNO = Color3.fromRGB(96, 62, 44)

-- po wgraniu grafik: rbxassetid tabliczki, plakietki nazwy, klawisza i przycisku dotyku (puste = rysowane ramki)
-- Paweł 28.11 (po próbie z grafikami): zostały rysowane ramki. Paweł 6.12: „podpowiedzi wgraj i je trochę zmniejsz” —
-- wracają grafiki z arkusza PodpowiedzE (wgrane 28.11).
local OBRAZY = {
	tabliczka = "rbxassetid://119604360960100", plakietka = "rbxassetid://124580803192008",
	klawisz = "rbxassetid://134291625316207", dotyk = "rbxassetid://93237524470876",
}
-- wycinek nieprzezroczystej części obrazu 512 × 512 (offset, rozmiar). Tabliczka i plakietka to kapsułki: `koniec`
-- = szerokość zaokrąglonego końca w pikselach wycinka. Paweł 6.12: tabliczka była „krzywo docięta” — 9-slice ściskał
-- końce w pionie (łuk końca zajmuje całą wysokość grafiki), więc kapsułka jest teraz składana z trzech kawałków:
-- lewy i prawy koniec w proporcji grafiki, środek rozciągany tylko w poziomie.
type Ciecie = { off: Vector2, roz: Vector2, koniec: number? }
local CIECIE: { [string]: Ciecie } = {
	tabliczka = { off = Vector2.new(10, 164), roz = Vector2.new(492, 184), koniec = 112 },
	plakietka = { off = Vector2.new(10, 170), roz = Vector2.new(492, 172), koniec = 104 },
	klawisz = { off = Vector2.new(8, 11), roz = Vector2.new(495, 490) },
	dotyk = { off = Vector2.new(8, 18), roz = Vector2.new(495, 476) },
}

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

local function obrys(rodzic: Instance, grubosc: number, kolor: Color3?)
	local s = Instance.new("UIStroke")
	s.Thickness, s.Color = grubosc, kolor or TUSZ
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Parent = rodzic
end
local function rog(rodzic: Instance, promien: number)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(promien, 0)
	c.Parent = rodzic
end
local function napis(rodzic: Instance, tekst: string, kolor: Color3, obrysTekstu: number): TextLabel
	local l = Instance.new("TextLabel")
	l.BackgroundTransparency = 1
	l.FontFace, l.TextScaled, l.TextColor3, l.Text = FONT, true, kolor, tekst
	if obrysTekstu > 0 then
		local s = Instance.new("UIStroke")
		s.Thickness, s.Color = obrysTekstu, TUSZ
		s.Parent = l
	end
	l.Parent = rodzic
	return l
end
local function kawalek(rodzic: Instance, obraz: string, off: Vector2, roz: Vector2): ImageLabel
	local i = Instance.new("ImageLabel")
	i.BackgroundTransparency, i.BorderSizePixel, i.Image, i.ScaleType = 1, 0, obraz, Enum.ScaleType.Stretch
	i.ImageRectOffset, i.ImageRectSize = off, roz
	i.Parent = rodzic
	return i
end
-- wys = wysokość elementu w pikselach (kapsułka liczy z niej szerokość końców)
local function tlo(rodzic: Instance, klucz: string, kolor: Color3, promien: number, wys: number?): GuiObject
	local obraz = OBRAZY[klucz] or ""
	if obraz ~= "" then
		local c = CIECIE[klucz]
		if c and c.koniec and wys then
			local pole = Instance.new("Frame")
			pole.BackgroundTransparency, pole.Size = 1, UDim2.fromScale(1, 1)
			local k = math.floor(c.koniec * wys / c.roz.Y + 0.5) -- szerokość końca na ekranie (proporcja grafiki)
			local lewy = kawalek(pole, obraz, c.off, Vector2.new(c.koniec, c.roz.Y))
			lewy.Size = UDim2.new(0, k, 1, 0)
			local prawy = kawalek(pole, obraz, c.off + Vector2.new(c.roz.X - c.koniec, 0), Vector2.new(c.koniec, c.roz.Y))
			prawy.AnchorPoint, prawy.Position, prawy.Size = Vector2.new(1, 0), UDim2.fromScale(1, 0), UDim2.new(0, k, 1, 0)
			-- środek zachodzi o 1 px na końce (bez szczeliny przy ułamkowych pikselach)
			local srodek = kawalek(pole, obraz, c.off + Vector2.new(c.koniec, 0), Vector2.new(c.roz.X - 2 * c.koniec, c.roz.Y))
			srodek.Position, srodek.Size = UDim2.fromOffset(k - 1, 0), UDim2.new(1, -2 * k + 2, 1, 0)
			pole.Parent = rodzic
			return pole
		end
		local i = Instance.new("ImageLabel")
		i.BackgroundTransparency, i.Image, i.ScaleType = 1, obraz, Enum.ScaleType.Stretch
		i.Size = UDim2.fromScale(1, 1)
		if c then
			i.ImageRectOffset, i.ImageRectSize = c.off, c.roz
		end
		i.Parent = rodzic
		return i
	end
	local f = Instance.new("Frame")
	f.BackgroundColor3, f.BorderSizePixel = kolor, 0
	f.Size = UDim2.fromScale(1, 1)
	rog(f, promien)
	obrys(f, 2)
	f.Parent = rodzic
	return f
end

type Okno = { gui: BillboardGui, skala: UIScale, pasek: Frame?, polaczenia: { RBXScriptConnection } }
local okna: { [ProximityPrompt]: Okno } = {}

local function zbuduj(prompt: ProximityPrompt, wejscie: Enum.ProximityPromptInputType): Okno
	K = if wejscie == Enum.ProximityPromptInputType.Touch then K_DOTYK else K_ZWYKLE
	local maObiekt = prompt.ObjectText ~= ""
	local gui = Instance.new("BillboardGui")
	gui.Name = "PodpowiedzE"
	gui.AlwaysOnTop, gui.LightInfluence, gui.ResetOnSpawn = true, 0, false
	gui.Size = UDim2.fromOffset(px(300), px(if maObiekt then 96 else 66))
	gui.SizeOffset = Vector2.new(prompt.UIOffset.X / 300, 0.5 + prompt.UIOffset.Y / 96)
	gui.Adornee = prompt.Parent
	gui.Active = true
	local skala = Instance.new("UIScale")
	skala.Scale = 0.6
	skala.Parent = gui

	-- plakietka z nazwą obiektu (nad akcją)
	if maObiekt then
		local plak = Instance.new("Frame")
		plak.BackgroundTransparency = 1
		plak.AnchorPoint, plak.Position, plak.Size = Vector2.new(0.5, 0), UDim2.fromScale(0.5, 0), UDim2.new(0.74, 0, 0, px(30))
		plak.Parent = gui
		tlo(plak, "plakietka", DREWNO, 0.5, px(30))
		local l = napis(plak, prompt.ObjectText, KREM, 0)
		l.AnchorPoint, l.Position, l.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.8, 0.56)
	end

	-- tabliczka akcji: klawisz po lewej, napis po prawej; cała jest przyciskiem (dotyk i mysz)
	local tab = Instance.new("TextButton")
	tab.Name = "Tabliczka"
	tab.Text, tab.BackgroundTransparency, tab.AutoButtonColor = "", 1, false
	tab.AnchorPoint, tab.Position, tab.Size = Vector2.new(0.5, 1), UDim2.fromScale(0.5, 1), UDim2.new(1, -px(8), 0, px(60))
	tab.Parent = gui
	tlo(tab, "tabliczka", KREM, 0.32, px(60))
	local klawisz = Instance.new("Frame")
	klawisz.BackgroundTransparency = 1
	-- Paweł 6.12: klawisz ma się mieścić w ramce — mniejszy i odsunięty od zaokrąglonego końca tabliczki
	klawisz.AnchorPoint, klawisz.Position, klawisz.Size = Vector2.new(0, 0.5), UDim2.new(0, px(17), 0.5, 0), UDim2.fromOffset(px(38), px(38))
	klawisz.Parent = tab
	if wejscie == Enum.ProximityPromptInputType.Touch then
		tlo(klawisz, "dotyk", Color3.fromRGB(64, 196, 204), 0.5)
		if OBRAZY.dotyk == "" then -- grafika ma już dłoń; bez grafiki rysujemy ją znakiem
			local l = napis(klawisz, "👆", Color3.new(1, 1, 1), 0)
			l.AnchorPoint, l.Position, l.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.62, 0.62)
		end
	else
		tlo(klawisz, "klawisz", ZLOTO, 0.24)
		local kod = if wejscie == Enum.ProximityPromptInputType.Gamepad then prompt.GamepadKeyCode else prompt.KeyboardKeyCode
		local tekst = NAZWY_KLAWISZY[kod] or UIS:GetStringForKeyCode(kod)
		if tekst == "" then
			tekst = kod.Name
		end
		local l = napis(klawisz, tekst, Color3.new(1, 1, 1), 2.5)
		l.AnchorPoint, l.Position, l.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.66, 0.66)
	end
	local akcja = napis(tab, if prompt.ActionText ~= "" then prompt.ActionText else "Interact", TUSZ, 0)
	akcja.AnchorPoint, akcja.Position, akcja.Size = Vector2.new(0, 0.5), UDim2.new(0, px(64), 0.5, 0), UDim2.new(1, -px(88), 0.5, 0)
	akcja.TextXAlignment = Enum.TextXAlignment.Left
	local limit = Instance.new("UITextSizeConstraint")
	limit.MaxTextSize, limit.MinTextSize = px(28), 8
	limit.Parent = akcja

	-- pasek przytrzymania (tylko gdy podpowiedź wymaga przytrzymania)
	local pasek: Frame? = nil
	if prompt.HoldDuration > 0 then
		local tor = Instance.new("Frame")
		tor.BackgroundColor3, tor.BorderSizePixel = Color3.fromRGB(214, 190, 150), 0
		tor.AnchorPoint, tor.Position, tor.Size = Vector2.new(0, 1), UDim2.new(0, px(64), 1, -px(10)), UDim2.new(1, -px(90), 0, math.max(3, px(5)))
		rog(tor, 0.5)
		tor.Parent = tab
		local p = Instance.new("Frame")
		p.BackgroundColor3, p.BorderSizePixel = Color3.fromRGB(96, 196, 84), 0
		p.Size = UDim2.fromScale(0, 1)
		rog(p, 0.5)
		p.Parent = tor
		pasek = p
	end

	local okno: Okno = { gui = gui, skala = skala, pasek = pasek, polaczenia = {} }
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
		if pasek then
			pasek.Size = UDim2.fromScale(0, 1)
			TS:Create(pasek, TweenInfo.new(prompt.HoldDuration, Enum.EasingStyle.Linear), { Size = UDim2.fromScale(1, 1) }):Play()
		end
	end))
	dodaj(prompt.PromptButtonHoldEnded:Connect(function()
		TS:Create(skala, TweenInfo.new(0.18, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
		if pasek then
			TS:Create(pasek, TweenInfo.new(0.12), { Size = UDim2.fromScale(0, 1) }):Play()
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
