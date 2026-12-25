--!native
--!optimize 2
-- KLOCKI: budowle z zabawkowych klocków. Cały zestaw (setki klocków) to jedna siatka, więc na mapie stoi jako jedna część.
-- Siatka klocków: x i z w wypustkach (P studów), y w płytkach (W studów); zwykły klocek ma 3 płytki wysokości.
--   local z = Klocki.zestaw({ cien = { 0.8, 1, 6 } })
--   z:klocek(barwa, x, y, z, a, h, b, gladki)     -- róg i rozmiar; wypustki same znikają pod tym, co na nich stoi
--   z:bryla(f, x0, x1, y0, y1, z0, z1, opcje)      -- rzeźba: f(x, y, z środka pola) → barwa albo nil; sama dzieli się na klocki
--   Klocki.wzor(k, "nazwa", function(z) … end)     -- wzór dla Bryly.klocki, potem k.daj("nazwa", cf)
--   Klocki.plyta(k, "nazwa", x0, x1, z0, z1, f, cien) -- wielka płyta z wypustkami; ich wierzchy leżą na y = 0, po nich się chodzi
-- Barwa: Color3 (siedzi w wierzchołkach) albo nazwa warstwy (osobna część, którą k.daj może przebarwić); "listwy:0.9" to ta sama warstwa, tylko ciemniej.
local V3, KOL = Vector3.new, Color3.new
local sin, cos, pi, floor, max, min, abs, sqrt = math.sin, math.cos, math.pi, math.floor, math.max, math.min, math.abs, math.sqrt
local TAU = 2 * pi
local K = {
	P = 2, W = 0.8, -- rozstaw wypustek i wysokość płytki
	R = 0.62, WYS = 0.36, -- wypustka: promień i wysokość
	SCIECIE = 0.075, SZPARA = 0.52, -- ścięcie krawędzi i jasność rowka między klockami
	LIMIT = 17000, -- trójkątów na jedną siatkę (Roblox: 20 tys.)
}
local BIEL = KOL(1, 1, 1)

local kola = {}
local function kolo(n)
	if not kola[n] then
		local o = {}
		for i = 1, n do o[i] = V3(cos((i - 0.5) / n * TAU), 0, sin((i - 0.5) / n * TAU)) end
		kola[n] = o
	end
	return kola[n]
end
local function los(x, y, z) -- 0–1, stałe dla miejsca
	local q = sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453
	return q - floor(q)
end
K.los = los
local function razy(c, j) return KOL(min(1, c.R * j), min(1, c.G * j), min(1, c.B * j)) end
K.razy = razy

---------------------------------------------------------------- dopisywanie do powierzchni z Bryly (pola p, n, j, t; kol: barwy wierzchołków)
local function wierz(s, p, n, c)
	local i = #s.p + 1
	s.p[i], s.n[i], s.j[i], s.kol[i] = p, n, 1, c
	return i
end
local function troj(s, a, b, c) -- strona zewnętrzna wynika z normalnych
	local P, N = s.p, s.n
	local x = (P[b] - P[a]):Cross(P[c] - P[a])
	if x:Dot(x) < 1e-14 then return end
	s.t[#s.t + 1] = if x:Dot(N[a] + N[b] + N[c]) < 0 then { a, c, b } else { a, b, c }
end
local function czworo(s, a, b, c, d)
	troj(s, a, b, d)
	troj(s, a, d, c)
end
-- wypustka na płaszczyźnie: o środek podstawy, u i v osie tarczy, g kierunek w górę
local function wypustka(s, o, u, g, v, r, h, n, c, dol, wierzch)
	local k, od = kolo(n), #s.p
	local cd, cg, ct = razy(c, dol), razy(c, 0.94), razy(c, wierzch or 1.03)
	for i = 1, n do
		local q = u * k[i].X + v * k[i].Z
		wierz(s, o + q * r, q, cd)
		wierz(s, o + q * r + g * h, q, cg)
		wierz(s, o + q * r + g * h, g, ct)
	end
	for i = 1, n do
		local a, b = od + 3 * i - 2, od + 3 * (i % n) + 1
		troj(s, a, b, b + 1)
		troj(s, a, b + 1, a + 1)
		if i > 1 and i < n then troj(s, od + 3, a + 2, b + 2) end
	end
end

---------------------------------------------------------------- zestaw
local Z = {}
Z.__index = Z
-- opcje: w (wysokość płytki), skala (Vector3), boki (ile boków ma wypustka), cien = { jasność na dole, u góry, na jakiej wysokości }, rozrzut (różnice barwy klocków), dno (true: rysuj też spód)
function K.zestaw(o)
	o = o or {}
	return setmetatable({ lista = {}, pelne = {}, kryte = {}, w = o.w or K.W, skala = o.skala or V3(1, 1, 1), boki = o.boki or 10, cien = o.cien or { 0.82, 1, 5 }, rozrzut = o.rozrzut or 0.045, dno = o.dno }, Z)
end
local function nr(x, y, z) return (x + 512) * 1048576 + (z + 512) * 1024 + y + 128 end
function Z:klocek(kol, x, y, z, a, h, b, gladki)
	table.insert(self.lista, { "k", kol, x, y, z, a, h, b, gladki })
	if (x % 1) + (y % 1) + (z % 1) + (a % 1) + (h % 1) + (b % 1) == 0 then
		for i = x, x + a - 1 do for q = z, z + b - 1 do for j = y, y + h - 1 do self.pelne[nr(i, j, q)] = true end end end
	end
	return self
end
-- skos: jak klocek, ale wierzch schodzi do jednego rzędu wypustek po stronie przeciwnej do `ku` ("x", "-x", "z", "-z")
function Z:skos(kol, x, y, z, a, h, b, ku)
	table.insert(self.lista, { "s", kol, x, y, z, a, h, b, ku })
	return self:_kryj(x, y, z, a, b)
end
function Z:_kryj(x, y, z, a, b)
	for i = floor(x), floor(x + a - 0.01) do for q = floor(z), floor(z + b - 0.01) do self.kryte[nr(i, y, q)] = true end end
	return self
end
-- okrągły klocek 1 × 1 (x, z: róg pola); r w studach, góra może być węższa
function Z:walec(kol, x, y, z, h, r, gladki, rg)
	table.insert(self.lista, { "w", kol, x, y, z, h, r or 0.92, gladki, rg })
	return self:_kryj(x, y, z, 1, 1)
end
-- okrągła płytka w dowolnym miejscu i kierunku (studa, nie pola): oczy, kwiaty, łapki, guziki
function Z:tarcza(kol, p, g, r, h, n)
	table.insert(self.lista, { "t", kol, p, g.Unit, r, h or 0.25, n or self.boki })
	return self
end
-- zwykły pręt albo listwa bez ścięć (studa): środek i rozmiar
function Z:pret(kol, p, roz, cf)
	table.insert(self.lista, { "p", kol, p, roz, cf })
	return self
end
-- koci odcisk z okrągłych płytek; `gora`: kierunek palców
function Z:lapa(kol, p, g, gora, r, h)
	g, gora = g.Unit, gora.Unit
	local b = gora:Cross(g)
	self:tarcza(kol, p - gora * 0.30 * r, g, 0.62 * r, h, 14)
	for _, q in { { -0.80, 0.18, 0.25 }, { -0.31, 0.66, 0.28 }, { 0.31, 0.66, 0.28 }, { 0.80, 0.18, 0.25 } } do self:tarcza(kol, p + b * q[1] * r + gora * q[2] * r, g, q[3] * r, h, 10) end
	return self
end
-- rzeźba z pól; opcje: maks (najdłuższy klocek), szer (najszerszy), gladki (true albo f(barwa) → bool), plytki (true: bez sklejania w pełne klocki)
function Z:bryla(f, x0, x1, y0, y1, z0, z1, o)
	o = o or {}
	local maks, szer = o.maks or 4, o.szer or 2
	local pole = {}
	for i = x0, x1 - 1 do
		for q = z0, z1 - 1 do
			for j = y0, y1 - 1 do
				local c = f(i + 0.5, j + 0.5, q + 0.5)
				if c then
					local n = nr(i, j, q)
					pole[n], self.pelne[n] = c, true
				end
			end
		end
	end
	local DX, DZ, DY = nr(1, 0, 0) - nr(0, 0, 0), nr(0, 0, 1) - nr(0, 0, 0), 1
	local function widac(n) return not (pole[n + DX] and pole[n - DX] and pole[n + DZ] and pole[n - DZ] and pole[n + DY] and pole[n - DY]) end
	local function sklej(y, h, war) -- war: pola tej warstwy do ułożenia
		local wzdluzX = (floor((y - y0) / 3) + y) % 2 == 0
		if o.wzdluz then wzdluzX = o.wzdluz == "x" end
		local a0, a1, b0, b1 = x0, x1, z0, z1
		if not wzdluzX then a0, a1, b0, b1 = z0, z1, x0, x1 end
		local function n(a, b) return if wzdluzX then nr(a, y, b) else nr(b, y, a) end
		for b = b0, b1 - 1 do
			for a = a0, a1 - 1 do
				local c = war[n(a, b)]
				if c then
					local dl = 1
					-- pierwszy klocek w co drugim rzędzie jest krótszy, żeby spoiny się mijały
					local cel = if a == a0 and (floor((y - y0) / 3) + b) % 2 == 1 then max(1, floor(maks / 2)) else maks
					while dl < cel and a + dl < a1 and war[n(a + dl, b)] == c do dl += 1 end
					local sz = 1
					while sz < szer and b + sz < b1 do
						local ok = true
						for i = 0, dl - 1 do if war[n(a + i, b + sz)] ~= c then ok = false end end
						if not ok then break end
						sz += 1
					end
					for i = 0, dl - 1 do for q = 0, sz - 1 do war[n(a + i, b + q)] = nil end end
					local gl = if type(o.gladki) == "function" then o.gladki(c) else o.gladki
					if wzdluzX then self:klocek(c, a, y, b, dl, h, sz, gl) else self:klocek(c, b, y, a, sz, h, dl, gl) end
				end
			end
		end
	end
	for y = y0, y1 - 1, 3 do
		local cale, plyty = {}, { {}, {}, {} }
		for i = x0, x1 - 1 do
			for q = z0, z1 - 1 do
				local n = nr(i, y, q)
				local c = pole[n]
				if c and not o.plytki and y + 3 <= y1 and pole[n + 1] == c and pole[n + 2] == c then
					if widac(n) or widac(n + 1) or widac(n + 2) then cale[n] = c end
				else
					for j = 0, min(2, y1 - 1 - y) do if pole[n + j] and widac(n + j) then plyty[j + 1][n + j] = pole[n + j] end end
				end
			end
		end
		sklej(y, 3, cale)
		for j = 0, 2 do sklej(y + j, 1, plyty[j + 1]) end
	end
	return self
end

---------------------------------------------------------------- rysowanie zestawu
local X, Y, ZZ = Vector3.xAxis, Vector3.yAxis, Vector3.zAxis
local ZNAKI = { { -1, -1, -1 }, { 1, -1, -1 }, { -1, 1, -1 }, { 1, 1, -1 }, { -1, -1, 1 }, { 1, -1, 1 }, { -1, 1, 1 }, { 1, 1, 1 } }
-- klocek o ściętych krawędziach; zakryte: { [+X], [−X], [+Y], [−Y], [+Z], [−Z] }. Ścianka zakryta sąsiadem znika, a jej ścięcia ciemnieją i robią rowek.
local function klocek(s, a, b, zakryte, c, jas, skos)
	local e = min(K.SCIECIE, (b.X - a.X) * 0.3, (b.Y - a.Y) * 0.3, (b.Z - a.Z) * 0.3)
	local vx, vy, vz = {}, {}, {}
	local function widac(o, zn) return not zakryte[2 * o - (if zn > 0 then 1 else 0)] end
	local os, ku, cofa, nS -- skos: oś, strona, o ile cofa się górna krawędź, normalna pochyłej ściany
	if skos then
		os, ku = if string.find(skos, "x") then "X" else "Z", if string.sub(skos, 1, 1) == "-" then -1 else 1
		cofa = (b[os] - a[os]) - K.P * 0.98
		local h = b.Y - a.Y
		nS = (if os == "X" then V3(ku * h, cofa, 0) else V3(0, cofa, ku * h)).Unit
	end
	for i, q in ZNAKI do
		local r = V3(if q[1] > 0 then b.X else a.X, if q[2] > 0 then b.Y else a.Y, if q[3] > 0 then b.Z else a.Z)
		local w = V3(q[1], q[2], q[3]) * e
		local sx, sz = os == "X" and q[1] == ku, os == "Z" and q[3] == ku
		if q[2] > 0 and (sx or sz) then r -= V3(if sx then ku * cofa else 0, 0, if sz then ku * cofa else 0) end
		local bx, by, bz = widac(1, q[1]), widac(2, q[2]), widac(3, q[3])
		local j = jas(r.Y)
		local pelna, rowek = razy(c, j), razy(c, j * K.SZPARA)
		local gora = if by and q[2] > 0 then razy(c, min(1.02, j * 1.02)) else pelna
		if bx or by or bz then
			vx[i] = wierz(s, r - V3(0, w.Y, w.Z), if sx then nS else X * q[1], if bx then pelna else rowek)
			vy[i] = wierz(s, r - V3(w.X, 0, w.Z), Y * q[2], if by then gora else rowek)
			vz[i] = wierz(s, r - V3(w.X, w.Y, 0), if sz then nS else ZZ * q[3], if bz then pelna else rowek)
			troj(s, vx[i], vy[i], vz[i])
		end
	end
	-- numery narożników: 1 + (x>0) + 2(y>0) + 4(z>0)
	for zn = 0, 1 do
		if widac(1, zn * 2 - 1) then czworo(s, vx[1 + zn], vx[3 + zn], vx[5 + zn], vx[7 + zn]) end
		if widac(2, zn * 2 - 1) then czworo(s, vy[1 + 2 * zn], vy[2 + 2 * zn], vy[5 + 2 * zn], vy[6 + 2 * zn]) end
		if widac(3, zn * 2 - 1) then czworo(s, vz[1 + 4 * zn], vz[2 + 4 * zn], vz[3 + 4 * zn], vz[4 + 4 * zn]) end
		for zm = 0, 1 do
			local z1, z2 = zn * 2 - 1, zm * 2 - 1
			if widac(1, z1) or widac(2, z2) then
				local i = 1 + zn + 2 * zm
				czworo(s, vx[i], vx[i + 4], vy[i], vy[i + 4])
			end
			if widac(1, z1) or widac(3, z2) then
				local i = 1 + zn + 4 * zm
				czworo(s, vx[i], vx[i + 2], vz[i], vz[i + 2])
			end
			if widac(2, z1) or widac(3, z2) then
				local i = 1 + 2 * zn + 4 * zm
				czworo(s, vy[i], vy[i + 1], vz[i], vz[i + 1])
			end
		end
	end
end
-- daj(nazwa warstwy albo nil) → powierzchnia, na której jest jeszcze miejsce
function Z:rysuj(daj)
	local P, W, sk = K.P, self.w, self.skala
	local pelne, kryte = self.pelne, self.kryte
	local d0, d1, dw = self.cien[1], self.cien[2], self.cien[3]
	local function jas(y) return d0 + (d1 - d0) * math.clamp(y / dw, 0, 1) end
	local function M(x, y, z) return V3(x * P, y * W, z * P) * sk end
	for ile, q in self.lista do
		local s, c
		if typeof(q[2]) == "string" then
			local n = string.split(q[2], ":")
			s, c = daj(n[1]), if n[2] then razy(BIEL, tonumber(n[2]) :: number) else BIEL
		else
			s, c = daj(nil), q[2]
		end
		if ile % 400 == 0 then task.wait() end
		if q[1] == "k" or q[1] == "s" then
			local x, y, z, a, h, b = q[3], q[4], q[5], q[6], q[7], q[8]
			local calk = (x % 1) + (y % 1) + (z % 1) + (a % 1) + (h % 1) + (b % 1) == 0
			c = razy(c, 1 + self.rozrzut * (los(x, y, z) - 0.6))
			local zakryte = { false, false, false, y <= 0 and not self.dno, false, false }
			if calk then
				local function sciana(i0, i1, j0, j1, k0, k1)
					for i = i0, i1 do for k = k0, k1 do for j = j0, j1 do if not pelne[nr(i, j, k)] then return false end end end end
					return true
				end
				zakryte[4] = zakryte[4] or sciana(x, x + a - 1, y - 1, y - 1, z, z + b - 1)
				if q[1] == "k" then
					zakryte[1], zakryte[2] = sciana(x + a, x + a, y, y + h - 1, z, z + b - 1), sciana(x - 1, x - 1, y, y + h - 1, z, z + b - 1)
					zakryte[5], zakryte[6] = sciana(x, x + a - 1, y, y + h - 1, z + b, z + b), sciana(x, x + a - 1, y, y + h - 1, z - 1, z - 1)
					zakryte[3] = sciana(x, x + a - 1, y + h, y + h, z, z + b - 1)
				end
			end
			klocek(s, M(x, y, z), M(x + a, y + h, z + b), zakryte, c, jas, if q[1] == "s" then q[9] else nil)
			if q[1] == "k" and not q[9] and not zakryte[3] then
				local g = (y + h) * W * sk.Y
				local jg = jas(g)
				for i = 0, a - 1 do
					for k = 0, b - 1 do
						local n = nr(floor(x + i), y + h, floor(z + k))
						if not (pelne[n] or kryte[n]) then wypustka(s, M(x + i + 0.5, y + h, z + k + 0.5), X, Y, ZZ, K.R, K.WYS, self.boki, razy(c, jg), 0.72) end
					end
				end
			end
		elseif q[1] == "w" then
			local x, y, z, h, r = q[3], q[4], q[5], q[6], q[7]
			local o, n = M(x + 0.5, y, z + 0.5), self.boki + 2
			local rg, hh = q[9] or r, h * W * sk.Y
			local kn = kolo(n)
			c = razy(c, 1 + self.rozrzut * (los(x, y, z) - 0.6))
			local rz = {}
			local poch = (r - rg) / hh -- pochylenie boku
			for j, w in { { r - 0.07, 0, 0.6 }, { r, 0.07, 1 }, { rg, hh - 0.07, 1 }, { rg - 0.07, hh, 0.98 } } do
				rz[j] = {}
				for i = 1, n do rz[j][i] = wierz(s, o + kn[i] * w[1] + Y * w[2], (kn[i] + Y * (if j == 4 then 0.8 elseif j == 1 then -0.8 else poch)).Unit, razy(c, jas(o.Y + w[2]) * w[3])) end
			end
			local g = {}
			for i = 1, n do g[i] = wierz(s, o + kn[i] * (rg - 0.07) + Y * hh, Y, razy(c, jas(o.Y + hh) * 1.02)) end
			for j = 1, 3 do for i = 1, n do czworo(s, rz[j][i], rz[j][i % n + 1], rz[j + 1][i], rz[j + 1][i % n + 1]) end end
			for i = 2, n - 1 do troj(s, g[1], g[i], g[i + 1]) end
			local nn = nr(floor(x), y + h, floor(z))
			if not q[8] and not (pelne[nn] or kryte[nn]) then wypustka(s, o + Y * hh, X, Y, ZZ, min(K.R, rg * 0.7), K.WYS, self.boki, razy(c, jas(o.Y + hh)), 0.72) end
		elseif q[1] == "t" then
			local g = q[4]
			local u = if abs(g.Y) > 0.9 then X else Y:Cross(g).Unit
			local j = jas(q[3].Y)
			wypustka(s, q[3], u, g, g:Cross(u), q[5], q[6], q[7], razy(c, j), 0.8, 1)
		else -- pręt
			local cf, r = (q[5] or CFrame.identity) + q[3], q[4] / 2
			local w = {}
			for _, os in { { X, Y, ZZ }, { Y, ZZ, X }, { ZZ, X, Y } } do
				for _, zn in { -1, 1 } do
					local n = os[1] * zn
					for i, m in { { -1, -1 }, { 1, -1 }, { -1, 1 }, { 1, 1 } } do
						local p = cf * ((n + os[2] * m[1] + os[3] * m[2]) * r)
						w[i] = wierz(s, p, cf.Rotation * n, razy(c, jas(p.Y)))
					end
					czworo(s, w[1], w[2], w[3], w[4])
				end
			end
		end
	end
end

---------------------------------------------------------------- łączenie z Bryly
local function warstwy(w, barwy) -- barwy: { [warstwa] = Color3 albo { Color3, materiał, przezroczystość } }; za duża siatka dzieli się na dwie
	local ile = {}
	return function(n)
		n = n or "klocki"
		local i, q = ile[n] or 0, barwy and barwy[n] or BIEL
		local kol, mat, prz = q, nil, nil
		if typeof(q) == "table" then kol, mat, prz = q[1], q[2], q[3] end
		local s = w(if i == 0 then n else n .. i, kol, mat, prz)
		if #s.t > K.LIMIT then
			i += 1
			s = w(n .. i, kol, mat, prz)
		end
		ile[n] = i
		s.kol = s.kol or {}
		return s
	end
end
function K.wzor(k, nazwa, f, opcje, barwy)
	local z = K.zestaw(opcje)
	f(z)
	k.wzor(nazwa, function(w) z:rysuj(warstwy(w, barwy)) end)
end
-- f(i, q) → barwa pola [i, i + 1) × [q, q + 1), rodzaj: nil wypustka, "g" gładka płytka, "p" sama płyta; bez barwy: dziura
-- cien(x, z) → jasność 0–1 w studach (cienie i zabrudzenia siedzą w barwach, nic się nie nakłada). Zwraca listę nazw wzorów do postawienia w CF().
function K.plyta(k, nazwa, x0, x1, z0, z1, f, cien, boki)
	boki = boki or 10
	local P, H = K.P, K.WYS
	local nazwy = {}
	local bok = floor(sqrt(K.LIMIT / (boki * 3 + 1)))
	local nx, nz = math.ceil((x1 - x0) / bok), math.ceil((z1 - z0) / bok)
	local kafle = K.zestaw({ w = H, cien = { 1, 1, 1 }, rozrzut = 0.05 })
	kafle:bryla(function(x, _, z)
		local c, r = f(floor(x), floor(z))
		return if r == "g" then c else nil
	end, x0, x1, -1, 0, z0, z1, { gladki = true, maks = 2, szer = 2, plytki = true })
	for a = 0, nx - 1 do
		for b = 0, nz - 1 do
			local n = nazwa .. "_" .. a .. "_" .. b
			local i0, i1 = x0 + floor((x1 - x0) * a / nx), x0 + floor((x1 - x0) * (a + 1) / nx)
			local q0, q1 = z0 + floor((z1 - z0) * b / nz), z0 + floor((z1 - z0) * (b + 1) / nz)
			local puste = true
			for i = i0, i1 - 1 do for q = q0, q1 - 1 do
				local c, r = f(i, q)
				if c and r ~= "g" then puste = false end
			end end
			if puste then continue end
			table.insert(nazwy, n)
			k.wzor(n, function(w)
				local s = w("klocki", BIEL)
				s.kol = s.kol or {}
				for i = i0, i1 - 1 do
					for q = q0, q1 - 1 do
						local c, r = f(i, q)
						if c and r ~= "g" then
							local x, z = i * P, q * P
							local id = {}
							for m, o in { { 0, 0 }, { P, 0 }, { 0, P }, { P, P } } do id[m] = wierz(s, V3(x + o[1], -H, z + o[2]), Y, razy(c, 0.90 * cien(x + o[1], z + o[2]))) end
							czworo(s, id[1], id[2], id[3], id[4])
							if r ~= "p" then wypustka(s, V3(x + P / 2, -H, z + P / 2), X, Y, ZZ, K.R, H, boki, razy(c, cien(x + P / 2, z + P / 2)), 0.70, 1.02) end
						end
					end
				end
			end)
			task.wait()
		end
	end
	-- gładkie płytki: osobna siatka, też z cieniem
	for _, q in kafle.lista do q[2] = razy(q[2], cien((q[3] + q[6] / 2) * P, (q[5] + q[8] / 2) * P)) end
	if #kafle.lista > 0 then
		k.wzor(nazwa .. "_g", function(w) kafle:rysuj(warstwy(w)) end)
		table.insert(nazwy, nazwa .. "_g")
	end
	return nazwy
end
return K
