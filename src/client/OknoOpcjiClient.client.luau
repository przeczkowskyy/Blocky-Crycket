--!strict
--[[
	OknoOpcjiClient — przycisk opcji w prawym górnym rogu HUD i okno OPTIONS według przyjętej makiety 47 (D-312,
	Paweł 20.12.2026: „akceptuję makiety, możesz budować w studio”). Opis: B&C/UI/Okno opcji, changelog i kody (propozycja).md.

	- Rama okna i pigułki: części wspólne Candy (CandyRama, CandyMale, Shared.CandyKit); ikony (zębatka, nutka, głośnik,
	  gałka suwaka): arkusz Shared.OpcjeDane wycięty z makiety. ScreenGui „Opcje” tworzy ten skrypt.
	- SETTINGS: suwaki Music i Sounds (0–100 co 5) — dwie grupy dźwięku w SoundService: OpcjeMuzyka (dźwięki z folderu
	  MuzykaLokalna pakietu swiat/dzwiek_gra) i OpcjeEfekty (każdy inny Sound bez własnej grupy; grupa DzwiekiUI
	  przechodzi pod nią). AUTO-SELL: przełącznik i próg „Sell everything below” — ustawienia idą do modułu
	  AutoSprzedaz, sprzedaje okno kuźni po karcie wyniku.
	- CHANGELOG: wpisy z Shared.Changelog; gdy najnowszego gracz nie widział, na zębatce i zakładce jest czerwona
	  kropka, a okno otwiera się samo po wejściu (nie w poradniku, nie w walce, nie przy innym otwartym oknie).
	  Nowy gracz (poziom 1, nic jeszcze nie widział) nie dostaje okna — wpis oznacza się po cichu.
	- Zapis: ReplicatedStorage/Opcje (src/server/Opcje) — „ustaw” po puszczeniu suwaka / kliknięciu, „widzial” po
	  obejrzeniu zakładki CHANGELOG.
	- Otwieranie: zębatka (ReplicatedStorage.HUDButtonPressed „Options” — inne okna zamykają się jak przy przyciskach
	  HUD). Zamykanie: X, tło, Esc, GOT IT!, inny przycisk HUD.
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")
local TS = game:GetService("TweenService")
local UIS = game:GetService("UserInputService")

local Shared = RS:WaitForChild("Shared")
local Kit = require(Shared:WaitForChild("CandyKit")) :: any
local D = require(Shared:WaitForChild("OpcjeDane")) :: any
local Changelog = require(Shared:WaitForChild("Changelog")) :: any
local Rama = require(script.Parent:WaitForChild("CandyRama")) :: any
local Male = require(script.Parent:WaitForChild("CandyMale")) :: any
local Auto = require(script.Parent:WaitForChild("AutoSprzedaz")) :: any
local CandyOkno = require(Shared:WaitForChild("CandyOkno")) :: any

local player = Players.LocalPlayer
local pg = player:WaitForChild("PlayerGui")
local new, napis, tresc, plytka = Rama.new, Rama.napis, Rama.tresc, Rama.plytka
local SRODEK = Vector2.new(0.5, 0.5)
local CZERWONY = Color3.fromRGB(232, 56, 64)
-- Paweł 24.12 (pkt 8, „źle przycięte guziki”): progi, przełącznik i wypełnienie suwaka z czystej białej pigułki Indexu
-- (Kit.Okna.Indeks.Plakietka, barwiona) — pigułki MalePigulkaBiala / Szara miały dziurki na łukach, a CandyPillGreen
-- płaski czarny pasek pod spodem
local ZIELEN, SZARY_PIGULKI = Color3.fromRGB(96, 214, 80), Color3.fromRGB(190, 197, 212)
local QUICK = TweenInfo.new(0.14, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local NAJNOWSZY: string = if Changelog[1] then Changelog[1].id else ""

local stan = { muzyka = D.Domyslne.muzyka, dzwieki = D.Domyslne.dzwieki, auto = D.Domyslne.auto, prog = D.Domyslne.prog,
	widziany = NAJNOWSZY, wczytane = false }

------------------------------------------------------------------ dźwięk: dwie grupy głośności
local function grupa(nazwa: string): SoundGroup
	local g = SoundService:FindFirstChild(nazwa)
	if g and g:IsA("SoundGroup") then
		return g
	end
	local n = Instance.new("SoundGroup")
	n.Name = nazwa
	n.Parent = SoundService
	return n
end
local gMuzyka, gEfekty = grupa("OpcjeMuzyka"), grupa("OpcjeEfekty")

local function przypisz(o: Instance)
	if not o:IsA("Sound") then
		return
	end
	if o:FindFirstAncestor("MuzykaLokalna") then
		o.SoundGroup = gMuzyka
	elseif o.SoundGroup == nil then
		o.SoundGroup = gEfekty
	end
end
local function ustawGlosnosc()
	gMuzyka.Volume = stan.muzyka / 100
	gEfekty.Volume = stan.dzwieki / 100
end
ustawGlosnosc()
task.spawn(function()
	local korzenie: { Instance } = { SoundService, pg, RS, workspace }
	local ps = player:FindFirstChild("PlayerScripts")
	if ps then
		table.insert(korzenie, ps)
	end
	for _, k in ipairs(korzenie) do
		k.DescendantAdded:Connect(przypisz)
	end
	for _, k in ipairs(korzenie) do
		for i, o in ipairs(k:GetDescendants()) do
			przypisz(o)
			if i % 20000 == 0 then
				task.wait()
			end
		end
	end
	local ui = SoundService:WaitForChild("DzwiekiUI", 30)
	if ui and ui:IsA("SoundGroup") then
		ui.Parent = gEfekty -- grupa w grupie: głośności się mnożą
	end
end)

------------------------------------------------------------------ serwer
local function wolaj(...: any): any
	local rf = RS:WaitForChild("Opcje", 30)
	if not (rf and rf:IsA("RemoteFunction")) then
		return { ok = false, powod = "brak" }
	end
	local arg = table.pack(...)
	local ok, w = pcall(function()
		return (rf :: RemoteFunction):InvokeServer(table.unpack(arg, 1, arg.n))
	end)
	return if ok and type(w) == "table" then w else { ok = false, powod = "blad" }
end

local nrWysylki = 0
local function wyslij()
	nrWysylki += 1
	local nr = nrWysylki
	task.delay(0.4, function()
		if nr ~= nrWysylki then
			return
		end
		for _ = 1, 5 do
			local w = wolaj("ustaw", { muzyka = stan.muzyka, dzwieki = stan.dzwieki, auto = stan.auto, prog = stan.prog })
			if w.ok or nr ~= nrWysylki or (w.powod ~= "wczytywanie" and w.powod ~= "za_szybko") then
				break
			end
			task.wait(1)
		end
	end)
end

------------------------------------------------------------------ okno
local gui = pg:FindFirstChild("Opcje") :: ScreenGui?
if not gui then
	gui = new("ScreenGui", { Name = "Opcje", ResetOnSpawn = false, IgnoreGuiInset = true, Enabled = false,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling, DisplayOrder = 27 }, pg)
end
local r = Rama.zbuduj(gui :: ScreenGui, { tytul = "OPTIONS" })
local panel, P, W = r.panel, r.P, r.W
local Q, O, S = Kit.Questy, Kit.Okna.Indeks, Kit.Okna.Sklep

local function ikona(rodzic: Instance, nazwa: string, props: { [string]: any }, klasa: string?): any
	local c = D.Ikony[nazwa]
	local p: { [string]: any } = { BackgroundTransparency = 1, Image = D.Arkusz, ImageRectOffset = Vector2.new(c[1], c[2]),
		ImageRectSize = Vector2.new(c[3], c[4]), ScaleType = Enum.ScaleType.Fit }
	for k, v in pairs(props) do
		p[k] = v
	end
	return new(klasa or "ImageLabel", p, rodzic)
end
-- napisy o stałym rozmiarze (pod UIScale okna TextScaled ścinał napisy na telefonie; okna Candy: co najmniej 36 px projektu)
local function bialy(rodzic: Instance, tekst: string, props: { [string]: any }, px: number): TextLabel
	local t = napis(rodzic, tekst, props, px, math.max(2.5, px * 0.09))
	t.TextScaled, t.TextSize = false, px
	return t
end
local function ciemny(rodzic: Instance, tekst: string, props: { [string]: any }, px: number): TextLabel
	local t = tresc(rodzic, tekst, props, px)
	t.TextScaled, t.TextSize = false, px
	return t
end
local function kropka(rodzic: Instance, pozycja: UDim2, bok: number, z: number): Frame
	local f = new("Frame", { Name = "Kropka", AnchorPoint = SRODEK, Position = pozycja, Size = UDim2.fromOffset(bok, bok),
		BackgroundColor3 = CZERWONY, ZIndex = z, Visible = false }, rodzic)
	new("UICorner", { CornerRadius = UDim.new(1, 0) }, f)
	new("UIStroke", { Color = Rama.INK, Thickness = math.max(2, bok * 0.08) }, f)
	local t = napis(f, "!", { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.9, 0.9), ZIndex = z + 1 }, bok * 0.7, 0)
	t.TextScaled, t.TextSize = false, math.floor(bok * 0.7)
	return f
end

-- zakładki
local X0, X1, Y0, Y1 = W[1] + 16, W[3] - 16, W[2] + 120, W[4] - 10
local function zakladka(nazwa: string, x: number, w: number, tekst: string): ImageButton
	local b = plytka(panel, Q.ZakladkaNiebieska, { Name = nazwa, Position = P(x, W[2] + 6), Size = UDim2.fromOffset(w, 104), ZIndex = 4 },
		50, 104 / Q.ZakladkaNiebieska[3], "ImageButton")
	-- Paweł 24.12 (pkt 8): dolne 2 px grafiki zakładki to postrzępiony brzeg (kreski pod guzikiem) — poza wycinkiem
	b.ImageRectSize = Vector2.new(Q.ZakladkaNiebieska[2], Q.ZakladkaNiebieska[3] - 2)
	bialy(b, tekst, { Name = "Label", AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, -30, 1, -20), ZIndex = 5 }, 46)
	Rama.sprezyna(b)
	return b
end
local tabUstawienia = zakladka("TabSettings", X0 + 6, 380, "SETTINGS")
local tabZmiany = zakladka("TabChangelog", X0 + 402, 420, "CHANGELOG")
local kropkaZakladki = kropka(tabZmiany, UDim2.new(1, -14, 0, 14), 50, 7)

local function strona(nazwa: string): Frame
	return new("Frame", { Name = nazwa, Position = P(X0, Y0), Size = UDim2.fromOffset(X1 - X0, Y1 - Y0), BackgroundTransparency = 1, ZIndex = 3 }, panel)
end
local stUstawienia, stZmiany = strona("Settings"), strona("Changelog")
local SW, SH = X1 - X0, Y1 - Y0

local function sekcja(rodzic: Instance, nazwa: string, x: number, w: number, etykieta: string, pigulka: any, szer: number): ImageLabel
	local p = plytka(rodzic, O.Panel, { Name = nazwa, Position = UDim2.fromOffset(x, 0), Size = UDim2.fromOffset(w, SH), ZIndex = 3 }, 40)
	local e = plytka(p, pigulka, { Name = "Label", Position = UDim2.fromOffset(22, 16), Size = UDim2.fromOffset(szer, 62), ZIndex = 4 }, nil, 62 / pigulka[3])
	bialy(e, etykieta, { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, -20, 1, -8), ZIndex = 5 }, 38)
	return p
end

------------------------------------------------------------------ SETTINGS: dźwięk
local LEWA_W = 736
local panelDzwieku = sekcja(stUstawienia, "Sound", 0, LEWA_W, "SOUND", S.SekcjaNiebieska, 210)
local suwaki: { [string]: () -> () } = {}
local ciagniety: ((x: number) -> ())? = nil

local function suwak(klucz: string, y: number, nazwaIkony: string, etykieta: string)
	local wiersz = new("Frame", { Name = "Row_" .. klucz, Position = UDim2.fromOffset(20, y - 70), Size = UDim2.fromOffset(LEWA_W - 40, 140),
		BackgroundTransparency = 1, ZIndex = 4 }, panelDzwieku)
	ikona(wiersz, nazwaIkony, { Name = "Icon", AnchorPoint = SRODEK, Position = UDim2.fromOffset(52, 70), Size = UDim2.fromOffset(88, 88), ZIndex = 5 })
	ciemny(wiersz, etykieta, { Name = "Name", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromOffset(106, 70), Size = UDim2.fromOffset(190, 60),
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 5 }, 46)
	local TX, TW, TH = 296, 232, 44
	local tor = Male.pigulka(wiersz, "Granatowa", { Name = "Track", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromOffset(TX, 70),
		Size = UDim2.fromOffset(TW, TH), ZIndex = 5 })
	local pelny = Male.pigulkaCzesc(wiersz, O.Plakietka, { Name = "Fill", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromOffset(TX, 70),
		Size = UDim2.fromOffset(TW, TH), ImageColor3 = ZIELEN, ZIndex = 6 })
	local galka = ikona(wiersz, "Galka", { Name = "Knob", AnchorPoint = SRODEK, Position = UDim2.fromOffset(TX, 70), Size = UDim2.fromOffset(84, 84), ZIndex = 7 })
	local liczba = bialy(wiersz, "100%", { Name = "Value", AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -2, 0, 70), Size = UDim2.fromOffset(112, 60),
		TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 5 }, 40)
	-- pole dotyku: cały pas suwaka (140 px projektu wysokości — na telefonie ok. 44 px ekranu)
	local pole = new("TextButton", { Name = "Hit", Position = UDim2.fromOffset(TX - 46, 0), Size = UDim2.fromOffset(TW + 92, 140), BackgroundTransparency = 1,
		Text = "", AutoButtonColor = false, ZIndex = 8 }, wiersz)
	pole:SetAttribute("BezDzwieku", true)
	local function rysuj()
		local v = (stan :: any)[klucz] / 100
		local w = math.floor(TW * v + 0.5)
		pelny.Visible = w >= TH -- krótsza od własnej wysokości pigułka nie ma kształtu
		pelny.Size = UDim2.fromOffset(math.max(w, TH), TH)
		galka.Position = UDim2.fromOffset(TX + w, 70)
		liczba.Text = string.format("%d%%", (stan :: any)[klucz])
	end
	local function zEkranu(x: number)
		local a, s = tor.AbsolutePosition.X, tor.AbsoluteSize.X
		if s < 1 then
			return
		end
		local v = math.clamp(math.floor(((x - a) / s) * 20 + 0.5) * 5, 0, 100)
		if v ~= (stan :: any)[klucz] then
			(stan :: any)[klucz] = v
			rysuj()
			ustawGlosnosc()
		end
	end
	pole.InputBegan:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then
			ciagniety = zEkranu
			zEkranu(input.Position.X)
		end
	end)
	suwaki[klucz] = rysuj
	rysuj()
end
suwak("muzyka", 250, "Nuta", "Music")
suwak("dzwieki", 430, "Glosnik", "Sounds")
UIS.InputChanged:Connect(function(input)
	if ciagniety and (input.UserInputType == Enum.UserInputType.MouseMovement or input.UserInputType == Enum.UserInputType.Touch) then
		ciagniety(input.Position.X)
	end
end)
UIS.InputEnded:Connect(function(input)
	if ciagniety and (input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch) then
		ciagniety = nil
		wyslij()
	end
end)

------------------------------------------------------------------ SETTINGS: auto-sprzedaż
local PX = LEWA_W + 18
local PRAWA_W = SW - PX
local panelAuto = sekcja(stUstawienia, "AutoSell", PX, PRAWA_W, "AUTO-SELL", S.SekcjaPomaranczowa, 270)
ciemny(panelAuto, "Auto-sell forged loot", { Name = "ToggleLabel", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromOffset(30, 140),
	Size = UDim2.fromOffset(PRAWA_W - 270, 60), TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 4 }, 44)
local przelacznik = Male.pigulkaCzesc(panelAuto, O.Plakietka, { Name = "Toggle", AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -28, 0, 140),
	Size = UDim2.fromOffset(210, 104), ImageColor3 = SZARY_PIGULKI, ZIndex = 4 }, "ImageButton")
local napisPrzelacznika = bialy(przelacznik, "OFF", { Name = "State", AnchorPoint = SRODEK, Position = UDim2.fromOffset(136, 50), Size = UDim2.fromOffset(110, 60), ZIndex = 6 }, 42)
local galkaPrzelacznika = ikona(przelacznik, "Galka", { Name = "Knob", AnchorPoint = SRODEK, Position = UDim2.fromOffset(54, 50), Size = UDim2.fromOffset(84, 84), ZIndex = 6 })
ciemny(panelAuto, "Sell everything below:", { Name = "BelowLabel", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromOffset(30, 228),
	Size = UDim2.fromOffset(PRAWA_W - 60, 54), TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 4 }, 40)

local progi: { [string]: { guzik: ImageButton, znak: ImageLabel, tekst: TextLabel, kolor: Color3 } } = {}
do
	local odst = 16
	local w = math.floor((PRAWA_W - 60 - odst) / 2)
	for i, p in ipairs(D.Progi) do
		local c, rz = (i - 1) % 2, (i - 1) // 2
		local kolor = Color3.fromHex(p.kolor)
		local b = Male.pigulkaCzesc(panelAuto, O.Plakietka, { Name = "Below_" .. p.id, Position = UDim2.fromOffset(30 + c * (w + odst), 262 + rz * (104 + 14)),
			Size = UDim2.fromOffset(w, 104), ImageColor3 = kolor, ZIndex = 4 }, "ImageButton")
		local t = bialy(b, p.nazwa, { Name = "Label", AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.new(1, -40, 1, -16), ZIndex = 6 }, 42)
		local znak = new("ImageLabel", { Name = "Check", BackgroundTransparency = 1, Image = Kit.Ikona.Ptaszek, ScaleType = Enum.ScaleType.Fit,
			AnchorPoint = SRODEK, Position = UDim2.new(1, -18, 0, 16), Size = UDim2.fromOffset(62, 62), ZIndex = 7, Visible = false }, b)
		Rama.sprezyna(b)
		progi[p.id] = { guzik = b, znak = znak, tekst = t, kolor = kolor }
		b.Activated:Connect(function()
			if stan.prog ~= p.id then
				stan.prog = p.id
				Auto.ustaw(stan.auto, stan.prog)
				suwaki.auto()
				wyslij()
			end
		end)
	end
end
ciemny(panelAuto, "Equipped, Unique, S-grade and new items are never sold.", { Name = "Hint", Position = UDim2.fromOffset(30, 492), Size = UDim2.fromOffset(PRAWA_W - 60, 84),
	TextWrapped = true, TextColor3 = Rama.NIEB_TXT, TextXAlignment = Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Top, ZIndex = 4 }, 36)

suwaki.auto = function()
	przelacznik.ImageColor3 = if stan.auto then ZIELEN else SZARY_PIGULKI
	napisPrzelacznika.Text = if stan.auto then "ON" else "OFF"
	napisPrzelacznika.Position = UDim2.fromOffset(if stan.auto then 74 else 136, 50)
	TS:Create(galkaPrzelacznika, QUICK, { Position = UDim2.fromOffset(if stan.auto then 156 else 54, 50) }):Play()
	local SZARY = Color3.fromRGB(150, 158, 172)
	for id, g in pairs(progi) do
		local wybrany = id == stan.prog
		g.znak.Visible = wybrany and stan.auto
		g.guzik.ImageColor3 = if not stan.auto then g.kolor:Lerp(SZARY, 0.75) elseif wybrany then g.kolor else g.kolor:Lerp(SZARY, 0.45)
		g.tekst.TextTransparency = if stan.auto and wybrany then 0 else 0.25
	end
end
przelacznik.Activated:Connect(function()
	stan.auto = not stan.auto
	Auto.ustaw(stan.auto, stan.prog)
	suwaki.auto()
	wyslij()
end)
suwaki.auto()

------------------------------------------------------------------ CHANGELOG
local LISTA_H = SH - 124
local listaZmian = new("ScrollingFrame", { Name = "List", Position = UDim2.fromOffset(0, 0), Size = UDim2.fromOffset(SW, LISTA_H), BackgroundTransparency = 1,
	BorderSizePixel = 0, ScrollingDirection = Enum.ScrollingDirection.Y, ScrollBarThickness = 22, ScrollBarImageColor3 = Rama.GRANAT,
	CanvasSize = UDim2.fromOffset(0, 0), AutomaticCanvasSize = Enum.AutomaticSize.Y, ZIndex = 3 }, stZmiany)
new("UIListLayout", { Padding = UDim.new(0, 16), SortOrder = Enum.SortOrder.LayoutOrder }, listaZmian)
local naklejkaNowe: ImageLabel? = nil
local tytulNowego: TextLabel? = nil -- tytuł najnowszego wpisu: odsunięty tylko wtedy, gdy obok jest naklejka NEW
for i, wpis in ipairs(Changelog) do
	local plyta = plytka(listaZmian, O.Panel, { Name = "Entry_" .. wpis.id, Size = UDim2.fromOffset(SW - 36, 0), AutomaticSize = Enum.AutomaticSize.Y,
		LayoutOrder = i, ZIndex = 3 }, 40)
	-- treść w osobnej ramce: układ listy nie może leżeć wprost na płycie, bo przesunąłby jej obrys (ObrysyOkienClient)
	local k = new("Frame", { Name = "Body", Size = UDim2.fromScale(1, 0), AutomaticSize = Enum.AutomaticSize.Y, BackgroundTransparency = 1,
		ZIndex = 3 }, plyta)
	new("UIPadding", { PaddingLeft = UDim.new(0, 34), PaddingRight = UDim.new(0, 34), PaddingTop = UDim.new(0, 22), PaddingBottom = UDim.new(0, 26) }, k)
	new("UIListLayout", { Padding = UDim.new(0, 8), SortOrder = Enum.SortOrder.LayoutOrder }, k)
	local glowa = new("Frame", { Name = "Head", Size = UDim2.new(1, 0, 0, 64), BackgroundTransparency = 1, LayoutOrder = 0, ZIndex = 4 }, k)
	local tytul = bialy(glowa, wpis.tytul, { Name = "Title", Position = UDim2.fromOffset(0, 0), Size = UDim2.new(1, -180, 1, 0),
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 5 }, 48)
	ciemny(glowa, wpis.data, { Name = "Date", AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.new(0, 170, 1, 0),
		TextColor3 = Rama.NIEB_TXT, TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 5 }, 38)
	if i == 1 then
		local n = new("ImageLabel", { Name = "New", BackgroundTransparency = 1, Image = S.Naklejka[1], ScaleType = Enum.ScaleType.Fit, Rotation = -6,
			Position = UDim2.fromOffset(-14, -4), Size = UDim2.fromOffset(150, 150 * S.Naklejka[3] / S.Naklejka[2]), ZIndex = 6 }, glowa)
		bialy(n, "NEW", { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.46), Size = UDim2.fromScale(0.8, 0.7), ZIndex = 7 }, 38)
		naklejkaNowe, tytulNowego = n, tytul
	end
	for j, punkt in ipairs(wpis.punkty) do
		ciemny(k, "•  " .. punkt, { Name = "Point" .. j, Size = UDim2.new(1, 0, 0, 0), AutomaticSize = Enum.AutomaticSize.Y, TextWrapped = true,
			TextXAlignment = Enum.TextXAlignment.Left, LayoutOrder = j, ZIndex = 4 }, 40)
	end
end
local gotIt = plytka(stZmiany, S.Kup, { Name = "GotIt", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -4), Size = UDim2.fromOffset(380, 104), ZIndex = 4 },
	nil, 104 / S.Kup[3], "ImageButton")
bialy(gotIt, "GOT IT!", { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.46), Size = UDim2.new(1, -40, 1, -20), ZIndex = 5 }, 48)
Rama.sprezyna(gotIt)

------------------------------------------------------------------ zakładki, kropka, „widział”
local kropkaHud: Frame? = nil
local karta = "ustawienia"
local function nowosci(): boolean
	return stan.wczytane and NAJNOWSZY ~= "" and stan.widziany ~= NAJNOWSZY
end
local function odswiezKropki()
	local n = nowosci()
	kropkaZakladki.Visible = n
	if kropkaHud then
		kropkaHud.Visible = n
	end
	if naklejkaNowe and tytulNowego then
		naklejkaNowe.Visible = n
		tytulNowego.Position, tytulNowego.Size = UDim2.fromOffset(if n then 150 else 0, 0), UDim2.new(1, if n then -330 else -180, 1, 0)
	end
end
local function oznaczWidziane()
	if not nowosci() then
		return
	end
	stan.widziany = NAJNOWSZY
	odswiezKropki()
	task.spawn(function()
		for _ = 1, 5 do
			local w = wolaj("widzial", NAJNOWSZY)
			if w.ok or (w.powod ~= "wczytywanie" and w.powod ~= "za_szybko") then
				break
			end
			task.wait(1)
		end
	end)
end
local widzialTeraz = false
local function pokazKarte(k: string)
	karta = k
	stUstawienia.Visible, stZmiany.Visible = k == "ustawienia", k == "zmiany"
	tabUstawienia.Image = (if k == "ustawienia" then Q.ZakladkaZolta else Q.ZakladkaNiebieska)[1]
	tabZmiany.Image = (if k == "zmiany" then Q.ZakladkaZolta else Q.ZakladkaNiebieska)[1]
	if k == "zmiany" then
		listaZmian.CanvasPosition = Vector2.zero
		widzialTeraz = widzialTeraz or nowosci() -- kropka gaśnie przy zamknięciu okna, żeby naklejka NEW była widoczna
	end
end
tabUstawienia.Activated:Connect(function()
	pokazKarte("ustawienia")
end)
tabZmiany.Activated:Connect(function()
	pokazKarte("zmiany")
end)
pokazKarte("ustawienia")

local function otworz(k: string?)
	for _, rysuj in pairs(suwaki) do
		rysuj()
	end
	pokazKarte(k or (if nowosci() then "zmiany" else "ustawienia"))
	-- telefon: X co najmniej ok. 32 px ekranu (jak w sklepie)
	r.zamknijPrzycisk.Size = if CandyOkno.telefon() then UDim2.fromOffset(112, 112) else UDim2.fromOffset(96, 96)
	r.otworz()
end
gotIt.Activated:Connect(function()
	r.zamknij()
end)
-- zamknięcie każdą drogą (X, tło, Esc, GOT IT!): obejrzany changelog przestaje być nowością
gui:GetPropertyChangedSignal("Enabled"):Connect(function()
	if not (gui :: ScreenGui).Enabled and widzialTeraz then
		widzialTeraz = false
		oznaczWidziane()
	end
end)

------------------------------------------------------------------ przycisk w HUD i sygnał przycisków
local zdarzenie = RS:FindFirstChild("HUDButtonPressed")
task.spawn(function()
	local e = zdarzenie or RS:WaitForChild("HUDButtonPressed", 120)
	if not (e and e:IsA("BindableEvent")) then
		return
	end
	zdarzenie = e
	e.Event:Connect(function(nazwa)
		if nazwa == "Options" then
			if r.otwarte() then
				r.zamknij()
			else
				otworz()
			end
		elseif r.otwarte() then
			r.zamknij() -- inny przycisk HUD otwiera swoje okno
		end
	end)
end)

task.spawn(function()
	local hud = pg:WaitForChild("HUD", 120)
	if not hud then
		return
	end
	local stary = hud:FindFirstChild("OptionsButton")
	if stary then
		stary:Destroy()
	end
	-- kwadrat 8,5 % wysokości ekranu, co najmniej 44 px (dotyk); HUD leży w bezpiecznym obszarze pod paskiem Robloxa
	local b = ikona(hud, "Zebatka", { Name = "OptionsButton", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -14, 0.026, 0),
		Size = UDim2.fromScale(0.085, 0.085), SizeConstraint = Enum.SizeConstraint.RelativeYY, AutoButtonColor = false, ZIndex = 5 }, "ImageButton")
	new("UISizeConstraint", { MinSize = Vector2.new(44, 44), MaxSize = Vector2.new(110, 110) }, b)
	Rama.sprezyna(b)
	local k = new("Frame", { Name = "Kropka", AnchorPoint = SRODEK, Position = UDim2.fromScale(0.86, 0.14), Size = UDim2.fromScale(0.36, 0.36),
		BackgroundColor3 = CZERWONY, ZIndex = 6, Visible = false }, b)
	new("UICorner", { CornerRadius = UDim.new(1, 0) }, k)
	new("UIStroke", { Color = Rama.INK, Thickness = 2 }, k)
	new("TextLabel", { BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), FontFace = Rama.LG, Text = "!", TextColor3 = Color3.new(1, 1, 1),
		TextScaled = true, ZIndex = 7 }, k)
	kropkaHud = k
	odswiezKropki()
	-- administratorzy mają w tym rogu znaczek ADM (pakiet swiat/panel_admina): zębatka staje wtedy na lewo od niego
	local function ominAdm()
		local adm = pg:FindFirstChild("PanelAdmina")
		local o = adm and adm:FindFirstChild("Otworz")
		local zajete = if adm and adm:IsA("ScreenGui") and adm.Enabled and o and o:IsA("GuiObject") and o.Visible then o.AbsoluteSize.X + 12 else 0
		-- Karol 22.12 (zadanie: przegląd gry na telefonie): na telefonie zębatka przy samej górze (HUD zaczyna się pod paskiem
		-- Robloxa) — niżej wchodziła na otwartą szufladę questów
		b.Position = if CandyOkno.telefon() then UDim2.new(1, -14 - zajete, 0, -6) else UDim2.new(1, -14 - zajete, 0.026, 0)
	end
	ominAdm()
	pg.ChildAdded:Connect(function(c)
		if c.Name == "PanelAdmina" then
			task.wait(1)
			ominAdm()
		end
	end)
	task.delay(5, ominAdm)
	b.Activated:Connect(function()
		local e = zdarzenie
		if e and e:IsA("BindableEvent") then
			(e :: BindableEvent):Fire("Options")
		elseif r.otwarte() then
			r.zamknij()
		else
			otworz()
		end
	end)
end)

------------------------------------------------------------------ wczytanie ustawień i samo otwarcie changelogu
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
	local w: any = nil
	for _ = 1, 90 do
		w = wolaj("stan")
		if w.ok and w.wczytane then
			break
		end
		task.wait(1)
	end
	if not (w and w.ok) then
		return
	end
	stan.muzyka, stan.dzwieki, stan.auto, stan.wczytane = w.muzyka, w.dzwieki, w.auto == true, w.wczytane == true
	if D.CzyProg[w.prog] then
		stan.prog = w.prog
	end
	stan.widziany = if type(w.widziany) == "string" then w.widziany else ""
	ustawGlosnosc()
	Auto.ustaw(stan.auto, stan.prog)
	for _, rysuj in pairs(suwaki) do
		rysuj()
	end
	if not stan.wczytane then
		return
	end
	-- nowy gracz nie dostaje listy zmian: nie ma dla niego „przedtem”
	local poziom = player:GetAttribute("Level")
	if stan.widziany == "" and (type(poziom) ~= "number" or poziom <= 1) then
		oznaczWidziane()
		return
	end
	odswiezKropki()
	if not nowosci() then
		return
	end
	local spokojOd: number? = nil
	while nowosci() and not r.otwarte() do
		local wolno = player:GetAttribute("LoadingDone") == true and player:GetAttribute("PoradnikTrwa") ~= true and not innyEkran()
		if not wolno then
			spokojOd = nil
		else
			spokojOd = spokojOd or os.clock()
			if os.clock() - (spokojOd :: number) >= 2.5 then
				otworz("zmiany")
				break
			end
		end
		task.wait(0.5)
	end
end)
