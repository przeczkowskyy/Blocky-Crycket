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
function M.scenka(etap: string, rodzaj: string, dane: any?)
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
	conn = RunService.RenderStepped:Connect(function()
		local u = math.clamp((os.clock() - t0) / T, 0, 1)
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
			task.delay(0.75, function()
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
	local pop = new("UIScale", { Scale = cel * 0.6 }, plyta)
	TS:Create(pop, POP, { Scale = cel }):Play()
	if opcje and opcje.tytul then
		local zolta = Kit.Drzewko.ZakladkaZolta
		local naglowek = new("ImageLabel", { BackgroundTransparency = 1, Image = zolta, ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.new(0.5, 0, 0, 2), Size = UDim2.fromOffset(math.min(szer * 0.62, 420), 84), ZIndex = 53 }, plyta)
		Rama.napis(naglowek, opcje.tytul, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.fromScale(0.78, 0.56),
			ZIndex = 54 }, 44, 3.5)
	end
	return dim, plyta
end

-- biała karta z cienką obwódką (wnętrze okienek) i niebieska pigułka nagłówka nad nią
function M.bialaKarta(parent: Instance, props: { [string]: any }, skalaRamki: number?): any
	return Rama.plytka(parent, Kit.Kuznia.Karta, props, 60, skalaRamki or 0.5)
end
function M.pigulkaNaglowka(parent: Instance, tekst: string, props: { [string]: any }, px: number?): any
	local P = Kit.Kuznia.Pigulka
	local p = Rama.plytka(parent, P, props, nil, nil)
	local function rog()
		if p.AbsoluteSize.Y > 0 then
			p.SliceScale = p.AbsoluteSize.Y / P[3]
		end
	end
	p:GetPropertyChangedSignal("AbsoluteSize"):Connect(rog)
	rog()
	Rama.napis(p, tekst, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.48), Size = UDim2.fromScale(0.86, 0.6),
		ZIndex = (props.ZIndex or 1) + 1 }, px or 26, 2.5)
	return p
end
-- pigułka barwiona kolorem (rzadkość, plakietki szans)
function M.pigulkaKolor(parent: Instance, tekst: string, kolor: Color3, props: { [string]: any }, px: number?): any
	local P = Kit.Okna.Indeks.Plakietka
	local p = Rama.plytka(parent, P, props, nil, nil)
	p.ImageColor3 = kolor
	local function rog()
		if p.AbsoluteSize.Y > 0 then
			p.SliceScale = p.AbsoluteSize.Y / P[3]
		end
	end
	p:GetPropertyChangedSignal("AbsoluteSize"):Connect(rog)
	rog()
	Rama.napis(p, tekst, { Name = "Napis", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.48), Size = UDim2.fromScale(0.86, 0.62),
		ZIndex = (props.ZIndex or 1) + 1 }, px or 22, 2)
	return p
end
-- zielony przycisk (pigułka sklepu) z napisem
function M.zielonyGuzik(parent: Instance, tekst: string, props: { [string]: any }, px: number?): any
	local K = Kit.Okna.Sklep.Kup
	local b = Rama.plytka(parent, K, props, nil, nil, "ImageButton")
	local function rog()
		if b.AbsoluteSize.Y > 0 then
			b.SliceScale = b.AbsoluteSize.Y / K[3]
		end
	end
	b:GetPropertyChangedSignal("AbsoluteSize"):Connect(rog)
	rog()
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

function M.karta(warstwa: GuiObject, _plytaImg: any, dane: any, onClose: (() -> ())?)
	-- Paweł 10.12: karty wyniku „cieńsze lekko, nie takie grube” — węższa płyta (było 600) i cieńsze obwódki
	local W, H = 560, 820
	local dim, card = M.okienko(warstwa, W, H, { ramka = 0.62 })
	local kolor: Color3 = dane.kolor or Color3.new(1, 1, 1)
	local promienie = new("ImageLabel", { BackgroundTransparency = 1, Image = Kit.Kuznia.Promienie[1], ImageColor3 = kolor:Lerp(Color3.new(1, 1, 1), 0.3),
		ImageTransparency = 0.35, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(W / 2, 200), Size = UDim2.fromOffset(560, 560), ZIndex = 51 }, card)
	TS:Create(promienie, TweenInfo.new(14, Enum.EasingStyle.Linear, Enum.EasingDirection.InOut, -1), { Rotation = 360 }):Play()
	-- przedmiot „wypada” w ramce swojej rzadkości: ramka wjeżdża z obrotem i rośnie
	local tile = M.ramkaPrzedmiotu(card, dane.rzadkosc, kolor, dane.ikona, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(W / 2, 205),
		Size = UDim2.fromOffset(300, 300), ZIndex = 52 })
	local tsc = new("UIScale", { Scale = 0.3 }, tile)
	tile.Rotation = -25
	TS:Create(tsc, TweenInfo.new(0.5, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	TS:Create(tile, TweenInfo.new(0.5, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Rotation = 0 }):Play()
	if dane.nowy then
		local N = Kit.Kuznia.Naklejka
		local znak = new("ImageLabel", { BackgroundTransparency = 1, Image = N[1], ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromOffset(W / 2 + 150, 70), Size = UDim2.fromOffset(170, 112), Rotation = 4, ZIndex = 55 }, card)
		Rama.napis(znak, "NEW!", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.fromScale(0.72, 0.5),
			Rotation = 8, ZIndex = 56 }, 40, 3)
		local zs = new("UIScale", { Scale = 0 }, znak)
		TS:Create(zs, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out, 0, false, 0.45), { Scale = 1 }):Play()
	end
	Rama.napis(card, dane.nazwa or "", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(W / 2, 405), Size = UDim2.fromOffset(W - 80, 64),
		TextColor3 = kolor:Lerp(Color3.new(1, 1, 1), 0.2), ZIndex = 52 }, 58, 4.5)
	M.pigulkaKolor(card, string.upper(dane.podtytul or ""), kolor, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(W / 2, 466),
		Size = UDim2.fromOffset(340, 42), ZIndex = 52 }, 24)
	local pole = M.bialaKarta(card, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromOffset(W / 2, 500), Size = UDim2.fromOffset(W - 70, 188), ZIndex = 52 }, 0.32)
	local n = #dane.linie
	if n == 1 and type(dane.linie[1]) == "string" then
		wierszKarty(pole, dane.linie[1], 30, 128, 53)
	else
		local h = math.min(50, 160 / math.max(n, 1))
		local gora = (188 - n * h) / 2
		for i, l in ipairs(dane.linie) do
			wierszKarty(pole, l, gora + (i - 1) * h + h * 0.06, h * 0.88, 53)
		end
	end
	local ok = M.zielonyGuzik(card, "OK", { Name = "Ok", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(W / 2, 750), Size = UDim2.fromOffset(250, 82),
		ZIndex = 53 }, 48)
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
	local dim, card = M.okienko(warstwa, W, H, { tytul = tytul, przezroczysta = true })
	local pole = M.bialaKarta(card, { Position = UDim2.fromOffset(40, 70), Size = UDim2.fromOffset(W - 80, H - 150), ZIndex = 52 })
	local list = new("ScrollingFrame", { Position = UDim2.fromOffset(22, 18), Size = UDim2.new(1, -44, 1, -36), BackgroundTransparency = 1, BorderSizePixel = 0,
		CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y, ScrollBarThickness = 6, ScrollBarImageColor3 = Rama.NIEB_TXT, ZIndex = 53 }, pole)
	new("UIListLayout", { Padding = UDim.new(0, 6), SortOrder = Enum.SortOrder.LayoutOrder, HorizontalAlignment = Enum.HorizontalAlignment.Center }, list)
	for i, w in ipairs(wiersze) do
		if not w.procent then
			-- nagłówek grupy: niebieska pigułka; opis: zwykły tekst
			if w.opis then
				Rama.tresc(list, w.tekst, { LayoutOrder = i, Size = UDim2.new(1, -10, 0, 52), TextWrapped = true, ZIndex = 54 }, 24)
			else
				M.pigulkaNaglowka(list, w.tekst, { LayoutOrder = i, Size = UDim2.fromOffset(math.min(560, 120 + #w.tekst * 16), 46), ZIndex = 54 }, 24)
			end
			continue
		end
		local row = new("Frame", { Size = UDim2.new(1, -10, 0, 50), BackgroundTransparency = 1, LayoutOrder = i, ZIndex = 54 }, list)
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
				Size = UDim2.fromOffset(140, 34), ZIndex = 54 }, 18)
		end
		local p = w.procent * 100
		Rama.napis(row, string.format(p >= 10 and "%.1f%%" or (p >= 0.1 and "%.2f%%" or "%.3f%%"), p), { AnchorPoint = Vector2.new(1, 0.5),
			Position = UDim2.fromScale(1, 0.5), Size = UDim2.fromScale(0.2, 0.74), TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 55 }, 32, 3)
	end
	Rama.tresc(card, "TAP ANYWHERE TO CLOSE", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(W / 2, H - 40), Size = UDim2.fromOffset(400, 30),
		TextColor3 = Rama.NIEB_TXT, ZIndex = 52 }, 24)
	dim.Activated:Connect(function()
		dim:Destroy()
	end)
	return dim, card
end

return M
