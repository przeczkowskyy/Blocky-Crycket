--[[
	ZakladkaUmiejetnosci — zakładka SKILLS w oknie drzewka umiejętności (D-279, Paweł 15.12.2026: makieta 46
	z poprawkami). Projekt: B&C/UI/Zakładka umiejętności w drzewku (propozycja).md. Buduje ją SkillTreeClient
	(trzecia zakładka obok PLAYER | PETS) i kładzie na polu mapy okna (Kit.Drzewko.Mapa, piksele projektu 1920 × 1080).

	- BATTLE SLOTS (u góry): trzy heksy slotów walki I–III. Zajęty: fioletowy, ikona, nazwa pod heksem, LV.
	  Pusty: biały z „+” (zielona poświata, gdy wybrana umiejętność może do niego wejść). Zamknięty: szary z kłódką
	  i napisem SKILL TREE (sloty otwiera drzewko, nie cena w Diamentach) — kliknięcie przenosi do heksa
	  SKILL SLOT w zakładce PLAYER. Obok IN BATTLE: dwie zasady i wiersz z następnym slotem do otwarcia.
	- Siatka: wszystkie umiejętności klasy gracza (atrybut Class) — najpierw założone (ptaszek, numer slotu), potem
	  kupione, na końcu niekupione: szare, przygaszone, z kłódką i podpisem IN TREE. Ikony dokładnie na środku lica
	  heksa (HEKS.LicoGora/LicoDol), nazwy pod heksem.
	- Karta wybranej umiejętności (po prawej, zawsze widoczna): nazwa, ACTIVE/PASSIVE · klasa, ikona z poziomem,
	  wiersze LEVEL / MANA / EFFECT / NEXT LEVEL (albo UNLOCK), linia stanu i dwa przyciski równej szerokości:
	  UPGRADE / UNLOCK (skok do heksa w zakładce PLAYER — tam działa przytrzymanie, D-256) i EQUIP / UNEQUIP.
	- Liczby (te same wzory co karta węzła drzewka i silnik walki): siła = 1 + per% × (poziom − 1), per = 10 z
	  SkillTreeData (D-276; silnik: premia_poziomu_umiejetnosci = 0,1). EFFECT = opis z Shared.SkilleDane (dane
	  walki) przeliczony przez siłę: u aktywnych obrażenia („Damage: …%”), u pasywek z poziomami (SHIELD BLOCK,
	  WAR CRY) wszystkie procenty. Ceny: SkillTreeData.cost, przez Liczby.skrot (D-252).
	- Zakładanie: dotknięcie umiejętności + EQUIP (pierwszy wolny otwarty slot; gdy wszystkie zajęte, sloty migają
	  z napisem „tap a slot to replace” i dotknięcie slotu podmienia); dotknięcie pustego slotu przy wybranej
	  umiejętności; przeciąganie z siatki na slot, ze slotu na slot (zamiana — robi ją serwer) i ze slotu poza
	  sloty (zdjęcie). UNEQUIP ALL zdejmuje wszystko.
	- Serwer bez zmian: ReplicatedStorage.SkillSloty (RemoteFunction) — "wybierz", slot, id | "" (serwer przyjmuje
	  jedno wywołanie na 0,2 s, dlatego kolejka). Stan liczony tu z atrybutów gracza SkillTree, Class i SkillLoadout
	  tym samym sposobem co serwer (sloty z węzłów SkillSlots, umiejętności z gałęzi Skills własnej klasy).

	local Z = require(script.Parent.ZakladkaUmiejetnosci).nowa({
		rodzic = panel, pozycja = UDim2, doDrzewa = function(idWezla) end, zmiana = function() end })
	Z.pokaz(true | false)   Z.wykrzyknik() -> boolean (wolny otwarty slot i kupiona, niezałożona umiejętność)
]]

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")
local TS = game:GetService("TweenService")
local HttpService = game:GetService("HttpService")

local Shared = RS:WaitForChild("Shared")
local Data = require(Shared:WaitForChild("SkillTreeData")) :: any
local Icons = require(Shared:WaitForChild("SkillTreeIcons")) :: any
local Kit = require(Shared:WaitForChild("CandyKit")) :: any
local Liczby = require(Shared:WaitForChild("Liczby")) :: any
local Male = require(script.Parent:WaitForChild("CandyMale")) :: any
local okSD, wynikSD = pcall(function()
	return require(Shared:WaitForChild("SkilleDane", 10) :: any)
end)
local SkilleDane: any = if okSD and type(wynikSD) == "table" then wynikSD else {}

local player = Players.LocalPlayer

------------------------------------------------------------ stałe
local HEKS = Kit.Drzewko.Heks
local KK = Kit.Karta
local IK = Kit.Ikona
local FACE_CY = (HEKS.LicoGora + HEKS.LicoDol) / 2 -- środek lica kafla (bez dolnej wargi) w ułamku wysokości obrazu
local PROP = HEKS.Obraz[2] / HEKS.Obraz[1]
local SLOTOW = 3
local RZYM = { "I", "II", "III" }
local SLOT_WEZEL = { "Player_Slot1", "Player_Slot2", "Player_Slot3" }
local KLASA_NAZWA = { Warrior = "WARRIOR", Scout = "SCOUT", Mage = "MAGE" }

local FONT = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local FONT_MALY = Font.new("rbxasset://fonts/families/FredokaOne.json")
local BIALY = Color3.new(1, 1, 1)
local INK = Color3.fromRGB(20, 14, 18)
local CIEMNY = Color3.fromRGB(30, 52, 86)
local SZARY_TXT = Color3.fromRGB(96, 124, 160)
local FIOLET = Color3.fromRGB(158, 92, 226)
local SZARY_NAGLOWEK = Color3.fromRGB(128, 138, 152)
local NIEB = Color3.fromRGB(44, 132, 226)
local ZIELONY = Color3.fromRGB(58, 168, 72)
local ZIELONA_POSWIATA = Color3.fromRGB(120, 230, 120)
local ZLOTY = Color3.fromRGB(255, 214, 64)
local LV_KOLOR = Color3.fromRGB(255, 226, 90)
local CZERWONY = Color3.fromRGB(214, 60, 50)
local NO_MONEY = Color3.fromRGB(255, 120, 110)
local GRANAT_KOLKO = Color3.fromRGB(40, 56, 110)
local RAMKA_TLO = Color3.fromRGB(232, 243, 252)
local RAMKA_LINIA = Color3.fromRGB(150, 196, 232)
local WIERSZ_LINIA = Color3.fromRGB(190, 140, 236)
local PODPOWIEDZ = Color3.fromRGB(86, 122, 170)
local QUICK = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local POP = TweenInfo.new(0.36, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
local MIG = TweenInfo.new(0.45, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true)

-- Układ w pikselach projektu względem pola mapy okna (1611 × 791). Poprawki Pawła do makiety 46: równe marginesy
-- M wszędzie (lewa kolumna, karta, przyciski), nic nie wchodzi na krawędzie ramek, ikony na środku heksów.
local POLE_W = Kit.Drzewko.Mapa[3] - Kit.Drzewko.Mapa[1]
local POLE_H = Kit.Drzewko.Mapa[4] - Kit.Drzewko.Mapa[2]
local M = 24
local GORA = 20 -- odstęp od górnej i dolnej krawędzi pola
local LEWA_W = 1082
local KARTA_X = M + LEWA_W + M
local KARTA_W = POLE_W - KARTA_X - M -- 457
local KARTA_H = POLE_H - 2 * GORA -- 751
local SLOTY_H = 244
local SIATKA_Y = GORA + SLOTY_H + 16
local SIATKA_H = POLE_H - GORA - SIATKA_Y -- 491
-- sloty walki
local SLOT_W = 144
local SLOT_X = { 115, 295, 475 }
local SLOT_TOP = 64 -- numery slotów nie wchodzą na wiersz tytułu
local BITWA_X = 590 -- kolumna IN BATTLE
local BITWA_W = LEWA_W - M - BITWA_X
-- siatka umiejętności: 5 kolumn na całą szerokość ramki
local KOLUMN = 5
local KAF_W = 126
local KAF_TOP = 56
local KAF_WIERSZ = 174
local KOL_W = (LEWA_W - 2 * M) / KOLUMN
-- karta (rama karty przedmiotu Candy, jak podpowiedź heksa): rama w skali KFR, nagłówek i treść w skali KF
local KF = KARTA_W / KK.Obraz[1]
local KFR = KF * 0.62
local K_NX, K_NY = KK.NaglowekRect[1] * KFR, KK.NaglowekRect[2] * KFR
local K_NDOL = K_NY + KK.NaglowekRect[4] * KF
local K_GORA = K_NDOL + (KK.SliceGora - KK.NaglowekRect[2] - KK.NaglowekRect[4]) * KF -- początek białego wnętrza
local K_DOL = KK.DolWnetrza * KFR -- dolna rama
local KM = 40 -- margines treści karty (rama ok. 24 px + 16)
local K_HEKS_W = 116
local K_WIERSZE_Y = 290
local K_PRZYCISK_H = 58
local K_PRZYCISK_Y = KARTA_H - K_DOL - 20 - K_PRZYCISK_H
local K_STAN_Y = K_PRZYCISK_Y - 44

------------------------------------------------------------ pomocnicze
local function new(class: string, props: { [string]: any }, parent: Instance?): any
	local o = Instance.new(class)
	for k, v in pairs(props) do
		(o :: any)[k] = v
	end
	o.Parent = parent
	return o
end

-- napis Luckiest Guy z obrysem; domyślnie TextScaled do px (długie nazwy maleją, nie wychodzą poza pole)
local function napis(parent: Instance, s: string, props: { [string]: any }, px: number, obrys: number?): TextLabel
	local t = new("TextLabel", { BackgroundTransparency = 1, FontFace = FONT, Text = s, TextColor3 = BIALY, TextSize = px,
		TextScaled = true, Active = false }, nil)
	for k, v in pairs(props) do
		(t :: any)[k] = v
	end
	if t.TextScaled then
		new("UITextSizeConstraint", { MaxTextSize = px, MinTextSize = 8 }, t)
	end
	local g = if obrys ~= nil then obrys else math.max(2, px * 0.09)
	if g > 0 then
		new("UIStroke", { Color = INK, Thickness = g, LineJoinMode = Enum.LineJoinMode.Round }, t)
	end
	t.Parent = parent
	return t
end

-- tekst Fredoka bez obrysu
local function tresc(parent: Instance, s: string, props: { [string]: any }, px: number): TextLabel
	local t = new("TextLabel", { BackgroundTransparency = 1, FontFace = FONT_MALY, Text = s, TextColor3 = CIEMNY, TextSize = px,
		TextScaled = true, Active = false }, nil)
	for k, v in pairs(props) do
		(t :: any)[k] = v
	end
	if t.TextScaled then
		new("UITextSizeConstraint", { MaxTextSize = px, MinTextSize = 8 }, t)
	end
	t.Parent = parent
	return t
end

-- jasna ramka z zaokrąglonymi rogami (sekcje BATTLE SLOTS i siatki, jak na makiecie 46)
local function ramka(parent: Instance, x: number, y: number, w: number, h: number, nazwa: string): Frame
	local f = new("Frame", { Name = nazwa, Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(w, h), BackgroundColor3 = RAMKA_TLO,
		BackgroundTransparency = 0.06, BorderSizePixel = 0 }, parent)
	new("UICorner", { CornerRadius = UDim.new(0, 26) }, f)
	new("UIStroke", { Color = RAMKA_LINIA, Thickness = 4, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, f)
	return f
end

-- kółko z napisem (numer slotu) albo z ikoną (ptaszek)
local function kolko(parent: Instance, cx: number, cy: number, r: number, kolor: Color3, s: string?, px: number?, obraz: string?): Frame
	local k = new("Frame", { Name = "Badge", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(cx, cy),
		Size = UDim2.fromOffset(2 * r, 2 * r), BackgroundColor3 = kolor, BorderSizePixel = 0, ZIndex = 6 }, parent)
	new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, k)
	new("UIStroke", { Color = INK, Thickness = 3, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, k)
	if s then
		napis(k, s, { Position = UDim2.fromScale(0.1, 0.12), Size = UDim2.fromScale(0.8, 0.8), ZIndex = 7 }, px or 20, 2)
	elseif obraz then
		new("ImageLabel", { BackgroundTransparency = 1, Image = obraz, ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.66, 0.66), ZIndex = 7 }, k)
	end
	return k
end

-- heks: ramka o rozmiarze kafla, zakotwiczona w środku lica (cx, cy) — UIScale powiększa go wokół środka lica
local function heks(parent: Instance, kolor: string, cx: number, cy: number, w: number): (Frame, UIScale)
	local g = new("Frame", { Name = "Hex", AnchorPoint = Vector2.new(0.5, FACE_CY), Position = UDim2.fromOffset(cx, cy),
		Size = UDim2.fromOffset(w, w * PROP), BackgroundTransparency = 1 }, parent)
	local sc = new("UIScale", {}, g)
	new("ImageLabel", { Name = "Tile", BackgroundTransparency = 1, Image = HEKS[kolor] or HEKS.Bialy, Size = UDim2.fromScale(1, 1),
		ZIndex = 2 }, g)
	return g, sc
end

-- obraz na środku lica heksa (ikony mają środek rysunku w środku obrazu, więc to jest środek kafla)
local KOREKTA: { [string]: { number } } = {}
do
	local ok, K = pcall(function()
		return require(Shared:WaitForChild("KorektyIkonUmiejetnosci", 5))
	end)
	if ok and type(K) == "table" then
		for klucz, v in pairs(K) do
			if type(Icons[klucz]) == "string" then
				KOREKTA[Icons[klucz]] = v
			end
		end
	end
end
local function naSrodku(g: Frame, w: number, obraz: string, bok: number, z: number?): ImageLabel
	-- część ikon ma rysunek przesunięty w obrazku — KorektyIkonUmiejetnosci stawia główny rysunek na środku lica
	local k = KOREKTA[obraz]
	local dx, dy = if k then k[1] * w * bok else 0, if k then k[2] * w * bok else 0
	return new("ImageLabel", { Name = "Icon", BackgroundTransparency = 1, Image = obraz, ScaleType = Enum.ScaleType.Fit,
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(w / 2 + dx, w * PROP * FACE_CY + dy), Size = UDim2.fromOffset(w * bok, w * bok),
		ZIndex = z or 3 }, g)
end

local function poswiata(g: Frame, w: number, kolor: Color3, przezr: number): ImageLabel
	local h = w * PROP
	return new("ImageLabel", { Name = "Glow", BackgroundTransparency = 1, Image = Icons.HexGlow, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromOffset(w / 2, h / 2), Size = UDim2.fromOffset(w * 1.42, h * 1.42), ImageColor3 = kolor,
		ImageTransparency = przezr, ZIndex = 1 }, g)
end

local function potrzasnij(g: GuiObject)
	TS:Create(g, TweenInfo.new(0.05, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, 3, true), { Rotation = 7 }):Play()
end

local function wSrodku(o: GuiObject, p: Vector2): boolean
	local a, s = o.AbsolutePosition, o.AbsoluteSize
	return p.X >= a.X and p.X <= a.X + s.X and p.Y >= a.Y and p.Y <= a.Y + s.Y
end

-- procent do opisu: najwyżej jedno miejsce po kropce, bez „.0” (jak SkillTreeData.describe)
local function proc(v: number): string
	local s = string.format("%.1f", v)
	return if string.sub(s, -2) == ".0" then string.sub(s, 1, -3) else s
end

------------------------------------------------------------ liczby umiejętności (D-276)
-- mnożnik siły z poziomu drzewka: poziom 1 = 1, każdy wyżej +per% (SkillTreeData: per = 10; silnik walki tak samo)
local function sila(node: any, l: number): number
	if (node.max or 1) <= 1 or l <= 1 then
		return 1
	end
	return 1 + (node.per or 0) / 100 * (math.min(l, node.max) - 1)
end

local function rodzaj(node: any): string
	local d = SkilleDane[node.stat]
	if d and type(d.rodzaj) == "string" then
		return d.rodzaj
	end
	return if (node.max or 1) > 1 then "ACTIVE" else "PASSIVE"
end

-- EFFECT: linie z danych walki (SkilleDane) przeliczone na poziom; bez danych — opis węzła z drzewka
local function efekt(node: any, l: number): { string }
	local d = SkilleDane[node.stat]
	if not d or type(d.opis) ~= "table" then
		local czesci = string.split(Data.describe(node, math.max(l, 1)), "  ·  ")
		return { czesci[1] or "" }
	end
	local f = sila(node, l)
	local pasywka = d.rodzaj == "PASSIVE"
	local out = {}
	for i, linia in ipairs(d.opis) do
		if i > 3 then
			break
		end
		local s = linia
		if f ~= 1 and (pasywka or string.sub(s, 1, 7) == "Damage:") then
			s = (string.gsub(s, "(%d+%.?%d*)%%", function(v)
				return proc((tonumber(v) or 0) * f) .. "%"
			end))
		end
		table.insert(out, s)
	end
	return out
end

------------------------------------------------------------ zakładka
local Z = {}

function Z.nowa(opcje: { rodzic: Instance, pozycja: UDim2, doDrzewa: (string) -> (), zmiana: (() -> ())? }): any
	local self: any = {}
	local root = new("Frame", { Name = "SkillsTab", Position = opcje.pozycja, Size = UDim2.fromOffset(POLE_W, POLE_H),
		BackgroundTransparency = 1, Visible = false, ZIndex = 3 }, opcje.rodzic)
	self.ramka = root

	-- stan (liczony jak w SkillSloty.server)
	local poziomy: { [string]: number } = {}
	local klasa: any = nil
	local slotow = 0
	local wszystkie: { string } = {} -- umiejętności klasy w kolejności drzewka
	local kolejnosc: { string } = {} -- kolejność w siatce: założone, kupione, niekupione
	local wybraneSerwer = { "", "", "" } -- atrybut SkillLoadout / odpowiedź serwera
	local wybrane = { "", "", "" } -- po porządku: tylko otwarte sloty i posiadane umiejętności
	local wybrany: string? = nil -- umiejętność pokazana na karcie
	local trybZamiany = false
	local popSlot: number? = nil
	local komunikatTekst: string?, komunikatKolor: Color3, komunikatId = nil, CZERWONY, 0
	local drag: any = nil
	local ostatniDrop = 0

	local function poziom(id: string): number
		local l = poziomy[id]
		return if type(l) == "number" then l else 0
	end
	local function zalozony(id: string?): number?
		if not id or id == "" then
			return nil
		end
		return table.find(wybrane, id)
	end
	local function mozeWejsc(): boolean
		return wybrany ~= nil and poziom(wybrany) >= 1 and zalozony(wybrany) == nil
	end

	local function wczytajWybor()
		local ok, t = pcall(HttpService.JSONDecode, HttpService, player:GetAttribute("SkillLoadout") or "[]")
		for i = 1, SLOTOW do
			wybraneSerwer[i] = if ok and type(t) == "table" and type(t[i]) == "string" then t[i] else ""
		end
	end

	local function przelicz()
		local ok, t = pcall(HttpService.JSONDecode, HttpService, player:GetAttribute("SkillTree") or "{}")
		poziomy = if ok and type(t) == "table" then t else {}
		klasa = player:GetAttribute("Class")
		local suma = 0
		wszystkie = {}
		local miejsce = {}
		for _, id in ipairs(Data.Order.Player or {}) do
			local n = Data.Nodes[id]
			if n and n.branch == "Skills" then
				if n.stat == "SkillSlots" then
					suma += poziom(id) * (n.per or 1)
				elseif not n.hidden and Data.forClass(n, klasa) then
					table.insert(wszystkie, id)
					miejsce[id] = #wszystkie
				end
			end
		end
		slotow = math.clamp(suma, 0, SLOTOW)
		for i = 1, SLOTOW do
			local id = wybraneSerwer[i]
			wybrane[i] = if id ~= "" and i <= slotow and miejsce[id] and poziom(id) >= 1 then id else ""
		end
		kolejnosc = table.clone(wszystkie)
		local function ranga(id: string): number
			local s = table.find(wybrane, id)
			if s then
				return s
			end
			return if poziom(id) >= 1 then 10 else 20
		end
		table.sort(kolejnosc, function(a, b)
			local ra, rb = ranga(a), ranga(b)
			if ra ~= rb then
				return ra < rb
			end
			return miejsce[a] < miejsce[b]
		end)
		if not (wybrany and miejsce[wybrany]) then
			wybrany = kolejnosc[1]
		end
		if trybZamiany and not mozeWejsc() then
			trybZamiany = false
		end
	end

	function self.wykrzyknik(): boolean
		przelicz()
		local wolny = false
		for i = 1, slotow do
			wolny = wolny or wybrane[i] == ""
		end
		if not wolny then
			return false
		end
		for _, id in ipairs(wszystkie) do
			if poziom(id) >= 1 and not zalozony(id) then
				return true
			end
		end
		return false
	end

	------------------------------------------------ części stałe
	-- BATTLE SLOTS
	local boxSloty = ramka(root, M, GORA, LEWA_W, SLOTY_H, "Slots")
	local wierszSlotow = new("Frame", { Name = "TitleRow", BackgroundTransparency = 1, Position = UDim2.fromOffset(M, 12),
		Size = UDim2.fromOffset(BITWA_X - M - 16, 36) }, boxSloty)
	new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center,
		Padding = UDim.new(0, 16), SortOrder = Enum.SortOrder.LayoutOrder }, wierszSlotow)
	napis(wierszSlotow, "BATTLE SLOTS", { Size = UDim2.fromOffset(0, 36), AutomaticSize = Enum.AutomaticSize.X, TextScaled = false,
		LayoutOrder = 1 }, 30)
	local licznikSlotow = tresc(wierszSlotow, "", { Size = UDim2.fromOffset(0, 30), AutomaticSize = Enum.AutomaticSize.X,
		TextScaled = false, TextColor3 = SZARY_TXT, LayoutOrder = 2 }, 22)
	local napisZamiany = napis(wierszSlotow, "TAP A SLOT TO REPLACE", { Size = UDim2.fromOffset(0, 30), AutomaticSize = Enum.AutomaticSize.X,
		TextScaled = false, TextColor3 = ZLOTY, LayoutOrder = 3, Visible = false }, 22)
	local warstwaSlotow = new("Frame", { Name = "SlotLayer", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 2 }, boxSloty)

	napis(boxSloty, "IN BATTLE", { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromOffset(BITWA_X, 30), Size = UDim2.fromOffset(BITWA_W, 36),
		TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = ZLOTY }, 28)
	local wierszeBitwy = {}
	for i, s in ipairs({ "Active: cast when mana is full", "Passive: works the whole fight", "" }) do
		local w = new(if i == 3 then "TextButton" else "Frame", { Name = "Rule" .. i, Position = UDim2.fromOffset(BITWA_X, 60 + (i - 1) * 58),
			Size = UDim2.fromOffset(BITWA_W, 46), BackgroundColor3 = BIALY, BorderSizePixel = 0, ZIndex = 2 }, boxSloty)
		if i == 3 then
			w.Text = ""
			w.AutoButtonColor = false
		end
		new("UICorner", { CornerRadius = UDim.new(0, 20) }, w)
		new("UIStroke", { Color = WIERSZ_LINIA, Thickness = 3, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, w)
		local t = tresc(w, s, { Position = UDim2.fromOffset(20, 8), Size = UDim2.fromOffset(BITWA_W - 40, 30),
			TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 3 }, 21)
		wierszeBitwy[i] = { f = w, t = t }
	end

	-- siatka umiejętności klasy
	local boxSiatka = ramka(root, M, SIATKA_Y, LEWA_W, SIATKA_H, "Skills")
	local wierszSiatki = new("Frame", { Name = "TitleRow", BackgroundTransparency = 1, Position = UDim2.fromOffset(M, 12),
		Size = UDim2.fromOffset(LEWA_W - 2 * M, 36) }, boxSiatka)
	new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center,
		Padding = UDim.new(0, 16), SortOrder = Enum.SortOrder.LayoutOrder }, wierszSiatki)
	local tytulSiatki = napis(wierszSiatki, "SKILLS", { Size = UDim2.fromOffset(0, 36), AutomaticSize = Enum.AutomaticSize.X,
		TextScaled = false, LayoutOrder = 1 }, 30)
	local licznikSiatki = tresc(wierszSiatki, "", { Size = UDim2.fromOffset(0, 30), AutomaticSize = Enum.AutomaticSize.X,
		TextScaled = false, TextColor3 = SZARY_TXT, LayoutOrder = 2 }, 22)
	local warstwaSiatki = new("Frame", { Name = "GridLayer", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 2 }, boxSiatka)
	-- dół ramki siatki: podpowiedź po lewej, UNEQUIP ALL po prawej (oba M od krawędzi)
	local DOL_H = 48
	local dolY = SIATKA_H - M - DOL_H
	tresc(boxSiatka, if UIS.TouchEnabled and not UIS.MouseEnabled then "TAP A SKILL, THEN EQUIP  ·  OR DRAG IT ONTO A SLOT"
		else "CLICK A SKILL, THEN EQUIP  ·  OR DRAG IT ONTO A SLOT", { Position = UDim2.fromOffset(M + 4, dolY + 9),
		Size = UDim2.fromOffset(LEWA_W - 2 * M - 240 - 24, 30), TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = PODPOWIEDZ, ZIndex = 3 }, 22)
	local zdejmijWszystko = Male.pigulka(boxSiatka, "Niebieska", { Name = "UnequipAll", Position = UDim2.fromOffset(LEWA_W - M - 230, dolY),
		Size = UDim2.fromOffset(230, DOL_H), ZIndex = 3 }, "ImageButton")
	napis(zdejmijWszystko, "UNEQUIP ALL", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.46),
		Size = UDim2.new(1, -36, 0, 30), ZIndex = 4 }, 26)
	local zdejmijSc = new("UIScale", {}, zdejmijWszystko)

	-- karta wybranej umiejętności
	local karta = new("ImageLabel", { Name = "Card", BackgroundTransparency = 1, Image = KK.Rama, ScaleType = Enum.ScaleType.Slice,
		SliceCenter = Rect.new(64, KK.SliceGora, KK.Obraz[1] - 64, KK.Obraz[2] - KK.SliceDol), SliceScale = KFR,
		Position = UDim2.fromOffset(KARTA_X, GORA), Size = UDim2.fromOffset(KARTA_W, KARTA_H), ZIndex = 2 }, root)
	local naglowek = new("ImageLabel", { Name = "Header", BackgroundTransparency = 1, Image = KK.Naglowek, ImageColor3 = FIOLET,
		Position = UDim2.fromOffset(K_NX, K_NY), Size = UDim2.fromOffset(KARTA_W - 2 * K_NX, KK.NaglowekRect[4] * KF),
		ScaleType = Enum.ScaleType.Slice, SliceCenter = Rect.new(28, 28, KK.NaglowekRect[3] - 28, KK.NaglowekRect[4] - 12),
		SliceScale = KFR, ZIndex = 2 }, karta)
	new("Frame", { Name = "HeaderLine", BorderSizePixel = 0, BackgroundColor3 = Color3.fromRGB(84, 136, 156), ZIndex = 1,
		Position = UDim2.fromOffset(K_NX + 3 * KFR, K_NDOL - 3 * KF), Size = UDim2.new(1, -2 * (K_NX + 3 * KFR), 0, math.max(2, 6 * KF)) }, karta)
	local NY, NH = K_NY + (KK.Fiolet[1] - KK.NaglowekRect[2]) * KF, (KK.Fiolet[2] - KK.Fiolet[1]) * KF
	local kNazwa = napis(karta, "", { Position = UDim2.fromOffset(KM, NY + NH * 0.12), Size = UDim2.fromOffset(KARTA_W - 2 * KM, NH * 0.46),
		ZIndex = 3 }, 40, 3)
	local kRodzaj = tresc(karta, "", { Position = UDim2.fromOffset(KM, NY + NH * 0.62), Size = UDim2.fromOffset(KARTA_W - 2 * KM, NH * 0.22),
		TextColor3 = Color3.fromRGB(240, 228, 255), ZIndex = 3 }, 21)
	local kTresc = new("Frame", { Name = "Body", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 3 }, karta)
	local kStan = napis(karta, "", { Position = UDim2.fromOffset(KM, K_STAN_Y), Size = UDim2.fromOffset(KARTA_W - 2 * KM, 30), ZIndex = 4 }, 22, 2)

	-- duch przeciąganej umiejętności (nad wszystkim w zakładce)
	local warstwaDucha = new("Frame", { Name = "DragLayer", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 20 }, root)

	------------------------------------------------ serwer (SkillSloty, bez zmian)
	local zdalne: RemoteFunction? = nil
	task.spawn(function()
		local f = RS:WaitForChild("SkillSloty", 60)
		if f and f:IsA("RemoteFunction") then
			zdalne = f
		end
	end)
	local zajety, ostatnieWolanie = false, 0
	local rysuj: () -> ()
	local komunikat: (string, Color3?) -> ()

	local function wolaj(polecenie: string, a: any?, b: any?): any
		if not zdalne then
			komunikat("Skills are still loading, try again", CZERWONY)
			return nil
		end
		while zajety do
			task.wait()
		end
		zajety = true
		local function raz(): (boolean, any)
			local czekaj = 0.22 - (os.clock() - ostatnieWolanie)
			if czekaj > 0 then
				task.wait(czekaj)
			end
			local ok, w = pcall(function()
				return (zdalne :: RemoteFunction):InvokeServer(polecenie, a, b)
			end)
			ostatnieWolanie = os.clock()
			return ok, w
		end
		local ok, w = raz()
		if ok and type(w) == "table" and w.tekst == "Slow down" then
			ok, w = raz() -- serwer przyjmuje jedno wywołanie na 0,2 s
		end
		zajety = false
		if ok and type(w) == "table" and w.ok then
			if type(w.wybrane) == "table" then
				for i = 1, SLOTOW do
					wybraneSerwer[i] = if type(w.wybrane[i]) == "string" then w.wybrane[i] else ""
				end
			end
			if type(w.tekst) == "string" and w.tekst ~= "" then
				komunikat(w.tekst, CZERWONY)
			end
		else
			komunikat("Could not reach the server, try again", CZERWONY)
		end
		przelicz()
		rysuj()
		if opcje.zmiana then
			opcje.zmiana()
		end
		return w
	end

	local function zaloz(slot: number, id: string)
		popSlot = slot
		trybZamiany = false
		task.spawn(wolaj, "wybierz", slot, id)
	end

	local function zdejmij(slot: number)
		popSlot = slot
		task.spawn(wolaj, "wybierz", slot, "")
	end

	------------------------------------------------ rysowanie
	local slotRamki: { [number]: Frame } = {}
	local slotTrafienia: { [number]: GuiObject } = {}
	local kafleTrafienia: { [string]: GuiObject } = {}

	local function klikZablokowany(): boolean
		return (drag ~= nil and drag.duch ~= nil) or os.clock() - ostatniDrop < 0.25
	end

	local function podepnijNajechanie(hit: GuiButton, sc: UIScale, ile: number)
		hit.MouseEnter:Connect(function()
			TS:Create(sc, QUICK, { Scale = ile }):Play()
		end)
		hit.MouseLeave:Connect(function()
			TS:Create(sc, QUICK, { Scale = 1 }):Play()
		end)
	end

	local klikSlot: (number) -> ()
	local klikKafel: (string) -> ()

	local function rysujSloty()
		warstwaSlotow:ClearAllChildren()
		slotRamki, slotTrafienia = {}, {}
		licznikSlotow.Text = slotow .. " / " .. SLOTOW .. " open"
		napisZamiany.Visible = trybZamiany
		local w = SLOT_W
		local h = w * PROP
		local cy = SLOT_TOP + h * FACE_CY
		for i = 1, SLOTOW do
			local cx = SLOT_X[i]
			local otwarty = i <= slotow
			local id = if otwarty then wybrane[i] else ""
			local node = if id ~= "" then Data.Nodes[id] else nil
			local g, sc = heks(warstwaSlotow, if not otwarty then "Szary" elseif node then "Fioletowy" else "Bialy", cx, cy, w)
			g.Name = "Slot" .. i
			slotRamki[i] = g
			local fc = h * FACE_CY
			local nazwa, kolorNazwy = "", BIALY
			if trybZamiany and otwarty then
				local p = poswiata(g, w, ZLOTY, 0.15)
				TS:Create(p, MIG, { ImageTransparency = 0.75 }):Play()
				TS:Create(sc, MIG, { Scale = 1.05 }):Play()
			elseif otwarty and not node and mozeWejsc() then
				poswiata(g, w, ZIELONA_POSWIATA, 0.1)
			end
			if node then
				naSrodku(g, w, Icons[node.icon] or "", 0.5)
				if node.max > 1 then
					napis(g, "LV " .. poziom(id), { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(w / 2 + w * 0.36, fc - w * 0.37),
						Size = UDim2.fromOffset(64, 24), TextColor3 = LV_KOLOR, ZIndex = 5 }, 21)
				end
				nazwa = node.name
			elseif otwarty then
				local plus = naSrodku(g, w, IK.Plus, 0.3)
				plus.ImageTransparency = 0.15
				nazwa, kolorNazwy = "EMPTY", Color3.fromRGB(150, 186, 216)
			else
				-- D-279: zamknięty slot otwiera drzewko, nie Diamenty — kłódka na środku i SKILL TREE pod heksem
				naSrodku(g, w, IK.Klodka, 0.36)
				nazwa, kolorNazwy = "SKILL TREE", ZLOTY
			end
			kolko(g, w / 2 - w * 0.39, fc - w * 0.38, 20, GRANAT_KOLKO, RZYM[i], if i == 3 then 17 else 20)
			napis(warstwaSlotow, nazwa, { Name = "SlotName" .. i, AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromOffset(cx, SLOT_TOP + h + 5),
				Size = UDim2.fromOffset(SLOT_X[2] - SLOT_X[1] - 8, 24), TextColor3 = kolorNazwy, ZIndex = 3 }, 21)
			local hit = new("TextButton", { Name = "Hit", Text = "", BackgroundTransparency = 1, AutoButtonColor = false,
				AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(w / 2, fc), Size = UDim2.fromOffset(w * 0.84, h * 0.84),
				ZIndex = 9 }, g)
			slotTrafienia[i] = hit
			if not (trybZamiany and otwarty) then
				podepnijNajechanie(hit, sc, 1.06)
			end
			hit.Activated:Connect(function()
				klikSlot(i)
			end)
			if popSlot == i then
				sc.Scale = 1.25
				TS:Create(sc, POP, { Scale = 1 }):Play()
			end
		end
		popSlot = nil
		-- trzeci wiersz IN BATTLE: następny slot do otwarcia w drzewku (kliknięcie = skok do heksa)
		local w3 = wierszeBitwy[3]
		if slotow >= SLOTOW then
			w3.t.Text = "All 3 slots are open"
			w3.t.TextColor3 = CIEMNY
		elseif slotow == 0 then
			w3.t.Text = "Unlock SKILL SLOT I in the PLAYER tree  ›"
			w3.t.TextColor3 = FIOLET
		else
			w3.t.Text = "Next: SKILL SLOT " .. RZYM[slotow + 1] .. " in the PLAYER tree  ›"
			w3.t.TextColor3 = FIOLET
		end
	end

	local function rysujSiatke()
		warstwaSiatki:ClearAllChildren()
		kafleTrafienia = {}
		local mam = 0
		for _, id in ipairs(wszystkie) do
			if poziom(id) >= 1 then
				mam += 1
			end
		end
		tytulSiatki.Text = if KLASA_NAZWA[klasa] then KLASA_NAZWA[klasa] .. " SKILLS" else "SKILLS"
		licznikSiatki.Text = mam .. " / " .. #wszystkie .. " unlocked"
		if #kolejnosc == 0 then
			tresc(warstwaSiatki, "Pick a class to see its skills", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(LEWA_W / 2, 200),
				Size = UDim2.fromOffset(600, 30), TextColor3 = SZARY_TXT }, 24)
		end
		local w = KAF_W
		local h = w * PROP
		local fc = h * FACE_CY
		for n, id in ipairs(kolejnosc) do
			local node = Data.Nodes[id]
			local c, r = (n - 1) % KOLUMN, (n - 1) // KOLUMN
			local cx = M + KOL_W * (c + 0.5)
			local top = KAF_TOP + r * KAF_WIERSZ
			local l = poziom(id)
			local kupiony = l >= 1
			local slot = zalozony(id)
			local g, sc = heks(warstwaSiatki, if not kupiony then "Szary" elseif slot then "Fioletowy" else "Bialy", cx, top + fc, w)
			g.Name = id
			if id == wybrany then
				poswiata(g, w, ZLOTY, 0.05)
			end
			local ik = naSrodku(g, w, Icons[node.icon] or "", 0.5)
			if not kupiony then
				-- rekomendacja (a) z pytania 227: niekupiona szara, przygaszona, z kłódką
				ik.ImageTransparency = 0.45
				ik.ImageColor3 = Color3.fromRGB(205, 205, 210)
				new("ImageLabel", { Name = "Lock", BackgroundTransparency = 1, Image = IK.Klodka, ScaleType = Enum.ScaleType.Fit,
					AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(w / 2 + w * 0.25, fc + w * 0.19),
					Size = UDim2.fromOffset(w * 0.26, w * 0.26), ZIndex = 4 }, g)
			end
			if slot then
				kolko(g, w / 2 - w * 0.34, fc - w * 0.31, 17, ZIELONY, nil, nil, IK.Ptaszek)
				kolko(g, w / 2 + w * 0.35, fc - w * 0.33, 15, GRANAT_KOLKO, RZYM[slot], 15)
			end
			napis(warstwaSiatki, node.name, { Name = "Name", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromOffset(cx, top + h + 4),
				Size = UDim2.fromOffset(KOL_W - 14, 22), TextColor3 = if kupiony then BIALY else Color3.fromRGB(200, 208, 220), ZIndex = 3 }, 20)
			local rz = rodzaj(node)
			local podpis, kolorPodpisu
			if not kupiony then
				podpis, kolorPodpisu = "IN TREE", SZARY_TXT
			elseif node.max > 1 then
				podpis = rz .. " · LV " .. l .. "/" .. node.max
				kolorPodpisu = if rz == "PASSIVE" then FIOLET else NIEB
			else
				podpis = rz
				kolorPodpisu = if rz == "PASSIVE" then FIOLET else NIEB
			end
			tresc(warstwaSiatki, podpis, { Name = "Sub", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromOffset(cx, top + h + 27),
				Size = UDim2.fromOffset(KOL_W - 14, 18), TextColor3 = kolorPodpisu, ZIndex = 3 }, 17)
			local hit = new("TextButton", { Name = "Hit", Text = "", BackgroundTransparency = 1, AutoButtonColor = false,
				AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(w / 2, fc), Size = UDim2.fromOffset(w * 0.84, h * 0.84),
				ZIndex = 9 }, g)
			kafleTrafienia[id] = hit
			podepnijNajechanie(hit, sc, 1.06)
			hit.Activated:Connect(function()
				klikKafel(id)
			end)
		end
		local cos = false
		for i = 1, SLOTOW do
			cos = cos or wybrane[i] ~= ""
		end
		Male.ustawKolor(zdejmijWszystko, if cos then "Niebieska" else "Szara")
	end

	-- wiersz karty: etykieta, linie, opcjonalnie cena w Diamentach po prawej; zwraca y następnego wiersza
	local function wiersz(y: number, etykieta: string, linie: { string }, ikona: string?, cena: number?): number
		local n = math.max(1, #linie)
		local h = 26 + 22 * n + 8
		local szer = KARTA_W - 2 * KM
		local f = new("Frame", { Name = etykieta, Position = UDim2.fromOffset(KM, y), Size = UDim2.fromOffset(szer, h), BackgroundColor3 = BIALY,
			BorderSizePixel = 0, ZIndex = 3 }, kTresc)
		new("UICorner", { CornerRadius = UDim.new(0, 16) }, f)
		new("UIStroke", { Color = RAMKA_LINIA, Thickness = 3, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, f)
		tresc(f, etykieta, { Position = UDim2.fromOffset(16, 6), Size = UDim2.fromOffset(szer - 32, 17), TextXAlignment = Enum.TextXAlignment.Left,
			TextColor3 = SZARY_TXT, ZIndex = 4 }, 15)
		local prawo = if cena then 96 elseif ikona then 50 else 0
		for j, s in ipairs(linie) do
			tresc(f, s, { Position = UDim2.fromOffset(16, 26 + 22 * (j - 1)), Size = UDim2.fromOffset(szer - 32 - prawo, 22),
				TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = if j == 1 then CIEMNY else SZARY_TXT, ZIndex = 4 }, if j == 1 then 19 else 17)
		end
		if cena then
			local stac = (tonumber(player:GetAttribute("Gems")) or 0) >= cena
			new("ImageLabel", { BackgroundTransparency = 1, Image = Icons.Gem, ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0, 0.5),
				Position = UDim2.fromOffset(szer - 16 - 86, h / 2), Size = UDim2.fromOffset(30, 28), ZIndex = 4 }, f)
			napis(f, Liczby.skrot(cena), { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.fromOffset(szer - 14, h / 2),
				Size = UDim2.fromOffset(52, 26), TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = if stac then BIALY else NO_MONEY,
				ZIndex = 4 }, 24, 2.5)
		elseif ikona then
			new("ImageLabel", { BackgroundTransparency = 1, Image = ikona, ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(1, 0.5),
				Position = UDim2.fromOffset(szer - 14, h / 2), Size = UDim2.fromOffset(38, 38), ZIndex = 4 }, f)
		end
		return y + h + 8
	end

	-- przycisk karty: pigułka Candy z napisem, równa szerokość, oba KM od krawędzi karty
	local function przycisk(nr: number, tekst: string, kolor: string, akcja: () -> ()): any
		local szer = (KARTA_W - 2 * KM - 14) / 2
		local b = Male.pigulka(kTresc, kolor, { Name = "Button" .. nr, Position = UDim2.fromOffset(KM + (nr - 1) * (szer + 14), K_PRZYCISK_Y),
			Size = UDim2.fromOffset(szer, K_PRZYCISK_H), ZIndex = 4 }, "ImageButton")
		napis(b, tekst, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.46), Size = UDim2.new(1, -40, 0, 34),
			ZIndex = 5 }, 30)
		local sc = new("UIScale", {}, b)
		podepnijNajechanie(b, sc, 1.05)
		b.Activated:Connect(function()
			if klikZablokowany() then
				return
			end
			akcja()
		end)
		return b
	end

	local function odswiezStan()
		local id = wybrany
		if komunikatTekst then
			kStan.Text, kStan.TextColor3 = komunikatTekst, komunikatKolor
		elseif trybZamiany then
			kStan.Text, kStan.TextColor3 = "TAP A SLOT ABOVE TO REPLACE", ZLOTY
		elseif not id then
			kStan.Text = ""
		elseif zalozony(id) then
			kStan.Text, kStan.TextColor3 = "EQUIPPED IN SLOT " .. RZYM[zalozony(id) :: number], Color3.fromRGB(120, 230, 120)
		elseif poziom(id) < 1 then
			kStan.Text, kStan.TextColor3 = "UNLOCK IT IN THE PLAYER TREE", Color3.fromRGB(200, 208, 220)
		elseif slotow == 0 then
			kStan.Text, kStan.TextColor3 = "UNLOCK A SKILL SLOT FIRST", Color3.fromRGB(200, 208, 220)
		else
			kStan.Text, kStan.TextColor3 = "NOT IN A SLOT", Color3.fromRGB(200, 208, 220)
		end
	end

	komunikat = function(s: string, kolor: Color3?)
		komunikatId += 1
		local moj = komunikatId
		komunikatTekst, komunikatKolor = s, kolor or CZERWONY
		odswiezStan()
		task.delay(2.6, function()
			if moj == komunikatId then
				komunikatTekst = nil
				odswiezStan()
			end
		end)
	end

	local function zalozWybrany()
		local id = wybrany
		if not id then
			return
		end
		if poziom(id) < 1 then
			komunikat("Unlock it in the PLAYER tree first")
			return
		end
		if slotow == 0 then
			komunikat("Unlock SKILL SLOT I in the tree first")
			if slotRamki[1] then
				potrzasnij(slotRamki[1])
			end
			return
		end
		for i = 1, slotow do
			if wybrane[i] == "" then
				zaloz(i, id)
				return
			end
		end
		trybZamiany = true -- wszystkie otwarte sloty zajęte: gracz wskazuje, który podmienić
		rysuj()
	end

	local function rysujKarte()
		kTresc:ClearAllChildren()
		local id = wybrany
		local node = id and Data.Nodes[id]
		if not node then
			kNazwa.Text = "SKILLS"
			kRodzaj.Text = ""
			naglowek.ImageColor3 = FIOLET
			tresc(kTresc, "Tap a skill to see it here", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(KARTA_W / 2, 320),
				Size = UDim2.fromOffset(KARTA_W - 2 * KM, 28), TextColor3 = SZARY_TXT, ZIndex = 3 }, 21)
			odswiezStan()
			return
		end
		local l = poziom(id :: string)
		local kupiony = l >= 1
		local slot = zalozony(id)
		local rz = rodzaj(node)
		local d = SkilleDane[node.stat]
		kNazwa.Text = node.name
		kRodzaj.Text = rz .. "  ·  " .. (KLASA_NAZWA[node.klasa or klasa] or "SKILL")
		naglowek.ImageColor3 = if kupiony then FIOLET else SZARY_NAGLOWEK
		-- ikona: ten sam heks co w siatce, ikona na środku lica
		local w = K_HEKS_W
		local h = w * PROP
		local cy = K_GORA + 10 + h * FACE_CY
		local g = heks(kTresc, if not kupiony then "Szary" elseif slot then "Fioletowy" else "Bialy", KARTA_W / 2, cy, w)
		g.ZIndex = 3
		local ik = naSrodku(g, w, Icons[node.icon] or "", 0.5)
		if not kupiony then
			ik.ImageTransparency = 0.45
			naSrodku(g, w, IK.Klodka, 0.3, 4).Position = UDim2.fromOffset(w / 2 + w * 0.25, h * FACE_CY + w * 0.19)
		end
		if node.max > 1 then
			napis(kTresc, "LV " .. l .. "/" .. node.max, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromOffset(KARTA_W / 2 + w / 2 + 6, K_GORA + 26),
				Size = UDim2.fromOffset(100, 28), TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = LV_KOLOR, ZIndex = 4 }, 26)
		end
		-- wiersze z liczbami (D-276: każdy poziom ponad 1 = +per% siły)
		local y = K_WIERSZE_Y
		local premia = node.per * math.max(0, l - 1)
		local poziomTekst
		if not kupiony then
			poziomTekst = "LOCKED  ·  find it in the PLAYER tree"
		elseif node.max > 1 then
			poziomTekst = l .. " / " .. node.max .. "  ·  " .. (if l <= 1 then "base power" else "skill power +" .. premia .. "%")
		else
			poziomTekst = "UNLOCKED"
		end
		y = wiersz(y, "LEVEL", { poziomTekst })
		local mana = if d and type(d.mana) == "number" then d.mana else 0
		if mana > 0 then
			y = wiersz(y, "MANA", { Liczby.skrot(mana) .. " to cast" }, Icons.HexMana)
		else
			y = wiersz(y, "MANA", { "No mana  ·  works the whole fight" })
		end
		y = wiersz(y, "EFFECT", efekt(node, math.max(l, 1)))
		if not kupiony then
			y = wiersz(y, "UNLOCK", { "in the PLAYER tree" }, nil, Data.cost(node, 1))
		elseif l < node.max then
			y = wiersz(y, "NEXT LEVEL", { "skill power +" .. (node.per * l) .. "%" }, nil, Data.cost(node, l + 1))
		else
			y = wiersz(y, "NEXT LEVEL", { "MAX LEVEL" })
		end
		-- przyciski: UPGRADE / UNLOCK (skok do heksa w PLAYER) i EQUIP / UNEQUIP
		if not kupiony then
			przycisk(1, "UNLOCK", "Niebieska", function()
				opcje.doDrzewa(id :: string)
			end)
		elseif l < node.max then
			przycisk(1, "UPGRADE", "Niebieska", function()
				opcje.doDrzewa(id :: string)
			end)
		else
			przycisk(1, "MAX", "Szara", function()
				komunikat("This skill is at max level", Color3.fromRGB(200, 208, 220))
			end)
		end
		if slot then
			przycisk(2, "UNEQUIP", "Czerwona", function()
				zdejmij(slot :: number)
			end)
		else
			przycisk(2, "EQUIP", if kupiony and slotow > 0 then "Zielona" else "Szara", zalozWybrany)
		end
		odswiezStan()
	end

	rysuj = function()
		if not root.Visible then
			return
		end
		rysujSloty()
		rysujSiatke()
		rysujKarte()
	end

	------------------------------------------------ kliknięcia
	klikKafel = function(id: string)
		if klikZablokowany() then
			return
		end
		trybZamiany = false
		wybrany = id
		rysuj()
	end

	klikSlot = function(i: number)
		if klikZablokowany() then
			return
		end
		if i > slotow then
			trybZamiany = false
			opcje.doDrzewa(SLOT_WEZEL[i]) -- zamknięty slot: do heksa SKILL SLOT w zakładce PLAYER
			return
		end
		local id = wybrane[i]
		if trybZamiany then
			if wybrany and poziom(wybrany) >= 1 then
				zaloz(i, wybrany)
			end
			return
		end
		if id == "" then
			if mozeWejsc() then
				zaloz(i, wybrany :: string)
			else
				komunikat("Pick a skill below, then EQUIP", Color3.fromRGB(200, 208, 220))
				if slotRamki[i] then
					potrzasnij(slotRamki[i])
				end
			end
		else
			wybrany = id
			rysuj()
		end
	end

	wierszeBitwy[3].f.Activated:Connect(function()
		if klikZablokowany() or slotow >= SLOTOW then
			return
		end
		opcje.doDrzewa(SLOT_WEZEL[slotow + 1])
	end)

	podepnijNajechanie(zdejmijWszystko, zdejmijSc, 1.05)
	zdejmijWszystko.Activated:Connect(function()
		if klikZablokowany() then
			return
		end
		trybZamiany = false
		local lista = {}
		for i = 1, SLOTOW do
			if wybrane[i] ~= "" then
				table.insert(lista, i)
			end
		end
		if #lista == 0 then
			komunikat("No skills equipped", Color3.fromRGB(200, 208, 220))
			return
		end
		task.spawn(function()
			for _, i in ipairs(lista) do
				wolaj("wybierz", i, "") -- po kolei: serwer przyjmuje jedno wywołanie na 0,2 s
			end
		end)
	end)

	------------------------------------------------ przeciąganie (z siatki na slot, ze slotu na slot, ze slotu poza sloty)
	local function aktywna(): boolean
		local sg = root:FindFirstAncestorWhichIsA("ScreenGui")
		return root.Visible and sg ~= nil and sg.Enabled
	end

	local function slotPod(p: Vector2): number?
		for i = 1, SLOTOW do
			local hit = slotTrafienia[i]
			if hit and hit.Parent and wSrodku(hit, p) then
				return i
			end
		end
		return nil
	end

	local function wPolu(p: Vector2): Vector2
		local s = root.AbsoluteSize.X / POLE_W
		if s <= 0 then
			s = 1
		end
		return (p - root.AbsolutePosition) / s
	end

	local function zgasDucha()
		if drag and drag.duch then
			drag.duch:Destroy()
		end
		drag = nil
	end

	UIS.InputBegan:Connect(function(input)
		local t = input.UserInputType
		if drag or not aktywna() or (t ~= Enum.UserInputType.MouseButton1 and t ~= Enum.UserInputType.Touch) then
			return
		end
		local p = Vector2.new(input.Position.X, input.Position.Y)
		local s = slotPod(p)
		if s then
			if s <= slotow and wybrane[s] ~= "" then
				drag = { id = wybrane[s], zSlotu = s, start = p }
			end
			return
		end
		for id, hit in pairs(kafleTrafienia) do
			if hit.Parent and wSrodku(hit, p) then
				if poziom(id) >= 1 then
					drag = { id = id, start = p }
				end
				return
			end
		end
	end)

	UIS.InputChanged:Connect(function(input)
		if not drag then
			return
		end
		local t = input.UserInputType
		if t ~= Enum.UserInputType.MouseMovement and t ~= Enum.UserInputType.Touch then
			return
		end
		local p = Vector2.new(input.Position.X, input.Position.Y)
		if not drag.duch and (p - drag.start).Magnitude >= 12 then
			local node = Data.Nodes[drag.id]
			drag.duch = new("ImageLabel", { Name = "DragGhost", BackgroundTransparency = 1, Image = node and Icons[node.icon] or "",
				ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(96, 96), Rotation = -8,
				ZIndex = 20 }, warstwaDucha)
			trybZamiany = false
			napisZamiany.Visible = false
		end
		if drag.duch then
			local q = wPolu(p)
			drag.duch.Position = UDim2.fromOffset(q.X, q.Y)
		end
	end)

	UIS.InputEnded:Connect(function(input)
		local t = input.UserInputType
		if not drag or (t ~= Enum.UserInputType.MouseButton1 and t ~= Enum.UserInputType.Touch) then
			return
		end
		local d = drag
		if not d.duch then
			drag = nil
			return
		end
		zgasDucha()
		ostatniDrop = os.clock()
		local cel = slotPod(Vector2.new(input.Position.X, input.Position.Y))
		if cel then
			if cel == d.zSlotu then
				return
			end
			if cel > slotow then
				komunikat("Unlock this slot in the PLAYER tree")
				if slotRamki[cel] then
					potrzasnij(slotRamki[cel])
				end
				return
			end
			wybrany = d.id
			zaloz(cel, d.id) -- ze slotu na slot serwer zamienia umiejętności miejscami
		elseif d.zSlotu then
			zdejmij(d.zSlotu) -- przeciągnięta poza sloty: zdejmujemy
		end
	end)

	------------------------------------------------ zmiany stanu gracza
	local function poZmianie()
		przelicz()
		rysuj()
		if opcje.zmiana then
			opcje.zmiana()
		end
	end
	player:GetAttributeChangedSignal("SkillLoadout"):Connect(function()
		wczytajWybor()
		poZmianie()
	end)
	player:GetAttributeChangedSignal("SkillTree"):Connect(poZmianie)
	player:GetAttributeChangedSignal("Class"):Connect(poZmianie)
	player:GetAttributeChangedSignal("Gems"):Connect(function()
		if root.Visible then
			rysujKarte() -- kolor ceny (stać / nie stać)
		end
	end)

	function self.pokaz(on: boolean)
		if not on then
			trybZamiany = false
			komunikatTekst = nil
			zgasDucha()
		end
		root.Visible = on
		if on then
			wczytajWybor()
			przelicz()
			rysuj()
		end
	end

	wczytajWybor()
	przelicz()
	return self
end

return Z
