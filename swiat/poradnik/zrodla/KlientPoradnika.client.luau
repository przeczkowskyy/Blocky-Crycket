--[[
	KlientPoradnika — poradnik v2 u gracza (przebieg Karola z 14.12.2026; Script, RunContext = Client, w kontenerze
	Workspace/Poradnik; od 15.12.2026, D-280, do wydania — każdy nowy gracz). Nic nie pokazuje, dopóki serwer poradnika
	nie przyśle kroku (serwer decyduje, kto dostaje poradnik). Cudze ekrany (okna Pawła, HUD) tylko CZYTA: położenie
	przycisków i ich napisy; niczego w nich nie zmienia.

	Co rysuje (styl Candy Sky: LuckiestGuy, gruby ciemny obrys, strzałka z Shared.CandyKit.Male.StrzalkaDol):
		1. linijka celu u góry ekranu: numer kroku „STEP n/6” i cel jednym zdaniem (D-292, Karol 16.12: „nic za darmo” —
		   plakietki FREE nie ma; Rybki na kroki daje król po pierwszej rozmowie, wyskok „+N FISH”);
		2. strzałka w świecie nad celem (skacze, z podpisem) i strzałka przy krawędzi ekranu, gdy cel jest poza kadrem;
		3. w oknach (kuźnia, mag, pety, HUD) strzałka i ramka na właściwym przycisku z krótkim podpisem;
		4. król (rig NPC z pakietu bramy) czeka przy kolejnym celu — macha, gdy gracz podchodzi, i mówi jedno zdanie
		   w dymku; nie chodzi za graczem; po kroku zagrody żegna się i znika w iskrach;
		5. po wygranej ze slime'em wyskok „+6 SLIME GOO”, w zagrodzie plansza petów (3 karty) ze strzałkami po oknie petów —
		   karty idą same (D-292, Karol 16.12: bez NEXT; pasek czasu, karta EQUIP przechodzi po założeniu peta);
		6. przejście do następnego celu (druga runda 14.12, Karol: „żebym się teleportował… zamiast chodzić”): po kroku,
		   gdy nie ma scenek, okien ani wyskoków, zasłona się ściemnia, serwer stawia postać przy celu (przodem do niego),
		   kamera staje za plecami, zasłona się rozjaśnia. Krok „krol” (D-292, Karol 16.12: poradnik rusza dopiero, gdy
		   gracz sam podejdzie do króla): bez zasłony, serwer tylko obraca postać przodem do króla, kamera za plecami;
		8. dymek odmowy, gdy serwer stanu gracza nie pozwolił wydać ani sprzedać Rybek przed końcem poradnika (atrybut
		   gracza D.odmowa.atrybut).
	Bez SKIP TUTORIAL (D-282, Karol 15.12: „Poradnik jest obowiązowy, nie da się go pominąć”); krok, który bardzo długo
	się nie kończy, kończy po cichu serwer (ciche zabezpieczenie) — klient dostaje po prostu następny krok.
	Wszystko chowa się na czas scenek i walk (kamera nie Custom, ekran walki, wybór klasy, pasy kinowe bramy) i gdy HUD
	jest schowany. Klient → serwer: "gotowy", "plansza", "pozegnanie", "skok" (położenie króla przy kroku „krol”).
	Haczyk testowy Sygnaly/SterowanieProbyKlienta: ("stan") → opis tego, co widać (próba w Play) · ("plansza") — następna
	karta planszy petów od razu (jak koniec czasu karty).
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
local zdarzenia = kontener:WaitForChild("Zdalne"):WaitForChild("ZdarzeniaPoradnika")
-- @proby: haczyk testowy, w wydaniu wycięty (tools/publikacja_bc.py)
local sterowanie = kontener:WaitForChild("Sygnaly"):WaitForChild("SterowanieProbyKlienta") -- = dane.py → proby.klient
-- @/proby
local ekrany = gracz:WaitForChild("PlayerGui")

local U, T, O, CZ, W = D.ui, D.teksty, D.okna, D.czasy, D.walka
local FONT = Font.new(U.czcionka)
local FONT_T = Font.new(U.czcionka_tresci)
local function kolor(h)
	return Color3.fromHex(h)
end
local TUSZ, GRANAT, ZOLTY, ZIELONY = kolor(U.tusz), kolor(U.granat), kolor(U.zolty), kolor(U.zielony)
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
local LAPA = Kit and Kit.Ikona and Kit.Ikona.Lapa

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

-- 5. plansza petów (karta u dołu ekranu)
local plansza = nowy("Frame", { Name = "Plansza", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -96),
	Size = UDim2.fromOffset(620, 150), BackgroundColor3 = BIALY, Visible = false, ZIndex = 50 }, gui)
rog(plansza, UDim.new(0, 26))
obrys(plansza, 4)
nowy("UIGradient", { Rotation = 90, Color = ColorSequence.new(Color3.fromRGB(255, 255, 255), Color3.fromRGB(222, 238, 255)) }, plansza)
-- skala planszy poza wspólną listą skal: liczy ją ulozPlansze (przy otwartym oknie mniejsza, obok panelu okna)
local skalaPlanszy = nowy("UIScale", {}, plansza)
local planszaIkona = nowy("Frame", { Position = UDim2.fromOffset(18, 23), Size = UDim2.fromOffset(104, 104), BackgroundColor3 = ZOLTY,
	ZIndex = 51 }, plansza)
rog(planszaIkona)
obrys(planszaIkona, 3)
nowy("ImageLabel", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.7, 0.7),
	BackgroundTransparency = 1, Image = LAPA or "", ScaleType = Enum.ScaleType.Fit, ImageColor3 = GRANAT, ZIndex = 52 }, planszaIkona)
local planszaTytul = napis(plansza, "", { Position = UDim2.fromOffset(140, 16), Size = UDim2.fromOffset(300, 40),
	TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = GRANAT, ZIndex = 51 })
local planszaTekst = nowy("TextLabel", { BackgroundTransparency = 1, FontFace = FONT_T, TextWrapped = true, TextSize = 22,
	TextXAlignment = Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Top, TextColor3 = GRANAT, Text = "",
	Position = UDim2.fromOffset(140, 60), Size = UDim2.fromOffset(300, 76), ZIndex = 51 }, plansza)
local planszaStrona = napis(plansza, "", { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -22, 0, 14),
	Size = UDim2.fromOffset(60, 26), TextColor3 = Color3.fromRGB(120, 150, 190), ZIndex = 51 })
-- D-292 (Karol 16.12: „Nie każ graczowi klikać next”): zamiast NEXT pasek czasu karty u dołu planszy — karta idzie sama
local planszaCzas = nowy("Frame", { Name = "Czas", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -12),
	Size = UDim2.new(1, -40, 0, 12), BackgroundColor3 = Color3.fromRGB(200, 220, 245), ZIndex = 52 }, plansza)
rog(planszaCzas)
obrys(planszaCzas, 2)
local planszaCzasPas = nowy("Frame", { Name = "Pas", Size = UDim2.fromScale(0, 1), BackgroundColor3 = ZIELONY, ZIndex = 53 }, planszaCzas)
rog(planszaCzasPas)
nowy("UIGradient", { Rotation = 90, Color = ColorSequence.new(Color3.fromRGB(150, 235, 110), Color3.fromRGB(60, 170, 70)) }, planszaCzasPas)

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
	ResetOnSpawn = false, MaxDistance = U.znacznik_zasieg, Size = UDim2.fromOffset(U.znacznik_px * 2.6, U.znacznik_px * 1.7),
	Enabled = false }, ekrany)
local znacznikWnetrze = nowy("Frame", { BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, znacznik)
local skalaZnacznika = skala(znacznikWnetrze)
nowy("ImageLabel", { Name = "Strzalka", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 1),
	Size = UDim2.fromOffset(U.znacznik_px * 0.8, U.znacznik_px * 0.8 * STRZALKA_PROP), BackgroundTransparency = 1,
	Image = STRZALKA_OBRAZ }, znacznikWnetrze)
local znacznikPodpis = nowy("Frame", { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0), BackgroundColor3 = BIALY,
	Size = UDim2.fromOffset(0, 40), AutomaticSize = Enum.AutomaticSize.X }, znacznikWnetrze)
rog(znacznikPodpis)
obrys(znacznikPodpis, 3)
nowy("UIPadding", { PaddingLeft = UDim.new(0, 12), PaddingRight = UDim.new(0, 12) }, znacznikPodpis)
nowy("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center,
	Padding = UDim.new(0, 8), SortOrder = Enum.SortOrder.LayoutOrder }, znacznikPodpis)
local znacznikTekst = nowy("TextLabel", { BackgroundTransparency = 1, FontFace = FONT, TextSize = 22, TextColor3 = GRANAT, Text = "",
	Size = UDim2.fromOffset(0, 40), AutomaticSize = Enum.AutomaticSize.X, LayoutOrder = 1 }, znacznikPodpis)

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
local krol = nil -- { folder, model, u, cf, dymek, tekst, powital, tulow, glowa, znika }

local function usunKrola(efekt)
	local k = krol
	krol = nil
	if not k then
		return
	end
	if efekt and k.model and k.model.Parent then
		iskry(k.cf + UP * 3, 26)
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
	return if h < U.telefon_wys then math.clamp(h / 480, 0.6, 1) else skalaEkranu() -- 338 px wysokości → 0,7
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

local function postawKrola(cf, tekst)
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
	iskry(cf + UP * 3, 18)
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

-- plansza petów przy otwartym oknie gry (D-282, telefon: w prawym dolnym rogu zasłaniała dół okna petów — przyciski
-- i kartę peta): obok panelu okna (pod, nad, z prawej, z lewej) w największej skali do U.plansza_okno × skala ekranu;
-- gdy obok nie mieści się nawet w U.plansza_min tej skali — u góry ekranu, na środku, na pasie tytułu okna (tam nie
-- ma przycisków potrzebnych w poradniku). Bez okna — u dołu ekranu jak dotąd.
local PLANSZA = Vector2.new(620, 150) -- = rozmiar ramki planszy (niżej przy tworzeniu)
local function panelOkna(g)
	-- największy widoczny element okna, który nie jest tłem na cały ekran (OknoPetow: Panel; Backdrop pominięty)
	local ekr = gui.AbsoluteSize
	local naj, najPole = nil, 0
	for _, c in g:GetChildren() do
		if c:IsA("GuiObject") and c.Visible then
			local s = c.AbsoluteSize
			if not (s.X >= ekr.X * 0.95 and s.Y >= ekr.Y * 0.95) and s.X * s.Y > najPole then
				naj, najPole = c, s.X * s.Y
			end
		end
	end
	return naj
end

local planszaUklad = ""
local planszaSkala = 1
local planszaTween = nil -- wejście planszy (skala); zmiana układu je przerywa
local function ulozPlansze(okno)
	local s = skalaEkranu()
	local kotw, poz, k = Vector2.new(0.5, 1), UDim2.new(0.5, 0, 1, -96), s
	if okno then
		local ekr = gui.AbsoluteSize
		local m = U.plansza_odstep
		local kMax = s * U.plansza_okno
		local panel = panelOkna(okno)
		local najK, najSrodek = 0, nil
		if panel then
			local a, r = prostokat(panel)
			for _, p in {
				{ 0, a.Y + r.Y, ekr.X, ekr.Y - a.Y - r.Y }, -- pod panelem
				{ 0, 0, ekr.X, a.Y }, -- nad panelem
				{ a.X + r.X, 0, ekr.X - a.X - r.X, ekr.Y }, -- z prawej
				{ 0, 0, a.X, ekr.Y }, -- z lewej
			} do
				local kk = math.min(kMax, (p[3] - 2 * m) / PLANSZA.X, (p[4] - 2 * m) / PLANSZA.Y)
				if kk > najK then
					najK, najSrodek = kk, Vector2.new(p[1] + p[3] / 2, p[2] + p[4] / 2)
				end
			end
		end
		if najSrodek and najK >= kMax * U.plansza_min then
			kotw, poz, k = Vector2.new(0.5, 0.5), UDim2.fromOffset(math.floor(najSrodek.X), math.floor(najSrodek.Y)), najK
		else
			k = math.min(kMax, (ekr.X - 2 * m) / PLANSZA.X)
			kotw, poz = Vector2.new(0.5, 0), UDim2.new(0.5, 0, 0, m)
		end
	end
	planszaSkala = k
	local uklad = string.format("%s|%d,%d|%.3f", tostring(okno ~= nil), poz.X.Offset, poz.Y.Offset, k)
	if uklad ~= planszaUklad then
		planszaUklad = uklad
		if planszaTween then
			planszaTween:Cancel()
			planszaTween = nil
		end
		plansza.AnchorPoint = kotw
		plansza.Position = poz
		skalaPlanszy.Scale = k
	end
end

local function oknoOtwarte()
	for _, n in O.lista do
		local g = ekran(n)
		local h = g and g:FindFirstChild(O.holder)
		if g and (not h or not h:IsA("GuiObject") or h.Visible) then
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
	if k:GetAttribute("PrzelotPoBramie") ~= nil then
		return true
	end
	local cb = workspace:FindFirstChild("CutscenkaBiomu")
	if cb and cb:GetAttribute("KlientTrwa") == true then
		return true
	end
	for _, n in { "LasPasGra", "BagnoPasGra", "DzunglaPasGra" } do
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
local stronaPlanszy = 0 -- 0 = jeszcze nie przy zagrodzie, 1…3 = karta planszy, 4 = przeklikana
local pozegnanieTrwa = false
local koniec = false
local wyswietlane = { cel = nil, okno = nil, krawedz = false, znacznik = false, tekst = nil, oknoTekst = nil, oknoDymek = nil }

local function korzen()
	local c = gracz.Character
	return c and c:FindFirstChild("HumanoidRootPart")
end

local function najblizszySlime(od)
	local k = workspace:FindFirstChild(W.kontener)
	local st = k and k:FindFirstChild(W.stan)
	if not st then
		return nil, nil
	end
	local naj, najPoz, najLv, najD = nil, nil, math.huge, math.huge
	for _, c in st:GetChildren() do
		local p = c:GetAttribute(W.pozycja)
		if c:GetAttribute(W.atr_gatunku) == W.gatunek and c:GetAttribute(W.straznik) ~= true and typeof(p) == "Vector3" then
			local lv = c:GetAttribute(W.poziom) or 99
			local d = if od then (p - od).Magnitude else 0
			if lv < najLv or (lv == najLv and d < najD) then
				naj, najPoz, najLv, najD = c, p, lv, d
			end
		end
	end
	return naj, najLv
end

-- cel w świecie: (punkt, podpis, —, tekst celu); krok „krol” i „slime” liczone tutaj, reszta z serwera (trzecie pole
-- zostało po plakietce FREE — D-292: zawsze false)
local slimeCel = nil
local function celSwiata(r)
	local id = biezacy and biezacy.id
	if not id then
		return nil
	end
	if id == "krol" then
		if gracz:GetAttribute(D.brama.klucz) == true and gracz:GetAttribute(D.brama.otwarta) ~= true then
			return punkt(sciezka(D.brama.punkt)), T.znacznik.krol_klucz, false, T.cel.krol_klucz
		end
		local f = workspace:FindFirstChild(D.brama.krol)
		local m = f and f:FindFirstChildWhichIsA("Model")
		local p = if m then m:GetPivot().Position + UP * 5.5 else punkt(sciezka(D.brama.punkt))
		return p, T.znacznik.krol, false, T.cel.krol
	elseif id == "slime" then
		local c, lv = najblizszySlime(r and r.Position)
		slimeCel = c
		if c then
			return c:GetAttribute(W.pozycja), "LV " .. tostring(lv), false, T.cel.slime
		end
		return punkt(sciezka(D.brama.punkt)), T.znacznik.slime, false, T.cel.slime
	elseif id == "koniec" then
		return nil, nil, false, T.cel.koniec
	end
	local p = biezacy.cel
	return if typeof(p) == "Vector3" then p else nil, T.znacznik[id], false, T.cel[id]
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
		local pasuje = not R.plansza or (stronaPlanszy >= R.plansza[1] and stronaPlanszy <= R.plansza[2])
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
-- karta planszy: od kiedy pokazana (czas liczy się tylko, gdy plansza jest na ekranie), czy gracz już zrobił „po”
local karta = { nr = 0, czas = 0, zrobione = nil, petPrzed = nil, zagrodaPrzed = nil, juzBylo = false }

local function podpisPeta()
	return tostring(gracz:GetAttribute(D.plansza_auto.pet)) .. "|" .. tostring(gracz:GetAttribute(D.plansza_auto.pet2))
end

local function ustawPlansze()
	local K = T.plansza[stronaPlanszy]
	if not K then
		plansza.Visible = false
		return
	end
	if karta.nr ~= stronaPlanszy then
		karta.nr, karta.czas, karta.zrobione = stronaPlanszy, 0, nil
		karta.petPrzed = podpisPeta()
		karta.zagrodaPrzed = gracz:GetAttribute(D.plansza_auto.w_zagrodzie)
		-- pierwszy pet z jajka bywa już założony — wtedy karta „po” trwa zwykłe s sekund
		karta.juzBylo = K.po == "zalozenie" and gracz:GetAttribute(D.plansza_auto.pet) ~= nil
	end
	planszaTytul.Text = K.tytul
	planszaTekst.Text = K.tekst
	planszaStrona.Text = string.format("%d/%d", stronaPlanszy, #T.plansza)
	if not plansza.Visible then
		plansza.Visible = true
		ulozPlansze(oknoOtwarte())
		skalaPlanszy.Scale = planszaSkala * 0.6
		planszaTween = TweenService:Create(skalaPlanszy, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
			{ Scale = planszaSkala })
		planszaTween:Play()
	end
end

local function nastepnaKarta()
	if stronaPlanszy < 1 or stronaPlanszy > #T.plansza then
		return
	end
	stronaPlanszy += 1
	if stronaPlanszy > #T.plansza then
		plansza.Visible = false
		zdarzenia:FireServer("plansza")
	else
		ustawPlansze()
	end
end

-- czas karty (co klatkę, gdy planszę widać): karta bez „po” — s sekund; karta z „po” (zalozenie) — do ruchu gracza
-- (pet wyszedł z zagrody albo zmienił się pet za graczem) i jeszcze D.plansza_auto.po_ruchu_s, najwyżej maks_s
local function czasKarty(dt)
	local K = T.plansza[stronaPlanszy]
	if not K or karta.nr ~= stronaPlanszy then
		return
	end
	karta.czas += dt
	local ile = K.s or 5
	if K.po == "zalozenie" and not karta.juzBylo then
		if not karta.zrobione then
			local wz = gracz:GetAttribute(D.plansza_auto.w_zagrodzie)
			local mniej = type(wz) == "number" and type(karta.zagrodaPrzed) == "number" and wz < karta.zagrodaPrzed
			if mniej or podpisPeta() ~= karta.petPrzed then
				karta.zrobione = karta.czas
			end
		end
		ile = if karta.zrobione then math.min(K.maks_s or ile, karta.zrobione + D.plansza_auto.po_ruchu_s) else (K.maks_s or ile)
	end
	planszaCzasPas.Size = UDim2.fromScale(math.clamp(karta.czas / math.max(ile, 0.1), 0, 1), 1)
	if karta.czas >= ile then
		nastepnaKarta()
	end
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
	local p, podpis, _, tekst = celSwiata(r)
	-- linijka celu; przy otwartym oknie gry schowana (15.12.2026, próba na telefonie: zasłaniała baner i nagłówek okna,
	-- a podpis strzałki w oknie wchodził na nią) — w oknie prowadzi strzałka z podpisem
	if schowaj or okno ~= nil then
		pasek.Visible = false
	else
		pokazPasek(tekst or "", biezacy.nr, biezacy.razem)
	end
	-- plansza petów przy zagrodzie
	local etap = D.etapy[biezacy.id] or {}
	if etap.plansza and not schowaj and stronaPlanszy == 0 and r and p
		and (Vector3.new(r.Position.X, 0, r.Position.Z) - Vector3.new(p.X, 0, p.Z)).Magnitude <= CZ.plansza_zasieg then
		stronaPlanszy = 1
		ustawPlansze()
	end
	plansza.Visible = plansza.Visible and not schowaj and stronaPlanszy >= 1 and stronaPlanszy <= #T.plansza
	if plansza.Visible then
		ulozPlansze(okno) -- D-282: przy oknie obok panelu albo u góry, nie na przyciskach okna
	end
	if not schowaj and stronaPlanszy >= 1 and stronaPlanszy <= #T.plansza and etap.plansza and not plansza.Visible then
		ustawPlansze()
	end
	-- znacznik w świecie i strzałka przy krawędzi (nie, gdy otwarte okno albo przy planszy)
	local pokazSwiat = not schowaj and okno == nil and p ~= nil and not (etap.plansza and stronaPlanszy >= 1)
	wyswietlane.cel = if pokazSwiat then p else nil
	wyswietlane.znacznik = pokazSwiat
	if pokazSwiat then
		local blisko = r and (r.Position - p).Magnitude < CZ.blisko_st
		local bliskoTekst = T.znacznik["blisko_" .. biezacy.id]
		znacznikTekst.Text = if blisko and bliskoTekst then bliskoTekst else (podpis or "")
	end
	znacznik.Enabled = pokazSwiat
	-- wskaźnik w oknie
	local b, bTekst, bDymek = nil, nil, nil
	if not schowaj or okno ~= nil then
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

-- co klatkę: strzałki i ramka idą za celem, król oddycha i patrzy na gracza
RunService.Heartbeat:Connect(function(dt)
	local t = os.clock()
	local kam = workspace.CurrentCamera
	-- znacznik w świecie
	if wyswietlane.znacznik and wyswietlane.cel then
		local p = wyswietlane.cel
		if biezacy and biezacy.id == "slime" and slimeCel and slimeCel.Parent then
			local q = slimeCel:GetAttribute(W.pozycja)
			if typeof(q) == "Vector3" then
				p = q
			end
		end
		kotwica.Position = p + UP * U.znacznik_nad
		znacznik.StudsOffsetWorldSpace = Vector3.new(0, math.abs(math.sin(t * 3)) * U.znacznik_ruch, 0)
		-- strzałka przy krawędzi, gdy cel poza kadrem
		local v, naEkranie = kam:WorldToViewportPoint(kotwica.Position)
		local vp = kam.ViewportSize
		local wKadrze = naEkranie and v.Z > 0 and v.X > 0 and v.X < vp.X and v.Y > 0 and v.Y < vp.Y
		if not wKadrze and vp.X > 0 then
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
	if b and b.Parent then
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
			wskazStrzalka.Position = UDim2.fromOffset(srodekX, spod + ruch)
			wskazPodpis.AnchorPoint = Vector2.new(0.5, 0)
			wskazPodpis.Position = UDim2.fromOffset(podpisX, spod + hStrz + 6 * s)
		else
			wskazStrzalka.AnchorPoint = Vector2.new(0.5, 1)
			wskazStrzalka.Rotation = 0
			wskazStrzalka.Position = UDim2.fromOffset(srodekX, gora - ruch)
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
	-- plansza petów idzie sama (D-292)
	if plansza.Visible and gui.Enabled then
		czasKarty(dt)
	end
	-- puls linijki celu przy nowym celu
	local u = math.clamp((t - puls) / 0.35, 0, 1)
	skalaPaska.Scale = skalaEkranu() * (1 + 0.14 * (1 - u) * (1 - u))
	-- król
	local k = krol
	if k and k.folder and k.folder.Parent and not k.znika then
		local r = korzen()
		local d = if r then (r.Position - k.cf.Position).Magnitude else math.huge
		if d < D.krol.widac_z then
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
		if k.dymek then
			local planszaAktywna = stronaPlanszy >= 1 and stronaPlanszy <= #T.plansza
			local mowi = d < D.krol.mowi_z and not zajety() and oknoOtwarte() == nil and not planszaAktywna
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
local function pokazNagrode(info)
	local rada = info.rada and T.rady[info.rada]
	local rybki = if type(info.rybki) == "number" then info.rybki else nil -- D-292: dar Rybek od króla (bez ikony składnika)
	blask.Visible = rada == nil and rybki == nil
	nagroda.Position = UDim2.new(0.5, 0, 0, if rada or rybki then 40 else 84)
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

local function pozegnanie()
	if pozegnanieTrwa then
		return
	end
	pozegnanieTrwa = true
	-- najpierw spokój: bez scenek, bez otwartych okien i bez wyskoku rady
	while zajety() or oknoOtwarte() ~= nil or #nagrody > 0 or nagroda.Visible do
		task.wait(0.25)
	end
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
	baner.Visible = true
	skalaBanera.Scale = 0.2
	TweenService:Create(skalaBanera, TweenInfo.new(0.4, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = skalaEkranu() }):Play()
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

------------------------------------------------------------------ przeniesienie do celu kroku (D.skok)
local SK = D.skok
local skokCzeka = nil -- id kroku, po którym czeka przeniesienie
local skokTrwa = false
local skokOdp = nil -- odpowiedź serwera { ok, powod, krok }
local skokow = 0

local function krolBramy()
	local f = workspace:FindFirstChild(D.brama.krol)
	local m = f and (if f:IsA("Model") then f else f:FindFirstChildWhichIsA("Model"))
	return if m then m:GetPivot().Position else nil
end

-- spokój: bez scenek i walk, bez otwartych okien, wyskoków, planszy petów i pożegnania
local function gotowyDoSkoku()
	return not zajety() and oknoOtwarte() == nil and #nagrody == 0 and not nagroda.Visible and not pozegnanieTrwa
		and not (stronaPlanszy >= 1 and stronaPlanszy <= #T.plansza) and korzen() ~= nil
end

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

local function przejscie()
	local id = skokCzeka
	local r = korzen()
	if not id or not r or not biezacy or biezacy.id ~= id then
		skokCzeka = nil
		return
	end
	-- najpierw sprawdzamy odległość (bez zasłony, gdy gracz już stoi przy celu)
	local arg = nil
	if id == D.kroki[1] then
		arg = krolBramy()
		if not arg then
			return -- król jeszcze nie stanął — spróbujemy w następnym obiegu
		end
		if (r.Position - arg).Magnitude <= SK.krol_min then
			skokCzeka = nil
			return
		end
	else
		local cel = biezacy.skokDo
		if typeof(cel) ~= "Vector3" or Vector3.new(r.Position.X - cel.X, 0, r.Position.Z - cel.Z).Magnitude <= SK.min_odl then
			skokCzeka = nil
			return
		end
	end
	skokTrwa = true
	-- krok „krol” (D-292): tylko obrót przodem do króla — bez zasłony
	local obrot = id == D.kroki[1] and SK.krol_obrot == true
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
	skokTrwa = false
end

------------------------------------------------------------------ wiadomości z serwera
zdarzenia.OnClientEvent:Connect(function(rodzaj, dane)
	if rodzaj == "krok" and type(dane) == "table" then
		-- wejscie: pierwsza wiadomość po starcie poradnika na serwerze (ponowne wejście) — krok od nowa, z przeniesieniem
		local stary = if dane.wejscie == true then nil else (biezacy and biezacy.id)
		biezacy = dane
		kontener:SetAttribute("KlientKrok", dane.id)
		if dane.id ~= stary then
			skokCzeka = if dane.skok == true then dane.id else nil
			puls = os.clock()
			if not (D.etapy[dane.id] or {}).plansza then
				stronaPlanszy = 0
			end
			-- król czeka przy celu kroku; gdy następny krok jest w tym samym miejscu (kuźnia: wykucie → ulepszenie,
			-- mag: zaklęcie → biżuteria, zagroda → drzewko), zostaje i mówi nowe zdanie; przy pożegnaniu zostaje
			local tuSamo = krol ~= nil and typeof(dane.krol) == "CFrame" and (krol.cf.Position - dane.krol.Position).Magnitude < 1.5
			if dane.id == "koniec" then
				if not krol then
					postawKrola(dane.krol, nil)
				end
				task.spawn(pozegnanie)
			elseif T.krol_mowi[dane.id] and tuSamo then
				if krol.dymek then
					krol.dymek:Destroy()
				end
				dymek(krol, T.krol_mowi[dane.id])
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
			gui:Destroy()
			znacznik:Destroy()
			lokalne:Destroy()
		end)
	end
end)

task.spawn(function()
	while kontener.Parent and not koniec do
		local ok, blad = pcall(odswiez)
		if not ok then
			warn(D.prefiks .. "odświeżenie: " .. tostring(blad))
			task.wait(1)
		end
		if #nagrody > 0 and not scenka() and not skokTrwa then
			local n = table.remove(nagrody, 1)
			pokazNagrode(n)
		end
		if skokCzeka and not skokTrwa and gotowyDoSkoku() then
			local okS, bladS = pcall(przejscie)
			if not okS then
				warn(D.prefiks .. "przejście: " .. tostring(bladS))
				skokTrwa, skokCzeka = false, nil
				zaslona.Visible = false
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
			podpis = znacznikTekst.Text, krawedz = brzeg.Visible, okno = if b then b:GetFullName() else nil,
			oknoTekst = wyswietlane.oknoTekst, plansza = if plansza.Visible then stronaPlanszy else 0,
			krol = krol ~= nil, krolDymek = krol ~= nil and krol.dymek ~= nil and krol.dymek.Enabled,
			nagroda = nagroda.Visible, kolejkaNagrod = #nagrody, baner = baner.Visible, zajety = zajety(),
			celSwiata = if wyswietlane.cel then { wyswietlane.cel.X, wyswietlane.cel.Y, wyswietlane.cel.Z } else nil,
			koniec = koniec, krolMiejsce = if krol then { krol.cf.X, krol.cf.Y, krol.cf.Z } else nil,
			cel = if biezacy and typeof(biezacy.cel) == "Vector3" then { biezacy.cel.X, biezacy.cel.Y, biezacy.cel.Z } else nil,
			skokCzeka = skokCzeka, skokTrwa = skokTrwa, skokow = skokow, zaslona = zaslona.Visible,
			gotowyDoSkoku = gotowyDoSkoku(),
			planszaUklad = planszaUklad,
		}
	elseif polecenie == "plansza" then
		-- próba: kolejna karta planszy od razu (jak koniec czasu karty)
		nastepnaKarta()
		return stronaPlanszy
	end
	return nil
end
-- @/proby

zdarzenia:FireServer("gotowy")
kontener:SetAttribute(D.atrybuty.klient, true)
