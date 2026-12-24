--!native
-- Kotek-piłkarz: rudy kot gracza z BLOCKY & CRYCKET (DaneKota.luau powstaje z modelu gry), w stroju i słuchawkach z arkusza.
-- Każda kość to jedna albo dwie siatki. Stopy mają własne tory, kolana liczy odwrotna kinematyka.
local AssetService = game:GetService("AssetService")
local L = require(script.Parent.Klocki)
local Dane = require(script.Parent.DaneKota)
local gladko, klucze, mix, udzial = L.gladko, L.klucze, L.mix, L.udzial
local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, rad, pi, min, max, sqrt = math.sin, math.cos, math.rad, math.pi, math.min, math.max, math.sqrt
local P = {}
P.__index = P
local UDO, GOLEN, KOSTKA = 0.30, 0.27, 0.18
P.SKALA = 1.6

-- czas, przód, wysokość bioder, obrót ku kamerze, pochylenie, skręt barków, prawa ręka (przód, bok, łokieć), lewa ręka, głowa: obrót, pochylenie
local CIALO = {
	{ 0.00, -4.60, 1.10, 44, 4, 0, -10, 12, 20, 10, 12, 20, 6, 0 },
	{ 0.95, -4.60, 1.06, 47, 7, 3, -16, 18, 30, 16, 18, 30, 6, -4 },
	{ 1.70, -4.65, 1.02, 40, 10, -3, -26, 22, 50, 24, 22, 50, 2, -4 },
	{ 2.10, -4.78, 0.92, 28, 17, 6, -46, 24, 66, 36, 24, 60, 0, 4 },
	{ 2.42, -3.90, 1.12, 18, 13, -8, 38, 24, 60, -38, 26, 50, 0, 2 },
	{ 2.74, -2.95, 1.04, 40, -2, -24, -30, 74, 14, 30, 82, 10, 4, 4 },
	{ 3.00, -2.50, 1.24, 36, -14, 8, -52, 72, 14, 30, 84, 10, -4, 4 },
	{ 3.16, -2.20, 1.46, 36, -20, 8, -62, 80, 10, 40, 84, 10, -10, 4 },
	{ 3.45, -1.92, 1.32, 36, -7, 6, -44, 66, 16, 30, 66, 20, -10, 0 },
	{ 3.75, -1.82, 1.02, 36, 10, 2, -8, 38, 40, 8, 40, 40, -8, -4 },
	{ 4.20, -1.85, 1.10, 38, 2, 0, 10, 24, 50, -8, 24, 40, -6, 6 },
	{ 4.52, -1.85, 0.90, 20, 12, 0, -30, 26, 40, -30, 26, 40, 0, 2 },
	{ 4.80, -1.85, 1.14, 50, -6, 0, 158, 46, 8, 158, 46, 8, 4, 10 },
	{ 5.14, -1.85, 0.94, 56, 6, 0, 110, 40, 50, 110, 40, 50, 6, 0 },
	{ 5.44, -1.85, 1.14, 58, -6, 0, 164, 48, 6, 164, 48, 6, 6, 10 },
	{ 5.80, -1.85, 0.98, 56, 4, 0, 120, 34, 60, 40, 30, 70, 6, 2 },
	{ 6.20, -1.85, 1.08, 54, -3, -6, 166, 16, 8, -14, 36, 70, 6, 6 },
	{ 6.95, -1.85, 1.07, 52, -2, -5, 163, 17, 12, -12, 34, 68, 6, 5 },
	{ 7.14, -1.95, 0.92, 48, 12, 0, 30, 22, 40, 20, 20, 40, 6, 0 },
	{ 7.32, -2.60, 1.12, 46, 0, 0, -30, 34, 20, -30, 34, 20, 6, 0 },
	{ 7.52, -3.20, 0.94, 46, 9, 0, 14, 22, 36, 14, 22, 36, 6, -2 },
	{ 7.70, -4.00, 1.12, 45, 0, 0, -26, 32, 20, -26, 32, 20, 6, 0 },
	{ 7.92, -4.60, 0.96, 44, 8, 0, 6, 16, 30, 12, 16, 30, 6, -2 },
	{ 8.40, -4.60, 1.10, 44, 4, 0, -10, 12, 20, 10, 12, 20, 6, 0 },
}
-- czas, przód, wysokość kostki, obrót stopy
local LEWA = {
	{ 0, -4.42, 0.29, 28 }, { 2.40, -4.42, 0.29, 28 }, { 2.57, -3.35, 0.62, 12 }, { 2.74, -2.58, 0.29, 0 }, { 2.98, -2.54, 0.32, 0 }, { 3.16, -2.42, 0.60, 0 },
	{ 3.40, -2.24, 0.52, 0 }, { 3.60, -2.10, 0.29, 0 }, { 4.50, -2.10, 0.29, 0 }, { 4.76, -2.05, 0.29, 44 }, { 7.14, -2.05, 0.29, 44 }, { 7.50, -3.05, 0.29, 36 }, { 7.54, -3.05, 0.29, 36 }, { 7.90, -4.42, 0.29, 28 }, { 8.4, -4.42, 0.29, 28 },
}
local PRAWA = {
	{ 0, -4.86, 0.29, 52 }, { 2.12, -4.86, 0.29, 52 }, { 2.27, -4.30, 0.60, 30 }, { 2.42, -3.62, 0.29, 10 }, { 2.52, -3.66, 0.36, 8 }, { 2.78, -3.74, 0.98, 4 },
	{ 2.91, -2.65, 0.58, 0 }, { 3.00, -1.95, 0.74, 0 }, { 3.10, -1.60, 1.42, 0 }, { 3.22, -1.50, 1.78, 0 }, { 3.32, -1.46, 1.66, 0 }, { 3.55, -1.42, 0.70, 4 }, { 3.74, -1.42, 0.29, 8 },
	{ 4.50, -1.42, 0.29, 8 }, { 4.76, -1.62, 0.29, 62 }, { 7.14, -1.62, 0.29, 62 }, { 7.50, -3.40, 0.29, 56 }, { 7.54, -3.40, 0.29, 56 }, { 7.90, -4.86, 0.29, 52 }, { 8.4, -4.86, 0.29, 52 },
}
-- podskoki: początek, koniec, wysokość (radość po golu i dwa susy z powrotem)
local SKOKI = { { 4.62, 5.02, 1.15 }, { 5.24, 5.66, 1.35 }, { 7.16, 7.48, 0.70 }, { 7.56, 7.88, 0.70 } }
local function podskok(t)
	local h = 0
	for _, s in SKOKI do
		local x = udzial(s[1], s[2], t)
		h += s[3] * 4 * x * (1 - x)
	end
	return h
end

local function hex(s) return Color3.fromHex(s) end
function P.nowy(dom, skala, wzor) -- wzor: gotowy kotek, z którego plansza kopiuje siatki
	local portret = wzor ~= nil
	local s = setmetatable({ k = skala, cz = {}, st = {}, rodz = {} }, P)
	for _, d in Dane.kosci do s.st[d[1]], s.rodz[d[1]] = V3(d[3], d[4], d[5]), d[2] end
	if wzor then
		for _, c in wzor.cz do
			if not (c.k:find("Leg") or c.k:find("Foot")) then
				local m = c.m:Clone()
				m.Size, m.Parent = c.m.Size * (skala / wzor.k), dom
				table.insert(s.cz, { m = m, k = c.k })
			end
		end
	else
		for _, d in Dane.siatki do
			local em = AssetService:CreateEditableMesh()
			local r = 0
			for _, x in d.v do r = max(r, math.abs(x) / 1000) end
			L.naroza(em, r + 0.02)
			local kol = {}
			for i, b in Dane.barwy do kol[i] = em:AddColor(hex(b), 1) end
			local function w(i) return em:AddVertex(V3(d.v[i * 3 - 2], d.v[i * 3 - 1], d.v[i * 3]) / 1000) end
			for i = 1, #d.t, 4 do
				local c = kol[d.t[i + 3]]
				em:SetFaceColors(em:AddTriangle(w(d.t[i]), w(d.t[i + 1]), w(d.t[i + 2])), { c, c, c })
			end
			local m = L.czesc(em, if d.neon then Enum.Material.Neon else Enum.Material.SmoothPlastic, 0)
			if d.neon then m.Color = RGB(205, 205, 210) end
			m.Name, m.Size, m.Parent = "Kotek", m.Size * skala, dom
			table.insert(s.cz, { m = m, k = d.kosc })
		end
	end
	if portret then
		s.pow = {}
		local function klocek(rozm, kolor, mat)
			local p = Instance.new("Part")
			p.Name, p.Size, p.Color, p.Material = "Kotek", rozm, kolor, mat or Enum.Material.SmoothPlastic
			p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
			p.Parent = dom
			return p
		end
		for _, x in { -0.43, 0.43 } do
			table.insert(s.pow, { x = x, lid = klocek(V3(0.42, 0.5, 0.04), hex("F28A2E")), rz = klocek(V3(0.44, 0.06, 0.05), hex("1B1625")), sw = klocek(V3(0.22, 0.09, 0.02), hex("7FEBFF"), Enum.Material.Neon) })
		end
	end
	return s
end

function P:ustaw_miejsce(O, przod, prawo) self.O, self.f, self.r = O, przod, prawo end
function P:but(t) -- czubek prawej łapy
	return self.O + self.f * (klucze(PRAWA, t, 2) + 0.7) + self.r * (0.3 * self.k) + V3(0, klucze(PRAWA, t, 3), 0)
end
function P:_poloz(R) for _, c in self.cz do c.m.CFrame = R[c.k] end end
function P:_od(a, b) return CF((self.st[b] - self.st[a]) * self.k) end -- staw b względem stawu a, w spoczynku

-- uszy, ogon i ręce: wspólne dla całej postaci i zbliżenia
function P:_dodatki(R, t, ucho, ogon)
	for i, n in { "LeftEar", "RightEar" } do
		local z = if i == 1 then 1 else -1
		R[n] = R.Head * self:_od("Head", n) * CFrame.Angles(rad(ucho + 2.5 * sin(t * 2 * pi / 8.4 * 9 + i)), 0, rad(z * 3 * sin(t * 2 * pi / 8.4 * 7 + i * 2)))
	end
	if ogon then
		local w = 2 * pi / 8.4
		R.Tail = R.LowerTorso * self:_od("LowerTorso", "Tail") * CFrame.Angles(rad(6 * sin(t * w * 6)), rad(14 * sin(t * w * 6 + 0.6) + ogon), 0)
		R.TailTip = R.Tail * self:_od("Tail", "TailTip") * CFrame.Angles(rad(9 * sin(t * w * 6 - 0.7)), 0, rad(12 * sin(t * w * 6 - 0.4)))
	end
end
function P:_reka(R, n, przod, bok, lok)
	local z = if n == "Right" then 1 else -1
	local bark = R.UpperTorso * self:_od("UpperTorso", n .. "UpperArm") * CFrame.Angles(rad(przod), 0, rad(z * bok))
	R[n .. "UpperArm"] = bark
	R[n .. "LowerArm"] = bark * self:_od(n .. "UpperArm", n .. "LowerArm") * CFrame.Angles(rad(lok), 0, 0)
	R[n .. "Hand"] = R[n .. "LowerArm"] * self:_od(n .. "LowerArm", n .. "Hand") * CFrame.Angles(rad(lok * 0.15), 0, 0)
end

function P:portret(gl, t, otw)
	local R = {}
	R.Head = gl * CF(0, -0.75 * self.k, 0)
	R.UpperTorso = R.Head * CFrame.Angles(rad(4), rad(-10), 0) * CF(0, 0.012 * sin(t * 3), 0) * self:_od("UpperTorso", "Head"):Inverse()
	R.LowerTorso = R.UpperTorso * self:_od("LowerTorso", "UpperTorso"):Inverse()
	self:_reka(R, "Right", -6, 14, 24)
	self:_reka(R, "Left", -6, 14, 24)
	self:_dodatki(R, t, mix(-14, 3, otw), 0)
	for _, p in self.pow do
		local h = mix(0.50, 0.10, otw)
		p.lid.Size = V3(0.42, h, 0.04) * self.k
		p.lid.CFrame = gl * CF(V3(p.x, 0.37 - h / 2, -0.835) * self.k)
		p.rz.CFrame = gl * CF(V3(p.x, 0.37 - h, -0.838) * self.k) * CFrame.Angles(0, 0, rad(if p.x > 0 then 7 else -7) * otw)
		p.sw.Size = V3(0.22, 0.09 * max(0.05, otw), 0.02) * self.k
		p.sw.CFrame = gl * CF(V3(p.x, -0.03, -0.80 - 0.02 * otw) * self.k)
	end
	self:_poloz(R)
end

function P:ustaw(t, D)
	local W, k = 2 * pi / D, {}
	for i = 2, 14 do k[i] = klucze(CIALO, t, i) end
	local od = sin(t * W * 5) * (1 - gladko(1.9, 2.2, t) * (1 - gladko(5.9, 6.3, t)))
	local sk = podskok(t)
	local alfa = rad(k[4])
	local przod = self.f * cos(alfa) + self.r * sin(alfa)
	local K = self.k
	local R = {}
	R.LowerTorso = CFrame.lookAlong(self.O + self.f * k[2] + V3(0, k[3] + sk + 0.02 * od, 0), przod) * CFrame.Angles(rad(-k[5] * 0.35), 0, 0)
	R.UpperTorso = R.LowerTorso * self:_od("LowerTorso", "UpperTorso") * CFrame.Angles(rad(-k[5] * 0.75), rad(k[6]), 0) * CF(0, 0.015 * od, 0)
	R.Head = R.UpperTorso * self:_od("UpperTorso", "Head") * CFrame.Angles(0, rad(-k[6] * 0.8 + k[13]), 0) * CFrame.Angles(rad(k[5] * 0.85 + k[14]), 0, rad(1.5 * od))
	self:_reka(R, "Right", k[7], k[8], k[9])
	self:_reka(R, "Left", k[10], k[11], k[12])
	self:_dodatki(R, t, -16 * gladko(2.7, 3.0, t) * (1 - gladko(3.3, 3.8, t)), 20 * gladko(2.6, 3.1, t) * (1 - gladko(3.4, 4.2, t)))
	local bio = R.LowerTorso
	for i, n in { "Right", "Left" } do
		local z = if i == 1 then 1 else -1
		local tor = if i == 1 then PRAWA else LEWA
		local wys = klucze(tor, t, 3)
		local st = self.O + self.f * klucze(tor, t, 2) + self.r * (0.3 * K * z) + V3(0, wys + sk * 0.92, 0)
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
		local as = rad(klucze(tor, t, 4))
		local kier = self.f * cos(as) + self.r * sin(as)
		local lot = if i == 1 then gladko(2.50, 2.76, t) * (1 - gladko(3.36, 3.66, t)) else 0
		local g = (kol - st).Unit -- w locie stopa przedłuża goleń; jeden kąt zamiast Lerp, który przy zamachu przeskakiwał na drugą stronę
		local ug = math.deg(math.atan2(g:Dot(przod), g.Y))
		if ug < -130 then ug += 360 end
		local kat = mix(-24 * min(1, (wys - 0.29) * 2 + sk * 1.2), -ug - 34, lot)
		R[n .. "Foot"] = CFrame.lookAlong(st, kier:Lerp(przod, lot)) * CFrame.Angles(rad(kat), 0, 0)
	end
	self:_poloz(R)
end
return P
