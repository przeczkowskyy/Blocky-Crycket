--!strict
--[[
	WynikiJajkaPremiumClient — co wypadło z jajka premium za Robuxy (Paweł 24.12.2026, D-332; agent Pawła).

	Losuje i przyznaje wyłącznie serwer (src/server/SklepRobux → serwer petów); ten skrypt tylko pokazuje wynik, który
	przyszedł zdarzeniem SklepRobuxZdarzenie "jajko", id pozycji, { { pet, nazwa, rzadkosc, rzadkoscNazwa, nowy, … } }.
	  • 1 jajko  → scenka wyklucia z modelem jajka i peta na wyspie w chmurach (ScenaJajkaPremium, model wgrany 24.12.2026);
	    gdy nie może zagrać (brak modelu) — karta znaleziska (CandyKomunikaty.karta): ikona, nazwa, premia peta;
	  • 5 / 10   → ta sama scenka z trzema jajkami naraz (trzy najrzadsze pety z paczki; Karol 26.12.2026: „powinny być
	    zrobione animacje otwierania jajka”), a po niej okno „YOUR NEW PETS” z listą; kafle wyskakują po kolei z dźwiękiem: każdy gatunek raz, z liczbą sztuk (x4) i znakiem NEW!,
	    od najrzadszego. Najwyżej 6 kafli (tyle petów jest w jajku), więc litery mają co najmniej 36 px projektu.
	Wyniki czekają na wolny ekran (ładowanie, walka, scenka); te, które przyszły w tym czasie, pokazują się razem.
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")

local Shared = RS:WaitForChild("Shared")
local Dane = require(Shared:WaitForChild("SklepRobuxDane")) :: any
local Kit = require(Shared:WaitForChild("CandyKit")) :: any
local IkonyPetow = require(Shared:WaitForChild("IkonyPetow")) :: any
local CandyOkno = require(Shared:WaitForChild("CandyOkno")) :: any
local Rama = require(script.Parent:WaitForChild("CandyRama")) :: any
local Male = require(script.Parent:WaitForChild("CandyMale")) :: any
local Kom = require(script.Parent:WaitForChild("CandyKomunikaty")) :: any
local Odslona = require(script.Parent:WaitForChild("OdslonaZakupu")) :: any -- dźwięki i kolejka pokazów po zakupie
local TS = game:GetService("TweenService")

local KARTA_S = 12 -- karta jednego jajka: dłużej niż zwykłe znalezisko, bo na wierzchu bywa jeszcze okno zakupu Roblox
local NA_KAFEL = 3 -- kafli w rzędzie
local SRODEK = Vector2.new(0.5, 0.5)

local player = Players.LocalPlayer
local pg = player:WaitForChild("PlayerGui")
local new, napis, plytka = Rama.new, Rama.napis, Rama.plytka

-- premia, rzadkość i kolejność petów z oferty sklepu (te same napisy, co na karcie jajka)
type Pet = { pet: string, nazwa: string, rzadkosc: string, premia: string, nr: number }
type Kafel = { p: Pet, ile: number, nowy: boolean }
local OFERTA: { [string]: Pet } = {}
local SZANSE: { [string]: { szansa: number, skill: string, dokladnie: boolean } } = {} -- do napisów scenki wyklucia: te same liczby, co w oknie
for i, p in ipairs(Dane.Jajko.pety) do
	OFERTA[p.pet] = { pet = p.pet, nazwa = p.nazwa, rzadkosc = p.rzadkosc, premia = p.premia, nr = i }
	SZANSE[p.pet] = { szansa = p.szansa / 100, skill = p.premia, dokladnie = true }
end

------------------------------------------------------------ okno listy (x5, x10)
local gui = new("ScreenGui", { Name = "WynikiJajkaPremium", ResetOnSpawn = false, IgnoreGuiInset = true, Enabled = false,
	ZIndexBehavior = Enum.ZIndexBehavior.Sibling, DisplayOrder = 46 }, pg) -- nad oknem sklepu (26) i komunikatami (45)
local r = Rama.zbuduj(gui, { tytul = "YOUR NEW PETS" })
local W = r.wnetrze
Rama.obrysPola(r)
local SZER, WYS = W.Size.X.Offset, W.Size.Y.Offset
local GUZIK_WYS = 104
local lista = new("Frame", { Name = "Pets", Position = UDim2.fromOffset(0, 8), Size = UDim2.fromOffset(SZER, WYS - GUZIK_WYS - 36),
	BackgroundTransparency = 1, ZIndex = 3 }, W)
local guzik = plytka(W, Kit.Okna.Sklep.Kup, { Name = "Nice", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -24),
	Size = UDim2.fromOffset(380, GUZIK_WYS), ZIndex = 4 }, nil, GUZIK_WYS / Kit.Okna.Sklep.Kup[3], "ImageButton")
napis(guzik, "NICE!", { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(320, 54), ZIndex = 5 }, 50)
Rama.sprezyna(guzik)
guzik.Activated:Connect(function()
	r.zamknij()
end)

local function rysujKafel(k: Kafel, x: number, y: number, szer: number, wys: number): UIScale
	local p = k.p
	local barwa = Color3.fromHex(Kit.Kolor[p.rzadkosc] or Kit.Kolor.common)
	local o = new("Frame", { Name = p.pet, AnchorPoint = SRODEK, Position = UDim2.fromOffset(x + szer / 2, y + wys / 2), Size = UDim2.fromOffset(szer, wys),
		BackgroundTransparency = 1, ZIndex = 3 }, lista)
	local skala = new("UIScale", { Scale = 0 }, o) :: UIScale -- kafel wyskakuje w pokazListe
	local bok = 196 -- zostaje 294 px na napisy: „+20% ALL STATS” ma wtedy ok. 38 px
	local ramka = new("ImageLabel", { Name = "Frame", BackgroundTransparency = 1, Image = Kit.Ramka[p.rzadkosc] or Kit.Ramka.common,
		ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 8, 0.5, 0), Size = UDim2.fromOffset(bok, bok), ZIndex = 3 }, o)
	new("ImageLabel", { Name = "Icon", BackgroundTransparency = 1, Image = IkonyPetow[p.pet] or "", ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK,
		Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.78, 0.78), ZIndex = 4 }, ramka)
	if k.ile > 1 then
		napis(ramka, "x" .. tostring(k.ile), { Name = "Count", AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -8, 1, 2),
			Size = UDim2.fromOffset(120, 72), TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = Color3.fromRGB(255, 214, 64), ZIndex = 6 }, 68, 6)
	end
	if k.nowy then
		local z = Male.pigulka(ramka, "Czerwona", { Name = "New", AnchorPoint = SRODEK, Position = UDim2.fromOffset(46, 18), Size = UDim2.fromOffset(122, 56), ZIndex = 6 })
		napis(z, "NEW!", { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.fromScale(0.84, 0.76), ZIndex = 8 }, 38, 3)
	end
	local tx = 8 + bok + 12
	local tw = szer - tx - 4
	napis(o, p.nazwa, { Name = "PetName", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, tx, 0.5, -56), Size = UDim2.fromOffset(tw, 104),
		TextWrapped = true, TextXAlignment = Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Bottom, ZIndex = 4 }, 46)
	napis(o, string.upper(p.rzadkosc), { Name = "Rarity", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, tx, 0.5, 24), Size = UDim2.fromOffset(tw, 46),
		TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = barwa:Lerp(Color3.new(1, 1, 1), 0.25), ZIndex = 4 }, 40)
	Rama.tresc(o, p.premia, { Name = "Bonus", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, tx, 0.5, 74), Size = UDim2.fromOffset(tw, 48),
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 4 }, 42)
	return skala
end

local function pokazListe(kafle: { Kafel })
	for _, c in lista:GetChildren() do
		c:Destroy()
	end
	local rzedow = math.ceil(#kafle / NA_KAFEL)
	local szer, wys = math.floor((SZER - 36) / NA_KAFEL), 284 -- 18 px odstępu od obrysu pola
	local gora = (lista.Size.Y.Offset - rzedow * wys) / 2
	local skale: { UIScale } = {}
	for i, k in ipairs(kafle) do
		local rzad = (i - 1) // NA_KAFEL
		local wRzedzie = math.min(NA_KAFEL, #kafle - rzad * NA_KAFEL)
		local lewy = (SZER - wRzedzie * szer) / 2
		skale[i] = rysujKafel(k, lewy + ((i - 1) % NA_KAFEL) * szer, gora + rzad * wys, szer, wys)
	end
	r.zamknijPrzycisk.Size = if CandyOkno.telefon() then UDim2.fromOffset(112, 112) else UDim2.fromOffset(96, 96)
	r.otworz()
	-- kafle wyskakują od najczęstszego do najrzadszego (najrzadszy jest pierwszy na liście), coraz wyższym dźwiękiem
	task.spawn(function()
		task.wait(0.3)
		for i = #kafle, 1, -1 do
			local sc = skale[i]
			if not sc.Parent or not r.otwarte() then
				break
			end
			local rzadki = kafle[i].p.rzadkosc == "legendary" or kafle[i].p.rzadkosc == "unique"
			if rzadki then
				Odslona.dzwiek("blysk", 0.6)
				Odslona.dzwiek("fanfara", 0.5)
			end
			Odslona.dzwiek("pyk", 0.75, 0.95 + 0.1 * (#kafle - i))
			TS:Create(sc, TweenInfo.new(if rzadki then 0.5 else 0.32, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
			task.wait(if rzadki then 0.45 else 0.22)
		end
		for _, sc in skale do -- gdy okno zamknięto w połowie, następne otwarcie i tak rysuje nowe kafle
			if sc.Parent and sc.Scale == 0 then
				sc.Scale = 1
			end
		end
		Odslona.dzwiek("dzingiel", 0.55)
	end)
end

------------------------------------------------------------ kolejka wyników
-- jeden kafel na gatunek, od najrzadszego
local function zbierz(wyniki: { any }): { Kafel }
	local wg: { [string]: Kafel } = {}
	local kafle: { Kafel } = {}
	for _, w in ipairs(wyniki) do
		local p = OFERTA[w.pet]
		local k = wg[w.pet]
		if k then
			k.ile += 1
			k.nowy = k.nowy or w.nowy == true
		elseif p then
			local nowyKafel: Kafel = { p = p, ile = 1, nowy = w.nowy == true }
			wg[w.pet] = nowyKafel
			table.insert(kafle, nowyKafel)
		end
	end
	table.sort(kafle, function(a, b)
		return a.p.nr > b.p.nr
	end)
	return kafle
end

-- trzy pety do scenki paczki: najrzadsze, najpierw różne gatunki, w razie braku powtórki
local function najrzadsze(wyniki: { any }, kafle: { Kafel }): { any }
	local wybrane: { any } = {}
	local uzyte: { [any]: boolean } = {}
	for _, k in ipairs(kafle) do -- kafle: od najrzadszego
		for _, w in ipairs(wyniki) do
			if #wybrane < 3 and w.pet == k.p.pet and not uzyte[w] and (w.nowy == true or not k.nowy) then
				uzyte[w] = true
				table.insert(wybrane, w)
				break
			end
		end
	end
	for _, k in ipairs(kafle) do
		for _, w in ipairs(wyniki) do
			if #wybrane < 3 and w.pet == k.p.pet and not uzyte[w] then
				uzyte[w] = true
				table.insert(wybrane, w)
			end
		end
	end
	return wybrane
end

-- scenka wyklucia jednego jajka albo paczki (lista wyników); false, gdy nie może zagrać (wtedy zostaje karta / sama lista)
local function scenka(wynik: any, ile: number?): boolean
	local haczyk = script.Parent:FindFirstChild("WyklucieJajkaPremium")
	if not (haczyk and haczyk:IsA("BindableFunction")) then
		return false
	end
	local ok, zagrala = pcall(haczyk.Invoke, haczyk, wynik, SZANSE, ile)
	if not ok then
		warn("[WynikiJajkaPremium] scenka: " .. tostring(zagrala))
	end
	return ok and zagrala == true
end

local function pokaz(wyniki: { any }, bezScenki: boolean)
	local kafle = zbierz(wyniki)
	if #kafle == 0 then
		return
	end
	if #wyniki == 1 and not bezScenki and scenka(wyniki[1]) then
		gui:SetAttribute("Scenka", (tonumber(gui:GetAttribute("Scenka")) or 0) + 1) -- dla prób w Studio
	elseif #wyniki == 1 then
		local k = kafle[1]
		Kom.karta({ tytul = if k.nowy then "NEW PET!" else Dane.Jajko.nazwa, nazwa = k.p.nazwa, ikona = IkonyPetow[k.p.pet], rzadkosc = k.p.rzadkosc,
			podpis = k.p.premia, czas = KARTA_S })
	else
		if #wyniki >= 3 and not bezScenki and scenka(najrzadsze(wyniki, kafle), #wyniki) then
			gui:SetAttribute("Scenka", (tonumber(gui:GetAttribute("Scenka")) or 0) + 1)
		end
		pokazListe(kafle)
	end
	gui:SetAttribute("Ostatnie", #wyniki) -- dla prób w Studio
end

-- Karol 26.12.2026: gdy ekran jest wolny, a tylko kamera zajęta dłużej niż KAMERA_S, pokazujemy same pety bez scenki —
-- zapłacone jajka nie mogą zostać bez pokazania
local KAMERA_S = 8
local function wolnyEkran(bezKamery: boolean): boolean
	local hud = pg:FindFirstChild("HUD")
	local kamera = workspace.CurrentCamera
	return hud ~= nil and hud:IsA("ScreenGui") and hud.Enabled and player:GetAttribute("LoadingDone") == true
		and player:GetAttribute("BlokadaWalki") ~= true and (bezKamery or kamera ~= nil and kamera.CameraType == Enum.CameraType.Custom)
		and not r.otwarte() and not Odslona.trwa()
end

local czekaja: { any } = {}
local pilnuje = false
local function dodaj(wyniki: { any })
	for _, w in ipairs(wyniki) do
		if type(w) == "table" and type(w.pet) == "string" then
			table.insert(czekaja, w)
		end
	end
	if pilnuje or #czekaja == 0 then
		return
	end
	pilnuje = true
	task.spawn(function()
		local tKamery = os.clock()
		while #czekaja > 0 do
			if not wolnyEkran(true) then
				tKamery = os.clock()
			end
			local kameraWolna = wolnyEkran(false)
			if kameraWolna or os.clock() - tKamery > KAMERA_S then
				local teraz = czekaja
				czekaja = {}
				local ok, blad = pcall(pokaz, teraz, not kameraWolna)
				if not ok then
					warn("[WynikiJajkaPremium] " .. tostring(blad))
				end
				tKamery = os.clock()
			end
			task.wait(0.25)
		end
		pilnuje = false
	end)
end

task.spawn(function()
	local e = RS:WaitForChild("SklepRobuxZdarzenie", 120)
	if e and e:IsA("RemoteEvent") then
		e.OnClientEvent:Connect(function(rodzaj: any, _id: any, wyniki: any)
			if rodzaj == "jajko" and type(wyniki) == "table" then
				dodaj(wyniki)
			end
		end)
	end
end)

-- pierwsze otwarcie sklepu wczytuje modele jajka i petów, żeby scenka po zakupie miała od razu tekstury
task.spawn(function()
	local sklep = pg:WaitForChild("SklepRobux", 120)
	if sklep and sklep:IsA("ScreenGui") then
		while not sklep.Enabled do
			sklep:GetPropertyChangedSignal("Enabled"):Wait()
		end
		Odslona.przygotuj()
		;(require(script.Parent:WaitForChild("ScenaJajkaPremium")) :: any).przygotuj()
	end
end)

-- przycisk HUD otwiera swoje okno: lista ustępuje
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
