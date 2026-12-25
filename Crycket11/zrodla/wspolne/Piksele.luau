--!native
--!optimize 2
-- PIKSELE: budowle z prostych brył, na których wygląd robi tekstura z pikseli. Jedna gęstość wszędzie: 4 piksele na stud (pole 16 × 16 to 4 × 4 study).
-- Wszystkie obrazki leżą w jednym atlasie (rysuje go narzedzia/piksele_atlas.py, miejsca zapisuje w PikseleAtlas.luau).
--   local b = Piksele.budowa(wzory)                 -- wzory: słownik, który dostaje też Bryly.klocki, więc k.daj stawia kopie
--   b("lawka", function(z) z:szesc("deski", -4, 4, 0, 1, -1, 1) end, { cien = { 0.8, 1, 4 } })
-- z:szesc(tex, x0, x1, y0, y1, z0, z1, opcje)       -- prostopadłościan; pola tekstury trzymają się siatki co 4 study
-- z:bryla(f, x0, x1, y0, y1, z0, z1, c)             -- z sześcianów o boku c; f(x, y, z środka) → tex albo nil
-- z:obraz(n, cf, opcje)                             -- płaska wycinanka: środek dołu w cf, przodem w −Z
-- z:krzyz(n, x, y, z, kat)                          -- dwie wycinanki na krzyż (kwiaty, trawa)
-- z:wytlocz(n, cf, grubosc)                         -- wycinanka z bokami (but, chorągiewka)
-- z:obszar(n, cf, szer, wys)                        -- cały prostokątny obrazek (szyld, okładka)
-- tex: nazwa pola, lista odmian (bierze jedną na pole) albo { gora = , dol = , bok = , przod = , tyl = , lewo = , prawo = }.
-- z.w = "nazwa": dalsze bryły idą do osobnej warstwy bez tekstury (opcje.barwy[nazwa] = { barwa, materiał }), np. neon.
local Wspolne = game:GetService("ReplicatedStorage"):WaitForChild("Pojedynek"):WaitForChild("Wspolne")
local L = require(Wspolne:WaitForChild("Klocki")) -- kolejka siatek wspólna dla całej gry
local A = require(script.Parent:WaitForChild("PikseleAtlas"))
local V3, V2, CF, KOL = Vector3.new, Vector2.new, CFrame.new, Color3.new
local floor, ceil, min, max, abs, sin = math.floor, math.ceil, math.min, math.max, math.abs, math.sin
local GLAD, MAT = Enum.Material.SmoothPlastic, Enum.Material.Plaster -- z obrazkiem: tynk nie robi białej plamy od słońca, a deseniu materiału pod obrazkiem nie widać
local K = {
	OBRAZ = "rbxassetid://121683791214145", -- C11APixel z assets/manifest.json
	T = 4, G = 4, -- bok pola w studach, pikseli na stud
	LIMIT = 17000, -- trójkątów na jedną siatkę (Roblox: 20 tys.)
}
local T, G, BOK, O = K.T, K.G, A.BOK, A.o
local BIEL = KOL(1, 1, 1)
local function los(x, y, z) -- 0–1, stałe dla miejsca
	local q = sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453
	return q - floor(q)
end
K.los = los

---------------------------------------------------------------- zestaw: powierzchnie z obrazkami
local Z = {}
Z.__index = Z
local function nowy(o)
	return setmetatable({ war = {}, w = "", cien = o.cien or { 0.8, 1, 5 }, spod = o.spod or 0.72, zGory = o.zGory }, Z)
end
local function warstwa(z)
	local s = z.war[z.w]
	if not s then
		s = { p = {}, n = {}, u = {}, j = {}, t = {} }
		z.war[z.w] = s
	end
	return s
end
local function jasnosc(z, y) -- cień od ziemi ku górze
	local c = z.cien
	return c[1] + (c[2] - c[1]) * math.clamp(y / c[3], 0, 1)
end
-- czworokąt a, b, c, d dookoła; `ku`: w którą stronę patrzy, `n`: normalna do światła; uv w pikselach atlasu
local function czworo(z, a, b, c, d, ku, n, ua, ub, uc, ud, j)
	local s = warstwa(z)
	if z.zGory then n = Vector3.yAxis end
	local P, N, U, J = s.p, s.n, s.u, s.j
	local i = #P
	P[i + 1], P[i + 2], P[i + 3], P[i + 4] = a, b, c, d
	N[i + 1], N[i + 2], N[i + 3], N[i + 4] = n, n, n, n
	U[i + 1], U[i + 2], U[i + 3], U[i + 4] = ua / BOK, ub / BOK, uc / BOK, ud / BOK
	for q = 1, 4 do J[i + q] = (j or 1) * jasnosc(z, P[i + q].Y) end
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
-- widoczne ściany sześcianów, sklejone w prostokąty w granicach jednego pola
function Z:bryla(f, x0, x1, y0, y1, z0, z1, c)
	local nx, ny, nz = math.round((x1 - x0) / c), math.round((y1 - y0) / c), math.round((z1 - z0) / c)
	local pole = {}
	local function nr(i, q, w) return (i * (ny + 2) + q) * (nz + 2) + w end
	for i = 1, nx do for q = 1, ny do for w = 1, nz do pole[nr(i, q, w)] = f(x0 + (i - 0.5) * c, y0 + (q - 0.5) * c, z0 + (w - 0.5) * c) end end end
	local function osia(os, znak, nn, nu, nv, s0, u0, v0, klucz, nazwa)
		local di = if os == "x" then nr(znak, 0, 0) - nr(0, 0, 0) elseif os == "y" then znak * (nz + 2) else znak
		for n = 1, nn do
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
function Z:obszar(n, cf, w, h)
	local o = O[n]
	w, h = w or o[3] / G, h or o[4] / G
	local ku = -cf.ZVector
	czworo(self, cf * V3(w / 2, h, 0), cf * V3(-w / 2, h, 0), cf * V3(-w / 2, 0, 0), cf * V3(w / 2, 0, 0), ku, ku,
		V2(o[1], o[2]), V2(o[1] + o[3], o[2]), V2(o[1] + o[3], o[2] + o[4]), V2(o[1], o[2] + o[4]))
	return self
end
-- kształt z pikseli leżący na ziemi: f(x, z) → tak albo nie; kolejne takie same rzędy sklejają się
function Z:naZiemi(tex, f, x0, x1, z0, z1, y, krok)
	krok = krok or 1 / G
	local otwarte = {}
	local function zamknij(q, z) self:sciana("y", 1, y, q[1], q[2], q[3], z, tex) end
	for i = 0, math.round((z1 - z0) / krok) do
		local z = z0 + i * krok
		local nowe, od = {}, nil
		if z < z1 - 1e-6 then
			for q = 0, math.round((x1 - x0) / krok) do
				local x = x0 + q * krok
				local ma = x < x1 - 1e-6 and f(x + krok / 2, z + krok / 2)
				if ma and not od then od = x elseif not ma and od then nowe[od .. ":" .. x] = { od, x, z } od = nil end
			end
		end
		for n, q in otwarte do if nowe[n] then nowe[n] = q else zamknij(q, z) end end
		otwarte = nowe
	end
	return self
end

---------------------------------------------------------------- powierzchnia → część
local function czesc(s, mat, przezr, tekstura)
	local em = L.siatka()
	local r = 0
	for _, p in s.p do r = max(r, abs(p.X), abs(p.Y), abs(p.Z)) end
	L.naroza(em, r + 0.02)
	local At = Enum.MeshAttribute
	local kol, kr = table.create(#s.p), table.create(#s.p)
	for i, j in s.j do kol[i], kr[i] = KOL(j, j, j), 1 end
	local w, n, c, u = em:BatchAdd(At.Vertex, s.p), em:BatchAdd(At.Normal, s.n), em:BatchAdd(At.Color, kol, kr), em:BatchAdd(At.UV, s.u)
	local tw, tn, tc, tu = table.create(#s.t), table.create(#s.t), table.create(#s.t), table.create(#s.t)
	for i, t in s.t do
		local x, y, z = t[1], t[2], t[3]
		tw[i], tn[i], tc[i], tu[i] = { w[x], w[y], w[z] }, { n[x], n[y], n[z] }, { c[x], c[y], c[z] }, { u[x], u[y], u[z] }
	end
	local f = em:BatchAdd(At.Face, tw)
	em:BatchSetFaceAttributes(f, tn)
	em:BatchSetFaceAttributes(f, tc)
	em:BatchSetFaceAttributes(f, tu)
	local m = L.czesc(em, mat or (if tekstura then MAT else GLAD), przezr or 0)
	if tekstura then m.TextureID = K.OBRAZ end
	return m
end
local function podziel(s) -- siatka ma limit trójkątów
	if #s.t <= K.LIMIT then return { s } end
	local w = {}
	for od = 1, #s.t, K.LIMIT do
		local q, nr = { p = {}, n = {}, u = {}, j = {}, t = {} }, {}
		for i = od, min(#s.t, od + K.LIMIT - 1) do
			local t = {}
			for e, x in s.t[i] do
				if not nr[x] then
					nr[x] = #q.p + 1
					q.p[nr[x]], q.n[nr[x]], q.u[nr[x]], q.j[nr[x]] = s.p[x], s.n[x], s.u[x], s.j[x]
				end
				t[e] = nr[x]
			end
			table.insert(q.t, t)
		end
		table.insert(w, q)
	end
	return w
end
-- opcje: cien = { przy ziemi, wyżej, wysokość }, spod = jasność spodów, zGory = true (światło jak na wierzchu z każdej strony: chmury), barwy = { [warstwa] = { barwa, materiał, przezroczystość } }
function K.budowa(wzory)
	local kolejka, ilu, zegar = {}, 0, os.clock()
	local function robotnik()
		while #kolejka > 0 do table.remove(kolejka, 1)() end
		ilu -= 1
	end
	return function(nazwa, f, opcje)
		opcje = opcje or {}
		local z = nowy(opcje)
		f(z)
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
		if os.clock() - zegar > 0.012 then -- gra nie staje na czas budowy
			task.wait()
			zegar = os.clock()
		end
	end
end
function K.zwolnij(wzory)
	for _, w in wzory do for _, x in w.war do if x.m then x.m:Destroy() end end end
	table.clear(wzory)
end
return K
