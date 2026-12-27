--!nonstrict
-- Kocia armia: otwieranie pudeł. Siedem pudeł, siedem przedstawień, każde większe od poprzedniego.
-- Tablica „1 in …” rośnie skokami: im rzadszy kot, tym dłużej nie chce się zatrzymać.
local W = game:GetService("ReplicatedStorage"):WaitForChild("Armia")
local D, R = require(W:WaitForChild("Dane")), require(W:WaitForChild("Rachunki"))
local U = require(script.Parent.Ui)
local H = require(script.Parent.Hud)
local M = require(script.Parent.Modele)
local E = require(script.Parent.Efekty)
local Kam = require(script.Parent.Kamera)
local Kot = require(script.Parent.Kot)
local Dz = require(script.Parent.Dzwiek)
local Zas = require(script.Parent.Zasoby) :: any
local Sc = require(script.Parent.Scena)
local B = require(script.Parent.Bum)
local O = { trwa = false }
local V3, CF, ANG = Vector3.new, CFrame.new, CFrame.Angles
local sin, cos, pi, abs, min, max, floor, rnd, exp, clamp = math.sin, math.cos, math.pi, math.abs, math.min, math.max, math.floor, math.random, math.exp, math.clamp
local hex, n, K = U.hex, U.n, U.K
local SC = V3(0, 600, 900) -- scena daleko od kuchni
local TYL = ANG(0, pi, 0)
local gui, e = nil, {}
local scena -- część z tłem
local kolejka = {} -- funkcje klatki
local teraz = 0
local szybko, pomin = false, false
local chron = false -- wielkiej odsłony nie da się przypadkiem przeskoczyć dotknięciem

------------------------------------------------------------------ scena i napisy
local TLA = {
	karton = { "#A6EBCB", "#2FA58A", "#74CDAA", "#FFF3DC" }, puszka = { "#5CC8FF", "#2F6FE0", "#4FA3D9", "#FFFFFF" }, zabawki = { "#FF8AD0", "#8A3DE0", "#E878BC", "#FFE46B" },
	sejf = { "#FFD45C", "#A8232F", "#A32636", "#FFC23D" }, bomba = { "#9FF0F0", "#3F7FE8", "#59C9C4", "#FFFFFF" }, kosmos = { "#4B2AB8", "#0D0620", "#3A1E6B", "#7B4DFF" },
	donica = { "#B9EEFF", "#3FA9F0", "#86D35C", "#FFF3DC" }, transporterek = { "#4B2A86", "#0B0616", "#43306E", "#9CFF6B" },
	lodowka = { "#22356E", "#070B1E", "#2B3F78", "#8FD8FF" }, polka = { "#FFF3B0", "#FFC23D", "#FFD877", "#FFF3DC" },
}
-- podest z gładkiej siatki krążka
local function krazek(nazwa: string, r: number, gr: number, y: number)
	local p = M.krag(r * 2, gr, Color3.new(1, 1, 1), scena)
	p.Name, p.CFrame = nazwa, CF(SC + V3(0, y, 0))
	return p
end
local function budujScene()
	scena = Instance.new("Folder")
	scena.Name = "ArmiaScena"
	e.podl = krazek("podloga", 15.4, 3, -1.5)
	e.podl2 = krazek("kolo", 18.6, 2.6, -2.5)
	-- tło: wielka plansza z promieniami, zawsze przodem do kamery
	local t = Instance.new("Part")
	t.Name, t.Anchored, t.CanCollide, t.CanQuery, t.CanTouch, t.CastShadow, t.Material, t.Size = "tlo", true, false, false, false, false, Enum.Material.SmoothPlastic, V3(420, 300, 1)
	t.CFrame = CF(SC + V3(0, 20, -110))
	t.Parent = scena
	local s = n("SurfaceGui", { Face = Enum.NormalId.Back, SizingMode = Enum.SurfaceGuiSizingMode.FixedSize, CanvasSize = Vector2.new(1400, 1000), LightInfluence = 0, Brightness = 1 }, t)
	e.tlo = n("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(1, 1, 1) }, s)
	e.tloG = n("UIGradient", { Rotation = 90 }, e.tlo)
	e.pro = n("ImageLabel", { Size = UDim2.fromOffset(2200, 2200), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Image = Zas.cz.promienie_tlo, ImageTransparency = 0.62, BackgroundTransparency = 1, ZIndex = 2 }, e.tlo)
	e.blask = n("ImageLabel", { Size = UDim2.fromOffset(900, 900), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.52), Image = Zas.cz.blask, ImageTransparency = 0.25, BackgroundTransparency = 1, ZIndex = 3 }, e.tlo)
	-- poświata tuż za kotem
	local h = Instance.new("Part")
	h.Name, h.Anchored, h.CanCollide, h.CanQuery, h.CanTouch, h.Transparency, h.Size, h.CFrame = "poswiata", true, false, false, false, 1, V3(1, 1, 1), CF(SC + V3(0, 6, -9))
	h.Parent = scena
	local b = n("BillboardGui", { Size = UDim2.fromScale(44, 44), LightInfluence = 0, Brightness = 1, Adornee = h, ClipsDescendants = false }, h)
	e.halo = n("ImageLabel", { Size = UDim2.fromScale(1, 1), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Image = Zas.cz.halo, ImageTransparency = 1, BackgroundTransparency = 1 }, b)
	e.haloS = n("UIScale", {}, e.halo)
	local sw = Instance.new("Part")
	sw.Name, sw.Anchored, sw.CanCollide, sw.CanQuery, sw.CanTouch, sw.Transparency, sw.Size, sw.CFrame = "swiatlo", true, false, false, false, 1, V3(1, 1, 1), CF(SC + V3(0, 13, 12))
	local l = Instance.new("PointLight")
	l.Range, l.Brightness, l.Shadows = 44, 0.7, false
	l.Parent = sw
	sw.Parent = scena
	e.sw = l
end
local ZN_Y = 0.125 -- wysokość tablicy z szansą przed odsłoną
local jeszcze = false
local function budujGui()
	gui = U.ekran("ArmiaOtwieranie", 20, true)
	gui.Visible = false
	-- przyciski i plakietki w rogach siedzą na osobnym ekranie: pod paskiem Robloksa i poza wycięciem telefonu
	local rogi = U.ekran("ArmiaOtwieranieRogi", 21)
	rogi.Visible = false
	e.rogi = rogi
	gui:GetPropertyChangedSignal("Visible"):Connect(function() rogi.Visible = gui.Visible end)
	e.znak = n("Frame", { Size = UDim2.fromOffset(470, 108), Position = UDim2.fromScale(0.5, ZN_Y), AnchorPoint = Vector2.new(0.5, 0.5) }, gui)
	e.znakS = n("UIScale", {}, e.znak)
	e.tab = U.pudlo(e.znak, { size = UDim2.fromScale(1, 1), kolor = hex("#3A2147"), rog = 34, obrys = 8 })
	e.tab.UIStroke.Color = Color3.new(1, 1, 1)
	e.szansa = U.tekst(e.tab, "", 96, { size = UDim2.new(1, 0, 1, 0), pos = UDim2.fromOffset(0, 12), z = 4 })
	e.nazwa = U.tekst(gui, "", 62, { size = UDim2.new(1, -60, 0, 74), pos = UDim2.new(0.5, 0, 1, -164), kotw = Vector2.new(0.5, 0.5), z = 4 })
	e.nazwaS = n("UIScale", {}, e.nazwa)
	e.rzad = U.tekst(gui, "", 40, { size = UDim2.new(1, -60, 0, 46), pos = UDim2.new(0.5, 0, 1, -112), kotw = Vector2.new(0.5, 0.5), z = 7 })
	e.rzadS = n("UIScale", {}, e.rzad)
	e.rzadG = n("UIGradient", { Enabled = false }, e.rzad)
	e.umie = U.tekst(gui, "", 22, { size = UDim2.new(1, -60, 0, 28), pos = UDim2.new(0.5, 0, 1, -74), kotw = Vector2.new(0.5, 0.5), z = 4 })
	e.now = U.tekst(gui, "NEW!", 70, { size = UDim2.fromOffset(240, 90), pos = UDim2.new(0.5, 268, 0.5, -70), kotw = Vector2.new(0.5, 0.5), z = 6, kolor = K.zolty })
	e.now.Rotation = 14
	e.nowS = n("UIScale", {}, e.now)
	-- trzy gwiazdki: trzecia taka sama sztuka wzmacnia kota
	e.gwr = n("Frame", { Size = UDim2.fromOffset(420, 50), Position = UDim2.new(0.5, 0, 1, -72), AnchorPoint = Vector2.new(0.5, 0.5), ZIndex = 4, BackgroundTransparency = 1 }, gui)
	n("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center, VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 2), SortOrder = Enum.SortOrder.LayoutOrder }, e.gwr)
	e.x5 = U.tekst(gui, "", 34, { size = UDim2.new(1, 0, 0, 40), pos = UDim2.fromScale(0.5, 0.275), kotw = Vector2.new(0.5, 0.5), z = 5, kolor = hex("#9CF58C") })
	e.dal = U.tekst(gui, "TAP TO CONTINUE", 24, { size = UDim2.new(1, 0, 0, 30), pos = UDim2.new(0.5, 0, 1, -30), kotw = Vector2.new(0.5, 0.5), z = 5 })
	e.stop = U.przycisk(rogi, { size = UDim2.fromOffset(150, 58), pos = UDim2.new(1, -16, 0, 10), kotw = Vector2.new(1, 0), kolor = K.czer, tekst = "STOP", roz = 28, z = 9, fn = function() O.auto = false; e.stop.b.Visible = false end })
	e.jeszcze = U.przycisk(rogi, { size = UDim2.fromOffset(236, 88), pos = UDim2.new(1, -20, 1, -20), kotw = Vector2.new(1, 1), kolor = K.ziel, tekst = "OPEN AGAIN", roz = 32, pod = "", podRoz = 18, z = 9, fn = function() jeszcze, pomin = true, true end })
	-- postęp w lewym górnym rogu: księga kotów i dziesiąte pudło ze szczęściem
	local function plakietka(y: number, ikona: string, kolor: Color3)
		local f = U.pudlo(rogi, { size = UDim2.fromOffset(212, 50), pos = UDim2.fromOffset(26, y), kolor = hex("#3A2147"), rog = 25, obrys = 4, z = 3 })
		local ik = U.ikona(f, ikona, { size = UDim2.fromOffset(62, 62), pos = UDim2.new(0, -14, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 6 })
		local t = U.tekst(f, "", 22, { size = UDim2.new(1, -66, 0, 24), pos = UDim2.fromOffset(52, 4), z = 5, maks = true })
		local tor = U.pudlo(f, { size = UDim2.new(1, -72, 0, 11), pos = UDim2.fromOffset(54, 31), kolor = hex("#1F0F29"), rog = 6, obrys = 0, z = 4 })
		local w = n("Frame", { Size = UDim2.fromScale(0, 1), BackgroundColor3 = kolor, ZIndex = 5 }, tor)
		U.rog(w, 6)
		return { f = f, t = t, w = w, i = ik, s = n("UIScale", {}, f) }
	end
	e.ks = plakietka(10, "i_ksiega", hex("#C77BFF"))
	e.lic = plakietka(72, "i_koniczyna", hex("#7BE07A"))
	e.klik = n("TextButton", { Size = UDim2.fromScale(1, 1), Text = "", BackgroundTransparency = 1, ZIndex = 1, AutoButtonColor = false }, gui)
	e.klik.Activated:Connect(function() O.dotknij() end)
	e.siatka = n("Frame", { Size = UDim2.fromOffset(780, 340), Position = UDim2.fromScale(0.5, 0.47), AnchorPoint = Vector2.new(0.5, 0.5), ZIndex = 4 }, gui)
	n("UIGridLayout", { CellSize = UDim2.fromOffset(124, 172), CellPadding = UDim2.fromOffset(12, 14), HorizontalAlignment = Enum.HorizontalAlignment.Center, VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder }, e.siatka)
end
function O.dotknij() if not chron then pomin = true end end
local WSZYSTKIE = #D.kolejnosc * #D.odmiany
local function licznikKsiegi(ile: number, skok: boolean?)
	e.ks.t.Text = "INDEX " .. ile .. "/" .. WSZYSTKIE
	U.ruch(e.ks.w, 0.25, { Size = UDim2.fromScale(clamp(ile / WSZYSTKIE, 0.04, 1), 1) })
	if skok then e.ks.s.Scale = 1.3; U.ruch(e.ks.s, 0.25, { Scale = 1 }, Enum.EasingStyle.Back) end
end
-- zloto = ile pudeł do pewnego złotego kota (tylko siedem pierwszych pudeł w życiu), potem liczy się dziesiąte pudło ze szczęściem
local function licznikSzczescia(ile: number, zloto: number?)
	local r = (ile - 1) % 10 + 1
	U.zmienIkone(e.lic.i, if zloto then "i_gwiazda" else "i_koniczyna")
	e.lic.w.BackgroundColor3 = if zloto then K.zolty else hex("#7BE07A")
	if zloto then
		e.lic.t.Text = if zloto == 0 then "GOLDEN CAT!" elseif zloto == 1 then "GOLDEN CAT NEXT!" else "GOLDEN CAT IN " .. zloto
		U.ruch(e.lic.w, 0.25, { Size = UDim2.fromScale(clamp(1 - zloto / D.ZLOTE_PUDLO, 0.05, 1), 1) })
	else
		e.lic.t.Text = if r == 10 then "5x LUCK!" else "5x LUCK IN " .. (10 - r)
		U.ruch(e.lic.w, 0.25, { Size = UDim2.fromScale(r / 10, 1) })
	end
	e.lic.s.Scale = if r >= 9 or (zloto and zloto <= 1) then 1.25 else 1.08
	U.ruch(e.lic.s, 0.25, { Scale = 1 }, Enum.EasingStyle.Back)
end

------------------------------------------------------------------ czas: kolejka ruchów po kolei
local function klatki(fn) table.insert(kolejka, fn) end
-- ruch trwający „czas” sekund; fn(u) z u 0..1. Dotknięcie przyspiesza
local function ruch(czas: number, fn)
	local t = 0
	while true do
		local dt = task.wait()
		if not O.trwa then return end
		t += dt * (if szybko or pomin then 2.6 else 1)
		local u = min(1, t / czas)
		fn(u, dt)
		if u >= 1 then return end
	end
end
local function czekaj(s: number) ruch(s, function() end) end
local function wygl(u) return u * u * (3 - 2 * u) end
local function spr(u) return 1 - cos(u * pi * 2.6) * exp(-5 * u) end -- sprężynka do 1

------------------------------------------------------------------ pudła
local kam = { poz = SC + V3(0, 8, 24), cel = SC + V3(0, 4.5, 0), pole = 50, obr = 0, prz = 0 }
local function kamera(dt)
	local a = kam.obr
	local d = kam.poz - SC
	local p = SC + V3(d.X * cos(a) + d.Z * sin(a), d.Y, -d.X * sin(a) + d.Z * cos(a))
	-- wąski ekran: patrzymy z trochę dalszej odległości
	local v = workspace.CurrentCamera.ViewportSize
	local asp = v.X / max(1, v.Y)
	return CFrame.lookAt(p, kam.cel) * ANG(0, 0, kam.prz), kam.pole * (if asp < 1.5 then 1.18 else 1)
end
local box -- { w, cf, id, dod = rzeczy pomocnicze }
local function noweP(id: string, cf: CFrame, s: number?)
	local w = M.rzecz(id, s or 1, scena)
	-- kości, których model nie ma, dostają atrapę: brak części nie zatrzyma przedstawienia
	return { w = w, cf = cf, id = id, k = setmetatable({}, { __index = function(_, n) return w.kosci[n] or {} end }), dod = {} }
end
local SKALA_P = { karton = 1.15, sejf = 0.92, bomba = 0.8, lodowka = 1.1, donica = 1, transporterek = 0.95 }
local WYSOKIE = { lodowka = true, bomba = true, donica = true, transporterek = true } -- kamera patrzy wyżej, żeby tablica z szansą nie zasłaniała pudła
local function usunP(b)
	if not b then return end
	M.zniszcz(b.w)
	for _, d in b.dod do if d.w then M.zniszcz(d.w) else d.p:Destroy() end end
	table.clear(b.dod)
	b.krok = nil
end
-- rzecz pomocnicza przy pudle (wanienka, kłąb piany); znika razem z nim
local function dodaj(b, id: string, cf: CFrame, s: number)
	local d = { w = M.rzecz(id, s, scena), cf = cf }
	table.insert(b.dod, d)
	return d
end
local function kula(b, r: number, kolor: Color3, przezr: number, poz: Vector3)
	local p = Instance.new("Part")
	p.Shape, p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = Enum.PartType.Ball, true, false, false, false, false
	p.Material, p.Color, p.Transparency, p.Size, p.CFrame, p.Parent = Enum.Material.SmoothPlastic, kolor, przezr, V3(r, r, r) * 2, CF(poz), scena
	local d = { p = p, r = r }
	table.insert(b.dod, d)
	return d
end
local WEJSCIE, OTWARCIE = {}, {}
local function tup(sila: number) Kam.wstrzasnij(sila, 0.2); E.pyl("kurz", SC + V3(0, 0.4, 0), { skala = 1.4 }) end

-- 1. karton: ma nogi od spodu, wchodzi sam, zagląda, chowa się i trzęsie
WEJSCIE.karton = function(b)
	ruch(1.05, function(u)
		local x = 15 * (1 - u)
		b.cf = CF(SC + V3(x, abs(sin(u * pi * 5)) * 0.9, 0)) * ANG(0, -0.5 * (1 - u), sin(u * pi * 5) * 0.12)
		if floor(u * 5) ~= b.kr then b.kr = floor(u * 5); Dz.graj("krok"); E.pyl("kurz", b.cf.Position, { ile = 0.5 }) end
	end)
	b.k.Oczy.t = CF(0, 0, 0)
	czekaj(0.18)
	ruch(0.3, function(u) b.cf = CF(SC) * ANG(0, sin(u * pi * 2) * 0.4, 0) end)
end
OTWARCIE.karton = function(b, r)
	for i = 1, 2 + min(3, r) do
		Dz.graj("szelest", { tempo = 0.9 + i * 0.12 })
		ruch(0.2, function(u) b.cf = CF(SC + V3(0, abs(sin(u * pi)) * (0.5 + i * 0.35), 0)) * ANG(0, 0, sin(u * pi * 4) * (0.06 + i * 0.03)) end)
		tup(0.2 + i * 0.1)
	end
	Dz.graj("rozdarcie")
	ruch(0.16, function(u) b.k.Tasma.t = CF(0, u * 9, 0) * ANG(u * 6, 0, u * 3) end)
	E.pyl("wybuch", SC + V3(0, 5, 0), { skala = 0.9 })
	ruch(0.22, function(u)
		local s = spr(u)
		b.k.KlapaP.t, b.k.KlapaT.t = ANG(-s * 2.2, 0, 0), ANG(s * 2.2 + pi, 0, 0)
		b.k.KlapaL.t, b.k.KlapaR.t = ANG(0, pi / 2, 0) * ANG(-s * 2.2, 0, 0), ANG(0, -pi / 2, 0) * ANG(-s * 2.2, 0, 0)
	end)
end
-- 2. puszka: spada z nieba, wieczko zwija się jak dywan
WEJSCIE.puszka = function(b)
	Dz.graj("spada")
	ruch(0.42, function(u) b.cf = CF(SC + V3(0, 26 * (1 - u * u), 0)) * ANG(u * 6.28, 0, 0) end)
	Dz.graj("puszka")
	tup(1.1)
	ruch(0.4, function(u) b.cf = CF(SC) * ANG(0, 0, sin(u * pi * 5) * 0.16 * (1 - u)) end)
end
OTWARCIE.puszka = function(b, r)
	ruch(0.35, function(u) b.cf = CF(SC) * ANG(sin(u * 40) * 0.03, 0, sin(u * 36) * 0.03) end)
	Dz.graj("skrzyp")
	ruch(0.75, function(u)
		local w = wygl(u)
		b.k.Wieczko.t = ANG(w * 2.3, 0, 0)
		b.cf = CF(SC) * ANG(0, 0, sin(u * 50) * 0.02)
		if rnd() < 0.3 then E.pyl("woda", SC + V3((rnd() - 0.5) * 6, 4, 2 - w * 5), { ile = 0.3 }) end
	end)
	E.pyl("woda", SC + V3(0, 5, 0), { skala = 2, ile = 3 })
	E.pyl("wybuch", SC + V3(0, 5, 0), { skala = 1.1, kolor = hex("#BFE9FF") })
	Dz.graj("plusk")
end
-- 3. skrzynia zabawek: korba, melodyjka coraz szybciej, wieczko wyskakuje
WEJSCIE.zabawki = function(b)
	for i = 1, 3 do
		ruch(0.24, function(u) b.cf = CF(SC + V3(-12 + (i - 1 + u) * 4, sin(u * pi) * 5, 0)) * ANG(0, 0, -(1 - u) * 1.2 * (4 - i) / 3) end)
		tup(0.5)
		Dz.graj("drewno")
	end
end
OTWARCIE.zabawki = function(b, r)
	local ob = 0
	for i = 1, 7 + min(4, r) do
		Dz.graj("pozytywka", { tempo = 0.85 + i * 0.09, co = 0 })
		ruch(max(0.09, 0.26 - i * 0.022), function(u, dt)
			ob += dt * (5 + i * 2)
			b.k.Korba.t = ANG(ob, 0, 0)
			b.cf = CF(SC) * ANG(0, 0, sin(ob * 2) * 0.012 * i)
		end)
	end
	czekaj(0.35)
	Dz.graj("sprezyna")
	ruch(0.3, function(u) b.k.Wieczko.t = ANG(spr(u) * 2.1, 0, 0); b.cf = CF(SC + V3(0, sin(u * pi) * 1.6, 0)) end)
	E.pyl("gwiazdozbior", SC + V3(0, 6, 0))
	E.pyl("wybuch", SC + V3(0, 6, 0), { skala = 1.3, kolor = hex("#FFB3E2") })
end
-- 4. sejf: spada tak, że trzęsie się wszystko; koło, rygle, drzwi i złote światło
WEJSCIE.sejf = function(b)
	E.znak(SC + V3(0, 0.1, 0), 7, 0.75)
	Dz.graj("spada", { tempo = 0.7 })
	czekaj(0.35)
	ruch(0.38, function(u) b.cf = CF(SC + V3(0, 40 * (1 - u * u), 0)) end)
	Dz.graj("sejf")
	Kam.wstrzasnij(3, 0.6)
	Kam.kop(8)
	E.pyl("fala", SC + V3(0, 0.3, 0), { skala = 2 })
	E.pyl("kurz", SC + V3(0, 0.5, 0), { skala = 2.4, ile = 2 })
	czekaj(0.35)
end
OTWARCIE.sejf = function(b, r)
	kam.cel = SC + V3(0, 4, 0)
	for i = 1, 3 do
		Dz.graj("zebatka", { tempo = 0.8 + i * 0.15 })
		local od = (b.kat or 0)
		local doo = od + (if i % 2 == 0 then -2.6 else 3.4)
		ruch(0.34, function(u) b.kat = od + (doo - od) * wygl(u); b.k.Kolo.t = ANG(0, 0, b.kat) end)
		Dz.graj("klik2")
		tup(0.35)
		czekaj(0.06)
	end
	Dz.graj("skrzyp", { tempo = 0.6 })
	e.sw.Color, e.sw.Brightness = hex("#FFD45C"), 1.8
	ruch(0.8, function(u)
		b.k.Drzwi.t = ANG(0, wygl(u) * 2, 0)
		if rnd() < 0.5 then E.pyl("zloto", SC + V3((rnd() - 0.5) * 5, 2 + rnd() * 4, 4), { ile = 0.8 }) end
	end)
	E.pyl("swiatlo", SC + V3(0, 5, 2), { skala = 1.2 })
	E.rybki(SC + V3(0, 3, 2), 14, function() return nil end)
end
-- 5. pudło z kosmosu: ląduje, unosi się, pęka na pół, a w środku wiruje rdzeń
WEJSCIE.kosmos = function(b)
	Dz.graj("kosmos")
	ruch(0.9, function(u)
		local q = 1 - u
		b.cf = CF(SC + V3(q * 40, q * q * 46 + 1.2, -q * 50)) * ANG(q * 9, q * 7, 0)
		b.k.Pierscien.t = ANG(0.3, u * 9, 0)
		if rnd() < 0.6 then E.pyl("magia", b.cf.Position + V3(0, 4, 0), { skala = 0.7, ile = 0.6 }) end
	end)
	Kam.wstrzasnij(2.4, 0.6)
	E.pyl("fala", SC + V3(0, 0.3, 0), { skala = 2.6, kolor = hex("#B58CFF") })
	E.pyl("wybuch", SC + V3(0, 3, 0), { skala = 1.7, kolor = hex("#B58CFF") })
	Dz.graj("bum", { tempo = 0.6 })
end
OTWARCIE.kosmos = function(b, r)
	local ob = 0
	local t0 = 1.5 + r * 0.12
	Dz.graj("narasta")
	ruch(t0, function(u, dt)
		ob += dt * (2 + u * 26)
		b.cf = CF(SC + V3(0, 1.2 + u * 2.6 + sin(u * 20) * 0.12, 0)) * ANG(0, ob * 0.3, 0)
		b.k.Pierscien.t = ANG(0.3 + sin(ob) * 0.2 * u, ob, 0)
		b.k.Gora.t, b.k.Dol.t = CF(0, u * u * 1.4, 0), CF(0, -u * u * 0.9, 0)
		b.k.Rdzen.t = ANG(ob, ob * 1.3, 0)
		Kam.wstrzasnij(0.15 + u * 0.9, 0.1)
		if rnd() < 0.25 + u * 0.5 then
			local a, q = rnd() * 6.28, 9 + rnd() * 6
			local p = SC + V3(cos(a) * q, 1 + rnd() * 9, sin(a) * q)
			E.pyl("ssanie", p, { kier = SC + V3(0, 5, 0) - p, skala = 0.8, ile = 0.3, kolor = hex("#D9B8FF") })
		end
	end)
	Dz.graj("bum", { tempo = 0.5 })
	ruch(0.25, function(u) b.k.Gora.t, b.k.Dol.t = CF(0, 1.4 + u * 26, 0) * ANG(u * 3, 0, u * 2), CF(0, -0.9 - u * 14, 0); b.k.Rdzen.t = CF(0, 0, 0) * ANG(u * 9, 0, 0) end)
	E.pyl("gwiazdozbior", SC + V3(0, 6, 0), { ile = 1.4, kolor = hex("#E9C9FF") })
end

-- 6. kula do kąpieli: wpada do wanienki, woda zmienia kolory, rośnie piana, a z niej wielka bańka
local MUSUJE = { "#FF8AD0", "#FFE46B", "#7BE07A", "#5CC8FF", "#C77BFF" }
-- wanienka jest szeroka, więc stoi pomniejszona; WODA to wysokość lustra wody, KULA to środek kuli nad jej stopą
local WANNA, WODA, KULA = 0.86, 4.3 * 0.86, 4.1 * 0.8
local function toczKule(poz: Vector3, obrot: CFrame): CFrame return CF(poz) * obrot * CF(0, -KULA, 0) end
WEJSCIE.bomba = function(b)
	b.w.cz.Podstawka.p.Transparency = 1 -- złota stopka zostaje w sklepie
	b.cf = CF(SC + V3(-60, 0, 0))
	b.wan = dodaj(b, "wanienka", CF(SC + V3(0, 30, 0)), WANNA)
	Dz.graj("spada", { tempo = 1.2 })
	ruch(0.3, function(u) b.wan.cf = CF(SC + V3(0, 30 * (1 - u * u), 0)) end)
	Dz.graj("puszka", { tempo = 0.7 })
	tup(0.9)
	E.pyl("woda", SC + V3(0, WODA, 0), { skala = 1.4 })
	ruch(0.22, function(u) b.wan.cf = CF(SC) * ANG(0, 0, sin(u * pi * 3) * 0.1 * (1 - u)) end)
	-- kula wskakuje z boku w dwóch odbiciach i chwilę waha się nad wodą
	ruch(0.66, function(u)
		local x = -15 * (1 - u)
		b.cf = toczKule(SC + V3(x, 2.6 + 5.6 * wygl(u) + abs(sin(u * pi * 2.5)) * (1 - u) * 6, 0), ANG(0, 0, (1 - u) * 6))
	end)
	Dz.graj("boing", { tempo = 1.2 })
	b.krok = function(t) b.cf = toczKule(SC + V3(0, 8.2 + sin(t * 5) * 0.35, 0), ANG(0, sin(t * 2) * 0.5, sin(t * 4) * 0.12)) end
end
OTWARCIE.bomba = function(b, r, kol)
	b.krok = nil
	Dz.graj("plusk", { tempo = 1.1 })
	ruch(0.24, function(u) b.cf = toczKule(SC + V3(0, 8.2 + sin(u * pi) * 1.6 - u * u * (8.2 - WODA - 0.6), 0), ANG(u * 2, 0, 0)) end)
	E.pyl("woda", SC + V3(0, WODA + 1, 0), { skala = 2.4, ile = 3 })
	Kam.wstrzasnij(1.2, 0.3)
	-- musowanie: kula się rozpuszcza, woda zmienia kolory, piana wylewa się z wanienki
	local wo = b.wan.w.cz.Woda
	if wo then
		local sa = wo.p:FindFirstChildOfClass("SurfaceAppearance")
		if sa then sa:Destroy() end
	end
	local pi1 = dodaj(b, "piana", CF(SC + V3(0, WODA - 0.7, 0)), 1)
	pi1.f = 0.03
	local piana = {}
	for i = 1, 14 do
		local a = i / 14 * 6.28 + (i % 3) * 0.2
		piana[i] = { d = kula(b, 0.05, if i % 2 == 0 then hex(MUSUJE[i // 2 % 5 + 1]):Lerp(Color3.new(1, 1, 1), 0.4) else Color3.new(1, 1, 1), 0, SC), a = a, r = 0.75 + (i * 7 % 5) * 0.2, op = 0.25 + (i * 5 % 14) / 14 * 0.4 }
	end
	Dz.graj("narasta", { tempo = 1.1 })
	local n = 0
	ruch(1.25 + r * 0.07, function(u, dt)
		b.wan.cf = CF(SC) * ANG(sin(u * 60) * 0.02 * (1 + u * 2), 0, sin(u * 53) * 0.03 * (1 + u * 2))
		b.cf = toczKule(SC + V3(0, WODA + 0.6 + sin(u * 30) * 0.3, 0), ANG(u * 9, u * 7, 0))
		b.zgas = u
		if wo then wo.p.Color = Color3.fromHSV(u * 2.2 % 1, 0.45, 1) end
		pi1.f = 0.03 + 0.99 * spr(clamp(u / 0.85, 0, 1)) + sin(u * 40) * 0.015
		pi1.cf = CF(SC + V3(0, WODA - 0.7, 0)) * ANG(0, u * 1.2, 0)
		-- kolorowe kłęby przelewają się przez brzeg
		for _, q in piana do
			local v = clamp((u - q.op) / 0.35, 0, 1)
			local rr = max(0.05, q.r * spr(v))
			local o = 4.4 + v * 1.7
			q.d.p.Size = V3(rr, rr, rr) * 2
			q.d.p.CFrame = CF(SC + V3(cos(q.a) * o, WODA + 0.5 + sin(v * pi * 0.75) * 1.1 - v * 0.6 + sin(u * 9 + q.a * 3) * 0.1, sin(q.a) * o))
		end
		if rnd() < dt * 26 then
			n = n % #MUSUJE + 1
			E.pyl("mydlo", SC + V3((rnd() - 0.5) * 8, WODA + 2 + u * 3, 1 + rnd() * 3), { skala = 0.8, ile = 0.6, kolor = hex(MUSUJE[n]) })
			E.pyl("banki", SC + V3((rnd() - 0.5) * 9, WODA + 2, 1 + rnd() * 3), { skala = 1.4 })
			Dz.graj("pop", { tempo = 0.8 + u, glosnosc = 0.5, co = 0.05 })
		end
		Kam.wstrzasnij(0.1 + u * 0.5, 0.1)
	end)
	-- bańka w kolorze rzadkości wychodzi z piany, drży i pęka
	local ba = kula(b, 0.5, kol or hex("#BFF1FF"), 0.35, SC + V3(0, 5, 0))
	ba.p.Material, ba.p.Reflectance = Enum.Material.Glass, 0.18
	Dz.graj("wdech", { tempo = 1.2 })
	ruch(0.75, function(u)
		local rr = 0.6 + 4.2 * wygl(u)
		local s = sin(u * 26) * 0.09
		ba.p.Size = V3(rr * (1 + s), rr * (1 - s), rr * (1 + s)) * 2
		ba.p.CFrame = CF(SC + V3(0, 6 + u * 2.4, 1.5))
	end)
	czekaj(0.16)
	Dz.graj("pop", { tempo = 0.45, glosnosc = 2, co = 0 })
	E.pyl("mydlo", SC + V3(0, 8, 1), { skala = 3.4, ile = 2 })
	E.pyl("banki", SC + V3(0, 6, 1), { skala = 2, ile = 4 })
end
-- 7. nocna lodówka: chrapie w czapce, budzi się, a gdy drzwi puszczą, wylewa się światło i zimna mgła
WEJSCIE.lodowka = function(b)
	e.pro.ImageTransparency, e.blask.ImageTransparency = 0.92, 0.8
	e.sw.Color, e.sw.Brightness = hex("#8FB4FF"), 0.35
	Dz.graj("sejf", { tempo = 1.2, glosnosc = 0.8 })
	ruch(0.4, function(u) b.cf = CF(SC + V3(0, 34 * (1 - u * u), 0)) end)
	tup(1.6)
	E.pyl("fala", SC + V3(0, 0.3, 0), { skala = 1.6, kolor = hex("#8FB4FF") })
	-- sen: boki chodzą jak przy oddechu, czapka opada przy każdym chrapnięciu
	local z = 0
	b.krok = function(t, dt)
		local od = sin(t * 3.4)
		b.cf = CF(SC + V3(0, max(0, od) * 0.12, 0)) * ANG(0, 0, 0.05 + od * 0.035)
		b.k.Czapka.t = ANG(0, 0, od * 0.16)
		z -= dt
		if z <= 0 then z = 0.55; E.napis(SC + V3(4 + rnd() * 2, 9 + rnd(), 3), "Z", { kolor = hex("#BFD8FF"), wielkosc = 46 + rnd() * 26, czas = 1.2, wznos = 7 }) end
	end
	Dz.graj("ryk", { tempo = 0.55, glosnosc = 0.45 })
	czekaj(0.75)
end
OTWARCIE.lodowka = function(b, r, kol)
	b.krok = nil
	-- „kto tam?”: raz, dwa, trzy razy uchyla drzwi i zatrzaskuje
	Dz.graj("wdech")
	ruch(0.24, function(u) b.cf = CF(SC + V3(0, sin(u * pi) * 1.4, 0)); b.k.Czapka.t = CF(0, sin(u * pi) * 1.6, 0) end)
	E.napis(SC + V3(0, 14, 3), "?!", { kolor = hex("#FFE46B"), wielkosc = 80, czas = 0.8 })
	local sn = kula(b, 0.6, hex("#FFF6D6"), 0.25, SC + V3(0, 5.5, 1))
	sn.p.Material = Enum.Material.Neon
	for i = 1, 2 + min(2, r // 4) do
		Dz.graj("skrzyp", { tempo = 0.75 + i * 0.12 })
		ruch(0.34, function(u)
			local q = sin(u * pi)
			b.k.Drzwi.t = ANG(0, q * (0.22 + i * 0.12), 0)
			b.cf = CF(SC) * ANG(0, 0, sin(u * 40) * 0.02 * i)
			e.sw.Color, e.sw.Brightness = hex("#FFF1C4"), 0.35 + q * (0.8 + i * 0.5)
			sn.p.Size = V3(1, 3, 1) * (0.2 + q * 1.4)
			if rnd() < 0.4 then E.pyl("para", SC + V3(-3 + rnd() * 2, 1.5, 4), { skala = 0.35, ile = 0.2, kolor = hex("#DDF3FF") }) end
		end)
		Dz.graj("drewno", { tempo = 0.7 })
		tup(0.4 + i * 0.2)
	end
	-- napina się, wszystko się trzęsie, mróz ciągnie do środka
	Dz.graj("narasta")
	ruch(0.8 + r * 0.05, function(u, dt)
		local s = 0.03 + u * 0.07
		b.cf = CF(SC + V3(sin(u * 90) * u * 0.25, 0, 0)) * ANG(sin(u * 71) * s, 0, sin(u * 83) * s)
		b.k.Drzwiczki.t = ANG(0, abs(sin(u * 44)) * 0.5 * u, 0)
		b.k.Drzwi.t = ANG(0, abs(sin(u * 37)) * 0.16 * u, 0)
		b.k.Czapka.t = CF(0, abs(sin(u * 50)) * u, 0)
		e.sw.Brightness = 0.5 + u * 2
		Kam.wstrzasnij(0.2 + u * 1.1, 0.1)
		if rnd() < dt * 24 then E.pyl("para", SC + V3((rnd() - 0.5) * 9, 1, 4), { skala = 0.4, ile = 0.2, kolor = hex("#DDF3FF") }) end
	end)
	sn.p.Transparency = 1
	-- drzwi puszczają, czapka leci w kosmos, chór
	Dz.graj("bum", { tempo = 0.7 })
	Dz.graj("aniol", { glosnosc = 0.8 })
	H.blysk(hex("#FFF6D6"), 0.5, 0.9)
	Kam.kop(8)
	E.pyl("swiatlo", SC + V3(0, 6, 3), { skala = 2, kolor = hex("#FFF6D6") })
	for i = 1, 5 do E.pyl("para", SC + V3((i - 3) * 2.4, 1.2, 5), { skala = 0.9, ile = 0.7, kolor = hex("#DDF3FF"), kier = V3(0, 0.15, 1) }) end
	ruch(0.42, function(u)
		local s = spr(u)
		b.k.Drzwi.t, b.k.Drzwiczki.t = ANG(0, s * 2.1, 0), ANG(0, s * 1.7, 0)
		b.k.Czapka.t = CF(u * 7, u * 26, 0) * ANG(0, 0, -u * 9)
		b.cf = CF(SC) * ANG(-sin(u * pi) * 0.12, 0, 0)
	end)
	e.pro.ImageTransparency = 0.62
end

-- 8. doniczka: robi salto, konewka podlewa, kiełek strzela w górę, a na nim puchnie pąk w kolorze rzadkości
local SKOK_P = {} -- co robi pudło przy każdym skoku tablicy szans: fn(pudło, który skok, ile skoków)
local GLEBA = -3.6 -- tak nisko kiełek jest schowany w ziemi
WEJSCIE.donica = function(b)
	b.wys = GLEBA
	b.k.Kielek.t = CF(0, GLEBA, 0)
	Dz.graj("spada", { tempo = 1.1 })
	ruch(0.44, function(u) b.cf = CF(SC + V3(0, 3.3 + 27 * (1 - u * u), 0)) * ANG(0, 0, (1 - u) * pi * 3) * CF(0, -3.3, 0) end)
	Dz.graj("drewno", { tempo = 0.65 })
	Dz.graj("laduj", { tempo = 0.9 })
	tup(1.2)
	E.pyl("kurz", SC + V3(0, 6.6, 0), { skala = 1.3, kolor = hex("#8A5A3C") })
	-- tańczy na brzegu dna jak moneta, coraz szybciej i coraz niżej
	ruch(0.62, function(u)
		local a, s = u * u * pi * 6, 0.24 * (1 - u)
		b.cf = CF(SC + V3(0, s * 3, 0)) * ANG(cos(a) * s, 0, sin(a) * s)
	end)
end
SKOK_P.donica = function(b, i: number, ile: number)
	-- z każdym skokiem szansy kiełek wychyla się z ziemi
	if not b.wys then return end
	b.wys = GLEBA * (1 - i / ile * 0.55)
	Dz.graj("pop", { tempo = 0.8 + i * 0.12, glosnosc = 0.4, co = 0 })
	E.pyl("kurz", SC + V3(0, 6.6, 0), { ile = 0.5, skala = 0.8, kolor = hex("#8A5A3C") })
	b.krok = function() local c = b.wysT or GLEBA; c += (b.wys - c) * 0.25; b.wysT = c; b.k.Kielek.t = CF(0, c, 0) * ANG(0, 0, sin(teraz * 17) * 0.08) end
end
local PLATKI = 9
OTWARCIE.donica = function(b, r, kol)
	b.krok = nil
	local barwa = kol or hex("#FF9AC4")
	-- konewka przylatuje, przechyla się i leje; po każdym łyku kiełek podskakuje wyżej
	local ko = dodaj(b, "konewka_o", CF(SC + V3(16, 30, 2)), 0.42)
	local gdzie, PRZOD = V3(8, 8.7, 1.8), ANG(0, pi, 0) -- dziobek w lewo, nad doniczkę
	Dz.graj("wiatr", { tempo = 1.5, glosnosc = 0.5 })
	ruch(0.34, function(u) ko.cf = CF(SC + V3(18, 26, 2):Lerp(gdzie, wygl(u))) * ANG(0, 0, 0.5 * wygl(u)) * PRZOD end)
	local od = b.wysT or b.wys or 0
	for i = 1, 3 do
		Dz.graj("woda", { tempo = 0.85 + i * 0.15, co = 0 })
		local a, c = od * (1 - (i - 1) / 3), od * (1 - i / 3)
		ruch(0.36, function(u, dt)
			ko.cf = CF(SC + gdzie + V3(0, sin(u * pi) * 0.5, 0)) * ANG(0, 0, 0.5 + sin(u * pi) * 0.24) * PRZOD
			if rnd() < dt * 34 then E.pyl("deszcz", SC + V3(2.4 + rnd() * 0.9, 9.5, 1.7), { kier = V3(-0.4, -1, 0), ile = 0.8, skala = 1.3 }) end
			local s = spr(u)
			b.k.Kielek.t = CF(0, a + (c - a) * s, 0) * ANG(0, 0, sin(u * 21) * 0.16 * (1 - u))
			b.cf = CF(SC) * ANG(0, 0, sin(u * 26) * 0.03 * i * (1 - u))
			b.f = 1 + 0.05 * sin(u * pi)
		end)
		Dz.graj("boing", { tempo = 0.95 + i * 0.2, co = 0 })
		E.pyl("woda", SC + V3(0, 7, 0), { skala = 1.1 })
		E.pyl("leczenie", SC + V3(0, 9, 0), { ile = 0.8 })
		Kam.wstrzasnij(0.15 + i * 0.12, 0.12)
	end
	b.f = nil
	for _, c in b.w.cz do c.p.Size = c.size end
	ruch(0.2, function(u) ko.cf = CF(SC + gdzie + V3(u * u * 18, u * 14, 0)) * ANG(0, 0, 0.5 - u) * PRZOD end)
	-- pąk: środek świeci, a płatki dopiero trzymają go w środku
	local czub = V3(0, 9.3, 0.2)
	local ser = kula(b, 0.1, barwa:Lerp(Color3.new(1, 1, 1), 0.55), 0, SC + czub)
	ser.p.Material = Enum.Material.Neon
	local pl = {}
	for i = 1, PLATKI do
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.Material = true, false, false, false, false, Enum.Material.SmoothPlastic
		p.Color = if i % 3 == 0 then barwa:Lerp(Color3.new(1, 1, 1), 0.35) elseif i % 3 == 1 then barwa else barwa:Lerp(Color3.new(1, 1, 1), 0.16)
		n("SpecialMesh", { MeshType = Enum.MeshType.Sphere }, p)
		p.Parent = scena
		table.insert(b.dod, { p = p })
		pl[i] = p
	end
	-- s = wielkość pąka, o = na ile się otworzył (0 zamknięty, 1 płasko)
	local function paczek(s: number, o: number, bok: number)
		for i, p in pl do
			local a = i / PLATKI * pi * 2
			p.Size = V3(2.5, 4.9, 0.9) * s
			p.CFrame = CF(SC + czub) * ANG(0, 0, bok) * ANG(0, a, 0) * CF(0, 0, -(0.75 + o * 0.7) * s) * ANG(0.16 - o * 1.75 - (i % 2) * 0.12 * o, 0, 0) * CF(0, 2.15 * s, 0)
		end
		local q = (1.25 + o * 0.7) * s
		ser.p.Size, ser.p.CFrame = V3(q, q, q) * 2, CF(SC + czub + V3(0, 1.5 * s, 0))
	end
	Dz.graj("narasta", { tempo = 1.15 })
	e.sw.Color = barwa
	ruch(0.8 + r * 0.07, function(u, dt)
		local s = 0.1 + 0.95 * spr(clamp(u / 0.9, 0, 1)) + abs(sin(u * 17)) * 0.05
		paczek(s, 0, sin(u * 24) * 0.13 * (0.4 + u))
		b.k.Kielek.t = ANG(0, 0, sin(u * 24) * 0.1 * (0.4 + u))
		b.cf = CF(SC) * ANG(sin(u * 63) * 0.02 * (1 + u * 2), 0, sin(u * 51) * 0.025 * (1 + u * 2))
		e.sw.Brightness = 0.7 + u * 1.6
		kam.cel = SC + V3(0, 6.9 + 2.6 * wygl(min(1, u * 1.6)), 0) -- pąk nie chowa się pod tablicą
		Kam.wstrzasnij(0.1 + u * 0.7, 0.1)
		if rnd() < dt * 20 then E.pyl("pylek", SC + czub + V3((rnd() - 0.5) * 7, rnd() * 4, 1), { kolor = barwa, ile = 2, skala = 1.6 }) end
	end)
	-- mgnienie ciszy i kwiat
	Dz.graj("wdech", { tempo = 1.3, co = 0 })
	ruch(0.18, function(u) paczek(1.05 - 0.22 * wygl(u), 0, 0) end)
	Dz.graj("sprezyna", { co = 0 })
	Dz.graj("bum", { tempo = 0.85 })
	Kam.kop(7)
	E.pyl("platki", SC + czub, { ile = 9, kolor = barwa, skala = 1.5 })
	E.pyl("gwiazdozbior", SC + czub + V3(0, 2, 0), { kolor = barwa, ile = 1.2 })
	E.pyl("swiatlo", SC + czub + V3(0, 1, 1), { skala = 1.6, kolor = barwa:Lerp(Color3.new(1, 1, 1), 0.5) })
	ruch(0.42, function(u) local s = spr(u); paczek(1.1 + 0.25 * s, s, 0); b.k.Kielek.t = CF(0, -0.7 * sin(u * pi), 0) end)
end
-- 9. transporterek: coś w środku skacze, patrzy, drapie, a potem kratka puszcza
local function oko(b, x: number, y: number, z: number, m: number)
	b.k.Oczy.t = CF(x, y, z)
	local c = b.w.cz.Oczy
	if c then
		c.size0 = c.size0 or c.size
		c.size = V3(c.size0.X, max(0.06, c.size0.Y * m), c.size0.Z)
		c.p.Size = c.size
	end
end
local function mruga(t: number): number return if t % 2.1 < 0.13 or (t % 6.3 > 0.26 and t % 6.3 < 0.38) then 0.08 else 1 end
WEJSCIE.transporterek = function(b)
	e.pro.ImageTransparency, e.blask.ImageTransparency = 0.9, 0.7
	e.sw.Color, e.sw.Brightness = hex("#B6FF8F"), 0.45
	for i = 1, 3 do
		ruch(0.24, function(u)
			local v = (i - 1 + u) / 3
			b.cf = CF(SC + V3(15 * (1 - v), sin(u * pi) * 3.4, 0)) * ANG(0, -0.7 * (1 - v), sin(u * pi) * 0.3 * (if i % 2 == 0 then -1 else 1))
			oko(b, sin(u * 9) * 0.7, sin(u * pi) * 0.9, 0, 1)
		end)
		Dz.graj("drewno", { tempo = 0.6 + i * 0.1, co = 0 })
		tup(0.6)
	end
	b.cf = CF(SC)
	-- rozgląda się: lewo, prawo, prosto na ciebie
	local t0 = teraz
	b.krok = function(t)
		local q = t - t0
		local x = if q < 0.35 then -1 elseif q < 0.7 then 1 else sin(t * 1.4) * 0.35
		b.okoX = (b.okoX or 0) + (x - (b.okoX or 0)) * 0.3
		oko(b, b.okoX, sin(t * 2.2) * 0.12, b.okoZ or 0, mruga(t))
		if b.zryw then b.zryw *= 0.86; b.k.Kratka.t = ANG(0, -abs(sin(t * 38)) * b.zryw, 0) end
	end
	Dz.graj("ryk", { tempo = 1.9, glosnosc = 0.35 })
	czekaj(0.8)
end
SKOK_P.transporterek = function(b, i: number)
	-- przy każdym skoku szansy ktoś z drugiej strony szarpie kratką i podchodzi bliżej
	b.zryw = 0.1 + min(0.3, i * 0.04)
	b.okoZ = -min(1.4, i * 0.2)
	Dz.graj("klik2", { tempo = 0.7 + i * 0.07, glosnosc = 0.7, co = 0 })
end
OTWARCIE.transporterek = function(b, r, kol)
	b.krok = nil
	local barwa = kol or hex("#9CFF6B")
	-- patrzy ci w oczy i mruga raz, powoli
	Dz.graj("cisza", { glosnosc = 0.6 })
	ruch(0.26, function(u) oko(b, (b.okoX or 0) * (1 - u), 0, -1.4, 1) end)
	ruch(0.3, function(u) oko(b, 0, 0, -1.4, max(0.06, abs(cos(u * pi)))) end)
	-- pazury od środka
	for i = 1, 3 + min(2, r // 3) do
		Dz.graj("lapa", { tempo = 0.8 + i * 0.12, co = 0 })
		Dz.graj("skrzyp", { tempo = 1.1 + i * 0.1, glosnosc = 0.6, co = 0 })
		local st = if i % 2 == 0 then 1 else -1
		E.pyl("pazur", SC + V3(st * 1.4 + (rnd() - 0.5) * 2, 3.4 + rnd() * 1.6, 4.9), { skala = 1.3, kolor = barwa:Lerp(Color3.new(1, 1, 1), 0.4) })
		E.pyl("trafienie", SC + V3(st * 1.6, 3.6 + rnd() * 1.4, 4.4), { skala = 0.8, kolor = barwa })
		ruch(0.2, function(u)
			local q = sin(u * pi)
			b.k.Kratka.t = ANG(0, -q * (0.18 + i * 0.09), 0)
			oko(b, st * 0.9 * q, 0.5 * q, -1.2, 1)
			b.cf = CF(SC + V3(0, q * (0.4 + i * 0.12), q * 0.5)) * ANG(-q * 0.1, 0, st * q * 0.1)
			e.sw.Color, e.sw.Brightness = barwa, 0.5 + q * (0.6 + i * 0.4)
		end)
		tup(0.4 + i * 0.15)
	end
	-- cała skrzynka chodzi, spod kratki wali kolorowa mgła
	Dz.graj("narasta", { tempo = 1.05 })
	ruch(0.75 + r * 0.06, function(u, dt)
		local s = 0.03 + u * 0.08
		b.cf = CF(SC + V3(sin(u * 88) * u * 0.3, abs(sin(u * 33)) * u * 0.8, 0)) * ANG(sin(u * 71) * s, 0, sin(u * 83) * s)
		b.k.Kratka.t = ANG(0, -abs(sin(u * 47)) * 0.3 * u, 0)
		oko(b, sin(u * 40) * 0.8 * u, sin(u * 31) * 0.6 * u, -1.4, 1 + u * 0.3)
		e.sw.Brightness = 0.6 + u * 2
		Kam.wstrzasnij(0.2 + u * 1.1, 0.1)
		if rnd() < dt * 22 then E.pyl("para", SC + V3((rnd() - 0.5) * 6, 1, 5), { skala = 0.4, ile = 0.25, kolor = barwa:Lerp(Color3.new(1, 1, 1), 0.45) }) end
	end)
	-- kratka puszcza i wali o bok skrzynki
	Dz.graj("sejf", { tempo = 1.3 })
	Dz.graj("bum", { tempo = 0.8 })
	H.blysk(barwa, 0.2, 0.35)
	Kam.kop(8)
	for i = 1, 4 do E.pyl("para", SC + V3((i - 2.5) * 4.4, 0.4, 5), { skala = 0.5, ile = 0.35, kolor = barwa:Lerp(Color3.new(1, 1, 1), 0.4), kier = V3((i - 2.5) * 0.6, 0.1, 0.6) }) end
	E.pyl("trafienie", SC + V3(2.6, 4, 5), { skala = 1.6, kolor = barwa })
	ruch(0.42, function(u)
		b.k.Kratka.t = ANG(0, -min(3, spr(u) * 2.7), 0)
		oko(b, 0, 0.2, -1.4 - 0.6 * u, 1.3)
		b.cf = CF(SC) * ANG(sin(u * pi) * 0.16, 0, 0)
	end)
	e.pro.ImageTransparency = 0.62
end

------------------------------------------------------------------ inne wejścia i otwarcia
-- losowane na zmianę ze stałymi, żeby to samo pudło nie grało w kółko tej samej scenki
local INNE_W, INNE_O = {}, {}
-- spada z góry, odbija się i robi salto
function INNE_W.zrzut(b)
	Dz.graj("spada", { tempo = 1.3 })
	ruch(0.32, function(u) b.cf = CF(SC + V3(0, 27 * (1 - u * u), 0)) * ANG(0, u * 3, 0.3 * (1 - u)) end)
	Dz.graj("laduj", { tempo = 0.9 })
	tup(1)
	ruch(0.44, function(u) b.cf = CF(SC + V3(0, 3 + sin(u * pi) * 6.5, 0)) * ANG(0, 3 * (1 - u), wygl(u) * pi * 2) * CF(0, -3, 0) end)
	Dz.graj("drewno")
	tup(0.6)
	ruch(0.18, function(u) b.cf = CF(SC + V3(0, sin(u * pi) * 1.1, 0)) end)
end
-- wjeżdża z lewej jak po lodzie, hamuje i o mało się nie przewraca
function INNE_W.slizg(b)
	Dz.graj("wiatr", { tempo = 1.2 })
	ruch(0.55, function(u, dt)
		b.cf = CF(SC + V3(-21 * (1 - u) ^ 2, 0, 0)) * ANG(0, (1 - u) ^ 2 * -7, 0)
		if rnd() < dt * 22 then E.pyl("kurz", b.cf.Position + V3(-2, 0.4, 1), { ile = 0.35 }) end
	end)
	Dz.graj("skrzyp", { tempo = 1.2 })
	ruch(0.62, function(u)
		local a = sin(min(1, u * 1.35) * pi) * 0.62 * (if u > 0.74 then 0 else 1)
		b.cf = CF(SC + V3(3.2, 0, 0)) * ANG(0, 0, -a) * CF(-3.2, 0, 0)
	end)
	b.cf = CF(SC)
	tup(0.8)
	Dz.graj("drewno")
end
-- kręci się jak bączek i unosi, aż się rozleci
function INNE_O.wir(b, r)
	Dz.graj("narasta", { tempo = 1.25 })
	local a = 0
	ruch(0.95 + min(5, r) * 0.06, function(u, dt)
		a += dt * (3 + u * u * 36)
		b.cf = CF(SC + V3(0, u * u * 3.6, 0)) * ANG(sin(u * 22) * 0.1 * u, a, 0)
		if rnd() < dt * 22 then E.pyl("kurz", SC + V3(cos(a) * 4.5, 0.5, sin(a) * 4.5), { ile = 0.4 }) end
		Kam.wstrzasnij(0.1 + u * 0.6, 0.1)
	end)
end
-- puchnie na trzy wdechy, aż nie wytrzyma
function INNE_O.balon(b)
	for i = 1, 3 do
		Dz.graj("wdech", { tempo = 0.85 + i * 0.17, co = 0 })
		ruch(0.26, function(u) b.f = 1 + (i - 1) * 0.14 + 0.14 * spr(u) end)
		Kam.wstrzasnij(0.2 + i * 0.15, 0.12)
		czekaj(0.07)
	end
	Dz.graj("skrzyp", { tempo = 1.7, co = 0 })
	ruch(0.34, function(u)
		b.f = 1.42 + sin(u * 62) * 0.06
		b.cf = CF(SC + V3(sin(u * 80) * 0.2, 0, 0)) * ANG(0, 0, sin(u * 71) * 0.06)
	end)
end
local INNE = { karton = { { "zrzut", "slizg" }, { "wir", "balon" } }, puszka = { { "zrzut", "slizg" }, { "balon", "wir" } }, zabawki = { { "slizg" }, { "balon" } }, sejf = { {}, { "wir" } }, kosmos = { {}, { "balon" } }, donica = { { "slizg" }, {} }, transporterek = { { "zrzut" }, {} } }
local ostatnieW, ostatnieO = {}, {}
-- stałe pokazy pudła i te losowane; nigdy dwa razy z rzędu to samo
local function pokaz(id: string, ktory: number, staly, inne, ostatnie)
	local l = INNE[id] and INNE[id][ktory] or {}
	local nr = rnd(0, #l)
	if nr == ostatnie[id] then nr = (nr + 1) % (#l + 1) end
	ostatnie[id] = nr
	return if nr == 0 then staly[id] else inne[l[nr]]
end
local staleSceny = false -- pierwsze pudło w życiu zawsze dostaje swoją główną scenę

------------------------------------------------------------------ tablica szans
local STOPNIE = { 2, 4, 9, 25, 60, 150, 500, 2500, 10000, 100000, 1000000 }
local PROGI, BARWY = { 5, 20, 60, 400, 5000, 80000 }, { "#FFFFFF", "#7BE07A", "#4FB4FF", "#C77BFF", "#FFC23D", "#FF5FA8", "#FF9A2E" }
-- barwa szansy; z podaną rzadkością nigdy nie jest słabsza niż barwa tej rzadkości (tablica i napis pod kotem mówią to samo)
local function kolorSzansy(x: number, rz: string?): Color3
	local s = 7
	for i, g in PROGI do if x < g then s = i; break end end
	return hex(BARWY[max(s, if rz then D.rzadkosci[rz].stopien else 1)])
end
-- pudło podskakuje przy każdym skoku tablicy, coraz mocniej
local function podskok(sila: number) if box then box.hopT, box.hopS = teraz, sila end end
-- wielkość przedstawienia 1..7: decyduje szansa, a pierwszy taki kot w kolekcji dostaje scenę swojej rzadkości
local function wielkosc(x): number
	local s = 7
	for i, g in PROGI do if x.szansa < g then s = i; break end end
	local r = D.rzadkosci[D.koty[x.kot].rzadkosc].stopien
	s = max(s, if x.nowy then r else min(r, 3))
	return if x.war == 2 then max(s, 4) elseif x.war == 3 then max(s, 5) else s
end
local function barwaKota(x): Color3
	if x.war == 2 then return hex("#FFC23D") elseif x.war == 3 then return hex("#FF7FC8") end
	local r = D.koty[x.kot].rzadkosc
	if r == "common" and e.tlA then return e.tlA:Lerp(Color3.new(1, 1, 1), 0.2) end -- zwykły kot zostaje w barwach swojego pudła, szarość gasiła scenę
	return if r == "secret" then hex("#FF9A2E") else hex(D.rzadkosci[r].kolor)
end
-- krok: funkcja wołana przy każdym skoku tablicy (numer, ile wszystkich, kolor); wlk = wielkość przedstawienia
-- napisy: zamiast szansy (kot dnia jest kupiony, a nie wylosowany)
local function tablica(x: number, rz: string, krok: ((number, number, Color3) -> ())?, wlk: number?, napisy: { string }?)
	e.znak.Position = UDim2.fromScale(0.5, ZN_Y)
	e.znak.Visible = true
	local lista = {}
	for _, s in STOPNIE do if s < x * 0.8 then table.insert(lista, s) end end
	table.insert(lista, x)
	if napisy then lista = { 40, 400, 4000 } end
	local ile = #lista
	-- przy rzadkich tablica czasem staje, jakby to był koniec, a po chwili skacze dalej
	local w = wlk or 1
	local udaje = if w >= 5 and ile >= 6 and (w >= 6 or rnd() < 0.6) then rnd(4, ile - 2) else 0
	e.halo.ImageTransparency, e.haloS.Scale = 1, 0.3
	for i, s in lista do
		local ost = i == ile
		local txt = if napisy then napisy[i] else U.szansa(s)
		local roz = if #txt <= 7 then 98 elseif #txt <= 9 then 90 elseif #txt <= 11 then 76 else 62
		e.szansa.Text, e.szansa.TextSize = txt, roz
		e.szansa.Position = UDim2.fromOffset(0, floor(roz * 0.13)) -- litery tego pisma siedzą wysoko w wierszu
		local k = kolorSzansy(s, if ost then rz else nil)
		e.szansa.TextColor3 = k
		e.tab.UIStroke.Color = k
		-- tablica ma szerokość napisu i rośnie najwyżej o jedną piątą: nie wchodzi pod przyciski Robloksa ani za górny brzeg
		e.znak.Size = UDim2.fromOffset(floor(#txt * roz * 0.4) + 84, 108)
		e.znakS.Scale = 1.12 + min(i, 6) * 0.04
		U.ruch(e.znakS, 0.18, { Scale = 1 + min(i, 6) * 0.03 }, Enum.EasingStyle.Back)
		e.znak.Rotation = (rnd() - 0.5) * (4 + i * 2)
		U.ruch(e.znak, 0.2, { Rotation = 0 })
		Dz.graj("skok", { tempo = 0.75 + i * 0.13, co = 0, glosnosc = 0.8 })
		Kam.wstrzasnij(0.1 + i * 0.12, 0.14)
		e.sw.Color, e.sw.Brightness = k, 0.7 + i * 0.1
		-- cała scena rośnie razem z szansą: łuna za pudłem, tło, promienie, iskry, a od piątego skoku także brzegi ekranu
		podskok(0.3 + i * 0.13)
		e.halo.ImageColor3 = k
		U.ruch(e.halo, 0.12, { ImageTransparency = max(0.18, 0.86 - i * 0.075) })
		e.haloS.Scale = 0.3 + i * 0.075
		U.ruch(e.haloS, 0.24, { Scale = 0.26 + i * 0.055 }, Enum.EasingStyle.Back)
		if i >= 3 and e.tlA then
			local m = min(0.62, (i - 2) * 0.11)
			e.tloG.Color = ColorSequence.new(e.tlA:Lerp(k, m), e.tlB:Lerp(U.ciemniej(k, 0.55), m))
			e.pro.ImageTransparency = max(0.3, 0.62 - i * 0.04)
		end
		if i >= 2 then
			E.pyl("trafienie", SC + V3((rnd() - 0.5) * 7, 3 + rnd() * 4, 4), { skala = 0.5 + i * 0.07, kolor = k })
			if i % 2 == 0 or ost then E.pyl("fala", SC + V3(0, 0.6, 0), { skala = 0.6 + i * 0.1, kolor = k }) end
		end
		if i >= 5 then B.ramka(k, min(0.85, (i - 4) * 0.17), 2) end
		if box then box.drz = max(0, (i - 3) * 0.13) end
		if ost and w >= 3 then B.pierscien(k, { y = ZN_Y, do_ = 900, gr = 18, czas = 0.4 }) end
		if krok then krok(i, ile, k) end
		if i == udaje then
			-- „to już?” pudło opada, światło gaśnie, a potem wszystko rusza od nowa
			if box then box.drz = 0 end
			B.ramka(nil, 0)
			U.ruch(e.halo, 0.4, { ImageTransparency = 0.92 })
			Dz.graj("okno", { tempo = 0.6, co = 0 })
			czekaj(0.62)
			e.x5.TextColor3, e.x5.Text = K.bialy, "WAIT..."
			Dz.graj("wdech", { tempo = 0.8, co = 0 })
			if box then box.drz = 1.1 end
			U.ruch(e.halo, 0.5, { ImageTransparency = 0.4 })
			ruch(0.55, function(u) kam.pole = 50 - 5 * u; Kam.wstrzasnij(0.2 + u * 0.7, 0.1) end)
			e.x5.Text = ""
			Kam.kop(5)
			kam.pole = 50
		elseif not ost then
			czekaj(if i < 3 then 0.16 else 0.16 + i * 0.04)
		end
	end
	-- chwila ciszy, zanim pokażemy kota; przy rzadkich bije serce
	if w >= 4 then
		for i = 1, min(3, w - 3) do
			Dz.graj("bum", { tempo = 0.55, glosnosc = 0.55, co = 0 })
			podskok(0.5 + i * 0.12)
			ruch(0.3, function(u) kam.pole = 50 - 1.6 * (i - 1) - 1.6 * wygl(u) end)
		end
	else
		czekaj(0.1 + ile * 0.03)
	end
	return ile
end

------------------------------------------------------------------ kot wyskakuje
-- im rzadszy, tym większy na scenie (wysokość w studach, szerokie koty ogranicza druga lista)
local WYS = { 9, 9.3, 9.8, 10.5, 11.3, 12, 12.8 }
local SZER = { 12, 12.5, 13, 14, 15, 17, 21 }
local kot
-- kot czeka za tłem sceny: jego siatki wczytują się, zanim przyjdzie chwila odsłony
local gotowy
local function przygotuj(x)
	if gotowy then gotowy:zniszcz() end
	local k = Kot.nowy(x.kot, { war = x.war, skala = 2, rodzic = scena, klip = "idle", model = true })
	k.klucz = x.kot .. x.war
	local wys, szer = k:granice()
	local s = D.rzadkosci[D.koty[x.kot].rzadkosc].stopien
	k.docel = min(WYS[s] / wys, SZER[s] / szer)
	k.wys = wys * k.docel
	k:krok(0, CF(SC + V3(0, 6, -124)) * ANG(0, pi, 0))
	gotowy = k
	task.spawn(M.wczytaj, M.nazwyKota("koty", x.kot))
end
local function wezKota(x)
	if not gotowy or gotowy.klucz ~= x.kot .. x.war then przygotuj(x) end
	local k = gotowy
	gotowy = nil
	return k
end
local function schowajNapisy()
	e.znak.Visible, e.nazwa.Text, e.rzad.Text, e.umie.Text, e.now.Visible, e.x5.Text, e.dal.Visible = false, "", "", "", false, "", false
	e.jeszcze.b.Visible = false
	e.now.Text = "NEW!"
	e.halo.ImageTransparency = 1
	e.rzadG.Enabled, e.rzad.MaxVisibleGraphemes, e.x5.TextColor3 = false, -1, hex("#9CF58C")
	for _, c in e.gwr:GetChildren() do if c:IsA("GuiObject") then c:Destroy() end end
end
local RZAD_POZ = UDim2.new(0.5, 0, 1, -112)
-- fajerwerki dookoła, dopóki stoi ten sam kot
local function fajerwerki(ile: number, przerwa: number)
	local ten, pol = kot, O.pol
	task.spawn(function()
		for i = 1, ile do
			if kot ~= ten or O.pol ~= pol or not O.trwa then return end
			local a = rnd() * pi
			local p = SC + V3(cos(a) * (13 + rnd() * 9), 5 + sin(a) * 11, -7 - rnd() * 6)
			local k = Color3.fromHSV(rnd(), 0.55, 1)
			E.pyl("wybuch", p, { skala = 0.7 + rnd() * 0.5, kolor = k })
			E.pyl("gwiazdozbior", p, { skala = 0.6, ile = 0.5, kolor = k })
			Dz.graj("pop", { tempo = 0.6 + rnd() * 0.5, glosnosc = 0.55 })
			task.wait(przerwa * (0.6 + rnd() * 0.8))
		end
	end)
end
local function gwiazdka(i: number, pelna: boolean, roz: number)
	local g = U.ikona(e.gwr, "i_gwiazda", { size = UDim2.fromOffset(roz, roz), z = 5 })
	g.LayoutOrder = i
	g.ImageColor3 = if pelna then Color3.new(1, 1, 1) else hex("#55406A")
	return g
end
local function podskocz(g, od: number)
	g.ImageColor3 = Color3.new(1, 1, 1)
	local s = n("UIScale", { Scale = od }, g)
	U.ruch(s, 0.25, { Scale = 1 }, Enum.EasingStyle.Back)
end
-- dwa takie same koty wbiegają i wpadają na trzeciego: gwiazdka
local function zlacz(x, kol: Color3)
	local kl = {}
	for i = 1, 2 do
		kl[i] = Kot.nowy(x.kot, { war = x.war, skala = kot.s, rodzic = scena, klip = "bieg" })
		kl[i]:skaluj(kot.docel)
	end
	Dz.graj("wdech")
	ruch(0.6, function(u, dt)
		for i, q in kl do
			local st = if i == 1 then -1 else 1
			q:krok(dt, CF(SC + V3(st * 20 * (1 - u * u), abs(sin(u * pi * 4)) * 0.7, 0)) * ANG(0, st * pi / 2, 0))
		end
	end)
	for _, q in kl do q:zniszcz() end
	H.blysk(K.zolty, 0.5, 0.95)
	Kam.wstrzasnij(1.8, 0.45)
	Kam.kop(9)
	E.pyl("wybuch", SC + V3(0, 5, 2), { skala = 1.7, kolor = K.zolty })
	E.pyl("gwiazdozbior", SC + V3(0, 6, 0), { skala = 1.3, kolor = hex("#FFE46B") })
	E.pyl("fala", SC + V3(0, 0.6, 0), { skala = 1.9, kolor = K.zolty })
	Dz.graj("polacz")
	Dz.graj("fanfara2")
	kot.podbicie = teraz
	kot:klip("wiwat", { odNowa = true })
	for _, c in e.gwr:GetChildren() do if c:IsA("GuiObject") then c:Destroy() end end
	for i = 1, x.gw do podskocz(gwiazdka(i, true, 54), 3) end
	e.umie.Text = "STAR UP!  x" .. string.format("%.3g", D.GWIAZDKA ^ x.gw) .. " STRONGER"
	e.umie.TextColor3 = K.zolty
	e.umie.Position = UDim2.new(0.5, 0, 1, -34)
	fajerwerki(5, 0.14)
	czekaj(0.3)
end
-- wielkie słowo na ekranie; przy najrzadszych wbija się litera po literze
local function slowo(txt: string, kol: Color3, y: number, wlk: number, tecza: boolean)
	e.rzad.Text, e.rzad.TextColor3, e.rzadG.Enabled = txt, if tecza then K.bialy else kol, tecza
	e.rzad.Position = UDim2.fromScale(0.5, y)
	local w = min(3.4, 1000 / (26 * #txt)) -- długie słowa mieszczą się na ekranie
	if tecza then
		-- pole napisu ma szerokość ekranu, więc cała tęcza musi się zmieścić na samych literach
		local f = clamp(24 * #txt / max(1, gui.AbsoluteSize.X / U.skala - 60), 0.1, 0.9)
		local l = { ColorSequenceKeypoint.new(0, hex("#FF6B8B")) }
		for i, h in { "#FF6B8B", "#FFC83D", "#6BE585", "#4FC3FF", "#D08CFF" } do table.insert(l, ColorSequenceKeypoint.new(0.5 - f / 2 + f * (i - 1) / 4, hex(h))) end
		table.insert(l, ColorSequenceKeypoint.new(1, hex("#D08CFF")))
		e.rzadG.Color = ColorSequence.new(l)
	end
	if wlk >= 6 then
		e.rzadS.Scale = w
		for i = 1, #txt do
			e.rzad.MaxVisibleGraphemes = i
			e.rzadS.Scale = w * 1.12
			U.ruch(e.rzadS, 0.08, { Scale = w })
			Dz.graj("stempel", { tempo = 0.7 + i * 0.05, co = 0 })
			Kam.wstrzasnij(0.7, 0.08)
			ruch(0.075, function() end)
		end
		e.rzad.MaxVisibleGraphemes = -1
	else
		e.rzadS.Scale = w * 1.8
		U.ruch(e.rzadS, 0.2, { Scale = w }, Enum.EasingStyle.Back)
		Dz.graj("stempel", { tempo = 0.7 })
	end
end
-- odsłona. Wielkość 1–2: pudło pęka i kot wyskakuje; 3: krótkie wstrzymanie oddechu; 4: słowo na cały ekran i kot z nieba;
-- 5–7: ciemność, słup światła, czarna sylwetka i dopiero potem kolor
local function pokazKota(x, b, stop: number)
	local k = D.koty[x.kot]
	local r = D.rzadkosci[k.rzadkosc]
	local wlk, kol = wielkosc(x), barwaKota(x)
	local kolR = if k.rzadkosc == "secret" then hex("#FF9A2E") else hex(r.kolor)
	local wielki, cien, tecza = wlk >= 4, wlk >= 5, x.war == 3
	local haslo = (if x.war > 1 then D.odmiany[x.war].nazwa .. (if r.stopien >= 4 then " " else "!") else "") .. (if x.war == 1 or r.stopien >= 4 then r.nazwa .. "!" else "")
	kam.zbliz = 0
	if cien then chron, pomin, szybko = true, false, false end
	if kot then kot:zniszcz() end
	kot = wezKota(x)
	local wys = kot.wys
	-- fazy: czeka → (cien) → lot → stoi
	local faza, t0, lot, lad = "czeka", teraz, 0.62, false
	local kat = if cien then 0.75 elseif wielki then 0.6 elseif wlk == 3 then 0.35 else 0
	local CIENC = 1.05 + wlk * 0.05
	kolejka.kot = function(dt)
		if not kot or faza == "czeka" then return end
		local t = teraz - t0
		local y, m, ob = 0, 1, pi
		local off = CFrame.identity
		if faza == "cien" then
			-- sylwetka rośnie w słupie światła i coraz wolniej się obraca
			local u = min(1, t / CIENC)
			m = 0.08 + 0.62 * wygl(min(1, u * 1.25))
			y, ob = 0.3 + 1.7 * wygl(u) + sin(teraz * 5) * 0.12, pi + (1 - u) ^ 2 * 6.28 * 2.4
		elseif t < lot then
			local u = t / lot
			if faza == "zgory" then
				y = 30 * (1 - u * u)
			elseif faza == "wyskok" then
				y, m = 2 * (1 - u) + sin(u * pi) * 5, 0.7 + 0.3 * spr(min(1, u * 1.1))
			else
				y, m = sin(u * pi) * 7 + (1 - u) * 3, min(1, u * 2.4)
				ob = pi + (1 - u) * 6.28 * 2
			end
		else
			local q = t - lot
			ob = pi + sin(q * 0.9) * 0.42
			if not lad then
				lad = true
				kot:klip("wiwat")
				E.pyl("kurz", SC + V3(0, 0.4, 0), { skala = if wielki then 2.6 else 1.6 })
				Kam.wstrzasnij(if wielki then 1.4 + wlk * 0.15 else 0.5, if wielki then 0.5 else 0.2)
				Dz.graj("laduj")
				if wielki then
					Dz.graj("bum", { tempo = 0.8, co = 0 })
					Kam.kop(-4)
					E.pyl("fala", SC + V3(0, 0.6, 0), { skala = 2.2, kolor = kol })
					E.pyl("wybuch", SC + V3(0, 1, 0), { skala = 1.6, kolor = kol })
					B.konfetti(min(4, wlk - 2), if x.war == 2 then kol else nil)
				end
			end
			-- lądowanie: przysiad i sprężynka, potem popis
			if q < 0.5 then m = 1 + sin(q * 20) * exp(-q * 9) * -0.16 end
			if not kot.popisany and q > (if x.gw and x.gw > 0 then 2.4 else 0.75) then kot.popisany = true; B.popis(kot, wys) end
			local mp
			off, mp = B.popisKrok(kot, dt)
			m *= mp
		end
		if kot.podbicie then
			local q = teraz - kot.podbicie
			if q < 0.7 then m *= 1 + sin(min(1, q / 0.16) * pi / 2) * exp(-q * 5) * 0.45 end
		end
		kot:skaluj(m * kot.docel)
		kot:krok(dt, CF(SC + V3(0, y, 0)) * off * ANG(0, ob, 0))
		if faza ~= "cien" then
			-- kamera okrąża rzadkiego kota i wraca na przód
			local a = min(1, t / 1.6)
			kam.obr = kat * (1 - a) ^ 3 + sin(t * 0.55) * 0.06
			if x.war == 2 and rnd() < dt * 9 then E.pyl("zloto", SC + V3((rnd() - 0.5) * 7, 1 + rnd() * 8, 2)) end
			if tecza then
				local h = teraz * 0.35 % 1
				e.halo.ImageColor3 = Color3.fromHSV(h, 0.5, 1)
				e.tloG.Color = ColorSequence.new(Color3.fromHSV(h, 0.55, 1), Color3.fromHSV((h + 0.22) % 1, 0.75, 0.7))
			end
		end
	end
	local function start(f: string, czas: number, klip: string)
		faza, t0, lot = f, teraz, czas
		kot:klip(klip, { od = 1 })
	end
	local function tlem()
		e.tlo.BackgroundColor3 = Color3.new(1, 1, 1)
		e.tloG.Color = ColorSequence.new(kol, U.ciemniej(kol, 0.55))
		e.pro.ImageTransparency = max(0.25, 0.62 - wlk * 0.05)
		e.halo.ImageColor3 = if x.war == 2 then hex("#FFE27A") else kol:Lerp(Color3.new(1, 1, 1), 0.35)
		e.halo.ImageTransparency = max(0.1, 0.72 - wlk * 0.09)
		e.haloS.Scale = 0.2
		U.ruch(e.haloS, 0.45, { Scale = 0.72 + wlk * 0.045 }, Enum.EasingStyle.Back)
	end
	local fanf = if wlk >= 6 then "fanfara4" elseif wlk == 5 then "fanfara3" elseif wlk >= 3 then "fanfara2" else "fanfara1"
	kam.cel = SC + V3(0, 4.7, 0)
	U.ruch(e.znakS, 0.16, { Scale = 0 })
	e.x5.Text = ""
	if cien then
		-- 1. wszystko gaśnie
		H.pasy(70, 0.2)
		Dz.graj("cisza")
		B.ramka(nil, 0)
		if b then b.drz, b.krok = 0, nil end
		U.ruch(e.halo, 0.2, { ImageTransparency = 1 })
		local p0 = kam.pole
		ruch(0.4, function(u)
			B.ciemno(u)
			kam.pole = p0 + (45 - p0) * wygl(u)
			e.blask.ImageTransparency = 0.25 + u * 0.75
			e.tlo.BackgroundColor3 = Color3.new(1, 1, 1):Lerp(hex("#24122F"), u)
		end)
		if wlk >= 7 then
			-- sam środek nocy: otwiera się dwoje oczu, rozgląda się i mruga
			e.rogi.Visible = false
			ruch(0.25, function(u) B.noc(u); B.oczy(0, 0) end)
			Dz.graj("miau", { tempo = 0.45, glosnosc = 1.2, co = 0 })
			ruch(0.3, function(u) B.oczy(spr(u), 0) end)
			ruch(0.36, function(u) B.oczy(1, -wygl(min(1, u * 2))) end)
			ruch(0.42, function(u) B.oczy(1, -1 + 2 * wygl(min(1, u * 1.8))) end)
			ruch(0.3, function(u) B.oczy(abs(cos(u * pi)), 1 - wygl(u)) end)
			Dz.graj("narasta", { tempo = 1.3 })
			ruch(0.34, function(u) B.oczy(1, 0, 1 + u * u * 1.7); Kam.wstrzasnij(u, 0.1) end)
			B.oczy(0, 0)
			B.noc(0)
			e.rogi.Visible = true
		end
		-- 2. pudło pęka, bucha słup światła, a w nim rośnie czarny kształt
		if b then B.pekniecie(b, 3) usunP(b); box = nil end
		B.ciemno(0.55)
		H.blysk(kol, 0.35, 0.8)
		B.pierscien(kol, { gr = 40 })
		B.slup(kol, 4.4)
		Kam.wstrzasnij(1.5, 0.35)
		Kam.kop(7)
		E.pyl("wybuch", SC + V3(0, 4, 0), { skala = 1.3, kolor = kol })
		E.pyl("fala", SC + V3(0, 0.6, 0), { skala = 2, kolor = kol })
		Dz.graj("bum", { tempo = 0.6, co = 0 })
		Dz.graj("narasta", { tempo = 0.85, co = 0 })
		e.sw.Color, e.sw.Brightness = kol, 1.2
		e.halo.ImageColor3, e.haloS.Scale, e.halo.ImageTransparency = kol, 0.5, 0.35
		B.cien(kot, kol)
		start("cien", 1, "idle")
		B.ramka(kol, 0.7, 4)
		local ff = 0
		ruch(CIENC, function(u, dt)
			kam.pole = 45 - 8 * wygl(u)
			kam.prz = sin(u * pi * 3) * 0.02 * u
			e.haloS.Scale = 0.5 + u * 0.5
			Kam.wstrzasnij(0.15 + u * 0.8, 0.1)
			ff += dt
			if ff > 0.13 then
				ff = 0
				E.pyl("fala", SC + V3(0, 0.5, 0), { skala = 0.9 + u, kolor = kol:Lerp(Color3.new(1, 1, 1), rnd() * 0.6) })
				E.pyl("gwiazdki", SC + V3((rnd() - 0.5) * 9, 1, 1), { skala = 1.6, ile = 1.5, kolor = if tecza then Color3.fromHSV(rnd(), 0.5, 1) else kol, kier = V3(0, 1, 0) })
			end
		end)
		-- 3. mgnienie bezruchu
		B.slupNa(0.8)
		B.ramka(nil, 0)
		ruch(0.16, function() end)
		-- 4. BUM
		kam.prz = 0
		B.cien(kot, nil)
		B.slupNa(11, true)
		tlem()
		B.bum(kol, wlk)
		Dz.graj(fanf, { co = 0 })
		Dz.graj("miau", { tempo = if (k.skala or 1) > 1.2 then 0.72 else 1 })
		start("wyskok", if wlk >= 6 then 0.75 else 0.62, "skok")
		if wlk >= 6 then B.deszcz(if wlk >= 7 then 7 else 4, kol, tecza or wlk >= 7) end
		task.spawn(slowo, haslo, kol, 0.77, wlk, tecza)
		local p1 = kam.pole
		ruch(0.55, function(u) kam.pole = p1 + (54 - p1) * wygl(u) end)
		chron = false
		ruch(if wlk >= 6 then 0.8 else 0.45, function(u) e.rzad.Rotation = sin(u * 30) * 2.4 * (1 - u) end)
		e.rzad.Rotation = 0
	else
		if wlk >= 3 then
			-- krótki wdech przed wybuchem
			if wielki then H.pasy(70, 0.2); Dz.graj("cisza") end
			Dz.graj("wdech", { tempo = 1.3 })
			B.ramka(nil, 0)
			local p0 = kam.pole
			ruch(if wielki then 0.42 else 0.22, function(u) B.ciemno(u * (if wielki then 0.9 else 0.5)); kam.pole = p0 + (39 - p0) * wygl(u); e.blask.ImageTransparency = 0.25 + u * 0.6 end)
		end
		if b then B.pekniecie(b, wlk) usunP(b); box = nil end
		tlem()
		B.bum(kol, wlk)
		if x.nowy or wlk >= 3 then B.konfetti(if wlk >= 3 then 2 else 1, if x.war == 2 then kol else nil) end
		Dz.graj(fanf, { co = 0 })
		Dz.graj("miau", { tempo = if (k.skala or 1) > 1.2 then 0.72 else 0.95 + rnd() * 0.25 })
		if wielki then
			slowo(haslo, kol, 0.45, wlk, tecza)
			ruch(0.55, function(u) e.rzad.Rotation = sin(u * 34) * 3 * (1 - u); kam.pole = 39 + 8 * wygl(u) end)
			e.rzad.Rotation = 0
		end
		start(if wielki then "zgory" else "skok", if wielki then 0.42 else 0.62, if wielki then "spadanie" else "skok")
		local p0 = kam.pole
		ruch(0.4, function(u) kam.pole = p0 + (54 - p0) * wygl(u) end)
	end
	if wielki then
		U.ruch(e.rzad, 0.24, { Position = RZAD_POZ })
		U.ruch(e.rzadS, 0.24, { Scale = 1 })
		czekaj(0.1)
	end
	if wlk >= 3 then H.pasy(0, 0.4) end
	-- tablica z szansą wraca mała, nad głową kota
	e.znak.Position = UDim2.fromScale(0.5, 0.078)
	U.ruch(e.znakS, 0.22, { Scale = 0.62 }, Enum.EasingStyle.Back)
	e.nazwa.Text = (if x.war > 1 then D.odmiany[x.war].nazwa .. " " else "") .. string.upper(k.nazwa)
	e.nazwa.TextColor3 = if x.war == 2 then K.zolty elseif tecza then hex("#FF9AC4") else K.bialy
	e.nazwaS.Scale = 2
	U.ruch(e.nazwaS, 0.2, { Scale = 1 }, Enum.EasingStyle.Back)
	Dz.graj("stempel")
	if wlk >= 4 then fajerwerki(if wlk >= 6 then 30 elseif wlk == 5 then 16 else 7, 0.17) end
	czekaj(0.16)
	e.rzad.Text, e.rzad.TextColor3, e.rzad.Position, e.rzadG.Enabled = r.nazwa, kolR, RZAD_POZ, false
	e.umie.Position, e.umie.TextColor3 = UDim2.new(0.5, 0, 1, -74), K.bialy
	if x.nowy then
		e.umie.Text = k.umie
		e.now.Visible = true
		e.nowS.Scale = 2.6
		U.ruch(e.nowS, 0.22, { Scale = 1 }, Enum.EasingStyle.Back)
		Dz.graj("stempel", { tempo = 1.2, co = 0 })
		if O.ksiega then licznikKsiegi(O.ksiega, true) end
	elseif x.ile then
		-- kolejna sztuka: zapala się gwiazdka
		local g = {}
		for i = 1, D.DO_LACZENIA do g[i] = gwiazdka(i, i < x.ile, 50) end
		czekaj(0.14)
		podskocz(g[min(x.ile, D.DO_LACZENIA)], 2.6)
		Dz.graj("stempel", { tempo = 0.9 + x.ile * 0.2, co = 0 })
		if (x.gw or 0) > 0 then czekaj(0.22); zlacz(x, kol) end
	end
end

------------------------------------------------------------------ całość
local function sprzataj()
	chron = false
	B.czysc()
	kam.prz, kam.zbliz = 0, 0
	if e.rogi then e.rogi.Visible = gui.Visible end
	if kot then kot:zniszcz(); kot = nil end
	if gotowy then gotowy:zniszcz(); gotowy = nil end
	if box then usunP(box); box = nil end
	for _, q in O.male or {} do usunP(q) end
	O.male = nil
	if O.pol then O.pol.koniec(); O.pol = nil end
	kolejka.kot = nil
	for _, c in e.siatka:GetChildren() do if c:IsA("GuiObject") then c:Destroy() end end
	schowajNapisy()
end
local function tlo(id: string)
	local t = TLA[id]
	e.pro.ImageTransparency = 0.62
	e.tlo.BackgroundColor3 = Color3.new(1, 1, 1)
	e.tlA, e.tlB = hex(t[1]), hex(t[2])
	e.tloG.Color = ColorSequence.new(e.tlA, e.tlB)
	e.podl.Color, e.podl2.Color = hex(t[3]), hex(t[4])
	Sc.pokaz(id, SC, scena)
	e.sw.Color, e.sw.Brightness = Color3.new(1, 1, 1), 0.7
	kam.poz, kam.cel, kam.pole, kam.obr = SC + V3(0, 7.5, 23), SC + V3(0, 4.4, 0), 50, 0
	e.blask.ImageTransparency = 0.25
	e.rzadS.Scale = 1
end
-- liczniki sprzed otwarcia; nowe koty dobijają księgę, gdy się pokażą
local function liczniki(w)
	local nowe = 0
	for _, x in w.koty do if x.nowy then nowe += 1 end end
	O.ksiega = w.ksiega
	e.ks.f.Visible, e.lic.f.Visible = w.ksiega ~= nil, w.licznik ~= nil
	if w.ksiega then licznikKsiegi(w.ksiega - nowe) end
	if w.licznik then licznikSzczescia(w.licznik, w.zloto) end
end
local function skokPudla(id: string)
	local f = SKOK_P[id]
	return if f then function(i: number, ile: number) if box then f(box, i, ile) end end else nil
end
local function jedno(w)
	local x = w.koty[1]
	local s = D.skrzynki[w.pudlo]
	tlo(s.id)
	liczniki(w)
	przygotuj(x)
	box = noweP(s.id, CF(SC + V3(0, 90, 0)), SKALA_P[s.id] or 1.05)
	-- wysokie sceny: kamera patrzy wyżej, żeby tablica z szansą nie zasłaniała pudła
	if WYSOKIE[s.id] then kam.cel = SC + V3(0, 6.9, 0) end
	local wejdz = if staleSceny then WEJSCIE[s.id] else pokaz(s.id, 1, WEJSCIE, INNE_W, ostatnieW)
	wejdz(box)
	box.cf = if s.id == "bomba" then box.cf else CF(box.cf.Position) * (if s.id == "lodowka" then box.cf.Rotation else CFrame.identity)
	if x.x5 then e.x5.Text = "10th BOX: 5x LUCK!"; Dz.graj("szczescie"); E.pyl("leczenie", SC + V3(0, 7, 1), { skala = 1.8, ile = 3 }) end
	local rz = D.koty[x.kot].rzadkosc
	local wlk = wielkosc(x)
	local st = tablica(x.szansa, rz, skokPudla(s.id), wlk, if w.kupiony then { "3", "2", "1" } else nil)
	box.drz, kam.zbliz = (if wlk >= 4 then 0.15 + wlk * 0.06 else 0), if wlk >= 4 then 2.2 else 0
	local otworz = if staleSceny then OTWARCIE[s.id] else pokaz(s.id, 2, OTWARCIE, INNE_O, ostatnieO)
	otworz(box, st, kolorSzansy(x.szansa, rz))
	pokazKota(x, box, st)
end
-- wiele pudeł naraz: rządek, seria wybuchów, karty, a na koniec najrzadszy kot osobno
local function wiele(w)
	local s = D.skrzynki[w.pudlo]
	tlo(s.id)
	liczniki(w)
	local ile = #w.koty
	-- do pięciu pudeł: jeden rząd kart pod spodem, żeby pudła było widać; więcej: dwa rzędy na środku
	local szer = if ile <= 5 then ile else 4
	if ile <= 5 then e.siatka.Size, e.siatka.Position = UDim2.fromOffset(960, 176), UDim2.new(0.5, 0, 1, -142)
	else e.siatka.Size, e.siatka.Position = UDim2.fromOffset(4 * 136 + 4, 360), UDim2.fromScale(0.5, 0.5) end
	kam.poz = SC + V3(0, 14, 34)
	O.male = {}
	for i = 1, ile do
		local rz, kol = (i - 1) // szer, (i - 1) % szer
		local wRz = min(szer, ile - rz * szer)
		local p = SC + V3((kol - (wRz - 1) / 2) * 7.4, 0, 3 - rz * 8)
		local b = noweP(s.id, CF(p + V3(0, 60, 0)), 0.72)
		O.male[i] = b
		task.spawn(function()
			task.wait(i * 0.07)
			ruch(0.35, function(u) b.cf = CF(p + V3(0, 26 * (1 - u * u), 0)) end)
			Dz.graj("drewno", { co = 0.03, tempo = 0.9 + i * 0.05 })
			E.pyl("kurz", p)
			Kam.wstrzasnij(0.3, 0.1)
		end)
	end
	czekaj(0.5 + ile * 0.07)
	ruch(0.55, function(u) for i, b in O.male do local p = b.cf.Position; b.cf = CF(p.X, SC.Y + abs(sin(u * 14 + i)) * 0.6 * u, p.Z) * ANG(0, 0, sin(u * 40 + i) * 0.09 * u) end end)
	local naj, zn = 1, 0
	for i, x in w.koty do if x.szansa > w.koty[naj].szansa then naj = i end end
	-- najrzadszy kot siedzi w pudle, które nie chce się otworzyć: na jego karcie stoi „?”, a potem ma własną scenę
	local osobno = w.koty[naj].szansa >= 60 or (w.koty[naj].nowy and w.koty[naj].szansa >= 16)
	if osobno then przygotuj(w.koty[naj]) end
	for i, x in w.koty do
		local b = O.male[i]
		local k = D.koty[x.kot]
		if osobno and i == naj then
			local p, od = b.cf.Position, teraz
			b.krok = function(t)
				local q = (t - od) % 0.62
				b.cf = CF(p + V3(0, max(0, sin(q * 14)) * exp(-q * 5) * 2.2, 0)) * ANG(0, 0, sin(q * 46) * exp(-q * 6) * 0.2)
			end
			Dz.graj("boing", { tempo = 1.3, co = 0 })
			local f = U.pudlo(e.siatka, { size = UDim2.new(), kolor = hex("#4A2A5E"), rog = 14, z = 5 })
			U.tekst(f, "?", 84, { z = 6, kolor = K.zolty })
			f.LayoutOrder = i
			U.ruch(n("UIScale", { Scale = 0.2 }, f), 0.22, { Scale = 1 }, Enum.EasingStyle.Back)
			czekaj(0.13)
			continue
		end
		local kol = if k.rzadkosc == "secret" then hex("#FF9A2E") else hex(D.rzadkosci[k.rzadkosc].kolor)
		E.pyl("wybuch", b.cf.Position + V3(0, 3, 0), { skala = 0.8, kolor = kol })
		Kam.wstrzasnij(if x.szansa >= 60 then 1.2 else 0.35, if x.szansa >= 60 then 0.3 else 0.12)
		if x.szansa >= 60 then H.blysk(kol, 0.35, 0.6); Dz.graj("fanfara2") end
		Dz.graj("pop", { co = 0, tempo = 0.8 + i * 0.07 })
		usunP(b)
		O.male[i] = nil
		local f = U.kartaKota(e.siatka, x.kot, { size = UDim2.new(), war = x.war, gw = x.gw, podpis = U.szansa(x.szansa), podpisRoz = 24, podpisKolor = kolorSzansy(x.szansa, k.rzadkosc), nazwaRoz = 18, z = 5 })
		f.LayoutOrder = i
		if x.nowy then
			zn += 1
			local t = U.tekst(f, "NEW!", 28, { size = UDim2.fromOffset(84, 32), pos = UDim2.fromOffset(-8, -10), z = 9, kolor = K.zolty })
			t.Rotation = -14
			if w.ksiega then local nowe = 0; for _, y in w.koty do if y.nowy then nowe += 1 end end; licznikKsiegi(w.ksiega - nowe + zn, true) end
		elseif (x.gw or 0) > 0 then
			local t = U.tekst(f, "STAR UP!", 24, { size = UDim2.fromOffset(130, 30), pos = UDim2.new(1, 8, 0, 20), kotw = Vector2.new(1, 0), z = 9, kolor = K.zolty })
			t.Rotation = 10
			Dz.graj("polacz", { co = 0 })
		elseif x.ile then
			U.tekst(f, x.ile .. "/" .. D.DO_LACZENIA, 24, { size = UDim2.fromOffset(60, 28), pos = UDim2.new(1, -4, 0, 2), kotw = Vector2.new(1, 0), z = 9, kolor = hex("#9CF58C") })
		end
		local sc = n("UIScale", { Scale = 0.2 }, f)
		U.ruch(sc, 0.22, { Scale = 1 }, Enum.EasingStyle.Back)
		czekaj(if x.szansa >= 60 then 0.4 else 0.13)
	end
	if not osobno then O.male = nil; return end
	czekaj(0.6)
	e.siatka.Visible = false
	local x, m = w.koty[naj], O.male[naj]
	local rz = D.koty[x.kot].rzadkosc
	local od, p0, c0, sk = m.cf.Position, kam.poz, kam.cel, SKALA_P[s.id] or 1.05
	O.male = nil
	if s.id == "bomba" then
		usunP(m)
		E.pyl("kurz", od, { skala = 1.2 })
		kam.poz, kam.cel = SC + V3(0, 7.5, 23), SC + V3(0, 6.9, 0)
		box = noweP(s.id, CF(SC + V3(0, 90, 0)), sk)
		WEJSCIE.bomba(box)
	else
		-- pudło rośnie w locie i ląduje na środku
		box = noweP(s.id, m.cf, sk)
		box.f = 0.72 / sk
		usunP(m)
		Dz.graj("wdech")
		local f0, cel = box.f, SC + V3(0, if WYSOKIE[s.id] then 6.9 else 4.4, 0)
		ruch(0.5, function(u)
			local q = wygl(u)
			box.f = f0 + (1 - f0) * q
			box.cf = CF(od:Lerp(SC, q) + V3(0, sin(u * pi) * 5, 0)) * ANG(0, q * pi * 2, 0)
			kam.poz, kam.cel = p0:Lerp(SC + V3(0, 7.5, 23), q), c0:Lerp(cel, q)
		end)
		box.f, box.cf = 1, CF(SC)
		tup(1)
		Dz.graj("laduj", { tempo = 0.8 })
	end
	local wlk = wielkosc(x)
	local st = tablica(x.szansa, rz, skokPudla(s.id), wlk)
	box.drz, kam.zbliz = (if wlk >= 4 then 0.15 + wlk * 0.06 else 0), if wlk >= 4 then 2.2 else 0
	if s.id ~= "bomba" then box.krok = nil; box.cf = CF(SC) end
	OTWARCIE[s.id](box, st, kolorSzansy(x.szansa, rz))
	pokazKota(x, box, st)
end

------------------------------------------------------------------ półka: kot spycha kubki, a z rozbitego kubka wypada przedmiot
local PY, PZ, KUB = 7.12, 0.6, 0.36 -- wierzch deski, miejsce kubków, ich skala
local BIEL = Color3.new(1, 1, 1)
local function barwaKubka(k, kol: Color3)
	for _, c in k.w.cz do
		local sa = c.p:FindFirstChildOfClass("SurfaceAppearance")
		if sa then sa.Color = kol else c.p.Color = kol end
	end
end
local function nowaPolka()
	local q = { k = {}, x = -20, ob = -pi / 2, rz = nil }
	for i = 1, D.POLKA.ile do
		q.k[i] = { w = M.rzecz("kubek", KUB, scena), x = (i - 3) * 5.3, y = PY, z = PZ, zc = PZ, rx = 0, ry = pi + 0.5 + (rnd() - 0.5) * 0.7, rz = 0, bujT = 9, buj = 0, jest = true }
	end
	q.kot = Kot.nowy("hero", { skala = 1, rodzic = scena, klip = "bieg" })
	q.kot:skaluj(7 / (q.kot:granice()))
	function q.koniec()
		for _, k in q.k do if k.jest then M.zniszcz(k.w) end end
		q.kot:zniszcz()
		if q.rz then M.zniszcz(q.rz.w); q.rz = nil end
	end
	kolejka.kot = function(dt)
		for _, k in q.k do
			if k.jest then
				k.bujT += dt
				if k.lezy then -- spadł, ale się nie rozbił: podskakuje i staje na podłodze
					k.lezy += dt
					k.rx = pi * 2 - 0.43 * exp(-k.lezy * 7) * cos(k.lezy * 17)
					k.y = abs(sin(k.lezy * 11)) * exp(-k.lezy * 5) * 1.6
				elseif not k.leci then
					k.z += (k.zc - k.z) * min(1, dt * 18)
				end
				if k.lezy or not k.leci then k.rz = sin(k.bujT * 34) * exp(-k.bujT * 7) * k.buj end
				M.ustaw(k.w, CF(SC + V3(k.x, k.y + 1.55, k.z)) * ANG(k.rx, k.ry, k.rz) * CF(0, -1.55, 0))
			end
		end
		q.kot:krok(dt, CF(SC + V3(q.x, PY, -2)) * ANG(0, q.ob, 0))
		if q.rz then q.rz.krok(dt) end
	end
	O.pol = q
	return q
end
-- u 0..1: przechył przez krawędź i lot na podłogę
local function lotKubka(k, u: number)
	local a, v = min(1, u / 0.34), max(0, (u - 0.24) / 0.76)
	k.leci = true
	k.rx = a * a * 1.25 + v * 4.6
	k.z = k.zc + a * 1.5 + v * 2.6
	k.y = PY + sin(a * pi) * 0.25 - PY * v * v
end
-- kubek pęka: skorupy, kurz, kolor rzadkości
local function peknij(k, kol: Color3, sila: number)
	k.jest = false
	M.zniszcz(k.w)
	local p = SC + V3(k.x, 0.6, k.z)
	for i = 1, 9 do
		local s = Instance.new("WedgePart")
		s.Anchored, s.CanCollide, s.CanQuery, s.CanTouch, s.CastShadow, s.Material = true, false, false, false, false, Enum.Material.SmoothPlastic
		s.Color, s.Size = if i % 3 == 0 then kol else hex("#FFF6EA"), V3(0.3, 0.5 + rnd() * 0.9, 0.6 + rnd() * 0.9)
		s.Parent = scena
		local kat = i / 9 * pi * 2 + rnd()
		E.odlamek({ { p = s, off = CF() } }, CF(p) * ANG(rnd() * 6, rnd() * 6, 0), { v = V3(cos(kat) * (7 + rnd() * 9), 15 + rnd() * 13, sin(kat) * (5 + rnd() * 6)), czas = 0.9 + rnd() * 0.3, ziemia = SC.Y + 0.3 })
	end
	E.pyl("wybuch", p + V3(0, 1, 0), { skala = 0.7 + sila * 0.5, kolor = kol })
	E.pyl("kurz", p, { skala = 1 + sila * 0.6 })
	E.pyl("fala", p, { skala = 0.8 + sila * 0.6, kolor = kol })
	Dz.graj("skorupa", { tempo = 0.95 + rnd() * 0.15, co = 0.03 })
	Kam.wstrzasnij(0.4 + sila * 0.8, 0.25)
end
local function barwaR(x): Color3
	local d = U.rzeczP(x.rzecz)
	return if d.rzadkosc == "secret" then hex("#FF9A2E") else hex(D.rzadkosci[d.rzadkosc].kolor)
end
local function pokazRzecz(x, q, _stop: number, od: Vector3)
	local d = U.rzeczP(x.rzecz)
	local r, kol = D.rzadkosci[d.rzadkosc], barwaR(x)
	local wlk = if x.nowy then r.stopien else 1
	for i, g in PROGI do if x.szansa >= g then wlk = max(wlk, i + 1) end end
	local wielki = wlk >= 5
	B.bum(kol, wlk, { poz = od + V3(0, 2, 0) })
	if x.nowy or wlk >= 3 then B.konfetti(min(4, wlk)) end
	if wlk >= 6 then B.deszcz(4, kol) end
	Dz.graj(if x.szansa >= 5000 then "fanfara4" elseif x.szansa >= 400 then "fanfara3" elseif x.szansa >= 20 then "fanfara2" else "fanfara1")
	e.tloG.Color = ColorSequence.new(kol, U.ciemniej(kol, 0.55))
	e.sw.Color, e.sw.Brightness = kol:Lerp(BIEL, 0.6), 0.4
	e.halo.ImageColor3 = kol:Lerp(BIEL, 0.35)
	e.halo.ImageTransparency = 0.7 - r.stopien * 0.08
	e.haloS.Scale = 0.2
	U.ruch(e.haloS, 0.45, { Scale = 0.6 + r.stopien * 0.05 }, Enum.EasingStyle.Back)
	-- przedmiot wyskakuje ze skorup i kręci się na środku, przed półką
	local id = U.ikonaRzeczy(d.id)
	local o = M.dane.rzeczy[id].cz.Rzecz
	local roz = (if d.id == "dot" then 3.6 elseif d.id == "slipper" or d.id == "duck" then 4.8 else 6.2) + r.stopien * 0.15
	local w = M.rzecz(id, roz / max(o[5], o[6], o[7]), scena)
	local t, cel = 0, SC + V3(0, if d.id == "dot" then 6 else 6.3, 9)
	q.rz = { w = w, krok = function(dt)
		t += dt
		local u = min(1, t / 0.5)
		local s = if t < 1.2 then max(0.05, spr(min(1, t / 0.9))) else 1
		local p = od:Lerp(cel, wygl(u)) + V3(0, sin(u * pi) * 5 + (if u >= 1 then sin(t * 2.2) * 0.25 else 0), 0)
		for _, c in w.cz do c.p.Size = c.size * s end
		M.ustaw(w, CF(p) * ANG(0, pi + (1 - u) * 9 + sin(t * 1.3) * 0.75, 0) * ANG(0, 0, if d.id == "duck" or d.id == "dot" then 0 else -0.42))
		if d.id == "dot" and rnd() < dt * 9 then E.pyl("swiatlo", p, { skala = 0.5, kolor = hex("#FF3B4E") }) end
	end }
	E.pyl("gwiazdozbior", SC + V3(0, 5, 2), { skala = 0.6 + r.stopien * 0.07, ile = 0.5, kolor = kol })
	if wielki then
		slowo(r.nazwa .. "!", kol, 0.45, wlk, false)
		ruch(0.7, function(u) e.rzad.Rotation = sin(u * 34) * 3 * (1 - u) end)
		e.rzad.Rotation = 0
		U.ruch(e.rzadS, 0.24, { Scale = 1 })
		U.ruch(e.rzad, 0.24, { Position = RZAD_POZ })
	end
	local p0, c0, f0 = kam.poz, kam.cel, kam.pole
	ruch(0.4, function(u) local s = wygl(u); kam.poz, kam.cel, kam.pole = p0:Lerp(SC + V3(0, 6.6, 29), s), c0:Lerp(SC + V3(0, 5, 6), s), f0 + (47 - f0) * s end)
	H.pasy(0, 0.3)
	e.znak.Position = UDim2.fromScale(0.5, 0.078)
	U.ruch(e.znakS, 0.22, { Scale = 0.62 }, Enum.EasingStyle.Back)
	e.nazwa.Text, e.nazwa.TextColor3 = string.upper(d.nazwa), K.bialy
	e.nazwaS.Scale = 2
	U.ruch(e.nazwaS, 0.2, { Scale = 1 }, Enum.EasingStyle.Back)
	Dz.graj("stempel")
	if x.szansa >= 400 then fajerwerki(if x.szansa >= 20000 then 26 else 15, 0.17) end
	czekaj(0.16)
	e.rzad.Text, e.rzad.TextColor3, e.rzad.Position = "HITS " .. string.gsub(string.gsub(string.format("x%.2f", x.moc), "0+$", ""), "%.$", "") .. " HARDER", kol, RZAD_POZ
	e.umie.Text, e.umie.TextColor3, e.umie.Position = d.opis, K.bialy, UDim2.new(0.5, 0, 1, -74)
	e.now.Text = if x.nowy then "NEW!" else "LV " .. x.lvl .. "!"
	e.now.Visible = true
	e.nowS.Scale = 2.6
	U.ruch(e.nowS, 0.22, { Scale = 1 }, Enum.EasingStyle.Back)
	Dz.graj(if x.nowy then "stempel" else "polacz", { tempo = 1.2, co = 0 })
	q.kot:klip("wiwat")
end
local function scenaPolki()
	tlo("polka")
	liczniki({ koty = {} })
	kam.poz, kam.cel, kam.pole = SC + V3(0, 11, 28), SC + V3(0, 8.6, 0), 46
	return nowaPolka()
end
local function polkaJeden(w)
	local x = w.rzeczy[1]
	local q = scenaPolki()
	local k = q.k[rnd(2, 4)]
	-- wchodzi po desce, jakby nigdy nic, i staje za kubkiem
	ruch(0.95, function(u) q.x = -20 + (k.x + 20) * u; if rnd() < 0.12 then Dz.graj("krok", { co = 0.1, glosnosc = 0.4 }) end end)
	q.kot:klip("idle")
	ruch(0.2, function(u) q.ob = -pi / 2 - u * pi / 2 end)
	-- długie, niewinne spojrzenie w oczy
	H.pasy(56, 0.25)
	ruch(0.55, function(u) kam.pole = 46 - 14 * wygl(u); kam.cel = SC + V3(k.x * 0.7 * u, 8.6 + 0.9 * u, 0) end)
	Dz.graj("miau", { tempo = 1.25, glosnosc = 0.5 })
	czekaj(0.25)
	H.pasy(0, 0.2)
	-- każde pacnięcie łapą przesuwa kubek i podbija szansę
	local st = tablica(x.szansa, U.rzeczP(x.rzecz).rzadkosc, function(i, ile, kol)
		q.kot:klip("atak", { odNowa = true, pred = 1.5 })
		k.zc = PZ + 1.75 * i / ile
		k.bujT, k.buj = 0, 0.12 + i * 0.03
		barwaKubka(k, kol:Lerp(BIEL, 0.35))
		Dz.graj("lapa", { co = 0, tempo = 1 + i * 0.06 })
		E.pyl("trafienie", SC + V3(k.x, PY + 1.6, k.z), { skala = 0.5, kolor = kol })
		if i >= 4 then for _, y in q.k do if y ~= k then y.bujT, y.buj = 0, 0.02 * i end end end
	end)
	-- na krawędzi: ostatnie spojrzenie i pchnięcie
	q.kot:klip("atak", { odNowa = true, pred = 1.2 })
	U.ruch(e.znakS, 0.16, { Scale = 0 })
	H.pasy(56, 0.2)
	Dz.graj("gwizdek", { tempo = 0.7, glosnosc = 0.5 })
	local dl = if x.szansa >= 400 then 1.25 elseif x.szansa >= 20 then 0.95 else 0.62
	local pole0, c0 = kam.pole, kam.cel
	ruch(dl, function(u)
		lotKubka(k, u)
		local s = wygl(clamp((u - 0.2) / 0.8, 0, 1))
		kam.cel = c0:Lerp(SC + V3(k.x * 0.8, 2.6, 4), s)
		kam.poz = SC + V3(0, 11 - 4.5 * s, 28)
		kam.pole = pole0 + 6 * s
	end)
	peknij(k, barwaR(x), 1)
	pokazRzecz(x, q, st, SC + V3(k.x, 1, k.z))
end
-- cały rząd: kot bierze rozpęd i strąca wszystkie kubki po kolei; najcenniejszy spada w całości i pęka dopiero na końcu
local function polkaWiele(w)
	local naj = 1
	for i, x in w.rzeczy do if x.szansa > w.rzeczy[naj].szansa then naj = i end end
	local osobno = w.rzeczy[naj].szansa >= 25 or (w.rzeczy[naj].nowy and w.rzeczy[naj].szansa >= 8)
	local q = scenaPolki()
	e.siatka.Size, e.siatka.Position = UDim2.fromOffset(960, 176), UDim2.new(0.5, 0, 1, -142)
	kam.poz, kam.cel, kam.pole = SC + V3(0, 10.5, 34), SC + V3(0, 5.6, 0), 50
	q.kot:klip("bieg", { pred = 1.7 })
	local LOT, BIEG = 0.62, 1.55
	ruch(BIEG + LOT + 0.35, function(u, dt)
		local t = u * (BIEG + LOT + 0.35)
		q.x = -20 + min(1, t / BIEG) * 34
		if t >= BIEG and not q.stoi then q.stoi = true; q.kot:klip("wiwat"); q.ob = -pi end
		for i, k in q.k do
			if k.jest and not k.lezy then
				if not k.t and q.x > k.x - 1.2 then
					k.t = 0
					k.zc = k.z
					q.kot:gora("atak", 2.4)
					Dz.graj("lapa", { co = 0, tempo = 0.9 + i * 0.08 })
				end
				if k.t then
					k.t += dt
					lotKubka(k, min(1, k.t / LOT))
					if k.t >= LOT then
						local x = w.rzeczy[i]
						local f
						if osobno and i == naj then
							k.lezy = 0
							Dz.graj("boing", { tempo = 1.4, co = 0 })
							E.pyl("kurz", SC + V3(k.x, 0.4, k.z), { skala = 0.9 })
							f = U.pudlo(e.siatka, { size = UDim2.new(), kolor = hex("#4A2A5E"), rog = 14, z = 5 })
							U.tekst(f, "?", 84, { z = 6, kolor = K.zolty })
						else
							peknij(k, barwaR(x), if x.szansa >= 8 then 0.7 else 0.4)
							Dz.graj("pop", { co = 0, tempo = 0.8 + i * 0.08 })
							f = U.kartaRzeczy(e.siatka, x.rzecz, { size = UDim2.new(), lvl = 1, podpis = U.szansa(x.szansa), podpisRoz = 24, podpisKolor = kolorSzansy(x.szansa), nazwaRoz = 18, z = 5 })
							local n1 = U.tekst(f, if x.nowy then "NEW!" else "LV " .. x.lvl, if x.nowy then 28 else 22, { size = UDim2.fromOffset(84, 32), pos = UDim2.fromOffset(-8, -10), z = 9, kolor = if x.nowy then K.zolty else hex("#9CF58C") })
							n1.Rotation = -14
						end
						f.LayoutOrder = i
						local sc = n("UIScale", { Scale = 0.2 }, f)
						U.ruch(sc, 0.22, { Scale = 1 }, Enum.EasingStyle.Back)
					end
				end
			end
		end
	end)
	if osobno then
		-- jeden kubek przeżył upadek: drży, zmienia kolor i pęka
		local x, k = w.rzeczy[naj], q.k[naj]
		czekaj(0.55)
		e.siatka.Visible = false
		local p0, c0 = kam.poz, kam.cel
		ruch(0.35, function(u) local s = wygl(u); kam.poz, kam.cel, kam.pole = p0:Lerp(SC + V3(k.x * 0.6, 7, 25), s), c0:Lerp(SC + V3(k.x * 0.85, 3.6, 3), s), 50 - 6 * s end)
		local st = tablica(x.szansa, U.rzeczP(x.rzecz).rzadkosc, function(i, ile, kol)
			k.bujT, k.buj = 0, 0.1 + i * 0.035
			barwaKubka(k, kol:Lerp(BIEL, 0.35))
			Dz.graj("skrzyp", { co = 0, tempo = 1 + i * 0.07, glosnosc = 0.6 })
			E.pyl("trafienie", SC + V3(k.x, 1.8, k.z + 1.6), { skala = 0.5 + i * 0.05, kolor = kol })
		end)
		peknij(k, barwaR(x), 1)
		pokazRzecz(x, q, st, SC + V3(k.x, 1, k.z))
	end
end
-- o: auto (kolejne same), nr, ile, po (funkcja po zamknięciu), pierwsze (bez „otwórz jeszcze raz”)
function O.pokaz(w, o)
	if O.trwa then return end
	o = o or {}
	O.trwa, O.auto = true, o.auto
	staleSceny = o.pierwsze == true
	B.zaslona(hex(TLA[if w.polka then "polka" else D.skrzynki[w.pudlo].id][2]), not Sc.byla(if w.polka then "polka" else D.skrzynki[w.pudlo].id))
	gui.Visible = true
	scena.Parent = workspace
	e.siatka.Visible = true
	e.stop.b.Visible = o.auto == true
	if O.naStart then O.naStart() end
	Kam.ustaw("scena", kamera)
	schowajNapisy()
	-- cokolwiek pójdzie nie tak, scena musi się zamknąć i oddać graczowi ekran
	local cale, blad = pcall(function()
		while w do
			szybko, pomin, jeszcze = o.auto == true, false, false
			sprzataj()
			e.siatka.Visible = true
			e.jeszcze.t.Text = if w.polka then "PUSH AGAIN" else "OPEN AGAIN"
			local ok, blad = pcall(if w.polka then (if #w.rzeczy > 1 then polkaWiele else polkaJeden) elseif #w.koty > 1 then wiele else jedno, w)
			if not ok then warn("[otwieranie]", blad) end
			pomin = false
			if not O.auto then
				task.wait(0.35)
				local cena = not o.pierwsze and o.ile ~= nil and O.mozna and O.mozna(o.nr, o.ile) -- kupione w sklepie nie mają „jeszcze raz”
				if e.umie.Position.Y.Offset < -50 then e.dal.Visible = true end
				if cena then
					e.jeszcze.pod.Text = cena
					e.jeszcze.b.Visible = true
				end
				local t = 0
				while not pomin and t < 25 do t += task.wait() end
				w = if jeszcze and O.nastepne then O.nastepne(o.nr, o.ile) else nil
			else
				local t = 0
				while t < 0.9 and O.auto do t += task.wait() end
				w = if O.auto and O.nastepne then O.nastepne(o.nr, o.ile) else nil
			end
		end
	end)
	if not cale then warn("[otwieranie]", blad) end
	Dz.graj("okno")
	sprzataj()
	gui.Visible = false
	scena.Parent = nil
	O.trwa = false
	if O.naKoniec then O.naKoniec() end
	if o.po then o.po() end
end
function O.krok(dt: number)
	if not O.trwa then return end
	teraz += dt
	Sc.krok(dt, teraz)
	-- przód pudła patrzy na gracza
	if box then
		if box.krok then box.krok(teraz, dt) end
		local cfp = box.cf
		if box.hopS then -- podskok przy skoku tablicy
			local q = teraz - box.hopT
			local a = box.hopS * exp(-q * 7)
			cfp = CF(0, abs(sin(q * 15)) * a * 1.5, 0) * cfp * ANG(0, 0, sin(q * 40) * a * 0.16)
		end
		if (box.drz or 0) > 0 then cfp *= CF(sin(teraz * 83) * box.drz * 0.07, 0, 0) * ANG(sin(teraz * 61) * box.drz * 0.02, 0, sin(teraz * 73) * box.drz * 0.03) end
		M.ustaw(box.w, cfp * TYL)
		if box.f then -- pudło rosnące na środek sceny
			local c0 = cfp * TYL
			for _, c in box.w.cz do
				local r = c0:ToObjectSpace(c.p.CFrame)
				c.p.CFrame = c0 * CF(r.Position * box.f) * r.Rotation
				c.p.Size = c.size * box.f
			end
		end
		if box.zgas then -- kula do kąpieli maleje, bo się rozpuszcza
			for _, c in box.w.cz do c.p.Size = c.size * max(0.05, 1 - box.zgas * 0.95) end
		end
		for _, d in box.dod do
			if d.w then
				M.ustaw(d.w, d.cf * TYL)
				if d.f then -- dodatek, który rośnie (piana)
					for _, c in d.w.cz do
						c.p.Size = c.size * d.f
						c.p.CFrame = d.cf * TYL * CF(c.off.Position * d.f) * c.off.Rotation
					end
				end
			end
		end
	end
	if O.male then
		for _, b in O.male do
			if b.krok then b.krok(teraz, dt) end
			M.ustaw(b.w, b.cf * TYL)
		end
	end
	if kolejka.kot then kolejka.kot(dt) end
	if (kam.zbliz or 0) > 0 then kam.pole = max(41, kam.pole - kam.zbliz * dt) end
	B.krok(dt)
	e.pro.Rotation = teraz * 14
	e.halo.Rotation = teraz * 22
	if e.dal.Visible then e.dal.TextTransparency = 0.25 + 0.25 * sin(teraz * 5) end
end
function O.buduj()
	budujScene()
	budujGui()
	B.buduj(gui, scena, SC)
end
O.klatki = klatki
O.SC = SC
return O
