--!native
--!optimize 2
-- Kotek na boisku: ten sam model co w pojedynkach (DaneKota / DaneBramkarza), ale poza wynika z ruchu, a nie z osi czasu.
-- `ustaw(cf, s)`: cf stoi na posadzce i patrzy przed kotka; s opisuje chwilę (patrz lista przy funkcji).
local AssetService = game:GetService("AssetService")
local Wspolne = game:GetService("ReplicatedStorage"):WaitForChild("Pojedynek"):WaitForChild("Wspolne")
local L = require(Wspolne:WaitForChild("Klocki"))
local gladko, mix = L.gladko, L.mix
local V3, CF, KAT = Vector3.new, CFrame.new, CFrame.Angles
local sin, cos, rad, pi, max, min, sqrt, exp, abs = math.sin, math.cos, math.rad, math.pi, math.max, math.min, math.sqrt, math.exp, math.abs
local Y = Vector3.yAxis
local P = {}
P.__index = P
P.SKALA = 1.6
local UDO, GOLEN = 0.30, 0.27
local CZLONY, DL = 8, 0.33 -- szalik
local POD = CF(0, -600, 0) -- tu czekają części, zanim dostaną pierwszą pozę; w środku świata byłoby je widać na boisku

local function klocek(dom, rozm, kolor)
	local p = Instance.new("Part")
	p.Name, p.Size, p.Color, p.Material = "Kotek", rozm, Color3.fromHex(kolor), Enum.Material.SmoothPlastic
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	p.CFrame, p.Parent = POD, dom
	return p
end
function P.nowa(dane, rodzic, szalik)
	local dom = Instance.new("Folder")
	dom.Name = "Kotek"
	local s = setmetatable({ dom = dom, k = P.SKALA, cz = {}, st = {}, oczy = {}, konce = {}, mrug = 2 }, P)
	for _, d in dane.kosci do s.st[d[1]] = V3(d[3], d[4], d[5]) end
	for _, d in dane.siatki do
		local em = L.siatka()
		local r = 0
		for _, x in d.v do r = max(r, abs(x) / 1000) end
		L.naroza(em, r + 0.02)
		local kol = {}
		for i, b in dane.barwy do kol[i] = em:AddColor(Color3.fromHex(b), 1) end
		local function w(i) return em:AddVertex(V3(d.v[i * 3 - 2], d.v[i * 3 - 1], d.v[i * 3]) / 1000) end
		for i = 1, #d.t, 4 do
			local c = kol[d.t[i + 3]]
			em:SetFaceColors(em:AddTriangle(w(d.t[i]), w(d.t[i + 1]), w(d.t[i + 2])), { c, c, c })
		end
		local m = L.czesc(em, if d.neon then Enum.Material.Neon else Enum.Material.SmoothPlastic, 0)
		if d.neon then m.Color = Color3.fromRGB(205, 205, 210) end
		m.Name, m.Size, m.CFrame, m.Parent = "Kotek", m.Size * s.k, POD, dom
		table.insert(s.cz, { m = m, k = d.kosc, b = m.Size })
	end
	for _, x in { -0.43, 0.43 } do
		table.insert(s.oczy, { x = x, lid = klocek(dom, V3(0.42, 0.5, 0.05), "F28A2E"), a = klocek(dom, V3(0.27, 0.08, 0.04) * s.k, "1B1625"), b = klocek(dom, V3(0.27, 0.08, 0.04) * s.k, "1B1625") })
	end
	for q = 1, if szalik then 2 else 0 do
		local k = { bok = if q == 1 then 0.42 else -0.10, op = q * 0.7, cz = {}, p = {} }
		for i = 1, CZLONY do
			k.cz[i] = klocek(dom, V3(DL + 0.07, if i == CZLONY then 0.44 else 0.50 - 0.05 * (q - 1), 0.17) * s.k, if i == CZLONY - 1 then "F2B544" elseif i % 2 == 0 then "A41A32" else "CE263C")
		end
		s.konce[q] = k
	end
	-- miękki cień na trawie
	local c = Instance.new("Part")
	c.Name, c.Shape, c.Size, c.Color, c.Material, c.Transparency = "Cien", Enum.PartType.Cylinder, V3(0.04, 3.4, 3.4), Color3.fromRGB(38, 62, 96), Enum.Material.SmoothPlastic, 0.62
	c.Anchored, c.CanCollide, c.CanTouch, c.CanQuery, c.CastShadow, c.Parent = true, false, false, false, false, dom
	s.cien = c
	dom.Parent = rodzic
	return s
end
function P:_od(a, b) return CF((self.st[b] - self.st[a]) * self.k) end

function P:_reka(R, n, przod, bok, lok, wyd)
	wyd = (wyd or 0) * self.k
	local z = if n == "Right" then 1 else -1
	local bark = R.UpperTorso * self:_od("UpperTorso", n .. "UpperArm") * KAT(rad(przod), 0, rad(z * bok))
	R[n .. "UpperArm"] = bark
	R[n .. "LowerArm"] = bark * CF(0, -0.55 * wyd, 0) * self:_od(n .. "UpperArm", n .. "LowerArm") * KAT(rad(lok), 0, 0)
	R[n .. "Hand"] = R[n .. "LowerArm"] * CF(0, -0.45 * wyd, 0) * self:_od(n .. "LowerArm", n .. "Hand") * KAT(rad(lok * 0.15), 0, 0)
end
-- udo i goleń do kostki `st` (odwrotna kinematyka)
function P:_noga(R, n, st)
	local K, bio = self.k, R.LowerTorso
	local H = (bio * self:_od("LowerTorso", n .. "UpperLeg")).Position
	local d = st - H
	local U, G = UDO * K, GOLEN * K
	local dl = math.clamp(d.Magnitude, 0.15 * K, U + G - 0.004)
	local e = d.Unit
	st = H + e * dl
	local x0 = (U * U - G * G + dl * dl) / (2 * dl)
	local kol = H + e * x0 + bio.RightVector:Cross(e).Unit * sqrt(max(0, U * U - x0 * x0))
	local function kosc(p, q)
		local y = (p - q).Unit
		local x = bio.RightVector
		return CFrame.fromMatrix(p, (x - y * x:Dot(y)).Unit, y)
	end
	R[n .. "UpperLeg"], R[n .. "LowerLeg"] = kosc(H, kol), kosc(kol, st)
	return st, kol
end

-- Książka: `niesie` 0–1 przyciska ją lewą łapą do boku, `czyta` 0–1 trzyma ją przed sobą w obu łapach.
-- s.lapy = { Right = CFrame, Left = CFrame, lokiec = 0–1 prawy łokieć w bok }: gdzie w świecie mają być dłonie; s.glowa = { w górę, w lewo } w stopniach.
-- Ręce mogą się wydłużyć (rysunkowo), więc dłoń zawsze dochodzi do celu, a człony się nie rozłączają.
local OGON_KSIAZKA = 32 -- ogon omija książkę niesioną z lewej
local UCHWYT = CF(-1.93, 0.02, -0.10) * KAT(rad(4), 0, rad(-3)) -- nadgarstek lewej łapy przy książce pod pachą, w układzie tułowia
function P:_ksiazka(R, s, czy, nie)
	local K = self.k
	local tul = R.UpperTorso
	if czy > 0 then -- barki idą za łapami, głowa cofa się i chowa brodę, żeby nie zasłaniać stron
		local nowy = tul * KAT(rad(-13 * czy), 0, 0)
		local d = nowy * tul:Inverse()
		R.UpperTorso = nowy
		for _, n in { "Right", "Left" } do for _, c in { "UpperArm", "LowerArm", "Hand" } do R[n .. c] = d * R[n .. c] end end
		local g = s.glowa or { -14, 0 }
		local cel = nowy * self:_od("UpperTorso", "Head") * KAT(rad(13), 0, 0) * CF(0, -0.17 * K, 0.24 * K) * KAT(0, rad(g[2]), 0) * KAT(rad(g[1]), 0, rad(-0.25 * g[2]))
		R.Head = R.Head:Lerp(cel, czy)
		tul = nowy
	end
	local dl = self.dlugie or {}
	self.dlugie = if czy > 0 or nie > 0 then dl else nil
	for i, n in { "Right", "Left" } do
		local z = if i == 1 then 1 else -1
		local w = if n == "Left" then max(czy, nie) else czy
		local g, l, h = n .. "UpperArm", n .. "LowerArm", n .. "Hand"
		local sg, sl = 1, 1
		if w > 0 then
			local A, E0, W0 = R[g].Position, R[l].Position, R[h]
			local cel = s.lapy and s.lapy[n]
			if n == "Left" and nie > 0 then
				local pod = tul * UCHWYT
				cel = if cel and czy > 0 then pod:Lerp(cel, czy / (czy + nie)) else pod
			end
			local H = if cel then W0:Lerp(cel, w) else W0
			local a, b = (self.st[l] - self.st[g]).Magnitude * K, (self.st[h] - self.st[l]).Magnitude * K
			local d = H.Position - A
			local D = max(0.05, d.Magnitude)
			local roz = max(1, D / (mix(0.96, 0.88, czy) * (a + b)))
			local a1, b1 = a * roz, b * roz
			local x0 = math.clamp((a1 * a1 - b1 * b1 + D * D) / (2 * D), -a1, a1)
			local e = d / D
			local bok = max(nie * (1 - czy), s.lapy and s.lapy.lokiec and z > 0 and s.lapy.lokiec or 0)
			local wb = tul.XVector * (z * mix(0.5, 1, bok)) - tul.YVector * mix(0.8, 0.1, bok) -- łokcie w dół i na boki
			wb = (wb - e * wb:Dot(e)).Unit
			local E = E0:Lerp(A + e * x0 + wb * sqrt(max(0, a1 * a1 - x0 * x0)), w)
			local function kosc(p, q, wz)
				local y = p - q
				y = if y.Magnitude > 1e-3 then y.Unit else wz.YVector
				local x = wz.XVector
				return CFrame.fromMatrix(p, (x - y * x:Dot(y)).Unit, y)
			end
			sg, sl = max(1, (E - A).Magnitude / a), max(1, (H.Position - E).Magnitude / b)
			R[g], R[l], R[h] = kosc(A, E, R[g]), kosc(E, H.Position, R[l]:Lerp(H, 0.5 * w)), H
		end
		dl[g], dl[l] = sg, sl
	end
	for _, c in self.cz do
		local x = dl[c.k]
		if x and x ~= c.dl then
			c.dl = x
			c.m.Size = V3(c.b.X, c.b.Y * x, c.b.Z)
		end
	end
end

-- s.t czas (s), s.dt; s.bieg 0–1 siła biegu; s.faza faza kroku (rad); s.stopa 0–1 dreptanie przy piłce w miejscu;
-- s.skret −1…1 pochylenie w zakręcie; s.bok −1…1 krok w bok (bramkarz); s.skok wysokość; s.zamach 0–1 zamach prawą nogą, s.kop 0–1 kopnięcie;
-- s.radosc, s.smutek, s.broni, s.trzyma 0–1 pozy; s.wzrok kąt głowy w poziomie (rad); s.ped wektor prędkości w świecie (szalik)
function P:ustaw(cf, s)
	local K, t = self.k, s.t
	local b, a, br = s.bieg or 0, s.faza or 0, s.broni or 0
	local ra, sm, dr, sk = s.radosc or 0, s.smutek or 0, s.stopa or 0, s.skok or 0
	local za, ko, tr = s.zamach or 0, s.kop or 0, s.trzyma or 0
	local bok = s.bok or 0
	local spok = 1 - max(b, ra)
	local od = sin(t * 2.6)
	local kucki = 0.10 * br + 0.10 * za + 0.06 * dr * abs(cos(a))
	local wys = 1.12 - kucki + 0.02 * od * spok + b * 0.13 * abs(sin(a)) + 0.05 * abs(bok) * abs(sin(a))
	local pochyl = 5 + 13 * b + 10 * br - 16 * za + 6 * ko + 10 * sm - 8 * ra
	local barki = 11 * b * cos(a) + 26 * za - 30 * ko + 4 * br * sin(t * 3.1)
	local mied = cf * CF(0.10 * bok * sin(a) + 0.07 * dr * cos(a), wys + sk, 0) * KAT(0, rad(-7 * b * cos(a)), rad(-9 * (s.skret or 0) - 6 * bok)) * KAT(rad(-pochyl * 0.35), 0, 0)
	local R = { LowerTorso = mied }
	R.UpperTorso = mied * self:_od("LowerTorso", "UpperTorso") * KAT(rad(-pochyl * 0.75), rad(barki), 0) * CF(0, 0.015 * od, 0)
	local wzrok = math.clamp(math.deg(s.wzrok or 0), -55, 55)
	R.Head = R.UpperTorso * self:_od("UpperTorso", "Head") * KAT(0, rad(-barki * 0.8 + wzrok), 0) * KAT(rad(pochyl * 0.85 - 7 * dr - 12 * sm + 8 * ra - 5 * b), 0, rad(1.5 * od * spok + 3 * b * sin(a)))
	-- ręce: bieg na przemian z nogami, radość w górze, bramkarz szeroko
	for i, n in { "Right", "Left" } do
		local z = if i == 1 then 1 else -1
		local mach = -z * cos(a)
		local p = mix(-8 + 4 * od, 52 * mach - 6, b)
		local q = mix(12, 16, b)
		local l = mix(22, 72, b)
		p, q, l = mix(p, 6 + 10 * mach, dr), mix(q, 30, dr), mix(l, 46, dr)
		p, q, l = mix(p, 46 + 7 * sin(t * 5 + i), br), mix(q, 42, br), mix(l, 46, br)
		p, q, l = mix(p, 160 + 8 * sin(t * 13), ra), mix(q, 40, ra), mix(l, 8, ra)
		p, q, l = mix(p, 6, sm), mix(q, 8, sm), mix(l, 10, sm)
		p, q = mix(p, if i == 1 then -46 else 40, max(za, ko)), mix(q, 60, max(za, ko))
		p, q, l = mix(p, 34 + 2 * od, tr), mix(q, -10, tr), mix(l, 58, tr) -- trzyma coś przed sobą
		self:_reka(R, n, p, q, l, 0)
	end
	local czy, nie = s.czyta or 0, s.niesie or 0
	if czy > 0 or nie > 0 or self.dlugie then self:_ksiazka(R, s, czy, nie) end
	-- uszy i ogon
	for i, n in { "LeftEar", "RightEar" } do
		local z = if i == 1 then 1 else -1
		R[n] = R.Head * self:_od("Head", n) * KAT(rad(-14 * b - 20 * sm + 2.5 * sin(t * 6 + i) + 5 * b * sin(2 * a)), 0, rad(z * (3 * sin(t * 4.7 + i * 2) + 8 * sm)))
	end
	R.Tail = R.LowerTorso * self:_od("LowerTorso", "Tail") * KAT(rad(6 * sin(t * 4) + 16 * b), rad(16 * sin(t * 4 + 0.6) + 12 * ra * sin(t * 15) + OGON_KSIAZKA * nie), 0)
	R.TailTip = R.Tail * self:_od("Tail", "TailTip") * KAT(rad(9 * sin(t * 4 - 0.7)), 0, rad(12 * sin(t * 4 - 0.4)))
	-- stopy: w biegu elipsa, przy piłce małe tupnięcia, w kopnięciu prawa noga idzie daleko w tył i w przód
	for i, n in { "Right", "Left" } do
		local z = if i == 1 then 1 else -1
		local f = a + (if i == 1 then 0 else pi)
		local przod = 0.95 * b * cos(f) + 0.30 * dr * max(0, cos(f))
		local wys0 = 0.29 + 0.72 * b * max(0, -sin(f)) + 0.34 * dr * max(0, cos(f)) + 0.35 * abs(bok) * max(0, -sin(f))
		local szer = (0.30 + 0.20 * br) * K * z + 0.55 * bok * cos(f)
		if i == 1 then
			przod, wys0 = mix(przod, -1.15, za), mix(wys0, 0.95, za)
			przod, wys0 = mix(przod, 1.25, ko), mix(wys0, 0.85, ko)
		end
		local st = cf * V3(szer, wys0 + sk * 0.92, -przod)
		local kol
		st, kol = self:_noga(R, n, st)
		local palce = -26 * min(1, max(0, wys0 - 0.29) * 1.4 + sk) * (if i == 1 then 1 - ko else 1) + (if i == 1 then 30 * ko else 0)
		R[n .. "Foot"] = CFrame.lookAlong(st, cf.LookVector) * KAT(0, rad(-z * (6 + 10 * br)), 0) * KAT(rad(palce), 0, 0)
	end
	for _, c in self.cz do c.m.CFrame = R[c.k] or R.Head end
	-- oczy: mruganie, roześmiane po golu
	if t > self.mrug + 0.16 then self.mrug = t + 1.6 + 2.6 * math.random() end
	local m = max(1 - abs(t - self.mrug - 0.08) / 0.08, 0)
	local z = max(min(1, m * 1.6), ra, 0.5 * sm)
	for _, o in self.oczy do
		local h = 0.52 * z
		for _, p in { o.lid, o.a, o.b } do p.Transparency = if z < 0.05 then 1 else 0 end
		o.lid.Size = V3(0.42, max(0.02, h), 0.05) * K
		o.lid.CFrame = R.Head * CF(V3(o.x, 1.13 - h / 2, -0.825) * K)
		for q, p in { o.a, o.b } do
			local zn = if q == 1 then -1 else 1
			p.CFrame = R.Head * CF(V3(o.x + zn * 0.095, 1.13 - h * 0.56 - 0.01, -0.852) * K) * KAT(0, 0, rad(-zn * 32 * gladko(0.75, 1, z)))
		end
	end
	self:_szalik(R.UpperTorso, s.ped or Vector3.zero, t, s.dt or 1 / 60)
	local g = 1 - 0.25 * min(1, sk / 2)
	self.cien.Size = V3(0.04, 3.4 * g, 3.4 * g)
	self.cien.CFrame = cf * CF(0, 0.05, 0) * KAT(0, 0, pi / 2)
	self.R = R
end
-- Szalik: lina zaczepiona o kark. Każdy człon trzyma długość, a wiatr z biegu ciągnie go do tyłu.
function P:_szalik(tul, ped, t, dt)
	local K = self.k
	for _, k in self.konce do
		local kark = tul * (V3(k.bok, 0.78, 0.86) * K)
		local tyl = (tul.ZVector * V3(1, 0, 1)).Unit
		local bok = tyl:Cross(Y)
		local wiatr = min(1, ped.Magnitude / 16)
		local p = kark
		for i = 1, CZLONY do
			local s = i / CZLONY
			local cel = p + (tyl * mix(0.55, 1, wiatr) - ped * 0.03 * s + V3(0, mix(-0.75, 0.06, wiatr) + 0.30 * sin(t * mix(4, 11, wiatr) - i * 0.85 + k.op * 2.2) * (0.4 + 0.6 * wiatr), 0)
				+ bok * (0.24 * sin(t * mix(3, 7, wiatr) - i * 0.7 + k.op) + 0.10 * k.op)).Unit * (DL * K)
			local stary = k.p[i] or cel
			local q = stary:Lerp(cel, 1 - exp(-dt * mix(22, 9, s)))
			q = p + (q - p).Unit * (DL * K)
			if q.Y < 0.35 then q = V3(q.X, 0.35, q.Z) end
			local x = (q - p).Unit
			local g = (Y + bok * (0.35 + 0.30 * sin(t * 5 - i * 0.6 + k.op))).Unit
			k.cz[i].CFrame = CFrame.fromMatrix((p + q) / 2, x, (g - x * g:Dot(x)).Unit)
			k.p[i] = q
			p = q
		end
	end
end
function P:pokaz(tak, rodzic) self.dom.Parent = if tak then rodzic else nil end
function P:usun() self.dom:Destroy() end
return P
