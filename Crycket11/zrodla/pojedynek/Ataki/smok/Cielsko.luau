--!native
--!optimize 2
-- Ciało smoka: jedno długie pociągnięcie pędzla. Szeroka wstęga po torze piłki, zwrócona do kamery i lekko wypukła.
-- Włoski pędzla, suche brzegi i szary spód są zapisane w barwach wierzchołków, w ruchu zmieniają się tylko położenia.
-- Współrzędne ciała: u = 0 kark, 1 koniec ogona; v = 1 grzbiet, −1 brzuch. Na nich leżą łuski, grzywa i luźne włoski.
local AssetService = game:GetService("AssetService")
local L = require(script.Parent.Klocki)
local S = require(script.Parent.SiatkiStrzalu)
local gladko, mix, los = L.gladko, L.mix, L.los
local V3 = Vector3.new
local sin, cos, pi, min, max, abs = math.sin, math.cos, math.pi, math.min, math.max, math.abs
local TAU = 2 * pi
local C = {}
C.__index = C
local N, M = 84, 22 -- podział wzdłuż i w poprzek
local PRZ = V3(0, 0, 3) -- środek siatki łusek bliżej kamery, żeby rysowały się na wstędze

function C.nowe(dom)
	local s = setmetatable({ P = {}, B = {}, K = {}, W = {}, wl = true, lw = true }, C)
	-- 1. wstęga
	local em = AssetService:CreateEditableMesh()
	L.naroza(em, 100)
	local v, k = {}, {}
	local czarny, szary, sredni = S.E(S.TUSZ), S.E(S.SZARY), S.E(S.SREDNI)
	for i = 0, N do
		v[i], k[i] = {}, {}
		local u = i / N
		for j = 0, M do
			local w = 2 * j / M - 1
			v[i][j] = em:AddVertex(V3(i * 0.01, j * 0.01, 0))
			local h = los(j, 31)
			local h2 = 0.5 + 0.5 * sin(u * (16 + 26 * los(j, 32)) + los(j, 33) * TAU)
			local wl = 0.5 * h + 0.5 * h2
			local suchy = 0.05 + 0.72 * abs(w) ^ 4 + 0.62 * gladko(0.45, 1, u) + 0.15 * gladko(0.05, 0, u)
			local a = if j == 0 or j == M then 0 else gladko(suchy - 0.24, suchy + 0.06, wl)
			-- mokry rdzeń, jaśniejsze pasma włosia i rozwodniony brzuch
			local c = czarny:Lerp(sredni, if h > 0.62 then 0.85 * h2 else 0.15 * h2)
			c = c:Lerp(szary, (if h > 0.86 then 0.55 * h2 else 0) + 0.62 * gladko(-0.15, -0.95, w) * (0.55 + 0.45 * h2))
			k[i][j] = em:AddColor(c, a)
		end
	end
	for i = N - 1, 0, -1 do -- od ogona do karku: na skrzyżowaniu pętli bliższa głowy część jest na wierzchu
		for j = 0, M - 1 do
			local a, b, c, d = v[i][j], v[i + 1][j], v[i][j + 1], v[i + 1][j + 1]
			local ka, kb, kc, kd = k[i][j], k[i + 1][j], k[i][j + 1], k[i + 1][j + 1]
			em:SetFaceColors(em:AddTriangle(a, c, b), { ka, kc, kb })
			em:SetFaceColors(em:AddTriangle(b, c, d), { kb, kc, kd })
		end
	end
	s.em, s.v = L.zywa(em), v
	s.m = L.czesc(s.em, Enum.Material.Neon, 0.02, true)
	s.m.Name, s.m.DoubleSided, s.m.Parent = "Cielsko", true, dom

	-- 2. złote łuski na grzbiecie: rzędy łuków, co drugi przesunięty
	local el = AssetService:CreateEditableMesh()
	L.naroza(el, 100)
	s.lv = {}
	local zl, zj = S.E(S.ZLOTO), S.E(Color3.fromRGB(255, 224, 130))
	local RZ, PK = 40, 6
	for r = 0, RZ - 1 do
		local u0 = 0.035 + 0.72 * r / RZ
		for _, vc in if r % 2 == 0 then { 0.12, 0.60 } else { 0.36, 0.84 } do
			local pop, pok
			for q = 0, PK do
				local f = q / PK * pi
				local u, w = u0 + 0.021 * sin(f), vc + 0.24 * cos(f)
				local n = { el:AddVertex(V3(q * 0.01, r * 0.01, 0)), el:AddVertex(V3(q * 0.01, r * 0.01, 0.01)) }
				local gr = 0.0011 + 0.0011 * sin(f)
				table.insert(s.lv, { n[1], u - gr, min(w, 0.97) })
				table.insert(s.lv, { n[2], u + gr, min(w, 0.97) })
				local a = (0.55 + 0.45 * sin(f)) * (0.55 + 0.45 * los(r * 3 + vc * 10, 7)) * (1 - gladko(0.80, 1, w)) * gladko(-0.15, 0.10, w) * (1 - gladko(0.50, 0.76, u))
				local kk = el:AddColor(if los(r, 9) > 0.6 then zj else zl, a)
				if pop then
					el:SetFaceColors(el:AddTriangle(pop[1], n[1], pop[2]), { pok, kk, pok })
					el:SetFaceColors(el:AddTriangle(pop[2], n[1], n[2]), { pok, kk, kk })
				end
				pop, pok = n, kk
			end
		end
	end
	s.el = L.zywa(el)
	s.lm = L.czesc(s.el, Enum.Material.Neon, 1, true)
	s.lm.Name, s.lm.DoubleSided, s.lm.CFrame, s.lm.Parent = "Luski", true, CFrame.new(PRZ), dom
	return s
end

-- tor(d) → punkt w odległości d za karkiem (0–1 długości), szer(u) → pół szerokości, kam → położenie kamery
function C:licz(tor, szer, kam)
	local P, B, K, W = self.P, self.B, self.K, self.W
	for i = 0, N do P[i], W[i] = tor(i / N), szer(i / N) end
	local pop
	for i = 0, N do
		local st = P[max(0, i - 1)] - P[min(N, i + 1)] -- ku głowie
		local ku = (kam - P[i]).Unit
		local b = ku:Cross(st)
		b = if b.Magnitude > 1e-4 then b.Unit else (pop or Vector3.yAxis)
		pop = b
		B[i], K[i] = b, ku
	end
end
-- punkt na ciele; wys odsuwa od powierzchni ku kamerze, v spoza ±1 wychodzi poza brzeg
function C:punkt(u, v, wys)
	local x = math.clamp(u, 0, 1) * N
	local i = min(N - 1, x // 1)
	local f = x - i
	local P, B, K, W = self.P, self.B, self.K, self.W
	local w = mix(W[i], W[i + 1], f)
	return P[i]:Lerp(P[i + 1], f) + B[i]:Lerp(B[i + 1], f) * (v * w) + K[i] * (0.32 * w * max(0, 1 - v * v) + (wys or 0))
end
function C:rysuj(krycie, luski)
	local jest = krycie > 0.01
	if jest ~= self.wl then
		self.wl = jest
		if not jest then self.m.Transparency = 1 end
	end
	if jest then
		self.m.Transparency = 1 - 0.98 * krycie
		local em, P, B, K, W = self.em, self.P, self.B, self.K, self.W
		for i = 0, N do
			local p, b, ku, w, vv = P[i], B[i], K[i], W[i], self.v[i]
			for j = 0, M do
				local q = 2 * j / M - 1
				em:SetPosition(vv[j], L.P(p + b * (q * w) + ku * (0.32 * w * (1 - q * q))))
			end
		end
	end
	local jl = jest and luski > 0.01
	if jl then
		self.lm.Transparency = 1 - 0.98 * luski
		for _, d in self.lv do self.el:SetPosition(d[1], L.P(self:punkt(d[2], d[3], 0.05)) - PRZ) end
	elseif self.lw then
		self.lm.Transparency = 1
	end
	self.lw = jl
end
return C
