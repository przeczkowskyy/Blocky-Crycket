--!strict
--[[
	SklepRobuxClient — okno sklepu za Robuxy w stylu Candy Sky według przyjętej makiety 11 (D-260, Paweł 8.12):
	BUNDLES, GAME PASSES i DIAMONDS na jednym ekranie, karty z ikoną, opisem i zielonym guzikiem ceny, naklejki,
	licznik Diamentów z „+”, zakapturzony handlarz zagląda zza górnej krawędzi okna nad „PSSST... WANNA BUY?”.

	- Okno buduje ten skrypt z części wygenerowanych według makiety (Shared.CandyKit.Okna, rama: CandyRama);
	  ScreenGui „SklepRobux” z src/gui/SklepRobux.model.json jest pustą powłoką.
	- Oferta: Shared.SklepRobuxDane — ATRAPY (produkt = 0): guzik ceny tylko zmienia napis handlarza. Prawdziwy
	  zakup dojdzie razem z serwerem (ProcessReceipt); ten skrypt sam niczego nie sprzedaje.
	- Otwieranie: przycisk „Shop” w HUD (ReplicatedStorage.HUDButtonPressed). Zamykanie: X, tło, Esc, znów „Shop”.
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local TS = game:GetService("TweenService")

local Shared = RS:WaitForChild("Shared")
local Dane = require(Shared:WaitForChild("SklepRobuxDane")) :: any
local Icons = require(Shared:WaitForChild("SkillTreeIcons")) :: any
local Kit = require(Shared:WaitForChild("CandyKit")) :: any
local Liczby = require(Shared:WaitForChild("Liczby")) :: any
local Rama = require(script.Parent:WaitForChild("CandyRama")) :: any

local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui"):WaitForChild("SklepRobux") :: ScreenGui
local S = Kit.Okna.Sklep
local new, napis, tresc, plytka = Rama.new, Rama.napis, Rama.tresc, Rama.plytka
local ZOLTY = Color3.fromHex("FFD24A")
local POP = TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out)

local r = Rama.zbuduj(gui, { tytul = "SHOP" })
local panel, P = r.panel, r.P

------------------------------------------------------------ nagłówek: handlarz, „PSSST...”, licznik Diamentów
-- handlarz stoi ZA płytą okna (ZIndex 0): spod górnej krawędzi wystaje tylko kaptur ze ślepiami
local hw = 176
local handlarz = new("ImageLabel", { Name = "Handlarz", BackgroundTransparency = 1, Image = S.Handlarz[1], AnchorPoint = Vector2.new(0.5, 1),
	Position = P(292, 112), Size = UDim2.fromOffset(hw, hw * S.Handlarz[3] / S.Handlarz[2]), ZIndex = 0 }, panel)
local pssst = plytka(panel, S.Pssst, { Name = "Pssst", AnchorPoint = Vector2.new(0.5, 0.5), Position = P(297, 143),
	Size = UDim2.fromOffset(326, 52), ZIndex = 6 }, nil, 52 / S.Pssst[3])
local pssstTekst = napis(pssst, "PSSST... WANNA BUY?", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
	Size = UDim2.fromScale(0.88, 0.62), TextColor3 = ZOLTY, ZIndex = 7 }, 28, 3)

local licznik = new("ImageLabel", { Name = "Gems", BackgroundTransparency = 1, Image = S.Licznik[1], AnchorPoint = Vector2.new(0.5, 0.5),
	Position = P(1530, 143), Size = UDim2.fromOffset(250, 250 * S.Licznik[3] / S.Licznik[2]), ScaleType = Enum.ScaleType.Fit, ZIndex = 6 }, panel)
new("ImageLabel", { Name = "Gem", BackgroundTransparency = 1, Image = S.Diament[1], AnchorPoint = Vector2.new(0.5, 0.5),
	Position = P(1404, 140), Size = UDim2.fromOffset(70, 70 * S.Diament[3] / S.Diament[2]), ScaleType = Enum.ScaleType.Fit, ZIndex = 7 }, panel)
local liczbaGemow = napis(licznik, "0", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.47, 0.5),
	Size = UDim2.fromScale(0.5, 0.6), ZIndex = 7 }, 32, 3)
-- „+” na prawym końcu licznika: pokazuje sekcję DIAMONDS (wszystko jest na jednym ekranie)
local plus = new("ImageButton", { Name = "Plus", BackgroundTransparency = 1, AutoButtonColor = false, AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.fromScale(0.865, 0.5), Size = UDim2.fromScale(0.25, 1.15), Image = "", ZIndex = 8 }, licznik)

local function odswiezGemy()
	local g = player:GetAttribute("Gems")
	liczbaGemow.Text = Liczby.skrot(if type(g) == "number" then g else 0)
end
player:GetAttributeChangedSignal("Gems"):Connect(odswiezGemy)
odswiezGemy()

local napisId = 0
local function powiedz(s: string)
	napisId += 1
	local moj = napisId
	pssstTekst.Text = s
	local sc = pssst:FindFirstChildOfClass("UIScale") or new("UIScale", {}, pssst)
	sc.Scale = 0.85
	TS:Create(sc, POP, { Scale = 1 }):Play()
	local hs = handlarz:FindFirstChildOfClass("UIScale") or new("UIScale", {}, handlarz)
	hs.Scale = 1.12
	TS:Create(hs, POP, { Scale = 1 }):Play()
	task.delay(2.4, function()
		if moj == napisId then
			pssstTekst.Text = "PSSST... WANNA BUY?"
		end
	end)
end

local function kup(pozycja: any)
	if pozycja.produkt == 0 then
		powiedz("NOT YET... COME BACK SOON!")
		return
	end
	-- prawdziwy zakup: dopiero z serwerem (ProcessReceipt) — do tego czasu nic nie wywołujemy
	powiedz("COMING SOON!")
end

------------------------------------------------------------ sekcje i karty (piksele makiety, pole okna Kit.Okna.Wnetrze)
local W = r.W
local X0, X1 = W[1] + 14, W[3] - 14
local SZER_ETYKIETY = { Bundles = 178, Passes = 226, Gems = 196 }
local KARTA_H, ODST = 172, 16
local KARTA = S.Karta
local kartyDiamentow: { GuiObject } = {}

local function karta(p: any, x: number, y: number, w: number, waska: boolean, sekcjaId: string)
	local k = plytka(panel, KARTA, { Name = "Karta_" .. p.id, Position = P(x, y), Size = UDim2.fromOffset(w, KARTA_H), ZIndex = 3 }, 34, 0.8)
	if sekcjaId == "Gems" then
		table.insert(kartyDiamentow, k)
	end
	local bok = KARTA_H - 16
	local ramka = new("ImageLabel", { Name = "IconBox", BackgroundTransparency = 1, Image = S.RamkaIkony[1], ScaleType = Enum.ScaleType.Stretch,
		Position = UDim2.fromOffset(8, 8), Size = UDim2.fromOffset(bok, bok), ZIndex = 4 }, k)
	new("ImageLabel", { Name = "Icon", BackgroundTransparency = 1, Image = Icons[p.ikona] or "", ScaleType = Enum.ScaleType.Fit,
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.84, 0.84), ZIndex = 5 }, ramka)
	if p.naklejka then
		local n = new("ImageLabel", { Name = "Sticker", BackgroundTransparency = 1, Image = S.Naklejka[1], ScaleType = Enum.ScaleType.Fit,
			Position = UDim2.fromOffset(-8, -12), Size = UDim2.fromOffset(122, 122 * S.Naklejka[3] / S.Naklejka[2]), ZIndex = 6 }, k)
		napis(n, p.naklejka, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.fromScale(0.8, 0.46),
			Rotation = -9, ZIndex = 7 }, 20, 2)
	end
	local tx = bok + 26
	napis(k, p.nazwa, { Name = "Name", Position = UDim2.fromOffset(tx, 12), Size = UDim2.new(1, -tx - 12, 0, if waska then 36 else 44),
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 5 }, if waska then 34 else 42, 3)
	local opis = tresc(k, p.opis, { Name = "Desc", Position = UDim2.fromOffset(tx, if waska then 50 else 60),
		Size = UDim2.new(1, -tx - 14, 0, if waska then 54 else 40), TextXAlignment = Enum.TextXAlignment.Left,
		TextYAlignment = Enum.TextYAlignment.Top, TextWrapped = true, ZIndex = 5 }, if waska then 21 else 25)
	opis.TextScaled = true
	local gw, gh = if waska then 148 else 210, if waska then 52 else 60
	local guzik = plytka(k, S.Kup, { Name = "Buy", AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -12, 1, -12),
		Size = UDim2.fromOffset(gw, gh), ZIndex = 6 }, nil, gh / S.Kup[3], "ImageButton")
	local cena = Instance.new("Frame")
	cena.BackgroundTransparency = 1
	cena.AnchorPoint = Vector2.new(0.5, 0.5)
	cena.Position = UDim2.fromScale(0.5, 0.47)
	cena.Size = UDim2.fromScale(0.9, 0.66)
	cena.ZIndex = 7
	new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center,
		VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 6), SortOrder = Enum.SortOrder.LayoutOrder }, cena)
	new("ImageLabel", { Name = "Robux", BackgroundTransparency = 1, Image = S.Robux[1], ScaleType = Enum.ScaleType.Fit, LayoutOrder = 1,
		Size = UDim2.fromOffset(gh * 0.5, gh * 0.5), ZIndex = 7 }, cena)
	local t = napis(cena, tostring(p.cena), { Name = "Price", LayoutOrder = 2, Size = UDim2.fromOffset(gw * 0.5, gh * 0.62),
		TextXAlignment = Enum.TextXAlignment.Left, AutomaticSize = Enum.AutomaticSize.X, ZIndex = 7 }, gh * 0.6, 3)
	t.TextScaled = false
	t.TextSize = math.floor(gh * 0.56)
	t.Size = UDim2.fromOffset(0, gh * 0.62)
	cena.Parent = guzik
	Rama.sprezyna(guzik)
	guzik.Activated:Connect(function()
		kup(p)
	end)
end

do
	local y = W[2] + 10
	for _, sekcja in ipairs(Dane.Sekcje) do
		local sw = SZER_ETYKIETY[sekcja.id] or 200
		local pig = S["Sekcja" .. sekcja.kolor] or S.SekcjaNiebieska
		local e = plytka(panel, pig, { Name = "Sekcja_" .. sekcja.id, Position = P(X0, y), Size = UDim2.fromOffset(sw, 40), ZIndex = 4 },
			nil, 40 / pig[3])
		napis(e, sekcja.tytul, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.84, 0.66),
			ZIndex = 5 }, 26, 2.5)
		y += 46
		local n = #sekcja.pozycje
		local w = (X1 - X0 - (n - 1) * ODST) / n
		for i, p in ipairs(sekcja.pozycje) do
			karta(p, X0 + (i - 1) * (w + ODST), y, w, n >= 4, sekcja.id)
		end
		y += KARTA_H + 12
	end
end

plus.Activated:Connect(function()
	for _, k in ipairs(kartyDiamentow) do
		local sc = k:FindFirstChildOfClass("UIScale") or new("UIScale", {}, k)
		sc.Scale = 1.06
		TS:Create(sc, POP, { Scale = 1 }):Play()
	end
	powiedz("DIAMONDS? RIGHT HERE!")
end)

------------------------------------------------------------ otwieranie (przycisk Shop w HUD)
-- Paweł 1.12: „przy wchodzeniu do enchantera nie ma się otwierać sklep za Robuxy”. Pakiet bazaru Karola przy E
-- w budynku woła najpierw ReplicatedStorage.OknoMiejsca(id), a zaraz potem HUDButtonPressed(„Shop”), bo w jego danych
-- mag i zbrojmistrz mają hud = "Shop". Te miejsca mają własne okna, więc „Shop” tuż po nich ignorujemy.
local MIEJSCA_Z_WLASNYM_OKNEM = { sklep_magiczny = true, enchanter = true, zbrojownia = true }
local ostatnieMiejsce = -math.huge
task.spawn(function()
	local okna = RS:WaitForChild("OknoMiejsca", 120)
	if okna and okna:IsA("BindableEvent") then
		okna.Event:Connect(function(id)
			if MIEJSCA_Z_WLASNYM_OKNEM[id] then
				ostatnieMiejsce = os.clock()
			end
		end)
	end
end)

task.spawn(function()
	local e = RS:WaitForChild("HUDButtonPressed", 120)
	if e and e:IsA("BindableEvent") then
		e.Event:Connect(function(name)
			if name == "Shop" and os.clock() - ostatnieMiejsce < 0.5 then
				return
			end
			if name == "Shop" then
				if r.otwarte() then
					r.zamknij()
				else
					odswiezGemy()
					r.otworz()
				end
			elseif r.otwarte() then
				r.zamknij() -- inny przycisk HUD otwiera swoje okno
			end
		end)
	end
end)

-- wczytanie grafik okna z góry, żeby nie pojawiało się kawałkami
task.spawn(function()
	local lista = {}
	for _, d in ipairs(panel:GetDescendants()) do
		if d:IsA("ImageLabel") or d:IsA("ImageButton") then
			table.insert(lista, d)
		end
	end
	pcall(function()
		game:GetService("ContentProvider"):PreloadAsync(lista)
	end)
end)
