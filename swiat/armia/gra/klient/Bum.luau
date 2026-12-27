--!nonstrict
-- Kocia armia: „bum” odsłony. Ciemność przed wybuchem, słup światła, sylwetka kota, pierścienie i smugi na ekranie, armatki konfetti i popis każdego kota.
-- Wszystko bierze jedną liczbę t = 1..7: im rzadszy kot, tym więcej dzieje się naraz.
local U = require(script.Parent.Ui)
local H = require(script.Parent.Hud)
local M = require(script.Parent.Modele)
local E = require(script.Parent.Efekty)
local Kam = require(script.Parent.Kamera)
local Dz = require(script.Parent.Dzwiek)
local Zas = require(script.Parent.Zasoby) :: any
local B = {}
local V3, CF, ANG = Vector3.new, CFrame.new, CFrame.Angles
local sin, cos, pi, max, min, clamp, floor, rnd, exp, abs = math.sin, math.cos, math.pi, math.max, math.min, math.clamp, math.floor, math.random, math.exp, math.abs
local hex, n = U.hex, U.n
local BIEL, CIEN = Color3.new(1, 1, 1), hex("#120818")
local SRODEK = Vector2.new(0.5, 0.5)
local SC: Vector3, scena: Instance
local e = {}
local barwy -- ColorCorrectionEffect: ciemność przed wybuchem i błysk po nim
local st = { ciemno = 0, blysk = 0, ramka = 0, ramkaC = 0, bije = 0, t = 0, deszcz = 0, dK = nil :: Color3?, dT = false }
local slup -- { a, b, r, cel, kon, t }
local SWIETO = { "#FF5A7A", "#FFD23F", "#4FD4FF", "#7BE07A", "#C77BFF", "#FF9A2E" }

------------------------------------------------------------------ ekran: pierścienie, smugi, ramka, noc z oczami
local PIER, SMUG, R = 5, 34, 780
function B.buduj(gui, sc: Instance, S: Vector3)
	scena, SC = sc, S
	barwy = Instance.new("ColorCorrectionEffect")
	barwy.Name, barwy.Enabled = "ArmiaBum", false
	barwy.Parent = game:GetService("Lighting")
	e.pier, e.pi = {}, 0
	for i = 1, PIER do
		local f = n("Frame", { Size = UDim2.fromOffset(10, 10), AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.5), BackgroundTransparency = 1, Visible = false, ZIndex = 3 }, gui)
		n("UICorner", { CornerRadius = UDim.new(1, 0) }, f)
		e.pier[i] = { f = f, s = n("UIStroke", { Thickness = 20, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, f) }
	end
	-- smugi prędkości: cienkie paski od brzegu ekranu do środka
	e.smugi = n("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false, ZIndex = 2 }, gui)
	e.sm = {}
	for i = 1, SMUG do
		local o = n("Frame", { Size = UDim2.fromOffset(4 + (i * 7 % 5) * 3, R * 2), AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.5), BackgroundTransparency = 1, Rotation = i / SMUG * 360 + (i * 13 % 7), ZIndex = 2 }, e.smugi)
		local p = n("Frame", { Size = UDim2.new(1, 0, 0, 300), BackgroundColor3 = BIEL, ZIndex = 2 }, o)
		n("UIGradient", { Rotation = 90, Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.55, 0.25), NumberSequenceKeypoint.new(1, 1) }) }, p)
		e.sm[i] = { p = p, r = 250 + (i * 37 % 90) }
	end
	-- ramka: kolor rzadkości wchodzi od krawędzi ekranu i bije jak serce
	e.ramka = n("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false, ZIndex = 2 }, gui)
	e.rm = {}
	for i, q in { { UDim2.fromScale(1, 0.3), UDim2.fromScale(0, 0), 90 }, { UDim2.fromScale(1, 0.3), UDim2.fromScale(0, 0.7), -90 }, { UDim2.fromScale(0.2, 1), UDim2.fromScale(0, 0), 0 }, { UDim2.fromScale(0.2, 1), UDim2.fromScale(0.8, 0), 180 } } do
		local f = n("Frame", { Size = q[1], Position = q[2], BackgroundColor3 = BIEL, ZIndex = 2 }, e.ramka)
		e.rm[i] = { f = f, g = n("UIGradient", { Rotation = q[3] }, f) }
	end
	-- zasłona ma własny ekran, żeby zakryć też przyciski domu
	local zg = U.ekran("ArmiaZaslona", 22, true)
	local zf = n("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = BIEL, Visible = false, ZIndex = 1 }, zg)
	local zl = n("ImageLabel", { Size = UDim2.fromOffset(230, 230), AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.5), Image = Zas.cz.lapa, BackgroundTransparency = 1, ZIndex = 2 }, zf)
	e.zas = { f = zf, l = zl, s = n("UIScale", {}, zl) }
	-- noc: czarny ekran i dwoje żółtych oczu, znak każdego pudła z kotem
	e.noc = n("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = hex("#0A0410"), BackgroundTransparency = 1, Visible = false, ZIndex = 8 }, gui)
	e.oczy = n("Frame", { Size = UDim2.fromOffset(300, 150), AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.46), BackgroundTransparency = 1, ZIndex = 9 }, e.noc)
	e.oko = {}
	for i = 1, 2 do
		local o = n("Frame", { Size = UDim2.fromOffset(104, 132), AnchorPoint = SRODEK, Position = UDim2.new(0.5, if i == 1 then -82 else 82, 0.5, 0), BackgroundColor3 = hex("#FFF3A0"), ZIndex = 9 }, e.oczy)
		n("UICorner", { CornerRadius = UDim.new(1, 0) }, o)
		n("UIStroke", { Thickness = 14, Color = hex("#FFD23F"), Transparency = 0.72, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, o)
		local z = n("Frame", { Size = UDim2.fromScale(0.3, 0.72), AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.5), BackgroundColor3 = hex("#140A1E"), ZIndex = 10 }, o)
		n("UICorner", { CornerRadius = UDim.new(1, 0) }, z)
		e.oko[i] = { o = o, z = z }
	end
end
-- zasłona przy wejściu na scenę: kolor zakrywa ekran, łapa podskakuje i wszystko odjeżdża. Za pierwszym razem dłużej, bo scena dopiero się wczytuje
function B.zaslona(kolor: Color3, pierwszy: boolean)
	local z = e.zas
	z.f.BackgroundColor3, z.f.BackgroundTransparency, z.f.Visible = kolor, 0, true
	z.l.ImageTransparency, z.s.Scale, z.l.Rotation = 0, 0.4, -16
	U.ruch(z.s, 0.24, { Scale = 1 }, Enum.EasingStyle.Back)
	U.ruch(z.l, 0.3, { Rotation = 8 })
	z.nr = (z.nr or 0) + 1
	local ja = z.nr
	task.delay(if pierwszy then 0.55 else 0.16, function()
		if ja ~= z.nr then return end
		U.ruch(z.s, 0.26, { Scale = 3.4 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		U.ruch(z.l, 0.24, { ImageTransparency = 1 })
		U.ruch(z.f, 0.3, { BackgroundTransparency = 1 })
		task.wait(0.32)
		if ja == z.nr then z.f.Visible = false end
	end)
end
function B.pierscien(kolor: Color3, o)
	o = o or {}
	local function rusz()
		e.pi = e.pi % PIER + 1
		local q = e.pier[e.pi]
		q.f.Position = UDim2.fromScale(0.5, o.y or 0.5)
		q.f.Size, q.s.Thickness, q.s.Transparency, q.s.Color = UDim2.fromOffset(o.od or 60, o.od or 60), o.gr or 34, 0.05, kolor
		q.f.Visible = true
		local cz = o.czas or 0.5
		U.ruch(q.f, cz, { Size = UDim2.fromOffset(o.do_ or 1500, o.do_ or 1500) }, Enum.EasingStyle.Quart)
		U.ruch(q.s, cz, { Thickness = 2, Transparency = 1 }, Enum.EasingStyle.Quad)
	end
	if o.op then task.delay(o.op, rusz) else rusz() end
end
function B.smugi(kolor: Color3, czas: number?)
	st.smT, st.smC = 0, czas or 0.4
	for i, q in e.sm do q.p.BackgroundColor3 = if i % 2 == 0 then BIEL else kolor end
	e.smugi.Visible = true
end
-- sila 0..1; bije = uderzenia serca na sekundę
function B.ramka(kolor: Color3?, sila: number, bije: number?)
	if kolor then for _, q in e.rm do q.f.BackgroundColor3 = kolor end end
	st.ramkaC, st.bije = sila, bije or 0
end
function B.ciemno(u: number) st.ciemno = u end
function B.noc(u: number)
	e.noc.Visible = u > 0
	e.noc.BackgroundTransparency = 1 - u
end
-- otw 0..1 jak szeroko, x -1..1 dokąd patrzą
function B.oczy(otw: number, x: number, skala: number?)
	e.oczy.Visible = otw > 0.02
	local s = skala or 1
	for i, q in e.oko do
		q.o.Position = UDim2.new(0.5, (if i == 1 then -82 else 82) * s, 0.5, 0)
		q.o.Size = UDim2.fromOffset(104 * s, 132 * s * max(0.03, otw))
		q.z.Position = UDim2.fromScale(0.5 + x * 0.24, 0.5)
	end
end

------------------------------------------------------------------ scena: słup światła, sylwetka, konfetti, pękające pudło
-- słup stoi tuż za kotem, więc sylwetka jest cała widoczna na jego tle
function B.slup(kolor: Color3, r: number)
	B.bezSlupa()
	local a, b = M.krag(1, 70, kolor, scena), M.krag(1, 70, BIEL, scena)
	a.Material, b.Material, a.Transparency, b.Transparency = Enum.Material.Neon, Enum.Material.Neon, 0.35, 0.12
	slup = { a = a, b = b, r = 0.05, cel = r, v = 0, z = 0, t = 0 }
end
function B.slupNa(r: number, zgas: boolean?) if slup then slup.cel, slup.zgas = r, zgas end end
function B.bezSlupa() if slup then slup.a:Destroy(); slup.b:Destroy(); slup = nil end end
-- kot jako czarny kształt z obrysem w kolorze rzadkości
function B.cien(kot, kolor: Color3?)
	if kolor then
		for _, c in kot.cz do
			local sa: any = c.p:FindFirstChildOfClass("SurfaceAppearance")
			if sa then
				if c.sa0 == nil then c.sa0, c.saT = sa.Color, M.teczowe[sa] end
				M.teczowe[sa] = nil
				sa.Color = CIEN
			end
		end
		local h = Instance.new("Highlight")
		h.FillColor, h.FillTransparency, h.OutlineColor, h.OutlineTransparency, h.DepthMode = CIEN, 0, kolor:Lerp(BIEL, 0.45), 0, Enum.HighlightDepthMode.Occluded
		h.Parent = kot.folder
		kot.obrys = h
	else
		for _, c in kot.cz do
			local sa: any = c.p:FindFirstChildOfClass("SurfaceAppearance")
			if sa and c.sa0 then sa.Color = c.sa0; if c.saT then M.teczowe[sa] = c.saT end; c.sa0 = nil end
		end
		local h = kot.obrys
		if h then
			kot.obrys = nil
			h.FillColor = BIEL
			U.ruch(h, 0.35, { FillTransparency = 1, OutlineTransparency = 1 })
			game:GetService("Debris"):AddItem(h, 0.5)
		end
	end
end
-- armatki z obu stron sceny. kolor = jedna barwa (złoty kot), bez koloru wszystkie barwy święta
function B.konfetti(ile: number, kolor: Color3?)
	for i = 1, ile do
		for _, s in { -1, 1 } do
			local k = if kolor then (if (i + s) % 3 == 0 then BIEL else kolor) else hex(SWIETO[(i * 2 + (if s > 0 then 1 else 0)) % #SWIETO + 1])
			task.delay((i - 1) * 0.07, E.pyl, "konfetti", SC + V3(s * (14 + i * 0.4), 0.5, 1 + i * 0.6), { kier = V3(-s * (0.35 + i * 0.09), 1, -0.12), skala = 1.5, ile = 1.6, kolor = k })
		end
	end
end
-- pudło rozrywa się na części
function B.pekniecie(b, sila: number)
	for _, c in b.w.cz do
		if c.p.Transparency < 1 and c.p.Parent then
			local od = c.p.Position - (SC + V3(0, 2, 0))
			local x = if abs(od.X) > 0.6 then od.X else (rnd() - 0.5) * 6
			E.odlamek({ { p = c.p, off = CFrame.identity } }, c.p.CFrame, {
				v = V3(x * (3 + rnd() * 3) + (rnd() - 0.5) * 16, 20 + rnd() * 16 + sila * 3, -6 - rnd() * 16), av = V3(rnd() * 12 - 6, rnd() * 10 - 5, rnd() * 12 - 6),
				czas = 0.9 + rnd() * 0.4, ziemia = SC.Y + 0.4, zmniejsz = true,
			})
		else
			c.p:Destroy()
		end
	end
	table.clear(b.w.cz)
end
-- spadające gwiazdki przez kilka sekund; tecza = zmieniają barwę
function B.deszcz(czas: number, kolor: Color3?, tecza: boolean?) st.deszcz, st.dK, st.dT = czas, kolor, tecza == true end

------------------------------------------------------------------ BUM
function B.bum(kolor: Color3, t: number, o)
	o = o or {}
	local poz = o.poz or (SC + V3(0, 5, 0))
	H.blysk(if t >= 3 then kolor:Lerp(BIEL, 0.25) else BIEL, 0.26 + t * 0.06, min(1, 0.62 + t * 0.07))
	st.ciemno, st.blysk = 0, min(1, 0.25 + t * 0.12)
	Kam.wstrzasnij(0.7 + t * 0.32, 0.3 + t * 0.05)
	Kam.kop(5 + t * 1.8)
	for i = 1, 1 + floor(t / 2) do B.pierscien(if i % 2 == 1 then BIEL else kolor, { op = if i > 1 then (i - 1) * 0.09 else nil, gr = 22 + t * 6, czas = 0.42 + t * 0.03, do_ = 1100 + t * 90, y = o.y }) end
	B.smugi(kolor, 0.24 + t * 0.045)
	E.pyl("wybuch", poz, { skala = 1.1 + t * 0.14, kolor = kolor })
	E.pyl("fala", SC + V3(0, 0.6, 0), { skala = 1.2 + t * 0.16, kolor = kolor })
	if t >= 2 then E.pyl("gwiazdozbior", poz + V3(0, 1, 0), { kolor = kolor, skala = 0.7 + t * 0.12, ile = 0.35 + t * 0.12 }) end
	if t >= 3 then E.pyl("swiatlo", poz, { skala = 1.1 + t * 0.12, kolor = kolor }) end
	if t >= 4 then
		task.delay(0.12, E.pyl, "fala", SC + V3(0, 0.8, 0), { skala = 2.2, kolor = BIEL })
		E.pyl("lawa", SC + V3(0, 1, -2), { skala = 0.8, ile = 0.8, kolor = kolor:Lerp(BIEL, 0.4) })
	end
	Dz.graj("bum", { tempo = 1.2 - t * 0.09, glosnosc = 0.55 + t * 0.12, co = 0 })
	if t >= 5 then Dz.graj("runiecie", { tempo = 0.8, glosnosc = 0.8 }) end
	if t >= 6 then task.delay(0.25, Dz.graj, "tlum", { glosnosc = 1.1 }) end
end

------------------------------------------------------------------ popis: każdy kot pokazuje, co potrafi
-- { rodzaj, efekt, kolor, dźwięk, napis }
local POPIS = {
	box = { "skok", "kurz", nil, "drewno" }, loaf = { "drzemka" }, sock = { "wir", "kurz", nil, "wiatr" }, bucket = { "cios", "trafienie", "#DCE6F2", "sejf", "BONK!" }, yarn = { "wir", "konfetti", "#FF8FB8", "boing" },
	cone = { "skok", "fala", "#FF9A3D", "boing" }, plane = { "petla", "gwiazdki", "#FFFFFF", "wiatr" }, chef = { "czar", "leczenie", nil, "tost" }, umbrella = { "wir", "woda", nil, "woda" }, sushi = { "skok", "fala", "#FF8A6B", "runiecie" },
	cactus = { "skok", "trafienie", "#7BE07A", "pop" }, banana = { "wir", "gwiazdki", "#FFE46B", "boing" }, ninja = { "znika", "dym", nil, "pop" }, disco = { "wir", "konfetti", "*", "pozytywka" }, rocket = { "petla", "ogien", nil, "wyslij" },
	knight = { "cios", "pazur", "#CFE6FF", "sejf" }, wizard = { "czar", "magia", nil, "szczescie" }, long = { "skok", "fala", "#D8C6FF", "boing" }, astro = { "skok", "gwiazdozbior", "#CFE6FF", "runiecie" }, volcano = { "skok", "lawa", nil, "erupcja" },
	towel = { "wir", "mydlo", nil, "lapa" }, snorkel = { "skok", "banki", nil, "plusk" }, mermaid = { "czar", "woda", "#7FE3FF", "pozytywka" }, shark = { "cios", "pazur", "#8FD0FF", "ryk", "CHOMP!" }, triton = { "czar", "woda", nil, "plusk" },
	ghost = { "znika", "dym", "#D9E6FF", "szal" }, dragon = { "cios", "ogien", nil, "ryk" }, angel = { "petla", "swiatlo", "#FFF3B0", "aniol" }, galaxy = { "czar", "gwiazdozbior", "#B58CFF", "kosmos" }, blackhole = { "czar", "ssanie", "#8A5CFF", "dziura" },
	nurse = { "czar", "leczenie", nil, "aniol" }, boxer = { "cios", "trafienie", "#FF6B7C", "lup", "KNOCKOUT!" }, splash = { "cios", "woda", nil, "woda", "SPLASH!" }, queen = { "czar", "zloto", "#FFD23D", "fanfara1" },
	spa = { "czar", "para", "#CFFFE0", "aniol" }, alien = { "cios", "magia", "#9CFF6B", "laser", "ZAP!" }, chili = { "cios", "ogien", nil, "ogien", "HOT!" },
	frog = { "skok", "woda", "#8CDB5E", "plusk" }, bee = { "petla", "krople", "#FFC83D", "wiatr" }, mush = { "czar", "para", "#E9C8FF", "szelest" }, sunflower = { "czar", "swiatlo", "#FFE46B", "aniol" }, scarecrow = { "wir", "kurz", "#FFD98A", "szelest" }, unicorn = { "petla", "gwiazdozbior", "*", "fanfara1" },
	skeleton = { "cios", "kurz", "#FFF9EC", "drewno", "SPOOKY!" }, mummy = { "wir", "kurz", "#FFF3D6", "szelest" }, doctor = { "czar", "leczenie", nil, "klik2" }, robot = { "cios", "magia", "#5CE8FF", "laser", "BEEP!" }, vampire = { "znika", "dym", "#7A2E5E", "strach" }, pharaoh = { "czar", "zloto", "#FFD23D", "stempel" },
	taco = { "skok", "kurz", "#FFC56B", "skorupa" }, donut = { "wir", "konfetti", "#FF9AC4", "boing" }, pizza = { "cios", "ogien", nil, "ogien" }, cake = { "czar", "konfetti", "*", "fanfara1" }, tuna = { "skok", "zloto", "#FFC23D", "kasa" },
}
local DLUGO = { skok = 0.95, drzemka = 1.5, wir = 0.8, petla = 1, znika = 0.9, czar = 1, cios = 0.8 }
function B.popis(kot, wys: number)
	local p = POPIS[kot.id]
	if not p then return end
	kot.popis = { p = p, t = 0, czas = DLUGO[p[1]], wys = wys, k = 0 }
	if p[1] == "czar" then kot:klip("czar", { odNowa = true }) elseif p[1] == "cios" then kot:klip("atak", { odNowa = true, pred = 1.1 }) elseif p[1] == "wir" or p[1] == "petla" then kot:klip("skok", { odNowa = true, pred = 0.8 }) elseif p[1] == "drzemka" then kot:klip("idle") end
end
local function efekt(p, poz: Vector3, o)
	local k = p[3]
	o = o or {}
	if k == "*" then
		for i = 1, 3 do E.pyl(p[2], poz, { skala = (o.skala or 1) * 1.2, kolor = hex(SWIETO[rnd(#SWIETO)]), kier = o.kier, ile = o.ile }) end
	else
		E.pyl(p[2], poz, { skala = o.skala or 1, kolor = if k then hex(k) else nil, kier = o.kier, ile = o.ile })
	end
end
-- zwraca przesunięcie kota i mnożnik wielkości
function B.popisKrok(kot, dt: number): (CFrame, number)
	local q = kot.popis
	if not q then return CFrame.identity, 1 end
	q.t += dt
	local p, rodz, h = q.p, q.p[1], q.wys
	local u = min(1, q.t / q.czas)
	local function raz(kiedy: number, nr: number, fn) if u >= kiedy and q.k < nr then q.k = nr; fn() end end
	local off, m = CFrame.identity, 1
	if rodz == "skok" then
		local v = clamp((u - 0.12) / 0.55, 0, 1)
		off = CF(0, sin(v * pi) * 4.6, 0)
		if u < 0.12 then m = 1 - u * 1.1 end
		raz(0.67, 1, function()
			efekt(p, SC + V3(0, 0.8, 1), { skala = 1.5, ile = 1.6 })
			E.pyl("kurz", SC + V3(0, 0.4, 0), { skala = 2 })
			Kam.wstrzasnij(1.1, 0.25)
			Dz.graj(p[4], { co = 0 })
		end)
		if u > 0.67 then m = 1 - sin((u - 0.67) / 0.33 * pi) * 0.12 end
	elseif rodz == "wir" then
		local v = 1 - (1 - u) ^ 2
		off = CF(0, sin(u * pi) * 1.4, 0) * ANG(0, v * pi * 6, 0)
		raz(0.02, 1, function() Dz.graj(p[4], { co = 0 }) end)
		for i = 1, 3 do raz(0.12 + i * 0.2, i + 1, function() efekt(p, SC + V3(0, h * 0.45, 1), { skala = 1.1, ile = 1.2 }) end) end
	elseif rodz == "petla" then
		local a = u * u * (3 - 2 * u) * pi * 2
		off = CF(sin(a) * 4.5, (1 - cos(a)) * 2.4 + sin(u * pi) * 1.5, 0) * CF(0, h / 2, 0) * ANG(0, 0, -a) * CF(0, -h / 2, 0)
		raz(0.02, 1, function() Dz.graj(p[4], { co = 0 }) end)
		for i = 1, 5 do raz(0.08 + i * 0.14, i + 1, function() efekt(p, SC + off.Position + V3(0, h * 0.35, -0.5), { skala = 0.8, ile = 0.6, kier = V3(0, -1, 0) }) end) end
	elseif rodz == "znika" then
		m = if u < 0.18 then 1 - u / 0.18 elseif u < 0.55 then 0 else min(1, (u - 0.55) / 0.15)
		off = ANG(0, if u > 0.5 then (1 - u) * 8 else 0, 0)
		raz(0.12, 1, function() E.pyl(p[2], SC + V3(0, h * 0.4, 1), { skala = 1.6, ile = 1.3 }); Dz.graj(p[4], { co = 0 }) end)
		raz(0.55, 2, function() E.pyl("pop", SC + V3(0, h * 0.4, 1), { skala = 1.8, ile = 2 }); Dz.graj("pop", { co = 0, tempo = 1.3 }); Kam.wstrzasnij(0.6, 0.2) end)
	elseif rodz == "drzemka" then
		kot.zamknij = u < 0.92
		off = CF(0, -0.1 * abs(sin(u * pi * 3)), 0)
		m = 1 + sin(u * pi * 6) * 0.02
		for i = 1, 3 do raz(i * 0.24 - 0.14, i, function() E.napis(SC + V3(3.2, h * 0.85 + 0.4, 2), "Z", { kolor = hex("#BFE3FF"), wielkosc = 40 + i * 14, czas = 1.1, wznos = 5 }) end) end
	elseif rodz == "czar" then
		off = CF(0, sin(u * pi) * 0.8, 0)
		for i = 1, 2 do
			raz(0.15 + i * 0.22, i, function()
				efekt(p, SC + V3(0, h * 0.55, 1), { skala = 1.5, ile = 1.5 })
				if i == 1 then Dz.graj(p[4], { co = 0 }); Kam.wstrzasnij(0.8, 0.3) end
			end)
		end
	elseif rodz == "cios" then
		off = CF(0, 0, sin(min(1, u * 1.6) * pi) * -1.6) -- krok w stronę kamery (przód kota to −Z)
		raz(0.28, 1, function()
			efekt(p, SC + V3(0, h * 0.5, 3.4), { skala = 1.6, ile = 1.3, kier = V3(0, 0.25, 1) })
			Dz.graj(p[4], { co = 0 })
			Kam.wstrzasnij(0.9, 0.2)
			if p[5] then E.napis(SC + V3(3.5, h * 0.8, 4), p[5], { kolor = hex("#FFE46B"), wielkosc = 74, czas = 0.9 }) end
		end)
	end
	if u >= 1 then
		kot.popis, kot.zamknij = nil, false
		kot:klip("wiwat")
	end
	return off, m
end

------------------------------------------------------------------ krok i sprzątanie
function B.krok(dt: number)
	st.t += dt
	st.blysk *= exp(-6.5 * dt)
	if st.blysk < 0.01 then st.blysk = 0 end
	local c, b = st.ciemno, st.blysk
	barwy.Enabled = c > 0 or b > 0
	barwy.Brightness, barwy.Contrast, barwy.Saturation = -0.2 * c + 0.2 * b, 0.12 * c + 0.22 * b, -0.45 * c + 0.45 * b
	-- ramka dochodzi do zadanej siły i bije
	st.ramka += (st.ramkaC - st.ramka) * min(1, dt * 9)
	local rs = st.ramka
	if st.bije > 0 then rs *= 0.62 + 0.38 * max(0, sin(st.t * st.bije * pi * 2)) end
	e.ramka.Visible = rs > 0.01
	if rs > 0.01 then
		local tr = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1 - clamp(rs, 0, 1) * 0.85), NumberSequenceKeypoint.new(0.45, 1 - clamp(rs, 0, 1) * 0.28), NumberSequenceKeypoint.new(1, 1) })
		for _, q in e.rm do q.g.Transparency = tr end
	end
	if st.smT then
		st.smT += dt
		local u = min(1, st.smT / st.smC)
		for i, q in e.sm do
			local r0 = q.r + 260 * u + sin(st.t * 40 + i * 2.1) * 26
			q.p.Size = UDim2.new(1, 0, 0, max(0, R - r0) * (1 - u * u * 0.6))
			q.p.BackgroundTransparency = u * u
		end
		if u >= 1 then st.smT = nil; e.smugi.Visible = false end
	end
	if slup then
		local q = slup
		q.t += dt
		q.v += ((q.cel - q.r) * 190 - q.v * 15) * dt
		q.r = max(0.05, q.r + q.v * dt)
		local r = q.r * (1 + sin(q.t * 31) * 0.05)
		if q.zgas then q.z += dt * 2.6 end
		q.a.Size, q.b.Size = V3(r * 2, 70, r * 2), V3(r * 1.25, 70, r * 1.25)
		q.a.CFrame, q.b.CFrame = CF(SC + V3(0, 34.6, -5.5)), CF(SC + V3(0, 34.6, -5.3))
		q.a.Transparency, q.b.Transparency = min(1, 0.35 + q.z), min(1, 0.12 + q.z)
		if q.z >= 0.9 then B.bezSlupa() end
	end
	if st.deszcz > 0 then
		st.deszcz -= dt
		if rnd() < dt * 11 then E.pyl("gwiazdki", SC + V3((rnd() - 0.5) * 34, 15 + rnd() * 3, -4 + rnd() * 7), { skala = 1.5, ile = 1.4, kier = V3(0, -1, 0), kolor = if st.dT then Color3.fromHSV(rnd(), 0.5, 1) else st.dK }) end
	end
end
function B.czysc()
	st.ciemno, st.blysk, st.ramka, st.ramkaC, st.bije, st.smT, st.deszcz = 0, 0, 0, 0, 0, nil, 0
	B.bezSlupa()
	if e.noc then
		B.noc(0)
		e.ramka.Visible, e.smugi.Visible, barwy.Enabled = false, false, false
		for _, q in e.pier do q.f.Visible = false end
	end
end
return B
