--!native
--!optimize 2
-- SZKIC (nie jest częścią gry): „Epicki Atak” w stylu Candy Sky według arkusza Pawła z 24.12.2026.
-- Cały efekt jest funkcją czasu: `ustaw(t)` liczy każdy element od zera, dlatego ruch jest ciągły między klatkami,
-- zwolnienie niczego nie psuje, a pętla zamyka się bez skoku.

local AssetService = game:GetService("AssetService")
local Lighting = game:GetService("Lighting")

local Atak = {}
Atak.__index = Atak
Atak.DLUGOSC = 2.3 -- pełna pętla; sam atak trwa 1,2 s, potem gasną resztki

Atak.NAZWA, Atak.KOLEJNOSC = "Epicki Atak", 1 -- przycisk w odtwarzaczu
Atak.KAMERA = { Vector3.new(0.6, 6.8, 23), Vector3.new(0.6, 5, 0), 42 } -- miejsce, cel, kąt

local V3, CF = Vector3.new, CFrame.new
local sin, cos, abs, max, min, exp, pi, sqrt = math.sin, math.cos, math.abs, math.max, math.min, math.exp, math.pi, math.sqrt
local TAU = 2 * pi
local MIEKKA = "rbxasset://textures/particles/explosion01_implosion_main.dds"

local K = {
	magenta = Color3.fromRGB(255, 62, 208),
	roz = Color3.fromRGB(255, 140, 232),
	lawenda = Color3.fromRGB(196, 122, 255),
	cyjan = Color3.fromRGB(52, 205, 255),
	blekit = Color3.fromRGB(165, 228, 255),
	biel = Color3.fromRGB(255, 240, 253),
}

local BOHATER = V3(-9.5, 0, 0)
local CEL = V3(8.2, 1.1, 0.4)
local UDERZENIE = 0.80

---------------------------------------------------------------- krzywe
local function gladko(a, b, t)
	local x = math.clamp((t - a) / (b - a), 0, 1)
	return x * x * x * (x * (x * 6 - 15) + 10)
end
local function udzial(a, b, t) return math.clamp((t - a) / (b - a), 0, 1) end
local function wyjscie(x, p) return 1 - (1 - x) ^ (p or 4) end
local function sprezyscie(x)
	if x <= 0 then return 0 elseif x >= 1 then return 1 end
	return 1 + 2.4 * (x - 1) ^ 3 + 1.4 * (x - 1) ^ 2
end
local function mix(a, b, x) return a + (b - a) * x end
local function los(i, k)
	local x = sin(i * 127.1 + k * 311.7) * 43758.5453
	return x - math.floor(x)
end
-- Gładka krzywa przez klucze {czas, wartości…} (Hermite, ciągła prędkość).
local function klucze(tab, t, kol)
	local n = #tab
	if t <= tab[1][1] then return tab[1][kol] end
	if t >= tab[n][1] then return tab[n][kol] end
	local i = 1
	while tab[i + 1][1] < t do i += 1 end
	local function nach(j)
		if j <= 1 or j >= n then return 0 end
		local a = (tab[j][kol] - tab[j - 1][kol]) / (tab[j][1] - tab[j - 1][1])
		local b = (tab[j + 1][kol] - tab[j][kol]) / (tab[j + 1][1] - tab[j][1])
		if a * b <= 0 then return 0 end
		return 2 * a * b / (a + b) -- średnia harmoniczna: bez przestrzeleń
	end
	local h = tab[i + 1][1] - tab[i][1]
	local x = (t - tab[i][1]) / h
	local x2, x3 = x * x, x * x * x
	return (2 * x3 - 3 * x2 + 1) * tab[i][kol] + (x3 - 2 * x2 + x) * h * nach(i)
		+ (-2 * x3 + 3 * x2) * tab[i + 1][kol] + (x3 - x2) * h * nach(i + 1)
end

---------------------------------------------------------------- wstęgi i smugi (Beam)
local function nowyBeam(o, a0, a1, c0, c1, z, dysk)
	local b = Instance.new("Beam")
	b.Attachment0, b.Attachment1 = a0, a1
	b.FaceCamera = true
	b.LightEmission, b.LightInfluence = 1, 0
	b.Texture = MIEKKA
	b.TextureSpeed = 0
	if dysk then
		b.TextureMode, b.TextureLength = Enum.TextureMode.Stretch, 1
	else
		b.TextureMode, b.TextureLength = Enum.TextureMode.Wrap, 1000
		b:SetTextureOffset(0.5)
	end
	b.Color = ColorSequence.new(c0, c1)
	b.ZOffset = z or 0
	b.Enabled = false
	b.Parent = o
	return b
end
-- W Play przesunięcie tekstury ginie przy wyłączeniu wstęgi, więc ustawiamy je przy każdym włączeniu.
local function wlacz(b)
	if b.Enabled then return end
	b.Enabled = true
	if b.TextureMode == Enum.TextureMode.Wrap then b:SetTextureOffset(0.5) end
end
local function zaczep(o)
	local a = Instance.new("Attachment")
	a.Parent = o
	return a
end

-- Łańcuch krzywych Béziera ze wspólnymi stycznymi: gładka wstęga przez dowolną krzywą f(s).
local kameraPoz = V3(0.6, 6.8, 23)
local Wstega = {}
Wstega.__index = Wstega
function Wstega.nowa(o, n, warstwy, plaska)
	local w = setmetatable({ n = n, at = {}, warstwy = {}, plaska = plaska, wl = false }, Wstega)
	for i = 0, n do w.at[i] = zaczep(o) end
	for _, d in warstwy do
		local seg = {}
		for i = 1, n do
			local c0 = d.k0:Lerp(d.k1 or d.k0, (i - 1) / n)
			local c1 = d.k0:Lerp(d.k1 or d.k0, i / n)
			local b = nowyBeam(o, w.at[i - 1], w.at[i], c0, c1, d.z)
			b.Segments = 12
			b.FaceCamera = false -- szerokość liczymy sami, żeby sąsiednie odcinki stykały się bez klinów
			b.Brightness = d.j or 1
			seg[i] = b
		end
		table.insert(w.warstwy, { seg = seg, w = d.w, a = d.a or 1 })
	end
	return w
end
function Wstega:schowaj()
	if not self.wl then return end
	self.wl = false
	for _, d in self.warstwy do for _, b in d.seg do b.Enabled = false end end
end
-- f(s) → pozycja; g(s) → szerokość, krycie
function Wstega:pokaz(f, g)
	local n, e = self.n, 0.004
	local dl, sz, kr = {}, {}, {}
	local najw = 0
	for i = 0, n do
		local s = i / n
		local d = (f(s + e) - f(s - e)) / (2 * e)
		local m = d.Magnitude
		local x = if m > 1e-4 then d / m else Vector3.xAxis
		local y
		if self.plaska then
			y = Vector3.yAxis:Cross(x).Unit
		else
			y = (kameraPoz - f(s)):Cross(x)
			y = if y.Magnitude > 1e-3 then y.Unit else Vector3.yAxis
		end
		self.at[i].CFrame = CFrame.fromMatrix(f(s), x, y)
		dl[i] = m / (3 * n)
		sz[i], kr[i] = g(s)
		najw = max(najw, kr[i])
	end
	if najw < 0.004 then return self:schowaj() end
	self.wl = true
	for _, d in self.warstwy do
		for i, b in d.seg do
			local a0, a1 = min(1, kr[i - 1] * d.a), min(1, kr[i] * d.a)
			if a0 < 0.004 and a1 < 0.004 then
				b.Enabled = false
			else
				b.CurveSize0, b.CurveSize1 = dl[i - 1], dl[i]
				b.Width0, b.Width1 = sz[i - 1] * d.w, sz[i] * d.w
				b.Transparency = NumberSequence.new(1 - a0, 1 - a1)
				wlacz(b)
			end
		end
	end
end

local Smuga = {}
Smuga.__index = Smuga
function Smuga.nowa(o, c0, c1, z, dysk, jasnosc)
	local a0, a1 = zaczep(o), zaczep(o)
	local b = nowyBeam(o, a0, a1, c0, c1, z, dysk)
	b.Segments = 10
	b.Brightness = jasnosc or 1
	return setmetatable({ a0 = a0, a1 = a1, b = b }, Smuga)
end
function Smuga:schowaj() if self.b.Enabled then self.b.Enabled = false end end
-- d0, d1: prędkości na końcach (wygięcie toru)
function Smuga:pokaz(p0, p1, w0, w1, k0, k1, d0, d1)
	if (k0 < 0.004 and k1 < 0.004) or (p1 - p0).Magnitude < 0.01 then return self:schowaj() end
	local b = self.b
	if d0 then
		local m0, m1 = d0.Magnitude, d1.Magnitude
		self.a0.CFrame = if m0 > 1e-3 then CFrame.lookAlong(p0, d0) * CFrame.Angles(0, pi / 2, 0) else CF(p0)
		self.a1.CFrame = if m1 > 1e-3 then CFrame.lookAlong(p1, d1) * CFrame.Angles(0, pi / 2, 0) else CF(p1)
		b.CurveSize0, b.CurveSize1 = m0 / 3, m1 / 3
	else
		self.a0.CFrame, self.a1.CFrame = CF(p0), CF(p1)
	end
	b.Width0, b.Width1 = w0, w1
	b.Transparency = NumberSequence.new(1 - min(k0, 1), 1 - min(k1, 1))
	wlacz(b)
end
function Smuga:dysk(p, prawo, r, k)
	self:pokaz(p - prawo * r, p + prawo * r, 2 * r, 2 * r, k, k)
end

---------------------------------------------------------------- siatki z kodu
local function czesc(em, material, przezr, zywa)
	local zrodlo = Content.fromObject(em)
	if not zywa then
		-- Limit pamięci EditableMesh u gracza jest mały (w Studio w Edit nie działa, więc błąd widać dopiero w Play).
		-- Siatka, która się nie zmienia, przechodzi na zwykłą zawartość, a edytowalna kopia jest zwalniana.
		local wynik, zawartosc = AssetService:CreateDataModelContentAsync(Content.fromObject(em))
		assert(wynik == Enum.CreateContentResult.Success, "siatka: " .. tostring(wynik))
		em:Destroy()
		zrodlo = zawartosc
	end
	local m = AssetService:CreateMeshPartAsync(zrodlo)
	m.Anchored, m.CanCollide, m.CanTouch, m.CanQuery, m.CastShadow = true, false, false, false, false
	m.Material, m.Transparency = material, przezr
	m.Color = Color3.new(1, 1, 1)
	return m
end

-- Obrys gwiazdki o zaokrąglonych ramionach + półprzezroczyste wypełnienie.
local function siatkaGwiazdki()
	local em = AssetService:CreateEditableMesh()
	local rogi = {}
	for i = 0, 9 do
		local a, r = pi / 2 + i * pi / 5, if i % 2 == 0 then 1 else 0.52
		rogi[i] = V3(cos(a) * r, sin(a) * r, 0)
	end
	local tor = {}
	for i = 0, 9 do
		local p, q, n = rogi[(i + 9) % 10], rogi[i], rogi[(i + 1) % 10]
		local z = if i % 2 == 0 then 0.36 else 0.25
		local a, b = q:Lerp(p, z), q:Lerp(n, z)
		for j = 0, 6 do
			local x = j / 6
			table.insert(tor, a * (1 - x) ^ 2 + q * 2 * x * (1 - x) + b * x * x)
		end
	end
	local n, B, R = #tor, 8, 0.095
	local kolJ, kolC = em:AddColor(Color3.fromRGB(255, 205, 248), 1), em:AddColor(K.magenta, 1)
	local kolW = em:AddColor(K.magenta, 0.34)
	local v = {}
	for i = 1, n do
		local s = (tor[i % n + 1] - tor[(i - 2) % n + 1]).Unit
		local w = V3(-s.Y, s.X, 0)
		v[i] = {}
		for j = 0, B - 1 do
			local f = j / B * TAU
			v[i][j] = em:AddVertex(tor[i] + w * cos(f) * R + V3(0, 0, sin(f) * R))
		end
	end
	local function trojkat(a, b, c, ka, kb, kc)
		em:SetFaceColors(em:AddTriangle(a, b, c), { ka, kb, kc })
	end
	for i = 1, n do
		local i2 = i % n + 1
		for j = 0, B - 1 do
			local j2 = (j + 1) % B
			local ka, kb = if j % 4 == 0 then kolC else kolJ, if j2 % 4 == 0 then kolC else kolJ
			trojkat(v[i][j], v[i][j2], v[i2][j], ka, kb, ka)
			trojkat(v[i2][j], v[i][j2], v[i2][j2], ka, kb, kb)
		end
	end
	local s = em:AddVertex(Vector3.zero)
	local w = {}
	for i = 1, n do w[i] = em:AddVertex(tor[i] * 0.97) end
	for i = 1, n do
		local i2 = i % n + 1
		trojkat(s, w[i], w[i2], kolW, kolW, kolW)
		trojkat(s, w[i2], w[i], kolW, kolW, kolW)
	end
	return czesc(em, Enum.Material.Neon, 0.02)
end

-- Cukierek w papierku: bryła obrotowa ze skręconymi paskami i plisowanymi końcami.
local function siatkaCukierka()
	local em = AssetService:CreateEditableMesh()
	local profil = {
		{ -2.15, 0.02 }, { -2.2, 1.0 }, { -2.0, 0.86 }, { -1.7, 0.6 }, { -1.4, 0.34 }, { -1.18, 0.17 }, { -1.05, 0.25 }, { -0.95, 0.46 },
		{ -0.75, 0.66 }, { -0.5, 0.79 }, { -0.25, 0.86 }, { 0, 0.88 }, { 0.25, 0.86 }, { 0.5, 0.79 }, { 0.75, 0.66 }, { 0.95, 0.46 },
		{ 1.05, 0.25 }, { 1.18, 0.17 }, { 1.4, 0.34 }, { 1.7, 0.6 }, { 2.0, 0.86 }, { 2.2, 1.0 }, { 2.15, 0.02 },
	}
	local B = 48
	local kolory = {
		em:AddColor(Color3.fromRGB(255, 84, 196), 1), em:AddColor(Color3.fromRGB(255, 196, 240), 1),
		em:AddColor(Color3.fromRGB(255, 128, 222), 1),
	}
	local v, kv = {}, {}
	for i, p in profil do
		v[i], kv[i] = {}, {}
		local skrzydlo = abs(p[1]) > 1.1
		for j = 0, B - 1 do
			local f = j / B * TAU
			local r = p[2] * (if skrzydlo then 1 + 0.2 * cos(8 * f) else 1)
			v[i][j] = em:AddVertex(V3(p[1], cos(f) * r, sin(f) * r))
			local pas = sin(4 * f + p[1] * 2.6)
			kv[i][j] = if skrzydlo then (if cos(8 * f) > 0.1 then kolory[2] else kolory[3]) else (if pas > 0 then kolory[1] else kolory[2])
		end
	end
	for i = 1, #profil - 1 do
		for j = 0, B - 1 do
			local j2 = (j + 1) % B
			em:SetFaceColors(em:AddTriangle(v[i][j], v[i][j2], v[i + 1][j]), { kv[i][j], kv[i][j2], kv[i + 1][j] })
			em:SetFaceColors(em:AddTriangle(v[i + 1][j], v[i][j2], v[i + 1][j2]), { kv[i + 1][j], kv[i][j2], kv[i + 1][j2] })
		end
	end
	return czesc(em, Enum.Material.SmoothPlastic, 0)
end

-- Sierp: jedna siatka, której położenia i krycie liczymy co klatkę.
local SM, SK = 60, 20
local function siatkaSierpa()
	local em = AssetService:CreateEditableMesh()
	for _, x in { -20, 20 } do -- stałe naroża: siatka się nie skaluje i nie znika na brzegu kadru
		em:AddVertex(V3(x, x, x))
	end
	local v, k = {}, {}
	for i = 0, SM do
		v[i], k[i] = {}, {}
		for j = 0, SK do
			v[i][j] = em:AddVertex(V3(i * 0.01, j * 0.01, 0))
			k[i][j] = em:AddColor(K.roz, 0)
		end
	end
	for i = 0, SM - 1 do
		for j = 0, SK - 1 do
			local a, b, c, d = v[i][j], v[i + 1][j], v[i][j + 1], v[i + 1][j + 1]
			local ka, kb, kc, kd = k[i][j], k[i + 1][j], k[i][j + 1], k[i + 1][j + 1]
			em:SetFaceColors(em:AddTriangle(a, b, c), { ka, kb, kc })
			em:SetFaceColors(em:AddTriangle(b, d, c), { kb, kd, kc })
			em:SetFaceColors(em:AddTriangle(a, c, b), { ka, kc, kb })
			em:SetFaceColors(em:AddTriangle(b, c, d), { kb, kc, kd })
		end
	end
	-- kopia o stałym rozmiarze: te same numery wierzchołków, dużo mniej pamięci
	local zywa = AssetService:CreateEditableMeshAsync(Content.fromObject(em), { FixedSize = true })
	em:Destroy()
	return czesc(zywa, Enum.Material.Neon, 0.02, true), zywa, v, k
end

---------------------------------------------------------------- dane ruchu
-- czas, Cx, Cy, rx, ry, ogon°, głowa°, grubość, krycie
local SIERP = {
	{ 0.35, -7.8, 3.6, 2.0, 2.2, -160, -156, 0.16, 0 },
	{ 0.41, -6.6, 4.6, 3.8, 3.4, -158, -70, 0.42, 1 },
	{ 0.50, -4.4, 5.6, 6.4, 4.9, -148, 62, 0.64, 1 },
	{ 0.60, -2.4, 6.0, 8.1, 5.7, -134, 140, 0.72, 1 },
	{ 0.70, 1.6, 4.6, 5.9, 4.3, -82, 92, 0.68, 1 },
	{ 0.785, 5.4, 2.3, 3.2, 2.5, -62, 66, 0.52, 0.95 },
	{ 0.84, 7.2, 1.4, 2.0, 1.4, -55, 60, 0.20, 0 },
}
local NACHYLENIE = math.rad(24)
local pamiec, ilePamieci = {}, 0
local function stanSierpa(t)
	local p = pamiec[t]
	if p then return p end
	if ilePamieci > 400 then pamiec, ilePamieci = {}, 0 end
	p = { 0, klucze(SIERP, t, 2), klucze(SIERP, t, 3), klucze(SIERP, t, 4), klucze(SIERP, t, 5), math.rad(klucze(SIERP, t, 6)), math.rad(klucze(SIERP, t, 7)), klucze(SIERP, t, 8), klucze(SIERP, t, 9) }
	pamiec[t] = p
	ilePamieci += 1
	return p
end
local function punktSierpa(t, kat, r)
	local z = stanSierpa(t)
	local cx, cy, rx, ry = z[2], z[3], z[4], z[5]
	local y = sin(kat) * ry * r
	return V3(cx + cos(kat) * rx * r, max(0.15, cy + y * cos(NACHYLENIE)), -y * sin(NACHYLENIE))
end

-- czas, x, pochylenie, skręt, prawa ręka, lewa ręka, prawa noga, lewa noga
local POZA = {
	{ 0.00, 0, 0, 0, 0, 0, 0, 0 },
	{ 0.10, -0.05, -2, -10, -10, 6, -4, 5 },
	{ 0.30, -0.35, -7, -42, -58, 38, -20, 24 },
	{ 0.37, -0.45, -9, -52, -74, 46, -24, 28 },
	{ 0.49, 1.7, 20, 38, 96, -48, -44, 50 },
	{ 0.60, 2.1, 24, 50, 122, -62, -50, 55 },
	{ 0.82, 2.0, 21, 45, 112, -56, -48, 53 },
	{ 1.05, 1.5, 12, 24, 62, -30, -32, 36 },
	{ 1.45, 0, 0, 0, 0, 0, 0, 0 },
	{ 2.60, 0, 0, 0, 0, 0, 0, 0 },
}

---------------------------------------------------------------- budowa
function Atak.nowy(rodzic)
	local s = setmetatable({}, Atak)
	local dom = Instance.new("Folder")
	dom.Name = "SzkicEpickiAtak"
	dom:SetAttribute("Wygenerowane", true)
	s.dom = dom
	local o = Instance.new("Part")
	o.Name, o.Anchored, o.CanCollide, o.CanQuery, o.Transparency, o.Size = "Kotwica", true, false, false, 1, V3(1, 1, 1)
	o.CFrame = CFrame.identity
	o.Parent = dom
	s.o = o

	local function blok(nazwa, rozm, kolor, ksztalt, mat)
		local p = Instance.new("Part")
		p.Name, p.Size, p.Color = nazwa, rozm, kolor
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery = true, false, false, false
		p.Material = mat or Enum.Material.SmoothPlastic
		p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		if ksztalt then p.Shape = ksztalt end
		p.Parent = dom
		return p
	end

	-- manekin (tylko jako skala i źródło ruchu)
	local lil = Color3.fromRGB(214, 190, 246)
	s.cialo = {
		tulow = blok("Tulow", V3(1.96, 2, 1), lil), glowa = blok("Glowa", V3(1.15, 1.25, 1.25), lil, Enum.PartType.Cylinder),
		pr = blok("RekaP", V3(0.96, 1.96, 0.96), lil), lr = blok("RekaL", V3(0.96, 1.96, 0.96), lil),
		pn = blok("NogaP", V3(0.96, 1.96, 0.96), lil), ln = blok("NogaL", V3(0.96, 1.96, 0.96), lil),
	}

	-- sierp
	local m, em, v, k = siatkaSierpa()
	m.Name, m.CFrame, m.Parent = "Sierp", CFrame.identity, dom
	s.sierp, s.sEm, s.sV, s.sK = m, em, v, k
	s.poswiataSierpa = Wstega.nowa(o, 12, { { w = 1, k0 = K.lawenda, k1 = K.magenta, a = 0.42, z = -1 } })
	s.krawedz = Wstega.nowa(o, 10, {
		{ w = 1.5, k0 = K.magenta, a = 0.75, z = 0.2 },
		{ w = 0.5, k0 = K.biel, a = 1, z = 0.4, j = 1.6 },
	})
	s.cyjan = Wstega.nowa(o, 8, { { w = 2.4, k0 = K.cyjan, a = 1, z = -0.3 }, { w = 0.45, k0 = K.blekit, a = 0.9, z = 0, j = 1.4 } })
	s.linie = {}
	for i = 1, 6 do
		s.linie[i] = Wstega.nowa(o, 6, { { w = 1, k0 = if i % 3 == 0 then K.cyjan else K.roz, k1 = K.biel, a = 0.8, z = 0.3 } })
	end

	-- aura
	s.aura = {}
	for i = 1, 6 do
		local zimna = i % 3 == 0
		s.aura[i] = Wstega.nowa(o, 7, {
			{ w = 2.6, k0 = if zimna then K.cyjan else K.magenta, a = 0.5, z = -0.1 },
			{ w = 0.75, k0 = if zimna then K.blekit else K.roz, k1 = K.biel, a = 1, z = 0.1, j = 1.4 },
		})
	end

	-- kręgi na ziemi
	s.kregi = {}
	for i = 1, 4 do
		s.kregi[i] = Wstega.nowa(o, 12, {
			{ w = 3.0, k0 = if i == 4 then K.cyjan else K.magenta, a = 0.6 },
			{ w = 1.0, k0 = if i == 4 then K.blekit else K.biel, a = 1, j = 1.3, z = 0.05 },
		}, true)
	end

	-- fala do przodu, promienie, błyski
	s.fala = {}
	for i = 1, 9 do s.fala[i] = Smuga.nowa(o, if i % 4 == 0 then K.cyjan else K.magenta, K.biel, 0.2, false, 1.3) end
	s.promienie = {}
	for i = 1, 17 do s.promienie[i] = Smuga.nowa(o, K.biel, if i % 5 == 0 then K.cyjan else K.magenta, 0.5, false, 1.5) end
	s.blaski = {}
	for i = 1, 6 do
		s.blaski[i] = Smuga.nowa(o, ({ K.biel, K.magenta, K.lawenda, K.roz, K.magenta, K.biel })[i], ({ K.biel, K.magenta, K.lawenda, K.roz, K.magenta, K.biel })[i], ({ 0.6, 0.4, 0.2, -0.5, -0.5, 1 })[i], true, 1.2)
	end

	-- iskry
	s.iskry = {}
	for i = 1, 96 do
		local c = ({ K.roz, K.magenta, K.biel, K.cyjan, K.lawenda })[i % 5 + 1]
		s.iskry[i] = Smuga.nowa(o, K.biel, c, 0.1, false, 1.4)
	end
	s.migotki = {}
	for i = 1, 22 do
		local c = if i % 3 == 0 then K.roz else K.blekit
		s.migotki[i] = { Smuga.nowa(o, c, c, 0.4, true, 1.6), Smuga.nowa(o, c, c, 0.4, true, 1.6) }
	end
	s.pylki = {}
	for i = 1, 16 do
		local c = ({ K.roz, K.lawenda, K.blekit })[i % 3 + 1]
		s.pylki[i] = Smuga.nowa(o, c, c, 0, true)
	end

	-- gwiazdki z ogonami
	local wz = siatkaGwiazdki()
	s.gwiazdki = {}
	for i = 1, 9 do
		local g = wz:Clone()
		g.Name, g.Parent = "Gwiazdka" .. i, dom
		s.gwiazdki[i] = { m = g, baza = g.Size, ogon = Smuga.nowa(o, K.roz, if i % 3 == 0 then K.cyjan else K.magenta, -0.1), luna = Smuga.nowa(o, K.magenta, K.magenta, -0.3, true) }
	end
	wz:Destroy()

	-- cukierki: duży pocisk i okruchy
	local cw = siatkaCukierka()
	s.cukierek = { m = cw, baza = cw.Size }
	cw.Name, cw.Parent = "Cukierek", dom
	s.okruchy = {}
	for i = 1, 12 do
		local c = cw:Clone()
		c.Name, c.Parent = "Okruch" .. i, dom
		s.okruchy[i] = c
	end

	-- obłok z kul i bańka fali uderzeniowej
	s.obloki = {}
	for i = 1, 30 do
		s.obloki[i] = blok("Oblok" .. i, V3(1, 1, 1), Color3.fromRGB(255, 150, 235), Enum.PartType.Ball)
		s.obloki[i].CastShadow = false
	end
	s.banka = blok("Banka", V3(1, 1, 1), K.roz, Enum.PartType.Ball, Enum.Material.ForceField)
	s.banka.CastShadow = false

	-- światła
	s.swiatla = {}
	for i, c in { Color3.fromRGB(255, 176, 240), K.roz, K.cyjan } do
		local a = zaczep(o)
		local l = Instance.new("PointLight")
		l.Color, l.Shadows, l.Brightness, l.Parent = c, i == 1, 0, a
		s.swiatla[i] = { a = a, l = l }
	end
	s.bloom = Lighting:FindFirstChild("BloomSzkicu") or Instance.new("BloomEffect")
	s.bloom.Name, s.bloom.Parent = "BloomSzkicu", Lighting

	-- drobny pył (jedyna warstwa z ParticleEmitter)
	s.pyl = {}
	local function emiter(nazwa, wl)
		local a = zaczep(o)
		local e = Instance.new("ParticleEmitter")
		e.Name, e.Enabled, e.Texture = nazwa, false, MIEKKA
		e.LightEmission, e.LightInfluence, e.Rate = 1, 0, 0
		e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.12, 0.1), NumberSequenceKeypoint.new(0.6, 0.35), NumberSequenceKeypoint.new(1, 1) })
		for x, y in wl do (e :: any)[x] = y end
		e.Parent = a
		s.pyl[nazwa] = { a = a, e = e, reszta = 0 }
	end
	local maly = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(0.3, 0.42), NumberSequenceKeypoint.new(1, 0) })
	emiter("Luk", { Size = maly, Lifetime = NumberRange.new(0.35, 0.8), Speed = NumberRange.new(1, 6), SpreadAngle = Vector2.new(180, 180), Drag = 3, Color = ColorSequence.new(K.roz, K.cyjan) })
	emiter("Wybuch", { Size = maly, Lifetime = NumberRange.new(0.5, 1.15), Speed = NumberRange.new(6, 26), SpreadAngle = Vector2.new(85, 85), Drag = 4, Acceleration = V3(0, -3, 0), Color = ColorSequence.new(K.biel, K.magenta) })
	emiter("Mgla", {
		Texture = "rbxasset://textures/particles/smoke_main.dds", LightEmission = 0.5, ZOffset = 2, Lifetime = NumberRange.new(0.4, 0.75), Speed = NumberRange.new(3, 9),
		SpreadAngle = Vector2.new(80, 80), Drag = 3.5, RotSpeed = NumberRange.new(-50, 50), Rotation = NumberRange.new(0, 360), Color = ColorSequence.new(K.roz, K.lawenda),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.5), NumberSequenceKeypoint.new(1, 6) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.15, 0.72), NumberSequenceKeypoint.new(1, 1) }),
	})
	dom.Parent = rodzic
	return s
end

---------------------------------------------------------------- jedna chwila
function Atak:_poza(t)
	local oddech = sin(t / Atak.DLUGOSC * TAU * 2)
	local r = math.rad
	local dx, lean, tw = klucze(POZA, t, 2), klucze(POZA, t, 3), klucze(POZA, t, 4)
	local pr, lr, pn, ln = klucze(POZA, t, 5), klucze(POZA, t, 6), klucze(POZA, t, 7), klucze(POZA, t, 8)
	local biodro = 2 * max(cos(r(pn)), cos(r(ln))) - 0.02
	-- przód postaci = +X, lekko obrócona do kamery
	local baza = CF(BOHATER + V3(dx, biodro, 0)) * CFrame.Angles(0, -pi / 2 - r(14), 0)
	local tul = baza * CFrame.Angles(r(-lean), 0, 0) * CFrame.Angles(0, r(tw * 0.55), 0) * CF(0, 1 + 0.03 * oddech, 0)
	local c = self.cialo
	c.tulow.CFrame = tul
	c.glowa.CFrame = tul * CFrame.Angles(0, r(-tw * 0.4), 0) * CF(0, 1.6 + 0.02 * oddech, 0) * CFrame.Angles(0, 0, pi / 2)
	local function konczyna(p, od, x, y, kat, bok)
		p.CFrame = od * CF(x, y, 0) * CFrame.Angles(r(kat), 0, r(bok)) * CF(0, -0.98, 0)
	end
	konczyna(c.pr, tul, 1.48, 0.95, pr, 3 + oddech)
	konczyna(c.lr, tul, -1.48, 0.95, lr, -3 - oddech)
	konczyna(c.pn, baza, 0.5, 0, pn, 0)
	konczyna(c.ln, baza, -0.5, 0, ln, 0)
	return (c.pr.CFrame * CF(0, -1.1, 0)).Position, (c.lr.CFrame * CF(0, -1.1, 0)).Position, tul.Position
end

function Atak:_sierp(t)
	local kr = if t < 0.35 or t > 0.84 then 0 else klucze(SIERP, t, 9)
	if kr < 0.01 then
		self.sierp.Transparency = 1
		self.poswiataSierpa:schowaj() self.krawedz:schowaj() self.cyjan:schowaj()
		for _, l in self.linie do l:schowaj() end
		return
	end
	self.sierp.Transparency = 0.02
	local ogon, glowa, gr = math.rad(klucze(SIERP, t, 6)), math.rad(klucze(SIERP, t, 7)), klucze(SIERP, t, 8)
	local cx, cy, rx, ry = klucze(SIERP, t, 2), klucze(SIERP, t, 3), klucze(SIERP, t, 4), klucze(SIERP, t, 5)
	local ct, st = cos(NACHYLENIE), sin(NACHYLENIE)
	local em, V, C = self.sEm, self.sV, self.sK
	local zar = gladko(0.42, 0.58, t)
	local pasV, pocV, wejV, wewV, kolV, bialV = {}, {}, {}, {}, {}, {}
	for j = 0, SK do
		local v = j / SK
		pasV[j], pocV[j] = v * 41 + 2.1 * sin(v * 17) - t * 16, 0.02 + 0.30 * los(j, 3) * v
		wejV[j], wewV[j] = gladko(0, 0.07, v), 1 - gladko(0.40, 1, v)
		kolV[j] = K.magenta:Lerp(K.lawenda, gladko(0.55, 1, v) * 0.7)
		bialV[j] = exp(-((v - 0.32) / 0.11) ^ 2) * (0.35 + 0.65 * zar) * 1.1
	end
	for i = 0, SM do
		local s = i / SM
		local kat = mix(ogon, glowa, s)
		local koniec, belka = 1 - gladko(0.90, 1, s), 0.45 + 0.55 * max(0, cos(kat + 0.35))
		local ck, sk = cos(kat), sin(kat)
		-- brzuch sierpa z prawej, oba końce zwężone
		local ksz = (sin(pi * s ^ 0.92)) ^ 0.85 * (0.45 + 0.55 * max(0, cos(kat + 0.25)))
		for j = 0, SK do
			local v = j / SK
			local r = 1 - gr * ksz * v
			local y = sk * ry * r
			em:SetPosition(V[i][j], V3(cx + ck * rx * r, max(0.1, cy + y * ct), -y * st))
			-- pasma: każde ma własny początek i jasność, płyną wzdłuż łuku
			local pas = 0.5 + 0.5 * sin(pasV[j] + s * 3)
			local pocz, wew = pocV[j], wewV[j]
			local a = gladko(pocz, pocz + 0.22, s) * koniec * wejV[j] * mix(wew, wew * (0.35 + 0.65 * pas), min(1, v * 1.6))
			local kol = kolV[j]:Lerp(K.roz, 0.45 * pas):Lerp(K.biel, min(1, bialV[j] * belka))
			em:SetColor(C[i][j], kol)
			em:SetColorAlpha(C[i][j], min(1, a * kr * 1.05))
		end
	end
	local function luk(r, a0, a1, dt)
		return function(s) return punktSierpa(t - (dt or 0), mix(a0, a1, s), r) end
	end
	local gab = klucze(SIERP, t, 8) * rx
	self.poswiataSierpa:pokaz(luk(1 - gr * 0.22, ogon, glowa), function(s)
		local x = sin(pi * math.clamp(s, 0, 1))
		return min(gab * 1.7, rx * 0.95) * x + 0.3, kr * x
	end)
	self.krawedz:pokaz(luk(1.0, ogon + 0.1, glowa), function(s)
		local x = math.clamp(s, 0, 1)
		return 0.12 + 0.75 * x ^ 0.7 * (1 - x) ^ 0.4 * 1.5, kr * gladko(0, 0.45, x) * (1 - gladko(0.93, 1, x))
	end)
	self.cyjan:pokaz(luk(1.075, ogon + 0.25, mix(ogon, glowa, 0.80), 0.012), function(s)
		local x = sin(pi * math.clamp(s, 0, 1))
		return 0.2 + 1.0 * x, kr * x
	end)
	for i, l in self.linie do
		local r = 1.02 + 0.30 * los(i, 1) - 0.12 * (i % 2)
		local op = 0.02 + 0.07 * los(i, 2)
		local sr = mix(ogon, glowa, 0.38 + 0.55 * los(i, 5))
		local pol = (glowa - ogon) * (0.10 + 0.13 * los(i, 4))
		l:pokaz(luk(r, sr - pol, sr + pol, op), function(s)
			local x = sin(pi * math.clamp(s, 0, 1))
			return 0.1 + 0.3 * x, kr * x * 0.9 * gladko(0.40 + op, 0.50 + op, t)
		end)
	end
end

function Atak:_punktGwiazdki(i, t)
	local a, b, c = los(i, 11), los(i, 12), los(i, 13)
	local faza = i / 9 * TAU
	-- 1) krąży wokół postaci coraz szerzej i szybciej
	local x = udzial(0.08, 0.42, t)
	local kat = faza + 1.5 * x + 4.6 * x * x
	local r = 0.8 + (2.4 + 1.5 * a) * wyjscie(x, 2.2)
	local orb = BOHATER + V3(cos(kat) * r, 2.0 + 0.5 * sin(faza * 2) + (0.6 + 2.8 * b) * x * x + 0.4 * sin(kat * 1.3), sin(kat) * r * 0.8)
	-- 2) porywa ją łuk
	local tt = math.clamp(t, 0.36, 0.78)
	local o, g = stanSierpa(tt)[6], stanSierpa(tt)[7]
	local luk = punktSierpa(tt, mix(o, g, 0.22 + 0.72 * c), 1.10 + 0.28 * a) + V3(0, 0, (b - 0.5) * 2.5)
	-- 3) wybuch ją rozrzuca, potem miękko opada
	local d = max(0, t - UDERZENIE)
	local kier = mix(-1.45, 1.35, (i - 0.5) / 9) + (a - 0.5) * 0.2
	local zas = (5.4 + 3.6 * ((i * 5 % 9) / 8)) * (1 - exp(-6.5 * d))
	local roz = CEL + V3(sin(kier) * zas * 1.12, 0.6 + cos(kier) * zas * 0.98 - 4.2 * d * d, (c - 0.35) * zas * 0.45)
		+ V3(sin(d * 4 + faza) * 0.35 * min(1, d * 2), 0, 0)
	local wynik = orb:Lerp(luk, gladko(0.34 + 0.07 * a, 0.52 + 0.05 * a, t)):Lerp(roz, gladko(0.70, 0.845, t))
	local y = wynik.Y - 0.85 -- miękka granica nad podłogą
	return V3(wynik.X, 0.85 + 0.5 * (y + sqrt(y * y + 0.12)), wynik.Z)
end

function Atak:_punktIskry(i, t)
	local a, b, c, d = los(i, 21), los(i, 22), los(i, 23), los(i, 24)
	if i <= 26 then -- zbieranie: spirala do pięści
		local st = 0.07 + 0.20 * a
		local zyc = 0.17 + 0.10 * b
		local x = (t - st) / zyc
		if x <= 0 or x >= 1 then return nil end
		local r = (3.4 + 1.8 * c) * (1 - x ^ 1.8)
		local kat = d * TAU + 3.4 * x * x
		return self._piesc + V3(cos(kat) * r, sin(kat) * r * 0.8 + 0.2, sin(kat * 0.7 + c * 6) * r * 0.6), sin(pi * x ^ 0.8) , 0.13
	elseif i <= 54 then -- iskry zrywane z czoła łuku
		local st = 0.41 + 0.33 * a
		local zyc = 0.24 + 0.26 * b
		local x = (t - st) / zyc
		if x <= 0 or x >= 1 then return nil end
		local o, g = stanSierpa(st)[6], stanSierpa(st)[7]
		local kat = mix(o, g, 0.45 + 0.5 * c)
		local p, q = punktSierpa(st, kat, 1.0), punktSierpa(st, kat + 0.12, 1.04)
		local styczna = (q - p).Unit
		local naz = (p - punktSierpa(st, kat, 0.5)).Unit
		local e = (1 - exp(-3.4 * x)) / (1 - exp(-3.4))
		return p + (styczna * (2.0 + 4.2 * d) + naz * (0.6 + 2.2 * b) + V3(0.8, 0, (c - 0.5) * 3)) * e - V3(0, 1.0 * x * x, 0), (1 - x) ^ 1.3 * min(1, x * 9), 0.14
	else -- trafienie: szybki start, hamowanie, opad
		local st = UDERZENIE + 0.035 * a
		local zyc = 0.45 + 0.55 * b
		local x = (t - st) / zyc
		if x <= 0 or x >= 1 then return nil end
		local kat = mix(-1.5, 1.5, c)
		local v = 7 + 9 * d
		local e = 1 - exp(-4.6 * x)
		local p = CEL + V3(sin(kat) * v * e, cos(kat) * v * e * 0.92 - 5.5 * x * x * zyc, (a - 0.4) * v * 0.7 * e)
		return V3(p.X, max(0.12, p.Y), p.Z), (1 - x) ^ 1.2 * min(1, x * 14), 0.17
	end
end

function Atak:ustaw(t, kamera)
	t = t % Atak.DLUGOSC
	local kcf = kamera or CFrame.lookAt(V3(0.6, 6.8, 23), V3(0.6, 5, 0))
	local prawo, gora = kcf.RightVector, kcf.UpVector
	kameraPoz = kcf.Position
	local pp, lp, piers = self:_poza(t)
	self._piesc = pp
	self:_sierp(t)

	-- AURA: łuki okrążają postać, przyspieszają i zbiegają się w pięść
	local ladunek = gladko(0.09, 0.24, t) * (1 - gladko(0.38, 0.48, t))
	local zbieg = gladko(0.30, 0.45, t)
	for i, w in self.aura do
		local a, b = los(i, 31), los(i, 32)
		local x = udzial(0.10, 0.47, t)
		local obr = i / 6 * TAU + (2.2 + a) * x + 5.2 * x * x
		local r = mix(1.3, 2.7 + 1.1 * b, gladko(0.08, 0.28, t)) * (1 - 0.8 * zbieg)
		local pion = if i == 1 then 1.25 elseif i == 4 then 1.0 else 0.25 + 0.4 * a
		local uk = CFrame.Angles(0, i * 1.1, 0) * CFrame.Angles(pion, 0, 0)
		local wys = mix(0.7 + 3.3 * los(i, 33), pp.Y, zbieg)
		local sr = V3(mix(piers.X, pp.X, zbieg), wys, mix(piers.Z, pp.Z, zbieg))
		local dlug = 2.2 + 1.2 * b
		w:pokaz(function(s)
			local k = obr + s * dlug
			return sr + uk * V3(cos(k) * r, 0.25 * s, sin(k) * r)
		end, function(s)
			local q = sin(pi * math.clamp(s, 0, 1) ^ 1.6)
			return 0.1 + 0.72 * q, ladunek * q
		end)
	end

	-- KRĘGI
	local function krag(i, sr, r, szer, k, przer)
		if k < 0.004 then return self.kregi[i]:schowaj() end
		self.kregi[i]:pokaz(function(s)
			local f = s * TAU + (przer or 0)
			return V3(sr.X + cos(f) * r, 0.09 + i * 0.012, sr.Z + sin(f) * r)
		end, function(s)
			return szer * (0.8 + 0.35 * sin(s * TAU + (przer or 0) * 2)), k
		end)
	end
	local stopy = V3(piers.X, 0, 0)
	krag(1, stopy, 0.6 + 2.9 * sprezyscie(udzial(0.10, 0.36, t)) + 1.6 * gladko(0.40, 0.62, t), 0.42, gladko(0.10, 0.22, t) * (1 - gladko(0.42, 0.62, t)), t * 9)
	krag(4, stopy, 0.4 + 2.0 * sprezyscie(udzial(0.17, 0.40, t)), 0.22, gladko(0.17, 0.28, t) * (1 - gladko(0.36, 0.5, t)) * 0.9, -t * 12)
	local f1, f2 = udzial(0.80, 1.55, t), udzial(0.90, 1.70, t)
	krag(2, CEL, 0.5 + 9.0 * wyjscie(f1, 4), mix(0.85, 0.16, wyjscie(f1, 2)), if f1 > 0 and f1 < 1 then min(1, f1 * 20) * (1 - f1 ^ 2.2) else 0, 0.6)
	krag(3, CEL, 0.4 + 6.0 * wyjscie(f2, 4), mix(0.55, 0.10, wyjscie(f2, 2)), if f2 > 0 and f2 < 1 then min(1, f2 * 14) * 0.8 * (1 - f2 ^ 1.8) else 0, 2.4)

	-- FALA DO PRZODU: smugi od pięści do czoła sierpa
	for i, w in self.fala do
		local a, b, c = los(i, 41), los(i, 42), los(i, 43)
		local kr = gladko(0.58 + 0.05 * a, 0.70 + 0.03 * a, t) * (1 - gladko(0.80, 0.90, t))
		if kr < 0.01 then
			w:schowaj()
		else
			local przod = punktSierpa(min(t, 0.80), 0, 0.96):Lerp(CEL, gladko(0.76, 0.82, t))
			local start = pp + V3(1.0, (b - 0.5) * 2.4, (c - 0.5) * 2)
			local og = gladko(0.70 + 0.03 * a, 0.88, t) -- tył dogania przód
			local p0 = start:Lerp(przod, og * 0.96)
			local rozrz = V3(0, (b - 0.5) * 2.6, (c - 0.5) * 1.6) * (1 - og)
			local p1 = przod + V3(0, (b - 0.5) * 0.8, 0)
			local d0 = (p1 - p0) + rozrz * 1.4
			local d1 = (p1 - p0) - rozrz * 1.4
			w:pokaz(p0, p1, 0.05, (if i == 1 then 2.0 else 0.5 + 0.7 * a), 0.1 * kr, kr, d0, d1)
		end
	end

	-- PROMIENIE eksplozji (krótko, potem gasną od środka)
	for i, w in self.promienie do
		local a, b = los(i, 51), los(i, 52)
		local x = udzial(0.795 + 0.02 * a, 1.0 + 0.08 * b, t)
		if x <= 0 or x >= 1 then
			w:schowaj()
		else
			local kat = mix(-1.42, 1.42, (i - 0.5) / 17) + (a - 0.5) * 0.12
			local kier = V3(sin(kat), cos(kat), (b - 0.4) * 0.5).Unit
			local L = (5.0 + 5.4 * (i * 7 % 5) / 4) * wyjscie(x, 5)
			local od = L * x ^ 2.4 * 0.95
			w:pokaz(CEL + kier * od, CEL + kier * L, (1.25 + 0.6 * a) * (1 - x) ^ 0.8, 0.04, (1 - x ^ 2) * min(1, x * 12), 0.0)
		end
	end

	-- MIĘKKIE BŁYSKI
	local B = self.blaski
	-- błysk podsunięty ku kamerze po promieniu wzroku: ten sam obraz, ale podłoga go nie ucina
	local function przod(b, p, r, k, bliz)
		local ku = kcf.Position - p
		local d = ku.Magnitude
		b:dysk(p + ku * (bliz / d), prawo, r * (d - bliz) / d, k)
	end
	local wyb = if t < UDERZENIE then gladko(0.765, UDERZENIE, t) else exp(-(t - UDERZENIE) * 9)
	local wol = if t < UDERZENIE then gladko(0.74, UDERZENIE, t) else exp(-(t - UDERZENIE) * 3.4)
	przod(B[1], CEL, 2.0 + 5.0 * wyb, wyb, 9)
	przod(B[2], CEL + V3(0, 0.8, 0), 4 + 7 * wyjscie(udzial(0.74, 1.1, t), 3), wol * 0.55, 11)
	przod(B[3], CEL + V3(0, 1.5, 0), 8 + 6 * udzial(0.8, 1.6, t), wol * 0.28, 12)
	local pul = gladko(0.05, 0.34, t) * (1 - gladko(0.44, 0.60, t))
	B[4]:dysk(pp, prawo, 0.5 + 1.7 * pul + 0.12 * sin(t * 40) * pul, pul)
	B[5]:dysk(lp, prawo, 0.4 + 1.1 * pul, pul * 0.7)
	B[6]:dysk(pp, prawo, 0.2 + 0.8 * pul, pul)

	-- ISKRY: każda smuga łączy położenie teraz i chwilę temu (naturalne rozmycie ruchu)
	for i, w in self.iskry do
		local p, k, sz = self:_punktIskry(i, t)
		local q = if p then self:_punktIskry(i, t - 0.030) else nil
		if p and q then
			w:pokaz(p, q, sz * (0.7 + 0.8 * los(i, 25)), 0.02, k, 0)
		else
			w:schowaj()
		end
	end

	-- MIGOTKI: miękkie czteroramienne światełka, rodzą się i gasną w różnym czasie
	for i, para in self.migotki do
		local a, b, c, d = los(i, 61), los(i, 62), los(i, 63), los(i, 64)
		local st, sr
		if i <= 6 then
			st, sr = 0.13 + 0.16 * a, BOHATER + V3((b - 0.5) * 7, 1.0 + 5.4 * c, (d - 0.3) * 3)
		elseif i <= 13 then
			st = 0.42 + 0.26 * a
			sr = punktSierpa(st, mix(-1.9, 2.1, b), 1.12 + 0.3 * c) + V3(0.5, 0, 0.5)
		else
			st = 0.84 + 0.50 * a
			sr = CEL + V3((b - 0.5) * 17, 1.2 + 7.5 * c * (1 - abs(b - 0.5)), (d - 0.3) * 4)
		end
		local x = (t - st) / (0.34 + 0.34 * d)
		if x <= 0 or x >= 1 then
			para[1]:schowaj() para[2]:schowaj()
		else
			local r = (0.7 + 0.8 * c) * sin(pi * x ^ 0.7) ^ 1.2
			local p = sr + V3(0.5 * (b - 0.5), 0.9, 0) * x
			local ob = (a - 0.5) * 0.7 * x
			local e1, e2 = prawo * cos(ob) + gora * sin(ob), gora * cos(ob) - prawo * sin(ob)
			para[1]:pokaz(p - e1 * r, p + e1 * r, 0.46 * r, 0.46 * r, 1, 1)
			para[2]:pokaz(p - e2 * r * 1.3, p + e2 * r * 1.3, 0.46 * r, 0.46 * r, 1, 1)
		end
	end

	-- PYŁKI: jedyna warstwa żywa przez całą pętlę (pełna liczba okrążeń, więc początek = koniec)
	local u = t / Atak.DLUGOSC
	for i, w in self.pylki do
		local a, b, c = los(i, 71), los(i, 72), los(i, 73)
		local f = a * TAU
		local p = V3((i - 8.5) * 2.0 + 0.9 * sin(TAU * u + f), 1 + 8.5 * b + 0.6 * sin(TAU * u * 2 + f * 2), -3 + 6 * c + 0.8 * cos(TAU * u + f))
		w:dysk(p, prawo, 0.24 + 0.2 * c, 0.30 + 0.25 * sin(TAU * u * (1 + i % 3) + f * 3))
	end

	-- GWIAZDKI
	for i, g in self.gwiazdki do
		local a, b = los(i, 14), los(i, 15)
		local sk = sprezyscie(udzial(0.09 + 0.12 * a, 0.27 + 0.12 * a, t)) * (1 - gladko(1.25 + 0.35 * b, 1.70 + 0.35 * b, t))
		if sk < 0.01 then
			g.m.Transparency = 1
			g.ogon:schowaj() g.luna:schowaj()
		else
			local p = self:_punktGwiazdki(i, t)
			local q = self:_punktGwiazdki(i, t - 0.07)
			local roz = (0.36 + 0.30 * b) * (1 + 0.45 * gladko(0.80, 0.92, t)) * (if i == 5 then 1.45 else 1) * sk
			local obrot = (a - 0.5) * 2 + (1.4 * t + 2.4 * gladko(0.3, 1.1, t)) * (if i % 2 == 0 then 1 else -1)
			g.m.Transparency = 0.02
			g.m.Size = g.baza * roz
			g.m.CFrame = CFrame.fromMatrix(p, prawo, gora) * CFrame.Angles(0.35 * sin(t * 5 + i), 0.5 * sin(t * 4 + i * 2), obrot)
			local e = 0.01
			local v0 = (self:_punktGwiazdki(i, t + e) - self:_punktGwiazdki(i, t - e)) / (2 * e)
			local v1 = (self:_punktGwiazdki(i, t - 0.07 + e) - self:_punktGwiazdki(i, t - 0.07 - e)) / (2 * e)
			local szyb = min(1, v0.Magnitude / 22)
			g.ogon:pokaz(p, q, roz * 1.5, 0.03, 0.75 * szyb * sk, 0, v0 * -0.07, v1 * -0.07)
			g.luna:dysk(p, prawo, roz * 3.4, 0.55 * sk)
		end
	end

	-- CUKIEREK-POCISK
	do
		local sk = sprezyscie(udzial(0.44, 0.60, t)) * (1 - gladko(0.775, 0.81, t))
		if sk < 0.01 then
			self.cukierek.m.Transparency = 1
		else
			local x = klucze({ { 0.44, -6.2 }, { 0.60, -1.0 }, { 0.72, 4.2 }, { 0.81, CEL.X } }, t, 2)
			local y = klucze({ { 0.44, 3.6 }, { 0.58, 4.9 }, { 0.70, 4.0 }, { 0.81, 1.4 } }, t, 2)
			self.cukierek.m.Transparency = 0
			self.cukierek.m.Size = self.cukierek.baza * (mix(1.05, 0.72, gladko(0.62, 0.78, t)) * sk)
			self.cukierek.m.CFrame = CF(x, y, 1.2) * CFrame.Angles(0, 0.35, 0.55 - 3.4 * gladko(0.50, 0.82, t)) * CFrame.Angles(t * 13, 0, 0)
		end
	end
	for i, m in self.okruchy do
		local a, b, c = los(i, 81), los(i, 82), los(i, 83)
		local d = t - UDERZENIE - 0.01
		local sk = if d <= 0 then 0 else min(1, d * 14) * (1 - gladko(0.62 + 0.3 * a, 0.95 + 0.3 * a, d))
		if sk < 0.01 then
			m.Transparency = 1
		else
			-- lot z odbiciem od ziemi
			local kat = i / 12 * TAU + a
			local vy, y, czas, gr = 9 + 7 * b, 0.8, d, 26
			for _ = 1, 4 do
				local lot = (vy + sqrt(vy * vy + 2 * gr * (y - 0.25))) / gr
				if czas <= lot then break end
				czas -= lot
				vy = (gr * lot - vy) * 0.45
				y = 0.25
			end
			local dal = (3.5 + 6 * c) * (1 - exp(-2.6 * d))
			m.Transparency = 0
			m.Size = self.cukierek.baza * (0.17 + 0.10 * c) * sk
			m.CFrame = CF(CEL.X + cos(kat) * dal, y + vy * czas - gr / 2 * czas * czas, CEL.Z + sin(kat) * dal * 0.7) * CFrame.Angles(a * 6 + 9 * (1 - exp(-2 * d)), c * 6 + 5 * (1 - exp(-2 * d)), b * 6)
		end
	end

	-- OBŁOK: kule pęcznieją z przestrzeleniem, a potem kurczą się do zera
	for i, m in self.obloki do
		local a, b, c = los(i, 91), los(i, 92), los(i, 93)
		local d = t - UDERZENIE - 0.005 - 0.05 * a
		local zyc = 0.40 + 0.22 * b
		local x = d / zyc
		if x <= 0 or x >= 1 then
			m.Transparency = 1
		else
			local pier = i / 30
			local kat = i * 2.39996
			local prom = 4.6 * sqrt(pier)
			local wzrost = wyjscie(min(1, d / 0.30), 3.5)
			local roz = (1.8 + 1.7 * c) * (1.2 - 0.45 * pier) * sprezyscie(min(1, x / 0.22)) * (1 - gladko(0.42, 1, x))
			local h = (4.0 * (1 - pier) + 0.35) * wzrost + 0.7 * d
			m.Size = V3(1, 1, 1) * max(0.05, roz)
			m.CFrame = CF(CEL + V3(cos(kat) * prom * wzrost, h - 0.6, sin(kat) * prom * 0.6 * wzrost))
			m.Color = Color3.fromRGB(158, 78, 232):Lerp(Color3.fromRGB(255, 168, 236), math.clamp(0.10 + h / 4.2 - 0.35 * x + 0.2 * (c - 0.5), 0, 1))
			m.Transparency = 0.04
		end
	end
	do
		local x = udzial(0.79, 1.12, t)
		self.banka.Transparency = if x > 0 and x < 1 then mix(0, 1, x ^ 0.9) else 1
		self.banka.Size = V3(1, 1, 1) * (0.5 + 13 * wyjscie(x, 4))
		self.banka.CFrame = CF(CEL)
	end

	-- ŚWIATŁO I BLOOM idą za energią
	local S = self.swiatla
	S[1].a.CFrame = CF(CEL + V3(-1, 7.5, 8))
	S[1].l.Range, S[1].l.Brightness = 34, 1.1 * max(wol, 0.5 * gladko(0.8, 0.86, t) * (1 - gladko(1.1, 1.8, t)))
	local lukK = if t < 0.35 or t > 0.84 then 0 else klucze(SIERP, t, 9)
	S[2].a.CFrame = CF(pp:Lerp(punktSierpa(math.clamp(t, 0.35, 0.80), 0, 0.8), gladko(0.40, 0.52, t)) + V3(-1, 2, 6))
	S[2].l.Range, S[2].l.Brightness = 30, 0.7 * max(pul, 0) + 0.9 * lukK
	S[3].a.CFrame = CF(BOHATER + V3(-1.5, 3, 3))
	S[3].l.Range, S[3].l.Brightness = 16, 0.8 * ladunek
	local en = max(0.35 * pul, 0.7 * lukK, wol)
	self.bloom.Intensity, self.bloom.Size, self.bloom.Threshold = 0.22 + 0.30 * en, 24 + 12 * en, 1.5
end

-- Drobny pył: tempo cząstek idzie razem z tempem podglądu.
function Atak:pylDo(t0, t1, tempo)
	local D = Atak.DLUGOSC
	local p = self.pyl
	for _, x in p do x.e.TimeScale = tempo end
	if t1 < t0 then t1 += D end
	local function leci(nazwa, od, do_, naSek)
		local dt = min(t1, do_) - max(t0, od)
		if dt <= 0 then return end
		local x = p[nazwa]
		x.reszta += dt * naSek
		local n = math.floor(x.reszta)
		if n > 0 then x.reszta -= n x.e:Emit(n) end
	end
	local tt = math.clamp(t1, 0.35, 0.80)
	p.Luk.a.CFrame = CF(punktSierpa(tt, math.rad(klucze(SIERP, tt, 7)) * (1 - gladko(0.6, 0.72, tt)), 1))
	p.Wybuch.a.CFrame, p.Mgla.a.CFrame = CF(CEL), CF(CEL + V3(0, 1.4, 0))
	leci("Luk", 0.40, 0.78, 110)
	leci("Wybuch", 0.80, 0.86, 750)
	leci("Mgla", 0.81, 0.93, 45)
end

function Atak:usun()
	self.dom:Destroy()
	self.bloom:Destroy()
end

return Atak
