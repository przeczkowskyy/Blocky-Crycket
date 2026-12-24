--!native
--!optimize 2
-- Siatki strzału „GALAXY YARN”: skręcona włóczka (żywa, wiele nitek w jednej siatce), kłębek na piłce, galaktyka na posadzce,
-- gwiazdka, pętla i wielka łapa z włóczki. Włóczka jest kryjąca (Neon, przezroczystość 0): zamiast gasnąć, cienieje do zera.
-- Splot robi geometria: przekrój to trzy pasma (jasny grzbiet, ciemny rowek), które skręcają się wzdłuż nitki.
local AssetService = game:GetService("AssetService")
local L = require(script.Parent.Klocki)
local S = require(script.Parent.Siatki)
local U = require(script.Parent.Uklad)
local gladko, mix, los, E = L.gladko, L.mix, L.los, S.E
local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, pi, min, max, abs, sqrt = math.sin, math.cos, math.pi, math.min, math.max, math.abs, math.sqrt
local TAU = 2 * pi
local W = U.WLOCZKA
local N = {}

-- barwy nitek na ekranie: {jasny grzbiet, barwa pasma, rowek}
N.ROZ = { RGB(255, 176, 238), RGB(255, 92, 206), RGB(176, 16, 128) }
N.LILA = { RGB(224, 180, 255), RGB(180, 104, 255), RGB(92, 30, 190) }
N.BLEKIT = { RGB(170, 206, 255), RGB(88, 142, 255), RGB(38, 52, 206) }
local function miks(a, b, x) return { a[1]:Lerp(b[1], x), a[2]:Lerp(b[2], x), a[3]:Lerp(b[3], x) } end
N.miks = miks

---------------------------------------------------------------- żywa włóczka
local BOKI, NA_OBROT = 6, 8 -- boki przekroju i pierścienie na jeden pełny skręt
local WYS = { 1, 0.64, 1, 0.64, 1, 0.64 }
local GDZIE = V3(0, -60, 0) -- schowana nitka leży pod posadzką jako punkt (musi mieścić się w `polowa`, inaczej przesuwa się środek części)
local Przedza = {}
Przedza.__index = Przedza
local Nitka = {}
Nitka.__index = Nitka
function Przedza.nowa(polowa, gdzie)
	local em = AssetService:CreateEditableMesh()
	L.naroza(em, polowa)
	return setmetatable({ em = em, lista = {}, gdzie = gdzie or GDZIE }, Przedza)
end
-- barwa(s) → {grzbiet, pasmo, rowek}; s = 0–1 wzdłuż nitki
function Przedza:nitka(n, barwa)
	local em = self.em
	local v, k = table.create((n + 1) * BOKI), table.create((n + 1) * BOKI)
	for i = 0, n do
		local b = barwa(i / n)
		local a = { E(b[1]), E(b[3]), E(b[2]), E(b[3]), E(b[1]:Lerp(b[2], 0.55)), E(b[3]) }
		for j = 1, BOKI do
			v[i * BOKI + j] = em:AddVertex(self.gdzie)
			k[i * BOKI + j] = em:AddColor(a[j], 1)
		end
	end
	for i = 0, n - 1 do
		for j = 1, BOKI do
			local q = j % BOKI + 1
			local a, b, c, d = i * BOKI + j, i * BOKI + q, (i + 1) * BOKI + j, (i + 1) * BOKI + q
			em:SetFaceColors(em:AddTriangle(v[a], v[b], v[c]), { k[a], k[b], k[c] })
			em:SetFaceColors(em:AddTriangle(v[b], v[d], v[c]), { k[b], k[d], k[c] })
		end
	end
	local x = setmetatable({ em = em, gdzie = self.gdzie, n = n, v = v, wl = false, p = table.create(n + 1), lok = self.lok }, Nitka)
	table.insert(self.lista, x)
	return x
end
function Przedza:gotowe(nazwa, dom)
	self.em = L.zywa(self.em)
	for _, x in self.lista do x.em = self.em end
	local m = L.czesc(self.em, Enum.Material.Neon, 0, true)
	m.Name, m.CFrame, m.Parent = nazwa, CFrame.identity, dom
	self.m = m
	return m
end
function Nitka:schowaj()
	if not self.wl then return end
	self.wl = false
	for _, x in self.v do self.em:SetPosition(x, self.gdzie) end
end
-- f(s) → punkt, r(s) → promień; faza: obrót skrętu (rad), dzięki niej nitka może się przewijać
function Nitka:pokaz(f, r, faza)
	self.wl = true
	local em, v, n, p = self.em, self.v, self.n, self.p
	for i = 0, n do p[i] = if self.lok then f(i / n) else L.P(f(i / n)) end -- `lok`: siatka jeździ ze swoją częścią (kłębek na piłce)
	local no, T = nil, Vector3.xAxis
	local kr = TAU / NA_OBROT
	for i = 0, n do
		local st = p[min(n, i + 1)] - p[max(0, i - 1)]
		local m = st.Magnitude
		if m > 1e-4 then T = st / m end
		no = no or (if abs(T.Y) < 0.9 then Vector3.yAxis else Vector3.xAxis)
		no -= T * no:Dot(T)
		if no.Magnitude < 1e-3 then
			no = if abs(T.X) < 0.9 then Vector3.xAxis else Vector3.zAxis
			no -= T * no:Dot(T)
		end
		no = no.Unit
		local bi = T:Cross(no)
		local w, fi, q = r(i / n), (faza or 0) + i * kr, i * BOKI
		for j = 1, BOKI do
			local a, ra = fi + (j - 1) * TAU / BOKI, w * WYS[j]
			em:SetPosition(v[q + j], p[i] + no * (cos(a) * ra) + bi * (sin(a) * ra))
		end
	end
end
N.Przedza = Przedza

---------------------------------------------------------------- nieruchome nitki (łapa, pętla)
-- pkt[0..n]; prom(i) promień; barwa(i, j, normalna) → kolor; widac(normalna) → czy ściana w ogóle może być w kadrze
local PLYTKO = { 1, 0.80, 1, 0.80, 1, 0.80 } -- płytszy rowek: z bliska obrys nie jest postrzępiony
local function sznur(em, pkt, n, prom, barwa, widac, naObrot, zamkn)
	local v, k, nm = {}, {}, {}
	local no, T = nil, Vector3.xAxis
	for i = 0, n do
		local st = if zamkn then pkt[(i + 1) % n] - pkt[(i - 1) % n] else pkt[min(n, i + 1)] - pkt[max(0, i - 1)]
		if st.Magnitude > 1e-5 then T = st.Unit end
		no = no or (if abs(T.Y) < 0.9 then Vector3.yAxis else Vector3.xAxis)
		no = (no - T * no:Dot(T)).Unit
		local bi = T:Cross(no)
		local w = prom(i)
		v[i], k[i], nm[i] = {}, {}, {}
		for j = 1, BOKI do
			local a = i * TAU / naObrot + (j - 1) * TAU / BOKI
			local q = no * cos(a) + bi * sin(a)
			nm[i][j], v[i][j], k[i][j] = q, em:AddVertex(pkt[i] + q * (w * PLYTKO[j])), em:AddColor(E(barwa(i, j, q)), 1)
		end
	end
	for i = 0, n - 1 do
		for j = 1, BOKI do
			local q = j % BOKI + 1
			if not widac or widac((nm[i][j] + nm[i][q]) / 2) then
				em:SetFaceColors(em:AddTriangle(v[i][j], v[i][q], v[i + 1][j]), { k[i][j], k[i][q], k[i + 1][j] })
				em:SetFaceColors(em:AddTriangle(v[i][q], v[i + 1][q], v[i + 1][j]), { k[i][q], k[i + 1][q], k[i + 1][j] })
			end
		end
	end
end
local function siatka(r)
	local em = AssetService:CreateEditableMesh()
	L.naroza(em, r)
	return em
end
local function kladz(em, prz) return L.czesc(em, Enum.Material.Neon, prz or 0) end
local function pasmo(b, j) return if j % 2 == 0 then b[3] elseif j == 1 then b[1] elseif j == 3 then b[2] else b[1]:Lerp(b[2], 0.55) end

-- pętla włóczki o promieniu 1 (leży w XZ): zryw nitek przy kopnięciu i w siatce
function N.petla(b)
	local em = siatka(1.2)
	local n, pkt = 168, {}
	for i = 0, n do
		local a = i / n * TAU
		pkt[i] = V3(cos(a), 0.05 * sin(a * 5), sin(a)) * (1 + 0.03 * sin(a * 7))
	end
	sznur(em, pkt, n, function() return 0.036 end, function(_, j) return pasmo(b, j) end, nil, 7, true)
	return kladz(em)
end

-- Kłębek: jedna długa nitka w układzie piłki, trzy pasy po cztery zwoje w różnych kierunkach. Łaty piłki prześwitują tylko w kilku miejscach.
N.ZWOJE = 12
local PAS = { CFrame.Angles(0.25, 0, 0.35), CFrame.Angles(1.25, 0.5, -0.25), CFrame.Angles(0.35, 0.9, 1.35) }
function N.naKlebku(q, R) -- q = 0–1 wzdłuż nitki
	local z = math.clamp(q, 0, 1) * N.ZWOJE
	local b = min(2, z // 4)
	local wp = z - 4 * b
	local cf = PAS[b + 1]
	if b < 2 then cf = cf:Lerp(PAS[b + 2], gladko(3.35, 4, wp)) end
	local d = mix((wp / 4 - 0.5) * 0.98, -0.49, if b < 2 then gladko(3.45, 4, wp) else 0)
	local a = z * TAU
	local ro = sqrt(1 - d * d)
	return cf * (V3(cos(a) * ro, d, sin(a) * ro) * (R + 0.030 * (z / 4)))
end

-- Gwiazdka o zaokrąglonych ramionach, pulchna, promień 1, przodem do ±Z
function N.gwiazdka()
	local em = siatka(1.1)
	local n = 50
	local js, sr, br = em:AddColor(E(RGB(255, 246, 226)), 1), em:AddColor(E(RGB(255, 214, 190)), 1), em:AddColor(E(RGB(255, 164, 196)), 1)
	for _, z in { -1, 1 } do
		local c = em:AddVertex(V3(0, 0, 0.30 * z))
		local w1, w2 = {}, {}
		for i = 0, n - 1 do
			local a = i / n * TAU + pi / 2
			local r = 0.50 + 0.50 * (0.5 + 0.5 * cos((a - pi / 2) * 5)) ^ 1.15
			w1[i], w2[i] = em:AddVertex(V3(cos(a) * r * 0.62, sin(a) * r * 0.62, 0.22 * z)), em:AddVertex(V3(cos(a) * r, sin(a) * r, 0))
		end
		for i = 0, n - 1 do
			local q = (i + 1) % n
			local function tr(a, b, d, ka, kb, kd)
				if z < 0 then b, d, kb, kd = d, b, kd, kb end
				em:SetFaceColors(em:AddTriangle(a, b, d), { ka, kb, kd })
			end
			tr(c, w1[i], w1[q], js, sr, sr)
			tr(w1[i], w2[i], w1[q], sr, br, sr)
			tr(w1[q], w2[i], w2[q], sr, br, br)
		end
	end
	return kladz(em)
end

-- Spiralna galaktyka z nitek: płaska, w XZ, promień 1. Warstwy kręcą się w innym tempie, więc nitki się przeplatają.
function N.galaktyka(nr)
	local em = siatka(1.05)
	local BK, KR = { -1, -0.45, 0, 0.45, 1 }, { 0, 0.85, 1, 0.85, 0 }
	local ile, n = if nr == 1 then 6 else 5, 150
	for g = 1, ile do
		local b = if nr == 1 then (if g % 3 == 0 then N.LILA else N.ROZ) else (if g % 2 == 0 then N.BLEKIT else N.LILA)
		local f0, obr = g / ile * TAU + nr, mix(1.15, 1.75, los(g, nr + 0.3))
		local r0, r1 = mix(0.16, 0.30, los(g, nr + 0.5)), mix(0.80, 1.0, los(g, nr + 0.7))
		local gr = mix(0.020, 0.034, los(g, nr + 0.9))
		local function pun(x)
			local r = mix(r0, r1, x) + 0.012 * sin(x * 19 + g)
			local f = f0 + obr * TAU * x ^ 0.85
			return V3(cos(f) * r, 0, sin(f) * r)
		end
		local pv, pk
		for i = 0, n do
			local s = i / n
			local bok = Vector3.yAxis:Cross(pun(min(1, s + 0.004)) - pun(max(0, s - 0.004))).Unit
			local kr = gladko(0, 0.10, s) * (1 - gladko(0.55, 1, s))
			local sk = 0.5 + 0.5 * sin(i * TAU / 5) -- splot: jasne i ciemne pasma na przemian
			local c = b[2]:Lerp(b[3], 0.45 * sk):Lerp(b[1], 0.55 * (1 - sk))
			local v, k = {}, {}
			for j = 1, 5 do
				v[j] = em:AddVertex(pun(s) + bok * (BK[j] * gr * (0.5 + 0.5 * kr)))
				k[j] = em:AddColor(E(if j == 3 then c:Lerp(b[1], 0.35) else c:Lerp(b[3], 0.35)), KR[j] * kr)
			end
			if pv then
				for j = 1, 4 do
					em:SetFaceColors(em:AddTriangle(pv[j], v[j], pv[j + 1]), { pk[j], k[j], pk[j + 1] })
					em:SetFaceColors(em:AddTriangle(pv[j + 1], v[j], v[j + 1]), { pk[j + 1], k[j], k[j + 1] })
				end
			end
			pv, pk = v, k
		end
	end
	local m = kladz(em, 0.02)
	m.DoubleSided = true
	return m
end
function N.lunaPosadzki() return S.krag({ { 0, W.roz, 0.62 }, { 0.18, W.roz, 0.46 }, { 0.42, W.mag, 0.26 }, { 0.70, W.fiolet, 0.13 }, { 1, W.fiolet, 0 } }, 64) end

---------------------------------------------------------------- wielka łapa z włóczki (jednostka = pół wysokości dłoni; +Y palce, +Z wewnętrzna strona)
local SWIATLO, TYL = V3(0.45, 0.35, 0.82).Unit, V3(-0.95, 0.25, 0.1).Unit
local CIEN, KONTRA = RGB(64, 10, 92), RGB(96, 90, 255)
-- q: normalna nitki, nw: normalna bryły pod nitką
local function oswietl(b, j, q, nw, ciemniej)
	local l = math.clamp(0.42 + 0.62 * (0.35 * q + 0.65 * nw):Dot(SWIATLO), 0, 1) * (1 - (ciemniej or 0))
	local c = CIEN:Lerp(pasmo(b, j), min(1, l * 1.35)):Lerp(b[1], max(0, l - 0.7))
	return c:Lerp(KONTRA, 0.40 * max(0, (0.5 * q + 0.5 * nw):Dot(TYL)))
end
-- nić nawinięta ściśle na bryłę obrotową; f(x, a) → punkt i normalna; x = 0–1 od dołu do góry
local function nawin(em, f, dl, r, naZwoj, b, od, do_, skok, cien) -- cien(x): przyciemnienie wzdłuż bryły
	od, do_ = od or 0, do_ or 1
	local n = math.ceil(dl * (do_ - od) / (skok or 1.62 * r) * naZwoj)
	local pkt, nw = {}, {}
	for i = 0, n do pkt[i], nw[i] = f(mix(od, do_, i / n), i / naZwoj * TAU) end
	sznur(em, pkt, n, function(i) return r * min(1, 0.3 + min(i, n - i) * 0.12) end,
		function(i, j, q) return oswietl(b, j, q, nw[i], cien and cien(i / n)) end,
		function(q) return q.Z > -0.72 end, 7)
end
local function elipsoida(cf, rx, ry, rz)
	return function(x, a)
		local h = (x - 0.5) * pi * 0.985
		local c = cos(h)
		local q = V3(cos(a) * c, sin(h), sin(a) * c)
		return cf * V3(q.X * rx, q.Y * ry, q.Z * rz), cf:VectorToWorldSpace(V3(q.X / rx, q.Y / ry, q.Z / rz).Unit)
	end
end
local function wypelnij(em, f, n, m) -- ciemny środek: nie widać przez szpary
	local v, k = {}, em:AddColor(E(RGB(120, 12, 104)), 1)
	for i = 0, n do
		v[i] = {}
		for j = 0, m - 1 do
			local p, q = f(i / n, j / m * TAU)
			v[i][j] = em:AddVertex(p - q * 0.02)
		end
	end
	for i = 0, n - 1 do
		for j = 0, m - 1 do
			local q = (j + 1) % m
			em:SetFaceColors(em:AddTriangle(v[i][j], v[i + 1][j], v[i][q]), { k, k, k })
			em:SetFaceColors(em:AddTriangle(v[i][q], v[i + 1][j], v[i + 1][q]), { k, k, k })
		end
	end
end
local function rozeta(em, cf, rx, ry, kopula, r, b) -- poduszka: płasko zwinięta nitka
	local zw = max(rx, ry) / (1.7 * r)
	local n = math.ceil(zw * 20)
	local pkt, nw = {}, {}
	for i = 0, n do
		local s = i / n
		local a = s * zw * TAU
		pkt[i] = cf * V3(cos(a) * rx * s, sin(a) * ry * s, kopula * (1 - s * s))
		nw[i] = cf:VectorToWorldSpace(V3(cos(a) * s * 0.7, sin(a) * s * 0.7, 1).Unit)
	end
	sznur(em, pkt, n, function(i) return r * min(1, 0.4 + (n - i) * 0.1) end, function(i, j, q) return oswietl(b, j, q, nw[i]) end, function(q) return q.Z > -0.35 end, 7)
end
function N.lapa()
	local ROZ2 = { RGB(255, 190, 240), RGB(255, 104, 208), RGB(188, 22, 140) }
	local KREM = { RGB(255, 244, 252), RGB(255, 196, 240), RGB(222, 92, 190) }
	local wynik = {}
	do -- palce
		local em = siatka(3)
		for i, d in S.PALCE do
			local f = elipsoida(CF(d[1] * 1.02, d[2] + 0.05, 0.04) * CFrame.Angles(0, 0, math.rad(d[3])), 0.235 * d[4], 0.43 * d[4], 0.27)
			wypelnij(em, f, 8, 12)
			nawin(em, f, 1.10 * d[4], 0.062, 14, if i == 2 then miks(ROZ2, N.LILA, 0.35) else ROZ2, 0, 1, nil, function(x) return 0.55 * (1 - gladko(0.15, 0.55, x)) end)
		end
		table.insert(wynik, kladz(em))
	end
	do -- dłoń i poduszki
		local em = siatka(3)
		local f = elipsoida(CF(0, -0.18, 0), 0.76, 0.62, 0.40)
		wypelnij(em, f, 10, 20)
		nawin(em, f, 1.85, 0.080, 24, ROZ2)
		for _, d in S.PALCE do rozeta(em, CF(d[1] * 1.02, d[2] + 0.04, 0.27) * CFrame.Angles(-0.10, 0, math.rad(d[3])), 0.155 * d[4], 0.20 * d[4], 0.06, 0.042, KREM) end
		rozeta(em, CF(0, -0.17, 0.42), 0.42, 0.34, 0.08, 0.056, KREM)
		table.insert(wynik, kladz(em))
	end
	do -- przedramię i niebieskie zwoje
		local em = siatka(3)
		local function ramie(o, fa)
			return function(x, a)
				a += fa or 0
				local y = mix(-2.75, -0.52, x)
				local g = mix(0.60, 0.47, x) + o
				return V3(cos(a) * g + 0.03 * sin(y * 4), y, sin(a) * g * 0.80 - 0.04), V3(cos(a), 0, sin(a))
			end
		end
		wypelnij(em, ramie(0), 6, 18)
		nawin(em, ramie(0), 2.23, 0.088, 20, ROZ2)
		nawin(em, ramie(0.10), 2.23, 0.092, 22, N.BLEKIT, 0.18, 0.90, 0.62)
		nawin(em, ramie(0.11, 2.1), 2.23, 0.070, 22, N.LILA, 0.02, 0.97, 0.80)
		table.insert(wynik, kladz(em))
	end
	return wynik
end
return N
