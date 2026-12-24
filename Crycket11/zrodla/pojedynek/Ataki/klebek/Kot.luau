--!native
-- Strzelec pojedynku: rudy kot z BLOCKY & CRYCKET w stroju i szaliku z Nine Lives. Kończy inaczej po golu i po obronie.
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
local KON, DL = 8, 0.33 -- człony i długość członu szalika
P.SKALA = 1.6

-- Zamach i kopnięcie są z Sonic Fracture. MAPA przelicza czas efektu na czas kluczy (przy samym kopnięciu 1:1).
P.DLUGOSC = 9.4
local MAPA = { { 0, 0 }, { 0.3, 0.26 }, { 1.0, 0.94 }, { 1.5, 1.43 }, { 2.2, 2.1 }, { 3.1, 3.0 }, { 3.55, 3.45 }, { 4.6, 4.2 }, { 10.4, 4.45 }, { 11.3, 4.72 }, { 11.85, 5.25 }, { 13.0, 6.4 }, { 15.0, 8.4 }, { 15.7, 9.1 }, { 16, 9.4 } }
function P.czas(t) return klucze(MAPA, t, 2) end
-- czas, przód, wysokość bioder, obrót ku kamerze, pochylenie, skręt barków, prawa ręka (przód, bok, łokieć), lewa ręka, głowa: obrót, pochylenie
local CIALO = {
	{ 0.00, -4.60, 1.10, 44, 4, 0, -10, 12, 20, 10, 12, 20, 6, 0 },
	{ 0.42, -4.60, 1.09, 44, 4, 0, -8, 12, 22, 10, 12, 20, 6, 0 },
	{ 0.68, -4.60, 1.06, 48, 6, 2, 64, -16, 104, 14, 16, 30, 4, -10 }, -- łapie luźną nitkę przy szaliku
	{ 0.92, -4.60, 1.05, 47, 2, 14, 84, 8, 22, 4, 20, 40, 8, -4 }, -- pierwsze pociągnięcie
	{ 1.04, -4.60, 1.08, 47, 4, 8, 72, -2, 62, 8, 20, 40, 8, -4 },
	{ 1.24, -4.66, 1.00, 44, -8, 18, 92, 20, 6, -16, 26, 50, 4, 2 }, -- drugie, mocniejsze
	{ 1.42, -4.64, 1.10, 42, -4, 10, 116, 44, 10, -10, 26, 50, 0, 10 }, -- pstryknięcie: nitka wylatuje w górę
	{ 1.64, -4.65, 1.03, 40, 8, 12, 88, 22, 6, 6, 22, 50, 2, 0 }, -- prowadzi ją na piłkę
	{ 1.80, -4.66, 1.01, 38, 9, 12, 76, 22, 10, 10, 22, 50, 2, 0 },
	{ 2.10, -4.78, 0.92, 28, 17, 6, -46, 24, 66, 36, 24, 60, 0, 4 },
	{ 2.42, -3.90, 1.12, 18, 13, -8, 38, 24, 60, -38, 26, 50, 0, 2 },
	{ 2.74, -2.95, 1.04, 40, -2, -24, -30, 74, 14, 30, 82, 10, 4, 4 },
	{ 3.00, -2.50, 1.24, 36, -14, 8, -52, 72, 14, 30, 84, 10, -4, 4 },
	{ 3.16, -2.20, 1.46, 36, -20, 8, -62, 80, 10, 40, 84, 10, -10, 4 },
	{ 3.45, -1.92, 1.32, 36, -7, 6, -44, 66, 16, 30, 66, 20, -10, 0 },
	{ 3.75, -1.82, 1.02, 36, 10, 2, -8, 38, 40, 8, 40, 40, -8, -4 },
	{ 4.20, -1.85, 1.10, 38, 2, 0, 10, 24, 50, -8, 24, 40, -6, 6 },
	{ 4.72, -1.85, 1.02, 36, 7, 0, -14, 30, 40, -14, 30, 40, -8, 6 }, -- gol: ugina kolana i dwa razy skacze z radości
	{ 4.98, -1.85, 0.90, 32, 12, 0, -30, 26, 40, -30, 26, 40, 0, 2 },
	{ 5.26, -1.85, 1.14, 50, -6, 0, 158, 46, 8, 158, 46, 8, 4, 10 },
	{ 5.60, -1.85, 0.94, 56, 6, 0, 110, 40, 50, 110, 40, 50, 6, 0 },
	{ 5.90, -1.85, 1.14, 60, -6, 0, 164, 48, 6, 164, 48, 6, 6, 10 },
	{ 6.26, -1.85, 0.96, 52, 6, 4, 62, -14, 100, 40, 26, 60, 4, -6 }, -- znów łapie nitkę przy szaliku
	{ 6.56, -1.85, 1.08, 44, -6, -14, 150, 30, 60, 10, 24, 40, 0, 6 }, -- bierze zamach nitką nad głową
	{ 6.78, -1.85, 1.02, 40, 14, 16, 96, 10, 6, -20, 30, 40, 0, 0 }, -- rzuca ją jak lasso
	{ 7.10, -1.85, 1.02, 40, 10, 10, 82, 4, 10, 20, 24, 60, 0, 0 },
	{ 7.26, -1.85, 1.00, 40, 14, 12, 86, 4, 4, 60, 20, 40, 0, 0 }, -- nitka napięta
	{ 7.50, -1.85, 0.98, 42, -8, -14, 4, 22, 96, 84, 8, 6, 0, 2 }, -- pierwsze szarpnięcie
	{ 7.74, -1.85, 0.86, 40, 12, 12, 84, 6, 8, 10, 24, 90, 0, 0 },
	{ 8.00, -3.25, 1.14, 42, -10, -10, 10, 26, 90, 80, 14, 10, 0, 4 }, -- sus w tył razem z nitką
	{ 8.26, -4.60, 0.92, 44, 8, 6, 62, 14, 40, 20, 24, 60, 4, -4 },
	{ 8.44, -4.60, 1.10, 46, -4, -8, 40, 14, 70, 168, 40, 2, 6, 10 }, -- piłka u nóg, pięść w górę
	{ 8.70, -4.60, 1.08, 46, -2, -4, 62, -14, 98, 160, 40, 8, 6, 6 }, -- prawa łapa chowa nitkę do szalika
	{ 9.00, -4.60, 1.08, 45, 2, 1, 30, 0, 60, 30, 18, 30, 6, 0 },
	{ 9.40, -4.60, 1.10, 44, 4, 0, -10, 12, 20, 10, 12, 20, 6, 0 },
}
-- czas, przód, wysokość kostki, obrót stopy
local LEWA = {
	{ 0, -4.42, 0.29, 28 }, { 2.40, -4.42, 0.29, 28 }, { 2.57, -3.35, 0.62, 12 }, { 2.74, -2.58, 0.29, 0 }, { 2.98, -2.54, 0.32, 0 }, { 3.16, -2.42, 0.60, 0 },
	{ 3.40, -2.24, 0.52, 0 }, { 3.60, -2.10, 0.29, 0 }, { 4.98, -2.10, 0.29, 0 }, { 5.28, -2.05, 0.29, 44 }, { 5.64, -2.05, 0.29, 44 }, { 5.92, -2.05, 0.29, 52 }, { 6.40, -2.05, 0.29, 52 }, { 6.70, -2.05, 0.29, 18 }, { 7.72, -2.05, 0.29, 18 }, { 8.26, -4.42, 0.29, 28 }, { 9.4, -4.42, 0.29, 28 },
}
local PRAWA = {
	{ 0, -4.86, 0.29, 52 }, { 2.12, -4.86, 0.29, 52 }, { 2.27, -4.30, 0.60, 30 }, { 2.42, -3.62, 0.29, 10 }, { 2.52, -3.66, 0.36, 8 }, { 2.78, -3.74, 0.98, 4 },
	{ 2.91, -2.65, 0.58, 0 }, { 3.00, -1.95, 0.74, 0 }, { 3.10, -1.60, 1.42, 0 }, { 3.22, -1.50, 1.78, 0 }, { 3.32, -1.46, 1.66, 0 }, { 3.55, -1.42, 0.70, 4 }, { 3.74, -1.42, 0.29, 8 },
	{ 4.98, -1.42, 0.29, 8 }, { 5.28, -1.62, 0.29, 62 }, { 5.64, -1.62, 0.29, 62 }, { 5.92, -1.62, 0.29, 68 }, { 6.40, -1.62, 0.29, 68 }, { 6.70, -1.62, 0.29, 40 }, { 7.72, -1.62, 0.29, 40 }, { 8.26, -4.86, 0.29, 52 }, { 9.4, -4.86, 0.29, 52 },
}
if not Czas.GOL then -- obrona: patrzy, łapie się za głowę, zwiesza ramiona, kręci głową i wraca susem tyłem
	local function od(tab, t0, nowe)
		while tab[#tab][1] > t0 do table.remove(tab) end
		for _, w in nowe do table.insert(tab, w) end
	end
	od(CIALO, 4.21, {
		{ 4.72, -1.85, 1.02, 36, 9, 0, -14, 30, 40, -14, 30, 40, -8, 4 },
		{ 5.10, -1.85, 1.08, 36, -2, 0, 20, 30, 30, 20, 30, 30, -6, 4 },
		{ 5.45, -1.85, 1.12, 38, -6, 0, 150, 30, 104, 150, 30, 104, -4, 8 },
		{ 6.05, -1.85, 1.08, 40, -4, 3, 152, 30, 106, 152, 30, 106, 6, 4 },
		{ 6.45, -1.85, 1.02, 40, 14, -3, 20, 14, 20, 20, 14, 20, 0, -14 },
		{ 6.72, -1.85, 1.00, 40, 15, 2, 8, 10, 12, 8, 10, 12, -16, -12 }, -- kręci głową
		{ 6.94, -1.85, 1.00, 40, 14, -2, 8, 10, 12, 8, 10, 12, 18, -12 },
		{ 7.16, -1.85, 1.00, 41, 14, 2, 8, 10, 12, 8, 10, 12, -16, -12 },
		{ 7.40, -1.85, 1.01, 42, 12, -2, 8, 10, 12, 8, 10, 12, 10, -8 },
		{ 7.74, -1.85, 1.05, 46, 4, 0, 2, 16, 24, 2, 16, 24, 0, 2 },
		{ 7.98, -1.85, 0.86, 48, 14, 0, 40, 22, 50, 40, 22, 50, 0, -2 },
		{ 8.28, -3.20, 1.16, 48, -5, 0, -40, 48, 14, -40, 48, 14, 4, 6 },
		{ 8.58, -4.60, 0.92, 46, 10, 0, 14, 22, 40, 14, 22, 40, 6, -2 },
		{ 8.86, -4.60, 1.09, 45, 2, 2, 62, -14, 100, 8, 14, 22, 6, -8 }, -- nitka wraca: przyciska ją do szalika
		{ 9.10, -4.60, 1.10, 44, 3, 0, 24, 4, 56, 9, 13, 21, 6, -2 },
		{ 9.40, -4.60, 1.10, 44, 4, 0, -10, 12, 20, 10, 12, 20, 6, 0 },
	})
	od(LEWA, 3.61, { { 7.98, -2.10, 0.29, 0 }, { 8.58, -4.42, 0.29, 28 }, { 9.4, -4.42, 0.29, 28 } })
	od(PRAWA, 3.75, { { 7.98, -1.42, 0.29, 8 }, { 8.58, -4.86, 0.29, 52 }, { 9.4, -4.86, 0.29, 52 } })
end
-- podskoki: początek, koniec, wysokość (radość po golu i sus na miejsce)
local SKOKI = if Czas.GOL then { { 5.06, 5.46, 1.15 }, { 5.70, 6.12, 1.35 }, { 7.74, 8.26, 1.20 } } else { { 8.00, 8.58, 1.30 } }
local function podskok(t)
	local h = 0
	for _, s in SKOKI do
		local x = udzial(s[1], s[2], t)
		h += s[3] * 4 * x * (1 - x)
	end
	return h
end

local function hex(s) return Color3.fromHex(s) end
function P.nowy(dom, skala, wzor, dane) -- wzor: gotowy kotek, z którego plansza kopiuje siatki; dane: inny strój (bramkarz)
	local Dane = dane or DaneK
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
	do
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
		s.oczy, s.konce = {}, {}
		s.lancuch = dane == nil
		for _, x in { -0.43, 0.43 } do -- powieka i dwie kreski roześmianego oka
			table.insert(s.oczy, { x = x, lid = klocek(V3(0.42, 0.5, 0.05), hex("F28A2E")), a = klocek(V3(0.27, 0.08, 0.04), hex("1B1625")), b = klocek(V3(0.27, 0.08, 0.04), hex("1B1625")) })
		end
		for q = 1, if dane then 0 else 2 do -- dwa luźne końce szalika (tylko strzelec)
			local k = { bok = if q == 1 then 0.42 else -0.10, op = q * 0.7, cz = {} }
			for i = 1, KON do
				k.cz[i] = klocek(V3(DL + 0.07, if i == KON then 0.44 else 0.50 - 0.05 * (q - 1), 0.17) * skala, hex(if i == KON - 1 then "F2B544" elseif i % 2 == 0 then "A41A32" else "CE263C"))
			end
			s.konce[q] = k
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
function P:_poloz(R) for _, c in self.cz do c.m.CFrame = L.W(R[c.k] or R.Head) end end -- gogle na planszy trzymają się głowy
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

function P:_tulow(t) -- miednica i tułów w chwili t (czas kluczy); szalik pyta też o chwile wcześniejsze
	t %= P.DLUGOSC
	local k = {}
	for i = 2, 6 do k[i] = klucze(CIALO, t, i) end
	local od = sin(t * 2 * pi / P.DLUGOSC * 5) * (1 - gladko(1.9, 2.2, t) * (1 - gladko(5.9, 6.3, t)))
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
-- O ile prawa łapa się wyciąga, gdy ciągnie albo rzuca nitkę: krótka łapa kotka nie wystaje zza dużej głowy.
local function siega(t)
	local x = 0.62 * gladko(0.74, 0.92, t) * (1 - gladko(1.80, 1.98, t)) - 0.30 * gladko(0.93, 1.03, t) * (1 - gladko(1.05, 1.20, t))
	if Czas.GOL then x += 0.62 * gladko(6.60, 6.78, t) * (1 - gladko(7.30, 7.46, t)) + 0.55 * gladko(7.56, 7.72, t) * (1 - gladko(7.82, 7.96, t)) end
	return x
end
-- Skąd wychodzi nitka: szalik pod brodą i prawa łapa w dowolnej chwili efektu (bez ustawiania postaci). Tylko strzelec.
function P:punkty(te)
	local t = P.czas(te % Czas.D)
	local _, tul = self:_tulow(t)
	local R = { UpperTorso = tul }
	self:_reka(R, "Right", klucze(CIALO, t, 7), klucze(CIALO, t, 8), klucze(CIALO, t, 9), siega(t))
	return tul * (V3(0.60, 0.74, -0.76) * self.k), R.RightHand * V3(0, -0.20 * self.k, 0)
end
-- Szalik: każdy człon idzie za karkiem sprzed coraz dawniejszej chwili, więc sam układa się w łuk. Długość jest stała.
-- `te` to czas efektu: czas kluczy prawie stoi podczas starcia, a szalik ma dalej falować.
function P:_szalik(t, wiatr, te)
	local K, W = self.k, 2 * pi / Czas.D
	local kark = {}
	for i = 0, KON do
		local _, tul = self:_tulow(t - mix(0.012, 0.040, wiatr) * i)
		kark[i] = tul
	end
	for _, k in self.konce do
		local p = kark[0] * (V3(k.bok, 0.78, 0.86) * K)
		for i = 1, KON do
			local s = i / KON
			local tul = kark[i]
			local tyl = (tul.ZVector * V3(1, 0, 1)).Unit
			local bok = tyl:Cross(Vector3.yAxis)
			local fala = sin(te * W * 17 - i * 0.85 + k.op * 2.2)
			local drob = sin(te * W * 40 - i * 1.3 + k.op) * wiatr
			local cel = tul * (V3(k.bok, 0.78, 0.86) * K)
				+ (tyl * mix(0.84, 0.98, wiatr) + V3(0, mix(-0.42, 0.10, wiatr) + 0.10 * (k.op - 1), 0)).Unit * (DL * K * i)
				+ V3(0, (0.34 * fala + 0.16 * drob) * s * K, 0) + bok * ((0.16 * sin(te * W * 13 - i * 0.7 + k.op) + 0.10 * k.op) * s * K)
			local q = p + (cel - p).Unit * (DL * K)
			if q.Y < 0.35 then q = V3(q.X, 0.35, q.Z) end
			local x = (q - p).Unit
			local g = (Vector3.yAxis + bok * (0.35 + 0.30 * sin(te * W * 11 - i * 0.6 + k.op))).Unit
			k.cz[i].CFrame = L.W(CFrame.fromMatrix((p + q) / 2, x, (g - x * g:Dot(x)).Unit))
			p = q
		end
	end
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
	local t = P.czas(te % Czas.D)
	local k = {}
	for i = 7, 14 do k[i] = klucze(CIALO, t, i) end
	local K = self.k
	local R = {}
	local mied, tul, od, sk, kk = self:_tulow(t)
	for i = 2, 6 do k[i] = kk[i] end
	R.LowerTorso, R.UpperTorso = mied, tul
	R.Head = self:_glowa(t, tul, od)
	self:_szalik(t, 0.30 + 0.70 * gladko(2.0, 2.7, t) * (1 - gladko(4.6, 5.6, t)) - 0.25 * gladko(7.6, 7.9, t) * (1 - gladko(9.0, 9.4, t)), te % Czas.D)
	do -- mrugnięcie, roześmiane oczy po golu, zmęczone po obronie
		local z = max(gladko(0.92, 0.98, t) * (1 - gladko(1.02, 1.09, t)), if Czas.GOL then gladko(4.96, 5.08, t) * (1 - gladko(8.75, 8.95, t)) else 0.55 * gladko(6.35, 6.60, t) * (1 - gladko(7.55, 7.70, t)))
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
	self:_reka(R, "Right", k[7], k[8], k[9], siega(t))
	self:_reka(R, "Left", k[10], k[11], k[12], if Czas.GOL then 0.26 * gladko(8.28, 8.44, t) * (1 - gladko(8.72, 8.90, t)) else 0) -- krótka łapa nie wystaje nad głowę, więc pięść trochę się wydłuża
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
	self.dlon = R.RightHand * V3(0, -0.12 * K, 0)
end
return P
