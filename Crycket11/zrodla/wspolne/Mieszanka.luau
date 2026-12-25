--!native
--!optimize 2
-- MIESZANKA: klocki z pikselową skórą. Bryły jak z zestawu klocków (różne długości, mijające się spoiny, wypustki), a każda ścianka ma obrazek z pikseli.
-- Jedna siatka na wszystko: pole klocka P = 2 study = 8 pikseli, płytka W = 0.75 studa = 3 piksele, pełny klocek 9 pikseli, wypustka 6 × 6 × 2 piksele.
-- Obrazki leżą w jednym atlasie: rysuje go narzedzia/mieszanka_atlas.py, miejsca i spis skór zapisuje w wspolne/MieszankaAtlas.luau.
--   local b = Mieszanka.budowa(wzory)              -- wzory: słownik, który dostaje też Bryly.klocki, więc k.daj stawia kopie
--   b("murek", function(z) z:klocek(barwa, x, y, z, a, h, b, gladki) end, { cien = { 0.8, 1, 5 } })
-- BARWA KLOCKA wybiera skórę: Color3 ze spisu (Mieszanka.B: cegła, drewno, liście, kamień, tkanina, futro…) ma własną rampę i materiał,
--   każda inna barwa dostaje neutralną, prawie białą skórę mnożoną przez barwę wierzchołka.
-- KLOCKI (x, z w polach, y w płytkach):
--   z:klocek(barwa, x, y, z, a, h, b, gladki)      -- róg i rozmiar; wypustki same znikają pod tym, co na nich stoi
--   z:bryla(f, x0, x1, y0, y1, z0, z1, opcje)      -- rzeźba: f(środek pola) → barwa albo nil; sama dzieli się na klocki
--   z:walec(barwa, x, y, z, h, r, gladki)          -- okrągły klocek 1 × 1 (ośmiokąt)
--   z:pret(barwa, środek, rozmiar, obrót)          -- listwa w dowolnym miejscu (studa)
--   z:mozaika(wiersze, barwy, cf, opcje)           -- obrazek z małych klocków 0.5 studa z wypustkami ku patrzącemu: litery, buzia, łapki
--   z:gladz(barwa, x0, x1, z0, z1, y)              -- gładki prostokąt na ziemi w jednej barwie (studa): linie boiska
-- Długie pętle we własnych wzorach wołają Mieszanka.oddech(): oddaje klatkę, gdy budowa zajęła już 8 ms.
-- OBRAZKI (studa): z:sciana, z:szesc, z:kostki, z:obraz, z:krzyz, z:wytlocz, z:obszar jak w Piksele.luau
-- z.w = "nazwa": dalsze bryły idą do osobnej warstwy bez tekstury (opcje.barwy[nazwa] = { barwa, materiał }), np. neon.
-- opcje budowy: cien = { przy ziemi, wyżej, wysokość } idzie stopniami co płytkę; wyp = "rys" (wypustki tylko narysowane, zero trójkątów) albo nil (prawdziwe);
--   rozrzut = różnice jasności klocków, dno = true rysuje też spody, skala = Vector3
local Wspolne = game:GetService("ReplicatedStorage"):WaitForChild("Pojedynek"):WaitForChild("Wspolne")
local L = require(Wspolne:WaitForChild("Klocki")) -- kolejka siatek wspólna dla całej gry
local A = require(script.Parent:WaitForChild("MieszankaAtlas"))
local V3, V2, CF, KOL = Vector3.new, Vector2.new, CFrame.new, Color3.new
local floor, ceil, min, max, abs, sin = math.floor, math.ceil, math.min, math.max, math.abs, math.sin
local GLAD, TYNK = Enum.Material.SmoothPlastic, Enum.Material.Plaster -- z obrazkiem tynk: na gładkim plastiku słońce robi białą plamę
local K = {
	OBRAZ = "rbxassetid://85606399906873", -- C11AMix (rysuje go narzedzia/mieszanka_atlas.py), wgrane 25.12.2026
	T = 4, G = 4, -- bok pola obrazków w studach, pikseli na stud
	P = 2, W = 0.75, -- pole klocka i wysokość płytki
	WA = 0.75, WE = 0.25, WH = 0.5, -- wypustka: pół boku, ścięty róg, wysokość
	LIMIT = 17000, -- trójkątów na jedną siatkę (Roblox: 20 tys.)
}
local T, G, BOK, O = K.T, K.G, A.BOK, A.o
local BIEL = KOL(1, 1, 1)
local function los(x, y, z) -- 0–1, stałe dla miejsca
	local q = sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453
	return q - floor(q)
end
K.los = los
local klatka, zegar = 0, os.clock() -- wspólne dla budowania wzorów i czterech robotników, żeby razem nie brali więcej niż 8 ms na klatkę
local function oddech()
	while os.clock() - zegar > 0.008 do
		local k = klatka
		task.wait()
		if klatka == k then klatka, zegar = k + 1, os.clock() end -- pierwszy wątek w tej klatce zaczyna liczyć od nowa
	end
end
K.oddech = oddech

---------------------------------------------------------------- zestaw: powierzchnie z obrazkami
local Z = {}
Z.__index = Z
local function nowy(o)
	return setmetatable({ war = {}, w = "", cien = o.cien or { 0.8, 1, 5 }, spod = o.spod or 0.72, zGory = o.zGory, wyp = o.wyp, rozrzut = o.rozrzut or 0.07, dno = o.dno, skala = o.skala or V3(1, 1, 1), lista = {}, pelne = {}, kryte = {} }, Z)
end
local function warstwa(z)
	local s = z.war[z.w]
	if not s then
		s = { p = {}, n = {}, u = {}, k = {}, t = {} }
		z.war[z.w] = s
	end
	return s
end
local function jasnosc(z, y) -- cień od ziemi ku górze
	local c = z.cien
	return c[1] + (c[2] - c[1]) * math.clamp(y / c[3], 0, 1)
end
-- czworokąt a, b, c, d dookoła; `ku`: w którą stronę patrzy, `n`: normalna do światła; uv w pikselach atlasu
-- j: jasność (wtedy dochodzi cień od ziemi) albo gotowa barwa wierzchołków
local function czworo(z, a, b, c, d, ku, n, ua, ub, uc, ud, j)
	local s = warstwa(z)
	if z.zGory then n = Vector3.yAxis end
	local P, N, U, C = s.p, s.n, s.u, s.k
	local i = #P
	P[i + 1], P[i + 2], P[i + 3], P[i + 4] = a, b, c, d
	N[i + 1], N[i + 2], N[i + 3], N[i + 4] = n, n, n, n
	U[i + 1], U[i + 2], U[i + 3], U[i + 4] = ua / BOK, ub / BOK, uc / BOK, ud / BOK
	if typeof(j) == "Color3" then
		C[i + 1], C[i + 2], C[i + 3], C[i + 4] = j, j, j, j
	else
		for q = 1, 4 do
			local x = (j or 1) * jasnosc(z, P[i + q].Y)
			C[i + q] = KOL(x, x, x)
		end
	end
	if (b - a):Cross(c - a):Dot(ku) > 0 then
		table.insert(s.t, { i + 1, i + 2, i + 3 })
		table.insert(s.t, { i + 1, i + 3, i + 4 })
	else
		table.insert(s.t, { i + 1, i + 3, i + 2 })
		table.insert(s.t, { i + 1, i + 4, i + 3 })
	end
end
local function wybierz(tex, a, b, c) -- odmiana dla pola
	if type(tex) == "string" then return tex end
	return tex[1 + floor(los(a, b, c) * #tex)]
end
-- prostokąt na ścianie prostopadłej do osi: u, v to dwie pozostałe współrzędne; dzieli się na pola co 4 study
local OSIE = {
	x = function(s, u, v) return V3(s, v, u) end,
	y = function(s, u, v) return V3(u, s, v) end,
	z = function(s, u, v) return V3(u, v, s) end,
}
local KU = { x = V3(1, 0, 0), y = V3(0, 1, 0), z = V3(0, 0, 1) }
function Z:sciana(os, znak, s, u0, u1, v0, v1, tex, du, dv, j)
	du, dv = du or 0, dv or 0
	local pt, ku = OSIE[os], KU[os] * znak
	local wDol = os ~= "y" -- na ścianach góra obrazka to większe y
	for a = floor((u0 - du) / T), ceil((u1 - du) / T) - 1 do
		local p0, p1 = max(u0, a * T + du), min(u1, (a + 1) * T + du)
		if p1 - p0 > 1e-4 then
			for b = floor((v0 - dv) / T), ceil((v1 - dv) / T) - 1 do
				local q0, q1 = max(v0, b * T + dv), min(v1, (b + 1) * T + dv)
				if q1 - q0 > 1e-4 then
					local o = O[wybierz(tex, a, b, s)]
					local x0, x1 = o[1] + (p0 - a * T - du) * G, o[1] + (p1 - a * T - du) * G
					local y0, y1 = (q0 - b * T - dv) * G, (q1 - b * T - dv) * G
					if wDol then y0, y1 = 16 - y0, 16 - y1 end
					y0, y1 = o[2] + y0, o[2] + y1
					czworo(self, pt(s, p0, q0), pt(s, p1, q0), pt(s, p1, q1), pt(s, p0, q1), ku, ku, V2(x0, y0), V2(x1, y0), V2(x1, y1), V2(x0, y1), j)
				end
			end
		end
	end
end
local function strona(tex, n) -- odmiana na daną ścianę
	if type(tex) == "string" or tex[1] then return tex end
	if n == "gora" then return tex.gora or tex.bok end
	if n == "dol" then return tex.dol or tex.bok end
	return tex[n] or tex.bok
end
-- opcje: bez = "dol tyl" (tych ścian nie widać), u, v: przesunięcie siatki pól
function Z:szesc(tex, x0, x1, y0, y1, z0, z1, o)
	local bez, du, dv = o and o.bez or "dol", o and o.u or 0, o and o.v or 0
	local function f(n, ...)
		if not string.find(bez, n, 1, true) then self:sciana(...) end
	end
	f("gora", "y", 1, y1, x0, x1, z0, z1, strona(tex, "gora"), du, 0)
	f("dol", "y", -1, y0, x0, x1, z0, z1, strona(tex, "dol"), du, 0, self.spod)
	f("przod", "z", -1, z0, x0, x1, y0, y1, strona(tex, "przod"), du, dv)
	f("tyl", "z", 1, z1, x0, x1, y0, y1, strona(tex, "tyl"), du, dv)
	f("lewo", "x", -1, x0, z0, z1, y0, y1, strona(tex, "lewo"), 0, dv)
	f("prawo", "x", 1, x1, z0, z1, y0, y1, strona(tex, "prawo"), 0, dv)
	return self
end
-- z sześcianów o boku c (piłka): widoczne ściany, sklejone w prostokąty w granicach jednego pola
function Z:kostki(f, x0, x1, y0, y1, z0, z1, c)
	local nx, ny, nz = math.round((x1 - x0) / c), math.round((y1 - y0) / c), math.round((z1 - z0) / c)
	local pole = {}
	local function nr(i, q, w) return (i * (ny + 2) + q) * (nz + 2) + w end
	for i = 1, nx do for q = 1, ny do for w = 1, nz do pole[nr(i, q, w)] = f(x0 + (i - 0.5) * c, y0 + (q - 0.5) * c, z0 + (w - 0.5) * c) end end end
	local function osia(os, znak, nn, nu, nv, s0, u0, v0, klucz, nazwa)
		local di = if os == "x" then nr(znak, 0, 0) - nr(0, 0, 0) elseif os == "y" then znak * (nz + 2) else znak
		for n = 1, nn do
			oddech()
			local ma = {}
			for v = 1, nv do
				for u = 1, nu do
					local k = klucz(n, u, v)
					local t = pole[k]
					if t and not pole[k + di] then ma[u + v * 1000] = t end
				end
			end
			local s = s0 + (if znak > 0 then n else n - 1) * c
			for v = 1, nv do
				for u = 1, nu do
					local t = ma[u + v * 1000]
					if t then
						local pu, pv = floor((u0 + (u - 1) * c) / T + 1e-6), floor((v0 + (v - 1) * c) / T + 1e-6)
						local a, b = 1, 1
						while ma[u + a + v * 1000] == t and floor((u0 + (u + a - 1) * c) / T + 1e-6) == pu do a += 1 end
						while floor((v0 + (v + b - 1) * c) / T + 1e-6) == pv do
							local ok = true
							for e = 0, a - 1 do if ma[u + e + (v + b) * 1000] ~= t then ok = false break end end
							if not ok then break end
							b += 1
						end
						for e = 0, a - 1 do for g = 0, b - 1 do ma[u + e + (v + g) * 1000] = nil end end
						self:sciana(os, znak, s, u0 + (u - 1) * c, u0 + (u - 1 + a) * c, v0 + (v - 1) * c, v0 + (v - 1 + b) * c, strona(t, nazwa), 0, 0, if nazwa == "dol" then self.spod else nil)
					end
				end
			end
		end
	end
	osia("x", -1, nx, nz, ny, x0, z0, y0, function(n, u, v) return nr(n, v, u) end, "lewo")
	osia("x", 1, nx, nz, ny, x0, z0, y0, function(n, u, v) return nr(n, v, u) end, "prawo")
	osia("y", -1, ny, nx, nz, y0, x0, z0, function(n, u, v) return nr(u, n, v) end, "dol")
	osia("y", 1, ny, nx, nz, y0, x0, z0, function(n, u, v) return nr(u, n, v) end, "gora")
	osia("z", -1, nz, nx, ny, z0, x0, y0, function(n, u, v) return nr(u, v, n) end, "przod")
	osia("z", 1, nz, nx, ny, z0, x0, y0, function(n, u, v) return nr(u, v, n) end, "tyl")
	return self
end
-- opcje: dwa (widać z obu stron), n (normalna do światła), x0, x1 (tylko te kolumny obrazka, wtedy środek liczy się od nich), skala
function Z:obraz(n, cf, op)
	local o = O[n]
	local x0, x1 = op and op.x0 or 0, op and op.x1 or o[3]
	local sk = (op and op.skala or 1) / G
	local sr, h = (x0 + x1) / 2, o[4]
	local ku = -cf.ZVector
	local nn = op and op.n or ku
	for i = 1, #o.p, 4 do
		local a, b = max(o.p[i], x0), min(o.p[i] + o.p[i + 2], x1)
		if b > a then
			local g, d = o.p[i + 1], o.p[i + 1] + o.p[i + 3]
			-- patrząc na przód, +x obrazka idzie w −X
			local function p(x, y) return cf * V3((sr - x) * sk, (h - y) * sk, 0) end
			local u0, u1, w0, w1 = o[1] + a, o[1] + b, o[2] + g, o[2] + d
			for _, q in if op and op.dwa then { 1, -1 } else { 1 } do
				czworo(self, p(a, g), p(b, g), p(b, d), p(a, d), ku * q, if op and op.n then nn else nn * q, V2(u0, w0), V2(u1, w0), V2(u1, w1), V2(u0, w1))
			end
		end
	end
	return self
end
function Z:krzyz(n, x, y, z, kat, skala)
	oddech()
	for i = 0, 1 do self:obraz(n, CF(x, y, z) * CFrame.Angles(0, (kat or 0) + i * math.pi / 2, 0), { dwa = true, n = Vector3.yAxis, skala = skala }) end
	return self
end
function Z:wytlocz(n, cf, gr)
	local o = O[n]
	local W, H = o[3], o[4]
	local function p(x, y, z) return cf * V3((W / 2 - x) / G, (H - y) / G, z) end
	for i = 1, #o.p, 4 do
		local a, g = o.p[i], o.p[i + 1]
		local b, d = a + o.p[i + 2], g + o.p[i + 3]
		local u0, u1, w0, w1 = o[1] + a, o[1] + b, o[2] + g, o[2] + d
		for _, q in { -1, 1 } do
			local ku = cf.ZVector * q
			czworo(self, p(a, g, q * gr / 2), p(b, g, q * gr / 2), p(b, d, q * gr / 2), p(a, d, q * gr / 2), ku, ku, V2(u0, w0), V2(u1, w0), V2(u1, w1), V2(u0, w1))
		end
	end
	local e = gr / 2
	for i = 1, #o.b, 4 do -- boki biorą barwę piksela, przy którym stoją
		local x, y, d, s = o.b[i], o.b[i + 1], o.b[i + 2], o.b[i + 3]
		if s <= 2 then
			local yy = if s == 1 then y else y + 1
			local ku = cf.YVector * (if s == 1 then 1 else -1)
			local w = o[2] + y + 0.5
			czworo(self, p(x, yy, -e), p(x + d, yy, -e), p(x + d, yy, e), p(x, yy, e), ku, ku, V2(o[1] + x, w), V2(o[1] + x + d, w), V2(o[1] + x + d, w), V2(o[1] + x, w), if s == 2 then self.spod else nil)
		else
			local xx = if s == 3 then x else x + 1
			local ku = cf.XVector * (if s == 3 then 1 else -1)
			local w = o[1] + x + 0.5
			czworo(self, p(xx, y, -e), p(xx, y + d, -e), p(xx, y + d, e), p(xx, y, e), ku, ku, V2(w, o[2] + y), V2(w, o[2] + y + d), V2(w, o[2] + y + d), V2(w, o[2] + y))
		end
	end
	return self
end
function Z:obszar(n, cf, w, h, j)
	local o = O[n]
	w, h = w or o[3] / G, h or o[4] / G
	local ku = -cf.ZVector
	czworo(self, cf * V3(w / 2, h, 0), cf * V3(-w / 2, h, 0), cf * V3(-w / 2, 0, 0), cf * V3(w / 2, 0, 0), ku, ku,
		V2(o[1], o[2]), V2(o[1] + o[3], o[2]), V2(o[1] + o[3], o[2] + o[4]), V2(o[1], o[2] + o[4]), j)
	return self
end

---------------------------------------------------------------- klocki: skóra ścianek
local X, Y, ZZ = Vector3.xAxis, Vector3.yAxis, Vector3.zAxis
local NEUTR = 1 / 0.92 -- tyle ma środkowy ton skóry neutralnej
local function klucz(c) return math.round(c.R * 255) * 65536 + math.round(c.G * 255) * 256 + math.round(c.B * 255) end
local function razy(c, j) return KOL(min(1, c.R * j), min(1, c.G * j), min(1, c.B * j)) end
K.razy = razy
K.B = {} -- nazwa skóry → barwa klocka
for n, s in A.skory do K.B[s] = Color3.fromRGB(floor(n / 65536), floor(n / 256) % 256, n % 256) end
-- L pikseli wycięte ze skóry długiej na S: lewy koniec z lewej, prawy z prawej, środek się powtarza → { od, do, piksel skóry }
local pociete = {}
local function odcinki(L, S)
	local n = L * 64 + S
	local o = pociete[n]
	if not o then
		if L == S then
			o = { { 0, L, 0 } }
		elseif L < S then
			local a = if L % 8 == 0 and L > 8 then ceil(L / 16) * 8 else ceil(L / 2)
			o = if L < 2 then { { 0, L, 1 } } else { { 0, a, 0 }, { a, L, S - (L - a) } }
		else
			o = { { 0, S / 2, 0 } }
			local x = S / 2
			while L - x > S / 2 do
				local d = min(S / 2, L - x - S / 2)
				table.insert(o, { x, x + d, 8 })
				x += d
			end
			table.insert(o, { x, L, S - (L - x) })
		end
		pociete[n] = o
	end
	return o
end
-- prostokąt W × H studów: o lewy górny róg (patrząc na ściankę), r w prawo, d w dół
local function plaski(z, ob, ow, oh, o, r, d, W, H, ku, kol, zamien)
	local mw, mh = W / ow[#ow][2], H / oh[#oh][2]
	for _, q in oh do
		for _, e in ow do
			local a, b, c, g = r * (e[1] * mw), r * (e[2] * mw), d * (q[1] * mh), d * (q[2] * mh)
			local u0, u1 = e[3], e[3] + e[2] - e[1]
			local w0, w1 = q[3], q[3] + q[2] - q[1]
			local function uv(u, w) return if zamien then V2(ob[1] + w, ob[2] + u) else V2(ob[1] + u, ob[2] + w) end
			czworo(z, o + a + c, o + b + c, o + b + g, o + a + g, ku, ku, uv(u0, w0), uv(u1, w0), uv(u1, w1), uv(u0, w1), kol)
		end
	end
end
local function px(x) return max(1, math.round(x * G)) end
local function skorka(sk, n, r) -- pole skóry na n pól, r: "b" klocek, "p" płytka; gdy go nie ma, to samo o drugiej długości → pole, piksele
	local q = "s_" .. sk .. "_"
	if O[q .. n .. r] then return O[q .. n .. r], n * 8 end
	return O[q .. 6 - n .. r], (6 - n) * 8
end
local function bok(z, sk, o, r, d, W, H, ku, kol)
	local w, h = px(W), px(H)
	-- atlas trzyma tylko używane pola skór; brakujące zastępuje pole o innej długości, brak pól na klocek: płytki, brak płytek: brzegi klocka
	local kloc, plyt = skorka(sk, 2, "b"), skorka(sk, 2, "p")
	local skok = if kloc then 9 else 3
	while h > skok do -- wyżej niż jeden klocek: spoina co klocek
		local c = H * skok / h
		bok(z, sk, o, r, d, W, c, ku, kol)
		o, H, h = o + d * c, H - c, h - skok
	end
	local b = kloc and (h > 3 or not plyt)
	local ob, szer = skorka(sk, if w > 16 then 4 else 2, if b then "b" else "p")
	plaski(z, ob, odcinki(w, szer), odcinki(h, if b then 9 else 3), o, r, d, W, H, ku, kol)
end
local function wierzch(z, rodz, o, r, d, W, H, ku, kol)
	local w, h = px(W), px(H)
	local zam = h > w
	if zam then w, h, W, H, r, d = h, w, H, W, d, r end
	while h > 16 do
		local c = H * 16 / h
		wierzch(z, rodz, o, r, d, W, c, ku, kol)
		o, H, h = o + d * c, H - c, h - 16
	end
	local sw, sh = if w > 16 then 4 elseif w > 8 then 2 else 1, if h > 8 then 2 else 1
	plaski(z, O[rodz .. sw .. "x" .. sh], odcinki(w, sw * 8), odcinki(h, sh * 8), o, r, d, W, H, ku, kol)
end
-- jeden klocek od a do b; zakryte: { +X, −X, +Y, −Y, +Z, −Z }; rodz: jaki wierzch (g, w, r)
local function kostka(z, cf, a, b, kol, zakryte, rodz, j)
	local sk = A.skory[klucz(kol)]
	local kb = if sk then KOL(min(1, j), min(1, j), min(1, j)) else razy(kol, j * NEUTR)
	local kg = razy(kol, j * NEUTR)
	sk = sk or "n"
	local rX, rY, rZ = cf.XVector, cf.YVector, cf.ZVector
	local dx, dy, dz = b.X - a.X, b.Y - a.Y, b.Z - a.Z
	local function p(x, y, w) return cf * V3(x, y, w) end
	if not zakryte[1] then bok(z, sk, p(b.X, b.Y, b.Z), -rZ, -rY, dz, dy, rX, kb) end
	if not zakryte[2] then bok(z, sk, p(a.X, b.Y, a.Z), rZ, -rY, dz, dy, -rX, kb) end
	if not zakryte[3] then wierzch(z, rodz, p(a.X, b.Y, a.Z), rX, rZ, dx, dz, rY, kg) end
	if not zakryte[4] then wierzch(z, "g", p(a.X, a.Y, a.Z), rX, rZ, dx, dz, -rY, razy(kg, z.spod)) end
	if not zakryte[5] then bok(z, sk, p(a.X, b.Y, b.Z), rX, -rY, dx, dy, rZ, kb) end
	if not zakryte[6] then bok(z, sk, p(b.X, b.Y, a.Z), -rX, -rY, dx, dy, -rZ, kb) end
end
-- ośmiokąt: kwadrat 2a × 2a ze ściętymi rogami e; bez skóry to wypustka
local function osmiokat(z, cf, a, e, h, kol, j, sk, zGory)
	local b = a - e
	-- punkty dookoła, po dwa na róg
	local pk = { V3(b, 0, a), V3(-b, 0, a), V3(-a, 0, b), V3(-a, 0, -b), V3(-b, 0, -a), V3(b, 0, -a), V3(a, 0, -b), V3(a, 0, b) }
	local g = cf.YVector
	local neut = razy(kol, j * NEUTR)
	local wb = O.wb
	for i = 1, 8 do
		local q, r = pk[i], pk[i % 8 + 1]
		local ku = cf:VectorToWorldSpace((q + r).Unit)
		if sk then
			local prawo = (cf * r - cf * q)
			local W = prawo.Magnitude
			prawo = prawo.Unit
			local o = cf * q
			if (-g):Cross(prawo):Dot(ku) > 0 then o, prawo = cf * r, -prawo end -- lewy róg tak, jak widzi go patrzący
			bok(z, sk, o + g * h, prawo, -g, W, h, ku, KOL(min(1, j), min(1, j), min(1, j)))
		else
			local x0, x1 = wb[1] + (if i % 2 == 1 then 0 else 2), wb[1] + (if i % 2 == 1 then 6 else 4)
			local y0, y1 = wb[2], wb[2] + 2
			czworo(z, cf * (q + V3(0, h, 0)), cf * (r + V3(0, h, 0)), cf * r, cf * q, ku, ku, V2(x0, y0), V2(x1, y0), V2(x1, y1), V2(x0, y1), neut)
		end
	end
	if not zGory then return end
	local wt = O[zGory]
	local s = wt[3] / (if zGory == "wt" then 2 else 2 * a)
	local function uv(q) return V2(wt[1] + wt[3] / 2 + q.X * s, wt[2] + wt[4] / 2 + q.Z * s) end
	for _, q in { { 1, 2, 3, 8 }, { 3, 4, 7, 8 }, { 4, 5, 6, 7 } } do
		local t = {}
		for i, n in q do t[i] = pk[n] end
		czworo(z, cf * (t[1] + V3(0, h, 0)), cf * (t[2] + V3(0, h, 0)), cf * (t[3] + V3(0, h, 0)), cf * (t[4] + V3(0, h, 0)), g, g, uv(t[1]), uv(t[2]), uv(t[3]), uv(t[4]), neut)
	end
end

---------------------------------------------------------------- klocki: zestaw
local function nr(x, y, z) return (x + 512) * 1048576 + (z + 512) * 1024 + y + 128 end
function Z:klocek(kol, x, y, z, a, h, b, gladki)
	table.insert(self.lista, { "k", kol, x, y, z, a, h, b, gladki, w = self.w })
	if (x % 1) + (y % 1) + (z % 1) + (a % 1) + (h % 1) + (b % 1) == 0 then
		for i = x, x + a - 1 do for q = z, z + b - 1 do for j = y, y + h - 1 do self.pelne[nr(i, j, q)] = true end end end
	end
	return self
end
function Z:_kryj(x, y, z, a, b)
	for i = floor(x), floor(x + a - 0.01) do for q = floor(z), floor(z + b - 0.01) do self.kryte[nr(i, y, q)] = true end end
	return self
end
-- okrągły klocek 1 × 1 (x, z: róg pola); r w studach
function Z:walec(kol, x, y, z, h, r, gladki)
	table.insert(self.lista, { "w", kol, x, y, z, h, r or 0.95, gladki, w = self.w })
	return self:_kryj(x, y, z, 1, 1)
end
-- listwa (studa): środek i rozmiar
function Z:pret(kol, p, roz, cf)
	table.insert(self.lista, { "p", kol, p, roz, cf, w = self.w })
	return self
end
-- gładki prostokąt na ziemi (studa), bez obrazka i bez boków
function Z:gladz(kol, x0, x1, z0, z1, y)
	local o = O.mp
	local u = V2(o[1] + o[3] / 2, o[2] + o[4] / 2)
	czworo(self, V3(x0, y, z0), V3(x1, y, z0), V3(x1, y, z1), V3(x0, y, z1), Y, Y, u, u, u, u, kol)
	return self
end
-- sam wierzch płytki leżącej na ziemi: pola, y w studach
function Z:plytka(kol, i, q, a, b, y, j, rodz)
	wierzch(self, rodz or "g", V3(i * K.P, y, q * K.P), X, ZZ, a * K.P, b * K.P, Y, razy(kol, (j or 1) * NEUTR))
	return self
end
-- rzeźba z pól; opcje: maks (najdłuższy klocek), szer (najszerszy), gladki (true albo f(barwa) → bool), plytki (true: bez sklejania w pełne klocki)
function Z:bryla(f, x0, x1, y0, y1, z0, z1, o)
	o = o or {}
	local maks, szer = o.maks or 4, o.szer or 2
	local pole = {}
	for i = x0, x1 - 1 do
		oddech()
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
			oddech()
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
			oddech()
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


---------------------------------------------------------------- klocki: rysowanie
local NIC = { false, false, false, false, false, false }
local function stopien(z, y) -- cień od ziemi idzie stopniami, nie gładko
	local c = z.cien
	return c[1] + (c[2] - c[1]) * floor(math.clamp(y / c[3], 0, 1) * 4 + 0.5) / 4
end
---------------------------------------------------------------- mozaika: jeden znak = mały klocek 0.5 studa (2 × 2 piksele) z wypustką ku patrzącemu
-- wiersze: napisy od góry ("." puste) albo f(i, j) → barwa (wtedy o.w i o.h to rozmiar w małych klockach); barwy: { znak = Color3 }
-- cf: środek dołu tylnej ściany mozaiki, przód w −Z; opcje: gr (grubość w studach), m (bok małego klocka w studach),
--   wyp (true: wypustka na każdym klocku; napis: tylko na tych znakach; nil: gładko), tyl (rysuj też tył), boki (false: bez krawędzi), n (normalna do światła, gdy mozaika leży)
function Z:mozaika(wiersze, barwy, cf, o)
	o = o or {}
	local m, gr, nn = o.m or 0.5, o.gr or 0.5, o.n
	local W, H = o.w or #wiersze[1], o.h or #wiersze
	local kol, zn = {}, {}
	for j = 0, H - 1 do
		for i = 0, W - 1 do
			local c, q
			if type(wiersze) == "function" then c = wiersze(i, j) else
				q = string.sub(wiersze[j + 1], i + 1, i + 1)
				c = barwy[q]
			end
			if c then kol[i + j * 1000], zn[i + j * 1000] = c, q or "f" end
		end
	end
	local rX, rY, rZ = cf.XVector, cf.YVector, cf.ZVector
	local rog = cf * V3(W * m / 2, H * m, -gr) -- lewy górny róg przodu dla patrzącego
	local pr, dl = -rX, -rY -- w prawo i w dół obrazka
	local tm, tp = O.mm, O.mp
	local bez = V2(tp[1] + tp[3] / 2, tp[2] + tp[4] / 2)
	local function barwa(c, p, j) return razy(c, (j or 1) * NEUTR * stopien(self, p.Y)) end
	-- prostokąt a × b małych klocków od punktu p; fa, fb: który klocek kafelka wypada w rogu; gb: rozmiar b w studach, gdy to krawędź
	local function pas(p, r, d, a, b, fa, fb, ku, c, gb)
		local q = 0
		while q < a - 1e-4 do
			local f0 = (fa + q) % 8
			local da = min(a - q, 8 - f0)
			local w = 0
			while w < b - 1e-4 do
				local g0 = (fb + w) % 8
				local db = min(b - w, 8 - g0)
				local s = p + r * (q * m) + d * (w * m)
				local e, h = r * (da * m), d * (db * m)
				local u0, u1, w0, w1 = tm[1] + f0 * 2, tm[1] + (f0 + da) * 2, tm[2] + g0 * 2, tm[2] + (g0 + db) * 2
				czworo(self, s, s + e, s + e + h, s + h, ku, nn or ku, V2(u0, w0), V2(u1, w0), V2(u1, w1), V2(u0, w1), c)
				w += db
			end
			q += da
		end
	end
	local rw, hw = 0.3 * m, 0.26 * m -- wypustka: kwadrat, 10 trójkątów
	local function guzik(s, c)
		local x, y = pr * rw, dl * rw
		local a, b, d, e = s - x - y, s + x - y, s + x + y, s - x + y
		local h = -rZ * hw
		local function f(p1, p2, p3, p4, ku, j) czworo(self, p1, p2, p3, p4, ku, nn or ku, bez, bez, bez, bez, razy(c, j)) end
		f(a + h, b + h, d + h, e + h, -rZ, 1.05)
		f(a, b, b + h, a + h, rY, 1.12)
		f(e, d, d + h, e + h, -rY, 0.64)
		f(a, e, e + h, a + h, rX, 1.0)
		f(b, d, d + h, b + h, -rX, 0.76)
	end
	-- przody sklejone w pasy tej samej barwy
	for j = 0, H - 1 do
		oddech()
		local i = 0
		while i < W do
			local c, e = kol[i + j * 1000], i + 1
			if c then
				while e < W and kol[e + j * 1000] == c do e += 1 end
				local p = rog + pr * (i * m) + dl * (j * m)
				pas(p, pr, dl, e - i, 1, i, j, -rZ, barwa(c, p))
				if o.tyl then pas(rog + rZ * gr + pr * (e * m) + dl * (j * m), -pr, dl, e - i, 1, -e % 8, j, rZ, barwa(c, p)) end
				for a = i, e - 1 do
					if o.wyp and (o.wyp == true or string.find(o.wyp, zn[a + j * 1000], 1, true)) then
						local s = rog + pr * ((a + 0.5) * m) + dl * ((j + 0.5) * m)
						guzik(s, barwa(c, s))
					end
				end
			end
			i = e
		end
	end
	if o.boki == false then return self end
	local g = gr / m -- krawędzie: grubość liczona w małych klockach
	for _, k in { { 0, -1, rY }, { 0, 1, -rY }, { -1, 0, rX }, { 1, 0, -rX } } do
		local poz = k[1] == 0
		for a = 0, (if poz then H else W) - 1 do
			oddech()
			local i, n = 0, if poz then W else H
			local function ma(e) -- barwa klocka, przy którym krawędź jest odsłonięta
				if e >= n then return nil end
				local x, y = if poz then e else a, if poz then a else e
				local c = kol[x + y * 1000]
				if not c then return nil end
				local sx, sy = x + k[1], y + k[2]
				if sx >= 0 and sx < W and sy >= 0 and sy < H and kol[sx + sy * 1000] then return nil end
				return c
			end
			while i < n do
				local c, e = ma(i), i + 1
				if c then
					while ma(e) == c do e += 1 end
					if poz then
						local p = rog + pr * (i * m) + dl * ((a + (if k[2] > 0 then 1 else 0)) * m)
						pas(p, pr, rZ, e - i, g, i, 0, k[3], barwa(c, p, if k[2] > 0 then self.spod else 1))
					else
						local p = rog + pr * ((a + (if k[1] > 0 then 1 else 0)) * m) + dl * (i * m)
						pas(p, rZ, dl, g, e - i, 0, i, k[3], barwa(c, p))
					end
				end
				i = e
			end
		end
	end
	return self
end
function Z:rysuj()
	local P, W, sk = K.P, K.W, self.skala
	local pelne, kryte = self.pelne, self.kryte
	local function M(x, y, z) return V3(x * P, y * W, z * P) * sk end
	local function sciana(i0, i1, j0, j1, k0, k1)
		for i = i0, i1 do for k = k0, k1 do for j = j0, j1 do if not pelne[nr(i, j, k)] then return false end end end end
		return true
	end
	local wierzchnie = {} -- obrazki leżą na klockach: rysują się po nich, inaczej znikają, gdy budowla robi się przezroczysta
	for n, s in self.war do wierzchnie[n], s.t = s.t, {} end
	for _, q in self.lista do
		oddech() -- przy każdej bryle: jedna duża to na słabym telefonie kilka milisekund
		self.w = q.w or ""
		local kol = q[2]
		if q[1] == "k" then
			local x, y, z, a, h, b, gladki = q[3], q[4], q[5], q[6], q[7], q[8], q[9]
			local j = stopien(self, (y + h / 2) * W * sk.Y) * (1 - self.rozrzut * floor(los(x, y, z) * 3) / 2)
			local zak = { false, false, false, y <= 0 and not self.dno, false, false }
			if (x % 1) + (y % 1) + (z % 1) + (a % 1) + (h % 1) + (b % 1) == 0 then
				zak[4] = zak[4] or sciana(x, x + a - 1, y - 1, y - 1, z, z + b - 1)
				zak[1], zak[2] = sciana(x + a, x + a, y, y + h - 1, z, z + b - 1), sciana(x - 1, x - 1, y, y + h - 1, z, z + b - 1)
				zak[5], zak[6] = sciana(x, x + a - 1, y, y + h - 1, z + b, z + b), sciana(x, x + a - 1, y, y + h - 1, z - 1, z - 1)
				zak[3] = sciana(x, x + a - 1, y + h, y + h, z, z + b - 1)
			end
			kostka(self, CFrame.identity, M(x, y, z), M(x + a, y + h, z + b), kol, zak, if gladki then "g" elseif self.wyp == "rys" then "r" else "w", j)
			if not gladki and self.wyp ~= "rys" and not zak[3] then
				for i = 0, a - 1 do
					for k = 0, b - 1 do
						local n = nr(floor(x + i), y + h, floor(z + k))
						if not (pelne[n] or kryte[n]) then osmiokat(self, CF(M(x + i + 0.5, y + h, z + k + 0.5)), K.WA, K.WE, K.WH, kol, j, nil, "wt") end
					end
				end
			end
		elseif q[1] == "w" then
			local x, y, z, h, r = q[3], q[4], q[5], q[6], q[7]
			local j = stopien(self, (y + h / 2) * W * sk.Y)
			local o = CF(M(x + 0.5, y, z + 0.5))
			local nn = nr(floor(x), y + h, floor(z))
			local wolne = not (pelne[nn] or kryte[nn])
			osmiokat(self, o, r, r * 0.4, h * W * sk.Y, kol, j, A.skory[klucz(kol)] or "n", if wolne then "g1x1" else nil)
			if wolne and not q[8] then osmiokat(self, o * CF(0, h * W * sk.Y, 0), min(K.WA, r * 0.7), K.WE, K.WH, kol, j, nil, "wt") end
		else -- listwa
			local r = q[4] / 2
			kostka(self, CF(q[3]) * (q[5] or CFrame.identity), -r, r, kol, NIC, "g", stopien(self, q[3].Y))
		end
	end
	for n, t in wierzchnie do
		local s = self.war[n]
		table.move(t, 1, #t, #s.t + 1, s.t)
	end
	self.lista = {}
	return self
end

---------------------------------------------------------------- powierzchnia → część
local PORCJA = 1024 -- tyle wierzchołków albo trójkątów naraz
-- Otwartych siatek silnik pozwala mieć tylko kilka, więc pisze jeden robotnik naraz i nie czeka z siatką w ręku, aż budowanie wzorów zostawi mu czas:
-- ma własny licznik (co najmniej jedna porcja, najwyżej ok. 3 ms na klatkę).
local pisze = false
local function wpisz(em, s, r)
	local zegarek = os.clock()
	local function oddech()
		if os.clock() - zegarek > 0.003 then
			task.wait()
			zegarek = os.clock()
		end
	end
	L.naroza(em, r + 0.02)
	local At = Enum.MeshAttribute
	local function daj(co, lista, krycie) -- wierzchołki partiami, z oddechem między nimi
		local w = table.create(#lista)
		for od = 1, #lista, PORCJA do
			local ile = min(PORCJA, #lista - od + 1)
			local q = table.move(lista, od, od + ile - 1, 1, table.create(ile))
			table.move(if krycie then em:BatchAdd(co, q, table.create(ile, 1)) else em:BatchAdd(co, q), 1, ile, od, w)
			oddech()
		end
		return w
	end
	local w, n, c, u = daj(At.Vertex, s.p), daj(At.Normal, s.n), daj(At.Color, s.k, true), daj(At.UV, s.u)
	for od = 1, #s.t, PORCJA do
		local ile = min(PORCJA, #s.t - od + 1)
		local tw, tn, tc, tu = table.create(ile), table.create(ile), table.create(ile), table.create(ile)
		for i = 1, ile do
			local t = s.t[od + i - 1]
			local x, y, z = t[1], t[2], t[3]
			tw[i], tn[i], tc[i], tu[i] = { w[x], w[y], w[z] }, { n[x], n[y], n[z] }, { c[x], c[y], c[z] }, { u[x], u[y], u[z] }
		end
		local f = em:BatchAdd(At.Face, tw)
		em:BatchSetFaceAttributes(f, tn)
		em:BatchSetFaceAttributes(f, tc)
		em:BatchSetFaceAttributes(f, tu)
		oddech()
	end
end
local function czesc(s, mat, przezr, tekstura)
	local r = 0
	for i, p in s.p do
		if i % 2048 == 1 then oddech() end -- pierwszy raz od razu: robotnik rusza w tej samej klatce, w której skończył się wzór
		r = max(r, abs(p.X), abs(p.Y), abs(p.Z))
	end
	while pisze do task.wait() end
	pisze = true
	local ok, em = pcall(L.siatka)
	local blad = if ok then nil else em
	if ok then ok, blad = pcall(wpisz, em, s, r) end
	pisze = false
	if not ok then error(blad, 0) end
	local m = L.czesc(em, mat or (if tekstura then TYNK else GLAD), przezr or 0)
	if tekstura then m.TextureID = K.OBRAZ end
	return m
end
local function podziel(s) -- siatka ma limit trójkątów
	if #s.t <= K.LIMIT then return { s } end
	local w = {}
	for od = 1, #s.t, K.LIMIT do
		local q, nr = { p = {}, n = {}, u = {}, k = {}, t = {} }, {}
		for i = od, min(#s.t, od + K.LIMIT - 1) do
			if i % 256 == 0 then oddech() end
			local t = {}
			for e, x in s.t[i] do
				if not nr[x] then
					nr[x] = #q.p + 1
					q.p[nr[x]], q.n[nr[x]], q.u[nr[x]], q.k[nr[x]] = s.p[x], s.n[x], s.u[x], s.k[x]
				end
				t[e] = nr[x]
			end
			table.insert(q.t, t)
		end
		table.insert(w, q)
	end
	return w
end
-- opcje jak w nagłówku; ponadto spod = jasność spodów, zGory = true (światło jak na wierzchu z każdej strony: chmury), barwy = { [warstwa] = { barwa, materiał, przezroczystość } }
function K.budowa(wzory)
	local kolejka, ilu = {}, 0
	local function robotnik()
		while #kolejka > 0 do table.remove(kolejka, 1)() end
		ilu -= 1
	end
	return function(nazwa, f, opcje)
		opcje = opcje or {}
		while #kolejka > 8 do task.wait() end -- robotnicy nadążają: gotowe rzeczy pojawiają się po kolei, a w pamięci nie rośnie stos
		local z = nowy(opcje)
		f(z)
		z:rysuj()
		local w = { war = {}, czeka = 0 }
		wzory[nazwa] = w
		for n, cala in z.war do
			local b = opcje.barwy and opcje.barwy[n]
			assert(n == "" or b, "warstwa bez barwy: " .. nazwa .. "." .. n)
			for i, s in podziel(cala) do
				local x = { n = if n == "" then "pix" .. i else n, k = if b then b[1] else BIEL, nt = #s.t }
				table.insert(w.war, x)
				w.czeka += 1
				table.insert(kolejka, function()
					local ok, m = pcall(czesc, s, b and b[2], b and b[3], n == "")
					if ok then
						x.m = m
						m.Name = nazwa
					else
						w.blad = tostring(m)
					end
					w.czeka -= 1
				end)
				if ilu < 4 then
					ilu += 1
					task.spawn(robotnik)
				end
			end
		end
		oddech()
	end
end
function K.zwolnij(wzory)
	for _, w in wzory do for _, x in w.war do if x.m then x.m:Destroy() end end end
	table.clear(wzory)
end
return K
