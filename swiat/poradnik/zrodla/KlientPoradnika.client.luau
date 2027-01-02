--[[
	KlientPoradnika — poradnik v3 u gracza (film i prowadzenie za rękę, Karol 2.01.2027; do tego dnia v2 z 14.12.2026;
	Script, RunContext = Client, w kontenerze Workspace/Poradnik). Nic nie pokazuje, dopóki serwer poradnika
	nie przyśle kroku (serwer decyduje, kto dostaje poradnik). Cudze ekrany (okna Pawła, HUD) tylko CZYTA: położenie
	przycisków i ich napisy; niczego w nich nie zmienia.

	Co rysuje (styl Candy Sky: LuckiestGuy, gruby ciemny obrys, strzałka z Shared.CandyKit.Male.StrzalkaDol):
		1. linijka celu u góry ekranu: numer kroku „STEP n/5” i cel jednym zdaniem (D-292, Karol 16.12: „nic za darmo” —
		   plakietki FREE nie ma; Rybki na kroki daje król po pierwszej rozmowie, wyskok „+N FISH”);
		2. żółty „!” nad celem w świecie (Karol 17.12.2026: „Wywal tą strzałkę. Wystarczy żółty wykrzyknik” — jak nad
		   królem bramy; w kroku „krol” bez znaku, bo król bramy ma swój), a cel walki (slime) zamiast znaku dostaje
		   migającą żółtą obwódkę (Highlight na widoku potwora); strzałka przy krawędzi ekranu, gdy cel jest poza kadrem;
		3. w oknach (kuźnia, mag, pety, HUD) strzałka i ramka na właściwym przycisku z krótkim podpisem;
		4. król (rig NPC z pakietu bramy) prowadzi gracza: po scence bramy przejmuje go od pakietu bramy (atrybut
		   D.brama.oddany), biegnie przed kotem do celu kroku, tam macha i mówi jedno zdanie w dymku; na końcu żegna się
		   i znika w iskrach;
		5. po wygranej ze slime'em wyskok „+6 SLIME GOO”; krok zagrody (Karol 17.12.2026: „po prostu pokaż, jak się
		   zakłada, i tyle. Zrób w oknie UI petów ruch muszką”): strzałka na PETS, a w oknie petów kursor przeciąga peta
		   z plecaka na EQUIPPED (bez planszy kart); pokaz trwa, aż gracz założy peta (Paweł 22.12), najwyżej D.pokaz.maks_s;
		6. bieg do celu (v3, Karol 2.01.2027: „to tepanie było niejasne dla ludzi”): po kroku, gdy nie ma scenek ani okien,
		   kot sam biegnie za królem z kamerą za plecami (moduł Prowadzenie), a u celu gracz dostaje sterowanie. Zasłona
		   i przeniesienie zostały tylko w pierwszym kroku (pod króla bramy); gdy gracz tam stoi bez ruchu, kot sam
		   podchodzi. Gracz daleko od celu i bez ruchu → król wraca i prowadzi jeszcze raz;
		7. na końcu krótki przelot kamery przez miasteczko (D.przelot): przy każdym budynku jedno zdanie;
		8. dymek odmowy, gdy serwer stanu gracza nie pozwolił wydać ani sprzedać Rybek przed końcem poradnika (atrybut
		   gracza D.odmowa.atrybut).
	Bez SKIP TUTORIAL (D-282, Karol 15.12: „Poradnik jest obowiązowy, nie da się go pominąć”); krok, który bardzo długo
	się nie kończy, kończy po cichu serwer (ciche zabezpieczenie) — klient dostaje po prostu następny krok.
	Wszystko chowa się na czas scenek i walk (kamera nie Custom, ekran walki, wybór klasy, pasy kinowe bramy) i gdy HUD
	jest schowany. Klient → serwer: "gotowy", "plansza", "pozegnanie", "skok" (położenie króla przy kroku „krol”).
	Haczyk testowy Sygnaly/SterowanieProbyKlienta: ("stan") → opis tego, co widać (próba w Play) · ("plansza") — koniec
	pokazu zakładania peta od razu.
]]
if not game:GetService("RunService"):IsStudio() then
	return
end

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local RS = game:GetService("ReplicatedStorage")

local gracz = Players.LocalPlayer
local kontener = script.Parent
local moduly = kontener:WaitForChild("Moduly")
local D = require(moduly:WaitForChild("DanePoradnika"))
local RigNpc = require(moduly:WaitForChild("RigNpc"))
local RIG = require(moduly:WaitForChild("RigKrola"))
local L = require(moduly:WaitForChild("LogikaPoradnika"))
local Prowadzenie = require(moduly:WaitForChild("Prowadzenie"))
local zdarzenia = kontener:WaitForChild("Zdalne"):WaitForChild("ZdarzeniaPoradnika")
-- @proby: haczyk testowy, w wydaniu wycięty (tools/publikacja_bc.py)
local sterowanie = kontener:WaitForChild("Sygnaly"):WaitForChild("SterowanieProbyKlienta") -- = dane.py → proby.klient
-- @/proby
local ekrany = gracz:WaitForChild("PlayerGui")

local U, T, O, CZ, W = D.ui, D.teksty, D.okna, D.czasy, D.walka
local FONT = Font.new(U.czcionka)
local function kolor(h)
	return Color3.fromHex(h)
end
local TUSZ, GRANAT, ZOLTY = kolor(U.tusz), kolor(U.granat), kolor(U.zolty)
local BIALY = kolor(U.bialy)
local UP = Vector3.yAxis
local ISKRY = "rbxasset://textures/particles/sparkles_main.dds"

-- części Candy Sky (tylko odczyt): strzałka, ikonki; ikona składnika z ikon drzewka (jak w oknie kuźni)
local Kit = nil
pcall(function()
	Kit = require(RS:WaitForChild("Shared", 10):WaitForChild("CandyKit", 10))
end)
local IKONA_SKLADNIKA = nil
pcall(function()
	IKONA_SKLADNIKA = require(RS:WaitForChild("Shared", 10):WaitForChild("SkillTreeIcons", 10))[D.kuznia.ikona]
end)
-- D-297 (Karol 17.12): krok drzewka prowadzi do SKILL SLOT I, potem do pierwszej umiejętności klasy — „klasa” w danych
-- = SkillTreeData[D.drzewko.klasowe][Class gracza]; stan zakupów z atrybutu gracza SkillTree (JSON {id = poziom})
local DRZEWO = nil
pcall(function()
	DRZEWO = require(RS:WaitForChild("Shared", 10):WaitForChild(D.drzewko.dane, 10))
end)
local HttpService = game:GetService("HttpService")
local function wezelGracza(w)
	if w == "klasa" then
		local mapa = DRZEWO and DRZEWO[D.drzewko.klasowe]
		return mapa and mapa[gracz:GetAttribute("Class")]
	end
	return w
end
local function poziomWezla(id)
	local ok, t = pcall(HttpService.JSONDecode, HttpService, gracz:GetAttribute("SkillTree") or "{}")
	return if ok and type(t) == "table" and type(t[id]) == "number" then t[id] else 0
end
local STRZALKA = Kit and Kit.Male and Kit.Male.StrzalkaDol
local STRZALKA_OBRAZ = STRZALKA and STRZALKA[1] or ""
local STRZALKA_PROP = if STRZALKA then STRZALKA[3] / STRZALKA[2] else 0.84

-- v3: nasza kamera — "bieg" (za królem) albo "przelot" (miasteczko); w biegu linijka celu, dymek króla i wyskoki zostają
local prowadzi = nil

------------------------------------------------------------------ pomocnicze GUI
local function nowy(klasa, wlasciwosci, rodzic)
	local o = Instance.new(klasa)
	for k, v in wlasciwosci do
		o[k] = v
	end
	if rodzic then
		o.Parent = rodzic
	end
	return o
end

local function obrys(o, grubosc, kol)
	return nowy("UIStroke", { Thickness = grubosc, Color = kol or TUSZ, LineJoinMode = Enum.LineJoinMode.Round,
		ApplyStrokeMode = if o:IsA("TextLabel") or o:IsA("TextButton") then Enum.ApplyStrokeMode.Contextual
			else Enum.ApplyStrokeMode.Border }, o)
end

local function rog(o, r)
	return nowy("UICorner", { CornerRadius = r or UDim.new(1, 0) }, o)
end

local function napis(rodzic, tekst, wl, grubosc)
	local l = nowy("TextLabel", { BackgroundTransparency = 1, FontFace = FONT, Text = tekst, TextScaled = true,
		TextColor3 = BIALY }, rodzic)
	for k, v in wl do
		l[k] = v
	end
	if grubosc then
		obrys(l, grubosc)
	end
	return l
end

local function okragla(o)
	return Vector2.new(math.floor(o.X + 0.5), math.floor(o.Y + 0.5))
end

------------------------------------------------------------------ ekran
local gui = nowy("ScreenGui", { Name = "Poradnik", IgnoreGuiInset = true, ResetOnSpawn = false, DisplayOrder = U.kolejnosc,
	ZIndexBehavior = Enum.ZIndexBehavior.Sibling, Enabled = false }, ekrany)
-- czarne pasy na czas biegu za królem (v3: „tutorial jako filmik”), od krawędzi do krawędzi, pod napisami poradnika
local pasy = nowy("ScreenGui", { Name = "PoradnikPasy", IgnoreGuiInset = true, ResetOnSpawn = false, DisplayOrder = U.kolejnosc - 1,
	Enabled = false }, ekrany)
pcall(function()
	pasy.ScreenInsets = Enum.ScreenInsets.None
end)
for i = 0, 1 do
	nowy("Frame", { Name = if i == 0 then "Gora" else "Dol", BackgroundColor3 = Color3.new(0, 0, 0), BorderSizePixel = 0,
		AnchorPoint = Vector2.new(0, i), Position = UDim2.fromScale(0, i), Size = UDim2.fromScale(1, 0) }, pasy)
end
local pasyNr = 0
local function wysunPasy(widac)
	pasyNr += 1
	local moj = pasyNr
	pasy.Enabled = true
	for _, f in pasy:GetChildren() do
		TweenService:Create(f, TweenInfo.new(U.pasy_s, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
			{ Size = UDim2.fromScale(1, if widac then U.pasy else 0) }):Play()
	end
	if not widac then
		task.delay(U.pasy_s + 0.05, function()
			if pasyNr == moj then
				pasy.Enabled = false
			end
		end)
	end
end
local skale = {} -- UIScale elementów: telefon mniejszy
local function skala(o)
	local s = nowy("UIScale", {}, o)
	table.insert(skale, s)
	return s
end
local function skalaEkranu()
	local kam = workspace.CurrentCamera
	local h = if kam then kam.ViewportSize.Y else 800
	return if h < U.telefon_wys then U.telefon_skala else math.clamp(h / 900, 0.85, 1.15)
end

-- 1. linijka celu: biała pigułka z obrysem, żółta plakietka kroku (FREE usunięte — D-292)
local pasek = nowy("Frame", { Name = "Cel", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, U.pasek_y),
	Size = UDim2.fromOffset(0, U.pasek_wys), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = BIALY,
	Visible = false, ZIndex = 2 }, gui)
rog(pasek)
obrys(pasek, 3)
nowy("UIGradient", { Rotation = 90, Color = ColorSequence.new(Color3.fromRGB(255, 255, 255), Color3.fromRGB(214, 234, 255)) }, pasek)
nowy("UIPadding", { PaddingLeft = UDim.new(0, 7), PaddingRight = UDim.new(0, 18) }, pasek)
nowy("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center,
	Padding = UDim.new(0, 10), SortOrder = Enum.SortOrder.LayoutOrder }, pasek)
local skalaPaska = skala(pasek)
local plakietka = nowy("Frame", { Name = "Krok", Size = UDim2.fromOffset(U.pasek_wys + 34, U.pasek_wys - 12), BackgroundColor3 = ZOLTY,
	LayoutOrder = 1, ZIndex = 3 }, pasek)
rog(plakietka)
obrys(plakietka, 2.5)
local plakietkaTekst = napis(plakietka, "", { Size = UDim2.new(1, -12, 0.74, 0), Position = UDim2.fromScale(0.5, 0.5),
	AnchorPoint = Vector2.new(0.5, 0.5), TextColor3 = GRANAT, ZIndex = 4 })
local tytul = nowy("TextLabel", { Name = "Tekst", BackgroundTransparency = 1, FontFace = FONT, TextSize = U.pasek_tekst,
	TextColor3 = GRANAT, Text = "", Size = UDim2.fromOffset(0, U.pasek_wys), AutomaticSize = Enum.AutomaticSize.X,
	LayoutOrder = 2, ZIndex = 3 }, pasek)
nowy("UISizeConstraint", { MaxSize = Vector2.new(U.pasek_maks, U.pasek_wys) }, tytul)

-- 2. strzałka przy krawędzi ekranu (cel poza kadrem)
local brzeg = nowy("ImageLabel", { Name = "Brzeg", AnchorPoint = Vector2.new(0.5, 0.5), BackgroundTransparency = 1,
	Image = STRZALKA_OBRAZ, Size = UDim2.fromOffset(U.strzalka_px, U.strzalka_px * STRZALKA_PROP), Visible = false,
	ZIndex = 5 }, gui)
local skalaBrzegu = skala(brzeg)

-- 3. wskaźnik w oknie: ramka na przycisku, strzałka i podpis
local ramka = nowy("Frame", { Name = "Ramka", BackgroundTransparency = 1, Visible = false, ZIndex = 30 }, gui)
rog(ramka, UDim.new(0, 16))
obrys(ramka, 4, ZOLTY)
local wskazStrzalka = nowy("ImageLabel", { Name = "WskazStrzalka", AnchorPoint = Vector2.new(0.5, 1), BackgroundTransparency = 1,
	Image = STRZALKA_OBRAZ, Size = UDim2.fromOffset(U.strzalka_px, U.strzalka_px * STRZALKA_PROP), Visible = false,
	ZIndex = 31 }, gui)
local skalaWskazu = skala(wskazStrzalka)
local wskazPodpis = nowy("Frame", { Name = "WskazPodpis", AnchorPoint = Vector2.new(0.5, 1), BackgroundColor3 = BIALY,
	Size = UDim2.fromOffset(0, U.napis_wys), AutomaticSize = Enum.AutomaticSize.X, Visible = false, ZIndex = 32 }, gui)
rog(wskazPodpis)
obrys(wskazPodpis, 3)
nowy("UIPadding", { PaddingLeft = UDim.new(0, 16), PaddingRight = UDim.new(0, 16) }, wskazPodpis)
local wskazTekst = nowy("TextLabel", { BackgroundTransparency = 1, FontFace = FONT, TextSize = 24, TextColor3 = GRANAT, Text = "",
	Size = UDim2.fromOffset(0, U.napis_wys), AutomaticSize = Enum.AutomaticSize.X, ZIndex = 33 }, wskazPodpis)
local skalaPodpisu = skala(wskazPodpis)

-- 4. wyskok nagrody
local nagroda = nowy("Frame", { Name = "Nagroda", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 84),
	Size = UDim2.fromOffset(440, 250), BackgroundTransparency = 1, Visible = false, ZIndex = 40 }, gui)
local skalaNagrody = skala(nagroda)
local blask = nowy("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.36), Size = UDim2.fromOffset(150, 150),
	BackgroundColor3 = ZOLTY, BackgroundTransparency = 0.15, ZIndex = 40 }, nagroda)
rog(blask)
obrys(blask, 4)
nowy("UIGradient", { Rotation = 90, Color = ColorSequence.new(Color3.fromRGB(255, 244, 170), Color3.fromRGB(255, 190, 60)) }, blask)
nowy("ImageLabel", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.78, 0.78),
	BackgroundTransparency = 1, Image = IKONA_SKLADNIKA or "", ScaleType = Enum.ScaleType.Fit, ZIndex = 41 }, blask)
local nagrodaTytul = napis(nagroda, "", { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.68),
	Size = UDim2.new(1, 0, 0, 52), TextColor3 = ZOLTY, ZIndex = 42 }, 4)
local nagrodaOpis = napis(nagroda, T.nagroda_opis, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0.68, 56),
	Size = UDim2.new(1, 0, 0, 30), ZIndex = 42 }, 3)

-- 5. pokaz zakładania peta (Karol 17.12.2026: „ruch muszką”): kursor chwyta peta z plecaka i przeciąga go na
-- EQUIPPED; pod kursorem półprzezroczysta kopia ikony peta, na miejscu docelowym żółty pierścień, podpis nad miejscem
local PK = D.pokaz
local pokazKursor = nowy("ImageLabel", { Name = "Kursor", AnchorPoint = Vector2.new(PK.grot[1], PK.grot[2]),
	BackgroundTransparency = 1, Image = PK.kursor, Size = UDim2.fromOffset(PK.kursor_px, PK.kursor_px),
	ScaleType = Enum.ScaleType.Fit, Visible = false, ZIndex = 37 }, gui)
local skalaKursora = nowy("UIScale", {}, pokazKursor)
local pokazDuch = nowy("ImageLabel", { Name = "Duch", AnchorPoint = Vector2.new(0.5, 0.5), BackgroundTransparency = 1,
	ScaleType = Enum.ScaleType.Fit, Visible = false, ZIndex = 36 }, gui)
local pokazPierscien = nowy("Frame", { Name = "Pierscien", AnchorPoint = Vector2.new(0.5, 0.5), BackgroundTransparency = 1,
	Visible = false, ZIndex = 35 }, gui)
rog(pokazPierscien, UDim.new(0.22, 0))
local pierscienObrys = obrys(pokazPierscien, 5, ZOLTY)
local pokazPodpis = nowy("Frame", { Name = "PokazPodpis", AnchorPoint = Vector2.new(0.5, 1), BackgroundColor3 = BIALY,
	Size = UDim2.fromOffset(0, U.napis_wys), AutomaticSize = Enum.AutomaticSize.X, Visible = false, ZIndex = 38 }, gui)
rog(pokazPodpis)
obrys(pokazPodpis, 3)
nowy("UIPadding", { PaddingLeft = UDim.new(0, 16), PaddingRight = UDim.new(0, 16) }, pokazPodpis)
nowy("TextLabel", { BackgroundTransparency = 1, FontFace = FONT, TextSize = 24, TextColor3 = GRANAT, Text = PK.napis,
	Size = UDim2.fromOffset(0, U.napis_wys), AutomaticSize = Enum.AutomaticSize.X, ZIndex = 39 }, pokazPodpis)
local skalaPokazu = skala(pokazPodpis)

-- 6. baner końca
local baner = nowy("Frame", { Name = "Koniec", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.3),
	Size = UDim2.fromOffset(640, 130), BackgroundTransparency = 1, Visible = false, ZIndex = 60 }, gui)
local skalaBanera = skala(baner)
napis(baner, T.koniec, { Size = UDim2.new(1, 0, 0, 74), TextColor3 = ZOLTY, ZIndex = 61 }, 5)
napis(baner, T.koniec_opis, { Position = UDim2.fromOffset(0, 82), Size = UDim2.new(1, 0, 0, 38), ZIndex = 61 }, 3)

-- 7. zasłona przejścia (przeniesienie do następnego celu, Karol 14.12: „żebym się teleportował… zamiast chodzić”)
local zaslona = nowy("Frame", { Name = "Przejscie", Size = UDim2.fromScale(1, 1), BackgroundColor3 = GRANAT,
	BackgroundTransparency = 1, BorderSizePixel = 0, Visible = false, ZIndex = 100 }, gui)
nowy("UIGradient", { Rotation = 90, Color = ColorSequence.new(Color3.fromRGB(46, 74, 140), Color3.fromRGB(20, 30, 70)) }, zaslona)

-- (D-282, Karol 15.12: poradnik obowiązkowy — przycisk SKIP TUTORIAL i okno potwierdzenia usunięte)
local function dopasuj()
	local s = skalaEkranu()
	for _, o in skale do
		o.Scale = s
	end
end
dopasuj()
if workspace.CurrentCamera then
	workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(dopasuj)
end

------------------------------------------------------------------ świat: kotwica znacznika, król
local lokalne = nowy("Folder", { Name = "PoradnikLokalne" }, workspace)
local kotwica = nowy("Part", { Name = "KotwicaPoradnika", Anchored = true, CanCollide = false, CanQuery = false,
	CanTouch = false, Transparency = 1, Size = Vector3.new(0.2, 0.2, 0.2) }, lokalne)
-- AlwaysOnTop: cel widać przez budynki; atrybut kontenera ZrzutyBezNaWierzchu (tylko próba) wyłącza to, bo narzędzie
-- zrzutów Studio nie rysuje BillboardGui z AlwaysOnTop
local znacznik = nowy("BillboardGui", { Name = "PoradnikZnacznik", Adornee = kotwica,
	AlwaysOnTop = kontener:GetAttribute("ZrzutyBezNaWierzchu") ~= true, LightInfluence = 0,
	ResetOnSpawn = false, MaxDistance = U.znacznik_zasieg, Size = UDim2.fromOffset(U.znak_px * 1.3, U.znak_px * 1.4),
	Enabled = false }, ekrany)
local znacznikWnetrze = nowy("Frame", { BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, znacznik)
local skalaZnacznika = skala(znacznikWnetrze)
skalaZnacznika.Scale = skalaEkranu()
-- Karol 17.12.2026: „Wywal tą strzałkę. Wystarczy żółty wykrzyknik” — taki sam „!” jak nad królem bramy (KrolBramy)
local znacznikTekst = napis(znacznikWnetrze, T.znak, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
	Size = UDim2.fromScale(0.9, 0.9), TextColor3 = ZOLTY }, U.znak_obrys_px)
TweenService:Create(nowy("UIScale", {}, znacznikTekst), TweenInfo.new(0.5, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true),
	{ Scale = U.znak_tetno }):Play()
-- obwódka celu walki (Karol 17.12.2026: „dodaj temu slimowi po prostu żółtą migającą obwódkę zamiast takiej strzałki”):
-- Highlight na lokalnym widoku potwora (LasPasGra/Widoki/<id> — model rysuje klient potworów w zasięgu widoku)
local obrysCelu = nowy("Highlight", { Name = "PoradnikObrys", FillColor = ZOLTY, OutlineColor = ZOLTY, FillTransparency = 1,
	OutlineTransparency = 1, DepthMode = Enum.HighlightDepthMode.AlwaysOnTop, Enabled = false }, lokalne)
-- Karol 18.12 (zadanie: slime w poradniku bardziej widoczny): światło celu walki — rodzic ustawiany przy zmianie celu
local swiatloCelu = Instance.new("PointLight")
swiatloCelu.Name = "PoradnikSwiatlo"
swiatloCelu.Color = ZOLTY
swiatloCelu.Range = U.obrys_swiatlo_zasieg
swiatloCelu.Brightness = 0
swiatloCelu.Shadows = false

local function iskry(cf, ile, kol)
	local a = nowy("Part", { Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, Transparency = 1,
		Size = Vector3.new(0.2, 0.2, 0.2), CFrame = cf }, lokalne)
	local e = nowy("ParticleEmitter", { Texture = ISKRY, Rate = 0, Lifetime = NumberRange.new(0.5, 1.1),
		Speed = NumberRange.new(4, 9), SpreadAngle = Vector2.new(180, 180), LightEmission = 1,
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.9), NumberSequenceKeypoint.new(1, 0) }),
		Color = ColorSequence.new(kol or Color3.fromRGB(255, 226, 120)) }, a)
	e:Emit(ile)
	task.delay(1.6, function()
		a:Destroy()
	end)
end

-- król: rig NPC (moduły skopiowane z pakietów npc_gra i brama_klodka), dymek nad głową, wzrok ku graczowi
local krol = nil -- { folder, model, u, cf, dymek, tekst, powital, tulow, glowa, znika, bieg (krok biegu), slychacDo }

local function usunKrola(efekt)
	local k = krol
	krol = nil
	if not k then
		return
	end
	if efekt and k.model and k.model.Parent then
		iskry(k.cf + UP * 3, 26)
	end
	if k.model then
		k.model:Destroy() -- w czasie cudzej scenki model jest poza folderem
	end
	if k.folder then
		k.folder:Destroy()
	end
end

-- dymek króla w pikselach ekranu: na telefonie mniejszy (15.12.2026, Galaxy A06 poziomo: 330 px zasłaniały pół ekranu
-- razem z licznikami HUD), tekst i tak skaluje się do chmury
local function skalaDymku()
	local kam = workspace.CurrentCamera
	local h = if kam then kam.ViewportSize.Y else 800
	-- Karol 19.12 (uwagi z gry na telefonie, zrzut z kroku 11): na iPhonie dymek miał ok. 275 × 92 pkt i zasłaniał liczniki
	-- HUD — teraz 338 px wysokości → 0,56, 393 px → 0,66 (napis dalej ok. 15 pkt)
	return if h < U.telefon_wys then math.clamp(h / 600, 0.5, 0.8) else skalaEkranu()
end

local function dymek(k, tekst)
	local glowa = k.u.kosci[RIG.glowa]
	local bb = nowy("BillboardGui", { Name = "PoradnikDymek", Adornee = glowa,
		AlwaysOnTop = kontener:GetAttribute("ZrzutyBezNaWierzchu") ~= true, LightInfluence = 0,
		ResetOnSpawn = false, Size = UDim2.fromOffset(330 * skalaDymku(), 112 * skalaDymku()),
		StudsOffsetWorldSpace = Vector3.new(0, 3.2 * D.krol.skala, 0),
		MaxDistance = 200, Enabled = false }, k.folder)
	local wn = nowy("Frame", { BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, bb)
	local s = nowy("UIScale", { Scale = 0.2 }, wn)
	local chmura = nowy("Frame", { Size = UDim2.new(1, 0, 1, -18), BackgroundColor3 = BIALY }, wn)
	rog(chmura, UDim.new(0, 24))
	obrys(chmura, 3)
	local ogon = nowy("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 1, -20), Size = UDim2.fromOffset(24, 24),
		Rotation = 45, BackgroundColor3 = BIALY, ZIndex = 0 }, wn)
	obrys(ogon, 3)
	nowy("Frame", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -16), Size = UDim2.fromOffset(40, 16),
		BackgroundColor3 = BIALY, BorderSizePixel = 0, ZIndex = 2 }, wn)
	nowy("TextLabel", { BackgroundTransparency = 1, FontFace = FONT, TextScaled = true, TextWrapped = true, Text = tekst,
		TextColor3 = GRANAT, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0.5, -9),
		Size = UDim2.new(1, -30, 1, -40), ZIndex = 3 }, wn)
	k.dymek, k.dymekSkala = bb, s
	return bb
end

-- nowe zdanie króla; przez `s` sekund widać je także z bliska (potem przy samym królu dymek znika)
local function mow(k, tekst, s)
	if k.dymek then
		k.dymek:Destroy()
		k.dymek = nil
	end
	if tekst then
		dymek(k, tekst)
	end
	k.slychacDo = os.clock() + (s or 0)
end

local function postawKrola(cf, tekst, cicho)
	usunKrola(false)
	if typeof(cf) ~= "CFrame" then
		return
	end
	local folder = nowy("Folder", { Name = "PoradnikKrol" })
	local model, u = RigNpc.zbuduj(RIG, D.krol.skala, "PoradnikKrol")
	model.Parent = folder
	RigNpc.ustaw(u, cf)
	RigNpc.graj(u, "spoczynek")
	RigNpc.krok(u, 0)
	local k = { folder = folder, model = model, u = u, cf = cf, tulow = 0, glowa = 0, powital = false }
	if tekst then
		dymek(k, tekst)
	end
	folder.Parent = lokalne
	krol = k
	if not cicho then
		iskry(cf + UP * 3, 18)
	end
end

local function wzrok(k, cel)
	if not cel then
		return 0, 0
	end
	local lp = k.cf:PointToObjectSpace(cel)
	local kat = math.clamp(math.atan2(-lp.X, -lp.Z), -math.rad(80), math.rad(80))
	return math.clamp(kat * 0.3, -math.rad(20), math.rad(20)), math.clamp(kat * 0.7, -math.rad(60), math.rad(60))
end

------------------------------------------------------------------ odczyt cudzych instancji i ekranów (bez zmian w nich)
local function sciezka(tekst)
	local o = workspace
	for _, n in string.split(tekst, "/") do
		o = o and o:FindFirstChild(n)
	end
	return o
end

local function punkt(o)
	if not o then
		return nil
	end
	if o:IsA("BasePart") then
		return o.Position
	elseif o:IsA("Model") then
		return o:GetPivot().Position
	end
	return nil
end

local function ekran(nazwa)
	local g = ekrany:FindFirstChild(nazwa)
	return if g and g:IsA("ScreenGui") and g.Enabled then g else nil
end

local function widoczny(o)
	while o and not o:IsA("LayerCollector") do
		if o:IsA("GuiObject") and not o.Visible then
			return false
		end
		o = o.Parent
	end
	return o ~= nil and o.Enabled
end

-- prostokąt przycisku w układzie naszego ekranu: AbsolutePosition każdego ekranu liczy się od dolnej krawędzi paska
-- Robloxa (ekran z IgnoreGuiInset ma AbsolutePosition (0, −wcięcie)), więc wystarczy odjąć początek naszego ekranu —
-- wynik to punkt okna gry (ten sam co WorldToViewportPoint i kliknięcia narzędzia prób)
local function prostokat(o)
	return o.AbsolutePosition - gui.AbsolutePosition, o.AbsoluteSize
end

-- karta wyniku (NEW! i OK po kuciu albo zaklęciu): okno jest wtedy schowane, a karta leży na jego warstwie O.warstwa_karty —
-- król czeka, aż gracz ją zamknie (próba 2.01.2027: po 40 s kamera wracała sama i kot biegł z kartą na ekranie)
local function kartaWyniku(g)
	for _, s in g:GetChildren() do
		if s.Name == O.warstwa_karty and s:IsA("Frame") and s.Visible then
			local ok = s:FindFirstChild(O.guzik_karty, true)
			if ok and ok:IsA("GuiObject") and widoczny(ok) then
				return true
			end
		end
	end
	return false
end

local function oknoOtwarte()
	for _, n in O.lista do
		local g = ekran(n)
		local h = g and g:FindFirstChild(O.holder)
		if g and (not h or not h:IsA("GuiObject") or h.Visible or kartaWyniku(g)) then
			return g
		end
	end
	return nil
end

-- scenki, walki, wybór klasy, schowany HUD → poradnik się chowa
local function zajety()
	local postac = gracz.Character
	local hum = postac and postac:FindFirstChildOfClass("Humanoid")
	if not hum or hum.Health <= 0 then
		return true
	end
	if prowadzi == "bieg" then
		return false
	end
	local kam = workspace.CurrentCamera
	if not kam or kam.CameraType ~= Enum.CameraType.Custom then
		return true
	end
	if not ekran(O.hud) or ekran(W.ekran) or ekran("ClassSelect") or ekrany:FindFirstChild(D.brama.kino) then
		return true
	end
	return false
end

-- wyskoki (nagroda, rada) czekają tylko na scenki i walki — przy otwartym oknie (HUD schowany) mogą się pokazać
local function scenka()
	if prowadzi == "bieg" then
		return false
	end
	local kam = workspace.CurrentCamera
	return not kam or kam.CameraType ~= Enum.CameraType.Custom or ekran(W.ekran) ~= nil or ekran("ClassSelect") ~= nil
		or ekrany:FindFirstChild(D.brama.kino) ~= nil
end

-- strażnik kamery „bez właściciela” (15.12.2026, D-280): w Studio co któryś przebieg ok. 10 ms po oddaniu kamery postaci
-- (Custom, np. koniec scenki kucia) typ wraca na Scriptable bez żadnej scenki i kadr stoi — to samo opisuje strażnik
-- w swiat/teleport_chmury (KlientTeleportu, STRAZ_S; sprawcy nie znaleziono). Poradnik brał to za trwającą scenkę: linijka
-- celu, SKIP i wyskoki czekały bez końca. Wąsko: tylko gdy Scriptable wraca najpóźniej 0,25 s po Custom, kadr stoi
-- 0,4 s i nie trzyma kamery żadna znana scenka — wtedy oddajemy ją postaci (jak strażnik teleportu).
local function kameraTrzymana(k)
	-- bieg i przelot trzymają kamerę tylko do chwili oddania (Prowadzenie.kamera); „prowadzi” trwa dłużej (zasłona po
	-- przelocie), a strażnik ma działać właśnie wtedy (próba na telefonie 2.01.2027: kadr stał po przelocie)
	if Prowadzenie.kamera or k:GetAttribute("PrzelotPoBramie") ~= nil then
		return true
	end
	local cb = workspace:FindFirstChild("CutscenkaBiomu")
	if cb and cb:GetAttribute("KlientTrwa") == true then
		return true
	end
	-- Karol 18.12 (zadanie: braki Pustyni): Pustynia ma przelot pierwszego wejścia (KlientPrzelot) jak pozostałe krainy
	for _, n in { "LasPasGra", "BagnoPasGra", "DzunglaPasGra", "PustyniaPasGra", "GoryPasGra" } do
		local c = workspace:FindFirstChild(n)
		if c and c:GetAttribute("KlientPrzelot") == true then
			return true
		end
	end
	if ekran(W.ekran) or ekran("TestWalki2Przejscie") or ekran("ClassSelect") or ekrany:FindFirstChild(D.brama.kino) then
		return true
	end
	-- okna ze stałym kadrem (plansza mistrza gier): ScreenGui bywa włączony cały czas, otwarte = widoczny Holder
	-- (Freecam pominięty celowo: w Studio jego ScreenGui jest zawsze włączony, a strażnik nie działałby wcale)
	for _, n in { "MistrzGier3D" } do
		local g = ekran(n)
		local h = g and g:FindFirstChild(O.holder)
		if g and (not h or not h:IsA("GuiObject") or h.Visible) then
			return true
		end
	end
	local pasy = ekran("KinoPasy") -- pasy kina kuźni i maga (src/client/KinoLosowania): wysunięte = scenka trwa
	if pasy then
		for _, f in pasy:GetChildren() do
			if f:IsA("Frame") and f.Size.Y.Scale > 0.01 then
				return true
			end
		end
	end
	return false
end

do
	local kam = workspace.CurrentCamera
	local ostatniCustom = 0
	local straz = false
	local function pilnuj(k)
		if k.CameraType == Enum.CameraType.Custom then
			ostatniCustom = os.clock()
			return
		end
		if k.CameraType ~= Enum.CameraType.Scriptable or straz or os.clock() - ostatniCustom > 0.25 then
			return
		end
		straz = true
		task.spawn(function()
			local kadr = k.CFrame
			local t0 = os.clock()
			while os.clock() - t0 < 0.4 do
				RunService.Heartbeat:Wait()
				if k ~= workspace.CurrentCamera or k.CameraType ~= Enum.CameraType.Scriptable or kameraTrzymana(k)
					or (k.CFrame.Position - kadr.Position).Magnitude > 0.05 or k.CFrame.LookVector:Dot(kadr.LookVector) < 0.9999 then
					straz = false
					return -- ktoś nią rusza albo trzyma ją znana scenka
				end
			end
			local hum = gracz.Character and gracz.Character:FindFirstChildOfClass("Humanoid")
			if hum and gui.Parent and gui.Enabled then -- tylko w trakcie poradnika (po końcu ekran jest wyłączony)
				k.CameraType = Enum.CameraType.Custom
				k.CameraSubject = hum
				kontener:SetAttribute("StrazKamery", (tonumber(kontener:GetAttribute("StrazKamery")) or 0) + 1)
			end
			straz = false
		end)
	end
	local polaczenie = nil
	local function podlacz()
		if polaczenie then
			polaczenie:Disconnect()
		end
		kam = workspace.CurrentCamera
		if kam then
			polaczenie = kam:GetPropertyChangedSignal("CameraType"):Connect(function()
				pilnuj(kam)
			end)
		end
	end
	podlacz()
	workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(podlacz)
end

------------------------------------------------------------------ stan poradnika u klienta
local biezacy = nil -- { id, nr, razem, cel, krol }
local nagrody = {} -- kolejka wyskoków
-- pokaz zakładania peta: czas pokazu przy otwartym oknie petów, chwila zmiany peta za graczem, czy koniec wysłany
local pokaz = { czas = 0, zmiana = nil, wyslane = false, petPrzed = nil }
local pozegnanieTrwa = false
local koniec = false
local wyswietlane = { cel = nil, okno = nil, krawedz = false, znacznik = false, obrys = nil, tekst = nil, oknoTekst = nil,
	oknoDymek = nil, pokaz = nil }

local function korzen()
	local c = gracz.Character
	return c and c:FindFirstChild("HumanoidRootPart")
end

-- slime do walki: najniższy poziom, potem najbliższy; pokonany przed chwilą jest dla gracza schowany, więc odpada.
-- v3: raz wybrany zostaje celem, dopóki żyje i inny nie jest dużo bliżej — w biegu cel nie przeskakuje między potworami
local slimeStaly = nil
local function najblizszySlime(od)
	local k = workspace:FindFirstChild(W.kontener)
	local st = k and k:FindFirstChild(W.stan)
	if not st then
		return nil
	end
	local teraz = workspace:GetServerTimeNow()
	local naj, najLv, najD, lvStalego, dStalego = nil, math.huge, math.huge, nil, nil
	for _, c in st:GetChildren() do
		local p = c:GetAttribute(W.pozycja)
		local pokonany = c:GetAttribute(W.pokonany .. tostring(gracz.UserId))
		if c:GetAttribute(W.atr_gatunku) == W.gatunek and c:GetAttribute(W.straznik) ~= true and typeof(p) == "Vector3"
			and not (type(pokonany) == "number" and pokonany + W.pokonany_zapas_s > teraz) then
			local lv = c:GetAttribute(W.poziom) or 99
			local d = if od then (p - od).Magnitude else 0
			if lv < najLv or (lv == najLv and d < najD) then
				naj, najLv, najD = c, lv, d
			end
			if c == slimeStaly then
				lvStalego, dStalego = lv, d
			end
		end
	end
	if lvStalego and (prowadzi == "bieg" or (lvStalego <= najLv and dStalego - najD < W.przeskok_st)) then
		return slimeStaly
	end
	slimeStaly = naj
	return naj
end

-- cel w świecie: (punkt, rodzaj znaku — "znak" | "obrys" | nil, —, tekst celu); krok „krol” i walki liczone tutaj,
-- reszta z serwera (trzecie pole zostało po plakietce FREE — D-292: zawsze false). Rodzaj nil = bez znaku (król bramy
-- ma własny „!”), ale strzałka przy krawędzi ekranu nadal prowadzi do celu poza kadrem
local slimeCel = nil
-- krok walki (slime i druga walka nową bronią): cel to najbliższy slime, nie punkt z serwera
local function walkaKroku(id)
	local e = id and D.etapy[id]
	return e ~= nil and e.koniec.rodzaj == "walka"
end
local function rodzajZnaku(id)
	if table.find(T.znak_bez, id) then
		return nil
	end
	return if table.find(T.znak_obrys, id) then "obrys" else "znak"
end
local function celSwiata(r)
	local id = biezacy and biezacy.id
	if not id then
		return nil
	end
	if id == "krol" then
		if gracz:GetAttribute(D.brama.klucz) == true and gracz:GetAttribute(D.brama.otwarta) ~= true then
			return punkt(sciezka(D.brama.punkt)), "znak", false, T.cel.krol_klucz
		end
		local f = workspace:FindFirstChild(D.brama.krol)
		local m = f and f:FindFirstChildWhichIsA("Model")
		local p = if m then m:GetPivot().Position + UP * 5.5 else punkt(sciezka(D.brama.punkt))
		return p, rodzajZnaku(id), false, T.cel.krol
	elseif walkaKroku(id) then
		local c = najblizszySlime(r and r.Position)
		slimeCel = c
		if c then
			return c:GetAttribute(W.pozycja), rodzajZnaku(id), false, T.cel[id]
		end
		return punkt(sciezka(D.brama.punkt)), "znak", false, T.cel[id]
	elseif id == "koniec" then
		return nil, nil, false, T.cel.koniec
	end
	local p = biezacy.cel
	return if typeof(p) == "Vector3" then p else nil, rodzajZnaku(id), false, T.cel[id]
end

-- lokalny widok potwora (model klienta potworów) dla obwódki
local function widokSlime()
	local c = slimeCel
	local k = c and c.Parent and workspace:FindFirstChild(W.kontener)
	local w = k and k:FindFirstChild(W.widoki)
	local m = w and w:FindFirstChild(c.Name)
	return if m and m:IsA("Model") then m else nil
end

-- wskaźniki w oknach: reguły z danych (D.okna.wskazowki[krok]), pierwsza pasująca wygrywa; otwarte okno bez pasującej
-- reguły → strzałka na jego X
local function naStronie(o)
	if not widoczny(o) then
		return false
	end
	local p = o.Parent
	while p and not p:IsA("LayerCollector") do
		if p:IsA("GuiObject") and p.ClipsDescendants then
			local a, s = p.AbsolutePosition, p.AbsoluteSize
			local c = o.AbsolutePosition + o.AbsoluteSize / 2
			return c.X >= a.X and c.X <= a.X + s.X and c.Y >= a.Y and c.Y <= a.Y + s.Y
		end
		p = p.Parent
	end
	return true
end

local function otwarteOkno(nazwa)
	local g = ekran(nazwa)
	if not g then
		return nil
	end
	local h = g:FindFirstChild(O.holder)
	if h and h:IsA("GuiObject") and not h.Visible then
		return nil -- okno schowane na czas swojej scenki (kucie, zaklinanie, sakwa)
	end
	return g
end

local function maPrzodka(o, nazwa, granica)
	local p = o.Parent
	while p and p ~= granica do
		if p.Name == nazwa then
			return true
		end
		p = p.Parent
	end
	return false
end

local function znajdz(korzen, S)
	if S.nazwa then
		local o = korzen:FindFirstChild(S.nazwa, true)
		return if o and o:IsA("GuiObject") then o else nil
	elseif S.tekst then
		for _, d in korzen:GetDescendants() do
			if d:IsA("TextLabel") and d.Text == S.tekst and d.Parent and d.Parent:IsA("GuiButton") and widoczny(d.Parent)
				and not (S.nie_w and maPrzodka(d, S.nie_w, korzen)) then
				return d.Parent
			end
		end
	elseif S.sciezka then
		local czesci = string.split(S.sciezka, "/")
		local o = korzen:FindFirstChild(czesci[1], true)
		for i = 2, #czesci do
			o = o and o:FindFirstChild(czesci[i])
		end
		return o
	elseif S.pierwszy_w then
		local lista = korzen:FindFirstChild(S.pierwszy_w, true)
		local naj = nil
		for _, c in (if lista then lista:GetChildren() else {}) do
			if c:IsA("GuiButton") and c.Visible and (not naj or c.LayoutOrder < naj.LayoutOrder) then
				naj = c
			end
		end
		return naj
	elseif S.koncowka then
		for _, d in korzen:GetDescendants() do
			if d:IsA("GuiObject") and #d.Name > #S.koncowka and string.sub(d.Name, -#S.koncowka) == S.koncowka then
				local c = if S.dziecko then d:FindFirstChild(S.dziecko) else d
				if c and widoczny(c) then
					return c
				end
			end
		end
	elseif S.wezel then
		local id = wezelGracza(S.wezel)
		local d = id and korzen:FindFirstChild(id, true)
		local c = d and (if S.dziecko then d:FindFirstChild(S.dziecko) else d)
		return if c and c:IsA("GuiObject") and widoczny(c) then c else nil
	elseif S.hud then
		local hud = ekran(O.hud)
		local b = hud and hud:FindFirstChild(S.hud, true)
		return if b and b:IsA("GuiButton") then b else nil
	end
	return nil
end

-- nazwane warunki reguł (czytają napisy okien Pawła): → spełniony, liczba do podpisu
local function warunekOk(R, gdzie)
	if R.warunek == "licznik_kuzni" then
		local sztuk = 0
		for _, d in gdzie:GetDescendants() do
			local m = d:IsA("TextLabel") and string.match(d.Text, O.licznik_kuzni)
			if m then
				sztuk = tonumber(m) or 0
			end
		end
		return sztuk < O.minimum_kuzni, sztuk
	elseif R.warunek == "rodzaj_nie_bron" then
		for _, d in gdzie:GetDescendants() do
			if d:IsA("TextLabel") and string.sub(d.Text, 1, #O.rodzaj_kuzni) == O.rodzaj_kuzni then
				return d.Text ~= O.rodzaj_kuzni .. O.rodzaj_broni, nil
			end
		end
		return false, nil
	elseif R.warunek == "wezel_nie_kupiony" then
		local id = wezelGracza(R.wezel)
		return id ~= nil and poziomWezla(id) < 1, nil
	elseif R.warunek == "tekst_widoczny" then
		for _, d in gdzie:GetDescendants() do
			if d:IsA("TextLabel") and d.Text == R.tekst and widoczny(d) then
				return true, nil
			end
		end
		return false, nil
	end
	return R.warunek == nil, nil
end

local function celOkna()
	local id = biezacy and biezacy.id
	if not id then
		return nil
	end
	local otwarte = nil
	for _, n in O.lista do
		otwarte = otwarte or otwarteOkno(n)
	end
	for _, R in (O.wskazowki[id] or {}) do
		local pasuje = true
		local korzen = nil
		if pasuje then
			korzen = if R.okno == "" then ekrany else otwarteOkno(R.okno)
			pasuje = if R.okno == "" then otwarte == nil else korzen ~= nil
		end
		local strona = nil
		if pasuje and R.strona then
			strona = korzen:FindFirstChild(R.strona, true)
			pasuje = strona ~= nil and naStronie(strona)
		end
		if pasuje and R.nie_strona then
			local s = korzen:FindFirstChild(R.nie_strona, true)
			pasuje = not (s and naStronie(s))
		end
		local dopisek = ""
		if pasuje and R.warunek then
			local ok, n = warunekOk(R, strona or korzen)
			pasuje = ok
			if ok and n then
				dopisek = string.format(" %d/%d", n, O.minimum_kuzni)
			end
		end
		if pasuje then
			local b = znajdz(korzen, R.szukaj)
			if b and widoczny(b) then
				return b, R.napis .. dopisek, R.dymek
			end
		end
	end
	if otwarte then
		for _, n in O.zamknij do
			local x = otwarte:FindFirstChild(n, true)
			if x and widoczny(x) then
				return x, T.zamknij
			end
		end
		return nil, T.zamknij
	end
	return nil
end

------------------------------------------------------------------ pokazywanie
-- pokaz zakładania peta (D.pokaz): pet za graczem (slot 1 i 2) — zmiana kończy pokaz wcześniej
local function podpisPeta()
	return tostring(gracz:GetAttribute(PK.pet)) .. "|" .. tostring(gracz:GetAttribute(PK.pet2))
end

local function schowajPokaz()
	pokazKursor.Visible = false
	pokazDuch.Visible = false
	pokazPierscien.Visible = false
	pokazPodpis.Visible = false
end

local function koniecPokazu()
	if pokaz.wyslane then
		return
	end
	pokaz.wyslane = true
	wyswietlane.pokaz = nil
	schowajPokaz()
	zdarzenia:FireServer("plansza") -- zdarzenie końca kroku zagrody (nazwa z danych: etapy.zagroda.koniec)
end

-- części okna petów do pokazu: kafel pierwszego peta w plecaku i wolne miejsce EQUIPPED (1, gdy za graczem nie idzie
-- żaden pet, inaczej 2)
local function czesciPokazu(okno)
	local z = znajdz(okno, { sciezka = PK.z })
	local nr = if gracz:GetAttribute(PK.pet) == nil then 1 else 2
	local doM = znajdz(okno, { sciezka = string.format(PK["do"], nr) })
	if z and doM and widoczny(z) and widoczny(doM) then
		return { z = z, ["do"] = doM }
	end
	return nil
end

local function ease(u)
	return u * u * (3 - 2 * u)
end

-- jedna klatka pokazu: faza u w pętli (0…1) — pojawienie, chwyt, przeciągnięcie, puszczenie, zniknięcie
local function rysujPokaz(cz, dt)
	pokaz.czas += dt
	if not pokaz.zmiana and podpisPeta() ~= pokaz.petPrzed then
		pokaz.zmiana = pokaz.czas
	end
	-- Paweł 22.12 (uwaga Karola): pet z jajka nie jest założony, więc pokaz trwa, aż gracz go założy (najwyżej maks_s, potem
	-- zakłada go serwer); gdy pet już za graczem idzie (zapis sprzed zmiany) — same dwie pętle pokazu
	local czekaNaPeta = gracz:GetAttribute(PK.pet) == nil
	if (not czekaNaPeta and not pokaz.zmiana and pokaz.czas >= PK.petla_s * PK.razy) or pokaz.czas >= PK.maks_s
		or (pokaz.zmiana and pokaz.czas >= pokaz.zmiana + PK.po_zalozeniu_s) then
		koniecPokazu()
		return
	end
	if pokaz.zmiana then
		schowajPokaz() -- pet założony: kursor nie pokazuje już następnego miejsca
		return
	end
	local s = skalaEkranu()
	local tile = cz.z:FindFirstChild("Tile") or cz.z
	local pz, rz = prostokat(tile)
	local pd, rd = prostokat(cz["do"])
	local a = pz + rz / 2
	local b = pd + rd / 2
	local u = (pokaz.czas % PK.petla_s) / PK.petla_s
	local poz, chwyt, widac, duch = a, 0, 1, 0
	if u < 0.12 then
		widac = u / 0.12
	elseif u < 0.22 then
		chwyt = (u - 0.12) / 0.1
		duch = chwyt
	elseif u < 0.7 then
		chwyt, duch = 1, 1
		poz = a:Lerp(b, ease((u - 0.22) / 0.48))
	elseif u < 0.8 then
		local v = (u - 0.7) / 0.1
		poz, chwyt, duch = b, 1 - v, 1 - v
	else
		poz, widac = b, 1 - (u - 0.8) / 0.2
	end
	local px = PK.kursor_px * s
	pokazKursor.Size = UDim2.fromOffset(px, px)
	pokazKursor.Position = UDim2.fromOffset(math.floor(poz.X + 0.5), math.floor(poz.Y + 0.5))
	pokazKursor.ImageTransparency = 1 - widac
	skalaKursora.Scale = 1 - 0.16 * chwyt
	pokazKursor.Visible = true
	local ikona = tile:FindFirstChild("Icon")
	pokazDuch.Image = if ikona and ikona:IsA("ImageLabel") then ikona.Image else ""
	local bok = math.min(rz.X, rz.Y) * (0.8 + 0.15 * duch)
	pokazDuch.Size = UDim2.fromOffset(bok, bok)
	pokazDuch.Position = UDim2.fromOffset(math.floor(poz.X + 0.5), math.floor(poz.Y + 0.5))
	pokazDuch.ImageTransparency = 1 - 0.75 * duch
	pokazDuch.Visible = duch > 0.01 and pokazDuch.Image ~= ""
	-- pierścień na miejscu docelowym: stały, mocniejszy po puszczeniu peta
	local puls = if u >= 0.7 and u < 0.95 then (u - 0.7) / 0.25 else 0
	pokazPierscien.Position = UDim2.fromOffset(math.floor(b.X + 0.5), math.floor(b.Y + 0.5))
	pokazPierscien.Size = UDim2.fromOffset(rd.X * (1.08 + 0.3 * puls), rd.Y * (1.08 + 0.3 * puls))
	pierscienObrys.Thickness = 5 * s
	pierscienObrys.Transparency = if puls > 0 then puls else 0.15 + 0.25 * (0.5 + 0.5 * math.sin(os.clock() * 6))
	pokazPierscien.Visible = true
	-- podpis nad miejscem (w całości na ekranie)
	local polowa = pokazPodpis.AbsoluteSize.X / 2
	local ekranX = gui.AbsoluteSize.X
	local x = if ekranX > 2 * polowa + 8 then math.clamp(b.X, polowa + 4, ekranX - polowa - 4) else b.X
	pokazPodpis.Position = UDim2.fromOffset(math.floor(x + 0.5), math.floor(pd.Y - 8 * s))
	pokazPodpis.Visible = true
end

local puls = 0
local function pokazPasek(tekst, nr, razem)
	tekst = string.upper(tekst) -- jak reszta UI Candy Sky (LuckiestGuy ma dziwne małe litery)
	local zmiana = tytul.Text ~= tekst
	tytul.Text = tekst
	plakietka.Visible = nr and nr > 0
	plakietkaTekst.Text = if nr and nr > 0 then string.format(T.krok, nr, razem or D.widoczne) else ""
	pasek.Visible = true
	if zmiana then
		puls = os.clock()
	end
end

local function odswiez()
	if koniec or not biezacy then
		gui.Enabled = false
		znacznik.Enabled = false
		return
	end
	gui.Enabled = true
	local r = korzen()
	local schowaj = zajety()
	local okno = oknoOtwarte()
	local p, rodzaj, _, tekst = celSwiata(r)
	-- linijka celu; przy otwartym oknie gry schowana (15.12.2026, próba na telefonie: zasłaniała baner i nagłówek okna,
	-- a podpis strzałki w oknie wchodził na nią) — w oknie prowadzi strzałka z podpisem
	if schowaj or okno ~= nil or baner.Visible then
		pasek.Visible = false -- także pod banerem końca (2.01.2027, zdjęcia z telefonu: linijka wracała i wchodziła na niego)
	else
		pokazPasek(tekst or "", biezacy.nr, biezacy.razem)
	end
	local etap = D.etapy[biezacy.id] or {}
	-- znak „!” albo obwódka celu w świecie i strzałka przy krawędzi (nie, gdy otwarte okno)
	local pokazSwiat = not schowaj and okno == nil and p ~= nil
	wyswietlane.cel = if pokazSwiat then p else nil
	wyswietlane.znacznik = pokazSwiat and rodzaj == "znak"
	znacznik.Enabled = wyswietlane.znacznik
	local m = if pokazSwiat and rodzaj == "obrys" then widokSlime() else nil
	wyswietlane.obrys = m
	if obrysCelu.Adornee ~= m then
		obrysCelu.Adornee = m
		-- Karol 18.12 (zgłoszenie z testu: „Slime w tutorialu do pokonania za mało się świeci i uwidacznia”): żółte
		-- światło przy slime'ie (lokalny widok potwora, tylko u tego gracza), pulsuje razem z obwódką
		local czesc = if m then (if m:IsA("Model") then (m.PrimaryPart or m:FindFirstChildWhichIsA("BasePart", true))
			elseif m:IsA("BasePart") then m else nil) else nil
		swiatloCelu.Parent = czesc
	end
	obrysCelu.Enabled = m ~= nil
	-- pokaz zakładania peta w otwartym oknie petów (krok zagrody)
	local cz = nil
	if etap.pokaz and not pokaz.wyslane and okno ~= nil and okno.Name == PK.okno then
		cz = czesciPokazu(okno)
	end
	wyswietlane.pokaz = cz
	if not cz then
		schowajPokaz()
	end
	-- wskaźnik w oknie
	local b, bTekst, bDymek = nil, nil, nil
	if (not schowaj or okno ~= nil) and not cz then
		b, bTekst, bDymek = celOkna()
	end
	if b and not widoczny(b) then
		b = nil
	end
	wyswietlane.okno = b
	wyswietlane.oknoTekst = bTekst
	wyswietlane.oknoDymek = bDymek
	wskazTekst.Text = bTekst or ""
end

-- Karol 20.12 (zadanie: kropki alertów / strzałki poradnika) — testerzy: „strzałki nad przyciskami nie nadążają za
-- graczem”. Przyczyny: (1) położenie liczone w Heartbeat, czyli PO klatce obrazu — kamera i przeciągane okna (drzewko,
-- listy) były już klatkę dalej, więc strzałka ciągnęła się za celem; (2) wybór celu (odswiez) szedł w tej samej pętli
-- co wyskoki nagrody i rady (task.wait 3–4 s) i przejście z zasłoną — przez ten czas strzałka stała na starym przycisku.
-- Teraz: strzałki, znacznik i pokaz rysuje BindToRenderStep tuż przed obrazem (po kamerze, priorytet Last), z
-- AbsolutePosition celu w tej samej klatce i ze sprawdzeniem widoczności co klatkę (bez tworzenia obiektów);
-- „bujanie” to tylko przesunięcie względem celu. Odświeżanie ma własną pętlę, a po kliknięciu/dotknięciu idzie od razu.
local function rysujWskazniki(dt)
	local t = os.clock()
	local kam = workspace.CurrentCamera
	-- znacznik w świecie
	if wyswietlane.cel and kam then
		local p = wyswietlane.cel
		if biezacy and walkaKroku(biezacy.id) and slimeCel and slimeCel.Parent then
			-- lokalny widok slime'a (rysuje go klient potworów płynnie), a bez niego położenie z serwera
			local m = wyswietlane.obrys
			local q = if m and m.Parent then m:GetPivot().Position else slimeCel:GetAttribute(W.pozycja)
			if typeof(q) == "Vector3" then
				p = q
			end
		end
		kotwica.Position = p + UP * U.znacznik_nad
		-- strzałka przy krawędzi, gdy cel poza kadrem
		local v, naEkranie = kam:WorldToViewportPoint(kotwica.Position)
		local vp = kam.ViewportSize
		local wKadrze = naEkranie and v.Z > 0 and v.X > 0 and v.X < vp.X and v.Y > 0 and v.Y < vp.Y
		if not wKadrze and vp.X > 0 and not prowadzi then -- w biegu drogę pokazuje król
			local srodek = vp / 2
			local kier = Vector2.new(v.X, v.Y) - srodek
			if v.Z < 0 then
				kier = -kier
			end
			if kier.Magnitude < 1 then
				kier = Vector2.new(0, 1)
			end
			kier = kier.Unit
			local m = U.brzeg_px * skalaBrzegu.Scale
			local sx = (srodek.X - m) / math.max(math.abs(kier.X), 1e-3)
			local sy = (srodek.Y - m) / math.max(math.abs(kier.Y), 1e-3)
			local poz = srodek + kier * math.min(sx, sy) + kier * (math.sin(t * 6) * 6)
			brzeg.Position = UDim2.fromOffset(poz.X, poz.Y)
			brzeg.Rotation = math.deg(math.atan2(kier.Y, kier.X)) - 90
			brzeg.Visible = true
		else
			brzeg.Visible = false
		end
	else
		brzeg.Visible = false
	end
	-- wskaźnik w oknie: ramka na przycisku, strzałka nad nim (albo pod, gdy przycisk przy górze ekranu)
	local b = wyswietlane.okno
	-- Karol 20.12: przycisk schowany między odświeżeniami (zamknięte okno, inna strona) — strzałka znika od razu
	if b and b.Parent and gui.Enabled and widoczny(b) then
		local poz, roz = prostokat(b)
		-- grafiki przycisków Pawła bywają mniejsze od ich pola (Fit, przezroczyste brzegi), więc bez ramki na polu:
		-- grot strzałki wchodzi lekko w przycisk (środek minus 20% wysokości), podpis nad strzałką
		ramka.Visible = false
		local s = skalaWskazu.Scale
		local hStrz = U.strzalka_px * STRZALKA_PROP * s
		local ruch = math.abs(math.sin(t * 5)) * U.strzalka_ruch * s
		local srodekX = poz.X + roz.X / 2
		-- podpis w całości na ekranie (15.12.2026, telefon: „OPEN SKILLS” przy lewej krawędzi był ucięty)
		local polowa = wskazPodpis.AbsoluteSize.X / 2
		local ekranX = gui.AbsoluteSize.X
		local podpisX = if ekranX > 2 * polowa + 8 then math.clamp(srodekX, polowa + 4, ekranX - polowa - 4) else srodekX
		local gora = poz.Y + roz.Y * 0.3
		local dol = gora - hStrz - 70 * s < 0
		-- Karol 16.12, noc (reguła dymek = "lewo"): strzałka poziomo z lewej strony przycisku, grot na jego krawędzi,
		-- podpis z lewej strony strzałki, a gdy się tam nie mieści — pod nią (albo nad nią przy dolnej krawędzi ekranu).
		-- Nad FORGE strzałka i podpis zasłaniały pigułki stałych szans kuźni.
		local szerStrz = U.strzalka_px * s
		-- strzałka też w całości na ekranie (telefon 2.01.2027: nad X przy prawym brzegu była ucięta)
		local strzX = if ekranX > szerStrz + 8 then math.clamp(srodekX, szerStrz / 2 + 2, ekranX - szerStrz / 2 - 2) else srodekX
		local zLewej = wyswietlane.oknoDymek == "lewo" and poz.X - hStrz - 8 * s > 0
		if zLewej then
			local srodekY = poz.Y + roz.Y / 2
			local xStrz = poz.X + 2 * s - hStrz / 2 - ruch -- środek obróconej strzałki: grot na lewej krawędzi przycisku
			wskazStrzalka.AnchorPoint = Vector2.new(0.5, 0.5)
			wskazStrzalka.Rotation = -90
			wskazStrzalka.Position = UDim2.fromOffset(xStrz, srodekY)
			local lewaStrz = poz.X + 2 * s - hStrz - U.strzalka_ruch * s
			local szerP = wskazPodpis.AbsoluteSize.X
			local wysP = wskazPodpis.AbsoluteSize.Y
			if lewaStrz - 6 * s - szerP >= 4 then
				wskazPodpis.AnchorPoint = Vector2.new(1, 0.5)
				wskazPodpis.Position = UDim2.fromOffset(lewaStrz - 6 * s, srodekY)
			else
				local x = if ekranX > szerP + 8 then math.clamp(xStrz, szerP / 2 + 4, ekranX - szerP / 2 - 4) else xStrz
				local podY = srodekY + szerStrz / 2 + 4 * s
				if podY + wysP > gui.AbsoluteSize.Y - 2 then
					wskazPodpis.AnchorPoint = Vector2.new(0.5, 1)
					wskazPodpis.Position = UDim2.fromOffset(x, srodekY - szerStrz / 2 - 4 * s)
				else
					wskazPodpis.AnchorPoint = Vector2.new(0.5, 0)
					wskazPodpis.Position = UDim2.fromOffset(x, podY)
				end
			end
		elseif dol then
			local spod = poz.Y + roz.Y * 0.7
			wskazStrzalka.AnchorPoint = Vector2.new(0.5, 0)
			wskazStrzalka.Rotation = 180
			wskazStrzalka.Position = UDim2.fromOffset(strzX, spod + ruch)
			wskazPodpis.AnchorPoint = Vector2.new(0.5, 0)
			wskazPodpis.Position = UDim2.fromOffset(podpisX, spod + hStrz + 6 * s)
		else
			wskazStrzalka.AnchorPoint = Vector2.new(0.5, 1)
			wskazStrzalka.Rotation = 0
			wskazStrzalka.Position = UDim2.fromOffset(strzX, gora - ruch)
			wskazPodpis.AnchorPoint = Vector2.new(0.5, 1)
			wskazPodpis.Position = UDim2.fromOffset(podpisX, gora - hStrz - 6 * s)
		end
		wskazStrzalka.Visible = true
		wskazPodpis.Visible = (wyswietlane.oknoTekst or "") ~= ""
	else
		ramka.Visible = false
		wskazStrzalka.Visible = false
		wskazPodpis.Visible = false
	end
	-- pokaz zakładania peta (krok zagrody, okno petów otwarte)
	local cz = wyswietlane.pokaz
	if cz and cz.z.Parent and cz["do"].Parent and gui.Enabled and widoczny(cz.z) and widoczny(cz["do"]) then
		rysujPokaz(cz, dt)
	elseif cz then
		schowajPokaz() -- Karol 20.12: okno petów zamknięte między odświeżeniami — kursor nie wisi nad pustym miejscem
	end
end
local WSKAZNIKI = "PoradnikWskazniki" -- nazwa w BindToRenderStep (zwalniana przy końcu poradnika)
local bladWskaznikow = false
RunService:BindToRenderStep(WSKAZNIKI, Enum.RenderPriority.Last.Value, function(dt)
	local ok, blad = pcall(rysujWskazniki, dt)
	if not ok and not bladWskaznikow then
		bladWskaznikow = true -- jedno ostrzeżenie zamiast co klatkę
		warn(D.prefiks .. "wskaźniki: " .. tostring(blad))
	end
end)

-- co klatkę (po fizyce): obwódka celu walki, puls linijki celu, król oddycha i patrzy na gracza
RunService.Heartbeat:Connect(function(dt)
	local t = os.clock()
	-- migająca obwódka celu walki
	if obrysCelu.Enabled then
		local w = 0.5 + 0.5 * math.sin(t * 2 * math.pi / U.obrys_okres_s)
		-- Karol 18.12: obwódka prawie stale widoczna (było 0.85 * (1 - w)), mocniejsze wypełnienie i światło w rytmie
		obrysCelu.OutlineTransparency = U.obrys_linia * (1 - w)
		obrysCelu.FillTransparency = 1 - (1 - U.obrys_wypelnienie) * w
		swiatloCelu.Brightness = U.obrys_swiatlo * (0.4 + 0.6 * w)
	end
	-- puls linijki celu przy nowym celu
	local u = math.clamp((t - puls) / 0.35, 0, 1)
	skalaPaska.Scale = skalaEkranu() * (1 + 0.14 * (1 - u) * (1 - u))
	-- król
	local k = krol
	if k and k.folder and k.folder.Parent and not k.znika then
		local r = korzen()
		-- cudza scenka (pękanie jajka, kucie, przelot): króla nie ma w kadrze — stał między kamerą a jajkiem (próba 2.01)
		local gdzie = if scenka() then nil else k.folder
		if k.model.Parent ~= gdzie then
			k.model.Parent = gdzie
		end
		if k.bieg then
			local ok, blad = pcall(k.bieg, dt) -- v3: prowadzi do celu (Prowadzenie.biegKrola)
			if not ok then
				k.bieg = nil
				warn(D.prefiks .. "bieg króla: " .. tostring(blad))
			end
		end
		local d = if r then (r.Position - k.cf.Position).Magnitude else math.huge
		if not k.bieg and d < D.krol.widac_z then
			local tl, gl = wzrok(k, if r and d < 28 then r.Position else nil)
			k.tulow += (tl - k.tulow) * math.min(1, dt * 4)
			k.glowa += (gl - k.glowa) * math.min(1, dt * 4)
			RigNpc.krok(k.u, dt, k.tulow, k.glowa)
			if d < D.krol.wita_z and not k.powital then
				k.powital = true
				RigNpc.graj(k.u, "powitanie", 0.2)
				task.delay(RigNpc.dlugosc(RIG, "powitanie"), function()
					if krol == k and not k.znika then
						RigNpc.graj(k.u, "spoczynek", 0.3)
					end
				end)
			end
		end
		if k.dymek and not k.zegna then
			-- Karol 19.12: przy samym królu (i celu kroku obok niego) dymek znika — wtedy liczy się napis i przycisk celu
			-- (na zrzucie z kroku 11 dymek, GAME MASTER i PLAY nachodziły na siebie)
			-- v3: w biegu i zaraz po nim (slychacDo) słychać go także z bliska
			local zBliska = k.bieg ~= nil or t < (k.slychacDo or 0)
			local mowi = d < D.krol.mowi_z and (zBliska or d > (D.krol.cisza_z or 11)) and not zajety() and oknoOtwarte() == nil
			if mowi and not k.dymek.Enabled then
				k.dymek.Enabled = true
				k.dymekSkala.Scale = 0.2
				TweenService:Create(k.dymekSkala, TweenInfo.new(0.28, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
			elseif not mowi and k.dymek.Enabled then
				k.dymek.Enabled = false
			end
		end
	end
end)

------------------------------------------------------------------ wyskok nagrody i pożegnanie
-- wyskok: nagroda po slime'ie (ikona składnika) albo rada po kroku (T.rady[id], bez ikony, niżej na ekranie)
-- obok: kot biegnie za królem — wyskok z prawej strony ekranu, żeby nie nachodził na dymek króla pośrodku
local function pokazNagrode(info, obok)
	local rada = info.rada and T.rady[info.rada]
	local rybki = if type(info.rybki) == "number" then info.rybki else nil -- D-292: dar Rybek od króla (bez ikony składnika)
	blask.Visible = rada == nil and rybki == nil
	if obok then -- w całości na ekranie (telefon 2.01.2027: prawy brzeg napisu był ucięty)
		local szer = gui.AbsoluteSize.X
		nagroda.Position = UDim2.new(0, math.min(szer * 0.79, szer - nagroda.Size.X.Offset * skalaEkranu() / 2 - 10), 0.3, 0)
	else
		nagroda.Position = UDim2.new(0.5, 0, 0, if rada or rybki then 40 else 84)
	end
	nagrodaTytul.Text = if rada then rada.tytul
		elseif rybki then string.format(T.rybki_tytul, rybki)
		else string.format(T.nagroda_tytul, info.ile or D.kuznia.ile_skladnika)
	nagrodaOpis.Text = if rada then rada.tekst elseif rybki then T.rybki_opis else T.nagroda_opis
	nagroda.Visible = true
	kontener:SetAttribute("OstatniWyskok", info.rada or (if rybki then "rybki" else "nagroda")) -- (próba: wyskok mógł zniknąć)
	skalaNagrody.Scale = 0.2
	TweenService:Create(skalaNagrody, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
		{ Scale = skalaEkranu() }):Play()
	task.wait(if rada then CZ.rada_s else CZ.nagroda_s)
	local tw = TweenService:Create(skalaNagrody, TweenInfo.new(0.2, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = 0 })
	tw:Play()
	tw.Completed:Wait()
	nagroda.Visible = false
end

-- podpis budynku w przelocie przez miasteczko: żółta nazwa i jedno zdanie, na dole ekranu
local podpisBudynku = nowy("Frame", { Name = "PodpisBudynku", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 0.94, 0),
	Size = UDim2.fromOffset(620, 104), BackgroundColor3 = GRANAT, BackgroundTransparency = 0.08, Visible = false, ZIndex = 40 }, gui)
rog(podpisBudynku, UDim.new(0, 22))
obrys(podpisBudynku, 4)
local skalaBudynku = skala(podpisBudynku)
local budynekNazwa = napis(podpisBudynku, "", { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.1),
	Size = UDim2.fromScale(0.94, 0.44), TextColor3 = ZOLTY, ZIndex = 41 }, 3)
local budynekNapis = napis(podpisBudynku, "", { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.57),
	Size = UDim2.fromScale(0.92, 0.3), TextColor3 = BIALY, ZIndex = 41 }, 2)

local function zaslon(do_, czas)
	zaslona.Visible = true
	local tw = TweenService:Create(zaslona, TweenInfo.new(czas, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		{ BackgroundTransparency = do_ })
	tw:Play()
	tw.Completed:Wait()
	if do_ >= 1 then
		zaslona.Visible = false
	end
end

-- v3: krótki przelot przez miasteczko przed pożegnaniem — mechaniki, których poradnik już nie ćwiczy, po jednym zdaniu
local function przelotMiasteczka()
	prowadzi = "przelot"
	zaslona.BackgroundTransparency = 1
	local ok, wynik = pcall(Prowadzenie.przelot, {
		D = D, zostaw = { [gui] = true, [pasy] = true }, zaslon = zaslon,
		przerwij = function()
			return koniec or korzen() == nil
		end,
		podpis = function(i)
			local kadr = i and D.przelot.kadry[i]
			podpisBudynku.Visible = kadr ~= nil
			if kadr then
				budynekNazwa.Text, budynekNapis.Text = kadr.nazwa, string.upper(kadr.napis)
				skalaBudynku.Scale = skalaEkranu() * 0.7
				TweenService:Create(skalaBudynku, TweenInfo.new(0.25, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
					{ Scale = skalaEkranu() }):Play()
				kontener:SetAttribute("KlientPrzelotKadr", i)
			end
		end,
	})
	prowadzi = nil
	kontener:SetAttribute("KlientPrzelotMiasta", if ok then tostring(wynik) else "blad")
	if not ok then
		warn(D.prefiks .. "przelot: " .. tostring(wynik))
		podpisBudynku.Visible, zaslona.Visible = false, false
	end
end

local function pozegnanie()
	if pozegnanieTrwa then
		return
	end
	pozegnanieTrwa = true
	-- najpierw spokój: bez scenek, bez otwartych okien i bez wyskoku rady
	while zajety() or oknoOtwarte() ~= nil or #nagrody > 0 or nagroda.Visible do
		task.wait(0.25)
	end
	przelotMiasteczka()
	local r = korzen()
	if not krol and biezacy and typeof(biezacy.krol) == "CFrame" then
		postawKrola(biezacy.krol, nil)
	end
	local k = krol
	if k then
		if k.dymek then
			k.dymek:Destroy()
			k.dymek = nil
		end
		-- król obraca się do gracza, macha i mówi jedno zdanie
		if r then
			local cel = Vector3.new(r.Position.X, k.cf.Position.Y, r.Position.Z)
			if (cel - k.cf.Position).Magnitude > 0.5 then
				k.cf = CFrame.lookAt(k.cf.Position, cel)
				RigNpc.ustaw(k.u, k.cf)
			end
		end
		dymek(k, T.krol_mowi.koniec)
		k.zegna = true -- pożegnanie mówi z bliska — pętla klatek nie chowa wtedy dymku
		k.dymek.Enabled = true
		k.dymekSkala.Scale = 0.2
		TweenService:Create(k.dymekSkala, TweenInfo.new(0.28, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
		RigNpc.graj(k.u, "powitanie", 0.2)
		task.wait(CZ.pozegnanie_s)
		-- wiruje, maleje i znika w iskrach (jak król przy bramie)
		k.znika = true
		if k.dymek then
			k.dymek.Enabled = false
		end
		iskry(k.cf + UP * 3, 30)
		k.model.WorldPivot = k.cf
		local t0 = os.clock()
		while os.clock() - t0 < 0.6 do
			local e = ((os.clock() - t0) / 0.6) ^ 2
			pcall(function()
				k.model:ScaleTo(math.max(0.05, D.krol.skala * (1 - e)))
			end)
			k.model:PivotTo(k.cf * CFrame.Angles(0, e * math.pi * 4, 0) + UP * (e * 2))
			RunService.Heartbeat:Wait()
		end
		usunKrola(true)
	end
	-- baner końca
	pasek.Visible = false
	-- telefon: baner niżej i mniejszy, między gałką a skokiem — wyżej zasłaniał liczniki Rybek i Diamentów oraz AUTO
	local kam = workspace.CurrentCamera
	local maly = kam ~= nil and kam.ViewportSize.Y < U.telefon_wys
	baner.Position = UDim2.fromScale(0.5, if maly then 0.76 else 0.3)
	baner.Visible = true
	skalaBanera.Scale = 0.2
	TweenService:Create(skalaBanera, TweenInfo.new(0.4, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
		{ Scale = skalaEkranu() * (if maly then 0.82 else 1) }):Play()
	task.wait(3)
	zdarzenia:FireServer("pozegnanie")
	task.wait(0.4)
	baner.Visible = false
end

------------------------------------------------------------------ dymek odmowy (D-292)
-- Karol 16.12: „Do końca poradnika gracz nie może sprzedawać, handlować ani wydawać Rybek poza krokami poradnika” —
-- pilnuje serwer stanu gracza; tu tylko jasny komunikat: atrybut gracza D.odmowa.atrybut = "<rodzaj>:<licznik>"
-- 16.12 noc: na dole ekranu (u góry zasłaniał tytuł otwartego okna, np. FORGE); na telefonie między gałką a skokiem
local odmowaRamka = nowy("Frame", { Name = "Odmowa", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -(D.odmowa.dol or 22)),
	Size = UDim2.fromOffset(0, U.napis_wys), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = kolor(D.odmowa.kolor),
	Visible = false, ZIndex = 70 }, gui)
rog(odmowaRamka)
obrys(odmowaRamka, 3)
nowy("UIPadding", { PaddingLeft = UDim.new(0, 18), PaddingRight = UDim.new(0, 18) }, odmowaRamka)
local odmowaTekst = nowy("TextLabel", { BackgroundTransparency = 1, FontFace = FONT, TextSize = 24, TextColor3 = BIALY, Text = "",
	Size = UDim2.fromOffset(0, U.napis_wys), AutomaticSize = Enum.AutomaticSize.X, ZIndex = 71 }, odmowaRamka)
obrys(odmowaTekst, 2)
local skalaOdmowy = skala(odmowaRamka)
local odmowaDo = 0

local function odmowaWidac()
	return odmowaRamka.Visible
end

gracz:GetAttributeChangedSignal(D.odmowa.atrybut):Connect(function()
	local v = gracz:GetAttribute(D.odmowa.atrybut)
	local rodzaj = if type(v) == "string" then string.match(v, "^([^:]+)") else nil
	local tekst = rodzaj and T.odmowa[rodzaj]
	if not tekst or koniec then
		return
	end
	odmowaTekst.Text = string.upper(tekst)
	odmowaRamka.Visible = true
	kontener:SetAttribute("KlientOdmowa", rodzaj)
	local s0 = skalaEkranu()
	skalaOdmowy.Scale = s0 * 0.4
	TweenService:Create(skalaOdmowy, TweenInfo.new(0.25, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = s0 }):Play()
	local moj = os.clock() + D.odmowa.s
	odmowaDo = moj
	task.delay(D.odmowa.s, function()
		if odmowaDo == moj then
			odmowaRamka.Visible = false
		end
	end)
end)

------------------------------------------------------------------ przeniesienie pod króla (D.skok — tylko pierwszy krok)
local SK = D.skok
local skokCzeka = nil -- id kroku, po którym czeka przeniesienie
local skokTrwa = false
local skokOdp = nil -- odpowiedź serwera { ok, powod, krok }
local skokow = 0
local bezRuchuOd = os.clock() -- od kiedy kot stoi

local function krolBramy()
	local f = workspace:FindFirstChild(D.brama.krol)
	local m = f and (if f:IsA("Model") then f else f:FindFirstChildWhichIsA("Model"))
	return if m then m:GetPivot().Position else nil
end

-- spokój: bez scenek i walk, bez otwartych okien i pożegnania (wyskoki nagród czekają tylko na przeniesienie)
local function spokoj()
	return not zajety() and oknoOtwarte() == nil and not pozegnanieTrwa and prowadzi == nil and korzen() ~= nil
end
local function gotowyDoSkoku()
	return spokoj() and #nagrody == 0 and not nagroda.Visible
end

local function przejscie()
	local id = skokCzeka
	local r = korzen()
	if not id or not r or not biezacy or biezacy.id ~= id then
		skokCzeka = nil
		return
	end
	-- najpierw sprawdzamy odległość (bez zasłony, gdy gracz już stoi przy królu)
	local arg = krolBramy()
	if not arg then
		return -- król jeszcze nie stanął — spróbujemy w następnym obiegu
	end
	if (r.Position - arg).Magnitude <= SK.krol_min then
		skokCzeka = nil
		return
	end
	skokTrwa = true
	-- krok „krol” (D-292): tylko obrót przodem do króla — bez zasłony
	local obrot = SK.krol_obrot == true
	zaslona.BackgroundTransparency = 1
	if not obrot then
		zaslon(0, SK.ciemno_s)
	end
	skokOdp = nil
	zdarzenia:FireServer("skok", arg)
	local t0 = os.clock()
	while skokOdp == nil and os.clock() - t0 < SK.czekaj_s do
		task.wait(0.05)
	end
	if skokOdp and skokOdp.ok then
		skokow += 1
		RunService.Heartbeat:Wait()
		local r2 = korzen()
		local kam = workspace.CurrentCamera
		if r2 and kam and kam.CameraType == Enum.CameraType.Custom then
			-- kamera za plecami, przodem do celu (moduł kamery bierze kierunek z bieżącej klatki)
			local l = r2.CFrame.LookVector
			local f = Vector3.new(l.X, 0, l.Z)
			f = if f.Magnitude > 1e-3 then f.Unit else Vector3.zAxis
			kam.CFrame = CFrame.lookAt(r2.Position - f * 12 + UP * 5, r2.Position + f * 6)
		end
		if r2 and not obrot then
			iskry(CFrame.new(r2.Position - UP * 2.5), 22)
		end
	end
	kontener:SetAttribute("KlientSkok", string.format("%s:%s", id, if skokOdp then (if skokOdp.ok then "ok" else tostring(skokOdp.powod)) else "brak odpowiedzi"))
	if skokCzeka == id then
		skokCzeka = nil
	end
	if not obrot then
		zaslon(1, SK.jasno_s)
	end
	bezRuchuOd = os.clock() -- gracz ma SK.auto_s sekund, żeby zobaczyć króla i sam do niego podejść
	skokTrwa = false
end

------------------------------------------------------------------ bieg za królem do celu kroku (D.bieg, moduł Prowadzenie)
local BG = D.bieg
local biegCzeka = nil -- id kroku, do którego celu król ma jeszcze zaprowadzić
local biegow = 0

local function poziomo(v)
	return Vector3.new(v.X, 0, v.Z)
end

local function celBiegu(id)
	if walkaKroku(id) then
		local r = korzen()
		local c = najblizszySlime(r and r.Position)
		return c and c:GetAttribute(W.pozycja)
	end
	return biezacy and biezacy.id == id and biezacy.bieg or nil
end

-- grunt pod punktem (król staje na ziemi, nie na postaciach)
local function grunt(p)
	local par = RaycastParams.new()
	par.FilterType = Enum.RaycastFilterType.Exclude
	local bezNich = { lokalne }
	for _, g in Players:GetPlayers() do
		if g.Character then
			table.insert(bezNich, g.Character)
		end
	end
	par.FilterDescendantsInstances = bezNich
	par.RespectCanCollide = true
	local g = workspace:Raycast(p + UP * 5, -UP * 16, par)
	return if g then g.Position else p - UP * 3
end

local function prowadz()
	local id = biegCzeka
	local r = korzen()
	local cel = id and celBiegu(id)
	if not r or typeof(cel) ~= "Vector3" then
		return -- slime jeszcze nie przyszedł z serwera — w następnym obiegu
	end
	local doCelu = poziomo(cel - r.Position)
	local kier = if doCelu.Magnitude > 1 then doCelu.Unit else poziomo(r.CFrame.LookVector)
	-- król: ten, który stoi blisko; gdy go nie ma albo został daleko, staje tuż przed kotem
	if not krol or (krol.cf.Position - r.Position).Magnitude > 40 then
		local g = grunt(r.Position + kier * 7 + kier:Cross(UP) * BG.krol_bok)
		postawKrola(CFrame.lookAt(g, g + kier), nil)
	end
	local k = krol
	local walka = walkaKroku(id)
	local function zostaje()
		return biezacy ~= nil and biezacy.id == id
	end
	local function krolStanal(kto)
		if krol ~= kto then
			return
		end
		kto.powital = true
		RigNpc.graj(kto.u, if walka then "gest" else "powitanie", 0.2)
		task.delay(RigNpc.dlugosc(RIG, if walka then "gest" else "powitanie"), function()
			if krol == kto and not kto.znika and not kto.bieg then
				RigNpc.graj(kto.u, "spoczynek", 0.3)
			end
		end)
		if zostaje() then
			mow(kto, T.krol_mowi[id], CZ.krol_mowi_s)
		end
	end
	local o = {
		D = D, L = L, RigNpc = RigNpc, RIG = RIG, krol = k, lokalne = lokalne, brama = punkt(sciezka(D.brama.punkt)),
		skos = if BG.kamera.skos[id] then math.rad(BG.kamera.skos[id]) else nil,
		stopOdl = if walka then BG.slime_odl else BG.cel_odl,
		cel = function()
			return if zostaje() then celBiegu(id) or cel else cel
		end,
		patrz = function()
			local p = if walka then celBiegu(id) else biezacy and biezacy.cel
			return if typeof(p) == "Vector3" then p else cel
		end,
		-- miejsce króla u celu: z serwera (obok lady, jajka), a przy slime'ie — z boku, przodem do niego
		krolKoniec = function(P, bok)
			if not walka and biezacy and typeof(biezacy.krol) == "CFrame" then
				return biezacy.krol
			end
			local b = P[#P]
			local f = poziomo(b - P[#P - 1])
			f = if f.Magnitude > 1e-3 then f.Unit else kier
			local p = b - f * BG.slime_krol[1] + f:Cross(UP) * (bok * BG.slime_krol[2])
			return CFrame.lookAt(p, b)
		end,
		krolStanal = krolStanal,
		przerwij = function()
			return koniec or not zostaje() or ekran(W.ekran) ~= nil or ekran("ClassSelect") ~= nil
				or ekrany:FindFirstChild(D.brama.kino) ~= nil
		end,
	}
	if doCelu.Magnitude <= BG.min_odl then
		biegCzeka = nil -- kot już jest u celu; król dobiega sam
		Prowadzenie.samKrol(o)
		return
	end
	mow(k, T.krol_prowadzi[id], 0)
	prowadzi = "bieg"
	biegow += 1
	-- bieg jak w filmie: ekrany gry schowane, czarne pasy, na ekranie tylko król, cel i wyskoki poradnika
	local pokazEkrany = Prowadzenie.schowajEkrany({ [gui] = true, [pasy] = true }, D.pilnowane_ekrany)
	wysunPasy(true)
	local ok, wynik = pcall(Prowadzenie.bieg, o)
	wysunPasy(false)
	task.spawn(function()
		-- walka albo scenka przejęła ekran w biegu: HUD wraca po niej
		while ekran(W.ekran) or ekran("ClassSelect") or ekrany:FindFirstChild(D.brama.kino) do
			task.wait(0.2)
		end
		pokazEkrany()
	end)
	prowadzi = nil
	bezRuchuOd = os.clock()
	if not ok then
		warn(D.prefiks .. "bieg: " .. tostring(wynik))
	end
	local m = Prowadzenie.ostatni or {}
	kontener:SetAttribute("KlientBieg", string.format("%s:%s:%s:%.1f s:%.0f st:%s", id, if ok then wynik else "blad", tostring(m.droga),
		m.czas or 0, m.dlugosc or 0, tostring(m.przeszkoda or "-")))
	if biegCzeka == id and wynik ~= "brak" and not (wynik == "przerwany" and zostaje()) then
		biegCzeka = nil
	end
end

-- gracz stoi bez ruchu: w kroku „krol” kot sam podchodzi do króla, a gdy gracz odszedł daleko od celu, król po niego wraca
local function pilnujPostoju()
	local stoi = os.clock() - bezRuchuOd
	local id = biezacy and biezacy.id
	if not id or biegCzeka or not spokoj() then
		return
	end
	if id == D.kroki[1] then
		local kb = krolBramy()
		if kb and stoi > SK.auto_s and not skokCzeka and not skokTrwa and gracz:GetAttribute(D.brama.otwarta) ~= true then
			local doszedl = Prowadzenie.podejdz(kb, SK.auto_odl, 8, function()
				return not spokoj()
			end)
			kontener:SetAttribute("KlientPodszedl", if doszedl then "doszedl" else "scenka") -- scenka zwykle rusza po drodze
			bezRuchuOd = os.clock()
		end
		return
	end
	local r, cel = korzen(), celBiegu(id)
	if r and typeof(cel) == "Vector3" and stoi > BG.wroc_s and poziomo(cel - r.Position).Magnitude > BG.wroc_odl then
		biegCzeka = id
	end
end

-- król z bramy: po scence pakiet bramy oddaje go w tym samym miejscu (atrybut D.brama.oddany), bez iskier i bez przerwy
task.spawn(function()
	local b = workspace:WaitForChild(D.brama.kontener, 120)
	if not b then
		return
	end
	b:GetAttributeChangedSignal(D.brama.oddany):Connect(function()
		local cf = b:GetAttribute(D.brama.oddany)
		if typeof(cf) == "CFrame" and not koniec and gracz:GetAttribute(D.atrybuty.trwa) == true then
			postawKrola(cf, nil, true)
		end
	end)
end)

------------------------------------------------------------------ wiadomości z serwera
zdarzenia.OnClientEvent:Connect(function(rodzaj, dane)
	if rodzaj == "krok" and type(dane) == "table" then
		-- wejscie: pierwsza wiadomość po starcie poradnika na serwerze (ponowne wejście) — krok od nowa, z przeniesieniem
		local stary = if dane.wejscie == true then nil else (biezacy and biezacy.id)
		biezacy = dane
		kontener:SetAttribute("KlientKrok", dane.id)
		if dane.id ~= stary then
			skokCzeka = if dane.skok == true then dane.id else nil
			biegCzeka = if walkaKroku(dane.id) or typeof(dane.bieg) == "Vector3" then dane.id else nil
			puls = os.clock()
			pokaz = { czas = 0, zmiana = nil, wyslane = false, petPrzed = podpisPeta() }
			wyswietlane.pokaz = nil
			schowajPokaz()
			-- cel w świecie: król zostaje tam, gdzie stoi, i rusza przed kotem, gdy skończą się scenki i okna (prowadz);
			-- następny krok w tym samym miejscu (jajko → pet → umiejętność): zostaje i mówi nowe zdanie; pożegnanie: zostaje
			local tuSamo = krol ~= nil and typeof(dane.krol) == "CFrame" and (krol.cf.Position - dane.krol.Position).Magnitude < 1.5
			if dane.id == "koniec" then
				if not krol then
					postawKrola(dane.krol, nil)
				end
				task.spawn(pozegnanie)
			elseif biegCzeka then
				if krol then
					mow(krol, nil)
				end
			elseif T.krol_mowi[dane.id] and tuSamo then
				mow(krol, T.krol_mowi[dane.id], CZ.krol_mowi_s)
				krol.powital = false
			elseif T.krol_mowi[dane.id] and typeof(dane.krol) == "CFrame" then
				postawKrola(dane.krol, T.krol_mowi[dane.id])
			else
				usunKrola(true)
			end
		end
		odswiez()
	elseif rodzaj == "nagroda" and type(dane) == "table" then
		table.insert(nagrody, dane)
	elseif rodzaj == "rada" and type(dane) == "string" and T.rady[dane] then
		table.insert(nagrody, { rada = dane })
	elseif rodzaj == "skok" and type(dane) == "table" then
		skokOdp = dane
	elseif rodzaj == "koniec" then
		koniec = true
		-- profil „pominiety” (tylko haczyk prób — SKIP był w wersji 1365): król znika w iskrach od razu (bez pożegnania)
		usunKrola(type(dane) == "table" and dane.pominiety == true)
		odswiez()
		kontener:SetAttribute("KlientKoniec", if type(dane) == "table" and dane.pominiety == true then "pominiety" else "ukonczony")
		task.delay(4, function()
			RunService:UnbindFromRenderStep(WSKAZNIKI) -- Karol 20.12: po poradniku bez rysowania co klatkę
			gui:Destroy()
			pasy:Destroy()
			znacznik:Destroy()
			lokalne:Destroy()
		end)
	end
end)

-- Karol 20.12 (zadanie: kropki alertów / strzałki poradnika): odświeżanie celu we własnej pętli — wyskoki nagrody
-- i rady (3–4 s) oraz przejście z zasłoną czekają w drugiej pętli i nie zatrzymują już strzałek
task.spawn(function()
	while kontener.Parent and not koniec do
		local ok, blad = pcall(odswiez)
		if not ok then
			warn(D.prefiks .. "odświeżenie: " .. tostring(blad))
			task.wait(1)
		end
		task.wait(CZ.odswiez_s)
	end
end)

RunService.Heartbeat:Connect(function()
	local r = korzen()
	local v = if r then r.AssemblyLinearVelocity else Vector3.zero
	if Vector3.new(v.X, 0, v.Z).Magnitude > 1 then
		bezRuchuOd = os.clock()
	end
end)

-- po kliknięciu albo dotknięciu okno zwykle od razu zmienia stronę albo przycisk — cel strzałki liczymy zaraz potem
-- (jedno odświeżenie na serię kliknięć), nie dopiero w następnym obiegu pętli
do
	local UIS = game:GetService("UserInputService")
	local czeka = false
	local function poKliknieciu()
		if czeka or koniec then
			return
		end
		czeka = true
		task.delay(CZ.odswiez_s / 4, function()
			czeka = false
			local ok, blad = pcall(odswiez)
			if not ok then
				warn(D.prefiks .. "odświeżenie po kliknięciu: " .. tostring(blad))
			end
		end)
	end
	-- klik, dotknięcie, klawisz (E przy kowalu i magu) i przycisk pada
	UIS.InputEnded:Connect(function(wejscie)
		local t = wejscie.UserInputType
		if t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch or t == Enum.UserInputType.Keyboard
			or t == Enum.UserInputType.Gamepad1 then
			poKliknieciu()
		end
	end)
end

task.spawn(function()
	while kontener.Parent and not koniec do
		-- przed biegiem wyskok czeka na zamknięcie okna (wchodził na okno kuźni) i pokazuje się z boku, w biegu
		if #nagrody > 0 and not scenka() and not skokTrwa and not (biegCzeka ~= nil and oknoOtwarte() ~= nil) then
			local n = table.remove(nagrody, 1)
			local okN, bladN = pcall(pokazNagrode, n, prowadzi == "bieg" or biegCzeka ~= nil)
			if not okN then
				warn(D.prefiks .. "wyskok: " .. tostring(bladN))
				nagroda.Visible = false
			end
		end
		task.wait(CZ.odswiez_s)
	end
end)

-- przeniesienie pod króla i biegi: własna pętla, więc wyskok nagrody nie zatrzymuje króla
task.spawn(function()
	while kontener.Parent and not koniec do
		if skokCzeka and not skokTrwa and gotowyDoSkoku() then
			local okS, bladS = pcall(przejscie)
			if not okS then
				warn(D.prefiks .. "przejście: " .. tostring(bladS))
				skokTrwa, skokCzeka = false, nil
				zaslona.Visible = false
			end
		end
		if biezacy and not skokTrwa then
			local okB, bladB = pcall(if biegCzeka and spokoj() then prowadz else pilnujPostoju)
			if not okB then
				warn(D.prefiks .. "prowadzenie: " .. tostring(bladB))
				prowadzi, biegCzeka = nil, nil
			end
		end
		task.wait(CZ.odswiez_s)
	end
end)

------------------------------------------------------------------ haczyk testowy
-- @proby: haczyk testowy, w wydaniu wycięty (tools/publikacja_bc.py)
sterowanie.OnInvoke = function(polecenie)
	if polecenie == "stan" then
		local b = wyswietlane.okno
		local srodek = nil
		if b and b.Parent then
			-- środek w układzie AbsolutePosition (tak liczy kliknięcia narzędzie prób user_mouse_input)
			local poz, roz = b.AbsolutePosition, b.AbsoluteSize
			srodek = { math.floor(poz.X + roz.X / 2), math.floor(poz.Y + roz.Y / 2) }
		end
		return {
			oknoSrodek = srodek,
			kamera = workspace.CurrentCamera and workspace.CurrentCamera.CameraType.Name, hud = ekran(O.hud) ~= nil,
			kino = ekrany:FindFirstChild(D.brama.kino) ~= nil, walka = ekran(W.ekran) ~= nil, wyborKlasy = ekran("ClassSelect") ~= nil,
			otwarteOkno = if oknoOtwarte() then oknoOtwarte().Name else nil, scenka = scenka(),
			krok = biezacy and biezacy.id, pasek = pasek.Visible and gui.Enabled, tekst = tytul.Text,
			numer = plakietkaTekst.Text, darmo = false, znacznik = znacznik.Enabled, odmowa = odmowaWidac(),
			podpis = if znacznik.Enabled then znacznikTekst.Text elseif obrysCelu.Enabled then "obrys" else "",
			obrys = if obrysCelu.Enabled and obrysCelu.Adornee then obrysCelu.Adornee:GetFullName() else nil,
			krawedz = brzeg.Visible, okno = if b then b:GetFullName() else nil,
			oknoTekst = wyswietlane.oknoTekst,
			pokaz = { aktywny = wyswietlane.pokaz ~= nil, czas = pokaz.czas, wyslane = pokaz.wyslane,
				kursor = pokazKursor.Visible, podpis = pokazPodpis.Visible,
				zDo = if wyswietlane.pokaz then { wyswietlane.pokaz.z:GetFullName(), wyswietlane.pokaz["do"]:GetFullName() } else nil },
			krol = krol ~= nil, krolDymek = krol ~= nil and krol.dymek ~= nil and krol.dymek.Enabled,
			krolWidac = krol ~= nil and krol.model ~= nil and krol.model:IsDescendantOf(workspace),
			auto = ekran("AutoWalka") ~= nil,
			nagroda = nagroda.Visible, kolejkaNagrod = #nagrody, baner = baner.Visible, zajety = zajety(),
			celSwiata = if wyswietlane.cel then { wyswietlane.cel.X, wyswietlane.cel.Y, wyswietlane.cel.Z } else nil,
			koniec = koniec, krolMiejsce = if krol then { krol.cf.X, krol.cf.Y, krol.cf.Z } else nil,
			cel = if biezacy and typeof(biezacy.cel) == "Vector3" then { biezacy.cel.X, biezacy.cel.Y, biezacy.cel.Z } else nil,
			skokCzeka = skokCzeka, skokTrwa = skokTrwa, skokow = skokow, zaslona = zaslona.Visible,
			gotowyDoSkoku = gotowyDoSkoku(), biegCzeka = biegCzeka, prowadzi = prowadzi, biegow = biegow,
			bieg = kontener:GetAttribute("KlientBieg"), krolBiegnie = krol ~= nil and krol.bieg ~= nil,
		}
	elseif polecenie == "plansza" then
		-- próba: koniec pokazu zakładania peta od razu (jak po dwóch pętlach)
		koniecPokazu()
		return pokaz.wyslane
	end
	return nil
end
-- @/proby

zdarzenia:FireServer("gotowy")
kontener:SetAttribute(D.atrybuty.klient, true)
