--!native
--!optimize 2
-- Klocki do szkiców efektów: krzywe, losowość z numeru, wstęgi i smugi z Beam, krzywe w przestrzeni.
-- Kopia z atak_gromu (każdy szkic jest samodzielny) bez piorunów, za to ze splajnem.
-- Zasady i pułapki: .claude/skills/animacje-i-efekty/references/plynny-efekt.md
local AssetService = game:GetService("AssetService")
local V3, CF = Vector3.new, CFrame.new
local sin, cos, abs, max, min, pi = math.sin, math.cos, math.abs, math.max, math.min, math.pi
local TAU = 2 * pi
local MIEKKA = "rbxasset://textures/particles/explosion01_implosion_main.dds"

local Klocki = {}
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
local function nowyBeam(o, a0, a1, c0, c1, z, dysk, tex)
	local b = Instance.new("Beam")
	b.Attachment0, b.Attachment1 = a0, a1
	b.FaceCamera = true
	b.LightEmission, b.LightInfluence = 1, 0
	b.Texture = tex or MIEKKA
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
local kameraPoz = V3(0, 10, 30)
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
function Smuga.nowa(o, c0, c1, z, dysk, jasnosc, tex)
	local a0, a1 = zaczep(o), zaczep(o)
	local b = nowyBeam(o, a0, a1, c0, c1, z, dysk, tex)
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

-- Niewidoczne naroża: środek siatki zostaje w zerze, a rozmiar jest stały.
function Klocki.naroza(em, r)
	local k = em:AddColor(Color3.new(), 0)
	for _, z in { -r, r } do -- po jednym trójkącie o zerowym polu w obu narożnikach: jeden długi było widać jako czarną kreskę
		local p = V3(z, z, z)
		em:SetFaceColors(em:AddTriangle(em:AddVertex(p), em:AddVertex(p), em:AddVertex(p)), { k, k, k })
	end
end
-- Siatka, której wierzchołki ruszamy w trakcie: kopia o stałym rozmiarze (te same numery, dużo mniej pamięci).
function Klocki.zywa(em)
	local kopia = AssetService:CreateEditableMeshAsync(Content.fromObject(em), { FixedSize = true })
	assert(kopia, "za mało pamięci na żywą siatkę")
	em:Destroy()
	return kopia
end
function Klocki.czesc(em, material, przezr, zywa)
	local zrodlo
	if zywa then
		zrodlo = Content.fromObject(em)
	else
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


---------------------------------------------------------------- krzywe w przestrzeni
-- Splajn sześcienny przez {czas, punkt}: ciągła prędkość i przyspieszenie, na końcach prędkość zero.
function Klocki.splajn(kl)
	local n = #kl
	local h, M, c, d = {}, {}, {}, {}
	for i = 1, n - 1 do h[i] = kl[i + 1][1] - kl[i][1] end
	for i = 1, n do
		local lewa = if i > 1 then (kl[i][2] - kl[i - 1][2]) / h[i - 1] else Vector3.zero
		local prawa = if i < n then (kl[i + 1][2] - kl[i][2]) / h[i] else Vector3.zero
		local a, g = (if i > 1 then h[i - 1] else 0), (if i < n then h[i] else 0)
		local b, r = 2 * (a + g), (prawa - lewa) * 6
		if i > 1 then
			local m = b - a * c[i - 1]
			c[i], d[i] = g / m, (r - d[i - 1] * a) / m
		else
			c[i], d[i] = g / b, r / b
		end
	end
	M[n] = d[n]
	for i = n - 1, 1, -1 do M[i] = d[i] - M[i + 1] * c[i] end
	return function(t)
		if t <= kl[1][1] then return kl[1][2] elseif t >= kl[n][1] then return kl[n][2] end
		local i = 1
		while kl[i + 1][1] < t do i += 1 end
		local H, a, b = h[i], kl[i + 1][1] - t, t - kl[i][1]
		return M[i] * (a * a * a / (6 * H)) + M[i + 1] * (b * b * b / (6 * H))
			+ (kl[i][2] / H - M[i] * (H / 6)) * a + (kl[i + 1][2] / H - M[i + 1] * (H / 6)) * b
	end
end
-- Gładka krzywa przez punkty pkt[0..n], s od 0 do 1 (poza zakresem przedłużona prosto).
function Klocki.przez(pkt, n)
	return function(s)
		if s <= 0 then return pkt[0] + (pkt[1] - pkt[0]) * (s * n) end
		if s >= 1 then return pkt[n] + (pkt[n] - pkt[n - 1]) * ((s - 1) * n) end
		local i = min(n - 1, math.floor(s * n))
		local x = s * n - i
		local b, c = pkt[i], pkt[i + 1]
		local a, d = pkt[i - 1] or (b * 2 - c), pkt[i + 2] or (c * 2 - b)
		return (b * 2 + (c - a) * x + (a * 2 - b * 5 + c * 4 - d) * (x * x) + (b * 3 - a - c * 3 + d) * (x * x * x)) * 0.5
	end
end

function Klocki.kamera(p) kameraPoz = p end
Klocki.gladko, Klocki.udzial, Klocki.wyjscie, Klocki.sprezyscie, Klocki.mix, Klocki.los, Klocki.klucze = gladko, udzial, wyjscie, sprezyscie, mix, los, klucze
Klocki.Wstega, Klocki.Smuga, Klocki.zaczep = Wstega, Smuga, zaczep
return Klocki
