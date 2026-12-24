--!native
--!optimize 2
-- Lodowy Feniks: szkielet, pióra i lot. Każde pióro to osobna część, a jej miejsce wynika wyłącznie z czasu.
-- Układ ptaka: F = przód (od ogona do głowy), U = grzbiet, S = prawe skrzydło. Brzuch jest zwrócony do kamery.
local L = require(script.Parent.Klocki)
local Siatki = require(script.Parent.Siatki)
local gladko, udzial, wyjscie, sprezyscie, mix, los, klucze = L.gladko, L.udzial, L.wyjscie, L.sprezyscie, L.mix, L.los, L.klucze
local V3, RGB, CM = Vector3.new, Color3.fromRGB, CFrame.fromMatrix
local sin, cos, exp, max, min, pi, rad = math.sin, math.cos, math.exp, math.max, math.min, math.pi, math.rad
local TAU = 2 * pi

local F = {}
F.__index = F
F.U = 7.15 -- uderzenie
F.TD = 6.6 -- start nurkowania
F.TRAF = V3(0, 0, -9)
local U, TD = F.U, F.TD
local GNIAZDO = V3(0, 11.6, -7) -- tu powstaje
local ROSN = 0.70

---------------------------------------------------------------- tor lotu
local tor = L.splajn({
	{ 1.6, V3(0, 11.0, -7) }, { 2.5, V3(0, 11.7, -7) }, { 3.25, V3(0, 12.3, -7) }, { 3.75, V3(0.3, 12.1, -7) },
	{ 4.35, V3(5.4, 14.8, -6.8) }, { 4.85, V3(12.2, 18.8, -10.8) }, { 5.3, V3(10.2, 22.6, -18.5) }, { 5.7, V3(-0.5, 25.0, -22) },
	{ 6.1, V3(-11.5, 26.6, -18.5) }, { 6.6, V3(-16.5, 27.8, -13.5) },
})
local START, KON = V3(-16.5, 27.8, -13.5), F.TRAF + V3(0, 1.6, 0)
local LUK = V3(-9.5, 20.5, -14)
local NUR = (KON - LUK).Unit
local function poz(t)
	if t < TD then return tor(t) end
	if t < U then
		local q = ((t - TD) / (U - TD)) ^ 2.2
		return START:Lerp(LUK, q):Lerp(LUK:Lerp(KON, q), q)
	end
	local d = t - U
	return KON + V3(0, 7.2 * wyjscie(udzial(0, 0.75, d), 3) + 0.35 * sin(d * 2.4) * gladko(0.2, 1, d), -0.8 * gladko(0, 0.6, d))
end
F.poz = poz
-- położenie, przód, grzbiet, bok
local TYL = V3(0, 0.5, -0.86)
local function kierunek(t)
	local v = (poz(min(t + 0.08, U)) - poz(min(t, U) - 0.08)) / 0.16
	local lot = v / (v.Magnitude + 2.5)
	local kier = Vector3.yAxis:Lerp(lot + V3(0, 0.30, 0), gladko(3.55, 4.45, t))
	return kier:Lerp(NUR, gladko(6.05, 6.62, t)).Unit
end
-- Grzbiet liczony wprost z TYL odwracał ptaka, gdy lot szedł równolegle do TYL (skok skrzydeł o 28 studów w 6,37 s).
-- Dlatego jest niesiony wzdłuż toru i tylko łagodnie dociągany do TYL; tablica powstaje raz, więc dalej zależy od samego czasu.
local KROK, T0 = 1 / 240, 1.5
local GRZBIET = {}
do
	local u = TYL
	for i = 0, math.ceil((U - T0) / KROK) do
		local t = T0 + i * KROK
		local f = kierunek(t)
		u = (u - f * u:Dot(f)).Unit
		u = (u + (TYL - f * TYL:Dot(f)) * (KROK * mix(4.5, 16, gladko(6.6, 6.95, t)))).Unit
		GRZBIET[i] = u
	end
end
local function osie(f, u)
	u = (u - f * u:Dot(f)).Unit
	return CM(Vector3.zero, f:Cross(u), f, u) -- Y = przód, Z = grzbiet
end
-- po uderzeniu podrywa się jednym obrotem najkrótszą drogą do pozycji pionowej
local OD, DO = osie(kierunek(U), GRZBIET[#GRZBIET]), osie(Vector3.yAxis, TYL)
local function rama(t)
	local p = poz(t)
	if t >= U then
		local o = OD:Lerp(DO, gladko(U, U + 0.62, t))
		return p, o.YVector, o.ZVector, o.XVector
	end
	local f = kierunek(t)
	local x = max(0, t - T0) / KROK
	local i = min(math.floor(x), #GRZBIET - 1)
	local u = GRZBIET[i]:Lerp(GRZBIET[i + 1], min(1, x - i))
	u = (u - f * u:Dot(f)).Unit
	return p, f, u, f:Cross(u)
end
F.rama = rama

---------------------------------------------------------------- skrzydła
-- czas, ramię, przedramię, dłoń (kąty w płaszczyźnie skrzydła), wachlarz, uniesienie, siła machania
local POZA = {
	{ 2.20, 76, -40, -92, 0.10, 26, 0 }, { 2.85, 60, 8, -30, 0.55, 16, 0.25 }, { 3.45, 48, 34, 18, 1.06, -6, 0.55 }, { 3.85, 40, 24, 6, 1, 2, 1 },
	{ 4.6, 30, 14, -8, 1, 5, 1.1 }, { 5.6, 28, 12, -10, 1, 5, 1.1 }, { 6.15, 40, 24, 2, 1, 12, 0.6 }, { 6.5, 62, 40, 14, 1.06, 24, 0.15 },
	{ 6.88, 26, -40, -68, 0.32, 12, 0.05 }, { 7.15, 20, -48, -76, 0.24, 8, 0.05 }, { 7.55, 64, 52, 34, 1.12, -6, 0.1 }, { 8.4, 56, 42, 22, 1.02, 0, 0.5 }, { 10.2, 50, 34, 14, 1, 4, 0.5 },
}
local FAZA = { { 1.6, 0 }, { 2.6, 0.35 }, { 3.4, 0.98 }, { 3.9, 1.42 }, { 4.6, 2.20 }, { 5.6, 3.25 }, { 6.2, 3.72 }, { 6.7, 3.95 }, { 7.2, 4.15 }, { 8.4, 4.9 }, { 10.2, 5.9 } }
local function mach(faza) return sin(faza + 0.35 * sin(faza)) end
local DL = { 5.2, 6.0, 4.6 } -- długości kości
local function kosci(t)
	local ph = klucze(FAZA, t, 2) * TAU
	local A, d0 = klucze(POZA, t, 7), klucze(POZA, t, 6)
	local w1, w2, w3 = mach(ph), mach(ph - 0.65), mach(ph - 1.30) -- fala biegnie od barku do czubka
	return rad(klucze(POZA, t, 2) + 11 * A * w1), rad(klucze(POZA, t, 3) + 15 * A * w2), rad(klucze(POZA, t, 4) + 19 * A * w3),
		rad(d0 + 24 * A * w1), rad(d0 * 0.7 + 30 * A * w2), rad(d0 * 0.4 + 36 * A * w3), klucze(POZA, t, 5)
end
local function stawy(t, bok)
	local p, f, u, s = rama(t)
	s *= bok
	local a1, a2, a3, d1, d2, d3, w = kosci(t)
	local function k(a, d) return (s * cos(a) + f * sin(a)) * cos(d) + u * sin(d) end
	local A = p + f * 1.5 + s * 1.1
	local B = A + k(a1, d1) * DL[1]
	local C = B + k(a2, d2) * DL[2]
	local D = C + k(a3, d3) * DL[3]
	return A, B, C, D, f, u, s, w, a3, d1, d3
end
function F.czubek(t, bok)
	local _, _, C, D = stawy(t, bok)
	return D + (D - C).Unit * 6.5
end

---------------------------------------------------------------- budowa
function F.nowy(dom, wzory, o)
	local s = setmetatable({ lista = {}, cz = {}, cf = {} }, F)
	local nr = 0
	local function pioro(w, tb, dol)
		nr += 1
		local m = wzory[w]:Clone()
		m.Name = "Pioro" .. nr
		m.Color = Color3.new(1, 1, 1):Lerp(RGB(188, 222, 255), los(nr, 3) * 0.7)
		m.Transparency = 1
		m.Parent = dom
		local k = { m = m, i = nr, tb = tb, a = los(nr, 1), b = los(nr, 2), c = los(nr, 4), ts = U + 0.95 + 1.0 * los(nr, 5) - 0.35 * (dol or 0), w = 0, l = 0, wl = false }
		table.insert(s.lista, k)
		return k
	end
	-- tułów i szyja: obręcze krótkich piór
	s.tulow = {}
	for i = 1, 12 do
		local n = if i <= 7 then 8 else 6
		for j = 1, n do
			table.insert(s.tulow, { q = (i - 0.7) / 12, f = (j + 0.5 * (i % 2)) / n * TAU, n = n, k = pioro(if (i + j) % 4 == 0 then 3 elseif (i + j) % 3 == 0 then 2 else 1, 1.60 + 0.42 * i / 12 + 0.10 * los(j, i)) })
		end
	end
	s.glowa, s.zuchwa = Siatki.glowa(), Siatki.zuchwa()
	s.glowaB, s.zuchwaB = s.glowa.Size, s.zuchwa.Size
	s.glowa.Name, s.zuchwa.Name = "Glowa", "Zuchwa"
	s.glowa.Parent, s.zuchwa.Parent = dom, dom
	s.oczy = {}
	for i = 1, 4 do
		local e = Instance.new("Part")
		e.Name, e.Shape, e.Material = "Oko" .. i, Enum.PartType.Ball, Enum.Material.Neon
		e.Color = if i <= 2 then RGB(26, 34, 150) else RGB(210, 250, 255)
		e.Anchored, e.CanCollide, e.CanQuery, e.CanTouch, e.CastShadow = true, false, false, false, false
		e.Parent = dom
		s.oczy[i] = e
	end
	s.czub = {}
	for i = 1, 9 do s.czub[i] = pioro(if i % 2 == 0 then 3 else 1, 2.15 + 0.05 * i) end
	-- ogon: wachlarz i pióra na wstęgach
	s.ogon, s.wst, s.wstP = {}, {}, {}
	for i = 1, 11 do s.ogon[i] = pioro(if i % 3 == 0 then 3 elseif i % 2 == 0 then 2 else 1, 2.3 + 0.03 * i) end
	for j = 1, 5 do
		s.wst[j] = L.Wstega.nowa(o, 12, {
			{ w = 3.0, k0 = RGB(60, 150, 255), k1 = RGB(150, 130, 255), a = 0.42, z = -0.6 },
			{ w = 0.8, k0 = RGB(214, 248, 255), k1 = RGB(110, 210, 255), a = 0.85, z = -0.3 },
		})
		s.wstP[j] = {}
		for i = 1, 8 do s.wstP[j][i] = pioro((i + j) % 3 + 1, 2.4 + 0.06 * i + 0.02 * j) end
	end
	-- skrzydła: lotki, dwa rzędy pokryw i grzbiet wzdłuż kości
	s.skrz = {}
	for q = 1, 2 do
		local r = { bok = if q == 1 then 1 else -1, rz = {} }
		for w, d in {
			{ n = 23, dl = 1, gr = 0.42, sz = 1 }, { n = 16, dl = 0.50, gr = 0.85, sz = 1.05 }, { n = 13, dl = 0.27, gr = 1.25, sz = 1.25 }, { n = 11, dl = 0.30, gr = 1.35, sz = 0.72 },
		} do
			local rz = { d = d }
			for i = 1, d.n do
				local p = (i - 0.5) / d.n
				local wz = if w == 1 then (if p > 0.62 then (if i % 2 == 0 then 3 else 2) else (if i % 3 == 0 then 3 elseif i % 2 == 0 then 1 else 2)) elseif w == 2 then (if i % 3 == 0 then 3 else i % 2 + 1) else 1
				rz[i] = pioro(wz, 2.25 + 0.72 * p + 0.07 * (4 - w), p)
			end
			r.rz[w] = rz
		end
		r.luna = L.Wstega.nowa(o, 8, { { w = 1, k0 = RGB(70, 170, 255), k1 = RGB(160, 130, 255), a = 0.34, z = -1.5 } })
		s.skrz[q] = r
	end
	s.rdzen = L.Wstega.nowa(o, 6, { { w = 1, k0 = RGB(90, 190, 255), k1 = RGB(200, 244, 255), a = 0.55, z = -0.6 } })
	return s
end

function F:_schowaj(k)
	if k.wl then k.wl = false k.m.Transparency = 1 end
end
-- Ustawia pióro; dokłada przylot z wiru przy narodzinach i odlot przy rozpadzie.
function F:_poloz(k, p, kier, n, w, l, d, t)
	if t <= k.tb or t >= k.ts + 1.25 then return self:_schowaj(k) end
	local y = kier.Unit
	local sr, sk = p + y * (l / 2), 1
	if t < k.tb + ROSN then
		local q = (t - k.tb) / ROSN
		local e = gladko(0, 1, q)
		local f = k.a * TAU + 4.4 * (t - 1.6) + 1.5 * q
		local r = 4.5 + 5.5 * k.b
		local st = GNIAZDO + V3(cos(f) * r, -6 + 8 * k.c + 2.5 * q, sin(f) * r * 0.8)
		sr = st:Lerp(sr, e)
		y = (V3(-sin(f), 0.7, cos(f)):Lerp(y, e) + V3(0.001, 0, 0)).Unit
		sk = mix(0.30, 1, e) * gladko(0, 0.35, q)
	end
	if t > k.ts then
		local q = t - k.ts
		local e = 1 - exp(-1.9 * q)
		local od = sr - self.srodek
		local f = 1.3 * e * (0.5 + k.a)
		od = V3(od.X * cos(f) - od.Z * sin(f), od.Y, od.X * sin(f) + od.Z * cos(f))
		sr = self.srodek + od * (1 + 0.38 * e) + V3(0.6 * sin(q * 4 + k.a * 9), (2.5 + 4 * k.b) * e, 0)
		y = y:Lerp(V3(sin(k.a * 40), cos(k.b * 40), sin(k.c * 40)), 0.75 * e).Unit
		sk = 1 - gladko(0, 1.0, q)
	end
	if sk < 0.02 then return self:_schowaj(k) end
	local z = n - y * n:Dot(y)
	z = if z.Magnitude > 1e-3 then z.Unit else y:Cross(V3(0.3, 0.2, 0.9)).Unit
	local W, H = w * sk, l * sk
	if not k.wl then k.wl = true k.m.Transparency = 0 end
	if math.abs(W - k.w) + math.abs(H - k.l) > 0.006 then
		k.w, k.l = W, H
		k.m.Size = V3(W, H, d * sk)
	end
	local c = #self.cz + 1
	self.cz[c], self.cf[c] = k.m, CM(sr, y:Cross(z), y, z)
end

local KREG = { [0] = { -2.9, 0.15, 0.50 }, { -1.2, 0.05, 1.12 }, { 0.8, -0.30, 1.62 }, { 2.7, -0.30, 1.35 }, { 4.2, 0.10, 0.86 }, { 5.6, 0.42, 0.62 }, { 6.9, 0.20, 0.56 } }

function F:ustaw(t, kam)
	if t < 1.55 or t > U + 3.3 then
		if self.czynny ~= false then
			self.czynny = false
			for _, k in self.lista do self:_schowaj(k) end
			for _, w in self.wst do w:schowaj() end
			for _, r in self.skrz do r.luna:schowaj() end
			self.rdzen:schowaj()
			self.glowa.Transparency, self.zuchwa.Transparency = 1, 1
			for _, e in self.oczy do e.Transparency = 1 end
		end
		return
	end
	self.czynny = true
	table.clear(self.cz) table.clear(self.cf)
	local p, f, u, s = rama(t)
	self.srodek = p
	local gasnie = 1 - gladko(U + 0.9, U + 1.9, t)

	-- 1. TUŁÓW: kręgosłup wygina się z opóźnieniem za machnięciem
	local ph = klucze(FAZA, t, 2) * TAU
	local A = klucze(POZA, t, 7)
	local pkt, pr = {}, {}
	for i = 0, 6 do
		local k = KREG[i]
		local fala = 0.28 * A * sin(ph - 0.5 * i) * (0.4 + 0.12 * i)
		pkt[i] = p + f * k[1] + u * (k[2] - fala) + s * (0.22 * sin(t * 1.7 - 0.5 * i) * (i / 6) ^ 2)
		pr[i] = V3(k[3], 0, 0)
	end
	local kreg, grub = L.przez(pkt, 6), L.przez(pr, 6)
	local oddech = 1 + 0.03 * sin(t * 3)
	for _, x in self.tulow do
		local c = kreg(x.q)
		local st = (kreg(x.q + 0.02) - kreg(x.q - 0.02)).Unit
		local r = grub(x.q).X * oddech
		local a = st:Cross(u).Unit
		local b = a:Cross(st)
		local na = a * cos(x.f) + b * sin(x.f)
		local l = 1.5 + 1.25 * r
		self:_poloz(x.k, c + na * (r * 0.86) + st * (l * 0.35), na * 0.24 - st, na, TAU * r / x.n * 1.75, l, 0.55, t)
	end
	self.rdzen:pokaz(kreg, function(q) return 6.5 * grub(math.clamp(q, 0, 1)).X, gladko(1.7, 2.2, t) * gasnie end)

	-- 2. GŁOWA: w zawisie patrzy w bok i na bohatera, w locie przed siebie
	local wG = gladko(3.6, 4.4, t) * (1 - gladko(U + 0.1, U + 0.6, t))
	local spoj = gladko(2.75, 3.35, t)
	local bok = V3(-0.80, -0.38 + 0.36 * spoj + 0.10 * sin(t * 1.3), 0.46)
	if t > U then bok = V3(-0.72, 0.30, 0.42) end
	local dz = bok:Lerp(f + V3(0, 0.02, 0), wG).Unit
	local gora = f:Lerp(u, wG)
	gora = (gora - dz * gora:Dot(dz)).Unit
	local gk = gladko(2.30, 2.85, t) * (1 - gladko(U + 1.05, U + 1.75, t))
	local gl = CFrame.lookAt(kreg(1) + dz * 0.45 + gora * 0.25, kreg(1) + dz * 3, gora)
	local ge = 1.32 * max(gk, 0.01)
	local wid = if gk < 0.02 then 1 else 0
	self.glowa.Transparency, self.zuchwa.Transparency = wid, wid
	self.glowa.Size, self.glowa.CFrame = self.glowaB * ge, gl
	-- krzyk: przy rozłożeniu skrzydeł i tuż przed nurkowaniem
	local krzyk = gladko(3.15, 3.4, t) * (1 - gladko(3.75, 4.0, t)) + gladko(6.3, 6.5, t) * (1 - gladko(6.75, 7.0, t)) + gladko(U + 0.15, U + 0.35, t) * (1 - gladko(U + 0.8, U + 1.0, t))
	self.zuchwa.Size = self.zuchwaB * ge
	self.zuchwa.CFrame = gl * CFrame.new(0, -0.16 * ge, -0.92 * ge) * CFrame.Angles(rad(-6 - 26 * krzyk), 0, 0)
	for i, e in self.oczy do
		local z = if i % 2 == 0 then 1 else -1
		e.Transparency = wid
		if i <= 2 then
			e.Size = V3(0.40, 0.40, 0.40) * ge
			e.CFrame = gl * CFrame.new(0.42 * z * ge, 0.24 * ge, -0.42 * ge)
		else
			e.Size = V3(0.15, 0.15, 0.15) * ge
			e.CFrame = gl * CFrame.new(0.58 * z * ge, 0.33 * ge, -0.50 * ge)
		end
	end
	for i, k in self.czub do
		local x = (i - 5) / 4
		local fal = 0.16 * sin(t * 4 - math.abs(x) * 2 + i)
		local kier = -dz * (0.75 + 0.5 * wG) + gora * (0.95 - 0.55 * math.abs(x) - 0.35 * wG + fal) + gl.RightVector * (x * 0.85 + fal * 0.4)
		self:_poloz(k, gl.Position - dz * (0.35 + 0.3 * math.abs(x)) + gora * 0.45 + gl.RightVector * (x * 0.4), kier, gl.RightVector + gora * 0.3, 0.72, (4.3 - 1.5 * math.abs(x)) * 0.95, 0.35, t)
	end

	-- 3. OGON
	local nasada = kreg(0.03)
	local op, of, ou, os = rama(t - 0.10)
	local wach = mix(0.45, 1, 1 - gladko(6.6, 6.85, t) * (1 - gladko(U, U + 0.3, t)))
	for i, k in self.ogon do
		local x = (i - 6) / 5
		local a = x * 0.95 * wach + 0.05 * sin(t * 2.6 + i)
		local kier = -of * cos(a) + os * sin(a) + ou * (0.10 * sin(ph - 2.2 - math.abs(x)) * A)
		self:_poloz(k, nasada + f * 0.5 + s * (x * 0.35), kier, u + s * (0.18 * (if i % 2 == 0 then 1 else -1)), 1.55, 8.6 - 2.4 * math.abs(x), 0.4, t)
	end
	-- wstęgi: dalsze punkty powtarzają tor z przeszłości, więc ciągną się dokładnie za lotem
	local wzr = gladko(2.35, 3.3, t) * (1 - gladko(U + 0.9, U + 1.8, t))
	local dlugo = mix(9.5, 15, gladko(3.6, 4.5, t)) * wzr
	local zawis = 1 - gladko(3.6, 4.5, t) * (1 - gladko(U, U + 0.35, t))
	local probki = {}
	for i = 0, 12 do
		local q = i / 12
		local tt = t - 0.62 * q * (1 - 0.92 * gladko(U, U + 0.45, t)) -- po uderzeniu ogon dogania ciało
		local a, b, c, d = rama(max(1.6, tt))
		probki[i] = { a, b, c, d, q }
	end
	for j, w in self.wst do
		local x = (j - 3) / 2
		local pk = {}
		for i, r in probki do
			local q = r[5]
			local ff = t * 2.1 - q * 4.2 + j * 1.9
			local c = r[1] - r[2] * (3.4 + dlugo * q * (1 - 0.25 * math.abs(x)))
				+ r[4] * (x * (0.7 + 4.2 * q) + 1.1 * q * sin(ff)) + r[3] * (0.9 * q * cos(ff))
			-- w zawisie ogon zawija się wokół osi bohatera
			local kr = zawis * q * q
			c += V3(cos(ff * 0.7) * 3.2, 0, sin(ff * 0.7) * 2.6) * kr
			pk[i] = V3(c.X, 1.2 + math.log(1 + exp((c.Y - 1.2) * 1.3)) / 1.3, c.Z)
		end
		local fn = L.przez(pk, 12)
		w:pokaz(fn, function(q)
			q = math.clamp(q, 0, 1)
			return 0.75 * (1 - 0.65 * q), wzr * (1 - gladko(0.55, 1, q))
		end)
		for i, k in self.wstP[j] do
			local q = (i - 0.3) / 8
			local st = fn(q + 0.03) - fn(q)
			local skr = t * 1.6 + i * 0.8 + j
			self:_poloz(k, fn(q), st, V3(cos(skr), 0.4, sin(skr)), (1.15 - 0.55 * q) * (if i == 8 then 1.5 else 1), (3.0 - 1.1 * q) * max(0.05, wzr) * (if i == 8 then 1.35 else 1), 0.32, t)
		end
	end

	-- 4. SKRZYDŁA
	for _, r in self.skrz do
		local a0, b0, c0, d0, _, _, ss, wa, a3, dh1, dh3 = stawy(t, r.bok)
		local _, _, _, _, _, _, _, _, a3p, dh1p, dh3p = stawy(t - 0.09, r.bok) -- czubki piór spóźniają się za ręką
		local kosc = L.przez({ [0] = a0, a0:Lerp(b0, 0.62), b0:Lerp(c0, 0.18), b0:Lerp(c0, 0.70), c0:Lerp(d0, 0.25), d0 }, 5)
		for w, rz in r.rz do
			local d = rz.d
			for i = 1, d.n do
				local q = (i - 0.5) / d.n
				local k = rz[i]
				local at = kosc(q)
				if w == 4 then
					local st = kosc(q + 0.04) - kosc(q - 0.04)
					self:_poloz(k, at - st.Unit * 0.6, st + f * 0.12, u, 1.25 - 0.35 * q, 2.6 - 0.8 * q, 1.0, t)
				else
					local konc = mix(a3p, a3, 0.4) + rad(10)
					local od = rad(-98)
					local be = od + (konc - od) * q ^ 1.12 * mix(wa, 1, 0.25 * q) + rad(1.6 * sin(t * 3.1 + i * 1.3) + (if w > 1 then 7 * (w - 1) else 0))
					local dh = mix(mix(dh1p, dh3p, q), mix(dh1, dh3, q), 0.35)
					local kier = (ss * cos(dh) + u * sin(dh)) * cos(be) + f * sin(be)
					local l = (4.4 + 6.6 * q ^ 0.8) * (1 - 0.20 * gladko(0.86, 1, q)) * d.dl * (0.94 + 0.12 * k.b)
					local sz = (0.95 + 0.075 * l / d.dl) * d.sz
					local nz = u * r.bok + ss * (0.22 * (if i % 2 == 0 then 1 else 0.4))
					self:_poloz(k, at - kier.Unit * (0.35 * w), kier, nz, sz, l, d.gr, t)
				end
			end
		end
		r.luna:pokaz(function(q) return kosc(q) - f * 1.6 end, function(q)
			q = math.clamp(q, 0, 1)
			return 12 * (0.5 + 0.5 * sin(pi * q)), 0.8 * gladko(2.6, 3.4, t) * gasnie * sin(pi * (0.08 + 0.86 * q))
		end)
	end
	if self.glowa:IsDescendantOf(workspace) then
		workspace:BulkMoveTo(self.cz, self.cf, Enum.BulkMoveMode.FireCFrameChanged)
	else
		for i, m in self.cz do m.CFrame = self.cf[i] end
	end
end

return F
