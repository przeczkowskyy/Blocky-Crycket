--[[
	KoloOcen — koło ulepszania ocen statystyk (D-245, D-247; Paweł 7.12.2026) i plakietka z literą oceny.

	Przebieg losuje SERWER kuźni (swiat/kuznia: akcja „ulepsz” → przebieg = { { z, na, szansa, los, trafiona } });
	moduł tylko go odgrywa. Wzór: upgradery skinów z CS (cienki pierścień, pasek szansy, strzałka krążąca po obwodzie),
	polecenie Pawła 7.12.2026. Od 9.12.2026 w stylu Candy Sky (makieta 23, D-249): okienko na jasnej płycie, żółta
	pigułka „UPGRADING <STAT>”, złota obręcz z lampkami i granatowy tor z grafiki (Shared.CandyKit.Kuznia.Kolo; promienie
	toru w KoloTor), złota wskazówka, biały środek, biała pigułka rolki i pigułki HIT / MISS. Od 9.12.2026 (Paweł: „zamiast
	rysowanych wygeneruj arkusz”) także pasek szansy (biały pierścień Kit.Kuznia.Pierscien barwiony gradientem), fale,
	paski osi (PasekPusty; wypełniony odcinek barwiony na niebiesko) i plakietki ocen (Shared.Oceny) są z arkusza.
	Jedna rolka: pasek szansy to łuk symetryczny względem dołu koła, o długości szansa × 360°; strzałka kręci się i staje
	na kącie 180° + kierunek × (los − szansa/2) × 360° — trafienie w pasek to los < szansa. Po trafieniu pasek
	„przewraca się” na barwę następnej oceny, żeton z literą obraca się i podskakuje, a następna rolka kręci się
	w PRZECIWNĄ stronę. Pod kołem stoi ulepszana statystyka (litera, nazwa, liczba): gdy koło minie ocenę przedmiotu,
	liczba przewija się w górę ze strzałką. Pudło kończy próbę: przedmiot zostaje taki, jaki był.

	M.KOLEJNOSC, M.KOLORY                                   skala ocen i ich barwy (SSS = tęcza)
	M.plakietka(parent, ocena, props) → ImageLabel          plakietka oceny z arkusza (proporcje z obrazka)
	M.ustaw(plakietka, ocena)                               zmiana oceny istniejącej plakietki
	M.przygas(plakietka, bool)                              przygaszenie (ocena nieosiągnięta)
	M.pasek(parent, zloty, props) → ImageLabel              pasek osi ocen z arkusza (9-slice; Size w pikselach)
	M.pokaz(warstwa, dane, poKoncu?)                        odgrywa losowanie; WSTRZYMUJE wątek do końca animacji
		dane = { przebieg, cel, obecna, sukces, nazwa = "Intelligence", kolor = Color3 (barwa statystyki),
		         teraz = 2, potem = 5, wartosci = { [ocena] = liczba }? (wartość statystyki przy danej ocenie),
		         procent = true?, kosztRolki = 15, ikony = { KuzniaPoswiata, KuzniaRozblysk, Rybka }, tempo = 1,
		         auto = { proba = 3, stop = fn, nastepna = fn() → { przebieg, proba }? }? (AUTO, playtest #16a: zamiast
		         pigułek zasad numer próby i czerwony STOP. Okienko zostaje na całą serię: po pudle koło woła
		         auto.nastepna (wstrzymuje wątek na zapytanie do serwera); tabela = kolejna próba w tym samym okienku
		         (żeton wraca na start), nil = koniec serii. STOP woła auto.stop — bieżące kręcenie dokręca się do końca) }
]]
local TS = game:GetService("TweenService")
local Debris = game:GetService("Debris")
local SoundService = game:GetService("SoundService")

local RS = game:GetService("ReplicatedStorage")
local Kit = require(RS:WaitForChild("Shared"):WaitForChild("CandyKit")) :: any
local CandyOkno = require(RS:WaitForChild("Shared"):WaitForChild("CandyOkno")) :: any
local Liczby = require(RS:WaitForChild("Shared"):WaitForChild("Liczby")) :: any
-- pigułki z kawałków ImageRect: 9-slice ucina dół niskich pigułek
local Male = require(script.Parent:WaitForChild("CandyMale")) :: any

local M = {}

M.KOLEJNOSC = { "F", "D", "C", "B", "A", "S", "SS", "SSS" }
-- barwy i plakietki ocen: jedno źródło Shared.Oceny (Paweł 24.12: S pomarańczowa, SS żółta)
local Oceny = require(RS:WaitForChild("Shared"):WaitForChild("Oceny")) :: any
M.KOLORY = Oceny.KOLORY
-- Paweł 24.12 (pkt 15): paski postępu i wybór na niebiesko (dawniej żółte)
M.NIEBIESKI = Color3.fromRGB(64, 162, 255)
local INK = Color3.fromRGB(20, 14, 18)
local FONT = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local BIALY = Color3.new(1, 1, 1)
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
-- Plakietki F–SSS to grafiki z arkusza (referencja Pawła 9.12.2026, Kit.Kuznia.Ocena = { obraz, szer, wys }):
-- litera jest częścią obrazka, proporcje biorą się z jego wymiarów (SS i SSS są szersze).
local function obrazOceny(ocena: string): { any }
	local O = Kit.Kuznia.Ocena or {}
	return O[ocena] or O.F or { "", 1, 1 }
end

function M.ustaw(p: any, ocena: string)
	local o = obrazOceny(ocena)
	Oceny.ustaw(p, ocena)
	p.Proporcje.AspectRatio = o[2] / o[3]
	p:SetAttribute("Ocena", ocena)
end

-- pasek osi ocen z arkusza (pusty niebieskawy albo złoty), pigułka rozciągana 9-slice'em; props: Size w pikselach
function M.pasek(parent: Instance, zloty: boolean, props: { [string]: any }): ImageLabel
	-- wypełniony odcinek („zloty”) to ta sama pigułka co pusty pasek, zabarwiona na niebiesko
	local P = Kit.Kuznia.PasekPusty or { "", 60, 60 }
	local w, h = P[2], P[3]
	local wys = if props.Size then (props.Size :: UDim2).Y.Offset else 18
	local p = new("ImageLabel", { BackgroundTransparency = 1, Image = P[1], ScaleType = Enum.ScaleType.Slice,
		SliceCenter = Rect.new(h // 2, h // 2 - 1, w - h // 2, h // 2 + 1), SliceScale = math.max(0.01, wys / h),
		ImageColor3 = if zloty then M.NIEBIESKI else BIALY }, nil)
	for k, v in pairs(props) do
		(p :: any)[k] = v
	end
	p.Parent = parent
	return p
end

-- przygaszenie plakietki (ocena jeszcze nieosiągnięta albo stracona przy pudle)
function M.przygas(p: any, gas: boolean)
	-- bez przezroczystości: przez półprzezroczystą plakietkę prześwitywał pasek osi
	p.ImageColor3 = if gas then Color3.fromRGB(150, 148, 166) else BIALY
	p.ImageTransparency = 0
end

function M.plakietka(parent: Instance?, ocena: string, props: { [string]: any }?, _obrys: number?): ImageLabel
	local p = new("ImageLabel", { Name = "Ocena", BackgroundTransparency = 1, ScaleType = Enum.ScaleType.Fit }, nil)
	for k, v in pairs(props or {}) do
		(p :: any)[k] = v
	end
	new("UIAspectRatioConstraint", { Name = "Proporcje", AspectRatio = 1, DominantAxis = Enum.DominantAxis.Height }, p)
	M.ustaw(p, ocena)
	p.Parent = parent
	return p
end

------------------------------------------------------------------ koło
local RunService = game:GetService("RunService")

-- Obręcz, wskazówka, pasek szansy, fale i żeton z grafik Candy; drobne iskry to proste ramki w barwie oceny.
-- Wymiary w „jednostkach koła” (1000 = bok sceny); K przelicza je na piksele ramki, którą UIScale dopasowuje do okna
-- (litery nie mogą być wyższe niż 100 px przed skalowaniem, stąd mała ramka i skala w górę).
local K = 0.5
local function px(n: number): number
	return n * K
end
local MASKA = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.499, 0),
	NumberSequenceKeypoint.new(0.501, 1), NumberSequenceKeypoint.new(1, 1) })
local ZIELONY = Color3.fromRGB(130, 240, 140)
local CZERWONY = Color3.fromRGB(255, 96, 84)
local ZLOTY = Color3.fromRGB(255, 214, 90)
local OKRZYKI = { "NICE!", "GREAT!", "SUPER!", "EPIC!", "INSANE!", "GODLIKE!", "IMPOSSIBLE!" }
-- tor koła: promień wewnętrzny i grubość — z grafiki obręczy (KoloTor = promienie toru w ułamkach boku obrazu)
local R_WEW = 300
local BOK_KOLA = R_WEW / (Kit.Kuznia.KoloTor[1] or 0.3125)
local GRUBOSC = math.floor(BOK_KOLA * (Kit.Kuznia.KoloTor[2] or 0.4316) - R_WEW)
local NIEB_TXT = Color3.fromHex("4E7AAC")
local R_SRODEK = R_WEW + GRUBOSC / 2
-- tęcza ściśnięta do widocznej połowy gradientu paska (druga połowa jest przezroczysta)
local TECZA_PASKA = ColorSequence.new({
	ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 110, 110)), ColorSequenceKeypoint.new(0.12, Color3.fromRGB(255, 200, 90)),
	ColorSequenceKeypoint.new(0.24, Color3.fromRGB(150, 235, 110)), ColorSequenceKeypoint.new(0.36, Color3.fromRGB(100, 215, 255)),
	ColorSequenceKeypoint.new(0.5, Color3.fromRGB(240, 130, 255)), ColorSequenceKeypoint.new(1, Color3.fromRGB(240, 130, 255)),
})

-- biały pierścień z arkusza (Kit.Kuznia.Pierscien): wewnętrzny promień to 0,724 zewnętrznego, czyli przy średnicy
-- 2 × (R_WEW + GRUBOSC) leży dokładnie na torze obręczy; barwiony przez ImageColor3 albo gradient
local D_TORU = 2 * (R_WEW + GRUBOSC)
local function pierscien(parent: Instance, srednica: number, kolor: Color3, przezr: number, z: number): ImageLabel
	return new("ImageLabel", { BackgroundTransparency = 1, Image = (Kit.Kuznia.Pierscien or {})[1] or "", ImageColor3 = kolor,
		ImageTransparency = przezr, ScaleType = Enum.ScaleType.Stretch, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(px(srednica), px(srednica)), ZIndex = z }, parent)
end

local function zgas(p: any)
	M.przygas(p, true)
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
		return if d.procent then string.format("%d%%", math.floor(v * 100 + 0.5)) else Liczby.skrot(math.floor(v + 0.5))
	end

	local dim = new("TextButton", { Name = "KoloOcen", Text = "", AutoButtonColor = false, Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 1, BorderSizePixel = 0, ZIndex = Z }, warstwa)
	dim:SetAttribute("BezDzwieku", true)
	TS:Create(dim, TweenInfo.new(0.25), { BackgroundTransparency = 0.35 }):Play()
	-- okienko 832 × 984 px projektu (makieta 23) na płycie z grafiki; skala ekranu liczona raz (okienko żyje krótko).
	-- Paweł 23.12 (zrzut „UPGRADING CON”): było 890 i dół był ściśnięty. Teraz rzędy od góry: tytuł, oś ocen z GOAL, koło
	-- z miejscem na obrót wskazówki, statystyka, pigułki. Wyższe okienko zakrywa też komunikat okna pod spodem (y = 988).
	local OK_W, OK_H = 832, 984
	-- Karol 18.12 (zadanie: koło ulepszania na telefonie): na telefonie okienko poziome 1300 × 640 wypełniające ekran
	-- (Galaxy A06: skala ok. 0,49 zamiast 0,31) — koło z lewej, z prawej tytuł, oś ocen, pigułka statystyki, licznik
	-- rolek i Rybek oraz pigułki zasad jedna pod drugą (w AUTO numer próby i STOP obok siebie, 270 × 84); większe GRADE,
	-- CHANCE i GOAL. Napisy ≥ 11 px ekranu, STOP ≥ 32 px.
	local tel = CandyOkno.telefon()
	if tel then
		OK_W, OK_H = 1300, 640
	end
	local PX_ = if tel then 950 else OK_W / 2 -- środek kolumny tytułu, osi, statystyki i zasad
	local O = Kit.Kuznia.Okienko
	local okno = new("ImageLabel", { Name = "Okienko", BackgroundTransparency = 1, Image = O[1], ScaleType = Enum.ScaleType.Slice,
		SliceCenter = Rect.new(90, 90, O[2] - 90, O[3] - 90), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(OK_W, OK_H), ZIndex = Z, Active = true }, dim)
	local skalaOkna = CandyOkno.skala()
	if tel then
		local kam = workspace.CurrentCamera
		local v = if kam then kam.ViewportSize else Vector2.new(1920, 1080)
		if dim.AbsoluteSize.X > 2 and dim.AbsoluteSize.Y > 2 then
			v = Vector2.new(math.min(v.X, dim.AbsoluteSize.X), math.min(v.Y, dim.AbsoluteSize.Y))
		end
		skalaOkna = math.max(skalaOkna, math.min(v.X * 0.95 / OK_W, v.Y * 0.93 / OK_H))
	end
	local okSkala = new("UIScale", { Scale = skalaOkna * 0.7 }, okno)
	TS:Create(okSkala, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = skalaOkna }):Play()
	-- pigułka tytułu: ikona statystyki i „UPGRADING INT”, razem na środku pigułki
	local tytul = Male.pigulkaCzesc(okno, Kit.Questy.ZakladkaZolta, { Name = "Tytul", AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromOffset(PX_, if tel then 64 else 58), Size = UDim2.fromOffset(if tel then 540 else 520, 84), ZIndex = Z + 8 })
	local tytulTresc = new("Frame", { BackgroundTransparency = 1, Size = UDim2.fromScale(1, 0.92), ZIndex = Z + 9 }, tytul)
	new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center,
		VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0, 12) }, tytulTresc)
	if d.ikonaStat then
		new("ImageLabel", { BackgroundTransparency = 1, Image = d.ikonaStat.obraz or "", ImageRectOffset = d.ikonaStat.wycinek or Vector2.zero,
			ImageRectSize = d.ikonaStat.rozmiar or Vector2.zero, ScaleType = Enum.ScaleType.Fit, LayoutOrder = 1,
			Size = UDim2.fromOffset(54, 54), ZIndex = Z + 9 }, tytulTresc)
	end
	napis(tytulTresc, "UPGRADING " .. string.upper(tostring(d.skrot or d.nazwa or "STAT")), { TextScaled = false, TextSize = 44,
		AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, 50), LayoutOrder = 2, ZIndex = Z + 9 }, 3.5)
	-- pigułki zasad na dole: trafienie podnosi ocenę, pudło kończy próbę, przedmiot zostaje. W AUTO (playtest #16a):
	-- z lewej numer próby, z prawej czerwony STOP (okno kuźni jest wtedy zasłonięte, więc STOP musi być tutaj)
	local A = d.auto
	-- jeden rząd: wspólna wysokość, 20 px odstępu, brzegi równo z pigułką statystyki; na telefonie pigułki zasad jedna
	-- pod drugą
	local PIGULKI_H = if tel then (if A then 84 else 72) else 60
	local DOL_Y = if tel then 514 else OK_H - 88
	local function pigulkaDolu(tekst: string, kolorPig: string, x: number, y: number, w: number, klasa: string?): (any, TextLabel)
		local p = Male.pigulka(okno, kolorPig, { Name = "Pigulka", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(x, y),
			Size = UDim2.fromOffset(w, PIGULKI_H), ZIndex = Z + 8 }, klasa)
		local t = napis(p, tekst, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.47),
			Size = UDim2.new(1, -PIGULKI_H * 0.8, 0.46, 0), ZIndex = Z + 9 }, 3)
		return p, t
	end
	local napisProby: TextLabel? = nil -- „AUTO - TRY n”, zmienia się przy każdej próbie serii
	-- Karol 19.12 (zadanie: uwagi z gry na telefonie, „bardzo dużo tekstu… nie wiem, co się dzieje”): pigułki zasad
	-- („HIT = GRADE UP”, „MISS = …”) tłumaczą rzut przed nim; przy wyniku chowają się, żeby został sam wynik
	local pigulkiZasad: { GuiObject } = {}
	if A then
		local w = if tel then 270 else 340
		local _, t = pigulkaDolu("AUTO  -  TRY " .. tostring(A.proba or 1), "Niebieska", PX_ - w / 2 - 10, DOL_Y, w)
		napisProby = t
		local stop, stopNapis = pigulkaDolu("STOP", "Czerwona", PX_ + w / 2 + 10, DOL_Y, w, "ImageButton")
		stop.Name = "Stop"
		stop.Activated:Connect(function()
			if not stop.Active then
				return
			end
			stop.Active = false
			stop.ImageColor3 = Color3.fromRGB(175, 185, 195)
			stopNapis.Text = "STOPPING"
			dzwiek("tick", 0.3, 0.8)
			if A.stop then
				A.stop()
			end
		end)
	else
		local HIT, MISS = "HIT = GRADE UP", "MISS = ROLL ENDS, ITEM SAFE"
		-- dłuższy napis dostaje szerszą pigułkę, żeby litery w obu były podobnej wielkości
		table.insert(pigulkiZasad, (pigulkaDolu(HIT, "Zielona", if tel then PX_ else PX_ - 220, if tel then 467 else DOL_Y, if tel then 560 else 260)))
		table.insert(pigulkiZasad, (pigulkaDolu(MISS, "Niebieska", if tel then PX_ else PX_ + 140, if tel then 549 else DOL_Y, if tel then 560 else 420)))
	end

	------------------------------------------------------------ scena koła
	local scena = new("Frame", { Name = "Scena", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5),
		-- wskazówka krąży na zewnątrz obręczy, w promieniu ok. 0,61 boku sceny: cały jej obrót mieści się między GOAL
		-- a pigułką statystyki (na telefonie w okienku)
		Position = if tel then UDim2.fromOffset(340, 320) else UDim2.fromOffset(OK_W / 2, 493),
		Size = if tel then UDim2.fromOffset(490, 490) else UDim2.fromOffset(462, 462), ZIndex = Z }, okno)
	new("UIAspectRatioConstraint", { AspectRatio = 1 }, scena)
	local kolo = new("Frame", { Name = "Kolo", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(px(1000), px(1000)), ZIndex = Z }, scena)
	local dopas = new("UIScale", { Scale = 0.3 }, kolo)
	local pop = new("NumberValue", { Value = 0.55 }, dim)
	local function skaluj()
		-- scena leży w okienku z własnym UIScale: dzielimy przez nie, żeby nie skalować dwa razy
		dopas.Scale = math.max(0.05, scena.AbsoluteSize.Y / math.max(0.01, okSkala.Scale) / px(1000)) * pop.Value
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

	new("ImageLabel", { Name = "Obrecz", BackgroundTransparency = 1, Image = Kit.Kuznia.Kolo, ScaleType = Enum.ScaleType.Stretch,
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(px(BOK_KOLA), px(BOK_KOLA)), ZIndex = Z + 1 }, kolo)
	-- pierścień z grafiki dokładnie na torze: przy pudle miga na czerwono
	local torObrys = pierscien(kolo, D_TORU, CZERWONY, 1, Z + 3)

	-- pasek szansy: łuk symetryczny względem dołu koła, o połowie szerokości h = szansa × 180°. Dwie połówki pierścienia
	-- z grafiki w nieobróconych ramkach przycinających; gradient przezroczystości na obrazku odsłania kąty (obrót − 180°,
	-- obrót), kolor gradientu barwi biały pierścień na barwę oceny (tęcza dla SSS).
	local WARSTWY = {
		{ D = D_TORU + 36, przezr = 0.72 }, -- poświata: ta sama grafika, większa i półprzezroczysta
		{ D = D_TORU, przezr = 0 }, -- pasek
	}
	local luk: { any } = {}
	local polowki: { Frame } = {}
	for polowa = 1, 2 do
		local prawa = polowa == 1
		local clip = new("Frame", { BackgroundTransparency = 1, ClipsDescendants = true, Position = UDim2.fromScale(if prawa then 0.5 else 0, 0),
			Size = UDim2.fromScale(0.5, 1), ZIndex = Z + 2, Visible = false }, kolo)
		polowki[polowa] = clip
		for _, w in ipairs(WARSTWY) do
			local f = pierscien(clip, w.D, BIALY, w.przezr, Z + 2)
			f.Position = UDim2.new(if prawa then 0 else 1, 0, 0.5, 0)
			local g = new("UIGradient", { Transparency = MASKA, Color = ColorSequence.new(kolor) }, f)
			table.insert(luk, { f = f, g = g, prawa = prawa, D = w.D, przezr = w.przezr })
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
			x.g.Color = if ocena == "SSS" then TECZA_PASKA else ColorSequence.new(c or M.KOLORY[ocena or "F"] or BIALY)
		end
	end
	local lukH = new("NumberValue", { Value = 0 }, dim)
	table.insert(polaczenia, lukH.Changed:Connect(ustawLuk))
	ustawLuk(0)
	-- pasek „przewraca się”: rozbłyska na zewnątrz i gaśnie, po czym wraca z wnętrza w barwie nowej oceny
	local function obrocLuk(ocena: string)
		for _, x in ipairs(luk) do
			TS:Create(x.f, TweenInfo.new(0.1, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
				{ Size = UDim2.fromOffset(px(x.D * 1.08), px(x.D * 1.08)), ImageTransparency = 1 }):Play()
		end
		task.wait(0.1)
		barwaLuku(ocena)
		for _, x in ipairs(luk) do
			x.f.Size = UDim2.fromOffset(px(x.D * 0.9), px(x.D * 0.9))
			TS:Create(x.f, TweenInfo.new(0.26, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
				{ Size = UDim2.fromOffset(px(x.D), px(x.D)), ImageTransparency = x.przezr }):Play()
		end
	end

	-- żeton z literą na środku: obraca się jak moneta (szerokość do zera i z powrotem) i podskakuje
	-- żeton to plakietka oceny z arkusza (litera w obrazku), szerokość z proporcji obrazka
	local ZY, ZWYS = px(486), px(210)
	local function szerZetonu(o: string): number
		local ob = obrazOceny(o)
		return ZWYS * ob[2] / ob[3]
	end
	local zeton = new("ImageLabel", { Name = "Litera", BackgroundTransparency = 1, ScaleType = Enum.ScaleType.Stretch,
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(C, ZY), Size = UDim2.fromOffset(szerZetonu(start), ZWYS), ZIndex = Z + 4 }, kolo)
	local function ustawZeton(o: string)
		Oceny.ustaw(zeton, o)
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

	local hGrade = 86 -- Karol 18.12: większe GRADE i CHANCE na telefonie; od 23.12 tak samo na komputerze (było 9–10 px)
	local pigGrade = Male.pigulkaCzesc(kolo, Kit.Kuznia.Pigulka, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(C, px(322)),
		Size = UDim2.fromOffset(px(300), px(hGrade)), ZIndex = Z + 3 })
	local napisGrade = napis(kolo, "GRADE", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(C, px(320)),
		Size = UDim2.fromOffset(px(260), px(58)), TextColor3 = BIALY, ZIndex = Z + 4 }, px(5))
	napisGrade:GetPropertyChangedSignal("Visible"):Connect(function()
		pigGrade.Visible = napisGrade.Visible
	end)
	local szansaNapis = napis(kolo, "", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(C, px(648)), Size = UDim2.fromOffset(px(330), px(74)),
		ZIndex = Z + 4 }, px(6))
	local szansaSkala = new("UIScale", {}, szansaNapis)
	local szansaPodpis = napis(kolo, "CHANCE", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(C, px(716)),
		Size = UDim2.fromOffset(px(290), px(56)),
		TextColor3 = NIEB_TXT, FontFace = Font.new("rbxasset://fonts/families/FredokaOne.json"), ZIndex = Z + 4 }, px(4))
	szansaPodpis:FindFirstChildOfClass("UIStroke").Enabled = false

	-- wskazówka: strzałka na zewnątrz toru i kreska przez tor; za nią ciągnie się smuga
	local function strzalkaNa(uchwyt: Frame, przezr: number, zObrysem: boolean): TextLabel
		local t = new("TextLabel", { BackgroundTransparency = 1, Text = "▼", FontFace = Font.fromEnum(Enum.Font.GothamBold), TextScaled = true, TextColor3 = ZLOTY,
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
	-- grafika wskazówki ma czubek u góry po lewej (−38,8° od pionu): obrót o 218,8° kieruje go w dół, do środka koła;
	-- po obrocie czubek leży 113 jednostek koła pod środkiem obrazka
	local grot = new("ImageLabel", { Name = "Grot", BackgroundTransparency = 1, Image = Kit.Kuznia.Wskazowka[1], ScaleType = Enum.ScaleType.Stretch,
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(C, C - px(R_WEW + GRUBOSC) + px(16) - px(113)),
		Size = UDim2.fromOffset(px(150), px(150 * 305 / 256)), Rotation = 218.8, ZIndex = Z + 6 }, uchwyt)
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
	-- Oś mieści się w okienku także przy F → SSS (Paweł 9.12: „SSS nie może wychodzić za ekran”): najwyżej 600 px
	-- szerokości, wyśrodkowana, przy długiej osi mniejsze plakietki; GOAL stoi pod plakietką celu, nie obok.
	local n = math.max(1, i1 - i0)
	local odstep = math.min(0.14, (if tel then 470 else 600) / OK_W / n)
	local x0 = PX_ / OK_W - (i1 - i0) * odstep / 2
	local OS_Y = (if tel then 178 else 146) / OK_H
	local WYS_PL = if n >= 6 then 50 elseif n >= 4 then 56 else 60
	-- pasek osi z grafik: pusty pod spodem, złoty odsłaniany ramką przycinającą (bez ściskania końców pigułki)
	local dlOsi = (i1 - i0) * odstep * OK_W
	M.pasek(okno, false, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale(x0, OS_Y), Size = UDim2.fromOffset(dlOsi, 22), ZIndex = Z + 7 })
	local postep = new("Frame", { BackgroundTransparency = 1, ClipsDescendants = true, AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale(x0, OS_Y),
		Size = UDim2.fromOffset(0, 22), ZIndex = Z + 7 }, okno)
	M.pasek(postep, true, { Size = UDim2.fromOffset(dlOsi, 22), ZIndex = Z + 7 })
	for i = i0, i1 do
		local o = M.KOLEJNOSC[i]
		local p = M.plakietka(okno, o, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(x0 + (i - i0) * odstep, OS_Y),
			Size = UDim2.fromOffset(WYS_PL, WYS_PL), ZIndex = Z + 8 })
		szczeble[o] = { plakietka = p, skala = new("UIScale", { Scale = if i == i0 then 1.25 else 1 }, p), nr = i - i0 }
		if i ~= i0 then
			zgas(p)
		end
	end
	napis(okno, "GOAL", { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(x0 + (i1 - i0) * odstep, 0, OS_Y, WYS_PL * 0.5 + 10),
		Size = UDim2.fromOffset(if tel then 104 else 70, if tel then 34 else 22), TextColor3 = ZLOTY, ZIndex = Z + 8 }, 2.5)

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
	local PIG_Y = if tel then 316 else OK_H - 164
	local PIG_W, PIG_H = if tel then 560 else 700, if tel then 72 else 64
	-- biała pigułka statystyki z grafiki wiersza (po dojściu do celu: złoty wiersz)
	local pigula = Male.pigulkaCzesc(okno, Kit.Kuznia.Wiersz, { Name = "Statystyka", AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromOffset(PX_, PIG_Y), Size = UDim2.fromOffset(PIG_W, PIG_H), ZIndex = Z + 7 })
	local pigSkala = new("UIScale", {}, pigula)
	local pigTresc = new("Frame", { BackgroundTransparency = 1, Size = UDim2.fromScale(1, 0.96), ZIndex = Z + 8 }, pigula)
	new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center,
		VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0, 14) }, pigTresc)
	if tel then
		-- miejsce na strzałkę ▲ jest za liczbą: tyle samo z lewej, żeby litera, nazwa i liczba stały na środku pigułki
		new("UIPadding", { PaddingLeft = UDim.new(0, 42) }, pigTresc)
	end
	local pigOcena = M.plakietka(pigTresc, obecna, { Size = UDim2.fromScale(0.11, 0.72), LayoutOrder = 1, ZIndex = Z + 8 }, 2.5)
	local pigOcenaSkala = new("UIScale", {}, pigOcena)
	-- nazwa i liczba tą samą wielkością liter (px projektu, UIScale okienka zmniejsza je razem z nim)
	local PX_STAT = math.floor(PIG_H * 0.54)
	napis(pigTresc, nazwa, { TextScaled = false, TextSize = PX_STAT, AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromScale(0, 0.7),
		TextColor3 = barwaStat, LayoutOrder = 2, ZIndex = Z + 8 }, 2.5)
	local pole = new("Frame", { BackgroundTransparency = 1, Size = UDim2.new(0, PX_STAT * 4.4, 1, 0), LayoutOrder = 3, ZIndex = Z + 8 }, pigTresc)
	local okienko = new("Frame", { BackgroundTransparency = 1, ClipsDescendants = true, Size = UDim2.fromScale(0.72, 1), ZIndex = Z + 8 }, pole)
	local function nowaLiczba(tekst: string, y: number): TextLabel
		return napis(okienko, tekst, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale(0.04, y), Size = UDim2.new(0.94, 0, 0, PX_STAT),
			TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = barwaStat, ZIndex = Z + 8 }, 2.5)
	end
	local liczba = nowaLiczba(fmt(d.teraz), 0.5)
	local wGore = new("TextLabel", { BackgroundTransparency = 1, Text = "▲", FontFace = Font.fromEnum(Enum.Font.GothamBold), TextScaled = true, TextColor3 = ZIELONY,
		TextTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.85, 0.5), Size = UDim2.fromScale(0.34, 0.7), ZIndex = Z + 8 }, pole)
	local wGoreObrys = new("UIStroke", { Color = INK, Thickness = 2.5, Transparency = 1, LineJoinMode = Enum.LineJoinMode.Round }, wGore)
	local wGoreSkala = new("UIScale", {}, wGore)
	-- pigułka rośnie w miejscu (dawniej wjeżdżała od dołu i po drodze zasłaniała AUTO i STOP)
	pigSkala.Scale = 0.6
	TS:Create(pigSkala, TweenInfo.new(0.45, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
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
			wGore.Position = UDim2.fromScale(0.85, 0.85)
			wGoreSkala.Scale = 0.2
			TS:Create(wGoreSkala, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
			TS:Create(wGore, TweenInfo.new(0.45, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = UDim2.fromScale(0.85, 0.47) }):Play()
		else
			TS:Create(wGore, TweenInfo.new(0.2), { TextTransparency = 1 }):Play()
			TS:Create(wGoreObrys, TweenInfo.new(0.2), { Transparency = 1 }):Play()
		end
	end
	local iPiguly, biezaca = iOb, d.teraz

	-- po bokach statystyki: która rolka i ile Rybek poszło
	local ileRolek = math.max(1, i1 - i0)
	-- Komputer: w pigułce statystyki, przy jej końcach. Karol 18.12 (zadanie: koło na telefonie): na telefonie w wierszu
	-- pod pigułką
	local gospodarz: GuiObject = if tel then okno else pigula
	local LICZ_Y = if tel then 388 else PIG_H * 0.47
	local LEWY, PRAWY = if tel then PX_ - 270 else 30, if tel then PX_ + 270 else PIG_W - 26
	local licznik = napis(gospodarz, "", { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromOffset(LEWY, LICZ_Y),
		Size = UDim2.fromOffset(if tel then 220 else 150, if tel then 42 else 28), TextXAlignment = Enum.TextXAlignment.Left,
		TextColor3 = NIEB_TXT, FontFace = Font.new("rbxasset://fonts/families/FredokaOne.json"), ZIndex = Z + 8 }, 2.5)
	licznik:FindFirstChildOfClass("UIStroke").Enabled = false
	local RYBKA = if tel then 56 else 46
	new("ImageLabel", { BackgroundTransparency = 1, Image = I.Rybka or "", ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.fromOffset(PRAWY, LICZ_Y), Size = UDim2.fromOffset(RYBKA, RYBKA), ZIndex = Z + 8 }, gospodarz)
	local wydane = napis(gospodarz, "0", { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.fromOffset(PRAWY - RYBKA - 8, LICZ_Y),
		Size = UDim2.fromOffset(if tel then 150 else 96, if tel then 44 else 34), TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = ZLOTY, ZIndex = Z + 8 }, 3)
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
	-- fala: pierścień z grafiki rozchodzi się od toru i gaśnie
	local function fala(barwa: Color3, doSrednicy: number, czas: number)
		local f = pierscien(kolo, D_TORU * 0.8, barwa, 0.05, Z + 3)
		TS:Create(f, TweenInfo.new(czas, Enum.EasingStyle.Quart, Enum.EasingDirection.Out),
			{ Size = UDim2.fromOffset(px(doSrednicy), px(doSrednicy)), ImageTransparency = 1 }):Play()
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
	local function wynikNapis(tekst: string, barwa: Color3): TextLabel
		for _, pz in pigulkiZasad do
			pz.Visible = false
		end
		local t = napis(kolo, tekst, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(C, px(128)), Size = UDim2.fromOffset(px(760), px(150)),
			TextColor3 = barwa, Rotation = -4, ZIndex = Z + 9 }, px(10))
		podskok(new("UIScale", {}, t), 0.2, 0.4)
		return t
	end

	barwaLuku(start)
	task.wait(0.5 / tempo)

	------------------------------------------------------------ rolki
	local kier = 1
	local smieci: { Instance } = {} -- napisy po pudle (MISS!, ITEM KEEPS), sprzątane przed następną próbą serii AUTO
	-- AUTO: koło wraca do stanu startu próby (przedmiot po pudle się nie zmienił, więc start, cel i liczby te same)
	local function odNowa(nowy: { any })
		for _, o in ipairs(smieci) do
			o:Destroy()
		end
		table.clear(smieci)
		przebieg = nowy
		kier = 1
		zeton.ImageColor3 = BIALY
		zeton.ImageTransparency = 0
		zeton.Rotation = 0
		zeton.Position = UDim2.fromOffset(C, ZY)
		ustawZeton(start)
		zeton.Size = UDim2.fromOffset(0, ZWYS)
		TS:Create(zeton, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = UDim2.fromOffset(szerZetonu(start), ZWYS) }):Play()
		napisGrade.Visible = true
		szansaNapis.Text = ""
		szansaNapis.Visible, szansaPodpis.Visible = true, true
		for o, sz in pairs(szczeble) do
			M.ustaw(sz.plakietka, o)
			M.przygas(sz.plakietka, sz.nr ~= 0)
			sz.skala.Scale = if sz.nr == 0 then 1.25 else 1
		end
		postep.Size = UDim2.fromOffset(0, 22)
		postep.Visible = true
		lukH.Value = 0
		barwaLuku(start)
		TS:Create(blask, TweenInfo.new(0.3), { ImageColor3 = kolor, ImageTransparency = 0.62 }):Play()
		promienie.ImageColor3 = kolor
		iPiguly, biezaca = iOb, d.teraz
	end

	-- jedna próba: rolki po kolei aż do pudła albo celu, potem finał → true, gdy doszło do celu
	local function zagraj(): boolean
	local dotarl, pudlo = false, false
	for nr, p in ipairs(przebieg) do
		local kNa = M.KOLORY[p.na] or BIALY
		local szansa = math.clamp(p.szansa, 0, 1)
		-- pasek rozsuwa się (albo zwęża) do szansy tej rolki
		TS:Create(lukH, TweenInfo.new(0.4, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Value = szansa * 180 }):Play()
		szansaNapis.Text = string.format(if szansa >= 0.1 then "%.0f%%" else "%.1f%%", szansa * 100)
		szansaNapis.TextColor3 = M.KOLORY[p.z] or BIALY
		podskok(szansaSkala, 1.5, 0.25)
		licznik.Text = string.format("ROLL %d / %d", nr, ileRolek)
		local koszt = tonumber(d.kosztRolki) or 0
		if koszt > 0 then
			razem += koszt
			wydane.Text = Liczby.skrot(razem)
			-- koszt rolki odlatuje w górę znad licznika Rybek
			local mx, my = if tel then 1130 else 700, if tel then 356 else PIG_Y - PIG_H / 2 - 22
			local minus = napis(okno, "-" .. Liczby.skrot(koszt), { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(mx, my), Size = UDim2.fromOffset(100, 40),
				TextColor3 = Color3.fromRGB(255, 120, 100), ZIndex = Z + 9 }, 2.5)
			TS:Create(minus, TweenInfo.new(0.8, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = UDim2.fromOffset(mx, my - 50), TextTransparency = 1 }):Play()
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
				M.przygas(sz.plakietka, false)
				sz.skala.Scale = 1.9
				TS:Create(sz.skala, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1.25 }):Play()
				TS:Create(postep, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.fromOffset(sz.nr * odstep * OK_W + 8, 22) }):Play()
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
			torObrys.ImageTransparency = 0.15
			TS:Create(torObrys, TweenInfo.new(0.6), { ImageTransparency = 1 }):Play()
			TS:Create(blask, TweenInfo.new(0.4), { ImageColor3 = Color3.fromRGB(255, 60, 40), ImageTransparency = 0.55 }):Play()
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
		TS:Create(grot, TweenInfo.new(0.3), { ImageTransparency = 1 }):Play()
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
		task.spawn(trzes, 7 + st, 10)
		wynikNapis("GRADE " .. cel .. "!", if cel == "SSS" then ZLOTY else kC)
		-- cel osiągnięty: niebieska ramka wokół wiersza statystyki
		Male.ustawCzesc(pigula, Kit.Kuznia.PasekPusty)
		pigula.ImageColor3 = M.NIEBIESKI
		Male.pigulkaCzesc(pigula, Kit.Kuznia.Wiersz, { Name = "Srodek", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.new(1, -22, 1, -22), ZIndex = Z + 7 })
		podskok(pigSkala, 1.18, 0.45)
		if fmt(d.potem) ~= fmt(biezaca) and type(d.potem) == "number" then
			zmienLiczbe(d.potem, true)
		end
		task.wait(1.9 / tempo)
	elseif pudlo then
		-- żeton szarzeje i wypada z koła; przedmiot zostaje z oceną sprzed próby
		dzwiek("boom", 0.3, 1.3)
		zeton.ImageColor3 = Color3.fromRGB(120, 116, 130)
		napisGrade.Visible = false
		task.wait(0.2)
		TS:Create(zeton, TweenInfo.new(0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
			{ Position = UDim2.fromOffset(C + px(70), ZY + px(760)), Rotation = 55, ImageTransparency = 1 }):Play()
		szansaNapis.Visible, szansaPodpis.Visible = false, false
		for _, sz in pairs(szczeble) do
			zgas(sz.plakietka)
			sz.skala.Scale = 1
		end
		postep.Visible = false
		task.wait(0.5)
		table.insert(smieci, wynikNapis("MISS!", CZERWONY))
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
			TextColor3 = NIEB_TXT, ZIndex = Z + 6 }, px(5))
		local stara = M.plakietka(kolo, tostring(d.obecna or start), { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(C, px(540)),
			Size = UDim2.fromOffset(px(240), px(130)), ZIndex = Z + 6 }, px(8))
		table.insert(smieci, info)
		table.insert(smieci, stara)
		podskok(new("UIScale", {}, stara), 0.1, 0.35)
		podskok(new("UIScale", {}, info), 0.1, 0.35)
		podskok(pigSkala, 1.1, 0.35)
		-- w serii AUTO krótsza pauza po pudle: zaraz kręci następna próba
		task.wait((if A and A.nastepna then 1.0 else 1.7) / tempo)
	end
	return dotarl
	end

	-- AUTO: po pudle następna próba w tym samym okienku, aż do celu, STOP albo końca serii
	local dotarl = zagraj()
	while not dotarl and A and A.nastepna do
		local nowy = A.nastepna()
		if type(nowy) ~= "table" or type(nowy.przebieg) ~= "table" or #nowy.przebieg == 0 then
			break
		end
		odNowa(nowy.przebieg)
		if napisProby then
			napisProby.Text = "AUTO  -  TRY " .. tostring(nowy.proba or "")
		end
		task.wait(0.4 / tempo)
		dotarl = zagraj()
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
