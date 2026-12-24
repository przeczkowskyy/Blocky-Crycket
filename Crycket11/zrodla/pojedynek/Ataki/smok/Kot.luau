--!native
-- Strzelec „Inkborn Dragon”: rudy kot z BLOCKY & CRYCKET w stroju malarza tuszem. Kończy inaczej po golu i po obronie.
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
local KON, DL = 9, 0.27 -- człony i długość członu sznurka przy koku
P.SKALA = 1.6

-- Zamach i kopnięcie są z Sonic Fracture. MAPA przelicza czas efektu na czas kluczy (przy samym kopnięciu 1:1).
P.DLUGOSC = 9.4
local MAPA = { { 0, 0 }, { 1.5, 1.4 }, { 2.2, 2.1 }, { 3.1, 3.0 }, { 3.55, 3.45 }, { 4.6, 4.2 }, { 10.4, 4.45 }, { 11.3, 4.72 }, { 11.85, 5.25 }, { 16, 9.4 } }
function P.czas(t) return klucze(MAPA, t, 2) end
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
	{ 4.72, -1.85, 1.02, 36, 7, 0, -14, 30, 40, -14, 30, 40, -8, 6 }, -- gol: lekko ugina kolana
	{ 5.02, -1.85, 1.06, 38, 0, 0, 6, 16, 30, 2, 16, 30, -4, 4 },
	{ 5.22, -1.85, 0.94, 44, 8, 0, 16, 18, 44, 10, 18, 44, 2, 0 },
	{ 5.42, -1.85, 1.12, 82, -2, 0, -8, 40, 20, -8, 40, 20, 8, 2 }, -- lekki obrót w podskoku: tyłem do bramki
	{ 5.64, -1.85, 0.96, 112, 7, 0, 10, 20, 40, 8, 18, 36, 6, -2 },
	{ 5.95, -1.85, 1.07, 112, 1, 2, 60, 16, 96, 4, 16, 24, 0, 2 },
	{ 6.30, -1.85, 1.05, 112, 4, 12, 112, 24, 118, -6, 18, 26, -8, 6 }, -- zbiera tusz na łapie
	{ 6.50, -1.85, 1.02, 112, 7, -14, 74, 62, 12, -20, 24, 30, 12, -2 }, -- strzepuje
	{ 6.72, -1.85, 1.05, 112, 2, -10, 58, 58, 20, -14, 22, 30, 10, 2 },
	{ 7.20, -1.85, 1.07, 112, -2, 0, 4, 18, 26, 4, 18, 26, 0, 4 },
	{ 7.74, -1.85, 1.05, 111, 0, 0, 2, 16, 24, 2, 16, 24, 0, 2 },
	{ 7.98, -1.85, 0.86, 104, 14, 0, 40, 22, 50, 40, 22, 50, 0, -2 },
	{ 8.28, -3.20, 1.16, 74, -5, 0, -40, 48, 14, -40, 48, 14, 4, 6 }, -- jeden długi sus z powrotem
	{ 8.58, -4.60, 0.92, 46, 10, 0, 14, 22, 40, 14, 22, 40, 6, -2 },
	{ 8.90, -4.60, 1.12, 44, 3, 0, -8, 14, 22, 8, 14, 22, 6, 0 },
	{ 9.40, -4.60, 1.10, 44, 4, 0, -10, 12, 20, 10, 12, 20, 6, 0 },
}
-- czas, przód, wysokość kostki, obrót stopy, rozstaw (1 = zwykły; ujemny, gdy kot stoi tyłem do bramki)
local LEWA = {
	{ 0, -4.42, 0.29, 28 }, { 2.40, -4.42, 0.29, 28 }, { 2.57, -3.35, 0.62, 12 }, { 2.74, -2.58, 0.29, 0 }, { 2.98, -2.54, 0.32, 0 }, { 3.16, -2.42, 0.60, 0 },
	{ 3.40, -2.24, 0.52, 0 }, { 3.60, -2.10, 0.29, 0 }, { 5.20, -2.10, 0.29, 0 }, { 5.62, -1.40, 0.29, 104, -0.40 }, { 7.98, -1.40, 0.29, 104, -0.40 }, { 8.58, -4.42, 0.29, 28 }, { 9.4, -4.42, 0.29, 28 },
}
local PRAWA = {
	{ 0, -4.86, 0.29, 52 }, { 2.12, -4.86, 0.29, 52 }, { 2.27, -4.30, 0.60, 30 }, { 2.42, -3.62, 0.29, 10 }, { 2.52, -3.66, 0.36, 8 }, { 2.78, -3.74, 0.98, 4 },
	{ 2.91, -2.65, 0.58, 0 }, { 3.00, -1.95, 0.74, 0 }, { 3.10, -1.60, 1.42, 0 }, { 3.22, -1.50, 1.78, 0 }, { 3.32, -1.46, 1.66, 0 }, { 3.55, -1.42, 0.70, 4 }, { 3.74, -1.42, 0.29, 8 },
	{ 5.20, -1.42, 0.29, 8 }, { 5.62, -2.26, 0.29, 122, -0.40 }, { 7.98, -2.26, 0.29, 122, -0.40 }, { 8.58, -4.86, 0.29, 52 }, { 9.4, -4.86, 0.29, 52 },
}
if not Czas.GOL then -- obrona: patrzy, łapie się za głowę, zwiesza ramiona i wraca susem tyłem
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
		{ 7.00, -1.85, 0.99, 40, 18, 2, 8, 10, 12, 8, 10, 12, -10, -16 },
		{ 7.45, -1.85, 1.01, 42, 14, -2, 8, 10, 12, 8, 10, 12, 10, -12 },
		{ 7.74, -1.85, 1.05, 46, 4, 0, 2, 16, 24, 2, 16, 24, 0, 2 },
		{ 7.98, -1.85, 0.86, 48, 14, 0, 40, 22, 50, 40, 22, 50, 0, -2 },
		{ 8.28, -3.20, 1.16, 48, -5, 0, -40, 48, 14, -40, 48, 14, 4, 6 },
		{ 8.58, -4.60, 0.92, 46, 10, 0, 14, 22, 40, 14, 22, 40, 6, -2 },
		{ 8.90, -4.60, 1.12, 44, 3, 0, -8, 14, 22, 8, 14, 22, 6, 0 },
		{ 9.40, -4.60, 1.10, 44, 4, 0, -10, 12, 20, 10, 12, 20, 6, 0 },
	})
	od(LEWA, 3.61, { { 7.98, -2.10, 0.29, 0 }, { 8.58, -4.42, 0.29, 28 }, { 9.4, -4.42, 0.29, 28 } })
	od(PRAWA, 3.75, { { 7.98, -1.42, 0.29, 8 }, { 8.58, -4.86, 0.29, 52 }, { 9.4, -4.86, 0.29, 52 } })
end
for _, tor in { LEWA, PRAWA } do for _, w in tor do w[5] = w[5] or 1 end end
-- podskoki: początek, koniec, wysokość (obrót po golu i sus na miejsce)
local SKOKI = if Czas.GOL then { { 5.23, 5.62, 0.60 }, { 8.00, 8.58, 1.30 } } else { { 8.00, 8.58, 1.30 } }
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
		for q = 1, if dane then 0 else 2 do -- dwa luźne końce sznurka (tylko strzelec)
			local k = { bok = if q == 1 then 0.10 else -0.10, op = q * 0.7, cz = {} }
			for i = 1, KON do
				k.cz[i] = klocek(V3(DL + 0.05, (0.24 - 0.03 * (q - 1)) * (1 - 0.35 * (i / KON) ^ 3), 0.055) * skala, hex(if (i + q) % 2 == 0 then "C93A25" else "D9402A"))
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
function P:_poloz(R) for _, c in self.cz do c.m.CFrame = L.W(R[c.k] or R.Head) end end -- dodatki innego stroju trzymają się głowy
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
-- Sznurek przy koku: każdy człon idzie za głową sprzed coraz dawniejszej chwili, więc sam układa się w łuk. Długość jest stała.
function P:_sznurek(t, wiatr)
	local K, W = self.k, 2 * pi / P.DLUGOSC
	local gl = {}
	for i = 0, KON do
		local tt = t - mix(0.012, 0.036, wiatr) * i
		local _, tul, od = self:_tulow(tt)
		gl[i] = self:_glowa(tt, tul, od)
	end
	for _, k in self.konce do
		local kor = V3(k.bok, 1.62, 0.36) * K
		local p = gl[0] * kor
		for i = 1, KON do
			local s = i / KON
			local g = gl[i]
			local tyl = (g.ZVector * V3(1, 0, 1)).Unit
			local bok = tyl:Cross(Vector3.yAxis)
			local fala = sin(t * W * 10 - i * 0.80 + k.op * 2.2)
			local drob = sin(t * W * 23 - i * 1.2 + k.op) * wiatr
			local cel = g * kor + (tyl + V3(0, mix(-0.55, 0.06, wiatr) + 0.16 * (k.op - 1), 0)).Unit * (DL * K * i)
				+ V3(0, (0.30 * fala + 0.14 * drob) * s * K, 0) + bok * ((0.18 * sin(t * W * 7 - i * 0.7 + k.op) + 0.16 * k.op) * s * K)
			local q = p + (cel - p).Unit * (DL * K)
			local x = (q - p).Unit
			local gr = (Vector3.yAxis + bok * (0.30 + 0.30 * sin(t * W * 6 - i * 0.6 + k.op))).Unit
			k.cz[i].CFrame = L.W(CFrame.fromMatrix((p + q) / 2, x, (gr - x * gr:Dot(x)).Unit))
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
	self:_sznurek(t, 0.30 + 0.70 * gladko(2.0, 2.7, t) * (1 - gladko(5.6, 6.6, t)) + 0.35 * gladko(7.9, 8.2, t) * (1 - gladko(8.5, 9.1, t)))
	do -- spuszczony wzrok na początku, po golu zadowolone oczy, po obronie zmęczone
		local z = max(0.50 * (1 - gladko(0.95, 1.25, t)) + 0.50 * gladko(8.95, 9.35, t), (if Czas.GOL then 1 else 0.55) * gladko(6.35, 6.60, t) * (1 - gladko(7.55, 7.70, t)))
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
	self:_reka(R, "Left", k[10], k[11], k[12])
	self:_dodatki(R, t, -16 * gladko(2.7, 3.0, t) * (1 - gladko(3.3, 3.8, t)), 20 * gladko(2.6, 3.1, t) * (1 - gladko(3.4, 4.2, t)))
	local przod = self.f * cos(rad(k[4])) + self.r * sin(rad(k[4]))
	for i, n in { "Right", "Left" } do
		local z = if i == 1 then 1 else -1
		local tor = if i == 1 then PRAWA else LEWA
		local wys = klucze(tor, t, 3)
		local st = self.O + self.f * klucze(tor, t, 2) + self.r * (0.3 * K * z * klucze(tor, t, 5)) + V3(0, wys + sk * 0.92, 0)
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
