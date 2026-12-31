--[[
	StronaBizuterii — zakładka JEWELRY w oknie maga (D-271, Paweł 11.12.2026). Wygląd Candy Sky jak strona ENCHANT.

	- Lewy panel COLLECTION: 33 sztuki (naszyjniki, pierścienie, talizmany) w ramkach rzadkości; znalezione w kolorze,
	  nieznalezione jako cień z „?”. Róg: najlepszy plus (+N), znaczek założonej. Klik — karta sztuki z egzemplarzami,
	  statystykami (STAT N (+P), ocena) i przyciskiem EQUIP / UNEQUIP. Filtry ALL / NECK / RING / TRINKET.
	- Środek (D-281, Paweł 15.12.2026): JEDNA sakwa (bez zakładek krain) unosi się nad kręgiem; nad nią pula („JEWELS
	  FROM: FOREST + SWAMP”) i warunek następnej krainy; przyciski x1 / x2 / x5 / x10 z ceną w Rybkach (cena sakwy
	  z serwera = najwyższa odblokowana kraina; x10 w cenie 9 i z gwarancją Epic), FREE — darmowe sakwy od Strażników.
	  W scenie otwierania model sakwy losowany z trzech (leśna, bagienna, dżunglowa).
	- Prawa strona: CHANCES (prawdziwe szanse rzadkości) i RULES (x10, łączenie duplikatów +1…+5, Rybki gracza).
	- Otwarcie: okno znika, sakwa spada, trzęsie się coraz mocniej, świeci barwą najlepszej sztuki, wybucha; potem
	  karta wyniku (jedna sakwa) albo plansza wszystkich sztuk (x2–x10).
	Serwer: ReplicatedStorage/Bizuteria (swiat/bizuteria, README tam). Gdy go nie ma, zakładka się nie pokazuje.
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local TS = game:GetService("TweenService")

local L = require(script.Parent:WaitForChild("OknaLosowania")) :: any
local Rama = require(script.Parent:WaitForChild("CandyRama")) :: any
local Shared = RS:WaitForChild("Shared")
local Kit = require(Shared:WaitForChild("CandyKit")) :: any
local Liczby = require(Shared:WaitForChild("Liczby")) :: any
local Ikony = require(Shared:WaitForChild("IkonyBizuterii")) :: any
local okBizEq, BizEqM = pcall(function()
	return require(script.Parent:WaitForChild("BizuteriaEkwipunek", 5)) :: any
end)
local BizEq: any = if okBizEq and type(BizEqM) == "table" then BizEqM else nil
local okPodp, PodpM = pcall(function()
	return require(script.Parent:WaitForChild("PodpowiedzPrzedmiotu", 5)) :: any
end)
local Podp: any = if okPodp and type(PodpM) == "table" then PodpM else nil
local OknoTelefon = require(script.Parent:WaitForChild("OknoTelefon")) :: any -- Karol 18.12 (zadanie: Biżuteria na telefonie)
-- skróty statystyk biżuterii → id statystyk podpowiedzi (Shared.IndeksPrzedmioty.statystyki)
local STAT_ID: { [string]: string } = { STR = "Strength", CON = "Constitution", INT = "Intelligence", DEX = "Dexterity",
	LUCK = "Luck", ARM = "pancerz", DMG = "bron" }

local new, Icons = L.new, L.Icons
local KZ = Kit.Kuznia
local SRODEK = Vector2.new(0.5, 0.5)
local KOLEJ_RZ = { common = 1, rare = 2, epic = 3, legendary = 4, unique = 5 }
local GRANAT = Rama.GRANAT
local NIEB = Rama.NIEB_TXT
local BIALY = Color3.new(1, 1, 1)
local RYBKA = Kit.Menu and Kit.Menu.Rybka or ""
local function rozm(w: number, h: number): UDim2
	return UDim2.fromOffset(w, h)
end

local RZ = { "common", "rare", "epic", "legendary", "unique" }
local STOPIEN = { common = 1, rare = 2, epic = 3, legendary = 4, unique = 5 }
local function kolorRz(r: string?): Color3
	local h = Kit.Kolor[r or "common"] or Kit.Kolor.common
	return Color3.fromHex(h)
end
local NAZWA_TYPU = { Amulet = "NECKLACE", Ring = "RING", Trinket = "TRINKET" }
-- D-281: modele sakwy do scenki otwierania (ReplicatedStorage/SakwyBizuterii/<id>, ikony Shared.IkonyBizuterii.Sakwy)
local MODELE_SAKWY = { "las", "bagno", "dzungla" }
local losModelu = Random.new()

local M = {}

function M.dostepna(): boolean
	local rf = RS:FindFirstChild("Bizuteria")
	return rf ~= nil and rf:IsA("RemoteFunction")
end

local function wolaj(...): any
	local rf = RS:FindFirstChild("Bizuteria")
	if not (rf and rf:IsA("RemoteFunction")) then
		return { ok = false, tekst = "The mage is busy right now. Try again soon." }
	end
	local ok, w = pcall((rf :: RemoteFunction).InvokeServer, rf :: RemoteFunction, ...)
	if ok and type(w) == "table" and w.powod == "za_szybko" then
		-- serwer przyjmuje jedno wywołanie na 0,3 s (np. „stan” zaraz po „zaloz”) — jedna ponowna próba
		task.wait(0.35)
		ok, w = pcall((rf :: RemoteFunction).InvokeServer, rf :: RemoteFunction, ...)
	end
	if not ok or type(w) ~= "table" then
		return { ok = false, tekst = "Something went wrong." }
	end
	return w
end

-- ctx = { panel, P, scena, pokazOkno(bool), say(string), zajete() -> bool, ustawZajete(bool) }
function M.zbuduj(ctx: any): any
	local panel, P, scena = ctx.panel, ctx.P, ctx.scena
	local say = ctx.say
	local strona = new("Frame", { Name = "StronaBizuterii", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), Visible = false, ZIndex = 3 }, panel)

	local stan: any = nil
	local filtr = "ALL"
	local telUklad = false -- Karol 18.12 (zadanie: Biżuteria na telefonie): bieżący układ (ustawia uklad przy otwarciu okna)
	-- nazwa krainy egzemplarza dla gracza (z serwera: stan.sakwa.krainy), np. „FOREST”
	local function nazwaKrainy(id: string?): string
		for _, k in ipairs(stan and stan.sakwa and stan.sakwa.krainy or {}) do
			if k.id == id then
				return string.upper(k.nazwa or k.id)
			end
		end
		return string.upper(id or "")
	end

	------------------------------------------------------------ lewy panel: kolekcja
	Rama.plytka(strona, KZ.Panel, { Position = P(196, 236), Size = rozm(454, 696), ZIndex = 3 }, 40, 0.7)
	local tytulKolekcji = Rama.napis(strona, "COLLECTION", { AnchorPoint = SRODEK, Position = P(423, 272), Size = rozm(400, 46), ZIndex = 4 }, 40, 3.5)
	local filtry = {}
	local filtryNapisy = {} -- Karol 18.12 (zadanie: Biżuteria na telefonie)
	-- 14.12.2026 (Paweł, playtest #18): filtry wyśrodkowane nad kolekcją (środek panelu x 423; dawniej od 240 — ALL
	-- wystawało poza panel), pod nimi „studnia” kolekcji z wyraźną krawędzią — kafelki przewijają się w niej, a nie pod filtrami
	for i, f in ipairs({ "ALL", "Amulet", "Ring", "Trinket" }) do
		local napis = if f == "ALL" then "ALL" elseif f == "Amulet" then "NECK" else string.upper(f)
		-- 14.12 (Paweł: „napisy ALL NECK RING TRINKET… widać pasek, że są słabo docięte zakładki”): zamiast płaskiej
		-- plakietki — błyszczące zakładki Candy jak ENCHANT / JEWELRY (Kit.Questy.Zakladka*, 405 × 120, 9-polowo);
		-- aktywny filtr żółty, reszta niebieska (_rysujKolekcje); 2 px wyżej, dalej od krawędzi studni
		local Z = Kit.Questy.ZakladkaNiebieska
		local b = Rama.plytka(strona, Z, { AnchorPoint = SRODEK, Position = P(267 + (i - 1) * 104, 320), Size = rozm(100, 40), ZIndex = 5 }, 58, 40 / Z[3])
		filtryNapisy[f] = Rama.napis(b, napis, { Name = "Napis", AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.46), Size = UDim2.fromScale(0.8, 0.56),
			ZIndex = 6 }, 20, 2)
		local klik = new("TextButton", { Text = "", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 7 }, b)
		Rama.sprezyna(klik)
		filtry[f] = b
		klik.Activated:Connect(function()
			filtr = f
			L.sound("tick", 0.3, 1.2)
			M._rysujKolekcje()
		end)
	end
	local studnia = new("Frame", { Name = "Studnia", BackgroundColor3 = Color3.fromRGB(214, 233, 251), BorderSizePixel = 0, Position = P(206, 352),
		Size = rozm(440, 510), ZIndex = 4 }, strona)
	new("UICorner", { CornerRadius = UDim.new(0, 16) }, studnia)
	new("UIStroke", { Color = Color3.fromRGB(150, 190, 230), Thickness = 2 }, studnia)
	-- pasek przewijania poza kafelkami (#18.1): płótno kończy się przed paskiem (VerticalScrollBarInset)
	local lista = new("ScrollingFrame", { Name = "Kolekcja", BackgroundTransparency = 1, BorderSizePixel = 0, Position = P(208, 356),
		Size = rozm(436, 502), CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y, ScrollBarThickness = 6,
		VerticalScrollBarInset = Enum.ScrollBarInset.ScrollBar, ScrollBarImageColor3 = NIEB, ZIndex = 5 }, strona)
	local siatkaKolekcji = new("UIGridLayout", { CellSize = rozm(96, 96), CellPadding = rozm(11, 11), SortOrder = Enum.SortOrder.LayoutOrder }, lista)
	new("UIPadding", { PaddingLeft = UDim.new(0, 6), PaddingTop = UDim.new(0, 8), PaddingBottom = UDim.new(0, 8) }, lista)
	local stopka = Rama.plytka(strona, KZ.Info, { Position = P(226, 874), Size = rozm(394, 46), ZIndex = 4 }, nil, 46 / KZ.Info[3])
	local stopkaLbl = Rama.tresc(stopka, "", { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, -40, 0, 26),
		TextColor3 = Color3.fromRGB(40, 120, 50), ZIndex = 5 }, 22)

	------------------------------------------------------------ środek: sakwa krainy i przyciski otwarcia
	local fiolet = Rama.plytka(strona, KZ.Fiolet, { Position = P(668, 236), Size = rozm(672, 696), ZIndex = 3 }, 56, 0.6)
	local SC = KZ.Scena
	local scenaImg = new("ImageLabel", { BackgroundTransparency = 1, Image = SC[1], ScaleType = Enum.ScaleType.Stretch, Position = UDim2.fromOffset(14, 14),
		Size = rozm(644, 644 * SC[3] / SC[2]), ImageColor3 = Color3.fromRGB(230, 215, 255), ZIndex = 3 }, fiolet)
	new("UICorner", { CornerRadius = UDim.new(0, 24) }, scenaImg)
	-- D-281 (Paweł 15.12.2026): jedna sakwa — zamiast zakładek krain pula i warunek następnej krainy (fiolet: x 668–1340,
	-- y 236–932; pula y 255–289, warunek y 289–315 — nad poświatą i sakwą, w panelu na każdym ekranie, bo całe okno
	-- skaluje jeden UIScale z ekranu 1920 × 1080)
	local pulaLbl = Rama.napis(strona, "", { Name = "Pula", AnchorPoint = SRODEK, Position = P(1004, 272), Size = rozm(600, 34),
		TextColor3 = Color3.fromRGB(255, 240, 200), ZIndex = 6 }, 28, 2.5)
	local warunekLbl = Rama.tresc(strona, "", { Name = "Warunek", AnchorPoint = SRODEK, Position = P(1004, 302), Size = rozm(600, 26),
		TextColor3 = Color3.fromRGB(225, 210, 255), ZIndex = 6 }, 22)
	-- poświata i sakwa unosząca się nad kręgiem
	local poswiata = new("ImageLabel", { BackgroundTransparency = 1, Image = Icons.KuzniaPoswiata or "", ImageColor3 = Color3.fromRGB(255, 220, 140),
		ImageTransparency = 0.5, AnchorPoint = SRODEK, Position = P(1004, 480), Size = rozm(330, 330), ZIndex = 4 }, strona)
	-- Karol 18.12 (zadanie: Biżuteria na telefonie): animacje poświaty, unoszenia i FREE w zmiennych — układ telefonu
	-- ma inne położenia i rozmiary, więc przy zmianie układu animacje startują od nowa (funkcja uklad niżej)
	local INFO_POSW = TweenInfo.new(1.4, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true)
	local INFO_UNIES = TweenInfo.new(1.7, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true)
	local INFO_FREE = TweenInfo.new(0.7, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true)
	local tPoswiata = TS:Create(poswiata, INFO_POSW, { ImageTransparency = 0.2, Size = rozm(370, 370) })
	tPoswiata:Play()
	local unies = new("Frame", { BackgroundTransparency = 1, AnchorPoint = SRODEK, Position = P(1004, 474), Size = rozm(270, 270), ZIndex = 5 }, strona)
	local tUnies = TS:Create(unies, INFO_UNIES, { Position = P(1004, 458) })
	tUnies:Play()
	local sakwa = new("ImageLabel", { Name = "Sakwa", BackgroundTransparency = 1, Image = "", ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK,
		Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1), ZIndex = 5 }, unies)
	local sakwaSkala = new("UIScale", {}, sakwa)
	TS:Create(sakwa, TweenInfo.new(2.3, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Rotation = 4 }):Play()
	local nazwaSakwy = Rama.napis(strona, "", { AnchorPoint = SRODEK, Position = P(1004, 640), Size = rozm(600, 54), TextColor3 = Color3.fromRGB(255, 226, 120),
		ZIndex = 6 }, 48, 4)
	local podpisSakwy = Rama.tresc(strona, "1 pouch = 1 jewel", { AnchorPoint = SRODEK, Position = P(1004, 680), Size = rozm(560, 26),
		TextColor3 = Color3.fromRGB(225, 210, 255), ZIndex = 6 }, 22)
	local guzikiIle = {}
	local naklejkaX10: ImageLabel?, naklejkaNapis: TextLabel? = nil, nil -- Karol 18.12 (zadanie: Biżuteria na telefonie)
	for i, ile in ipairs({ 1, 2, 5, 10 }) do
		local b = L.zielonyGuzik(strona, "x" .. ile, { Name = "X" .. ile, AnchorPoint = SRODEK, Position = P(758 + (i - 1) * 164, 772), Size = rozm(150, 104), ZIndex = 6 }, 44)
		local nap = b:FindFirstChild("Napis") :: TextLabel
		nap.Position, nap.Size = UDim2.fromScale(0.5, 0.31), UDim2.fromScale(0.7, 0.42)
		new("ImageLabel", { Name = "Rybka", BackgroundTransparency = 1, Image = RYBKA, ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK, Position = UDim2.fromScale(0.24, 0.7),
			Size = UDim2.fromScale(0.26, 0.34), ZIndex = 8 }, b)
		Rama.napis(b, "", { Name = "Cena", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale(0.38, 0.7), Size = UDim2.fromScale(0.56, 0.32),
			TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 8 }, 28, 2.5)
		if ile == 10 then
			local N = KZ.Naklejka
			local zn = new("ImageLabel", { BackgroundTransparency = 1, Image = N[1], ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK,
				-- 14.12 (#18.1): naklejka wewnątrz fioletowego panelu, nad prawą częścią guzika (dawniej wystawała poza panel)
				Position = UDim2.new(0.72, 0, 0, -22), Size = rozm(92, 60), Rotation = 8, ZIndex = 9 }, b)
			naklejkaX10 = zn
			naklejkaNapis = Rama.napis(zn, "EPIC+", { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.fromScale(0.74, 0.5), Rotation = 6,
				TextColor3 = Color3.fromRGB(240, 200, 255), ZIndex = 10 }, 24, 2.5)
			TS:Create(zn, TweenInfo.new(0.9, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Rotation = -2 }):Play()
		end
		guzikiIle[ile] = b
		b.Activated:Connect(function()
			M._otworz(ile, false)
		end)
	end
	local guzikFree = L.zielonyGuzik(strona, "OPEN FREE", { Name = "Darmowa", AnchorPoint = SRODEK, Position = P(1004, 878), Size = rozm(420, 72), ZIndex = 6 }, 38)
	-- darmowa sakwa „woła” gracza: przycisk lekko pulsuje
	local tFree = TS:Create(guzikFree, INFO_FREE, { Size = rozm(444, 76) })
	tFree:Play()
	guzikFree.Activated:Connect(function()
		M._otworz(1, true)
	end)
	local wskazowka = Rama.tresc(strona, "Guardians drop free pouches!", { AnchorPoint = SRODEK, Position = P(1004, 878), Size = rozm(560, 28),
		TextColor3 = Color3.fromRGB(225, 210, 255), ZIndex = 6 }, 24)

	------------------------------------------------------------ prawa strona: szanse i zasady
	local function karta(y0: number, y1: number, naglowek: string): GuiObject
		L.bialaKarta(strona, { Position = P(1364, y0), Size = rozm(350, y1 - y0), ZIndex = 4 })
		return L.pigulkaNaglowka(strona, naglowek, { AnchorPoint = SRODEK, Position = P(1539, y0 - 6), Size = rozm(230, 46), ZIndex = 6 }, 24)
	end
	local naglowkiKart = { karta(262, 560, "CHANCES") } -- Karol 18.12 (zadanie: Biżuteria na telefonie): dla układu telefonu
	local wierszeSzans = {}
	local pigulkiSzans = {}
	for i, r in ipairs(RZ) do
		local y = 316 + (i - 1) * 50
		pigulkiSzans[r] = L.pigulkaKolor(strona, string.upper(r), kolorRz(r), { AnchorPoint = SRODEK, Position = P(1474, y), Size = rozm(170, 38), ZIndex = 5 }, 18)
		wierszeSzans[r] = Rama.napis(strona, "", { AnchorPoint = Vector2.new(1, 0.5), Position = P(1690, y), Size = rozm(120, 36),
			TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = GRANAT, ZIndex = 5 }, 30, 0)
	end
	table.insert(naglowkiKart, karta(602, 920, "RULES"))
	local zasady = {
		{ "x10: pay 9, 1 EPIC+ guaranteed", Color3.fromRGB(150, 80, 220) },
		{ "Same jewel = merge +1 (max +5)", GRANAT },
		{ "Every + adds 10% to its stats", GRANAT },
		{ "New lands add stronger jewels", GRANAT },
	}
	-- 14.12.2026 (#18.1: „napisy w RULES ściśnięte i różnej wielkości”): jedna stała wielkość (bez TextScaled), wiersze
	-- rozłożone na całą kartę; Rybki gracza zniknęły z karty — są w liczniku przed X (uwaga #37)
	local zasadyLbl = {}
	for i, z in ipairs(zasady) do
		zasadyLbl[i] = Rama.tresc(strona, z[1], { AnchorPoint = SRODEK, Position = P(1539, 670 + (i - 1) * 70), Size = rozm(330, 66), TextWrapped = true,
			TextScaled = false, TextSize = 24, TextColor3 = z[2], ZIndex = 5 }, 24)
	end
	local rybkiLbl = Rama.napis(strona, "", { Visible = false }, 38, 3)

	------------------------------------------------------------ rysowanie
	local function procent(p: number): string
		return if p >= 10 or p == math.floor(p) then string.format("%d%%", math.floor(p + 0.5)) else string.format("%.1f%%", p)
	end
	local function egzemplarzeSztuki(id: string): { any }
		local out = {}
		for _, e in ipairs(stan and stan.egzemplarze or {}) do
			if e.id == id then
				table.insert(out, e)
			end
		end
		table.sort(out, function(a, b)
			if a.zalozony ~= b.zalozony then
				return a.zalozony
			end
			return (a.plus or 0) > (b.plus or 0)
		end)
		return out
	end
	local function cena(ile: number): number
		local platne = stan and stan.placone and stan.placone[tostring(ile)] or ile
		return (stan and stan.sakwa and stan.sakwa.cena or 0) * platne
	end

	function M._rysujKolekcje()
		for _, c in ipairs(lista:GetChildren()) do
			if c:IsA("GuiObject") then
				c:Destroy()
			end
		end
		for f, b in pairs(filtry) do
			b.Image = if f == filtr then Kit.Questy.ZakladkaZolta[1] else Kit.Questy.ZakladkaNiebieska[1]
		end
		if not stan then
			return
		end
		local znalezione, n = 0, 0
		for idx, s in ipairs(stan.katalog or {}) do
			if s.odkryty then
				znalezione += 1
			end
			if filtr ~= "ALL" and s.typ ~= filtr then
				continue
			end
			n += 1
			local egz = egzemplarzeSztuki(s.id)
			local b = new("TextButton", { Name = s.id, Text = "", AutoButtonColor = false, BackgroundTransparency = 1,
				LayoutOrder = (KOLEJ_RZ[s.rzadkosc] or 0) * 1000 + idx, ZIndex = 5 }, lista) -- Paweł 23.12: od Common do Unique
			local f = L.ramkaPrzedmiotu(b, s.rzadkosc, Color3.new(), Ikony.Przedmioty[s.id], { Size = UDim2.fromScale(1, 1), ZIndex = 5 })
			-- Karol 18.12 (zadanie: Biżuteria na telefonie): na telefonie napisy kafla stałym rozmiarem (≥ 11 px ekranu)
			local function naTel(l: TextLabel, px: number, w: number, h: number)
				if telUklad then
					l.TextScaled, l.TextSize, l.Size = false, px, rozm(w, h)
				end
			end
			if not s.odkryty then
				local ik = f:FindFirstChild("Ikona") :: ImageLabel
				ik.ImageColor3 = Color3.fromRGB(40, 46, 70)
				ik.ImageTransparency = 0.25
				naTel(Rama.napis(f, "?", { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.52), Size = UDim2.fromScale(0.5, 0.5), ZIndex = 8 }, 44, 3),
					52, 60, 60)
			end
			local naj = egz[1]
			local maxPlus = 0
			local zal = false
			for _, e in ipairs(egz) do
				maxPlus = math.max(maxPlus, e.plus or 0)
				zal = zal or e.zalozony
			end
			if maxPlus > 0 then
				naTel(Rama.napis(f, "+" .. maxPlus, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -4, 0, 2), Size = UDim2.fromScale(0.5, 0.3),
					TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = Color3.fromRGB(120, 255, 140), ZIndex = 9 }, 26, 2.5), 38, 70, 42)
			end
			if #egz > 1 then
				naTel(Rama.napis(f, "x" .. #egz, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 6, 1, -2), Size = UDim2.fromScale(0.4, 0.28),
					TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 9 }, 22, 2), 36, 64, 40)
			end
			if zal then
				new("ImageLabel", { BackgroundTransparency = 1, Image = Kit.Ikona.Ptaszek, ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(1, 1),
					Position = UDim2.new(1, -2, 1, -2), Size = UDim2.fromScale(0.34, 0.34), ZIndex = 9 }, f)
			end
			Rama.sprezyna(b)
			b.Activated:Connect(function()
				L.sound("tick", 0.3, 1.2)
				M._karta(s, naj)
			end)
		end
		for k = n + 1, math.max(12, n) do
			new("ImageLabel", { BackgroundTransparency = 1, Image = KZ.Kafel[1], ScaleType = Enum.ScaleType.Fit, LayoutOrder = 100000 + k, ZIndex = 5 }, lista)
		end
		stopkaLbl.Text = string.format("FOUND %d / %d", znalezione, #(stan.katalog or {}))
	end

	function M._rysujSrodek(pop: boolean?)
		local S = stan and stan.sakwa or {}
		-- ikona i barwa poświaty: sakwa najwyższej odblokowanej krainy (pula rośnie z krainami)
		local naj = S.najwyzsza or "las"
		sakwa.Image = Ikony.Sakwy[naj] or Ikony.Sakwy.las or ""
		if pop then
			sakwaSkala.Scale = 0.7
			TS:Create(sakwaSkala, L.POP, { Scale = 1 }):Play()
		end
		nazwaSakwy.Text = string.upper(S.nazwa or "Jewel Pouch")
		local darm = S.darmowe or 0
		local otwarte, warunek = {}, ""
		for _, k in ipairs(S.krainy or {}) do
			if k.odblokowana then
				table.insert(otwarte, string.upper(k.nazwa or k.id))
			elseif warunek == "" and k.warunek then
				warunek = k.warunek .. " to add " .. string.upper(k.nazwa or k.id) .. " jewels"
			end
		end
		pulaLbl.Text = if #otwarte > 0 then "JEWELS FROM: " .. table.concat(otwarte, " + ") else ""
		warunekLbl.Text = warunek
		warunekLbl.Visible = warunek ~= ""
		local tonKrainy = { las = Color3.fromRGB(170, 255, 150), bagno = Color3.fromRGB(150, 230, 210), dzungla = Color3.fromRGB(255, 220, 120),
			pustynia = Color3.fromRGB(255, 198, 90), -- Karol 18.12 (zadanie: biżuteria Pustyni): piaskowe złoto
			gory = Color3.fromRGB(190, 200, 255) } -- 21.12.2026 (biżuteria Gór): chłodny liliowy śnieg
		poswiata.ImageColor3 = tonKrainy[naj] or BIALY
		local rybki = stan and stan.rybki or 0
		for ile, b in pairs(guzikiIle) do
			local c = cena(ile);
			(b:FindFirstChild("Cena") :: TextLabel).Text = Liczby.skrot(c)
			b.ImageColor3 = if rybki >= c then BIALY else Color3.fromRGB(190, 195, 205)
		end
		guzikFree.Visible = darm > 0;
		(guzikFree:FindFirstChild("Napis") :: TextLabel).Text = "OPEN FREE (" .. darm .. ")"
		wskazowka.Visible = darm == 0
		rybkiLbl.Text = Liczby.skrot(rybki)
	end

	local function rysujSzanse()
		for _, s in ipairs(stan and stan.szanse or {}) do
			local l = wierszeSzans[s.rzadkosc]
			if l then
				l.Text = procent(s.procent)
			end
		end
	end

	function M.odswiez()
		local w = wolaj("stan")
		if w.ok then
			stan = w
			-- ta sama prawda w oknie EQ: nowa sztuka od razu w zakładce JEWELRY, EQUIP z karty — w slocie
			if BizEq then
				BizEq.zeStanu(w)
			end
		elseif w.tekst then
			say(w.tekst)
		end
		M._rysujKolekcje()
		M._rysujSrodek(false)
		rysujSzanse()
	end

	------------------------------------------------------------ karta sztuki: egzemplarze, statystyki, EQUIP
	--[[
		Paweł 12.12.2026: statystyki biżuterii „1:1 jak w przedmiotach” — plakietka oceny (F…SSS, arkusz kuźni) przed
		skrótem, liczba, premia z łączenia w nawiasie (kanon notatki biżuterii: osobna premia, nie wyższa ocena) i ikonka
		statystyki po liczbie (ten sam arkusz co podpowiedź EQ: PodpowiedzPrzedmiotu.wygladStatystyki).
		grupaStatu(rodzic, st, px, kolejnosc) dokłada do rodzica z UIListLayout jedną grupę: [ocena] STR 12 [ikona] (+2)
		(Paweł 13.12: „plusik za ikoną”).
	]]
	local function grupaStatu(rodzic: Instance, st: any, px: number, kolejnosc: number)
		local g = new("Frame", { BackgroundTransparency = 1, AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, px * 1.3),
			LayoutOrder = kolejnosc, ZIndex = 56 }, rodzic)
		new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center,
			Padding = UDim.new(0, math.floor(px * 0.18)), SortOrder = Enum.SortOrder.LayoutOrder }, g)
		local pl = KZ.Ocena and KZ.Ocena[st.ocena or ""]
		if pl then
			local h = px * 1.15
			new("ImageLabel", { BackgroundTransparency = 1, Image = pl[1], ScaleType = Enum.ScaleType.Fit, LayoutOrder = 1,
				Size = UDim2.fromOffset(math.floor(h * pl[2] / pl[3]), math.floor(h)), ZIndex = 56 }, g)
		end
		local function tekst(t: string, kolor: Color3, font: Font, obrys: number, nr: number)
			local l = Rama.napis(g, t, { FontFace = font, TextScaled = false, TextSize = px, AutomaticSize = Enum.AutomaticSize.X,
				Size = UDim2.fromOffset(0, px * 1.2), TextColor3 = kolor, LayoutOrder = nr, ZIndex = 56 }, px, obrys)
			return l
		end
		tekst(tostring(st.s), GRANAT, Rama.FREDOKA, 0, 2)
		tekst(Liczby.skrot(st.wartosc or 0), BIALY, Rama.LG, math.max(1.5, px * 0.08), 3)
		if (st.plus or 0) > 0 then
			tekst("(+" .. Liczby.skrot(st.plus) .. ")", Color3.fromRGB(98, 208, 110), Rama.LG, math.max(1.5, px * 0.08), 6) -- za ikonką
		end
		local wy = Podp and Podp.wygladStatystyki and Podp.wygladStatystyki(STAT_ID[st.s or ""] or "")
		if wy and wy.obraz then
			new("ImageLabel", { BackgroundTransparency = 1, Image = wy.obraz, ImageRectOffset = wy.wycinek, ImageRectSize = wy.rozmiar,
				ScaleType = Enum.ScaleType.Fit, LayoutOrder = 5, Size = UDim2.fromOffset(math.floor(px * 1.1), math.floor(px * 1.1)), ZIndex = 56 }, g)
		end
	end
	-- pasek grup statystyk (wiersz egzemplarza, plansza wyników): poziomo, z zawijaniem, gdy się nie mieści
	local function pasekStatow(rodzic: Instance, staty: { any }, px: number, props: { [string]: any }, srodek: boolean?): Frame
		local f = new("Frame", { BackgroundTransparency = 1, ZIndex = 55 }, rodzic)
		for k, v in pairs(props) do
			(f :: any)[k] = v
		end
		new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, Wraps = true, VerticalAlignment = Enum.VerticalAlignment.Center,
			HorizontalAlignment = if srodek then Enum.HorizontalAlignment.Center else Enum.HorizontalAlignment.Left,
			Padding = UDim.new(0, math.floor(px * 0.7)), SortOrder = Enum.SortOrder.LayoutOrder }, f)
		for i, st in ipairs(staty) do
			grupaStatu(f, st, px, i)
		end
		return f
	end
	-- karta wyniku (OknaLosowania.karta): jeden wiersz na statystykę, zbudowany tak samo
	local function linieStatystyk(e: any): { any }
		local out = {}
		for _, st in ipairs(e.statystyki or {}) do
			table.insert(out, { zbuduj = function(row: Frame, h: number)
				pasekStatow(row, { st }, math.floor(h * 0.8), { Size = UDim2.fromScale(1, 1) }, true)
			end })
		end
		return out
	end

	function M._karta(s: any, _naj: any)
		local egz = egzemplarzeSztuki(s.id)
		local W, H = 1100, 760
		-- Karol 18.12 (zadanie: karta klejnotu na telefonie): na telefonie okienko 1240 × 640 (skala ok. 0,46 na Galaxy
		-- A06 zamiast 0,31) — lewa karta sztuki niższa, prawa z egzemplarzami szersza; większe pigułki rzadkości i krainy,
		-- statystyki, opis premii, EQUIP 180 × 86 (≥ 32 px ekranu) i grubszy pasek przewijania. Komputer bez zmian.
		local tel = L.telefon()
		if tel then
			W, H = 1240, 640
		end
		local KH = if tel then 504 else 580 -- wysokość obu kart
		local LC = if tel then 234 else 224 -- środek lewej kolumny
		local RX, RW = if tel then 460 else 440, if tel then 746 else 626 -- prawa karta
		local dim, plyta = L.okienko(scena, W, H, { tytul = string.upper(NAZWA_TYPU[s.typ] or s.typ), przezroczysta = true })
		local kol = kolorRz(s.rzadkosc)
		-- lewa kolumna: sztuka
		L.bialaKarta(plyta, { Position = UDim2.fromOffset(34, 80), Size = rozm(if tel then 400 else 380, KH), ZIndex = 52 })
		local promienie = new("ImageLabel", { BackgroundTransparency = 1, Image = KZ.Promienie[1], ImageColor3 = kol:Lerp(BIALY, 0.3), ImageTransparency = 0.45,
			AnchorPoint = SRODEK, Position = UDim2.fromOffset(LC, if tel then 210 else 240), Size = if tel then rozm(290, 290) else rozm(330, 330), ZIndex = 52 }, plyta)
		TS:Create(promienie, TweenInfo.new(14, Enum.EasingStyle.Linear, Enum.EasingDirection.InOut, -1), { Rotation = 360 }):Play()
		local f = L.ramkaPrzedmiotu(plyta, s.rzadkosc, kol, Ikony.Przedmioty[s.id], { AnchorPoint = SRODEK, Position = UDim2.fromOffset(LC, if tel then 210 else 240),
			Size = if tel then rozm(190, 190) else rozm(220, 220), ZIndex = 53 })
		if not s.odkryty then
			local ik = f:FindFirstChild("Ikona") :: ImageLabel
			ik.ImageColor3 = Color3.fromRGB(40, 46, 70)
		end
		Rama.napis(plyta, if s.odkryty then s.nazwa else "???", { AnchorPoint = SRODEK, Position = UDim2.fromOffset(LC, if tel then 340 else 392),
			Size = rozm(if tel then 370 else 350, 50), TextColor3 = if s.rzadkosc == "common" then BIALY else kol:Lerp(BIALY, 0.15), ZIndex = 53 }, 40, 3.5)
		L.pigulkaKolor(plyta, string.upper(s.rzadkosc), kol, { AnchorPoint = SRODEK, Position = UDim2.fromOffset(LC, if tel then 392 else 442),
			Size = if tel then rozm(240, 46) else rozm(200, 36), ZIndex = 53 }, if tel then 30 else 18)
		local staty = table.concat(s.stat or {}, "  ·  ")
		Rama.tresc(plyta, staty, { AnchorPoint = SRODEK, Position = UDim2.fromOffset(LC, if tel then 440 else 494), Size = rozm(if tel then 370 else 340, if tel then 36 else 30),
			TextColor3 = GRANAT, ZIndex = 53 }, if tel then 30 else 26)
		if s.premia then
			Rama.tresc(plyta, s.premia.tekst .. (if s.premia.aktywna then "" else "  (soon)"), { AnchorPoint = SRODEK,
				Position = UDim2.fromOffset(LC, if tel then 520 else 556), Size = rozm(if tel then 370 else 340, if tel then 76 else 60), TextWrapped = true,
				TextColor3 = if s.premia.aktywna then Color3.fromRGB(40, 150, 60) else NIEB, ZIndex = 53 }, if tel then 28 else 22)
		end
		-- prawa kolumna: egzemplarze
		L.bialaKarta(plyta, { Position = UDim2.fromOffset(RX, 80), Size = rozm(RW, KH), ZIndex = 52 })
		L.pigulkaNaglowka(plyta, "YOUR COPIES", { AnchorPoint = SRODEK, Position = UDim2.fromOffset(RX + RW / 2, 78),
			Size = if tel then rozm(330, 54) else rozm(260, 46), ZIndex = 54 }, if tel then 30 else 24)
		if #egz == 0 then
			Rama.tresc(plyta, if s.odkryty then "You merged or lost all copies." else "Not found yet.\nOpen pouches to find it!",
				{ AnchorPoint = SRODEK, Position = UDim2.fromOffset(RX + RW / 2, if tel then 330 else 360), Size = rozm(560, 120), TextWrapped = true, TextColor3 = GRANAT,
					ZIndex = 53 }, 30)
		end
		local sc = new("ScrollingFrame", { BackgroundTransparency = 1, BorderSizePixel = 0, Position = UDim2.fromOffset(RX + 16, 116),
			Size = if tel then rozm(RW - 28, KH - 48) else rozm(594, 530), CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y,
			ScrollBarThickness = if tel then 14 else 6, ScrollBarImageColor3 = NIEB, ZIndex = 53 }, plyta)
		new("UIListLayout", { Padding = UDim.new(0, 10), SortOrder = Enum.SortOrder.LayoutOrder }, sc)
		local WR = KZ.Wiersz
		for i, e in ipairs(egz) do
			local rzad = Rama.plytka(sc, WR, { LayoutOrder = i, Size = if tel then rozm(RW - 48, 132) else rozm(580, 120), ZIndex = 54 }, 44, 0.5)
			L.pigulkaKolor(rzad, nazwaKrainy(e.kraina), Color3.fromRGB(110, 190, 120),
				{ AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 22, 0, if tel then 32 else 30), Size = if tel then rozm(190, 44) else rozm(130, 32),
					ZIndex = 55 }, if tel then 28 else 16)
			if (e.plus or 0) > 0 then
				Rama.napis(rzad, "+" .. e.plus, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, if tel then 224 else 164, 0, if tel then 32 else 30),
					Size = rozm(70, 34), TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = Color3.fromRGB(90, 220, 110), ZIndex = 55 }, 32, 2.5)
			end
			local ileSt = #(e.statystyki or {})
			local pxSt = if ileSt >= 3 then 22 elseif ileSt == 2 then 28 else 36
			if tel then
				pxSt = if ileSt >= 3 then 27 elseif ileSt == 2 then 30 else 36
			end
			pasekStatow(rzad, e.statystyki or {}, pxSt, { AnchorPoint = Vector2.new(0, 0.5),
				Position = UDim2.new(0, 22, 0, if tel then 92 elseif ileSt >= 3 then 84 else 80),
				Size = if tel then rozm(RW - 280, if ileSt >= 3 then 76 else 52) else rozm(392, if ileSt >= 3 then 68 else 48) })
			local g = L.zielonyGuzik(rzad, if e.zalozony then "UNEQUIP" else "EQUIP", { AnchorPoint = SRODEK, Position = UDim2.new(1, if tel then -110 else -96, 0.5, 0),
				Size = if tel then rozm(190, 88) else rozm(160, 64), ZIndex = 55 }, if tel then 34 else 28)
			if e.zalozony then
				g.ImageColor3 = Color3.fromRGB(255, 170, 120)
			end
			g.Activated:Connect(function()
				local w = wolaj(if e.zalozony then "zdejmij" else "zaloz", e.uid)
				if not w.ok then
					return say(w.tekst or "Something went wrong.")
				end
				L.sound("tick", 0.35, 1.4)
				dim:Destroy()
				M.odswiez()
				say(if e.zalozony then "Unequipped" else "Equipped!")
			end)
		end
		Rama.tresc(plyta, "TAP ANYWHERE TO CLOSE", { AnchorPoint = SRODEK, Position = UDim2.fromOffset(W / 2, if tel then H - 32 else H - 58),
			Size = if tel then rozm(560, 38) else rozm(420, 26), TextColor3 = NIEB, ZIndex = 52 }, if tel then 30 else 22)
		dim.Activated:Connect(function()
			dim:Destroy()
		end)
	end

	-- Karol 18.12 (zadanie: karta klejnotu na telefonie): karta sztuki z największą liczbą egzemplarzy (albo pierwszej
	-- z katalogu) bez klikania — woła ją OknoMiejsca „bizuteria_karta” (próba okienek na telefonie)
	function M._probaKarty()
		if not stan then
			M.odswiez()
		end
		local wybrana, ile = nil, -1
		for _, s in ipairs(stan and stan.katalog or {}) do
			local n = #egzemplarzeSztuki(s.id)
			if n > ile then
				wybrana, ile = s, n
			end
		end
		if wybrana then
			M._karta(wybrana, nil)
		end
	end

	------------------------------------------------------------ otwieranie: scenka sakwy i wyniki
	local function najlepsza(wyniki: { any }): any
		local naj = wyniki[1]
		for _, x in ipairs(wyniki) do
			if (STOPIEN[x.rzadkosc] or 0) > (STOPIEN[naj.rzadkosc] or 0) then
				naj = x
			end
		end
		return naj
	end

	-- 2D scenka sakwy (jak klucze w swiat/bizuteria_scenka: spadek, zgniecenie, drżenie, poświata, wybuch)
	local function scenkaSakwy(kr: string, kolor: Color3, stopien: number, gotowe: () -> ())
		local tlo = new("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(20, 10, 40), BackgroundTransparency = 1,
			BorderSizePixel = 0, ZIndex = 40 }, scena)
		TS:Create(tlo, TweenInfo.new(0.3), { BackgroundTransparency = 0.35 }):Play()
		local SR = UDim2.fromScale(0.5, 0.52)
		local blask = new("ImageLabel", { BackgroundTransparency = 1, Image = KZ.Promienie[1], ImageColor3 = Color3.fromRGB(255, 240, 200), ImageTransparency = 1,
			AnchorPoint = SRODEK, Position = SR, Size = UDim2.fromScale(0.5, 0.5), SizeConstraint = Enum.SizeConstraint.RelativeYY, ZIndex = 41 }, tlo)
		local worek = new("ImageLabel", { BackgroundTransparency = 1, Image = Ikony.Sakwy[kr] or "", ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0.5, 1),
			Position = UDim2.fromScale(0.5, -0.1), Size = UDim2.fromScale(0.36, 0.36), SizeConstraint = Enum.SizeConstraint.RelativeYY, ZIndex = 42 }, tlo)
		local DOL = UDim2.fromScale(0.5, 0.7)
		L.sound("charge", 0.25, 0.9)
		-- spadek z odbiciem i zgnieceniem przy lądowaniu
		TS:Create(worek, TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Position = DOL }):Play()
		task.wait(0.45)
		L.sound("hit", 0.35, 0.8)
		TS:Create(worek, TweenInfo.new(0.09), { Size = UDim2.fromScale(0.43, 0.29) }):Play()
		task.wait(0.09)
		TS:Create(worek, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = UDim2.fromScale(0.36, 0.36) }):Play()
		task.wait(0.4)
		-- trzy coraz mocniejsze drżenia; poświata przechodzi przez barwy rzadkości aż do najlepszej
		local etapy = math.max(1, math.min(stopien, 3))
		for i = 1, 3 do
			local kat = 6 + i * 4
			local r = RZ[math.min(i + (if stopien >= 4 then 1 else 0), stopien)]
			local kol = if i >= etapy then kolor else kolorRz(r)
			blask.ImageColor3 = kol
			TS:Create(blask, TweenInfo.new(0.25), { ImageTransparency = 0.6 - i * 0.12, Size = UDim2.fromScale(0.42 + i * 0.1, 0.42 + i * 0.1) }):Play()
			L.sound("tick", 0.3, 0.9 + i * 0.15)
			for _ = 1, 2 + i do
				TS:Create(worek, TweenInfo.new(0.05), { Rotation = kat }):Play()
				task.wait(0.05)
				TS:Create(worek, TweenInfo.new(0.05), { Rotation = -kat }):Play()
				task.wait(0.05)
			end
			TS:Create(worek, TweenInfo.new(0.08), { Rotation = 0, Size = UDim2.fromScale(0.36 + i * 0.015, 0.36 - i * 0.01) }):Play()
			task.wait(0.32 - i * 0.05)
		end
		TS:Create(blask, TweenInfo.new(4, Enum.EasingStyle.Linear), { Rotation = 90 }):Play()
		-- napęcznienie i wybuch
		TS:Create(worek, TweenInfo.new(0.22, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Size = UDim2.fromScale(0.5, 0.46) }):Play()
		task.wait(0.22)
		L.sound("boom", 0.35, 1.1)
		L.rzadkieTrafienie(scena, kolor, ({ "", "", "EPIC!", "LEGENDARY!", "UNIQUE!" })[stopien] or "", stopien, false)
		TS:Create(worek, TweenInfo.new(0.25), { ImageTransparency = 1, Size = UDim2.fromScale(0.7, 0.62) }):Play()
		TS:Create(blask, TweenInfo.new(0.6), { ImageTransparency = 1, Size = UDim2.fromScale(1.1, 1.1) }):Play()
		task.wait(stopien >= 3 and 1.0 or 0.4)
		gotowe()
		TS:Create(tlo, TweenInfo.new(0.3), { BackgroundTransparency = 1 }):Play()
		task.delay(0.35, function()
			tlo:Destroy()
		end)
	end

	local function podtytul(x: any): string
		if x.polaczono then
			if (x.zwrot or 0) > 0 then
				return "MAXED  -  +" .. Liczby.skrot(x.zwrot) .. " FISH BACK"
			end
			return "MERGED  -  NOW +" .. (x.plus or 0)
		end
		return string.upper(x.rzadkosc) .. "  -  " .. nazwaKrainy(x.kraina)
	end

	-- plansza wszystkich sztuk z otwarcia x2–x10: pojawiają się po kolei, najlepsze z promieniami
	local planszaTel -- Karol 18.12 (zadanie: wynik sakwy na telefonie): układ telefonu planszy (niżej)
	local function plansza(wyniki: { any }, koniec: () -> ())
		if L.telefon() then
			return planszaTel(wyniki, koniec)
		end
		local n = #wyniki
		local kol = math.min(5, n)
		local wierszy = math.ceil(n / kol)
		local K, ODST = 190, 30
		local W = kol * K + (kol - 1) * ODST + 120
		local POD = 104 -- miejsce pod ramką: nazwa i do dwóch rzędów statystyk (22.12: statystyki 21 px zamiast 16)
		local H = wierszy * (K + POD) + 236
		local dim, plyta = L.okienko(scena, W, H, { tytul = "YOU GOT", przezroczysta = true })
		for i, x in ipairs(wyniki) do
			local c, w = (i - 1) % kol, (i - 1) // kol
			local cx = 60 + K / 2 + c * (K + ODST)
			local cy = 110 + K / 2 + w * (K + POD)
			local kolor = kolorRz(x.rzadkosc)
			task.delay(0.12 * i, function()
				if not plyta.Parent then
					return
				end
				if (STOPIEN[x.rzadkosc] or 0) >= 3 then
					local pr = new("ImageLabel", { BackgroundTransparency = 1, Image = KZ.Promienie[1], ImageColor3 = kolor, ImageTransparency = 0.05,
						AnchorPoint = SRODEK, Position = UDim2.fromOffset(cx, cy), Size = rozm(K * 1.45, K * 1.45), ZIndex = 52 }, plyta)
					TS:Create(pr, TweenInfo.new(10, Enum.EasingStyle.Linear, Enum.EasingDirection.InOut, -1), { Rotation = 360 }):Play()
				end
				local f = L.ramkaPrzedmiotu(plyta, x.rzadkosc, kolor, Ikony.Przedmioty[x.id], { AnchorPoint = SRODEK, Position = UDim2.fromOffset(cx, cy),
					Size = rozm(K, K), ZIndex = 53 })
				local s = new("UIScale", { Scale = 0.2 }, f)
				TS:Create(s, L.POP, { Scale = 1 }):Play()
				L.sound("tick", 0.3, 0.9 + 0.1 * (STOPIEN[x.rzadkosc] or 1))
				if x.nowy then
					local N = KZ.Naklejka
					local zn = new("ImageLabel", { BackgroundTransparency = 1, Image = N[1], ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK,
						Position = UDim2.new(0.86, 0, 0.06, 0), Size = rozm(104, 68), Rotation = 6, ZIndex = 56 }, f)
					Rama.napis(zn, "NEW!", { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.fromScale(0.72, 0.5), Rotation = 6, ZIndex = 57 }, 26, 2.5)
				elseif x.polaczono then
					Rama.napis(f, if (x.zwrot or 0) > 0 then "MAX" else "+" .. (x.plus or 0), { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -6, 0, 4),
						Size = UDim2.fromScale(0.6, 0.28), TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = Color3.fromRGB(120, 255, 140), ZIndex = 57 }, 32, 3)
				end
				Rama.napis(plyta, x.nazwa, { AnchorPoint = SRODEK, Position = UDim2.fromOffset(cx, cy + K / 2 + 22), Size = rozm(K + 24, 30),
					TextColor3 = if x.rzadkosc == "common" then BIALY else kolor:Lerp(BIALY, 0.15), ZIndex = 53 }, 24, 2.5)
				pasekStatow(plyta, x.statystyki or {}, 21, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromOffset(cx, cy + K / 2 + 40),
					Size = rozm(K + 30, 58) }, true)
			end)
		end
		local ok = L.zielonyGuzik(plyta, "OK", { AnchorPoint = SRODEK, Position = UDim2.fromOffset(W / 2, H - 70), Size = rozm(250, 82), ZIndex = 55 }, 48)
		ok.Activated:Connect(function()
			dim:Destroy()
			koniec()
		end)
	end
	-- Karol 18.12 (zadanie: wynik sakwy na telefonie): na telefonie plansza x2–x10 jako lista wierszy (do 5 w kolumnie,
	-- przy więcej niż 5 sztukach dwie kolumny): ramka sztuki z lewej, w górnej linii nazwa i NEW! / +n / MAX, w dolnej
	-- statystyki jednym rzędem; okienko 1440 × 640 (albo 780 × 640) ma skalę ok. 0,46 na Galaxy A06, więc napisy mają
	-- ≥ 12 px ekranu, a OK ≥ 32 px. Kolejność pojawiania się i promienie najlepszych jak na komputerze.
	planszaTel = function(wyniki: { any }, koniec: () -> ())
		local n = #wyniki
		local kolumn = if n > 5 then 2 else 1
		local wierszy = math.ceil(n / kolumn)
		local KW, WH = 660, math.min(90, 430 / math.max(1, wierszy)) -- szerokość i wysokość wiersza
		local W, H = 60 + kolumn * KW + (kolumn - 1) * 40, 640
		local dim, plyta = L.okienko(scena, W, H, { tytul = "YOU GOT", przezroczysta = true })
		for i, x in ipairs(wyniki) do
			local c, w = (i - 1) // wierszy, (i - 1) % wierszy
			local x0 = 30 + c * (KW + 40)
			local y0 = 88 + w * WH
			local kolor = kolorRz(x.rzadkosc)
			local bok = WH - 10
			task.delay(0.12 * i, function()
				if not plyta.Parent then
					return
				end
				local cx, cy = x0 + bok / 2, y0 + WH / 2
				if (STOPIEN[x.rzadkosc] or 0) >= 3 then
					local pr = new("ImageLabel", { BackgroundTransparency = 1, Image = KZ.Promienie[1], ImageColor3 = kolor, ImageTransparency = 0.05,
						AnchorPoint = SRODEK, Position = UDim2.fromOffset(cx, cy), Size = rozm(bok * 1.5, bok * 1.5), ZIndex = 52 }, plyta)
					TS:Create(pr, TweenInfo.new(10, Enum.EasingStyle.Linear, Enum.EasingDirection.InOut, -1), { Rotation = 360 }):Play()
				end
				local f = L.ramkaPrzedmiotu(plyta, x.rzadkosc, kolor, Ikony.Przedmioty[x.id], { AnchorPoint = SRODEK, Position = UDim2.fromOffset(cx, cy),
					Size = rozm(bok, bok), ZIndex = 53 })
				local s = new("UIScale", { Scale = 0.2 }, f)
				TS:Create(s, L.POP, { Scale = 1 }):Play()
				L.sound("tick", 0.3, 0.9 + 0.1 * (STOPIEN[x.rzadkosc] or 1))
				local tx = x0 + bok + 16
				local znak = if x.nowy then "NEW!" elseif x.polaczono then (if (x.zwrot or 0) > 0 then "MAX" else "+" .. (x.plus or 0)) else nil
				Rama.napis(plyta, x.nazwa, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromOffset(tx, y0 + WH * 0.3), Size = rozm(KW - bok - 130, 38),
					TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = if x.rzadkosc == "common" then BIALY else kolor:Lerp(BIALY, 0.15), ZIndex = 53 }, 32, 3)
				if znak then
					Rama.napis(plyta, znak, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.fromOffset(x0 + KW, y0 + WH * 0.3), Size = rozm(104, 38),
						TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = Color3.fromRGB(120, 255, 140), Rotation = if x.nowy then 4 else 0, ZIndex = 54 }, 32, 3)
				end
				pasekStatow(plyta, x.statystyki or {}, 27, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromOffset(tx, y0 + WH * 0.72),
					Size = rozm(KW - bok - 16, 36) })
			end)
		end
		local ok = L.zielonyGuzik(plyta, "OK", { AnchorPoint = SRODEK, Position = UDim2.fromOffset(W / 2, H - 66), Size = rozm(250, 86), ZIndex = 55 }, 48)
		ok.Activated:Connect(function()
			dim:Destroy()
			koniec()
		end)
	end

	function M._otworz(ile: number, darmowa: boolean)
		if ctx.zajete() then
			return
		end
		ctx.ustawZajete(true)
		local w = if darmowa then wolaj("darmowa") else wolaj("otworz", ile)
		if not w.ok then
			ctx.ustawZajete(false)
			return say(w.tekst or "Something went wrong.")
		end
		local wyniki = w.wyniki or {}
		if #wyniki == 0 then
			ctx.ustawZajete(false)
			return M.odswiez()
		end
		local naj = najlepsza(wyniki)
		local kolor = kolorRz(naj.rzadkosc)
		local stopien = STOPIEN[naj.rzadkosc] or 1
		-- D-281 (Paweł 14.12: „losowy się wybierał z puli modeli”): model sakwy w scence losowany z trzech
		local kr = MODELE_SAKWY[losModelu:NextInteger(1, #MODELE_SAKWY)]
		ctx.pokazOkno(false)
		local function koniec()
			ctx.ustawZajete(false)
			ctx.pokazOkno(true)
			M.odswiez()
		end
		local function wynik(poKoncu: (() -> ())?)
			local function zamknij()
				if poKoncu then
					poKoncu()
				end
				koniec()
			end
			if #wyniki == 1 then
				local x = wyniki[1]
				L.karta(scena, nil, { ikona = Ikony.Przedmioty[x.id], nazwa = x.nazwa, podtytul = podtytul(x), kolor = kolorRz(x.rzadkosc),
					rzadkosc = x.rzadkosc, nowy = x.nowy, linie = linieStatystyk(x) }, zamknij)
			else
				plansza(wyniki, zamknij)
			end
		end
		-- scenka 3D na ladzie maga (ScenkaSakwy przez KinoLosowania); bez modelu albo lady — dawna scenka 2D
		local kolory = {}
		for i = 1, stopien do
			kolory[i] = kolorRz(RZ[i])
		end
		-- napisy rzadkości, błyski ekranu i konfetti robi sama scenka (ScenkaSakwy, warstwa SakwaEkran)
		local d3: any = { kraina = kr, stopien = stopien, kolor = kolor, kolory = kolory, ikona = Ikony.Przedmioty[naj.id],
			promienie = KZ.Promienie[1], gui = scena:FindFirstAncestorOfClass("ScreenGui"),
			skip = L.wolnoSkrocic("bizuteria") } -- Karol 30.12 (zadanie: skracanie animacji): przycisk SKIP w scence sakwy
		d3.gotowe = function()
			wynik(function()
				L.scenka("koniec", "bizuteria")
			end)
		end
		L.scenka("start", "bizuteria", d3)
		if d3.dziala then
			return
		end
		task.spawn(function()
			scenkaSakwy(kr, kolor, stopien, function()
				wynik(nil)
			end)
		end)
	end

	------------------------------------------------------------ Karol 18.12 (zadanie: Biżuteria na telefonie): układ na telefon
	-- Okno maleje na telefonie ok. 0,32 (Galaxy A06), więc napisy mają tu ≥ 36 px projektu (≥ 11 px ekranu), a przyciski
	-- ≥ 104 px (≥ 32 px ekranu). Lewy panel bez tytułu COLLECTION (tytuł okna mówi JEWELRY): filtry jako cztery duże
	-- pigułki 2 × 2, kafle kolekcji 124 px po trzy w rzędzie. Środek: pula i warunek następnej krainy w dwóch liniach,
	-- mniejsza sakwa, wyższe guziki x1–x10 z większą ceną, wyższy FREE. Prawa strona: większe pigułki szans, w RULES trzy
	-- zasady w dwóch liniach (czwarta, o nowych krainach, mówi to samo co warunek nad sakwą). Na komputerze bez zmian:
	-- T zapamiętuje pierwotne wartości i przywraca je, gdy ekran wróci do komputerowego.
	local T = OknoTelefon.nowy()
	local PX, MIN = OknoTelefon.PX, OknoTelefon.PX_MIN
	local KOLEJ_FILTROW = { "ALL", "Amulet", "Ring", "Trinket" }
	local function animacje(tel: boolean)
		tPoswiata:Cancel()
		tUnies:Cancel()
		tFree:Cancel()
		tPoswiata = TS:Create(poswiata, INFO_POSW, { ImageTransparency = 0.2, Size = if tel then rozm(260, 260) else rozm(370, 370) })
		tUnies = TS:Create(unies, INFO_UNIES, { Position = if tel then P(1004, 500) else P(1004, 458) })
		tFree = TS:Create(guzikFree, INFO_FREE, { Size = if tel then rozm(446, 104) else rozm(444, 76) })
		tPoswiata:Play()
		tUnies:Play()
		tFree:Play()
	end
	local function uklad(tel: boolean)
		if tel == telUklad then
			return
		end
		telUklad = tel
		T:przywroc()
		if tel then
			T.aktywny = true
			-- lewy panel: filtry 2 × 2 (206 × 104), studnia i kafle niżej, stopka szersza
			T:ustaw(tytulKolekcji, { Visible = false })
			for i, f in ipairs(KOLEJ_FILTROW) do
				local c, w = (i - 1) % 2, (i - 1) // 2
				T:ustaw(filtry[f], { Position = P(311 + c * 218, 299 + w * 114), Size = rozm(206, 104),
					SliceScale = 104 / Kit.Questy.ZakladkaNiebieska[3] })
				T:napis(filtryNapisy[f], 40, MIN, { Position = UDim2.fromScale(0.5, 0.48), Size = rozm(186, 60) })
			end
			T:ustaw(studnia, { Position = P(206, 472), Size = rozm(440, 390) })
			T:ustaw(lista, { Position = P(208, 476), Size = rozm(436, 382), ScrollBarThickness = 14 })
			T:ustaw(siatkaKolekcji, { CellSize = rozm(124, 124), CellPadding = rozm(10, 10) })
			T:ustaw(stopka, { Position = P(216, 872), Size = rozm(414, 52), SliceScale = 52 / KZ.Info[3] })
			T:napis(stopkaLbl, PX, MIN, { Size = rozm(384, 46) })
			-- środek: pula i warunek, sakwa, nazwa, guziki otwarcia, FREE
			T:napis(pulaLbl, PX, MIN, { Position = P(1004, 280), Size = rozm(620, 84), TextWrapped = true })
			T:napis(warunekLbl, PX, MIN, { Position = P(1004, 364), Size = rozm(620, 84), TextWrapped = true })
			T:ustaw(poswiata, { Position = P(1004, 510), Size = rozm(230, 230) })
			T:ustaw(unies, { Position = P(1004, 510), Size = rozm(180, 180) })
			T:napis(nazwaSakwy, 46, 40, { Position = P(1004, 630), Size = rozm(620, 52) })
			T:napis(podpisSakwy, PX, MIN, { Position = P(1004, 672), Size = rozm(600, 42) })
			for i, ile in ipairs({ 1, 2, 5, 10 }) do
				local b = guzikiIle[ile]
				T:ustaw(b, { Position = P(761 + (i - 1) * 162, 754), Size = rozm(158, 110) })
				T:napis(b:FindFirstChild("Napis"), 42, MIN, { Position = UDim2.fromScale(0.5, 0.3), Size = rozm(140, 50) })
				T:ustaw(b:FindFirstChild("Rybka"), { Position = UDim2.fromScale(0.17, 0.71), Size = rozm(38, 38) })
				T:napis(b:FindFirstChild("Cena"), PX, MIN, { Position = UDim2.fromScale(0.3, 0.71), Size = rozm(104, 46) })
			end
			T:ustaw(naklejkaX10, { Position = UDim2.new(0.6, 0, 0, -24), Size = rozm(140, 88) })
			T:napis(naklejkaNapis, PX, MIN, { Size = rozm(112, 48) })
			T:ustaw(guzikFree, { Position = P(1004, 882), Size = rozm(430, 98) })
			T:napis(guzikFree:FindFirstChild("Napis"), 42, MIN, { Size = rozm(380, 60) })
			T:napis(wskazowka, PX, MIN, { Position = P(1004, 882), Size = rozm(620, 46) })
			-- prawa strona: nagłówki kart, pigułki szans i liczby, trzy zasady
			for _, n in ipairs(naglowkiKart) do
				T:ustaw(n, { Size = rozm(260, 58) })
				T:napis(n:FindFirstChildOfClass("TextLabel"), PX, MIN, { Size = rozm(236, 50) })
			end
			for i, r in ipairs(RZ) do
				local y = 308 + (i - 1) * 50
				T:ustaw(pigulkiSzans[r], { Position = P(1491, y), Size = rozm(230, 46) })
				T:napis(pigulkiSzans[r]:FindFirstChild("Napis"), PX, MIN, { Size = rozm(216, 44) })
				T:napis(wierszeSzans[r], PX, MIN, { Position = P(1706, y), Size = rozm(100, 46) })
			end
			for i, l in ipairs(zasadyLbl) do
				if i <= 3 then
					T:napis(l, PX, MIN, { Position = P(1539, 676 + (i - 1) * 87), Size = rozm(330, 86) }) -- Karol 22.12: niżej (pierwsza zasada wchodziła pod nagłówek RULES)
				else
					T:ustaw(l, { Visible = false })
				end
			end
		end
		animacje(tel)
		M._rysujKolekcje() -- kafle z napisami w rozmiarze układu
	end

	return {
		strona = strona,
		uklad = uklad, -- Karol 18.12 (zadanie: Biżuteria na telefonie): uklad(telefon) przy otwarciu okna
		-- Karol 16.12 (D-292, „po przejściu z zakładki na zakładkę miga”): najpierw dane z serwera i rysunek, potem widok —
		-- wcześniej strona pokazywała się pusta/stara, a po chwili przerysowywała
		pokaz = function()
			M.odswiez()
			strona.Visible = true
		end,
		ukryj = function()
			strona.Visible = false
		end,
	}
end

return M
