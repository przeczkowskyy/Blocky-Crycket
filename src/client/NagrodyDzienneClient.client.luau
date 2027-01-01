--!strict
--[[
	NagrodyDzienneClient — okno DAILY REWARDS i przycisk z kalendarzem w HUD, na lewo od zębatki opcji (Paweł
	26.12.2026, D-354). Zasady i liczby: Shared.NagrodyDzienneDane; o tym, co wolno odebrać, decyduje tylko serwer
	(src/server/NagrodyDzienne). ScreenGui „NagrodyDzienne” tworzy ten skrypt.

	- Siedem kafli: odebrane z ptaszkiem, dzisiejszy na złoto, następny z napisem TOMORROW. Po siódmym od nowa.
	- Raz na wejście okno otwiera się samo, gdy nagroda czeka: nie w poradniku, nie w walce, nie przy innym oknie.
	- Czerwone „!” na przycisku, dopóki nagroda czeka. W poradniku przycisku nie ma (D-330: jego koniec zeruje nagrody).
	- Otwieranie: przycisk (ReplicatedStorage.HUDButtonPressed „Daily”). Zamykanie: X, tło, Esc, inny przycisk HUD.
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local TS = game:GetService("TweenService")

local Shared = RS:WaitForChild("Shared")
local Kit = require(Shared:WaitForChild("CandyKit")) :: any
local Icons = require(Shared:WaitForChild("SkillTreeIcons")) :: any
local Liczby = require(Shared:WaitForChild("Liczby")) :: any
local Dane = require(Shared:WaitForChild("NagrodyDzienneDane")) :: any
local IkonyPetow = require(Shared:WaitForChild("IkonyPetow")) :: any
local Kuznia = require(Shared:WaitForChild("KuzniaDane")) :: any
local CandyOkno = require(Shared:WaitForChild("CandyOkno")) :: any
local Rama = require(script.Parent:WaitForChild("CandyRama")) :: any
local Male = require(script.Parent:WaitForChild("CandyMale")) :: any
local Kom = require(script.Parent:WaitForChild("CandyKomunikaty")) :: any

local player = Players.LocalPlayer
local pg = player:WaitForChild("PlayerGui")
local new, plytka = Rama.new, Rama.plytka
local SRODEK = Vector2.new(0.5, 0.5)
local CZERWONY = Color3.fromRGB(232, 56, 64)
local ZLOTY = Color3.fromRGB(255, 222, 84)
local KARTA = Kit.Okna.Sklep.Karta
local ILE = #Dane.NAGRODY
local SPOKOJ_S = 2.5 -- tyle bez innego okna, zanim okno otworzy się samo

local stan: any = nil -- ostatnia odpowiedź serwera { dzien, gotowa, zaS }
local koniecDoby = 0 -- os.clock(), kiedy zacznie się następny dzień
local wysylam = false

------------------------------------------------------------------ okno (piksele ekranu projektu 1920 × 1080)
local stare = pg:FindFirstChild("NagrodyDzienne")
if stare then
	stare:Destroy()
end
local gui = new("ScreenGui", { Name = "NagrodyDzienne", ResetOnSpawn = false, IgnoreGuiInset = true, Enabled = false,
	ZIndexBehavior = Enum.ZIndexBehavior.Sibling, DisplayOrder = 27 }, pg) :: ScreenGui
local r = Rama.zbuduj(gui, { tytul = "DAILY REWARDS" })
local panel, P = r.panel, r.P

-- napis o stałym rozmiarze (TextScaled pod UIScale okna ścinał napisy na telefonie); najmniejszy 40 px = ok. 12 px na A06
local function napis(rodzic: Instance, nazwa: string, x: number, y: number, w: number, px: number, z: number): TextLabel
	local t = Rama.napis(rodzic, "", { Name = nazwa, AnchorPoint = SRODEK, Position = UDim2.fromOffset(x, y),
		Size = UDim2.fromOffset(w, px * 1.2), ZIndex = z }, px, math.max(3, px * 0.09))
	t.TextScaled, t.TextSize = false, px
	return t
end
local function obraz(rodzic: Instance, nazwa: string, id: string?, x: number, y: number, bok: number, z: number): ImageLabel
	return new("ImageLabel", { Name = nazwa, BackgroundTransparency = 1, Image = id or "", ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK,
		Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(bok, bok), ZIndex = z }, rodzic)
end

type Kafel = { tlo: ImageLabel, ramka: Frame, dzien: TextLabel, rybki: TextLabel?, zaslona: Frame, ptaszek: ImageLabel, skala: UIScale }
local kafle: { Kafel } = {}
local X0, Y0, KW, KH, ODST = 206, 240, 322, 276, 16
local DUZY_X = X0 + 3 * (KW + ODST)
local DUZY_W, DUZY_H = 1714 - DUZY_X, 2 * KH + ODST

for i, n in ipairs(Dane.NAGRODY) do
	local duzy = i == ILE
	local w, h = if duzy then DUZY_W else KW, if duzy then DUZY_H else KH
	local x = if duzy then DUZY_X else X0 + ((i - 1) % 3) * (KW + ODST)
	local y = if duzy then Y0 else Y0 + ((i - 1) // 3) * (KH + ODST)
	local tlo = plytka(panel, KARTA, { Name = "Day" .. i, AnchorPoint = SRODEK, Position = P(x + w / 2, y + h / 2), Size = UDim2.fromOffset(w, h), ZIndex = 3 }, 34, 0.9)
	-- dzisiejszy dzień: ciepłe tło i złota ramka
	local ramka = new("Frame", { Name = "TodayFrame", AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, -8, 1, -8),
		BackgroundColor3 = Color3.fromRGB(255, 243, 196), BorderSizePixel = 0, Visible = false, ZIndex = 3 }, tlo)
	new("UICorner", { CornerRadius = UDim.new(0, 28) }, ramka)
	new("UIStroke", { Color = Color3.fromRGB(255, 184, 46), Thickness = 8 }, ramka)
	local k: any = { tlo = tlo, ramka = ramka, skala = new("UIScale", {}, tlo), dzien = napis(tlo, "Title", w / 2, if duzy then 50 else 40, w - 24, if duzy then 60 else 46, 5) }
	if duzy then
		-- 1.01.2027: siódmego dnia losowy legendarny pet, obok Diamenty i Rybki
		k.ikona = obraz(tlo, "Icon", if n.pety then IkonyPetow[Dane.PET_LASU] else Icons.ShopIconDailyChest, w / 2, 206, if n.pety then 236 else 300, 4)
		if n.pety then
			local nazwaPeta = napis(tlo, "Pet", w / 2, 350, w - 20, 48, 5)
			nazwaPeta.Text, nazwaPeta.TextColor3 = "LEGENDARY PET", Color3.fromRGB(255, 194, 61)
		end
		obraz(tlo, "Gems", Kit.Okna.Sklep.Diament[1], w / 2 - 136, 428, 74, 5)
		napis(tlo, "GemsValue", w / 2 + 44, 432, 270, 64, 5).Text = "+" .. Liczby.skrot(n.diamenty)
		obraz(tlo, "Fish", Kit.Menu.Rybka, w / 2 - 136, 512, 80, 5)
		k.rybki = napis(tlo, "FishValue", w / 2 + 44, 516, 270, 64, 5)
	else
		local ikona = if n.przedmiot then Icons.ShopIconDailyChest elseif n.boost then Icons.ShopIconPotionExp elseif n.diamenty then Icons.ShopIconGemsS else Kit.Menu.Rybka
		obraz(tlo, "Icon", ikona, w / 2, 138, 142, 4)
		local ile = napis(tlo, "Value", w / 2, 238, w - 20, if n.boost or n.przedmiot then 42 else 54, 5)
		if n.przedmiot then -- 1.01.2027: losowy przedmiot klasy gracza
			ile.Text = string.upper(n.przedmiot) -- bez „ITEM”: nie mieści się w kafelku
			for _, rz in ipairs(Kuznia.Rzadkosci) do
				if string.lower(rz.id) == n.przedmiot then
					ile.TextColor3 = rz.kolor
				end
			end
		elseif n.boost then
			ile.Text = "2X EXP " .. tostring(math.floor(n.boostS / 60)) .. " MIN"
		elseif n.diamenty then
			ile.Text = "+" .. Liczby.skrot(n.diamenty)
		else
			k.rybki = ile
		end
	end
	k.zaslona = new("Frame", { Name = "Claimed", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(196, 214, 236),
		BackgroundTransparency = 0.35, BorderSizePixel = 0, Visible = false, ZIndex = 6 }, tlo)
	new("UICorner", { CornerRadius = UDim.new(0, 34) }, k.zaslona)
	k.ptaszek = obraz(k.zaslona, "Check", Kit.Ikona.Ptaszek, w / 2, h / 2 + 8, if duzy then 200 else 124, 7)
	kafle[i] = k
end

local guzik = Male.pigulka(panel, "Zolta", { Name = "Claim", AnchorPoint = SRODEK, Position = P(960, 880), Size = UDim2.fromOffset(620, 104), ZIndex = 5 }, "ImageButton")
local guzikTekst = Rama.napis(guzik, "", { Name = "Label", AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.fromScale(0.94, 0.8), ZIndex = 7 }, 56, 5)
guzikTekst.TextScaled, guzikTekst.TextSize = false, 56
Rama.sprezyna(guzik)

------------------------------------------------------------------ rysowanie
local przyciskHud: ImageButton? = nil
local kropka: Frame? = nil

local function doJutra(): string
	local s = math.max(0, math.ceil(koniecDoby - os.clock()))
	return if s >= 3600 then string.format("NEXT IN %dH %dM", s // 3600, s % 3600 // 60) else string.format("NEXT IN %d MIN", math.max(1, math.ceil(s / 60)))
end

local function rysuj()
	local czeka = stan ~= nil and stan.gotowa == true
	if kropka then
		kropka.Visible = czeka
	end
	if przyciskHud then
		przyciskHud.Visible = player:GetAttribute("PoradnikTrwa") ~= true
	end
	if not stan then
		guzikTekst.Text = "LOADING..."
		return
	end
	-- dziś odebrany siódmy dzień: serwer pokazuje już dzień 1, a plansza zostaje pełna do północy
	local odebrane = if not stan.gotowa and stan.dzien == 1 then ILE else stan.dzien - 1
	local poziom = player:GetAttribute("Level")
	for i, k in ipairs(kafle) do
		local dzis = stan.gotowa and i == stan.dzien
		k.dzien.Text = if dzis then "TODAY" elseif not stan.gotowa and i == odebrane + 1 then "TOMORROW" else "DAY " .. i
		k.dzien.TextColor3 = if dzis then ZLOTY else Color3.new(1, 1, 1)
		k.ramka.Visible = dzis
		k.zaslona.Visible = i <= odebrane
		if Dane.NAGRODY[i].pety then -- ten pet, którego gracz dostanie: legenda z jego najlepszego jajka
			k.ikona.Image = IkonyPetow[Dane.najlepszyPet(player)] or k.ikona.Image
		end
		if k.rybki then
			k.rybki.Text = "+" .. Liczby.skrot(Dane.rybki(Dane.NAGRODY[i].walki, poziom))
		end
	end
	Male.ustawKolor(guzik, if stan.gotowa then "Zolta" else "Niebieska")
	guzikTekst.Text = if stan.gotowa then "CLAIM!" else doJutra()
end

local function przyjmij(w: any)
	stan = { dzien = w.dzien, gotowa = w.gotowa == true }
	koniecDoby = os.clock() + (tonumber(w.zaS) or 3600)
	rysuj()
end

local function wolaj(akcja: string): any
	local f = RS:WaitForChild("NagrodyDzienne", 30)
	if not (f and f:IsA("RemoteFunction")) then
		return { ok = false, powod = "brak" }
	end
	local ok, w = pcall(function()
		return (f :: RemoteFunction):InvokeServer(akcja)
	end)
	return if ok and type(w) == "table" then w else { ok = false, powod = "blad" }
end

local function odswiez(): boolean
	local w = wolaj("stan")
	if w.ok then
		przyjmij(w)
	end
	return w.ok == true
end

------------------------------------------------------------------ odbiór
guzik.Activated:Connect(function()
	if wysylam or not stan or not stan.gotowa then
		return
	end
	wysylam = true
	local w = wolaj("odbierz")
	wysylam = false
	if not w.ok then
		if w.powod == "jutro" then
			odswiez()
		else
			Kom.pokaz(if w.powod == "pelno" then "BAG FULL! FREE ONE SLOT FIRST" else "HMM... TRY AGAIN IN A MOMENT", { rodzaj = "uwaga", klucz = "nagroda_dzienna" })
		end
		return
	end
	przyjmij(w)
	local o = w.odebrano
	if type(o) ~= "table" then
		return
	end
	local k = kafle[o.dzien]
	if k then
		k.skala.Scale = 1.12
		TS:Create(k.skala, TweenInfo.new(0.4, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	end
	if o.diamenty > 0 then
		Kom.pokaz("+" .. Liczby.skrot(o.diamenty) .. " DIAMONDS", { rodzaj = "diamenty" })
	end
	if o.rybki > 0 then
		Kom.pokaz("+" .. Liczby.skrot(o.rybki) .. " FISH", { rodzaj = "ryby" })
	end
	for _, p in ipairs(o.pety or {}) do
		Kom.pokaz("NEW PET: " .. string.upper(p.nazwa), { rodzaj = "pet" })
	end
	if o.przedmiot then
		Kom.karta({ tytul = "DAILY REWARD!", nazwa = o.przedmiot.nazwa, ikona = o.przedmiot.ikona, rzadkosc = o.przedmiot.rzadkosc })
	end
	if o.boostS > 0 then
		Kom.pokaz("+" .. tostring(math.floor(o.boostS / 60)) .. " MIN OF 2X EXP", { rodzaj = "nagroda" })
	end
end)

------------------------------------------------------------------ otwieranie i przycisk w HUD
local function otworz()
	rysuj()
	-- telefon: X co najmniej ok. 32 px ekranu (jak w sklepie)
	r.zamknijPrzycisk.Size = if CandyOkno.telefon() then UDim2.fromOffset(112, 112) else UDim2.fromOffset(96, 96)
	r.otworz()
end

local zdarzenie: BindableEvent? = nil
task.spawn(function()
	local e = RS:WaitForChild("HUDButtonPressed", 120)
	if not (e and e:IsA("BindableEvent")) then
		return
	end
	zdarzenie = e
	e.Event:Connect(function(nazwa)
		if nazwa == "Daily" and not r.otwarte() then
			otworz()
		elseif r.otwarte() then
			r.zamknij()
		end
	end)
end)

task.spawn(function()
	local hud = pg:WaitForChild("HUD", 120)
	local opcje = hud and hud:WaitForChild("OptionsButton", 60)
	if not (hud and opcje and opcje:IsA("GuiObject")) then
		return
	end
	local stary = hud:FindFirstChild("DailyButton")
	if stary then
		stary:Destroy()
	end
	local b = new("ImageButton", { Name = "DailyButton", BackgroundTransparency = 1, AutoButtonColor = false, Image = Icons.ShopIconDailyCalendar or "",
		ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(1, 0), Size = opcje.Size, SizeConstraint = Enum.SizeConstraint.RelativeYY, ZIndex = 5 }, hud)
	new("UISizeConstraint", { MinSize = Vector2.new(44, 44), MaxSize = Vector2.new(110, 110) }, b)
	Rama.sprezyna(b)
	local k = new("Frame", { Name = "Kropka", AnchorPoint = SRODEK, Position = UDim2.fromScale(0.86, 0.14), Size = UDim2.fromScale(0.36, 0.36),
		BackgroundColor3 = CZERWONY, ZIndex = 6, Visible = false }, b)
	new("UICorner", { CornerRadius = UDim.new(1, 0) }, k)
	new("UIStroke", { Color = Rama.INK, Thickness = 2 }, k)
	new("TextLabel", { BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), FontFace = Rama.LG, Text = "!", TextColor3 = Color3.new(1, 1, 1),
		TextScaled = true, ZIndex = 7 }, k)
	-- zębatka przesuwa się przy znaczku ADM i na telefonie; kalendarz idzie za nią
	local function uloz()
		local p = opcje.Position
		b.Position = UDim2.new(p.X.Scale, p.X.Offset - opcje.AbsoluteSize.X - 10, p.Y.Scale, p.Y.Offset)
	end
	uloz()
	opcje:GetPropertyChangedSignal("Position"):Connect(uloz)
	opcje:GetPropertyChangedSignal("AbsoluteSize"):Connect(uloz)
	przyciskHud, kropka = b, k
	rysuj()
	b.Activated:Connect(function()
		if zdarzenie then
			zdarzenie:Fire("Daily")
		end
	end)
end)

for _, a in { "Level", "PoradnikTrwa" } do
	player:GetAttributeChangedSignal(a):Connect(rysuj)
end

local function innyEkran(): boolean
	local hud = pg:FindFirstChild("HUD")
	if not (hud and hud:IsA("ScreenGui") and hud.Enabled) then
		return true -- walka, scenka, wybór klasy: HUD schowany
	end
	for _, g in ipairs(pg:GetChildren()) do
		if g:IsA("ScreenGui") and g ~= gui and g.Enabled and g:FindFirstChild("Backdrop") and g:FindFirstChild("Holder") then
			return true -- otwarte inne okno Candy (CandyRama)
		end
	end
	return false
end

task.spawn(function()
	while not odswiez() do -- profil się wczytuje
		task.wait(2)
	end
	local pokazane = false
	local spokojOd: number? = nil
	while true do
		if stan.gotowa and not pokazane then
			if r.otwarte() then
				pokazane = true
			elseif player:GetAttribute("LoadingDone") ~= true or player:GetAttribute("PoradnikTrwa") == true or innyEkran() then
				spokojOd = nil
			else
				spokojOd = spokojOd or os.clock()
				if os.clock() - (spokojOd :: number) >= SPOKOJ_S then
					pokazane = true
					otworz()
				end
			end
		elseif not stan.gotowa then
			if os.clock() >= koniecDoby + 2 then
				if not odswiez() then
					task.wait(10)
				end
			elseif r.otwarte() then
				guzikTekst.Text = doJutra()
			end
		end
		task.wait(0.5)
	end
end)
