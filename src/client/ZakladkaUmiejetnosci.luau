--[[
	ZakladkaUmiejetnosci — zakładka SKILLS w oknie drzewka umiejętności (D-279, Paweł 15.12.2026: makieta 46
	z poprawkami). Projekt: B&C/UI/Zakładka umiejętności w drzewku (propozycja).md. Buduje ją SkillTreeClient
	(osobna zakładka obok <KLASA> | HERO | PETS) i kładzie na polu mapy okna (Kit.Drzewko.Mapa, piksele projektu 1920 × 1080).

	- BATTLE SLOTS (u góry): trzy heksy slotów walki I–III. Zajęty: fioletowy, ikona, nazwa pod heksem, LV.
	  Pusty: biały z „+” (zielona poświata, gdy wybrana umiejętność może do niego wejść). Zamknięty: szary z kłódką
	  i napisem SKILL TREE (sloty otwiera drzewko, nie cena w Diamentach) — kliknięcie przenosi do heksa
	  SKILL SLOT w zakładce klasy. Obok IN BATTLE: dwie zasady i wiersz z następnym slotem do otwarcia.
	- Siatka: wszystkie umiejętności klasy gracza (atrybut Class) — najpierw założone (ptaszek, numer slotu), potem
	  kupione, na końcu niekupione: szare, przygaszone, z kłódką i podpisem IN TREE. Ikony dokładnie na środku lica
	  heksa (HEKS.LicoGora/LicoDol), nazwy pod heksem.
	- Karta wybranej umiejętności (po prawej, zawsze widoczna): nazwa, ACTIVE/PASSIVE · klasa, ikona z poziomem,
	  wiersze LEVEL / MANA / EFFECT / NEXT LEVEL (albo UNLOCK), linia stanu i dwa przyciski równej szerokości:
	  UPGRADE / UNLOCK (skok do heksa w zakładce klasy — tam działa przytrzymanie, D-256) i EQUIP / UNEQUIP.
	- Liczby (te same wzory co karta węzła drzewka i silnik walki): siła = 1 + per% × (poziom − 1), per = 10 z
	  SkillTreeData (D-276; silnik: premia_poziomu_umiejetnosci = 0,1). EFFECT = opis z Shared.SkilleDane (dane
	  walki) przeliczony przez siłę: u aktywnych obrażenia („Damage: …%”), u pasywek z poziomami (SHIELD BLOCK,
	  WAR CRY) wszystkie procenty. Ceny: SkillTreeData.cost, przez Liczby.skrot (D-252).
	- Zakładanie: dotknięcie umiejętności + EQUIP (pierwszy wolny otwarty slot; gdy wszystkie zajęte, sloty migają
	  z napisem „tap a slot to replace” i dotknięcie slotu podmienia); dotknięcie pustego slotu przy wybranej
	  umiejętności; przeciąganie z siatki na slot, ze slotu na slot (zamiana — robi ją serwer) i ze slotu poza
	  sloty (zdjęcie). UNEQUIP ALL zdejmuje wszystko.
	  Karol 2.01.2027 (uwaga z gry 1.01: „lepsze ekwipowanie skilli, też żeby można było przeciągnąć”): w trakcie
	  przeciągania otwarte sloty świecą na zielono, a slot pod palcem na złoto; dwuklik (dwa szybkie dotknięcia)
	  zakłada umiejętność, a założoną zdejmuje — tak samo jak przedmiot w ekwipunku.
	- Serwer bez zmian: ReplicatedStorage.SkillSloty (RemoteFunction) — "wybierz", slot, id | "" (serwer przyjmuje
	  jedno wywołanie na 0,2 s, dlatego kolejka). Stan liczony tu z atrybutów gracza SkillTree, Class i SkillLoadout
	  tym samym sposobem co serwer (sloty z węzłów SkillSlots, umiejętności z gałęzi Skills własnej klasy).

	- Telefon (Karol 18.12, zadanie: SKILLS na telefonie): gdy CandyOkno.telefon(), osobny układ — sloty na całą lewą
	  kolumnę bez IN BATTLE, umiejętności w pasie przewijanym w bok (przeciąganie na slot ruchem w górę), karta szersza
	  bez heksa ikony, napisy stałym rozmiarem ≥ 36 px projektu (≥ 11 px ekranu), przyciski i heksy ≥ 104 px projektu.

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
-- Karol 18.12 (zadanie: SKILLS na telefonie): osobny układ zakładki na małym ekranie (CandyOkno.telefon())
local CandyOkno = require(Shared:WaitForChild("CandyOkno")) :: any
local TextService = game:GetService("TextService")

local player = Players.LocalPlayer

------------------------------------------------------------ stałe
local HEKS = Kit.Drzewko.Heks
local KK = Kit.Karta
local IK = Kit.Ikona
local FACE_CY = (HEKS.LicoGora + HEKS.LicoDol) / 2 -- środek lica kafla (bez dolnej wargi) w ułamku wysokości obrazu
local PROP = HEKS.Obraz[2] / HEKS.Obraz[1]
local SLOTOW = 3
local RZYM = { "I", "II", "III" }
local DWUKLIK = 0.4 -- s: najdłuższa przerwa między kliknięciami (jak w EquipmentPanelClient)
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
local SUPER = Color3.fromRGB(206, 118, 8) -- Karol 22.12 (D-325): super-umiejętność, raz na walkę
local KOLOR_RODZAJU = { PASSIVE = FIOLET, ULTIMATE = SUPER }
local ZIELONY = Color3.fromRGB(58, 168, 72)
local ZIELONA_POSWIATA = Color3.fromRGB(120, 230, 120)
local ZIELEN_UPUSC = Color3.fromRGB(44, 190, 76) -- Karol 2.01: poświata slotu w trakcie przeciągania (widoczna na jasnym tle)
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
-- siatka umiejętności: 6 kolumn na całą szerokość ramki
local KOLUMN = 6 -- Karol 22.12 (D-325): klasa ma do 12 umiejętności, dwa wiersze po sześć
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

-- Karol 18.12 (zadanie: SKILLS na telefonie): układ na telefon. Okno jest tam zmniejszane ok. 0,32 (Galaxy A06), więc
-- napisy mają 36–52 px projektu (11–16 px ekranu), a heksy, sloty i przyciski ok. 104 px (≥ 32 px ekranu). Mniej
-- rzeczy naraz: bez kolumny IN BATTLE (te same informacje są na karcie i na slotach), umiejętności w jednym
-- przewijanym w bok pasie, karta szersza i bez heksa ikony, jej wiersze przewijane, gdy opis jest długi.
-- Napisy bez TextScaled: pod UIScale okna TextScaled liczy w pikselach ekranu i ścinał je do ok. 6–8 px.
local TEL_LEWA_W = 860
local TEL_SLOTY_H = 300
local TEL_SLOT_W = 144
local TEL_SLOT_TOP = 74 -- numery slotów pod wierszem tytułu
local TEL_SIATKA_Y = GORA + TEL_SLOTY_H + 12
local TEL_SIATKA_H = POLE_H - GORA - TEL_SIATKA_Y -- 439
local TEL_WIERSZ_H = 104 -- wiersz tytułu siatki = wysokość UNEQUIP ALL
local TEL_ZDEJMIJ_W = 300
local TEL_PAS_Y = 10 + TEL_WIERSZ_H + 4
local TEL_PAS_H = 272
local TEL_KAF_W = 136
local TEL_KROK = 186 -- odstęp heksów w pasie (4 z kawałkiem piątego widać naraz — znak, że pas się przewija)
local TEL_KAF_TOP = 10
local TEL_KARTA_X = M + TEL_LEWA_W + M
local TEL_KARTA_W = POLE_W - TEL_KARTA_X - M -- 679
local TEL_KF = 0.85
local TEL_KFR = TEL_KF * 0.62
local TEL_NX, TEL_NY = KK.NaglowekRect[1] * TEL_KFR, KK.NaglowekRect[2] * TEL_KFR
local TEL_NDOL = TEL_NY + KK.NaglowekRect[4] * TEL_KF
local TEL_GORA_K = TEL_NDOL + (KK.SliceGora - KK.NaglowekRect[2] - KK.NaglowekRect[4]) * TEL_KF
local TEL_NAZWA_Y = TEL_NY + (KK.Fiolet[1] - KK.NaglowekRect[2]) * TEL_KF
local TEL_PRZYCISK_H = 104
local TEL_PRZYCISK_Y = KARTA_H - KK.DolWnetrza * TEL_KFR - 16 - TEL_PRZYCISK_H
local TEL_STAN_H = 84
local TEL_STAN_Y = TEL_PRZYCISK_Y - 6 - TEL_STAN_H
local TEL_WIERSZE_Y = TEL_GORA_K + 4
local TEL_WIERSZE_H = TEL_STAN_Y - 4 - TEL_WIERSZE_Y
local PX_TEL = 38 -- zwykły napis na telefonie (ok. 12 px ekranu)
local PX_TEL_MIN = 36 -- najmniejszy (ok. 11,4 px ekranu)
local LG, FR = Enum.Font.LuckiestGuy, Enum.Font.FredokaOne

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
-- Karol 18.12 (zadanie: SKILLS na telefonie): napis o stałym rozmiarze (bez TextScaled) — największy od px w dół
-- do min, przy którym tekst mieści się w polu (szer: szerokość pola, gdy Size nie jest w pikselach)
local function dopasujTel(t: TextLabel, px: number, min: number, czcionka: Enum.Font, szer: number?)
	t.TextScaled = false
	local w = (szer or t.Size.X.Offset) * 0.95 - 2 -- zapas: napis na ekranie bywa o kilka % szerszy niż GetTextSize
	local h = t.Size.Y.Offset
	local r = px
	while r > min do
		local v = TextService:GetTextSize(t.Text, r, czcionka, Vector2.new(if t.TextWrapped then w else 1e5, 1e5))
		if v.X <= w and (h <= 0 or v.Y <= h + 2) then
			break
		end
		r -= 1
	end
	t.TextSize = r
end

local function kolko(parent: Instance, cx: number, cy: number, r: number, kolor: Color3, s: string?, px: number?, obraz: string?,
	staly: boolean?): Frame
	local k = new("Frame", { Name = "Badge", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(cx, cy),
		Size = UDim2.fromOffset(2 * r, 2 * r), BackgroundColor3 = kolor, BorderSizePixel = 0, ZIndex = 6 }, parent)
	new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, k)
	new("UIStroke", { Color = INK, Thickness = 3, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, k)
	if s and staly then
		-- Karol 18.12 (zadanie: SKILLS na telefonie): numer slotu stałym rozmiarem (TextScaled pod UIScale ścinał go)
		local t = napis(k, s, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.56),
			Size = UDim2.fromOffset(2 * r, 2 * r), TextScaled = false, ZIndex = 7 }, px or PX_TEL, 2)
		dopasujTel(t, px or PX_TEL, PX_TEL_MIN, LG, 2 * r)
	elseif s then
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
	local od = if d.rodzaj == "ULTIMATE" then 2 else 1 -- D-325: „Once per fight…” ma na karcie własny wiersz WHEN
	for i, linia in ipairs(d.opis) do
		if i < od then
			continue
		elseif i >= od + 3 then
			break
		end
		local s = linia
		-- „In a slot: …” = stała premia umiejętności w slocie (D-320), rośnie z poziomem jak siła
		if f ~= 1 and (pasywka or string.sub(s, 1, 7) == "Damage:" or string.sub(s, 1, 10) == "In a slot:") then
			s = (string.gsub(s, "(%d+%.?%d*)%%", function(v)
				return proc((tonumber(v) or 0) * f) .. "%"
			end))
		elseif f ~= 1 and string.sub(s, 1, 12) == "Blocks up to" then
			-- limit tarczy rośnie o połowę przyrostu siły (silnik: naloz_efekt, limit_x — 60% → 72% na poziomie 5)
			s = (string.gsub(s, "(%d+%.?%d*)%%", function(v)
				return proc((tonumber(v) or 0) * (1 + f) / 2) .. "%"
			end))
		elseif f ~= 1 and string.sub(s, 1, 13) == "Hits at least" then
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

	-- Karol 22.12 (ścieżki klas): nazwa zakładki, w której odblokowuje się umiejętności, i ścieżka zamkniętej umiejętności
	local function drzewo(): string
		return (KLASA_NAZWA[klasa] or "CLASS") .. " tree"
	end
	local function sciezka(node: any): string?
		for _, s in ipairs(if node.path then Data.PATHS[node.klasa] or {} else {}) do
			if s.id == node.path then
				return s.name .. " path"
			end
		end
		return nil
	end

	local function przelicz()
		local ok, t = pcall(HttpService.JSONDecode, HttpService, player:GetAttribute("SkillTree") or "{}")
		poziomy = if ok and type(t) == "table" then t else {}
		klasa = player:GetAttribute("Class")
		local suma = 0
		wszystkie = {}
		local miejsce = {}
		for _, id in ipairs(Data.Order.Class or {}) do -- Karol 22.12 (zadanie: ścieżki klas): umiejętności leżą w zakładce klasy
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
	local tytulSlotow = napis(wierszSlotow, "BATTLE SLOTS", { Size = UDim2.fromOffset(0, 36), AutomaticSize = Enum.AutomaticSize.X, TextScaled = false,
		LayoutOrder = 1 }, 30)
	local licznikSlotow = tresc(wierszSlotow, "", { Size = UDim2.fromOffset(0, 30), AutomaticSize = Enum.AutomaticSize.X,
		TextScaled = false, TextColor3 = SZARY_TXT, LayoutOrder = 2 }, 22)
	local napisZamiany = napis(wierszSlotow, "TAP A SLOT TO REPLACE", { Size = UDim2.fromOffset(0, 30), AutomaticSize = Enum.AutomaticSize.X,
		TextScaled = false, TextColor3 = ZLOTY, LayoutOrder = 3, Visible = false }, 22)
	local warstwaSlotow = new("Frame", { Name = "SlotLayer", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 2 }, boxSloty)

	local naglowekBitwy = napis(boxSloty, "IN BATTLE", { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromOffset(BITWA_X, 30), Size = UDim2.fromOffset(BITWA_W, 36),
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
	local podpowiedzSiatki = tresc(boxSiatka, if UIS.TouchEnabled and not UIS.MouseEnabled then "TAP A SKILL TWICE OR DRAG IT ONTO A SLOT"
		else "DOUBLE-CLICK A SKILL OR DRAG IT ONTO A SLOT", { Position = UDim2.fromOffset(M + 4, dolY + 9),
		Size = UDim2.fromOffset(LEWA_W - 2 * M - 240 - 24, 30), TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = PODPOWIEDZ, ZIndex = 3 }, 22)
	local zdejmijWszystko = Male.pigulka(boxSiatka, "Niebieska", { Name = "UnequipAll", Position = UDim2.fromOffset(LEWA_W - M - 230, dolY),
		Size = UDim2.fromOffset(230, DOL_H), ZIndex = 3 }, "ImageButton")
	local zdejmijNapis = napis(zdejmijWszystko, "UNEQUIP ALL", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.46),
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
	local liniaNaglowka = new("Frame", { Name = "HeaderLine", BorderSizePixel = 0, BackgroundColor3 = Color3.fromRGB(84, 136, 156), ZIndex = 1,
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

	------------------------------------------------ Karol 18.12 (zadanie: SKILLS na telefonie): układ na telefon
	-- pas umiejętności (przewijany w bok) i przewijane wiersze karty — widoczne tylko na telefonie
	local pasek = new("ScrollingFrame", { Name = "Strip", Position = UDim2.fromOffset(M, TEL_PAS_Y),
		Size = UDim2.fromOffset(TEL_LEWA_W - 2 * M, TEL_PAS_H), BackgroundTransparency = 1, BorderSizePixel = 0, Visible = false,
		ScrollingDirection = Enum.ScrollingDirection.X, ScrollBarThickness = 10, ScrollBarImageColor3 = RAMKA_LINIA,
		HorizontalScrollBarInset = Enum.ScrollBarInset.Always, CanvasSize = UDim2.new(), ZIndex = 2 }, boxSiatka)
	local kWiersze = new("ScrollingFrame", { Name = "Rows", Position = UDim2.fromOffset(KM - 6, TEL_WIERSZE_Y),
		Size = UDim2.fromOffset(TEL_KARTA_W - 2 * KM + 22, TEL_WIERSZE_H), BackgroundTransparency = 1, BorderSizePixel = 0,
		Visible = false, ScrollingDirection = Enum.ScrollingDirection.Y, ScrollBarThickness = 10, ScrollBarImageColor3 = RAMKA_LINIA,
		CanvasSize = UDim2.new(), ZIndex = 3 }, karta)
	local warstwaPc = warstwaSiatki
	local tel = false -- bieżący układ (ustawia ulozStale przy każdym pokazaniu zakładki)
	local ulozony = false
	local zapis: { [Instance]: { [string]: any } } = {} -- wartości z komputera, przywracane po powrocie z telefonu

	local function ustawTel(o: Instance?, props: { [string]: any })
		if not o then
			return
		end
		local z = zapis[o]
		if not z then
			z = {}
			zapis[o] = z
		end
		for k, v in pairs(props) do
			if z[k] == nil then
				z[k] = (o :: any)[k]
			end
			(o :: any)[k] = v
		end
	end

	-- części stałe na telefon (albo z powrotem na komputer); na komputerze przy pierwszym pokazaniu nic się nie zmienia
	local function ulozStale()
		local t = CandyOkno.telefon()
		if not ulozony and not t then
			ulozony = true
			return
		end
		if ulozony and t == tel then
			return
		end
		ulozony = true
		tel = t
		for o, z in pairs(zapis) do
			for k, v in pairs(z) do
				(o :: any)[k] = v
			end
		end
		table.clear(zapis)
		warstwaSiatki = warstwaPc
		pasek.Visible, kWiersze.Visible = false, false
		warstwaPc:ClearAllChildren()
		pasek:ClearAllChildren()
		kWiersze:ClearAllChildren()
		if not t then
			return
		end
		warstwaSiatki = pasek
		pasek.Visible, kWiersze.Visible = true, true
		local function bezSkali(o: Instance?)
			local c = o and o:FindFirstChildOfClass("UITextSizeConstraint")
			ustawTel(c, { MaxTextSize = 100, MinTextSize = 1 })
		end
		-- BATTLE SLOTS: sloty na całą szerokość lewej kolumny, bez kolumny IN BATTLE
		ustawTel(boxSloty, { Size = UDim2.fromOffset(TEL_LEWA_W, TEL_SLOTY_H) })
		ustawTel(wierszSlotow, { Position = UDim2.fromOffset(M, 8), Size = UDim2.fromOffset(TEL_LEWA_W - 2 * M, 50) })
		ustawTel(tytulSlotow, { TextSize = 44, Size = UDim2.fromOffset(0, 50) })
		ustawTel(licznikSlotow, { TextSize = PX_TEL, Size = UDim2.fromOffset(0, 44), Visible = true })
		ustawTel(napisZamiany, { TextSize = PX_TEL, Size = UDim2.fromOffset(0, 44) })
		ustawTel(naglowekBitwy, { Visible = false })
		for _, w in ipairs(wierszeBitwy) do
			ustawTel(w.f, { Visible = false })
		end
		-- siatka: tytuł i UNEQUIP ALL w jednym wierszu, pod nimi pas, na dole krótka podpowiedź
		ustawTel(boxSiatka, { Position = UDim2.fromOffset(M, TEL_SIATKA_Y), Size = UDim2.fromOffset(TEL_LEWA_W, TEL_SIATKA_H) })
		ustawTel(wierszSiatki, { Position = UDim2.fromOffset(M, 10),
			Size = UDim2.fromOffset(TEL_LEWA_W - 2 * M - TEL_ZDEJMIJ_W - 16, TEL_WIERSZ_H) })
		ustawTel(tytulSiatki, { TextSize = 44, Size = UDim2.fromOffset(0, 50) })
		ustawTel(licznikSiatki, { TextSize = PX_TEL, Size = UDim2.fromOffset(0, 44) })
		ustawTel(warstwaPc, { Visible = false })
		bezSkali(podpowiedzSiatki)
		ustawTel(podpowiedzSiatki, { Position = UDim2.fromOffset(M + 4, TEL_PAS_Y + TEL_PAS_H + 2),
			Size = UDim2.fromOffset(TEL_LEWA_W - 2 * M - 8, 40), TextScaled = false,
			Text = if UIS.TouchEnabled and not UIS.MouseEnabled then "TAP TWICE OR DRAG IT ONTO A SLOT"
				else "DOUBLE-CLICK OR DRAG IT ONTO A SLOT" })
		dopasujTel(podpowiedzSiatki, PX_TEL, PX_TEL_MIN, FR)
		ustawTel(zdejmijWszystko, { Position = UDim2.fromOffset(TEL_LEWA_W - M - TEL_ZDEJMIJ_W, 10),
			Size = UDim2.fromOffset(TEL_ZDEJMIJ_W, TEL_WIERSZ_H) })
		bezSkali(zdejmijNapis)
		ustawTel(zdejmijNapis, { Size = UDim2.new(1, -40, 0, 56), TextScaled = false, TextSize = 40 })
		dopasujTel(zdejmijNapis, 40, PX_TEL_MIN, LG, TEL_ZDEJMIJ_W - 40)
		-- karta: szersza, niższy nagłówek, wiersze w przewijanym polu
		ustawTel(karta, { Position = UDim2.fromOffset(TEL_KARTA_X, GORA), Size = UDim2.fromOffset(TEL_KARTA_W, KARTA_H), SliceScale = TEL_KFR })
		ustawTel(naglowek, { Position = UDim2.fromOffset(TEL_NX, TEL_NY),
			Size = UDim2.fromOffset(TEL_KARTA_W - 2 * TEL_NX, KK.NaglowekRect[4] * TEL_KF), SliceScale = TEL_KFR })
		ustawTel(liniaNaglowka, { Position = UDim2.fromOffset(TEL_NX + 3 * TEL_KFR, TEL_NDOL - 3 * TEL_KF),
			Size = UDim2.new(1, -2 * (TEL_NX + 3 * TEL_KFR), 0, math.max(2, 6 * TEL_KF)) })
		bezSkali(kNazwa)
		ustawTel(kNazwa, { Position = UDim2.fromOffset(KM, TEL_NAZWA_Y + 4), Size = UDim2.fromOffset(TEL_KARTA_W - 2 * KM, 60),
			TextScaled = false, TextSize = 52 })
		bezSkali(kRodzaj)
		ustawTel(kRodzaj, { Position = UDim2.fromOffset(KM, TEL_NAZWA_Y + 66), Size = UDim2.fromOffset(TEL_KARTA_W - 2 * KM, 44),
			TextScaled = false, TextSize = PX_TEL })
		bezSkali(kStan)
		ustawTel(kStan, { Position = UDim2.fromOffset(KM, TEL_STAN_Y), Size = UDim2.fromOffset(TEL_KARTA_W - 2 * KM, TEL_STAN_H),
			TextScaled = false, TextWrapped = true, TextSize = PX_TEL })
	end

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

	-- Karol 18.12 (zadanie: SKILLS na telefonie): sloty na telefonie — trzy duże heksy na całą szerokość lewej kolumny,
	-- nazwy w dwóch liniach, numery slotów i LV stałym rozmiarem; reszta (kolory, poświaty, kliknięcia) jak na komputerze
	local function rysujSlotyTel()
		warstwaSlotow:ClearAllChildren()
		slotRamki, slotTrafienia = {}, {}
		licznikSlotow.Text = slotow .. " / " .. SLOTOW .. " open"
		napisZamiany.Visible = trybZamiany
		licznikSlotow.Visible = not trybZamiany -- na telefonie wiersz tytułu jest za wąski na oba napisy
		local w = TEL_SLOT_W
		local h = w * PROP
		local fc = h * FACE_CY
		local kolW = TEL_LEWA_W / SLOTOW
		for i = 1, SLOTOW do
			local cx = kolW * (i - 0.5)
			local otwarty = i <= slotow
			local id = if otwarty then wybrane[i] else ""
			local node = if id ~= "" then Data.Nodes[id] else nil
			local g, sc = heks(warstwaSlotow, if not otwarty then "Szary" elseif node then "Fioletowy" else "Bialy", cx, TEL_SLOT_TOP + fc, w)
			g.Name = "Slot" .. i
			slotRamki[i] = g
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
					local lv = napis(g, "LV " .. poziom(id), { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(w / 2 + w * 0.4, fc - w * 0.3),
						Size = UDim2.fromOffset(116, 44), TextScaled = false, TextColor3 = LV_KOLOR, ZIndex = 5 }, PX_TEL)
					dopasujTel(lv, PX_TEL, PX_TEL_MIN, LG)
				end
				nazwa = node.name
			elseif otwarty then
				local plus = naSrodku(g, w, IK.Plus, 0.3)
				plus.ImageTransparency = 0.15
				nazwa, kolorNazwy = "EMPTY", Color3.fromRGB(150, 186, 216)
			else
				naSrodku(g, w, IK.Klodka, 0.36)
				nazwa, kolorNazwy = "SKILL TREE", ZLOTY
			end
			kolko(g, w / 2 - w * 0.4, fc - w * 0.3, 31, GRANAT_KOLKO, RZYM[i], PX_TEL, nil, true)
			local n = napis(warstwaSlotow, nazwa, { Name = "SlotName" .. i, AnchorPoint = Vector2.new(0.5, 0),
				Position = UDim2.fromOffset(cx, TEL_SLOT_TOP + h + 4), Size = UDim2.fromOffset(kolW - 16, 84), TextScaled = false,
				TextWrapped = true, TextYAlignment = Enum.TextYAlignment.Top, TextColor3 = kolorNazwy, ZIndex = 3 }, PX_TEL)
			dopasujTel(n, PX_TEL, PX_TEL_MIN, LG)
			local hit = new("TextButton", { Name = "Hit", Text = "", BackgroundTransparency = 1, AutoButtonColor = false,
				AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(w / 2, fc), Size = UDim2.fromOffset(w * 0.9, h * 0.9),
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
	end

	local function rysujSloty()
		if tel then
			rysujSlotyTel() -- Karol 18.12 (zadanie: SKILLS na telefonie)
			return
		end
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
			w3.t.Text = "Ultimate: once, when enemy HP is below 50%" -- D-325; że sloty są otwarte, mówi licznik 3 / 3
			w3.t.TextColor3 = CIEMNY
		elseif slotow == 0 then
			w3.t.Text = "Unlock SKILL SLOT I in the " .. drzewo() .. "  ›"
			w3.t.TextColor3 = FIOLET
		else
			w3.t.Text = "Next: SKILL SLOT " .. RZYM[slotow + 1] .. " in the " .. drzewo() .. "  ›"
			w3.t.TextColor3 = FIOLET
		end
	end

	-- Karol 18.12 (zadanie: SKILLS na telefonie): umiejętności w jednym pasie przewijanym w bok (heksy 136 px projektu,
	-- nazwy w dwóch liniach, pod nimi krótki podpis); kolejność, kolory i kliknięcia jak w siatce na komputerze
	local function rysujSiatkeTel()
		pasek:ClearAllChildren()
		kafleTrafienia = {}
		local mam = 0
		for _, id in ipairs(wszystkie) do
			if poziom(id) >= 1 then
				mam += 1
			end
		end
		tytulSiatki.Text = if KLASA_NAZWA[klasa] then KLASA_NAZWA[klasa] .. " SKILLS" else "SKILLS"
		-- licznik z „unlocked”, gdy mieści się obok tytułu (wiersz kończy się przed UNEQUIP ALL)
		local pelny = mam .. " / " .. #wszystkie .. " unlocked"
		local szerWiersza = TEL_LEWA_W - 2 * M - TEL_ZDEJMIJ_W - 16
		local zajete = TextService:GetTextSize(tytulSiatki.Text, 44, LG, Vector2.new(1e5, 1e5)).X + 16
			+ TextService:GetTextSize(pelny, PX_TEL, FR, Vector2.new(1e5, 1e5)).X
		licznikSiatki.Text = if zajete <= szerWiersza - 8 then pelny else mam .. " / " .. #wszystkie
		if #kolejnosc == 0 then
			tresc(pasek, "Pick a class to see its skills", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset((TEL_LEWA_W - 2 * M) / 2, 110),
				Size = UDim2.fromOffset(TEL_LEWA_W - 2 * M - 40, 44), TextScaled = false, TextColor3 = SZARY_TXT }, PX_TEL)
		end
		pasek.CanvasSize = UDim2.fromOffset(TEL_KROK * #kolejnosc, 0)
		local w = TEL_KAF_W
		local h = w * PROP
		local fc = h * FACE_CY
		for n, id in ipairs(kolejnosc) do
			local node = Data.Nodes[id]
			local cx = TEL_KROK * (n - 0.5)
			local top = TEL_KAF_TOP
			local l = poziom(id)
			local kupiony = l >= 1
			local slot = zalozony(id)
			local g, sc = heks(pasek, if not kupiony then "Szary" elseif slot then "Fioletowy" else "Bialy", cx, top + fc, w)
			g.Name = id
			if id == wybrany then
				poswiata(g, w, ZLOTY, 0.05)
			end
			local ik = naSrodku(g, w, Icons[node.icon] or "", 0.5)
			if not kupiony then
				ik.ImageTransparency = 0.45
				ik.ImageColor3 = Color3.fromRGB(205, 205, 210)
				new("ImageLabel", { Name = "Lock", BackgroundTransparency = 1, Image = IK.Klodka, ScaleType = Enum.ScaleType.Fit,
					AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(w / 2 + w * 0.25, fc + w * 0.19),
					Size = UDim2.fromOffset(w * 0.28, w * 0.28), ZIndex = 4 }, g)
			end
			if slot then
				kolko(g, w / 2 - w * 0.36, fc - w * 0.32, 24, ZIELONY, nil, nil, IK.Ptaszek)
				kolko(g, w / 2 + w * 0.37, fc - w * 0.34, 27, GRANAT_KOLKO, RZYM[slot], PX_TEL_MIN, nil, true)
			end
			local nz = napis(pasek, node.name, { Name = "Name", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromOffset(cx, top + h + 2),
				Size = UDim2.fromOffset(TEL_KROK - 12, 80), TextScaled = false, TextWrapped = true, TextYAlignment = Enum.TextYAlignment.Top,
				TextColor3 = if kupiony then BIALY else Color3.fromRGB(200, 208, 220), ZIndex = 3 }, PX_TEL)
			dopasujTel(nz, PX_TEL, PX_TEL_MIN, LG)
			-- podpis krótszy niż na komputerze (rodzaj widać po kolorze i na karcie)
			local rz = rodzaj(node)
			local podpis, kolorPodpisu
			if not kupiony then
				podpis, kolorPodpisu = "IN TREE", SZARY_TXT
			else
				podpis = if node.max > 1 then "LV " .. l .. "/" .. node.max else rz
				kolorPodpisu = KOLOR_RODZAJU[rz] or NIEB
			end
			local pd = tresc(pasek, podpis, { Name = "Sub", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromOffset(cx, top + h + 84),
				Size = UDim2.fromOffset(TEL_KROK - 12, 38), TextScaled = false, TextColor3 = kolorPodpisu, ZIndex = 3 }, PX_TEL_MIN)
			dopasujTel(pd, PX_TEL_MIN, PX_TEL_MIN, FR)
			local hit = new("TextButton", { Name = "Hit", Text = "", BackgroundTransparency = 1, AutoButtonColor = false,
				AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(w / 2, fc), Size = UDim2.fromOffset(w * 0.9, h * 0.9),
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

	local function rysujSiatke()
		if tel then
			rysujSiatkeTel() -- Karol 18.12 (zadanie: SKILLS na telefonie)
			return
		end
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
				kolorPodpisu = KOLOR_RODZAJU[rz] or NIEB
			else
				podpis = rz
				kolorPodpisu = KOLOR_RODZAJU[rz] or NIEB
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

	-- Karol 18.12 (zadanie: SKILLS na telefonie): wiersz karty na telefonie w przewijanym polu kWiersze. Krótki tekst w
	-- jednej linii obok etykiety (52 px); dłuższy (EFFECT) — etykieta nad tekstem, linie zawijane na całą szerokość.
	local function wierszTel(y: number, etykieta: string, linie: { string }, ikona: string?, cena: number?): number
		local szer = TEL_KARTA_W - 2 * KM
		local ETY_W = 216
		local prawo = if cena then 150 elseif ikona then 58 else 0
		local wolne = szer - 28 - ETY_W - prawo
		local jedna = #linie <= 1 and TextService:GetTextSize(linie[1] or "", PX_TEL, FR, Vector2.new(1e5, 1e5)).X * 1.05 <= wolne
		local f = new("Frame", { Name = etykieta, Position = UDim2.fromOffset(6, y), BackgroundColor3 = BIALY, BorderSizePixel = 0,
			ZIndex = 3 }, kWiersze)
		new("UICorner", { CornerRadius = UDim.new(0, 16) }, f)
		new("UIStroke", { Color = RAMKA_LINIA, Thickness = 3, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, f)
		local h
		if jedna then
			h = 52
			local e = tresc(f, etykieta, { Position = UDim2.fromOffset(14, 4), Size = UDim2.fromOffset(ETY_W, 44), TextScaled = false,
				TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = SZARY_TXT, ZIndex = 4 }, PX_TEL_MIN)
			dopasujTel(e, PX_TEL_MIN, PX_TEL_MIN, FR)
			local v = tresc(f, linie[1] or "", { Position = UDim2.fromOffset(14 + ETY_W, 4), Size = UDim2.fromOffset(wolne, 44),
				TextScaled = false, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = CIEMNY, ZIndex = 4 }, PX_TEL)
			dopasujTel(v, PX_TEL, PX_TEL_MIN, FR)
		else
			local e = tresc(f, etykieta, { Position = UDim2.fromOffset(14, 6), Size = UDim2.fromOffset(szer - 28 - prawo, 40), TextScaled = false,
				TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = SZARY_TXT, ZIndex = 4 }, PX_TEL_MIN)
			dopasujTel(e, PX_TEL_MIN, PX_TEL_MIN, FR)
			local ly = 46
			local lw = szer - 28 - prawo
			for j, s in ipairs(linie) do
				local lh = TextService:GetTextSize(s, PX_TEL, FR, Vector2.new(lw - 4, 1e5)).Y + 2
				tresc(f, s, { Position = UDim2.fromOffset(14, ly), Size = UDim2.fromOffset(lw, lh), TextScaled = false, TextWrapped = true,
					TextXAlignment = Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Top,
					TextColor3 = if j == 1 then CIEMNY else SZARY_TXT, ZIndex = 4 }, PX_TEL)
				ly += lh + 2
			end
			h = ly + 8
		end
		f.Size = UDim2.fromOffset(szer, h)
		if cena then
			local stac = (tonumber(player:GetAttribute("Gems")) or 0) >= cena
			new("ImageLabel", { BackgroundTransparency = 1, Image = Icons.Gem, ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0, 0.5),
				Position = UDim2.fromOffset(szer - 14 - 98 - 48, h / 2), Size = UDim2.fromOffset(46, 42), ZIndex = 4 }, f)
			local c = napis(f, Liczby.skrot(cena), { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.fromOffset(szer - 14, h / 2),
				Size = UDim2.fromOffset(98, 46), TextScaled = false, TextXAlignment = Enum.TextXAlignment.Right,
				TextColor3 = if stac then BIALY else NO_MONEY, ZIndex = 4 }, 40, 2.5)
			dopasujTel(c, 40, PX_TEL_MIN, LG)
		elseif ikona then
			new("ImageLabel", { BackgroundTransparency = 1, Image = ikona, ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(1, 0.5),
				Position = UDim2.fromOffset(szer - 12, h / 2), Size = UDim2.fromOffset(46, 46), ZIndex = 4 }, f)
		end
		return y + h + 6
	end

	-- Karol 18.12 (zadanie: SKILLS na telefonie): przycisk karty na telefonie — 104 px projektu (ok. 33 px ekranu)
	local function przyciskTel(nr: number, tekst: string, kolor: string, akcja: () -> ()): any
		local szer = (TEL_KARTA_W - 2 * KM - 14) / 2
		local b = Male.pigulka(kTresc, kolor, { Name = "Button" .. nr, Position = UDim2.fromOffset(KM + (nr - 1) * (szer + 14), TEL_PRZYCISK_Y),
			Size = UDim2.fromOffset(szer, TEL_PRZYCISK_H), ZIndex = 4 }, "ImageButton")
		local t = napis(b, tekst, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.fromOffset(szer - 40, 56),
			TextScaled = false, ZIndex = 5 }, 44)
		dopasujTel(t, 44, PX_TEL_MIN, LG)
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
			kStan.Text, kStan.TextColor3 = "UNLOCK IT IN THE " .. string.upper(drzewo()), Color3.fromRGB(200, 208, 220)
		elseif slotow == 0 then
			kStan.Text, kStan.TextColor3 = "UNLOCK A SKILL SLOT FIRST", Color3.fromRGB(200, 208, 220)
		else
			kStan.Text, kStan.TextColor3 = "NOT IN A SLOT", Color3.fromRGB(200, 208, 220)
		end
		if tel then
			dopasujTel(kStan, PX_TEL, PX_TEL_MIN, LG) -- Karol 18.12 (zadanie: SKILLS na telefonie): do dwóch linii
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
			komunikat("Unlock it in the " .. drzewo() .. " first")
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

	-- Karol 18.12 (zadanie: SKILLS na telefonie): karta na telefonie — bez heksa ikony (ikona jest w pasie i na slocie),
	-- poziom w wierszu LEVEL, krótsze teksty wierszy, wiersze przewijane, gdy opis jest długi; przyciski 104 px
	local kartaTelId: string? = nil -- przewijanie wierszy wraca na górę tylko przy zmianie umiejętności
	local function rysujKarteTel()
		kTresc:ClearAllChildren()
		kWiersze:ClearAllChildren()
		local id = wybrany
		if id ~= kartaTelId then
			kartaTelId = id
			kWiersze.CanvasPosition = Vector2.zero
		end
		local node = id and Data.Nodes[id]
		if not node then
			kNazwa.Text = "SKILLS"
			kRodzaj.Text = ""
			naglowek.ImageColor3 = FIOLET
			tresc(kWiersze, "Tap a skill to see it here", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset((TEL_KARTA_W - 2 * KM) / 2 + 6, 120),
				Size = UDim2.fromOffset(TEL_KARTA_W - 2 * KM - 20, 90), TextScaled = false, TextWrapped = true, TextColor3 = SZARY_TXT, ZIndex = 3 }, PX_TEL)
			kWiersze.CanvasSize = UDim2.new()
			dopasujTel(kNazwa, 52, 40, LG)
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
		dopasujTel(kNazwa, 52, 40, LG)
		dopasujTel(kRodzaj, PX_TEL, PX_TEL_MIN, FR)
		naglowek.ImageColor3 = if kupiony then FIOLET else SZARY_NAGLOWEK
		local y = 4
		local premia = node.per * math.max(0, l - 1)
		local poziomTekst
		if not kupiony then
			local sc = sciezka(node)
			poziomTekst = if sc then "LOCKED  ·  " .. sc else "LOCKED"
		elseif node.max > 1 then
			poziomTekst = l .. " / " .. node.max .. "  ·  " .. (if l <= 1 then "base power" else "power +" .. premia .. "%")
		else
			poziomTekst = "UNLOCKED"
		end
		y = wierszTel(y, "LEVEL", { poziomTekst })
		local mana = if d and type(d.mana) == "number" then d.mana else 0
		if mana > 0 then
			y = wierszTel(y, "MANA", { Liczby.skrot(mana) .. " to cast" }, Icons.HexMana)
		elseif rz == "ULTIMATE" then
			y = wierszTel(y, "WHEN", { "Enemy below 50% HP", "Free, once per fight" })
		else
			y = wierszTel(y, "MANA", { "No mana  ·  always on" })
		end
		y = wierszTel(y, "EFFECT", efekt(node, math.max(l, 1)))
		if not kupiony then
			y = wierszTel(y, "UNLOCK", { "in the tree" }, nil, Data.cost(node, 1))
		elseif l < node.max then
			y = wierszTel(y, "NEXT LEVEL", { "power +" .. (node.per * l) .. "%" }, nil, Data.cost(node, l + 1))
		else
			y = wierszTel(y, "NEXT LEVEL", { "MAX LEVEL" })
		end
		kWiersze.CanvasSize = UDim2.fromOffset(0, y)
		if not kupiony then
			przyciskTel(1, "UNLOCK", "Niebieska", function()
				opcje.doDrzewa(id :: string)
			end)
		elseif l < node.max then
			przyciskTel(1, "UPGRADE", "Niebieska", function()
				opcje.doDrzewa(id :: string)
			end)
		else
			przyciskTel(1, "MAX", "Szara", function()
				komunikat("This skill is at max level", Color3.fromRGB(200, 208, 220))
			end)
		end
		if slot then
			przyciskTel(2, "UNEQUIP", "Czerwona", function()
				zdejmij(slot :: number)
			end)
		else
			przyciskTel(2, "EQUIP", if kupiony and slotow > 0 then "Zielona" else "Szara", zalozWybrany)
		end
		odswiezStan()
	end

	local function rysujKarte()
		if tel then
			rysujKarteTel() -- Karol 18.12 (zadanie: SKILLS na telefonie)
			return
		end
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
			poziomTekst = "LOCKED  ·  " .. (sciezka(node) or "find it in the " .. drzewo())
		elseif node.max > 1 then
			poziomTekst = l .. " / " .. node.max .. "  ·  " .. (if l <= 1 then "base power" else "skill power +" .. premia .. "%")
		else
			poziomTekst = "UNLOCKED"
		end
		y = wiersz(y, "LEVEL", { poziomTekst })
		local mana = if d and type(d.mana) == "number" then d.mana else 0
		if mana > 0 then
			y = wiersz(y, "MANA", { Liczby.skrot(mana) .. " to cast" }, Icons.HexMana)
		elseif rz == "ULTIMATE" then
			y = wiersz(y, "WHEN", { "Enemy below 50% HP  ·  once per fight" }, Icons.HexUltimate)
		else
			y = wiersz(y, "MANA", { "No mana  ·  works the whole fight" })
		end
		y = wiersz(y, "EFFECT", efekt(node, math.max(l, 1)))
		if not kupiony then
			y = wiersz(y, "UNLOCK", { "in the " .. drzewo() }, nil, Data.cost(node, 1))
		elseif l < node.max then
			y = wiersz(y, "NEXT LEVEL", { "skill power +" .. (node.per * l) .. "%" }, nil, Data.cost(node, l + 1))
		else
			y = wiersz(y, "NEXT LEVEL", { "MAX LEVEL" })
		end
		-- przyciski: UPGRADE / UNLOCK (skok do heksa w drzewku) i EQUIP / UNEQUIP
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
	-- Karol 2.01 (zadanie: lepsze ekwipowanie umiejętności): drugie szybkie kliknięcie w to samo = dwuklik, jak w ekwipunku
	local ostatniKlik, ostatniKlikCzas = "", 0
	local function dwuklik(co: string): boolean
		local teraz = os.clock()
		local tak = ostatniKlik == co and teraz - ostatniKlikCzas <= DWUKLIK
		ostatniKlik, ostatniKlikCzas = if tak then "" else co, teraz
		return tak
	end

	klikKafel = function(id: string)
		if klikZablokowany() then
			return
		end
		trybZamiany = false
		wybrany = id
		if dwuklik(id) and poziom(id) >= 1 then
			local s = zalozony(id)
			if s then
				zdejmij(s)
			else
				zalozWybrany() -- pierwszy wolny slot, a gdy go nie ma: „TAP A SLOT TO REPLACE”
			end
			return
		end
		rysuj()
	end

	klikSlot = function(i: number)
		if klikZablokowany() then
			return
		end
		if i > slotow then
			trybZamiany = false
			opcje.doDrzewa(SLOT_WEZEL[i]) -- zamknięty slot: do heksa SKILL SLOT w zakładce klasy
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
		elseif dwuklik("slot" .. i) then
			zdejmij(i) -- Karol 2.01: dwuklik na założonej zdejmuje, jak w ekwipunku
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

	-- Karol 2.01 (zadanie: lepsze ekwipowanie umiejętności): widać, gdzie puścić — otwarte sloty świecą na zielono, slot pod
	-- palcem rośnie i świeci na złoto
	local poswiatySlotow: { [number]: ImageLabel } = {}
	local slotPodPalcem: number? = nil
	local function wskazSlot(i: number?)
		local cel = if i and i <= slotow then i else nil
		if cel == slotPodPalcem then
			return
		end
		for _, s in { slotPodPalcem or 0, cel or 0 } do
			local g, p = slotRamki[s], poswiatySlotow[s]
			local sc = g and g:FindFirstChildOfClass("UIScale")
			if sc then
				TS:Create(sc, QUICK, { Scale = if s == cel then 1.14 else 1 }):Play()
			end
			if p then
				p.ImageColor3 = if s == cel then ZLOTY else ZIELEN_UPUSC
			end
		end
		slotPodPalcem = cel
	end
	local function podswietlSloty(wlacz: boolean)
		wskazSlot(nil)
		for _, p in poswiatySlotow do
			p:Destroy()
		end
		table.clear(poswiatySlotow)
		if not wlacz then
			return
		end
		for i = 1, slotow do
			local g = slotRamki[i]
			if g then
				local p = poswiata(g, if tel then TEL_SLOT_W else SLOT_W, ZIELEN_UPUSC, 0)
				p.Name = "DropGlow"
				TS:Create(p, MIG, { ImageTransparency = 0.35 }):Play()
				poswiatySlotow[i] = p
			end
		end
	end

	local function zgasDucha()
		if drag and drag.duch then
			drag.duch:Destroy()
			podswietlSloty(false)
		end
		drag = nil
		pasek.ScrollingEnabled = true -- Karol 18.12 (zadanie: SKILLS na telefonie)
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
		-- Karol 18.12 (zadanie: SKILLS na telefonie): w pasie liczą się tylko heksy w jego widocznej części
		if tel and not wSrodku(pasek, p) then
			return
		end
		for id, hit in pairs(kafleTrafienia) do
			if hit.Parent and wSrodku(hit, p) then
				if poziom(id) >= 1 then
					drag = { id = id, start = p, zPaska = tel }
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
			-- Karol 18.12 (zadanie: SKILLS na telefonie): z pasa przeciąga ruch w górę/w dół; ruch w bok przewija pas
			if drag.zPaska then
				local d = p - drag.start
				if math.abs(d.X) > math.abs(d.Y) then
					drag = nil
					return
				end
				pasek.ScrollingEnabled = false
			end
			local node = Data.Nodes[drag.id]
			local bok = if tel then 150 else 96
			drag.duch = new("ImageLabel", { Name = "DragGhost", BackgroundTransparency = 1, Image = node and Icons[node.icon] or "",
				ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(bok, bok), Rotation = -8,
				ZIndex = 20 }, warstwaDucha)
			trybZamiany = false
			napisZamiany.Visible = false
			podswietlSloty(true)
		end
		if drag.duch then
			local q = wPolu(p)
			drag.duch.Position = UDim2.fromOffset(q.X, q.Y)
			wskazSlot(slotPod(p))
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
			pasek.ScrollingEnabled = true -- Karol 18.12 (zadanie: SKILLS na telefonie)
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
				komunikat("Unlock this slot in the " .. drzewo())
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
			ulozStale() -- Karol 18.12 (zadanie: SKILLS na telefonie): układ na telefon albo komputer przed rysowaniem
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
