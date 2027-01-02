--!strict
--[[
	PojedynkiClient — wyzwania między graczami, tablica honoru i okno tygodniowego rankingu (Paweł 1.01.2027, D-373).
	Zasady i liczby: Shared.PojedynkiDane, o wszystkim rozstrzyga serwer (src/server/Pojedynki).

	- „E” przy najbliższym graczu (Dane.ZASIEG) → wyzwanie. Nie w walce, scence i poradniku; gdy obok jest inna podpowiedź
	  (sprzedawca, jajko, potwór), pierwszeństwo ma ona — inaczej gracz stojący przy kowalu zasłaniałby kowala.
	- Karta wyzwania na dole ekranu: ACCEPT / NO THANKS i pasek czasu. Kto walczy albo ma otwartą scenkę, odmawia sam.
	- Walkę pokazuje ten sam odtwarzacz co przy potworach (TestWalki2/Moduly/OdtwarzaczWalki2, kontener Workspace/Pojedynki).
	- Tablica w miasteczku (MiasteczkoBazarGra/Tablica/Lico): HALL OF HONOR z pięcioma najlepszymi; E otwiera okno: lista
	  tygodnia, nagrody za miejsca, nagroda za zeszły tydzień. Gdy nagroda czeka, okno raz na wejście otwiera się samo.
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local TS = game:GetService("TweenService")

local Shared = RS:WaitForChild("Shared")
local Kit = require(Shared:WaitForChild("CandyKit")) :: any
local Icons = require(Shared:WaitForChild("SkillTreeIcons")) :: any
local Liczby = require(Shared:WaitForChild("Liczby")) :: any
local Dane = require(Shared:WaitForChild("PojedynkiDane")) :: any
local IkonyPetow = require(Shared:WaitForChild("IkonyPetow")) :: any
local Kuznia = require(Shared:WaitForChild("KuzniaDane")) :: any
local Portrety = require(Shared:WaitForChild("RacePortraits")) :: any
local CandyOkno = require(Shared:WaitForChild("CandyOkno")) :: any
local Rama = require(script.Parent:WaitForChild("CandyRama")) :: any
local Male = require(script.Parent:WaitForChild("CandyMale")) :: any
local Kom = require(script.Parent:WaitForChild("CandyKomunikaty")) :: any

local player = Players.LocalPlayer
local pg = player:WaitForChild("PlayerGui")
local new, plytka = Rama.new, Rama.plytka
local SRODEK = Vector2.new(0.5, 0.5)
local BIALY = Color3.new(1, 1, 1)
local ZLOTY = Color3.fromRGB(255, 222, 84)
local PODIUM = { Color3.fromRGB(255, 200, 52), Color3.fromRGB(190, 206, 226), Color3.fromRGB(232, 156, 96) }
local KARTA = Kit.Okna.Sklep.Karta

local zdalne = RS:WaitForChild("PojedynkiZdalne")
local zapytaj = zdalne:WaitForChild("Zapytaj") :: RemoteFunction
local zdarzenie = zdalne:WaitForChild("Zdarzenie") :: RemoteEvent

local function wolaj(akcja: string): any
	local ok, w = pcall(function()
		return zapytaj:InvokeServer(akcja)
	end)
	return if ok and type(w) == "table" then w else { ok = false, powod = "blad" }
end

------------------------------------------------------------------ walka
local Odtwarzacz: any = nil
task.spawn(function()
	local k = workspace:WaitForChild("TestWalki2", 300)
	local m = k and k:WaitForChild("Moduly", 60)
	local o = m and m:WaitForChild("OdtwarzaczWalki2", 60)
	if o and o:IsA("ModuleScript") then
		local ok, w = pcall(require, o)
		if ok then
			Odtwarzacz = w
		else
			warn("[Pojedynki] odtwarzacz walk: " .. tostring(w))
		end
	end
end)

local function hudWidoczny(): boolean
	local hud = pg:FindFirstChild("HUD")
	return hud ~= nil and hud:IsA("ScreenGui") and hud.Enabled
end

-- walka, scenka, wybór klasy, poradnik: teraz bez wyzwań
local function zajety(): boolean
	return Odtwarzacz == nil or Odtwarzacz.czyTrwa() == true or player:GetAttribute("PoradnikTrwa") == true
		or player:GetAttribute("AutoWalka") == true or player:GetAttribute("LoadingDone") ~= true
		or workspace.CurrentCamera.CameraType == Enum.CameraType.Scriptable or not hudWidoczny()
end

local function innyEkran(moje: Instance?): boolean
	for _, g in ipairs(pg:GetChildren()) do
		if g:IsA("ScreenGui") and g ~= moje and g.Enabled and g:FindFirstChild("Backdrop") and g:FindFirstChild("Holder") then
			return true
		end
	end
	return false
end

------------------------------------------------------------------ okno rankingu (piksele ekranu projektu 1920 × 1080)
local stare = pg:FindFirstChild("RankingPojedynkow")
if stare then
	stare:Destroy()
end
local gui = new("ScreenGui", { Name = "RankingPojedynkow", ResetOnSpawn = false, IgnoreGuiInset = true, Enabled = false,
	ZIndexBehavior = Enum.ZIndexBehavior.Sibling, DisplayOrder = 27 }, pg) :: ScreenGui
local r = Rama.zbuduj(gui, { tytul = "HALL OF HONOR" })
local panel, P = r.panel, r.P

local function napis(rodzic: Instance, nazwa: string, x: number, y: number, w: number, px: number, z: number, lewo: boolean?): TextLabel
	local t = Rama.napis(rodzic, "", { Name = nazwa, AnchorPoint = Vector2.new(if lewo then 0 else 0.5, 0.5), Position = UDim2.fromOffset(x, y),
		Size = UDim2.fromOffset(w, px * 1.25), ZIndex = z, TextXAlignment = if lewo then Enum.TextXAlignment.Left else Enum.TextXAlignment.Center },
		px, math.max(3, px * 0.09))
	t.TextScaled, t.TextSize, t.TextTruncate = false, px, Enum.TextTruncate.AtEnd
	return t
end
local function obraz(rodzic: Instance, nazwa: string, id: string?, x: number, y: number, bok: number, z: number): ImageLabel
	return new("ImageLabel", { Name = nazwa, BackgroundTransparency = 1, Image = id or "", ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK,
		Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(bok, bok), ZIndex = z }, rodzic)
end
local function rog(o: Instance, px: number)
	new("UICorner", { CornerRadius = UDim.new(0, px) }, o)
end

-- miejsce w kole: złoto, srebro, brąz, dalej granat
local function krazek(rodzic: Instance, nazwa: string, x: number, y: number, bok: number, z: number): (number?) -> ()
	local k = new("Frame", { Name = nazwa, AnchorPoint = SRODEK, Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(bok, bok), ZIndex = z }, rodzic)
	rog(k, bok / 2)
	new("UIStroke", { Color = Rama.INK, Thickness = 3 }, k)
	local t = Rama.napis(k, "", { Name = "Place", AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.52), Size = UDim2.fromScale(0.86, 0.66), ZIndex = z + 1 }, bok * 0.6, 3)
	return function(m: number?)
		k.BackgroundColor3 = if m and PODIUM[m] then PODIUM[m] else Color3.fromRGB(58, 92, 160)
		t.Text = if m then (if m > Dane.LICZONYCH then Dane.LICZONYCH .. "+" else tostring(m)) else "-"
	end
end

-- lewa karta: lista tygodnia
local LX, LY, LW, LH = 206, 240, 690, 584
local lewa = plytka(panel, KARTA, { Name = "Ranking", AnchorPoint = SRODEK, Position = P(LX + LW / 2, LY + LH / 2), Size = UDim2.fromOffset(LW, LH), ZIndex = 3 }, 34, 0.9)
napis(lewa, "Title", LW / 2, 42, LW - 60, 46, 5).Text = "THIS WEEK"
local lista = new("ScrollingFrame", { Name = "List", BackgroundTransparency = 1, BorderSizePixel = 0, Position = UDim2.fromOffset(20, 78),
	Size = UDim2.fromOffset(LW - 40, LH - 100), CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y, ScrollBarThickness = 12,
	ScrollBarImageColor3 = Color3.fromRGB(58, 92, 160), ScrollingDirection = Enum.ScrollingDirection.Y, ElasticBehavior = Enum.ElasticBehavior.Never, ZIndex = 4 }, lewa) :: ScrollingFrame
new("UIListLayout", { Padding = UDim.new(0, 8), SortOrder = Enum.SortOrder.LayoutOrder }, lista)
new("UIPadding", { PaddingLeft = UDim.new(0, 4), PaddingTop = UDim.new(0, 4), PaddingBottom = UDim.new(0, 4) }, lista)
local pusto = napis(lewa, "Empty", LW / 2, LH / 2, LW - 80, 40, 5)
pusto.Text, pusto.TextWrapped, pusto.Size = "NO DUELS YET. WALK UP TO A PLAYER AND PRESS E!", true, UDim2.fromOffset(LW - 100, 150)

type Wiersz = { tlo: Frame, miejsce: (number?) -> (), glowa: ImageLabel, nazwa: TextLabel, punkty: TextLabel }
local wiersze: { Wiersz } = {}
local WW, WH = LW - 64, 76
local function wiersz(i: number): Wiersz
	local w = wiersze[i]
	if w then
		return w
	end
	local tlo = new("Frame", { Name = "Row" .. i, LayoutOrder = i, Size = UDim2.fromOffset(WW, WH), BorderSizePixel = 0, ZIndex = 4 }, lista)
	rog(tlo, 22)
	local glowa = obraz(tlo, "Avatar", nil, 112, WH / 2, 62, 5)
	glowa.BackgroundTransparency, glowa.BackgroundColor3 = 0, Color3.fromRGB(226, 240, 255)
	rog(glowa, 31)
	w = { tlo = tlo, miejsce = krazek(tlo, "Rank", 42, WH / 2, 56, 5), glowa = glowa,
		nazwa = napis(tlo, "Player", 156, WH / 2, WW - 340, 38, 5, true), punkty = napis(tlo, "Points", WW - 92, WH / 2, 170, 40, 5) }
	w.punkty.TextColor3 = ZLOTY
	wiersze[i] = w
	return w
end

-- prawa karta: nagrody za miejsca
local PX, PW = 912, 802
local prawa = plytka(panel, KARTA, { Name = "Rewards", AnchorPoint = SRODEK, Position = P(PX + PW / 2, LY + LH / 2), Size = UDim2.fromOffset(PW, LH), ZIndex = 3 }, 34, 0.9)
napis(prawa, "Title", PW / 2, 42, PW - 60, 46, 5).Text = "WEEKLY REWARDS"
type Prog = { tlo: Frame, rybki: TextLabel }
local progi: { Prog } = {}
for i, n in ipairs(Dane.PROGI) do
	local h = 60
	local tlo = new("Frame", { Name = "Tier" .. i, Position = UDim2.fromOffset(20, 78 + (i - 1) * (h + 2)), Size = UDim2.fromOffset(PW - 40, h),
		BorderSizePixel = 0, BackgroundColor3 = if PODIUM[i] then PODIUM[i]:Lerp(BIALY, 0.55) else Color3.fromRGB(206, 226, 250), ZIndex = 4 }, prawa)
	rog(tlo, 18)
	local m = napis(tlo, "Place", 78, h / 2, 148, 38, 5)
	m.Text = if i <= 3 then "#" .. n.nazwa else n.nazwa
	m.TextColor3 = PODIUM[i] or BIALY
	obraz(tlo, "Gems", Kit.Okna.Sklep.Diament[1], 184, h / 2, 48, 5)
	napis(tlo, "GemsValue", 212, h / 2, 100, 36, 5, true).Text = Liczby.skrot(n.diamenty)
	obraz(tlo, "Fish", Kit.Menu.Rybka, 332, h / 2, 50, 5)
	local ryby = napis(tlo, "FishValue", 362, h / 2, 130, 36, 5, true)
	if n.pety then -- losowe legendarne pety
		obraz(tlo, "Pet", IkonyPetow.jaguarek, 512, h / 2, 54, 5)
		napis(tlo, "PetValue", 538, h / 2, 60, 36, 5, true).Text = "x" .. n.pety
	end
	if n.przedmiot then
		local rz = nil
		for _, x in ipairs(Kuznia.Rzadkosci) do
			if string.lower(x.id) == n.przedmiot then
				rz = x
			end
		end
		local t = napis(tlo, "Item", 680, h / 2, 170, 30, 5)
		t.Text = (if rz then rz.nazwa else string.upper(n.przedmiot))
		t.TextColor3 = if rz then rz.kolor else BIALY
		if i > 3 then -- bez peta: napis obok ikony plecaka
			obraz(tlo, "Bag", Kit.Ikona.Plecak, 560, h / 2, 46, 5)
		end
	end
	progi[i] = { tlo = tlo, rybki = ryby }
end

-- dół: moje miejsce i czas do końca tygodnia albo nagroda za zeszły tydzień
local moje = napis(panel, "Mine", 0, 0, 1060, 42, 5, true)
moje.Position = P(222, 880)
local guzik = Male.pigulka(panel, "Niebieska", { Name = "Claim", AnchorPoint = SRODEK, Position = P(1496, 880), Size = UDim2.fromOffset(430, 92), ZIndex = 5 }, "ImageButton")
local guzikTekst = Rama.napis(guzik, "", { Name = "Label", AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.fromScale(0.92, 0.7), ZIndex = 7 }, 46, 4)
Rama.sprezyna(guzik)

local stan: any = nil
local koniec = 0 -- os.clock(), kiedy kończy się tydzień
local function zostalo(): string
	local s = math.max(0, math.ceil(koniec - os.clock()))
	local d, h = s // 86400, s % 86400 // 3600
	return if d > 0 then string.format("ENDS IN %dD %dH", d, h) else string.format("ENDS IN %dH %dM", h, s % 3600 // 60)
end

local rysujTablice: () -> () -- niżej
local function rysuj()
	if not stan then
		moje.Text, guzikTekst.Text = "LOADING...", "..."
		return
	end
	pusto.Visible = #stan.lista == 0
	for i, x in ipairs(stan.lista) do
		local w = wiersz(i)
		w.tlo.Visible = true
		w.tlo.BackgroundColor3 = if x.id == player.UserId then Color3.fromRGB(255, 236, 158) else Color3.fromRGB(206, 226, 250)
		w.miejsce(i)
		w.glowa.Image = string.format("rbxthumb://type=AvatarHeadShot&id=%d&w=48&h=48", x.id)
		w.nazwa.Text, w.punkty.Text = x.n, Liczby.skrot(x.p)
	end
	for i = #stan.lista + 1, #wiersze do
		wiersze[i].tlo.Visible = false
	end
	for i, p in ipairs(progi) do
		p.rybki.Text = Liczby.skrot(Dane.rybki(Dane.PROGI[i].walki, player:GetAttribute("Level")))
	end
	local n = stan.nagroda
	if n then
		moje.Text = "LAST WEEK: " .. (if n.miejsce > Dane.LICZONYCH then "TOP " .. Dane.LICZONYCH .. "+" else "#" .. n.miejsce)
			.. "  (" .. Liczby.skrot(n.punkty) .. " PTS)"
	elseif stan.miejsce then
		moje.Text = string.format("YOU: %s  %s PTS  %d W / %d L", if stan.miejsce > Dane.LICZONYCH then Dane.LICZONYCH .. "+" else "#" .. stan.miejsce,
			Liczby.skrot(stan.punkty), stan.wygrane, stan.przegrane)
	else
		moje.Text = "WIN DUELS TO CLIMB THE RANKING!"
	end
	Male.ustawKolor(guzik, if n then "Zolta" else "Niebieska")
	guzikTekst.Text = if n then "CLAIM REWARD!" else zostalo()
	rysujTablice()
end

local function odswiez(): boolean
	local w = wolaj("stan")
	if w.ok then
		stan = w
		koniec = os.clock() + (tonumber(w.zaS) or 0)
		rysuj()
	end
	return w.ok == true
end

local wysylam = false
guzik.Activated:Connect(function()
	if wysylam or not stan or not stan.nagroda then
		return
	end
	wysylam = true
	local w = wolaj("odbierz")
	wysylam = false
	if not w.ok then
		Kom.pokaz(if w.powod == "pelno" then "BAG FULL! FREE ONE SLOT FIRST" else "HMM... TRY AGAIN IN A MOMENT", { rodzaj = "uwaga", klucz = "ranking" })
		return
	end
	stan.nagroda = nil
	rysuj()
	if w.diamenty > 0 then
		Kom.pokaz("+" .. Liczby.skrot(w.diamenty) .. " DIAMONDS", { rodzaj = "diamenty" })
	end
	if w.rybki > 0 then
		Kom.pokaz("+" .. Liczby.skrot(w.rybki) .. " FISH", { rodzaj = "ryby" })
	end
	for _, p in ipairs(w.pety or {}) do
		Kom.pokaz("NEW PET: " .. string.upper(p.nazwa), { rodzaj = "pet" })
	end
	if w.przedmiot then
		task.delay(0.6, Kom.karta, { tytul = "RANKING REWARD!", nazwa = w.przedmiot.nazwa, ikona = w.przedmiot.ikona, rzadkosc = w.przedmiot.rzadkosc })
	end
	task.delay(0.5, odswiez)
end)

local function otworz()
	if r.otwarte() then
		return
	end
	rysuj()
	r.zamknijPrzycisk.Size = if CandyOkno.telefon() then UDim2.fromOffset(112, 112) else UDim2.fromOffset(96, 96)
	r.otworz()
	task.spawn(odswiez)
end
task.spawn(function()
	local e = RS:WaitForChild("HUDButtonPressed", 120)
	if e and e:IsA("BindableEvent") then
		e.Event:Connect(function()
			if r.otwarte() then
				r.zamknij()
			end
		end)
	end
end)

------------------------------------------------------------------ tablica honoru w miasteczku
local lico: SurfaceGui? = nil
local licoWiersze: { { m: TextLabel, n: TextLabel, p: TextLabel } } = {}
function rysujTablice()
	if not lico or not stan then
		return
	end
	for i, w in ipairs(licoWiersze) do
		local x = stan.lista[i]
		w.m.Text, w.n.Text, w.p.Text = tostring(i), if x then x.n else "---", if x then Liczby.skrot(x.p) else ""
	end
end

local function zbudujLico(czesc: BasePart)
	local ranking = czesc:FindFirstChildWhichIsA("SurfaceGui")
	local sg = new("SurfaceGui", { Name = "HallOfHonor", Face = if ranking then ranking.Face else Enum.NormalId.Front, LightInfluence = 0,
		SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud, PixelsPerStud = 60, MaxDistance = 140 })
	if ranking then
		ranking.Enabled = false -- dawny ranking poziomów graczy serwera (rysuje go serwer miasteczka)
	end
	-- Karol 2.01.2027 (zadanie: uwagi graczy, „dbałość o szczegóły”): napisy leżały na namalowanych wierszach deski i nie
	-- zgadzały się z nimi. Teraz deskę zakrywa granatowa plansza z pięcioma wierszami; przechył jak u deski (2°).
	local plansza = new("Frame", { Name = "Board", AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.985, 0.985),
		Rotation = -2, BackgroundColor3 = Color3.fromRGB(26, 44, 88), BorderSizePixel = 0 }, sg)
	rog(plansza, 14)
	new("UIStroke", { Thickness = 5, Color = Color3.fromRGB(255, 200, 52) }, plansza)
	local function tekst(nazwa: string, x: number, y: number, w: number, h: number, kolor: Color3, lewo: boolean?): TextLabel
		local t = Rama.napis(plansza, "", { Name = nazwa, Position = UDim2.fromScale(x, y), Size = UDim2.fromScale(w, h), TextColor3 = kolor, ZIndex = 3,
			TextXAlignment = if lewo then Enum.TextXAlignment.Left else Enum.TextXAlignment.Center, TextTruncate = Enum.TextTruncate.AtEnd }, 60, 4)
		return t
	end
	tekst("Title", 0.05, 0.03, 0.9, 0.15, ZLOTY).Text = "HALL OF HONOR"
	licoWiersze = {}
	for i = 1, 5 do
		local y = 0.2 + (i - 1) * 0.131
		local tlo = new("Frame", { Name = "Row" .. i, Position = UDim2.fromScale(0.035, y), Size = UDim2.fromScale(0.93, 0.118), BorderSizePixel = 0,
			BackgroundColor3 = PODIUM[i] or Color3.fromRGB(58, 92, 160), ZIndex = 2 }, plansza)
		rog(tlo, 9)
		licoWiersze[i] = { m = tekst("Place" .. i, 0.045, y + 0.012, 0.1, 0.094, BIALY), n = tekst("Player" .. i, 0.16, y + 0.012, 0.55, 0.094, BIALY, true),
			p = tekst("Points" .. i, 0.73, y + 0.012, 0.22, 0.094, BIALY) }
	end
	tekst("Footer", 0.05, 0.872, 0.9, 0.09, BIALY).Text = "WIN DUELS - GET WEEKLY REWARDS!"
	sg.Parent = czesc
	lico = sg
	local pp = new("ProximityPrompt", { Name = "HallOfHonor", ActionText = "Ranking", ObjectText = "Hall of Honor", KeyboardKeyCode = Enum.KeyCode.E,
		MaxActivationDistance = 13, RequiresLineOfSight = false }, czesc)
	pp.Triggered:Connect(function()
		if not zajety() then
			otworz()
		end
	end)
	task.spawn(odswiez)
end

task.spawn(function()
	local gra = workspace:WaitForChild("MiasteczkoBazarGra", 300)
	local tablica = gra and gra:WaitForChild("Tablica", 60)
	if not tablica then
		return
	end
	local function sprawdz(d: Instance)
		if d.Name == "Lico" and d:IsA("BasePart") and not d:FindFirstChild("HallOfHonor") then
			task.defer(zbudujLico, d) -- część strumieniowana: po dalekiej krainie wraca jako nowa
		end
	end
	tablica.ChildAdded:Connect(sprawdz)
	for _, d in ipairs(tablica:GetChildren()) do
		sprawdz(d)
	end
end)

------------------------------------------------------------------ karta wyzwania
local staraKarta = pg:FindFirstChild("WyzwanieNaPojedynek")
if staraKarta then
	staraKarta:Destroy()
end
local zg = new("ScreenGui", { Name = "WyzwanieNaPojedynek", ResetOnSpawn = false, IgnoreGuiInset = true, Enabled = false,
	ZIndexBehavior = Enum.ZIndexBehavior.Sibling, DisplayOrder = 60 }, pg) :: ScreenGui
local karta = plytka(zg, KARTA, { Name = "Card", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 0.78), Size = UDim2.fromOffset(620, 268), Active = true }, 34, 0.8)
local skala = new("UIScale", {}, karta)
local zTytul = napis(karta, "Title", 310, 46, 560, 42, 3)
zTytul.Text, zTytul.TextColor3 = "DUEL CHALLENGE!", ZLOTY
local zGlowa = obraz(karta, "Race", nil, 84, 122, 110, 3)
local zNazwa = napis(karta, "Player", 154, 104, 440, 40, 3, true)
local zOpis = napis(karta, "Info", 154, 148, 440, 32, 3, true)
local tor = new("Frame", { Name = "Time", Position = UDim2.fromOffset(34, 180), Size = UDim2.fromOffset(552, 10), BackgroundColor3 = Color3.fromRGB(170, 192, 224), BorderSizePixel = 0, ZIndex = 3 }, karta)
rog(tor, 5)
local pasek = new("Frame", { Name = "Left", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(88, 204, 72), BorderSizePixel = 0, ZIndex = 4 }, tor)
rog(pasek, 5)
local function zPrzycisk(nazwa: string, kolor: string, x: number, tekst: string): ImageButton
	local b = Male.pigulka(karta, kolor, { Name = nazwa, AnchorPoint = SRODEK, Position = UDim2.fromOffset(x, 224), Size = UDim2.fromOffset(268, 64), ZIndex = 4 }, "ImageButton")
	Rama.napis(b, tekst, { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.fromScale(0.86, 0.66), ZIndex = 6 }, 36, 3)
	Rama.sprezyna(b)
	return b
end
local przyjmij = zPrzycisk("Accept", "Zielona", 168, "FIGHT!")
local odrzuc = zPrzycisk("Decline", "Czerwona", 452, "NO THANKS")

local aktywne: number? = nil -- UserId wyzywającego
local postep: Tween? = nil
local function schowaj()
	aktywne = nil
	zg.Enabled = false
	if postep then
		postep:Cancel()
	end
end
local function odpowiedz(tak: boolean?)
	local id = aktywne
	if id then
		schowaj()
		zdarzenie:FireServer("odpowiedz", id, tak)
	end
end
przyjmij.Activated:Connect(function()
	odpowiedz(true)
end)
odrzuc.Activated:Connect(function()
	odpowiedz(false)
end)

local function pokazZaproszenie(d: any)
	if zajety() then
		zdarzenie:FireServer("odpowiedz", d.id, nil) -- nil = zajęty, nie liczy się jako odmowa
		return
	end
	aktywne = d.id
	local ekran = workspace.CurrentCamera.ViewportSize
	skala.Scale = math.clamp(math.min(ekran.X / 1500, ekran.Y / 860), 0.56, 1.3)
	zGlowa.Image = Portrety.Glowa[d.rasa or ""] or Portrety.Glowa.Human
	zNazwa.Text = d.nazwa
	zOpis.Text = "LV " .. Liczby.skrot(tonumber(d.poziom) or 1) .. (if d.miejsce and d.miejsce <= Dane.LICZONYCH then "   RANK #" .. d.miejsce else "")
	pasek.Size = UDim2.fromScale(1, 1)
	zg.Enabled = true
	local cel = skala.Scale
	skala.Scale = cel * 0.7
	TS:Create(skala, TweenInfo.new(0.28, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = cel }):Play()
	postep = TS:Create(pasek, TweenInfo.new(d.s, Enum.EasingStyle.Linear), { Size = UDim2.fromScale(0, 1) });
	(postep :: Tween):Play()
end

local INFO: { [string]: { string } } = {
	wyslane = { "CHALLENGE SENT TO %s", "info" },
	odmowa = { "%s SAID NO THANKS", "info" },
	zajety = { "%s IS BUSY NOW", "uwaga" },
	poradnik = { "%s IS STILL IN THE TUTORIAL", "uwaga" },
	brak_odpowiedzi = { "%s DID NOT ANSWER", "info" },
	za_daleko = { "%s IS TOO FAR AWAY", "uwaga" },
	poczekaj = { "WAIT A MOMENT BEFORE YOU ASK %s AGAIN", "uwaga" },
	juz_wyslane = { "WAITING FOR %s TO ANSWER", "info" },
	blad = { "THE DUEL DID NOT START. TRY AGAIN", "uwaga" },
}
local wyslanoO = -math.huge
zdarzenie.OnClientEvent:Connect(function(co: any, a: any, b: any)
	if co == "zaproszenie" then
		pokazZaproszenie(a)
	elseif co == "zamknij" then
		if aktywne == a then
			schowaj()
		end
	elseif co == "info" then
		local d = INFO[a]
		if a ~= "wyslane" and a ~= "juz_wyslane" then
			wyslanoO = -math.huge
		end
		if d then
			local nazwa = string.upper(tostring(b))
			Kom.pokaz((string.gsub(d[1], "%%s", function()
				return nazwa
			end)), { rodzaj = d[2], klucz = "pojedynek" })
		end
	elseif co == "start" then
		schowaj()
		wyslanoO = -math.huge
		if r.otwarte() then
			r.zamknij()
		end
		local k = workspace:WaitForChild(Dane.KONTENER, 5)
		if k and Odtwarzacz and not Odtwarzacz.czyTrwa() then
			k:SetAttribute("BiomAreny", a.arena) -- lokalnie: arena krainy dla odtwarzacza (swiat/areny_walki)
			Odtwarzacz.uruchom(k, { klasa = a.klasa, przeciwnik = a.przeciwnik, poziom = a.poziom }, { bezPowtorki = true })
		end
		task.delay(3, odswiez)
	end
end)

------------------------------------------------------------------ „E” przy graczu
local obce: { [ProximityPrompt]: boolean } = {} -- podpowiedzi innych skryptów
local moja = new("ProximityPrompt", { Name = "WyzwijGracza", ActionText = "Duel", KeyboardKeyCode = Enum.KeyCode.E, RequiresLineOfSight = false,
	MaxActivationDistance = Dane.ZASIEG + 1, Enabled = false }) :: ProximityPrompt
local function zapamietaj(d: Instance)
	if d:IsA("ProximityPrompt") and d ~= moja then
		obce[d] = true
	end
end
workspace.DescendantAdded:Connect(zapamietaj)
workspace.DescendantRemoving:Connect(function(d)
	if d:IsA("ProximityPrompt") then
		obce[d] = nil
	end
end)
for _, d in ipairs(workspace:GetDescendants()) do
	zapamietaj(d)
end

local function miejscePromptu(p: ProximityPrompt): Vector3?
	local o = p.Parent
	if o and o:IsA("Attachment") then
		return o.WorldPosition
	elseif o and o:IsA("BasePart") then
		return o.Position
	elseif o and o:IsA("Model") then
		return o:GetPivot().Position
	end
	return nil
end

local cel: Player? = nil
moja.Triggered:Connect(function(kto)
	if kto == player and cel and not zajety() then
		wyslanoO = os.clock()
		zdarzenie:FireServer("wyzwij", cel.UserId)
	end
end)

local function korzen(g: Player): BasePart?
	local c = g.Character
	local h = c and c:FindFirstChild("HumanoidRootPart")
	return if h and h:IsA("BasePart") then h else nil
end

local function najblizszy(): (Player?, BasePart?)
	local ja = korzen(player)
	if not ja or zajety() or innyEkran() then
		return nil, nil
	end
	local naj, czesc, odl = nil, nil, Dane.ZASIEG
	for _, g in ipairs(Players:GetPlayers()) do
		if g ~= player and g:GetAttribute("PoradnikTrwa") ~= true and g:GetAttribute("Class") ~= nil then
			local h = korzen(g)
			local d = if h then (h.Position - ja.Position).Magnitude else math.huge
			if d < odl then
				naj, czesc, odl = g, h, d
			end
		end
	end
	if naj then
		for p in obce do
			local m = if p.Enabled then miejscePromptu(p) else nil
			if m and (m - ja.Position).Magnitude <= p.MaxActivationDistance then
				return nil, nil
			end
		end
	end
	return naj, czesc
end

task.spawn(function()
	while true do
		local g, czesc = najblizszy()
		if g ~= cel then
			cel = g
			moja.Enabled = false
			if g and czesc then
				moja.ObjectText = g.DisplayName
				moja.Parent = czesc
				moja.Enabled = true
			end
		elseif g and czesc and moja.Parent ~= czesc then
			moja.Parent = czesc
		end
		if (aktywne or os.clock() - wyslanoO < Dane.WAZNE_S) and zajety() then
			-- zaczęła się inna walka albo scenka: wyzwania z tej i z tamtej strony znikają
			if aktywne then
				odpowiedz(nil)
			end
			if os.clock() - wyslanoO < Dane.WAZNE_S then
				wyslanoO = -math.huge
				zdarzenie:FireServer("anuluj")
			end
		end
		task.wait(0.2)
	end
end)

------------------------------------------------------------------ odświeżanie i nagroda za zeszły tydzień
task.spawn(function()
	while not odswiez() do
		task.wait(3)
	end
	local pokazane, spokojOd, ostatnio = false, nil :: number?, os.clock()
	while true do
		task.wait(1)
		if stan.nagroda and not pokazane then
			if r.otwarte() then
				pokazane = true
			elseif zajety() or innyEkran(gui) then
				spokojOd = nil
			else
				spokojOd = spokojOd or os.clock()
				if os.clock() - (spokojOd :: number) >= 5 then
					pokazane = true
					otworz()
				end
			end
		end
		if r.otwarte() and not stan.nagroda then
			guzikTekst.Text = zostalo()
		end
		local t = lico and lico.Parent
		local ja = korzen(player)
		local blisko = t and t:IsA("BasePart") and ja and (t.Position - ja.Position).Magnitude < 140
		if os.clock() - ostatnio >= (if r.otwarte() or blisko then 30 else 180) or os.clock() > koniec + 3 then
			ostatnio = os.clock()
			if not odswiez() then
				task.wait(5)
			end
		end
	end
end)
