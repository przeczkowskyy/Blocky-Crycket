--[[
	KoloOcen — koło ulepszania ocen statystyk (D-245, D-247; Paweł 7.12.2026) i plakietka z literą oceny.

	Przebieg losuje SERWER kuźni (swiat/kuznia: akcja „ulepsz” → przebieg = { { z, na, szansa, los, trafiona } });
	moduł tylko go odgrywa. Wzór: upgradery skinów z CS (cienki pierścień, pasek szansy, strzałka krążąca po obwodzie),
	polecenie Pawła 7.12.2026. Koło jest rysowane wektorowo (UIStroke), w barwie bieżącej oceny, bez grafik.
	Jedna rolka: pasek szansy to łuk symetryczny względem dołu koła, o długości szansa × 360°; strzałka kręci się i staje
	na kącie 180° + kierunek × (los − szansa/2) × 360° — trafienie w pasek to los < szansa. Po trafieniu pasek
	„przewraca się” na barwę następnej oceny, żeton z literą obraca się i podskakuje, a następna rolka kręci się
	w PRZECIWNĄ stronę. Pod kołem stoi ulepszana statystyka (litera, nazwa, liczba): gdy koło minie ocenę przedmiotu,
	liczba przewija się w górę ze strzałką. Pudło kończy próbę: przedmiot zostaje taki, jaki był.

	M.KOLEJNOSC, M.KOLORY                                   skala ocen i ich barwy (SSS = tęcza)
	M.plakietka(parent, ocena, props, obrys?) → Frame        litera oceny na kolorowej plakietce (podpowiedź, EQ, okna)
	M.ustaw(plakietka, ocena)                               zmiana litery i barwy istniejącej plakietki
	M.pokaz(warstwa, dane, poKoncu?)                        odgrywa losowanie; WSTRZYMUJE wątek do końca animacji
		dane = { przebieg, cel, obecna, sukces, nazwa = "Intelligence", kolor = Color3 (barwa statystyki),
		         teraz = 2, potem = 5, wartosci = { [ocena] = liczba }? (wartość statystyki przy danej ocenie),
		         procent = true?, kosztRolki = 15, ikony = { KuzniaPoswiata, KuzniaRozblysk, Rybka }, tempo = 1 }
]]
local TS = game:GetService("TweenService")
local Debris = game:GetService("Debris")
local SoundService = game:GetService("SoundService")

local M = {}

M.KOLEJNOSC = { "F", "D", "C", "B", "A", "S", "SS", "SSS" }
M.KOLORY = {
	F = Color3.fromRGB(150, 158, 172),
	D = Color3.fromRGB(196, 138, 92),
	C = Color3.fromRGB(98, 208, 110),
	B = Color3.fromRGB(79, 170, 255),
	A = Color3.fromRGB(190, 120, 255),
	S = Color3.fromRGB(255, 198, 60),
	SS = Color3.fromRGB(255, 112, 58),
	SSS = Color3.fromRGB(255, 240, 150), -- barwa poświaty; sama plakietka jest tęczowa
}
local INK = Color3.fromRGB(20, 14, 18)
local FONT = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local BIALY = Color3.new(1, 1, 1)
local TECZA = ColorSequence.new({
	ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 110, 110)), ColorSequenceKeypoint.new(0.2, Color3.fromRGB(255, 200, 90)),
	ColorSequenceKeypoint.new(0.4, Color3.fromRGB(150, 235, 110)), ColorSequenceKeypoint.new(0.6, Color3.fromRGB(100, 215, 255)),
	ColorSequenceKeypoint.new(0.8, Color3.fromRGB(150, 140, 255)), ColorSequenceKeypoint.new(1, Color3.fromRGB(240, 130, 255)),
})
local SND = { tick = 106984966606682, charge = 94077390731779, boom = 94978851787238, shine = 130378474223829,
	fanfare = 9045751375, hit = 9113959343 }

local function new(class: string, props: { [string]: any }, parent: Instance?): any
	local o = Instance.new(class)
	for k, v in pairs(props) do
		(o :: any)[k] = v
	end
	o.Parent = parent
	return o
end

local function napis(parent: Instance?, s: string, props: { [string]: any }, obrys: number?): TextLabel
	local t = new("TextLabel", { BackgroundTransparency = 1, FontFace = FONT, Text = s, TextColor3 = BIALY, TextScaled = true, Active = false }, nil)
	for k, v in pairs(props) do
		(t :: any)[k] = v
	end
	new("UIStroke", { Color = INK, Thickness = obrys or 2.5, LineJoinMode = Enum.LineJoinMode.Round }, t)
	t.Parent = parent
	return t
end

local function dzwiek(nazwa: string, glosnosc: number, tempo: number?)
	local s = new("Sound", { SoundId = "rbxassetid://" .. SND[nazwa], Volume = glosnosc, PlaybackSpeed = tempo or 1 }, SoundService)
	s:Play()
	Debris:AddItem(s, 6)
end

local function indeks(o: string): number
	return table.find(M.KOLEJNOSC, o) or 1
end

------------------------------------------------------------------ plakietka z literą
function M.ustaw(p: any, ocena: string)
	local kolor = M.KOLORY[ocena] or M.KOLORY.F
	local g: UIGradient = p:FindFirstChild("Barwa")
	if ocena == "SSS" then
		g.Color, g.Rotation = TECZA, 0
	else
		g.Color = ColorSequence.new(kolor:Lerp(BIALY, 0.34), kolor)
		g.Rotation = 90
	end
	p.Litera.Text = ocena
	p.Proporcje.AspectRatio = if #ocena >= 3 then 1.75 elseif #ocena == 2 then 1.38 else 1
	p:SetAttribute("Ocena", ocena)
end

function M.plakietka(parent: Instance?, ocena: string, props: { [string]: any }?, obrys: number?): Frame
	local p = new("Frame", { Name = "Ocena", BackgroundColor3 = BIALY, BorderSizePixel = 0 }, nil)
	for k, v in pairs(props or {}) do
		(p :: any)[k] = v
	end
	new("UIAspectRatioConstraint", { Name = "Proporcje", AspectRatio = 1, DominantAxis = Enum.DominantAxis.Height }, p)
	new("UICorner", { CornerRadius = UDim.new(0.3, 0) }, p)
	new("UIStroke", { Color = INK, Thickness = obrys or 2.5, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, p)
	new("UIGradient", { Name = "Barwa" }, p)
	napis(p, ocena, { Name = "Litera", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.54), Size = UDim2.fromScale(0.86, 0.8),
		ZIndex = (p.ZIndex or 1) + 1 }, math.max(1.5, (obrys or 2.5) * 0.9))
	M.ustaw(p, ocena)
	p.Parent = parent
	return p
end

------------------------------------------------------------------ koło
local RunService = game:GetService("RunService")

-- Koło rysowane wektorowo (UIStroke na okrągłych ramkach), bez grafik: ostre w każdym rozmiarze i w barwie oceny.
-- Wymiary w „jednostkach koła” (1000 = bok sceny); K przelicza je na piksele ramki, którą UIScale dopasowuje do okna
-- (litery nie mogą być wyższe niż 100 px przed skalowaniem, stąd mała ramka i skala w górę).
local K = 0.5
local function px(n: number): number
	return n * K
end
local MASKA = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.499, 0),
	NumberSequenceKeypoint.new(0.501, 1), NumberSequenceKeypoint.new(1, 1) })
local TOR = Color3.fromRGB(44, 41, 64)
local PLYTA = Color3.fromRGB(24, 21, 38)
local KARTA = Color3.fromRGB(32, 29, 48)
local SZARY = Color3.fromRGB(200, 205, 220)
local ZIELONY = Color3.fromRGB(130, 240, 140)
local CZERWONY = Color3.fromRGB(255, 96, 84)
local ZLOTY = Color3.fromRGB(255, 214, 90)
local OKRZYKI = { "NICE!", "GREAT!", "SUPER!", "EPIC!", "INSANE!", "GODLIKE!", "IMPOSSIBLE!" }
local R_WEW, GRUBOSC = 300, 64 -- tor koła: promień wewnętrzny i grubość
local R_SRODEK = R_WEW + GRUBOSC / 2
-- tęcza ściśnięta do widocznej połowy gradientu paska (druga połowa jest przezroczysta)
local TECZA_PASKA = ColorSequence.new({
	ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 110, 110)), ColorSequenceKeypoint.new(0.12, Color3.fromRGB(255, 200, 90)),
	ColorSequenceKeypoint.new(0.24, Color3.fromRGB(150, 235, 110)), ColorSequenceKeypoint.new(0.36, Color3.fromRGB(100, 215, 255)),
	ColorSequenceKeypoint.new(0.5, Color3.fromRGB(240, 130, 255)), ColorSequenceKeypoint.new(1, Color3.fromRGB(240, 130, 255)),
})

local function pierscien(parent: Instance, srednica: number, grubosc: number, kolor: Color3, przezr: number, z: number): (Frame, UIStroke)
	local f = new("Frame", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(px(srednica), px(srednica)), ZIndex = z }, parent)
	new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, f)
	local s = new("UIStroke", { Color = kolor, Thickness = px(grubosc), Transparency = przezr, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, f)
	return f, s
end

local function gradientOceny(g: UIGradient, ocena: string)
	local kolor = M.KOLORY[ocena] or M.KOLORY.F
	if ocena == "SSS" then
		g.Color, g.Rotation = TECZA, 0
	else
		g.Color, g.Rotation = ColorSequence.new(kolor:Lerp(BIALY, 0.34), kolor), 90
	end
end

local function zgas(p: any)
	local g = p:FindFirstChild("Barwa") :: UIGradient
	g.Color, g.Rotation = ColorSequence.new(Color3.fromRGB(74, 72, 92), Color3.fromRGB(52, 50, 68)), 90
	p.Litera.TextTransparency = 0.55
end

function M.pokaz(warstwa: GuiObject, d: any, poKoncu: (() -> ())?)
	local I = d.ikony or {}
	local przebieg: { any } = d.przebieg or {}
	local tempo = d.tempo or 1
	local start: string = if przebieg[1] then przebieg[1].z else "F"
	local cel: string = tostring(d.cel or start)
	local barwaStat: Color3 = d.kolor or BIALY
	local nazwa = string.upper(tostring(d.nazwa or "STAT"))
	local Z = 60
	local polaczenia: { RBXScriptConnection } = {}
	local function fmt(v: any): string
		if type(v) ~= "number" then
			return ""
		end
		return if d.procent then string.format("%d%%", math.floor(v * 100 + 0.5)) else tostring(math.floor(v + 0.5))
	end

	local dim = new("TextButton", { Name = "KoloOcen", Text = "", AutoButtonColor = false, Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = Color3.fromRGB(12, 10, 22), BackgroundTransparency = 1, BorderSizePixel = 0, ZIndex = Z, ClipsDescendants = true }, warstwa)
	new("UICorner", { CornerRadius = UDim.new(0.03, 0) }, dim)
	TS:Create(dim, TweenInfo.new(0.25), { BackgroundTransparency = 0.04 }):Play()

	------------------------------------------------------------ scena koła
	local scena = new("Frame", { Name = "Scena", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.475),
		Size = UDim2.fromScale(0.72, 0.72), ZIndex = Z }, dim)
	new("UIAspectRatioConstraint", { AspectRatio = 1 }, scena)
	local kolo = new("Frame", { Name = "Kolo", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(px(1000), px(1000)), ZIndex = Z }, scena)
	local dopas = new("UIScale", { Scale = 0.3 }, kolo)
	local pop = new("NumberValue", { Value = 0.55 }, dim)
	local function skaluj()
		dopas.Scale = math.max(0.05, scena.AbsoluteSize.Y / px(1000)) * pop.Value
	end
	table.insert(polaczenia, scena:GetPropertyChangedSignal("AbsoluteSize"):Connect(skaluj))
	table.insert(polaczenia, pop.Changed:Connect(skaluj))
	skaluj()
	TS:Create(pop, TweenInfo.new(0.4, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Value = 1 }):Play()
	local C = px(500) -- środek koła w pikselach ramki

	local kolor = M.KOLORY[start] or M.KOLORY.F
	local promienie = new("ImageLabel", { Name = "Promienie", BackgroundTransparency = 1, Image = I.KuzniaRozblysk or "", ImageColor3 = kolor,
		ImageTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(px(1500), px(1500)), ZIndex = Z }, kolo)
	TS:Create(promienie, TweenInfo.new(16, Enum.EasingStyle.Linear, Enum.EasingDirection.InOut, -1), { Rotation = 360 }):Play()
	local blask = new("ImageLabel", { Name = "Blask", BackgroundTransparency = 1, Image = I.KuzniaPoswiata or "", ImageColor3 = kolor,
		ImageTransparency = 0.62, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(px(1350), px(1350)), ZIndex = Z }, kolo)

	local plyta = new("Frame", { Name = "Plyta", BackgroundColor3 = PLYTA, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(px(R_WEW * 2), px(R_WEW * 2)), ZIndex = Z + 1 }, kolo)
	new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, plyta)
	new("UIGradient", { Color = ColorSequence.new(BIALY, Color3.fromRGB(150, 145, 185)), Rotation = 90 }, plyta)
	pierscien(kolo, R_WEW * 2 - 12, GRUBOSC + 12, INK, 0, Z + 1) -- czarny obrys toru
	local _, torObrys = pierscien(kolo, R_WEW * 2, GRUBOSC, TOR, 0, Z + 1)
	local _, wlos = pierscien(kolo, 2 * (R_WEW + GRUBOSC + 22), 3, kolor, 0.3, Z + 1)
	for i = 0, 59 do -- podziałka na obwodzie
		local a = math.rad(i * 6)
		local duza = i % 5 == 0
		local r = R_WEW + GRUBOSC + 34 + (if duza then 9 else 5)
		new("Frame", { BackgroundColor3 = BIALY, BackgroundTransparency = if duza then 0.45 else 0.75, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromOffset(C + math.sin(a) * px(r), C - math.cos(a) * px(r)), Size = UDim2.fromOffset(px(if duza then 5 else 3), px(if duza then 18 else 9)),
			Rotation = i * 6, ZIndex = Z + 1 }, kolo)
	end

	-- pasek szansy: łuk symetryczny względem dołu koła, o połowie szerokości h = szansa × 180°. Dwie połówki pierścienia
	-- w nieobróconych ramkach przycinających; gradient przezroczystości na obrysie odsłania kąty (obrót − 180°, obrót).
	local WARSTWY = {
		{ D = R_WEW * 2 - 24, T = GRUBOSC + 24, przezr = 0.8 }, -- poświata
		{ D = R_WEW * 2, T = GRUBOSC, przezr = 0 }, -- pasek
		{ D = (R_WEW + GRUBOSC - 20) * 2, T = 8, przezr = 0.5, stala = BIALY }, -- połysk
		{ D = R_WEW * 2, T = 7, przezr = 0.72, stala = INK }, -- cień przy wewnętrznej krawędzi
	}
	local luk: { any } = {}
	local polowki: { Frame } = {}
	for polowa = 1, 2 do
		local prawa = polowa == 1
		local clip = new("Frame", { BackgroundTransparency = 1, ClipsDescendants = true, Position = UDim2.fromScale(if prawa then 0.5 else 0, 0),
			Size = UDim2.fromScale(0.5, 1), ZIndex = Z + 2, Visible = false }, kolo)
		polowki[polowa] = clip
		for _, w in ipairs(WARSTWY) do
			local f, s = pierscien(clip, w.D, w.T, BIALY, w.przezr, Z + 2)
			f.Position = UDim2.new(if prawa then 0 else 1, 0, 0.5, 0)
			local g = new("UIGradient", { Transparency = MASKA, Color = ColorSequence.new(w.stala or kolor) }, s)
			table.insert(luk, { f = f, s = s, g = g, prawa = prawa, D = w.D, T = w.T, stala = w.stala })
		end
	end
	local function ustawLuk(h: number)
		h = math.clamp(h, 0, 180)
		for _, x in ipairs(luk) do
			x.g.Rotation = if x.prawa then -h else 180 + h
		end
		polowki[1].Visible, polowki[2].Visible = h > 0.4, h > 0.4
	end
	local function barwaLuku(ocena: string?, c: Color3?)
		for _, x in ipairs(luk) do
			if not x.stala then
				x.g.Color = if ocena == "SSS" then TECZA_PASKA else ColorSequence.new(c or M.KOLORY[ocena or "F"] or BIALY)
			end
		end
	end
	local lukH = new("NumberValue", { Value = 0 }, dim)
	table.insert(polaczenia, lukH.Changed:Connect(ustawLuk))
	ustawLuk(0)
	-- pasek „przewraca się” na drugą stronę: zwęża się do linii pośrodku toru i rozwija w nowej barwie
	local function obrocLuk(ocena: string)
		for _, x in ipairs(luk) do
			TS:Create(x.f, TweenInfo.new(0.1, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Size = UDim2.fromOffset(px(x.D + x.T), px(x.D + x.T)) }):Play()
			TS:Create(x.s, TweenInfo.new(0.1, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Thickness = 0 }):Play()
		end
		task.wait(0.1)
		barwaLuku(ocena)
		for _, x in ipairs(luk) do
			TS:Create(x.f, TweenInfo.new(0.26, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = UDim2.fromOffset(px(x.D), px(x.D)) }):Play()
			TS:Create(x.s, TweenInfo.new(0.26, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Thickness = px(x.T) }):Play()
		end
	end

	-- żeton z literą na środku: obraca się jak moneta (szerokość do zera i z powrotem) i podskakuje
	local ZY, ZWYS = px(486), px(196)
	local function szerZetonu(o: string): number
		return px(if #o >= 3 then 350 elseif #o == 2 then 276 else 196)
	end
	local zeton = new("Frame", { Name = "Litera", BackgroundColor3 = BIALY, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromOffset(C, ZY), Size = UDim2.fromOffset(szerZetonu(start), ZWYS), ClipsDescendants = true, ZIndex = Z + 4 }, kolo)
	new("UICorner", { CornerRadius = UDim.new(0.28, 0) }, zeton)
	local zetonObrys = new("UIStroke", { Color = INK, Thickness = px(10), ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, zeton)
	local zetonBarwa = new("UIGradient", { Name = "Barwa" }, zeton)
	new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, new("Frame", { BackgroundColor3 = BIALY, BackgroundTransparency = 0.5, BorderSizePixel = 0,
		AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, px(14)), Size = UDim2.new(0.66, 0, 0, px(14)), ZIndex = Z + 4 }, zeton))
	local zl = napis(zeton, start, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.55), Size = UDim2.fromOffset(szerZetonu(start) - px(40), px(150)),
		ZIndex = Z + 5 }, px(9))
	local function ustawZeton(o: string)
		gradientOceny(zetonBarwa, o)
		zl.Text = o
		zl.Size = UDim2.fromOffset(szerZetonu(o) - px(40), px(150))
	end
	ustawZeton(start)
	zeton.Size = UDim2.fromOffset(0, ZWYS)
	TS:Create(zeton, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = UDim2.fromOffset(szerZetonu(start), ZWYS) }):Play()
	local function obrocZeton(o: string, skok: number)
		TS:Create(zeton, TweenInfo.new(0.1, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
			{ Size = UDim2.fromOffset(0, ZWYS * 1.12), Position = UDim2.fromOffset(C, ZY - px(skok)) }):Play()
		task.wait(0.1)
		ustawZeton(o)
		TS:Create(zeton, TweenInfo.new(0.24, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = UDim2.fromOffset(szerZetonu(o) * 1.0, ZWYS) }):Play()
		TS:Create(zeton, TweenInfo.new(0.5, Enum.EasingStyle.Bounce, Enum.EasingDirection.Out), { Position = UDim2.fromOffset(C, ZY) }):Play()
		task.delay(0.22, function()
			zeton.Rotation = -11
			TS:Create(zeton, TweenInfo.new(0.55, Enum.EasingStyle.Elastic, Enum.EasingDirection.Out), { Rotation = 0 }):Play()
		end)
	end

	local napisGrade = napis(kolo, "GRADE", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(C, px(322)), Size = UDim2.fromOffset(px(240), px(44)),
		TextColor3 = SZARY, ZIndex = Z + 4 }, px(5))
	local szansaNapis = napis(kolo, "", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(C, px(648)), Size = UDim2.fromOffset(px(330), px(74)),
		ZIndex = Z + 4 }, px(6))
	local szansaSkala = new("UIScale", {}, szansaNapis)
	local szansaPodpis = napis(kolo, "CHANCE", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(C, px(708)), Size = UDim2.fromOffset(px(200), px(36)),
		TextColor3 = SZARY, ZIndex = Z + 4 }, px(4))

	-- wskazówka: strzałka na zewnątrz toru i kreska przez tor; za nią ciągnie się smuga
	local function strzalkaNa(uchwyt: Frame, przezr: number, zObrysem: boolean): TextLabel
		local t = new("TextLabel", { BackgroundTransparency = 1, Text = "▼", FontFace = Font.fromEnum(Enum.Font.GothamBold), TextScaled = true, TextColor3 = BIALY,
			TextTransparency = przezr, AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromOffset(C, C - px(R_WEW + GRUBOSC) + px(27)),
			Size = UDim2.fromOffset(px(140), px(140)), ZIndex = Z + 6 }, uchwyt)
		if zObrysem then
			new("UIStroke", { Color = INK, Thickness = px(7), LineJoinMode = Enum.LineJoinMode.Round }, t)
		end
		return t
	end
	local function nowyUchwyt(): Frame
		return new("Frame", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1),
			Rotation = 180, ZIndex = Z + 5 }, kolo)
	end
	local slady: { any } = {}
	for i = 1, 5 do
		local hS = nowyUchwyt()
		slady[i] = { h = hS, t = strzalkaNa(hS, 1, false), min = 0.3 + i * 0.12 }
	end
	local uchwyt = nowyUchwyt()
	uchwyt.Name = "Wskazowka"
	local kreska = new("Frame", { BackgroundColor3 = BIALY, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromOffset(C, C - px(R_WEW + GRUBOSC + 6)),
		Size = UDim2.fromOffset(px(8), px(GRUBOSC + 12)), ZIndex = Z + 6 }, uchwyt)
	new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, kreska)
	new("UIStroke", { Color = INK, Thickness = px(3) }, kreska)
	local grot = strzalkaNa(uchwyt, 0, true)
	local grotSkala = new("UIScale", {}, grot)
	table.insert(polaczenia, RunService.Heartbeat:Connect(function(dt: number)
		local poprz = uchwyt.Rotation
		for i, s in ipairs(slady) do
			local r = s.h.Rotation + (poprz - s.h.Rotation) * math.min(1, dt * (30 - i * 3.5))
			s.h.Rotation = r
			s.t.TextTransparency = math.clamp(1 - math.abs(uchwyt.Rotation - r) / (10 * i), s.min, 1)
			poprz = r
		end
	end))

	------------------------------------------------------------ oś ocen u góry: od startu do celu
	local i0, i1 = indeks(start), indeks(cel)
	local szczeble: { [string]: any } = {}
	local odstep = math.min(0.085, 0.56 / math.max(1, i1 - i0))
	local x0 = 0.5 - (i1 - i0) * odstep / 2
	local OS_Y = 0.068
	new("Frame", { BackgroundColor3 = TOR, BorderSizePixel = 0, AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale(x0, OS_Y),
		Size = UDim2.new((i1 - i0) * odstep, 0, 0, 6), ZIndex = Z + 7 }, dim)
	local postep = new("Frame", { BackgroundColor3 = kolor, BorderSizePixel = 0, AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale(x0, OS_Y),
		Size = UDim2.new(0, 0, 0, 6), ZIndex = Z + 7 }, dim)
	for i = i0, i1 do
		local o = M.KOLEJNOSC[i]
		local p = M.plakietka(dim, o, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(x0 + (i - i0) * odstep, OS_Y), Size = UDim2.fromScale(0.075, 0.07),
			ZIndex = Z + 8 }, 2.5)
		szczeble[o] = { plakietka = p, skala = new("UIScale", { Scale = if i == i0 then 1.25 else 1 }, p), nr = i - i0 }
		if i ~= i0 then
			zgas(p)
		end
	end
	napis(dim, "GOAL", { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale(x0 + (i1 - i0) * odstep + 0.05, OS_Y), Size = UDim2.fromScale(0.08, 0.045),
		TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = ZLOTY, ZIndex = Z + 8 }, 2.5)

	------------------------------------------------------------ statystyka pod kołem: [litera] NAZWA liczba ▲
	-- Pokazuje stan przedmiotu, jaki dałaby ocena, do której koło już doszło (nigdy mniej, niż przedmiot ma dziś);
	-- po pudle wraca do wartości sprzed próby.
	local obecna = tostring(d.obecna or start)
	local iOb = indeks(obecna)
	local function wartoscPrzy(o: string): any
		if type(d.wartosci) == "table" and d.wartosci[o] ~= nil then
			return if type(d.teraz) == "number" then math.max(d.teraz, d.wartosci[o]) else d.wartosci[o]
		end
		if type(d.teraz) ~= "number" or type(d.potem) ~= "number" or indeks(o) <= iOb or i1 <= iOb then
			return d.teraz
		end
		return d.teraz + (d.potem - d.teraz) * (indeks(o) - iOb) / (i1 - iOb)
	end
	local PIG_Y = 0.905
	local pigula = new("Frame", { Name = "Statystyka", BackgroundColor3 = KARTA, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 1.12), Size = UDim2.fromScale(0.5, 0.115), ZIndex = Z + 7 }, dim)
	new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, pigula)
	local pigObrys = new("UIStroke", { Color = INK, Thickness = 3, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, pigula)
	new("UIGradient", { Color = ColorSequence.new(BIALY, Color3.fromRGB(170, 165, 200)), Rotation = 90 }, pigula)
	local pigSkala = new("UIScale", {}, pigula)
	new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center,
		VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0.03, 0) }, pigula)
	local pigOcena = M.plakietka(pigula, obecna, { Size = UDim2.fromScale(0.24, 0.7), LayoutOrder = 1, ZIndex = Z + 8 }, 2.5)
	local pigOcenaSkala = new("UIScale", {}, pigOcena)
	local pigNazwa = napis(pigula, nazwa, { TextScaled = false, TextSize = 20, AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromScale(0, 0.6),
		TextColor3 = barwaStat, LayoutOrder = 2, ZIndex = Z + 8 }, 2.5)
	local pole = new("Frame", { BackgroundTransparency = 1, Size = UDim2.fromScale(0.2, 1), LayoutOrder = 3, ZIndex = Z + 8 }, pigula)
	local okienko = new("Frame", { BackgroundTransparency = 1, ClipsDescendants = true, Size = UDim2.fromScale(0.62, 1), ZIndex = Z + 8 }, pole)
	local function nowaLiczba(tekst: string, y: number): TextLabel
		return napis(okienko, tekst, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale(0.04, y), Size = UDim2.fromScale(0.92, 0.66),
			TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = barwaStat, ZIndex = Z + 8 }, 2.5)
	end
	local liczba = nowaLiczba(fmt(d.teraz), 0.5)
	local wGore = new("TextLabel", { BackgroundTransparency = 1, Text = "▲", FontFace = Font.fromEnum(Enum.Font.GothamBold), TextScaled = true, TextColor3 = ZIELONY,
		TextTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.8, 0.5), Size = UDim2.fromScale(0.42, 0.74), ZIndex = Z + 8 }, pole)
	local wGoreObrys = new("UIStroke", { Color = INK, Thickness = 2.5, Transparency = 1, LineJoinMode = Enum.LineJoinMode.Round }, wGore)
	local wGoreSkala = new("UIScale", {}, wGore)
	local function rozmiarNazwy()
		pigNazwa.TextSize = math.clamp(math.floor(pigula.AbsoluteSize.Y / math.max(0.05, pigSkala.Scale) * 0.5), 8, 100)
	end
	table.insert(polaczenia, pigula:GetPropertyChangedSignal("AbsoluteSize"):Connect(rozmiarNazwy))
	rozmiarNazwy()
	TS:Create(pigula, TweenInfo.new(0.45, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = UDim2.fromScale(0.5, PIG_Y) }):Play()
	-- liczba „przewija się” jak licznik: stara wyjeżdża, nowa wjeżdża z dołu (w górę) albo z góry (cofnięcie po pudle)
	local function zmienLiczbe(v: any, rosnie: boolean)
		local kier1 = if rosnie then 1 else -1
		local stara = liczba
		liczba = nowaLiczba(fmt(v), 0.5 + kier1 * 0.95)
		liczba.TextColor3 = if rosnie then ZIELONY else CZERWONY
		TS:Create(stara, TweenInfo.new(0.22, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Position = UDim2.fromScale(0.04, 0.5 - kier1 * 0.95) }):Play()
		Debris:AddItem(stara, 0.25)
		TS:Create(liczba, TweenInfo.new(0.38, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = UDim2.fromScale(0.04, 0.5) }):Play()
		TS:Create(liczba, TweenInfo.new(0.9, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { TextColor3 = barwaStat }):Play()
		if rosnie then
			wGore.TextTransparency, wGoreObrys.Transparency = 0, 0
			wGore.Position = UDim2.fromScale(0.8, 0.85)
			wGoreSkala.Scale = 0.2
			TS:Create(wGoreSkala, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
			TS:Create(wGore, TweenInfo.new(0.45, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = UDim2.fromScale(0.8, 0.47) }):Play()
		else
			TS:Create(wGore, TweenInfo.new(0.2), { TextTransparency = 1 }):Play()
			TS:Create(wGoreObrys, TweenInfo.new(0.2), { Transparency = 1 }):Play()
		end
	end
	local iPiguly, biezaca = iOb, d.teraz

	-- po bokach statystyki: która rolka i ile Rybek poszło
	local ileRolek = math.max(1, i1 - i0)
	local licznik = napis(dim, "", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.12, PIG_Y), Size = UDim2.fromScale(0.18, 0.055),
		TextColor3 = SZARY, ZIndex = Z + 8 }, 2.5)
	new("ImageLabel", { BackgroundTransparency = 1, Image = I.Rybka or "", ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.fromScale(0.86, PIG_Y), Size = UDim2.fromScale(0.055, 0.08), ZIndex = Z + 8 }, dim)
	local wydane = napis(dim, "0", { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale(0.868, PIG_Y), Size = UDim2.fromScale(0.1, 0.065),
		TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = ZLOTY, ZIndex = Z + 8 }, 3)
	local razem = 0

	------------------------------------------------------------ efekty
	local function drobiny(ilosc: number, barwa: Color3, katStopnie: number?, moc: number?)
		local sx, sy = C, C
		if katStopnie then
			local a = math.rad(katStopnie)
			sx, sy = C + math.sin(a) * px(R_SRODEK), C - math.cos(a) * px(R_SRODEK)
		end
		for _ = 1, ilosc do
			local kat = math.random(0, 359)
			local a = math.rad(kat)
			local dal = px(140 + math.random() * 360) * (moc or 1)
			local c = if barwa == M.KOLORY.SSS then Color3.fromHSV(math.random(), 0.55, 1) else barwa:Lerp(BIALY, math.random() * 0.6)
			local kreskaIskry = math.random() < 0.65
			local kr = new("Frame", { BackgroundColor3 = c, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(sx, sy),
				Size = if kreskaIskry then UDim2.fromOffset(px(7), px(26 + math.random() * 34)) else UDim2.fromOffset(px(16), px(16)), Rotation = kat, ZIndex = Z + 7 }, kolo)
			new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, kr)
			local czas = 0.4 + math.random() * 0.5
			TS:Create(kr, TweenInfo.new(czas, Enum.EasingStyle.Quart, Enum.EasingDirection.Out),
				{ Position = UDim2.fromOffset(sx + math.sin(a) * dal, sy - math.cos(a) * dal), BackgroundTransparency = 1 }):Play()
			Debris:AddItem(kr, czas + 0.1)
		end
	end
	local function fala(barwa: Color3, doSrednicy: number, czas: number)
		local f, s = pierscien(kolo, R_WEW * 2, 34, barwa, 0.05, Z + 3)
		TS:Create(f, TweenInfo.new(czas, Enum.EasingStyle.Quart, Enum.EasingDirection.Out), { Size = UDim2.fromOffset(px(doSrednicy), px(doSrednicy)) }):Play()
		TS:Create(s, TweenInfo.new(czas, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Transparency = 1, Thickness = px(3) }):Play()
		Debris:AddItem(f, czas + 0.1)
	end
	local function trzes(sila: number, razy: number)
		for i = 1, razy do
			local s = sila * (razy + 1 - i) / razy
			kolo.Position = UDim2.new(0.5, (math.random() - 0.5) * 2 * s, 0.5, (math.random() - 0.5) * 2 * s)
			task.wait(0.03)
		end
		kolo.Position = UDim2.fromScale(0.5, 0.5)
	end
	local function barwaSceny(c: Color3, moc: number)
		TS:Create(blask, TweenInfo.new(0.3), { ImageColor3 = c, ImageTransparency = math.max(0.25, 0.62 - moc * 0.06) }):Play()
		TS:Create(wlos, TweenInfo.new(0.3), { Color = c }):Play()
		promienie.ImageColor3 = c
	end
	local function podskok(skala: UIScale, z: number, czas: number?)
		skala.Scale = z
		TS:Create(skala, TweenInfo.new(czas or 0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	end
	local function okrzyk(tekst: string, barwa: Color3)
		local t = napis(kolo, tekst, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(C, px(150)), Size = UDim2.fromOffset(px(620), px(120)),
			TextColor3 = barwa, Rotation = -7, ZIndex = Z + 9 }, px(9))
		local s = new("UIScale", { Scale = 0.2 }, t)
		TS:Create(s, TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
		task.delay(0.55, function()
			TS:Create(t, TweenInfo.new(0.3), { TextTransparency = 1, Position = UDim2.fromOffset(C, px(90)) }):Play()
			TS:Create(t:FindFirstChildOfClass("UIStroke") :: UIStroke, TweenInfo.new(0.3), { Transparency = 1 }):Play()
		end)
		Debris:AddItem(t, 0.95)
	end
	local function wynikNapis(tekst: string, barwa: Color3)
		local t = napis(kolo, tekst, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(C, px(128)), Size = UDim2.fromOffset(px(760), px(150)),
			TextColor3 = barwa, Rotation = -4, ZIndex = Z + 9 }, px(10))
		podskok(new("UIScale", {}, t), 0.2, 0.4)
	end

	barwaLuku(start)
	task.wait(0.5 / tempo)

	------------------------------------------------------------ rolki
	local kier = 1
	local dotarl, pudlo = false, false
	for nr, p in ipairs(przebieg) do
		local kNa = M.KOLORY[p.na] or BIALY
		local szansa = math.clamp(p.szansa, 0, 1)
		-- pasek rozsuwa się (albo zwęża) do szansy tej rolki
		TS:Create(lukH, TweenInfo.new(0.4, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Value = szansa * 180 }):Play()
		szansaNapis.Text = string.format(if szansa >= 0.1 then "%.0f%%" else "%.1f%%", szansa * 100)
		szansaNapis.TextColor3 = (M.KOLORY[p.z] or BIALY):Lerp(BIALY, 0.35)
		podskok(szansaSkala, 1.5, 0.25)
		licznik.Text = string.format("ROLL %d / %d", nr, ileRolek)
		local koszt = tonumber(d.kosztRolki) or 0
		if koszt > 0 then
			razem += koszt
			wydane.Text = tostring(razem)
			local minus = napis(dim, "-" .. koszt, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.895, 0.85), Size = UDim2.fromScale(0.12, 0.055),
				TextColor3 = Color3.fromRGB(255, 120, 100), ZIndex = Z + 9 }, 2.5)
			TS:Create(minus, TweenInfo.new(0.8, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = UDim2.fromScale(0.895, 0.93), TextTransparency = 1 }):Play()
			TS:Create(minus:FindFirstChildOfClass("UIStroke") :: UIStroke, TweenInfo.new(0.8), { Transparency = 1 }):Play()
			Debris:AddItem(minus, 0.9)
		end
		task.wait(0.42 / tempo)

		-- kręcenie: pełne obroty w stronę `kier`, zatrzymanie na kącie 180° + kier × (los − szansa/2) × 360°
		-- (środek paska leży na dole koła; trafienie to los < szansa)
		local katCelu = 180 + kier * (math.clamp(p.los, 0, 0.9999) - szansa / 2) * 360
		local r0 = uchwyt.Rotation
		local reszta = (kier * (katCelu - r0)) % 360
		local koniec = r0 + kier * (360 * (if nr == 1 then 5 else 3) + reszta)
		local czas = (if nr == 1 then 3.3 else math.max(1.7, 2.5 - nr * 0.12)) / tempo
		local kroki = math.floor(r0 / 20)
		local c = uchwyt:GetPropertyChangedSignal("Rotation"):Connect(function()
			local k = math.floor(uchwyt.Rotation / 20)
			if k ~= kroki then
				kroki = k
				dzwiek("tick", 0.14, 1.15 + nr * 0.09)
			end
		end)
		table.insert(polaczenia, c)
		local tw = TS:Create(uchwyt, TweenInfo.new(czas, if nr == 1 then Enum.EasingStyle.Quint else Enum.EasingStyle.Quart, Enum.EasingDirection.Out), { Rotation = koniec })
		tw:Play()
		tw.Completed:Wait()
		c:Disconnect()
		local katKonca = koniec % 360
		podskok(grotSkala, 1.6, 0.3)
		task.wait(0.07) -- krótkie zatrzymanie przed wynikiem

		if p.trafiona then
			local ostatnia = p.na == cel
			dzwiek("shine", 0.38, 0.85 + nr * 0.1)
			dzwiek("hit", 0.3, 1.1 + nr * 0.06)
			-- pasek przewraca się na barwę nowej oceny, żeton obraca się razem z nim i podskakuje
			task.spawn(obrocLuk, p.na)
			task.spawn(obrocZeton, p.na, 90 + nr * 12)
			fala(BIALY, 900, 0.4)
			task.delay(0.1, fala, kNa, 1100 + nr * 40, 0.6)
			drobiny(16 + nr * 4, kNa, katKonca)
			barwaSceny(kNa, nr)
			if not ostatnia then
				okrzyk(OKRZYKI[math.clamp(indeks(p.na) - 1, 1, #OKRZYKI)], kNa)
			end
			task.spawn(trzes, 4 + nr * 1.5, 6)
			pop.Value = 1.06
			TS:Create(pop, TweenInfo.new(0.35, Enum.EasingStyle.Bounce, Enum.EasingDirection.Out), { Value = 1 }):Play()
			-- oś ocen: następny stopień się zapala
			local sz, bylo = szczeble[p.na], szczeble[p.z]
			if bylo then
				TS:Create(bylo.skala, TweenInfo.new(0.2), { Scale = 1 }):Play()
			end
			if sz then
				M.ustaw(sz.plakietka, p.na)
				sz.plakietka.Litera.TextTransparency = 0
				sz.skala.Scale = 1.9
				TS:Create(sz.skala, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1.25 }):Play()
				postep.BackgroundColor3 = kNa
				TS:Create(postep, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.new(sz.nr * odstep, 0, 0, 6) }):Play()
			end
			-- statystyka pod kołem: gdy koło minie ocenę przedmiotu, litera i liczba idą w górę
			if indeks(p.na) > iPiguly then
				iPiguly = indeks(p.na)
				M.ustaw(pigOcena, p.na)
				podskok(pigOcenaSkala, 1.7, 0.35)
				podskok(pigSkala, 1.07, 0.3)
				local v = wartoscPrzy(p.na)
				if fmt(v) ~= fmt(biezaca) then
					zmienLiczbe(v, true)
					dzwiek("tick", 0.3, 1.6)
				end
				biezaca = v
			end
			if ostatnia then
				dotarl = true
				task.wait(0.5 / tempo)
				break
			end
			task.wait(math.max(0.5, 0.75 - nr * 0.04) / tempo)
			kier = -kier
		else
			pudlo = true
			-- pudło: wskazówka odbija się, pasek gaśnie, tor miga na czerwono
			dzwiek("hit", 0.6, 0.7)
			local rk = uchwyt.Rotation
			TS:Create(uchwyt, TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Rotation = rk - kier * 10 }):Play()
			task.delay(0.12, function()
				TS:Create(uchwyt, TweenInfo.new(0.5, Enum.EasingStyle.Elastic, Enum.EasingDirection.Out), { Rotation = rk }):Play()
			end)
			barwaLuku(nil, Color3.fromRGB(92, 88, 104))
			torObrys.Color = CZERWONY
			TS:Create(torObrys, TweenInfo.new(0.6), { Color = TOR }):Play()
			TS:Create(blask, TweenInfo.new(0.4), { ImageColor3 = Color3.fromRGB(255, 60, 40), ImageTransparency = 0.55 }):Play()
			TS:Create(wlos, TweenInfo.new(0.4), { Color = CZERWONY }):Play()
			fala(CZERWONY, 1000, 0.5)
			trzes(11, 9)
			break
		end
	end

	------------------------------------------------------------ finał
	if dotarl then
		local kC = M.KOLORY[cel] or BIALY
		local st = indeks(cel)
		dzwiek("fanfare", 0.55, 1)
		dzwiek("boom", 0.25 + st * 0.03, 1.5 - st * 0.05)
		local blysk = new("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = kC, BackgroundTransparency = 0.4, BorderSizePixel = 0, ZIndex = Z + 9 }, dim)
		TS:Create(blysk, TweenInfo.new(0.6), { BackgroundTransparency = 1 }):Play()
		Debris:AddItem(blysk, 0.7)
		-- pasek domyka się w pełny pierścień w barwie celu, wskazówka znika, wychodzą promienie
		TS:Create(lukH, TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Value = 180 }):Play()
		TS:Create(promienie, TweenInfo.new(0.5, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { ImageTransparency = 0.35, Size = UDim2.fromOffset(px(2100), px(2100)) }):Play()
		TS:Create(blask, TweenInfo.new(0.4), { ImageTransparency = 0.1 }):Play()
		TS:Create(grot, TweenInfo.new(0.3), { TextTransparency = 1 }):Play()
		TS:Create(grot:FindFirstChildOfClass("UIStroke") :: UIStroke, TweenInfo.new(0.3), { Transparency = 1 }):Play()
		kreska.Visible = false
		szansaNapis.Visible, szansaPodpis.Visible = false, false
		for i = 0, 2 do
			task.delay(i * 0.16, function()
				fala(if i == 1 then BIALY else kC, 1400 + i * 200, 0.8)
				drobiny(16 + st * 3, kC, nil, 1.5)
			end)
		end
		-- żeton rośnie i pulsuje; tęcza SSS przesuwa się po nim
		local zs = new("UIScale", {}, zeton)
		TS:Create(zs, TweenInfo.new(0.45, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1.45 }):Play()
		task.delay(0.45, function()
			TS:Create(zs, TweenInfo.new(0.55, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, 3, true), { Scale = 1.6 }):Play()
		end)
		if cel == "SSS" then
			zetonBarwa.Offset = Vector2.new(-0.4, 0)
			TS:Create(zetonBarwa, TweenInfo.new(0.7, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, 4, true), { Offset = Vector2.new(0.4, 0) }):Play()
		end
		task.spawn(trzes, 7 + st, 10)
		wynikNapis("GRADE " .. cel .. "!", if cel == "SSS" then ZLOTY else kC)
		pigObrys.Color = kC:Lerp(INK, 0.3)
		podskok(pigSkala, 1.18, 0.45)
		if fmt(d.potem) ~= fmt(biezaca) and type(d.potem) == "number" then
			zmienLiczbe(d.potem, true)
		end
		task.wait(1.9 / tempo)
	elseif pudlo then
		-- żeton szarzeje i wypada z koła; przedmiot zostaje z oceną sprzed próby
		dzwiek("boom", 0.3, 1.3)
		zetonBarwa.Color, zetonBarwa.Rotation = ColorSequence.new(Color3.fromRGB(120, 116, 130), Color3.fromRGB(78, 74, 90)), 90
		zeton.ClipsDescendants = false
		napisGrade.Visible = false
		task.wait(0.2)
		TS:Create(zeton, TweenInfo.new(0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
			{ Position = UDim2.fromOffset(C + px(70), ZY + px(760)), Rotation = 55, BackgroundTransparency = 1 }):Play()
		TS:Create(zetonObrys, TweenInfo.new(0.6), { Transparency = 1 }):Play()
		TS:Create(zl, TweenInfo.new(0.6), { TextTransparency = 1 }):Play()
		TS:Create(zl:FindFirstChildOfClass("UIStroke") :: UIStroke, TweenInfo.new(0.6), { Transparency = 1 }):Play()
		szansaNapis.Visible, szansaPodpis.Visible = false, false
		for _, sz in pairs(szczeble) do
			zgas(sz.plakietka)
			sz.skala.Scale = 1
		end
		postep.Visible = false
		task.wait(0.5)
		wynikNapis("MISS!", CZERWONY)
		-- statystyka wraca do stanu sprzed próby
		if iPiguly ~= iOb then
			M.ustaw(pigOcena, obecna)
			podskok(pigOcenaSkala, 0.6, 0.3)
		end
		if fmt(biezaca) ~= fmt(d.teraz) then
			zmienLiczbe(d.teraz, false)
		else
			TS:Create(wGore, TweenInfo.new(0.2), { TextTransparency = 1 }):Play()
			TS:Create(wGoreObrys, TweenInfo.new(0.2), { Transparency = 1 }):Play()
		end
		-- uspokojenie: nic nie przepadło
		local info = napis(kolo, "ITEM KEEPS", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(C, px(420)), Size = UDim2.fromOffset(px(360), px(58)),
			TextColor3 = SZARY, ZIndex = Z + 6 }, px(5))
		local stara = M.plakietka(kolo, tostring(d.obecna or start), { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(C, px(540)),
			Size = UDim2.fromOffset(px(240), px(130)), ZIndex = Z + 6 }, px(8))
		podskok(new("UIScale", {}, stara), 0.1, 0.35)
		podskok(new("UIScale", {}, info), 0.1, 0.35)
		podskok(pigSkala, 1.1, 0.35)
		task.wait(1.7 / tempo)
	end

	for _, c in ipairs(polaczenia) do
		c:Disconnect()
	end
	dim:Destroy()
	if poKoncu then
		poKoncu()
	end
end

return M
