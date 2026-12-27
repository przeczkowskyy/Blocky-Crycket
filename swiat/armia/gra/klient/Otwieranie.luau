--!nonstrict
-- Kocia armia: otwieranie pudeł. Pięć pudeł, pięć przedstawień, każde większe od poprzedniego.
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

------------------------------------------------------------------ scena i napisy
local TLA = {
	{ "#A6EBCB", "#2FA58A", "#74CDAA", "#FFF3DC" }, { "#5CC8FF", "#2F6FE0", "#4FA3D9", "#FFFFFF" }, { "#FF8AD0", "#8A3DE0", "#E878BC", "#FFE46B" }, { "#FFD45C", "#A8232F", "#A32636", "#FFC23D" }, { "#4B2AB8", "#0D0620", "#3A1E6B", "#7B4DFF" },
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
	e.znak = n("Frame", { Size = UDim2.fromOffset(470, 108), Position = UDim2.fromScale(0.5, ZN_Y), AnchorPoint = Vector2.new(0.5, 0.5) }, gui)
	e.znakS = n("UIScale", {}, e.znak)
	e.tab = U.pudlo(e.znak, { size = UDim2.fromScale(1, 1), kolor = hex("#3A2147"), rog = 34, obrys = 8 })
	e.tab.UIStroke.Color = Color3.new(1, 1, 1)
	e.szansa = U.tekst(e.tab, "", 96, { size = UDim2.new(1, 0, 1, 0), pos = UDim2.fromOffset(0, 12), z = 4 })
	e.nazwa = U.tekst(gui, "", 62, { size = UDim2.new(1, -60, 0, 74), pos = UDim2.new(0.5, 0, 1, -164), kotw = Vector2.new(0.5, 0.5), z = 4 })
	e.nazwaS = n("UIScale", {}, e.nazwa)
	e.rzad = U.tekst(gui, "", 40, { size = UDim2.new(1, -60, 0, 46), pos = UDim2.new(0.5, 0, 1, -112), kotw = Vector2.new(0.5, 0.5), z = 7 })
	e.rzadS = n("UIScale", {}, e.rzad)
	e.umie = U.tekst(gui, "", 22, { size = UDim2.new(1, -60, 0, 28), pos = UDim2.new(0.5, 0, 1, -74), kotw = Vector2.new(0.5, 0.5), z = 4 })
	e.now = U.tekst(gui, "NEW!", 70, { size = UDim2.fromOffset(240, 90), pos = UDim2.new(0.5, 268, 0.5, -70), kotw = Vector2.new(0.5, 0.5), z = 6, kolor = K.zolty })
	e.now.Rotation = 14
	e.nowS = n("UIScale", {}, e.now)
	-- trzy gwiazdki: trzecia taka sama sztuka wzmacnia kota
	e.gwr = n("Frame", { Size = UDim2.fromOffset(420, 50), Position = UDim2.new(0.5, 0, 1, -72), AnchorPoint = Vector2.new(0.5, 0.5), ZIndex = 4, BackgroundTransparency = 1 }, gui)
	n("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center, VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 2), SortOrder = Enum.SortOrder.LayoutOrder }, e.gwr)
	e.x5 = U.tekst(gui, "", 34, { size = UDim2.new(1, 0, 0, 40), pos = UDim2.fromScale(0.5, 0.275), kotw = Vector2.new(0.5, 0.5), z = 5, kolor = hex("#9CF58C") })
	e.dal = U.tekst(gui, "TAP TO CONTINUE", 24, { size = UDim2.new(1, 0, 0, 30), pos = UDim2.new(0.5, 0, 1, -30), kotw = Vector2.new(0.5, 0.5), z = 5 })
	e.stop = U.przycisk(gui, { size = UDim2.fromOffset(150, 58), pos = UDim2.new(1, -24, 0, 24), kotw = Vector2.new(1, 0), kolor = K.czer, tekst = "STOP", roz = 28, z = 9, fn = function() O.auto = false; e.stop.b.Visible = false end })
	e.jeszcze = U.przycisk(gui, { size = UDim2.fromOffset(236, 88), pos = UDim2.new(1, -26, 1, -26), kotw = Vector2.new(1, 1), kolor = K.ziel, tekst = "OPEN AGAIN", roz = 32, pod = "", podRoz = 18, z = 9, fn = function() jeszcze, pomin = true, true end })
	-- postęp w lewym górnym rogu: księga kotów i dziesiąte pudło ze szczęściem
	local function plakietka(y: number, ikona: string, kolor: Color3)
		local f = U.pudlo(gui, { size = UDim2.fromOffset(212, 50), pos = UDim2.fromOffset(34, y), kolor = hex("#3A2147"), rog = 25, obrys = 4, z = 3 })
		U.ikona(f, ikona, { size = UDim2.fromOffset(62, 62), pos = UDim2.new(0, -14, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 6 })
		local t = U.tekst(f, "", 22, { size = UDim2.new(1, -66, 0, 24), pos = UDim2.fromOffset(52, 4), z = 5, maks = true })
		local tor = U.pudlo(f, { size = UDim2.new(1, -72, 0, 11), pos = UDim2.fromOffset(54, 31), kolor = hex("#1F0F29"), rog = 6, obrys = 0, z = 4 })
		local w = n("Frame", { Size = UDim2.fromScale(0, 1), BackgroundColor3 = kolor, ZIndex = 5 }, tor)
		U.rog(w, 6)
		return { f = f, t = t, w = w, s = n("UIScale", {}, f) }
	end
	e.ks = plakietka(24, "i_ksiega", hex("#C77BFF"))
	e.lic = plakietka(86, "i_koniczyna", hex("#7BE07A"))
	e.klik = n("TextButton", { Size = UDim2.fromScale(1, 1), Text = "", BackgroundTransparency = 1, ZIndex = 1, AutoButtonColor = false }, gui)
	e.klik.Activated:Connect(function() O.dotknij() end)
	e.siatka = n("Frame", { Size = UDim2.fromOffset(780, 340), Position = UDim2.fromScale(0.5, 0.47), AnchorPoint = Vector2.new(0.5, 0.5), ZIndex = 4 }, gui)
	n("UIGridLayout", { CellSize = UDim2.fromOffset(176, 160), CellPadding = UDim2.fromOffset(14, 14), HorizontalAlignment = Enum.HorizontalAlignment.Center, VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder }, e.siatka)
end
function O.dotknij() pomin = true end
local WSZYSTKIE = #D.kolejnosc * #D.odmiany
local function licznikKsiegi(ile: number, skok: boolean?)
	e.ks.t.Text = "INDEX " .. ile .. "/" .. WSZYSTKIE
	U.ruch(e.ks.w, 0.25, { Size = UDim2.fromScale(clamp(ile / WSZYSTKIE, 0.04, 1), 1) })
	if skok then e.ks.s.Scale = 1.3; U.ruch(e.ks.s, 0.25, { Scale = 1 }, Enum.EasingStyle.Back) end
end
local function licznikSzczescia(ile: number)
	local r = (ile - 1) % 10 + 1
	e.lic.t.Text = if r == 10 then "5x LUCK!" else "5x LUCK IN " .. (10 - r)
	U.ruch(e.lic.w, 0.25, { Size = UDim2.fromScale(r / 10, 1) })
	e.lic.s.Scale = if r >= 9 then 1.25 else 1.08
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
local kam = { poz = SC + V3(0, 8, 24), cel = SC + V3(0, 4.5, 0), pole = 50, obr = 0 }
local function kamera(dt)
	local a = kam.obr
	local d = kam.poz - SC
	local p = SC + V3(d.X * cos(a) + d.Z * sin(a), d.Y, -d.X * sin(a) + d.Z * cos(a))
	-- wąski ekran: patrzymy z trochę dalszej odległości
	local v = workspace.CurrentCamera.ViewportSize
	local asp = v.X / max(1, v.Y)
	return CFrame.lookAt(p, kam.cel), kam.pole * (if asp < 1.5 then 1.18 else 1)
end
local box -- { w, cf, id }
local function noweP(id: string, cf: CFrame, s: number?)
	local w = M.rzecz(id, s or 1, scena)
	return { w = w, cf = cf, id = id, k = w.kosci }
end
local function usunP(b) if b then M.zniszcz(b.w) end end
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
		b.k.Drzwi.t = ANG(0, -wygl(u) * 2, 0)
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

------------------------------------------------------------------ tablica szans
local STOPNIE = { 2, 4, 9, 25, 60, 150, 500, 2500, 10000, 100000, 1000000 }
local function kolorSzansy(x: number): Color3
	return if x < 5 then hex("#FFFFFF") elseif x < 20 then hex("#7BE07A") elseif x < 60 then hex("#4FB4FF") elseif x < 400 then hex("#C77BFF") elseif x < 5000 then hex("#FFC23D") elseif x < 80000 then hex("#FF5FA8") else hex("#FF9A2E")
end
local function tablica(x: number)
	e.znak.Position = UDim2.fromScale(0.5, ZN_Y)
	e.znak.Visible = true
	local lista = {}
	for _, s in STOPNIE do if s < x * 0.8 then table.insert(lista, s) end end
	table.insert(lista, x)
	local ile = #lista
	for i, s in lista do
		local ost = i == ile
		local txt = U.szansa(s)
		local roz = if #txt <= 7 then 98 elseif #txt <= 9 then 90 elseif #txt <= 11 then 76 else 62
		e.szansa.Text, e.szansa.TextSize = txt, roz
		e.szansa.Position = UDim2.fromOffset(0, floor(roz * 0.13)) -- litery tego pisma siedzą wysoko w wierszu
		local k = kolorSzansy(s)
		e.szansa.TextColor3 = k
		e.tab.UIStroke.Color = k
		e.znakS.Scale = 1.14 + i * 0.05
		U.ruch(e.znakS, 0.18, { Scale = 1 + i * 0.03 }, Enum.EasingStyle.Back)
		e.znak.Rotation = (rnd() - 0.5) * (4 + i * 2)
		U.ruch(e.znak, 0.2, { Rotation = 0 })
		Dz.graj("skok", { tempo = 0.75 + i * 0.13, co = 0, glosnosc = 0.8 })
		Kam.wstrzasnij(0.1 + i * 0.12, 0.14)
		e.sw.Color, e.sw.Brightness = k, 0.7 + i * 0.1
		if not ost then czekaj(if i < 3 then 0.16 else 0.16 + i * 0.045) end
	end
	-- chwila ciszy, zanim pokażemy kota
	czekaj(0.12 + ile * 0.05)
	return ile
end

------------------------------------------------------------------ kot wyskakuje
-- im rzadszy, tym większy na scenie (wysokość w studach, szerokie koty ogranicza druga lista)
local WYS = { 9, 9.3, 9.8, 10.5, 11.3, 12, 12.8 }
local SZER = { 12, 12.5, 13, 14, 15, 17, 21 }
local kot
local function schowajNapisy()
	e.znak.Visible, e.nazwa.Text, e.rzad.Text, e.umie.Text, e.now.Visible, e.x5.Text, e.dal.Visible = false, "", "", "", false, "", false
	e.jeszcze.b.Visible = false
	e.halo.ImageTransparency = 1
	for _, c in e.gwr:GetChildren() do if c:IsA("GuiObject") then c:Destroy() end end
end
local RZAD_POZ = UDim2.new(0.5, 0, 1, -112)
-- fajerwerki dookoła, dopóki stoi ten sam kot
local function fajerwerki(ile: number, przerwa: number)
	local ten = kot
	task.spawn(function()
		for i = 1, ile do
			if kot ~= ten or not O.trwa then return end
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
local function pokazKota(x, b, stop: number)
	local k = D.koty[x.kot]
	local r = D.rzadkosci[k.rzadkosc]
	local kol = if k.rzadkosc == "secret" then hex("#FF9A2E") else hex(r.kolor)
	local rzadki = x.szansa >= 60
	local wielki = r.stopien >= 4 or x.szansa >= 400 -- wielkie wejście: najpierw słowo na cały ekran, potem kot z nieba
	if rzadki then
		-- wszystko staje, tablica znika, potem wybucha kolorem
		H.pasy(70, 0.2)
		Dz.graj("cisza")
		U.ruch(e.znakS, 0.16, { Scale = 0 })
		ruch(0.5 + min(0.9, stop * 0.075), function(u) kam.pole = 50 - 13 * wygl(u); e.blask.ImageTransparency = 0.25 + u * 0.6; e.tlo.BackgroundColor3 = Color3.new(1, 1, 1):Lerp(hex("#3A2147"), u) end)
	end
	e.tlo.BackgroundColor3 = Color3.new(1, 1, 1)
	H.blysk(if rzadki then kol else Color3.new(1, 1, 1), if rzadki then 0.6 else 0.3, if rzadki then 1 else 0.7)
	Kam.wstrzasnij(0.8 + stop * 0.25, 0.4)
	Kam.kop(5 + stop)
	E.pyl("wybuch", SC + V3(0, 5, 0), { skala = 1.2 + stop * 0.12, kolor = kol })
	E.pyl("fala", SC + V3(0, 0.6, 0), { skala = 1.2 + stop * 0.15, kolor = kol })
	if rzadki then E.pyl("gwiazdozbior", SC + V3(0, 6, 0), { kolor = kol, skala = 1.2 }); E.pyl("swiatlo", SC + V3(0, 6, 0), { skala = 1.6, kolor = kol }) end
	Dz.graj(if x.szansa >= 5000 then "fanfara4" elseif x.szansa >= 400 then "fanfara3" elseif x.szansa >= 20 then "fanfara2" else "fanfara1")
	e.tloG.Color = ColorSequence.new(kol, U.ciemniej(kol, 0.55))
	if kot then kot:zniszcz(); kot = nil end
	if b then usunP(b); box = nil end
	-- poświata w kolorze rzadkości, mocniejsza przy rzadszych
	e.halo.ImageColor3 = if x.war == 2 then hex("#FFE27A") else kol:Lerp(Color3.new(1, 1, 1), 0.35)
	e.halo.ImageTransparency = 0.72 - r.stopien * 0.08
	e.haloS.Scale = 0.2
	U.ruch(e.haloS, 0.45, { Scale = 0.72 + r.stopien * 0.045 }, Enum.EasingStyle.Back)
	if wielki then
		e.rzad.Text, e.rzad.TextColor3 = (if x.war > 1 then D.odmiany[x.war].nazwa .. " " else "") .. r.nazwa .. "!", kol
		e.rzad.Position = UDim2.fromScale(0.5, 0.45)
		local w = min(3.4, 1000 / (26 * #e.rzad.Text)) -- długie słowa mieszczą się na ekranie
		e.rzadS.Scale = w * 1.7
		U.ruch(e.rzadS, 0.2, { Scale = w }, Enum.EasingStyle.Back)
		Dz.graj("stempel", { tempo = 0.7 })
		ruch(0.62, function(u, dt) e.rzad.Rotation = sin(u * 34) * 3 * (1 - u); kam.pole = 37 + 8 * wygl(u) end)
		e.rzad.Rotation = 0
	end
	kot = Kot.nowy(x.kot, { war = x.war, skala = 2, rodzic = scena, klip = "idle" })
	local wys, szer = kot:granice()
	kot.docel = min(WYS[r.stopien] / wys, SZER[r.stopien] / szer)
	kot:klip(if wielki then "spadanie" else "skok", { od = 1 })
	Dz.graj("miau", { tempo = if (k.skala or 1) > 1.2 then 0.72 else 0.95 + rnd() * 0.25 })
	local t0, ob, lad = teraz, pi, false
	local lot = if wielki then 0.42 else 0.62
	local kat = if wielki then 0.6 elseif rzadki then 0.35 else 0
	kolejka.kot = function(dt)
		if not kot then return end
		local t = teraz - t0
		local y, m
		if t < lot then
			local u = t / lot
			if wielki then
				y, m, ob = 30 * (1 - u * u), 1, pi
			else
				y, m = sin(u * pi) * 7 + (1 - u) * 3, min(1, u * 2.4)
				ob = pi + (1 - u) * 6.28 * 2
			end
		else
			y, m = 0, 1
			ob = pi + sin((t - lot) * 0.9) * 0.42
			if not lad then
				lad = true
				kot:klip("wiwat")
				E.pyl("kurz", SC + V3(0, 0.4, 0), { skala = if wielki then 2.6 else 1.6 })
				Kam.wstrzasnij(if wielki then 2 else 0.5, if wielki then 0.5 else 0.2)
				Dz.graj("laduj")
				if wielki then
					Dz.graj("bum", { tempo = 0.8 })
					E.pyl("fala", SC + V3(0, 0.6, 0), { skala = 2.2, kolor = kol })
					E.pyl("wybuch", SC + V3(0, 1, 0), { skala = 1.6, kolor = kol })
				end
			end
			-- lądowanie: przysiad i sprężynka
			local q = t - lot
			if q < 0.5 then m = 1 + sin(q * 20) * exp(-q * 9) * -0.16 end
		end
		if kot.podbicie then
			local q = teraz - kot.podbicie
			if q < 0.7 then m *= 1 + sin(min(1, q / 0.16) * pi / 2) * exp(-q * 5) * 0.45 end
		end
		kot:skaluj(m * kot.docel)
		kot:krok(dt, CF(SC + V3(0, y, 0)) * ANG(0, ob, 0))
		-- kamera okrąża rzadkiego kota i wraca na przód
		local a = min(1, t / 1.5)
		kam.obr = kat * (1 - a) ^ 3 + sin(t * 0.55) * 0.06
		if x.war == 2 and rnd() < dt * 6 then E.pyl("zloto", SC + V3((rnd() - 0.5) * 6, 2 + rnd() * 6, 2)) end
		if x.war == 3 then e.halo.ImageColor3 = Color3.fromHSV(teraz * 0.35 % 1, 0.5, 1) end
	end
	kam.cel = SC + V3(0, 4.7, 0)
	local p0 = kam.pole
	ruch(0.4, function(u) kam.pole = p0 + (54 - p0) * wygl(u) end)
	if wielki then
		U.ruch(e.rzad, 0.24, { Position = RZAD_POZ })
		U.ruch(e.rzadS, 0.24, { Scale = 1 })
		czekaj(0.1)
	end
	if rzadki then H.pasy(0, 0.4) end
	-- tablica z szansą wraca mała, nad głową kota
	e.znak.Position = UDim2.fromScale(0.5, 0.078)
	U.ruch(e.znakS, 0.22, { Scale = 0.62 }, Enum.EasingStyle.Back)
	e.nazwa.Text = (if x.war > 1 then D.odmiany[x.war].nazwa .. " " else "") .. string.upper(k.nazwa)
	e.nazwa.TextColor3 = if x.war == 2 then K.zolty elseif x.war == 3 then hex("#FF9AC4") else K.bialy
	e.nazwaS.Scale = 2
	U.ruch(e.nazwaS, 0.2, { Scale = 1 }, Enum.EasingStyle.Back)
	Dz.graj("stempel")
	if x.szansa >= 150 then fajerwerki(if x.szansa >= 5000 then 26 elseif x.szansa >= 400 then 15 else 8, 0.17) end
	czekaj(0.16)
	e.rzad.Text, e.rzad.TextColor3, e.rzad.Position = r.nazwa, kol, RZAD_POZ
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
	if kot then kot:zniszcz(); kot = nil end
	if box then usunP(box); box = nil end
	for _, q in O.male or {} do usunP(q) end
	O.male = nil
	kolejka.kot = nil
	for _, c in e.siatka:GetChildren() do if c:IsA("GuiObject") then c:Destroy() end end
	schowajNapisy()
end
local function tlo(nr)
	local t = TLA[nr]
	e.tloG.Color = ColorSequence.new(hex(t[1]), hex(t[2]))
	e.podl.Color, e.podl2.Color = hex(t[3]), hex(t[4])
	Sc.pokaz(nr, SC, scena)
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
	if w.licznik then licznikSzczescia(w.licznik) end
end
local function jedno(w)
	local x = w.koty[1]
	local s = D.skrzynki[w.pudlo]
	tlo(w.pudlo)
	liczniki(w)
	box = noweP(s.id, CF(SC + V3(0, 90, 0)), if s.id == "karton" then 1.15 elseif s.id == "sejf" then 0.92 else 1.05)
	WEJSCIE[s.id](box)
	if x.x5 then e.x5.Text = "10th BOX: 5x LUCK!"; Dz.graj("szczescie"); E.pyl("leczenie", SC + V3(0, 7, 1), { skala = 1.8, ile = 3 }) end
	local st = tablica(x.szansa)
	OTWARCIE[s.id](box, st)
	e.x5.Text = ""
	pokazKota(x, box, st)
end
-- wiele pudeł naraz: rządek, seria wybuchów, karty, a na koniec najrzadszy kot osobno
local function wiele(w)
	local s = D.skrzynki[w.pudlo]
	tlo(w.pudlo)
	liczniki(w)
	local ile = #w.koty
	local szer = min(4, ile)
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
	for i, x in w.koty do
		local b = O.male[i]
		local k = D.koty[x.kot]
		local kol = if k.rzadkosc == "secret" then hex("#FF9A2E") else hex(D.rzadkosci[k.rzadkosc].kolor)
		E.pyl("wybuch", b.cf.Position + V3(0, 3, 0), { skala = 0.8, kolor = kol })
		Kam.wstrzasnij(if x.szansa >= 60 then 1.2 else 0.35, if x.szansa >= 60 then 0.3 else 0.12)
		if x.szansa >= 60 then H.blysk(kol, 0.35, 0.6); Dz.graj("fanfara2") end
		Dz.graj("pop", { co = 0, tempo = 0.8 + i * 0.07 })
		usunP(b)
		O.male[i] = nil
		local f = U.kartaKota(e.siatka, x.kot, { size = UDim2.new(), war = x.war, gw = x.gw, podpis = U.szansa(x.szansa), podpisRoz = 24, podpisKolor = kolorSzansy(x.szansa), nazwaRoz = 18, z = 5 })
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
	O.male = nil
	local x = w.koty[naj]
	if x.szansa >= 60 or (x.nowy and x.szansa >= 16) then
		-- najlepszy dostaje własną scenę
		czekaj(0.7)
		e.siatka.Visible = false
		kam.poz = SC + V3(0, 7.5, 23)
		local st = tablica(x.szansa)
		O.ksiega = nil
		pokazKota(x, nil, st)
	end
end
-- o: auto (kolejne same), nr, ile, po (funkcja po zamknięciu), pierwsze (bez „otwórz jeszcze raz”)
function O.pokaz(w, o)
	if O.trwa then return end
	o = o or {}
	O.trwa, O.auto = true, o.auto
	gui.Visible = true
	scena.Parent = workspace
	e.siatka.Visible = true
	e.stop.b.Visible = o.auto == true
	if O.naStart then O.naStart() end
	Kam.ustaw("scena", kamera)
	schowajNapisy()
	while w do
		szybko, pomin, jeszcze = o.auto == true, false, false
		sprzataj()
		e.siatka.Visible = true
		local ok, blad = pcall(if #w.koty > 1 then wiele else jedno, w)
		if not ok then warn("[otwieranie]", blad) end
		pomin = false
		if not O.auto then
			task.wait(0.35)
			local cena = not o.pierwsze and O.mozna and O.mozna(o.nr, o.ile)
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
	if box then M.ustaw(box.w, box.cf * TYL) end
	if O.male then for _, b in O.male do M.ustaw(b.w, b.cf * TYL) end end
	if kolejka.kot then kolejka.kot(dt) end
	e.pro.Rotation = teraz * 14
	e.halo.Rotation = teraz * 22
	if e.dal.Visible then e.dal.TextTransparency = 0.25 + 0.25 * sin(teraz * 5) end
end
function O.buduj()
	budujScene()
	budujGui()
end
O.klatki = klatki
O.SC = SC
return O
