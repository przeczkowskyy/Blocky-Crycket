--[[
	OknaLosowania — wspólne klocki okien kuźni i enchantera (Paweł 1.12.2026): napisy, przyciski, bęben losujący,
	animacja rzadkiego trafienia, karta wyniku i tabela szans pod przyciskiem „?”.
	Bęben tylko ODGRYWA wynik, który już wylosował dostawca danych (docelowo serwer Karola) — sam niczego nie losuje.
]]
local TS = game:GetService("TweenService")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local Debris = game:GetService("Debris")
local RS = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService") -- Karol 30.12 (zadanie: skracanie animacji)
local TextService = game:GetService("TextService") -- Karol 18.12 (zadanie: tabela „?” na telefonie): wysokość opisów

local Icons = require(RS:WaitForChild("Shared"):WaitForChild("SkillTreeIcons"))
-- wygląd Candy Sky (makiety 30–35): części z Shared.CandyKit.Kuznia, napisy i płytki z CandyRama
local Kit = require(RS:WaitForChild("Shared"):WaitForChild("CandyKit")) :: any
local CandyOkno = require(RS:WaitForChild("Shared"):WaitForChild("CandyOkno")) :: any
local Rama = require(script.Parent:WaitForChild("CandyRama")) :: any

local M = {}
M.INK = Color3.fromRGB(20, 14, 18)
M.GOLD = Color3.fromRGB(255, 226, 96)
M.FONT = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
M.Icons = Icons
local QUICK = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local POP = TweenInfo.new(0.36, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
M.QUICK, M.POP = QUICK, POP
local SND = { tick = 106984966606682, charge = 94077390731779, boom = 94978851787238, shine = 130378474223829,
	fanfare = 9045751375, hit = 9113959343 }

function M.new(class: string, props: { [string]: any }, parent: Instance?): any
	local o = Instance.new(class)
	for k, v in pairs(props) do
		(o :: any)[k] = v
	end
	o.Parent = parent
	return o
end
local new = M.new

function M.label(parent: Instance?, s: string, props: { [string]: any }, stroke: number?): TextLabel
	local t = new("TextLabel", { BackgroundTransparency = 1, FontFace = M.FONT, Text = s, TextColor3 = Color3.new(1, 1, 1),
		TextScaled = true, Active = false }, nil)
	for k, v in pairs(props) do
		(t :: any)[k] = v
	end
	new("UIStroke", { Color = M.INK, Thickness = stroke or 2.5, LineJoinMode = Enum.LineJoinMode.Round }, t)
	t.Parent = parent
	return t
end
local label = M.label

function M.pressable(b: GuiButton): UIScale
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
	return sc
end

function M.sound(name: string, volume: number, speed: number?)
	local s = new("Sound", { SoundId = "rbxassetid://" .. SND[name], Volume = volume, PlaybackSpeed = speed or 1 }, SoundService)
	s:Play()
	Debris:AddItem(s, 6)
end

-- płyta 9-polowa z grafiki (panel) albo — gdy grafiki brak — ciemny zaokrąglony prostokąt
-- image: asset id albo { image = asset id, slice = Rect } — każda płyta ma własne pole środka (różne rozmiary grafik)
function M.plyta(parent: Instance?, image: any, props: { [string]: any }): GuiObject
	local p
	local slice: Rect? = nil
	if type(image) == "table" then
		slice, image = image.slice, image.image
	end
	if image and image ~= "" then
		p = new("ImageLabel", { BackgroundTransparency = 1, Image = image, ScaleType = Enum.ScaleType.Slice,
			SliceCenter = slice or Rect.new(90, 90, 422, 422), SliceScale = 0.3, Active = true }, nil)
	else
		p = new("Frame", { BackgroundColor3 = Color3.fromRGB(26, 22, 40), BorderSizePixel = 0, Active = true }, nil)
		new("UICorner", { CornerRadius = UDim.new(0.08, 0) }, p)
		new("UIStroke", { Color = M.INK, Thickness = 4 }, p)
	end
	for k, v in pairs(props) do
		(p :: any)[k] = v
	end
	p.Parent = parent
	return p
end

------------------------------------------------------------ scenka w świecie (animacja kowala / maga — Karol)
-- Na czas scenki okno znika, a bęben kręci się z boku ekranu, żeby nie zasłaniać animacji (Paweł 1.12.2026).
-- Sygnał dla skryptu scenki: ReplicatedStorage.ScenkaLosowania (BindableEvent, po stronie klienta):
--   Fire("start", "kuznia" | "enchanter", { czas = sekundy kręcenia bębna, rodzaj = … })  — okno właśnie zniknęło
--   Fire("koniec", "kuznia" | "enchanter")                                                — gracz zamknął kartę wyniku
-- Bęben ma jedno pole i stoi na dole ekranu. Położenie można zmienić atrybutami tego obiektu:
-- BebenStrona = "dol" | "gora" | "prawa" | "lewa" (domyślnie dół), BebenWysokosc = ułamek wysokości ekranu (domyślnie 0.16).
local sygnalScenki = RS:FindFirstChild("ScenkaLosowania")
if not sygnalScenki then
	sygnalScenki = new("BindableEvent", { Name = "ScenkaLosowania" }, RS)
end
M.CZAS_BEBNA = 3.3

-- Kamera kinowa (KinoLosowania, Paweł 5.12.2026): etapy "start" / "wynik" (bęben stanął) / "koniec"; pole dane.gui
-- (okno, które ma zostać widoczne) nie idzie dalej w sygnale.
local okKino, Kino = pcall(function()
	return require(script.Parent:WaitForChild("KinoLosowania", 10)) :: any
end)
-- Karol 30.12 (zadanie: skracanie animacji): dotknięcie ekranu, Spacja, Enter albo A na padzie skraca scenkę. W poradniku pierwsza
-- scenka każdego rodzaju gra w całości; później i po poradniku można skrócić każdą.
local widziane: { [string]: boolean } = {}
function M.wolnoSkrocic(rodzaj: string): boolean
	return widziane[rodzaj] == true or game:GetService("Players").LocalPlayer:GetAttribute("PoradnikTrwa") ~= true
end
-- Zwraca { wcisniety, czekaj(s, najmniej), koniec() }: czekaj trwa s sekund, a po dotknięciu tylko tyle, żeby od początku
-- czekania minęło `najmniej`; koniec() zdejmuje warstwę dotyku i napis.
function M.skrot(warstwa: GuiObject, rodzaj: string): any
	local s: any = { wcisniety = false }
	local polaczenie: RBXScriptConnection? = nil
	local b: TextButton? = nil
	function s.czekaj(czas: number, najmniej: number)
		local t0 = os.clock()
		while os.clock() - t0 < (if s.wcisniety then math.min(najmniej, czas) else czas) do
			task.wait()
		end
	end
	function s.koniec()
		if polaczenie then
			polaczenie:Disconnect()
			polaczenie = nil
		end
		if b then
			b:Destroy()
			b = nil
		end
	end
	if not M.wolnoSkrocic(rodzaj) then
		return s
	end
	local od = os.clock() + 0.35 -- drugie szybkie dotknięcie przycisku FORGE nie skraca scenki
	local napis: TextLabel
	local function skroc()
		if s.wcisniety or os.clock() < od then
			return
		end
		s.wcisniety = true
		napis.Visible = false
	end
	local guzik = new("TextButton", { Name = "Skrot", Text = "", AutoButtonColor = false, Selectable = false, BackgroundTransparency = 1,
		Size = UDim2.fromScale(1, 1), ZIndex = 58 }, warstwa)
	guzik:SetAttribute("BezDzwieku", true)
	b = guzik
	napis = label(guzik, "TAP TO SKIP", { Name = "Napis", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.957),
		Size = UDim2.fromScale(0.4, 0.05), TextColor3 = M.GOLD, ZIndex = 59 }, 3)
	new("UISizeConstraint", { MinSize = Vector2.new(0, 18) }, napis)
	-- napis w środku dolnego pasa kinowego; gdy warstwa kończy się wyżej (telefon: pasek gestów) — tuż nad pasem
	local function ustawNapis()
		local pg = game:GetService("Players").LocalPlayer:FindFirstChildOfClass("PlayerGui")
		local kino = pg and pg:FindFirstChild("KinoPasy")
		local wys = warstwa.AbsoluteSize.Y
		if not (kino and kino:IsA("ScreenGui")) or wys <= 0 or not napis.Parent then
			return
		end
		local dol = kino.AbsolutePosition.Y + kino.AbsoluteSize.Y
		local pas, pol = kino.AbsoluteSize.Y * 0.085, math.max(18, wys * 0.05) * 0.54 + 3
		local y = dol - pas / 2
		if y + pol > warstwa.AbsolutePosition.Y + wys then
			y = dol - pas - pol - 4
		end
		napis.Position = UDim2.fromScale(0.5, (y - warstwa.AbsolutePosition.Y) / wys)
	end
	ustawNapis()
	task.delay(0.15, ustawNapis)
	task.delay(0.6, ustawNapis)
	TS:Create(new("UIScale", {}, napis), TweenInfo.new(0.7, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Scale = 1.08 }):Play()
	guzik.Activated:Connect(skroc)
	polaczenie = UIS.InputBegan:Connect(function(io)
		if io.KeyCode == Enum.KeyCode.Space or io.KeyCode == Enum.KeyCode.Return or io.KeyCode == Enum.KeyCode.ButtonA then
			skroc()
		end
	end)
	return s
end

function M.scenka(etap: string, rodzaj: string, dane: any?)
	if etap == "koniec" then
		widziane[rodzaj] = true
	end
	if okKino and type(Kino) == "table" and type(Kino[etap]) == "function" then
		local ok, blad = pcall(Kino[etap], rodzaj, dane)
		if not ok then
			warn("[KinoLosowania] " .. tostring(blad))
		end
	end
	local dalej = dane
	if type(dane) == "table" then -- do sygnału bez okna i bez funkcji (sakwa biżuterii podaje wywołania zwrotne)
		dalej = table.clone(dane)
		dalej.gui = nil
		for k, v in dalej do
			if type(v) == "function" then
				dalej[k] = nil
			end
		end
	end
	(sygnalScenki :: BindableEvent):Fire(etap, rodzaj, dalej)
end

------------------------------------------------------------ bęben (Candy Sky, makieta 35)
-- Rama z grafiki (Shared.CandyKit.Kuznia.Beben: jasnoniebieska obwódka, granatowe okno ze złotą ramką i trójkątami
-- po bokach); w oknie przewija się taśma błyszczących pigułek w barwie rzadkości, z ikoną po lewej (ikona rzadkości
-- w kuźni, ikona zaklęcia w enchanterze) i napisem. Wynikowa pigułka staje na środku, sąsiednie wystają z góry i z dołu.
-- pola = { { tekst, kolor, ikona? } }; wynik = indeks pola, na którym bęben staje (podaje go dostawca danych).
-- ramka: ignorowana (zgodność ze starym wywołaniem) — rama jest zawsze z CandyKit.
-- opcje.scenka = true: bez przyciemnienia, bęben przy krawędzi ekranu (atrybuty BebenStrona, BebenWysokosc).
-- opcje.skrot (M.skrot): po dotknięciu bęben dojeżdża do wyniku w 0,25 s (Karol 30.12 (zadanie: skracanie animacji)).
local OKNO_BEBNA = { 96 / 1024, 101 / 427, 928 / 1024, 305 / 427 } -- granatowe okno w ramie bębna (ułamki obrazu)
local KROK, KAFEL = 0.9, 0.78 -- odstęp kolejnych pigułek i ich wysokość w ułamkach wysokości okna taśmy
function M.beben(warstwa: GuiObject, _ramka: any, pola: { any }, wynik: number, onDone: () -> (), opcje: any?)
	local scenka = opcje ~= nil and opcje.scenka == true
	local B = Kit.Kuznia.Beben
	local dim = new("TextButton", { Text = "", AutoButtonColor = false, Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(0, 0, 0),
		BackgroundTransparency = 1, BorderSizePixel = 0, ZIndex = 40 }, warstwa)
	local holder = new("Frame", { BackgroundTransparency = 1, ZIndex = 41 }, dim)
	if scenka then
		local strona = sygnalScenki:GetAttribute("BebenStrona")
		local wys = sygnalScenki:GetAttribute("BebenWysokosc")
		local h = typeof(wys) == "number" and wys or 0.17
		if strona == "lewa" or strona == "prawa" then
			local lewa = strona == "lewa"
			holder.AnchorPoint, holder.Position = Vector2.new(lewa and 0 or 1, 0.5), UDim2.fromScale(lewa and 0.015 or 0.985, 0.5)
		elseif strona == "gora" then
			holder.AnchorPoint, holder.Position = Vector2.new(0.5, 0), UDim2.fromScale(0.5, 0.06)
		else -- domyślnie dół ekranu, nad paskiem umiejętności
			holder.AnchorPoint, holder.Position = Vector2.new(0.5, 1), UDim2.fromScale(0.5, 0.86)
		end
		holder.Size = UDim2.fromScale(0.8, h)
	else
		TS:Create(dim, TweenInfo.new(0.2), { BackgroundTransparency = 0.4 }):Play()
		holder.AnchorPoint, holder.Position, holder.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.7, 0.3)
	end
	new("UIAspectRatioConstraint", { AspectRatio = B[2] / B[3] }, holder)
	local hsc = new("UIScale", { Scale = 0.6 }, holder)
	TS:Create(hsc, POP, { Scale = 1 }):Play()
	-- Rama ma w środku pełne (nieprzezroczyste) granatowe okno, więc leży POD taśmą, a taśma jest przycięta dokładnie do
	-- tego granatowego okna wewnątrz złotej ramki (zmierzone na EncBeben.png 1024 × 427: x 96–928, y 101–305).
	-- Wcześniej rama leżała nad taśmą i bęben kręcił się pod spodem — gracz widział puste okno (Paweł 10.12).
	local o = OKNO_BEBNA
	new("ImageLabel", { Name = "Rama", BackgroundTransparency = 1, Image = B[1], ScaleType = Enum.ScaleType.Stretch, Size = UDim2.fromScale(1, 1),
		ZIndex = 41 }, holder)
	local clip = new("Frame", { ClipsDescendants = true, Position = UDim2.fromScale(o[1], o[2]), Size = UDim2.fromScale(o[3] - o[1], o[4] - o[2]),
		BackgroundTransparency = 1, BorderSizePixel = 0, ZIndex = 42 }, holder)
	new("UICorner", { CornerRadius = UDim.new(0.16, 0) }, clip)
	local strip = new("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 42 }, clip)
	local P = Kit.Okna.Indeks.Plakietka
	local cells = {}
	for i, p in ipairs(pola) do
		local c = Rama.plytka(strip, P, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5 + (i - 1) * KROK),
			Size = UDim2.fromScale(0.94, KAFEL), ImageColor3 = p.kolor or Color3.new(1, 1, 1), ZIndex = 42 }, nil, nil)
		local function dopasujRog()
			local h = c.AbsoluteSize.Y
			if h > 0 then
				c.SliceScale = h / P[3]
			end
		end
		c:GetPropertyChangedSignal("AbsoluteSize"):Connect(dopasujRog)
		dopasujRog()
		if p.ikona then
			new("ImageLabel", { BackgroundTransparency = 1, Image = p.ikona, ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0, 0.5),
				Position = UDim2.fromScale(0.05, 0.5), Size = UDim2.fromScale(0.2, 1.05), ZIndex = 43 }, c)
		end
		label(c, string.upper(p.tekst or ""), { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(if p.ikona then 0.6 else 0.5, 0.5),
			Size = UDim2.fromScale(if p.ikona then 0.66 else 0.86, 0.62), ZIndex = 43 }, 3)
		cells[i] = c
	end

	local T = M.CZAS_BEBNA
	local yEnd = -(wynik - 1) * KROK
	local t0 = os.clock()
	local last = 1
	local conn
	local skrot = opcje and opcje.skrot
	local szybko: any = nil
	conn = RunService.RenderStepped:Connect(function()
		local u = math.clamp((os.clock() - t0) / T, 0, 1)
		if skrot and skrot.wcisniety then
			szybko = szybko or { t = os.clock(), u = u }
			u = math.min(1, szybko.u + (1 - szybko.u) * (os.clock() - szybko.t) / 0.25)
		end
		local e = 1 - (1 - u) ^ 4
		local y = yEnd * e
		strip.Position = UDim2.fromScale(0, y)
		local idx = math.clamp(math.floor(-y / KROK + 1.5), 1, #pola)
		if idx ~= last then
			last = idx
			M.sound("tick", 0.3, 0.8 + 0.5 * u)
		end
		if u >= 1 then
			conn:Disconnect()
			local sc = new("UIScale", { Scale = 1.2 }, cells[wynik])
			TS:Create(sc, POP, { Scale = 1 }):Play()
			M.sound("shine", 0.5, 1.1)
			task.delay(if szybko then 0.2 else 0.75, function()
				onDone()
				TS:Create(hsc, TweenInfo.new(0.15), { Scale = 0.7 }):Play()
				TS:Create(dim, TweenInfo.new(0.15), { BackgroundTransparency = 1 }):Play()
				Debris:AddItem(dim, 0.2)
			end)
		end
	end)
end

-- pola bębna: `n` losowych z listy `pula` (wagi = szanse, żeby bęben wyglądał uczciwie), wynik na trzecim od końca
function M.polaBebna(pula: { any }, szanse: { [string]: number }, wynikId: string, n: number): ({ any }, number)
	local rng = Random.new()
	local pola = {}
	local poId = {}
	for _, p in ipairs(pula) do
		poId[p.id] = p
	end
	-- wagi pól na taśmie: szansa, ale nie mniej niż 4% — rzadkie pola też przelatują, żeby było na co czekać
	-- (to tylko wygląd taśmy; wynik podaje dostawca danych)
	local suma = 0
	for _, p in ipairs(pula) do
		suma += math.max(szanse[p.id] or 0, 0.04)
	end
	for i = 1, n do
		local x, acc, pick = rng:NextNumber() * suma, 0, pula[#pula]
		for _, p in ipairs(pula) do
			acc += math.max(szanse[p.id] or 0, 0.04)
			if x <= acc then
				pick = p
				break
			end
		end
		pola[i] = pick
	end
	local wynik = n - 2
	pola[wynik] = poId[wynikId]
	return pola, wynik
end


------------------------------------------------------------ rzadkie trafienie
-- stopien: 3 = Epic, 4 = Legendary, 5 = Unique (niższe: tylko krótki błysk)
-- lekko = true (scenka): słabszy błysk, żeby nie zasłonić animacji w świecie
-- Napis („EPIC SPELL!”, „LEGENDARY!”) stoi na obracających się promieniach w barwie rzadkości (makieta 35).
function M.rzadkieTrafienie(warstwa: GuiObject, kolor: Color3, napis: string, stopien: number, lekko: boolean?)
	local fl = new("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = kolor, BackgroundTransparency = (lekko and 0.72) or (stopien >= 3 and 0.25 or 0.7),
		BorderSizePixel = 0, ZIndex = 60 }, warstwa)
	local tw = TS:Create(fl, TweenInfo.new(stopien >= 4 and 0.9 or 0.5), { BackgroundTransparency = 1 })
	tw.Completed:Connect(function()
		fl:Destroy()
	end)
	tw:Play()
	if stopien < 3 then
		return
	end
	M.sound("boom", 0.3 + 0.08 * stopien, 1.4 - 0.1 * stopien)
	if stopien >= 4 then
		task.delay(0.15, function()
			M.sound("fanfare", 0.35, stopien >= 5 and 1 or 1.15)
		end)
	end
	local ile = ({ [3] = 18, [4] = 30, [5] = 44 })[stopien] or 18
	for i = 1, ile do
		local a = (i / ile) * math.pi * 2 + math.random() * 0.4
		local r = 0.22 + math.random() * 0.3
		local s = 0.03 + math.random() * 0.045
		local o = new("ImageLabel", { BackgroundTransparency = 1, Image = Icons.HexSpark or "", AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(s, s), SizeConstraint = Enum.SizeConstraint.RelativeXX,
			ImageColor3 = (i % 3 == 0) and Color3.new(1, 1, 1) or kolor, Rotation = math.random(0, 90), ZIndex = 61 }, warstwa)
		local t = TS:Create(o, TweenInfo.new(0.8 + math.random() * 0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
			{ Position = UDim2.fromScale(0.5 + math.cos(a) * r, 0.5 + math.sin(a) * r * 1.3), ImageTransparency = 1, Rotation = o.Rotation + 180 })
		t.Completed:Connect(function()
			o:Destroy()
		end)
		t:Play()
	end
	local promienie = new("ImageLabel", { BackgroundTransparency = 1, Image = Kit.Kuznia.Promienie[1], ImageColor3 = kolor, ImageTransparency = 0.25,
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.17), Size = UDim2.fromScale(0.34, 0.34),
		SizeConstraint = Enum.SizeConstraint.RelativeYY, ZIndex = 61 }, warstwa)
	local psc = new("UIScale", { Scale = 0.2 }, promienie)
	TS:Create(psc, POP, { Scale = 1 }):Play()
	TS:Create(promienie, TweenInfo.new(6, Enum.EasingStyle.Linear), { Rotation = 120 }):Play()
	local big = label(warstwa, napis, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.17), Size = UDim2.fromScale(0.6, 0.13),
		TextColor3 = kolor:Lerp(Color3.new(1, 1, 1), 0.25), ZIndex = 62 }, 5)
	local bsc = new("UIScale", { Scale = 0.2 }, big)
	TS:Create(bsc, POP, { Scale = 1 }):Play()
	if stopien >= 4 then
		TS:Create(big, TweenInfo.new(0.12, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, 6, true), { Rotation = 4 }):Play()
	end
	task.delay(1.9, function()
		local st = big:FindFirstChildOfClass("UIStroke")
		TS:Create(big, TweenInfo.new(0.4), { TextTransparency = 1 }):Play()
		TS:Create(promienie, TweenInfo.new(0.4), { ImageTransparency = 1 }):Play()
		if st then
			TS:Create(st, TweenInfo.new(0.4), { Transparency = 1 }):Play()
		end
		Debris:AddItem(big, 0.5)
		Debris:AddItem(promienie, 0.5)
	end)
end

------------------------------------------------------------ ramka przedmiotu w kolorze rzadkości
-- Ramka kafelka z CandyKit (ta sama co w Indexie i plecaku) z ikoną przedmiotu w środku.
M.RAMKA_WNETRZE = { 0.16, 0.16, 0.84, 0.84 }
function M.ramkaPrzedmiotu(parent: Instance?, rzadkosc: string?, _kolor: Color3, ikona: string?, props: { [string]: any }): GuiObject
	local f = new("ImageLabel", { BackgroundTransparency = 1, Image = Kit.Ramka[string.lower(rzadkosc or "common")] or Kit.Ramka.common,
		ScaleType = Enum.ScaleType.Fit }, nil)
	for k, v in pairs(props) do
		(f :: any)[k] = v
	end
	f.Parent = parent
	local wn = M.RAMKA_WNETRZE
	new("ImageLabel", { Name = "Ikona", BackgroundTransparency = 1, Image = ikona or "", ScaleType = Enum.ScaleType.Fit,
		Position = UDim2.fromScale(wn[1], wn[2]), Size = UDim2.fromScale(wn[3] - wn[1], wn[4] - wn[2]), ZIndex = (props.ZIndex or 1) + 1 }, f)
	return f
end

------------------------------------------------------------ okienko Candy (karta wyniku, szanse, księga zaklęć)
-- Karol 18.12 (zadanie: okienka na telefonie): skala, przy której okienko szer × wys (px projektu) wypełnia warstwę
-- (95% szerokości, 93% wysokości; warstwa — obszar okna gry, a gdy jeszcze nie ma rozmiaru — ekran kamery)
function M.skalaTel(warstwa: GuiObject?, szer: number, wys: number): number
	local kam = workspace.CurrentCamera
	local v = if kam then kam.ViewportSize else Vector2.new(1920, 1080)
	if warstwa and warstwa.AbsoluteSize.X > 2 and warstwa.AbsoluteSize.Y > 2 then
		v = Vector2.new(math.min(v.X, warstwa.AbsoluteSize.X), math.min(v.Y, warstwa.AbsoluteSize.Y))
	end
	return math.min(v.X * 0.95 / szer, v.Y * 0.93 / wys)
end
M.telefon = CandyOkno.telefon
-- Przyciemnione tło i jasnoniebieska płyta okienka (CandyKit.Kuznia.Okienko) w ekranie projektu 1920 × 1080
-- (UIScale jak okna). Zwraca dim, płytę i funkcję P(x, y) w pikselach płyty.
function M.okienko(warstwa: GuiObject, szer: number, wys: number, opcje: any?): (TextButton, Frame)
	local dim = new("TextButton", { Text = "", AutoButtonColor = false, Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(0, 0, 0),
		BackgroundTransparency = 0.45, BorderSizePixel = 0, ZIndex = 50 }, warstwa)
	dim:SetAttribute("BezDzwieku", true)
	local plyta = Rama.plytka(dim, Kit.Kuznia.Okienko, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(szer, wys), ZIndex = 51, Active = not (opcje and opcje.przezroczysta) }, 90, opcje and opcje.ramka or 1)
	-- okienko żyje krótko: skala ekranu liczona raz (bez stałego podpięcia pod zmianę ekranu), z animacją pojawienia
	local cel = CandyOkno.skala()
	if CandyOkno.telefon() then
		-- Karol 18.12 (zadanie: okienka na telefonie): na telefonie okienko wypełnia ekran (skala dopasowana do jego
		-- rozmiaru z zapasem na żółty tytuł nad płytą, przesuniętą o pół tytułu w dół) zamiast ekranu projektu
		-- 1920 × 1080 — wszystko w nim rośnie (np. tabela szans na Galaxy A06 0,46 zamiast 0,31); komputer bez zmian
		local tytul = if opcje and opcje.tytul and not opcje.tytulY then 42 else 0
		cel = math.max(cel, M.skalaTel(dim, szer, wys + tytul))
		plyta.Position = UDim2.new(0.5, 0, 0.5, math.floor(tytul / 2 * cel))
	end
	local pop = new("UIScale", { Scale = cel * 0.6 }, plyta)
	TS:Create(pop, POP, { Scale = cel }):Play()
	if opcje and opcje.tytul then
		local zolta = Kit.Drzewko.ZakladkaZolta
		local naglowek = new("ImageLabel", { BackgroundTransparency = 1, Image = zolta, ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0.5, 0.5),
			-- tytulY: tytuł wewnątrz płyty (księga SPELLS, Paweł 24.12) zamiast na jej górnej krawędzi
			Position = UDim2.new(0.5, 0, 0, opcje.tytulY or 2), Size = UDim2.fromOffset(math.min(szer * 0.62, 420), 84), ZIndex = 53 }, plyta)
		Rama.napis(naglowek, opcje.tytul, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.fromScale(0.78, 0.56),
			ZIndex = 54 }, 44, 3.5)
	end
	return dim, plyta
end

-- Paweł 24.12: okrągłe końce pigułki przy każdej skali okna. SliceScale liczy się w pikselach projektu (UIScale okna
-- mnoży go sam), a AbsoluteSize jest już po skali — bez dzielenia na telefonie (skala ok. 0,32) rogi malały drugi raz
-- i przyciski oraz plakietki wyglądały jak prostokąty.
local function rogiPigulki(o: any, wysokoscObrazu: number)
	local function rog()
		local skala, q = 1, o
		while q and not q:IsA("LayerCollector") do
			local u = q:FindFirstChildOfClass("UIScale")
			if u then
				skala *= u.Scale
			end
			q = q.Parent
		end
		if o.AbsoluteSize.Y > 0 and skala > 0 then
			o.SliceScale = o.AbsoluteSize.Y / skala / wysokoscObrazu
		end
	end
	o:GetPropertyChangedSignal("AbsoluteSize"):Connect(rog)
	rog()
end

-- biała karta z cienką obwódką (wnętrze okienek) i niebieska pigułka nagłówka nad nią
function M.bialaKarta(parent: Instance, props: { [string]: any }, skalaRamki: number?): any
	return Rama.plytka(parent, Kit.Kuznia.Karta, props, 60, skalaRamki or 0.5)
end
function M.pigulkaNaglowka(parent: Instance, tekst: string, props: { [string]: any }, px: number?): any
	local P = Kit.Kuznia.Pigulka
	local p = Rama.plytka(parent, P, props, nil, nil)
	rogiPigulki(p, P[3])
	Rama.napis(p, tekst, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.48), Size = UDim2.fromScale(0.86, 0.6),
		ZIndex = (props.ZIndex or 1) + 1 }, px or 26, 2.5)
	return p
end
-- pigułka barwiona kolorem (rzadkość, plakietki szans)
function M.pigulkaKolor(parent: Instance, tekst: string, kolor: Color3, props: { [string]: any }, px: number?): any
	local P = Kit.Okna.Indeks.Plakietka
	local p = Rama.plytka(parent, P, props, nil, nil)
	p.ImageColor3 = kolor
	rogiPigulki(p, P[3])
	Rama.napis(p, tekst, { Name = "Napis", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.48), Size = UDim2.fromScale(0.86, 0.62),
		ZIndex = (props.ZIndex or 1) + 1 }, px or 22, 2)
	return p
end
-- zielony przycisk (pigułka sklepu) z napisem
function M.zielonyGuzik(parent: Instance, tekst: string, props: { [string]: any }, px: number?): any
	local K = Kit.Okna.Sklep.Kup
	local b = Rama.plytka(parent, K, props, nil, nil, "ImageButton")
	rogiPigulki(b, K[3])
	Rama.napis(b, tekst, { Name = "Napis", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.46), Size = UDim2.fromScale(0.8, 0.6),
		ZIndex = (props.ZIndex or 1) + 1 }, px or 44, 4)
	Rama.sprezyna(b)
	return b
end

------------------------------------------------------------ karta wyniku (makieta 33)
-- dane = { ikona, nazwa, podtytul, kolor, rzadkosc, nowy?, linie = { string | { tekst, kolor?, obraz?, wycinek?, rozmiar? } | { zbuduj = (row, h) -> () } } }
-- Płyta okienka, promienie w barwie rzadkości za ramką przedmiotu, ramka rzadkości z ikoną, naklejka NEW!, nazwa,
-- pigułka rzadkości, biała karta z opisem albo statystykami i zielony OK.
local function wierszKarty(parent: GuiObject, l: any, y: number, h: number, z: number)
	if type(l) == "string" then
		Rama.tresc(parent, l, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0, y + h / 2), Size = UDim2.new(0.9, 0, 0, h),
			TextWrapped = true, ZIndex = z }, 30)
		return
	end
	local row = new("Frame", { BackgroundTransparency = 1, Position = UDim2.new(0.06, 0, 0, y), Size = UDim2.new(0.88, 0, 0, h), ZIndex = z }, parent)
	if type(l.zbuduj) == "function" then -- własny wiersz (biżuteria: plakietka oceny, skrót, liczba, ikonka)
		l.zbuduj(row, h)
		return
	end
	if l.obraz then
		new("ImageLabel", { BackgroundTransparency = 1, Image = l.obraz, ImageRectOffset = l.wycinek or Vector2.zero, ImageRectSize = l.rozmiar or Vector2.zero,
			ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale(0, 0.5), Size = UDim2.fromScale(1, 1),
			SizeConstraint = Enum.SizeConstraint.RelativeYY, ZIndex = z + 1 }, row)
	end
	-- „Strength  3” -> nazwa po lewej, liczba po prawej (jak na makiecie)
	local nazwa, liczba = string.match(l.tekst or "", "^(.-)%s%s+(%S+)$")
	Rama.napis(row, nazwa or l.tekst or "", { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale(if l.obraz then 0.13 else 0, 0.5),
		Size = UDim2.fromScale(0.62, 0.8), TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = l.kolor or Rama.GRANAT, ZIndex = z + 1 }, 34, 3)
	if liczba then
		Rama.napis(row, liczba, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.fromScale(1, 0.5), Size = UDim2.fromScale(0.34, 0.8),
			TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = Color3.fromRGB(98, 208, 110), ZIndex = z + 1 }, 34, 3)
	end
end

-- Paweł 27.12 („popraw karty”): pasek jak na karcie przedmiotu — plakietka i skrót z lewej, liczba i ikonka
-- z prawej, wszystko na jednej osi; przy jednej lub dwóch statystykach wiersze są większe (L.karta, duze)
function M.wierszStatystyki(ocena: string?, skrot: string, liczba: string, wy: any): any
	return { zbuduj = function(row: Frame, h: number)
		local z = row.ZIndex + 1
		local pas = new("Frame", { Name = "Pasek", BackgroundColor3 = Color3.fromHex("DCEEFF"), BorderSizePixel = 0,
			Size = UDim2.fromScale(1, 1), ZIndex = z }, row)
		new("UICorner", { CornerRadius = UDim.new(0, math.floor(h * 0.24)) }, pas)
		local lewy, SRODEK_L = math.floor(h * 0.14), Vector2.new(0, 0.5)
		local pl = Kit.Kuznia.Ocena and Kit.Kuznia.Ocena[ocena or ""]
		if pl then
			local hp = math.floor(h * 0.72)
			local wp = math.floor(hp * pl[2] / pl[3])
			new("ImageLabel", { Name = "Ocena", BackgroundTransparency = 1, Image = pl[1], ScaleType = Enum.ScaleType.Fit,
				AnchorPoint = SRODEK_L, Position = UDim2.new(0, lewy, 0.5, 0), Size = UDim2.fromOffset(wp, hp), ZIndex = z + 1 }, pas)
			lewy += wp + math.floor(h * 0.14)
		end
		local px = math.floor(h * 0.5)
		local szer = math.ceil(TextService:GetTextSize(skrot, px, Enum.Font.FredokaOne, Vector2.new(1000, 1000)).X) + 6
		Rama.tresc(pas, skrot, { Name = "Skrot", AnchorPoint = SRODEK_L, Position = UDim2.new(0, lewy, 0.5, 0), Size = UDim2.new(0, szer, 0.8, 0),
			TextXAlignment = Enum.TextXAlignment.Left, ZIndex = z + 1 }, px)
		lewy += szer + math.floor(h * 0.14)
		local prawy = math.floor(h * 0.16)
		if wy and wy.obraz then
			local ik = math.floor(h * 0.7)
			new("ImageLabel", { Name = "Ikona", BackgroundTransparency = 1, Image = wy.obraz, ImageRectOffset = wy.wycinek, ImageRectSize = wy.rozmiar,
				ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -prawy, 0.5, 0),
				Size = UDim2.fromOffset(ik, ik), ZIndex = z + 1 }, pas)
			prawy += ik + math.floor(h * 0.12)
		end
		-- LuckiestGuy siedzi w linii odrobinę wyżej niż Fredoka
		Rama.napis(pas, liczba, { Name = "Liczba", AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -prawy, 0.54, 0),
			Size = UDim2.new(1, -(lewy + prawy), 0.8, 0), TextXAlignment = Enum.TextXAlignment.Right, ZIndex = z + 1 },
			math.floor(h * 0.58), math.max(1.5, h * 0.045))
	end }
end

function M.karta(warstwa: GuiObject, _plytaImg: any, dane: any, onClose: (() -> ())?)
	-- Paweł 10.12: karty wyniku „cieńsze lekko, nie takie grube” — węższa płyta (było 600) i cieńsze obwódki
	local W, H = 560, 820
	-- Karol 18.12 (zadanie: karta wyniku na telefonie): na telefonie karta pozioma 1060 × 600 — ramka przedmiotu
	-- z promieniami i OK z lewej, nazwa, pigułka rzadkości i wyższa biała karta statystyk z prawej; okienko wypełnia
	-- ekran (Galaxy A06: skala ok. 0,52 zamiast 0,31), więc napisy mają ok. 12–20 px ekranu. Komputer bez zmian.
	local tel = CandyOkno.telefon()
	if tel then
		W, H = 1060, 600
	end
	local LX = if tel then 275 else W / 2 -- środek ramki przedmiotu i OK
	local RX = if tel then 785 else W / 2 -- środek nazwy, pigułki i karty statystyk
	local RW = if tel then 480 else W - 70 -- szerokość karty statystyk
	-- kuźnia, cztery i więcej statystyk na komputerze: mniejsza ramka przedmiotu, wyższe pole, wiersze zostają czytelne
	local ciasno = dane.duze and not tel and #dane.linie >= 4
	local RAMKA = if ciasno then 220 else 300
	local POLE_Y, POLE_H = if tel then 196 elseif ciasno then 404 else 500, if tel then 318 elseif ciasno then 284 else 188
	local dim, card = M.okienko(warstwa, W, H, { ramka = 0.62 })
	local kolor: Color3 = dane.kolor or Color3.new(1, 1, 1)
	local promienie = new("ImageLabel", { BackgroundTransparency = 1, Image = Kit.Kuznia.Promienie[1], ImageColor3 = kolor:Lerp(Color3.new(1, 1, 1), 0.3),
		ImageTransparency = 0.35, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(LX, if tel then 240 else 200),
		Size = UDim2.fromOffset(if tel then 520 else 560, if tel then 520 else 560), ZIndex = 51 }, card)
	TS:Create(promienie, TweenInfo.new(14, Enum.EasingStyle.Linear, Enum.EasingDirection.InOut, -1), { Rotation = 360 }):Play()
	-- przedmiot „wypada” w ramce swojej rzadkości: ramka wjeżdża z obrotem i rośnie
	local tile = M.ramkaPrzedmiotu(card, dane.rzadkosc, kolor, dane.ikona, { AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromOffset(LX, if tel then 245 elseif ciasno then 160 else 205), Size = UDim2.fromOffset(RAMKA, RAMKA), ZIndex = 52 })
	local tsc = new("UIScale", { Scale = 0.3 }, tile)
	tile.Rotation = -25
	TS:Create(tsc, TweenInfo.new(0.5, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	TS:Create(tile, TweenInfo.new(0.5, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Rotation = 0 }):Play()
	if dane.nowy then
		local N = Kit.Kuznia.Naklejka
		local znak = new("ImageLabel", { BackgroundTransparency = 1, Image = N[1], ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromOffset(LX + RAMKA / 2, if tel then 110 else 70), Size = UDim2.fromOffset(170, 112), Rotation = 4, ZIndex = 55 }, card)
		Rama.napis(znak, "NEW!", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.fromScale(0.72, 0.5),
			Rotation = 8, ZIndex = 56 }, 40, 3)
		local zs = new("UIScale", { Scale = 0 }, znak)
		TS:Create(zs, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out, 0, false, 0.45), { Scale = 1 }):Play()
	end
	Rama.napis(card, dane.nazwa or "", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(RX, if tel then 92 elseif ciasno then 312 else 405),
		Size = UDim2.fromOffset(if tel then RW else W - 80, 64), TextColor3 = kolor:Lerp(Color3.new(1, 1, 1), 0.2), ZIndex = 52 }, 58, 4.5)
	M.pigulkaKolor(card, string.upper(dane.podtytul or ""), kolor, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(RX, if tel then 154 elseif ciasno then 370 else 466),
		Size = UDim2.fromOffset(if tel then 400 else 340, if tel then 50 else 42), ZIndex = 52 }, if tel then 30 else 24)
	local pole = M.bialaKarta(card, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromOffset(RX, POLE_Y), Size = UDim2.fromOffset(RW, POLE_H), ZIndex = 52 }, 0.32)
	local n = #dane.linie
	if n == 1 and type(dane.linie[1]) == "string" then
		wierszKarty(pole, dane.linie[1], 30, POLE_H - 60, 53)
	else
		local h = math.min(if dane.duze then (if n <= 1 then 92 else 74) elseif tel then 58 else 50, (POLE_H - 28) / math.max(n, 1))
		local gora = (POLE_H - n * h) / 2
		for i, l in ipairs(dane.linie) do
			wierszKarty(pole, l, gora + (i - 1) * h + h * 0.06, h * 0.88, 53)
		end
	end
	local ok = M.zielonyGuzik(card, "OK", { Name = "Ok", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(LX, if tel then 512 else 750),
		Size = UDim2.fromOffset(250, 82), ZIndex = 53 }, 48)
	local function zamknij()
		dim:Destroy()
		if onClose then
			onClose()
		end
	end
	ok.Activated:Connect(zamknij)
end

------------------------------------------------------------ tabela szans („?”, makieta 30)
-- wiersze = { { tekst, procent (ułamek) albo nil dla nagłówka / opisu, kolor, ikona?, chip? = { tekst, kolor } } }
function M.tabelaSzans(warstwa: GuiObject, _plytaImg: any, tytul: string, wiersze: { any })
	local W, H = 760, 900
	-- Karol 18.12 (zadanie: tabela „?” na telefonie): na telefonie tabela szeroka 1240 × 640 (skala ok. 0,46 na Galaxy
	-- A06 zamiast 0,31: wiersze w jednej linii, napisy ≥ 11 px ekranu), większe nagłówki, opisy, pigułki i grubszy pasek
	-- przewijania. Komputer bez zmian.
	local tel = CandyOkno.telefon()
	if tel then
		W, H = 1240, 640
	end
	local dim, card = M.okienko(warstwa, W, H, { tytul = tytul, przezroczysta = true })
	local pole = M.bialaKarta(card, { Position = UDim2.fromOffset(40, 70), Size = UDim2.fromOffset(W - 80, H - 150), ZIndex = 52 })
	-- Karol 18.12 (zadanie: tabela „?” na telefonie): na telefonie wiersze od pierwszego nagłówka po szansach (kuźnia:
	-- WHICH ITEM i trzy opisy) idą do drugiej kolumny obok — w jednej kolumnie opisy chowały się pod przewijaniem
	local podzial: number? = nil
	if tel then
		local byly = false
		for i, w in ipairs(wiersze) do
			if w.procent then
				byly = true
			elseif byly and not w.opis then
				podzial = i
				break
			end
		end
	end
	local KOL = if podzial then (W - 80 - 44 - 40) / 2 else W - 80 - 44 -- szerokość kolumny listy
	local function kolumna(x: number): ScrollingFrame
		local l = new("ScrollingFrame", { Position = UDim2.fromOffset(22 + x, 18), Size = if podzial then UDim2.new(0, KOL, 1, -36) else UDim2.new(1, -44, 1, -36),
			BackgroundTransparency = 1, BorderSizePixel = 0, CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y,
			ScrollBarThickness = if tel then 14 else 6, ScrollBarImageColor3 = Rama.NIEB_TXT, ZIndex = 53 }, pole)
		new("UIListLayout", { Padding = UDim.new(0, 6), SortOrder = Enum.SortOrder.LayoutOrder, HorizontalAlignment = Enum.HorizontalAlignment.Center }, l)
		return l
	end
	local list = kolumna(0)
	local prawa = if podzial then kolumna(KOL + 40) else nil
	if prawa then
		new("Frame", { BackgroundColor3 = Rama.NIEB_TXT, BackgroundTransparency = 0.75, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0),
			Position = UDim2.fromOffset(22 + KOL + 20, 26), Size = UDim2.new(0, 3, 1, -52), ZIndex = 53 }, pole)
	end
	for i, w in ipairs(wiersze) do
		local cel = if prawa and podzial and i >= podzial then prawa else list
		if not w.procent then
			-- nagłówek grupy: niebieska pigułka; opis: zwykły tekst
			if w.opis and tel then
				-- Karol 18.12 (tabela „?” na telefonie): opis stałym rozmiarem 32 (ok. 15 px ekranu), wysokość z liczby linii
				local v = TextService:GetTextSize(w.tekst, 32, Enum.Font.FredokaOne, Vector2.new(KOL - 20, 1e4))
				Rama.tresc(cel, w.tekst, { LayoutOrder = i, Size = UDim2.new(1, -10, 0, math.max(44, v.Y + 8)), TextWrapped = true, TextScaled = false,
					TextSize = 32, ZIndex = 54 }, 32)
			elseif w.opis then
				Rama.tresc(list, w.tekst, { LayoutOrder = i, Size = UDim2.new(1, -10, 0, 52), TextWrapped = true, ZIndex = 54 }, 24)
			else
				M.pigulkaNaglowka(cel, w.tekst, { LayoutOrder = i, Size = UDim2.fromOffset(math.min(if tel then KOL - 20 else 560, 120 + #w.tekst * (if tel then 19 else 16)),
					if tel then 52 else 46), ZIndex = 54 }, if tel then 30 else 24)
			end
			continue
		end
		local row = new("Frame", { Size = UDim2.new(1, -10, 0, 50), BackgroundTransparency = 1, LayoutOrder = i, ZIndex = 54 }, cel)
		local x = 0
		if w.ikona then
			M.ramkaPrzedmiotu(row, w.rzadkosc, Color3.new(), w.ikona, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale(0, 0.5),
				Size = UDim2.fromOffset(48, 48), ZIndex = 54 })
			x = 60
		end
		Rama.napis(row, w.tekst, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, x, 0.5, 0), Size = UDim2.new(0.62, -x, 0.74, 0),
			TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = w.kolor or Rama.GRANAT, ZIndex = 55 }, 32, 3)
		if w.chip then
			M.pigulkaKolor(row, w.chip.tekst, w.chip.kolor, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.68, 0.5),
				Size = UDim2.fromOffset(if tel then 190 else 140, if tel then 46 else 34), ZIndex = 54 }, if tel then 28 else 18)
		end
		local p = w.procent * 100
		Rama.napis(row, string.format(p >= 10 and "%.1f%%" or (p >= 0.1 and "%.2f%%" or "%.3f%%"), p), { AnchorPoint = Vector2.new(1, 0.5),
			Position = UDim2.fromScale(1, 0.5), Size = UDim2.fromScale(0.2, 0.74), TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 55 }, 32, 3)
	end
	Rama.tresc(card, "TAP ANYWHERE TO CLOSE", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(W / 2, H - 40),
		Size = UDim2.fromOffset(if tel then 560 else 400, if tel then 40 else 30), TextColor3 = Rama.NIEB_TXT, ZIndex = 52 }, if tel then 30 else 24)
	dim.Activated:Connect(function()
		dim:Destroy()
	end)
	return dim, card
end

return M
