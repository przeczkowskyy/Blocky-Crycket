--!native
-- Strzelec Zero Hour: rudy kot z BLOCKY & CRYCKET w stroju zegarmistrza (DaneKota.luau), z zegarkiem w lewej łapie. Kończy inaczej po golu i po obronie.
-- Ten sam kod rusza złote echa (`P.echo`): pozy z chwili kopnięcia, przestawione w inne miejsce.
-- Budowę, rękę, nogę i portret bierze stąd także Bramkarz.luau.
-- Każda kość to jedna albo dwie siatki. Stopy mają własne tory, kolana liczy odwrotna kinematyka.
local AssetService = game:GetService("AssetService")
local L = require(script.Parent.Klocki)
local DaneK = require(script.Parent.DaneKota)
local Czas = require(script.Parent.Czas)
local gladko, klucze, mix, udzial = L.gladko, L.klucze, L.mix, L.udzial
local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, rad, pi, min, max, sqrt = math.sin, math.cos, math.rad, math.pi, math.min, math.max, math.sqrt
local P = {}
P.__index = P
local UDO, GOLEN = 0.30, 0.27
P.SKALA = 1.6

-- Zamach i kopnięcie są z Sonic Fracture. MAPA przelicza czas efektu na czas kluczy (przy samym kopnięciu 1:1).
P.DLUGOSC = 10.45
-- 2,68–3,04: czas stoi, kotek zastyga z łapą na piłce; potem noga idzie dalej. Od 10,35 klucze biegną równo z czasem (czas = klucz + 5,55).
local MAPA = { { 0, 0 }, { 0.80, 0.92 }, { 1.25, 1.40 }, { 1.78, 2.10 }, { 2.68, 3.00 }, { 3.04, 3.03 }, { 3.22, 3.20 }, { 3.52, 3.50 }, { 4.2, 4.15 }, { 5.0, 4.30 }, { 6.0, 4.42 }, { 9.9, 4.52 }, { 10.35, 4.80 }, { 10.6, 5.05 }, { 16, 10.45 } }
function P.czas(t) return klucze(MAPA, t, 2) end
-- czas, przód, wysokość bioder, obrót w prawo od kierunku strzału, pochylenie, skręt barków, prawa ręka (przód, bok, łokieć), lewa ręka, głowa: obrót, pochylenie
local CIALO = {
	{ 0.00, -4.60, 1.10, 44, 4, 0, -10, 12, 20, 46, 50, 38, 6, -2 }, -- patrzy na zegarek w lewej łapie
	{ 0.42, -4.60, 1.08, 45, 5, 0, -10, 12, 20, 52, 50, 36, 6, -4 },
	{ 0.68, -4.60, 1.00, 45, 9, 2, -20, 18, 34, 78, 46, 40, 4, -6 },
	{ 0.92, -4.60, 1.12, 44, -4, -4, -26, 24, 40, 158, 34, 6, -2, 10 }, -- unosi go nad głowę i wciska: czas staje
	{ 1.14, -4.60, 1.10, 44, -2, -4, -26, 24, 40, 154, 34, 8, -2, 8 },
	{ 1.42, -4.62, 1.04, 42, 8, -3, -26, 22, 50, 40, 26, 50, 2, 0 },
	{ 1.74, -4.66, 1.02, 38, 11, -2, -26, 22, 50, 24, 22, 50, 2, -4 },
	{ 2.10, -4.78, 0.92, 28, 17, 6, -46, 24, 66, 36, 24, 60, 0, 4 },
	{ 2.42, -3.90, 1.12, 18, 13, -8, 38, 24, 60, -38, 26, 50, 0, 2 },
	{ 2.74, -3.10, 1.06, 40, -4, -24, -30, 74, 14, 30, 82, 10, 4, 4 },
	{ 3.00, -2.86, 1.26, 40, -20, 8, -58, 72, 14, 34, 84, 10, -4, 10 },
	{ 3.16, -2.52, 1.44, 38, -22, 8, -62, 80, 10, 40, 84, 10, -8, 8 },
	{ 3.45, -2.05, 1.32, 36, -7, 6, -44, 66, 16, 30, 66, 20, -10, 0 },
	{ 3.75, -1.82, 1.02, 36, 10, 2, -8, 38, 40, 8, 40, 40, -8, -4 },
	{ 4.15, -1.85, 1.08, 38, 2, 0, 10, 24, 50, 10, 30, 50, -6, 6 },
	{ 4.42, -1.85, 1.01, 40, 8, 0, -16, 28, 40, 52, 48, 40, 0, 0 }, -- starcie: odlicza z zegarkiem w łapie
	{ 4.85, -1.85, 1.02, 42, 6, 0, -14, 26, 40, 54, 50, 36, 2, -2 },
	{ 5.08, -1.85, 0.98, 42, 9, 0, -18, 28, 44, 50, 50, 40, 2, -4 },
	{ 5.30, -1.85, 0.92, 42, 14, 0, -30, 26, 50, 46, 48, 46, 0, -4 },
	{ 5.48, -1.85, 1.14, 42, -8, 6, 152, 44, 10, 60, 40, 30, 0, 8 }, -- dwunasta: pięść w górę
	{ 5.77, -1.85, 0.92, 46, 10, 0, -30, 28, 40, -20, 30, 40, 2, 2 }, -- gol: dwa razy skacze z radości
	{ 6.02, -1.85, 1.14, 50, -6, 0, 158, 46, 8, 158, 46, 8, 4, 10 },
	{ 6.36, -1.85, 0.94, 56, 6, 0, 110, 40, 50, 110, 40, 50, 6, 0 },
	{ 6.66, -1.85, 1.14, 60, -6, 0, 164, 48, 6, 164, 48, 6, 6, 10 },
	{ 7.02, -1.85, 0.96, 56, 7, 2, 10, 22, 40, 62, 44, 40, 6, -4 },
	{ 7.24, -1.85, 1.02, 54, 5, 0, -6, 20, 34, 110, 42, 30, 4, 0 },
	{ 7.45, -1.85, 1.12, 52, -4, -4, -20, 22, 40, 158, 34, 6, 0, 10 }, -- drugi klik: czas rusza wstecz
	{ 7.72, -1.85, 1.09, 52, -2, -4, -16, 22, 40, 154, 34, 8, 0, 8 },
	{ 8.08, -1.85, 1.05, 52, 3, 0, 2, 18, 28, 60, 48, 44, 4, 0 },
	{ 8.42, -1.85, 1.06, 52, 0, 0, 2, 16, 24, 46, 48, 42, 2, 2 },
	{ 8.62, -1.85, 0.86, 50, 13, 0, 34, 22, 48, 44, 22, 56, 0, -2 },
	{ 8.90, -3.20, 1.16, 48, -5, 0, -40, 48, 14, 10, 40, 40, 4, 6 }, -- długi sus: robi miejsce wracającej piłce
	{ 9.18, -4.60, 0.92, 46, 10, 0, 14, 22, 40, 34, 20, 56, 6, -2 },
	{ 9.46, -4.60, 1.10, 44, 2, 0, -6, 14, 22, 42, 40, 56, 4, -4 },
	{ 9.72, -4.60, 1.08, 44, 4, 0, -8, 13, 21, 48, 42, 52, 4, -6 },
	{ 9.88, -4.60, 1.04, 44, 7, 0, -10, 13, 21, 40, 40, 62, 4, -9 }, -- zatrzaskuje wieczko
	{ 10.16, -4.60, 1.10, 44, 3, 0, -10, 12, 20, 44, 47, 44, 6, -2 },
	{ 10.45, -4.60, 1.10, 44, 4, 0, -10, 12, 20, 46, 50, 38, 6, -2 },
}
-- czas, przód, wysokość kostki, obrót stopy
local LEWA = {
	{ 0, -4.42, 0.29, 28 }, { 2.40, -4.42, 0.29, 28 }, { 2.57, -3.35, 0.62, 12 }, { 2.74, -2.86, 0.29, 0 }, { 3.00, -2.82, 0.30, 0 }, { 3.16, -2.42, 0.60, 0 },
	{ 3.40, -2.24, 0.52, 0 }, { 3.60, -2.10, 0.29, 0 }, { 5.78, -2.10, 0.29, 0 }, { 6.06, -2.05, 0.29, 44 }, { 8.60, -2.05, 0.29, 44 }, { 9.18, -4.42, 0.29, 28 }, { 10.45, -4.42, 0.29, 28 },
}
local PRAWA = {
	{ 0, -4.86, 0.29, 52 }, { 2.12, -4.86, 0.29, 52 }, { 2.27, -4.30, 0.60, 30 }, { 2.42, -3.62, 0.29, 10 }, { 2.52, -3.66, 0.36, 8 }, { 2.78, -3.74, 0.98, 4 },
	{ 2.91, -2.60, 0.86, 0 }, { 3.00, -1.72, 1.42, 0 }, { 3.10, -1.42, 1.86, 0 }, { 3.22, -1.36, 2.04, 0 }, { 3.32, -1.38, 1.80, 0 }, { 3.55, -1.42, 0.70, 4 }, { 3.74, -1.42, 0.29, 8 },
	{ 5.78, -1.42, 0.29, 8 }, { 6.06, -1.62, 0.29, 62 }, { 8.60, -1.62, 0.29, 62 }, { 9.18, -4.86, 0.29, 52 }, { 10.45, -4.86, 0.29, 52 },
}
if not Czas.GOL then -- obrona: wskazówka nie doszła do dwunastej; łapie się za głowę, potrząsa zegarkiem, zwiesza ramiona i wraca
	local function od(tab, t0, nowe)
		while tab[#tab][1] > t0 do table.remove(tab) end
		for _, w in nowe do table.insert(tab, w) end
	end
	od(CIALO, 5.31, {
		{ 5.62, -1.85, 1.08, 38, -3, 0, 20, 30, 30, 34, 42, 40, -4, 4 },
		{ 5.95, -1.85, 1.12, 38, -6, 0, 150, 30, 104, 30, 36, 50, -4, 8 },
		{ 6.50, -1.85, 1.08, 40, -4, 3, 152, 30, 106, 34, 40, 52, 6, 4 },
		{ 6.88, -1.85, 1.02, 42, 13, -3, 20, 14, 20, 56, 46, 46, 0, -13 }, -- patrzy na zegarek: stanął?
		{ 7.06, -1.85, 1.03, 42, 12, -2, 14, 14, 20, 76, 46, 26, 0, -10 }, -- potrząsa nim
		{ 7.20, -1.85, 1.01, 42, 13, -2, 12, 14, 20, 50, 46, 56, 0, -13 },
		{ 7.34, -1.85, 1.03, 42, 12, -2, 10, 14, 20, 76, 46, 26, 0, -10 },
		{ 7.48, -1.85, 1.01, 42, 13, -2, 10, 12, 18, 50, 46, 56, 0, -13 },
		{ 7.74, -1.85, 1.00, 41, 15, 2, 8, 10, 12, 24, 30, 40, -14, -12 }, -- zwiesza ramiona i kręci głową
		{ 7.98, -1.85, 1.00, 41, 14, -2, 8, 10, 12, 10, 16, 20, 16, -12 },
		{ 8.22, -1.85, 1.00, 42, 14, 2, 8, 10, 12, 10, 16, 20, -12, -10 },
		{ 8.52, -1.85, 1.04, 45, 6, 0, 4, 14, 22, 14, 18, 30, 0, 0 },
		{ 8.74, -1.85, 0.86, 48, 14, 0, 40, 22, 50, 40, 22, 56, 0, -2 },
		{ 9.03, -3.20, 1.16, 48, -5, 0, -40, 48, 14, -10, 44, 30, 4, 6 },
		{ 9.32, -4.60, 0.92, 46, 10, 0, 14, 22, 40, 34, 20, 56, 6, -2 },
		{ 9.60, -4.60, 1.09, 44, 3, 0, -8, 13, 21, 48, 42, 52, 4, -6 },
		{ 9.88, -4.60, 1.04, 44, 7, 0, -10, 13, 21, 40, 40, 62, 4, -9 }, -- zatrzaskuje wieczko
		{ 10.16, -4.60, 1.10, 44, 3, 0, -10, 12, 20, 44, 47, 44, 6, -2 },
		{ 10.45, -4.60, 1.10, 44, 4, 0, -10, 12, 20, 46, 50, 38, 6, -2 },
	})
	od(LEWA, 3.61, { { 8.74, -2.10, 0.29, 0 }, { 9.32, -4.42, 0.29, 28 }, { 10.45, -4.42, 0.29, 28 } })
	od(PRAWA, 3.75, { { 8.74, -1.42, 0.29, 8 }, { 9.32, -4.86, 0.29, 52 }, { 10.45, -4.86, 0.29, 52 } })
end
-- podskoki: początek, koniec, wysokość (radość po golu i sus na miejsce)
local SKOKI = if Czas.GOL then { { 5.86, 6.26, 1.15 }, { 6.50, 6.92, 1.35 }, { 8.66, 9.18, 1.25 } } else { { 8.76, 9.32, 1.30 } }
local function podskok(t)
	local h = 0
	for _, s in SKOKI do
		local x = udzial(s[1], s[2], t)
		h += s[3] * 4 * x * (1 - x)
	end
	return h
end

local function hex(s) return Color3.fromHex(s) end
local E = require(script.Parent.SiatkiCzasu).E
local function zlota(c) -- jasność futra i stroju przełożona na złoto
	local j = 0.30 * c.R + 0.59 * c.G + 0.11 * c.B
	return E(RGB(140, 70, 10):Lerp(RGB(255, 206, 104), gladko(0.05, 0.95, j)))
end
-- wzor: gotowy kotek, z którego plansza kopiuje siatki; dane: inny strój (bramkarz); echo: złoty kotek bez oczu z klocków (też może kopiować `wzor`)
function P.nowy(dom, skala, wzor, dane, echo)
	local Dane = dane or DaneK
	local portret = wzor ~= nil and not echo
	local s = setmetatable({ k = skala, cz = {}, st = {}, rodz = {} }, P)
	for _, d in Dane.kosci do s.st[d[1]], s.rodz[d[1]] = V3(d[3], d[4], d[5]), d[2] end
	if wzor then
		for _, c in wzor.cz do
			if echo or not (c.k:find("Leg") or c.k:find("Foot")) then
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
			for i, b in Dane.barwy do kol[i] = em:AddColor(if echo then zlota(hex(b)) else hex(b), 1) end
			local function w(i) return em:AddVertex(V3(d.v[i * 3 - 2], d.v[i * 3 - 1], d.v[i * 3]) / 1000) end
			for i = 1, #d.t, 4 do
				local c = kol[d.t[i + 3]]
				em:SetFaceColors(em:AddTriangle(w(d.t[i]), w(d.t[i + 1]), w(d.t[i + 2])), { c, c, c })
			end
			local m = L.czesc(em, if d.neon or echo then Enum.Material.Neon else Enum.Material.SmoothPlastic, 0)
			if d.neon and not echo then m.Color = RGB(205, 205, 210) end
			m.Name, m.Size, m.Parent = if echo then "Echo" else "Kotek", m.Size * skala, dom
			table.insert(s.cz, { m = m, k = d.kosc })
		end
	end
	if not echo then
		if portret then s.pow = {} end
		local function klocek(rozm, kolor, mat)
			local p = Instance.new("Part")
			p.Name, p.Size, p.Color, p.Material = "Kotek", rozm, kolor, mat or Enum.Material.SmoothPlastic
			p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
			p.Parent = dom
			return p
		end
		if portret then
		for _, x in { -0.43, 0.43 } do
			table.insert(s.pow, { x = x, lid = klocek(V3(0.42, 0.5, 0.04), hex("F28A2E")), rz = klocek(V3(0.44, 0.06, 0.05) * skala, hex("1B1625")), sw = klocek(V3(0.22, 0.09, 0.02), hex("FFB43C"), Enum.Material.Neon) })
		end
		else
		s.oczy = {}
		for _, x in { -0.43, 0.43 } do -- powieka i dwie kreski roześmianego oka
			table.insert(s.oczy, { x = x, lid = klocek(V3(0.42, 0.5, 0.05), hex("F28A2E")), a = klocek(V3(0.27, 0.08, 0.04), hex("1B1625")), b = klocek(V3(0.27, 0.08, 0.04), hex("1B1625")) })
		end
		end
	end
	return s
end

function P:ustaw_miejsce(O, przod, prawo) self.O, self.f, self.r = O, przod, prawo end
function P.przod(t) return klucze(CIALO, P.czas(t), 2) end -- gdzie stoi: wzdłuż strzału
function P:but(t) -- czubek prawej łapy
	t = P.czas(t)
	return self.O + self.f * (klucze(PRAWA, t, 2) + 0.7) + self.r * (0.3 * self.k) + V3(0, klucze(PRAWA, t, 3), 0)
end
function P:_poloz(R) -- X: sztywne przestawienie całej pozy (tylko echa)
	local X = self.X
	for _, c in self.cz do
		local cf = R[c.k] or R.Head -- gogle na planszy trzymają się głowy
		c.m.CFrame = L.W(if X then X * cf else cf)
	end
end
function P:_od(a, b) return CF((self.st[b] - self.st[a]) * self.k) end -- staw b względem stawu a, w spoczynku

-- uszy, ogon i ręce: wspólne dla całej postaci i zbliżenia
function P:_dodatki(R, t, ucho, ogon)
	for i, n in { "LeftEar", "RightEar" } do
		local z = if i == 1 then 1 else -1
		R[n] = R.Head * self:_od("Head", n) * CFrame.Angles(rad(ucho + 2.5 * sin(t * 2 * pi / P.DLUGOSC * 9 + i)), 0, rad(z * 3 * sin(t * 2 * pi / P.DLUGOSC * 7 + i * 2)))
	end
	if ogon then
		local w = 2 * pi / P.DLUGOSC
		R.Tail = R.LowerTorso * self:_od("LowerTorso", "Tail") * CFrame.Angles(rad(6 * sin(t * w * 6)), rad(14 * sin(t * w * 6 + 0.6) + ogon), 0)
		R.TailTip = R.Tail * self:_od("Tail", "TailTip") * CFrame.Angles(rad(9 * sin(t * w * 6 - 0.7)), 0, rad(12 * sin(t * w * 6 - 0.4)))
	end
end
function P:_reka(R, n, przod, bok, lok, wyd) -- wyd: o ile ręka się wyciąga (bramkarz w paradzie)
	wyd = (wyd or 0) * self.k
	local z = if n == "Right" then 1 else -1
	local bark = R.UpperTorso * self:_od("UpperTorso", n .. "UpperArm") * CFrame.Angles(rad(przod), 0, rad(z * bok))
	R[n .. "UpperArm"] = bark
	R[n .. "LowerArm"] = bark * CF(0, -0.55 * wyd, 0) * self:_od(n .. "UpperArm", n .. "LowerArm") * CFrame.Angles(rad(lok), 0, 0)
	R[n .. "Hand"] = R[n .. "LowerArm"] * CF(0, -0.45 * wyd, 0) * self:_od(n .. "LowerArm", n .. "Hand") * CFrame.Angles(rad(lok * 0.15), 0, 0)
end

-- ucho: uszy położone do tyłu (stopnie); zmruz: 0–1 zaciśnięte oczy; reka: wyciągnięta łapa bliżej krawędzi, 0–1
function P:portret(gl, t, otw, ucho, zmruz, reka, strona)
	ucho, zmruz, reka = ucho or 0, zmruz or 0, reka or 0
	local R = {}
	R.Head = gl * CF(0, -0.75 * self.k, 0)
	R.UpperTorso = R.Head * CFrame.Angles(rad(4), rad(-10), 0) * CF(0, 0.012 * sin(t * 3), 0) * self:_od("UpperTorso", "Head"):Inverse()
	R.LowerTorso = R.UpperTorso * self:_od("LowerTorso", "UpperTorso"):Inverse()
	for _, n in { "Right", "Left" } do
		local r = if n == strona then reka else 0.25 * reka
		self:_reka(R, n, mix(-6, 74, r), mix(14, 20, r), mix(24, 50, r))
	end
	self:_dodatki(R, t, mix(-14, 3, otw) + ucho, 0)
	for _, p in self.pow do
		local h = mix(0.50, 0.10 + 0.13 * zmruz, otw)
		p.lid.Size = V3(0.42, h, 0.04) * self.k
		p.lid.CFrame = gl * CF(V3(p.x, 0.37 - h / 2, -0.835) * self.k)
		p.rz.CFrame = gl * CF(V3(p.x, 0.37 - h, -0.838) * self.k) * CFrame.Angles(0, 0, rad(if p.x > 0 then 7 + 9 * zmruz else -7 - 9 * zmruz) * otw)
		p.sw.Size = V3(0.22, 0.09 * max(0.05, otw), 0.02) * self.k
		p.sw.CFrame = gl * CF(V3(p.x, -0.03, -0.80 - 0.02 * otw) * self.k)
	end
	self:_poloz(R)
end

function P:_tulow(t) -- miednica i tułów w chwili t (czas kluczy)
	t %= P.DLUGOSC
	local k = {}
	for i = 2, 6 do k[i] = klucze(CIALO, t, i) end
	local od = sin(t * 2 * pi / P.DLUGOSC * 5) * (1 - gladko(1.9, 2.2, t) * (1 - gladko(5.9, 6.3, t)))
	local te = self.te -- w starciu klucze prawie stoją, więc kotek oddycha i przytupuje w takt zegara według czasu efektu
	if te and te > 4.4 and te < 10.6 then od += (0.9 * sin(te * 3.1) + 0.7 * sin(te * 12.74) * gladko(5.0, 5.5, te)) * gladko(4.4, 5.0, te) * (1 - gladko(10.3, 10.6, te)) end
	local sk = podskok(t)
	local alfa = rad(k[4])
	local przod = self.f * cos(alfa) + self.r * sin(alfa)
	local mied = CFrame.lookAlong(self.O + self.f * k[2] + V3(0, k[3] + sk + 0.02 * od, 0), przod) * CFrame.Angles(rad(-k[5] * 0.35), 0, 0)
	return mied, mied * self:_od("LowerTorso", "UpperTorso") * CFrame.Angles(rad(-k[5] * 0.75), rad(k[6]), 0) * CF(0, 0.015 * od, 0), od, sk, k
end
function P:_glowa(t, tul, od)
	t %= P.DLUGOSC
	return tul * self:_od("UpperTorso", "Head") * CFrame.Angles(0, rad(-klucze(CIALO, t, 6) * 0.8 + klucze(CIALO, t, 13)), 0)
		* CFrame.Angles(rad(klucze(CIALO, t, 5) * 0.85 + klucze(CIALO, t, 14)), 0, rad(1.5 * od))
end
-- O ile lewa łapa się wyciąga, gdy unosi zegarek nad głowę: krótka łapa kotka nie wystaje zza dużej głowy.
local function siega(t)
	local x = gladko(0.66, 0.92, t) * (1 - gladko(1.16, 1.42, t))
	if Czas.GOL then x += gladko(7.18, 7.45, t) * (1 - gladko(7.74, 8.06, t)) end
	return 0.50 * x
end

-- udo i goleń do kostki `st` (odwrotna kinematyka); zwraca kostkę w zasięgu nogi i kolano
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

function P:ustaw(te)
	self.te = te % Czas.D
	self:_poza(P.czas(self.te))
end
-- echo: poza z czasu kluczy `kt`, przestawiona o X, krycie kr
function P:echo(kt, X, kr)
	local p = if kr < 0.02 then 1 else 1 - kr
	if p ~= self.przezr then
		self.przezr = p
		for _, c in self.cz do c.m.Transparency = p end
	end
	if p < 1 then
		self.X = X
		self:_poza(kt)
	end
end
function P:_poza(t)
	local k = {}
	for i = 7, 14 do k[i] = klucze(CIALO, t, i) end
	local K = self.k
	local R = {}
	local mied, tul, od, sk, kk = self:_tulow(t)
	for i = 2, 6 do k[i] = kk[i] end
	R.LowerTorso, R.UpperTorso = mied, tul
	R.Head = self:_glowa(t, tul, od)
	if self.oczy then -- mrugnięcie przy kliku, roześmiane oczy po golu, zmęczone po obronie, zadowolone na końcu
		local z = max(gladko(1.24, 1.30, t) * (1 - gladko(1.34, 1.42, t)), gladko(9.62, 9.76, t) * (1 - gladko(10.16, 10.30, t)),
			if Czas.GOL then gladko(5.80, 5.92, t) * (1 - gladko(6.98, 7.14, t)) else 0.55 * gladko(7.50, 7.74, t) * (1 - gladko(8.44, 8.60, t)))
		for _, o in self.oczy do
			local h = 0.52 * z
			for _, p in { o.lid, o.a, o.b } do p.Transparency = if z < 0.03 then 1 else 0 end
			o.lid.Size = V3(0.42, max(0.02, h), 0.05) * K
			o.lid.CFrame = L.W(R.Head * CF(V3(o.x, 1.13 - h / 2, -0.825) * K))
			for q, p in { o.a, o.b } do
				local zn = if q == 1 then -1 else 1
				p.CFrame = L.W(R.Head * CF(V3(o.x + zn * 0.095, 1.13 - h * 0.56 - 0.01, -0.852) * K) * CFrame.Angles(0, 0, rad(-zn * 32 * gladko(0.75, 1, z))))
			end
		end
	end
	self:_reka(R, "Right", k[7], k[8], k[9])
	self:_reka(R, "Left", k[10], k[11], k[12], siega(t))
	self:_dodatki(R, t, -16 * gladko(2.7, 3.0, t) * (1 - gladko(3.3, 3.8, t)), 20 * gladko(2.6, 3.1, t) * (1 - gladko(3.4, 4.2, t)))
	local przod = self.f * cos(rad(k[4])) + self.r * sin(rad(k[4]))
	for i, n in { "Right", "Left" } do
		local z = if i == 1 then 1 else -1
		local tor = if i == 1 then PRAWA else LEWA
		local wys = klucze(tor, t, 3)
		local st = self.O + self.f * klucze(tor, t, 2) + self.r * (0.3 * K * z) + V3(0, wys + sk * 0.92, 0)
		local kol
		st, kol = self:_noga(R, n, st)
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
	self.lapa, self.bio, self.stopa = R.LeftHand, R.LowerTorso, R.RightFoot * V3(0, 0, -0.35 * K) -- zegarek, łańcuszek i łuki ech
end
return P
